extends CanvasLayer
## La tarjeta del tutorial: qué toca, cuánto falta y un botón que lleva allí. Vive a la
## izquierda, donde luego va el objetivo, y se aparta mientras hay un panel abierto.

const BOTON: Array = ["Empezar", "Elegir caldero", "Ir al patio", "Ver el patio", "Ir al caldero", "Ir al mostrador"]

var _panel: PanelContainer
var _paso: Label
var _titulo: Label
var _texto: Label
var _pista: Label
var _boton: Button
var _base: String = ""


func _ready() -> void:
	_panel = PanelContainer.new()
	_panel.position = Vector2(24, 78)
	_panel.custom_minimum_size.x = Objetivo.ANCHO
	_panel.add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	add_child(_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 10)
	_panel.add_child(v)
	var cab := HBoxContainer.new()
	v.add_child(cab)
	_titulo = IslaPanel._rotulo("")
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cab.add_child(_titulo)
	_paso = IslaPanel._rotulo("")
	_paso.add_theme_color_override(&"font_color", UIPalette.TEXT_OFF)
	cab.add_child(_paso)
	_texto = MesaMezcla._texto("", UIPalette.TEXT)
	_texto.add_theme_font_size_override(&"font_size", 22)
	v.add_child(_texto)
	_pista = IslaPanel._rotulo("")
	_pista.add_theme_color_override(&"font_color", UIPalette.OK)
	v.add_child(_pista)
	var fila := HBoxContainer.new()
	fila.add_theme_constant_override(&"separation", 8)
	v.add_child(fila)
	_boton = IslaPanel._boton("", TutorialManager.ir)
	_boton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_child(_boton)
	fila.add_child(IslaPanel._boton("Saltar", TutorialManager.skip))
	TutorialManager.step_started.connect(_on_step_started)
	TutorialManager.step_progress.connect(func(n: int, de: int): _pista.text = "%s: %d/%d" % [_base, n, de])
	TutorialManager.tutorial_finished.connect(_on_finished)
	hide()
	TutorialManager.emit_current_step()


func _process(_delta: float) -> void:
	_panel.visible = UIManager.get_active_panel_name() == &"" and not BuildManager.is_active()


func _on_step_started(paso: int, titulo: String, texto: String, pista: String) -> void:
	_paso.text = "%d/%d" % [paso, TutorialManager.TOTAL_STEPS - 1] if paso > 0 else ""
	_titulo.text = titulo
	_texto.text = texto
	_base = pista
	_pista.text = pista
	_pista.visible = pista != ""
	_boton.text = BOTON[paso]
	show()
	_panel.modulate.a = 0.0
	await get_tree().process_frame   # el texto partido no sabe su alto hasta tener ancho
	_panel.reset_size()
	create_tween().tween_property(_panel, "modulate:a", 1.0, 0.3)


func _on_finished() -> void:
	hide()
	if TutorialManager.current_step == TutorialManager.Step.DONE and not SaveManager.es_diagnostico():
		Tarjeta.mostrar(get_parent().get_node_or_null("UICanvas"), "Tienda abierta", [
			"A partir de aquí mandas tú. Arriba a la izquierda verás siempre lo siguiente que conviene hacer: un clic te lleva."])
