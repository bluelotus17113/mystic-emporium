class_name ZoneDoor
extends Area2D
## Portal mágico de piso. Al hacer clic, la maga (o el gato) camina hasta él y
## lo "cruza": destello + reubicación en el portal enlazado + la cámara acompaña.
##
## Dos tipos de enlace:
##  - Automáticos (los instala game_bootstrap entre zonas contiguas): se enlazan
##    por zona (my_zone/target_zone → portal hermano).
##  - Colocables (comprados en el menú de obra, en PAREJA): se enlazan por
##    `pair`/`pair_id` directamente entre sí, en cualquier zona.
##
## Los colocables son un VFX dibujado por código (anillos translúcidos que giran,
## aplanados al suelo). Los del taller y el patio son un arco de piedra (ver `arco`). Solo actúa como portal
## real cuando `live == true` (el fantasma de colocación queda como preview).

const R: float = 26.0            ## radio del portal en px
const SQUASH: float = 0.6        ## achatado vertical (perspectiva de suelo)
const ROT_SPEED: float = 0.9     ## giro del anillo interior (rad/s)
const PULSE_SPEED: float = 2.2

# Colores VFX (paleta arcana).
const C_RING: Color = Color(0.45, 0.9, 0.95)   ## turquesa
const C_INNER: Color = Color(0.8, 0.65, 1.0)   ## lavanda
const C_FILL: Color = Color(0.62, 0.43, 1.0)   ## púrpura

## Enlace por zona (portales automáticos).
var target_zone: StringName = &""   ## zona a la que lleva
var my_zone: StringName = &""       ## zona en la que está
## Enlace por pareja (portales colocables). pair es la referencia directa;
## pair_id persiste el enlace a través de guardado/carga.
@export var live: bool = false
var pair: ZoneDoor = null
var pair_id: int = -1

const EN_TALLER := Vector2(-1775, -100)   ## contra la pared del fondo
const EN_PATIO := Vector2(-7140, 84)      ## en la pradera, dentro del jardín más pequeño
const PIES: Array[Rect2] = [Rect2(-1832, -200, 114, 132), Rect2(-7196, 28, 112, 80)]   ## donde no se construye
## &"taller" o &"patio": en vez del círculo del suelo, el arco de ese lado
## (tools/objetos/taller.py).
var arco: StringName = &""
var _vortice: Sprite2D
var _runas: Sprite2D

var _hover: bool = false
var _t: float = 0.0
var _flash_t: float = 0.0


func setup(mine: StringName, target: StringName) -> void:
	my_zone = mine
	target_zone = target


func _ready() -> void:
	_t = randf() * TAU  # cada portal gira/pulsa con su propio desfase
	if arco != &"":
		_levantar_arco()
	else:
		z_index = -1        # VFX de suelo: sobre el fondo, bajo los personajes
		# Blend aditivo: los anillos brillan y el suelo se ve a través.
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		material = mat
	if live:
		add_to_group("zone_doors")
		input_pickable = true
		monitoring = false
		monitorable = false
		var col := CollisionShape2D.new()
		var shape: Shape2D = CircleShape2D.new() if arco == &"" else RectangleShape2D.new()
		if arco == &"":
			shape.radius = R
		else:
			shape.size = Vector2(84, 112)
			col.position.y = -54.0
		col.shape = shape
		add_child(col)
		input_event.connect(_on_input_event)
		mouse_entered.connect(_encima.bind(true))
		mouse_exited.connect(_encima.bind(false))
	else:
		input_pickable = false  # el fantasma de colocación no intercepta clics


func _levantar_arco() -> void:
	_vortice = _dibujo("vortice", Vector2(0, -31))
	_vortice.hframes = 8
	_dibujo("", Vector2(0, -30))
	_runas = _dibujo("runas", Vector2(0, -30))
	var luz: Node2D = preload("res://scripts/environment/warm_light.gd").new()
	luz.glow_scale = 0.9
	luz.glow_offset = Vector2(0, -44)
	luz.base_glow = 0.16
	luz.night_glow = 0.4
	luz.glow_color = Color(0.45, 0.95, 0.8) if arco == &"taller" else Color(1.0, 0.7, 0.5)
	add_child(luz)
	luz.remove_from_group("warm_spot")
	# Motas que suben del umbral.
	var m := CPUParticles2D.new()
	m.amount = 9
	m.lifetime = 2.6
	m.preprocess = 2.6
	m.position = Vector2(0, -22)
	m.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	m.emission_rect_extents = Vector2(34, 4)
	m.direction = Vector2.UP
	m.spread = 14.0
	m.gravity = Vector2.ZERO
	m.initial_velocity_min = 12.0
	m.initial_velocity_max = 30.0
	m.scale_amount_min = 2.0
	m.scale_amount_max = 2.0
	var g := Gradient.new()
	g.set_color(0, luz.glow_color)
	g.set_color(1, Color(luz.glow_color, 0.0))
	m.color_ramp = g
	add_child(m)


func _dibujo(parte: String, sube: Vector2) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load("res://art/sprites/environment/portal_%s%s.png" % [arco, "_" + parte if parte != "" else ""])
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.scale = Vector2(2, 2)
	s.offset = sube
	add_child(s)
	return s


func _process(delta: float) -> void:
	_t += delta
	if _flash_t > 0.0:
		_flash_t -= delta
	if arco == &"":
		queue_redraw()
		return
	var golpe: float = clampf(_flash_t / 0.5, 0.0, 1.0)
	_t += delta * 3.0 * golpe   # al cruzarlo gira más deprisa
	_vortice.frame = int(_t * 7.0) % 8
	_vortice.modulate = Color.WHITE * (1.0 + 0.9 * golpe + (0.15 if _hover else 0.0))
	_runas.modulate.a = maxf(golpe, 1.0 if _hover else 0.35 + 0.35 * sin(_t * PULSE_SPEED))


func _encima(si: bool) -> void:
	_hover = si
	if arco == &"":
		return
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if si else Input.CURSOR_ARROW)
	if si:
		Cartel.poner(self, 116.0, {"titulo": "Portal", "detalle": "Salir al patio" if arco == &"taller" else "Volver al taller"})
	else:
		Cartel.quitar(self)


func _draw() -> void:
	if arco != &"":
		return
	# Intensidad base: sube al pasar el mouse y con el destello de activación.
	var a: float = 0.85
	if _hover:
		a = 1.15
	if _flash_t > 0.0:
		a = 1.0 + 1.6 * clampf(_flash_t / 0.5, 0.0, 1.0)
	a *= 0.9 + 0.15 * sin(_t * PULSE_SPEED)
	# Aplanar todo al plano del suelo (elipse).
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, SQUASH))
	# Relleno muy tenue: deja ver el suelo.
	draw_circle(Vector2.ZERO, R, Color(C_FILL.r, C_FILL.g, C_FILL.b, 0.09 * a))
	# Anillo exterior.
	draw_arc(Vector2.ZERO, R, 0.0, TAU, 40, Color(C_RING.r, C_RING.g, C_RING.b, 0.7 * a), 1.6, true)
	# Anillo interior en segmentos, girando.
	var seg: int = 10
	for i in seg:
		if i % 2 == 0:
			continue
		var a0: float = _t * ROT_SPEED + i * TAU / float(seg)
		draw_arc(Vector2.ZERO, R * 0.62, a0, a0 + TAU / float(seg), 6,
			Color(C_INNER.r, C_INNER.g, C_INNER.b, 0.65 * a), 1.4, true)
	# Chispas orbitando en sentido contrario.
	var dots: int = 6
	for i in dots:
		var ang: float = -_t * 0.8 + i * TAU / float(dots)
		var p: Vector2 = Vector2(cos(ang), sin(ang)) * R * 0.85
		draw_circle(p, 1.5, Color(C_RING.r, C_RING.g, C_RING.b, 0.85 * a))
	# Brillo central.
	draw_circle(Vector2.ZERO, R * 0.16, Color(1.0, 1.0, 1.0, 0.45 * a))


## Portal de destino: pareja directa, por pair_id (tras cargar), o hermano por
## zona (portales automáticos). Devuelve null si quedó huérfano.
func linked_portal() -> ZoneDoor:
	if pair != null and is_instance_valid(pair):
		return pair
	if pair_id >= 0:
		for d in get_tree().get_nodes_in_group("zone_doors"):
			var zd := d as ZoneDoor
			if zd != null and zd != self and is_instance_valid(zd) and zd.pair_id == pair_id:
				return zd
		return null
	# Automático: hermano por zona.
	for d in get_tree().get_nodes_in_group("zone_doors"):
		var zd := d as ZoneDoor
		if zd != null and zd != self and is_instance_valid(zd) \
				and zd.my_zone == target_zone and zd.target_zone == my_zone:
			return zd
	return null


## Nombre de zona del portal de destino (para que la cámara acompañe).
func dest_zone_name() -> StringName:
	var lp: ZoneDoor = linked_portal()
	if lp == null:
		return &""
	if lp.my_zone != &"":
		return lp.my_zone
	return _zone_name_at(lp.global_position)


func _zone_name_at(pos: Vector2) -> StringName:
	var zt: int = GridManager.get_zone_type(GridManager.world_to_grid(pos))
	match zt:
		GameEnums.ZoneType.NATURE: return &"natural"
		GameEnums.ZoneType.WORKSHOP: return &"taller"
		GameEnums.ZoneType.RECEPTION: return &"recepcion"
	return &""


func _on_input_event(_vp: Node, event: InputEvent, _idx: int) -> void:
	if not (event is InputEventMouseButton):
		return
	var mb := event as InputEventMouseButton
	if mb.button_index != MOUSE_BUTTON_LEFT or not mb.pressed:
		return
	if en_obra():
		return
	var proto: Node = get_tree().get_first_node_in_group("protagonist")
	if proto != null and proto.has_method("walk_through_door"):
		proto.call("walk_through_door", self)
		get_viewport().set_input_as_handled()


static func en_obra() -> bool:
	return BuildManager.is_active() or BuildManager.is_move_active() \
			or BuildManager.is_demolish_active() or BuildManager.is_copy_active()


## Destello mágico al cruzarlo (feedback de activación).
func open_flash() -> void:
	_flash_t = 0.5
	if arco != &"":
		AudioManager.play_named(&"portal", 0.05, -4.0)
	else:
		AudioManager.play_named(&"bubble", 0.12)
