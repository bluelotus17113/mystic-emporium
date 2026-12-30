extends CanvasLayer
## Modo compañero: la tienda viva en una ventanita, en uno de tres tamaños. Arriba, lo
## justo; la fila de botones solo sale al acercar el ratón. No avisa de nada: se mira
## cuando apetece. Solo F1 y «Agrandar» devuelven al juego entero.

const HERRAMIENTAS: Array = [
	["casilla_si", &"tareas"], ["reloj", &"concentracion"], ["notas", &"notas"], ["ambiente", &"ambiente"],
]
const ESTRECHA: float = 1100.0       ## por debajo, solo caben las monedas y la hora
const RECETAS: int = 7
const SIN_RESUMEN: float = 120.0     ## s: por menos no hay nada que contar
## Cómo se ve la tienda mientras alguien se concentra, y en el descanso.
const LUZ: Dictionary = {&"trabajo": Color(0.8, 0.76, 0.88), &"descanso": Color(1.0, 0.95, 0.88)}

var cajon: Cajon
var ficha: PanelContainer
var _monedas: Label
var _bolsa: Label
var _fama: Label
var _hora: Label
var _cuenta: Label
var _ahora: Button
var _botones: HBoxContainer
var _tamano: Button
var _hay: Dictionary = {}
var _acum: float = 1.0
var _estacion: Workstation = null
var _pintado: Array = []             ## lo que enseña la ficha, para no rehacerla en balde
var _al_entrar: Dictionary = {}
var _raton_dentro: bool = true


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
	_cuenta = _dato(f, "res://art/sprites/ui/glyph/reloj.png", UIPalette.OK)
	_ahora = _boton("", "", _al_objetivo)
	arriba.add_child(_ahora)
	arriba.add_child(preload("res://scripts/ui/order_tickets.gd").new())
	_botones = _fila(raiz, Control.PRESET_BOTTOM_WIDE)
	for z in [["zone_prev", "Sala anterior", "prev_zone"], ["zone_next", "Sala siguiente", "next_zone"]]:
		_botones.add_child(_boton(z[0], z[1], func(): _camara().call(z[2])))
	_botones.add_child(_boton("follow", "Volver con la maga", _seguir))
	var hueco := Control.new()
	hueco.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hueco.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_botones.add_child(hueco)
	cajon = Cajon.new()
	for h in HERRAMIENTAS:
		_botones.add_child(_boton(h[0], Cajon.PAGINAS[h[1]], func(): cajon.abrir(h[1])))
	_tamano = _boton("tamano", "", WindowController.cambiar_tamano)
	_botones.add_child(_tamano)
	var salir := _boton("tab_villa", "Volver al juego entero (F1)", _agrandar.bind(&""))
	salir.text = "Agrandar"
	_botones.add_child(salir)
	raiz.add_child(cajon)
	cajon.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 12)
	cajon.fase_cambiada.connect(_ambientar)
	ficha = PanelContainer.new()
	ficha.add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 16.0, 12.0))
	ficha.grow_horizontal = Control.GROW_DIRECTION_BOTH
	ficha.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ficha.hide()
	ficha.minimum_size_changed.connect(_colocar_ficha, CONNECT_DEFERRED)
	raiz.add_child(ficha)
	WindowController.mode_changed.connect(_on_mode_changed)
	WorkstationManager.workstation_clicked.connect(func(e): _estacion = e as Workstation)
	UIManager.panel_en_compania.connect(_sin_sitio)


func _fila(raiz: Control, donde: int) -> HBoxContainer:
	var f := HBoxContainer.new()
	f.set_anchors_and_offsets_preset(donde, Control.PRESET_MODE_MINSIZE, 12)
	f.grow_vertical = Control.GROW_DIRECTION_BEGIN if donde == Control.PRESET_BOTTOM_WIDE else Control.GROW_DIRECTION_END
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	f.add_theme_constant_override(&"separation", 8)
	raiz.add_child(f)
	return f


## Icono y cifra; se esconden juntos.
func _dato(f: Node, icono: String, color: Color) -> Label:
	var caja := HBoxContainer.new()
	caja.add_theme_constant_override(&"separation", 14)
	f.add_child(caja)
	caja.add_child(MesaMezcla._icono(load(icono), 36))
	var l := IslaPanel._rotulo("")
	l.add_theme_color_override(&"font_color", color)
	caja.add_child(l)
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
	_camara().follow_node(get_tree().get_first_node_in_group("protagonist"))


func _agrandar(panel: StringName) -> void:
	WindowController.exit_compact_mode()
	if panel != &"":
		UIManager.open(panel)


# ── la ficha: lo que se puede hacer sin salir ───────────────────────────

func _al_objetivo() -> void:
	if _hay.get("plan", {}).get("paso") == &"fabricar":
		Guia.fabricar(_hay.plan)
	else:
		_avisar(_hay.titulo, _hay.detalle, _hay.get("panel", &""))


## Algo ha pedido un panel, y aquí no cabe.
func _sin_sitio(panel: StringName) -> void:
	if panel == &"workstation":
		_pintado = []
		_pintar_estacion.call_deferred()   # que antes llegue aquí cuál es
	else:
		_avisar("Esto pide más sitio", "Se ve mejor con el juego en grande.", panel)


func _abrir_ficha(titulo: String) -> VBoxContainer:
	for c in ficha.get_children():
		ficha.remove_child(c)
		c.queue_free()
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 8)
	ficha.add_child(v)
	var cab := HBoxContainer.new()
	cab.add_theme_constant_override(&"separation", 16)
	v.add_child(cab)
	var t := IslaPanel._rotulo(titulo)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cab.add_child(t)
	cab.add_child(IslaPanel._boton("×", ficha.hide))
	ficha.show()
	return v


func _colocar_ficha() -> void:
	ficha.reset_size()
	ficha.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 72)


func _avisar(titulo: String, texto: String, panel: StringName) -> void:
	_estacion = null
	var v := _abrir_ficha(titulo)
	v.custom_minimum_size.x = 420
	v.add_child(MesaMezcla._texto(texto, UIPalette.TEXT))
	if panel != &"":
		var b := IslaPanel._boton("Agrandar y abrirlo", _agrandar.bind(panel))
		b.size_flags_horizontal = Control.SIZE_SHRINK_END
		v.add_child(b)


## Lo que se puede fabricar ahora en esa estación, a un clic. Primero, lo que esperan los clientes.
func _pintar_estacion() -> void:
	if not is_instance_valid(_estacion):
		ficha.hide()
		return
	var piden: Array = OrderManager.get_active_orders().filter(func(a): return a.data != null).map(func(a): return a.data.requested_item)
	var hay: Array = _estacion.get_filtered_recipes().filter(func(r): return InventoryManager.has_items(r.get_ingredient_pairs()))
	var primero: Array = hay.filter(func(r): return r.output_item in piden)
	hay = (primero + hay.filter(func(r): return r.output_item not in piden)).slice(0, RECETAS)
	var ahora: Array = [_estacion, _estacion._current_recipe if _estacion._is_crafting else null, _estacion.get_queue_size(), hay, primero.size()]
	if ahora == _pintado:
		return
	_pintado = ahora
	var v := _abrir_ficha(_estacion._station_display_name())
	v.custom_minimum_size.x = 420
	var dice := "Libre" if ahora[1] == null else "Haciendo: %s" % ahora[1].display_name
	if ahora[2] > 0:
		dice += ", y %d en cola" % ahora[2]
	var l := MesaMezcla._texto(dice, UIPalette.TEXT_DIM)
	v.add_child(l)
	if hay.is_empty():
		v.add_child(MesaMezcla._texto("Ahora faltan ingredientes para todo lo que sabes hacer aquí.", UIPalette.TEXT_OFF))
		return
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 8)
	v.add_child(f)
	for r in hay:
		var b := _boton("", "", func():
			_estacion.start_craft(r)
			_pintar_estacion.call_deferred())
		b.icon = r.output_item.icon
		b.expand_icon = true
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.custom_minimum_size = Vector2(68, 68)
		if r.output_item in piden:
			b.add_theme_stylebox_override(&"normal", UIPalette.marco("chip_hover"))
		var gasta: String = ", ".join(r.get_ingredient_pairs().map(func(p): return "%d %s" % [p.qty, p.item.display_name]))
		b.tooltip_text = "%s%s\nGasta %s" % [r.display_name, " (lo están esperando)" if r.output_item in piden else "", gasta]
		b.mouse_entered.connect(func(): l.text = r.display_name)
		b.mouse_exited.connect(func(): l.text = dice)
		f.add_child(b)


# ── entrar, salir y lo que pasa mientras ────────────────────────────────

func _on_mode_changed(compacto: bool) -> void:
	visible = compacto
	ficha.hide()
	if compacto:
		_acum = 1.0
		_al_entrar = _como_va()
		_seguir()
	else:
		cajon.abrir(&"")
		if _camara() != null:
			_camara().stop_follow()
		_contar_lo_ocurrido()
	_ambientar()


func _como_va() -> Dictionary:
	return {"cuando": Time.get_ticks_msec() / 1000.0, "ventas": StatsManager.get_stat("orders_completed"),
		"monedas": StatsManager.get_stat("coins_earned_total"), "hechas": StatsManager.get_stat("items_crafted_total"), "rondas": cajon.rondas}


## Al volver al juego entero, qué ha pasado. Si ha sido un momento, nada.
func _contar_lo_ocurrido() -> void:
	var lineas: Array = resumen(_al_entrar, _como_va(), NotificationManager.get_log())
	if not lineas.is_empty():
		Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), "Mientras estabas a lo tuyo", lineas)


static func resumen(antes: Dictionary, ahora: Dictionary, diario: Array) -> Array:
	var lineas: Array = []
	if ahora.cuando - antes.cuando < SIN_RESUMEN:
		return lineas
	var n: int = ahora.ventas - antes.ventas
	if n > 0:
		lineas.append("La tienda atendió %d pedido%s y entraron %s monedas." % [n, "" if n == 1 else "s", NumFormat.short(ahora.monedas - antes.monedas)])
	n = ahora.hechas - antes.hechas
	if n > 0:
		lineas.append("Del taller salieron %d cosas nuevas." % n if n > 1 else "Del taller salió una cosa nueva.")
	n = ahora.rondas - antes.rondas
	if n > 0:
		lineas.append("Terminaste %d ronda%s de concentración." % [n, "" if n == 1 else "s"])
	for e in diario.filter(func(x): return x.ts >= antes.cuando and x.kind == NotificationManager.Kind.REWARD).slice(0, 3):
		lineas.append(e.text)
	return lineas


## La maga y la luz acompañan a quien se concentra, solo aquí.
func _ambientar() -> void:
	var fase: StringName = cajon.fase if visible and cajon.corriendo else &""
	var maga := get_tree().get_first_node_in_group("protagonist") as ProtagonistAI
	if maga != null:
		maga.acompanar({&"trabajo": &"leer", &"descanso": &"te"}.get(fase, &""))
	WorldModulate.velo = LUZ.get(fase, Color.WHITE)


func _process(delta: float) -> void:
	if not visible:
		return
	var ancho: float = get_viewport().get_visible_rect().size.x
	var dentro: bool = Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).has_point(get_viewport().get_mouse_position())
	_botones.modulate.a = move_toward(_botones.modulate.a, 1.0 if dentro and _raton_dentro else 0.0, delta * 5.0)
	_botones.visible = _botones.modulate.a > 0.0
	_camara().tapado = cajon.size.x / _camara().NITIDO if cajon.visible and ancho < ESTRECHA else 0.0
	_acum += delta
	if _acum < 0.5:
		return
	_acum = 0.0
	_monedas.text = NumFormat.short(InventoryManager.arcane_coins)
	_bolsa.text = "%s/%s" % [NumFormat.short(InventoryManager.get_total_count()), NumFormat.short(InventoryManager.max_capacity)]
	_fama.text = NumFormat.short(InventoryManager.reputation)
	_hora.text = "D%d · %s" % [CalendarManager.current_day, CalendarManager.get_clock_string()]
	# En minutos: una cuenta de segundos en la esquina del ojo distrae.
	_cuenta.text = "%d min" % ceili(cajon.queda / 60.0)
	_cuenta.get_parent().visible = cajon.fase != &""
	_bolsa.get_parent().visible = ancho >= ESTRECHA
	_fama.get_parent().visible = ancho >= ESTRECHA
	_tamano.tooltip_text = "Tamaño: %s" % WindowController.TAMANOS[Preferencias.compania].to_lower()
	_hay = Guia.objetivo()
	_ahora.visible = ancho >= ESTRECHA
	_ahora.text = _hay.titulo
	_ahora.icon = _hay.icono
	_ahora.add_theme_constant_override(&"icon_max_width", 36)
	_ahora.tooltip_text = _hay.detalle
	if ficha.visible and _estacion != null:
		_pintar_estacion()


func _unhandled_input(e: InputEvent) -> void:
	if visible and e.is_action_pressed("ui_pause"):
		get_viewport().set_input_as_handled()
		ficha.hide()
		cajon.abrir(&"")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_MOUSE_ENTER:
		_raton_dentro = true
	elif what == NOTIFICATION_WM_MOUSE_EXIT:
		_raton_dentro = false
