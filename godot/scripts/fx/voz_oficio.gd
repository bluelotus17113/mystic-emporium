class_name VozOficio
extends AudioStreamPlayer2D
## Lo que suena una estación mientras trabaja, y solo entonces.

const DE: Dictionary = {
	GameEnums.StationType.CAULDRON: &"ambient_cauldron",
	GameEnums.StationType.MYSTIC_FORGE: &"ambient_fire",
	GameEnums.StationType.ENCHANTING_TABLE: &"ambient_encanto",
	GameEnums.StationType.SCRIBE_DESK: &"ambient_pluma",
	GameEnums.StationType.SUMMONING_CIRCLE: &"ambient_invocar",
	GameEnums.StationType.ASTRO_OBSERVATORY: &"ambient_astros",
	GameEnums.StationType.ARCANE_LIBRARY: &"ambient_paginas",
}
const ALTO: float = -6.0
const CALLA: float = -50.0

var _si: bool = false


func _init(tipo: int) -> void:
	stream = AudioManager.get_loop_stream(DE[tipo])
	bus = AudioManager.AMBIENT_BUS
	volume_db = CALLA
	max_distance = 520.0
	attenuation = 1.4
	set_process(false)


func suena(si: bool) -> void:
	if si == _si:
		return
	_si = si
	if si and not playing:
		play(randf() * stream.get_length())
	set_process(true)


func _process(delta: float) -> void:
	volume_db = move_toward(volume_db, ALTO if _si else CALLA, delta * 60.0)
	if volume_db == ALTO:
		set_process(false)
	elif volume_db == CALLA:
		stop()
		set_process(false)
