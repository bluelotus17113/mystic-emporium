extends Node
## Registro de recetas (RecipeData) disponibles. Las recetas con
## `unlocked_by_default = true` arrancan desbloqueadas. ResearchManager las
## desbloquea dinámicamente al completar investigaciones.
##
## Workstation.get_filtered_recipes() ahora consulta a este manager.

signal recipe_unlocked(recipe: RecipeData)

var _catalog: Array[RecipeData] = []
var _unlocked: Array[RecipeData] = []
## Recetas por descubrir mezclando: id -> ids de los ingredientes ya acertados.
var pistas: Dictionary = {}
var _probadas: Dictionary = {}   ## "estación:a+b+c" de las mezclas que no dieron nada


func set_catalog(catalog: Array[RecipeData]) -> void:
	_catalog = catalog.duplicate()
	# Inicializar las unlocked_by_default
	for r in _catalog:
		if r != null and r.unlocked_by_default and not _unlocked.has(r):
			_unlocked.append(r)


func unlock_recipe(r: RecipeData) -> void:
	if r == null or _unlocked.has(r):
		return
	_unlocked.append(r)
	recipe_unlocked.emit(r)
	NotificationManager.post("Receta desbloqueada: %s" % r.display_name, NotificationManager.Kind.SUCCESS)


func is_unlocked(r: RecipeData) -> bool:
	return r in _unlocked


func get_unlocked_recipes() -> Array[RecipeData]:
	return _unlocked.duplicate()


func get_all_recipes() -> Array[RecipeData]:
	return _catalog.duplicate()


func find_recipe_by_id(id: StringName) -> RecipeData:
	for r in _catalog:
		if r != null and r.id == id:
			return r
	return null


func get_unlocked_for_station(station_type: GameEnums.StationType) -> Array[RecipeData]:
	var result: Array[RecipeData] = []
	for r in _unlocked:
		if r.required_station_type == station_type:
			result.append(r)
	return result


const DE_HISTORIA: Array[StringName] = [&"craft_farol_cordillera"]   ## la enseña el Ogro Rey, y nadie más

## Las que no enseña ninguna investigación: solo salen mezclando.
func se_descubre(r: RecipeData) -> bool:
	return not r.unlocked_by_default and r.id not in DE_HISTORIA and ResearchManager.que_ensena(r) == null


func por_descubrir(station_type: GameEnums.StationType) -> Array[RecipeData]:
	var out: Array[RecipeData] = []
	for r in _catalog:
		if r.required_station_type == station_type and not is_unlocked(r) and se_descubre(r):
			out.append(r)
	out.sort_custom(func(a, b): return a.tier < b.tier)
	return out


static func _clave(station_type: int, ids: Array) -> String:
	var s: Array = ids.map(func(i): return String(i))
	s.sort()
	return "%d:%s" % [station_type, "+".join(s)]


## Probada y sin nada más que enseñar: al descubrir una receta, la misma mezcla puede
## pasar a dar pista de otra que lleve lo mismo.
func ya_probada(station_type: int, ids: Array) -> bool:
	if not _probadas.has(_clave(station_type, ids)):
		return false
	var r: RecipeData = _apunta_a(station_type, ids)
	return r == null or r.get_ingredient_pairs().all(func(p): return p.item.id not in ids or p.item.id in pistas.get(r.id, []))


static func _aciertos(r: RecipeData, ids: Array) -> int:
	return r.get_ingredient_pairs().filter(func(p): return p.item.id in ids).size()


## La receta escondida a la que más se acerca esa mezcla, o null. A igualdad, una que se
## pueda hacer ya: la pista de otra a la que le falta un material no lleva a ningún lado.
func _apunta_a(station_type: int, ids: Array) -> RecipeData:
	var mejor: RecipeData = null
	var puntos: int = 0
	for r in por_descubrir(station_type):
		var n: int = _aciertos(r, ids)
		var p: int = n * 2 + int(r.get_ingredient_pairs().all(func(x): return InventoryManager.get_item_count(x.item) > 0))
		# Un acierto suelto no dice nada; dos, o uno sin nada que sobre, sí.
		if p > puntos and (n >= 2 or n == ids.size()) and n > 0:
			mejor = r
			puntos = p
	return mejor


## Mezcla una unidad de cada. Si acierta, las gasta, enseña la receta y da el
## resultado; si no, no se pierde nada y lo que iba bien queda apuntado.
## {res: &"nueva"|&"cerca"|&"nada", receta, bien, total}
func mezclar(station_type: GameEnums.StationType, items: Array) -> Dictionary:
	var ids: Array = items.map(func(i): return i.id)
	for r in por_descubrir(station_type):
		var n: int = _aciertos(r, ids)
		if n == ids.size() and n == r.get_ingredient_pairs().size():
			if not InventoryManager.consume_items(items.map(func(i): return {"item": i, "qty": 1})):
				return {"res": &"nada", "receta": null, "bien": 0, "total": 0}
			unlock_recipe(r)
			pistas.erase(r.id)
			InventoryManager.add_item(r.output_item, 1)
			StatsManager.bump("recetas_descubiertas", 1)
			return {"res": &"nueva", "receta": r, "bien": n, "total": n}
	_probadas[_clave(station_type, ids)] = true
	var mejor: RecipeData = _apunta_a(station_type, ids)
	if mejor == null:
		return {"res": &"nada", "receta": null, "bien": 0, "total": 0}
	var sabidos: Array = pistas.get_or_add(mejor.id, [])
	var pares: Array = mejor.get_ingredient_pairs()
	for p in pares:
		if p.item.id in ids and p.item.id not in sabidos:
			sabidos.append(p.item.id)
	return {"res": &"cerca", "receta": mejor, "bien": _aciertos(mejor, ids), "total": pares.size()}


func get_save_state() -> Dictionary:
	var ids: Array[String] = []
	for r in _unlocked:
		ids.append(str(r.id))
	var ps: Dictionary = {}
	for id in pistas:
		ps[String(id)] = pistas[id].map(func(i): return String(i))
	return {"unlocked_ids": ids, "pistas": ps, "probadas": _probadas.keys()}


func load_save_state(data: Dictionary) -> void:
	pistas.clear()
	_probadas.clear()
	var ps: Dictionary = data.get("pistas", {})
	for id in ps:
		pistas[StringName(id)] = ps[id].map(func(i): return StringName(i))
	for k in data.get("probadas", []):
		_probadas[k] = true
	var ids: Array = data.get("unlocked_ids", [])
	_unlocked.clear()
	for r in _catalog:
		if str(r.id) in ids or r.unlocked_by_default:
			_unlocked.append(r)


func reset_for_prestige() -> void:
	# Lo descubierto a mano se queda: ya sabes hacerlo.
	var sabidas: Array = _unlocked.filter(func(r): return se_descubre(r) or r.id in DE_HISTORIA)
	_unlocked.clear()
	for r in _catalog:
		if r != null and (r.unlocked_by_default or r in sabidas):
			_unlocked.append(r)
