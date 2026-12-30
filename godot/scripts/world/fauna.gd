class_name Fauna
extends Node2D
## Las criaturas de la isla: unas pocas alrededor de lo que se mira, cada una en su
## tierra. No hacen nada más que estar. La primera vez que se ve una, va al álbum.

## Por letra de la isla: su dibujo (fauna_*.png), cómo se llama y qué se cuenta de ella.
const ESPECIES: Dictionary = {
	46: {"id": &"conejo", "nombre": "Conejo de trébol", "donde": "La pradera", "sombra": 18.0, "paso": 70.0,
		"texto": "Escucha los secretos con una oreja y los olvida con la otra."},
	98: {"id": &"ciervo", "nombre": "Ciervo del bosque viejo", "donde": "Bosque viejo", "sombra": 30.0, "paso": 60.0,
		"texto": "Cada otoño deja las astas en el mismo sitio. Nadie sabe quién se las lleva."},
	110: {"id": &"zorro", "nombre": "Zorro de la nieve", "donde": "Cordillera", "sombra": 28.0, "paso": 72.0,
		"texto": "Solo se le ve cuando se mueve. Por eso se queda quieto si le miras."},
	99: {"id": &"rana", "nombre": "Rana puntual", "donde": "Ciénaga", "sombra": 20.0, "paso": 46.0,
		"texto": "Croa a las horas en punto. A las medias, carraspea."},
	100: {"id": &"lagarto", "nombre": "Lagarto de sol", "donde": "Dunas", "sombra": 30.0, "paso": 64.0,
		"texto": "Guarda en la cresta el calor del día y duerme abrazado a ella."},
	111: {"id": &"erizo", "nombre": "Erizo de hojarasca", "donde": "Arboleda dorada", "sombra": 22.0, "paso": 34.0,
		"texto": "Lleva siempre una hoja clavada. Cree que es un sombrero."},
	118: {"id": &"salamandra", "nombre": "Salamandra de ascua", "donde": "Tierras de ceniza", "sombra": 28.0, "paso": 40.0,
		"texto": "Sus manchas brillan más cuando está contenta. Aquí brillan mucho."},
}
const CUANTAS: int = 5
const SUSTO: float = 105.0      ## si la maga se acerca más, se aparta
const VERLA: float = 1.5        ## lo que hay que tenerla a la vista para apuntarla

var _todas: Array[Sprite2D] = []
var _reloj: float = 1.0


static func especie(id: StringName) -> Dictionary:
	for l in ESPECIES:
		if ESPECIES[l].id == id:
			return ESPECIES[l]
	return {}


func _ready() -> void:
	add_to_group("fauna")
	add_to_group("natural_visual")


func _vista() -> Rect2:
	return get_viewport().get_canvas_transform().affine_inverse() * get_viewport_rect()


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		for s in _todas:
			s.queue_free()
		_todas.clear()
		return
	var vista: Rect2 = _vista()
	_reloj -= delta
	if _reloj <= 0.0:
		_reloj = 0.8
		if _todas.size() < CUANTAS:
			_buscar_sitio(vista)
	var maga := get_tree().get_first_node_in_group("protagonist") as Node2D
	for s in _todas.duplicate():
		if vista.grow(420.0).has_point(s.global_position):
			_vivir(s, delta, vista, maga)
		else:
			_todas.erase(s)
			s.queue_free()


## Prueba unos puntos al azar en lo que se ve y su borde; si alguno vale, nace ahí.
func _buscar_sitio(vista: Rect2) -> void:
	var zona: Rect2 = vista.grow(160.0)
	for i in 12:
		var p: Vector2 = zona.position + Vector2(randf(), randf()) * zona.size
		if _vale(p, Isla.letra(p)) and not _todas.any(func(s): return s.global_position.distance_to(p) < 260.0):
			soltar(p)
			return


## Tierra de su bioma, ya descubierta, fuera del patio de la tienda y sin una casa encima.
func _vale(p: Vector2, letra: int) -> bool:
	if not ESPECIES.has(letra) or not Niebla.visto(p) \
			or ZoneExpansionManager.natural_rect(ZoneExpansionManager.natural_level).grow(60.0).has_point(p) \
			or IslaManager.LUGARES.any(func(l): return Hallazgos.sitio(l).distance_to(p) < 80.0):
		return false
	return [Vector2(26, 0), Vector2(-26, 0), Vector2(0, 20), Vector2(0, -20)].all(func(d): return Isla.letra(p + d) == letra)


func soltar(p: Vector2) -> Sprite2D:
	var letra: int = Isla.letra(p)
	var s := Sprite2D.new()
	s.texture = load("res://art/sprites/characters/fauna_%s.png" % ESPECIES[letra].id)
	s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	s.hframes = 4
	s.vframes = 2
	s.offset.y = -26.0
	s.flip_h = randf() < 0.5
	s.modulate.a = 0.0
	s.set_meta(&"letra", letra)
	s.set_meta(&"meta", p)
	s.set_meta(&"espera", randf_range(1.0, 5.0))
	s.set_meta(&"t", randf() * 4.0)
	s.set_meta(&"vista", 0.0)
	s.set_meta(&"huye", false)
	get_tree().get_first_node_in_group("world_container").add_child(s)
	s.global_position = p
	CharShadow.attach(s, ESPECIES[letra].sombra)
	s.create_tween().tween_property(s, "modulate:a", 1.0, 0.6)
	_todas.append(s)
	return s


func _vivir(s: Sprite2D, delta: float, vista: Rect2, maga: Node2D) -> void:
	var e: Dictionary = ESPECIES[s.get_meta(&"letra")]
	var t: float = s.get_meta(&"t") + delta
	s.set_meta(&"t", t)
	if maga != null and not s.get_meta(&"huye") and s.global_position.distance_to(maga.global_position) < SUSTO:
		apartar(s, maga.global_position)
	var meta: Vector2 = s.get_meta(&"meta")
	if s.global_position.distance_to(meta) > 3.0:
		var prisa: float = 2.4 if s.get_meta(&"huye") else 1.0
		s.global_position = s.global_position.move_toward(meta, e.paso * prisa * delta)
		if absf(meta.x - s.global_position.x) > 2.0:
			s.flip_h = meta.x < s.global_position.x
		s.frame = 4 + int(t * 7.0 * prisa) % 4
	else:
		s.set_meta(&"huye", false)
		# Casi siempre mira; de vez en cuando baja a comer.
		s.frame = int(t * 1.6) % 2 + (2 if fmod(t, 9.0) > 5.5 else 0)
		s.set_meta(&"espera", s.get_meta(&"espera") - delta)
		if s.get_meta(&"espera") <= 0.0:
			s.set_meta(&"espera", randf_range(2.5, 8.0))
			_ir(s, Vector2.from_angle(randf() * TAU) * randf_range(50.0, 150.0))
	if e.id not in IslaManager.criaturas and vista.grow(-40.0).has_point(s.global_position):
		s.set_meta(&"vista", s.get_meta(&"vista") + delta)
		if s.get_meta(&"vista") >= VERLA:
			IslaManager.apuntar_criatura(e.id)


## Camina hacia allá si todo el trecho es de su tierra.
func _ir(s: Sprite2D, paso: Vector2) -> bool:
	for k in [0.25, 0.5, 0.75, 1.0]:
		if not _vale(s.global_position + paso * k, s.get_meta(&"letra")):
			return false
	s.set_meta(&"meta", s.global_position + paso)
	return true


func apartar(s: Sprite2D, de: Vector2) -> void:
	var lejos: Vector2 = (s.global_position - de).normalized() * 170.0
	for giro in [0.0, 0.7, -0.7, 1.4, -1.4]:
		if _ir(s, lejos.rotated(giro)):
			s.set_meta(&"huye", true)
			return


func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) \
			or not is_visible_in_tree() or BuildManager.is_active():
		return
	var p: Vector2 = get_global_mouse_position()
	for s in _todas:
		if Rect2(-26, -48, 52, 54).has_point(p - s.global_position):
			get_viewport().set_input_as_handled()
			IslaManager.apuntar_criatura(ESPECIES[s.get_meta(&"letra")].id)
			var tw := s.create_tween()   # un saltito, y se aparta
			tw.tween_property(s, "offset:y", -40.0, 0.12).set_ease(Tween.EASE_OUT)
			tw.tween_property(s, "offset:y", -26.0, 0.14).set_ease(Tween.EASE_IN)
			tw.tween_callback(apartar.bind(s, p))
			return
