extends Node
## Comprueba clientela, ausencia, cuentas del día y pesca (solo con `-- --testvida`).
## Arranque de diagnóstico: SaveManager no escribe nada.

var _fallos: int = 0


func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--testvida"):
		queue_free()
		return
	await get_tree().create_timer(2.0).timeout
	InventoryManager.max_capacity = 2000   # la partida de prueba viene con la bolsa llena
	OrderManager.auto_generate = false
	IdleAutomationManager.auto_orders = false
	# `--parte=1` a `4`: solo esa, para pasarlas a la vez. Sin él, todo.
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var toca := func(n: int) -> bool:
		return args.has("--parte=%d" % n) or not range(1, 5).any(func(k): return args.has("--parte=%d" % k))
	if toca.call(1):
		_clientela()
		_ausencia()
		_calendario()
		await _venta()
		await _letreros()
		await _puerta()
		await _llegadas()
		await _recepcion()
		await _misterios()
		_escaparate()
		await _ogros()
		await _mismo_punto()
	if toca.call(2):
		await _pesca()
		_isla()
		await _niebla()
		await _lugares()
		await _sonido()
	if toca.call(4):
		await _vinculos()
		await _mascotas()
		await _paseos()
	if toca.call(3):
		_estudios()
		await _expediciones()
		await _cosecha()
		await _villa()
		await _tejado()
		_recetas()
		_economia()
		_ritmo()
		await _toque()
		await _taller()
		await _taller_sala()
		await _biblioteca()
		_encargos()
		_ayudas()
		await _criterio()
		await _restaurar()
		_pedido_explicado()
		_partida_nueva()
		_auditoria()
		_gestos()
		await _reacciones()
		await _companero()
		await _tutorial()
	print("\n[test] %s (%d fallos)\n" % ["TODO OK" if _fallos == 0 else "CON FALLOS", _fallos])
	get_tree().quit(0 if _fallos == 0 else 1)


func _ok(que: String, bien: bool, detalle = "") -> void:
	print("[test] %s %s %s" % ["ok   " if bien else "FALLO", que, detalle])
	if not bien:
		_fallos += 1


func _clientela() -> void:
	var guardado: Dictionary = AlbumManager.get_save_state()
	var hierba: ItemData = load("res://data/items/hierba_lunar.tres")
	AlbumManager.load_save_state({})
	var regalos: Array = []
	for i in 30:
		if AlbumManager.record(&"npc_bardo", hierba, &"generous"):
			regalos.append(i + 1)
	_ok("regalo cada 10 visitas", regalos == [10, 20, 30], regalos)
	_ok("trato máximo y favorito", AlbumManager.trato(&"npc_bardo") == 3
			and AlbumManager.favorito(&"npc_bardo") == &"hierba_lunar")
	# Ida y vuelta por JSON, que es como llega del disco.
	var ida: Dictionary = JSON.parse_string(JSON.stringify(AlbumManager.get_save_state()))
	AlbumManager.load_save_state(ida)
	_ok("la ficha sobrevive al guardado", AlbumManager.get_count(&"npc_bardo") == 30
			and AlbumManager.fichas[&"npc_bardo"].caracter == "generous")
	# Una partida de antes, sin fichas: un solo regalo atrasado, no los tres.
	AlbumManager.load_save_state({"served": {"npc_rey": 34}})
	var atrasados: int = 0
	for i in 5:
		atrasados += int(AlbumManager.record(&"npc_rey", hierba, &"normal"))
	_ok("partida antigua: un regalo atrasado", atrasados == 1, atrasados)
	var sin_nombre: Array = (CustomerAI.NPC_POOL + CustomerAI.VIP_POOL).filter(
		func(p): return not AlbumManager.NOMBRES.has(StringName(p.get_file().get_basename())))
	_ok("todos tienen nombre", sin_nombre.is_empty(), sin_nombre)
	AlbumManager.load_save_state(guardado)


func _ausencia() -> void:
	_ok("cinco minutos no cuentan", Ausencia.aplicar(get_tree(), 300.0).is_empty())
	var hueco: int = InventoryManager.max_capacity - InventoryManager.get_total_count()
	var monedas: int = InventoryManager.arcane_coins
	var lineas: Array = Ausencia.aplicar(get_tree(), 90.0 * 3600.0)
	var metido: int = hueco - (InventoryManager.max_capacity - InventoryManager.get_total_count())
	print("[test]       ", lineas, " monedas +", InventoryManager.arcane_coins - monedas)
	_ok("nunca más de medio hueco", metido >= 0 and metido <= hueco / 2 + 1, "%d de %d" % [metido, hueco])
	_ok("hay resumen", not lineas.is_empty())
	var dia: float = Time.get_unix_time_from_system()
	_ok("días entre fechas", Ausencia.dias_entre(dia, dia) == 0
			and Ausencia.dias_entre(dia - 3.0 * 86400.0, dia) == 3 and Ausencia.dias_entre(dia + 90000.0, dia) == 0)


func _calendario() -> void:
	var mudos: Array = InventoryManager.items.keys().filter(func(k): return not InventoryManager.item_lookup.has(k))
	_ok("todo lo guardado tiene ficha", mudos.is_empty(), mudos)
	var d: int = CalendarManager.current_day
	CalendarManager.ponerse_al_dia(CalendarManager.DAYS_PER_SEASON)
	_ok("ocho días cambian la estación", CalendarManager.current_day == d + 8
			and CalendarManager.current_season == ((d + 7) / 8) % 4)


func _venta() -> void:
	OrderManager.reset_for_prestige()
	var hierba: ItemData = load("res://data/items/hierba_lunar.tres")
	InventoryManager.add_item(hierba, 5)
	AlbumManager.load_save_state({"served": {"npc_bardo": 9},
		"fichas": {"npc_bardo": {"favorito": "hierba_lunar", "caracter": "generous", "regalos": 0}}})
	var intentos: int = 0
	# También puede entrar por azar a por otra cosa: esperamos a «lo de siempre».
	while OrderManager.get_active_count() == 0 \
			or not OrderManager.get_active_orders()[0].data.display_name.begins_with("Lo de siempre"):
		OrderManager.reset_for_prestige()
		OrderManager.generate_new_order()
		intentos += 1
		if intentos > 200:
			break
	var e = OrderManager.get_active_orders()[0]
	_ok("el habitual vuelve a por lo suyo", e.data.requested_item.id == &"hierba_lunar"
			and e.customer.personality.id == &"generous", "tras %d clientes" % intentos)
	var estado: Dictionary = JSON.parse_string(JSON.stringify(OrderManager.get_save_state()))
	OrderManager.load_save_state(estado)
	e = OrderManager.get_active_orders()[0]
	_ok("al recargar vuelve la misma persona", e.skin == &"npc_bardo" and e.customer.skin_name == &"npc_bardo")
	var c: Node = e.customer
	var ventas: int = StatsManager.de_hoy("orders_completed")
	_ok("se entrega", OrderManager.try_complete_at(0))
	_ok("cuenta en el día", StatsManager.de_hoy("orders_completed") == ventas + 1
			and StatsManager.hoy().mejor.get("monedas", 0) > 0, StatsManager.hoy().mejor)
	_ok("trajo su regalo", int(AlbumManager.fichas[&"npc_bardo"].regalos) == 1)
	await get_tree().create_timer(2.5).timeout
	_ok("celebra y se va", not is_instance_valid(c) or c.state == GameEnums.WorkerState.LEAVING)


func _letreros() -> void:
	OrderManager.reset_for_prestige()
	var pedido: Dictionary = {"is_procedural": true, "id": "p", "item_id": "hierba_lunar", "slot": 0}
	OrderManager.load_save_state({"active": [pedido, pedido.duplicate()]})
	var o: Array = OrderManager.get_active_orders()
	_ok("cada cual en su sitio del mostrador", o.size() == 2 and o[0].counter_slot != o[1].counter_slot)
	# Cuatro más, todos encima unos de otros y uno hablando.
	for i in 4:
		var c: Node = OrderManager.customer_scene.instantiate()
		OrderManager.spawn_point.get_parent().add_child(c)
		c.skin_name = &"npc_rey"
		c.setup(o[0].data, OrderManager.counter_point, OrderManager.exit_point)
	var gente: Array = get_tree().get_nodes_in_group("customers")
	for i in gente.size():
		gente[i].set_physics_process(false)
		gente[i].visible = true
		gente[i]._ruta.clear()   # ya dentro, aunque estuviera llegando
		gente[i]._en_la_calle(false)
		gente[i].global_position = Vector2(-300 + i * 9, i * 11)
	gente[0]._bocadillo("Contigo da gusto.")
	await get_tree().create_timer(1.2).timeout
	var pisados: int = 0
	# Quien se está yendo lleva el suyo oculto: ese no cuenta.
	var cajas: Array = gente.filter(func(c): return c.label.visible).map(func(c):
		var r: Rect2 = c.label.get_global_rect()
		return r.merge(c._globo.get_global_rect()) if is_instance_valid(c._globo) else r)
	for i in cajas.size():
		for j in i:
			pisados += int(cajas[i].intersects(cajas[j]))
	_ok("los letreros no se pisan", pisados == 0 and gente.size() >= 6, "%d de %d clientes" % [pisados, gente.size()])
	for c in gente:
		c.queue_free()
	OrderManager.reset_for_prestige()


## La sala, el encanto, la vitrina y quien entra solo a mirar.
func _recepcion() -> void:
	var R := RecepcionManager
	OrderManager.reset_for_prestige()
	var sala: SalaRecepcion = get_tree().get_first_node_in_group("world_container").get_node("SalaRecepcion")
	var rep: int = InventoryManager.reputation
	var monedas: int = InventoryManager.arcane_coins
	var estado: Dictionary = R.get_save_state()
	var piezas: Array = []
	for r in [0, 300, 3000]:
		InventoryManager.reputation = r
		R.load_save_state({})
		piezas.append([R.nivel(), sala._retirables.size()])
	_ok("la sala crece con la reputación", piezas == [[1, 4], [2, 5], [3, 6]], piezas)
	InventoryManager.reputation = 0
	R.recontar()
	_ok("y no encoge si baja", R.nivel() == 3)
	# Colocar como lo hace quien juega: con sus reglas.
	var caso: BuildableData = BuildManager._find_buildable_by_id(R.VITRINA)
	BuildManager._current_buildable = caso
	InventoryManager.arcane_coins = 5000
	_ok("sobre el mostrador no se construye", BuildManager._placement_error(GridManager.world_to_grid(Vector2(-300, 40))) == "Ahí está el mostrador."
			and not BuildManager._is_valid_placement(GridManager.world_to_grid(Vector2(-300, 40))))
	var celda := Vector2i.MAX
	for x in range(-20, 3):
		if celda == Vector2i.MAX and BuildManager._is_valid_placement(Vector2i(x, 4)):
			celda = Vector2i(x, 4)
	BuildManager._current_buildable = null
	var antes: int = R.encanto
	var v: Vitrina = caso.scene.instantiate()
	BuildManager._object_parent().add_child(v)
	v.global_position = GridManager.grid_to_world(celda)
	BuildManager.register_prebuilt(v, v.global_position, caso.id, caso.cost)
	R.recontar()
	_ok("la vitrina suma encanto", v.en_la_sala() and R.encanto > antes, [antes, R.encanto])
	_ok("repetir suma menos", R.encanto_de(caso) >> 1 < R.encanto_de(caso))
	var joya: ItemData = load("res://data/items/amuleto_fenix.tres")   # nadie lo recoge ni lo fabrica solo
	InventoryManager.remove_item(joya, InventoryManager.get_item_count(joya))
	InventoryManager.add_item(joya, 2)
	v.poner(joya)
	var ida: Dictionary = JSON.parse_string(JSON.stringify(R.get_save_state()))
	v.poner(null)
	R.load_save_state(ida)
	_ok("lo que enseña sobrevive al guardado", v.item == joya)
	OrderManager.load_save_state({"active": [{"is_procedural": true, "id": "p", "item_id": "amuleto_fenix", "qty": 1}]})
	_ok("no vende lo que ya han pedido", R.disponible(joya) == 1)
	OrderManager.reset_for_prestige()
	# Un curioso de principio a fin.
	var c: CustomerAI = R.entra_curioso(true)   # el paseo largo ya lo mira _llegadas()
	c.especial = false
	c._medio = &"portal"
	c.move_speed = 160.0
	c._browse_points = [{"pos": v.global_position + Vector2(0, 34), "tipo": &"vitrina", "nodo": v, "mira": &"up"},
		{"pos": SalaRecepcion.BUTACAS[0], "tipo": &"butaca", "nodo": null, "mira": &"down"}]
	var paso: Dictionary = {}
	var cobros: Array = []
	var apunta := func(_c, m): cobros.append(m)
	R.vendido.connect(apunta)
	var t: float = 0.0
	while is_instance_valid(c) and t < 90.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if is_instance_valid(c):
			paso.pide = paso.get("pide", false) or c.label.visible
			paso.sentado = paso.get("sentado", false) or c._is_seated
			if c._browse_pause > 1.0:
				c._browse_pause = 1.0
	_ok("el curioso mira, se sienta y se va", not is_instance_valid(c) and paso.sentado and not paso.pide, "%.1f s" % t)
	var vendido: int = 2 - InventoryManager.get_item_count(joya)
	R.vendido.disconnect(apunta)
	_ok("si compra, paga", vendido in [0, 1] and cobros.size() == vendido and cobros.all(func(m): return m > 0), cobros)
	var otro: CustomerAI = R.entra_curioso()
	var hay: int = InventoryManager.arcane_coins
	_ok("vender en la vitrina cobra y descuenta", R.vender(v, otro) and InventoryManager.arcane_coins > hay
			and InventoryManager.get_item_count(joya) == 1 - vendido)
	InventoryManager.remove_item(joya, InventoryManager.get_item_count(joya))
	_ok("sin género no vende", not R.vender(v, otro))
	# Va a charlar con alguien que ya se ha marchado: cerraba el juego.
	var ido: CustomerAI = R.entra_curioso()
	otro._browse_points = [{"pos": otro.global_position, "tipo": &"charla", "nodo": ido, "mira": &"side"}]
	ido.free()
	otro._parar(true)
	otro._acabar_parada()
	_ok("si ya se ha ido, no pasa nada", otro._browse_points.is_empty())
	otro.free()
	# Los muebles de quien juega mandan sobre los de la sala.
	var estante: Sprite2D = sala._retirables[0][0]
	var tope := Node2D.new()
	add_child(tope)
	GridManager.place_object(sala._retirables[0][1][0], tope)
	sala._retirar()
	_ok("la sala se aparta de tus muebles", not estante.visible)
	GridManager.remove_object(sala._retirables[0][1][0])
	tope.free()
	sala._retirar()
	_ok("y vuelve al quitarlos", estante.visible)
	GridManager.remove_area(v)
	for d in [BuildManager._grid_buildable_lookup, BuildManager._grid_cost_lookup, BuildManager._grid_rotation_lookup]:
		d.erase(celda)
	v.free()
	InventoryManager.reputation = rep
	InventoryManager.arcane_coins = monedas
	R.mejor_reputacion = 0
	R.load_save_state(estado)


## Entra desde la calle, no cruza con la puerta cerrada ni el mostrador, y sale igual.
func _puerta() -> void:
	OrderManager.reset_for_prestige()
	var puerta: PuertaTienda = get_tree().get_first_node_in_group("puerta_tienda")
	OrderManager.load_save_state({"active": [{"is_procedural": true, "id": "p", "item_id": "hierba_lunar"}]})
	var c: CustomerAI = OrderManager.get_active_orders()[0].customer
	c.patience_seconds = 999.0
	c._patience_remaining = 999.0
	_ok("aparece en la calle", c.global_position.y < PuertaTienda.UMBRAL.y and c.z_index < -10 and not c.label.visible)
	var cerrada: int = 0
	var mesa: int = 0
	var t: float = 0.0
	var y: float = c.global_position.y
	while c.state == GameEnums.WorkerState.ARRIVING and t < 45.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		cerrada += int((y < PuertaTienda.UMBRAL.y) != (c.global_position.y < PuertaTienda.UMBRAL.y) and puerta.frame < 3)
		mesa += int(CustomerAI.MOSTRADOR.grow(-6.0).has_point(c.global_position))
		y = c.global_position.y
	_ok("entra y llega a su sitio", c.state == GameEnums.WorkerState.WAITING and c.label.visible and c.z_index >= 0, "%.1f s" % t)
	await get_tree().create_timer(1.0).timeout
	_ok("la puerta se cierra sola", puerta.frame == 0)
	c.move_speed = 160.0   # el paseo de vuelta es largo
	c.leave()
	t = 0.0
	while is_instance_valid(c) and t < 40.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if is_instance_valid(c):
			cerrada += int((y < PuertaTienda.UMBRAL.y) != (c.global_position.y < PuertaTienda.UMBRAL.y) and puerta.frame < 3
					and absf(c.global_position.x - PuertaTienda.UMBRAL.x) < 60.0)
			mesa += int(CustomerAI.MOSTRADOR.grow(-6.0).has_point(c.global_position))
			y = c.global_position.y
	_ok("sale a la calle y desaparece", not is_instance_valid(c) and OrderManager.get_active_count() == 0, "%.1f s" % t)
	_ok("nunca con la puerta cerrada ni por el mostrador", cerrada == 0 and mesa == 0, [cerrada, mesa])


## De fuera del pueblo a la tienda y vuelta: a pie por las calles, en escoba y por un portal.
func _llegadas() -> void:
	OrderManager.reset_for_prestige()
	for x in get_tree().get_nodes_in_group("customers"):
		x.free()
	Llegadas.entrada()
	_ok("se entra por los cuatro lados", Llegadas._entradas.all(func(l): return l.size() >= 2), Llegadas._entradas)
	var sala := Rect2(-1900, -130, 2100, 380)
	var malos: Array = []
	var largos: Array = []
	for lado in Llegadas._entradas:
		for e in lado:
			var r: Array[Vector2] = Llegadas.camino(e, Llegadas.PUERTA, false)
			var largo: float = 0.0
			for i in r.size() - 1:
				largo += r[i].distance_to(r[i + 1])
				if sala.has_point(r[i]) or sala.has_point(r[i].lerp(r[i + 1], 0.5)):
					malos.append([e, r[i]])
			largos.append(roundi(largo))
			if r.is_empty() or r[-1].distance_to(Llegadas.PUERTA) > 80.0:
				malos.append([e, "no llega"])
	_ok("ninguna calle cruza el edificio", malos.is_empty(), malos)
	_ok("vienen de lejos", largos.min() > 1000, largos)
	# Los seis a la vez: tres con pedido y tres que se arrepienten por el camino.
	var gente: Dictionary = {}
	var quienes: Array = [&"npc_aldeano", &"npc_archimago", &"npc_genio"]
	OrderManager.load_save_state({"active": quienes.map(func(q):
		return {"is_procedural": true, "id": "p", "item_id": "hierba_lunar", "skin": q})})
	InventoryManager.add_item(OrderManager.get_active_orders()[0].data.requested_item, 5)
	for a in OrderManager.get_active_orders():
		a.customer.free()
		OrderManager._spawn_customer_for(a)   # como uno nuevo, no como al cargar
		var c: CustomerAI = a.customer
		c._browse_points.clear()
		c.move_speed = 160.0
		gente[a.skin] = {"c": c, "a": a, "dentro": false, "cobra": 0.0, "fin": 0.0}
		_ok("%s: de camino se le aparta" % a.skin, c.de_camino() and OrderManager.entregar(a) and a.apartado, c._medio)
	_ok("apartar no es entregar", OrderManager.get_active_count() == 3 and OrderManager.find_deliverable_order_index(true) == -1)
	var idos: Array = []
	for q in quienes:
		var c: CustomerAI = OrderManager.customer_scene.instantiate()
		c.skin_name = q
		OrderManager.spawn_point.get_parent().add_child(c)
		c.setup(null, OrderManager.counter_point, OrderManager.exit_point)
		c.venir()
		c.move_speed = 160.0
		idos.append(c)
	await get_tree().create_timer(1.0).timeout
	for c in idos:
		c.leave()
	var t: float = 0.0
	while t < 60.0 and (gente.values().any(func(g): return g.fin == 0.0) or idos.any(func(c): return is_instance_valid(c))):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for g in gente.values():
			if is_instance_valid(g.c):
				g.dentro = g.dentro or (not g.c._fuera and g.c.z_index >= 0)
			elif g.fin == 0.0:
				g.fin = t
			if g.cobra == 0.0 and g.a not in OrderManager.get_active_orders():
				g.cobra = t
	for q in gente:
		var g: Dictionary = gente[q]
		_ok("%s: llega, se lo lleva y se va" % q, g.dentro and g.cobra > 0.0 and g.fin > g.cobra,
				"cobra a los %.0f s, fuera a los %.0f" % [g.cobra, g.fin])
	_ok("quien se arrepiente se marcha sin entrar", idos.all(func(c): return not is_instance_valid(c)))
	# Dos que se van a la vez, uno por cada lado, no se taponan en la puerta.
	var dos: Array = []
	for lado in [-50, 50]:
		var c: CustomerAI = OrderManager.customer_scene.instantiate()
		c.skin_name = &"npc_genio"
		OrderManager.spawn_point.get_parent().add_child(c)
		c.setup(null, OrderManager.counter_point, OrderManager.exit_point)
		c.global_position = OrderManager.exit_point.global_position + Vector2(lado, 90)
		c.move_speed = 90.0
		c.leave()
		dos.append(c)
	await get_tree().create_timer(5.0).timeout
	_ok("dos que salen a la vez no se taponan", dos.all(func(c): return not is_instance_valid(c) or c._yendose))
	for c in dos:
		if is_instance_valid(c):
			c.free()


## La isla y sus biomas: nada de lo guardado queda en el agua, y se anda sin cruzar roca.
func _isla() -> void:
	var pradera: Rect2 = ZoneExpansionManager.pradera_rect()
	_ok("la pradera no se ha movido", pradera == Rect2(-9440, -1152, 3840, 2304)
			and Isla.a_mundo(Vector2(IslaDatos.VIEJA.position + Vector2i(30, 24))) == pradera.position)
	_ok("diez veces más isla", ZoneExpansionManager.map_rect().get_area() >= 10.0 * ZoneExpansionManager.ISLA_VIEJA.get_area()
			and IslaDatos.FILAS.size() == 380 and IslaDatos.FILAS[0].length() == 570)
	var mal: Array = []
	for celda in BuildManager._grid_buildable_lookup:
		var p: Vector2 = GridManager.grid_to_world(celda)
		if not Isla.firme(p):
			mal.append([BuildManager._grid_buildable_lookup[celda], p])
	_ok("todo lo colocado pisa tierra", mal.is_empty(), mal)
	var secas: int = 0
	for y in 72:
		for x in 120:
			var p: Vector2 = pradera.position + (Vector2(x, y) + Vector2(0.5, 0.5)) * 32.0
			secas += int(Isla.firme(p) == Estanque.es_agua(p))
	_ok("en la pradera solo falta el estanque", secas == 0, secas)
	var hay: Dictionary = {}
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for l in ["b", "n", "d", "c", "."]:
		hay[Isla.bioma(Isla.sembrar(rng, l, 1, 0.0)[0])] = true
	_ok("cinco biomas", hay.size() == 5, hay.keys())
	var vida: Node = get_tree().root.find_child("BiomeLife", true, false)
	_ok("los biomas están poblados", vida != null and vida.plantados > 50, vida.plantados if vida else "sin instalar")
	# Paseos al azar entre biomas: llegan, y sin pisar nada que no sea firme.
	var no_llega: int = 0
	var mojados: Dictionary = {}
	var t0: int = Time.get_ticks_msec()
	for i in 60:
		var a: Vector2 = Isla.sembrar(rng, ["b", "n", "d", "c", "."][i % 5], 1, 0.0)[0]
		var b: Vector2 = Isla.sembrar(rng, ["d", "c", "n", ".", "b"][(i / 5) % 5], 1, 0.0)[0]
		var pasos: int = 0
		while a.distance_to(b) > 10.0 and pasos < 2000:
			a = a.move_toward(Isla.rodear(a, b), 8.0)
			if not Isla.firme(a):
				mojados[Isla.celda(a)] = [i, char(Isla.letra(a))]
			pasos += 1
		no_llega += int(pasos >= 2000)
	_ok("se llega andando a cualquier bioma", no_llega == 0, "%d de 60 no, %d ms" % [no_llega, Time.get_ticks_msec() - t0])
	_ok("sin cruzar agua ni roca", mojados.is_empty(), mojados)
	for n in ZoneExpansionManager.NATURAL_LEVELS.size():
		var r: Rect2 = ZoneExpansionManager.natural_rect(n)
		if not (Isla.firme(Isla.a_tierra(r.position)) and Isla.firme(Isla.a_tierra(r.end))):
			_ok("a_tierra en el nivel %d" % n, false)


## Lo no visto está en negro, se descubre andando, se guarda y no hace perder nada.
func _niebla() -> void:
	var antes: Dictionary = IslaManager.get_save_state().duplicate(true)
	var maga: ProtagonistAI = get_tree().get_first_node_in_group("protagonist")
	var niebla: Niebla = get_tree().get_first_node_in_group("niebla")
	IslaManager.load_save_state({"hallados": ["cabana"]})   # una partida de antes de la niebla
	niebla._ver_patio()
	var mal: Array = BuildManager._grid_buildable_lookup.keys().filter(func(c):
		var p: Vector2 = GridManager.grid_to_world(c)
		return ZoneExpansionManager.natural_rect(ZoneExpansionManager.natural_level).has_point(p) and not Niebla.visto(p))
	_ok("el patio de siempre se ve entero", mal.is_empty() and Niebla.visto(ZoneExpansionManager.starter_view()), mal)
	_ok("y los hallazgos hechos, también", Niebla.visto(Hallazgos.sitio(IslaManager.hallazgo(&"cabana")))
			and not Niebla.visto(Hallazgos.sitio(IslaManager.hallazgo(&"idolo"))))
	_ok("lo demás, en negro", Niebla.explorado() < 0.15, "%.1f %%" % (Niebla.explorado() * 100.0))
	var n: int = IslaManager.niebla.count(1)
	var ida: Dictionary = JSON.parse_string(JSON.stringify(IslaManager.get_save_state()))
	IslaManager.load_save_state(ida)
	_ok("lo visto sobrevive al guardado", IslaManager.niebla.count(1) == n and n > 0, "%d puntos en %d letras" % [n, String(ida.niebla).length()])
	# A cualquier punto de la isla se llega andando, y el camino sale rápido.
	var peor: int = 0
	var cortados: Array = []
	for i in Cofres.sitios.size():
		var a: Vector2 = ZoneExpansionManager.starter_view()
		var t0: int = Time.get_ticks_usec()
		Isla.rodear(a, Cofres.sitios[i])
		peor = maxi(peor, Time.get_ticks_usec() - t0)
		var pasos: int = 0
		while a.distance_to(Cofres.sitios[i]) > 12.0 and pasos < 5000:
			a = a.move_toward(Isla.rodear(a, Cofres.sitios[i]), 12.0)
			pasos += 1
			if not Isla.firme(a):
				pasos = 9999
		if pasos >= 5000:
			cortados.append([i, Cofres.sitios[i]])
	_ok("veinticuatro cofres, todos alcanzables", Cofres.sitios.size() == Cofres.CUANTOS and cortados.is_empty(), [Cofres.sitios.size(), cortados])
	_ok("un camino largo no da tirón", peor < 60000, "%.1f ms" % (peor / 1000.0))
	# La maga: a un punto en negro, y luego sola.
	var casa: Vector2 = maga.home_position
	maga.state = ProtagonistAI.State.IDLE_HOME
	maga.global_position = Isla.a_tierra(ZoneExpansionManager.natural_rect(ZoneExpansionManager.natural_level).position)
	var antes_v: float = Niebla.explorado()
	maga.explorar(Niebla.frontera(maga.global_position), true)
	await get_tree().create_timer(6.0).timeout
	_ok("explorando sola va abriendo mapa", maga.state == ProtagonistAI.State.EXPLORANDO and Niebla.explorado() > antes_v,
			"%.2f → %.2f %%" % [antes_v * 100.0, Niebla.explorado() * 100.0])
	maga.dejar_de_explorar()
	_ok("y vuelve a casa", maga.global_position.distance_to(casa) < 60.0 and maga.state != ProtagonistAI.State.EXPLORANDO)
	var monedas: int = InventoryManager.arcane_coins
	var cofres: Cofres = get_tree().get_first_node_in_group("cofres")
	cofres.abrir(3)
	var con_uno: int = InventoryManager.arcane_coins
	cofres.abrir(3)
	_ok("un cofre se cobra una vez", con_uno > monedas and InventoryManager.arcane_coins == con_uno, con_uno - monedas)
	IslaManager.load_save_state(antes)
	_ok("ya no hay paseantes que crucen la recepción", get_tree().root.find_child("VillageLife", true, false) == null)


## Lee la escena abierta contestando `resp`; devuelve las frases que no caben.
func _leer(resp: int) -> Array:
	var e: Episodio = get_tree().get_first_node_in_group("escena")
	var largas: Array = []
	var clics: int = 0
	while not e._acabada and clics < 200:
		clics += 1
		if e._n >= 0 and not e._hoja.visible and (e._frase[2].length() > 105 or e._frase[2] == ""):
			largas.append(e._frase[2])
		if e._pregunta() and not e._hablando():
			e._responder(e._frase[3][resp])
		else:
			e._pasar()
	await e.fin
	await get_tree().process_frame
	return largas


## La historia de los ogros: se descubre, se reta y se gana; perder no cuesta nada.
func _ogros() -> void:
	var antes: Dictionary = SiegeManager.get_save_state().duplicate(true)
	var isla: Dictionary = IslaManager.get_save_state().duplicate(true)
	var hielo: BuildableData = BuildManager._find_buildable_by_id(&"build_siege_frost_turret")
	var dibujo: BuildableData = BuildManager._find_buildable_by_id(&"deco_dibujo_migas")
	var nodo: Lugares = get_tree().get_first_node_in_group("lugares")
	var largas: Array = []
	for t in get_tree().get_nodes_in_group("escena"):
		t._salir()
		await t.fin
	await get_tree().process_frame
	_ok("la escarcha y el dibujo no se regalan", not hielo.unlocked_by_default and dibujo.cost == 0 and dibujo.icon != null and dibujo.scene != null)
	SiegeManager.load_save_state({"streak": 3})
	_ok("de una partida de antes no se pierde nada", SiegeManager._ganados == 3 and SiegeManager.capitulo == 0
			and SiegeManager.pendiente().is_empty() and SiegeManager.can_start())
	_ok("el campamento no está hasta que toca", IslaManager.lugares_abiertos().size() == 11 and SiegeManager.pista() == &"")
	SiegeManager.rumor = true
	IslaManager.lugares.erase(&"huellas")
	_ok("el rumor dice dónde mirar", SiegeManager.pista() == &"huellas")
	nodo.tocar(&"huellas")
	var e: Episodio = get_tree().get_first_node_in_group("escena")
	_ok("las huellas abren su escena", e is EpisodioOgros)
	e._salir()
	await e.fin
	await get_tree().process_frame
	_ok("a medias no se gasta ni empieza nada", SiegeManager.escenas.is_empty() and not SiegeManager.is_active())
	nodo.tocar(&"huellas")
	largas += await _leer(1)
	_ok("con «hoy no» no viene nadie", not SiegeManager.is_active() and SiegeManager.pendiente().get("lugar") == &"huellas" and TutorialManager.esta_abierto(&"siege"))
	SiegeManager.request_start()
	SiegeManager._next_wave()
	_ok("vienen tres exploradores", SiegeManager._to_spawn == 3 and SiegeManager._total_waves == 1 and SiegeManager._noche == null)
	SiegeManager._spawn_ogre()
	var ogro: SiegeEnemy = get_tree().get_first_node_in_group("siege_enemies")
	ogro.hit(99999.0)
	_ok("un ogro no muere: se va corriendo", not ogro.is_queued_for_deletion() and not ogro.is_in_group("siege_enemies"))
	SiegeManager._end(false)
	_ok("si pasan, se puede repetir", SiegeManager.capitulo == 0 and not SiegeManager.pendiente().is_empty())
	SiegeManager.request_start()
	SiegeManager._end(true)
	_ok("al ganar se abre el siguiente", SiegeManager.capitulo == 1 and IslaManager.lugares_abiertos().size() == 12 and SiegeManager.pista() == &"tiendas")
	await get_tree().create_timer(3.0).timeout
	_ok("y sale Migas", get_tree().get_first_node_in_group("escena") is EpisodioOgros)
	largas += await _leer(0)
	_ok("el campamento está puesto", nodo._sitios.has(&"tiendas") and SiegeManager.escena_en(&"huellas") == &"")
	nodo.tocar(&"tiendas")
	largas += await _leer(0)
	_ok("contestar que vengan empieza la noche", SiegeManager.is_active() and SiegeManager._noche != null and CalendarManager.get_darkness() == 1.0
			and hielo in BuildManager.get_unlocked_buildables())
	await get_tree().process_frame
	_ok("lejos no se ve; junto al huerto, sí", not SiegeManager.se_ve(SiegeManager.base_position + Vector2(-3000, 0)) and SiegeManager.se_ve(SiegeManager.base_position))
	SiegeManager._end(true)
	_ok("y amanece", not CalendarManager.a_oscuras and SiegeManager.se_ve(Vector2.ZERO))
	await get_tree().create_timer(3.0).timeout
	largas += await _leer(1)
	_ok("queda leído y con su recuerdo", SiegeManager.escenas.size() == 4 and dibujo in BuildManager.get_unlocked_buildables() and SiegeManager.pendiente().is_empty())
	# Capítulo 3: niebla, tres lados y un tambor.
	var tambor: BuildableData = BuildManager._find_buildable_by_id(&"deco_tambor")
	await get_tree().create_timer(0.7).timeout
	_ok("sale el tambor hundido", nodo._sitios.has(&"tambor") and not tambor.unlocked_by_default and tambor.icon != null and tambor.scene != null)
	nodo.tocar(&"tambor")
	largas += await _leer(1)
	_ok("si no se toca, no viene nadie", not SiegeManager.is_active() and SiegeManager.pendiente().get("lugar") == &"tambor")
	SiegeManager.request_start()
	var bombo: Tambor = SiegeManager._base_node.find_children("*", "Tambor", false, false)[0]
	_ok("hay niebla, pero es de día", SiegeManager._noche.niebla and not CalendarManager.a_oscuras)
	var vienen: Array = []
	for i in 3:
		SiegeManager._next_wave()
		var lados: Dictionary = {}
		while SiegeManager._to_spawn > 0:
			SiegeManager._spawn_ogre()
			var o: Node2D = get_tree().get_nodes_in_group("siege_enemies").back()
			var d: Vector2 = o.global_position - SiegeManager.base_position
			lados["oeste" if d.x < -900.0 else ("norte" if d.y < 0.0 else "sur")] = true
		vienen.append(lados.size())
	_ok("cada oleada viene por más sitios", vienen == [1, 2, 3], vienen)
	_ok("y se anuncia", SiegeManager.por_donde() == ", por el norte, el sur y el oeste", SiegeManager.por_donde())
	var cerca: SiegeEnemy = get_tree().get_first_node_in_group("siege_enemies")
	await get_tree().process_frame
	for i in 24:   # donde no haya un farol
		cerca.global_position = SiegeManager.base_position + Vector2(-380, 0).rotated(i * TAU / 24.0)
		if not SiegeManager.se_ve(cerca.global_position):
			break
	_ok("en la niebla no se ve", not SiegeManager.se_ve(cerca.global_position))
	bombo.tocar()
	await get_tree().create_timer(0.8).timeout
	_ok("el tambor abre un claro y les hace bailar", SiegeManager.se_ve(cerca.global_position) and cerca._baila > 0.0 and bombo._espera > 0.0)
	var quieto: Vector2 = cerca.global_position
	await get_tree().create_timer(0.5).timeout
	_ok("bailando no avanzan", cerca.global_position == quieto)
	SiegeManager._end(true)
	await get_tree().create_timer(3.0).timeout
	largas += await _leer(0)
	_ok("queda el resguardo y el tambor de ensayar", SiegeManager.escenas.size() == 6 and tambor in BuildManager.get_unlocked_buildables() and SiegeManager.pendiente().is_empty())
	# Capítulo 4: corazas y las ascuas que las abren.
	IslaManager.lugares.append(&"fragua")
	_ok("la fragua llama aunque ya se conozca", SiegeManager.pista() == &"fragua")
	nodo.tocar(&"fragua")
	_ok("y la escena es de Tizón", get_tree().get_first_node_in_group("escena").nombre == "Tizón")
	largas += await _leer(0)
	_ok("bajan con coraza", SiegeManager.is_active() and SiegeManager._noche == null)
	SiegeManager._next_wave()
	while SiegeManager._to_spawn > 0:
		SiegeManager._spawn_ogre()
	var hierro: Array = get_tree().get_nodes_in_group("siege_enemies").filter(func(o): return o.coraza)
	_ok("los grandes van de hierro; los exploradores, no", hierro.size() == 3, hierro.size())
	var duro: SiegeEnemy = hierro[0]
	var vida: float = duro._hb.hp
	duro.hit(10.0)
	_ok("los golpes apenas le hacen nada", is_equal_approx(vida - duro._hb.hp, 10.0 * SiegeEnemy.DURA), vida - duro._hb.hp)
	SiegeManager._otra = 0.0
	SiegeManager._estorbar(0.1)
	var brasa: Ascua = get_tree().get_first_node_in_group("ascuas")
	_ok("cae un ascua junto al huerto", brasa != null and brasa.global_position.distance_to(SiegeManager.base_position) < 520.0)
	brasa.global_position = duro.global_position + Vector2(60, 0)
	brasa.lanzar()
	await get_tree().create_timer(1.0).timeout
	_ok("el ascua abre la coraza más cercana", get_tree().get_nodes_in_group("siege_enemies").filter(func(o): return o.coraza).size() == 2)
	SiegeManager._end(true)
	await get_tree().create_timer(3.0).timeout
	_ok("no quedan ascuas", get_tree().get_nodes_in_group("ascuas").is_empty())
	largas += await _leer(0)
	# Capítulo 5: el Rey sopla y los faroles se encienden a mano.
	var receta: RecipeData = RecipeManager.find_recipe_by_id(&"craft_farol_cordillera")
	_ok("el trono sale ahora, y la receta aún no", IslaManager.lugares_abiertos().size() == 14 and not RecipeManager.is_unlocked(receta)
			and receta not in RecipeManager.por_descubrir(receta.required_station_type))
	await get_tree().create_timer(0.7).timeout
	nodo.tocar(&"trono")
	largas += await _leer(0)
	_ok("viene con sus faroles", SiegeManager._faroles.size() == 6 and SiegeManager._noche != null)
	var tenia: int = get_tree().get_nodes_in_group("lanterns").size()
	SiegeManager._wave = 2
	SiegeManager._next_wave()
	_ok("el Rey, en la última", is_instance_valid(SiegeManager._rey) and SiegeManager._rey.is_boss)
	SiegeManager._rey.global_position = SiegeManager._faroles[2].global_position + Vector2(-80, 0)
	SiegeManager.soplar()
	var sin_luz: Array = get_tree().get_nodes_in_group("lanterns").filter(func(f): return f.apagado)
	await get_tree().process_frame
	_ok("sopla y apaga tres", sin_luz.size() == 3 and SiegeManager._faroles[2].apagado, sin_luz.size())
	SiegeManager._faroles[2].encender()
	_ok("y se vuelven a encender", not SiegeManager._faroles[2].apagado)
	var rey: SiegeEnemy = SiegeManager._rey
	rey.hit(99999.0)
	_ok("el Rey se sienta, no desaparece", is_instance_valid(rey) and not rey.is_queued_for_deletion() and not rey.is_in_group("siege_enemies"))
	SiegeManager._end(true)
	await get_tree().create_timer(3.0).timeout
	_ok("sus faroles se van y los demás quedan encendidos", get_tree().get_nodes_in_group("lanterns").size() == tenia - 6
			and get_tree().get_nodes_in_group("lanterns").all(func(f): return not f._soplado))
	largas += await _leer(1)
	_ok("enseña a hacer el farol, que nadie más encarga", RecipeManager.is_unlocked(receta) and not OrderManager._is_orderable(receta.output_item))
	# Capítulo 6: sin batalla. Se hace, se lleva y se enciende.
	await get_tree().create_timer(0.7).timeout
	nodo.tocar(&"cima")
	largas += await _leer(0)
	_ok("la entrega no es un asedio", not SiegeManager.pendiente().is_empty() and SiegeManager.reto().is_empty() and not SiegeManager.puede_entregar() and not SiegeManager.en_paz())
	SiegeManager.entregar()
	_ok("sin farol no hay entrega", SiegeManager.capitulo == 5)
	var cabia: int = InventoryManager.max_capacity
	InventoryManager.max_capacity = 999999
	InventoryManager.add_item(receta.output_item, 1)
	InventoryManager.max_capacity = cabia
	SiegeManager.entregar()
	_ok("con él, se enciende la cima", SiegeManager.en_paz() and InventoryManager.get_item_count(receta.output_item) == 0 and nodo._sitios[&"cima"].has_node("Halo"))
	largas += await _leer(1)
	_ok("y Migas pone su puesto", get_tree().get_first_node_in_group("villa_viva").has_meta(&"migas"))
	var grande: OrderData = OrderManager._pedido_de_ogros()
	_ok("los pedidos de la cordillera son enormes", grande == null or (grande.requested_quantity >= 8 and OrderManager._is_orderable(grande.requested_item)))
	_ok("leídas las doce y nada pendiente", SiegeManager.escenas.size() == 12 and SiegeManager.pendiente().is_empty() and SiegeManager.pista() == &"" and SiegeManager.can_start())
	SiegeManager.request_start()
	_ok("y se puede seguir jugando con ellos", SiegeManager.is_active() and SiegeManager._cap.is_empty())
	SiegeManager._end(false)
	_ok("ninguna frase de los ogros se sale", largas.is_empty(), largas)
	var foto: String = JSON.stringify(SiegeManager.get_save_state())
	SiegeManager.load_save_state(JSON.parse_string(foto))
	_ok("los ogros se guardan", JSON.stringify(SiegeManager.get_save_state()) == foto and SiegeManager.capitulo == 6, foto)
	SiegeManager.load_save_state(antes)
	IslaManager.load_save_state(isla)
	var habia: Array[BuildableData] = BuildManager.get_unlocked_buildables()
	var estudio: BuildableData = BuildManager._find_buildable_by_id(&"build_observatorio")
	BuildManager._unlocked_buildables.append(estudio)
	var quedan: Array = BuildManager.lo_que_queda()
	_ok("al prestigiar se quedan los regalos, no los estudios", hielo in quedan and dibujo in quedan and estudio not in quedan)
	BuildManager._unlocked_buildables = habia


## Lugares con nombre, viaje, criaturas y los dos biomas de fuera.
## Un punto del dibujo mide siempre lo mismo: nada se estira a medias y la cámara para en aumentos justos.
func _mismo_punto() -> void:
	var raros: Array = []
	for s in get_tree().root.find_children("*", "Sprite2D", true, false) + get_tree().root.find_children("*", "AnimatedSprite2D", true, false):
		var t: Texture2D = s.texture if s is Sprite2D else s.sprite_frames.get_frame_texture(s.animation, 0) if s.sprite_frames != null else null
		if t is AtlasTexture:
			t = t.atlas
		if t == null or not t.resource_path.begins_with("res://art/") or "/fx/" in t.resource_path or t.resource_path.ends_with("isla/general.png"):
			continue
		var e: float = absf(s.scale.x)
		if not (is_equal_approx(e, 1.0) or is_equal_approx(e, 2.0)):
			raros.append("%s x%.2f" % [t.resource_path.get_file(), e])
	_ok("ningún dibujo del mundo se estira a medias", raros.is_empty(), raros)
	var cosa: ItemData = InventoryManager.item_lookup[&"polvo_lunar"]
	var suelto: WeakRef = weakref(cosa.en_mundo())
	_ok("el icono pequeño no se suelta entre fotogramas", suelto.get_ref() != null and cosa.en_mundo().resource_path.contains("/mini/"))
	var tallas: Array = []
	for d in [[0.8, false], [1.0, false], [1.35, false], [1.85, true]]:
		var o := SiegeEnemy.new()
		add_child(o)
		o.set_variant(d[0], Color.WHITE, d[1], "", SiegeManager.BOSS_WALK if d[1] else "")
		var im: Image = o._spr.sprite_frames.get_frame_texture(&"walk", 0).get_image()
		var pies: float = o._spr.offset.y - im.get_height() * 0.5 + im.get_used_rect().end.y
		tallas.append([o._spr.scale.x, pies])
		o.free()
	_ok("los ogros, cada talla con su hoja y los pies en el suelo", tallas.all(func(x): return x[0] == 1.0 and absf(x[1] + 2.0) < 0.5), tallas)
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var mal: Array = []
	var antes: Vector2i = get_window().size   # sin pantalla mide 64 px y no cabría ni uno por punto
	for tam in [Vector2i(1280, 720), Vector2i(1532, 834), Vector2i(1920, 1080)]:
		get_window().size = tam
		for z in [&"taller", &"recepcion", &"natural"]:
			cam.goto_zone(z)
			await get_tree().create_timer(1.5).timeout
			var px: float = cam.zoom.x * cam._pixeles_por_punto()
			if px < 1.0 or absf(px - roundf(px)) > 0.01:
				mal.append([tam, z, px])
	get_window().size = antes
	_ok("y la cámara da píxeles enteros por punto", mal.is_empty(), mal)


func _lugares() -> void:
	var antes: Dictionary = IslaManager.get_save_state().duplicate(true)
	var nodo: Lugares = get_tree().get_first_node_in_group("lugares")
	var fauna: Fauna = get_tree().get_first_node_in_group("fauna")
	var maga: ProtagonistAI = get_tree().get_first_node_in_group("protagonist")
	var casa: Vector2 = maga.home_position
	var mal: Array = []
	for l in IslaManager.LUGARES:
		var p: Vector2 = Hallazgos.sitio(l)
		var delante: Vector2 = p + Lugares.DELANTE
		var a: Vector2 = ZoneExpansionManager.starter_view()
		var pasos: int = 0
		while a.distance_to(delante) > 12.0 and pasos < 5000:
			a = a.move_toward(Isla.rodear(a, delante), 12.0)
			pasos += 1
		if Isla.bioma(p) != String(l.bioma) or not Isla.firme(delante) or pasos >= 5000 \
				or Cofres.sitios.any(func(c): return c.distance_to(p) < 160.0) \
				or (l.receta != &"" and RecipeManager.find_recipe_by_id(l.receta) == null):
			mal.append([l.id, Isla.bioma(p), pasos])
	_ok("quince lugares, en su bioma y se llega andando", IslaManager.LUGARES.size() == 15 and mal.is_empty(), mal)
	IslaManager.load_save_state({})   # partida de antes: sin nada de esto apuntado
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var zona: StringName = cam.get_current_zone().name
	_ok("sin ver no se puede viajar", not nodo.viajar(&"faro") and IslaManager.lugares.is_empty())
	Niebla.revelar(Hallazgos.sitio(IslaManager.lugar(&"faro")), 6.0)
	IslaManager.apuntar_lugares()
	_ok("al verlo queda en el mapa", IslaManager.lugares.size() == 1 and &"faro" in IslaManager.lugares, IslaManager.lugares)
	maga.state = ProtagonistAI.State.IDLE_HOME
	_ok("y la maga va de un salto", nodo.viajar(&"faro") and maga.state == ProtagonistAI.State.EXPLORANDO
			and maga.global_position.distance_to(Hallazgos.sitio(IslaManager.lugar(&"faro"))) < 80.0)
	await get_tree().create_timer(3.0).timeout   # el telón de nubes
	_ok("con la cámara puesta en el sitio", cam.get_current_zone().name == &"natural"
			and cam.position.distance_to(maga.global_position) < 60.0, cam.position.distance_to(maga.global_position))
	maga._parada = ProtagonistAI.DESCANSO
	maga._tick_explorar(0.1)
	_ok("vuelve sola y no se lleva la cámara", maga.global_position.distance_to(casa) < 60.0
			and not cam.is_following() and cam.get_current_zone().name == &"natural")
	cam.goto_zone(zona)
	await get_tree().create_timer(3.0).timeout
	var monedas: int = InventoryManager.arcane_coins
	nodo.tocar(&"faro")
	nodo.tocar(&"faro")
	_ok("un lugar se cobra una vez", InventoryManager.arcane_coins == monedas + 600 and IslaManager.visitados.size() == 1)
	_ok("y enseña su receta", RecipeManager.is_unlocked(RecipeManager.find_recipe_by_id(&"craft_lacre_ascua")))
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	for b in [&"autumn", &"ash"]:
		var d: Dictionary = IslaManager.BIOMAS[b]
		var s: Array = Isla.sembrar(rng, d.letra, 20, 0.0, d.zona)
		_ok("hay sitio para una expedición a %s" % d.nombre, s.size() == 20 and Isla.bioma(s[0]) == String(b), s.size())
	mal.clear()
	for l in Fauna.ESPECIES:
		for i in 4000:
			var p: Vector2 = Isla.a_mundo(Vector2(rng.randf() * 570.0, rng.randf() * 380.0))
			if Isla.letra(p) != l:
				continue
			Niebla.revelar(p, 6.0)
			if not fauna._vale(p, l):
				continue
			var s: Sprite2D = fauna.soltar(p)
			for k in 400:
				fauna._vivir(s, 0.1, Rect2(p - Vector2(500, 300), Vector2(1000, 600)), null)
				if Isla.letra(s.global_position) != l:
					mal.append([Fauna.ESPECIES[l].id, "se sale"])
					break
			fauna.apartar(s, s.global_position + Vector2(20, 0))
			fauna._todas.erase(s)
			s.queue_free()
			break
	_ok("siete criaturas, cada una en su tierra y al álbum", mal.is_empty() and IslaManager.criaturas.size() == 7, [mal, IslaManager.criaturas])
	IslaManager.load_save_state(JSON.parse_string(JSON.stringify(IslaManager.get_save_state())))
	_ok("todo sobrevive al guardado", IslaManager.criaturas.size() == 7 and &"faro" in IslaManager.lugares
			and &"faro" in IslaManager.visitados)
	IslaManager.load_save_state(antes)


## Que suene: la música sigue tras la primera vuelta, se turna, y cada sitio tiene su ambiente.
func _sonido() -> void:
	for key in AudioManager.MUSIC_TRACKS:
		var pista: AudioStream = AudioManager.en_bucle(load(AudioManager.MUSIC_TRACKS[key]))
		var suena: AudioStreamPlayback = pista.instantiate_playback()
		suena.start(pista.get_length() - 0.5)
		_ok("%s da la vuelta" % key, suena.mix_audio(1.0, int(AudioServer.get_mix_rate())).size() > 0 and suena.is_playing() and AudioManager.NIVEL.has(key))
	for turno in AudioManager.TURNOS:
		_ok("el turno %s tiene pistas" % turno, AudioManager.TURNOS[turno].all(func(k): return AudioManager.MUSIC_TRACKS.has(k)))
	AudioManager._cambiar_turno()
	AudioManager._poner_turno()
	_ok("hay música sonando", AudioManager._music_player.playing and AudioManager._current_music_key != &"")
	var antes: StringName = AudioManager._current_music_key
	AudioManager._reloj_musica = 0.0
	AudioManager._process(0.01)
	_ok("tras dos vueltas descansa", AudioManager._current_music_key == &"" and AudioManager._reloj_musica >= AudioManager.DESCANSO.x)
	AudioManager._reloj_musica = 0.0
	AudioManager._process(0.01)
	_ok("y luego viene la siguiente", AudioManager._music_player.playing and AudioManager._current_music_key != antes)
	AudioManager.poner_musica(&"festival")
	AudioManager._reloj_musica = -1.0
	AudioManager._process(0.01)
	_ok("la de una fiesta no se corta", AudioManager._current_music_key == &"festival")
	AudioManager.quitar_musica()
	_ok("al acabar vuelve la suya", AudioManager._current_music_key in AudioManager.TURNOS[AudioManager._turno])
	for bioma in Isla.NOMBRES.values() + ["meadow"]:
		_ok("%s tiene ambiente" % bioma, AudioManager.AMBIENTE_BIOMA[bioma].keys().all(func(k): return AudioManager.get_loop_stream(k).loop))
	var habia: Array = [AudioManager.music_master_volume_db, AudioManager.ambient_master_volume_db]
	AudioManager.load_save_state({"music_db": -20.0})
	_ok("una partida vieja no toca el ambiente", AudioManager.ambient_master_volume_db == habia[1] \
		and is_equal_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index(&"Music")), -20.0))
	AudioManager.set_music_volume_db(habia[0])
	var otros: int = AudioManager._sfx_pool.filter(func(p): return p.playing).size()
	for i in 10:
		AudioManager.play_named(&"trampa")
	_ok("diez golpes a la vez son uno", AudioManager._sfx_pool.filter(func(p): return p.playing).size() <= otros + 1)


## El árbol: cada estudio tiene un sitio, uno solo, y el botón del elegido es el que señala el tutorial.
func _estudios() -> void:
	var panel: Control = UIManager.get_panel(&"research")
	var puestos: Dictionary = {}
	for rama in panel.RAMAS:
		var sitios: Array = rama.sitio.values()
		for id in rama.sitio:
			puestos[id] = puestos.get(id, 0) + 1
			if sitios.count(rama.sitio[id]) != 1:
				_ok("sitio repetido: %s" % id, false)
	var sin: Array = panel.estudios().filter(func(r): return puestos.get(r.id, 0) != 1)
	_ok("los cuarenta estudios tienen sitio", sin.is_empty() and puestos.size() == panel.estudios().size(), sin.map(func(r): return r.id))
	_ok("ninguno se describe con el número de nivel", panel.estudios().all(func(r): return not r.description.begins_with("Investigación tier")))
	UIManager.open(&"research")
	var mal: Array = []
	for r in panel.estudios():
		panel._ir_a(r)
		var hay: Array = get_tree().get_nodes_in_group("foco_%s" % r.id)
		if not panel._nodos.has(r.id) or panel.estado(r) == &"lista" and hay.is_empty():
			mal.append(r.id)
	_ok("todos se pueden elegir", mal.is_empty(), mal)
	UIManager.close_active()


## Expediciones de punta a punta, guardado por medio, y los ocho hallazgos.
func _expediciones() -> void:
	var antes: Dictionary = IslaManager.get_save_state().duplicate(true)
	IslaManager.load_save_state({})
	var w: WorkerBase = IslaManager.libres()[0]
	var casa: Vector2 = w._home_position
	_ok("sale de expedición", IslaManager.enviar(w, &"snow", 0) and IslaManager.en(&"snow") == w)
	_ok("uno por bioma y uno por ayudante", not IslaManager.enviar(IslaManager.libres()[0], &"snow", 0)
			and not IslaManager.enviar(w, &"forest", 0))
	await get_tree().create_timer(2.0).timeout
	_ok("echa a andar", w.global_position.distance_to(casa) > 60.0 or w.velocity.length() > 1.0, w.global_position.distance_to(casa))
	var json: Dictionary = JSON.parse_string(JSON.stringify(w.get_save_dict()))
	w.expedicion = {}
	w.apply_save_dict(json)
	_ok("el viaje sobrevive al guardado", IslaManager.en(&"snow") == w and ShopManager._donde(w) == w._home_position)
	var flor: ItemData = IslaManager.item_de(&"snow")
	var tenia: int = InventoryManager.get_item_count(flor) + int(IslaManager.apartado.get(flor.id, 0))
	w.expedicion.fin = Time.get_unix_time_from_system() - 200.0
	await get_tree().create_timer(0.3).timeout
	var trajo: int = InventoryManager.get_item_count(flor) + int(IslaManager.apartado.get(flor.id, 0)) - tenia
	_ok("vuelve y trae", w.expedicion.is_empty() and trajo >= 3 and IslaManager.cuaderno.size() == 1, trajo)
	# Mochila llena: se aparta y entra cuando hay sitio.
	var tope: int = InventoryManager.max_capacity
	InventoryManager.max_capacity = InventoryManager.get_total_count()
	IslaManager.apartado[flor.id] = 5
	IslaManager.repartir()
	_ok("con la mochila llena no se pierde", IslaManager.apartado.get(flor.id, 0) == 5)
	InventoryManager.max_capacity = tope + 500
	IslaManager.repartir()
	_ok("y entra al haber sitio", not IslaManager.apartado.has(flor.id))
	var sitios: Hallazgos = get_tree().get_first_node_in_group("hallazgos")
	var mal: Array = []
	for h in IslaManager.HALLAZGOS:
		var p: Vector2 = Hallazgos.sitio(h)
		if not Isla.firme(p) or Isla.bioma(p) != String(h.bioma) or sitios.bajo(p + Vector2(0, -16)) != h.id \
				or (h.receta != &"" and RecipeManager.find_recipe_by_id(h.receta) == null):
			mal.append([h.id, Isla.bioma(p), char(Isla.letra(p))])
	_ok("los hallazgos están donde dicen", mal.is_empty(), mal)
	var monedas: int = InventoryManager.arcane_coins
	sitios.tocar(&"ruinas")
	sitios.tocar(&"ruinas")
	_ok("un hallazgo se cobra una vez", InventoryManager.arcane_coins == monedas + 600 and IslaManager.hallados.size() == 1)
	_ok("y enseña su receta", RecipeManager.is_unlocked(RecipeManager.find_recipe_by_id(&"craft_reloj_sol")))
	IslaManager.load_save_state(antes)


func _pesca() -> void:
	var maga: ProtagonistAI = get_tree().get_first_node_in_group("protagonist")
	var pesca: Pesca = get_tree().get_first_node_in_group("pesca")
	var mal: int = 0
	for i in 72:
		var o: Vector2 = Estanque.orilla(Estanque.centro() + Vector2.from_angle(i * TAU / 72.0) * 900.0)
		if Estanque.es_agua(o) or not Estanque.es_agua(Estanque.dentro(o)):
			mal += 1
	_ok("orilla seca y corcho en el agua", mal == 0, "%d de 72 mal" % mal)
	for g in get_tree().get_nodes_in_group("pets"):   # que no ande de paseo
		g.paseo = null
		g._go_sleep()
	_ok("empieza a pescar", pesca.tocar() and maga.state == ProtagonistAI.State.PESCANDO)
	var t: float = 0.0
	while pesca.fase == Pesca.Fase.YENDO and t < 12.0:
		await get_tree().create_timer(0.25).timeout
		t += 0.25
	_ok("llega y lanza", pesca.fase == Pesca.Fase.ESPERA, "%.1f s" % t)
	var antes: int = InventoryManager.get_total_count() + InventoryManager.arcane_coins
	pesca._reloj = 0.0
	await get_tree().process_frame
	await get_tree().process_frame
	_ok("pica", pesca.fase == Pesca.Fase.PICA)
	# Hasta que pique un pez y no una bota, y luego el tira y afloja como lo haría alguien.
	AlbumManager.peces.clear()
	pesca.tocar()
	while pesca.fase != Pesca.Fase.TIRA:
		pesca.fase = Pesca.Fase.PICA
		pesca.tocar()
	t = 0.0
	while pesca.fase == Pesca.Fase.TIRA and t < 25.0:
		pesca.recoger = not pesca.tirando and pesca.tension < 0.8
		await get_tree().process_frame
		t += pesca.get_process_delta_time()
	pesca.recoger = false
	_ok("soltando cuando tira, sale", InventoryManager.get_total_count() + InventoryManager.arcane_coins > antes
			and AlbumManager.peces.size() == 1, "%s en %.1f s" % [AlbumManager.peces, t])
	var gatos: Array = get_tree().get_nodes_in_group("pets").filter(func(g): return g.state == g.State.PESCA)
	_ok("alguien se sienta a mirar", gatos.size() == 1 and gatos[0].global_position.distance_to(maga.global_position) < 160.0, gatos.size())
	# Tirar sin soltar nunca rompe; no hacer nada, se va.
	for bruto in [true, false]:
		pesca.pez = &"abuelo"
		pesca.fase = Pesca.Fase.TIRA
		pesca.sacado = 0.1
		pesca.tension = 0.0
		pesca._quieta = 0.0
		pesca.recoger = bruto
		t = 0.0
		while pesca.fase == Pesca.Fase.TIRA and t < 20.0:
			await get_tree().process_frame
			t += pesca.get_process_delta_time()
		_ok("a lo bruto se escapa" if bruto else "sin tocar la caña se va", AlbumManager.peces.size() == 1 and pesca.fase == Pesca.Fase.ESPERA, "%.1f s" % t)
	pesca.recoger = false
	pesca._despistes = 0
	for i in Pesca.DESPISTES_MAX:
		pesca._reloj = 0.0
		await get_tree().process_frame
		await get_tree().process_frame
		pesca._reloj = 0.0
		await get_tree().process_frame
		await get_tree().process_frame
	_ok("tras varios despistes recoge", pesca.fase == Pesca.Fase.NADA
			and maga.state != ProtagonistAI.State.PESCANDO)
	_ok("y la mascota vuelve a lo suyo", gatos.all(func(g): return g.state != g.State.PESCA))
	_ok("cada pez tiene dibujo y deja algo", Peces.P.keys().all(func(id):
		return Peces.icono(id) != null and ResourceManager.get_item_for_type(Peces.P[id].deja) != null))
	var tod: float = CalendarManager.time_of_day
	var est = CalendarManager.current_season
	var vistos: Dictionary = {}
	for e in 4:
		for h in [0.1, 0.3, 0.5, 0.8]:
			CalendarManager.current_season = e
			CalendarManager.time_of_day = h
			for id in Peces.P.keys().filter(Peces.esta):
				vistos[id] = true
			if not Peces.esta(Peces.uno()):
				vistos.clear()
	CalendarManager.time_of_day = tod
	CalendarManager.current_season = est
	_ok("todos salen alguna vez, y solo cuando toca", vistos.size() == Peces.P.size(), vistos.size())
	var pecera: BuildableData = BuildManager._find_buildable_by_id(Peces.RECOMPENSA)
	AlbumManager.peces.clear()
	for id in Peces.P.keys().slice(0, 8):
		AlbumManager.apuntar_pez(id, 20)
	_ok("con ocho especies, la pecera", pecera != null and pecera in BuildManager.get_unlocked_buildables())
	_ok("el récord solo sube", AlbumManager.apuntar_pez(&"mojarra", 30) and not AlbumManager.apuntar_pez(&"mojarra", 12) and int(AlbumManager.peces["mojarra"].cm) == 30)
	var ida: Dictionary = JSON.parse_string(JSON.stringify(AlbumManager.get_save_state()))
	AlbumManager.peces.clear()
	AlbumManager.load_save_state(ida)
	_ok("el cuaderno de pesca se guarda", AlbumManager.peces.size() == 8 and int(AlbumManager.peces["mojarra"].n) == 3, AlbumManager.peces.get("mojarra"))


func _misterios() -> void:
	OrderManager.reset_for_prestige()
	var malos: Array = []
	for m in Misterios.M:
		for id in Misterios.M[m].vale:
			if OrderManager._find_item_by_id(id) == null:
				malos.append([m, id])
	_ok("todo lo que arregla un problema existe", malos.is_empty(), malos)
	var d: OrderData = OrderManager.pedido_misterio()
	_ok("siempre hay un problema que se puede arreglar", d != null and d.requested_item == null)
	var album: Dictionary = AlbumManager.get_save_state()
	var monedas: int = InventoryManager.arcane_coins
	var poner := func() -> OrderManager.ActiveOrder:
		OrderManager.load_save_state({"active": [{"is_procedural": true, "id": "m", "misterio": "mar", "item_id": "", "skin": "npc_aldeano"}]})
		return null if OrderManager.get_active_orders().is_empty() else OrderManager.get_active_orders()[0]
	var a = poner.call()
	_ok("se guarda y se carga", a != null and a.data.misterio == &"mar" and a.data.requested_item == null
			and String(OrderManager.get_save_state().active[0].misterio) == "mar")
	if a == null:
		return
	_ok("no se entrega solo ni ocupa a la maga", not OrderManager.try_complete_at(0) and OrderManager.get_current_order() == null
			and OrderManager.find_deliverable_order_index() < 0)
	var hierba: ItemData = OrderManager._find_item_by_id(&"hierba_lunar")
	var hierro: ItemData = OrderManager._find_item_by_id(&"mena_hierro")
	InventoryManager.add_item(hierba, 3)
	InventoryManager.add_item(hierro, 3)
	UIManager.open(&"misterio")
	await get_tree().process_frame
	var n: int = AlbumManager.get_count(&"npc_aldeano")
	var tenia: int = InventoryManager.get_item_count(hierba)
	var c0: int = InventoryManager.arcane_coins
	_ok("acertar paga y avanza la amistad el doble", OrderManager.dar(a, hierba) and AlbumManager.get_count(&"npc_aldeano") == n + 2
			and InventoryManager.arcane_coins > c0 + hierba.base_value and InventoryManager.get_item_count(hierba) == tenia - 1,
			[AlbumManager.get_count(&"npc_aldeano") - n, InventoryManager.arcane_coins - c0])
	a = poner.call()
	c0 = InventoryManager.arcane_coins
	var rep: int = InventoryManager.reputation
	_ok("fallar también paga y no castiga", OrderManager.dar(a, hierro) and InventoryManager.arcane_coins > c0 and InventoryManager.reputation >= rep)
	_ok("y queda apuntado lo probado", AlbumManager.misterios.get("mar", {}).get("hierba_lunar") == true and AlbumManager.misterios["mar"].get("mena_hierro") == false)
	UIManager.close_active()
	OrderManager.reset_for_prestige()
	AlbumManager.load_save_state(JSON.parse_string(JSON.stringify(album)))
	InventoryManager.arcane_coins = monedas


func _escaparate() -> void:
	var R := RecepcionManager
	var estado: Dictionary = R.get_save_state()
	var malos: Array = []
	for t in Temas.T:
		for id in Temas.T[t].cosas:
			var x: ItemData = OrderManager._find_item_by_id(id)
			if x == null or x.icon == null:
				malos.append([t, id])
		for g in Temas.T[t].gente:
			if not ResourceLoader.exists("res://data/npc_skins/%s.tres" % g) and not (CustomerAI.VIP_POOL + CustomerAI.NPC_POOL).any(func(p): return p.get_file().get_basename() == String(g)):
				malos.append([t, g])
	_ok("los temas solo nombran cosas y gente que existe", malos.is_empty(), malos)
	R.poner_tema(&"")
	_ok("sin tema no cambia nada", R.tiron() == 0.0 and R.antojo() == null)
	var lunar: ItemData = OrderManager._find_item_by_id(&"hierba_lunar")
	InventoryManager.add_item(lunar, 5)
	OrderManager.reset_for_prestige()
	var esc: PackedScene = BuildManager._find_buildable_by_id(R.VITRINA).scene
	var puestas: Array = []
	BuildManager._current_buildable = BuildManager._find_buildable_by_id(R.VITRINA)
	var celdas: Array = range(-20, 3).map(func(x): return Vector2i(x, 4)).filter(BuildManager._is_valid_placement)
	BuildManager._current_buildable = null
	for i in 2:
		var v: Vitrina = esc.instantiate()
		BuildManager._object_parent().add_child(v)
		v.global_position = GridManager.grid_to_world(celdas[i * 3])
		BuildManager.register_prebuilt(v, v.global_position, R.VITRINA, 0)
		v.poner(lunar)
		puestas.append(v)
	R.recontar()
	R.poner_tema(&"luna")
	_ok("dos vitrinas a juego llaman", is_equal_approx(R.tiron(), 0.5), R.tiron())
	var suyos: int = 0
	var antojos: int = 0
	for i in 400:
		suyos += int(OrderManager._alguien(1) in Temas.T[&"luna"].gente)
		antojos += int(R.antojo() != null)
	_ok("viene su gente y pide lo suyo", suyos > 160 and antojos > 150 and antojos < 250, [suyos, antojos])
	_ok("el tema se guarda", String(R.get_save_state().tema) == "luna")
	for v in puestas:
		v.free()
	R.load_save_state(estado)
	R.recontar()


## La villa se mueve: la gente anda por las calles, se para, charla y de noche se recoge.
func _villa() -> void:
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	_ok("la villa tiene vida", villa != null and villa.vecinos.size() == VillaViva.GENTE_DIA)
	if villa == null:
		return
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	cam.goto_zone(&"taller")
	var hora: float = CalendarManager._hora_forzada
	CalendarManager.fijar_hora(0.5)
	CalendarManager.time_of_day = 0.5
	var tienda := Rect2(362, 300, 1028, 219)
	var dentro: int = 0
	var charlas: int = 0
	var parados: int = 0
	var recorrido: float = 0.0
	for paso in 3600:   # tres minutos de villa, sin esperar al reloj
		var antes: Array = villa.vecinos.map(func(v): return v.pos)
		villa._process(0.05)
		for i in villa.vecinos.size():
			var v = villa.vecinos[i]
			recorrido += v.pos.distance_to(antes[i])
			dentro += int(tienda.has_point(v.pos))
			parados += int(v.a < 0)
			charlas += int(v.bocadillo != null and v.bocadillo.visible)
	_ok("en ruinas pasean doce", villa.vecinos.filter(func(v): return v.spr.visible).size() <= VillaViva.GENTE_POCA)
	_ok("los vecinos pasean", recorrido > 20000.0, roundi(recorrido))
	_ok("nadie atraviesa el emporio", dentro == 0, dentro)
	_ok("se paran y charlan", parados > 0 and charlas > 0, [parados, charlas])
	CalendarManager._hora_forzada = 0.98
	CalendarManager.time_of_day = 0.98
	for paso in 1200:
		villa._process(0.05)
	var fuera: int = villa.vecinos.filter(func(v): return v.spr.visible).size()
	_ok("de noche se recogen", fuera == VillaViva.GENTE_NOCHE, fuera)
	cam.goto_zone(&"natural")
	await get_tree().create_timer(4.0).timeout   # el telón de nubes
	_ok("desde el patio no se ve", not villa.is_visible_in_tree())
	CalendarManager._hora_forzada = hora


## Al alejar la rueda dentro del local se ve por fuera; al acercar o pulsar, se vuelve.
func _tejado() -> void:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	var f := get_tree().get_first_node_in_group("fachada_emporio") as FachadaEmporio
	cam._saltar_a(1, true)
	await get_tree().create_timer(1.2).timeout
	_ok("dentro no hay tejado", not cam.exterior and f.tapado == 0.0 and f.is_visible_in_tree())
	cam._zoom_by(0.9)
	await get_tree().create_timer(1.2).timeout
	var vista: Rect2 = Rect2(cam.position, Vector2.ZERO).grow_individual(
			cam.get_viewport_rect().size.x / cam.zoom.x / 2, cam.get_viewport_rect().size.y / cam.zoom.y / 2,
			cam.get_viewport_rect().size.x / cam.zoom.x / 2, cam.get_viewport_rect().size.y / cam.zoom.y / 2)
	_ok("al alejar se tapa", cam.exterior and f.tapado == 1.0, cam.zoom)
	_ok("cabe el edificio y no se ve el borde de la villa", vista.encloses(Rect2(-1900, -300, 2100, 550))
			and Rect2(-2600, -820, 3500, 1640).encloses(vista), vista)
	cam._entrar_por(-300.0)
	await get_tree().create_timer(1.2).timeout
	_ok("se entra a la sala señalada", not cam.exterior and f.tapado == 0.0 and cam.get_current_zone().name == &"recepcion")
	cam.salir_fuera()
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	var sin_caja: Array = VillaDatos.EDIFICIOS.filter(func(r): return villa.edificio_en(VillaViva.a_mundo(r.get_center())).is_empty())
	_ok("todo edificio de la villa se puede señalar", sin_caja.is_empty() and VillaDatos.EDIFICIOS.size() > 15, sin_caja)
	var torre: Vector2 = VillaViva.a_mundo(VillaDatos.RUINAS[&"torre"].get_center())
	_ok("un clic en un edificio lo enfoca", cam._enfoca(torre) and cam.exterior and cam.enfocado.has_point(torre))
	await get_tree().create_timer(1.0).timeout
	_ok("y queda dentro del cuadro", cam.zoom.x >= 1.5 and absf(cam.position.x - torre.x) < 200.0, [cam.position, cam.zoom])
	_ok("otro clic aleja", cam._enfoca(torre) and cam.exterior and not cam.enfocado.has_area())
	_ok("el emporio no se enfoca: se entra", not cam._enfoca(Vector2(-850, 0)))
	cam.goto_zone(&"recepcion")
	_ok("pedir la misma sala también entra", not cam.exterior)


## Todas las recetas se pueden llegar a aprender y a fabricar; y mezclar da pistas.
func _recetas() -> void:
	var sin_sitio: Array = RecipeManager.get_all_recipes().filter(func(r): return r.required_station_type == 0).map(func(r): return r.id)
	_ok("toda receta tiene estación", sin_sitio.is_empty(), sin_sitio)
	# Punto fijo: qué se puede tener, partiendo del patio, si se investiga y mezcla todo.
	var hay: Dictionary = {}
	for t in GameEnums.RESOURCE_TO_WORKER:
		var i: ItemData = ResourceManager.get_item_for_type(t)
		if i != null:
			hay[i.id] = true
	for b in IslaManager.BIOMAS:
		hay[IslaManager.BIOMAS[b].item] = true
	var cambia: bool = true
	while cambia:
		cambia = false
		for r in RecipeManager.get_all_recipes():
			if not hay.has(r.output_item.id) and r.get_ingredient_pairs().all(func(p): return hay.has(p.item.id)):
				hay[r.output_item.id] = true
				cambia = true
	var imposibles: Array = RecipeManager.get_all_recipes().filter(func(r): return not hay.has(r.output_item.id)).map(func(r): return r.id)
	_ok("toda receta se puede fabricar", imposibles.is_empty(), imposibles)
	_alcanzable()
	var estacion: int = -1
	for t in range(1, 8):
		if not RecipeManager.por_descubrir(t).is_empty():
			estacion = t
			break
	var r: RecipeData = RecipeManager.por_descubrir(estacion)[0]
	var pide: Array = r.get_ingredient_pairs().map(func(p): return p.item)
	for i in pide:
		InventoryManager.add_item(i, 3)
	var cuantos: int = InventoryManager.get_item_count(pide[0])
	var a: Dictionary = RecipeManager.mezclar(estacion, [pide[0]])
	_ok("media mezcla da pista y no gasta", a.res == &"cerca" and InventoryManager.get_item_count(pide[0]) == cuantos
			and not RecipeManager.pistas.is_empty(), a)
	var b: Dictionary = RecipeManager.mezclar(estacion, pide)
	_ok("acertar enseña la receta y gasta", b.res == &"nueva" and RecipeManager.is_unlocked(b.receta)
			and InventoryManager.get_item_count(pide[0]) == cuantos - 1, b)
	var estado: Dictionary = JSON.parse_string(JSON.stringify(RecipeManager.get_save_state()))
	RecipeManager.load_save_state(estado)
	_ok("lo descubierto se guarda", RecipeManager.is_unlocked(b.receta)
			and RecipeManager.ya_probada(estacion, [pide[0].id]))
	# Un ingrediente de dos recetas: sabida una, probarlo solo tiene que servir para la otra.
	_guia_escondida()
	var comun: Array = _ingrediente_comun()
	_ok("hay ingredientes que comparten recetas", not comun.is_empty())
	if not comun.is_empty():
		var solo: Array = [comun[1]]
		InventoryManager.items[comun[1].id] = 5
		var x1: RecipeData = RecipeManager.mezclar(comun[0], solo).receta
		var tapada: bool = RecipeManager.ya_probada(comun[0], [comun[1].id])
		RecipeManager.unlock_recipe(x1)
		_ok("una mezcla se bloquea solo mientras no enseñe nada nuevo", tapada and not RecipeManager.ya_probada(comun[0], [comun[1].id]), comun[1].id)
	# Dos recetas pueden pedir lo mismo: repetir la mezcla tiene que dar la otra.
	var sin_salir: Array = []
	for x in RecipeManager.get_all_recipes().filter(RecipeManager.se_descubre):
		for vez in 3:
			if RecipeManager.is_unlocked(x):
				break
			var lleva: Array = x.get_ingredient_pairs().map(func(p): return p.item)
			for i in lleva:
				InventoryManager.items[i.id] = 5
			RecipeManager.mezclar(x.required_station_type, lleva)
		if not RecipeManager.is_unlocked(x):
			sin_salir.append(x.id)
	_ok("todas las escondidas salen mezclando", sin_salir.is_empty(), sin_salir)
	RecipeManager.load_save_state(estado)


## Partida ideal: con lo del patio y las expediciones, investigando, construyendo y
## mezclando todo lo posible, no puede quedar nada fuera; la Estrella tampoco.
func _alcanzable() -> void:
	var hay: Dictionary = {}
	for t in GameEnums.RESOURCE_TO_WORKER:
		var i: ItemData = ResourceManager.get_item_for_type(t)
		if i != null:
			hay[i.id] = true
	for b in IslaManager.BIOMAS:
		hay[IslaManager.BIOMAS[b].item] = true
	var sabe: Dictionary = {}
	var obras: Dictionary = {}
	var estudios: Dictionary = {}
	for r in RecipeManager.get_all_recipes():
		if r.unlocked_by_default:
			sabe[r.id] = true
	for b in BuildManager._catalog:
		if b.unlocked_by_default:
			obras[_estacion_de(b)] = true
	var cambia: bool = true
	while cambia:
		cambia = false
		for r in RecipeManager.get_all_recipes():
			if hay.has(r.output_item.id) or not obras.has(int(r.required_station_type)):
				continue
			if (sabe.has(r.id) or RecipeManager.se_descubre(r) or r.id in RecipeManager.DE_HISTORIA) and r.get_ingredient_pairs().all(func(p): return hay.has(p.item.id)):
				hay[r.output_item.id] = true
				cambia = true
		for e in ResearchManager._all_research:
			if estudios.has(e.id) or not e.prerequisites.all(func(p): return estudios.has(p.id)) \
					or not Array(e.required_item_ids).all(func(i): return hay.has(StringName(i))):
				continue
			estudios[e.id] = true
			cambia = true
			for r in [e.recipe_to_unlock] + Array(e.extra_recipes_to_unlock):
				if r != null:
					sabe[r.id] = true
			if e.buildable_to_unlock != null:
				obras[_estacion_de(e.buildable_to_unlock)] = true
	var sin_estudio: Array = ResearchManager._all_research.filter(func(e): return not estudios.has(e.id)).map(func(e): return e.id)
	_ok("todo estudio se puede llegar a hacer", sin_estudio.is_empty(), sin_estudio)
	var sin_hacer: Array = RecipeManager.get_all_recipes().filter(func(r): return not hay.has(r.output_item.id)).map(func(r): return r.id)
	_ok("jugando se llega a toda receta, Estrella incluida", sin_hacer.is_empty(), sin_hacer)


## Si lo escondido lleva algo también escondido, la guía manda primero a por eso.
func _guia_escondida() -> void:
	var plata: ItemData = load("res://data/items/plata_pura.tres")
	InventoryManager.items.erase(plata.id)
	var lingote: ItemData = load("res://data/items/lingote_plata.tres")
	InventoryManager.items.erase(lingote.id)
	var p: Dictionary = Guia.plan(lingote)
	_ok("la guía lleva a la receta que falta antes", p.item == plata, p.texto)


func _ingrediente_comun() -> Array:
	for t in range(1, 8):
		var visto: Dictionary = {}
		for r in RecipeManager.por_descubrir(t):
			for p in r.get_ingredient_pairs():
				if visto.has(p.item.id):
					return [t, p.item]
				visto[p.item.id] = true
	return []


func _estacion_de(b: BuildableData) -> int:
	if b.scene == null:
		return 0
	var e: SceneState = b.scene.get_state()
	for i in e.get_node_property_count(0):
		if e.get_node_property_name(0, i) == &"station_type":
			return int(e.get_node_property_value(0, i))
	return 0

func _economia() -> void:
	var poco: Array = []
	for i in RecipeManager.get_all_recipes().map(func(r): return r.output_item):
		if OrderManager._pedido_de(i).coin_reward < InventoryManager.precio_directo(i) * 2:
			poco.append(i.id)
	_ok("atender paga al menos el doble", poco.is_empty(), poco)
	var antes: int = InventoryManager.arcane_coins
	InventoryManager.arcane_coins += 1000
	InventoryManager.spend_coins(1000)
	InventoryManager.devolver_monedas(500)
	_ok("un reembolso no se multiplica", InventoryManager.arcane_coins == antes + 500, InventoryManager.arcane_coins - antes)


## Los precios suben sin saltos de golpe, y la meta se ve y se puede medir.
func _ritmo() -> void:
	var costes: Array = VillaManager.PROYECTOS.map(func(p): return p.coste)
	var orden: Array = costes.duplicate()
	orden.sort()
	_ok("cada obra cuesta más que la anterior", costes == orden, costes)
	var a: Vector2i = EndingManager.avance()
	_ok("se sabe cuánto falta para la Estrella", a.y >= 6 and a.x >= 1 and a.x <= a.y, a)
	var hechos: Dictionary = VillaManager.get_save_state()
	var rep: int = InventoryManager.reputation
	InventoryManager.reputation = 300
	VillaManager.load_save_state({"hechos": VillaManager.PROYECTOS.map(func(p): return String(p.id))})
	var o: Objetivo = get_tree().current_scene.find_child("Objetivo", true, false)
	o.refrescar()
	_ok("con la villa entera, la meta es la Estrella", o._meta.visible and o._meta_texto.text.begins_with("La Estrella"), o._meta_texto.text)
	VillaManager.load_save_state(hechos)
	InventoryManager.reputation = rep
	o.refrescar()


## El gesto entero: tres golpes en el centro dan perfecta, y el cliente la paga.
## Las estaciones a la vista: aspecto por nivel, efecto, cartel, maga en faena y panel.
func _taller() -> void:
	var ests: Array = get_tree().get_nodes_in_group("workstations").filter(func(e):
		return e is Workstation and e._fx != null and not e.get_filtered_recipes().is_empty())
	var est: Workstation = ests[0]
	var nivel: int = est.current_level
	var vistos: Dictionary = {}
	for n in [1, 3, 5]:
		est.current_level = n
		est._vestir()
		vistos[est._sprite.sprite_frames if est._sprite is AnimatedSprite2D else est._sprite.texture] = true
	_ok("cada nivel, su aspecto", vistos.size() == 3)
	for hoja in ["cauldron_anim", "forge_anim", "desk", "enchanting", "summoning_anim", "observatory_anim"]:
		for g in [1, 2]:
			if not ResourceLoader.exists("res://art/sprites/environment/%s_%d.png" % [hoja, g]):
				_ok("dibujo de mejora %s_%d" % [hoja, g], false)
	est.current_level = nivel
	est._vestir()
	for o in WardrobeManager.OUTFITS:
		if WardrobeManager.is_available(o) and not ResourceLoader.exists(WardrobeManager.sheet_path(o).replace(".png", "_oficio.png")):
			_ok("la maga trabaja con %s" % o, false)
	# Lo pedido, primero y con su nombre; de varias en varias, sin pagar de más.
	var rec: RecipeData = est.get_filtered_recipes()[0]
	for p in rec.get_ingredient_pairs():
		InventoryManager.remove_item(p.item, InventoryManager.get_item_count(p.item))
		InventoryManager.add_item(p.item, p.qty * 4)
	est._queue.clear()
	est._is_crafting = false
	WorkstationManager.workstation_clicked.emit(est)
	await get_tree().process_frame
	var panel: Control = UIManager.get_panel(&"workstation")
	_ok("deja encargar las que alcanzan", panel._tanda(rec) == 4, panel._tanda(rec))
	panel._on_craft_pressed(rec, 4)
	_ok("cuatro de una vez", est.carga() == 4 and InventoryManager.get_item_count(rec.get_ingredient_pairs()[0].item) == 0, est.carga())
	_ok("el panel enseña todas las recetas", panel._celdas.size() == est.get_filtered_recipes().size(), panel._celdas.size())
	_ok("la cola se ve, y cabe", panel._cola.get_children().filter(func(h): return not h.disabled).size() == 3)
	est._queue.resize(3)
	var suelto: int = InventoryManager.get_item_count(rec.get_ingredient_pairs()[0].item)
	InventoryManager.max_capacity += 2000
	panel._quitar_de_cola(1)
	_ok("quitar de la cola devuelve lo suyo", est.get_queue_size() == 2 and InventoryManager.get_item_count(rec.get_ingredient_pairs()[0].item) == suelto + rec.get_ingredient_pairs()[0].qty)
	for otra in panel._celdas:
		panel._celdas[otra].pressed.emit()
		if panel._elegida != otra or panel._f_nombre.text == "" or not panel._f_hacer.is_in_group("foco_%s" % otra.id) or panel._celdas[otra].is_in_group("foco_%s" % otra.id):
			_ok("se elige %s" % otra.id, false)
		if not panel._can_afford(otra) and panel._f_hacer.text != "Conseguir":
			_ok("a %s le falta algo y no lo dice" % otra.id, false)
	panel._ver_mesa(true)
	_ok("descubrir no pisa la ficha", panel._mesa.visible and not panel._ficha.visible and not panel._rejilla.visible)
	panel._ver_mesa(false)
	InventoryManager.max_capacity -= 2000
	Demanda.olvidar()
	Demanda._contar()
	Demanda._pedidos[rec.output_item.id] = "Zoraida"
	_ok("dice para quién es", Demanda.quien_espera(rec.output_item) == "Zoraida")
	est._on_hover_enter()
	_ok("el cartel es de la estación", Cartel.es_de(est))
	est._on_hover_exit()
	_ok("y se quita al salir", not Cartel.es_de(est))
	# La maga acude al toque y suelta la herramienta al acabar.
	var maga: ProtagonistAI = get_tree().get_first_node_in_group("protagonist")
	var auto: bool = IdleAutomationManager.auto_orders
	IdleAutomationManager.auto_orders = false
	maga.state = ProtagonistAI.State.IDLE_HOME
	est._craft_timer = -30.0
	maga.acudir(est)
	await get_tree().create_timer(3.0).timeout
	_ok("la maga echa una mano", maga._manos and maga._anim_sprite.animation in [&"cucharon", &"martillo", &"varita"], [maga._anim_sprite.animation, maga.state, maga._manos, maga.global_position, maga._puesto, maga.ocupada(), maga.velocity])
	# Con un mueble en medio, llega igual.
	maga.global_position = maga._puesto + Vector2(-90, 0)
	maga._ponerse(est)
	var estorbo := Node2D.new()
	est.get_parent().add_child(estorbo)
	estorbo.global_position = maga._puesto + Vector2(-45, 0)
	SolidBase.attach(estorbo, Vector2(20, 60))
	await get_tree().create_timer(2.5).timeout
	_ok("un mueble no la para", maga._manos, [maga.global_position, maga._puesto])
	estorbo.queue_free()
	est._queue.clear()
	est._craft_timer = 1e6
	await get_tree().create_timer(0.4).timeout
	_ok("y vuelve al terminar", maga.state != ProtagonistAI.State.TRABAJANDO)
	IdleAutomationManager.auto_orders = auto
	UIManager.close_active()


## El taller que crece, los muebles amigos, los cofres, las voces, la puerta y el portal.
## Los faroles de serie en su sitio, y los aprendices estudiando delante de los libros.
func _biblioteca() -> void:
	var celdas: Array = BuildManager.FAROLES.values()
	var barril: BuildableData = BuildManager._find_buildable_by_id(&"deco_barril_deco")
	_ok("los faroles de serie no estorban", celdas.all(func(c): return (Isla.firme(GridManager.grid_to_world(c))
			and not GridManager.is_wall_cell(c) and BuildManager._estorba(c, barril) == "")), celdas)
	var antes: Dictionary = BuildManager.get_save_state().duplicate(true)
	var desde := Vector2i(-30, -1)
	var hasta: Vector2i = BuildManager.FAROLES[desde]
	for c in [desde, hasta]:
		var hay = GridManager._occupied.get(c)
		if is_instance_valid(hay):
			GridManager.remove_area(hay)
			hay.free()
	BuildManager._purgar_celdas_muertas()
	var mundo: Node = get_tree().get_first_node_in_group("world_container")
	for coste in [60, 0]:
		var f: Node2D = load("res://scenes/environment/decorations/decoration_lantern.tscn").instantiate()
		mundo.add_child(f)
		BuildManager.register_prebuilt(f, GridManager.grid_to_world(desde), &"deco_lantern", coste)
		BuildManager._recolocar_faroles()
		_ok("el farol %s" % ("comprado no se toca" if coste > 0 else "de serie va a la puerta"),
				GridManager.world_to_grid(f.global_position) == (desde if coste > 0 else hasta), f.global_position)
		GridManager.remove_area(f)
		f.free()
		BuildManager._purgar_celdas_muertas()

	var lib: Node2D = load("res://scenes/environment/research_station_library.tscn").instantiate() if get_tree().get_nodes_in_group("research_stations").is_empty() else null
	if lib != null:
		mundo.add_child(lib)
		lib.global_position = Vector2(-1500, -40)
	else:
		lib = get_tree().get_nodes_in_group("research_stations")[0]
	var hechas: Dictionary = ResearchManager.get_save_state()
	var r: ResearchData = ResearchManager._all_research[0]
	ResearchManager._completed.erase(r)
	ResearchManager._active_research = r
	ResearchManager._progress = 0.0
	var dos: Array = []
	for i in 2:
		var w: WorkerBase = load("res://scenes/characters/worker_apprentice.tscn").instantiate()
		mundo.add_child(w)
		w.global_position = lib.global_position + Vector2(-60 + i * 120, 90)
		w._capture_home()
		w._sleep_scan = 999.0
		dos.append(w)
	var vistos: Dictionary = {}
	var juntos: float = INF
	for i in 1200:
		await get_tree().physics_frame
		for w in dos:
			if w.state == GameEnums.WorkerState.WORKING:
				vistos[w._gesto] = true
		if dos.all(func(w): return w.state == GameEnums.WorkerState.WORKING):
			juntos = minf(juntos, dos[0].global_position.distance_to(dos[1].global_position))
		if vistos.has(&"") and juntos < INF:
			break
	_ok("buscan, leen y cambian de balda", vistos.has(&"alcanza") and vistos.has(&"lee") and vistos.has(&""), vistos.keys())
	_ok("dos no se pisan", juntos > 14.0 and juntos < INF, juntos)
	_ok("el estudio avanza", ResearchManager._progress > 1.0, ResearchManager._progress)
	ResearchManager._progress = r.research_time
	for i in 60:
		await get_tree().physics_frame
	_ok("al descubrirlo lo celebran", ResearchManager.is_completed(r) and dos.all(func(w): return w._gesto == &"eureka"), dos.map(func(w): return w._gesto))
	for i in 180:
		await get_tree().physics_frame
	_ok("y vuelven a lo suyo", dos.all(func(w): return w.state == GameEnums.WorkerState.IDLE), dos.map(func(w): return w.state))
	for w in dos:
		w.free()
	ResearchManager.load_save_state(hechas)
	BuildManager.load_save_state(antes)


func _taller_sala() -> void:
	var mundo: Node = get_tree().get_first_node_in_group("world_container")
	var sala: SalaTaller = mundo.get_node("SalaTaller")
	var hechas: int = StatsManager.get_stat("items_crafted_total")
	var vistos: Array = []
	for n in [0, 100, 2000]:
		StatsManager.stats["items_crafted_total"] = n
		sala._mirar()
		vistos.append([sala.nivel(), sala._retirables.size()])
	_ok("el taller crece con lo fabricado", vistos == [[1, 6], [2, 6], [3, 6]], vistos)
	var pieza: Array = sala._retirables[0]
	var estorbo := Node2D.new()
	mundo.add_child(estorbo)
	var suya: Vector2i = pieza[1].filter(func(c): return not GridManager.is_cell_occupied(c))[0]
	GridManager.place_object(suya, estorbo)
	sala._retirar()
	_ok("la pieza cede el sitio a un mueble", not pieza[0].visible)
	GridManager.remove_object(suya)
	estorbo.queue_free()
	StatsManager.stats["items_crafted_total"] = hechas
	sala._mirar()

	# Una estación con sus amigos cerca.
	var est: Workstation = null
	for e in get_tree().get_nodes_in_group("workstations"):
		if e is Workstation and e.station_type == GameEnums.StationType.CAULDRON:
			est = e
	est._queue.clear()
	var rec: RecipeData = est.get_filtered_recipes()[0]
	est._begin_craft(rec)
	var libro: Dictionary = BuildManager._grid_buildable_lookup.duplicate()
	var c0: Vector2i = GridManager.world_to_grid(est.global_position)
	for c in BuildManager._grid_buildable_lookup.keys():
		if BuildManager._grid_buildable_lookup[c] in Amigos.DE[est.station_type]:
			BuildManager._grid_buildable_lookup.erase(c)
	est._revisar()
	var solo: float = est._total_craft_time()
	var tiempos: Array = []
	for q in [[Vector2i(40, 0), &"deco_mortar_pestle"], [Vector2i(2, 1), &"deco_mortar_pestle"], [Vector2i(2, 2), &"deco_mortar_pestle"], [Vector2i(-2, 1), &"deco_potion_jar"]]:
		BuildManager._grid_buildable_lookup[c0 + q[0]] = q[1]
		est._revisar()
		tiempos.append(snappedf(solo / est._total_craft_time(), 0.01))
	_ok("los amigos ayudan de cerca y sin repetir", tiempos == [1.0, 1.05, 1.05, 1.1], tiempos)
	BuildManager._grid_buildable_lookup.assign(libro)
	for t in Amigos.DE:
		for id in Amigos.DE[t]:
			var b: BuildableData = BuildManager._find_buildable_by_id(id)
			_ok("%s existe y cabe en el taller" % id, b != null and BuildManager.cabe_en(b, GameEnums.ZoneType.WORKSHOP) and b.decoration_category != &"wall")

	# Suena la que trabaja, una por tipo, y calla al acabar.
	est._revisar()
	var iguales: Array = WorkstationManager.get_by_type(est.station_type)
	_ok("trabajando suena una", iguales.filter(func(e): e._revisar(); return e._voz._si).size() == 1)
	for e in iguales:
		e._is_crafting = false
		e._current_recipe = null
		e._queue.clear()
	est._revisar()
	_ok("y parada calla", iguales.all(func(e): e._revisar(); return not e._voz._si))
	# Brilla solo si puede hacer algo que alguien espera.
	for p in rec.get_ingredient_pairs():
		InventoryManager.add_item(p.item, p.qty)
	Demanda.olvidar()
	Demanda._contar()
	Demanda._pedidos.clear()
	Demanda._fabricar.clear()
	est._revisar()
	var sin_pedido: bool = est._util
	Demanda._pedidos[rec.output_item.id] = "Zoraida"
	est._revisar()
	_ok("brilla solo si alguien lo espera", est._util and not sin_pedido)
	Demanda.olvidar()

	# Los cofres se llenan por orden, y se abre el que recibe.
	var cofres: Array = get_tree().get_nodes_in_group("storage")
	while cofres.size() < 3:
		var nuevo: Node2D = load("res://scenes/environment/storage_chest.tscn").instantiate()
		mundo.add_child(nuevo)
		nuevo.global_position = Vector2(-1500, 0)
		cofres = get_tree().get_nodes_in_group("storage")
	var bolsa: Dictionary = InventoryManager.items.duplicate()
	var item: ItemData = rec.output_item
	InventoryManager.items.clear()
	InventoryManager._cache_dirty = true
	for c in cofres:
		c._mirar()
	_ok("bolsa vacía, cofres vacíos", cofres.all(func(c): return c.estado() == 0))
	InventoryManager.add_item(item, int(InventoryManager.max_capacity * 1.5 / cofres.size()))
	_ok("se llenan por orden", cofres[0].estado() == 2 and cofres[1].estado() == 1 and cofres[2].estado() == 0)
	_ok("se abre al guardar", cofres[1]._dibujo.frame == 4 and cofres[2]._dibujo.frame == 0)
	InventoryManager.items = bolsa
	InventoryManager._cache_dirty = true

	# La puerta: nadie cambia de sala por el muro, y se abre al llegar.
	var mal: int = 0
	for y in [-90.0, 34.0, 60.0, 180.0]:
		for d in [1.0, -1.0]:
			var a := Vector2(-770 - 300 * d, y)
			var b := Vector2(-770 + 300 * d, -y)
			for i in 600:
				var luego: Vector2 = a.move_toward(PuertaSalas.rodear(a, b), 3.0)
				mal += int(signf(a.x + 770.0) != signf(luego.x + 770.0) and absf(luego.y - 34.0) > 14.0)
				a = luego
			mal += int(a.distance_to(b) > 4.0)
	_ok("de sala a sala, siempre por la puerta", mal == 0, mal)
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	cam.goto_zone(&"taller")
	var maga: ProtagonistAI = get_tree().get_first_node_in_group("protagonist")
	var auto: bool = IdleAutomationManager.auto_orders
	IdleAutomationManager.auto_orders = false
	maga.state = ProtagonistAI.State.IDLE_HOME
	maga.global_position = Vector2(-880, 60)
	maga.cruzar_puerta()
	var puerta: PuertaSalas = mundo.get_node("PuertaSalas")
	var cruzada: float = -1.0
	for i in 400:
		await get_tree().physics_frame
		if cruzada < 0.0 and maga.global_position.x > PuertaSalas.SITIO.x:
			cruzada = puerta._t
		if maga.global_position.x > -700.0:
			break
	_ok("la maga pasa andando con la puerta abierta", maga.global_position.x > -700.0 and cruzada == 1.0, [maga.global_position, cruzada])
	_ok("y la cámara va con ella", cam.get_current_zone().name == &"recepcion")
	await get_tree().create_timer(1.2).timeout
	_ok("se cierra detrás", puerta._t == 0.0)
	IdleAutomationManager.auto_orders = auto

	# El portal del patio: un arco a cada lado, y nadie construye encima.
	var arcos: Array = get_tree().get_nodes_in_group("zone_doors").filter(func(z): return z.arco != &"")
	_ok("un arco en cada lado, enlazados", arcos.size() == 2 and arcos[0].linked_portal() == arcos[1] and arcos[1].linked_portal() == arcos[0])
	BuildManager._current_buildable = BuildManager._find_buildable_by_id(&"deco_barril_deco")
	var monedas: int = InventoryManager.arcane_coins
	InventoryManager.arcane_coins = 5000
	_ok("ante el portal no se construye", BuildManager._placement_error(GridManager.world_to_grid(Vector2(-1775, -100))) == "Ahí está el portal.", BuildManager._placement_error(GridManager.world_to_grid(Vector2(-1775, -100))))
	_ok("ni en el del patio, que está en tierra", Isla.firme(ZoneDoor.EN_PATIO) and BuildManager._estorba(GridManager.world_to_grid(ZoneDoor.EN_PATIO), BuildManager._current_buildable) != ""
			and ZoneExpansionManager.natural_rect(0).has_point(ZoneDoor.EN_PATIO))
	_ok("ni tapando la puerta", BuildManager._placement_error(GridManager.world_to_grid(PuertaSalas.DELANTE[0].get_center())) == "Por ahí se pasa a la otra sala.", BuildManager._placement_error(GridManager.world_to_grid(PuertaSalas.DELANTE[0].get_center())))
	InventoryManager.arcane_coins = monedas
	BuildManager._current_buildable = null


func _toque() -> void:
	var est: Workstation = null
	var rec: RecipeData = null
	for e in get_tree().get_nodes_in_group("workstations"):
		if e is Workstation and e.carga() == 0 and not e.get_filtered_recipes().is_empty():
			est = e
			rec = e.get_filtered_recipes()[0]
	for p in rec.get_ingredient_pairs():
		InventoryManager.add_item(p.item, p.qty * 2)
	IdleAutomationManager.auto_craft = false
	InventoryManager.remove_item(rec.output_item, InventoryManager.get_item_count(rec.output_item))
	est.start_craft(rec)
	est.dar_toque(2)
	est._craft_timer = 1e6
	await get_tree().create_timer(0.3).timeout
	var c: Array = InventoryManager.calidad.get(rec.output_item.id, [0, 0])
	_ok("el toque da perfectas", c[1] == rec.output_quantity, c)
	est.start_craft(rec)
	est._craft_timer = 1e6
	await get_tree().create_timer(0.3).timeout
	_ok("sin toque sale normal", InventoryManager.calidad[rec.output_item.id][1] == rec.output_quantity
			and InventoryManager.get_item_count(rec.output_item) == rec.output_quantity * 2)
	var estado: Dictionary = JSON.parse_string(JSON.stringify(InventoryManager.get_save_state()))
	InventoryManager.load_save_state(estado)
	_ok("la calidad se guarda", InventoryManager.calidad[rec.output_item.id][1] == rec.output_quantity)
	var cobra := func() -> int:
		var o: OrderData = OrderManager._pedido_de(rec.output_item)
		o.requested_quantity = rec.output_quantity
		o.coin_reward = 1000
		OrderManager.reset_for_prestige()
		var x = OrderManager.ActiveOrder.new()
		x.data = o
		OrderManager._active.append(x)
		var m: int = InventoryManager.arcane_coins
		OrderManager.try_complete_at(0)
		return InventoryManager.arcane_coins - m
	var con: int = cobra.call()
	var sin: int = cobra.call()
	_ok("una perfecta cobra un 60% más", absf(con / float(sin) - 1.6) < 0.02, [con, sin])


func _encargos() -> void:
	var estrella: ItemData = RecipeManager.find_recipe_by_id(EndingManager.LEGENDARY_RECIPE_ID).output_item
	_ok("la Estrella no la encarga nadie", not OrderManager._is_orderable(estrella))
	var mal: Array = []
	var todos: Array = (CustomerAI.VIP_POOL + CustomerAI.NPC_POOL).map(func(p): return StringName(String(p).get_file().get_basename()))
	for s in todos:
		if Historias.capitulos(s) != 3 or range(1, 4).any(func(k): return Historias.relato(s, k) == "" or Historias.cierre(s, k) == ""):
			mal.append(s)
	_ok("todos los clientes tienen sus tres capítulos", mal.is_empty(), mal)
	AlbumManager.load_save_state({"served": {"npc_bardo": 30},
		"fichas": {"npc_bardo": {"favorito": "hierba_lunar", "caracter": "generous", "regalos": 3}}})
	_ok("el primer encargo es el capítulo uno", AlbumManager.encargo(&"npc_bardo") == 1)
	var o: OrderData = OrderManager._pedido_de_encargo(&"npc_bardo")
	_ok("el encargo se reconoce y se puede hacer", OrderManager.es_encargo(o) and OrderManager._can_craft_now(o.requested_item), o.requested_item.id)
	AlbumManager.cerrar_encargo(&"npc_bardo")
	AlbumManager.load_save_state(JSON.parse_string(JSON.stringify(AlbumManager.get_save_state())))
	_ok("cerrarlo abre el siguiente y se guarda", AlbumManager.encargos_hechos(&"npc_bardo") == 1 and AlbumManager.encargo(&"npc_bardo") == 2)


## Los ayudantes eligen con cabeza: primero lo que espera alguien, y lo que sobra, lo último.
## Fallos que ya pasaron una vez y las demás pruebas no veían.
func _auditoria() -> void:
	var fuera: Array = []
	for f in DirAccess.get_files_at("res://scenes/environment/"):
		if not f.begins_with("resource_generator_") or not f.ends_with(".tscn"):
			continue
		var p: Node = load("res://scenes/environment/" + f).instantiate()
		var cuadros: SpriteFrames = (p.get_node("AnimatedSprite2D") as AnimatedSprite2D).sprite_frames
		for i in cuadros.get_frame_count(&"idle"):
			var t := cuadros.get_frame_texture(&"idle", i) as AtlasTexture
			if t == null or not Rect2(Vector2.ZERO, t.atlas.get_size()).encloses(t.region):
				fuera.append("%s[%d]" % [f, i])
		p.free()
	_ok("ninguna parcela se dibuja fuera de su imagen", fuera.is_empty(), fuera)

	var inv: Dictionary = InventoryManager.get_save_state()
	var cabe: int = InventoryManager.max_capacity
	InventoryManager.contar_armarios()
	var antes: int = InventoryManager.max_capacity
	InventoryManager.load_save_state(inv)
	_ok("abrir la partida no agranda la bolsa", InventoryManager.max_capacity == antes, InventoryManager.max_capacity)
	InventoryManager.load_save_state(inv)
	_ok("ni a la segunda", InventoryManager.max_capacity == antes, InventoryManager.max_capacity)
	InventoryManager.max_capacity = cabe

	var mal: Array = RecipeManager.get_all_recipes().filter(func(r):
		return String(r.output_item.id).begins_with("lingote_") and r.required_station_type != GameEnums.StationType.MYSTIC_FORGE)
	_ok("los lingotes salen de la forja", mal.is_empty(), mal.map(func(r): return r.id))
	var rep: int = InventoryManager.reputation
	InventoryManager.reputation = 10000
	_ok("prestigiar no multiplica las ventas por cuarenta", PrestigeManager.preview_stars_gain() == 25, PrestigeManager.preview_stars_gain())
	InventoryManager.reputation = rep
	InventoryManager.reputation = 15000
	SiegeManager._start()
	SiegeManager._next_wave()
	_ok("con mucha fama el asedio sigue siendo jugable", SiegeManager._to_spawn < 40 and SiegeManager._diff < 5.0, [SiegeManager._to_spawn, SiegeManager._diff])
	var torre: Node2D = load("res://scenes/environment/siege_frost_turret.tscn").instantiate()
	BuildManager._object_parent().add_child(torre)
	torre.hit(9999.0)
	_ok("una torreta cae, no se pierde", torre.is_downed() and not torre.is_queued_for_deletion())
	var monedas: int = InventoryManager.arcane_coins
	var van: int = SiegeManager._ganados
	SiegeManager._end(false)
	_ok("perder un asedio no quita nada", InventoryManager.arcane_coins >= monedas and SiegeManager._ganados == van and not torre.is_downed())
	torre.free()
	InventoryManager.reputation = rep

	var parcela: BuildableData = BuildManager._find_buildable_by_id(&"build_generador_hierbas")
	var puesta: Node2D = get_tree().get_nodes_in_group("generators")[0]
	var ahi: Vector2i = GridManager.world_to_grid(puesta.global_position)
	_ok("dos parcelas no se pisan", BuildManager._pisa_parcela(ahi + Vector2i(2, 0), parcela) and BuildManager._pisa_parcela(ahi + Vector2i(2, -2), parcela))
	_ok("pero otra cosa sí cabe al lado", not BuildManager._pisa_parcela(ahi + Vector2i(1, 0), BuildManager._find_buildable_by_id(&"build_caldero")))
	var vivos: Array = StatsManager.ACHIEVEMENTS.filter(func(a): return a.stat == "events_survived" and not EventManager.auto_run)
	_ok("todo logro se puede conseguir", vivos.is_empty(), vivos)


func _criterio() -> void:
	var T := GameEnums.ResourceType
	var gente: Array = get_tree().get_nodes_in_group("workers")
	gente.map(func(w): w.set_physics_process(false); w._release_target())
	var nodos: Array = ResourceManager._registered_nodes
	var pedidos: Array = OrderManager._active.duplicate()
	var bolsa: Dictionary = InventoryManager.items.duplicate()
	var tope: int = InventoryManager.max_capacity
	var estudio: ResearchData = ResearchManager._active_research
	ResearchManager._active_research = ResearchManager._all_research[0]   # que no pida nada
	var hierro: ItemData = ResourceManager.get_item_for_type(T.IRON_ORE)
	var cristal: ItemData = ResourceManager.get_item_for_type(T.CRYSTAL)
	OrderManager._active.clear()
	InventoryManager.items.clear()
	InventoryManager._cached_total = 0
	InventoryManager.max_capacity = 200
	# Un gólem con un cristal a los pies y una mena lejos.
	var mundo: Node = get_tree().current_scene
	var g: WorkerBase = load("res://scenes/characters/worker_golem.tscn").instantiate()
	mundo.add_child(g)
	g.set_physics_process(false)
	_ok("nace con nombre y favorito de su oficio", g.worker_name in WorkerBase.NAMES[GameEnums.WorkerType.GOLEM] and g._favorite_type in g.preferred_resource_types, g.worker_name)
	g._favorite_type = T.MAGMA_HEART
	var nuevo := func(tipo: int, item: ItemData, x: float) -> ResourceNode:
		var n := ResourceNode.new()
		n.auto_register = false
		n.resource_type = tipo
		n.item_data = item
		mundo.add_child(n)
		n.global_position = g.global_position + Vector2(x, 0)
		return n
	var cerca: ResourceNode = nuevo.call(T.CRYSTAL, cristal, 60.0)
	var lejos: ResourceNode = nuevo.call(T.IRON_ORE, hierro, 260.0)
	ResourceManager._registered_nodes = [cerca, lejos]
	var parcela := ResourceGenerator.new()   # sin ella la mena no tendría de dónde salir
	parcela.item_data = hierro
	parcela.resource_type = T.IRON_ORE
	mundo.add_child(parcela)
	parcela.set_process(false)
	Demanda.olvidar()
	_ok("sin encargos, lo más cercano", g._find_best_target() == cerca)
	var a := OrderManager.ActiveOrder.new()
	a.data = OrderData.new()
	a.data.requested_item = hierro
	a.data.requested_quantity = 1
	a.skin = &"npc_elfo_oscuro"
	OrderManager._active.append(a)
	Demanda.olvidar()
	_ok("con un pedido, lo que pide el cliente", g._find_best_target() == lejos and g._motivo == "Nyx", g._motivo)
	g.target = lejos
	g._change_state(GameEnums.WorkerState.FETCHING)
	_ok("y su ficha dice a por qué va y para quién", g._state_label() == "Va a por %s (para Nyx)" % hierro.display_name, g._state_label())
	_ok("el pedido cuenta quién ha salido a por ello", Guia.frase(Guia.plan(hierro)).ends_with("%s ya va a por ello" % g.worker_name), Guia.frase(Guia.plan(hierro)))
	var otro: WorkerBase = load("res://scenes/characters/worker_golem.tscn").instantiate()
	mundo.add_child(otro)
	otro.set_physics_process(false)
	otro.global_position = g.global_position
	otro._favorite_type = T.MAGMA_HEART
	_ok("si ya va uno, el otro hace otra cosa", otro._find_best_target() == cerca)
	g._release_target()
	g._change_state(GameEnums.WorkerState.IDLE)
	# Lo que falta aún crece: se espera al lado, y uno solo.
	ResourceManager._registered_nodes = [cerca]
	parcela.set_process(true)
	parcela.global_position = g.global_position + Vector2(90, 0)
	parcela._timer = parcela.get_effective_cooldown() - 1.0
	_ok("si está a punto de madurar, espera al lado", g._find_best_target() == parcela)
	g._espera = parcela
	_ok("y no van dos a esperar lo mismo", otro._find_best_target() == cerca)
	g._espera = null
	# Lo que sobra.
	OrderManager._active.clear()
	InventoryManager.items[cristal.id] = 40
	InventoryManager._cached_total = 40
	Demanda.olvidar()
	ResourceManager._registered_nodes = [cerca, lejos]
	_ok("de lo que sobra, después", g._find_best_target() == lejos)
	InventoryManager.items[cristal.id] = 180
	InventoryManager._cached_total = 180
	ResourceManager._registered_nodes = [cerca]
	_ok("con la bolsa casi llena, lo que sobra se queda en el campo", g._find_best_target() == null)
	g._favorite_type = T.CRYSTAL
	g._favorite_manual = true
	_ok("salvo que se lo hayas pedido tú", g._find_best_target() == cerca)
	g._vetado = cerca
	g._veto = Engine.get_physics_frames() + 99
	_ok("a donde no pudo llegar no vuelve enseguida", g._find_best_target() == null)
	# Recoger se ve: va a su lado, da sus golpes y al último lo coge.
	var veta: ResourceNode = nuevo.call(T.CRYSTAL, cristal, 60.0)
	g.target = veta
	_ok("se pone al lado, no encima", absf(g._sitio_de(veta).x - veta.global_position.x) >= WorkerBase.AL_LADO)
	g._on_arrived_at_target()
	g._update_anim(0.0)
	_ok("pica antes de coger", g.state == GameEnums.WorkerState.WORKING and veta.is_available() and g._anim_sprite.animation == &"faena")
	var tarda: float = 0.0
	while is_instance_valid(veta) and veta.is_available() and tarda < 5.0:
		g._faenar(0.1)
		tarda += 0.1
	_ok("y lo coge en un momento", tarda < 1.2 and g.target == null and g.state == GameEnums.WorkerState.IDLE, tarda)
	veta = nuevo.call(T.CRYSTAL, cristal, 60.0)
	g.target = veta
	g._on_arrived_at_target()
	g._change_state(GameEnums.WorkerState.IDLE)
	_ok("si le llaman a medias, lo deja donde estaba", g._golpes == 0 and veta.is_available())
	g._release_target()
	veta.free()
	# Cuánto cuesta, con todo lo que hay en la partida.
	OrderManager._active.assign(pedidos)
	var t0: int = Time.get_ticks_usec()
	for i in 20:
		Demanda.olvidar()
		Demanda.de(T.HERB)
	var ms: float = (Time.get_ticks_usec() - t0) / 20000.0
	_ok("la cuenta es barata (una cada segundo y medio)", ms < 8.0, ms)
	for n in [g, otro, cerca, lejos, parcela]:
		n.queue_free()
	ResourceManager._registered_nodes = nodos
	InventoryManager.items = bolsa
	InventoryManager._cached_total = bolsa.values().reduce(func(x, y): return x + y, 0)
	InventoryManager.max_capacity = tope
	ResearchManager._active_research = estudio
	Demanda.olvidar()
	await get_tree().process_frame
	gente.map(func(w): if is_instance_valid(w): w.set_physics_process(true))


func _ayudas() -> void:
	var antes: Dictionary = IdleAutomationManager.get_save_state()
	IdleAutomationManager.load_save_state({"craft": true, "orders": true})
	_ok("una partida de antes conserva sus ayudas", IdleAutomationManager.ganadas.size() == 5 and IdleAutomationManager.auto_craft)
	IdleAutomationManager.load_save_state({"craft": false, "orders": false, "research": false, "upgrade": false, "ganadas": []})
	IdleAutomationManager.set_auto(&"craft", true)
	_ok("sin ganarla no se enciende", not IdleAutomationManager.auto_craft)
	IdleAutomationManager._al_contar(&"items_crafted_total", 9)
	_ok("nueve no bastan", not IdleAutomationManager.ganada(&"craft"))
	IdleAutomationManager._al_contar(&"items_crafted_total", 10)
	_ok("a la décima se gana y se enciende", IdleAutomationManager.ganada(&"craft") and IdleAutomationManager.auto_craft)
	IdleAutomationManager.load_save_state(JSON.parse_string(JSON.stringify(antes)))
	IdleAutomationManager.auto_orders = false
	IdleAutomationManager.auto_craft = false


func _restaurar() -> void:
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	VillaManager.load_save_state({})
	villa._al_dia()
	_ok("cada proyecto tiene su ruina", villa._ruinas.size() == VillaManager.PROYECTOS.size()
			and villa._ruinas.values().all(func(r): return r.visible) and not villa._fuente.visible)
	InventoryManager.arcane_coins = 1499
	_ok("sin monedas no", not VillaManager.restaurar(&"fuente") and InventoryManager.arcane_coins == 1499)
	InventoryManager.arcane_coins = 1500
	_ok("se paga y queda", VillaManager.restaurar(&"fuente") and InventoryManager.arcane_coins == 0
			and is_equal_approx(VillaManager.efecto(&"paciencia"), 0.2))
	_ok("no se cobra dos veces", not VillaManager.restaurar(&"fuente"))
	await get_tree().create_timer(1.6).timeout
	_ok("la ruina se va y corre el agua", not villa._ruinas[&"fuente"].visible and villa._fuente.visible)
	var antes: float = EmporiumUpgradeManager._sum_effect(&"sale")
	VillaManager.load_save_state({"hechos": ["fuente", "mercado"]})
	_ok("la ventaja llega a la tienda", is_equal_approx(EmporiumUpgradeManager._sum_effect(&"sale") - antes, 0.1))
	_ok("la villa se guarda", JSON.parse_string(JSON.stringify(VillaManager.get_save_state())).hechos == ["fuente", "mercado"])


## El panel dice qué falta, y su botón lo hace.
func _pedido_explicado() -> void:
	InventoryManager.max_capacity = 2000
	OrderManager.reset_for_prestige()
	var est: Workstation = get_tree().get_nodes_in_group("workstations").filter(func(e): return e is Workstation and e.carga() == 0 and not e.get_filtered_recipes().is_empty())[0]
	var rec: RecipeData = est.get_filtered_recipes()[0]
	var item: ItemData = rec.output_item
	InventoryManager.remove_item(item, InventoryManager.get_item_count(item))
	for p in rec.get_ingredient_pairs():
		InventoryManager.remove_item(p.item, InventoryManager.get_item_count(p.item))
	var p1: Dictionary = Guia.plan(item, 1)
	_ok("dice qué falta y no se queda mudo", p1.paso not in [&"listo", &"fabricar"] and Guia.frase(p1).contains("Falta"), Guia.frase(p1))
	for p in rec.get_ingredient_pairs():
		InventoryManager.add_item(p.item, p.qty)
	var p2: Dictionary = Guia.plan(item, 1)
	_ok("con todo, propone fabricar y lo hace", p2.paso == &"fabricar" and Guia.fabricar(p2) == 1, p2.texto)
	_ok("y luego espera", Guia.plan(item, 1).paso == &"esperar")
	InventoryManager.add_item(item, 1)
	_ok("y luego entrega", Guia.plan(item, 1).paso == &"listo")
	var mudos: Array = []
	for r in RecipeManager.get_all_recipes():
		var x: Dictionary = Guia.plan(r.output_item, 99)
		if x.texto == "" or Guia.frase(x) == "":
			mudos.append(r.id)
	_ok("ningún pedido se queda sin explicar", mudos.is_empty(), mudos)
	_ok("siempre hay un objetivo", Guia.objetivo().titulo != "", Guia.objetivo().titulo)


## Lo que ve quien empieza: nada automático y un objetivo claro.
func _partida_nueva() -> void:
	var limpio = load("res://scripts/managers/idle_automation_manager.gd").new()
	_ok("una partida nueva empieza a mano", limpio.ganadas.is_empty() and not limpio.auto_orders and not limpio.auto_craft)
	limpio.free()


## Los seis gestos: bien hechos dan perfecta, sin tocar nada dan normal y todos acaban.
func _gestos() -> void:
	for tipo in ToqueMagico.VERBO:
		var g: Gestos.Gesto = Gestos.para(tipo)
		var t: float = _jugar(g, true)
		_ok("%s: bien hecho sale perfecta" % ToqueMagico.VERBO[tipo], g.suma() >= 5 and t < 9.0, [g.puntos, snappedf(t, 0.1)])
		g = Gestos.para(tipo)
		g.raton = Vector2(3, 3)
		t = _jugar(g, false)
		_ok("%s: sin hacer nada sale normal" % ToqueMagico.VERBO[tipo], g.hecho() and g.suma() < 3, [g.puntos, snappedf(t, 0.1)])


func _jugar(g: Gestos.Gesto, bien: bool) -> float:
	var t: float = 0.0
	while not g.hecho() and t < 20.0:
		if bien:
			if g is Gestos.Remover:
				g.mueve(g.tam * 0.5 + Vector2.from_angle(g.chispa) * g.RADIO)
			elif g is Gestos.Martillar and g.golpes[g.puntos.size()] - g.t < 0.02:
				g.pulsa(true, false)
			elif g is Gestos.Runas and not g.mostrando():
				g.elige(g.orden[g.puntos.size()])
			elif g is Gestos.Trazar:
				g.mueve(Vector2(g.x, g.curva(g.x)))
			elif g is Gestos.Invocar:
				g.pulsa(g.radio < g.anillo, false)
			elif g is Gestos.Enfocar:
				g.mueve(Vector2(10.0 + g.foco * (g.tam.x - 20.0), 20.0))
				if absf(g.lente - g.foco) < 0.02:
					g.pulsa(true, false)
		if g.hecho():
			break
		g.avanza(1.0 / 60.0)
		t += 1.0 / 60.0
	return t


## Quien vuelve sale a saludar, compra en la tienda y no está en dos sitios a la vez.
func _reacciones() -> void:
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	cam.goto_zone(&"taller")
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	OrderManager.reset_for_prestige()
	VillaManager.load_save_state({})
	var fiestas: Array = [0]
	VillaManager.completada.connect(func(): fiestas[0] += 1)
	var hora: float = CalendarManager._hora_forzada
	CalendarManager._hora_forzada = 0.98   # de noche también tiene que verse
	CalendarManager.time_of_day = 0.98
	villa._process(0.1)
	var hada = villa.vecinos.filter(func(v): return v.skin == "npc_hada_visitante")[0]
	InventoryManager.arcane_coins = 10000000
	VillaManager.restaurar(&"fuente")
	_ok("quien vuelve sale a celebrarlo", hada.alegre > 0.0 and hada.spr.visible and hada.pos.distance_to(VillaDatos.FUENTE) < 90.0, hada.pos)
	for paso in 20:
		villa._process(0.1)
	_ok("de noche no se desvanece celebrando", hada.spr.modulate.a == 1.0)
	CalendarManager.fijar_hora(0.5)
	CalendarManager.time_of_day = 0.5
	for paso in 100:
		villa._process(0.1)
	_ok("y luego se va a pasear", hada.alegre <= 0.0 and hada.a >= 0 or hada.espera > 0.0)
	for v in villa.vecinos:   # quien esté pegado a ella se llevaría el saludo
		if v != hada and v.pos.distance_to(hada.pos) < 90.0:
			v.spr.visible = false
	_ok("un clic en alguien lo saluda", villa.tocar(VillaViva.a_mundo(hada.pos) - Vector2(0, 20)) and hada.alegre > 0.0)
	_ok("un clic en la hierba, no", not villa.tocar(Vector2(99999, 0)))
	var cuantas: int = 0
	for k in 400:
		cuantas += int(OrderManager._alguien(1) == &"npc_hada_visitante")
	_ok("compra a menudo", cuantas > 70 and cuantas < 190, "%d de 400" % cuantas)
	for p in VillaManager.PROYECTOS:
		VillaManager.restaurar(p.id)
	_ok("al completarla hay fiesta, una vez", fiestas[0] == 1 and villa._fiesta > 0.0 and VillaManager.entera())
	_ok("todos tienen saludo", VillaManager.PROYECTOS.all(func(p): return VillaManager.saludo(p.vecino) != ""))
	for paso in 300:
		villa._process(0.1)
	_ok("la fiesta se acaba", villa._fiesta <= 0.0)
	VillaManager.load_save_state({})
	CalendarManager._hora_forzada = hora


## Recoger con un clic, sin dejar restos.
func _cosecha() -> void:
	var g: ResourceGenerator = null
	for x in get_tree().get_nodes_in_group("generators"):
		if x._current_node != null and is_instance_valid(x._current_node) and x._current_node.is_available() \
				and x.item_data != null and x.min_natural_level <= ZoneExpansionManager.natural_level:
			g = x
			break
	_ok("hay una parcela madura", g != null)
	if g == null:
		return
	var tope: int = InventoryManager.max_capacity
	InventoryManager.max_capacity = InventoryManager.get_total_count() + 100
	var habia: int = InventoryManager.get_item_count(g.item_data)
	var nodo: Node = g._current_node
	_ok("un clic la recoge", g.cosechar() and InventoryManager.get_item_count(g.item_data) == habia + g.yield_per_node)
	_ok("y otro clic ya no", not g.cosechar())
	g.clicked.emit(g)
	_ok("y abre su ficha", UIManager.get_active_panel_name() == &"generator")
	UIManager.close_active()
	await get_tree().process_frame
	await get_tree().process_frame
	_ok("lo recogido no se queda escondido", not is_instance_valid(nodo))
	InventoryManager.max_capacity = tope
	Contratos._renovar()
	var ofrece: Array = Contratos.candidatos_crudos().map(func(c): return int(c.type))
	var sin: Array = Contratos.PRIMERO.filter(func(t): return Contratos._contar_activos(t) == 0)
	_ok("la bolsa trae los oficios que faltan", sin.slice(0, 3).all(func(t): return t in ofrece), ofrece)


## Los capítulos del tutorial, lo que se va abriendo y el comienzo.
## El modo compañero: nada saca de él salvo pedirlo, y todo vuelve a su sitio al salir.
func _companero() -> void:
	var ui = get_tree().current_scene.find_child("CompactUI", true, false)
	var cam = get_tree().get_first_node_in_group("zone_camera")
	var maga := get_tree().get_first_node_in_group("protagonist") as ProtagonistAI
	var zona: StringName = cam.get_current_zone().name
	var musica: int = AudioServer.get_bus_index(&"Music")
	var efectos: int = AudioServer.get_bus_index(&"SFX")
	var antes := [AudioServer.get_bus_volume_db(musica), AudioServer.get_bus_volume_db(efectos), AudioManager.get_save_state()]
	var gustos := [Preferencias.compania, Preferencias.volumen, Preferencias.ritmo, Preferencias.campanita]
	var ficheros: Dictionary = {}
	for f in [Cajon.TAREAS, Cajon.NOTAS, Preferencias.RUTA]:
		ficheros[f] = FileAccess.get_file_as_bytes(f) if FileAccess.file_exists(f) else null
	var tareas: Array = ui.cajon.tareas.duplicate(true)
	Preferencias.volumen = 0.5
	Preferencias.campanita = false

	WindowController.enter_compact_mode()
	await get_tree().create_timer(1.5).timeout
	_ok("la ventanita se ve nítida", cam.zoom.is_equal_approx(Vector2.ONE * 1.5) and cam.position == cam.position.round(), [cam.zoom, cam.position])
	_ok("en compañía la música baja y los efectos callan", AudioServer.get_bus_volume_db(musica) < antes[0] - 5.0 and AudioServer.get_bus_volume_db(efectos) <= -79.0)
	_ok("sin tocar los volúmenes guardados", AudioManager.get_save_state() == antes[2])

	for p in [&"inventory", &"album", &"orders"]:
		UIManager.open(p)
	_ok("un panel no saca de la ventanita", WindowController.is_compact() and UIManager._active_panel_name == &"" and ui.ficha.visible)
	var e: Workstation = null
	var r: RecipeData = null
	for s in WorkstationManager._stations:
		if r == null and s is Workstation and not s._is_crafting and not s.get_filtered_recipes().is_empty():
			e = s
			r = s.get_filtered_recipes()[0]
	for par in r.get_ingredient_pairs():
		InventoryManager.add_item(par.item, par.qty * 2)
	WorkstationManager.workstation_clicked.emit(e)
	await get_tree().process_frame
	var botones: Array = ui.ficha.find_children("*", "Button", true, false).filter(func(b): return b.icon != null)
	_ok("la estación enseña lo que se puede hacer", WindowController.is_compact() and not botones.is_empty() and botones.size() <= ui.RECETAS, botones.size())
	if not botones.is_empty():
		botones[0].pressed.emit()
		_ok("y se fabrica desde ahí", e._is_crafting)

	for i in WindowController.TAMANOS.size():
		var cual: int = Preferencias.compania
		WindowController.cambiar_tamano()
		_ok("tamaño siguiente y apuntado", Preferencias.compania == (cual + 1) % 3 and _apuntado("tamano") == Preferencias.compania)

	ui.cajon.tareas = []
	ui.cajon.apuntar("Probar")
	ui.cajon.tareas[0].done = true
	ui.cajon._guardar_tareas()
	var leidas = JSON.parse_string(FileAccess.get_file_as_string(Cajon.TAREAS))
	_ok("las tareas se guardan", leidas == [{"text": "Probar", "done": true}], leidas)
	ui.cajon.abrir(&"notas")
	ui.cajon._notas.text = "hola"
	ui.cajon._por_guardar = 1.0
	ui.cajon.abrir(&"")
	_ok("las notas se guardan al cerrar", FileAccess.get_file_as_string(Cajon.NOTAS) == "hola")

	maga.state = ProtagonistAI.State.IDLE_HOME
	ui.cajon.empezar()
	await get_tree().physics_frame
	await get_tree().physics_frame
	_ok("al concentrarse, la maga lee y baja la luz", maga._compania == &"leer" and WorldModulate.velo != Color.WHITE
			and (not maga.sentada() or maga._anim_sprite.animation == &"leer"), maga._anim_sprite.animation)
	ui.cajon.queda = 0.01
	await get_tree().create_timer(0.1).timeout
	_ok("luego viene el té", ui.cajon.fase == &"descanso" and ui.cajon.rondas == 1 and maga._compania == &"te")
	ui.cajon.empezar()
	_ok("en pausa se levanta", maga._compania == &"" and ui.cajon.fase == &"descanso")
	ui.cajon.terminar()
	_ok("y se deja cuando se quiera", ui.cajon.fase == &"" and ui.cajon.rondas == 1)
	ui.cajon.rondas = 0

	var a := {"cuando": 0.0, "ventas": 1, "monedas": 10, "hechas": 2, "rondas": 0}
	var b := {"cuando": 600.0, "ventas": 3, "monedas": 110, "hechas": 2, "rondas": 1}
	_ok("al volver se cuenta lo ocurrido", ui.resumen(a, b, []).size() == 2, ui.resumen(a, b, []))
	b.cuando = 30.0
	_ok("un vistazo no merece resumen", ui.resumen(a, b, []).is_empty())

	WindowController.exit_compact_mode()
	_ok("al salir, el sonido de siempre", is_equal_approx(AudioServer.get_bus_volume_db(musica), antes[0]) and is_equal_approx(AudioServer.get_bus_volume_db(efectos), antes[1]))
	_ok("y la luz también", WorldModulate.velo == Color.WHITE and maga._compania == &"" and not ui.visible)
	UIManager.open(&"inventory")
	_ok("los paneles vuelven a abrirse", UIManager._active_panel_name == &"inventory", UIManager._active_panel_name)
	UIManager.close_active()

	ui.cajon.tareas = tareas
	Preferencias.compania = gustos[0]
	Preferencias.volumen = gustos[1]
	Preferencias.ritmo = gustos[2]
	Preferencias.campanita = gustos[3]
	for f in ficheros:
		if ficheros[f] == null:
			DirAccess.remove_absolute(f)
		else:
			FileAccess.open(f, FileAccess.WRITE).store_buffer(ficheros[f])
	cam.goto_zone(zona)
	await get_tree().create_timer(1.0).timeout


func _apuntado(clave: String) -> int:
	var cfg := ConfigFile.new()
	cfg.load(Preferencias.RUTA)
	return cfg.get_value("compania", clave, -1)


func _tutorial() -> void:
	var T := TutorialManager
	var antes: Dictionary = T.get_save_state()
	var hora: float = CalendarManager._hora_forzada
	_ok("un texto por paso", T.PASOS.size() == T.Step.DONE)
	_ok("frases cortas y con cara", T.PASOS.all(func(p): return p.texto.length() < 150 and p.gesto < 6 and p.boton != ""))
	# Todo lo que se esconde al principio tiene quien lo abra.
	var tapa: Array = [&"inventory", &"orders", &"siege"]
	for g in PanelTabs.GRUPOS:
		tapa.append_array(PanelTabs.GRUPOS[g].map(func(t): return t.id))
	var abren: Array = T.APERTURA.map(func(a): return a.id) + [&"siege"]   # lo abren las huellas: se mira al final
	for p in T.PASOS:
		abren.append_array(p.get("abre", []))
	_ok("nada se queda escondido", tapa.all(func(x): return x in abren), tapa.filter(func(x): return x not in abren))
	# Una partida de antes no pierde ningún botón.
	T.load_save_state({"tutorial_done": true, "consejos": [], "paso": -1})
	_ok("las partidas de antes lo tienen todo", tapa.all(T.esta_abierto) and not T.active and not T.en_guia())
	T.load_save_state({"tutorial_done": false, "consejos": ["orders"]})
	_ok("aunque no acabaran el viejo", tapa.all(T.esta_abierto) and not T.active)
	# A mitad: sigue por donde iba, también desde el disco.
	var hud: CanvasLayer = get_tree().current_scene.get_node("HUD")
	T.load_save_state(JSON.parse_string(JSON.stringify({"tutorial_done": false, "paso": T.Step.WELCOME, "abiertos": ["build"]})))
	_ok("a mitad sigue donde iba", T.active and T.current_step == T.Step.WELCOME and not OrderManager.auto_generate)
	_ok("con sus botones y no más", hud.commerce_button.visible and not hud.siege_button.visible
			and not hud.archive_button.visible and PanelTabs.panel_de_entrada(&"comercio") == &"build")
	await get_tree().process_frame
	var duendes: Array = get_tree().get_nodes_in_group("workers").filter(func(w): return w.worker_type == GameEnums.WorkerType.DUENDE)
	_ok("el duende aún no ha venido", duendes.all(func(w): return w.modulate.a == 0.0))
	UIManager.open(&"stats")
	_ok("abrirlo por otro lado también vale", T.esta_abierto(&"stats") and hud.archive_button.visible)
	UIManager.close_active()
	T.skip()
	_ok("saltar lo abre todo", tapa.all(T.esta_abierto) and hud.siege_button.visible and not T.active
			and OrderManager.auto_generate and duendes.all(func(w): return w.modulate.a == 1.0))
	_ok("y no lo guarda como a medias", not T.get_save_state().has("abiertos") and T.get_save_state().paso == -1)
	# Los capítulos 3 y 4, con la tienda en marcha.
	T.load_save_state({"tutorial_done": true, "paso": T.Step.VILLA, "abiertos": []})
	_ok("los otros capítulos no paran la tienda", T.en_guia() and not T.active and T.objetivo(true).titulo == "La fuente")
	UIManager.open(&"villa")
	_ok("ver la villa los termina", T.current_step == T.Step.DONE)
	UIManager.close_active()
	T.hablando = false
	StatsManager.stats["orders_completed"] = 500
	for i in T.APERTURA.size():
		T._novedad()
	_ok("vendiendo se abre lo demás", T.APERTURA.all(func(a): return T.esta_abierto(a.id) or a.id == &"isla"), T.abiertos)
	var ogros: Dictionary = SiegeManager.get_save_state()
	var isla: Dictionary = IslaManager.get_save_state().duplicate(true)
	SiegeManager.load_save_state({})
	var sin: bool = T.esta_abierto(&"siege")
	SiegeManager.ver_escena(&"huellas")
	_ok("el asedio lo abren las huellas, no las ventas", not sin and T.esta_abierto(&"siege") and hud.siege_button.visible)
	SiegeManager.load_save_state(ogros)
	IslaManager.load_save_state(isla)
	# El comienzo, saltado: todo vuelve a su sitio.
	var intro: Intro = Intro.poner(get_tree())
	var prota: Node2D = get_tree().get_first_node_in_group("protagonist")
	_ok("comienza de noche y sin interfaz", CalendarManager.get_darkness() == 1.0 and not hud.visible and not prota.visible)
	_ok("uno a la vez", Intro.poner(get_tree()) == null)
	intro._salir()
	await intro.fin
	_ok("al saltarlo vuelve todo", hud.visible and prota.visible and prota.can_process()
			and get_tree().get_nodes_in_group("lanterns").all(func(l): return not l.apagado))
	await _escena()
	await _episodios()
	await _historia_maga()
	CalendarManager._hora_forzada = hora
	T.load_save_state(antes)


## Los episodios de los clientes: cuándo se abren, que se leen enteros por los dos
## caminos y qué dejan.
func _episodios() -> void:
	var album: Dictionary = AlbumManager.get_save_state()
	var rep: int = InventoryManager.reputation
	for t in get_tree().get_nodes_in_group("escena"):
		t._salir()
	var skins: Array = Episodios.E.keys()
	var fs: Dictionary = {}
	for s in skins:
		fs[String(s)] = {"favorito": "", "caracter": "normal", "regalos": 0, "encargos": 3}
	var avisos: Array = []
	var recuerdos: Array = []
	var a_uno := func(s, otros): avisos.append([s, otros])
	var a_dos := func(s): recuerdos.append(s)
	AlbumManager.episodio_listo.connect(a_uno)
	AlbumManager.episodio_visto.connect(a_dos)
	InventoryManager.reputation = 0
	AlbumManager.load_save_state({"served": {}, "fichas": fs})
	AlbumManager.mirar_episodios()
	_ok("sin reputación nadie cuenta nada", avisos.is_empty() and AlbumManager.pendientes().is_empty())
	InventoryManager.reputation = 1000
	_ok("con 1000 avisa Tomás, y solo él", avisos == [[&"npc_aldeano", 0]], avisos)
	var tope: int = Episodios.E[skins[-1]].rep
	InventoryManager.reputation = tope
	InventoryManager.reputation = tope + 100
	_ok("los demás, juntos en un solo aviso", avisos.size() == 2 and avisos[1] == [skins[1], skins.size() - 2], avisos)
	_ok("los 44 clientes tienen el suyo", skins.size() == 44 and Historias.H.keys().all(Episodios.hay), skins.size())
	_ok("y cada uno deja un recuerdo distinto", skins.map(func(s): return Episodios.E[s].recuerdo).all(func(r): return skins.filter(func(s): return Episodios.E[s].recuerdo == r).size() == 1))
	var hojas: Array = []
	for vez in 2:
		for skin in skins:
			var ep: Dictionary = Episodios.E[skin]
			var e: Episodio = Episodio.abrir(get_tree(), skin)
			_ok("%s: se abre, y de uno en uno" % skin, e != null and Episodio.abrir(get_tree(), skin) == null and Episodio.leyendo)
			if vez == 0:
				_ok("%s: sus dibujos cuadran" % skin, load("res://art/sprites/ui/clientes/%s_cuerpo.png" % skin).get_size() == Escena.TAM * 3.0
						and load("res://art/sprites/ui/clientes/%s_cara.png" % skin).get_size() == Episodio.CARA_CLIENTE.size * Vector2(6, 4)
						and load("res://art/sprites/ui/episodios/%s.png" % ep.fondo).get_size() == Vector2(640, 360) and ResourceLoader.exists(AudioManager.ESCENAS_DIR + ep.musica + ".ogg"))
				e._salir()   # a medias
				await e.fin
				_ok("%s: dejarlo a medias no lo gasta" % skin, skin in AlbumManager.pendientes() and not skin in recuerdos)
				e = Episodio.abrir(get_tree(), skin)
			var vistas: Array = []
			var largas: Array = []
			var papel: int = 0
			var clics: int = 0
			while not e._acabada and clics < 200:
				clics += 1
				if e._n >= 0 and e._hoja.visible:
					papel += 1
				elif e._n >= 0 and not e._frase[2] in vistas:
					vistas.append(e._frase[2])
					if e._frase[2].length() > 105 or e._frase[2] == "":
						largas.append(e._frase[2])
				if e._pregunta() and not e._hablando():
					await get_tree().process_frame
					await get_tree().process_frame
					if e._caja.get_rect().end.y > e._velo.size.y:
						largas.append("se sale la caja: " + e._frase[2])
					e._responder(e._frase[3][vez])
				else:
					e._pasar()
			_ok("%s: se lee entero" % skin, e._acabada and e.terminado and vistas.size() >= 25 and papel == int(ep.has("pagina")), [vistas.size(), papel])
			_ok("%s: ninguna frase se sale" % skin, largas.is_empty(), largas)
			await e.fin
			_ok("%s: queda visto, con su respuesta" % skin, AlbumManager.visto(skin) and int(AlbumManager.fichas[skin].episodio) == vez)
			var r: BuildableData = BuildManager._find_buildable_by_id(ep.recuerdo)
			_ok("%s: deja su recuerdo" % skin, r != null and r.cost == 0 and r.icon != null and r.scene != null and r in BuildManager.get_unlocked_buildables())
			if ep.has("pagina"):
				hojas.append(AlbumManager.hoja_de(skin))
	_ok("cada hoja tiene su número y releer no lo cambia", hojas == [1, 2, 3, 1, 2, 3], hojas)
	_ok("el recuerdo se da una sola vez", recuerdos == skins, recuerdos)
	await get_tree().process_frame
	_ok("al acabar no queda nada puesto", not Episodio.leyendo and get_tree().get_first_node_in_group("escena") == null)
	AlbumManager.load_save_state(JSON.parse_string(JSON.stringify(AlbumManager.get_save_state())))
	_ok("y se guarda", skins.all(AlbumManager.visto) and AlbumManager.pendientes().is_empty())
	AlbumManager.episodio_listo.disconnect(a_uno)
	AlbumManager.episodio_visto.disconnect(a_dos)
	InventoryManager.reputation = rep
	AlbumManager.load_save_state(album)


## Los seis capítulos de la maga: por orden, cada uno con lo suyo, y por los dos caminos.
func _historia_maga() -> void:
	var album: Dictionary = AlbumManager.get_save_state()
	var rep: int = InventoryManager.reputation
	var villa: Dictionary = VillaManager.get_save_state()
	var meta: Array = [EndingManager.meta_vista, EndingManager.emporium_completed_flag]
	for t in get_tree().get_nodes_in_group("escena"):
		t._salir()
		await t.fin
	var avisos: Array = []
	var recuerdos: Array = []
	var a_uno := func(i): avisos.append(i)
	var a_dos := func(i): recuerdos.append(i)
	AlbumManager.capitulo_listo.connect(a_uno)
	AlbumManager.capitulo_visto.connect(a_dos)
	AlbumManager.load_save_state({})
	VillaManager.hechos.clear()
	InventoryManager.reputation = 0
	EndingManager.meta_vista = false
	EndingManager.emporium_completed_flag = false
	var abre: Array = [
		func(): EndingManager.meta_vista = true; InventoryManager.reputation = HistoriaMaga.REP,
		func(): VillaManager.hechos.append_array([&"fuente", &"cabana"]),
		func(): Episodios.CON_HOJA.keys().slice(0, 2).map(func(s): AlbumManager.fichas[s] = {"episodio": 0}),
		func(): AlbumManager.fichas[Episodios.CON_HOJA.keys()[2]] = {"episodio": 0},
		func(): VillaManager.hechos.assign(VillaManager.PROYECTOS.map(func(p): return p.id)),
		func(): EndingManager.emporium_completed_flag = true]
	var n: int = HistoriaMaga.CAPITULOS.size()
	for vez in 2:
		for i in n:
			var c: Dictionary = HistoriaMaga.CAPITULOS[i]
			if vez == 0:
				AlbumManager.mirar_maga()
				_ok("maga %d: cerrado hasta que toca" % (i + 1), AlbumManager.capitulo_pendiente() == -1 and avisos.size() == i, avisos)
				abre[i].call()
				AlbumManager.mirar_maga()
				AlbumManager.mirar_maga()
				_ok("maga %d: avisa una vez" % (i + 1), AlbumManager.capitulo_pendiente() == i and avisos == range(i + 1), avisos)
				var a_medias: EpisodioMaga = EpisodioMaga.poner_en(get_tree(), i)
				a_medias._salir()
				await a_medias.fin
				_ok("maga %d: a medias no se gasta" % (i + 1), AlbumManager.capitulo_pendiente() == i and recuerdos.size() == i)
			elif i == 4:
				EndingManager.emporium_completed_flag = false   # la otra rama
			var e: EpisodioMaga = EpisodioMaga.poner_en(get_tree(), i)
			var vistas: Dictionary = {}
			var malas: Array = []
			var papeles: Dictionary = {}
			var clics: int = 0
			while not e._acabada and clics < 260:
				clics += 1
				if e._n >= 0 and e._hoja.visible:
					papeles[e._n] = true
				elif e._n >= 0:
					var f: String = e._frase[2]
					vistas[f] = true
					if f.length() > 105 or f == "" or (e._quien == Episodios.C and not e._cliente.visible) or (e._quien == Episodios.M and e._sin_maga):
						malas.append(f)
				if e._pregunta() and not e._hablando():
					e._responder(e._frase[3][vez])
				else:
					e._pasar()
			_ok("maga %d: se lee entero" % (i + 1), e._acabada and e.terminado and vistas.size() >= 25 and papeles.size() == c.get("paginas", []).size(), [vistas.size(), papeles.size()])
			_ok("maga %d: cabe, y habla quien está" % (i + 1), malas.is_empty(), malas)
			await e.fin
			_ok("maga %d: queda apuntado" % (i + 1), AlbumManager.capitulos.size() == (i + 1 if vez == 0 else n) and AlbumManager.capitulos[i] == vez)
			if vez == 0:
				var r: BuildableData = BuildManager._find_buildable_by_id(c.recuerdo)
				_ok("maga %d: deja su recuerdo" % (i + 1), r != null and r.cost == 0 and r.icon != null and r.scene != null and r in BuildManager.get_unlocked_buildables() and c.queda.size() == 2)
				for f in c.guion:
					var hay: bool = true
					match f[0]:
						HistoriaMaga.ENTRA: hay = f[1] == &"" or ResourceLoader.exists("res://art/sprites/ui/clientes/%s_cuerpo.png" % f[1])
						HistoriaMaga.FONDO: hay = ResourceLoader.exists("res://art/sprites/ui/episodios/%s.png" % f[1])
						HistoriaMaga.SUENA: hay = AudioManager._sfx_cache.has(f[1])
					if not hay:
						_ok("maga %d: falta %s" % [i + 1, f[1]], false)
				_ok("maga %d: su música existe" % (i + 1), ResourceLoader.exists(AudioManager.ESCENAS_DIR + c.musica + ".ogg") and ResourceLoader.exists("res://art/sprites/ui/episodios/%s.png" % c.fondo))
	_ok("los recuerdos de la maga, una sola vez", recuerdos == range(n), recuerdos)
	var foto: String = JSON.stringify(AlbumManager.get_save_state())
	AlbumManager.load_save_state(JSON.parse_string(foto))
	_ok("la historia de la maga se guarda", AlbumManager.capitulos == [1, 1, 1, 1, 1, 1] and AlbumManager._maga_avisada == 5 and AlbumManager.capitulo_pendiente() == -1)
	AlbumManager.capitulo_listo.disconnect(a_uno)
	AlbumManager.capitulo_visto.disconnect(a_dos)
	InventoryManager.reputation = rep
	VillaManager.load_save_state(villa)
	EndingManager.meta_vista = meta[0]
	EndingManager.emporium_completed_flag = meta[1]
	AlbumManager.load_save_state(album)


## Con una escena delante, del juego no se oye nada; al acabar vuelve.
func _sonido_escena(e: Escena) -> void:
	var juego: int = AudioServer.get_bus_index(AudioManager.JUEGO_BUS)
	await get_tree().create_timer(AudioManager.CALLAR_JUEGO + 0.3).timeout
	_ok("la escena calla al juego y pone su música", AudioServer.is_bus_mute(juego) and AudioManager._de_escena.playing
			and AudioManager._de_escena.stream.loop and is_equal_approx(AudioManager._de_escena.volume_linear, 1.0))
	_ok("todo el juego pasa por lo que se calla", [&"Music", &"SFX", &"Ambiente"].all(func(b): return AudioServer.get_bus_send(AudioServer.get_bus_index(b)) == AudioManager.JUEGO_BUS))
	AudioManager.play_named(&"ui_click")
	AudioManager.play_named(&"trampa")
	var buses: Dictionary = {}
	for p in AudioManager._sfx_pool:
		if p.playing:
			buses[p.stream] = p.bus
	_ok("sus botones se oyen y los golpes de fuera no", buses.get(AudioManager._sfx_cache[&"ui_click"]) == AudioManager.ESCENA_SFX_BUS
			and buses.get(AudioManager._sfx_cache[&"trampa"]) == AudioManager.SFX_BUS)


## Las escenas grandes de la maga, de principio a fin.
func _escena() -> void:
	var cuerpo: Texture2D = load("res://art/sprites/ui/maga/cuerpo.png")
	var cara: Texture2D = load("res://art/sprites/ui/maga/cara.png")
	_ok("los dibujos de la maga cuadran", cuerpo.get_size() == Escena.TAM * 3.0 and cara.get_size() == Escena.CARA.size * Vector2(6, 4)
			and load(Bocadillo.RETRATO).get_size() == Vector2(6, 1) * Bocadillo.LADO)
	_ok("cada capítulo tiene su escena", TutorialManager.PASOS.filter(func(p): return p.has("escena")).map(func(p): return p.cap) == [0, 1, 2, 3]
			and TutorialManager.PASOS.all(func(p): return not p.has("escena") or Escena.GUIONES.has(p.escena)))
	for cual in Escena.GUIONES:
		var e: Escena = Escena.poner(get_tree(), cual, "la fuente")
		if cual == &"llegada":
			await _sonido_escena(e)
		var acaba: Array = [false]
		e.fin.connect(func(): acaba[0] = true)
		_ok("%s: una a la vez" % cual, Escena.poner(get_tree(), cual) == null)
		var vistas: Array = []
		var clics: int = 0
		while not e._acabada and clics < 40:
			clics += 1
			if not e._frase[2] in vistas:
				vistas.append(e._frase[2])
			if e._pregunta() and not e._hablando():
				e._pasar()
				_ok("%s: la pregunta espera respuesta" % cual, e._pregunta() and e._opciones.get_child_count() == 2)
				e._responder(e._frase[3][clics % 2])
			else:
				e._pasar()
		_ok("%s: se lee entera y se cierra" % cual, e._acabada and vistas.size() >= Escena.GUIONES[cual].size()
				and vistas.all(func(t): return t.length() < 110 and not "%s" in t), vistas.size())
		await e.fin
		_ok("%s: y no deja nada delante" % cual, acaba[0] and get_tree().get_first_node_in_group("escena") == null)
	await get_tree().create_timer(AudioManager.VOLVER_JUEGO + 0.3).timeout
	var juego: int = AudioServer.get_bus_index(AudioManager.JUEGO_BUS)
	_ok("al acabar vuelve el sonido del juego", not AudioServer.is_bus_mute(juego) and is_equal_approx(AudioServer.get_bus_volume_linear(juego), 1.0) and not AudioManager._de_escena.playing)


func _vinculos() -> void:
	var mundo: Node = get_tree().current_scene
	var otros: Array = get_tree().get_nodes_in_group("workers")
	otros.map(func(w): w.remove_from_group("workers"); w.set_physics_process(false))
	var centro: Vector2 = GridManager.get_zone_rect(GameEnums.ZoneType.NATURE).get_center()
	var banco: Node2D = load("res://scenes/environment/decorations/decoration_garden_bench.tscn").instantiate()
	mundo.add_child(banco)
	banco.global_position = centro
	var punto: PuntoSocial = banco if banco is PuntoSocial else banco.find_children("*", "PuntoSocial", true, false)[0]
	var nuevo := func(x: float, ejes: Array) -> WorkerBase:
		var w: WorkerBase = load("res://scenes/characters/worker_golem.tscn").instantiate()
		mundo.add_child(w)
		w.global_position = centro + Vector2(x, 90)
		w._home_position = w.global_position
		w._vida.fijar_ejes(ejes[0], ejes[1], ejes[2], ejes[3])
		w.wtrait = WorkerBase.Trait.DILIGENTE
		return w
	var a: WorkerBase = nuevo.call(-60, [false, false, true, false])
	var b: WorkerBase = nuevo.call(60, [true, true, false, true])
	a.worker_name = "Ana"
	b.worker_name = "Bruno"
	Engine.time_scale = 4.0
	# Reñir, y hacer las paces.
	for i in VidaSocial.UMBRAL_CONFLICTO:
		a._vida._registrar_encuentro(b)
	_ok("sin nada en común acaban riñendo", a._vida.enemistado_con(b._vida) and b._vida.enemistado_con(a._vida) and a._vida.rinas() == [b])
	_ok("se puede mediar", Mediacion.pega(a, b) == "", Mediacion.pega(a, b))
	var maga: Node2D = get_tree().get_first_node_in_group("protagonist")
	maga.state = maga.State.IDLE_HOME
	var m := Mediacion.empezar(a, b, true)
	_ok("los dos acuden", a.citado() and b.citado() and not a.disponible())
	await get_tree().create_timer(7.0).timeout
	_ok("la maga está con ellos", maga.state == maga.State.ACOMPANANDO and maga.global_position.distance_to(m._centro) < 80.0)
	await m.tree_exited
	_ok("hacen las paces", not a._vida.enemistado_con(b._vida) and not b._vida.enemistado_con(a._vida) and a._vida.rinas().is_empty())
	_ok("cada uno a lo suyo", not a.citado() and not b.citado() and maga.state != maga.State.ACOMPANANDO)
	_ok("y lo recuerdan", b._vida.recuerdos.any(func(r): return r.id == &"paces" and "Ana" in r.texto))
	_ok("la maga cuenta", a._vida.maga >= 2 and a._vida.relaciones()[0].nombre == "La maga")
	for i in VidaSocial.UMBRAL_CONFLICTO + 5:
		a._vida._registrar_encuentro(b)
	_ok("no vuelven a las andadas", not a._vida.enemistado_con(b._vida) and a._vida.es_amigo(b._vida), a._vida._memoria)
	# Guardar y cargar.
	var ida: Dictionary = a._vida.get_save_state()
	a._vida.load_save_state(JSON.parse_string(JSON.stringify(ida)))
	_ok("se guarda todo", JSON.stringify(a._vida.get_save_state()) == JSON.stringify(ida), JSON.stringify(ida))
	a._vida.load_save_state({"uid": ida.uid, "memoria": ida.memoria, "ejes": ida.ejes, "roces": {}})
	_ok("las partidas de antes cargan", a._vida.recuerdos.is_empty() and a._vida.es_amigo(b._vida))
	a._vida.load_save_state({"uid": ida.uid, "ejes": ida.ejes, "roces": {"x": 19, "y": 20}})
	_ok("los roces de antes no riñen de golpe", a._vida._roces.x < VidaSocial.UMBRAL_CONFLICTO and a._vida._roces.y >= VidaSocial.UMBRAL_CONFLICTO, a._vida._roces)
	a._vida.load_save_state({"uid": ida.uid, "memoria": ida.memoria, "ejes": ida.ejes, "roces": {}})
	for i in 9:
		a._vida.recordar(StringName("x%d" % i), "cuando %d" % i, 1 if i < 7 else 5)
	_ok("se olvida lo que menos pesa", a._vida.recuerdos.size() == VidaSocial.MAX_RECUERDOS and a._vida.recuerdos.filter(func(r): return r.peso == 5).size() == 2)
	# El té.
	a.set_physics_process(true)
	a.energy = 0.0
	a.global_position = centro + Vector2(-100, 120)
	b.global_position = centro + Vector2(80, 120)
	b.energy = 1.0
	b.soltar_cita()
	a._resting = true
	a._vida.pedir_ayuda()
	_ok("un amigo le lleva un té", b._te_para == a or CalendarManager.is_night())
	await get_tree().create_timer(8.0).timeout
	_ok("y con eso sigue", a._vida.recuerdos.any(func(r): return r.id == &"te") and not a._resting and b._te_para == null or CalendarManager.is_night(), a.energy)
	# El banco.
	for w in [a, b]:
		w.set_physics_process(false)
		w._release_target()
		w.global_position = centro + Vector2(0, 90)
	a.energy = 1.0
	a.target = null
	_ok("se va al banco", a._irse_al_banco(a._vida.buscar_reunion(true)) and punto.ocupantes() == [a])
	a.global_position = a._wander_target
	a._sentado = 8.0
	for i in 60:
		a._wander(0.1)
	_ok("y se queda un rato", a._sentado > 1.0 and a._sentado < 3.0 and punto.ocupantes() == [a], a._sentado)
	_ok("su amigo se sienta a su lado", b._vida._banco_con_amigo() == punto)
	while a._sentado > 0.0:
		a._wander(0.1)
	_ok("luego lo deja libre", punto.ocupantes().is_empty())
	# La manta.
	a.set_physics_process(false)
	a._napping = true
	a._nap_left = 9.0
	maga.state = maga.State.IDLE_HOME
	maga.global_position = a.global_position + Vector2(60, 40)
	var trato: TratoMaga = get_tree().get_first_node_in_group("trato_maga")
	trato._manta = 0.0
	_ok("la maga va a arroparle", trato.se_durmio(a) and maga.state == maga.State.WANDERING)
	maga.global_position = maga._wander_target
	maga._poi_emote()
	_ok("y le echa la manta", a._manta != null and a._vida.recuerdos.any(func(r): return r.id == &"manta") or a._vida.recuerdos.size() == 4, a._manta)
	# El carácter.
	var vistos: Dictionary = {}
	for i in 16:
		a._vida.fijar_ejes(i & 1, i & 2, i & 4, i & 8)
		vistos[a._vida.caracter()] = true
	_ok("dieciséis caracteres distintos", vistos.size() == 16)
	# Las frases caben y no dejan huecos.
	var todas: Array = []
	for i in 400:
		todas.append_array(Charlas.ayudantes(a, b))
		todas.append_array(Charlas.maga_saluda(a))
		todas.append_array(Charlas.maga_felicita(a))
		todas.append_array(Charlas.te(a, b))
		todas.append_array(Charlas.clientes(OrderManager._alguien(1), &"npc_bardo", i % 3).frases)
	for c in Charlas.DE_DOS.values() + Charlas.DE_UNO.values():
		todas.append_array(c)
	_ok("ninguna frase se pasa ni deja un hueco", todas.all(func(f): return f.length() <= 62 and "{" not in f), todas.filter(func(f): return f.length() > 62 or "{" in f).slice(0, 3))
	_ok("las parejas existen", Charlas.DE_DOS.keys().all(func(k): return Array(k.split("|")).all(func(s): return AlbumManager.NOMBRES.has(StringName(s)))))
	# Los clientes.
	AlbumManager.apuntar_charla(&"npc_bardo", &"npc_aldeano")
	_ok("los clientes se conocen, en los dos sentidos", AlbumManager.charlas_de(&"npc_aldeano", &"npc_bardo") == AlbumManager.charlas_de(&"npc_bardo", &"npc_aldeano")
			and AlbumManager.get_save_state().charlas.size() >= 1)
	Engine.time_scale = 1.0
	for n in [a, b, banco]:
		n.queue_free()
	for w in otros:
		if is_instance_valid(w):
			w.add_to_group("workers")
			w.set_physics_process(true)


## El refugio: se reconstruye, se adopta, se mudan, traen cosas y todo se guarda.
## Las mascotas salen a la villa, tratan con la gente y vuelven solas.
func _paseos() -> void:
	var antes: Dictionary = VillaManager.get_save_state()
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	VillaManager.load_save_state({"hechos": VillaManager.PROYECTOS.map(func(p): return String(p.id))})
	villa._al_dia()
	get_tree().get_first_node_in_group("zone_camera").goto_zone(&"recepcion")
	MascotaManager.load_save_state({"gato": {}, "zorro": {"en_casa": true}, "dragon": {"en_casa": true}})
	await get_tree().process_frame
	CalendarManager.fijar_hora(0.5)
	await get_tree().create_timer(1.5).timeout
	_ok("de día se puede salir", PaseoVilla.puede(MascotaManager.nodo(&"gato")), CalendarManager.get_darkness())
	# Cada gana lleva a lo suyo, sin azar que lo tape.
	var g: CharacterBody2D = MascotaManager.nodo(&"gato")
	g.global_position = Vector2(-500, 60)
	g.home_position = g.global_position
	var cuenta: Dictionary = {}
	for i in 60:
		g.ganas = {&"sueno": 1.0, &"juego": 0.0, &"mimos": 0.0, &"curiosidad": 0.0}
		g._next_activity()
		cuenta[g.state] = cuenta.get(g.state, 0) + 1
	_ok("con sueño duerme casi siempre", cuenta.get(g.State.SLEEP, 0) > 50, cuenta)
	Engine.time_scale = 6.0
	var visto: Dictionary = {}
	var malos: Array = []
	var t: float = 0.0
	var trio: Array = [&"gato", &"zorro", &"dragon"].map(func(id): return MascotaManager.nodo(id))
	for m in trio:
		m.global_position = Vector2(-500, 60)
		m._ponerse_a(&"sentarse")
	_ok("salen", g._ponerse_a(&"pueblo") and trio[1]._ponerse_a(&"pueblo"))
	g.paseo.planes = [{"tipo": &"vecino"}, {"tipo": &"siesta"}, {"tipo": &"palomas"}, {"tipo": &"casa"}]
	var suyo: PaseoVilla = g.paseo
	var del_zorro: PaseoVilla = trio[1].paseo
	while t < 300.0 and (g.paseo == suyo or trio[1].paseo == del_zorro):
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		for m in [g, trio[1]]:
			if m.paseo == null or not m.is_in_group("mascotas_fuera"):
				continue
			visto[m.especie] = true
			if m.is_in_group("pets") or (m.global_position.y > -130.0 and PaseoVilla.SIN_PASAR.grow(-60.0).has_point(m.global_position)):
				malos.append(m.global_position)
		if get_tree().get_nodes_in_group("mascotas_fuera").size() > PaseoVilla.A_LA_VEZ:
			malos.append("van tres")
	_ok("llegan a la calle y vuelven", visto.size() == 2 and g.paseo != suyo and trio[1].paseo != del_zorro, "%.0f s" % t)
	_ok("sin cruzar el emporio ni pasarse de dos", malos.is_empty(), malos.slice(0, 4))
	_ok("hacen todo lo que llevaban pensado", suyo.hechos == PackedStringArray(["vecino", "siesta", "palomas", "casa"]), [suyo.hechos, del_zorro.hechos])
	_ok("vuelven enteras a su sitio", [g, trio[1]].all(func(m): return m.is_in_group("pets") and m.z_index == 0 and m.modulate.a == 1.0 and m._spr.material == null))
	_ok("el dragón va a un tejado", trio[2]._ponerse_a(&"pueblo"))
	var vuelo: PaseoVilla = trio[2].paseo
	vuelo.planes = [{"tipo": &"tejado"}]
	t = 0.0
	while t < 200.0 and trio[2].paseo == vuelo:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	_ok("y baja", vuelo.hechos == PackedStringArray(["tejado"]) and trio[2].paseo != vuelo, "%.0f s" % t)
	_ok("hizo una amistad", MascotaManager.tenidas[&"gato"].amigos.size() >= 1, MascotaManager.tenidas[&"gato"])
	for i in 8:
		MascotaManager.apunta_amistad(&"gato", "npc_bardo", 0.12)
	_ok("con el trato sale un favorito", MascotaManager.favorito(&"gato") == "npc_bardo" and g._stats_data().any(func(l): return l.get("text", "") == AlbumManager.nombre(&"npc_bardo")))
	var guardado: Dictionary = JSON.parse_string(JSON.stringify(MascotaManager.get_save_state()))
	MascotaManager.load_save_state(guardado)
	_ok("y se acuerda al volver a abrir", MascotaManager.amistad(&"gato", "npc_bardo") > 0.9 and JSON.stringify(MascotaManager.get_save_state()) == JSON.stringify(guardado))
	_ok("todos los vecinos tienen algo que decirle", VillaViva.VECINOS.all(func(v): return v == "npc_paladin" or PaseoVilla.FRASES.has(v)))
	CalendarManager.fijar_hora(23.5 / 24.0)
	await get_tree().create_timer(3.0).timeout
	_ok("de noche se quedan en casa", not g._ponerse_a(&"pueblo"), CalendarManager.get_darkness())
	Engine.time_scale = 1.0
	CalendarManager.fijar_hora(-1.0)
	VillaManager.load_save_state(antes)
	MascotaManager.load_save_state({})
	villa._al_dia()


func _mascotas() -> void:
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	var antes: Dictionary = VillaManager.get_save_state()
	VillaManager.load_save_state({})
	MascotaManager.load_save_state({})
	villa._al_dia()
	_ok("de serie solo está el gato", MascotaManager.tenidas.keys() == [&"gato"] and MascotaManager.nodo(&"gato") != null)
	InventoryManager.arcane_coins = 1000000
	_ok("en ruinas no se adopta ni se cobra", not MascotaManager.adoptar(&"perro") and InventoryManager.arcane_coins == 1000000 and villa._corral.is_empty())
	VillaManager.restaurar(&"refugio")
	_ok("al reconstruirlo salen al corral", MascotaManager.abierto() and villa._corral.size() == Mascotas.M.size() - 1, villa._corral.size())
	_ok("hay sitio para todas", VillaViva.CORRAL.size() >= Mascotas.M.size() - 1)
	var mon: int = InventoryManager.arcane_coins
	_ok("adoptar cuesta lo que dice", MascotaManager.adoptar(&"perro") and mon - InventoryManager.arcane_coins == Mascotas.M[&"perro"].coste)
	_ok("dos veces no", not MascotaManager.adoptar(&"perro"))
	var p: Node2D = MascotaManager.nodo(&"perro")
	_ok("y aparece junto al gato", p != null and p.global_position.distance_to(MascotaManager.nodo(&"gato").global_position) < 90.0 and villa._corral.size() == Mascotas.M.size() - 2)
	var spr: AnimatedSprite2D = p._spr
	_ok("con su traje en todas las posturas", Array(spr.sprite_frames.get_animation_names()).all(func(n):
		return range(spr.sprite_frames.get_frame_count(n)).all(func(i): return spr.sprite_frames.get_frame_texture(n, i).atlas == Mascotas.hoja(&"perro"))))
	_ok("el gato sigue siendo naranja", MascotaManager.nodo(&"gato")._spr.sprite_frames.get_frame_texture(&"sit", 0).atlas == Mascotas.hoja(&"gato"))
	for id in [&"conejo", &"zorro", &"mapache", &"dragon", &"ceniza", &"medianoche"]:
		MascotaManager.adoptar(id)
	_ok("tres contigo y el resto al corral", MascotaManager.acompanan() == 3 and MascotaManager.tenidas.size() == Mascotas.M.size() and villa._corral.size() == 4, villa._corral.size())
	_ok("sin sitio no cabe otra", not MascotaManager.mudar(&"dragon", true))
	_ok("cambiarlas es gratis", MascotaManager.mudar(&"perro", false) and MascotaManager.mudar(&"dragon", true) and MascotaManager.nodo(&"perro") == null and MascotaManager.nodo(&"dragon") != null)
	_ok("el gato no se muda", not MascotaManager.mudar(&"gato", false))
	MascotaManager.renombrar(&"dragon", "  Tetera  ")
	MascotaManager.renombrar(&"gato", "   ")
	_ok("se les cambia el nombre, pero no a nada", MascotaManager.nombre(&"dragon") == "Tetera" and MascotaManager.nombre(&"gato") == "Canela")
	var d: Node2D = MascotaManager.nodo(&"dragon")
	d.pet()
	d._affection = 1.0
	_ok("lo que traen existe", Mascotas.M.values().all(func(m): return m.trae.all(func(i): return ResourceLoader.exists("res://data/items/%s.tres" % i))))
	InventoryManager.max_capacity = 5000
	var total: int = InventoryManager.get_total_count()
	for id in MascotaManager.tenidas:
		if MascotaManager.nodo(id) != null:
			MascotaManager.nodo(id)._affection = 1.0
	MascotaManager._amanece(1, 0)
	_ok("con cariño, un regalo de cada una", InventoryManager.get_total_count() - total == 3, InventoryManager.get_total_count() - total)
	var guardado: Dictionary = JSON.parse_string(JSON.stringify(MascotaManager.get_save_state()))
	MascotaManager.load_save_state({})
	await get_tree().process_frame
	_ok("sin guardar no queda ninguna", get_tree().get_nodes_in_group("pets").size() == 1)
	MascotaManager.load_save_state(guardado)
	_ok("se guardan y vuelven", MascotaManager.nombre(&"dragon") == "Tetera" and MascotaManager.nodo(&"dragon") != null and MascotaManager.acompanan() == 3
			and is_equal_approx(MascotaManager.nodo(&"dragon")._affection, 1.0) and JSON.stringify(MascotaManager.get_save_state()) == JSON.stringify(guardado))
	Engine.time_scale = 4.0
	for i in 40:
		for n in get_tree().get_nodes_in_group("pets"):
			n._next_activity(true)
		await get_tree().create_timer(0.5).timeout
	Engine.time_scale = 1.0
	_ok("y andan por ahí sin salirse", get_tree().get_nodes_in_group("pets").all(func(n): return n._zone_name_at(n.global_position) != &""),
			get_tree().get_nodes_in_group("pets").map(func(n): return n.global_position))
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	cam.salir_fuera()
	cam._enfoca(VillaViva.a_mundo(VillaDatos.RUINAS[&"refugio"].get_center()))
	await get_tree().create_timer(1.5).timeout
	_ok("un clic en el refugio abre su menú", UIManager.is_open(&"mascotas"))
	UIManager.close_active()
	VillaManager.load_save_state({})
	cam.salir_fuera()
	cam._enfoca(VillaViva.a_mundo(VillaDatos.RUINAS[&"refugio"].get_center()))
	await get_tree().create_timer(1.5).timeout
	_ok("en ruinas, no", not UIManager.is_open(&"mascotas"))
	cam.goto_zone(&"taller")
	VillaManager.load_save_state(antes)
	MascotaManager.load_save_state({})
	villa._al_dia()
