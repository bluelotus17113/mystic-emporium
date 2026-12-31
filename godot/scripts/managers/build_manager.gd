extends Node

signal build_mode_entered(buildable: BuildableData)
signal build_mode_exited
signal buildable_unlocked(buildable: BuildableData)
signal placement_completed(buildable: BuildableData, position: Vector2)
signal demolish_mode_changed(active: bool)
signal tool_mode_changed(mode: StringName)  ## "", place, move, rotate, demolish
signal building_demolished(grid_pos: Vector2i, refund: int)

const DEMOLISH_REFUND_RATIO: float = 0.5

var _unlocked_buildables: Array[BuildableData] = []
var _catalog: Array[BuildableData] = []  ## set por game_bootstrap para lookup por id
var _current_buildable: BuildableData = null
var _ghost: Node2D = null
var _ghost_rotation_deg: float = 0.0
var _is_active: bool = false
var _demolish_active: bool = false
## Herramientas del modo obra: mover y rotar lo ya construido.
var _move_active: bool = false
var _moving_node: Node2D = null
var _moving_from: Vector2i = Vector2i.ZERO
var _moving_id: StringName = &""
var _moving_cost: int = 0
var _moving_rot: float = 0.0
var _rotate_tool_active: bool = false
var _copy_tool_active: bool = false
var _demolish_highlight_node: Node2D = null
var _demolish_orig_modulate: Color = Color.WHITE
var _grid_cost_lookup: Dictionary = {}  # Vector2i -> int (original cost for refund)
var _grid_buildable_lookup: Dictionary = {}  # Vector2i -> StringName (buildable id placed)
var _grid_rotation_lookup: Dictionary = {}  # Vector2i -> float (rotation_degrees al colocar)
var _center_of: Dictionary = {}  # Node2D -> Vector2i (celda central de objetos multi-celda)
# --- portales: colocación en pareja (A obligatorio + B para completar) ---
var _portal_first_node: Node2D = null   ## primer portal colocado, esperando su par
var _portal_first_grid: Vector2i = Vector2i.ZERO
var _grid_portal_pair: Dictionary = {}  # Vector2i -> int (id de pareja para enlazar/guardar)
var _portal_pair_counter: int = 0


## Celda superior-izq del footprint centrado en `center` (para size 3 → center-1).
func _footprint_anchor(center: Vector2i, size: Vector2i) -> Vector2i:
	return center - Vector2i((size.x - 1) / 2, (size.y - 1) / 2)

const DEMOLISH_HIGHLIGHT: Color = Color(1.0, 0.35, 0.35, 1.0)


func set_catalog(catalog: Array[BuildableData]) -> void:
	_catalog = catalog


## Qué decorado inicial del patio ya está puesto: 0 = nada, 1 = árboles y props,
## 2 = además el bosque. Va en el save: lo sembrado se guarda como construido, y
## volver a sembrarlo duplicaba cada árbol y resucitaba los talados.
var patio_sembrado: int = 0


## Registra en el grid un objeto ya instanciado (p.ej. faroles por defecto del
## bootstrap) para que las herramientas de mover/demoler/copiar lo traten como
## cualquier objeto colocado. Devuelve false si la celda ya está ocupada.
func register_prebuilt(instance: Node2D, world_pos: Vector2, buildable_id: StringName, cost: int = 0, rot: float = 0.0) -> bool:
	if instance == null:
		return false
	var gp: Vector2i = GridManager.world_to_grid(world_pos)
	if GridManager.is_cell_occupied(gp):
		return false
	instance.global_position = GridManager.grid_to_world(gp)
	instance.rotation_degrees = rot
	GridManager.place_object(gp, instance)
	_grid_cost_lookup[gp] = cost
	_grid_buildable_lookup[gp] = buildable_id
	_grid_rotation_lookup[gp] = rot
	# La otra puerta de entrada: faroles y props del patio no pasan por
	# _assign_zone_visual_group, así que se enganchan aquí.
	if ZoneExpansionManager.map_rect().has_point(instance.global_position):
		var sombras: Node = get_tree().get_first_node_in_group("sun_shadows")
		if sombras != null and sombras.has_method("registrar"):
			sombras.registrar(instance)
	return true


## Quita del grid las celdas cuyo objeto ya no existe (demolido por el jugador o
## destruido por un ogro). Sin esto los diccionarios acumulan referencias
## muertas y cualquier recorrido que las lea puede reventar.
func _purgar_celdas_muertas() -> void:
	for gp in _grid_buildable_lookup.keys():
		# Un objeto liberado compara igual a null: preguntar antes `o != null` hacía
		# que no se purgara nunca, y lo talado o destruido volvía al recargar.
		if not is_instance_valid(GridManager._occupied.get(gp)):
			GridManager._occupied.erase(gp)
			_grid_buildable_lookup.erase(gp)
			_grid_cost_lookup.erase(gp)
			_grid_rotation_lookup.erase(gp)
			_grid_portal_pair.erase(gp)


## Registra un buildable creado en runtime (Abracadabra) y lo desbloquea.
func register_custom_buildable(bd: BuildableData) -> void:
	if bd == null or bd in _catalog:
		return
	_catalog.append(bd)
	unlock_buildable(bd, false)


## Si el buildable es custom, pasa su id a la instancia (antes de add_child,
## para que su _ready cargue la textura correcta).
func _apply_custom_id(instance: Node2D, b: BuildableData) -> void:
	if b != null and b.custom_id != &"" and instance != null and "custom_id" in instance:
		instance.custom_id = b.custom_id


func unlock_buildable(buildable: BuildableData, silent: bool = false) -> void:
	if buildable == null or buildable in _unlocked_buildables:
		return
	_unlocked_buildables.append(buildable)
	if not silent:
		buildable_unlocked.emit(buildable)


func unlock_default_buildables(catalog: Array[BuildableData]) -> void:
	for b in catalog:
		if b != null and b.unlocked_by_default:
			unlock_buildable(b, true)
	# También desbloqueamos los gated por nivel del Patio Natural que ya estén
	# disponibles (por ejemplo si cargamos un save con natural_level alto).
	apply_natural_level_unlocks(ZoneExpansionManager.natural_level)


## Desbloquea buildables con min_natural_level <= level. Idempotente.
func apply_natural_level_unlocks(level: int) -> void:
	for b in _catalog:
		if b == null or b in _unlocked_buildables:
			continue
		if b.min_natural_level > 0 and b.min_natural_level <= level:
			unlock_buildable(b, false)


func get_unlocked_buildables() -> Array[BuildableData]:
	return _unlocked_buildables.duplicate()


func enter_build_mode(buildable: BuildableData) -> void:
	if buildable == null or buildable.scene == null:
		return
	exit_build_mode()
	exit_copy_mode()
	_current_buildable = buildable
	_ghost = buildable.scene.instantiate() as Node2D
	_apply_custom_id(_ghost, buildable)
	if _ghost == null:
		_current_buildable = null
		return
	_ghost.modulate = Color(1, 1, 1, 0.5)
	_ghost_rotation_deg = 0.0
	_ghost.rotation_degrees = 0.0
	# Marca de fantasma: su _ready NO debe registrarlo como objeto real (workstation,
	# generador, etc.). Debe ir ANTES de add_child para que _ready lo vea.
	_ghost.add_to_group(&"build_ghost")
	# disable physics/processing on ghost
	for child in _ghost.get_children():
		if child is CollisionObject2D:
			(child as CollisionObject2D).input_pickable = false
	get_tree().current_scene.add_child(_ghost)
	_is_active = true
	build_mode_entered.emit(buildable)
	tool_mode_changed.emit(&"place")


func exit_build_mode() -> void:
	# Portal a medias: si se colocó A pero no B, se cancela → quitar A sin cobrar.
	_cancel_pending_portal()
	if _ghost != null and is_instance_valid(_ghost):
		_ghost.queue_free()
	_ghost = null
	_current_buildable = null
	if _is_active:
		_is_active = false
		build_mode_exited.emit()
		tool_mode_changed.emit(&"")


## Deshace el portal A si quedó sin pareja (cancelación / cambio de herramienta).
func _cancel_pending_portal() -> void:
	if _portal_first_node == null:
		return
	if is_instance_valid(_portal_first_node):
		GridManager.remove_area(_portal_first_node)
		_portal_first_node.queue_free()
	_grid_cost_lookup.erase(_portal_first_grid)
	_grid_buildable_lookup.erase(_portal_first_grid)
	_grid_rotation_lookup.erase(_portal_first_grid)
	_grid_portal_pair.erase(_portal_first_grid)
	_portal_first_node = null
	NotificationManager.post("Portal cancelado: necesita su pareja.", NotificationManager.Kind.INFO)


func is_active() -> bool:
	return _is_active


func _process(_delta: float) -> void:
	if _is_active and _ghost != null:
		var mouse_world: Vector2 = _ghost.get_global_mouse_position()
		var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
		_ghost.global_position = GridManager.grid_to_world(grid_pos)
		var valid: bool = _is_valid_placement(grid_pos)
		_ghost.modulate = Color(0.5, 1.0, 0.5, 0.6) if valid else Color(1.0, 0.4, 0.4, 0.6)
	elif _demolish_active:
		_update_demolish_highlight()
	elif _move_active:
		if _moving_node != null and is_instance_valid(_moving_node):
			var mw: Vector2 = get_tree().current_scene.get_global_mouse_position()
			var gp: Vector2i = GridManager.world_to_grid(mw)
			_moving_node.global_position = GridManager.grid_to_world(gp)
			var ok: bool = _cell_ok_for(_find_buildable_by_id(_moving_id), gp)
			_moving_node.modulate = Color(0.5, 1.0, 0.5, 0.7) if ok else Color(1.0, 0.4, 0.4, 0.7)
		else:
			_update_move_highlight()
	elif _rotate_tool_active:
		_update_demolish_highlight(Color(0.55, 0.8, 1.0, 1.0))
	elif _copy_tool_active:
		_update_move_highlight()


func _update_demolish_highlight(hl: Color = DEMOLISH_HIGHLIGHT) -> void:
	var scene: Node = get_tree().current_scene
	if scene == null:
		return
	var mouse_world: Vector2 = scene.get_global_mouse_position()
	var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
	var node: Node2D = null
	if GridManager.is_cell_occupied(grid_pos):
		node = GridManager._occupied.get(grid_pos)
	if node == _demolish_highlight_node:
		return
	_clear_demolish_highlight()
	if node != null and is_instance_valid(node):
		_demolish_highlight_node = node
		_demolish_orig_modulate = node.modulate
		node.modulate = DEMOLISH_HIGHLIGHT


## Highlight de Mover: objetos del grid o estaciones/generadores de escena.
func _update_move_highlight() -> void:
	var scene: Node = get_tree().current_scene
	if scene == null:
		return
	var mouse_world: Vector2 = scene.get_global_mouse_position()
	var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
	var node: Node2D = null
	if GridManager.is_cell_occupied(grid_pos):
		node = GridManager._occupied.get(grid_pos)
	if node == null or not is_instance_valid(node):
		node = _find_movable_under_mouse(mouse_world)
	if node == _demolish_highlight_node:
		return
	_clear_demolish_highlight()
	if node != null and is_instance_valid(node):
		_demolish_highlight_node = node
		_demolish_orig_modulate = node.modulate
		node.modulate = Color(1.0, 0.9, 0.45, 1.0)


func _clear_demolish_highlight() -> void:
	if _demolish_highlight_node != null and is_instance_valid(_demolish_highlight_node):
		_demolish_highlight_node.modulate = _demolish_orig_modulate
	_demolish_highlight_node = null


func _input(event: InputEvent) -> void:
	if _move_active:
		if event.is_action_pressed("build_cancel"):
			exit_move_mode()
			return
		if event.is_action_pressed("build_confirm"):
			if _moving_node == null or not is_instance_valid(_moving_node):
				_try_pick_for_move()
			else:
				_try_drop_moving()
		return
	if _rotate_tool_active:
		if event.is_action_pressed("build_cancel"):
			exit_rotate_mode()
			return
		if event.is_action_pressed("build_confirm"):
			_try_rotate_existing()
		return
	if _copy_tool_active:
		if event.is_action_pressed("build_cancel"):
			exit_copy_mode()
			return
		if event.is_action_pressed("build_confirm"):
			_try_copy()
		return
	if _demolish_active:
		if event.is_action_pressed("build_cancel"):
			exit_demolish_mode()
			return
		if event.is_action_pressed("build_confirm"):
			_try_demolish()
		return
	if not _is_active:
		return
	if event.is_action_pressed("build_cancel"):
		exit_build_mode()
		return
	if event.is_action_pressed("build_confirm"):
		_try_place()
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R:
		_rotate_ghost()


func _rotate_ghost() -> void:
	# Solo rotamos decoraciones 1x1 — tamaños mayores romperían la lógica de grid lock.
	if _current_buildable == null or _ghost == null:
		return
	if _current_buildable.size != Vector2i(1, 1):
		return
	_ghost_rotation_deg = fposmod(_ghost_rotation_deg + 90.0, 360.0)
	_ghost.rotation_degrees = _ghost_rotation_deg
	AudioManager.play_named(&"menu_select")


func enter_demolish_mode() -> void:
	exit_build_mode()
	exit_move_mode()
	exit_rotate_mode()
	exit_copy_mode()
	_demolish_active = true
	demolish_mode_changed.emit(true)
	tool_mode_changed.emit(&"demolish")


func exit_demolish_mode() -> void:
	if not _demolish_active:
		return
	_clear_demolish_highlight()
	_demolish_active = false
	demolish_mode_changed.emit(false)
	tool_mode_changed.emit(&"")


func is_demolish_active() -> bool:
	return _demolish_active


func enter_move_mode() -> void:
	exit_build_mode()
	exit_demolish_mode()
	exit_rotate_mode()
	exit_copy_mode()
	_move_active = true
	tool_mode_changed.emit(&"move")


func exit_move_mode() -> void:
	if not _move_active:
		return
	if _moving_node != null and is_instance_valid(_moving_node):
		_return_moving_to_origin()
	_clear_demolish_highlight()
	_move_active = false
	tool_mode_changed.emit(&"")


func is_move_active() -> bool:
	return _move_active


func enter_rotate_mode() -> void:
	exit_build_mode()
	exit_demolish_mode()
	exit_move_mode()
	exit_copy_mode()
	_rotate_tool_active = true
	tool_mode_changed.emit(&"rotate")


func exit_rotate_mode() -> void:
	if not _rotate_tool_active:
		return
	_clear_demolish_highlight()
	_rotate_tool_active = false
	tool_mode_changed.emit(&"")


func is_rotate_active() -> bool:
	return _rotate_tool_active


func enter_copy_mode() -> void:
	exit_build_mode()
	exit_demolish_mode()
	exit_move_mode()
	exit_rotate_mode()
	_copy_tool_active = true
	tool_mode_changed.emit(&"copy")


func exit_copy_mode() -> void:
	if not _copy_tool_active:
		return
	_clear_demolish_highlight()
	_copy_tool_active = false
	tool_mode_changed.emit(&"")


func is_copy_active() -> bool:
	return _copy_tool_active


## Copiar: clic sobre un objeto colocado → entra en modo colocación de ESE
## buildable con su misma rotación, para estampar copias (paga su coste).
func _try_copy() -> void:
	var mouse_world: Vector2 = get_tree().current_scene.get_global_mouse_position()
	var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
	var id: StringName = _grid_buildable_lookup.get(grid_pos, &"")
	var rot: float = _grid_rotation_lookup.get(grid_pos, 0.0)
	if id == &"":
		# Fallback: estación/generador de escena bajo el ratón (no clonables aquí).
		AudioManager.play_named(&"build_error")
		return
	var b: BuildableData = _find_buildable_by_id(id)
	if b == null:
		return
	exit_copy_mode()
	enter_build_mode(b)
	if b.size == Vector2i(1, 1):
		_ghost_rotation_deg = rot
		if _ghost != null:
			_ghost.rotation_degrees = rot
	AudioManager.play_named(&"menu_select")


func _return_moving_to_origin() -> void:
	SolidBase.set_enabled(_moving_node, true)
	_moving_node.global_position = GridManager.grid_to_world(_moving_from)
	_moving_node.modulate = Color.WHITE
	GridManager.place_object(_moving_from, _moving_node)
	_grid_cost_lookup[_moving_from] = _moving_cost
	_grid_buildable_lookup[_moving_from] = _moving_id
	_grid_rotation_lookup[_moving_from] = _moving_rot
	_moving_node = null


## Objeto "movible" bajo el ratón aunque no esté en el grid (estaciones y
## generadores colocados a mano en la escena).
func _find_movable_under_mouse(mouse_world: Vector2) -> Node2D:
	var best: Node2D = null
	var best_d: float = 44.0
	for grp in ["workstations", "generators"]:
		for n in get_tree().get_nodes_in_group(grp):
			var n2: Node2D = n as Node2D
			if n2 == null or not is_instance_valid(n2) or not n2.visible:
				continue
			var d: float = n2.global_position.distance_to(mouse_world)
			if d < best_d:
				best_d = d
				best = n2
	return best


func _try_pick_for_move() -> void:
	var mouse_world: Vector2 = get_tree().current_scene.get_global_mouse_position()
	var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
	var node: Node2D = null
	if GridManager.is_cell_occupied(grid_pos):
		node = GridManager._occupied.get(grid_pos)
	if node == null or not is_instance_valid(node):
		# Fallback: estaciones/generadores de la escena (no registrados en grid).
		node = _find_movable_under_mouse(mouse_world)
		if node == null:
			return
		grid_pos = GridManager.world_to_grid(node.global_position)
	if _center_of.has(node):
		NotificationManager.post("Los edificios grandes no se mueven; demuélelo y reconstruye.", NotificationManager.Kind.INFO)
		return
	_moving_node = node
	_moving_from = grid_pos
	_moving_id = _grid_buildable_lookup.get(grid_pos, &"")
	_moving_cost = _grid_cost_lookup.get(grid_pos, 0)
	_moving_rot = _grid_rotation_lookup.get(grid_pos, 0.0)
	GridManager.remove_object(grid_pos)
	_grid_cost_lookup.erase(grid_pos)
	_grid_buildable_lookup.erase(grid_pos)
	_grid_rotation_lookup.erase(grid_pos)
	SolidBase.set_enabled(_moving_node, false)
	_clear_demolish_highlight()
	AudioManager.play_named(&"menu_select")


func _try_drop_moving() -> void:
	var mouse_world: Vector2 = get_tree().current_scene.get_global_mouse_position()
	var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
	var b: BuildableData = _find_buildable_by_id(_moving_id)
	if not _cell_ok_for(b, grid_pos):
		AudioManager.play_named(&"build_error")
		return
	_moving_node.global_position = GridManager.grid_to_world(grid_pos)
	_moving_node.modulate = Color.WHITE
	GridManager.place_object(grid_pos, _moving_node)
	_grid_cost_lookup[grid_pos] = _moving_cost
	_grid_buildable_lookup[grid_pos] = _moving_id
	_grid_rotation_lookup[grid_pos] = _moving_rot
	SolidBase.set_enabled(_moving_node, true)
	VFXManager.play(VFXManager.FX.BUILD, _moving_node.global_position)
	AudioManager.play_named(&"build_place")
	_moving_node = null


## ¿La celda vale para este buildable? (libre + dentro de zona permitida)
## Una parcela ocupa una celda, pero su dibujo mide casi tres: pegadas se tapaban.
## Solo se mira al poner o mover; las que ya estaban se quedan.
const PASO_PARCELA: int = 3

func _pisa_parcela(grid_pos: Vector2i, b: BuildableData) -> bool:
	if b == null or not (String(b.id).begins_with("build_generador_") or b.id == &"build_arboleda"):
		return false
	for g in get_tree().get_nodes_in_group("generators"):
		if g == _moving_node or g.is_queued_for_deletion():
			continue
		var d: Vector2i = (GridManager.world_to_grid(g.global_position) - grid_pos).abs()
		if maxi(d.x, d.y) < PASO_PARCELA:
			return true
	return false


func _cell_ok_for(b: BuildableData, grid_pos: Vector2i) -> bool:
	if _pisa_parcela(grid_pos, b):
		return false
	if GridManager.is_cell_occupied(grid_pos) or not Isla.firme(GridManager.grid_to_world(grid_pos)):
		return false
	var zone: GameEnums.ZoneType = GridManager.get_zone_type(grid_pos)
	if zone == GameEnums.ZoneType.NONE:
		return false
	if b != null and (not cabe_en(b, zone) or _estorba(grid_pos, b) != ""):
		return false
	# Misma regla de pared que al construir: mover no puede colar un barril
	# sobre el muro ni descolgar un cuadro al suelo.
	if b != null and GridManager.is_wall_cell(grid_pos) != (b.decoration_category == &"wall"):
		return false
	return true


func _try_rotate_existing() -> void:
	var mouse_world: Vector2 = get_tree().current_scene.get_global_mouse_position()
	var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
	if not GridManager.is_cell_occupied(grid_pos):
		return
	var node: Node2D = GridManager._occupied.get(grid_pos)
	var b: BuildableData = _find_buildable_by_id(_grid_buildable_lookup.get(grid_pos, &""))
	if b == null or b.size != Vector2i(1, 1):
		AudioManager.play_named(&"build_error")
		return
	var rot: float = fposmod(_grid_rotation_lookup.get(grid_pos, 0.0) + 90.0, 360.0)
	node.rotation_degrees = rot
	_grid_rotation_lookup[grid_pos] = rot
	AudioManager.play_named(&"menu_select")


func _try_demolish() -> void:
	var mouse_world: Vector2 = get_tree().current_scene.get_global_mouse_position()
	var grid_pos: Vector2i = GridManager.world_to_grid(mouse_world)
	if not GridManager.is_cell_occupied(grid_pos):
		return
	var node: Node2D = GridManager._occupied.get(grid_pos)
	if node == null or not is_instance_valid(node):
		GridManager._occupied.erase(grid_pos)
		return
	# Si el node a borrar es el highlighted, soltar referencia para no restaurar modulate post-free.
	if node == _demolish_highlight_node:
		_demolish_highlight_node = null
	# Objetos multi-celda: usar la celda central para lookups y liberar todo el área.
	var center: Vector2i = _center_of.get(node, grid_pos)
	var refund: int = int(_grid_cost_lookup.get(center, 30) * DEMOLISH_REFUND_RATIO)
	InventoryManager.devolver_monedas(refund)
	GridManager.remove_area(node)
	_grid_cost_lookup.erase(center)
	_grid_buildable_lookup.erase(center)
	_grid_rotation_lookup.erase(center)
	_center_of.erase(node)
	VFXManager.play(VFXManager.FX.BUILD, node.global_position)
	AudioManager.play_named(&"build_quita")
	building_demolished.emit(grid_pos, refund)
	NotificationManager.post("Edificio demolido. +%d ⚜ devueltos." % refund, NotificationManager.Kind.INFO)
	node.queue_free()


func _is_valid_placement(grid_pos: Vector2i) -> bool:
	if _current_buildable == null:
		return false
	if not GridManager.is_area_free(_footprint_anchor(grid_pos, _current_buildable.size), _current_buildable.size):
		return false
	if _pisa_parcela(grid_pos, _current_buildable):
		return false
	if InventoryManager.arcane_coins < _current_buildable.cost:
		return false
	var zone: GameEnums.ZoneType = GridManager.get_zone_type(grid_pos)
	# Regla universal: nada se coloca fuera de las zonas (NATURE/WORKSHOP/RECEPTION).
	if zone == GameEnums.ZoneType.NONE:
		return false
	# Buildables con allowed_zone definido solo van en esa zona específica.
	if not cabe_en(_current_buildable, zone) or _estorba(grid_pos, _current_buildable) != "":
		return false
	if not _pared_coherente(grid_pos) or not Isla.firme(GridManager.grid_to_world(grid_pos)):
		return false
	return true


## ¿Se puede poner en esa zona? Los adornos del taller valen también para la recepción:
## es el mismo edificio.
static func cabe_en(b: BuildableData, zona: GameEnums.ZoneType) -> bool:
	return b.allowed_zone in [GameEnums.ZoneType.NONE, zona] or (b.is_decorative \
			and b.allowed_zone == GameEnums.ZoneType.WORKSHOP and zona == GameEnums.ZoneType.RECEPTION)


## De la categoría «suelo», los que tienen bulto: no caben debajo de nada.
const DE_PIE: Array[StringName] = [&"deco_barril_deco", &"deco_caja_madera", &"deco_floor_lamp", &"deco_plant",
	&"deco_queue_rope", &"deco_straw_bed"]


## Lo que el edificio trae fijo: por qué no se puede poner ahí, o "". Una alfombra o un
## suelo sí pueden ir debajo.
func _estorba(grid_pos: Vector2i, b: BuildableData) -> String:
	if b.decoration_category == &"floor" and b.id not in DE_PIE:
		return ""
	var r := Rect2(_footprint_anchor(grid_pos, b.size) * GridManager.CELL_SIZE, b.size * GridManager.CELL_SIZE)
	if CustomerAI.MOSTRADOR.grow(-4.0).intersects(r):
		return "Ahí está el mostrador."
	if ZoneDoor.PIES.any(func(d): return d.grow(-4.0).intersects(r)):
		return "Ahí está el portal."
	if PuertaSalas.DELANTE.any(func(d): return d.grow(-4.0).intersects(r)):
		return "Por ahí se pasa a la otra sala."
	return ""


## La franja de ladrillo es pared, no suelo: un cuadro colgado en mitad de la
## sala y un barril flotando sobre el muro son el mismo error al revés.
func _pared_coherente(grid_pos: Vector2i) -> bool:
	var en_pared: bool = GridManager.is_wall_cell(grid_pos)
	var es_de_pared: bool = _current_buildable.decoration_category == &"wall"
	return en_pared == es_de_pared


func _placement_error(grid_pos: Vector2i) -> String:
	# Devuelve "" si OK, o motivo concreto del fallo. El orden del check es el
	# mismo que _is_valid_placement; ambos deben mantenerse en sincronía.
	if _current_buildable == null:
		return "Sin edificio seleccionado."
	if not GridManager.is_area_free(_footprint_anchor(grid_pos, _current_buildable.size), _current_buildable.size):
		return "Espacio ocupado."
	if _pisa_parcela(grid_pos, _current_buildable):
		return "Muy pegada a otra parcela: déjale su sitio."
	if InventoryManager.arcane_coins < _current_buildable.cost:
		return "Faltan %d ⚜ (tienes %d)." % [_current_buildable.cost, InventoryManager.arcane_coins]
	var zone: GameEnums.ZoneType = GridManager.get_zone_type(grid_pos)
	if zone == GameEnums.ZoneType.NONE:
		return "Fuera de zona. Construye dentro de Natural, Taller o Recepción."
	if not cabe_en(_current_buildable, zone):
		return "Este edificio solo va en la zona %s." % _zone_name(_current_buildable.allowed_zone)
	if _estorba(grid_pos, _current_buildable) != "":
		return _estorba(grid_pos, _current_buildable)
	if not _pared_coherente(grid_pos):
		if _current_buildable.decoration_category == &"wall":
			return "Esto se cuelga: llévalo a la franja de pared, arriba."
		return "Ahí está la pared. Solo se cuelgan cuadros y adornos de pared."
	if not Isla.firme(GridManager.grid_to_world(grid_pos)):
		return "Ahí hay roca." if Isla.letra(GridManager.grid_to_world(grid_pos)) == Isla.ROCA else "Ahí hay agua."
	return ""


## Contenedor donde viven todos los objetos colocados: el mismo World que
## tiene y_sort_enabled, para que ordenen por Y junto a personajes y workers.
func _object_parent() -> Node:
	var w: Node = get_tree().get_first_node_in_group("world_container")
	return w if w != null else get_tree().current_scene


func _zone_name(z: GameEnums.ZoneType) -> String:
	match z:
		GameEnums.ZoneType.NATURE: return "Natural"
		GameEnums.ZoneType.WORKSHOP: return "Taller"
		GameEnums.ZoneType.RECEPTION: return "Recepción"
		_: return "Otra"


func _try_place() -> void:
	if _ghost == null:
		return
	var grid_pos: Vector2i = GridManager.world_to_grid(_ghost.get_global_mouse_position())
	var err: String = _placement_error(grid_pos)
	if err != "":
		NotificationManager.post("🚫 %s" % err, NotificationManager.Kind.ALERT)
		AudioManager.play_named(&"build_error")
		return
	# Portales: colocación en pareja (A obligatorio + B para completar la compra).
	if _is_portal(_current_buildable):
		_try_place_portal(grid_pos)
		return
	if not InventoryManager.spend_coins(_current_buildable.cost):
		return
	var instance: Node2D = _current_buildable.scene.instantiate() as Node2D
	_apply_custom_id(instance, _current_buildable)
	_object_parent().add_child(instance)
	instance.global_position = GridManager.grid_to_world(grid_pos)
	instance.rotation_degrees = _ghost_rotation_deg
	GridManager.place_area(_footprint_anchor(grid_pos, _current_buildable.size), _current_buildable.size, instance)
	if _current_buildable.size != Vector2i(1, 1):
		_center_of[instance] = grid_pos
	_grid_cost_lookup[grid_pos] = _current_buildable.cost
	_grid_buildable_lookup[grid_pos] = _current_buildable.id
	_grid_rotation_lookup[grid_pos] = _ghost_rotation_deg
	_assign_zone_visual_group(instance, _current_buildable.allowed_zone)
	_attach_deco_solid(instance, _current_buildable)
	VFXManager.play(VFXManager.FX.BUILD, instance.global_position)
	_spawn_pop(instance)
	placement_completed.emit(_current_buildable, instance.global_position)
	# Si ya no alcanza para otra copia, salimos del modo obra: así no queda un
	# fantasma translúcido pegado al cursor ni un confuso "Faltan X" al siguiente clic.
	if InventoryManager.arcane_coins < _current_buildable.cost:
		exit_build_mode()
		return
	# Estilo Sims: seguimos en modo obra para colocar más copias sin reabrir el
	# menú. Mantenemos la rotación actual. Esc / clic derecho sale del modo.
	var keep_rot: float = _ghost_rotation_deg
	_respawn_ghost()
	_ghost_rotation_deg = keep_rot
	if _ghost != null:
		_ghost.rotation_degrees = keep_rot


func _is_portal(b: BuildableData) -> bool:
	return b != null and b.decoration_category == &"portal"


## Colocación en pareja: el primer clic pone el portal A (sin cobrar) y sigue en
## modo obra pidiendo el B; el segundo clic cobra el par, los enlaza y completa.
## Si se cancela (Esc/cambiar de herramienta) con solo A puesto, se deshace todo.
func _try_place_portal(grid_pos: Vector2i) -> void:
	if _portal_first_node == null:
		# Portal A: se coloca pero aún no se cobra ni se completa la compra.
		_portal_first_node = _instantiate_portal(grid_pos)
		_portal_first_grid = grid_pos
		_respawn_ghost()  # nuevo fantasma para el B; seguimos en modo obra
		AudioManager.play_named(&"build_place")
		NotificationManager.post("Portal A colocado. Ahora coloca su pareja (B). Esc para cancelar.", NotificationManager.Kind.INFO)
		return
	# Portal B: cobra el par completo y enlaza ambos.
	if not InventoryManager.spend_coins(_current_buildable.cost):
		return
	var b_node: Node2D = _instantiate_portal(grid_pos)
	var pid: int = _portal_pair_counter
	_portal_pair_counter += 1
	_portal_first_node.set(&"pair", b_node)
	_portal_first_node.set(&"pair_id", pid)
	b_node.set(&"pair", _portal_first_node)
	b_node.set(&"pair_id", pid)
	_grid_portal_pair[_portal_first_grid] = pid
	_grid_portal_pair[grid_pos] = pid
	VFXManager.play(VFXManager.FX.BUILD, b_node.global_position)
	placement_completed.emit(_current_buildable, b_node.global_position)
	# Limpiar el estado pendiente ANTES de continuar para no deshacer el par completo.
	_portal_first_node = null
	# Estilo Sims: seguimos en modo obra listos para colocar otra pareja (A→B).
	_respawn_ghost()
	NotificationManager.post("Portal creado. Coloca otra pareja o Esc para salir.", NotificationManager.Kind.INFO)


## Instancia un portal "vivo" y lo registra en el grid (sin cobrar).
func _instantiate_portal(grid_pos: Vector2i) -> Node2D:
	var instance: Node2D = _current_buildable.scene.instantiate() as Node2D
	instance.set(&"live", true)  # actúa como portal real (no como fantasma)
	_apply_custom_id(instance, _current_buildable)
	_object_parent().add_child(instance)
	instance.global_position = GridManager.grid_to_world(grid_pos)
	GridManager.place_area(_footprint_anchor(grid_pos, _current_buildable.size), _current_buildable.size, instance)
	_grid_cost_lookup[grid_pos] = _current_buildable.cost
	_grid_buildable_lookup[grid_pos] = _current_buildable.id
	_grid_rotation_lookup[grid_pos] = 0.0
	# Visibilidad según la zona REAL donde se colocó (allowed_zone es NONE = cualquiera).
	_assign_zone_visual_group(instance, GridManager.get_zone_type(grid_pos))
	_spawn_pop(instance)
	return instance


## Recrea el fantasma del buildable actual (para colocar el segundo portal).
func _respawn_ghost() -> void:
	if _ghost != null and is_instance_valid(_ghost):
		_ghost.queue_free()
	_ghost = _current_buildable.scene.instantiate() as Node2D
	if _ghost == null:
		return
	_apply_custom_id(_ghost, _current_buildable)
	_ghost.modulate = Color(1, 1, 1, 0.5)
	_ghost_rotation_deg = 0.0
	_ghost.rotation_degrees = 0.0
	_ghost.add_to_group(&"build_ghost")  # su _ready no debe registrarlo como objeto real
	for child in _ghost.get_children():
		if child is CollisionObject2D:
			(child as CollisionObject2D).input_pickable = false
	get_tree().current_scene.add_child(_ghost)


## Colisión de pies para decoraciones físicas (mesas, muebles, naturaleza).
## Alfombras/suelos y cosas de pared no bloquean el paso.
func _attach_deco_solid(instance: Node2D, b: BuildableData) -> void:
	if instance == null or b == null or not b.is_decorative:
		return
	if b.decoration_category != &"table" and b.decoration_category != &"nature":
		return
	var w: float = max(24.0, b.size.x * 32.0 * 0.6)
	SolidBase.attach(instance, Vector2(w, 14.0), Vector2(0, 4))


func _spawn_pop(instance: Node2D) -> void:
	# El objeto aparece con un "pop": tras un pequeño destello mágico crece con
	# rebote y hace flash. Deja ver primero la explosión de VFXManager.play(BUILD).
	if instance == null or not is_instance_valid(instance):
		return
	var base_scale: Vector2 = instance.scale
	instance.scale = Vector2.ZERO
	instance.modulate = Color(1.9, 1.9, 2.2, 0.0)  # brillante y transparente
	var tw: Tween = instance.create_tween()
	tw.tween_interval(0.08)
	tw.set_parallel(true)
	tw.tween_property(instance, "scale", base_scale, 0.30) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(instance, "modulate", Color(1, 1, 1, 1), 0.34)


func _assign_zone_visual_group(node: Node, zone: int) -> void:
	# ponytail: 3 grupos mutuamente exclusivos por zona.
	var grp: StringName = &""
	var zone_name: StringName = &""
	match zone:
		GameEnums.ZoneType.NATURE:
			grp = &"natural_visual"
			zone_name = &"natural"
		GameEnums.ZoneType.WORKSHOP:
			grp = &"taller_visual"
			zone_name = &"taller"
		GameEnums.ZoneType.RECEPTION:
			grp = &"recepcion_visual"
			zone_name = &"recepcion"
	if grp == &"":
		return
	node.add_to_group(grp)
	# Todo lo que se planta en el Patio proyecta sombra con el sol. Se engancha
	# aquí porque es el único punto por el que pasan TODAS las colocaciones
	# (menú, copia, portal); antes solo tenían sombra los props del scatter
	# inicial, así que una torreta recién puesta se veía flotando.
	if zone == GameEnums.ZoneType.NATURE and node is Node2D:
		var sombras: Node = get_tree().get_first_node_in_group("sun_shadows")
		if sombras != null and sombras.has_method("registrar"):
			sombras.registrar(node as Node2D)
	var cam = get_tree().get_first_node_in_group("zone_camera")
	if cam != null and cam.has_method("get_current_zone"):
		# Taller y recepción se ven a la vez.
		node.visible = (cam.get_current_zone().name == &"natural") == (zone_name == &"natural")


func _find_buildable_by_id(id: StringName) -> BuildableData:
	for b in _catalog:
		if b != null and b.id == id:
			return b
	return null


## Lo que sobrevive a un prestigio: lo de serie y lo regalado, que su historia ya no se
## repite. Lo que abre un estudio o el tamaño del patio se vuelve a ganar.
func lo_que_queda() -> Array:
	return _unlocked_buildables.filter(func(b):
		return b != null and b.min_natural_level == 0 \
				and not ResearchManager._all_research.any(func(r): return r.buildable_to_unlock == b))


func reset_for_prestige() -> void:
	# Despawn cada building colocado y limpia el grid.
	for grid_pos in _grid_buildable_lookup.keys():
		var node = GridManager._occupied.get(grid_pos)
		if node != null and is_instance_valid(node):
			node.queue_free()
	_grid_buildable_lookup.clear()
	_grid_cost_lookup.clear()
	_grid_rotation_lookup.clear()
	GridManager._occupied.clear()
	patio_sembrado = 0   # al volver a entrar, el patio renace
	var regalos: Array = lo_que_queda()
	_unlocked_buildables.clear()
	unlock_default_buildables(_catalog)
	for b in regalos:
		unlock_buildable(b, true)
	exit_build_mode()
	exit_demolish_mode()


## OJO al orden de las comprobaciones aquí dentro. Asignar una instancia ya
## liberada a una variable TIPADA lanza "Trying to assign invalid previously
## freed instance", y como esto corre dentro de save_game(), la excepción
## abortaba la función y el juego guardaba `build: {}` — es decir, PERDÍA las
## 341 construcciones del jugador. Pasa en cuanto un ogro del Asedio destruye
## una torreta: el nodo se libera pero su celda sigue en los diccionarios.
##
## Por eso se purgan las celdas muertas antes de recorrerlas, y el nodo se lee
## sin tipar hasta comprobar que sigue vivo.
func get_save_state() -> Dictionary:
	_purgar_celdas_muertas()
	var placed: Array = []
	for grid_pos in _grid_buildable_lookup.keys():
		var entry: Dictionary = {
			"id": String(_grid_buildable_lookup[grid_pos]),
			"x": grid_pos.x,
			"y": grid_pos.y,
			"cost": _grid_cost_lookup.get(grid_pos, 0),
			"rot": _grid_rotation_lookup.get(grid_pos, 0.0),
			"pair": _grid_portal_pair.get(grid_pos, -1),
		}
		# Nivel de mejora de defensas del asedio (torretas/trampas).
		var crudo = GridManager._occupied.get(grid_pos)   # SIN tipar: puede estar liberado
		var node: Node = crudo if is_instance_valid(crudo) else null
		if node != null and node.has_method("get_upgrade_level"):
			entry["level"] = node.get_upgrade_level()
		# Estado de parcelas/generadores (nivel de mejora y efectos). Las estaciones
		# NO se tocan aquí: las restaura WorkstationManager por grid_pos.
		if node != null and node.is_in_group("generators") \
				and node.has_method("get_state_dict"):
			entry["gen_state"] = node.get_state_dict()
		placed.append(entry)
	var unlocked_ids: Array = []
	for b in _unlocked_buildables:
		if b != null:
			unlocked_ids.append(String(b.id))
	return {"placed": placed, "unlocked": unlocked_ids, "patio": patio_sembrado}


func load_save_state(data: Dictionary) -> void:
	# Los saves sin la marca ya traían el decorado si hay algún árbol guardado.
	var con_arboles: bool = data.get("placed", []).any(
			func(e): return String(e.get("id", "")).begins_with("deco_tree_"))
	patio_sembrado = int(data.get("patio", 1 if con_arboles else 0))
	# Reaplicar unlocks.
	for sid in data.get("unlocked", []):
		var b := _find_buildable_by_id(StringName(sid))
		if b != null:
			unlock_buildable(b)
	# Reinstanciar buildings sin re-cobrar coins (ya pagados en la sesión original).
	for entry in data.get("placed", []):
		var b := _find_buildable_by_id(StringName(entry.get("id", "")))
		if b == null or b.scene == null:
			continue
		var grid_pos := Vector2i(int(entry.get("x", 0)), int(entry.get("y", 0)))
		if not GridManager.is_area_free(_footprint_anchor(grid_pos, b.size), b.size):
			continue
		var instance: Node2D = b.scene.instantiate() as Node2D
		if instance == null:
			continue
		var is_portal: bool = _is_portal(b)
		if is_portal:
			instance.set(&"live", true)  # antes de add_child para que _ready lo cablee
			instance.set(&"pair_id", int(entry.get("pair", -1)))
		_apply_custom_id(instance, b)
		_object_parent().add_child(instance)
		instance.global_position = GridManager.grid_to_world(grid_pos)
		var rot: float = float(entry.get("rot", 0.0))
		instance.rotation_degrees = rot
		GridManager.place_area(_footprint_anchor(grid_pos, b.size), b.size, instance)
		if b.size != Vector2i(1, 1):
			_center_of[instance] = grid_pos
		_grid_cost_lookup[grid_pos] = int(entry.get("cost", b.cost))
		_grid_buildable_lookup[grid_pos] = b.id
		_grid_rotation_lookup[grid_pos] = rot
		if is_portal:
			_grid_portal_pair[grid_pos] = int(entry.get("pair", -1))
			_portal_pair_counter = maxi(_portal_pair_counter, int(entry.get("pair", -1)) + 1)
			_assign_zone_visual_group(instance, GridManager.get_zone_type(grid_pos))
		else:
			# Manda dónde ESTÁ, no la zona de su ficha: la paja y los troncos del
			# patio son fichas de taller y desaparecían al recargar. Se mira el mapa
			# entero porque el nivel del patio aún no se ha cargado.
			var en_patio: bool = ZoneExpansionManager.map_rect().has_point(instance.global_position)
			_assign_zone_visual_group(instance,
					GameEnums.ZoneType.NATURE if en_patio else b.allowed_zone)
			_attach_deco_solid(instance, b)
		# Restaura el nivel de mejora de defensas del asedio (sin cobrar).
		var lvl: int = int(entry.get("level", 1))
		if lvl > 1 and instance.has_method("set_upgrade_level"):
			instance.set_upgrade_level(lvl)
		# Restaura el estado de las parcelas/generadores (nivel de mejora y efectos).
		if entry.has("gen_state") and instance.has_method("apply_state_dict"):
			instance.apply_state_dict(entry["gen_state"])
	_subir_adornos_a_la_pared()
	_recolocar_faroles()


## Los faroles de serie: dónde salían antes, en mitad del suelo -> dónde van ahora. En la
## recepción, junto a la chimenea (el del comienzo) y la otra ventana; en el taller y el
## patio, a los lados de la puerta del fondo y del arco.
const FAROLES: Dictionary = {
	Vector2i(0, -1): Vector2i(0, -4), Vector2i(-19, -1): Vector2i(-20, -4),
	Vector2i(-53, -1): Vector2i(-43, -4), Vector2i(-30, -1): Vector2i(-40, -4),
	Vector2i(-245, -3): Vector2i(-226, 1), Vector2i(-226, -3): Vector2i(-221, 1),
}


## En partidas de antes, los que siguen donde salieron (gratis y sin mover) van a su sitio.
func _recolocar_faroles() -> void:
	var b := _find_buildable_by_id(&"deco_lantern")
	for desde in FAROLES:
		if _grid_buildable_lookup.get(desde, &"") == &"deco_lantern" and int(_grid_cost_lookup.get(desde, 0)) == 0 \
				and not GridManager.is_cell_occupied(FAROLES[desde]):
			_reubicar(desde, FAROLES[desde], b)


## Los adornos de pared de las partidas anteriores a la franja de muro están
## clavados en mitad del suelo: cuando se colocaron no había otro sitio. Al
## cargar los subimos al muro de SU zona, a la columna libre más cercana, para
## que el cuadro suba en vertical en vez de cruzar la sala.
##
## Es idempotente y por eso no lleva bandera de "ya migrado": lo que ya cuelga
## del muro cumple `is_wall_cell` y la primera comprobación lo salta. Lo que se
## quede en el suelo (patio Natural, que no tiene muro, o muro lleno) se avisa,
## nunca se borra ni se teletransporta a otra zona.
func _subir_adornos_a_la_pared() -> void:
	var subidos: int = 0
	var sin_sitio: int = 0
	for grid_pos in _grid_buildable_lookup.keys():
		var b := _find_buildable_by_id(_grid_buildable_lookup[grid_pos])
		if b == null or b.decoration_category != &"wall":
			continue
		# Los que quedarían detrás del arco del portal se cuelgan al lado.
		if GridManager.is_wall_cell(grid_pos) and _estorba(grid_pos, b) == "":
			continue
		var hueco: Array = _hueco_en_la_pared(grid_pos, b)
		if hueco.is_empty():
			sin_sitio += 1
			continue
		if _reubicar(grid_pos, hueco[0], b):
			subidos += 1
		else:
			sin_sitio += 1
	if subidos > 0:
		print("[Build] %d adornos de pared subidos al muro." % subidos)
		NotificationManager.post(
			"He recolocado %d adornos de pared." % subidos,
			NotificationManager.Kind.INFO)
	if sin_sitio > 0:
		print("[Build] %d adornos de pared se quedan en el suelo (sin muro o sin hueco)." % sin_sitio)


## Celda libre del muro más cercana a `desde`, o [] si no hay sitio. Devuelve
## un array porque Vector2i no tiene valor nulo y cualquier centinela numérico
## sería una celda válida del grid.
func _hueco_en_la_pared(desde: Vector2i, b: BuildableData) -> Array:
	# La zona donde está ahora manda: un cuadro del taller sube al muro del
	# taller. Si cayó fuera de toda zona, se usa la que su ficha le asigna.
	var rect: Rect2 = GridManager.get_wall_rect(GridManager.get_zone_type(desde))
	if rect.size == Vector2.ZERO:
		rect = GridManager.get_wall_rect(b.allowed_zone)
	if rect.size == Vector2.ZERO:
		return []
	var fila: int = GridManager.world_to_grid(rect.position + rect.size * 0.5).y
	var izq: int = GridManager.world_to_grid(rect.position).x
	var der: int = GridManager.world_to_grid(rect.end - Vector2.ONE).x
	var centro: int = clampi(desde.x, izq, der)
	# Búsqueda en abanico desde su columna actual: primero justo encima, luego
	# alternando a un lado y al otro.
	for d in range(0, der - izq + 1):
		for col in ([centro] if d == 0 else [centro - d, centro + d]):
			if col < izq or col > der:
				continue
			var destino := Vector2i(col, fila)
			var ancla: Vector2i = _footprint_anchor(destino, b.size)
			if ancla.x < izq or ancla.x + b.size.x - 1 > der:
				continue
			if GridManager.is_area_free(ancla, b.size) and _estorba(destino, b) == "":
				return [destino]
	return []


## Mueve una construcción ya colocada de una celda a otra, con sus tres
## diccionarios y su ocupación en el grid. No cobra ni reembolsa nada.
func _reubicar(desde: Vector2i, hasta: Vector2i, b: BuildableData) -> bool:
	var crudo = GridManager._occupied.get(desde)   # SIN tipar: puede estar liberado
	if not is_instance_valid(crudo):
		return false
	var nodo: Node2D = crudo
	GridManager.remove_area(nodo)
	GridManager.place_area(_footprint_anchor(hasta, b.size), b.size, nodo)
	nodo.global_position = GridManager.grid_to_world(hasta)
	_grid_buildable_lookup[hasta] = _grid_buildable_lookup[desde]
	_grid_cost_lookup[hasta] = _grid_cost_lookup.get(desde, b.cost)
	_grid_rotation_lookup[hasta] = _grid_rotation_lookup.get(desde, 0.0)
	_grid_buildable_lookup.erase(desde)
	_grid_cost_lookup.erase(desde)
	_grid_rotation_lookup.erase(desde)
	if _center_of.has(nodo):
		_center_of[nodo] = hasta
	return true
