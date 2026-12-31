class_name SalaRecepcion
extends Sala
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


func _ready() -> void:
	y_sort_enabled = true
	add_to_group("recepcion_visual")
	RecepcionManager.cambio.connect(_montar)
	_montar()


func _montar() -> void:
	_vaciar()
	var n: int = RecepcionManager.nivel()
	if n > 1:
		_suelo(load("res://art/sprites/tiles/sala_suelo_%d.png" % n), Vector2(-752, -128))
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
	_luz(_llamas, 1.1, Vector2(0, 2), 0.3, 0.65)
	_retirar()


func _process(delta: float) -> void:
	super(delta)
	_t += delta
	if _llamas != null:
		_llamas.frame = int(_t * 8.0) % 6
