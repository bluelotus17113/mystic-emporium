extends CanvasLayer
## HUD permanente. Monedas, inventario, reputación, reloj, pedidos en cola y los
## botones a los paneles.
##
## Pixel art: marcos, glifos y cifras de tools/ui/generar.py sobre el violeta de
## siempre con acento dorado (ver scripts/ui/ui_palette.gd). Lo que había antes era madera y cuero
## con botones verde lima, que sobre la hierba del Patio Natural desaparecían, y
## texto con contorno negro de 4 px que a 1280 px de ventana tapaba las cifras.

## Monedas, inventario y reputación viven en la banda de arriba, no en su propio
## panel de madera abajo a la izquierda.
@onready var coins_label: Label = $Root/TopBar/Recursos/Fila/CoinsRow/CoinsLabel
@onready var inventory_label: Label = $Root/TopBar/Recursos/Fila/InvRow/InventoryLabel
@onready var rep_label: Label = $Root/TopBar/Recursos/Fila/RepRow/RepLabel
## Arriba hay UN solo riel: a la izquierda automatización, zona, recursos e
## investigación; al centro reloj y misión; a la derecha la fila de pedidos. Los
## pedidos se entregan tocando el ticket que quieras, así que no hay ni texto de
## "el pedido de turno" ni botón Entregar.
@onready var auto_button: Button = $Root/TopBar/AutoButton
@onready var prev_zone_button: Button = $Root/TopBar/ZoneSwitcher/Seg/PrevZoneButton
@onready var next_zone_button: Button = $Root/TopBar/ZoneSwitcher/Seg/NextZoneButton
@onready var follow_button: Button = $Root/TopBar/ZoneSwitcher/Seg/FollowButton
@onready var research_tickets: HBoxContainer = $Root/TopBar/OrderTickets

@onready var clock_box: PanelContainer = $Root/ClockBox
@onready var clock_label: Label = $Root/ClockBox/Fila/Reloj/ClockLabel
@onready var phase_icon: TextureRect = $Root/ClockBox/Fila/PhaseIcon
@onready var season_icon: TextureRect = $Root/ClockBox/Fila/Reloj/SeasonRow/SeasonIcon
@onready var season_label: Label = $Root/ClockBox/Fila/Reloj/SeasonRow/SeasonLabel
@onready var daily_quest_label: Label = $Root/ClockBox/Fila/Quest/DailyQuestLabel
@onready var daily_quest_progress: ProgressBar = $Root/ClockBox/Fila/Quest/DailyQuestProgress

## La barra son cinco botones, no catorce: los paneles se agrupan en Comercio
## (construir/ayudantes/mejoras) y Archivo (recetario/progreso/álbum/armario), y
## se salta entre ellos con la tira de pestañas de PanelTabs. Demoler vive en la
## BuildToolbar, y Ajustes y Compañero en el menú de pausa.
@onready var inventory_button: Button = $Root/ActionBar/InventoryButton
@onready var commerce_button: Button = $Root/ActionBar/CommerceButton
@onready var orders_button: Button = $Root/ActionBar/OrdersButton
@onready var archive_button: Button = $Root/ActionBar/ArchiveButton
@onready var siege_button: Button = $Root/ActionBar/SiegeButton

## La investigación ya no es un pergamino que se desenrolla abajo a la derecha:
## es un chip en la banda con una línea de avance fina pegada a su borde de
## abajo. Así no gasta ancho y el nombre completo está en el tooltip.
@onready var research_chip: Button = $Root/TopBar/ResearchChip
@onready var research_line: ProgressBar = $Root/TopBar/ResearchChip/Line

const SEASON_NAMES: Array[String] = ["Primavera", "Verano", "Otoño", "Invierno"]
## Mismo orden que CalendarManager.Phase {DAWN, DAY, DUSK, NIGHT} y Season.
## Son iconos dibujados, no emoji: los emoji los pintaba la fuente del sistema
## operativo, a otra escala y otro estilo que el resto de la interfaz.
const PHASE_ICON: Array = [
	preload("res://art/sprites/ui/glyph/phase_dawn.png"),
	preload("res://art/sprites/ui/glyph/phase_day.png"),
	preload("res://art/sprites/ui/glyph/phase_dusk.png"),
	preload("res://art/sprites/ui/glyph/phase_night.png"),
]
const SEASON_ICON: Array = [
	preload("res://art/sprites/ui/glyph/season_spring.png"),
	preload("res://art/sprites/ui/glyph/season_summer.png"),
	preload("res://art/sprites/ui/glyph/season_autumn.png"),
	preload("res://art/sprites/ui/glyph/season_winter.png"),
]


func _ready() -> void:
	InventoryManager.coins_changed.connect(_on_coins_changed)
	OrderManager.venta_cobrada.connect(_monedas_al_contador)
	RecepcionManager.vendido.connect(_monedas_al_contador)
	InventoryManager.item_changed.connect(_on_item_changed)
	InventoryManager.hueco_cambiado.connect(_on_item_changed.bind(null, 0))
	InventoryManager.reputation_changed.connect(_on_reputation_changed)
	inventory_button.pressed.connect(_on_inventory_pressed)
	commerce_button.pressed.connect(_on_grupo_pressed.bind(&"comercio"))
	orders_button.pressed.connect(func(): UIManager.toggle(&"orders"))
	archive_button.pressed.connect(_on_grupo_pressed.bind(&"archivo"))
	siege_button.pressed.connect(func(): SiegeManager.request_start())
	SiegeManager.siege_started.connect(_refresh_siege_button)
	SiegeManager.siege_ended.connect(func(_won: bool): _refresh_siege_button())
	_refresh_siege_button()

	ResearchManager.research_started.connect(_on_research_started)
	ResearchManager.research_progress.connect(_on_research_progress)
	ResearchManager.research_completed.connect(_on_research_completed)
	# Antes el pergamino solo desplegaba un rótulo con el avance. Ahora abre el
	# panel de Investigación de verdad, que hasta hoy solo se alcanzaba pulsando
	# la estación en el mundo.
	research_chip.pressed.connect(func(): UIManager.toggle(&"research"))
	SaveManager.game_saved.connect(_on_game_saved)
	IdleAutomationManager.automation_toggled.connect(_on_auto_toggled)
	_wire_zone_switcher()
	_setup_action_button_hover()
	_build_auto_chips()
	$Root.add_child(Objetivo.new())
	$Root.move_child($Root/Objetivo, 0)
	commerce_button.add_to_group("foco_comercio")
	TutorialManager.abierto.connect(_ver_botones)
	_ver_botones(&"")
	_refresh_all()


## Los botones aparecen cuando empiezan a servir (lo lleva TutorialManager). El que
## acaba de salir da un par de botes para que se vea.
func _ver_botones(nuevo: StringName) -> void:
	var de: Dictionary = {
		inventory_button: TutorialManager.esta_abierto(&"inventory"),
		commerce_button: PanelTabs.abierto(&"comercio"),
		orders_button: TutorialManager.esta_abierto(&"orders"),
		archive_button: PanelTabs.abierto(&"archivo"),
		siege_button: TutorialManager.esta_abierto(&"siege"),
		auto_button: TutorialManager.esta_abierto(&"auto"),
		research_chip: TutorialManager.esta_abierto(&"research"),
	}
	for b in de:
		var salta: bool = de[b] and not b.visible and nuevo != &""
		b.visible = de[b]
		if salta:
			b.pivot_offset = b.size * 0.5
			var tw := create_tween().set_loops(3).set_trans(Tween.TRANS_SINE)
			tw.tween_property(b, "scale", Vector2(1.18, 1.18), 0.18)
			tw.tween_property(b, "scale", Vector2.ONE, 0.22)
	var n: int = [inventory_button, commerce_button, orders_button, archive_button, siege_button].filter(func(b): return b.visible).size()
	var ancho: float = n * 153.0 + 27.0   # la bandeja, del ancho de los que haya
	$Root/ActionBarTray.visible = n > 0
	$Root/ActionBarTray.offset_left = -ancho * 0.5
	$Root/ActionBarTray.offset_right = ancho * 0.5


func _setup_action_button_hover() -> void:
	# ponytail: scale-up sutil en hover/press → "vida" a la barra sin tocar StyleBox.
	for btn in [inventory_button, commerce_button, orders_button,
				archive_button, siege_button]:
		if btn == null:
			continue
		btn.pivot_offset = btn.size * 0.5
		btn.mouse_entered.connect(_on_action_btn_hover.bind(btn, true))
		btn.mouse_exited.connect(_on_action_btn_hover.bind(btn, false))
		btn.resized.connect(func(): btn.pivot_offset = btn.size * 0.5)


func _on_action_btn_hover(btn: Button, entering: bool) -> void:
	if not is_instance_valid(btn):
		return
	var tw := create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(btn, "scale", Vector2(1.08, 1.08) if entering else Vector2.ONE, 0.18)


func _wire_zone_switcher() -> void:
	# ponytail: la cámara puede estar o no en la escena (compact mode / menu). Si no existe,
	# ocultamos el switcher para no fallar silenciosamente.
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam == null:
		# fallback: buscar Camera2D con el script.
		for c in get_tree().get_nodes_in_group("world_container"):
			cam = c.get_parent().get_node_or_null("Camera2D")
			if cam != null: break
	if cam == null:
		prev_zone_button.get_parent().get_parent().hide()
		return
	prev_zone_button.pressed.connect(cam.prev_zone)
	next_zone_button.pressed.connect(cam.next_zone)
	follow_button.pressed.connect(func():
		if cam.has_method("toggle_follow"):
			cam.toggle_follow()
			follow_button.set_pressed_no_signal(cam.follow_protagonist))
	cam.zone_changed.connect(func(_z): follow_button.set_pressed_no_signal(false))
	cam.zone_changed.connect(_on_zone_changed)
	_on_zone_changed(cam.get_current_zone().name, true)


const _NOMBRE_ZONA: Dictionary = {
	&"natural": "Patio Natural",
	&"taller": "Taller",
	&"recepcion": "Recepción",
}


## El nombre de la zona ya no ocupa sitio fijo: se enseña en grande al cambiar y
## se desvanece. Lo miras justo cuando cambias, no el resto de la partida.
func _on_zone_changed(zone_name: StringName, callado: bool = false) -> void:
	if not callado:
		_rotulo_zona(_NOMBRE_ZONA.get(zone_name, String(zone_name)))
	_refresh_siege_button()


var _rotulo: Label = null


func _rotulo_zona(texto: String) -> void:
	if _rotulo == null:
		_rotulo = Label.new()
		UIPalette.fuente(_rotulo, 2)
		_rotulo.add_theme_color_override(&"font_color", UIPalette.TEXT)
		# Este sí lleva contorno: es el único texto del HUD que flota sobre el
		# juego sin píldora debajo, y puede caer sobre hierba clara.
		_rotulo.add_theme_color_override(&"font_outline_color", UIPalette.INK)
		_rotulo.add_theme_constant_override(&"outline_size", 8)
		_rotulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_rotulo.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_rotulo.set_anchors_preset(Control.PRESET_CENTER_TOP)
		$Root.add_child(_rotulo)
	_rotulo.text = texto
	_rotulo.size = _rotulo.get_combined_minimum_size()
	_rotulo.position = Vector2(
		(get_viewport().get_visible_rect().size.x - _rotulo.size.x) * 0.5, 118.0)
	_rotulo.modulate = Color(1, 1, 1, 0)
	var tw := create_tween()
	tw.tween_property(_rotulo, "modulate:a", 1.0, 0.18)
	tw.tween_interval(1.1)
	tw.tween_property(_rotulo, "modulate:a", 0.0, 0.45)


## El botón de asedio solo se puede usar en el Patio Natural y sin asedio activo.
func _refresh_siege_button() -> void:
	if siege_button == null:
		return
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var in_natural: bool = cam != null and cam.has_method("get_current_zone") \
		and cam.get_current_zone().name == &"natural"
	var active: bool = SiegeManager.is_active()
	siege_button.disabled = active or not in_natural
	if active:
		siege_button.tooltip_text = "Asedio en curso…"
	elif in_natural:
		siege_button.tooltip_text = "Los ogros esperan: %s" % SiegeManager.reto().titulo if not SiegeManager.reto().is_empty() \
				else ("Jugar con los ogros: que no lleguen al huerto" if SiegeManager.en_paz() else "Retar a los ogros: defiende el huerto")
	else:
		siege_button.tooltip_text = "Ve al Patio Natural para iniciar el Asedio"


## Los cinco toggles de automatización. Se ponen una vez y se olvidan, así que
## en la barra vive solo el contador y los interruptores salen en un desplegable.
const _AUTO_CHIPS: Array = [
	{"key": &"craft", "label": "Crafteo", "ico": "auto_craft"},
	{"key": &"orders", "label": "Entregas", "ico": "auto_orders"},
	{"key": &"research", "label": "Investigación", "ico": "auto_research"},
	{"key": &"upgrade", "label": "Mejoras", "ico": "tab_upgrade"},
	{"key": &"buy_workers", "label": "Ayudantes", "ico": "auto_shop"},
]

var _chip_buttons: Dictionary = {}  # key (StringName) -> Button
var _auto_popup: PopupPanel = null


func _build_auto_chips() -> void:
	_auto_popup = PopupPanel.new()
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override(&"separation", 4)
	_auto_popup.add_child(caja)
	add_child(_auto_popup)
	for c in _AUTO_CHIPS:
		var btn := Button.new()
		btn.toggle_mode = true
		btn.text = c.label
		btn.icon = load("res://art/sprites/ui/glyph/%s.png" % c.ico)
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.custom_minimum_size = Vector2(270, 48)
		btn.button_pressed = IdleAutomationManager.get_auto(c.key)
		btn.toggled.connect(_on_chip_toggled.bind(c.key))
		_apply_chip_style(btn)
		caja.add_child(btn)
		_chip_buttons[c.key] = btn
	auto_button.pressed.connect(_abrir_automatizacion)
	IdleAutomationManager.ayuda_ganada.connect(func(_k): _refresh_auto_button())
	_refresh_auto_button()


func _abrir_automatizacion() -> void:
	_pintar_ganadas()
	# Justo debajo del botón, alineado con su borde izquierdo.
	var r: Rect2 = auto_button.get_global_rect()
	_auto_popup.popup(Rect2i(
		Vector2i(int(r.position.x), int(r.end.y + 6)),
		Vector2i(0, 0)))


## Las que aún no se han ganado dicen qué falta, con candado.
func _pintar_ganadas() -> void:
	for c in _AUTO_CHIPS:
		var g: Dictionary = IdleAutomationManager.GANAR[c.key]
		var si: bool = IdleAutomationManager.ganada(c.key)
		var btn: Button = _chip_buttons[c.key]
		btn.disabled = not si
		btn.icon = load("res://art/sprites/ui/glyph/%s.png" % (c.ico if si else "candado"))
		btn.text = c.label if si else "%s %d/%d" % [c.label, mini(StatsManager.get_stat(g.stat), g.n), g.n]
		btn.tooltip_text = g.hace if si else "%s para ganarla." % g.pide


func _refresh_auto_button() -> void:
	var activos: int = 0
	for c in _AUTO_CHIPS:
		if IdleAutomationManager.get_auto(c.key):
			activos += 1
	auto_button.text = "%d/%d" % [activos, _AUTO_CHIPS.size()]
	# Encendido = el icono en oro; apagado = gris. Antes se atenuaba el botón
	# entero y con él el texto, que era justo lo que había que leer.
	auto_button.self_modulate = Color.WHITE
	auto_button.add_theme_color_override(&"icon_normal_color",
		UIPalette.GOLD if activos > 0 else UIPalette.TEXT_OFF)


## Interruptor de automatización: apagado es una píldora oscura y encendido se
## enciende en oro. Antes era un cartel de madera colgante.
func _apply_chip_style(btn: Button) -> void:
	UIPalette.fuente(btn)
	btn.add_theme_constant_override(&"outline_size", 0)
	btn.add_theme_constant_override(&"h_separation", 10)
	btn.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
	btn.add_theme_color_override(&"font_hover_color", UIPalette.TEXT)
	btn.add_theme_color_override(&"font_pressed_color", UIPalette.GOLD)
	btn.add_theme_color_override(&"font_hover_pressed_color", UIPalette.GOLD)
	btn.add_theme_stylebox_override(&"normal", UIPalette.marco("chip"))
	btn.add_theme_stylebox_override(&"hover", UIPalette.marco("chip_hover"))
	btn.add_theme_stylebox_override(&"pressed", UIPalette.marco("chip_pressed"))
	btn.add_theme_stylebox_override(&"hover_pressed", UIPalette.marco("chip_pressed"))


func _on_chip_toggled(on: bool, key: StringName) -> void:
	IdleAutomationManager.set_auto(key, on)
	_refresh_auto_button()


func _on_auto_toggled(key: StringName, on: bool) -> void:
	# Sincroniza el estado visual si algo más cambió el toggle (load save, otro panel).
	var btn: Button = _chip_buttons.get(key)
	if btn != null and btn.button_pressed != on:
		btn.set_pressed_no_signal(on)
	_refresh_auto_button()


var _hud_refresh_accum: float = 0.0


func _process(_delta: float) -> void:
	# ponytail: el reloj y la quest cambian a 1Hz; reformatear 60x/seg es desperdicio.
	_hud_refresh_accum += _delta
	if _hud_refresh_accum < 0.25:
		return
	_hud_refresh_accum = 0.0
	var fase: int = clampi(CalendarManager.current_phase, 0, PHASE_ICON.size() - 1)
	var est: int = clampi(CalendarManager.current_season, 0, SEASON_ICON.size() - 1)
	phase_icon.texture = PHASE_ICON[fase]
	season_icon.texture = SEASON_ICON[est]
	clock_label.text = "D%d · %s" % [
		CalendarManager.current_day, CalendarManager.get_clock_string()]
	season_label.text = SEASON_NAMES[est]
	clock_label.tooltip_text = "Día %d · %s · %s · %s" % [
		CalendarManager.current_day,
		CalendarManager.get_clock_string(),
		CalendarManager.get_phase_name(),
		SEASON_NAMES[est],
	]
	_recolocar_reloj()
	# El texto de la misión se corta a 210 px con puntos suspensivos: hay frases
	# ("Misión completada ✓ (próxima al amanecer)") que estiraban la píldora del
	# reloj hasta un tercio de la pantalla. Entero, en el tooltip.
	daily_quest_label.text = DailyQuestManager.get_progress_text()
	daily_quest_label.tooltip_text = DailyQuestManager.current_quest.get("label", "Mañana hay otra")
	var q: Dictionary = DailyQuestManager.current_quest
	if q.is_empty():
		daily_quest_progress.value = 1.0
		UIPalette.tinta_barra(daily_quest_progress, UIPalette.OK)
	else:
		var target: float = max(1, q.get("target", 1))
		daily_quest_progress.value = clamp(DailyQuestManager.current_progress / target, 0.0, 1.0)
		UIPalette.tinta_barra(daily_quest_progress, UIPalette.GOLD)


## El reloj va centrado en pantalla, y solo se aparta si se fuese a pisar con el
## grupo de la izquierda o con la fila de pedidos de la derecha. Centrarlo en el
## hueco libre (como estaba) lo mandaba contra el borde derecho en cuanto no
## había pedidos en cola.
func _recolocar_reloj() -> void:
	# El ClockBox se coloca a mano, así que nadie le ajusta el tamaño: sin esto
	# conserva para siempre el ancho que traía la escena y el borde de la píldora
	# queda a medio metro del texto.
	clock_box.size = clock_box.get_combined_minimum_size()
	var ancho: float = clock_box.size.x
	var izq: float = research_chip.get_global_rect().end.x + 16.0
	var der: float = research_tickets.get_global_rect().end.x
	if research_tickets.get_child_count() > 0:
		der = (research_tickets.get_child(0) as Control).global_position.x
	der -= 16.0
	var centro: float = (get_viewport().get_visible_rect().size.x - ancho) * 0.5
	# Si el hueco no da ni para el reloj, mandan los de la izquierda: mejor
	# descentrado que solapado.
	clock_box.position.x = clampf(centro, izq, maxf(izq, der - ancho))


func _on_reputation_changed(amount: int) -> void:
	rep_label.text = "%s" % NumFormat.short(amount)


## Botón de grupo: abre la pestaña donde lo dejaste, y si ya estás en alguna del
## grupo, cierra. Así se comporta igual que los botones sueltos de antes.
func _on_grupo_pressed(grupo: StringName) -> void:
	if PanelTabs.grupo_de(UIManager.get_active_panel_name()) == grupo:
		UIManager.close_active()
		return
	UIManager.open(PanelTabs.panel_de_entrada(grupo))


func _refresh_all() -> void:
	_on_coins_changed(InventoryManager.arcane_coins)
	inventory_label.text = "%s/%s" % [
		NumFormat.short(InventoryManager.get_total_count()),
		NumFormat.short(InventoryManager.max_capacity)
	]
	_on_reputation_changed(InventoryManager.reputation)
	# Al cargar partida la investigación ya puede venir a medias: sin esto la
	# línea arranca vacía hasta el siguiente tick de progreso.
	var activa: ResearchData = ResearchManager.get_active()
	if activa == null:
		_pintar_investigacion("", 0.0)
	else:
		_pintar_investigacion(activa.display_name,
			ResearchManager.get_active_progress_percent())


var _monedas_vistas: float = -1.0
var _cuenta: Tween = null


## El contador corre hasta la cifra nueva en vez de saltar.
func _on_coins_changed(amount: int) -> void:
	if _cuenta != null and _cuenta.is_valid():
		_cuenta.kill()
	if _monedas_vistas < 0.0:
		_pintar_monedas(amount)
		return
	_cuenta = create_tween()
	_cuenta.tween_method(_pintar_monedas, _monedas_vistas, float(amount), 0.6) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _pintar_monedas(n: float) -> void:
	_monedas_vistas = n
	coins_label.text = NumFormat.short(roundi(n))


const _MONEDA: Texture2D = preload("res://art/sprites/ui/res_coin.png")
const _MONEDAS_MAX: int = 24   ## en vuelo a la vez, por si se entregan muchos de golpe
var _en_vuelo: int = 0


## Monedas que saltan del cliente al contador. Solo si se le está viendo.
func _monedas_al_contador(cliente: Node2D, monedas: int) -> void:
	if not visible or not cliente.is_visible_in_tree():
		return
	var de: Vector2 = cliente.get_global_transform_with_canvas().origin + Vector2(0, -50)
	if not get_viewport().get_visible_rect().has_point(de):
		return
	var icono: Control = coins_label.get_parent().get_child(0)
	for i in mini(clampi(3 + monedas / 40, 3, 8), _MONEDAS_MAX - _en_vuelo):
		var m := TextureRect.new()
		m.texture = _MONEDA
		m.size = Vector2(36, 36)
		m.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		m.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		m.mouse_filter = Control.MOUSE_FILTER_IGNORE
		m.position = de
		$Root.add_child(m)
		_en_vuelo += 1
		var a: Vector2 = icono.global_position + icono.size * 0.5 - m.size * 0.5
		var codo: Vector2 = de + Vector2(randf_range(-150, 150), randf_range(-60, 90))
		var tw := m.create_tween()
		tw.tween_interval(i * 0.06)
		tw.tween_method(func(t: float):
			m.position = de.lerp(codo, t).lerp(codo.lerp(a, t), t), 0.0, 1.0, 0.65) \
			.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			_en_vuelo -= 1
			m.queue_free()
			_latido(icono))


func _latido(c: Control) -> void:
	c.pivot_offset = c.size * 0.5
	c.scale = Vector2(1.3, 1.3)
	create_tween().tween_property(c, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_item_changed(_item: ItemData, _qty: int) -> void:
	inventory_label.text = "%s/%s" % [
		NumFormat.short(InventoryManager.get_total_count()),
		NumFormat.short(InventoryManager.max_capacity)
	]


func _on_inventory_pressed() -> void:
	UIManager.toggle(&"inventory")


var _save_indicator: HBoxContainer = null


func _on_game_saved(_slot: int) -> void:
	# Indicador sutil que aparece y se desvanece (sin toasts del sistema).
	if _save_indicator == null:
		_save_indicator = HBoxContainer.new()
		_save_indicator.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_save_indicator.add_theme_constant_override(&"separation", 6)
		_save_indicator.alignment = BoxContainer.ALIGNMENT_END
		_save_indicator.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		_save_indicator.offset_left = -220.0
		_save_indicator.offset_top = 72.0
		_save_indicator.offset_right = -24.0
		_save_indicator.offset_bottom = 108.0
		var ico := TextureRect.new()
		ico.texture = preload("res://art/sprites/ui/glyph/save.png")
		ico.custom_minimum_size = Vector2(36, 36)
		ico.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ico.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ico.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_save_indicator.add_child(ico)
		var txt := Label.new()
		txt.text = "Guardado"
		UIPalette.fuente(txt)
		txt.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
		txt.add_theme_color_override(&"font_outline_color", UIPalette.INK)
		txt.add_theme_constant_override(&"outline_size", 4)
		txt.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_save_indicator.add_child(txt)
		$Root.add_child(_save_indicator)
	_save_indicator.modulate = Color(1, 1, 1, 0)
	var tw := create_tween()
	tw.tween_property(_save_indicator, "modulate:a", 1.0, 0.25)
	tw.tween_interval(1.2)
	tw.tween_property(_save_indicator, "modulate:a", 0.0, 0.5)


func _on_research_started(r: ResearchData) -> void:
	_pintar_investigacion(r.display_name, 0.0)


func _on_research_progress(r: ResearchData, percent: float) -> void:
	_pintar_investigacion(r.display_name, percent)


func _on_research_completed(_r: ResearchData) -> void:
	_pintar_investigacion("", 1.0)


## La línea solo se ve mientras hay algo en marcha: una barra vacía permanente
## dentro del chip sería ruido fijo. El chip se queda siempre, con el icono
## apagado cuando no hay nada, porque desde ahí se elige la siguiente.
func _pintar_investigacion(nombre: String, fraccion: float) -> void:
	var activa: bool = nombre != ""
	research_line.visible = activa
	research_line.value = fraccion * 100.0
	research_chip.add_theme_color_override(&"icon_normal_color",
		Color.WHITE if activa else UIPalette.TEXT_OFF)
	if activa:
		research_chip.tooltip_text = "Investigación: %s (%d%%)" % [nombre, int(fraccion * 100)]
	else:
		research_chip.tooltip_text = "Investigación: nada en marcha — clic para elegir"
