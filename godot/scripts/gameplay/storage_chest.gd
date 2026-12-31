class_name StorageChest
extends Node2D
## Edificio que aumenta la capacidad del inventario central al construirse.

@export var capacity_bonus: int = 100


func _ready() -> void:
	if is_in_group(&"build_ghost"):
		return
	add_to_group("storage")
	InventoryManager.contar_armarios()


func _exit_tree() -> void:
	InventoryManager.contar_armarios(self)
