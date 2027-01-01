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
## &"esperar", &"recoger", &"explorar", &"construir" o &"aprender".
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
		if r == null:   # mezclar sin tener de lo que lleva no acertaría nunca: eso va antes
			for x in receta.get_ingredient_pairs():
				if InventoryManager.get_item_count(x.item) == 0 and not hay_fuente(x.item) and receta_de(x.item) != null:
					return plan(x.item, 1, prof + 1)
		p.texto = "Investiga «%s»" % r.display_name if r != null else "Se descubre mezclando (%s)" % lugar
		if receta.id in RecipeManager.DE_HISTORIA:
			p.texto = "Te la enseñará el Ogro Rey"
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


## La parcela que da ese recurso, si ya la sabes construir.
static func parcela_de(tipo: int) -> BuildableData:
	for b in BuildManager.get_unlocked_buildables():
		if b.scene == null or not String(b.id).begins_with("build_generador"):
			continue
		var e: SceneState = b.scene.get_state()
		for i in e.get_node_property_count(0):
			if e.get_node_property_name(0, i) == &"resource_type" and int(e.get_node_property_value(0, i)) == tipo:
				return b
	return null


static func hay_fuente(item: ItemData) -> bool:
	var t: int = recurso_de(item)
	return t != 0 and Engine.get_main_loop().get_nodes_in_group("generators").any(func(g):
		return is_instance_valid(g) and g.resource_type == t and g.min_natural_level <= ZoneExpansionManager.natural_level)


static func _recoger(p: Dictionary) -> Dictionary:
	var bioma: StringName = IslaManager.bioma_de(p.item)
	if bioma != &"":
		p.paso = &"explorar"
		p.texto = "%s lo trae" % IslaManager.en(bioma).worker_name if IslaManager.en(bioma) != null \
				else "Manda una expedición: %s" % IslaManager.BIOMAS[bioma].nombre
		return p
	p.paso = &"recoger"
	var tipo: int = GameEnums.worker_for_resource(recurso_de(p.item))
	if not hay_fuente(p.item):
		p.paso = &"construir"
		var b: BuildableData = parcela_de(recurso_de(p.item))
		p.texto = "Construye en el patio: %s" % b.display_name if b != null else "Aún no sabes de dónde sacarlo: investiga"
	elif Engine.get_main_loop().get_nodes_in_group("workers").any(func(w): return is_instance_valid(w) and int(w.worker_type) == tipo):
		var va: Array = Engine.get_main_loop().get_nodes_in_group("workers").filter(func(w):
			return is_instance_valid(w.target) and w.target is ResourceNode and w.target.item_data == p.item)
		p.texto = "%s ya va a por ello" % va[0].worker_name if not va.is_empty() else "Lo trae %s" % QUIEN.get(tipo, "un ayudante")
	else:
		p.texto = ("Recógelo con un clic o contrata a %s" % QUIEN.get(tipo, "un ayudante")).replace(" a el ", " al ")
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
		&"explorar":
			UIManager.open(&"isla")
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
	var guia: Dictionary = TutorialManager.objetivo(true)
	if not guia.is_empty():
		return guia
	if not peor.is_empty():
		return peor
	guia = TutorialManager.objetivo(false)
	if not guia.is_empty():
		return guia
	var g: Dictionary = _crecer()
	if not g.is_empty():
		return g
	for k in IdleAutomationManager.GANAR:
		if not IdleAutomationManager.ganada(k):
			var h: Dictionary = IdleAutomationManager.GANAR[k]
			return {"titulo": "Nueva ayuda: %s" % h.nombre, "icono": _glifo("auto"),
				"detalle": "%s: %d/%d" % [h.pide, mini(StatsManager.get_stat(h.stat), h.n), h.n],
				"panel": {&"research": &"research", &"buy_workers": &"shop"}.get(k, &"")}
	if EndingManager.a_la_vista():
		var estrella: ItemData = RecipeManager.find_recipe_by_id(EndingManager.LEGENDARY_RECIPE_ID).output_item
		var ruta: Dictionary = plan(estrella)
		return {"titulo": "La Estrella del Emporio", "detalle": frase(ruta), "icono": estrella.icon, "plan": ruta}
	return {"titulo": "Esperando clientes", "detalle": "Prueba a mezclar algo nuevo en una estación",
		"icono": _glifo("mezcla"), "panel": &"recipe_book"}


static func _glifo(n: String) -> Texture2D:
	return load("res://art/sprites/ui/glyph/%s.png" % n)


## En qué merece la pena gastar lo que hay, de lo que más abre a lo que menos.
## {} si no llega para nada: entonces toca vender.
static func _crecer() -> Dictionary:
	var hay: int = InventoryManager.arcane_coins
	var obras: Array = BuildManager.get_unlocked_buildables()
	# Sin lo básico (tras prestigiar o demoler) no hay nada que vender.
	var basico: Array = []
	if Engine.get_main_loop().get_nodes_in_group("generators").is_empty():
		basico = [&"build_generador_hierbas", &"natural", "De ahí sale todo lo demás"]
	elif WorkstationManager.get_by_type(GameEnums.StationType.CAULDRON).is_empty():
		basico = [&"build_caldero", &"taller", "Para volver a hacer pociones"]
	if not basico.is_empty():
		var b: BuildableData = BuildManager._find_buildable_by_id(basico[0])
		return {"titulo": "Construye: %s" % b.display_name, "icono": load("res://scripts/ui/build_menu_panel.gd")._icon_from_scene(b),
			"detalle": basico[2] if b.cost <= hay else "Vende hierbas del inventario: llevas %d de %d" % [hay, b.cost],
			"ir": func():
				Engine.get_main_loop().get_first_node_in_group("zone_camera").goto_zone(basico[1])
				UIManager.open(&"build" if b.cost <= InventoryManager.arcane_coins else &"inventory")}
	if WorkstationManager.get_by_type(GameEnums.StationType.ARCANE_LIBRARY).is_empty():
		for b in obras:
			if b.id == &"build_biblioteca" and b.cost <= hay:
				return {"titulo": "Construye: %s" % b.display_name, "detalle": "Para investigar y aprender recetas",
					"icono": b.icon, "panel": &"build"}
	# Una estación de la que ya sabes recetas y no tienes.
	for r in RecipeManager.get_unlocked_recipes():
		if not WorkstationManager.get_by_type(r.required_station_type).is_empty():
			continue
		var lugar: String = RecipeHints._station_name(r.required_station_type)
		for b in obras:
			if b.display_name.begins_with(lugar) and b.cost <= hay:
				return {"titulo": "Construye: %s" % lugar, "detalle": "Ya sabes recetas que se hacen ahí",
					"icono": b.icon, "panel": &"build"}
	# Alguien que recoja lo que ya has plantado.
	var gente: Array = Engine.get_main_loop().get_nodes_in_group("workers").map(func(w): return int(w.worker_type))
	for g in Engine.get_main_loop().get_nodes_in_group("generators"):
		var tipo: int = GameEnums.worker_for_resource(g.resource_type)
		if g.item_data != null and tipo >= 0 and tipo not in gente and Contratos.al_alcance(tipo):
			return {"titulo": ("Contrata a %s" % QUIEN[tipo]).replace(" a el ", " al "), "detalle": "Recogerá %s por ti" % g.item_data.display_name,
				"icono": _glifo("tab_workers"), "panel": &"shop"}
	# Sin Aprendiz las investigaciones se pagan y no avanzan.
	if GameEnums.WorkerType.APPRENTICE not in gente and Contratos.al_alcance(GameEnums.WorkerType.APPRENTICE) \
			and not WorkstationManager.get_by_type(GameEnums.StationType.ARCANE_LIBRARY).is_empty():
		return {"titulo": "Contrata a la Aprendiz", "detalle": "Es quien investiga en la biblioteca",
			"icono": _glifo("tab_workers"), "panel": &"shop"}
	# Investigar: lo que ya se puede, y si no, el material que falta para lo más barato.
	var falta: Dictionary = {}
	if ResearchManager.get_active() == null and not WorkstationManager.get_by_type(GameEnums.StationType.ARCANE_LIBRARY).is_empty():
		var arbol: Array = ResearchManager.get_available_for_station(GameEnums.StationType.ARCANE_LIBRARY)
		arbol.sort_custom(func(a, b): return a.coin_cost < b.coin_cost)
		for r in arbol:
			if ResearchManager.can_afford(r):
				return {"titulo": "Investiga: %s" % r.display_name, "detalle": "Tienes todo lo que pide",
					"icono": _glifo("research"), "panel": &"research"}
			if falta.is_empty() and r.coin_cost <= hay:
				for q in ResearchManager.get_required_items_for(r):
					if not q.ok and q.item != null:
						falta = {"titulo": "Para investigar: %s" % r.display_name, "icono": q.item.icon, "plan": plan(q.item, q.qty)}
						falta.detalle = frase(falta.plan)
						break
	# La vitrina vende sola lo que sobra.
	var vit: Array = RecepcionManager.vitrinas()
	if vit.is_empty():
		for b in obras:
			if b.id == RecepcionManager.VITRINA and b.cost <= hay:
				return {"titulo": "Pon una vitrina", "detalle": "En la recepción: vende sola lo que te sobre",
					"icono": b.icon, "ir": func():
						Engine.get_main_loop().get_first_node_in_group("zone_camera").goto_zone(&"recepcion")
						UIManager.open(&"build")}
	elif vit.all(func(v): return v.item == null) and not InventoryManager.items.is_empty():
		return {"titulo": "Llena la vitrina", "detalle": "Haz clic en ella y elige qué enseñar",
			"icono": BuildManager._find_buildable_by_id(RecepcionManager.VITRINA).icon, "ir": func():
				Engine.get_main_loop().get_first_node_in_group("zone_camera").goto_zone(&"recepcion")
				RecepcionManager.vitrina = vit[0]
				UIManager.open(&"vitrina")}
	if ZoneExpansionManager.can_expand():
		return {"titulo": "Amplía el patio", "detalle": "Más sitio y cosas nuevas que recoger, por %s" \
				% NumFormat.short(ZoneExpansionManager.get_next_cost()), "icono": _glifo("tab_upgrade"), "panel": &"upgrades"}
	if not falta.is_empty():
		return falta
	if IdleAutomationManager.ganada(&"craft") and not IdleAutomationManager.ganada(&"upgrade"):
		var mejor: Workstation = null
		for e in Engine.get_main_loop().get_nodes_in_group("workstations"):
			if e is Workstation and e.current_level < Workstation.MAX_LEVEL and (mejor == null or e.upgrade_cost < mejor.upgrade_cost):
				mejor = e
		if mejor != null and mejor.upgrade_cost <= hay:
			return {"titulo": "Mejora: %s" % RecipeHints._station_name(mejor.station_type), "icono": _glifo("tab_upgrade"),
				"detalle": "Irá más rápido, por %s" % NumFormat.short(mejor.upgrade_cost),
				"plan": {"paso": &"esperar", "estacion": mejor}}
	return {}
