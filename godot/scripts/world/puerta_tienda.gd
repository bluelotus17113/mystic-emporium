class_name PuertaTienda
extends Sprite2D
## Puerta de la recepción. El fondo tiene ahí un hueco de verdad: con las hojas
## abiertas se ve la acera de la villa y a quien está a punto de entrar.
## El sprite (4 fotogramas) lo saca tools/tiles/paredes.py junto con el hueco.

const UMBRAL := Vector2(-300, -138)   ## por encima de esta línea se está en la calle
const ACERA: float = -226.0           ## por donde se anda pegado a la fachada
const ABRIR: float = 0.28             ## segundos de cerrada a abierta

var _t: float = 0.0        ## 0 cerrada, 1 abierta
var _pide: float = 0.0     ## tiempo que le queda antes de cerrarse sola


func _ready() -> void:
	add_to_group("puerta_tienda")
	hframes = 4


## La llama cada fotograma quien quiere pasar. Devuelve true cuando ya se puede.
func pasar(entrando: bool) -> bool:
	if _pide <= 0.0 and _t <= 0.0 and entrando:
		AudioManager.play_named(&"doorbell", 0.04)
	_pide = 0.45
	return _t >= 1.0


func _process(delta: float) -> void:
	_pide -= delta
	var antes: float = _t
	_t = move_toward(_t, 1.0 if _pide > 0.0 else 0.0, delta / ABRIR)
	if _t != antes:
		frame = roundi(_t * 3.0)
		queue_redraw()


## La claridad de la calle que se cuela por el suelo mientras está abierta.
func _draw() -> void:
	if _t <= 0.0:
		return
	var luz: float = 0.30 * _t * (1.0 - 0.8 * CalendarManager.get_darkness())
	var c := Color(1.0, 0.95, 0.78, luz)
	var n := Color(c, 0.0)
	draw_polygon(PackedVector2Array([Vector2(-14, 19), Vector2(14, 19), Vector2(22, 46), Vector2(-22, 46)]),
			PackedColorArray([c, c, n, n]))
