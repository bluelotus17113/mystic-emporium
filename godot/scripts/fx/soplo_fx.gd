class_name SoploFx
extends Node2D
## El soplido del Ogro Rey: rayas de viento que van de él a un farol.

const VIDA: float = 0.7
const P: float = 2.0

var _hasta: Vector2
var _t: float = 0.0


static func de(a: Node2D, b: Node2D) -> void:
	var fx := SoploFx.new()
	fx.z_index = 61   # por encima de la noche
	a.get_parent().add_child(fx)
	fx.global_position = a.global_position + Vector2(0, -60)
	fx._hasta = b.global_position + Vector2(0, -28) - fx.global_position


func _process(delta: float) -> void:
	_t += delta
	if _t >= VIDA:
		queue_free()
	queue_redraw()


func _draw() -> void:
	var lado: Vector2 = _hasta.normalized().orthogonal()
	for i in 7:
		var k: float = clampf(_t / VIDA * 1.5 - i * 0.07, 0.0, 1.0)
		var p: Vector2 = _hasta * k + lado * (sin(k * 7.0 + i) * 8.0 + (i - 3) * 7.0 * k)
		draw_rect(Rect2((p / P).round() * P, Vector2(P * (14 - i), P)), Color(0.86, 0.94, 1.0, 0.85 * sin(k * PI)))
