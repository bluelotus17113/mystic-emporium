extends PanelContainer

const PANEL_NAME: StringName = &"workstation"

@onready var title_label: Label = $Margin/VBox/Header/Title
@onready var level_label: Label = $Margin/VBox/Header/LevelLabel
@onready var close_button: Button = $Margin/VBox/Header/CloseButton
@onready var upgrade_button: Button = $Margin/VBox/Header/UpgradeButton
@onready var craft_box: VBoxContainer = $Margin/VBox/CraftProgressBox
@onready var craft_label: Label = $Margin/VBox/CraftProgressBox/CraftLabel
@onready var craft_bar: ProgressBar = $Margin/VBox/CraftProgressBox/CraftBar
@onready var recipe_list: VBoxContainer = $Margin/VBox/Scroll/RecipeList
@onready var status_label: Label = $Margin/VBox/StatusLabel

var active_station: Workstation = null
var _upgrade_pressed_handler: Callable = Callable()
var _auto_button: Button = null
var _auto_pressed_handler: Callable = Callable()


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	close_button.pressed.connect(UIManager.close_active)
	WorkstationManager.workstation_clicked.connect(_on_workstation_clicked)
	_build_auto_button()
	_toque = ToqueMagico.new()
	craft_box.get_parent().add_child(_toque)
	craft_box.get_parent().move_child(_toque, craft_box.get_index() + 1)
	_mesa = MesaMezcla.new()
	_scroll_caja().add_child(_mesa)
	_mesa.hide()
	_boton_mesa = Button.new()
	_boton_mesa.icon = load("res://art/sprites/ui/glyph/mezcla.png")
	_boton_mesa.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(_boton_mesa)
	_boton_mesa.pressed.connect(func(): _ver_mesa(not _mesa.visible))
	status_label.get_parent().add_child(_boton_mesa)
	_consejo = MesaMezcla._texto("", UIPalette.TEXT_DIM)
	_consejo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status_label.get_parent().add_child(_consejo)
	visibility_changed.connect(func():
		if not visible:
			_toque.soltar())


var _toque: ToqueMagico
var _mesa: MesaMezcla
var _boton_mesa: Button
var _consejo: Label   ## qué muebles le vienen bien cerca
var _caja: VBoxContainer


## El scroll solo admite un hijo: la lista y la mesa comparten una caja.
func _scroll_caja() -> VBoxContainer:
	if _caja == null:
		_caja = VBoxContainer.new()
		_caja.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_caja.size_flags_vertical = Control.SIZE_EXPAND_FILL
		var s: Node = recipe_list.get_parent()
		recipe_list.reparent(_caja)
		s.add_child(_caja)
	return _caja


func _ver_mesa(si: bool) -> void:
	_mesa.visible = si
	recipe_list.visible = not si
	_boton_mesa.text = "Volver a las recetas" if si else "Descubrir recetas (%d)" % RecipeManager.por_descubrir(active_station.station_type).size()
	if si:
		_mesa.abrir(active_station)
	else:
		_populate_recipes()



func _build_auto_button() -> void:
	_auto_button = Button.new()
	_auto_button.custom_minimum_size = Vector2(120, 32)
	_auto_button.add_theme_font_size_override(&"font_size", 17)
	_auto_button.toggle_mode = true
	_auto_button.text = "🤖 Sola: sí"
	var header: HBoxContainer = $"Margin/VBox/Header"
	header.add_child(_auto_button)
	# Reordenamos para que quede entre UpgradeButton y CloseButton.
	var close_idx: int = close_button.get_index()
	header.move_child(_auto_button, close_idx)


func _on_workstation_clicked(station: Workstation) -> void:
	# La de antes sigue fabricando: que no mueva la barra de esta.
	if is_instance_valid(active_station) and active_station != station and active_station.craft_started.is_connected(_on_craft_started):
		active_station.craft_started.disconnect(_on_craft_started)
		active_station.craft_progress.disconnect(_on_craft_progress)
		active_station.craft_completed.disconnect(_on_craft_completed)
		active_station.queue_changed.disconnect(_on_queue_changed)
		active_station.upgraded.disconnect(_on_upgraded)
	active_station = station
	_grupos = []
	_rebuild()
	_ver_mesa(false)
	_toque.mirar(station)
	# Si el panel ya está abierto (cambiando de una estación a otra), refrescamos
	# en el sitio: nada de cerrar/reabrir con animación (evita el parpadeo).
	if not UIManager.is_open(PANEL_NAME):
		UIManager.open(PANEL_NAME)
	# Listen to this station's craft progress so we can refresh status
	if not station.craft_started.is_connected(_on_craft_started):
		station.craft_started.connect(_on_craft_started)
		station.craft_progress.connect(_on_craft_progress)
		station.craft_completed.connect(_on_craft_completed)
		station.queue_changed.connect(_on_queue_changed)
		station.upgraded.connect(_on_upgraded)
	_refresh_craft_progress()


func _refresh_craft_progress() -> void:
	# Si la estación activa está crafteando, mostrar barra con su estado actual.
	if active_station != null and active_station._is_crafting and active_station._current_recipe != null:
		var total: float = active_station._total_craft_time()
		var pct: float = clamp(active_station._craft_timer / max(0.001, total), 0.0, 1.0)
		craft_label.text = "⚗ Crafteando %s… %d%%%s" % [active_station._current_recipe.display_name, int(pct * 100), _queue_suffix()]
		craft_bar.value = pct
		craft_box.show()
	else:
		craft_box.hide()


## Sufijo con la cola pendiente para las etiquetas de progreso.
func _queue_suffix() -> String:
	if active_station == null:
		return ""
	var q: int = active_station.get_queue_size()
	return "  (+%d en cola)" % q if q > 0 else ""


func _on_queue_changed(_size: int) -> void:
	if not visible:
		return
	_refresh_craft_progress()
	_populate_recipes()


func _on_craft_progress(recipe: RecipeData, percent: float) -> void:
	if not visible or active_station == null:
		return
	craft_box.show()
	craft_bar.value = percent
	craft_label.text = "⚗ Crafteando %s… %d%%%s" % [recipe.display_name, int(percent * 100), _queue_suffix()]


func _rebuild() -> void:
	if active_station == null:
		return
	_apply_theme(active_station.station_type)
	title_label.text = _station_type_name(active_station.station_type)
	level_label.text = "Nv %d" % active_station.current_level
	_consejo.text = Amigos.consejo(active_station.station_type, Amigos.cerca(active_station, active_station.station_type))
	# rewire upgrade button
	if _upgrade_pressed_handler.is_valid() and upgrade_button.pressed.is_connected(_upgrade_pressed_handler):
		upgrade_button.pressed.disconnect(_upgrade_pressed_handler)
	_upgrade_pressed_handler = Callable(active_station, "try_upgrade")
	upgrade_button.pressed.connect(_upgrade_pressed_handler)
	var maxed: bool = active_station.current_level >= Workstation.MAX_LEVEL
	upgrade_button.disabled = maxed
	upgrade_button.text = "Al máximo" if maxed else "⬆ %d⚜" % active_station.upgrade_cost
	# Auto-craft toggle: refresca texto + reconecta handler con la station activa.
	if _auto_pressed_handler.is_valid() and _auto_button.pressed.is_connected(_auto_pressed_handler):
		_auto_button.pressed.disconnect(_auto_pressed_handler)
	_auto_pressed_handler = Callable(self, "_on_auto_toggled")
	_auto_button.pressed.connect(_auto_pressed_handler)
	_auto_button.set_pressed_no_signal(active_station.auto_craft_enabled)
	_auto_button.text = "🤖 Sola: sí" if active_station.auto_craft_enabled else "⏸ Sola: no"
	_auto_button.modulate = Color(0.85, 1, 0.85, 1) if active_station.auto_craft_enabled else Color(1, 0.85, 0.85, 1)
	status_label.text = ""
	_auto_button.visible = IdleAutomationManager.ganada(&"craft")
	_boton_mesa.visible = active_station.station_type != GameEnums.StationType.ARCANE_LIBRARY
	# Recetas de ESTA estación: sin esto la lista se quedaba con las de la estación
	# anterior hasta el siguiente evento de crafteo (el "flash" del menú viejo).
	_populate_recipes()


func _on_auto_toggled() -> void:
	if active_station == null:
		return
	active_station.set_auto_craft(_auto_button.button_pressed)
	_auto_button.text = "🤖 Sola: sí" if active_station.auto_craft_enabled else "⏸ Sola: no"
	_auto_button.modulate = Color(0.85, 1, 0.85, 1) if active_station.auto_craft_enabled else Color(1, 0.85, 0.85, 1)
	_populate_recipes()


func _populate_recipes() -> void:
	# remove_child inmediato (no solo queue_free) para que las filas viejas no se
	# vean un frame junto a las nuevas al cambiar de estación.
	for child in recipe_list.get_children():
		recipe_list.remove_child(child)
		child.queue_free()
	var recipes: Array[RecipeData] = active_station.get_filtered_recipes()
	if recipes.is_empty():
		var empty := Label.new()
		empty.text = "(sin recetas disponibles)"
		empty.modulate = Color(0.7, 0.7, 0.7, 1)
		recipe_list.add_child(empty)
		return
	_ordenar(recipes)
	for g in _grupos:
		if g[1].is_empty():
			continue
		var rotulo := Label.new()
		UIPalette.fuente(rotulo)
		rotulo.text = g[0]
		rotulo.add_theme_color_override(&"font_color", g[2])
		recipe_list.add_child(rotulo)
		for recipe in g[1]:
			recipe_list.add_child(_build_recipe_row(recipe))


## Lo que esperan los clientes, lo que se puede hacer y lo demás: [rótulo, recetas, color].
var _grupos: Array = []


func _ordenar(recipes: Array[RecipeData]) -> void:
	# Con el ratón en la lista nada cambia de sitio: se iba la receta de debajo del dedo.
	var cuantas: int = _grupos.reduce(func(n, g): return n + g[1].size(), 0)
	if cuantas == recipes.size() and is_visible_in_tree() \
			and (recipe_list.get_parent().get_parent() as Control).get_global_rect().has_point(get_global_mouse_position()):
		return
	Demanda.olvidar()
	_grupos = [["Para tus clientes", [], UIPalette.GOLD], ["Puedes hacerlas", [], UIPalette.OK], ["Les falta algo", [], UIPalette.TEXT_DIM]]
	for r in recipes:
		_grupos[0 if Demanda.quien_espera(r.output_item) != "" else (1 if _can_afford(r) else 2)][1].append(r)
	_grupos[0][1] = _grupos[0][1].filter(_can_afford) + _grupos[0][1].filter(func(r): return not _can_afford(r))


## Cuántas seguidas se pueden encargar, de cinco en cinco.
func _tanda(recipe: RecipeData) -> int:
	var n: int = mini(5, Workstation.MAX_QUEUE + 1 - active_station.carga())
	for pair in recipe.get_ingredient_pairs():
		n = mini(n, InventoryManager.get_item_count(pair.item) / pair.qty)
	return n


func _build_recipe_row(recipe: RecipeData) -> Control:
	# Card compacta: una sola fila. Si una receta no cabe en la lista
	# visible, mejor scroll de pocas que cards gigantes que obligan scroll siempre.
	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(0, 72)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.clip_contents = true
	card.tooltip_text = RecipeHints.tooltip_for(recipe)

	var margin := MarginContainer.new()
	margin.add_theme_constant_override(&"margin_left", 6)
	margin.add_theme_constant_override(&"margin_top", 4)
	margin.add_theme_constant_override(&"margin_right", 6)
	margin.add_theme_constant_override(&"margin_bottom", 4)
	card.add_child(margin)

	var row := HBoxContainer.new()
	row.add_theme_constant_override(&"separation", 8)
	margin.add_child(row)

	var icon_rect := TextureRect.new()
	icon_rect.custom_minimum_size = Vector2(48, 48)
	icon_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if recipe.output_item != null and recipe.output_item.icon != null:
		icon_rect.texture = recipe.output_item.icon
	row.add_child(icon_rect)

	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override(&"separation", 0)
	row.add_child(info)

	var name_label := Label.new()
	name_label.text = "★".repeat(recipe.tier) + " " + recipe.display_name
	name_label.add_theme_font_size_override(&"font_size", 19)
	name_label.clip_text = true
	name_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	info.add_child(name_label)

	var piezas := HFlowContainer.new()
	piezas.add_theme_constant_override(&"h_separation", 6)
	info.add_child(piezas)
	for pair in recipe.get_ingredient_pairs():
		var hay: int = InventoryManager.get_item_count(pair.item)
		piezas.add_child(MesaMezcla._icono(pair.item.icon, 28))
		var l := MesaMezcla._texto_corto("%s/%d" % [NumFormat.short(hay), pair.qty])
		l.add_theme_color_override(&"font_color", UIPalette.OK if hay >= pair.qty else UIPalette.WARN)
		piezas.add_child(l)

	var quien: String = Demanda.quien_espera(recipe.output_item)
	if quien != "":
		var para := MesaMezcla._texto_corto("Para %s" % quien)
		para.add_theme_color_override(&"font_color", UIPalette.GOLD)
		info.add_child(para)

	var varias: int = _tanda(recipe)
	if varias > 1:
		var b := Button.new()
		b.text = "×%d" % varias
		b.custom_minimum_size = Vector2(56, 40)
		b.focus_mode = Control.FOCUS_NONE
		b.tooltip_text = "Fabricar %d seguidas" % varias
		b.pressed.connect(_on_craft_pressed.bind(recipe, varias))
		row.add_child(b)

	var craft_button := Button.new()
	craft_button.text = "🔨"
	craft_button.custom_minimum_size = Vector2(56, 40)
	craft_button.add_theme_font_size_override(&"font_size", 18)
	craft_button.disabled = not _can_afford(recipe)
	craft_button.pressed.connect(_on_craft_pressed.bind(recipe))
	craft_button.add_to_group("foco_%s" % recipe.id)
	row.add_child(craft_button)
	return card


func _can_afford(recipe: RecipeData) -> bool:
	return InventoryManager.has_items(recipe.get_ingredient_pairs())


func _on_craft_pressed(recipe: RecipeData, veces: int = 1) -> void:
	if active_station == null:
		return
	for i in veces - 1:
		if not active_station.start_craft(recipe):
			break
	if not active_station.start_craft(recipe):
		if active_station.get_queue_size() >= Workstation.MAX_QUEUE:
			status_label.text = "Cola llena (%d)." % Workstation.MAX_QUEUE
		else:
			status_label.text = "Faltan ingredientes."
		return
	var qs: int = active_station.get_queue_size()
	if qs > 0:
		status_label.text = "%s en cola (%d) ⏳" % [recipe.display_name, qs]
	else:
		status_label.text = "Crafteando %s…" % recipe.display_name
	# Los ingredientes ya se descontaron: refrescar disponibilidad de recetas.
	_populate_recipes()


func _on_craft_started(recipe: RecipeData) -> void:
	if visible:
		craft_box.show()
		craft_bar.value = 0.0
		craft_label.text = "⚗ Crafteando %s… 0%%" % recipe.display_name
		_populate_recipes()


func _on_craft_completed(recipe: RecipeData) -> void:
	if visible:
		status_label.text = "%s producida ✓" % recipe.display_name
		craft_box.hide()
		_populate_recipes()


func _on_upgraded(_level: int) -> void:
	if visible:
		_rebuild()


func _station_type_name(t: GameEnums.StationType) -> String:
	match t:
		GameEnums.StationType.CAULDRON: return "🧪 Caldero Alquímico"
		GameEnums.StationType.MYSTIC_FORGE: return "⚒ Forja Mística"
		GameEnums.StationType.ENCHANTING_TABLE: return "✶ Mesa de Encantamiento"
		GameEnums.StationType.SCRIBE_DESK: return "✒ Escritorio de Escriba"
		GameEnums.StationType.SUMMONING_CIRCLE: return "⛧ Círculo de Invocación"
		GameEnums.StationType.ARCANE_LIBRARY: return "📚 Biblioteca Arcana"
		GameEnums.StationType.ASTRO_OBSERVATORY: return "☽ Observatorio"
		_: return "Estación"


# Esquema de color por station_type. Cada tema define los tonos que pintamos
# en panel, header, ProgressBar y botón upgrade. Reutiliza el mismo .tscn.
const _THEMES: Dictionary = {
	GameEnums.StationType.CAULDRON: {
		"bg": Color(0.07, 0.04, 0.10, 1.0),         # púrpura profundo
		"border": Color(0.42, 0.78, 0.36, 1.0),     # verde brujeril
		"title": Color(0.78, 1.0, 0.62, 1.0),       # verde fosforescente
		"level": Color(0.65, 1.0, 0.50, 1.0),
		"bar_fill": Color(0.55, 0.95, 0.45, 1.0),   # verde tóxico
		"btn_normal": Color(0.18, 0.36, 0.20, 1.0),
		"btn_hover": Color(0.28, 0.52, 0.30, 1.0),
	},
	GameEnums.StationType.MYSTIC_FORGE: {
		"bg": Color(0.10, 0.04, 0.03, 1.0),         # carbón
		"border": Color(0.88, 0.50, 0.18, 1.0),     # cobre brasa
		"title": Color(1.0, 0.78, 0.42, 1.0),       # oro caliente
		"level": Color(1.0, 0.62, 0.20, 1.0),
		"bar_fill": Color(1.0, 0.45, 0.10, 1.0),    # naranja lava
		"btn_normal": Color(0.45, 0.18, 0.08, 1.0),
		"btn_hover": Color(0.70, 0.30, 0.12, 1.0),
	},
}

const _DEFAULT_THEME: Dictionary = {
	"bg": Color(0.06, 0.05, 0.12, 1.0),
	"border": Color(0.35, 0.28, 0.55, 1.0),
	"title": Color(0.95, 0.92, 1.0, 1.0),
	"level": Color(1.0, 0.92, 0.45, 1.0),
	"bar_fill": Color(0.95, 0.78, 0.35, 1.0),
	"btn_normal": Color(0.20, 0.16, 0.32, 1.0),
	"btn_hover": Color(0.32, 0.26, 0.50, 1.0),
}


func _apply_theme(t: GameEnums.StationType) -> void:
	var th: Dictionary = _THEMES.get(t, _DEFAULT_THEME)
	# Panel raíz: fondo + borde grueso del color temático.
	var panel_sb := StyleBoxFlat.new()
	panel_sb.bg_color = th.bg
	panel_sb.border_color = th.border
	panel_sb.set_border_width_all(3)
	UIPalette.pixelar(panel_sb)
	add_theme_stylebox_override(&"panel", panel_sb)

	# Título y nivel
	title_label.add_theme_color_override(&"font_color", th.title)
	level_label.add_theme_color_override(&"font_color", th.level)

	# CraftBar fill
	var bar_fill := StyleBoxFlat.new()
	bar_fill.bg_color = th.bar_fill
	UIPalette.pixelar(bar_fill)
	craft_bar.add_theme_stylebox_override(&"fill", bar_fill)

	# Upgrade button
	var btn_normal := StyleBoxFlat.new()
	btn_normal.bg_color = th.btn_normal
	btn_normal.border_color = th.border
	btn_normal.set_border_width_all(1)
	UIPalette.pixelar(btn_normal)
	var btn_hover := StyleBoxFlat.new()
	btn_hover.bg_color = th.btn_hover
	btn_hover.border_color = th.border
	btn_hover.set_border_width_all(1)
	UIPalette.pixelar(btn_hover)
	upgrade_button.add_theme_stylebox_override(&"normal", btn_normal)
	upgrade_button.add_theme_stylebox_override(&"hover", btn_hover)
	upgrade_button.add_theme_stylebox_override(&"pressed", btn_normal)
