#!/usr/bin/env python3
"""Los clientes en grande para sus episodios, con las piezas de la maga (maga_anime.py).

    python3 tools/personajes/clientes_anime.py [nombre]

Escribe godot/art/sprites/ui/clientes/<nombre>_cuerpo.png y _cara.png, con el mismo
reparto que los de la maga: tres poses por tres vaivenes, y seis gestos por cuatro filas.
"""
import pathlib
import sys
from math import cos, pi, sin

import numpy as np
from PIL import Image

import maga_anime as A
from maga_anime import (AL, AN, BLANCO, CREMA, CUERO, CX, CY, LINEA, NOCHE, ORO, TORSO, VINO, Capa, Lienzo,
                        boca, brazo_alto, brazo_cadera, brazo_cruz, cejas, espejo, flequillo, mano_dedo, mueve, ojo)

PELIRROJO = ("753027", "ab5130", "d27d2c", "ff8933")
MORENO = ("2b1b35", "52333f", "753027", "ab5130")
VERDE = ("2f5753", "3b7d4f", "63ab3e", "c8d45d")
NEGRO = ("1f1d25", "2f354f", "404973", "656e97")
VIOLETA = ("3a2058", "6e3aa0", "9d6dff", "d8b4ff")
NIEVE = ("656e97", "a3a7c2", "f5ffe8", "f5ffe8")
MADERA = ("753027", "d27d2c", "ff8933", "feae70")
ROSADA = A.PIEL
CARA = (84, 98, 88, 84)   # como la de la maga y ocho puntos más: el bigote baja la boca
TOSTADA = ("ab5130", "ee9e57", "feae70", "ffd196")
GRIS = ("404973", "656e97", "a3a7c2", "dfe0e8")
for r in (PELIRROJO, VERDE, NEGRO, VIOLETA, TOSTADA, GRIS):
    for a, b in zip(r, r[1:]):
        A.BAJA.setdefault(b, a)


def cabeza(c, D, gesto):
    """La de la maga, con otra mandíbula, otras orejas y los ojos a otra escala."""
    g, *mas = gesto.split("+")
    ojos, _, bo, rubor = A.GESTOS[g]
    if "habla" in mas:
        bo = "sonrisa" if bo == "abierta" else "media"
    if "parpadeo" in mas and ojos != "feliz":
        ojos = "cerrado"
    P, m, q = D["piel"], D["menton"], D["quijada"]
    for s in (-1, 1) if D.get("orejas", True) else ():
        if D.get("elfo"):
            c.forma(espejo([(34, -4), (50, -14), (74, -24, 1), (64, -2), (50, 12), (36, 15)], s), P[2],
                    [(espejo([(38, 2), (52, -8), (66, -17), (56, 0), (44, 9)], s), P[1])], P[0])
        else:
            c.forma(espejo([(36, 2), (45, -1), (47, 9), (42, 18), (35, 16)], s), P[2], [(espejo([(38, 5), (43, 4), (42, 11), (37, 13)], s), P[1])], P[0])
    cara = [(-40, -20), (-40, 6), (-36, 21), (-22 - q, 36), (-7 - q, m - 1), (0, m), (7 + q, m - 1), (22 + q, 36), (36, 21), (40, 6), (40, -20), (25, -48), (-25, -48)]
    c.forma(cara, P[2], [([(44, -10), (37, 8), (31, 24), (18 + q, 38), (3, m - 1), (6, m + 8), (46, 40)], P[1])])
    e = D["ojo"]
    for s in (-1, 1):
        x = s * 25
        if rubor:
            c.elipse(x, 22, 8, 3.2, D["rubor"])
        for k in range(2 + (rubor > 1)):
            c.linea([(x - 5 + k * 5, 24), (x - 3 + k * 5, 20.5)], P[0] if rubor else D["rubor"], 1.1)
        modo = ("cerrado" if "parpadeo" in mas else "abierto") if D.get("guino") == s and ojos == "feliz" else ojos
        c.c.save()
        c.c.translate(s * 20, 7)
        c.c.scale(e[0], e[1])
        ojo(c, 0, 0, s, D, modo)
        c.c.restore()
    c.linea([(1, 19), (3.6, 23.5), (.2, 25)], P[0], 1.3)
    if "bajo" in D:
        D["bajo"](c)
    boca(c, D.get("boca", 33), bo)


# --- Lo que llevan en las manos ---------------------------------------------
def objeto_carta(L):
    b = Capa(CX, TORSO)
    b.c.rotate(-.09)
    b.forma([(-30, 118, 1), (28, 118, 1), (28, 172, 1), (-30, 172, 1)], CREMA[2], [([(12, 116), (32, 116), (32, 174), (18, 174)], CREMA[1])], LINEA)
    for i in range(5):
        b.linea([(-22, 126 + i * 6), (20 - i % 2 * 9, 126 + i * 6)], "bd6a62", 1.1)
    L.pon(b, sombra=(2, 3))


def objeto_nabo(L):
    b = Capa(CX, TORSO - 16)
    for a, x in ((-20, -3), (0, 0), (20, 3)):
        b.forma([(x - 3, 122, 1), (a - 9, 108), (a - 3, 88), (a + 7, 94), (a + 8, 108), (x + 3, 122, 1)], VERDE[2], [([(a, 90), (a + 12, 92), (a + 10, 118), (x, 122)], VERDE[1])], LINEA)
        b.linea([(x, 120), (a + 1, 98)], VERDE[3], 1.2)
    b.forma([(-24, 136), (-14, 120), (0, 117), (14, 120), (24, 136), (17, 156), (5, 170), (0, 186, 1), (-5, 170), (-17, 156)], BLANCO[3],
            [([(6, 112), (30, 118), (28, 160), (2, 186), (12, 150)], BLANCO[2]), ([(-28, 112), (28, 112), (26, 130), (0, 135), (-26, 130)], "a02b63"),
             ([(8, 112), (28, 112), (26, 130), (8, 134)], "6b2058")], LINEA)
    # Tallado: una casa y dos figuras.
    b.linea([(-11, 152, 1), (-11, 143, 1), (-5, 138, 1), (1, 143, 1), (1, 152, 1)], "753027", 1.4)
    for x in (6, 12):
        b.elipse(x, 144, 1.8, 1.8, "753027")
        b.linea([(x, 146), (x, 152)], "753027", 1.6)
    L.pon(b, sombra=(2, 3))


def laud(L):
    b = Capa(CX, TORSO)
    b.c.translate(-6, 152)
    b.c.rotate(-.62)
    b.forma([(24, -6, 1), (92, -5, 1), (92, 5, 1), (24, 6, 1)], CUERO[2], [([(20, 1), (94, 1), (94, 8), (20, 8)], CUERO[1])], LINEA)
    b.forma([(90, -7, 1), (108, -2, 1), (106, 12, 1), (90, 7, 1)], CUERO[1], (), LINEA)
    for i in range(2):
        b.elipse(95 + i * 7, -9 + i * 2, 2.4, 2.4, ORO[2], (), LINEA)
    b.forma([(34, 0), (22, -17), (0, -27), (-24, -24), (-38, 0), (-24, 24), (0, 27), (22, 17)], MADERA[2],
            [([(36, 6), (10, 14), (-40, 6), (-36, 32), (30, 30)], MADERA[1]), ([(-28, -14), (-8, -22), (12, -19), (-4, -16), (-24, -8)], MADERA[3])], LINEA)
    b.elipse(4, 0, 9.5, 9.5, ORO[2], (), LINEA)
    b.elipse(4, 0, 6.5, 6.5, "2b1b35")
    b.forma([(-26, -9, 1), (-21, -9, 1), (-21, 9, 1), (-26, 9, 1)], CUERO[1], (), LINEA)
    for y in (-4.5, -1.5, 1.5, 4.5):
        b.linea([(-22, y), (90, y * .7)], CREMA[2], 1)
    L.pon(b, sombra=(2, 3))


# --- Tomás, el de los nabos --------------------------------------------------
def tomas_detras(a, v):
    a.forma([(-36, -40), (-47, -12), (-46, 14), (-40, 26, 1), (-32, 20), (32, 20), (40, 26, 1), (46, 14), (47, -12), (36, -40)], PELIRROJO[1],
            [([(-34, -10), (34, -10), (34, 30), (-34, 30)], PELIRROJO[0])])


def tomas_bajo(c):
    """Bigotón, y canas en las patillas."""
    for s in (1, -1):
        f = lambda p: espejo(p, s)
        c.forma(f([(0, 27.5, 1), (8, 25.5), (17, 28), (23, 34.5, 1), (15, 34.5), (7, 33), (0, 31.5, 1)]), PELIRROJO[2], [(f([(0, 31), (10, 31), (24, 35), (10, 38)]), PELIRROJO[1])], PELIRROJO[0], 1.1)
        c.linea(f([(14, 14.5), (19, 16), (25, 15)]), TOSTADA[1], 1.1)


def tomas_cuerpo(L):
    P = TOSTADA
    n = Capa(CX, TORSO)
    n.forma([(-17, 28, 1), (17, 28, 1), (18, 62), (28, 74), (0, 90), (-28, 74), (-18, 62)], P[2], [([(-18, 34), (0, 52), (20, 46), (20, 28), (-20, 28)], P[1]), ([(8, 40), (22, 40), (28, 74), (6, 84)], P[1])])
    L.pon(n)
    t = Capa(CX, TORSO)
    t.forma([(-24, 62), (-46, 71), (-56, 90), (-50, 124), (-47, 150), (-48, 194, 1), (48, 194, 1), (47, 150), (50, 124), (56, 90), (46, 71), (24, 62), (10, 86), (0, 92), (-10, 86)], CREMA[2],
            [([(16, 70), (60, 70), (56, 194), (24, 194), (28, 110)], CREMA[1])])
    t.linea([(0, 92), (1, 110)], CREMA[0], 1.2)
    for s in (-1, 1):   # tirantes
        t.forma(espejo([(28, 64, 1), (40, 67, 1), (37, 118, 1), (25, 118, 1)], s), CUERO[2], [(espejo([(28, 64), (33, 64), (30, 120), (22, 120)], s), CUERO[1])], LINEA)
    t.forma([(-38, 112, 1), (0, 115), (38, 112, 1), (44, 150), (49, 196, 1), (-49, 196, 1), (-44, 150)], CUERO[2],
            [([(18, 108), (52, 108), (52, 198), (20, 198), (26, 150)], CUERO[1]), ([(-34, 116), (-22, 117), (-24, 142), (-34, 140)], CUERO[3])], LINEA)
    t.linea([(-22, 134, 1), (22, 134, 1), (20, 158, 1), (0, 163), (-20, 158, 1), (-22, 134, 1)], CUERO[0], 1.4)
    for x in (-32, 32):
        t.elipse(x, 118, 3.6, 3.6, ORO[2], [([(x, 116), (x + 5, 116), (x + 4, 123), (x, 123)], ORO[0])], LINEA)
    L.pon(t)
    c = Capa(CX, TORSO)   # pañuelo al cuello
    c.forma([(-27, 64), (-14, 74), (0, 78), (14, 74), (27, 64), (30, 74), (14, 88), (0, 104, 1), (-14, 88), (-30, 74)], VERDE[2],
            [([(4, 74), (34, 60), (32, 80), (0, 106), (6, 88)], VERDE[1]), ([(-26, 68), (-14, 77), (-14, 80), (-27, 73)], VERDE[3])], LINEA)
    L.pon(c, sombra=(1, 3))


def tomas_sombrero(s):
    P = ORO
    s.forma([(-40, -44, 1), (-38, -64), (-26, -80), (-8, -85), (6, -81), (20, -85), (34, -74), (40, -44, 1)], P[2],
            [([(12, -90), (46, -84), (46, -40), (20, -40), (26, -64)], P[1]), ([(-32, -62), (-22, -76), (-8, -80), (-18, -68), (-26, -54)], P[3])])
    s.linea([(6, -81), (3, -74), (-3, -69)], P[0], 1.3)
    s.forma([(-41, -54), (0, -61), (41, -54), (42, -41), (0, -47), (-42, -41)], "a02b63", [([(12, -66), (46, -58), (46, -38), (16, -44)], "6b2058")], LINEA)
    s.forma([(-90, -30), (-78, -42), (-48, -47), (0, -50), (48, -47), (78, -42), (90, -30), (74, -24), (45, -29), (0, -32), (-45, -29), (-74, -24)], P[2],
            [([(20, -54), (96, -48), (96, -18), (44, -28), (56, -38)], P[1]), ([(-94, -20), (-74, -31), (-45, -35.5), (0, -38), (45, -35.5), (74, -31), (94, -20), (70, -18), (0, -26), (-70, -18)], P[0]),
             ([(-70, -39), (-46, -44), (-18, -46.5), (-18, -44.5), (-46, -41), (-68, -36)], P[3])])
    for x in range(-80, 84, 9):   # la paja, a trazos
        s.linea([(x, -39 - 3 * cos(x / 60)), (x + 3, -35.5 - 5 * cos(x / 60))], P[1] if x < 20 else P[0], 1.1)
    for x, y in ((-24, -66), (-12, -73), (2, -68), (14, -74), (24, -66), (-6, -80)):
        s.linea([(x, y), (x + 5, y + 2.5)], P[1] if x < 10 else P[0], 1.1)


TOMAS = dict(piel=TOSTADA, pelo=PELIRROJO, iris=("2f5753", "3b7d4f", "c8d45d"), giro=5, menton=43, quijada=6, ojo=(.84, .78), rubor="df5235", boca=37,
             detras=tomas_detras, bajo=tomas_bajo, cuerpo=tomas_cuerpo, tocado=tomas_sombrero, manga=CREMA,
             mechones=[((-34, -40), (-50, -8), (-42, 14), 9, -1), ((34, -40), (50, -8), (42, 12), 9, 1),
                       ((-24, -46), (-36, -26), (-30, -10), 9, -1), ((24, -46), (36, -28), (30, -12), 9, 1)],
             poses=[lambda L, M: (brazo_cadera(L, 1, M), brazo_cadera(L, -1, M)),
                    lambda L, M: (objeto_carta(L), brazo_cruz(L, 1, M), brazo_cruz(L, -1, M)),
                    lambda L, M: (objeto_nabo(L), brazo_cruz(L, 1, M), brazo_cruz(L, -1, M))])


# --- Laúdez, el bardo ---------------------------------------------------------
def laudez_detras(a, v):
    a.forma([(-34, -44), (-52, -16), (-52, 14), (-44 + v, 34, 1), (-34, 28), (34, 28), (46 + v, 36, 1), (52, 14), (52, -16), (34, -44)], MORENO[1],
            [([(-34, -10), (34, -10), (34, 40), (-34, 40)], MORENO[0])])


def laudez_cuerpo(L):
    P = ROSADA
    n = Capa(CX, TORSO)
    n.forma([(-14, 30, 1), (14, 30, 1), (15, 62), (26, 74), (0, 104), (-26, 74), (-15, 62)], P[2], [([(-15, 34), (0, 52), (17, 46), (17, 30), (-17, 30)], P[1]), ([(7, 40), (20, 40), (26, 74), (3, 100)], P[1])])
    n.linea([(-14, 72), (-5, 76), (-2, 79)], P[0], 1.2)
    n.linea([(14, 72), (6, 76)], P[0], 1.2)
    L.pon(n)
    t = Capa(CX, TORSO)
    t.forma([(-24, 62), (-44, 71), (-53, 90), (-45, 124), (-41, 150), (-45, 194, 1), (45, 194, 1), (41, 150), (45, 124), (53, 90), (44, 71), (24, 62), (14, 86), (0, 112, 1), (-14, 86)], VERDE[2],
            [([(18, 66), (58, 70), (54, 194), (20, 194), (28, 120)], VERDE[1]), ([(-42, 78), (-32, 74), (-26, 100), (-34, 118), (-42, 104)], VERDE[3])])
    t.forma([(-22, 66, 1), (-13, 86), (0, 110, 1), (13, 86), (22, 66, 1), (32, 78), (20, 112), (12, 164, 1), (-12, 164, 1), (-20, 112), (-32, 78)], ORO[2],
            [([(4, 104), (34, 70), (30, 100), (14, 166), (2, 166)], ORO[1])], LINEA)
    for i in range(3):
        t.elipse(0, 122 + i * 13, 2.6, 2.6, ORO[3], (), "753027")
    t.forma([(-42, 162, 1), (0, 167), (42, 162, 1), (43, 175, 1), (0, 180), (-43, 175, 1)], CUERO[2], [([(10, 158), (50, 158), (50, 184), (10, 184)], CUERO[1])], LINEA)
    t.forma([(-8, 161, 1), (8, 161, 1), (8, 181, 1), (-8, 181, 1)], ORO[2], [([(1, 160), (9, 160), (9, 184), (1, 184)], ORO[1])], LINEA)
    t.linea([(-38, 70), (-14, 108), (30, 150)], CUERO[1], 5)   # la correa del laúd
    t.linea([(-37, 69), (-13, 107), (31, 149)], CUERO[2], 2.4)
    L.pon(t)
    c = Capa(CX, TORSO)
    for s in (-1, 1):
        f = lambda p: espejo(p, s)
        c.forma(f([(4, 98, 1), (15, 80), (22, 60), (35, 67), (41, 84), (26, 96, 1), (16, 92)]), CREMA[3], [(f([(4, 100), (16, 88), (28, 92), (42, 80), (42, 92), (24, 104)]), CREMA[1 if s > 0 else 2])], LINEA)
    L.pon(c, sombra=(1, 3))


def laudez_gorro(s):
    """Gorro de duende caído hacia un lado, con su pluma."""
    s.forma([(-43, -34, 1), (-46, -54), (-34, -76), (-8, -88), (22, -84), (50, -70), (74, -46), (78, -26, 1), (64, -34), (50, -40), (43, -34, 1), (0, -46)], VERDE[2],
            [([(20, -92), (84, -60), (82, -20), (44, -32), (52, -50), (36, -66)], VERDE[1]), ([(58, -50), (72, -44), (80, -22), (60, -34)], VERDE[0]),
             ([(-36, -56), (-26, -74), (-8, -82), (4, -82), (-14, -70), (-26, -52)], VERDE[3])])
    s.linea([(46, -62), (52, -52), (51, -42)], VERDE[0], 1.4)
    s.linea([(20, -72), (32, -66), (39, -56)], VERDE[0], 1.3)
    s.forma([(-47, -38), (-24, -48), (0, -51), (24, -48), (47, -38), (47, -26), (24, -36), (0, -39), (-24, -36), (-47, -26)], CUERO[2],
            [([(12, -54), (52, -44), (52, -22), (16, -34)], CUERO[1]), ([(-40, -38), (-20, -45), (-20, -43), (-40, -35)], CUERO[3])], LINEA)


def laudez_pluma(s):
    s.forma([(-32, -42, 1), (-52, -62), (-66, -88), (-68, -112, 1), (-50, -100), (-36, -78), (-28, -50)], "df5235",
            [([(-68, -112), (-44, -84), (-29, -44), (-20, -60), (-44, -104)], "a02b63"), ([(-64, -106), (-60, -86), (-54, -76), (-58, -92)], "ff8933")])
    s.linea([(-31, -43), (-46, -72), (-64, -106)], "f8e0a0", 1.2)
    s.linea([(-58, -80), (-51, -82)], "6b2058", 1.2)
    s.elipse(-31, -41, 5, 5, ORO[2], [([(-32, -39), (-24, -44), (-26, -34), (-34, -34)], ORO[0])], LINEA)


LAUDEZ = dict(piel=ROSADA, pelo=MORENO, iris=("6b2058", "a02b63", "ff8933"), giro=-6, menton=42, quijada=2, ojo=(.93, .9), rubor="f8a692", guino=1,
              detras=laudez_detras, cuerpo=laudez_cuerpo, tocado=laudez_gorro, adorno=laudez_pluma, manga=CREMA,
              mechones=[((-34, -40), (-62, -4), (-50, 26), 11, -1), ((34, -40), (62, -4), (52, 24), 11, 1),
                        ((-28, -44), (-46, -16), (-37, 6), 10, -1), ((30, -44), (46, -16), (37, 4), 10, 1),
                        ((12, -48), (-22, -34), (-31, -6), 12, -1), ((14, -48), (4, -26), (-12, -8), 10, -1), ((10, -48), (30, -30), (24, -7), 11, 1)],
              poses=[lambda L, M: (laud(L), brazo_cruz(L, 1, M), brazo_cruz(L, -1, M)),
                     lambda L, M: (laud(L), brazo_cruz(L, 1, M), brazo_alto(L, -1, mano_dedo, M)),
                     lambda L, M: (brazo_cadera(L, 1, M), brazo_cruz(L, -1, M))])


# --- Nyx, del bosque sin luna --------------------------------------------------
def nyx_detras(a, v):
    a.forma([(-32, -52), (-56, -20), (-62, 24), (-64 + v, 74), (-58 + v * 2, 124, 1), (-46 + v, 104), (-36 + v * 2, 132, 1), (-28, 100), (28, 100), (38 + v * 2, 130, 1),
             (46 + v, 104), (60 + v * 2, 126, 1), (66 + v, 74), (62, 24), (56, -20), (32, -52)], NIEVE[1], [([(-34, 0), (34, 0), (34, 140), (-34, 140)], NIEVE[0])])


def nyx_cuerpo(L):
    P = GRIS
    n = Capa(CX, TORSO)
    n.forma([(-12, 30, 1), (12, 30, 1), (13, 62), (24, 72), (0, 96), (-24, 72), (-13, 62)], P[2], [([(-13, 34), (0, 52), (15, 46), (15, 30), (-15, 30)], P[1]), ([(6, 40), (18, 40), (24, 74), (3, 92)], P[1])])
    L.pon(n)
    t = Capa(CX, TORSO)
    t.forma([(-22, 62), (-44, 72), (-52, 90), (-42, 124), (-36, 150), (-42, 194, 1), (42, 194, 1), (36, 150), (42, 124), (52, 90), (44, 72), (22, 62), (12, 84), (0, 104, 1), (-12, 84)], NEGRO[1],
            [([(14, 70), (56, 70), (52, 194), (18, 194), (26, 120)], NEGRO[0]), ([(-40, 80), (-32, 76), (-28, 98), (-34, 114), (-40, 100)], NEGRO[2])])
    t.forma([(-10, 92, 1), (0, 106, 1), (10, 92, 1), (14, 120), (10, 164, 1), (-10, 164, 1), (-14, 120)], VIOLETA[1], [([(2, 100), (18, 94), (16, 166), (3, 166)], VIOLETA[0]), ([(-9, 104), (-5, 108), (-6, 140), (-9, 130)], VIOLETA[2])], LINEA)
    for i in range(4):
        t.linea([(-6, 114 + i * 11), (0, 118 + i * 11, 1), (6, 114 + i * 11)], VIOLETA[3], 1.2)
    t.forma([(-38, 160, 1), (0, 166), (38, 160, 1), (40, 172, 1), (0, 178), (-40, 172, 1)], ORO[2], [([(10, 156), (50, 156), (50, 184), (10, 184)], ORO[1])], LINEA)
    t.forma([(-9, 169, 1), (0, 158, 1), (9, 169, 1), (0, 181, 1)], VIOLETA[2], [([(0, 158), (10, 169), (0, 182)], VIOLETA[1])], LINEA)
    L.pon(t)
    c = Capa(CX, TORSO)   # cuello alto, abierto
    for s in (-1, 1):
        f = lambda p: espejo(p, s)
        c.forma(f([(0, 104, 1), (13, 82), (15, 58), (24, 44, 1), (38, 58), (44, 78), (24, 92)]), NEGRO[2 if s < 0 else 1], [(f([(16, 60), (24, 46), (28, 58), (20, 82), (2, 104), (12, 84)]), VIOLETA[1])], LINEA)
    c.elipse(0, 103, 5, 5.4, ORO[2], [([(0, 100), (6, 100), (4, 110), (-3, 109)], ORO[0])], LINEA)
    c.elipse(0, 103, 2.4, 2.6, "a02b63")
    L.pon(c, sombra=(1, 3))


def nyx_mechones(L, v):
    """Dos mechones largos por delante de los hombros."""
    m = Capa(CX, CY)
    for s in (-1, 1):
        m.mechon((s * 44, 14), (s * 62 + v, 60), (s * 40 + v * 2, 128), 13, NIEVE, None, lado=s)
        m.mechon((s * 40, 20), (s * 48 + v, 66), (s * 52 + v * 2, 108), 9, NIEVE, None, lado=s)
    L.pon(m, sombra=(2, 2))


def nyx_casquete(f):
    f.forma([(-42, -22, 1), (-38, -46), (-22, -60), (0, -65), (22, -60), (38, -46), (42, -22, 1), (22, -41), (0, -47, 1), (-22, -41)], NIEVE[2],
            [([(14, -66), (46, -50), (46, -20), (26, -38), (30, -48)], NIEVE[1])], NIEVE[0], 1.1)


def nyx_diadema(s):
    s.linea([(-39, -26), (-20, -33), (0, -29), (20, -33), (39, -26)], ORO[1], 2.6)
    s.linea([(-39, -27), (-20, -34), (0, -30), (20, -34)], ORO[3], 1.2)
    s.forma([(0, -35, 1), (5.5, -28, 1), (0, -18, 1), (-5.5, -28, 1)], "a02b63", [([(0, -36), (6, -28), (0, -17)], "6b2058")], LINEA)


NYX = dict(piel=GRIS, pelo=NIEVE, iris=("6b2058", "a02b63", "f8a692"), giro=-4, menton=42, quijada=-1, ojo=(1., .92), rubor="8e4d57", elfo=True,
           detras=nyx_detras, cuerpo=nyx_cuerpo, sueltos=nyx_mechones, casquete=nyx_casquete, tocado=nyx_diadema, tinta={"bd6a62": "656e97", "753027": "404973"}, manga=NEGRO,
           mechones=[((-26, -56), (-64, -30), (-54, 26), 13, -1), ((26, -56), (64, -30), (55, 24), 13, 1),
                     ((-8, -63), (-50, -46), (-40, -4), 15, -1), ((6, -63), (50, -48), (41, -6), 15, 1),
                     ((-2, -64), (-34, -54), (-28, -10), 13, -1), ((2, -64), (34, -54), (27, -12), 13, 1)],
           poses=[lambda L, M: (brazo_cruz(L, 1, M), brazo_cruz(L, -1, M)),
                  lambda L, M: (objeto_carta(L), brazo_cruz(L, 1, M), brazo_cruz(L, -1, M)),
                  lambda L, M: (brazo_cadera(L, 1, M), brazo_cruz(L, -1, M))])

# --- Migas, el ogro que mira ---------------------------------------------------
OGRO = ("3a4a52", "4f7a4a", "7fa84a", "a8c860")
CUERNO = ("cdb08c", "f6e4c0", "fffbe8", "fffbe8")
PELLEJO = ("52333f", "8a5a44", "b8835a", "dcb184")
for r in (OGRO, PELLEJO):
    for a, b in zip(r, r[1:]):
        A.BAJA.setdefault(b, a)


def objeto_dibujo(L):
    """La tienda, a carboncillo y con un solo sol."""
    b = Capa(CX, TORSO - 14)
    b.c.rotate(.07)
    b.forma([(-42, 112, 1), (40, 110, 1), (42, 172, 1), (-40, 174, 1)], CREMA[2], [([(26, 108), (46, 108), (46, 176), (30, 176)], CREMA[1])], LINEA)
    b.forma([(-22, 160, 1), (-22, 140, 1), (0, 122, 1), (22, 140, 1), (22, 160, 1)], "9d6dff", [([(-24, 141), (24, 141), (24, 162), (-24, 162)], "feae70")], CUERO[0])
    b.forma([(-5, 160, 1), (-5, 147, 1), (5, 147, 1), (5, 160, 1)], CUERO[1])
    b.elipse(29, 122, 5, 5, ORO[2], (), ORO[0])
    for x in (-32, -28, 29, 33):
        b.linea([(x, 160), (x, 152)], VERDE[1], 1.6)
    L.pon(b, sombra=(2, 3))


def objeto_bollo(L):
    b = Capa(CX, TORSO - 10)
    b.forma([(-26, 154), (-24, 138), (-8, 128), (12, 129), (18, 134, 1), (16, 139, 1), (23, 141, 1), (22, 147, 1), (29, 150, 1), (22, 164), (0, 168), (-20, 164)], MADERA[2],
            [([(-30, 156), (0, 160), (32, 152), (30, 174), (-28, 174)], MADERA[1]), ([(-20, 142), (-8, 133), (6, 133), (-6, 138), (-16, 148)], MADERA[3])], LINEA)
    for x, y in ((-10, 143), (2, 139), (-2, 149), (10, 149)):
        b.linea([(x, y), (x + 3, y - 2)], CREMA[2], 1.6)
    L.pon(b, sombra=(2, 3))


def migas_detras(a, v):
    a.forma([(-34, -44), (-44, -18), (-42, 10), (-34 + v, 22, 1), (-28, 14), (28, 14), (36 + v, 24, 1), (42, 10), (44, -18), (34, -44)], MORENO[1], [([(-34, -10), (34, -10), (34, 30), (-34, 30)], MORENO[0])])


def migas_orejas(c):
    """Grandes, caídas y con un mordisco viejo."""
    P = OGRO
    for s in (-1, 1):
        f = lambda p: espejo(p, s)
        c.forma(f([(34, -6), (52, -10), (72, 2), (84, 22, 1), (66, 24), (50, 20), (36, 16)]), P[2], [(f([(40, 2), (54, -2), (68, 8), (76, 19), (60, 17), (44, 11)]), P[1]), (f([(44, 5), (56, 4), (64, 12), (52, 12)]), "c87f7a")], P[0])


def migas_bajo(c):
    """Los colmillos de abajo, la nariz ancha y pecas."""
    P = OGRO
    c.forma([(-9, 24), (-6, 18), (0, 16.5), (6, 18), (9, 24), (5, 27), (0, 25.5), (-5, 27)], P[2], [([(-9, 23), (9, 23), (6, 29), (-6, 29)], P[1])], P[0], 1.1)
    for s in (-1, 1):
        c.forma(espejo([(12, 36, 1), (14.5, 27, 1), (18, 35, 1), (15, 38)], s), CUERNO[2], [(espejo([(15, 27), (19, 34), (16, 39)], s), CUERNO[0])], LINEA, 1.1)
        for x, y in ((28, 15), (33, 18), (31, 22)):
            c.elipse(s * x, y, 1.1, 1.1, P[1])


def migas_cuerpo(L):
    P = OGRO
    n = Capa(CX, TORSO)
    n.forma([(-22, 28, 1), (22, 28, 1), (24, 60), (38, 74), (0, 96), (-38, 74), (-24, 60)], P[2], [([(-22, 34), (0, 54), (24, 46), (24, 28), (-24, 28)], P[1]), ([(12, 40), (28, 40), (38, 76), (8, 90)], P[1])])
    L.pon(n)
    t = Capa(CX, TORSO)   # chaleco de pellejo, de un hermano mayor
    t.forma([(-28, 62), (-50, 70), (-60, 90), (-57, 124), (-60, 154), (-58, 194, 1), (58, 194, 1), (60, 154), (57, 124), (60, 90), (50, 70), (28, 62), (12, 88), (0, 96), (-12, 88)], PELLEJO[2],
            [([(20, 68), (66, 70), (64, 196), (26, 196), (34, 120)], PELLEJO[1]), ([(-52, 80), (-42, 76), (-38, 100), (-46, 120), (-54, 104)], PELLEJO[3])])
    t.linea([(0, 96), (1, 160)], PELLEJO[0], 1.4)
    for i in range(4):   # cosido a mano
        t.linea([(-6, 104 + i * 14), (7, 109 + i * 14)], CREMA[2], 1.6)
    t.forma([(24, 122, 1), (44, 119, 1), (46, 139, 1), (26, 142, 1)], VINO[1], [([(36, 118), (48, 118), (48, 142), (38, 142)], "a02b63")], LINEA)   # remiendo
    for a, b in (((22, 126), (28, 125)), ((23, 136), (29, 135)), ((42, 123), (48, 122)), ((43, 133), (49, 132))):
        t.linea([a, b], CREMA[2], 1.2)
    t.forma([(-59, 162, 1), (0, 168), (59, 162, 1), (59, 174, 1), (0, 180), (-59, 174, 1)], CUERO[1], [([(-60, 160), (-10, 164), (-10, 172), (-60, 170)], CUERO[2])], LINEA)
    L.pon(t)
    c = Capa(CX, TORSO)   # bufanda de lana, que en la cordillera hace frío
    c.forma([(-32, 62), (-16, 72), (0, 75), (16, 72), (32, 62), (38, 74), (24, 88), (0, 94), (-24, 88), (-38, 74)], VINO[2],
            [([(6, 70), (40, 58), (40, 82), (4, 98)], VINO[1])], LINEA)
    c.forma([(-26, 82, 1), (-10, 86, 1), (-11, 126, 1), (-27, 124, 1)], VINO[2], [([(-17, 84), (-8, 84), (-9, 128), (-17, 128)], VINO[1])], LINEA)
    for y in (94, 104, 114):
        c.linea([(-26, y), (-11, y + 2)], CREMA[2], 1.8)
    L.pon(c, sombra=(1, 3))


def migas_cuernos(s):
    for k in (-1, 1):
        f = lambda p: espejo(p, k)
        s.forma(f([(20, -50, 1), (24, -66), (36, -80, 1), (40, -62), (34, -44, 1)]), CUERNO[2], [(f([(30, -50), (36, -80), (44, -62), (38, -42)]), CUERNO[0])], LINEA)
        s.linea(f([(23, -57), (36, -53)]), CUERNO[0], 1.4)


MIGAS = dict(piel=OGRO, pelo=MORENO, iris=("753027", "d27d2c", "f8e0a0"), giro=4, menton=42, quijada=9, ojo=(1.02, 1.), rubor="b98a5a", boca=33,
             detras=lambda a, v: (migas_detras(a, v), migas_orejas(a)), bajo=migas_bajo, cuerpo=migas_cuerpo, tocado=migas_cuernos, manga=PELLEJO,
             tinta={"bd6a62": "3a4a52"},
             mechones=[((-32, -42), (-52, -14), (-43, 8), 9, -1), ((32, -42), (52, -14), (44, 6), 9, 1),
                       ((-22, -48), (-38, -30), (-30, -10), 10, -1), ((22, -48), (38, -30), (31, -12), 10, 1),
                       ((-4, -52), (-18, -36), (-13, -14), 9, -1), ((4, -52), (12, -34), (8, -16), 9, 1)],
             poses=[lambda L, M: (brazo_cruz(L, 1, M), brazo_cruz(L, -1, M)),
                    lambda L, M: (objeto_dibujo(L), brazo_cruz(L, 1, M), brazo_cruz(L, -1, M)),
                    lambda L, M: (objeto_bollo(L), brazo_cruz(L, 1, M), brazo_cruz(L, -1, M))])

# --- Tizón, el herrero ogro ---------------------------------------------------
CENIZO = ("3b3f52", "5b6a66", "86977a", "b2c08f")
REGIA = ("52264a", "8a3350", "c04a50", "e4785c")
DELANTAL = ("35222a", "5c3b3a", "82574a", "ab7a5e")
for r in (CENIZO, REGIA, DELANTAL):
    for a, b in zip(r, r[1:]):
        A.BAJA.setdefault(b, a)


def ogro_orejas(P):
    """Como las de Migas, con más años: más anchas y con un aro."""
    def pinta(c):
        for s in (-1, 1):
            f = lambda p: espejo(p, s)
            c.forma(f([(34, -6), (54, -14), (76, -6), (86, 12, 1), (68, 18), (50, 20), (36, 16)]), P[2], [(f([(40, 2), (56, -6), (72, 2), (79, 11), (62, 13), (44, 11)]), P[1])], P[0])
            c.forma(f([(66, 17), (71, 20), (70, 27), (64, 28), (61, 22)]), ORO[2], [(f([(64, 20), (68, 21), (67, 25), (64, 25)]), P[1])], LINEA, 1.1)
    return pinta


def ogro_bajo(P, grande=1.):
    def pinta(c):
        c.forma([(-11, 24), (-7, 17), (0, 15), (7, 17), (11, 24), (6, 28), (0, 26), (-6, 28)], P[2], [([(-11, 23), (11, 23), (7, 30), (-7, 30)], P[1])], P[0], 1.1)
        for s in (-1, 1):
            c.forma(espejo([(11, 37, 1), (15, 37 - 13 * grande, 1), (20, 36, 1), (16, 40)], s), CUERNO[2], [(espejo([(15, 25), (21, 34), (17, 41)], s), CUERNO[0])], LINEA, 1.1)
    return pinta


def barba(L, B, largo):
    """Cae sobre el pecho, por detrás de la cara: los gestos no la tocan."""
    c = Capa(CX, CY, giro=-3, eje=(0, 60))
    c.forma([(-42, -4, 1), (-35, 20), (-22, 37), (-9, 41), (0, 40), (9, 41), (22, 37), (35, 20), (42, -4, 1), (46, 24), (34, 50), (20, 64), (9, 60), (0, largo, 1), (-9, 60), (-20, 64), (-34, 50), (-46, 24)], B[2],
            [([(10, 40), (48, 0), (50, 40), (20, 70), (4, largo)], B[1]), ([(-40, 14), (-30, 32), (-22, 50), (-32, 46), (-42, 26)], B[3])], B[0])
    for x, y in ((-24, 46), (-10, 50), (8, 52), (24, 46)):
        c.linea([(x, y - 6), (x * .9, y + 9)], B[0], 1.3)
    L.pon(c, sombra=(0, 3))


def tizon_cuerpo(L):
    P = CENIZO
    n = Capa(CX, TORSO)
    n.forma([(-26, 28, 1), (26, 28, 1), (30, 60), (48, 74), (0, 98), (-48, 74), (-30, 60)], P[2], [([(12, 40), (34, 40), (48, 78), (8, 92)], P[1])])
    L.pon(n)
    t = Capa(CX, TORSO)   # el pecho, ancho como una puerta
    t.forma([(-28, 62), (-54, 68), (-68, 92), (-64, 126), (-64, 156), (-62, 194, 1), (62, 194, 1), (64, 156), (64, 126), (68, 92), (54, 68), (28, 62), (0, 80)], P[2], [([(24, 66), (74, 70), (70, 196), (34, 196), (40, 120)], P[1])])
    t.forma([(-30, 88, 1), (30, 88, 1), (38, 116), (48, 130), (52, 194, 1), (-52, 194, 1), (-48, 130), (-38, 116)], DELANTAL[2], [([(16, 84), (50, 84), (56, 196), (24, 196), (28, 130)], DELANTAL[1]), ([(-28, 92), (-20, 92), (-26, 124), (-34, 130)], DELANTAL[3])], LINEA)
    for s in (-1, 1):
        t.forma(espejo([(20, 90, 1), (30, 90, 1), (44, 68, 1), (35, 64, 1)], s), DELANTAL[1], (), LINEA)
        t.elipse(s * 25, 95, 3, 3, ORO[2], (), LINEA)
    for x, y in ((-18, 120), (12, 138), (-6, 158), (26, 112)):   # quemaduras de toda una vida
        t.elipse(x, y, 3.4, 2.6, DELANTAL[0])
        t.elipse(x + 1, y, 1.4, 1, "d27d2c")
    L.pon(t)


def tizon_cabeza(s):
    """Un cuerno entero, otro roto, y las gafas de forjar en la frente."""
    s.forma([(-20, -50, 1), (-26, -68), (-42, -82, 1), (-42, -62), (-34, -44, 1)], CUERNO[2], [([(-30, -50), (-42, -82), (-48, -62), (-38, -42)], CUERNO[0])], LINEA)
    s.forma([(20, -50, 1), (24, -62, 1), (29, -58, 1), (32, -64, 1), (38, -58, 1), (34, -44, 1)], CUERNO[2], [([(29, -48), (34, -64), (44, -58), (38, -42)], CUERNO[0])], LINEA)
    s.forma([(-39, -38), (0, -44), (39, -38), (39, -30), (0, -36), (-39, -30)], DELANTAL[1], (), LINEA)
    for x in (-15, 15):
        s.elipse(x, -38, 12, 10, ORO[1], (), LINEA)
        s.elipse(x, -38, 8.4, 6.8, "4fa4b8", [([(x - 9, -46), (x + 2, -46), (x - 5, -32), (x - 12, -32)], "92e8c0")], LINEA)


def objeto_resguardo(L):
    """La mitad de un papel, con el canto roto."""
    b = Capa(CX, TORSO - 12)
    b.c.rotate(.06)
    b.forma([(-34, 116, 1), (28, 114, 1), (23, 123, 1), (30, 131, 1), (24, 140, 1), (31, 149, 1), (25, 158, 1), (29, 170, 1), (-34, 172, 1)], CREMA[2], [([(14, 110), (34, 110), (34, 174), (18, 174)], CREMA[1])], LINEA)
    for i, x in enumerate((16, 8, 14, -4)):
        b.linea([(-26, 126 + i * 7), (x, 125.6 + i * 7)], "bd6a62", 1.2)
    b.elipse(-22, 161, 6, 6, "a02b63", [([(-22, 154), (-14, 154), (-14, 168), (-20, 168)], VINO[1])], LINEA)
    L.pon(b, sombra=(2, 3))


def objeto_martillo(L):
    b = Capa(CX, TORSO - 10)
    b.c.rotate(-.5)
    b.forma([(-58, 150, 1), (40, 150, 1), (40, 159, 1), (-58, 159, 1)], MADERA[1], [([(-60, 155), (44, 155), (44, 162), (-60, 162)], MADERA[0])], LINEA)
    b.forma([(-82, 132, 1), (-54, 132, 1), (-50, 140, 1), (-50, 170, 1), (-54, 177, 1), (-82, 177, 1)], GRIS[1], [([(-64, 130), (-48, 130), (-48, 180), (-64, 180)], GRIS[0]), ([(-80, 136), (-74, 136), (-74, 170), (-80, 170)], GRIS[2])], LINEA)
    L.pon(b, sombra=(2, 3))


CRUZA = lambda L, M: (brazo_cruz(L, 1, M), brazo_cruz(L, -1, M))
TIZON = dict(piel=CENIZO, pelo=NIEVE, iris=("753027", "df5235", "ffcf70"), giro=-3, menton=42, quijada=12, ojo=(.84, .78), rubor="a98a5a", boca=33,
             detras=lambda a, v: ogro_orejas(CENIZO)(a), sueltos=lambda L, v: barba(L, NIEVE, 84 + v), bajo=ogro_bajo(CENIZO), cuerpo=tizon_cuerpo, tocado=tizon_cabeza, manga=CENIZO,
             tinta={"bd6a62": "3b3f52"},
             mechones=[((-32, -40), (-52, -18), (-44, 4), 9, -1), ((32, -40), (52, -18), (45, 2), 9, 1), ((-22, -46), (-38, -34), (-33, -18), 9, -1), ((22, -46), (38, -34), (34, -20), 9, 1)],
             poses=[CRUZA, lambda L, M: (objeto_resguardo(L), CRUZA(L, M)), lambda L, M: (objeto_martillo(L), CRUZA(L, M))])


# --- El Ogro Rey --------------------------------------------------------------
def rey_cuerpo(L):
    P = REGIA
    t = Capa(CX, TORSO)
    t.forma([(-28, 62), (-58, 66), (-76, 92), (-72, 126), (-70, 156), (-68, 194, 1), (68, 194, 1), (70, 156), (72, 126), (76, 92), (58, 66), (28, 62), (0, 84)], VINO[1],
            [([(22, 66), (80, 70), (76, 196), (36, 196), (42, 120)], VINO[0]), ([(-60, 82), (-50, 78), (-46, 104), (-54, 120), (-62, 104)], VINO[2])])
    t.forma([(-16, 88, 1), (16, 88, 1), (20, 194, 1), (-20, 194, 1)], P[2], [([(2, 86), (22, 86), (24, 196), (8, 196)], P[1])])
    for s in (-1, 1):   # galón de oro
        t.forma(espejo([(14, 88, 1), (20, 88, 1), (26, 194, 1), (19, 194, 1)], s), ORO[2], (), LINEA)
    t.forma([(-70, 166, 1), (0, 172), (70, 166, 1), (70, 180, 1), (0, 186), (-70, 180, 1)], ORO[1], [([(-72, 164), (0, 170), (0, 176), (-72, 172)], ORO[2])], LINEA)
    L.pon(t)
    c = Capa(CX, TORSO)   # cuello de piel blanca
    c.forma([(-36, 58), (-62, 60), (-78, 76), (-72, 92), (-54, 92), (-46, 100), (-30, 96), (-18, 106), (0, 102), (18, 106), (30, 96), (46, 100), (54, 92), (72, 92), (78, 76), (62, 60), (36, 58), (18, 78), (0, 82), (-18, 78)], BLANCO[2],
            [([(8, 84), (40, 66), (84, 64), (84, 96), (20, 112)], BLANCO[1])], LINEA)
    for x, y in ((-60, 76), (-40, 84), (-16, 93), (18, 94), (42, 85), (62, 77)):
        c.linea([(x, y - 3), (x + 1, y + 4)], LINEA, 2.2)
    L.pon(c, sombra=(0, 4))


def rey_corona(s):
    for k in (-1, 1):
        f = lambda p: espejo(p, k)
        s.forma(f([(30, -40, 1), (42, -60), (60, -70, 1), (56, -48), (38, -30, 1)]), CUERNO[2], [(f([(40, -36), (62, -72), (66, -50), (44, -26)]), CUERNO[0])], LINEA)
    s.forma([(-35, -36), (0, -43), (35, -36), (40, -66, 1), (26, -55, 1), (20, -76, 1), (9, -59, 1), (0, -84, 1), (-9, -59, 1), (-20, -76, 1), (-26, -55, 1), (-40, -66, 1)], ORO[2],
            [([(8, -30), (8, -62), (0, -86), (26, -80), (46, -68), (40, -30)], ORO[1]), ([(-32, -42), (-30, -56), (-26, -50), (-27, -42)], ORO[3])], LINEA)
    s.forma([(-36, -36), (0, -44), (36, -36), (36, -29), (0, -36), (-36, -29)], ORO[1], [([(-38, -38), (0, -46), (0, -40), (-38, -33)], ORO[3])], LINEA)
    s.elipse(0, -52, 5, 6, "df5235", [([(-4, -57), (0, -57), (-1, -50), (-5, -50)], "f8a692")], LINEA)
    for x in (-20, 20):
        s.elipse(x, -48, 3, 3.6, "4fa4b8", (), LINEA)


def objeto_taza(L):
    """La de la sopa: en su mano parece un dedal."""
    b = Capa(CX, TORSO - 12)
    b.forma([(12, 136), (25, 134), (28, 146), (20, 157), (10, 156), (10, 151), (18, 150), (22, 144), (20, 140), (12, 141)], CREMA[1], (), LINEA)
    b.forma([(-18, 128, 1), (14, 128, 1), (13, 150), (8, 162), (-12, 162), (-17, 150)], CREMA[2], [([(4, 126), (18, 126), (16, 166), (0, 166)], CREMA[1])], LINEA)
    b.elipse(-2, 128, 16, 4, CREMA[1], (), LINEA)
    b.elipse(-2, 128.5, 12, 2.6, "d27d2c")
    b.forma([(-9, 152, 1), (-9, 144, 1), (-2, 138, 1), (5, 144, 1), (5, 152, 1)], "9d6dff", [([(-11, 145), (7, 145), (7, 154), (-11, 154)], "ee9e57")], LINEA, 1)
    for x, y in ((-8, 118), (0, 110), (-6, 102)):
        b.linea([(x, y), (x + 3, y - 3), (x, y - 7)], "dfe0e8", 2)
    L.pon(b, sombra=(2, 3))


REY = dict(piel=REGIA, pelo=NEGRO, iris=("753027", "f0a030", "ffe9a0"), giro=-3, menton=43, quijada=14, ojo=(.86, .8), rubor="ff8933", boca=33,
           detras=lambda a, v: ogro_orejas(REGIA)(a), sueltos=lambda L, v: barba(L, NEGRO, 76 + v), bajo=ogro_bajo(REGIA, 1.25), cuerpo=rey_cuerpo, tocado=rey_corona, manga=VINO,
           tinta={"bd6a62": "52264a"},
           mechones=[((-32, -38), (-52, -16), (-44, 6), 10, -1), ((32, -38), (52, -16), (45, 4), 10, 1), ((-22, -44), (-38, -32), (-34, -16), 9, -1), ((22, -44), (38, -32), (35, -18), 9, 1)],
           poses=[CRUZA, lambda L, M: (objeto_taza(L), CRUZA(L, M)), lambda L, M: (objeto_bollo(L), CRUZA(L, M))])

# --- La abuela: la primera dueña ------------------------------------------------
MORADA = ("3a2058", "5a3080", "7d4bb0", "b48ae0")
CANA = ("7c7096", "b4accb", "e4dff0", "fbf6ff")
CHAL = ("6b2058", "a02b63", "c9557a", "f0a0a0")
for r in (MORADA, CANA, CHAL):
    for a, b in zip(r, r[1:]):
        A.BAJA.setdefault(b, a)


def arrugas(P):
    def pinta(c):
        for s in (-1, 1):
            f = lambda p: espejo(p, s)
            c.linea(f([(36, 9), (39, 7)]), P[1], 1.1)
            c.linea(f([(36, 12), (39, 13)]), P[1], 1.1)
            c.linea(f([(14, 27), (16.5, 31), (16, 35)]), P[1], 1.1)
    return pinta


def abuela_detras(a, v):
    a.elipse(-40, -30, 17, 15, CANA[2], [([(-44, -18), (-20, -40), (-20, -10), (-50, -8)], CANA[1])], CANA[0])   # el moño
    a.forma([(-34, -44), (-48, -16), (-46, 12), (-38 + v, 28, 1), (-30, 20), (30, 20), (40 + v, 28, 1), (46, 12), (48, -16), (34, -44)], CANA[1], [([(-34, -10), (34, -10), (34, 34), (-34, 34)], CANA[0])])


def abuela_cuerpo(L):
    P = ROSADA
    n = Capa(CX, TORSO)
    n.forma([(-13, 30, 1), (13, 30, 1), (14, 62), (24, 74), (0, 96), (-24, 74), (-14, 62)], P[2], [([(-14, 34), (0, 52), (16, 46), (16, 30), (-16, 30)], P[1]), ([(7, 40), (20, 40), (24, 76), (3, 92)], P[1])])
    L.pon(n)
    t = Capa(CX, TORSO)
    t.forma([(-24, 62), (-46, 72), (-55, 92), (-50, 124), (-50, 152), (-54, 194, 1), (54, 194, 1), (50, 152), (50, 124), (55, 92), (46, 72), (24, 62), (12, 84), (0, 92), (-12, 84)], MORADA[2],
            [([(16, 68), (60, 70), (60, 196), (22, 196), (28, 120)], MORADA[1]), ([(-44, 82), (-34, 78), (-30, 100), (-38, 118), (-44, 104)], MORADA[3])])
    t.forma([(-26, 112, 1), (0, 115), (26, 112, 1), (38, 150), (42, 196, 1), (-42, 196, 1), (-38, 150)], CREMA[3], [([(12, 108), (40, 108), (46, 198), (16, 198), (22, 150)], CREMA[2])], LINEA)   # delantal
    t.linea([(-20, 142, 1), (20, 142, 1), (18, 164, 1), (0, 168), (-18, 164, 1), (-20, 142, 1)], CREMA[1], 1.4)
    for x, y, col in ((-28, 180, "a02b63"), (30, 176, "4fa4b8"), (8, 184, "63ab3e")):   # manchas de poción
        t.elipse(x, y, 3.6, 2.8, col)
    L.pon(t)
    c = Capa(CX, TORSO)   # chal cruzado, con su broche: la luna de la tienda
    for s in (1, -1):
        f = lambda p: espejo(p, s)
        c.forma(f([(20, 58), (40, 62), (60, 76), (62, 98), (40, 102), (16, 112), (-4, 122, 1), (-10, 110), (6, 96), (16, 78)]), CHAL[2 if s < 0 else 1],
                [(f([(18, 84), (44, 92), (66, 84), (64, 104), (30, 110), (-6, 124), (-8, 112)]), CHAL[1 if s < 0 else 0])], LINEA)
        for k in range(5):
            c.linea(f([(26 + k * 8, 103 - k * 1.2), (27 + k * 8, 110 - k * 1.2)]), CHAL[3 if s < 0 else 2], 1.4)
    c.elipse(0, 108, 7.4, 7.4, ORO[2], [([(0, 100), (9, 100), (9, 117), (1, 117)], ORO[1])], LINEA)
    c.elipse(-1, 108, 4, 4.4, MORADA[1])
    c.elipse(1, 107, 3, 3.6, ORO[3])
    L.pon(c, sombra=(1, 3))


def abuela_trenza(L, v):
    """La misma trenza que su nieta, al otro lado."""
    m = Capa(CX, CY)
    A.trenza(m, -44, 46, CANA, 5, v, dx=-1.6, lazo=MORADA[1:])
    L.pon(m, sombra=(2, 2))


def abuela_sombrero(s):
    """El de siempre: torcido, remendado y con una ramita de lavanda."""
    s.c.save()
    s.c.translate(0, -1)
    s.c.rotate(-.10)
    A.sombrero(s, MORADA, CHAL)
    A.ala(s, MORADA, CHAL)
    s.forma([(-20, -74, 1), (-6, -77, 1), (-4, -64, 1), (-18, -61, 1)], CHAL[1], [([(-10, -78), (-2, -78), (-2, -60), (-10, -60)], CHAL[0])], LINEA)
    for a, b in (((-22, -71), (-16, -72)), ((-21, -65), (-15, -66)), ((-8, -74), (-2, -75)), ((-7, -67), (-1, -68))):
        s.linea([a, b], CREMA[2], 1.3)
    s.c.restore()


def objeto_cuchara(L):
    b = Capa(CX, TORSO - 8)
    b.c.rotate(-.62)
    b.c.scale(-1, 1)
    b.c.translate(50, 0)
    b.forma([(-60, 150, 1), (44, 151, 1), (44, 157, 1), (-60, 158, 1)], MADERA[1], [([(-62, 154), (46, 154), (46, 160), (-62, 160)], MADERA[0])], LINEA)
    b.forma([(-58, 144), (-70, 139), (-88, 142), (-95, 154), (-88, 166), (-70, 169), (-58, 164)], MADERA[2], [([(-98, 156), (-56, 156), (-56, 174), (-98, 174)], MADERA[1])], LINEA)
    b.elipse(-77, 153, 11, 8, "6dc2ca", [([(-90, 155), (-64, 155), (-64, 164), (-90, 164)], "4fa4b8")], MADERA[0])
    L.pon(b, sombra=(2, 3))


def objeto_librote(L):
    """El libro grande, apretado contra el pecho."""
    b = Capa(CX, TORSO - 10)
    b.c.rotate(.05)
    b.forma([(-36, 104, 1), (34, 104, 1), (34, 174, 1), (-36, 174, 1)], VINO[1], [([(14, 100), (40, 100), (40, 178), (20, 178)], VINO[0])], LINEA)
    b.forma([(30, 107, 1), (37, 107, 1), (37, 177, 1), (-30, 177, 1), (-30, 172, 1), (30, 172, 1)], CREMA[2], (), LINEA, 1)
    for x, y in ((-31, 109), (24, 109), (-31, 164), (24, 164)):
        b.forma([(x, y, 1), (x + 6, y, 1), (x + 6, y + 6, 1), (x, y + 6, 1)], ORO[2], (), LINEA, 1)
    b.forma([(0, 118, 1), (4, 131), (15, 132, 1), (6, 139), (9, 151, 1), (-1, 144), (-11, 151, 1), (-8, 139), (-17, 132, 1), (-5, 131)], ORO[2], [([(0, 116), (18, 130), (12, 154), (0, 144)], ORO[1])], LINEA)
    L.pon(b, sombra=(2, 3))


ABUELA = dict(piel=ROSADA, pelo=CANA, iris=("ab5130", "ff8933", "f8e0a0"), giro=5, menton=42, quijada=2, ojo=(.9, .84), rubor="f8a692", guino=1, boca=33,
              detras=abuela_detras, sueltos=abuela_trenza, bajo=arrugas(ROSADA), cuerpo=abuela_cuerpo, tocado=abuela_sombrero, manga=MORADA,
              mechones=[((-34, -40), (-56, -8), (-44, 20), 11, -1), ((34, -40), (56, -8), (45, 20), 11, 1), ((-20, -48), (-44, -30), (-34, -6), 12, -1), ((20, -48), (44, -30), (35, -8), 12, 1),
                        ((-2, -52), (-26, -40), (-27, -16), 11, -1), ((2, -52), (24, -40), (24, -18), 11, 1)],
              poses=[lambda L, M: (brazo_cadera(L, 1, M), brazo_cadera(L, -1, M)),
                     lambda L, M: (objeto_cuchara(L), CRUZA(L, M)),
                     lambda L, M: (objeto_librote(L), CRUZA(L, M))])


# --- Don Anselmo, el maestro ------------------------------------------------------
def anselmo_cuerpo(L):
    t = Capa(CX, TORSO)
    t.forma([(-24, 60), (-46, 70), (-56, 92), (-52, 124), (-52, 154), (-56, 194, 1), (56, 194, 1), (52, 154), (52, 124), (56, 92), (46, 70), (24, 60), (0, 80)], NOCHE[2],
            [([(16, 66), (62, 70), (62, 196), (24, 196), (30, 120)], NOCHE[1]), ([(-46, 82), (-36, 78), (-32, 102), (-40, 120), (-46, 104)], NOCHE[3])])
    t.forma([(-12, 76, 1), (12, 76, 1), (16, 194, 1), (-16, 194, 1)], CREMA[2], [([(3, 74), (18, 74), (20, 196), (6, 196)], CREMA[1])], LINEA)
    for s in (-1, 1):
        t.forma(espejo([(12, 70, 1), (20, 68, 1), (24, 194, 1), (16, 194, 1)], s), ORO[2], [(espejo([(16, 70), (22, 68), (26, 196), (20, 196)], s), ORO[1])], LINEA)
    for x, y in ((-40, 132), (40, 126), (-34, 182), (42, 176)):   # tiza
        t.linea([(x - 4, y), (x + 4, y - 3)], BLANCO[2], 1.6)
    L.pon(t)


def anselmo_gafas(c):
    """De media luna, y bajas: mira siempre por encima."""
    arrugas(ROSADA)(c)
    for s in (-1, 1):
        f = lambda p: espejo(p, s)
        c.linea(f([(8, 20, 1), (31, 20, 1), (29, 27), (20, 30), (11, 27), (8, 20, 1)]), ORO[0], 1.5)
        c.linea(f([(31, 20), (40, 12)]), ORO[0], 1.2)
    c.linea([(-8, 20.5), (0, 18.6), (8, 20.5)], ORO[0], 1.4)


def anselmo_sombrero(s):
    s.c.save()
    s.c.rotate(.05)
    A.sombrero(s, NOCHE, ORO)
    A.ala(s, NOCHE, ORO)
    s.c.restore()


def objeto_sobre(L):
    b = Capa(CX, TORSO - 6)
    b.c.rotate(-.07)
    b.forma([(-36, 122, 1), (34, 122, 1), (34, 168, 1), (-36, 168, 1)], CREMA[2], [([(-38, 148), (36, 148), (36, 172), (-38, 172)], CREMA[1])], LINEA)
    b.linea([(-36, 122, 1), (-1, 149, 1), (34, 122, 1)], CREMA[0], 1.5)
    b.elipse(-1, 147, 7, 7, "a02b63", [([(-1, 138), (8, 138), (8, 156), (0, 156)], VINO[1])], LINEA)
    b.elipse(-1.6, 146, 2.6, 3, ORO[2])
    L.pon(b, sombra=(2, 3))


def objeto_tarro(L):
    """Mil noventa y cinco monedas."""
    b = Capa(CX, TORSO - 10)
    b.forma([(-20, 112, 1), (20, 112, 1), (26, 124), (26, 168), (20, 176), (-20, 176), (-26, 168), (-26, 124)], "a3d3dc", [([(10, 110), (30, 110), (30, 180), (14, 180)], "7ab4c4")], LINEA)
    b.forma([(-23, 128), (-8, 124), (8, 128), (23, 125), (23, 168), (18, 173), (-18, 173), (-23, 168)], "d27d2c", [([(8, 122), (26, 122), (26, 176), (12, 176)], "ab5130")])
    for i, (x, y) in enumerate(((-15, 133), (-3, 130), (10, 133), (-9, 142), (4, 141), (17, 143), (-16, 152), (-3, 152), (10, 153), (-9, 162), (4, 163), (16, 163))):
        b.elipse(x, y, 5.6, 3.6, "ff8933" if i % 3 else "feae70", (), "753027")
    b.linea([(-20, 128), (-20, 160)], "f5ffe8", 2)
    b.forma([(-22, 104, 1), (22, 104, 1), (22, 114, 1), (-22, 114, 1)], CUERO[2], [([(4, 102), (24, 102), (24, 116), (8, 116)], CUERO[1])], LINEA)
    L.pon(b, sombra=(2, 3))


ANSELMO = dict(piel=ROSADA, pelo=NIEVE, iris=("2f5753", "4fa4b8", "92e8c0"), giro=-4, menton=42, quijada=3, ojo=(.82, .74), rubor="f8a692", boca=35,
               detras=lambda a, v: a.forma([(-34, -44), (-50, -14), (-50, 20), (-42 + v, 48, 1), (-30, 34), (30, 34), (42 + v, 48, 1), (50, 20), (50, -14), (34, -44)], NIEVE[1], [([(-34, 0), (34, 0), (34, 50), (-34, 50)], NIEVE[0])]),
               sueltos=lambda L, v: barba(L, NIEVE, 104 + v), bajo=anselmo_gafas, cuerpo=anselmo_cuerpo, tocado=anselmo_sombrero, manga=NOCHE,
               mechones=[((-32, -40), (-54, -10), (-47, 24), 10, -1), ((32, -40), (54, -10), (48, 22), 10, 1), ((-22, -46), (-40, -34), (-36, -12), 9, -1), ((22, -46), (40, -34), (37, -14), 9, 1)],
               poses=[CRUZA, lambda L, M: (objeto_sobre(L), CRUZA(L, M)), lambda L, M: (objeto_tarro(L), CRUZA(L, M))])

GENTE = {"npc_aldeano": TOMAS, "npc_bardo": LAUDEZ, "npc_elfo_oscuro": NYX, "ogro_migas": MIGAS, "ogro_tizon": TIZON, "ogro_rey": REY, "maga_abuela": ABUELA, "npc_anciano_sabio": ANSELMO}


def pinta(D, gesto="normal", pose=0, v=0):
    A.PIEL = D["piel"]
    L = Lienzo()
    giro = dict(giro=D["giro"], eje=(0, 60))
    a = Capa(CX, CY, **giro)
    D["detras"](a, v)
    L.pon(a)
    D["cuerpo"](L)
    D["poses"][pose](L, D["manga"])
    if "sueltos" in D:
        D["sueltos"](L, v)
    k = Capa(CX, CY, **giro)
    D.get("cabeza", cabeza)(k, D, gesto)
    L.pon(k, sombra=(1, 5))
    for de, por in D.get("tinta", {}).items():   # las líneas de la cara, a juego con la piel
        x, y, an, al = CARA
        z = L.im[y:y + al, x:x + an]
        z[(z == (*A.hx(de), 255)).all(-1)] = (*A.hx(por), 255)
    if "adorno" in D:
        p = Capa(CX, CY, **giro)
        D["adorno"](p)
    f = Capa(CX, CY, **giro)
    if "casquete" in D:
        D["casquete"](f)
    flequillo(f, D, v)
    if "cabeza" not in D:
        cejas(f, D, gesto)
    L.pon(f, sombra=(1, 3))
    s = Capa(CX, CY, **giro)
    D["tocado"](s)
    L.pon(s, sombra=(0, 4))
    if "adorno" in D:
        L.pon(p)
    A.PIEL = ROSADA
    return L.im


def hojas(D):
    x, y, an, al = CARA
    trozo = lambda im: im[y:y + al, x:x + an]
    cuerpos = [[pinta(D, pose=p, v=v) for v in (-1, 0, 1)] for p in range(3)]
    caras = [[pinta(D, g + s) for g in A.GESTOS] for s in ("", "+habla", "+parpadeo", "+habla+parpadeo")]
    # La cara solo lleva los puntos que algún gesto cambia; ahí no puede entrar ni el pelo
    # ni la pose, y fuera de su recuadro no puede cambiar nada.
    base = cuerpos[0][1]
    toca = np.any([(c != base).any(-1) for f in caras for c in f], 0)
    fuera = toca.copy()
    trozo(fuera)[:] = False
    assert not fuera.any(), ("el gesto se sale", np.argwhere(fuera)[[0, -1]])
    for f in cuerpos:
        for c in f:
            d = (c != base).any(-1) & toca
            assert not d.any(), ("el pelo o la pose entran en la cara", np.argwhere(d)[[0, -1]])
    for f in caras:
        for c in f:
            c[~toca] = 0
    junta = lambda filas: Image.fromarray(np.concatenate([np.concatenate(f, 1) for f in filas]))
    return junta(cuerpos), junta([[trozo(c) for c in f] for f in caras])


def main(GENTE=GENTE):
    sale = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/ui/clientes"
    sale.mkdir(exist_ok=True)
    for n in sys.argv[1:] or GENTE:
        for que, im in zip(("cuerpo", "cara"), hojas(GENTE[n])):
            im.save(sale / f"{n}_{que}.png", optimize=True)


if __name__ == "__main__":
    main()
