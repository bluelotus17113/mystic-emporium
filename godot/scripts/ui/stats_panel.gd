extends PanelContainer
## Panel "Progreso": cifras globales y logros. Absorbió al antiguo panel de
## Logros —eran dos botones del HUD leyendo el MISMO StatsManager, que es donde
## vive `ACHIEVEMENTS`— y se quedó con sus tarjetas, que se leen mucho mejor que
## la lista de texto que tenía esta pestaña.

const PANEL_NAME: StringName = &"stats"

@onready var close_button: Button = $Margin/VBox/Header/CloseButton
@onready var title_label: Label = $Margin/VBox/Header/Title
@onready var stats_list: VBoxContainer = $Margin/VBox/Tabs/Cifras/StatsList
@onready var ach_list: GridContainer = $Margin/VBox/Tabs/Logros/AchList

const PRETTY_NAMES: Dictionary = {
	"items_collected_total": "Materiales recogidos",
	"items_crafted_total": "Objetos fabricados",
	"coins_earned_total": "Monedas ganadas",
	"coins_spent_total": "Monedas gastadas",
	"orders_completed": "Pedidos completados",
	"orders_expired": "Pedidos perdidos",
	"buildings_placed": "Edificios construidos",
	"upgrades_done": "Mejoras aplicadas",
	"research_completed": "Investigaciones completadas",
	"workers_hired": "Ayudantes contratados",
	"events_survived": "Eventos sobrevividos",
	"playtime_seconds": "Tiempo jugado",
	"pescas": "Pescas en el estanque",
	"recetas_descubiertas": "Recetas descubiertas",
}


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	close_button.pressed.connect(UIManager.close_active)
	visibility_changed.connect(_on_visibility_changed)
	StatsManager.stat_changed.connect(_on_stat_changed)
	StatsManager.achievement_unlocked.connect(_on_ach_unlocked)


func _on_visibility_changed() -> void:
	if visible:
		_rebuild()


func _on_stat_changed(_id: StringName, _val: int) -> void:
	if visible:
		_rebuild_stats()


func _on_ach_unlocked(_id: StringName, _label: String) -> void:
	if visible:
		_rebuild_achievements()


func _rebuild() -> void:
	_rebuild_stats()
	_rebuild_achievements()


func _rebuild_stats() -> void:
	for child in stats_list.get_children():
		child.queue_free()
	for key in StatsManager.stats.keys():
		if key == "events_survived" and StatsManager.get_stat(key) == 0:
			continue   # los eventos están apagados
		var row := HBoxContainer.new()
		var name_label := Label.new()
		name_label.text = PRETTY_NAMES.get(key, key)
		name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name_label)
		var value_label := Label.new()
		if key == "playtime_seconds":
			value_label.text = _format_duration(StatsManager.get_stat(key))
		else:
			value_label.text = NumFormat.separated(StatsManager.get_stat(key))
		value_label.modulate = Color(1, 0.9, 0.5, 1)
		row.add_child(value_label)
		stats_list.add_child(row)


func _rebuild_achievements() -> void:
	for child in ach_list.get_children():
		child.queue_free()
	for ach in StatsManager.ACHIEVEMENTS:
		ach_list.add_child(_tarjeta_logro(ach))
	var total: int = StatsManager.ACHIEVEMENTS.size()
	var hechos: int = StatsManager.get_unlocked_achievements().size()
	title_label.text = "🏅 Progreso · %d / %d logros" % [hechos, total]


func _tarjeta_logro(ach: Dictionary) -> Control:
	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(220, 76)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 4)
	card.add_child(v)

	var hecho: bool = StatsManager.is_achievement_unlocked(ach.id)
	var title := Label.new()
	title.text = ("✅ " if hecho else "🔒 ") + ach.label
	title.add_theme_font_size_override(&"font_size", 15)
	title.modulate = Color(1, 0.92, 0.55, 1) if hecho else Color(0.7, 0.7, 0.8, 1)
	v.add_child(title)

	var actual: int = StatsManager.get_stat(ach.stat)
	var meta: int = int(ach.threshold)
	var barra := ProgressBar.new()
	barra.max_value = meta
	barra.value = min(actual, meta)
	barra.show_percentage = false
	barra.custom_minimum_size = Vector2(0, 8)
	v.add_child(barra)

	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_BEGIN
	v.add_child(fila)

	var cuenta := Label.new()
	cuenta.text = "%d / %d" % [min(actual, meta), meta]
	cuenta.add_theme_font_size_override(&"font_size", 15)
	cuenta.modulate = Color(0.85, 0.85, 0.95, 1)
	cuenta.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_child(cuenta)

	var premio := Label.new()
	var coins: int = ach.get("coins", 0)
	var stars: int = ach.get("stars", 0)
	var trozos: PackedStringArray = []
	if coins > 0:
		trozos.append("%d⚜" % coins)
	if stars > 0:
		trozos.append("%d★" % stars)
	premio.text = " · ".join(trozos) if not trozos.is_empty() else ""
	premio.add_theme_font_size_override(&"font_size", 15)
	premio.modulate = Color(1, 0.85, 0.4, 1) if hecho else Color(0.7, 0.6, 0.4, 1)
	fila.add_child(premio)
	return card


func _format_duration(seconds: int) -> String:
	var h: int = seconds / 3600
	var m: int = (seconds % 3600) / 60
	var s: int = seconds % 60
	return "%dh %02dm %02ds" % [h, m, s]
