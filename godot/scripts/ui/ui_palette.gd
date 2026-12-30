class_name UIPalette
extends RefCounted
## Los colores de la interfaz, en un solo sitio.
##
## Pixel art sobre violeta profundo, con un acento dorado y otro arcano: el
## violeta contrasta con cualquier suelo del juego. Los marcos, glifos y la fuente
## salen de `tools/ui/generar.py`; un punto de interfaz son 3 unidades.
##
## El tema de `data/theme/global_theme.tres` usa esos marcos y repite a mano los
## colores de texto: un .tres no puede leer constantes de GDScript.

## Fondos, del más hundido al más elevado.
const INK: Color = Color("14101b")        ## Detrás de todo: modales, veladuras.
const PANEL: Color = Color("1a1426")      ## Cuerpo de panel.
const SURFACE: Color = Color("302642")    ## Píldora, botón, celda.
const SURFACE_HI: Color = Color("403456") ## La misma al pasar el ratón.
const SURFACE_LO: Color = Color("241c33") ## Hundida: pulsado, fondo de barra.

## Bordes. Se usan con alpha: a plena opacidad el contorno pesa más que el relleno.
const LINE: Color = Color("7a669e")

## Texto.
const TEXT: Color = Color("eee8f6")
const TEXT_DIM: Color = Color("b2a8c8")   ## Secundario, unidades, ayudas.
const TEXT_OFF: Color = Color("6f6589")   ## Deshabilitado.
const TEXT_ON_GOLD: Color = Color("241a10") ## Sobre relleno dorado.

## Acentos. El oro marca lo que vale y lo que está seleccionado; el arcano, lo
## mágico (investigación, reputación, rareza).
const GOLD: Color = Color("f6c26a")
const GOLD_DIM: Color = Color("c99b47")   ## Oro apagado: bordes, oro no activo.
const ARCANE: Color = Color("a88cff")

## Semánticos. No son acentos: dicen estado, no jerarquía.
const OK: Color = Color("7ed694")         ## Listo, entregable, cumplido.
const WARN: Color = Color("f0b452")       ## Poco tiempo, poco stock.
const BAD: Color = Color("e8776b")        ## Sin stock, caducando, destructivo.


## Borde con la opacidad que toca. `f` va de 0 (invisible) a 1.
static func borde(f: float = 0.5) -> Color:
	return Color(LINE.r, LINE.g, LINE.b, f)


## Fondo con la opacidad que toca. Lo de arriba flota sobre el juego y quiere ver
## a través; un panel modal no.
static func fondo(c: Color, f: float) -> Color:
	return Color(c.r, c.g, c.b, f)


## Recolorea el relleno de una barra de progreso.
##
## Usa esto en vez de `bar.modulate`: el relleno del tema es dorado y `modulate`
## multiplica, así que pedir verde daba oliva. Además `modulate` teñía también el
## fondo y el borde de la barra, no solo lo lleno.
static func tinta_barra(bar: ProgressBar, c: Color) -> void:
	var sb: StyleBoxFlat = bar.get_theme_stylebox(&"fill") as StyleBoxFlat
	if sb == null:
		return
	# Duplicamos siempre: el stylebox del tema lo comparten TODAS las barras del
	# juego, y escribirle encima teñiría la última en cambiar a todas las demás.
	var propio: StyleBoxFlat = bar.get("theme_override_styles/fill")
	if propio == null or not propio.has_meta(&"tintable"):
		propio = sb.duplicate()
		propio.set_meta(&"tintable", true)
		bar.add_theme_stylebox_override(&"fill", propio)
	propio.bg_color = c


## Fuente del HUD: solo mayúsculas, trazo de un punto. Los cuerpos válidos son
## múltiplos de 30 (un punto = 3 unidades); a otro cuerpo los puntos bailan.
const PIXEL: FontFile = preload("res://fonts/EmporioPixel.ttf")
const CUERPO_PIXEL: int = 30


## Los emojis del juego los pinta esta fuente, con los glifos de la interfaz
## (tools/ui/simbolos.py). Va de reserva en las otras dos; sin ella los pondría el
## sistema operativo, a su estilo.
static func enchufar_simbolos() -> void:
	for f in [PIXEL, load("res://fonts/CozyUI.otf")]:
		f.fallbacks = [load("res://fonts/EmporioSimbolos.ttf")]


static func fuente(c: Control, veces: int = 1) -> void:
	c.add_theme_font_override(&"font", PIXEL)
	c.add_theme_font_size_override(&"font_size", CUERPO_PIXEL * veces)


## Marco de 9 trozos de art/sprites/ui/pixel/. `mx` y `my` son el aire interior.
static func marco(nombre: String, mx: float = 12.0, my: float = 6.0) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new()
	sb.texture = load("res://art/sprites/ui/pixel/%s.png" % nombre)
	sb.set_texture_margin_all(12.0)
	sb.content_margin_left = mx
	sb.content_margin_right = mx
	sb.content_margin_top = my
	sb.content_margin_bottom = my
	return sb


## Para estilos cuyo color cambia en marcha: esquina de un punto, sin suavizar.
static func pixelar(sb: StyleBoxFlat) -> void:
	sb.set_corner_radius_all(3)
	sb.corner_detail = 1
	sb.anti_aliasing = false
	sb.shadow_size = 0
	for lado in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		if sb.get_border_width(lado) > 0:
			sb.set_border_width(lado, 3)
