class_name FachadaEmporio
extends Node2D
## El emporio por fuera. Con la cámara dentro solo asoma la base del muro sur; al
## alejarla (ver `exterior` en la cámara) aparecen el tejado y la fachada enteros.
## El dibujo lo hace tools/tiles/fachada.py.

const FACHADA: Texture2D = preload("res://art/sprites/tiles/emporio_fachada.png")
const CORTE: Texture2D = preload("res://art/sprites/tiles/emporio_corte.png")
const UMBRAL: Texture2D = preload("res://art/sprites/tiles/emporio_umbral.png")
const CAPA: Texture2D = preload("res://art/sprites/tiles/city_capa.png")
const HUMO: Texture2D = preload("res://art/sprites/environment/villa_humo.png")
const Z_TEJADO: int = 150      ## por encima de todo lo de dentro, letreros incluidos
const APARECER: float = 0.45   ## segundos

var apagada: bool = false      ## en el comienzo de la partida no hay nadie dentro
var tapado: float = 0.0        ## 0 se ve el interior, 1 tejado puesto
var _tejado: Node2D
var _mat: ShaderMaterial
var _humos: Array[Sprite2D] = []
var _luces: Node2D
var _halo: GradientTexture2D
var _t: float = 0.0


func _ready() -> void:
	add_to_group("taller_visual")
	add_to_group("fachada_emporio")
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://art/shaders/fachada.gdshader")
	_mat.set_shader_parameter("capa", CAPA)
	_mat.set_shader_parameter("origen", VillaDatos.ORIGEN)
	_mat.set_shader_parameter("base", (VillaDatos.FACHADA.y + VillaDatos.FACHADA_BASE * 2.0 - VillaDatos.ORIGEN.y) / 2.0)
	_dibujo(CORTE, VillaDatos.FACHADA + Vector2(0, VillaDatos.FACHADA_SUR * 2.0), self).z_index = -10
	var umbral := _dibujo(UMBRAL, VillaDatos.UMBRAL, self)   # alfombra y faroles de las puertas
	umbral.material = null
	umbral.z_index = -19
	_tejado = Node2D.new()
	_tejado.z_index = Z_TEJADO
	_tejado.visible = false
	add_child(_tejado)
	_dibujo(FACHADA, VillaDatos.FACHADA, _tejado)
	for i in VillaDatos.FACHADA_HUMO.size():
		var h := _dibujo(HUMO, VillaDatos.FACHADA_HUMO[i] + Vector2(-18, -82), _tejado)
		h.material = null
		h.hframes = 8
		if i == 1:
			h.modulate = Color(0.85, 0.65, 1.0)   # la de los calderos
		_humos.append(h)
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.8))
	g.set_color(1, Color(1, 1, 1, 0))
	_halo = GradientTexture2D.new()
	_halo.gradient = g
	_halo.fill = GradientTexture2D.FILL_RADIAL
	_halo.fill_from = Vector2(0.5, 0.5)
	_halo.fill_to = Vector2(1.0, 0.5)
	_luces = Node2D.new()
	_luces.material = CanvasItemMaterial.new()
	_luces.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_luces.draw.connect(_pintar_luces)
	_tejado.add_child(_luces)


func _dibujo(tex: Texture2D, en: Vector2, padre: Node) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	s.position = en
	s.scale = Vector2(2, 2)
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.material = _mat
	s.light_mask = 0   # la forja y los faroles de dentro no alumbran el tejado
	padre.add_child(s)
	return s


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	tapado = move_toward(tapado, 1.0 if cam != null and cam.exterior else 0.0, delta / APARECER)
	_tejado.visible = tapado > 0.0
	_tejado.modulate.a = tapado
	_mat.set_shader_parameter("noche", 0.0 if apagada else CalendarManager.get_darkness())
	_mat.set_shader_parameter("estacion", CalendarManager.current_season)
	if not _tejado.visible:
		return
	_t += delta
	for i in _humos.size():
		_humos[i].frame = int(_t * 4.0 + i * 2.3) % 8
	_luces.queue_redraw()


func _pintar_luces() -> void:
	var noche: float = 0.0 if apagada else CalendarManager.get_darkness()
	if noche < 0.03:
		return
	for i in VillaDatos.FACHADA_LUCES.size():
		var r := Vector2(96, 70)
		var k: float = noche * (0.30 + 0.03 * sin(_t * 2.0 + i * 1.7))
		_luces.draw_texture_rect(_halo, Rect2(VillaDatos.FACHADA_LUCES[i] - r, r * 2.0), false, Color(1.0, 0.7, 0.35, k))
