extends Node
## Detecta cuando se craftea la receta legendaria final (Estrella del Emporio).
## Persiste el flag para que la celebración solo se dispare la primera vez,
## y registra el achievement de "Emporio Completado".

signal emporium_completed

const LEGENDARY_RECIPE_ID: StringName = &"recipe_estrella_emporio"
const LEGENDARY_ITEM_ID: StringName = &"estrella_emporio"

var emporium_completed_flag: bool = false


func _ready() -> void:
	# Defer connect — los managers se hookean tras boot
	call_deferred("_wire_signals")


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
	return {"completed": emporium_completed_flag}


func load_save_state(data: Dictionary) -> void:
	emporium_completed_flag = bool(data.get("completed", false))
