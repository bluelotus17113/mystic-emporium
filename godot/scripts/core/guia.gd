class_name Guia
## Sabe qué falta para conseguir algo y quién lo consigue. Lo usan los pedidos,
## el objetivo de la pantalla y sus botones. No guarda nada: mira cómo está todo.

const QUIEN: Dictionary = {
	GameEnums.WorkerType.DUENDE: "el Duende", GameEnums.WorkerType.GOLEM: "el Gólem",
	GameEnums.WorkerType.LENADOR: "el Leñador", GameEnums.WorkerType.ESPIRITU: "el Espíritu",
	GameEnums.WorkerType.APPRENTICE: "la Aprendiz",
}


## El siguiente paso para tener `qty` de `item`:
## {paso, item, falta, receta, estacion, texto}. `paso` es &"listo", &"fabricar",
## &"esperar", &"recoger", &"construir" o &"aprender".
static func plan(item: ItemData, qty: int = 1, prof: int = 0) -> Dictionary:
	var falta: int = qty - InventoryManager.get_item_count(item)
	var p: Dictionary = {"paso": &"listo", "item": item, "falta": falta, "receta": null, "estacion": null, "texto": "Lo tienes"}
	if falta <= 0:
		return p
	var receta: RecipeData = receta_de(item)
	if receta == null or prof > 6 or (hay_fuente(item) and not RecipeManager.is_unlocked(receta)):
		return _recoger(p)
	p.receta = receta
	var lugar: String = RecipeHints._station_name(receta.required_station_type)
	if not RecipeManager.is_unlocked(receta):
		p.paso = &"aprender"
		var r: ResearchData = ResearchManager.que_ensena(receta)
		p.texto = "Investiga «%s»" % r.display_name if r != null else "Se descubre mezclando (%s)" % lugar
		return p
	var estaciones: Array = WorkstationManager.get_by_type(receta.required_station_type)
	if estaciones.is_empty():
		p.paso = &"construir"
		p.texto = "Construye: %s" % lugar
		return p
	for e in estaciones:
		if e is Workstation and e.haciendo(receta) * receta.output_quantity >= falta:
			p.paso = &"esperar"
			p.estacion = e
			p.texto = "Haciéndose: %s" % lugar
			return p
	var faltan: Array = receta.get_ingredient_pairs().filter(
		func(x): return InventoryManager.get_item_count(x.item) < x.qty)
	if faltan.is_empty():
		p.paso = &"fabricar"
		p.estacion = _la_mas_libre(estaciones)
		p.texto = "Fabrícalo: %s" % lugar
		return p
	return plan(faltan[0].item, faltan[0].qty, prof + 1)


static func _la_mas_libre(estaciones: Array) -> Workstation:
	var orden: Array = estaciones.filter(func(e): return e is Workstation)
	orden.sort_custom(func(a, b): return a.carga() < b.carga())
	return orden[0] if not orden.is_empty() else null


## La receta que lo produce: antes una que ya sepas; null si se recoge.
static func receta_de(item: ItemData) -> RecipeData:
	var otra: RecipeData = null
	for r in RecipeManager.get_all_recipes():
		if r.output_item != null and r.output_item.id == item.id:
			if RecipeManager.is_unlocked(r):
				return r
			if otra == null:
				otra = r
	return otra


## El recurso del patio que da este ítem; 0 si no sale de ninguno.
static func recurso_de(item: ItemData) -> int:
	for t in GameEnums.RESOURCE_TO_WORKER:
		var i: ItemData = ResourceManager.get_item_for_type(t)
		if i != null and i.id == item.id:
			return t
	return 0


static func hay_fuente(item: ItemData) -> bool:
	var t: int = recurso_de(item)
	return t != 0 and Engine.get_main_loop().get_nodes_in_group("generators").any(func(g):
		return is_instance_valid(g) and g.resource_type == t and g.min_natural_level <= ZoneExpansionManager.natural_level)


static func _recoger(p: Dictionary) -> Dictionary:
	p.paso = &"recoger"
	var tipo: int = GameEnums.worker_for_resource(recurso_de(p.item))
	if not hay_fuente(p.item):
		p.paso = &"construir"
		p.texto = "Construye en el patio dónde recogerlo"
	elif Engine.get_main_loop().get_nodes_in_group("workers").any(func(w): return is_instance_valid(w) and int(w.worker_type) == tipo):
		p.texto = "Lo trae %s" % QUIEN.get(tipo, "un ayudante")
	else:
		p.texto = "Recógelo o contrata a %s" % QUIEN.get(tipo, "un ayudante")
	return p


## «Te falta 1 Hierba Lunar», o qué se puede hacer ya.
static func frase(p: Dictionary) -> String:
	if p.paso in [&"listo", &"fabricar", &"esperar"]:
		return p.texto
	return "Falta %d × %s. %s" % [p.falta, p.item.display_name, p.texto]


## Pone a fabricar tantas como hagan falta (y haya con qué). Devuelve cuántas.
static func fabricar(p: Dictionary) -> int:
	if p.paso != &"fabricar" or p.estacion == null:
		return 0
	var veces: int = ceili(float(p.falta) / p.receta.output_quantity)
	var n: int = 0
	while n < veces and p.estacion.start_craft(p.receta):
		n += 1
	return n


## Lleva a donde se resuelve ese paso.
static func ir(p: Dictionary) -> void:
	var cam: Node = Engine.get_main_loop().get_first_node_in_group("zone_camera")
	match p.paso:
		&"fabricar", &"esperar":
			cam.goto_zone(&"taller")
			WorkstationManager.workstation_clicked.emit(p.estacion)
		&"recoger":
			UIManager.close_active()
			cam.goto_zone(&"natural")
		&"construir":
			UIManager.open(&"build")
		&"aprender":
			var de: Array = WorkstationManager.get_by_type(p.receta.required_station_type)
			if ResearchManager.que_ensena(p.receta) != null or de.is_empty():
				UIManager.open(&"research" if ResearchManager.que_ensena(p.receta) != null else &"build")
			else:
				WorkstationManager.workstation_clicked.emit(de[0])
		&"listo":
			cam.goto_zone(&"recepcion")


## Lo siguiente que conviene hacer ahora: {titulo, detalle, icono, plan | panel}.
static func objetivo() -> Dictionary:
	var peor: Dictionary = {}
	for a in OrderManager.get_active_orders():
		if a.completed or a.data == null or a.data.requested_item == null:
			continue
		var o: OrderData = a.data
		var p: Dictionary = plan(o.requested_item, o.requested_quantity)
		if p.paso == &"listo" and IdleAutomationManager.auto_orders:
			continue
		var d: Dictionary = {"titulo": o.requested_item.display_name,
			"detalle": "Entrégaselo a %s" % AlbumManager.nombre(a.skin) if p.paso == &"listo" else frase(p),
			"icono": o.requested_item.icon, "plan": p}
		if p.paso == &"listo":
			d.panel = &"orders"
			return d
		if peor.is_empty() or (p.paso == &"fabricar" and peor.plan.paso != &"fabricar"):
			peor = d
	if not peor.is_empty():
		return peor
	for k in IdleAutomationManager.GANAR:
		if not IdleAutomationManager.ganada(k):
			var g: Dictionary = IdleAutomationManager.GANAR[k]
			return {"titulo": "Nueva ayuda: %s" % g.nombre, "icono": load("res://art/sprites/ui/glyph/auto.png"),
				"detalle": "%s: %d/%d" % [g.pide, mini(StatsManager.get_stat(g.stat), g.n), g.n],
				"panel": {&"research": &"research", &"buy_workers": &"shop"}.get(k, &"")}
	if ResearchManager.get_active() == null:
		var hay: Array = ResearchManager.get_available_for_station(GameEnums.StationType.ARCANE_LIBRARY).filter(
			func(r): return ResearchManager.can_afford(r))
		if not hay.is_empty():
			return {"titulo": "Investiga: %s" % hay[0].display_name, "detalle": "Tienes todo lo que pide",
				"icono": load("res://art/sprites/ui/glyph/research.png"), "panel": &"research"}
	return {"titulo": "Esperando clientes", "detalle": "Prueba a mezclar algo nuevo en una estación",
		"icono": load("res://art/sprites/ui/glyph/mezcla.png"), "panel": &"recipe_book"}
