class_name IslaPanel
extends PanelContainer
## La isla: a quién mandar a cada bioma, los sitios encontrados y lo que han contado
## los que volvieron.

const PANEL_NAME: StringName = &"isla"

var _titulo: Label
var _quien: Button
var _repetir: Button
var _cuerpo: VBoxContainer
var _elegido: WorkerBase = null
var _barras: Dictionary = {}   ## bioma -> [barra, etiqueta]


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	custom_minimum_size = Vector2(960, 780)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 10)
	add_child(v)
	var cab := HBoxContainer.new()
	cab.add_theme_constant_override(&"separation", 8)
	v.add_child(cab)
	_titulo = Label.new()
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UIPalette.fuente(_titulo)
	_titulo.add_theme_color_override(&"font_color", UIPalette.GOLD)
	cab.add_child(_titulo)
	_repetir = _boton("", func():
		IslaManager.repetir = not IslaManager.repetir
		_montar())
	_repetir.tooltip_text = "Si está puesto, quien vuelve sale otra vez al mismo sitio"
	cab.add_child(_repetir)
	cab.add_child(_boton("Ver la isla", func():
		UIManager.close_active()
		get_tree().get_first_node_in_group("zone_camera").goto_zone(&"natural")))
	cab.add_child(_boton("Explorar", func():
		UIManager.close_active()
		get_tree().get_first_node_in_group("protagonist")._menu_explorar()))
	cab.get_child(-1).tooltip_text = "La maga sale a descubrir lo que aún está en negro"
	cab.add_child(_boton("×", UIManager.close_active))
	_quien = _boton("", _otro)
	_quien.tooltip_text = "Clic: elegir a otro ayudante"
	v.add_child(_quien)
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	_cuerpo = VBoxContainer.new()
	_cuerpo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_cuerpo.add_theme_constant_override(&"separation", 8)
	s.add_child(_cuerpo)
	visibility_changed.connect(func():
		if visible:
			_montar())
	IslaManager.cambio.connect(func():
		if visible:
			_montar())


static func _boton(t: String, al_pulsar: Callable) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(b)
	b.pressed.connect(al_pulsar)
	return b


func _otro() -> void:
	var l: Array = IslaManager.libres()
	if not l.is_empty():
		_elegido = l[(l.find(_elegido) + 1) % l.size()]
	_montar()


func _montar() -> void:
	for c in _cuerpo.get_children():
		_cuerpo.remove_child(c)
		c.queue_free()
	_barras.clear()
	var libres: Array = IslaManager.libres()
	if not is_instance_valid(_elegido) or _elegido not in libres:
		_elegido = null if libres.is_empty() else libres[0]
	_titulo.text = "La isla: %d de %d hallazgos" % [IslaManager.hallados.size(), IslaManager.HALLAZGOS.size()]
	_repetir.text = "Repetir: %s" % ("sí" if IslaManager.repetir else "no")
	_quien.disabled = libres.size() < 2
	_quien.text = "Contrata a un ayudante del patio para explorar" if _elegido == null and IslaManager._gente().is_empty() \
			else "Todos están de viaje" if _elegido == null \
			else "Irá %s · Nivel %d" % [_elegido.worker_name, _elegido.level]
	_quien.icon = _elegido._portrait_texture() if _elegido != null else null
	_quien.add_theme_constant_override(&"icon_max_width", 40)
	for b in IslaManager.BIOMAS:
		_cuerpo.add_child(_bioma(b))
	for id in IslaManager.apartado:
		var i: ItemData = load("res://data/items/%s.tres" % id)
		_cuerpo.add_child(MesaMezcla._texto("%d %s esperan a que haya sitio en la mochila." % [IslaManager.apartado[id], i.display_name], UIPalette.WARN))
	_cuerpo.add_child(_rotulo("Hallazgos"))
	var g := GridContainer.new()
	g.columns = 4
	g.add_theme_constant_override(&"h_separation", 8)
	g.add_theme_constant_override(&"v_separation", 8)
	_cuerpo.add_child(g)
	for h in IslaManager.HALLAZGOS:
		g.add_child(_hallazgo(h))
	_cuerpo.add_child(_rotulo("Lugares: %d de %d" % [IslaManager.lugares.size(), IslaManager.lugares_abiertos().size()]))
	var gl := GridContainer.new()
	gl.columns = 4
	gl.add_theme_constant_override(&"h_separation", 8)
	gl.add_theme_constant_override(&"v_separation", 8)
	_cuerpo.add_child(gl)
	for l in IslaManager.lugares_abiertos():
		gl.add_child(_lugar(l))
	if not IslaManager.cuaderno.is_empty():
		_cuerpo.add_child(_rotulo("Cuaderno de viaje"))
	for c in IslaManager.cuaderno.slice(0, 6):
		_cuerpo.add_child(MesaMezcla._texto("%s (%s). %s" % [c.quien, c.trajo, c.texto], UIPalette.TEXT_DIM))
	_tiempos()


static func _rotulo(t: String) -> Label:
	var l := Label.new()
	l.text = t
	UIPalette.fuente(l)
	l.add_theme_color_override(&"font_color", UIPalette.GOLD)
	return l


static func _caja(borde: Color) -> PanelContainer:
	var c := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = UIPalette.fondo(UIPalette.SURFACE, 0.95)
	sb.border_color = borde
	sb.set_border_width_all(1)
	UIPalette.pixelar(sb)
	sb.set_content_margin_all(10)
	c.add_theme_stylebox_override(&"panel", sb)
	return c


func _bioma(b: StringName) -> Control:
	var d: Dictionary = IslaManager.BIOMAS[b]
	var item: ItemData = IslaManager.item_de(b)
	var w: WorkerBase = IslaManager.en(b)
	var caja := _caja(UIPalette.GOLD_DIM if w != null else UIPalette.borde(0.5))
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 12)
	caja.add_child(f)
	f.add_child(MesaMezcla._icono(item.icon, 64))
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	f.add_child(v)
	v.add_child(_rotulo(d.nombre))
	v.add_child(MesaMezcla._texto("%s · tienes %d" % [item.display_name, InventoryManager.get_item_count(item)], UIPalette.TEXT_DIM))
	if w != null:
		var der := VBoxContainer.new()
		der.custom_minimum_size.x = 380
		der.alignment = BoxContainer.ALIGNMENT_CENTER
		f.add_child(der)
		var l := MesaMezcla._texto("", UIPalette.TEXT)
		der.add_child(l)
		var barra := ProgressBar.new()
		barra.custom_minimum_size.y = 14
		barra.show_percentage = false
		barra.max_value = 1.0
		barra.step = 0.001
		der.add_child(barra)
		_barras[b] = [barra, l]
		return caja
	for i in IslaManager.VIAJES.size():
		var viaje: Dictionary = IslaManager.VIAJES[i]
		var boton := _boton("%s\n%d min" % [viaje.nombre, viaje.min], func(): IslaManager.enviar(_elegido, b, i))
		boton.custom_minimum_size = Vector2(150, 76)
		boton.disabled = _elegido == null or SiegeManager.is_active()
		boton.tooltip_text = "Trae unas %d unidades de %s" % [viaje.trae, item.display_name]
		f.add_child(boton)
	return caja


func _hallazgo(h: Dictionary) -> Control:
	var ya: bool = h.id in IslaManager.hallados
	var pista: bool = h.id in IslaManager.pistas
	var caja := _caja(UIPalette.OK if ya else UIPalette.borde(0.4))
	caja.custom_minimum_size = Vector2(218, 150)
	caja.tooltip_text = h.texto if ya else h.pista if pista else "Está en: %s. Un explorador podría traer una pista." % IslaManager.BIOMAS[h.bioma].nombre
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caja.add_child(v)
	var i := MesaMezcla._icono(load("res://art/sprites/environment/secreto_%s.png" % h.id), 72)
	if not ya:
		i.material = MesaMezcla._silueta()
	v.add_child(i)
	var l := MesaMezcla._texto(h.nombre if ya else h.pista if pista else IslaManager.BIOMAS[h.bioma].nombre,
		UIPalette.TEXT if ya else UIPalette.ARCANE if pista else UIPalette.TEXT_OFF)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(l)
	return caja


func _lugar(l: Dictionary) -> Control:
	var ya: bool = l.id in IslaManager.lugares
	var visto: bool = l.id in IslaManager.visitados
	var donde: String = "La pradera" if l.bioma == &"meadow" else IslaManager.BIOMAS[l.bioma].nombre
	var caja := _caja(UIPalette.OK if visto else UIPalette.GOLD_DIM if ya else UIPalette.borde(0.4))
	caja.custom_minimum_size = Vector2(218, 190)
	caja.tooltip_text = l.texto if visto else "Tócalo en la isla para saber su historia" if ya else "Sigue en negro. Está en: %s." % donde
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caja.add_child(v)
	var i := MesaMezcla._icono(load("res://art/sprites/environment/lugar_%s.png" % l.id), 72)
	if not ya:
		i.material = MesaMezcla._silueta()
	v.add_child(i)
	var t := MesaMezcla._texto(l.nombre if ya else donde, UIPalette.TEXT if ya else UIPalette.TEXT_OFF)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.size_flags_vertical = Control.SIZE_EXPAND_FILL
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(t)
	if ya:
		v.add_child(_boton("Ir", func():
			if get_tree().get_first_node_in_group("lugares").viajar(l.id):
				UIManager.close_active()))
		v.get_child(-1).tooltip_text = "La maga aparece allí"
	return caja


func _process(_delta: float) -> void:
	if visible:
		_tiempos()


func _tiempos() -> void:
	var ahora: float = Time.get_unix_time_from_system()
	for b in _barras:
		var w: WorkerBase = IslaManager.en(b)
		if w == null:
			continue
		var e: Dictionary = w.expedicion
		var falta: float = float(e.fin) - ahora
		_barras[b][0].value = clampf((ahora - float(e.ini)) / (float(e.fin) - float(e.ini)), 0.0, 1.0)
		_barras[b][1].text = "%s vuelve a casa" % w.worker_name if falta <= 0.0 \
				else "%s: %s, quedan %s" % [w.worker_name, IslaManager.VIAJES[int(e.viaje)].nombre.to_lower(),
					"%d min" % ceili(falta / 60.0) if falta >= 60.0 else "%d s" % ceili(falta)]
