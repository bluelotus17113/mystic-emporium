#!/usr/bin/env python3
"""Lo que trae puesto el taller (1 polvoriento, 2 con oficio, 3 gran taller), la puerta
que lo une a la recepción, el portal del patio y los cofres según lo que guardan.

    python3 tools/objetos/taller.py [--salida DIR]

El suelo de cada versión lo hace tools/tiles/generar.py (taller_suelo_<n>.png).
"""
import argparse
import pathlib
import sys
from math import cos, pi, radians, sin

import numpy as np
from PIL import Image

from decoracion import caja_madera, cristal, frasco, mata
from estaciones import libros, llama
from motor import CONTORNO, Obj, RAMPA, azar

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "tiles"))
from ciudad import Pieza, SILLAR, sillares  # noqa: E402
from paredes import ORO, ROBLE  # noqa: E402

ENV = AQUI.parents[1] / "godot/art/sprites/environment"


# ── puerta entre salas ───────────────────────────────────────────────────
# El tabique se ve desde arriba, cortado a media altura: el tramo norte enseña su canto,
# por el hueco pasa la alfombra y la hoja gira hacia el taller. Un píxel = 2 de mundo.
MX0, MX1 = 30, 48            # el tabique
NORTE, SUELO, SUR = 28, 40, 64   # donde acaba la coronación, el canto y el hueco


def puerta_marco():
    p = Pieza(76, 74)
    h = p.caja(MX0 - 1, SUELO - 6, MX1 + 1, SUR + 2)                      # umbral de losas
    p.rampa(h, 3 + np.round((azar(p.x // 9, p.y // 8, 3) - .5) * 1.4) - ((p.y % 8 == 0) | ((p.x + p.y // 8 * 4) % 9 == 0)) * 1.4, SILLAR)
    al = p.caja(20, 45, 58, 60)                                          # alfombra que cruza
    p.rampa(al, 2 - (p.y > 57), "5c1f38 842840 b0364c d85a58")
    p.rampa(al & ((p.y == 47) | (p.y == 57)), 3 - (p.y > 50), ORO)
    p.rampa(al & (np.abs((p.x - 20) % 8 - 4) + np.abs(p.y - 52) < 2.2), 3, ORO)
    for x in (20, 57):
        m = al & (p.x == x); p.a[m] = False; p.pon(m & (p.y % 2 == 1), RAMPA["crema"][2])
    p.c[h & (p.y < SUELO + 4)] = (p.c[h & (p.y < SUELO + 4)] * .68).astype(np.uint8)
    canto = p.caja(MX0, NORTE, MX1, SUELO)                                # canto del muro
    p.rampa(canto, sillares(p.x, p.y, 5, 9, 6) - (p.y < NORTE + 2), "3c4468 5d668e 7b84ac 989fc2")
    p.linea(canto)
    for y0, y1 in ((NORTE - 8, NORTE), (SUR, SUR + 8)):                    # jambas de roble serradas
        m = p.caja(MX0 - 2, y0, MX1 + 2, y1)
        p.rampa(m, 3 - (p.y >= y1 - 2) - (p.x > MX1 - 1) + (p.y == y0 + 1), ROBLE); p.linea(m)
        for x in (MX0 + 2, MX1 - 3):                                      # clavos dorados
            p.pon(p.caja(x - 1, y0 + 3, x + 2, y0 + 5), CONTORNO); p.rampa(p.caja(x, y0 + 3, x + 1, y0 + 4), 3, ORO)
    for x in (MX0 - 1, MX1 - 2):                                          # pies derechos del canto
        m = p.caja(x, NORTE, x + 3, SUELO + 1); p.rampa(m, 2 + (p.x == x + 1), ROBLE); p.linea(m)
    return np.dstack([p.c, p.a * 255]).astype(np.uint8)


def puerta_hoja(f):
    """f = 0 cerrada (de canto) … 3 abierta del todo, de cara a quien mira."""
    p = Pieza(76, 74)
    gx, gy, alto = 38, SUELO + 1, 25
    if f == 0:
        m = p.caja(gx - 3, SUELO - 5, gx + 3, SUR + 1)
        p.rampa(m, 2 + (p.x < gx - 1) - (p.x > gx) - (azar(p.x, p.y // 5, 2) > .8), "4b2f33 753940 9a5038 bb6a42 dc9258"); p.linea(m)
        for y in (SUELO, SUR - 8):
            p.rampa(m & (p.y >= y) & (p.y < y + 3), 1 + (p.x < gx), "2f354f 454e74 6b75a0")
        p.pon(p.caja(gx - 5, SUR - 12, gx - 2, SUR - 8), CONTORNO); p.rampa(p.caja(gx - 4, SUR - 11, gx - 2, SUR - 9), 3, ORO)
        return np.dstack([p.c, p.a * 255]).astype(np.uint8)
    a = radians(30 * f); largo = 23
    dx, dy = -largo * sin(a), largo * cos(a) * .85
    t = (p.x + .5 - gx) / dx
    base = gy + t * dy
    m = (t >= 0) & (t <= 1) & (p.y < base) & (p.y >= base - alto + 4 * np.abs(t - .5) ** 2 * 4)
    v, u = base - p.y, t * largo
    p.rampa(m, 2 + (azar(u // 5, 1, 4) > .6) - (u % 5 < 1) * 1.6 - (3 - f) * .4, "4b2f33 753940 9a5038 bb6a42 dc9258")
    for y in (5, 17):
        p.rampa(m & (v >= y) & (v < y + 2.2) & (u < 19), 1 + (v > y + 1), "2f354f 454e74 6b75a0")
    p.linea(m)
    k = m & (np.abs(u - 19.5) < 1.6) & (np.abs(v - 12) < 1.6); p.rampa(k, 3, ORO)
    q = m & (np.abs(u - 11) < 3) & (np.abs(v - 11.5) < 2.6); p.pon(q, CONTORNO)   # mirilla
    p.rampa(m & (np.abs(u - 11) < 2) & (np.abs(v - 11.5) < 1.7), 2, "c8742e f0a040 ffd878")
    return np.dstack([p.c, p.a * 255]).astype(np.uint8)


# ── portal del patio ─────────────────────────────────────────────────────

RUNAS = [["a.a", ".a.", "a.a"], [".a.", "a.a", ".a."], ["aa.", ".a.", ".aa"], ["a..", "aaa", "..a"], [".a.", "aaa", ".a."], ["aaa", "a..", "aa."], ["a.a", "aaa", "a.a"]]
RR, YR, CX = 16.5, 34, 16.5


def _sitios():
    """Dónde va cada runa: dos por columna y tres en el arco."""
    s = [(k * CX, y, 5.2) for k in (-1, 1) for y in (13, 25)]
    return s + [(RR * cos(a), YR + RR * sin(a), 5.2) for a in (radians(28), radians(152))]


def arco(patio=False, solo_runas=False):
    o = Obj()
    pi_ = "calida" if patio else "piedra"
    if not solo_runas:
        o.B(0, 0, 2, 52, 3, 16, pi_, tex="ladrillo"); o.B(0, 3, 1, 46, 2.4, 12, pi_)
        for k in (-1, 1):
            o.B(k * CX, 5, 0, 10, 4, 10, pi_); o.B(k * CX, 9, 0, 7.6, 23, 7.6, pi_, tex="th"); o.B(k * CX, 31, 0, 10, 3, 10, "oro" if not patio else pi_)
        n = 9
        for i in range(n):                                               # dovelas
            a = pi * (i + .5) / n
            o.B(RR * cos(a), YR + RR * sin(a) - 4, 0, 6.2, 8, 8 + (i % 2), pi_, rz=a * 180 / pi - 90)
        o.B(0, YR + RR - 4.5, 1, 8, 10, 10, "oro" if not patio else pi_); o.E(0, YR + RR + 1, 6, 3, 3.6, 2, "amatista")
        for k in (-1, 1):
            cristal(o, k * 24, 5, 9, 2.3, "amatista" if not patio else "cristal", rz=-k * 10, y=2)
            cristal(o, k * 21, 8, 5, 1.7, "cristal", rz=k * 14, y=2)
        if patio:
            for x, y, z, r in ((-20, 33, 3, 4), (-17, 40, 3, 3.6), (-11, 48, 3, 3.4), (20, 6, 5, 3.6), (13, 47, 2, 3), (-22, 6, 4, 3), (19, 22, 3, 2.6)):
                mata(o, x, y, z, r, "hoja", 5, x)
            for x, y, m in ((-18, 35, "rosa"), (-12, 49, "blanco"), (21, 8, "rosa")):
                o.E(x, y, 7, 1.3, mat=m)
        return o
    return o


def portal(patio):
    o = arco(patio); a = o.pinta(60, 68, 64, s=1)
    r = np.zeros_like(a)
    # las runas, encendidas, en capa aparte: el juego las hace latir
    for i, (x, y, z) in enumerate(_sitios()):
        px, py = 30 + x, 64 - 6 - (y * cos(pi / 6) + z * -sin(pi / 6)) + 4
        for j, fila in enumerate(RUNAS[i % 7]):
            for k, c in enumerate(fila):
                X, Y = int(round(px)) + k - 2, int(round(py)) + j - 1
                if c == "a":
                    a[Y, X, :3] = RAMPA["amatista" if not patio else "turquesa"][0]
                    r[Y, X] = (*RAMPA["amatista" if not patio else "cristal"][3], 255)
    return a, r


def vortice(f, patio):
    """El hueco del arco: espiral que gira hacia dentro, con el otro lado al fondo."""
    w, h = 32, 46
    y, x = np.mgrid[0:h, 0:w] + .5
    u, v = (x - w / 2) / 13.5, (y - 23) / 21
    dentro = (np.abs(x - w / 2) < 13.5) & ((y > 15) | (np.hypot(x - w / 2, y - 15) < 13.5))
    r, a = np.hypot(u, v), np.arctan2(v, u)
    giro = np.sin(3 * a + 8 * np.sqrt(r) * 1.4 + f * pi / 4)
    fin = np.sin(5 * a + 12 * r + f * pi / 2)
    # del taller se ve el verde del patio; del patio, el ámbar del taller
    ram = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in (
        "4a2458 7a3a78 c0607c ee9a5c ffd48a fffbe0" if patio else "1c3a58 235e7a 2f8f8c 5cc490 b4f0a8 f8fff0").split()], np.uint8)
    t = 1.6 + 1.25 * giro + .5 * fin * (r > .4) - .9 * (r > .92) + 2.6 * np.clip(.5 - r, 0, 1) * 2
    im = np.zeros((h, w, 4), np.uint8)
    im[dentro, :3] = ram[np.clip(np.round(t), 0, 5).astype(int)][dentro]
    im[dentro, 3] = 255
    return im


# ── cofres ───────────────────────────────────────────────────────────────

def cofre(lleno, abierto):
    """lleno: 0 vacío, 1 a medias, 2 a rebosar. En reposo el vacío está cerrado, el
    mediado entreabierto y el lleno no cierra de lo que lleva."""
    o = Obj(); m, h = "madera", "hierro"
    ang = 100 if abierto else (0, 24, 48)[lleno]
    o.B(0, 0, 0, 25, 11, 15, m, tex="tv")
    if ang:
        o.B(0, 3, 0, 21.4, 12, 11.6, "negro", quita=True); o.B(0, 1.5, 0, 22, 1.5, 12, "negro")
    for x in (-10.6, 0, 10.6):
        o.B(x, 0, 7.4, 2.6, 11, 1.2, h)
    o.B(0, 9.6, 7.2, 26, 1.8, 1.6, h); o.B(0, 9.6, -7.2, 26, 1.8, 1.6, h)
    for k in (-1, 1):
        o.B(k * 12.4, 9.6, 0, 1.6, 1.8, 16, h)
    # tapa: gira sobre la bisagra de atrás
    a = radians(ang); c, s = cos(a), sin(a)
    gira = lambda y, z: (11 + y * c + (z + 7.5) * s, -7.5 - y * s + (z + 7.5) * c)
    if ang == 0:
        o.C(0, 11, 0, 7.6, 25, m, eje="x", tex=lambda x, y, z: -1. * ((np.arctan2(z, x) * 7.6 + 40) % 4 < .9))
        for x in (-10.6, 0, 10.6):
            o.C(x, 11, 0, 8.1, 2.6, h, eje="x")
        o.B(0, 7, 8, 5, 6, 1.6, "oro"); o.D(0, 9.6, 9, ["k", "k"], k="2b1b35")
    else:
        y, z = gira(2.4, 0)
        o.B(0, y - 2.2, z, 25, 4.4, 15, m, tex="tv", rx=-ang)
        for x in (-10.6, 0, 10.6):
            o.B(x, y - 2.6, z, 2.6, 5.2, 15.6, h, rx=-ang)
        if ang < 90:
            y, z = gira(0, 8); o.B(0, y - 2, z, 5, 4, 1.6, "oro", rx=-ang)
        o.B(0, 5.6, 7.8, 4, 4, 1.4, "oro")
    if ang and lleno:
        y = 7.6 if lleno == 1 else 9
        for i, (x, mt) in enumerate(((-7.6, "azul"), (-2.6, "rojo"), (2.6, "verde"), (7.6, "violeta"))):
            if lleno == 2 or i % 2 == 0 or abierto:
                frasco(o, x, y, 2.4 + (i % 2) * 1.4, mt, 2.4, 4)
        for i in range(3 + lleno * 2):
            o.E(-9 + i * 3.4, y + .6 + (i % 2), 4.4, 1.9, 1.1, 1.9, "oro")
        if lleno == 2:
            cristal(o, -5, -1, 8, 1.8, "amatista", y=y); cristal(o, 6, -1, 7, 1.6, "cristal", y=y)
    return o


# ── muebles del taller ───────────────────────────────────────────────────

def estanteria(n):
    o = Obj()
    m, tapa = {1: ("tierra", "oscura"), 2: ("madera", "clara"), 3: ("oscura", "oro")}[n]
    o.B(0, 0, 0, 40, 38, 8, m); o.B(0, 3, 4, 36, 33, 9, "negro", quita=True); o.B(0, 3, -2.8, 36, 33, 1, "oscura" if n < 3 else "azul")
    for y in (13, 24.5):
        o.B(0, y, .8, 36.4, 1.6, 7, tapa if n < 3 else "madera", rz=(-7 if n == 1 and y > 20 else 0))
    o.B(0, 38, 0, 43, 2.2, 10, tapa if n > 1 else m)
    if n == 1:                                          # casi nada: dos botes, un libro caído y tela
        frasco(o, -12, 3, 1.4, "piedra", 2.6, 4); frasco(o, 9, 14.6, 1.4, "calida", 2.4, 3.6)
        o.B(4, 3, 1.4, 9, 2, 6, "rojo", rz=6); o.B(-10, 14.6, 1.6, 7, 5, 5, "clara")
        return o
    libros(o, -16, -3, 14.6, 1, 8, 3 * n); libros(o, 6, 17, 3, 1, 8, 7 * n)
    c = ("rojo", "azul", "verde", "violeta", "naranja", "turquesa", "rosa", "oro")
    for i in range(3):
        frasco(o, 3 + i * 5.6, 14.6, 1.4, c[(i + n) % 8], 2.4, 3.8)
    for i in range(4):
        frasco(o, -14 + i * 5, 3, 1.4, c[(i * 3 + n) % 8], 2.3, 3.6)
    if n == 2:
        o.C(-11, 26, 1, 3.6, 5, "ladrillo", r2=4.2); o.E(0, 28.4, 1, 3, mat="paja", tex="paja"); o.B(11, 26, 1, 9, 5, 5, "clara", tex="tz")
        return mata(o, 14, 44, 1, 3.6, "hoja", 5, 2).C(14, 40, 1, 2.4, 3, "ladrillo", r2=3)
    for i, (x, mt) in enumerate(((-13, "amatista"), (-5, "cristal"), (4, "amatista"), (13, "cristal"))):
        cristal(o, x, 1, 7.4, 2, mt, y=26)
    o.B(0, 40, 0, 16, 3, 6, m); o.E(0, 43.4, 3, 2.4, mat="amatista")
    for k in (-1, 1):
        o.C(k * 20, 0, 4.4, 1.6, 38, "oro"); o.E(k * 20, 41.6, 3, 2, mat="oro")
    return o


def rincon(n):
    """Esquina de abajo a la izquierda: cajas viejas, barriles, y barriles con herrajes buenos."""
    if n == 1:
        o = caja_madera(); o.B(15, 0, 3, 13, 10, 11, "tierra", tex="th", ry=14)
        return o.B(-2, 16, 0, 14, 9, 10, "tierra", tex="th", ry=-12)
    o = Obj(); duela = lambda x, y, z: -1. * ((np.arctan2(z, x) * 9 + 60) % 3.6 < .8)
    aro = "hierro" if n == 2 else "oro"
    for x, z, k in ((-9, -2, 1), (10, 1, .86)):
        o.C(x, 0, z, 7.4 * k, 11 * k, "madera" if n == 2 else "oscura", r2=9.4 * k, tex=duela); o.C(x, 11 * k, z, 9.4 * k, 11 * k, "madera" if n == 2 else "oscura", r2=7.4 * k, tex=duela)
        for y, r in ((2, 8.3), (7.4, 9.5), (14, 9.5), (19.4, 8.3)):
            o.T(x, y * k, z, (r - .5) * k, 1.1, aro)
        if k < 1 or n == 3:                             # uno con género asomando
            o.C(x, 20 * k, z, 6 * k, 2.6, "oscura", quita=True)
            o.E(x, 20 * k, z, 5.4 * k, 3, 5.4 * k, "naranja" if n == 2 else "amatista", tex="mota")
    if n == 2:
        return o.E(-1, 4, 9, 6, 5, 5, "paja", tex="paja").C(-1, 7.6, 9, 2.2, 2.6, "paja", r2=3)
    return cristal(cristal(o, -1, 9, 11, 2.4, "amatista"), 3.6, 9, 7, 1.9, "cristal", rz=-12)


def aparato(n):
    """Esquina de abajo a la derecha: algo tapado; un banco con frascos; el gran alambique."""
    o = Obj()
    if n == 1:
        o.B(0, 0, 0, 27, 15, 13, "blanco", r=2.4, tex=lambda x, y, z: -1.1 * ((x * 1.3 + np.sin(y * .5) + 60) % 6 < 1.1))
        o.E(-4, 15, 0, 9, 7, 6, "blanco"); o.E(7, 14, 0, 6, 5, 5, "blanco")
        return o.B(0, 0, 0, 29, 3, 15, "blanco", r=1.4, tex=lambda x, y, z: -1. * ((x + 60) % 4 < 1.3))
    if n == 2:
        o.B(0, 11, 0, 34, 2.4, 13, "clara", tex="veta"); o.B(0, 3, 0, 29, 1.4, 9, "madera")
        for x in (-15, 15):
            for z in (-5, 5):
                o.B(x, 0, z, 2.6, 11, 2.6, "madera")
        frasco(o, -12, 13.4, 1, "verde", 3, 5); frasco(o, -5, 13.4, 2, "rojo", 2.4, 4); o.C(4, 13.4, 0, 3.4, 3, "piedra", r2=4.6).L((4, 16, 0), (8, 21, 0), 1, "clara")
        o.B(13, 13.4, 1, 7, 1.4, 6, "crema"); return o.E(-6, 6.4, 1, 3.6, mat="paja", tex="paja").B(6, 4.4, 1, 9, 5, 6, "oscura", tex="th")
    o.B(0, 0, 0, 38, 4, 15, "oscura"); o.B(0, 4, 0, 36, 1.4, 14, "oro")
    o.E(-9, 15, 0, 9, 9.4, 9, "oro"); o.T(-9, 13, 0, 8.8, .9, "ladrillo"); o.C(-9, 23, 0, 4, 7, "oro", r2=2.4); o.E(-9, 31, 0, 4.2, mat="oro")
    o.L((-8, 32, 0), (6, 30, 0), 1.7, "oro"); o.L((6, 30, 0), (11, 19, 0), 1.5, "oro")
    o.C(11, 5.4, 0, 5.8, 9, "amatista", r2=4.4); o.C(11, 14.4, 0, 2.4, 5, "cristal"); o.T(11, 14.6, 0, 2.8, .8, "oro")
    llama(o, -9, 5.4, 7.6, .55); return frasco(o, 2, 5.4, 5, "turquesa", 2.2, 4)


def lampara(n):
    o = Obj()
    if n == 1:                                          # velas pegadas a un cajón
        o.B(0, 0, 0, 13, 9, 10, "tierra", tex="th"); o.C(-3, 9, 1, 2.2, 5, "crema"); o.C(2.6, 9, 2, 1.8, 3, "crema")
        return llama(llama(o, -3, 14.6, 1, .5), 2.6, 12.6, 2, .4)
    if n == 2:                                          # candelabro de forja
        o.C(0, 0, 0, 5, 1.6, "hierro"); o.C(0, 1, 0, 1.2, 25, "hierro"); o.L((-8, 25, 0), (8, 25, 0), 1.1, "hierro")
        for x in (-8, 0, 8):
            o.C(x, 25.4, 0, 2.6, 1.2, "oro"); o.C(x, 26.4, 0, 1.4, 4, "crema"); llama(o, x, 31.4, 0, .42)
        return o
    o.C(0, 0, 0, 6, 2, "oro"); o.C(0, 2, 0, 4, 2, "oscura"); o.C(0, 4, 0, 1.3, 14, "oro"); o.T(0, 24, 0, 7.6, .9, "oro", eje="z")
    return cristal(o, 0, 0, 15, 3.4, "cristal", y=17)


def alfombra(n):
    """Redonda: de trapo gastada, tejida con estrella, y la del círculo arcano."""
    w, h = {1: (84, 46), 2: (112, 60), 3: (138, 74)}[n]
    y, x = np.mgrid[0:h, 0:w]; u, v = (x + .5 - w / 2) / (w / 2), (y + .5 - h / 2) / (h / 2)
    r, a = np.hypot(u, v), np.arctan2(v, u)
    im = np.zeros((h, w, 4), np.uint8)

    def p(m, ram, t):
        m = m & (r < 1); im[m, :3] = RAMPA[ram][np.clip(np.broadcast_to(np.round(t), m.shape)[m], 0, 4).astype(int)]; im[m, 3] = 255
    if n == 1:
        k = (r * 7).astype(int)
        for i, c in enumerate(("tierra", "calida", "tierra", "ladrillo", "tierra", "calida", "tierra")):
            p(k == i, c, 1 + (azar(a * 14, k, 2).reshape(r.shape) > .6))
        roto = (azar(x // 4, y // 3, 9).reshape(r.shape) > .93) | ((r > .9) & (azar(a * 9, 0, 3).reshape(r.shape) > .6))
        im[roto] = 0
        return im
    fondo, tono = ("azul", 1) if n == 2 else ("violeta", 1)
    p(r < 1, "oscura", 1); p(r < .97, "oro", 3 - (v > .3)); p(r < .92, fondo, tono + 1); p(r < .8, "oro", 2); p(r < .775, fondo, tono)
    if n == 2:                                          # estrella de ocho puntas
        for g, c, t in ((0, "crema", 2), (pi / 8, "oro", 2)):
            b = np.abs((a + g + pi / 8) % (pi / 4) - pi / 8)
            p(r < .62 - b * 1.15, c, t)
        p(r < .16, fondo, 2)
        return im
    for k in range(7):                                  # estrella de siete puntas y un corro de runas
        g, q = (2 * pi * k / 7 - pi / 2), (2 * pi * (k + 3) / 7 - pi / 2)
        A, B = np.array([cos(g), sin(g)]) * .74, np.array([cos(q), sin(q)]) * .74
        t = np.clip(((u - A[0]) * (B - A)[0] + (v - A[1]) * (B - A)[1]) / ((B - A) @ (B - A)), 0, 1)
        p(np.hypot((u - A[0] - t * (B - A)[0]) * w / 2, (v - A[1] - t * (B - A)[1]) * h / 2) < .75, "oro", 2)
    p(np.abs(r - .30) < .022, "amatista", 3); p(r < .12, "amatista", 3); p(r < .06, "amatista", 4)
    b = (a / (2 * pi) * 24) % 1
    p((np.abs(r - .86) < .035) & (b > .35) & (b < .65), "oro", 4)
    return im


def todas():
    r = {"puerta_salas": puerta_marco(), "puerta_salas_hoja": np.hstack([puerta_hoja(f) for f in range(4)])}
    for patio, n in ((False, "taller"), (True, "patio")):
        r[f"portal_{n}"], r[f"portal_{n}_runas"] = portal(patio)
        r[f"portal_{n}_vortice"] = np.hstack([vortice(f, patio) for f in range(8)])
    r["cofre_estados"] = np.hstack([cofre(n, a).pinta(34, 40, 38, s=.98) for a in (False, True) for n in range(3)])
    for n in (1, 2, 3):
        r[f"taller_estante_{n}"] = estanteria(n).pinta(48, 54, 52, s=.95)
        r[f"taller_rincon_{n}"] = rincon(n).pinta(44, 40, 38, s=.95)
        r[f"taller_aparato_{n}"] = aparato(n).pinta(44, 44, 42, s=.98)
        r[f"taller_lampara_{n}"] = lampara(n).pinta(26, 40, 38, s=.95)
        r[f"taller_alfombra_{n}"] = alfombra(n)
    return r


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--salida", type=pathlib.Path, default=ENV)
    s = q.parse_args().salida; s.mkdir(parents=True, exist_ok=True)
    for n, a in todas().items():
        Image.fromarray(a).save(s / f"{n}.png", optimize=True)
