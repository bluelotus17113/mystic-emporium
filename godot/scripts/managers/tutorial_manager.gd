extends Node
## La maga enseña la tienda en cuatro capítulos. Los dos primeros (abrir y vender) se
## hacen del tirón, sin clientes al azar. Los otros dos van a su ritmo mientras ya se
## juega: ella dice su frase una vez y el objetivo de arriba recuerda lo que toca.
## De paso, los botones del HUD aparecen cuando empiezan a servir (ver `abiertos`).
## La tarjeta la pinta scripts/ui/tutorial_overlay.gd y el resalte scripts/ui/foco.gd.

signal step_started(paso: int)
signal step_progress(current: int, target: int)  ## avance dentro de un paso de conteo
signal tutorial_finished
signal abierto(que: StringName)      ## se ha abierto un botón o una pestaña (&"" = todo)
signal repaso_pedido                 ## «Repetir el tutorial», desde Ajustes

## Para pagar los primeros edificios (caldero 80 + parcela 30). Solo en partida nueva.
const START_STIPEND: int = 100
const CAULDRON_ID: StringName = &"build_caldero"
const PARCEL_ID: StringName = &"build_generador_hierbas"
const LIBRARY_ID: StringName = &"build_biblioteca"
const PRIMER_ESTUDIO: StringName = &"research_alquimia_basica"
const HIERBAS: int = 3

## El número se guarda en la partida: los pasos nuevos, siempre al final.
enum Step { WELCOME, BUILD_CAULDRON, BUILD_PARCEL, COLLECT_HERBS, CRAFT_POWDER, DELIVER,
	LIBRARY, APPRENTICE, RESEARCH, PATIO, VILLA, DONE }

const CAPITULOS: Array[String] = ["Abrir la tienda", "La primera venta", "Crecer", "La villa"]
## `gesto` es la cara de la maga (Bocadillo); `abre`, lo que aparece al llegar al paso;
## `escena`, la de scripts/ui/escena.gd que abre el capítulo.
const PASOS: Array[Dictionary] = [
	{"cap": 0, "titulo": "Por fin en casa", "gesto": 1, "boton": "Vamos", "escena": &"llegada",
		"texto": "Ni caldero ni clientes, pero ya tenemos luz. ¿Me ayudas a abrir la tienda?"},
	{"cap": 0, "titulo": "Un caldero", "gesto": 0, "boton": "Elegir el caldero", "abre": [&"build"],
		"texto": "Sin caldero no hay pociones. Está en Comercio: elígelo y ponlo donde más te guste."},
	{"cap": 0, "titulo": "Un huerto", "gesto": 0, "boton": "Ir al patio",
		"texto": "Las hierbas crecen fuera, en el patio. Vamos a plantar una parcela."},
	{"cap": 0, "titulo": "La cosecha", "gesto": 1, "boton": "Ver la parcela", "pista": "Hierbas",
		"texto": "¡Mira, ya brota! Pulsa la parcela cada vez que asome el «!» y recoge tres hierbas."},
	{"cap": 1, "titulo": "La primera poción", "gesto": 2, "boton": "Ir al caldero", "abre": [&"inventory"], "escena": &"mostrador",
		"texto": "El duende cuida del huerto. Nosotros, al caldero: prepara Polvo Lunar y dale a Remover."},
	{"cap": 1, "titulo": "El primer cliente", "gesto": 2, "boton": "Ir al mostrador", "abre": [&"orders"],
		"texto": "¡Viene alguien! En cuanto llegue, pulsa su pedido, arriba a la derecha."},
	{"cap": 2, "titulo": "Una biblioteca", "gesto": 1, "boton": "Construirla", "abre": [&"album", &"recipe_book"], "escena": &"crecer",
		"texto": "He apuntado a nuestro primer cliente en el álbum. Ahora, a juntar monedas para la biblioteca."},
	{"cap": 2, "titulo": "La Aprendiz", "gesto": 3, "boton": "Contratarla", "abre": [&"shop", &"research"],
		"texto": "Los libros no se estudian solos. En Ayudantes hay una Aprendiz con muchas ganas."},
	{"cap": 2, "titulo": "Estudiar", "gesto": 0, "boton": "Elegir el libro",
		"texto": "Que empiece por Alquimia Básica. Pide unas hierbas y nos enseña una poción nueva."},
	{"cap": 3, "titulo": "Más patio", "gesto": 1, "boton": "Ampliarlo", "abre": [&"upgrades"], "escena": &"villa",
		"texto": "¡Ya sabemos otra receta! Lo que falta ahora es sitio: con más patio caben más parcelas."},
	{"cap": 3, "titulo": "La fuente", "gesto": 3, "boton": "Ir a verla", "abre": [&"villa"],
		"texto": "Ven, quiero enseñarte la villa. La fuente lleva años seca… ¿Y si la arreglamos nosotros?"},
]

## Lo que no abre ningún paso: con cuántas ventas aparece y qué dice ella. Las tres
## primeras las abre un paso; aquí están por si alguien va por otro lado.
const APERTURA: Array[Dictionary] = [
	{"id": &"shop", "ventas": 5}, {"id": &"upgrades", "ventas": 8}, {"id": &"villa", "ventas": 10},
	{"id": &"stats", "ventas": 3, "titulo": "Progreso", "gesto": 0,
		"texto": "He empezado a apuntar lo que vamos logrando, y algunas cosas tienen premio. Está en Archivo."},
	{"id": &"wardrobe", "ventas": 6, "titulo": "El armario", "gesto": 1,
		"texto": "He sacado mis vestidos del baúl. Están en Archivo, por si me quieres ver de otra manera."},
	{"id": &"isla", "ventas": 6, "ayudantes": 3, "titulo": "La isla", "gesto": 2,
		"texto": "Ya somos unos cuantos: podemos mandar a alguien a ver qué hay más allá del patio. Está en Comercio, en Isla."},
	{"id": &"siege", "ventas": 12, "titulo": "Los ogros", "gesto": 3,
		"texto": "Dicen que rondan ogros por el patio. Solo vienen si los retas tú, con el botón de Asedio."},
]
const RESPIRO: float = 25.0   ## segundos entre una novedad y la siguiente

var current_step: int = -1
var active: bool = false          ## capítulos 1 y 2: sin clientes al azar ni objetivo
var tutorial_done: bool = false
var saltado: bool = false
var en_escena: bool = false       ## hay una escena grande puesta o a punto de salir
var hablando: bool = false        ## la tarjeta de la maga está a la vista
## Los consejos de la primera vez (scripts/ui/consejos.gd) se guardan aquí.
var consejos_vistos: Array = []
var sin_consejos: bool = false
## Botones y pestañas a la vista. Las partidas de antes del tutorial nuevo no guardan
## la lista: en ellas está todo abierto.
var abiertos: Array[StringName] = []
var todo_abierto: bool = true
var _acum: float = 0.0
var _calma: float = 0.0


func _ready() -> void:
	InventoryManager.item_changed.connect(_on_item_changed)
	OrderManager.order_completed.connect(_on_order_completed)
	BuildManager.placement_completed.connect(func(b: BuildableData, _p):
		# El modo obra sigue abierto por si quieres otra copia; aquí toca seguir con lo demás.
		if b.id == pide_construir() or current_step == Step.LIBRARY and b.id == LIBRARY_ID:
			BuildManager.exit_build_mode.call_deferred()
		_comprobar.call_deferred())
	IdleAutomationManager.ayuda_ganada.connect(func(_k): abrir(&"auto"))
	# Lo que se abre por atajo o desde un enlace también cuenta: nadie se queda fuera.
	UIManager.panel_opened.connect(func(p: StringName):
		abrir(p)
		if p == &"villa" and current_step == Step.VILLA:
			_advance())
	# Si se va sin su pedido, vuelve otro: sin él no se puede terminar.
	OrderManager.queue_changed.connect(func():
		if active and current_step == Step.DELIVER:
			_pedido_del_tutorial.call_deferred())


func start() -> void:
	if tutorial_done:
		return
	InventoryManager.add_coins(START_STIPEND)
	# Nada de clientes mientras se aprende a construir, recoger y fabricar.
	OrderManager.auto_generate = false
	todo_abierto = false
	abiertos.clear()
	abierto.emit(&"")
	active = true
	current_step = Step.WELCOME
	_duende(false)
	if not SaveManager.es_diagnostico():
		var i: Intro = Intro.poner(get_tree())
		if i != null:
			await i.fin
		# La escena ya da la bienvenida: al acabar, directos al taller.
		if await _escenificar(PASOS[0].escena):
			ir()
		return
	_emit_current()


func skip() -> void:
	saltado = true
	if active:
		OrderManager.auto_generate = true
	active = false
	current_step = Step.DONE
	tutorial_done = true
	_duende(true)
	todo_abierto = true
	abierto.emit(&"")
	tutorial_finished.emit()


func get_save_state() -> Dictionary:
	var d: Dictionary = {
		"tutorial_done": tutorial_done,
		"consejos": consejos_vistos.duplicate(),
		"sin_consejos": sin_consejos,
		"paso": current_step if active or en_guia() else -1,
	}
	if not todo_abierto:
		d["abiertos"] = abiertos.duplicate()
	return d


func load_save_state(data: Dictionary) -> void:
	tutorial_done = bool(data.get("tutorial_done", false))
	consejos_vistos = data.get("consejos", []).duplicate()
	sin_consejos = bool(data.get("sin_consejos", false))
	todo_abierto = not data.has("abiertos")
	abiertos.assign(data.get("abiertos", []).map(func(x): return StringName(x)))
	abierto.emit(&"")
	# Quien cerró a mitad sigue por donde iba.
	var paso: int = int(data.get("paso", -1))
	active = not tutorial_done and paso >= 0
	current_step = paso if active or tutorial_done and paso >= Step.LIBRARY else -1
	if active:
		OrderManager.auto_generate = false
	if current_step >= 0:
		_entrar.call_deferred()


## ¿Capítulos 3 y 4? Ya se juega de verdad y esto solo acompaña.
func en_guia() -> bool:
	return current_step >= Step.LIBRARY and current_step < Step.DONE


func paso() -> Dictionary:
	return PASOS[current_step] if current_step >= 0 and current_step < Step.DONE else {}


# ── lo que se ve en el HUD ────────────────────────────────────────────────

func esta_abierto(que: StringName) -> bool:
	return todo_abierto or que in abiertos


func abrir(que: StringName) -> void:
	if not esta_abierto(que):
		abiertos.append(que)
		abierto.emit(que)


func _process(delta: float) -> void:
	_acum += delta
	_calma -= delta
	if _acum < 0.5:
		return
	_acum = 0.0
	if en_guia():
		_comprobar()
	elif active and not BuildManager.is_active():
		# Si ha demolido lo que hacía falta, se vuelve a ese paso.
		if current_step == Step.CRAFT_POWDER and not _hay_estacion(GameEnums.StationType.CAULDRON):
			current_step = Step.BUILD_CAULDRON
			_emit_current()
		elif current_step == Step.COLLECT_HERBS and parcela() == null:
			current_step = Step.BUILD_PARCEL
			_emit_current()
	if not todo_abierto and not active and not hablando and not en_escena and _calma <= 0.0 and UIManager.get_active_panel_name() == &"":
		_novedad()


func _novedad() -> void:
	var ventas: int = StatsManager.get_stat("orders_completed")
	for a in APERTURA:
		if esta_abierto(a.id) or ventas < a.ventas \
				or get_tree().get_nodes_in_group("workers").size() < int(a.get("ayudantes", 0)):
			continue
		abrir(a.id)
		_calma = RESPIRO
		if a.has("texto"):
			Tarjeta.mostrar(get_tree().current_scene.get_node_or_null("UICanvas"), a.titulo, [a.texto], "", Callable(), a.gesto)
		return


# ── los pasos ─────────────────────────────────────────────────────────────

func _pedido_del_tutorial() -> void:
	if active and current_step == Step.DELIVER and OrderManager.get_active_count() == 0:
		OrderManager.generate_tutorial_order(&"polvo_lunar")


func _hay_estacion(tipo: int) -> bool:
	return not WorkstationManager.get_by_type(tipo).is_empty()


func _hay_ayudante(tipo: int) -> bool:
	return get_tree().get_nodes_in_group("workers").any(func(w): return is_instance_valid(w) and int(w.worker_type) == tipo)


## ¿Está hecho lo que pide el paso, ahora o de antes?
func _ya_hecho() -> bool:
	match current_step:
		Step.BUILD_CAULDRON:
			return _hay_estacion(GameEnums.StationType.CAULDRON)
		Step.BUILD_PARCEL:
			return parcela() != null
		Step.COLLECT_HERBS:
			return InventoryManager.items.get(&"hierba_lunar", 0) >= HIERBAS
		Step.CRAFT_POWDER:
			return InventoryManager.items.get(&"polvo_lunar", 0) >= 1
		Step.LIBRARY:
			return _hay_estacion(GameEnums.StationType.ARCANE_LIBRARY)
		Step.APPRENTICE:
			return _hay_ayudante(GameEnums.WorkerType.APPRENTICE)
		Step.RESEARCH:
			return not ResearchManager._completed.is_empty()
		Step.PATIO:
			return ZoneExpansionManager.natural_level > 0
	return false


func _comprobar() -> void:
	if (active or en_guia()) and _ya_hecho():
		_advance()


func parcela() -> Node2D:
	for g in get_tree().get_nodes_in_group("generators"):
		if is_instance_valid(g) and g.resource_type == GameEnums.ResourceType.HERB:
			return g
	return null


## Lo que construir en este paso; el menú de obra enseña solo eso.
func pide_construir() -> StringName:
	return &"" if not active else CAULDRON_ID if current_step == Step.BUILD_CAULDRON \
			else PARCEL_ID if current_step == Step.BUILD_PARCEL else &""


## La sala donde se hace el paso; &"" si da igual.
func zona() -> StringName:
	match current_step:
		Step.BUILD_CAULDRON, Step.CRAFT_POWDER, Step.LIBRARY: return &"taller"
		Step.BUILD_PARCEL, Step.COLLECT_HERBS: return &"natural"
		Step.DELIVER: return &"recepcion"
	return &""


## Lleva a donde se hace el paso actual y abre lo que haga falta.
func ir() -> void:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var donde: StringName = zona()
	if donde != &"" and (cam.exterior or cam.get_current_zone().name != donde):
		var lejos: bool = donde == &"natural" or cam.get_current_zone().name == &"natural"
		cam.goto_zone(donde)
		if lejos:
			await cam.zone_changed
	match current_step:
		Step.WELCOME:
			advance_welcome()
			cam.goto_zone(&"taller")
		Step.BUILD_CAULDRON, Step.BUILD_PARCEL, Step.LIBRARY:
			UIManager.open(&"build")
		Step.CRAFT_POWDER:
			var c: Array = WorkstationManager.get_by_type(GameEnums.StationType.CAULDRON)
			if not c.is_empty():
				WorkstationManager.workstation_clicked.emit(c[0])
		Step.APPRENTICE:
			UIManager.open(&"shop")
		Step.RESEARCH:
			UIManager.open(&"research")
		Step.PATIO:
			UIManager.open(&"upgrades")
		Step.VILLA:
			UIManager.close_active()
			cam.mirar_villa(VillaDatos.ORIGEN + VillaDatos.FUENTE * 2.0)
			await get_tree().create_timer(3.0).timeout
			if current_step == Step.VILLA:
				_advance()


## El paso de ahora como objetivo de la pantalla. `se_puede`: solo si ya se puede hacer;
## si no, lo que falta. {} cuando no hay nada que decir.
func objetivo(se_puede: bool) -> Dictionary:
	if not en_guia():
		return {}
	var d: Dictionary = {"titulo": paso().titulo, "icono": Guia._glifo("tab_workers"), "ir": ir}
	var falta: int = 0
	match current_step:
		Step.LIBRARY:
			var b: BuildableData = BuildManager._find_buildable_by_id(LIBRARY_ID)
			falta = b.cost
			d.icono = b.icon
			d.detalle = "Ya puedes construirla, en el taller"
		Step.APPRENTICE:
			falta = Contratos.precio_de(GameEnums.WorkerType.APPRENTICE)
			d.detalle = "Contrátala: es quien estudia en la biblioteca"
		Step.RESEARCH:
			var r: ResearchData = ResearchManager._find_by_id(PRIMER_ESTUDIO)
			d.icono = Guia._glifo("research")
			d.detalle = "Tienes todo lo que pide Alquimia Básica"
			if ResearchManager.get_active() != null:
				d.detalle = "La Aprendiz está en ello"
			else:
				falta = r.coin_cost
				for q in ResearchManager.get_required_items_for(r):
					if not q.ok and q.item != null and falta <= InventoryManager.arcane_coins:
						if se_puede:
							return {}
						d.plan = Guia.plan(q.item, q.qty)
						d.detalle = Guia.frase(d.plan)
						d.icono = q.item.icon
						d.erase("ir")
		Step.PATIO:
			falta = ZoneExpansionManager.get_next_cost()
			d.icono = Guia._glifo("tab_upgrade")
			d.detalle = "Ya puedes ampliarlo"
		Step.VILLA:
			d.icono = Guia._glifo("tab_villa")
			d.detalle = "La maga quiere enseñarte la villa"
	if falta > InventoryManager.arcane_coins:
		if se_puede:
			return {}
		d.detalle = "Vende pociones para juntar %d monedas (llevas %d)" % [falta, InventoryManager.arcane_coins]
	return d


func _on_item_changed(item: ItemData, qty: int) -> void:
	if not active or item == null:
		return
	if current_step == Step.COLLECT_HERBS and item.id == &"hierba_lunar":
		step_progress.emit(mini(qty, HIERBAS), HIERBAS)
	_comprobar.call_deferred()


func _on_order_completed(_o: OrderData) -> void:
	if active and current_step == Step.DELIVER:
		_advance()


func advance_welcome() -> void:
	if active and current_step == Step.WELCOME:
		_advance()


## Lo usa la tarjeta al entrar en escena, por si el paso ya estaba en marcha.
func emit_current_step() -> void:
	if (active or en_guia()) and get_tree().get_first_node_in_group("intro") == null:
		_emit_current()


func _advance() -> void:
	current_step += 1
	if current_step == Step.LIBRARY:   # abierta la tienda: a partir de aquí se juega
		active = false
		tutorial_done = true
		OrderManager.auto_generate = true
	if current_step >= Step.DONE:
		_calma = RESPIRO
		tutorial_finished.emit()
		if not SaveManager.es_diagnostico():
			_escenificar(&"final", VillaManager.siguiente().get("nombre", "la fuente").to_lower())
		return
	_entrar(not SaveManager.es_diagnostico())


## `con_escena`: al llegar jugando. Al cargar una partida a medias basta la tarjeta.
func _entrar(con_escena: bool = false) -> void:
	if paso().is_empty():
		return
	_duende(not active or current_step > Step.COLLECT_HERBS)
	if _ya_hecho():
		_abrir_lo_del_paso()
		_comprobar.call_deferred()
		return
	# Con el panel de lo que se acaba de hacer delante no se la ve hablar.
	if current_step in [Step.DELIVER, Step.RESEARCH, Step.VILLA]:
		UIManager.close_active()
	if current_step == Step.DELIVER:
		_pedido_del_tutorial()
	elif current_step == Step.APPRENTICE and Contratos.precio_de(GameEnums.WorkerType.APPRENTICE) <= 0:
		Contratos._renovar()   # la bolsa de hoy no traía ninguna
	if con_escena and paso().has("escena") and not await _escenificar(paso().escena):
		return
	_emit_current()


## La maga en grande, en cuanto no se interrumpa nada. Falso si mientras tanto el paso
## ya es otro (se ha hecho o se ha saltado).
func _escenificar(cual: StringName, dato: String = "") -> bool:
	var era: int = current_step
	var e: Escena = null
	en_escena = true
	while e == null:
		await get_tree().create_timer(0.8).timeout
		if current_step != era:
			en_escena = false
			return false
		if UIManager.get_active_panel_name() == &"" and not BuildManager.is_active() and not SiegeManager.is_active() \
				and not get_tree().paused and not WindowController.is_compact() \
				and get_tree().get_first_node_in_group("intro") == null:
			e = Escena.poner(get_tree(), cual, dato)
	await e.fin
	en_escena = false
	return current_step == era


func _abrir_lo_del_paso() -> void:
	for q in paso().get("abre", []):
		abrir(q)


func _emit_current() -> void:
	_abrir_lo_del_paso()
	step_started.emit(current_step)


## El duende de la casa no se deja ver hasta que hay huerto que cuidar.
func _duende(si: bool) -> void:
	for w in get_tree().get_nodes_in_group("workers"):
		if not is_instance_valid(w) or int(w.worker_type) != GameEnums.WorkerType.DUENDE:
			continue
		var estaba: bool = w.process_mode != Node.PROCESS_MODE_DISABLED
		w.process_mode = Node.PROCESS_MODE_INHERIT if si else Node.PROCESS_MODE_DISABLED
		w.modulate.a = 1.0 if si else 0.0
		if si and not estaba and parcela() != null:
			w.global_position = parcela().global_position + Vector2(70, 26)
			VFXManager.play(VFXManager.FX.UPGRADE, w.global_position + Vector2(0, -20))
			AudioManager.play_named(&"villa_hola")
			FloatingText.spawn(w, "¡Déjame a mí!", UIPalette.OK)
