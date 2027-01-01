class_name CustomerAI
extends CharacterBody2D

signal arrived_at_counter(customer: CustomerAI)
signal left(customer: CustomerAI)
signal expired(customer: CustomerAI)

@export var move_speed: float = 60.0
@export var arrival_distance: float = 6.0
@export var patience_seconds: float = 240.0  ## tiempo máximo esperando (4 min base; ×0.75-1.3 por personalidad → rango 3-5 min)

# ponytail: personalidades inline. Si crece a >6 variantes movemos a Resource.
# Cada una: {emoji, patience_mult, speed_mult, coin_mult, rep_mult, color, greetings}
const PERSONALITIES: Array = [
	{"id": &"normal",    "emoji": "",   "patience_mult": 1.0, "speed_mult": 1.0, "coin_mult": 1.0, "rep_mult": 1.0, "color": Color.WHITE,                "weight": 50,
		"greetings": ["Buenas, ¿tienes lo mío?", "Hola, vengo por el pedido.", "¿Está listo?"]},
	{"id": &"impatient", "emoji": "⏰", "patience_mult": 0.75, "speed_mult": 1.5, "coin_mult": 1.0, "rep_mult": 1.0, "color": Color(1, 0.7, 0.7, 1),       "weight": 20,
		"greetings": ["¡Rápido, no tengo todo el día!", "Llego tarde, dame eso ya.", "Apúrate por favor."]},
	{"id": &"generous",  "emoji": "💰", "patience_mult": 1.0, "speed_mult": 1.0, "coin_mult": 1.6, "rep_mult": 1.0, "color": Color(1, 0.95, 0.55, 1),     "weight": 15,
		"greetings": ["Pagaré bien, sin prisa.", "Tu negocio es excelente.", "Toma tu tiempo, te lo compensaré."]},
	{"id": &"picky",     "emoji": "🧐", "patience_mult": 1.3, "speed_mult": 0.85, "coin_mult": 1.0, "rep_mult": 2.0, "color": Color(0.75, 0.85, 1, 1),    "weight": 15,
		"greetings": ["Espero la calidad de siempre.", "Quiero solo lo mejor.", "Más vale que esté impecable."]},
]
const GREETING_DURATION: float = 2.8
const ALTO_GLOBO: float = 38.0
const SOBRE_LA_CABEZA: float = -76.0

# Pool de skins para clientes (sprites estáticos del catálogo).
# VIP_POOL se usa cuando OrderData.reward_tier >= 2 (clientes premium).
const NPC_POOL: Array[String] = [
	"res://art/sprites/characters/npc_aldeano.png",
	"res://art/sprites/characters/npc_aventurero_novato.png",
	"res://art/sprites/characters/npc_aventurero_veterano.png",
	"res://art/sprites/characters/npc_comerciante.png",
	"res://art/sprites/characters/npc_anciano_sabio.png",
	"res://art/sprites/characters/npc_nino_curioso.png",
	"res://art/sprites/characters/npc_cocinero.png",
	"res://art/sprites/characters/npc_doctor.png",
	"res://art/sprites/characters/npc_caballero.png",
	"res://art/sprites/characters/npc_mago_iniciado.png",
	"res://art/sprites/characters/npc_druida.png",
	"res://art/sprites/characters/npc_bardo.png",
	"res://art/sprites/characters/npc_sacerdote.png",
	"res://art/sprites/characters/npc_ladron.png",
	"res://art/sprites/characters/npc_pirata.png",
	"res://art/sprites/characters/npc_elfo_bosque.png",
	"res://art/sprites/characters/npc_elfo_oscuro.png",
	"res://art/sprites/characters/npc_enano_forjador.png",
	"res://art/sprites/characters/npc_orco_mercenario.png",
	"res://art/sprites/characters/npc_halfling.png",
	"res://art/sprites/characters/npc_hada_visitante.png",
	"res://art/sprites/characters/npc_vampiro.png",
	"res://art/sprites/characters/npc_hombre_lobo.png",
	"res://art/sprites/characters/npc_fantasma.png",
	"res://art/sprites/characters/npc_angel.png",
	"res://art/sprites/characters/npc_esqueleto.png",
	"res://art/sprites/characters/npc_genio.png",
	"res://art/sprites/characters/npc_bandido.png",
	"res://art/sprites/characters/npc_periodista.png",
	"res://art/sprites/characters/npc_misterioso.png",
]
const VIP_POOL: Array[String] = [
	"res://art/sprites/characters/npc_paladin.png",
	"res://art/sprites/characters/npc_archimago.png",
	"res://art/sprites/characters/npc_caballero_negro.png",
	"res://art/sprites/characters/npc_brujo_oscuro.png",
	"res://art/sprites/characters/npc_demonio_menor.png",
	"res://art/sprites/characters/npc_princesa.png",
	"res://art/sprites/characters/npc_principe.png",
	"res://art/sprites/characters/npc_rey.png",
	"res://art/sprites/characters/npc_reina.png",
	"res://art/sprites/characters/npc_emperador.png",
	"res://art/sprites/characters/npc_inspector.png",
	"res://art/sprites/characters/npc_inspector_calidad.png",
	"res://art/sprites/characters/npc_critico_gastronomico.png",
	"res://art/sprites/characters/npc_celebrities.png",
]

## Lo que ocupa en el suelo el mostrador (lo pone SalaRecepcion), con holgura.
const MOSTRADOR := Rect2(-408, -2, 216, 62)

var order: OrderData
var counter_point: Node2D
var exit_point: Node2D
var state: GameEnums.WorkerState = GameEnums.WorkerState.ARRIVING
var counter_offset: Vector2 = Vector2.ZERO

var _patience_remaining: float = 0.0
var _ruta: Array[Vector2] = []   ## tramo por la calle y la puerta, sin colisiones
var _yendose: bool = false        ## ya salió: al acabar la ruta desaparece
var _fuera: bool = false          ## está en la villa, no en la sala
var _medio: StringName = &"pie"   ## cómo viene y se va (Llegadas.medio)
var _borde: int = -1              ## calle por la que entró en la villa; se vuelve por ella
var _vuelo: Vector2 = Vector2.INF ## a dónde va en escoba; INF = no está volando
var _escoba: Sprite2D = null
var _t_vuelo: float = 0.0
var _globo: Label = null   ## bocadillo que está diciendo ahora mismo
const EN_COMPANIA: float = 0.75   ## a qué ritmo se acaba la paciencia con alguien al lado
var _vecino: CustomerAI = null    ## con quién comparte la espera
var _mira_vecino: float = 0.0


## Paciencia que le queda, de 1 (recién llegado) a 0 (se marcha). La usa la fila
## de tickets del HUD para la barrita de tiempo de cada pedido.
func get_patience_fraction() -> float:
	return clampf(_patience_remaining / maxf(1.0, patience_seconds), 0.0, 1.0)
var _has_expired: bool = false
## Curioseo: puntos que el cliente visita mirando la tienda antes del mostrador.
var _browse_points: Array = []   ## paradas de RecepcionManager.paradas()
var especial: bool = false       ## curioso importante: en las vitrinas paga el doble
var butaca: Vector2 = Vector2.INF   ## la que ocupa o va a ocupar
var _browse_pause: float = 0.0
var _browse_watchdog: float = 0.0
const ATASCO: float = 0.8   ## segundos sin avanzar antes de abrirse paso
var _atasco: float = 0.0
var skin_name: StringName = &""  ## quién es (AlbumManager); lo fija OrderManager antes de setup
var _facing: StringName = &"down"
var _facing_x: float = 1.0
var _sits: bool = false        ## su objetivo es una silla (no el mostrador)
var _is_seated: bool = false   ## ya sentado (mantiene la anim 'sit')
var _react_accum: float = 3.0
const SEAT_OFFSET: Vector2 = Vector2(0, -4)  ## ajuste fino para "posarse" en el asiento

## Un NPC es direccional si existe su hoja npc_X_anim.png (detección automática:
## no hay lista que mantener; al añadir la hoja el NPC se anima solo).
static func _is_animated(base_name: String) -> bool:
	return ResourceLoader.exists("res://art/sprites/characters/%s_anim.png" % base_name)

var personality: Dictionary = PERSONALITIES[0]  ## se asigna en setup()

var label: PedidoGlobo   ## lo que pide, sobre la cabeza


func setup(p_order: OrderData, p_counter: Node2D, p_exit: Node2D) -> void:
	order = p_order
	counter_point = p_counter
	exit_point = p_exit
	_sits = p_counter != null and p_counter.is_in_group("customer_chairs")
	state = GameEnums.WorkerState.ARRIVING
	_assign_personality()
	patience_seconds *= 1.0 + VillaManager.efecto(&"paciencia") + RecepcionManager.paciencia()
	if order != null:   # lo de Migas son diez unidades: sabe que tarda
		patience_seconds *= maxf(1.0, order.requested_quantity / 4.0)
		if order.misterio != &"":   # quien no sabe lo que quiere no tiene prisa
			patience_seconds *= 2.0
			_hacer_pulsable()
	_patience_remaining = patience_seconds * personality.patience_mult
	move_speed *= personality.speed_mult
	_apply_skin()
	_update_label()
	# El 60 % de quien trae pedido mira algo antes; quien no lo trae ha venido a eso.
	_browse_points.clear()
	if order == null:
		_browse_points = RecepcionManager.paradas(self).slice(0, randi_range(2, 4))
	elif randf() < 0.6 and p_counter != null:
		_browse_points = RecepcionManager.paradas(self).filter(func(p): return p.tipo != &"butaca").slice(0, 1)
	for p in _browse_points:
		if p.tipo == &"butaca":
			butaca = p.pos


## Lo pone en camino hacia la tienda. `cerca`: por la acera de al lado, para no hacer
## esperar en el tutorial ni al volver a abrir la partida.
func venir(cerca: bool = false) -> void:
	_medio = Llegadas.medio(skin_name, especial)
	_ruta = [Llegadas.PUERTA, exit_point.global_position]
	var al_lado: float = [-1.0, 1.0].pick_random()
	modulate.a = 0.0
	if cerca:
		global_position = Llegadas.PUERTA + Vector2(al_lado * randf_range(150.0, 250.0), 0)
	elif _medio == &"portal":
		global_position = Llegadas.PUERTA + Vector2(al_lado * randf_range(60.0, 110.0), 0)
		set_physics_process(false)
		var tw := create_tween()
		tw.tween_interval(randf_range(8.0, 14.0))
		tw.tween_callback(func(): Llegadas.portal(get_parent(), global_position, 1.3))
		tw.tween_interval(0.6)
		tw.tween_property(self, "modulate:a", 1.0, 0.4)
		tw.tween_callback(set_physics_process.bind(true))
	elif _medio == &"escoba":
		global_position = Llegadas.cielo()
		_montar(Llegadas.PUERTA + Vector2(al_lado * randf_range(60.0, 110.0), 0))
	else:
		_borde = Llegadas.entrada()
		var calles: Array[Vector2] = Llegadas.camino(_borde, Llegadas.PUERTA, false)
		calles.append_array(_ruta)
		_ruta = calles
		global_position = _ruta.pop_front()
	_en_la_calle(true)
	if cerca or _medio != &"portal":
		create_tween().tween_property(self, "modulate:a", 1.0, 0.5)


## Aún no ha cruzado la puerta.
func de_camino() -> bool:
	return _fuera and not _yendose


func _apply_skin() -> void:
	var spr: AnimatedSprite2D = get_node_or_null("AnimatedSprite2D")
	if spr == null:
		return
	spr.modulate = personality.color   # solo a él: en el nodo teñía también el letrero
	var frames: SpriteFrames = _build_sprite_frames(String(skin_name))
	if frames == null:
		return
	spr.sprite_frames = frames
	spr.animation = &"idle_down"
	spr.play(&"idle_down")


## Construye SpriteFrames en runtime: 6 anims direccionales para los ANIMATED,
## un frame estático (idle_down) a 64px para el resto.
func _build_sprite_frames(base_name: String) -> SpriteFrames:
	if _is_animated(base_name):
		var tex: Texture2D = load("res://art/sprites/characters/%s_anim.png" % base_name)
		if tex != null:
			var sf := SpriteFrames.new()
			# fila, nº frames, velocidad — celdas 64×64, cols 0..n-1
			var rows: Array = [
				[&"idle_down", 0, 4, 6.0], [&"walk_down", 1, 4, 8.0],
				[&"idle_up", 2, 4, 6.0], [&"walk_up", 3, 4, 8.0],
				[&"idle_side", 4, 4, 6.0], [&"walk_side", 5, 4, 8.0]]
			for r in rows:
				var anim: StringName = r[0]
				sf.add_animation(anim)
				sf.set_animation_loop(anim, true)
				sf.set_animation_speed(anim, r[3])
				for c in range(r[2]):
					var at := AtlasTexture.new()
					at.atlas = tex
					at.region = Rect2(c * 64, r[1] * 64, 64, 64)
					sf.add_frame(anim, at)
			# Sentado: hoja real npc_X_sit.png (192×64 = down|up|side) si existe.
			var sit_path: String = "res://art/sprites/characters/%s_sit.png" % base_name
			if ResourceLoader.exists(sit_path):
				var sit_tex: Texture2D = load(sit_path)
				for sr in [[&"sit_down", 0], [&"sit_up", 1], [&"sit_side", 2]]:
					sf.add_animation(sr[0])
					sf.set_animation_loop(sr[0], true)
					sf.set_animation_speed(sr[0], 2.0)
					var sat := AtlasTexture.new()
					sat.atlas = sit_tex
					sat.region = Rect2(sr[1] * 64, 0, 64, 64)
					sf.add_frame(sr[0], sat)
			sf.remove_animation(&"default")
			return sf
	return _static_frames(base_name)


func _static_frames(base_name: String) -> SpriteFrames:
	var tex: Texture2D = load("res://art/sprites/characters/%s_64.png" % base_name)
	if tex == null:
		tex = load("res://art/sprites/characters/%s.png" % base_name)
	var sf := SpriteFrames.new()
	sf.add_animation(&"idle_down")
	sf.set_animation_loop(&"idle_down", true)
	if tex != null:
		sf.add_frame(&"idle_down", tex)
	sf.remove_animation(&"default")
	return sf


## Elige la animación por el eje dominante del movimiento (flip_h para izquierda).
## Si la skin es estática, cae a idle_down.
func _update_anim(moving: bool) -> void:
	var spr: AnimatedSprite2D = get_node_or_null("AnimatedSprite2D")
	if spr == null or spr.sprite_frames == null:
		return
	if moving:
		if absf(velocity.x) > absf(velocity.y):
			_facing = &"side"
			_facing_x = signf(velocity.x)
		else:
			_facing = &"down" if velocity.y > 0.0 else &"up"
	spr.flip_h = _facing == &"side" and _facing_x < 0.0
	var prefix: String = "walk_" if moving else "idle_"
	var want: StringName = StringName(prefix + String(_facing))
	if not spr.sprite_frames.has_animation(want):
		want = &"idle_down"
	if spr.animation != want:
		spr.play(want)


func _assign_personality() -> void:
	# A quien ya conoces le queda su carácter.
	var suyo := StringName(AlbumManager.fichas.get(skin_name, {}).get("caracter", ""))
	for p in PERSONALITIES:
		if p.id == suyo:
			personality = p
			return
	var total: int = 0
	for p in PERSONALITIES:
		total += p.weight
	var roll: int = randi() % total
	var acc: int = 0
	for p in PERSONALITIES:
		acc += p.weight
		if roll < acc:
			personality = p
			return


func get_coin_mult() -> float:
	return personality.coin_mult


func get_rep_mult() -> float:
	return personality.rep_mult


func _ready() -> void:
	add_to_group("customers")
	label = PedidoGlobo.new()
	label.hide()
	add_child(label)
	CharShadow.attach(self)
	_react_accum = randf_range(3.0, 7.0)
	if OrderManager.has_signal("order_completed"):
		OrderManager.order_completed.connect(_on_other_served)


## Burbuja corta (emoji) sobre la cabeza.
func _emote(txt: String, dur: float = 1.6) -> void:
	var b := Label.new()
	b.text = txt
	b.position = Vector2(-14, -72)
	b.add_theme_font_size_override(&"font_size", 18)
	b.add_theme_color_override(&"font_outline_color", Color(0, 0, 0, 0.9))
	b.add_theme_constant_override(&"outline_size", 4)
	b.modulate.a = 0.0
	b.z_index = 25
	add_child(b)
	var tw := create_tween()
	tw.tween_property(b, "modulate:a", 1.0, 0.2)
	tw.parallel().tween_property(b, "position:y", -84.0, dur)
	tw.tween_property(b, "modulate:a", 0.0, 0.3)
	tw.tween_callback(b.queue_free)


## Vida de la cola: mientras espera, mira alrededor / charla / se impacienta.
func _maybe_react(delta: float) -> void:
	_react_accum -= delta
	if _react_accum > 0.0:
		return
	_react_accum = randf_range(4.0, 8.0)
	var frac: float = _patience_remaining / maxf(1.0, patience_seconds)
	var pool: Array
	if frac < 0.33:
		pool = ["⏰", "💢", "😤", "😒"]
	elif is_instance_valid(_vecino):
		if Charla.libre(self) and randf() < 0.5:
			_charlar(_vecino)
			return
		pool = ["💬", "😊", "🗨", "♪", "☺"]
	else:
		pool = ["👀", "🤔", "…", "🎵", "💭"]
	_emote(pool.pick_random())


func _charlar(otro: CustomerAI) -> void:
	var c: Dictionary = Charlas.clientes(skin_name, otro.skin_name, AlbumManager.charlas_de(skin_name, otro.skin_name))
	AlbumManager.apuntar_charla(skin_name, otro.skin_name)
	var cuanto: float = Charla.empezar([self, otro] if c.primero == skin_name else [otro, self], c.frases).dura()
	for quien in [self, otro]:
		if quien._browse_pause > 0.0:   # curioseando: se queda a oírlo
			quien._browse_pause = maxf(quien._browse_pause, cuanto)


func _el_de_al_lado() -> CustomerAI:
	for c in get_tree().get_nodes_in_group("customers"):
		if c == self or not is_instance_valid(c):
			continue
		if (c.state == GameEnums.WorkerState.WAITING or c._browse_pause > 0.0) \
				and global_position.distance_to((c as Node2D).global_position) < 110.0:
			return c
	return null


## Reacciona cuando sirven a OTRO cliente (ánimo o envidia).
func _on_other_served(_o) -> void:
	if state != GameEnums.WorkerState.WAITING or _has_expired:
		return
	if randf() < 0.5:
		_emote(["👏", "😊", "🙂", "😮"].pick_random())
	else:
		_emote(["😒", "⏳", "😑", "😤"].pick_random())


func _process(delta: float) -> void:
	# Los coloca el primero de la lista, una vez por fotograma y para todos.
	if get_tree().get_first_node_in_group("customers") == self:
		_repartir_letreros(get_tree(), delta)
	if state == GameEnums.WorkerState.WAITING and not _has_expired:
		_mira_vecino -= delta
		if _mira_vecino <= 0.0:
			_mira_vecino = 1.0
			_vecino = _el_de_al_lado()
		if not Episodio.leyendo:   # en compañía se espera mejor
			_patience_remaining -= delta * (EN_COMPANIA if is_instance_valid(_vecino) else 1.0)
		_maybe_react(delta)
		label.paciencia(get_patience_fraction())
		if _patience_remaining <= 0.0:
			_has_expired = true
			expired.emit(self)
			if order != null and order.misterio != &"":
				_bocadillo("Ya se me pasará. ¡Gracias por escuchar!")
				label.hide()
				leave()
				return
			NotificationManager.post("Cliente impaciente se fue: %s" % (order.display_name if order else "—"), NotificationManager.Kind.ALERT)
			leave()


func _physics_process(_delta: float) -> void:
	if _vuelo != Vector2.INF:
		_volar(_delta)
		return
	if not _ruta.is_empty():
		_seguir_ruta(_delta)
		return
	match state:
		GameEnums.WorkerState.ARRIVING:
			if counter_point == null:
				return
			# Curioseo: visitar puntos de la tienda con pausas antes del mostrador.
			if _browse_pause > 0.0:
				velocity = Vector2.ZERO
				_browse_pause -= _delta
				if _browse_pause <= 0.0:
					_acabar_parada()
				elif not _is_seated:
					_update_anim(false)
				return
			if not _browse_points.is_empty():
				var bp: Vector2 = _browse_points[0].pos
				_move_toward(bp)
				_browse_watchdog += _delta
				if global_position.distance_to(bp) <= arrival_distance + 4.0 \
						or _browse_watchdog > 6.0:
					_browse_watchdog = 0.0
					_parar(global_position.distance_to(bp) <= 14.0)
				if not _is_seated:
					_update_anim(velocity.length_squared() > 4.0)
				return
			if order == null:   # ya lo ha visto todo
				leave()
				return
			var target_pos: Vector2 = counter_point.global_position + counter_offset
			_move_toward(target_pos)
			if global_position.distance_to(target_pos) <= arrival_distance:
				state = GameEnums.WorkerState.WAITING
				velocity = Vector2.ZERO
				if _sits:
					_sit_down()
				label.esperando()
				_show_greeting()
				arrived_at_counter.emit(self)
		GameEnums.WorkerState.WAITING:
			velocity = Vector2.ZERO
		GameEnums.WorkerState.LEAVING:
			if exit_point == null:
				queue_free()
				return
			_move_toward(exit_point.global_position)
			if global_position.distance_to(exit_point.global_position) <= arrival_distance:
				_salir()
	if not _is_seated:
		_update_anim(velocity.length_squared() > 4.0)


## Fuera se dibuja detrás del edificio (la pared lo tapa y por el hueco se le ve) y lo
## tapan las casas, menos en la acera de la puerta y por el aire.
func _en_la_calle(si: bool) -> void:
	_fuera = si
	var ante_la_puerta: bool = absf(global_position.y - PuertaTienda.ACERA) < 90.0 \
			and absf(global_position.x - PuertaTienda.UMBRAL.x) < 260.0
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	var en_calle: bool = si and _vuelo == Vector2.INF and not ante_la_puerta
	z_index = 0 if not si else -12 if villa == null or not en_calle else villa.capa_en(global_position)
	var spr: AnimatedSprite2D = get_node_or_null("AnimatedSprite2D")
	if spr != null:
		spr.material = VillaViva.material_gente() if en_calle else null
	if label != null:
		label.visible = not si and not _yendose and order != null


func _seguir_ruta(delta: float) -> void:
	var destino: Vector2 = _ruta[0]
	var umbral: float = PuertaTienda.UMBRAL.y
	velocity = Vector2.ZERO
	var puede: bool = true
	var cruza: bool = (global_position.y < umbral) != (destino.y < umbral) \
			and absf(global_position.x - PuertaTienda.UMBRAL.x) < 60.0
	if cruza:
		var puerta := get_tree().get_first_node_in_group("puerta_tienda") as PuertaTienda
		puede = puerta == null or puerta.pasar(not _yendose)
	if puede:
		var paso: float = move_speed * (1.6 if _fuera and _ruta.size() > 2 else 1.25)
		velocity = global_position.direction_to(destino) * paso
		global_position = global_position.move_toward(destino, paso * delta)
		_en_la_calle(global_position.y < umbral if cruza else _fuera)
	_update_anim(puede)
	if global_position.is_equal_approx(destino):
		_ruta.pop_front()
		if _ruta.is_empty() and _yendose:
			if _medio == &"escoba":
				_montar(Llegadas.cielo())
				return
			if _medio == &"portal":
				Llegadas.portal(get_parent(), global_position, 0.8)
			_desaparecer(0.5 if _medio == &"portal" else 0.0)


func _desaparecer(tras: float = 0.0) -> void:
	set_physics_process(false)
	_update_anim(false)
	var tw := create_tween()
	tw.tween_interval(tras)
	tw.tween_property(self, "modulate:a", 0.0, 0.4)
	tw.tween_callback(queue_free)


func _montar(destino: Vector2) -> void:
	_vuelo = destino
	_t_vuelo = randf() * TAU
	_escoba = Llegadas.escoba()
	var spr: AnimatedSprite2D = $AnimatedSprite2D
	spr.add_child(_escoba)
	if spr.sprite_frames.has_animation(&"sit_side"):
		spr.play(&"sit_side")
	$BlobShadow.hide()
	AudioManager.play_named(&"escoba", 0.08, -6.0)


## En escoba: en línea recta y frenando al llegar, con el cuerpo por encima de su sitio.
func _volar(delta: float) -> void:
	_t_vuelo += delta
	var falta: float = global_position.distance_to(_vuelo)
	var va: float = clampf(falta * 1.2, 45.0, 170.0) if not _yendose else 170.0
	var derecha: bool = _vuelo.x > global_position.x
	global_position = global_position.move_toward(_vuelo, va * delta)
	var spr: AnimatedSprite2D = $AnimatedSprite2D
	var alto: float = minf(falta * 0.3, 60.0) if not _yendose else move_toward(-spr.position.y, 60.0, 40.0 * delta)
	spr.position.y = -alto - (sin(_t_vuelo * 1.8) * 5.0 if alto > 20.0 else 0.0)
	spr.flip_h = derecha
	_escoba.flip_h = derecha
	_escoba.frame = int(_t_vuelo * 8.0) % 2
	_escoba.position = Vector2(-4.0 if derecha else 4.0, -28.0)
	_escoba.get_child(0).position = Vector2(-20 if derecha else 20, 12)
	_en_la_calle(true)
	if falta > 1.0:
		return
	if _yendose:
		_desaparecer()
		return
	_vuelo = Vector2.INF
	spr.position.y = 0.0
	_escoba.queue_free()
	$BlobShadow.show()


## Cruza la puerta y se va como vino. Para la tienda ya se ha ido.
func _salir() -> void:
	_yendose = true
	_ruta.clear()
	if _borde < 0:
		_borde = Llegadas.entrada()
	if _vuelo != Vector2.INF:
		_vuelo = Llegadas.cielo()   # ni se baja
	elif not is_physics_processing():
		queue_free()                # su portal aún no se había abierto
	else:
		if not _fuera:
			_ruta.append(Llegadas.PUERTA)
		if _medio == &"pie":
			_ruta.append_array(Llegadas.camino(_borde, Llegadas.PUERTA if not _fuera else global_position, true))
		else:
			_ruta.append(Llegadas.PUERTA + Vector2([-1.0, 1.0].pick_random() * randf_range(60.0, 110.0), 0))
	if label != null:
		label.hide()
	left.emit(self)


## Hacia dónde andar para no atravesar el mostrador: directo o por una esquina.
func _rodeando(destino: Vector2) -> Vector2:
	if not _cruza_mostrador(global_position, destino):
		return destino
	var mejor: Vector2 = destino
	var coste: float = INF
	for e in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var p: Vector2 = MOSTRADOR.get_center() + e * (MOSTRADOR.size * 0.5 + Vector2(4, 4))
		if global_position.distance_to(p) < 3.0 or _cruza_mostrador(global_position, p):
			continue
		var d: float = global_position.distance_to(p) + p.distance_to(destino) \
				+ (100.0 if _cruza_mostrador(p, destino) else 0.0)
		if d < coste:
			coste = d
			mejor = p
	return mejor


static func _cruza_mostrador(a: Vector2, b: Vector2) -> bool:
	for i in 25:
		if MOSTRADOR.has_point(a.lerp(b, i / 24.0)):
			return true
	return false


## Llega a una parada (o se rinde, si algo le corta el paso) y hace lo que toque.
func _parar(ha_llegado: bool) -> void:
	velocity = Vector2.ZERO
	_browse_pause = randf_range(2.0, 3.5)
	var p: Dictionary = _browse_points[0]
	# Ojo: un nodo ya liberado es == null, así que se pregunta por el tipo de parada.
	if p.tipo in [&"gato", &"charla", &"vitrina"] and (not is_instance_valid(p.nodo)
			or p.nodo.global_position.distance_to(p.pos) > 60.0):
		ha_llegado = false   # quien esperaba encontrar ya no está
	if not ha_llegado:
		_browse_pause = 0.2
		_browse_points[0].tipo = &"nada"
		return
	_facing = p.mira
	_facing_x = -1.0
	match p.tipo:
		&"butaca":
			_browse_pause = randf_range(8.0, 16.0)
			global_position = p.pos + Vector2(0, 2)
			_sit_down()
		&"fuego":
			_browse_pause = randf_range(4.0, 8.0)
			_emote("♪")
		&"gato":
			p.nodo.pet()
			_emote("♥")
		&"charla":
			_browse_pause = randf_range(4.0, 6.0)
			if not Charla.libre(self):
				_emote("💬")
				p.nodo._emote("😊")
		&"vitrina":
			_emote("👀")
	var otro: CustomerAI = p.nodo if p.tipo == &"charla" else _el_de_al_lado()
	if otro != null and Charla.libre(self):
		_charlar(otro)


func _acabar_parada() -> void:
	var p: Dictionary = _browse_points.pop_front()
	if _is_seated:
		_is_seated = false
		z_index = 0
	if p.tipo == &"butaca":
		butaca = Vector2.INF
	if p.tipo == &"vitrina" and is_instance_valid(p.nodo) and randf() < (0.6 if order == null else 0.25) + (0.25 if Temas.casa(RecepcionManager.tema, p.nodo.item) else 0.0) \
			and RecepcionManager.vender(p.nodo, self):
		_bocadillo("¡Me lo llevo! Y quédate el cambio." if especial else ["¡Me lo llevo!", "Justo lo que buscaba.", "Qué bonito, para mí."].pick_random())


func _sit_down() -> void:
	var spr: AnimatedSprite2D = get_node_or_null("AnimatedSprite2D")
	if spr == null or spr.sprite_frames == null:
		return
	# Dirección según hacia dónde apunta la silla.
	var face: StringName = &"down"
	if counter_point is CustomerChair:
		face = (counter_point as CustomerChair).facing
	var anim: StringName = &"sit_down"
	var flip: bool = false
	match face:
		&"up": anim = &"sit_up"
		&"left": anim = &"sit_side"
		&"right": anim = &"sit_side"; flip = true
		_: anim = &"sit_down"
	if not spr.sprite_frames.has_animation(anim):
		return  # aún sin hoja de sentado (lote en curso) → se queda de pie
	_is_seated = true
	spr.flip_h = flip
	spr.play(anim)
	z_index = 3
	global_position += SEAT_OFFSET


func _move_toward(target_pos: Vector2) -> void:
	var paso: Vector2 = _rodeando(target_pos)
	var falta: float = global_position.distance_to(paso)
	var delta: float = get_physics_process_delta_time()
	velocity = global_position.direction_to(paso) * move_speed
	if _atasco > ATASCO:   # otro cliente o un mueble en medio: se abre paso
		global_position = global_position.move_toward(paso, move_speed * delta)
		_atasco += delta
		if _atasco > ATASCO * 2.5:
			_atasco = 0.0
		return
	move_and_slide()
	var avanza: bool = falta - global_position.distance_to(paso) > move_speed * delta * 0.25
	_atasco = 0.0 if avanza else _atasco + delta


## Pedido recibido: un par de saltitos (y lo que traiga de regalo) y se va.
func celebrar(regalo: ItemData = null) -> void:
	_has_expired = true   # ya está servido: se acabó la cuenta atrás
	if label != null:
		label.hide()
	var spr: AnimatedSprite2D = get_node_or_null("AnimatedSprite2D")
	if regalo != null:
		_ofrecer(regalo)
	if spr == null:
		leave()
		return
	var y: float = spr.position.y
	var tw := create_tween()
	for alto in [12.0, 7.0]:
		tw.tween_property(spr, "position:y", y - alto, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(spr, "position:y", y, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_interval(1.0 if regalo != null else 0.15)
	tw.tween_callback(leave)


func _ofrecer(regalo: ItemData) -> void:
	_bocadillo("¡Esto es para ti!")
	if regalo.icon == null:
		return
	var s := Sprite2D.new()
	s.texture = regalo.icon
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.scale = Vector2.ONE * 30.0 / float(regalo.icon.get_height())
	s.position = Vector2(0, -30)
	s.z_index = 26
	add_child(s)
	var tw := s.create_tween()
	tw.tween_property(s, "position:y", -92.0, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.0)
	tw.tween_property(s, "modulate:a", 0.0, 0.3)
	tw.tween_callback(s.queue_free)


## Solo quien no sabe qué pedir: se le pulsa para oírle.
func _hacer_pulsable() -> void:
	var a := Area2D.new()
	var f := CollisionShape2D.new()
	f.shape = RectangleShape2D.new()
	f.shape.size = Vector2(44, 92)
	f.position = Vector2(0, -44)
	a.add_child(f)
	add_child(a)
	a.input_event.connect(func(_v, e, _s):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT \
				and state == GameEnums.WorkerState.WAITING and not BuildManager.is_active():
			for o in OrderManager.get_active_orders():
				if o.customer == self:
					OrderManager.misterio_abierto = o
					UIManager.open(&"misterio"))


func leave() -> void:
	butaca = Vector2.INF
	if _is_seated:
		_is_seated = false
		z_index = 0
	state = GameEnums.WorkerState.LEAVING
	# Si aún no había entrado, se da la vuelta.
	if not _ruta.is_empty() and not _yendose:
		if _fuera:
			_salir()
		else:
			_ruta.clear()


func _update_label() -> void:
	if order == null or (order.requested_item == null and order.misterio == &""):
		return
	label.pedir(order, personality.emoji, AlbumManager.nombre(skin_name) if AlbumManager.es_conocido(skin_name) else "")


func _alto_letrero() -> float:
	return label.position.y if label.visible else SOBRE_LA_CABEZA


## Reparte los letreros de todos los clientes para que no se pisen: el que está más
## cerca de la cámara se queda en su sitio y los de detrás suben lo que haga falta.
static func _repartir_letreros(arbol: SceneTree, delta: float) -> void:
	var gente: Array = arbol.get_nodes_in_group("customers").filter(func(c):
		return c.label != null and c.visible and (c.label.visible or is_instance_valid(c._globo)))
	gente.sort_custom(func(a, b):
		return a.global_position.y > b.global_position.y if not is_equal_approx(a.global_position.y, b.global_position.y) \
				else a.get_instance_id() < b.get_instance_id())
	var puestos: Array[Rect2] = []
	for c in gente:
		c.label.reset_size()
		var tam: Vector2 = c.label.size if c.label.visible else Vector2.ZERO   # quien no pide no guarda sitio
		var alto: float = ALTO_GLOBO if is_instance_valid(c._globo) else 0.0
		var ancho: float = maxf(tam.x, c._globo.get_minimum_size().x if alto > 0.0 else 0.0)
		var y: float = SOBRE_LA_CABEZA - tam.y
		var r := Rect2(c.global_position + Vector2(-ancho * 0.5, y - alto), Vector2(ancho, tam.y + alto))
		var choca: bool = true
		while choca:
			choca = false
			for p in puestos:
				if r.intersects(p):
					r.position.y = p.position.y - r.size.y - 2.0
					choca = true
		puestos.append(r)
		y = r.position.y + alto - c.global_position.y
		# Se desliza en vez de saltar cuando alguien pasa por delante.
		c.label.position = Vector2(-tam.x * 0.5, lerpf(c.label.position.y, y, 1.0 - exp(-12.0 * delta)))
		if alto > 0.0:
			c._globo.position.y = c.label.position.y - ALTO_GLOBO


func _show_greeting() -> void:
	# ponytail: Label temporal sobre la cabeza. Sin scene file ni tween manager.
	var lines: Array = personality.get("greetings", [])
	if AlbumManager.es_conocido(skin_name):
		lines = _saludos_de_conocido()
	if not lines.is_empty():
		_bocadillo(lines.pick_random())


func _saludos_de_conocido() -> Array:
	if AlbumManager.dias_sin_venir(skin_name) >= 3:
		return ["¡Cuánto tiempo! Te echaba de menos.", "He estado de viaje. ¡Qué ganas de volver!"]
	if order != null and order.requested_item != null \
			and order.requested_item.id == AlbumManager.favorito(skin_name):
		return ["Lo de siempre, por favor.", "Ya sabes lo que me gusta.", "¿Me guardaste lo mío?"]
	match AlbumManager.trato(skin_name):
		3: return ["¡Mi tienda favorita!", "Pasaba a verte, y de paso…", "Contigo da gusto."]
		2: return ["¡Otra vez por aquí!", "Hoy me apetece cambiar."]
	return ["¡Hola de nuevo!", "Me acuerdo de este sitio."]


func _bocadillo(texto: String, cuanto: float = GREETING_DURATION) -> void:
	_globo = Charla.globo(self, texto, _alto_letrero() - ALTO_GLOBO, cuanto)
