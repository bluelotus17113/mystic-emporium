class_name ActorVN
extends Control
## Un personaje en grande: dos hojas, el cuerpo (3 vaivenes del pelo por 3 poses) y la
## cara (6 gestos por 4 filas: quieta, habla, parpadea y las dos cosas).

const PUNTO: float = 3.0
const TAM := Vector2(260, 308)

var gesto: int = 0
var pose: int = 0
var bajada: float = 0.0       ## lo que le falta por asomar
var _lado: Vector2
var _cuerpo: AtlasTexture
var _cara: AtlasTexture
var _parpadeo: float = randf_range(1.5, 3.0)


func _init(dibujos: String, cara: Rect2) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lado = cara.size
	_cuerpo = _trozo(dibujos + "cuerpo.png", Rect2(Vector2.ZERO, TAM))
	_cara = _trozo(dibujos + "cara.png", cara)


func vestir(dibujos: String) -> void:
	_cuerpo.atlas = load(dibujos + "cuerpo.png")
	_cara.atlas = load(dibujos + "cara.png")


func _trozo(hoja: String, r: Rect2) -> AtlasTexture:
	var a := AtlasTexture.new()
	a.atlas = load(hoja)
	a.region = Rect2(Vector2.ZERO, r.size)
	var t := TextureRect.new()
	t.texture = a
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.position = r.position * PUNTO
	t.size = r.size * PUNTO
	add_child(t)
	return a


## Al cambiar de gesto o de pose da un saltito.
func poner(g: int, p: int, salta: bool) -> void:
	if salta and (g != gesto or p != pose):
		bajada = -12.0
		create_tween().tween_property(self, "bajada", 0.0, 0.3).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	gesto = g
	pose = p


func mover(delta: float, t: float, habla: bool, sitio: Vector2) -> void:
	_parpadeo -= delta
	if _parpadeo < -0.13:
		_parpadeo = randf_range(1.8, 4.5)
	var fila: int = int(habla and int(t * 9.0) % 2 == 0) + 2 * int(_parpadeo < 0.0)
	_cara.region.position = Vector2(gesto, fila) * _lado
	# El pelo va y viene; la respiración, medio compás después.
	_cuerpo.region.position = Vector2(1.0 + roundf(sin(t * 1.7)), pose) * TAM
	position = (sitio / PUNTO).round() * PUNTO + Vector2(0, PUNTO * roundf(bajada / PUNTO + 0.5 + 0.5 * sin(t * 1.7 - 0.8)))
