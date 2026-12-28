extends Node
## Sonda de rendimiento (solo con `-- --perfprobe`). Mide por ABLACION: apaga un
## subsistema, mide, lo restaura, y pasa al siguiente. Asi el coste se atribuye
## midiendo, no teorizando. No altera la partida: todo se restaura al terminar.

const CALENTAR: float = 4.0    ## margen para que cargue el save y se estabilice
const VENTANA: float = 4.0     ## segundos de medicion por prueba

var _deltas: Array[float] = []
var _midiendo: bool = false


func _ready() -> void:
	# Sin vsync ni tope de fps: si no, todo mide 60 y las mejoras no se ven.
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var tope_previo: int = Engine.max_fps
	Engine.max_fps = 0
	await get_tree().create_timer(CALENTAR).timeout
	_censo()
	var base: Dictionary = await _medir("BASE (sin tocar nada)")

	var pruebas: Array = [
		["sin Labels", _abl_labels],
		["sin Area2D monitoring", _abl_areas],
		["sin _process (todo)", _abl_procesos],
		["sin AnimatedSprite2D", _abl_animados],
		["sin particulas", _abl_particulas],
		["sin y_sort", _abl_ysort],
	]
	var filas: Array = []
	for p in pruebas:
		var deshacer: Callable = (p[1] as Callable).call()
		var r: Dictionary = await _medir(p[0])
		deshacer.call()
		var gana: float = r["fps"] - base["fps"]
		filas.append([p[0], r["fps"], gana, r["p95"]])
		await get_tree().create_timer(0.7).timeout  # que se reasiente

	print("\n[perf] ================ ATRIBUCION ================")
	print("  %-26s %8s %10s %9s" % ["prueba", "fps", "ganancia", "p95 ms"])
	print("  %-26s %8.1f %10s %9.2f" % ["BASE", base["fps"], "-", base["p95"]])
	filas.sort_custom(func(a, b): return a[2] > b[2])
	for f in filas:
		print("  %-26s %8.1f %+10.1f %9.2f" % [f[0], f[1], f[2], f[3]])
	print("  presupuesto 60 fps = 16.67 ms/frame")
	print("[perf] ============================================\n")
	Engine.max_fps = tope_previo
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED)


func _process(delta: float) -> void:
	if _midiendo:
		_deltas.append(delta * 1000.0)


func _medir(etiqueta: String) -> Dictionary:
	_deltas.clear()
	_midiendo = true
	await get_tree().create_timer(VENTANA).timeout
	_midiendo = false
	var d := _deltas.duplicate()
	d.sort()
	if d.is_empty():
		return {"fps": 0.0, "p50": 0.0, "p95": 0.0, "lentos": 0}
	var suma: float = 0.0
	for v in d:
		suma += v
	var media: float = suma / d.size()
	var p95: float = d[mini(d.size() - 1, int(d.size() * 0.95))]
	var lentos: int = 0
	for v in d:
		if v > 16.67:
			lentos += 1
	var res := {"fps": 1000.0 / maxf(media, 0.001), "p50": d[d.size() / 2],
			"p95": p95, "lentos": lentos}
	print("[perf] %-26s fps=%6.1f  p50=%5.2fms  p95=%6.2fms  frames>16.7ms: %d/%d" % [
		etiqueta, res["fps"], res["p50"], res["p95"], lentos, d.size()])
	return res


# --- ablaciones: cada una devuelve un Callable que deshace el cambio ---

func _todos() -> Array:
	var out: Array = []
	var pila: Array = [get_tree().root]
	while not pila.is_empty():
		var n: Node = pila.pop_back()
		out.append(n)
		pila.append_array(n.get_children())
	return out


func _abl_labels() -> Callable:
	var tocados: Array = []
	for n in _todos():
		if (n is Label or n is RichTextLabel) and (n as CanvasItem).visible:
			(n as CanvasItem).visible = false
			tocados.append(n)
	return func():
		for n in tocados:
			if is_instance_valid(n):
				n.visible = true


func _abl_areas() -> Callable:
	var tocados: Array = []
	for n in _todos():
		var a := n as Area2D
		if a != null and a.monitoring:
			a.monitoring = false
			tocados.append(a)
	return func():
		for n in tocados:
			if is_instance_valid(n):
				n.monitoring = true


func _abl_procesos() -> Callable:
	var tocados: Array = []
	for n in _todos():
		if n == self:
			continue
		if n.is_processing():
			n.set_process(false)
			tocados.append([n, true, false])
		if n.is_physics_processing():
			n.set_physics_process(false)
			tocados.append([n, false, true])
	return func():
		for t in tocados:
			if not is_instance_valid(t[0]):
				continue
			if t[1]:
				t[0].set_process(true)
			if t[2]:
				t[0].set_physics_process(true)


func _abl_animados() -> Callable:
	var tocados: Array = []
	for n in _todos():
		var a := n as AnimatedSprite2D
		if a != null and a.is_playing():
			a.pause()
			tocados.append(a)
	return func():
		for n in tocados:
			if is_instance_valid(n):
				n.play()


func _abl_particulas() -> Callable:
	var tocados: Array = []
	for n in _todos():
		if (n is GPUParticles2D or n is CPUParticles2D) and n.emitting:
			n.emitting = false
			tocados.append(n)
	return func():
		for n in tocados:
			if is_instance_valid(n):
				n.emitting = true


func _abl_ysort() -> Callable:
	var tocados: Array = []
	for n in _todos():
		var c := n as CanvasItem
		if c != null and c.y_sort_enabled:
			c.y_sort_enabled = false
			tocados.append(c)
	return func():
		for n in tocados:
			if is_instance_valid(n):
				n.y_sort_enabled = true


## Censo: cuantos nodos hay de cada clase y cuantos corren logica cada frame.
func _censo() -> void:
	var por_clase: Dictionary = {}
	var procesando: Dictionary = {}
	var total: int = 0
	for nodo in _todos():
		total += 1
		var clase: String = nodo.get_class()
		por_clase[clase] = int(por_clase.get(clase, 0)) + 1
		if nodo.is_processing() or nodo.is_physics_processing():
			var quien: String = clase
			var sc: Script = nodo.get_script() as Script
			if sc != null:
				quien = sc.resource_path.get_file()
			procesando[quien] = int(procesando.get(quien, 0)) + 1
	print("\n[censo] %d nodos | draw calls=%d | objetos render=%d" % [
		total,
		int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)),
	])
	print("[censo] por clase (top 12):")
	for par in _ordenar(por_clase).slice(0, 12):
		print("  %6d  %s" % [par[1], par[0]])
	var suma: int = 0
	for k in procesando:
		suma += int(procesando[k])
	print("[censo] con logica por frame: %d" % suma)
	for par in _ordenar(procesando).slice(0, 8):
		print("  %6d  %s" % [par[1], par[0]])
	print("")


func _ordenar(d: Dictionary) -> Array:
	var pares: Array = []
	for k in d:
		pares.append([k, int(d[k])])
	pares.sort_custom(func(a, b): return a[1] > b[1])
	return pares
