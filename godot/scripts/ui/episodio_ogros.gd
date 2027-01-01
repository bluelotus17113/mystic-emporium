class_name EpisodioOgros
extends Episodio
## Una escena de la historia de los ogros (ver Ogros). Las que `reta`n acaban en batalla
## si se contesta lo primero.

const X_SOLA: float = 190.0

var cual: StringName


static func poner_en(arbol: SceneTree, que: StringName) -> EpisodioOgros:
	if not se_puede(arbol):
		return null
	var e := EpisodioOgros.new()
	e.cual = que
	e.ep = Ogros.E[que]
	var quien: Array = e.ep.get("quien", [&"ogro_migas", "Migas"])
	e.skin = quien[0]
	e.nombre = quien[1]
	e._guion = e.ep.guion.duplicate()
	arbol.current_scene.add_child(e)
	return e


func _vestir() -> void:
	super()
	if ep.get("solo", false):
		_cliente.hide()
		_x_maga = ep.get("x", X_SOLA)
	if ep.has("dibujo"):
		var t := TextureRect.new()
		t.texture = load("res://art/sprites/ui/episodios/dibujo.png")
		t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		t.custom_minimum_size = t.texture.get_size() * ActorVN.PUNTO
		t.stretch_mode = TextureRect.STRETCH_SCALE
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var v: Node = _hoja.get_child(0)
		v.get_child(0).hide()
		v.add_child(t)
		v.move_child(t, 0)
		_hoja.custom_minimum_size = Vector2.ZERO
		_hoja.set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)


func _mover(delta: float) -> void:
	super(delta)
	if ep.get("solo", false):   # la hoja cae justo delante de ella
		_maga.visible = not _hoja.visible


func _apuntar() -> void:
	SiegeManager.ver_escena(cual)
	if ep.get("reta", false) and decision == 0:
		fin.connect(SiegeManager.request_start)
