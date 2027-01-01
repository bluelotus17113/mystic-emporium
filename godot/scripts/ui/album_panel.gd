extends PanelContainer
## Álbum de Clientes: colección de los 44 NPCs. Atendidos = retrato a color
## + nombre + nº de pedidos; sin descubrir = silueta y "???".

const PANEL_NAME: StringName = &"album"
const COLS: int = 6

@onready var _title: Label = $Margin/VBox/Header/Title
@onready var _close: Button = $Margin/VBox/Header/CloseButton
@onready var _grid: GridContainer = $Margin/VBox/Scroll/Grid


func _ready() -> void:
	UIManager.register_panel(PANEL_NAME, self)
	_close.pressed.connect(UIManager.close_active)
	_pestana = IslaPanel._boton("", func():
		_pagina = (_pagina + 1) % PAGINAS.size()
		_abrir(&""))
	_close.add_sibling(_pestana)
	_close.get_parent().move_child(_pestana, _close.get_index())
	_grid.columns = COLS
	visibility_changed.connect(func():
		_dentro_de = &""
		_pagina = 0
		if visible:
			_rebuild())
	AlbumManager.album_updated.connect(func(_s):
		if visible:
			_rebuild())
	IslaManager.cambio.connect(func():
		if visible and _pagina == 2:
			_rebuild())


func _all_skins() -> Array:
	var out: Array = []
	for path in CustomerAI.NPC_POOL + CustomerAI.VIP_POOL:
		out.append(path.get_file().get_basename())
	if SiegeManager.en_paz():
		out.append("ogro_migas")
	return out


## La ficha de alguien por dentro: sus capítulos y el encargo que tiene pendiente.
var _dentro_de: StringName = &""
const PAGINAS: Array[String] = ["Clientes", "La maga", "Criaturas", "Peces"]
var _pagina: int = 0
var _pestana: Button


func _abrir(skin: StringName) -> void:
	_dentro_de = skin
	_rebuild()


func _historia(skin: StringName) -> void:
	_title.text = AlbumManager.nombre(skin) if AlbumManager.es_conocido(skin) else _pretty(skin)
	_grid.columns = 1
	var fila := HBoxContainer.new()
	fila.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_theme_constant_override(&"separation", 20)
	_grid.add_child(fila)
	var izq := VBoxContainer.new()
	fila.add_child(izq)
	izq.add_child(MesaMezcla._icono(_portrait(skin), 192))
	izq.add_child(_corazones(AlbumManager.trato(skin)))
	var volver := Button.new()
	volver.text = "Volver"
	volver.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(volver)
	volver.pressed.connect(_abrir.bind(&""))
	izq.add_child(volver)
	var v := VBoxContainer.new()
	v.custom_minimum_size.x = 640
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override(&"separation", 10)
	fila.add_child(v)
	var dibuja := func(t: String, c: Color) -> void:
		var l := MesaMezcla._texto(t, c)
		l.add_theme_font_size_override(&"font_size", 22)
		v.add_child(l)
	var fav: ItemData = OrderManager._find_item_by_id(AlbumManager.favorito(skin))
	dibuja.call("%s · %d pedidos%s" % [AlbumManager.NOMBRE_TRATO[AlbumManager.trato(skin)], AlbumManager.get_count(skin),
		" · Lo de siempre: %s" % fav.display_name if fav != null else ""], UIPalette.TEXT_DIM)
	var abiertos: int = AlbumManager.trato(skin)
	for cap in range(1, Historias.capitulos(skin) + 1):
		if cap > abiertos:
			dibuja.call("Capítulo %d: a las %d visitas (lleva %d)." % [cap, AlbumManager.TRATO[cap - 1], AlbumManager.get_count(skin)], UIPalette.TEXT_OFF)
			continue
		dibuja.call(Historias.relato(skin, cap), UIPalette.TEXT)
		if cap == 3 and cap <= AlbumManager.encargos_hechos(skin) and Episodios.hay(skin):
			_episodio(skin, v, dibuja)
		elif cap <= AlbumManager.encargos_hechos(skin):
			dibuja.call(Historias.cierre(skin, cap), UIPalette.OK)
		elif cap == AlbumManager.encargo(skin):
			dibuja.call("Volverá con un encargo especial. Entrégaselo para saber cómo acaba.", UIPalette.GOLD)
		else:
			dibuja.call("Antes hay que terminar el capítulo anterior.", UIPalette.TEXT_OFF)


## Cómo acaba el tercer capítulo no se cuenta aquí: se ve.
func _episodio(skin: StringName, v: Node, dibuja: Callable) -> void:
	var ep: Dictionary = Episodios.E[skin]
	if not AlbumManager.episodio_abierto(skin):
		dibuja.call("Tiene algo que contarte. Lo hará cuando la tienda llegue a %d de reputación." % ep.rep, UIPalette.GOLD)
		return
	var ya: bool = AlbumManager.visto(skin)
	if ya:
		dibuja.call(Historias.cierre(skin, 3), UIPalette.OK)
		dibuja.call(ep.queda[int(AlbumManager.fichas[skin].episodio)], UIPalette.OK)
	else:
		dibuja.call("Tiene algo que contarte.", UIPalette.GOLD)
	var b := IslaPanel._boton("Volver a leer «%s»" % ep.titulo if ya else "Escuchar", func(): Episodio.abrir(get_tree(), skin))
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(b)


func _rebuild() -> void:
	for c in _grid.get_children():
		c.queue_free()
	if _dentro_de != &"":
		_historia(_dentro_de)
		return
	_pestana.text = PAGINAS[(_pagina + 1) % PAGINAS.size()]
	if _pagina == 1:
		_la_maga()
		return
	if _pagina == 2:
		_criaturas()
		return
	if _pagina == 3:
		_peces()
		return
	_grid.columns = COLS
	var skins: Array = _all_skins()
	_title.text = "📔 Álbum de Clientes  ·  %d/%d" % [AlbumManager.discovered_total(), skins.size()]
	for skin in skins:
		_grid.add_child(_build_entry(StringName(skin)))


func _la_maga() -> void:
	var leidos: int = AlbumManager.capitulos.size()
	_title.text = "La historia de la maga: %d de %d" % [leidos, HistoriaMaga.CAPITULOS.size()]
	_grid.columns = 1
	for i in HistoriaMaga.CAPITULOS.size():
		var c: Dictionary = HistoriaMaga.CAPITULOS[i]
		var ya: bool = i < leidos
		var toca: bool = i == AlbumManager.capitulo_pendiente()
		var caja := IslaPanel._caja(UIPalette.GOLD if toca else UIPalette.borde(0.5 if ya else 0.2))
		caja.custom_minimum_size = Vector2(950, 92)
		_grid.add_child(caja)
		var fila := HBoxContainer.new()
		fila.add_theme_constant_override(&"separation", 16)
		caja.add_child(fila)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		fila.add_child(v)
		v.add_child(MesaMezcla._texto("%d. %s" % [i + 1, c.titulo if ya or toca else "???"], UIPalette.GOLD if ya or toca else UIPalette.TEXT_OFF))
		var que: String = "Cuando acabe el capítulo anterior."
		if ya:
			que = c.queda[AlbumManager.capitulos[i]]
		elif toca:
			que = "Quiere contarte algo. Cuando te venga bien."
		elif i == leidos:
			que = c.falta
		v.add_child(MesaMezcla._texto(que, UIPalette.TEXT if ya or toca else UIPalette.TEXT_DIM if i == leidos else UIPalette.TEXT_OFF))
		if ya or toca:
			var b := IslaPanel._boton("Volver a leer" if ya else "Escuchar", func(): EpisodioMaga.poner_en(get_tree(), i))
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			fila.add_child(b)


func _criaturas() -> void:
	_title.text = "Criaturas de la isla: %d de %d" % [IslaManager.criaturas.size(), Fauna.ESPECIES.size()]
	_grid.columns = 2
	for l in Fauna.ESPECIES:
		var e: Dictionary = Fauna.ESPECIES[l]
		var ya: bool = e.id in IslaManager.criaturas
		var caja := IslaPanel._caja(UIPalette.borde(0.5 if ya else 0.2))
		caja.custom_minimum_size = Vector2(470, 130)
		_grid.add_child(caja)
		var f := HBoxContainer.new()
		f.add_theme_constant_override(&"separation", 12)
		caja.add_child(f)
		var dibujo := AtlasTexture.new()
		dibujo.atlas = load("res://art/sprites/characters/fauna_%s.png" % e.id)
		dibujo.region = Rect2(0, 0, 64, 64)
		var i := MesaMezcla._icono(dibujo, 128)
		if not ya:
			i.modulate = Color(0.06, 0.05, 0.09, 0.9)
		f.add_child(i)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		f.add_child(v)
		v.add_child(MesaMezcla._texto(e.nombre if ya else "???", UIPalette.GOLD if ya else UIPalette.TEXT_OFF))
		v.add_child(MesaMezcla._texto(e.texto if ya else "Vive en: %s" % e.donde, UIPalette.TEXT if ya else UIPalette.TEXT_OFF))


func _peces() -> void:
	var hay: int = AlbumManager.peces.size()
	_title.text = "Peces del estanque: %d de %d" % [hay, Peces.P.size()]
	_grid.columns = 2
	for id in Peces.P:
		var p: Dictionary = Peces.P[id]
		var f: Dictionary = AlbumManager.peces.get(String(id), {})
		var ya: bool = not f.is_empty()
		var caja := IslaPanel._caja(UIPalette.borde(0.5 if ya else 0.2))
		caja.custom_minimum_size = Vector2(470, 118)
		_grid.add_child(caja)
		var fila := HBoxContainer.new()
		fila.add_theme_constant_override(&"separation", 12)
		caja.add_child(fila)
		var i := MesaMezcla._icono(Peces.icono(id), 96)
		if not ya:
			i.modulate = Color(0.06, 0.05, 0.09, 0.9)
		fila.add_child(i)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		fila.add_child(v)
		v.add_child(MesaMezcla._texto("%s · %d cm" % [p.nombre, int(f.cm)] if ya else "???", UIPalette.GOLD if ya else UIPalette.TEXT_OFF))
		v.add_child(MesaMezcla._texto(p.texto if ya else Peces.cuando(id) + ".", UIPalette.TEXT if ya else UIPalette.TEXT_OFF))


func _build_entry(skin: StringName) -> Control:
	var discovered: bool = AlbumManager.is_discovered(skin)
	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(148, 160)
	# Las fichas eran de papel crema y su texto no llevaba color propio: heredaba
	# el del tema, que ahora es casi blanco. Sobre crema no se veía nada.
	var sb := StyleBoxFlat.new()
	sb.bg_color = UIPalette.fondo(UIPalette.SURFACE, 0.95) if discovered \
		else UIPalette.fondo(UIPalette.SURFACE_LO, 0.7)
	sb.border_color = UIPalette.borde(0.5) if discovered else UIPalette.borde(0.2)
	sb.set_border_width_all(1)
	UIPalette.pixelar(sb)
	sb.content_margin_left = 4
	sb.content_margin_top = 4
	sb.content_margin_right = 4
	sb.content_margin_bottom = 4
	card.add_theme_stylebox_override(&"panel", sb)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	card.add_child(vb)

	var icon := TextureRect.new()
	icon.custom_minimum_size = Vector2(80, 80)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	icon.texture = _portrait(skin)
	if not discovered:
		icon.modulate = Color(0.06, 0.05, 0.09, 0.9)  # silueta
	vb.add_child(icon)

	var name_lbl := Label.new()
	name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_lbl.add_theme_font_size_override(&"font_size", 20)
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if discovered:
		var conocido: bool = AlbumManager.es_conocido(skin)
		name_lbl.text = AlbumManager.nombre(skin) if conocido else _pretty(skin)
		card.tooltip_text = "%s\n%s · %d pedidos" % [_pretty(skin),
				AlbumManager.NOMBRE_TRATO[AlbumManager.trato(skin)], AlbumManager.get_count(skin)]
		var fav: ItemData = OrderManager._find_item_by_id(AlbumManager.favorito(skin))
		if fav != null:
			card.tooltip_text += "\nLo de siempre: %s" % fav.display_name
	else:
		name_lbl.text = "???"
		card.tooltip_text = "Cliente sin descubrir: complétale un pedido."
	vb.add_child(name_lbl)

	if discovered:
		vb.add_child(_corazones(AlbumManager.trato(skin)))
		card.tooltip_text += "\nClic para leer su historia"
		if AlbumManager.encargo(skin) > 0 or skin in AlbumManager.pendientes():   # hay algo nuevo que leer
			sb.border_color = UIPalette.GOLD
			sb.set_border_width_all(3)
		card.gui_input.connect(func(e: InputEvent):
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				_abrir.call_deferred(skin))
	return card


func _corazones(n: int) -> Control:
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override(&"separation", 1)
	for i in AlbumManager.TRATO.size():
		var c := TextureRect.new()
		c.texture = preload("res://art/sprites/ui/glyph/rel_amigo.png")
		c.custom_minimum_size = Vector2(18, 18)
		c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		c.modulate = Color.WHITE if i < n else Color(0.2, 0.17, 0.28, 0.8)
		fila.add_child(c)
	return fila


func _portrait(skin: StringName) -> Texture2D:
	var anim_path: String = "res://art/sprites/characters/%s_anim.png" % skin
	if ResourceLoader.exists(anim_path):
		var at := AtlasTexture.new()
		at.atlas = load(anim_path)
		at.region = Rect2(0, 0, 64, 64)
		return at
	var p64: String = "res://art/sprites/characters/%s_64.png" % skin
	if ResourceLoader.exists(p64):
		return load(p64)
	return null


func _pretty(skin: StringName) -> String:
	return String(skin).trim_prefix("npc_").replace("_", " ").capitalize()
