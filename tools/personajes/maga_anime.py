#!/usr/bin/env python3
"""La maga en grande, estilo novela visual: busto anime en pixel art, por código.

    python3 tools/personajes/maga_anime.py

Escribe en godot/art/sprites/ui/maga/ el cuerpo (una fila por pose, una columna por
vaivén del pelo) y la cara (una columna por gesto; filas: quieta, hablando y las dos
con los ojos cerrados), y el retrato pequeño de la tarjeta. Los usa escena.gd.

Cada pieza se dibuja con curvas SIN suavizar, a su tamaño real en puntos, y cada
grupo (pelo, cara, sombrero...) recibe después su contorno de un punto exacto.
"""
import pathlib
from math import cos, hypot, pi, radians, sin

import cairo
import numpy as np
from PIL import Image

LINEA = "2b1b35"
AN, AL = 260, 308
CX, CY, TORSO = 130, 130, 117   # centro de los ojos y altura a la que cuelga el cuerpo

NOCHE = ("2f354f", "404973", "656e97", "a3a7c2")
VINO = ("3a2058", "6b2058", "a02b63", "df5235")
ORO = ("ab5130", "ee9e57", "f0c060", "f8e0a0")
CREMA = ("ee9e57", "ffd196", "f8e0a0", "f5ffe8")
BLANCO = ("656e97", "a3a7c2", "dfe0e8", "f5ffe8")
PIEL = ("bd6a62", "feae70", "ffd196", "ffe9c4")
CASTANO = ("52333f", "753027", "8e4d57", "bd6a62")
CUERO = ("52333f", "753027", "ab5130", "d27d2c")
BAJA = {}
for r in (NOCHE, VINO, ORO, CREMA, BLANCO, PIEL, CASTANO, CUERO):
    for a, b in zip(r, r[1:]):
        BAJA.setdefault(b, a)
BAJA["ffd196"] = "feae70"


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


class Capa:
    """Un grupo de piezas con un contorno común."""

    def __init__(self, x=0., y=0., giro=0., eje=(0, 0)):
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, AN, AL)
        self.c = c = cairo.Context(self.s)
        c.set_antialias(cairo.ANTIALIAS_NONE)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.translate(x + eje[0], y + eje[1])
        c.rotate(radians(giro))
        c.translate(-eje[0], -eje[1])

    def color(self, k):
        self.c.set_source_rgb(*(v / 255 for v in hx(k)))

    def ruta(self, pts, cierra=True):
        """Curva por los puntos; los que llevan un tercer valor son esquinas."""
        c, n = self.c, len(pts)
        P = [(p[0], p[1]) for p in pts]
        E = [len(p) > 2 for p in pts]

        def tan(i):
            if E[i] or (not cierra and i in (0, n - 1)):
                return 0, 0
            a, b = P[(i - 1) % n], P[(i + 1) % n]
            return (b[0] - a[0]) / 6, (b[1] - a[1]) / 6
        c.new_path()
        c.move_to(*P[0])
        for i in range(n if cierra else n - 1):
            j = (i + 1) % n
            t, u = tan(i), tan(j)
            c.curve_to(P[i][0] + t[0], P[i][1] + t[1], P[j][0] - u[0], P[j][1] - u[1], *P[j])
        if cierra:
            c.close_path()

    def forma(self, pts, base, dentro=(), borde=None, g=1.2):
        """Relleno; `dentro` son manchas (puntos, color) recortadas a la forma."""
        self.ruta(pts)
        self.color(base)
        self.c.fill()
        if dentro:
            self.c.save()
            self.ruta(pts)
            self.c.clip()
            for d in dentro:
                self.ruta(d[0])
                self.color(d[1])
                self.c.fill()
            self.c.restore()
        if borde:
            self.ruta(pts)
            self.color(borde)
            self.c.set_line_width(g)
            self.c.stroke()

    def linea(self, pts, col, g=1.2):
        self.ruta(pts, False)
        self.color(col)
        self.c.set_line_width(g)
        self.c.stroke()

    def elipse(self, x, y, rx, ry, col, dentro=(), borde=None):
        self.forma([(x + rx * cos(a), y + ry * sin(a)) for a in np.linspace(0, 2 * pi, 12, False)], col, dentro, borde)

    def mechon(self, a, m, b, w, R, luz=(.3, .46), raya=True, lado=1, punta=.75):
        """Un mechón de `a` a la punta `b` curvándose por `m`; sombra a un lado y brillo a media altura."""
        T = np.linspace(0, 1, 15)
        q = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * b[0],
              (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * b[1]) for t in T]
        nor = []
        for i in range(15):
            u, v = q[max(i - 1, 0)], q[min(i + 1, 14)]
            d = hypot(v[0] - u[0], v[1] - u[1]) or 1
            nor.append((-(v[1] - u[1]) / d, (v[0] - u[0]) / d))
        an = [w * (.72 + .28 * sin(pi * min(t * 1.6, 1))) * (1 - t ** 2.4) ** punta for t in T]

        def lad(k0, k1, i0=0, i1=15):
            I = [(q[i][0] + nor[i][0] * an[i] * k0, q[i][1] + nor[i][1] * an[i] * k0) for i in range(i0, i1)]
            J = [(q[i][0] + nor[i][0] * an[i] * k1, q[i][1] + nor[i][1] * an[i] * k1) for i in range(i0, i1)][::-1]
            return I + J
        d = [(lad(.35 * lado, 1.1 * lado), R[1])]
        if luz:
            i0, i1 = int(luz[0] * 14), int(luz[1] * 14) + 2
            d.append((lad(-.75 * lado, .3 * lado, i0, i1), R[3]))
        self.forma(lad(-1, 1), R[2], d, R[0] if raya else None, 1.1)

    def px(self):
        self.s.flush()
        a = np.frombuffer(self.s.get_data(), np.uint8).reshape(AL, AN, 4)
        return a[..., [2, 1, 0, 3]].copy()


def corre(m, dx, dy):
    r = np.zeros_like(m)
    r[max(dy, 0):AL + min(dy, 0), max(dx, 0):AN + min(dx, 0)] = \
        m[max(-dy, 0):AL - max(dy, 0), max(-dx, 0):AN - max(dx, 0)]
    return r


class Lienzo:
    def __init__(self):
        self.im = np.zeros((AL, AN, 4), np.uint8)

    def pon(self, capa, borde=LINEA, sombra=None):
        a = capa.px()
        m = a[..., 3] > 0
        if sombra:   # lo que esta capa oscurece debajo: baja un tono de su rampa
            s = corre(m, *sombra) & ~m
            antes = self.im.copy()
            for k, v in BAJA.items():
                self.im[s & (antes == (*hx(k), 255)).all(-1)] = (*hx(v), 255)
        b = (corre(m, 1, 0) | corre(m, -1, 0) | corre(m, 0, 1) | corre(m, 0, -1)) & ~m
        self.im[b] = (*hx(borde), 255)
        self.im[m] = a[m]


# --- La cara -------------------------------------------------------------
def espejo(pts, s):
    return [(p[0] * s, *p[1:]) for p in pts]


def mueve(pts, x, y):
    return [(p[0] + x, p[1] + y, *p[2:]) for p in pts]


def ojo(c, x, y, s, D, modo):
    f = lambda pts: mueve(espejo(pts, s), x, y)
    I = D["iris"]
    if modo == "cerrado":
        c.linea(f([(-9, 3), (-4, 7), (3, 7.5), (9, 4), (13, 1)]), LINEA, 2.4)
        return
    if modo == "feliz":
        c.forma(f([(-10, 6, 1), (-6, -2), (1, -5.5), (8, -2), (13, 5, 1), (7, 1), (1, -2), (-5, 1)]), LINEA)
        return
    alto = {"abierto": 1., "grande": 1.1, "medio": .74}[modo]
    e = lambda pts: f([(p[0], p[1] * alto + (1 - alto) * 9, *p[2:]) for p in pts])
    blanco = e([(-9.5, 2), (-7, -7), (1, -11), (9, -7), (11, 0), (8, 8), (1, 11.5), (-6, 9)])
    c.forma(blanco, "f5ffe8", [(e([(-14, -14), (14, -14), (14, -5), (0, -7), (-14, -4)]), "a3a7c2")])
    c.c.save()
    c.ruta(blanco)
    c.c.clip()
    cx, cy = x + .3 * s, y + 1 + (1 - alto) * 4
    c.elipse(cx, cy, 8, 10.8, LINEA)
    c.elipse(cx, cy + .3, 6.9, 9.7, I[1], [
        ([(cx - 9, cy - 12), (cx + 9, cy - 12), (cx + 9, cy - 2), (cx, cy + .5), (cx - 9, cy - 2)], I[0]),
        ([(cx - 6, cy + 5), (cx, cy + 7.5), (cx + 6, cy + 5), (cx + 4, cy + 11), (cx - 4, cy + 11)], I[2])])
    c.elipse(cx, cy - .5, 2.9, 4.6, LINEA)
    c.elipse(cx - 3.2, cy - 5, 2.9, 3.4, "f5ffe8")
    c.elipse(cx + 3.4, cy + 4.6, 1.5, 1.6, "f5ffe8")
    c.c.restore()
    c.forma(e([(-10.5, 2.5, 1), (-8, -7), (1, -12.8), (9.5, -9.5), (16, -5, 1), (11.8, -3.5), (12.6, 1, 1),
               (9, -5), (1, -9.6), (-6, -6)]), LINEA)
    c.linea(e([(3, 12), (7, 10), (9.5, 6.5)]), "753027", 1.1)
    c.linea(e([(-6, -13.2), (1, -15.6), (9, -13)]), "bd6a62", 1.1)


GESTOS = {   # ojos, cejas (dentro, fuera), boca, rubor. En el orden de Bocadillo.
    "normal": ("abierto", (0, 0), "sonrisa", 0),
    "alegre": ("feliz", (-2, -1), "abierta", 1),
    "sorpresa": ("grande", (-6, -2), "o", 0),
    "piensa": ("medio", (2, -1), "lado", 0),
    "orgullo": ("cerrado", (2, -2), "gato", 1),
    "rubor": ("abierto", (-4, 2), "onda", 2),
}


def boca(c, y, cual):
    if cual == "sonrisa":
        c.linea([(-6, y - 1), (-3, y + 1), (0, y + 1.6), (3, y + 1), (6, y - 1)], "753027", 1.3)
    elif cual == "abierta":
        p = [(-8.5, y - 3, 1), (0, y - 1.6), (8.5, y - 3, 1), (6, y + 4.5), (0, y + 7.6), (-6, y + 4.5)]
        c.forma(p, "6b2058", [([(-6, y + 8), (0, y + 3), (6, y + 8), (0, y + 12)], "f8a692"),
                              ([(-9, y - 5), (9, y - 5), (6, y), (-6, y)], "f5ffe8")], LINEA)
        c.forma([(3, y - 2, 1), (7, y - 2, 1), (5, y + 2.5, 1)], "f5ffe8")
    elif cual == "media":
        c.forma([(-5, y - 1.5, 1), (0, y - .6), (5, y - 1.5, 1), (3, y + 3), (0, y + 4), (-3, y + 3)], "a02b63", (), LINEA)
    elif cual == "o":
        c.elipse(0, y + 1, 3.4, 4.6, "a02b63", (), LINEA)
    elif cual == "lado":
        c.linea([(-3, y + 1), (1, y), (5, y - 1)], "753027", 1.3)
    elif cual == "gato":
        c.linea([(-7, y - 1), (-4, y + 1.6), (0, y - .5), (4, y + 1.6), (7, y - 1)], "753027", 1.3)
    elif cual == "onda":
        c.linea([(-6, y + 1), (-3, y - 1), (0, y + 1), (3, y - 1), (6, y + 1)], "753027", 1.3)


def cabeza(c, D, gesto):
    gesto, *mas = gesto.split("+")
    ojos, _, bo, rubor = GESTOS[gesto]
    if "habla" in mas:
        bo = "sonrisa" if bo == "abierta" else "media"
    if "parpadeo" in mas and ojos != "feliz":
        ojos = "cerrado"
    m = D["menton"]
    for s in (-1, 1):
        c.forma(espejo([(36, 2), (44, 0), (45, 9), (40, 17), (35, 15)], s), PIEL[2],
                [(espejo([(38, 5), (42, 4), (41, 11), (37, 13)], s), PIEL[1])], PIEL[0])
    cara = [(-40, -20), (-40, 6), (-35, 22), (-20, 37), (-6, m - 1), (0, m), (6, m - 1), (20, 37), (35, 22), (40, 6), (40, -20), (25, -48), (-25, -48)]
    c.forma(cara, PIEL[2], [([(44, -10), (37, 8), (30, 24), (16, 38), (3, m - 1), (6, m + 8), (46, 40)], PIEL[1])])
    for s in (-1, 1):
        x = s * 25
        if rubor:
            c.elipse(x, 21.5, 8, 3.4, "f8a692")
        for k in range(2 + (rubor > 1)):
            c.linea([(x - 5 + k * 5, 23), (x - 3 + k * 5, 19.5)], "bd6a62" if rubor else "f8a692", 1.1)
        modo = ("cerrado" if "parpadeo" in mas else "abierto") if D["guino"] == s and ojos == "feliz" else ojos
        ojo(c, s * 20, 6, s, D, modo)
    c.linea([(1, 22), (2.4, 24), (.4, 24.6)], PIEL[0], 1.2)
    boca(c, 33, bo)


def cejas(c, D, gesto):
    a, b = GESTOS[gesto.split("+")[0]][1]
    for s in (-1, 1):
        c.forma(mueve(espejo([(-8, a + 1, 1), (0, (a + b) / 2 - 2.8), (10, b + .6, 1), (0, (a + b) / 2 - .2)], s), s * 20, -13), LINEA)


# --- Pelo, sombrero y cuerpo ----------------------------------------------
def trenza(c, x, y, R, n=6, v=0, dx=2.2, lazo=("ab5130", "df5235", "ff8933")):
    """Trenza que cae por delante del hombro: gajos que se cruzan, del último al primero."""
    paso = 14.5
    sx = lambda i: x + dx * i + v * (i / n) ** 1.6 * 3   # el vaivén crece hacia la punta
    fx, fy = sx(n), y + paso * n
    for a, b, w in ((-5, -9, 5), (6, 8, 5), (0, 1, 6)):
        c.mechon((fx, fy - 2), (fx + a * 1.6 + v, fy + 14), (fx + b + v * 2, fy + 30), w, R, None)
    for i in range(n - 1, -1, -1):
        cx, cy = sx(i), y + paso * i
        w = 12.5 - abs(i - 1.5) * .9
        for s in (1, -1):
            yy = cy + (5 if s > 0 else 0)
            f = lambda p: mueve(espejo(p, s), cx, yy)
            c.forma(f([(-3, 14, 1), (3, 12), (w, 3), (w + 1, -5), (w * .6, -9), (0, -4), (-3, 4)]), R[2],
                    [(f([(-4, 15), (4, 13), (w + 2, 3), (w + 3, 0), (6, 5), (-4, 8)]), R[1]),
                     (f([(4, -3), (w - 1, -7), (w - .5, -2.5), (5, 1.5)]), R[3])], R[0], 1.1)
    for s in (-1, 1):
        f = lambda p: mueve(espejo(p, s), fx, fy)
        c.forma(f([(0, 0), (8, -8), (15, -7), (14, 2), (8, 6)]), lazo[1], [(f([(2, 1), (14, 2), (8, 8)]), lazo[0]), (f([(8, -6), (13, -6), (12, -3), (7, -2)]), lazo[2])], LINEA)
    c.elipse(fx, fy, 3.6, 4, lazo[2], (), LINEA)


def sombrero(c, H=NOCHE, V=VINO):
    copa = [(-43, -46, 1), (-37, -66), (-26, -88), (-8, -106), (16, -115), (40, -112), (60, -100, 1), (46, -99), (35, -94),
            (32, -86), (38, -68), (43, -46, 1)]
    c.forma(copa, H[2], [
        ([(60, -99), (42, -106), (22, -98), (17, -84), (24, -64), (27, -44), (50, -44), (50, -90)], H[1]),
        ([(60, -99), (46, -103), (33, -97), (28, -86), (34, -66), (36, -44), (50, -44), (50, -90)], H[0]),
        ([(-32, -66), (-22, -86), (-6, -101), (4, -104), (-10, -92), (-20, -76), (-26, -62)], H[3])])
    c.linea([(35, -94), (24, -92), (14, -95)], H[0], 1.3)
    c.linea([(32, -86), (22, -82), (15, -83)], H[0], 1.3)
    c.linea([(-24, -72), (-14, -69), (-6, -70)], H[1], 1.3)
    c.forma([(-43, -50), (-20, -57), (0, -59), (20, -57), (42, -50), (44, -40), (0, -46), (-44, -40)], ORO[2],
            [([(12, -62), (46, -54), (46, -38), (16, -42)], ORO[1]), ([(-36, -52), (-16, -57), (-16, -54), (-36, -49)], ORO[3])], LINEA)


def ala(c, H=NOCHE, V=VINO):
    p = [(-92, -24, 1), (-76, -38), (-50, -46), (0, -50), (50, -46), (76, -39), (92, -28, 1), (72, -26), (45, -30), (0, -33), (-45, -29), (-72, -22)]
    c.forma(p, H[2], [
        ([(20, -52), (94, -46), (94, -20), (40, -26), (52, -36)], H[1]),
        ([(-94, -20), (-72, -28), (-45, -34.5), (0, -38.5), (45, -35.5), (72, -31), (94, -31), (72, -18), (0, -25), (-72, -14)], V[2]),
        ([(30, -36.4), (45, -35.5), (72, -31), (94, -31), (72, -18), (30, -25)], V[1]),
        ([(-64, -40), (-44, -45), (-20, -47.5), (-20, -45.5), (-44, -42), (-62, -37)], H[3])])
    # Broche: una luna de oro con su piedra.
    c.elipse(24, -50, 10, 10, ORO[2], [([(14, -46), (24, -42), (35, -48), (34, -38), (16, -38)], ORO[0]), ([(15, -54), (22, -60), (27, -59), (18, -51)], ORO[3])], LINEA)
    c.elipse(24, -50, 6, 6, "ff8933", [([(17, -49), (24, -46), (32, -50), (30, -42), (18, -42)], "df5235"), ([(20, -54), (24, -55), (22, -51)], "f8e0a0")], "753027")


def flequillo(c, D, v):
    for i, (a, m, b, w, lado) in enumerate(D["mechones"]):
        k = v if i < 2 else 0   # solo se mecen los dos de fuera: los demás rozan la cara
        c.mechon(a, (m[0] + k, m[1]), (b[0] + k * 2, b[1]), w, D["pelo"], lado=lado, luz=(.4, .5))


def cuerpo(L, D):
    n = Capa(CX, TORSO)
    n.forma([(-13, 30, 1), (13, 30, 1), (14, 62), (24, 72), (0, 84), (-24, 72), (-14, 62)], PIEL[2],
            [([(-14, 34), (0, 52), (16, 46), (16, 30), (-16, 30)], PIEL[1]), ([(6, 40), (18, 40), (24, 74), (4, 80)], PIEL[1])])
    n.linea([(-14, 72), (-5, 75), (-2, 78)], PIEL[0], 1.2)
    n.linea([(14, 72), (6, 75)], PIEL[0], 1.2)
    L.pon(n)
    t = Capa(CX, TORSO)
    # Blusa crema y corpiño.
    t.forma([(-24, 62), (-44, 72), (-52, 90), (-42, 124), (-37, 150), (-42, 194, 1), (42, 194, 1), (37, 150), (42, 124), (52, 90), (44, 72), (24, 62), (10, 82), (0, 88), (-10, 82)],
            BLANCO[3], [([(14, 70), (56, 70), (52, 150), (20, 150), (26, 110)], BLANCO[2]), ([(-52, 60), (-36, 70), (-34, 92), (-44, 116), (-60, 100)], BLANCO[2])])
    for s in (-1, 1):
        t.linea(espejo([(18, 112), (20, 100), (17, 92)], s), BLANCO[1], 1.2)
        t.linea(espejo([(30, 114), (34, 104)], s), BLANCO[1], 1.2)
    t.forma([(-42, 118), (-24, 112), (-9, 117), (0, 126, 1), (9, 117), (24, 112), (42, 118), (38, 150), (43, 194, 1), (-43, 194, 1), (-38, 150)], NOCHE[1],
            [([(16, 112), (46, 112), (46, 196), (14, 196), (22, 150)], NOCHE[0]), ([(-36, 120), (-24, 116), (-22, 140), (-32, 146)], NOCHE[2])], LINEA)
    for i in range(3):
        y = 128 + i * 12
        t.linea([(-6, y), (6, y + 8)], ORO[2], 1.4)
        t.linea([(6, y), (-6, y + 8)], ORO[1], 1.4)
    # Cinturón y delantal blanco, los del muñeco.
    t.forma([(-39, 166, 1), (0, 171), (39, 166, 1), (41, 177, 1), (0, 182), (-41, 177, 1)], CUERO[2], [([(10, 160), (50, 160), (50, 190), (10, 190)], CUERO[1])], LINEA)
    t.forma([(-40, 178, 1), (0, 182), (40, 178, 1), (46, 200, 1), (-46, 200, 1)], BLANCO[3], [([(14, 176), (60, 176), (60, 205), (22, 205)], BLANCO[2]), ([(-16, 182), (-13, 182), (-15, 200), (-20, 200)], BLANCO[2])], LINEA)
    t.forma([(-7, 165, 1), (7, 165, 1), (7, 184, 1), (-7, 184, 1)], ORO[2], [([(1, 164), (9, 164), (9, 186), (1, 186)], ORO[1])], LINEA)
    t.forma([(-3, 169, 1), (3, 169, 1), (3, 180, 1), (-3, 180, 1)], CUERO[1])
    L.pon(t)


def cuello(L):
    c = Capa(CX, TORSO)
    for s in (-1, 1):
        f = lambda p: espejo(p, s)
        c.forma(f([(2, 84, 1), (12, 76), (22, 60), (34, 68), (38, 82), (22, 98, 1), (10, 92)]), BLANCO[3],
                [(f([(2, 86), (12, 86), (24, 92), (38, 80), (40, 88), (22, 104)]), BLANCO[1 if s > 0 else 2])], LINEA)
    # Lazo de vino con broche.
    for s in (-1, 1):
        f = lambda p: espejo(p, s)
        c.forma(f([(2, 90), (8, 98), (14, 122, 1), (8, 118), (3, 122, 1), (0, 100)]), VINO[1], (), LINEA)
        c.forma(f([(0, 88), (10, 80), (21, 79), (23, 90), (18, 98), (8, 95)]), VINO[2],
                [(f([(4, 90), (22, 90), (18, 101), (6, 99)]), VINO[1]), (f([(9, 84), (18, 81.5), (18, 84), (10, 87)]), "df5235")], LINEA)
    c.elipse(0, 89, 5.6, 5.8, ORO[2], [([(-5, 91), (6, 90), (4, 97), (-4, 97)], ORO[0]), ([(-3, 86), (1, 84.5), (0, 87)], ORO[3])], LINEA)
    return c


def libro(L):
    """El grimorio, abrazado."""
    b = Capa(CX, TORSO)
    b.c.rotate(radians(-6))
    b.forma([(-34, 112, 1), (32, 112, 1), (32, 200, 1), (-34, 200, 1)], VINO[2],
            [([(22, 110), (36, 110), (36, 200), (22, 200)], VINO[1]), ([(-34, 112), (-26, 112), (-26, 200), (-34, 200)], VINO[1])], LINEA)
    b.linea([(-20, 119, 1), (25, 119, 1), (25, 182, 1), (-20, 182, 1), (-20, 119, 1)], ORO[2], 1.3)
    b.elipse(3, 137, 12, 12, ORO[2], [([(4, 124), (18, 130), (16, 150), (0, 150), (8, 138)], ORO[1])], LINEA)
    b.elipse(8, 134, 9, 9.5, VINO[2])
    b.elipse(6, 136, 2, 2, ORO[3])
    L.pon(b, sombra=(2, 3))
    for s in (-1, 1):
        brazo_cruz(L, s)


def brazo_cruz(L, s, H=NOCHE):
    """Manga con el antebrazo cruzado por delante de la cintura."""
    m = Capa(CX, TORSO)
    f = lambda p: espejo(p, s)
    luz = s < 0
    m.forma(f([(38, 72), (52, 74), (64, 90), (70, 116), (76, 146), (74, 166), (62, 176), (40, 176), (22, 170, 1), (24, 152, 1), (42, 154), (52, 148), (46, 126), (38, 104), (34, 84)]), H[2],
            [(f([(34, 90), (48, 108), (56, 132), (58, 150), (44, 160), (22, 158), (22, 148), (44, 150), (40, 110)]), H[1]),
             (f([(74, 150), (66, 166), (44, 172), (22, 168), (22, 180), (80, 180)]), H[1] if luz else H[0])] +
            ([(f([(46, 78), (55, 82), (63, 100), (60, 102), (50, 88)]), H[3])] if luz else
             [(f([(60, 80), (72, 110), (80, 150), (70, 150), (62, 116)]), H[1])]))
    for q in ([(74, 152), (64, 150), (57, 144)], [(68, 164), (60, 158)], [(40, 88), (45, 98), (44, 108)]):
        m.linea(f(q), H[0], 1.3)
    m.forma(f([(27, 149), (20, 149), (17, 160), (20, 173), (28, 172), (30, 160)]), BLANCO[3], [(f([(18, 164), (30, 162), (30, 176), (18, 176)]), BLANCO[1])], LINEA)
    m.forma(f([(19, 152), (10, 150), (0, 152), (-7, 156), (-6, 161), (-4, 165), (2, 169), (10, 171), (19, 169)]), PIEL[2],
            [(f([(-8, 164), (2, 166), (20, 163), (20, 174), (-6, 172)]), PIEL[1])], LINEA)
    for y in (156.5, 161, 165.2):
        m.linea(f([(-6 + (y - 156) * .4, y), (5, y - .6)]), PIEL[0], 1.1)
    L.pon(m, sombra=(0, 3))


def brazo_cadera(L, s, H=NOCHE):
    m = Capa(CX, TORSO)
    f = lambda p: espejo(p, s)
    m.forma(f([(38, 72), (52, 74), (65, 90), (78, 116), (90, 140), (88, 152), (74, 160), (54, 168), (40, 170), (38, 156), (52, 150), (66, 141), (56, 122), (42, 104), (34, 86)]), H[2],
            [(f([(34, 90), (50, 108), (64, 128), (74, 142), (56, 156), (38, 162), (34, 150), (60, 142), (46, 116)]), H[1]),
             (f([(92, 140), (84, 152), (62, 163), (38, 168), (40, 176), (96, 166)]), H[0])])
    m.linea(f([(88, 144), (78, 143), (71, 137)]), H[0], 1.3)
    m.linea(f([(40, 88), (46, 98), (46, 106)]), H[0], 1.3)
    m.forma(f([(46, 150), (38, 152), (36, 162), (40, 173), (48, 171), (50, 160)]), BLANCO[3], [(f([(36, 163), (52, 160), (52, 176), (36, 176)]), BLANCO[1])], LINEA)
    m.forma(f([(38, 154), (30, 155), (24, 161), (23, 168), (28, 172), (39, 171)]), PIEL[2], [(f([(22, 166), (40, 164), (40, 176), (22, 176)]), PIEL[1])], LINEA)
    m.linea(f([(24, 164), (32, 163)]), PIEL[0], 1.1)
    m.linea(f([(25, 168), (32, 167.5)]), PIEL[0], 1.1)
    L.pon(m, sombra=(0, 3))


def brazo_alto(L, s, mano, H=NOCHE):
    """Codo abajo y antebrazo hacia arriba, con la manga abierta."""
    f = lambda p: espejo(p, s)
    h = Capa(CX, TORSO)
    mano(h, f)
    L.pon(h)
    m = Capa(CX, TORSO)
    m.forma(f([(38, 72), (51, 74), (60, 88), (65, 108), (69, 124), (66, 112), (62, 99, 1), (76, 91), (98, 92, 1), (97, 112), (92, 138), (84, 156), (70, 163), (56, 154), (47, 130), (38, 104), (34, 84)]), H[2],
            [(f([(34, 88), (46, 104), (56, 130), (68, 148), (86, 148), (94, 128), (100, 130), (90, 170), (54, 170), (36, 120)]), H[1]),
             (f([(46, 78), (54, 82), (60, 96), (57, 98), (49, 88)]), H[3])])
    m.linea(f([(69, 124), (71, 134), (76, 140)]), H[0], 1.4)
    m.linea(f([(62, 146), (70, 146)]), H[0], 1.3)
    m.linea(f([(40, 88), (45, 98), (44, 108)]), H[0], 1.3)
    m.forma(f([(61, 97), (76, 89.5), (99, 90), (99, 96), (78, 96), (63, 104)]), ORO[2], [(f([(80, 92), (102, 88), (102, 100), (60, 106), (62, 101)]), ORO[1])], LINEA)
    L.pon(m)


def mano_dedo(h, f):
    h.forma(f([(74, 96), (73, 82), (69, 74), (71, 63), (78, 60), (90, 61), (95, 68), (93, 80), (89, 96)]), PIEL[2],
            [(f([(86, 60), (98, 62), (96, 98), (72, 98), (74, 88), (86, 84)]), PIEL[1])], LINEA)
    h.forma(f([(71, 68), (71.5, 50), (72.5, 41), (76, 39), (79, 42), (79, 54), (79.5, 68)]), PIEL[2], [(f([(77, 38), (82, 40), (82, 70), (77.5, 70)]), PIEL[1])], LINEA)
    h.forma(f([(70, 65, 1), (80, 65, 1), (81, 74, 1), (71, 74, 1)]), PIEL[2])
    for x in (84, 89):
        h.linea(f([(x, 62), (x + .5, 70)]), PIEL[0], 1.1)
    h.forma(f([(70, 78), (74, 71), (83, 69), (88, 72), (85, 76), (78, 78), (76, 84)]), PIEL[2], [(f([(76, 76), (90, 72), (88, 80), (76, 84)]), PIEL[1])], PIEL[0])


def mano_palma(h, f):
    h.forma(f([(75, 98), (73, 86), (64, 80), (57, 73), (59, 70), (68, 73), (76, 76), (86, 75), (98, 68), (103, 66), (104, 70), (97, 79), (90, 87), (89, 98)]), PIEL[2],
            [(f([(60, 75), (74, 80), (88, 80), (106, 68), (104, 78), (92, 98), (76, 98), (76, 86)]), PIEL[1])], LINEA)
    h.linea(f([(92, 77), (99, 72)]), PIEL[0], 1.1)
    h.linea(f([(89, 80), (96, 77)]), PIEL[0], 1.1)
    # Poción flotando sobre la palma.
    x, y = 80, 48
    V = ("2f5753", "4fa4b8", "6dc2ca", "92e8c0")
    h.forma(f([(x - 5, y - 22, 1), (x + 5, y - 22, 1), (x + 4.5, y - 11), (x + 14, y - 2), (x + 15, y + 9), (x + 7, y + 17), (x - 7, y + 17), (x - 15, y + 9), (x - 14, y - 2), (x - 4.5, y - 11)]), "dfe0e8",
            [(f([(x - 18, y + 2), (x - 6, y - 1), (x + 6, y + 3), (x + 18, y), (x + 18, y + 20), (x - 18, y + 20)]), V[1]),
             (f([(x - 18, y + 9), (x - 6, y + 12), (x + 4, y + 13), (x + 18, y + 4), (x + 18, y + 22), (x - 18, y + 22)]), V[0]),
             (f([(x - 18, y + 1), (x - 6, y - 1.5), (x + 6, y + 2.5), (x + 18, y), (x + 18, y + 2), (x + 6, y + 5), (x - 6, y + 1), (x - 18, y + 4)]), V[3])], LINEA)
    h.linea(f([(x - 11, y + 6), (x - 9, y + 1), (x - 6, y - 4)]), "f5ffe8", 2)
    h.elipse(f([(x + 5, 0)])[0][0], y + 8, 1.6, 1.6, V[3])
    h.elipse(f([(x - 2, 0)])[0][0], y + 11, 1.2, 1.2, V[3])
    h.forma(f([(x - 6, y - 23, 1), (x + 6, y - 23, 1), (x + 6, y - 19, 1), (x - 6, y - 19, 1)]), ORO[2], (), LINEA)
    h.forma(f([(x - 4, y - 30, 1), (x + 4, y - 30, 1), (x + 4, y - 23, 1), (x - 4, y - 23, 1)]), "d27d2c", (), LINEA)


def destello(L, x, y, r, col="f8e0a0"):
    for i in range(-r, r + 1):
        for a, b in ((x + i, y), (x, y + i)):
            L.im[b, a] = (*hx(col), 255)
    if r > 2:
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            L.im[y + b, x + a] = (*hx(col), 255)
    L.im[y, x] = (*hx("f5ffe8"), 255)


def pose_pocion(L):
    brazo_cruz(L, 1)
    brazo_alto(L, -1, mano_palma)
    for d in ((22, 128, 4), (74, 142, 3), (30, 184, 2), (70, 120, 2)):
        destello(L, *d, "92e8c0")


def pose_dedo(L):
    brazo_cadera(L, 1)
    brazo_alto(L, -1, mano_dedo)
    for d in ((54, 140, 4), (40, 150, 2), (64, 152, 2)):
        destello(L, *d)


MECH_REVUELTO = [((-36, -42), (-66, 0), (-58, 34), 12, -1), ((36, -42), (66, 0), (60, 30), 12, 1),
                 ((-34, -42), (-54, 10), (-40, 50), 11, -1), ((34, -42), (54, 10), (40, 46), 11, 1),
                 ((-30, -46), (-50, -14), (-39, 10), 10, -1), ((31, -46), (50, -14), (39, 8), 10, 1),
                 ((-18, -50), (-36, -26), (-29, -3), 11, -1), ((20, -50), (36, -28), (27, -3), 11, 1),
                 ((-10, -50), (-8, -24), (-14, -3), 9, -1), ((12, -50), (18, -22), (9, -3), 10, 1), ((0, -50), (-10, -24), (1, 4), 8, -1)]

MAGA = dict(pelo=CASTANO, iris=("ab5130", "ff8933", "f8e0a0"), giro=-7, mechones=MECH_REVUELTO, menton=41, trenza=(46, 48), guino=-1)
POSES = (pose_dedo, libro, pose_pocion)
CARA = (84, 98, 88, 76)   # x, y, ancho y alto de lo que cambia con el gesto
RETRATO, LADO = (87, 89), 84


def pinta(gesto="normal", pose=pose_dedo, v=0, D=MAGA):
    L = Lienzo()
    giro = dict(giro=D["giro"], eje=(0, 60))
    R = D["pelo"]
    a = Capa(CX, CY, **giro)
    a.forma([(-32, -46), (-56, -18), (-60, 18), (-52 + v, 48), (-38 + v * 2, 72, 1), (-32, 56), (0, 62), (32, 56), (40 + v * 2, 72, 1), (54 + v, 46), (60, 18), (56, -18), (32, -46)], R[1],
            [([(-34, 0), (34, 0), (34, 64), (-34, 64)], R[0])])
    L.pon(a)
    cuerpo(L, D)
    L.pon(cuello(L), sombra=(1, 3))
    pose(L)
    k = Capa(CX, CY, **giro)
    cabeza(k, D, gesto)
    L.pon(k, sombra=(1, 5))
    t = Capa(CX, CY)
    trenza(t, *D["trenza"], R, 5, v)
    L.pon(t, sombra=(2, 2))
    f = Capa(CX, CY, **giro)
    flequillo(f, D, v)
    cejas(f, D, gesto)
    L.pon(f, sombra=(1, 4))
    s = Capa(CX, CY, **giro)
    sombrero(s)
    ala(s)
    L.pon(s, sombra=(0, 5))
    return L.im


def main():
    sale = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/ui"
    (sale / "maga").mkdir(exist_ok=True)
    x, y, an, al = CARA
    trozo = lambda im: im[y:y + al, x:x + an]
    cuerpos = [[pinta(pose=p, v=v) for v in (-1, 0, 1)] for p in POSES]
    caras = [[pinta(g + s) for g in GESTOS] for s in ("", "+habla", "+parpadeo", "+habla+parpadeo")]
    # La cara se pega encima de cualquier cuerpo: fuera de su recuadro no puede cambiar
    # nada con el gesto, ni dentro con la pose o el vaivén.
    for f in caras:
        for c in f:
            d = (c != cuerpos[0][1]).any(-1)
            trozo(d)[:] = False
            assert not d.any(), np.argwhere(d)[[0, -1]]
    for f in cuerpos:
        for c in f:
            assert (trozo(c) == trozo(cuerpos[0][1])).all(), "el pelo o la pose entran en la cara"
    junta = lambda filas: Image.fromarray(np.concatenate([np.concatenate(f, 1) for f in filas]))
    junta(cuerpos).save(sale / "maga/cuerpo.png", optimize=True)
    junta([[trozo(c) for c in f] for f in caras]).save(sale / "maga/cara.png", optimize=True)
    x, y = RETRATO
    junta([[c[y:y + LADO, x:x + LADO] for c in caras[0]]]).save(sale / "retrato_maga.png", optimize=True)


if __name__ == "__main__":
    main()
