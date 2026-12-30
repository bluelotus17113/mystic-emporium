extends PanelContainer
## Mezclador de sonidos de ambiente: los mismos bucles del juego, a gusto de cada cual.

const PANEL_NAME: StringName = &"ambient"

@onready var close_button: Button = $Margin/VBox/Header/CloseButton
@onready var list: VBoxContainer = $Margin/VBox/List

enum Track { RAIN, WIND, FIRE, WATER }
const TRACK_NAMES: Dictionary = {
	Track.RAIN: "🌧 Lluvia",
	Track.WIND: "🌬 Viento",
	Track.FIRE: "🔥 Fuego",
	Track.WATER: "💧 Agua",
}
const SONIDO: Dictionary = {
	Track.RAIN: &"ambient_rain",
	Track.WIND: &"ambient_wind",
	Track.FIRE: &"ambient_fire",
	Track.WATER: &"ambient_water",
}

var _players: Dictionary = {}       # Track -> AudioStreamPlayer


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	close_button.pressed.connect(UIManager.close_active)
	for t in TRACK_NAMES.keys():
		_create_player(t)
		list.add_child(_build_row(t))


func _create_player(track: int) -> void:
	var player := AudioStreamPlayer.new()
	player.bus = AudioManager.AMBIENT_BUS
	player.stream = AudioManager.get_loop_stream(SONIDO[track])
	add_child(player)
	_players[track] = player


func _build_row(track: int) -> Control:
	var row := HBoxContainer.new()
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var name_label := Label.new()
	name_label.text = TRACK_NAMES[track]
	name_label.custom_minimum_size = Vector2(100, 0)
	row.add_child(name_label)
	var slider := HSlider.new()
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slider.max_value = 1.0
	slider.step = 0.01
	slider.value = 0.0
	slider.value_changed.connect(_on_volume_changed.bind(track))
	row.add_child(slider)
	var value_label := Label.new()
	value_label.text = "0%"
	value_label.custom_minimum_size = Vector2(40, 0)
	value_label.name = "Value"
	row.add_child(value_label)
	return row


func _on_volume_changed(value: float, track: int) -> void:
	var player: AudioStreamPlayer = _players[track]
	player.volume_db = lerpf(-24.0, 3.0, value)
	if player.playing != (value > 0.0):
		player.playing = value > 0.0
	# update text
	for child in list.get_children():
		var slider: HSlider = child.get_node_or_null("HSlider") as HSlider
		if slider == null:
			# Slider is the second child after the name label
			slider = child.get_child(1)
		var value_label: Label = child.get_child(2) as Label
		if value_label != null and slider == child.get_child(1):
			value_label.text = "%d%%" % int(slider.value * 100)
