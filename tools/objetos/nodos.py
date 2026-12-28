"""Recursos del patio y sus parcelas (6 fotogramas: vacía y cinco de crecimiento)."""
from math import cos, pi, sin

import numpy as np

from decoracion import cristal, mata
from estaciones import llama
from motor import Obj


def rocas(o, r=10, m="calida", n=8, z=.7):
    for i in range(n):
        a = i * 2 * pi / n + .3
        k = 2.8 + .8 * sin(i * 2.3)
        o.E(r * cos(a), 1.6, r * z * sin(a), k, k * .8, k * .85, m, tex="mota")
    return o


def crystal():
    o = rocas(Obj(), 10, "ladrillo")
    cristal(o, 0, -2, 25, 4.2, "piedra"); cristal(o, -5.6, 0, 18, 3.6, "piedra", rz=14); cristal(o, 5.8, 0, 19, 3.6, "piedra", rz=-14)
    return cristal(cristal(cristal(o, -2.6, 4, 13, 3, "piedra", rx=14), 3.6, 4.4, 11, 2.8, "piedra", rx=16, rz=-10), -9, 2, 9, 2.4, "piedra", rz=30)


def herb():
    o = rocas(Obj(), 9, "ladrillo", 7)
    for i in range(11):
        a = i * 2.4
        r = 1 + i * .55
        o.L((r * .5 * cos(a), 2, r * .4 * sin(a)), (r * 1.5 * cos(a), 23 - i * 1.25, r * 1.1 * sin(a)), 3, "verde" if i % 3 else "hoja", .5)
    return o.E(0, 8, 0, 6, 8, 5, "verde")


def iron():
    o = Obj()
    o.E(0, 4.6, 0, 6.6, 6, 5, "piedra", tex="mota").E(-4, 2.6, 2.4, 3.6, 3, 3, "piedra").E(4.4, 2.4, 2, 3.2, 2.8, 3, "piedra")
    return o.E(-1.6, 7, 3.6, 1.5, mat="naranja").E(2.6, 4.4, 4.2, 1.4, mat="naranja").E(-4, 3, 5, 1.1, mat="naranja")


def weed():
    o = Obj()
    for i in range(12):
        x = -9 + i * 1.65
        h = 13 + 6 * sin(i * 2.1)
        o.L((x * .35, 0, (i % 3) - 1), (x * .8, h * .6, (i % 3) - 1), 1.3, "hoja" if i % 2 else "verde", 1)
        o.L((x * .8, h * .6, (i % 3) - 1), (x * 1.3, h, (i % 3) - 1), 1, "hoja" if i % 2 else "verde", .4)
    for x, h in ((-4, 19), (3, 22)):
        o.L((0, 0, 0), (x, h, 0), .8, "hoja"); o.E(x, h + 1, 0, 1.7, 2.6, 1.7, "violeta")
    return o


def altar_lunar():
    o = Obj()
    o.C(0, 0, 0, 16, 3, "piedra", tex="ladrillo").C(0, 3, 0, 12.6, 3, "piedra")
    for i in range(11):
        a = i * pi / 10
        o.B(10 * cos(a), 13 + 12 * sin(a), -3, 5, 4.4, 5, "ladrillo" if i % 2 else "piedra")
    for x in (-10, 10):
        o.B(x, 5, -3, 5, 9, 5, "piedra", tex="ladrillo")
    o.C(0, 6, 0, 3.4, 4, "oro", r2=2)
    return o.C(0, 16, 0, 6, 2.4, "crema", eje="z").C(3, 17.4, 0, 5, 4, "crema", eje="z", quita=True).E(3, 16, 0, 1.5, mat="cristal")


def forja_fundida():
    o = Obj()
    grieta = lambda x, y, z: -1. * (np.sin(x * .7 + y * .5) * np.sin(z * .6 + y * .8) > .35)
    o.C(0, 0, 0, 16, 14, "ladrillo", r2=10, tex=grieta).C(0, 14, 0, 10, 13, "ladrillo", r2=5, tex=grieta).C(0, 21, 0, 3.4, 8, "fuego", quita=True).C(0, 23, 0, 3.6, 2, "fuego")
    o.C(0, 7, 12, 6, 14, "negro", eje="z", quita=True).B(0, 0, 12, 12, 7, 14, "negro", quita=True); llama(o, 0, 1, 9, 1.4, 2)
    for x, z in ((-13, 6), (12, 8), (-10, 11)):
        o.E(x, 1.8, z, 3, 2.4, 2.6, "hierro")
    return o.L((8, 16, 6), (11, 6, 10), 1.1, "fuego").L((-6, 20, 5), (-10, 10, 9), 1, "fuego")


def geoda_amatista():
    o = Obj()
    o.E(0, 13, 0, 13.4, 14.4, 11, "piedra", tex="mota").E(1, 13, 11, 9, 10.4, 9, "piedra", quita=True).E(1, 13, 0, 9.6, 11, 6, "violeta", tex="mota")
    for x, y, h, r in ((0, 6, 11, 2.6), (-4, 7, 8, 2), (5, 7, 8, 2), (1.6, 12, 9, 2), (-3, 14, 6, 1.7), (6, 14, 5, 1.6)):
        cristal(o, x, 5, h, r, rx=18, rz=-x * 5, y=y - 2)
    return rocas(o, 11, "piedra", 6, .8)


def pozo_arcano():
    o = Obj()
    o.C(0, 0, 0, 15, 11, "ladrillo", tex="ladrillo").C(0, 6, 0, 11, 7, "ladrillo", quita=True).T(0, 11, 0, 13, 2, "piedra")
    o.C(0, 4, 0, 11, 4, "cristal", tex=lambda x, y, z: 1.2 * np.sin(np.hypot(x, z) * 1.1 - np.arctan2(z, x) * 2) - .4)
    for i in range(9):
        a = i * pi / 8
        o.B(11.6 * cos(a), 13 + 14 * sin(a), -7, 5, 4.6, 4.4, "piedra" if i % 2 else "ladrillo")
    return o.E(0, 21, -6, 3, mat="cristal").D(0, 21, -2, ["k.k", ".k.", "k.k"], k="2f7f9e")


def santuario_espiritu():
    o = Obj()
    o.C(0, 0, 0, 15.6, 2.6, "piedra", tex="ladrillo").C(0, 2.6, 0, 10.6, 13, "crema", tex="tv")
    o.B(0, 2.6, 9, 9, 9, 8, "negro", quita=True).C(0, 11, 9, 4.5, 8, "negro", eje="z", quita=True).E(0, 7, 6.4, 3.2, 4, 2.6, "cristal").D(0, 8, 9, ["k.k"], k="2b1b35")
    teja = lambda x, y, z: -1. * (((y + 60) % 4 < 1) | ((np.arctan2(z, x) * 9 + 60 + ((y + 60) // 4 % 2) * 2) % 4 < .8))
    o.C(0, 14, 0, 16.4, 9, "turquesa", r2=9, tex=teja).C(0, 22, 0, 9.4, 10, "turquesa", r2=1.4, tex=teja).E(0, 33, 0, 2.2, mat="oro")
    for x in (-12.6, 12.6):
        o.C(x, 2, 6, 1.8, 4, "crema").E(x, 7.6, 6, 1.4, 2.2, 1.4, "fuego")
    return o


def arbolito():
    o = Obj()
    o.C(0, 0, 0, 3.2, 12, "madera", r2=2.2, tex="tv")
    for i in range(4):
        a = i * 1.6
        o.L((2 * sin(a), 2, 2 * cos(a)), (6 * sin(a), .6, 5 * cos(a)), 1.4, "madera", .8)
    return mata(o, 0, 20, 0, 11, "verde", 8, 2)


def parcela():
    """Bancal visto desde arriba: marco de madera y tierra arada."""
    o = Obj(sombra=False, cara=62)
    o.B(0, 0, 0, 30, 2, 30, "tierra", tex=lambda x, y, z: 1.2 * ((z + 60) % 7.5 > 5.6) - 1. * ((z + 60) % 7.5 < 1.4))
    for k in (-1, 1):
        o.B(k * 15, 0, 0, 3, 4.6, 33, "madera", tex="tz").B(0, 0, k * 15, 33, 4.6, 3, "madera", tex="tv")
    for x in (-15, 15):
        for z in (-15, 15):
            o.B(x, 0, z, 4, 6, 4, "oscura")
    return o


# parcela → (nodo, tamaño adulto)
PARCELAS = {"altar_lunar": altar_lunar, "crystal": crystal, "forja_fundida": forja_fundida, "geoda_amatista": geoda_amatista,
            "herbs": herb, "iron": iron, "pozo_arcano": pozo_arcano, "santuario_espiritu": santuario_espiritu, "wood": arbolito}
NODOS = {"altar_lunar": altar_lunar, "crystal": crystal, "forja_fundida": forja_fundida, "geoda_amatista": geoda_amatista,
         "herb": herb, "iron": iron, "pozo_arcano": pozo_arcano, "santuario_espiritu": santuario_espiritu, "weed": weed}
