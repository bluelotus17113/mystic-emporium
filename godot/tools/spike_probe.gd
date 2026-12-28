extends Node
## Caza los picos de frame: cuando uno pasa del umbral, dice QUE cambio en ese frame.
##
## El promedio del juego cabe en presupuesto (7-10 ms); lo que se siente como
## lentitud son picos sueltos de 130-150 ms. Un promedio no los explica: hay que
## mirar el frame concreto y ver que nodos aparecieron o desaparecieron justo ahi.

const SETTLE: int = 90
const UMBRAL_MS: float = 25.0
const MAX_FRAMES: int = 900

var _game: Node = null
var _f: int = 0
var _prev_nodes: int = 0
var _prev_res: int = 0
var _spikes: int = 0


func _ready() -> void:
	_game = load("res://scenes/world/main_game.tscn").instantiate()
	add_child(_game)


func _process(delta: float) -> void:
	_f += 1
	var nodes: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var res: int = int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT))
	var ms: float = delta * 1000.0

	if _f > SETTLE and ms > UMBRAL_MS:
		_spikes += 1
		# Clave: si process+physics son bajos durante el pico, el tiempo NO se va
		# en codigo GDScript sino fuera (render, I/O de guardado, audio, driver).
		var proc_ms: float = Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		var phys_ms: float = Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		print("[pico] f=%4d  %7.1f ms | script: process %6.2f + physics %6.2f = %6.2f | FUERA DEL SCRIPT: %6.2f | nodos %+d recursos %+d draw=%d" % [
			_f, ms, proc_ms, phys_ms, proc_ms + phys_ms, ms - proc_ms - phys_ms,
			nodes - _prev_nodes, res - _prev_res,
			int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))])

	_prev_nodes = nodes
	_prev_res = res
	if _f >= MAX_FRAMES:
		print("[pico] total de picos >%.0f ms en %d frames: %d" % [UMBRAL_MS, MAX_FRAMES - SETTLE, _spikes])
		get_tree().quit()
