extends Node
## La recepción como tienda: el encanto de lo que la decora, el aspecto de la sala según
## la reputación, las vitrinas y la gente que entra solo a mirar.
## Todo suma: una sala vacía funciona igual que siempre.

signal vendido(cliente: Node2D, monedas: int)   ## desde una vitrina
signal cambio   ## otro aspecto de sala u otro grado de encanto

const GRADOS: Array = [
	{"nombre": "Sobria", "desde": 0, "paciencia": 0.0, "propina": 0.0},
	{"nombre": "Acogedora", "desde": 20, "paciencia": 0.1, "propina": 0.12},
	{"nombre": "Encantadora", "desde": 60, "paciencia": 0.2, "propina": 0.2},
	{"nombre": "De cuento", "desde": 120, "paciencia": 0.35, "propina": 0.3},
]
const ASPECTOS: Array = [
	{"nombre": "Puesto humilde", "reputacion": 0},
	{"nombre": "Tienda con solera", "reputacion": 300},
	{"nombre": "Gran emporio", "reputacion": 3000},
]
const PARTE_PROPINA: float = 0.2      ## de lo cobrado
## Con una, dos o tres vitrinas a juego con el tema (ver Temas): a cuántos atrae.
const TIRON: Array[float] = [0.0, 0.35, 0.5, 0.65]
const VITRINA: StringName = &"deco_display_case"

var encanto: int = 0
var mejor_reputacion: int = 0         ## la sala no encoge aunque baje la reputación
var mejor_grado: int = 0              ## para felicitar una sola vez
var vitrina: Vitrina = null           ## la que tiene abierta el panel
var tema: StringName = &""            ## el del escaparate
var _nivel: int = 1
var _grado: int = 0
var _acum: float = 0.0
var _curioso_en: float = 20.0


func _ready() -> void:
	OrderManager.venta_cobrada.connect(_propina)
	BuildManager.placement_completed.connect(func(_b, _p): recontar.call_deferred())
	BuildManager.building_demolished.connect(func(_c, _r): recontar.call_deferred())


func _process(delta: float) -> void:
	_acum += delta
	if _acum >= 1.0:   # también se mueven y se copian cosas
		_acum = 0.0
		recontar()
	if not OrderManager.auto_generate or TutorialManager.active:
		return
	_curioso_en -= delta
	if _curioso_en <= 0.0:
		_curioso_en = randf_range(25.0, 50.0) * OrderManager._rhythm_mult()
		if get_tree().get_nodes_in_group("curiosos").size() < aforo_curiosos():
			entra_curioso()


func nivel() -> int:
	return _nivel


func grado() -> int:
	return _grado


func paciencia() -> float:
	return GRADOS[_grado].paciencia


## Lo que falta para el siguiente grado; 0 si ya es el último.
func falta() -> int:
	return 0 if _grado == GRADOS.size() - 1 else int(GRADOS[_grado + 1].desde) - encanto


## Lo que suma un mueble: lo caro más, pero con la raíz, para que diez cosas sencillas
## valgan más que una cara.
static func encanto_de(b: BuildableData) -> int:
	if b == null or not b.is_decorative:
		return 0
	return clampi(roundi(sqrt(b.cost) / 2.0), 1, 10) + (5 if b.id == VITRINA else 0)


func recontar() -> void:
	var cuantos: Dictionary = {}
	var total: int = 0
	var suelo: Rect2 = GridManager.get_zone_rect(GameEnums.ZoneType.RECEPTION)
	var pared: Rect2 = GridManager.get_wall_rect(GameEnums.ZoneType.RECEPTION)
	for celda in BuildManager._grid_buildable_lookup:
		var p: Vector2 = GridManager.grid_to_world(celda)
		if not suelo.has_point(p) and not pared.has_point(p):
			continue
		var id: StringName = BuildManager._grid_buildable_lookup[celda]
		var n: int = cuantos.get(id, 0)
		cuantos[id] = n + 1
		if n < 5:   # repetir vale la mitad cada vez: que no compense llenarla de lo mismo
			total += encanto_de(BuildManager._find_buildable_by_id(id)) >> n
	encanto = total
	var g: int = 0
	for i in GRADOS.size():
		if encanto >= GRADOS[i].desde:
			g = i
	mejor_reputacion = maxi(mejor_reputacion, InventoryManager.reputation)
	var a: int = 1
	for i in ASPECTOS.size():
		if mejor_reputacion >= ASPECTOS[i].reputacion:
			a = i + 1
	if g == _grado and a == _nivel:
		return
	if a > _nivel:
		NotificationManager.post("La recepción crece: %s" % ASPECTOS[a - 1].nombre.to_lower(), NotificationManager.Kind.REWARD)
	if g > mejor_grado:
		mejor_grado = g
		NotificationManager.post("La recepción ya es %s: esperan más y dejan propina" % GRADOS[g].nombre.to_lower(),
				NotificationManager.Kind.REWARD)
	_grado = g
	_nivel = a
	cambio.emit()


## Las vitrinas puestas de verdad en la recepción (ni fantasmas de obra ni las del taller).
func vitrinas() -> Array:
	return get_tree().get_nodes_in_group("vitrinas").filter(func(v): return v.en_la_sala())


## 0..1: con qué fuerza llama el escaparate. Solo cuenta lo que se enseña y hay.
func tiron() -> float:
	if tema == &"":
		return 0.0
	return TIRON[mini(TIRON.size() - 1, vitrinas().filter(func(v): return Temas.casa(tema, v.item) and disponible(v.item) > 0).size())]


func poner_tema(t: StringName) -> void:
	tema = t
	cambio.emit()


## Lo que pediría alguien que se ha parado en el escaparate, o null.
func antojo() -> ItemData:
	if randf() >= tiron():
		return null
	var l: Array = Temas.T[tema].cosas.map(OrderManager._find_item_by_id).filter(OrderManager._is_orderable)
	return null if l.is_empty() else l.pick_random()


## Unidades que se pueden vender sin quitárselas a quien ya las ha pedido.
func disponible(item: ItemData) -> int:
	if item == null:
		return 0
	var n: int = InventoryManager.get_item_count(item)
	for o in OrderManager.get_active_orders():
		if o.data != null and o.data.requested_item != null and o.data.requested_item.id == item.id:
			n -= o.data.requested_quantity
	return maxi(0, n)


## El doble que vendiéndolo desde la bolsa, y menos que un pedido.
func precio(item: ItemData) -> int:
	return maxi(1, int(item.base_value * EmporiumUpgradeManager.sale_multiplier()))


func vender(v: Vitrina, cliente: CustomerAI) -> bool:
	var item: ItemData = v.item
	if disponible(item) < 1 or not InventoryManager.remove_item(item, 1):
		return false
	var antes: int = InventoryManager.arcane_coins
	InventoryManager.add_coins(precio(item) * (2 if cliente.especial else 1))
	var cobrado: int = InventoryManager.arcane_coins - antes
	StatsManager.apuntar_venta(AlbumManager.nombre(cliente.skin_name), item.display_name, cobrado)
	VFXManager.play(VFXManager.FX.COINS, v.global_position)
	v.vendida()
	vendido.emit(cliente, cobrado)
	return true


func _propina(cliente: Node2D, cobrado: int) -> void:
	if randf() >= GRADOS[_grado].propina:
		return
	var extra: int = maxi(1, int(cobrado * PARTE_PROPINA))
	InventoryManager.devolver_monedas(extra)
	if cliente is CustomerAI:
		cliente._bocadillo("Quédate el cambio: +%s" % NumFormat.short(extra))


func aforo_curiosos() -> int:
	return 1 + int(vitrinas().any(func(v): return disponible(v.item) > 0)) + int(_grado >= 2)


## Alguien que entra a mirar, sin pedido. Con la sala bien puesta, a veces es alguien
## importante, que paga el doble.
func entra_curioso(cerca: bool = false) -> CustomerAI:
	if OrderManager.customer_scene == null or OrderManager.spawn_point == null:
		return null
	var c: CustomerAI = OrderManager.customer_scene.instantiate()
	c.especial = _grado >= 2 and randf() < (0.25 if _grado == 2 else 0.5)
	c.skin_name = OrderManager._alguien(2 if c.especial else 1)
	OrderManager.spawn_point.get_parent().add_child(c)
	c.setup(null, OrderManager.counter_point, OrderManager.exit_point)
	c.venir(cerca)
	c.add_to_group("curiosos")
	c.add_to_group("recepcion_visual")
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	c.visible = cam == null or cam.get_current_zone().name != &"natural"
	return c


## Sitios que apetece mirar, barajados: {pos, tipo, nodo, mira}. `mira` es hacia dónde
## se queda vuelto. Delante, las vitrinas con género.
func paradas(quien: CustomerAI) -> Array:
	var l: Array = []
	for b in SalaRecepcion.BUTACAS:
		if not get_tree().get_nodes_in_group("customers").any(func(c): return c != quien and c.butaca == b):
			l.append({"pos": b, "tipo": &"butaca", "nodo": null, "mira": &"down"})
	l.append({"pos": SalaRecepcion.FUEGO + Vector2(randf_range(-30, 30), 24), "tipo": &"fuego", "nodo": null, "mira": &"up"})
	l.append({"pos": SalaRecepcion.ESTANTE + Vector2(0, 24), "tipo": &"mirar", "nodo": null, "mira": &"up"})
	var sala: Rect2 = GridManager.get_zone_rect(GameEnums.ZoneType.RECEPTION)
	for g in get_tree().get_nodes_in_group("pets"):
		if sala.has_point(g.global_position):
			l.append({"pos": g.global_position + Vector2(22, 2), "tipo": &"gato", "nodo": g, "mira": &"side"})
	for c in get_tree().get_nodes_in_group("customers"):
		if c != quien and c._ruta.is_empty() and c.state != GameEnums.WorkerState.LEAVING and sala.has_point(c.global_position):
			l.append({"pos": c.global_position + Vector2(30, 0), "tipo": &"charla", "nodo": c, "mira": &"side"})
			break
	l.shuffle()
	var v: Array = vitrinas()
	v.shuffle()
	v.sort_custom(func(a, b): return disponible(a.item) > 0 and disponible(b.item) == 0)
	for i in mini(2, v.size()):
		l.insert(i, {"pos": v[i].global_position + Vector2(0, 34), "tipo": &"vitrina", "nodo": v[i], "mira": &"up"})
	return l


func get_save_state() -> Dictionary:
	var v: Array = []
	for n in get_tree().get_nodes_in_group("vitrinas"):
		if n.item != null and not n.is_in_group("build_ghost"):
			var c: Vector2i = GridManager.world_to_grid(n.global_position)
			v.append({"x": c.x, "y": c.y, "item": String(n.item.id)})
	return {"reputacion": mejor_reputacion, "grado": mejor_grado, "vitrinas": v, "tema": String(tema)}


## Después de BuildManager, que es quien vuelve a poner las vitrinas.
func load_save_state(data: Dictionary) -> void:
	mejor_reputacion = maxi(int(data.get("reputacion", 0)), InventoryManager.reputation)
	mejor_grado = int(data.get("grado", 0))
	tema = StringName(data.get("tema", ""))
	if not Temas.T.has(tema):
		tema = &""
	for e in data.get("vitrinas", []):
		var n = GridManager._occupied.get(Vector2i(int(e.x), int(e.y)))
		if is_instance_valid(n) and n is Vitrina:
			n.poner(OrderManager._find_item_by_id(StringName(e.item)))
	# Al cargar no se felicita por lo que ya estaba.
	_nivel = 1
	for i in ASPECTOS.size():
		if mejor_reputacion >= ASPECTOS[i].reputacion:
			_nivel = i + 1
	recontar()
	cambio.emit()
