extends Node
## Cazador de tirones (solo con `-- --spikes`). El frame medio del juego esta
## bien; lo que se siente es el hitch. Mide con reloj de pared (no con `delta`,
## que el motor recorta) y parte el frame en dos mitades:
##
##   guion  = desde que acabo de dibujarse el frame anterior hasta mi _process
##            -> entrada, fisica y scripts
##   pintar = desde mi _process hasta que el render termina el frame
##            -> RenderingServer, driver, present
##
## Asi un tiron se atribuye a CPU de juego o a GPU/driver sin adivinar.

const UMBRAL: float = 12.0     ## ms: por encima de esto se considera tiron
const DURACION: float = 3600.0 ## una sesion entera: se caza jugando, no en 60 s
const AVISO: float = 90.0      ## por encima de esto se imprime EN EL MOMENTO
## Un congelon puede NO tener ningun frame gigante: basta una racha de frames
## mediocres seguidos. La primera sesion de caza no vio ni un frame >90 ms y aun
## asi el juego "se congelo", asi que ademas se resume CADA SEGUNDO.
const SEGUNDO_MALO: float = 25.0   ## se reporta el segundo si su peor frame pasa de esto
const LATIDO: float = 15.0         ## y cada tanto se imprime aunque todo vaya bien

var _t: float = 0.0
var _prev: Dictionary = {}
var _picos: Array = []
var _frames: Array[float] = []
var _guion: Array[float] = []
var _pintar: Array[float] = []
var _us_proc: int = 0
var _us_draw: int = 0
var _armado: bool = false
# Altas/bajas de nodos DEL FRAME. El delta neto miente: destruir 200 y crear 200
# sale como cero. Aqui se cuentan los dos movimientos por separado y se apunta
# quien los hace.
var _seg_t: float = 0.0
var _seg_peor: float = 0.0
var _seg_n: int = 0
var _seg_suma: float = 0.0
var _seg_altas: int = 0
var _latido: float = 0.0
var _altas: int = 0
var _bajas: int = 0
var _quien: Dictionary = {}
var _culpables: Dictionary = {}


func _ready() -> void:
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		RenderingServer.frame_post_draw.connect(_post_draw)
	Engine.max_fps = 0
	await get_tree().create_timer(4.0).timeout
	get_tree().node_added.connect(_alta)
	get_tree().node_removed.connect(_baja)
	_prev = _foto()
	_us_proc = Time.get_ticks_usec()
	_us_draw = _us_proc
	_armado = true
	print("[caza] ARMADO. Aviso de tirones >%.0f ms y resumen por segundo si el "
			% AVISO + "peor frame pasa de %.0f ms." % SEGUNDO_MALO)


func _post_draw() -> void:
	_us_draw = Time.get_ticks_usec()


## Se atribuye al PADRE, no al nodo creado: quien monta 200 Labels es el panel,
## y el Label solo dice "Label".
func _alta(n: Node) -> void:
	_altas += 1
	if _altas > 400:
		return
	var p: Node = n.get_parent()
	var quien: String = "(sin padre)"
	if p != null:
		var sc: Script = p.get_script() as Script
		quien = sc.resource_path.get_file() if sc != null else p.get_class()
	_quien[quien] = int(_quien.get(quien, 0)) + 1


func _baja(_n: Node) -> void:
	_bajas += 1


func _foto() -> Dictionary:
	return {
		"nodos": Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
		"objetos": Performance.get_monitor(Performance.OBJECT_COUNT),
		"huerfanos": Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT),
		"mem": Performance.get_monitor(Performance.MEMORY_STATIC),
		"vram": Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED),
	}


func _process(delta: float) -> void:
	if not _armado:
		return
	var ahora_us: int = Time.get_ticks_usec()
	var frame_ms: float = (ahora_us - _us_proc) / 1000.0
	# El render del frame anterior acabo en _us_draw; lo de antes de mi _process
	# es entrada + fisica + scripts que van delante.
	var guion_ms: float = (ahora_us - _us_draw) / 1000.0
	var pintar_ms: float = maxf(0.0, frame_ms - guion_ms)
	_us_proc = ahora_us
	_frames.append(frame_ms)
	_guion.append(guion_ms)
	_pintar.append(pintar_ms)

	var ahora: Dictionary = _foto()
	# Los tirones gordos se cuentan al instante: si la sesion se cierra sin
	# llegar al informe, el log ya tiene lo importante.
	if frame_ms >= AVISO and not _prev.is_empty():
		var top: Array = []
		for k in _quien:
			top.append("%s x%d" % [k, _quien[k]])
		top.sort()
		print("[TIRON] %7.1f ms  t=%6.1fs  altas=%d bajas=%d  |  %s" % [
			frame_ms, _t, _altas, _bajas,
			", ".join(top.slice(0, 5)) if not top.is_empty() else "nadie creo nodos"])
	if frame_ms >= UMBRAL and not _prev.is_empty():
		_picos.append({
			"ms": frame_ms, "guion": guion_ms, "pintar": pintar_ms, "t": _t,
			"delta_ms": delta * 1000.0,
			"altas": _altas, "bajas": _bajas,
			"nodos": ahora["nodos"] - _prev["nodos"],
			"objetos": ahora["objetos"] - _prev["objetos"],
			"mem_kb": (ahora["mem"] - _prev["mem"]) / 1024.0,
			"vram_kb": (ahora["vram"] - _prev["vram"]) / 1024.0,
		})
		for k in _quien:
			_culpables[k] = int(_culpables.get(k, 0)) + int(_quien[k])
	_altas = 0
	_bajas = 0
	_quien.clear()
	# --- resumen por segundo: caza rachas, no solo picos ---
	_seg_peor = maxf(_seg_peor, frame_ms)
	_seg_suma += frame_ms
	_seg_n += 1
	_seg_altas += _altas
	_seg_t += delta
	_latido += delta
	if _seg_t >= 1.0:
		if _seg_peor >= SEGUNDO_MALO or _latido >= LATIDO:
			print("[seg] t=%6.1fs  fps=%3d  peor=%6.1f ms  media=%5.1f ms  altas=%d  ogros=%s" % [
				_t, _seg_n, _seg_peor, _seg_suma / maxi(1, _seg_n), _seg_altas,
				SiegeManager.enemies_left() if SiegeManager.is_active() else "-"])
			_latido = 0.0
		_seg_t = 0.0
		_seg_peor = 0.0
		_seg_n = 0
		_seg_suma = 0.0
		_seg_altas = 0
	_prev = ahora
	_t += delta
	if _t >= DURACION:
		set_process(false)
		_informe()


func _pct(a: Array[float], q: float) -> float:
	if a.is_empty():
		return 0.0
	var c := a.duplicate()
	c.sort()
	return c[clampi(int(c.size() * q), 0, c.size() - 1)]


func _informe() -> void:
	var n: int = _frames.size()
	var suma: float = 0.0
	for v in _frames:
		suma += v
	print("\n[picos] ============ %d frames en %.0f s (reloj de pared) ============" % [n, _t])
	print("  frame  media %.2f | p50 %.2f | p95 %.2f | p99 %.2f | max %.2f ms" % [
		suma / n, _pct(_frames, 0.5), _pct(_frames, 0.95), _pct(_frames, 0.99),
		_pct(_frames, 1.0)])
	print("  guion  p50 %.2f | p99 %.2f | max %.2f ms   (entrada+fisica+scripts)" % [
		_pct(_guion, 0.5), _pct(_guion, 0.99), _pct(_guion, 1.0)])
	print("  pintar p50 %.2f | p99 %.2f | max %.2f ms   (render+driver+present)" % [
		_pct(_pintar, 0.5), _pct(_pintar, 0.99), _pct(_pintar, 1.0)])
	var en_picos: float = 0.0
	for p in _picos:
		en_picos += p["ms"]
	print("  frames > %.0f ms: %d  (%.2f%% de los frames, %.1f%% del tiempo)" % [
		UMBRAL, _picos.size(), 100.0 * _picos.size() / n, en_picos * 100.0 / suma])

	var culpa: Dictionary = {}
	var causa: Dictionary = {}
	for p in _picos:
		var quien: String = "PINTAR (render/driver)" if p["pintar"] > p["guion"] else "GUION (cpu de juego)"
		culpa[quien] = int(culpa.get(quien, 0)) + 1
		causa[_clasificar(p)] = int(causa.get(_clasificar(p), 0)) + 1
	print("\n  --- mitad del frame que se lleva el tiron ---")
	for par in _ordenar(culpa):
		print("  %4d x  %s" % [par[1], par[0]])
	print("\n  --- que cambio en ese frame ---")
	for par in _ordenar(causa):
		print("  %4d x  %s" % [par[1], par[0]])

	_picos.sort_custom(func(a, b): return a["ms"] > b["ms"])
	print("\n  --- los 12 peores ---")
	print("  %8s %8s %8s %7s %7s %7s %8s" % [
		"ms", "guion", "pintar", "altas", "bajas", "nodos", "objetos"])
	for p in _picos.slice(0, 12):
		print("  %8.1f %8.1f %8.1f %7d %7d %7d %8d" % [
			p["ms"], p["guion"], p["pintar"], p["altas"], p["bajas"],
			p["nodos"], p["objetos"]])
	print("\n  --- quien anade nodos durante los tirones (padre) ---")
	for par in _ordenar(_culpables).slice(0, 12):
		print("  %6d  %s" % [par[1], par[0]])
	print("[picos] ================================================\n")


func _ordenar(d: Dictionary) -> Array:
	var pares: Array = []
	for k in d:
		pares.append([k, int(d[k])])
	pares.sort_custom(func(a, b): return a[1] > b[1])
	return pares


func _clasificar(p: Dictionary) -> String:
	if p["vram_kb"] > 64.0:
		return "subida a GPU (textura/shader nuevo)"
	if p["nodos"] > 20:
		return "instanciacion de nodos (>20 en un frame)"
	if p["nodos"] > 0:
		return "instanciacion pequena (1-20 nodos)"
	if p["mem_kb"] > 512.0:
		return "reserva de memoria grande (sin nodos)"
	return "sin cambios medibles (shader/driver/IO)"
