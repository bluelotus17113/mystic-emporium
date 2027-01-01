extends PanelContainer
## Qué se enseña en la vitrina: se elige de la bolsa con un clic.

const PANEL_NAME: StringName = &"vitrina"
const COLUMNAS: int = 9

var _titulo: Label
var _que: Label
var _temas: HFlowContainer
var _dice_tema: Label
var _rejilla: GridContainer
var _pie: Label
var _vaciar: Button


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	custom_minimum_size = Vector2(760, 640)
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
	_temas = HFlowContainer.new()
	_temas.add_theme_constant_override(&"h_separation", 6)
	_temas.add_theme_constant_override(&"v_separation", 6)
	v.add_child(_temas)
	_dice_tema = MesaMezcla._texto("", UIPalette.TEXT)
	v.add_child(_dice_tema)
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
	_montar_temas()
	for c in _rejilla.get_children():
		_rejilla.remove_child(c)
		c.queue_free()
	var hay: Array = InventoryManager.items.keys().filter(func(id): return InventoryManager.items[id] > 0).map(
		func(id): return InventoryManager.item_lookup.get(id)).filter(func(x): return x != null)
	# Primero lo que va con el tema.
	var casa := func(x): return Temas.casa(RecepcionManager.tema, x)
	hay.sort_custom(func(a, b): return a.base_value > b.base_value if casa.call(a) == casa.call(b) else casa.call(a))
	for x in hay:
		_rejilla.add_child(_celda(x, x == i))
	if hay.is_empty():
		_rejilla.columns = 1
		_rejilla.add_child(MesaMezcla._texto_corto("La bolsa está vacía. Fabrica algo y vuelve."))
	else:
		_rejilla.columns = COLUMNAS
	_pie.text = frase_encanto()


## El tema del escaparate es de toda la sala, no de esta vitrina.
func _montar_temas() -> void:
	for c in _temas.get_children():
		_temas.remove_child(c)
		c.queue_free()
	for t in [&""] + Temas.T.keys():
		var b := _boton("Sin tema" if t == &"" else Temas.T[t].nombre, func():
			RecepcionManager.poner_tema(t)
			AudioManager.play_named(&"ui_click")
			_montar())
		if t != &"":
			b.icon = OrderManager._find_item_by_id(Temas.T[t].cosas[0]).icon
			b.add_theme_constant_override(&"icon_max_width", 28)
		if t == RecepcionManager.tema:
			b.add_theme_stylebox_override(&"normal", UIPalette.marco("chip_hover"))
			b.add_theme_color_override(&"font_color", UIPalette.GOLD)
		_temas.add_child(b)
	var tema: StringName = RecepcionManager.tema
	if tema == &"":
		_dice_tema.text = "Ponle un tema al escaparate y cambiará quién viene y qué busca."
		return
	var n: int = roundi(RecepcionManager.tiron() * 100.0)
	_dice_tema.text = "Escaparate de %s: atrae a %s. " % [Temas.T[tema].nombre.to_lower(), Temas.T[tema].viene] + (
		"Pon en la vitrina algo a juego (sale primero, en dorado) para que se note." if n == 0
		else "Ahora llama a %d de cada 100; con más vitrinas a juego, a más." % n)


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
	if Temas.casa(RecepcionManager.tema, x):
		b.tooltip_text += "\nVa con el escaparate"
		for e in [&"normal", &"hover", &"pressed"]:
			b.get_theme_stylebox(e).modulate_color = Color(1.5, 1.25, 0.7)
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
