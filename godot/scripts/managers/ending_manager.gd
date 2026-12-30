extends Node
## La meta del juego: la maga la presenta, se ve cuánto falta y se celebra una vez.
## Detecta cuando se craftea la receta legendaria final (Estrella del Emporio).
## Persiste el flag para que la celebración solo se dispare la primera vez,
## y registra el achievement de "Emporio Completado".

signal emporium_completed

const LEGENDARY_RECIPE_ID: StringName = &"recipe_estrella_emporio"
const LEGENDARY_ITEM_ID: StringName = &"estrella_emporio"

const META_REP: int = 300   ## con esta reputación la presenta la maga

var emporium_completed_flag: bool = false
var meta_vista: bool = false
var _acum: float = 0.0


func _ready() -> void:
	# Defer connect — los managers se hookean tras boot
	call_deferred("_wire_signals")


func _process(delta: float) -> void:
	_acum += delta
	if _acum < 2.0:
		return
	_acum = 0.0
	if meta_vista or not a_la_vista() or SaveManager.es_diagnostico() \
			or TutorialManager.active or TutorialManager.en_guia() or TutorialManager.en_escena or TutorialManager.hablando:
		return
	await TutorialManager._escenificar(&"meta")
	meta_vista = true


func a_la_vista() -> bool:
	return not emporium_completed_flag and (meta_vista or InventoryManager.reputation >= META_REP)


## Recetas que ya sabes de todas las que hay detrás de la Estrella: (sabes, total).
func avance() -> Vector2i:
	var vistas: Dictionary = {}
	var cola: Array = [RecipeManager.find_recipe_by_id(LEGENDARY_RECIPE_ID)]
	while not cola.is_empty():
		var r: RecipeData = cola.pop_back()
		if r == null or vistas.has(r.id):
			continue
		vistas[r.id] = RecipeManager.is_unlocked(r)
		for p in r.get_ingredient_pairs():
			if GameEnums.worker_for_resource(Guia.recurso_de(p.item)) < 0:   # lo que se recoge no cuenta
				cola.append(Guia.receta_de(p.item))
	return Vector2i(vistas.values().count(true), vistas.size())


func _wire_signals() -> void:
	# Las que ya están y las que se construyan: antes solo contaban las que se habían pulsado.
	for ws in get_tree().get_nodes_in_group("workstations"):
		_connect_workstation(ws)
	get_tree().node_added.connect(func(n: Node):
		if n is Workstation:
			_connect_workstation(n))


func _connect_workstation(ws: Node) -> void:
	if ws is Workstation and not ws.craft_completed.is_connected(_on_craft_completed):
		ws.craft_completed.connect(_on_craft_completed)


func _on_craft_completed(recipe: RecipeData) -> void:
	if recipe == null or recipe.id != LEGENDARY_RECIPE_ID:
		return
	if emporium_completed_flag:
		return
	emporium_completed_flag = true
	StatsManager.bump("emporium_legendaries_crafted", 1)
	emporium_completed.emit()
	NotificationManager.post("✨ ¡EMPORIO COMPLETADO! ✨ Has forjado la Estrella del Emporio. Eres maestra del oficio.", NotificationManager.Kind.REWARD)


func get_save_state() -> Dictionary:
	return {"completed": emporium_completed_flag, "meta": meta_vista}


func load_save_state(data: Dictionary) -> void:
	emporium_completed_flag = bool(data.get("completed", false))
	meta_vista = bool(data.get("meta", false))
