class_name BiomeLife
extends Node2D
## Puebla los biomas de alrededor de la pradera: pinos nevados, cactus, rocas, setas de
## cueva y nenúfares en las charcas. Lo instala game_bootstrap. Semilla fija.

var plantados: int = 0

const ENV: String = "res://art/sprites/environment/"


func _ready() -> void:
	await get_tree().process_frame
	var rng := RandomNumberGenerator.new()
	rng.seed = 20260718
	var parent: Node = get_tree().get_first_node_in_group("world_container")
	if parent == null:
		parent = self
	# Props por bioma: (asset, letra de la isla, cantidad, escala, separación). Pocos:
	# cada bioma se reconoce por el suelo, no por llenarlo.
	_sembrar(parent, rng, "environment/biome_pine_snow", "n", 30, 1.8, 90.0)
	_sembrar(parent, rng, "environment/biome_cactus", "d", 13, 1.6, 150.0)
	_sembrar(parent, rng, "environment/biome_rock", "d", 5, 1.7, 240.0)
	_sembrar(parent, rng, "environment/biome_rock", "n", 5, 1.7, 240.0)
	_sembrar(parent, rng, "environment/biome_cave_mushroom", "c", 12, 1.5, 130.0)
	_sembrar(parent, rng, "minish_objects/tree_dead", "c", 8, 1.8, 200.0)
	_nenufares_de_cienaga(parent, rng)
	_nevada(parent)
	var suelo: Node = get_tree().get_first_node_in_group("biome_map")
	suelo.trozo_puesto.connect(_poblar)
	for t in suelo._puestos:
		if suelo._puestos[t] != null:
			_poblar(t, suelo._puestos[t])


## Lo que crece en las tierras nuevas: [dibujo, escala] por letra. Sin tronco sólido: por
## allí se anda deprisa. Va y viene con su trozo, siempre igual.
const SILVESTRE: Dictionary = {
	98: [["tree_oak", 2.2], ["tree_pine", 2.2], ["tree_oak", 2.2], ["tree_birch", 2.2]],
	46: [["tree_oak", 2.2], ["tree_cherry", 2.2], ["tree_bush_big", 2.2]],
	110: [["biome_pine_snow", 1.8], ["biome_pine_snow", 1.8], ["biome_rock", 1.7]],
	100: [["biome_cactus", 1.6], ["biome_cactus", 1.6], ["biome_rock", 1.7]],
	99: [["biome_cave_mushroom", 1.5], ["tree_pine", 2.0]],
	111: [["tree_oak", 2.2], ["tree_birch", 2.2], ["tree_oak", 2.2]],
	118: [["biome_rock", 1.8]],
}
const ESPESURA: Dictionary = {98: 0.75, 46: 0.16, 110: 0.4, 100: 0.25, 99: 0.3, 111: 0.55, 118: 0.18}
static var _dorado: ShaderMaterial = null


func _poblar(t: Vector2i, dibujo: Sprite2D) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(t)
	var padre: Node = get_tree().get_first_node_in_group("world_container")
	var puestos: Array[Vector2] = []
	var nodos: Array[Node] = []
	var fuera: Rect2 = ZoneExpansionManager.ISLA_VIEJA
	for i in 130:
		var pos: Vector2 = dibujo.global_position + Vector2(rng.randf(), rng.randf()) * 2048.0
		var suerte: float = rng.randf()
		var cual: int = rng.randi()
		var l: int = Isla.letra(pos)
		if fuera.has_point(pos) or Lugares.tapa(pos) or not SILVESTRE.has(l) or suerte > ESPESURA[l] or Isla.letra(pos + Vector2(40, 0)) != l \
				or Isla.letra(pos - Vector2(40, 0)) != l or puestos.any(func(q): return q.distance_to(pos) < 95.0):
			continue
		puestos.append(pos)
		var que: Array = SILVESTRE[l][cual % SILVESTRE[l].size()]
		var s := Sprite2D.new()
		s.texture = load(ENV + que[0] + ".png")
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.scale = Vector2(que[1], que[1])
		s.flip_h = cual % 2 == 0
		s.offset = Vector2(0, -s.texture.get_height() * 0.5 + 4)
		if l == 111:
			if _dorado == null:
				_dorado = SeasonFX.material_follaje(false).duplicate()
				_dorado.set_shader_parameter("estacion", CalendarManager.Season.AUTUMN)
			s.material = _dorado
		elif que[0].begins_with("tree"):
			s.material = SeasonFX.material_follaje(que[0] == "tree_pine")
		elif l == 118:
			s.modulate = Color(0.5, 0.42, 0.56)
		s.add_to_group("natural_visual")
		s.add_to_group(SunShadows.GRUPO)
		padre.add_child(s)
		s.global_position = pos
		nodos.append(s)
	var sombras: Node = get_tree().get_first_node_in_group("sun_shadows")
	if sombras != null:
		sombras._recolectar()
	dibujo.tree_exiting.connect(func():
		for n in nodos:
			if is_instance_valid(n):
				n.queue_free())


func _sembrar(parent: Node, rng: RandomNumberGenerator, asset: String, letra: String, n: int, k: float, hueco: float) -> void:
	var tex: Texture2D = load("res://art/sprites/%s.png" % asset)
	for pos in Isla.sembrar(rng, letra, n, hueco):
		var s := Sprite2D.new()
		s.texture = tex
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.scale = Vector2(k, k)
		s.offset = Vector2(0, -tex.get_height() * 0.5 + 4)
		s.add_to_group("natural_visual")
		s.add_to_group(SunShadows.GRUPO)
		parent.add_child(s)
		s.global_position = pos
		plantados += 1
		SolidBase.attach(s, Vector2(maxf(18.0, tex.get_width() * k * 0.4), 10.0), Vector2(0, -2))


func _nenufares_de_cienaga(parent: Node, rng: RandomNumberGenerator) -> void:
	var tex: Texture2D = load(ENV + "biome_lilypad.png")
	for pos in Isla.sembrar(rng, "~", 40, 70.0):
		if pos.x > ZoneExpansionManager.PRADERA.get_center().x:
			continue   # el agua de poniente es la de la ciénaga
		var s := Sprite2D.new()
		s.texture = tex
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.z_index = -1
		s.add_to_group("natural_visual")
		parent.add_child(s)
		s.global_position = pos


## Copos lentos sobre la cordillera, en cualquier estación.
func _nevada(parent: Node) -> void:
	var mapa: Rect2 = ZoneExpansionManager.ISLA_VIEJA
	var p := GPUParticles2D.new()
	p.texture = CharShadow._tex()
	p.position = Vector2(mapa.get_center().x, mapa.position.y + 420.0)
	p.amount = 150
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.z_index = 5
	p.visibility_rect = Rect2(-2700, -700, 5400, 1500)
	p.add_to_group("natural_visual")
	var mat := ParticleProcessMaterial.new()
	mat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	mat.emission_box_extents = Vector3(1900, 380, 0)
	mat.direction = Vector3(0.35, 1, 0)
	mat.spread = 14.0
	mat.gravity = Vector3.ZERO
	mat.initial_velocity_min = 16.0
	mat.initial_velocity_max = 34.0
	mat.scale_min = 0.07
	mat.scale_max = 0.14
	mat.color = Color(5, 5, 5, 0.9)
	p.process_material = mat
	parent.add_child(p)
