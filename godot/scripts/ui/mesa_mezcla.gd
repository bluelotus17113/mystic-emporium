class_name MesaMezcla
extends VBoxContainer
## Descubrir recetas: se eligen de uno a cuatro ingredientes y se mezclan. Fallar no
## gasta nada, y lo que iba bien encaminado se queda apuntado en los huecos.

const HUECOS: int = 4

var estacion: Workstation = null
var _elegidos: Array[ItemData] = []
var _fila: HBoxContainer
var _mensaje: Label
var _estante: HFlowContainer
var _pistas: VBoxContainer
var _boton: Button
var _hechos: Dictionary = {}   ## id -> ítem que sale como ingrediente en alguna receta


func _ready() -> void:
	add_theme_constant_override(&"separation", 8)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_fila = HBoxContainer.new()
	_fila.add_theme_constant_override(&"separation", 6)
	add_child(_fila)
	_mensaje = _texto("", UIPalette.TEXT_DIM)
	add_child(_mensaje)
	add_child(_texto("Tus ingredientes", UIPalette.GOLD))
	_estante = HFlowContainer.new()
	add_child(_estante)
	add_child(_texto("Por descubrir aquí", UIPalette.GOLD))
	_pistas = VBoxContainer.new()
	_pistas.add_theme_constant_override(&"separation", 4)
	add_child(_pistas)


static func _texto(t: String, c: Color) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override(&"font_size", 18)
	l.add_theme_color_override(&"font_color", c)
	return l


func abrir(e: Workstation) -> void:
	estacion = e
	for r in RecipeManager.get_all_recipes():
		for p in r.get_ingredient_pairs():
			_hechos[p.item.id] = p.item
	_elegidos.clear()
	_mensaje.text = "Elige ingredientes y mezcla. Si no sale nada, no se gasta nada."
	_mensaje.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
	refrescar()


func refrescar() -> void:
	if estacion == null:
		return
	for c in _fila.get_children() + _estante.get_children() + _pistas.get_children():
		c.get_parent().remove_child(c)
		c.queue_free()
	_elegidos.assign(_elegidos.filter(func(i): return InventoryManager.get_item_count(i) > 0))
	for i in HUECOS:
		var hay: bool = i < _elegidos.size()
		var b := _celda(_elegidos[i].icon if hay else null, "Quitar %s" % _elegidos[i].display_name if hay else "")
		b.disabled = not hay
		if hay:
			b.pressed.connect(_quitar.bind(_elegidos[i]))
		_fila.add_child(b)
	_boton = Button.new()
	_boton.text = "Mezclar"
	_boton.icon = load("res://art/sprites/ui/glyph/mezcla.png")
	_boton.focus_mode = Control.FOCUS_NONE
	UIPalette.fuente(_boton)
	_boton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_boton.pressed.connect(mezclar)
	var repetida: bool = RecipeManager.ya_probada(estacion.station_type, _elegidos.map(func(i): return i.id))
	_boton.disabled = _elegidos.is_empty() or repetida
	_boton.tooltip_text = "Eso ya lo probaste aquí" if repetida else ""
	_fila.add_child(_boton)
	var algo: bool = false
	for id in _hechos:
		var item: ItemData = _hechos[id]
		var n: int = InventoryManager.get_item_count(item)
		if n <= 0:
			continue
		algo = true
		var b := _celda(item.icon, "%s (tienes %d)" % [item.display_name, n])
		b.disabled = item in _elegidos or _elegidos.size() >= HUECOS
		b.pressed.connect(poner.bind(item))
		_estante.add_child(b)
	if not algo:
		_estante.add_child(_texto_corto("No tienes ingredientes todavía."))
	var faltan: Array = RecipeManager.por_descubrir(estacion.station_type)
	for r in faltan:
		_pistas.add_child(fila_pista(r))
	if faltan.is_empty():
		_pistas.add_child(_texto("Aquí ya lo has descubierto todo.", UIPalette.OK))


## Silueta de lo que sale y un hueco por ingrediente, con los que ya acertaste.
static func fila_pista(r: RecipeData) -> Control:
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 5)
	var s := _icono(r.output_item.icon, 40)
	s.material = _silueta()
	f.add_child(s)
	f.add_child(_texto_corto("="))
	var sabidos: Array = RecipeManager.pistas.get(r.id, [])
	for p in r.get_ingredient_pairs():
		if p.item.id in sabidos:
			var i := _icono(p.item.icon, 36)
			i.tooltip_text = p.item.display_name
			i.mouse_filter = Control.MOUSE_FILTER_PASS
			f.add_child(i)
		else:
			f.add_child(_icono(load("res://art/sprites/ui/glyph/duda.png"), 36))
	return f


static var _mat: ShaderMaterial = null


static func _silueta() -> ShaderMaterial:
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = Shader.new()
		_mat.shader.code = "shader_type canvas_item;\nvoid fragment() { COLOR = vec4(0.45, 0.38, 0.62, texture(TEXTURE, UV).a); }"
	return _mat


static func _texto_corto(t: String) -> Label:
	var l := _texto(t, UIPalette.TEXT_DIM)
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	return l


static func _icono(t: Texture2D, lado: int) -> TextureRect:
	var i := TextureRect.new()
	i.texture = t
	i.custom_minimum_size = Vector2(lado, lado)
	i.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	i.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	i.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	i.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return i


func _celda(t: Texture2D, ayuda: String) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(54, 54)
	b.focus_mode = Control.FOCUS_NONE
	b.tooltip_text = ayuda
	if t != null:
		var i := _icono(t, 36)
		i.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
		b.add_child(i)
	return b


func poner(item: ItemData) -> void:
	if item not in _elegidos and _elegidos.size() < HUECOS:
		_elegidos.append(item)
		refrescar()


func _quitar(item: ItemData) -> void:
	_elegidos.erase(item)
	refrescar()


func mezclar() -> void:
	var d: Dictionary = RecipeManager.mezclar(estacion.station_type, _elegidos)
	match d.res:
		&"nueva":
			_mensaje.text = "¡Has descubierto %s! Ya está en el recetario, y aquí tienes la primera." % d.receta.display_name
			_mensaje.add_theme_color_override(&"font_color", UIPalette.GOLD)
			AudioManager.play_named(&"mezcla_nueva", 0.0)
			VFXManager.play(VFXManager.FX.CRAFT_DONE, estacion.global_position)
			_elegidos.clear()
		&"cerca":
			_mensaje.text = "Burbujea: %d de %d ingredientes son de una receta. Apuntado abajo." % [d.bien, d.total]
			_mensaje.add_theme_color_override(&"font_color", UIPalette.OK)
			AudioManager.play_named(&"mezcla_cerca")
		_:
			_mensaje.text = "Nada. Recuperas los ingredientes."
			_mensaje.add_theme_color_override(&"font_color", UIPalette.TEXT_DIM)
			AudioManager.play_named(&"mezcla_nada")
	estacion.golpecito(false)
	refrescar()
