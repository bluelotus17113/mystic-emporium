class_name NocheOgros
extends Node2D
## La batalla de noche: una capa oscura con un hueco por cada luz (faroles, velas,
## torretas, la maga, los ayudantes y el ratón). De lo que no se alumbra solo se ven los ojos.

const MAXIMO: int = 64
const FAROL: float = 170.0
const RATON: float = 105.0
const NEGRO: float = 0.9
const HUECOS: String = """shader_type canvas_item;
uniform vec4 luces[64];
uniform int n = 0;
uniform float negro = 0.0;
varying vec2 mundo;
void vertex() { mundo = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec2 c = floor(mundo / 2.0);
	vec2 p = c * 2.0 + 1.0;
	float l = 0.0;
	for (int i = 0; i < n; i++) {
		l = max(l, 1.0 - length((p - luces[i].xy) * vec2(1.0, 1.25)) / luces[i].z);
	}
	// El borde, en cuatro escalones y a cuadritos.
	float trama = mod(c.x + 2.0 * mod(c.y, 2.0), 4.0) / 4.0;
	float k = clamp(floor(l * 12.0 + trama) / 4.0, 0.0, 1.0);
	COLOR = vec4(0.055, 0.045, 0.13, negro * (1.0 - k));
}"""

var _capa: ColorRect
var _luces: PackedVector4Array = []
var _negro: float = 0.0
var _reloj: float = 0.0


func _ready() -> void:
	add_to_group("natural_visual")
	z_index = 60
	_capa = ColorRect.new()
	_capa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_capa.show_behind_parent = true
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = HUECOS
	_capa.material = m
	add_child(_capa)
	CalendarManager.a_oscuras = true
	create_tween().tween_property(self, "_negro", NEGRO, 2.0)
	_mirar_luces()


func acabar() -> void:
	CalendarManager.a_oscuras = false
	var tw := create_tween()
	tw.tween_property(self, "_negro", 0.0, 1.6)
	tw.tween_callback(queue_free)


func _exit_tree() -> void:
	CalendarManager.a_oscuras = false


func se_ve(p: Vector2) -> bool:
	for l in _luces:
		if ((p - Vector2(l.x, l.y)) * Vector2(1.0, 1.25)).length() < l.z * 0.92:
			return true
	return false


func _mirar_luces() -> void:
	_luces.clear()
	_luz(get_global_mouse_position(), RATON)
	_luz(SiegeManager.base_position, 130.0)
	for n in get_tree().get_nodes_in_group("protagonist"):
		_luz(n.global_position, 110.0)
	for n in get_tree().get_nodes_in_group("siege_turrets"):
		if not n.is_downed():
			_luz(n.global_position, 80.0)
	for n in get_tree().get_nodes_in_group("workers"):
		_luz(n.global_position, 60.0)
	for n in get_tree().get_nodes_in_group("warm_spot"):
		if not n.get("apagado"):
			_luz(n.global_position, FAROL if n.is_in_group("lanterns") else 120.0)


func _luz(p: Vector2, radio: float) -> void:
	# Solo las del campo: el patio puede tener cientos y el hueco es de 64.
	if _luces.size() < MAXIMO and p.distance_to(SiegeManager.base_position) < 2600.0:
		_luces.append(Vector4(p.x, p.y, radio, 0.0))


func _process(delta: float) -> void:
	_reloj += delta
	_mirar_luces()
	var vista: Rect2 = get_viewport().get_canvas_transform().affine_inverse() * get_viewport_rect()
	_capa.position = to_local(vista.position) - Vector2(8, 8)
	_capa.size = vista.size + Vector2(16, 16)
	var todas: PackedVector4Array = _luces.duplicate()
	todas.resize(MAXIMO)
	var m: ShaderMaterial = _capa.material
	m.set_shader_parameter("luces", todas)
	m.set_shader_parameter("n", _luces.size())
	m.set_shader_parameter("negro", _negro)
	queue_redraw()


func _draw() -> void:
	for e in get_tree().get_nodes_in_group("siege_enemies"):
		if se_ve(e.global_position) or fmod(_reloj + e.get_instance_id() % 7, 3.4) < 0.15:   # parpadean
			continue
		var p: Vector2 = (to_local(e.global_position) / 2.0).round() * 2.0
		for x in [0, 8]:
			draw_rect(Rect2(p + Vector2(x + 2, -42), Vector2(4, 4)), Color("ffe07a", _negro))
