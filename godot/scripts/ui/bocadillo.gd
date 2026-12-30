class_name Bocadillo
extends PanelContainer
## La maga hablando: su retrato y una frase. Lo usan el comienzo y el tutorial.

enum { NORMAL, ALEGRE, SORPRESA, PIENSA, ORGULLO, RUBOR }

const RETRATO: String = "res://art/sprites/ui/retrato_maga.png"
const LADO: int = 84   ## de cada gesto en la tira de tools/personajes/maga_anime.py
const ANCHO: float = 640.0

var dentro: VBoxContainer   ## a la derecha del retrato; el tutorial añade aquí lo suyo
var _cara: TextureRect
var _texto: Label


## `letra`: en el comienzo, sola en la pantalla, habla más grande.
func _init(ancho: float = ANCHO, letra: int = 24) -> void:
	add_theme_stylebox_override(&"panel", UIPalette.marco("panel", 18.0, 14.0))
	custom_minimum_size.x = ancho
	mouse_filter = Control.MOUSE_FILTER_STOP
	var f := HBoxContainer.new()
	f.add_theme_constant_override(&"separation", 16)
	add_child(f)
	_cara = retrato(NORMAL)
	f.add_child(_cara)
	dentro = VBoxContainer.new()
	dentro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dentro.alignment = BoxContainer.ALIGNMENT_CENTER
	dentro.add_theme_constant_override(&"separation", 8)
	f.add_child(dentro)
	_texto = MesaMezcla._texto("", UIPalette.TEXT)
	_texto.add_theme_font_size_override(&"font_size", letra)
	_texto.custom_minimum_size.x = ancho - LADO * 2 - 54.0   # sin esto, escondido no sabe cuántas líneas ocupa
	dentro.add_child(_texto)


static func retrato(gesto: int, veces: int = 2) -> TextureRect:
	var a := AtlasTexture.new()
	a.atlas = load(RETRATO)
	a.region = Rect2(gesto * LADO, 0, LADO, LADO)
	var t := TextureRect.new()
	t.texture = a
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.custom_minimum_size = Vector2(LADO, LADO) * veces
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


func di(texto: String, gesto: int) -> void:
	_texto.text = texto
	(_cara.texture as AtlasTexture).region.position.x = gesto * LADO
	# Un botecito al cambiar de frase.
	_cara.pivot_offset = _cara.custom_minimum_size * Vector2(0.5, 1.0)
	_cara.scale = Vector2(1.06, 0.92)
	create_tween().tween_property(_cara, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
