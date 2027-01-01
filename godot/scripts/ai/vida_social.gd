class_name VidaSocial
extends Node
## Toda la vida social de un ayudante: saludos al cruzarse, charlas y reuniones
## en los bancos. Vive como hijo del worker y guarda su propio estado.
##
## Se extrajo de `worker_base.gd` cuando ese fichero llegó a 1050 líneas con
## recolección, energía, descanso, sueño, siestas, combate, guardado, menú
## contextual y esto encima. Cada añadido social le sumaba diez o veinte líneas
## más a un sitio donde un fallo rompe cuatro sistemas a la vez y en silencio.
##
## El worker le delega y le pregunta; no conoce los detalles.

const GREET_RADIUS: float = 28.0
const GREET_COOLDOWN: float = 12.0
const GREET_EMOTES: Array = ["👋", "♪", "😀", "🤝"]
const CHAT_EMOTES: Array = ["😄", "💬", "♪", "🤝", "✨", "😆", "👍"]

## Encuentros para ser amigos. Medido jugando: unos dos cada 5 minutos, así que un par
## normal tarda un cuarto de hora y uno compatible (suma de dos en dos), la mitad.
const UMBRAL_AMIGO: int = 6
const AMIGO_EMOTES: Array = ["💕", "🌟", "😊", "💖"]

## Personalidad MBTI por ejes. Cuatro bits al azar al nacer: con etiquetas harían
## falta 16×16=256 combinaciones de pareja; con ejes, la afinidad sale sola.
##   E/I  extrovertido / introvertido    (false=E, true=I)
##   S/N  sensorial / intuitivo          (false=S, true=N)
##   T/F  racional / emocional           (false=T, true=F)
##   J/P  planificador / espontáneo      (false=J, true=P)
const AFINIDAD_CONFLICTO_MAX: int = 0   ## ningún eje en común → choque (1 pareja de 16)
const UMBRAL_CONFLICTO: int = 8          ## roces para reñir: algo más que para ser amigos
const UMBRAL_DE_ANTES: int = 20          ## el que había en las partidas sin «paces»
const CONFLICTO_EMOTES: Array = ["💢", "😤", "💥", "😠"]
const ATREVERSE: float = 0.2              ## de cada vez que su banco lo ocupa alguien con quien riñó
const AFINIDAD_ALTA: int = 3             ## 3+ ejes → amistad ×2 más rápida
const INC_AFINIDAD_ALTA: int = 2         ## extra por encuentro con afinidad alta

## Al elegir destino de paseo, cuántas veces se va a un banco: quien es sociable, una
## de cada tres; quien es reservado, de vez en cuando. Trabajando, una pausa cada tanto.
const PROB_SOCIAL: float = 0.3
const PROB_RESERVADO: float = 0.12
const PAUSA: float = 180.0
const PAUSA_RESERVADO: float = 360.0
const SOCIAL_MIN: float = 6.0
const SOCIAL_MAX: float = 12.0

var _w: Node2D = null            ## el ayudante del que cuelgo
var _greet_cd: float = 0.0
var _greet_scan: float = 0.0
var _chat_pause: float = 0.0     ## segundos parado charlando
var _punto: Node2D = null        ## banco ocupado, para soltarlo al irse
var _uid: String = ""           ## identificador único para la memoria de amistad
var _memoria: Dictionary = {}   ## uid del compañero → nº de encuentros
var _roces: Dictionary = {}     ## uid del compañero → nº de conflictos
var _paces: Dictionary = {}     ## uid de con quien riñó y lo arregló: ya no vuelven a las andadas
var recuerdos: Array = []       ## [{id, texto, dia, peso}], de más viejo a más nuevo
var maga: int = 0               ## trato con la maga, en la misma medida que los demás
var _pausa: float = 0.0         ## lo que falta para la próxima
var _te: float = 0.0            ## lo que falta para que alguien pueda volver a traerle té
var _eje_ei: bool = false       ## false=E, true=I
var _eje_sn: bool = false       ## false=S, true=N
var _eje_tf: bool = false       ## false=T, true=F
var _eje_jp: bool = false       ## false=J, true=P


static func crear(worker: Node2D) -> VidaSocial:
	var v := VidaSocial.new()
	v.name = "VidaSocial"
	v._w = worker
	## Identificador único: randi() + ticks. Suficiente para los ~40 workers
	## máximos de una partida. Se guarda y se carga para que la amistad sobreviva.
	v._uid = "%x%x" % [randi(), Time.get_ticks_usec()]
	v._eje_ei = randi() & 1 == 1
	v._eje_sn = randi() & 1 == 1
	v._eje_tf = randi() & 1 == 1
	v._eje_jp = randi() & 1 == 1
	v._pausa = randf_range(0.4, 1.0) * v._cada_pausa()
	v.recordar(&"llegada", "cuando llegué al emporio", 1)
	worker.add_child(v)
	return v


## --- Lo que el worker pregunta ---------------------------------------------

## ¿Está parado charlando? El worker congela su movimiento mientras sea true.
func esta_charlando() -> bool:
	return _chat_pause > 0.0


func consumir_charla(delta: float) -> void:
	_chat_pause = maxf(0.0, _chat_pause - delta)


## --- Saludos al cruzarse ----------------------------------------------------

## Se llama cada frame. Si pasa cerca de otro ayudante y no está en enfriamiento,
## arranca una charla.
func tick_saludos(delta: float) -> void:
	_te -= delta
	_pausa -= delta
	_greet_cd -= delta
	_greet_scan -= delta
	if _greet_cd > 0.0 or _greet_scan > 0.0:
		return
	_greet_scan = 0.4
	if _w.velocity.length_squared() < 4.0:
		return   # solo saluda quien va caminando: parados no se abordan
	for otro in _w.get_tree().get_nodes_in_group("workers"):
		if otro == _w or not is_instance_valid(otro) or not (otro as Node2D).visible:
			continue
		if _w.global_position.distance_to((otro as Node2D).global_position) < (GREET_RADIUS if _eje_ei else GREET_RADIUS * 1.5):
			_iniciar(otro)
			return


func _iniciar(otro: Node) -> void:
	_registrar_encuentro(otro)
	var otro_vs := _vs_de(otro)
	var reñidos: bool = otro_vs != null and enemistado_con(otro_vs)
	_greet_cd = GREET_COOLDOWN
	var pos_otro: Vector2 = (otro as Node2D).global_position
	if reñidos:
		# Se dan la ESPALDA y se apartan. Antes hacían el mismo gesto que al
		# saludarse —girarse el uno hacia el otro y pararse— y solo cambiaba el
		# emoji: desde lejos no se distinguía una riña de una charla.
		_chat_pause = randf_range(0.3, 0.5)   # se paran menos: no hay conversación
		_w._face_toward(_w.global_position * 2.0 - pos_otro)
		_w._puff_mood(CONFLICTO_EMOTES[randi() % CONFLICTO_EMOTES.size()])
		_apartarse_de(pos_otro)
		if otro.has_method("_receive_chat"):
			otro._receive_chat(_w.global_position)   # el otro también reacciona
		return
	# Hablar de verdad, solo si hay alguien mirando y nadie más está en ello.
	if otro_vs != null and otro.disponible() and Charla.libre(_w):
		var c := Charla.empezar([_w, otro], Charlas.ayudantes(_w, otro))
		pararse(c.dura())
		otro_vs.pararse(c.dura())
		_w._face_toward(pos_otro)
		otro._face_toward(_w.global_position)
		return
	_chat_pause = randf_range(0.8, 1.2)
	_w._face_toward(pos_otro)
	_w._puff_mood(_pick_greet_emote(otro))
	_seguir(randf_range(0.5, 0.8))
	if otro.has_method("_receive_chat"):
		otro._receive_chat(_w.global_position)


## Respuesta cuando otro nos aborda. La llama el worker, que es quien recibe el
## mensaje: así el contrato con quien saluda no cambia al mover esto de sitio.
func responder(desde: Vector2) -> void:
	if _chat_pause > 0.0:
		return
	_greet_cd = GREET_COOLDOWN
	# Si quien le aborda es su enemigo, el que responde también se aparta. Sin esto
	# la riña se veía a medias: uno huía y el otro se quedaba mirándole marcharse.
	if _enemigo_cerca_de(desde):
		_chat_pause = randf_range(0.3, 0.5)
		_w._face_toward(_w.global_position * 2.0 - desde)
		_w._puff_mood(CONFLICTO_EMOTES[randi() % CONFLICTO_EMOTES.size()])
		_apartarse_de(desde)
		return
	_chat_pause = randf_range(0.8, 1.2)
	_w._face_toward(desde)
	_seguir(randf_range(0.25, 0.5))


## ¿El que me aborda desde `desde` es alguien con quien estoy reñido? Se resuelve
## por posición porque `_receive_chat` solo transmite un punto, no el nodo.
func _enemigo_cerca_de(desde: Vector2) -> bool:
	for w in _w.get_tree().get_nodes_in_group("workers"):
		if w == _w or not is_instance_valid(w):
			continue
		if (w as Node2D).global_position.distance_to(desde) > 4.0:
			continue
		var ovs := _vs_de(w)
		if ovs != null and enemistado_con(ovs):
			return true
	return false


## Suelta otra burbuja tras un retardo: es el "ida y vuelta" que hace que la
## charla parezca una conversación y no dos monólogos simultáneos.
func _seguir(delay: float) -> void:
	var t := _w.get_tree().create_timer(delay)
	t.timeout.connect(func() -> void:
		if is_instance_valid(self) and is_instance_valid(_w):
			_w._puff_mood(CHAT_EMOTES[randi() % CHAT_EMOTES.size()]))


## --- Memoria de amistad ----------------------------------------------------

## Suma un encuentro con otro ayudante. Lo apunta en los dos lados para que la
## cuenta sea simétrica: si A saluda a B, ambos se recuerdan mutuamente.
func _registrar_encuentro(otro: Node) -> void:
	var otro_vs := _vs_de(otro)
	if otro_vs == null:
		return
	var af := afinidad_con(otro_vs)
	var otro_uid: String = otro_vs._uid
	if enemistado_con(otro_vs):
		return   # de ahí ya solo se sale hablándolo (Mediacion)
	# Ningún eje en común → esto es un choque, no un saludo. Salvo que ya lo hablaran.
	var choca: bool = af <= AFINIDAD_CONFLICTO_MAX and not _paces.has(otro_uid)
	if not choca and int(_roces.get(otro_uid, 0)) > 0:   # lo que quedara de antes se va pasando
		_roces[otro_uid] -= 1
		otro_vs._roces[_uid] = _roces[otro_uid]
		return
	if choca:
		var antes_r: int = _roces.get(otro_uid, 0)
		_roces[otro_uid] = antes_r + 1
		otro_vs._roces[_uid] = otro_vs._roces.get(_uid, 0) + 1
		_avisar_si_cruza(antes_r, antes_r + 1, UMBRAL_CONFLICTO, otro, false)
		return
	# Amistad normal, acelerada si comparten 3 o 4 ejes.
	var inc: int = INC_AFINIDAD_ALTA if af >= AFINIDAD_ALTA else 1
	var antes_m: int = _memoria.get(otro_uid, 0)
	_memoria[otro_uid] = antes_m + inc
	otro_vs._memoria[_uid] = otro_vs._memoria.get(_uid, 0) + inc
	_avisar_si_cruza(antes_m, antes_m + inc, UMBRAL_AMIGO, otro, true)


## Avisa al jugador SOLO en el momento exacto en que la cuenta cruza el umbral.
##
## Sin esto, todo el sistema social ocurre en segundo plano y el jugador solo se
## entera si abre el menú del ayudante correcto en el momento correcto. Enterarse
## de que dos se han hecho amigos es la mitad de la gracia.
##
## Avisa solo QUIEN INICIA el saludo, no los dos: `_registrar_encuentro` escribe en
## ambos lados, y notificar desde los dos daría el mensaje por duplicado.
func _avisar_si_cruza(antes: int, ahora: int, umbral: int, otro: Node, amistad: bool) -> void:
	if antes >= umbral or ahora < umbral:
		return
	var yo: String = String(_w.get("worker_name"))
	var el: String = String(otro.get("worker_name"))
	if amistad:
		recordar(&"amistad", "cuando %s y yo nos hicimos amigos" % el, 3)
		_vs_de(otro).recordar(&"amistad", "cuando %s y yo nos hicimos amigos" % yo, 3)
		NotificationManager.post("%s y %s se han hecho amigos." % [yo, el],
			NotificationManager.Kind.SUCCESS)
	else:
		NotificationManager.post("%s y %s han reñido. Desde su menú puedes hacer que hagan las paces." % [yo, el],
			NotificationManager.Kind.WARNING)


## Emoji de saludo: normal o de amigo según el historial con este compañero.
func _pick_greet_emote(otro: Node) -> String:
	var otro_vs := _vs_de(otro)
	if otro_vs == null:
		return GREET_EMOTES[randi() % GREET_EMOTES.size()]
	# Enemistados: emoji de conflicto pase lo que pase.
	if _roces.get(otro_vs._uid, 0) >= UMBRAL_CONFLICTO:
		return CONFLICTO_EMOTES[randi() % CONFLICTO_EMOTES.size()]
	# Amigos: emoji cálido.
	if _memoria.get(otro_vs._uid, 0) >= UMBRAL_AMIGO:
		return AMIGO_EMOTES[randi() % AMIGO_EMOTES.size()]
	# Afinidad baja sin llegar al umbral de conflicto → todavía es un roce.
	if afinidad_con(otro_vs) <= AFINIDAD_CONFLICTO_MAX and not _paces.has(otro_vs._uid):
		return CONFLICTO_EMOTES[randi() % CONFLICTO_EMOTES.size()]
	return GREET_EMOTES[randi() % GREET_EMOTES.size()]


## Fija los cuatro ejes desde fuera. La usa el contrato: el jugador ve el carácter
## en la ficha ANTES de fichar, así que el ayudante tiene que nacer con ese y no con
## otro sorteado aparte.
func fijar_ejes(ei: bool, sn: bool, tf: bool, jp: bool) -> void:
	_eje_ei = ei
	_eje_sn = sn
	_eje_tf = tf
	_eje_jp = jp


## Los cuatro ejes como diccionario, para meterlos en la ficha de un candidato.
static func sortear_ejes() -> Dictionary:
	return {"ei": randi() & 1 == 1, "sn": randi() & 1 == 1,
			"tf": randi() & 1 == 1, "jp": randi() & 1 == 1}


## Siglas a partir de unos ejes sueltos, sin necesitar un ayudante vivo.
static func sigla_de(e: Dictionary) -> String:
	return ("I" if e.get("ei", false) else "E") + ("N" if e.get("sn", false) else "S") \
		+ ("F" if e.get("tf", false) else "T") + ("P" if e.get("jp", false) else "J")


## Busca el componente VidaSocial de otro worker.
func _vs_de(worker: Node) -> VidaSocial:
	return worker.get_node_or_null("VidaSocial") as VidaSocial


## --- Personalidad MBTI por ejes --------------------------------------------

## Siglas: cuatro letras a partir de los ejes (ej. "INTJ").
func sigla() -> String:
	var s := ""
	s += "I" if _eje_ei else "E"
	s += "N" if _eje_sn else "S"
	s += "F" if _eje_tf else "T"
	s += "P" if _eje_jp else "J"
	return s


## Ejes compartidos con otro ayudante: 0 (opuestos) a 4 (idénticos).
func afinidad_con(otro: VidaSocial) -> int:
	var n := 0
	if _eje_ei == otro._eje_ei: n += 1
	if _eje_sn == otro._eje_sn: n += 1
	if _eje_tf == otro._eje_tf: n += 1
	if _eje_jp == otro._eje_jp: n += 1
	return n


## ¿Hay enemistad declarada con este otro?
func enemistado_con(otro: VidaSocial) -> bool:
	return _roces.get(otro._uid, 0) >= UMBRAL_CONFLICTO


## ¿Hay algún enemigo cerca? El worker lo consulta para aplicarse una
## penalización de velocidad mientras esté rodeado de conflictos.
func rodeado_de_enemigos(radio: float = 200.0) -> bool:
	return enemigo_cercano(radio) != null


## El primer enemistado dentro del radio, o null.
func enemigo_cercano(radio: float = 200.0) -> Node2D:
	for w in _w.get_tree().get_nodes_in_group("workers"):
		if w == _w or not is_instance_valid(w):
			continue
		if _w.global_position.distance_to((w as Node2D).global_position) > radio:
			continue
		var ovs := _vs_de(w)
		if ovs != null and enemistado_con(ovs):
			return w
	return null


## --- Persistencia ----------------------------------------------------------

func get_save_state() -> Dictionary:
	return {
		"uid": _uid,
		"memoria": _memoria.duplicate(),
		"ejes": [_eje_ei, _eje_sn, _eje_tf, _eje_jp],
		"roces": _roces.duplicate(),
		"paces": _paces.keys(),
		"recuerdos": recuerdos.duplicate(true),
		"maga": maga,
	}


func load_save_state(data: Dictionary) -> void:
	if data.is_empty():
		return
	_uid = str(data.get("uid", _uid))
	_memoria = {}
	var mem: Dictionary = data.get("memoria", {})
	for k in mem.keys():
		_memoria[str(k)] = int(mem[k])
	var ejes: Array = data.get("ejes", [])
	if ejes.size() >= 4:
		_eje_ei = bool(ejes[0]); _eje_sn = bool(ejes[1])
		_eje_tf = bool(ejes[2]); _eje_jp = bool(ejes[3])
	_roces = {}
	var roc: Dictionary = data.get("roces", {})
	for k in roc.keys():
		_roces[str(k)] = int(roc[k])
		# Con el umbral de ahora reñirían de golpe quienes solo habían tenido roces.
		if not data.has("paces") and int(roc[k]) < UMBRAL_DE_ANTES:
			_roces[str(k)] = int(roc[k]) * UMBRAL_CONFLICTO / UMBRAL_DE_ANTES
	_paces = {}
	for k in data.get("paces", []):
		_paces[str(k)] = true
	recuerdos = []
	for m in data.get("recuerdos", []):
		recuerdos.append({"id": StringName(m.id), "texto": str(m.texto), "dia": int(m.dia), "peso": int(m.peso)})
	maga = int(data.get("maga", 0))


## --- Reuniones en los bancos ------------------------------------------------

## ¿Se va a un banco en vez de a un punto al azar? Devuelve dónde plantarse y
## cuánto quedarse, o un `activo: false` si no toca.
##
## Se llama desde el paseo, que es tiempo ya perdido, y en la pausa (`seguro`).
func buscar_reunion(seguro: bool = false) -> Dictionary:
	if _punto != null or (not seguro and randf() >= (PROB_RESERVADO if _eje_ei else PROB_SOCIAL)):
		return {"activo": false}
	var p: Node2D = _banco_con_amigo()
	if p == null:
		p = PuntoSocial.mas_cercano(_w.global_position)
	if p == null or not p.has_method("enter"):
		return {"activo": false}
	# No se sienta donde ya hay alguien con quien está reñido. Muy de vez en cuando se
	# atreve, y entonces lo hablan.
	var rival: WorkerBase = _enemigo_en(p)
	if rival != null:
		if randf() < ATREVERSE and Mediacion.pega(_w, rival) == "":
			Mediacion.empezar(_w, rival, false)
		return {"activo": false}
	# Quien es reservado descansa a solas, salvo con sus amigos.
	if _eje_ei and p.ocupantes().any(func(o): return not es_amigo(_vs_de(o))):
		return {"activo": false}
	_punto = p
	_w._puff_mood(CHAT_EMOTES[randi() % CHAT_EMOTES.size()])
	return {
		"activo": true,
		"destino": p.enter(_w),
		"duracion": randf_range(SOCIAL_MIN, SOCIAL_MAX),
	}


## Suelta el banco. Sin esto, quien se va a recolectar deja su plaza tomada y el
## banco acaba "lleno" sin nadie sentado.
func soltar() -> void:
	if _punto == null:
		return
	if is_instance_valid(_punto) and _punto.has_method("leave"):
		_punto.leave(_w)
	_punto = null


func _exit_tree() -> void:
	soltar()


## --- Para enseñarlo en pantalla --------------------------------------------

## El carácter en palabras. Cada una se ve en lo que hace: sociable o reservado, en los
## bancos y al descansar; soñador o práctico, en por dónde pasea; sensible o sensato, en a
## quién ayuda; previsor o espontáneo, en lo que trae cuando nadie pide nada.
func caracter() -> String:
	return "%s, %s, %s y %s" % ["reservado" if _eje_ei else "sociable", "soñador" if _eje_sn else "práctico",
		"sensible" if _eje_tf else "sensato", "espontáneo" if _eje_jp else "previsor"]


## Relaciones con los compañeros que siguen en la isla, para el menú: primero las
## riñas (son las que cuestan producción), luego los amigos y después lo que está
## a medias, de más a menos avanzado. `valor` llega como mucho a `umbral`.
func relaciones() -> Array:
	var out: Array = []
	for w in _w.get_tree().get_nodes_in_group("workers"):
		if w == _w or not is_instance_valid(w):
			continue
		var ovs := _vs_de(w)
		if ovs == null:
			continue
		var roces: int = _roces.get(ovs._uid, 0)
		var trato: int = _memoria.get(ovs._uid, 0)
		# Una pareja solo suma en una de las dos cuentas, según su afinidad. Si
		# hubiera de ambas, manda la riña: es la que tiene consecuencias.
		var rina: bool = roces > 0
		var valor: int = roces if rina else trato
		if valor <= 0:
			continue
		var umbral: int = UMBRAL_CONFLICTO if rina else UMBRAL_AMIGO
		out.append({
			"nombre": String(w.get("worker_name")),
			"rina": rina,
			"firme": valor >= umbral,
			"valor": mini(valor, umbral),
			"umbral": umbral,
		})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if a.firme != b.firme:
			return a.firme
		if a.firme and a.rina != b.rina:
			return a.rina
		var ra: float = float(a.valor) / float(a.umbral)
		var rb: float = float(b.valor) / float(b.umbral)
		if not is_equal_approx(ra, rb):
			return ra > rb
		return a.nombre < b.nombre)   # desempate fijo: si no, las filas bailan
	if maga > 0:
		out.push_front({"nombre": "La maga", "rina": false, "firme": maga >= UMBRAL_AMIGO,
			"valor": mini(maga, UMBRAL_AMIGO), "umbral": UMBRAL_AMIGO})
	return out


## --- Que la riña se vea -----------------------------------------------------

## Cuánto se aparta un ayudante al toparse con alguien con quien está reñido.
const APARTARSE: float = 90.0

## Manda al ayudante a pasear en dirección contraria al otro. Es lo que convierte
## la enemistad en algo que se MIRA: dos que se evitan por el patio se leen sin
## abrir ningún menú, mientras que un emoji dura medio segundo y te lo pierdes.
func _apartarse_de(pos_otro: Vector2) -> void:
	soltar()   # si iba a un banco, ya no: no se sienta al lado de quien le cae mal
	var huida: Vector2 = (_w.global_position - pos_otro).normalized()
	if huida == Vector2.ZERO:
		huida = Vector2.RIGHT
	var destino: Vector2 = _w.global_position + huida * APARTARSE
	# Recortar contra la zona, igual que hace _pick_wander_target. Sin esto, dos
	# reñidos que se cruzan junto al borde se mandan andando fuera de la isla: no
	# hay colisionadores en el mundo, así que nada los frena.
	var rect: Rect2 = GridManager.get_zone_rect_at(_w.get("_home_position"))
	if rect.size != Vector2.ZERO:
		destino = WorkerBase._recortar(destino, rect, WorkerBase.WANDER_MARGEN)
	_w.set("_wander_target", destino)
	_w.set("_wander_timer", randf_range(2.0, 3.5))


## Con quién está reñido de los que hay en ese banco, o null.
func _enemigo_en(punto: Node2D) -> WorkerBase:
	for w in punto.ocupantes():
		if w != _w and enemistado_con(_vs_de(w)):
			return w
	return null


func _banco_con_amigo() -> Node2D:
	for w in amigos(420.0):
		if w._vida._punto != null and is_instance_valid(w._vida._punto) and w._vida._punto.has_room():
			return w._vida._punto
	return null


## --- Amigos ------------------------------------------------------------------

func es_amigo(otro: VidaSocial) -> bool:
	return otro != null and int(_memoria.get(otro._uid, 0)) >= UMBRAL_AMIGO and not enemistado_con(otro)


func amigos(radio: float = INF) -> Array:
	return _w.get_tree().get_nodes_in_group("workers").filter(func(w):
		return w != _w and is_instance_valid(w) and es_amigo(_vs_de(w)) and w.global_position.distance_to(_w.global_position) < radio)


func sonador() -> bool:
	return _eje_sn


func emocional() -> bool:
	return _eje_tf


func espontaneo() -> bool:
	return _eje_jp


func pararse(cuanto: float) -> void:
	_chat_pause = maxf(_chat_pause, cuanto)
	_greet_cd = maxf(_greet_cd, GREET_COOLDOWN + cuanto)


## No puede más: alguien que le aprecie deja lo suyo y le lleva un té. Un amigo siempre;
## quien es sensible, a cualquiera con quien no riña.
func pedir_ayuda() -> void:
	if _te > 0.0 or CalendarManager.is_night():
		return
	var mejor: WorkerBase = null
	var cerca: float = 320.0
	for w in _w.get_tree().get_nodes_in_group("workers"):
		if w == _w or not w.disponible() or w._resting or w._napping or w.energy < 0.3 \
				or not (es_amigo(w._vida) or (w._vida.emocional() and not enemistado_con(w._vida))) \
				or GridManager.get_zone_rect_at(w.global_position) != GridManager.get_zone_rect_at(_w.global_position):
			continue
		var d: float = w.global_position.distance_to(_w.global_position)
		if d < cerca:
			cerca = d
			mejor = w
	if mejor == null:
		return
	_te = 150.0
	var espera: float = cerca / (mejor.move_speed * WorkerBase.PRISA) + 2.0
	pararse(espera)
	mejor.llevar_te(_w, espera + 1.0)


## Lo bien que descansa fuera de casa: cada cual a su manera.
func descanso() -> float:
	var solo: bool = not _w.get_tree().get_nodes_in_group("workers").any(func(w):
		return w != _w and w.visible and w.global_position.distance_to(_w.global_position) < 90.0)
	return 1.35 if solo == _eje_ei else 1.0


func _cada_pausa() -> float:
	return PAUSA_RESERVADO if _eje_ei else PAUSA


## ¿Le toca sentarse un rato? No si se le acaba la paciencia a quien espera lo que trae.
func toca_pausa() -> bool:
	if _pausa > 0.0 or CalendarManager.is_night():
		return false
	if _w._tipos().any(func(t): return int(Demanda.de(t).get("pedidos", 0)) > 0) \
			and OrderManager.get_active_orders().any(func(o): return Demanda._paciencia(o) < 0.5):
		_pausa = 20.0
		return false
	_pausa = _cada_pausa()
	return true


## Sin banco, la pausa es acercarse a alguien: a un amigo antes que a nadie. null si no hay.
func a_quien_ver() -> WorkerBase:
	var sala: Rect2 = GridManager.get_zone_rect_at(_w.global_position)
	var hay: Array = _w.get_tree().get_nodes_in_group("workers").filter(func(w):
		return w != _w and w.disponible() and not enemistado_con(w._vida) and sala.has_point(w.global_position) \
				and w.global_position.distance_to(_w.global_position) < 700.0)
	var suyos: Array = hay.filter(func(w): return es_amigo(w._vida))
	if not suyos.is_empty():
		return suyos.pick_random()
	return hay.pick_random() if not hay.is_empty() else null


## Algo que le apetece ver al pasear: a quien sueña, luces y gato; a quien es práctico, cómo
## van las parcelas y los calderos. INF si no hay nada cerca.
func capricho(sala: Rect2) -> Vector2:
	var hay: Array = []
	for g in (["lanterns", "pets"] if _eje_sn else ["generators", "workstations"]):
		for n in _w.get_tree().get_nodes_in_group(g):
			if n is Node2D and n.visible and sala.has_point(n.global_position) and n.global_position.distance_to(_w._home_position) < 320.0:
				hay.append(n.global_position + Vector2(randf_range(-20, 20), 30))
	return hay.pick_random() if not hay.is_empty() else Vector2.INF


## --- Las paces, la maga y los recuerdos ---------------------------------------

## Reñidos con quienes se puede mediar.
func rinas() -> Array:
	return _w.get_tree().get_nodes_in_group("workers").filter(func(w):
		return w != _w and is_instance_valid(w) and _vs_de(w) != null and enemistado_con(_vs_de(w)))


func hacer_las_paces(otro: VidaSocial) -> void:
	for par in [[self, otro], [otro, self]]:
		par[0]._roces[par[1]._uid] = 0
		par[0]._paces[par[1]._uid] = true
		par[0]._memoria[par[1]._uid] = maxi(int(par[0]._memoria.get(par[1]._uid, 0)), UMBRAL_AMIGO / 2)
		par[0].recordar(&"paces", "cuando hice las paces con %s" % par[1]._w.worker_name, 4)
	NotificationManager.post("%s y %s han hecho las paces." % [_w.worker_name, otro._w.worker_name],
		NotificationManager.Kind.SUCCESS)


func trato_maga(n: int) -> void:
	var antes: int = maga
	maga += n
	if antes < UMBRAL_AMIGO and maga >= UMBRAL_AMIGO:
		recordar(&"maga", "cuando la maga y yo nos hicimos amigos", 4)


const MAX_RECUERDOS: int = 4

## `texto` empieza por «cuando». Uno por `id`: el nuevo ocupa el sitio del viejo. Si no
## caben, se olvida el que menos pesa.
func recordar(id: StringName, texto: String, peso: int) -> void:
	recuerdos = recuerdos.filter(func(m): return m.id != id)
	recuerdos.append({"id": id, "texto": texto, "dia": CalendarManager.current_day, "peso": peso})
	if recuerdos.size() > MAX_RECUERDOS:
		recuerdos.erase(recuerdos.reduce(func(a, b): return b if b.peso < a.peso else a))
