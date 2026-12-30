extends CanvasLayer
## La maga explicando lo que toca: retrato, una frase y un botón que lleva allí. Vive a la
## izquierda, donde luego va el objetivo, y se aparta con un panel abierto o en obra. En
## los capítulos 3 y 4 dice la suya una vez y se quita con «Vale».
## También es el repaso de Ajustes: las mismas frases, para pasarlas a mano.

const SITIO := Vector2(24, 78)

var _caja: Bocadillo
var _paso: Label
var _titulo: Label
var _pista: Label
var _boton: Button
var _vale: Button
var _saltar: Button
var _base: String = ""
var _repaso: int = -1        ## página del repaso; -1 = no se está repasando
var _hay_paso: bool = false


func _ready() -> void:
	layer = 8   # por encima del resalte (Foco)
	_caja = Bocadillo.new()
	_caja.position = SITIO
	add_child(_caja)
	var v: VBoxContainer = _caja.dentro
	var cab := HBoxContainer.new()
	v.add_child(cab)
	v.move_child(cab, 0)
	_titulo = IslaPanel._rotulo("")
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cab.add_child(_titulo)
	_paso = IslaPanel._rotulo("")
	_paso.add_theme_color_override(&"font_color", UIPalette.TEXT_OFF)
	cab.add_child(_paso)
	_pista = IslaPanel._rotulo("")
	_pista.add_theme_color_override(&"font_color", UIPalette.OK)
	v.add_child(_pista)
	var fila := HBoxContainer.new()
	fila.add_theme_constant_override(&"separation", 8)
	v.add_child(fila)
	_boton = IslaPanel._boton("", _al_boton)
	_boton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_boton.add_to_group("foco_tarjeta")
	fila.add_child(_boton)
	_vale = IslaPanel._boton("Vale", _al_vale)
	fila.add_child(_vale)
	_saltar = IslaPanel._boton("Saltar", TutorialManager.skip)
	fila.add_child(_saltar)
	TutorialManager.step_started.connect(_on_step_started)
	TutorialManager.step_progress.connect(func(n: int, de: int): _pista.text = "%s: %d/%d" % [_base, n, de])
	TutorialManager.tutorial_finished.connect(_on_finished)
	TutorialManager.repaso_pedido.connect(repasar)
	_caja.hide()
	TutorialManager.emit_current_step()


func _process(_delta: float) -> void:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	_caja.visible = (_hay_paso or _repaso >= 0) and UIManager.get_active_panel_name() == &"" \
			and not BuildManager.is_active() and not SiegeManager.is_active() and not (cam != null and cam.exterior) \
			and not TutorialManager.en_escena and get_tree().get_first_node_in_group("escena") == null
	TutorialManager.hablando = _caja.visible


func _on_step_started(n: int) -> void:
	_hay_paso = true
	if _repaso < 0:
		_pintar(TutorialManager.PASOS[n])


func _pintar(p: Dictionary) -> void:
	var suyos: Array = TutorialManager.PASOS.filter(func(x): return x.cap == p.cap)
	_paso.text = "%d/%d" % [suyos.find(p) + 1, suyos.size()]
	_paso.tooltip_text = "Capítulo %d: %s" % [p.cap + 1, TutorialManager.CAPITULOS[p.cap]]
	_titulo.text = p.titulo
	_base = p.get("pista", "")
	_pista.text = "%s: %d/%d" % [_base, mini(InventoryManager.items.get(&"hierba_lunar", 0), TutorialManager.HIERBAS), TutorialManager.HIERBAS]
	_pista.visible = _base != "" and _repaso < 0
	var repasa: bool = _repaso >= 0
	_boton.text = "Siguiente" if repasa and _repaso < TutorialManager.PASOS.size() - 1 else "Ver el comienzo" if repasa else p.boton
	_vale.text = "Anterior" if repasa else "Vale"
	_vale.visible = repasa and _repaso > 0 or not repasa and TutorialManager.en_guia()
	_saltar.text = "Cerrar" if repasa else "Saltar"
	_caja.di(p.texto, p.gesto)
	_caja.modulate.a = 0.0
	await get_tree().process_frame   # el texto partido no sabe su alto hasta tener ancho
	_caja.reset_size()
	create_tween().tween_property(_caja, "modulate:a", 1.0, 0.25)


func _al_boton() -> void:
	if _repaso < 0:
		_hay_paso = TutorialManager.active   # en los capítulos 3 y 4, con ir basta
		TutorialManager.ir()
	elif _repaso < TutorialManager.PASOS.size() - 1:
		_repaso += 1
		_pagina()
	else:
		_cerrar_repaso()
		Intro.poner(get_tree())


func _al_vale() -> void:
	if _repaso < 0:
		_hay_paso = false
	else:
		_repaso -= 1
		_pintar(TutorialManager.PASOS[_repaso])


func repasar() -> void:
	UIManager.close_active()
	_repaso = 0
	if _saltar.pressed.is_connected(TutorialManager.skip):
		_saltar.pressed.disconnect(TutorialManager.skip)
		_saltar.pressed.connect(_cerrar_repaso)
	_pagina()


## Pasa a la página del repaso, con su escena delante si abre capítulo.
func _pagina() -> void:
	var p: Dictionary = TutorialManager.PASOS[_repaso]
	_pintar(p)
	if p.has("escena"):
		Escena.poner(get_tree(), p.escena)


func _cerrar_repaso() -> void:
	_repaso = -1
	_saltar.pressed.disconnect(_cerrar_repaso)
	_saltar.pressed.connect(TutorialManager.skip)
	if _hay_paso:   # había un paso a medias: sigue ahí
		_pintar(TutorialManager.paso())


func _on_finished() -> void:
	_hay_paso = false
	var p: Dictionary = VillaManager.siguiente()
	if SaveManager.es_diagnostico() or not TutorialManager.saltado or p.is_empty():   # si no, lo cuenta en su escena
		return
	Tarjeta.mostrar(get_parent().get_node_or_null("UICanvas"), "Ahora mandas tú", [
		"Arriba a la izquierda verás siempre lo siguiente que conviene hacer. Y debajo, lo que falta para arreglar la villa, empezando por %s." % p.nombre.to_lower()],
		"", Callable(), Bocadillo.ALEGRE)
