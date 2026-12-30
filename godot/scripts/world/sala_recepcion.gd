class_name SalaRecepcion
extends Node2D
## Lo que la recepción trae puesto: suelo, mostrador, alfombras, estantes, chimenea y
## butacas, en tres versiones según la reputación (RecepcionManager.nivel). Los dibujos
## salen de tools/objetos/sala.py. Los muebles de quien juega mandan: si pone algo
## donde hay una pieza, la pieza se retira.

const ARTE := "res://art/sprites/environment/sala_%s_%d.png"
const FUEGO := Vector2(82, -108)
const BUTACAS: Array[Vector2] = [Vector2(46, -34), Vector2(118, -34)]
const ESTANTE := Vector2(-212, -112)
## Estantes de cada aspecto: uno más a cada paso, contra la pared del fondo.
const ESTANTES: Array = [[Vector2(-212, -112)], [Vector2(-212, -112), Vector2(-388, -112)],
	[Vector2(-212, -112), Vector2(-388, -112), Vector2(-690, -112)]]

var _llamas: Sprite2D
var _t: float = 0.0
var _acum: float = 0.0
var _retirables: Array = []   ## [nodo, celdas que ocupa]


func _ready() -> void:
	y_sort_enabled = true
	add_to_group("recepcion_visual")
	RecepcionManager.cambio.connect(_montar)
	_montar()


func _montar() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	_retirables.clear()
	var n: int = RecepcionManager.nivel()
	if n > 1:
		var suelo := _pieza(load("res://art/sprites/tiles/sala_suelo_%d.png" % n), Vector2(-752, -128), 0, -9)
		suelo.centered = false
		suelo.offset = Vector2.ZERO
	_pieza(load(ARTE % ["alfombra", n]), Vector2(-300, -20), 54, -8)
	_pieza(load(ARTE % ["redonda", n]), Vector2(82, -14), 40, -8)
	_pieza(load(ARTE % ["mostrador", n]), Vector2(-300, 58), 42)
	for p in ESTANTES[n - 1]:
		_retirable(_pieza(load(ARTE % ["estante", n]), p, 48), 34)
	for p in BUTACAS:
		_retirable(_pieza(load("res://art/sprites/environment/decoration_cozy_armchair.png"), p, 28), 24, 40)
	_llamas = _pieza(load(ARTE % ["chimenea", n]), FUEGO, 56)
	_llamas.hframes = 6
	_retirable(_llamas, 46)
	var luz: Node2D = preload("res://scripts/environment/warm_light.gd").new()
	luz.glow_scale = 1.1
	luz.glow_offset = Vector2(0, 2)
	luz.base_glow = 0.3
	luz.night_glow = 0.65
	_llamas.add_child(luz)
	luz.remove_from_group("warm_spot")   # los ayudantes descansan en su sitio, no aquí
	_retirar()


## `pies`: fila del dibujo que toca el suelo en `pos`; así ordena por Y con la gente.
func _pieza(t: Texture2D, pos: Vector2, pies: int, z: int = 0) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = t
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.scale = Vector2(2, 2)
	s.position = pos
	s.offset = Vector2(0, t.get_height() * 0.5 - pies)
	s.z_index = z
	add_child(s)
	return s


func _retirable(s: Sprite2D, medio_ancho: float, alto: float = 84.0) -> void:
	var r := Rect2(s.position + Vector2(-medio_ancho, -alto), Vector2(medio_ancho * 2.0, alto - 2.0))
	var celdas: Array[Vector2i] = []
	var a: Vector2i = GridManager.world_to_grid(r.position)
	var b: Vector2i = GridManager.world_to_grid(r.end)
	for x in range(a.x, b.x + 1):
		for y in range(a.y, b.y + 1):
			celdas.append(Vector2i(x, y))
	_retirables.append([s, celdas])


func _retirar() -> void:
	for p in _retirables:
		p[0].visible = not p[1].any(GridManager.is_cell_occupied)


func _process(delta: float) -> void:
	_t += delta
	if _llamas != null:
		_llamas.frame = int(_t * 8.0) % 6
	_acum += delta
	if _acum >= 0.5:
		_acum = 0.0
		_retirar()
