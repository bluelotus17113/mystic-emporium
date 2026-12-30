extends Sprite2D
## Patio Natural: una ISLA rodeada de costa y mar abierto. El claro del centro es un
## lienzo en blanco para que el jugador decore; hacia fuera cada rumbo tiene su bioma:
## cordillera nevada al norte, bosque al oeste, ciénaga al sudoeste y dunas al este.
##
## La isla viene pintada (tools/tiles/isla.py) y qué hay en cada celda lo sabe `Isla`.
## Mide 9440×6400 píxeles, así que va a TROZOS: solo están cargados los que rodean a la
## cámara, y debajo hay una vista general borrosa por si alguno tarda.
## El mar no es adorno: la vista se sale del mapa por los bordes, y sin él asoma una
## banda negra. Detrás va un `Sprite2D` de agua profunda que cubre cualquier cámara.

const T: int = 16
const DIR: String = "res://art/tiles/minish/"
const WCELL: float = 32.0  # px de mundo por celda (16 arte × 2 escala)
## Celdas de mar pintadas alrededor del mapa. Igual que en isla.py.
const MARGEN: int = 10
## Cuánto se extiende el mar de fondo más allá del mapa. Generoso a propósito: el
## zoom del patio baja hasta ~0.25 y el telón de nubes lo abre otro 26%.
const MAR_EXTRA: float = 4096.0
## Bosquecillo de la pradera, en sus celdas. La elipse inscrita es la que cuenta.
const BOSQUE := Rect2(3, 3, 30, 19)
const TROZOS: String = "res://art/sprites/tiles/isla/"
const LADO: float = 2048.0         ## lo que mide un trozo en el mundo
const CERCA: float = 500.0         ## se piden antes de que asomen
const LEJOS: float = 2600.0        ## y se sueltan bastante después
const SHADER_BAJIO: String = "res://art/shaders/bajio.gdshader"


signal trozo_puesto(cual: Vector2i, dibujo: Sprite2D)


func _ready() -> void:
	add_to_group("biome_map")
	centered = false
	region_enabled = false
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	scale = Vector2(16, 16)
	texture = load(TROZOS + "general.png")
	position = ZoneExpansionManager.map_rect().position - Vector2(MARGEN, MARGEN) * WCELL
	_animar_agua()
	_crear_mar()


var _puestos: Dictionary = {}   ## trozo -> Sprite2D, o null si es mar abierto
var _pedidos: Array[Vector2i] = []


func _process(_delta: float) -> void:
	if not is_visible_in_tree():
		return
	var vista: Rect2 = get_viewport().get_canvas_transform().affine_inverse() * get_viewport_rect()
	var a := Vector2i(((vista.grow(CERCA).position - position) / LADO).floor())
	var b := Vector2i(((vista.grow(CERCA).end - position) / LADO).floor())
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			var t := Vector2i(x, y)
			if not _puestos.has(t) and t not in _pedidos:
				if ResourceLoader.exists(_ruta(t)):
					ResourceLoader.load_threaded_request(_ruta(t))
					_pedidos.append(t)
				else:
					_puestos[t] = null
	for t in _pedidos:
		var como: int = ResourceLoader.load_threaded_get_status(_ruta(t))
		if como == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			continue
		_pedidos.erase(t)
		_poner(t, ResourceLoader.load_threaded_get(_ruta(t)))
		break   # uno por fotograma: subirlos a la gráfica cuesta
	for t in _puestos.keys():
		if not vista.grow(LEJOS).intersects(Rect2(position + Vector2(t) * LADO, Vector2(LADO, LADO))):
			if _puestos[t] != null:
				_puestos[t].queue_free()
			_puestos.erase(t)


static func _ruta(t: Vector2i) -> String:
	return TROZOS + "t_%d_%d.png" % [t.x, t.y]


func _poner(t: Vector2i, tex: Texture2D) -> void:
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	s.use_parent_material = true
	s.scale = Vector2(2, 2) / scale
	s.position = Vector2(t) * LADO / scale
	add_child(s)
	_puestos[t] = s
	trozo_puesto.emit(t, s)


func biome_at_world(pos: Vector2) -> String:
	return Isla.bioma(pos)


## El rectángulo que cabe dentro del estanque (para nenúfares y brillos).
func pond_world_rect() -> Rect2:
	var a := Vector2(93, 12)
	var b := Vector2(103, 18)
	return Rect2(_a_mundo(a), (b - a) * WCELL)


## Celda de la pradera → mundo.
func _a_mundo(celda: Vector2) -> Vector2:
	return ZoneExpansionManager.pradera_rect().position + celda * WCELL


func es_senda(pos: Vector2) -> bool:
	return Isla.letra(pos) == Isla.SENDA


## El oleaje del bajío y la cascada los pone el shader donde la isla lleva su color.
## El mar profundo se queda quieto a propósito: rompe en la orilla y se calma al fondo.
func _animar_agua() -> void:
	var atlas := Image.create(T * 4, T, false, Image.FORMAT_RGBA8)
	for i in 4:
		var img: Image = load(DIR + "water_%d.png" % i).get_image()
		img.convert(Image.FORMAT_RGBA8)
		atlas.blit_rect(img, Rect2i(0, 0, T, T), Vector2i(i * T, 0))
	var mat := ShaderMaterial.new()
	mat.shader = load(SHADER_BAJIO)
	mat.set_shader_parameter("fotogramas", ImageTexture.create_from_image(atlas))
	material = mat


## Mar abierto detrás de todo: una sola textura de agua profunda repetida.
func _crear_mar() -> void:
	var mar := Sprite2D.new()
	mar.name = "MarExterior"
	mar.texture = load(DIR + "water_deep.png")
	mar.centered = false
	mar.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	mar.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mar.scale = Vector2(2, 2)
	mar.z_index = z_index - 1
	var r: Rect2 = ZoneExpansionManager.map_rect().grow(MAR_EXTRA)
	mar.region_enabled = true
	mar.region_rect = Rect2(0, 0, r.size.x * 0.5, r.size.y * 0.5)  # ×0.5 por la escala
	mar.position = r.position
	# Sin esto el océano se vería también en el Taller y en Recepción: el
	# controlador de cámara enseña y esconde por este grupo.
	mar.add_to_group("natural_visual")
	mar.visible = visible
	get_parent().add_child.call_deferred(mar)
