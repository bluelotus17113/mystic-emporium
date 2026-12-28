#!/usr/bin/env python3
"""GEOMETRICOS lote 1 — marcos, cajas y papeles.

Los diez de aqui compartian literalmente el mismo dibujo en el juego: una
"casita" generica de 8-10 pixeles que el generador antiguo escupia cuando no
sabia que hacer. framed_photo, jewelry_box, letter_seal, mirror y vanity_mirror
eran indistinguibles entre si.

Van por codigo y no por PixelLab porque son lo que mejor se le da: simetria,
rectas y piezas repetidas (molduras, cajones, listones). Ademas sale gratis y se
regenera.

Reglas de encuadre (heredadas de props_leve_muebles.py, ya validadas):
  * nada en y=0: esa fila la necesita el contorno;
  * el objeto acaba en y = h-4, para que quepa la sombra que compone build();
  * el contenido vive entre x=1 y x=w-2, para que el contorno cierre por los
    lados y no se cuele color en el borde del PNG;
  * todo es ELEVACION FRONTAL: ningun volumen enseña dos caras. Un marco es una
    franja vista de canto, no una caja en escorzo.

Luz arriba-izquierda: el filo claro va arriba y a la izquierda, el oscuro abajo
y a la derecha. El contorno lo pone props.build() con #2b1b35.
"""
from props import d, hx, glass_shine  # noqa: F401

# ---------------------------------------------------------------- paleta ---
# Rampa OAK: la misma que props_mesas.py y desk.png, para que el mobiliario
# nuevo case con el ya aprobado. Literal repetido a proposito (ver props.py).
OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))
XD, DK, MD, LT, XL = OAK

GOLD_D, GOLD_M, GOLD_L, GOLD_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
IRON_D, IRON_M, IRON_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
CREAM_D, CREAM_M, CREAM_L = hx("b09a78"), hx("e8dcc0"), hx("f4f0e8")
BLUE_D, BLUE_M, BLUE_L = hx("30346d"), hx("597dce"), hx("8fb0e8")
RED_D, RED_M, RED_L = hx("9c3038"), hx("d04648"), hx("e88a8a")
GRN_D, GRN_M, GRN_L = hx("346524"), hx("6daa2c"), hx("a8d959")
PUR_D, PUR_M, PUR_L = hx("3a2058"), hx("6e3aa0"), hx("9d6dff")
GLASS_D, GLASS_M, GLASS_L = hx("5b6b8c"), hx("8fa4c4"), hx("cfe0f2")
SLATE_D, SLATE_M = hx("22303a"), hx("31424f")
CHALK = hx("dfe8e0")


def moldura(c, x0, y0, x1, y1, dark, mid, light):
    """Marco de 2 px visto de frente: filo claro arriba-izquierda, oscuro abajo.

    Es la pieza que mas se repite en este lote (cuadros, espejos, licencias) y
    la que da el "peso" de moldura sin insinuar profundidad: son dos anillos
    concentricos planos, no un bisel en fuga.
    """
    c.rect(x0, y0, x1, y1, mid)
    c.row(x0, x1, y0, light)          # filo superior iluminado
    c.col(x0, y0, y1, light)          # filo izquierdo iluminado
    c.row(x0, x1, y1, dark)           # filo inferior en sombra
    c.col(x1, y0, y1, dark)
    c.dot(x0, y0, light)
    c.dot(x1, y1, dark)
    # anillo interior: separa la moldura del contenido sin usar el contorno
    c.frame(x0 + 1, y0 + 1, x1 - 1, y1 - 1, dark)


def patas_v(c, x0, x1, y0, y1, dark, mid):
    """Dos patas rectas con zapata. Frontal: dos columnas y una fila, sin fuga."""
    for x in (x0, x1):
        c.col(x, y0, y1, mid)
        c.col(x + 1, y0, y1, dark)
    c.row(x0 - 1, x0 + 2, y1, dark)
    c.row(x1 - 1, x1 + 2, y1, dark)


# ===========================================================================
@d("decoration_framed_photo", 20, 24)
def _framed_photo(c):
    """Retrato enmarcado apoyado en el suelo: moldura dorada y dentro una
    silueta de dos figuras contra un cielo, para que se lea "foto" y no "cuadro
    abstracto" a 40x48 en pantalla.
    """
    moldura(c, 2, 2, 17, 17, GOLD_D, GOLD_M, GOLD_L)
    c.rect(4, 4, 15, 15, BLUE_L)                 # cielo
    c.rect(4, 11, 15, 15, GRN_M)                 # suelo del retrato
    c.row(4, 15, 11, GRN_L)
    # dos figuritas: cabeza (disco) + cuerpo (columna). Una mas alta que otra.
    c.disc(7.5, 8, 1.6, 1.6, CREAM_M)
    c.rect(6, 10, 9, 14, RED_M)
    c.disc(12.5, 9, 1.4, 1.4, CREAM_M)
    c.rect(11, 11, 14, 14, PUR_M)
    c.dot(7, 7, CREAM_L)                         # brillo de la cara
    # pie: la moldura no flota, se apoya en un tacon central
    c.rect(8, 18, 11, 19, GOLD_D)
    c.row(6, 13, 19, GOLD_D)


@d("decoration_jewelry_box", 28, 20)
def _jewelry_box(c):
    """Joyero de madera con tapa abombada, herrajes dorados y el cierre delante.

    La tapa se dibuja como una FRANJA de canto con dos filas de brillo, no como
    una cara superior en fuga: la altura la sugiere el escalon de color, no la
    perspectiva.
    """
    # cuerpo
    c.rect(2, 8, 25, 15, MD)
    c.row(2, 25, 8, LT)
    c.col(2, 8, 15, LT)
    c.row(2, 25, 15, XD)
    c.col(25, 8, 15, DK)
    for x in range(4, 25, 6):                    # veta vertical suave
        c.col(x, 10, 14, DK)
    # tapa: franja de canto, mas clara arriba
    c.rect(1, 4, 26, 7, LT)
    c.row(1, 26, 4, XL)
    c.row(1, 26, 7, DK)
    c.dot(1, 4, XL)
    # herrajes: dos flejes dorados que abrazan tapa y cuerpo
    for x in (6, 21):
        c.col(x, 4, 15, GOLD_M)
        c.col(x + 1, 4, 15, GOLD_D)
        c.dot(x, 4, GOLD_XL)
    # cierre central
    c.rect(12, 6, 15, 11, GOLD_M)
    c.row(12, 15, 6, GOLD_XL)
    c.row(12, 15, 11, GOLD_D)
    c.dot(13, 9, PUR_L)                          # gemita del cierre
    c.dot(14, 9, PUR_M)
    # zocalo
    c.row(3, 24, 16, XD)


@d("decoration_letter_seal", 20, 14)
def _letter_seal(c):
    """Sobre cerrado con lacre rojo. Tumbado de frente: rectangulo crema, la V
    de la solapa marcada con dos diagonales y el sello en el centro.
    """
    c.rect(2, 3, 17, 10, CREAM_M)
    c.row(2, 17, 3, CREAM_L)                     # filo superior iluminado
    c.col(2, 3, 10, CREAM_L)
    c.row(2, 17, 10, CREAM_D)
    c.col(17, 3, 10, CREAM_D)
    # solapa: dos diagonales que bajan al centro
    c.line(2, 3, 9, 8, CREAM_D)
    c.line(17, 3, 10, 8, CREAM_D)
    c.line(3, 3, 9, 7, CREAM_L)
    # lacre
    c.disc(9.5, 7.5, 2.6, 2.4, RED_M)
    c.disc(9.0, 7.0, 1.5, 1.3, RED_L)
    c.dot(11, 9, RED_D)
    c.dot(12, 8, RED_D)


@d("decoration_mirror", 32, 32)
def _mirror(c):
    """Espejo grande de pie: moldura dorada ancha, luna con destello diagonal y
    dos volutas de remate arriba. La luna NO refleja nada concreto — un reflejo
    dibujado a esta escala se lee como suciedad.
    """
    moldura(c, 4, 4, 27, 24, GOLD_D, GOLD_M, GOLD_L)
    # Luna en DIAGONAL, no en franjas horizontales: partida en dos mitades
    # claro/oscuro se leia como un cuadro de paisaje con su horizonte, y para
    # paisajes ya esta decoration_painting. Aqui manda el brillo del vidrio.
    c.rect(6, 6, 25, 22, GLASS_M)
    for i in range(20):                          # degradado en diagonal
        c.line(6 + i, 6, 6, 6 + i, GLASS_L if i < 9 else GLASS_M)
    for i in range(14):
        c.line(25 - i, 22, 25, 22 - i, GLASS_D)
    c.line(8, 20, 20, 8, GLASS_L)                # destello ancho
    c.line(9, 21, 21, 9, GLASS_L)
    c.line(14, 21, 23, 12, GLASS_L)              # destello fino paralelo
    glass_shine(c, 8, 7)
    # volutas de remate: dos discos dorados a los lados del copete
    c.disc(9, 3, 2.2, 1.6, GOLD_M)
    c.disc(22, 3, 2.2, 1.6, GOLD_M)
    c.dot(8, 2, GOLD_XL)
    c.row(12, 19, 2, GOLD_M)
    c.row(13, 18, 1, GOLD_L)
    # peana
    c.rect(11, 25, 20, 27, GOLD_D)
    c.row(9, 22, 27, GOLD_D)
    c.row(11, 20, 25, GOLD_M)


@d("decoration_vanity_mirror", 24, 28)
def _vanity_mirror(c):
    """Tocador: espejo ovalado arriba y cuerpo de dos cajones abajo.

    Se diferencia de decoration_mirror en que aqui manda el MUEBLE (cajones con
    tiradores), no la luna; a ×2 se distinguen por la silueta.
    """
    # espejo ovalado
    c.disc(11.5, 8, 8.0, 7.0, GOLD_M)
    c.disc(11.5, 8, 6.6, 5.6, GLASS_M)
    c.disc(11.0, 6.5, 5.0, 3.4, GLASS_L)
    glass_shine(c, 7, 5)
    c.dot(11, 1, GOLD_XL)
    # montantes que sujetan la luna
    for x in (2, 20):
        c.col(x, 9, 15, MD)
        c.col(x + 1, 9, 15, DK)
    # cuerpo con dos cajones
    c.rect(1, 15, 22, 23, MD)
    c.row(1, 22, 15, LT)                         # tapa vista de canto
    c.col(1, 15, 23, LT)
    c.row(1, 22, 23, XD)
    c.col(22, 15, 23, DK)
    for y0 in (17, 20):
        c.rect(3, y0, 20, y0 + 2, DK)
        c.row(3, 20, y0, XD)                     # ranura del cajon
        c.row(4, 19, y0 + 1, MD)
        c.rect(10, y0 + 1, 13, y0 + 1, GOLD_M)   # tirador
        c.dot(10, y0 + 1, GOLD_XL)
    c.row(2, 21, 24, XD)                         # zocalo


@d("decoration_espejo_pie", 20, 32)
def _espejo_pie(c):
    """Espejo de pie (cheval): luna ovalada basculante entre dos montantes con
    travesaño bajo. Silueta estrecha y alta, lo contrario del mirror cuadrado.
    """
    # montantes
    for x in (2, 16):
        c.col(x, 3, 24, MD)
        c.col(x + 1, 3, 24, DK)
        c.dot(x, 3, LT)
    c.row(3, 16, 24, DK)                         # travesaño
    c.row(3, 16, 25, XD)
    # luna
    c.disc(9.5, 12, 6.4, 9.0, GOLD_M)
    c.disc(9.5, 12, 5.0, 7.6, GLASS_M)
    c.disc(9.0, 9.0, 3.6, 4.4, GLASS_L)
    c.rect(5, 17, 14, 19, GLASS_D)
    glass_shine(c, 6, 8)
    glass_shine(c, 11, 14)
    # pivotes laterales
    c.dot(3, 12, GOLD_L)
    c.dot(16, 12, GOLD_L)
    # patas en V invertida
    patas_v(c, 3, 15, 25, 28, XD, MD)


@d("decoration_business_license", 24, 28)
def _business_license(c):
    """Licencia enmarcada: moldura de madera, pergamino con renglones y un
    lacre con cinta abajo a la derecha. Los renglones son filas alternas: a x2
    se leen como texto sin dibujar letras.
    """
    moldura(c, 2, 2, 21, 22, DK, MD, LT)
    c.rect(4, 4, 19, 20, CREAM_M)
    c.row(4, 19, 4, CREAM_L)
    c.col(4, 4, 20, CREAM_L)
    c.rect(4, 19, 19, 20, CREAM_D)
    # cabecera: una franja mas gruesa hace de titulo
    c.row(6, 17, 6, GOLD_D)
    c.row(6, 15, 7, GOLD_M)
    # renglones
    for i, y in enumerate(range(10, 18, 2)):
        c.row(6, 17 - (i % 2) * 4, y, CREAM_D)
    # lacre con cinta
    c.disc(16, 18, 2.0, 1.8, RED_M)
    c.dot(15, 17, RED_L)
    c.col(16, 20, 21, RED_D)
    c.dot(15, 21, RED_D)


@d("decoration_business_card_holder", 16, 16)
def _business_card_holder(c):
    """Tarjetero: bandeja de laton con un abanico de tarjetas asomando.

    Las tarjetas se escalonan hacia la DERECHA (la luz viene de la izquierda,
    asi que cada una proyecta su filo oscuro sobre la siguiente).
    """
    # Tarjetas ERGUIDAS en la bandeja, escalonadas hacia la derecha. Tumbadas se
    # leian como un monton de papel sin mas; de canto se ve que estan metidas en
    # algo y el objeto se explica solo.
    for i in range(3):
        x = 2 + i * 3
        c.rect(x, 2 + i, x + 4, 10, CREAM_M if i else CREAM_L)
        c.row(x, x + 4, 2 + i, CREAM_L)          # canto superior iluminado
        c.col(x, 2 + i, 10, CREAM_L)
        c.col(x + 4, 2 + i, 10, CREAM_D)         # filo en sombra sobre la siguiente
    c.row(9, 12, 5, CREAM_D)                     # dos renglones en la de delante
    c.row(9, 11, 7, CREAM_D)
    # bandeja: caja poco profunda con labio, de frente
    c.rect(1, 10, 14, 13, GOLD_M)
    c.row(1, 14, 10, GOLD_XL)                    # labio iluminado
    c.row(1, 14, 11, GOLD_L)
    c.row(1, 14, 13, GOLD_D)
    c.col(14, 10, 13, GOLD_D)
    c.row(3, 12, 14, GOLD_D)                     # pie


@d("decoration_price_board", 28, 32)
def _price_board(c):
    """Pizarra de precios sobre caballete: marco de madera, pizarra escrita con
    tiza y dos patas cruzadas. Los "precios" son pares renglon + cifra corta,
    para que se lea lista y no parrafo.
    """
    moldura(c, 2, 2, 25, 21, DK, MD, LT)
    c.rect(4, 4, 23, 19, SLATE_M)
    c.rect(4, 4, 23, 9, SLATE_D)                 # zona alta mas oscura
    c.row(4, 23, 4, SLATE_D)
    # titulo subrayado
    c.row(8, 19, 6, CHALK)
    c.row(9, 18, 7, CHALK)
    # tres lineas de "producto ..... precio"
    for i, y in enumerate((11, 14, 17)):
        c.row(6, 14 - i, y, CHALK)
        c.row(18, 21, y, CHALK)
    # caballete: dos patas en A y travesaño
    c.line(6, 22, 3, 28, DK)
    c.line(7, 22, 4, 28, MD)
    c.line(21, 22, 24, 28, DK)
    c.line(20, 22, 23, 28, MD)
    c.row(6, 21, 25, DK)
    c.row(2, 5, 28, XD)
    c.row(22, 25, 28, XD)


@d("decoration_map_scroll", 32, 24)
def _map_scroll(c):
    """Mapa desplegado entre dos rodillos de madera: pergamino con costa, ruta
    de puntos y la cruz del tesoro. Los rodillos son cilindros vistos de frente
    (columna clara al centro, oscura a los lados), no en escorzo.
    """
    # pergamino
    c.rect(4, 4, 27, 18, CREAM_M)
    c.row(4, 27, 4, CREAM_L)
    c.row(4, 27, 18, CREAM_D)
    c.rect(5, 6, 26, 7, CREAM_L)                 # luz arriba-izquierda
    # costa: una linea quebrada rellena de mar
    c.rect(17, 8, 26, 17, BLUE_L)
    c.line(17, 8, 15, 12, BLUE_L)
    c.line(15, 12, 18, 17, BLUE_L)
    c.line(17, 8, 15, 12, BLUE_M)
    c.line(15, 12, 18, 17, BLUE_M)
    c.row(20, 26, 15, BLUE_M)
    # ruta de puntos y cruz
    for x in range(7, 15, 2):
        c.dot(x, 14 - (x - 7) // 2, RED_D)
    c.dot(13, 10, RED_M)
    c.line(12, 9, 14, 11, RED_M)
    c.line(14, 9, 12, 11, RED_M)
    # rodillos
    for x in (1, 28):
        c.rect(x, 2, x + 2, 20, MD)
        c.col(x, 2, 20, DK)
        c.col(x + 1, 2, 20, LT)
        c.col(x + 2, 2, 20, DK)
        c.row(x, x + 2, 2, LT)
        c.row(x, x + 2, 20, XD)
