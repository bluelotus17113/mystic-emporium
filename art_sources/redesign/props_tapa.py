#!/usr/bin/env python3
"""TAPA HORIZONTAL — los ocho que PixelLab no puede dibujar.

Todos tienen una superficie plana arriba (lamina de agua, bandeja, losa,
brocal). Se probaron cuatro recetas distintas con el modelo y las ocho veces
dibujo la cara superior en fuga, que es justo lo que prohibe el contrato
("nada de mostrar 2+ caras de un mismo volumen"). `init_image` tampoco salva:
hereda el escorzo de la imagen de partida.

Aqui la perspectiva se CONSTRUYE en vez de pedirse, con una sola regla:

    una superficie horizontal se dibuja como una ELIPSE MUY APLASTADA (ry ~ 0.3
    de rx) o como una FRANJA de 2-3 filas, y su volumen se sugiere solo con el
    canto frontal debajo. Nunca hay lineas en fuga ni caras laterales.

Es la misma convencion cenital de Minish: el agua de un estanque se ve como una
mancha, no como un rombo.

Convenciones de encuadre iguales que el resto: nada en y=0, final en y=h-4,
contenido entre x=1 y x=w-2, luz arriba-izquierda.
"""
from props import d, hx, stone_fill  # noqa: F401

OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))
XD, DK, MD, LT, XL = OAK
STONE_D, STONE_M, STONE_L, STONE_XL = hx("5a5966"), hx("8a8996"), hx("a3a7c2"), hx("c8ccdd")
AGUA_D, AGUA_M, AGUA_L, AGUA_XL = hx("2f6f8a"), hx("4fa4b8"), hx("7fd0d8"), hx("c0f0f0")
GRN_D, GRN_M, GRN_L = hx("346524"), hx("63ab3e"), hx("8fc84f")
TEJA_D, TEJA_M, TEJA_L = hx("7a3524"), hx("a8503a"), hx("c87a5c")
IRON_D, IRON_M, IRON_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
FLAME_D, FLAME_M, FLAME_L = hx("c04a18"), hx("f08828"), hx("ffd070")
SEED = hx("d8b060")
TIERRA_D, TIERRA_M = hx("753027"), hx("ab5130")


def lamina(c, cx, cy, rx, ry, d_, m_, l_):
    """Superficie de agua vista desde arriba: elipse aplastada con dos brillos.

    Nada de rombo ni de borde en fuga: en cenital una lamina es una mancha, y
    lo unico que dice "liquido" son los reflejos horizontales.
    """
    c.disc(cx, cy, rx, ry, m_)
    c.disc(cx - rx * 0.15, cy - ry * 0.25, rx * 0.72, ry * 0.5, l_)
    c.ring(cx, cy, rx, ry, d_)
    c.row(int(cx - rx * 0.5), int(cx + rx * 0.1), int(cy - ry * 0.3), l_)
    c.row(int(cx - rx * 0.2), int(cx + rx * 0.45), int(cy + ry * 0.35), d_)


def canto(c, x0, x1, y, alto, d_, m_, l_):
    """Canto frontal de una pieza horizontal: franja plana bajo la superficie.

    Es lo unico que comunica grosor. No lleva lineas convergentes.
    """
    c.rect(x0, y, x1, y + alto, m_)
    c.row(x0, x1, y, l_)
    c.row(x0, x1, y + alto, d_)
    c.col(x1, y, y + alto, d_)


# ===========================================================================
@d("decoration_bird_bath", 20, 24)
def _bird_bath(c):
    """Pila para pajaros: pie de piedra y copa con agua. La copa se ve como una
    elipse de agua con su anillo de piedra, no como un cuenco en escorzo.
    """
    # pie
    c.rect(7, 12, 12, 19, STONE_M)
    c.col(7, 12, 19, STONE_L)
    c.col(12, 12, 19, STONE_D)
    c.disc(9.5, 20, 6.0, 1.8, STONE_M)           # basa
    c.row(4, 15, 19, STONE_L)
    c.row(4, 15, 21, STONE_D)
    # copa: anillo de piedra + lamina de agua dentro
    c.disc(9.5, 8, 9.0, 3.4, STONE_M)
    c.row(1, 18, 6, STONE_L)
    lamina(c, 9.5, 8, 7.0, 2.2, AGUA_D, AGUA_M, AGUA_L)
    canto(c, 2, 17, 10, 1, STONE_D, STONE_M, STONE_L)
    c.dot(4, 7, AGUA_XL)                         # destello


@d("decoration_birdfeeder", 20, 28)
def _birdfeeder(c):
    """Comedero: poste, bandeja plana con grano y tejadillo a dos aguas.

    La bandeja es una FRANJA con su canto: se ve el grano encima porque los
    granos son puntos sueltos, no porque la tabla este en fuga.
    """
    # poste
    c.col(9, 16, 23, MD)
    c.col(10, 16, 23, DK)
    c.dot(9, 16, LT)
    c.row(6, 13, 23, XD)                         # zapata
    # bandeja
    c.disc(9.5, 15, 8.5, 1.6, MD)                # borde superior aplastado
    canto(c, 1, 18, 15, 2, XD, MD, LT)
    for x, y in ((5, 14), (8, 13), (11, 14), (14, 13), (7, 14), (12, 13)):
        c.dot(x, y, SEED)                        # grano
    c.dot(6, 13, hx("f0d898"))
    # tejadillo
    c.tri(9.5, 2, 8, 8.0, TEJA_M)
    for i in range(7):
        hw = 8.0 * (i / 6.0)
        c.dot(int(round(9.5 - hw)), 2 + i, TEJA_L)
        c.dot(int(round(9.5 + hw)), 2 + i, TEJA_D)
    c.row(1, 18, 8, TEJA_D)
    c.col(9, 9, 15, DK)                          # tirante central


@d("decoration_birdhouse", 20, 24)
def _birdhouse(c):
    """Casita de pajaros sobre poste: fachada frontal con agujero y percha, y
    tejado a dos aguas. Fachada plana pura, sin faldon lateral.
    """
    c.col(9, 15, 20, MD)                         # poste
    c.col(10, 15, 20, DK)
    c.row(6, 13, 20, XD)
    # cuerpo
    c.rect(3, 8, 16, 16, LT)
    c.col(3, 8, 16, XL)
    c.col(16, 8, 16, DK)
    c.row(3, 16, 16, XD)
    for x in range(5, 16, 3):                    # tablas verticales
        c.col(x, 9, 15, MD)
    # agujero + percha
    c.disc(9.5, 11, 2.8, 2.8, hx("2e1c10"))
    c.ring(9.5, 11, 3.2, 3.2, DK)
    c.col(9, 14, 15, DK)
    c.dot(8, 10, hx("4a3020"))
    # tejado
    c.tri(9.5, 2, 8, 9.0, TEJA_M)
    for i in range(7):
        hw = 9.0 * (i / 6.0)
        c.dot(int(round(9.5 - hw)), 2 + i, TEJA_L)
        c.dot(int(round(9.5 + hw)), 2 + i, TEJA_D)
    c.row(1, 18, 8, TEJA_D)


@d("decoration_brazier", 20, 28)
def _brazier(c):
    """Brasero: copa de hierro con brasas y llama, sobre tripode.

    La boca abierta es una elipse aplastada; las brasas viven DENTRO de ella.
    """
    # tripode
    for dx in (-5, 0, 5):
        c.line(9 + dx // 2, 18, 9 + dx, 23, IRON_M if dx <= 0 else IRON_D)
    c.row(3, 6, 23, IRON_D)
    c.row(12, 15, 23, IRON_D)
    c.row(8, 11, 23, IRON_D)
    # copa
    c.disc(9.5, 13, 8.5, 4.6, IRON_M)
    c.disc(9.5, 12, 7.6, 3.0, IRON_D)            # hueco
    c.row(1, 18, 11, IRON_L)                     # labio iluminado
    canto(c, 2, 17, 15, 2, hx("2f2e38"), IRON_M, IRON_L)
    # brasas dentro de la boca
    c.disc(9.5, 12, 6.0, 2.0, FLAME_D)
    c.disc(8.5, 11.5, 4.0, 1.3, FLAME_M)
    c.dot(6, 11, FLAME_L)
    c.dot(12, 12, FLAME_L)
    # llama
    c.tri(9.5, 3, 11, 3.6, FLAME_D)
    c.tri(9.5, 5, 11, 2.4, FLAME_M)
    c.tri(9.0, 7, 10, 1.2, FLAME_L)


@d("decoration_fountain", 28, 28)
def _fountain(c):
    """Fuente de dos pilones: cada lamina de agua es una elipse aplastada, y el
    chorro central sube en columna. Ningun pilon enseña su cara superior en
    escorzo — se ven el agua y el canto, y nada mas.
    """
    # pilon inferior
    c.disc(13.5, 20, 12.5, 4.0, STONE_M)
    c.row(1, 26, 18, STONE_L)
    lamina(c, 13.5, 20, 10.5, 2.8, AGUA_D, AGUA_M, AGUA_L)
    canto(c, 2, 25, 22, 2, STONE_D, STONE_M, STONE_L)
    # fuste
    c.rect(11, 12, 16, 18, STONE_M)
    c.col(11, 12, 18, STONE_L)
    c.col(16, 12, 18, STONE_D)
    # pilon superior
    c.disc(13.5, 11, 7.5, 2.6, STONE_M)
    c.row(6, 21, 10, STONE_L)
    lamina(c, 13.5, 11, 5.8, 1.6, AGUA_D, AGUA_M, AGUA_L)
    canto(c, 7, 20, 12, 1, STONE_D, STONE_M, STONE_L)
    # chorro
    c.col(13, 3, 9, AGUA_L)
    c.col(14, 3, 9, AGUA_XL)
    c.disc(13.5, 2, 2.2, 1.6, AGUA_XL)
    for x, y in ((10, 8), (17, 8), (9, 14), (19, 14)):
        c.dot(x, y, AGUA_L)                      # gotas cayendo


@d("decoration_garden_pond", 32, 24)
def _garden_pond(c):
    """Estanque: lamina de agua con orla de piedras, nenufares y un pez.

    El caso mas puro del lote — un estanque en cenital ES una mancha. Lo unico
    que le da relieve es la orla de cantos, cada uno con su brillo arriba-izq.
    """
    lamina(c, 15.5, 11, 14.0, 7.5, AGUA_D, AGUA_M, AGUA_L)
    # orla de piedras alrededor
    import math
    for i in range(14):
        a = i / 14.0 * 2 * math.pi
        x = 15.5 + math.cos(a) * 14.2
        y = 11 + math.sin(a) * 7.8
        c.disc(x, y, 2.0, 1.5, STONE_M)
        c.dot(int(x - 1), int(y - 1), STONE_L)
    # nenufares
    for cx, cy in ((9, 9), (21, 13)):
        c.disc(cx, cy, 3.0, 1.8, GRN_M)
        c.disc(cx - 0.6, cy - 0.5, 1.8, 1.0, GRN_L)
        c.dot(cx + 2, cy, GRN_D)
    c.dot(9, 8, hx("f5ffe8"))                    # florecilla
    c.dot(10, 8, hx("ffd196"))
    # pez
    c.disc(17, 8, 2.2, 1.0, hx("f08828"))
    c.dot(19, 8, hx("c04a18"))
    c.dot(15, 8, hx("ffd070"))


@d("decoration_stone_path", 32, 24)
def _stone_path(c):
    """Sendero de losas: piedras TUMBADAS, cada una una elipse aplastada con su
    brillo arriba-izquierda y su sombra abajo-derecha. Sin junta en fuga.
    """
    losas = ((6, 6, 5.0), (17, 7, 4.4), (26, 6, 3.6),
             (9, 12, 5.4), (20, 13, 4.8),
             (5, 18, 4.6), (15, 19, 5.0), (25, 18, 4.0))
    for x, y, r in losas:
        c.disc(x, y, r, r * 0.62, STONE_M)
        c.disc(x - r * 0.2, y - r * 0.2, r * 0.62, r * 0.36, STONE_L)
        c.ring(x, y, r, r * 0.62, STONE_D)
        c.dot(int(x - r * 0.5), int(y - r * 0.4), STONE_XL)
    # hierba asomando entre las juntas
    for x, y in ((12, 9), (23, 10), (11, 16), (29, 14), (2, 13)):
        c.col(x, y, y + 1, GRN_M)
        c.dot(x + 1, y + 1, GRN_D)


@d("decoration_wishing_well", 28, 32)
def _wishing_well(c):
    """Pozo de los deseos: brocal circular con el agua al fondo, dos montantes,
    tejadillo y manivela con cubo.

    El brocal es un anillo de piedra visto desde arriba (elipse aplastada) con
    la lamina oscura dentro: asi se lee "hueco" sin dibujar el interior en fuga.
    """
    # brocal
    c.disc(13.5, 22, 12.0, 4.6, STONE_M)
    stone_fill(c, 2, 20, 25, 26)
    c.row(2, 25, 19, STONE_L)                    # labio iluminado
    c.disc(13.5, 22, 8.6, 3.0, hx("22303a"))     # hueco
    c.disc(13.5, 22.5, 6.6, 2.0, AGUA_D)         # agua al fondo
    c.dot(10, 22, AGUA_M)
    canto(c, 3, 24, 25, 2, hx("3d3c47"), STONE_M, STONE_L)
    # montantes
    for x in (4, 21):
        c.col(x, 8, 20, MD)
        c.col(x + 1, 8, 20, DK)
        c.dot(x, 8, LT)
    # tejadillo
    c.tri(13.5, 1, 8, 12.5, TEJA_M)
    for i in range(8):
        hw = 12.5 * (i / 7.0)
        c.dot(int(round(13.5 - hw)), 1 + i, TEJA_L)
        c.dot(int(round(13.5 + hw)), 1 + i, TEJA_D)
    c.row(1, 26, 8, TEJA_D)
    # eje y manivela
    c.row(5, 21, 11, DK)
    c.row(5, 21, 12, MD)
    c.col(22, 11, 14, IRON_M)
    c.row(22, 24, 14, IRON_M)
    # cubo colgando
    c.col(13, 13, 15, hx("6a5a3a"))
    c.rect(11, 16, 15, 19, MD)
    c.row(11, 15, 16, LT)
    c.row(11, 15, 19, XD)
    c.row(11, 15, 17, IRON_M)
