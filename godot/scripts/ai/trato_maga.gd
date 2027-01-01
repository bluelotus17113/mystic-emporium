class_name TratoMaga
extends Node
## La maga con los suyos: saluda por el nombre, celebra al que sube de nivel y le echa una
## manta al que se queda frito. Cuelga de la maga, y cada uno se acuerda (VidaSocial).

const CERCA: float = 90.0
const SALUDO_CADA: float = 240.0   ## segundos entre saludos al mismo
const MANTA_CADA: float = 90.0

var _maga: Node2D
var _scan: float = 2.0
var _saludos: Dictionary = {}      ## id del ayudante -> cuánto falta para volver a saludarle
var _manta: float = 0.0
var _va_a: WorkerBase = null       ## a quién le lleva la manta


func _ready() -> void:
	_maga = get_parent()
	add_to_group("trato_maga")


func _process(delta: float) -> void:
	_manta -= delta
	_scan -= delta
	if _scan > 0.0:
		return
	_scan = 0.5
	for k in _saludos.keys():
		_saludos[k] -= 0.5
		if _saludos[k] <= 0.0:
			_saludos.erase(k)
	if not _maga.con_tiempo() or not Charla.libre(_maga):
		return
	for w in get_tree().get_nodes_in_group("workers"):
		if not _saludos.has(w.get_instance_id()) and w.disponible() \
				and w.global_position.distance_to(_maga.global_position) < CERCA:
			saludar(w)
			return


func saludar(w: WorkerBase) -> void:
	_saludos[w.get_instance_id()] = SALUDO_CADA
	_hablar(w, Charlas.maga_saluda(w))
	w._vida.trato_maga(1)


func subio(w: WorkerBase) -> void:
	if _maga.con_tiempo() and _juntos(w) and Charla.a_la_vista(w):
		_hablar(w, Charlas.maga_felicita(w))
		w._vida.trato_maga(1)


func _hablar(w: WorkerBase, frases: Array) -> void:
	_maga.mirar_a(w.global_position)
	w._face_toward(_maga.global_position)
	w._vida.pararse(Charla.empezar([_maga, w], frases, true).dura())


func _juntos(w: WorkerBase) -> bool:
	return GridManager.get_zone_rect_at(w.global_position).has_point(_maga.global_position) \
			and w.global_position.distance_to(_maga.global_position) < 600.0


## Alguien se ha dormido a la vista. True si va para allá.
func se_durmio(w: WorkerBase) -> bool:
	if _manta > 0.0 or not _maga.con_tiempo() or not _juntos(w) or SiegeManager.is_active():
		return false
	_manta = MANTA_CADA
	_va_a = w
	_maga.pasear_a(w.global_position + Vector2(22, 4), &"manta")
	return true


## Ha llegado a su lado.
func arropar() -> void:
	if is_instance_valid(_va_a) and _va_a.dormido_fuera() and _va_a.global_position.distance_to(_maga.global_position) < 60.0:
		_maga.mirar_a(_va_a.global_position)
		_va_a.arropar()
		_va_a._vida.trato_maga(2)
		_va_a._vida.recordar(&"manta", "cuando la maga me echó una manta", 2)
		Charla.globo(_maga, "Shhh…", -92.0, 2.0)
	_va_a = null
