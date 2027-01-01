class_name EstacionViva
extends Control
## La estación en grande dentro de su panel: cuece, suelta burbujas y, a su lado, lo que se
## está haciendo se va llenando de color. Todo en puntos de 3 unidades.

const PUNTO: float = 3.0
const BURBUJAS: int = 9

var estacion: Workstation = null
var tinta: Color = UIPalette.ARCANE
var _t: float = 0.0
var _aparte: float = 0.0   ## 0, sola en el centro; 1, a un lado, con sitio para lo que hace


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	clip_contents = true
	custom_minimum_size = Vector2(228, 180)


func _process(delta: float) -> void:
	_t += delta
	if is_visible_in_tree() and is_instance_valid(estacion):
		_aparte = move_toward(_aparte, 1.0 if estacion._is_crafting else 0.0, delta * 3.0)
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), UIPalette.SURFACE_LO)
	if not is_instance_valid(estacion):
		return
	var cuece: bool = estacion._is_crafting
	var eje: float = snappedf(size.x * 0.5 - 36.0 * _aparte, PUNTO)
	# El resplandor, en tres escalones, y el suelo.
	for i in 3:
		var r := Vector2(66 - i * 15, 48 - i * 11) * PUNTO * 0.5
		draw_rect(Rect2((Vector2(eje, 105) - r).snappedf(PUNTO), (r * 2.0).snappedf(PUNTO)), Color(tinta, 0.10 if cuece else 0.04))
	draw_rect(Rect2(0, size.y - 21, size.x, 21), UIPalette.SURFACE)
	var t: Texture2D = _dibujo()
	if t == null:
		return
	# Las altas se ven a dos puntos: a tres no cabrían enteras.
	var k: float = PUNTO if t.get_height() <= 48 else 2.0
	var d: Vector2 = t.get_size() * k
	var salto: float = PUNTO * roundf(0.5 + 0.5 * sin(_t * 7.0)) if cuece else 0.0
	var en := Vector2(roundf(eje - d.x * 0.5), size.y - 9 - d.y + salto)
	draw_texture_rect(t, Rect2(en, d), false)
	if not cuece or _aparte < 1.0:
		return
	for i in BURBUJAS:
		var f: float = fposmod(_t * (0.35 + 0.07 * (i % 4)) + i * 0.37, 1.0)
		var x: float = eje + sin(i * 2.4 + _t * 0.8) * 42.0
		var gordo: float = PUNTO * (2.0 if i % 3 == 0 and f < 0.6 else 1.0)
		draw_rect(Rect2(Vector2(x, size.y - 84 - f * 90.0).snappedf(PUNTO), Vector2(gordo, gordo)), Color(tinta, 1.0 - f))
	var sale: Texture2D = estacion._current_recipe.output_item.icon
	var p: float = clampf(estacion._craft_timer / maxf(estacion._total_craft_time(), 0.01), 0.0, 1.0)
	var lado: float = 64.0
	var caja := Rect2(Vector2(size.x - lado - 6.0, 54.0 + PUNTO * roundf(0.5 + 0.5 * sin(_t * 2.2))), Vector2(lado, lado))
	draw_texture_rect(sale, caja, false, Color(1, 1, 1, 0.22))
	var alto: float = roundf(32.0 * p)
	draw_texture_rect_region(sale, Rect2(caja.position + Vector2(0, lado - alto * 2.0), Vector2(lado, alto * 2.0)),
			Rect2(0, sale.get_height() - alto * sale.get_height() / 32.0, sale.get_width(), alto * sale.get_height() / 32.0))


func _dibujo() -> Texture2D:
	var s: Node2D = estacion._sprite
	if s is AnimatedSprite2D:
		return s.sprite_frames.get_frame_texture(s.animation, s.frame)
	return s.texture if s is Sprite2D else null
