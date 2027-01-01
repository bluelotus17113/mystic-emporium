class_name PaseoVilla
extends RefCounted
## Una salida de la mascota a la villa: sale por la puerta de la recepción, hace dos o
## tres cosas por las calles y vuelve sola. Lo que hace depende de su genio, de sus
## amistades y de lo que ya esté restaurado. CatPet la mueve con `anda` mientras dure.

enum Fase { A_LA_PUERTA, SALIR, ANDAR, HACER, ENTRAR }

const DENTRO := PuertaTienda.UMBRAL + Vector2(0, 38)
const PASO: float = 85.0
const A_LA_VEZ: int = 2           ## cuántas pueden estar fuera, para no vaciar la tienda
const OSCURO: float = 0.45        ## de noche, en casa
const CERCA: float = 46.0
const SIN_PASAR := Rect2(-1930, -345, 2170, 645)   ## el emporio
## Puertas de lo que se puede visitar cuando está restaurado, en píxeles de la villa.
const PUERTAS: Dictionary = {&"cabana": Vector2(388, 230), &"seta": Vector2(720, 242), &"picuda": Vector2(1088, 244),
	&"torre": Vector2(625, 231), &"academia": Vector2(876, 154), &"refugio": Vector2(181, 372)}
const TEJADILLO := Vector2(0, -36)   ## del pie de un puesto a su toldo
const FRASES: Dictionary = {
	"npc_aldeano": "¡Mira quién viene! Hola, %s.",
	"npc_nino_curioso": "¡%s! ¿Jugamos a que me persigues?",
	"npc_halfling": "Te guardé un trocito de queso, %s.",
	"npc_cocinero": "Toma, %s. Las espinas ya se las quité.",
	"npc_sacerdote": "Que la luna te cuide, %s.",
	"npc_bardo": "Tengo una canción sobre ti, %s. Rima con siesta.",
	"npc_doctor": "Me das alergia, %s... Venga, una caricia y ya.",
	"npc_enano_forjador": "Cuidado con las chispas, %s.",
	"npc_caballero": "Mis respetos, %s. Una cola impecable.",
	"npc_hada_visitante": "¡Qué orejas, %s! ¿Me las prestas?",
	"npc_anciano_sabio": "Siéntate, %s. Hoy toca cuento de ratones.",
	"npc_princesa": "¡%s! En el corral preguntan por ti.",
	"npc_comerciante": "Para ti, %s, precio especial: nada.",
	"npc_druida": "Detrás de las orejas, ¿verdad, %s? Lo sabía.",
	"npc_mago_iniciado": "No me mires así, %s. El hechizo casi sale.",
	"npc_periodista": "¿Una declaración, %s? Anoto: sin comentarios.",
	"npc_archimago": "Ah, %s. Por fin alguien con quien hablar.",
	"npc_elfo_bosque": "Pisas más callado que yo, %s.",
}

var fase: Fase = Fase.A_LA_PUERTA
var pose: StringName = &""   ## animación fija; vacía = andando o de pie
var plan: Dictionary = {}
var planes: Array = []
var hechos: PackedStringArray = []   ## lo que ha llegado a hacer
var _g: CharacterBody2D
var _villa: VillaViva
var _ruta: Array[Vector2] = []
var _t: float = 0.0
var _quieta: float = 0.0     ## segundos empujando sin avanzar
var _alto: bool = false      ## volando, o subida a algo


static func puede(g: CharacterBody2D) -> bool:
	return CalendarManager.get_darkness() < OSCURO and not SiegeManager.is_active() \
			and g.get_tree().get_first_node_in_group("villa_viva") != null \
			and g.get_tree().get_nodes_in_group("mascotas_fuera").size() < A_LA_VEZ


func _init(g: CharacterBody2D) -> void:
	_g = g
	_villa = g.get_tree().get_first_node_in_group("villa_viva")
	_pensar()


## Dos o tres cosas, cada mascota tirando a lo suyo.
func _pensar() -> void:
	var genio: StringName = Mascotas.M[_g.especie].genio
	planes = [{"tipo": &"vecino"}]
	if _g.especie == &"perro":   # saluda a todo el mundo
		planes.append_array([{"tipo": &"vecino"}, {"tipo": &"vecino"}])
	var mas: Array = [{"tipo": &"siesta"}, {"tipo": &"palomas"}]
	if not _visitables().is_empty():
		mas.append({"tipo": &"casa"})
	mas.shuffle()
	if _g.especie == &"dragon":
		mas.push_front({"tipo": &"tejado"})
	elif genio == &"dormir":
		mas.push_front({"tipo": &"siesta"})
	elif genio == &"cazar":
		mas.push_front({"tipo": &"palomas"})
	for m in mas.slice(0, 2):
		if not planes.any(func(p): return p.tipo == m.tipo):
			planes.append(m)
	planes.shuffle()


static func _visitables() -> Array:
	return PUERTAS.keys().filter(func(id): return VillaManager.esta(id))


## Un paso. Devuelve false cuando ya está de vuelta en la tienda (o no pudo salir).
func anda(delta: float) -> bool:
	_t += delta
	_g.velocity = Vector2.ZERO
	match fase:
		Fase.A_LA_PUERTA:
			var va: Vector2 = PuertaSalas.rodear(_g.global_position, DENTRO) - _g.global_position
			if _g.global_position.distance_to(DENTRO) < 10.0:
				_cambia(Fase.SALIR)
			elif _t > 30.0:
				return false
			else:
				_g.velocity = va.normalized() * PASO
				if _quieta > 0.6:   # un mueble u otra mascota en medio: pasa por encima
					_g.global_position += _g.velocity * delta
					_quieta = _quieta + delta if _quieta < 1.4 else 0.0
				else:
					_g.move_and_slide()
					_quieta = 0.0 if _g.get_real_velocity().dot(va.normalized()) > PASO * 0.25 else _quieta + delta
		Fase.SALIR:
			if _cruza(Llegadas.PUERTA, delta):
				_siguiente()
		Fase.ANDAR:
			_andar(delta)
		Fase.HACER:
			if plan.tipo == &"casa":
				_g.modulate.a = move_toward(_g.modulate.a, 0.0 if _t < plan.dura - 0.5 else 1.0, delta * 2.5)
			if _t >= plan.dura:
				_siguiente()
		Fase.ENTRAR:
			if _cruza(DENTRO, delta):
				acabar()
				return false
	return true


## Pase lo que pase, la deja como estaba: dentro, visible y en su capa.
func acabar() -> void:
	fuera(false)
	_g.modulate.a = 1.0
	_g.home_position = _g.global_position


func _cambia(f: Fase) -> void:
	fase = f
	_t = 0.0


func _cruza(a: Vector2, delta: float) -> bool:
	var puerta := _g.get_tree().get_first_node_in_group("puerta_tienda") as PuertaTienda
	if puerta != null and not puerta.pasar(false):
		return false
	_hacia(a, delta)
	fuera(_g.global_position.y < PuertaTienda.UMBRAL.y)
	return _g.global_position.is_equal_approx(a)


func _hacia(a: Vector2, delta: float, deprisa: float = 1.0) -> void:
	var paso: float = PASO * deprisa * (1.25 if _g.especie == &"zorro" else 1.0)
	_g.velocity = _g.global_position.direction_to(a) * paso
	_g.global_position = _g.global_position.move_toward(a, paso * delta)


## En la villa la tapan las casas; mientras, en la tienda nadie cuenta con ella.
func fuera(si: bool) -> void:
	if si != _g.is_in_group("mascotas_fuera"):
		if si:
			_g.add_to_group("mascotas_fuera")
			_g.remove_from_group("pets")
			_g._set_zone_visual(&"recepcion")
		else:
			_g.remove_from_group("mascotas_fuera")
			_g.add_to_group("pets")
	var ante_la_puerta: bool = absf(_g.global_position.y - PuertaTienda.ACERA) < 90.0 \
			and absf(_g.global_position.x - PuertaTienda.UMBRAL.x) < 260.0
	var calle: bool = si and not ante_la_puerta and not _alto
	_g.z_index = 0 if not si else _villa.capa_en(_g.global_position) if calle else -13 if _alto else -12
	_g._spr.material = VillaViva.material_gente() if calle else null


func _siguiente() -> void:
	pose = &""
	_alto = false
	_g.modulate.a = 1.0
	while not planes.is_empty() and CalendarManager.get_darkness() < 0.6:
		plan = planes.pop_front()
		if _preparar():
			_cambia(Fase.ANDAR)
			return
	plan = {"tipo": &"volver", "en": Llegadas.PUERTA}
	_ruta = _por_las_calles(plan.en)
	_cambia(Fase.ANDAR)


## Pone en `plan.en` a dónde hay que ir. False si ahora no se puede.
func _preparar() -> bool:
	match plan.tipo:
		&"vecino":
			plan.v = _a_quien()
			if plan.v == null:
				return false
			plan.en = VillaViva.a_mundo(plan.v.pos)
		&"palomas":
			plan.en = VillaViva.a_mundo(VillaViva.PALOMARES.pick_random())
		&"siesta":
			var sitios: Dictionary = {"fuente": VillaDatos.FUENTE + Vector2(0, 5)} if VillaManager.esta(&"fuente") else {}
			for i in 4:   # los del mercado tienen siempre cola
				sitios["puesto%d" % i] = VillaDatos.PUESTOS[i]
			plan.sitio = _prefiere(sitios.keys(), func(k): return 1.0 + 2.0 * MascotaManager.veces(_g.especie, k))
			plan.en = VillaViva.a_mundo(sitios[plan.sitio])
		&"casa":
			plan.id = _visitables().pick_random()
			plan.en = VillaViva.a_mundo(PUERTAS[plan.id])
		&"tejado":
			var casas: Array = VillaDatos.EDIFICIOS.filter(func(r): return Rect2(190, 60, 1370, 545).encloses(r) and r.size.y > 80.0)
			var r: Rect2 = casas.pick_random()
			plan.en = VillaViva.a_mundo(r.position + Vector2(r.size.x * 0.5, r.size.y * 0.32))
			_alto = true
			_ruta.assign([plan.en])
			return true
	_ruta = _por_las_calles(plan.en)
	return true


## Cuanto más amigos, más lo busca; y mejor cerca que lejos.
func _a_quien() -> VillaViva.Vecino:
	var aqui: Vector2 = (_g.global_position - VillaDatos.ORIGEN) / 2.0
	var hay: Array = _villa.vecinos.filter(func(v): return v.spr.visible and v.spr.modulate.a > 0.9 and v.conmigo <= 0.0)
	return _prefiere(hay, func(v): return pow(0.3 + MascotaManager.amistad(_g.especie, v.skin), 2.0) / (1.0 + v.pos.distance_to(aqui) / 300.0))


static func _prefiere(que: Array, peso: Callable) -> Variant:
	var total: float = 0.0
	for x in que:
		total += peso.call(x)
	var r: float = randf() * total
	for x in que:
		r -= peso.call(x)
		if r <= 0.0:
			return x
	return que.back() if not que.is_empty() else null


func _por_las_calles(a: Vector2) -> Array[Vector2]:
	var r: Array[Vector2] = Llegadas.calles(_g.global_position, a)
	r.append(a)
	if _g.especie != &"zorro":
		return r
	# El zorro ataja por la hierba: se salta todas las esquinas que puede.
	var corta: Array[Vector2] = []
	var desde: Vector2 = _g.global_position
	var i: int = 0
	while i < r.size():
		var j: int = mini(i + 14, r.size() - 1)
		while j > i and not hierba_libre(desde, r[j]):
			j -= 1
		corta.append(r[j])
		desde = r[j]
		i = j + 1
	return corta


## Con algo delante (una copa, un tejado), a quien pisa ahí no se le ve.
static func _tapado(p: Vector2) -> bool:
	var q := Vector2i((p - VillaDatos.ORIGEN) / 2.0)
	var m: Image = _capa()
	return Rect2i(Vector2i(0, 8), m.get_size() - Vector2i(0, 8)).has_point(q) and m.get_pixelv(q - Vector2i(0, 8)).b8 * 4 > q.y + 4


static var _mapa: Image = null

static func _capa() -> Image:
	if _mapa == null:
		_mapa = VillaViva.CAPA.get_image()
	return _mapa


## Se puede ir en línea recta sin mojarse, sin subirse a una casa y sin cruzar el emporio.
static func hierba_libre(a: Vector2, b: Vector2) -> bool:
	var m: Image = _capa()
	var n: int = ceili(a.distance_to(b) / 8.0)
	for i in n + 1:
		var p: Vector2 = a.lerp(b, float(i) / maxi(1, n))
		if SIN_PASAR.has_point(p):
			return false
		var q := Vector2i((p - VillaDatos.ORIGEN) / 2.0)
		if not Rect2i(Vector2i.ZERO, m.get_size()).has_point(q):
			return false
		var c: Color = m.get_pixelv(q)
		if c.g > 0.0 or c.b > 0.0:
			return false
	return true


func _andar(delta: float) -> void:
	if plan.tipo == &"vecino":
		var v: VillaViva.Vecino = plan.v
		if not v.spr.visible or _t > 45.0:   # se ha metido en la tienda: busca a otro, una vez
			if not plan.has("otro"):
				planes.push_front({"tipo": &"vecino", "otro": true})
			_siguiente()
			return
		var suyo: Vector2 = VillaViva.a_mundo(v.pos)
		if _g.global_position.distance_to(suyo) < CERCA and not _tapado(suyo) and not _tapado(_g.global_position):
			_llegar()
			return
		if plan.en.distance_to(suyo) > 60.0 and _ruta.size() < 4:   # se ha movido
			plan.en = suyo
			_ruta = _por_las_calles(suyo)
	if _ruta.is_empty():
		if plan.tipo == &"vecino":   # detrás de un árbol no: que salga a donde se le vea
			_ruta = _por_las_calles(VillaViva.a_mundo(plan.v.pos))
		else:
			_llegar()
		return
	_hacia(_ruta[0], delta, 1.8 if plan.tipo == &"palomas" and _ruta.size() < 5 else 1.0)
	fuera(true)
	if _g.global_position.is_equal_approx(_ruta[0]):
		_ruta.pop_front()


func _llegar() -> void:
	match plan.tipo:
		&"volver":
			_cambia(Fase.ENTRAR)
			return
		&"vecino":
			_saludar(plan.v)
		&"palomas":
			pose = &"crouch"
			plan.dura = randf_range(3.0, 5.0)
			_g._puff(_g._emote, "✨")
		&"siesta":
			_alto = true
			pose = &"sleep"
			plan.dura = randf_range(14.0, 24.0)
			MascotaManager.apunta_sitio(_g.especie, plan.sitio)
			_g.ganas.sueno = maxf(0.0, _g.ganas.sueno - 0.4)
			_g.create_tween().tween_property(_g, "global_position",
					plan.en + (Vector2.ZERO if plan.sitio == "fuente" else TEJADILLO * 2.0), 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			fuera(true)
		&"tejado":
			pose = &"sit"
			plan.dura = randf_range(10.0, 16.0)
		&"casa":
			plan.dura = randf_range(6.0, 11.0)
	hechos.append(String(plan.tipo))
	_cambia(Fase.HACER)


func _saludar(v: VillaViva.Vecino) -> void:
	var antes: float = MascotaManager.amistad(_g.especie, v.skin)
	pose = &"sit"
	plan.dura = 5.0
	v.conmigo = 5.0
	var suyo: Vector2 = VillaViva.a_mundo(v.pos)
	var va: Vector2 = _g.global_position - suyo
	for lado in [signf(va.x), -signf(va.x)]:   # se sienta a su lado, si hay sitio
		var al_lado: Vector2 = suyo + Vector2(34.0 * (lado if lado != 0.0 else 1.0), 4.0)
		if hierba_libre(suyo, al_lado):
			va = al_lado - suyo
			_g.create_tween().tween_property(_g, "global_position", al_lado, 0.35)
			break
	v.mira = ("right" if va.x > 0.0 else "left") if absf(va.x) > absf(va.y) else ("down" if va.y > 0.0 else "up")
	var frase: String = "¡%s! Ya te echaba de menos." if antes >= 0.6 and randf() < 0.5 else FRASES.get(v.skin, "Hola, %s.")
	_villa._decir(v, "%s: %s" % [AlbumManager.nombre(StringName(v.skin)), frase % MascotaManager.nombre(_g.especie)], 3.6)
	MascotaManager.apunta_amistad(_g.especie, v.skin, 0.04 if v.skin == "npc_doctor" else 0.12)
	_g._affection = minf(1.0, _g._affection + 0.03)
	_g.ganas.mimos = maxf(0.0, _g.ganas.mimos - 0.5)
	_g._puff(_g._emote, "♥")


## Para su menú.
func que_hace() -> String:
	if fase <= Fase.SALIR:
		return "Saliendo al pueblo"
	match plan.get("tipo", &""):
		&"vecino": return ("Con %s" if fase == Fase.HACER else "Buscando a %s") % AlbumManager.nombre(StringName(plan.v.skin))
		&"palomas": return "Tras las palomas"
		&"siesta": return "Siesta en la fuente" if plan.sitio == "fuente" else "Siesta en un puesto"
		&"casa": return "De visita"
		&"tejado": return "En un tejado"
	return "Volviendo a casa"
