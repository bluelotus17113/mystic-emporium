extends Node
## Orquesta el minijuego de Asedio (opt-in): una oleada de ogros entra por la
## izquierda del Patio Natural y avanza hacia el cultivo (la base). El jugador lo
## defiende con torretas (y luego workers/protagonista). Ganar da recompensa;
## perder no quita nada: se cobra lo aguantado. No es persistente: empieza y termina.

signal siege_started
signal siege_ended(won: bool)
signal base_hp_changed(hp: float, max_hp: float)

enum State { IDLE, ACTIVE }

signal wave_changed(wave: int, total: int)
signal prep_tick(seconds_left: int)

const PREP_SECONDS: float = 8.0  ## aviso previo para colocar defensas de última hora
const BASE_MAX_HP: float = 260.0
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
const APPROACH_MARGIN: float = 1200.0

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


func get_save_state() -> Dictionary:
	return {"streak": _ganados}


func load_save_state(data: Dictionary) -> void:
	_ganados = int(data.get("streak", 0))


## Escala la dificultad con la progresión: reputación y nivel del Patio Natural.
func _compute_difficulty() -> void:
	# En raíz: en línea recta, con 15.000 de reputación venían 450 ogros por oleada.
	var rep_tier: float = sqrt(InventoryManager.reputation) / 10.0
	var lvl: int = ZoneExpansionManager.natural_level
	_diff = 1.0 + rep_tier * 0.15 + float(lvl) * 0.10
	_total_waves = clampi(TOTAL_WAVES + int((rep_tier + float(lvl)) / 3.0), TOTAL_WAVES, 6)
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
	_start()
	return true


func _start() -> void:
	_compute_difficulty()
	var rect: Rect2 = _natural_rect()
	base_position = Isla.a_tierra(Vector2(rect.end.x - 90.0, rect.get_center().y))
	_wave = 0
	_alive = 0
	_in_break = false
	_prep_cd = PREP_SECONDS
	state = State.ACTIVE
	_spawn_base()
	siege_started.emit()
	base_hp_changed.emit(_base_hp_max, _base_hp_max)
	AudioManager.play_named(&"siege_horn")
	NotificationManager.post("🏰 ¡ASEDIO! Prepara tus defensas… los ogros se acercan.", NotificationManager.Kind.ALERT)


## Prepara la siguiente oleada: más grande y más dura que la anterior.
func _next_wave() -> void:
	_wave += 1
	_to_spawn = WAVE_SIZE + (_wave - 1) * 2 + int((_diff - 1.0) * 4.0)
	_spawn_cd = 0.6
	_wave_hp = (50.0 + float(_wave - 1) * 22.0) * _diff
	_wave_dmg = (7.0 + float(_wave - 1) * 2.0) * _diff
	_wave_reward = int(float(10 + _wave * 4) * _diff)
	wave_changed.emit(_wave, _total_waves)
	AudioManager.play_named(&"wave_alarm")
	NotificationManager.post("🌊 Oleada %d/%d — ¡%d ogros!" % [_wave, _total_waves, _to_spawn], NotificationManager.Kind.ALERT)
	if _wave >= _total_waves:
		_spawn_boss()


func _process(delta: float) -> void:
	if state != State.ACTIVE:
		return
	if _prep_cd > 0.0:
		_prep_cd -= delta
		prep_tick.emit(int(ceil(_prep_cd)))
		if _prep_cd <= 0.0:
			_next_wave()
		return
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
			NotificationManager.post("✔ Oleada repelida. Prepárate para la siguiente…", NotificationManager.Kind.INFO)


func _spawn_ogre() -> void:
	var world: Node = get_tree().get_first_node_in_group("world_container")
	if world == null:
		return
	var rect: Rect2 = _natural_rect()
	# Aparecen lejos, a la izquierda (hacia el borde del mapa), y se ven venir.
	var map: Rect2 = ZoneExpansionManager.map_rect()
	var spawn_x: float = maxf(map.position.x + 30.0, rect.position.x - APPROACH_MARGIN) - randf_range(0.0, 160.0)
	var v: Dictionary = _pick_variant()
	var e := SiegeEnemy.new()
	e.add_to_group("natural_visual")
	world.add_child(e)
	e.global_position = Isla.a_tierra(Vector2(
		spawn_x,
		randf_range(rect.position.y + 40.0, rect.end.y - 40.0)))
	e.setup(base_position,
		_wave_hp * float(v["hp"]),
		randf_range(float(v["smin"]), float(v["smax"])),
		_wave_dmg * float(v["dmg"]),
		int(float(_wave_reward) * float(v["reward"])))
	e.set_variant(float(v["scale"]), v["tint"], false, String(v["name"]))
	e.visible = _in_natural()
	_alive += 1
	_to_spawn -= 1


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
	e.visible = _in_natural()
	_alive += 1
	AudioManager.play_named(&"siege_horn")
	NotificationManager.post("👑 ¡El OGRO REY encabeza la última oleada!", NotificationManager.Kind.ALERT)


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
	var lbl := Label.new()
	lbl.text = "🌱"
	lbl.add_theme_font_size_override(&"font_size", 30)
	lbl.position = Vector2(-16, -60)
	_base_node.add_child(lbl)
	_base_bar = HealthBar.new()
	_base_node.add_child(_base_bar)
	_base_bar.setup(_base_hp_max, -66.0, true)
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
	if won:
		var veterania: float = 1.0 + minf(_ganados, 10.0) * 0.1   # +10 % por cada uno repelido, hasta el doble
		_ganados += 1
		var reward: int = int(float(200 + _total_waves * 60) * _diff * veterania)
		InventoryManager.add_coins(reward)
		InventoryManager.add_reputation(8 + mini(_ganados, 10))
		var msg: String = "🏆 ¡Asedio repelido! +%d ⚜" % reward
		if _ganados >= 2:
			msg += "  ·  Ya van %d" % _ganados
		NotificationManager.post(msg, NotificationManager.Kind.INFO)
		AudioManager.play_named(&"siege_victory")
		_maybe_unlock_trophy()
	else:
		var aguante: int = int(float(maxi(0, _wave - 1) * 40) * _diff)
		InventoryManager.add_coins(aguante)
		NotificationManager.post("Esta vez han pasado, pero no se ha perdido nada." + (" Por aguantar: +%d ⚜" % aguante if aguante > 0 else ""), NotificationManager.Kind.INFO)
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
	NotificationManager.post("🏆 ¡Nuevo! Desbloqueaste el Trofeo de Asedio. Constrúyelo donde quieras.", NotificationManager.Kind.INFO)


## El campo de batalla: el centro del patio, donde está el huerto. Con el patio entero
## los ogros tardaban minutos en cruzarlo y el cultivo quedaba lejísimos de todo.
func _natural_rect() -> Rect2:
	var r: Rect2 = GridManager.get_zone_rect(GameEnums.ZoneType.NATURE)
	var t: Vector2 = r.size.min(Vector2(1250, 700))
	return Rect2(r.get_center() - t * 0.5, t)


func _in_natural() -> bool:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	return cam != null and cam.has_method("get_current_zone") and cam.get_current_zone().name == &"natural"
