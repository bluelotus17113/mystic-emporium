extends Node
## ¿Cuantos pasos de fisica corren por frame, y cuanto tarda cada uno?
##
## TIME_PHYSICS_PROCESS marcaba 260 ms durante los picos, mas que el frame entero.
## Eso solo cuadra si Godot esta ejecutando VARIOS pasos de fisica en un mismo
## frame para recuperar el retraso (hasta max_physics_steps_per_frame, 8 por
## defecto). Es una espiral: frame largo -> mas pasos -> frame mas largo.
## Aqui se cuentan pasos y frames por separado para confirmarlo.

const SETTLE: int = 90
const VENTANA: int = 120

var _game: Node = null
var _frames: int = 0
var _steps: int = 0
var _win_frames: int = 0
var _win_steps: int = 0
var _win_ms: float = 0.0
var _peak: float = 0.0
var _step_us: int = 0
var _step_acc: int = 0


func _ready() -> void:
	_game = load("res://scenes/world/main_game.tscn").instantiate()
	add_child(_game)
	print("[fis] ticks/s configurados: %d | max pasos por frame: %d" % [
		Engine.physics_ticks_per_second, Engine.max_physics_steps_per_frame])


func _physics_process(_d: float) -> void:
	var t0 := Time.get_ticks_usec()
	_steps += 1
	_win_steps += 1
	_step_acc += Time.get_ticks_usec() - t0


func _process(delta: float) -> void:
	_frames += 1
	if _frames <= SETTLE:
		return
	_win_frames += 1
	_win_ms += delta * 1000.0
	_peak = maxf(_peak, delta * 1000.0)

	if _win_frames < VENTANA:
		return
	print("[fis] %d frames | %d pasos de fisica = %.2f pasos/frame | frame medio %.2f ms (pico %.1f) | physics monitor %.1f ms" % [
		_win_frames, _win_steps, float(_win_steps) / _win_frames,
		_win_ms / _win_frames, _peak,
		Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0])
	_win_frames = 0
	_win_steps = 0
	_win_ms = 0.0
	_peak = 0.0
	if _frames > SETTLE + VENTANA * 5:
		get_tree().quit()
