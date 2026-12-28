extends Node
## Captura de pantalla automatica del patio natural (solo con `-- --captura=RUTA`).
## Va con `--hora=H` para revisar el ciclo de sol sin esperar al reloj del PC:
##
##   godot -- --hora=7.5  --captura=/tmp/manana.png
##
## Lleva la camara al patio, deja asentarse unos frames y guarda el viewport.

const ESPERA: int = 90


func _ready() -> void:
	var ruta: String = ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--captura="):
			ruta = a.split("=", true, 1)[1]
	if ruta == "":
		queue_free()
		return
	await get_tree().process_frame
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam != null and cam.has_method("goto_zone"):
		cam.pan_por_borde = false
		cam.goto_zone(&"natural")
	# `--mueveprop` desplaza una roca justo antes de la foto: sirve para ver si
	# su sombra la sigue o se queda atrás.
	if OS.get_cmdline_user_args().has("--mueveprop"):
		var cam2: Node2D = get_tree().get_first_node_in_group("zone_camera") as Node2D
		for n in get_tree().get_nodes_in_group("natural_visual"):
			if n is PropNatural and (n as PropNatural).tipo == &"roca" and cam2 != null:
				var antes: Vector2 = (n as Node2D).global_position
				(n as Node2D).global_position = cam2.global_position + Vector2(0, -30)
				print("[mueveprop] roca %s -> %s (camara %s)"
						% [antes, (n as Node2D).global_position, cam2.global_position])
				break
	for i in ESPERA:
		await get_tree().process_frame
	var dc: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	var ob: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME))
	var nd: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var fps: float = Performance.get_monitor(Performance.TIME_FPS)
	var img: Image = get_viewport().get_texture().get_image()
	img.save_png(ruta)
	print("[captura] %s  (%dx%d) | draw_calls=%d objetos=%d nodos=%d fps=%.0f" % [
		ruta, img.get_width(), img.get_height(),
		dc, ob, nd, fps])
	get_tree().quit()
