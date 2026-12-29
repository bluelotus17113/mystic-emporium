extends Node
## Comprueba clientela, ausencia, cuentas del día y pesca (solo con `-- --testvida`).
## Arranque de diagnóstico: SaveManager no escribe nada.

var _fallos: int = 0


func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--testvida"):
		queue_free()
		return
	await get_tree().create_timer(2.0).timeout
	OrderManager.auto_generate = false
	IdleAutomationManager.auto_orders = false
	_clientela()
	_ausencia()
	_calendario()
	await _venta()
	await _letreros()
	await _puerta()
	await _pesca()
	await _villa()
	await _tejado()
	_recetas()
	_economia()
	await _toque()
	_encargos()
	_ayudas()
	await _restaurar()
	_pedido_explicado()
	_partida_nueva()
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
	var cajas: Array = gente.map(func(c):
		var r: Rect2 = c.label.get_global_rect()
		return r.merge(c._globo.get_global_rect()) if is_instance_valid(c._globo) else r)
	for i in cajas.size():
		for j in i:
			pisados += int(cajas[i].intersects(cajas[j]))
	_ok("los letreros no se pisan", pisados == 0 and gente.size() >= 6, "%d de %d clientes" % [pisados, gente.size()])
	for c in gente:
		c.queue_free()
	OrderManager.reset_for_prestige()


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
	while c.state == GameEnums.WorkerState.ARRIVING and t < 25.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		cerrada += int((y < PuertaTienda.UMBRAL.y) != (c.global_position.y < PuertaTienda.UMBRAL.y) and puerta.frame < 3)
		mesa += int(CustomerAI.MOSTRADOR.grow(-6.0).has_point(c.global_position))
		y = c.global_position.y
	_ok("entra y llega a su sitio", c.state == GameEnums.WorkerState.WAITING and c.label.visible and c.z_index >= 0, "%.1f s" % t)
	await get_tree().create_timer(1.0).timeout
	_ok("la puerta se cierra sola", puerta.frame == 0)
	c.leave()
	t = 0.0
	while is_instance_valid(c) and t < 25.0:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		if is_instance_valid(c):
			cerrada += int((y < PuertaTienda.UMBRAL.y) != (c.global_position.y < PuertaTienda.UMBRAL.y) and puerta.frame < 3)
			mesa += int(CustomerAI.MOSTRADOR.grow(-6.0).has_point(c.global_position))
			y = c.global_position.y
	_ok("sale a la calle y desaparece", not is_instance_valid(c) and OrderManager.get_active_count() == 0, "%.1f s" % t)
	_ok("nunca con la puerta cerrada ni por el mostrador", cerrada == 0 and mesa == 0, [cerrada, mesa])


func _pesca() -> void:
	var maga: ProtagonistAI = get_tree().get_first_node_in_group("protagonist")
	var pesca: Pesca = get_tree().get_first_node_in_group("pesca")
	var mal: int = 0
	for i in 72:
		var o: Vector2 = Estanque.orilla(Estanque.centro() + Vector2.from_angle(i * TAU / 72.0) * 900.0)
		if Estanque.es_agua(o) or not Estanque.es_agua(Estanque.dentro(o)):
			mal += 1
	_ok("orilla seca y corcho en el agua", mal == 0, "%d de 72 mal" % mal)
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
	pesca.tocar()
	_ok("saca algo", InventoryManager.get_total_count() + InventoryManager.arcane_coins > antes)
	for i in Pesca.DESPISTES_MAX:
		pesca._reloj = 0.0
		await get_tree().process_frame
		await get_tree().process_frame
		pesca._reloj = 0.0
		await get_tree().process_frame
		await get_tree().process_frame
	_ok("tras varios despistes recoge", pesca.fase == Pesca.Fase.NADA
			and maga.state != ProtagonistAI.State.PESCANDO)


## La villa se mueve: la gente anda por las calles, se para, charla y de noche se recoge.
func _villa() -> void:
	var villa := get_tree().get_first_node_in_group("villa_viva") as VillaViva
	_ok("la villa tiene vida", villa != null and villa.vecinos.size() == VillaViva.GENTE_DIA)
	if villa == null:
		return
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	cam.goto_zone(&"taller")
	var hora: float = CalendarManager._hora_forzada
	CalendarManager._hora_forzada = 0.5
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
	var cambia: bool = true
	while cambia:
		cambia = false
		for r in RecipeManager.get_all_recipes():
			if not hay.has(r.output_item.id) and r.get_ingredient_pairs().all(func(p): return hay.has(p.item.id)):
				hay[r.output_item.id] = true
				cambia = true
	var imposibles: Array = RecipeManager.get_all_recipes().filter(func(r): return not hay.has(r.output_item.id)).map(func(r): return r.id)
	_ok("toda receta se puede fabricar", imposibles.is_empty(), imposibles)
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


## El gesto entero: tres golpes en el centro dan perfecta, y el cliente la paga.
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
