extends Node
## Que nace en cada frame que se atasca (todos los picos, no una muestra).
const SETTLE := 90
const UMBRAL := 25.0
var _game: Node
var _nac: Array[String] = []
var _f := 0
func _ready() -> void:
	_game = load("res://scenes/world/main_game.tscn").instantiate()
	add_child(_game)
	get_tree().node_added.connect(func(n): if _f > SETTLE: _nac.append(n.get_class()))
func _process(delta: float) -> void:
	_f += 1
	var ms := delta * 1000.0
	if _f > SETTLE and ms > UMBRAL:
		var c := {}
		for k in _nac: c[k] = c.get(k, 0) + 1
		print("[pico] f=%4d %6.1f ms | nacen %d: %s" % [_f, ms, _nac.size(), c])
	_nac.clear()
	if _f >= 900: get_tree().quit()
