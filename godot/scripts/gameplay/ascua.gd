class_name Ascua
extends Node2D
## Una brasa de la fragua de Tizón: cae junto al huerto y espera. Con un clic sale volando
## hacia la coraza más cercana y la abre.

const CHISPAS: Array = ["ff8933", "ffe07a", "d8432f"]
const P: float = 2.0
const CAIDA: float = 0.9
const CERCA: float = 40.0
const DIBUJO: Array = [".rr.", "ryyr", "ryoo", ".oo."]
const COLOR: Dictionary = {"r": Color("d8432f"), "o": Color("ff7a30"), "y": Color("ffe07a")}

var _alto: float = 260.0      ## lo que le falta por caer
var _t: float = randf() * TAU
var _lista: bool = false


func _ready() -> void:
	add_to_group("ascuas")
	add_to_group("natural_visual")
	z_index = 41


func caer(en: Vector2) -> void:
	global_position = en
	var tw := create_tween()
	tw.tween_property(self, "_alto", 0.0, CAIDA).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	tw.tween_callback(set.bind("_lista", true))


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if _lista and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and is_visible_in_tree() and get_global_mouse_position().distance_to(global_position) < CERCA:
		get_viewport().set_input_as_handled()
		lanzar()


## Si no hay ninguna coraza a la vista, da un bote y se queda.
func lanzar() -> void:
	var a: SiegeEnemy = null
	for e in get_tree().get_nodes_in_group("siege_enemies"):
		if e.coraza and (a == null or e.global_position.distance_to(global_position) < a.global_position.distance_to(global_position)):
			a = e
	if a == null:
		Tambor.bote(self, 1)
		return
	_lista = false
	AudioManager.play_positional(&"ascua", global_position)
	var desde: Vector2 = global_position
	var tw := create_tween()
	tw.tween_method(func(k: float) -> void:
		if is_instance_valid(a):
			global_position = desde.lerp(a.global_position + Vector2(0, -28), k) + Vector2(0, -90.0 * sin(k * PI)),
		0.0, 1.0, clampf(desde.distance_to(a.global_position) / 700.0, 0.35, 1.3))
	tw.tween_callback(func() -> void:
		if is_instance_valid(a) and a.coraza:
			a.quitar_coraza()
		queue_free())


func _draw() -> void:
	if _lista:   # dónde está y que se puede tocar
		var r: float = (11.0 + 2.0 * sin(_t * 4.0)) * P
		for i in 8:
			draw_rect(Rect2((Vector2(r, 0).rotated(i * TAU / 8.0 + _t * 0.6) / P).round() * P + Vector2(-2, -6), Vector2.ONE * 4.0), COLOR.y)
	var o := Vector2(-8.0, -12.0 - roundf(_alto / P) * P)
	for y in 4:
		for x in 4:
			var c: String = DIBUJO[y][x]
			if c != ".":
				draw_rect(Rect2(o + Vector2(x, y) * 4.0, Vector2.ONE * 4.0), COLOR[c])
	for i in 3:
		var k: float = fmod(_t * 0.8 + i * 0.33, 1.0)
		draw_rect(Rect2(((o + Vector2(8.0 + 7.0 * sin(_t * 3.0 + i * 2.0), -18.0 * k)) / P).round() * P, Vector2.ONE * P), Color(COLOR.o, 1.0 - k))
