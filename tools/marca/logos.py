#!/usr/bin/env python3
"""Propuestas de logo de Mystic Emporium.   python3 tools/marca/logos.py DESTINO

Mismo contrato que el juego: contorno cerrado, luz arriba a la izquierda, sin difuminados.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

from letras import CUENTO, SERIF, texto

K = "2b1b35"
ORO = ["fff0b8", "f6c26a", "c98a3c"]
VIO = ["a88cff", "7650cc", "4b3190"]
NOCHE = ["5a4a9c", "3c2f74", "2a2054"]
AZUL = ["7f9cf0", "4b62c4", "33408c"]
CREMA = ["fff8e4", "f2dcb4", "cda982"]
TEJA = ["9a6ae0", "6c42b4", "472a80"]
MAG = ["f08ab0", "d1477a", "8c2a5c"]
HIERRO = ["6e6490", "453a66", "2f2548"]


def h(c, a=255):
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)] + [a]


class L:
    """Lienzo: las máscaras se calculan a 8× y se quedan con la mayoría."""
    Q = 8

    def __init__(s, w, al):
        s.w, s.h = w, al
        s.a = np.zeros((al, w, 4), np.uint8)
        q = (np.arange(al * s.Q) + .5) / s.Q; p = (np.arange(w * s.Q) + .5) / s.Q
        s.Y, s.X = np.meshgrid(q, p, indexing="ij")

    def b(s, m):
        return m.reshape(s.h, s.Q, s.w, s.Q).mean((1, 3)) >= .5

    def elip(s, x, y, rx, ry=None):
        return s.b(((s.X - x) / rx) ** 2 + ((s.Y - y) / (ry or rx)) ** 2 <= 1)

    def caja(s, x0, y0, x1, y1):
        m = np.zeros((s.h, s.w), bool); m[y0:y1, x0:x1] = True; return m

    def poli(s, *pts):
        m = np.zeros_like(s.X, bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 != y1:
                c = (y0 > s.Y) != (y1 > s.Y)
                m ^= c & (s.X < (x1 - x0) * (s.Y - y0) / (y1 - y0) + x0)
        return s.b(m)

    def pon(s, m, c, a=255):
        s.a[m] = h(c, a)

    def vol(s, m, r, lado=.72, alto=.28, c1=.34, c2=.68):
        """Tres tonos planos según lo lejos que quede de la luz."""
        ys, xs = np.nonzero(m)
        x = (xs - xs.min()) / max(1, np.ptp(xs)); y = (ys - ys.min()) / max(1, np.ptp(ys))
        t = x * lado + y * alto
        for k, sel in enumerate((t < c1, (t >= c1) & (t < c2), t >= c2)):
            s.a[ys[sel], xs[sel]] = h(r[k])

    def luna(s, x, y, r, dx, dy, r2):
        return s.b(((s.X - x) ** 2 + (s.Y - y) ** 2 <= r * r) & ((s.X - x - dx) ** 2 + (s.Y - y - dy) ** 2 > r2 * r2))

    def estrella(s, x, y, r, c="fff0b8", c2=None):
        """Destello de cuatro puntas, centrado en un punto."""
        for d in range(-r, r + 1):
            n = max(0, (r - abs(d)) // 3)
            for e in range(-n, n + 1):
                for i, j in ((x + d, y + e), (x + e, y + d)):
                    if 0 <= i < s.w and 0 <= j < s.h: s.a[j, i] = h(c if abs(d) + abs(e) <= r // 2 or not c2 else c2)

    def contorno(s, c=K, esq=False):
        s.a = contorno(s.a, c, esq, 0)


def borde(m, esq=False):
    p = np.pad(m, 1); o = p.copy()
    o[1:] |= p[:-1]; o[:-1] |= p[1:]; o[:, 1:] |= p[:, :-1]; o[:, :-1] |= p[:, 1:]
    if esq:
        o[1:, 1:] |= p[:-1, :-1]; o[:-1, :-1] |= p[1:, 1:]; o[1:, :-1] |= p[:-1, 1:]; o[:-1, 1:] |= p[1:, :-1]
    return o


def contorno(a, c=K, esq=False, crece=1):
    m = a[..., 3] > 0; o = borde(m, esq)
    b = np.zeros((*o.shape, 4), np.uint8); b[o] = h(c)
    i = b[1:-1, 1:-1]; i[m] = a[m]
    return b if crece else i


def pega(f, a, x, y):
    al, w = a.shape[:2]; m = a[..., 3] > 0; f[y:y + al, x:x + w][m] = a[m]


# ── símbolos (48×48) ─────────────────────────────────────────────────────

def caldero():
    s = L(48, 48)
    for x in (12, 32):
        s.vol(s.poli((x, 38), (x + 5, 38), (x + 4, 46), (x + 1, 46)), HIERRO)
    c = s.elip(24, 31, 17, 13.4) & s.caja(0, 22, 48, 48)
    s.vol(c, VIO, .55, .45, .30, .66)
    s.pon(s.elip(13.5, 30, 1.6, 3.6), "d8c8ff")
    s.pon(s.caja(7, 22, 41, 23) & c, K)
    # la luna se está cociendo: medio cuerpo dentro
    lu = s.luna(22.5, 8.9, 8.3, 4, -2.6, 7) & s.caja(0, 0, 48, 19)
    s.vol(lu, ORO, .5, .5, .36, .80)
    s.vol(s.caja(5, 18, 43, 22), HIERRO, 1, 0, .3, .72)
    s.pon(s.caja(8, 18, 40, 19), "a88cff"); s.pon(s.caja(10, 18, 20, 19), "e2d6ff")
    s.contorno()
    s.estrella(27, 7, 4, "fffbe8", "f6c26a"); s.estrella(41, 10, 2, "a88cff"); s.estrella(6, 9, 2, "a88cff")
    return s.a


def eme():
    """La M es la tienda: dos torres, el tejado hace la V y la puerta queda encendida debajo."""
    s = L(48, 48)
    for x in (5, 33):
        s.vol(s.caja(x, 18, x + 10, 45), CREMA, 1, 0, .25, .72)
    v = s.poli((10, 15), (17, 15), (24, 26), (31, 15), (38, 15), (38, 20), (24, 40), (10, 20)) & s.caja(14, 0, 34, 48)
    s.vol(v, VIO, .8, .2, .36, .74)
    for x in (10, 38):
        s.vol(s.poli((x, 1), (x + 8, 19), (x - 8, 19)), TEJA, 1, 0, .42, .72)
        s.pon(s.caja(x - 8, 18, x + 8, 19), K)
        vent = s.elip(x, 27, 2.1, 3.2); s.pon(s.elip(x, 27, 3.1, 4.2), K); s.pon(vent, "f6c26a")
    s.contorno()
    return s.a


def sombrero():
    s = L(48, 48)
    ala = s.elip(24, 37.5, 22.5, 6.6)
    s.vol(ala, AZUL, .6, .4, .34, .70)
    s.pon(s.elip(24, 36.2, 14.5, 3.6), "2a2054")
    copa = s.poli((10.5, 36), (14, 24), (19, 12), (26, 5), (36, 3), (41.5, 9), (40.5, 11), (35, 9.5), (32, 13), (34, 24), (37.5, 36)) | (s.elip(24, 36, 13.5, 3.4) & s.caja(0, 35, 48, 48))
    s.vol(copa, AZUL, .8, .2, .40, .68)
    cinta = s.poli((11.6, 29.5), (24, 32.2), (36, 29.5), (37.6, 35), (24, 38.6), (10.4, 35)) & copa
    s.vol(cinta, MAG, 1, 0, .25, .75)
    s.pon(s.poli((27, 9), (32, 13), (30, 15)), "33408c")
    s.contorno()
    lu = s.luna(23.5, 23, 6, 2.6, -1.8, 4.9); s.pon(borde(lu)[1:-1, 1:-1], "2a2054"); s.vol(lu, ORO, .5, .5, .4, .9)
    s.estrella(41, 15, 3, "fffbe8", "f6c26a")
    s.pon(s.caja(41, 11, 42, 12), "f6c26a")
    return s.a


def farol():
    s = L(48, 48)
    an = s.b(np.abs(np.hypot(s.X - 24, s.Y - 5.5) - 3.6) < .9); s.pon(an, "f6c26a")
    s.vol(s.poli((24, 7), (28, 9), (38, 18), (10, 18), (20, 9)), TEJA, 1, 0, .36, .70)
    s.vol(s.caja(9, 18, 39, 21), ORO, 1, 0, .25, .78)
    cr = s.poli((12, 21), (36, 21), (34, 39), (14, 39)); s.pon(cr, "3c2f74")
    s.pon(s.elip(24, 30, 9.6) & cr, "5a3f9e")
    s.vol(s.caja(12, 39, 36, 42), ORO, 1, 0, .25, .78); s.vol(s.caja(16, 42, 32, 45), TEJA, 1, 0, .3, .7)
    s.contorno()
    s.estrella(24, 30, 8, "fffbe8", "f6c26a")
    s.pon(s.poli((14, 22), (17, 22), (16.4, 36), (15.2, 36)), "a88cff")
    return s.a


def puerta(a="f6c26a", b="241c33"):
    """Dos tintas: la puerta de la tienda, en ojiva, con bisagras, pomo y la luna por ventana."""
    s = L(48, 48)
    def arco(d):
        r = 30 - d
        return s.b((np.hypot(s.X - 38, s.Y - 28) < r) & (np.hypot(s.X - 10, s.Y - 28) < r) & (s.Y <= 28)) | s.caja(8 + d, 28, 40 - d, 42)
    s.pon(arco(0), a); s.pon(arco(3), b)
    s.pon(s.caja(5, 42, 43, 44), a); s.pon(s.caja(2, 45, 46, 47), a)
    s.pon(s.luna(23.6, 21, 7.6, 3.4, -2.2, 6.1), a); s.estrella(27, 19, 2, a)
    for y in (31, 37):
        s.pon(s.caja(11, y, 21, y + 2), a); s.pon(s.caja(21, y - 1, 23, y + 3), a)
    s.pon(s.elip(32.5, 34.5, 2.2), a)
    return s.a


def villa():
    """Emblema: la luna llena detrás de los tejados."""
    s = L(112, 74)
    lu = s.elip(56, 36, 35); s.vol(lu, ["fff0b8", "f9d68c", "f0b85e"], .55, .45, .30, .80)
    for x, y, r in ((40, 22, 5), (48, 13, 2.6), (74, 26, 4), (66, 12, 2)):
        s.pon(s.elip(x, y, r), "f0c070")
    s.contorno()
    def torre(x, an, y, pico, r=TEJA, mu=NOCHE):
        t = L(112, 74)
        t.vol(t.caja(x - an, y, x + an, 74), mu, 1, 0, .25, .7)
        t.vol(t.poli((x, pico), (x + an + 4, y + 1), (x - an - 4, y + 1)), r, 1, 0, .42, .70)
        t.pon(t.elip(x, y + 8, 2.1, 3.1), "ffd98a"); t.contorno(); pega(s.a, t.a, 0, 0)
    torre(20, 8, 50, 30); torre(92, 8, 50, 30)
    torre(36, 7, 42, 18, AZUL); torre(76, 7, 42, 18, AZUL)
    torre(56, 13, 42, 12)
    return s.a


# ── rótulos ──────────────────────────────────────────────────────────────

def rotulo(t, tipo=SERIF, r=ORO, canto="5a3aa8", fondo=K, grosor=2, **kw):
    """Tres franjas de color, canto de abajo y contorno."""
    m, xs = texto(t, tipo, **kw); al, w = m.shape
    a = np.zeros((al + grosor, w, 4), np.uint8)
    for g in range(grosor, 0, -1):
        a[g:g + al][m] = h(canto)
    k = 14 if tipo is SERIF else 13
    for j in range(al):
        a[j][m[j]] = h(r[0] if j < k * .32 else r[1] if j < k * .72 else r[2])
    return (contorno(a, fondo, True) if fondo else np.pad(a, ((1, 1), (1, 1), (0, 0)))), xs


def plano(t, c, tipo=SERIF, **kw):
    m, xs = texto(t, tipo, **kw); a = np.zeros((*m.shape, 4), np.uint8); a[m] = h(c); return a, xs


def apila(*p, hueco=3, centro=True):
    w = max(x.shape[1] for x in p); al = sum(x.shape[0] for x in p) + hueco * (len(p) - 1)
    f = np.zeros((al, w, 4), np.uint8); y = 0
    for x in p:
        pega(f, x, (w - x.shape[1]) // 2 if centro else 0, y); y += x.shape[0] + hueco
    return f


def fila(*p, hueco=6):
    al = max(x.shape[0] for x in p); w = sum(x.shape[1] for x in p) + hueco * (len(p) - 1)
    f = np.zeros((al, w, 4), np.uint8); q = 0
    for x in p:
        pega(f, x, q, (al - x.shape[0]) // 2); q += x.shape[1] + hueco
    return f


def logos():
    R = lambda t, **k: rotulo(t, **k)[0]
    o = {}
    o["caldero"] = (caldero(), apila(caldero(), R("MYSTIC"), R("EMPORIUM"), hueco=2))
    # la M de la tienda abre la palabra
    resto = R("YSTIC", r=CREMA); abajo = R("EMPORIUM", r=CREMA)
    an = abajo.shape[1]; f = np.zeros((67, an, 4), np.uint8); pega(f, eme(), -0, 0); pega(f, resto, an - resto.shape[1], 29); pega(f, abajo, 0, 48)
    o["tienda"] = (eme(), f)
    my, _ = rotulo("Mystic", CUENTO, CREMA, "4b3190"); em, _ = rotulo("Emporium", CUENTO, CREMA, "4b3190")
    so = sombrero(); f = fila(so, apila(my, em, hueco=0, centro=False), hueco=5)
    o["sombrero"] = (so, f)
    o["farol"] = (farol(), fila(plano("MYSTIC", "f6c26a", tras=3)[0], farol(), plano("EMPORIUM", "f6c26a", tras=3)[0], hueco=5))
    o["puerta"] = (puerta(), apila(puerta(), plano("MYSTIC", "f6c26a", tras=4)[0], plano("EMPORIUM", "f6c26a", tras=4)[0], hueco=5))
    v = villa(); t1, t2 = R("MYSTIC"), R("EMPORIUM")
    an = 136; f = np.zeros((101, an, 4), np.uint8); pega(f, v, 12, 0)
    b = L(an, 101); b.vol(b.caja(3, 55, an - 3, 99), ["4a3a78", "3c2f66", "30254f"], 0, 1, .3, .85)
    b.pon(b.caja(5, 57, an - 5, 58), "7a669e")
    for x in (6, an - 8):
        for y in (60, 94): b.pon(b.caja(x, y, x + 2, y + 2), "f6c26a")
    b.contorno(); pega(f, b.a, 0, 0)
    pega(f, t1, (an - t1.shape[1]) // 2, 60); pega(f, t2, (an - t2.shape[1]) // 2, 78)
    o["villa"] = (v, f)
    return o


def guarda(a, ruta, z=1):
    Image.fromarray(a.repeat(z, 0).repeat(z, 1)).save(ruta, optimize=True)


if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
    for n, (s, l) in logos().items():
        guarda(s, d / f"{n}_simbolo.png", 8); guarda(l, d / f"{n}_logo.png", 8); print(n, s.shape, l.shape)
