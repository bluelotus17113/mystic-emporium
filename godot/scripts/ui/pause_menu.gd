extends CanvasLayer
## Menú de pausa flotante. Activado con tecla `ui_pause` (Esc por defecto).
## Detiene la simulación con get_tree().paused = true.

@onready var panel: PanelContainer = $Panel
@onready var run_info: Label = $Panel/Margin/VBox/RunInfo
@onready var resume_button: Button = $Panel/Margin/VBox/ResumeButton
@onready var save_button: Button = $Panel/Margin/VBox/SaveButton
## Ajustes y Compañero bajaron aquí desde la barra de acciones: no son juego,
## son sistema, y la barra necesitaba el sitio.
@onready var settings_button: Button = $Panel/Margin/VBox/SettingsButton
@onready var companion_button: Button = $Panel/Margin/VBox/CompanionButton
@onready var menu_button: Button = $Panel/Margin/VBox/MenuButton
@onready var quit_button: Button = $Panel/Margin/VBox/QuitButton


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	hide()
	resume_button.pressed.connect(resume)
	save_button.pressed.connect(_on_save)
	settings_button.pressed.connect(_on_settings)
	companion_button.pressed.connect(_on_companion)
	menu_button.pressed.connect(_on_main_menu)
	quit_button.pressed.connect(_on_quit)


func _refresh_run_info() -> void:
	run_info.text = "Día %d  ·  %s ⚜  ·  %s ★" % [
		CalendarManager.current_day,
		NumFormat.short(InventoryManager.arcane_coins),
		NumFormat.short(InventoryManager.reputation),
	]


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_pause") and not WindowController.is_compact():
		toggle()


func toggle() -> void:
	if visible:
		resume()
	else:
		pause()


func pause() -> void:
	_refresh_run_info()
	show()
	panel.pivot_offset = panel.size * 0.5
	panel.scale = Vector2.ONE * 1.25
	get_tree().paused = true


func resume() -> void:
	hide()
	get_tree().paused = false


func _on_save() -> void:
	SaveManager.save_game()
	NotificationManager.post("Partida guardada", NotificationManager.Kind.SUCCESS)


## Los dos despausan antes de actuar: el panel de ajustes y el modo compañero
## viven en el árbol pausado, y abrirlos con el juego congelado los deja muertos.
func _on_settings() -> void:
	resume()
	UIManager.toggle(&"settings")


func _on_companion() -> void:
	resume()
	WindowController.toggle_compact_mode()


func _on_main_menu() -> void:
	SaveManager.save_game()
	SaveManager.reiniciar(true)


func _on_quit() -> void:
	SaveManager.save_game()
	get_tree().quit()
