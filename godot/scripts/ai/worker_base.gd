class_name WorkerBase
extends CharacterBody2D
## Base FSM for all helpers (Duende, Golem, Apprentice).

@export var move_speed: float = 80.0
@export var arrival_distance: float = 6.0
@export var worker_type: GameEnums.WorkerType = GameEnums.WorkerType.DUENDE
@export var preferred_resource_type: GameEnums.ResourceType = GameEnums.ResourceType.HERB
## Si se llena, el worker busca el nodo más cercano de CUALQUIERA de estos tipos.
## Cuando está vacío, se usa preferred_resource_type singular (compat Duende/Gólem).
@export var preferred_resource_types: Array[int] = []

## Identidad y progresión: cada ayudante tiene nombre propio y sube de nivel
## recolectando (cada nivel lo hace un poco más rápido).
const NAMES: Dictionary = {
	GameEnums.WorkerType.DUENDE: ["Fizwick", "Pip", "Bramble", "Tato", "Nix", "Coco", "Gwen", "Moss"],
	GameEnums.WorkerType.GOLEM: ["Roco", "Canto", "Basalto", "Terrón", "Guijarro", "Sílex"],
	GameEnums.WorkerType.APPRENTICE: ["Lumi", "Sage", "Vera", "Orin", "Mira", "Nube"],
	GameEnums.WorkerType.LENADOR: ["Roble", "Serrín", "Hacha", "Nudo"],
	GameEnums.WorkerType.ESPIRITU: ["Bruma", "Eco", "Vela", "Alba"],
}
const NAMES_FALLBACK: Array = ["Alma", "Trébol", "Fauno", "Espina"]
const XP_PER_LEVEL: int = 5
const MAX_LEVEL: int = 6
const SPEED_PER_LEVEL: float = 0.06  ## +6% velocidad por nivel
const MOOD_MIN: float = 7.0
const MOOD_MAX: float = 15.0

## Personalidad: cada ayudante nace con un rasgo que matiza su comportamiento.
enum Trait { DILIGENTE, DORMILON, ENERGICO, CURIOSO }
const TRAIT_NAMES: Dictionary = {
	Trait.DILIGENTE: "📚 Diligente",
	Trait.DORMILON: "😴 Dormilón",
	Trait.ENERGICO: "⚡ Enérgico",
	Trait.CURIOSO: "🔍 Curioso",
}
## Energía 0..1: baja al trabajar, sube al descansar. A 0 obliga un descanso.
const ENERGY_DRAIN: float = 0.05
const ENERGY_REGEN: float = 0.09
const REST_RECOVER_TO: float = 0.55

var worker_name: String = ""
var level: int = 1
var xp: int = 0
var wtrait: int = Trait.DILIGENTE
var _favorite_type: int = -1  ## especialización: recurso preferido de entre sus tipos
var _favorite_manual: bool = false  ## true si la eligió el jugador, false si salió al azar
## Cómo elige qué traer: lo que tardaría en llegar, por lo que pese el motivo (menos
## es antes). Nada es absoluto: si lo fuera, se quedaría pegado a un solo recurso.
const PESO_PEDIDO: float = 0.12    ## lo espera un cliente, o el jugador ha marcado el árbol
const PESO_ESTUDIO: float = 0.35
const FAVORITE_BIAS: float = 0.67  ## el favorito que le tocó en suerte
const PESO_ELEGIDO: float = 0.35   ## el que ha elegido el jugador
const PESO_SOBRA: float = 6.0
const RESERVA: float = 0.05        ## de la bolsa: a partir de ahí, de eso ya sobra
const BOLSA_JUSTA: float = 0.85    ## con la bolsa así, lo que sobra se queda en el campo
var _motivo: String = ""           ## para quién va lo que busca
var _espera: ResourceGenerator = null   ## junto a esta parcela, a punto de madurar
var _vetado: Node2D = null         ## no pudo llegar: un rato sin intentarlo
var _veto: int = 0                  ## fotograma de física en que se le pasa
var energy: float = 1.0
var _resting: bool = false
## Siesta del dormilón: corta, de día y donde le pille. No es el descanso normal
## —ese busca casa— y por eso lleva su propio par de variables: lo que la hace
## legible es precisamente que ocurra a la vista y no dentro de un edificio.
const NAP_SECONDS: float = 6.0
const NAP_REGEN: float = 0.06   ## recupera poco: es una cabezada, no un descanso
var _napping: bool = false
var _nap_left: float = 0.0
var _rest_target: Node2D = null
var _rest_house: Node2D = null
var _inside: bool = false
var _sleeping: bool = false   ## durmiendo de noche (no despierta hasta el día)
var _sleep_scan: float = 0.0
## Mal ambiente: trabajar cerca de quien se ha reñido cuesta rendimiento, hasta que hagan
## las paces. Lo bueno de los amigos no es un número: se buscan, y se ayudan.
const PENALIZA_ENEMIGOS: float = 0.75   ## −25 % de velocidad
const ANIMO_INTERVALO: float = 2.0      ## cada cuánto se recomprueba
var _animo_scan: float = 0.0
var _animo_mult: float = 1.0
var _wander_mult: float = 1.0
var _drain_mult: float = 1.0
var _base_move_speed: float = 0.0
var _mood: Label = null
var _mood_accum: float = 0.0
var _dust_accum: float = 0.0
var _breath_cd: float = 0.0
## Saludos, charlas y reuniones viven en su propio componente: este fichero ya
## lleva recolección, energía, descanso, sueño, siestas, combate, guardado y menú.
var _vida: VidaSocial = null

const PRISA: float = 1.6             ## cuánto más deprisa va a un recado
const CON_AMIGOS: float = 0.8        ## lo que le cuesta ir a donde hay un amigo
var _sentado: float = 0.0            ## lo que le queda de banco
var _cita: Vector2 = Vector2.INF     ## a dónde le han llamado
var _cita_plazo: float = 0.0
var _te_para: WorkerBase = null      ## a quién le lleva un té
var _visita: WorkerBase = null       ## a quién va a ver, sin más
var _manta: Sprite2D = null

## De viaje por la isla: {bioma, viaje, ini, fin, x, y}; vacío si no. Los plazos son
## tiempo real; caminar es solo para verlo.
var expedicion: Dictionary = {}
var _paseo: float = 0.0

var state: GameEnums.WorkerState = GameEnums.WorkerState.IDLE
var target: Node2D = null
var _action_timer: float = 0.0
var _anim_phase: float = 0.0
var _facing_x: float = 1.0
var _facing: StringName = &"down"
var _anim_sprite: AnimatedSprite2D = null  ## opcional, solo workers que tienen AnimatedSprite2D
## Wander: cuando no hay recursos disponibles (o están reservados por otros),
## el worker pasea hacia un punto random cerca de su home para no congelarse.
var _home_position: Vector2 = Vector2.ZERO
var _wander_target: Vector2 = Vector2.ZERO
var _wander_timer: float = 0.0
const WANDER_RADIUS: float = 120.0
const WANDER_REPICK_MIN: float = 1.5
const WANDER_REPICK_MAX: float = 3.5
const WANDER_SPEED_FACTOR: float = 0.55  ## wander es más lento que ir a recolectar
const TARGET_SEARCH_INTERVAL: float = 0.3  ## no escanear recursos cada frame; cada 0.3s basta
var _target_search_cd: float = 0.0
var _step_accum: float = 0.0
var _stuck_time: float = 0.0
var _last_pos: Vector2 = Vector2.ZERO
# Evasión de obstáculos: al chocar, seguimos la tangente de la pared un instante
# para rodear en vez de quedarnos pegados caminando recto.
var _avoid_dir: Vector2 = Vector2.ZERO
var _avoid_time: float = 0.0
const AVOID_COMMIT: float = 0.55  ## segundos que mantiene el rodeo antes de recalcular
# --- combate de asedio ---
const WORKER_MAX_HP: float = 70.0
const COMBAT_AGGRO: float = 220.0   ## distancia a la que un worker engancha a un ogro
const MELEE_RANGE: float = 38.0
const MELEE_DAMAGE: float = 10.0
const MELEE_INTERVAL: float = 0.8
const DOWN_RECOVER_TIME: float = 16.0  ## seg. derribado en la base antes de reincorporarse
const DOWN_RECOVER_HP: float = 0.6     ## fracción de vida al volver a la lucha
var _combat_hb: HealthBar = null
var _downed: bool = false
var _downed_timer: float = 0.0
var _melee_cd: float = 0.0

signal state_changed(new_state: GameEnums.WorkerState)

## Recoger se ve: el gesto de cada oficio y cuántos golpes da. Al último, lo coge.
const FAENA: Dictionary = {
	GameEnums.WorkerType.DUENDE: {"golpes": 1, "dura": 0.6, "saltan": FaenaFx.HOJAS, "suena": &""},
	GameEnums.WorkerType.GOLEM: {"golpes": 2, "dura": 0.45, "saltan": FaenaFx.PIEDRA, "suena": &"pico"},
	GameEnums.WorkerType.LENADOR: {"golpes": 2, "dura": 0.42, "saltan": FaenaFx.ASTILLAS, "suena": &"hacha"},
	GameEnums.WorkerType.ESPIRITU: {"golpes": 1, "dura": 0.7, "saltan": FaenaFx.LUCES, "suena": &""},
}
const GOLPES_ARBOL: int = 6
const AL_LADO: float = 26.0     ## a esta distancia de lo que recoge
var _golpes: int = 0            ## los que faltan
var _golpe: float = 0.0         ## lo que falta para el siguiente


func _ready() -> void:
	add_to_group("workers")
	CharShadow.attach(self)
	_setup_click_area()
	_base_move_speed = move_speed
	if worker_name == "":
		worker_name = _random_name()
	_apply_trait()
	# Especialización: si maneja varios tipos, nace con un favorito propio.
	if not preferred_resource_types.is_empty():
		_favorite_type = preferred_resource_types[randi() % preferred_resource_types.size()]
	_mood = _make_mood_bubble()
	_mood_accum = randf_range(MOOD_MIN, MOOD_MAX)
	_anim_sprite = get_node_or_null("AnimatedSprite2D") as AnimatedSprite2D
	_aprender_faena()
	# Combate de asedio: vida + recuperación al terminar.
	_combat_hb = HealthBar.new()
	add_child(_combat_hb)
	_combat_hb.setup(WORKER_MAX_HP, -52.0, false)
	_combat_hb.died.connect(_enter_downed)
	SiegeManager.siege_ended.connect(_on_siege_ended)
	# call_deferred porque al spawnear, global_position aún no está finalizado.
	_vida = VidaSocial.crear(self)
	call_deferred("_capture_home")


## Recibe daño de un ogro. Al caer, queda "derribado" (huye, no muere).
func hit(amount: float) -> void:
	if _downed or _combat_hb == null:
		return
	_combat_hb.take_damage(amount)
	modulate = Color(1.6, 1.2, 1.2)
	create_tween().tween_property(self, "modulate", Color.WHITE, 0.18)


func is_downed() -> bool:
	return _downed


func _enter_downed() -> void:
	if _downed:
		return
	_downed = true
	_downed_timer = DOWN_RECOVER_TIME
	NotificationManager.post("%s fue derribado y se repliega a la base." % worker_name, NotificationManager.Kind.INFO)


## Se reincorpora tras recuperarse en la base: vuelve con parte de la vida y
## regresa a defender/trabajar (no se queda plantado).
func _recover_from_downed() -> void:
	if not _downed:
		return
	_downed = false
	_downed_timer = 0.0
	if _combat_hb != null:
		_combat_hb.heal(_combat_hb.max_hp * DOWN_RECOVER_HP)
	_puff_mood("💪")
	_release_target()
	_change_state(GameEnums.WorkerState.IDLE)


func _on_siege_ended(won: bool) -> void:
	var cap: int = Ogros.de_lugar(SiegeManager._cap.get("lugar", &""))
	if won and cap >= 0:
		_vida.recordar(&"ogros", Charlas.OGROS[cap][0], 5)
	# Reset completo: cura, deja de estar derribado y vuelve a la rutina normal
	# de inmediato (antes se quedaban plantados en la base sin volver a trabajar).
	_downed = false
	_downed_timer = 0.0
	if _combat_hb != null:
		_combat_hb.heal(_combat_hb.max_hp)
	_release_target()
	_change_state(GameEnums.WorkerState.IDLE)


## Combate durante el asedio. Devuelve true si tomó el control este frame (para
## saltar la FSM normal). Derribado → huye a la base; si hay un ogro cerca, lo
## ataca cuerpo a cuerpo; si no, deja seguir con el trabajo normal.
func _siege_combat(delta: float) -> bool:
	if _downed:
		var safe: Vector2 = SiegeManager.base_position
		if global_position.distance_to(safe) > 34.0:
			_drive_to(safe, move_speed * 1.2, delta)  # se repliega esquivando obstáculos
		else:
			# A salvo en la base: se recupera y al cabo de un rato vuelve a la lucha.
			velocity = Vector2.ZERO
			_downed_timer -= delta
			if _downed_timer <= 0.0:
				_recover_from_downed()
		return true
	var ogre: Node2D = _nearest_ogre(COMBAT_AGGRO)
	if ogre == null:
		return false
	var d: Vector2 = ogre.global_position - global_position
	if d.length() <= MELEE_RANGE:
		velocity = Vector2.ZERO
		_melee_cd -= delta
		if _melee_cd <= 0.0:
			_melee_cd = MELEE_INTERVAL
			if ogre.has_method("hit"):
				ogre.hit(MELEE_DAMAGE)
			_face_toward(ogre.global_position)
	else:
		_drive_to(ogre.global_position, move_speed, delta)  # se acerca rodeando obstáculos
	return true


func _nearest_ogre(radius: float) -> Node2D:
	var best: Node2D = null
	var best_d: float = radius
	for e in get_tree().get_nodes_in_group("siege_enemies"):
		var n: Node2D = e as Node2D
		if n == null or not is_instance_valid(n):
			continue
		var dist: float = global_position.distance_to(n.global_position)
		if dist < best_d:
			best_d = dist
			best = n
	return best


func _random_name() -> String:
	var pool: Array = NAMES.get(worker_type, NAMES_FALLBACK)
	if pool.is_empty():
		pool = NAMES_FALLBACK
	return pool[randi() % pool.size()]


## Sortea rasgo y ajusta parámetros base según personalidad.
func _apply_trait() -> void:
	wtrait = randi() % TRAIT_NAMES.size()
	var speed_mult: float = 1.12 if wtrait == Trait.ENERGICO else (0.95 if wtrait == Trait.DORMILON else 1.0)
	_base_move_speed *= speed_mult
	move_speed = _base_move_speed
	_apply_trait_behavior()


## Multiplicadores de personalidad NO-velocidad (cansancio/deambular). Idempotente,
## para poder reaplicarlos al restaurar el rasgo desde el save.
func _apply_trait_behavior() -> void:
	_drain_mult = 1.0
	_wander_mult = 1.0
	match wtrait:
		Trait.ENERGICO:
			_drain_mult = 0.65   # se cansa menos
		Trait.DORMILON:
			_drain_mult = 1.35   # se cansa antes
		_:
			pass
	# El radio de merodeo sale de Rasgos para no tener el rasgo repartido en dos
	# sitios: ahí están juntos el ×1,6 del curioso y el ×1,5 nuevo del enérgico.
	_wander_mult = Rasgos.radio_merodeo(wtrait, _wander_mult)


## --- Persistencia: identidad y progresión del ayudante ---
func get_save_dict() -> Dictionary:
	return {
		"name": worker_name,
		"level": level,
		"xp": xp,
		"trait": wtrait,
		"energy": energy,
		"favorite": _favorite_type,
		"favorite_manual": _favorite_manual,
		# Celda de su casa. Se guarda la CELDA y no una referencia al nodo porque
		# los nodos se recrean al cargar. Funciona porque BuildManager reconstruye
		# los edificios en su grid_pos (save_manager.gd:210) antes de que
		# ShopManager reinstancie los workers (línea 239).
		"casa_x": Residencia.grid_de(self).x,
		"casa_y": Residencia.grid_de(self).y,
		# Como DOS enteros, no como Vector2i: al pasar por JSON un Vector2i se
		# serializa como el texto "(3, 5)" y vuelve como String, no como vector.
		# Daba "Trying to assign value of type String to a variable of type Vector2i"
		# al cargar cualquier partida que ya tuviera casa asignada.
		#
		# La memoria de amistades la lleva el componente y la guarda él. Sin esta
		# línea el identificador se regenera en cada carga y TODAS las amistades se
		# pierden en silencio: nadie recuerda a nadie y no salta ningún error.
		"social": _vida.get_save_state() if _vida != null else {},
		"expedicion": expedicion,
	}


func apply_save_dict(d: Dictionary) -> void:
	if d.has("name"):
		set_worker_name(String(d["name"]))
	level = clampi(int(d.get("level", level)), 1, MAX_LEVEL)
	xp = int(d.get("xp", xp))
	energy = clampf(float(d.get("energy", energy)), 0.0, 1.0)
	if int(d.get("favorite", -1)) >= 0:   # antes nacían sin ninguno
		_favorite_type = int(d.favorite)
	_favorite_manual = bool(d.get("favorite_manual", false))
	if d.has("casa_x") and d.has("casa_y"):
		var cx: int = int(d["casa_x"])
		var cy: int = int(d["casa_y"])
		if cx >= 0:
			Residencia.asignar(self, Vector2i(cx, cy))
	if d.has("social") and _vida != null:
		_vida.load_save_state(d["social"])
	var e: Dictionary = d.get("expedicion", {})
	if IslaManager.BIOMAS.has(StringName(e.get("bioma", ""))):
		e.bioma = StringName(e.bioma)
		expedicion = e
	if d.has("trait"):
		wtrait = int(d["trait"])
		_apply_trait_behavior()
	# Reaplica la velocidad según el nivel restaurado (cada nivel: +6%).
	move_speed = _base_move_speed * (1.0 + SPEED_PER_LEVEL * float(level - 1))


func set_worker_name(new_name: String) -> void:
	var t: String = new_name.strip_edges()
	if t != "":
		worker_name = t.left(16)


func _make_mood_bubble() -> Label:
	var l := Label.new()
	l.z_index = 20
	l.position = Vector2(6, -46)
	l.modulate.a = 0.0
	l.add_theme_font_size_override(&"font_size", 17)
	add_child(l)
	return l


## Sube XP al recolectar; cada nivel reduce el cooldown (más velocidad).
func gain_xp(amount: int = 1) -> void:
	if level >= MAX_LEVEL:
		return
	if wtrait == Trait.DILIGENTE:
		amount *= 2  # los diligentes aprenden el doble de rápido
	xp += amount
	while xp >= XP_PER_LEVEL and level < MAX_LEVEL:
		xp -= XP_PER_LEVEL
		level += 1
		move_speed = _base_move_speed * (1.0 + SPEED_PER_LEVEL * float(level - 1))
		_puff_mood("⭐")
		VFXManager.play(VFXManager.FX.UPGRADE, global_position)
		if level == MAX_LEVEL:
			_vida.recordar(&"nivel", "cuando llegué a lo más alto de mi oficio", 3)
		get_tree().call_group("trato_maga", "subio", self)
	if level >= MAX_LEVEL:
		xp = 0


func _maybe_mood(delta: float) -> void:
	_mood_accum -= delta
	if _mood_accum > 0.0:
		return
	_mood_accum = randf_range(MOOD_MIN, MOOD_MAX)
	var pool: Array
	match state:
		GameEnums.WorkerState.FETCHING:
			pool = ["🎵", "✨", "👀"]
		GameEnums.WorkerState.WORKING:
			pool = ["💪", "⚙", "🔨"]
		_:
			pool = ["🍃", "😌", "💭", "♪"]
	_puff_mood(pool[randi() % pool.size()])


## Vaho blanco al respirar en invierno.
func _maybe_breath(delta: float) -> void:
	if CalendarManager.current_season != CalendarManager.Season.WINTER:
		return
	_breath_cd -= delta
	if _breath_cd > 0.0:
		return
	_breath_cd = randf_range(3.5, 6.5)
	BreathPuff.spawn(self, Vector2(_facing_x * 5.0, -32.0))


## El saludo al cruzarse lo lleva el componente; aquí solo queda la puerta de
## entrada, porque quien saluda llama a `_receive_chat` sobre el NODO del worker.
func _receive_chat(from_pos: Vector2) -> void:
	if _vida != null:
		_vida.responder(from_pos)


func _face_toward(pos: Vector2) -> void:
	var d: Vector2 = pos - global_position
	if absf(d.x) > absf(d.y):
		_facing = &"side"
		_facing_x = signf(d.x)
	else:
		_facing = &"down" if d.y > 0.0 else &"up"


func _puff_mood(txt: String) -> void:
	if _mood == null:
		return
	_mood.text = txt
	var base_y: float = -46.0
	_mood.position.y = base_y
	_mood.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(_mood, "modulate:a", 0.95, 0.25)
	tw.parallel().tween_property(_mood, "position:y", base_y - 12.0, 1.4)
	tw.tween_property(_mood, "modulate:a", 0.0, 0.45)


## Clic izquierdo sobre el worker → menú contextual (Seguir con la cámara).
func _setup_click_area() -> void:
	var area := Area2D.new()
	area.name = "ClickArea"
	area.input_pickable = true
	var cs := CollisionShape2D.new()
	var circ := CircleShape2D.new()
	circ.radius = 18.0
	cs.shape = circ
	cs.position = Vector2(0, -18)
	area.add_child(cs)
	add_child(area)
	area.input_event.connect(_on_body_clicked)


func _on_body_clicked(_vp: Node, event: InputEvent, _idx: int) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		return
	# En modo obra el clic lo gestiona BuildManager; no abrir menú.
	if BuildManager.is_active() or BuildManager.is_move_active() \
			or BuildManager.is_rotate_active() or BuildManager.is_demolish_active() \
			or BuildManager.is_copy_active():
		return
	var menu: Node = get_tree().get_first_node_in_group("entity_menu")
	if menu != null and menu.has_method("open_for"):
		var acciones: Array = [{
			"rename": true,
			"text": "✏ Renombrar",
			"get": Callable(self, "_get_name"),
			"set": Callable(self, "set_worker_name"),
		}]
		if preferred_resource_types.size() > 1:
			acciones.append({
				"cycle": true,
				"label": "Especialidad",
				"get": Callable(self, "especialidad_texto"),
				"next": Callable(self, "ciclar_especialidad"),
			})
		acciones.append_array(_acciones_de_oficio())
		for r in _vida.rinas().slice(0, 2):
			acciones.append({"text": "Que haga las paces con %s" % r.worker_name, "cb": _pedir_paces.bind(r)})
		if not _vida.recuerdos.is_empty():
			acciones.append({"text": "Sus recuerdos", "cb": _ver_recuerdos})
		menu.open_for(self, _worker_title(), acciones,
				Callable(self, "_stats_data"), _portrait_texture())
		get_viewport().set_input_as_handled()


func _pedir_paces(otro: WorkerBase) -> void:
	if not is_instance_valid(otro):
		return
	var pega: String = Mediacion.pega(self, otro)
	if pega != "":
		NotificationManager.post(pega, NotificationManager.Kind.INFO)
		return
	Mediacion.empezar(self, otro, true)


func _ver_recuerdos() -> void:
	Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), "Lo que recuerda %s" % worker_name,
		_vida.recuerdos.map(func(m): return "Día %d: %s." % [m.dia, m.texto]))


## Órdenes propias de cada oficio, para su menú. Vacío en el trabajador genérico;
## el Leñador añade la de talar.
func _acciones_de_oficio() -> Array:
	return []


## Frame actual del sprite como mini-retrato para el menú (o null).
func _portrait_texture() -> Texture2D:
	if _anim_sprite != null and _anim_sprite.sprite_frames != null:
		var a: StringName = _anim_sprite.animation
		if _anim_sprite.sprite_frames.has_animation(a):
			return _anim_sprite.sprite_frames.get_frame_texture(a, _anim_sprite.frame)
	return null


## Stats para el menú contextual: barra de energía/cansancio, XP, rasgo,
## especialidad y actividad actual. Se refresca solo mientras el menú está abierto.
func _stats_data() -> Array:
	var out: Array = []
	var e: float = clampf(energy, 0.0, 1.0)
	var ecol: Color = Color(0.45, 0.85, 0.4)
	if e <= 0.25:
		ecol = Color(0.9, 0.4, 0.4)
	elif e <= 0.5:
		ecol = Color(0.9, 0.8, 0.35)
	out.append({"label": "Energía", "ratio": e, "color": ecol, "value_text": "%d%%" % int(round(e * 100.0))})
	if level < MAX_LEVEL:
		out.append({
			"label": "XP (Nv %d)" % level,
			"ratio": float(xp) / float(XP_PER_LEVEL),
			"color": Color(0.55, 0.7, 1.0),
			"value_text": "%d/%d" % [xp, XP_PER_LEVEL],
		})
	else:
		out.append({"label": "Nivel", "text": "MÁX (%d)" % level})
	out.append({"label": "Rasgo", "text": String(TRAIT_NAMES.get(wtrait, "—"))})
	if _vida != null:
		# Las siglas solas no dicen nada a quien no conozca el MBTI, así que van
		# con su descripción al lado. Un "INTJ" a secas sería tan decorativo como
		# el rasgo CURIOSO antes de que hiciera algo.
		out.append({"label": "Carácter", "text": _vida.caracter().replace("sensato y", "sensato\ny").replace("sensible y", "sensible\ny")})
	if preferred_resource_types.size() > 1:
		out.append({"label": "Especialidad", "text": especialidad_texto()})
	out.append({"label": "Ahora", "text": _state_label()})
	if _vida != null:
		out.append_array(_stats_relaciones())
	return out


## Cuántas relaciones caben en el menú; el resto se resume en una línea.
const MAX_RELACIONES: int = 5

## Con quién se lleva bien o mal, y si ahora mismo le está costando velocidad.
## Es el canal principal de la vida social: lo del mundo dura medio segundo.
func _stats_relaciones() -> Array:
	var rels: Array = _vida.relaciones()
	if rels.is_empty():
		return []
	var out: Array = [{"section": "Relaciones"}]
	if _animo_mult < 1.0:
		var rival: Node2D = _vida.enemigo_cercano()
		if rival != null:
			out.append({"warning": "%d%% más lento: %s está cerca" % [
				int(round((1.0 - _animo_mult) * 100.0)), String(rival.get("worker_name"))]})
	for r in rels.slice(0, MAX_RELACIONES):
		out.append({"relation": r})
	if rels.size() > MAX_RELACIONES:
		out.append({"note": "y %d más" % (rels.size() - MAX_RELACIONES)})
	return out


## Estática a proposito: la usa tambien shop_panel para la ficha del contrato, y
## duplicar alli las 19 etiquetas seria pedir que se desincronicen.
static func _resource_type_label(t: int) -> String:
	match t:
		GameEnums.ResourceType.HERB: return "🌿 Hierbas"
		GameEnums.ResourceType.CRYSTAL: return "🔮 Cristal"
		GameEnums.ResourceType.IRON_ORE: return "⛏ Mena de hierro"
		GameEnums.ResourceType.ARCANE_WOOD: return "🪵 Madera arcana"
		GameEnums.ResourceType.SPIRIT_ESSENCE: return "👻 Esencia"
		GameEnums.ResourceType.ARCANE_WATER: return "💧 Agua arcana"
		GameEnums.ResourceType.MOON_DUST: return "🌙 Polvo lunar"
		GameEnums.ResourceType.AMETHYST_FRAGMENT: return "💎 Amatista"
		GameEnums.ResourceType.IRON_INGOT: return "🔩 Lingote"
		# Los diez de endgame. Si se añade un ResourceType hay que añadirlo aquí
		# también: sin etiqueta, el selector de especialidad y la ficha del
		# ayudante muestran "—" y el jugador no sabe en qué se ha especializado.
		GameEnums.ResourceType.ABYSSAL_SALT: return "🧂 Sal abisal"
		GameEnums.ResourceType.UMBRAL_ROOT: return "🌑 Raíz umbría"
		GameEnums.ResourceType.STAR_ASH: return "✨ Ceniza estelar"
		GameEnums.ResourceType.OBSIDIAN_CORE: return "🌋 Obsidiana"
		GameEnums.ResourceType.SPECTRE_DUST: return "💀 Polvo de espectro"
		GameEnums.ResourceType.ANCIENT_SAP: return "🍯 Savia ancestral"
		GameEnums.ResourceType.CELESTIAL_SHARD: return "☄ Fragmento celestial"
		GameEnums.ResourceType.MAGMA_HEART: return "🔥 Corazón magmático"
		GameEnums.ResourceType.ETERNAL_FROST: return "❄ Escarcha eterna"
		GameEnums.ResourceType.CRYSTAL_BOLT: return "⚡ Rayo cristalizado"
		_: return "—"


func especialidad_texto() -> String:
	if _favorite_manual:
		return _resource_type_label(_favorite_type)
	return "🎲 Aleatorio"


func ciclar_especialidad() -> void:
	if preferred_resource_types.is_empty():
		return
	if not _favorite_manual:
		# Aleatorio → primer tipo
		_favorite_type = preferred_resource_types[0]
		_favorite_manual = true
	else:
		var idx: int = preferred_resource_types.find(_favorite_type)
		if idx < 0 or idx >= preferred_resource_types.size() - 1:
			# Último tipo (o no encontrado) → vuelve a Aleatorio
			_favorite_type = preferred_resource_types[randi() % preferred_resource_types.size()]
			_favorite_manual = false
		else:
			# Siguiente tipo en la lista
			_favorite_type = preferred_resource_types[idx + 1]
			_favorite_manual = true


func _state_label() -> String:
	if not expedicion.is_empty():
		return "De expedición: %s" % IslaManager.BIOMAS[expedicion.bioma].nombre
	if _sleeping:
		return "😴 Durmiendo"
	if _resting:
		return "☕ Descansando"
	if citado():
		if is_instance_valid(_visita):
			return "Va a ver a %s" % _visita.worker_name
		return "Hablándolo" if _te_para == null else "Le lleva un té a %s" % (_te_para.worker_name if is_instance_valid(_te_para) else "alguien")
	if _sentado > 0.0:
		return "Un rato en el banco"
	if state == GameEnums.WorkerState.IDLE and is_instance_valid(_espera):
		return "Espera a que madure: %s%s" % [_espera.item_data.display_name, _para()]
	if state == GameEnums.WorkerState.FETCHING and is_instance_valid(target) and target is ResourceNode and target.item_data != null:
		return "Va a por %s%s" % [target.item_data.display_name, _para()]
	if state == GameEnums.WorkerState.IDLE and InventoryManager.get_total_count() >= InventoryManager.max_capacity:
		return "La bolsa está llena"
	match state:
		GameEnums.WorkerState.IDLE: return "😌 Ocioso"
		GameEnums.WorkerState.FETCHING: return "🏃 Buscando"
		GameEnums.WorkerState.WORKING: return "🔨 Trabajando"
		GameEnums.WorkerState.DELIVERING: return "📦 Entregando"
		GameEnums.WorkerState.MOVING: return "🚶 Moviéndose"
		_: return "…"


func _para() -> String:
	return " (para %s)" % _motivo if _motivo != "" else ""


func _get_name() -> String:
	return worker_name


func _worker_title() -> String:
	var role: String
	match worker_type:
		GameEnums.WorkerType.DUENDE: role = "🧝 Duende"
		GameEnums.WorkerType.GOLEM: role = "🗿 Gólem"
		GameEnums.WorkerType.APPRENTICE: role = "🧙 Aprendiz"
		GameEnums.WorkerType.LENADOR: role = "🪓 Leñador"
		GameEnums.WorkerType.ESPIRITU: role = "👻 Espíritu"
		_: role = "Ayudante"
	var sig: String = " · %s" % _vida.sigla() if _vida != null else ""
	return "%s %s · Nv %d · %s%s" % [role, worker_name, level, TRAIT_NAMES.get(wtrait, ""), sig]


func _capture_home() -> void:
	# Una partida guardada ANTES de que el wander tuviera límites puede traer al
	# worker ya fuera de la sala. Si su casa cae fuera de toda zona, el recorte
	# de `_pick_wander_target` no tendría contra qué recortar y se quedaría
	# paseando por encima del muro para siempre. Se le devuelve a la zona más
	# cercana, que es de donde nunca debio salir.
	_home_position = global_position
	if GridManager.get_zone_rect_at(_home_position).size == Vector2.ZERO:
		var destino: Rect2 = _zona_mas_cercana(_home_position)
		if destino.size != Vector2.ZERO:
			_home_position = _recortar(_home_position, destino, WANDER_MARGEN)
			global_position = _home_position
	_wander_target = _home_position


static func _zona_mas_cercana(p: Vector2) -> Rect2:
	var mejor := Rect2()
	var mejor_d: float = INF
	for z in [GameEnums.ZoneType.NATURE, GameEnums.ZoneType.WORKSHOP, GameEnums.ZoneType.RECEPTION]:
		var r: Rect2 = GridManager.get_zone_rect(z)
		if r.size == Vector2.ZERO:
			continue
		var d: float = p.distance_to(_recortar(p, r, 0.0))
		if d < mejor_d:
			mejor_d = d
			mejor = r
	return mejor


func _physics_process(delta: float) -> void:
	# --- Sistema de prioridades del ayudante (de mayor a menor) ---
	# 1) ASEDIO — defender (o replegarse si está derribado) manda sobre todo lo
	#    demás. Corta incluso una charla en curso: no se quedan parados ante un ogro.
	if SiegeManager.is_active() and _siege_combat(delta):
		_update_anim(delta)
		return
	if not expedicion.is_empty():
		_tick_expedicion(delta)
		_update_anim(delta)
		_pasos(delta)
		return
	# 1.5) SIESTA — el dormilón se queda frito donde esté. Va aquí, justo bajo el
	#      asedio: un ogro le despierta, pero una charla no. Es lo que hace que la
	#      siesta se lea como sueño y no como una pausa más.
	if _manta != null and not _napping and not _resting:
		_destapar()
	if _tick_nap(delta):
		velocity = Vector2.ZERO
		_update_anim(delta)
		return
	# 2) SOCIAL — al cruzarse con otro worker se paran un momento a charlar (solo
	#    en tiempos de paz, ya cubierto por el punto 1).
	if _vida != null and _vida.esta_charlando():
		_vida.consumir_charla(delta)
		velocity = Vector2.ZERO
		_update_anim(delta)
		return
	if citado():
		_tick_cita(delta)
		_update_anim(delta)
		_pasos(delta)
		return
	# 3) DESCANSO / TRABAJO — FSM normal. El cansancio fuerza el descanso desde
	#    _update_energy (pone _resting) y _on_idle prioriza descansar antes que
	#    recolectar. Orden efectivo: cansado → descansar; libre → recolectar.
	match state:
		GameEnums.WorkerState.IDLE:
			_on_idle(delta)
		GameEnums.WorkerState.FETCHING:
			# Recogido a mano o demolido mientras iba: ya no existe.
			if not is_instance_valid(target):
				_release_target()
				_change_state(GameEnums.WorkerState.IDLE)
				return
			_move_to(target, delta)
			# Anti-atasco: encajado contra una colisión cerca del objetivo → llegó.
			if global_position.distance_to(_last_pos) < 1.2 * delta * 60.0 * 0.02 + 0.8:
				_stuck_time += delta
			else:
				_stuck_time = 0.0
			_last_pos = global_position
			if _stuck_time > 1.0 and target != null and is_instance_valid(target):
				_stuck_time = 0.0
				if global_position.distance_to(target.global_position) < 60.0:
					_on_arrived_at_target()
				else:
					_vetado = target
					_veto = Engine.get_physics_frames() + 480
					_release_target()
					_change_state(GameEnums.WorkerState.IDLE)
			if target == null or not is_instance_valid(target):
				_release_target()
				_change_state(GameEnums.WorkerState.IDLE)
			elif target is ResourceNode and not target.is_available():
				# Otro worker o el sistema colectó este recurso mientras viajábamos:
				# soltar y volver a IDLE. Solo aplica a ResourceNode; workstations
				# manejan su propio ciclo de busy/idle internamente.
				_release_target()
				_change_state(GameEnums.WorkerState.IDLE)
			elif _has_arrived(target):
				_on_arrived_at_target()
		GameEnums.WorkerState.WORKING:
			_action_timer -= delta
			if _golpes > 0:
				_faenar(delta)
			elif _action_timer <= 0.0:
				_change_state(GameEnums.WorkerState.IDLE)
		_:
			pass
	_update_anim(delta)
	_maybe_mood(delta)
	_tick_animo(delta)
	if _vida != null:
		_vida.tick_saludos(delta)
	_maybe_breath(delta)
	_maybe_sleep(delta)
	_update_energy(delta)
	_pasos(delta)


## --- Citas y recados: hacer las paces, llevar un té ---------------------------

## ¿Se le puede pedir algo ahora?
func disponible() -> bool:
	return visible and modulate.a > 0.9 and not _inside and not _sleeping and not _downed and expedicion.is_empty() and not citado()


func citado() -> bool:
	return _cita != Vector2.INF


func en_su_sitio() -> bool:
	return citado() and global_position.distance_to(_cita) < 10.0


func citar(donde: Vector2, plazo: float) -> void:
	_napping = false
	_resting = false
	_rest_house = null
	_rest_target = null
	_release_target()
	_change_state(GameEnums.WorkerState.IDLE)
	_cita = donde
	_cita_plazo = plazo


func soltar_cita() -> void:
	_cita = Vector2.INF
	_te_para = null
	_visita = null
	velocity = Vector2.ZERO


func llevar_te(a: WorkerBase, plazo: float) -> void:
	citar(a.global_position, plazo)
	_te_para = a


func _tick_cita(delta: float) -> void:
	_cita_plazo -= delta
	if _cita_plazo <= 0.0:
		soltar_cita()
		return
	if _te_para == null and _visita == null:
		if en_su_sitio():
			velocity = Vector2.ZERO
		else:
			_drive_to(_cita, move_speed * PRISA, delta)
		return
	var quien: WorkerBase = _te_para if _te_para != null else _visita
	if not is_instance_valid(quien) or not quien.visible or quien._sleeping:
		soltar_cita()
		return
	_cita = quien.global_position
	if global_position.distance_to(_cita) > 30.0:
		_drive_to(_cita, move_speed * PRISA, delta)
		return
	var con_te: bool = _te_para != null
	soltar_cita()
	_face_toward(quien.global_position)
	if con_te:
		quien.tomar_te(self)
	else:
		_vida._iniciar(quien)


## Le han traído un té: con eso sigue, sin irse a casa.
func tomar_te(de: WorkerBase) -> void:
	_resting = false
	_rest_house = null
	_rest_target = null
	energy = maxf(energy, 0.7)
	_face_toward(de.global_position)
	_vida.recordar(&"te", "cuando %s me trajo un té" % de.worker_name, 2)
	_vida._registrar_encuentro(de)
	if Charla.a_la_vista(self):
		var c := Charla.empezar([de, self], Charlas.te(de, self), true)
		_vida.pararse(c.dura())
		de._vida.pararse(c.dura())


## Durmiendo a la vista de todos, no en casa.
func dormido_fuera() -> bool:
	return visible and (_napping or (_resting and not _inside and velocity.length_squared() < 4.0))


func arropar() -> void:
	if _napping:
		_nap_left = NAP_SECONDS
	if _manta != null:
		return
	_manta = Sprite2D.new()
	_manta.texture = load("res://art/sprites/environment/manta.png")
	_manta.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_manta.scale = Vector2(2, 2)
	_manta.position = Vector2(0, -12)
	_manta.z_index = 1
	add_child(_manta)


func _destapar() -> void:
	_manta.queue_free()
	_manta = null
	if Charla.a_la_vista(self):
		Charla.globo(self, "¿Y esta manta?", -80.0, 2.0)


func salir_de_expedicion(datos: Dictionary) -> void:
	if _inside:
		_exit_house()
	_resting = false
	_sleeping = false
	_napping = false
	_rest_house = null
	_rest_target = null
	_release_target()
	_change_state(GameEnums.WorkerState.IDLE)
	expedicion = datos
	_paseo = 0.0
	_puff_mood("♪")


func _tick_expedicion(delta: float) -> void:
	var pasado: float = Time.get_unix_time_from_system() - float(expedicion.fin)
	var cerca: bool = global_position.distance_to(_home_position) < 40.0
	if pasado >= 0.0 and (cerca or pasado > 90.0):
		if not cerca:
			global_position = _home_position
		var hecha: Dictionary = expedicion
		expedicion = {}
		velocity = Vector2.ZERO
		_puff_mood("★")
		IslaManager.volver(self, hecha)
		return
	var meta := _home_position if pasado >= 0.0 else Vector2(expedicion.x, expedicion.y)
	if global_position.distance_to(meta) > 14.0:
		_drive_to(meta, move_speed * 1.5, delta)
		return
	velocity = Vector2.ZERO
	_paseo -= delta
	if _paseo <= 0.0:   # curiosea por los alrededores
		_paseo = randf_range(4.0, 9.0)
		_puff_mood(["♪", "…", "★"].pick_random())
		var otro: Vector2 = Isla.a_tierra(meta + Vector2.from_angle(randf() * TAU) * randf_range(50.0, 130.0))
		if Isla.bioma(otro) == String(expedicion.bioma):
			expedicion.x = otro.x
			expedicion.y = otro.y


func _pasos(delta: float) -> void:
	# pasos suaves + polvo (solo si el worker está en la zona visible)
	if visible and velocity.length_squared() > 4.0:
		_step_accum -= delta
		if _step_accum <= 0.0:
			_step_accum = 0.42
			AudioManager.pisar(global_position)
			FootDust.spawn(self)
			FootPrint.maybe(self)
	else:
		_step_accum = 0.2


func _update_anim(delta: float) -> void:
	var is_moving: bool = velocity.length_squared() > 4.0
	if state == GameEnums.WorkerState.WORKING and _golpes > 0 and not is_moving:
		_anim_sprite.flip_h = _facing_x < 0.0
		if _anim_sprite.sprite_frames.has_animation(&"faena") and _anim_sprite.animation != &"faena":
			_anim_sprite.play(&"faena")
		return
	# Workers con hoja direccional (idle/walk × down/up/side): eligen animación
	# por el eje dominante del movimiento, flip_h para izquierda.
	if _anim_sprite != null and _anim_sprite.sprite_frames != null \
			and _anim_sprite.sprite_frames.has_animation(&"walk_down"):
		_update_anim_directional(is_moving)
		return
	if is_moving:
		_anim_phase += delta * 14.0
		if abs(velocity.x) > 1.0:
			_facing_x = sign(velocity.x)
		var sx: float = _facing_x * (1.0 + sin(_anim_phase * 2.0) * 0.06)
		var sy: float = 1.0 - sin(_anim_phase * 2.0) * 0.06
		scale = Vector2(sx, sy)
		rotation = sin(_anim_phase) * 0.06
	else:
		_anim_phase += delta * 2.0
		scale = Vector2(_facing_x, 1.0)
		rotation = lerp(rotation, 0.0, 0.2)
	# ponytail: si el worker tiene AnimatedSprite2D con anim "idle"/"walk_south", switch entre ellas.
	# Workers viejos (Golem/Apprentice con Sprite2D estático) ignoran este bloque.
	if _anim_sprite != null and _anim_sprite.sprite_frames != null:
		var want: StringName = &"walk_south" if is_moving else &"idle"
		if _anim_sprite.sprite_frames.has_animation(want) and _anim_sprite.animation != want:
			_anim_sprite.play(want)


func _update_anim_directional(is_moving: bool) -> void:
	# El flip se hace en el sprite (flip_h), no en la escala del cuerpo.
	scale = Vector2.ONE
	rotation = 0.0
	if is_moving:
		if absf(velocity.x) > absf(velocity.y):
			_facing = &"side"
			_facing_x = signf(velocity.x)
		else:
			_facing = &"down" if velocity.y > 0.0 else &"up"
	_anim_sprite.flip_h = _facing == &"side" and _facing_x < 0.0
	var prefix: StringName = &"walk_" if is_moving else &"idle_"
	var want: StringName = prefix + _facing
	if _anim_sprite.animation != want:
		_anim_sprite.play(want)


## Energía: baja al moverse/trabajar, sube al estar quieto. A 0 fuerza descanso
## (se planta hasta recuperar REST_RECOVER_TO). Los rasgos ajustan el ritmo.
func _update_energy(delta: float) -> void:
	var active: bool = velocity.length_squared() > 4.0
	if _resting:
		# ¿Ya está descansando EN su sitio (dentro de casa o junto al punto cálido)?
		# Mientras aún viaja hacia el descanso la energía sube lento; si la dejáramos
		# cancelar el reposo a mitad de camino, volvería a currar, se cansaría y
		# quedaría oscilando entre "ir a descansar" y "ir a trabajar". Nos comprometemos:
		# solo se cancela el descanso una vez que ha llegado a su sitio de reposo.
		var settled: bool = _inside or _rest_target == null or not is_instance_valid(_rest_target) \
				or global_position.distance_to(_rest_target.global_position) < 24.0
		# Dentro de casa recupera muy rápido; en sitio cálido rápido; de camino lento.
		var rate: float = 3.5 if _inside else (2.5 * _vida.descanso() if settled else 0.7)
		energy = minf(1.0, energy + ENERGY_REGEN * rate * delta)
		if settled and energy >= Rasgos.recuperar_hasta(wtrait, REST_RECOVER_TO) and not _sleeping:
			if _inside:
				_exit_house()
			_resting = false
			_rest_target = null
			_rest_house = null
	elif active:
		energy = maxf(0.0, energy - ENERGY_DRAIN * _drain_mult * EmporiumUpgradeManager.vigor_multiplier() * delta)
		# Siesta del dormilón: se planta donde esté, a plena luz. Va ANTES del
		# descanso forzoso de energía 0 porque salta a 0,25: si fuera después, la
		# energía ya habría tocado fondo y el dormilón se iría a casa como los demás,
		# que es justo lo que no se ve desde fuera.
		if not _napping and Rasgos.quiere_siesta(wtrait, energy, not CalendarManager.is_night()):
			_napping = true
			_nap_left = NAP_SECONDS
			_release_target()
			_change_state(GameEnums.WorkerState.IDLE)
			_puff_mood("💤")
			for t in get_tree().get_nodes_in_group("trato_maga"):
				if t.se_durmio(self):
					_nap_left = NAP_SECONDS * 2.0   # que le dé tiempo a llegar
		if energy <= 0.0:
			_resting = true
			# Preferimos una casa con hueco; si no, un sitio cálido.
			_rest_house = _find_worker_house()
			_rest_target = _rest_house if _rest_house != null else _find_warm_spot()
			_release_target()
			_change_state(GameEnums.WorkerState.IDLE)
			_puff_mood("💤")
			_vida.pedir_ayuda()
	else:
		energy = minf(1.0, energy + ENERGY_REGEN * delta)


## Consume la siesta. Devuelve true mientras dure, para que el ciclo normal se salte.
func _tick_nap(delta: float) -> bool:
	if not _napping:
		return false
	_nap_left -= delta
	energy = minf(1.0, energy + NAP_REGEN * (2.0 if _manta != null else 1.0) * delta)
	if _nap_left <= 0.0:
		_napping = false
		_puff_mood("☀")
	return _napping


## Recalcula la penalización por mal ambiente. Cada 2 s y no cada frame porque
## rodeado_de_enemigos() recorre los ayudantes cercanos y eso es caro en el bucle.
func _tick_animo(delta: float) -> void:
	_animo_scan -= delta
	if _animo_scan > 0.0:
		return
	_animo_scan = ANIMO_INTERVALO
	var antes: float = _animo_mult
	_animo_mult = 1.0
	if _vida != null and _vida.rodeado_de_enemigos():
		_animo_mult = PENALIZA_ENEMIGOS
	if not is_equal_approx(antes, _animo_mult):
		# Se reaplica sobre la velocidad de nivel, no sobre la actual: encadenar
		# multiplicadores la haría derivar a cero tras unos cuantos cambios.
		move_speed = _base_move_speed * (1.0 + SPEED_PER_LEVEL * float(level - 1)) * _animo_mult
		if _animo_mult < 1.0:
			_puff_mood("💢")


## Rutina: de noche los duendes vuelven a casa a dormir; despiertan de día.
func _maybe_sleep(delta: float) -> void:
	_sleep_scan -= delta
	if _sleep_scan > 0.0:
		return
	_sleep_scan = 1.0
	var night: bool = CalendarManager.get_darkness() > 0.55
	if night:
		if not _sleeping and not _resting:
			var h: Node2D = _find_worker_house()
			if h != null:
				_sleeping = true
				_resting = true
				_rest_house = h
				_rest_target = h
				_release_target()
				_change_state(GameEnums.WorkerState.IDLE)
				_puff_mood("😴")
	elif _sleeping:
		# Amaneció: despertar.
		_sleeping = false
		if _inside:
			_exit_house()
		_resting = false
		_rest_house = null


## La casa del ayudante. Primero la SUYA; si no tiene o se la demolieron, la más
## cercana con hueco, y entonces se queda con ella.
##
## Que cada uno vuelva siempre a la misma es lo que convierte el albergue en
## vecindario: sin esto dormían cada noche donde cayera y no había "Fizwick vive
## aquí", que es media gracia de que la isla se sienta habitada.
func _find_worker_house() -> Node2D:
	var mia: Node2D = Residencia.casa_de(self)
	if mia != null and mia.has_method("has_room") and mia.has_room():
		return mia
	var best: Node2D = null
	var best_d: float = 520.0
	for h in get_tree().get_nodes_in_group("worker_house"):
		var n: Node2D = h as Node2D
		if n == null or not is_instance_valid(n) or not n.visible:
			continue
		if not n.has_method("has_room") or not n.has_room():
			continue
		var d: float = global_position.distance_to(n.global_position)
		if d < best_d:
			best_d = d
			best = n
	return best


func _enter_house() -> void:
	if _rest_house == null or not is_instance_valid(_rest_house):
		_rest_house = null
		return
	if not _rest_house.has_room():
		_rest_house = null  # se llenó mientras llegaba → a un sitio cálido
		return
	_rest_house.enter(self)
	_inside = true
	velocity = Vector2.ZERO
	visible = false


func _exit_house() -> void:
	if _rest_house != null and is_instance_valid(_rest_house):
		_rest_house.leave(self)
		global_position = _rest_house.door_point()
	_inside = false
	visible = true


func _move_to_point(pos: Vector2, delta: float) -> void:
	_drive_to(pos, move_speed, delta)


## Se dirige a `pos` esquivando obstáculos: si choca de frente, sigue la tangente
## de la pared hacia el lado que lo acerca al objetivo (con compromiso temporal
## para rodear sin oscilar). Es una evasión ligera, sin navmesh.
func _drive_to(pos: Vector2, speed: float, delta: float) -> void:
	var desired: Vector2 = (Isla.rodear(global_position, pos) - global_position).normalized()
	var move_dir: Vector2 = desired
	if _avoid_time > 0.0:
		_avoid_time -= delta
		# Sigue la tangente pero sesgada hacia el objetivo (así "sale" del rodeo).
		move_dir = (_avoid_dir * 0.85 + desired * 0.35).normalized()
	velocity = move_dir * speed
	move_and_slide()
	var col := get_last_slide_collision()
	if col != null:
		var n: Vector2 = col.get_normal()
		# ¿El obstáculo está delante (bloquea el avance hacia el objetivo)?
		if desired.dot(-n) > 0.2:
			var t1 := Vector2(-n.y, n.x)
			var t2 := -t1
			# Tangente de la pared que más nos acerca al objetivo → rodear por ahí.
			_avoid_dir = t1 if t1.dot(desired) > t2.dot(desired) else t2
			_avoid_time = AVOID_COMMIT
	elif _avoid_time <= 0.0:
		_avoid_dir = Vector2.ZERO


## Sitio cálido (farol/vela/chimenea) más cercano y visible, para descansar.
func _find_warm_spot() -> Node2D:
	var best: Node2D = null
	var best_d: float = 420.0
	for w in get_tree().get_nodes_in_group("warm_spot"):
		var n: Node2D = w as Node2D
		if n == null or not is_instance_valid(n) or not n.visible:
			continue
		var d: float = global_position.distance_to(n.global_position)
		if d < best_d:
			best_d = d
			best = n
	return best


func _on_idle(delta: float) -> void:
	# Descansando: camina a un sitio cálido si lo hay y aún no llegó; si no, se
	# planta a recuperar energía.
	if _resting:
		if _inside:
			if not is_instance_valid(_rest_house):  # demolieron la casa: salir
				_inside = false
				visible = true
				_rest_house = null
			velocity = Vector2.ZERO
			return
		# Prioridad: entrar en una casa por la puerta.
		if _rest_house != null and is_instance_valid(_rest_house):
			var door: Vector2 = _rest_house.door_point()
			if global_position.distance_to(door) > 18.0:
				_move_to_point(door, delta)
			else:
				_enter_house()
			return
		# Si no, descansar en un sitio cálido.
		if _rest_target != null and is_instance_valid(_rest_target) \
				and global_position.distance_to(_rest_target.global_position) > 22.0:
			_move_to(_rest_target, delta)
		else:
			velocity = Vector2.ZERO
		return
	if _sentado <= 0.0 and _vida.toca_pausa():
		if not _irse_al_banco(_vida.buscar_reunion(true)) and not citado():
			_visita = _vida.a_quien_ver()
			if _visita != null:
				citar(_visita.global_position, 15.0)
				return
	if _sentado > 0.0:
		_wander(delta)
		return
	# Escanear todos los nodos de recurso cada frame por worker es caro; basta
	# con hacerlo cada TARGET_SEARCH_INTERVAL.
	_target_search_cd -= delta
	if _target_search_cd <= 0.0:
		_target_search_cd = TARGET_SEARCH_INTERVAL
		var candidate: Node2D = _find_best_target()
		if candidate is ResourceGenerator:
			_espera = candidate
		elif candidate != null and candidate.reserve(self):
			_espera = null
			target = candidate
			_change_state(GameEnums.WorkerState.FETCHING)
			return
		else:
			_espera = null
	if is_instance_valid(_espera):
		if global_position.distance_to(_espera.global_position) > 44.0:
			_move_to_point(_espera.global_position, delta)
		else:
			velocity = Vector2.ZERO
			_face_toward(_espera.global_position)
		return
	# Nada que hacer: si está cansado, aprovecha y se sienta; si no, pasea.
	if energy < 0.6:
		velocity = Vector2.ZERO
		return
	_wander(delta)


func _tipos() -> Array:
	return preferred_resource_types if not preferred_resource_types.is_empty() else [preferred_resource_type]


## Lo que más conviene traer: un recurso maduro o, si lo que falta aún está creciendo,
## su parcela, para esperarlo al lado. null si no hay nada que merezca el viaje.
func _find_best_target() -> Node2D:
	var hay: int = InventoryManager.get_total_count()
	if hay >= InventoryManager.max_capacity:
		return null
	var justa: bool = hay >= InventoryManager.max_capacity * BOLSA_JUSTA
	var pesos: Dictionary = {}
	for t in _tipos():
		pesos[t] = _peso(t, justa)
	var juntos: Array = _vida.amigos(600.0).filter(func(w): return is_instance_valid(w.target)).map(func(w): return w.target.global_position)
	var mejor: Node2D = null
	var coste: float = INF
	for n in ResourceManager._registered_nodes:
		if not is_instance_valid(n) or not pesos.has(n.resource_type) or not n.is_available() \
				or n.is_reserved_for_other(self) or (n == _vetado and Engine.get_physics_frames() < _veto):
			continue
		var peso: float = PESO_PEDIDO if n is TreeNatural else pesos[n.resource_type].x
		var c: float = (0.5 + global_position.distance_to(n.global_position) / move_speed) * peso
		if juntos.any(func(p): return p.distance_to(n.global_position) < 130.0):
			c *= CON_AMIGOS
		if c < coste:
			coste = c
			mejor = n
	for g in get_tree().get_nodes_in_group("generators"):
		if not pesos.has(g.resource_type) or pesos[g.resource_type].y == 0.0 or g.madura() or not g.is_processing() \
				or _lo_espera_otro(g):
			continue
		var c: float = (0.5 + maxf(global_position.distance_to(g.global_position) / move_speed, g.get_effective_cooldown() - g._timer)) \
				* pesos[g.resource_type].x
		if c < coste:
			coste = c
			mejor = g
	if mejor != null:
		var d: Dictionary = Demanda.de(mejor.resource_type)
		_motivo = d.para if not d.is_empty() and pesos[mejor.resource_type].y > 0.0 else ""
	return mejor


## x: cuánto pesa traer ese recurso (INF = no traerlo). y: 1 si hace falta de verdad.
func _peso(t: int, justa: bool) -> Vector2:
	var d: Dictionary = Demanda.de(t)
	if not d.is_empty():
		var va: int = _de_camino(t)
		if va < d.falta:
			return Vector2(PESO_PEDIDO if va < d.pedidos else PESO_ESTUDIO, 1.0)
	var item: ItemData = ResourceManager.get_item_for_type(t)
	var lleno: float = InventoryManager.get_item_count(item) / maxf(15.0, InventoryManager.max_capacity * RESERVA) if item != null else 0.0
	var peso: float = 1.0
	if t == _favorite_type:
		peso = PESO_ELEGIDO if _favorite_manual else Rasgos.sesgo_favorito(wtrait, FAVORITE_BIAS)
	if lleno >= 1.0 and not (t == _favorite_type and _favorite_manual):
		return Vector2(INF if justa else PESO_SOBRA * peso, 0.0)
	# De lo que menos hay, antes: quien es previsor lo mira mucho más que quien improvisa.
	var mira: float = 0.25 if _vida.espontaneo() else 0.95
	return Vector2(peso * (1.0 - mira * 0.5 + mira * minf(lleno, 1.0)), 0.0)


## Cuánto de eso traen ya los demás.
func _de_camino(t: int) -> int:
	var n: int = 0
	for w in get_tree().get_nodes_in_group("workers"):
		if w != self and is_instance_valid(w.target) and w.target is ResourceNode and w.target.resource_type == t:
			n += w.target.yield_quantity
	return n


func _lo_espera_otro(g: ResourceGenerator) -> bool:
	return get_tree().get_nodes_in_group("workers").any(func(w): return w != self and w._espera == g)


func _irse_al_banco(r: Dictionary) -> bool:
	if not r.activo:
		return false
	_wander_target = r.destino
	_wander_timer = 14.0   # para llegar; luego se queda lo que diga `duracion`
	_sentado = r.duracion
	return true


func _wander(delta: float) -> void:
	_wander_timer -= delta
	if _sentado > 0.0:
		if _wander_timer > 0.0 and global_position.distance_to(_wander_target) > 5.0:
			_drive_to(_wander_target, move_speed * WANDER_SPEED_FACTOR * 1.4, delta)
			return
		_wander_timer = 0.0
		velocity = Vector2.ZERO
		_sentado -= delta
		if _sentado <= 0.0:
			_vida.soltar()
		return
	if _wander_timer <= 0.0 or global_position.distance_to(_wander_target) <= arrival_distance:
		_pick_wander_target()
	if global_position.distance_to(_wander_target) < 1.0:
		velocity = Vector2.ZERO
		return
	_drive_to(_wander_target, move_speed * WANDER_SPEED_FACTOR, delta)


## Margen para que el sprite no quede medio metido en el muro: el worker se para
## por su base, pero mide ~48 px de alto y el borde de la zona es el suelo.
const WANDER_MARGEN: float = 12.0


func _pick_wander_target() -> void:
	# A veces, en vez de un punto al azar, se va a un banco a charlar. Solo pasa
	# AQUÍ y es deliberado: deambula porque no encontró recursos libres, o sea que
	# ese tiempo ya estaba perdido. El componente decide; este fichero solo obedece.
	if _vida != null:
		if _irse_al_banco(_vida.buscar_reunion()) or citado():
			return
		_vida.soltar()
	var angle: float = randf() * TAU
	var radius: float = randf_range(WANDER_RADIUS * 0.3, WANDER_RADIUS) * _wander_mult
	_wander_target = _home_position + Vector2(cos(angle), sin(angle)) * radius
	# Sin esto el destino podía caer FUERA de la sala y el worker se iba andando
	# por encima de la pared: no hay colisionadores en el mundo, así que nada lo
	# frenaba. Se recorta contra la zona donde vive, no contra la actual, para
	# que uno que ande cruzando de patio no se quede clavado en el umbral.
	var rect: Rect2 = GridManager.get_zone_rect_at(_home_position)
	_wander_timer = randf_range(WANDER_REPICK_MIN, WANDER_REPICK_MAX)
	if rect.size != Vector2.ZERO:
		var algo: Vector2 = _vida.capricho(rect) if _vida != null and randf() < 0.35 else Vector2.INF
		if algo != Vector2.INF:
			_wander_target = algo
			_wander_timer = 6.0
		_wander_target = _recortar(_wander_target, rect, WANDER_MARGEN)


static func _recortar(p: Vector2, r: Rect2, margen: float) -> Vector2:
	var m: float = minf(margen, minf(r.size.x, r.size.y) * 0.5 - 1.0)
	return Isla.a_tierra(Vector2(
		clampf(p.x, r.position.x + m, r.end.x - m),
		clampf(p.y, r.position.y + m, r.end.y - m)))


func _release_target() -> void:
	if _vida != null:
		_vida.soltar()   ## si estaba en un banco, deja la plaza al cambiar de tarea
	_sentado = 0.0
	if target != null and is_instance_valid(target) and target.has_method("release"):
		target.release(self)
	target = null
	_espera = null


func _on_arrived_at_target() -> void:
	if target is ResourceNode:
		var f: Dictionary = FAENA[worker_type]
		velocity = Vector2.ZERO
		_golpes = GOLPES_ARBOL if target is TreeNatural else int(f.golpes)
		_golpe = f.dura * 0.6   # el golpe cae a mitad del gesto
		_face_toward(target.global_position)
		_change_state(GameEnums.WorkerState.WORKING)


func _aprender_faena() -> void:
	if _anim_sprite == null or not FAENA.has(worker_type):
		return
	var hoja: String = _anim_sprite.sprite_frames.get_frame_texture(&"idle_side", 0).atlas.resource_path.replace("_anim", "_faena")
	var sf: SpriteFrames = _anim_sprite.sprite_frames   # la comparten todos los del oficio
	if sf.has_animation(&"faena") or not ResourceLoader.exists(hoja):
		return
	sf.add_animation(&"faena")
	sf.set_animation_speed(&"faena", 4.0 / FAENA[worker_type].dura)
	for i in 4:
		var at := AtlasTexture.new()
		at.atlas = load(hoja)
		at.region = Rect2(i * 64, 0, 64, 64)
		sf.add_frame(&"faena", at)


func _faenar(delta: float) -> void:
	if not is_instance_valid(target) or not target.is_available():   # se lo han llevado
		_golpes = 0
		_release_target()
		_change_state(GameEnums.WorkerState.IDLE)
		return
	_golpe -= delta
	if _golpe > 0.0:
		return
	var f: Dictionary = FAENA[worker_type]
	_golpe = f.dura
	_golpes -= 1
	if visible:
		FaenaFx.saltar(target, f.saltan)
		AudioManager.play_positional(f.suena, target.global_position, 0.12)
	if _golpes == 0:
		target.collect()
		target = null
		gain_xp(1)
		_change_state(GameEnums.WorkerState.IDLE)


## Al lado de lo que recoge, no encima.
func _sitio_de(t: Node2D) -> Vector2:
	if not t is ResourceNode:
		return t.global_position
	var lado: float = -1.0 if global_position.x < t.global_position.x else 1.0
	return t.global_position + Vector2(lado * (AL_LADO + (14.0 if t is TreeNatural else 0.0)), 2.0)


func _move_to(t: Node2D, delta: float) -> void:
	if t == null or not is_instance_valid(t):
		velocity = Vector2.ZERO
		return
	_drive_to(_sitio_de(t), move_speed, delta)


func _has_arrived(t: Node2D) -> bool:
	if t == null:
		return false
	return global_position.distance_to(_sitio_de(t)) <= arrival_distance


func _change_state(new_state: GameEnums.WorkerState) -> void:
	if state == new_state:
		return
	state = new_state
	if new_state != GameEnums.WorkerState.WORKING:
		_golpes = 0
	state_changed.emit(new_state)
