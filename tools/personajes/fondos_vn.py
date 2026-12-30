#!/usr/bin/env python3
"""Los fondos de los episodios: 640×360 puntos, pintados por código.

    python3 tools/personajes/fondos_vn.py

Sin contorno de tinta y con poco contraste: lo que manda delante son los personajes.
"""
import pathlib
from math import cos, pi, sin

import cairo
import numpy as np
from PIL import Image

import maga_anime as A

W, H = 640, 360


class Fondo(A.Capa):
    def __init__(self, base):
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.c = cairo.Context(self.s)
        self.c.set_antialias(cairo.ANTIALIAS_NONE)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.color(base)
        self.c.paint()

    def caja(self, x, y, an, al, col):
        self.color(col)
        self.c.rectangle(x, y, an, al)
        self.c.fill()

    def poli(self, pts, col):
        self.c.move_to(*pts[0])
        for p in pts[1:]:
            self.c.line_to(*p)
        self.c.close_path()
        self.color(col)
        self.c.fill()

    def imagen(self):
        self.s.flush()
        a = np.frombuffer(self.s.get_data(), np.uint8).reshape(H, W, 4)
        return a[..., [2, 1, 0]].copy()


def cielo(f, franjas, hasta):
    """Franjas de color con el borde deshilachado, como en los atardeceres de pixel art."""
    n = len(franjas)
    y = np.linspace(0, hasta, n + 1)
    for i, col in enumerate(franjas):
        f.caja(0, y[i], W, hasta - y[i] + 1, col)
        if i:
            for x in range(0, W, 4):
                h = 3 + 3 * sin(x * .051 + i * 2) + 3 * sin(x * .13 + i)
                if (x // 4 + i) % 3:
                    f.caja(x, y[i] - h, 4, h + 1, col)


def nube(f, x, y, k, luz, base, sombra):
    for dx, dy, r in ((-34, 4, 9), (-18, -3, 14), (2, -8, 18), (22, -2, 14), (38, 4, 8)):
        f.elipse(x + dx * k, y + dy * k, r * k, r * .72 * k, base)
    for dx, dy, r in ((-20, -7, 9), (0, -13, 12), (20, -6, 8)):
        f.elipse(x + dx * k, y + dy * k, r * k, r * .55 * k, luz)
    f.caja(x - 44 * k, y + 5 * k, 90 * k, 9 * k, sombra)


def loma(f, y, alto, fase, col, luz=None):
    p = [(x, y - alto * (.5 + .32 * sin(x * .011 + fase) + .18 * sin(x * .027 + fase * 2))) for x in range(-10, W + 20, 6)]
    f.poli(p + [(W + 20, H), (-10, H)], col)
    if luz:
        for a, b in zip(p, p[1:]):
            f.linea([a, b], luz, 2)


def casa(f, x, y, an, al, muro, tejado, luz, chimenea=True):
    """Silueta de casita con el tejado a dos aguas; `y` = el suelo."""
    f.caja(x, y - al, an, al, muro[0])
    f.caja(x + an * .62, y - al, an * .38, al, muro[1])
    if chimenea:
        f.caja(x + an * .7, y - al - an * .55, an * .12, an * .4, muro[1])
    f.poli([(x - an * .14, y - al + 2), (x + an * .5, y - al - an * .62), (x + an * 1.14, y - al + 2)], tejado[0])
    f.poli([(x + an * .5, y - al - an * .62), (x + an * 1.14, y - al + 2), (x + an * .66, y - al + 2)], tejado[1])
    v = an * .17
    for dx in (.18, .62):
        f.caja(x + an * dx - 1, y - al * .72 - 1, v + 2, v * 1.3 + 2, muro[2])
        f.caja(x + an * dx, y - al * .72, v, v * 1.3, luz)
        f.caja(x + an * dx + v / 2 - .5, y - al * .72, 1, v * 1.3, muro[2])


def arbol(f, x, y, k, tonos, tronco):
    f.caja(x - 3 * k, y - 22 * k, 6 * k, 22 * k, tronco)
    for dx, dy, r in ((-13, -28, 13), (12, -29, 13), (0, -40, 16)):
        f.elipse(x + dx * k, y + dy * k, r * k, r * .9 * k, tonos[0])
    for dx, dy, r in ((-15, -32, 9), (-2, -45, 11), (9, -33, 8)):
        f.elipse(x + dx * k, y + dy * k, r * k, r * .75 * k, tonos[1])
    f.elipse(x - 5 * k, y - 49 * k, 5 * k, 3 * k, tonos[2])


# --- Tomás: el cruce del camino, con el huerto al lado -------------------------
def camino():
    f = Fondo("ffd196")
    cielo(f, ("8e6d9c", "bd7f96", "e8967f", "f8b07a", "ffcb8c", "ffe2ad"), 190)
    f.elipse(330, 158, 25, 25, "fff1c9")
    f.elipse(330, 158, 19, 19, "fffae6")
    nube(f, 118, 62, 1.1, "ffd9b8", "f3a98f", "d98c8c")
    nube(f, 505, 40, 1.4, "ffd9b8", "eda08c", "cf8590")
    nube(f, 400, 98, .6, "ffe9c9", "ffc79a", "f0a88c")
    loma(f, 200, 52, .4, "a98a94")
    loma(f, 212, 44, 2.3, "8f8a80", "c9a98a")
    M, T, Z = ("e3bd98", "c0917f", "7d5a63"), ("7a5a86", "63476f"), ("5d7f86", "4b6a75")
    for x, an, al, t in ((40, 34, 22, T), (86, 26, 18, Z), (458, 30, 20, Z), (500, 40, 26, T), (560, 28, 18, T), (596, 34, 22, Z)):
        casa(f, x, 212 + 6 * sin(x), an, al, M, t, "ffe9a8")
    loma(f, 236, 34, 4.4, "7d9160", "b3b26c")
    V = ("55794f", "7fa05a", "c3c06e")
    for x, k in ((22, 1.5), (150, .9), (432, .8), (612, 1.7)):
        arbol(f, x, 238, k, V, "6b4a4d")
    f.poli([(0, 236), (W, 230), (W, H), (0, H)], "6d8a55")
    # El camino, que viene del horizonte.
    f.forma([(330, 226, 1), (300, 246), (296, 262), (250, 290), (170, 362, 1), (470, 362, 1), (420, 300), (368, 262), (352, 246), (344, 226, 1)], "dcb184",
            [([(352, 230), (380, 266), (440, 310), (490, 362), (430, 362), (384, 300), (346, 262)], "c39572")])
    for x, y, r in ((318, 262, 4), (340, 282, 6), (288, 306, 7), (372, 324, 8), (262, 338, 8), (330, 345, 6)):
        f.elipse(x, y, r, r * .4, "eccaa0")
    # Surcos de nabos a la izquierda y valla a la derecha.
    for i in range(5):
        y0 = 258 + i * 23
        f.forma([(-10, y0 + 8), (90 - i * 6, y0 - 2), (232 - i * 27, y0 - 8 + i), (226 - i * 27, y0 + 2 + i), (90 - i * 6, y0 + 9), (-10, y0 + 19)], "8d6455", [([(-10, y0 + 14), (240, y0 - 3), (240, y0 + 24), (-10, y0 + 26)], "75504b")])
        for j in range(7 - i // 2):
            x, y, k = 6 + j * (31 + i * 1.5) + (i % 2) * 14, y0 + 6 - j * 1.6, .7 + i * .14
            if x > 214 - i * 26:
                continue
            f.elipse(x, y, 6 * k, 5 * k, "f0e3d2")
            f.elipse(x, y - 1.6 * k, 6 * k, 3 * k, "a8547c")
            for a in (-6, 0, 6):
                f.linea([(x, y - 3 * k), (x + a * k, y - 13 * k)], "8bb35c" if a < 1 else "5f8a4e", 2.4 * k)
    for i in range(6):
        x = 458 + i * 38
        y = 262 + i * 9
        f.caja(x, y - 26, 8, 36, "a87a62")
        f.caja(x + 5, y - 26, 3, 36, "85594f")
        if i < 5:
            for d in (-20, -8):
                f.poli([(x + 8, y + d), (x + 38, y + 9 + d), (x + 38, y + 14 + d), (x + 8, y + 5 + d)], "bd8d6c")
    for x, y in ((478, 318), (520, 338), (560, 326), (606, 346), (440, 348), (500, 352), (584, 350)):
        f.linea([(x, y), (x - 3, y - 9)], "a5b863", 2)
        f.linea([(x, y), (x + 4, y - 8)], "55794f", 2)
        f.elipse(x + 4, y - 11, 2.4, 2.4, ("ffe2ad", "f3a98f", "f5ffe8")[x % 3])
    return f.imagen()


# --- Laúdez: el mostrador, con la tienda a media luz ----------------------------
def tienda():
    f = Fondo("5d3b52")
    for x in range(0, W, 40):   # papel adamascado
        f.caja(x, 0, 20, 196, "56364e")
        for y in range(14, 190, 34):
            f.elipse(x + 10, y, 4, 6, "654160")
            f.elipse(x + 30, y + 17, 4, 6, "4f3149")
    # Ventana con la villa de noche.
    f.caja(258, 20, 124, 142, "6e4238")
    f.caja(264, 26, 112, 130, "3c3f6b")
    f.caja(264, 96, 112, 60, "4d5080")
    for x, y in ((276, 40), (300, 62), (328, 36), (352, 54), (366, 78), (288, 84), (340, 74)):
        f.caja(x, y, 2, 2, "dfe0e8")
    f.elipse(350, 48, 10, 10, "f8e6b8")
    f.elipse(355, 45, 9, 9, "3c3f6b")
    for x, an, al in ((266, 24, 24), (296, 30, 32), (334, 22, 20), (354, 24, 28)):
        f.caja(x, 156 - al, an, al, "2f2c52")
        f.poli([(x - 3, 157 - al), (x + an / 2, 142 - al), (x + an + 3, 157 - al)], "28254a")
        f.caja(x + an * .4, 162 - al, 5, 7, "f0c060")
    f.caja(317, 26, 6, 130, "7f4f3f")
    f.caja(264, 88, 112, 5, "7f4f3f")
    f.caja(252, 156, 136, 9, "8f5c45")
    for s in (-1, 1):   # cortinas
        x = 320 + s * 78
        f.forma([(x - 17, 10, 1), (x + 17, 10, 1), (x + 15 - s * 5, 90), (x + 18, 172, 1), (x - 18, 172, 1), (x - 15 - s * 5, 90)], "8a3358", [([(x + 4, 10), (x + 20, 10), (x + 20, 174), (x + 6, 174)], "6f2a50"), ([(x - 12, 10), (x - 7, 10), (x - 9, 174), (x - 13, 174)], "a3446a")])
    # Dos estanterías con frascos y libros.
    rng = np.random.default_rng(4)
    for x0 in (24, 454):
        f.caja(x0 - 6, 20, 174, 188, "4a2c33")
        for k in range(3):
            y = 72 + k * 56
            f.caja(x0, y - 44, 162, 44, "3a2230")
            x = x0 + 8
            while x < x0 + 148:
                t = rng.integers(0, 5)
                c = [("4f8f9e", "8fd0cf"), ("a04a6a", "e08a90"), ("6d8f4a", "b8c870"), ("7a58a8", "b69ae0"), ("c08040", "f0c078")][rng.integers(0, 5)]
                if t < 2:
                    f.elipse(x + 7, y - 9, 8, 9, c[0])
                    f.elipse(x + 4, y - 12, 3, 4, c[1])
                    f.caja(x + 4, y - 24, 6, 8, c[0])
                    f.caja(x + 3, y - 27, 8, 4, "9a6a48")
                    x += 22
                elif t < 4:
                    al = 24 + rng.integers(0, 10)
                    f.caja(x, y - al, 8, al, c[0])
                    f.caja(x, y - al + 5, 8, 2, c[1])
                    f.caja(x, y - 7, 8, 2, c[1])
                    x += 9
                else:
                    f.caja(x, y - 18, 10, 18, c[0])
                    f.caja(x - 1, y - 21, 12, 4, "c9a06a")
                    f.caja(x + 2, y - 14, 3, 9, c[1])
                    x += 17
            f.caja(x0 - 3, y, 168, 7, "80503c")
            f.caja(x0 - 3, y + 5, 168, 3, "5f3a35")
    for x in (222, 418):   # apliques encendidos
        for r, col in ((46, "6d4454"), (32, "80504f"), (20, "a06a50")):
            f.elipse(x, 66, r * .62, r * .8, col)
        f.caja(x - 2, 72, 4, 16, "b07a48")
        f.elipse(x, 72, 9, 4, "d09a58")
        f.elipse(x, 62, 5, 9, "ffcf70")
        f.elipse(x, 64, 3, 5, "fff4cc")
    # Zócalo y mostrador.
    f.caja(0, 208, W, 30, "6b4036")
    for x in range(-20, W, 64):
        f.caja(x + 6, 214, 52, 20, "7c4c3d")
    f.caja(0, 234, W, 18, "b57a50")
    f.caja(0, 234, W, 4, "d59a66")
    f.caja(0, 250, W, 5, "7f4f3f")
    f.caja(0, 255, W, H, "8f5a42")
    for x in range(-34, W, 106):
        f.caja(x + 8, 268, 90, 84, "9d6648")
        f.caja(x + 14, 274, 78, 72, "865240")
    for x, col in ((300, ("5fa8b0", "a5e0d8")), (334, ("b0506f", "ec9aa0"))):
        f.elipse(x, 224, 11, 11, col[0])
        f.elipse(x - 4, 220, 4, 5, col[1])
        f.caja(x - 4, 202, 8, 12, col[0])
        f.caja(x - 5, 198, 10, 5, "9a6a48")
    return f.imagen()


# --- Nyx: el tejado del emporio, de noche ---------------------------------------
def tejado():
    f = Fondo("242445")
    cielo(f, ("1d1d3d", "242750", "2f3566", "41477d", "5a5c93", "7a74a3"), 236)
    rng = np.random.default_rng(9)
    for i in range(130):
        x, y = rng.integers(0, W), int(rng.random() ** 1.5 * 190)
        f.caja(x, y, 2 if i % 9 == 0 else 1, 2 if i % 9 == 0 else 1, ("dfe0e8", "a3a7c2", "f8e6b8")[i % 3])
    for r, col in ((62, "31386b"), (50, "3d4579")):
        f.elipse(322, 74, r, r, col)
    f.elipse(322, 74, 36, 36, "f3ecd2")
    for x, y, r in ((312, 62, 7), (334, 80, 9), (316, 90, 5), (338, 58, 4)):
        f.elipse(x, y, r, r * .85, "dcd3bf")
    for x, y, k in ((92, 116, 1.1), (560, 92, 1.3), (430, 142, .7)):
        nube(f, x, y, k, "6f73a8", "50558c", "454a80")
    loma(f, 226, 46, 1.2, "383d6c")
    loma(f, 240, 32, 3.4, "2d3059")
    M = ("4a4a78", "3b3b66", "2a2a4d")
    x = -10
    i = 0
    while x < W:
        an = 34 + (i * 17) % 26
        casa(f, x, 262 + (i * 13) % 16, an, 26 + (i * 7) % 18, M, (("4f3a72", "40305f"), ("35567a", "2b4566"))[i % 2], "ffd37a" if i % 4 != 2 else "565a86")
        x += an + 12
        i += 1
    for x, k in ((74, .9), (236, .8), (396, .9), (548, 1.)):
        arbol(f, x, 278, k, ("263f55", "34566a", "4a7480"), "2a2a4d")
    # El tejado morado, en primer término.
    f.poli([(0, 282), (W, 282), (W, H), (0, H)], "5a3f86")
    for j in range(8):
        y = 282 + j * 11
        for x in range(-20 + (j % 2) * 11, W + 20, 22):
            t = (x * 7 + j * 31) % 5
            f.elipse(x + 11, y + 2, 11, 9, ("4b3473", "543a7e", "5f4390", "543a7e", "694c9c")[t])
            f.linea([(x + 3, y + 8), (x + 11, y + 11), (x + 19, y + 8)], "38275c", 1.2)
    f.caja(0, 274, W, 9, "7d5fae")
    f.caja(0, 274, W, 3, "a284cf")
    for x in range(20, W, 62):
        f.elipse(x, 271, 4, 5, "e0b060")
        f.elipse(x - 1, 269, 2, 2, "ffe9b0")
    # Farolillo encendido entre los dos.
    for r, col in ((40, "5c4585"), (28, "7a5a86"), (17, "a87a80")):
        f.elipse(320, 262, r, r * .8, col)
    f.caja(311, 246, 18, 28, "4a3040")
    f.caja(314, 250, 12, 20, "ffcf70")
    f.elipse(320, 262, 4, 6, "fff6d6")
    f.poli([(308, 247), (320, 236), (332, 247)], "5f3a45")
    f.caja(308, 273, 24, 4, "5f3a45")
    return f.imagen()


def main():
    sale = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/ui/episodios"
    sale.mkdir(exist_ok=True)
    for hace in (camino, tienda, tejado):
        Image.fromarray(hace()).save(sale / f"{hace.__name__}.png", optimize=True)


if __name__ == "__main__":
    main()
