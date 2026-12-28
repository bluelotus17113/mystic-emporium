extends Node
## Abre uno a uno todos los paneles registrados para poder verlos en una
## grabación. Se arranca con `--capturapaneles`, normalmente junto a
## `--write-movie`.
##
## Existe porque un arranque limpio no prueba los paneles: sus escenas se cargan
## pero nadie las enseña, así que un panel con texto invisible o un StyleBox roto
## pasa el arranque sin decir nada. Aquí se abre cada uno y se anota en qué
## fotograma cae, para recortarlo después.
##
## Solo abre y cierra interfaz; no toca la partida.

## Fotogramas que se queda cada panel. A 20 fps son ~1,5 s: de sobra para que
## termine la animación de apertura de UIManager.
const FRAMES_POR_PANEL: int = 30


func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--capturapaneles"):
		queue_free()
		return
	# Un respiro para que todos los paneles hayan corrido su _ready y se hayan
	# registrado en UIManager.
	for _i in 30:
		await get_tree().process_frame
	var nombres: Array = _paneles()
	print("[CapPaneles] %d paneles, %d frames cada uno" % [nombres.size(), FRAMES_POR_PANEL])
	var frame: int = Engine.get_frames_drawn()
	for n in nombres:
		UIManager.open(n)
		var inicio: int = Engine.get_frames_drawn()
		for _i in FRAMES_POR_PANEL:
			await get_tree().process_frame
		# El fotograma bueno es el último del tramo: la apertura ya ha acabado.
		print("[CapPaneles] %s -> frame %d" % [n, Engine.get_frames_drawn() - 2])
		UIManager.close_active()
		for _i in 4:
			await get_tree().process_frame
	print("[CapPaneles] fin (primer frame útil %d)" % frame)


func _paneles() -> Array:
	# UIManager guarda los paneles en un diccionario privado; se lee por
	# reflexión para no tener que mantener aquí una lista paralela que se
	# desactualice cada vez que se añada un panel.
	var reg: Dictionary = UIManager.get("_panels")
	if reg == null or reg.is_empty():
		return []
	var fuera: Array = reg.keys()
	fuera.sort()
	return fuera
