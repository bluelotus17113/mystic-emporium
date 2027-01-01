extends PanelContainer
## El panel de cualquier estación. Arriba, la estación trabajando y su cola; en medio, todas
## sus recetas en rejilla; abajo, la elegida y el botón de fabricar. Nada cambia de sitio
## al empezar o acabar algo.

const PANEL_NAME: StringName = &"workstation"
const COLUMNAS: int = 7
const CELDA := Vector2(93, 75)
const TINTAS: Dictionary = {
	GameEnums.StationType.CAULDRON: Color("8fe07a"), GameEnums.StationType.MYSTIC_FORGE: Color("ff9a4a"),
	GameEnums.StationType.ENCHANTING_TABLE: Color("c89bff"), GameEnums.StationType.SCRIBE_DESK: Color("7cc0ff"),
	GameEnums.StationType.SUMMONING_CIRCLE: Color("ff7a9a"), GameEnums.StationType.ASTRO_OBSERVATORY: Color("f6d47a"),
}
const NOMBRES: Dictionary = {
	GameEnums.StationType.CAULDRON: "Caldero alquímico", GameEnums.StationType.MYSTIC_FORGE: "Forja mística",
	GameEnums.StationType.ENCHANTING_TABLE: "Mesa de encantar", GameEnums.StationType.SCRIBE_DESK: "Escritorio",
	GameEnums.StationType.SUMMONING_CIRCLE: "Círculo de invocar", GameEnums.StationType.ASTRO_OBSERVATORY: "Observatorio",
}

var active_station: Workstation = null
var _elegida: RecipeData = null
var _recordada: Dictionary = {}   ## tipo de estación -> la última elegida
var _grupos: Array = []           ## [recetas que espera alguien], [posibles], [las demás]
var _celdas: Dictionary = {}      ## receta -> su celda
var _sucio: bool = false
var _acum: float = 0.0

var _titulo: Label
var _nivel: HBoxContainer
var _mejorar: Button
var _viva: EstacionViva
var _lado: VBoxContainer
var _que: Label
var _cuanto: Label
var _barra: ProgressBar
var _cola: GridContainer
var _toque: ToqueMagico
var _pest_recetas: Button
var _pest_mesa: Button
var _sola: Button
var _rejilla: GridContainer
var _vacio: Label
var _mesa: MesaMezcla
var _ficha: PanelContainer
var _f_icono: TextureRect
var _f_nombre: Label
var _f_datos: Label
var _f_para: Label
var _f_piezas: HBoxContainer
var _f_hacer: Button
var _f_varias: Button
var _consejo: Label


func _ready() -> void:
	_montar()
	UIManager.register_panel(PANEL_NAME, self)
	WorkstationManager.workstation_clicked.connect(_on_workstation_clicked)
	InventoryManager.item_changed.connect(func(_i, _n): _sucio = true)
	InventoryManager.coins_changed.connect(func(_n): _sucio = true)
	visibility_changed.connect(func():
		if not visible:
			_toque.soltar())


## ── Montaje ────────────────────────────────────────────────────────────

func _montar() -> void:
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 27.0, 21.0))
	var v := _caja_v(self, 9)

	var cab := _caja_h(v, 12)
	_titulo = IslaPanel._rotulo("")
	cab.add_child(_titulo)
	_nivel = _caja_h(cab, 3)
	_nivel.alignment = BoxContainer.ALIGNMENT_BEGIN
	_nivel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_nivel.mouse_filter = Control.MOUSE_FILTER_PASS
	for i in Workstation.MAX_LEVEL:
		var p := ColorRect.new()
		p.custom_minimum_size = Vector2(12, 15)
		p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_nivel.add_child(p)
	_mejorar = IslaPanel._boton("", func():
		if active_station.try_upgrade():
			_al_cambiar())
	cab.add_child(_mejorar)
	cab.add_child(IslaPanel._boton("×", UIManager.close_active))

	var escena := _caja_h(v, 15)
	escena.custom_minimum_size.y = 180
	_viva = EstacionViva.new()
	_viva.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	escena.add_child(_viva)
	_lado = _caja_v(escena, 6)
	_lado.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var arriba := _caja_h(_lado, 9)
	_que = _letra(arriba, 24, UIPalette.TEXT)
	_que.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_que.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_cuanto = _letra(arriba, 24, UIPalette.TEXT_DIM)
	_barra = ProgressBar.new()
	_barra.custom_minimum_size.y = 15
	_barra.show_percentage = false
	_barra.max_value = 1.0
	_barra.step = 0.001
	_lado.add_child(_barra)
	_cola = GridContainer.new()
	_cola.columns = Workstation.MAX_QUEUE
	_cola.add_theme_constant_override(&"h_separation", 3)
	_lado.add_child(_cola)
	for i in Workstation.MAX_QUEUE:
		var h := _hueco(Vector2(38, 38), 32)
		h.pressed.connect(_quitar_de_cola.bind(i))
		_cola.add_child(h)
	_toque = ToqueMagico.new()
	_toque.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_toque.alignment = BoxContainer.ALIGNMENT_END
	_lado.add_child(_toque)
	# El gesto necesita todo el ancho: mientras dura, lo demás se aparta.
	_toque.jugando.connect(func(si: bool):
		_viva.visible = not si
		for c in [arriba, _barra, _cola]:
			c.visible = not si)

	var pest := _caja_h(v, 6)
	_pest_recetas = _pestana("Recetas", pest, func(): _ver_mesa(false))
	_pest_mesa = _pestana("", pest, func(): _ver_mesa(true))
	var aire := Control.new()
	aire.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	aire.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pest.add_child(aire)
	_sola = IslaPanel._boton("", func():
		active_station.set_auto_craft(not active_station.auto_craft_enabled)
		_ver_sola())
	_sola.tooltip_text = "Si trabaja sola, fabrica lo que haga falta sin que se lo pidas"
	pest.add_child(_sola)

	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	var dentro := _caja_v(s, 0)
	dentro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_rejilla = GridContainer.new()
	_rejilla.columns = COLUMNAS
	_rejilla.add_theme_constant_override(&"h_separation", 3)
	_rejilla.add_theme_constant_override(&"v_separation", 3)
	dentro.add_child(_rejilla)
	_vacio = MesaMezcla._texto("Aún no sabes ninguna receta de aquí. Prueba a descubrirlas mezclando.", UIPalette.TEXT_DIM)
	dentro.add_child(_vacio)
	_mesa = MesaMezcla.new()
	dentro.add_child(_mesa)
	_mesa.hide()

	_ficha = IslaPanel._caja(UIPalette.borde(0.5))
	v.add_child(_ficha)
	var f := _caja_h(_ficha, 15)
	_f_icono = MesaMezcla._icono(null, 96)
	f.add_child(_f_icono)
	var fv := _caja_v(f, 6)
	fv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var fa := _caja_h(fv, 9)
	_f_nombre = _letra(fa, 26, UIPalette.TEXT)
	_f_nombre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_f_nombre.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_f_datos = _letra(fa, 21, UIPalette.TEXT_DIM)
	_f_piezas = _caja_h(fv, 6)
	var fb := _caja_h(fv, 6)
	_f_para = _letra(fb, 21, UIPalette.GOLD)
	_f_para.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_f_para.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_f_varias = IslaPanel._boton("", func(): _on_craft_pressed(_elegida, _tanda(_elegida)))
	_f_varias.tooltip_text = "Encargar varias seguidas"
	fb.add_child(_f_varias)
	_f_hacer = IslaPanel._boton("Fabricar", _pulsar_hacer)
	_f_hacer.custom_minimum_size.x = 180
	fb.add_child(_f_hacer)

	_consejo = _letra(v, 20, UIPalette.TEXT_DIM)
	_consejo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER


func _caja_v(padre: Node, aire: int) -> VBoxContainer:
	var c := VBoxContainer.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_theme_constant_override(&"separation", aire)
	padre.add_child(c)
	return c


func _caja_h(padre: Node, aire: int) -> HBoxContainer:
	var c := HBoxContainer.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_theme_constant_override(&"separation", aire)
	padre.add_child(c)
	return c


func _letra(padre: Node, cuerpo: int, c: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override(&"font_size", cuerpo)
	l.add_theme_color_override(&"font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	padre.add_child(l)
	return l


func _pestana(t: String, padre: Node, al_pulsar: Callable) -> Button:
	var b := IslaPanel._boton(t, al_pulsar)
	padre.add_child(b)
	return b


## Un cuadro con un icono dentro.
func _hueco(medida: Vector2, icono: int) -> Button:
	var b := Button.new()
	b.custom_minimum_size = medida
	b.focus_mode = Control.FOCUS_NONE
	for e in [&"normal", &"hover", &"pressed", &"disabled"]:
		b.add_theme_stylebox_override(e, _marco_celda(UIPalette.borde(0.8 if e == &"hover" else 0.25), UIPalette.SURFACE_LO))
	var i := MesaMezcla._icono(null, icono)
	i.position = ((medida - Vector2(icono, icono)) * 0.5).floor()
	i.size = Vector2(icono, icono)
	b.add_child(i)
	return b


func _marco_celda(borde: Color, fondo: Color) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = fondo
	sb.border_color = borde
	sb.set_border_width_all(3)
	UIPalette.pixelar(sb)
	return sb


## ── La estación que se mira ─────────────────────────────────────────────

func _on_workstation_clicked(station: Workstation) -> void:
	if is_instance_valid(active_station) and active_station != station and active_station.craft_started.is_connected(_al_cambiar):
		for s in [active_station.craft_started, active_station.craft_completed, active_station.queue_changed, active_station.upgraded]:
			s.disconnect(_al_cambiar)
	active_station = station
	if not station.craft_started.is_connected(_al_cambiar):
		for s in [station.craft_started, station.craft_completed, station.queue_changed, station.upgraded]:
			s.connect(_al_cambiar)
	_viva.estacion = station
	_viva.tinta = TINTAS.get(station.station_type, UIPalette.ARCANE)
	_titulo.text = NOMBRES.get(station.station_type, "Estación")
	_titulo.add_theme_color_override(&"font_color", _viva.tinta)
	UIPalette.tinta_barra(_barra, _viva.tinta)
	_consejo.text = Amigos.consejo(station.station_type, Amigos.cerca(station, station.station_type))
	_sola.visible = IdleAutomationManager.ganada(&"craft")
	_ver_sola()
	_grupos = []
	_elegida = null
	_toque.mirar(station)
	_ver_mesa(false)
	# De una estación a otra se cambia en el sitio, sin cerrar y volver a abrir.
	if not UIManager.is_open(PANEL_NAME):
		UIManager.open(PANEL_NAME)


func _ver_sola() -> void:
	var si: bool = active_station.auto_craft_enabled
	_sola.text = "Sola: sí" if si else "Sola: no"
	_sola.add_theme_color_override(&"font_color", UIPalette.OK if si else UIPalette.TEXT_DIM)


func _ver_mesa(si: bool) -> void:
	_mesa.visible = si
	_rejilla.visible = not si
	_ficha.visible = not si
	for p in [[_pest_recetas, not si], [_pest_mesa, si]]:
		p[0].add_theme_color_override(&"font_color", UIPalette.GOLD if p[1] else UIPalette.TEXT_DIM)
	if si:
		_vacio.hide()
		_mesa.abrir(active_station)
	refrescar()


## Las señales de la estación traen cosas distintas, o ninguna.
func _al_cambiar(_a = null) -> void:
	if visible and is_instance_valid(active_station):
		refrescar()


func _process(delta: float) -> void:
	if not visible or not is_instance_valid(active_station):
		return
	_marcha()
	_acum += delta
	if _sucio and _acum > 0.25:
		refrescar()


## Lo que cambia en cada fotograma: qué hace y cuánto le queda.
func _marcha() -> void:
	var r: RecipeData = active_station._current_recipe
	if r == null:
		_que.text = "En reposo"
		_que.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
		_cuanto.text = ""
		_barra.value = 0.0
		return
	var total: float = active_station._total_craft_time()
	_que.text = r.display_name + ["", " · buena", " · perfecta"][active_station.calidad]
	_que.add_theme_color_override(&"font_color", [UIPalette.TEXT, UIPalette.OK, UIPalette.GOLD][active_station.calidad])
	_cuanto.text = "%d s" % ceili(maxf(0.0, total - active_station._craft_timer))
	_barra.value = clampf(active_station._craft_timer / maxf(total, 0.01), 0.0, 1.0)


func refrescar() -> void:
	_sucio = false
	_acum = 0.0
	var e: Workstation = active_station
	for i in Workstation.MAX_LEVEL:
		(_nivel.get_child(i) as ColorRect).color = _viva.tinta if i < e.current_level else UIPalette.SURFACE_HI
	_nivel.tooltip_text = "Nivel %d de %d. Cada nivel fabrica más deprisa." % [e.current_level, Workstation.MAX_LEVEL]
	_mejorar.visible = e.current_level < Workstation.MAX_LEVEL
	_mejorar.text = "Mejorar %s" % NumFormat.short(e.upgrade_cost)
	_mejorar.disabled = InventoryManager.arcane_coins < e.upgrade_cost
	_mejorar.tooltip_text = "Fabricará un %d%% más deprisa" % roundi((1.0 / Workstation.UPGRADE_TIME_REDUCTION - 1.0) * 100.0)
	for i in Workstation.MAX_QUEUE:
		var h: Button = _cola.get_child(i)
		var hay: bool = i < e._queue.size()
		h.disabled = not hay
		(h.get_child(0) as TextureRect).texture = e._queue[i].output_item.icon if hay else null
		h.tooltip_text = "%s\nClic para quitarla y recuperar los ingredientes" % e._queue[i].display_name if hay else ""
	_pest_mesa.text = "Descubrir (%d)" % RecipeManager.por_descubrir(e.station_type).size()
	if not _mesa.visible:
		_ver_recetas()


func _quitar_de_cola(i: int) -> void:
	if active_station.quitar_de_cola(i):
		AudioManager.play_named(&"ui_click")
	else:
		NotificationManager.post("No cabe en la bolsa lo que llevaba dentro", NotificationManager.Kind.INFO)


## ── Las recetas ─────────────────────────────────────────────────────────

func _ver_recetas() -> void:
	var recetas: Array[RecipeData] = active_station.get_filtered_recipes()
	_vacio.visible = recetas.is_empty()
	_ficha.visible = not recetas.is_empty()
	_ordenar(recetas)
	var orden: Array = _grupos.reduce(func(l, g): return l + g, [])
	if orden != _celdas.keys():
		for c in _rejilla.get_children():
			_rejilla.remove_child(c)
			c.queue_free()
		_celdas.clear()
		for r in orden:
			_celdas[r] = _celda(r)
			_rejilla.add_child(_celdas[r])
	if _elegida not in orden:
		var antes: RecipeData = _recordada.get(active_station.station_type)
		# Lo que espera un cliente y ya se puede hacer; si no, lo último que se hizo.
		_elegida = orden.filter(func(r): return r in _grupos[0] and _can_afford(r)).front() if orden.any(func(r): return r in _grupos[0] and _can_afford(r)) \
				else (antes if antes in orden else (orden[0] if not orden.is_empty() else null))
	for r in orden:
		_pintar_celda(r)
	if _elegida != null:
		_pintar_ficha()


func _ordenar(recipes: Array[RecipeData]) -> void:
	# Con el ratón en la lista nada cambia de sitio: se iba la receta de debajo del dedo.
	var cuantas: int = _grupos.reduce(func(n, g): return n + g.size(), 0)
	if cuantas > 0 and cuantas == recipes.size() and is_visible_in_tree() and _rejilla.get_global_rect().has_point(get_global_mouse_position()):
		return
	Demanda.olvidar()
	_grupos = [[], [], []]
	for r in recipes:
		_grupos[0 if Demanda.quien_espera(r.output_item) != "" else (1 if _can_afford(r) else 2)].append(r)
	_grupos[0] = _grupos[0].filter(_can_afford) + _grupos[0].filter(func(r): return not _can_afford(r))


func _celda(r: RecipeData) -> Button:
	var b := _hueco(CELDA, 64)
	(b.get_child(0) as TextureRect).texture = r.output_item.icon
	var n := IslaPanel._rotulo("")
	n.add_theme_color_override(&"font_outline_color", UIPalette.INK)
	n.add_theme_constant_override(&"outline_size", 9)
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	n.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	n.grow_vertical = Control.GROW_DIRECTION_BEGIN
	n.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 6)
	b.add_child(n)
	b.gui_input.connect(func(e: InputEvent):   # con dos clics, se hace
		if e is InputEventMouseButton and e.double_click and e.button_index == MOUSE_BUTTON_LEFT:
			_on_craft_pressed(r))
	b.pressed.connect(func():
		AudioManager.play_named(&"ui_click")
		_elegida = r
		_recordada[active_station.station_type] = r
		refrescar())
	return b


## Cuántas salen con lo que hay en la bolsa.
func _alcanza(r: RecipeData) -> int:
	return r.get_ingredient_pairs().reduce(func(n, p): return mini(n, InventoryManager.get_item_count(p.item) / p.qty), 99)


func _pintar_celda(r: RecipeData) -> void:
	var b: Button = _celdas[r]
	var n: int = _alcanza(r)
	var quien: String = Demanda.quien_espera(r.output_item)
	(b.get_child(0) as CanvasItem).modulate = Color.WHITE if n > 0 else Color(0.62, 0.56, 0.74, 0.55)
	(b.get_child(1) as Label).text = "" if n == 0 else ("99+" if n >= 99 else str(n))
	(b.get_child(1) as Label).add_theme_color_override(&"font_color", UIPalette.TEXT)
	b.tooltip_text = r.display_name + ("\nLa espera %s" % quien if quien != "" else "") + ("\nFalta algo para hacerla" if n == 0 else "")
	var borde: Color = UIPalette.GOLD if quien != "" else UIPalette.borde(0.35 if n > 0 else 0.15)
	var fondo: Color = UIPalette.SURFACE if n > 0 else UIPalette.SURFACE_LO
	if r == _elegida:
		borde = _viva.tinta
		fondo = UIPalette.SURFACE_HI
	for e in [&"normal", &"hover", &"pressed"]:
		b.add_theme_stylebox_override(e, _marco_celda(borde if e != &"hover" or r == _elegida or quien != "" else UIPalette.LINE, fondo))
	# El tutorial señala la receta y, una vez elegida, el botón.
	var clave := "foco_%s" % r.id
	if r == _elegida and b.is_in_group(clave):
		b.remove_from_group(clave)
	elif r != _elegida and not b.is_in_group(clave):
		b.add_to_group(clave)


## ── La elegida ──────────────────────────────────────────────────────────

var _falta: ItemData = null   ## lo primero que le falta a la elegida


func _pintar_ficha() -> void:
	var r: RecipeData = _elegida
	_f_icono.texture = r.output_item.icon
	_f_nombre.text = r.display_name + (" ×%d" % r.output_quantity if r.output_quantity > 1 else "")
	_f_datos.text = "%d s · vale %s" % [ceili(active_station.tiempo_de(r)), NumFormat.short(r.output_item.base_value * r.output_quantity)]
	var quien: String = Demanda.quien_espera(r.output_item)
	_f_para.text = "La espera %s" % quien if quien != "" else ""
	for c in _f_piezas.get_children():
		_f_piezas.remove_child(c)
		c.queue_free()
	_falta = null
	for p in r.get_ingredient_pairs():
		var hay: int = InventoryManager.get_item_count(p.item)
		var bien: bool = hay >= p.qty
		if not bien and _falta == null:
			_falta = p.item
		_f_piezas.add_child(MesaMezcla._icono(p.item.icon, 40))
		var l := _letra(_f_piezas, 22, UIPalette.OK if bien else UIPalette.WARN)
		l.text = "%s/%d" % [NumFormat.short(hay), p.qty]
		l.mouse_filter = Control.MOUSE_FILTER_PASS
		l.tooltip_text = p.item.display_name
	var llena: bool = active_station.get_queue_size() >= Workstation.MAX_QUEUE
	_f_hacer.text = "Cola llena" if llena and _falta == null else ("Fabricar" if _falta == null else "Conseguir")
	_f_hacer.disabled = llena and _falta == null
	_f_hacer.add_theme_color_override(&"font_color", _viva.tinta if _falta == null else UIPalette.WARN)
	_f_hacer.tooltip_text = "" if _falta == null else "Falta %s" % _falta.display_name
	if _falta != null and quien == "":
		_f_para.text = "Falta %s" % _falta.display_name
	_f_para.add_theme_color_override(&"font_color", UIPalette.GOLD if quien != "" else UIPalette.WARN)
	var n: int = _tanda(r)
	_f_varias.visible = n > 1
	_f_varias.text = "×%d" % n
	for g in _f_hacer.get_groups():
		if String(g).begins_with("foco_"):
			_f_hacer.remove_from_group(g)
	_f_hacer.add_to_group("foco_%s" % r.id)


## Fabricar, o ir a donde se consigue lo que falta.
func _pulsar_hacer() -> void:
	if _falta == null:
		_on_craft_pressed(_elegida)
		return
	var hace_falta: int = 1
	for p in _elegida.get_ingredient_pairs():
		if p.item == _falta:
			hace_falta = p.qty
	var aqui: Array = _celdas.keys().filter(func(r): return r.output_item == _falta)
	if not aqui.is_empty():   # se hace en esta misma estación: a su receta
		_elegida = aqui[0]
		refrescar()
		return
	var plan: Dictionary = Guia.plan(_falta, hace_falta)
	NotificationManager.post(Guia.frase(plan), NotificationManager.Kind.INFO)
	Guia.ir(plan)


## Cuántas seguidas se pueden encargar, de cinco en cinco.
func _tanda(recipe: RecipeData) -> int:
	return mini(mini(5, Workstation.MAX_QUEUE + 1 - active_station.carga()), _alcanza(recipe))


func _can_afford(recipe: RecipeData) -> bool:
	return InventoryManager.has_items(recipe.get_ingredient_pairs())


func _on_craft_pressed(recipe: RecipeData, veces: int = 1) -> void:
	if active_station == null or recipe == null:
		return
	_recordada[active_station.station_type] = recipe
	for i in veces:
		if not active_station.start_craft(recipe):
			break
	refrescar()
