class_name SeasonFX
extends Node2D
## Detalles de estación (CalendarManager.current_season) en el patio natural:
## partículas que caen (pétalos/hojas/nieve) + tinte del follaje.
## Verano queda limpio (solo tinte cálido). Reacciona a season_changed.

var _rect: Rect2 = Rect2()
var _emitter: GPUParticles2D = null


func _ready() -> void:
	await get_tree().process_frame
	for zr in _find_zone_regions(get_tree().current_scene):
		if zr.zone_type == GameEnums.ZoneType.NATURE:
			_rect = Rect2(zr.global_position - zr.size * 0.5, zr.size)
			break
	if _rect.size == Vector2.ZERO:
		return
	_apply_season(CalendarManager.current_season)
	# El follaje (NaturalLife) puede crearse en el mismo frame; re-tinta al poco
	# para asegurar que los árboles/pasto ya existen.
	get_tree().create_timer(0.6).timeout.connect(func(): _tint_foliage(CalendarManager.current_season))
	if CalendarManager.has_signal("season_changed"):
		CalendarManager.season_changed.connect(_apply_season)


func _find_zone_regions(root: Node) -> Array:
	var out: Array = []
	if root is ZoneRegion:
		out.append(root)
	for c in root.get_children():
		out.append_array(_find_zone_regions(c))
	return out


func _apply_season(season: int) -> void:
	_rebuild_emitter(season)
	_tint_foliage(season)
	_adornar(season)


## Adornos de la villa: dos por estación (tools/objetos/patio.py), alternados por la
## acera del emporio. Los pies van en `y`.
const ADORNOS: Array = [
	Vector2(-1690, -232), Vector2(-1180, -232), Vector2(-395, -232), Vector2(20, -232),
	Vector2(-1640, 286), Vector2(-1290, 286), Vector2(-960, 286), Vector2(-440, 286),
	Vector2(-120, 286), Vector2(222, -60), Vector2(222, 190),
]
const NOMBRE: Array[String] = ["primavera", "verano", "otono", "invierno"]
var _puestos: Array[Sprite2D] = []


func _adornar(season: int) -> void:
	for s in _puestos:
		s.queue_free()
	_puestos.clear()
	for i in ADORNOS.size():
		var s := Sprite2D.new()
		s.texture = load("res://art/sprites/environment/temporada_%s_%s.png" % [NOMBRE[season], "ab"[i % 2]])
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.scale = Vector2(2, 2)
		s.offset.y = -s.texture.get_height() * 0.5
		s.position = ADORNOS[i]
		s.z_index = -15   # sobre la villa (-20) y bajo el edificio (-10)
		add_child(s)
		_puestos.append(s)


func _rebuild_emitter(season: int) -> void:
	if _emitter != null and is_instance_valid(_emitter):
		_emitter.queue_free()
		_emitter = null
	var cfg: Dictionary = _season_particle(season)
	if cfg.is_empty():
		return
	var p := GPUParticles2D.new()
	p.texture = CharShadow._tex()
	p.amount = cfg.amount
	p.lifetime = 6.0
	p.preprocess = 6.0
	p.local_coords = false
	# Emite desde una banda por encima del patio; cae hacia abajo.
	p.position = Vector2(_rect.get_center().x, _rect.position.y - 10.0)
	var mat := ParticleProcessMaterial.new()
	mat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	mat.emission_box_extents = Vector3(_rect.size.x * 0.5, 8.0, 0)
	mat.gravity = Vector3(0, cfg.fall, 0)
	mat.initial_velocity_min = 4.0
	mat.initial_velocity_max = 12.0
	mat.turbulence_enabled = true
	mat.turbulence_noise_strength = cfg.drift
	mat.scale_min = cfg.scale * 0.7
	mat.scale_max = cfg.scale
	var grad := Gradient.new()
	grad.set_color(0, cfg.color)
	grad.set_color(1, Color(cfg.color.r, cfg.color.g, cfg.color.b, 0.0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = grad
	mat.color_ramp = ramp
	p.process_material = mat
	p.emitting = true
	p.add_to_group("natural_visual")
	add_child(p)
	_emitter = p


func _season_particle(season: int) -> Dictionary:
	match season:
		CalendarManager.Season.SPRING:
			return {"amount": 14, "color": Color(1.0, 0.75, 0.85, 0.9), "fall": 22.0, "drift": 0.9, "scale": 0.12}
		CalendarManager.Season.AUTUMN:
			return {"amount": 16, "color": Color(0.95, 0.6, 0.3, 0.95), "fall": 30.0, "drift": 1.1, "scale": 0.14}
		CalendarManager.Season.WINTER:
			return {"amount": 22, "color": Color(0.95, 0.98, 1.0, 0.95), "fall": 26.0, "drift": 0.6, "scale": 0.11}
		_:
			return {}  # verano: despejado


## Material del follaje, compartido por todo el patio (uno para lo que amarillea y
## otro para lo que no). Lo pide también un árbol recién plantado.
static var _follaje: Dictionary = {}


static func material_follaje(perenne: bool) -> ShaderMaterial:
	if not _follaje.has(perenne):
		var m := ShaderMaterial.new()
		m.shader = load("res://art/shaders/follaje.gdshader")
		m.set_shader_parameter("perenne", perenne)
		m.set_shader_parameter("estacion", CalendarManager.current_season)
		_follaje[perenne] = m
	return _follaje[perenne]


## Otoño e invierno los pinta el sombreador; primavera y verano son solo un tinte.
func _tint_foliage(season: int) -> void:
	var mats: Array = [material_follaje(false), material_follaje(true)]
	for g in ["biome_map", "fondo_villa"]:
		var n := get_tree().get_first_node_in_group(g) as CanvasItem
		if n != null and n.material is ShaderMaterial:
			mats.append(n.material)
	for m in mats:
		m.set_shader_parameter("estacion", season)
	var tint: Color = Color.WHITE
	match season:
		CalendarManager.Season.SPRING: tint = Color(0.96, 1.05, 0.92)
		CalendarManager.Season.SUMMER: tint = Color(1.06, 1.0, 0.85)
	for n in get_tree().get_nodes_in_group("foliage"):
		if n is Sprite2D:   # los TreeNatural ponen el suyo a su copa
			(n as Sprite2D).material = material_follaje(false)
		if n is CanvasItem:
			(n as CanvasItem).modulate = tint
