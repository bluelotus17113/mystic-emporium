class_name Mediacion
extends Node
## Dos reñidos se sientan a hablarlo. Si lo pide el jugador va la maga con el té; también
## pueden atreverse ellos solos al coincidir en un banco (VidaSocial.buscar_reunion).

const PLAZO: float = 22.0    ## lo que se les espera; si no llegan, otro día será
const HUECO: float = 24.0    ## de cada uno al centro

var _a: WorkerBase
var _b: WorkerBase
var _maga: Node2D = null
var _centro: Vector2
var _t: float = 0.0
var _hablando: bool = false
var _tazas: Array = []


## Por qué no pueden ahora, o "".
static func pega(a: WorkerBase, b: WorkerBase) -> String:
	if SiegeManager.is_active():
		return "Con los ogros en el huerto, no es el momento."
	for w in [a, b]:
		if not w.disponible():
			return "%s no puede ahora mismo." % w.worker_name
	if GridManager.get_zone_rect_at(a.global_position) != GridManager.get_zone_rect_at(b.global_position):
		return "Están en sitios distintos. Espera a que coincidan."
	return ""


static func empezar(a: WorkerBase, b: WorkerBase, con_maga: bool) -> Mediacion:
	var m := Mediacion.new()
	m._a = a
	m._b = b
	# En un banco si hay uno libre cerca; si no, a medio camino.
	var banco: Node2D = PuntoSocial.mas_cercano(a.global_position, 500.0)
	var medio: Vector2 = (a.global_position + b.global_position) * 0.5
	if banco != null and banco.ocupantes().all(func(w): return w == a or w == b):
		medio = (banco._stand_at(0) + banco._stand_at(1)) * 0.5
	var sala: Rect2 = GridManager.get_zone_rect_at(a.global_position)
	var sitios: Array = [medio + Vector2(-HUECO, 0), medio + Vector2(HUECO, 0)].map(func(p):
		return WorkerBase._recortar(p, sala, WorkerBase.WANDER_MARGEN) if sala.size != Vector2.ZERO else p)
	if a.global_position.x > b.global_position.x:
		sitios.reverse()
	m._centro = (sitios[0] + sitios[1]) * 0.5
	a.citar(sitios[0], PLAZO + 30.0)
	b.citar(sitios[1], PLAZO + 30.0)
	if con_maga:
		var p: Node2D = a.get_tree().get_first_node_in_group("protagonist")
		if p != null and p.puede_acompanar():
			m._maga = p
	a.get_tree().current_scene.add_child(m)
	return m


func _process(delta: float) -> void:
	_t += delta
	if not is_instance_valid(_a) or not is_instance_valid(_b) or SiegeManager.is_active() \
			or not _a.citado() or not _b.citado():
		_recoger()
		return
	if _hablando:
		return
	if _a.en_su_sitio() and _b.en_su_sitio():
		_hablar()
	elif _t > PLAZO:
		_recoger()


func _hablar() -> void:
	_hablando = true
	_a._face_toward(_b.global_position)
	_b._face_toward(_a.global_position)
	var gente: Array = [_a, _b]
	if _maga != null and _maga.puede_acompanar():
		_maga.ponerse_con(_centro + Vector2(HUECO * 2.6, 6))
		_maga.mirar_a(_centro)
		gente.append(_maga)
	else:
		_maga = null
	for w in [_a, _b]:
		var s := Sprite2D.new()
		s.texture = load("res://art/sprites/environment/taza_te.png")
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.scale = Vector2(2, 2)
		s.position = Vector2(9 if w == _a else -9, -14)
		s.z_index = 2
		w.add_child(s)
		_tazas.append(s)
	var c := Charla.empezar(gente, Charlas.paces(_a, _b, _maga != null), true)
	c.fin.connect(_acabar)


func _acabar(entera: bool) -> void:
	if entera and is_instance_valid(_a) and is_instance_valid(_b):
		_a._vida.hacer_las_paces(_b._vida)
		VFXManager.play(VFXManager.FX.ORDER_COMPLETE, _centro)
		if _maga != null:
			for w in [_a, _b]:
				w._vida.trato_maga(2)
	_recoger()


func _recoger() -> void:
	for w in [_a, _b]:
		if is_instance_valid(w):
			w.soltar_cita()
	for s in _tazas:
		if is_instance_valid(s):
			s.queue_free()
	if is_instance_valid(_maga):
		_maga.dejar_de_acompanar()
	set_process(false)
	queue_free()
