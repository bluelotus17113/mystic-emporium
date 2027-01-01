class_name PedidoGlobo
extends PanelContainer
## Bocadillo con lo que pide un cliente: dibujo, cantidad y la paciencia que le queda.
## El nombre sale al acercar el ratón. La cantidad, en verde si ya lo tienes en la bolsa.

const DUDA: Texture2D = preload("res://art/sprites/ui/glyph/duda.png")
const CERCA: float = 46.0

var _nombre: Label
var _icono: TextureRect
var _cuanto: Label
var _barra: ProgressBar
var _pedido: OrderData
var _acum: float = 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 24
	add_theme_stylebox_override(&"panel", UIPalette.marco("chip", 9.0, 7.0))
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override(&"separation", 3)
	add_child(v)
	_nombre = MesaMezcla._texto_corto("")
	_nombre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_nombre.hide()
	v.add_child(_nombre)
	var f := HBoxContainer.new()
	f.alignment = BoxContainer.ALIGNMENT_CENTER
	f.add_theme_constant_override(&"separation", 4)
	v.add_child(f)
	_icono = MesaMezcla._icono(null, 32)
	f.add_child(_icono)
	_cuanto = Label.new()
	UIPalette.fuente(_cuanto)
	f.add_child(_cuanto)
	_barra = ProgressBar.new()
	_barra.show_percentage = false
	_barra.max_value = 1.0
	_barra.value = 1.0
	_barra.custom_minimum_size = Vector2(0, 6)
	_barra.modulate.a = 0.0   # guarda el sitio: al llegar al mostrador no da un salto
	v.add_child(_barra)


## El pico, que señala a quien habla.
func _draw() -> void:
	var m := Vector2(floorf(size.x * 0.5), size.y)
	for i in 3:
		draw_rect(Rect2(m.x - 9 + i * 3, m.y - 6 + i * 3, 18 - i * 6, 3), Color("30263f"))
		draw_rect(Rect2(m.x - 12 + i * 3, m.y - 6 + i * 3, 3, 3), Color("54446f"))
		draw_rect(Rect2(m.x + 9 - i * 3, m.y - 6 + i * 3, 3, 3), Color("54446f"))


func pedir(o: OrderData, gesto: String, quien: String) -> void:
	_pedido = o
	if o.misterio != &"":
		_icono.texture = DUDA
		_cuanto.hide()
		_nombre.text = (quien + ": " if quien != "" else "") + "no sabe qué pedir"
		return
	_icono.texture = o.requested_item.icon
	_cuanto.text = "×%d" % o.requested_quantity
	_nombre.text = "%s%s%s" % [gesto + " " if gesto != "" else "", quien + ": " if quien != "" else "", o.requested_item.display_name]
	_hay()


func esperando() -> void:
	_barra.modulate.a = 1.0


func paciencia(f: float) -> void:
	_barra.value = f
	UIPalette.tinta_barra(_barra, UIPalette.OK if f > 0.5 else (UIPalette.WARN if f > 0.25 else UIPalette.BAD))


func _hay() -> void:
	if _pedido.requested_item == null:
		return
	var si: bool = InventoryManager.get_item_count(_pedido.requested_item) >= _pedido.requested_quantity
	_cuanto.add_theme_color_override(&"font_color", UIPalette.OK if si else UIPalette.TEXT)


func _process(delta: float) -> void:
	_acum += delta
	if _acum < 0.15 or _pedido == null or not is_visible_in_tree():
		return
	_acum = 0.0
	var quien: Node2D = get_parent()
	var d: Vector2 = quien.get_global_mouse_position() - (quien.global_position + Vector2(0, -50))
	_nombre.visible = absf(d.x) < CERCA and absf(d.y) < CERCA * 1.6
	_hay()
