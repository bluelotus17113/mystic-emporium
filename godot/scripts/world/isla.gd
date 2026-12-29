class_name Isla
## Qué hay en cada celda de la isla del patio y por dónde se anda. El dibujo y las
## celdas (IslaDatos) salen juntos de tools/tiles/isla.py, así que no se contradicen.
## Fuera del mapa todo es firme: allí manda el edificio, no la isla.

const CELDA: float = 32.0
const MAR: int = 32        ## ' '
const AGUA: int = 126      ## '~'
const ROCA: int = 94       ## '^'
const SENDA: int = 61      ## '='
const NOMBRES: Dictionary = {98: "forest", 110: "snow", 100: "desert", 99: "swamp"}

static var _rejilla: AStarGrid2D = null
static var _rutas: Dictionary = {}  ## (celda de salida, celda de llegada) -> siguiente punto


static func celda(pos: Vector2) -> Vector2i:
	return Vector2i(((pos - ZoneExpansionManager.map_rect().position) / CELDA).floor())


static func a_mundo(c: Vector2) -> Vector2:
	return ZoneExpansionManager.map_rect().position + c * CELDA


## La letra de esa celda, o 0 fuera del mapa.
static func letra(pos: Vector2) -> int:
	return _letra(celda(pos))


static func _letra(c: Vector2i) -> int:
	if c.y < 0 or c.y >= IslaDatos.FILAS.size() or c.x < 0 or c.x >= IslaDatos.FILAS[0].length():
		return 0
	return IslaDatos.FILAS[c.y].unicode_at(c.x)


static func _firme(c: Vector2i) -> bool:
	var l: int = _letra(c)
	return l != MAR and l != AGUA and l != ROCA


## ¿Se puede pisar y construir aquí?
static func firme(pos: Vector2) -> bool:
	return _firme(celda(pos))


static func bioma(pos: Vector2) -> String:
	return NOMBRES.get(letra(pos), "meadow")


## El propio punto si es firme; si no, el primero que lo sea yendo hacia el centro.
static func a_tierra(pos: Vector2) -> Vector2:
	while not firme(pos):
		pos = pos.move_toward(ZoneExpansionManager.map_center(), CELDA)
	return pos


## Hasta `n` puntos al azar sobre celdas de esa letra, separados entre sí, sin
## orilla ni roca pegadas y sin nada construido encima.
static func sembrar(rng: RandomNumberGenerator, que: String, n: int, hueco: float) -> Array[Vector2]:
	var l: int = que.unicode_at(0)
	var celdas: Array[Vector2i] = []
	for y in range(1, IslaDatos.FILAS.size() - 1):
		for x in range(1, IslaDatos.FILAS[0].length() - 1):
			var c := Vector2i(x, y)
			if _letra(c) == l and [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT].all(
					func(d): return _letra(c + d) == l):
				celdas.append(c)
	var puestos: Array[Vector2] = []
	for i in n * 12:
		if puestos.size() >= n or celdas.is_empty():
			break
		var pos: Vector2 = a_mundo(Vector2(celdas[rng.randi() % celdas.size()]) + Vector2(rng.randf(), rng.randf()))
		if not GridManager.is_cell_occupied(GridManager.world_to_grid(pos)) \
				and not puestos.any(func(q): return q.distance_to(pos) < hueco):
			puestos.append(pos)
	return puestos


## A dónde caminar AHORA para llegar a `hacia` sin mojarse ni subirse a la roca.
static func rodear(desde: Vector2, hacia: Vector2) -> Vector2:
	var pradera: Rect2 = ZoneExpansionManager.pradera_rect()
	# En la pradera no hay más estorbo que el estanque, y fuera del mapa ninguno.
	if pradera.has_point(desde) and pradera.has_point(hacia):
		return Estanque.rodear(desde, hacia)
	var a: Vector2i = celda(desde)
	var b: Vector2i = celda(hacia)
	if a == b or _letra(a) == 0 or not _firme(a) or not _firme(b) or _letra(b) == 0:
		return hacia
	var clave := Vector4i(a.x, a.y, b.x, b.y)
	if not _rutas.has(clave):
		if _rutas.size() > 600:
			_rutas.clear()
		_rutas[clave] = _siguiente(a, b)
	var c: Vector2i = _rutas[clave]
	return hacia if c == b else a_mundo(Vector2(c) + Vector2(0.5, 0.5))


## La celda más lejana del camino a la que se llega en línea recta.
static func _siguiente(a: Vector2i, b: Vector2i) -> Vector2i:
	if _despejado(a, b):
		return b
	if _rejilla == null:
		_rejilla = AStarGrid2D.new()
		_rejilla.region = Rect2i(0, 0, IslaDatos.FILAS[0].length(), IslaDatos.FILAS.size())
		_rejilla.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		_rejilla.update()
		for y in _rejilla.region.size.y:
			for x in _rejilla.region.size.x:
				_rejilla.set_point_solid(Vector2i(x, y), not _firme(Vector2i(x, y)))
	var camino: Array[Vector2i] = _rejilla.get_id_path(a, b)
	if camino.size() < 2:
		return b
	var i: int = 1
	while i + 1 < camino.size() and _despejado(a, camino[i + 1]):
		i += 1
	return camino[i]


## ¿Hay línea recta? Se mira el ancho de una celda: quien camina no va por el centro.
static func _despejado(a: Vector2i, b: Vector2i) -> bool:
	var medio := Vector2(0.5, 0.5)
	var lado: Vector2 = Vector2(b - a).normalized().orthogonal() * 0.5
	var pasos: int = maxi(absi(b.x - a.x), absi(b.y - a.y)) * 2
	for i in range(1, pasos):
		var p: Vector2 = Vector2(a).lerp(Vector2(b), float(i) / pasos) + medio
		if not (_firme(Vector2i((p + lado).floor())) and _firme(Vector2i((p - lado).floor()))):
			return false
	return true
