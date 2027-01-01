"""Patio y asedio: árboles, matas, rocas, defensas, portal, pájaro."""
from math import cos, pi, sin

import numpy as np

from decoracion import apple_tree, cristal
from estaciones import llama
from motor import Obj, TEX, azar
from nodos import rocas

PATIO = {}                       # nombre -> (función, carpeta, w, h, pies, ancho, alto, pitch)


def pieza(nombre, w, h, base, ancho, alto, pitch=1, carpeta="environment"):
    def f(g):
        PATIO[nombre] = (g, carpeta, w, h, base, ancho, alto, pitch)
        return g
    return f


# hojas: escamas de 4x3 con el canto inferior en sombra, desfasadas por fila
def _hojas(x, y, z):
    u, v = x + z * .5 + 200, y + 200
    f = np.floor(v / 3.2)
    a, b = (u + f % 2 * 2.4) % 4.8 - 2.4, v % 3.2
    return -1. * (b < .5 + np.abs(a) * .55) + 1. * (azar(np.floor((u + f % 2 * 2.4) / 4.8), f, 3) > .8)


TEX["hojas"] = _hojas
TEX["corteza"] = lambda x, y, z: -1. * ((x + 100 + np.sin(y * .5) * .7) % 3 < .9)
TEX["abedul"] = lambda x, y, z: -4. * (azar((y + 100) / 1.5, (x + 101) / 2.6, 4) > .74)


def copa(o, bolas, m="bosque"):
    """Racimos grandes con ramilletes asomando, para que la silueta sea de hojas."""
    for j, (x, y, z, r) in enumerate(bolas):
        o.E(x, y, z, r, r * .86, r * .9, m, tex="hojas")
        for i in range(8):
            a = i * pi / 4 + j
            o.E(x + r * .8 * cos(a), y + r * .68 * sin(a), z + r * .32, r * .3, r * .25, r * .3, m)
    return o


def tronco(o, r, h, m="madera", tex="corteza", raices=5):
    o.C(0, 0, 0, r * 1.25, h, m, r2=r * .8, tex=tex)
    for i in range(raices):
        a = i * 2 * pi / raices + .5
        o.L((r * .6 * cos(a), 2.6, r * .6 * sin(a)), (r * 2.3 * cos(a), .5, r * 2 * sin(a)), r * .5, m, r * .25)
    return o


@pieza("tree_oak", 64, 64, 59, 50, 56)
def roble():
    o = tronco(Obj(), 4.4, 20)
    o.L((0, 14, 0), (-10, 24, 1), 2, "madera", 1.4).L((0, 14, 0), (10, 25, 1), 2, "madera", 1.4)
    return copa(o, [(0, 34, -2, 14), (-13, 29, 0, 10), (13, 30, 0, 10), (-7, 41, -2, 10), (8, 42, -2, 10), (-6, 27, 7, 8.6), (7, 28, 7, 8.6), (0, 36, 8, 8)])


@pieza("tree_cherry", 64, 64, 59, 51, 56)
def cerezo():
    o = tronco(Obj(), 3.8, 18, "oscura")
    o.L((0, 12, 0), (-13, 24, 1), 2.2, "oscura", 1.3).L((0, 12, 0), (13, 26, 1), 2.2, "oscura", 1.3)
    copa(o, [(0, 36, -2, 12), (-15, 30, 0, 9.6), (15, 31, 0, 9.6), (-8, 40, 0, 9), (9, 40, 0, 9), (-7, 29, 7, 8), (8, 30, 7, 8), (0, 34, 8, 8)], "cerezo")
    for x, z in ((-13, 7), (-6, 11), (9, 10), (15, 4)):
        o.E(x, .4, z, 1.3, .6, 1.1, "rosa")
    return o


@pieza("tree_birch", 64, 64, 56, 32, 53)
def abedul():
    o = tronco(Obj(), 2.2, 30, "blanco", "abedul", 4)
    o.L((0, 20, 0), (-6, 29, 1), 1.3, "blanco", .9).L((0, 22, 0), (6, 31, 1), 1.3, "blanco", .9)
    return copa(o, [(0, 46, 0, 8.6), (-6, 38, 0, 8), (6.4, 39, 0, 8), (-4, 31, 4, 6.4), (5, 32, 4, 6.4), (0, 40, 6, 7)], "verde")


@pieza("tree_pine", 64, 64, 58, 42, 54)
def pino():
    o = tronco(Obj(), 3, 12, "madera", raices=4)
    for i, (y, r, h) in enumerate(((7, 17, 15), (16, 14, 14), (25, 10.6, 13), (33.5, 7.2, 13))):
        o.C(0, y, 0, r, h, "pino", r2=r * .22, tex="hojas")
        for k in range(11):                       # flecos de rama
            a = k * 2 * pi / 11 + i * .3
            o.L((r * .7 * cos(a), y + 2.6, r * .7 * sin(a)), (r * 1.1 * cos(a), y - 1.2, r * 1.1 * sin(a)), 1.9, "pino", .8)
    return o


@pieza("tree_bush_big", 64, 64, 62, 62, 51)
def seto():
    return copa(Obj(), [(0, 15, 0, 14), (-13, 10, 1, 10.6), (13, 10, 1, 10.6), (-7, 20, -3, 9.6), (8, 20, -3, 9.6), (-6, 8, 9, 8.4), (7, 8, 9, 8.4), (0, 14, 9, 8)])


@pieza("wood_node", 64, 96, 90, 58, 86)
def arbol_arcano():
    """El que se tala: roble alto con vetas mágicas en el tronco."""
    o = tronco(Obj(), 5.4, 30, raices=6)
    o.L((0, 22, 0), (-12, 36, 1), 2.6, "madera", 1.6).L((0, 22, 0), (12, 37, 1), 2.6, "madera", 1.6)
    copa(o, [(0, 48, -2, 16), (-15, 41, 0, 12), (15, 42, 0, 12), (-8, 57, -2, 12), (9, 58, -2, 12), (-7, 38, 8, 10), (8, 39, 8, 10), (0, 49, 9, 10), (0, 66, -2, 9)])
    for x, y, z in ((-9, 44, 15), (10, 47, 16), (1, 56, 17), (-14, 52, 9), (15, 55, 8)):
        o.E(x, y, z, 1.7, mat="cristal")
    return o.D(-.5, 13, 6, [".c.", "ccc", ".c.", ".c.", "c.c"], c=("cristal", 3))


@pieza("bush", 32, 32, 30, 28, 29, carpeta="minish_objects")
def mata_redonda():
    return copa(Obj(), [(0, 10, 0, 9.4), (-7, 7, 1, 7), (7, 7, 1, 7), (0, 6, 6, 6.4), (-3, 14, -2, 6), (4, 14, -2, 6)])


@pieza("flower_bush", 32, 32, 30, 28, 29, carpeta="minish_objects")
def mata_flor():
    o = mata_redonda()
    for i, (x, y, z) in enumerate(((-8, 9, 8), (-2, 13, 9), (6, 10, 9), (1, 6, 13), (-5, 17, 4), (6, 17, 4), (11, 6, 6))):
        o.E(x, y, z, 1.9, mat=("rosa", "blanco", "rosa", "oro")[i % 4])
    return o


# en grande, para plantarlos como un árbol más
pieza("tree_flores", 64, 64, 60, 58, 54)(mata_flor)
pieza("tree_manzano", 64, 64, 60, 58, 58)(apple_tree)


@pieza("biome_lilypad", 20, 16, 12, 16, 9)
def nenufar():
    o = Obj(sombra=False, cara=42).C(0, 0, 0, 9, 1.4, "hoja", red=.6).B(5, -1, 7, 5, 4, 9, "hoja", quita=True, ry=35)
    return o.E(-2, 2.2, -1, 3, 1.6, 2.6, "rosa").E(-2, 3.2, -1, 1.5, 1.4, 1.4, "blanco")


@pieza("hay_bale", 32, 32, 25, 25, 16, carpeta="minish_objects")
def paca():
    o = Obj().B(0, 0, 0, 22, 11, 11, "paja", r=1.6, tex="paja")
    for x in (-5, 5):
        o.B(x, -.1, 0, 1.4, 11.5, 11.6, "ladrillo", r=.4)
    return o


@pieza("mushroom_red", 32, 32, 30, 19, 22, carpeta="minish_objects")
def seta_roja():
    o = Obj().C(0, 0, 0, 4.4, 10, "crema", r2=3.2, red=1.4)
    o.E(0, 12, 0, 11, 8, 10, "rojo").E(0, 7.6, 0, 12, 5.6, 11, "rojo", quita=True)
    o.C(0, 9.4, 0, 9, 1.6, "crema")
    for x, y, z in ((-5, 17, 5), (3, 19, 3), (6, 15, 6), (-1, 15, 8.4), (-9, 13.6, 2)):
        o.E(x, y, z, 1.9, 1.5, 1.5, "blanco")
    return o.E(7, 2, 4, 2, mat="crema").E(7, 4.4, 4, 3.2, 2.2, 3, "rojo")


@pieza("tree_dead", 48, 48, 45, 42, 44, carpeta="minish_objects")
def seco():
    o = tronco(Obj(), 3.4, 17, "oscura")

    def rama(a, ang, l, r, n, k):
        b = (a[0] + l * sin(ang), a[1] + l * cos(ang), a[2] + (n % 2 - .5) * 2)
        o.L(a, b, r, "oscura", r * .6)
        if n:
            q = azar([k, k + 7, k + 13], 3, 9)
            rama(b, ang - .3 - .5 * q[0], l * (.6 + .3 * q[1]), r * .6, n - 1, k * 2)
            rama(b, ang + .3 + .5 * q[2], l * (.6 + .3 * q[0]), r * .6, n - 1, k * 2 + 1)
    rama((0, 13, 0), -.8, 14, 2.3, 3, 1); rama((0, 15, 0), .55, 12, 2.1, 3, 2); rama((0, 9, 0), 1.15, 9, 1.4, 1, 5)
    return o


pieza("tree_seco", 64, 64, 60, 58, 60)(seco)


@pieza("biome_rock", 48, 48, 41, 36, 30)
def roca():
    o = Obj().E(0, 8, 0, 15, 12, 11, "piedra", tex="mota").E(-10, 5, 4, 8.6, 7, 7, "piedra", tex="mota").E(11, 4.6, 4, 8, 6.4, 7, "piedra", tex="mota")
    o.E(4, 14, -2, 8, 7.6, 7, "piedra", tex="mota").E(0, 3, 10, 5, 3.6, 4, "piedra", tex="mota")
    o.E(-3, 18, 0, 8, 3.4, 7, "hoja", tex="hojas").E(-11, 11.4, 3, 5, 2, 4.4, "hoja", tex="hojas")     # musgo
    return o


# ── asedio ───────────────────────────────────────────────────────────────

def pedestal(o, m="piedra", aro="oro"):
    o.C(0, 0, 0, 11, 3.4, m, tex="ladrillo").C(0, 3.4, 0, 8, 6, m, r2=6.4, tex="ladrillo").C(0, 9.4, 0, 8, 2.2, m)
    return o.C(0, 8.4, 0, 7.3, 1.2, aro)


@pieza("siege_turret", 64, 64, 58, 36, 56, 2)
def torreta():
    o = pedestal(Obj())
    for a in (.8, 2.35, 3.9, 5.5):
        o.L((6 * cos(a), 11, 6 * sin(a)), (6.4 * cos(a), 14, 6.4 * sin(a)), 1.1, "oro", .7)
    return o.C(0, 12, 0, .6, 9, "amatista", r2=6, red=.1).C(0, 21, 0, 6, 13, "amatista", r2=.3, red=.1)


@pieza("siege_frost_turret", 64, 64, 58, 42, 56, 2)
def torreta_hielo():
    o = pedestal(Obj(), aro="cristal")
    cristal(o, 0, 0, 23, 4.4, "agua", y=11); cristal(o, -5, 2, 14, 3, "cristal", rz=24, y=10); cristal(o, 5, 2, 15, 3, "cristal", rz=-22, y=10)
    for x in (-9, -3, 4, 9):
        o.C(x, 4.4, 7 - abs(x) * .3, .3, 4.6, "cristal", r2=1.4, red=.1)
    return o


@pieza("siege_mortar", 64, 64, 58, 40, 54, 2)
def mortero():
    o = Obj().C(0, 0, 0, 13, 4, "piedra", tex="ladrillo").B(-9, 4, 0, 3.4, 11, 9, "madera").B(9, 4, 0, 3.4, 11, 9, "madera")
    o.C(0, 13, 0, 1.8, 23, "oro", eje="x")
    o.C(0, 7, 0, 6.6, 17, "caldero", r2=8, rx=22).E(0, 9, -1, 7.2, mat="caldero")
    o.T(0, 22.4, 4, 7.2, 1.3, "oro", rx=22).C(0, 22.4, 4.2, 5.8, 1.4, "negro", rx=22).E(0, 23.4, 4.6, 2.6, 1.4, 2.2, "fuego")
    return o.E(-13, 3, 8, 3, mat="negro").E(-8, 2.6, 12, 2.8, mat="negro")


@pieza("siege_tesla", 64, 64, 58, 38, 57, 2)
def bobina():
    o = pedestal(Obj(), aro="turquesa").C(0, 11, 0, 3, 15, "oscura", r2=2)
    for i, r in enumerate((6, 5.2, 4.4)):
        o.T(0, 13.4 + i * 4.4, 0, r, 1.4, "ladrillo" if i % 2 else "naranja")
    o.E(0, 29, 0, 5.4, mat="turquesa").T(0, 29, 0, 5.6, .9, "oro")
    return o.D(-9, 32, 0, ["..a", ".aa", "aa.", ".aa", "a.."], a="fbf3a0").D(9, 28, 0, ["a..", "aa.", ".aa", "aa.", "..a"], a="c8f4ff")


def foso(o, m="piedra"):
    o.C(0, 0, 0, 15, 2, "negro")
    for i in range(14):
        a = i * 2 * pi / 14
        o.E(15 * cos(a), 1.4, 13 * sin(a), 3.7, 2.4, 3.4, m, tex="mota")
    return o


@pieza("siege_trap", 64, 64, 55, 54, 43, 2)
def pinchos():
    o = foso(Obj(sombra=False))
    for x, z in ((-8, -4), (0, -6), (8, -4), (-4.5, 1), (4.5, 1), (-9, 5), (0, 6), (9, 5)):
        o.C(x, 1, z, 2.3, 12, "piedra", r2=.2, red=.1)
    return o


@pieza("siege_fire_trap", 64, 64, 55, 54, 50, 2)
def foso_fuego():
    o = foso(Obj(sombra=False), "ladrillo")
    for x, z, h in ((-7, -2, 11), (6, -3, 12), (0, -4, 17), (-3, 4, 10), (5, 5, 8), (-9, 4, 7)):
        llama(o, x, 1, z, h / 9)
    return o


@pieza("siege_trophy", 64, 80, 74, 46, 72, 2)
def trofeo():
    o = Obj().C(0, 0, 0, 9.4, 4, "piedra", tex="ladrillo").C(0, 4, 0, 7.4, 7, "violeta", r2=6.4).C(0, 11, 0, 5.4, 2, "oro")
    o.C(0, 13, 0, 1.8, 8, "oro").E(0, 17, 0, 2.8, 1.6, 2.8, "oro").C(0, 20.6, 0, 3, 14, "oro", r2=8).T(0, 34.4, 0, 7.9, 1.1, "oro")
    o.C(0, 34, 0, 6.8, .8, "ladrillo")
    for s in (-1, 1):
        o.T(s * 8.6, 29, 0, 3.2, 1.1, "oro", eje="z")
    return o.D(0, 28.6, 8, ["..w..", ".www.", "wwwww", ".www.", ".w.w."], w=("oro", 4)).D(0, 7.6, 8, [".o.", "ooo", ".o."], o=("oro", 3))


@pieza("portal_icon", 64, 64, 59, 56, 58, 2)
def portal():
    o = Obj().B(0, 0, 0, 27, 3, 11, "piedra", tex="ladrillo").B(0, 3, 0, 22, 2, 8, "piedra")
    for s in (-1, 1):
        o.B(s * 10, 5, 0, 5, 12, 6, "piedra", tex="ladrillo")
    for i in range(9):
        a = i * pi / 8
        o.B(10 * cos(a), 15 + 10 * sin(a), 0, 5, 5, 6, "piedra" if i % 2 else "azul", rz=np.degrees(a) - 90)
    o.C(0, 16, -1, 8.4, 1, "violeta", eje="z").B(0, 5, -1, 16, 11, 1, "violeta")
    o.D(0, 14, 0, ["...bbb....", "..b..bbb..", ".b.aaa..b.", ".b.a.wa.b.", ".b.aww..b.", ".bb..aaab.", "..bb....b.", "....bbbb.."], a=("amatista", 3), b=("amatista", 2), w=("amatista", 4))
    return o.E(0, 27.4, 3, 2.4, mat="turquesa")


@pieza("decoration_worker_house", 128, 96, 88, 120, 80, 2)
def casa_duendes():
    """Choza de paja a dos aguas con puerta redonda, ventanas encendidas y leñera."""
    o = Obj(cara=20)
    o.B(0, 0, 0, 40, 15, 16, "crema").B(0, 0, 0, 41, 3.4, 17, "piedra", tex="ladrillo")
    for x in (-19, -9.4, 9.4, 19):
        o.B(x, 0, 7.8, 2, 15, 2, "madera")
    for z, a in ((-6, -44), (6.6, 44)):                                # faldones
        o.B(0, 11.6, z, 50, 19, 4, "paja", r=1.6, tex="paja", rx=-a)
    o.C(0, 28, 0, 3, 47, "paja", eje="x", tex="paja")
    for x in (-16, -5.4, 5.4, 16):
        o.C(x, 28, 0, 3.6, 1.6, "naranja", eje="x")
    o.C(0, 7, 8, 7, 2.6, "piedra", eje="z").B(0, 0, 8, 14, 7, 2.6, "piedra")
    o.C(0, 7, 8.8, 5.4, 2.6, "verde", eje="z").B(0, 0, 8.8, 10.8, 7, 2.6, "verde", tex="tv").E(3, 6, 10.6, 1, mat="oro")
    for x in (-14.2, 14.2):
        o.C(x, 8.4, 8, 3.7, 2, "madera", eje="z").C(x, 8.4, 8.6, 2.6, 2, "fuego", eje="z").B(x, 5.8, 9.2, .8, 5.4, 1.6, "madera", r=.2).B(x, 8, 9.2, 5.4, .8, 1.6, "madera", r=.2)
    o.B(13, 24, -4, 5, 13, 5, "ladrillo", tex="ladrillo").B(13, 36, -4, 6.6, 2, 6.6, "piedra")
    for x, y in ((23.6, 1.7), (27, 1.7), (25.3, 4.6)):
        o.C(x, y, 9, 1.8, 6, "madera", eje="z").C(x, y, 12, 1.2, .6, "clara", eje="z")
    for x, k in ((-24.6, 1), (-28, .7)):
        o.C(x, 0, 9, 1.2 * k, 3.6 * k, "crema").E(x, 4 * k, 9, 3 * k, 2.2 * k, 2.6 * k, "rojo")
    return o


# ── pájaro: cuatro fotogramas de aleteo, mirando a la derecha ─────────────

def pajaro(f):
    o = Obj(sombra=False, cara=6)
    o.E(0, 0, 0, 6.6, 4.8, 4, "azul", rz=8).E(2.4, -1.4, 1.6, 4.4, 3.2, 3.4, "crema").E(6.6, 3.6, 0, 3.8, 3.7, 3.4, "azul")
    o.C(11, 3.4, 0, 1.4, 3.2, "oro", r2=.3, eje="x").L((-5, 0, 0), (-12, 1, 0), 1.9, "azul", 1)
    a = (1.35, .5, -.9, .15)[f]                   # arriba, medio, abajo, medio
    for k, l in enumerate((13, 11.4, 9)):
        b = a - k * .3 * (1 if a > 0 else -1)
        o.L((-.5 - k, 1.6, 4), (-2.5 - k * 2.2 - l * cos(b) * .5, 1.6 + l * sin(b), 5), 1.9, "agua" if k < 2 else "azul", 1)
    return o.D(7.6, 4.6, 4, ["k", "k"], k="2b1b35")


# ── adornos de temporada para la villa (los coloca season_fx.gd) ─────────

@pieza("temporada_primavera_a", 24, 24, 22, 19, 19)
def tulipanes():
    o = Obj().B(0, 0, 0, 26, 8, 9, "madera", tex="tv").B(0, 7, 0, 28, 2, 11, "clara")
    for i, m in enumerate(("rosa", "oro", "amatista", "rojo", "rosa")):
        o.L((-10 + i * 5, 8, 0), (-10 + i * 5, 15 + i % 2 * 4, 0), .8, "hoja")
        o.E(-10 + i * 5, 18 + i % 2 * 4, 0, 2.4, 3.4, 2.4, m)
    return o


@pieza("temporada_primavera_b", 24, 28, 26, 19, 24)
def cesta():
    o = Obj().C(0, 0, 0, 8, 9, "paja", r2=11, tex="paja").T(0, 10, 0, 11, 1.4, "clara").T(0, 12, 0, 11, 1.1, "clara", eje="z")
    for i, m in enumerate(("rosa", "blanco", "amatista", "oro", "rosa", "rojo")):
        a = i * pi / 3
        o.E(7 * cos(a), 11.5, 6 * sin(a), 3.4, 3, 3.4, m)
    return o.E(0, 12.5, 0, 5, 4, 5, "hoja")


@pieza("temporada_verano_a", 24, 34, 32, 19, 29)
def girasoles():
    o = Obj().C(0, 0, 0, 6, 8, "ladrillo", r2=8).T(0, 8, 0, 8, 1.2, "ladrillo")
    for x, h in ((-8, 22), (0, 31), (8, 25)):
        o.L((x * .4, 7, 0), (x, h, 0), 1, "hoja").E(x * .7, h * .6, 2, 3.4, 1, 1.6, "hoja", rz=25)
        o.C(x, h, 1, 6, 1.6, "oro", eje="z").C(x, h, 2.4, 3, 2, "madera", eje="z")
    return o


@pieza("temporada_verano_b", 28, 24, 22, 24, 18)
def sandias():
    o = Obj().B(0, 0, 0, 32, 9, 13, "madera", tex="th")
    for x in (-10, 0, 10):
        o.E(x, 12, 0, 6, 5.6, 6, "hoja", tex=lambda x, y, z: -1.6 * (np.sin(np.arctan2(z, x) * 5) > .35))
    return o.C(5, 10, 8, 6, 3, "rojo", eje="z").C(5, 10, 7, 7, 3, "hoja", eje="z")


@pieza("temporada_otono_a", 28, 24, 22, 24, 18)
def calabazas():
    o = Obj()
    for x, z, r in ((-9, 0, 9), (9, 1, 7), (1, 8, 5)):
        for i in range(7):
            a = i * 2 * pi / 7
            o.E(x + r * .5 * cos(a), r * .72, z + r * .5 * sin(a), r * .56, r * .72, r * .56, "naranja")
        o.L((x, r * 1.3, z), (x + 1.4, r * 1.8, z), 1.2, "hoja", .8)
    return o.D(-9, 6, 9, ["k.....k", "kk...kk", ".......", "k.k.k.k", ".kkkkk."], k="3a1c30")


@pieza("temporada_otono_b", 24, 28, 26, 19, 24)
def gavilla():
    o = Obj().C(0, 0, 0, 9, 14, "paja", r2=4, tex="paja").C(0, 14, 0, 4, 12, "paja", r2=10, tex="paja").T(0, 14, 0, 4.4, 1.6, "rojo")
    return o.E(-11, 4, 5, 4.5, 4, 4.5, "naranja").L((-11, 8, 5), (-10, 10, 5), .9, "hoja")


@pieza("temporada_invierno_a", 24, 34, 32, 19, 28)
def muneco():
    o = Obj().E(0, 8, 0, 10, 9, 10, "blanco").E(0, 20, 0, 7.4, 7, 7.4, "blanco").E(0, 30, 0, 5.6, 5.4, 5.6, "blanco")
    o.T(0, 25.4, 0, 5, 1.8, "rojo").B(4, 19, 6, 3, 7, 1.6, "rojo")
    o.C(0, 34, 0, 7, 1.4, "negro").C(0, 35, 0, 4.6, 7, "negro").T(0, 36.4, 0, 4.7, .8, "amatista")
    o.L((-6, 21, 0), (-15, 27, 1), .9, "madera").L((6, 21, 0), (15, 26, 1), .9, "madera")
    o.L((0, 30, 5), (0, 29.4, 10), 1.2, "naranja", .4)
    for x in (-2.2, 2.2):
        o.E(x, 31.6, 4.9, .9, mat="negro")
    return o.E(0, 21, 7, .9, mat="negro").E(0, 17, 7.4, .9, mat="negro")


@pieza("temporada_invierno_b", 28, 38, 36, 24, 34)
def abeto():
    o = Obj().B(0, 0, 0, 11, 6, 11, "ladrillo", tex="ladrillo").C(0, 5, 0, 2.4, 6, "madera")
    for y, r, h in ((9, 15, 15), (18, 12, 14), (27, 8.6, 13)):
        o.C(0, y, 0, r, h, "pino", r2=1)
    for i in range(15):
        t = i / 15; a = i * 2.4; r = 13.6 * (1 - t * .8)
        o.E(r * cos(a), 11 + 25 * t, r * sin(a), 1.7, mat=("oro", "rojo", "agua", "amatista")[i % 4])
    return o.E(0, 41, 0, 3, mat="fuego").L((-4.6, 41, 0), (4.6, 41, 0), .9, "fuego").L((0, 37, 0), (0, 46, 0), .9, "fuego")
