class_name Cajon
extends PanelContainer
## El cajoncito del modo compañero: tareas, concentración, notas y ambiente. Todo vive aquí
## dentro, en el mismo juego. La cuenta atrás sigue aunque el cajón esté cerrado.

signal fase_cambiada

const PAGINAS: Dictionary = {&"tareas": "Tareas", &"concentracion": "Concentración", &"notas": "Notas", &"ambiente": "Ambiente"}
const TAREAS: String = "user://todo.json"
const NOTAS: String = "user://notes.txt"
const RITMOS: Array = [[25, 5], [50, 10], [15, 3]]      ## minutos de concentración y de descanso
const SONIDOS: Dictionary = {&"ambient_rain": "Lluvia", &"ambient_wind": "Viento", &"ambient_fire": "Fuego", &"ambient_water": "Agua"}

var pagina: StringName = &""
var fase: StringName = &""       ## &"trabajo", &"descanso" o &"" (sin empezar)
var corriendo: bool = false
var queda: float = 0.0           ## segundos
var rondas: int = 0
var tareas: Array = []           ## [{text, done}]
var _titulo: Label
var _cuerpo: VBoxContainer
var _reloj: Label
var _notas: TextEdit = null
var _por_guardar: float = -1.0
var _voces: Dictionary = {}      ## sonido -> AudioStreamPlayer
var _campana: AudioStreamPlayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS   # en pausa, el tiempo de quien trabaja sigue
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 16.0, 12.0))
	custom_minimum_size = Vector2(430, 404)
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 8)
	add_child(v)
	var cab := HBoxContainer.new()
	v.add_child(cab)
	_titulo = IslaPanel._rotulo("")
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cab.add_child(_titulo)
	cab.add_child(IslaPanel._boton("×", abrir.bind(&"")))
	_cuerpo = VBoxContainer.new()
	_cuerpo.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_cuerpo.add_theme_constant_override(&"separation", 8)
	v.add_child(_cuerpo)
	_campana = AudioStreamPlayer.new()
	_campana.stream = load("res://audio/sfx/claro.wav")
	_campana.bus = AudioManager.AMBIENT_BUS   # el de efectos calla en compañía
	add_child(_campana)
	var leido = JSON.parse_string(FileAccess.get_file_as_string(TAREAS)) if FileAccess.file_exists(TAREAS) else null
	if leido is Array:
		tareas = leido.filter(func(t): return t is Dictionary and t.has("text"))
	WindowController.mode_changed.connect(func(_c): _sonar())
	hide()


## Abre esa página; la misma otra vez, o &"", lo cierra.
func abrir(cual: StringName) -> void:
	_guardar_notas()
	pagina = &"" if cual == pagina else cual
	visible = pagina != &""
	if visible:
		_montar()


func _montar() -> void:
	for c in _cuerpo.get_children():
		_cuerpo.remove_child(c)
		c.queue_free()
	_reloj = null
	_notas = null
	_titulo.text = PAGINAS[pagina]
	call("_pagina_%s" % pagina)


func _process(delta: float) -> void:
	if _por_guardar >= 0.0:
		_por_guardar -= delta
		if _por_guardar < 0.0:
			_por_guardar = 0.0
			_guardar_notas()
	if corriendo:
		queda -= delta
		if queda <= 0.0:
			_acaba_fase()
	if _reloj != null and is_visible_in_tree():
		_reloj.text = _cuenta()


func _exit_tree() -> void:
	_guardar_notas()


# ── tareas ──────────────────────────────────────────────────────────────

func _pagina_tareas() -> void:
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_cuerpo.add_child(s)
	var lista := VBoxContainer.new()
	lista.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(lista)
	if tareas.is_empty():
		lista.add_child(MesaMezcla._texto("Nada apuntado. Qué gusto.", UIPalette.TEXT_DIM))
	for t in tareas:
		var hecha: bool = t.get("done", false)
		var f := HBoxContainer.new()
		lista.add_child(f)
		var b := IslaPanel._boton("", func():
			t.done = not hecha
			_guardar_tareas())
		b.icon = load("res://art/sprites/ui/glyph/%s.png" % ("casilla_si" if hecha else "casilla"))
		b.tooltip_text = "Marcar como pendiente" if hecha else "Marcar como hecha"
		f.add_child(b)
		var l := MesaMezcla._texto(t.text, UIPalette.TEXT_OFF if hecha else UIPalette.TEXT)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		f.add_child(l)
		var x := IslaPanel._boton("×", func():
			tareas.erase(t)
			_guardar_tareas())
		x.tooltip_text = "Quitar"
		f.add_child(x)
	var nueva := LineEdit.new()
	nueva.placeholder_text = "Apuntar algo y pulsar Intro"
	nueva.text_submitted.connect(func(t: String):
		if t.strip_edges() != "":
			apuntar(t.strip_edges())
			_cuerpo.get_child(-1).grab_focus.call_deferred())
	_cuerpo.add_child(nueva)


func apuntar(t: String) -> void:
	tareas.append({"text": t, "done": false})
	_guardar_tareas()


func _guardar_tareas() -> void:
	var f := FileAccess.open(TAREAS, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(tareas))
	if pagina == &"tareas":
		_montar.call_deferred()


# ── concentración ───────────────────────────────────────────────────────

func _pagina_concentracion() -> void:
	var hueco := Control.new()
	hueco.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_cuerpo.add_child(hueco)
	var que := MesaMezcla._texto({&"trabajo": "La maga lee a tu lado.", &"descanso": "Hora del té. Levántate un poco."}.get(fase,
		"Un rato a lo tuyo, y luego un descanso." if rondas == 0 else "¿Otra ronda? Cuando quieras."), UIPalette.TEXT_DIM)
	que.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cuerpo.add_child(que)
	_reloj = Label.new()
	UIPalette.fuente(_reloj, 3)
	_reloj.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_reloj.add_theme_color_override(&"font_color", UIPalette.OK if fase == &"descanso" else UIPalette.GOLD)
	_reloj.text = _cuenta()
	_cuerpo.add_child(_reloj)
	var f := HBoxContainer.new()
	f.alignment = BoxContainer.ALIGNMENT_CENTER
	f.add_theme_constant_override(&"separation", 8)
	_cuerpo.add_child(f)
	f.add_child(IslaPanel._boton("Pausar" if corriendo else "Seguir" if fase != &"" else "Empezar", empezar))
	if fase != &"":
		f.add_child(IslaPanel._boton("Terminar", terminar))
	else:
		var r: Array = RITMOS[Preferencias.ritmo]
		var b := IslaPanel._boton("%d + %d min" % r, func():
			Preferencias.ritmo = (Preferencias.ritmo + 1) % RITMOS.size()
			Preferencias.escribir()
			_montar.call_deferred())
		b.tooltip_text = "Cambiar los minutos de concentración y de descanso"
		f.add_child(b)
	var hueco2 := hueco.duplicate()
	_cuerpo.add_child(hueco2)
	var pie := HBoxContainer.new()
	_cuerpo.add_child(pie)
	var c := IslaPanel._boton("Campanita: %s" % ("sí" if Preferencias.campanita else "no"), func():
		Preferencias.campanita = not Preferencias.campanita
		Preferencias.escribir()
		_montar.call_deferred())
	c.tooltip_text = "Un toque suave al cambiar de fase"
	pie.add_child(c)
	if rondas > 0:
		var n := MesaMezcla._texto("%d ronda%s" % [rondas, "" if rondas == 1 else "s"], UIPalette.TEXT_DIM)
		n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		n.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		pie.add_child(n)


func _cuenta() -> String:
	var s: int = ceili(queda) if fase != &"" else RITMOS[Preferencias.ritmo][0] * 60
	return "%02d:%02d" % [s / 60, s % 60]


## Empieza, para o sigue.
func empezar() -> void:
	if fase == &"":
		_poner_fase(&"trabajo", true)
	else:
		_poner_fase(fase, not corriendo, queda)


## Se deja cuando se quiera: no cuenta la ronda y no pasa nada más.
func terminar() -> void:
	_poner_fase(&"", false)


func _acaba_fase() -> void:
	if Preferencias.campanita:
		_campana.play()
	if fase == &"trabajo":
		rondas += 1
		_poner_fase(&"descanso", true)
	else:
		_poner_fase(&"", false)


func _poner_fase(cual: StringName, corre: bool, cuanto: float = -1.0) -> void:
	fase = cual
	corriendo = corre
	queda = cuanto if cuanto >= 0.0 else RITMOS[Preferencias.ritmo][0 if cual == &"trabajo" else 1] * 60.0
	fase_cambiada.emit()
	if pagina == &"concentracion":
		_montar.call_deferred()


# ── notas ───────────────────────────────────────────────────────────────

func _pagina_notas() -> void:
	_notas = TextEdit.new()
	_notas.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_notas.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_notas.placeholder_text = "Lo que quieras recordar. Se guarda solo."
	_notas.text = FileAccess.get_file_as_string(NOTAS) if FileAccess.file_exists(NOTAS) else ""
	_notas.text_changed.connect(func(): _por_guardar = 1.0)
	_cuerpo.add_child(_notas)


func _guardar_notas() -> void:
	if _por_guardar < 0.0 or _notas == null:
		return
	_por_guardar = -1.0
	var f := FileAccess.open(NOTAS, FileAccess.WRITE)
	if f != null:
		f.store_string(_notas.text)


# ── ambiente ────────────────────────────────────────────────────────────

func _pagina_ambiente() -> void:
	_fila_volumen("Volumen", Preferencias.volumen, func(v: float): Preferencias.volumen = v)
	_cuerpo.add_child(MesaMezcla._texto("Solo música y ambiente: aquí no suenan ni la puerta ni las monedas. Y si apetece, además:", UIPalette.TEXT_DIM))
	for s in SONIDOS:
		_fila_volumen(SONIDOS[s], Preferencias.mezcla.get(s, 0.0), func(v: float): Preferencias.mezcla[s] = v)


func _fila_volumen(nombre: String, v: float, al_mover: Callable) -> void:
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 12)
	_cuerpo.add_child(f)
	var l := IslaPanel._rotulo(nombre)
	l.custom_minimum_size.x = 130
	f.add_child(l)
	var b := HSlider.new()
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var carril := StyleBoxFlat.new()
	carril.bg_color = UIPalette.SURFACE.lightened(0.18)
	carril.content_margin_top = 6.0
	b.add_theme_stylebox_override(&"slider", carril)
	var lleno := carril.duplicate()
	lleno.bg_color = UIPalette.ARCANE
	b.add_theme_stylebox_override(&"grabber_area", lleno)
	b.add_theme_stylebox_override(&"grabber_area_highlight", lleno)
	b.max_value = 1.0
	b.step = 0.05
	b.value = v
	b.value_changed.connect(func(x: float):
		al_mover.call(x)
		_sonar())
	b.drag_ended.connect(func(_c): Preferencias.escribir())
	f.add_child(b)


## Pone el sonido como toca: el de compañía dentro de la franja, el normal fuera.
func _sonar() -> void:
	var aqui: bool = WindowController.is_compact()
	AudioManager.en_compania(Preferencias.volumen if aqui else -1.0)
	for s in SONIDOS:
		var v: float = Preferencias.mezcla.get(s, 0.0) if aqui else 0.0
		if v > 0.0 and not _voces.has(s):
			var p := AudioStreamPlayer.new()
			p.bus = AudioManager.AMBIENT_BUS
			p.stream = AudioManager.get_loop_stream(s)
			add_child(p)
			_voces[s] = p
		if _voces.has(s):
			_voces[s].volume_linear = v
			if _voces[s].playing != (v > 0.0):
				_voces[s].playing = v > 0.0
