#!/usr/bin/env python3
"""Lo que trae puesto la recepción: mostrador, estanterías, chimenea y alfombras, en
tres versiones (1 puesto humilde, 2 tienda con solera, 3 gran emporio).

    python3 tools/objetos/sala.py [--salida DIR]

El suelo de cada versión lo hace tools/tiles/generar.py (sala_suelo_<n>.png).
"""
import argparse
import pathlib

import numpy as np
from PIL import Image

from decoracion import cristal, frasco, mata
from estaciones import libros, llama
from motor import CONTORNO, Obj, RAMPA, azar

AQUI = pathlib.Path(__file__).resolve().parent
ENV = AQUI.parents[1] / "godot/art/sprites/environment"
MADERA = {1: ("madera", "clara", "oscura"), 2: ("madera", "clara", "oro"), 3: ("oscura", "violeta", "oro")}


def mostrador(n):
    """Visto desde el lado de quien atiende: cajones, huecos y género."""
    m, tapa, tira = MADERA[n]
    o = Obj()
    o.B(0, 0, 0, 92, 15, 12, m); o.B(0, 0, .6, 93, 2, 13, tira)
    for k in (-1, 1):                                     # un hueco con género a cada lado
        o.B(k * 29, 3.4, 5, 24, 10, 9, "negro", quita=True); o.B(k * 29, 3.4, 0, 24, 10, 1, "negro")
        o.B(k * 29, 2.6, 3, 24, 1, 6, tapa)
    for i, c in enumerate(("rojo", "azul", "verde", "oro")[:2 + n]):
        frasco(o, -38 + i * 6, 3.6, 3.4, c, 2, 3)
    if n == 1:
        o.B(28, 3.6, 3, 9, 5, 5, "clara", tex="tz"); o.E(37, 6, 3, 2.6, mat="paja", tex="paja")
    else:
        libros(o, 18, 40, 3.6, 3, 7, 5 * n)
    for j in range(2):                                    # cajonera del centro
        for i in (-1, 0, 1):
            o.B(i * 10.4, 3 + j * 5.8, 6, 9, 5, 1.4, tapa if n < 3 else "madera"); o.E(i * 10.4, 5.4 + j * 5.8, 7, .9, mat="oro" if n > 1 else "hierro")
    o.B(0, 15, 0, 97, 2.4, 15, tapa if n < 3 else "piedra", tex="veta")
    if n > 1:
        o.B(0, 17.4, 0, 30, .7, 15.6, "rojo" if n == 2 else "violeta"); o.B(0, 15, 7.7, 30, 2.6, .8, "rojo" if n == 2 else "violeta"); o.B(0, 14.6, 7.9, 30, .9, .9, "oro")
    # campanilla
    o.C(-14, 17.4, 2, 3.6, 1, "oro").E(-14, 19, 2, 2.8, 2.6, 2.8, "oro").E(-14, 22, 2, .8, mat="oro")
    # libro de cuentas
    o.B(2, 17.8, 2, 13, 1.4, 9, "crema").D(2, 20, 2, ["kkk.kk", "......", "kk.kkk"], k="8f6a5c")
    if n == 1:
        o.C(35, 17.4, 0, 3, 5, "ladrillo", r2=3.6); mata(o, 35, 25, 0, 4.4, "hoja", 5)
        o.C(-38, 17.4, 0, 2.4, 1, "hierro").C(-38, 18.4, 0, 1.2, 4, "crema"); llama(o, -38, 22, 0, .45)
        return o
    # caja registradora
    o.B(33, 17.4, 0, 15, 5, 10, "oro"); o.B(33, 22.4, -1, 13, 6, 7, "rojo" if n == 2 else "amatista", rx=-14); o.B(33, 28, -3, 9, 4.6, 4, "oro", r=1.2)
    for i in range(3):
        o.E(29.4 + i * 3.6, 24.4, 3.4, 1.1, mat="crema")
    o.L((41, 20, 0), (43, 26, 1), .9, "hierro").E(43, 27, 1, 1.5, mat="oro")
    if n == 2:
        o.C(-36, 17.4, 0, 3, 1.4, "oro").C(-36, 18.8, 0, 1.1, 6, "oro").C(-36, 24.6, 0, 4.4, 4.6, "crema", r2=2.4)
        return mata(o.C(-25, 17.4, 0, 2.6, 4, "azul", r2=3.2), -25, 24, 0, 3.8, "cerezo", 5)
    o.C(-34, 17.4, 0, 4, 2.4, "oro", r2=2.4).E(-34, 23.6, 0, 4.8, mat="amatista").D(-35, 25, 4, ["w.", ".w"], w="ffffff")
    for x in (-44, -24):
        o.C(x, 17.4, 0, 1.8, 1, "oro").C(x, 18.4, 0, 1, 5, "crema"); llama(o, x, 23.4, 0, .4)
    return o


def estante(n):
    """Alto, contra la pared: tres baldas de género."""
    m, tapa, tira = MADERA[n]
    o = Obj()
    o.B(0, 0, 0, 33, 41, 8, m); o.B(0, 3, 4, 29, 36, 9, "negro", quita=True); o.B(0, 3, -2.8, 29, 36, 1, "oscura" if n < 3 else "violeta")
    for y in (14, 26):
        o.B(0, y, .8, 29.4, 1.6, 7, tapa if n < 3 else "madera")
    o.B(0, 41, 0, 36, 2.2, 10, tira if n == 1 else tapa)
    if n > 1:
        o.B(0, 43, 0, 14, 3, 6, m); o.E(0, 45, 3, 1.8, mat="oro" if n == 2 else "amatista")
    c = ("rojo", "azul", "verde", "violeta", "naranja", "turquesa", "rosa", "oro")
    for j, y in enumerate((3.4, 15.8, 27.8)):
        if j == (0 if n < 3 else 2):
            libros(o, -13, 3 if n > 1 else -3, y, 1, 7.6, 11 * n + j)
            if n > 1:
                cristal(o, 8, 1, 7.4, 2.2, "cristal" if n == 2 else "amatista", y=y)
            continue
        for i in range(2 + n if n < 3 else 4):
            x = -10.5 + i * (21 / max(1, (1 + n if n < 3 else 3)))
            frasco(o, x, y, 1.4, c[(i + j * 3 + n) % 8], 2.5, 3.8)
    if n == 1:
        o.E(8, 6, 1.4, 3.4, mat="paja", tex="paja")
    return o


def chimenea(n, f=0):
    p, repisa = {1: ("ladrillo", "madera"), 2: ("calida", "madera"), 3: ("violeta", "piedra")}[n]
    o = Obj()
    o.B(0, 0, 0, 42, 27, 12, p, tex="ladrillo"); o.B(0, 27, -1, 28, 24, 9, p, tex="ladrillo")
    o.B(0, 2, 5, 24, 18, 13, "negro", quita=True); o.B(0, 2, -2, 24, 18, 1, "negro")
    o.B(0, 27, .8, 47, 3, 15, repisa); o.B(0, 0, 3, 48, 2, 18, "piedra")
    o.L((-8, 3.6, 4), (8, 3.8, 3), 1.8, "oscura"); o.L((-6, 3.6, 2), (6, 5, 5.4), 1.6, "oscura")
    if n > 1:
        for k in (-1, 1):
            o.B(k * 17.4, 2, 6.4, 5, 24, 2, "oro" if n == 3 else "madera")
    if n == 1:
        o.C(-15, 30, 2, 2.4, 4, "ladrillo", r2=3).E(14, 32.4, 2, 2.6, mat="naranja")
        mata(o, -15, 36, 2, 3, "hoja", 4)
    elif n == 2:
        o.C(-16, 30, 2, 1.2, 5, "crema"); llama(o, -16, 35, 2, .4, f); o.C(16, 30, 2, 1.2, 5, "crema"); llama(o, 16, 35, 2, .4, f + 2)
        o.B(0, 34, 4, 15, 12, 1.4, "madera"); o.B(0, 35.4, 4.6, 12, 9, 1.2, "azul"); o.E(2, 41, 5, 1.8, mat="oro")
    else:
        o.E(0, 40, 4, 6.4, 6.4, 1.6, "oro"); o.E(0, 40, 5.2, 4.4, 4.4, 1.4, "amatista")
        for k in (-1, 1):
            cristal(o, k * 16, 2, 8, 2, "cristal", y=30)
    return llama(o, 0, 5, 4.4, 1.7, f)


def alfombra(n, w, h, redonda=False):
    """Tejida: cenefa, fondo con motivo y flecos en los extremos."""
    y, x = np.mgrid[0:h, 0:w]; u, v = np.abs(x - (w - 1) / 2), np.abs(y - (h - 1) / 2)
    d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) if not redonda else \
        (1 - np.hypot(u / (w / 2), v / (h / 2))) * h / 2
    fondo, cenefa = {1: ("tierra", "paja"), 2: ("rojo", "oro"), 3: ("violeta", "oro")}[n]
    a = np.zeros((h, w, 4), np.uint8)

    def p(m, r, t):
        a[m, :3] = RAMPA[r][np.clip(np.broadcast_to(t, m.shape)[m], 0, 4).astype(int)]; a[m, 3] = 255
    den = d >= 0
    p(den, fondo, 2 - ((x + y) % 2) * (n == 1))
    q = (u % 12 - 6) if not redonda else u * 0 + 9
    rombo = np.abs(np.abs(x - (w - 1) / 2) % 14 - 7) + np.abs((y - (h - 1) / 2 + 7) % 14 - 7)
    if n > 1:
        p(den & (d > 5) & (np.abs(rombo - 5) < .8), fondo, 3); p(den & (d > 5) & (rombo < 1.6), cenefa, 3)
    else:
        p(den & (d > 4) & (y % 6 < 2), "ladrillo", 2)
    p(den & (d >= 2) & (d < 4), cenefa, 3 - (y > h / 2)); p(den & (d < 1), "oscura", 0)
    if n == 3:
        p(den & (d >= 4) & (d < 5), "amatista", 3)
    if not redonda:                                        # flecos arriba y abajo
        z = ((y < 2) | (y >= h - 2)); a[z] = 0; p(z & (x % 3 == 1), "crema", 2)
    return a


def todas():
    r = {}
    for n in (1, 2, 3):
        r[f"sala_mostrador_{n}"] = mostrador(n).pinta(104, 44, 42, ancho=102, alto=40)
        r[f"sala_estante_{n}"] = estante(n).pinta(38, 50, 48, ancho=36, alto=47)
        t, s = [], None
        for f in range(6):
            o = chimenea(n, f); t.append(o.pinta(50, 58, 56, s=s, ancho=48, alto=54)); s = o.escala
        r[f"sala_chimenea_{n}"] = np.hstack(t)
        r[f"sala_alfombra_{n}"] = alfombra(n, 34, 54)
        r[f"sala_redonda_{n}"] = alfombra(n, 68, 40, True)
    return r


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--salida", type=pathlib.Path, default=ENV)
    s = q.parse_args().salida; s.mkdir(parents=True, exist_ok=True)
    for n, a in todas().items():
        Image.fromarray(a).save(s / f"{n}.png", optimize=True)
