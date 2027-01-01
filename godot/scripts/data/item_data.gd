@tool
class_name ItemData
extends Resource

@export var id: StringName
@export var display_name: String = ""
@export_multiline var description: String = ""
@export var icon: Texture2D
@export var max_stack: int = 99
@export var category: GameEnums.ItemCategory = GameEnums.ItemCategory.PRIMARY
@export var base_value: int = 1
@export_range(1, 5) var tier: int = 1  ## 1-5: filtra qué se desbloquea por progresión


## El icono para verse en el mundo, a escala 2: dibujado aparte a la mitad de puntos, que
## así son del mismo grueso que los de todo lo demás (tools/objetos/generar.py).
func en_mundo() -> Texture2D:
	if icon == null:
		return null
	var mini: String = icon.resource_path.get_base_dir() + "/mini/" + icon.resource_path.get_file()
	return load(mini) if ResourceLoader.exists(mini) else icon
