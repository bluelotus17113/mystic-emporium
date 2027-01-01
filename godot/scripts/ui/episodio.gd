class_name Episodio
extends Escena
## Un episodio entero de un cliente (ver Episodios): su propio decorado, la maga a un lado
## y el cliente al otro. La tienda sigue por debajo, pero mientras se lee nadie se cansa
## de esperar. Dejarlo a medias no lo gasta: sigue pendiente, y luego se queda en el álbum.

const CARA_CLIENTE := Rect2(84, 98, 88, 84)   ## el CARA de clientes_anime.py
const X_MAGA: float = 40.0
const X_CLIENTE: float = 340.0
const CAJA: float = 186.0                     ## más baja que la de Escena: se ve lo que llevan
const ALZADO: float = 132.0
const APAGADO := Color(0.84, 0.79, 0.9)       ## quien no habla
const PAPEL := Color("f6e4c0")
const TINTA := Color("4a2f3a")

static var leyendo: bool = false

var skin: StringName
var ep: Dictionary             ## su ficha en Episodios (o en Ogros)
var nombre: String
var terminado: bool = false
var decision: int = 0
var _quien: StringName = Episodios.N
var _cliente: ActorVN
var _titulo: ColorRect
var _hoja: PanelContainer
var _arrancado: bool = false
var _x_maga: float = X_MAGA
var _alzado: float = ALZADO    ## con la hoja delante no hay caja que tape el corte: bajan


func _tema() -> StringName:
	return ep.musica


## Que no haya otra escena, ni un asedio, ni esté en modo compañero.
static func se_puede(arbol: SceneTree) -> bool:
	return arbol.get_first_node_in_group("escena") == null \
			and not WindowController.is_compact() and not SiegeManager.is_active()


## Null si ahora no se puede.
static func abrir(arbol: SceneTree, de: StringName) -> Episodio:
	if not Episodios.hay(de) or not se_puede(arbol):
		return null
	var e := Episodio.new()
	e.skin = de
	e.ep = Episodios.E[de]
	e.nombre = AlbumManager.nombre(de)
	e._guion = Episodios.guion(de, AlbumManager.hoja_de(de))
	arbol.current_scene.add_child(e)
	return e


func _vestir() -> void:
	leyendo = true
	_velo.color = UIPalette.INK
	_texto.visible_characters = 0
	_saltar.text = "Dejarlo para luego"
	_saltar.reset_size()
	_saltar.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 32)
	var fondo := TextureRect.new()
	fondo.texture = load("res://art/sprites/ui/episodios/%s.png" % ep.fondo)
	fondo.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	fondo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fondo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	fondo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fondo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_velo.add_child(fondo)
	_velo.move_child(fondo, 0)
	_cliente = ActorVN.new("res://art/sprites/ui/clientes/%s_" % skin, CARA_CLIENTE)
	_velo.add_child(_cliente)
	_velo.move_child(_cliente, 1)
	_maga.modulate = APAGADO
	_cliente.modulate = APAGADO
	_montar_hoja(ep.get("pagina", ["", ""]))
	_caja.offset_top = -30 - CAJA
	_placa.offset_bottom = -30 - CAJA + 21
	_placa.offset_top = _placa.offset_bottom
	_sigue.add_theme_constant_override(&"outline_size", 12)
	_sigue.add_theme_color_override(&"font_outline_color", UIPalette.INK)
	_caja.hide()
	_placa.hide()

	_titulo = ColorRect.new()
	_titulo.color = UIPalette.INK
	_titulo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_titulo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_velo.add_child(_titulo)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override(&"separation", 24)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_titulo.add_child(v)
	for r in [[ep.get("de", nombre), 1, UIPalette.TEXT_DIM], [ep.titulo, 2, UIPalette.GOLD], [ep.lugar, 1, UIPalette.TEXT]]:
		var l := Label.new()
		l.text = r[0]
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		UIPalette.fuente(l, r[1])
		l.add_theme_color_override(&"font_color", r[2])
		v.add_child(l)
		l.modulate.a = 0.0
		create_tween().tween_property(l, "modulate:a", 1.0, 0.6).set_delay(0.3 + 0.35 * v.get_child_count())
	get_tree().create_timer(3.6).timeout.connect(_quitar_titulo)


func _montar_hoja(p: Array) -> void:
	_hoja = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = PAPEL
	sb.border_color = Color("a8876c")
	sb.set_border_width_all(6)
	sb.set_content_margin_all(54)
	sb.shadow_color = Color(UIPalette.INK, 0.55)
	sb.shadow_size = 1
	sb.shadow_offset = Vector2(12, 12)
	UIPalette.pixelar(sb)
	_hoja.add_theme_stylebox_override(&"panel", sb)
	_hoja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hoja.custom_minimum_size = Vector2(840, 480)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override(&"separation", 30)
	_hoja.add_child(v)
	var t := Label.new()
	t.text = p[0]
	t.add_theme_font_size_override(&"font_size", 46)
	t.add_theme_color_override(&"font_color", Color("7440a8"))
	v.add_child(t)
	var l := Label.new()
	l.text = p[1]
	l.add_theme_font_size_override(&"font_size", 36)
	l.add_theme_constant_override(&"line_spacing", 9)
	l.add_theme_color_override(&"font_color", TINTA)
	v.add_child(l)
	_velo.add_child(_hoja)
	_hoja.set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)
	_hoja.hide()


## En vez de título, un dibujo de ceras encima del texto.
func _hoja_con_dibujo(cual: String) -> void:
	var t := TextureRect.new()
	t.texture = load("res://art/sprites/ui/episodios/%s.png" % cual)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.custom_minimum_size = t.texture.get_size() * ActorVN.PUNTO
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var v: Node = _hoja.get_child(0)
	v.get_child(0).hide()
	v.add_child(t)
	v.move_child(t, 0)
	_hoja.custom_minimum_size = Vector2.ZERO
	_hoja.set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_MINSIZE)


func _quitar_titulo() -> void:
	if _titulo == null or _acabada:
		return
	var t := _titulo
	_titulo = null
	var tw := create_tween()
	tw.tween_property(t, "modulate:a", 0.0, 0.7)
	tw.tween_callback(t.queue_free)
	_pasar()


func _pasar() -> void:
	if not _arrancado:   # la primera llamada llega con el título puesto
		_arrancado = true
	elif _titulo != null:
		_quitar_titulo()
	else:
		terminado = terminado or (_n + 1 >= _guion.size() and not _hablando() and not _pregunta())
		super()


## `f` llega como en Episodios; Escena la quiere sin el «quién».
func _di(f: Array) -> void:
	if f[0] == Episodios.VISTE:
		_cliente.visible = f[1] != &""
		if _cliente.visible:
			_cliente.vestir("res://art/sprites/ui/clientes/%s_" % f[1])
		_n += 1
		_di(_guion[_n])
		return
	if f[0] == Episodios.SI:
		_seguir(f[1][decision])
		return
	var hoja: bool = f[0] == Episodios.PAGINA
	_hoja.visible = hoja
	_caja.visible = not hoja
	_quien = Episodios.N if hoja else f[0]
	_placa.visible = _quien != Episodios.N
	var l: Label = _placa.get_child(0)
	l.text = "La maga" if _quien == Episodios.M else nombre
	_placa.size = Vector2.ZERO
	_texto.add_theme_color_override(&"font_color", UIPalette.TEXT if _placa.visible else UIPalette.TEXT_DIM)
	if hoja:
		AudioManager.play_escena(&"hallazgo")
		_hoja.modulate.a = 0.0
		create_tween().tween_property(_hoja, "modulate:a", 1.0, 0.4)
	elif _quien == Episodios.N and "cloc" in String(f[3]).to_lower():   # el caldero, a compás
		AudioManager.play_escena(&"craft_bubble")
	super([0, 0, ""] if hoja else f.slice(1))


func _actuar(f: Array) -> void:
	if _quien == Episodios.M:
		_maga.poner(f[0], f[1], true)
	elif _quien == Episodios.C:
		_cliente.poner(f[0], f[1], true)


## Mete esas frases a continuación y sigue por ellas.
func _seguir(frases: Array) -> void:
	_guion = _guion.slice(0, _n + 1) + frases + _guion.slice(_n + 1)
	_n += 1
	_di(_guion[_n])


func _responder(o: Array) -> void:
	AudioManager.play_named(&"ui_click")
	decision = _frase[3].find(o)
	_seguir(o[1])


func _mover(delta: float) -> void:
	_alzado = lerpf(_alzado, 0.0 if _hoja.visible else ALZADO, minf(1.0, delta * 9.0))
	var y: float = _velo.size.y - _alzado - TAM.y * PUNTO
	var x: float = (_velo.size.x - 640.0 * PUNTO) * 0.5
	for a in [[_maga, _x_maga, Episodios.M], [_cliente, X_CLIENTE, Episodios.C]]:
		var habla: bool = _quien == a[2]
		a[0].mover(delta, _t + a[1] * 0.01, habla and _hablando(), Vector2(x + a[1] * PUNTO, y + (float(ep.get("baja", 0)) * PUNTO if a[2] == Episodios.C else 0.0)))
		a[0].modulate = a[0].modulate.lerp(Color.WHITE if habla else APAGADO, minf(1.0, delta * 8.0))


func _salir() -> void:
	if not _acabada and terminado:
		_apuntar()
	super()


## Se ha leído entero.
func _apuntar() -> void:
	AlbumManager.ver_episodio(skin, decision)


func _exit_tree() -> void:
	super()
	leyendo = false
