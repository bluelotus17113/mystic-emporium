class_name Niebla
extends Sprite2D
## Lo que nadie ha pisado de la isla está en negro. Lo descubren la maga y los ayudantes
## al pasar, y lo descubierto se queda. Lo visto vive en IslaManager, que es quien se guarda.

const LADO: float = 64.0                  ## un punto de niebla: 2×2 celdas de la isla
const COLS: int = 285
const FILAS: int = 190
const OJOS_MAGA: float = 10.0             ## hasta dónde ven, en puntos
const OJOS_AYUDANTE: float = 6.5
const TROZO: int = 700                    ## puntos nuevos de la maga entre un sonido y el siguiente

static var _vivos: Dictionary = {}        ## puntos que se están aclarando -> cuánto llevan
static var _tierra: int = 0
static var _caminable: PackedByteArray = []
static var mascara: ImageTexture = null

var _pinta: PackedByteArray = []
var _reloj: float = 0.0
var _nuevos: int = TROZO                  ## el primer paso en lo negro ya suena


func _ready() -> void:
	add_to_group("niebla")
	add_to_group("natural_visual")
	var blanco := Image.create(1, 1, false, Image.FORMAT_L8)
	blanco.fill(Color.WHITE)
	texture = ImageTexture.create_from_image(blanco)
	centered = false
	z_index = 200                         # sobre todo lo del mundo; el HUD va en su capa
	var mapa: Rect2 = ZoneExpansionManager.map_rect()
	position = mapa.position - Vector2(4096, 4096)
	scale = mapa.size + Vector2(8192, 8192)
	var m := ShaderMaterial.new()
	m.shader = load("res://art/shaders/niebla.gdshader")
	m.set_shader_parameter("origen", mapa.position)
	m.set_shader_parameter("tam", mapa.size)
	material = m
	_mapa_de_pasos()
	ZoneExpansionManager.natural_level_changed.connect(func(_n): _ver_patio())
	_ver_patio()
	IslaManager.cambio.connect(repintar)
	repintar()
	m.set_shader_parameter("mascara", mascara)


## El patio que ya es de la tienda se ve entero, con un poco de alrededor.
func _ver_patio() -> void:
	var r: Rect2 = ZoneExpansionManager.natural_rect(ZoneExpansionManager.natural_level).grow(300.0)
	var a: Vector2i = punto(r.position)
	var b: Vector2i = punto(r.end)
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			_descubrir(Vector2i(x, y))


# ── qué se ha visto ─────────────────────────────────────────────────────

static func punto(pos: Vector2) -> Vector2i:
	return Vector2i(((pos - ZoneExpansionManager.map_rect().position) / LADO).floor())


static func a_mundo(p: Vector2i) -> Vector2:
	return ZoneExpansionManager.map_rect().position + (Vector2(p) + Vector2(0.5, 0.5)) * LADO


static func _dentro(p: Vector2i) -> bool:
	return p.x >= 0 and p.y >= 0 and p.x < COLS and p.y < FILAS


static func _visto(p: Vector2i) -> bool:
	return not _dentro(p) or IslaManager.niebla.size() == COLS * FILAS and IslaManager.niebla[p.y * COLS + p.x] > 0


static func visto(pos: Vector2) -> bool:
	return _visto(punto(pos))


static func _descubrir(p: Vector2i) -> int:
	if _visto(p):
		return 0
	if IslaManager.niebla.size() != COLS * FILAS:
		IslaManager.niebla.resize(COLS * FILAS)
	IslaManager.niebla[p.y * COLS + p.x] = 1
	_vivos[p.y * COLS + p.x] = 0.0
	return 1


## Descubre un círculo. Devuelve cuántos puntos eran nuevos.
static func revelar(pos: Vector2, radio: float) -> int:
	var c: Vector2i = punto(pos)
	var r: int = ceili(radio)
	var n: int = 0
	for y in range(-r, r + 1):
		for x in range(-r, r + 1):
			if x * x + y * y <= radio * radio:
				n += _descubrir(c + Vector2i(x, y))
	return n


## Cuánta tierra se conoce, de 0 a 1.
static func explorado() -> float:
	var n: int = 0
	if IslaManager.niebla.size() == _caminable.size():
		for i in _caminable.size():
			n += int(_caminable[i] > 0 and IslaManager.niebla[i] > 0)
	return float(n) / maxi(1, _tierra)


static func _mapa_de_pasos() -> void:
	if not _caminable.is_empty():
		return
	_caminable.resize(COLS * FILAS)
	for y in FILAS:
		for x in COLS:
			var c := Vector2i(x, y) * 2
			if Isla._firme(c) or Isla._firme(c + Vector2i.ONE):
				_caminable[y * COLS + x] = 1
				_tierra += 1


## Lo negro más cercano a lo que se puede ir andando desde `pos`; Vector2.INF si no queda nada.
static func frontera(pos: Vector2) -> Vector2:
	var cola: Array[Vector2i] = [punto(pos)]
	var hecho: Dictionary = {cola[0]: true}
	var i: int = 0
	while i < cola.size():
		var p: Vector2i = cola[i]
		i += 1
		if not _visto(p):
			for d in [Vector2i.ZERO, Vector2i.ONE, Vector2i.RIGHT, Vector2i.DOWN]:
				if Isla._firme(p * 2 + d):
					return Isla.a_mundo(Vector2(p * 2 + d) + Vector2(0.5, 0.5))
		for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var q: Vector2i = p + d
			if _dentro(q) and not hecho.has(q) and _caminable[q.y * COLS + q.x] > 0:
				hecho[q] = true
				cola.append(q)
	return Vector2.INF


# ── guardar: un bit por punto, comprimido ───────────────────────────────

static func empaquetar(v: PackedByteArray) -> String:
	if v.size() != COLS * FILAS:
		return ""
	var b := PackedByteArray()
	b.resize(ceili(v.size() / 8.0))
	for i in v.size():
		if v[i] > 0:
			b[i >> 3] |= 1 << (i & 7)
	return Marshalls.raw_to_base64(b.compress(FileAccess.COMPRESSION_DEFLATE))


static func desempaquetar(t: String) -> PackedByteArray:
	var v := PackedByteArray()
	if t == "":
		return v
	var b: PackedByteArray = Marshalls.base64_to_raw(t).decompress(ceili(COLS * FILAS / 8.0), FileAccess.COMPRESSION_DEFLATE)
	if b.size() != ceili(COLS * FILAS / 8.0):
		return v
	v.resize(COLS * FILAS)
	for i in v.size():
		v[i] = (b[i >> 3] >> (i & 7)) & 1
	return v


# ── pintar ──────────────────────────────────────────────────────────────

## Todo de golpe, sin aclarar poco a poco: al cargar partida.
func repintar() -> void:
	_pinta.resize(COLS * FILAS)
	var hay: bool = IslaManager.niebla.size() == COLS * FILAS
	for i in _pinta.size():
		_pinta[i] = int(minf(_vivos.get(i, 1.0), 1.0) * 255.0) if hay and IslaManager.niebla[i] > 0 else 0
	_subir()


func _subir() -> void:
	var img := Image.create_from_data(COLS, FILAS, false, Image.FORMAT_L8, _pinta)
	if mascara == null:
		mascara = ImageTexture.create_from_image(img)
	else:
		mascara.update(img)


func _process(delta: float) -> void:
	_reloj -= delta
	if _reloj <= 0.0:
		_reloj = 0.2
		_mirar()
	if _vivos.is_empty():
		return
	for i in _vivos.keys():
		_vivos[i] += delta * 2.2
		_pinta[i] = int(minf(_vivos[i], 1.0) * 255.0)
		if _vivos[i] >= 1.0:
			_vivos.erase(i)
	_subir()


func _mirar() -> void:
	var mapa: Rect2 = ZoneExpansionManager.map_rect()
	for g in ["protagonist", "workers"]:
		for n in get_tree().get_nodes_in_group(g):
			if is_instance_valid(n) and mapa.has_point(n.global_position):
				var n_vistos: int = revelar(n.global_position, OJOS_MAGA if g == "protagonist" else OJOS_AYUDANTE)
				if g == "protagonist" and n_vistos > 0:
					_nuevos += n_vistos
					if _nuevos >= TROZO:
						_nuevos = 0
						AudioManager.play_named(&"claro", 0.05)


## Un clic en lo negro manda allí a la maga.
func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or not is_visible_in_tree():
		return
	var donde: Vector2 = get_global_mouse_position()
	if visto(donde):
		return
	get_viewport().set_input_as_handled()
	var maga := get_tree().get_first_node_in_group("protagonist") as ProtagonistAI
	if maga != null and not TutorialManager.active and not maga._in_build_mode():
		maga.explorar(Isla.a_tierra(donde))
