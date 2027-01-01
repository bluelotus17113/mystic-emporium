class_name Vitrina
extends Node2D
## Vitrina de la recepción: enseña un artículo de la bolsa y lo vende a quien se para.

const LADO: float = 24.0

var item: ItemData = null
var _dentro: Sprite2D
var _precio: Label
var _adorno := Node2D.new()
var _acum: float = 0.0


func _ready() -> void:
	add_to_group("vitrinas")
	y_sort_enabled = false   # el género va siempre delante del fondo del mueble
	_dentro = Sprite2D.new()
	_dentro.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_dentro.position = Vector2(0, -5)
	add_child(_dentro)
	_precio = Label.new()
	_precio.add_theme_stylebox_override(&"normal", UIPalette.marco("chip", 9.0, 3.0))
	_precio.add_theme_font_size_override(&"font_size", 20)
	_precio.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_precio.z_index = 20
	_precio.hide()
	add_child(_precio)
	poner(item)
	add_child(_adorno)
	if is_in_group("build_ghost"):
		return
	_adorno.draw.connect(_adornar)
	var a := Area2D.new()
	var f := CollisionShape2D.new()
	f.shape = RectangleShape2D.new()
	f.shape.size = Vector2(52, 54)
	a.add_child(f)
	add_child(a)
	a.input_event.connect(_clic)
	a.mouse_entered.connect(_letrero)
	a.mouse_exited.connect(_precio.hide)


func _process(delta: float) -> void:
	_acum += delta
	if _acum >= 0.5 and item != null:
		_acum = 0.0
		_dentro.modulate.a = 1.0 if RecepcionManager.disponible(item) > 0 else 0.3
	if _acum == 0.0:
		_adorno.queue_redraw()


## A juego con el tema del escaparate: una guirnalda y dos destellos que van y vienen.
func _adornar() -> void:
	if item == null or not Temas.casa(RecepcionManager.tema, item):
		return
	for i in 5:
		_adorno.draw_rect(Rect2(-24 + i * 10, -28 + 2 * (i % 2), 8, 4), Color("a02b63") if i % 2 == 0 else Color("fbd080"))
		_adorno.draw_rect(Rect2(-22 + i * 10, -24 + 2 * (i % 2), 4, 2), Color("a02b63") if i % 2 == 0 else Color("fbd080"))
	var k: int = int(Time.get_ticks_msec() / 500.0) % 4
	for i in 2:
		var p: Vector2 = [Vector2(-28, -14), Vector2(26, 4), Vector2(-28, 10), Vector2(26, -18)][(k + i) % 4]
		_adorno.draw_rect(Rect2(p + Vector2(-2, 0), Vector2(6, 2)), Color("fff0b8"))
		_adorno.draw_rect(Rect2(p + Vector2(0, -2), Vector2(2, 6)), Color("fff0b8"))


func en_la_sala() -> bool:
	return GridManager._occupied.get(GridManager.world_to_grid(global_position)) == self \
			and GridManager.get_zone_type(GridManager.world_to_grid(global_position)) == GameEnums.ZoneType.RECEPTION


func poner(i: ItemData) -> void:
	item = i
	_dentro.texture = i.icon if i != null else null
	if _dentro.texture != null:
		_dentro.scale = Vector2.ONE * LADO / float(_dentro.texture.get_height())


func vendida() -> void:
	var tw := create_tween()
	tw.tween_property(_dentro, "position:y", -30.0, 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(_dentro, "modulate:a", 0.0, 0.25)
	tw.tween_property(_dentro, "position:y", -5.0, 0.0)
	tw.tween_property(_dentro, "modulate:a", 1.0, 0.3)


func _letrero() -> void:
	_precio.text = "Vacía: haz clic" if item == null else "%s ×%d" % [item.display_name, RecepcionManager.disponible(item)]
	_precio.reset_size()
	_precio.position = Vector2(-_precio.size.x * 0.5, -68)
	_precio.show()


func _clic(_v: Node, e: InputEvent, _s: int) -> void:
	if BuildManager.is_active() or BuildManager.is_move_active() or BuildManager.is_rotate_active() \
			or BuildManager.is_demolish_active() or BuildManager.is_copy_active():
		return
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		RecepcionManager.vitrina = self
		UIManager.open(&"vitrina")
