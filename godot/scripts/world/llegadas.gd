class_name Llegadas
## Por dónde y cómo llega la gente al emporio: andando por las calles de la villa desde
## cualquiera de sus cuatro lados, en escoba o por un portal que se abre en la acera.

const PUERTA := Vector2(PuertaTienda.UMBRAL.x, PuertaTienda.ACERA)
const ENV := "res://art/sprites/environment/%s.png"
## Quien no lo está en ninguna de las dos listas viene a pie.
const EN_ESCOBA: Array[StringName] = [&"npc_mago_iniciado", &"npc_archimago", &"npc_hada_visitante",
	&"npc_princesa", &"npc_principe", &"npc_celebrities", &"npc_critico_gastronomico"]
const POR_PORTAL: Array[StringName] = [&"npc_genio", &"npc_fantasma", &"npc_angel", &"npc_misterioso",
	&"npc_vampiro", &"npc_demonio_menor", &"npc_brujo_oscuro", &"npc_caballero_negro", &"npc_emperador"]

static var _calles: AStar2D = null
static var _entradas: Array = []   ## por lado (norte, sur, oeste, este): puntos de las calles que salen del mapa


static func medio(skin: StringName, especial: bool) -> StringName:
	if skin in POR_PORTAL:
		return &"portal"
	return &"escoba" if especial or skin in EN_ESCOBA else &"pie"


static func _abrir_calles() -> void:
	_calles = AStar2D.new()
	_entradas = [[], [], [], []]
	for i in VillaDatos.PUNTOS.size():
		_calles.add_point(i, VillaDatos.PUNTOS[i])
	for i in VillaDatos.PUNTOS.size():
		for j in VillaDatos.VECINOS[i]:
			_calles.connect_points(i, j)
	var villa := Rect2(-19, -19, 1788, 858)
	for i in VillaDatos.PUNTOS.size():
		var p: Vector2 = VillaDatos.PUNTOS[i]
		if not villa.has_point(p):
			_entradas[0 if p.y < villa.position.y else 1 if p.y >= villa.end.y else 2 if p.x < 0.0 else 3].append(i)


## Un punto del borde de la villa; los cuatro lados salen por igual.
static func entrada() -> int:
	if _calles == null:
		_abrir_calles()
	return _entradas.pick_random().pick_random()


## El paseo por las calles entre un borde y un punto del mundo, en orden de `desde` a `hasta`.
static func camino(borde: int, punto: Vector2, saliendo: bool) -> Array[Vector2]:
	if _calles == null:
		_abrir_calles()
	var cerca: int = _calles.get_closest_point((punto - VillaDatos.ORIGEN) / 2.0)
	var lado := Vector2(randf_range(-8, 8), randf_range(-6, 6))   # que no pisen todos la misma línea
	var r: Array[Vector2] = []
	for p in _calles.get_point_path(borde, cerca):
		r.append(VillaViva.a_mundo(p) + lado)
	if saliendo:
		r.reverse()
	return r


## Por las calles entre dos puntos cualesquiera del mundo.
static func calles(desde: Vector2, hasta: Vector2) -> Array[Vector2]:
	if _calles == null:
		_abrir_calles()
	var r: Array[Vector2] = []
	for p in _calles.get_point_path(_calles.get_closest_point((desde - VillaDatos.ORIGEN) / 2.0),
			_calles.get_closest_point((hasta - VillaDatos.ORIGEN) / 2.0)):
		r.append(VillaViva.a_mundo(p))
	return r


## Un punto del cielo fuera de la villa. Nunca por el sur: cruzaría la sala por dentro.
static func cielo() -> Vector2:
	return VillaViva.a_mundo([Vector2(-60, randf_range(40, 200)), Vector2(1810, randf_range(40, 200)),
		Vector2(randf_range(500, 1600), -60)].pick_random())


static func escoba() -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(ENV % "villa_escoba")
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.hframes = 2
	s.scale = Vector2(2, 2)
	s.show_behind_parent = true
	s.add_child(VillaViva.estela())
	return s


## Se abre, gira `dura` segundos y se cierra solo.
static func portal(padre: Node, en: Vector2, dura: float) -> void:
	var s := Sprite2D.new()
	s.texture = load(ENV % "villa_portal")
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.hframes = 6
	s.offset = Vector2(0, -20)
	s.z_index = -13
	s.scale = Vector2(0, 2)
	s.add_to_group("recepcion_visual")
	padre.add_child(s)
	s.global_position = en
	s.visible = padre.get_tree().get_first_node_in_group("zone_camera") == null \
			or padre.get_tree().get_first_node_in_group("zone_camera").get_current_zone().name != &"natural"
	AudioManager.play_named(&"portal", 0.05, -4.0)
	var gira := s.create_tween().set_loops()
	gira.tween_method(func(f: float): s.frame = int(f) % 6, 0.0, 6.0, 0.6)
	var tw := s.create_tween()
	tw.tween_property(s, "scale:x", 2.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(dura)
	tw.tween_property(s, "scale:x", 0.0, 0.25)
	tw.tween_callback(s.queue_free)
