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
		_hoja_con_dibujo("dibujo")


func _mover(delta: float) -> void:
	super(delta)
	if ep.get("solo", false):   # la hoja cae justo delante de ella
		_maga.visible = not _hoja.visible


func _apuntar() -> void:
	SiegeManager.ver_escena(cual)
	if ep.get("reta", false) and decision == 0:
		fin.connect(SiegeManager.request_start)
