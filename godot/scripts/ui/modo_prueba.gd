class_name ModoPrueba
extends VBoxContainer
## Para probar la historia sin jugar horas: salta a cualquier capítulo, escena o batalla.
## Se entra desde el menú de inicio, o con `-- --probar=huellas` derecho a un lugar de los
## ogros. Va sobre la partida de siempre, pero SaveManager no guarda nada.

const MAGA: Array = [["Llegada", &"llegada"], ["Mostrador", &"mostrador"], ["Crecer", &"crecer"],
	["La villa", &"villa"], ["Final", &"final"], ["La Estrella", &"meta"]]
const VELOCIDADES: Array = [1.0, 2.0, 4.0]

var _panel: PanelContainer
var _rapidez: Button


func _ready() -> void:
	z_index = 5   # por encima de las tarjetas
	add_theme_constant_override(&"separation", 8)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT, Control.PRESET_MODE_MINSIZE, 24)
	grow_vertical = Control.GROW_DIRECTION_BOTH
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var abre: Button = IslaPanel._boton("Modo prueba", func(): _panel.visible = not _panel.visible)
	abre.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	add_child(abre)
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 20.0, 16.0))
	add_child(_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 8)
	_panel.add_child(v)
	var arriba: HFlowContainer = _fila("", [["Salir de la prueba", SaveManager.reiniciar.bind(true)]])
	var nota: Label = IslaPanel._rotulo("Aquí no se guarda nada")
	nota.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
	arriba.add_child(nota)
	v.add_child(arriba)
	for i in Ogros.CAPITULOS.size():
		v.add_child(_fila("Ogros %d" % (i + 1), [["Lugar", ir_al_lugar.bind(i)], ["Escena", escena.bind(i, false)],
			["Entregar", entrega.bind(i)] if Ogros.CAPITULOS[i].has("entrega") else ["Batalla", batalla.bind(i)], ["Final", escena.bind(i, true)]]))
	var clientes := ScrollContainer.new()   # son 44
	clientes.custom_minimum_size.y = 150
	clientes.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	clientes.add_child(_fila("Clientes", Episodios.E.keys().map(func(k): return [AlbumManager.nombre(k), cliente.bind(k)])))
	v.add_child(clientes)
	v.add_child(_fila("La maga", MAGA.map(func(m): return [m[0], maga.bind(m[1])])))
	v.add_child(_fila("Su historia", range(HistoriaMaga.CAPITULOS.size()).map(func(i): return [HistoriaMaga.CAPITULOS[i].titulo, historia.bind(i)])))
	v.add_child(_fila("Ayudas", [["Pasar oleada", pasar_oleada], ["Ganar batalla", func(): SiegeManager._end(true)],
		["Velocidad ×1", acelerar]]))
	_rapidez = v.get_child(-1).get_child(3)
	# Con el tutorial a medias no se puede viajar ni pelear.
	TutorialManager.load_save_state({"tutorial_done": true})
	OrderManager.auto_generate = true
	_panel.visible = SaveManager.probar == &"panel"
	var i: int = Ogros.de_lugar(SaveManager.probar)
	if i >= 0:
		await get_tree().create_timer(2.5).timeout   # a que asiente la carga
		ir_al_lugar(i)


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _fila(titulo: String, botones: Array) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.custom_minimum_size.x = 780
	f.add_theme_constant_override(&"h_separation", 8)
	if titulo != "":
		var l: Label = IslaPanel._rotulo(titulo)
		l.custom_minimum_size.x = 120
		f.add_child(l)
	for b in botones:
		f.add_child(IslaPanel._boton(b[0], b[1]))
	return f


## Deja la historia como si se hubiera jugado hasta ahí. `ganado`: con ese capítulo ya librado.
func _hasta(i: int, leido: bool, ganado: bool) -> void:
	await _recoger()
	var vistas: Array = []
	for j in i:
		vistas.append_array([String(Ogros.CAPITULOS[j].lugar), String(Ogros.CAPITULOS[j].despues)])
	if leido:
		vistas.append(String(Ogros.CAPITULOS[i].lugar))
	SiegeManager.load_save_state({"capitulo": i + int(ganado), "rumor": true, "escenas": vistas})


## Cierra lo que haya abierto: una escena, un panel o una batalla.
func _recoger() -> void:
	_panel.hide()
	UIManager.close_active()
	for e in get_tree().get_nodes_in_group("escena"):
		e._salir()
		await e.fin
	SiegeManager._end(false)
	await get_tree().process_frame


func ir_al_lugar(i: int, leido: bool = false) -> void:
	await _hasta(i, leido, false)
	var l: Dictionary = IslaManager.lugar(Ogros.CAPITULOS[i].lugar)
	Niebla.revelar(Hallazgos.sitio(l), 14.0)
	IslaManager.apuntar_lugares()
	await get_tree().create_timer(0.6).timeout   # Lugares lo pone en su siguiente repaso
	if get_tree().get_first_node_in_group("lugares").viajar(l.id):
		Tarjeta.mostrar(get_parent(), l.nombre, ["Haz clic encima para empezar el capítulo."])
	else:
		NotificationManager.post("Ahora no se puede viajar. Prueba otra vez en un momento.", NotificationManager.Kind.INFO)


func escena(i: int, final: bool) -> void:
	await _hasta(i, final, final)
	EpisodioOgros.poner_en(get_tree(), Ogros.CAPITULOS[i].despues if final else Ogros.CAPITULOS[i].lugar)


func batalla(i: int) -> void:
	await _hasta(i, true, false)
	var cam: Node = get_tree().get_first_node_in_group("zone_camera")
	if cam.get_current_zone().name != &"natural":
		cam.goto_zone(&"natural")
		await get_tree().create_timer(3.0).timeout   # las nubes
	SiegeManager.request_start()


## La que no se pelea: el objeto hecho y la maga delante del sitio.
func entrega(i: int) -> void:
	await ir_al_lugar(i, true)
	InventoryManager.add_item(load("res://data/items/%s.tres" % Ogros.CAPITULOS[i].entrega))


func cliente(k: StringName) -> void:
	await _recoger()
	Episodio.abrir(get_tree(), k)


func maga(cual: StringName) -> void:
	await _recoger()
	Escena.poner(get_tree(), cual, "la fuente")


func historia(i: int) -> void:
	await _recoger()
	EpisodioMaga.poner_en(get_tree(), i)


func pasar_oleada() -> void:
	if not SiegeManager.is_active():
		return
	SiegeManager._prep_cd = minf(SiegeManager._prep_cd, 0.1)
	SiegeManager._to_spawn = 0
	for e in get_tree().get_nodes_in_group("siege_enemies"):
		e.hit(99999.0)


func acelerar() -> void:
	var n: float = VELOCIDADES[(VELOCIDADES.find(Engine.time_scale) + 1) % VELOCIDADES.size()]
	Engine.time_scale = n
	_rapidez.text = "Velocidad ×%d" % int(n)
