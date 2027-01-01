extends PanelContainer
## El refugio de la villa: quién busca casa, quién la tiene y quién se queda en el corral.

const PANEL_NAME: StringName = &"mascotas"

var _titulo: Label
var _rejilla: GridContainer
var _botones: Dictionary = {}   ## id -> botón de adoptar


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	custom_minimum_size = Vector2(1080, 760)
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
	var x := _boton("×", UIManager.close_active)
	x.custom_minimum_size.x = 48
	cab.add_child(x)
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	_rejilla = GridContainer.new()
	_rejilla.columns = 2
	_rejilla.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_rejilla.add_theme_constant_override(&"h_separation", 8)
	_rejilla.add_theme_constant_override(&"v_separation", 8)
	s.add_child(_rejilla)
	visibility_changed.connect(_montar)
	MascotaManager.cambiado.connect(_montar)
	InventoryManager.coins_changed.connect(func(_n): _precios())


func _boton(t: String, al_pulsar: Callable) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(b)
	b.pressed.connect(al_pulsar)
	return b


func _montar() -> void:
	if not visible:
		return
	_titulo.text = "El refugio: %d de %d contigo" % [MascotaManager.acompanan(), MascotaManager.EN_CASA]
	_botones.clear()
	for c in _rejilla.get_children():
		_rejilla.remove_child(c)
		c.queue_free()
	for id in Mascotas.M:
		_rejilla.add_child(_ficha(id))
	_precios()


func _ficha(id: StringName) -> Control:
	var m: Dictionary = Mascotas.M[id]
	var mia: bool = MascotaManager.tiene(id)
	var caja := PanelContainer.new()
	caja.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var sb := StyleBoxFlat.new()
	sb.bg_color = UIPalette.fondo(UIPalette.SURFACE, 0.95)
	sb.border_color = UIPalette.OK if MascotaManager.en_casa(id) else UIPalette.borde(0.5)
	sb.set_border_width_all(1)
	UIPalette.pixelar(sb)
	sb.set_content_margin_all(10)
	caja.add_theme_stylebox_override(&"panel", sb)
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 10)
	caja.add_child(f)
	var cara := MesaMezcla._icono(Mascotas.retrato(id), 156)
	cara.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	f.add_child(cara)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	f.add_child(v)
	var t := Label.new()
	t.text = MascotaManager.nombre(id)
	UIPalette.fuente(t)
	t.add_theme_color_override(&"font_color", UIPalette.TEXT)
	v.add_child(t)
	v.add_child(MesaMezcla._texto(m.especie, UIPalette.GOLD))
	v.add_child(MesaMezcla._texto(m.dice, UIPalette.TEXT_DIM))
	if not m.trae.is_empty():
		var q: Array = m.trae.map(func(i): return load("res://data/items/%s.tres" % i).display_name)
		v.add_child(MesaMezcla._texto("Suele traer: %s." % " o ".join(q), UIPalette.TEXT_DIM))
	if id == &"gato":
		v.add_child(MesaMezcla._texto("Siempre contigo.", UIPalette.OK))
	elif not mia:
		var b := _boton(NumFormat.short(m.coste), func(): MascotaManager.adoptar(id))
		b.icon = load("res://art/sprites/ui/res_coin.png")
		b.tooltip_text = "Adoptar"
		_botones[id] = b
		v.add_child(b)
	elif MascotaManager.en_casa(id):
		v.add_child(_boton("Que se quede aquí", func(): MascotaManager.mudar(id, false)))
	else:
		var b := _boton("Llevar a la tienda", func(): MascotaManager.mudar(id, true))
		b.disabled = not MascotaManager.cabe()
		b.tooltip_text = "" if MascotaManager.cabe() else "Ya van tres contigo"
		v.add_child(b)
	return caja


func _precios() -> void:
	for id in _botones:
		_botones[id].disabled = InventoryManager.arcane_coins < Mascotas.M[id].coste
