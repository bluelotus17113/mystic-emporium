extends Node
var _f := 0
func _ready() -> void:
	add_child(load("res://scenes/world/main_game.tscn").instantiate())
func _process(_d: float) -> void:
	_f += 1
	if _f > 180:
		print("[boot] arrancó y corrió 180 frames")
		get_tree().quit()
