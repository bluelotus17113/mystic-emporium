class_name ToqueMagico
extends VBoxContainer
## El toque: un gesto corto mientras se fabrica algo, distinto en cada estación (ver
## Gestos). Es opcional; sin él, o fallándolo, sale normal. Tres notas de 0 a 2: con 3
## en total sale buena, con 5 perfecta.

signal jugando(si: bool)

const VERBO: Dictionary = {
	GameEnums.StationType.CAULDRON: "Remover", GameEnums.StationType.MYSTIC_FORGE: "Martillar",
	GameEnums.StationType.ENCHANTING_TABLE: "Encantar", GameEnums.StationType.SCRIBE_DESK: "Trazar",
	GameEnums.StationType.SUMMONING_CIRCLE: "Invocar", GameEnums.StationType.ASTRO_OBSERVATORY: "Enfocar",
}
const PUNTO: float = 3.0
const TAM := Vector2(170, 52)   ## el gesto (46) y debajo sus tres notas

var gesto: Gestos.Gesto = null
var _estacion: Workstation = null
var _boton: Button
var _ayuda: Label
var _area: Control


func _ready() -> void:
	add_theme_constant_override(&"separation", 4)
	_boton = Button.new()
	_boton.focus_mode = Control.FOCUS_NONE
	_boton.custom_minimum_size.y = 42
	UIPalette.fuente(_boton)
	_boton.pressed.connect(empezar)
	_boton.add_to_group("foco_toque")
	add_child(_boton)
	_ayuda = MesaMezcla._texto("", UIPalette.GOLD)
	_ayuda.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_ayuda)
	_area = Control.new()
	_area.custom_minimum_size = TAM * PUNTO
	_area.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_area.draw.connect(_pintar)
	_area.gui_input.connect(_en_area)
	add_child(_area)
	_ver_gesto(false)


func _ver_gesto(si: bool) -> void:
	_boton.visible = not si
	_ayuda.visible = si
	_area.visible = si
	jugando.emit(si)


## Listo cuando esa estación está haciendo algo que aún no tiene su toque. El botón
## no se quita entre una cosa y otra: el panel daría saltos.
func mirar(e: Workstation) -> void:
	if _estacion != e:
		soltar()
		_estacion = e
	visible = is_instance_valid(e) and VERBO.has(e.station_type)
	if visible:
		_boton.disabled = e.is_ready_to_work() or e.tocado
		_boton.text = VERBO[e.station_type]
		_boton.tooltip_text = "Un gesto corto y opcional.\nUna buena se paga un 25% más y una perfecta, un 60%."


func soltar() -> void:
	if is_instance_valid(_estacion):
		_estacion.en_toque = false
	gesto = null
	if _area != null:
		_ver_gesto(false)


func empezar() -> void:
	if not is_instance_valid(_estacion) or _boton.disabled or gesto != null:
		return
	gesto = Gestos.para(_estacion.station_type)
	gesto.nota.connect(_al_anotar)
	_estacion.en_toque = true
	get_tree().call_group("protagonist", "acudir", _estacion)
	_ayuda.text = gesto.ayuda
	_ver_gesto(true)


func _al_anotar(saca: int) -> void:
	if saca > 0:
		_estacion.golpecito(false)
		AudioManager.play_tono(gesto.sonido, gesto.tono * (1.0 if saca == 2 else 0.94))
	else:
		AudioManager.play_tono(&"toque_fallo")


func _terminar() -> void:
	var suma: int = gesto.suma()
	var sale: int = 2 if suma >= 5 else (1 if suma >= 3 else 0)
	_estacion.dar_toque(sale)
	if sale > 0:
		AudioManager.play_tono([&"", &"toque_buena", &"toque_perfecta"][sale])
	FloatingText.spawn(_estacion, ["Normal", "¡Buena!", "¡Perfecta!"][sale],
		[UIPalette.TEXT_DIM, UIPalette.OK, UIPalette.GOLD][sale])
	soltar()
	mirar(_estacion)


func _process(delta: float) -> void:
	if not get_parent().is_visible_in_tree():
		return
	mirar(_estacion)
	if gesto == null:
		return
	if not is_instance_valid(_estacion) or not _estacion.en_toque:   # se acabó el tiempo
		soltar()
		return
	if gesto.hecho():
		_terminar()
		return
	gesto.avanza(minf(delta, 0.05))
	_area.queue_redraw()


func _en_area(e: InputEvent) -> void:
	if gesto == null:
		return
	if e is InputEventMouse:
		gesto.mueve(e.position / PUNTO)
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		gesto.pulsa(e.pressed, false)
		_area.accept_event()


## Con el gesto en marcha, Espacio y 1-4 son suyos y no cambian de sala.
func _input(event: InputEvent) -> void:
	if not event is InputEventKey or event.echo or not is_visible_in_tree() or get_viewport().gui_get_focus_owner() is LineEdit:
		return
	if event.keycode == KEY_SPACE:
		if gesto != null:
			gesto.pulsa(event.pressed, true)
		elif event.pressed and not _boton.disabled:
			empezar()
		else:
			return
		get_viewport().set_input_as_handled()
	elif gesto != null and event.keycode >= KEY_1 and event.keycode <= KEY_4:
		if event.pressed:
			gesto.elige(event.keycode - KEY_1)
		get_viewport().set_input_as_handled()


## Todo en puntos de 3 unidades, como el resto de la interfaz.
func _pintar() -> void:
	if gesto == null:
		return
	var caja := func(x: float, y: float, an: float, al: float, c: Color) -> void:
		_area.draw_rect(Rect2(Vector2(roundf(x), roundf(y)) * PUNTO, Vector2(roundf(an), roundf(al)) * PUNTO), c)
	caja.call(0, 0, TAM.x, 46, UIPalette.SURFACE_LO)
	gesto.pinta(caja)
	for i in 3:
		var c: Color = UIPalette.SURFACE_HI
		if i < gesto.puntos.size():
			c = [UIPalette.BAD, UIPalette.OK, UIPalette.GOLD][gesto.puntos[i]]
		caja.call(TAM.x * 0.5 - 14 + i * 10, 48, 8, 3, c)
