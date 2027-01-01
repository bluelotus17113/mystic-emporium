extends PanelContainer

const PANEL_NAME: StringName = &"orders"

const PERSONALITY_EMOJI: Dictionary = {
	"normal": "🙂",
	"impatient": "⏰",
	"generous": "💰",
	"picky": "🧐",
}

@onready var close_button: Button = $Margin/VBox/Header/CloseButton
@onready var stats_bar: HBoxContainer = $Margin/VBox/StatsBox/StatsBar
@onready var active_box: VBoxContainer = $Margin/VBox/ActiveBox/ActiveBoxVBox
@onready var current_box: VBoxContainer = $Margin/VBox/ActiveBox/ActiveBoxVBox/CurrentBox
@onready var current_label: Label = $Margin/VBox/ActiveBox/ActiveBoxVBox/CurrentBox/CurrentLabel
@onready var current_progress: Label = $Margin/VBox/ActiveBox/ActiveBoxVBox/CurrentBox/ProgressLabel
@onready var deliver_button: Button = $Margin/VBox/ActiveBox/ActiveBoxVBox/CurrentBox/DeliverButton
@onready var history_list: VBoxContainer = $Margin/VBox/HistoryBox/Scroll/History
@onready var diario_list: VBoxContainer = $Margin/VBox/DiarioBox/DiarioScroll/DiarioList

const KIND_ICON: Dictionary = {
	0: "•",   # INFO
	1: "✓",   # SUCCESS
	2: "⚠",   # WARNING
	3: "✖",   # ALERT
	4: "⚜",   # REWARD
}
const KIND_COLOR: Dictionary = {
	0: Color(0.78, 0.82, 0.92, 1),
	1: Color(0.55, 0.95, 0.55, 1),
	2: Color(1.0, 0.78, 0.30, 1),
	3: Color(1.0, 0.45, 0.45, 1),
	4: Color(1.0, 0.85, 0.30, 1),
}

func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	close_button.pressed.connect(UIManager.close_active)
	OrderManager.order_generated.connect(_on_order_generated)
	OrderManager.order_completed.connect(_on_order_completed)
	OrderManager.order_expired.connect(_on_order_expired)
	OrderManager.queue_changed.connect(_on_queue_changed)
	NotificationManager.log_appended.connect(_on_log_appended)
	InventoryManager.item_changed.connect(_on_item_changed)
	# Al abrirlo hay que rehacerlo: mientras estuvo cerrado las señales se
	# ignoraban (`_marcar` sale si no es visible) y el panel mostraba lo de la
	# última vez. Venía de antes; ahora sale gratis marcándolo todo sucio.
	visibility_changed.connect(func():
		if visible:
			_marcar(_TODO))
	set_process(false)
	_rebuild()


## Secciones pendientes de rehacer, como banderas. Existe porque cada señal
## disparaba un _rebuild() COMPLETO: al irse tres clientes llegan seis señales
## (3 order_expired + 3 queue_changed) y el panel se rehacía seis veces en el
## mismo frame. Medido con --testnotif: 381 ms de congelón con el panel abierto,
## 202 HBoxContainer creados. Coalescidas, se rehace una vez y solo lo que toca.
const _STATS: int = 1
const _ACTIVOS: int = 2
const _HISTORIAL: int = 4
const _DIARIO: int = 8
const _CUENTAS: int = 16   ## solo los «3/5» y los botones: es lo que más cambia
const _TODO: int = 15

var _pendiente: int = 0


func _marcar(que: int) -> void:
	if not visible:
		return
	_pendiente |= que
	set_process(true)


## UNA sección por frame. Rehacer las cuatro de golpe son 237 ms medidos; así
## el trabajo se reparte y ningún frame se lleva el total.
func _process(_delta: float) -> void:
	if _pendiente & _ACTIVOS:
		_pendiente &= ~_ACTIVOS
		_rebuild_active()
	elif _pendiente & _HISTORIAL:
		_pendiente &= ~_HISTORIAL
		_rebuild_history()
	elif _pendiente & _DIARIO:
		_pendiente &= ~_DIARIO
		_rebuild_diario()
	elif _pendiente & _STATS:
		_pendiente &= ~_STATS
		_rebuild_stats()
	elif _pendiente & _CUENTAS:
		_pendiente &= ~_CUENTAS
		_refresh_progress()
	if _pendiente == 0:
		set_process(false)


func _on_log_appended(_entry: Dictionary) -> void:
	# Una línea de log NO cambia los pedidos: solo el diario.
	_marcar(_DIARIO)


func _on_order_generated(_o: OrderData) -> void:
	_marcar(_ACTIVOS)                       # no toca historial ni stats


func _on_order_completed(_o: OrderData) -> void:
	_marcar(_ACTIVOS | _HISTORIAL | _STATS)


func _on_order_expired(_o: OrderData) -> void:
	_marcar(_ACTIVOS | _HISTORIAL | _STATS)


func _on_queue_changed() -> void:
	_marcar(_ACTIVOS)                       # la señal más frecuente: la más barata


func _on_item_changed(_item: ItemData, _qty: int) -> void:
	_marcar(_CUENTAS)


func _rebuild() -> void:
	_rebuild_stats()
	_rebuild_active()
	_rebuild_history()
	_rebuild_diario()


var _filas_diario: Dictionary = {}


func _rebuild_diario() -> void:
	var log_entries: Array = NotificationManager.get_log()
	# Sin vaciado previo: las filas se reutilizan y las sobrantes se quitan al
	# final. Vaciar aquí destruiría justo lo que se quiere conservar.
	for child in diario_list.get_children():
		if not (child in _filas_diario.values()):
			child.queue_free()
	if log_entries.is_empty():
		var empty := Label.new()
		empty.text = "(sin actividad reciente)"
		empty.modulate = Color(0.7, 0.7, 0.7, 1)
		diario_list.add_child(empty)
		return
	for i in log_entries.size():
		var entry = log_entries[i]
		var crudo_d = _filas_diario.get(entry)
		var fila: Control = crudo_d if is_instance_valid(crudo_d) else null
		if fila == null:
			fila = _build_diario_row(entry)
			_filas_diario[entry] = fila
			diario_list.add_child(fila)
		diario_list.move_child(fila, mini(i, diario_list.get_child_count() - 1))
	for e in _filas_diario.keys():
		if e in log_entries:
			continue
		var v = _filas_diario[e]              # sin tipar: puede estar liberado
		if is_instance_valid(v):
			diario_list.remove_child(v)
			v.queue_free()
		_filas_diario.erase(e)


func _build_diario_row(e: Dictionary) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override(&"separation", 6)
	var kind: int = int(e.get("kind", 0))
	var icon := Label.new()
	icon.text = KIND_ICON.get(kind, "•")
	icon.add_theme_font_size_override(&"font_size", 17)
	icon.add_theme_color_override(&"font_color", KIND_COLOR.get(kind, Color.WHITE))
	icon.custom_minimum_size = Vector2(18, 0)
	row.add_child(icon)
	var text := Label.new()
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.text = String(e.get("text", ""))
	text.add_theme_font_size_override(&"font_size", 17)
	text.clip_text = true
	text.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	row.add_child(text)
	return row


# ---------- Stats globales (chips) ----------

var _hoy: Label = null


## Las cuentas del día, arriba del panel. Antes esto era un resumen que saltaba
## solo y molestaba: aquí se lee cuando apetece.
func _rebuild_hoy() -> void:
	if _hoy == null:
		_hoy = Label.new()
		_hoy.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_hoy.add_theme_font_size_override(&"font_size", 17)
		_hoy.add_theme_color_override(&"font_color", UIPalette.GOLD)
		var caja: Node = $Margin/VBox/StatsBox
		caja.get_parent().add_child(_hoy)
		caja.get_parent().move_child(_hoy, caja.get_index())
	var ventas: int = StatsManager.de_hoy("orders_completed")
	if ventas == 0:
		_hoy.text = "Hoy: aún sin ventas. El día es joven."
		return
	_hoy.text = "Hoy: %d venta%s y %s monedas ganadas." % [ventas, "" if ventas == 1 else "s",
		NumFormat.short(StatsManager.de_hoy("coins_earned_total"))]
	var m: Dictionary = StatsManager.hoy().mejor
	if not m.is_empty():
		_hoy.text += " La mejor, de %s: %s por %s." % [m.nombre, m.item, NumFormat.short(int(m.monedas))]


func _rebuild_stats() -> void:
	_rebuild_hoy()
	for c in stats_bar.get_children():
		c.queue_free()
	var hist: Array = OrderManager.get_history()
	var delivered_count: int = 0
	var lost_count: int = 0
	var coins_earned: int = 0
	var vip_count: int = 0
	for e in hist:
		if bool(e.get("delivered", false)):
			delivered_count += 1
			coins_earned += int(e.get("coin", 0))
			if int(e.get("tier", 1)) >= 4:
				vip_count += 1
		else:
			lost_count += 1
	var total: int = delivered_count + lost_count
	var rate: int = int(round(100.0 * delivered_count / max(1, total))) if total > 0 else 0
	stats_bar.add_child(_build_stat_chip("✓", "%d" % delivered_count, "Entregados", Color(0.55, 0.95, 0.55)))
	stats_bar.add_child(_build_stat_chip("✗", "%d" % lost_count, "Perdidos", Color(1.0, 0.55, 0.45)))
	stats_bar.add_child(_build_stat_chip("📊", "%d%%" % rate, "Tasa éxito", Color(0.75, 0.85, 1.0)))
	stats_bar.add_child(_build_stat_chip("⚜", "%d" % coins_earned, "Monedas", Color(1.0, 0.92, 0.55)))
	stats_bar.add_child(_build_stat_chip("👑", "%d" % vip_count, "VIPs", Color(1.0, 0.75, 0.95)))


func _build_stat_chip(icon: String, value: String, label: String, color: Color) -> Control:
	var box := VBoxContainer.new()
	box.add_theme_constant_override(&"separation", 0)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	var top := Label.new()
	top.text = "%s %s" % [icon, value]
	top.add_theme_font_size_override(&"font_size", 18)
	top.add_theme_color_override(&"font_color", color)
	top.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(top)
	var sub := Label.new()
	sub.text = label
	sub.add_theme_font_size_override(&"font_size", 17)
	sub.modulate = Color(0.75, 0.75, 0.82, 1)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(sub)
	return box


# ---------- Pedidos activos ----------

## Reconstrucción DIFERENCIAL de la lista de pedidos.
##
## Vaciarla y rehacerla costaba 104,7 ms medidos con 24 pedidos: es la sección
## más cara del panel y la que más veces se rehace (cada `queue_changed`). Ahora
## se reutiliza la fila de cada pedido que sigue en cola.
var _filas_activas: Dictionary = {}


func _rebuild_active() -> void:
	var active_list: Array = OrderManager.get_active_orders()
	# Fuera las filas de pedidos que ya no están.
	for e in _filas_activas.keys():
		if e in active_list:
			continue
		var vieja = _filas_activas[e]         # sin tipar: puede estar liberado
		if is_instance_valid(vieja):
			vieja.get_parent().remove_child(vieja)
			vieja.queue_free()
		_filas_activas.erase(e)
	current_box.visible = active_list.is_empty()
	current_label.text = "Nadie espera ahora mismo."
	current_progress.text = ""
	deliver_button.hide()
	var pos: int = 0
	for a in active_list:
		if a == null or a.data == null or (a.data.requested_item == null and a.data.misterio == &""):
			continue
		var crudo_a = _filas_activas.get(a)
		var fila: Control = crudo_a if is_instance_valid(crudo_a) else null
		if fila == null:
			fila = _build_active_row(a)
			_filas_activas[a] = fila
			_lista_activos().add_child(fila)
		_lista_activos().move_child(fila, mini(pos, _lista_activos().get_child_count() - 1))
		pos += 1
	_lista_activos()
	_scroll_activos.visible = pos > 0
	_scroll_activos.custom_minimum_size.y = mini(pos, 3) * 124
	_refresh_progress()


var _scroll_activos: ScrollContainer = null


func _lista_activos() -> VBoxContainer:
	if _scroll_activos == null:
		_scroll_activos = ScrollContainer.new()
		_scroll_activos.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		active_box.add_child(_scroll_activos)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override(&"separation", 8)
		_scroll_activos.add_child(v)
	return _scroll_activos.get_child(0)


## Un pedido que se explica solo: quién, qué, con qué se hace, qué falta y el botón
## que lo resuelve. Lo que cambia lo pone `_poner_al_dia`.
func _build_active_row(active_order) -> Control:
	var o: OrderData = active_order.data
	if o.misterio != &"":
		return _fila_misterio(active_order)
	var row := HBoxContainer.new()
	row.custom_minimum_size.y = 104
	row.add_theme_constant_override(&"separation", 12)
	row.add_child(MesaMezcla._icono(o.requested_item.icon, 64))
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override(&"separation", 3)
	row.add_child(v)
	var encargo: bool = OrderManager.es_encargo(o)
	var t := MesaMezcla._texto("%s: %d × %s" % ["Encargo de " + AlbumManager.nombre(active_order.skin) if encargo
		else AlbumManager.nombre(active_order.skin), o.requested_quantity, o.requested_item.display_name],
		UIPalette.GOLD if encargo else UIPalette.TEXT)
	t.add_theme_font_size_override(&"font_size", 20)
	v.add_child(t)
	var piezas := HBoxContainer.new()
	piezas.add_theme_constant_override(&"separation", 10)
	v.add_child(piezas)
	var receta: RecipeData = Guia.receta_de(o.requested_item)
	var cuentas: Array = []
	for x in (receta.get_ingredient_pairs() if receta != null else []):
		var i := MesaMezcla._icono(x.item.icon, 30)
		i.mouse_filter = Control.MOUSE_FILTER_PASS
		piezas.add_child(i)
		var l := MesaMezcla._texto_corto("")
		piezas.add_child(l)
		cuentas.append([l, x, i])
	var falta := MesaMezcla._texto("", UIPalette.TEXT_DIM)
	v.add_child(falta)
	var der := VBoxContainer.new()
	der.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(der)
	var paga := HBoxContainer.new()
	paga.alignment = BoxContainer.ALIGNMENT_CENTER
	paga.add_child(MesaMezcla._icono(load("res://art/sprites/ui/res_coin.png"), 24))
	paga.add_child(MesaMezcla._texto_corto(NumFormat.short(o.coin_reward)))
	der.add_child(paga)
	var b := Button.new()
	b.custom_minimum_size = Vector2(150, 48)
	b.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(b)
	b.pressed.connect(_resolver.bind(active_order))
	der.add_child(b)
	row.set_meta(&"partes", {"cuentas": cuentas, "falta": falta, "boton": b, "receta": receta})
	return row


## Quien no sabe qué pedir: su problema y un botón para elegirle algo.
func _fila_misterio(a) -> Control:
	var row := HBoxContainer.new()
	row.custom_minimum_size.y = 104
	row.add_theme_constant_override(&"separation", 12)
	row.add_child(MesaMezcla._icono(PedidoGlobo.DUDA, 64))
	var t := MesaMezcla._texto("%s no sabe qué pedir. Escúchale y elige tú." % AlbumManager.nombre(a.skin), UIPalette.TEXT)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(t)
	var b := Button.new()
	b.text = "Escuchar"
	b.custom_minimum_size = Vector2(150, 48)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(b)
	b.pressed.connect(func():
		OrderManager.misterio_abierto = a
		UIManager.open(&"misterio"))
	row.add_child(b)
	return row


func _poner_al_dia(a, row: Control) -> void:
	if not row.has_meta(&"partes") or a.data.requested_item == null:
		return
	var d: Dictionary = row.get_meta(&"partes")
	var plan: Dictionary = Guia.plan(a.data.requested_item, a.data.requested_quantity)
	var veces: int = maxi(1, ceili(float(plan.falta) / d.receta.output_quantity)) if d.receta != null else 1
	for c in d.cuentas:
		var hay: int = InventoryManager.get_item_count(c[1].item)
		var pide: int = c[1].qty * veces
		c[0].text = "%d/%d" % [hay, pide]
		c[0].add_theme_color_override(&"font_color", UIPalette.OK if hay >= pide else UIPalette.WARN)
		c[2].tooltip_text = "%s: %s" % [c[1].item.display_name, Guia.frase(Guia.plan(c[1].item, pide))]
	d.falta.text = Guia.frase(plan)
	d.falta.add_theme_color_override(&"font_color", UIPalette.OK if plan.paso in [&"listo", &"fabricar", &"esperar"] else UIPalette.WARN)
	d.boton.text = {&"listo": "Entregar", &"fabricar": "Fabricar", &"esperar": "Ver", &"recoger": "Ir al patio",
		&"construir": "Construir", &"aprender": "Ver cómo"}[plan.paso]


func _resolver(a) -> void:
	var plan: Dictionary = Guia.plan(a.data.requested_item, a.data.requested_quantity)
	match plan.paso:
		&"listo":
			OrderManager.entregar(a)
		&"fabricar":
			Guia.fabricar(plan)
			_refresh_progress()
		_:
			Guia.ir(plan)


# ---------- Historial ----------

## Igual que la lista de pedidos: el historial es una cola que gana una entrada
## por delante y pierde otra por detrás, así que rehacer las 12 filas cada vez
## costaba 89,9 ms para reutilizar 11 de ellas.
var _filas_hist: Dictionary = {}


func _rebuild_history() -> void:
	var hist: Array = OrderManager.get_history()
	for e in _filas_hist.keys():
		if e in hist:
			continue
		var v = _filas_hist[e]                # sin tipar: puede estar liberado
		if is_instance_valid(v):
			history_list.remove_child(v)
			v.queue_free()
		_filas_hist.erase(e)
	for child in history_list.get_children():
		if not (child in _filas_hist.values()):
			child.queue_free()
	if hist.is_empty():
		var empty := Label.new()
		empty.text = "(sin historial)"
		empty.modulate = Color(0.7, 0.7, 0.7, 1)
		history_list.add_child(empty)
		return
	for i in hist.size():
		var entry = hist[i]
		var crudo_h = _filas_hist.get(entry)
		var fila: Control = crudo_h if is_instance_valid(crudo_h) else null
		if fila == null:
			fila = _build_history_row(entry)
			_filas_hist[entry] = fila
			history_list.add_child(fila)
		history_list.move_child(fila, mini(i, history_list.get_child_count() - 1))


func _build_history_row(e: Dictionary) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override(&"separation", 6)
	var delivered: bool = bool(e.get("delivered", false))
	var status := Label.new()
	status.text = "✓" if delivered else "✗"
	status.add_theme_font_size_override(&"font_size", 17)
	status.modulate = Color(0.55, 0.95, 0.55, 1) if delivered else Color(1.0, 0.55, 0.45, 1)
	status.custom_minimum_size = Vector2(18, 0)
	row.add_child(status)
	var pers_id: String = e.get("personality", "normal")
	var pers_label := Label.new()
	pers_label.text = PERSONALITY_EMOJI.get(pers_id, "🙂")
	pers_label.add_theme_font_size_override(&"font_size", 17)
	pers_label.custom_minimum_size = Vector2(20, 0)
	row.add_child(pers_label)
	var tier: int = int(e.get("tier", 1))
	if tier >= 2:
		var crown := Label.new()
		crown.text = "👑" if tier >= 4 else "★"
		crown.add_theme_font_size_override(&"font_size", 17)
		row.add_child(crown)
	var main := Label.new()
	main.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	main.text = "%s × %d" % [e.get("item_name", "?"), int(e.get("qty", 1))]
	main.add_theme_font_size_override(&"font_size", 17)
	main.clip_text = true
	main.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	if not delivered:
		main.modulate = Color(0.78, 0.78, 0.78, 0.85)
	row.add_child(main)
	var reward := Label.new()
	if delivered:
		reward.text = "+%d⚜ +%d★" % [int(e.get("coin", 0)), int(e.get("rep", 0))]
		reward.modulate = Color(1.0, 0.92, 0.55, 1)
	else:
		reward.text = "perdido"
		reward.modulate = Color(0.9, 0.45, 0.45, 1)
	reward.add_theme_font_size_override(&"font_size", 17)
	row.add_child(reward)
	return row


func _refresh_progress() -> void:
	for a in _filas_activas:
		if is_instance_valid(_filas_activas[a]):
			_poner_al_dia(a, _filas_activas[a])
