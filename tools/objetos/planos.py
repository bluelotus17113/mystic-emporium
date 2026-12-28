"""Lo que va pintado en el suelo: alfombras, losas, círculos, sendero y pétalos."""
import numpy as np

from motor import CONTORNO, RAMPA, azar

PLANOS = {}


def plano(w, h):
    def f(g):
        PLANOS[g.__name__] = (g, w, h)
        return g
    return f


class Lienzo:
    def __init__(self, w, h):
        self.y, self.x = np.mgrid[0:h, 0:w]
        self.c = np.zeros((h, w, 4), np.uint8); self.w, self.h = w, h
        self.u, self.v = np.abs(self.x - (w - 1) / 2), np.abs(self.y - (h - 1) / 2)     # simetría a cuatro
        self.d = np.minimum(np.minimum(self.x, w - 1 - self.x), np.minimum(self.y, h - 1 - self.y))

    def p(self, m, r, t, a=255):
        t = np.clip(np.round(np.broadcast_to(t, m.shape)[m]), 0, 4).astype(int)
        self.c[m, :3] = RAMPA[r][t]; self.c[m, 3] = a

    def k(self, m):
        self.c[m] = [*CONTORNO, 255]


def tejido(l, base, orla, oro="oro", flecos=True, medallon=True):
    """Alfombra: orla con cenefa, campo tramado y medallón."""
    f = 2 if flecos else 0
    x, y, w, h = l.x, l.y, l.w, l.h
    if f:
        z = ((x < f) | (x >= w - f)) & (y > 0) & (y < h - 1) & (y % 2 == 0)
        l.p(z, "crema", 2 + (x < f))
    d = np.minimum(np.minimum(x - f, w - 1 - f - x), np.minimum(y, h - 1 - y))
    l.k(d == 0); l.p(d == 1, oro, 3 - (y > h / 2) * 1); l.p((d >= 2) & (d <= 3), orla, 1 + (d == 2))
    l.p((d == 3) & ((x + y) % 4 == 0), oro, 3)
    l.p(d == 4, oro, 2)
    c = d > 4
    l.p(c, base, 2 - ((x + y) % 4 == 0) * .6 + (y < h * .3) * .5)
    r = l.u * (h / w) ** .5 + l.v
    l.p(c & (np.abs(l.u - l.v * 1.0) < .6) & (r > h * .36), base, 3)
    if medallon:
        q = h * .3
        l.p(c & (r < q), orla, 1); l.p(c & (np.abs(r - q) < .8), oro, 3); l.p(c & (r < q * .5), oro, 3); l.p(c & (r < q * .22), base, 1)
    return l


@plano(32, 24)
def throw_rug():
    return tejido(Lienzo(32, 24), "azul", "violeta")


@plano(32, 16)
def rug():
    return tejido(Lienzo(32, 16), "rojo", "azul")


@plano(48, 24)
def red_carpet():
    l = tejido(Lienzo(48, 24), "rojo", "violeta", medallon=False)
    for cx in (12, 24, 36):
        r = np.abs(l.x + .5 - cx) + np.abs(l.y + .5 - 12)
        l.p(r < 6, "oro", 2); l.p(r < 5, "violeta", 1); l.p(r < 3, "oro", 3); l.p(r < 1.6, "rojo", 3)
    return l


@plano(32, 16)
def welcome_mat():
    l = Lienzo(32, 16); d = l.d; m = (l.y > 0) & (l.y < 15)
    e = np.minimum(np.minimum(l.x, 31 - l.x), np.minimum(l.y - 1, 14 - l.y))
    l.k(m & (e == 0)); l.p(m & (e > 0), "paja", 1 + (azar(l.x, l.y, 3) > .45) + (l.y < 5) * .4); l.p(m & (e == 1), "verde", 1); l.p(m & (e == 2), "paja", 0)
    luna = ["..kkk.", ".kk...", "kk....", "kk....", ".kk...", "..kkk."]; est = ["..k..", ".kkk.", "kkkkk", ".kkk.", ".k.k."]
    for f, x0 in ((est, 5), (luna, 13), (est, 22)):
        for j, s in enumerate(f):
            for i, c in enumerate(s):
                if c == "k":
                    l.c[5 + j, x0 + i] = [*RAMPA["violeta"][0], 255]
    return l


def losa(l, r, t, junta=0):
    """Bisel de losa: canto claro arriba a la izquierda, oscuro abajo a la derecha."""
    x, y, n = l.x, l.y, 31
    l.p(l.d >= 0, r, t); l.p((x == 1) | (y == 1), r, np.asarray(t) + 1); l.p((x == n - 1) | (y == n - 1), r, np.asarray(t) - 1); l.p(l.d == 0, r, junta)
    return l


@plano(32, 32)
def checker_tile():
    l = Lienzo(32, 32); a, b = l.x % 16, l.y % 16; q = (l.x // 16 + l.y // 16) % 2 == 0
    v = np.isin((a - b + np.round(np.sin(l.y * .8)) + 32) % 16, [5]) & (azar(l.x // 5, l.y // 5, 2) > .35)
    t = ((a == 1) | (b == 1)) * 1 - ((a == 14) | (b == 14)) * 1 - v * 1
    l.p(q, "blanco", 3 + t); l.p(~q, "caldero", 2 + t + 2 * v)
    l.p((a == 0) | (b == 0) | (a == 15) | (b == 15), "caldero", 1)
    return l


@plano(32, 32)
def marble_tile():
    l = losa(Lienzo(32, 32), "blanco", 3, 1); x, y = l.x, l.y
    v = np.abs(x - y * .7 - 4 - 2 * np.sin(y * .5)) < .7
    w = np.abs(x + y * .5 - 34 - 1.6 * np.sin(y * .7)) < .6
    l.p((v | w) & (l.d > 1), "blanco", 1); l.p(np.roll(v, 1, 1) & (l.d > 1), "blanco", 2)
    r = l.u + l.v; l.p(np.abs(r - 15.5) < .8, "oro", 3)
    for cx in (0, 31):
        for cy in (0, 31):
            q = np.abs(x - cx) + np.abs(y - cy); l.p(q < 6, "violeta", 2 + (q < 3)); l.p(q == 6, "oro", 2)
    return l


@plano(32, 32)
def mosaic_tile():
    l = Lienzo(32, 32); x, y = l.x, l.y; a, b = x % 4, y % 4; i, j = x // 4, y // 4
    r = np.maximum(np.abs(i - 3.5), np.abs(j - 3.5)); s = np.abs(i - 3.5) + np.abs(j - 3.5)
    l.p(l.d >= 0, "crema", 1); m = (a < 3) & (b < 3); br = (azar(i, j, 7) > .6) * 1 + ((a == 0) & (b == 0)) * 1
    for z, c, t in ((r >= 3, "azul", 2), (r < 3, "turquesa", 2), ((s <= 3) & (r < 3), "rojo", 2), (s <= 2, "oro", 2), (s <= 1, "violeta", 3), ((r > 3) & ((i + j) % 2 == 0), "oro", 2)):
        l.p(m & z, c, t + br)
    return l


def _estrella(l, r1, r2, n, giro=0.):
    a = np.arctan2(l.y - 15.5, l.x - 15.5) + np.pi / 2 + giro; d = np.hypot(l.x - 15.5, l.y - 15.5)
    k = np.abs((a / (2 * np.pi / n)) % 1 - .5) * 2
    return d < r2 + (r1 - r2) * k ** 1.0, (a / (np.pi / n)).astype(int) % 2, d


@plano(32, 32)
def starstone_tile():
    l = losa(Lienzo(32, 32), "caldero", 2 + 0, 0)
    e, _, d = _estrella(l, 14, 5.5, 8); l.p(e, "azul", 1)
    e, c, d = _estrella(l, 13, 4.4, 4); l.p(e, "oro", 2 + (l.x + l.y < 31)); l.p(d < 3, "oro", 4)
    for x, y in ((5, 6), (25, 5), (6, 25), (26, 26), (9, 3), (3, 21)):
        l.c[y, x] = [*RAMPA["blanco"][4], 255]
    return l


@plano(32, 32)
def floor_tile():
    l = losa(Lienzo(32, 32), "violeta", 1, 0); d = np.hypot(l.x - 15.5, l.y - 15.5)
    l.p(np.abs(d - 13) < .8, "oro", 2 + (l.y < 14)); l.p(d < 12.2, "violeta", 2)
    e, _, _ = _estrella(l, 11, 4, 8); l.p(e, "oro", 2 + (l.x + l.y < 31)); l.p(d < 4.4, "violeta", 0); l.p(d < 3.4, "amatista", 2 + (l.y < 15)); l.p(d < 1.2, "amatista", 4)
    return l


def recta(l, a, b, g=.62):
    (x0, y0), (x1, y1) = a, b; dx, dy = x1 - x0, y1 - y0; n = dx * dx + dy * dy
    t = np.clip(((l.x - x0) * dx + (l.y - y0) * dy) / n, 0, 1)
    return np.hypot(l.x - x0 - t * dx, l.y - y0 - t * dy) < g


def circulo(l, r, puntas=5, salto=2, radio=14, giro=0.):
    d = np.hypot(l.x - 15.5, l.y - 15.5); m = (np.abs(d - radio) < .6) | (np.abs(d - radio + 3) < .5)
    P = [(15.5 + (radio - 3) * np.sin(2 * np.pi * i / puntas + giro), 15.5 - (radio - 3) * np.cos(2 * np.pi * i / puntas + giro)) for i in range(puntas)]
    for i in range(puntas):
        m |= recta(l, P[i], P[(i + salto) % puntas])
    return m, d


@plano(32, 32)
def chalk_circle():
    l = Lienzo(32, 32); m, d = circulo(l, 14); roto = azar(l.x, l.y, 5) > .88
    l.p(m & ~roto, "blanco", 3 + (azar(l.x // 2, l.y // 2, 1) > .5), 235); l.p(m & roto, "blanco", 2, 130)
    return l


@plano(32, 32)
def rune_circle():
    l = Lienzo(32, 32); m, d = circulo(l, 14, 6, 2)
    l.k(d < 16); l.p(d < 15, "caldero", 1); l.p((d < 15) & (d > 11.6), "caldero", 2); l.p(m & (d < 15), "cristal", 2 + (l.y < 14)); l.p(d < 2.4, "cristal", 4)
    a = np.arctan2(l.y - 15.5, l.x - 15.5); l.p((np.abs(d - 12.6) < .8) & ((a * 12 / np.pi).astype(int) % 3 == 0), "oro", 3)
    return l


@plano(32, 32)
def summon_glyph():
    l = Lienzo(32, 32); m, d = circulo(l, 14, 5, 2, giro=np.pi)
    l.k(d < 16); l.p(d < 15, "rojo", 0); l.p((d < 15) & (d > 11.6), "rojo", 1); l.p(m & (d < 15), "naranja", 2 + (l.y < 16)); l.p(d < 3.2, "fuego", 3); l.p(d < 1.4, "fuego", 4)
    return l


@plano(32, 24)
def stone_path():
    l = Lienzo(32, 24)
    for i, (cx, cy, a, b) in enumerate(((5, 5, 5, 4), (15, 4, 4.6, 3.6), (26, 5, 5.4, 4.4), (4, 15, 3.8, 4.4), (13, 13, 5, 4.2), (24, 15, 5.6, 4.4), (7, 21, 4, 2.4), (16, 20.6, 4.2, 2.8), (28.5, 21, 3, 2.4))):
        e = ((np.abs(l.x + .5 - cx) / a) ** 2.6 + (np.abs(l.y + .5 - cy) / b) ** 2.6)
        l.k(e < 1); q = ((np.abs(l.x + .5 - cx) / (a - 1)) ** 2.6 + (np.abs(l.y + .5 - cy) / (b - 1)) ** 2.6) < 1
        l.p(q, "piedra", 2 + (i % 3 == 0) * .6 + ((l.x - cx + l.y - cy) < -2) * 1 - ((l.x - cx + l.y - cy) > 3) * 1)
    v = (l.c[..., 3] == 0) & (azar(l.x, l.y, 4) > .82); l.p(v, "hoja", 2)
    return l


@plano(32, 20)
def petals():
    l = Lienzo(32, 20)
    for i in range(17):
        x, y = int(azar(i, 1, 3)[0] * 27) + 1, int(azar(i, 2, 3)[0] * 15) + 2
        for dx, dy, t in (((0, 0, 3), (1, 0, 2), (1, 1, 1)), ((0, 1, 2), (1, 0, 4), (0, 0, 3)), ((0, 0, 4), (1, 0, 3), (2, 0, 2)))[i % 3]:
            l.c[y + dy, x + dx] = [*RAMPA["rosa"][t], 255]
    return l


@plano(16, 16)
def grass_tuft():
    """Brizna suelta: verdes del prado y sin contorno negro."""
    l = Lienzo(16, 16)
    for x0, x1, h, t in ((7, 2, 6, 1), (9, 14, 6, 1), (7, 4, 9, 2), (9, 12, 9, 2), (8, 8, 11, 3), (6, 6, 5, 1), (10, 10, 5, 1)):
        for k in range(h):
            x = int(round(x0 + (x1 - x0) * (k / h) ** 1.6)); l.c[14 - k, x] = [*RAMPA["hoja"][min(4, t + (k > h * .6))], 255]
    return l
