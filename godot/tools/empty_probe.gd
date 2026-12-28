extends Node
## CONTROL: escena vacia, sin juego. Si aqui tambien hay picos de ~140 ms,
## los picos son del entorno (maquina/sandbox) y no del codigo del juego.
const SETTLE := 90
var _f := 0
var _spikes := 0
func _process(delta: float) -> void:
	_f += 1
	var ms := delta * 1000.0
	if _f > SETTLE and ms > 25.0:
		_spikes += 1
		print("[vacio] f=%4d  %7.1f ms" % [_f, ms])
	if _f >= 900:
		print("[vacio] total de picos >25 ms en %d frames: %d" % [900 - SETTLE, _spikes])
		get_tree().quit()
