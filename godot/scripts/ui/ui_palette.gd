class_name UIPalette
extends RefCounted
## Los colores de la interfaz, en un solo sitio.
##
## Dirección «cristal oscuro»: fondo violeta profundo semitransparente, un acento
## dorado y otro arcano. Sustituye a la madera, el cuero y el pergamino, que se
## fundían con el suelo del Patio Natural y obligaban a poner contornos negros
## gruesos sobre el texto para que se leyera algo.
##
## El tema de `data/theme/global_theme.tres` sale de aquí y hay que mantenerlos a
## la par: un .tres no puede leer constantes de GDScript, así que los valores
## están escritos a mano allí. Los estilos que se construyen por código
## (order_tickets, panel_tabs, los chips de automatización) sí usan estas.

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
