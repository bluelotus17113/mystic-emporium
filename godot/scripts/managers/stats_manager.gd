extends Node
## Trackea estadísticas globales y dispara logros cuando se cumplen umbrales.
## Persistido vía SaveManager.

signal stat_changed(stat_id: StringName, new_value: int)
signal achievement_unlocked(achievement_id: StringName, label: String)

var stats: Dictionary = {
	"items_collected_total": 0,
	"items_crafted_total": 0,
	"coins_earned_total": 0,
	"coins_spent_total": 0,
	"orders_completed": 0,
	"orders_expired": 0,
	"buildings_placed": 0,
	"upgrades_done": 0,
	"research_completed": 0,
	"workers_hired": 0,
	"events_survived": 0,
	"playtime_seconds": 0,
	"pescas": 0,
}

var _unlocked: Array[StringName] = []
var _playtime_accum: float = 0.0

## Resumen SEMANAL basado en la hora REAL del PC (no en días de juego). Guardamos
## el instante del último resumen y la foto de stats de ese momento; al cumplirse
## una semana real mostramos los deltas acumulados. Persistido con el resto.
const WEEK_SECONDS: float = 604800.0  ## 7 días reales
var week_anchor_unix: float = 0.0
var week_anchor_snapshot: Dictionary = {}

# ponytail: cada logro lleva su recompensa. coins=instantáneo (1 vez), stars=PrestigeManager.
const ACHIEVEMENTS: Array = [
	{"id": &"first_collect", "label": "Primera Recolección", "stat": "items_collected_total", "threshold": 1, "coins": 25, "stars": 0},
	{"id": &"first_craft", "label": "Primer Crafteo", "stat": "items_crafted_total", "threshold": 1, "coins": 25, "stars": 0},
	{"id": &"first_sale", "label": "Primera Venta", "stat": "orders_completed", "threshold": 1, "coins": 50, "stars": 0},
	{"id": &"first_build", "label": "Primer Edificio", "stat": "buildings_placed", "threshold": 1, "coins": 30, "stars": 0},
	{"id": &"first_upgrade", "label": "Primera Mejora", "stat": "upgrades_done", "threshold": 1, "coins": 50, "stars": 0},
	{"id": &"first_research", "label": "Primera Investigación", "stat": "research_completed", "threshold": 1, "coins": 100, "stars": 0},
	{"id": &"shopkeeper", "label": "Tendero (10 ventas)", "stat": "orders_completed", "threshold": 10, "coins": 200, "stars": 1},
	{"id": &"merchant", "label": "Comerciante (50 ventas)", "stat": "orders_completed", "threshold": 50, "coins": 800, "stars": 2},
	{"id": &"tycoon", "label": "Magnate (200 ventas)", "stat": "orders_completed", "threshold": 200, "coins": 3000, "stars": 5},
	{"id": &"rich_50", "label": "Bolsillos Llenos (500 ⚜ ganados)", "stat": "coins_earned_total", "threshold": 500, "coins": 100, "stars": 0},
	{"id": &"rich_5k", "label": "Riqueza (5,000 ⚜ ganados)", "stat": "coins_earned_total", "threshold": 5000, "coins": 750, "stars": 1},
	{"id": &"rich_50k", "label": "Fortuna (50,000 ⚜ ganados)", "stat": "coins_earned_total", "threshold": 50000, "coins": 5000, "stars": 3},
	{"id": &"green_thumb", "label": "Pulgar Verde (100 recolecciones)", "stat": "items_collected_total", "threshold": 100, "coins": 150, "stars": 0},
	{"id": &"master_collector", "label": "Maestro Recolector (1000 recolecciones)", "stat": "items_collected_total", "threshold": 1000, "coins": 1500, "stars": 2},
	{"id": &"factory", "label": "Fábrica (100 crafteos)", "stat": "items_crafted_total", "threshold": 100, "coins": 500, "stars": 1},
	{"id": &"scholar", "label": "Estudioso (5 investigaciones)", "stat": "research_completed", "threshold": 5, "coins": 400, "stars": 1},
	{"id": &"architect", "label": "Arquitecto (20 edificios)", "stat": "buildings_placed", "threshold": 20, "coins": 600, "stars": 1},
	{"id": &"hr_pro", "label": "Recursos Humanos (5 ayudantes)", "stat": "workers_hired", "threshold": 5, "coins": 400, "stars": 1},
	{"id": &"hour_marathon", "label": "Maratón (1 hora jugada)", "stat": "playtime_seconds", "threshold": 3600, "coins": 500, "stars": 2},
	{"id": &"survivor", "label": "Sobreviviente (10 eventos)", "stat": "events_survived", "threshold": 10, "coins": 1000, "stars": 2},
]


func _ready() -> void:
	call_deferred("_connect_signals")


func _connect_signals() -> void:
	InventoryManager.coins_changed.connect(_on_coins_changed)
	OrderManager.order_completed.connect(_on_order_completed)
	OrderManager.order_expired.connect(_on_order_expired)
	BuildManager.placement_completed.connect(_on_placement_completed)
	ResearchManager.research_completed.connect(_on_research_completed)
	ShopManager.worker_purchased.connect(_on_worker_purchased)
	EventManager.event_ended.connect(_on_event_ended)


## --- Las cuentas de hoy (fecha real). Se leen en el panel de Pedidos ---

var _hoy: Dictionary = {}   ## {fecha, base: {stat: valor}, mejor: {nombre, item, monedas}}


func hoy() -> Dictionary:
	var fecha: String = Time.get_date_string_from_system()
	if _hoy.get("fecha", "") != fecha:
		_hoy = {"fecha": fecha, "base": stats.duplicate(), "mejor": {}}
	return _hoy


func de_hoy(stat_id: String) -> int:
	return maxi(0, int(stats.get(stat_id, 0)) - int(hoy().base.get(stat_id, 0)))


func apuntar_venta(quien: String, que: String, monedas: int) -> void:
	if monedas > int(hoy().mejor.get("monedas", 0)):
		_hoy.mejor = {"nombre": quien, "item": que, "monedas": monedas}


var _last_coins: int = -1

func _on_coins_changed(amount: int) -> void:
	if _last_coins == -1:
		_last_coins = amount
		return
	var diff: int = amount - _last_coins
	if diff > 0:
		bump("coins_earned_total", diff)
	elif diff < 0:
		bump("coins_spent_total", -diff)
	_last_coins = amount


func _on_order_completed(_o: OrderData) -> void:
	bump("orders_completed", 1)


func _on_order_expired(_o: OrderData) -> void:
	bump("orders_expired", 1)


func _on_placement_completed(_b: BuildableData, _pos: Vector2) -> void:
	bump("buildings_placed", 1)


func _on_research_completed(_r: ResearchData) -> void:
	bump("research_completed", 1)


func _on_worker_purchased(_t: int, _i) -> void:
	bump("workers_hired", 1)


func _on_event_ended(_id: StringName) -> void:
	bump("events_survived", 1)


func _process(delta: float) -> void:
	_playtime_accum += delta
	if _playtime_accum >= 1.0:
		var secs: int = int(_playtime_accum)
		_playtime_accum -= secs
		bump("playtime_seconds", secs)


func bump(stat_id: String, amount: int = 1) -> void:
	hoy()   # si ha cambiado el día, las cuentas empiezan antes de sumar esto
	if not stats.has(stat_id):
		stats[stat_id] = 0
	stats[stat_id] += amount
	stat_changed.emit(StringName(stat_id), stats[stat_id])
	_check_achievements()


func get_stat(stat_id: String) -> int:
	return stats.get(stat_id, 0)


var _checking: bool = false

func _check_achievements() -> void:
	# ponytail: guard contra recursión sincrónica. add_coins en la rama de recompensa
	# emite coins_changed → _on_coins_changed → bump → _check_achievements otra vez,
	# explotando en cascada toasts/audio en un solo frame y congelando la UI.
	if _checking:
		return
	_checking = true
	for ach in ACHIEVEMENTS:
		if ach.id in _unlocked:
			continue
		var current: int = stats.get(ach.stat, 0)
		if current >= ach.threshold:
			_unlocked.append(ach.id)
			var coins: int = ach.get("coins", 0)
			var stars: int = ach.get("stars", 0)
			var reward_txt: String = ""
			# Deferir add_coins para que la cascada no ocurra en la misma pila.
			if coins > 0:
				InventoryManager.call_deferred("add_coins", coins)
				reward_txt += " +%d⚜" % coins
			if stars > 0:
				PrestigeManager.stars += stars
				PrestigeManager.lifetime_stars += stars
				reward_txt += " +%d★" % stars
			NotificationManager.post("🏆 Logro: %s%s" % [ach.label, reward_txt], NotificationManager.Kind.REWARD)
			AudioManager.play_beep(1480.0, 0.2, -8.0)
			achievement_unlocked.emit(ach.id, ach.label)
	_checking = false


func is_achievement_unlocked(id: StringName) -> bool:
	return id in _unlocked


func get_unlocked_achievements() -> Array[StringName]:
	return _unlocked.duplicate()


## --- Resumen semanal (hora real) ---

## Fija el ancla la primera vez (partida nueva o save viejo sin ancla).
func ensure_week_anchor() -> void:
	if week_anchor_unix <= 0.0:
		week_anchor_unix = Time.get_unix_time_from_system()
		week_anchor_snapshot = stats.duplicate()


func seconds_until_week() -> float:
	ensure_week_anchor()
	return WEEK_SECONDS - (Time.get_unix_time_from_system() - week_anchor_unix)


func is_week_due() -> bool:
	return seconds_until_week() <= 0.0


## Devuelve los deltas acumulados desde el ancla y reancla a "ahora".
func roll_week() -> Dictionary:
	ensure_week_anchor()
	var deltas: Dictionary = {}
	for k in stats:
		deltas[k] = int(stats[k]) - int(week_anchor_snapshot.get(k, 0))
	week_anchor_unix = Time.get_unix_time_from_system()
	week_anchor_snapshot = stats.duplicate()
	return deltas


func get_save_state() -> Dictionary:
	return {
		"stats": stats.duplicate(),
		"unlocked": _unlocked.duplicate(),
		"week_anchor_unix": week_anchor_unix,
		"week_anchor_snapshot": week_anchor_snapshot.duplicate(),
		"hoy": _hoy.duplicate(true),
	}


func load_save_state(data: Dictionary) -> void:
	stats = data.get("stats", stats).duplicate()
	_unlocked.assign(data.get("unlocked", []))
	week_anchor_unix = float(data.get("week_anchor_unix", 0.0))
	week_anchor_snapshot = data.get("week_anchor_snapshot", {}).duplicate()
	_hoy = data.get("hoy", {}).duplicate(true)


func reset_for_prestige() -> void:
	# ponytail: mantenemos los achievements y playtime históricos. Solo reseteo
	# contadores que el jugador acumula "por run".
	_hoy = {}
	stats["items_collected_total"] = 0
	stats["items_crafted_total"] = 0
	stats["orders_completed"] = 0
	stats["orders_expired"] = 0
	stats["buildings_placed"] = 0
	stats["upgrades_done"] = 0
	stats["research_completed"] = 0
