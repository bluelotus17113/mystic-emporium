class_name Ausencia
## Lo que pasó en el emporio con el juego cerrado: los ayudantes siguieron
## recogiendo a ritmo lento y la tienda despachó encargos sueltos. Es un detalle
## de bienvenida, no la forma de progresar: hay tope de horas y nunca llena el
## almacén. No entrar no castiga.

const MINIMO: float = 600.0          ## menos de 10 min no merece resumen
const TOPE: float = 8.0 * 3600.0
const RITMO: float = 0.12            ## respecto a trabajar con el juego abierto
const VIAJE: float = 12.0            ## s de ida y vuelta por cada recogida
const ENCARGOS_HORA: float = 3.0

const ANECDOTAS: Array[String] = [
	"%s encontró una piedra con forma de corazón.",
	"%s ordenó las hierbas por olor. Nadie sabe por qué.",
	"%s se quedó mirando las nubes un buen rato.",
	"%s le puso nombre a una seta del patio.",
	"%s intentó enseñarle un truco al gato. El gato ganó.",
	"%s silbó la misma canción todo el rato.",
]


static func dias_entre(antes: float, ahora: float) -> int:
	var huso: float = float(Time.get_time_zone_from_system().get("bias", 0)) * 60.0
	return maxi(0, int(floorf((ahora + huso) / 86400.0) - floorf((antes + huso) / 86400.0)))


## Aplica lo ocurrido y devuelve las líneas del resumen ([] si fue un momento).
static func aplicar(tree: SceneTree, segundos: float) -> Array[String]:
	var lineas: Array[String] = []
	if segundos < MINIMO:
		return lineas
	var s: float = minf(segundos, TOPE)
	var ayudantes: Array = tree.get_nodes_in_group("workers").filter(
		func(w): return is_instance_valid(w) and not w.is_queued_for_deletion())
	var recogido: Array = _recoger(tree, ayudantes, s)
	for par in recogido:
		InventoryManager.add_item(par[0], par[1])
	if not recogido.is_empty():
		var trozos: Array = recogido.slice(0, 4).map(func(p): return "%d %s" % [p[1], p[0].display_name])
		if recogido.size() > 4:
			trozos.append("algo más")
		lineas.append("Tus ayudantes recogieron %s." % ", ".join(trozos))
	if IdleAutomationManager.auto_orders:
		var n: int = int(s / 3600.0 * ENCARGOS_HORA)
		if n > 0:
			var antes: int = InventoryManager.arcane_coins
			InventoryManager.add_coins(n * _encargo_medio())
			lineas.append("La tienda despachó %d encargo%s: +%d monedas." % [
				n, "" if n == 1 else "s", InventoryManager.arcane_coins - antes])
	if not ayudantes.is_empty():
		lineas.append(_anecdota(ayudantes.pick_random()))
	if segundos > TOPE:
		lineas.append("Luego cerraron y se fueron a descansar.")
	return lineas


## [[ItemData, cantidad]] de más a menos. Como mucho, la mitad del hueco libre.
static func _recoger(tree: SceneTree, ayudantes: Array, s: float) -> Array:
	var gente: Dictionary = {}
	for w in ayudantes:
		gente[int(w.worker_type)] = int(gente.get(int(w.worker_type), 0)) + 1
	var fuentes: Array = tree.get_nodes_in_group("generators").filter(func(g):
		return is_instance_valid(g) and not g.is_queued_for_deletion() and g.item_data != null \
				and g.min_natural_level <= ZoneExpansionManager.natural_level \
				and gente.has(GameEnums.worker_for_resource(g.resource_type)))
	var por_tipo: Dictionary = {}
	for g in fuentes:
		var t: int = GameEnums.worker_for_resource(g.resource_type)
		por_tipo[t] = int(por_tipo.get(t, 0)) + 1
	var bruto: Dictionary = {}
	var total: float = 0.0
	for g in fuentes:
		var t: int = GameEnums.worker_for_resource(g.resource_type)
		var manos: float = minf(1.0, float(gente[t]) / float(por_tipo[t]))
		var n: float = s * RITMO * manos * g.yield_per_node / (g.get_effective_cooldown() + VIAJE)
		bruto[g.item_data] = float(bruto.get(g.item_data, 0.0)) + n
		total += n
	var hueco: float = maxf(0.0, (InventoryManager.max_capacity - InventoryManager.get_total_count()) * 0.5)
	var k: float = minf(1.0, hueco / total) if total > 0.0 else 0.0
	var out: Array = []
	for item in bruto:
		if int(bruto[item] * k) > 0:
			out.append([item, int(bruto[item] * k)])
	out.sort_custom(func(a, b): return a[1] > b[1])
	return out


## Lo que suele pagar un pedido corriente tuyo, sin contar los de los VIP.
static func _encargo_medio() -> int:
	var pagos: Array = OrderManager.get_history().filter(
		func(e): return bool(e.get("delivered", false)) and int(e.get("tier", 1)) < 4).map(
		func(e): return int(e.get("coin", 0)))
	if pagos.is_empty():
		return 20
	return int(pagos.reduce(func(a, b): return a + b, 0) / float(pagos.size()))


## Si tiene con quién, la anécdota cuenta su relación de verdad.
static func _anecdota(w: Node) -> String:
	var yo: String = String(w.worker_name)
	var vida: VidaSocial = w.get("_vida")
	if vida != null:
		var firmes: Array = vida.relaciones().filter(func(r): return r.firme)
		if not firmes.is_empty():
			var r: Dictionary = firmes.pick_random()
			return ("%s y %s no se dirigieron la palabra." if r.rina
				else "%s y %s merendaron juntos en el patio.") % [yo, r.nombre]
	return ANECDOTAS.pick_random() % yo
