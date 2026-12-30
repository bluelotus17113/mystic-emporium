extends Node
## La ventana: modo compañero (pequeña, abajo y por encima de lo demás), pantalla
## completa y ritmo de dibujo.

signal mode_changed(is_compact: bool)

const COMPACT_HEIGHT: int = 360
## La franja ocupa todo el ancho, la media se arrima a la derecha y la esquina mide ESQUINA.
const TAMANOS: Array[String] = ["Franja", "Media franja", "Esquina"]
const ESQUINA: int = 560
## Unidades de interfaz por píxel en compacto: un punto (3 unidades) son 2 píxeles justos.
const COMPACT_ESCALA: float = 2.0 / 3.0
const FPS_DE_FONDO: int = 30   ## compacto o sin el foco: no hace falta más
const COMPACT_PADDING: int = 4
const EXPANDED_SIZE: Vector2i = Vector2i(1280, 720)

var _is_compact: bool = false
var _previous_position: Vector2i = Vector2i.ZERO
var _previous_size: Vector2i = EXPANDED_SIZE
var _previous_aspect: int = Window.CONTENT_SCALE_ASPECT_KEEP
## Capas que se apartan en compacto, y cuáles de ellas estaban a la vista.
var main_ui_nodes: Array[Node] = []
var _estaban: Array[Node] = []


func register_main_ui(node: Node) -> void:
	if node != null and not main_ui_nodes.has(node) and "visible" in node:
		main_ui_nodes.append(node)


func _toggle_main_ui(ver: bool) -> void:
	if not ver:
		_estaban = main_ui_nodes.filter(func(n): return is_instance_valid(n) and n.visible)
	for n in _estaban:
		if is_instance_valid(n):
			n.visible = ver


## La ventana manda: en un escritorio de mosaico el tamaño no lo ponemos nosotros.
func _ajustar_escala() -> void:
	var raiz: Window = get_tree().root
	if _is_compact:
		var quiero := Vector2i(Vector2(raiz.size) / COMPACT_ESCALA)
		if raiz.content_scale_size != quiero:
			raiz.content_scale_size = quiero


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_FOCUS_IN:
		_con_foco = what == NOTIFICATION_APPLICATION_FOCUS_IN
		_ritmo()


var _con_foco: bool = true


func _ritmo() -> void:
	Engine.max_fps = 0 if _con_foco and not _is_compact else FPS_DE_FONDO


func _ready() -> void:
	Preferencias.cargar(get_tree().root)
	# Cache the initial windowed state so we can restore it.
	_previous_position = DisplayServer.window_get_position()
	_previous_size = DisplayServer.window_get_size()
	get_tree().root.size_changed.connect(_ajustar_escala)


func toggle_compact_mode() -> void:
	if _is_compact:
		exit_compact_mode()
	else:
		enter_compact_mode()


func enter_compact_mode() -> void:
	if _is_compact:
		return
	# A pantalla completa no hay ventana que acoplar abajo; al salir se restaura.
	get_tree().root.mode = Window.MODE_WINDOWED
	get_tree().root.content_scale_factor = 1.0
	_previous_position = DisplayServer.window_get_position()
	_previous_size = DisplayServer.window_get_size()

	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_ALWAYS_ON_TOP, true)

	_colocar()

	# La proporción 16:9 dejaría el juego en una franja en el centro.
	var root: Window = get_tree().root
	_previous_aspect = root.content_scale_aspect
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND

	UIManager.close_active()
	if BuildManager.is_active():
		BuildManager.exit_build_mode()
	BuildManager.exit_demolish_mode()
	BuildManager.exit_move_mode()
	BuildManager.exit_rotate_mode()
	BuildManager.exit_copy_mode()
	_is_compact = true
	_toggle_main_ui(false)
	_ajustar_escala()
	_ritmo()
	mode_changed.emit(true)


## Pone la ventana del tamaño elegido, pegada abajo.
func _colocar() -> void:
	# usable_rect excluye la barra de tareas de Windows y la de Linux/Mac.
	var usable: Rect2i = DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen())
	var ancho: int = _ancho(usable.size.x - COMPACT_PADDING * 2)
	DisplayServer.window_set_size(Vector2i(ancho, COMPACT_HEIGHT))
	DisplayServer.window_set_position(usable.end - Vector2i(ancho, COMPACT_HEIGHT) - Vector2i.ONE * COMPACT_PADDING)
	_hyprland(true)


static func _ancho(entero: int) -> int:
	return [entero, entero / 2, mini(ESQUINA, entero)][Preferencias.compania]


func cambiar_tamano() -> void:
	Preferencias.compania = (Preferencias.compania + 1) % TAMANOS.size()
	Preferencias.escribir()
	if _is_compact:
		_colocar()


func exit_compact_mode() -> void:
	if not _is_compact:
		return
	_is_compact = false   # antes de tocar la ventana: cada cambio pide reajustar
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_ALWAYS_ON_TOP, false)
	DisplayServer.window_set_size(_previous_size)
	DisplayServer.window_set_position(_previous_position)
	_hyprland(false)
	get_tree().root.content_scale_aspect = _previous_aspect
	get_tree().root.content_scale_size = Vector2i(1920, 1080)
	Preferencias.aplicar(get_tree().root)

	_toggle_main_ui(true)
	_ritmo()
	mode_changed.emit(false)


## Hyprland coloca él las ventanas y no hace caso de lo de arriba: se le pide que la
## suelte abajo y encima de las demás. En otros escritorios no hace nada.
func _hyprland(si: bool) -> void:
	if not OS.has_environment("HYPRLAND_INSTANCE_SIGNATURE"):
		return
	# Sintaxis Lua de Hyprland 0.5x en adelante; la antigua («setfloating pid:…») ya da error.
	var v: String = 'window = "pid:%d"' % OS.get_process_id()
	var pasos: Array = ['float({ action = "disable", %s })' % v]
	if si:
		var sal: Array = []
		OS.execute("hyprctl", ["monitors", "-j"], sal)
		var pantallas = JSON.parse_string(sal[0]) if not sal.is_empty() else null
		if not pantallas is Array:
			return
		for m in pantallas:
			if m.focused:
				var w: float = _ancho(m.width - 12) / m.scale
				var h: float = COMPACT_HEIGHT / m.scale
				pasos = ['float({ action = "enable", %s })' % v,
					"resize({ x = %d, y = %d, %s })" % [w, h, v],
					"move({ x = %d, y = %d, %s })" % [m.x + m.width / m.scale - w - 6, m.y + m.height / m.scale - h - 6, v],
					'pin({ action = "enable", %s })' % v]
	OS.execute_with_pipe("hyprctl", ["--batch", " ; ".join(pasos.map(func(x): return "dispatch hl.dsp.window." + x))])


func is_compact() -> bool:
	return _is_compact


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F11 and not _is_compact:
		Preferencias.pantalla_completa = not Preferencias.pantalla_completa
		Preferencias.guardar(get_tree().root)
	if event.is_action_pressed("ui_toggle_companion"):
		toggle_compact_mode()
