extends PanelContainer
## El árbol de estudios. A la izquierda, las cinco ramas; en medio, el mapa de la que se
## mira, de nivel en nivel; a la derecha, la ficha del estudio elegido.

const PANEL_NAME: StringName = &"research"
const LADO: float = 108.0           ## medallón
const ANCHO_NODO: float = 186.0
const CARRIL: float = 252.0
const FICHA: float = 400.0

## Cada rama: qué estaciones junta y dónde va cada estudio (columna, fila).
const RAMAS: Array = [
	{"nombre": "Alquimia", "icono": "pocion_curacion_mayor", "de": [1], "sitio": {
		&"research_alquimia_basica": Vector2(0, 0), &"res_explotar_bosque": Vector2(0, 1),
		&"res_alquimia_avanzada": Vector2(1, 0), &"res_destilacion": Vector2(1, 1),
		&"res_alquimia_abisal": Vector2(2, 0.5), &"res_sintesis_elemental": Vector2(2, 1.5),
		&"res_transmutacion_suprema": Vector2(3, 1)}},
	{"nombre": "Forja", "icono": "lingote_hierro", "de": [2], "sitio": {
		&"res_mineria_arcana": Vector2(0, 1), &"res_forja_mistica": Vector2(1, 0),
		&"research_metalurgia_basica": Vector2(1, 1), &"res_extraccion_hierro": Vector2(1, 2),
		&"res_mineria_avanzada": Vector2(2, 1), &"res_temple_estelar": Vector2(3, 1),
		&"res_metalurgia_legendaria": Vector2(4, 0), &"res_forja_celestial": Vector2(4, 1),
		&"res_mineria_legendaria": Vector2(4, 2), &"res_aleaciones_prohibidas": Vector2(5, 1)}},
	{"nombre": "Encantos", "icono": "daga_encantada", "de": [3, 4], "sitio": {
		&"res_telar_magico": Vector2(0, 0), &"res_escritura_arcana": Vector2(0, 1),
		&"res_encantamiento_basico": Vector2(0, 2), &"research_encantamiento_avanzado": Vector2(0, 3),
		&"res_encantamiento_maestro": Vector2(1, 1), &"res_filamentos_arcanos": Vector2(1, 2),
		&"res_gemologia_avanzada": Vector2(1, 3), &"res_encantamiento_legendario": Vector2(2, 1),
		&"res_corona_runica": Vector2(2, 3)}},
	{"nombre": "Bestias", "icono": "pluma_grifo", "de": [5], "sitio": {
		&"res_curtido_bestias": Vector2(0, 0.5), &"res_doma_ancestral": Vector2(1, 0),
		&"res_esencias_bestiales": Vector2(1, 1), &"res_invocacion_basica": Vector2(1, 2),
		&"res_zoologia_arcana": Vector2(1, 3), &"res_circulo_invocacion": Vector2(2, 0),
		&"res_invocacion_primigenia": Vector2(2, 1), &"res_invocacion_avanzada": Vector2(2, 2),
		&"res_aelodynamic_familiares": Vector2(2, 3)}},
	{"nombre": "Astros", "icono": "polvo_estrella", "de": [7], "sitio": {
		&"res_astrologia": Vector2(0, 0), &"res_observatorio": Vector2(0, 1),
		&"res_cartografia_astral": Vector2(1, 0), &"res_constelaciones_mayores": Vector2(2, 0),
		&"res_astronomia_suprema": Vector2(3, 0)}},
]

var _rama: int = 0
var _elegido: ResearchData = null
var _de_estacion: bool = false      ## se abrió pulsando una estación: manda su rama
var _nodos: Dictionary = {}         ## id -> medallón
var _barras: Array[ProgressBar] = []
var _t: float = 0.0

var _total: ProgressBar
var _cuenta: Label
var _ahora: Button
var _carril: VBoxContainer
var _mapa: Control
var _ficha: VBoxContainer


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 24.0, 18.0))
	var v := VBoxContainer.new()
	v.add_theme_constant_override(&"separation", 14)
	add_child(v)
	var cab := HBoxContainer.new()
	cab.add_theme_constant_override(&"separation", 16)
	v.add_child(cab)
	cab.add_child(IslaPanel._rotulo("Estudios"))
	_total = _barra(UIPalette.GOLD)
	_total.custom_minimum_size = Vector2(260, 15)
	_total.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	cab.add_child(_total)
	_cuenta = IslaPanel._rotulo("")
	_cuenta.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
	_cuenta.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cab.add_child(_cuenta)
	_ahora = IslaPanel._boton("", func(): _ir_a(_ahora.get_meta(&"r")))
	cab.add_child(_ahora)
	cab.add_child(IslaPanel._boton("×", UIManager.close_active))

	var fila := HBoxContainer.new()
	fila.size_flags_vertical = Control.SIZE_EXPAND_FILL
	fila.add_theme_constant_override(&"separation", 18)
	v.add_child(fila)
	_carril = VBoxContainer.new()
	_carril.custom_minimum_size.x = CARRIL
	_carril.add_theme_constant_override(&"separation", 10)
	fila.add_child(_carril)
	_mapa = Control.new()
	_mapa.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_mapa.clip_contents = true
	_mapa.draw.connect(_pintar_mapa)
	_mapa.resized.connect(_colocar)
	fila.add_child(_mapa)
	var caja := IslaPanel._caja(UIPalette.borde(0.5))
	caja.custom_minimum_size.x = FICHA
	fila.add_child(caja)
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	caja.add_child(s)
	_ficha = VBoxContainer.new()
	_ficha.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ficha.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_ficha.add_theme_constant_override(&"separation", 10)
	s.add_child(_ficha)

	ResearchManager.station_clicked.connect(func(e):
		_de_estacion = e.station_type != GameEnums.StationType.ARCANE_LIBRARY
		if _de_estacion:
			_rama = _rama_de(e.station_type)
		if visible:
			_abrir()
		else:
			UIManager.open(PANEL_NAME))
	ResearchManager.research_started.connect(func(_r): _refrescar())
	ResearchManager.research_completed.connect(func(_r): _refrescar())
	ResearchManager.research_progress.connect(func(_r, p: float):
		for b in _barras:
			if is_instance_valid(b):
				b.value = p)
	InventoryManager.item_changed.connect(func(_i, _n): _pronto())
	InventoryManager.coins_changed.connect(func(_n): _pronto())
	visibility_changed.connect(func():
		set_process(is_visible_in_tree())
		if visible:
			_abrir())
	set_process(false)


## Lo que se está estudiando late; lo que ya se puede pagar, también, más despacio.
func _process(delta: float) -> void:
	_t += delta
	if _sucio:
		_refrescar()
	for id in _nodos:
		var m: Control = _nodos[id]
		if m.get_meta(&"late"):
			m.modulate = Color.WHITE.lerp(Color(1.35, 1.28, 1.15), 0.5 + 0.5 * sin(_t * 3.0))


var _sucio: bool = false


func _pronto() -> void:
	_sucio = true


# ── qué hay ─────────────────────────────────────────────────────────────

static func estudios() -> Array:
	return ResearchManager._all_research.filter(func(r):
		return r != null and (r.recipe_to_unlock != null or r.buildable_to_unlock != null))


static func _rama_de(estacion: int) -> int:
	for i in RAMAS.size():
		if estacion in RAMAS[i].de:
			return i
	return 0


static func estado(r: ResearchData) -> StringName:
	if ResearchManager.is_completed(r):
		return &"hecha"
	if ResearchManager.get_active() == r:
		return &"estudio"
	return &"lista" if ResearchManager._prereqs_met(r) else &"off"


static func _a_mano(r: ResearchData) -> bool:
	return estado(r) == &"lista" and ResearchManager.can_afford(r)


## Lo que conviene estudiar ahora: lo que ya se puede pagar y, si no, lo más barato.
static func siguiente(entre: Array) -> ResearchData:
	var l: Array = entre.filter(func(r): return estado(r) == &"lista")
	l.sort_custom(func(a, b):
		return a.coin_cost < b.coin_cost if _a_mano(a) == _a_mano(b) else _a_mano(a))
	return null if l.is_empty() else l[0]


## Lo que enseña: [{nombre, icono, que}].
static func ensena(r: ResearchData) -> Array:
	var out: Array = []
	for rec in [r.recipe_to_unlock] + Array(r.extra_recipes_to_unlock):
		if rec != null and rec.output_item != null:
			out.append({"nombre": rec.output_item.display_name, "icono": rec.output_item.icon, "que": "Receta"})
	if r.buildable_to_unlock != null:
		out.append({"nombre": r.buildable_to_unlock.display_name, "icono": r.buildable_to_unlock.icon, "que": "Para construir"})
	return out


## Primer cuadro si el dibujo es una tira.
static func _cuadro(t: Texture2D) -> Texture2D:
	if t == null or t.get_width() <= t.get_height() * 1.5:
		return t
	var a := AtlasTexture.new()
	a.atlas = t
	a.region = Rect2(0, 0, t.get_height(), t.get_height())
	return a


func _barra(c: Color) -> ProgressBar:
	var b := ProgressBar.new()
	b.max_value = 1.0
	b.step = 0.001
	b.show_percentage = false
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIPalette.tinta_barra(b, c)
	return b


# ── montar ──────────────────────────────────────────────────────────────

func _abrir() -> void:
	var todos: Array = estudios()
	var activo: ResearchData = ResearchManager.get_active()
	if _de_estacion:
		var suyos: Array = todos.filter(func(r): return _rama_de(r.required_station_type) == _rama)
		_elegido = activo if activo in suyos else siguiente(suyos)
		if _elegido == null:
			_elegido = suyos[0]
	else:
		_elegido = activo if activo != null else siguiente(todos)
		if TutorialManager.current_step == TutorialManager.Step.RESEARCH and TutorialManager.en_guia():
			_elegido = ResearchManager._find_by_id(TutorialManager.PRIMER_ESTUDIO)
		if _elegido == null:
			_elegido = todos[0]
	_de_estacion = false
	_ir_a(_elegido)


func _ir_a(r: ResearchData) -> void:
	_elegido = r
	_rama = _rama_de(r.required_station_type)
	_refrescar()


func _refrescar() -> void:
	_sucio = false
	if not visible or _elegido == null:
		return
	_barras.clear()
	_cabecera()
	_ramas()
	_montar_mapa()
	_montar_ficha()


static func _vaciar(n: Node) -> void:
	for c in n.get_children():
		n.remove_child(c)
		c.queue_free()


func _cabecera() -> void:
	var todos: Array = estudios()
	var hechos: int = todos.filter(ResearchManager.is_completed).size()
	_total.value = float(hechos) / todos.size()
	_cuenta.text = "%d de %d" % [hechos, todos.size()]
	var a: ResearchData = ResearchManager.get_active()
	var r: ResearchData = a if a != null else siguiente(todos)
	_ahora.visible = r != null and r != _elegido
	if r != null:
		_ahora.set_meta(&"r", r)
		_ahora.text = ("Estudiando: %s" if a != null else "Te conviene: %s") % r.display_name


func _ramas() -> void:
	_vaciar(_carril)
	for i in RAMAS.size():
		var suyos: Array = estudios().filter(func(r): return _rama_de(r.required_station_type) == i)
		var b := IslaPanel._boton("", _elegir_rama.bind(i))
		b.custom_minimum_size = Vector2(CARRIL, 96)
		if i == _rama:
			for e in [&"normal", &"hover", &"pressed"]:
				b.add_theme_stylebox_override(e, UIPalette.marco("seg_pressed"))
		var f := HBoxContainer.new()
		f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 12)
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		f.add_theme_constant_override(&"separation", 12)
		b.add_child(f)
		f.add_child(MesaMezcla._icono((load("res://data/items/%s.tres" % RAMAS[i].icono) as ItemData).icon, 54))
		var v := VBoxContainer.new()
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		f.add_child(v)
		var n := IslaPanel._rotulo(RAMAS[i].nombre)
		n.add_theme_color_override(&"font_color", UIPalette.GOLD if i == _rama else UIPalette.TEXT)
		v.add_child(n)
		var hechos: int = suyos.filter(ResearchManager.is_completed).size()
		var barra := _barra(UIPalette.OK)
		barra.custom_minimum_size.y = 12
		barra.value = float(hechos) / suyos.size()
		v.add_child(barra)
		b.tooltip_text = "%d de %d" % [hechos, suyos.size()]
		if suyos.any(_a_mano):
			f.add_child(_punto())
			b.tooltip_text += "\nAquí hay algo que ya puedes estudiar"
		_carril.add_child(b)
	var hueco := Control.new()
	hueco.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_carril.add_child(hueco)
	for l in [["hecha", "Aprendido"], ["estudio", "Estudiando"], ["lista", "Se puede estudiar"], ["off", "Aún no"]]:
		var f := HBoxContainer.new()
		f.add_theme_constant_override(&"separation", 8)
		f.add_child(MesaMezcla._icono(_medalla(l[0]), 30))
		var t := MesaMezcla._texto(l[1], UIPalette.TEXT_DIM)
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		f.add_child(t)
		_carril.add_child(f)


func _punto() -> Control:
	var p := ColorRect.new()
	p.color = UIPalette.GOLD
	p.custom_minimum_size = Vector2(12, 12)
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


func _elegir_rama(i: int) -> void:
	var suyos: Array = estudios().filter(func(r): return _rama_de(r.required_station_type) == i)
	var r: ResearchData = ResearchManager.get_active()
	if r not in suyos:
		r = siguiente(suyos)
	if r == null:
		r = suyos[0]
	_ir_a(r)


static func _medalla(e: String) -> Texture2D:
	return load("res://art/sprites/ui/pixel/medalla_%s.png" % e)


# ── el mapa ─────────────────────────────────────────────────────────────

func _montar_mapa() -> void:
	_vaciar(_mapa)
	_nodos.clear()
	for r in estudios():
		if RAMAS[_rama].sitio.has(r.id):
			_nodos[r.id] = _nodo(r)
			_mapa.add_child(_nodos[r.id])
	_colocar()


func _nodo(r: ResearchData) -> Button:
	var e: StringName = estado(r)
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.flat = true
	b.size = Vector2(ANCHO_NODO, LADO + 60)
	for s in [&"normal", &"hover", &"pressed", &"disabled"]:
		b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	b.set_meta(&"r", r)
	b.set_meta(&"late", e == &"estudio" or _a_mano(r) and ResearchManager.get_active() == null)
	b.pressed.connect(_ir_a.bind(r))
	if r != _elegido:
		b.add_to_group("foco_%s" % r.id)
	var m := MesaMezcla._icono(_medalla(e), int(LADO))
	m.position.x = (ANCHO_NODO - LADO) * 0.5
	m.size = Vector2(LADO, LADO)
	b.add_child(m)
	var que: Array = ensena(r)
	var i := MesaMezcla._icono(_cuadro(que[0].icono), 60)
	i.position = Vector2(ANCHO_NODO * 0.5 - 30, LADO * 0.5 - 30)
	i.size = Vector2(60, 60)
	if e == &"off":
		i.material = MesaMezcla._silueta()
	b.add_child(i)
	if e == &"hecha" or e == &"off":
		var g := MesaMezcla._icono(Guia._glifo("hecho" if e == &"hecha" else "candado"), 36)
		g.position = Vector2(ANCHO_NODO * 0.5 + 21, LADO - 36)
		g.size = Vector2(36, 36)
		b.add_child(g)
	if e == &"estudio":
		var p := _barra(UIPalette.ARCANE)
		p.position = Vector2((ANCHO_NODO - 78) * 0.5, LADO - 15)
		p.size = Vector2(78, 15)
		p.value = ResearchManager.get_active_progress_percent()
		_barras.append(p)
		b.add_child(p)
	var l := MesaMezcla._texto(r.display_name, UIPalette.GOLD if r == _elegido \
			else UIPalette.TEXT_OFF.lerp(UIPalette.TEXT_DIM, 0.4) if e == &"off" else UIPalette.TEXT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_constant_override(&"line_spacing", -2)
	l.position = Vector2(0, LADO + 4)
	l.size = Vector2(ANCHO_NODO, 54)
	b.add_child(l)
	return b


func _columnas() -> int:
	return 1 + int(RAMAS[_rama].sitio.values().map(func(p): return p.x).max())


## Centro del medallón de un estudio.
func _centro(id: StringName) -> Vector2:
	var sitio: Dictionary = RAMAS[_rama].sitio
	var filas: float = 1.0 + sitio.values().map(func(p): return p.y).max()
	var p: Vector2 = sitio[id]
	var alto: float = minf((_mapa.size.y - 60.0) / filas, 230.0)
	var arriba: float = 60.0 + (_mapa.size.y - 60.0 - alto * filas) * 0.5
	return Vector2((p.x + 0.5) * _mapa.size.x / _columnas(), arriba + p.y * alto + (alto - 60.0) * 0.5).snapped(Vector2(3, 3))


func _colocar() -> void:
	for id in _nodos:
		_nodos[id].position = _centro(id) - Vector2(ANCHO_NODO * 0.5, LADO * 0.5)
	_mapa.queue_redraw()


func _pintar_mapa() -> void:
	var t: Vector2 = _mapa.size
	_mapa.draw_rect(Rect2(Vector2.ZERO, t), UIPalette.INK)
	# Una franja por nivel, con su nombre arriba.
	var ancho: float = t.x / _columnas()
	var nivel: Dictionary = {}
	for id in _nodos:
		nivel[int(RAMAS[_rama].sitio[id].x)] = _nodos[id].get_meta(&"r").tier
	var c: int = 0
	while c < _columnas():
		var fin: int = c + 1
		while nivel.get(fin, -1) == nivel[c]:
			fin += 1
		var abierto: bool = nivel[c] == 1 or estudios().any(func(r): return r.tier == nivel[c] - 1 and ResearchManager.is_completed(r))
		var zona := Rect2(c * ancho, 0, (fin - c) * ancho, t.y).grow_side(SIDE_LEFT, -3).grow_side(SIDE_RIGHT, -3)
		_mapa.draw_rect(zona, Color(UIPalette.SURFACE, 0.5 if abierto else 0.2))
		_mapa.draw_rect(Rect2(zona.position, Vector2(zona.size.x, 42)), Color(UIPalette.SURFACE, 0.9 if abierto else 0.4))
		var txt: String = "Nivel %d" % nivel[c]
		var w: float = UIPalette.PIXEL.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		_mapa.draw_string(UIPalette.PIXEL, Vector2(snappedf(zona.get_center().x - w * 0.5, 3), 30), txt,
				HORIZONTAL_ALIGNMENT_LEFT, -1, 30, UIPalette.GOLD_DIM if abierto else UIPalette.TEXT_OFF)
		c = fin
	# Cielo: cada rama tiene sus estrellas.
	var azar := RandomNumberGenerator.new()
	azar.seed = 71 + _rama
	for k in 130:
		var p := Vector2(azar.randf() * t.x, 48 + azar.randf() * (t.y - 48)).snapped(Vector2(3, 3))
		var luz := Color(UIPalette.ARCANE.lerp(UIPalette.GOLD, float(k % 5 == 0)), azar.randf_range(0.2, 0.6))
		_mapa.draw_rect(Rect2(p, Vector2(3, 3)), luz)
		if k % 13 == 0:                           # unas pocas, de cuatro puntas
			_mapa.draw_rect(Rect2(p - Vector2(3, 0), Vector2(9, 3)), Color(luz, 0.5))
			_mapa.draw_rect(Rect2(p - Vector2(0, 3), Vector2(3, 9)), Color(luz, 0.5))
	# Primero lo pendiente: que lo conseguido quede por encima.
	for hecho in [false, true]:
		for id in _nodos:
			for pre in _nodos[id].get_meta(&"r").prerequisites:
				if _nodos.has(pre.id) and ResearchManager.is_completed(pre) == hecho:
					_hilo(_centro(pre.id), _centro(id), UIPalette.GOLD if hecho else Color("5a4a7c"))
	if _nodos.has(_elegido.id):
		var o: Vector2 = _centro(_elegido.id)
		for k in 4:                               # cuatro escuadras alrededor del elegido
			var s := Vector2(1 if k % 2 else -1, 1 if k > 1 else -1)
			var e: Vector2 = o + s * 60.0
			for tam in [Vector2(21, 6), Vector2(6, 21)]:
				_mapa.draw_rect(Rect2(e - Vector2(tam.x if s.x > 0 else 0.0, tam.y if s.y > 0 else 0.0), tam), UIPalette.GOLD)


## Hilo a escuadra, de un punto con contorno.
func _hilo(a: Vector2, b: Vector2, c: Color) -> void:
	var p: Array = [a + Vector2(0, LADO * 0.5 + 60.0), b - Vector2(0, LADO * 0.5)]   # misma columna: bajo el nombre
	if absf(a.x - b.x) > 6.0:
		a.x += LADO * 0.5
		b.x -= LADO * 0.5
		var medio: float = snappedf(b.x - 0.5 * (_mapa.size.x / _columnas() - LADO), 3.0)
		p = [a, Vector2(medio, a.y), Vector2(medio, b.y), b]
	for grosor in [[9.0, UIPalette.INK], [3.0, c]]:
		for i in p.size() - 1:
			_mapa.draw_rect(Rect2(p[i], Vector2.ZERO).expand(p[i + 1]).grow(grosor[0] * 0.5), grosor[1])


# ── la ficha ────────────────────────────────────────────────────────────

func _texto(t: String, c: Color, cuerpo: int = 22) -> Label:
	var l := MesaMezcla._texto(t, c)
	l.add_theme_font_size_override(&"font_size", cuerpo)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


func _linea(icono: Texture2D, t: String, c: Color, bajo: String = "") -> HBoxContainer:
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 12)
	f.add_child(MesaMezcla._icono(_cuadro(icono), 42))
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override(&"separation", -2)
	v.add_child(_texto(t, c))
	if bajo != "":
		v.add_child(_texto(bajo, UIPalette.TEXT_DIM, 18))
	f.add_child(v)
	return f


func _montar_ficha() -> void:
	_vaciar(_ficha)
	var r: ResearchData = _elegido
	var e: StringName = estado(r)
	var que: Array = ensena(r)
	var nombre := _texto(r.display_name, UIPalette.GOLD, 30)
	nombre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_ficha.add_child(nombre)
	var d := _texto(r.description, UIPalette.TEXT_DIM)
	d.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_ficha.add_child(d)

	_ficha.add_child(IslaPanel._rotulo("Aprendes"))
	for q in que:
		_ficha.add_child(_linea(q.icono, q.nombre, UIPalette.TEXT, q.que))

	if e == &"off":
		_ficha.add_child(IslaPanel._rotulo("Antes"))
		for pre in r.prerequisites:
			var hecho: bool = ResearchManager.is_completed(pre)
			var b := IslaPanel._boton(pre.display_name, _ir_a.bind(pre))
			b.icon = Guia._glifo("hecho" if hecho else "casilla")
			b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			b.tooltip_text = "Clic: ver ese estudio"
			_ficha.add_child(b)
		if not ResearchManager.is_tier_gate_met(r):
			_ficha.add_child(_linea(Guia._glifo("casilla"), "Aprende algo de nivel %d" % (r.tier - 1), UIPalette.TEXT))

	if e == &"off" or e == &"lista":
		_ficha.add_child(IslaPanel._rotulo("Cuesta"))
		var tengo: int = InventoryManager.arcane_coins
		_ficha.add_child(_linea(load("res://art/sprites/ui/res_coin.png"), "%s monedas" % NumFormat.short(r.coin_cost),
				UIPalette.OK if tengo >= r.coin_cost else UIPalette.BAD,
				"" if tengo >= r.coin_cost else "Te faltan %s" % NumFormat.short(r.coin_cost - tengo)))
		for q in ResearchManager.get_required_items_for(r):
			if q.item != null:
				_ficha.add_child(_linea(q.item.icon, "%s  %d/%d" % [q.item.display_name, mini(q.have, q.qty), q.qty],
						UIPalette.OK if q.ok else UIPalette.BAD,
						"" if q.ok or e == &"off" else Guia.plan(q.item, q.qty).texto))

	var hueco := Control.new()
	hueco.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_ficha.add_child(hueco)
	match e:
		&"hecha":
			_ficha.add_child(_linea(Guia._glifo("hecho"), "Ya lo sabes", UIPalette.OK))
		&"estudio":
			var p := _barra(UIPalette.ARCANE)
			p.custom_minimum_size.y = 24
			p.value = ResearchManager.get_active_progress_percent()
			_barras.append(p)
			_ficha.add_child(_texto("La Aprendiz está en ello", UIPalette.ARCANE))
			_ficha.add_child(p)
		&"lista":
			var otro: ResearchData = ResearchManager.get_active()
			var sin_sitio: bool = WorkstationManager.get_by_type(GameEnums.StationType.ARCANE_LIBRARY).is_empty()
			if otro != null:
				_ficha.add_child(_texto("Se estudia de uno en uno: ahora, %s." % otro.display_name, UIPalette.TEXT_DIM, 20))
			elif sin_sitio:
				_ficha.add_child(_texto("Hace falta una Biblioteca para estudiar.", UIPalette.WARN, 20))
			var b := IslaPanel._boton("Estudiar · %d s" % int(r.research_time), func(): ResearchManager.start_research(r))
			b.custom_minimum_size.y = 66
			b.disabled = otro != null or not ResearchManager.can_afford(r)
			b.add_to_group("foco_%s" % r.id)
			_ficha.add_child(b)
