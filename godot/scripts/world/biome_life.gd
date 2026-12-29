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
		if pos.x > ZoneExpansionManager.map_center().x:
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
	var mapa: Rect2 = ZoneExpansionManager.map_rect()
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
