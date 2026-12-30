class_name Pesca
extends Node2D
## Pescar en el estanque. Clic en el agua: la maga va a la orilla y lanza. Cuando
## pica sale una exclamación; clic otra vez y sube algo. Si no, se escapa y ya
## está: no cuesta nada. Tras varios despistes recoge sola la caña.

enum Fase { NADA, YENDO, ESPERA, PICA }

const ESPERA_MIN: float = 5.0
const ESPERA_MAX: float = 11.0
const VENTANA: float = 1.8
const DESPISTES_MAX: int = 4
const CERCA: float = 500.0   ## más lejos que esto llega con un destello
## [recurso, peso, cuándo pesa más, por cuánto]
const BOTIN: Array = [
	[GameEnums.ResourceType.ARCANE_WATER, 34, "", 1],
	[GameEnums.ResourceType.SPIRIT_ESSENCE, 22, "", 1],
	[GameEnums.ResourceType.MOON_DUST, 14, "noche", 3],
	[GameEnums.ResourceType.AMETHYST_FRAGMENT, 10, "", 1],
	[GameEnums.ResourceType.ABYSSAL_SALT, 5, "", 1],
	[GameEnums.ResourceType.STAR_ASH, 1, "noche", 3],
	[GameEnums.ResourceType.ETERNAL_FROST, 1, "invierno", 5],
	[-1, 9, "", 1],   # una bota vieja con unas monedas dentro
]

var fase: Fase = Fase.NADA
var _maga: ProtagonistAI = null
var _corcho: Vector2 = Vector2.ZERO
var _reloj: float = 0.0
var _despistes: int = 0


func _ready() -> void:
	z_index = 2
	add_to_group("natural_visual")
	add_to_group("pesca")


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		return
	if not is_visible_in_tree() or not Estanque.es_agua(get_global_mouse_position()):
		return
	if tocar(get_global_mouse_position()):
		get_viewport().set_input_as_handled()


## Un clic en el agua: empezar, o recoger si está picando. Si la maga está lejos,
## llega a la orilla de `cerca_de`; si no, a la que le pilla de camino.
func tocar(cerca_de: Vector2 = Vector2.INF) -> bool:
	match fase:
		Fase.NADA:
			return _empezar(cerca_de)
		Fase.PICA:
			_sacar()
	return true


func _empezar(cerca_de: Vector2) -> bool:
	_maga = get_tree().get_first_node_in_group("protagonist") as ProtagonistAI
	if _maga == null or _maga.is_downed() or _maga.ocupada() or SiegeManager.is_active():
		return false
	var orilla: Vector2 = Estanque.orilla(_maga.global_position)
	if _maga.global_position.distance_to(orilla) > CERCA:
		if cerca_de.is_finite():
			orilla = Estanque.orilla(cerca_de)
		_maga.aparecer_en(orilla + (orilla - Estanque.centro()).normalized() * 110.0)
	_maga.ir_a_pescar(orilla)
	_corcho = Estanque.dentro(orilla)
	_despistes = 0
	_reloj = 0.0
	fase = Fase.YENDO
	return true


func parar() -> void:
	fase = Fase.NADA
	if is_instance_valid(_maga):
		_maga.dejar_de_pescar()
	queue_redraw()


func _process(delta: float) -> void:
	if fase == Fase.NADA:
		return
	# La han arrastrado, tiene un pedido que entregar o empezó un asedio.
	if not is_instance_valid(_maga) or _maga.state != ProtagonistAI.State.PESCANDO:
		parar()
		return
	_reloj -= delta
	match fase:
		Fase.YENDO:
			if _maga.en_la_orilla():
				_maga.mirar_a(_corcho)
				AudioManager.play_named(&"chapuzon", 0.1)
				_lanzar()
		Fase.ESPERA:
			if _reloj <= 0.0:
				fase = Fase.PICA
				_reloj = VENTANA
				_maga.say("!", 18.0)
				AudioManager.play_named(&"pica", 0.05)
		Fase.PICA:
			if _reloj <= 0.0:
				_despistes += 1
				if _despistes >= DESPISTES_MAX:
					_maga.say("…")
					parar()
				else:
					_lanzar()
	queue_redraw()


func _lanzar() -> void:
	fase = Fase.ESPERA
	_reloj = randf_range(ESPERA_MIN, ESPERA_MAX)


func _peso(b: Array) -> int:
	var toca: bool = (b[2] == "noche" and CalendarManager.is_night()) \
			or (b[2] == "invierno" and CalendarManager.current_season == CalendarManager.Season.WINTER)
	return b[1] * (b[3] if toca else 1)


func _sacar() -> void:
	_despistes = 0
	StatsManager.bump("pescas", 1)
	var tirada: int = randi() % int(BOTIN.reduce(func(s, b): return s + _peso(b), 0))
	var tipo: int = -1
	for b in BOTIN:
		tirada -= _peso(b)
		if tirada < 0:
			tipo = b[0]
			break
	var item: ItemData = ResourceManager.get_item_for_type(tipo) if tipo >= 0 else null
	if item != null and InventoryManager.add_item(item, 1):
		_saltar(item.icon)
		FloatingText.spawn(_maga, "+1 %s" % item.display_name, Color(0.7, 0.92, 1.0))
	else:
		InventoryManager.add_coins(randi_range(2, 6))
		_maga.say("una bota…")
	_maga._add_mood(0.04)
	_lanzar()


## Lo pescado salta del agua a la maga.
func _saltar(icono: Texture2D) -> void:
	if icono == null:
		return
	var s := Sprite2D.new()
	s.texture = icono
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.scale = Vector2.ONE * 28.0 / float(icono.get_height())
	add_child(s)
	var de: Vector2 = _corcho
	var a: Vector2 = _maga.global_position + Vector2(0, -36)
	var tw := s.create_tween()
	tw.tween_method(func(t: float):
		s.global_position = de.lerp(a, t) + Vector2(0, -60.0 * sin(t * PI)), 0.0, 1.0, 0.5)
	tw.tween_callback(s.queue_free)


## Caña, sedal, corcho y ondas, en puntos de 2 px como el resto del patio.
func _draw() -> void:
	if fase < Fase.ESPERA or not is_instance_valid(_maga):
		return
	var lado: float = 1.0 if _corcho.x > _maga.global_position.x else -1.0
	var mano: Vector2 = to_local(_maga.global_position) + Vector2(10.0 * lado, -22.0)
	var punta: Vector2 = mano + Vector2(26.0 * lado, -24.0)
	var pica: bool = fase == Fase.PICA
	var hundido: float = 4.0 + 2.0 * sin(_reloj * 30.0) if pica else sin(_reloj * 2.2) * 1.5
	var c: Vector2 = to_local(_corcho) + Vector2(0, hundido)
	_puntos(mano, punta, Color("2b1b35"), 4.0)
	_puntos(mano, punta, Color("c98a52"), 2.0)
	var medio: Vector2 = (punta + c) * 0.5 + Vector2(0, 14.0)
	_puntos(punta, medio, Color("efeef4", 0.8), 2.0)
	_puntos(medio, c, Color("efeef4", 0.8), 2.0)
	var onda: float = fposmod(-_reloj * (1.6 if pica else 0.5), 1.0)
	var r: Vector2 = Vector2(6.0 + 14.0 * onda, 3.0 + 6.0 * onda)
	for i in 14:
		var p: Vector2 = to_local(_corcho) + Vector2(0, 4) + Vector2.from_angle(i * TAU / 14.0) * r
		draw_rect(Rect2(p.snapped(Vector2(2, 2)), Vector2(2, 2)), Color(1, 1, 1, 0.75 * (1.0 - onda)))
	c = c.snapped(Vector2(2, 2))
	draw_rect(Rect2(c + Vector2(-4, -8), Vector2(8, 10)), Color("2b1b35"))
	draw_rect(Rect2(c + Vector2(-2, -6), Vector2(4, 4)), Color("e8554e"))
	draw_rect(Rect2(c + Vector2(-2, -2), Vector2(4, 2)), Color("f5ffe8"))


func _puntos(a: Vector2, b: Vector2, color: Color, grosor: float) -> void:
	var n: int = maxi(1, int(a.distance_to(b) / 2.0))
	for i in n + 1:
		draw_rect(Rect2(a.lerp(b, float(i) / n).snapped(Vector2(2, 2)) - Vector2.ONE * (grosor * 0.5 - 1.0),
				Vector2(grosor, grosor)), color)
