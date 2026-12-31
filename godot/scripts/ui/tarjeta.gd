class_name Tarjeta
extends PanelContainer
## Tarjeta discreta en la esquina de abajo a la izquierda: título, unas líneas y
## botón de cerrar. No oscurece, no pausa y no tapa los paneles. Las que llegan
## con otra abierta esperan su turno.

const ANCHO: float = 430.0
const MARGEN: float = 24.0

static var _cola: Array = []
static var _abierta: Tarjeta = null


static func mostrar(padre: Node, titulo: String, lineas: Array, extra: String = "", al_extra := Callable(), gesto: int = -1) -> void:
	if padre == null or lineas.is_empty():
		return
	_cola.append([weakref(padre), titulo, lineas, extra, al_extra, gesto])
	_siguiente()


static func _siguiente() -> void:
	if is_instance_valid(_abierta):
		return
	while not _cola.is_empty():
		var d: Array = _cola.pop_front()
		var padre: Node = d[0].get_ref()   # la escena pudo cambiar mientras esperaba
		if padre != null:
			_abierta = Tarjeta.new()
			padre.add_child(_abierta)
			_abierta._montar(d[1], d[2], d[3], d[4], d[5])
			return


## `gesto`: si lo dice la maga, con qué cara (ver Bocadillo); -1 = sin retrato.
func _montar(titulo: String, lineas: Array, extra: String, al_extra: Callable, gesto: int) -> void:
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 18.0, 14.0))
	custom_minimum_size.x = ANCHO
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 8)
	if gesto >= 0:
		custom_minimum_size.x = 580.0   # cabe a la izquierda de la barra de botones
		var f := HBoxContainer.new()
		f.add_theme_constant_override(&"separation", 16)
		add_child(f)
		f.add_child(Bocadillo.retrato(gesto))
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		f.add_child(v)
	else:
		add_child(v)
	var t := Label.new()
	t.text = titulo
	UIPalette.fuente(t)
	t.add_theme_color_override(&"font_color", UIPalette.GOLD)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(t)
	for linea in lineas:
		var l := Label.new()
		l.text = linea
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override(&"font_size", 20)
		l.add_theme_color_override(&"font_color", UIPalette.TEXT)
		v.add_child(l)
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_END
	fila.add_theme_constant_override(&"separation", 8)
	v.add_child(fila)
	if extra != "":
		var e := _boton(fila, extra)
		e.pressed.connect(al_extra)
		e.pressed.connect(cerrar)
	_boton(fila, "Vale").pressed.connect(cerrar)
	set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	offset_left = MARGEN
	offset_top = -MARGEN
	offset_bottom = -MARGEN
	# Con un panel abierto espera: abajo a la izquierda taparía sus botones.
	visible = UIManager.get_active_panel_name() == &""
	UIManager.panel_opened.connect(func(_p): hide())
	UIManager.panel_closed.connect(func(_p): show())
	modulate.a = 0.0
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "modulate:a", 1.0, 0.25)
	tw.tween_property(self, "offset_left", MARGEN, 0.4).from(MARGEN - 60.0)


func _boton(fila: Node, texto: String) -> Button:
	var b := Button.new()
	b.text = texto
	b.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(b)
	fila.add_child(b)
	return b


func cerrar() -> void:
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 0.0, 0.18)
	tw.tween_callback(queue_free)


func _exit_tree() -> void:
	if _abierta == self:
		_abierta = null
		_siguiente.call_deferred()
