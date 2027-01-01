#!/usr/bin/env python3
"""Más fondos de episodio, con el mismo motor que fondos_vn.py: sitios que comparten
varios clientes, algunos a dos horas del día.

    python3 tools/personajes/fondos_gente.py [escena…]
"""
import sys
from math import cos, pi, sin

import numpy as np

import fondos_vn as F
from cosas_vn import *   # noqa: F403
from luz_vn import Escena, reduce

TODO = np.ones((H, W), bool)
LIBROS = F.COLORES


def estante(f, x0, y0, an, al, baldas, s=1, frascos=.25):
    """Librería empotrada, llena."""
    g = np.random.default_rng(s)
    cue = caja(x0, y0, an, al)
    f.sombra(cue, 0, 6, 6, .5)
    madera(f, cue, "4a2a2c", "8a543e", s, True, 4)
    h = (al - 10) / baldas
    for i in range(baldas):
        y = y0 + 6 + (i + 1) * h
        hue = caja(x0 + 7, y - h + 5, an - 14, h - 5)
        madera(f, hue, "2c1a2a", "4e3038", s + i, True, 0)
        f.rincon(caja(x0 + 4, y - h, an - 8, 11), 5, .9, hue)
        x = x0 + 10
        while x < x0 + an - 16:
            if g.random() < frascos:
                frasco(f, x + 7, y, .8 + .2 * g.random(), LIBROS[int(g.integers(7))], int(g.integers(3)), .6, .3)
                x += 16
                continue
            a = int(g.integers(5, 9))
            if x + a > x0 + an - 9:
                break
            libro(f, x, y, a, min(h - 8, g.integers(int(h * .55), int(h * .86))), rgb(LIBROS[int(g.integers(7))]) * .78, int(x))
            x += a if g.random() < .9 else a + 5
        madera(f, caja(x0 + 4, y, an - 8, 5), "60382f", "b0744e", s + i + 5, rel=2)
    madera(f, caja(x0 - 4, y0 - 5, an + 8, 9), "60382f", "ae724c", s + 2, rel=3)


def tablas(f, y0, osc, cla, s=22, fuga=190, ancho=3.2):
    """Suelo de tablas en fuga."""
    su = Y > y0
    u = (X - 320) / (Y - fuga + 1e-3)
    t = np.floor(u * ancho)
    madera(f, su, osc, cla, s, True, 0, n=(0, -.85, .5), pulido=.35)
    f.col[su] *= (.84 + .3 * np.random.default_rng(3).random(64)[(t.astype(int)) % 64])[su][:, None]
    f.col[su & (np.abs(u * ancho - t) < .05)] *= .45
    f.rincon(caja(0, y0 - 6, W, 12), 6, .7)
    return su


def farola(f, x, y, al, k=1., luz=1.):
    metal(f, caja(x - 2 * k, y - al, 5 * k, al) | elipse(x, y, 9 * k, 4 * k), "5a4a6c", 2)
    f.pon(poli((x - 6 * k, y - al), (x + 7 * k, y - al), (x + 9 * k, y - al - 22 * k), (x - 8 * k, y - al - 22 * k)), "ffdc90", luz=luz)
    metal(f, poli((x - 11 * k, y - al - 21 * k), (x + 12 * k, y - al - 21 * k), (x + 1, y - al - 33 * k)), "5a4a6c", 2)
    f.foco(x, y - al - 10 * k, 34, 110 * k, "ffb860", 1.5)
    f.halo(x, y - al - 10 * k, 74 * k, "ffb050", .34)


# --- El claro del bosque ------------------------------------------------------------
def bosque(noche=False):
    f = Escena("24386c" if noche else "b8d49c")
    g = np.random.default_rng(5)
    lu = (322, 70)
    c = cielo(f, ("121a44", "1e2c62", "2f4a80", "4a6a94") if noche else ("a8d8c8", "c8e8c0", "e4f4c0", "f4f8cc"), 240, lu, "a0b8f8" if noche else "fffbd8", 260, .6)
    f.niebla = borroso(c, 12)
    if noche:
        estrellas(f, 90, 120, 4)
        f.propia[np.hypot(X - lu[0], Y - lu[1]) < 24] = rgb("fbf4dc")
        f.halo(*lu, 120, "a8b8f8", .3)
    V = ("142c3c", "20485064"[:6], "35686a", "5f948a") if noche else ("2f5c44", "4f8848", "86b850", "d4dc70")
    T = ("1c2038", "3a3c5c") if noche else ("5a4440", "9a7458")
    loma(f, 214, 16, (V[1], V[2]), 3, .55)
    for i, (x, y, k, fg) in enumerate(((196, 222, .8, .6), (238, 216, .6, .68), (396, 216, .66, .66), (452, 224, .85, .58), (280, 212, .46, .74), (352, 212, .5, .72), (140, 232, 1.2, .42), (512, 234, 1.25, .4))):
        arbol(f, x, y, k, V, T, i + 2, fg)
    loma(f, 236, 12, (V[0], V[2]), 7, .16, 200, .5)
    # El claro, con su hierba y un tocón de mesa.
    cl = elipse(320, 300, 210, 60)
    f.pon(cl & (Y > 238), mezcla(V[1], V[3], np.clip(.6 + .4 * ruido(40, 10, 6, 4), 0, 1)), n=(0, -.9, .5))
    hierba(f, Y > 240, 5200, V, 5, 240, ("e8f0e0", "f8c8d0", "ffe890") if not noche else ("8ad8e8", "b4c8f8"), (2, 12))
    # Troncos grandes en primer término.
    for x, an, s in ((74, 52, 1), (560, 58, 2), (10, 40, 3), (632, 36, 4)):
        m = Trazo().curva([(x - an * .9, 372, 1), (x - an * .46, 300), (x - an * .38, 180), (x - an * .44, -10, 1), (x + an * .44, -10, 1), (x + an * .36, 170), (x + an * .46, 290), (x + an, 372, 1)]).m
        f.sombra(m, 10 if x < 320 else -10, 0, 9, .4)
        v = ruido(9, 70, s, 4)
        f.pon(m, mezcla(*T, np.clip(.45 + .5 * v, 0, 1)), 9, alto=v * 4)
        mu = m & (ruido(40, 60, s + 9, 4) > .25)
        f.col[mu] = (f.col * .4 + rgb(V[2]) * .6)[mu]
    for x, y, r, s in ((120, 322, 9, 0), (136, 330, 6, 1), (512, 318, 8, 2)):   # setas
        f.pon(caja(x - r * .25, y - r, r * .5, r), "f4e8d0", 1)
        f.pon(elipse(x, y - r, r, r * .7) & (Y < y - r * .8), "d8584c" if not noche else "6ac8d8", 3, pulido=.5, luz=.5 if noche else 0)
        for d in (-.5, .1, .5):
            f.pon(elipse(x + d * r, y - r * 1.25, r * .13, r * .1), "fff4e0")
        if noche:
            f.halo(x, y - r, r * 4, "60d0e0", .3)
    to = elipse(320, 268, 34, 9)
    f.sombra(mueve(to, 6, 18), 6, 6, 5, .5)
    madera(f, caja(286, 268, 68, 22) | elipse(320, 290, 34, 8), *T, 9, True, 4)
    f.pon(to, mezcla("c89468", "ecc898", np.clip(.5 + .5 * np.sin(np.hypot((X - 320), (Y - 268) * 3.6) * .9), 0, 1)) * (.6 if noche else 1), 1, n=(0, -.9, .4))
    rama(f, -1, 3, V[:3], T[0], n=230, largo=190, caida=36)
    rama(f, 1, 8, V[:3], T[0], n=230, largo=190, caida=34)
    for a in (-.5, -.28, -.08, .14, .34, .56):
        p = (lu[0] + a * 60, -20)
        rayos(f, poli(p, (p[0] + a * 420 - 16, 330), (p[0] + a * 420 + 26, 330), (p[0] + 12, -20)), "90a8f0" if noche else "fff4b0", .08 if noche else .16, 5)
    for _ in range(70):   # polen o luciérnagas
        x, y = int(g.integers(130, 510)), int(g.integers(90, 300))
        f.suma[y:y + 1 + noche, x:x + 1 + noche] += rgb("d8ff90" if noche else "fffbd0") * (.3 + .6 * g.random())
        if noche and g.random() < .5:
            f.halo(x, y, 9, "b0f070", .35)
    f.velo(.22 * np.exp(-((Y - 232) / 14) ** 2))
    return f.revela("4458a0" if noche else "7ca48c", "90a8e8" if noche else "fff0b0", (0, -.75, .5), vin=.45, abajo="203048" if noche else "506838")


# --- La cocina de la fonda ------------------------------------------------------------
def cocina():
    f = Escena("6a4450")
    g = np.random.default_rng(7)
    f.pon(TODO, mezcla("d0a07c", "f0cca0", np.clip(.5 + .5 * ruido(70, 50, 2, 5), 0, 1)), alto=ruido(18, 14, 4, 4))
    q = (Y > 150) & (Y < 246)   # azulejos
    a, b = X % 22, (Y - 150) % 22
    ta = ((X // 22 + (Y - 150) // 22) % 2 == 0)
    f.pon(q, np.where(ta[..., None], rgb("e8ecdc"), rgb("6aa0a8")) * np.where((a < 1) | (b < 1), .62, 1)[..., None], pulido=.5, alto=np.where((a < 1) | (b < 1), -1, 0))
    madera(f, caja(0, 146, W, 6), "60382f", "b0744e", 2)
    # El horno, con su campana.
    ho = poli((238, 250), (238, 118), (262, 60), (272, -4), (368, -4), (378, 60), (402, 118), (402, 250))
    f.sombra(ho, 0, 5, 10, .5)
    f.pon(ho, mezcla("c89074", "ecc4a0", np.clip(.5 + .5 * ruido(40, 40, 8, 4), 0, 1)), 8)
    lad = caja(238, 126, 164, 124)
    sillares(f, 238, 126, 164, 124, "8a4440", "d0806a", 5, 24, 11, "5a2c30")
    madera(f, caja(228, 112, 184, 15), "54302c", "9a6244", 6, rel=4)
    bo = elipse(320, 200, 54, 52) & (Y < 226) | caja(266, 200, 108, 26)
    f.pon(elipse(320, 200, 64, 62) & (Y < 226) & lad, "a85c4c", 4)
    f.pon(bo, "1c1018")
    f.rincon(~bo & lad, 6, .6, bo)
    hoguera(f, 320, 224, 88, 50, 3, 7)
    brasas(f, 320, 220, 40, 50, 50, 5)
    f.pon(bo & (Y > 219), mezcla("5a2420", "ff8a3c", np.clip(.5 + .6 * ruido(9, 5, 4, 3), 0, 1)), 1, luz=.6)
    f.foco(320, 206, 40, 230, "ff9a50", 1.9)
    f.halo(320, 200, 190, "ff8a40", .3)
    # Cacharros colgando de una barra a cada lado.
    for x0, s in ((20, 1), (440, 2)):
        metal(f, caja(x0, 34, 180, 4), "8a6a4c", 1)
        for i, (r, k) in enumerate(((17, "d88450"), (13, "c8ccd8"), (20, "d88450"), (12, "b06840"), (15, "c8ccd8"))):
            x = x0 + 20 + i * 36
            f.pon(caja(x, 38, 2, 10), "5a4448")
            m = caja(x - 2, 46, 5, 30) | elipse(x, 76 + r, r, r)
            f.sombra(m, 4, 6, 3, .45)
            metal(f, m, k, 3)
            f.pon(elipse(x, 76 + r, r * .72, r * .72), rgb(k) * .8, 2, pulido=.9, bulto=-1)
    for x, s in ((212, 1), (428, 2)):   # ristras
        for i in range(9):
            f.pon(elipse(x + (-1) ** i * 4, 20 + i * 9, 6, 5.4), ("f0e4d0", "c84a3c")[s - 1], 2, pulido=.5)
    # La mesa, con harina, verduras y una olla.
    me = poli((0, 248), (W, 248), (W, 286), (0, 286))
    f.rincon(caja(0, 238, W, 12), 6, .7)
    madera(f, me, "9a6444", "e0ac78", 11, rel=0, n=(0, -.88, .5), pulido=.3)
    madera(f, caja(0, 286, W, 10), "7c4c38", "c08a5c", 12, rel=3)
    madera(f, caja(0, 296, W, 70), "4c2b2c", "84503c", 13, rel=0)
    f.rincon(caja(0, 292, W, 14), 8, .9)
    f.pon(elipse(320, 268, 74, 12) & me, "f8f0e0", n=(0, -.9, .5), alto=ruido(10, 4, 2, 4) * 2)
    for x, r, k in ((214, 13, "d8503c"), (236, 10, "e8a03c"), (196, 10, "7aa848"), (428, 12, "9a5cb0"), (450, 9, "d8503c"), (470, 12, "e8a03c")):
        f.sombra(elipse(x, 264, r, 4), 2, 1, 2, .6)
        f.pon(elipse(x, 264 - r * .8, r, r * .86), k, 5, pulido=.5)
        f.pon(caja(x - 1, 264 - r * 1.8, 3, 5), "5c7a3c", 1)
    f.sombra(elipse(320, 264, 42, 7), 0, 2, 3, .6)
    metal(f, caja(284, 226, 72, 34) | elipse(320, 260, 36, 7), "8a92a8", 6)
    metal(f, elipse(320, 226, 38, 7), "b8c0d0", 2)
    f.pon(elipse(320, 226, 33, 5), "c8682c", luz=.3, n=(0, -.9, .4))
    humo(f, 320, 222, 110, 18, "fff0e0", 3, .5)
    vig = caja(0, 0, W, 9)
    f.sombra(vig, 0, 7, 5, .6)
    madera(f, vig, "4a2c2c", "80503c", 20, rel=3)
    return f.revela("7a5c64", "ffd0a0", (-.2, -.5, .8), vin=.45, abajo="5a3428")


# --- El embarcadero -------------------------------------------------------------------
def puerto():
    f = Escena("e8b8a0")
    sol = (322, 150)
    c = cielo(f, ("3c5a98", "6a84b8", "b89cc0", "f0a894", "ffd49c"), 176, sol, "fff0c0", 240, .55)
    nubes(f, 52, 40, ("6a74ac", "a890bc", "e8a8a4", "ffd0a8", "fff0d4"), sol, 6, .1, 200, 28, .95, 140)
    f.propia[elipse(*sol, 19, 19)] = rgb("fffae0")
    f.niebla = borroso(c, 12)
    montes(f, [(70, 150, 42), (610, 130, 50)], 176, ("6c6c9c", "8c84a8"), ("6c6c9c", "8c84a8"), 3, .55, 0)
    # Faro en su peñón.
    pe = Trazo().curva([(440, 186, 1), (462, 166), (500, 158), (540, 164), (566, 186, 1)]).m
    piedra(f, pe, "5a5070", "9a8a94", 4, 5, fog=.15)
    t = poli((490, 164), (494, 84), (514, 84), (518, 164))
    f.pon(t, np.where(((Y - 84) // 16 % 2 == 0)[..., None], rgb("f4ece0"), rgb("d0584c")), 5, fog=.1)
    metal(f, caja(488, 79, 32, 6), "5a4a6c", 1)
    f.pon(caja(495, 62, 18, 17), "fff0b0", luz=1.)
    f.pon(poli((490, 63), (518, 63), (504, 46)), "d0584c", 2)
    f.halo(504, 70, 60, "ffe090", .45)
    rayos(f, poli((504, 70), (250, 24), (250, 62)), "fff0b0", .14, 4)
    agua(f, 178, "4a84a8", .6, 3)
    f.propia[Y > 178] += (rgb("ffcc80") * (np.exp(-((X - 322 + 9 * ruido(30, 4, 8, 2)) / (10 + (Y - 178) * .5)) ** 2) * (ruido(26, 2.4, 9, 2) > -.1) * .5)[..., None])[Y > 178]
    # Un barco de vela, a lo lejos, y una barca amarrada.
    madera(f, Trazo().curva([(150, 190, 1), (206, 190, 1), (198, 202), (160, 202)]).m, "5c3a3c", "a8704c", 4)
    f.pon(caja(177, 130, 2, 60), "5c3a3c")
    for p, k in (([(175, 186), (175, 134), (150, 180)], "f8ecd8"), ([(182, 184), (182, 140), (206, 182)], "f0d0b0")):
        f.pon(poli(*p), k, 4, luz=.15)
    # El muelle: tablones en fuga y norays.
    mu = poli((214, 262), (426, 262), (560, 372), (80, 372))
    f.sombra(mu, 0, 8, 6, .6)
    q = np.floor((Y - 250) ** .86 / 4.2)
    madera(f, mu, "6a4844", "c49470", 9, rel=0, n=(0, -.88, .5), pulido=.2)
    f.col[mu] *= (.82 + .32 * np.random.default_rng(6).random(64)[q.astype(int) % 64])[mu][:, None]
    f.col[mu & ((Y - 250) ** .86 / 4.2 - q < .12)] *= .4
    madera(f, caja(212, 260, 216, 6), "4c3034", "8a5c4c", 3)
    for x, y, k in ((226, 276, .8), (414, 276, .8), (176, 318, 1.15), (466, 318, 1.15)):
        m = caja(x - 7 * k, y - 34 * k, 14 * k, 40 * k)
        f.proyecta(m, y + 4, .3, .5, 2, .4)
        madera(f, m, "4c3034", "9a6a54", int(x), True, 4)
        f.pon(elipse(x, y - 34 * k, 7 * k, 3 * k), "c49470", 1)
        for d in (14, 18, 22):
            f.pon(Trazo().linea([(x - 8 * k, y - d * k), (x, y - (d - 2) * k), (x + 8 * k, y - d * k)], 2.4 * k).m, "e0cca0", 1)
    f.pon(Trazo().linea([(226, 258), (200, 276), (176, 290)], 2).linea([(414, 258), (440, 276), (466, 290)], 2).m, "d8c090", 1)
    for x, y, k in ((262, 76, 1), (290, 62, .7), (236, 54, .8), (388, 84, .8)):   # gaviotas
        f.pon(Trazo().linea([(x - 9 * k, y - 4 * k), (x - 4 * k, y - 5 * k), (x, y), (x + 4 * k, y - 5 * k), (x + 9 * k, y - 4 * k)], 1.6).m, "f8f4f0", luz=.5)
    f.halo(*sol, 300, "ffa870", .3)
    return f.revela("6a6a9c", "ffc490", (0, -.55, .5), vin=.42, abajo="40405c")


# --- El río, con su puente ----------------------------------------------------------------
def rio():
    f = Escena("c0dce4")
    sol = (420, 40)
    c = cielo(f, ("5aa0dc", "88c0e8", "b8dcec", "e4f0e8"), 200, sol, "fffbe0", 240, .5)
    N = ("9ab8dc", "c8dcf0", "eef6fc", "ffffff")
    for x, y, k, s in ((150, 66, 1.1, 2), (330, 44, .7, 3), (530, 80, .9, 4)):
        cumulo(f, x, y, k, N, (.5, -.8), s)
    f.niebla = borroso(c, 12)
    montes(f, [(200, 200, 70), (460, 190, 60)], 186, ("7c94b8", "9cb4c8"), ("e8f0f8", "ffffff"), 6, .42, .3, 1)
    V = ("2f6048", "4f8c4c", "88b850", "d0d870")
    loma(f, 182, 22, ("5c9060", "88b468"), 3, .34)
    for i, (x, an, al) in enumerate(((246, 26, 16), (276, 22, 14), (372, 24, 15), (400, 28, 18))):
        casa(f, x, 180, an, al, "f0dcc0", ("8a5cc4", "4a9a9c", "c8685c")[i % 3], "6a7ab0", i, .25, .2)
    for x, k, s in ((40, 1.15, 1), (110, .8, 2), (200, .5, 3), (440, .6, 4), (540, .9, 5), (610, 1.2, 6)):
        arbol(f, x, 206, k, V, ("5a4440", "8c6858"), s, .1)
    loma(f, 206, 8, ("4f8c4c", "88b050"), 8, .05, 220, .5)
    # El puente: un arco de piedra, con el agua por debajo.
    pu = (Y > 172 + 26 * ((X - 320) / 150) ** 2) & (np.abs(X - 320) < 150) & (Y < 216)
    ar = elipse(320, 222, 66, 34)
    sillares(f, 168, 168, 304, 50, "7c6c80", "c8b4ac", 4, 22, 10, "4a3c50", "6c8c5c", mascara=pu & ~ar)
    f.pon(elipse(320, 222, 74, 42) & ~ar & (Y < 216), "d8c4b4", 2)
    pr = (np.abs(Y - 170 - 26 * ((X - 320) / 150) ** 2) < 4) & (np.abs(X - 320) < 154)
    f.sombra(pr, 0, 4, 2, .5)
    piedra(f, pr, "9a8a94", "e0d0c0", 7, 2)
    agua(f, 214, "3c8cb0", .62, 5)
    f.velo(.14 * np.exp(-((Y - 214) / 7) ** 2))
    # Orilla de acá, con piedras, juncos y nenúfares.
    b = 292 + 12 * np.sin(X / 90) + 5 * ruido(40, 20, 5, 3) - 20 * np.abs((X - 320) / 320) ** 2
    o = Y > b
    f.sombra(o, 0, -4, 4, .4)
    f.pon(o, mezcla("5a8c48", "a0c060", np.clip(.5 + .5 * ruido(50, 12, 3, 4), 0, 1)), n=(0, -.9, .5))
    f.pon((Y > b) & (Y < b + 5), "b89c78", 2)
    hierba(f, o, 3600, V, 5, 270, ("ffe6b0", "f8a8b8", "ffffff", "c8a0e0"), (2, 11))
    for x, y, r in ((232, 296, 13), (254, 302, 8), (396, 300, 11), (160, 290, 10), (490, 288, 14)):
        f.sombra(elipse(x, y + 2, r * 1.2, r * .4), 2, 2, 2, .5)
        piedra(f, elipse(x, y, r * 1.15, r * .72), "7c7488", "c4bcb8", int(x), 4)
    for x, y, h, s in ((96, 292, 76, 1), (126, 296, 56, 2), (548, 286, 80, 3), (520, 292, 54, 4)):
        junco(f, x, y, h, 1., s)
    for x, y, r in ((270, 250, 12), (300, 262, 9), (372, 246, 11), (420, 260, 13)):
        f.pon(elipse(x, y, r, r * .32) & ~poli((x, y), (x + r, y - 3), (x + r, y + 2)), "6aa858", 1, n=(0, -.9, .5))
        f.pon(elipse(x - 2, y - 2, 3.4, 2.4), "f8c0d0", 1, luz=.2)
    rama(f, 1, 8, ("2f5c44", "4f8848", "86b850"), "4a3838", n=180, largo=150, caida=30)
    f.halo(*sol, 220, "fff4c0", .25)
    return f.revela("7c9cb8", "fff0c8", (.3, -.7, .55), vin=.35, abajo="4c6a58")


# --- La primera duna --------------------------------------------------------------------
def duna():
    f = Escena("f0c8a0")
    sol = (322, 92)
    c = cielo(f, ("5a7cc0", "8ca4cc", "d8b8b8", "f8cc98", "ffe4a8"), 200, sol, "fff8d0", 260, .55)
    nubes(f, 50, 14, ("a8a4c8", "e0b8b4", "ffe0b8", "fff4dc"), sol, 7, .25, 260, 9, .7, 110)
    f.propia[elipse(*sol, 24, 24)] = rgb("fffce4")
    f.niebla = borroso(c, 12)
    def dun(cx, y, an, al, s, fg, osc, cla):
        u = (X[0] - cx) / an
        cr = y - al * np.exp(-u * u * 1.6) + 3 * curva(X[0], 90, s, 2)
        m = Y >= cr[None]
        fi = X - cx - (Y - y + al) * (.9 + .3 * np.sin(Y / 40 + s)) - 8 * ruido(60, 40, s, 3)   # la arista
        so = 1 / (1 + np.exp(-fi / 3))
        on = np.sin((Y * 1.3 + X * .16 + 5 * ruido(60, 14, s, 3)) * .9)
        f.pon(m, mezcla(cla, osc, np.clip(so * .8 + .1 + .06 * on, 0, 1)), n=np.stack([so * 1.1 - .4, np.full_like(X, -.7), np.full_like(X, .6)], 2), alto=on * .5, fog=fg)
    dun(140, 204, 170, 50, 1, .5, "b08078", "f0c48c")
    dun(500, 206, 190, 62, 2, .44, "a87874", "f4c88c")
    dun(330, 224, 210, 34, 3, .28, "a87070", "f8cc8a")
    for x, k, s in ((214, .5, 1), (228, .38, 2), (430, .44, 3)):   # palmeras del oasis
        y = 218
        f.pon(Trazo().linea([(x, y), (x + 4 * k, y - 30 * k), (x + 12 * k, y - 62 * k)], 5 * k).m, "7c5a50", 1, fog=.2)
        for a in np.linspace(-2.9, .1, 8):
            f.pon(Trazo().curva([(x + 12 * k, y - 62 * k, 1), (x + 12 * k + 22 * k * cos(a), y - 62 * k + 22 * k * sin(a) - 4 * k), (x + 12 * k + 40 * k * cos(a), y - 50 * k + 30 * k * sin(a), 1), (x + 12 * k + 20 * k * cos(a), y - 58 * k + 18 * k * sin(a))]).m, "4c7c58", 1, fog=.16)
    dun(90, 290, 300, 62, 4, .1, "a06460", "f4bc78")
    dun(560, 300, 280, 76, 5, .06, "9c6060", "f8c47c")
    su = Y > 262
    on = np.sin((Y * .9 + 6 * ruido(80, 16, 9, 3) + X * .05) * (1.5 - (Y - 262) / 130))
    f.pon(su & (Y > 266 + 6 * np.sin(X / 70)), mezcla("d8986c", "ffd898", np.clip(.55 + .25 * on + .2 * ruido(60, 14, 8, 4), 0, 1)), n=(0, -.85, .5), alto=on * 1.3)
    # La merienda: manta, cesta, tetera y dos mochilas.
    ma = poli((226, 276), (414, 276), (446, 304), (194, 304))
    f.sombra(ma, 0, 3, 3, .4)
    cu = (np.floor((X - 320) / (Y - 190) * 7) + np.floor((Y - 276) / 7)) % 2 == 0
    f.pon(ma, np.where(cu[..., None], rgb("d8584c"), rgb("fbf0e0")), 1, n=(0, -.88, .5), alto=ruido(18, 7, 3, 3) * 2)
    ce = caja(352, 262, 44, 24)
    f.sombra(ce, -5, 4, 4, .5)
    f.pon(ce, np.where(((X // 4 + Y // 4) % 2 == 0)[..., None], rgb("c08850"), rgb("9a6440")), 3)
    f.pon(Trazo().linea([(356, 262), (360, 240), (388, 240), (392, 262)], 3).m, "a87048", 1)
    for x in (360, 372, 384):
        f.pon(elipse(x, 262, 7, 5), "e8b070", 2)
    metal(f, elipse(268, 276, 15, 12) | caja(262, 260, 12, 6) | Trazo().linea([(280, 276), (292, 266), (294, 262)], 4).m, "d0904c", 3)
    f.pon(Trazo().linea([(254, 272), (246, 266), (250, 284)], 2).m, "a06838")
    for x in (308, 330):
        f.pon(caja(x - 7, 280, 14, 11), "f4ece0", 2)
        f.pon(elipse(x, 280, 7, 2.4), "b06c3c")
    for a in np.arange(-3, .1, .34):
        rayos(f, poli(sol, (sol[0] + 420 * cos(a), sol[1] + 420 * sin(a)), (sol[0] + 420 * cos(a + .1), sol[1] + 420 * sin(a + .1))), "ffe0a0", .06, 6)
    f.halo(*sol, 300, "ffc080", .26)
    return f.revela("8c7ca4", "ffdca0", (-.5, -.6, .5), vin=.38, abajo="7a4c44")


# --- La puerta del emporio, por fuera -----------------------------------------------------
def puerta(dia=False):
    f = Escena("b8c8e4" if dia else "30386c")
    g = np.random.default_rng(8)
    k = 1 if dia else 0
    # Fachada: entramado, con el escaparate a cada lado de la puerta.
    f.pon(TODO, mezcla(("7c6c94", "e0c4a4")[k], ("a890b0", "f4dcb8")[k], np.clip(.5 + .5 * ruido(80, 60, 2, 5), 0, 1)), alto=ruido(16, 12, 4, 4) * 1.4)
    sillares(f, 0, 232, W, 64, ("4c4468", "8a7c8c")[k], ("7c7094", "c4b4b0")[k], 4, 36, 17, ("241e3c", "5a4c5c")[k], "4c6c54")
    def viga(m, s, pie=False):
        f.sombra(m, 3, 4, 3, .5)
        madera(f, m, "4a2c34", "8c5a48", s, pie, 3)
    for x in (4, 196, 428, 620):
        viga(caja(x, 0, 16, 240), x, True)
    viga(caja(0, 54, W, 14), 3)
    viga(caja(0, 222, W, 12), 4)
    for s in (-1, 1):   # escaparates
        x0 = 320 + s * 210 - 74
        cri = caja(x0, 92, 148, 112)
        f.sombra(caja(x0 - 8, 84, 164, 128), 0, 4, 5, .5)
        madera(f, caja(x0 - 8, 84, 164, 128), "4a2c34", "9a6450", 9 + s, rel=4)
        f.pon(cri, rampa(("ffb85c", "ffdc90", "ffc468"), (Y - 92) / 112) if not dia else rampa(("5a5a8c", "7c6c98", "a8808c"), (Y - 92) / 112), luz=.16 if dia else .8)
        for y in (146, 200):
            madera(f, caja(x0, y, 148, 5), "60382f", "b0744e", 5, rel=1)
            for i in range(7):
                kk = .8 + .3 * g.random()
                frasco(f, x0 + 13 + i * 20 + g.integers(-3, 4), y, kk, LIBROS[int(g.integers(7))], int(g.integers(3)), .7, .5)
        for d in (48, 98):
            madera(f, caja(x0 + d, 92, 4, 112), "4a2c34", "8c5a48", 7, True, 1)
        # Toldo a rayas.
        t = poli((x0 - 6, 66), (x0 + 154, 66), (x0 + 166, 96), (x0 - 18, 96))
        f.sombra(t, 0, 10, 5, .55)
        ra = np.floor((X - x0 - 74) / (80 + (Y - 66) * .4) * 6) % 2 == 0
        f.pon(t, np.where(ra[..., None], rgb("7a4cb8"), rgb("f4e8d8")), 2, n=(0, -.6, .7))
        for i in range(12):
            f.pon(elipse(x0 - 10 + i * 15.3, 96, 7.6, 6) & (Y > 95), "7a4cb8" if i % 2 else "f4e8d8", 2)
        for i in range(9):   # jardinera
            arb = elipse(x0 + 8 + i * 17, 222 - 4 * (i % 2), 10, 8)
            f.pon(arb, mezcla("2f5c44", "7cb054", np.clip(.5 + .5 * ruido(5, 4, i, 3), 0, 1)), 3)
            f.pon(elipse(x0 + 8 + i * 17, 216 - 4 * (i % 2), 3, 2.6), ("f07a90", "ffd060", "c090f0")[i % 3], 1, luz=.1)
        madera(f, caja(x0 - 4, 224, 156, 14), "60382f", "b0744e", 15, rel=3)
        if not dia:
            f.foco(x0 + 74, 150, 50, 130, "ffb050", 1.1)
            f.halo(x0 + 74, 150, 130, "ffa040", .2)
    # La puerta morada, redonda por arriba.
    pu = elipse(320, 130, 50, 52) & (Y < 131) | caja(270, 130, 100, 152)
    ma = elipse(320, 130, 62, 64) & (Y < 131) | caja(258, 130, 124, 152)
    f.sombra(ma, 0, 4, 8, .6)
    sillares(f, 256, 64, 128, 220, ("5c5278", "a898a0")[k], ("8c80a4", "dcccc0")[k], 6, 22, 15, ("241e3c", "5a4c5c")[k], mascara=ma)
    f.sombra(pu, 0, 0, 3, .8)
    madera(f, pu, "4c2c84", "8c5cd0", 8, True, 4)
    for x in (288, 304, 320, 336, 352):
        f.col[caja(x, 78, 1, 204) & pu] *= .5
    for y in (150, 244):
        metal(f, caja(270, y, 84, 7), "c89448", 2)
    lu_ = elipse(320, 122, 17, 17)
    metal(f, elipse(320, 122, 22, 22), "c89448", 3)
    f.pon(lu_, "ffdc90", luz=.9 if not dia else .25)
    f.pon(elipse(324, 120, 9, 9) & ~elipse(329, 118, 8, 8), "7a4cb8")
    metal(f, elipse(360, 204, 5, 5), "e8b850", 2)
    # El farol que cuelga a su lado: aquí vive alguien.
    fx, fy = 404, 124
    metal(f, caja(384, 92, 26, 4) | Trazo().linea([(386, 110), (400, 96)], 3).m | caja(fx - 1, 94, 2, 14), "5a4a6c", 1)
    f.pon(caja(fx - 11, fy - 10, 22, 28), rampa(("fff4c8", "ffc860", "ffe8a0"), (Y - fy + 10) / 28), luz=1. if not dia else .5)
    metal(f, poli((fx - 15, fy - 9), (fx + 15, fy - 9), (fx + 5, fy - 19), (fx - 5, fy - 19)) | caja(fx - 13, fy + 17, 26, 5) | caja(fx - 12, fy - 10, 2, 28) | caja(fx + 10, fy - 10, 2, 28), "5a4a6c", 2)
    if not dia:
        f.foco(fx, fy + 4, 40, 150, "ffb860", 1.9)
        f.halo(fx, fy + 4, 110, "ffb050", .4)
    # Escalones y calle.
    for i, (y, a) in enumerate(((280, 78), (290, 96))):
        e = caja(320 - a, y, 2 * a, 12)
        f.sombra(e, 0, 4, 3, .6)
        piedra(f, e, ("6a5f88", "a89ca4")[k], ("a094b0", "e0d4c8")[k], i, 2)
        f.pon(caja(320 - a, y, 2 * a, 4), ("a89cc0", "ece0d4")[k], 1, n=(0, -.9, .4))
    ca = Y > 302
    sillares(f, 0, 302, W, 60, ("4a4470", "9a8c98")[k], ("7a7098", "d0c0b8")[k], 9, 44, 11, ("241e3c", "6a5c68")[k], n=(0, -.85, .5), pulido=.4)
    f.rincon(caja(0, 294, W, 12), 6, .7, ~caja(224, 280, 192, 24))
    for x, r in ((244, 13), (396, 13)):   # tiestos
        f.sombra(elipse(x, 302, r, 4), 2, 1, 2, .6)
        f.pon(poli((x - r, 278), (x + r, 278), (x + r * .7, 302), (x - r * .7, 302)), "b4624a", 4)
        co = Copas()
        for _ in range(70):
            a, q = -pi * g.random(), g.random() ** .6 * 22
            co.hoja(x + cos(a) * q * .8, 276 + sin(a) * q * 1.3, 4, 2, rampa(("26443c", "4a7a4a", "8fb45c"), np.array([g.random()]))[0], (cos(a), sin(a), .5), a)
        co.pon(f)
    return f.revela(*(("8c98b8", "ffe8c0") if dia else ("424a88", "8494d8")), (-.35, -.6, .7), vin=.45, abajo="6a5c50" if dia else "28284c")


def puerta_dia():
    return puerta(True)


# --- La casa donde siempre se detiene ------------------------------------------------------
def casa_vieja():
    f = Escena("3c4468")
    g = np.random.default_rng(9)
    f.pon(TODO, mezcla("4c5478", "7c84a0", np.clip(.5 + .6 * ruido(90, 70, 3, 5), 0, 1)), alto=ruido(20, 18, 4, 4) * 1.6)
    ray = np.abs((X % 26) - 13) < 4   # papel a rayas, desvaído y a jirones
    pap = (Y < 196 + 30 * ruido(60, 20, 6, 4)) & (ruido(70, 60, 12, 4) < .5)
    f.pon(pap & ray, "8a86a8")
    f.col[pap & ~ray] = f.col[pap & ~ray] * .5 + rgb("6c7096") * .5
    de = (ruido(60, 50, 21, 4) > .58) & (Y < 200)
    sillares(f, 0, 0, W, 200, "5a4c60", "8c7c88", 6, 24, 11, "2c2640", mascara=de)
    # Ventana con luna, y su luz en el suelo.
    vx, vy, an, al = 176, 50, 88, 118
    cri = caja(vx, vy, an, al)
    f.sombra(caja(vx - 9, vy - 9, an + 18, al + 18), 0, 5, 5, .6)
    madera(f, caja(vx - 9, vy - 9, an + 18, al + 18), "3c3448", "7c6c7c", 4, rel=4)
    f.pon(cri, (0, 0, 0))
    f.propia[cri] = rampa(("1c2858", "34488c", "6c84bc"), (Y - vy) / al)[cri]
    d = np.hypot(X - 232, Y - 84)
    f.propia[cri & (d < 15)] = rgb("fbf4dc")
    f.propia[cri] += (rgb("a0b4f0") * (np.clip(1 - d / 60, 0, 1) ** 2 * .6)[..., None])[cri]
    for x, k in ((188, .6), (250, .7)):
        q = arbol  # ramas peladas
        f.propia[Trazo().linea([(x, vy + al), (x + 3, vy + 70), (x - 8, vy + 40)], 2.4).linea([(x + 3, vy + 70), (x + 14, vy + 46)], 1.4).m & cri] = rgb("182040")
    madera(f, caja(vx + an / 2 - 2, vy, 4, al) | caja(vx, vy + 54, an, 4), "3c3448", "7c6c7c", 6, True, 1)
    # Chimenea apagada, con repisa: un reloj parado y dos retratos vueltos.
    ch = caja(366, 120, 130, 130)
    f.sombra(ch, -4, 5, 8, .6)
    sillares(f, 366, 120, 130, 130, "4c4868", "8c88a4", 5, 26, 13, "24203c")
    bo = elipse(431, 206, 38, 36) & (Y < 207) | caja(393, 206, 76, 44)
    f.pon(bo, "14121e")
    f.pon(elipse(431, 250, 30, 7) & (Y < 250), "6a6478", 2, alto=ruido(6, 4, 3, 3) * 2)
    re = caja(354, 108, 154, 13)
    f.sombra(re, 0, 6, 4, .6)
    madera(f, re, "4a3a4c", "8c7480", 7, rel=3)
    madera(f, caja(416, 70, 30, 38) | elipse(431, 72, 15, 11), "4a3844", "8a6a68", 9, rel=3)
    f.pon(elipse(431, 84, 10, 10), "e8e4d8", 1, luz=.14)
    f.pon(Trazo().linea([(431, 84), (431, 77)], 1.4).linea([(431, 84), (436, 87)], 1.4).m, "2b1b35")
    for x in (382, 480):
        madera(f, caja(x - 11, 80, 22, 28), "5a4450", "9a7c78", x, rel=2)
        f.pon(caja(x - 7, 84, 14, 20), "a8a0b4", 1)
    # El marco de la puerta, con un nombre tallado y las rayas de crecer.
    madera(f, caja(282, 34, 10, 216) | caja(344, 34, 10, 216) | caja(282, 30, 72, 10), "4a3844", "a08478", 11, True, 3)
    f.pon(caja(292, 40, 52, 210), "0e1020")
    f.propia[caja(292, 40, 52, 210)] = mezcla("0e1020", "2c3c70", np.clip((Y - 90) / 170, 0, 1))[caja(292, 40, 52, 210)]
    for i in range(6):
        f.pon(caja(345, 96 + i * 20, 7, 2), "e8d8b8", luz=.25)
    f.pon(caja(284, 128, 2, 9) | caja(284, 128, 5, 2) | caja(284, 132, 5, 2) | caja(284, 136, 5, 2) | caja(289, 129, 1, 3) | caja(289, 133, 1, 3) | caja(284, 142, 1, 8) | caja(288, 142, 1, 8) | caja(284, 149, 5, 2), "f0dcb4", luz=.35)
    su = tablas(f, 250, "4c4458", "8a7c8c")
    f.propia[su] += (rgb("5c74b8") * (borroso(poli((150, 262), (226, 262), (190, 330), (80, 330)).astype(np.float32), 6) * .36)[..., None])[su]
    rayos(f, poli((vx, vy), (vx + an, vy), (226, 262), (90, 320)), "6c84d0", .13, 6)
    # Una mecedora tapada con una sábana.
    sa = Trazo().curva([(512, 300, 1), (520, 240), (534, 196), (556, 188), (580, 200), (590, 250), (604, 300, 1), (560, 306)]).m
    f.sombra(sa, 8, 4, 8, .5)
    f.pon(sa, "b8bcd4", 9, alto=ruido(10, 40, 4, 3) * 5)
    for x0, y0, s in ((0, 0, 1), (W, 0, -1)):   # telarañas
        t = Trazo()
        for a in (.1, .45, .8, 1.15, 1.5):
            t.linea([(x0, y0), (x0 + s * 76 * cos(a), y0 + 76 * sin(a))], 1)
        for r in (24, 44, 64):
            t.linea([(x0 + s * r * cos(a), y0 + r * sin(a)) for a in (.1, .45, .8, 1.15, 1.5)], 1)
        f.suma[t.m] += .16
    for _ in range(80):
        x, y = int(g.integers(100, 420)), int(g.integers(50, 300))
        f.suma[y, x] += rgb("c0d0ff") * (.12 + .4 * g.random())
    return f.revela("4c5890", "8ca0e0", (-.6, -.4, .7), vin=.5, abajo="2c3050")


# --- La torre, con la ventana abierta ---------------------------------------------------------
def torre():
    f = Escena("c8b8c8")
    g = np.random.default_rng(10)
    sillares(f, 0, 0, W, 260, "5c5470", "a094a4", 3, 42, 21, "342c48", "5c7458")
    f.n[..., 0] += (X - 320) / 620   # la pared es redonda
    # Arco con el cielo de la mañana y los postigos de par en par.
    cri = elipse(320, 96, 56, 62) & (Y < 97) | caja(264, 96, 112, 102)
    ma = elipse(320, 96, 68, 74) & (Y < 97) | caja(252, 96, 136, 108)
    f.sombra(ma, 0, 4, 6, .6)
    sillares(f, 252, 20, 136, 186, "8a7c94", "d8ccc8", 7, 24, 15, "4a3c58", mascara=ma)
    f.pon(cri, (0, 0, 0))
    f.propia[cri] = rampa(("7cb8e8", "b0d8f0", "f4e0c8", "ffd0a8"), (Y - 30) / 168)[cri]
    for x, y, k, s in ((296, 92, .5, 2), (348, 76, .42, 3)):
        antes = f.propia.copy()
        cumulo(f, x, y, k, ("b0c4e4", "d8e4f4", "ffffff", "ffffff"), (.5, -.8), s)
        f.propia[~cri] = antes[~cri]
    mo = cri & (Y > 166 - 16 * np.exp(-((X - 300) / 26) ** 2) - 24 * np.exp(-((X - 354) / 30) ** 2))
    f.propia[mo] = rgb("8ca4c4")
    lo = cri & (Y > 180 + 4 * np.sin(X / 14))
    f.propia[lo] = rgb("8cb878")
    for s in (-1, 1):
        po = poli((320 + s * 58, 44), (320 + s * 104, 26), (320 + s * 104, 214), (320 + s * 58, 200))
        f.sombra(po, 4 * s, 6, 5, .5)
        madera(f, po, "4c3040", "8c5c5c", 5 + s, True, 3)
        for y in (70, 176):
            metal(f, poli((320 + s * 58, y), (320 + s * 102, y - 6), (320 + s * 102, y + 1), (320 + s * 58, y + 6)), "5a4a6c", 1)
    al = caja(244, 198, 152, 12)
    f.sombra(al, 0, 6, 4, .6)
    piedra(f, al, "a094a8", "e4d8d0", 9, 3)
    # El nido, en el alféizar.
    nx, ny = 350, 196
    co = Copas()
    for _ in range(170):
        a = g.random() * 2 * pi
        co.c.linea([(nx + 20 * cos(a), ny + 6 * sin(a)), (nx + 20 * cos(a + .7), ny + 6 * sin(a + .7) - 2)], 1, rampa(("6a4438", "a87850", "dcb47c"), np.array([g.random()]))[0])
        co.n.linea([(nx + 20 * cos(a), ny + 6 * sin(a)), (nx + 20 * cos(a + .7), ny + 6 * sin(a + .7) - 2)], 1, np.array([.5 + .3 * cos(a), .3, .8]))
    f.pon(elipse(nx, ny, 20, 7), "7c5440", 3)
    co.pon(f)
    for d in (-6, 1, 7):
        f.pon(elipse(nx + d, ny - 3, 3.6, 4), "a8d8e0", 1)
    estante(f, 20, 44, 168, 190, 4, 3, .5)
    estante(f, 452, 44, 168, 190, 4, 4, .5)
    su = tablas(f, 250, "4c3840", "946c64")
    al_ = elipse(320, 300, 180, 30)
    f.pon(al_, np.where((np.hypot((X - 320) / 180, (Y - 300) / 30) % .3 < .06)[..., None], rgb("e0b050"), rgb("7a3060")), 1, n=(0, -.9, .5), alto=ruido(4, 2, 3, 2))
    # Mesa baja con tetera, tostadas y vela.
    me = elipse(320, 262, 70, 12)
    f.sombra(mueve(me, 0, 34), 0, 2, 7, .6)
    madera(f, caja(312, 264, 16, 40) | elipse(320, 304, 26, 6), "54302c", "9a6244", 4, True, 3)
    madera(f, me, "75442f", "c08352", 5, rel=1, n=(0, -.85, .5), pulido=.5)
    metal(f, elipse(298, 246, 15, 12) | Trazo().linea([(286, 248), (276, 240), (274, 234)], 4).m | caja(294, 230, 8, 6), "8a5cc4", 3)
    for i in range(3):
        f.pon(caja(338, 250 - i * 5, 26, 5), ("d89c5c", "e8b878", "d89c5c")[i], 1)
    rayos(f, poli((264, 60), (376, 60), (470, 330), (250, 330)), "ffe8b8", .22, 7)
    f.foco(320, 110, 90, 260, "ffe4b8", 1.5)
    for _ in range(50):
        x, y = int(g.integers(240, 430)), int(g.integers(60, 290))
        f.suma[y, x] += rgb("fff4d0") * (.2 + .4 * g.random())
    return f.revela("7c7098", "ffe0c0", (0, -.4, .8), vin=.45, abajo="5c4044")


# --- El aula grande de la academia ------------------------------------------------------------
def aula():
    f = Escena("a890a8")
    g = np.random.default_rng(12)
    f.pon(TODO, mezcla("8c6c88", "b494a0", np.clip(.5 + .5 * ruido(80, 60, 2, 5), 0, 1)), alto=ruido(18, 14, 5, 3))
    madera(f, caja(0, 190, W, 60), "54303a", "94604c", 3, True, 0)
    for x in range(0, W, 46):
        f.col[caja(x, 190, 2, 60)] *= .5
    madera(f, caja(0, 184, W, 8), "60382f", "b0744e", 4, rel=3)
    estante(f, 10, 20, 176, 166, 4, 5, .12)
    estante(f, 454, 20, 176, 166, 4, 6, .12)
    # La pizarra.
    f.sombra(caja(206, 34, 228, 134), 0, 5, 6, .6)
    madera(f, caja(206, 34, 228, 134), "60382f", "c08a5c", 8, rel=4)
    pi_ = caja(215, 43, 210, 116)
    f.pon(pi_, mezcla("24443c", "3c6454", np.clip(.5 + .5 * ruido(50, 16, 6, 4), 0, 1)))
    f.rincon(~pi_ & caja(200, 30, 240, 140), 3, .5, pi_)
    t = Trazo()
    cx, cy = 320, 102
    for r in (44, 36):
        t.linea([(cx + r * cos(a), cy + r * sin(a)) for a in np.linspace(0, 2 * pi, 41)], 1.3)
    p = [(cx + 36 * sin(i * 4 * pi / 5), cy - 36 * cos(i * 4 * pi / 5), 1) for i in range(6)]
    t.linea(p, 1.3)
    for i in range(5):
        y = 58 + i * 11
        t.linea([(226, y), (226 + 14 + g.integers(4, 26), y)], 1.2)
        t.linea([(378, y + 30), (378 + 10 + g.integers(4, 26), y + 30)], 1.2)
    t.elipse(396, 62, 8, 8).linea([(232, 124), (238, 138), (250, 138), (256, 124), (232, 124)], 1.3).linea([(238, 120), (241, 114)], 1).linea([(247, 120), (250, 113)], 1)
    f.pon(t.m & pi_ & ~elipse(400, 60, 7, 7), "e8f0e4", luz=.3)
    madera(f, caja(212, 166, 216, 6), "60382f", "b0744e", 9, rel=2)
    for x, k in ((240, "f8f0e0"), (252, "f8a8a0"), (264, "a0d0e8")):
        f.pon(caja(x, 163, 8, 3), k, 1)
    su = tablas(f, 248, "5c3c38", "a87456")
    # Mesa del maestro, con globo, libros y una vela.
    f.sombra(caja(216, 236, 208, 60), 0, 6, 8, .6)
    madera(f, caja(222, 244, 196, 54), "4c2b2c", "84503c", 10, rel=2)
    for i in range(3):
        madera(f, caja(232 + i * 62, 252, 54, 38), "50302e", "9a6044", 11 + i, True, 4)
    tap = poli((222, 226), (418, 226), (432, 246), (208, 246))
    madera(f, tap, "75442f", "c08352", 14, rel=1, n=(0, -.85, .55), pulido=.5)
    f.pon(caja(208, 245, 224, 1), "e0a670")
    metal(f, caja(253, 232, 3, 8) | elipse(254, 240, 11, 3), "c89448", 1)
    gl = elipse(254, 212, 20, 20)
    f.pon(gl, np.where((ruido(22, 16, 7, 4) > .08)[..., None], rgb("7cb060"), rgb("4a8cc0")), 9, pulido=.9)
    metal(f, elipse(254, 212, 23, 23) & ~elipse(256, 212, 21, 21) & (X < 250), "c89448", 1)
    for i, (an, k) in enumerate(((46, "a84848"), (40, "3c93ac"), (34, "d0a03c"))):
        f.pon(caja(330 - an / 2, 234 - i * 8, an, 8), k, 1)
        f.pon(caja(330 - an / 2 + 3, 236 - i * 8, an - 3, 4), "f0e4c8", 1)
    vela(f, 388, 240, 1.1, 18, 1., 130)
    for x, y, s in ((92, 312, 1), (548, 312, -1)):   # pupitres
        q = poli((x - 62, y - 40), (x + 62, y - 40), (x + 76, y - 22), (x - 76, y - 22))
        f.sombra(mueve(q, 0, 30), 0, 0, 8, .5)
        madera(f, caja(x - 66, y - 22, 10, 60) | caja(x + 56, y - 22, 10, 60), "4c2b2c", "84503c", x, True, 3)
        madera(f, q, "7c4c38", "c89060", x + 1, rel=1, n=(0, -.85, .5), pulido=.4)
        f.pon(poli((x - 24, y - 36), (x + 8, y - 36), (x + 12, y - 27), (x - 24, y - 27)), "f4ecd8", 1, n=(0, -.85, .5))
    # Lámpara de velas.
    metal(f, caja(319, 0, 3, 14) | caja(276, 14, 90, 4), "c89448", 1)
    for x in (280, 300, 320, 340, 360):
        vela(f, x, 14, .5, 12, .5, 110)
    f.halo(320, 20, 180, "ffb860", .2)
    return f.revela("80688c", "ffd8a8", (-.2, -.6, .7), vin=.42, abajo="54383c")


# --- El palacio ------------------------------------------------------------------------------
def palacio(noche=False, telescopio=True):
    f = Escena("30386c" if noche else "ecd8c0")
    g = np.random.default_rng(14)
    A, B = (("4c4c84", "7c7cac") if noche else ("d4bca4", "f8ead0"))
    f.pon(TODO, mezcla(A, B, np.clip(.6 + .4 * ruido(90, 70, 2, 5), 0, 1)))
    # Tres ventanales con arco.
    for i, x in enumerate((196, 320, 444)):
        an = 40 if i != 1 else 48
        cri = elipse(x, 84, an, an) & (Y < 85) | caja(x - an, 84, 2 * an, 138)
        ma = elipse(x, 84, an + 9, an + 9) & (Y < 85) | caja(x - an - 9, 84, 2 * an + 18, 144)
        f.sombra(ma, 0, 3, 5, .5)
        piedra(f, ma, A, B, i, 4)
        f.pon(cri, (0, 0, 0))
        f.propia[cri] = rampa(("10163e", "1c285c", "34488c", "5a68a8") if noche else ("6cb0e4", "a4d4f0", "dcecec", "fff0d0"), (Y - 40) / 182)[cri]
        if noche:
            for _ in range(46):
                sx, sy = int(g.integers(x - an + 2, x + an - 2)), int(g.integers(44, 176))
                if cri[sy, sx]:
                    f.propia[sy, sx] += rgb(("dfe6ff", "ffe9c0")[int(g.integers(2))]) * (.3 + .7 * g.random())
        antes = f.propia.copy()
        mo = cri & (Y > 192 - 20 * np.exp(-((X - x + 12) / 24) ** 2) - 12 * np.exp(-((X - x - 22) / 18) ** 2))
        f.propia[mo] = rgb("2c3468" if noche else "98b4c8")
        f.propia[cri & (Y > 206 + 3 * np.sin(X / 9))] = rgb("242c58" if noche else "8cb878")
        for dx in (-an / 3, an / 3):
            metal(f, caja(x + dx - 1, 84 - an * .94, 2, 138 + an * .94) & cri, "c89448", 1)
        metal(f, caja(x - an, 84, 2 * an, 3) | caja(x - an, 150, 2 * an, 3), "c89448", 1)
    if noche:
        d = np.hypot(X - 340, Y - 82)
        f.propia[d < 12] = rgb("fbf4dc")
        f.halo(340, 82, 70, "a8b8f8", .4)
    # Columnas y cortinas.
    for x in (132, 258, 382, 508):
        co = caja(x - 11, 30, 23, 204)
        f.sombra(co, 6, 2, 6, .45)
        u = (X - x) / 11
        est = np.sin(u * 9)
        f.pon(co, mezcla(A, B, np.clip(.7 + .25 * est, 0, 1)), n=np.stack([u * 1.1 + est * .3, np.zeros_like(X), np.full_like(X, .7)], 2), pulido=.4)
        for y, a, h in ((24, 17, 9), (228, 17, 12)):
            metal(f, caja(x - a, y, 2 * a + 1, h), "d8a850", 3)
    for s in (-1, 1):
        x = 320 + s * 274
        m = Trazo().curva([(x - s * 62, 0, 1), (x + s * 50, 0, 1), (x + s * 50, 250, 1), (x - s * 12, 250, 1), (x + s * 2, 152), (x - s * 46, 74), (x - s * 62, 0, 1)]).m
        f.sombra(m, -6 * s, 4, 8, .5)
        tela(f, m, "8c2850" if not noche else "5c2858", 12, 3 + s)
        metal(f, caja(x - 46, 146, 92, 9) & m, "d8a850", 2)
    ga = (Y < 24 + 12 * np.abs(np.sin(X / 64 * pi)) ** .6)
    f.sombra(ga, 0, 6, 4, .5)
    tela(f, ga, "a02e5c" if not noche else "6c2c60", 9, 7)
    f.pon((np.abs(Y - 24 - 12 * np.abs(np.sin(X / 64 * pi)) ** .6) < 2), "e0b050", 1, pulido=.6)
    # Suelo de mármol a cuadros, alfombra y trono pequeño con escabel.
    su = Y > 240
    u, v = (X - 320) / np.maximum(Y - 196, 1), 2600 / np.maximum(Y - 196, 1)
    cu = (np.floor(u * 1.9) + np.floor(v / 5.2)) % 2 == 0
    C1, C2 = (("2c3060", "6c70a4") if noche else ("b08c90", "f0e0d0"))
    f.pon(su, np.where(cu[..., None], rgb(C1), rgb(C2)) * (1 + .08 * ruido(20, 8, 4, 4))[..., None], n=(0, -.9, .5), pulido=.9)
    f.rincon(caja(0, 234, W, 10), 6, .6)
    al = poli((284, 241), (356, 241), (470, 372), (170, 372))
    f.pon(al, rgb("a82c48" if not noche else "702858") * (1 + .1 * ruido(3, 3, 2, 2))[..., None], 1, n=(0, -.9, .5))
    for s in (-1, 1):
        f.pon(poli((320 + s * 33, 241), (320 + s * 36, 241), (320 + s * 150, 372), (320 + s * 134, 372)), "e0b050", 1, n=(0, -.9, .5), pulido=.5)
    if noche and telescopio:   # el telescopio del balcón
        t = Trazo().linea([(300, 212), (356, 164)], 15).m
        for a in (-20, 2, 22):
            madera(f, Trazo().linea([(324, 196), (324 + a, 268)], 4).m, "54302c", "9a6244", 4, True, 1)
        f.sombra(t, 3, 5, 4, .5)
        metal(f, t, "c89448", 4)
        metal(f, Trazo().linea([(350, 169), (364, 157)], 20).m | Trazo().linea([(294, 217), (302, 210)], 9).m, "8a5cc4", 3)
    for x in (228, 412):   # candelabros
        metal(f, caja(x - 1, 200, 3, 74) | elipse(x, 274, 12, 4) | caja(x - 15, 200, 31, 3), "d8a850", 1)
        for d in (-14, 0, 14):
            vela(f, x + d, 200, .6, 14, .9 if noche else .25, 110)
    if not noche:
        for x in (196, 320, 444):
            rayos(f, poli((x - 30, 60), (x + 30, 60), (x + 110, 330), (x + 10, 330)), "ffe8b0", .13, 6)
    return f.revela(*(("444c88", "90a0e0") if noche else ("a09098", "ffe8c8")), (-.25, -.6, .7), vin=.4, abajo="302c50" if noche else "6a4c4c")


# --- Otra hora ----------------------------------------------------------------------------------
def a_otra_hora(im, tinte, brillo=1.35):
    """Baja la luz de fuera y deja arder lo que ya ardía."""
    s = im.astype(np.float32) / 255
    lz = s.max(2)
    arde = suave(.80, .97, lz) * suave(.06, .30, s[..., 0] - s[..., 2])
    arde = np.clip(borroso(arde, 2) * 1.1, 0, 1)[..., None]
    g = s.mean(2, keepdims=True)
    osc = (s * .45 + g * .55) * rgb(tinte) * brillo
    cal = borroso(arde[..., 0], 22)[..., None]
    return reduce(osc * (1 - arde) + s * arde + rgb("ff9a48") * cal * .55, 96, .03)


def palacio_vela():
    return palacio(True, False)


def plaza_dia():
    return F.plaza(True)


def plaza_noche():
    im = a_otra_hora(F.plaza(), "5a64b8").astype(np.float32) / 255
    for x in (186, 454):   # las farolas, encendidas
        d = np.hypot((X - x) * 1.1, Y - 152)
        im += rgb("ffb860") * (.9 * np.exp(-(d / 9) ** 2) + .32 * np.exp(-d / 34))[..., None]
    return reduce(np.clip(im, 0, 1), 96, .03)


def bosque_noche():
    return bosque(True)


def palacio_noche():
    return palacio(True)


F.ESCENAS = (bosque, bosque_noche, cocina, puerto, rio, duna, puerta, puerta_dia, casa_vieja, torre, aula, palacio, palacio_noche, palacio_vela, plaza_noche, plaza_dia)

if __name__ == "__main__":
    F.main()
