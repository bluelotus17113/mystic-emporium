extends Node
## Lo que esconde la isla: expediciones de los ayudantes a cada bioma y hallazgos que
## se encuentran con un clic. Nada caduca: quien vuelve espera a que haya sitio, y lo
## que no quepa en la mochila queda apartado aquí.

signal cambio
signal hallado(id: StringName)

const BIOMAS: Dictionary = {
	&"forest": {"nombre": "Bosque viejo", "letra": "b", "item": &"bellota_vieja", "relatos": [
		"Siguió a una ardilla y acabó en un claro que no sale en el mapa.",
		"Dice que los robles crujen cuando mientes. Volvió muy callado.",
		"Se durmió contra un tronco y soñó con lluvia. Al despertar, llovía.",
		"Encontró un nido vacío con una llave dentro. La dejó donde estaba.",
		"Contó cuarenta y tres setas. La cuarenta y cuatro se movió."]},
	&"snow": {"nombre": "Cordillera", "letra": "n", "item": &"flor_hielo", "relatos": [
		"Gritó su nombre en el puerto y el eco le contestó con otro.",
		"Bajó rodando el último tramo. Asegura que fue a propósito.",
		"Vio huellas enormes. Las siguió hasta que se acabaron, sin más.",
		"Desde arriba se ve el humo de la villa. Se quedó un rato mirándolo.",
		"Hizo un muñeco de nieve. Al volver, el muñeco miraba hacia otro lado."]},
	&"swamp": {"nombre": "Ciénaga", "letra": "c", "item": &"farolillo_cienaga", "relatos": [
		"Perdió una bota y encontró dos. Ninguna era la suya.",
		"Una rana le dio la hora. Acertó.",
		"Las luces del agua le acompañaron todo el camino, a cierta distancia.",
		"Volvió cubierto de barro y con cara de haberlo pasado muy bien.",
		"Alguien había dejado una mesa puesta para dos en mitad del agua."]},
	&"desert": {"nombre": "Dunas", "letra": "d", "item": &"rosa_desierto", "relatos": [
		"Escribió su nombre en la arena. El viento lo corrigió.",
		"Un cactus tenía flor. Solo uno, y solo mientras lo miraba.",
		"Encontró una escalera que baja. Decidió que otro día.",
		"Se guió por las estrellas, a pleno sol. Funcionó igual.",
		"Trajo los bolsillos llenos de arena. Todavía sigue saliendo."]},
	&"autumn": {"nombre": "Arboleda dorada", "letra": "o", "item": &"hoja_dorada", "zona": Rect2i(410, 320, 60, 24), "relatos": [
		"Las hojas caen hacia arriba si nadie mira. Miró, y se quedaron quietas.",
		"Un banco, dos tazas y el té aún caliente. Se sentó un rato, por educación.",
		"Pisó hojas secas toda la tarde. Dice que era necesario.",
		"Preguntó el camino a un erizo. El erizo también se había perdido.",
		"Allí siempre es la misma tarde. Volvió con la hora cambiada."]},
	&"ash": {"nombre": "Tierras de ceniza", "letra": "v", "item": &"ascua_dormida", "zona": Rect2i(512, 40, 48, 20), "relatos": [
		"El suelo estaba tibio, como una cama recién dejada.",
		"Sopló sobre una piedra y la piedra bostezó.",
		"Huele a chimenea y a cuento. No vio ninguna de las dos cosas.",
		"Dejó huellas grises hasta la puerta. La Aprendiz no está contenta.",
		"Oyó un yunque a lo lejos. Cuando llegó, todavía sonaba."]},
}
## Tiempo real, aunque el juego esté cerrado. `pista`: probabilidad de volver con una.
const VIAJES: Array = [
	{"nombre": "Paseo", "min": 5, "trae": 3, "xp": 1, "pista": 0.25},
	{"nombre": "Excursión", "min": 20, "trae": 8, "xp": 3, "pista": 0.7},
	{"nombre": "Travesía", "min": 60, "trae": 18, "xp": 6, "pista": 1.0},
]
## `celda`: dónde está, en celdas de la isla. `receta`: la que enseña, si alguna.
const HALLAZGOS: Array = [
	{"id": &"cabana", "nombre": "La cabaña sin dueño", "bioma": &"forest", "celda": Vector2(24, 47), "monedas": 300, "trae": 4, "receta": &"",
		"pista": "Se vio humo de chimenea al oeste, donde acaba la senda del bosque.",
		"texto": "La puerta estaba abierta, el fuego encendido y la mesa puesta. En la pared, un dibujo de tu emporio, hecho mucho antes de que lo abrieras."},
	{"id": &"setas", "nombre": "El corro de las setas", "bioma": &"forest", "celda": Vector2(21, 68), "monedas": 200, "trae": 4, "receta": &"craft_amuleto_bellota",
		"pista": "Al sur del bosque hay un corro donde no crece la hierba alta.",
		"texto": "Nueve setas en círculo y una luz en medio. Si entras, sales por el mismo sitio, pero ha pasado un rato. Alguien dejó una receta grabada en una bellota."},
	{"id": &"trineo", "nombre": "El trineo del cartero", "bioma": &"snow", "celda": Vector2(77, 10), "monedas": 350, "trae": 4, "receta": &"craft_infusion_escarcha",
		"pista": "Un cartero no volvió del puerto. Dejó el trineo, pero no el correo.",
		"texto": "Treinta cartas de hace veinte años, todas para gente de la villa. Las repartes esa misma tarde. Una es para ti."},
	{"id": &"cueva", "nombre": "La cueva que respira", "bioma": &"snow", "celda": Vector2(56, 22.4), "monedas": 500, "trae": 5, "receta": &"",
		"pista": "Al pie del macizo de poniente sale aire templado de la roca.",
		"texto": "Dentro no hace frío. Los cristales brillan un poco más cada vez que hablas, y se apagan si te callas."},
	{"id": &"barca", "nombre": "La barca de nadie", "bioma": &"swamp", "celda": Vector2(41, 104.6), "monedas": 250, "trae": 4, "receta": &"craft_tinta_cienaga",
		"pista": "Junto a las charcas del sur hay una barca que nunca ha tocado el agua.",
		"texto": "En el fondo, un cuaderno de a bordo con un solo viaje apuntado una y otra vez. La tinta todavía brilla."},
	{"id": &"idolo", "nombre": "El que mira al mar", "bioma": &"swamp", "celda": Vector2(19, 91.5), "monedas": 400, "trae": 5, "receta": &"craft_farol_cienaga",
		"pista": "Las ranas de poniente se callan todas mirando a la misma piedra.",
		"texto": "Tiene los ojos abiertos y musgo en las cejas. Al ponerse el sol se le ilumina la cara, como si esperara un barco."},
	{"id": &"ruinas", "nombre": "La primera tienda", "bioma": &"desert", "celda": Vector2(151, 82.5), "monedas": 600, "trae": 5, "receta": &"craft_reloj_sol",
		"pista": "Entre las mesas rojas hay columnas. Alguien construyó allí hace mucho.",
		"texto": "Un mostrador de piedra, un caldero roto y una losa con precios. Vendían lo mismo que tú. El último pedido sigue sin entregar."},
	{"id": &"botella", "nombre": "El mensaje de la botella", "bioma": &"desert", "celda": Vector2(174.5, 61.5), "monedas": 250, "trae": 4, "receta": &"craft_carta_isla",
		"pista": "En la punta más al este, la marea siempre trae algo.",
		"texto": "«Si lees esto, hay otra isla. Tenemos una tienda pequeña y un gato. Escribe cuando puedas.» Por detrás, un mapa."},
]
## Sitios con nombre, repartidos por la isla entera: se apuntan al verlos y se puede
## volver a ellos. Van aparte de los hallazgos para que nadie pierda lo que da tenerlos todos.
const LUGARES: Array = [
	{"id": &"circulo", "nombre": "Las Seis que Esperan", "bioma": &"forest", "celda": Vector2(-60, -92), "monedas": 350, "trae": 4, "receta": &"",
		"texto": "Seis piedras en corro alrededor de una luz. Hay sitio para una séptima, y la hierba de ese hueco está recién pisada."},
	{"id": &"torre", "nombre": "La torre del vigía", "bioma": &"forest", "celda": Vector2(-238, 6), "monedas": 450, "trae": 5, "receta": &"",
		"texto": "Arriba hay un catalejo apuntando a tu emporio y un diario con una sola frase por día: «Hoy también han abierto»."},
	{"id": &"refugio", "nombre": "El refugio del puerto", "bioma": &"snow", "celda": Vector2(-230, -57), "monedas": 450, "trae": 5, "receta": &"",
		"texto": "La norma está clavada en la puerta: coge leña si la necesitas, deja leña si te sobra. Lleva cien años funcionando."},
	{"id": &"observatorio", "nombre": "El observatorio", "bioma": &"snow", "celda": Vector2(62, -29), "monedas": 400, "trae": 5, "receta": &"",
		"texto": "El telescopio sigue una estrella que no está en ningún mapa. Alguien le ha puesto nombre a lápiz. Es el tuyo."},
	{"id": &"palafito", "nombre": "La casa sobre el agua", "bioma": &"swamp", "celda": Vector2(2, 158), "monedas": 400, "trae": 5, "receta": &"",
		"texto": "Las luces de la ciénaga vienen aquí a dormir. Hay una cama pequeña para cada una."},
	{"id": &"campamento", "nombre": "El campamento de paso", "bioma": &"desert", "celda": Vector2(-292, 195), "monedas": 500, "trae": 5, "receta": &"",
		"texto": "La caravana se fue hace un rato o hace un siglo: el café está templado. Te dejaron una taza."},
	{"id": &"molino", "nombre": "El molino sin prisa", "bioma": &"autumn", "celda": Vector2(-173, 37), "monedas": 500, "trae": 5, "receta": &"craft_te_dorado",
		"texto": "Muele hojas en lugar de trigo, y solo cuando sopla del oeste. En la pared, la molinera apuntó cómo hacer el té."},
	{"id": &"glorieta", "nombre": "La glorieta del último baile", "bioma": &"autumn", "celda": Vector2(72, 203), "monedas": 500, "trae": 5, "receta": &"craft_corona_otono",
		"texto": "La música paró hace mucho, pero las hojas del suelo aún dan vueltas de dos en dos. En la barandilla quedó una corona a medio trenzar."},
	{"id": &"fragua", "nombre": "La fragua que no se apaga", "bioma": &"ash", "celda": Vector2(-296, 115), "monedas": 600, "trae": 5, "receta": &"craft_calientamanos",
		"texto": "Nadie la alimenta y nadie la apaga. Junto al yunque, unos guantes pequeños y el dibujo de una jaula para ascuas.",
		"luego": "Tizón dice que pases sin llamar, que con el martillo no oye. Ha puesto una silla de tu tamaño al lado del fuego."},
	{"id": &"faro", "nombre": "El faro de la otra orilla", "bioma": &"meadow", "celda": Vector2(128, 143), "monedas": 600, "trae": 0, "receta": &"craft_lacre_ascua",
		"texto": "Su luz no avisa de las rocas: contesta a otra, muy lejos, que parpadea cada noche. En el escritorio hay cartas lacradas, listas para salir."},
	# La historia de los ogros (ver Ogros): `tras`, los capítulos que hacen falta para que esté.
	{"id": &"huellas", "nombre": "Las huellas", "bioma": &"snow", "celda": Vector2(18, 6), "monedas": 200, "trae": 3, "receta": &"",
		"texto": "Desde aquí se ve el tejado del emporio. Alguien ha dejado una piedra plana para sentarse, y otra más pequeña al lado."},
	{"id": &"tiendas", "nombre": "El campamento de los ogros", "bioma": &"snow", "celda": Vector2(-22, -16), "monedas": 350, "trae": 5, "receta": &"", "tras": 1,
		"texto": "La olla siempre está al fuego y siempre sobra un plato. Le han puesto un cartel: «Para la de la tienda». Lleva canela."},
	{"id": &"tambor", "nombre": "El tambor hundido", "bioma": &"swamp", "celda": Vector2(26, 128), "monedas": 400, "trae": 5, "receta": &"", "tras": 2,
		"texto": "Las ranas han decidido que es suyo. Ensayan cada tarde y, cuando aciertan, a lo lejos alguien contesta."},
	{"id": &"trono", "nombre": "El trono de nieve", "bioma": &"snow", "celda": Vector2(-154, -50), "monedas": 500, "trae": 6, "receta": &"", "tras": 4,
		"texto": "Los braseros están encendidos. En el brazo del trono hay una taza nueva, todavía con sopa, y un cartel: «Vuelvo enseguida. He bajado»."},
	{"id": &"cima", "nombre": "La cima", "bioma": &"snow", "celda": Vector2(-178, -62), "monedas": 500, "trae": 6, "receta": &"", "tras": 5,
		"texto": "El farol se ve desde cualquier sitio de la isla. Debajo siempre hay alguien sentado, y siempre queda hueco para otro."},
]

var hallados: Array[StringName] = []
var pistas: Array[StringName] = []
var cuaderno: Array = []        ## [{quien, texto, trajo}], lo último primero
var apartado: Dictionary = {}   ## id de ítem -> cantidad que no cupo
var lugares: Array[StringName] = []     ## los que ya salen en el mapa
var visitados: Array[StringName] = []   ## los que ya contaron su historia
var criaturas: Array[StringName] = []   ## las vistas, para el álbum
var niebla: PackedByteArray = []   ## lo visto del mapa: 1 por celda de Niebla
var cofres: Array[int] = []     ## los que ya se abrieron
var repetir: bool = false       ## al volver, sale otra vez al mismo sitio
var _reloj: float = 0.0


func hallazgo(id: StringName) -> Dictionary:
	for h in HALLAZGOS:
		if h.id == id:
			return h
	return {}


func lugar(id: StringName) -> Dictionary:
	for l in LUGARES:
		if l.id == id:
			return l
	return {}


## Los que existen ya: alguno espera a que avance su historia.
func lugares_abiertos() -> Array:
	return LUGARES.filter(func(l): return SiegeManager.capitulo >= int(l.get("tras", 0)))


## Lo que se trae de ese bioma; null en la pradera, que no tiene nada propio.
func item_de(bioma: StringName) -> ItemData:
	return null if not BIOMAS.has(bioma) else load("res://data/items/%s.tres" % BIOMAS[bioma].item)


## El bioma que da este ítem; &"" si no sale de ninguno.
func bioma_de(item: ItemData) -> StringName:
	for b in BIOMAS:
		if BIOMAS[b].item == item.id:
			return b
	return &""


## Quien anda por ese bioma, o null.
func en(bioma: StringName) -> WorkerBase:
	for w in _gente():
		if w.expedicion.get("bioma", &"") == bioma:
			return w
	return null


## Los que podrían salir: la Aprendiz trabaja dentro y se queda.
func libres() -> Array:
	return _gente().filter(func(w): return w.expedicion.is_empty() and not w.is_downed())


func _gente() -> Array:
	return get_tree().get_nodes_in_group("workers").filter(func(w):
		return is_instance_valid(w) and not w.is_queued_for_deletion() and w is WorkerBase \
				and w.worker_type != GameEnums.WorkerType.APPRENTICE)


func enviar(w: WorkerBase, bioma: StringName, viaje: int) -> bool:
	if w == null or not w.expedicion.is_empty() or en(bioma) != null or SiegeManager.is_active():
		return false
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var sitio: Vector2 = Isla.sembrar(rng, BIOMAS[bioma].letra, 1, 0.0, BIOMAS[bioma].get("zona", IslaDatos.VIEJA))[0]
	var ahora: float = Time.get_unix_time_from_system()
	w.salir_de_expedicion({"bioma": bioma, "viaje": viaje, "ini": ahora,
		"fin": ahora + VIAJES[viaje].min * 60.0, "x": sitio.x, "y": sitio.y})
	cambio.emit()
	return true


## Lo llama quien vuelve, ya en casa.
func volver(w: WorkerBase, exp: Dictionary) -> void:
	var b: Dictionary = BIOMAS[exp.bioma]
	var v: Dictionary = VIAJES[int(exp.viaje)]
	var item: ItemData = item_de(exp.bioma)
	var n: int = int(v.trae) + randi() % 2 + (int(v.trae) / 4 if hallados.size() == HALLAZGOS.size() else 0)
	apartado[item.id] = int(apartado.get(item.id, 0)) + n
	w.gain_xp(v.xp)
	var texto: String = b.relatos.pick_random()
	var sin_ver: Array = HALLAZGOS.filter(func(h): return h.bioma == exp.bioma and h.id not in hallados and h.id not in pistas)
	if not sin_ver.is_empty() and randf() < v.pista:
		pistas.append(sin_ver[0].id)
		texto = sin_ver[0].pista
	cuaderno.push_front({"quien": w.worker_name, "texto": texto, "trajo": "%d %s" % [n, item.display_name]})
	cuaderno = cuaderno.slice(0, 12)
	NotificationManager.post("%s vuelve de %s con %d %s." % [w.worker_name, b.nombre, n, item.display_name], NotificationManager.Kind.REWARD)
	repartir()
	if repetir:
		enviar(w, exp.bioma, int(exp.viaje))
	cambio.emit()


## Pasa a la mochila lo apartado que quepa.
func repartir() -> void:
	for id in apartado.keys():
		var n: int = mini(apartado[id], InventoryManager.max_capacity - InventoryManager.get_total_count())
		if n > 0 and InventoryManager.add_item(load("res://data/items/%s.tres" % id), n):
			apartado[id] -= n
			if apartado[id] <= 0:
				apartado.erase(id)


func _process(delta: float) -> void:
	_reloj += delta
	if _reloj > 3.0:
		_reloj = 0.0
		if not apartado.is_empty():
			repartir()


## Un hallazgo se cobra una vez; después, su clic solo recuerda la historia.
func encontrar(id: StringName) -> bool:
	var h: Dictionary = hallazgo(id)
	if h.is_empty() or id in hallados:
		return false
	hallados.append(id)
	_cobrar(h)
	NotificationManager.post("Hallazgo: %s." % h.nombre, NotificationManager.Kind.REWARD)
	hallado.emit(id)
	cambio.emit()
	return true


func _cobrar(h: Dictionary) -> void:
	InventoryManager.devolver_monedas(h.monedas)
	var item: ItemData = item_de(h.bioma)
	if item != null:
		apartado[item.id] = int(apartado.get(item.id, 0)) + int(h.trae)
		repartir()
	if h.receta != &"":
		RecipeManager.unlock_recipe(RecipeManager.find_recipe_by_id(h.receta))


## Pone en el mapa los lugares que ya han salido de la niebla. Un solo aviso aunque
## salgan varios: a quien ya había explorado le aparecen todos de golpe.
func apuntar_lugares() -> void:
	var nuevos: Array = lugares_abiertos().filter(func(l): return l.id not in lugares and Niebla.visto(Hallazgos.sitio(l)))
	if nuevos.is_empty():
		return
	for l in nuevos:
		lugares.append(l.id)
	NotificationManager.post("En el mapa: %s." % nuevos[0].nombre if nuevos.size() == 1
			else "%d lugares nuevos en el mapa de la isla." % nuevos.size(), NotificationManager.Kind.REWARD)
	cambio.emit()


## La primera visita a un lugar da lo suyo; las demás solo cuentan la historia.
func visitar(id: StringName) -> bool:
	if lugar(id).is_empty() or id in visitados:
		return false
	visitados.append(id)
	_cobrar(lugar(id))
	cambio.emit()
	return true


func apuntar_criatura(id: StringName) -> void:
	if id in criaturas or Fauna.especie(id).is_empty():
		return
	criaturas.append(id)
	AudioManager.play_named(&"claro", 0.05)
	NotificationManager.post("Al álbum: %s." % Fauna.especie(id).nombre, NotificationManager.Kind.REWARD)
	cambio.emit()


## Un cofre da lo suyo una vez: más cuanto más lejos de casa. Devuelve lo que traía.
func abrir_cofre(i: int, donde: Vector2) -> String:
	if i in cofres:
		return ""
	cofres.append(i)
	var monedas: int = snappedi(120 + int(donde.distance_to(ZoneExpansionManager.PRADERA.get_center()) * 0.045), 10)
	var item: ItemData = item_de(BIOMAS.keys()[i % BIOMAS.size()])
	InventoryManager.devolver_monedas(monedas)
	apartado[item.id] = int(apartado.get(item.id, 0)) + 3
	repartir()
	cambio.emit()
	return "+%d monedas, +3 %s" % [monedas, item.display_name]


## Lo que trae un hallazgo, para contarlo.
func premio(h: Dictionary) -> String:
	var item: ItemData = item_de(h.bioma)
	var t: String = "+%d monedas" % h.monedas + ("" if item == null else ", +%d %s" % [h.trae, item.display_name])
	var r: RecipeData = RecipeManager.find_recipe_by_id(h.receta)
	return t if r == null else "%s y la receta: %s" % [t, r.display_name]


func get_save_state() -> Dictionary:
	return {"hallados": hallados.map(func(i): return String(i)), "pistas": pistas.map(func(i): return String(i)),
		"cuaderno": cuaderno, "apartado": apartado, "repetir": repetir,
		"niebla": Niebla.empaquetar(niebla), "cofres": cofres,
		"lugares": lugares.map(func(i): return String(i)), "visitados": visitados.map(func(i): return String(i)),
		"criaturas": criaturas.map(func(i): return String(i))}


func load_save_state(data: Dictionary) -> void:
	hallados.clear()
	pistas.clear()
	apartado.clear()
	for i in data.get("hallados", []):
		if not hallazgo(StringName(i)).is_empty():
			hallados.append(StringName(i))
	for i in data.get("pistas", []):
		if not hallazgo(StringName(i)).is_empty():
			pistas.append(StringName(i))
	var nombres := func(k: String, hay: Callable) -> Array:
		return data.get(k, []).map(func(i): return StringName(i)).filter(func(i): return not hay.call(i).is_empty())
	lugares.assign(nombres.call("lugares", lugar))
	visitados.assign(nombres.call("visitados", lugar))
	criaturas.assign(nombres.call("criaturas", Fauna.especie))
	cuaderno = data.get("cuaderno", [])
	var a: Dictionary = data.get("apartado", {})
	for i in a:
		if ResourceLoader.exists("res://data/items/%s.tres" % i):
			apartado[StringName(i)] = int(a[i])
	repetir = bool(data.get("repetir", false))
	cofres.assign(data.get("cofres", []).map(func(i): return int(i)))
	niebla = Niebla.desempaquetar(String(data.get("niebla", "")))
	for id in hallados:   # de antes de que hubiera niebla
		Niebla.revelar(Hallazgos.sitio(hallazgo(id)), 9.0)
	cambio.emit()
