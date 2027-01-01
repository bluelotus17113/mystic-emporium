class_name Charla
extends Node
## Una conversación corta: frases por turnos, cada una en su bocadillo. Las escribe
## Charlas (scripts/data). Hay como mucho una espontánea a la vez, y entre una y otra pasa
## un rato: si hablaran todos no se leería ninguna.

signal fin(entera: bool)

const TURNO: float = 2.3
const ENTRE: int = 16000      ## ms de silencio entre dos espontáneas
const LEJOS: float = 170.0    ## si se separan más que esto, se acabó

static var _libre_en: int = 0

var _gente: Array = []
var _frases: Array = []       ## [quién (índice en _gente), texto]
var _i: int = -1
var _t: float = 0.0
var _encargada: bool = false


## ¿Se puede empezar una espontánea aquí? Solo donde se está mirando.
static func libre(donde: Node2D) -> bool:
	return Time.get_ticks_msec() >= _libre_en and not SiegeManager.is_active() and not Episodio.leyendo \
			and not TutorialManager.active and a_la_vista(donde)


static func a_la_vista(n: Node2D) -> bool:
	return n.is_visible_in_tree() and n.get_viewport_rect().has_point(n.get_global_transform_with_canvas().origin)


## `frases`: textos que se van turnando, o [índice, texto] si no es por orden. `encargada`:
## es parte de una escena; no espera turno y no la corta que se separen.
static func empezar(gente: Array, frases: Array, encargada: bool = false) -> Charla:
	var c := Charla.new()
	c._gente = gente
	for i in frases.size():
		c._frases.append(frases[i] if frases[i] is Array else [i % gente.size(), frases[i]])
	c._encargada = encargada
	_libre_en = Time.get_ticks_msec() + ENTRE + int(c.dura() * 1000.0)
	gente[0].get_tree().current_scene.add_child(c)
	return c


func dura() -> float:
	return _frases.size() * TURNO


func _process(delta: float) -> void:
	_t -= delta
	if not _siguen():
		_acabar(false)
	elif _t <= 0.0:
		_i += 1
		if _i >= _frases.size():
			_acabar(true)
			return
		_t = TURNO
		var quien: Node2D = _gente[_frases[_i][0]]
		if quien is CustomerAI:
			quien._bocadillo(_frases[_i][1], TURNO)
		else:
			globo(quien, _frases[_i][1], -92.0 if quien.is_in_group("protagonist") else -80.0, TURNO)


func _siguen() -> bool:
	if SiegeManager.is_active():
		return false
	for g in _gente:
		if not is_instance_valid(g) or not g.visible or (not _encargada
				and g.global_position.distance_to(_gente[0].global_position) > LEJOS):
			return false
	return true


func _acabar(entera: bool) -> void:
	set_process(false)
	fin.emit(entera)
	queue_free()


## Un bocadillo sobre alguien. Quita el que tuviera.
static func globo(quien: Node2D, texto: String, alto: float, cuanto: float) -> Label:
	if quien.has_meta(&"globo") and is_instance_valid(quien.get_meta(&"globo")):
		quien.get_meta(&"globo").queue_free()
	var b := Label.new()
	b.text = texto
	b.add_theme_stylebox_override(&"normal", UIPalette.marco("chip", 9.0, 3.0))
	b.add_theme_font_size_override(&"font_size", 20)
	b.add_theme_color_override(&"font_color", Color.WHITE)
	b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.z_index = 95
	b.modulate.a = 0.0
	quien.add_child(b)
	quien.set_meta(&"globo", b)
	b.reset_size()
	b.position = Vector2(-b.size.x * 0.5, alto)
	var tw := b.create_tween()
	tw.tween_property(b, "modulate:a", 1.0, 0.2)
	tw.tween_interval(maxf(0.1, cuanto - 0.4))
	tw.tween_property(b, "modulate:a", 0.0, 0.2)
	tw.tween_callback(b.queue_free)
	return b
