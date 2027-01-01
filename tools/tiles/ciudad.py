"""La villa que rodea el emporio: pueblo de magos en vista 3/4, como la tienda.

Se dibuja a 1750×820 y se dobla (pitch 2), así el píxel mide lo mismo que en los
personajes y los interiores. La imagen (0,0) es el punto de mundo (-2600, -820).
Las casas miran al sur; se pintan de atrás hacia delante según su base.
"""

import numpy as np
from PIL import Image

from generar import RAIZ, aparejo, azar, celdas, hx, malla

W, H = 1750, 820
CASA, MUEBLE, ARBOL = 1.5, 1.35, 1.35   # para que puertas y casas midan como las del emporio y su gente
TIENDA = (362, 300, 1390, 520)          # hueco del local, en píxeles de esta imagen
CALLE = 46                              # ancho de la calle que lo rodea
CONTORNO = hx("2b1b35")[0]
SPR = RAIZ / "godot/art/sprites/environment"

TEJADOS = ["3a2058 54307c 6e3aa0 8e5cc8 b48ae8", "234a55 2f6f7e 4098aa 62bcc4 9ee4d8",
           "4a1c48 73265a a02b63 c8507c ec8aa0", "2a2f4f 3b4470 525f94 7482b4 a3b0d8",
           "24483f 2f6650 468a58 74b060 b4d478", "6a2f2c 93412e bb5a38 de8048 f6b070"]
MUROS = ["a8876c cdb08c ead2a6 f6e4c0", "8f8aa8 b3aec6 d3cfde ecebf0", "a87468 cf9a84 ecbfa0 f8dabc"]
SILLAR = "4d5070 656a8e 8288aa a3a7c2 c6c9da"
VIGA = hx("4b2f33 753027 9a5038")
LUZ = hx("d9783a ffb84e ffe08a fff6cf")
MAGIA = hx("2f7f9e 6dc2ca 92e8c0 f5ffe8")


class Pieza:
    """Lienzo pequeño con transparencia. `base` = fila que pisa el suelo.

    Con `k` se dibuja más grande SIN estirar píxeles: las formas usan x, y (en medida de
    diseño) y crecen; tejas, sillares y grano usan i, j (píxeles de verdad) y no cambian."""

    def __init__(self, w, h, k=1):
        self.k = k
        self.w, self.h = w, h = int(np.ceil(w * k)), int(np.ceil(h * k))
        self.c = np.zeros((h, w, 3), np.uint8)
        self.a = np.zeros((h, w), bool)
        self.i, self.j = malla(w, h)
        self.x, self.y = (self.i, self.j) if k == 1 else (self.i / k, self.j / k)
        self.humo = []                                            # bocas de chimenea

    def pon(self, m, color):
        self.c[m] = color[m] if getattr(color, "ndim", 1) == 3 else color
        self.a |= m

    def rampa(self, m, t, r):
        r = hx(r) if isinstance(r, str) else r
        self.pon(m, r[np.clip(np.round(t), 0, len(r) - 1).astype(int)])

    def caja(self, x0, y0, x1, y1):
        return (self.x >= x0) & (self.x < x1) & (self.y >= y0) & (self.y < y1)

    def oval(self, cx, cy, rx, ry):
        return ((self.x + .5 - cx) / rx) ** 2 + ((self.y + .5 - cy) / ry) ** 2 <= 1

    def linea(self, m):
        """Contorno interior de una zona: separa volúmenes de la misma pieza."""
        q = np.pad(m, 1)
        borde = m & ~(q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:])
        self.pon(borde, CONTORNO)

    def cierra(self):
        q = np.pad(self.a, 1)
        fuera = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~self.a
        self.pon(fuera, CONTORNO)
        return self


def tejas(x, y, s):
    """Escamas en hiladas: labio oscuro abajo, brillo arriba y tono por teja."""
    f = y // 5
    u, v = (x + (f % 2) * 4) % 8, y % 5
    t = 2 + (azar((x + (f % 2) * 4) // 8, f, s) - .5) * 1.3
    t = np.round(t) + (v == 0) * ((u > 1) & (u < 6))
    t = np.where((v == 4) | ((v == 3) & ((u == 0) | (u == 7))), 0, t)
    return t


def sillares(x, y, s, w=12, h=7):
    f = y // h
    u, v = (x + (f % 2) * (w // 2)) % w, y % h
    t = 2 + np.round((azar((x + (f % 2) * (w // 2)) // w, f, s) - .5) * 1.8)
    return np.where((u == w - 1) | (v == h - 1), 0, t + (v == 0))


def ventana(p, cx, y0, w=9, h=12, redonda=False, jardinera=False, magia=False):
    luz = MAGIA if magia else LUZ
    if redonda:
        marco, hueco = p.oval(cx, y0 + h / 2, w / 2 + 1.5, w / 2 + 1.5), p.oval(cx, y0 + h / 2, w / 2, w / 2)
    else:
        r = w / 2
        arco = lambda e: (p.oval(cx, y0 + r, r + e, r + e) | p.caja(cx - r - e, y0 + r, cx + r + e, y0 + h + e))
        marco, hueco = arco(1.5), arco(0)
    p.pon(marco, VIGA[0])
    t = 1 + (p.y < y0 + h * .75) + ((p.x - cx) + (p.y - y0 - h * .4) < 0)
    p.rampa(hueco, t, luz)
    p.pon(hueco & ((np.floor(p.x) == int(cx)) | (np.floor(p.y) == int(y0 + h * .55))), VIGA[1])
    if jardinera:
        b = p.caja(cx - w / 2 - 2, y0 + h + 1, cx + w / 2 + 2, y0 + h + 4)
        p.pon(b, VIGA[1])
        f = p.caja(cx - w / 2 - 2, y0 + h - 1, cx + w / 2 + 2, y0 + h + 1)
        k = azar(p.i, p.j, 77)
        p.pon(f, hx("3b7d4f")[0]); p.pon(f & (k > .5), hx("f8a692")[0]); p.pon(f & (k > .8), hx("f8e0a0")[0])


def puerta(p, cx, base, color="753027 9a5038 bb6a42"):
    r = 7
    arco = lambda e: p.oval(cx, base - 14, r + e, r + e) | p.caja(cx - r - e, base - 14, cx + r + e, base)
    p.rampa(arco(3), 2 + ((p.i + p.j) % 5 == 0) * 1 + (p.x < cx), SILLAR)
    p.pon(arco(1), CONTORNO)
    p.rampa(arco(0), 1 + (p.x < cx - 2) - (p.i % 4 == 0), color)
    p.pon(p.caja(cx + 3, base - 10, cx + 5, base - 8), LUZ[2])
    p.rampa(p.caja(cx - r - 4, base - 2, cx + r + 4, base + 1), 3 - (p.y >= base), SILLAR)


def farolillo(p, x, y):
    p.pon(p.caja(x, y - 3, x + 1, y), VIGA[0])
    p.pon(p.caja(x - 2, y, x + 3, y + 5), CONTORNO); p.pon(p.caja(x - 1, y + 1, x + 2, y + 4), LUZ[2])


def hiedra(p, m, s):
    k = azar(p.i // 2, p.j // 2, s)
    p.rampa(m & (k > .35), 1 + (azar(p.x, p.y, s + 1) * 2.4), "2f5753 3b7d4f 63ab3e 9ccb52")


def letrero(p, x, y, cual):
    p.pon(p.caja(x - 1, y - 2, x + 11, y - 1), VIGA[0])
    m = p.caja(x, y, x + 11, y + 11); p.pon(m, hx("ead2a6")[0]); p.linea(m)
    dib = [["..k..", "..k..", ".kbk.", "kbbbk", ".kkk."], ["..o..", ".ooo.", "ooooo", ".ooo.", "..o.."],
           [".vv..", "vv...", "vv...", "vvv..", ".vvv."]][cual % 3]
    for j, f in enumerate(dib):
        for i, c in enumerate(f):
            if c != ".":
                p.pon(p.caja(x + 3 + i, y + 3 + j, x + 4 + i, y + 4 + j), {"k": VIGA[0], "b": hx("4fa4b8")[0], "o": hx("d9783a")[0], "v": hx("6e3aa0")[0]}[c])


def muro(p, x0, y0, x1, y1, tono, s, piedra=False):
    m = p.caja(x0, y0, x1, y1)
    if piedra:
        p.rampa(m, sillares(p.i, p.j, s) - (p.x > x1 - (x1 - x0) * .2), SILLAR)
    else:
        t = 2 + (azar(p.i // 5, p.j // 3, s) > .9) - (azar(p.i // 4, p.j // 2, s + 1) > .92) - (p.x > x1 - (x1 - x0) * .18)
        p.rampa(m, t, tono)
        z = p.caja(x0, y1 - 8, x1, y1)
        p.rampa(z, sillares(p.i, p.j - int(y1 * p.k) + 700, s, 10, 7), SILLAR)
    p.pon(p.caja(x0, y0, x1, y0 + 4) & m, (p.c * .72).astype(np.uint8))       # sombra del alero
    return m


def vigas(p, x0, y0, x1, y1, n):
    for i in range(n + 1):
        x = int(x0 + (x1 - x0 - 3) * i / n)
        m = p.caja(x, y0, x + 3, y1 - 8)
        p.rampa(m, 1 + (p.x < x + 1) - (p.x >= x + 2), VIGA)
    p.rampa(p.caja(x0, y1 - 11, x1, y1 - 8), 1 + (p.y < y1 - 10), VIGA)


def chimenea(p, x, y, alto):
    p.humo.append((int((x + 4) * p.k), int((y - 4) * p.k)))
    m = p.caja(x, y, x + 9, y + alto)
    p.rampa(m, sillares(p.i, p.j, 5, *((6, 4) if p.k == 1 else (9, 6))) - (p.x > x + 6), SILLAR); p.linea(m)
    m = p.caja(x - 1, y - 3, x + 10, y + 1); p.rampa(m, 3 - (p.x > x + 6), SILLAR); p.linea(m)


def cabana(s, w, tejado, tono, k=1):
    """Alero al frente: faldón ancho y curvo, con buhardilla."""
    ht, hm = 46, 36
    p = Pieza(w + 24, ht + hm + 16, k)
    x0, x1, yt = 12, 12 + w, 12
    ya, base = yt + ht, yt + ht + hm
    chimenea(p, x1 - 24 if s % 2 else x0 + 14, 5, 24)
    muro(p, x0 + 3, ya - 4, x1 - 3, base, tono, s)
    vigas(p, x0 + 3, ya - 4, x1 - 3, base, 4 if w > 80 else 3)
    cx = (x0 + x1) // 2
    puerta(p, cx, base)
    for k in (-1, 1):
        ventana(p, cx + k * (w * .32), ya + 5, jardinera=True)
    k = np.clip((p.y - yt) / ht, 0, 1)
    ancho = (w / 2 - 12) + 18 * k ** 1.8                       # faldón que se abre al bajar
    comba = 2 * np.cos((p.x - cx) / (w / 2) * np.pi / 2)
    m = (np.abs(p.x + .5 - cx) < ancho) & (p.y >= yt + 2 - comba) & (p.y < ya + 2 - comba + 2)
    p.rampa(m, tejas(p.i, p.j, s) - (p.x > cx + ancho * .62) + (p.y < yt + 6), tejado)
    p.linea(m)
    # buhardilla
    by = yt + 14
    f = p.caja(cx - 9, by + 6, cx + 9, by + 24); p.rampa(f, 2 - (p.x > cx + 5), tono); p.linea(f)
    ventana(p, cx, by + 10, 8, 9, magia=s % 3 == 0)
    d = np.abs(p.x + .5 - cx)
    g = (p.y >= by - 6 + d * 1.0) & (p.y < by + 2 + d * 1.0) & (d < 14)
    p.rampa(g, 3 - (p.x > cx), tejado); p.linea(g)
    if s % 2:
        hiedra(p, p.caja(x0 + 3, ya + 2, x0 + 14, base - 2), s)
    farolillo(p, cx + 13, ya + 6)
    return p.cierra()


def picuda(s, w, tejado, tono, k=1):
    """Hastial al frente: casa alta y puntiaguda, con el faldón huyendo hacia atrás."""
    alto, hm, fondo = int(w * .95), 32, 22
    p = Pieza(w + 24, alto + hm + fondo + 12, k)
    cx, base = (w + 24) // 2, alto + hm + fondo + 4
    ya = base - hm
    d = np.abs(p.x + .5 - cx)
    linea = ya - alto + (d / (w / 2)) ** .78 * alto               # perfil algo cóncavo, de bruja
    dentro = (d < w / 2 - 2) & (p.y >= linea) & (p.y < base)
    chimenea(p, cx + w // 4, ya - alto // 2 - fondo - 4, 26)
    tj = (d < w / 2 + 5) & (p.y >= linea - fondo) & (p.y < linea + 1)
    p.rampa(tj, tejas(p.i, ((p.y - linea) * p.k + 300).astype(int), s) - (p.x > cx) * 1, tejado); p.linea(tj)
    t = 2 + (azar(p.i // 5, p.j // 3, s) > .9) - (p.x > cx + w * .3)
    p.rampa(dentro, t, tono)
    p.rampa(dentro & (p.y >= base - 8), sillares(p.i, p.j - int(base * p.k) + 700, s, 10, 7), SILLAR)
    for m in (dentro & (np.abs(p.y - ya) < 2), dentro & (d < 1.6) & (p.y < ya - w * .45),
              dentro & (np.abs(d - w * .36) < 1.6) & (p.y > ya) & (p.y < base - 8)):
        p.rampa(m, 1, VIGA)
    canto = (d < w / 2 + 5) & (p.y >= linea) & (p.y < linea + 6)
    p.rampa(canto, 3 - (p.x > cx) * 2 + (p.y < linea + 1), tejado); p.linea(canto)
    ventana(p, cx, ya - int(w * .42), 11, 12, redonda=True, magia=s % 2 == 0)
    puerta(p, cx - (w // 6 if w > 54 else 0), base)
    if w > 54:
        ventana(p, cx + w // 4 - 1, ya + 6, jardinera=True)
        letrero(p, cx + w // 2 - 4, ya + 2, s)
    return p.cierra()


def torre(s, w, alto, tejado, luna=False, entrada=True, k=1):
    ct = int(w * 1.45)
    p = Pieza(w + 26, alto + ct + 18, k)
    cx, base = (w + 26) // 2, alto + ct + 12
    ya = base - alto
    u = (p.x + .5 - cx) / (w / 2)
    m = (np.abs(u) < 1) & (p.y >= ya - 2) & (p.y < base + 3 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) - 2)
    arco = (np.arcsin(np.clip(u, -1, 1)) * w / 2 * p.k + 400).astype(int)             # el sillar gira con el cilindro
    p.rampa(m, sillares(arco, p.j, s) + np.select([u < -.75, u < -.1, u > .7, u > .3], [0, .8, -1.6, -.8], 0), SILLAR)
    p.pon(m & (p.y < ya + 5), (p.c * .7).astype(np.uint8))
    f = m & (np.abs(p.y - (ya + alto * .52) - 2 * np.sqrt(np.clip(1 - u ** 2, 0, 1))) < 2)
    p.rampa(f, 3 - (u > .3) * 2, tejado)
    if entrada:
        puerta(p, cx, base)
    ventana(p, cx, ya + 10, 10, 14, magia=True)
    if alto > 70:
        ventana(p, cx - w // 4, ya + int(alto * .52) + 5, 6, 9)
    yt = ya - ct
    k = np.clip((p.y - yt) / ct, 0, 1)
    r = 1 + (w / 2 + 6) * k ** 1.35
    des = 5 * np.sin((1 - k) * 2.6) * (1 - k)                                   # punta torcida
    v = (p.x + .5 - cx - des) / r
    c = (np.abs(v) < 1) & (p.y >= yt) & (p.y < ya + 5 * np.sqrt(np.clip(1 - v ** 2, 0, 1)))
    p.rampa(c, tejas((v * 26 * p.k + 200).astype(int), p.j, s) + np.select([v < -.7, v < -.05, v > .65, v > .3], [0, 1, -1.6, -.8], 0), tejado)
    p.linea(c)
    e = p.oval(cx, yt - 1, 4, 4); p.pon(e, LUZ[2])
    if luna:
        p.pon(p.oval(cx + 2, yt - 2, 2.6, 2.6), LUZ[0])
    p.linea(p.oval(cx, yt - 1, 4.6, 4.6) & ~p.oval(cx, yt - 1, 3.4, 3.4))
    hiedra(p, m & (u < -.35) & (p.y > base - alto * .4), s + 3)
    return p.cierra()


def seta(s, w, tejado, k=1):
    """Casa seta: sombrero abombado con lunares y tallo crema."""
    hc, hm = int(w * .62), 34
    p = Pieza(w + 12, hc + hm + 12, k)
    cx, base = (w + 12) // 2, hc + hm + 6
    u = (p.x + .5 - cx) / (w * .31 + 3 * np.clip((p.y - base + 14) / 14, 0, 1))
    m = (np.abs(u) < 1) & (p.y > hc - 8) & (p.y < base)
    p.rampa(m, 2 + (u < -.2) - (u > .45) - (azar(p.i // 2, p.j // 7, s) > .85), "b08a78 d3b494 efdcb6 fbf0d4")
    cy = hc * .78
    dx, dy = (p.x + .5 - cx) / (w / 2), (p.y + .5 - cy) / np.where(p.y < cy, cy - 4, hc * .3)
    c = dx ** 2 + dy ** 2 <= 1
    z = np.sqrt(np.clip(1 - dx ** 2 - np.where(dy < 0, dy, 0) ** 2, 0, 1))
    luz = -.45 * dx - .5 * np.where(p.y < cy, dy, dy * .9) + .6 * z
    p.rampa(c, np.digitize(luz, [-.1, .28, .62, .9]), tejado)
    for a, b, r in ((-.52, -.2, .15), (.02, -.55, .17), (.5, -.1, .14), (-.1, .02, .12), (.24, .35, .08), (-.36, .42, .08)):
        q = ((dx - a) / r) ** 2 + ((p.y + .5 - cy - b * cy) / (r * cy)) ** 2 <= 1
        p.rampa(q & c, 2 - (dx > a + .04) - (dx > .5), "cdb7c4 ecdfd8 fffbe8")
    p.linea(c)
    p.pon(m & ~c & (p.y < cy + hc * .3 + 5), (p.c * .74).astype(np.uint8))
    puerta(p, cx, base, "3a2058 6e3aa0 8e5cc8")
    ventana(p, cx, int(cy * .62), 9, 9, redonda=True)
    return p.cierra()


def academia(k=1):
    """El edificio grande de la plaza: nave con rosetón entre dos torres."""
    izq, der = (torre(11, 40, 70, TEJADOS[0], True, k=k), torre(14, 40, 70, TEJADOS[0], k=k))
    nave = picuda(4, 88, TEJADOS[3], MUROS[1], k=k)
    p = Pieza(int(190 * k), max(izq.h, nave.h) + 4)
    for q, x, y in ((izq, 0, p.h - izq.h), (der, p.w - der.w, p.h - der.h), (nave, (p.w - nave.w) // 2, p.h - nave.h + 2)):
        z, c = np.zeros_like(p.a), np.zeros_like(p.c)
        z[y:y + q.h, x:x + q.w] = q.a[:p.h - y]; c[y:y + q.h, x:x + q.w] = q.c[:p.h - y]
        p.pon(z, c)
    return p


# ── mobiliario ───────────────────────────────────────────────────────────

def farola(k=1):
    p = Pieza(13, 36, k)
    p.rampa(p.caja(5, 12, 8, 34), 2 - (p.x >= 7) * 1, "2a2f4f 3b4470 656e97")
    p.rampa(p.caja(3, 32, 10, 35), 2 - (p.x > 7), "2a2f4f 3b4470 656e97")
    r = np.abs(p.x - 6) + np.abs(p.y - 7) * .75
    p.rampa(r < 5, 3 - (p.x > 6) - (p.y > 8), MAGIA)
    return p.cierra()


def cristales(s, r="3a2058 6e3aa0 9d6dff c89bff f5ffe8"):
    p = Pieza(26, 28)
    for cx, h, w, i in ((7, 13, 6, 0), (19, 11, 6, 0), (13, 22, 8, 1)):
        d = np.abs(p.x + .5 - cx)
        m = (d < w / 2) & (p.y >= 25 - h + d * 1.2) & (p.y < 26 - d * .4)
        p.rampa(m, 2 + (p.x < cx) - (p.x > cx + w * .2) + ((p.x == cx - 2) & (p.y < 25 - h * .4)), r); p.linea(m)
    return p.cierra()


def fuente():
    p = Pieza(76, 66)
    cx = 38
    for ry, y, rx, t in ((17, 46, 36, 0), (15, 42, 36, 1)):
        p.rampa(p.oval(cx, y, rx, ry), sillares(p.x, p.y, 3) if not t else 3 + (p.x < cx), SILLAR)
    m = p.oval(cx, 42, 31, 11.5); p.rampa(m, 1 + (azar(p.x // 5, p.y // 2, 6) > .75) + (np.abs(p.y - 42) > 8), MAGIA); p.linea(m)
    p.rampa(p.caja(34, 20, 42, 42), 3 - (p.x > 38) * 2, SILLAR)
    p.rampa(p.oval(cx, 24, 15, 5.5), 3 - (p.x > 44) * 1, SILLAR); m = p.oval(cx, 23, 12, 3.5); p.rampa(m, 2, MAGIA); p.linea(p.oval(cx, 24, 15.5, 6))
    for k in (-1, 1):                                             # chorros
        d = (p.x - cx) * k
        p.pon((d > 11) & (d < 18) & (np.abs(p.y - (24 + (d - 11) ** 2 * .42)) < 1.6 + (d - 11) * .3), MAGIA[2])
    r = np.abs(p.x - cx) + np.abs(p.y - 11) * .6
    p.rampa(r < 7, 3 - (p.x > cx) - (p.y > 13), "3a2058 6e3aa0 9d6dff e4ccff"); p.linea((r < 7))
    return p.cierra()


def puesto(s):
    p = Pieza(56, 52)
    a, b = hx(["a02b63", "4098aa", "6e3aa0"][s % 3])[0], hx("fbf0d4")[0]
    p.rampa(p.caja(5, 18, 8, 48), 1, VIGA); p.rampa(p.caja(48, 18, 51, 48), 1, VIGA)
    p.pon(p.caja(8, 18, 48, 32), hx("35222a")[0])
    p.rampa(p.caja(3, 32, 53, 48), 1 + (p.y < 35) - (p.x % 8 == 0), VIGA)
    for i in range(6):                                            # género: pociones y orbes
        c = hx("9d6dff 6dc2ca f8a692 63ab3e f0c060 df5235")[(i * 5 + s) % 6]
        m = p.oval(10 + i * 7, 29, 3.2, 3.6); p.pon(m, c); p.pon(p.caja(8 + i * 7, 27, 10 + i * 7, 29), b)
        p.pon(p.caja(9 + i * 7, 24, 11 + i * 7, 26), VIGA[2])
    onda = 18 + np.where((p.x - 1) % 9 < 1, -1, 1) + 2 * np.sin(((p.x - 1) % 9) / 9 * np.pi)
    m = (p.x >= 1 + (18 - p.y) * .25) & (p.x < 55 - (18 - p.y) * .25) & (p.y >= 3) & (p.y < onda)
    p.pon(m, np.where(((p.x - 1) // 9 % 2)[..., None] == 0, a, b).astype(np.uint8))
    p.pon(m & (p.y > 13), (p.c * .84).astype(np.uint8)); p.linea(m)
    return p.cierra()


def huerto(s, w=64, h=40):
    """Bancal de plantas mágicas con valla baja."""
    p = Pieza(w, h)
    p.rampa(p.caja(1, 1, w - 1, h - 1), 1 + (p.y % 9 < 2) - (p.y % 9 > 6), "523428 6f4a35 8a5f45")
    hoja, fruto = [("3b7d4f 63ab3e c8d45d", "f0c060"), ("2f5753 4098aa 92e8c0", "c89bff"), ("3b7d4f 468a58 74b060", "f8a692")][s % 3]
    for j in range(4, h - 6, 9):
        for i in range(5, w - 6, 9):
            m = p.oval(i + 2, j + 2, 3.6, 3.4); p.rampa(m, 1 + (p.x + p.y < i + j + 3) - (p.y > j + 3), hoja)
            if azar(i, j, s) > .4:
                p.pon(p.caja(i + 1, j, i + 3, j + 2), hx(fruto)[0])
    for y in (0, h - 6):
        p.rampa(p.caja(0, y + 1, w, y + 3), 2, VIGA)
        p.rampa(((p.x % 9) < 3) & p.caja(0, y, w, y + 6), 2 - (p.x % 9 == 2), VIGA)
    return p.cierra()


REFUGIO = (181, 378)                       # la casa del tejado morado junto al río
CORRAL = (249, 405)


def huella(p):
    """Cartel con una huella en el dintel: aquí viven las mascotas."""
    cx, y = p.w // 2, p.h - 53
    m = (p.i >= cx - 9) & (p.i < cx + 10) & (p.j >= y) & (p.j < y + 15)
    p.pon(m, hx("ead2a6")[0]); p.pon(m & (p.j == y + 1), hx("fffbe8")[0]); p.linea(m)
    for j, f in enumerate(("..oo.oo..", ".ooo.ooo.", "o.o...o.o", "oo.ooo.oo", "..ooooo..", ".ooooooo.", ".ooooooo.", "..oo.oo..")):
        for i, q in enumerate(f):
            if q == "o":
                p.pon((p.i == cx - 4 + i) & (p.j == y + 4 + j), VIGA[0])


def corral(w=58, h=44):
    """Valla baja alrededor de un trozo de hierba, con cuencos y una pelota."""
    p = Pieza(w, h)
    p.a[:] = False
    def tramo(y):
        for d in (2, 5):
            p.rampa(p.caja(0, y + d, w, y + d + 1.5), 2, VIGA)
        p.rampa(((p.x % 8) < 3) & p.caja(0, y, w, y + 8), 2 - (p.x % 8 == 2), VIGA)
    tramo(0)
    for x in (0, w - 3):
        p.rampa(p.caja(x, 2, x + 3, h - 4), 2 - (p.x == x + 2), VIGA)
    tramo(h - 8)
    for x, col in ((9, "3a86b4"), (18, "bb6a42")):            # agua y comida
        m = p.oval(x, 13, 3.6, 2.4); p.pon(m, hx("8f88a2")[0]); p.linea(m); p.pon(p.oval(x, 12.6, 1.8, 1), hx(col)[0])
    m = p.oval(w - 12, 13, 2.8, 2.8); p.rampa(m, 1 + (p.x < w - 12), "8c2a5c d1477a f08ab0"); p.linea(m)
    return p.cierra()


def arbusto(s):
    p = Pieza(24, 17)
    for cx, cy, rr in ((7, 10, 6), (16, 10, 6.5), (12, 7, 6)):
        m = p.oval(cx, cy, rr, rr * .9)
        p.rampa(m, 1.5 - (p.x - cx + (p.y - cy) * 1.3) / rr, "2f5753 3b7d4f 63ab3e 9ccb52")
    k = azar(p.x // 2, p.y // 2, s + 20)
    if s:
        p.pon(p.a & (k > .84), hx("f8a692 c89bff")[s - 1])
    return p.cierra()


def setitas():
    p = Pieza(18, 16)
    for cx, b, rr in ((6, 14, 5), (13, 13, 3.5)):
        p.pon(p.caja(cx - 1, b - 5, cx + 2, b), hx("efdcb6")[0])
        m = p.oval(cx + .5, b - 5, rr, rr * .9) & (p.y < b - 3)
        p.rampa(m, 2 + (p.x < cx) - (p.x > cx + 2), TEJADOS[2]); p.pon(m & ((p.x + p.y * 2) % 5 == 0), MAGIA[3])
    return p.cierra()


def arbol_grande(n, k):
    """El árbol del patio, vuelto a trazar más alto (no estirado)."""
    import sys
    if str(RAIZ / "tools/objetos") not in sys.path:
        sys.path.append(str(RAIZ / "tools/objetos"))
    from patio import PATIO
    g, _, w, h, base, ancho, alto, _ = PATIO[n]
    i = g().pinta(int(w * k), int(h * k), int(base * k), ancho=ancho * k, alto=alto * k)
    ys, xs = np.where(i[..., 3] > 127)
    i = i[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    p = Pieza(i.shape[1], i.shape[0]); p.pon(i[..., 3] > 127, i[..., :3])
    return p


# ── trazado ──────────────────────────────────────────────────────────────
# (semiancho, puntos). Curvas a mano: nada a escuadra salvo la acera de la tienda.
CALLES = [
    (12, [(-20, 150), (110, 128), (240, 165), (380, 150), (520, 185), (650, 160), (760, 205), (876, 246)]),
    (12, [(876, 246), (1000, 200), (1120, 215), (1230, 160), (1370, 190), (1500, 150), (1640, 175), (1770, 130)]),
    (8, [(420, -20), (440, 50), (400, 110), (380, 150)]),
    (8, [(1000, 200), (1040, 130), (1010, 60), (1060, -20)]),
    (9, [(240, 165), (215, 250), (260, 330), (330, 400)]),
    (10, [(330, 400), (220, 430), (110, 400), (-20, 440)]),
    (9, [(220, 430), (180, 530), (240, 610), (350, 640), (500, 690)]),
    (11, [(500, 690), (470, 620), (505, 555)]),
    (12, [(500, 690), (640, 650), (760, 700), (900, 665), (1060, 700), (1200, 660), (1300, 640), (1420, 665), (1560, 620), (1770, 660)]),
    (10, [(1060, 700), (1035, 620), (1070, 555)]),
    (8, [(760, 700), (800, 770), (770, 840)]),
    (8, [(500, 690), (420, 770), (450, 840)]),
    (11, [(1420, 400), (1510, 375), (1585, 330), (1680, 380), (1770, 350)]),
    (9, [(1585, 330), (1555, 240), (1500, 150)]),
    (9, [(1510, 375), (1485, 480), (1560, 620)]),
    (9, [(1560, 620), (1625, 720), (1580, 840)]),
]
SENDAS = [                                                        # de tierra, estrechas
    (6, [(650, 160), (635, 80), (700, 20), (690, -20)]), (6, [(1230, 140), (1215, 70), (1300, 30), (1290, -20)]),
    (6, [(110, 128), (85, 50), (130, -20)]), (6, [(1640, 175), (1655, 80), (1600, -20)]),
    (6, [(240, 610), (120, 640), (-20, 610)]), (6, [(120, 640), (155, 740), (90, 840)]),
    (6, [(1200, 660), (1235, 760), (1180, 840)]), (6, [(1680, 380), (1700, 490), (1650, 560), (1560, 620)]),
    (5, [(520, 185), (560, 225), (545, 262)]), (5, [(215, 250), (120, 300), (110, 400)]),
    (5, [(1370, 190), (1340, 230), (1355, 262)]), (5, [(900, 665), (930, 740), (910, 840)]),
]
RIO = (13, [(265, -30), (290, 50), (205, 105), (175, 200), (75, 262), (45, 350), (-30, 372)])
ARROYO = (6, [(1330, 745), (1385, 790), (1360, 850)])
ESTANQUE = (1322, 742, 60, 32)
# centro, radios, pavimento
PLAZAS = {"fuente": (876, 232, 100, 40), "mercado": (500, 690, 108, 54), "arbol": (1230, 146, 66, 34),
          "piedras": (1590, 328, 68, 40), "obelisco": (1060, 700, 56, 32)}


def curva(pts, paso=14):
    """Catmull-Rom: pasa por todos los puntos sin esquinas."""
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(2, int(np.hypot(*(c - b)) / paso))
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def trazo(d, semi, pts):
    """Acumula en `d` la distancia con signo a una curva (negativa = dentro)."""
    q = curva(pts)
    for a, b in zip(q, q[1:]):
        x0, y0 = np.maximum(np.minimum(a, b) - 40, 0).astype(int)
        x1, y1 = (np.maximum(a, b) + 40).astype(int)
        if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H:
            continue
        z = d[y0:y1, x0:x1]
        y, x = np.mgrid[y0:y0 + z.shape[0], x0:x0 + z.shape[1]]
        v = b - a
        t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / max(v @ v, 1e-6), 0, 1)
        np.minimum(z, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]) - semi, out=z)


def radial(dx, dy, s, r="8f88a2 9a93ab a59eb4 b0a9be"):
    """Pavimento en anillos alrededor del centro de una plaza."""
    d = np.hypot(dx, dy)
    f = (d // 9).astype(int)
    n = np.maximum(f * 5, 1)
    a = (np.arctan2(dy, dx) / (2 * np.pi) + .5) * n + (f % 2) * .5
    k = np.floor(a).astype(int) % n
    r = hx(r)
    c = r[np.clip(np.round(1.5 + (azar(k, f, s) - .5) * 1.8).astype(int), 0, 3)]
    c[(d % 9 < 1) | ((a % 1) * 2 * np.pi * np.maximum(d, 1) / n < 1.1)] = hx("7a738e")[0]
    return c


def suelo():
    """Pinta el terreno. Devuelve (imagen, hierba libre, distancia a calle)."""
    x, y = malla(W, H)
    onda = 1.7 * np.sin(x / 13 + y / 31) + 1.2 * np.sin(x / 5.3 + y / 9) + 1.5 * np.sin(y / 11 - x / 27)
    tx0, ty0, tx1, ty1 = TIENDA
    fuera = np.maximum(np.maximum(tx0 - x, x - tx1), np.maximum(ty0 - y, y - ty1))
    lejos = np.full((H, W), 99.)
    calle, senda, agua = lejos.copy(), lejos.copy(), lejos.copy()
    for c in CALLES:
        trazo(calle, *c)
    for c in SENDAS:
        trazo(senda, *c)
    trazo(agua, *RIO); trazo(agua, *ARROYO)
    ex, ey, erx, ery = ESTANQUE
    agua = np.minimum(agua, (np.hypot((x - ex) / erx, (y - ey) / ery) - 1) * ery) + onda * .7
    calle = np.minimum(calle, fuera - CALLE + 6 + 3 * np.sin(x / 37) + 3 * np.sin(y / 29)) + onda * .6
    senda = senda + onda * .6
    # hierba con matas, flores y manchas de sombra
    r = hx("3d6b56 4a8262 548f69 6ca577 a5d47c")
    man = np.sin(x / 47 + np.sin(y / 31) * 2) + np.sin(y / 37 + np.sin(x / 53) * 2)
    g = r[np.where(man > .8, 1, 2)]
    u, v, k = x % 9, y % 7, azar(x // 9, y // 7, 4)
    brizna = ((v == 3) & ((u == 2) | (u == 6))) | ((v == 4) & ((u == 3) | (u == 5))) | ((v == 5) & (u == 4))
    g[(k > .93) & brizna & (v < 5)] = r[3]; g[(k > .93) & brizna & (v == 5)] = r[1]
    prado = .003 + .09 * (np.sin(x / 71 + 2) + np.sin(y / 43 + x / 90) > 1.1)              # corros de flores
    fl = (k < prado) & (np.abs(u - 4) + np.abs(v - 3) == 1)
    g[fl] = hx("f8a692 f5ffe8 c89bff")[(azar(x // 9, y // 7, 8) * 3).astype(int)][fl]
    g[(k < prado) & (u == 4) & (v == 3)] = hx("f0c060")[0]
    # río: orilla de arena, borde claro y corriente
    for lim, c in ((5, "35694c"), (4, "b89c78"), (1, "e0c8a0"), (0, "a8e4ff"), (-1.5, "4aa3c8"), (-5, "3a86b4")):
        g[agua < lim] = hx(c)[0]
    g[(agua < -2) & (azar((x + y // 3) // 6, y // 2, 9) > .93)] = hx("92d8ee")[0]
    # sendas de tierra
    t = hx("a67c58 bb9068 cda67c")
    ti = t[np.where(azar(x // 3, y // 2, 12) > .93, 2, np.where(azar(x // 2, y // 2, 13) > .95, 0, 1))]
    seca = (senda < 0) & (calle >= 0)
    g[(senda < 1.4) & (calle >= 0) & (agua > 1)] = r[0]
    g[seca] = ti[seca]
    # adoquín malva apagado, para que la tienda y la gente destaquen
    ident, canto, luz = celdas(x, y, 11, 9, jit=.45, s=3)
    q = hx("6b6582 756f8c 7e7895 88829e")
    a = q[np.clip(np.round(1 + ident * 1.4 + np.where(np.abs(luz) > .26, np.sign(luz), 0) * .8), 0, 3).astype(int)]
    a[canto < .13] = hx("605a77")[0]
    a[(canto < .13) & (np.sin(x / 29 + 1) + np.sin(y / 23 + x / 61) > .9)] = hx("4a6b58")[0]
    g[(calle < 1.4) & (agua > 1)] = r[0]
    g[calle < 0] = a[calle < 0]
    # puentes: donde una calle cruza el agua, tablas y pretil
    via = np.minimum(calle, senda)
    pte = (agua < 4) & (via < 1)
    g[pte] = hx("8a5a3a b87f4b c68e58")[np.where(x % 5 == 0, 0, 1 + (azar(x // 5, 0, 3) > .5))][pte]
    g[pte & (via > -3)] = hx("753027")[0]; g[pte & (via > -1)] = CONTORNO
    # acera de losa: se deshace en adoquín por fuera, sin bordillo recto
    l = aparejo(x, y, "948da6 9d96ae a59eb4 aea7bc", "827b96", 22, 11, varia=.8, s=6)
    roto = CALLE - 16 + 10 * azar((x + (y // 11 % 2) * 11) // 22, y // 11, 15)
    acera = (fuera < roto) & (fuera >= 0) & (calle < -1)
    g[acera] = l[acera]
    # plazas
    for i, (cx, cy, rx, ry) in enumerate(PLAZAS.values()):
        k = rx / ry
        dx, dy = x - cx, (y - cy) * k
        pl = np.hypot(dx, dy) + onda * 1.6 - rx
        z = (pl < 0) & (fuera > CALLE - 14)
        borde = (pl < 2) & (pl >= 0) & (calle > 0) & (fuera > CALLE - 5)
        g[borde] = r[0]
        g[z] = radial(dx, dy, i)[z]
        g[z & (pl > -5)] = hx("6b6582")[0]
        g[z & (np.abs(np.hypot(dx, dy) - rx * .72) < 1.6)] = hx(["6e3aa0", "a02b63", "3b7d4f", "4098aa", "bb5a38"][i])[0]
        calle = np.minimum(calle, pl / k)
    via = np.minimum(calle, senda)
    return g, (via > 2) & (agua > 6) & (fuera > CALLE), via


def circulo(g, cx, cy, r):
    """Círculo rúnico incrustado en la losa."""
    y, x = np.ogrid[:H, :W]
    dx, dy = x - cx, (y - cy) * 1.25
    d, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    g[(np.abs(d - r) < 1) | (np.abs(d - r * .68) < .8)] = MAGIA[1]
    g[(np.abs(d - r * .84) < 1.6) & (np.abs((a * 12 / (2 * np.pi)) % 1 - .5) < .16)] = MAGIA[2]
    est = np.minimum.reduce([np.abs(np.cos(b) * dx + np.sin(b) * dy - r * .33) for b in (np.pi / 2, np.pi * 7 / 6, np.pi * 11 / 6)])
    g[(est < .8) & (d < r * .68)] = MAGIA[1]
    g[d < 2.5] = MAGIA[3]


def pega(g, p, cx, base):
    x0, y0 = int(cx - p.w // 2), int(base - p.h + 2)
    xs, ys = slice(max(x0, 0), min(x0 + p.w, W)), slice(max(y0, 0), min(y0 + p.h, H))
    if xs.start >= xs.stop or ys.start >= ys.stop:
        return
    lx, ly = slice(xs.start - x0, xs.stop - x0), slice(ys.start - y0, ys.stop - y0)
    m = p.a[ly, lx]
    g[ys, xs][m] = p.c[ly, lx][m]


def marca(k, p, cx, base, tipo, n):
    """Apunta en la capa de datos (ver villa.gdshader) lo que `pega` acaba de tapar.
    R = cuánto se mece * 64 + fase, V = qué es (1 agua, 2 luz cálida, 3 magia), Z (azul) = fila que pisa / 4."""
    q = np.zeros((p.h, p.w, 3), np.uint8)
    q[..., 0] = n * 13 % 64
    if tipo == "arbol":
        q[..., 0] += (64 * np.clip(np.round((p.h - p.y) / 22), 1 if p.h < 24 else 0, 2)).astype(np.uint8)
    es = lambda r: (p.c[:, :, None] == r[None, None]).all(-1).any(-1)
    if tipo != "arbol":
        q[..., 1][es(LUZ)] = 2
        q[..., 1][es(MAGIA)] = 3
    q[..., 2] = np.clip(np.ceil((base + 1) / 4), 0, 255)
    if tipo == "p" and p.h == 52:                                 # por el hueco del puesto asoma quien vende
        q[..., 2][es(hx("35222a"))] = max((base - 24) // 4, 0)
    capa = Pieza(p.w, p.h); capa.c, capa.a = q, p.a
    pega(k, capa, cx, base)


# Dónde se para la gente: (x, y, hacia dónde mira). Seguidos de dos en dos, charlan.
PARADAS = [(812, 246, "up"), (940, 246, "up"), (864, 266, "right"), (890, 266, "left"), (596, 274, "right"), (622, 274, "left"),
           (1120, 274, "right"), (1146, 274, "left"), (600, 540, "right"), (626, 540, "left"), (1000, 540, "right"), (1026, 540, "left"),
           (700, 281, "down"), (1230, 540, "up"), (460, 540, "up"), (338, 440, "right"), (1412, 380, "left")]


def grafo():
    """Calles como puntos y vecinos, en píxeles de la imagen. Rodea lo que ocupa la calzada."""
    pts, idx, vec = [], {}, {}

    def nudo(x, y):
        for cx, cy, rx, ry in ((876, 238, 46, 25), (500, 690, 27, 15), (1060, 702, 29, 15)):
            d = np.hypot((x - cx) / rx, (y - cy) / ry)
            if d < 1:
                x, y = cx + (x - cx) / max(d, .1), cy + ((y - cy) / max(d, .1) if d > .1 else ry)
        k = (int(round(x)), int(round(y)))
        if k not in idx:
            idx[k] = len(pts); pts.append(k); vec[idx[k]] = set()
        return idx[k]

    def une(a, b):
        if a != b:
            vec[a].add(b); vec[b].add(a)

    x0, y0, x1, y1 = TIENDA
    x0, y0, x1, y1 = x0 - 24, y0 - 25, x1 + 22, y1 + 20
    esquinas = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    anillo = []
    for (a, b), (c, d) in zip(esquinas, esquinas[1:]):
        n = int(max(abs(c - a), abs(d - b)) / 26)
        anillo += [nudo(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    for a, b in zip(anillo, anillo[1:] + anillo[:1]):
        une(a, b)
    cerca = lambda i, de: min(de, key=lambda j: np.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]))
    for _, c in CALLES + SENDAS:
        q = [nudo(*v) for v in curva(c, 26) if not (x0 < v[0] < x1 and y0 < v[1] < y1)]
        for a, b in zip(q, q[1:]):
            une(a, b)
        for i in (q[0], q[-1]):
            j = cerca(i, anillo)
            if np.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < 46:
                une(i, j)
    calle = list(range(len(pts)))
    paradas = {}
    for x, y, mira in PARADAS:
        i = nudo(x, y); une(i, cerca(i, calle)); paradas[i] = mira
    # solo lo que está unido al anillo
    vistos, pila = {anillo[0]}, [anillo[0]]
    while pila:
        for j in vec[pila.pop()] - vistos:
            vistos.add(j); pila.append(j)
    orden = {i: n for n, i in enumerate(sorted(vistos))}
    return ([pts[i] for i in orden], [sorted(orden[j] for j in vec[i]) for i in orden], {orden[i]: m for i, m in paradas.items()})


def datos(cosas):
    """El guion de Godot con lo que se mueve en la villa. Coordenadas de la imagen."""
    pts, vec, paradas = grafo()
    v2 = lambda q: "[" + ", ".join(f"Vector2({x}, {y})" for x, y in q) + "]"
    dentro = lambda x, y: 150 < x < 1600 and 110 < y < 710
    humo = [(int(x - p.w // 2) + a, int(b - p.h + 2) + c) for b, x, p, _ in cosas for a, c in p.humo]
    sitio = lambda t: [(int(x), int(b)) for b, x, p, q in cosas if t(p, q) and dentro(x, b)]
    from paredes import velas                                     # (paredes ya importa de aquí)
    llamas = [(x0 + 2 * x, -184) for x0, sala, w in ((-1875, "taller", 560), (-780, "recepcion", 480)) for x in velas(sala, w)]
    import fachada
    luces, tiros = fachada.focos(fachada.pinta()[1])
    return f"""class_name VillaDatos
## Lo escribe tools/tiles/ciudad.py junto a city_plot.png. No editar a mano.
## Todo en píxeles de la imagen: mundo = ORIGEN + 2 * punto.

const ORIGEN := Vector2(-2600, -820)
const PUNTOS: Array[Vector2] = {v2(pts)}
const VECINOS: Array = {vec}
const PARADAS: Dictionary = {{{", ".join(f'{i}: "{m}"' for i, m in paradas.items())}}}
const HUMO: Array[Vector2] = {v2([q for q in humo if dentro(*q)])}
const FAROLAS: Array[Vector2] = {v2(sitio(lambda p, q: q == "farola"))}
const PUESTOS: Array[Vector2] = {v2(sitio(lambda p, q: q == "p" and p.h == 52))}
## Estas ya van en mundo: la base de cada llama.
const VELAS: Array[Vector2] = {v2(llamas)}
## El emporio por fuera (fachada.py), en mundo: esquina del dibujo, fila que pisa, luces y chimeneas.
const FACHADA := Vector2({fachada.ORIGEN[0]}, {fachada.ORIGEN[1]})
const FACHADA_SUR: int = {fachada.SUR}
const FACHADA_BASE: int = {fachada.BASE}
const UMBRAL := Vector2({fachada.ORIGEN[0]}, {fachada.ORIGEN[1] + 2 * (fachada.NORTE - fachada.CAMINO)})
const FACHADA_LUCES: Array[Vector2] = {v2(luces)}
const FACHADA_HUMO: Array[Vector2] = {v2(tiros)}
const FUENTE := Vector2({PLAZAS["fuente"][0]}, {PLAZAS["fuente"][1] + 18})
## Lo que se puede mirar de cerca con un clic, de atrás adelante.
const EDIFICIOS: Array[Rect2] = [{", ".join(f"Rect2({int(x - p.w // 2)}, {b - p.h}, {p.w}, {p.h})" for b, x, p, q in cosas if q == "casa" and 0 < x < W and 40 < b < H + 20)}]
"""


def sombra(g, cx, base, w, k=.66):
    y, x = np.ogrid[:H, :W]
    m = ((x - cx - 3) / (w / 2)) ** 2 + ((y - base) / max(4, min(9, w / 8))) ** 2 <= 1
    g[m] = (g[m] * np.array([k, k, k + .08])).astype(np.uint8)


def halo(g, cx, cy, color, r=22):
    y, x = np.ogrid[:H, :W]
    d = np.hypot(x - cx, (y - cy) * 1.5)
    for lim, k in ((r, .12), (r * .6, .16)):
        m = d < lim
        g[m] = (g[m] * (1 - k) + color * k).astype(np.uint8)


def pozo(k=1):
    p = Pieza(34, 40, k)
    p.rampa(p.oval(17, 30, 13, 8) | p.caja(4, 22, 30, 30), sillares(p.i, p.j, 2, 8, 5) - (p.x > 23), SILLAR)
    m = p.oval(17, 23, 13, 6); p.rampa(m, 3, SILLAR); p.linea(m); m = p.oval(17, 23, 9, 4); p.rampa(m, 1, MAGIA); p.linea(m)
    for x in (4, 27):
        p.rampa(p.caja(x, 10, x + 3, 24), 1, VIGA)
    d = np.abs(p.x + .5 - 17)
    m = (p.y > 1 + d * .45) & (p.y < 11 + d * .15) & (d < 16)
    p.rampa(m, tejas(p.i, p.j, 4) - (p.x > 20), TEJADOS[2]); p.linea(m)
    return p.cierra()


def menhir(s, h, k=1):
    p = Pieza(18, h + 6, k)
    d = np.abs(p.x + .5 - 9 - (p.y - h) * (.06 if s % 2 else -.06))
    m = (d < 6.5 - 2.4 * (1 - p.y / h) ** 2) & (p.y > 2 + d * .5) & (p.y < h + 3)
    p.rampa(m, 2 + (p.x < 7) - (p.x > 11) - (azar(p.i // 3, p.j // 4, s) > .8), SILLAR)
    p.rampa(m & (p.y > h - 4), 1, "2f5753 468a58 74b060")
    y = h // 2
    for j, f in enumerate([["o.o", ".o.", "o.o", ".o."], [".o.", "ooo", ".o.", ".o."], ["oo.", ".o.", ".oo", ".o."]][s % 3]):
        for i, c in enumerate(f):
            if c == "o":
                p.pon(p.caja(8 + i, y - 2 + j, 9 + i, y - 1 + j), MAGIA[2])
    return p.cierra()


def obelisco(k=1):
    p = Pieza(40, 72, k)
    for y, a, b in ((58, 34, 10), (50, 26, 9)):
        m = p.caja(20 - a // 2, y, 20 + a // 2, y + b); p.rampa(m, sillares(p.i, p.j, y, 9, 5) + (p.y < y + 2) - (p.x > 27), SILLAR); p.linea(m)
    d = np.abs(p.x + .5 - 20)
    m = (d < 5 + (p.y - 14) * .08) & (p.y > 14) & (p.y < 51)
    p.rampa(m, 3 - (p.x > 20) * 2, SILLAR)
    for y in (22, 30, 38):
        p.pon(p.oval(18, y, 1.8, 2.4), MAGIA[1])
    p.rampa((d + np.abs(p.y - 9) * .7 < 6), 3 - (p.x > 20) - (p.y > 11), "3a2058 6e3aa0 9d6dff e4ccff")
    return p.cierra()


def gran_arbol(k=1):
    """El árbol viejo de la villa: copa de volúmenes, farolillos y una puerta en el tronco."""
    p = Pieza(132, 132, k)
    d = p.x + .5 - 66
    an = 13 + 11 * np.clip((p.y - 100) / 26, 0, 1) ** 2
    m = (np.abs(d) < an) & (p.y > 70) & (p.y < 126 + 2 * np.cos(d))
    p.rampa(m, 1.5 - d / 11 - (np.sin(d * 1.1 + p.y / 13) > .72), "35222a 4b2f33 753940 8e5148 b06a50")
    puerta(p, 66, 125, "3a2058 6e3aa0 8e5cc8")
    lob = [(66, 44, 42, 34), (32, 62, 27, 21), (100, 62, 27, 21), (48, 32, 26, 22), (88, 34, 25, 21), (66, 72, 30, 17), (66, 22, 22, 17)]
    for cx, cy, rx, ry in lob:
        dx, dy = (p.x + .5 - cx) / rx, (p.y + .5 - cy) / ry
        rug = (azar(p.i // 3, p.j // 2, cx) - .5) * .22
        m = dx ** 2 + dy ** 2 + rug * .5 <= 1
        z = np.sqrt(np.clip(1 - dx ** 2 - dy ** 2, 0, 1))
        p.rampa(m, np.digitize(-.42 * dx - .62 * dy + .5 * z + rug, [-.15, .2, .55, .85]), "234a55 2f6f66 3f9a72 74c47c c8ec94")
    for x, y in ((24, 74), (44, 84), (66, 90), (89, 84), (108, 74), (54, 58), (82, 56)):
        p.pon(p.caja(x, y - 6, x + 1, y), VIGA[0]); p.pon(p.oval(x + .5, y + 2, 3.4, 3.6), CONTORNO); p.pon(p.oval(x + .5, y + 2, 2.4, 2.6), LUZ[2])
    return p.cierra()


def nenufar(s):
    p = Pieza(12, 8)
    p.rampa(p.oval(6, 4.5, 4.6, 2.6), 1 + (p.x < 6), "2f5753 3b7d4f 74b060")
    if s % 2:
        p.pon(p.oval(6, 3, 1.8, 1.6), hx("f8a692")[0])
    return p


def banco(k=1):
    p = Pieza(24, 14, k)
    p.rampa(p.caja(1, 2, 23, 6), 2 - (p.y > 4), VIGA); p.rampa(p.caja(0, 7, 24, 10), 2 - (p.y > 8), VIGA)
    p.rampa(p.caja(2, 10, 4, 13) | p.caja(20, 10, 22, 13), 0, VIGA)
    return p.cierra()


def trastos(s):
    p = Pieza(26, 20)
    m = p.caja(2, 6, 13, 18); p.rampa(m, 1 + (p.y < 8) + ((p.x - 2 == p.y - 6) | (p.x - 2 == 17 - p.y)), VIGA); p.linea(m)
    m = p.oval(19, 12, 5, 6.5); p.rampa(m, 2 - (p.x > 20) - (np.abs(p.y - 12) > 3), VIGA); p.linea(m)
    return p.cierra()


# ── la villa por restaurar ───────────────────────────────────────────────
# id -> a qué piezas toca, por (x, base). Se pinta la villa dos veces y el parche es la diferencia.
RUINAS = {
    "fuente": lambda x, b, p: (x, b) == (876, 250),
    "cabana": lambda x, b, p: (x, b) == (388, 232),
    "mercado": lambda x, b, p: 400 < x < 600 and 655 < b < 735 and p.h > 40,
    "seta": lambda x, b, p: (x, b) == (722, 247),
    "picuda": lambda x, b, p: (x, b) == (1088, 251),
    "torre": lambda x, b, p: (x, b) == (627, 236),
    "obelisco": lambda x, b, p: (x, b) == (1060, 708),
    "academia": lambda x, b, p: (x, b) == (876, 158),
    "refugio": lambda x, b, p: (x, b) in (REFUGIO, CORRAL),
}


def arruina(p, s, cual):
    """La misma pieza tras años de abandono: sin luz, con boquetes, tablones y maleza."""
    q = Pieza(p.w, p.h); q.c, q.a = p.c.copy(), p.a.copy()
    es = lambda r: q.a & (p.c[:, :, None] == r[None, None]).all(-1).any(-1)
    vidrio, x, y = es(LUZ) | es(MAGIA), q.i, q.j
    gris = q.c.mean(-1, keepdims=True)                            # el color se ha ido
    oscuro = ~(p.c == CONTORNO).all(-1)
    q.c[oscuro] = ((q.c * .5 + gris * np.array([.40, .42, .46])) * .86).clip(0, 255).astype(np.uint8)[oscuro]
    if cual == "fuente":
        q.pon(vidrio & (y > 34), hx("4b4458 5a5268 3f394c")[np.where(azar(x // 4, y // 2, s) > .7, 1, np.where(azar(x // 5, y // 2, s + 1) > .75, 2, 0))])
        q.a &= ~(vidrio & (y > 24) & (y <= 40) & (np.abs(x - p.w / 2) > 13))     # sin chorros
        q.pon(vidrio & (y <= 34) & q.a, hx("4b4458")[0])
    else:
        q.pon(vidrio, hx("241c33")[0])
        tabla = vidrio & (((x + y) % 9 < 3) | ((x - y) % 13 < 3)) & (p.h > 60)
        q.rampa(tabla, 1 + ((x + y) % 9 < 1), VIGA)
    rng = np.random.default_rng(s)
    if p.h > 90 and p.w > 60:                                     # boquetes: vigas y negrura
        ys, xs = np.where(p.a & (y > p.h * .16) & (y < p.h * .62) & ~vidrio)
        for _ in range(max(3, p.w // 38)):
            k = rng.integers(len(xs)); cx, cy = xs[k], ys[k]
            r = rng.integers(8, 14)
            d = np.hypot(x - cx, (y - cy) * 1.25) + 5 * azar(x // 3, y // 3, s + cx)
            m = p.a & (d < r + 3)
            dentro = np.pad(p.a, 3)[6:, 3:-3] & np.pad(p.a, 3)[:-6, 3:-3] & np.pad(p.a, 3)[3:-3, 6:] & np.pad(p.a, 3)[3:-3, :-6]
            m &= dentro
            q.pon(m, hx("1d1628")[0]); q.linea(m)
            q.rampa(m & (d < r + 1) & ((x - cx + 60) % 8 < 2), 1 + ((x - cx + 60) % 8 < 1), VIGA)
    alto = 12 if p.h < 80 else 26                                  # la maleza sube desde el suelo
    col = azar(x // 3, x * 0, s + 9)
    abajo = p.a[::-1].argmax(0)
    suelo = p.h - 1 - np.where(p.a.any(0), abajo, 0)
    hiedra(q, p.a & (y > suelo - alto * (.25 + col)), s + 4)
    hiedra(q, p.a & (azar(x // 7, y // 6, s + 5) > .93), s + 6)
    q.pon(p.a & (p.c == CONTORNO).all(-1) & q.a & (azar(x // 7, y // 6, s + 5) <= .93), CONTORNO)
    q.a &= p.a
    return q


# ── composición ──────────────────────────────────────────────────────────

def componer():
    rng = np.random.default_rng(1207)
    g, libre, via = suelo()
    acera = TIENDA[3] + CALLE
    cosas = []                                                    # (base, x, pieza, tipo)
    cuerpos = []                                                  # cajas de lo alto, para no taparse

    def fija(base, x, p, tipo="casa"):
        cosas.append((base, x, p, tipo))
        x0, x1 = int(x - p.w // 2), int(x + p.w // 2)
        if tipo == "casa":
            cuerpos.append((x0, base - p.h, x1, base))
        libre[max(base - (min(p.h, 38) if tipo == "casa" else 9), 0):max(base + 4, 0), max(x0 - 2, 0):max(x1 + 2, 0)] = False

    def tapa(x0, y0, x1, y1):
        """Cuánto se pisan dos cuerpos, sobre el más pequeño."""
        peor = 0
        for a0, b0, a1, b1 in cuerpos:
            s = max(0, min(x1, a1) - max(x0, a0)) * max(0, min(y1, b1) - max(y0, b0))
            peor = max(peor, s / min((x1 - x0) * (y1 - y0), (a1 - a0) * (b1 - b0)))
        return peor

    # plazas
    c = {n: v[:2] for n, v in PLAZAS.items()}
    x, y = c["fuente"]
    fija(158, x, academia(CASA)); fija(y + 18, x, fuente(), "fuente")
    fija(y + 2, x - 76, puesto(0), "p"); fija(y + 2, x + 76, puesto(1), "p")
    x, y = c["mercado"]
    fija(y + 8, x, pozo(MUEBLE), "p")
    for i, (dx, dy) in enumerate(((-72, 4), (-34, -22), (36, -24), (74, 2), (46, 38))):
        fija(y + dy, x + dx, puesto(i), "p")
    fija(y + 34, x - 48, trastos(1), "p"); fija(y + 30, x - 8, banco(MUEBLE), "p")
    x, y = c["arbol"]
    fija(y + 4, x, gran_arbol(CASA)); fija(y + 24, x - 34, banco(MUEBLE), "p"); fija(y + 24, x + 34, banco(MUEBLE), "p")
    x, y = c["piedras"]
    for i in range(9):
        a = i / 9 * 2 * np.pi + .35
        fija(int(y + 4 + 27 * np.sin(a)), int(x + 48 * np.cos(a)), menhir(i, 24 + (i * 7) % 11, MUEBLE), "p")
    circulo(g, x, y, 24)
    x, y = c["obelisco"]
    fija(y + 8, x, obelisco(MUEBLE), "fuente"); fija(y + 20, x - 34, banco(MUEBLE), "p"); fija(y + 20, x + 34, banco(MUEBLE), "p")
    ex, ey, erx, ery = ESTANQUE
    for i in range(11):                                            # se tiran los 11 dados: mueven todo lo que viene detrás
        a, k = rng.random() * 6.28, .35 + .45 * rng.random()
        if i > 5:
            continue
        cosas.append((int(ey + ery * k * np.sin(a)), int(ex + erx * k * np.cos(a)), nenufar(i), "agua"))

    # las plazas y el estanque se tienen que ver: cuentan como cuerpo
    cuerpos += [(a - rx + 8, b - ry - 6, a + rx - 8, b + ry - 4) for a, b, rx, ry in (*PLAZAS.values(), ESTANQUE)]

    # casas: cada una busca un sitio con hierba bajo los pies y calle ante la puerta
    # Pocas y con aire: de los sitios que salen se usan los de la villa por restaurar y los
    # que queden lejos de otra casa. Lo descartado se queda en claro de hierba.
    fijas = [(388, 232), (722, 247), (1088, 251), (627, 236)]
    centros = fijas + [(876, 158), (1230, 150)]
    huertos = 0
    tipos = ["cabana"] * 5 + ["picuda"] * 5 + ["seta"] * 3 + ["torre"] * 2 + ["huerto"]
    for _ in range(300):
        s, tipo = int(rng.integers(1, 999)), tipos[rng.integers(len(tipos))]
        tj, mu = TEJADOS[(0, 1, 3)[rng.integers(6) % 3]], MUROS[rng.integers(3)]
        if tipo == "cabana":
            p = cabana(s, int(rng.integers(66, 100)), tj, mu, CASA)
        elif tipo == "picuda":
            p = picuda(s, int(rng.integers(46, 68)), tj, mu, CASA)
        elif tipo == "torre":
            p = torre(s, int(rng.integers(28, 38)), int(rng.integers(44, 64)), tj, s % 2 == 0, k=CASA)
        elif tipo == "seta":
            p = seta(s, int(rng.integers(50, 82)), TEJADOS[[0, 2][s % 2]], CASA)
        else:
            p = huerto(s)
        for _ in range(320):
            x, y = int(rng.integers(-10, W + 10)), int(rng.integers(20, H + 70))
            x0, x1 = x - p.w // 2 + 4, x + p.w // 2 - 4
            if x0 < W and x1 > 0 and y < H:
                pie = libre[max(y - 18, 0):y + 3, max(x0, 0):x1]
                if not pie.size or not pie.all():
                    continue
                ante = via[min(y + 4, H - 1):y + 46, max(x - 8, 0):max(x + 8, 1)]
                if tipo != "huerto" and ante.size and ante.min() > 0:
                    continue
            elif y < H:
                continue
            if y > 500 and x1 > TIENDA[0] - CALLE and x0 < TIENDA[2] + CALLE and y - p.h < acera - 10:
                continue                                          # no asomar sobre la acera de la tienda
            cuerpo = via[max(y - p.h, 0):max(y - 18, 0), max(x0, 0):max(x1, 0)]
            if cuerpo.size and (cuerpo < 0).mean() > .3:
                continue                                          # ni tapar media calle
            if tapa(x0, y - p.h, x1, y) > .13:
                continue
            fija(y, x, p, "casa")
            if (x, y) not in fijas:
                lejos = min(np.hypot(x - a, (y - b) * 1.2) for a, b in centros)
                if lejos < (90 if tipo == "huerto" else 205) or (tipo == "huerto" and huertos >= 3):
                    cosas.pop()
                    break
                if tipo == "huerto":
                    huertos += 1
                else:
                    centros.append((x, y))
            if tipo != "huerto" and 0 < x < W - 8:                # caminito de losas hasta la calle
                for j in range(y + 5, min(y + 46, H - 5), 6):
                    if via[j, x] < 1:
                        break
                    k = x + (j // 6 % 2) * 3 - 1
                    g[j:j + 4, k - 4:k + 4] = hx("9a93ab")[0]; g[j, k - 4:k + 4] = hx("c0bacb")[0]
                    g[j + 4, k - 4:k + 4] = hx("35694c")[0]
                    libre[j - 2:j + 8, x - 9:x + 10] = False
            break

    # vegetación: arboledas de una sola especie, algún arbusto a su sombra y el resto, hierba
    arbol = [arbol_grande(f"tree_{n}", ARBOL) for n in ("oak", "pine", "cherry", "birch")]
    menudo = [arbusto(0), arbusto(1), arbusto(2), setitas()]
    for _ in range(7000):
        x, y = int(rng.integers(4, W - 4)), int(rng.integers(12, H + 10))
        bosque = np.sin(x / 83 + 1) + np.sin(y / 61 + x / 140)
        if bosque < .75 and rng.random() < .985:
            continue
        grande = rng.random() < .8
        p = arbol[int(x // 290 + y // 260 * 2) % 4] if grande else menudo[rng.integers(4)]
        w, h = (9, 8) if grande else (p.w // 2, 6)                # las copas sí se solapan
        z = libre[max(y - h, 0):y + 3, max(x - w, 0):x + w]
        if not z.size or not z.all() or (grande and 500 < y < acera + p.h - 14 and TIENDA[0] - CALLE < x < TIENDA[2] + CALLE):
            continue
        if grande and tapa(x - p.w // 2, y - p.h, x + p.w // 2, y) > .16:
            continue
        if not grande and rng.random() < .8:
            continue
        cosas.append((y, x, p, "arbol"))
        libre[max(y - h - 1, 0):y + 5, max(x - w - 2, 0):x + w + 2] = False

    # farolas: al borde de calles y plazas, sin compás fijo
    f, puestas = farola(MUEBLE), []
    tx0, ty0, tx1, ty1 = TIENDA
    for _ in range(6000):
        x, y = int(rng.integers(8, W - 8)), int(rng.integers(30, H - 4))
        en_tienda = tx0 - 8 < x < tx1 + 8 and ty0 - 6 < y < ty1 + 34
        en_plaza = any(((x - a) / rx) ** 2 + ((y - 14 - b) / ry) ** 2 < 1 for a, b, rx, ry in PLAZAS.values())
        if en_tienda or en_plaza or not -5 < via[y, x] < -2:
            continue
        if all(np.hypot(x - a, (y - b) * 1.3) > 150 for a, b in puestas):
            puestas.append((x, y)); cosas.append((y, x, f, "farola"))
    # frente a la tienda: cristales y puestos sueltos
    for i, (x, y) in enumerate(((408, 291), (1342, 287), (446, 562), (1322, 566))):
        cosas.append((y, x, cristales(i) if i % 3 else cristales(i, "234a55 4098aa 6dc2ca 92e8c0 f5ffe8"), "cristal"))
    for i, (x, y) in enumerate(((512, 290), (1128, 568))):
        cosas.append((y, x, puesto(i + 1), "p"))

    # el refugio va al final, con todo ya repartido: así no mueve ni un árbol
    huella(next(q for b, x, q, n in cosas if (x, b) == REFUGIO)); cosas.append((CORRAL[1], CORRAL[0], corral(), "corral"))
    cosas.sort(key=lambda c: c[0])
    capa = np.zeros((H, W, 3), np.uint8)
    agua = (g[:, :, None] == hx("4aa3c8 3a86b4 92d8ee")[None, None]).all(-1).any(-1)
    capa[agua, 1] = 1
    rota, dueno = g.copy(), np.zeros((H, W), int)                 # la misma villa, con lo que está en ruinas
    for n, (base, x, p, tipo) in enumerate(cosas):
        cual = next((i for i, (_, f) in enumerate(RUINAS.items()) if tipo != "arbol" and f(x, base, p)), -1)
        for z in (g, rota):
            if tipo != "agua":
                sombra(z, x, base, p.w * (.6 if tipo == "arbol" else 1.0))
            if tipo in ("farola", "cristal", "fuente") and (z is g or cual < 0):
                halo(z, x, base - 4, MAGIA[2] if tipo != "cristal" else hx("c89bff")[0], 20 if tipo != "fuente" else 48)
        if cual >= 0:
            marcado = np.zeros((H, W, 3), np.uint8); lleno = Pieza(p.w, p.h); lleno.c[:] = cual + 1; lleno.a = p.a
            pega(marcado, lleno, x, base); dueno[marcado[..., 0] > 0] = cual + 1
            if cual == 0:                                         # al apagarse, también pierde el resplandor
                yy, xx = np.ogrid[:H, :W]; dueno[(np.hypot(xx - x, (yy - base + 4) * 1.5) < 49) & (dueno == 0)] = 1
        pega(g, p, x, base)
        pega(rota, arruina(p, 40 + n % 97, list(RUINAS)[cual]) if cual >= 0 else p, x, base)
        marca(capa, p, x, base, tipo, n)
    print(f"villa: {sum(c[3] == 'casa' for c in cosas)} edificios, {len(puestas)} farolas, {len(cosas)} piezas")
    parches, sitios = {}, {}
    for i, n in enumerate(RUINAS):
        m = (g != rota).any(-1) & (dueno == i + 1)
        ys, xs = np.where(m); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        parches[n] = np.dstack([rota, m * 255]).astype(np.uint8)[y0:y1, x0:x1]; sitios[n] = (x0, y0, x1 - x0, y1 - y0)
    guion = datos(cosas) + "## Lo que está en ruinas: dónde va el parche villa_ruina_<id>.png.\nconst RUINAS: Dictionary = {" + \
        ", ".join(f'&"{n}": Rect2({", ".join(map(str, r))})' for n, r in sitios.items()) + "}\n"
    return g.repeat(2, 0).repeat(2, 1), capa, guion, parches


if __name__ == "__main__":
    Image.fromarray(componer()[0]).save("ciudad.png")
