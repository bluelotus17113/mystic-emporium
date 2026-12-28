extends Node
## Dispara un viaje al Patio Natural y otro de vuelta para poder verlos en una
## grabación. Se arranca con `--capturaviaje`, junto a `--write-movie`.
##
## El telón de nubes solo se ve si alguien cambia de zona, y en una captura
## automática nadie pulsa nada. Solo mueve la cámara; no toca la partida.

const ESPERA_INICIAL: int = 40   ## frames antes del primer viaje
const ENTRE_VIAJES: int = 90     ## frames entre ida y vuelta


func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--capturaviaje"):
		queue_free()
		return
	for _i in ESPERA_INICIAL:
		await get_tree().process_frame
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam == null:
		print("[CapViaje] no encuentro la cámara")
		return
	# En una grabación nadie mueve el ratón: se queda en un borde, el Patio
	# Natural pana solo y la cámara acaba fuera del mapa. Con esto la captura
	# enseña el encuadre de verdad.
	cam.pan_por_borde = false
	print("[CapViaje] ida a natural en frame %d" % Engine.get_frames_drawn())
	cam.goto_zone(&"natural")
	for _i in ENTRE_VIAJES:
		await get_tree().process_frame
	print("[CapViaje] cámara=%s zoom=%s" % [cam.position, cam.zoom])
	print("[CapViaje] ZONES[0].pos=%s starter_view()=%s" % [
		cam.ZONES[0].pos, ZoneExpansionManager.starter_view()])
	print("[CapViaje] map_rect=%s map_center=%s nivel=%d" % [
		ZoneExpansionManager.map_rect(), ZoneExpansionManager.map_center(),
		ZoneExpansionManager.natural_level])
	print("[CapViaje] vuelta al taller en frame %d" % Engine.get_frames_drawn())
	cam.goto_zone(&"taller")
	for _i in ENTRE_VIAJES:
		await get_tree().process_frame
	print("[CapViaje] fin en frame %d" % Engine.get_frames_drawn())
