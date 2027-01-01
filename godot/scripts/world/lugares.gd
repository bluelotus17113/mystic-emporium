class_name Lugares
extends Hallazgos
## Los sitios con nombre de la isla. Se apuntan en el mapa en cuanto se ven, y desde
## entonces la maga puede volver a ellos de un salto.

const DELANTE := Vector2(0, 56)   ## dónde aparece la maga respecto al sitio

var _mirar: float = 0.0


func _ready() -> void:
	super()
	SiegeManager.paz.connect(_encender_cima)


func _grupo() -> StringName:
	return &"lugares"


func _lista() -> Array:
	return IslaManager.lugares_abiertos()


func _dibujo(id: StringName) -> String:
	return "lugar_cima_luz" if id == &"cima" and SiegeManager.en_paz() else "lugar_%s" % id


## El farol de la cima, ya con su luz: se ve de lejos.
func _encender_cima() -> void:
	var s: Sprite2D = _sitios.get(&"cima")
	if s == null or s.has_node("Halo"):
		return
	s.texture = load("res://art/sprites/environment/lugar_cima_luz.png")
	var h := Sprite2D.new()
	h.name = "Halo"
	h.texture = load("res://art/sprites/fx/lantern_glow.png")
	h.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	h.position = Vector2(0, -74)
	h.scale = Vector2.ONE * 4.0
	h.modulate = Color(1, 0.85, 0.55, 0.15)
	h.material = CanvasItemMaterial.new()
	h.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	s.add_child(h)


func _tocado(id: StringName) -> bool:
	return id in IslaManager.visitados


## ¿Cae aquí un árbol que taparía alguno?
static func tapa(pos: Vector2) -> bool:
	return IslaManager.LUGARES.any(func(l):
		var d: Vector2 = pos - sitio(l)
		return absf(d.x) < 170.0 and d.y > -110.0 and d.y < 260.0)


func _process(delta: float) -> void:
	super(delta)
	_mirar -= delta
	if _mirar <= 0.0:
		_mirar = 0.5
		if _sitios.size() < _lista().size() and not _sitios.is_empty():
			_poner()
			if SiegeManager.en_paz():
				_encender_cima()
		if _sitios.has(&"cima") and _sitios[&"cima"].has_node("Halo"):
			_sitios[&"cima"].get_node("Halo").modulate.a = 0.12 + 0.3 * CalendarManager.get_darkness()
		IslaManager.apuntar_lugares()


func tocar(id: StringName) -> void:
	var l: Dictionary = IslaManager.lugar(id)
	var escena: StringName = SiegeManager.escena_en(id)
	if escena != &"" and EpisodioOgros.poner_en(get_tree(), escena) != null:
		return
	var reto: Dictionary = SiegeManager.pendiente()
	if reto.get("lugar", &"") == id and reto.has("entrega"):
		var puede: bool = SiegeManager.puede_entregar()
		Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), l.nombre,
			["El farol está hecho. Solo falta colgarlo." if puede else reto.aviso], "Colgar el farol" if puede else "", SiegeManager.entregar if puede else Callable())
		return
	if reto.get("lugar", &"") == id and not SiegeManager.is_active():
		Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), l.nombre, [reto.aviso], "Que vengan", SiegeManager.request_start)
		return
	var conocido: bool = SiegeManager.capitulo > Ogros.de_lugar(id)
	var lineas: Array = [l.luego if conocido and l.has("luego") else l.texto]
	if IslaManager.visitar(id):
		lineas.append(IslaManager.premio(l))
		AudioManager.play_named(&"hallazgo")
		VFXManager.play(VFXManager.FX.CRAFT_DONE, _sitios[id].global_position)
	Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), l.nombre, lineas)


## La maga aparece delante de ese sitio y la cámara va con ella.
func viajar(id: StringName) -> bool:
	var maga := get_tree().get_first_node_in_group("protagonist") as ProtagonistAI
	if id not in IslaManager.lugares or maga == null or TutorialManager.active or maga._in_build_mode():
		return false
	var telon: Node = get_tree().get_first_node_in_group("zone_curtain")
	if telon != null and telon.esta_ocupado():
		return false
	var p: Vector2 = Isla.a_tierra(sitio(IslaManager.lugar(id)) + DELANTE)
	if not maga.viajar(p):
		return false
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var llegar := func(_zona = null) -> void:
		cam.mirar_isla(p)
		cam.follow_node(maga, 1.3)
	if cam.get_current_zone().name == &"natural":
		llegar.call()
	else:   # el salto, con las nubes cerradas
		cam.stop_follow()
		cam.zone_changed.connect(llegar, CONNECT_ONE_SHOT)
		cam.goto_zone(&"natural")
	return true
