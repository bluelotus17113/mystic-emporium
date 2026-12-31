extends Node
## Maneja la expansión gradual del Patio Natural.
## El jugador arranca con un patio chico (lvl 0) y va comprando ampliaciones.

signal natural_level_changed(new_level: int)

# El Patio Natural es una ISLA (map_rect) que se ve entera. Comprar "expansión"
# agranda la porción USABLE (donde se camina/construye), que crece DENTRO de la
# isla: parte de un claro en el CENTRO y se agranda por los cuatro lados a la vez,
# hasta que el último nivel toca la orilla. Así el patio se lee como un claro que
# se abre, la simetría hace legible cuánto queda por comprar, y el terreno siempre
# cae sobre pradera (nunca en el mar).
const NATURAL_LEFT_X: float = -6400.0  # (legado; ya no ancla la zona usable)
const NATURAL_HEIGHT: float = 400.0    # (legado)
const MAP_MARGIN: float = 40.0         # margen interno respecto al borde del mapa
const NATURAL_LEVELS: Array = [
	{"width": 900.0,  "height": 520.0,  "cost": 0,     "label": "Pradera"},
	{"width": 1250.0, "height": 700.0,  "cost": 130,   "label": "Claro"},
	{"width": 1650.0, "height": 920.0,  "cost": 400,   "label": "Bosquecillo"},
	{"width": 2100.0, "height": 1180.0, "cost": 900,   "label": "Arboleda"},
	{"width": 2600.0, "height": 1460.0, "cost": 2200,  "label": "Espesura"},
	{"width": 3150.0, "height": 1760.0, "cost": 10000,  "label": "Fronda"},
	{"width": 3600.0, "height": 2050.0, "cost": 40000,  "label": "Selva"},
	{"width": 4000.0, "height": 2400.0, "cost": 150000, "label": "Bosque Ancestral"},
	{"width": 4900.0, "height": 3100.0, "cost": 500000, "label": "Faldas de la Montaña"},
	{"width": 5760.0, "height": 3840.0, "cost": 1200000, "label": "Gran Claro"},
]


## --- Mapa de biomas 2D (Fase 2) ---------------------------------------------
## El patio deja de ser una franja: ahora es una isla explorable en las 4
## direcciones, muy a la izquierda de la tienda. NO se solapa con el edificio
## (x≈-1843..0). Es el LÍMITE FÍSICO; lo que se compra por niveles es el claro
## usable de dentro (`natural_rect`), no esto.
const MAP_RIGHT_X: float = -4640.0
const MAP_W: float = 18240.0   # 570 cols × 16px × 2
const MAP_H: float = 12160.0   # 380 rows × 16px × 2
## La primera isla, la de antes del continente: de aquí no pasan ni las ampliaciones ni
## las expediciones. Lo demás se explora.
const ISLA_VIEJA := Rect2(-10400.0, -1920.0, 5760.0, 3840.0)
## La pradera del centro: el mapa entero de antes de que hubiera biomas. Todo lo
## guardado cae aquí dentro, así que no puede moverse ni perder tierra.
const PRADERA := Rect2(-9440.0, -1152.0, 3840.0, 2304.0)

func pradera_rect() -> Rect2:
	return PRADERA

func map_rect() -> Rect2:
	return Rect2(MAP_RIGHT_X - MAP_W, -MAP_H * 0.5, MAP_W, MAP_H)

func map_center() -> Vector2:
	return map_rect().get_center()

## Vista inicial: el claro de partida, en mitad de la pradera. Todos los niveles
## comparten centro.
func starter_view() -> Vector2:
	return natural_rect(0).get_center()


## Porción USABLE del patio para un nivel: sub-rect CENTRADO en la pradera que crece
## por los cuatro lados. Se recorta a la primera isla (con margen) para no salirse: el
## último nivel pide más de lo que hay, y ese recorte es lo que hace que acabe
## justo en la orilla.
## Como todos los niveles comparten centro, cada rect contiene al anterior — no
## hay nivel que "mueva" el patio, solo que lo ensancha.
func natural_rect(level: int) -> Rect2:
	var m: Rect2 = ISLA_VIEJA
	var d: Dictionary = NATURAL_LEVELS[clamp(level, 0, NATURAL_LEVELS.size() - 1)]
	var w: float = minf(float(d.width), m.size.x - 2.0 * MAP_MARGIN)
	var h: float = minf(float(d.height), m.size.y - 2.0 * MAP_MARGIN)
	var c: Vector2 = m.get_center()
	return Rect2(c - Vector2(w, h) * 0.5, Vector2(w, h))


func get_size_for(level: int) -> Vector2:
	return natural_rect(level).size


func get_center_for(level: int) -> Vector2:
	return natural_rect(level).get_center()

var natural_level: int = 0


func get_current_data() -> Dictionary:
	return NATURAL_LEVELS[clamp(natural_level, 0, NATURAL_LEVELS.size() - 1)]


func get_next_cost() -> int:
	if natural_level + 1 >= NATURAL_LEVELS.size():
		return -1  # maxed
	return int(NATURAL_LEVELS[natural_level + 1].cost)


func is_max_level() -> bool:
	return natural_level + 1 >= NATURAL_LEVELS.size()


func can_expand() -> bool:
	if is_max_level():
		return false
	return InventoryManager.arcane_coins >= get_next_cost()


func expand_natural() -> bool:
	if not can_expand():
		return false
	var cost: int = get_next_cost()
	if not InventoryManager.spend_coins(cost):
		return false
	natural_level += 1
	NotificationManager.post("🌳 ¡Patio ampliado a «%s»!" % get_current_data().label, NotificationManager.Kind.SUCCESS)
	AudioManager.play_named(&"level_up")
	natural_level_changed.emit(natural_level)
	return true


func get_save_state() -> Dictionary:
	return {"natural_level": natural_level}


func load_save_state(data: Dictionary) -> void:
	natural_level = clamp(int(data.get("natural_level", 0)), 0, NATURAL_LEVELS.size() - 1)
	natural_level_changed.emit(natural_level)


func reset_for_prestige() -> void:
	natural_level = 0
	natural_level_changed.emit(natural_level)
