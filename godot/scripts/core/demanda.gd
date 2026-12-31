class_name Demanda
extends Object
## Qué hace falta traer o fabricar ahora mismo, y para quién: abre cada pedido (y el
## siguiente estudio) hasta lo que se recoge, descontando lo que ya hay y lo que se está
## haciendo. Lo consultan los ayudantes para elegir y las estaciones automáticas.

const CADA: int = 90   ## fotogramas de física que vale una cuenta (segundo y medio)

static var _hasta: int = -1
static var _traer: Dictionary = {}      ## ResourceType -> {falta, pedidos, para}
static var _fabricar: Dictionary = {}   ## id de cada ítem intermedio que falta -> para quién
static var _pedidos: Dictionary = {}    ## id de cada ítem que espera un cliente -> quién
static var _quedan: Dictionary = {}
static var _recurso: Dictionary = {}    ## id -> ResourceType, solo durante la cuenta
static var _receta: Dictionary = {}


## {falta, pedidos (de esa falta, la de clientes), para}; {} si no lo espera nadie.
static func de(tipo: int) -> Dictionary:
	_contar()
	return _traer.get(tipo, {})


static func hay_que_fabricar(item: ItemData) -> bool:
	_contar()
	return _fabricar.has(item.id)


## El cliente que espera este objeto o algo que se hace con él; "" si nadie.
static func quien_espera(item: ItemData) -> String:
	_contar()
	return _pedidos.get(item.id, _fabricar.get(item.id, "")) if item != null else ""


static func olvidar() -> void:
	_hasta = -1


static func _contar() -> void:
	var ahora: int = Engine.get_physics_frames()
	if _hasta >= 0 and ahora < _hasta:
		return
	_hasta = ahora + CADA
	_traer = {}
	_fabricar = {}
	_pedidos = {}
	_quedan = {}
	_recurso = {}
	_receta = {}
	for t in GameEnums.RESOURCE_TO_WORKER:
		var i: ItemData = ResourceManager.get_item_for_type(t)
		if i != null:
			_recurso[i.id] = t
	var pedidos: Array = OrderManager.get_active_orders().filter(func(a):
		return not a.completed and a.data != null and a.data.requested_item != null)
	# Primero quien menos va a esperar: lo que haya se le aparta a él.
	pedidos.sort_custom(func(a, b): return _paciencia(a) < _paciencia(b))
	for a in pedidos:
		_pedir(a.data.requested_item, a.data.requested_quantity, AlbumManager.nombre(a.skin), true, 0)
	if ResearchManager.get_active() == null:
		var estudios: Array = ResearchManager.get_available_for_station(GameEnums.StationType.ARCANE_LIBRARY)
		if not estudios.is_empty():
			var r: ResearchData = estudios.reduce(func(a, b): return a if a.coin_cost <= b.coin_cost else b)
			for q in ResearchManager.get_required_items_for(r):
				if q.item != null:
					_pedir(q.item, q.qty, r.display_name, false, 0)


static func _paciencia(a: Object) -> float:
	return a.customer.get_patience_fraction() if is_instance_valid(a.customer) else 1.0


static func _pedir(item: ItemData, qty: int, para: String, pedido: bool, prof: int) -> void:
	var hay: int = _quedan.get(item.id, InventoryManager.get_item_count(item))
	_quedan[item.id] = maxi(0, hay - qty)
	qty -= hay
	if qty <= 0:
		return
	if _recurso.has(item.id) and Guia.hay_fuente(item):
		var d: Dictionary = _traer.get_or_add(_recurso[item.id], {"falta": 0, "pedidos": 0, "para": para})
		d.falta += qty
		d.pedidos += qty if pedido else 0
		return
	if not _receta.has(item.id):
		_receta[item.id] = Guia.receta_de(item)
	var r: RecipeData = _receta[item.id]
	if r == null or prof > 6 or not RecipeManager.is_unlocked(r):
		return
	var estaciones: Array = WorkstationManager.get_by_type(r.required_station_type)
	if estaciones.is_empty():
		return
	if pedido and prof > 0:
		_fabricar[item.id] = para
	elif pedido:
		_pedidos.get_or_add(item.id, para)
	var veces: int = ceili(float(qty) / r.output_quantity)
	for e in estaciones:
		if e is Workstation:
			veces -= e.haciendo(r)
	for x in r.get_ingredient_pairs():
		if veces > 0 and x.item != null:
			_pedir(x.item, x.qty * veces, para, pedido, prof + 1)
