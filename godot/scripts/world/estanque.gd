class_name Estanque
## El estanque del patio: qué celdas son agua y cómo se rodea. No lleva muro
## físico a propósito: move_and_slide se para en seco en los choques frontales y
## quien iba recto se quedaba clavado en la orilla.

## Dos elipses que se pisan [centro, radios], en celdas de la pradera.
const FORMA: Array = [
	[Vector2(96, 14.5), Vector2(5.0, 4.1)],
	[Vector2(100.5, 16.5), Vector2(4.4, 2.9)],
]
## Elipse que envuelve toda el agua: por su borde se rodea.
const CENTRO := Vector2(98.2, 15.4)
const RADIO := Vector2(8.6, 5.8)
const CELDA: float = 32.0


static func es_celda(celda: Vector2i) -> bool:
	var c := Vector2(celda) + Vector2(0.5, 0.5)
	return FORMA.any(func(e): return ((c - e[0]) / e[1]).length_squared() < 1.0)


static func es_agua(pos: Vector2) -> bool:
	return es_celda(Vector2i(((pos - ZoneExpansionManager.pradera_rect().position) / CELDA).floor()))


## A dónde caminar AHORA para llegar a `hacia` sin mojarse: el propio destino si
## el camino está despejado, o el siguiente punto de la orilla si no.
static func rodear(desde: Vector2, hacia: Vector2) -> Vector2:
	var centro: Vector2 = ZoneExpansionManager.pradera_rect().position + CENTRO * CELDA
	var radio: Vector2 = RADIO * CELDA
	# En este espacio la elipse es un círculo de radio 1.
	var p: Vector2 = (desde - centro) / radio
	var q: Vector2 = (hacia - centro) / radio
	if p.length_squared() > 1.6 or q.length_squared() < 1.0:
		return hacia
	if Geometry2D.get_closest_point_to_segment(Vector2.ZERO, p, q).length_squared() >= 1.0:
		return hacia
	var lado: float = 1.0 if p.cross(q) >= 0.0 else -1.0
	return centro + Vector2.from_angle(p.angle() + lado * 0.35) * 1.2 * radio


static func centro() -> Vector2:
	return ZoneExpansionManager.pradera_rect().position + CENTRO * CELDA


## Tierra firme junto al agua, en la dirección de quien pregunta: así llega recto.
static func orilla(desde: Vector2) -> Vector2:
	var dir: Vector2 = (desde - centro()).normalized()
	if dir == Vector2.ZERO:
		dir = Vector2.DOWN
	# De fuera adentro, porque la forma no es convexa.
	var p: Vector2 = centro() + dir * RADIO.x * CELDA * 1.3
	while not es_agua(p - dir * CELDA) and p.distance_to(centro()) > CELDA:
		p -= dir * 8.0
	return p


## Punto de agua frente a esa orilla.
static func dentro(tierra: Vector2) -> Vector2:
	return tierra.move_toward(centro(), 86.0)
