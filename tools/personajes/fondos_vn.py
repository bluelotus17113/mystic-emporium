#!/usr/bin/env python3
"""Los fondos de los episodios: 640×360 puntos, pintados por código.

    python3 tools/personajes/fondos_vn.py [escena…]

El motor de luz está en luz_vn.py y las cosas que se repiten en cosas_vn.py. Aquí sólo la
composición. Los lados los tapan los personajes y los 72 puntos de abajo la caja de texto:
lo que cuenta la escena va en el centro y arriba.
"""
import pathlib
import sys
from math import cos, pi, sin
from multiprocessing import Pool

import cairo
import numpy as np
from PIL import Image

import maga_anime as A
from cosas_vn import *
from luz_vn import Escena

TODO = np.ones((H, W), bool)
COLORES = ("c8743c", "b8406a", "6b9a3c", "3c93ac", "7a56c0", "d0a03c", "a84848")


# --- Tomás: el cruce del camino, con el huerto al lado -------------------------
def camino():
    sol = (338, 166)
    f = Escena("e9a58c")
    c = cielo(f, ("4c3f78", "7a5490", "b5658c", "e58a7a", "f8b27a", "ffd795"), 200, sol, "fff0c0", 250, .5)
    nubes(f, 58, 62, ("6d4a80", "a5608a", "e58f84", "ffc79a", "fff0cc"), sol, 4, .12, 190, 30, .95, 150)
    nubes(f, 124, 20, ("a5608a", "dc8680", "ffbd8e", "fff0cc"), sol, 9, .22, 210, 12, .8, 165)
    f.propia[elipse(*sol, 20, 20)] = rgb("fff6d8")
    f.niebla = borroso(c, 12) * .55 + rgb("e89a88") * .45
    montes(f, [(120, 210, 66), (560, 220, 74)], 212, ("5c4a78", "7d6690"), ("5c4a78", "7d6690"), 3, .5, 0)
    loma(f, 204, 34, ("6c6a72", "8c8474"), 5, .46)
    loma(f, 222, 30, ("5f7556", "869462"), 8, .3)
    casas = ((30, 232, 34, 20, "e6c4a0", "8a5a92"), (74, 228, 27, 17, "d8b498", "4f7f86"), (112, 229, 22, 14, "e6c4a0", "a2605c"),
             (446, 227, 23, 14, "d8b498", "4f7f86"), (478, 230, 34, 22, "ecd0ac", "8a5a92"), (526, 227, 25, 16, "e0bc9c", "a2605c"), (566, 231, 32, 20, "ecd0ac", "4f7f86"))
    for i, (x, y, an, al, mu, te) in enumerate(casas):
        casa(f, x, y, an, al, mu, te, "ffdf8c", i, .2, .95)
        if i % 3 == 0:
            humo(f, x + an * .78, y - al - an * .7, 52, 9, "e8b0a0", i, .45)
    V = ("2f4a3c", "4f7440", "82994a", "c4b85c")
    T = ("4a3038", "805a50")
    for x, k, s in ((8, .62, 1), (146, .42, 2), (172, .34, 3), (436, .38, 4), (612, .6, 5)):
        arbol(f, x, 236, k, V, T, s, .18)
    loma(f, 240, 9, ("4d6a3c", "7f9448"), 12, .05, 200, .6)
    suelo = Y > 238
    # El camino baja del horizonte y se abre.
    u = np.clip((Y - 232) / (H - 232), 0, 1)
    eje = 336 + 22 * np.sin(u * 4.2) * (1 - u) - 30 * u
    an = 6 + 150 * u ** 1.25
    borde = np.abs(X - eje) / an + ruido(20, 6, 21, 4) * .1
    cam = (borde < 1) & (Y > 234)
    rod = np.exp(-((np.abs(X - eje) / an - .48) / .13) ** 2)
    tie = mezcla("96664e", "e0b07a", np.clip(.62 + .3 * ruido(40, 8, 22, 5) - .42 * rod, 0, 1))
    f.pon(cam, tie, n=(0, -.8, .6), alto=ruido(10, 4, 23, 4) * 1.1 - rod * 2.2)
    f.rincon((borde > .9) & (borde < 1.1) & suelo, 2, .45)
    g = np.random.default_rng(3)
    for _ in range(60):
        v = g.random()
        y = 246 + 110 * v
        x = 336 + 22 * sin((y - 232) / 128 * 4.2) * (1 - (y - 232) / 128) - 30 * (y - 232) / 128 + g.normal() * (10 + 70 * v)
        r = 1 + 2.6 * v * g.random()
        p = elipse(x, y, r * 1.5, r)
        f.sombra(p, 1, r * .8, 1, .5, cam)
        f.pon(p & cam, "b99a84", 1)
    # Huerto.
    hu = poli((-10, 254), (232, 246), (214, 262), (120, 370), (-10, 370))
    q = (Y - 246 + X * .035) / (1 + (Y - 246) * .012)
    sur = np.sin(q * .42 * pi * 2 / 6.2 * 1.05)
    f.pon(hu, mezcla("4c3036", "93604c", np.clip(.5 + .36 * sur + .25 * ruido(12, 5, 31, 4), 0, 1)), n=(0, -.8, .6), alto=sur * 2.6 + ruido(6, 4, 33, 3) * .9)
    cop, nabos = Copas(), []
    for i in range(7):
        y = 259 + i * i * 1.35 + i * 7.5
        k = .5 + i * .15
        for j in range(20):
            x = 4 + j * 15.5 * (k + .35) + (i % 2) * 6 + g.normal() * 1.4
            if x < 222 - (y - 250) * .95:
                nabos.append((x, y - x * .03, k))
    for x, y, k in nabos:
        m = elipse(x, y, 5 * k, 4 * k)
        f.sombra(m, -2, 2 * k, 1.5, .5)
        col = np.where((Y < y - .5 * k)[..., None], rgb("b0527e"), rgb("f2e4d4"))
        f.pon(m, col, 1.5 * k)
        for a in (-1, -.55, -.1, .35, .8):
            L_ = 11 * k * (.85 + .3 * g.random())
            cop.hoja(x + a * L_ * .5, y - 3 * k - L_ * .5, L_ * .55, 1.9 * k, rampa(V[1:], np.array([g.random()]))[0], (a, -.6, .6), pi / 2 + a * .8)
    cop.pon(f)
    campo = suelo & ~cam & ~hu
    f.sombra(caja(0, 0, 1, 1))
    hierba(f, campo, 5200, ("2f4f38", "54783e", "8ea04a", "d8c468"), 5, 238, ("ffe6b0", "f4a08c", "e8f0e0", "c890d8"), (2, 13))
    # Valla y letrero del cruce.
    for i in range(7):
        x, y, k = 452 + i * 33 + i * i * 2.2, 256 + i * 7 + i * i * 1.1, .72 + i * .12
        if i < 6:
            x2, y2, k2 = 452 + (i + 1) * 33 + (i + 1) ** 2 * 2.2, 256 + (i + 1) * 7 + (i + 1) ** 2 * 1.1, .72 + (i + 1) * .12
            for d in (23, 11):
                t = poli((x, y - d * k - 3 * k), (x2, y2 - d * k2 - 3 * k2), (x2, y2 - d * k2 + 2 * k2), (x, y - d * k + 2 * k))
                f.sombra(t, -5, 10 * k, 2, .3)
                madera(f, t, "6a4440", "b98562", i, rel=1)
        p = caja(x - 3.4 * k, y - 31 * k, 6.8 * k, 34 * k)
        f.proyecta(p, y + 2, .9, .8, 2, .4)
        madera(f, p, "5f3d3c", "b27e5e", i + 9, True)
        f.pon(elipse(x, y - 31 * k, 3.6 * k, 1.5 * k), "d8a478")
    p = caja(417, 188, 7, 72)
    f.proyecta(p, 259, .6, .7, 2, .45)
    madera(f, p, "5f3d3c", "b27e5e", 41, True, 2)
    for y, lado, s in ((196, 1, 5), (213, -1, 6)):
        t = poli(*[(420 + lado * a, y + b) for a, b in ((-10, 0), (30, 1), (38, 6), (30, 12), (-10, 12))])
        f.sombra(t, 2, 3, 1, .5)
        madera(f, t, "7c5344", "cf9a6c", s)
        for a in range(0, 24, 4):
            f.col[y + 5:y + 7, 420 + (a if lado > 0 else a - 26) + lado * 2] *= .45
    rama(f, -1, 3, ("1f2c34", "2f4438", "4a5c3c"), "2a2030", n=210, largo=150, caida=30)
    rama(f, 1, 8, ("1f2c34", "2f4438", "4a5c3c"), "2a2030", n=170, largo=120, caida=26)
    f.halo(*sol, 300, "ff9a5c", .34)
    f.halo(*sol, 70, "ffd890", .4)
    for a, k in ((-2.9, .05), (-2.55, .07), (-2.1, .05), (-1.1, .05), (-.7, .07), (-.3, .05)):
        ry = poli(sol, (sol[0] + 420 * cos(a), sol[1] + 420 * sin(a)), (sol[0] + 420 * cos(a + .1), sol[1] + 420 * sin(a + .1)))
        rayos(f, ry, "ffd08c", k, 6)
    return f.revela("6a5a8c", "ffb878", (0, -.55, .5), vin=.5, abajo="3a2430")


# --- Laúdez: el mostrador, con la tienda a media luz ----------------------------
def tienda(dia=False):
    """De noche. Con `dia`, la misma hace años: sol de la tarde y todo recién fregado."""
    f = Escena("2a2050")
    g = np.random.default_rng(4)
    # Pared de tablas con papel por encima.
    pap = mezcla("4e2f52", "6b4068", np.clip(.5 + .5 * ruido(60, 50, 2, 4), 0, 1))
    a, b = (X % 32) - 16, ((Y + 20 * ((X // 32) % 2)) % 40) - 20
    flo = np.abs(a) * 1.5 + np.abs(b) < 11 + 2 * np.cos(np.arctan2(b, a) * 4)
    pap = np.where(flo[..., None], pap * 1.32, pap) * np.where(np.abs(a) > 15, .8, 1)[..., None]
    f.pon(TODO, pap)
    # Ventana.
    vx, vy, van, val = 258, 22, 124, 138
    cri = caja(vx, vy, van, val)
    c = rampa(("6cb4e4", "a8d4ec", "f4e4c0", "ffd898") if dia else ("141a46", "263068", "44508e", "7a72a4"), (Y - vy) / val)
    f.pon(cri, (0, 0, 0))
    f.propia[cri] = c[cri]
    lu = (344, 52)
    for i in range(0 if dia else 34):
        x, y = int(g.integers(vx + 3, vx + van - 3)), int(g.integers(vy + 3, vy + 88))
        f.propia[y, x] += rgb("aab4ea") * (.3 + .7 * g.random())
    d = np.sqrt((X - lu[0]) ** 2 + (Y - lu[1]) ** 2)
    f.propia[cri] += (rgb("fff0c0" if dia else "8fa0e8") * (np.clip(1 - d / 62, 0, 1) ** 2 * .5)[..., None])[cri]
    me = (d < 13) & (dia | (np.hypot(X - lu[0] + 7, Y - lu[1] + 3) > 11))
    f.propia[me] = rgb("fff2cf")
    for i, (x, an, al) in enumerate(((262, 24, 22), (284, 21, 30), (306, 26, 20), (332, 22, 28), (354, 26, 21))):
        if dia:
            casa(f, x, 166, an, al, "f0d8b0", ("8a5cc4", "4a9a9c")[i % 2], "5a6a9a", i, .1, .2, puerta=False)
        else:
            casa(f, x, 166, an, al, "4a4a86", ("3a3470", "2f4674")[i % 2], "ffc860", i, .25, .9, puerta=False)
    f.pon(~cri & caja(vx - 8, vy + val - 2, van + 16, 30), pap)
    mar = caja(vx - 9, vy - 9, van + 18, val + 18) & ~cri
    f.sombra(mar | cri, 0, 5, 4, .5)
    madera(f, mar & (np.abs(X - 320) > 55), "54302c", "9a6244", 3, True, 3)
    madera(f, mar & (np.abs(X - 320) <= 62) | caja(vx - 9, vy - 9, van + 18, 9), "54302c", "9a6244", 4, rel=3)
    for q, dp in ((caja(317, vy, 6, val), True), (caja(vx, 78, van, 5), False)):
        f.sombra(q, 2, 2, 1, .3)
        madera(f, q, "54302c", "9a6244", 6, dp, 2)
    al = caja(vx - 18, vy + val + 7, van + 36, 9)
    f.sombra(al, 0, 7, 3, .6)
    madera(f, al, "60382f", "b0744e", 8)
    # Tiestos en el alféizar.
    for x, k, s in ((270, .9, 1), (372, .8, 2)):
        m = poli((x - 9 * k, 153), (x + 9 * k, 153), (x + 6.5 * k, 168), (x - 6.5 * k, 168))
        f.pon(m, "b4624a", 3)
        f.pon(caja(x - 10 * k, 151, 20 * k, 4), "cf7a58", 1)
        co = Copas()
        for _ in range(46):
            an_ = -pi * g.random()
            r = 15 * k * g.random() ** .6
            co.hoja(x + cos(an_) * r, 151 + sin(an_) * r * 1.15, 3.2, 1.7, rampa(("26443c", "4a7a4a", "8fb45c"), np.array([g.random()]))[0], (cos(an_), sin(an_), .5), an_)
        co.pon(f)
    # Cortinas recogidas.
    for s in (-1, 1):
        x = 320 + s * 76
        m = Trazo().curva([(x - 20, 8, 1), (x + 20, 8, 1), (x + 20 - (s > 0) * 6, 70), (x + 12 + (s < 0) * 4, 118), (x + 18, 176, 1), (x - 18, 176, 1), (x - 12 - (s > 0) * 4, 118), (x - 20 + (s < 0) * 6, 70)]).m
        f.sombra(m, 4 * -s, 5, 4, .55)
        tela(f, m, "a02e5c", 9, 5 + s)
        f.rincon(caja(x - 18, 112, 36, 8), 3, .6, m)
        f.pon(elipse(x, 117, 15, 4), "e0b050", 2, pulido=.6)
        for i in range(-3, 4):
            f.pon(caja(x + i * 4, 120, 2, 8), "e0b050", 1, pulido=.4)
    bar = caja(218, 4, 204, 5)
    f.sombra(bar, 0, 4, 2, .5)
    metal(f, bar, "c89448", 2)
    for x in (217, 423):
        metal(f, elipse(x, 6, 6, 6), "c89448", 3)
    # Estanterías llenas.
    for x0, s in ((14, 1), (448, 2)):
        an = 178
        cue = caja(x0, 14, an, 206)
        f.sombra(cue, 4 if x0 < 300 else -4, 6, 6, .6)
        madera(f, cue, "4a2a2c", "8a543e", s, de_pie=True, rel=4)
        cor = caja(x0 - 5, 8, an + 10, 10)
        f.sombra(cor, 0, 4, 2, .6)
        madera(f, cor, "60382f", "ae724c", s + 2, rel=3)
        for i in range(3):
            y = 84 + i * 62
            hue = caja(x0 + 9, y - 52, an - 18, 52)
            madera(f, hue, "2c1a2a", "4e3038", s + i, True, 0)
            f.rincon(caja(x0 + 4, y - 58, an - 8, 15), 7, .95, hue)
            f.rincon((caja(x0 + 2, y - 52, 12, 52) | caja(x0 + an - 14, y - 52, 12, 52)), 5, .7, hue)
            x = x0 + 15
            while x < x0 + an - 20:
                w = g.random()
                col = COLORES[int(g.integers(7))]
                if w < .36:
                    for _ in range(int(g.integers(2, 6))):
                        a_, h_ = int(g.integers(5, 9)), int(g.integers(24, 38))
                        if x + a_ > x0 + an - 12:
                            break
                        cc = COLORES[int(g.integers(7))]
                        f.sombra(caja(x, y - h_, a_, h_), 2, 2, 2, .5, hue)
                        libro(f, x, y, a_, h_, rgb(cc) * .72, int(x))
                        x += a_
                    x += 5
                else:
                    k = .95 + .45 * g.random()
                    tp = int(g.integers(3))
                    f.sombra(elipse(x + 8 * k, y - 9 * k, 8 * k, 10 * k), 3, 2, 3, .6, hue)
                    frasco(f, x + 8 * k, y, k, col, tp, .4 + .5 * g.random(), .28)
                    f.halo(x + 8 * k, y - 7 * k, 15, col, .10)
                    x += 17 * k + 2
            bal = caja(x0 + 5, y, an - 10, 7)
            f.sombra(bal, 0, 5, 3, .7)
            madera(f, bal, "60382f", "b0744e", s + i + 5, rel=2)
    # Manojos colgando de la viga.
    for x, s, cc in ((212, 1, ("3c4a34", "6a7a40", "a8a858")), (428, 2, ("4a3a5c", "8a62a4", "c4a0d4"))):
        co = Copas()
        f.pon(caja(x, 0, 1, 20), "c8a878")
        for _ in range(60):
            v = g.random()
            co.hoja(x + g.normal() * (2 + 6 * v), 18 + 34 * v, 1.6, 4.4, rampa(cc, np.array([g.random()]))[0], (g.normal() * .6, -.1, .8), g.normal() * .25)
        co.pon(f)
        f.pon(caja(x - 3, 17, 7, 4), "c8a878", 1)
    vig = caja(0, 0, W, 5)
    f.sombra(vig, 0, 6, 4, .7)
    madera(f, vig, "3c2428", "6e4438", 12, rel=3)
    # Apliques con vela.
    for x in (236 - 23, 404 + 23):
        f.pon(elipse(x, 100, 7, 10), "b07c3c", 3, pulido=.8)
        m = Trazo().linea([(x, 104), (x, 114), (x, 110)], 3).m
        metal(f, m | caja(x - 8, 99, 16, 3), "c89448", 1)
        vela(f, x, 99, .95, 15, 0 if dia else 1, 105)
    # Mostrador.
    zoc = caja(0, 212, W, 30)
    f.rincon(caja(0, 222, W, 20), 9, .85)
    fre = caja(0, 262, W, 98)
    madera(f, fre, "4c2b2c", "84503c", 21, rel=0)
    f.rincon(caja(0, 256, W, 18), 8, .95, fre)
    for i in range(6):
        x = 12 + i * 106
        q = caja(x, 282, 88, 70)
        f.pon(caja(x - 4, 278, 96, 78), "6c4034", 2)
        madera(f, q, "3e242a", "74463a", 30 + i, True, 3, bulto=-1)
        madera(f, caja(x + 9, 291, 70, 52), "50302e", "8e5842", 40 + i, True, 4)
    tap = poli((0, 228), (W, 228), (W, 258), (0, 258))
    madera(f, tap, "75442f", "c08352", 24, rel=0, n=(0, -.85, .55), pulido=.5)
    madera(f, caja(0, 258, W, 8), "60362c", "a86c48", 25, rel=3)
    f.pon(caja(0, 257, W, 1), "e0a670")
    f.propia += rgb("3a4a90") * (borroso(caja(vx + 4, 232, van - 8, 20).astype(np.float32), 9) * tap * .2)[..., None]
    # Lo que hay encima: dos frascos que brillan, libro abierto, balanza y vela.
    def puesto(m, k=.6):
        f.sombra(m, 0, 2, 2, k, tap)
    for x, col, tp, k in ((304, "46d0d8", 0, 1.65), (344, "f0609c", 1, 1.55)):
        f.sombra(elipse(x, 249, 15, 4), 0, 1, 2, .7, tap)
        frasco(f, x, 249, k, col, tp, .8, .4)
        f.halo(x, 238, 46, col, .34)
        f.foco(x, 236, 16, 34, col, .7)
        re = elipse(x, 254, 9, 3) & tap
        f.propia[re] += rgb(col) * .22
    li = elipse(238, 250, 32, 5)
    f.sombra(li, 0, 2, 2, .7, tap)
    f.pon(poli((206, 250), (238, 253), (270, 250), (266, 237), (238, 240), (210, 237)), "7a3050", 1)
    for s in (-1, 1):
        q = Trazo().curva([(238, 251, 1), (238 + s * 16, 246), (238 + s * 29, 248, 1), (238 + s * 25, 235, 1), (238 + s * 13, 234), (238, 239, 1)]).m
        f.pon(q, "f0dcb4", 0, n=(s * .25, -.75, .6))
        for i in range(4):
            f.col[240 + i * 2, 238 + (6 if s > 0 else -20) + i:238 + (20 if s > 0 else -6) - i] *= .62
    m = Trazo().linea([(400, 252), (400, 214)], 3).linea([(380, 219), (400, 214), (420, 217)], 2).m | elipse(400, 252, 11, 3)
    f.sombra(elipse(400, 252, 14, 4), 0, 1, 2, .6, tap)
    metal(f, m, "d0a050", 1)
    for x, y in ((380, 236), (420, 234)):
        f.pon(Trazo().linea([(x, y - 17), (x - 8, y)], 1).linea([(x, y - 17), (x + 8, y)], 1).m, "d8b468")
        metal(f, elipse(x, y + 1, 10, 3.4) & (Y > y - 1), "d0a050", 1)
    f.sombra(elipse(456, 252, 10, 3), 0, 1, 2, .6, tap)
    metal(f, elipse(456, 251, 12, 3.4), "b88844", 1)
    vela(f, 456, 250, 1.25, 17, 0 if dia else 1.1, 120)
    # Luna entrando por la ventana.
    for a, k in ((0, .10), (62, .08)):
        rayos(f, poli((vx + 4 + a, vy), (vx + 56 + a, vy), (vx + 6 + a * .8, 258), (vx - 70 + a * .8, 258)), "ffd48a" if dia else "7088e0", k * (2.2 if dia else 1), 5)
    f.foco(330, 70, 60, 120, "ffdca0" if dia else "6c84e0", 1.5 if dia else .55)
    for _ in range(44):
        x, y = int(g.integers(190, 440)), int(g.integers(40, 226))
        f.suma[y, x] += rgb("fff0c0" if dia else "c8c0ff") * (.3 if dia else .16)
    if dia:
        f.foco(300, 250, 60, 190, "ffc888", .8)
        return f.revela("a88a94", "ffdfae", (.1, -.35, .9), vin=.34, abajo="7a5038")
    return f.revela("4c4072", vin=.5, abajo="301c20")

def tienda_antes():
    return tienda(True)


# --- Nilo: los tejados, de noche ---------------------------------------------------
def tejado(estrella=False):
    """Con `estrella`, la del emporio colgada en su mástil: la noche se vuelve de oro."""
    lu = (322, 74) if not estrella else (560, 46)
    f = Escena("3a4484")
    c = cielo(f, ("0f1236", "1b2154", "2c3572", "465092", "6a6aa8"), 232, lu, "7f92e0", 230, .5)
    estrellas(f, 190, 190, 3)
    nubes(f, 92, 46, ("20265a", "3a437e", "6a76b4", "b4bce4", "eef0ff"), lu, 6, .16, 170, 26, .9, 190)
    nubes(f, 178, 26, ("232a60", "39427e", "5f69a8", "8f98cc"), lu, 12, .1, 240, 16, .85, 226)
    d = np.sqrt((X - lu[0]) ** 2 + (Y - lu[1]) ** 2) * (1.9 if estrella else 1)
    me = d < 37
    cr = ruido(17, 15, 8, 4)
    f.propia[me] = (rampa(("b8b4cc", "e6dfd6", "fff8e2"), .72 - .3 * (cr > .25) + .2 * cr + (lu[0] - X + lu[1] - Y) / 130) * .84)[me]
    f.halo(*lu, 118, "8a9cec", .2)
    f.niebla = borroso(c, 14)
    montes(f, [(90, 190, 60), (560, 220, 74), (330, 200, 40)], 236, ("2c3470", "3a4484"), ("2c3470", "3a4484"), 5, .5, 0, 1)
    loma(f, 226, 24, ("20285a", "303a72"), 4, .3)
    g = np.random.default_rng(6)
    M = ("6a6490", "78648c", "606a90")
    T = ("3c3a80", "4f3478", "2d5272", "5c3a70")
    for fila, (y0, n, a0, fg) in enumerate(((236, 15, 30, .34), (254, 12, 42, .18), (280, 9, 60, .04))):
        x = -14 - fila * 9
        i = 0
        while x < W + 10:
            an = a0 * (.85 + .4 * g.random())
            if not (fila == 2 and 268 < x + an * .5 < 372):
                y = y0 + g.integers(-3, 4)
                if g.random() < .3 and fila:
                    arbol(f, x + an + 4, y + 2, .5 + fila * .16, ("16283c", "254458", "3a6068", "5c8078"), ("2c2440", "4a3c58"), int(x) % 50, fg)
                casa(f, x, y, an, an * .62, M[int(g.integers(3))], T[int(g.integers(4))], "ffc65c", int(x * 3) % 97, fg, .95 if estrella or g.random() < .7 else 0, puerta=False)
                if g.random() < .6:
                    f.halo(x + an * .28, y - an * .36, an * .6, "ffa850", .22)
                if g.random() < .4:
                    humo(f, x + an * .78, y - an * 1.25, 46, 8, "7c84bc", i, .5)
            x += an + 3 + g.integers(0, 9)
            i += 1
    f.velo(.34 * np.exp(-((Y - 244) / 13) ** 2) * (.6 + .6 * ruido(120, 12, 31, 3)))
    # El tejado propio: hiladas de tejas redondas, brillando con la luna.
    cum = Y > 274
    f.rincon(caja(0, 262, W, 16), 6, .8)
    f.pon(cum, "2a1c4c", n=(0, -.6, .8))
    t, nn = Trazo(), Trazo()
    for i in reversed(range(-1, 10)):      # de abajo arriba: cada hilada pisa a la siguiente
        al = 9 + i * 2.1
        y = 270 + i * 8 + i * abs(i) * .72
        an = 17 + i * 2.6
        for j in range(-1, int(W / an) + 2):
            x = j * an + (i % 2) * an / 2 + (320 % an)
            v = .8 + .4 * g.random()
            c0 = rgb(("7a4cb8", "6c42a8", "8856c0", "5f3c98")[int(g.integers(4))]) * v
            t.elipse(x, y + al * .2, an * .53, al * 1.18, rgb("20143c"))
            nn.elipse(x, y + al * .2, an * .53, al * 1.18, (.5, .5, 1))
            for q in range(6):
                u = (q - 2.5) / 3
                t.elipse(x + u * an * .34, y - al * .05, an * .13, al * (1.05 - .5 * u * u), c0 * (1 - .05 * q))
                nn.elipse(x + u * an * .34, y - al * .05, an * .13, al * (1.05 - .5 * u * u), (.5 + u * .42, .22, .8))
    cc, m = t.leer()
    f.pon(m & (Y > 272), cc * (1 + .14 * ruido(8, 8, 5, 3))[..., None], n=nn.leer()[0] * 2 - 1, pulido=.45)
    musgo = m & (Y > 280) & (ruido(50, 26, 44, 4) > .52)
    f.col[musgo] = f.col[musgo] * .4 + rgb("3f6a58") * .6
    cab = caja(0, 268, W, 9)
    f.sombra(cab, 0, 5, 3, .6)
    f.pon(cab, rgb("8a5cc4") * (.9 + .2 * ruido(20, 5, 2, 3))[..., None], 4, pulido=.5)
    for x in range(6, W, 27):
        f.pon(caja(x, 267, 3, 11), "5f3c98", 1)
        f.sombra(caja(x, 268, 3, 9), 2, 1, 1, .4, cab)
    if estrella:
        _estrella(f, 322, 120)
        return f.revela("5a4a80", "ffdc9a", (0, -.7, .5), vin=.4, abajo="4a3050")
    # Farolillo, manta y tazón: aquí se viene a mirar.
    f.sombra(elipse(320, 270, 17, 4), 0, 2, 2, .6)
    m = caja(306, 222, 28, 46)
    metal(f, caja(303, 264, 34, 6) | poli((302, 226), (338, 226), (328, 214), (312, 214)) | caja(316, 207, 8, 8), "8a6a58", 2)
    f.pon(caja(308, 226, 24, 38), rampa(("ff9a3c", "ffd070", "fff0b8", "ffc458"), (Y - 226) / 38), luz=1.)
    metal(f, Trazo().linea([(320, 207), (311, 200), (320, 194), (329, 200), (320, 207)], 2).m, "b88a64", 1)
    metal(f, caja(305, 226, 3, 38) | caja(332, 226, 3, 38) | caja(319, 226, 2, 38) | caja(305, 243, 30, 2), "6a4c50", 1)
    llama(f, 320, 259, 1.1)
    f.foco(320, 244, 34, 92, "ffa450", 1.6)
    f.halo(320, 244, 92, "ff9a48", .34)
    f.halo(320, 244, 34, "ffd080", .4)
    # Chimenea grande a un lado y banderines al otro.
    sillares(f, 566, 176, 54, 104, "5a4c74", "8a7a9c", 4, 18, 10, "342a50")
    cb = caja(560, 166, 66, 12)
    f.sombra(cb, 0, 5, 3, .6)
    piedra(f, cb, "6a5a84", "9a8aac", 3)
    for x in (576, 600):
        f.pon(caja(x - 7, 148, 14, 19), "9c5a5c", 4)
        f.pon(caja(x - 9, 146, 18, 5), "b87068", 2)
        humo(f, x, 147, 120, 19, "9aa2d4", x, .42)
    hilo = [(0, 196), (70, 222), (150, 236), (232, 226), (304, 212)]
    f.pon(Trazo().linea(hilo, 1).m, "c8b890")
    for i in range(13):
        x = 14 + i * 22
        y = np.interp(x, [p[0] for p in hilo], [p[1] for p in hilo]) + 2
        q = poli((x - 6, y), (x + 6, y), (x, y + 13))
        f.pon(q, ("c84a6a", "d8a040", "4a9a9c", "8a5cc4")[i % 4], 1, n=(sin(i), -.2, .8))
    f.halo(322, 300, 420, "4a5cc0", .10, 130)
    return f.revela("3c437e", "8494d8", (0, -.75, .5), vin=.45)


def _estrella(f, x, y):
    """La del Emporio: cinco puntas, facetada, en lo alto del tejado."""
    g = np.random.default_rng(5)
    madera(f, caja(x - 4, y + 30, 8, 146), "4a2f3c", "9a6a4c", 7, True, 3)
    metal(f, caja(x - 9, y + 36, 18, 5) | caja(x - 12, 262, 24, 8), "d8a850", 2)
    for a in np.arange(0, 2 * pi, pi / 8):
        la = 700
        b = a + .11
        rayos(f, poli((x, y), (x + la * cos(b - .045), y + la * sin(b - .045)), (x + la * cos(b + .045), y + la * sin(b + .045))), "ffdc90", .12, 4)
    P = [(x + (46 if i % 2 == 0 else 19) * sin(i * pi / 5), y - (46 if i % 2 == 0 else 19) * cos(i * pi / 5)) for i in range(10)]
    f.pon(poli(*[(x + (a - x) * 1.1, y + (b - y) * 1.1) for a, b in P]), "c8783c", luz=.7)
    for i in range(10):
        c = ("fff0b0", "f4b840")[i % 2]
        f.pon(poli((x, y), P[i], P[(i + 1) % 10]), c, 0, luz=.62)
    f.foco(x, y + 90, 60, 260, "ffc870", 1.8)
    f.halo(x, y, 300, "ffb050", .26)
    f.halo(x, y, 100, "ffb850", .22)
    for _ in range(90):
        a, r = g.random() * 2 * pi, 50 + 190 * g.random()
        px, py = int(x + r * cos(a)), int(y + r * .8 * sin(a))
        if 1 < px < W - 2 and 1 < py < H - 2:
            f.suma[py, px] += rgb("ffe9b0") * (.4 + .6 * g.random())
            if g.random() < .25:
                f.suma[py - 1:py + 2, px] += rgb("ffe9b0") * .4
                f.suma[py, px - 1:px + 2] += rgb("ffe9b0") * .4


def estrella():
    return tejado(True)


# --- La maga: el desván --------------------------------------------------------------
def desvan():
    """Lluvia en la ventana redonda. Ella se pone a la izquierda; lo demás, al centro y a la derecha."""
    f = Escena("2c3050")
    g = np.random.default_rng(11)
    # Ventana redonda, con lluvia.
    vx, vy, r = 344, 96, 50
    cr = elipse(vx, vy, r, r)
    mar = elipse(vx, vy, r + 10, r + 10) & ~cr
    f.pon(cr, (0, 0, 0))
    c = rampa(("7c94b8", "a4b8cc", "c8d4d8", "a8bcc0"), (Y - vy + r) / (2 * r))
    c = c * (1 + .12 * ruido(50, 20, 4, 4))[..., None]
    f.propia[cr] = c[cr] * .92
    for i, (x, an, al) in enumerate(((296, 24, 15), (322, 22, 20), (346, 26, 16), (374, 22, 20))):
        q = casa(f, x, 148, an, al, "98a0b0", ("70708c", "6a8290")[i % 2], "ffd088", i, .62, .8, puerta=False)
    for _ in range(70):
        x, y, l = vx - r + g.random() * 2 * r, vy - r + g.random() * 2 * r, int(4 + 7 * g.random())
        m = Trazo().linea([(x, y), (x - l * .25, y + l)], 1).m & cr
        f.suma[m] += .16
    # La pared, por encima de lo que se salga del cristal.
    f.propia[~cr] = 0
    madera(f, ~cr, "54404c", "94746a", 2, rel=0)
    for y in range(0, 250, 21):
        f.col[caja(0, y, W, 1) & ~cr] *= .5
        f.rincon(caja(0, y, W, 3) & ~mar & ~cr, 2, .35)
    f.sombra(mar | cr, 0, 6, 5, .6)
    madera(f, mar, "4a2f34", "a8745a", 5, rel=4)
    for q, d in ((caja(vx - 2, vy - r, 5, 2 * r), True), (caja(vx - r, vy - 2, 2 * r, 5), False)):
        madera(f, q & cr, "4a2f34", "a8745a", 6, d, 2)
    f.pon(caja(vx - 48, vy + r + 8, 96, 7), "a8745a", 2)
    # El tejado baja por los dos lados, con sus vigas.
    for s in (-1, 1):
        x0 = 320 + s * 330
        te = poli((320 + s * 92, -4), (x0, 196), (x0, -4))
        f.sombra(te, -4 * s, 6, 8, .6)
        madera(f, te, "3c2c3c", "6c5058", 8 + s, rel=0, n=(-s * .4, .5, .7))
        for k in range(4):
            a = 92 + k * 74
            v = poli((320 + s * a, -4), (320 + s * (a + 13), -4), (320 + s * (a + 130), 190 - k * 8), (320 + s * (a + 114), 190 - k * 8)) & te
            f.sombra(v, -4 * s, 5, 3, .5)
            madera(f, v, "54363a", "9a6c56", 12 + k, True, 3)
        ca = poli((320 + s * 84, -4), (320 + s * 98, -4), (x0 + s * 8, 206), (x0 - s * 6, 206))
        f.sombra(ca, -4 * s, 6, 4, .6)
        madera(f, ca, "5f3d3c", "b27e5e", 16 + s, rel=3)
    vig = caja(0, 0, W, 14)
    f.sombra(vig, 0, 8, 5, .6)
    madera(f, vig, "4a3034", "94644e", 20, rel=4)
    # Suelo de tablas, en fuga.
    su = Y > 246
    u = (X - 330) / (Y - 190 + 1e-3)
    t_ = np.floor(u * 3.2)
    madera(f, su, "5c3c38", "a87456", 22, True, 0, n=(0, -.85, .5), pulido=.3)
    f.col[su] *= (.84 + .3 * np.random.default_rng(3).random(64)[(t_.astype(int)) % 64])[su][:, None]
    f.col[su & (np.abs(u * 3.2 - t_) < .05)] *= .45
    f.rincon(caja(0, 240, W, 12), 6, .7)
    madera(f, caja(0, 236, W, 11), "4a3034", "94644e", 21, rel=2)
    # La viga de las alturas: rayitas a lápiz, y las tres últimas más claras.
    p = caja(262, 10, 24, 250)
    f.sombra(p, 5, 3, 5, .6)
    madera(f, p, "7a5040", "cf9a6c", 31, True, 4)
    for i, y in enumerate((222, 212, 203, 193, 184, 175, 165, 156, 148, 141)):
        f.pon(caja(265, y, 12 + (i % 2) * 2, 2), "3a2230")
        f.pon(caja(280, y - 1, 3, 2), "7a3050")
    for i, y in enumerate((134, 128, 123)):
        f.pon(caja(265, y, 11, 2), "a02b63", luz=.12)
        f.pon(caja(279, y - 1, 2, 3) | caja(282, y - 1, 2, 1), "a02b63")
    # La cama, hecha.
    f.sombra(elipse(486, 300, 120, 16), 0, 4, 6, .7)
    for x, al in ((392, 74), (578, 92)):
        q = caja(x, 292 - al, 11, al + 8)
        f.sombra(q, -3, 3, 3, .5)
        madera(f, q, "54302c", "b0744e", x, True, 3)
        metal(f, elipse(x + 5, 290 - al, 7, 7), "d8a850", 3)
    for y, x0, x1 in ((222, 398, 400), (210, 520, 584)):
        madera(f, caja(x0, y, x1 - x0 + 2, 9), "54302c", "9a6244", y)
    cab = Trazo().curva([(524, 262, 1), (524, 214), (552, 202), (580, 214), (580, 262, 1)]).m
    madera(f, cab, "60382f", "b0744e", 33, True, 3)
    col = caja(398, 250, 184, 36)
    f.sombra(col, 0, 4, 3, .6)
    f.pon(col, "e8dcc8", 4)
    al_ = Trazo().curva([(520, 252), (526, 236), (552, 232), (576, 238), (580, 252), (550, 258)]).m
    f.sombra(al_, -3, 3, 3, .4)
    f.pon(al_, "f4ecdc", 6)
    man = Trazo().curva([(396, 250, 1), (400, 241), (450, 237), (516, 241), (524, 250, 1), (524, 290), (500, 299), (470, 292), (440, 300), (414, 293), (396, 296, 1)]).m
    f.sombra(man, 0, 4, 3, .6)
    i_, j_ = np.floor((X - 396) / 16).astype(int), np.floor((Y - 236) / 13).astype(int)
    paleta = np.stack([rgb(c_) for c_ in ("a02b63", "6a4ab0", "3f8a94", "d89a44", "e4cfa8", "5f8a4a")])
    f.pon(man, paleta[(i_ * 5 + j_ * 7 + (i_ * j_) % 3) % 6], 7, alto=ruido(18, 10, 5, 3) * 1.5)
    cos_ = man & (((X - 396) % 16 < 1) | ((Y - 236) % 13 < 1))
    f.col[cos_] = f.col[cos_] * .5 + .3
    # Percha con el sombrerito, y un osito a los pies.
    madera(f, caja(424, 148, 88, 7), "54302c", "b0744e", 35)
    for x in (438, 468, 498):
        metal(f, caja(x - 1, 153, 3, 9) | elipse(x, 162, 3, 3), "d8a850", 1)
    so = Trazo().curva([(454, 186, 1), (460, 168), (466, 152), (478, 147, 1), (475, 154), (479, 160, 1), (481, 170), (488, 186, 1)]).m
    al2 = Trazo().curva([(438, 192), (452, 185), (471, 183), (484, 184, 1), (486, 189), (491, 187, 1), (493, 192), (498, 190, 1), (494, 194), (486, 195, 1), (471, 196), (452, 195)]).m
    for m, cc in ((so, "5a68b0"), (al2, "6674bc")):
        f.sombra(m, 4, 5, 3, .5)
        f.pon(m, cc, 4)
    f.pon(caja(455, 180, 33, 5) & so, "e0b050", 1)
    # Baúl, libros y telarañas.
    ba = caja(300, 256, 62, 34)
    f.sombra(ba, 5, 5, 4, .6)
    madera(f, ba, "4a2c38", "8a5448", 40, rel=3)
    ta = Trazo().curva([(298, 258, 1), (300, 244), (331, 238), (362, 244), (364, 258, 1)]).m
    madera(f, ta, "54323c", "9a6050", 41, rel=5)
    for x in (308, 348):
        metal(f, caja(x, 242, 5, 47), "c89448", 1)
    metal(f, caja(326, 255, 10, 11), "d8a850", 2)
    for i, (c_, an, x) in enumerate((("a84848", 34, 312), ("3c93ac", 30, 316), ("d0a03c", 26, 314))):
        q = caja(x, 234 - i * 6, an, 6)
        f.sombra(q, 2, 2, 1, .4)
        f.pon(q, c_, 1)
        f.pon(caja(x + an - 2, 235 - i * 6, 2, 4), "f0e4c8")
    for i in range(5):
        f.suma[Trazo().linea([(640, 200 - i * 9), (612 - i * 7, 176 - i * 2)], 1).m] += .08
    # La luz gris de la ventana, en el suelo.
    rayos(f, poli((vx - 44, vy), (vx + 44, vy), (vx + 30, 330), (vx - 120, 330)), "a8c0e0", .13, 7)
    f.foco(vx, vy + 20, 70, 190, "b4c8e8", 1.5)
    f.foco(520, 150, 70, 120, "ffc890", .5)
    for _ in range(60):
        f.suma[int(g.integers(60, 290)), int(g.integers(250, 440))] += .14
    return f.revela("5c5670", "9aa4c8", (-.1, -.5, .8), vin=.42, abajo="3c2c34")


# --- La maga: la plaza, al anochecer ---------------------------------------------------
def plaza(dia=False):
    f = Escena("b8d0e4" if dia else "8a6a9c")
    sol = (430, 40) if dia else (320, 190)
    c = cielo(f, ("4c98dc", "7cbcec", "b4dcf0", "e8f0e0") if dia else ("2a2c62", "4a4484", "80609c", "c07c9c", "f0a890"), 218, sol, "fff8d8" if dia else "ffc890", 240, .4)
    if not dia:
        estrellas(f, 90, 110, 8)
    nubes(f, 70, 30, ("9ab8dc", "c8dcf0", "eef6fc", "ffffff") if dia else ("3c3c74", "6a5a94", "a8789c", "e0a0a0"), sol, 5, .14, 190, 24, .85, 170)
    f.niebla = borroso(c, 12) * .7 + rgb("c8dce8" if dia else "9a78a4") * .3
    mo = ("7c94b8", "9cb8c0") if dia else ("4c4480", "6a5c94")
    montes(f, [(110, 210, 60), (540, 220, 70)], 220, mo, mo, 3, .5, 0)
    g = np.random.default_rng(9)
    M, T = ("d8b49c", "e0c0a4", "ccaaa0"), ("7a50b4", "3f7c8c", "9a5470", "6a4ca0")
    for fila, (y, a0, fg) in enumerate(((228, 30, .3), (246, 52, .08))):
        x = -12 - fila * 14
        while x < W + 8:
            an = a0 * (.85 + .4 * g.random())
            if not (fila and 196 < x + an / 2 < 444):
                casa(f, x, y + g.integers(-2, 3), an, an * .64, M[int(g.integers(3))], T[int(g.integers(4))], "6a7ab0" if dia else "ffd070", int(x * 7) % 89, fg, .1 if dia else .95)
                if fila and not dia:
                    f.halo(x + an * .3, y - an * .36, an * .55, "ffb060", .22)
            x += an + 4 + g.integers(0, 10)
    for x, k, s in ((206, .62, 2), (446, .58, 5)):
        arbol(f, x, 250, k, ("2f4a4c", "4c7458", "86a05c", "d0b868"), ("4a3038", "7a5450"), s, .05)
    # Empedrado en corro alrededor de la fuente.
    su = Y > 244
    cx, cy = 320, 282
    rr = np.sqrt((X - cx) ** 2 + ((Y - cy) * 3.1) ** 2)
    an_ = np.arctan2((Y - cy) * 3.1, X - cx)
    an0 = np.floor(rr / 19)
    n_ = np.maximum(6, np.floor(an0 * 5.2))
    q = an_ / (2 * pi) * n_ + (an0 % 2) * .5
    tono = np.random.default_rng(4).random((64, 128))[an0.astype(int) % 64, np.floor(q).astype(int) % 128]
    junta = ((rr / 19) % 1 < .1) | (np.abs(q - np.round(q)) * 2 * pi * rr / n_ < .9)
    f.pon(su, mezcla("7c6a8c", "b8a0a8", np.clip(.25 + .5 * tono + .25 * ruido(30, 9, 6, 4), 0, 1)) * np.where(junta, .6, 1)[..., None],
          n=(0, -.85, .5), alto=np.where(junta, -1.2, tono * .8), pulido=.35)
    # La fuente: pilón, dos platos y el chorro.
    f.sombra(elipse(cx, 292, 128, 22), 0, 4, 6, .6)
    pi_ = elipse(cx, 284, 112, 24) | caja(cx - 112, 262, 224, 22)
    sillares(f, cx - 112, 258, 224, 52, "6f6484", "bcaab8", 5, 26, 13, "3c3250", mascara=pi_ | elipse(cx, 262, 112, 22))
    f.n[pi_] = np.stack([(X - cx) / 112 * .9, np.full_like(X, .1), np.full_like(X, .7)], 2)[pi_]
    bor = elipse(cx, 260, 116, 23)
    f.sombra(bor, 0, 5, 3, .6)
    piedra(f, bor, "9a8aa4", "dccac8", 7, n=(0, -.7, .7))
    ag = elipse(cx, 260, 102, 18)
    f.rincon(~ag & bor, 3, .4)
    on = ruido(40, 4, 3, 3)
    f.pon(ag, mezcla("3c5c9c", "8ad0e0", np.clip(.45 + .5 * on + .25 * (Y - 250) / 20, 0, 1)), n=(0, -.8, .5), luz=.35, pulido=.9)
    for k in (1, .7, .42):      # ondas
        o = elipse(cx, 260, 92 * k, 15 * k) & ~elipse(cx, 260, 92 * k - 2, 15 * k - 1)
        f.suma[o] += rgb("c8ecf4") * .16
    f.propia[ag] += (rgb("ffc080") * (np.exp(-((X - cx + 30) / 24) ** 2) * (on > .1) * .3)[..., None])[ag]
    for y0, y1, an, r1 in ((262, 200, 15, 52), (196, 156, 9, 30)):
        co = Trazo().curva([(cx - an, y0, 1), (cx - an * .6, (y0 + y1) / 2), (cx - an * .9, y1, 1), (cx + an * .9, y1, 1), (cx + an * .6, (y0 + y1) / 2), (cx + an, y0, 1)]).m
        f.sombra(co, 3, 2, 2, .4)
        piedra(f, co, "7c6e90", "ccbac0", y0, 5)
        pl = Trazo().curva([(cx - r1, y1 - 8, 1), (cx - r1 * .7, y1 + 3), (cx, y1 + 8), (cx + r1 * .7, y1 + 3), (cx + r1, y1 - 8, 1)]).m
        f.sombra(pl, 0, 6, 4, .5)
        piedra(f, pl, "8a7a9a", "d8c6c8", y1, 5)
        piedra(f, elipse(cx, y1 - 8, r1, r1 * .17), "a898b0", "e4d4d0", y1 + 1, 2)
        f.pon(elipse(cx, y1 - 8, r1 - 5, r1 * .17 - 2), "7ac0dc", n=(0, -.8, .5), luz=.4, pulido=.8)
        ca = 262 if y1 == 200 else 190
        for s in (-1, 1):      # cortinas de agua
            for d in range(7):
                x = cx + s * (r1 - 2 - d * 1.2)
                w_ = Trazo().curva([(x, y1 - 7), (x + s * (5 + d), (y1 + ca) / 2 - 10), (x + s * (7 + d * 1.6), ca)], "ffffff").linea([(x, y1 - 7), (x + s * (5 + d * .7), (y1 + ca) / 2 - 8), (x + s * (7 + d), ca)], 1).m
                f.suma[w_] += rgb("bfe8f4") * (.16 + .1 * (d % 3))
        for x in np.arange(cx - r1 + 8, cx + r1 - 7, 7):
            w_ = caja(x + g.integers(-1, 2), y1 - 3, 1, ca - y1 + 2)
            f.suma[w_] += rgb("bfe8f4") * (.1 + .16 * g.random())
    lu = (cx, 130)      # la luna de piedra de arriba
    m = elipse(*lu, 15, 15) & ~elipse(cx + 7, 126, 12, 12)
    metal(f, m, "f0c868", 4, luz=.35)
    f.pon(caja(cx - 3, 142, 6, 8), "ccbac0", 2)
    f.halo(*lu, 60, "ffd890", .3)
    for s in (-1, 1):
        for d in range(5):
            w_ = Trazo().linea([(cx + s * 2, 146), (cx + s * (10 + d * 3), 124 - d * 2), (cx + s * (17 + d * 4), 132), (cx + s * (21 + d * 2), 150)], 1).m
            f.suma[w_] += rgb("d8f4fa") * .2
    for _ in range(110):
        a = g.normal()
        px, py = int(cx + a * 46), int(250 - abs(g.normal()) * 46)
        f.suma[py, px] += rgb("dff6ff") * (.2 + .4 * g.random())
    f.velo(.3 * np.exp(-((Y - 252) / 10) ** 2) * np.exp(-((X - cx) / 130) ** 2))
    # Dos faroles y banderines de lado a lado.
    for x, s in ((186, 1), (454, 2)):
        p_ = caja(x - 2, 168, 5, 96)
        f.sombra(elipse(x, 264, 12, 4), 0, 1, 2, .5)
        metal(f, p_ | elipse(x, 263, 9, 4) | caja(x - 5, 164, 11, 5), "5a4a6c", 2)
        f.pon(poli((x - 6, 164), (x + 7, 164), (x + 9, 142), (x - 8, 142)), rampa(("fff4c8", "ffc860"), (Y - 142) / 22), luz=.3 if dia else 1.)
        metal(f, poli((x - 11, 143), (x + 12, 143), (x + 1, 131)) | caja(x, 142, 1, 22), "5a4a6c", 2)
        if not dia:
            f.foco(x, 154, 34, 110, "ffb860", 1.5)
            f.halo(x, 154, 74, "ffb050", .34)
    hilo = [(0, 92), (90, 126), (186, 134), (320, 96), (454, 134), (560, 122), (640, 88)]
    xs = np.arange(0, W + 1, 4)
    ys = np.interp(xs, [a for a, _ in hilo], [b for _, b in hilo]) + 7 * np.abs(np.sin(xs / 64 * pi))
    f.pon(Trazo().linea(list(zip(xs, ys)), 1).m, "c8b0a8")
    for i, x in enumerate(range(10, W, 21)):
        y = float(np.interp(x, xs, ys))
        f.pon(poli((x - 5, y), (x + 5, y), (x, y + 11)), ("c84a6a", "d8a040", "4a9a9c", "8a5cc4")[i % 4], 1, n=(sin(i), -.2, .8))
    f.halo(*sol, 300, "fff4c8" if dia else "ff9a70", .2)
    if dia:
        return f.revela("8c9cb8", "fff0c8", (.3, -.7, .55), vin=.35, abajo="6c6058")
    return f.revela("6c5c90", "ffb890", (0, -.6, .55), vin=.42, abajo="40304c")


# --- La maga: la escalinata de la academia, con toda la villa encendida ------------------
def academia():
    f = Escena("4c4c90")
    lu = (322, 52)
    c = cielo(f, ("151a4a", "283070", "4c4c94", "8a68a8", "d890a0"), 176, (322, 176), "ffb090", 260, .35)
    estrellas(f, 200, 130, 6)
    f.halo(*lu, 60, "c8d0ff", .3)
    me = (np.hypot(X - lu[0], Y - lu[1]) < 15)
    f.propia[me] = rgb("fff6dc")
    f.niebla = borroso(c, 12) * .6 + rgb("5c5498") * .4
    montes(f, [(80, 200, 70), (330, 180, 42), (570, 210, 82)], 184, ("343a74", "4a4e8a"), ("343a74", "4a4e8a"), 3, .45, 0)
    loma(f, 172, 20, ("2c3c64", "445880"), 4, .3)
    g = np.random.default_rng(12)
    M, T = ("b49aa0", "c0a8a4", "a894a4"), ("6a4cae", "3c7088", "8a4c6c", "5c429a")
    luces = []
    for fila in range(8):      # el valle entero: cada fila más cerca y más grande
        y0, a0, fg = 184 + fila * 9 + fila * fila * .55, 11 + fila * 3.6, .42 - fila * .05
        x = -10 - 5 * (fila % 3)
        while x < W + 8:
            an = a0 * (.8 + .45 * g.random())
            m_ = x + an / 2
            hueco = abs(m_ - 322) < 17 + fila * 4 or (fila == 3 and abs(m_ - 322) < 60)
            if not hueco:
                y = y0 + g.integers(-3, 4)
                if g.random() < .22:
                    arbol(f, m_, y, .16 + fila * .05, ("1c3450", "2c5460", "4a7868", "7c9c7c"), ("2c2440", "4a3c58"), int(x) % 60, fg)
                else:
                    casa(f, x, y, an, an * .6, M[int(g.integers(3))], T[int(g.integers(4))], "ffd060", int(x * 3 + fila) % 97, fg, 1., puerta=fila > 4, chimenea=fila > 2)
                    luces.append((m_, y - an * .3, an))
            x += an + 2 + g.integers(0, 6)
    for x, y, an in luces:
        f.halo(x, y, an * .8 + 5, "ffb050", .2)
    # La calle mayor baja hasta la plaza; a los lados, farolillos.
    for i in range(13):
        k = i / 12
        for s in (-1, 1):
            x, y = 322 + s * (7 + 34 * k ** 1.4), 186 + 78 * k
            f.pon(elipse(x, y, 1 + k * 1.3, 1 + k * 1.3), "fff0b0", luz=1.)
            f.halo(x, y, 7 + 10 * k, "ffb850", .4)
    f.pon(elipse(322, 214, 15, 4.5), "8ad8e8", luz=.7)
    f.pon(caja(321, 200, 3, 13), "d8ccd8", 1, luz=.3)
    f.halo(322, 210, 30, "a8e8f8", .3)
    f.velo(.25 * np.exp(-((Y - 196) / 16) ** 2) * (.6 + .6 * ruido(130, 12, 31, 3)))
    # Farolillos de papel que suben.
    for x, y, k in ((232, 120, .8), (262, 84, .6), (392, 104, .9), (420, 66, .55), (290, 146, .5), (366, 142, .55), (208, 62, .5), (446, 128, .7)):
        f.pon(Trazo().curva([(x - 6 * k, y - 8 * k), (x + 6 * k, y - 8 * k), (x + 7 * k, y), (x + 4 * k, y + 8 * k, 1), (x - 4 * k, y + 8 * k, 1), (x - 7 * k, y)]).m,
              rampa(("ff9a50", "ffd080", "fff0b8"), (Y - y + 8 * k) / (16 * k)), luz=1.)
        f.halo(x, y, 26 * k, "ffa850", .36)
    # Baranda y escalones de la academia.
    b0 = 262
    f.sombra(caja(0, b0 - 4, W, 20), 0, -5, 5, .4)
    for lado in (-1, 1):
        x0 = 0 if lado < 0 else 412
        an = 232 if lado < 0 else 228
        for i in range(9):
            x = x0 + 14 + i * 26
            ba = Trazo().curva([(x - 5, 300, 1), (x - 4, 292), (x - 8, 282), (x - 3, 272), (x - 5, 266, 1), (x + 5, 266, 1), (x + 3, 272), (x + 8, 282), (x + 4, 292), (x + 5, 300, 1)]).m
            piedra(f, ba, "5c5688", "a89ab8", x, 5)
        pas = caja(x0, b0 - 6, an, 13)
        f.sombra(pas, 0, 5, 3, .6)
        piedra(f, pas, "6c6498", "b8a8c4", 3 + lado, 3)
        piedra(f, caja(x0, 298, an, 10), "564f80", "9488ac", 8, 2)
        xp = 226 if lado < 0 else 400
        pi_ = caja(xp - 3, 240, 26, 72)
        f.sombra(pi_, 4, 3, 4, .5)
        sillares(f, xp - 3, 240, 26, 72, "645c90", "b4a4c0", 6, 26, 14, "3a3460")
        piedra(f, caja(xp - 7, 234, 34, 8), "7a70a4", "c4b4cc", 9, 3)
        xc = xp + 10
        metal(f, caja(xc - 8, 228, 17, 7) | poli((xc - 12, 200), (xc + 13, 200), (xc + 1, 188)), "5a4a6c", 2)
        f.pon(poli((xc - 7, 228), (xc + 8, 228), (xc + 10, 200), (xc - 9, 200)), rampa(("fff4c8", "ffc860"), (Y - 200) / 28), luz=1.)
        metal(f, caja(xc, 200, 1, 28), "5a4a6c")
        f.foco(xc, 214, 40, 120, "ffb860", 1.6)
        f.halo(xc, 214, 80, "ffb050", .34)
    for i in range(5):
        y = 300 + i * 13
        es = caja(0, y, W, 14) if i else caja(246, y - 2, 156, 14)
        f.sombra(es, 0, 4, 2, .5)
        piedra(f, es, "5c5484", "a294b4", 20 + i, 1, n=(0, -.3, .8))
        f.pon(caja(0, y, W, 3) & es, mezcla("8a7eac", "c8bad0", np.clip(.5 + .5 * ruido(40, 4, i, 3), 0, 1)), 1, n=(0, -.9, .4))
    return f.revela("4c4c8c", "a89ad8", (0, -.7, .6), vin=.4, abajo="302c50")


def _pinar(f, lista, claro, fog0=0.):
    for i, (x, y, k) in enumerate(lista):
        fg = max(0, fog0 + (1.2 - k) * .3)
        f.sombra(elipse(x + 12 * k, y + 1, 27 * k, 5 * k), 0, 0, 2, .45)
        pino(f, x, y, k, ("1f4048", "35686a", "5f948a"), ("4a3440", "7a5a5c"), claro, i + 3, fg)


# --- Los ogros: las primeras huellas en la nieve -----------------------------------
def nieve():
    sol = (120, 40)
    f = Escena("c4dcf0")
    c = cielo(f, ("4f86c4", "78aade", "a8cdee", "d4e8f6", "f6f0e4"), 220, sol, "fff6dc", 260, .3)
    N = ("93aed2", "bcd2ea", "e8f0f8", "ffffff")
    for x, y, k, s in ((150, 66, 1.05, 2), (520, 52, 1.35, 5), (404, 92, .62, 7), (30, 104, .7, 9)):
        cumulo(f, x, y, k, N, (-.5, -.8), s, .1)
    f.niebla = borroso(c, 16)
    R, V = ("56709c", "7f9ac0"), ("d4e4f4", "ffffff")
    montes(f, [(330, 190, 88), (180, 160, 76), (480, 170, 82)], 226, R, V, 2, .36, .62)
    montes(f, [(56, 200, 128), (590, 210, 142)], 236, R, V, 7, .12, .6)
    loma(f, 226, 22, ("7c9c94", "a4bca4"), 5, .3)
    loma(f, 240, 18, ("5f8a72", "94b07c"), 9, .1)
    for i, (x, y) in enumerate(((214, 232), (238, 235), (262, 231), (394, 232), (420, 235), (444, 231), (190, 236), (470, 236))):
        arbol(f, x + 15, y + 1, .2, ("2f5a4c", "4c7c5c", "7ca06c", "b0c48c"), ("4a3440", "7a5a5c"), i, .15)
        casa(f, x, y, 15, 9, "ecdcc4", ("9a6a94", "6a8a9c")[i % 2], "ffe0a0", i, .12, .6, nieve="f4f8ff")
    f.sombra(elipse(340, 238, 34, 5), 0, 0, 3, .4)
    casa(f, 302, 237, 48, 27, "f6e2c0", "8a5cc4", "ffdc8c", 5, 0, .9, nieve="f8fbff")
    humo(f, 337, 176, 70, 11, "e4ecf6", 4, .6)
    m = nevada(f, 262, 16, ("b4cce6", "fbfdff"), 4, 0, 260, 120)
    _pinar(f, ((92, 262, .78), (140, 256, .5), (556, 258, .7), (516, 254, .46), (28, 284, 1.25), (614, 288, 1.35)), "f8fbff")
    for x, y, k in ((262, 268, .36), (322, 276, .5), (270, 292, .68), (344, 306, .85), (262, 326, 1.05), (356, 344, 1.2)):
        huella(f, x, y, k, "7f9cc8", "ffffff", m)
    for x, y, k in ((392, 284, .2), (398, 293, .22), (392, 303, .25), (402, 313, .27), (396, 325, .3), (408, 337, .33)):   # alguien pequeño detrás
        huella(f, x, y, k, "7f9cc8", "ffffff", m)
    # El bulto: nieve con cuernos.
    b = Trazo().curva([(432, 300, 1), (446, 272), (480, 254), (520, 262), (544, 284), (552, 300, 1), (492, 306)]).m
    f.proyecta(b, 300, .9, .5, 4, .5)
    for s, x in ((-1, 476), (1, 502)):
        q = Trazo().curva([(x - s * 7, 268, 1), (x + s * 5, 250), (x + s * 4, 232, 1), (x + s * 16, 248), (x + s * 9, 270, 1)]).m
        f.pon(q, mezcla("a88a6c", "f4e4c4", np.clip((262 - Y) / 24, 0, 1)), 2, pulido=.3)
    f.pon(b, mezcla("c0d4ec", "ffffff", np.clip(.6 + .4 * ruido(24, 14, 3, 3), 0, 1)), 15, alto=ruido(14, 9, 4, 3) * 1.4)
    g = np.random.default_rng(8)
    for _ in range(150):
        x, y = int(g.integers(W - 2)), int(g.integers(H - 2))
        r = 1 + (g.random() < .25)
        f.suma[y:y + r, x:x + r] += .22
    f.halo(*sol, 330, "fff0d0", .12)
    return f.revela("7a92c8", "dccaac", (-.6, -.55, .5), vin=.16, abajo="2a3c5c")


def _tipi(f, x, y, k, s, fg, dentro=.5):
    an, al = 62 * k, 96 * k
    fx = 322
    for a in (-1, 1, .25):   # palos
        madera(f, Trazo().linea([(x + a * an * .5, y - al * .4), (x - a * 13 * k, y - al * 1.26)], max(1.4, 3.6 * k)).m, "4a3038", "96685a", s, True, 1, fog=fg)
    m = Trazo().curva([(x - an, y, 1), (x - 5 * k, y - al, 1), (x + 5 * k, y - al, 1), (x + an, y, 1), (x + an * .4, y + 6 * k), (x - an * .4, y + 6 * k)]).m
    f.sombra(elipse(x + (14 if x > fx else -14), y + 4 * k, an * 1.15, 8 * k), 0, 0, 4, .55)
    u = (X - x) / np.clip((Y - (y - al)) / al * an, 3, None)
    pl = np.sin(u * 9) * .35
    v = ruido(20 * k + 4, 30 * k + 4, s, 4)
    c = mezcla("7a5448", "c49a74", np.clip(.5 + .5 * v, 0, 1))
    f.pon(m, c, 2, n=np.stack([u * 1.1 + pl, np.full_like(X, -.2), np.full_like(X, .75)], 2), alto=v * 1.5, fog=fg)
    for b in (.42, .78):   # cenefa
        q = m & (np.abs(Y - (y - al + al * b) - 3 * np.abs(u)) < 2.3 * k)
        f.col[q] = rgb(("b8485c", "d8a04c")[b > .5]) * .9
    g = np.random.default_rng(s)
    for a, b, col in ((-.55, .62, "a83f68"), (.5, .5, "c8913c"), (.3, .78, "4a8a84"), (-.3, .36, "c8913c")):
        px, py = x + a * an * b, y - al + al * b
        r = (7 + 3 * g.random()) * k
        q = poli((px - r, py - r * .9), (px + r, py - r), (px + r * .9, py + r), (px - r * .9, py + r * .9)) & m
        f.sombra(q, 1, 1, 1, .4, m)
        f.pon(q, rgb(col) * (1 + .15 * ruido(3, 3, s, 1))[..., None], 1, n=(a, -.2, .8), fog=fg)
        for d in np.arange(-r, r, max(3, 4 * k)):
            f.pon(caja(px + d, py - r - 1, 1, 3) | caja(px + d, py + r - 2, 1, 3), "f0dcb8", fog=fg)
    pu = Trazo().curva([(x - 15 * k, y + 5 * k, 1), (x - 2 * k, y - 48 * k, 1), (x + 3 * k, y - 48 * k, 1), (x + 17 * k, y + 5 * k, 1)]).m
    f.pon(pu, rampa(("1c1430", "3a2038", "8a4838"), (Y - (y - 48 * k)) / (60 * k)), luz=dentro, fog=fg * .6)
    so = Trazo().curva([(x + 3 * k, y - 50 * k, 1), (x + 19 * k, y + 5 * k, 1), (x + 31 * k, y + 1, 1), (x + 20 * k, y - 22 * k)]).m
    f.pon(so, "a87c5e", 2, n=(.6, -.2, .7), fog=fg)


# --- Los ogros: el campamento, con el caldero en medio -----------------------------
def campamento():
    f = Escena("4a5290")
    c = cielo(f, ("10143a", "1e2556", "36407e", "5c5a96", "9a7098"), 226, (322, 214), "ff9a6c", 260, .2)
    estrellas(f, 220, 190, 4)
    nubes(f, 70, 34, ("1c2252", "2f3870", "4c5794", "6e79b4"), (322, 230), 8, .2, 230, 22, .7, 170)
    f.niebla = borroso(c, 12)
    R, V = ("343c70", "4c5890"), ("7c8ac4", "b4c0ec")
    montes(f, [(322, 190, 92)], 226, R, V, 3, .36, .6)
    montes(f, [(104, 210, 148), (546, 220, 164)], 238, R, V, 6, .14, .58)
    loma(f, 234, 16, ("4a5692", "6a78b4"), 7, .22)
    nevada(f, 244, 12, ("6c7cba", "b0bce8"), 3, .08, 240)
    _pinar(f, ((24, 250, .82), (160, 242, .44), (186, 244, .36), (466, 243, .42), (616, 250, .86), (494, 244, .34)), "b8c6ee", .1)
    _tipi(f, 232, 252, .56, 3, .1)
    _tipi(f, 414, 252, .58, 4, .1)
    m = nevada(f, 264, 7, ("6878b8", "b4c0ea"), 5, 0, 260, 50)
    _tipi(f, 118, 284, 1.02, 5, 0, .7)
    _tipi(f, 532, 286, 1.08, 6, 0, .7)
    m2 = nevada(f, 296, 5, ("6070b0", "aebbe8"), 11, 0, 200, 60) | m
    # Nieve pisada y derretida alrededor del fuego.
    r = np.sqrt(((X - 322) / 132) ** 2 + ((Y - 310) / 27) ** 2) + ruido(24, 8, 6, 4) * .16
    f.pon((r < 1) & m2, mezcla("4a3440", "7c5c58", np.clip(.5 + .5 * ruido(22, 7, 7, 4), 0, 1)), n=(0, -.85, .5), alto=ruido(10, 4, 8, 3) * 1.2)
    for x, y, k in ((206, 334, .55), (246, 346, .6), (440, 338, .6), (408, 350, .55), (468, 318, .4)):
        huella(f, x, y, k, "5866a4", "c0caf0", m2 & (r > 1))
    # Troncos para sentarse.
    for x, y, an, s in ((208, 300, 62, 1), (436, 302, 66, -1)):
        q = caja(x - an / 2, y - 9, an, 17)
        f.sombra(q, -6 * s, 8, 4, .7)
        madera(f, q, "3c2830", "805848", int(x), rel=6)
        f.pon(caja(x - an / 2 + 3, y - 11, an - 8, 4) & (ruido(9, 4, 5, 2) > -.5), "c4d0f4", 2)
        ex = x + s * an / 2
        f.pon(elipse(ex, y, 5, 8.6), "c89870", 1)
        for rr in (.7, .4):
            f.col[elipse(ex, y, 5 * rr, 8.6 * rr) & ~elipse(ex, y, 5 * rr - 1, 8.6 * rr - 1)] *= .7
    # Piedras, leña y fuego.
    f.pon(elipse(322, 312, 62, 10), "241824")
    for i in range(6):
        a = i * 1.1
        madera(f, Trazo().linea([(322 + 46 * cos(a), 312 + 6 * sin(a)), (322 - 30 * cos(a), 300)], 7).m, "2c1a20", "6a4038", i, rel=2)
    hoguera(f, 322, 314, 104, 40, 5, 8)
    for i in range(13):
        a = pi * i / 12
        piedra(f, elipse(322 + 62 * cos(a), 311 + 11 * sin(a), 9, 6.5), "3a3450", "74688a", i, 4)
    # El caldero.
    cu = Trazo().curva([(262, 232, 1), (254, 262), (274, 296), (322, 306), (370, 296), (390, 262), (382, 232, 1)]).m
    for s in (-1, 1):
        metal(f, Trazo().linea([(322 + s * 42, 292), (322 + s * 50, 312)], 8).m, "40384e", 3)
    metal(f, cu, "4c4660", 17, alto=ruido(5, 5, 9, 2) * .5)
    for s in (-1, 1):
        metal(f, Trazo().linea([(322 + s * 64, 244), (322 + s * 76, 252), (322 + s * 66, 264)], 4).m, "8a7890", 1)
    bo = elipse(322, 232, 66, 13)
    f.sombra(bo, 0, 6, 3, .6, cu)
    metal(f, bo, "686080", 3)
    so = elipse(322, 231, 58, 9.6)
    f.pon(so, mezcla("b85c2c", "f0a04c", np.clip(.5 + .5 * ruido(16, 5, 4, 3), 0, 1)), 2, pulido=.5, luz=.2)
    f.rincon(so & ~mueve(so, 0, 4), 2, .8, so)
    for x, y, rr, col in ((296, 231, 6, "f0e4d0"), (312, 235, 5, "e87850"), (340, 229, 6, "8cb85c"), (354, 234, 5, "f0e4d0"), (326, 228, 4, "e87850"), (282, 234, 4, "8cb85c")):
        f.pon(elipse(x, y, rr, rr * .5), col, 1.4, pulido=.6, luz=.15)
    cz = Trazo().linea([(350, 231), (392, 176)], 6).m
    f.sombra(cz & so, -3, 2, 1, .4, so)
    madera(f, cz, "5c3a38", "b0805c", 3, True, 2)
    humo(f, 318, 226, 170, 34, "b8a4b8", 3, .5)
    brasas(f, 322, 300, 46, 120, 190, 3)
    f.foco(322, 296, 70, 150, "ff8c3c", 2.1)
    f.foco(322, 200, 90, 190, "ff9a58", .35)
    f.halo(322, 300, 190, "ff7c34", .34, 110)
    f.halo(322, 300, 80, "ffb45c", .2, 44)
    return f.revela("4a5498", "8c9ce0", (-.3, -.7, .6), vin=.5)

# --- Los ogros: la ciénaga del tambor ----------------------------------------------
def cienaga():
    f = Escena("a4c0a8")
    lz = (330, 128)
    c = cielo(f, ("3c5f68", "5c8480", "86a894", "b4ccaa", "dce6bc"), 216, lz, "f4f8cc", 260, .34)
    f.niebla = borroso(c, 20) * .9
    g = np.random.default_rng(5)
    def pelado(x, y, k, fg, s):
        t = Trazo()
        h = np.random.default_rng(s)
        pts = [(x + h.normal() * 5 * k * i / 4, y - i * 44 * k) for i in range(6)]
        for i in range(5):
            t.linea(pts[i:i + 2], (17 - i * 3) * k)
        for d in (-1, 1, -.5):
            t.linea([(x, y - 14 * k), (x + d * 24 * k, y + 3 * k)], 7 * k)
        col = Trazo()
        for i in range(9):
            z = 1 + i * .42
            px, py = np.interp(z, range(6), [p[0] for p in pts]), y - z * 44 * k
            d = -1 if i % 2 else 1
            la = (62 - i * 4) * k * (.7 + .5 * h.random())
            q = [(px, py), (px + d * la * .5, py - 13 * k), (px + d * la, py - (8 + 12 * h.random()) * k)]
            t.linea(q, max(1, (5.5 - i * .4) * k))
            for w in (.55, .8, 1.):
                hx, hy = px + d * la * w, py - 11 * k
                for _ in range(3):
                    hx2 = hx + h.normal() * 4 * k
                    col.linea([(hx2, hy), (hx2 + h.normal(), hy + (14 + 24 * h.random()) * k)], max(1, 1.5 * k))
        madera(f, t.m, "2c3436", "66685c", s, True, 3 * k + 1, fog=fg)
        f.pon(t.m & (ruido(9, 14, s + 2, 3) > .3) & (X < x + 2), "5c7c48", 1, fog=fg)
        f.pon(col.m, mezcla("3c5a44", "7c9860", np.clip(.5 + .5 * ruido(5, 20, s, 2), 0, 1)), 1, fog=fg)
    for i, x in enumerate((20, 82, 138, 196, 262, 398, 452, 506, 570, 630)):
        pelado(x, 214, .52 + .16 * g.random(), .8, i + 30)
    loma(f, 214, 10, ("5c7c68", "8ca480"), 3, .66, 90)
    for i, x in enumerate((48, 236, 440, 600)):
        pelado(x + 6, 222, .86, .55, i + 50)
    f.velo(.5 * np.exp(-((Y - 206) / 20) ** 2) * (.75 + .5 * ruido(140, 16, 6, 3)))
    ag = agua(f, 218, "5c8474", .55, 4)
    f.velo(.55 * np.exp(-((Y - 222) / 11) ** 2) * ag)
    pelado(102, 262, 1.24, .22, 71)
    pelado(548, 268, 1.34, .18, 74)
    for x, y in ((102, 264), (548, 270)):   # su reflejo y sus ondas
        f.sombra(Trazo().curva([(x - 15, y), (x + 15, y), (x + 9, H), (x - 7, H)]).m, 0, 0, 3, .5)
        for r in (30, 42):
            q = elipse(x, y, r, r * .15) & ~elipse(x, y + 1, r - 1, r * .15 - 1)
            f.propia[q & ag] += .12
    # El tambor, hundido y torcido.
    cu = Trazo().curva([(202, 206, 1), (210, 286), (256, 318), (330, 326), (402, 312), (438, 272), (452, 188, 1)]).m
    f.sombra(elipse(330, 322, 158, 20), 0, 0, 8, .75, ag.astype(np.float32))
    u = (X - 327) / 125
    dv = np.floor((u + .03 * np.sin(Y * .05)) * 7)
    v = ruido(8, 70, 9, 4)
    tab = np.random.default_rng(4).random(40)[(dv.astype(int) + 20) % 40]
    hue = np.abs(u * 7 - np.round(u * 7)) < .05
    f.pon(cu, mezcla("6a3c34", "b87c58", np.clip(.3 + .45 * tab + .25 * v, 0, 1)) * np.where(hue, .5, 1)[..., None], 3,
          n=np.stack([u * 1.15, np.full_like(X, .05), np.sqrt(np.clip(1.15 - u * u, .08, 1))], 2), alto=v, pulido=.2)
    hum = cu & (Y > 292 + 6 * ruido(24, 1, 6, 3))
    f.col[hum] = f.col[hum] * .45 + rgb("3c5c40") * .35
    aro = Trazo().linea([(208, 268), (256, 300), (330, 308), (400, 296), (442, 258)], 7).m & cu
    f.sombra(aro, 0, 4, 2, .5, cu)
    metal(f, aro, "b08a50", 2)
    yb = lambda x: 232 + 27 * sin((x - 200) / 250 * pi) - (x - 200) * .09
    ba = 300
    for i in range(10):
        x = 218 + i * 23
        cr = Trazo().linea([(x, yb(x)), (x + 11, yb(x) + 50), (x + 23, yb(x + 23))], 3).m & cu
        f.sombra(cr, 2, 3, 1, .5, cu)
        f.pon(cr, "e8d4a8", 1)
    rb = Trazo().linea([(203, 212), (222, 238), (272, 256), (336, 257), (396, 241), (436, 213), (452, 188)], 15).m
    f.sombra(rb, 0, 7, 4, .65, cu)
    tela(f, rb, "c04858", 30, 3, .3)
    for i in range(12):
        x = 212 + i * 21
        metal(f, elipse(x, np.interp(x, (203, 222, 272, 336, 396, 436, 452), (212, 238, 256, 257, 241, 213, 188)), 3, 3), "e0b45c", 2)
    pa = Trazo().curva([(203, 206), (240, 180), (316, 166), (396, 164), (446, 178), (440, 208), (392, 232), (330, 246), (262, 246), (216, 230)]).m
    d = np.sqrt(((X - 325) / 122) ** 2 + ((Y - 206) / 40) ** 2)
    f.pon(pa, rampa(("fbf0cc", "ecd8ac", "c8a878", "9a7a58"), .1 + d * .62 + ruido(30, 14, 7, 5) * .26), 4, n=(-.08, -.75, .62))
    an = pa & (np.abs(d - .62) < .016)
    f.col[an] = f.col[an] * .5 + rgb("a84a5c") * .5
    ro = Trazo().poli([(362, 207), (372, 198), (380, 192), (386, 200), (398, 203), (390, 212), (386, 221), (377, 216), (366, 221), (369, 212)]).m
    f.pon(mueve(ro, -1, -1) | mueve(ro, 1, 1), "fff6dc", 1)
    f.pon(ro, "1c1830")
    for a in ((362, 207, 350, 211), (398, 203, 410, 200), (386, 221, 390, 230), (380, 192, 379, 184)):
        f.pon(Trazo().linea([a[:2], a[2:]], 1).m, "8a6a50")
    for x, y, k in ((302, 184, .6), (350, 181, .66), (268, 202, .8), (414, 194, .8), (238, 222, .72), (322, 222, 1.55)):
        f.sombra(elipse(x, y, 17 * k, 4 * k), 1, 2, 2, .5, pa)
        rana(f, x, y, k)
    # Nenúfares.
    for x, y, r, rn in ((166, 322, 36, .95), (494, 330, 42, 1.05), (222, 346, 24, 0), (430, 348, 27, 0), (136, 290, 16, 0), (520, 296, 18, 0), (270, 342, 12, 0)):
        q = elipse(x, y, r, r * .24) & ~poli((x, y), (x + r * 1.1, y + r * .1), (x + r * .9, y + r * .32))
        f.sombra(elipse(x, y + 3, r, r * .24), 0, 1, 2, .6)
        f.pon(elipse(x, y + 1.5, r, r * .24), "2f5c3c")
        ve = np.abs(np.sin(np.arctan2((Y - y) * 4, X - x) * 6)) < .16
        f.pon(q, mezcla("4f8a4c", "98bc64", np.clip(.5 + .5 * ruido(14, 5, int(x), 3) + .25 * ve, 0, 1)), 1, n=(0, -.9, .5), pulido=.4)
        if rn:
            rana(f, x, y - 1, rn)
        elif r > 20:
            for a in (-1, 1, -.5, .5, 0):
                f.pon(elipse(x - 6 + a * 6, y - 5 - 3 * (1 - abs(a)), 3, 5.4, a * .7), ("f0a8c4", "ffd8e4")[abs(a) < .8], 1, n=(a, -.5, .7))
    for i, (x, y, h, k) in enumerate(((20, 356, 138, 1.5), (52, 362, 104, 1.3), (82, 360, 78, 1.1), (560, 362, 84, 1.1), (590, 360, 112, 1.3), (622, 356, 146, 1.5))):
        junco(f, x, y, h, k, i + 3)
    # Luciérnagas.
    for i, (x, y) in enumerate(((120, 150), (184, 236), (500, 140), (512, 226), (420, 110), (250, 126), (372, 138), (296, 96), (456, 250), (150, 204))):
        f.suma[y:y + 2, x:x + 2] += rgb("fbffd0")
        f.halo(x + 1, y + 1, 15, "d8f08c", .6)
        f.foco(x, y, 16, 20, "d8f08c", .35)
    for a, k in ((-60, .07), (0, .09), (70, .07)):
        rayos(f, poli((lz[0] + a * .5 - 8, 0), (lz[0] + a * .5 + 14, 0), (lz[0] + a * 2.4 + 44, 250), (lz[0] + a * 2.4 - 30, 250)), "f0f8c8", k, 9)
    f.velo(.24 * np.exp(-((Y - 300) / 24) ** 2) * np.clip(.3 + ruido(170, 14, 16, 3), 0, 1))
    return f.revela("6c9488", "f4f0c0", (0, -.8, .5), vin=.5, abajo="1c3830")


# --- Los ogros: la fragua que no se apaga, por dentro ------------------------------
def fragua():
    f = Escena("3a2038")
    g = np.random.default_rng(3)
    sillares(f, 0, 0, W, 262, "4c3c54", "86708a", 3, 58, 21, "1c1424")
    f.rincon(caja(0, 0, W, 10), 16, .8)
    # Suelo de losas.
    su = Y > 252
    f.pon(su, "1e1626", n=(0, -.9, .4))
    for i in range(7):
        y0, y1 = 253 + i * i * 1.5 + i * 5, 253 + (i + 1) ** 2 * 1.5 + (i + 1) * 5
        for j in range(-9, 10):
            a = lambda y, q: 322 + (q + (i % 2) * .5) * (38 + (y - 253) * .62)
            q = poli((a(y0, j) + 1, y0 + 1), (a(y0, j + 1) - 1, y0 + 1), (a(y1, j + 1) - 1, y1), (a(y1, j) + 1, y1))
            v = .8 + .4 * g.random()
            f.col[q] = rgb("6a5668") * v
    lo = f.col.copy()
    f.pon(su, lo * (1 + .25 * ruido(24, 8, 6, 4))[..., None], n=(0, -.9, .45), alto=ruido(18, 6, 8, 4) * 1.6, pulido=.25)
    f.rincon(caja(0, 244, W, 12), 7, .7)
    # Vigas y cadenas.
    for y in (0,):
        v = caja(0, y, W, 15)
        f.sombra(v, 0, 10, 6, .7)
        madera(f, v, "2c1c24", "6a4440", 5, rel=5)
    for x in (222, 424):
        v = caja(x - 8, 0, 16, 26)
        f.sombra(v, 0, 5, 3, .6)
        madera(f, v, "2c1c24", "6a4440", x, True, 4)
    # El horno: dovelas alrededor de la boca.
    cx, cy, R = 322, 176, 92
    d = np.hypot(X - cx, np.minimum(Y - cy, 0))
    boca = (d < R) & (Y < 250)
    marco = (d < R + 31) & (Y < 254)
    f.sombra(marco, 0, 6, 10, .7)
    f.pon(marco, "17101c")
    t = Trazo()
    n = 13
    for i in range(n):
        a0, a1 = pi + pi * i / n + .018, pi + pi * (i + 1) / n - .018
        r1 = R + (31 if i != n // 2 else 40)
        t.poli([(cx + R * cos(a0), cy + R * sin(a0)), (cx + r1 * cos(a0), cy + r1 * sin(a0)), (cx + r1 * cos(a1), cy + r1 * sin(a1)), (cx + R * cos(a1), cy + R * sin(a1))], rgb("ffffff") * (.72 + .28 * g.random()))
    for s in (-1, 1):
        for j in range(3):
            x = cx - R - 32 if s < 0 else cx + R
            t.caja(x, cy + 1 + j * 25, 32, 23, rgb("ffffff") * (.72 + .28 * g.random()))
    cc, m = t.leer()
    v = ruido(18, 14, 12, 5)
    f.pon(m, mezcla("5c4a60", "a48c9a", np.clip(.5 + .5 * v, 0, 1)) * cc, 4, alto=v * 2)
    f.pon(boca, rampa(("3c1420", "7c241c", "d0501c", "ff9a30"), (Y - 90) / 160 + .1 * ruido(30, 20, 5, 3)), luz=.9)
    bi = boca & ~((np.hypot(X - cx, np.minimum(Y - cy - 5, 0)) < R - 9))
    f.pon(bi, "6a2c24", 2, luz=.5)
    hoguera(f, cx, 251, 172, 128, 4, 11)
    hoguera(f, cx - 46, 252, 74, 74, 9, 5)
    hoguera(f, cx + 48, 252, 78, 82, 13, 5)
    for i in range(26):
        x = cx - 84 + i * 6.8
        f.pon(elipse(x, 250 - 4 * abs(sin(i * 2.1)), 6, 5), ("401820", "8a2c1c", "e0601c", "5c2020")[i % 4], 2, luz=.7)
    al = caja(cx - 128, 248, 256, 12)
    f.sombra(al, 0, 7, 4, .5)
    piedra(f, al, "54445a", "9a828e", 15, 4)
    # Campana del horno con su emblema.
    em = elipse(cx, 46, 17, 17)
    f.sombra(em, 0, 4, 3, .6)
    metal(f, em, "b07c44", 4)
    f.pon(elipse(cx, 46, 12, 12), "5c3830", 2)
    llama(f, cx, 54, 1.)
    # Herramientas colgadas.
    for x0, s in ((24, 1), (470, 2)):
        b = caja(x0, 62, 148, 7)
        f.sombra(b, 0, 8, 4, .6)
        madera(f, b, "4c3030", "9a6850", s, rel=3)
        for i in range(4):
            x, la = x0 + 18 + i * 37, 66 + 20 * ((i + s) % 2)
            t = Trazo()
            if (i + s) % 2:
                t.linea([(x - 3, 68), (x + 3, 68 + la * .6), (x - 9, 68 + la * .86), (x - 2, 72 + la)], 3)
                t.linea([(x + 3, 68), (x - 3, 68 + la * .6), (x + 9, 68 + la * .86), (x + 2, 72 + la)], 3)
                f.sombra(t.m, -5 * (1 if x0 < 300 else -1), 5, 3, .6)
                metal(f, t.m, "7c86a8", 1)
            else:
                mg = caja(x - 2.5, 66, 5, la)
                cb = caja(x - 15, 60 + la, 30, 18) | poli((x + 15, 60 + la), (x + 22, 65 + la), (x + 22, 72 + la), (x + 15, 78 + la))
                f.sombra(mg | cb, -5 * (1 if x0 < 300 else -1), 5, 3, .6)
                madera(f, mg, "5a3a34", "b07c58", i, True, 2)
                metal(f, cb, "7480a4", 3)
                f.pon(caja(x - 15, 62 + la, 30, 1), "c0cce4", pulido=1.)
    # Lanzas y escudos a medio hacer, apoyados.
    for x, s in ((206, -1), (438, 1)):
        q = elipse(x, 232, 19, 25)
        f.sombra(q, 6 * s, 6, 5, .7)
        metal(f, q, "6c7498", 6)
        f.pon(elipse(x, 232, 14, 19), "8a3c48", 4, pulido=.3)
        metal(f, elipse(x, 232, 5, 6), "d0a050", 3)
    # Yunque sobre su tocón, con el hierro al rojo.
    to = caja(118, 304, 84, 60)
    f.proyecta(to, 340, -.8, .3, 5, .5)
    f.sombra(elipse(160, 342, 62, 10), -10, 6, 6, .7)
    madera(f, to, "3c2428", "7c5040", 7, True, 7)
    metal(f, caja(118, 318, 84, 6), "6a6078", 2)
    yu = Trazo().curva([(74, 272, 1), (96, 270), (110, 266, 1), (238, 266, 1), (238, 280, 1), (206, 284), (190, 294), (194, 306, 1), (126, 306, 1), (130, 294), (118, 286), (92, 282)]).m
    f.sombra(yu, 0, 7, 3, .6, to)
    metal(f, yu, "6a7498", 5, pulido=1.)
    f.pon(poli((84, 269), (110, 264), (238, 264), (238, 269)), "a8b4d4", n=(0, -.9, .4), pulido=1.)
    li = caja(186, 256, 34, 9)
    f.pon(li, rampa(("fff0b0", "ffb040", "f0601c"), (X - 186) / 34), 2, luz=.95)
    f.halo(202, 260, 46, "ff8a30", .5)
    f.foco(202, 252, 16, 34, "ff9a40", 1.2)
    ma = Trazo().linea([(128, 262), (176, 250)], 5).m
    f.sombra(ma, 0, 4, 2, .5, yu)
    madera(f, ma, "5a3a34", "b07c58", 9, rel=2)
    metal(f, poli((108, 250), (126, 246), (131, 265), (113, 268)), "7c88ac", 3)
    # Barril de agua.
    bx = 530
    ba = Trazo().curva([(bx - 52, 272, 1), (bx - 62, 312), (bx - 52, 366, 1), (bx + 52, 366, 1), (bx + 62, 312), (bx + 52, 272, 1)]).m
    f.sombra(elipse(bx + 14, 350, 76, 16), 6, 0, 8, .7)
    u = (X - bx) / 62
    v = ruido(7, 60, 14, 4)
    hue = np.abs(u * 4.5 - np.round(u * 4.5)) < .05
    f.pon(ba, mezcla("5a3630", "aa7450", np.clip(.5 + .45 * v, 0, 1)) * np.where(hue, .5, 1)[..., None], 2, n=np.stack([u * 1.2, np.zeros_like(X), np.sqrt(np.clip(1.1 - u * u, .08, 1))], 2), alto=v, pulido=.2)
    for y in (286, 340):
        q = ba & (np.abs(Y - y - 8 * (1 - u * u)) < 4)
        f.sombra(q, 0, 4, 2, .5, ba)
        f.pon(q, "7c86a8", 1, n=np.stack([u * 1.2, np.zeros_like(X), np.sqrt(np.clip(1.1 - u * u, .08, 1))], 2), pulido=1.)
    bo = elipse(bx, 272, 53, 11)
    madera(f, bo, "5c3a34", "b07c58", 15, rel=2)
    ag = elipse(bx, 273, 46, 8.4)
    f.pon(ag, mezcla("1c4a64", "4fa4b8", np.clip(.5 + .5 * ruido(22, 5, 9, 3), 0, 1)), n=(0, -.9, .5), pulido=1., luz=.2)
    f.rincon(ag & ~mueve(ag, 0, 3), 2, .7, ag)
    q = ag & (ruido(20, 3, 19, 2) > .35) & (X < bx)
    f.propia[q] += rgb("ff9a50") * .4
    humo(f, bx, 268, 90, 26, "a89ab0", 6, .28)
    # Carbón en un rincón.
    for _ in range(70):
        x = 420 + g.normal() * 20
        y = 300 - abs(g.normal()) * 11 * np.exp(-((x - 420) / 22) ** 2)
        f.pon(elipse(x, y, 5, 4), ("2c2434", "3c3244", "241c2c")[int(g.integers(3))], 2, pulido=.4)
    brasas(f, cx, 236, 70, 250, 210, 4)
    f.foco(cx, 214, 58, 190, "ff7c30", 3.1)
    f.foco(cx, 268, 30, 150, "ff9040", 1.1)
    f.halo(cx, 190, 300, "ff5c20", .26, 220)
    f.halo(cx, 210, 120, "ff9a40", .22, 100)
    for a in (-1, 1):
        rayos(f, poli((cx - 60, 250), (cx + 60, 250), (cx + a * 60 + 170, H), (cx + a * 60 - 170, H)), "ff7c30", .07, 12)
    return f.revela("463a62", vin=.5, abajo="301420")


# --- Los ogros: el trono de nieve, de noche ----------------------------------------
def trono():
    f = Escena("46549a")
    c = cielo(f, ("0c1034", "161d50", "28346f", "465594", "7480b4"), 230)
    estrellas(f, 260, 190, 8)
    for k, (y, col, al) in enumerate(((72, "3cd8a0", 62), (48, "46a8e0", 50), (96, "9c6ce0", 40))):   # aurora: cortinas
        ej = y + 26 * np.sin(X * .0095 + k * 1.7) + 12 * curva(X[0], 90, 40 + k, 3)[None]
        u = (ej - Y) / al
        r = .55 + .45 * curva(X[0], 6, 50 + k, 2)[None] + .25 * curva(X[0], 40, 60 + k, 2)[None]
        a = np.where(u > 0, np.exp(-u * 2.3), np.exp(u * 14)) * np.clip(r, 0, 1.2) * (.6 + .4 * curva(X[0], 150, 70 + k, 2)[None])
        f.propia += rgb(col) * np.clip(a * .8, 0, 1)[..., None]
    f.niebla = borroso(c, 12) + rgb("143c48") * .25
    R, V = ("343e78", "4c5a98"), ("8c9cd8", "c4d4f8")
    montes(f, [(210, 150, 104), (440, 160, 114)], 234, R, V, 4, .34, .62)
    montes(f, [(70, 200, 168), (576, 210, 178)], 244, R, V, 9, .12, .6)
    loma(f, 246, 12, ("5c6cae", "8c9cd4"), 4, .2)
    m = nevada(f, 256, 8, ("7484c4", "c8d6f8"), 6, 0, 300, 90)
    I = ("2f5aa4", "74b0e8", "dcf4ff")
    for x, y, h, k, s in ((136, 268, 150, .8, 1), (504, 268, 150, .8, 2), (52, 300, 214, 1.3, 3), (588, 300, 214, 1.3, 4)):
        f.sombra(elipse(x, y, 36 * k, 7 * k), 4, 2, 5, .6)
        for dx, hh, w in ((-17, .46, 11), (18, .58, 12), (0, 1., 17)):
            hielo(f, [(x + dx * k - w * k, y + 2), (x + dx * k - w * .72 * k, y - h * hh), (x + dx * k - 2 * k, y - h * hh - 22 * k), (x + dx * k + w * .74 * k, y - h * hh + 7 * k), (x + dx * k + w * k, y + 2)], I, s * 5 + dx, x + dx * k + 2 * k)
        for i in range(8):
            f.pon(elipse(x - 26 * k + i * 7.5 * k, y + 2, 7 * k, 4 * k), "d4e0fa", 2)
    # Gradas.
    for i, (an, y) in enumerate(((300, 296), (250, 284), (206, 272))):
        q = poli((322 - an / 2 - 8, y + 14), (322 - an / 2, y), (322 + an / 2, y), (322 + an / 2 + 8, y + 14))
        f.sombra(q, 0, 7, 5, .55)
        hielo(f, [(322 - an / 2 - 8, y + 15), (322 - an / 2, y + 3), (322 + an / 2, y + 3), (322 + an / 2 + 8, y + 15)], ("3c64aa", "6c9cd8", "c4e0fa"), 60 + i, 900, 2, .04)
        f.pon(poli((322 - an / 2, y + 4), (322 - an / 2 + 12, y - 5), (322 + an / 2 - 12, y - 5), (322 + an / 2, y + 4)), mezcla("a8c0ec", "f0f8ff", np.clip(.6 + .4 * ruido(30, 6, i, 3), 0, 1)), 1, n=(0, -.9, .5))
    # Respaldo: un abanico de agujas y dentro el acolchado.
    f.sombra(poli((220, 276), (216, 120), (322, 40), (428, 120), (424, 276)), 7, 6, 9, .6)
    for a, h, w, s in ((-.62, 150, 17, 1), (.62, 150, 17, 2), (-.42, 182, 18, 3), (.42, 182, 18, 4), (-.21, 206, 19, 5), (.21, 206, 19, 6), (0, 232, 22, 7)):
        bx, by = 322 + a * 130, 262
        ux, uy = sin(a * .62), -cos(a * .62)
        px, py = -uy, ux
        pu = [(bx - px * w, by - py * w), (bx - px * w * 1.1 + ux * h * .78, by - py * w * 1.1 + uy * h * .78), (bx + ux * h, by + uy * h), (bx + px * w * 1.1 + ux * h * .8, by + py * w * 1.1 + uy * h * .8), (bx + px * w, by + py * w)]
        hielo(f, pu, I, 80 + s, bx + ux * h * .55 + 3)
    ho = Trazo().curva([(252, 264, 1), (252, 142, 1), (284, 112), (322, 96, 1), (360, 112), (392, 142, 1), (392, 264, 1)]).m
    f.pon(ho, "1f2c5c", 4, bulto=-1)
    ac = Trazo().curva([(261, 262, 1), (261, 148, 1), (290, 120), (322, 106, 1), (354, 120), (383, 148, 1), (383, 262, 1)]).m
    a, b = (X - 322) / 27, (Y - 108) / 30
    p, q = (a + b) % 1 - .5, (a - b) % 1 - .5
    f.pon(ac, mezcla("9a1c44", "f0486c", np.clip(.5 + .3 * ruido(20, 20, 5, 3) + .3 - np.maximum(np.abs(p), np.abs(q)) * .9, 0, 1)), 3, n=np.stack([(p + q) * 1.3, (p - q) * 1.3, np.ones_like(X)], 2), pulido=.35)
    for i in range(-4, 5):
        for j in range(0, 12):
            if (i + j) % 2 == 0:
                x, y = 322 + i * 13.5, 108 + 15 + j * 15
                if 0 < y < 250 and ac[int(y), int(x)] and ac[int(y) - 7, int(x)]:
                    metal(f, elipse(x, y, 2.6, 2.6), "f0c060", 1.5)
    f.rincon(ho & ~mueve(ho, 4, 8), 5, .6, ac)
    metal(f, Trazo().curva([(300, 92, 1), (304, 76, 1), (313, 86, 1), (322, 68, 1), (331, 86, 1), (340, 76, 1), (344, 92, 1)]).m, "f0c060", 2)
    f.pon(elipse(322, 86, 3, 3), "ff5c8c", 1, luz=.5)
    # Asiento y brazos con nieve encima.
    hielo(f, [(232, 276), (232, 240), (412, 240), (412, 276)], I, 95, 356)
    f.rincon(caja(240, 232, 164, 10), 5, .7)
    co = Trazo().curva([(250, 242, 1), (256, 230), (322, 224), (388, 230), (394, 242, 1), (322, 247)]).m
    f.sombra(co, 0, 4, 3, .5)
    pelaje(f, co, "e4e8f8", 4, 5)
    for s in (-1, 1):
        x = 322 + s * 96
        q = [(x - 18, 278), (x - 16, 206), (x + 16, 206), (x + 18, 278)]
        f.sombra(poli(*q), 5, 4, 5, .5)
        hielo(f, q, I, 97 + s, x + 5)
        f.pon(Trazo().curva([(x - 21, 211), (x - 12, 198), (x + 8, 196), (x + 21, 206), (x + 15, 214), (x + 4, 212), (x - 8, 217)]).m, mezcla("c0d0f4", "ffffff", np.clip(.6 + .5 * ruido(14, 8, 3, 3), 0, 1)), 5)
    # Braseros apagados, con su copete de nieve.
    for x in (178, 466):
        f.sombra(elipse(x, 322, 20, 5), 5, 1, 4, .6)
        t = Trazo().linea([(x, 290), (x - 12, 322)], 4).linea([(x, 290), (x + 12, 322)], 4).linea([(x, 288), (x, 318)], 4)
        metal(f, t.m, "4c5080", 2)
        metal(f, Trazo().curva([(x - 22, 276, 1), (x - 12, 292), (x + 12, 292), (x + 22, 276, 1)]).m, "545a8c", 4)
        f.pon(elipse(x, 276, 22, 5), "343864", 1)
        f.pon(elipse(x, 274, 17, 6), "dce6fc", 4)
    for x, y, k in ((250, 322, .62), (350, 318, .58), (288, 340, .8), (392, 346, .9), (212, 350, .9)):
        huella(f, x, y, k, "5c6cb0", "dce6fc", m)
    f.halo(322, 190, 190, "5cc8d8", .13, 150)
    f.foco(322, 40, 110, 170, "5ce0c0", .7)
    g = np.random.default_rng(9)
    for _ in range(90):
        x, y = int(g.integers(W - 1)), int(g.integers(H - 1))
        f.suma[y, x] += .3
    return f.revela("48549c", "a8b8f4", (-.5, -.6, .6), vin=.5, abajo="1c2c5c")


# --- Los ogros: la cima, con el farol vacío y con el farol encendido ---------------
def _ogro(f, x, y, k, s):
    """De espaldas, mirando la luz."""
    f.sombra(elipse(x, y + 1, 26 * k, 6 * k), (x - 322) * .1, 5, 5, .6)
    cu = Trazo().curva([(x - 23 * k, y, 1), (x - 25 * k, y - 20 * k), (x - 12 * k, y - 38 * k), (x + 12 * k, y - 38 * k), (x + 25 * k, y - 20 * k), (x + 23 * k, y, 1)]).m
    pelaje(f, cu, ("54405c", "4a4468", "5c4450")[s % 3], s, 9 * k)
    q = Trazo().curva([(x - 24 * k, y - 22 * k), (x - 8 * k, y - 14 * k), (x + 10 * k, y - 15 * k), (x + 24 * k, y - 24 * k), (x + 14 * k, y - 39 * k), (x - 14 * k, y - 39 * k)]).m
    tela(f, q, ("8a3c58", "3f6a78", "9a6a38")[s % 3], 7 * k, s, .6)
    for d in (-1, 1):
        f.pon(elipse(x + d * 15 * k, y - 50 * k, 5 * k, 4 * k), "6a7c5c", 2 * k)
    f.pon(elipse(x, y - 50 * k, 14.5 * k, 13 * k), "6f8460", 6 * k)
    pelaje(f, Trazo().curva([(x - 14 * k, y - 46 * k), (x - 10 * k, y - 62 * k), (x + 10 * k, y - 62 * k), (x + 14 * k, y - 46 * k), (x, y - 41 * k)]).m, "3c3048", s + 4, 4 * k)
    for d in (-1, 1):
        f.pon(Trazo().curva([(x + d * 6 * k, y - 59 * k, 1), (x + d * 13 * k, y - 66 * k), (x + d * 13 * k, y - 76 * k, 1), (x + d * 18 * k, y - 65 * k), (x + d * 12 * k, y - 55 * k, 1)]).m, "e0ccA4".lower(), 2 * k, pulido=.3)


def _cima(luz):
    f = Escena("a8688c" if luz else "b4c4dc")
    hor = (322, 232)
    if luz:
        c = cielo(f, ("141842", "2a2c66", "56468c", "9a5c90", "e08a80", "ffc48c"), 238, hor, "ffb070", 300, .3)
        estrellas(f, 200, 150, 6)
        nubes(f, 120, 50, ("3c2f6c", "7c4c84", "d47c80", "ffbc84"), hor, 5, .16, 210, 26, .85, 210)
    else:
        c = cielo(f, ("5c7cb0", "86a2cc", "b0c6e0", "d4deea", "f0ece4"), 238, (520, 60), "ffffff", 260, .25)
        nubes(f, 84, 64, ("7c92bc", "a4b6d4", "d4dfee", "ffffff"), (560, 10), 5, .02, 190, 32, .85, 200)
    f.niebla = borroso(c, 14)
    R, V = (("4c4478", "6a5a90"), ("a890c0", "f0c0b8")) if luz else (("62789e", "8499bc"), ("d8e4f2", "ffffff"))
    sol = (0, -.5, .6) if luz else (.5, -.65, .55)
    montes(f, [(180, 130, 58), (470, 130, 62), (322, 150, 44)], 234, R, V, 3, .46, .6)
    montes(f, [(56, 170, 96), (590, 180, 108)], 240, R, V, 8, .24, .6)
    G = ("3c4c6c", "6a7084") if luz else ("6c8c80", "a0b494")
    loma(f, 244, 20, G, 4, .36)
    loma(f, 262, 18, G, 11, .16)
    g = np.random.default_rng(3)
    for i in range(26):   # bosquecillos del valle
        x = g.integers(120, 530)
        if abs(x - 322) > 30:
            arbol(f, int(x), 252 + 5 * g.random(), .16, ("26384c", "3c5660", "5c7c6c", "8c9c7c") if luz else ("3c6454", "5c8868", "84a87c", "b0c49c"), ("3c2c40", "5c4450"), i, .3)
    for i, (x, an) in enumerate(((206, 14), (226, 11), (244, 15), (262, 11), (382, 13), (402, 15), (424, 12), (184, 11), (444, 14), (464, 10))):
        casa(f, x, 252 + 3 * (i % 2), an, 8, "b898a0" if luz else "ecdcc8", ("7c5c94", "5c6c94")[i % 2], "ffd070", i, .16, 1. if luz else .4, puerta=False, chimenea=False, nieve=None if luz else "f4f8ff")
        if luz:
            f.halo(x + an / 2, 249, 13, "ffb050", .35)
    casa(f, 307, 255, 30, 17, "f0d8b4", "8a5cc4", "ffdc80", 5, .05, 1. if luz else .7, nieve=None if luz else "f8fbff")
    if luz:
        f.halo(322, 246, 34, "ffb868", .4)
    f.velo(.35 * np.exp(-((Y - 262) / 9) ** 2) * (.6 + .6 * ruido(110, 10, 9, 3)))
    N_ = ("7c74b0", "e4cce0") if luz else ("b0c4e0", "fbfdff")
    m = nevada(f, 292, 22, N_, 8, 0, 300, 90)
    cl = "e8d4ec" if luz else "f8fbff"
    _pinar(f, ((98, 288, .74), (140, 282, .46), (552, 288, .78), (512, 283, .5), (30, 306, 1.3), (612, 310, 1.4)), cl)
    # El farol: cuatro patas de hierro y una jaula donde cabría una casa.
    H_, D_ = "5c6690", "3c4468"
    f.sombra(elipse(322, 306, 70, 10), 0, 2, 6, .5)
    if not luz:
        f.sombra(poli((262, 306), (372, 306), (270, 340), (120, 340)), 0, 0, 7, .3, m)
    t = Trazo()
    for s in (-1, 1):   # patas de atrás
        t.linea([(322 + s * 14, 198), (322 + s * 20, 246), (322 + s * 34, 292)], 7)
    metal(f, t.m, D_, 3)
    t = Trazo()
    for s in (-1, 1):
        t.linea([(322 + s * 24, 256), (322 - s * 20, 222)], 4)
        t.linea([(322 + s * 32, 276), (322 - s * 32, 276)], 3)
    metal(f, t.m, D_, 2)
    for s in (-1, 1):
        q = Trazo().linea([(322 + s * 22, 196), (322 + s * 31, 250), (322 + s * 58, 304)], 12).m
        metal(f, q, H_, 5)
        for y, x in ((222, 26), (254, 34), (280, 46)):
            metal(f, elipse(322 + s * x, y, 2.4, 2.4), "98a4c8", 1)
        metal(f, elipse(322 + s * 59, 304, 13, 5), H_, 3)
        f.pon(elipse(322 + s * 60, 307, 17, 5), cl, 3)
    ja = poli((264, 78), (380, 78), (366, 188), (278, 188))
    if luz:
        d = np.hypot((X - 322) / 1.0, (Y - 138) / 1.15)
        f.pon(ja, rampa(("fffbe4", "ffeca8", "ffc85c", "f89a3c"), d / 66), luz=1.)
        for i in range(3):
            llama(f, 322 + (i - 1) * 17, 178 - (i == 1) * 2, 1.7 + 1.9 * (i == 1))
        for x in (296, 322, 348):
            f.pon(caja(x - 7, 176, 14, 12), "b06a38", 3, luz=.4)
    else:
        v = ruido(60, 40, 7, 4)
        f.pon(ja, rampa(("8ca4c8", "b0c4de", "dce8f4"), .4 + .35 * v + (200 - Y) / 500), luz=.3, pulido=.5)
        f.sombra(caja(264, 78, 116, 10), 0, 2, 5, .6, ja)
        for a in (0, 62):   # reflejos del cristal
            q = poli((284 + a, 96), (298 + a, 96), (286 + a * .9, 150), (276 + a * .9, 150)) & ja
            f.suma[q] += .12
        for x in (296, 322, 348):
            f.pon(caja(x - 6, 174, 12, 14), "8a7c84", 3)
            f.pon(caja(x - 7, 172, 14, 4), "f4f8ff", 2)
        f.pon(Trazo().curva([(278, 188, 1), (284, 180), (310, 184), (340, 179), (364, 183), (366, 188, 1)]).m, "eef4fc", 3)
    t = Trazo()
    for x0, x1 in ((264, 278), (322, 322), (380, 366)):
        t.linea([(x0, 78), (x1, 188)], 7)
    t.linea([(270, 130), (374, 130)], 5)
    metal(f, t.m, H_ if not luz else "4c4464", 3)
    for x in (270, 322, 374):
        metal(f, elipse(x, 130, 5, 5), "c0a060", 3)
    ba = caja(284, 186, 76, 15)
    f.sombra(ba, 0, 5, 3, .5)
    metal(f, ba | caja(276, 184, 92, 6), H_, 4)
    te = Trazo().curva([(250, 84, 1), (290, 50), (312, 36, 1), (332, 36, 1), (354, 50), (394, 84, 1), (322, 90)]).m
    f.sombra(te, 0, 5, 4, .4)
    u = (X - 322) / 72
    metal(f, te, H_, 4, n=np.stack([u * 1.3 + .3 * np.sin(u * 22), np.full_like(X, -.5), np.full_like(X, .7)], 2))
    metal(f, caja(254, 82, 136, 5), H_, 2)
    f.pon(Trazo().curva([(246, 78), (284, 50), (308, 36), (336, 36), (360, 50), (398, 78), (384, 82), (366, 70), (348, 76), (328, 66), (306, 74), (286, 68), (264, 82)]).m,
          "fff0e0" if luz else "ffffff", 6)
    metal(f, elipse(322, 26, 10, 10) & ~elipse(322, 26, 5, 5) | caja(318, 32, 8, 7), "98a4c8", 2)
    for x, l in ((268, 12), (300, 8), (346, 10), (376, 13), (388, 7)):   # carámbanos
        f.pon(poli((x - 2, 84), (x + 2, 84), (x, 84 + l)), "dcecfc", 1, pulido=1., luz=.15)
    if luz:
        f.oc[t.m | te | ba] *= .3      # lo de delante queda a contraluz
        f.foco(322, 138, 60, 190, "ffb458", 1.5)
        f.foco(322, 230, 40, 130, "ffb060", .6)
        f.halo(322, 138, 250, "ff9c50", .26)
        f.halo(322, 138, 120, "ffc070", .16)
        for a in (-2.84, -2.5, -.64, -.3, .2, 2.94):
            rayos(f, poli((322, 138), (322 + 420 * cos(a - .07), 138 + 420 * sin(a - .07)), (322 + 420 * cos(a + .07), 138 + 420 * sin(a + .07))), "ffc878", .08, 7)
        for i, (x, k, y) in enumerate(((228, .62, 306), (420, .6, 306), (182, .86, 320), (462, .9, 320), (252, .44, 312), (398, .42, 313), (132, 1.12, 336), (512, 1.14, 338))):
            _ogro(f, x, y, k, i)
        brasas(f, 322, 170, 40, 190, 150, 7)
        return f.revela("54508c", "ff9c88", (0, -.5, .55), vin=.5, abajo="2c2448")
    for i in range(6):
        huella(f, 200 + i * 31, 350 - i * 8 - 7 * (i % 2), .84 - i * .09, "8ca4cc", "ffffff", m)
    for _ in range(110):
        x, y = int(g.integers(W - 2)), int(g.integers(H - 2))
        f.suma[y:y + 1 + (x % 5 == 0), x:x + 1 + (x % 5 == 0)] += .2
    return f.revela("768ec0", "dccdb8", sol, vin=.18, abajo="243450")


def cima():
    return _cima(False)


def cima_luz():
    return _cima(True)


# --- El dibujo de Migas: sin luces, que son ceras -------------------------------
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


def dibujo():
    """La tienda vista por un ogro pequeño: carboncillo y cuatro ceras. 176×104."""
    f = Fondo("f6e4c0")
    rng = np.random.default_rng(2)

    def cera(pts, col, g=2):
        f.linea([(x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), 1) for x, y in pts], col, g)
    for i in range(12):
        cera([(56 + i * 5, 84), (58 + i * 5, 52)], "e8a868", 3)
    for i in range(15):
        a = i / 14
        cera([(46 + a * 80, 51), (86 + (a - .5) * 14, 21 + abs(a - .5) * 12)], "9d6dff", 3)
    cera([(54, 86), (54, 50), (118, 50), (118, 86), (54, 86)], "4a2f3a")
    cera([(44, 51), (86, 17), (128, 51), (44, 51)], "4a2f3a")
    cera([(78, 86), (78, 64), (94, 64), (94, 86)], "753027", 3)
    for x in (60, 101):
        cera([(x, 58), (x + 11, 58), (x + 11, 69), (x, 69), (x, 58)], "4a2f3a")
        f.caja(x + 2, 60, 8, 8, "ffcf40")
    f.elipse(150, 20, 9, 9, "ffb040")
    for a in range(8):
        cera([(150 + 12 * cos(a * pi / 4), 20 + 12 * sin(a * pi / 4)), (150 + 17 * cos(a * pi / 4), 20 + 17 * sin(a * pi / 4))], "ffb040")
    cera([(8, 88), (60, 87), (120, 89), (168, 87)], "3b7d4f", 3)
    for x, k, col in ((22, 1.5, "4f7a4a"), (38, .8, "7fa84a"), (142, 1.2, "7440a8")):   # dos ogros y la maga
        cera([(x, 86), (x, 86 - 14 * k)], col, 3)
        f.elipse(x, 86 - 19 * k, 5 * k, 5 * k, col)
        cera([(x - 6 * k, 86 - 13 * k), (x + 6 * k, 86 - 13 * k)], col)
        if x == 142:
            f.poli([(x - 9, 61), (x, 44), (x + 9, 61)], "38275c")
        else:
            for s in (-1, 1):
                cera([(x + s * 3 * k, 86 - 23 * k), (x + s * 5 * k, 86 - 28 * k)], "4a2f3a")
    return f.imagen()[:104, :176]


def plano():
    """Lo que hay por detrás de las hojas: la villa desde arriba, con todo encendido. 176×104."""
    f = Fondo("f6e4c0")
    rng = np.random.default_rng(6)

    def tinta(pts, col="4a2f3a", g=1.4):
        f.linea([(x + rng.uniform(-.5, .5), y + rng.uniform(-.5, .5), 1) for x, y in pts], col, g)
    for p in ([(0, 92), (38, 78), (70, 66), (88, 58), (112, 48), (134, 34), (150, 20)], [(88, 58), (80, 82), (84, 104)], [(88, 58), (60, 44), (30, 40), (0, 32)], [(88, 58), (122, 70), (176, 78)]):
        for d in (-3, 3):
            tinta([(x, y + d) for x, y in p], "a8876c")
    casas = [(14, 18), (34, 24), (54, 20), (10, 52), (30, 58), (50, 54), (18, 84), (44, 88), (62, 78), (100, 82), (124, 88), (146, 90), (162, 64), (132, 56), (112, 30), (92, 22), (74, 32), (166, 44)]
    for i, (x, y) in enumerate(casas):
        f.poli([(x - 7, y), (x, y - 7), (x + 7, y)], ("b48ae0", "7ab4c4", "e0a0a0")[i % 3])
        tinta([(x - 7, y), (x, y - 7), (x + 7, y), (x - 7, y)])
        tinta([(x - 5, y), (x - 5, y + 7), (x + 5, y + 7), (x + 5, y)])
        f.caja(x - 2, y + 2, 4, 4, "ffb020")
    f.elipse(88, 58, 9, 6, "9ad4e0")
    tinta([(88 + 9 * cos(a), 58 + 6 * sin(a)) for a in np.linspace(0, 2 * pi, 12)])
    tinta([(88, 58), (88, 49)])
    # La academia, con su marca.
    f.caja(140, 14, 24, 12, "ffdc90")
    tinta([(140, 26), (140, 14), (152, 5), (164, 14), (164, 26), (140, 26)])
    for x in (145, 151, 157):
        tinta([(x, 26), (x, 17)])
    for r in (0, 1.6):
        tinta([(152 + (20 - r) * cos(a), 17 + (15.5 - r) * sin(a)) for a in np.linspace(.3, 2 * pi + .7, 20)], "a02b63", 1.6)
    # Los dos cortes: tres hojas que no se conocían.
    for x0 in (58, 117):
        x = x0
        pts = []
        for y in range(0, 105, 5):
            x = x0 + rng.uniform(-2.5, 2.5)
            pts.append((x, y))
        for d, col in ((1.4, "c8a47c"), (0, "fffaf0")):
            f.linea([(a + d, b, 1) for a, b in pts], col, 1.3)
    return f.imagen()[:104, :176]


ESCENAS = (desvan, plaza, tienda_antes, academia, estrella, plano, camino, tienda, tejado, nieve, campamento, cienaga, fragua, trono, cima, cima_luz, dibujo)


def _hacer(escena):
    return escena()


def main():
    sale = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/ui/episodios"
    sale.mkdir(exist_ok=True)
    quiero = [h for h in ESCENAS if len(sys.argv) < 2 or h.__name__ in sys.argv[1:]]
    with Pool(min(5, len(quiero))) as p:
        for hace, im in zip(quiero, p.imap(_hacer, quiero)):
            Image.fromarray(im).save(sale / f"{hace.__name__}.png", optimize=True)


if __name__ == "__main__":
    main()
