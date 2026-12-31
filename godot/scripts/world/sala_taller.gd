class_name SalaTaller
extends Sala
## Lo que el taller trae puesto, en tres versiones según lo que se ha fabricado en él:
## polvoriento, con oficio y gran taller. Los dibujos salen de tools/objetos/taller.py.

signal cambio

const ARTE := "res://art/sprites/environment/taller_%s_%d.png"
const ASPECTOS: Array = [
	{"nombre": "Taller polvoriento", "hechas": 0},
	{"nombre": "Taller con oficio", "hechas": 100},
	{"nombre": "Gran taller", "hechas": 2000},
]
const ESTANTES: Array[Vector2] = [Vector2(-1540, -112), Vector2(-1060, -112)]
const LAMPARAS: Array[Vector2] = [Vector2(-1640, 184), Vector2(-990, 184)]
const RINCON := Vector2(-1794, 184)
const APARATO := Vector2(-836, 184)
const CENTRO := Vector2(-1315, 34)

var _nivel: int = 0
var _hechas: int = 0


func _ready() -> void:
	y_sort_enabled = true
	add_to_group("taller_visual")
	_mirar()


static func nivel_de(hechas: int) -> int:
	var n: int = 0
	for a in ASPECTOS:
		n += int(hechas >= a.hechas)
	return n


func nivel() -> int:
	return _nivel


func _mirar() -> void:
	var antes: int = _hechas
	_hechas = StatsManager.get_stat("items_crafted_total")
	var n: int = nivel_de(_hechas)
	if n == _nivel:
		return
	# Al cargar una partida la cuenta salta de golpe: solo se celebra lo ganado aquí.
	var ganado: bool = n > _nivel and _nivel > 0 and _hechas - antes < 50
	_nivel = n
	_montar()
	if ganado:
		NotificationManager.post("El taller crece: %s" % ASPECTOS[n - 1].nombre.to_lower(), NotificationManager.Kind.REWARD)
		VFXManager.play(VFXManager.FX.UPGRADE, CENTRO)
	cambio.emit()


func _montar() -> void:
	_vaciar()
	var n: int = _nivel
	if n > 1:
		_suelo(load("res://art/sprites/tiles/taller_suelo_%d.png" % n), Vector2(-1847, -128))
	var alfombra: Texture2D = load(ARTE % ["alfombra", n])
	_pieza(alfombra, CENTRO, alfombra.get_height() / 2, -8)
	for p in ESTANTES:
		_retirable(_pieza(load(ARTE % ["estante", n]), p, 52), 46)
	_retirable(_pieza(load(ARTE % ["rincon", n]), RINCON, 38), 40, 40)
	var aparato := _pieza(load(ARTE % ["aparato", n]), APARATO, 42)
	_retirable(aparato, 40, 40)
	for p in LAMPARAS:
		var l := _pieza(load(ARTE % ["lampara", n]), p, 38)
		_retirable(l, 16, 28)
		_luz(l, [0.35, 0.6, 0.75][n - 1], Vector2(0, [-13, -28, -22][n - 1]), 0.28, 0.5,
				Color(0.62, 0.85, 1.0) if n == 3 else Color(1, 0.82, 0.5))
	if n == 1:
		var tela: Texture2D = load("res://art/sprites/environment/abandono_telarana.png")
		for q in [[Vector2(-795, -178), true, false], [Vector2(-1816, 164), false, true]]:
			var t := _pieza(tela, q[0], tela.get_height() / 2, -7)
			t.flip_h = q[1]
			t.flip_v = q[2]
	_retirar()


func _process(delta: float) -> void:
	super(delta)
	if _acum == 0.0:
		_mirar()
