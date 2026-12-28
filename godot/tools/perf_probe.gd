extends Node
## Sonda de rendimiento CON VENTANA (no headless).
##
## Headless no dibuja, asi que no puede medir draw calls — que es justo lo que
## duele "con muchos elementos en pantalla". Esto carga la partida real en una
## ventana de verdad, la deja asentarse, y muestrea los monitores de render.
##
## Uso:  godot --path . tools/perf.tscn

const SETTLE: int = 120        # frames descartados: el bootstrap y el spawn inicial
const SAMPLE: int = 90         # frames por muestra
const MUESTRAS: int = 6

var _game: Node = null
var _f: int = 0
var _n: int = 0
var _acc_draw: float = 0.0
var _acc_obj: float = 0.0
var _acc_ms: float = 0.0
var _peak_ms: float = 0.0


func _ready() -> void:
	_game = load("res://scenes/world/main_game.tscn").instantiate()
	add_child(_game)
	print("[probe] escena cargada; asentando %d frames" % SETTLE)


func _process(delta: float) -> void:
	_f += 1
	if _f <= SETTLE:
		return

	_acc_draw += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	_acc_obj += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
	var ms: float = delta * 1000.0
	_acc_ms += ms
	_peak_ms = maxf(_peak_ms, ms)

	if (_f - SETTLE) % SAMPLE != 0:
		return

	var t := get_tree()
	print("[probe] draw=%6.0f  objetos=%6.0f  frame=%5.2f ms (pico %5.2f)  fps=%3.0f | nodos=%d workers=%d clientes=%d ogros=%d" % [
		_acc_draw / SAMPLE, _acc_obj / SAMPLE, _acc_ms / SAMPLE, _peak_ms,
		Performance.get_monitor(Performance.TIME_FPS),
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		t.get_nodes_in_group("workers").size(),
		t.get_nodes_in_group("customers").size(),
		t.get_nodes_in_group("siege_enemies").size()])
	_acc_draw = 0.0
	_acc_obj = 0.0
	_acc_ms = 0.0
	_peak_ms = 0.0
	_n += 1
	if _n >= MUESTRAS:
		print("[probe] fin")
		get_tree().quit()
