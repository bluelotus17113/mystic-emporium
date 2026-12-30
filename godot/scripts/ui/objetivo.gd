class_name Objetivo
extends VBoxContainer
## Lo siguiente que hacer, siempre a la vista bajo la barra de arriba, y la meta
## grande por la que se ahorra. Pulsar lleva a donde se hace.

const ANCHO: float = 560.0

var _boton: Button
var _icono: TextureRect
var _titulo: Label
var _detalle: Label
var _meta: Button
var _meta_texto: Label
var _meta_barra: ProgressBar
var _hay: Dictionary = {}
var _acum: float = 1.0


func _ready() -> void:
	name = "Objetivo"
	position = Vector2(24, 78)
	custom_minimum_size.x = ANCHO
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_constant_override(&"separation", 6)
	_boton = _pildora(98)
	var fila: HBoxContainer = _boton.get_child(0)
	_icono = MesaMezcla._icono(null, 48)
	fila.add_child(_icono)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override(&"separation", 0)
	fila.add_child(v)
	_titulo = _linea(v, UIPalette.GOLD)
	_detalle = _linea(v, UIPalette.TEXT)
	_detalle.remove_theme_font_override(&"font")   # la frase larga, con la letra de leer
	_detalle.add_theme_font_size_override(&"font_size", 20)
	_detalle.add_theme_constant_override(&"line_spacing", -4)
	_detalle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_detalle.max_lines_visible = 2
	_detalle.clip_text = false
	_detalle.custom_minimum_size.y = 48
	_boton.pressed.connect(ir)
	_meta = _pildora(48)
	fila = _meta.get_child(0)
	fila.add_child(MesaMezcla._icono(load("res://art/sprites/ui/glyph/tab_villa.png"), 36))
	_meta_texto = _linea(fila, UIPalette.TEXT_DIM)
	_meta_texto.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_meta_barra = ProgressBar.new()
	_meta_barra.custom_minimum_size = Vector2(96, 12)
	_meta_barra.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_meta_barra.show_percentage = false
	_meta_barra.max_value = 1.0
	_meta_barra.step = 0.01
	_meta_barra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fila.add_child(_meta_barra)
	_meta.pressed.connect(func(): UIManager.toggle(&"villa"))


func _pildora(alto: float) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(ANCHO, alto)
	b.focus_mode = Control.FOCUS_NONE
	for e in [&"normal", &"hover", &"pressed"]:
		b.add_theme_stylebox_override(e, UIPalette.marco("chip" if e == &"normal" else "chip_" + String(e)))
	var f := HBoxContainer.new()
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.add_theme_constant_override(&"separation", 10)
	f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 12)
	f.offset_top = 3
	f.offset_bottom = -3
	b.add_child(f)
	add_child(b)
	return b


func _linea(padre: Node, c: Color) -> Label:
	var l := Label.new()
	UIPalette.fuente(l)
	l.add_theme_color_override(&"font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	padre.add_child(l)
	return l


func _process(delta: float) -> void:
	_acum += delta
	if _acum < 0.5:
		return
	_acum = 0.0
	visible = not TutorialManager.active and not TutorialManager.hablando and not SiegeManager.is_active()
	if visible:
		refrescar()


func refrescar() -> void:
	_hay = Guia.objetivo()
	_titulo.text = _hay.titulo
	_detalle.text = _hay.detalle
	_icono.texture = _hay.icono
	_boton.tooltip_text = "%s\n%s" % [_hay.titulo, _hay.detalle]
	var p: Dictionary = VillaManager.siguiente()
	_meta.visible = not p.is_empty() and TutorialManager.esta_abierto(&"villa")
	if p.is_empty():
		return
	var f: float = clampf(float(InventoryManager.arcane_coins) / p.coste, 0.0, 1.0)
	_meta_texto.text = "%s: %s" % ["Ya puedes arreglar" if f >= 1.0 else "Villa", p.nombre.to_lower()]
	_meta_barra.visible = f < 1.0
	_meta_texto.add_theme_color_override(&"font_color", UIPalette.OK if f >= 1.0 else UIPalette.TEXT_DIM)
	_meta_barra.value = f
	UIPalette.tinta_barra(_meta_barra, UIPalette.OK if f >= 1.0 else UIPalette.GOLD)
	_meta.tooltip_text = "Restaurar la villa: %s\n%s de %s monedas" % [p.nombre,
		NumFormat.short(InventoryManager.arcane_coins), NumFormat.short(p.coste)]


func ir() -> void:
	if _hay.has("ir"):
		_hay.ir.call()
	elif _hay.get("panel", &"") != &"":
		UIManager.toggle(_hay.panel)
	elif _hay.has("plan"):
		Guia.ir(_hay.plan)
