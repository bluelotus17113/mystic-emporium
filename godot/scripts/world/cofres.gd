class_name Cofres
extends Node2D
## Cofres repartidos por las tierras nuevas de la isla. Siempre los mismos y en el mismo
## sitio; se abren con un clic o al pasar la maga por al lado, una sola vez.

const CUANTOS: int = 24
const HUECO: float = 1700.0

static var sitios: Array[Vector2] = []
var _dibujos: Dictionary = {}   ## número -> Sprite2D
var _reloj: float = 0.0


func _ready() -> void:
	add_to_group("cofres")
	add_to_group("natural_visual")
	_repartir()
	await get_tree().process_frame
	_montar()
	IslaManager.cambio.connect(_montar)


static func _repartir() -> void:
	if not sitios.is_empty():
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261230
	var tam := Vector2i(IslaDatos.FILAS[0].length(), IslaDatos.FILAS.size())
	for i in 20000:
		if sitios.size() >= CUANTOS:
			return
		var c := Vector2i(rng.randi_range(4, tam.x - 5), rng.randi_range(4, tam.y - 5))
		if IslaDatos.VIEJA.grow(8).has_point(c) or Isla._letra(c) == Isla.SENDA:
			continue
		var p: Vector2 = Isla.a_mundo(Vector2(c) + Vector2(0.5, 0.5))
		if sitios.any(func(q): return q.distance_to(p) < HUECO):
			continue
		var libre: bool = true
		for y in range(-1, 2):
			for x in range(-1, 2):
				libre = libre and Isla._firme(c + Vector2i(x, y))
		if libre:
			sitios.append(p)


func _montar() -> void:
	var padre: Node = get_tree().get_first_node_in_group("world_container")
	for i in sitios.size():
		if i in IslaManager.cofres:
			if _dibujos.has(i):
				_dibujos[i].queue_free()
				_dibujos.erase(i)
		elif not _dibujos.has(i):
			var s := Sprite2D.new()
			s.texture = load("res://art/sprites/environment/chest.png")
			s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			s.scale = Vector2(2, 2)
			s.offset.y = -s.texture.get_height() * 0.5 + 4
			s.add_to_group("natural_visual")
			s.add_to_group(SunShadows.GRUPO)
			padre.add_child(s)
			s.global_position = sitios[i]
			s.visible = visible
			_dibujos[i] = s


func abrir(i: int) -> void:
	var trae: String = IslaManager.abrir_cofre(i, sitios[i])
	if trae == "":
		return
	AudioManager.play_named(&"cofre")
	VFXManager.play(VFXManager.FX.CRAFT_DONE, sitios[i])
	NotificationManager.post("Un cofre: %s." % trae, NotificationManager.Kind.REWARD)


func _process(delta: float) -> void:
	_reloj -= delta
	if _reloj > 0.0:
		return
	_reloj = 0.3
	var maga := get_tree().get_first_node_in_group("protagonist") as Node2D
	if maga == null:
		return
	for i in _dibujos.keys():
		if maga.global_position.distance_to(sitios[i]) < 90.0:
			abrir(i)


func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) \
			or not is_visible_in_tree() or BuildManager.is_active():
		return
	for i in _dibujos.keys():
		var s: Sprite2D = _dibujos[i]
		if Niebla.visto(sitios[i]) and s.get_rect().grow(4.0).has_point(s.to_local(get_global_mouse_position())):
			get_viewport().set_input_as_handled()
			abrir(i)
			return
