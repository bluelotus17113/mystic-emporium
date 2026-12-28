extends CanvasLayer
## Medidor de rendimiento en vivo. Se activa/desactiva con F3.
##
## Existe porque el perfilado en headless no sirve para este caso: no dibuja
## (asi que no mide draw calls, que es lo que suele doler "con muchos elementos
## en pantalla") y ademas da resultados no reproducibles, porque corre sin cap de
## frames y la partida cambia sola mientras mide.
##
## Aqui se ve el reparto real: cuanto se va en CPU (process/physics) y cuanto en
## dibujado (draw calls / objetos), que son problemas MUY distintos:
##   - CPU alta  -> logica de las entidades (IA, scripts por frame)
##   - draw calls altos -> demasiados nodos dibujados sin agrupar en atlas
##
## Marca en rojo lo que se pase del presupuesto de 16.6 ms (60 fps).

const UPDATE_HZ: float = 4.0
const BUDGET_MS: float = 1000.0 / 60.0

var _label: RichTextLabel
var _accum: float = 0.0
var _peak_frame: float = 0.0
var _peak_draw: int = 0


func _ready() -> void:
	layer = 128
	process_mode = Node.PROCESS_MODE_ALWAYS   # sigue midiendo en pausa
	visible = false

	var panel := PanelContainer.new()
	panel.position = Vector2(12, 12)
	panel.custom_minimum_size = Vector2(330, 0)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.09, 0.07, 0.13, 0.88)
	sb.border_color = Color(0.62, 0.43, 1.0, 0.75)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(6)
	sb.set_content_margin_all(8)
	panel.add_theme_stylebox_override("panel", sb)
	add_child(panel)

	_label = RichTextLabel.new()
	_label.bbcode_enabled = true
	_label.fit_content = true
	_label.scroll_active = false
	_label.custom_minimum_size = Vector2(314, 0)
	panel.add_child(_label)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).keycode == KEY_F3:
		visible = not visible
		if visible:
			_peak_frame = 0.0
			_peak_draw = 0
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if not visible:
		return
	var frame_ms: float = delta * 1000.0
	_peak_frame = maxf(_peak_frame, frame_ms)
	var draws: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	_peak_draw = maxi(_peak_draw, draws)

	_accum += delta
	if _accum < 1.0 / UPDATE_HZ:
		return
	_accum = 0.0

	var proc_ms: float = Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
	var phys_ms: float = Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
	var cpu_ms: float = proc_ms + phys_ms
	var fps: float = Performance.get_monitor(Performance.TIME_FPS)
	var tree := get_tree()

	# El resto del frame que no es CPU de scripts: dibujado, fisica interna, vsync.
	var rest_ms: float = maxf(frame_ms - cpu_ms, 0.0)

	var t: String = ""
	t += "[b]RENDIMIENTO[/b]  (F3 para ocultar)\n"
	t += "%s  %.0f fps   frame %.1f ms  (pico %.1f)[/color]\n" % [
		_col(frame_ms, BUDGET_MS), fps, frame_ms, _peak_frame]
	t += "\n[b]CPU de scripts[/b]\n"
	t += "%s  process  %6.2f ms[/color]\n" % [_col(proc_ms, BUDGET_MS * 0.5), proc_ms]
	t += "%s  physics  %6.2f ms[/color]\n" % [_col(phys_ms, BUDGET_MS * 0.5), phys_ms]
	t += "\n[b]Dibujado[/b]\n"
	t += "%s  draw calls %5d  (pico %d)[/color]\n" % [_col(float(draws), 800.0), draws, _peak_draw]
	t += "  objetos     %5d\n" % int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME))
	t += "%s  resto frame %6.2f ms[/color]\n" % [_col(rest_ms, BUDGET_MS * 0.6), rest_ms]
	t += "\n[b]Escena[/b]\n"
	t += "  nodos %d   huerfanos %d\n" % [
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))]
	t += "  workers %d  clientes %d  ogros %d\n" % [
		tree.get_nodes_in_group("workers").size(),
		tree.get_nodes_in_group("customers").size(),
		tree.get_nodes_in_group("siege_enemies").size()]
	t += "\n[i]%s[/i]" % _verdict(cpu_ms, rest_ms, draws)
	_label.text = t


func _col(v: float, budget: float) -> String:
	if v > budget:
		return "[color=#ff6b6b]"
	if v > budget * 0.6:
		return "[color=#ffd166]"
	return "[color=#8ce99a]"


func _verdict(cpu: float, rest: float, draws: int) -> String:
	"""Dice cual de los dos problemas tienes, que se arreglan de forma distinta."""
	if cpu < 4.0 and rest < 6.0:
		return "Todo holgado."
	if cpu > rest:
		return "Cuello de botella: CPU de scripts (logica de entidades)."
	if draws > 800:
		return "Cuello de botella: dibujado. %d draw calls es mucho:\nagrupar sprites en atlas reduciria bastante." % draws
	return "Cuello de botella: dibujado o vsync, no la logica."
