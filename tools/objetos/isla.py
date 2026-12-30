"""Lo que da la isla: los cuatro ingredientes de los biomas, lo que se hace con ellos
y los ocho hallazgos escondidos por el mapa."""
from math import cos, pi, sin

from decoracion import cristal
from iconos import O
from iconos_mas import CHISPA, ESTRELLA, botella, lote, tintero
from motor import Obj
from patio import pieza

# ── ingredientes y recetas (32x32) ───────────────────────────────────────


def _bellota(o, x=0, y=0, k=1.0):
    o.E(x, y + 7 * k, 0, 6.4 * k, 8 * k, 6 * k, "clara").E(x, y + 1 * k, 0, 1.4 * k, 2 * k, 1.4 * k, "oscura")
    return o.C(x, y + 10 * k, 0, 7.6 * k, 5 * k, "madera", r2=4.4 * k, tex="silla").L((x, y + 14 * k, 0), (x + 2 * k, y + 19 * k, 0), 1.1 * k, "oscura")


def bellota_vieja():
    o = _bellota(O())
    return o.E(8, 17, 0, 5, 1.6, 3, "hoja", rz=30).D(-2.4, 7, 6, ["w", "w"], w="fffbe8")


def flor_hielo():
    o = O(40).L((0, -3, 0), (0, 8, -1), 1.1, "turquesa")
    for i in range(6):
        a = i * pi / 3 + pi / 6
        o.E(7 * cos(a), 13 + 7 * sin(a), 0, 5.6, 2.7, 1.6, "cristal", rz=i * 60 + 30)
    return o.E(0, 13, 2, 3.2, mat="blanco").D(0, 13, 6, CHISPA, w="ffffff")


def farolillo_cienaga():
    o = O(14).C(0, 0, 0, 2.6, 12, "crema", r2=2).C(-7, 0, 1, 1.6, 6, "crema", r2=1.2)
    o.C(0, 10, 0, 10, 9, "turquesa", r2=3.4, red=2).C(-7, 5, 1, 5, 5, "turquesa", r2=1.6, red=1)
    for x, y in ((-4, 13), (3, 15), (5, 12)):
        o.E(x, y, 8, 1.4, mat="agua")
    return o.D(9, 6, 0, CHISPA, w="a8ece0")


def rosa_desierto():
    o = O(24)
    for i, (x, z, r, g) in enumerate(((-6, 2, 7, 38), (6, 2, 7, -38), (0, -3, 8, 4), (-3, 5, 6, 64), (4, 6, 6, -66))):
        o.E(x, 8 + (i == 2) * 4, z, r, 7, 1.5, "calida" if i % 2 else "clara", rz=g)
    return o.C(0, 0, 0, 9, 3, "clara", r2=7)


def infusion_escarcha():
    o = O(18).C(0, 0, 0, 5, 1.6, "azul").C(0, 1, 0, 6, 9, "blanco", r2=9.4).C(0, 9.4, 0, 8, .9, "cristal")
    o.T(10.4, 6, 0, 3, 1.1, "blanco", eje="z")
    return o.D(-2, 17, 0, ["w..", ".w.", "w..", ".w."], w="d6f0f8").D(0, 6, 9, CHISPA, w="6dc2ca")


def pan_bellota():
    o = O(26).E(0, 5, 0, 11, 6.4, 7, "naranja")
    for x in (-5, 0, 5):
        o.L((x - 1.6, 11, 2), (x + 1.6, 10, 5), .9, "crema")
    return _bellota(o, 8, 0, .5)


def farol_cienaga():
    o = O(12).C(0, 0, 0, 7, 2.4, "hierro").C(0, 2, 0, 5.6, 11, "turquesa", red=1.4).C(0, 13, 0, 7, 4, "hierro", r2=2.6)
    o.T(0, 20, 0, 3, .8, "hierro", eje="z")
    for x in (-5.4, 5.4):
        o.C(x, 2, 2, .8, 11, "hierro")
    return o.D(0, 8, 7, ["..w..", ".www.", "wwwww", "..c..", "..c.."], w="f5ffe8", c="f6e4c0")


def reloj_sol():
    o = O(38).C(0, 0, 0, 11, 3, "piedra").C(0, 3, 0, 9, .8, "clara").L((0, 3.4, 4), (0, 11, -5), 1.1, "oro").L((0, 3.4, 4), (0, 4, -5), .9, "oro")
    for i in range(8):
        o.E(7.4 * cos(i * pi / 4), 4, 7.4 * sin(i * pi / 4), .9, mat="oscura")
    return o


def amuleto_bellota():
    o = O(8).T(0, 19, 0, 7, .8, "oro", eje="z")
    return _bellota(o, 0, -2, .82).E(0, 4, 5, 2, mat="amatista")


def tinta_cienaga():
    return tintero("turquesa", "cristal", CHISPA, w="f5ffe8")


def carta_isla():
    o = O(50).B(0, 0, 0, 24, 1.4, 18, "crema").C(-12, 1, 0, 2, 19, "clara", eje="z").C(12, 1, 0, 2, 19, "clara", eje="z")
    return o.D(0, 2, 0, ["..aaaaaa..", ".aawwwgga.", "aagggggdda", "aabgggggdda", ".abbgggdda", "..aaaaaa.."],
               a="52b9fe", w="ffffff", g="63ab3e", d="ecd096", b="3b7d4f")


def esfera_vientos():
    o = O(12).C(0, 0, 0, 7, 2.6, "oro", r2=5).C(0, 2, 0, 3, 3, "oro").E(0, 13, 0, 9, mat="cristal").T(0, 13, 0, 9.6, .8, "oro", rz=24)
    return o.D(0, 13, 9, [".ww.gg.", "ww...gg", "w..o..g", "bb...dd", ".bb.dd."], w="ffffff", g="63ab3e", d="f0a850", b="7240b8", o="f6c964")


lote(**{f.__name__: f for f in (bellota_vieja, flor_hielo, farolillo_cienaga, rosa_desierto, infusion_escarcha,
                               pan_bellota, farol_cienaga, reloj_sol, amuleto_bellota, tinta_cienaga, carta_isla, esfera_vientos)})

# ── hallazgos ────────────────────────────────────────────────────────────


@pieza("secreto_cueva", 48, 40, 37, 42, 34)
def cueva():
    o = Obj()
    for x, y, r in ((-13, 5, 8), (13, 5, 8), (-10, 16, 8), (10, 16, 8), (0, 22, 9), (-17, 2, 5), (18, 2, 5)):
        o.E(x, y, -2, r, r * .9, r * .8, "piedra")
    o.E(0, 8, 3, 8.4, 12, 6, "negro")
    for x, y, h in ((-6, 0, 8), (6, 0, 6)):
        cristal(o, x, 7, h, 1.8, "cristal")
    return o.E(-9, 23, 0, 7, 2.4, 6, "blanco").E(8, 25, 0, 8, 2.6, 6, "blanco")


@pieza("secreto_trineo", 48, 32, 28, 42, 24)
def trineo():
    o = Obj()
    for z in (-6, 6):
        o.L((-15, 1, z), (14, 1, z), 1, "oscura").L((14, 1, z), (19, 6, z), 1, "oscura")
        for x in (-9, 8):
            o.L((x, 1, z), (x, 6, z), .9, "oscura")
    o.B(-1, 6, 0, 26, 2.2, 13, "madera", tex="tz").B(-6, 8, 0, 11, 8, 10, "rojo").B(-6, 8, 0, 2, 8.6, 10.8, "oro")
    return o.E(6, 11, 0, 5, 4.4, 5, "paja").E(-6, 17, 0, 6, 1.8, 5, "blanco").E(-14, .6, 8, 6, 1.6, 3, "blanco")


@pieza("secreto_cabana", 64, 64, 60, 56, 54)
def cabana():
    o = Obj().B(0, 0, 0, 30, 18, 22, "madera", tex="th").B(0, 0, 11, 9, 13, 2, "oscura", tex="tv").E(2.6, 6.4, 12.6, .9, mat="oro")
    for x in (-10, 10):
        o.B(x, 7, 11, 6, 6, 1.4, "fuego").B(x, 7, 12, .9, 6, 1, "oscura").B(x, 9.6, 12, 6, .9, 1, "oscura")
    for i in range(6):
        for l in (-1, 1):
            o.B(l * (17.5 - i * 3.2), 17 + i * 3, 0, 5.2, 3, 27 - i * .4, "hoja" if i % 2 else "bosque", rz=-l * 38)
    o.B(0, 35, 0, 5, 3, 26, "bosque").C(10, 26, -5, 2.8, 14, "piedra")
    return o.E(-14, 1, 13, 5, 3.4, 3, "hoja").E(15, 1, 13, 4, 3, 3, "hoja")


@pieza("secreto_setas", 56, 40, 36, 50, 32)
def setas():
    o = Obj().E(0, 0, 0, 13, .8, 11, "hoja")
    for i in range(9):
        a = i * 2 * pi / 9; x, z = 19 * cos(a), 15 * sin(a); h = 4 + (i * 7 % 4)
        o.C(x, 0, z, 1.3, h, "crema").C(x, h - .5, z, 3.8, 3.6, "rojo" if i % 3 else "violeta", r2=1.2, red=.8)
    return o.E(0, 8, 0, 2.4, mat="fuego").D(-5, 14, 0, CHISPA, w="fffbe8").D(6, 12, 0, ["w"], w="fffbe8")


@pieza("secreto_barca", 56, 36, 32, 50, 26)
def barca():
    o = Obj()
    for i, (y, a, c) in enumerate(((3, 15, 5), (6, 18, 6.6), (9, 20, 7.6))):
        o.E(0, y, 0, a, 3, c, "madera" if i % 2 else "oscura", rz=7)
    o.E(0, 12, 0, 16.4, 4, 5.4, "negro", rz=7).B(-5, 9, 0, 3, 1.4, 11, "clara").B(6, 10, 0, 3, 1.4, 11, "clara")
    o.L((3, 9, 5), (-14, 17, 10), .9, "clara").E(-15, 17.6, 10, 3, 1.4, 1.4, "clara")
    return o.E(12, 3, 7, 5, 2.4, 3, "hoja").E(-13, 1.6, 6, 6, 2, 3, "bosque")


@pieza("secreto_idolo", 40, 56, 52, 32, 48)
def idolo():
    o = Obj().B(0, 0, 0, 22, 5, 16, "piedra", r=1).B(0, 5, 0, 15, 26, 11, "piedra", r=3).E(0, 31, 0, 8.4, 5, 6.4, "piedra")
    o.B(0, 13, 6, 3, 8, 3, "piedra", r=1)
    for x in (-4, 4):
        o.E(x, 22, 5.4, 2.4, 1.7, 1.4, "turquesa")
    o.B(0, 9.4, 5.8, 8, 1.6, 1.4, "negro")
    return o.E(-7, 32, 2, 5, 2.4, 4, "hoja").E(8, 6, 6, 5, 2.4, 3, "hoja").E(7, 20, 3, 2, 5, 3, "hoja")


@pieza("secreto_ruinas", 64, 56, 52, 56, 48)
def ruinas():
    o = Obj().B(0, 0, 0, 44, 3, 18, "calida", r=.6)
    for x, h in ((-16, 30), (-1, 17), (16, 30)):
        o.C(x, 3, 0, 4, h, "calida", r2=3.4, tex="tv").B(x, 3, 0, 10, 2.4, 10, "calida")
        if h > 20:
            o.B(x, 32, 0, 10, 2.6, 10, "calida")
    o.B(12, 34.6, 0, 19, 4.4, 9, "calida", rz=0).C(-4, 3, 11, 3.4, 12, "calida", eje="x")
    return o.D(12, 37, 5, ["o.o.o.o"], o="b8662e").E(20, 1, 9, 9, 2.6, 5, "clara").E(-18, 1, 9, 8, 2, 4, "clara")


@pieza("secreto_botella", 32, 24, 21, 26, 17)
def botella_mar():
    o = Obj().E(0, .6, 0, 12, 1.6, 7, "clara")
    o.C(-1, 5, 0, 4.6, 13, "cristal", eje="x").C(8, 5.4, 0, 2, 5, "cristal", eje="x").C(11, 5.4, 0, 2.3, 2.4, "madera", eje="x")
    return o.C(-1, 5, 3, 2.4, 9, "crema", eje="x").B(0, 5, 5.4, 1.4, 4, 1, "rojo")
