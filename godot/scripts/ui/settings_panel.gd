extends PanelContainer

const PANEL_NAME: StringName = &"settings"

@onready var close_button: Button = $Margin/VBox/Header/CloseButton
@onready var music_slider: HSlider = $Margin/VBox/MusicRow/MusicSlider
@onready var music_value: Label = $Margin/VBox/MusicRow/MusicValue
@onready var sfx_slider: HSlider = $Margin/VBox/SFXRow/SFXSlider
@onready var sfx_value: Label = $Margin/VBox/SFXRow/SFXValue
@onready var save_button: Button = $Margin/VBox/Buttons/SaveButton
@onready var status_label: Label = $Margin/VBox/StatusLabel
@onready var prestige_info: Label = $Margin/VBox/PrestigeInfo
@onready var prestige_button: Button = $Margin/VBox/PrestigeButton


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	close_button.pressed.connect(UIManager.close_active)
	music_slider.value_changed.connect(_on_music_changed)
	sfx_slider.value_changed.connect(_on_sfx_changed)
	save_button.pressed.connect(_on_save_pressed)
	prestige_button.pressed.connect(_on_prestige_pressed)
	visibility_changed.connect(_sync_volume_sliders)
	PrestigeManager.stars_changed.connect(func(_n): _refresh_prestige())
	PrestigeManager.prestige_done.connect(func(_g, _t): _refresh_prestige())
	InventoryManager.reputation_changed.connect(func(_r): _refresh_prestige())
	_montar_ambiente()
	_montar_pantalla()
	_refresh_prestige()
	_sync_volume_sliders()


var _completa: CheckBox
var _tamano: OptionButton
var _ambiente: HSlider
var _ambiente_valor: Label


## La fila del ambiente es la de los efectos con otro nombre.
func _montar_ambiente() -> void:
	var fila: Node = $Margin/VBox/SFXRow.duplicate(0)
	$Margin/VBox/SFXRow.add_sibling(fila)
	fila.name = "AmbienteRow"
	fila.get_child(0).text = "Ambiente"
	_ambiente = fila.get_child(1)
	_ambiente_valor = fila.get_child(2)
	_ambiente.value_changed.connect(func(v: float):
		_ambiente_valor.text = "%d%%" % int(v * 100)
		AudioManager.set_ambient_volume_db(_linear_to_db(v)))


## Pantalla, tamaño del texto y teclas, debajo del sonido.
func _montar_pantalla() -> void:
	var v: VBoxContainer = $Margin/VBox
	var sitio: int = $Margin/VBox/SFXRow.get_index() + 2
	_completa = CheckBox.new()
	_completa.text = "Pantalla completa (F11)"
	_completa.toggled.connect(func(si: bool):
		Preferencias.pantalla_completa = si
		Preferencias.guardar(get_tree().root))
	v.add_child(_completa)
	v.move_child(_completa, sitio)
	var fila := HBoxContainer.new()
	var l := Label.new()
	l.text = "Tamaño del texto"
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_child(l)
	_tamano = OptionButton.new()
	for n in Preferencias.NOMBRES:
		_tamano.add_item(n)
	_tamano.item_selected.connect(func(i: int):
		Preferencias.tamano = i
		Preferencias.guardar(get_tree().root))
	fila.add_child(_tamano)
	v.add_child(fila)
	v.move_child(fila, sitio + 1)
	var teclas := Button.new()
	teclas.text = "Ver las teclas"
	teclas.pressed.connect(func():
		UIManager.close_active()
		get_tree().current_scene.get_node("HotkeyLegend").show())
	$Margin/VBox/Buttons.add_child(teclas)
	var tutorial := Button.new()
	tutorial.text = "Repetir el tutorial"
	tutorial.pressed.connect(func(): TutorialManager.repaso_pedido.emit())
	$Margin/VBox/Buttons.add_child(tutorial)
	v.add_child(Copias.boton())
	v.move_child(v.get_child(-1), $Margin/VBox/Buttons.get_index() + 1)


func _sync_volume_sliders() -> void:
	# Re-leer del AudioManager cada vez que abrimos — refleja el valor cargado del save.
	music_slider.set_value_no_signal(_db_to_linear(AudioManager.music_master_volume_db))
	sfx_slider.set_value_no_signal(_db_to_linear(AudioManager.sfx_master_volume_db))
	_ambiente.set_value_no_signal(_db_to_linear(AudioManager.ambient_master_volume_db))
	_ambiente_valor.text = "%d%%" % int(_ambiente.value * 100)
	music_value.text = "%d%%" % int(music_slider.value * 100)
	_completa.set_pressed_no_signal(Preferencias.pantalla_completa)
	_tamano.select(Preferencias.tamano)
	sfx_value.text = "%d%%" % int(sfx_slider.value * 100)


func _refresh_prestige() -> void:
	var bonus_pct: int = int((PrestigeManager.get_coin_multiplier() - 1.0) * 100)
	prestige_info.text = "Estrellas: %d · Extra al vender: +%d%% · Prestigios: %d" % [
		PrestigeManager.stars, bonus_pct, PrestigeManager.prestige_count
	]
	if PrestigeManager.can_prestige():
		var gain: int = PrestigeManager.preview_stars_gain()
		prestige_button.text = "Prestigiar (+%d ★)" % gain
		prestige_button.disabled = false
	else:
		prestige_button.text = "Prestigiar (pide %d de reputación)" % PrestigeManager.PRESTIGE_MIN_REPUTATION
		prestige_button.disabled = true


func _on_prestige_pressed() -> void:
	if not PrestigeManager.can_prestige():
		return
	# ponytail: ConfirmationDialog inline. Sin scene file extra.
	var gain: int = PrestigeManager.preview_stars_gain()
	var dialog := ConfirmationDialog.new()
	dialog.title = "Confirmar Prestigio"
	dialog.dialog_text = (
		"Vas a empezar de cero con:\n" +
		"  • Monedas e inventario\n" +
		"  • Edificios construidos\n" +
		"  • Recetas e investigaciones\n" +
		"  • Patio Natural vuelve a Pequeño\n\n" +
		"Vas a ganar:\n" +
		"  • +%d Estrellas permanentes ✨\n" +
		"  • Total: %d ★ (+%d%% al vender)\n\n" +
		"¿Continuar?"
	) % [gain, PrestigeManager.stars + gain, int((PrestigeManager.stars + gain) * 5.0)]
	dialog.ok_button_text = "Prestigiar"
	dialog.cancel_button_text = "Cancelar"
	add_child(dialog)
	dialog.confirmed.connect(_do_prestige_confirmed.bind(dialog))
	dialog.canceled.connect(dialog.queue_free)
	dialog.popup_centered()


func _do_prestige_confirmed(dialog: Window) -> void:
	dialog.queue_free()
	if PrestigeManager.do_prestige():
		SaveManager.reiniciar()   # como toda partida que empieza: el patio renace al cargar


func _on_music_changed(value: float) -> void:
	music_value.text = "%d%%" % int(value * 100)
	AudioManager.set_music_volume_db(_linear_to_db(value))


func _on_sfx_changed(value: float) -> void:
	sfx_value.text = "%d%%" % int(value * 100)
	AudioManager.set_sfx_volume_db(_linear_to_db(value))
	AudioManager.play_named(&"ui_click")


func _on_save_pressed() -> void:
	SaveManager.save_game()
	status_label.text = "Partida guardada ✓"


func _linear_to_db(linear: float) -> float:
	if linear <= 0.001:
		return -60.0
	return 20.0 * log(linear) / log(10.0)


func _db_to_linear(db: float) -> float:
	return pow(10.0, db / 20.0)
