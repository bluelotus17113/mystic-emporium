class_name Foco
extends CanvasLayer
## Señala lo que toca pulsar en el tutorial: un marco que late, una flecha y, en los dos
## primeros capítulos, el resto un poco más oscuro. No bloquea nada. Los botones se
## apuntan ellos solos al grupo «foco_<clave>» y aquí se busca el que esté a la vista.

const PUNTO: float = 3.0
const SOMBRA: float = 0.35
const SITIO_CALDERO := Vector2(-1315, 20)

var _lienzo: Control
var _caja := Rect2()
var _alfa: float = 0.0      ## del marco
var _fondo: float = 0.0     ## de lo oscuro
var _t: float = 0.0


func _ready() -> void:
	layer = 7
	_lienzo = Control.new()
	_lienzo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lienzo.draw.connect(_pintar)
	add_child(_lienzo)


func _process(delta: float) -> void:
	_t += delta
	var r: Rect2 = objetivo()
	var hay: bool = r.has_area()
	if hay:
		_caja = r if _alfa <= 0.01 else Rect2(_caja.position.lerp(r.position, minf(1.0, delta * 14.0)),
				_caja.size.lerp(r.size, minf(1.0, delta * 14.0)))
	_alfa = move_toward(_alfa, 1.0 if hay else 0.0, delta * 4.0)
	_fondo = move_toward(_fondo, SOMBRA if hay and TutorialManager.active else 0.0, delta * 1.2)
	_lienzo.visible = _alfa > 0.0
	if _lienzo.visible:
		_lienzo.queue_redraw()


## El botón de esa clave que esté a la vista y se pueda pulsar.
func _marca(clave: String) -> Rect2:
	for c in get_tree().get_nodes_in_group("foco_" + clave):
		if c is Control and c.is_visible_in_tree() and not (c is BaseButton and c.disabled) and c.modulate.a > 0.5:
			return c.get_global_rect().grow(6.0)
	return Rect2()


func _del_mundo(p: Vector2, tam: Vector2) -> Rect2:
	var t: Transform2D = get_viewport().get_canvas_transform()
	return Rect2(t * (p - tam * 0.5), tam * t.get_scale())


## Qué señalar ahora mismo, en pantalla. Sin área = nada.
func objetivo() -> Rect2:
	var T := TutorialManager
	if not T.active and not T.en_guia() or SiegeManager.is_active() or get_tree().get_first_node_in_group("intro") != null or T.en_escena:
		return Rect2()
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var panel: StringName = UIManager.get_active_panel_name()
	var paso: int = T.current_step
	if BuildManager.is_active():
		match paso:
			T.Step.BUILD_CAULDRON: return _del_mundo(SITIO_CALDERO, Vector2(84, 84))
			T.Step.BUILD_PARCEL: return _del_mundo(ZoneExpansionManager.starter_view(), Vector2(84, 84))
		return Rect2()
	match panel:
		&"build":
			return _marca(String(T.LIBRARY_ID if paso == T.Step.LIBRARY else T.pide_construir()))
		&"shop":
			return _marca("aprendiz") if paso == T.Step.APPRENTICE else Rect2()
		&"research":
			return _marca(String(T.PRIMER_ESTUDIO)) if paso == T.Step.RESEARCH else Rect2()
		&"upgrades":
			return _marca("patio") if paso == T.Step.PATIO else Rect2()
		&"workstation":
			if paso != T.Step.CRAFT_POWDER:
				return Rect2()
			var toque: Rect2 = _marca("toque")
			return toque if toque.has_area() else _marca("craft_polvo_lunar")
		&"":
			pass
		_:
			return Rect2()
	if not T.active:
		return Rect2()
	if cam.exterior or T.zona() != &"" and cam.get_current_zone().name != T.zona():
		return _marca("tarjeta")
	match paso:
		T.Step.WELCOME:
			return _marca("tarjeta")
		T.Step.BUILD_CAULDRON, T.Step.BUILD_PARCEL:
			return _marca("comercio")
		T.Step.COLLECT_HERBS:
			var g: Node2D = T.parcela()
			if g != null and is_instance_valid(g._current_node) and g._current_node.is_available():
				return _del_mundo(g.global_position + Vector2(0, -26), Vector2(84, 118))
		T.Step.CRAFT_POWDER:
			for e in WorkstationManager.get_by_type(GameEnums.StationType.CAULDRON):
				return _del_mundo(e.global_position + Vector2(0, -20), Vector2(84, 90))
		T.Step.DELIVER:
			for a in OrderManager.get_active_orders():
				if is_instance_valid(a.customer) and a.customer.state == GameEnums.WorkerState.WAITING:
					return _marca("pedido")
	return Rect2()


## La parcela solo se deja pulsar en el centro. Aquí vale todo lo señalado, «!» incluido.
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT \
			and TutorialManager.active and TutorialManager.current_step == TutorialManager.Step.COLLECT_HERBS \
			and not BuildManager.is_active() and objetivo().has_point(e.position) and TutorialManager.parcela().cosechar():
		get_viewport().set_input_as_handled()


func _pintar() -> void:
	var r := Rect2((_caja.position / PUNTO).round() * PUNTO, (_caja.size / PUNTO).round() * PUNTO)
	var todo: Vector2 = _lienzo.size
	if _fondo > 0.0:
		var c := Color(UIPalette.INK, _fondo)
		_lienzo.draw_rect(Rect2(0, 0, todo.x, r.position.y), c)
		_lienzo.draw_rect(Rect2(0, r.end.y, todo.x, todo.y - r.end.y), c)
		_lienzo.draw_rect(Rect2(0, r.position.y, r.position.x, r.size.y), c)
		_lienzo.draw_rect(Rect2(r.end.x, r.position.y, todo.x - r.end.x, r.size.y), c)
	var late: float = 0.5 + 0.5 * sin(_t * 4.0)
	var oro := Color(UIPalette.GOLD.lerp(Color.WHITE, late * 0.45), _alfa)
	_marco(r.grow(PUNTO * 2.0), Color(UIPalette.INK, _alfa * 0.8))
	_marco(r.grow(PUNTO), oro)
	_marco(r.grow(PUNTO * (2.0 + roundf(late * 2.0) + 1.0)), Color(oro, _alfa * 0.35))
	if UIManager.get_active_panel_name() != &"":
		return   # dentro de un panel la flecha taparía precios
	# La flecha: encima, o debajo si no cabe.
	var arriba: bool = r.position.y > 90.0
	var bote: float = roundf(late * 3.0) * PUNTO
	var x: float = roundf(r.get_center().x / PUNTO) * PUNTO
	var y: float = r.position.y - 21.0 - bote if arriba else r.end.y + 21.0 + bote
	var s: float = 1.0 if arriba else -1.0
	for i in 6:   # filas de la punta, de la más ancha a la más fina
		var an: float = (6 - i) * 2.0 - 1.0
		var fila := Rect2(x - an * 0.5 * PUNTO, y - s * (5 - i) * PUNTO - PUNTO * 0.5, an * PUNTO, PUNTO)
		_lienzo.draw_rect(fila.grow_individual(PUNTO, PUNTO * float(i == 0), PUNTO, PUNTO * float(i == 5)), Color(UIPalette.INK, _alfa))
	for i in 6:
		var an: float = (6 - i) * 2.0 - 1.0
		_lienzo.draw_rect(Rect2(x - an * 0.5 * PUNTO, y - s * (5 - i) * PUNTO - PUNTO * 0.5, an * PUNTO, PUNTO), oro)


## Marco de un punto de grueso, sin las esquinas (como los de la interfaz).
func _marco(r: Rect2, c: Color) -> void:
	_lienzo.draw_rect(Rect2(r.position + Vector2(PUNTO, 0), Vector2(r.size.x - PUNTO * 2.0, PUNTO)), c)
	_lienzo.draw_rect(Rect2(r.position + Vector2(PUNTO, r.size.y - PUNTO), Vector2(r.size.x - PUNTO * 2.0, PUNTO)), c)
	_lienzo.draw_rect(Rect2(r.position + Vector2(0, PUNTO), Vector2(PUNTO, r.size.y - PUNTO * 2.0)), c)
	_lienzo.draw_rect(Rect2(r.position + Vector2(r.size.x - PUNTO, PUNTO), Vector2(PUNTO, r.size.y - PUNTO * 2.0)), c)
