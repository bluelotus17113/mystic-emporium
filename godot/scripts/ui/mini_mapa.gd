class_name MiniMapa
extends PanelContainer
## La isla en pequeño, abajo a la derecha y solo en el patio: lo que se conoce, por dónde
## andan los tuyos y qué trozo se está mirando. Un clic lleva la cámara.

const TAM := Vector2(342, 228)
const VER_NEGRO: String = """shader_type canvas_item;
uniform sampler2D mascara : filter_nearest;
void fragment() { COLOR.rgb = mix(vec3(0.035, 0.027, 0.055), COLOR.rgb, step(0.5, texture(mascara, UV).r)); }"""

var _mapa: TextureRect
var _marcas: Control
var _cuenta: Label
var _reloj: float = 0.0


func _ready() -> void:
	add_theme_stylebox_override(&"panel", UIPalette.marco("bandeja", 12.0, 12.0))
	mouse_filter = Control.MOUSE_FILTER_STOP
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 6)
	add_child(v)
	_cuenta = IslaPanel._rotulo("")
	v.add_child(_cuenta)
	_mapa = TextureRect.new()
	_mapa.texture = load("res://art/sprites/tiles/isla/mini.png")
	_mapa.custom_minimum_size = TAM
	_mapa.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_mapa.stretch_mode = TextureRect.STRETCH_SCALE
	_mapa.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_mapa.gui_input.connect(_al_tocar)
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = VER_NEGRO
	_mapa.material = m
	v.add_child(_mapa)
	_marcas = Control.new()
	_marcas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_marcas.clip_contents = true
	_marcas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_marcas.draw.connect(_pintar)
	_mapa.add_child(_marcas)
	set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 18)
	grow_horizontal = Control.GROW_DIRECTION_BEGIN
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	hide()


func _process(delta: float) -> void:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	visible = cam != null and cam.get_current_zone().name == &"natural" and not TutorialManager.active \
			and not SiegeManager.is_active() and not WindowController.is_compact() and Niebla.mascara != null
	if not visible:
		return
	_marcas.queue_redraw()
	_reloj -= delta
	if _reloj <= 0.0:
		_reloj = 2.0
		_mapa.material.set_shader_parameter("mascara", Niebla.mascara)
		_cuenta.text = "Isla · %d%%" % roundi(Niebla.explorado() * 100.0)


func _aqui(p: Vector2) -> Vector2:
	var m: Rect2 = ZoneExpansionManager.map_rect()
	return (p - m.position) / m.size * TAM


func _punto(p: Vector2, c: Color, lado: float = 6.0) -> void:
	var o: Vector2 = _aqui(p).round()
	_marcas.draw_rect(Rect2(o - Vector2.ONE * (lado * 0.5 + 2.0), Vector2.ONE * (lado + 4.0)), UIPalette.INK)
	_marcas.draw_rect(Rect2(o - Vector2.ONE * lado * 0.5, Vector2.ONE * lado), c)


func _pintar() -> void:
	var mapa: Rect2 = ZoneExpansionManager.map_rect()
	for i in Cofres.sitios.size():
		if i not in IslaManager.cofres and Niebla.visto(Cofres.sitios[i]):
			_punto(Cofres.sitios[i], UIPalette.WARN)
	for h in IslaManager.HALLAZGOS:
		if h.id in IslaManager.hallados:
			_punto(Hallazgos.sitio(h), UIPalette.ARCANE)
	for w in get_tree().get_nodes_in_group("workers"):
		if is_instance_valid(w) and mapa.has_point(w.global_position):
			_punto(w.global_position, UIPalette.OK, 4.0)
	var maga := get_tree().get_first_node_in_group("protagonist") as Node2D
	if maga != null and mapa.has_point(maga.global_position):
		_punto(maga.global_position, Color.WHITE)
	var vista: Rect2 = get_viewport().get_canvas_transform().affine_inverse() * get_viewport_rect()
	_marcas.draw_rect(Rect2(_aqui(vista.position), vista.size / mapa.size * TAM), UIPalette.GOLD, false, 3.0)


func _al_tocar(e: InputEvent) -> void:
	var pulsa: bool = e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT
	if not (pulsa or e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT):
		return
	var m: Rect2 = ZoneExpansionManager.map_rect()
	get_tree().get_first_node_in_group("zone_camera").mirar_isla(m.position + (e.position / TAM).clampf(0.0, 1.0) * m.size)
	accept_event()
