class_name Workstation
extends Node2D

signal craft_started(recipe: RecipeData)
signal craft_progress(recipe: RecipeData, percent: float)
signal craft_completed(recipe: RecipeData)
signal queue_changed(size: int)
signal upgraded(new_level: int)

## Cola de crafteo manual: al pulsar "craftear" varias veces se encolan los
## crafteos (ya pagados) y se encadenan solos, sin esperar a que termine cada uno.
const MAX_QUEUE: int = 10

@export var station_type: GameEnums.StationType = GameEnums.StationType.CAULDRON
@export var available_recipes: Array[RecipeData] = []

@export_group("Upgrades")
@export var crafting_time_multiplier: float = 1.0
@export var current_level: int = 1
@export var upgrade_cost: int = 100
const UPGRADE_TIME_REDUCTION: float = 0.85
const UPGRADE_COST_MULTIPLIER: float = 1.75
const MAX_LEVEL: int = 5

var _current_recipe: RecipeData = null
var _is_crafting: bool = false
var _craft_timer: float = 0.0
var _queue: Array[RecipeData] = []
## Toque mágico (ver ToqueMagico): calidad de lo que se está haciendo.
var calidad: int = 0
var tocado: bool = false      ## ya se dio el toque a esta tanda
var en_toque: bool = false    ## alguien está con el gesto: el crafteo le espera
var _tanda: int = 0           ## cuántos de la cola heredan la calidad
const ESPERA_TOQUE: float = 8.0
var _fx: OficioFx = null
## Override por-estación del auto-craft. Cuando IdleAutomationManager itera
## stations, se salta las que tengan esto en false. El toggle global de
## auto_craft sigue funcionando; este es un filtro fino encima.
var auto_craft_enabled: bool = true

signal auto_craft_changed(enabled: bool)

# Idle "respiración" del sprite — más sutil cuando idle, más intenso al craftear.
var _bob_time: float = 0.0
var _sprite: Node2D = null
var _sprite_base_y: float = 0.0
var _sprite_base_scale: Vector2 = Vector2.ONE

var _encima: bool = false   ## el ratón está sobre ella
const REVISAR: float = 0.5
var _revisa: float = randf() * REVISAR
var _util: bool = false     ## parada, y con ingredientes para algo que espera un cliente
var amigos: Array = []      ## muebles que le van bien y tiene cerca (ver Amigos)
var _voz: VozOficio = null


func _ready() -> void:
	# Fantasma de construcción (preview que sigue al cursor): solo visual. NO debe
	# registrarse como workstation ni tener colisión, o contamina WorkstationManager
	# y el auto-craft, y deja una forja "fantasma" pegada al cursor.
	if is_in_group(&"build_ghost"):
		set_process(false)
		return
	add_to_group("workstations")
	WorkstationManager.register(self)
	# Colisión de pies: los personajes no atraviesan la estación. El mostrador
	# queda libre para que los clientes lleguen sin chocar.
	if station_type != GameEnums.StationType.COUNTER:
		SolidBase.attach(self, Vector2(44, 16), Vector2(0, 6))
	var area: Area2D = get_node_or_null("Area2D") as Area2D
	if area != null:
		area.input_event.connect(_on_area_input_event)
		area.mouse_entered.connect(_on_hover_enter)
		area.mouse_exited.connect(_on_hover_exit)
	_sprite = get_node_or_null("AnimatedSprite2D")
	if _sprite == null:
		_sprite = get_node_or_null("Sprite2D")
	if _sprite != null:
		_sprite_base_y = _sprite.position.y
		_sprite_base_scale = _sprite.scale
		_bob_time = randf() * TAU  # offset así no se sincronizan todas
	if station_type != GameEnums.StationType.COUNTER:
		_fx = OficioFx.new(self)
		add_child(_fx)
		_voz = VozOficio.new(station_type)
		add_child(_voz)
		BuildManager.placement_completed.connect(_al_colocar)
	_vestir()


## Los dibujos de cada estación al nivel 3 y al 5 (tools/objetos/estaciones.py).
static var _trajes: Dictionary = {}
static var _altos: Dictionary = {}   ## lo que sube el dibujo desde su centro


func _vestir() -> void:
	var g: int = 2 if current_level >= MAX_LEVEL else (1 if current_level >= 3 else 0)
	if _sprite == null or _fx == null:
		return
	if not _sprite.has_meta(&"base"):
		_sprite.set_meta(&"base", _sprite.sprite_frames if _sprite is AnimatedSprite2D else _sprite.texture)
	var base: Resource = _sprite.get_meta(&"base")
	var animada: bool = base is SpriteFrames
	var hoja: Texture2D = base.get_frame_texture(&"idle", 0).atlas if animada else base
	var clave := "%s_%d" % [hoja.resource_path.get_basename(), g]
	var traje: Resource = base
	if g > 0:
		if not _trajes.has(clave):
			var t: Texture2D = load(clave + ".png")
			_trajes[clave] = _tira(base, t) if animada else t
		traje = _trajes[clave]
	if animada:
		_sprite.sprite_frames = traje
		_sprite.play(&"idle")
	else:
		_sprite.texture = traje
	if not _altos.has(clave):
		var img: Image = (traje.get_frame_texture(&"idle", 0) if animada else traje).get_image()
		_altos[clave] = img.get_height() * 0.5 - img.get_used_rect().position.y
	_fx.alto = _altos[clave] * _sprite_base_scale.y - _sprite_base_y


static func _tira(base: SpriteFrames, hoja: Texture2D) -> SpriteFrames:
	var sf := SpriteFrames.new()
	sf.add_animation(&"idle")
	sf.set_animation_speed(&"idle", base.get_animation_speed(&"idle"))
	var n: int = base.get_frame_count(&"idle")
	for i in n:
		var a := AtlasTexture.new()
		a.atlas = hoja
		a.region = Rect2(i * hoja.get_width() / float(n), 0, hoja.get_width() / float(n), hoja.get_height())
		sf.add_frame(&"idle", a)
	return sf


## Lo que no hace falta mirar en cada fotograma: si puede hacer algo que alguien espera,
## qué muebles tiene cerca y si le toca sonar (de cada tipo, una).
func _revisar() -> void:
	_util = not _is_crafting and _hace_algo_pedido()
	amigos = Amigos.cerca(self, station_type)
	if _voz != null:
		var otras: Array = WorkstationManager.get_by_type(station_type).filter(func(e): return e._is_crafting)
		_voz.suena(not otras.is_empty() and otras[0] == self)


func _al_colocar(b: BuildableData, _pos: Vector2) -> void:
	var antes: int = amigos.size()
	_revisar()
	if amigos.size() > antes:
		FloatingText.spawn(self, "Con %s, %s" % [b.display_name, Amigos.extra(amigos)], UIPalette.OK)


func _on_hover_enter() -> void:
	_encima = true
	_refresh_hover()
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND)
	if _sprite != null:
		_sprite.self_modulate = Color(1.18, 1.18, 1.18)


func _on_hover_exit() -> void:
	_encima = false
	Cartel.quitar(self)
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	if _sprite != null:
		_sprite.self_modulate = Color.WHITE


func _refresh_hover() -> void:
	if _fx == null:
		return
	var que: Dictionary = {"titulo": "%s · Nv %d" % [_station_display_name(), current_level]}
	if _is_crafting and _current_recipe != null:
		var total: float = _total_craft_time()
		que.icono = _current_recipe.output_item.icon if _current_recipe.output_item != null else null
		que.detalle = _current_recipe.display_name + (" · y %d más" % _queue.size() if not _queue.is_empty() else "")
		que.barra = clampf(_craft_timer / maxf(total, 0.01), 0.0, 1.0)
	elif _has_craftable_recipe():
		que.detalle = "Lista para trabajar"
		que.color = UIPalette.OK
	else:
		que.detalle = "Faltan ingredientes"
		que.color = UIPalette.TEXT_DIM
	if current_level < MAX_LEVEL:
		que.nota = "Mejorar: %s monedas" % NumFormat.short(upgrade_cost)
		que.color_nota = UIPalette.GOLD if InventoryManager.arcane_coins >= upgrade_cost else UIPalette.TEXT_DIM
	if not amigos.is_empty():
		que.extra = Amigos.nota(amigos)
	Cartel.poner(self, _fx.alto, que)


func _station_display_name() -> String:
	match station_type:
		GameEnums.StationType.CAULDRON: return "Caldero"
		GameEnums.StationType.MYSTIC_FORGE: return "Forja"
		GameEnums.StationType.ENCHANTING_TABLE: return "Encantamiento"
		GameEnums.StationType.SCRIBE_DESK: return "Escritorio"
		GameEnums.StationType.SUMMONING_CIRCLE: return "Invocación"
		GameEnums.StationType.ARCANE_LIBRARY: return "Biblioteca"
		GameEnums.StationType.ASTRO_OBSERVATORY: return "Observatorio"
		_: return "Estación"


func _on_area_input_event(_viewport: Node, event: InputEvent, _shape_idx: int) -> void:
	# En modo obra (colocar/mover/rotar/demoler) la estación es un objeto más:
	# no abrir su panel; el clic lo gestiona BuildManager.
	if BuildManager.is_active() or BuildManager.is_move_active() \
			or BuildManager.is_rotate_active() or BuildManager.is_demolish_active() \
			or BuildManager.is_copy_active():
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		WorkstationManager.workstation_clicked.emit(self)


func _exit_tree() -> void:
	WorkstationManager.unregister(self)


## Tiempo total de crafteo con las mejoras del local aplicadas (velocidad).
func _total_craft_time() -> float:
	return tiempo_de(_current_recipe) if _current_recipe != null else 0.0


func tiempo_de(recipe: RecipeData) -> float:
	var t: float = recipe.crafting_time * crafting_time_multiplier / EmporiumUpgradeManager.craft_speed_multiplier() / (1.0 + Amigos.EXTRA * amigos.size())
	# La primera poción, sin prisa: que dé tiempo a ver el botón de remover.
	return maxf(t, 12.0) if TutorialManager.current_step == TutorialManager.Step.CRAFT_POWDER else t


func _process(delta: float) -> void:
	_revisa -= delta
	if _revisa <= 0.0:
		_revisa = REVISAR
		_revisar()
	_apply_idle_bob(delta)
	if _encima:
		_refresh_hover()
	if not _is_crafting or _current_recipe == null:
		return
	_craft_timer += delta
	var total: float = _total_craft_time()
	craft_progress.emit(_current_recipe, clamp(_craft_timer / total, 0.0, 1.0))
	if _craft_timer >= total + (ESPERA_TOQUE if en_toque else 0.0):
		_finish_craft()


func _apply_idle_bob(delta: float) -> void:
	if _sprite == null:
		return
	_bob_time += delta
	# Idle: amplitude pequeño y frecuencia lenta (respiración)
	# Crafteando: amplitude mayor y frecuencia más rápida (esfuerzo)
	var amp: float = 2.5 if _is_crafting else 1.0
	var freq: float = 4.0 if _is_crafting else 1.6
	_sprite.position.y = _sprite_base_y + sin(_bob_time * freq) * amp
	# Halo dorado solo si ahora mismo puede hacer algo que espera un cliente.
	if _util and not _is_crafting:
		var pulse: float = 0.5 + 0.5 * sin(_bob_time * 3.0)
		_sprite.modulate = Color(1.0, 1.0, 1.0).lerp(Color(1.35, 1.20, 0.75), pulse * 0.55)
	elif _sprite.modulate != Color.WHITE:
		_sprite.modulate = Color.WHITE


func _hace_algo_pedido() -> bool:
	return get_filtered_recipes().any(func(r): return Demanda.quien_espera(r.output_item) != "" \
			and InventoryManager.has_items(r.get_ingredient_pairs()))


func _has_craftable_recipe() -> bool:
	for r in get_filtered_recipes():
		if r != null and InventoryManager.has_items(r.get_ingredient_pairs()):
			return true
	return false


func get_filtered_recipes() -> Array[RecipeData]:
	# Combina recetas pre-asignadas (Inspector) y desbloqueadas globalmente
	# por el RecipeManager, sin duplicados.
	var result: Array[RecipeData] = []
	for r in available_recipes:
		if r != null and r.required_station_type == station_type:
			result.append(r)
	for r in RecipeManager.get_unlocked_for_station(station_type):
		if r not in result:
			result.append(r)
	return result


func is_ready_to_work() -> bool:
	return not _is_crafting


func start_craft(recipe: RecipeData) -> bool:
	if recipe == null:
		return false
	if recipe.required_station_type != station_type:
		return false
	# Cola llena (el crafteo activo + los pendientes): no aceptamos más.
	if _is_crafting and _queue.size() >= MAX_QUEUE:
		return false
	# Pagamos los ingredientes al ENCOLAR: cada clic es un crafteo ya pagado, así
	# la cola es predecible y no compite por recursos que otro consuma entre medias.
	if not InventoryManager.consume_items(recipe.get_ingredient_pairs()):
		return false
	if _is_crafting:
		_queue.append(recipe)
		queue_changed.emit(_queue.size())
		return true
	_begin_craft(recipe)
	return true


## Arranca un crafteo cuyos ingredientes YA se consumieron (inmediato o desde cola).
func _begin_craft(recipe: RecipeData) -> void:
	_current_recipe = recipe
	_is_crafting = true
	_craft_timer = 0.0
	craft_started.emit(recipe)


## Saca un encargo de la cola y devuelve lo que llevaba. False si no cabe en la bolsa.
func quitar_de_cola(i: int) -> bool:
	if i < 0 or i >= _queue.size():
		return false
	var lleva: Array = _queue[i].get_ingredient_pairs()
	if InventoryManager.get_total_count() + lleva.reduce(func(n, p): return n + p.qty, 0) > InventoryManager.max_capacity:
		return false
	_queue.remove_at(i)
	if i < _tanda:
		_tanda -= 1
	for p in lleva:
		InventoryManager.add_item(p.item, p.qty)
	queue_changed.emit(_queue.size())
	return true


## La calidad vale para lo que está en marcha y lo igual que ya espere en cola.
func dar_toque(cual: int) -> void:
	en_toque = false
	if not _is_crafting or tocado:
		return
	tocado = true
	calidad = cual
	_tanda = 0
	for r in _queue:
		if r != _current_recipe:
			break
		_tanda += 1


## Cuántas de esta receta hay en marcha o en cola.
func haciendo(receta: RecipeData) -> int:
	return int(_current_recipe == receta) + _queue.count(receta)


func carga() -> int:
	return int(_is_crafting) + _queue.size()


func get_queue_size() -> int:
	return _queue.size()


func _finish_craft() -> void:
	if _current_recipe != null and _current_recipe.output_item != null:
		InventoryManager.add_item(_current_recipe.output_item, _current_recipe.output_quantity, calidad)
		StatsManager.bump("items_crafted_total", _current_recipe.output_quantity)
		# Feedback: se ve QUÉ salió del caldero (cierra el bucle a la vista).
		FloatingText.spawn(self, "+%d %s%s" % [_current_recipe.output_quantity, _current_recipe.output_item.display_name,
			["", " · buena", " · perfecta"][calidad]], [Color(0.82, 0.68, 1.0), UIPalette.OK, UIPalette.GOLD][calidad])
	var finished: RecipeData = _current_recipe
	_current_recipe = null
	_is_crafting = false
	_craft_timer = 0.0
	VFXManager.play(VFXManager.FX.CRAFT_DONE, global_position)
	if station_type == GameEnums.StationType.MYSTIC_FORGE:
		AudioManager.play_named(&"forge")
	else:
		AudioManager.play_named(&"bubble")
	_play_finish_pop()
	craft_completed.emit(finished)
	# Encadenar la cola manual: el siguiente crafteo (ya pagado) arranca solo.
	en_toque = false
	if _tanda > 0 and not _queue.is_empty():
		_tanda -= 1
	else:
		calidad = 0
		tocado = false
		_tanda = 0
	if not _queue.is_empty():
		_begin_craft(_queue.pop_front())
		queue_changed.emit(_queue.size())


## Un respingo al darle un toque.
func golpecito(suena: bool = true) -> void:
	_play_finish_pop()
	if suena:
		AudioManager.play_named(&"forge" if station_type == GameEnums.StationType.MYSTIC_FORGE else &"bubble")


func _play_finish_pop() -> void:
	# Squash & stretch sutil al completar — el caldero "salta" con satisfacción.
	if _sprite == null:
		return
	var tw := create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(_sprite, "scale", _sprite_base_scale * 1.18, 0.12)
	tw.tween_property(_sprite, "scale", _sprite_base_scale, 0.20)


func get_state_dict() -> Dictionary:
	# Serializa el estado mutable de la station. La identidad (qué station es)
	# la resuelve WorkstationManager por grid_pos, no por esta dict.
	var recipe_id: String = ""
	if _is_crafting and _current_recipe != null:
		recipe_id = String(_current_recipe.id)
	var queue_ids: Array = []
	for r in _queue:
		if r != null:
			queue_ids.append(String(r.id))
	return {
		"level": current_level,
		"time_mult": crafting_time_multiplier,
		"upgrade_cost": upgrade_cost,
		"crafting": _is_crafting,
		"recipe_id": recipe_id,
		"craft_timer": _craft_timer,
		"auto_craft": auto_craft_enabled,
		"queue": queue_ids,
		"calidad": [calidad, int(tocado), _tanda],
	}


func apply_state_dict(d: Dictionary) -> void:
	current_level = int(d.get("level", 1))
	crafting_time_multiplier = float(d.get("time_mult", 1.0))
	upgrade_cost = int(d.get("upgrade_cost", upgrade_cost))
	_vestir()
	auto_craft_enabled = bool(d.get("auto_craft", true))
	var cal: Array = d.get("calidad", [0, 0, 0])
	calidad = int(cal[0])
	tocado = bool(int(cal[1]))
	_tanda = int(cal[2])
	if bool(d.get("crafting", false)):
		var rid: String = d.get("recipe_id", "")
		if rid != "":
			var recipe: RecipeData = RecipeManager.find_recipe_by_id(StringName(rid))
			if recipe != null:
				_current_recipe = recipe
				_is_crafting = true
				_craft_timer = float(d.get("craft_timer", 0.0))
				craft_started.emit(recipe)
	# Restaurar la cola manual (crafteos ya pagados antes de guardar).
	_queue.clear()
	for qid in d.get("queue", []):
		var qr: RecipeData = RecipeManager.find_recipe_by_id(StringName(qid))
		if qr != null:
			_queue.append(qr)
	# Si quedó cola sin crafteo activo (caso raro), arrancar el primero.
	if not _is_crafting and not _queue.is_empty():
		_begin_craft(_queue.pop_front())
	if not _queue.is_empty():
		queue_changed.emit(_queue.size())


func set_auto_craft(enabled: bool) -> void:
	if auto_craft_enabled == enabled:
		return
	auto_craft_enabled = enabled
	auto_craft_changed.emit(enabled)


func try_upgrade() -> bool:
	if current_level >= MAX_LEVEL:
		return false
	if not InventoryManager.spend_coins(upgrade_cost):
		return false
	current_level += 1
	crafting_time_multiplier *= UPGRADE_TIME_REDUCTION
	upgrade_cost = int(upgrade_cost * UPGRADE_COST_MULTIPLIER)
	_vestir()
	VFXManager.play(VFXManager.FX.UPGRADE, global_position)
	StatsManager.bump("upgrades_done", 1)
	upgraded.emit(current_level)
	return true
