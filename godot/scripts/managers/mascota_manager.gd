extends Node
## Quién vive con la maga. El gato está siempre; el resto se adopta en el refugio de la
## villa cuando está reconstruido. Ninguna pasa hambre ni se marcha: solo suman.

signal cambiado

const LUGAR: StringName = &"refugio"
const EN_CASA: int = 3   ## además del gato, para que el taller no sea un zoo

## id -> {nombre, carino 0..1, en_casa, amigos: {vecino: 0..1}, sitios: {siesta: veces}}
var tenidas: Dictionary = {}


func _ready() -> void:
	load_save_state({})
	CalendarManager.day_changed.connect(_amanece)


func abierto() -> bool:
	return VillaManager.esta(LUGAR)


func tiene(id: StringName) -> bool:
	return tenidas.has(id)


func en_casa(id: StringName) -> bool:
	return tiene(id) and tenidas[id].en_casa


func nombre(id: StringName) -> String:
	return tenidas[id].nombre if tiene(id) else Mascotas.M[id].nombre


func renombrar(id: StringName, n: String) -> void:
	n = n.strip_edges().left(16)
	if tiene(id) and n != "" and n != tenidas[id].nombre:
		tenidas[id].nombre = n
		cambiado.emit()


func acompanan() -> int:
	return tenidas.keys().filter(func(k): return k != &"gato" and en_casa(k)).size()


func cabe() -> bool:
	return acompanan() < EN_CASA


func adoptar(id: StringName) -> bool:
	if not abierto() or tiene(id) or not Mascotas.M.has(id) or not InventoryManager.spend_coins(Mascotas.M[id].coste):
		return false
	tenidas[id] = {"nombre": Mascotas.M[id].nombre, "carino": 0.6, "en_casa": cabe(), "amigos": {}, "sitios": {}}
	NotificationManager.post("%s ya es de la casa." % nombre(id), NotificationManager.Kind.REWARD)
	cambiado.emit()
	return true


## Entre la tienda y el corral, las veces que se quiera.
func mudar(id: StringName, a_casa: bool) -> bool:
	if id == &"gato" or not tiene(id) or en_casa(id) == a_casa or (a_casa and not cabe()):
		return false
	tenidas[id].en_casa = a_casa
	cambiado.emit()
	return true


func nodo(id: StringName) -> Node2D:
	for n in get_tree().get_nodes_in_group("mascotas"):
		if n.especie == id and not n.is_queued_for_deletion():
			return n
	return null


func amistad(id: StringName, vecino: String) -> float:
	return float(tenidas[id].get("amigos", {}).get(vecino, 0.0)) if tiene(id) else 0.0


func apunta_amistad(id: StringName, vecino: String, cuanto: float) -> void:
	if tiene(id):
		tenidas[id].get_or_add("amigos", {})[vecino] = minf(1.0, amistad(id, vecino) + cuanto)


## Su vecino favorito; "" mientras no conozca bien a nadie.
func favorito(id: StringName) -> String:
	var quien: String = ""
	for v in tenidas[id].get("amigos", {}):
		if amistad(id, v) >= maxf(0.3, amistad(id, quien)):
			quien = v
	return quien


func veces(id: StringName, sitio: String) -> float:
	return float(tenidas[id].get("sitios", {}).get(sitio, 0.0)) if tiene(id) else 0.0


func apunta_sitio(id: StringName, sitio: String) -> void:
	if tiene(id):
		tenidas[id].get_or_add("sitios", {})[sitio] = minf(20.0, veces(id, sitio) + 1.0)


## Por la mañana, quien está a gusto deja algo. Con más cariño, más a menudo.
func _amanece(_dia: int, _estacion: int) -> void:
	_anotar_carino()
	var traen: PackedStringArray = []
	for id in tenidas:
		var trae: Array = Mascotas.M[id].trae
		if trae.is_empty() or not en_casa(id) or randf() > tenidas[id].carino:
			continue
		var item: ItemData = load("res://data/items/%s.tres" % trae.pick_random())
		if InventoryManager.add_item(item, 1):
			traen.append("%s, %s" % [nombre(id), item.display_name])
	if not traen.is_empty():
		NotificationManager.post("Regalos de la noche. %s." % "; ".join(traen), NotificationManager.Kind.INFO)


func _anotar_carino() -> void:
	for n in get_tree().get_nodes_in_group("mascotas"):
		if tiene(n.especie):
			tenidas[n.especie].carino = n._affection


func get_save_state() -> Dictionary:
	_anotar_carino()
	var d: Dictionary = {}
	for id in tenidas:
		d[String(id)] = tenidas[id].duplicate(true)
	return d


func load_save_state(data: Dictionary) -> void:
	tenidas = {&"gato": {"nombre": Mascotas.M[&"gato"].nombre, "carino": 0.6, "en_casa": true, "amigos": {}, "sitios": {}}}
	for k in data:
		var id := StringName(k)
		if Mascotas.M.has(id):
			var d: Dictionary = data[k]
			tenidas[id] = {"nombre": String(d.get("nombre", Mascotas.M[id].nombre)), "carino": clampf(float(d.get("carino", 0.6)), 0.0, 1.0),
				"en_casa": id == &"gato" or bool(d.get("en_casa", false)),
				"amigos": (d.get("amigos", {}) as Dictionary).duplicate(), "sitios": (d.get("sitios", {}) as Dictionary).duplicate()}
	for n in get_tree().get_nodes_in_group("mascotas"):
		if tiene(n.especie):
			n._affection = tenidas[n.especie].carino
	cambiado.emit()
