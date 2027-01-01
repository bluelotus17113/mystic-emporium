extends Camera2D
## Controla la cámara para alternar entre las 3 zonas. Cada zona tiene su centro y zoom.
## El switch se hace con flechas A/D, Q/E, o botones de la HUD.

signal zone_changed(zone_name: StringName)

# ponytail: Natural usa pos/zoom dinámicos vía _refresh_natural_zone() del manager.
# Los valores aquí son fallback iniciales.
var ZONES: Array = [
	{"name": &"natural",   "label": "Patio Natural", "pos": Vector2(-6000, 0), "zoom": 1.5},
	{"name": &"taller",    "label": "Taller",        "pos": Vector2(-1315, 0), "zoom": 1.15},
	{"name": &"recepcion", "label": "Recepción",     "pos": Vector2(-300, 0),  "zoom": 1.3},
]

const TWEEN_DURATION: float = 0.45
const PAN_BOUND_MARGIN: float = 200.0  ## cuánto puedes salirte del rect de la zona
const EDGE_SCROLL_MARGIN: float = 35.0  ## px desde el borde para activar pan automático
const EDGE_SCROLL_SPEED: float = 900.0  ## world units / seg (compensado por zoom)
const ZOOM_STEP: float = 1.12
const MIN_ZOOM: float = 0.25
const MAX_ZOOM: float = 2.5
const EXTERIOR_ZOOM: float = 0.74
const EXTERIOR_POS := Vector2(-850, -20)
const EXTERIOR_MAX := Vector2(3400, 1580)  ## lo más que cabe sin ver el borde de la villa
const TABIQUE_X: float = -768.0            ## entre el taller y la recepción
const NITIDO: float = 1.5                  ## el zoom del modo compañero: un punto, dos píxeles justos
const EDIFICIO := Rect2(-1880, -250, 2072, 490)   ## taller y recepción con sus muros
## Lo que tapa el cajón a la derecha, en unidades de mundo: se encuadra en lo que queda libre.
static var tapado: float = 0.0

var _current_index: int = 1  ## arranca en Taller (centro)
var _tween: Tween = null
var _is_panning: bool = false
var follow_protagonist: bool = false
var _cerca: float = 2.1
var follow_target: Node2D = null  ## nodo a seguir (protagonista o worker)
var _zone_center: Vector2 = Vector2.ZERO
var _zone_half_size: Vector2 = Vector2.ZERO
## El paneo del Patio Natural va con el ratón en el borde de la pantalla. En una
## grabación automática no hay nadie moviendo el ratón, el puntero se queda en un
## borde y la cámara se va sola del mapa: lo que se captura ya no es lo que ve
## quien juega. Las herramientas de diagnóstico lo apagan.
var pan_por_borde: bool = true
## Cámara alejada del edificio: FachadaEmporio le pone el tejado encima.
var exterior: bool = false
## El edificio de la villa que se mira de cerca; sin área, ninguno.
var enfocado := Rect2()
var _raton_dentro: bool = true  ## fuera de la ventana no hay paneo por borde


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_MOUSE_ENTER:
		_raton_dentro = true
	elif what == NOTIFICATION_WM_MOUSE_EXIT:
		_raton_dentro = false


func _ready() -> void:
	ZoneExpansionManager.natural_level_changed.connect(_on_natural_level_changed)
	_refresh_natural_config(ZoneExpansionManager.natural_level)
	var z: Dictionary = ZONES[_current_index]
	position = z.pos
	zoom = _zoom_de(z)
	get_viewport().size_changed.connect(_al_cambiar_ventana, CONNECT_DEFERRED)
	_apply_bounds(z.name)
	call_deferred("_apply_zone_visibility", z.name)
	# Ambiente sonoro por zona (fuego en taller, aves en patio…)
	zone_changed.connect(AudioManager.on_zone_changed)
	AudioManager.call_deferred("on_zone_changed", z.name)


func _on_natural_level_changed(level: int) -> void:
	_refresh_natural_config(level)
	if get_current_zone().name == &"natural":
		_apply_bounds(&"natural")


func _refresh_natural_config(_level: int) -> void:
	# Mapa de biomas 2D: la vista arranca en la pradera de inicio (borde derecho)
	# y se explora libremente con pan en las 4 direcciones.
	ZONES[0].pos = ZoneExpansionManager.starter_view()
	ZONES[0].zoom = 1.3


## Fija centro/medio-tamaño para el clamp de paneo. En Natural = el mapa entero
## (roam libre); en interior = el rect de la zona.
func _apply_bounds(zname: StringName) -> void:
	if zname == &"natural":
		_zone_center = ZoneExpansionManager.map_center()
		_zone_half_size = ZoneExpansionManager.map_rect().size * 0.5
	else:
		_zone_center = get_current_zone().pos
		_zone_half_size = _get_zone_half_size(zname)


func toggle_follow() -> void:
	# Botón del HUD: alterna seguir a la protagonista.
	var proto: Node2D = get_tree().get_first_node_in_group("protagonist")
	if follow_target == proto and proto != null:
		stop_follow()
	else:
		follow_node(proto)


## Sigue a cualquier nodo con zoom cercano (workers, protagonista, gato…).
func follow_node(node: Node2D, cerca: float = 2.1) -> void:
	if node == null:
		return
	if WindowController.is_compact():
		cerca = NITIDO
	_cerca = cerca
	cerca = _justo(cerca)
	exterior = false
	enfocado = Rect2()
	follow_target = node
	follow_protagonist = true
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(self, "zoom", Vector2(cerca, cerca), 0.4) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func stop_follow() -> void:
	follow_target = null
	follow_protagonist = false
	var z: Dictionary = get_current_zone()
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_tween = create_tween().set_parallel(true)
	if z.name != &"natural":   # en la isla se queda donde estaba: el centro del mapa cae lejísimos
		_tween.tween_property(self, "position", _zone_center if _zone_center != Vector2.ZERO else z.pos, 0.4)
	_tween.tween_property(self, "zoom", _zoom_de(z), 0.4)


func _zoom_de(z: Dictionary) -> Vector2:
	return Vector2.ONE * (NITIDO if WindowController.is_compact() else _justo(float(z.zoom)))


## El aumento más cercano a `z` con el que cada punto del dibujo ocupa los mismos píxeles de
## pantalla. Con otro, unos puntos salen más gordos que sus vecinos. Alejando mucho ya no
## cabe un píxel por punto, y ahí da igual.
func _justo(z: float) -> float:
	var por_punto: float = _pixeles_por_punto()
	return z if z * por_punto < 0.9 else maxf(1.0, roundf(z * por_punto)) / por_punto


## Píxeles de pantalla de un punto (2 unidades de mundo) sin aumento: según la ventana.
func _pixeles_por_punto() -> float:
	return 2.0 * get_viewport().get_stretch_transform().get_scale().x


func _al_cambiar_ventana() -> void:
	if not exterior and not WindowController.is_compact() and not (_tween != null and _tween.is_running()):
		zoom = Vector2.ONE * _justo(zoom.x)


## En la ventanita, el sitio desde el que se ve `foco` sin gastar hueco en la calle. Si hay
## alguien esperando y caben los dos, se les ve a los dos.
func _encuadre(foco: Vector2) -> Vector2:
	var ve: Vector2 = get_viewport_rect().size / NITIDO
	var cliente = OrderManager.get_current_customer()
	if follow_target != null and is_instance_valid(cliente) and absf(cliente.global_position.x - foco.x) < ve.x - tapado - 260.0:
		foco = (foco + cliente.global_position) * 0.5
	foco.x += tapado * 0.5
	var a: Vector2 = EDIFICIO.position + ve * 0.5
	var b: Vector2 = EDIFICIO.end - ve * 0.5 + Vector2(tapado, 0)
	var c: Vector2 = EDIFICIO.get_center()
	return Vector2(c.x if a.x > b.x else clampf(foco.x, a.x, b.x), c.y if a.y > b.y else clampf(foco.y, a.y, b.y))


func is_following() -> bool:
	return follow_target != null


func _process(delta: float) -> void:
	if follow_target != null:
		if not is_instance_valid(follow_target):
			stop_follow()
			return
		_seguir_de_zona()
		if follow_target.is_in_group("mascotas_fuera"):   # por la villa, sin asomarse al borde
			var hueco: Vector2 = ((EXTERIOR_MAX - get_viewport_rect().size / zoom) * 0.5).max(Vector2.ZERO)
			position = position.lerp(EXTERIOR_POS + (follow_target.global_position + Vector2(tapado * 0.5, -16) - EXTERIOR_POS).clamp(-hueco, hueco), 0.12)
			return
		if WindowController.is_compact() and get_current_zone().name != &"natural":
			position = position.lerp(_encuadre(follow_target.global_position), 0.12).round()
			return
		position = position.lerp(follow_target.global_position + Vector2(0, -16), 0.12)
		return
	if WindowController.is_compact():
		if get_current_zone().name != &"natural":
			position = position.lerp(_encuadre(get_current_zone().pos), 0.12).round()
		return
	if get_current_zone().name != &"natural" or not pan_por_borde \
			or not _raton_dentro or not get_window().has_focus():
		return
	# Los botones del HUD viven en los bordes: ir a pulsarlos no debe mover el mapa.
	if get_viewport().gui_get_hovered_control() is BaseButton:
		return
	# Mapa de biomas: pan en las 4 direcciones con el borde del ratón.
	var mp: Vector2 = get_viewport().get_mouse_position()
	var vp: Vector2 = get_viewport_rect().size
	var pan_x: float = -1.0 if mp.x < EDGE_SCROLL_MARGIN else (1.0 if mp.x > vp.x - EDGE_SCROLL_MARGIN else 0.0)
	var pan_y: float = -1.0 if mp.y < EDGE_SCROLL_MARGIN else (1.0 if mp.y > vp.y - EDGE_SCROLL_MARGIN else 0.0)
	if pan_x == 0.0 and pan_y == 0.0:
		return
	position.x += pan_x * EDGE_SCROLL_SPEED * delta / zoom.x
	position.y += pan_y * EDGE_SCROLL_SPEED * delta / zoom.y
	_clamp_to_zone_bounds()


## Si a quien seguimos cruza entre el edificio y el patio, la cámara cambia de
## zona con él. Si no, se queda mirando un sitio con todo oculto.
func _seguir_de_zona() -> void:
	# El mapa entero, no la parte edificable: el estanque queda fuera de ella.
	var fuera: bool = ZoneExpansionManager.map_rect().has_point(follow_target.global_position)
	if fuera == (get_current_zone().name == &"natural"):
		return
	_saltar_a(0 if fuera else 1, true)
	position = follow_target.global_position + Vector2(0, -16)
	follow_node(follow_target, _cerca)


func _clamp_to_zone_bounds() -> void:
	var min_p: Vector2 = _zone_center - _zone_half_size - Vector2(PAN_BOUND_MARGIN, PAN_BOUND_MARGIN)
	var max_p: Vector2 = _zone_center + _zone_half_size + Vector2(PAN_BOUND_MARGIN, PAN_BOUND_MARGIN)
	position = position.clamp(min_p, max_p)


func goto_zone(zone_name: StringName) -> void:
	for i in ZONES.size():
		if ZONES[i].name == zone_name:
			_goto_index(i)
			return


func next_zone() -> void:
	follow_target = null
	follow_protagonist = false
	_goto_index((_current_index + 1) % ZONES.size())


func prev_zone() -> void:
	follow_target = null
	follow_protagonist = false
	_goto_index((_current_index - 1 + ZONES.size()) % ZONES.size())


## Cuánto se aleja la cámara antes de que entren las nubes. Menor que 1 = se ve
## más campo, que es la sensación de despegar.
const VIAJE_ALEJAR: float = 0.74
const VIAJE_ALEJAR_DUR: float = 0.5
const VIAJE_ACERCAR_DUR: float = 0.75


func _goto_index(i: int) -> void:
	if i == _current_index:
		if exterior:
			_saltar_a(i, false)
		return
	var telon: Node = get_tree().get_first_node_in_group("zone_curtain")
	var hay_telon: bool = telon != null and telon.has_method("viajar")
	if hay_telon and telon.esta_ocupado():
		# Viaje en marcha: ignorar. Si no, encadenar dos saltos deja la cámara en
		# una zona y la visibilidad en otra.
		return
	# El Patio Natural es exterior y está lejos; Taller y Recepción son dos
	# secciones del mismo edificio, y para eso el paneo de siempre ya vale.
	var lejos: bool = ZONES[i].name == &"natural" or ZONES[_current_index].name == &"natural"
	# `--sintelon` salta el telón sin tocar nada más: sirve para comparar el
	# resultado con y sin nubes y saber si un fallo lo trae la transición o ya
	# estaba en el juego.
	if lejos and hay_telon and not OS.get_cmdline_user_args().has("--sintelon"):
		_viaje_largo(i, telon)
		return
	_saltar_a(i, false)


## Alejar → nubes → saltar tapado → nubes fuera → acercar.
func _viaje_largo(i: int, telon: Node) -> void:
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tween.tween_property(self, "zoom", zoom * VIAJE_ALEJAR, VIAJE_ALEJAR_DUR)
	AudioManager.play_named(&"cloud_travel", 0.04)
	telon.viajar(func(): _saltar_a(i, true))


func _saltar_a(i: int, instantaneo: bool) -> void:
	_current_index = i
	exterior = false
	enfocado = Rect2()
	var z: Dictionary = ZONES[i]
	if _tween != null and _tween.is_valid():
		_tween.kill()
	if instantaneo:
		# Tapados por las nubes: el sitio se pone de golpe. El zoom llega alejado
		# y se acerca mientras el telón se abre, que es lo que se lee como
		# "aterrizar" en la zona nueva.
		position = z.pos
		zoom = _zoom_de(z) * VIAJE_ALEJAR
		_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_tween.tween_property(self, "zoom", _zoom_de(z), VIAJE_ACERCAR_DUR)
	else:
		_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_tween.tween_property(self, "position", z.pos, TWEEN_DURATION)
		_tween.tween_property(self, "zoom", _zoom_de(z), TWEEN_DURATION)
	# Cargar bounds del rect de la zona para constraint de paneo (solo Natural lo usa).
	_apply_bounds(z.name)
	# ponytail: visibility-toggle por grupos, mutuamente exclusivos. Cada zona muestra
	# solo sus nodos; gameplay sigue corriendo (los generadores no necesitan estar
	# visibles para tickear), solo cambiamos lo que se renderiza.
	_apply_zone_visibility(z.name)
	zone_changed.emit(z.name)


func _apply_zone_visibility(zone_name: StringName) -> void:
	# Taller y Recepción son un mismo edificio (dos secciones contiguas): se ven
	# juntas. El Patio Natural es exterior y es la única zona que se oculta.
	var indoor: bool = zone_name != &"natural"
	for n in get_tree().get_nodes_in_group("taller_visual"):
		n.visible = indoor
	for n in get_tree().get_nodes_in_group("recepcion_visual"):
		n.visible = indoor
	for n in get_tree().get_nodes_in_group("natural_visual"):
		n.visible = zone_name == &"natural"


func _get_zone_half_size(zone_name: StringName) -> Vector2:
	# Lookup contra los ZoneRegion en el árbol; si no encuentra, default al ancho de viewport.
	var zones_node: Node = get_tree().get_first_node_in_group("world_container")
	if zones_node != null:
		zones_node = zones_node.get_parent().get_node_or_null("Zones")
	if zones_node != null:
		for c in zones_node.get_children():
			if c is ZoneRegion and c.label_text.to_lower().contains(String(zone_name)):
				return c.size * 0.5
	return Vector2(600, 400)


func get_current_zone() -> Dictionary:
	return ZONES[_current_index]


## Zoom con la rueda. En el patio es libre; el edificio tiene dos encuadres: la sala
## y, al alejar, el emporio entero por fuera. Cancela el follow si estaba.
func _zoom_by(factor: float) -> void:
	if _tween != null and _tween.is_running():
		return  # viaje o acercamiento en marcha: se pelearían por el zoom
	if WindowController.is_compact():
		return  # el suyo es el único que se ve nítido
	if get_current_zone().name != &"natural":
		if factor < 1.0 and not exterior and not BuildManager.is_active():
			salir_fuera()
		elif enfocado.has_area():
			if factor < 1.0:
				salir_fuera()
		elif factor > 1.0 and exterior:
			_entrar_por(get_global_mouse_position().x)
		return
	if is_following():
		stop_follow()
	# De cerca, de píxel en píxel; cuando ya no cabe uno por punto, suave como siempre.
	var por_punto: float = _pixeles_por_punto()
	var n: float = roundf(zoom.x * por_punto) + signf(factor - 1.0)
	if n < 1.0 or zoom.x * por_punto < 0.9:
		zoom = Vector2.ONE * clampf(zoom.x * factor, MIN_ZOOM, 1.0 / por_punto)
		_clamp_to_zone_bounds()
		return
	var z: float = minf(n, maxf(3.0, floorf(MAX_ZOOM * por_punto + 0.2))) / por_punto
	_tween = create_tween()
	_tween.tween_property(self, "zoom", Vector2(z, z), 0.16).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_tween.tween_callback(_clamp_to_zone_bounds)


## Aleja hasta que cabe el edificio entero sin pasarse del borde de la villa.
func salir_fuera() -> void:
	follow_target = null
	follow_protagonist = false
	exterior = true
	enfocado = Rect2()
	var vp: Vector2 = get_viewport_rect().size
	var z: float = maxf(EXTERIOR_ZOOM, maxf(vp.x / EXTERIOR_MAX.x, vp.y / EXTERIOR_MAX.y))
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tween.tween_property(self, "position", EXTERIOR_POS, 0.6)
	_tween.tween_property(self, "zoom", Vector2(z, z), 0.6)


## Desde fuera, de cerca y mirando a un punto de la villa, sin asomarse al borde.
func mirar_villa(punto: Vector2, z: float = 1.3, dura: float = 1.4) -> void:
	if get_current_zone().name == &"natural":
		goto_zone(&"recepcion")
		await zone_changed
	salir_fuera()
	_tween.kill()
	z = _justo(z)
	var hueco: Vector2 = (EXTERIOR_MAX - get_viewport_rect().size / z) * 0.5
	_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_property(self, "position", EXTERIOR_POS + (punto - EXTERIOR_POS).clamp(-hueco, hueco), dura)
	_tween.tween_property(self, "zoom", Vector2(z, z), dura)


## Un clic en un edificio de la villa lo trae cerca; otro clic en él, o la rueda, aleja.
func _enfoca(donde: Vector2) -> bool:
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	if villa == null or not villa.is_visible_in_tree() or WindowController.is_compact() \
			or BuildManager.is_active() or BuildManager.is_move_active() or BuildManager.is_demolish_active() \
			or BuildManager.is_copy_active() or BuildManager.is_rotate_active() or EDIFICIO.has_point(donde):
		return false
	var e: Dictionary = villa.edificio_en(donde)
	if e.is_empty() or e.caja == enfocado:
		if not enfocado.has_area():
			return false
		salir_fuera()
		return true
	var hueco: Vector2 = get_viewport_rect().size / (e.caja.size * 1.7)
	mirar_villa(e.caja.get_center(), clampf(snappedf(minf(hueco.x, hueco.y), 0.5), 1.5, 3.0), 0.7)
	enfocado = e.caja
	if e.nombre != "":   # al llegar: el cartel se mide con el zoom que haya
		_tween.chain().tween_callback(func():
			var techo: float = position.y - (get_viewport_rect().size.y * 0.5 - 150.0) / zoom.y   # bajo la barra de arriba
			villa.rotulo(Vector2(e.caja.get_center().x, maxf(e.caja.position.y - 8.0, techo)), e.nombre, 2.2)
			if e.id == MascotaManager.LUGAR and MascotaManager.abierto():
				UIManager.open(&"mascotas"))
	return true


## Lleva la vista a un punto de la isla (el minimapa).
func mirar_isla(punto: Vector2) -> void:
	follow_target = null
	follow_protagonist = false
	if _tween != null and _tween.is_valid():
		_tween.kill()
	position = punto
	_clamp_to_zone_bounds()


## Vuelve a la sala que queda bajo esa x del mundo.
func _entrar_por(x: float) -> void:
	goto_zone(&"taller" if x < TABIQUE_X else &"recepcion")


## Desde fuera, un clic en el emporio entra. Va en _input para que no llegue a los
## muebles y ayudantes que hay debajo del tejado.
func _input(event: InputEvent) -> void:
	if not exterior or not event is InputEventMouseButton or event.button_index != MOUSE_BUTTON_LEFT:
		return
	var encima: Control = get_viewport().gui_get_hovered_control()
	if encima != null and encima.mouse_filter == Control.MOUSE_FILTER_STOP:
		return
	if event.pressed and not _saluda(get_global_mouse_position()) and not _enfoca(get_global_mouse_position()):
		_entrar_por(get_global_mouse_position().x)
	get_viewport().set_input_as_handled()


## Un clic en un vecino de la villa es para él, no para entrar.
func _saluda(donde: Vector2) -> bool:
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	return villa != null and villa.is_visible_in_tree() and villa.tocar(donde)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and (_saluda(get_global_mouse_position()) or _enfoca(get_global_mouse_position())):
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_Q, KEY_A: prev_zone()
			KEY_E, KEY_D: next_zone()
			KEY_1: goto_zone(&"natural")
			KEY_2: goto_zone(&"taller")
			KEY_3: goto_zone(&"recepcion")
	# Rueda = zoom (qué hace en cada zona lo decide _zoom_by).
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom_by(ZOOM_STEP)
			return
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom_by(1.0 / ZOOM_STEP)
			return
	# Arrastre derecho = pan horizontal solo en Natural; otras zonas son fijas.
	if get_current_zone().name != &"natural":
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		_is_panning = event.pressed
	elif event is InputEventMouseMotion and _is_panning:
		position.x -= event.relative.x / zoom.x
		position.y -= event.relative.y / zoom.y
		_clamp_to_zone_bounds()


