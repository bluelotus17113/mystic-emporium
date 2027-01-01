#!/usr/bin/env python3
"""Los demás clientes en grande, uno por episodio, montados con piezas_anime.py.

    python3 tools/personajes/gente_anime.py [npc_nombre …]

Pose 0 es la de estar; la 1 y la 2, con lo que toca en su episodio (ver
godot/scripts/data/episodios/). Escribe donde clientes_anime.py.
"""
from math import cos, pi, sin

import clientes_anime as C
from piezas_anime import *   # noqa: F403

OJO = (.9, .84)
MUJER = (1., .92)


def nadie(*_):
    pass


def ficha(piel, pelo, iris, **k):
    d = dict(piel=piel, pelo=pelo, iris=iris, giro=4, menton=42, quijada=2, ojo=OJO, rubor="f8a692", guino=0, boca=33,
             detras=nadie, tocado=nadie, cuerpo=nadie, mechones=CORTO, poses=[CRUZA] * 3, manga=CREMA)
    d.update(k)
    if "bajo" in d and d["bajo"] is None:
        del d["bajo"]
    return d


CHAL_ = C.CHAL
CASTANO_ = A.CASTANO
PARDO = ("52333f", "8e4d57", "d27d2c")
MIEL = ("753027", "d27d2c", "f8cc60")
MAR = ("2f354f", "4fa4b8", "92e8c0")
BOSQUE = ("2f5753", "3b7d4f", "c8d45d")
CIELO = ("2b3a6e", "5a9ad8", "b4ecdc")
LILA = ("54307c", "8a5cc4", "b48ce8", "e0c8ff")   # Azabache, ya pintado
UVA = ("3a2058", "7d4bb0", "f8a6b2")


# --- Objetos de una sola historia -------------------------------------------------
def lacre(b, x=12, y=160, col=ROJO):
    b.elipse(x, y, 6, 6, col[2], [([(x, y - 7), (x + 7, y - 7), (x + 7, y + 7), (x, y + 7)], col[1])], LINEA)


def espada_envainada(b):
    b.c.translate(0, 140)
    b.c.rotate(-.75)
    b.forma([(-58, -7, 1), (30, -7, 1), (30, 7, 1), (-58, 7, 1), (-66, 0, 1)], ROJO[2], [([(-70, 1), (34, 1), (34, 9), (-70, 9)], ROJO[1])], LINEA)
    for x in (-50, -22, 6):
        b.forma([(x, -8, 1), (x + 8, -8, 1), (x + 8, 8, 1), (x, 8, 1)], ORO[2], [([(x, 1), (x + 9, 1), (x + 9, 9), (x, 9)], ORO[1])], LINEA)
    b.forma([(30, -16, 1), (37, -16, 1), (37, 16, 1), (30, 16, 1)], ORO[2], [([(30, 2), (38, 2), (38, 17), (30, 17)], ORO[1])], LINEA)
    b.forma([(37, -4, 1), (56, -4, 1), (56, 4, 1), (37, 4, 1)], CUERO[2], (), LINEA)
    b.elipse(60, 0, 6, 6, "4fa4b8", (), LINEA)


def mapa(cruz=True, R=CREMA, arena=False):
    def f(b):
        b.forma([(-38, 116, 1), (-13, 122, 1), (13, 115, 1), (38, 121, 1), (38, 168, 1), (13, 163, 1), (-13, 170, 1), (-38, 164, 1)], R[2], [([(-13, 110), (13, 110), (13, 174), (-13, 174)], R[1])], LINEA)
        b.linea([(-30, 152), (-18, 140), (-4, 146), (8, 134), (22, 138)], "df5235", 1.6)
        for x, y in ((-26, 128), (-20, 125), (2, 156), (9, 154), (26, 152)):
            b.forma([(x - 5, y + 3, 1), (x, y - 5, 1), (x + 5, y + 3, 1)], "d27d2c" if arena else "63ab3e", (), None)
        if cruz:
            b.linea([(20, 126), (28, 134)], "a02b63", 2.4)
            b.linea([(28, 126), (20, 134)], "a02b63", 2.4)
    return f


def cantimplora(b):
    b.elipse(0, 146, 25, 23, MADERA[1], [([(4, 118), (30, 118), (30, 172), (0, 172), (14, 146)], MADERA[0])], LINEA)
    b.elipse(0, 146, 16, 14.5, MADERA[2], [([(-10, 138), (-2, 133), (0, 138), (-8, 146)], MADERA[3])], MADERA[0])
    b.forma([(-7, 114, 1), (7, 114, 1), (7, 125, 1), (-7, 125, 1)], CUERO[2], (), LINEA)
    b.linea([(-24, 138), (-34, 112), (-12, 100), (18, 102), (34, 116), (24, 138)], CUERO[1], 2.4)


def moneda(b):
    b.elipse(0, 140, 17, 17, ORO[1], (), LINEA)
    b.elipse(-1, 139, 13.5, 13.5, ORO[2], [([(-14, 130), (0, 124), (6, 130), (-10, 144)], ORO[3])], ORO[0])
    estrella_(b, -1, 140, 8)


def cucharon(b):
    b.c.translate(0, 140)
    b.c.rotate(-.6)
    b.forma([(-20, -3, 1), (56, -3, 1), (56, 4, 1), (-20, 4, 1)], ACERO[2], [([(-22, 1), (58, 1), (58, 6), (-22, 6)], ACERO[1])], LINEA)
    b.elipse(58, 0, 5, 5, ACERO[2], [([(56, -2), (60, -2), (60, 2), (56, 2)], ACERO[0])], LINEA)
    b.forma([(-54, -10, 1), (-16, -10, 1), (-18, 8), (-34, 18), (-50, 8)], ACERO[2], [([(-34, -12), (-14, -12), (-14, 20), (-38, 20)], ACERO[1])], LINEA)
    b.elipse(-35, -10, 19, 5, "df5235", (), LINEA)


def sobre_real(b):
    b.forma([(-34, 118, 1), (34, 118, 1), (34, 164, 1), (-34, 164, 1)], BLANCO[3], [([(-36, 146), (36, 146), (36, 168), (-36, 168)], BLANCO[2])], LINEA)
    b.linea([(-34, 118, 1), (0, 144, 1), (34, 118, 1)], BLANCO[1], 1.5)
    b.linea([(-30, 121, 1), (30, 121, 1), (30, 161, 1), (-30, 161, 1), (-30, 121, 1)], ORO[2], 1.3)
    lacre(b, 0, 143)
    b.linea([(-3, 145), (-3, 141), (0, 143), (3, 141), (3, 145)], ORO[3], 1.2)


def maletin(R, cruz=None):
    def f(b):
        b.linea([(-12, 122), (-11, 112), (11, 112), (12, 122)], CUERO[0], 4)
        b.linea([(-12, 122), (-11, 113), (11, 113), (12, 122)], R[1], 2)
        b.forma([(-34, 122, 1), (34, 122, 1), (37, 168, 1), (-37, 168, 1)], R[2], [([(14, 120), (40, 120), (40, 170), (18, 170)], R[1]), ([(-34, 122), (34, 122), (34, 127), (-34, 127)], R[3])], LINEA)
        b.linea([(-35, 138), (35, 138)], R[0], 1.6)
        if cruz:
            b.elipse(0, 146, 12, 12, BLANCO[3], (), LINEA)
            b.linea([(0, 139), (0, 153)], cruz, 4.4)
            b.linea([(-7, 146), (7, 146)], cruz, 4.4)
    return f


def llave(M=ORO, r=.5):
    def f(b):
        b.c.translate(0, 140)
        b.c.rotate(-r)
        b.linea([(-6, 0), (40, 0)], LINEA, 8)
        for x in (28, 37):
            b.linea([(x, 0), (x, 11)], LINEA, 7.4)
            b.linea([(x, 0), (x, 10)], M[1], 4.4)
        b.linea([(-6, 0), (40, 0)], M[2], 5)
        b.linea([(-6, -1.4), (38, -1.4)], M[3], 1.3)
        b.elipse(-20, 0, 16, 15, M[2], [([(-20, 0), (0, 0), (0, 18), (-36, 18)], M[1])], LINEA)
        b.elipse(-20, 0, 8, 7.4, "3a2f4c", (), LINEA)
    return f


def vela_(torcida=False, encendida=True):
    def f(b):
        b.forma([(-20, 164), (0, 160), (20, 164), (14, 172), (-14, 172)], ORO[2], [([(2, 158), (24, 158), (20, 176), (2, 176)], ORO[1])], LINEA)
        p = [(-8, 164, 1), (-3, 150), (-12, 136), (-5, 118, 1), (9, 120, 1), (3, 136), (12, 150), (8, 164, 1)] if torcida else [(-8, 164, 1), (-8, 120, 1), (8, 120, 1), (8, 164, 1)]
        b.forma(p, CREMA[3], [([(2, 116), (16, 116), (16, 168), (3, 168), (7, 150), (-2, 136)], CREMA[1])], LINEA)
        x = 2 if torcida else 0
        b.linea([(x, 119), (x + 1, 113)], LINEA, 1.6)
        if encendida:
            b.forma([(x, 91, 1), (x + 9, 105), (x + 1, 115), (x - 8, 106)], "ff9440", [([(x, 97), (x + 5, 107), (x + 1, 114), (x - 4, 107)], "fff0a8")], "df5235")
    return f


def diploma(b):
    hoja_(CREMA, 64, 50, 0)(b)
    b.linea([(-27, 120, 1), (27, 120, 1), (27, 160, 1), (-27, 160, 1), (-27, 120, 1)], ORO[1], 1.4)
    for i, w in enumerate((18, 12, 20, 15)):
        b.linea([(-w, 128 + i * 6), (w, 128 + i * 6)], "656e97", 1.4 if i else 2.4)
    for s in (-1, 1):
        b.forma([(18, 152, 1), (18 + s * 6, 170, 1), (18 + s * 2, 167, 1)], AZUL[1], (), LINEA)
    estrella_(b, 18, 153, 8)


def maceta(hojas=VERDE, flor=None, R=LADRILLO):
    def f(b):
        for a, x in ((-18, -4), (16, 4), (-8, -2), (8, 2), (0, 0)):
            b.forma([(x - 2, 140, 1), (a - 7, 122), (a * 1.2, 100 + abs(a) * .6, 1), (a + 7, 122), (x + 2, 140, 1)], hojas[2], [([(a, 104), (a + 12, 104), (a + 12, 142), (x, 142)], hojas[1])], hojas[0])
        if flor:
            for x, y in ((0, 102), (-16, 112), (16, 114)):
                for k in range(5):
                    b.elipse(x + 4.5 * cos(k * 1.257), y + 4.5 * sin(k * 1.257), 3.4, 3.4, flor[2], (), flor[0])
                b.elipse(x, y, 2.4, 2.4, ORO[2])
        b.forma([(-20, 142, 1), (20, 142, 1), (15, 172, 1), (-15, 172, 1)], R[2], [([(5, 140), (22, 140), (22, 174), (5, 174)], R[1])], LINEA)
        b.forma([(-23, 136, 1), (23, 136, 1), (23, 146, 1), (-23, 146, 1)], R[2], [([(6, 134), (25, 134), (25, 148), (6, 148)], R[1]), ([(-22, 138), (-4, 138), (-4, 140), (-22, 140)], R[3])], LINEA)
    return f


def plano_jardin(b):
    hoja_(CREMA, 74, 52, 0)(b)
    b.linea([(-30, 158), (-12, 150), (-2, 136), (14, 130), (30, 122)], "d8b070", 5)
    for x, y, r, k in ((-22, 128, 8, "63ab3e"), (-8, 124, 5, "3b7d4f"), (16, 150, 9, "63ab3e"), (4, 156, 4, "f8a6b2"), (28, 142, 4, "ff9440"), (-26, 144, 4, "9d6dff")):
        b.elipse(x, y, r, r * .9, k, (), LINEA)


def campana_mano(b):
    b.forma([(-5, 104, 1), (5, 104, 1), (5, 124, 1), (-5, 124, 1)], CUERO[2], (), LINEA)
    b.elipse(0, 167, 5, 5, ORO[0], (), LINEA)
    b.forma([(-8, 122), (8, 122), (15, 136), (17, 152), (26, 164, 1), (-26, 164, 1), (-17, 152), (-15, 136)], ORO[2], [([(5, 118), (30, 118), (30, 168), (9, 168)], ORO[1]), ([(-10, 130), (-5, 126), (-7, 150), (-13, 154)], ORO[3])], LINEA)
    b.linea([(-18, 154), (0, 157), (18, 154)], ORO[0], 1.5)


def farolillo(R=ROJO):
    def f(b):
        b.linea([(0, 104), (0, 116)], LINEA, 1.6)
        b.forma([(-10, 118), (10, 118), (24, 132), (24, 152), (10, 166), (-10, 166), (-24, 152), (-24, 132)], R[2], [([(9, 112), (28, 112), (28, 172), (9, 172)], R[1]), ([(-8, 122), (4, 122), (7, 142), (4, 162), (-8, 162)], ORO[3])], LINEA)
        for y in (128, 142, 156):
            b.linea([(-23, y), (0, y + 3), (23, y)], R[0], 1.2)
        for y in (114, 166):
            b.forma([(-9, y, 1), (9, y, 1), (9, y + 6, 1), (-9, y + 6, 1)], ORO[1], (), LINEA)
    return f


def saco(b):
    b.forma([(-10, 120), (10, 120), (24, 138), (30, 160), (18, 172), (-18, 172), (-30, 160), (-24, 138)], MADERA[1], [([(8, 116), (34, 116), (34, 176), (12, 176), (18, 150)], MADERA[0]), ([(-18, 138), (-10, 130), (-14, 150), (-22, 158)], MADERA[2])], LINEA)
    b.forma([(-14, 108, 1), (-4, 112), (4, 107, 1), (14, 110, 1), (8, 122), (-8, 122)], MADERA[1], (), LINEA)
    b.linea([(-10, 120), (0, 123), (10, 120)], ROJO[2], 3)
    for x, y in ((24, 112), (33, 120)):
        b.elipse(x, y, 5, 5, ORO[2], (), LINEA)


def malabares(b):
    for x, y, R in ((-37, 88, ROJO), (-17, 112, MOSTAZA), (37, 88, AZUL), (15, 124, VERDE)):
        b.elipse(x, y, 9, 9, R[2], [([(x + 1, y - 10), (x + 10, y - 10), (x + 10, y + 10), (x - 2, y + 10), (x + 4, y)], R[1]), ([(x - 6, y - 3), (x - 2, y - 7), (x, y - 5), (x - 4, y)], R[3])], LINEA)


def catalejo(b):
    b.c.translate(0, 140)
    b.c.rotate(-.5)
    for x, r, R in ((-44, 8, CUERO), (-14, 10.5, ORO), (18, 13, CUERO)):
        b.forma([(x, -r, 1), (x + 32, -r, 1), (x + 32, r, 1), (x, r, 1)], R[2], [([(x - 1, 2), (x + 33, 2), (x + 33, r + 1), (x - 1, r + 1)], R[1]), ([(x, -r + 2), (x + 32, -r + 2), (x + 32, -r + 5), (x, -r + 5)], R[3])], LINEA)
    b.forma([(48, -15, 1), (54, -15, 1), (54, 15, 1), (48, 15, 1)], ORO[2], [([(48, 2), (56, 2), (56, 16), (48, 16)], ORO[1])], LINEA)


def caracola(b):
    b.forma([(-32, 146), (-24, 126), (-4, 116), (16, 122), (26, 138), (34, 160, 1), (12, 166), (-14, 168)], ROSA[2], [([(-34, 152), (0, 150), (36, 156), (36, 172), (-34, 172)], ROSA[1]), ([(-20, 130), (-4, 121), (8, 124), (-8, 130), (-18, 140)], ROSA[3])], LINEA)
    b.linea([(-22, 148), (-16, 134), (-2, 128), (10, 134), (10, 146), (0, 150), (-8, 144), (-2, 138)], ROSA[0], 1.8)
    b.forma([(12, 162), (20, 148), (32, 158, 1), (24, 166)], "fff0e0", (), ROSA[0])


def flauta(b):
    b.c.translate(0, 142)
    b.c.rotate(-.35)
    b.forma([(-52, -6, 1), (50, -5, 1), (50, 5, 1), (-52, 6, 1)], MADERA[2], [([(-54, 1), (52, 1), (52, 8), (-54, 8)], MADERA[1])], LINEA)
    for x in (-42, 38):
        b.forma([(x, -7, 1), (x + 5, -7, 1), (x + 5, 7, 1), (x, 7, 1)], VERDE[2], (), LINEA)
    for x in range(-22, 32, 9):
        b.elipse(x, -1, 2.2, 2.2, LINEA)


def martillo(b):
    b.c.translate(0, 140)
    b.c.rotate(-.35)
    b.forma([(-5, -20, 1), (5, -20, 1), (5, 44, 1), (-5, 44, 1)], MADERA[1], [([(1, -22), (7, -22), (7, 46), (1, 46)], MADERA[0])], LINEA)
    b.forma([(-32, -44, 1), (22, -44, 1), (34, -32, 1), (22, -18, 1), (-32, -18, 1)], ACERO[2], [([(-34, -28), (36, -28), (36, -16), (-34, -16)], ACERO[1]), ([(-30, -42), (20, -42), (20, -39), (-30, -39)], ACERO[3])], LINEA)
    b.linea([(-22, -44), (-22, -18)], ACERO[0], 1.6)


def bufanda(R=ROJO):
    def f(b):
        for x, k in ((-20, 1), (4, 0)):
            b.forma([(x, 126, 1), (x + 20, 126, 1), (x + 21, 182 - k * 12, 1), (x - 1, 182 - k * 12, 1)], R[2], [([(x + 12, 124), (x + 24, 124), (x + 24, 186), (x + 12, 186)], R[1])], LINEA)
            for y in range(134, 176 - k * 12, 12):
                b.linea([(x, y), (x + 20, y)], CREMA[2], 3)
        b.forma([(-26, 120), (0, 112), (28, 120), (28, 136), (0, 142), (-26, 136)], R[2], [([(-28, 130), (30, 130), (30, 144), (-28, 144)], R[1]), ([(-20, 121), (0, 116), (0, 119), (-20, 125)], R[3])], LINEA)
    return f


def ovillo(R=LILA):
    def f(b):
        for s in (-1, 1):
            b.linea([(s * 30, 104), (-s * 12, 158)], LINEA, 5)
            b.linea([(s * 30, 104), (-s * 12, 158)], MADERA[3], 2.4)
            b.elipse(s * 31, 103, 4, 4, ROJO[2], (), LINEA)
        b.elipse(0, 148, 24, 22, R[2], [([(4, 122), (28, 122), (28, 174), (-6, 174), (14, 150)], R[1]), ([(-16, 140), (-6, 130), (-2, 134), (-12, 146)], R[3])], LINEA)
        for k in range(3):
            b.linea([(-18 + k * 5, 158 - k * 3), (-4 + k * 6, 142 - k * 3), (12 + k * 3, 136 - k * 2)], R[0], 1.3)
            b.linea([(-18, 138 + k * 6), (-2, 148 + k * 5), (16, 146 + k * 7)], R[0], 1.2)
    return f


def cuchara(b):
    b.c.translate(0, 140)
    b.c.rotate(.5)
    b.forma([(-3, -8, 1), (3, -8, 1), (4, 44, 1), (-4, 44, 1)], MADERA[2], [([(0, -10), (6, -10), (6, 46), (0, 46)], MADERA[1])], LINEA)
    b.elipse(0, -24, 13, 18, MADERA[2], [([(2, -44), (16, -44), (16, -4), (2, -4)], MADERA[1])], LINEA)
    b.elipse(0, -25, 8.4, 12.5, MADERA[1], [([(-9, -38), (9, -38), (6, -28), (-8, -22)], MADERA[0])])


def dedal(b):
    """Su taza de té: un dedal."""
    b.forma([(-12, 128, 1), (12, 128, 1), (15, 156, 1), (-15, 156, 1)], ACERO[2], [([(3, 126), (18, 126), (18, 158), (4, 158)], ACERO[1])], LINEA)
    b.elipse(0, 128, 12, 3.4, "d27d2c", (), LINEA)
    for y in (137, 144, 151):
        for x in (-8, -2, 4, 10):
            b.elipse(x, y, 1.1, 1.1, ACERO[0])
    b.linea([(-3, 120), (0, 114), (-3, 108)], "dfe0e8", 1.4)


# --- Uno a uno -------------------------------------------------------------------
def pluma_casco(s):
    s.linea([(-30, -56), (-50, -84), (-46, -104)], ROJO[1], 7)
    s.linea([(-30, -56), (-49, -84), (-46, -103)], ROJO[2], 4)


def gaviota(L, v=0):
    b = Capa(CX, TORSO)
    b.c.translate(-54, 54)
    b.linea([(-3, 14), (-3, 20)], NARANJA[1], 2)
    b.linea([(4, 14), (4, 20)], NARANJA[1], 2)
    b.forma([(-34, 8, 1), (-14, -2), (0, -10), (4, -24), (14, -28), (22, -22), (20, -8), (12, 10), (-4, 16)], BLANCO[3], [([(-30, 12), (0, 8), (20, -4), (20, 20), (-30, 20)], BLANCO[2]), ([(-36, 8), (-14, -4), (4, -2), (0, 8), (-16, 10)], ACERO[1])], LINEA)
    b.forma([(20, -23, 1), (32, -18, 1), (20, -15, 1)], NARANJA[2], (), LINEA)
    b.elipse(15, -21, 1.8, 2, LINEA)
    L.pon(b, sombra=(1, 3))


def astas(s):
    for k in (-1, 1):
        for p, g in (([(18, -46), (28, -66), (26, -92), (34, -108)], 7), ([(27, -76), (42, -84), (50, -98)], 5.6), ([(27, -88), (16, -98), (14, -108)], 5)):
            s.linea(espejo(p, k), LINEA, g + 2.4)
        for p, g in (([(18, -46), (28, -66), (26, -92), (34, -108)], 7), ([(27, -76), (42, -84), (50, -98)], 5.6), ([(27, -88), (16, -98), (14, -108)], 5)):
            s.linea(espejo(p, k), MADERA[1], g)
            s.linea(espejo([(x - 1.4, y) for x, y in p], k), MADERA[2], 1.6)
    for i in range(9):
        x = -40 + i * 10
        s.forma([(x - 6, -30 - 8 * cos(x / 30)), (x, -40 - 8 * cos(x / 30), 1), (x + 6, -30 - 8 * cos(x / 30)), (x, -25 - 8 * cos(x / 30))], VERDE[2 + i % 2], [([(x, -52), (x + 8, -52), (x + 8, -20), (x, -20)], VERDE[1 + i % 2])], LINEA, 1)


def gorro_chef(s):
    s.forma([(-37, -36, 1), (-44, -56), (-60, -66), (-56, -92), (-34, -96), (-20, -112), (8, -110), (22, -116), (46, -102), (60, -86), (54, -64), (42, -56), (37, -36, 1), (0, -46)], BLANCO[3],
            [([(14, -122), (68, -110), (66, -56), (40, -34), (20, -38), (32, -70)], BLANCO[2])])
    for x, t in ((-18, -74), (0, -78), (18, -74)):
        s.linea([(x, -54), (x * 1.3, t)], BLANCO[1], 1.4)
    s.forma([(-39, -44), (0, -53), (39, -44), (39, -28), (0, -37), (-39, -28)], BLANCO[3], [([(10, -56), (44, -50), (44, -24), (14, -34)], BLANCO[2])], LINEA)


def tricornio(s):
    s.forma([(-38, -40, 1), (-34, -62), (-14, -74), (14, -74), (34, -62), (38, -40, 1)], NEGRO[2], [([(8, -80), (42, -70), (42, -36), (16, -40)], NEGRO[1])])
    s.forma([(-88, -48, 1), (-58, -56), (-30, -58), (0, -74), (30, -58), (58, -56), (88, -48, 1), (64, -32), (40, -27), (0, -38), (-40, -27), (-64, -32)], NEGRO[2], [([(10, -76), (92, -54), (92, -24), (30, -28), (40, -44)], NEGRO[1]), ([(-76, -48), (-52, -53), (-30, -54), (-50, -48)], NEGRO[3])], LINEA)
    s.linea([(-86, -47), (-58, -54), (-30, -56), (0, -72), (30, -56), (58, -54), (86, -47)], ORO[2], 2)
    s.elipse(0, -52, 8, 7.4, BLANCO[3], (), LINEA)
    for x in (-3, 3):
        s.elipse(x, -53, 2, 2.2, LINEA)
    s.linea([(-4, -46), (4, -46)], LINEA, 1.4)
    s.forma([(44, -50, 1), (52, -76), (70, -90, 1), (72, -70), (58, -48, 1)], NARANJA[2], [([(60, -84), (74, -84), (74, -50), (56, -48)], NARANJA[1])], LINEA)


def rama(s):
    s.linea([(-42, -20), (-22, -35), (0, -36), (22, -35), (42, -20)], VERDE[0], 3)
    for x in (-36, -26, -14, 14, 26, 36):
        y = -37 + abs(x) ** 1.6 * .045
        s.forma([(x - 5, y + 3, 1), (x - 2, y - 9), (x + 6, y - 11, 1), (x + 4, y)], VERDE[2], [([(x, y - 2), (x + 8, y - 12), (x + 6, y + 4)], VERDE[1])], LINEA, 1)


def alitas(a, v):
    """De hada: dos pares, translúcidas de mentira."""
    for s in (-1, 1):
        a.forma([(s * x, y) for x, y in ((24, 74), (50, 20), (96, -20), (122, -12), (118, 26), (88, 66), (50, 92))], MENTA[2], [([(s * x, y) for x, y in ((30, 84), (70, 50), (122, 20), (100, 70), (60, 96))], MENTA[1]), ([(s * x, y) for x, y in ((56, 26), (92, -8), (108, -6), (80, 24))], MENTA[3])], MENTA[0])
        a.forma([(s * x, y) for x, y in ((28, 92), (70, 88), (102, 104), (98, 130), (66, 134), (36, 116))], MENTA[2], [([(s * x, y) for x, y in ((30, 110), (100, 118), (100, 140), (40, 140))], MENTA[1])], MENTA[0])
        a.linea([(s * 28, 86), (s * 70, 30), (s * 108, 0)], MENTA[0], 1.2)


def coletas(R, lazo=ROJO):
    def f(L, v):
        m = Capa(CX, CY)
        for s in (-1, 1):
            m.mechon((s * 44, -6), (s * 84 + v, 10), (s * 66 + v * 2, 84), 17, R, None, lado=s)
            m.mechon((s * 46, -4), (s * 66 + v, 20), (s * 52 + v * 2, 62), 10, R, None, lado=s)
            m.elipse(s * 46, -8, 7, 7, lazo[2], [([(s * 46, -16), (54 * s, -16), (54 * s, 2), (s * 46, 2)], lazo[1])], LINEA)
        L.pon(m, sombra=(2, 2))
    return f


def mechas(R, largo=128):
    """Dos mechones largos por delante de los hombros."""
    def f(L, v):
        m = Capa(CX, CY)
        for s in (-1, 1):
            m.mechon((s * 44, 14), (s * 62 + v, 60), (s * 40 + v * 2, largo), 13, R, None, lado=s)
            m.mechon((s * 40, 20), (s * 48 + v, 66), (s * 52 + v * 2, largo - 20), 9, R, None, lado=s)
        L.pon(m, sombra=(2, 2))
    return f


def barbaza(R, largo=118, lazo=ORO):
    """La de un enano: ancha, a mechones y recogida en dos puntas."""
    def f(L, v):
        c = Capa(CX, CY)
        c.forma([(-43, -2, 1), (-36, 22), (-22, 38), (0, 42), (22, 38), (36, 22), (43, -2, 1), (52, 30), (50, 64), (38, 92), (16, 104), (0, 92), (-16, 104), (-38, 92), (-50, 64), (-52, 30)], R[2],
                [([(12, 36), (48, 0), (58, 40), (44, 96), (10, 110), (22, 70)], R[1]), ([(-44, 24), (-36, 40), (-32, 70), (-42, 62), (-48, 40)], R[3])], R[0])
        for x in (-32, -18, 0, 18, 32):
            c.linea([(x * .8, 46), (x * 1.1, 66), (x * .9, 88)], R[0], 1.3)
        for s in (-1, 1):
            c.mechon((s * 16, 94), (s * 20 + v, 106), (s * 14 + v * 2, largo), 9, R, None, lado=s)
            c.forma([(s * 8, 92), (s * 26, 92), (s * 25, 100), (s * 9, 100)], lazo[2], (), LINEA)
        L.pon(c, sombra=(0, 3))
    return f


def trenzas(R, baja=5):
    def f(L, v):
        m = Capa(CX, CY)
        A.trenza(m, -46, 30, R, baja, v, dx=-1.2)
        A.trenza(m, 46, 30, R, baja, v, dx=1.2)
        L.pon(m, sombra=(2, 2))
    return f


def venda(R=ROJO):
    """Cinta a la frente, con el nudo suelto."""
    def f(s):
        for p in ([(38, -28), (56, -22), (70, -4), (62, 0), (48, -14)], [(38, -26), (52, -12), (56, 12), (48, 10), (40, -10)]):
            s.forma(p, R[1], (), LINEA)
        s.forma([(-42, -28), (-20, -40), (0, -43), (20, -40), (42, -28), (42, -17), (20, -30), (0, -33), (-20, -30), (-42, -17)], R[2], [([(10, -46), (46, -34), (46, -12), (16, -28)], R[1]), ([(-36, -28), (-16, -38), (-16, -35), (-36, -24)], R[3])], LINEA)
    return f


def medalla(t):
    t.linea([(-20, 66), (-8, 96), (0, 108), (8, 96), (20, 66)], ORO[1], 2)
    t.elipse(0, 114, 8, 8, ORO[2], [([(0, 104), (10, 104), (10, 124), (0, 124)], ORO[1])], LINEA)


def barbon(R, largo=110):
    return lambda L, v: C.barba(L, R, largo + v)


def manto_piel(L, v=0):
    """Hombros de piel y correas."""
    t = Capa(CX, TORSO)
    for s in (-1, 1):
        t.forma(espejo([(20, 62, 1), (34, 56), (46, 62, 1), (54, 60), (62, 72, 1), (70, 74), (70, 90, 1), (72, 100), (60, 100, 1), (52, 104), (44, 94, 1), (34, 94), (28, 80)], s), PELLEJO[2], [(espejo([(24, 84), (48, 80), (74, 84), (74, 108), (36, 108)], s), PELLEJO[1]), (espejo([(32, 62), (44, 64), (50, 72), (38, 72)], s), PELLEJO[3])], LINEA)
    L.pon(t, sombra=(0, 3))


GENTE = {
    "npc_aventurero_novato": ficha(ROSADA, RUBIO, MAR, giro=-4, quijada=0, ojo=(1., .95), detras=melena(RUBIO, 24, 46), mechones=PINCHO, bajo=pecas("e09a70"),
        tocado=gorra(VERDE, CUERO, False), cuerpo=ropa(VERDE, "panuelo", ROJO, extra=medalla), manga=CREMA,
        poses=[JARRAS, con(lambda b: (hoja_()(b), lacre(b))), con(espada_envainada, brazos=MIXTA)]),
    "npc_aventurero_veterano": ficha(TOSTADA, PELIRROJO, BOSQUE, quijada=5, ojo=(.9, .82), rubor="df5235", detras=melena(PELIRROJO, 30, 50), mechones=RAYA[:2] + LADO[2:], casquete=casquete(PELIRROJO),
        bajo=junta(cicatriz(1, "c0604a"), pecas("d07a48")), tocado=venda(), sueltos=junta(manto_piel, trenzas(PELIRROJO, 5)), cuerpo=ropa(CUERO, "panuelo", ROJO, a=4, peto=ACERO, ancho_peto=22), manga=NOCHE,
        poses=[JARRAS, con(mapa(arena=True)), con(cantimplora)]),
    "npc_comerciante": ficha(MORENA, NEGRO, MIEL, ojo=MUJER, quijada=-1, rubor="c86a50", detras=melena(NEGRO, 66, 54), mechones=RAYA, casquete=casquete(NEGRO), bajo=labios("a03a40"),
        tocado=junta(venda(VERDE), lambda s: [s.elipse(k * 43, 24, 4, 7, ORO[2], (), LINEA) for k in (-1, 1)]), cuerpo=ropa(VERDE, "alto", MOSTAZA, peto=CREMA, cinto=MOSTAZA, pico=98, extra=medalla), manga=VERDE,
        poses=[MIXTA, con(caja_(AZUL, 56, 40)), con(moneda)]),
    "npc_nino_curioso": ficha(ROSADA, RUBIO, CIELO, giro=-6, quijada=-2, menton=40, ojo=(1.1, 1.05), detras=rizos(RUBIO, 12), mechones=LADO, bajo=pecas("e09a70"),
        tocado=gorra(VERDE), cuerpo=ropa(CREMA, "panuelo", ROJO, flaco=7, extra=lambda t: [t.forma(espejo([(22, 64, 1), (32, 68, 1), (30, 166, 1), (19, 166, 1)], s), NOCHE[2], (), LINEA) for s in (-1, 1)]), manga=CREMA,
        poses=[MIXTA, con(libreta_(ROJO)), DEDO]),
    "npc_cocinero": ficha(TOSTADA, PELIRROJO, MIEL, ojo=(.95, .88), quijada=4, rubor="df5235", detras=melena(PELIRROJO, 20, 47), mechones=CORTO, bajo=pecas("d07a48"), tocado=gorro_chef, sueltos=trenzas(PELIRROJO, 3),
        cuerpo=ropa(BLANCO, "panuelo", ROJO, a=3, cinto=ROJO, botones=ROJO[2]), manga=BLANCO,
        poses=[JARRAS, con(cucharon), con(sobre_real)]),
    "npc_doctor": ficha(ROSADA, MORENO, MAR, detras=melena(MORENO, 14, 45), mechones=LADO, casquete=casquete(MORENO), bajo=junta(gafas(NOCHE[1]), bigote(MORENO, 15, 28, 1)), boca=36,
        cuerpo=ropa(TEAL, "corbata", ROJO, solapa=BLANCO, cinto=None, extra=lambda t: [t.forma(espejo([(20, 64, 1), (50, 70, 1), (62, 196, 1), (24, 196, 1), (18, 130)], s), BLANCO[3 if s < 0 else 2], (), LINEA) for s in (-1, 1)]), manga=BLANCO,
        poses=[CRUZA, con(maletin(ROJO, "df5235")), con(llave())]),
    "npc_caballero": ficha(ROSADA, CANA, CIELO, quijada=5, mechones=NADA, bajo=junta(C.arrugas(ROSADA), bigote(CANA, 24, 27, 5)), boca=36, tocado=yelmo(ACERO, ROJO),
        cuerpo=coraza(ACERO, ROJO, capa=ROJO), sueltos=hombreras(ACERO), manga=ACERO,
        poses=[JARRAS, con(sobre_real), con(taza_())]),
    "npc_mago_iniciado": ficha(ROSADA, MORENO, BOSQUE, giro=-5, quijada=-1, menton=41, ojo=(1.06, 1.), detras=melena(MORENO, 20, 47), mechones=LADO, bajo=gafas(ORO[0], 13),
        tocado=junta(lambda s: (s.c.scale(1.04, 1.), s.c.rotate(.06), A.sombrero(s, AZUL, VERDE), A.ala(s, AZUL, VERDE))), cuerpo=ropa(AZUL, "camisa", VERDE, flaco=4, peto=VERDE, ancho_peto=9, cinto=ORO), manga=AZUL,
        poses=[CRUZA, con(vela_()), con(diploma)]),
    "npc_druida": ficha(TOSTADA, RUBIO, BOSQUE, ojo=MUJER, quijada=-1, elfo=True, detras=melena(RUBIO, 100, 56), mechones=RAYA, casquete=casquete(RUBIO), bajo=labios("c86050"), tocado=astas,
        sueltos=mechas(RUBIO), cuerpo=ropa(VERDE, "alto", ALGA, peto=CREMA, cinto=CUERO, pico=96), manga=VERDE,
        poses=[CRUZA, con(maceta(flor=ROSA)), con(plano_jardin)]),
    "npc_sacerdote": ficha(ROSADA, MORENO, MIEL, quijada=6, ojo=(.84, .78), detras=melena(MORENO, 10, 44), mechones=SIEN, bajo=C.arrugas(ROSADA),
        casquete=lambda f: (casquete(MORENO)(f), f.forma([(-24, -40), (-20, -58), (0, -65), (20, -58), (24, -40), (0, -46)], ROSADA[2], [([(8, -66), (28, -56), (26, -38), (10, -42)], ROSADA[1])], MORENO[0])),
        cuerpo=ropa(BLANCO, "alto", ORO, a=5, pico=94, peto=ORO, ancho_peto=10, cinto=ORO), manga=BLANCO,
        poses=[CRUZA, con(farolillo()), con(campana_mano)]),
    "npc_ladron": ficha(ROSADA, NEGRO, UVA, giro=-5, ojo=(.95, .84), quijada=-1, detras=capucha_detras(NOCHE), mechones=LADO, tocado=capucha(NOCHE, 14), bajo=cicatriz(-1, "d8806a"),
        cuerpo=ropa(NOCHE, "alto", NEGRO, flaco=3, extra=lambda t: t.linea([(-40, 74), (34, 160)], CUERO[2], 7)), manga=NOCHE,
        poses=[MIXTA, con(saco), con(malabares, dy=0)]),
    "npc_pirata": ficha(MORENA, NEGRO, MAR, quijada=5, rubor="c86a50", detras=melena(NEGRO, 44, 53), mechones=SIEN, bajo=junta(perilla(NEGRO, 12, 50), parche(1)), boca=35, tocado=tricornio, sueltos=gaviota,
        cuerpo=ropa(NOCHE, "camisa", BLANCO, a=4, peto=BLANCO, ancho_peto=14, solapa=ROJO, cinto=ORO), manga=NOCHE,
        poses=[JARRAS, con(catalejo), con(caracola)]),
    "npc_elfo_bosque": ficha(ROSADA, RUBIO, BOSQUE, elfo=True, quijada=0, ojo=(1., .9), detras=melena(RUBIO, 84, 54), mechones=RAYA, casquete=casquete(RUBIO), tocado=rama,
        cuerpo=ropa(VERDE, "alto", ALGA, capa=ALGA, flaco=3, cinto=CUERO, pico=96, extra=medalla), manga=VERDE,
        poses=[CRUZA, con(flauta), con(llave(MADERA))]),
    "npc_enano_forjador": ficha(TOSTADA, NARANJA, MIEL, quijada=8, ojo=(.86, .8), rubor="df5235", detras=melena(NARANJA, 30, 52), mechones=CORTO, bajo=bigote(NARANJA, 24, 27, -2), boca=37,
        tocado=gorra(VERDE, CUERO, False), sueltos=barbaza(NARANJA), cuerpo=ropa(VERDE, None, a=12, peto=CUERO, ancho_peto=30, cinto=ORO), manga=CREMA,
        poses=[JARRAS, con(martillo, dy=6), con(campana_mano, dy=6)]),
    "npc_orco_mercenario": ficha(ORCO, NEGRO, ("753027", "df5235", "ffcf70"), quijada=10, ojo=(.9, .8), rubor="3f9a50", mechones=NADA, tinta={"bd6a62": "2f5040"}, orejas=False, detras=lambda a, v: C.ogro_orejas(ORCO)(a), bajo=C.ogro_bajo(ORCO, .8), tocado=cuernos(x=24, alto=24),
        casquete=lambda f: f.forma([(-8, -40), (-12, -70), (0, -96, 1), (12, -72), (9, -40), (0, -34)], NEGRO[2], [([(0, -100), (14, -74), (10, -36), (1, -36)], NEGRO[1])], NEGRO[0]),
        cuerpo=ropa(CUERO, "bufanda", LILA, a=14, extra=lambda t: t.linea([(-54, 84), (44, 160)], ACERO[2], 8)), manga=ORCO,
        poses=[CRUZA, con(bufanda()), con(ovillo())]),
    "npc_halfling": ficha(ROSADA, RUBIO, MIEL, giro=6, quijada=7, menton=40, ojo=(1., .95), elfo=False, detras=rizos(RUBIO, 14), mechones=LADO, casquete=casquete(RUBIO), bajo=pecas("e09a70"),
        cuerpo=ropa(CREMA, "lazo", ROJO, a=10, peto=None, solapa=VERDE, botones=ORO[2], cinto=CUERO), manga=CREMA,
        poses=[JARRAS, con(hoja_(an=40, al=70, rayas=9)), con(cuchara)]),
    "npc_hada_visitante": ficha(ROSADA, ROSA, UVA, giro=-5, quijada=-2, menton=40, ojo=(1.1, 1.05), guino=1, elfo=True, detras=alitas, mechones=LADO, casquete=casquete(ROSA), sueltos=coletas(ROSA), tocado=diadema(VERDE, "df5235"), bajo=labios("d0507a"),
        cuerpo=ropa(CHAL_, "alto", ROSA, flaco=8, cinto=ORO, pico=92), manga=CHAL_,
        poses=[JARRAS, con(dedal), con(llave(r=.9))]),
}


# --- Segunda mitad: sus cosas ------------------------------------------------------
def cuadro(pinta, M=ORO):
    def f(b):
        b.forma([(-36, 112, 1), (36, 112, 1), (36, 168, 1), (-36, 168, 1)], M[2], [([(-38, 162), (30, 162), (30, 110), (38, 110), (38, 170), (-38, 170)], M[1])], LINEA)
        b.forma([(-29, 119, 1), (29, 119, 1), (29, 161, 1), (-29, 161, 1)], "3a2f4c", (), LINEA)
        b.c.save()
        b.ruta([(-28, 120, 1), (28, 120, 1), (28, 160, 1), (-28, 160, 1)])
        b.c.clip()
        pinta(b)
        b.c.restore()
    return f


def amanecer(b):
    for y, k in ((118, "7d4bb0"), (128, "c9557a"), (136, "ff9440"), (143, "f8cc60")):
        b.forma([(-30, y, 1), (30, y, 1), (30, 162, 1), (-30, 162, 1)], k)
    b.elipse(2, 149, 10, 10, "fff0a8")
    b.forma([(-32, 152), (-16, 146), (0, 152), (18, 147), (32, 152), (32, 166), (-32, 166)], "404973")


def caritas(b):
    """Seis maneras de tener cara."""
    b.forma([(-30, 118, 1), (30, 118, 1), (30, 162, 1), (-30, 162, 1)], CREMA[2])
    for i, (p, k) in enumerate(((ROSADA, MORENO), (MORENA, NEGRO), (TOSTADA, PELIRROJO), (OSCURA, NEGRO), (ROSADA, RUBIO), (PALIDA, CANA))):
        x, y = -18 + i % 3 * 18, 131 + i // 3 * 19
        b.elipse(x, y - 2, 8, 7.4, k[2])
        b.elipse(x, y + 1, 6, 6, p[2])
        for s in (-1, 1):
            b.elipse(x + s * 2.4, y + 1, 1, 1.2, LINEA)
        b.linea([(x - 2, y + 4), (x, y + 5), (x + 2, y + 4)], "753027", 1)


def flores(b):
    for x, y in ((-20, 116), (-4, 106), (14, 110), (24, 122), (4, 124)):
        b.linea([(x, y), (0, 156)], VERDE[1], 2.4)
    for x, y, R in ((-20, 116, ROSA), (-4, 106, MOSTAZA), (14, 110, LILA), (24, 122, ROJO), (4, 124, ROSA)):
        for k in range(5 if x != 24 else 3):   # a una le falta un bocado
            b.elipse(x + 6 * cos(k * 1.257), y + 6 * sin(k * 1.257), 4.6, 4.6, R[2], (), R[0])
        b.elipse(x, y, 3.2, 3.2, ORO[2], (), LINEA)
    b.forma([(-20, 134, 1), (20, 134, 1), (6, 172, 1), (-6, 172, 1)], CREMA[3], [([(2, 130), (24, 130), (10, 174), (1, 174)], CREMA[1])], LINEA)
    b.linea([(-10, 154), (10, 154)], ROJO[2], 3)


def candado(b):
    for i, x in enumerate((-38, -28, 28, 38)):
        b.linea([(x - 6, 138 + i % 2 * 5), (x + 6, 142 - i % 2 * 4)], LINEA, 8)
        b.linea([(x - 6, 138 + i % 2 * 5), (x + 6, 142 - i % 2 * 4)], ACERO[1], 4.4)
    b.linea([(-11, 136), (-11, 120), (0, 112), (11, 120), (11, 128)], LINEA, 8)
    b.linea([(-11, 136), (-11, 120), (0, 112), (11, 120), (11, 128)], ACERO[2], 4.6)
    b.forma([(-20, 134, 1), (20, 134, 1), (20, 168, 1), (-20, 168, 1)], ORO[2], [([(6, 132), (22, 132), (22, 170), (6, 170)], ORO[1])], LINEA)
    b.elipse(0, 148, 4, 4, LINEA)
    b.linea([(0, 148), (0, 158)], LINEA, 3)


def farol(b):
    b.linea([(-11, 116), (0, 103), (11, 116)], LINEA, 2)
    b.forma([(-14, 118, 1), (14, 118, 1), (18, 160, 1), (-18, 160, 1)], "ff9440", [([(-8, 126), (8, 126), (10, 156), (-10, 156)], "fff0a8")], LINEA)
    for x in (-15, 0, 15):
        b.linea([(x * .9, 118), (x * 1.1, 160)], NEGRO[1], 2)
    for y, w in ((112, 15), (160, 20)):
        b.forma([(-w, y, 1), (w, y, 1), (w, y + 8, 1), (-w, y + 8, 1)], NEGRO[2], [([(2, y - 1), (w + 2, y - 1), (w + 2, y + 9), (2, y + 9)], NEGRO[1])], LINEA)


def postal(b):
    b.c.rotate(-.05)
    b.forma([(-36, 120, 1), (36, 120, 1), (36, 166, 1), (-36, 166, 1)], BLANCO[3], (), LINEA)
    b.forma([(-32, 124, 1), (32, 124, 1), (32, 162, 1), (-32, 162, 1)], "a4d4f4", [([(-34, 148), (-18, 142), (0, 148), (18, 142), (34, 150), (34, 166), (-34, 166)], BLANCO[3])])
    b.forma([(-8, 146, 1), (-8, 132, 1), (0, 126, 1), (8, 132, 1), (8, 146, 1)], ORO[2], [([(1, 124), (10, 124), (10, 148), (1, 148)], ORO[1])], LINEA)
    b.elipse(22, 132, 4, 4, ORO[2], (), ORO[1])


def plumon(b):
    b.c.translate(0, 138)
    b.c.rotate(.5)
    b.forma([(0, 36, 1), (-14, 18), (-16, -12), (-4, -44, 1), (12, -22), (15, 4), (9, 22)], BLANCO[3], [([(2, 40), (4, -40), (22, -20), (20, 20)], BLANCO[2])], LINEA)
    b.linea([(0, 44), (1, 10), (-2, -34)], ORO[1], 1.8)
    for y in (-8, 8):
        b.linea([(-13, y - 6), (-5, y + 3)], BLANCO[1], 1.3)


def hueso(b):
    b.c.translate(0, 142)
    b.c.rotate(-.35)
    b.forma([(-28, -6, 1), (28, -6, 1), (34, -15), (44, -9), (41, 0), (44, 9), (34, 15), (28, 6, 1), (-28, 6, 1), (-34, 15), (-44, 9), (-41, 0), (-44, -9), (-34, -15)], HUESO[2], [([(-46, 2), (46, 2), (46, 18), (-46, 18)], HUESO[1]), ([(-28, -4), (26, -4), (26, -2), (-28, -2)], HUESO[3])], LINEA)


def tapon(b):
    b.forma([(-20, 120, 1), (20, 120, 1), (14, 166, 1), (-14, 166, 1)], MADERA[3], [([(4, 118), (22, 118), (18, 168), (3, 168)], MADERA[2])], LINEA)
    b.elipse(0, 120, 20, 7, "ffd8a0", (), LINEA)
    for x, y in ((-8, 136), (4, 144), (-4, 154), (9, 132)):
        b.linea([(x, y), (x + 4, y + 1)], MADERA[1], 2)


def botella_rota(b):
    b.forma([(-9, 112, 1), (9, 112, 1), (9, 128), (26, 142), (26, 158), (14, 170), (-14, 170), (-26, 158), (-26, 142), (-9, 128)], LILA[2], [([(5, 110), (30, 110), (30, 174), (8, 174)], LILA[1]), ([(-20, 144), (-12, 138), (-14, 156), (-20, 156)], LILA[3])], LINEA)
    b.forma([(2, 128, 1), (10, 136, 1), (4, 142, 1), (14, 150, 1), (20, 144, 1), (18, 136, 1), (9, 128, 1)], "2b1b35")
    b.forma([(-12, 104, 1), (12, 104, 1), (12, 113, 1), (-12, 113, 1)], ORO[2], [([(2, 102), (14, 102), (14, 115), (2, 115)], ORO[1])], LINEA)
    b.linea([(-24, 150), (-4, 154), (4, 158)], ORO[2], 2)


def cartel(b):
    b.forma([(-3, 150, 1), (4, 150, 1), (4, 186, 1), (-3, 186, 1)], MADERA[1], (), LINEA)
    b.forma([(-36, 114, 1), (26, 114, 1), (40, 132, 1), (26, 150, 1), (-36, 150, 1)], MADERA[3], [([(-38, 138), (44, 138), (44, 152), (-38, 152)], MADERA[2])], LINEA)
    for i, w in enumerate((40, 30)):
        b.linea([(-26, 126 + i * 11), (-26 + w, 126 + i * 11)], CUERO[1], 3)
    b.linea([(18, 124, 1), (27, 132, 1), (18, 140, 1)], ROJO[2], 3)


def periodico(b):
    hoja_(BLANCO, 66, 54, 0)(b)
    b.linea([(-26, 122), (26, 122)], LINEA, 4.4)
    b.linea([(-20, 130), (20, 130)], LINEA, 2)
    b.forma([(-27, 137, 1), (-3, 137, 1), (-3, 160, 1), (-27, 160, 1)], BLANCO[1], [([(-28, 150), (-16, 144), (-2, 152), (-2, 162), (-28, 162)], BLANCO[0])], LINEA)
    b.elipse(-10, 143, 3.4, 3.4, BLANCO[3])
    for i in range(5):
        b.linea([(3, 139 + i * 5), (26 - i % 2 * 5, 139 + i * 5)], BLANCO[0], 1.3)


def balanza(b):
    b.linea([(0, 106), (0, 166)], LINEA, 7)
    b.linea([(0, 106), (0, 166)], ORO[2], 3.6)
    b.linea([(-30, 120), (0, 113), (30, 116)], LINEA, 6)
    b.linea([(-30, 120), (0, 113), (30, 116)], ORO[2], 3)
    b.elipse(0, 106, 5, 5, ORO[3], (), LINEA)
    for s, y in ((-1, 120), (1, 116)):
        for d in (-9, 9):
            b.linea([(s * 30, y), (s * 30 + d, y + 24)], ORO[0], 1.3)
        b.forma([(s * 30 - 13, y + 24, 1), (s * 30 + 13, y + 24, 1), (s * 30 + 7, y + 32), (s * 30 - 7, y + 32)], ORO[2], [([(s * 30 + 1, y + 20), (s * 30 + 15, y + 20), (s * 30 + 15, y + 36), (s * 30 + 1, y + 36)], ORO[1])], LINEA)
    b.forma([(-16, 166, 1), (16, 166, 1), (20, 174, 1), (-20, 174, 1)], ORO[2], (), LINEA)


def olla(b):
    for x in (-9, 5):
        b.linea([(x, 118), (x + 3, 111), (x - 1, 104)], "dfe0e8", 1.6)
    for s in (-1, 1):
        b.linea([(s * 26, 142), (s * 36, 144), (s * 34, 152), (s * 25, 152)], NEGRO[1], 4)
    b.forma([(-27, 132, 1), (27, 132, 1), (26, 156), (16, 170), (-16, 170), (-26, 156)], ROJO[2], [([(8, 130), (30, 130), (30, 172), (10, 172)], ROJO[1]), ([(-23, 138), (-16, 138), (-14, 158), (-21, 154)], ROJO[3])], LINEA)
    b.forma([(-30, 126), (0, 118), (30, 126), (30, 134), (-30, 134)], ROJO[2], [([(-32, 130), (32, 130), (32, 136), (-32, 136)], ROJO[1])], LINEA)
    b.elipse(0, 118, 5, 4, ORO[2], (), LINEA)


def tarro(R=ROSA):
    def f(b):
        b.forma([(-22, 120, 1), (22, 120, 1), (26, 130), (26, 162), (20, 172), (-20, 172), (-26, 162), (-26, 130)], "cfe6ea", [([(-30, 136), (30, 136), (30, 176), (-30, 176)], R[2]), ([(8, 136), (30, 136), (30, 176), (10, 176)], R[1])], LINEA)
        b.forma([(-25, 110, 1), (25, 110, 1), (25, 121, 1), (-25, 121, 1)], ORO[2], [([(4, 108), (28, 108), (28, 123), (4, 123)], ORO[1])], LINEA)
        b.linea([(-20, 138), (-19, 158)], "f5ffe8", 2)
        b.forma([(-13, 142, 1), (13, 142, 1), (13, 160, 1), (-13, 160, 1)], CREMA[3], (), LINEA)
        b.linea([(-8, 148), (8, 148)], "656e97", 1.3)
        b.linea([(-8, 154), (4, 154)], "656e97", 1.3)
    return f


def baston(b):
    b.c.translate(0, 142)
    b.c.rotate(.28)
    b.linea([(0, 54), (0, -58)], LINEA, 9)
    b.linea([(0, 54), (0, -58)], MADERA[1], 6)
    b.linea([(-1.6, 54), (-1.6, -58)], MADERA[3], 1.4)
    b.forma([(-16, -58, 1), (-14, -76), (0, -86), (14, -76), (16, -58, 1), (8, -66), (0, -54), (-8, -66)], ORO[2], [([(2, -90), (20, -76), (18, -52), (2, -52)], ORO[1])], LINEA)
    b.elipse(0, -72, 8.4, 8.4, VIOLETA[2], [([(0, -82), (10, -82), (10, -62), (-4, -62)], VIOLETA[1]), ([(-6, -76), (-1, -79), (-3, -72)], VIOLETA[3])], LINEA)


def pintura(R=LILA):
    def f(b):
        b.linea([(-22, 128), (0, 104), (22, 128)], ACERO[0], 1.8)
        b.forma([(-22, 126, 1), (22, 126, 1), (20, 170, 1), (-20, 170, 1)], ACERO[2], [([(6, 124), (24, 124), (24, 172), (6, 172)], ACERO[1])], LINEA)
        b.forma([(-22, 126, 1), (22, 126, 1), (21, 138), (14, 150), (8, 138), (0, 142), (-6, 158), (-12, 140), (-21, 138)], R[2], [([(6, 124), (24, 124), (24, 152), (6, 152)], R[1])], LINEA)
        b.elipse(0, 126, 22, 6, R[2], [([(-18, 124), (0, 121), (6, 125), (-10, 128)], R[3])], LINEA)
    return f


def brocha(R=LILA):
    def f(b):
        b.c.translate(0, 142)
        b.c.rotate(.6)
        b.forma([(-5, 0, 1), (5, 0, 1), (4, 44, 1), (-4, 44, 1)], MADERA[2], [([(0, -2), (7, -2), (7, 46), (0, 46)], MADERA[1])], LINEA)
        b.forma([(-15, -14, 1), (15, -14, 1), (13, 2, 1), (-13, 2, 1)], ACERO[2], [([(2, -16), (17, -16), (17, 4), (2, 4)], ACERO[1])], LINEA)
        b.forma([(-15, -14, 1), (-16, -34), (-8, -42), (2, -36), (10, -44), (16, -32), (15, -14, 1)], R[2], [([(3, -46), (18, -46), (18, -12), (3, -12)], R[1])], LINEA)
    return f


def tostada(b):
    b.forma([(-22, 168, 1), (-22, 138), (-28, 126), (-18, 114), (0, 117), (18, 114), (28, 126), (22, 138), (22, 168, 1)], MADERA[1], (), LINEA)
    b.forma([(-17, 163, 1), (-17, 138), (-22, 127), (-14, 119), (0, 122), (14, 119), (22, 127), (17, 138), (17, 163, 1)], ORO[2], [([(4, 118), (26, 118), (20, 166), (6, 166)], ORO[1])], MADERA[0])
    b.forma([(-7, 132, 1), (8, 130, 1), (9, 143, 1), (-6, 145, 1)], "fff0a8", (), ORO[1])


def gorrion(L, M):
    """Posado en la mano."""
    DEDO(L, M)
    b = Capa(CX, TORSO)
    b.c.translate(-76, 26)
    b.forma([(-20, 4, 1), (-10, -4), (-4, -14), (6, -18), (14, -12), (14, 0), (6, 10), (-6, 10)], LOBO[2], [([(-10, 10), (4, 0), (16, 0), (10, 14)], CREMA[2]), ([(-20, 4), (-10, -3), (2, -2), (-4, 6)], LOBO[0])], LINEA)
    b.forma([(14, -11, 1), (22, -8, 1), (14, -6, 1)], ORO[2], (), LINEA)
    b.elipse(9, -11, 1.8, 2, LINEA)
    for x in (-2, 3):
        b.linea([(x, 10), (x, 14)], ORO[0], 1.6)
    L.pon(b, sombra=(1, 2))


def lampara(b):
    b.forma([(-18, 172, 1), (18, 172, 1), (12, 164), (-12, 164)], ORO[2], (), LINEA)
    b.forma([(-4, 146, 1), (4, 146, 1), (4, 166, 1), (-4, 166, 1)], ORO[1], (), LINEA)
    b.forma([(-13, 112, 1), (13, 112, 1), (28, 146, 1), (-28, 146, 1)], "fff0a8", [([(6, 110), (30, 110), (30, 148), (10, 148)], "f8cc60"), ([(-30, 138), (30, 138), (30, 148), (-30, 148)], "ff9440")], LINEA)
    b.linea([(18, 146), (18, 156)], ORO[0], 1.6)
    b.elipse(18, 158, 2.4, 2.4, ROJO[2], (), LINEA)


def contrato(b):
    hoja_(CREMA, 48, 60, 6, "a8323c")(b)
    for y in (108, 168):
        b.forma([(-29, y, 1), (29, y, 1), (29, y + 7, 1), (-29, y + 7, 1)], CREMA[2], [([(4, y - 1), (31, y - 1), (31, y + 8), (4, y + 8)], CREMA[1])], LINEA)
    lacre(b, 12, 158, DIABLO)


def corona_mano(b):
    b.c.translate(0, 190)
    b.c.scale(.9, .9)
    corona()(b)


def ajedrez(b):
    b.forma([(-20, 172, 1), (20, 172, 1), (16, 162), (-16, 162)], NEGRO[2], [([(2, 160), (22, 160), (22, 174), (2, 174)], NEGRO[1])], LINEA)
    b.forma([(-13, 162, 1), (-9, 146), (-18, 136), (-24, 140), (-27, 133), (-12, 118), (-8, 110, 1), (0, 116), (12, 126), (13, 144), (13, 162, 1)], NEGRO[2], [([(2, 110), (20, 120), (18, 164), (4, 164), (6, 140)], NEGRO[1]), ([(-16, 128), (-8, 120), (-4, 122), (-12, 132)], NEGRO[3])], LINEA)
    b.elipse(-9, 128, 1.8, 1.8, ORO[3])


def carta_dragon(b):
    hoja_(CREMA, 56, 60, 6, "7d4bb0")(b)
    b.forma([(20, 104, 1), (30, 108, 1), (24, 114, 1), (30, 122, 1), (18, 118, 1)], "52333f")   # una esquina, tostada
    b.forma([(14, 160, 1), (4, 152), (10, 146), (18, 150), (26, 146), (26, 154)], DIABLO[2], (), LINEA)


def escoba(b):
    b.c.translate(0, 142)
    b.c.rotate(.3)
    b.linea([(0, 52), (0, -42)], LINEA, 8)
    b.linea([(0, 52), (0, -42)], MADERA[2], 5)
    b.forma([(-9, -42, 1), (9, -42, 1), (20, -84, 1), (-20, -84, 1)], RUBIO[2], [([(2, -40), (12, -40), (24, -88), (4, -88)], RUBIO[1])], LINEA)
    for x in (-10, -3, 4, 11):
        b.linea([(x * .5, -46), (x * 1.3, -80)], RUBIO[0], 1.3)
    b.linea([(-9, -48), (9, -48)], ROJO[2], 4)


def tarta(b):
    b.forma([(-30, 142, 1), (30, 142, 1), (30, 168, 1), (-30, 168, 1)], ROSA[3], [([(10, 140), (32, 140), (32, 170), (12, 170)], ROSA[2]), ([(-32, 154), (32, 154), (32, 158), (-32, 158)], ROJO[2])], LINEA)
    b.forma([(-32, 136), (0, 132), (32, 136), (32, 146), (22, 152), (14, 146), (4, 153), (-6, 146), (-16, 152), (-24, 146), (-32, 148)], BLANCO[3], [([(8, 130), (34, 130), (34, 154), (10, 154)], BLANCO[2])], LINEA)
    for x in (-16, 0, 16):
        b.forma([(x - 2, 122, 1), (x + 2, 122, 1), (x + 2, 136, 1), (x - 2, 136, 1)], AZUL[2], (), LINEA, 1)
        b.elipse(x, 116, 3, 4.6, "ffc470", (), "df5235")


def lupa(b):
    b.c.translate(0, 138)
    b.c.rotate(-.7)
    b.forma([(-5, 16, 1), (5, 16, 1), (6, 50, 1), (-6, 50, 1)], CUERO[2], [([(0, 14), (8, 14), (8, 52), (0, 52)], CUERO[1])], LINEA)
    b.elipse(0, -6, 24, 24, ORO[2], [([(2, -32), (28, -32), (28, 20), (0, 20)], ORO[1])], LINEA)
    b.elipse(0, -6, 18.5, 18.5, "a4d4f4", [([(-14, -12), (-2, -24), (4, -20), (-10, -4)], "f5ffe8"), ([(-6, 12), (18, -8), (20, 14)], "7ab4dc")], LINEA)


def paraguas(b):
    b.c.translate(0, 140)
    b.c.rotate(.35)
    b.linea([(0, -52), (0, 40), (6, 48), (13, 42)], LINEA, 7)
    b.linea([(0, -52), (0, 40), (6, 48), (13, 42)], MADERA[2], 4)
    b.forma([(-3, -50, 1), (3, -50, 1), (13, 4), (8, 18, 1), (-8, 18, 1), (-13, 4)], ROJO[2], [([(1, -54), (6, -54), (16, 6), (10, 20), (1, 20)], ROJO[1])], LINEA)
    b.linea([(-10, 8), (0, 5), (10, 8)], ROJO[0], 2)


def sello_(b):
    b.forma([(-9, 128, 1), (9, 128, 1), (12, 150, 1), (-12, 150, 1)], MADERA[1], [([(2, 126), (14, 126), (14, 152), (2, 152)], MADERA[0])], LINEA)
    b.elipse(0, 118, 15, 13, MADERA[2], [([(2, 104), (18, 104), (18, 132), (4, 132)], MADERA[1]), ([(-10, 116), (-4, 108), (0, 110), (-6, 118)], MADERA[3])], LINEA)
    b.forma([(-24, 150, 1), (24, 150, 1), (24, 164, 1), (-24, 164, 1)], ORO[2], [([(6, 148), (26, 148), (26, 166), (6, 166)], ORO[1]), ([(-22, 152), (2, 152), (2, 155), (-22, 155)], ORO[3])], LINEA)


def sarten(b):
    b.linea([(22, 150), (56, 134)], LINEA, 10)
    b.linea([(22, 150), (56, 134)], CUERO[2], 6)
    b.elipse(-6, 152, 33, 17, NEGRO[1], [([(-40, 156), (30, 156), (30, 174), (-40, 174)], NEGRO[0])], LINEA)
    b.elipse(-6, 149, 27, 11.5, NEGRO[2], (), LINEA)
    b.forma([(-26, 148), (-12, 141), (4, 142), (14, 149), (2, 156), (-16, 156)], "52333f", [([(-16, 150), (-6, 145), (4, 148), (-6, 153)], "8a5a44")], LINEA)
    for x in (-16, 0):
        b.linea([(x, 134), (x + 4, 124), (x - 2, 114)], "656e97", 2.4)


def cartelon(b):
    hoja_(VINO, 58, 62, 0)(b)
    b.linea([(-24, 114, 1), (24, 114, 1), (24, 166, 1), (-24, 166, 1), (-24, 114, 1)], ORO[2], 1.4)
    estrella_(b, 0, 133, 15)
    b.linea([(-16, 153), (16, 153)], ORO[3], 3)
    b.linea([(-10, 160), (10, 160)], ORO[2], 1.6)


def partitura(b):
    hoja_(CREMA, 62, 50, 0)(b)
    for j in range(2):
        for i in range(4):
            b.linea([(-26, 122 + j * 21 + i * 4), (26, 122 + j * 21 + i * 4)], CREMA[0], 1)
        for k, x in enumerate((-18, -6, 6, 17)):
            y = 133 + j * 21 - (k * 5 + j * 4) % 11
            b.elipse(x, y, 2.8, 2.2, LINEA)
            b.linea([(x + 2.4, y), (x + 2.4, y - 10)], LINEA, 1.3)


def bollo(b):
    b.c.translate(0, 142)
    b.c.scale(1.1, 1.1)
    b.c.translate(0, -148)
    b.forma([(-27, 156), (-25, 140), (-10, 130), (10, 130), (25, 140), (27, 156), (18, 165), (-18, 165)], MADERA[2], [([(-30, 154), (30, 154), (30, 170), (-30, 170)], MADERA[1]), ([(-18, 142), (-8, 134), (4, 134), (-8, 140)], MADERA[3])], LINEA)
    b.linea([(-14, 150), (-4, 138), (6, 142), (2, 152), (-6, 150)], CUERO[2], 2)
    for x, y in ((-16, 146), (10, 136), (14, 148), (4, 158)):
        b.linea([(x, y), (x + 3, y - 1)], BLANCO[3], 2)


# --- Cabezas de otra cosa ------------------------------------------------------------
def cabeza_bu(c, D, gesto):
    """Una sábana con buena voluntad."""
    g = gesto.split("+")[0]
    for s in (-1, 1):
        if A.GESTOS[g][3]:
            c.elipse(s * 28, 21, 8, 4, ROSA[2])
    ojos_luz(c, gesto, LINEA, y=6, x=17, r=(5.6, 9))
    boca(c, 27, bocas(gesto))


def bu_sabana(a, v):
    a.forma([(0, -68), (28, -58), (50, -24), (55, 20), (64, 60), (80, 110), (86 + v, 190, 1), (-86 + v, 190, 1), (-80, 110), (-64, 60), (-55, 20), (-50, -24), (-28, -58)], BLANCO[3],
            [([(16, -72), (60, -40), (70, 50), (96, 110), (96, 200), (40, 200), (44, 90), (34, -26)], BLANCO[2]), ([(-96, 160), (-40, 168), (0, 162), (40, 170), (96, 160), (96, 200), (-96, 200)], MENTA[2]),
             ([(-36, -30), (-24, -48), (-8, -56), (-20, -38), (-32, -12)], "ffffff")])
    for x in (-48, 30, 56):
        a.linea([(x, 90), (x * 1.1, 130), (x * 1.16, 186)], BLANCO[1], 1.4)


def cabeza_calavera(c, D, gesto):
    H = HUESO
    c.forma([(-40, -22), (-42, 4), (-34, 18, 1), (-28, 24), (-25, 40), (-12, 46), (12, 46), (25, 40), (28, 24), (34, 18, 1), (42, 4), (40, -22), (24, -48), (-24, -48)], H[2], [([(14, -52), (46, -30), (46, 30), (24, 50), (14, 40), (30, 6), (30, -20)], H[1]), ([(-32, -24), (-20, -40), (-8, -42), (-22, -28)], H[3])])
    for s in (-1, 1):
        c.elipse(s * 18, 5, 12.5, 13, "2b1b35")
        c.linea([(s * 30, 21), (s * 24, 25)], H[0], 1.5)
    c.forma([(0, 15, 1), (5, 24, 1), (0, 22.5), (-5, 24, 1)], "2b1b35")
    g = gesto.split("+")[0]
    ojos_luz(c, gesto, "ffc470", y=5, x=18, r=(5.4, 6.4))
    if A.GESTOS[g][3]:
        for s in (-1, 1):
            c.elipse(s * 31, 24, 5, 3, ROSA[2])
    boca(c, 35, bocas(gesto))
    for x in (-16, 16):
        c.linea([(x, 31), (x, 38)], H[0], 1.4)


def cabeza_sombra(ojos, x=17):
    def f(c, D, gesto):
        c.forma([(-42, -30), (-44, 10), (-34, 36), (0, 50), (34, 36), (44, 10), (42, -30), (0, -52)], SOMBRA[1], [([(-44, 20), (0, 40), (44, 20), (30, 52), (-30, 52)], SOMBRA[2])])
        ojos_luz(c, gesto, ojos, y=5, x=x, r=(8, 9))
        g = gesto.split("+")[0]
        if A.GESTOS[g][3]:
            for s in (-1, 1):
                c.elipse(s * 27, 21, 6, 2.6, "4a3a68")
    return f


def cabeza_yelmo(R):
    def f(c, D, gesto):
        c.forma([(-42, -30), (-45, 4), (-38, 28), (-16, 44), (0, 52, 1), (16, 44), (38, 28), (45, 4), (42, -30), (24, -60), (0, -68), (-24, -60)], R[2], [([(8, -70), (50, -40), (52, 30), (6, 56), (22, 10), (26, -30)], R[1]), ([(-34, -32), (-22, -50), (-10, -56), (-18, -40), (-28, -20)], R[3])])
        c.forma([(-38, -6, 1), (0, 1), (38, -6, 1), (37, 12), (20, 15), (0, 20, 1), (-20, 15), (-37, 12)], "0f0d16", (), LINEA)
        ojos_luz(c, gesto, "ff6a4a", y=5, x=19, r=(8, 5))
        c.linea([(0, -66), (0, 0)], R[0], 1.5)
        c.linea([(0, 20), (0, 50)], R[0], 1.5)
        for s in (-1, 1):
            for k in range(3):
                c.linea([(s * (9 + k * 7), 24 + k), (s * (9 + k * 6), 33 - k * 2)], "0f0d16", 2.2)
            c.elipse(s * 43, -8, 4, 4, R[3], (), LINEA)
    return f


def lobo_detras(a, v):
    for s in (-1, 1):
        g = lambda p: espejo(p, s)
        a.forma(g([(12, -44), (26, -72), (40, -100, 1), (52, -72), (52, -34)]), LOBO[2], [(g([(26, -50), (38, -84), (44, -66), (44, -40)]), "c87f7a")], LOBO[0])
    a.forma([(-36, -46), (-52, -20), (-62, -6, 1), (-52, 4), (-62, 20, 1), (-48, 24), (-52, 40, 1), (-32, 40), (32, 40), (52, 40, 1), (48, 24), (62, 20, 1), (52, 4), (62, -6, 1), (52, -20), (36, -46)], LOBO[1], (), LOBO[0])


def lobo_bajo(c):
    c.forma([(-9, 11), (0, 8), (9, 11), (19, 24), (16, 38), (0, 45), (-16, 38), (-19, 24)], "e8c49a", [([(6, 8), (22, 20), (18, 42), (2, 46), (12, 30)], "c89a74")])
    c.forma([(-8, 14), (0, 11), (8, 14), (4, 21), (0, 23), (-4, 21)], LINEA, [([(-4, 15), (0, 13), (2, 15), (-2, 16)], "656e97")])
    c.linea([(0, 23), (0, 29)], LOBO[0], 1.3)
    for s in (-1, 1):
        for y in (24, 29):
            c.elipse(s * 12, y, 1, 1, LOBO[1])


def halo(s):
    s.c.save()
    s.c.translate(0, -86)
    s.forma([(40 * cos(t * pi / 12), 11 * sin(t * pi / 12)) for t in range(24)], ORO[2], [([(0, 0), (44, 0), (44, 14), (-10, 14)], ORO[1]), ([(-36, -6), (-10, -12), (0, -8), (-30, 0)], ORO[3])], LINEA)
    s.c.set_operator(0)   # el agujero
    s.forma([(28 * cos(t * pi / 12), 5 * sin(t * pi / 12)) for t in range(24)], ORO[2])
    s.c.set_operator(2)
    s.c.restore()


def turbante(s):
    s.forma([(-43, -28, 1), (-54, -48), (-42, -74), (-14, -88), (18, -88), (44, -74), (54, -48), (43, -28, 1), (0, -44)], NOCHE[2], [([(14, -92), (60, -74), (60, -24), (26, -34), (38, -56)], NOCHE[1]), ([(-42, -54), (-30, -72), (-10, -80), (-22, -64), (-34, -48)], NOCHE[3])])
    for p in ([(-46, -40), (-10, -52), (34, -80)], [(-36, -32), (8, -48), (48, -62)], [(-50, -56), (-24, -66), (4, -87)]):
        s.linea(p, NOCHE[0], 1.5)
    s.forma([(0, -56), (-9, -80), (-4, -108), (4, -118, 1), (10, -98), (10, -76)], TEAL[2], [([(2, -60), (4, -116), (16, -100), (12, -70)], TEAL[1])], LINEA)
    s.elipse(1, -54, 9, 9.6, NARANJA[2], [([(1, -66), (12, -66), (12, -42), (-2, -42)], NARANJA[1]), ([(-5, -58), (-1, -62), (0, -57)], NARANJA[3])], ORO[0])


def sombra_ojos(col):
    return lambda c: [c.linea(espejo([(8, 20), (20, 23), (31, 20)], s), col, 1.3) for s in (-1, 1)]


def colmillos(c):
    for s in (-1, 1):
        c.forma(espejo([(4, 35.4, 1), (7.4, 34.8, 1), (6, 40, 1)], s), "fffbe8", (), LINEA, 1)


def pico_viuda(R):
    """Repeinado hacia atrás, en pico."""
    return lambda f: f.forma([(-43, -10, 1), (-43, -42), (-24, -62), (0, -68), (24, -62), (43, -42), (43, -10, 1), (34, -28), (14, -38), (0, -24, 1), (-14, -38), (-34, -28)], R[2],
                             [([(12, -70), (50, -50), (48, -6), (30, -30), (30, -48)], R[1]), ([(-30, -44), (-16, -56), (-4, -60), (-14, -46), (-26, -36)], R[3])], R[0], 1.1)


def cadena(t):
    t.linea([(-26, 72), (-14, 100), (0, 110), (14, 100), (26, 72)], ORO[0], 5)
    t.linea([(-26, 72), (-14, 100), (0, 110), (14, 100), (26, 72)], ORO[2], 3)
    t.elipse(0, 116, 9, 9, ORO[2], [([(0, 106), (11, 106), (11, 128), (0, 128)], ORO[1])], LINEA)
    t.elipse(0, 116, 4, 4, ROJO[2], (), LINEA)


def antifaz(c):
    """El pañuelo que le da nombre: le tapa de la nariz para abajo, con la sonrisa marcada."""
    c.forma([(-41, 10), (-20, 21), (0, 17), (20, 21), (41, 10), (37, 30), (22, 46), (0, 58), (-22, 46), (-37, 30)], ROJO[2], [([(10, 16), (46, 6), (44, 40), (4, 62), (20, 40)], ROJO[1]), ([(-34, 20), (-20, 26), (-18, 30), (-32, 26)], ROJO[3])], LINEA)
    for x, y in ((-24, 34), (-10, 46), (12, 47), (26, 32), (-30, 24), (22, 25)):
        c.elipse(x, y, 1.6, 1.6, CREMA[3])


DISCRETO = gafas(LINEA, 12, "2f354f", 7)

GENTE.update({
    "npc_vampiro": ficha(PALIDA, NEGRO, ("6b2040", "df5235", "ffb0a0"), quijada=0, rubor="d8a0b8", elfo=True, ojo=(.96, .84), detras=melena(NEGRO, 12, 46, False), mechones=ATRAS, casquete=pico_viuda(NEGRO), bajo=junta(sombra_ojos("b9b3d0"), colmillos),
        cuerpo=ropa(NEGRO, "alto", ROJO, capa=ROJO, pico=92, peto=BLANCO, ancho_peto=12, solapa=NEGRO, cinto=None, extra=medalla), manga=NEGRO,
        poses=[CRUZA, con(cuadro(amanecer)), DEDO]),
    "npc_hombre_lobo": ficha(LOBO, LOBO, ("753027", "f0c060", "fff0a8"), quijada=6, orejas=False, rubor="c86a5a", ojo=(.92, .82), boca=35, tinta={"bd6a62": LOBO[0]}, detras=lobo_detras, mechones=PINCHO, casquete=casquete(LOBO), bajo=lobo_bajo,
        cuerpo=ropa(NOCHE, "corbata", MOSTAZA, a=5, solapa=NOCHE, cinto=CUERO), manga=BLANCO,
        poses=[CRUZA, con(candado), con(flores)]),
    "npc_fantasma": ficha(BLANCO, BLANCO, MAR, cabeza=cabeza_bu, mechones=NADA, detras=bu_sabana, manga=BLANCO,
        poses=[CRUZA, con(bollo), con(farol)]),
    "npc_angel": ficha(ROSADA, CASTANO_, CIELO, ojo=(1.02, .94), quijada=-1, detras=junta(alas(BLANCO, .98), melena(CASTANO_, 36, 52)), mechones=LADO, casquete=casquete(CASTANO_), bajo=labios("d8706a"), tocado=halo,
        cuerpo=ropa(BLANCO, "camisa", ORO, peto=ORO, ancho_peto=6, cinto=ORO, pico=92), manga=BLANCO,
        poses=[CRUZA, con(postal), con(plumon)]),
    "npc_esqueleto": ficha(HUESO, NARANJA, MAR, cabeza=cabeza_calavera, mechones=NADA, detras=capucha_detras(NARANJA), tocado=capucha(NARANJA),
        cuerpo=ropa(NEGRO, "lazo", ROJO, flaco=5, peto=HUESO, ancho_peto=10, botones=LINEA, cinto=CUERO), manga=NEGRO,
        poses=[JARRAS, con(cuadro(caritas, MADERA)), con(hueso)]),
    "npc_genio": ficha(TEAL, NEGRO, ("753027", "ff9440", "fff0a8"), quijada=3, elfo=True, rubor="9a8ad0", tinta={"bd6a62": "2f5a78"}, mechones=SIEN[:0], bajo=junta(lambda c: c.forma([(-8, 41), (0, 38), (8, 41), (5, 50), (0, 58, 1), (-5, 50)], NEGRO[2], (), NEGRO[0])), tocado=turbante,
        cuerpo=ropa(NOCHE, None, a=6, pico=132, peto=None, cinto=ORO, extra=cadena), manga=TEAL,
        poses=[CRUZA, con(tapon), con(botella_rota)]),
    "npc_bandido": ficha(ROSADA, MORENO, BOSQUE, ojo=(.95, .86), detras=melena(MORENO, 22, 48), mechones=LADO, bajo=lambda c: None, sueltos=lambda L, v: (lambda t: ([t.forma(espejo([(0, 84), (12, 76), (26, 66), (34, 74), (20, 92), (0, 118, 1)], s), ROJO[2 if s < 0 else 1], (), LINEA) for s in (-1, 1)], L.pon(t, sombra=(1, 3))))(Capa(CX, TORSO)),
        tocado=sombrero_ala(CUERO, ROJO, 74, 32), cuerpo=ropa(NOCHE, None, peto=NEGRO, cinto=CUERO, solapa=CUERO, pico=96), manga=NOCHE,
        poses=[MIXTA, con(mapa(False)), con(cartel)]),
    "npc_periodista": ficha(ROSADA, CASTANO_, PARDO, giro=5, ojo=MUJER, quijada=-1, detras=melena(CASTANO_, 30, 52), mechones=LADO, bajo=junta(pecas("e09a70"), labios("c86058")), tocado=junta(gorra(LADRILLO, CUERO), lambda s: (s.forma([(28, -50, 1), (44, -62, 1), (50, -50, 1), (33, -40, 1)], BLANCO[3], (), LINEA), s.linea([(37, -52), (43, -56)], LINEA, 1.4))),
        cuerpo=ropa(NOCHE, "corbata", NARANJA, peto=BLANCO, ancho_peto=14, cinto=CUERO), manga=BLANCO,
        poses=[MIXTA, con(periodico), con(libreta_())]),
    "npc_misterioso": ficha(NOCHE, NOCHE, MAR, cabeza=cabeza_sombra("6dc2ca"), mechones=NADA, detras=capucha_detras(NOCHE), tocado=capucha(NOCHE, 10), cuerpo=ropa(NOCHE, "alto", NOCHE, a=2, cinto=CUERO, extra=lambda t: t.linea([(0, 104), (1, 160)], NOCHE[0], 1.6)), manga=NOCHE,
        poses=[CRUZA, con(llave()), con(taza_())]),
    "npc_paladin": ficha(MORENA, RUBIO, MIEL, ojo=MUJER, quijada=1, rubor="c86a50", mechones=LADO, bajo=labios("a03a40"), detras=melena(RUBIO, 70, 54), tocado=yelmo(ORO, BLANCO), cuerpo=coraza(ORO, capa=TEAL, emblema=lambda t: estrella_(t, 0, 116, 16, BLANCO)), sueltos=hombreras(ORO), manga=BLANCO,
        poses=[JARRAS, con(balanza), con(olla)]),
    "npc_archimago": ficha(ROSADA, CANA, UVA, giro=-4, quijada=2, ojo=(.84, .76), boca=35, detras=melena(CANA, 40, 52), mechones=SIEN, bajo=C.arrugas(ROSADA), sueltos=barbon(CANA, 88),
        tocado=lambda s: (s.c.rotate(-.04), A.sombrero(s, VIOLETA, ORO), A.ala(s, VIOLETA, ORO), [estrella_(s, x, y, r) for x, y, r in ((-16, -74, 7), (12, -92, 5))]), cuerpo=ropa(VIOLETA, None, a=4, peto=ORO, ancho_peto=9, cinto=ORO, capa=NOCHE), manga=VIOLETA,
        poses=[CRUZA, con(tarro()), con(baston)]),
    "npc_caballero_negro": ficha(NOCHE, NEGRO, MAR, cabeza=cabeza_yelmo(NEGRO), mechones=NADA, detras=lambda a, v: a.forma([(0, -60, 1), (-8, -90), (-30, -112), (-62, -108), (-80, -80), (-72 + v, -44, 1), (-58, -64), (-36, -72), (-12, -52, 1)], CHAL_[1], [([(-20, -80), (-50, -90), (-76, -60), (-70, -40), (-40, -66), (-10, -50)], CHAL_[0])]),
        cuerpo=coraza(NEGRO, CHAL_, capa=CHAL_), sueltos=hombreras(NEGRO), manga=NEGRO,
        poses=[CRUZA, con(pintura()), con(brocha())]),
    "npc_caballero_lila": ficha(LILA, LILA, MAR, cabeza=cabeza_yelmo(LILA), mechones=NADA, detras=lambda a, v: a.forma([(0, -60, 1), (-8, -90), (-30, -112), (-62, -108), (-80, -80), (-72 + v, -44, 1), (-58, -64), (-36, -72), (-12, -52, 1)], CHAL_[1], [([(-20, -80), (-50, -90), (-76, -60), (-70, -40), (-40, -66), (-10, -50)], CHAL_[0])]),
        cuerpo=coraza(LILA, CHAL_, capa=CHAL_), sueltos=hombreras(LILA), manga=LILA,
        poses=[CRUZA, con(pintura()), con(brocha())]),
    "npc_brujo_oscuro": ficha(PALIDA, NEGRO, UVA, quijada=-1, ojo=(.96, .82), rubor="d8a0b8", detras=capucha_detras(VINO), mechones=RECTO, bajo=junta(sombra_ojos("b9b3d0"), perilla(NEGRO, 24, 48)), boca=34, tocado=capucha(VINO, 20, NEGRO),
        cuerpo=ropa(NEGRO, "alto", VINO, peto=VERDE, ancho_peto=8, cinto=ORO, pico=92), manga=VINO,
        poses=[CRUZA, con(tostada), gorrion]),
    "npc_demonio_menor": ficha(DIABLO, NEGRO, ("753027", "ffc470", "fff0a8"), giro=-6, quijada=-1, menton=40, elfo=True, ojo=(1.04, .96), rubor="ffb070", tinta={"bd6a62": "6b2040"}, detras=melena(NEGRO, 12, 45), mechones=PINCHO, casquete=casquete(NEGRO), bajo=colmillos, tocado=cuernos(NOCHE, 22, 26, 6),
        cuerpo=ropa(NEGRO, "lazo", ORO, flaco=4, solapa=NOCHE, botones=ORO[2], cinto=CUERO), manga=NEGRO,
        poses=[JARRAS, con(lampara), con(contrato)]),
    "npc_princesa": ficha(ROSADA, RUBIO, CIELO, ojo=(1.06, 1.), quijada=-2, menton=41, detras=melena(RUBIO, 104, 58), mechones=LADO, casquete=casquete(RUBIO), sueltos=mechas(RUBIO, 104), bajo=labios("e07a80"), tocado=diadema(ORO, "f8a6b2", -32),
        cuerpo=ropa(ROSA, "camisa", BLANCO, flaco=4, peto=BLANCO, ancho_peto=9, cinto=ORO, pico=94), manga=ROSA,
        poses=[CRUZA, con(vela_(True)), con(corona_mano)]),
    "npc_principe": ficha(ROSADA, RUBIO, CIELO, giro=-5, quijada=0, ojo=(1., .92), detras=melena(RUBIO, 22, 48), mechones=LADO, casquete=casquete(RUBIO), tocado=diadema(ORO, "4fa4b8", -32),
        cuerpo=ropa(AZUL, "alto", BLANCO, capa=ROJO, peto=ORO, ancho_peto=10, cinto=ORO, pico=92), manga=AZUL,
        poses=[MIXTA, con(carta_dragon), con(ajedrez)]),
    "npc_rey": ficha(ROSADA, MORENO, MIEL, quijada=7, ojo=(.86, .8), rubor="f0907a", boca=35, detras=melena(MORENO, 30, 50), mechones=CORTO, bajo=junta(perilla(MORENO, 8, 56), bigote(MORENO, 19, 27, 3)), tocado=corona(fondo=ROJO),
        cuerpo=ropa(VINO, "armino", a=10, peto=ORO, ancho_peto=14, cinto=ORO, capa=ROJO), manga=VINO,
        poses=[JARRAS, con(escoba), con(corona_mano)]),
    "npc_reina": ficha(MORENA, NEGRO, UVA, ojo=MUJER, quijada=-1, rubor="c86a50", detras=melena(NEGRO, 90, 56), mechones=RAYA, casquete=casquete(NEGRO), sueltos=mechas(NEGRO, 112), bajo=labios("a03a50"), tocado=corona(alto=20, puntas=5, y=-40),
        cuerpo=ropa(VIOLETA, "alto", BLANCO, peto=ORO, ancho_peto=9, cinto=ORO, pico=94, extra=cadena), manga=VIOLETA,
        poses=[CRUZA, con(catalejo), con(sobre_real)]),
    "npc_emperador": ficha(TOSTADA, NEGRO, MIEL, quijada=6, menton=41, ojo=(.9, .84), rubor="df5235", boca=35, detras=melena(NEGRO, 16, 47), mechones=CORTO, bajo=junta(perilla(NEGRO, 8, 60), bigote(NEGRO, 23, 27, 8)), tocado=corona(alto=38, gema="4fa4b8", fondo=VINO),
        cuerpo=ropa(ROJO, "armino", a=3, peto=ORO, ancho_peto=12, cinto=ORO, capa=VINO), manga=ROJO,
        poses=[JARRAS, con(mapa()), con(tarta)]),
    "npc_inspector": ficha(ROSADA, CANA, MAR, quijada=4, ojo=(.86, .78), detras=melena(CANA, 16, 46), mechones=CORTO, bajo=junta(C.arrugas(ROSADA), bigote(CANA, 20, 28, 0)), boca=36, tocado=sombrero_ala(NOCHE, ORO, 70, 34),
        cuerpo=ropa(MOSTAZA, "alto", MOSTAZA, a=2, peto=BLANCO, ancho_peto=8, cinto=CUERO, pico=100, botones=CUERO[1]), manga=MOSTAZA,
        poses=[CRUZA, con(lupa), con(paraguas)]),
    "npc_inspector_calidad": ficha(ROSADA, MORENO, MAR, giro=-3, quijada=0, ojo=(.9, .8), detras=melena(MORENO, 12, 45, False), mechones=ATRAS, casquete=pico_viuda(MORENO), bajo=gafas(LINEA, 12),
        cuerpo=ropa(NOCHE, "corbata", NARANJA, flaco=2, solapa=NOCHE, cinto=CUERO), manga=NOCHE,
        poses=[CRUZA, con(sello_), con(libreta_(NARANJA))]),
    "npc_critico_gastronomico": ficha(ROSADA, CASTANO_, BOSQUE, giro=5, quijada=6, ojo=(.88, .78), detras=melena(CASTANO_, 18, 46), mechones=CORTO, bajo=junta(gafas(ORO[0], 12), bigote(CASTANO_, 17, 28, 7)), boca=36, tocado=boina(LADRILLO),
        cuerpo=ropa(NOCHE, "bufanda", NARANJA, a=6, solapa=NOCHE, cinto=CUERO), manga=NOCHE,
        poses=[CRUZA, con(sarten), con(libreta_())]),
    "npc_celebrities": ficha(TOSTADA, RUBIO, UVA, giro=-5, ojo=MUJER, quijada=-1, detras=melena(RUBIO, 74, 58), mechones=LADO, casquete=casquete(RUBIO), sueltos=mechas(RUBIO, 92), bajo=labios("c03a50"),
        tocado=junta(sombrero_ala(NOCHE, ORO, 62, 30), lambda s: [(s.elipse(k * 15, -54, 12, 9, "2f354f", [([(k * 15 - 8, -58), (k * 15, -62), (k * 15 - 2, -54)], "656e97")], ORO[2])) for k in (-1, 1)]), cuerpo=ropa(CHAL_, "alto", BLANCO, peto=BLANCO, ancho_peto=10, cinto=ORO, pico=94, extra=cadena), manga=CHAL_,
        poses=[JARRAS, con(cartelon), con(partitura)]),
})

if __name__ == "__main__":
    C.main(GENTE)
