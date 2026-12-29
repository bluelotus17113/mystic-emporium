class_name ToqueMagico
extends HBoxContainer
## El toque: tres golpes a tiempo mientras se fabrica algo. Es opcional; sin él, o
## fallándolo, sale normal. Verde suma 1 y oro suma 2: con 3 sale buena, con 5 perfecta.

const VERBO: Dictionary = {
	GameEnums.StationType.CAULDRON: "Remover", GameEnums.StationType.MYSTIC_FORGE: "Martillar",
	GameEnums.StationType.ENCHANTING_TABLE: "Encantar", GameEnums.StationType.SCRIBE_DESK: "Trazar",
	GameEnums.StationType.SUMMONING_CIRCLE: "Invocar", GameEnums.StationType.ASTRO_OBSERVATORY: "Enfocar",
}
const GOLPES: int = 3
const VERDE: float = 0.13   ## media anchura de cada franja, sobre 1
const ORO: float = 0.045
const VUELTA: float = 1.15  ## segundos de lado a lado

var _estacion: Workstation = null
var _boton: Button
var _barra: Control
var _puntos: Array[int] = []
var _meta: float = 0.5
var _t: float = 0.0


func _ready() -> void:
	add_theme_constant_override(&"separation", 8)
	_barra = Control.new()
	_barra.custom_minimum_size = Vector2(0, 42)
	_barra.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_barra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_barra.draw.connect(_pintar)
	add_child(_barra)
	_boton = Button.new()
	_boton.focus_mode = Control.FOCUS_NONE
	_boton.custom_minimum_size = Vector2(170, 42)
	UIPalette.fuente(_boton)
	_boton.pressed.connect(pulsar)
	add_child(_boton)


## Listo cuando esa estación está haciendo algo que aún no tiene su toque. La barra
## no se quita entre una cosa y otra: el panel daría saltos.
func mirar(e: Workstation) -> void:
	if _estacion != e:
		soltar()
		_estacion = e
	visible = is_instance_valid(e) and VERBO.has(e.station_type)
	if visible:
		_boton.disabled = e.is_ready_to_work() or e.tocado
		_boton.text = VERBO[e.station_type] if not e.en_toque else "¡Ahora!"
		_boton.tooltip_text = "Pulsa cuando la aguja pase por el centro, tres veces.\nUna buena se paga un 25% más y una perfecta, un 60%."


func soltar() -> void:
	if is_instance_valid(_estacion):
		_estacion.en_toque = false
	_puntos.clear()


func aguja() -> float:
	return pingpong(_t / VUELTA, 1.0)


func pulsar() -> void:
	if not is_instance_valid(_estacion) or _boton.disabled:
		return
	if not _estacion.en_toque:
		_estacion.en_toque = true
		_puntos.clear()
		_t = 0.0
		_nueva_meta()
		mirar(_estacion)
		return
	var d: float = absf(aguja() - _meta)
	var saca: int = 2 if d <= ORO else (1 if d <= VERDE else 0)
	_puntos.append(saca)
	AudioManager.play_beep([260.0, 660.0, 990.0][saca] + 60.0 * _puntos.size(), 0.10, -14.0)
	if saca > 0:
		_estacion.golpecito()
	_nueva_meta()
	if _puntos.size() < GOLPES:
		return
	var suma: int = _puntos.reduce(func(a, b): return a + b, 0)
	var sale: int = 2 if suma >= 5 else (1 if suma >= 3 else 0)
	_estacion.dar_toque(sale)
	FloatingText.spawn(_estacion, ["Normal", "¡Buena!", "¡Perfecta!"][sale],
		[UIPalette.TEXT_DIM, UIPalette.OK, UIPalette.GOLD][sale])
	mirar(_estacion)


func _nueva_meta() -> void:
	_meta = randf_range(0.2, 0.8)


func _process(delta: float) -> void:
	if not get_parent().is_visible_in_tree():
		return
	mirar(_estacion)
	if is_instance_valid(_estacion) and _estacion.en_toque:
		_t += delta
	_barra.queue_redraw()


func _unhandled_key_input(event: InputEvent) -> void:
	if is_visible_in_tree() and event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_SPACE:
		pulsar()
		get_viewport().set_input_as_handled()


## Todo en puntos de 3 unidades, como el resto de la interfaz.
func _pintar() -> void:
	var w: float = floorf(_barra.size.x / 3.0)
	var caja := func(x: float, y: float, an: float, al: float, c: Color) -> void:
		_barra.draw_rect(Rect2(Vector2(roundf(x), y) * 3.0, Vector2(roundf(an), al) * 3.0), c)
	caja.call(0, 1, w, 8, UIPalette.INK)
	caja.call(1, 2, w - 2, 6, UIPalette.SURFACE_LO)
	var activo: bool = is_instance_valid(_estacion) and _estacion.en_toque
	if activo:
		var u: float = w - 2.0
		caja.call(1 + (_meta - VERDE) * u, 2, VERDE * 2.0 * u, 6, UIPalette.OK.darkened(0.35))
		caja.call(1 + (_meta - ORO) * u, 2, ORO * 2.0 * u, 6, UIPalette.GOLD)
		var x: float = 1 + aguja() * (u - 1.0)
		caja.call(x - 1, 0, 3, 10, UIPalette.INK)
		caja.call(x, 1, 1, 8, UIPalette.TEXT)
	for i in GOLPES:
		var c: Color = UIPalette.SURFACE_HI
		if i < _puntos.size():
			c = [UIPalette.BAD, UIPalette.OK, UIPalette.GOLD][_puntos[i]]
		caja.call(1 + i * 6, 11, 4, 2, c)
