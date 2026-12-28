extends Node
## Mide los rects reales de la banda superior del HUD. Se arranca con `--diaghud`.
##
## Existe porque a ojo no se distingue «el texto es pequeño» de «el texto está
## pisado»: en una captura a 1280 px las cifras del inventario parecían
## superpuestas y hacía falta saber si el Label tenía menos ancho del que pide.
## Solo lee y escribe por consola; no toca la partida.

func _ready() -> void:
	if not OS.get_cmdline_user_args().has("--diaghud"):
		queue_free()
		return
	# Frames, no segundos: en headless sin tope de fps cada delta es minúsculo y
	# un `create_timer(2.5)` tarda miles de frames en disparar. Con ~10 frames el
	# layout ya está resuelto, que es lo único que hay que medir.
	for _i in 10:
		await get_tree().process_frame
	var hud: Node = get_tree().root.find_child("HUD", true, false)
	if hud == null:
		print("[DiagHUD] no encuentro el HUD")
		return
	_medir(hud.get_node("Root/TopBar"), "TopBar")
	_medir(hud.get_node("Root/TopBar/Recursos/Fila"), "Recursos")
	print("[DiagHUD] ClockBox rect=", hud.get_node("Root/ClockBox").get_global_rect())
	print("[DiagHUD] viewport=", get_viewport().get_visible_rect().size)


func _medir(raiz: Control, etiqueta: String) -> void:
	print("[DiagHUD] %s rect=%s min=%s" % [
		etiqueta, raiz.get_global_rect(), raiz.get_combined_minimum_size()])
	for c in raiz.get_children():
		if c is not Control:
			continue
		var ctl: Control = c
		print("[DiagHUD]   %s rect=%s min=%s" % [
			ctl.name, ctl.get_global_rect(), ctl.get_combined_minimum_size()])
		for n in ctl.get_children():
			if n is not Control:
				continue
			_hoja(n, "      ")


func _hoja(ctl: Control, sangria: String) -> void:
	var extra := ""
	if ctl is Label:
		var l: Label = ctl
		# `pide` es lo que ocuparía el texto suelto. Si el rect es más estrecho,
		# el contenedor lo ha encogido por debajo del mínimo y los glifos se
		# solapan: eso es un fallo de layout, no de tamaño de fuente.
		var pide: float = l.get_theme_font(&"font").get_string_size(
			l.text, HORIZONTAL_ALIGNMENT_LEFT, -1,
			l.get_theme_font_size(&"font_size")).x
		extra = " texto='%s' pide=%.1f" % [l.text, pide]
	print("[DiagHUD] %s%s rect=%s min=%s%s" % [
		sangria, ctl.name, ctl.get_global_rect(), ctl.get_combined_minimum_size(), extra])
	for n in ctl.get_children():
		if n is Control:
			_hoja(n, sangria + "  ")
