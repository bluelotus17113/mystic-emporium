class_name EstudioFx
extends OficioFx
## La biblioteca mientras se estudia: los libros salen del estante y dan vueltas, más
## cuanto más cerca está el hallazgo, y encima lo que se va a aprender.

const TAPAS: Array = ["b83f62", "4fa4b8", "5a9a58", "d9a441"]

var _lib: ResearchStation


func _init(lib: ResearchStation) -> void:
	super(null)
	_lib = lib
	alto = 56.0


func _process(delta: float) -> void:
	visible = _lib.estudiando()
	_t += delta
	_acum += delta
	if visible and _acum >= PASO:
		_acum = 0.0
		queue_redraw()


static func que_da(r: ResearchData) -> Texture2D:
	if r.recipe_to_unlock != null and r.recipe_to_unlock.output_item != null:
		return r.recipe_to_unlock.output_item.en_mundo()
	return r.buildable_to_unlock.icon if r.buildable_to_unlock != null else null


func _draw() -> void:
	var r: ResearchData = ResearchManager.get_active()
	if r == null:
		return
	var hecho: float = ResearchManager.get_active_progress_percent()
	var c: Color = color_de(r.recipe_to_unlock.output_item if r.recipe_to_unlock != null else null)
	for i in 6:   # motas que suben desde los estantes
		var k: float = fposmod(_t * 0.3 + i * 0.29, 1.0)
		_luz(sin(i * 2.4 + _t * 0.6) * 34.0, 30.0 - k * 70.0, Color(c.lightened(0.45), _viva(k)))
	var n: int = 1 + int(hecho * 3.99)
	for i in n:
		_un_libro(_t * 0.8 + i * TAU / n, Color(TAPAS[i]))
	if Cartel.es_de(_lib):
		return
	var y: float = -alto - 46.0
	var icono: Texture2D = que_da(r)
	if icono != null:
		var t: Vector2 = icono.get_size() * (2.0 if icono.get_height() <= 16 else 1.0)
		draw_texture_rect(icono, Rect2(Vector2(-t.x * 0.5, y + 30.0 - t.y + roundf(sin(_t * 2.0))), t), false)
	draw_rect(Rect2(-22, y + 30, 44, 8), BORDE)
	draw_rect(Rect2(-20, y + 32, roundf(20.0 * hecho) * 2.0, 4), UIPalette.ARCANE)


## Abierto y aleteando, en corro por delante del estante.
func _un_libro(a: float, tapa: Color) -> void:
	var x: float = cos(a) * 46.0
	var y: float = -22.0 + sin(a) * 14.0
	var bate: float = roundf(1.0 + sin(_t * 6.0 + a))
	for lado in [-1.0, 1.0]:
		var ix: float = x - (5.0 * P if lado < 0.0 else 0.0)
		_punto(ix - P, y - bate * P - P, BORDE, 7, 6)
	for lado in [-1.0, 1.0]:
		var ix: float = x - (5.0 * P if lado < 0.0 else 0.0)
		_punto(ix, y - bate * P, tapa, 5, 4)
		_punto(ix + (P if lado < 0.0 else 0.0), y - bate * P, Color("f6e4c0"), 4, 3)
	_punto(x, y - bate * P + P, BORDE, 1, 3)
