extends SceneTree
## Genera UIDs validos y unicos con el propio Godot (no inventarlos a mano).
func _initialize() -> void:
	for i in 5:
		print(ResourceUID.id_to_text(ResourceUID.create_id()))
	quit()
