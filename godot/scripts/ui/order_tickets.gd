extends HBoxContainer
## Fila de pedidos de la barra superior: un ticket por cliente en cola, con el
## sprite de lo que pide. Clic en el ticket = entregar ESE pedido.
##
## Sustituye a dos cosas a la vez: el texto de pedido del HUD, que solo enseñaba
## uno de los que había en cola, y el panel flotante de Clientes, que tapaba
## media tienda. Y arregla que el antiguo botón "✓ Entregar" no dejara elegir:
## llamaba a `find_deliverable_order_index()`, que entrega el de más tier.

const MAX_VISIBLE: int = 5
const LADO: Vector2 = Vector2(78, 48)
const ICONO: int = 32

## Cada cuánto se repinta la barrita de paciencia. No hace falta a 60 Hz.
const REFRESCO: float = 0.2

var _tickets: Dictionary = {}  # ActiveOrder -> Button
var _mas: Button = null
var _sucio: bool = true
var _acum: float = 0.0
var _estado_viejo: bool = false


func _ready() -> void:
	add_theme_constant_override(&"separation", 4)
	alignment = BoxContainer.ALIGNMENT_END
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	OrderManager.queue_changed.connect(_ensuciar)
	OrderManager.order_generated.connect(func(_o): _ensuciar())
	OrderManager.order_completed.connect(func(_o): _ensuciar())
	OrderManager.order_expired.connect(func(_o): _ensuciar())
	# OJO: esto va a `_refrescar_estado`, que solo repinta los tickets que ya
	# existen. NO llamar aquí a `_rebuild`. El panel de Clientes al que sustituye
	# esta fila sí reconstruía entero en cada `item_changed`, ~650 nodos creados
	# y destruidos por recurso recolectado, y era la causa real de los tirones
	# que durante un tiempo se le achacaron a las partículas (ver foot_dust.gd).
	InventoryManager.item_changed.connect(func(_i, _q): _estado_viejo = true)


func _ensuciar() -> void:
	_sucio = true


func _process(delta: float) -> void:
	if _sucio:
		_sucio = false
		_rebuild()
	_acum += delta
	if _acum >= REFRESCO:
		_acum = 0.0
		_refrescar_paciencia()
		if _estado_viejo:
			_estado_viejo = false
			_refrescar_estado()


## Los pedidos ordenados como en la cola: primero los VIP, luego por llegada.
func _pedidos() -> Array:
	var activos: Array = OrderManager.get_active_orders().filter(
		func(e): return e != null and e.data != null and (e.data.requested_item != null or e.data.misterio != &""))
	activos.sort_custom(func(a, b): return int(a.data.tier) > int(b.data.tier))
	return activos


func _rebuild() -> void:
	var activos: Array = _pedidos()
	var visibles: Array = activos.slice(0, MAX_VISIBLE)

	# Fuera los tickets de pedidos que ya no están (entregados o caducados).
	for entry in _tickets.keys():
		if entry in visibles:
			continue
		var viejo = _tickets[entry]   # sin tipar: puede estar liberado
		if is_instance_valid(viejo):
			remove_child(viejo)
			viejo.queue_free()
		_tickets.erase(entry)

	for i in visibles.size():
		var entry = visibles[i]
		var crudo = _tickets.get(entry)
		var t: Button = crudo if is_instance_valid(crudo) else null
		if t == null:
			t = _ticket(entry)
			_tickets[entry] = t
			add_child(t)
		move_child(t, i)

	# Chip "+N" al final cuando la cola no cabe. Abre la lista completa.
	var resto: int = activos.size() - visibles.size()
	if resto > 0:
		if _mas == null:
			_mas = Button.new()
			_mas.custom_minimum_size = Vector2(38, LADO.y)
			_mas.focus_mode = Control.FOCUS_NONE
			UIPalette.fuente(_mas)
			_mas.pressed.connect(func(): UIManager.toggle(&"orders"))
			add_child(_mas)
		_mas.text = "+%d" % resto
		_mas.tooltip_text = "%d pedidos más — abrir la lista" % resto
		move_child(_mas, get_child_count() - 1)
		_mas.show()
	elif _mas != null:
		_mas.hide()
	_refrescar_estado()


func _ticket(entry) -> Button:
	var b := Button.new()
	b.custom_minimum_size = LADO
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_entregar.bind(entry))
	b.add_to_group("foco_pedido")

	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override(&"separation", 1)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	b.add_child(v)

	var fila := HBoxContainer.new()
	fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fila.add_theme_constant_override(&"separation", 1)
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(fila)

	var ico := TextureRect.new()
	ico.custom_minimum_size = Vector2(ICONO, ICONO)
	ico.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ico.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ico.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ico.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ico.texture = PedidoGlobo.DUDA if entry.data.misterio != &"" else entry.data.requested_item.icon
	fila.add_child(ico)

	var cant := Label.new()
	cant.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cant.text = "×%d" % entry.data.requested_quantity if entry.data.misterio == &"" else ""
	UIPalette.fuente(cant)
	cant.add_theme_color_override(&"font_color", UIPalette.TEXT)
	# Este contorno sí hace falta y es fino: la cifra cae encima del sprite del
	# item, no sobre el fondo del ticket.
	cant.add_theme_color_override(&"font_outline_color", UIPalette.INK)
	cant.add_theme_constant_override(&"outline_size", 4)
	cant.size_flags_vertical = Control.SIZE_SHRINK_END
	fila.add_child(cant)

	var paciencia := ProgressBar.new()
	paciencia.mouse_filter = Control.MOUSE_FILTER_IGNORE
	paciencia.custom_minimum_size = Vector2(0, 6)
	paciencia.max_value = 1.0
	paciencia.step = 0.01
	paciencia.value = 1.0
	paciencia.show_percentage = false
	var vacia := StyleBoxFlat.new()
	vacia.bg_color = UIPalette.fondo(UIPalette.INK, 0.7)
	UIPalette.pixelar(vacia)
	paciencia.add_theme_stylebox_override(&"background", vacia)
	v.add_child(paciencia)

	b.set_meta(&"paciencia", paciencia)
	b.set_meta(&"entry", entry)
	b.set_meta(&"tier", int(entry.data.tier))   # lo audita test_notif: VIPs primero
	_pintar(b, _color_tier(int(entry.data.tier)))
	return b


## Verde si puedes entregarlo YA. Si falta algo, el tooltip dice qué y quién lo
## consigue, y el clic lo pone a fabricar o abre la lista de pedidos.
func _refrescar_estado() -> void:
	for entry in _tickets:
		var b = _tickets[entry]
		if not is_instance_valid(b) or entry.data == null:
			continue
		if entry.data.misterio != &"":
			_pintar(b, UIPalette.ARCANE)
			b.tooltip_text = "%s no sabe qué pedir.\n\nClic: escucharle" % AlbumManager.nombre(entry.skin)
			continue
		if entry.data.requested_item == null:
			continue
		var tengo: int = InventoryManager.get_item_count(entry.data.requested_item)
		var falta: int = entry.data.requested_quantity
		var puedo: bool = tengo >= falta and not entry.completed
		var plan: Dictionary = Guia.plan(entry.data.requested_item, falta)
		b.modulate = Color.WHITE if puedo or plan.paso == &"fabricar" else Color(1, 1, 1, 0.6)
		_pintar(b, UIPalette.OK if puedo else UIPalette.GOLD if plan.paso == &"fabricar" else _color_tier(int(entry.data.tier)))
		b.tooltip_text = "%s\n%d × %s  (tienes %d)\n+%d ⚜%s" % [
			String(entry.data.display_name),
			falta, entry.data.requested_item.display_name, tengo,
			entry.data.coin_reward,
			"\n\nClic: entregar" if puedo else "\n\n" + Guia.frase(plan) + ("\nClic: fabricar" if plan.paso == &"fabricar" else ""),
		]


func _refrescar_paciencia() -> void:
	for entry in _tickets:
		var b = _tickets[entry]
		if not is_instance_valid(b):
			continue
		var barra: ProgressBar = b.get_meta(&"paciencia")
		var c = entry.customer
		if not is_instance_valid(c) or not c.has_method("get_patience_fraction"):
			barra.visible = false
			continue
		barra.visible = true
		var f: float = c.get_patience_fraction()
		barra.value = f
		# `tinta_barra` y no `modulate`: modulate teñía también el fondo vacío de
		# la barra, y multiplicaba sobre el relleno dorado del tema.
		UIPalette.tinta_barra(barra, UIPalette.BAD if f < 0.25 else UIPalette.WARN)


func _entregar(entry) -> void:
	# Entre pintar el ticket y pulsarlo, la cola puede haber cambiado (otro pedido
	# caducó, un worker entregó por su cuenta).
	if entry.data.misterio != &"":
		OrderManager.misterio_abierto = entry
		UIManager.open(&"misterio")
		return
	if not OrderManager.get_active_orders().has(entry) or OrderManager.entregar(entry):
		return
	if Guia.fabricar(Guia.plan(entry.data.requested_item, entry.data.requested_quantity)) == 0:
		UIManager.open(&"orders")
	_refrescar_estado()


func _pintar(b: Button, borde: Color) -> void:
	var mk := func(fondo: Color) -> StyleBoxFlat:
		var sb := StyleBoxFlat.new()
		sb.bg_color = fondo
		sb.border_color = borde
		sb.set_border_width_all(3)
		UIPalette.pixelar(sb)
		sb.set_content_margin_all(3)
		return sb
	b.add_theme_stylebox_override(&"normal", mk.call(UIPalette.fondo(UIPalette.SURFACE, 0.9)))
	b.add_theme_stylebox_override(&"hover", mk.call(UIPalette.fondo(UIPalette.SURFACE_HI, 0.97)))
	b.add_theme_stylebox_override(&"pressed", mk.call(UIPalette.fondo(UIPalette.SURFACE_LO, 1.0)))
	b.add_theme_stylebox_override(&"disabled", mk.call(UIPalette.fondo(UIPalette.SURFACE_LO, 0.8)))
	b.add_theme_stylebox_override(&"focus", mk.call(UIPalette.fondo(UIPalette.SURFACE_HI, 0.97)))


## Color del borde por rareza del cliente. Verde no aparece aquí: lo reserva
## `_refrescar_estado` para «esto lo puedes entregar ya».
func _color_tier(tier: int) -> Color:
	match tier:
		2: return Color("8fb7e8")
		3: return UIPalette.ARCANE
		4: return UIPalette.GOLD
		_: return UIPalette.borde(0.75)
