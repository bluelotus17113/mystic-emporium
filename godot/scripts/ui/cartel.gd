class_name Cartel
extends CanvasLayer
## La ficha que sale al pasar el ratón por algo del mundo. Hay una sola, y va en la capa
## de la interfaz para leerse igual con cualquier zoom y a cualquier hora.

static var _yo: Cartel = null

var _de: Node2D = null
var _alto: float = 0.0
var _caja: PanelContainer
var _titulo: Label
var _icono: TextureRect
var _detalle: Label
var _barra: ProgressBar
var _extra: Label
var _nota: Label


## `que`: titulo, detalle, y si hacen falta icono, color, barra (0 a 1), extra, nota y color_nota.
static func poner(quien: Node2D, alto: float, que: Dictionary) -> void:
	if not is_instance_valid(_yo):
		_yo = Cartel.new()
		quien.get_tree().root.add_child(_yo)
	_yo._poner(quien, alto, que)


static func quitar(quien: Node2D) -> void:
	if es_de(quien):
		_yo._soltar()


static func es_de(quien: Node2D) -> bool:
	return is_instance_valid(_yo) and _yo._de == quien


func _init() -> void:
	layer = 1   # sobre el mundo y bajo los paneles
	_caja = PanelContainer.new()
	_caja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caja.add_theme_stylebox_override(&"panel", UIPalette.marco("tooltip", 15.0, 9.0))
	add_child(_caja)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override(&"separation", 4)
	_caja.add_child(v)
	_titulo = Label.new()
	UIPalette.fuente(_titulo)
	_titulo.add_theme_color_override(&"font_color", UIPalette.GOLD)
	v.add_child(_titulo)
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 8)
	v.add_child(f)
	_icono = MesaMezcla._icono(null, 32)
	f.add_child(_icono)
	_detalle = MesaMezcla._texto_corto("")
	f.add_child(_detalle)
	_barra = ProgressBar.new()
	_barra.show_percentage = false
	_barra.max_value = 1.0
	_barra.step = 0.0
	_barra.custom_minimum_size = Vector2(0, 9)
	_barra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(_barra)
	_extra = MesaMezcla._texto_corto("")
	_extra.add_theme_color_override(&"font_color", UIPalette.OK)
	v.add_child(_extra)
	_nota = MesaMezcla._texto_corto("")
	v.add_child(_nota)
	_soltar()


func _soltar() -> void:
	_de = null
	hide()


func _poner(quien: Node2D, alto: float, que: Dictionary) -> void:
	_de = quien
	_alto = alto
	_titulo.text = que.titulo
	_icono.texture = que.get("icono")
	_icono.visible = _icono.texture != null
	_detalle.text = que.detalle
	_detalle.add_theme_color_override(&"font_color", que.get("color", UIPalette.TEXT))
	_barra.visible = que.has("barra")
	_barra.value = que.get("barra", 0.0)
	_extra.text = que.get("extra", "")
	_extra.visible = _extra.text != ""
	_nota.text = que.get("nota", "")
	_nota.visible = _nota.text != ""
	_nota.add_theme_color_override(&"font_color", que.get("color_nota", UIPalette.TEXT_DIM))
	_colocar()
	show()


func _process(_delta: float) -> void:
	if not visible:
		return
	if not is_instance_valid(_de) or not _de.is_visible_in_tree():
		_soltar()
		return
	_colocar()


func _colocar() -> void:
	_caja.reset_size()
	var p: Vector2 = _de.get_global_transform_with_canvas() * Vector2(0, -_alto)
	var hueco: Vector2 = get_viewport().get_visible_rect().size - _caja.size if is_inside_tree() else Vector2.INF
	p -= Vector2(_caja.size.x * 0.5, _caja.size.y + 6.0)
	_caja.position = p.clamp(Vector2.ZERO, hueco).round()
