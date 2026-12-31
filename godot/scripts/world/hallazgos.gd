class_name Hallazgos
extends Node2D
## Los ocho sitios escondidos de la isla. Se encuentran con un clic; mientras nadie
## los haya visto sueltan algún destello.

var _sitios: Dictionary = {}   ## id -> Sprite2D
var _reloj: float = 0.0


func _ready() -> void:
	add_to_group(_grupo())
	add_to_group("natural_visual")
	await get_tree().process_frame
	_poner()


## Pone los de la lista que falten.
func _poner() -> void:
	var padre: Node = get_tree().get_first_node_in_group("world_container")
	for h in _lista():
		if h.id in _sitios:
			continue
		var s := Sprite2D.new()
		s.texture = load("res://art/sprites/environment/%s.png" % _dibujo(h.id))
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.scale = Vector2(2, 2)
		s.offset.y = -s.texture.get_height() * 0.5 + 4
		s.add_to_group("natural_visual")
		padre.add_child(s)
		s.global_position = sitio(h)
		s.visible = is_visible_in_tree()
		SolidBase.attach(s, Vector2(s.texture.get_width() * 1.3, 14.0), Vector2(0, -2))
		_sitios[h.id] = s


# Lo que cambia en Lugares, que se comporta igual con otra lista.
func _grupo() -> StringName:
	return &"hallazgos"


func _lista() -> Array:
	return IslaManager.HALLAZGOS


func _dibujo(id: StringName) -> String:
	return "secreto_%s" % id


func _tocado(id: StringName) -> bool:
	return id in IslaManager.hallados


static func sitio(h: Dictionary) -> Vector2:
	return Isla.a_mundo(h.celda + Vector2(IslaDatos.VIEJA.position))


func _process(delta: float) -> void:
	_reloj -= delta
	if _reloj > 0.0 or not is_visible_in_tree():
		return
	_reloj = 1.6
	for id in _sitios:
		if not _tocado(id) and Niebla.visto(_sitios[id].global_position):
			_destello(_sitios[id])


func _destello(s: Sprite2D) -> void:
	var d := Polygon2D.new()
	d.polygon = PackedVector2Array([Vector2(0, -7), Vector2(1.5, -1.5), Vector2(7, 0), Vector2(1.5, 1.5),
		Vector2(0, 7), Vector2(-1.5, 1.5), Vector2(-7, 0), Vector2(-1.5, -1.5)])
	d.color = Color(1.0, 0.97, 0.8, 0.0)
	d.z_index = 3
	add_child(d)
	var alto: float = s.texture.get_height() * 2.0
	d.global_position = s.global_position + Vector2(randf_range(-0.4, 0.4) * alto, -randf_range(0.2, 0.9) * alto)
	var tw := d.create_tween()
	tw.tween_property(d, "color:a", 1.0, 0.25)
	tw.tween_property(d, "color:a", 0.0, 0.5)
	tw.tween_callback(d.queue_free)


## El hallazgo que hay bajo ese punto, o &"".
func bajo(p: Vector2) -> StringName:
	for id in _sitios:
		var s: Sprite2D = _sitios[id]
		if s.get_rect().has_point(s.to_local(p)):
			return id
	return &""


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT) \
			or not is_visible_in_tree() or BuildManager.is_active() \
			or BuildManager.is_move_active() or BuildManager.is_rotate_active() \
			or BuildManager.is_demolish_active() or BuildManager.is_copy_active():
		return
	var id: StringName = bajo(get_global_mouse_position())
	if id != &"":
		get_viewport().set_input_as_handled()
		tocar(id)


func tocar(id: StringName) -> void:
	var h: Dictionary = IslaManager.hallazgo(id)
	var lineas: Array = [h.texto]
	if IslaManager.encontrar(id):
		lineas.append(IslaManager.premio(h))
		AudioManager.play_named(&"hallazgo")
		VFXManager.play(VFXManager.FX.CRAFT_DONE, _sitios[id].global_position)
		if IslaManager.hallados.size() == IslaManager.HALLAZGOS.size():
			lineas.append("Ya no le quedan secretos a la isla: las expediciones traen una cuarta parte más.")
	Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), h.nombre, lineas)
