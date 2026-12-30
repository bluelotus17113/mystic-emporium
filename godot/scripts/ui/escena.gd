class_name Escena
extends CanvasLayer
## Una escena de novela visual: la maga en grande, su frase letra a letra y, a veces, dos
## respuestas que solo cambian lo que ella contesta. Un clic completa la frase y otro
## pasa a la siguiente; Esc o «Saltar», fuera. No para el juego: si se queda abierta sin
## nadie delante, la tienda sigue. Los dibujos salen de tools/personajes/maga_anime.py.

signal fin

enum { DEDO, LIBRO, POCION }   ## filas de cuerpo.png

const PUNTO: float = 3.0
const TAM := Vector2(260, 308)
const CARA := Rect2(84, 98, 88, 76)      ## el CARA de maga_anime.py
const SUELO: float = 108.0               ## lo que sube la maga desde el borde de abajo
const ALTO_CAJA: float = 234.0           ## más alta le taparía las manos
const LETRAS: float = 42.0               ## por segundo

## Cada frase: gesto (Bocadillo), pose, texto y, si pregunta, [respuesta, gesto, réplica].
const GUIONES: Dictionary = {
	&"llegada": [
		[Bocadillo.SORPRESA, LIBRO, "¡Uy! ¿Llevas ahí mucho rato? Con tanto polvo no te había visto."],
		[Bocadillo.NORMAL, LIBRO, "Este emporio fue el mejor de la villa. Luego se apagó la última luz y se fueron todos."],
		[Bocadillo.ORGULLO, DEDO, "Pues se acabó. Hoy volvemos a abrir."],
		[Bocadillo.PIENSA, DEDO, "Oye, ¿tú has preparado una poción alguna vez?", [
			["Nunca", Bocadillo.ALEGRE, "¡Mejor! Así no tengo que quitarte malas costumbres."],
			["Una vez explotó", Bocadillo.RUBOR, "Eh… a mí también. Eso queda entre nosotros."]]],
		[Bocadillo.ALEGRE, POCION, "Yo te enseño, que es más fácil de lo que parece. Lo primero, ¡un caldero!"],
	],
	&"mostrador": [
		[Bocadillo.SORPRESA, DEDO, "¡Un duende! ¡En nuestro huerto!"],
		[Bocadillo.PIENSA, LIBRO, "Dice que de las hierbas ya se ocupa él. Que yo las riego fatal."],
		[Bocadillo.RUBOR, LIBRO, "…Un poco de razón tiene."],
		[Bocadillo.ALEGRE, POCION, "Nosotros, al caldero. Tu primera poción va a ser Polvo Lunar."],
	],
	&"crecer": [
		[Bocadillo.ALEGRE, POCION, "¡Nuestra primera venta! ¿Has visto con qué cara se ha ido?"],
		[Bocadillo.NORMAL, DEDO, "¿Y tú? ¿Cómo te has quedado?", [
			["Con ganas de más", Bocadillo.ORGULLO, "Sabía yo que esto se te iba a dar bien."],
			["Necesito un respiro", Bocadillo.NORMAL, "Sin prisa. Aquí nadie nos corre: la tienda espera."]]],
		[Bocadillo.PIENSA, LIBRO, "Con lo que ganemos pondremos una biblioteca. Ahí se aprende todo lo demás."],
	],
	&"villa": [
		[Bocadillo.ORGULLO, LIBRO, "Primer libro terminado. Y sin quemar nada."],
		[Bocadillo.NORMAL, DEDO, "Lo que falta ahora es sitio: con más patio caben más parcelas."],
		[Bocadillo.PIENSA, LIBRO, "Y luego quiero enseñarte algo, ahí fuera, en la villa."],
	],
	&"final": [
		[Bocadillo.PIENSA, LIBRO, "De pequeña me dormía oyendo esa fuente."],
		[Bocadillo.NORMAL, DEDO, "Ahora mandas tú. Arriba a la izquierda verás siempre lo siguiente que conviene hacer."],
		[Bocadillo.ALEGRE, DEDO, "Y debajo, lo que falta para arreglar la villa. Yo empezaría por %s."],
		[Bocadillo.RUBOR, POCION, "Y… gracias por quedarte."],
	],
}

var _guion: Array = []
var _n: int = -1
var _frase: Array = []
var _cuerpo: AtlasTexture
var _cara: AtlasTexture
var _maga: Control
var _velo: ColorRect
var _caja: PanelContainer
var _texto: Label
var _opciones: HBoxContainer
var _sigue: Label
var _letras: float = 0.0
var _t: float = 0.0
var _parpadeo: float = 2.0
var _bajada: float = 0.0       ## lo que le falta por asomar
var _acabada: bool = false


## Una a la vez; null si ya hay otra. `dato` entra en el %s de la frase que lo lleve.
static func poner(arbol: SceneTree, cual: StringName, dato: String = "") -> Escena:
	if arbol.get_first_node_in_group("escena") != null:
		return null
	var e := Escena.new()
	e._guion = GUIONES[cual].map(func(f): return [f[0], f[1], f[2] % dato if "%s" in f[2] else f[2]] + f.slice(3))
	arbol.current_scene.add_child(e)
	return e


func _ready() -> void:
	add_to_group("escena")
	layer = 21
	UIManager.close_active()
	WindowController.mode_changed.connect(func(_c): _salir())   # en la franja no cabe
	_velo = ColorRect.new()
	_velo.color = Color(UIPalette.INK, 0.6)
	_velo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_velo.gui_input.connect(_al_pulsar)
	add_child(_velo)

	_maga = Control.new()
	_maga.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_velo.add_child(_maga)
	_cuerpo = _trozo("cuerpo", Rect2(Vector2.ZERO, TAM))
	_cara = _trozo("cara", CARA)

	_caja = PanelContainer.new()
	_caja.add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 42.0, 36.0))
	_caja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caja.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_caja.offset_left = 78
	_caja.offset_right = -78
	_caja.offset_bottom = -30
	_caja.offset_top = -30 - ALTO_CAJA
	_velo.add_child(_caja)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override(&"separation", 18)
	_caja.add_child(v)
	_texto = MesaMezcla._texto("", UIPalette.TEXT)
	_texto.add_theme_font_size_override(&"font_size", 38)
	_texto.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING   # que no salten de línea al salir
	v.add_child(_texto)
	_opciones = HBoxContainer.new()
	_opciones.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_opciones.add_theme_constant_override(&"separation", 18)
	v.add_child(_opciones)

	var placa := PanelContainer.new()
	placa.add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 24.0, 6.0))
	placa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	placa.add_child(IslaPanel._rotulo("La maga"))
	_velo.add_child(placa)
	placa.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	placa.grow_vertical = Control.GROW_DIRECTION_BEGIN
	placa.offset_left = 114
	placa.offset_bottom = -30 - ALTO_CAJA + 21
	placa.offset_top = placa.offset_bottom

	_sigue = IslaPanel._rotulo("Sigue")
	_velo.add_child(_sigue)
	_sigue.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	_sigue.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_sigue.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_sigue.offset_right = -120
	_sigue.offset_bottom = -51

	var saltar := IslaPanel._boton("Saltar", _salir)
	saltar.add_to_group("escena_saltar")
	_velo.add_child(saltar)
	saltar.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 32)

	_velo.modulate.a = 0.0
	_bajada = 60.0
	var tw := create_tween().set_parallel()
	tw.tween_property(_velo, "modulate:a", 1.0, 0.35)
	tw.tween_property(self, "_bajada", 0.0, 0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_pasar()


func _trozo(cual: String, r: Rect2) -> AtlasTexture:
	var a := AtlasTexture.new()
	a.atlas = load("res://art/sprites/ui/maga/%s.png" % cual)
	a.region = Rect2(Vector2.ZERO, r.size)
	var t := TextureRect.new()
	t.texture = a
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.position = r.position * PUNTO
	t.size = r.size * PUNTO
	_maga.add_child(t)
	return a


## Otra frase: `f` es [gesto, pose, texto, respuestas?].
func _di(f: Array) -> void:
	var otra: bool = _frase.is_empty() or _frase[0] != f[0] or _frase[1] != f[1]
	_frase = f
	_texto.text = f[2]
	_texto.visible_characters = 0
	_letras = 0.0
	for b in _opciones.get_children():
		b.queue_free()
	if otra and _n > 0:   # al cambiar de gesto da un saltito
		_bajada = -12.0
		create_tween().tween_property(self, "_bajada", 0.0, 0.3).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


func _hablando() -> bool:
	return _texto.visible_characters < _texto.text.length()


func _pregunta() -> bool:
	return _frase.size() > 3


func _acabar_frase() -> void:
	_texto.visible_characters = _texto.text.length()
	if not _pregunta():
		return
	for o in _frase[3]:
		var b := IslaPanel._boton(o[0], _responder.bind(o))
		b.add_to_group("escena_respuesta")
		_opciones.add_child(b)


func _responder(o: Array) -> void:
	AudioManager.play_named(&"ui_click")
	_di([o[1], _frase[1], o[2]])


func _pasar() -> void:
	if _acabada:
		return
	if _n >= 0 and _hablando():
		_acabar_frase()
	elif _n >= 0 and _pregunta():
		pass   # hay que contestar (o saltar)
	elif _n + 1 < _guion.size():
		_n += 1
		_di(_guion[_n])
	else:
		_salir()


func _al_pulsar(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_pasar()


## Las teclas no llegan al juego: Esc sale; espacio o Intro, adelante; 1 y 2 contestan.
func _input(e: InputEvent) -> void:
	if not e is InputEventKey or _acabada:
		return
	get_viewport().set_input_as_handled()
	if not e.pressed or e.echo:
		return
	match e.keycode:
		KEY_ESCAPE:
			_salir()
		KEY_SPACE, KEY_ENTER, KEY_KP_ENTER:
			_pasar()
		KEY_1, KEY_2:
			if _pregunta() and not _hablando():
				_responder(_frase[3][e.keycode - KEY_1])


func _process(delta: float) -> void:
	_t += delta
	if _hablando():
		var antes: int = _texto.visible_characters
		_letras += delta * LETRAS
		_texto.visible_characters = mini(int(_letras), _texto.text.length())
		if _texto.visible_characters / 4 != antes / 4:
			AudioManager.play_tono(&"ui_hover", randf_range(1.25, 1.5), -8.0)
		if not _hablando():
			_acabar_frase()
	_parpadeo -= delta
	if _parpadeo < -0.13:
		_parpadeo = randf_range(1.8, 4.5)
	var fila: int = int(_hablando() and int(_t * 9.0) % 2 == 0) + 2 * int(_parpadeo < 0.0)
	_cara.region.position = Vector2(_frase[0], fila) * CARA.size
	# El pelo va y viene; ella respira medio compás después.
	_cuerpo.region.position = Vector2(1.0 + roundf(sin(_t * 1.7)), _frase[1]) * TAM
	var sitio := Vector2((_velo.size.x - TAM.x * PUNTO) * 0.5, _velo.size.y - SUELO - TAM.y * PUNTO)
	_maga.position = (sitio / PUNTO).round() * PUNTO + Vector2(0, PUNTO * roundf(_bajada / PUNTO + 0.5 + 0.5 * sin(_t * 1.7 - 0.8)))
	_sigue.visible = not _hablando() and not _pregunta()
	_sigue.modulate.a = 0.55 + 0.45 * sin(_t * 4.0)


func _salir() -> void:
	if _acabada:
		return
	_acabada = true
	_velo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tw := create_tween()
	tw.tween_property(_velo, "modulate:a", 0.0, 0.3)
	tw.tween_callback(func():
		remove_from_group("escena")
		fin.emit()
		queue_free())
