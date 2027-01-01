class_name NaturalLife
extends Node2D
## Vida del Patio Natural: (1) scatter decorativo determinista (rocas, arbustos,
## setas, juncos — assets minish_objects) y (2) maleza que crece sola con el
## tiempo y que los duendes cortan (es un ResourceNode HERB de un solo uso).
## Instalado por game_bootstrap; no requiere ediciones de escena.

# Árboles: van en una banda ordenada arriba de la zona, grandes.
const TREES: Array = [
	"res://art/sprites/environment/tree_oak.png",
	"res://art/sprites/environment/tree_oak.png",
	"res://art/sprites/environment/tree_birch.png",
	"res://art/sprites/environment/tree_pine.png",
	"res://art/sprites/environment/tree_cherry.png",
	"res://art/sprites/environment/tree_bush_big.png",
	"res://art/sprites/environment/tree_flores.png",
	"res://art/sprites/environment/tree_manzano.png",
	"res://art/sprites/environment/tree_seco.png",
]
const TREE_COUNT: int = 40
## Qué texturas del scatter son un árbol "de verdad" (talable y comprable) y de
## qué especie. Lo que no está aquí se queda como decorado sin más.
const ESPECIE_POR_TEXTURA: Dictionary = {
	"res://art/sprites/environment/tree_oak.png": &"roble",
	"res://art/sprites/environment/tree_birch.png": &"abedul",
	"res://art/sprites/environment/tree_pine.png": &"pino",
	"res://art/sprites/environment/tree_cherry.png": &"cerezo",
}
const TREE_TARGET_H: float = 128.0  ## dibujos de 64 al doble: el punto de todo el juego
## El punto de orden Y se empuja hacia el borde delantero del tronco: así los
## personajes se ocultan de forma más limpia al pasar por detrás del árbol.
const TRUNK_SORT_NUDGE: float = 12.0
# Maleza de suelo: dispersa por debajo de la banda de árboles.
## Tipos de PropNatural (ver ese script para textura, escala y colisión). La
## roca sale dos veces: el patio pedía piedras y antes no había ninguna.
const CLUTTER: Array = [
	&"roca", &"roca", &"arbusto", &"seta", &"mojon", &"tronco", &"paja",
]
const CLUTTER_COUNT: int = 44
# Briznas de pasto que se mecen al pisarlas.
const GRASS_TUFT: String = "res://art/sprites/environment/decoration_grass_tuft.png"
const GRASS_COUNT: int = 80
const WEED_SCENE: String = "res://scenes/environment/resource_node_weed.tscn"
const WEED_MAX: int = 8
const WEED_INTERVAL_MIN: float = 22.0
const WEED_INTERVAL_MAX: float = 42.0

var _rect: Rect2 = Rect2()
var _weed_timer: float = 12.0
var _weeds: Array = []
var _mapa: Node = null
var _sembrado: int = 0  ## BuildManager.patio_sembrado al entrar: lo ya puesto no se repite


func _ready() -> void:
	await get_tree().process_frame
	_rect = _nature_rect()
	if _rect.size == Vector2.ZERO:
		set_process(false)
		return
	_mapa = get_tree().get_first_node_in_group("biome_map")
	_sembrado = BuildManager.patio_sembrado
	_scatter_props()
	BuildManager.patio_sembrado = 3


func _nature_rect() -> Rect2:
	# La pradera del centro, con un margen. Los biomas de alrededor se siembran
	# aparte (BiomeLife): si no, lo de aquí se movería de sitio al crecer la isla.
	var full: Rect2 = ZoneExpansionManager.pradera_rect()
	var m := Vector2(full.size.x * 0.05, full.size.y * 0.06)
	return Rect2(full.position + m, full.size - m * 2.0)


func _find_regions(root: Node) -> Array:
	var out: Array = []
	if root is ZoneRegion:
		out.append(root)
	for c in root.get_children():
		out.append_array(_find_regions(c))
	return out


func _scatter_props() -> void:
	# Determinista (seed fija): el patio se ve igual en cada partida.
	var rng := RandomNumberGenerator.new()
	rng.seed = 20260716
	_scatter_trees(rng)
	_scatter_clutter(rng)
	_scatter_grass(rng)
	_scatter_butterflies(rng)
	_scatter_birds(rng)
	_vida_del_estanque(rng)
	if _sembrado < 2:
		_plantar_bosque(rng)
	if _sembrado < 3:
		_plantar_bosque_viejo()


## Contenedor con y_sort_enabled: los árboles se ordenan por Y con la
## protagonista y workers, así se puede caminar por detrás de ellos.
func _visual_parent() -> Node:
	var w: Node = get_tree().get_first_node_in_group("world_container")
	return w if w != null else self


## Árboles alineados en una banda superior de la zona, grandes y uniformes.
func _scatter_trees(rng: RandomNumberGenerator) -> void:
	var parent: Node = _visual_parent()
	for i in TREE_COUNT:
		var tex: Texture2D = load(TREES[rng.randi() % TREES.size()])
		if tex == null:
			continue
		# Repartidos por todo el patio.
		var x: float = rng.randf_range(_rect.position.x + 40.0, _rect.end.x - 40.0)
		var y: float = rng.randf_range(_rect.position.y + 50.0, _rect.end.y - 40.0)
		# Los que son ESPECIE se plantan como TreeNatural: se pueden talar (con
		# la orden del leñador), mover y demoler. Arbustos, manzano y árbol seco
		# siguen siendo decorado puro: no tiene sentido "talar" un arbusto.
		var esp: StringName = ESPECIE_POR_TEXTURA.get(tex.resource_path, &"")
		if esp != &"":
			if _sembrado < 1:
				_plantar_arbol(parent, esp, Vector2(x, y + TRUNK_SORT_NUDGE))
			continue
		var s := TreeWind.new()
		s.texture = tex
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		# Desfase por posición: la ráfaga recorre el patio como una onda.
		s.phase = x * 0.008
		s.amp = rng.randf_range(0.035, 0.06)  # cada árbol mece un poco distinto
		var k: float = TREE_TARGET_H / float(tex.get_height())
		s.scale = Vector2(k, k)
		if not _hay_sitio(Vector2(x, y)):
			s.free()
			continue
		# Bajamos el punto de orden (global_position.y) y compensamos el offset
		# para que el árbol se vea idéntico pero se ordene por su base delantera.
		s.offset = Vector2(0, -tex.get_height() * 0.5 + 4 - TRUNK_SORT_NUDGE / k)
		s.add_to_group("natural_visual")
		s.add_to_group("foliage")
		s.add_to_group(SunShadows.GRUPO)   # proyecta sombra con el sol
		parent.add_child(s)
		s.global_position = Vector2(x, y + TRUNK_SORT_NUDGE)
		# Tronco sólido estrecho en la base: se puede pasar por detrás, no a través.
		# Compensamos el TRUNK_SORT_NUDGE para que el colisionador siga sobre el tronco visible.
		SolidBase.attach(s, Vector2(maxf(20.0, tex.get_width() * k * 0.28), 12.0), Vector2(0, -2 - TRUNK_SORT_NUDGE / k))


## Planta un árbol talable y lo apunta al grid de construcción, que es lo que lo
## hace movible y demolible con las herramientas normales. cost 0: los del patio
## son gratis, así que demolerlos no reembolsa nada.
func _plantar_arbol(parent: Node, especie: StringName, pos: Vector2) -> void:
	if not _hay_sitio(pos):
		return
	var a := TreeNatural.new()
	a.especie = especie
	parent.add_child(a)
	a.global_position = pos
	BuildManager.register_prebuilt(a, a.global_position, &"deco_tree_%s" % especie, 0)


## Celda libre, en tierra, fuera de las sendas y sin tapar el arco ni sus faroles.
func _hay_sitio(pos: Vector2) -> bool:
	var celda: Vector2i = GridManager.world_to_grid(pos)
	return not GridManager.is_cell_occupied(celda) and celda not in BuildManager.FAROLES.values() \
			and not ZoneDoor.PIES.any(func(p): return p.has_point(pos)) \
			and Isla.firme(pos) and not _mapa.es_senda(pos)


## Nenúfares sobre el agua y libélulas alrededor.
func _vida_del_estanque(rng: RandomNumberGenerator) -> void:
	var parent: Node = _visual_parent()
	var agua: Rect2 = _mapa.pond_world_rect()
	var hoja: Texture2D = load("res://art/sprites/environment/biome_lilypad.png")
	for i in 9:
		var pos: Vector2 = agua.position + agua.size * Vector2((i + rng.randf()) / 9.0, rng.randf())
		if not Estanque.es_agua(pos):
			continue
		var s := Sprite2D.new()
		s.texture = hoja
		s.scale = Vector2(2, 2)
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.flip_h = i % 2 == 0
		s.z_index = -1   # flota en el agua: nadie pasa por detrás
		s.add_to_group("natural_visual")
		parent.add_child(s)
		s.global_position = pos
	for i in 3:
		var l := Butterfly.new()
		l.texture = load("res://art/sprites/environment/butterfly.png")
		l.modulate = Color(0.6, 0.9, 1.1)
		l.add_to_group("natural_visual")
		l.setup(agua.grow(20.0))
		parent.add_child(l)
		l.global_position = agua.get_center()


## Bosque del noroeste. Se siembra una sola vez y con hueco alrededor: hay que
## poder pasar entre los troncos y no pegarse a lo que ya haya construido.
func _plantar_bosque(rng: RandomNumberGenerator) -> void:
	var parent: Node = _visual_parent()
	var zona: Rect2 = _mapa.BOSQUE
	var puestos: Array[Vector2] = []
	for i in 220:
		if puestos.size() >= 26:
			break
		var dir := Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * 0.92
		var pos: Vector2 = _mapa._a_mundo(zona.get_center() + dir * zona.size * 0.5)
		var celda: Vector2i = GridManager.world_to_grid(pos)
		if not _hay_sitio(pos) or not GridManager.is_area_free(celda - Vector2i(2, 2), Vector2i(5, 5)) \
				or puestos.any(func(q): return q.distance_to(pos) < 84.0):
			continue
		puestos.append(pos)
		_plantar_arbol(parent, [&"pino", &"pino", &"roble", &"abedul"][rng.randi() % 4], pos)


## El bosque del oeste, el de fuera de la pradera. Árboles talables como los demás.
func _plantar_bosque_viejo() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261229
	for pos in Isla.sembrar(rng, "b", 46, 100.0):
		if not ZoneExpansionManager.pradera_rect().has_point(pos):
			_plantar_arbol(_visual_parent(), [&"pino", &"roble", &"roble", &"abedul"][rng.randi() % 4], pos)


## Maleza/props menores dispersos por debajo de la banda de árboles.
func _scatter_clutter(rng: RandomNumberGenerator) -> void:
	var parent: Node = _visual_parent()
	for i in CLUTTER_COUNT:
		var tipo: StringName = CLUTTER[rng.randi() % CLUTTER.size()]
		var x: float = rng.randf_range(_rect.position.x + 40.0, _rect.end.x - 40.0)
		var y: float = rng.randf_range(_rect.position.y + 50.0, _rect.end.y - 30.0)
		if _sembrado >= 1 or not _hay_sitio(Vector2(x, y)):
			continue
		var p := PropNatural.new()
		p.tipo = tipo
		parent.add_child(p)
		p.global_position = Vector2(x, y)
		# Al grid: es lo que lo vuelve movible, copiable y demolible. cost 0,
		# igual que los árboles: son del patio, demolerlos no reembolsa.
		BuildManager.register_prebuilt(p, p.global_position,
				PropNatural.ficha_de(tipo), 0)


## Mariposas que revolotean por el patio de día.
func _scatter_butterflies(rng: RandomNumberGenerator) -> void:
	var parent: Node = _visual_parent()
	var tex: Texture2D = load("res://art/sprites/environment/butterfly.png")
	if tex == null:
		return
	var palette: Array = [Color(1, 1, 1), Color(1.0, 0.9, 0.7), Color(0.85, 0.9, 1.1), Color(1.05, 0.8, 0.9)]
	for i in 5:
		var b := Butterfly.new()
		b.texture = tex
		b.modulate = palette[rng.randi() % palette.size()]
		b.add_to_group("natural_visual")
		b.setup(_rect)
		parent.add_child(b)
		b.global_position = _random_point(rng)


## Pájaros que se posan en los árboles y salen volando al acercarse alguien.
func _scatter_birds(rng: RandomNumberGenerator) -> void:
	var parent: Node = _visual_parent()
	for i in 4:
		var b := Bird.new()  # carga su propia hoja de vuelo en _ready
		b.setup(_rect)
		parent.add_child(b)
		# _ready ya elige un árbol para posarse; el offset inicial se ajusta solo.
		b.global_position = _random_point(rng)


## Briznas de pasto repartidas por todo el patio; se mecen al pisarlas.
func _scatter_grass(rng: RandomNumberGenerator) -> void:
	var parent: Node = _visual_parent()
	var tex: Texture2D = load(GRASS_TUFT)
	if tex == null:
		return
	for i in GRASS_COUNT:
		var g := GrassTuft.new()
		g.texture = tex
		g.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		g.scale = Vector2(2, 2)
		g.add_to_group("natural_visual")
		g.add_to_group("foliage")
		parent.add_child(g)
		g.global_position = _random_point(rng)


func _random_point(rng: RandomNumberGenerator) -> Vector2:
	var p := Vector2.ZERO
	for i in 8:
		p = Vector2(
			rng.randf_range(_rect.position.x + 40.0, _rect.end.x - 40.0),
			rng.randf_range(_rect.position.y + 70.0, _rect.end.y - 30.0))
		if Isla.firme(p):
			break
	return p


func _process(delta: float) -> void:
	Wind.update(delta)  # avanza el viento global que leen árboles y hierba
	_weed_timer -= delta
	if _weed_timer > 0.0:
		return
	_weed_timer = randf_range(WEED_INTERVAL_MIN, WEED_INTERVAL_MAX)
	_weeds = _weeds.filter(func(w): return is_instance_valid(w))
	if _weeds.size() >= WEED_MAX:
		return
	var weed: Node2D = load(WEED_SCENE).instantiate()
	add_child(weed)
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	weed.global_position = _random_point(rng)
	weed.add_to_group("natural_visual")
	# Crece lentamente (45-70s) desde brote; no se puede cortar hasta madurar.
	weed.growing = true
	weed.scale = Vector2(0.15, 0.15)
	weed.modulate = Color(0.8, 1.0, 0.75, 0.9)
	var grow_time: float = randf_range(45.0, 70.0)
	var tw := weed.create_tween()
	tw.tween_property(weed, "scale", Vector2.ONE, grow_time) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.parallel().tween_property(weed, "modulate", Color(1, 1, 1, 1), grow_time)
	tw.tween_callback(func():
		if is_instance_valid(weed):
			weed.growing = false)
	_weeds.append(weed)
