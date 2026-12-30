extends Node
## Tutorial guiado build-first: el jugador empieza con una tienda casi vacía y
## el tutorial le hace COLOCAR sus primeros objetos (caldero, parcela) para
## enseñar el modo construcción, y luego recolectar → craftear → vender.
## Cada paso espera un evento (señal) para avanzar. tutorial_done se persiste;
## no vuelve a aparecer una vez completado o saltado.

signal step_started(step_index: int, title: String, message: String, hint: String)
signal step_progress(current: int, target: int)  ## avance dentro de un paso de conteo
signal tutorial_finished

## Estipendio inicial para poder pagar los primeros edificios del tutorial
## (caldero 80 + parcela 30 = 110). Solo se otorga en partida nueva.
const START_STIPEND: int = 100
const CAULDRON_ID: StringName = &"build_caldero"
const PARCEL_ID: StringName = &"build_generador_hierbas"

enum Step {
	WELCOME,         # bienvenida; usuario pulsa "Empezar"
	BUILD_CAULDRON,  # colocar el Caldero (enseña el modo construcción)
	BUILD_PARCEL,    # colocar una Parcela de Hierbas en el Patio Natural
	COLLECT_HERBS,   # esperar a tener 3+ Hierba Lunar (las recoge el Duende)
	CRAFT_POWDER,    # esperar a tener 1+ Polvo Lunar
	DELIVER,         # esperar a completar 1 pedido
	DONE
}

const TOTAL_STEPS: int = Step.DONE  # 6
const STEP_DATA: Array = [
	# title, message, hint
	["El Emporio Místico", "La maga acaba de heredar una tienda vacía. En cinco pasos la tendrás abierta.", ""],
	["Un caldero", "Sin caldero no hay pociones. Va en el Taller: elígelo en Construir y suéltalo donde la flecha.", "Coloca 1 Caldero"],
	["Una parcela", "Las hierbas crecen fuera, en el Patio Natural. Planta allí una Parcela de Hierbas.", "Coloca 1 Parcela"],
	["La cosecha", "Tu duende ya sabe lo que tiene que hacer: recogerá las hierbas según crezcan. Tú también puedes, con un clic.", "Hierbas Lunares"],
	["La primera poción", "Haz clic en el Caldero y prepara Polvo Lunar con lo que ha traído.", "Fabrica 1 Polvo Lunar"],
	["El primer cliente", "Alguien viene justo a por eso. Cuando esté en el mostrador, pulsa su pedido arriba a la derecha.", "Entrega el pedido"],
]

var current_step: int = -1
var active: bool = false
var tutorial_done: bool = false
## Los consejos de la primera vez (scripts/ui/consejos.gd) se guardan aquí.
var consejos_vistos: Array = []
var sin_consejos: bool = false


func start() -> void:
	if tutorial_done:
		return
	# Estipendio para costear los primeros edificios (solo partida nueva).
	InventoryManager.add_coins(START_STIPEND)
	# Silenciar clientes hasta el paso de atender: nada de pedidos al azar
	# (ni imposibles) mientras el jugador aprende a construir/recolectar/craftear.
	OrderManager.auto_generate = false
	active = true
	current_step = Step.WELCOME
	_emit_current()


func skip() -> void:
	OrderManager.auto_generate = true  # reanudar clientes normales
	active = false
	current_step = Step.DONE
	tutorial_done = true
	tutorial_finished.emit()


func get_save_state() -> Dictionary:
	return {
		"tutorial_done": tutorial_done,
		"consejos": consejos_vistos.duplicate(),
		"sin_consejos": sin_consejos,
		"paso": current_step if active else -1,
	}


func load_save_state(data: Dictionary) -> void:
	tutorial_done = bool(data.get("tutorial_done", false))
	consejos_vistos = data.get("consejos", []).duplicate()
	sin_consejos = bool(data.get("sin_consejos", false))
	# Quien cerró a mitad sigue por donde iba.
	var paso: int = int(data.get("paso", -1))
	if not tutorial_done and paso >= 0:
		active = true
		OrderManager.auto_generate = false
		current_step = paso
		_entrar.call_deferred()


func _ready() -> void:
	InventoryManager.item_changed.connect(_on_item_changed)
	OrderManager.order_completed.connect(_on_order_completed)
	BuildManager.placement_completed.connect(_on_placement_completed)
	# Si se va sin su pedido, vuelve otro: sin él no se puede terminar.
	OrderManager.queue_changed.connect(func():
		if active and current_step == Step.DELIVER:
			_pedido_del_tutorial.call_deferred())


func _pedido_del_tutorial() -> void:
	if active and current_step == Step.DELIVER and OrderManager.get_active_count() == 0:
		OrderManager.generate_tutorial_order(&"polvo_lunar")


## Lo que pide el paso, si ya está hecho de antes.
func _ya_hecho() -> bool:
	match current_step:
		Step.BUILD_CAULDRON:
			return not WorkstationManager.get_by_type(GameEnums.StationType.CAULDRON).is_empty()
		Step.BUILD_PARCEL:
			return get_tree().get_nodes_in_group("generators").any(func(g):
				return is_instance_valid(g) and g.resource_type == GameEnums.ResourceType.HERB)
		Step.COLLECT_HERBS:
			return InventoryManager.items.get(&"hierba_lunar", 0) >= 3
		Step.CRAFT_POWDER:
			return InventoryManager.items.get(&"polvo_lunar", 0) >= 1
	return false


## Lo que construir en este paso; el menú de obra lo resalta.
func pide_construir() -> StringName:
	return &"" if not active else CAULDRON_ID if current_step == Step.BUILD_CAULDRON \
			else PARCEL_ID if current_step == Step.BUILD_PARCEL else &""


## Lleva a donde se hace el paso actual y abre lo que haga falta.
func ir() -> void:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	match current_step:
		Step.WELCOME:
			advance_welcome()
			cam.goto_zone(&"taller")
		Step.BUILD_CAULDRON, Step.BUILD_PARCEL:
			var zona: StringName = &"taller" if current_step == Step.BUILD_CAULDRON else &"natural"
			if cam.get_current_zone().name != zona:
				cam.goto_zone(zona)
				await cam.zone_changed
			UIManager.open(&"build")
		Step.COLLECT_HERBS:
			cam.goto_zone(&"natural")
		Step.CRAFT_POWDER:
			cam.goto_zone(&"taller")
			var c: Array = WorkstationManager.get_by_type(GameEnums.StationType.CAULDRON)
			if not c.is_empty():
				WorkstationManager.workstation_clicked.emit(c[0])
		Step.DELIVER:
			cam.goto_zone(&"recepcion")


func _on_item_changed(item: ItemData, qty: int) -> void:
	if not active or item == null:
		return
	if current_step == Step.COLLECT_HERBS and item.id == &"hierba_lunar":
		step_progress.emit(mini(qty, 3), 3)
		if qty >= 3:
			_advance()
	elif current_step == Step.CRAFT_POWDER and item.id == &"polvo_lunar":
		step_progress.emit(mini(qty, 1), 1)
		if qty >= 1:
			_advance()


func _on_order_completed(_o: OrderData) -> void:
	if active and current_step == Step.DELIVER:
		_advance()


func _on_placement_completed(b: BuildableData, _pos: Vector2) -> void:
	if not active or b == null:
		return
	if current_step == Step.BUILD_CAULDRON and b.id == CAULDRON_ID:
		_advance()
	elif current_step == Step.BUILD_PARCEL and b.id == PARCEL_ID:
		_advance()


func advance_welcome() -> void:
	if active and current_step == Step.WELCOME:
		_advance()


## Re-emite el paso actual. Lo usa el overlay al entrar en escena por si el
## tutorial ya arrancó (call_deferred) antes de que conectara la señal.
func emit_current_step() -> void:
	if active and current_step >= 0 and current_step < Step.DONE:
		_emit_current()


func _advance() -> void:
	current_step += 1
	if current_step >= Step.DONE:
		active = false
		tutorial_done = true
		OrderManager.auto_generate = true  # reanudar clientes normales al terminar
		tutorial_finished.emit()
		return
	# Al llegar al paso de atender: ahora sí llega UN cliente, y pide justo lo
	# que acabas de craftear (Polvo Lunar). "Oh, llegó un cliente, atendámoslo."
	_entrar()


func _entrar() -> void:
	if current_step == Step.DELIVER:
		_pedido_del_tutorial()
	_emit_current()
	if _ya_hecho():
		_advance.call_deferred()


func _emit_current() -> void:
	var data: Array = STEP_DATA[current_step]
	step_started.emit(current_step, data[0], data[1], data[2])
