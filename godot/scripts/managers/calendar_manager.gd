extends Node
## Calendario in-game con ciclo día/noche.
## 1 día = DAY_SECONDS reales. Compatible con eventos calendario (festival lunar, etc.).

signal day_changed(day: int, season_id: int)
signal phase_changed(phase: int)  ## NIGHT / DAWN / DAY / DUSK
signal season_changed(season_id: int)

var a_oscuras: bool = false   ## una batalla de noche, sea la hora que sea: enciende los faroles

enum Phase { DAWN, DAY, DUSK, NIGHT }
enum Season { SPRING, SUMMER, AUTUMN, WINTER }

const DAY_SECONDS: float = 240.0  ## 4 minutos reales = 1 día in-game
const DAYS_PER_SEASON: int = 8
const PHASE_RATIOS: Dictionary = {
	Phase.DAWN: 0.10,   # 0.00 - 0.10
	Phase.DAY: 0.55,    # 0.10 - 0.65
	Phase.DUSK: 0.10,   # 0.65 - 0.75
	Phase.NIGHT: 0.25,  # 0.75 - 1.00
}

var current_day: int = 1
var time_of_day: float = 0.25  ## 0.0-1.0 (mantengo para compat con save state)
var current_phase: int = Phase.DAY
var current_season: int = Season.SPRING

# ponytail: time_of_day se calcula del reloj real del PC, no del delta del juego.
# current_day avanza cuando cambia la fecha del sistema (sin offline-progression).
# Si en algún momento quieres modo "tiempo acelerado", swappea _process por el viejo
# acumulador `time_of_day += delta / DAY_SECONDS`.
var _last_system_date: int = -1  ## día del mes (1-31) visto en el último frame
var _sync_accum: float = 999.0  ## fuerza primer fetch en el frame 1
## Hora fijada a mano para revisar el ciclo sin esperar al reloj real:
## `godot -- --hora=7.5` congela las 07:30. -1 = usar el reloj del PC.
var _hora_forzada: float = -1.0


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--hora="):
			var h: float = arg.split("=")[1].to_float()
			_hora_forzada = clampf(h / 24.0, 0.0, 0.9999)
			time_of_day = _hora_forzada
			print("[Calendar] hora forzada a %s" % get_clock_string())


## Para una escena: congela la hora (0..1) y con -1 vuelve la del reloj.
func fijar_hora(h: float) -> void:
	_hora_forzada = h
	if h >= 0.0:
		time_of_day = h
	_sync_accum = 999.0


func _process(_delta: float) -> void:
	# ponytail: Time.get_*_dict_from_system aloca un Dictionary nuevo cada llamada.
	# 60Hz → 120 alocaciones/seg innecesarias. La resolución de un reloj de juego
	# no necesita más que 1Hz, así throttleamos a cada segundo.
	_sync_accum += _delta
	if _sync_accum >= 1.0:
		_sync_accum = 0.0
		if _hora_forzada >= 0.0:
			time_of_day = _hora_forzada   # `-- --hora=18.5`, solo para revisar
			_check_phase()
			return
		var t: Dictionary = Time.get_time_dict_from_system()
		time_of_day = float(t.hour * 60 + t.minute) / 1440.0
		var d: Dictionary = Time.get_date_dict_from_system()
		if _last_system_date == -1:
			_last_system_date = d.day
		elif d.day != _last_system_date:
			_last_system_date = d.day
			_advance_day()
		_check_phase()


## Días que pasaron con el juego cerrado. Sin esto, quien no juega a medianoche se
## quedaba para siempre en el día 1 de primavera y con la misma misión.
func ponerse_al_dia(dias: int) -> void:
	if dias > 0:
		_advance_day(dias)


func _advance_day(dias: int = 1) -> void:
	current_day += dias
	var new_season: int = ((current_day - 1) / DAYS_PER_SEASON) % 4
	if new_season != current_season:
		current_season = new_season
		NotificationManager.post("Estación: %s" % _season_name(current_season), NotificationManager.Kind.INFO)
		season_changed.emit(current_season)
	NotificationManager.post("Día %d (%s)" % [current_day, _season_name(current_season)], NotificationManager.Kind.INFO)
	day_changed.emit(current_day, current_season)


func _check_phase() -> void:
	var new_phase: int
	if time_of_day < PHASE_RATIOS[Phase.DAWN]:
		new_phase = Phase.DAWN
	elif time_of_day < PHASE_RATIOS[Phase.DAWN] + PHASE_RATIOS[Phase.DAY]:
		new_phase = Phase.DAY
	elif time_of_day < PHASE_RATIOS[Phase.DAWN] + PHASE_RATIOS[Phase.DAY] + PHASE_RATIOS[Phase.DUSK]:
		new_phase = Phase.DUSK
	else:
		new_phase = Phase.NIGHT
	if new_phase != current_phase:
		current_phase = new_phase
		phase_changed.emit(current_phase)


func get_phase_name() -> String:
	match current_phase:
		Phase.DAWN: return "Amanecer"
		Phase.DAY: return "Día"
		Phase.DUSK: return "Atardecer"
		Phase.NIGHT: return "Noche"
		_: return "—"


func _season_name(s: int) -> String:
	match s:
		Season.SPRING: return "Primavera"
		Season.SUMMER: return "Verano"
		Season.AUTUMN: return "Otoño"
		Season.WINTER: return "Invierno"
		_: return "—"


func get_clock_string() -> String:
	# Mapea 0..1 a 00:00..23:59
	var total_minutes: int = int(time_of_day * 1440.0)
	var hours: int = total_minutes / 60
	var minutes: int = total_minutes % 60
	return "%02d:%02d" % [hours, minutes]


func is_night() -> bool:
	return current_phase == Phase.NIGHT


## Oscuridad 0..1 según la hora real: 0 = mediodía, 1 = noche cerrada.
## Fuente única para faroles, grillos, luciérnagas y ventanas.
func get_darkness() -> float:
	if a_oscuras:
		return 1.0
	var t: float = time_of_day
	if t < 0.24:
		return 1.0
	elif t < 0.32:
		return 1.0 - (t - 0.24) / 0.08
	elif t < 0.66:
		return 0.0
	elif t < 0.78:
		return (t - 0.66) / 0.12
	return 1.0


## Sol para las sombras proyectadas: hacia dónde caen, cuánto se estiran y con
## qué fuerza. Fuente única, igual que get_darkness(), para que nada calcule la
## hora por su cuenta.
##
##   dir    unitario en pantalla. La sombra cae SIEMPRE algo hacia abajo (+Y)
##          para que se lea como sombra de suelo; lo que barre es la X: el sol
##          sale por el este (derecha de pantalla) y la sombra apunta al oeste,
##          y al atardecer al revés.
##   largo  multiplicador: rasante al amanecer/atardecer, corta a mediodía.
##   fuerza 0..1 de opacidad. A mediodía marca; de noche se apaga y solo queda
##          la sombra de contacto que dibuja SunShadows.
const SOL_SALIDA: float = 0.25   # 06:00
const SOL_PUESTA: float = 0.79   # ~19:00


func get_sun() -> Dictionary:
	var u: float = clampf(
		(time_of_day - SOL_SALIDA) / (SOL_PUESTA - SOL_SALIDA), 0.0, 1.0)
	var elevacion: float = sin(u * PI)          # 0 en el horizonte, 1 a mediodía
	var dir := Vector2(lerpf(-1.0, 1.0, u), 0.5).normalized()
	return {
		"dir": dir,
		# Cuánto se ALARGA la sombra respecto a su ancho. A mediodía casi nada
		# (0.15): con el sol encima la sombra es un óvalo bajo el objeto, no una
		# punta. Con 0.8 se veía como una cuña incluso al mediodía.
		"largo": lerpf(2.4, 0.15, elevacion),
		# NO usar get_darkness() aqui: esa curva es la de los faroles, y a las
		# 18:00 ya marca 75% de oscuridad aunque el patio se siga viendo de dia,
		# asi que borraba la sombra del atardecer justo cuando deberia ser larga.
		# El sol ya se apaga solo: fuera de [salida, puesta] `u` satura y la
		# puerta de abajo cae a cero.
		"fuerza": (0.40 + 0.60 * elevacion) * _sol_arriba(u),
		"elevacion": elevacion,
	}


## 1 con el sol sobre el horizonte, 0 fuera, con un fundido corto en los bordes
## para que la sombra no aparezca ni se corte de golpe.
func _sol_arriba(u: float) -> float:
	return smoothstep(0.0, 0.06, u) * smoothstep(0.0, 0.06, 1.0 - u)


func get_ambient_modulate() -> Color:
	# Tinte global aplicable a la cámara/escenario según hora.
	match current_phase:
		Phase.DAWN: return Color(1.0, 0.85, 0.78, 1)
		Phase.DAY: return Color(1.0, 1.0, 1.0, 1)
		Phase.DUSK: return Color(1.0, 0.78, 0.65, 1)
		Phase.NIGHT: return Color(0.55, 0.6, 0.85, 1)
		_: return Color.WHITE


func get_save_state() -> Dictionary:
	return {
		"current_day": current_day,
		"time_of_day": time_of_day,
		"current_season": current_season,
	}


func load_save_state(data: Dictionary) -> void:
	current_day = data.get("current_day", 1)
	time_of_day = data.get("time_of_day", 0.25)
	current_season = data.get("current_season", Season.SPRING)


func reset_for_prestige() -> void:
	current_day = 1
	current_season = Season.SPRING
	# time_of_day se recalcula del PC en el próximo _process; no toco.
