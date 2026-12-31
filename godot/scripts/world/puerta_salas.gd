class_name PuertaSalas
extends Node2D
## La puerta entre el taller y la recepción: un hueco en el tabique y una hoja de madera
## que se abre sola cuando alguien va a pasar. `rodear` lleva por ella a quien cambia de
## sala, para que nadie atraviese el muro. El dibujo sale de tools/objetos/taller.py.

const SITIO := Vector2(-770, 34)      ## centro del hueco
const FRENTE: float = 38.0            ## a esa distancia del tabique ya se está en la sala
const DIBUJO := Vector2(-847, -70)
const QUICIO: float = 12.0            ## donde toca el suelo la hoja abierta
const EDIFICIO: float = -1900.0       ## más allá está el patio
const ABRIR: float = 0.26             ## segundos de cerrada a abierta
const DELANTE: Array[Rect2] = [Rect2(-836, 8, 48, 56), Rect2(-752, 8, 48, 56)]   ## ahí no se construye

static var _yo: PuertaSalas = null

var _hoja: Sprite2D
var _t: float = 0.0        ## 0 cerrada, 1 abierta
var _pide: float = 0.0     ## tiempo que le queda antes de cerrarse sola


func _ready() -> void:
	_yo = self
	y_sort_enabled = true
	add_to_group("taller_visual")
	var marco := _dibujo("puerta_salas", DIBUJO, 0.0)
	marco.z_index = -7
	_hoja = _dibujo("puerta_salas_hoja", Vector2(DIBUJO.x, QUICIO), (DIBUJO.y - QUICIO) / 2.0)
	_hoja.hframes = 4
	var area := Area2D.new()
	area.monitoring = false
	area.monitorable = false
	area.position = SITIO
	var forma := CollisionShape2D.new()
	forma.shape = RectangleShape2D.new()
	forma.shape.size = Vector2(76, 104)
	area.add_child(forma)
	add_child(area)
	area.input_event.connect(_clic)
	area.mouse_entered.connect(_encima.bind(true))
	area.mouse_exited.connect(_encima.bind(false))


func _dibujo(cual: String, en: Vector2, sube: float) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load("res://art/sprites/environment/%s.png" % cual)
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.centered = false
	s.scale = Vector2(2, 2)
	s.position = en
	s.offset.y = sube
	add_child(s)
	return s


## Siguiente punto del camino entre dos sitios del edificio: por la puerta si están en
## salas distintas. Con muebles tapándola se pasa en línea recta, como siempre.
static func rodear(desde: Vector2, hacia: Vector2) -> Vector2:
	if minf(desde.x, hacia.x) < EDIFICIO or not is_instance_valid(_yo):
		return hacia
	var lado: float = signf(desde.x - SITIO.x)
	var destino: float = signf(hacia.x - SITIO.x)
	var en_medio: bool = absf(desde.x - SITIO.x) < FRENTE - 4.0
	if lado == destino and (not en_medio or absf(hacia.x - SITIO.x) < FRENTE):
		return hacia
	if _tapada():
		return hacia
	if absf(desde.x - SITIO.x) < 90.0 and absf(desde.y - SITIO.y) < 60.0:
		_yo._pide = 0.4
	if en_medio or absf(desde.y - SITIO.y) < 8.0 and absf(desde.x - SITIO.x) < FRENTE + 8.0:
		return SITIO + Vector2(destino * FRENTE, 0)
	return SITIO + Vector2(lado * FRENTE, 0)


static func _tapada() -> bool:
	for r in DELANTE:
		var c: Vector2i = GridManager.world_to_grid(r.get_center())
		if GridManager.is_cell_occupied(c) and GridManager._occupied[c].get_children().any(func(n): return n is StaticBody2D):
			return true
	return false


func _process(delta: float) -> void:
	_pide -= delta
	var antes: float = _t
	_t = move_toward(_t, 1.0 if _pide > 0.0 else 0.0, delta / ABRIR)
	if _t == antes:
		return
	if antes == 0.0 and is_visible_in_tree():
		AudioManager.play_named(&"puerta", 0.06, -5.0)
	_hoja.frame = roundi(_t * 3.0)


func _encima(si: bool) -> void:
	modulate = Color(1.15, 1.15, 1.15) if si else Color.WHITE
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if si else Input.CURSOR_ARROW)
	var maga: Node2D = get_tree().get_first_node_in_group("protagonist")
	if si and maga != null:
		Cartel.poner(_hoja, 44.0, {"titulo": "Puerta", "detalle": "Pasar a la recepción" if maga.global_position.x < SITIO.x else "Pasar al taller"})
	else:
		Cartel.quitar(_hoja)


func _clic(_v: Node, e: InputEvent, _i: int) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or ZoneDoor.en_obra():
		return
	var maga: Node = get_tree().get_first_node_in_group("protagonist")
	if maga != null:
		maga.cruzar_puerta()
		get_viewport().set_input_as_handled()
