class_name Pesca
extends Node2D
## Pescar en el estanque. Clic en el agua: la maga va a la orilla y lanza. Cuando
## pica sale una exclamación; clic otra vez y empieza el tira y afloja: mantener
## pulsado (o Espacio) recoge, y cuando el pez tira hay que soltar. Si se escapa no
## pasa nada. Lo pescado se apunta en el álbum (ver Peces) y vuelve al agua.

enum Fase { NADA, YENDO, ESPERA, PICA, TIRA }

const ESPERA_MIN: float = 5.0
const ESPERA_MAX: float = 11.0
const VENTANA: float = 1.8
const DESPISTES_MAX: int = 4
const CERCA: float = 500.0   ## más lejos que esto llega con un destello
const BOTA: float = 0.07     ## una bota vieja con unas monedas dentro
const ABANDONO: float = 7.0  ## sin tocar la caña, se va

var fase: Fase = Fase.NADA
var _maga: ProtagonistAI = null
var _corcho: Vector2 = Vector2.ZERO
var _reloj: float = 0.0
var _despistes: int = 0
var pez: StringName = &""
var sacado: float = 0.0      ## 0..1: cuánto falta para la orilla
var tension: float = 0.0     ## 0..1: a 1 se suelta
var tirando: bool = false
var recoger: bool = false    ## como si se mantuviera pulsado (pruebas)
var _cambio: float = 0.0
var _quieta: float = 0.0
var _gato: Node2D = null


func _ready() -> void:
	z_index = 2
	add_to_group("natural_visual")
	add_to_group("pesca")


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.keycode == KEY_SPACE and fase in [Fase.PICA, Fase.TIRA] and is_visible_in_tree():
		get_viewport().set_input_as_handled()
		if event.pressed and not event.echo and fase == Fase.PICA:
			_clavar()
		return
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		return
	if fase == Fase.TIRA and is_visible_in_tree():
		get_viewport().set_input_as_handled()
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
			_clavar()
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
	if is_instance_valid(_gato):
		_gato.dejar_de_mirar()
	_gato = null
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
		Fase.TIRA:
			_luchar(delta)
	queue_redraw()


func _lanzar() -> void:
	fase = Fase.ESPERA
	_reloj = randf_range(ESPERA_MIN, ESPERA_MAX)
	if not is_instance_valid(_gato):
		_llamar_gato()


## Ha picado y se tira a tiempo: ahora hay que traerlo.
func _clavar() -> void:
	_despistes = 0
	if randf() < BOTA:
		StatsManager.bump("pescas", 1)
		InventoryManager.add_coins(randi_range(2, 6))
		_maga.say("una bota…")
		_lanzar()
		return
	pez = Peces.uno()
	sacado = 0.15
	tension = 0.0
	tirando = false
	_cambio = randf_range(0.8, 1.4)
	_quieta = 0.0
	fase = Fase.TIRA


func _recoge() -> bool:
	return recoger or ((Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or Input.is_key_pressed(KEY_SPACE)) and get_window().has_focus())


## Mantener pulsado recoge; cuando el pez tira hay que soltar, o el sedal se tensa y se va.
func _luchar(delta: float) -> void:
	var f: float = Peces.P[pez].fuerza
	_cambio -= delta
	if _cambio <= 0.0:
		tirando = not tirando
		_cambio = randf_range(0.5, 0.9) * (0.7 + f) if tirando else randf_range(0.9, 1.9) * (1.25 - 0.6 * f)
		if tirando:
			AudioManager.play_named(&"chapuzon", 0.2)
	if _recoge():
		_quieta = 0.0
		sacado += delta * (0.44 - 0.2 * f) * (0.2 if tirando else 1.0)
		tension += delta * (0.9 + 0.9 * f if tirando else -0.25)
	else:
		_quieta += delta
		sacado = maxf(0.0, sacado - delta * (0.1 if tirando else 0.0))
		tension -= delta * 0.9
	tension = maxf(0.0, tension)
	if sacado >= 1.0:
		_sacar()
	elif tension >= 1.0 or _quieta >= ABANDONO:
		_maga.say("casi…" if tension >= 1.0 else "…")
		_despistes += int(tension < 1.0)
		if _despistes >= DESPISTES_MAX:
			parar()
		else:
			_lanzar()


func _sacar() -> void:
	StatsManager.bump("pescas", 1)
	var p: Dictionary = Peces.P[pez]
	# Los grandes cuestan de ver: dos dados y el menor.
	var cm: int = roundi(lerpf(p.cm[0], p.cm[1], minf(randf(), randf())))
	var nuevo: bool = not AlbumManager.peces.has(String(pez))
	var record: bool = AlbumManager.apuntar_pez(pez, cm)
	_saltar(load("res://art/sprites/items/mini/pez_%s.png" % pez))
	var item: ItemData = ResourceManager.get_item_for_type(p.deja)
	var extra: String = ""
	if item != null and InventoryManager.add_item(item, 1):
		extra = "\n+1 %s" % item.display_name
	FloatingText.spawn(_maga, "%s, %d cm%s%s" % [p.nombre, cm, " · ¡nuevo!" if nuevo else " · ¡récord!" if record else "", extra], Color(0.7, 0.92, 1.0))
	_maga._add_mood(0.08 if nuevo else 0.04)
	if is_instance_valid(_gato):
		_gato.ver_pez()
	_lanzar()


## Una mascota que ande por casa viene a sentarse a su lado.
func _llamar_gato() -> void:
	for g in get_tree().get_nodes_in_group("pets"):
		if g.ir_a_ver_pescar(_maga.home_position + Vector2(-26.0 if _corcho.x > _maga.home_position.x else 26.0, 8.0)):
			_gato = g
			return


## Lo pescado salta del agua a la maga.
func _saltar(icono: Texture2D) -> void:
	if icono == null:
		return
	var s := Sprite2D.new()
	s.texture = icono
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.scale = Vector2(2, 2)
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
	var lucha: bool = fase == Fase.TIRA
	var pica: bool = fase == Fase.PICA or lucha
	var hundido: float = 4.0 + 2.0 * sin(_reloj * 30.0) if pica else sin(_reloj * 2.2) * 1.5
	var donde: Vector2 = to_local(_corcho)
	if lucha:   # se acerca a la orilla y, cuando tira, va de lado a lado
		donde = donde.lerp(to_local(Estanque.dentro(_maga.global_position)), sacado * 0.6)
		donde += Vector2(sin(Time.get_ticks_msec() * 0.016) * 9.0, 0) if tirando else Vector2.ZERO
		_sombra(donde + Vector2(0, 8))
	var c: Vector2 = donde + Vector2(0, hundido)
	_puntos(mano, punta, Color("2b1b35"), 4.0)
	_puntos(mano, punta, Color("c98a52"), 2.0)
	var medio: Vector2 = (punta + c) * 0.5 + Vector2(0, 14.0)
	var hilo := Color("efeef4", 0.8)
	if lucha:
		medio.y -= 14.0 * clampf(tension + 0.3, 0.0, 1.0)
		hilo = hilo.lerp(Color("e8554e"), tension)
	_puntos(punta, medio, hilo, 2.0)
	_puntos(medio, c, hilo, 2.0)
	var onda: float = fposmod((Time.get_ticks_msec() * 0.001 if lucha else -_reloj) * (1.6 if pica else 0.5), 1.0)
	var r: Vector2 = Vector2(6.0 + 14.0 * onda, 3.0 + 6.0 * onda)
	for i in 14:
		var p: Vector2 = donde + Vector2(0, 4) + Vector2.from_angle(i * TAU / 14.0) * r
		draw_rect(Rect2(p.snapped(Vector2(2, 2)), Vector2(2, 2)), Color(1, 1, 1, 0.75 * (1.0 - onda)))
	c = c.snapped(Vector2(2, 2))
	draw_rect(Rect2(c + Vector2(-4, -8), Vector2(8, 10)), Color("2b1b35"))
	draw_rect(Rect2(c + Vector2(-2, -6), Vector2(4, 4)), Color("e8554e"))
	draw_rect(Rect2(c + Vector2(-2, -2), Vector2(4, 2)), Color("f5ffe8"))
	if lucha:
		_medidor(to_local(_maga.global_position) + Vector2(-32, -98))


## El pez, bajo el agua: una sombra alargada que colea.
func _sombra(p: Vector2) -> void:
	var largo: float = 8.0 + 16.0 * Peces.P[pez].fuerza
	var colea: float = sin(Time.get_ticks_msec() * (0.02 if tirando else 0.007)) * 4.0
	for i in int(largo):
		var u: float = i / largo
		var alto: float = 2.0 + 6.0 * sin(u * PI)
		draw_rect(Rect2((p + Vector2(i * 2.0 - largo, colea * (1.0 - u) - alto * 0.5)).snapped(Vector2(2, 2)), Vector2(2, alto)), Color("1f2c5c", 0.45))


## Arriba, cuánto falta; debajo, lo tenso que va el sedal. Las primeras veces lo explica.
func _medidor(p: Vector2) -> void:
	p = p.snapped(Vector2(2, 2))
	draw_rect(Rect2(p + Vector2(-4, -4), Vector2(72, 24)), Color("2b1b35"))
	draw_rect(Rect2(p + Vector2(-2, -2), Vector2(68, 20)), Color("54446f"))
	draw_rect(Rect2(p, Vector2(64, 8)), Color("1f1a2c"))
	draw_rect(Rect2(p, Vector2(floorf(32.0 * minf(1.0, sacado)) * 2.0, 8)), Color("8fd06a"))
	draw_rect(Rect2(p + Vector2(0, 11), Vector2(64, 5)), Color("1f1a2c"))
	draw_rect(Rect2(p + Vector2(0, 11), Vector2(floorf(32.0 * minf(1.0, tension)) * 2.0, 5)), Color("fbd080").lerp(Color("e8554e"), tension))
	if AlbumManager.peces.size() < 3 or tirando:
		var t: String = "¡Suelta!" if tirando else "Mantén pulsado"
		var letra: Font = UIPalette.PIXEL
		var an: float = letra.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, UIPalette.CUERPO_PIXEL).x
		for d in [Vector2(-2, 0), Vector2(2, 0), Vector2(0, -2), Vector2(0, 2)]:
			draw_string(letra, p + Vector2(32.0 - an * 0.5, -10) + d, t, HORIZONTAL_ALIGNMENT_LEFT, -1, UIPalette.CUERPO_PIXEL, Color("2b1b35"))
		draw_string(letra, p + Vector2(32.0 - an * 0.5, -10), t, HORIZONTAL_ALIGNMENT_LEFT, -1, UIPalette.CUERPO_PIXEL, Color("e8554e") if tirando else Color.WHITE)


func _puntos(a: Vector2, b: Vector2, color: Color, grosor: float) -> void:
	var n: int = maxi(1, int(a.distance_to(b) / 2.0))
	for i in n + 1:
		draw_rect(Rect2(a.lerp(b, float(i) / n).snapped(Vector2(2, 2)) - Vector2.ONE * (grosor * 0.5 - 1.0),
				Vector2(grosor, grosor)), color)
