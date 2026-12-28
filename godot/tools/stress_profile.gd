extends Node
## Perfilado de carga del juego real.
##
## Carga main_game.tscn, deja que arranque, y va clonando entidades (workers,
## clientes, ogros) midiendo el coste de CPU por frame en cada escalon.
## Reporta el desglose de Performance para saber DONDE se va el tiempo en vez
## de suponerlo.
##
## Uso:  godot --headless res://tools/stress.tscn
##
## Nota: en headless no hay GPU, asi que esto mide CPU (process + physics), no
## el coste de dibujado. Los draw calls se reportan igualmente si el servidor
## los expone.

const WARMUP: int = 90          # frames para que termine el bootstrap
const SAMPLE: int = 150
const SETTLE: int = 90   # frames descartados tras clonar: el pico de crear
                         # nodos contaminaba la medida e invalidaba el resultado         # frames de medicion por escalon
const STEPS: Array = [0, 12, 30, 60, 120]   # entidades EXTRA acumuladas

var _game: Node = null
var _step: int = 0
var _frames: int = 0
var _settle: int = 0
var _acc_proc: float = 0.0
var _acc_phys: float = 0.0
var _acc_frame: float = 0.0
var _state: String = "warmup"
var _rows: Array = []


func _ready() -> void:
	_game = load("res://scenes/world/main_game.tscn").instantiate()
	add_child(_game)
	print("[stress] escena cargada")


func _clone_entities(n: int) -> void:
	"""Clona entidades reales del juego para simular pantalla llena."""
	var pools: Array = [
		["workers", get_tree().get_nodes_in_group("workers")],
		["customers", get_tree().get_nodes_in_group("customers")],
		["siege_enemies", get_tree().get_nodes_in_group("siege_enemies")],
	]
	var made: int = 0
	for p in pools:
		var src: Array = p[1]
		if src.is_empty():
			continue
		var per: int = int(ceil(float(n) / 2.0))
		for i in per:
			if made >= n:
				break
			var proto: Node = src[i % src.size()]
			if not is_instance_valid(proto):
				continue
			var dup: Node = proto.duplicate()
			if dup is Node2D:
				(dup as Node2D).position = (proto as Node2D).position + Vector2(
					randf_range(-380.0, 380.0), randf_range(-180.0, 180.0))
			proto.get_parent().add_child(dup)
			made += 1
	print("[stress] +%d entidades clonadas (pedidas %d)" % [made, n])


func _counts() -> String:
	var t := get_tree()
	return "workers=%d clientes=%d ogros=%d nodos=%d" % [
		t.get_nodes_in_group("workers").size(),
		t.get_nodes_in_group("customers").size(),
		t.get_nodes_in_group("siege_enemies").size(),
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))]


func _process(delta: float) -> void:
	if _settle > 0:
		_settle -= 1
		return
	_frames += 1
	if _state == "warmup":
		if _frames >= WARMUP:
			_frames = 0
			_state = "measure"
			_begin_step()
		return

	_acc_proc += Performance.get_monitor(Performance.TIME_PROCESS)
	_acc_phys += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
	_acc_frame += delta

	if _frames >= SAMPLE:
		var ms_proc: float = (_acc_proc / SAMPLE) * 1000.0
		var ms_phys: float = (_acc_phys / SAMPLE) * 1000.0
		var ms_cpu: float = ms_proc + ms_phys
		_rows.append("  %-46s | process %6.2f ms | physics %6.2f ms | CPU total %6.2f ms | margen 60fps %5.1f%%"
			% [_counts(), ms_proc, ms_phys, ms_cpu, ms_cpu / 16.67 * 100.0])
		_step += 1
		if _step >= STEPS.size():
			print("\n===== PERFIL DE CARGA (CPU, headless) =====")
			for r in _rows:
				print(r)
			print("===========================================\n")
			get_tree().quit()
			return
		_begin_step()


func _begin_step() -> void:
	_frames = 0
	_acc_proc = 0.0
	_acc_phys = 0.0
	_acc_frame = 0.0
	var extra: int = STEPS[_step]
	if extra > 0:
		var prev: int = STEPS[_step - 1] if _step > 0 else 0
		_clone_entities(extra - prev)
	_settle = SETTLE
