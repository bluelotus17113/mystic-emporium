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
