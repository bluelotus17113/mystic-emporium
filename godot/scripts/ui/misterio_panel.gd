extends PanelContainer
## Alguien cuenta lo que le pasa y tú eliges de la bolsa qué darle (ver Misterios).
## Lo que ya se probó con ese mismo problema queda señalado.

const PANEL_NAME: StringName = &"misterio"
const COLUMNAS: int = 9

var _titulo: Label
var _dice: Label
var _pista: Button
var _rejilla: GridContainer
var _icono: TextureRect
var _que: Label
var _dar: Button
var _elegido: ItemData = null


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	custom_minimum_size = Vector2(760, 590)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 12)
	add_child(v)
	var cab := HBoxContainer.new()
	v.add_child(cab)
	_titulo = Label.new()
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UIPalette.fuente(_titulo)
	_titulo.add_theme_color_override(&"font_color", UIPalette.GOLD)
	cab.add_child(_titulo)
	cab.add_child(_boton("×", UIManager.close_active))
	_dice = MesaMezcla._texto("", UIPalette.TEXT)
	_dice.add_theme_font_size_override(&"font_size", 26)
	_dice.custom_minimum_size.y = 74
	v.add_child(_dice)
	_pista = _boton("¿Cómo que…?", _explicar)
	_pista.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(_pista)
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	_rejilla = GridContainer.new()
	_rejilla.add_theme_constant_override(&"h_separation", 6)
	_rejilla.add_theme_constant_override(&"v_separation", 6)
	s.add_child(_rejilla)
	var pie := HBoxContainer.new()
	pie.custom_minimum_size.y = 72
	pie.add_theme_constant_override(&"separation", 12)
	v.add_child(pie)
	_icono = MesaMezcla._icono(null, 56)
	pie.add_child(_icono)
	_que = MesaMezcla._texto("", UIPalette.TEXT_DIM)
	_que.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_que.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pie.add_child(_que)
	_dar = _boton("Dárselo", _entregar)
	_dar.custom_minimum_size = Vector2(150, 48)
	_dar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pie.add_child(_dar)
	visibility_changed.connect(func():
		if visible:
			_elegido = null
			_montar())
	OrderManager.queue_changed.connect(func():
		if visible and not OrderManager.get_active_orders().has(OrderManager.misterio_abierto):
			UIManager.close_active())


func _boton(t: String, que: Callable) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size.x = 48
	UIPalette.fuente(b)
	b.pressed.connect(que)
	return b


func _ha_llegado() -> bool:
	var c = OrderManager.misterio_abierto.customer
	return is_instance_valid(c) and c.state == GameEnums.WorkerState.WAITING


func _montar() -> void:
	var a = OrderManager.misterio_abierto
	if a == null or a.data.misterio == &"":
		return
	var m: Dictionary = Misterios.M[a.data.misterio]
	var esta: bool = _ha_llegado()
	_titulo.text = AlbumManager.nombre(a.skin) + " no sabe qué pedir"
	_dice.text = "«%s»" % m.dice if esta else "Viene de camino. En cuanto llegue te cuenta qué le pasa."
	_pista.visible = esta
	_pista.disabled = false
	for c in _rejilla.get_children():
		_rejilla.remove_child(c)
		c.queue_free()
	var hay: Array = InventoryManager.items.keys().filter(func(id): return InventoryManager.items[id] > 0).map(
		func(id): return InventoryManager.item_lookup.get(id)).filter(func(x): return x != null)
	hay.sort_custom(func(x, y): return x.base_value < y.base_value)
	_rejilla.columns = COLUMNAS if not hay.is_empty() else 1
	if hay.is_empty():
		_rejilla.add_child(MesaMezcla._texto_corto("La bolsa está vacía. Te espera: ve a por algo."))
	var ya: Dictionary = AlbumManager.misterios.get(String(a.data.misterio), {}) if esta else {}
	for x in hay:
		_rejilla.add_child(_celda(x, ya))
	_pie()


func _celda(x: ItemData, ya: Dictionary) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(74, 74)
	b.focus_mode = Control.FOCUS_NONE
	b.tooltip_text = x.display_name
	b.set_meta(&"item", x)
	var i := MesaMezcla._icono(x.icon, 44)
	i.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 12)
	b.add_child(i)
	if ya.has(String(x.id)):
		var era: bool = ya[String(x.id)]
		b.tooltip_text += "\n" + ("Con otra persona funcionó." if era else "Ya lo probaste: no era eso.")
		if era:
			var g := MesaMezcla._icono(load("res://art/sprites/ui/glyph/hecho.png"), 24)
			g.position = Vector2(46, 46)
			b.add_child(g)
		else:
			i.modulate = Color(1, 1, 1, 0.35)
	b.pressed.connect(func():
		_elegido = x
		AudioManager.play_named(&"ui_click")
		_pie())
	return b


func _pie() -> void:
	for b in _rejilla.get_children():
		if b is Button:
			for e in [&"normal", &"hover", &"pressed"]:
				b.add_theme_stylebox_override(e, UIPalette.marco("chip_hover" if b.get_meta(&"item") == _elegido or e == &"hover" else "chip"))
	_icono.texture = _elegido.icon if _elegido != null else null
	_que.text = "Elige algo de la bolsa. Si no tienes nada que le sirva, no tiene prisa." if _elegido == null \
			else "%s. %s" % [_elegido.display_name, _elegido.description]
	_dar.visible = _elegido != null and _ha_llegado()


func _explicar() -> void:
	_pista.disabled = true
	_dice.text += "\n«%s»" % Misterios.M[OrderManager.misterio_abierto.data.misterio].pista
	AudioManager.play_named(&"ui_click")


func _entregar() -> void:
	var a = OrderManager.misterio_abierto
	if _elegido != null and _ha_llegado():
		UIManager.close_active()   # lo que contesta se ve en la sala
		OrderManager.dar(a, _elegido)
