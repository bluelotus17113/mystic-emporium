class_name FaenaFx
extends Node2D
## Lo que salta a cada golpe al recoger: hojas, esquirlas, astillas o luces. Y lo que se
## golpea, tiembla.

const HOJAS: Array = ["5a9a58", "a0c870", "3b6a48"]
const PIEDRA: Array = ["989fc2", "d6ecfa", "5d668e"]
const ASTILLAS: Array = ["c98a50", "e8c088", "7a4a30"]
const LUCES: Array = ["d6f0f8", "b49cff", "8fe0d0"]
const VIDA: float = 0.5
const P: float = 2.0

var _colores: Array
var _t: float = 0.0
var _semilla: float = randf() * TAU


static func saltar(en: Node2D, colores: Array) -> void:
	var fx := FaenaFx.new()
	fx._colores = colores
	fx.z_index = 2
	en.get_parent().add_child(fx)
	fx.global_position = en.global_position + Vector2(0, -10)
	var x: float = en.position.x
	var tw := en.create_tween()
	for d in [3.0, -3.0, 2.0, 0.0]:
		tw.tween_property(en, "position:x", x + d, 0.04)


func _process(delta: float) -> void:
	_t += delta
	if _t >= VIDA:
		queue_free()
	queue_redraw()


func _draw() -> void:
	var k: float = _t / VIDA
	for i in 7:
		var a: float = _semilla + i * 2.4
		var p := Vector2(cos(a) * 26.0 * k, -absf(sin(a)) * 30.0 * k + (34.0 * k * k if _colores != LUCES else -20.0 * k))
		draw_rect(Rect2((p / P).round() * P, Vector2.ONE * P * (2.0 if i % 3 == 0 else 1.0)), Color(Color(_colores[i % 3]), clampf((1.0 - k) * 3.0, 0.0, 1.0)))
