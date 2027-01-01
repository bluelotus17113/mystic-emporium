class_name Charlas
extends Object
## Lo que se dicen: los ayudantes al cruzarse, la maga con ellos y los clientes en la cola.
## Cada charla es una lista de frases que se van turnando. Salen de lo que está pasando de
## verdad. Sin géneros: cualquiera puede decir cualquiera.

const SUELTAS: Array = [
	["¿Mucho lío?", "Lo justo para no aburrirme."],
	["Hoy el patio huele distinto.", "Es que has pisado algo."],
	["¿Tú sabes silbar?", "Solo cuando nadie escucha."],
	["Se me ha olvidado a qué venía.", "A hablar conmigo.", "Será eso."],
]
const SONADOR: Array = [
	["¿Y si los calderos sueñan?", "Soñarán con sopa."],
	["Hoy una nube tenía tu cara.", "¿Estaba contenta?", "Más que tú ahora."],
]
const PRACTICO: Array = [
	["He contado los pasos hasta la parcela.", "¿Y?", "Sobran dos."],
	["Si dejas eso ahí, alguien tropieza.", "Alguien ya ha tropezado."],
]
const AMIGOS: Array = [
	["¡{otro}! Te andaba buscando.", "Pues ya me tienes."],
	["¿Hoy también juntos?", "¿Con quién, si no?"],
	["Te he guardado el mejor sitio.", "Sabía que lo harías."],
]
const ESTACION: Array = [
	[["Ya hay flores en el camino.", "He pisado una sin querer.", "Te ha visto."]],
	[["Qué calor.", "En el pozo se está mejor."]],
	[["Las hojas no paran de caer.", "Así no hay quien barra."]],
	[["Se me congelan las orejas.", "Las tuyas dan para dos bufandas."]],
]
const OGROS: Array = [
	["cuando los ogros vinieron por primera vez", ["¿Oíste a los ogros?", "Uno se disculpó al pisarme."]],
	["cuando defendimos el huerto a oscuras", ["Aún sueño con aquella noche.", "Yo también. Pero en la mía ganamos antes."]],
	["cuando los ogros se pusieron a bailar", ["No se me va el ritmo del tambor.", "Pum, pum… Gracias. Ahora a mí tampoco."]],
	["cuando vinieron los ogros con coraza", ["Los de la coraza pesaban lo suyo.", "Y luego ayudaron a recoger."]],
	["cuando vino el Ogro Rey", ["¿Viste al Ogro Rey?", "Repitió sopa. Dos veces."]],
	["cuando se encendió el farol de la cima", ["De noche se ve el farol de la cima.", "Duermo mejor desde que está."]],
]

static var _dichas: Array = []


## Dos ayudantes que se cruzan.
static func ayudantes(a: WorkerBase, b: WorkerBase) -> Array:
	var l: Array = []
	for o in OrderManager.get_active_orders():
		if not o.completed and o.data != null and o.data.requested_item != null:
			var d := {"cliente": AlbumManager.nombre(o.skin), "cosa": o.data.requested_item.display_name, "n": o.data.requested_quantity}
			l.append(["{cliente} espera: {cosa}, ×{n}.".format(d), "Pues no nos quedemos de charla."])
			l.append(["¿Qué quería {cliente}?".format(d), "{cosa}. Lo de siempre corre prisa.".format(d)])
			break
	if InventoryManager.get_total_count() >= InventoryManager.max_capacity * 0.95:
		l.append(["No cabe nada más en la bolsa.", "Y mira que le dije: otro cofre."])
	var r: ResearchData = ResearchManager.get_active()
	if r != null:
		l.append(["Dicen que estudiamos «%s»." % r.display_name, "¿Estudiamos? Yo llevo piedras."])
	if CalendarManager.is_night():
		l.append(["¿Tú no duermes?", "Estoy en ello. De pie."])
	l.append_array(ESTACION[CalendarManager.current_season])
	for g in a.get_tree().get_nodes_in_group("pets"):
		if g.global_position.distance_to(a.global_position) < 260.0:
			l.append(["El gato me mira.", "Eres tú quien lo mira.", "Ha empezado él."])
			break
	if SiegeManager.capitulo > 0:
		l.append(OGROS[mini(SiegeManager.capitulo, OGROS.size()) - 1][1])
	l.append_array(SONADOR if a._vida.sonador() else PRACTICO)
	l.append_array(SUELTAS)
	if a._vida.es_amigo(b._vida):
		l.append_array(AMIGOS)
		var mem: Array = a._vida.recuerdos.filter(func(m): return m.peso > 1)
		if not mem.is_empty():
			l.append(["¿Te acuerdas de %s?" % mem.pick_random().texto, "Lo cuentas cada semana.", "Porque es bueno."])
	return _una(l, b.worker_name)


## Evita repetir las últimas.
static func _una(l: Array, otro: String) -> Array:
	var frescas: Array = l.filter(func(c): return c[0] not in _dichas)
	var c: Array = (frescas if not frescas.is_empty() else l).pick_random()
	_dichas.append(c[0])
	if _dichas.size() > 8:
		_dichas.pop_front()
	return c.map(func(f): return f.replace("{otro}", otro))


static func te(de: WorkerBase, para: WorkerBase) -> Array:
	return [["Siéntate un momento, %s. Té." % para.worker_name, "Justo lo que me hacía falta."],
		["Tienes cara de necesitar esto.", "¿Tanto se nota?", "Se nota desde el pozo."],
		["Bebe. Yo te cubro.", "Te debo una, %s." % de.worker_name]].pick_random()


## 0 y 1 son los dos; 2, la maga.
static func paces(a: WorkerBase, b: WorkerBase, maga: bool) -> Array:
	var l: Array = []
	if maga:
		l.append([2, "Traigo té. De aquí no se va nadie sin hablar."])
		l.append([0, "Me dolió, y no lo dije." if a._vida.emocional() else "Lo he pensado. No tenía razón."])
	else:
		l.append([0, "¿Está libre?"])
		l.append([1, "…Sí. Siéntate."])
		l.append([0, "Ya no me acuerdo de por qué estábamos así."])
	l.append([1, "Yo también te echaba de menos." if b._vida.emocional() else "Yo tampoco la tenía toda."])
	l.append([0, "¿Empezamos otra vez?"])
	l.append([1, "Hola. Soy %s." % b.worker_name])
	return l


static func maga_saluda(w: WorkerBase) -> Array:
	var v: VidaSocial = w._vida
	var n: String = w.worker_name
	var l: Array = [["¡Buenas, %s!" % n, "¡Buenas, jefa!"], ["¿Qué tal va eso, %s?" % n, "Va, que no es poco."]]
	if w.energy < 0.35:
		l = [["%s, descansa un poco." % n, "Cinco minutos más."]]
	elif v.maga >= VidaSocial.UMBRAL_AMIGO:
		l = [["¡%s! Alegras el día." % n, "Lo mismo digo, jefa."],
			["¿Te he dicho hoy que eres genial, %s?" % n, "Dos veces. Sigue."]]
	elif w.level >= WorkerBase.MAX_LEVEL:
		l.append(["%s, no sé qué haría sin ti." % n, "Más pociones moradas, seguro."])
	return l.pick_random()


static func maga_felicita(w: WorkerBase) -> Array:
	return [["¡Muy bien, %s! Ya vas por el nivel %d." % [w.worker_name, w.level], "¡Gracias, jefa!"],
		["¡Lo he visto, %s! Nivel %d." % [w.worker_name, w.level], "¿De verdad? ¡Lo ha visto!"]].pick_random()


## ── Los clientes, en la cola ────────────────────────────────────────────

const CLIENTES: Array = [
	["¿Lleva mucho esperando?", "Lo que tarda una poción en enfriarse."],
	["Dicen que aquí lo hacen todo a mano.", "A mano y a cucharón."],
	["Qué bien huele.", "Huele a morado."],
	["¿Viene de lejos?", "De donde acaba el camino. Y un poco más."],
]
const REENCUENTRO: Array = [
	["¡Anda, {otro}! Otra vez por aquí.", "Ya empezaba a pensar que vivía en esta cola."],
	["¡{otro}! ¿Lo de siempre?", "Lo de siempre. ¿Y usted?", "También."],
]
## De uno en concreto, con quien sea.
const DE_UNO: Dictionary = {
	&"npc_bardo": ["♪ Hay una tienda en la colina… ♪", "¿Esa se la sabe entera?", "Ahora viene lo mejor. ♪"],
	&"npc_periodista": ["¿Alguna noticia?", "He visto un gato.", "Eso va en portada."],
	&"ogro_migas": ["Perdón. ¿Ocupo mucho?", "Un poco. Pero da sombra."],
	&"npc_fantasma": ["Bú.", "Salud."],
	&"npc_nino_curioso": ["¿Por qué tiene esa cara?", "Es la que había."],
}
## De una pareja: habla primero el de la izquierda.
const DE_DOS: Dictionary = {
	"ogro_migas|npc_aldeano": ["Me gustan sus nabos.", "¡Eras tú el del huerto!", "Dejé una nota."],
	"ogro_migas|npc_cocinero": ["Lo de la sopa, ¿es difícil?", "Ven mañana. Trae un cazo grande."],
	"npc_vampiro|npc_hombre_lobo": ["Hermosa luna la de anoche.", "No me hable de la luna."],
	"npc_caballero|npc_ladron": ["Caballero, mi bolsa.", "Se le había caído. Hacia mí."],
	"npc_princesa|npc_principe": ["Ha vuelto a dejarse la corona.", "Pesa. Y usted la lleva mejor."],
	"npc_elfo_oscuro|npc_elfo_bosque": ["Demasiado sol.", "Son las siete de la tarde.", "Por eso."],
	"npc_esqueleto|npc_doctor": ["Doctor, me cruje todo.", "En su caso es buena señal."],
	"npc_enano_forjador|npc_orco_mercenario": ["Ese filo está hecho una pena.", "Ese filo es mi hermano.", "Tráigalo el martes."],
	"npc_rey|npc_reina": ["¿Hacemos cola?", "Hacemos cola, Baldo."],
	"npc_angel|npc_demonio_menor": ["¿Usted por aquí?", "El ambiente es neutral."],
}


## `veces`: las que ya han hablado estos dos. Devuelve también quién empieza.
static func clientes(a: StringName, b: StringName, veces: int) -> Dictionary:
	for par in [[a, b], [b, a]]:
		var clave: String = "%s|%s" % par
		if DE_DOS.has(clave) and (veces == 0 or randf() < 0.4):
			return {"primero": par[0], "frases": DE_DOS[clave]}
	if veces > 0 and randf() < 0.5:
		return {"primero": a, "frases": _una(REENCUENTRO, AlbumManager.nombre(b))}
	for par in [[a, b], [b, a]]:
		if DE_UNO.has(par[0]) and randf() < 0.6:
			return {"primero": par[0], "frases": DE_UNO[par[0]]}
	return {"primero": a, "frases": _una(CLIENTES, AlbumManager.nombre(b))}
