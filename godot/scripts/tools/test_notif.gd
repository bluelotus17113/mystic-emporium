extends Node
## Mide el tirón al irse clientes (solo con `-- --testnotif`).
##
## El usuario reporta que el juego se traba cuando saltan varias notificaciones
## de golpe, p.ej. al irse tres clientes impacientes. Aquí se separan las tres
## cosas que ocurren a la vez, para saber cuál cuesta en vez de quitar la que
## parece:
##
##   1. la notificación en sí (toast + log + sonido)
##   2. el rebuild del panel de Clientes por `queue_changed`
##   3. la salida del cliente (nodos del mundo)

const MUESTRAS: int = 40

var _altas: Dictionary = {}


func _alta(n: Node) -> void:
	var p: Node = n.get_parent()
	var quien: String = "(sin padre)"
	if p != null:
		var sc: Script = p.get_script() as Script
		quien = sc.resource_path.get_file() if sc != null else p.get_class()
	_altas[quien] = int(_altas.get(quien, 0)) + 1


## El overlay es un CanvasLayer, no un Control: buscarlo entre Controls fallaba.
func _overlay_toasts() -> Node:
	var pila: Array = [get_tree().root]
	var todos: Array = []
	while not pila.is_empty():
		var n: Node = pila.pop_back()
		todos.append(n)
		pila.append_array(n.get_children())
	for n in todos:
		if n.get_script() != null and "toast_overlay" in str(n.get_script().resource_path):
			return n
	return null


func _panel_pedidos() -> Node:
	for n in _todos_los_controls():
		if n.get_script() != null and "orders_panel" in str(n.get_script().resource_path):
			return n
	return null


func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--testnotif"):
		queue_free()
		return
	await get_tree().create_timer(4.0).timeout
	var activos: int = OrderManager.get_active_orders().size()
	print("\n[notif] pedidos activos: %d" % activos)
	var panel: Node = _panel_clientes()
	print("[notif] fila de pedidos visible: %s | tickets: %d"
			% [panel != null and panel.visible,
			   panel.get_child_count() if panel else -1])

	print("\n[notif] reposo:              %s" % await _medir(func(): pass))
	print("[notif] 3 notificaciones:    %s" % await _medir(func():
		for i in 3:
			NotificationManager.post("prueba %d" % i, NotificationManager.Kind.ALERT)))
	print("[notif] rebuild del panel:   %s" % await _medir(func():
		if panel != null:
			panel.call("_rebuild")))
	print("[notif] señal queue_changed: %s" % await _medir(func():
		OrderManager.queue_changed.emit()))

	# --- correccion: optimizar la UI no vale si deja de mostrar bien ---
	# Coste de UN SOLO rebuild del panel de Pedidos, con el panel ya abierto y
	# asentado. Es la unidad de medida: si esto pasa del presupuesto de frame,
	# coalescer no basta y hay que hacerlo diferencial.
	var op0: Node = _panel_pedidos()
	if op0 != null:
		op0.visible = true
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().create_timer(0.5).timeout
		for sec in ["_rebuild_stats", "_rebuild_active", "_rebuild_history", "_rebuild_diario"]:
			var t1: int = Time.get_ticks_usec()
			op0.call(sec)
			print("[notif]   %-18s %6.1f ms" % [sec, (Time.get_ticks_usec() - t1) / 1000.0])
			await get_tree().process_frame
		var t: int = Time.get_ticks_usec()
		op0.call("_rebuild")
		print("[notif] 1 rebuild de Pedidos: %.1f ms (sincrono)"
				% ((Time.get_ticks_usec() - t) / 1000.0))
		op0.visible = false
		await get_tree().create_timer(0.5).timeout

	# --- LA RUTA REAL: tres clientes se van de verdad ---
	# Medir `queue_changed` a mano no bastaba: el usuario sigue notando el
	# congelón. Aquí se dispara `leave()` sobre clientes reales y se observan
	# los segundos siguientes, apuntando QUIÉN crea nodos en el frame malo.
	print("\n[notif] --- salida real de 3 clientes ---")
	var op: Node = _panel_pedidos()

	for visible_pedidos in [false, true]:
		if op != null:
			op.visible = visible_pedidos
		var clientes: Array = get_tree().get_nodes_in_group("customers")
		if clientes.size() < 3:
			print("[notif] solo %d clientes en escena, no se puede probar" % clientes.size())
			break
		_altas.clear()
		get_tree().node_added.connect(_alta)
		var peor: float = 0.0
		for i in 3:
			if i < clientes.size() and clientes[i].has_method("leave"):
				clientes[i].call("leave")
		for i in 150:
			var a: int = Time.get_ticks_usec()
			await get_tree().process_frame
			peor = maxf(peor, (Time.get_ticks_usec() - a) / 1000.0)
		get_tree().node_added.disconnect(_alta)
		var top: Array = []
		for k in _altas:
			top.append([k, _altas[k]])
		top.sort_custom(func(a, b): return a[1] > b[1])
		var resumen: Array[String] = []
		for t in top.slice(0, 4):
			resumen.append("%s x%d" % [t[0], t[1]])
		print("[notif] panel Pedidos %s -> peor frame %6.1f ms | quien crea: %s" % [
			"ABIERTO " if visible_pedidos else "cerrado", peor,
			", ".join(resumen)])
		await get_tree().create_timer(1.5).timeout

	# --- CON EL ASEDIO ACTIVO ---
	# La captura del congelón tenía el panel de Pedidos CERRADO pero el Asedio
	# en oleada 2 con 26 ogros. Es la variable que faltaba: 96 torretas
	# recorriendo la lista de enemigos cada frame.
	print("\n[notif] --- con el ASEDIO activo ---")
	if op != null:
		op.visible = false
	SiegeManager.request_start()
	# Esperar a que haya ogros DE VERDAD en campo: con solo arrancar el asedio
	# aún está en fase de preparación y se mide un escenario que no es el suyo.
	var esperas: int = 0
	while SiegeManager.enemies_left() < 15 and esperas < 4000:
		await get_tree().process_frame
		esperas += 1
	print("[notif] asedio activo=%s | ogros vivos=%s | torretas=%d" % [
		SiegeManager.is_active(), SiegeManager.enemies_left(),
		get_tree().get_nodes_in_group("siege_turrets").size()])
	print("[notif] reposo CON asedio:    %s" % await _medir(func(): pass))
	var cl2: Array = get_tree().get_nodes_in_group("customers")
	print("[notif] 3 clientes se van:    %s" % await _medir(func():
		for i in mini(3, cl2.size()):
			if cl2[i].has_method("leave"):
				cl2[i].call("leave")))

	# --- EL CUELGUE: mas toasts que MAX_VISIBLE ---
	# Reproduce el bucle infinito de toast_overlay: hacian falta CUATRO toasts
	# vivos, no tres, asi que hay que repartir las notificaciones en varios
	# frames (hay un tope de 3 por frame). Si el bucle vuelve, este bloque no
	# termina nunca y el proceso muere por timeout: eso ya es el diagnostico.
	print("\n[notif] --- desborde de toasts (el cuelgue) ---")
	var ov: Node = _overlay_toasts()
	var pila_t: Node = ov.get_node_or_null("Stack") if ov != null else null
	print("[notif] modo compacto=%s (si es true, el overlay ignora las notifs)"
			% WindowController.is_compact())
	print("[notif] overlay=%s | toasts iniciales=%s | tope por frame=%s" % [
		ov != null, pila_t.get_child_count() if pila_t else "?",
		ov.MAX_SPAWN_PER_FRAME if ov else "?"])
	# Solo nace UN toast por frame, asi que hay que dar frames de sobra para
	# juntar mas de MAX_VISIBLE vivos a la vez.
	# Al handler directamente, reseteando el tope por frame: es la unica forma de
	# juntar mas de MAX_VISIBLE toasts vivos deprisa. Si el while sigue roto,
	# esta linea no vuelve nunca.
	for ronda in 6:
		ov.set("_spawned_this_frame", 0)
		ov.call("_on_notification_posted", "desborde %d" % ronda,
				NotificationManager.Kind.ALERT)
		print("[notif]   toast %d -> vivos: %s" % [
			ronda, pila_t.get_child_count() if pila_t else "?"])
	print("[notif] SOBREVIVIO al desborde")

	# --- GUARDAR: el sospechoso que no habia medido ---
	# Autosave cada 120 s y al cambiar de dia. Serializa 341 construcciones y
	# escribe 69 KB de JSON de forma SINCRONA. Si cuesta cientos de ms, el
	# congelon aparece cada dos minutos y coincide con lo que haya en pantalla.
	print("\n[notif] --- guardado ---")
	SaveManager._solo_lectura = false          # medir el coste real
	var t_s: int = Time.get_ticks_usec()
	var datos: Dictionary = BuildManager.get_save_state()
	print("[notif] BuildManager.get_save_state: %.1f ms (%d construcciones)" % [
		(Time.get_ticks_usec() - t_s) / 1000.0, datos.get("placed", []).size()])
	t_s = Time.get_ticks_usec()
	SaveManager.save_game(2)                   # slot 2: NO tocar la partida del jugador
	print("[notif] save_game() completo:        %.1f ms" % ((Time.get_ticks_usec() - t_s) / 1000.0))
	SaveManager._solo_lectura = true

	print("\n[notif] --- comprobacion funcional ---")
	var fallos: int = 0
	# Los tickets son hijos directos de la fila. El chip "+N" del final no lleva
	# meta `tier`, y así se distingue de un pedido de verdad.
	var lista: Node = panel
	var tickets: Array = lista.get_children().filter(
			func(c): return c.has_meta(&"tier"))
	fallos += _cmp("tickets == pedidos activos (con tope)",
			tickets.size(),
			mini(OrderManager.get_active_orders().size(), panel.get("MAX_VISIBLE")))

	# Lo que de verdad hace la optimizacion: reutilizar las tarjetas. Se guardan
	# las instancias, se fuerza un rebuild y deben ser LAS MISMAS.
	var antes_ids: Array = []
	for c in tickets:
		antes_ids.append(c.get_instance_id())
	panel.call("_rebuild")
	await get_tree().process_frame
	var despues_ids: Array = []
	for c in lista.get_children().filter(func(x): return x.has_meta(&"tier")):
		despues_ids.append(c.get_instance_id())
	fallos += _cmp("tickets reutilizados", str(antes_ids), str(despues_ids))

	# Y el orden lo audita el PANEL, no el manager: el manager nunca esta
	# ordenado, ordenar es cosa de la vista.
	var tiers: Array = []
	for c in lista.get_children().filter(func(x): return x.has_meta(&"tier")):
		tiers.append(int(c.get_meta(&"tier", 0)))
	var ordenado: Array = tiers.duplicate()
	ordenado.sort()
	ordenado.reverse()
	fallos += _cmp("VIPs primero en la fila", str(tiers), str(ordenado))

	# --- el panel de Pedidos debe MOSTRAR bien tras hacerlo diferencial ---
	if op != null:
		op.visible = true
		await get_tree().process_frame
		for i in 6:
			await get_tree().process_frame
		var hl: Node = op.get("history_list")
		var dl: Node = op.get("diario_list")
		fallos += _cmp("historial: filas",
				hl.get_child_count(), OrderManager.get_history().size())
		fallos += _cmp("diario: filas",
				dl.get_child_count(), NotificationManager.get_log().size())
		# Una entrada nueva debe aparecer LA PRIMERA y no duplicar el resto.
		var antes_d: int = dl.get_child_count()
		NotificationManager.post("entrada de prueba", NotificationManager.Kind.INFO)
		for i in 4:
			await get_tree().process_frame
		fallos += _cmp("diario crece en 1", dl.get_child_count(), antes_d + 1)
		var primera: String = ""
		if dl.get_child_count() > 0:
			for c in dl.get_child(0).get_children():
				if c is Label and "prueba" in c.text:
					primera = c.text
		fallos += _cmp("la nueva va arriba", primera, "entrada de prueba")
		# Sin duplicados: cada fila es un nodo distinto
		var ids: Dictionary = {}
		for c in dl.get_children():
			ids[c.get_instance_id()] = true
		fallos += _cmp("diario sin duplicados", ids.size(), dl.get_child_count())

	print("\n[notif] %s (%d fallos)\n" % ["TODO OK" if fallos == 0 else "CON FALLOS", fallos])
	get_tree().quit(0 if fallos == 0 else 1)


func _cmp(que: String, a, b) -> int:
	var ok: bool = a == b
	print("  %-28s %s  (%s vs %s)" % [que, "OK" if ok else "FALLO", a, b])
	return 0 if ok else 1


## El panel flotante de Clientes ya no existe: la cola es la fila de tickets de
## la barra superior. Mismo papel en esta medición, y también tiene `_rebuild`.
func _panel_clientes() -> Node:
	for n in get_tree().get_nodes_in_group("ui_panels") + _todos_los_controls():
		if n.get_script() != null and "order_tickets" in str(n.get_script().resource_path):
			return n
	return null


func _todos_los_controls() -> Array:
	var out: Array = []
	var pila: Array = [get_tree().root]
	while not pila.is_empty():
		var n: Node = pila.pop_back()
		if n is Control:
			out.append(n)
		pila.append_array(n.get_children())
	return out


## Ejecuta `accion` y devuelve el peor frame de los siguientes MUESTRAS.
func _medir(accion: Callable) -> String:
	await get_tree().process_frame
	var t0: int = Time.get_ticks_usec()
	accion.call()
	var nodos0: float = Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	var peor: float = 0.0
	var suma: float = 0.0
	for i in MUESTRAS:
		var a: int = Time.get_ticks_usec()
		await get_tree().process_frame
		var ms: float = (Time.get_ticks_usec() - a) / 1000.0
		peor = maxf(peor, ms)
		suma += ms
	var d_nodos: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT) - nodos0)
	return "peor frame %6.1f ms | media %5.2f ms | Δnodos %+d" % [
		peor, suma / MUESTRAS, d_nodos]
