extends PanelContainer
## Qué se enseña en la vitrina: se elige de la bolsa con un clic.

const PANEL_NAME: StringName = &"vitrina"
const COLUMNAS: int = 9

var _titulo: Label
var _que: Label
var _rejilla: GridContainer
var _pie: Label
var _vaciar: Button


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	custom_minimum_size = Vector2(760, 560)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 10)
	add_child(v)
	var cab := HBoxContainer.new()
	v.add_child(cab)
	_titulo = Label.new()
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UIPalette.fuente(_titulo)
	_titulo.add_theme_color_override(&"font_color", UIPalette.GOLD)
	cab.add_child(_titulo)
	_vaciar = _boton("Vaciar", func(): _poner(null))
	cab.add_child(_vaciar)
	cab.add_child(_boton("×", UIManager.close_active))
	_que = MesaMezcla._texto("", UIPalette.TEXT_DIM)
	v.add_child(_que)
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	_rejilla = GridContainer.new()
	_rejilla.columns = COLUMNAS
	_rejilla.add_theme_constant_override(&"h_separation", 6)
	_rejilla.add_theme_constant_override(&"v_separation", 6)
	s.add_child(_rejilla)
	_pie = MesaMezcla._texto("", UIPalette.TEXT_DIM)
	v.add_child(_pie)
	visibility_changed.connect(func():
		if visible:
			_montar())


func _boton(t: String, que: Callable) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size.x = 48
	UIPalette.fuente(b)
	b.pressed.connect(que)
	return b


func _montar() -> void:
	var v: Vitrina = RecepcionManager.vitrina if is_instance_valid(RecepcionManager.vitrina) else null
	if v == null:
		return
	var i: ItemData = v.item
	_titulo.text = "Vitrina" if i == null else i.display_name
	_vaciar.visible = i != null
	if not v.en_la_sala():
		_que.text = "En el taller no la ve nadie. Llévala a la recepción para que venda."
	elif i == null:
		_que.text = "Elige qué enseñar. Quien se pare a mirar puede llevárselo, de uno en uno."
	else:
		_que.text = "Se vende a %s cada una. Quedan %d; lo que ya te han pedido no se toca." % [
			NumFormat.short(RecepcionManager.precio(i)), RecepcionManager.disponible(i)]
	for c in _rejilla.get_children():
		_rejilla.remove_child(c)
		c.queue_free()
	var hay: Array = InventoryManager.items.keys().filter(func(id): return InventoryManager.items[id] > 0).map(
		func(id): return InventoryManager.item_lookup.get(id)).filter(func(x): return x != null)
	hay.sort_custom(func(a, b): return a.base_value > b.base_value)
	for x in hay:
		_rejilla.add_child(_celda(x, x == i))
	if hay.is_empty():
		_rejilla.columns = 1
		_rejilla.add_child(MesaMezcla._texto_corto("La bolsa está vacía. Fabrica algo y vuelve."))
	else:
		_rejilla.columns = COLUMNAS
	_pie.text = frase_encanto()


static func frase_encanto() -> String:
	var g: Dictionary = RecepcionManager.GRADOS[RecepcionManager.grado()]
	var t: String = "Recepción %s, encanto %d." % [g.nombre.to_lower(), RecepcionManager.encanto]
	if g.paciencia > 0.0:
		t += " Esperan un %d%% más y dan propina 1 de cada %d veces." % [roundi(g.paciencia * 100.0), roundi(1.0 / g.propina)]
	if RecepcionManager.falta() > 0:
		t += " Con %d más será %s." % [RecepcionManager.falta(), RecepcionManager.GRADOS[RecepcionManager.grado() + 1].nombre.to_lower()]
	return t


func _celda(x: ItemData, puesta: bool) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(74, 74)
	b.focus_mode = Control.FOCUS_NONE
	b.tooltip_text = "%s\nSe vende a %s" % [x.display_name, NumFormat.short(RecepcionManager.precio(x))]
	for e in [&"normal", &"hover", &"pressed"]:
		b.add_theme_stylebox_override(e, UIPalette.marco("chip_hover" if puesta or e == &"hover" else "chip"))
	var i := MesaMezcla._icono(x.icon, 40)
	i.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 12)
	i.offset_bottom = -20
	b.add_child(i)
	var n := MesaMezcla._texto_corto(NumFormat.short(InventoryManager.get_item_count(x)))
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	n.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE, Control.PRESET_MODE_MINSIZE, 6)
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(n)
	b.pressed.connect(_poner.bind(x))
	return b


func _poner(x: ItemData) -> void:
	if is_instance_valid(RecepcionManager.vitrina):
		RecepcionManager.vitrina.poner(x)
		AudioManager.play_named(&"build_place")
		_montar()
