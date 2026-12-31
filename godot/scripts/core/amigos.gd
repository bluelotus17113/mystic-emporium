class_name Amigos
extends Object
## Muebles con los que cada estación trabaja a gusto. Tenerlos cerca la hace un poco más
## rápida; no tenerlos no resta nada, y repetir el mismo no suma.

const CERCA: int = 3          ## celdas
const EXTRA: float = 0.05     ## velocidad por mueble distinto
const DE: Dictionary = {
	GameEnums.StationType.CAULDRON: [&"deco_mortar_pestle", &"deco_potion_jar"],
	GameEnums.StationType.MYSTIC_FORGE: [&"deco_barril_deco", &"deco_workbench"],
	GameEnums.StationType.ENCHANTING_TABLE: [&"deco_candle", &"deco_crystal_ball"],
	GameEnums.StationType.SCRIBE_DESK: [&"deco_inkwell", &"deco_tome_stack"],
	GameEnums.StationType.SUMMONING_CIRCLE: [&"deco_chalk_circle", &"deco_soul_bowl"],
	GameEnums.StationType.ASTRO_OBSERVATORY: [&"deco_globe", &"deco_telescope"],
	GameEnums.StationType.ARCANE_LIBRARY: [&"deco_quill_stand", &"deco_hourglass"],
}


static func cerca(e: Node2D, tipo: int) -> Array:
	var quiere: Array = DE.get(tipo, [])
	var hay: Array = []
	if quiere.is_empty():
		return hay
	var c: Vector2i = GridManager.world_to_grid(e.global_position)
	for x in range(-CERCA, CERCA + 1):
		for y in range(-CERCA, CERCA + 1):
			var id: StringName = BuildManager._grid_buildable_lookup.get(c + Vector2i(x, y), &"")
			if id in quiere and id not in hay:
				hay.append(id)
	return hay


static func nombre(id: StringName) -> String:
	return BuildManager._find_buildable_by_id(id).display_name


static func extra(hay: Array) -> String:
	return "%d%% más deprisa" % roundi(hay.size() * EXTRA * 100.0)


## Para el cartel: qué tiene cerca, o nada.
static func nota(hay: Array) -> String:
	return "" if hay.is_empty() else "%s: %s" % [" y ".join(hay.map(nombre)), extra(hay)]


## Para el panel: qué le gustaría tener y qué tiene ya.
static func consejo(tipo: int, hay: Array) -> String:
	var quiere: Array = DE.get(tipo, [])
	if quiere.is_empty():
		return ""
	if hay.size() == quiere.size():
		return "Está a gusto con %s: %s" % [" y ".join(hay.map(nombre)), extra(hay)]
	var faltan: Array = quiere.filter(func(id): return id not in hay)
	return ("Con %s, %s. " % [" y ".join(hay.map(nombre)), extra(hay)] if not hay.is_empty() else "") \
			+ "Más deprisa con %s cerca" % " o ".join(faltan.map(nombre))
