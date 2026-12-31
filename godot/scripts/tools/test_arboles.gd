extends Node
## Comprobación de los árboles talables (solo con `-- --testarboles`).
## Verifica lo que de verdad importa y que un arranque limpio no demuestra:
## que nacen cerrados a los workers, que el grid los acepta (= se pueden mover),
## que la orden del leñador los abre, y que al talarse dan madera y dejan tocón.

func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--testarboles"):
		queue_free()
		return
	CalendarManager._hora_forzada = 0.5   # a mediodía: de noche no hay sombras que medir
	await get_tree().create_timer(3.0).timeout
	InventoryManager.max_capacity = 2000   # la partida de prueba viene con la bolsa llena
	var fallos: int = 0

	var arboles: Array = get_tree().get_nodes_in_group("arboles_talables")
	print("\n[test] árboles talables plantados: %d" % arboles.size())
	if arboles.is_empty():
		print("[test] FALLO: no se plantó ninguno")
		get_tree().quit(1)
		return

	# 1) Nacen cerrados: el leñador no debe verlos hasta que se ordene.
	var marcados: int = 0
	for a in arboles:
		if a.esta_marcado():
			marcados += 1
	print("[test] marcados al arrancar: %d (debe ser 0)" % marcados)
	if marcados != 0:
		fallos += 1

	var vistos: int = _nodos_madera_visibles()
	print("[test] nodos de madera que ve el leñador: %d" % vistos)

	# 2) En el grid de construcción => se pueden mover y demoler.
	var en_grid: int = 0
	for a in arboles:
		if GridManager.is_cell_occupied(GridManager.world_to_grid(a.global_position)):
			en_grid += 1
	print("[test] en el grid (movibles): %d de %d" % [en_grid, arboles.size()])
	if en_grid == 0:
		print("[test] FALLO: ninguno quedó registrado en el grid")
		fallos += 1

	# 3) La orden del leñador abre UNO solo.
	var arbol: TreeNatural = arboles[0]
	arbol.marcar_para_talar()
	await get_tree().process_frame
	var vistos2: int = _nodos_madera_visibles()
	print("[test] tras marcar 1: marcado=%s, nodos visibles %d -> %d"
			% [arbol.esta_marcado(), vistos, vistos2])
	if not arbol.esta_marcado() or vistos2 != vistos + 1:
		print("[test] FALLO: marcar no lo abrió a los workers")
		fallos += 1

	# 4) Desmarcar lo devuelve a decorado.
	arbol.desmarcar()
	await get_tree().process_frame
	var vistos3: int = _nodos_madera_visibles()
	print("[test] tras desmarcar: nodos visibles %d (debe volver a %d)" % [vistos3, vistos])
	if vistos3 != vistos:
		fallos += 1

	# 5) Talarlo da madera y deja un tocón.
	var madera: ItemData = load("res://data/items/madera_arcana.tres")
	var antes: int = InventoryManager.get_item_count(madera)
	var pos: Vector2 = arbol.global_position
	var padre: Node = arbol.get_parent()
	var hijos_antes: int = padre.get_child_count()
	arbol.marcar_para_talar()
	arbol.collect()
	await get_tree().process_frame
	await get_tree().process_frame
	var despues: int = InventoryManager.get_item_count(madera)
	print("[test] al talar: madera %d -> %d (+%d)" % [antes, despues, despues - antes])
	if despues <= antes:
		print("[test] FALLO: no dio madera")
		fallos += 1
	var tocon: bool = false
	for c in padre.get_children():
		if c is Sprite2D and c.global_position.distance_to(pos) < 2.0:
			tocon = true
			break
	print("[test] tocón en su sitio: %s (hijos %d -> %d)"
			% [tocon, hijos_antes, padre.get_child_count()])
	if not tocon:
		fallos += 1

	# 5b) Repintar las sombras JUSTO tras liberar el árbol: aquí saltaba
	# "Trying to assign invalid previously freed instance" en SunShadows._draw.
	var sombras: Node = get_tree().get_first_node_in_group("sun_shadows")
	if sombras != null:
		sombras._lienzo.queue_redraw()
		await get_tree().process_frame
		await get_tree().process_frame
		print("[test] repintado tras talar: sin excepción")
	else:
		print("[test] AVISO: no hay nodo de sombras que repintar")

	# 6) Densidad del patio: los decorativos siguen ahí, no se han perdido.
	var follaje: int = get_tree().get_nodes_in_group("foliage").size()
	print("[test] follaje total (talables + decorado): %d" % follaje)

	# 7) Están en el menú de construcción, desbloqueados y en el tab de naturaleza.
	var comprables: int = 0
	for b in BuildManager.get_unlocked_buildables():
		if String(b.id).begins_with("deco_tree_"):
			var ok: bool = b.is_decorative \
					and b.decoration_category == &"nature" \
					and b.allowed_zone == GameEnums.ZoneType.NATURE and b.scene != null
			comprables += 1 if ok else 0
			if not ok:
				print("[test] FALLO ficha mal configurada: %s" % b.id)
				fallos += 1
	print("[test] árboles comprables en el menú: %d (esperados 4)" % comprables)
	if comprables != 4:
		fallos += 1

	# 8) Props de suelo: existen, están en el grid (movibles) y son comprables.
	var props: Array = []
	for n in get_tree().get_nodes_in_group("natural_visual"):
		if n is PropNatural:
			props.append(n)
	var props_grid: int = 0
	for n in props:
		if GridManager.is_cell_occupied(GridManager.world_to_grid(n.global_position)):
			props_grid += 1
	print("[test] props de suelo: %d | en el grid (movibles/demolibles): %d"
			% [props.size(), props_grid])
	if props.is_empty() or props_grid == 0:
		fallos += 1
	var tipos: Dictionary = {}
	for n in props:
		tipos[n.tipo] = int(tipos.get(n.tipo, 0)) + 1
	print("[test] tipos repartidos: %s" % [tipos])
	if not tipos.has(&"roca"):
		print("[test] FALLO: no salió ninguna roca")
		fallos += 1
	# Cada tipo debe apuntar a una ficha que exista, o la copia falla.
	var ids: Array = []
	for b in BuildManager.get_unlocked_buildables():
		ids.append(b.id)
	for t in PropNatural.TIPOS:
		var f: StringName = PropNatural.ficha_de(t)
		if not (f in ids):
			print("[test] FALLO: el tipo %s apunta a la ficha %s, que no existe" % [t, f])
			fallos += 1
	print("[test] fichas de props verificadas: %d tipos" % PropNatural.TIPOS.size())

	# 8b) Al MOVER un prop su sombra debe seguirlo. El lienzo guarda lo dibujado,
	# así que sin detección de movimiento la sombra se quedaba clavada donde
	# estaba el objeto (o desaparecía de debajo de él).
	var somb: Node = get_tree().get_first_node_in_group("sun_shadows")
	if somb != null and not props.is_empty():
		var prop: Node2D = props[0]
		var origen: Vector2 = prop.global_position
		var destino: Vector2 = origen + Vector2(160, 96)
		prop.global_position = destino
		await get_tree().create_timer(0.7).timeout   # un tick del actualizador
		var seguida: bool = false
		for entrada in somb._props:
			if entrada[0] == prop:
				seguida = entrada[5].distance_to(destino) < 1.0
				break
		print("[test] prop movido %.0f px: la sombra lo sigue = %s"
				% [origen.distance_to(destino), seguida])
		if not seguida:
			print("[test] FALLO: la sombra no siguió al objeto movido")
			fallos += 1
		prop.global_position = origen

	# 9) Sombras de personajes: proyectadas en el patio, planas en interiores.
	await get_tree().create_timer(1.2).timeout   # que corra un ciclo del updater
	var estiradas: int = 0
	var planas_fuera: int = 0
	var planas_dentro: int = 0
	for n in get_tree().get_nodes_in_group(CharShadow.GRUPO):
		var sp := n as Sprite2D
		if sp == null or sp.get_parent() == null:
			continue
		var dentro: bool = GridManager.get_zone_type(GridManager.world_to_grid(
				(sp.get_parent() as Node2D).global_position)) == GameEnums.ZoneType.NATURE
		# Ya no se gira nunca (dejaba la sombra de pie con el sol alto): se mide
		# el estirado comparando la escala con la del blob plano.
		var w_base: float = float(sp.get_meta(&"ancho", 22.0))
		var estirada: bool = sp.scale.x * 32.0 > w_base * 1.02 \
				or sp.position.distance_to(CharShadow.BASE) > 0.5
		if absf(sp.rotation) > 0.001:
			print("[test] FALLO: una sombra de personaje quedó girada")
			fallos += 1
		if estirada:
			estiradas += 1
			if not dentro:
				print("[test] FALLO: sombra estirada fuera del patio")
				fallos += 1
		elif dentro:
			planas_dentro += 1
		else:
			planas_fuera += 1
	print("[test] sombras de personajes: %d estiradas (patio) | %d planas fuera | %d planas dentro"
			% [estiradas, planas_fuera, planas_dentro])
	if estiradas == 0:
		print("[test] FALLO: ningún personaje del patio proyecta sombra")
		fallos += 1

	print("\n[test] %s (%d fallos)\n" % ["TODO OK" if fallos == 0 else "CON FALLOS", fallos])
	get_tree().quit(0 if fallos == 0 else 1)


## Cuántos ÁRBOLES están abiertos a los workers.
## Ojo: no vale contar con get_closest_available_node — devuelve el más cercano
## global, así que en cuanto un nodo cualquiera de madera está disponible cuenta
## para todos y el número se dispara. Aquí se mira árbol por árbol.
func _nodos_madera_visibles() -> int:
	var n: int = 0
	for t in get_tree().get_nodes_in_group("arboles_talables"):
		var a := t as TreeNatural
		if a != null and is_instance_valid(a) and a.esta_marcado():
			n += 1
	return n
