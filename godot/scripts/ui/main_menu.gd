extends Control
## Menú principal: la villa de fondo, el rótulo y los botones.

const MAIN_GAME_SCENE: String = "res://scenes/world/main_game.tscn"


func _ready() -> void:
	SaveManager.mark_world_ready(false)
	var fondo := TextureRect.new()
	fondo.texture = load("res://art/sprites/tiles/city_plot.png")
	fondo.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	fondo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	fondo.modulate = Color(0.42, 0.36, 0.62)   # de noche, para que mande el rótulo
	fondo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fondo)
	var centro := CenterContainer.new()
	centro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(centro)
	var caja := PanelContainer.new()
	caja.add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 60.0, 44.0))
	centro.add_child(caja)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 14)
	caja.add_child(v)
	var titulo := Label.new()
	titulo.text = "Mystic Emporium"
	UIPalette.fuente(titulo, 3)
	titulo.add_theme_color_override(&"font_color", UIPalette.GOLD)
	v.add_child(titulo)
	var meta: Dictionary = SaveManager.get_slot_metadata(SaveManager.current_slot)
	var info := IslaPanel._rotulo("Una tienda, una maga y una villa por despertar")
	if meta.get("exists", false):
		info.text = "Día %d · %s monedas · %s" % [int(meta.day), NumFormat.short(int(meta.coins)), Copias.hace(int(meta.timestamp))]
	info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	info.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
	v.add_child(info)
	v.add_child(Control.new())
	if SaveManager.has_save():
		v.add_child(_grande("Continuar", _entrar))
	v.add_child(_grande("Nueva partida", _on_new_game))
	if not SaveManager.copias().is_empty():
		var c: Button = Copias.boton()
		UIPalette.fuente(c)
		c.custom_minimum_size.y = 60
		v.add_child(c)
	if OS.is_debug_build():   # en la versión para publicar no sale
		v.add_child(_grande("Modo prueba", func():
			SaveManager.modo_prueba()
			_entrar()))
	v.add_child(_grande("Salir", get_tree().quit))


func _grande(texto: String, al_pulsar: Callable) -> Button:
	var b: Button = IslaPanel._boton(texto, al_pulsar)
	b.custom_minimum_size = Vector2(420, 60)
	return b


## game_bootstrap carga la partida si la hay y, si no, empieza el tutorial.
func _entrar() -> void:
	get_tree().change_scene_to_file(MAIN_GAME_SCENE)


func _on_new_game() -> void:
	if not SaveManager.has_save():
		_entrar()
		return
	var dialog := ConfirmationDialog.new()
	dialog.title = "Nueva partida"
	dialog.dialog_text = "Empezarás de cero. De la partida de ahora queda una copia,\npor si quieres volver a ella."
	dialog.ok_button_text = "Empezar de cero"
	dialog.cancel_button_text = "Cancelar"
	add_child(dialog)
	dialog.confirmed.connect(func():
		SaveManager.delete_save()
		_entrar())
	dialog.canceled.connect(dialog.queue_free)
	dialog.popup_centered()
