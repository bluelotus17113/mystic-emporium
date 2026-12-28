extends Node
## Perfilador por ablacion: mide cuanto CPU cuesta CADA script del juego.
##
## Carga la partida real, la satura de entidades y despues, script a script,
## apaga su _process/_physics_process durante unos frames y mide cuanto baja el
## tiempo de CPU. La diferencia contra la linea base ES el coste de ese script.
## Es la unica forma fiable de saber donde se va el tiempo sin suponerlo.
##
## Uso:  godot --headless res://tools/ablate.tscn

const WARMUP: int = 90
const SAMPLE: int = 120
const CLONES: int = 90
const SETTLE: int = 60           # frames DESCARTADOS tras cada cambio estructural:
                                 # sin esto, el pico de crear/togglear nodos
                                 # contamina la medida y la invalida
const MIN_INSTANCES: int = 3     # scripts con menos instancias no interesan

var _game: Node = null
var _state: String = "warmup"
var _frames: int = 0
var _settle: int = 0
var _acc: float = 0.0
var _off_ms: float = 0.0
var _by_script: Dictionary = {}   # ruta -> Array[Node]
var _queue: Array = []
var _cur: String = ""
var _results: Array = []


func _ready() -> void:
	_game = load("res://scenes/world/main_game.tscn").instantiate()
	add_child(_game)


func _walk(n: Node) -> void:
	var s: Script = n.get_script()
	if s != null:
		var p: String = s.resource_path
		if not _by_script.has(p):
			_by_script[p] = []
		_by_script[p].append(n)
	for c in n.get_children():
		_walk(c)


func _clone() -> void:
	for grp in ["workers", "customers"]:
		var src: Array = get_tree().get_nodes_in_group(grp)
		if src.is_empty():
			continue
		for i in CLONES / 2:
			var proto: Node = src[i % src.size()]
			if not is_instance_valid(proto):
				continue
			var dup: Node = proto.duplicate()
			if dup is Node2D:
				(dup as Node2D).position = (proto as Node2D).position + Vector2(
					randf_range(-400.0, 400.0), randf_range(-200.0, 200.0))
			proto.get_parent().add_child(dup)


func _set_active(nodes: Array, on: bool) -> void:
	for n in nodes:
		if is_instance_valid(n):
			n.set_process(on)
			n.set_physics_process(on)


func _cpu_ms() -> float:
	return (Performance.get_monitor(Performance.TIME_PROCESS)
			+ Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)) * 1000.0


func _process(_delta: float) -> void:
	if _settle > 0:
		_settle -= 1
		return
	_frames += 1

	if _state == "warmup":
		if _frames >= WARMUP:
			_clone()
			_by_script.clear()
			_walk(get_tree().root)
			for k in _by_script.keys():
				if _by_script[k].size() >= MIN_INSTANCES:
					_queue.append(k)
			print("[ablate] scripts con >=%d instancias: %d | nodos: %d"
				% [MIN_INSTANCES, _queue.size(), int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))])
			_state = "ablating"
			_next()
		return

	_acc += _cpu_ms()
	if _frames < SAMPLE:
		return

	var avg: float = _acc / SAMPLE
	_frames = 0
	_acc = 0.0

	# A/B intercalado: se mide APAGADO e inmediatamente ENCENDIDO. La poblacion
	# del juego cambia sola (los clientes se van al agotar la paciencia), asi que
	# una linea base unica al principio no vale: hay que rehacerla en cada par.
	if _state == "ablating":
		_off_ms = avg
		_set_active(_by_script[_cur], true)
		_settle = SETTLE
		_state = "restored"
		return

	var saved: float = avg - _off_ms
	_results.append([saved, _cur, _by_script[_cur].size(), avg])
	_state = "ablating"
	_next()


func _next() -> void:
	if _queue.is_empty():
		_report()
		return
	_cur = _queue.pop_front()
	_set_active(_by_script[_cur], false)
	_settle = SETTLE


func _report() -> void:
	_results.sort_custom(func(a, b): return a[0] > b[0])
	print("\n===== COSTE DE CPU POR SCRIPT (A/B intercalado) =====")
	print("  %-46s %5s %11s %11s" % ["script", "inst", "ms/frame", "CPU con el"])
	for r in _results:
		print("  %-46s %5d %11.2f %11.2f"
			% [String(r[1]).replace("res://scripts/", ""), r[2], r[0], r[3]])
	print("=============================================================\n")
	get_tree().quit()
