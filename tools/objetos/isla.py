"""Lo que da la isla: los seis ingredientes de los biomas, lo que se hace con ellos,
los ocho hallazgos escondidos y los diez lugares con nombre."""
from math import cos, pi, sin

import numpy as np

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


def hoja_dorada():
    o = O(30).L((-8, 1, 0), (0, 9, 0), 1.1, "oscura")
    for a, r in ((90, 9), (28, 8), (152, 8), (-30, 6), (210, 6)):
        t = a * pi / 180
        o.E(r * .62 * cos(t), 12 + r * .62 * sin(t), 0, r * .62, 2.9, 1.4, "oro", rz=a)
    return o.L((0, 9, 1.6), (0, 18, 1.6), .6, "naranja").L((0, 12, 1.6), (6, 15, 1.6), .5, "naranja").L((0, 12, 1.6), (-6, 15, 1.6), .5, "naranja").D(7, 19, 4, CHISPA, w="fffbe8")


def ascua_dormida():
    o = O(20).E(0, 7, 0, 10, 7.4, 8, "negro").E(-5, 11, 1, 5, 4, 5, "negro").E(6, 5, 3, 5, 4, 5, "negro")
    for a, b in (((-8, 8, 7), (-2, 11, 7)), ((-2, 11, 7), (2, 6, 9)), ((2, 6, 9), (8, 9, 7)), ((2, 6, 9), (1, 2, 8))):
        o.L(a, b, 1.1, "fuego")
    return o.D(3, 19, 0, [".w.", "w..", ".w."], w="ffb040")


def te_dorado():
    o = O(18).C(0, 0, 0, 9, 1.4, "crema").C(0, 1, 0, 5, 8.4, "cristal", r2=8).C(0, 8.4, 0, 7, .9, "oro").T(9.4, 5.4, 0, 2.8, 1, "cristal", eje="z")
    return o.E(0, 9.8, 1, 3.4, .7, 2, "naranja").D(-1, 17, 0, ["w..", ".w.", "w.."], w="fffbe8")


def calientamanos():
    o = O(16).C(0, 0, 0, 7, 3, "hierro").E(0, 9, 0, 8.4, 7.4, 7, "hierro").B(0, 5, 6, 8, 7, 3, "fuego", r=1)
    for x in (-2.6, 0, 2.6):
        o.B(x, 4.6, 7.4, 1, 8, 1.4, "hierro")
    return o.C(0, 15, 0, 3, 2.4, "oro").T(0, 20, 0, 3.4, .8, "oro", eje="z")


def corona_otono():
    o = O(26).T(0, 5, 0, 10, 2, "madera")
    for i in range(9):
        a = i * 2 * pi / 9
        o.E(10 * cos(a), 8.4, 10 * sin(a), 3.4, 4.2, 2.2, ("oro", "naranja", "rojo")[i % 3], rz=-22 * cos(a))
    return o.E(0, 7, 11, 1.7, mat="cristal")


def lacre_ascua():
    o = O(16).C(-3, 0, 0, 3.4, 17, "rojo", rz=16).C(-7.4, 15, 0, 2.6, 4, "fuego", r2=1, rz=16)
    return o.C(6, 0, 3, 6.4, 2.2, "rojo", red=1).D(6, 3, 4, [".o.", "ooo", ".o."], o="ffb040")


def farol_cordillera():
    """Una jaula para ascuas con algo de cada rincón de la isla."""
    o = O(10).C(0, 0, 0, 8.4, 2.6, "hierro").C(0, 2.6, 0, 6.4, 12, "fuego", r2=7.4, red=1).C(0, 14.6, 0, 9.4, 5, "hierro", r2=2.4)
    for x in (-6.4, 6.4):
        o.L((x, 2, 3), (x * 1.1, 15, 3), 1, "hierro")
    o.T(0, 22, 0, 2.8, .9, "oro", eje="z").E(-7.4, 17, 4, 3.4, 1.4, 2, "naranja", rz=30).E(7.2, 17, 4, 2.6, 1.8, 2, "cristal").E(0, 1, 8, 2.2, 1.8, 1.6, "turquesa")
    return o.D(0, 8.6, 8, ["..w..", ".www.", "wwwww", ".www."], w="fffbe0")


lote(**{f.__name__: f for f in (farol_cordillera, hoja_dorada, ascua_dormida, te_dorado, calientamanos, corona_otono, lacre_ascua, bellota_vieja, flor_hielo, farolillo_cienaga, rosa_desierto, infusion_escarcha,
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


# ── lugares con nombre ───────────────────────────────────────────────────
# Se tienen que reconocer de lejos: una silueta cada uno.


@pieza("lugar_circulo", 96, 72, 66, 88, 62)
def circulo():
    o = Obj().E(0, 0, 0, 20, .6, 14, "hoja")
    for x, z, h, g in ((-9, -18, 25, 0), (9, -18, 25, 0), (-28, -7, 19, 5), (28, -7, 17, -6), (-21, 13, 13, -5), (21, 13, 15, 4)):
        o.B(x, 0, z, 7, h, 5, "piedra", r=2, rz=g)
        if h < 25:
            o.E(x - g * h / 115, h, z, 3.6, 1.4, 2.6, "hoja")
    o.B(0, 24.4, -18, 29, 5, 6.4, "piedra", r=1.4)
    return o.C(0, 0, 0, 7, 3, "piedra").E(0, 5, 0, 2.6, mat="cristal").D(0, 13, 0, ["..w..", ".....", "w.w.w", ".....", "..w.."], w="d6f0f8")


@pieza("lugar_torre", 64, 104, 98, 52, 96)
def torre():
    o = Obj().C(0, 0, 0, 13, 6, "piedra", r2=11.4, tex="ladrillo").C(0, 6, 0, 10.4, 44, "piedra", r2=9, tex="ladrillo")
    o.C(0, 48, 0, 13.4, 4, "madera", tex="silla").C(0, 52, 0, 11, 9, "oscura")
    for i in range(6):
        a = i * pi / 3
        o.C(12 * cos(a), 52, 12 * sin(a), 1.1, 9, "clara")
    o.C(0, 60, 0, 16, 17, "rojo", r2=1, tex="hojas").C(0, 76, 0, .8, 9, "oro").B(4.4, 80, 0, 8, 4.4, .8, "oro")
    o.B(0, 0, 11, 8, 13, 4, "oscura", r=1, tex="tv")
    for y in (22, 36):
        o.B(0, y, 9.2, 4, 6, 2.4, "fuego", r=.6)
    return o.E(-10, 2, 9, 5, 5, 3, "hoja").E(10, 9, 5, 3, 8, 3, "hoja")


@pieza("lugar_refugio", 88, 72, 66, 80, 62)
def refugio():
    o = Obj().B(0, 0, 0, 40, 7, 26, "piedra", tex="ladrillo").B(0, 7, 0, 38, 12, 24, "madera", tex="th")
    for i in range(7):
        for l in (-1, 1):
            o.B(l * (21 - i * 3.4), 18 + i * 3, 0, 5.8, 3, 31, "blanco" if i > 0 else "oscura", rz=-l * 40)
    o.B(0, 38, 0, 6, 3.4, 31, "blanco", r=1.4).B(0, 0, 13, 9, 15, 2, "oscura", tex="tv").E(2.8, 7, 14.4, 1, mat="oro")
    for x in (-13, 13):
        o.B(x, 8, 12, 7, 7, 2, "fuego").B(x, 8, 13.2, 1, 7, 1, "oscura").B(x, 11, 13.2, 7, 1, 1, "oscura")
    o.C(12, 27, -6, 3.4, 16, "piedra").C(12, 43, -6, 4.2, 2, "blanco")
    return o.E(-24, 1, 10, 9, 5, 6, "blanco").E(25, 1, 8, 8, 4, 6, "blanco").D(12, 54, -6, [".ww.", "ww..", ".w.."], w="efeef4")


@pieza("lugar_observatorio", 80, 80, 74, 72, 70)
def observatorio():
    o = Obj().C(0, 0, 0, 23, 4, "piedra").C(0, 4, 0, 18, 18, "calida", tex="ladrillo").C(0, 22, 0, 20, 3, "oro")
    o.E(0, 25, 0, 18, 17, 18, "azul").C(5, 38, 8, 4.4, 20, "oro", rx=48, rz=-24).C(9, 45, 16, 5, 4, "hierro", rx=48, rz=-24)
    o.B(0, 4, 17, 9, 13, 4, "oscura", tex="tv")
    for x in (-12, 12):
        o.B(x, 9, 13, 5, 7, 3, "fuego", r=1)
    return o.D(-9, 34, 14, ["w..", ".w.", "..."], w="fffbe8").D(-2, 38, 14, ["w"], w="fffbe8").E(-20, 2, 10, 7, 3, 4, "blanco").E(21, 2, 9, 7, 3, 4, "blanco")


@pieza("lugar_palafito", 88, 80, 74, 80, 70)
def palafito():
    o = Obj()
    for x in (-15, 15):
        for z in (-9, 9):
            o.C(x, 0, z, 2, 18, "oscura")
    o.B(0, 17, 0, 42, 3, 28, "clara", tex="tz").B(0, 20, -3, 28, 16, 17, "madera", tex="tv")
    o.C(0, 34, -3, 24, 18, "paja", r2=2, tex="paja").C(0, 51, -3, 2.6, 4, "oscura")
    o.B(-4, 20, 6, 8, 13, 2, "oscura").B(9, 25, 6, 6, 6, 2, "turquesa")
    for i in range(6):
        o.B(-4, 3 * i, 23 - i * 1.6, 9, 1.4, 2, "clara")
    for x in (-19, 19):
        o.C(x, 20, 12, 1, 10, "oscura").C(x, 27, 12, 3, 5, "turquesa", red=1).D(x, 29, 15, ["w"], w="f5ffe8")
    return o.E(-19, 1, 8, 8, 2.4, 5, "bosque").E(20, 1, 6, 8, 2.4, 5, "bosque")


@pieza("lugar_campamento", 104, 64, 58, 96, 54)
def campamento():
    o = Obj()
    for x, m, n, k in ((-25, "rojo", "crema", 1), (24, "azul", "crema", .86)):
        o.C(x, 0, 0, 17 * k, 27 * k, m, r2=1.4)
        for d in (-9, 0, 9):
            o.L((x + d * k, 1, 15.4 * k - abs(d) * .3), (x, 26 * k, 0), 1.5, n)
        o.B(x, 0, 15 * k, 7, 12 * k, 5, "negro", r=2).C(x, 26 * k, 0, .7, 8, "oro").B(x + 3.4, 26 * k + 5, 0, 6, 3.4, .8, m)
    for i in range(7):
        a = i * 2 * pi / 7
        o.E(6 * cos(a), 1, 12 + 5 * sin(a), 2, 1.6, 1.8, "calida")
    o.L((-4, 2, 12), (4, 3, 13), 1.3, "oscura").C(0, 2, 12, 3.4, 9, "fuego", r2=.6)
    return o.B(-5, 0, 24, 13, 1, 7, "violeta").B(10, 0, 22, 7, 6, 6, "clara", tex="th").E(42, 3, 8, 4, 5, 4, "naranja")


@pieza("lugar_molino", 88, 104, 98, 80, 96)
def molino():
    o = Obj().C(0, 0, 0, 17, 5, "piedra", tex="ladrillo").C(0, 5, 0, 15, 40, "crema", r2=10, tex="ladrillo").C(0, 45, 0, 13, 15, "naranja", r2=1.4, tex="hojas")
    o.B(0, 0, 14, 9, 14, 5, "madera", r=1, tex="tv").B(0, 25, 11.4, 6, 7, 3, "fuego", r=.8).C(0, 46, 14, 3, 8, "oscura", eje="z")
    for i in range(4):
        a = i * pi / 2 + .5; u = np.array([cos(a), sin(a), 0]); v = np.array([-sin(a), cos(a), 0]); c = np.array([0, 46, 18])
        o.L(c, c + u * 31, 1.1, "oscura")
        for k in range(5):
            b = c + u * (9 + k * 5)
            o.L(b, b + v * 7.4, .8, "oscura").L(b + u * 2.4 + v * 1.4, b + u * 2.4 + v * 7, 1.4, "blanco")
    return o.E(0, 46, 19, 2.6, mat="oro").E(-15, 2, 10, 6, 4, 4, "naranja").E(17, 2, 9, 6, 4, 4, "oro").C(22, 0, 12, 4, 7, "paja")


@pieza("lugar_glorieta", 80, 72, 66, 72, 62)
def glorieta():
    o = Obj().C(0, 0, 0, 24, 3, "calida").C(0, 3, 0, 21, 2, "clara")
    for i in range(6):
        a = i * pi / 3 + pi / 6
        o.C(18 * cos(a), 5, 18 * sin(a), 1.6, 22, "blanco")
        if i not in (0, 1, 2):
            b = a + pi / 3
            o.L((18 * cos(a), 12, 18 * sin(a)), (18 * cos(b), 12, 18 * sin(b)), 1, "blanco")
    o.C(0, 27, 0, 23, 3, "oro").C(0, 30, 0, 23, 14, "rojo", r2=3, tex="hojas").E(0, 46, 0, 3, mat="oro")
    o.C(0, 5, 0, 4, 6, "madera").C(0, 11, 0, 7, 1.4, "madera").C(0, 12.4, 0, 2.4, 4, "crema")
    for x, z, m in ((-22, 12, "naranja"), (22, 12, "oro"), (-13, 21, "rojo"), (14, 21, "naranja")):
        o.E(x, 1.4, z, 6, 2.6, 3.4, m)
    return o


@pieza("lugar_fragua", 88, 80, 74, 80, 70)
def fragua():
    o = Obj()
    for x, y, z, r in ((-19, 9, -4, 13), (19, 9, -4, 13), (-12, 25, -6, 13), (12, 25, -6, 13), (0, 34, -7, 13), (-29, 3, 2, 8), (29, 3, 2, 8)):
        o.E(x, y, z, r, r * .9, r * .8, "negro")
    o.B(0, 0, 5, 21, 23, 9, "fuego", r=6).B(0, 0, 8, 13, 15, 7, "negro", r=4)
    for a, b in (((-10, 24, 6), (-17, 33, 4)), ((10, 24, 6), (19, 30, 4)), ((0, 25, 6), (3, 38, 4)), ((-14, 10, 7), (-25, 13, 5)), ((14, 10, 7), (26, 11, 5))):
        o.L(a, b, 1.3, "fuego")
    o.B(0, 0, 19, 7, 5, 6, "hierro").B(0, 5, 19, 15, 4, 7, "hierro", r=1).L((4, 11, 19), (11, 15, 21), 1, "madera").B(3, 9.4, 19, 5, 4, 4, "piedra")
    return o.C(0, 44, -7, 5, 9, "hierro", r2=4).D(0, 56, -7, ["..o.", ".y..", "..o.", ".o.."], o="ff7a30", y="ffe07a")


@pieza("lugar_faro", 72, 120, 114, 60, 112)
def faro():
    o = Obj().E(0, 0, 0, 21, 6, 15, "piedra").E(-13, 2, 6, 8, 6, 6, "piedra").E(14, 2, 5, 8, 5, 6, "piedra")
    for i in range(5):
        o.C(0, 4 + i * 12, 0, 13 - i * 1.1, 12, "rojo" if i % 2 else "blanco", r2=11.9 - i * 1.1, red=.1)
    o.C(0, 64, 0, 12, 3, "hierro").C(0, 67, 0, 6.4, 11, "fuego").C(0, 78, 0, 9.4, 8, "rojo", r2=1).E(0, 87, 0, 1.8, mat="oro")
    for i in range(8):
        a = i * pi / 4
        o.C(10.6 * cos(a), 67, 10.6 * sin(a), .8, 5, "hierro")
    o.T(0, 72, 0, 10.6, .8, "hierro").B(0, 4, 12, 8, 13, 3, "madera", r=1, tex="tv")
    for y in (28, 46):
        o.B(0, y, 10.4 - y * .06, 4, 6, 3, "azul", r=.6)
    return o


# ── la historia de los ogros (godot/scripts/data/ogros.gd) ───────────────


class Nevado(Obj):
    """Con marcas en la nieve por debajo: sin contorno, que son suelo y no cosa."""
    marcas = ()
    al_lado = 26   # la pieza sale centrada; las huellas van a su izquierda

    def pinta(self, *a, **k):
        im = np.roll(super().pinta(*a, **k), self.al_lado, 1)
        y, x = np.mgrid[:im.shape[0], :im.shape[1]]
        for d, c in ((0, (250, 251, 253)), (-1, (150, 176, 210))):   # primero todos los bordes
            for cx, cy, rx, ry in self.marcas:
                m = (((x - cx) / (rx + d + .6)) ** 2 + ((y - cy - d * .5) / (ry + d + .6)) ** 2 <= 1) & ((im[..., 3] < 255) | (im[..., :3] == c).all(-1) | (im[..., :3] == (250, 251, 253)).all(-1))
                im[m] = (*c, 255)
        return im


def _pisada(x, y, k):
    return [(x + d * k, y + e * k, 2.6 * k, 2.2 * k) for d, e in ((-7, -5), (-2.4, -7), (2.6, -7), (7, -5))] + [(x, y, 8 * k, 4.6 * k)]


@pieza("lugar_huellas", 112, 64, 44, 46, 38)
def huellas():
    """Pisadas en la nieve, unas grandes y otras a saltitos, y una roca con cuernos."""
    o = Nevado()
    for l in (-1, 1):
        x = 37 + l * 6.4
        o.L((x, 24, -11), (x + l * 4.6, 33, -11), 2.6, "crema", 1)
    for x, y, z, r in ((37, 8, -8, 15), (26, 6, -6, 9), (50, 6, -5, 9), (38, 17, -9, 11)):
        o.E(x, y, z, r, r * .84, r * .7, "piedra")
    o.marcas = [m for q in ((15, 53, 1.2), (40, 45, 1.), (17, 32, .85), (39, 24, .7)) for m in _pisada(*q)]
    o.marcas += [m for q in ((54, 58, .5), (67, 53, .5), (79, 58, .5), (92, 53, .5)) for m in _pisada(*q)]
    return o.E(37, 25.6, -9, 9, 2.4, 6, "blanco").E(51, 13, -4, 6, 2, 5, "blanco").E(25, 13, -5, 5, 1.8, 4, "blanco")


@pieza("lugar_tiendas", 112, 72, 64, 104, 62)
def tiendas():
    """Las tiendas de retales y la olla."""
    o = Obj()
    for x, z, k, m, n in ((-30, -6, 1., "madera", "rojo"), (31, -6, 1., "calida", "turquesa"), (1, -15, .84, "madera", "violeta")):
        for d in (-1, 1):
            o.L((x - d * 3, 40 * k, z), (x + d * 5, 47 * k, z), 1.3, "crema")
        o.C(x, 0, z, 18 * k, 42 * k, m, r2=1.6)
        o.B(x, 0, z + 14 * k, 8, 14 * k, 6, "negro", r=2)
        o.B(x - 8 * k, 14 * k, z + 11 * k, 5.4, 6, 2.4, n, rz=8, rx=-20).B(x + 7 * k, 20 * k, z + 8 * k, 5, 5, 2.4, "crema", rz=-10, rx=-20)
        o.E(x, 40 * k, z, 3.4, 1.8, 3.4, "blanco")
    for i in range(7):
        a = i * 2 * pi / 7
        o.E(10 * cos(a), 1.4, 17 + 8 * sin(a), 2.6, 2, 2.4, "piedra")
    o.C(0, 1.4, 17, 8, 6, "fuego", r2=5).C(0, 6, 17, 8, 9, "caldero", r2=10.4, red=1).T(0, 15, 17, 9.6, 1.2, "hierro").C(0, 14.4, 17, 8.4, 1.2, "naranja")
    o.L((3, 15, 17), (12, 27, 17), 1.2, "clara")
    return o.D(-2, 24, 17, [".ww.", "ww..", ".w..", "..w."], w="efeef4").E(-34, 2, 20, 8, 2.4, 3, "oscura").E(-34, 4, 20, 7.4, 1.2, 2.6, "blanco")


@pieza("lugar_trono", 96, 88, 78, 82, 78)
def trono():
    """Un sillón de hielo para alguien enorme, con su cojín."""
    o = Obj()
    o.B(0, 0, -2, 34, 16, 22, "cristal", r=1.5).B(0, 14, -12, 34, 40, 6, "cristal", r=1)
    for x, h in ((-15, 12), (0, 22), (15, 12)):
        o.C(x, 52, -12, 6, h, "cristal", r2=.6)
    o.B(0, 20, -8.6, 22, 28, 2, "rojo", r=1).B(0, 15, 0, 22, 4, 16, "blanco", r=2)
    for x in (-16, 16):
        o.B(x, 12, 0, 6, 15, 18, "cristal", r=1.5).E(x, 27.4, 0, 4, 1.8, 9.6, "blanco")
    for x, h in ((-36, 34), (36, 30)):
        o.C(x, 0, 2, 5, h, "cristal", r2=1)
    for x, y in ((-5, 40), (5, 40), (0, 34)):
        o.E(x, y, -7, 1.1, mat="oro")
    return o.E(-27, 2, 6, 9, 3, 6, "blanco").E(27, 2, 6, 9, 3, 6, "blanco")


def _farolon(luz):
    """El encargo: cuatro patas y una jaula donde cabría una casa."""
    o = Obj()
    for x in (-1, 1):
        for z in (-1, 1):
            o.L((x * 20, 0, z * 9), (x * 9, 42, z * 4), 2, "hierro")
        o.L((x * 16, 16, 9), (-x * 11, 34, 6), 1, "hierro")
    o.B(0, 41, 0, 26, 4, 18, "hierro").C(0, 45, 0, 11, 36, "fuego" if luz else "cristal", r2=15, red=1)
    for a in range(6):
        t = a * pi / 3 + pi / 6
        o.L((11.6 * cos(t), 45, 11.6 * sin(t)), (15.6 * cos(t), 81, 15.6 * sin(t)), 1.1, "hierro")
    o.T(0, 62, 0, 13.6, 1, "hierro").C(0, 81, 0, 19, 11, "hierro", r2=5).E(0, 88, 0, 13, 3.6, 10, "blanco").T(0, 96, 0, 3.4, 1.1, "hierro", eje="z")
    o.E(-22, 1.6, 8, 9, 2.6, 6, "blanco").E(23, 1.6, 7, 8, 2.4, 6, "blanco")
    return o.D(0, 62, 16, ["..ww..", ".wwww.", "wwwwww", "wwwwww", ".wwww.", "..ww.."], w="fffbe0") if luz else o


@pieza("lugar_cima", 88, 112, 104, 72, 102)
def cima():
    return _farolon(False)


@pieza("lugar_cima_luz", 88, 112, 104, 72, 102)
def cima_luz():
    return _farolon(True)


@pieza("villa_puesto_ogro", 64, 48, 42, 52, 42)
def puesto_ogro():
    """El de Migas: bollos del tamaño de una almohada y un toldo de retales."""
    o = Obj().B(0, 0, 4, 42, 12, 12, "madera", tex="tv").B(0, 12, 4, 46, 2, 15, "clara")
    for x in (-20, 20):
        o.L((x, 0, -6), (x, 34, -6), 1.3, "oscura")
    for i, m in enumerate(("rojo", "crema", "violeta", "crema", "turquesa")):
        o.B(-19 + i * 9.5, 33, 0, 9.5, 2, 20, m, rx=16)
    for x, k in ((-13, 1.), (0, 1.2), (13, .9)):
        o.E(x, 16, 4, 6 * k, 3.6 * k, 5 * k, "naranja").E(x - 1, 18 + k, 5, 2.6, 1, 2, "crema")
    return o


@pieza("lugar_tambor", 104, 72, 60, 96, 60)
def tambor_hundido():
    """El tambor grande, medio hundido y con público."""
    o = Obj().E(0, 0, 4, 45, 1.6, 22, "oscura").E(-6, 1, 12, 34, 1.4, 12, "bosque")
    o.C(0, 1, 0, 28, 21, "madera", r2=30, tex="tv", rz=-9)
    o.E(0, 1, 27, 34, 2.6, 9, "oscura").E(-14, 2, 33, 12, 1.6, 4, "bosque")
    o.C(4, 19, 0, 31.4, 4, "rojo", rz=-9).C(4.4, 22.4, 0, 28.6, 1.4, "crema", rz=-9)
    for i in range(7):
        a = i * pi / 6
        x, z = 30 * cos(a), 30 * sin(a)
        o.L((x + 1, 3, z), (x * 1.03 + 3.6 + 3 * (-1) ** i, 19 - x * .15, z * 1.03), .9, "crema")
    for x, z, k in ((-12, 4, 1.), (6, 10, 1.5), (19, -4, .9), (-3, -12, .9), (-34, 19, 1.)):
        y = 24.6 - x * .15 if abs(x) < 30 else 2
        o.E(x, y + 2.4 * k, z, 4 * k, 2.9 * k, 3.4 * k, "hoja").E(x, y + 1.8 * k, z + 1.6 * k, 3 * k, 1.8 * k, 2.4 * k, "verde")
        for s in (-1, 1):
            o.E(x + s * 2 * k, y + 5 * k, z + 1.4 * k, 1.2 * k, None, None, "blanco").E(x + s * 3.6 * k, y + 1 * k, z + 1 * k, 1.6 * k, 1.2 * k, 2 * k, "hoja")
    for x, z, h in ((-42, 4, 25), (-38, -4, 32), (-44, -6, 20), (40, 8, 22), (43, 0, 30), (37, -8, 34)):
        o.L((x, 0, z), (x + 1.4, h, z), .8, "bosque").C(x + 1.2, h - 7, z, 1.6, 7, "oscura")
    return o


@pieza("siege_huerto", 48, 36, 32, 44, 28)
def siege_huerto():
    """Lo que hay que defender: las coles."""
    o = Obj().E(0, 0, 0, 20, 3, 11, "oscura")
    for x, z, r in ((-10, -3, 6), (10, -3, 6), (0, 4, 7.4)):
        o.E(x, 5, z, r, r * .8, r, "hoja").E(x, 6.4, z + 1, r * .62, r * .66, r * .7, "verde")
        for l in (-1, 1):
            o.E(x + l * r * .8, 4, z + 1, r * .5, r * .55, r * .6, "bosque", rz=l * 24)
    return o.B(-17, 0, 6, 1.8, 17, 1.8, "madera").B(-17, 13, 7, 9, 6, 1.4, "clara", rz=5)
