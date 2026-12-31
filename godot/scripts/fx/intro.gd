class_name Intro
extends CanvasLayer
## El comienzo: la maga llega de noche a la villa apagada, entra en la tienda llena de
## polvo y enciende la primera luz. Unos 20 segundos, y se salta cuando se quiera.
## Todo ocurre en el mundo de verdad; al acabar queda como estaba.

signal fin

const ACERA: float = -214.0
const PUERTA := Vector2(-300, -170)
const LAMPARA := Vector2(16, -112)   ## la de la chimenea: BuildManager.FAROLES
const ESPERA_CLIC: float = 6.0      ## si no se pulsa la lámpara, la encuentra sola
const TRASTOS: Array = [
	["telarana", Vector2(-752, -130), false], ["telarana", Vector2(152, -130), true],
	["polvo", Vector2(-640, 120), false], ["polvo", Vector2(-470, 60), true], ["polvo", Vector2(-120, 130), false],
	["polvo", Vector2(70, 60), true], ["polvo", Vector2(-380, 175), true], ["polvo", Vector2(-200, -60), false],
	["sabana", Vector2(-344, -26), false],
]

var _maga: AnimatedSprite2D
var _velo: ShaderMaterial
var _oscuro: ColorRect
var _bocadillo: Bocadillo
var _pista: Label
var _trastos: Node2D
var _cam: Camera2D
var _tw: Tween
var _luz_maga: float = 0.0
var _luz_lampara: float = 0.0
var _espera: float = -1.0     ## cuenta atrás de la lámpara; -1 = aún no toca
var _pasa_puerta: bool = false
var _acabada: bool = false
var _t: float = 0.0


## Uno a la vez. Devuelve null si no hay mundo donde ponerlo.
static func poner(arbol: SceneTree) -> Intro:
	if arbol.get_first_node_in_group("intro") != null or arbol.get_first_node_in_group("protagonist") == null:
		return null
	var i := Intro.new()
	arbol.current_scene.add_child(i)
	return i


func _ready() -> void:
	add_to_group("intro")
	layer = 20
	UIManager.close_active()
	WindowController._toggle_main_ui(false)
	_cam = get_tree().get_first_node_in_group("zone_camera")
	var prota: Node2D = get_tree().get_first_node_in_group("protagonist")
	prota.visible = false
	prota.process_mode = Node.PROCESS_MODE_DISABLED
	CalendarManager.fijar_hora(23.0 / 24.0)
	_apagar(true)

	_trastos = Node2D.new()
	_trastos.z_index = 3
	get_tree().get_first_node_in_group("world_container").add_child(_trastos)
	for d in TRASTOS:
		var s := Sprite2D.new()
		s.texture = load("res://art/sprites/environment/abandono_%s.png" % d[0])
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.centered = false
		s.scale = Vector2(-2 if d[2] else 2, 2)
		s.position = d[1]
		_trastos.add_child(s)

	_maga = AnimatedSprite2D.new()
	var suya: AnimatedSprite2D = prota.get_node("AnimatedSprite2D")
	_maga.sprite_frames = suya.sprite_frames
	_maga.offset = suya.offset
	_maga.scale = suya.scale
	_maga.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_maga.z_index = FachadaEmporio.Z_TEJADO + 5   # por la calle de atrás, delante del tejado
	_maga.position = Vector2(430, ACERA)
	_trastos.get_parent().add_child(_maga)

	_oscuro = ColorRect.new()
	_oscuro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_oscuro.mouse_filter = Control.MOUSE_FILTER_STOP
	_oscuro.gui_input.connect(_al_pulsar)
	_velo = ShaderMaterial.new()
	_velo.shader = load("res://art/shaders/intro_luz.gdshader")
	_oscuro.material = _velo
	add_child(_oscuro)
	_bocadillo = Bocadillo.new(900.0, 32)
	_bocadillo.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_bocadillo.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_bocadillo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_bocadillo.offset_bottom = -56
	add_child(_bocadillo)
	_bocadillo.hide()
	_pista = IslaPanel._rotulo("Pulsa la lámpara")
	_pista.add_theme_color_override(&"font_outline_color", UIPalette.INK)
	_pista.add_theme_constant_override(&"outline_size", 8)
	_pista.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pista.hide()
	add_child(_pista)
	var saltar := IslaPanel._boton("Saltar", _salir)
	add_child(saltar)
	saltar.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 32)
	_rodar()


func _rodar() -> void:
	# Directos y sin nubes: desde Ajustes se puede ver estando en el patio.
	_cam._saltar_a(_cam.ZONES.find_custom(func(z): return z.name == &"recepcion"), true)
	if _cam._tween != null:
		_cam._tween.kill()
	_cam.exterior = true
	_cam.position = Vector2(60, -60)
	_cam.zoom = Vector2(0.95, 0.95)
	_maga.flip_h = true
	_maga.play(&"walk_side")
	_luz_maga = 210.0
	_tw = create_tween()
	# Por la calle, hasta la puerta.
	_tw.tween_method(_oscurecer, 1.0, 0.55, 1.4)
	_tw.parallel().tween_property(_maga, "position:x", PUERTA.x, 6.6)
	_tw.parallel().tween_property(_cam, "position", Vector2(-300, -120), 6.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tw.parallel().tween_property(_cam, "zoom", Vector2(1.9, 1.9), 6.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tw.parallel().tween_callback(_di.bind("Hace años que nadie enciende una luz aquí.", 3)).set_delay(1.0)
	# La puerta, y dentro.
	_tw.tween_callback(func():
		_maga.play(&"idle_down")
		_cam.exterior = false
		_pasa_puerta = true
		_di("Mi tienda… A ver si la llave todavía gira.", 0))
	_tw.tween_method(_oscurecer, 0.55, 0.9, 1.6)
	_tw.tween_callback(func():
		_maga.z_index = 0
		_maga.play(&"walk_down"))
	_tw.tween_property(_maga, "position", Vector2(-300, -58), 1.4)
	_tw.parallel().tween_property(_cam, "position", Vector2(-180, 0), 1.8).set_trans(Tween.TRANS_SINE)
	_tw.parallel().tween_property(_cam, "zoom", Vector2(1.6, 1.6), 1.8).set_trans(Tween.TRANS_SINE)
	_tw.tween_callback(func():
		_pasa_puerta = false
		_maga.flip_h = false
		_maga.play(&"walk_side")
		_di("¡Achís! Cuánto polvo. ¿Dónde estaba la lámpara?", 2))
	_tw.tween_property(_maga, "position", LAMPARA + Vector2(-90, 46), 2.0)
	_tw.tween_callback(func():
		_maga.play(&"idle_side")
		_luz_lampara = 60.0
		_espera = ESPERA_CLIC
		_pista.show())


func _al_pulsar(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and _espera > 0.0 \
			and e.position.distance_to(_en_pantalla(LAMPARA + Vector2(0, -26))) < 170.0:
		_encender()


## Las teclas no llegan al juego: Esc salta y cualquier otra vale por la lámpara.
func _input(e: InputEvent) -> void:
	if not e is InputEventKey:
		return
	get_viewport().set_input_as_handled()
	if e.pressed and not e.echo:
		if e.keycode == KEY_ESCAPE:
			_salir()
		elif _espera > 0.0:
			_encender()


func _encender() -> void:
	_espera = -1.0
	_pista.hide()
	_apagar(false)
	AudioManager.play_tono(&"toque_perfecta")
	VFXManager.play(VFXManager.FX.UPGRADE, LAMPARA + Vector2(0, -26))
	_maga.play(&"idle_down")
	_di("¡Ahí está! Mañana abrimos.", 1)
	_tw = create_tween()
	_tw.tween_property(self, "_luz_lampara", 1900.0, 1.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_tw.parallel().tween_property(self, "_luz_maga", 0.0, 0.8)
	_tw.parallel().tween_property(_cam, "zoom", Vector2(1.3, 1.3), 2.2).set_trans(Tween.TRANS_SINE)
	_tw.parallel().tween_property(_cam, "position", Vector2(-300, 0), 2.2).set_trans(Tween.TRANS_SINE)
	# La sábana vuela y el polvo se va.
	for i in _trastos.get_child_count():
		var s: Node2D = _trastos.get_child(i)
		_tw.parallel().tween_property(s, "modulate:a", 0.0, 0.5).set_delay(1.0 + i * 0.12)
		_tw.parallel().tween_property(s, "position:y", s.position.y - 26.0, 0.5).set_delay(1.0 + i * 0.12)
	_tw.tween_interval(1.4)
	_tw.tween_callback(_salir)


func _di(texto: String, gesto: int) -> void:
	_bocadillo.di(texto, gesto)
	_bocadillo.show()


func _oscurecer(k: float) -> void:
	_velo.set_shader_parameter("oscuro", k)


func _en_pantalla(p: Vector2) -> Vector2:
	return _cam.get_viewport().get_canvas_transform() * p


func _process(delta: float) -> void:
	_t += delta
	if _pasa_puerta:
		get_tree().get_first_node_in_group("puerta_tienda").pasar(true)
	if _espera > 0.0:
		_espera -= delta
		if _espera <= 0.0:
			_encender()
	if _acabada:
		return
	var z: float = _cam.zoom.x
	var m: Vector2 = _en_pantalla(_maga.position + Vector2(0, -26))
	var l: Vector2 = _en_pantalla(LAMPARA + Vector2(0, -26))
	var late: float = 1.0 + 0.12 * sin(_t * 5.0) * float(_espera > 0.0)
	_velo.set_shader_parameter("luces", PackedVector3Array([
		Vector3(m.x, m.y, _luz_maga * z), Vector3(l.x, l.y, _luz_lampara * z * late), Vector3.ZERO]))
	_velo.set_shader_parameter("pantalla", _oscuro.size)
	_pista.position = l + Vector2(-_pista.size.x * 0.5, -150.0)


## Villa y tienda sin una sola luz, o como siempre.
func _apagar(si: bool) -> void:
	for f in get_tree().get_nodes_in_group("fachada_emporio"):
		f.apagada = si
	for f in get_tree().get_nodes_in_group("lanterns"):
		f.apagado = si


## A negro, todo en su sitio, y se abre.
func _salir() -> void:
	if _acabada:
		return
	_acabada = true
	_espera = -1.0
	_pista.hide()
	if _tw != null:
		_tw.kill()
	_velo.set_shader_parameter("luces", PackedVector3Array([Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]))
	_tw = create_tween()
	_tw.tween_method(_oscurecer, 0.0 if _luz_lampara > 1800.0 else 0.6, 1.0, 0.5)
	_tw.tween_callback(_recoger)
	_tw.tween_method(_oscurecer, 1.0, 0.0, 0.6)
	_tw.tween_callback(queue_free)


func _recoger() -> void:
	_bocadillo.hide()
	_apagar(false)
	CalendarManager.fijar_hora(-1.0)
	_trastos.queue_free()
	_maga.queue_free()
	var prota: Node2D = get_tree().get_first_node_in_group("protagonist")
	prota.visible = true
	prota.process_mode = Node.PROCESS_MODE_INHERIT
	_cam.exterior = false
	_cam.position = _cam.get_current_zone().pos
	_cam.zoom = Vector2.ONE * float(_cam.get_current_zone().zoom)
	WindowController._toggle_main_ui(true)
	_oscuro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fin.emit()
