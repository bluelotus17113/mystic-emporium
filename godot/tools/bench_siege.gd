extends SceneTree
## Banco de pruebas del patron "cada entidad busca al enemigo mas cercano".
##
## Compara el patron actual (cada worker/trampa/torreta llama a
## get_nodes_in_group + distance_to) contra un registro cacheado una vez por
## frame + distance_squared_to.
##
## Uso:  godot --headless --script res://tools/bench_siege.gd

const FRAMES: int = 600          # 10 s a 60 fps
const RADIUS: float = 400.0
const RADIUS_SQ: float = RADIUS * RADIUS


func _make(root: Node, n: int, group: String) -> Array:
	var out: Array = []
	for i in n:
		var d := Node2D.new()
		d.position = Vector2(randf() * 2400.0, randf() * 1200.0)
		if group != "":
			d.add_to_group(group)
		root.add_child(d)
		out.append(d)
	return out


var _done: bool = false


# OJO: en _initialize() los nodos aun NO estan dentro del arbol, asi que
# get_nodes_in_group() devuelve vacio y el banco mide cero. Hay que esperar al
# primer _process, cuando el arbol ya corre.
func _process(_delta: float) -> bool:
	if _done:
		return true
	_done = true
	seed(12345)
	var root := Node2D.new()
	get_root().add_child(root)

	for scenario in [[6, 8], [12, 14], [20, 20], [32, 28]]:
		var n_e: int = scenario[0]
		var n_w: int = scenario[1]
		var holder := Node2D.new()
		root.add_child(holder)
		_make(holder, n_e, "siege_enemies")
		var seekers: Array = _make(holder, n_w, "")

		# --- A: patron actual -------------------------------------------
		var t0: int = Time.get_ticks_usec()
		for f in FRAMES:
			for w in seekers:
				var best: Node2D = null
				var best_d: float = RADIUS
				for e in get_nodes_in_group("siege_enemies"):
					var n := e as Node2D
					if n == null or not is_instance_valid(n):
						continue
					var dist: float = w.global_position.distance_to(n.global_position)
					if dist < best_d:
						best_d = dist
						best = n
		var ta: int = Time.get_ticks_usec() - t0

		# --- B: registro cacheado 1x por frame + distancia al cuadrado ---
		t0 = Time.get_ticks_usec()
		for f in FRAMES:
			var cache: Array = get_nodes_in_group("siege_enemies")   # 1 sola vez
			for w in seekers:
				var best2: Node2D = null
				var best_sq: float = RADIUS_SQ
				var wp: Vector2 = w.global_position
				for e in cache:
					var n := e as Node2D
					if n == null:
						continue
					var dsq: float = wp.distance_squared_to(n.global_position)
					if dsq < best_sq:
						best_sq = dsq
						best2 = n
		var tb: int = Time.get_ticks_usec() - t0

		var ms_a: float = float(ta) / 1000.0
		var ms_b: float = float(tb) / 1000.0
		print("ogros=%2d buscadores=%2d | actual %7.1f ms (%5.3f ms/frame) | cacheado %7.1f ms (%5.3f ms/frame) | x%.1f mas rapido"
			% [n_e, n_w, ms_a, ms_a / FRAMES, ms_b, ms_b / FRAMES, ms_a / maxf(ms_b, 0.001)])
		holder.free()

	quit()
	return true
