extends CanvasLayer
## Modo compacto: la tienda viva en una franja abajo de la pantalla. La cámara sigue a la
## maga; arriba, lo justo; y la fila de botones solo sale al acercar el ratón. No avisa
## de nada: se mira cuando apetece. Para lo demás, los botones vuelven al juego entero.

const ZOOM: float = 1.5              ## un píxel del dibujo, dos de pantalla
const PANELES: Array = [
	["tab_build", "Construir", &"build"], ["tab_workers", "Ayudantes", &"shop"], ["tab_isla", "La isla", &"isla"],
	["quest", "Pedidos", &"orders"], ["tab_recipes", "Recetario", &"recipe_book"],
]
const WIDGETS: Array = [["casilla_si", "Tareas", "--todo"], ["phase_day", "Pomodoro", "--pomodoro"]]

var _monedas: Label
var _bolsa: Label
var _fama: Label
var _hora: Label
var _ahora: Button
var _botones: HBoxContainer
var _pids: Dictionary = {}
var _hay: Dictionary = {}
var _acum: float = 1.0


func _ready() -> void:
	hide()
	var raiz := Control.new()
	raiz.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	var arriba := _fila(raiz, Control.PRESET_TOP_WIDE)
	var datos := PanelContainer.new()
	datos.add_theme_stylebox_override(&"panel", UIPalette.marco("chip"))
	arriba.add_child(datos)
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 14)
	datos.add_child(f)
	_monedas = _dato(f, "res://art/sprites/ui/res_coin.png", UIPalette.GOLD)
	_bolsa = _dato(f, "res://art/sprites/ui/res_bag.png", UIPalette.TEXT)
	_fama = _dato(f, "res://art/sprites/ui/res_star.png", UIPalette.ARCANE)
	_hora = _dato(f, "res://art/sprites/ui/glyph/phase_day.png", UIPalette.TEXT)
	_ahora = _boton("", "", func(): Guia.fabricar(_hay.plan) if _hay.get("plan", {}).get("paso") == &"fabricar" else _agrandar(_hay.get("panel", &"")))
	arriba.add_child(_ahora)
	arriba.add_child(preload("res://scripts/ui/order_tickets.gd").new())
	_botones = _fila(raiz, Control.PRESET_BOTTOM_WIDE)
	for z in [["zone_prev", "Sala anterior", "prev_zone"], ["zone_next", "Sala siguiente", "next_zone"]]:
		_botones.add_child(_boton(z[0], z[1], func(): _camara().call(z[2])))
	_botones.add_child(_boton("follow", "Seguir a la maga", _seguir))
	var hueco := Control.new()
	hueco.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hueco.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_botones.add_child(hueco)
	for p in PANELES:
		_botones.add_child(_boton(p[0], p[1], _agrandar.bind(p[2])))
	for w in WIDGETS:
		_botones.add_child(_boton(w[0], w[1], _widget.bind(w[2])))
	var salir := _boton("tab_villa", "Volver al juego entero (F12)", _agrandar.bind(&""))
	salir.text = "Agrandar"
	_botones.add_child(salir)
	WindowController.mode_changed.connect(_on_mode_changed)
	# Un clic en una estación o parcela quiere su panel, y en la franja no cabe.
	UIManager.panel_opened.connect(func(_p: StringName):
		if visible:
			WindowController.exit_compact_mode())


func _fila(raiz: Control, donde: int) -> HBoxContainer:
	var f := HBoxContainer.new()
	f.set_anchors_and_offsets_preset(donde, Control.PRESET_MODE_MINSIZE, 12)
	f.grow_vertical = Control.GROW_DIRECTION_BEGIN if donde == Control.PRESET_BOTTOM_WIDE else Control.GROW_DIRECTION_END
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.add_theme_constant_override(&"separation", 8)
	raiz.add_child(f)
	return f


func _dato(f: Node, icono: String, color: Color) -> Label:
	f.add_child(MesaMezcla._icono(load(icono), 36))
	var l := IslaPanel._rotulo("")
	l.add_theme_color_override(&"font_color", color)
	f.add_child(l)
	return l


func _boton(glifo: String, ayuda: String, al_pulsar: Callable) -> Button:
	var b := IslaPanel._boton("", al_pulsar)
	b.tooltip_text = ayuda
	b.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	b.custom_minimum_size.y = 48
	if glifo != "":
		b.icon = load("res://art/sprites/ui/glyph/%s.png" % glifo)
	for e in [&"normal", &"hover", &"pressed"]:
		b.add_theme_stylebox_override(e, UIPalette.marco("chip" if e == &"normal" else "chip_" + String(e)))
	return b


func _camara() -> Node:
	return get_tree().get_first_node_in_group("zone_camera")


func _seguir() -> void:
	_camara().follow_node(get_tree().get_first_node_in_group("protagonist"), ZOOM)


func _agrandar(panel: StringName) -> void:
	WindowController.exit_compact_mode()
	if panel != &"":
		UIManager.open(panel)


## Tareas y Pomodoro son ventanas aparte; el mismo botón las cierra.
func _widget(arg: String) -> void:
	if _pids.has(arg) and OS.is_process_running(_pids[arg]):
		OS.kill(_pids[arg])
		_pids.erase(arg)
		return
	var args: PackedStringArray = []
	if OS.has_feature("editor"):
		args = ["--path", ProjectSettings.globalize_path("res://")]
	args.append_array(["--", arg])
	_pids[arg] = OS.create_process(OS.get_executable_path(), args)


func _on_mode_changed(compacto: bool) -> void:
	visible = compacto
	if compacto:
		_acum = 1.0
		_seguir()
	elif _camara() != null:
		_camara().stop_follow()


func _process(delta: float) -> void:
	if not visible:
		return
	var dentro: bool = Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).has_point(get_viewport().get_mouse_position())
	_botones.modulate.a = move_toward(_botones.modulate.a, 1.0 if dentro and _raton_dentro else 0.0, delta * 5.0)
	_botones.visible = _botones.modulate.a > 0.0
	_acum += delta
	if _acum < 0.5:
		return
	_acum = 0.0
	_monedas.text = NumFormat.short(InventoryManager.arcane_coins)
	_bolsa.text = "%s/%s" % [NumFormat.short(InventoryManager.get_total_count()), NumFormat.short(InventoryManager.max_capacity)]
	_fama.text = NumFormat.short(InventoryManager.reputation)
	_hora.text = "D%d · %s" % [CalendarManager.current_day, CalendarManager.get_clock_string()]
	_hay = Guia.objetivo()
	_ahora.text = _hay.titulo
	_ahora.icon = _hay.icono
	_ahora.add_theme_constant_override(&"icon_max_width", 36)
	_ahora.tooltip_text = _hay.detalle


var _raton_dentro: bool = true


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_MOUSE_ENTER:
		_raton_dentro = true
	elif what == NOTIFICATION_WM_MOUSE_EXIT:
		_raton_dentro = false
