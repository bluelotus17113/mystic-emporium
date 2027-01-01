extends Node
## Orquesta el Asedio (opt-in): los ogros entran por la izquierda del Patio Natural y
## avanzan hacia el cultivo (la base). Se defiende con torretas, ayudantes y la maga.
## Ganar da recompensa; perder no quita nada: se cobra lo aguantado.
##
## Las batallas de la historia (ver Ogros) se descubren explorando la isla, y las empieza
## siempre quien juega: `capitulo` son las ganadas y `escenas`, lo que ya se ha leído.

signal siege_started
signal siege_ended(won: bool)
signal paz                       ## el farol de la cordillera está encendido (o se carga así)
signal base_hp_changed(hp: float, max_hp: float)

enum State { IDLE, ACTIVE }

signal wave_changed(wave: int, total: int)
signal prep_tick(seconds_left: int)

const PREP_SECONDS: float = 8.0  ## aviso previo para colocar defensas de última hora
const BASE_MAX_HP: float = 260.0
const CORAZA_WALK := "res://art/sprites/characters/ogre_walk_coraza.png"
const FAROL := preload("res://scenes/environment/decorations/decoration_lantern.tscn")
## Los faroles que se ponen la noche del Rey, respecto al huerto.
const FAROLES: Array[Vector2] = [Vector2(-190, -130), Vector2(-190, 130), Vector2(-400, 0), Vector2(-560, -170), Vector2(-560, 170), Vector2(-760, 0)]
const CADA_ASCUA: float = 5.0
const CADA_SOPLO: float = 9.0
const BOSS_WALK := "res://art/sprites/characters/ogre_boss_walk.png"

## Tipos de ogro. hp/dmg/reward son multiplicadores sobre el valor de la oleada.
const VARIANTS: Array = [
	{"name": "Explorador", "hp": 0.55, "smin": 46.0, "smax": 60.0, "dmg": 0.6, "reward": 0.7, "scale": 0.8, "tint": Color(0.8, 1.0, 0.85)},
	{"name": "Bruto", "hp": 1.0, "smin": 26.0, "smax": 36.0, "dmg": 1.0, "reward": 1.0, "scale": 1.0, "tint": Color(1, 1, 1)},
	{"name": "Coloso", "hp": 2.1, "smin": 17.0, "smax": 24.0, "dmg": 1.8, "reward": 1.7, "scale": 1.35, "tint": Color(1.0, 0.82, 0.78)},
]
const WAVE_SIZE: int = 6
const TOTAL_WAVES: int = 3
const BREAK_SECONDS: float = 6.0
## Cuánto a la izquierda (fuera de la pradera usable) aparecen los ogros, para
## verlos venir desde lejos con un trayecto largo. Limitado al borde del mapa.
const APPROACH_MARGIN: float = 800.0
const VERTICAL: float = 480.0    ## lo mismo, para los que vienen de arriba o de abajo
const VENTAS_RUMOR: int = 12   ## desde cuándo se oye hablar de las pisadas

var state: int = State.IDLE
var base_position: Vector2 = Vector2.ZERO
var _to_spawn: int = 0
var _spawn_cd: float = 0.0
var _alive: int = 0
var _wave: int = 0
var _prep_cd: float = 0.0
var _in_break: bool = false
var _break_cd: float = 0.0
var _wave_hp: float = 60.0
var _wave_dmg: float = 8.0
var _wave_reward: int = 12
var _diff: float = 1.0        ## multiplicador de dificultad (rep + nivel natural)
var _total_waves: int = TOTAL_WAVES
var _base_hp_max: float = BASE_MAX_HP
var _ganados: int = 0  ## asedios repelidos en total (persistido; perder no los borra)
var _base_node: Node2D = null
var _base_bar: HealthBar = null
var capitulo: int = 0
var escenas: Array[StringName] = []
var rumor: bool = false                ## ya se ha oído lo de las pisadas
var _cap: Dictionary = {}              ## el de Ogros.CAPITULOS que se está librando; {} = asedio suelto
var _cola: Array = []                  ## en la historia, los que faltan por salir, ya elegidos
var _noche: NocheOgros = null
var _mirar: float = 0.0
var _otra: float = 0.0                 ## lo que falta para la siguiente ascua o el siguiente soplido
var _faroles: Array[Node2D] = []
var _rey: SiegeEnemy = null


func get_save_state() -> Dictionary:
	return {"streak": _ganados, "capitulo": capitulo, "rumor": rumor,
		"escenas": escenas.map(func(e): return String(e))}


func load_save_state(data: Dictionary) -> void:
	_ganados = int(data.get("streak", 0))
	capitulo = clampi(int(data.get("capitulo", 0)), 0, Ogros.CAPITULOS.size())
	rumor = bool(data.get("rumor", false))
	escenas.assign(data.get("escenas", []).map(func(e): return StringName(e)).filter(func(e): return Ogros.E.has(e)))
	if en_paz():
		paz.emit()


## ── La historia ─────────────────────────────────────────────────────────

## La batalla que ya se puede librar, o {}.
func pendiente() -> Dictionary:
	if capitulo >= Ogros.CAPITULOS.size() or Ogros.CAPITULOS[capitulo].lugar not in escenas:
		return {}
	return Ogros.CAPITULOS[capitulo]


## Lo mismo, si es de pelear: la entrega no lo es.
func reto() -> Dictionary:
	var c: Dictionary = pendiente()
	return {} if c.has("entrega") else c


## Con el farol entregado, los ogros son vecinos y el asedio, un juego.
func en_paz() -> bool:
	return capitulo >= Ogros.CAPITULOS.size()


func _encargo() -> Array:
	return [{"item": RecipeManager.find_recipe_by_id(&"craft_farol_cordillera").output_item, "qty": 1}]


func puede_entregar() -> bool:
	return pendiente().has("entrega") and InventoryManager.has_items(_encargo())


func entregar() -> void:
	if not puede_entregar() or not Episodio.se_puede(get_tree()):
		return
	InventoryManager.consume_items(_encargo())
	_cap = pendiente()
	_ganar_capitulo()
	EpisodioOgros.poner_en(get_tree(), _cap.despues)
	paz.emit()
	for w in get_tree().get_nodes_in_group("workers"):
		w._vida.recordar(&"ogros", Charlas.OGROS[capitulo - 1][0], 5)


func _ganar_capitulo() -> void:
	capitulo += 1
	rumor = true
	InventoryManager.add_coins(_cap.monedas)
	InventoryManager.add_reputation(_cap.fama)
	AudioManager.play_named(&"siege_victory")


## La escena sin leer que espera en ese lugar, o &"".
func escena_en(lugar: StringName) -> StringName:
	var i: int = Ogros.de_lugar(lugar)
	if i < 0 or i > capitulo:
		return &""
	if lugar not in escenas:
		return lugar
	var d: StringName = Ogros.CAPITULOS[i].despues
	return d if capitulo > i and d not in escenas else &""


## El lugar donde espera el siguiente capítulo, esté ya en el mapa o no; &"" si ninguno.
func pista() -> StringName:
	if capitulo >= Ogros.CAPITULOS.size() or not rumor:
		return &""
	var l: StringName = Ogros.CAPITULOS[capitulo].lugar
	return &"" if l in escenas else l


func ver_escena(id: StringName) -> void:
	if id in escenas:
		return
	escenas.append(id)
	var i: int = Ogros.de_lugar(id)
	if i >= 0:
		TutorialManager.abrir(&"siege")
		if IslaManager.visitar(id):
			NotificationManager.post("%s: %s." % [IslaManager.lugar(id).nombre, IslaManager.premio(IslaManager.lugar(id))], NotificationManager.Kind.REWARD)
		_regalar(Ogros.CAPITULOS[i].plano, "Entre las tiendas había un plano: %s.")
	else:
		for c in Ogros.CAPITULOS:
			if c.despues == id:
				_regalar(c.recuerdo, "Para la tienda: %s. Está en Construir.")
				if c.has("receta"):
					RecipeManager.unlock_recipe(RecipeManager.find_recipe_by_id(c.receta))


func _regalar(id: StringName, texto: String) -> void:
	var b: BuildableData = BuildManager._find_buildable_by_id(id) if id != &"" else null
	if b != null and b not in BuildManager.get_unlocked_buildables():
		BuildManager.unlock_buildable(b, true)
		NotificationManager.post(texto % b.display_name, NotificationManager.Kind.REWARD)


## Una sola vez, cuando ya hay oficio: dónde empezar a buscar.
func _oir_rumor() -> void:
	if rumor or StatsManager.get_stat("orders_completed") < VENTAS_RUMOR or not TutorialManager.esta_abierto(&"isla") \
			or TutorialManager.active or TutorialManager.hablando or TutorialManager.en_escena \
			or UIManager.get_active_panel_name() != &"" or WindowController.is_compact():
		return
	var ui: Node = get_tree().current_scene.get_node_or_null("UICanvas") if get_tree().current_scene != null else null
	if ui == null:
		return
	rumor = true
	if &"huellas" not in escenas:
		Tarjeta.mostrar(ui, "Pisadas en la nieve", ["Un cliente jura que hay pisadas enormes en la nieve, al norte del bosque. Lo he apuntado en el mapa de la isla con una interrogación."], "", Callable(), Bocadillo.SORPRESA)


## ¿Lo alumbra algo? De día, siempre.
func se_ve(p: Vector2) -> bool:
	return _noche == null or _noche.se_ve(p)


## ── La batalla ──────────────────────────────────────────────────────────


## Escala la dificultad con la progresión: reputación y nivel del Patio Natural.
func _compute_difficulty() -> void:
	# En raíz: en línea recta, con 15.000 de reputación venían 450 ogros por oleada.
	var rep_tier: float = sqrt(InventoryManager.reputation) / 10.0
	var lvl: int = ZoneExpansionManager.natural_level
	_diff = 1.0 + rep_tier * 0.15 + float(lvl) * 0.10
	_total_waves = TOTAL_WAVES
	_base_hp_max = BASE_MAX_HP * (1.0 + float(lvl) * 0.10)


func get_difficulty() -> float:
	return _diff


func current_wave() -> int:
	return _wave


func total_waves() -> int:
	return _total_waves


## Ogros que faltan por aparecer + los que siguen vivos.
func enemies_left() -> int:
	return _to_spawn + _alive


func is_active() -> bool:
	return state == State.ACTIVE


func can_start() -> bool:
	return state == State.IDLE and _natural_rect().size != Vector2.ZERO


func request_start() -> bool:
	if state == State.ACTIVE:
		NotificationManager.post("Ya hay un asedio en curso.", NotificationManager.Kind.INFO)
		return false
	if not can_start():
		NotificationManager.post("No se puede iniciar el asedio ahora.", NotificationManager.Kind.INFO)
		return false
	_start(reto())
	return true


func _start(cap: Dictionary = {}) -> void:
	_cap = cap
	_compute_difficulty()
	if not cap.is_empty():   # en la historia todo el mundo libra la misma batalla
		_diff = 1.0
		_total_waves = cap.oleadas.size()
		_base_hp_max = BASE_MAX_HP
	var rect: Rect2 = _natural_rect()
	base_position = Isla.a_tierra(Vector2(rect.end.x - 90.0, rect.get_center().y))
	_wave = 0
	_alive = 0
	_in_break = false
	_prep_cd = PREP_SECONDS
	state = State.ACTIVE
	_spawn_base()
	if cap.get("noche", false) or cap.get("niebla", false):
		_noche = NocheOgros.new()
		_noche.niebla = cap.get("niebla", false)
		_noche.visible = _in_natural()
		_otra = CADA_SOPLO
		get_tree().get_first_node_in_group("world_container").add_child(_noche)
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if _in_natural():
		cam.mirar_isla(rect.get_center())
	siege_started.emit()
	base_hp_changed.emit(_base_hp_max, _base_hp_max)
	AudioManager.play_named(&"siege_horn")
	NotificationManager.post("Los ogros bajan a jugar. Prepara tus defensas." if en_paz() else "Los ogros se acercan. Prepara tus defensas.", NotificationManager.Kind.ALERT)


## Prepara la siguiente oleada: más grande y más dura que la anterior.
func _next_wave() -> void:
	_wave += 1
	_to_spawn = WAVE_SIZE + (_wave - 1) * 2 + int((_diff - 1.0) * 4.0)
	_spawn_cd = 0.6
	_wave_hp = (50.0 + float(_wave - 1) * 22.0) * _diff
	_wave_dmg = (7.0 + float(_wave - 1) * 2.0) * _diff
	_wave_reward = int(float(10 + _wave * 4) * _diff)
	if not _cap.is_empty():
		_cola.clear()
		for v in VARIANTS.size():
			for i in int(_cap.oleadas[_wave - 1][v]):
				_cola.append(VARIANTS[v])
		_cola.shuffle()
		_to_spawn = _cola.size()
	wave_changed.emit(_wave, _total_waves)
	AudioManager.play_named(&"wave_alarm")
	NotificationManager.post("Oleada %d de %d: %d ogros%s." % [_wave, _total_waves, _to_spawn, por_donde()], NotificationManager.Kind.ALERT)
	if _wave >= _total_waves and (_cap.is_empty() or _cap.has("rey")):
		_spawn_boss()


func _process(delta: float) -> void:
	if state != State.ACTIVE:
		_mirar -= delta
		if _mirar <= 0.0 and not rumor:
			_mirar = 2.0
			_oir_rumor()
		return
	if _prep_cd > 0.0:
		_prep_cd -= delta
		prep_tick.emit(int(ceil(_prep_cd)))
		if _prep_cd <= 0.0:
			_next_wave()
		return
	_estorbar(delta)
	if _in_break:
		_break_cd -= delta
		if _break_cd <= 0.0:
			_in_break = false
			_next_wave()
		return
	if _to_spawn > 0:
		_spawn_cd -= delta
		if _spawn_cd <= 0.0:
			_spawn_cd = randf_range(0.9, 2.1)
			_spawn_ogre()
	elif _alive <= 0:
		# Oleada despejada: ¿siguiente o victoria?
		if _wave >= _total_waves:
			_end(true)
		else:
			_in_break = true
			_break_cd = BREAK_SECONDS
			NotificationManager.post("Se han vuelto por donde vinieron. Pero vienen más.", NotificationManager.Kind.INFO)


## Lo propio de cada batalla: las ascuas de Tizón y los soplidos del Rey.
func _estorbar(delta: float) -> void:
	if _cap.get("coraza", false):
		_otra -= delta
		if _otra <= 0.0 and get_tree().get_nodes_in_group("ascuas").size() < 4:
			_otra = CADA_ASCUA
			var a := Ascua.new()
			a.visible = _in_natural()
			get_tree().get_first_node_in_group("world_container").add_child(a)
			a.caer(Isla.a_tierra(base_position + Vector2(randf_range(-420.0, -120.0), randf_range(-170.0, 170.0))))
	elif is_instance_valid(_rey) and _rey.is_in_group("siege_enemies"):
		_otra -= delta
		if _otra <= 0.0:
			_otra = CADA_SOPLO
			soplar()


## El Rey sopla y se apagan los tres faroles que tenga más cerca.
func soplar() -> void:
	var cerca: Array = get_tree().get_nodes_in_group("lanterns").filter(func(f):
		return not f.apagado and f.global_position.distance_to(_rey.global_position) < 900.0)
	if cerca.is_empty():
		return
	cerca.sort_custom(func(a, b): return a.global_position.distance_squared_to(_rey.global_position) < b.global_position.distance_squared_to(_rey.global_position))
	_rey.coger_aire()
	AudioManager.play_positional(&"soplido", _rey.global_position)
	for f in cerca.slice(0, 3):
		SoploFx.de(_rey, f)
		f.soplar()


func _spawn_ogre() -> void:
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	var rect: Rect2 = _natural_rect()
	# Aparecen lejos, a la izquierda (hacia el borde del mapa), y se ven venir.
	var map: Rect2 = ZoneExpansionManager.map_rect()
	var spawn_x: float = maxf(map.position.x + 30.0, rect.position.x - APPROACH_MARGIN) - randf_range(0.0, 160.0)
	var v: Dictionary = _pick_variant() if _cola.is_empty() else _cola.pop_back()
	var e := SiegeEnemy.new()
	e.add_to_group("natural_visual")
	world.add_child(e)
	var p := Vector2(spawn_x, randf_range(rect.position.y + 40.0, rect.end.y - 40.0))
	var de: Array = _lados()
	var lado: StringName = de[_to_spawn % de.size()]
	if lado != &"oeste":
		p.x = randf_range(rect.get_center().x, rect.end.x)
		p.y = rect.position.y - VERTICAL if lado == &"norte" else rect.end.y + VERTICAL
	e.global_position = Isla.a_tierra(p)
	e.setup(base_position,
		_wave_hp * float(v["hp"]),
		randf_range(float(v["smin"]), float(v["smax"])),
		_wave_dmg * float(v["dmg"]),
		int(float(_wave_reward) * float(v["reward"])))
	var hierro: bool = _cap.get("coraza", false) and v != VARIANTS[0]
	e.set_variant(float(v["scale"]), v["tint"], false, String(v["name"]), CORAZA_WALK if hierro else "")
	e.coraza = hierro
	e.visible = _in_natural()
	_alive += 1
	_to_spawn -= 1


## Por dónde vienen en esta oleada.
func _lados() -> Array:
	var todos: Array = _cap.get("lados", [])
	return [&"oeste"] if todos.is_empty() else todos[clampi(_wave - 1, 0, todos.size() - 1)]


## «, por el norte y el oeste»; nada si solo hay un camino en toda la batalla.
func por_donde() -> String:
	return "" if not _cap.has("lados") else ", por el " + " y el ".join(_lados()).replace("norte y el sur y", "norte, el sur y")


## El tambor del huerto: abre un claro en la niebla y a los que pilla dentro les entra el baile.
func tocar_tambor() -> void:
	if not is_active() or _noche == null:
		return
	_noche.abrir()
	for e in get_tree().get_nodes_in_group("siege_enemies"):
		if e.global_position.distance_to(base_position) < NocheOgros.CLARO:
			e.bailar(2.5)


## Elige un tipo de ogro; los Colosos son más probables en oleadas avanzadas.
func _pick_variant() -> Dictionary:
	var wf: float = float(_wave) / float(maxi(1, _total_waves))
	var r: float = randf()
	if r < 0.30:
		return VARIANTS[0]  # Explorador
	if r < 0.30 + wf * 0.40:
		return VARIANTS[2]  # Coloso
	return VARIANTS[1]  # Bruto


## Jefe de la última oleada: el Ogro Rey (enorme, mucho HP, HP bar con nombre).
func _spawn_boss() -> void:
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	var rect: Rect2 = _natural_rect()
	var map: Rect2 = ZoneExpansionManager.map_rect()
	var e := SiegeEnemy.new()
	e.add_to_group("natural_visual")
	world.add_child(e)
	e.global_position = Isla.a_tierra(Vector2(
		maxf(map.position.x + 30.0, rect.position.x - APPROACH_MARGIN),
		rect.get_center().y))
	var boss_hp: float = 320.0 * _diff + _wave_hp * 3.0   # _wave_hp ya lleva la dificultad
	e.setup(base_position, boss_hp, 21.0, _wave_dmg * 2.2, _wave_reward * 8)
	var walk: String = BOSS_WALK if ResourceLoader.exists(BOSS_WALK) else ""
	e.set_variant(1.85, Color(1.0, 0.55, 0.5), true, "Ogro Rey", walk)
	_rey = e
	e.visible = _in_natural()
	_alive += 1
	AudioManager.play_named(&"siege_horn")
	NotificationManager.post("¡El Ogro Rey encabeza la última oleada!", NotificationManager.Kind.ALERT)


func damage_base(amount: float) -> void:
	if state != State.ACTIVE or _base_bar == null:
		return
	var barra: HealthBar = _base_bar   # si cae, _end() la suelta
	barra.take_damage(amount)
	base_hp_changed.emit(barra.hp, barra.max_hp)


func on_enemy_died(_e: Node) -> void:
	_alive = maxi(0, _alive - 1)


func _spawn_base() -> void:
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	_base_node = Node2D.new()
	_base_node.add_to_group("natural_visual")
	_base_node.z_index = 1
	world.add_child(_base_node)
	_base_node.global_position = base_position
	_base_node.visible = _in_natural()
	var huerto := Sprite2D.new()
	huerto.texture = load("res://art/sprites/environment/siege_huerto.png")
	huerto.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	huerto.scale = Vector2(2, 2)
	huerto.offset.y = -huerto.texture.get_height() * 0.5 + 4
	_base_node.add_child(huerto)
	if _cap.get("niebla", false):
		var t := Tambor.new()
		t.batalla = true
		_base_node.add_child(t)
		t.position = Vector2(80, 22)
	if _cap.has("rey"):
		for d in FAROLES:
			var f: Node2D = FAROL.instantiate()
			f.add_to_group("natural_visual")
			f.visible = _in_natural()
			world.add_child(f)
			f.global_position = Isla.a_tierra(base_position + d)
			_faroles.append(f)
	_base_bar = HealthBar.new()
	_base_node.add_child(_base_bar)
	_base_bar.setup(_base_hp_max, -84.0, true)
	_base_bar.died.connect(func(): _end(false))


func _end(won: bool) -> void:
	if state != State.ACTIVE:
		return
	state = State.IDLE
	for e in get_tree().get_nodes_in_group("siege_enemies"):
		if is_instance_valid(e):
			e.queue_free()
	if _base_node != null and is_instance_valid(_base_node):
		_base_node.queue_free()
	_base_node = null
	_base_bar = null
	_cola.clear()
	_rey = null
	for f in _faroles:
		f.queue_free()
	_faroles.clear()
	for f in get_tree().get_nodes_in_group("lanterns"):
		f.encender()
	get_tree().call_group("ascuas", "queue_free")
	if _noche != null:
		_noche.acabar()
		_noche = null
	if won and not _cap.is_empty():
		_ganar_capitulo()
		NotificationManager.post("El huerto sigue en pie: +%d monedas." % _cap.monedas, NotificationManager.Kind.REWARD)
		_maybe_unlock_trophy()
		var luego: StringName = _cap.despues   # si ahora no se puede, espera en su lugar
		get_tree().create_timer(2.6).timeout.connect(func(): EpisodioOgros.poner_en(get_tree(), luego))
	elif won:
		var veterania: float = 1.0 + minf(_ganados, 10.0) * 0.1   # +10 % por cada uno repelido, hasta el doble
		_ganados += 1
		var reward: int = int(float(200 + _total_waves * 60) * _diff * veterania)
		InventoryManager.add_coins(reward)
		InventoryManager.add_reputation(8 + mini(_ganados, 10))
		var msg: String = ("Has ganado la partida: +%d monedas." if en_paz() else "Asedio repelido: +%d monedas.") % reward
		if _ganados >= 2:
			msg += " Ya van %d." % _ganados
		NotificationManager.post(msg, NotificationManager.Kind.INFO)
		AudioManager.play_named(&"siege_victory")
		_maybe_unlock_trophy()
	else:
		var aguante: int = int(float(maxi(0, _wave - 1) * 40) * _diff)
		InventoryManager.add_coins(aguante)
		NotificationManager.post("Esta vez han pasado, pero no se ha perdido nada." + (" Por aguantar: +%d monedas." % aguante if aguante > 0 else ""), NotificationManager.Kind.INFO)
		AudioManager.play_named(&"siege_defeat")
	siege_ended.emit(won)


## Recompensa especial: la primera victoria desbloquea el Trofeo de Asedio.
func _maybe_unlock_trophy() -> void:
	var bd: BuildableData = BuildManager._find_buildable_by_id(&"build_siege_trophy")
	if bd == null:
		return
	if bd in BuildManager.get_unlocked_buildables():
		return
	BuildManager.unlock_buildable(bd)
	NotificationManager.post("Nuevo en Construir: el Trofeo de Asedio.", NotificationManager.Kind.INFO)


## El campo de batalla: el centro del patio, donde está el huerto. Con el patio entero
## los ogros tardaban minutos en cruzarlo y el cultivo quedaba lejísimos de todo.
func _natural_rect() -> Rect2:
	var r: Rect2 = GridManager.get_zone_rect(GameEnums.ZoneType.NATURE)
	var t: Vector2 = r.size.min(Vector2(1250, 700))
	return Rect2(r.get_center() - t * 0.5, t)


func _in_natural() -> bool:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	return cam != null and cam.has_method("get_current_zone") and cam.get_current_zone().name == &"natural"
