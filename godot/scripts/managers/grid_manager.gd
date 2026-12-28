extends Node
## Logical grid + zone lookup. Supports two backends:
##  - TileMapLayers (per-cell precision, registered via register_zone_layer)
##  - Rect2 zones (rectangular AABBs, registered via register_zone_rect)
## Either one can be used; rects are faster to set up for placeholder art.

const CELL_SIZE: int = 32

var _occupied: Dictionary = {}  # Vector2i -> Node2D
var _zone_layers: Dictionary = {}  # ZoneType -> TileMapLayer
var _zone_rects: Dictionary = {}  # ZoneType -> Array[Rect2]
## Franja de PARED de cada zona: la banda de ladrillo pintada justo encima del
## suelo. No es suelo jugable —nadie camina ahí— pero sí admite lo que va
## colgado: cuadros, tapices, relojes, ventanas.
var _wall_rects: Dictionary = {}  # ZoneType -> Rect2


func register_zone_layer(zone: GameEnums.ZoneType, layer: TileMapLayer) -> void:
	if layer == null:
		return
	_zone_layers[zone] = layer


func register_zone_rect(zone: GameEnums.ZoneType, rect: Rect2) -> void:
	# ZoneRegion re-llama esto cada vez que el patio se expande. Reemplazamos en vez
	# de acumular para que el lookup no arrastre rects obsoletos. Si en el futuro
	# alguna zona necesita varios rects, exponer register_zone_rect_additive aparte.
	_zone_rects[zone] = [rect]


func register_wall_rect(zone: GameEnums.ZoneType, rect: Rect2) -> void:
	_wall_rects[zone] = rect


func get_wall_rect(zone: GameEnums.ZoneType) -> Rect2:
	return _wall_rects.get(zone, Rect2())


## True si la celda cae en la franja de pared de alguna zona.
func is_wall_cell(grid_pos: Vector2i) -> bool:
	var p: Vector2 = grid_to_world(grid_pos)
	for r in _wall_rects.values():
		if (r as Rect2).has_point(p):
			return true
	return false


func clear_zone_layers() -> void:
	_zone_layers.clear()
	_zone_rects.clear()
	_wall_rects.clear()


func get_playable_rect() -> Rect2:
	var out := Rect2()
	var has_any := false
	for arr in _zone_rects.values():
		for r in arr:
			if not has_any:
				out = r
				has_any = true
			else:
				out = out.merge(r)
	return out


func is_in_playable_area(pos: Vector2) -> bool:
	for arr in _zone_rects.values():
		for r in arr:
			if (r as Rect2).has_point(pos):
				return true
	return false


func get_zone_rect(zone: GameEnums.ZoneType) -> Rect2:
	var arr: Array = _zone_rects.get(zone, [])
	return arr[0] if not arr.is_empty() else Rect2()


func get_zone_rect_at(pos: Vector2) -> Rect2:
	for arr in _zone_rects.values():
		for r in arr:
			if (r as Rect2).has_point(pos):
				return r
	return Rect2()


func world_to_grid(world_pos: Vector2) -> Vector2i:
	return Vector2i(floor(world_pos.x / CELL_SIZE), floor(world_pos.y / CELL_SIZE))


func grid_to_world(grid_pos: Vector2i) -> Vector2:
	return Vector2(grid_pos.x * CELL_SIZE + CELL_SIZE * 0.5, grid_pos.y * CELL_SIZE + CELL_SIZE * 0.5)


func is_cell_occupied(grid_pos: Vector2i) -> bool:
	if not _occupied.has(grid_pos):
		return false
	if not is_instance_valid(_occupied[grid_pos]):
		_occupied.erase(grid_pos)
		return false
	return true


func place_object(grid_pos: Vector2i, object: Node2D) -> bool:
	if is_cell_occupied(grid_pos):
		return false
	_occupied[grid_pos] = object
	return true


func remove_object(grid_pos: Vector2i) -> void:
	_occupied.erase(grid_pos)


## --- Footprint multi-celda (edificios grandes, p.ej. casa 3×3) ------------
func is_area_free(anchor: Vector2i, size: Vector2i) -> bool:
	for dx in size.x:
		for dy in size.y:
			if is_cell_occupied(anchor + Vector2i(dx, dy)):
				return false
	return true


func place_area(anchor: Vector2i, size: Vector2i, object: Node2D) -> void:
	for dx in size.x:
		for dy in size.y:
			_occupied[anchor + Vector2i(dx, dy)] = object


func remove_area(object: Node2D) -> void:
	for k in _occupied.keys():
		if _occupied[k] == object:
			_occupied.erase(k)


func get_zone_type(grid_pos: Vector2i) -> GameEnums.ZoneType:
	# Check tile layers first (precise)
	for zone in [GameEnums.ZoneType.NATURE, GameEnums.ZoneType.WORKSHOP, GameEnums.ZoneType.RECEPTION]:
		var layer: TileMapLayer = _zone_layers.get(zone)
		if layer == null:
			continue
		if layer.get_cell_source_id(grid_pos) != -1:
			return zone
	# Fallback: check rectangle zones (coarse)
	var world_point: Vector2 = grid_to_world(grid_pos)
	for zone in [GameEnums.ZoneType.NATURE, GameEnums.ZoneType.WORKSHOP, GameEnums.ZoneType.RECEPTION]:
		var rects: Array = _zone_rects.get(zone, [])
		for rect in rects:
			if rect.has_point(world_point):
				return zone
	# La franja de pared pertenece a su zona aunque no sea suelo jugable: si no,
	# `_is_valid_placement` la vería como ZoneType.NONE y no dejaría colgar nada.
	for zone in _wall_rects:
		if (_wall_rects[zone] as Rect2).has_point(world_point):
			return zone
	return GameEnums.ZoneType.NONE


func clear_all() -> void:
	_occupied.clear()
