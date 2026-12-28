extends SceneTree
## ¿Cuanto cuesta construir el SpriteFrames de un cliente? Se hace en CADA spawn.
var _done := false
func _process(_d: float) -> bool:
	if _done: return true
	_done = true
	var CA = load("res://scripts/ai/customer_ai.gd")
	var skins := ["npc_aldeano", "npc_bardo", "npc_druida", "npc_pirata", "npc_vampiro"]
	# calentar el cache de recursos de Godot (el PNG solo se lee del disco una vez)
	for s in skins: load("res://art/sprites/characters/%s_anim.png" % s)
	var inst = CA.new()
	var t0 := Time.get_ticks_usec()
	var N := 200
	for i in N:
		inst._build_sprite_frames(skins[i % skins.size()])
	var us := Time.get_ticks_usec() - t0
	print("build_sprite_frames: %d llamadas en %.1f ms = %.3f ms por cliente" % [N, us / 1000.0, us / 1000.0 / N])
	inst.free()
	quit()
	return true
