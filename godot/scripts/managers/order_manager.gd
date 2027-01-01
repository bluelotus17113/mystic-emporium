extends Node
## Permite hasta MAX_ACTIVE_ORDERS pedidos activos. Cada pedido tiene su propio
## cliente NPC. La UI elige cuál entregar (por defecto el primero entregable).

signal order_generated(order: OrderData)
signal order_completed(order: OrderData)
signal order_expired(order: OrderData)
signal customer_arrived(customer)
signal queue_changed
signal venta_cobrada(cliente: Node2D, monedas: int)

const BASE_CAPACITY: int = 1
## ponytail: capacidad = base + sillas colocadas. Mantengo `MAX_ACTIVE_ORDERS` como compat
## por si algún consumer lo lee directo (HUD, etc.); ahora apunta a _get_capacity().
const MAX_ACTIVE_ORDERS: int = 1  # deprecated, lee `get_capacity()`

class ActiveOrder:
	var data: OrderData
	var customer: Node = null
	var counter_slot: int = -1
	var chair: Node = null  ## CustomerChair asignada (null = espera en counter slot)
	var skin: StringName = &""   ## quién viene (se decide al llegar y se guarda)
	var apartado: bool = false   ## se le entrega solo en cuanto llegue
	var completed: bool = false  ## guard contra doble entrega mientras el cliente camina al exit


var _possible_orders: Array[OrderData] = []
var _active: Array[ActiveOrder] = []
## Probabilidad de que el siguiente sea un conocido que viene a por lo de siempre.
const HABITUAL_CHANCE: float = 0.28
## Y de que sea alguien que no sabe qué pedir (ver Misterios). De uno en uno.
const MISTERIO_CHANCE: float = 0.14
const PROPINA_MISTERIO: float = 1.5
var misterio_abierto: ActiveOrder = null   ## el que enseña el panel
var _ultimo_misterio: StringName = &""

# Wired by game_bootstrap at scene load.
var customer_scene: PackedScene = null
var spawn_point: Node2D = null
var counter_point: Node2D = null
var exit_point: Node2D = null

@export var auto_generate: bool = true
@export var time_between_orders: float = 8.0
var _timer: float = 0.0


func set_catalog(catalog: Array[OrderData]) -> void:
	_possible_orders = catalog.duplicate()


func _process(delta: float) -> void:
	if not auto_generate or _possible_orders.is_empty():
		return
	if _active.size() >= get_capacity():
		return
	_timer += delta
	if _timer >= time_between_orders * _rhythm_mult():
		_timer = 0.0
		generate_new_order()


## Ritmo del día (reloj real): rush de mañana, tarde normal, noche floja.
func _rhythm_mult() -> float:
	var t: float = CalendarManager.time_of_day
	if t < 0.28: return 2.2      # madrugada: casi cerrado
	elif t < 0.42: return 0.6    # mañana: afluencia
	elif t < 0.68: return 1.0    # mediodía/tarde
	elif t < 0.82: return 1.4    # atardecer baja
	return 2.0                   # noche floja


func get_capacity() -> int:
	return BASE_CAPACITY + EmporiumUpgradeManager.aforo_extra() + get_tree().get_nodes_in_group("customer_chairs").size()


func _find_free_chair() -> Node:
	for c in get_tree().get_nodes_in_group("customer_chairs"):
		if is_instance_valid(c) and not c.occupied:
			return c
	return null


const PROCEDURAL_CHANCE: float = 0.4  ## 40% de las órdenes son generadas al vuelo

func generate_new_order() -> OrderData:
	if _active.size() >= get_capacity():
		return null
	var order_data: OrderData = null
	var skin: StringName = _habitual_libre() if randf() < HABITUAL_CHANCE else &""
	var con_encargo: Array = AlbumManager.con_encargo().filter(func(s): return not esta_dentro(s))
	if not con_encargo.is_empty() and randf() < HABITUAL_CHANCE:
		skin = con_encargo.pick_random()
		order_data = _pedido_de_encargo(skin)
		if order_data == null:
			skin = &""
	elif skin != &"":
		order_data = _pedido_de(_find_item_by_id(AlbumManager.favorito(skin)))
		order_data.display_name = "Lo de siempre, para %s" % AlbumManager.nombre(skin)
	if randf() < OGROS_CHANCE and SiegeManager.en_paz() and not esta_dentro(MIGAS):
		var grande: OrderData = _pedido_de_ogros()
		if grande != null:
			skin = MIGAS
			order_data = grande
	if order_data == null and randf() < MISTERIO_CHANCE and not TutorialManager.active:
		order_data = pedido_misterio()
	if order_data == null:
		var antojo: ItemData = RecepcionManager.antojo()
		if antojo != null:
			order_data = _pedido_de(antojo)
			order_data.display_name = "Lo ha visto en el escaparate: %s" % antojo.display_name
	# ponytail: 40% procedurales si hay recetas unlocked, 60% catálogo fijo.
	# Si no hay catálogo Y no hay recetas, no spawnea nada.
	if order_data == null and randf() < PROCEDURAL_CHANCE:
		order_data = _make_procedural_order()
	if order_data == null:
		# Filtrar catálogo por reputación Y por items que el jugador puede obtener.
		# Sin el filtro de obtainable, aparecen pedidos de items con recetas
		# locked (el jugador no tiene cómo entregarlos).
		var eligible: Array[OrderData] = []
		var rep: int = InventoryManager.reputation
		for o in _possible_orders:
			if o == null or o.min_reputation > rep:
				continue
			if not _is_orderable(o.requested_item):
				continue
			eligible.append(o)
		if not eligible.is_empty():
			order_data = eligible.pick_random()
	if order_data == null:
		return null
	var entry := ActiveOrder.new()
	entry.data = order_data
	entry.skin = skin
	entry.counter_slot = _next_free_slot()
	_active.append(entry)
	_spawn_customer_for(entry)
	order_generated.emit(order_data)
	queue_changed.emit()
	print("[Order] New: %s (slot %d)" % [order_data.display_name, entry.counter_slot])
	return order_data


## Fuerza un cliente que pide 1 unidad del item indicado. Lo usa el tutorial
## para que el primer cliente pida justo lo que acabas de craftear (sin azar,
## sin pedidos imposibles). Ignora auto_generate a propósito.
func generate_tutorial_order(item_id: StringName) -> OrderData:
	if _active.size() >= get_capacity():
		return null
	var item: ItemData = _find_orderable_item(item_id)
	if item == null:
		return null
	var data := OrderData.new()
	data.id = StringName("tutorial_%s" % item_id)
	data.display_name = "Tu primer cliente"
	data.requested_item = item
	data.requested_quantity = 1
	data.tier = maxi(1, item.tier)
	data.coin_reward = int(item.base_value * (1.0 + data.tier * 0.3))
	data.reputation_reward = maxi(1, data.tier)
	data.time_limit = 0.0  # sin límite: es el tutorial
	data.min_reputation = 0
	var entry := ActiveOrder.new()
	entry.data = data
	entry.counter_slot = _next_free_slot()
	_active.append(entry)
	_spawn_customer_for(entry, true)
	order_generated.emit(data)
	queue_changed.emit()
	print("[Order] Tutorial: 1 x %s (slot %d)" % [item.display_name, entry.counter_slot])
	return data


## Busca el ItemData de una receta unlocked por id de salida (para el pedido guiado).
func _find_orderable_item(item_id: StringName) -> ItemData:
	for r in RecipeManager.get_unlocked_recipes():
		if r != null and r.output_item != null and r.output_item.id == item_id:
			return r.output_item
	return null


func _next_free_slot() -> int:
	var used: Array[int] = []
	for a in _active:
		used.append(a.counter_slot)
	for i in get_capacity():
		if not used.has(i):
			return i
	return 0


func _spawn_customer_for(entry: ActiveOrder, cerca: bool = false) -> void:
	if customer_scene == null or spawn_point == null or counter_point == null or exit_point == null:
		return
	var c = customer_scene.instantiate()
	if c == null:
		return
	spawn_point.get_parent().add_child(c)
	# ponytail: si hay silla libre, el cliente va a esa silla concreta; si no, slot del counter.
	var chair := _find_free_chair()
	var target_point: Node2D = counter_point
	var counter_offset := Vector2.ZERO
	if chair != null:
		chair.reserve()
		entry.chair = chair
		target_point = chair
	else:
		# Repartidos ante el mostrador: izquierda, derecha y cada vez más afuera.
		var lado: float = -1.0 if entry.counter_slot % 2 == 0 else 1.0
		counter_offset = Vector2(lado * (30.0 + 52.0 * floorf(entry.counter_slot / 2.0)), -10.0)
	if entry.skin == &"":
		entry.skin = _alguien(entry.data.tier)
	c.set("skin_name", entry.skin)
	c.setup(entry.data, target_point, exit_point)
	c.venir(cerca)
	c.set("counter_offset", counter_offset)
	c.arrived_at_counter.connect(_on_customer_arrived)
	c.left.connect(_on_customer_left.bind(entry))
	c.expired.connect(_on_customer_expired.bind(entry))
	entry.customer = c
	# ponytail: el cliente vive en Recepción — añadir al grupo recepcion_visual
	# para que solo se vea cuando el camera está en esa zona.
	c.add_to_group("recepcion_visual")
	var cam = get_tree().get_first_node_in_group("zone_camera")
	if cam != null and cam.has_method("get_current_zone"):
		c.visible = cam.get_current_zone().name != &"natural"   # taller y recepción se ven juntos


const HISTORY_LIMIT: int = 12
var _history: Array = []  # [{item_id, item_name, qty, coin, rep, personality, tier, delivered, ts}]


func _on_customer_arrived(customer) -> void:
	customer_arrived.emit(customer)
	for i in _active.size():
		if _active[i].customer == customer and _active[i].apartado:
			try_complete_at(i)
			return


## Lo que hace el botón de entregar: a quien aún viene por la calle se le deja apartado.
func entregar(entry: ActiveOrder) -> bool:
	if is_instance_valid(entry.customer) and entry.customer.de_camino() \
			and InventoryManager.get_item_count(entry.data.requested_item) >= entry.data.requested_quantity:
		if not entry.apartado:
			entry.apartado = true
			NotificationManager.post("Apartado: se lo lleva en cuanto llegue")
		return true
	return try_complete_at(_active.find(entry))


func _on_customer_expired(customer, entry: ActiveOrder) -> void:
	# Solo registramos como perdido si el customer realmente NO recibió su pedido.
	# entry.completed se setea ANTES de que el customer empiece a irse contento.
	if entry == null or entry.completed or entry.data.misterio != &"":
		return   # por escuchar no se pierde nada
	_record_history(entry, false)
	if _active.has(entry):
		order_expired.emit(entry.data)


func _record_history(entry: ActiveOrder, delivered: bool) -> void:
	if entry == null or entry.data == null or entry.data.requested_item == null:
		return
	var pers_id: String = "normal"
	if entry.customer != null and is_instance_valid(entry.customer) and "personality" in entry.customer:
		pers_id = String(entry.customer.personality.id)
	_history.push_front({
		"item_id": String(entry.data.requested_item.id),
		"item_name": entry.data.requested_item.display_name,
		"qty": entry.data.requested_quantity,
		"coin": entry.data.coin_reward,
		"rep": entry.data.reputation_reward,
		"personality": pers_id,
		"tier": entry.data.tier,
		"delivered": delivered,
		"ts": Time.get_unix_time_from_system(),
	})
	while _history.size() > HISTORY_LIMIT:
		_history.pop_back()


func get_history() -> Array:
	return _history.duplicate()


func _on_customer_left(_customer, entry: ActiveOrder) -> void:
	# El cliente llegó al exit point. Si la orden ya fue marcada como completed,
	# la entry ya fue removida en try_complete_at — esto es un no-op.
	if entry.chair != null and is_instance_valid(entry.chair):
		entry.chair.release()
		entry.chair = null
	if _active.has(entry):
		_active.erase(entry)
		queue_changed.emit()


func get_active_orders() -> Array:
	return _active.duplicate()


func get_active_count() -> int:
	return _active.size()


func get_current_order() -> OrderData:
	# Compat shim: devuelve la primera orden activa NO completada.
	for a in _active:
		if not a.completed and a.data != null and a.data.misterio == &"":
			return a.data
	return null


func get_current_customer():
	for a in _active:
		if not a.completed and a.customer != null and a.data.misterio == &"":
			return a.customer
	return null


func find_deliverable_order_index(solo_esperando: bool = false) -> int:
	# Devuelve el indice del order entregable de mayor tier (VIPs primero).
	# A igual tier, gana el primero en cola (orden de llegada).
	var best_idx: int = -1
	var best_tier: int = -1
	for i in _active.size():
		var a: ActiveOrder = _active[i]
		if a.completed:
			continue
		if a.data == null or a.data.requested_item == null:
			continue
		if InventoryManager.get_item_count(a.data.requested_item) < a.data.requested_quantity:
			continue
		if solo_esperando and is_instance_valid(a.customer) and a.customer.state != GameEnums.WorkerState.WAITING:
			continue
		if a.data.tier > best_tier:
			best_tier = a.data.tier
			best_idx = i
	return best_idx


func try_complete_at(index: int) -> bool:
	if index < 0 or index >= _active.size():
		return false
	var entry: ActiveOrder = _active[index]
	if entry.completed:
		return false  # ya entregada, esperando que el cliente salga
	var order: OrderData = entry.data
	if order == null or order.requested_item == null:
		return false
	var needed: Array = [{"item": order.requested_item, "qty": order.requested_quantity}]
	# Marcar antes de consumir para que cualquier signal en cascada vea el estado correcto.
	entry.completed = true
	var mejores: Array = [0, 0]
	if InventoryManager.has_items(needed):
		mejores = InventoryManager.apartar_mejores(order.requested_item, order.requested_quantity)
	if not InventoryManager.consume_items(needed):
		entry.completed = false  # rollback: no había stock suficiente
		return false
	# Quitar de la cola activa inmediatamente — el cliente sigue caminando al exit
	# pero la orden ya no debe aparecer en get_active_orders/find_deliverable_order_index.
	_active.erase(entry)
	var coin_mult: float = EventManager.get_coin_multiplier()
	var rep_bonus: int = EventManager.get_rep_bonus()
	# ponytail: la personalidad del cliente stackea sobre el evento activo.
	var pers_coin: float = 1.0
	var pers_rep: float = 1.0
	if entry.customer != null and is_instance_valid(entry.customer) and entry.customer.has_method("get_coin_mult"):
		pers_coin = entry.customer.get_coin_mult()
		pers_rep = entry.customer.get_rep_mult()
	# Lo bien hecho se paga: +25% por cada unidad buena y +60% por cada perfecta.
	pers_coin *= 1.0 + (0.25 * mejores[0] + 0.6 * mejores[1]) / order.requested_quantity
	if mejores[1] == order.requested_quantity:
		rep_bonus += 1
	var antes: int = InventoryManager.arcane_coins
	InventoryManager.add_coins(int(order.coin_reward * coin_mult * pers_coin * EmporiumUpgradeManager.sale_multiplier()))
	InventoryManager.add_reputation(int((order.reputation_reward + rep_bonus) * pers_rep * EmporiumUpgradeManager.rep_multiplier()))
	if entry.customer != null and is_instance_valid(entry.customer):
		_spawn_reaction_emoji(entry.customer.global_position, "♥", Color(1.0, 0.45, 0.55))
		var cobrado: int = InventoryManager.arcane_coins - antes
		venta_cobrada.emit(entry.customer, cobrado)
		StatsManager.apuntar_venta(AlbumManager.nombre(entry.skin), order.requested_item.display_name, cobrado)
		var regala: bool = AlbumManager.record(entry.skin, order.requested_item, entry.customer.personality.id)
		entry.customer.celebrar(_regalo_de(entry.skin) if regala else null)
	if es_encargo(order):
		AlbumManager.cerrar_encargo(entry.skin)
	if counter_point != null:
		VFXManager.play(VFXManager.FX.COINS, counter_point.global_position)
	AudioManager.play_named(&"order_complete")
	# ponytail: queue_changed primero para que _refresh_all del HUD pinte el siguiente
	# pedido (o "Order: —") ANTES de que _on_order_completed muestre "✓ entregada".
	# Invertido causaba que el feedback de entrega se borrara en el mismo frame.
	_record_history(entry, true)
	queue_changed.emit()
	order_completed.emit(order)
	print("[Order] Completed → +%d coins (queue=%d)" % [order.coin_reward, _active.size()])
	return true


func try_complete_current() -> bool:
	# Compat shim: intenta entregar el primer pedido entregable.
	var idx: int = find_deliverable_order_index(true)
	if idx == -1:
		return false
	return try_complete_at(idx)


func reset_for_prestige() -> void:
	# Despawn cualquier cliente activo y limpia la cola.
	for entry in _active:
		if entry.customer != null and is_instance_valid(entry.customer):
			entry.customer.queue_free()
		if entry.chair != null and is_instance_valid(entry.chair):
			entry.chair.release()
	_active.clear()
	_timer = 0.0
	queue_changed.emit()


func expire_order(entry: ActiveOrder) -> void:
	if entry == null or not _active.has(entry):
		return
	order_expired.emit(entry.data)
	if entry.customer != null and is_instance_valid(entry.customer):
		entry.customer.leave()


func _is_orderable(item: ItemData) -> bool:
	# La Estrella es el final del juego y el farol ya tiene dueño: no los encarga nadie.
	return item != null and item.id not in [EndingManager.LEGENDARY_ITEM_ID, &"farol_cordillera"] and _can_craft_now(item)


## ¿El jugador puede PRODUCIR este item AHORA con lo que tiene? No basta con que
## exista la receta: también debe tener construida la estación que la crea y ser
## capaz de producir toda la cadena de ingredientes. Así los clientes solo piden
## cosas que realmente se pueden entregar. Recursivo con tope de profundidad para
## no colgarse con cadenas/ciclos.
func _can_craft_now(item: ItemData, depth: int = 0) -> bool:
	if item == null:
		return false
	# Se recoge en el patio y hay dónde. La categoría del ítem no sirve para saberlo:
	# muchos de los que se fabrican vienen marcados como PRIMARY.
	if Guia.hay_fuente(item):
		return true
	if IslaManager.bioma_de(item) != &"":
		return InventoryManager.get_item_count(item) > 0 or not IslaManager._gente().is_empty()
	if depth > 6:
		return false
	for r in RecipeManager.get_unlocked_recipes():
		if r == null or r.output_item == null or r.output_item.id != item.id:
			continue
		# La estación que hace esta receta debe existir en la tienda.
		if r.required_station_type != GameEnums.StationType.NONE \
				and WorkstationManager.get_by_type(r.required_station_type).is_empty():
			continue
		# Y cada ingrediente debe ser producible a su vez.
		var all_ok: bool = true
		for pair in r.get_ingredient_pairs():
			if pair.item == null or not _can_craft_now(pair.item, depth + 1):
				all_ok = false
				break
		if all_ok:
			return true
	return false


func esta_dentro(skin: StringName) -> bool:
	return skin in _dentro()


## Quién hay en la tienda: los de los pedidos y los que solo miran.
func _dentro() -> Array:
	return _active.map(func(a): return a.skin) + get_tree().get_nodes_in_group("curiosos").map(func(c): return c.skin_name)


## El encargo que toca en la historia de alguien: lo más valioso que ya sepas hacer
## para su capítulo. Paga el doble. null si aún no puedes con ninguno.
func _pedido_de_encargo(skin: StringName) -> OrderData:
	var cap: int = AlbumManager.encargo(skin)
	var pool: Array = RecipeManager.get_unlocked_recipes().filter(func(r):
		return r.output_item != null and r.output_item.tier <= cap + 3 and _is_orderable(r.output_item)).map(
		func(r): return r.output_item)
	if pool.is_empty():
		return null
	pool.sort_custom(func(a, b): return a.base_value > b.base_value)
	var d: OrderData = _pedido_de(pool[absi(hash("%s%d" % [skin, cap])) % mini(4, pool.size())])
	d.id = StringName("proc_encargo_%d_%s" % [cap, skin])
	d.display_name = "Encargo de %s" % AlbumManager.nombre(skin)
	d.requested_quantity = 1
	d.coin_reward = int(d.requested_item.base_value * (1.0 + d.tier * 0.3) * 2.0)
	d.reputation_reward += 2 * cap
	return d


static func es_encargo(o: OrderData) -> bool:
	return o != null and String(o.id).begins_with("proc_encargo")


## Un conocido que no esté ya en la cola y cuyo pedido de siempre se pueda hacer.
func _habitual_libre() -> StringName:
	var dentro: Array = _dentro()
	var libres: Array = AlbumManager.fichas.keys().filter(func(s):
		return s not in dentro and _is_orderable(_find_item_by_id(AlbumManager.favorito(s))))
	return &"" if libres.is_empty() else libres.pick_random()


const VECINO_CHANCE: float = 0.3


## Quién viene a por un pedido cualquiera: alguien que no esté ya dentro.
func _alguien(tier: int) -> StringName:
	var dentro: Array = _dentro()
	var grupo: Array = (CustomerAI.VIP_POOL if tier >= 2 else CustomerAI.NPC_POOL).map(
		func(p: String) -> StringName: return StringName(p.get_file().get_basename()))
	var libres: Array = grupo.filter(func(s): return s not in dentro)
	# El escaparate llama a los suyos.
	if randf() < RecepcionManager.tiron():
		var suyos: Array = Temas.T[RecepcionManager.tema].gente.filter(func(s): return s not in dentro)
		if not suyos.is_empty():
			return suyos.pick_random()
	# Los vecinos que han vuelto a la villa compran aquí a menudo.
	var vecinos: Array = VillaManager.vueltos().filter(func(s): return s not in dentro)
	if not vecinos.is_empty() and randf() < VECINO_CHANCE:
		return vecinos.pick_random()
	return (grupo if libres.is_empty() else libres).pick_random()


## Regalo de un amigo: unas unidades de algún material. Devuelve qué trajo.
func _regalo_de(skin: StringName) -> ItemData:
	var opciones: Array = GameEnums.ResourceType.values().map(
		func(t: int) -> ItemData: return ResourceManager.get_item_for_type(t)).filter(
		func(i: ItemData) -> bool: return i != null)
	if opciones.is_empty():
		return null
	var item: ItemData = opciones.pick_random()
	if not InventoryManager.add_item(item, 3):
		return null   # almacén lleno: se queda en el abrazo
	NotificationManager.post("%s te trajo un regalo: 3 × %s" % [AlbumManager.nombre(skin), item.display_name],
			NotificationManager.Kind.REWARD)
	return item


func _make_procedural_order() -> OrderData:
	# ponytail: construye OrderData al vuelo desde una receta unlocked.
	# qty 1-3 (los tiers altos pesan menos para no romper economía).
	var recipes: Array[RecipeData] = RecipeManager.get_unlocked_recipes()
	var pool: Array = []
	for r in recipes:
		if r == null or r.output_item == null:
			continue
		# Solo items que el jugador puede producir de verdad ahora mismo.
		if not _is_orderable(r.output_item):
			continue
		pool.append(r.output_item)
	if pool.is_empty():
		return null
	return _pedido_de(pool.pick_random())


const MIGAS := &"ogro_migas"
const OGROS_CHANCE: float = 0.08


## Migas baja con la lista de toda la cordillera: mucho de algo sencillo, y paga un cuarto más.
func _pedido_de_ogros() -> OrderData:
	var pool: Array = RecipeManager.get_unlocked_recipes().filter(func(r):
		return r.output_item != null and r.output_item.tier <= 2 and _is_orderable(r.output_item)).map(func(r): return r.output_item)
	if pool.is_empty():
		return null
	var d: OrderData = _pedido_de(pool.pick_random())
	d.display_name = "Para toda la cordillera: %s" % d.requested_item.display_name
	d.requested_quantity = randi_range(8, 12)
	d.coin_reward = int(d.requested_item.base_value * d.requested_quantity * (1.0 + d.tier * 0.3) * 1.25)
	d.reputation_reward += 4
	return d


## Alguien que cuenta lo que le pasa. null si hoy no se le podría arreglar a nadie.
func pedido_misterio() -> OrderData:
	if _active.any(func(a): return a.data.misterio != &""):
		return null
	var m: StringName = Misterios.uno(func(id): return _is_orderable(_find_item_by_id(id)), [_ultimo_misterio])
	if m == &"":
		return null
	_ultimo_misterio = m
	var d := OrderData.new()
	d.id = StringName("proc_misterio_%s" % m)
	d.misterio = m
	d.display_name = "No sabe qué pedir"
	return d


## Le das `item` a quien no sabía qué pedir. Si era eso, deja propina y se acuerda de ti
## el doble; si no, lo paga como cualquier pedido y se ríe.
func dar(entry: ActiveOrder, item: ItemData) -> bool:
	if not _active.has(entry) or entry.data.misterio == &"" or InventoryManager.get_item_count(item) < 1:
		return false
	var m: StringName = entry.data.misterio
	var bien: bool = Misterios.acierta(m, item)
	var d: OrderData = entry.data
	d.misterio = &""
	d.requested_item = item
	d.tier = maxi(1, item.tier)
	d.coin_reward = int(item.base_value * (1.0 + d.tier * 0.3) * (PROPINA_MISTERIO if bien else 1.0)) + (10 if bien else 0)
	d.reputation_reward = d.tier + (2 if bien else 0)
	if bien:
		AlbumManager.served[entry.skin] = AlbumManager.get_count(entry.skin) + 1
	AlbumManager.apuntar_misterio(m, item.id, bien)
	if not try_complete_at(_active.find(entry)):
		d.misterio = m
		d.requested_item = null
		return false
	if is_instance_valid(entry.customer):
		entry.customer._bocadillo(Misterios.en_dos(Misterios.M[m].bien if bien else Misterios.NO_ERA.pick_random()), 6.0)
	return true


func _pedido_de(item: ItemData) -> OrderData:
	var tier: int = max(1, item.tier)
	var max_qty: int = max(1, 4 - tier)
	var qty: int = randi() % max_qty + 1
	var data := OrderData.new()
	data.id = StringName("proc_%d_%s" % [Time.get_ticks_msec(), item.id])
	data.display_name = "Pedido espontáneo: %s" % item.display_name
	data.requested_item = item
	data.requested_quantity = qty
	data.tier = tier
	data.coin_reward = int(item.base_value * qty * (1.0 + tier * 0.3))
	data.reputation_reward = max(1, tier)
	data.time_limit = 0.0
	data.min_reputation = 0
	return data


func get_save_state() -> Dictionary:
	# Persiste timer + cada activa. Los clientes (nodos en escena) NO se serializan:
	# al cargar se respawnean desde spawn_point como recién llegados. Esto pierde
	# su posición de caminata pero conserva la orden y los rewards intactos.
	var active: Array = []
	for a in _active:
		if a == null or a.data == null:
			continue
		var item_id: String = ""
		if a.data.requested_item != null:
			item_id = String(a.data.requested_item.id)
		var is_proc: bool = String(a.data.id).begins_with("proc_")
		var entry := {
			"id": String(a.data.id),
			"slot": a.counter_slot,
			"completed": a.completed,
			"apartado": a.apartado,
			"is_procedural": is_proc,
			"skin": String(a.skin),
			"misterio": String(a.data.misterio),
		}
		if is_proc:
			entry["item_id"] = item_id
			entry["display_name"] = a.data.display_name
			entry["qty"] = a.data.requested_quantity
			entry["coin"] = a.data.coin_reward
			entry["rep"] = a.data.reputation_reward
			entry["tier"] = a.data.tier
			entry["time_limit"] = a.data.time_limit
			entry["min_rep"] = a.data.min_reputation
		active.append(entry)
	return {"timer": _timer, "active": active, "history": _history.duplicate()}


func load_save_state(data: Dictionary) -> void:
	# Limpiar estado actual (clientes residuales + entradas) antes de restaurar.
	for entry in _active:
		if entry.customer != null and is_instance_valid(entry.customer):
			entry.customer.queue_free()
		if entry.chair != null and is_instance_valid(entry.chair):
			entry.chair.release()
	_active.clear()
	_timer = float(data.get("timer", 0.0))
	_history = data.get("history", []).duplicate()
	for entry in data.get("active", []):
		var order_data: OrderData = null
		if bool(entry.get("is_procedural", false)):
			order_data = _rebuild_procedural(entry)
		else:
			var oid := StringName(entry.get("id", ""))
			for o in _possible_orders:
				if o != null and o.id == oid:
					order_data = o
					break
		if order_data == null:
			continue
		var ao := ActiveOrder.new()
		ao.data = order_data
		ao.counter_slot = _next_free_slot()   # los guardados antiguos los traen repetidos
		ao.completed = bool(entry.get("completed", false))
		ao.apartado = bool(entry.get("apartado", false))
		ao.skin = StringName(entry.get("skin", ""))
		_active.append(ao)
		# Respawnear cliente solo si la pipeline ya fue cableada y no estaba completed.
		if not ao.completed and customer_scene != null and spawn_point != null:
			_spawn_customer_for(ao, true)
	queue_changed.emit()
	_quitar_imposibles.call_deferred()   # con el patio y las estaciones ya puestos


## Partidas de antes: había clientes pidiendo cosas que aún no se podían hacer. Se
## van sin contar como pedido perdido.
func _quitar_imposibles() -> void:
	for a in _active.duplicate():
		var i: ItemData = a.data.requested_item
		if a.data.misterio != &"" or _can_craft_now(i) or InventoryManager.get_item_count(i) >= a.data.requested_quantity:
			continue
		_active.erase(a)
		if is_instance_valid(a.customer):
			a.customer.queue_free()
		if is_instance_valid(a.chair):
			a.chair.release()
	queue_changed.emit()


func _rebuild_procedural(entry: Dictionary) -> OrderData:
	var item_id := StringName(entry.get("item_id", ""))
	var item: ItemData = _find_item_by_id(item_id)
	var m := StringName(entry.get("misterio", ""))
	if item == null and not Misterios.M.has(m):
		return null
	var d := OrderData.new()
	d.misterio = m
	d.id = StringName(entry.get("id", ""))
	d.display_name = entry.get("display_name", "")
	d.requested_item = item
	d.requested_quantity = int(entry.get("qty", 1))
	d.coin_reward = int(entry.get("coin", 0))
	d.reputation_reward = int(entry.get("rep", 0))
	d.tier = int(entry.get("tier", 1))
	d.time_limit = float(entry.get("time_limit", 0.0))
	d.min_reputation = int(entry.get("min_rep", 0))
	return d


func _find_item_by_id(id: StringName) -> ItemData:
	for o in _possible_orders:
		if o != null and o.requested_item != null and o.requested_item.id == id:
			return o.requested_item
	for r in RecipeManager.get_all_recipes():
		if r == null:
			continue
		if r.output_item != null and r.output_item.id == id:
			return r.output_item
		for pair in r.get_ingredient_pairs():
			var ing: ItemData = pair.get("item")
			if ing != null and ing.id == id:
				return ing
	return null


func _spawn_reaction_emoji(world_pos: Vector2, emoji: String, color: Color) -> void:
	var scene: Node = get_tree().current_scene
	if scene == null:
		return
	var label := Label.new()
	label.text = emoji
	label.add_theme_font_size_override(&"font_size", 32)
	label.modulate = color
	label.z_index = 100
	label.position = world_pos + Vector2(-10, -52)
	scene.add_child(label)
	var tw := label.create_tween().set_parallel(true)
	tw.tween_property(label, "position:y", label.position.y - 36, 1.4) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(label, "modulate:a", 0.0, 1.4) \
		.set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_IN)
	tw.chain().tween_callback(label.queue_free)
