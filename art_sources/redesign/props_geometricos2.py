#!/usr/bin/env python3
"""GEOMETRICOS lote 3 — carteles, relojes, muebles y cacharros.

Los diez que faltaban del grupo "el codigo lo hace mejor". Tres de ellos son
RELOJES (clock_round, cuckoo_clock y el ya hecho wall_clock_pendulum) y podrian
confundirse a x2, asi que cada uno lleva una silueta deliberadamente distinta:
  * clock_round      -> disco puro sobre peana, ancho;
  * cuckoo_clock     -> casita con tejado a dos aguas y pesas colgando;
  * wall_clock_pendulum -> caja alta y estrecha, sin tejado.

Mismas convenciones que props_geometricos.py: elevacion frontal, nada en y=0,
final en y=h-4, contenido entre x=1 y x=w-2, luz arriba-izquierda. Contorno y
sombra los pone props.build().
"""
from props import d, hx, glass_shine, wood_fill  # noqa: F401

OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))
XD, DK, MD, LT, XL = OAK
GOLD_D, GOLD_M, GOLD_L, GOLD_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
IRON_D, IRON_M, IRON_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
CREAM_D, CREAM_M, CREAM_L = hx("b09a78"), hx("e8dcc0"), hx("f4f0e8")
INK_D, INK_M = hx("1d2438"), hx("2f3c5c")
RED_D, RED_M, RED_L = hx("9c3038"), hx("d04648"), hx("e88a8a")
GRN_D, GRN_M, GRN_L = hx("346524"), hx("6daa2c"), hx("a8d959")
BLUE_M, BLUE_L = hx("597dce"), hx("8fb0e8")
PUR_M = hx("6e3aa0")
GLASS_M, GLASS_L = hx("8fa4c4"), hx("cfe0f2")
TEJA_D, TEJA_M, TEJA_L = hx("7a3524"), hx("a8503a"), hx("c87a5c")


def esfera(c, cx, cy, r, aro_d, aro_m, aro_l):
    """Esfera de reloj: aro, cara crema, cuatro indices y dos agujas."""
    c.disc(cx, cy, r, r, aro_m)
    c.disc(cx, cy, r - 1.2, r - 1.2, CREAM_M)
    c.disc(cx - 0.8, cy - 0.9, (r - 1.2) * 0.55, (r - 1.2) * 0.5, CREAM_L)
    c.ring(cx, cy, r, r, aro_d)
    ir = int(r) - 1
    for dx, dy in ((0, -ir), (ir, 0), (0, ir), (-ir, 0)):
        c.dot(int(cx) + dx, int(cy) + dy, INK_D)
    c.col(int(cx), int(cy) - ir + 1, int(cy), INK_M)
    c.row(int(cx), int(cx) + ir - 1, int(cy), INK_M)
    c.dot(int(cx), int(cy), aro_d)


def tejado(c, x0, x1, y0, alto, dark, mid, light):
    """Tejado a dos aguas visto de FRENTE: un triangulo, nada de faldon en fuga."""
    cx = (x0 + x1) / 2.0
    c.tri(cx, y0, y0 + alto, (x1 - x0) / 2.0, mid)
    for i in range(alto + 1):
        hw = (x1 - x0) / 2.0 * (i / max(1, alto))
        c.dot(int(round(cx - hw)), y0 + i, light)
        c.dot(int(round(cx + hw)), y0 + i, dark)
    c.row(x0, x1, y0 + alto, dark)


# ===========================================================================
@d("decoration_arrow_marker", 24, 20)
def _arrow_marker(c):
    """Flecha indicadora sobre poste corto: tabla apuntando a la derecha con
    dos renglones grabados. Se lee de un vistazo por la punta triangular.
    """
    c.rect(2, 3, 16, 11, MD)                     # tabla
    c.row(2, 16, 3, LT)
    c.col(2, 3, 11, LT)
    c.row(2, 16, 11, XD)
    for i in range(5):                           # punta
        c.col(17 + i, 3 + i, 11 - i, MD if i < 3 else DK)
        c.dot(17 + i, 3 + i, LT)
        c.dot(17 + i, 11 - i, XD)
    wood_fill(c, 3, 5, 15, 10)
    c.row(5, 13, 6, XD)                          # renglones grabados
    c.row(5, 11, 9, XD)
    # poste
    c.col(7, 12, 16, MD)
    c.col(8, 12, 16, LT)
    c.col(9, 12, 16, DK)
    c.row(5, 11, 16, XD)


@d("decoration_bell_service", 16, 16)
def _bell_service(c):
    """Campana de mostrador: cupula de laton con pulsador y peana de madera.
    Simetria de revolucion pura — la mitad izquierda mas clara.
    """
    c.disc(7.5, 9, 6.0, 4.6, GOLD_M)             # cupula
    c.disc(6.0, 8.0, 3.2, 2.4, GOLD_L)           # luz arriba-izquierda
    c.dot(5, 7, GOLD_XL)
    c.row(2, 13, 11, GOLD_D)                     # sombra baja de la cupula
    c.rect(6, 2, 9, 4, GOLD_M)                   # pulsador
    c.disc(7.5, 2, 2.0, 1.4, GOLD_L)
    c.dot(6, 1, GOLD_XL)
    # peana
    c.rect(1, 12, 14, 13, MD)
    c.row(1, 14, 12, LT)
    c.row(1, 14, 13, XD)


@d("decoration_chess_set", 24, 16)
def _chess_set(c):
    """Tablero con piezas: la rejilla en damero y cuatro trebejos de canto.

    Antes eran tres pixeles sueltos. La rejilla es lo unico que dice "ajedrez",
    asi que ocupa casi todo el lienzo.
    """
    # tablero
    c.rect(1, 7, 22, 12, CREAM_M)
    for gy in range(3):
        for gx in range(11):
            if (gx + gy) % 2 == 0:
                c.rect(1 + gx * 2, 7 + gy * 2, 2 + gx * 2, 8 + gy * 2, INK_M)
    c.row(1, 22, 7, CREAM_L)
    c.frame(0, 6, 23, 13, MD)
    c.row(0, 23, 13, XD)
    c.row(1, 22, 14, XD)                         # canto del tablero
    # piezas de canto sobre el tablero
    for x, alto, col in ((4, 5, CREAM_L), (9, 4, CREAM_L), (15, 5, INK_D), (19, 4, INK_D)):
        c.col(x, 7 - alto, 6, col)
        c.col(x + 1, 7 - alto, 6, col)
        c.disc(x + 0.5, 6 - alto, 1.6, 1.4, col)
        c.row(x - 1, x + 2, 6, col)


@d("decoration_clock_round", 20, 20)
def _clock_round(c):
    """Reloj de sobremesa redondo: caja circular dorada sobre dos pies.
    Silueta de DISCO ancho, para no confundirlo con los otros dos relojes.
    """
    esfera(c, 9.5, 8.5, 8.0, GOLD_D, GOLD_M, GOLD_L)
    c.dot(4, 4, GOLD_XL)
    # pies
    for x in (4, 12):
        c.rect(x, 15, x + 3, 16, GOLD_D)
    c.row(3, 16, 16, GOLD_D)


@d("decoration_compost_bin", 20, 24)
def _compost_bin(c):
    """Compostera: cajon de listones con tapa entreabierta y material dentro.

    La tapa se dibuja como una franja de canto levantada por la izquierda; no
    se ve su cara superior, solo su grosor.
    """
    # cajon de listones verticales
    c.rect(2, 8, 17, 19, MD)
    for x in range(3, 17, 3):
        c.col(x, 8, 19, DK)
        c.col(x + 1, 8, 19, LT)
    c.col(2, 8, 19, LT)
    c.col(17, 8, 19, XD)
    c.row(2, 17, 19, XD)
    # flejes horizontales
    for y in (10, 16):
        c.row(2, 17, y, IRON_M)
        c.row(2, 17, y + 1, IRON_D)
    # material asomando por arriba
    c.row(4, 15, 7, GRN_D)
    c.dot(6, 6, GRN_M)
    c.dot(11, 6, GRN_L)
    c.dot(9, 7, hx("8a5a2a"))
    # tapa levantada por la izquierda: franja inclinada, de canto
    for i in range(7):
        c.row(2 + i * 2, 4 + i * 2, 5 - i // 2, MD)
        c.dot(2 + i * 2, 5 - i // 2, LT)
    c.row(2, 16, 6, XD)
    c.row(3, 16, 20, XD)                         # zocalo


@d("decoration_cuckoo_clock", 20, 32)
def _cuckoo_clock(c):
    """Reloj de cuco: casita con tejado a dos aguas, esfera, portezuela y dos
    pesas de piña colgando de sus cadenas.
    """
    tejado(c, 1, 18, 2, 5, TEJA_D, TEJA_M, TEJA_L)
    c.rect(3, 7, 16, 20, MD)                     # caja
    c.col(3, 7, 20, LT)
    c.col(16, 7, 20, DK)
    c.row(3, 16, 20, XD)
    esfera(c, 9.5, 13, 5.0, GOLD_D, GOLD_M, GOLD_L)
    # portezuela del cuco, bajo el tejado
    c.rect(7, 7, 12, 9, XD)
    c.row(7, 12, 7, DK)
    c.dot(9, 8, CREAM_M)
    c.dot(10, 8, GOLD_L)
    # cadenas y pesas
    for x in (6, 13):
        for y in range(21, 26):
            c.dot(x, y, GOLD_D if y % 2 else GOLD_M)
        c.disc(x, 27, 1.8, 2.4, GOLD_M)
        c.dot(x - 1, 26, GOLD_XL)
        c.dot(x + 1, 28, GOLD_D)
    # pendulito central
    c.col(9, 21, 24, GOLD_D)
    c.disc(9.5, 26, 1.6, 1.6, GOLD_M)


@d("decoration_pennant", 32, 32)
def _pennant(c):
    """Guirnalda de banderines colgada de una cuerda. Va en WALL_PROPS: cuelga
    de la pared, asi que no lleva sombra de apoyo en el suelo.

    Los triangulos alternan color y cuelgan a distinta altura para que la
    cuerda se lea combada y no como una regla.
    """
    # cuerda combada
    for x in range(1, 31):
        t = (x - 15.5) / 15.5
        y = 3 + int(round(2.4 * (1 - t * t)))
        c.dot(x, y, hx("6a5a3a"))
        c.dot(x, y + 1, hx("4a3c26"))
    # banderines
    cols = ((RED_M, RED_D), (GOLD_M, GOLD_D), (GRN_M, GRN_D),
            (BLUE_M, hx("30346d")), (PUR_M, hx("3a2058")))
    for i, x in enumerate(range(2, 30, 6)):
        base = 5 + int(round(2.4 * (1 - ((x + 2 - 15.5) / 15.5) ** 2)))
        mid, dark = cols[i % len(cols)]
        c.tri(x + 2.5, base + 11, base, 3.0, mid)
        c.col(x + 4, base + 1, base + 8, dark)   # medio en sombra
        c.row(x, x + 5, base, mid)
        c.dot(x, base, hx("f4f0e8"))


@d("decoration_shop_sign", 32, 24)
def _shop_sign(c):
    """Cartel de tienda colgado de un brazo de forja: tabla con marco, un
    caldero pintado y dos argollas. El brazo sale por la izquierda.
    """
    # brazo y montante
    c.col(2, 2, 20, IRON_M)
    c.col(3, 2, 20, IRON_D)
    c.row(2, 22, 3, IRON_M)
    c.row(2, 22, 4, IRON_D)
    c.dot(2, 2, IRON_L)
    c.line(4, 5, 7, 5, IRON_D)                   # tornapunta
    c.line(4, 6, 6, 6, IRON_M)
    # argollas
    for x in (9, 20):
        c.col(x, 5, 7, IRON_L)
    # tabla
    c.rect(6, 8, 24, 18, MD)
    wood_fill(c, 7, 9, 23, 17)
    c.row(6, 24, 8, LT)
    c.col(6, 8, 18, LT)
    c.row(6, 24, 18, XD)
    c.col(24, 8, 18, DK)
    c.frame(7, 9, 23, 17, DK)
    # caldero pintado en el cartel
    c.disc(15, 14, 4.4, 3.4, IRON_D)
    c.disc(14, 13, 3.0, 2.0, IRON_M)
    c.row(10, 20, 11, IRON_M)
    c.dot(13, 10, GRN_L)                         # burbuja
    c.dot(16, 9, GRN_M)


@d("decoration_telescope", 24, 24)
def _telescope(c):
    """Telescopio de laton sobre tripode: tubo inclinado en dos cuerpos, ocular
    y las tres patas abiertas. La inclinacion la dan escalones de 1 px.
    """
    # Tubo TRONCOCONICO: se ensancha hacia la boca. Con grosor constante salia
    # una barra dorada en diagonal y no se entendia que era.
    for i in range(16):
        x = 3 + i
        y = 13 - int(i * 0.5)
        grosor = 2 + i // 4                      # de 2 a 5 px
        c.col(x, y, y + grosor, GOLD_M)
        c.dot(x, y, GOLD_L)                      # filo iluminado arriba
        c.dot(x, y + grosor, GOLD_D)
    c.rect(19, 4, 21, 10, GOLD_M)                # aro de la boca
    c.row(19, 21, 4, GOLD_XL)
    c.row(19, 21, 10, GOLD_D)
    c.col(21, 4, 10, GOLD_D)
    c.rect(1, 12, 3, 15, GOLD_D)                 # ocular
    c.dot(1, 12, GOLD_L)
    for x in (9, 14):                            # abrazaderas
        c.col(x, 11 - (x - 9) // 2, 14 - (x - 9) // 3, GOLD_XL)
    # tripode: tres patas gruesas y abiertas
    c.rect(10, 15, 11, 19, IRON_M)               # columna
    c.col(10, 15, 19, IRON_L)
    for dx, col in ((-5, IRON_M), (5, IRON_D)):
        c.line(10, 19, 10 + dx, 22, col)
        c.line(11, 19, 11 + dx, 22, IRON_D)
    c.col(10, 19, 22, IRON_L)
    c.col(11, 19, 22, IRON_D)
    for x in (4, 9, 15):
        c.row(x, x + 2, 22, IRON_D)


@d("decoration_wardrobe", 20, 32)
def _wardrobe(c):
    """Armario de dos puertas: cornisa, dos hojas con cuarterones, tiradores
    dorados y patas. Elevacion pura: la cornisa es una franja, no una tapa.
    """
    # cornisa
    c.rect(1, 3, 18, 5, MD)
    c.row(1, 18, 3, XL)
    c.row(1, 18, 4, LT)
    c.row(1, 18, 5, XD)
    # cuerpo
    c.rect(2, 6, 17, 27, MD)
    c.col(2, 6, 27, LT)
    c.col(17, 6, 27, DK)
    c.row(2, 17, 27, XD)
    # dos hojas con cuarteron
    for x0 in (3, 10):
        c.rect(x0, 7, x0 + 6, 26, MD)
        c.frame(x0 + 1, 9, x0 + 5, 24, DK)
        c.rect(x0 + 2, 10, x0 + 4, 23, DK)
        c.row(x0 + 2, x0 + 4, 10, XD)
        c.col(x0 + 2, 10, 23, XD)
        c.col(x0, 7, 26, LT)
        c.col(x0 + 6, 7, 26, XD)
    c.col(9, 7, 26, XD)                          # junta central
    # tiradores enfrentados
    c.col(8, 15, 17, GOLD_M)
    c.col(11, 15, 17, GOLD_M)
    c.dot(8, 15, GOLD_XL)
    c.dot(11, 15, GOLD_XL)
    # patas
    for x in (3, 14):
        c.rect(x, 28, x + 2, 29, XD)
