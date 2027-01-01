"""Peinados, sombreros, ropa y objetos para vestir a los clientes de gente_anime.py.

Cada función devuelve otra que dibuja: se elige la pieza y sus colores en la ficha. La
cabeza tiene el centro en los ojos; el cuerpo cuelga de TORSO (cuello 30, hombros 70,
cintura 165, corte 194). Las rampas van de sombra a luz.
"""
from math import cos, pi, sin

import maga_anime as A
from maga_anime import (BLANCO, CREMA, CUERO, CX, CY, LINEA, NOCHE, ORO, TORSO, VINO, Capa, boca, brazo_alto,
                        brazo_cadera, brazo_cruz, espejo, mano_dedo, mano_palma)
from clientes_anime import (CANA, CRUZA, CUERNO, GRIS, MADERA, MORADA, MORENO, NEGRO, NIEVE, PELIRROJO, PELLEJO, ROSADA,
                            TOSTADA, VERDE, VIOLETA)

MORENA = ("6b3a34", "a8663f", "c98a55", "e6b47a")
OSCURA = ("3d2430", "6b4034", "8f5a42", "b98058")
PALIDA = ("7c7096", "b9b3d0", "e4dff0", "fbf6ff")
TEAL = ("2f5a78", "4fa4b8", "6dc2ca", "b4ecdc")
DIABLO = ("6b2040", "b03a34", "df5235", "ff8a50")
ORCO = ("2f5040", "46803f", "68a844", "a8d05a")
LOBO = ("43293a", "6e4440", "96604e", "c08a68")
HUESO = ("8a7c94", "d4c8bc", "f2ead2", "fffbe8")
SOMBRA = ("15131d", "1f1d2b", "2b2940", "3c3a58")
AZUL = ("2b3a6e", "3f6cae", "5a9ad8", "a4d4f4")
ROJO = ("6b2040", "a8323c", "df5235", "ff8a60")
ROSA = ("a04a78", "d87898", "f8a6b2", "ffd6d2")
MENTA = ("3f8a84", "6cc4a8", "9ceac0", "dcfce4")
ACERO = ("4a5270", "8088a4", "b4bcd0", "eef2f8")
LILA = ("5a4688", "8a70bc", "b49ce0", "dccff8")
RUBIO = ("a8633a", "e0a040", "f8cc60", "fff0a8")
MOSTAZA = ("7a4a2c", "b87830", "e0a840", "f8d878")
LADRILLO = ("52333f", "8a4440", "b8604c", "e08a64")
ALGA = ("24424a", "356a5c", "56925c", "98c070")
NARANJA = ("a04028", "d8692c", "ff9440", "ffc470")
for r in (MORENA, OSCURA, PALIDA, TEAL, DIABLO, ORCO, LOBO, HUESO, SOMBRA, AZUL, ROJO, ROSA, MENTA, ACERO, LILA, RUBIO,
          MOSTAZA, LADRILLO, ALGA, NARANJA, MADERA):
    for a, b in zip(r, r[1:]):
        A.BAJA.setdefault(b, a)

dos = lambda f: [f(s) for s in (-1, 1)]


# --- Poses --------------------------------------------------------------------
JARRAS = lambda L, M: (brazo_cadera(L, 1, M), brazo_cadera(L, -1, M))
MIXTA = lambda L, M: (brazo_cadera(L, 1, M), brazo_cruz(L, -1, M))
DEDO = lambda L, M: (brazo_cruz(L, 1, M), brazo_alto(L, -1, mano_dedo, M))
PALMA = lambda L, M: (brazo_cruz(L, 1, M), brazo_alto(L, -1, mano_palma, M))


def con(pinta, dy=-10, rot=0., dx=0, brazos=CRUZA):
    """Una pose con algo en las manos. `pinta` dibuja alrededor de (0, 140)."""
    def pose(L, M):
        b = Capa(CX + dx, TORSO + dy)
        b.c.translate(0, 140)
        b.c.rotate(rot)
        b.c.translate(0, -140)
        pinta(b)
        L.pon(b, sombra=(2, 3))
        brazos(L, M)
    return pose


# --- Pelo ---------------------------------------------------------------------
def melena(R, largo=30, ancho=50, puntas=True):
    def f(a, v):
        y, w = largo, ancho
        a.forma([(-34, -44), (-w, -14), (-w - 1, y * .5), (-w + 6 + v, y, 1), (-w + 16, y - 8 * puntas), (w - 16, y - 8 * puntas), (w - 6 + v, y, 1), (w + 1, y * .5), (w, -14), (34, -44)], R[1],
                [([(-34, -10), (34, -10), (w - 14, y), (-w + 14, y)], R[0])])
    return f


def rizos(R, r=13, baja=12):
    def f(a, v):
        for k in range(13):
            t = pi * (.9 + 1.2 * k / 12)
            x, y = 44 * cos(t), 48 * sin(t) * 1.02 - 2
            y = y if y < 0 else baja * (y / 20)
            a.elipse(x, y, r, r, R[1], [([(x - r, y + 2), (x + r, y + 2), (x + r, y + r), (x - r, y + r)], R[0])], R[0])
    return f


def casquete(R):
    return lambda f: f.forma([(-42, -18, 1), (-41, -42), (-24, -59), (0, -64), (24, -59), (41, -42), (42, -18, 1), (24, -38), (0, -42), (-24, -38)], R[2],
                             [([(14, -66), (48, -50), (46, -12), (26, -36), (30, -48)], R[1]), ([(-32, -44), (-16, -55), (-4, -57), (-14, -50), (-28, -38)], R[3])], R[0], 1.1)


SIEN = [((-32, -40), (-50, -12), (-44, 14), 9, -1), ((32, -40), (50, -12), (45, 12), 9, 1)]
CORTO = SIEN + [((-22, -46), (-38, -30), (-33, -11), 10, -1), ((22, -46), (38, -32), (34, -13), 9, 1)]
LADO = SIEN + [((14, -50), (-20, -40), (-34, -6), 12, -1), ((12, -50), (0, -32), (-14, -9), 10, -1), ((12, -50), (34, -38), (34, -8), 11, 1)]
RECTO = SIEN + [((-26, -48), (-34, -30), (-30, -8), 10, -1), ((-10, -50), (-14, -30), (-12, -8), 10, -1), ((10, -50), (12, -30), (9, -8), 10, 1), ((26, -48), (34, -30), (29, -8), 10, 1)]
RAYA = [((-26, -54), (-58, -30), (-48, 18), 12, -1), ((26, -54), (58, -30), (49, 16), 12, 1), ((-2, -62), (-42, -48), (-37, -6), 14, -1), ((2, -62), (42, -48), (38, -8), 14, 1)]
PINCHO = SIEN + [((-10, -56), (-40, -50), (-38, -16), 11, -1), ((0, -58), (-16, -40), (-18, -13), 10, -1), ((4, -58), (14, -40), (6, -14), 10, 1), ((12, -56), (42, -50), (33, -12), 11, 1)]
ATRAS = [((-30, -52), (-48, -34), (-43, 4), 8, -1), ((30, -52), (48, -34), (44, 2), 8, 1)]
NADA = []


# --- Caras ------------------------------------------------------------------
def junta(*fs):
    return lambda *a: [f(*a) for f in fs]


def gafas(col=LINEA, r=12.5, cristal=None, y=9):
    def f(c):
        for s in (-1, 1):
            if cristal:
                c.elipse(s * 20, y, r, r - 1, cristal)
                c.linea([(s * 20 - 7, y - 2), (s * 20 - 1, y - 8)], "f5ffe8", 1.6)
            c.linea([(s * 20 + r * cos(t * pi / 8), y + (r - .5) * sin(t * pi / 8)) for t in range(17)], col, 1.5)
            c.linea([(s * (20 + r), y - 2), (s * 41, y - 5)], col, 1.3)
        c.linea([(-20 + r, y - 1), (0, y - 3.5), (20 - r, y - 1)], col, 1.5)
    return f


def bigote(R, an=20, y=28, rizo=3):
    def f(c):
        for s in (1, -1):
            p = espejo([(0, y, 1), (an * .4, y - 2), (an * .8, y + 1), (an, y + 4 - rizo, 1), (an * .9, y + 5), (an * .4, y + 5), (0, y + 3.4, 1)], s)
            c.forma(p, R[2], [(espejo([(0, y + 3), (an, y + 3), (an, y + 9), (0, y + 9)], s), R[1])], R[0], 1.1)
    return f


def perilla(R, sube=8, largo=52):
    """Barba corta y cerrada, con sitio para la boca."""
    def f(c):
        c.forma([(-41, sube, 1), (-35, 19), (-22, 27), (-10, 25), (0, 26.5), (10, 25), (22, 27), (35, 19), (41, sube, 1), (39, 26), (26, 42), (10, largo), (0, largo + 2), (-10, largo), (-26, 42), (-39, 26)], R[2],
                [([(14, 20), (44, 4), (44, 40), (10, largo + 6), (16, 40)], R[1]), ([(-36, 22), (-28, 29), (-24, 38), (-34, 32)], R[3])], R[0], 1.1)
        c.elipse(0, 34.5, 11, 5.4, A.PIEL[1])
    return f


def pecas(col):
    return lambda c: [c.elipse(s * x, y, 1.1, 1.1, col) for s in (-1, 1) for x, y in ((22, 20), (27, 18), (31, 21), (26, 23.5))]


def cicatriz(s=1, col="b0605a"):
    return lambda c: (c.linea(espejo([(26, 17), (34, 27)], s), col, 1.5), c.linea(espejo([(27, 24), (32, 20)], s), col, 1.3))


def parche(s=1, col=NEGRO):
    def f(c):
        c.linea(espejo([(-40, -20), (8, -8), (42, 4)], s), col[0], 2.4)
        c.forma(espejo([(8, -3, 1), (33, -3, 1), (31, 14), (20, 20), (10, 14)], s), col[1], [(espejo([(12, 0), (24, 0), (18, 8), (12, 8)], s), col[2])], LINEA)
    return f


def labios(col="c04a50"):
    return lambda c: c.linea([(-4, 37.6), (0, 38.6), (4, 37.6)], col, 1.2)


def arrugas(P):
    def f(c):
        for s in (-1, 1):
            c.linea(espejo([(36, 9), (39, 7)], s), P[1], 1.1)
            c.linea(espejo([(36, 12), (39, 13)], s), P[1], 1.1)
            c.linea(espejo([(14, 27), (16.5, 31), (16, 35)], s), P[1], 1.1)
    return f


# --- En la cabeza --------------------------------------------------------------
def gorra(R, B=None, visera=True):
    """Gorra de plato blando con visera."""
    B = B or CUERO

    def f(s):
        s.forma([(-43, -32, 1), (-54, -52), (-44, -74), (-14, -85), (20, -84), (48, -72), (56, -50), (43, -32, 1)], R[2],
                [([(18, -90), (62, -74), (60, -28), (26, -30), (40, -54)], R[1]), ([(-44, -56), (-34, -71), (-12, -79), (-22, -68), (-36, -52)], R[3])])
        s.linea([(4, -84), (8, -66), (6, -46)], R[1], 1.3)
        s.elipse(2, -85, 4, 2.6, R[1], (), LINEA)
        s.forma([(-44, -40), (0, -49), (44, -40), (44, -29), (0, -38), (-44, -29)], B[2], [([(10, -52), (48, -46), (48, -26), (14, -34)], B[1])], LINEA)
        if visera:
            s.forma([(-38, -31, 1), (0, -39), (38, -31, 1), (46, -22), (24, -25), (0, -27), (-24, -25), (-46, -22)], B[1], [([(-30, -32), (0, -37), (10, -36), (-20, -30)], B[3])], LINEA)
    return f


def boina(R, lado=1):
    def f(s):
        g = lambda p: espejo(p, lado)
        s.forma(g([(-43, -32, 1), (-50, -50), (-38, -68), (-8, -78), (30, -76), (60, -62), (66, -44), (54, -34), (43, -31, 1), (0, -44)]), R[2],
                [(g([(20, -82), (72, -64), (68, -30), (40, -30), (50, -50)]), R[1]), (g([(-40, -52), (-28, -66), (-6, -72), (-16, -62), (-32, -48)]), R[3])])
        s.forma(g([(-44, -37), (0, -48), (44, -37), (43, -29), (0, -40), (-43, -29)]), R[0], (), LINEA)
        s.linea(g([(8, -77), (10, -84)]), R[0], 2.6)
    return f


def capucha(R, punta=0, borde=None):
    """El aro que enmarca la cara; lo de detrás lo pone capucha_detras."""
    def f(s):
        y = -74 - punta
        s.forma([(-38, 46, 1), (-54, 20), (-57, -14), (-46, -50), (-20, -72), (4, y, 1 if punta else 0), (26, -70), (48, -48), (57, -14), (54, 20), (38, 46, 1), (40, 26), (43, 2), (38, -22), (20, -38), (0, -43), (-20, -38), (-38, -22), (-43, 2), (-40, 26)], R[2],
                [([(10, -90), (62, -60), (64, 50), (36, 48), (50, 10), (42, -30), (24, -52)], R[1]), ([(-50, -18), (-40, -46), (-18, -65), (-24, -54), (-40, -32), (-46, -8)], R[3]),
                 ([(-41, 30), (-45, 2), (-40, -24), (-21, -41), (0, -46), (21, -41), (40, -24), (45, 2), (41, 30), (38, 30), (38, -18), (0, -38), (-38, -18), (-38, 30)], (borde or R)[2 if borde else 0])])
    return f


def capucha_detras(R):
    return lambda a, v: a.forma([(-40, -50), (-54, -10), (-52, 30), (-60, 60), (60, 60), (52, 30), (54, -10), (40, -50)], R[0])


def yelmo(R, pluma=None, abierto=True):
    """Casco de caballero con la visera subida."""
    def f(s):
        if pluma:
            s.forma([(-4, -78, 1), (-10, -98), (2, -116), (26, -122), (52, -108), (62, -84), (58, -62, 1), (46, -80), (28, -90), (10, -86), (4, -76, 1)], pluma[2],
                    [([(14, -96), (44, -90), (64, -60), (70, -90), (50, -98)], pluma[1]), ([(0, -100), (10, -112), (28, -116), (16, -106)], pluma[3])])
        s.forma([(-38, 34, 1), (-50, 12), (-51, -20), (-42, -54), (-20, -74), (0, -79), (20, -74), (42, -54), (51, -20), (50, 12), (38, 34, 1), (41, 14), (42, -8), (36, -24), (0, -32), (-36, -24), (-42, -8), (-41, 14)], R[2],
                [([(12, -84), (58, -56), (58, 40), (36, 36), (46, 0), (40, -34), (22, -56)], R[1]), ([(-42, -28), (-32, -54), (-16, -67), (-20, -56), (-34, -34), (-38, -14)], R[3])])
        s.forma([(-47, -34), (-26, -50), (0, -55), (26, -50), (47, -34), (46, -20), (26, -32), (0, -37), (-26, -32), (-46, -20)], R[2], [([(8, -58), (52, -44), (52, -14), (10, -32)], R[1]), ([(-40, -34), (-22, -46), (-22, -43), (-40, -29)], R[3])], LINEA)
        for x in (-30, -15, 0, 15, 30):
            s.linea([(x, -46 + abs(x) * .28), (x, -40 + abs(x) * .28)], R[0], 1.6)
        for k in (-1, 1):
            s.elipse(k * 47, -14, 4.6, 4.6, ORO[2], [([(k * 47, -18), (k * 47 + 6, -18), (k * 47 + 6, -8), (k * 47, -8)], ORO[1])], LINEA)
    return f


def corona(M=ORO, gema="a02b63", alto=26, y=-34, puntas=5, fondo=None):
    def f(s):
        p = [(-36, y, 1)]
        for i in range(puntas):
            x = -38 + 76 * i / (puntas - 1)
            p += [(x * 1.08, y - alto - 6 * (1 - abs(x) / 38), 1)]
            if i < puntas - 1:
                p += [(x + 38 / (puntas - 1), y - alto * .5 - 5, 1)]
        p += [(36, y, 1), (18, y - 7), (0, y - 9), (-18, y - 7)]
        if fondo:
            s.forma([(-34, y - 8, 1), (-30, y - alto - 2), (0, y - alto - 12), (30, y - alto - 2), (34, y - 8, 1)], fondo[1], [([(-20, y - 20), (-10, y - alto - 6), (4, y - alto - 8), (-6, y - 20)], fondo[2])], LINEA)
        s.forma(p, M[2], [([(10, y - alto - 20), (60, y - alto - 20), (60, y + 10), (16, y + 10)], M[1]), ([(-36, y - 4), (-34, y - alto * .7), (-28, y - 14), (-26, y - 4)], M[3])], LINEA)
        for i in range(puntas):
            x = -38 + 76 * i / (puntas - 1)
            s.elipse(x * 1.08, y - alto - 7 - 6 * (1 - abs(x) / 38), 3, 3, M[3], (), LINEA)
        for x, k in ((-22, 0), (0, 1), (22, 0)):
            s.elipse(x, y - 13 + abs(x) * .16, 3.4 + k, 4 + k, gema if k else "4fa4b8", (), M[0])
    return f


def diadema(M=ORO, gema="df5235", y=-28):
    def f(s):
        s.linea([(-40, y + 4), (-20, y - 4), (0, y - 1), (20, y - 4), (40, y + 4)], M[1], 2.8)
        s.linea([(-40, y + 3), (-20, y - 5), (0, y - 2)], M[3], 1.2)
        s.forma([(-9, y - 2, 1), (-5, y - 13), (0, y - 20, 1), (5, y - 13), (9, y - 2, 1), (0, y + 3)], M[2], [([(0, y - 22), (12, y - 10), (8, y + 4), (0, y + 4)], M[1])], LINEA)
        s.elipse(0, y - 6, 3.2, 4.4, gema, (), M[0])
    return f


def cuernos(R=CUERNO, x=24, alto=34, abre=14):
    def f(s):
        for k in (-1, 1):
            g = lambda p: espejo(p, k)
            s.forma(g([(x - 7, -46, 1), (x - 2, -62), (x + abre * .4, -56 - alto * .6), (x + abre, -50 - alto, 1), (x + abre + 4, -58), (x + 9, -42, 1)]), R[2], [(g([(x + 3, -44), (x + abre, -52 - alto), (x + abre + 8, -50), (x + 12, -40)]), R[0])], LINEA)
            s.linea(g([(x - 4, -54), (x + 9, -50)]), R[0], 1.4)
            s.linea(g([(x - 2, -63), (x + 11, -59)]), R[0], 1.4)
    return f


def sombrero_ala(R, B, ala=72, copa=34, hunde=True):
    """Fieltro: copa baja con cinta y ala recta."""
    def f(s):
        t = -44 - copa
        s.forma([(-38, -42, 1), (-36, t + 12), (-22, t), (0, t + (5 if hunde else -4)), (22, t), (36, t + 12), (38, -42, 1)], R[2], [([(12, t - 8), (46, t), (46, -38), (20, -38)], R[1]), ([(-30, t + 14), (-20, t + 5), (-10, t + 6), (-22, t + 20)], R[3])])
        s.forma([(-38, -52), (0, -59), (38, -52), (40, -41), (0, -47), (-40, -41)], B[2], [([(10, -62), (44, -58), (44, -36), (14, -44)], B[1])], LINEA)
        s.forma([(-ala, -33), (-ala * .6, -45), (0, -49), (ala * .6, -45), (ala, -33), (ala * .58, -30), (0, -34), (-ala * .58, -30)], R[2],
                [([(14, -54), (ala + 4, -46), (ala + 4, -24), (30, -28)], R[1]), ([(-ala, -30), (-40, -35), (0, -38.5), (40, -35), (ala, -30), (ala * .6, -24), (0, -28), (-ala * .6, -24)], R[0]), ([(-ala + 14, -37), (-38, -43), (-12, -45), (-36, -40)], R[3])])
    return f


# --- El cuerpo ------------------------------------------------------------------
def tronco(t, R, a=0, pico=104, hombro=0):
    """La prenda de arriba; `a` ensancha, `pico` es lo que baja el escote."""
    w = lambda x: x + a
    t.forma([(-24, 62), (-w(45) - hombro, 71), (-w(54) - hombro, 91), (-w(46), 124), (-w(42), 152), (-w(47), 194, 1), (w(47), 194, 1), (w(42), 152), (w(46), 124), (w(54) + hombro, 91), (w(45) + hombro, 71), (24, 62), (12, pico - 20), (0, pico, 1), (-12, pico - 20)], R[2],
            [([(16, 66), (64 + a, 70), (62 + a, 196), (20, 196), (28, 120)], R[1]), ([(-w(43), 80), (-w(33), 76), (-w(27), 100), (-w(35), 118), (-w(43), 104)], R[3])])


def ropa(R, cuello="camisa", C=CREMA, a=0, pico=104, peto=None, ancho_peto=12, cinto=CUERO, botones=None, capa=None, extra=None, solapa=None, flaco=0):
    """Cuello + prenda + lo que lleve: peto (franja del medio), solapas, botones, cinto, capa y cuello."""
    def f(L):
        P = A.PIEL
        if capa:
            k = Capa(CX, TORSO)
            k.forma([(-26, 56), (-52 - a, 68), (-70 - a, 110), (-76 - a, 160), (-80 - a, 196, 1), (80 + a, 196, 1), (76 + a, 160), (70 + a, 110), (52 + a, 68), (26, 56)], capa[1], [([(0, 50), (90 + a, 50), (90 + a, 200), (10, 200)], capa[0])])
            L.pon(k)
        n = Capa(CX, TORSO)
        g = 13 + a * .3
        n.forma([(-g, 30, 1), (g, 30, 1), (g + 1, 62), (26, 74), (0, pico), (-26, 74), (-g - 1, 62)], P[2], [([(-g - 1, 34), (0, 52), (g + 3, 46), (g + 3, 30), (-g - 3, 30)], P[1]), ([(7, 40), (g + 6, 40), (26, 76), (3, pico - 4)], P[1])])
        L.pon(n)
        t = Capa(CX, TORSO)
        tronco(t, R, a - flaco, pico)
        if peto:
            q = ancho_peto
            t.forma([(-22, 64, 1), (-10, pico - 18), (0, pico - 1, 1), (10, pico - 18), (22, 64, 1), (q + 8, 100), (q, 130), (q + 2, 196, 1), (-q - 2, 196, 1), (-q, 130), (-q - 8, 100)], peto[2], [([(3, 90), (30, 60), (q + 12, 100), (q + 5, 198), (4, 198)], peto[1])], LINEA)
        if solapa:
            for s in (-1, 1):
                h = lambda p: espejo(p, s)
                t.forma(h([(20, 60, 1), (34, 64, 1), (38, 90, 1), (30, 94, 1), (32, 104, 1), (4, 148, 1), (1, pico, 1), (12, 84)]), solapa[2 if s < 0 else 1], [(h([(26, 62), (38, 66), (40, 92), (6, 150), (20, 108)]), solapa[1 if s < 0 else 0])], LINEA)
        if botones:
            for i in range(3):
                t.elipse(0, pico + 14 + i * 14, 2.8, 2.8, botones, (), LINEA)
        if extra:
            extra(t)
        if cinto:
            w = 43 + a - flaco
            t.forma([(-w, 162, 1), (0, 167), (w, 162, 1), (w + 1, 175, 1), (0, 180), (-w - 1, 175, 1)], cinto[2], [([(10, 158), (w + 8, 158), (w + 8, 184), (10, 184)], cinto[1])], LINEA)
        L.pon(t)
        if cuello:
            c = Capa(CX, TORSO)
            CUELLOS[cuello](c, C)
            L.pon(c, sombra=(1, 3))
    return f


def _camisa(c, C):
    for s in (-1, 1):
        h = lambda p: espejo(p, s)
        c.forma(h([(3, 94, 1), (14, 78), (22, 60), (35, 67), (40, 83), (25, 95, 1), (15, 91)]), C[3], [(h([(3, 97), (16, 87), (28, 91), (41, 80), (42, 92), (24, 104)]), C[1 if s > 0 else 2])], LINEA)


def _alto(c, C):
    for s in (-1, 1):
        h = lambda p: espejo(p, s)
        c.forma(h([(0, 104, 1), (13, 82), (15, 58), (24, 43, 1), (40, 56), (46, 78), (24, 92)]), C[2 if s < 0 else 1], [(h([(16, 60), (24, 45), (28, 58), (20, 82), (2, 104), (12, 84)]), C[0])], LINEA)


def _panuelo(c, C):
    c.forma([(-27, 64), (-14, 74), (0, 78), (14, 74), (27, 64), (30, 74), (14, 88), (0, 106, 1), (-14, 88), (-30, 74)], C[2], [([(4, 74), (34, 60), (32, 80), (0, 108), (6, 88)], C[1]), ([(-26, 68), (-14, 77), (-14, 80), (-27, 73)], C[3])], LINEA)


def _bufanda(c, C):
    c.forma([(-32, 60), (-16, 70), (0, 73), (16, 70), (32, 60), (38, 74), (24, 88), (0, 94), (-24, 88), (-38, 74)], C[2], [([(6, 68), (40, 56), (40, 82), (4, 98)], C[1]), ([(-32, 66), (-16, 75), (-16, 79), (-34, 72)], C[3])], LINEA)
    c.forma([(-26, 82, 1), (-9, 87, 1), (-10, 130, 1), (-27, 128, 1)], C[2], [([(-17, 84), (-7, 84), (-8, 132), (-17, 132)], C[1])], LINEA)
    for x in (-24, -19, -14):
        c.linea([(x, 128), (x, 135)], C[1], 1.8)


def _golilla(c, C):
    for i in range(9):
        t = pi * (i + .5) / 9
        x, y = -34 * cos(t), 64 + 20 * sin(t)
        c.elipse(x, y, 8, 8, C[3], [([(x - 2, y), (x + 9, y), (x + 9, y + 9), (x - 9, y + 9)], C[2])], C[1])


def _lazo(c, C):
    _camisa(c, BLANCO)
    for s in (-1, 1):
        h = lambda p: espejo(p, s)
        c.forma(h([(0, 90), (10, 82), (20, 81), (21, 92), (17, 99), (8, 96)]), C[2], [(h([(4, 92), (22, 91), (18, 102), (6, 100)]), C[1])], LINEA)
    c.elipse(0, 91, 4.6, 5, C[3], (), LINEA)


def _corbata(c, C):
    _camisa(c, BLANCO)
    c.forma([(-5, 92, 1), (5, 92, 1), (4, 100, 1), (10, 146, 1), (0, 156, 1), (-10, 146, 1), (-4, 100, 1)], C[2], [([(1, 90), (12, 90), (12, 158), (2, 158)], C[1])], LINEA)


def _armino(c, C):
    c.forma([(-26, 58), (-48, 66), (-58, 86), (-40, 98), (-18, 104), (0, 112, 1), (18, 104), (40, 98), (58, 86), (48, 66), (26, 58), (12, 82), (0, 92, 1), (-12, 82)], BLANCO[3], [([(14, 76), (60, 66), (62, 92), (0, 116), (4, 100)], BLANCO[2])], LINEA)
    for x, y in ((-44, 78), (-30, 90), (-26, 76), (-12, 98), (12, 100), (28, 78), (32, 92), (46, 80)):
        c.linea([(x, y), (x, y + 4)], LINEA, 2.2)


CUELLOS = dict(camisa=_camisa, alto=_alto, panuelo=_panuelo, bufanda=_bufanda, golilla=_golilla, lazo=_lazo, corbata=_corbata, armino=_armino)


def coraza(R, B=None, capa=None, emblema=None):
    """Peto de armadura, con banda de tela o emblema."""
    def f(L):
        ropa(R, cuello=None, a=3, pico=78, cinto=CUERO, capa=capa)(L)
        t = Capa(CX, TORSO)
        t.forma([(-30, 66), (0, 76), (30, 66), (42, 84), (41, 120), (30, 148), (0, 160), (-30, 148), (-41, 120), (-42, 84)], R[2], [([(6, 70), (48, 64), (48, 150), (4, 162), (22, 120)], R[1]), ([(-34, 84), (-24, 78), (-18, 100), (-28, 122), (-36, 106)], R[3])])
        t.linea([(0, 78), (1, 158)], R[0], 1.4)
        t.linea([(-30, 148), (0, 158), (30, 148)], R[0], 1.4)
        if B:
            t.forma([(-44, 74, 1), (-28, 66, 1), (44, 142, 1), (32, 152, 1)], B[2], [([(-36, 78), (-30, 84), (36, 156), (30, 156)], B[1])], LINEA)
        if emblema:
            emblema(t)
        L.pon(t)
        g = Capa(CX, TORSO)   # la gola
        g.forma([(-22, 52), (0, 60), (22, 52), (32, 66), (16, 80), (0, 84), (-16, 80), (-32, 66)], R[2], [([(4, 54), (36, 48), (36, 78), (2, 88)], R[1]), ([(-22, 57), (-8, 62), (-8, 66), (-24, 62)], R[3])])
        L.pon(g, sombra=(1, 3))
    return f


def hombreras(R):
    """Van por encima de los brazos."""
    def f(L, v=0):
        t = Capa(CX, TORSO)
        for s in (-1, 1):
            h = lambda p: espejo(p, s)
            t.forma(h([(28, 66), (44, 60), (62, 70), (72, 92), (70, 104, 1), (54, 100), (38, 92)]), R[2], [(h([(36, 92), (60, 84), (74, 84), (74, 108), (40, 104)]), R[1]), (h([(38, 68), (50, 65), (60, 76), (48, 76)]), R[3])], LINEA)
            t.linea(h([(36, 84), (52, 88), (68, 92)]), R[0], 1.4)
        L.pon(t, sombra=(0, 3))
    return f


def alas(R, abre=1.):
    """Detrás de todo: se usan en `detras`, que cuelga de la cabeza."""
    def f(a, v):
        for s in (-1, 1):
            h = lambda p: [(x * s * abre, *q) for x, *q in p]
            a.forma(h([(28, 92), (52, 40), (84, 8), (112, -4, 1), (116, 24), (106, 44, 1), (110, 62), (96, 78, 1), (98, 96), (78, 104, 1), (70, 124), (40, 122)]), R[2],
                    [(h([(30, 110), (60, 70), (118, 30), (110, 70), (90, 110), (60, 128)]), R[1]), (h([(44, 64), (70, 30), (100, 6), (80, 34), (56, 76)]), R[3])], R[0])
            for p in ([(106, 44), (84, 58)], [(96, 78), (76, 84)], [(78, 104), (62, 102)]):
                a.linea(h(p), R[0], 1.3)
    return f


# --- Cabezas que no son de persona -----------------------------------------------
def ojos_luz(c, gesto, col, y=6, x=18, r=(7, 8)):
    """Dos ojos que solo son luz; cambian de forma con el gesto."""
    g, *mas = gesto.split("+")
    modo = A.GESTOS[g][0]
    if "parpadeo" in mas and modo != "feliz":
        modo = "cerrado"
    for s in (-1, 1):
        if modo == "cerrado":
            c.linea([(s * x - r[0], y), (s * x + r[0], y)], col, 2.6)
        elif modo == "feliz":
            c.linea([(s * x - r[0], y + 3), (s * x, y - 4), (s * x + r[0], y + 3)], col, 3)
        else:
            k = {"abierto": 1., "grande": 1.3, "medio": .55}[modo]
            d = {"rubor": 2, "piensa": -2}.get(g, 0) * s
            c.forma([(s * x - r[0], y + d), (s * x, y - r[1] * k), (s * x + r[0], y - d), (s * x, y + r[1] * k)], col)
            c.elipse(s * x - 1, y - r[1] * k * .3, r[0] * .36, r[1] * k * .36, "f5ffe8")


def bocas(gesto):
    g, *mas = gesto.split("+")
    bo = A.GESTOS[g][2]
    return ("sonrisa" if bo == "abierta" else "media") if "habla" in mas else bo


# --- Cosas para las manos: todas alrededor de (0, 140) ----------------------------
def caja_(col, an=52, al=34, cierre=ORO):
    def f(b):
        x, y = an / 2, 140 + al / 2
        b.forma([(-x, y - al, 1), (x, y - al, 1), (x, y, 1), (-x, y, 1)], col[2], [([(x * .3, y - al), (x + 2, y - al), (x + 2, y + 2), (x * .4, y + 2)], col[1]), ([(-x, y - al), (x, y - al), (x, y - al + 4), (-x, y - al + 4)], col[3])], LINEA)
        b.linea([(-x, y - al * .62), (x, y - al * .62)], col[0], 1.6)
        b.forma([(-5, y - al * .76, 1), (5, y - al * .76, 1), (5, y - al * .42, 1), (-5, y - al * .42, 1)], cierre[2], [([(1, 100), (8, 100), (8, 180), (1, 180)], cierre[1])], LINEA)
    return f


def hoja_(R=CREMA, an=46, al=56, rayas=6, tinta="bd6a62", dibujo=None):
    def f(b):
        x, y = an / 2, 140 - al / 2
        b.forma([(-x, y, 1), (x, y, 1), (x, y + al, 1), (-x, y + al, 1)], R[2], [([(x * .5, y - 2), (x + 2, y - 2), (x + 2, y + al + 2), (x * .7, y + al + 2)], R[1])], LINEA)
        for i in range(rayas):
            b.linea([(-x + 6, y + 8 + i * 6), (x - 6 - i % 2 * 8, y + 8 + i * 6)], tinta, 1.1)
        if dibujo:
            dibujo(b)
    return f


def frasco_(col, tapon=CUERO):
    def f(b):
        b.forma([(-7, 112, 1), (7, 112, 1), (7, 124), (20, 138), (20, 160), (12, 168), (-12, 168), (-20, 160), (-20, 138), (-7, 124)], "cfe6ea", [([(-22, 142), (22, 142), (22, 172), (-22, 172)], col[2]), ([(4, 142), (22, 142), (22, 172), (4, 172)], col[1])], LINEA)
        b.forma([(-9, 106, 1), (9, 106, 1), (8, 114, 1), (-8, 114, 1)], tapon[2], [([(2, 104), (10, 104), (10, 116), (2, 116)], tapon[1])], LINEA)
        b.linea([(-14, 142), (-13, 156)], "f5ffe8", 2)
    return f


def libreta_(R=CUERO, hoja=CREMA):
    def f(b):
        b.forma([(-24, 114, 1), (24, 114, 1), (24, 170, 1), (-24, 170, 1)], R[2], [([(14, 110), (28, 110), (28, 174), (14, 174)], R[1])], LINEA)
        b.forma([(-20, 120, 1), (20, 120, 1), (20, 166, 1), (-20, 166, 1)], hoja[2], [([(10, 118), (22, 118), (22, 168), (12, 168)], hoja[1])], LINEA)
        for i in range(5):
            b.linea([(-15, 128 + i * 6), (13 - i % 2 * 7, 128 + i * 6)], "656e97", 1.1)
        for x in (-16, -8, 0, 8, 16):
            b.linea([(x, 111), (x, 118)], "a3a7c2", 2)
    return f


def taza_(R=BLANCO, liquido="753027"):
    def f(b):
        b.linea([(18, 136), (29, 138), (28, 150), (17, 153)], R[1], 4)
        b.forma([(-20, 130, 1), (20, 130, 1), (18, 152), (10, 160), (-10, 160), (-18, 152)], R[2], [([(6, 128), (22, 128), (22, 162), (8, 162)], R[1])], LINEA)
        b.elipse(0, 130, 20, 5, liquido, (), LINEA)
        for x in (-7, 5):
            b.linea([(x, 121), (x + 3, 115), (x - 1, 108)], "dfe0e8", 1.6)
    return f


def estrella_(b, x, y, r, col=ORO):
    p = []
    for i in range(10):
        q = r if i % 2 == 0 else r * .45
        p.append((x + q * sin(i * pi / 5), y - q * cos(i * pi / 5), 1))
    b.forma(p, col[2], [([(x, y - r), (x + r, y - r), (x + r, y + r), (x, y + r)], col[1])], LINEA, 1)
