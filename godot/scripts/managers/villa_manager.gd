extends Node
## La villa por restaurar: cada proyecto cuesta monedas, cambia el pueblo para
## siempre (también tras un prestigio), trae a un vecino y deja una ventaja.
## El dibujo de cada ruina lo hace tools/tiles/ciudad.py; lo pone VillaViva.

signal restaurado(id: StringName)

## efecto: los de EmporiumUpgradeManager, más &"paciencia" (clientes que esperan más).
const PROYECTOS: Array = [
	{"id": &"fuente", "nombre": "La fuente", "coste": 1500, "efecto": &"paciencia", "valor": 0.20,
		"ventaja": "Los clientes esperan un 20% más", "vecino": &"npc_hada_visitante",
		"historia": "Lleva años seca. Dicen que el agua se fue el día que cerró la última tienda."},
	{"id": &"cabana", "nombre": "La casa del tejado morado", "coste": 4000, "efecto": &"rep", "valor": 0.10,
		"ventaja": "+10% reputación por venta", "vecino": &"npc_anciano_sabio",
		"historia": "Aquí vivía quien enseñó a leer a media villa. Aún hay pizarras dentro."},
	{"id": &"mercado", "nombre": "El mercado", "coste": 9000, "efecto": &"sale", "valor": 0.10,
		"ventaja": "+10% monedas por pedido", "vecino": &"npc_comerciante",
		"historia": "Cinco puestos y un pozo. Los martes no cabía un alfiler."},
	{"id": &"seta", "nombre": "La casa seta", "coste": 16000, "efecto": &"vigor", "valor": 0.10,
		"ventaja": "Los ayudantes se cansan un 10% menos", "vecino": &"npc_druida",
		"historia": "No la construyó nadie: creció. Pero alguien tiene que cuidarla."},
	{"id": &"picuda", "nombre": "La casa de la luna", "coste": 28000, "efecto": &"craft", "valor": 0.10,
		"ventaja": "+10% velocidad de fabricación", "vecino": &"npc_mago_iniciado",
		"historia": "El letrero de la luna todavía cuelga. Era una posada de brujas."},
	{"id": &"torre", "nombre": "La torre del vigía", "coste": 45000, "efecto": &"rep", "valor": 0.15,
		"ventaja": "+15% reputación por venta", "vecino": &"npc_periodista",
		"historia": "Desde arriba se ve llegar a la gente antes de que sepa que viene."},
	{"id": &"obelisco", "nombre": "El obelisco", "coste": 70000, "efecto": &"craft", "valor": 0.15,
		"ventaja": "+15% velocidad de fabricación", "vecino": &"npc_archimago",
		"historia": "Se apagó hace tanto que los niños creen que siempre fue una piedra."},
	{"id": &"academia", "nombre": "La academia", "coste": 120000, "efecto": &"sale", "valor": 0.20,
		"ventaja": "+20% monedas por pedido", "vecino": &"npc_elfo_bosque",
		"historia": "Tres generaciones de magos salieron por esa puerta. La cuarta te espera."},
]

var hechos: Array[StringName] = []


func proyecto(id: StringName) -> Dictionary:
	for p in PROYECTOS:
		if p.id == id:
			return p
	return {}


func esta(id: StringName) -> bool:
	return id in hechos


## El más barato de los que faltan; {} si la villa está entera.
func siguiente() -> Dictionary:
	for p in PROYECTOS:
		if not esta(p.id):
			return p
	return {}


func restaurar(id: StringName) -> bool:
	var p: Dictionary = proyecto(id)
	if p.is_empty() or esta(id) or not InventoryManager.spend_coins(p.coste):
		return false
	hechos.append(id)
	NotificationManager.post("Villa: %s vuelve a la vida. %s." % [p.nombre, p.ventaja], NotificationManager.Kind.REWARD)
	restaurado.emit(id)
	return true


func efecto(cual: StringName) -> float:
	var total: float = 0.0
	for p in PROYECTOS:
		if p.efecto == cual and esta(p.id):
			total += p.valor
	return total


func get_save_state() -> Dictionary:
	return {"hechos": hechos.map(func(h): return String(h))}


func load_save_state(data: Dictionary) -> void:
	hechos.clear()
	for h in data.get("hechos", []):
		if not proyecto(StringName(h)).is_empty():
			hechos.append(StringName(h))
