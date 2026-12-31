class_name Sala
extends Node2D
## Una sala que trae cosas puestas y cambia de aspecto. Los muebles de quien juega
## mandan: si pone algo donde hay una pieza retirable, la pieza se quita.

var _acum: float = 0.0
var _retirables: Array = []   ## [nodo, celdas que ocupa]


func _vaciar() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	_retirables.clear()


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


func _suelo(t: Texture2D, esquina: Vector2) -> void:
	var s := _pieza(t, esquina, 0, -9)
	s.centered = false
	s.offset = Vector2.ZERO


func _luz(en: Node2D, tam: float, sitio: Vector2, dia: float, noche: float, color := Color(1, 0.82, 0.5)) -> void:
	var luz: Node2D = preload("res://scripts/environment/warm_light.gd").new()
	luz.glow_scale = tam
	luz.glow_offset = sitio
	luz.base_glow = dia
	luz.night_glow = noche
	luz.glow_color = color
	en.add_child(luz)
	luz.remove_from_group("warm_spot")   # los ayudantes descansan en su sitio, no aquí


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
	_acum += delta
	if _acum >= 0.5:
		_acum = 0.0
		_retirar()
