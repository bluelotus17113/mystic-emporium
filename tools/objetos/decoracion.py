"""Decoración: una función por objeto; el nombre es el del fichero sin `decoration_`."""
from math import cos, pi, sin

import numpy as np

from estaciones import cofre, libros, llama
from motor import Obj, azar

DECO = {}


def deco(f):
    DECO[f.__name__.rstrip("_")] = f
    return f


def pared(t=1.0):
    """Lo que cuelga de la pared: casi de frente y sin sombra en el suelo."""
    return Obj(sombra=False, t=t, cara=10)


def mesa(o, w, d, h, m="madera", grueso=2.6, pata=2.6):
    for x in (-1, 1):
        for z in (-1, 1):
            o.B(x * (w / 2 - pata * .8), 0, z * (d / 2 - pata * .8), pata, h, pata, m)
    o.B(0, h - 2.6, 0, w - 3, 2.6, d - 3, m)
    return o.B(0, h, 0, w, grueso, d, m, tex="tz")


def frasco(o, x, y, z, mat, r=2.2, h=4):
    o.C(x, y, z, r, h, mat, r2=r * .8, red=.8); o.C(x, y + h, z, r * .45, 1.6, "blanco")
    return o.C(x, y + h + 1.5, z, r * .5, 1, "madera")


def maceta(o, r=6, h=8, m="ladrillo", y=0):
    o.C(0, y, 0, r * .72, h, m, r2=r); o.C(0, y + h - 2, 0, r + .9, 2.4, m)
    return o.C(0, y + h - .4, 0, r - .6, 1, "tierra")


def mata(o, x, y, z, r, m="hoja", n=6, s=1):
    """Follaje: racimo de bolas."""
    o.E(x, y, z, r * .8, mat=m, tex="mota")
    for i in range(n):
        a = i * 2.4 + s
        o.E(x + r * .55 * cos(a), y + r * .5 * sin(a * 1.7), z + r * .5 * sin(a), r * .5, mat=m, tex="mota")
    return o


def flor(o, x, y, z, m, r=1.7):
    o.E(x, y, z, r, r * .9, r, m); return o.E(x - .2, y + .4, z + r * .8, r * .42, mat="oro")


def cristal(o, x, z, h, r, m="amatista", rx=0, rz=0, y=0):
    o.C(x, y, z, r * .8, h * .68, m, r2=r, rx=rx, rz=rz, red=.1)
    a, b = np.radians(rx), np.radians(rz)
    k = h * .34
    eje = np.array([-sin(b), cos(b) * cos(a), sin(a)])
    c = np.array([x, y + h * .34, z]) + eje * (h * .34 + h * .16)
    return o.C(c[0], c[1] - h * .16, c[2], r, h * .32, m, r2=.2, rx=rx, rz=rz, red=.1)


def esfera_reloj(o, y, z, r, marco="oro"):
    o.C(0, y, z - .8, r + 1.6, 2, marco, eje="z"); o.C(0, y, z, r, 2, "crema", eje="z", tex=lambda a, b, c: 0 * a + 1)
    for i in range(4):
        a = i * pi / 2
        o.D(r * .78 * cos(a), y + r * .78 * sin(a), z + 1, ["k"], k="70443c")
    n = max(2, int(r * .55))
    return o.D(.5, y + n / 2, z + 1, ["k"] * n, k="2b1b35").D(n / 2 + .5, y, z + 1, ["k" * n], k="842840")


# ── asientos, camas y mesas ──────────────────────────────────────────────

@deco
def banco_interior():
    o = Obj()
    for x in (-12, 12):
        o.B(x, 0, 0, 3, 8, 8, "oscura")
    return o.B(0, 3, 0, 22, 2, 2, "oscura").B(0, 8, 0, 32, 2.6, 11, "madera", tex="tz")


@deco
def garden_bench():
    o = Obj()
    for x in (-13, 13):
        o.B(x, 0, 0, 2.6, 7, 9, "hierro"); o.B(x, 7, -4, 2.4, 10, 2, "hierro"); o.B(x, 11, 0, 2.4, 1.8, 9, "hierro")
    o.B(0, 7, 0, 31, 2, 10, "madera", tex="tz")
    return o.B(0, 11, -4, 31, 2.6, 1.8, "madera").B(0, 15, -4.4, 31, 2.8, 1.8, "madera")


def _sofa(w, m, plazas):
    o = Obj()
    for x in (-1, 1):
        o.C(x * (w / 2 - 3), 0, 6, 1.4, 3, "oscura")
    o.B(0, 2, 0, w, 8, 16, m, r=2); o.B(0, 6, -6, w - 2, 18, 6, m, r=2.6, tex="silla")
    a = (w - 11) / plazas
    for i in range(plazas):
        o.B(-(w - 11) / 2 + a * (i + .5), 9, 2, a - .5, 4, 13, m, r=1.8)
    for x in (-1, 1):
        o.B(x * (w / 2 - 2.8), 3, 1.5, 5.6, 12, 15, m, r=2.4)
    return o


@deco
def cozy_armchair():
    return _sofa(26, "rojo", 1).B(1, 13, 0, 8, 7, 3, "oro", r=1.4, rx=-14, rz=12)


@deco
def sofa_rojo():
    return _sofa(42, "rojo", 3).B(-11, 13, 0, 8, 7, 3, "violeta", r=1.4, rx=-14, rz=10)


@deco
def dining_chair():
    o = Obj()
    for x in (-5, 5):
        o.C(x, 0, 5, 1.2, 9, "madera"); o.C(x, 0, -5, 1.2, 24, "madera"); o.E(x, 24.5, -5, 1.5, mat="madera")
    for y in (14, 18, 22):
        o.B(0, y, -5, 9, 2, 1.4, "madera")
    return o.B(0, 9, 0, 13, 2, 12, "clara", tex="tz")


@deco
def silla_cojin():
    o = Obj()
    for x in (-6, 6):
        o.C(x, 0, 5, 1.4, 9, "oscura"); o.C(x, 0, -5, 1.4, 25, "oscura"); o.E(x, 26, -5, 1.7, mat="oro")
    return o.B(0, 9, 0, 15, 2, 13, "oscura").B(0, 11, 0, 12.5, 3, 11, "rojo", r=1.3).B(0, 13, -5, 11, 11, 2.4, "rojo", r=1, tex="silla")


@deco
def taburete():
    o = Obj()
    for i in range(3):
        a = i * 2.1 + .5
        o.L((7 * sin(a), 0, 6 * cos(a)), (4 * sin(a), 9, 3.5 * cos(a)), 1.3, "oscura")
    return o.C(0, 9, 0, 9, 3, "madera", red=1).C(0, 11.4, 0, 8, 2.4, "violeta", red=1.1)


def _cama(w, m, colcha):
    """Tumbada: cabecero a la izquierda."""
    o = Obj()
    o.B(0, 3, 0, w, 4, 17, m); o.B(1, 6, 0, w - 3, 4, 16, "blanco", r=1.4)
    o.B(-w / 2, 0, 0, 3, 17, 18, m, tex="tz"); o.B(w / 2, 0, 0, 2.6, 10, 18, m, tex="tz")
    o.B(-w / 2 + 6.5, 9, 0, 8, 3.4, 12, "crema", r=1.6)
    return o.B(w * .16, 6.4, .4, w * .62, 4.4, 17.4, colcha, r=1.4, tex="silla").B(-w * .13, 7, .4, 3, 4.2, 17.6, "blanco", r=1.2)


@deco
def bed_single():
    return _cama(33, "madera", "azul")


@deco
def bed_canopy():
    o = _cama(42, "oscura", "violeta")
    for x in (-21, 21):
        for z in (-8, 8):
            o.C(x, 0, z, 1.3, 30, "oscura"); o.E(x, 31.4 + 2, z, 1.6, mat="oro")
    o.B(0, 29, 0, 45, 3.4, 19, "rojo", r=1)
    for x in range(-18, 19, 6):
        o.E(x, 28.6, 9, 3, 2.2, 1, "rojo")
    return o.B(-19, 9, -8, 5, 20, 1.6, "rojo", r=.7, tex="tv").B(19, 9, -8, 5, 20, 1.6, "rojo", r=.7, tex="tv")


@deco
def straw_bed():
    o = Obj()
    o.B(0, 0, 0, 34, 6, 16, "paja", r=2.6, tex="paja"); o.B(-11, 5, 0, 9, 4, 11, "crema", r=1.8)
    return o.B(6, 3, .6, 18, 4.6, 16.6, "verde", r=1.6, tex="silla")


@deco
def headboard():
    o = Obj()
    for x in (-14, 14):
        o.B(x, 0, 0, 4, 21, 4, "oscura"); o.E(x, 22.6, 0, 2.6, mat="oro")
    return o.B(0, 4, 0, 26, 15, 2.6, "madera", tex="tv").C(0, 19, 0, 8, 2.6, "madera", eje="z").E(0, 20, 2, 2.8, mat="amatista")


@deco
def hammock():
    o = Obj(t=1.35)
    for k in (-1, 1):
        o.L((k * 16, 0, 0), (k * 14, 15, 0), 1.4, "madera"); o.L((k * 14, 14, 0), (k * 9.5, 8.6, 0), .7, "paja")
    for i in range(-9, 10):
        o.B(i, 3 + (i / 9) ** 2 * 5, 0, 1.3, 2, 8 - abs(i) * .35, "turquesa" if i % 4 < 2 else "crema", r=.4)
    return o


@deco
def mesa_cuadrada():
    return mesa(Obj(), 26, 19, 15)


@deco
def wood_table():
    return mesa(Obj(), 31, 13, 12)


@deco
def mesa_redonda_madera():
    o = Obj()
    for i in range(4):
        a = i * pi / 2 + .78
        o.L((0, 3.4, 0), (9 * cos(a), .8, 6 * sin(a)), 1.5, "oscura")
    return o.C(0, 2, 0, 2.6, 12, "oscura", r2=1.9).E(0, 8, 0, 3.2, 2, 3.2, "oscura").C(0, 14, 0, 16, 2.6, "madera", red=1, tex="tz")


@deco
def round_table():
    o = mesa_redonda_madera()
    o.C(0, 12, 0, 13, 5.4, "rojo", red=1, tex=lambda x, y, z: -1. * (np.cos(np.arctan2(z, x) * 12) > .7)); o.C(0, 16.8, 0, 11, .9, "crema")
    return frasco(o, 0, 17.6, 0, "turquesa", 2, 3.4).E(0, 24.6, 0, 2.4, mat="rosa")


@deco
def dining_table():
    o = mesa(Obj(), 38, 16, 12, pata=3)
    o.B(0, 14.7, 0, 13, .6, 16.4, "rojo"); o.C(0, 15, 0, 4, 2, "crema", r2=5)
    for x, m in ((-1.8, "rojo"), (1.8, "verde"), (0, "oro")):
        o.E(x, 18.4, 0, 2.1, mat=m)
    for x in (-13, 13):
        o.C(x, 14.6, 2, 3.8, .9, "blanco"); o.C(x * .72 + 2, 14.6, -4, 1.3, 3.4, "cristal")
    return o


@deco
def mesa_banquete():
    o = mesa(Obj(), 46, 15, 12, pata=3)
    o.B(0, 11.5, 0, 42, 3.8, 15.6, "blanco", r=.6, tex=lambda x, y, z: -1. * ((x + 100) % 7 < 1) * (z > 6))
    o.C(-14, 15, 0, 3.4, 5, "crema", red=1).C(-14, 19.4, 0, 2.6, 2.4, "rosa", red=1).E(-14, 22.6, 0, 1, mat="rojo")
    o.E(0, 17.6, 0, 5.4, 3, 3.6, "naranja").L((5, 18, 0), (8, 19, 0), .9, "crema").C(0, 15, 0, 7, .9, "oro")
    frasco(o, 11, 15, -2, "verde", 1.7, 5); o.C(15, 15, 1, 1.4, 3.6, "oro", r2=1.9)
    return o.C(19, 15, 0, 1.1, 4.4, "crema").E(19, 20.6, 0, 1, 1.7, 1, "fuego")


@deco
def mesa_te():
    o = mesa(Obj(), 22, 13, 11)
    o.E(-4, 17, 0, 4.4, 3.8, 4, "turquesa").C(-4, 20, 0, 2, 1, "oro").E(-4, 21.6, 0, .9, mat="oro")
    o.L((-.6, 16.6, 0), (2.6, 19.4, 0), 1, "turquesa").T(-8.6, 17, 0, 2, .7, "turquesa", eje="z")
    return o.C(6, 13.6, 2, 3.4, .8, "blanco").C(6, 14.2, 2, 1.6, 2.6, "blanco", r2=2.3)


@deco
def mesa_alquimia():
    o = mesa(Obj(), 34, 14, 13, "oscura", pata=3)
    o.B(0, 4, 0, 30, 1.6, 11, "oscura"); libros(o, -13, -3, 5.6, 1, 6, 5)
    frasco(o, 3, 5.6, 2, "rojo", 1.8, 2.6); frasco(o, 9, 5.6, 2, "verde", 1.8, 2.6)
    o.E(-11, 19.4, 0, 3.6, mat="verde").C(-11, 21.6, 0, 1.2, 4, "cristal").C(-11, 25.4, 0, 1.5, 1, "madera")
    o.C(-2.4, 15.6, 0, 4, 6, "naranja", r2=1.2, red=.8).C(-2.4, 21.4, 0, 1.2, 2.4, "cristal")
    frasco(o, 5, 15.6, -1, "amatista", 2.6, 6.4)
    return o.L((8, 25.6, -1), (13, 22, 1), .7, "oro").C(13, 15.6, 1, 2.2, 5, "azul")


@deco
def picnic_set():
    o = Obj(sombra=False, cara=50)
    o.B(0, 0, 0, 27, .8, 18, "rojo", tex=lambda x, y, z: 2.6 * (((np.floor((x + 99) / 3.4) + np.floor((z + 99) / 3.4)) % 2) < 1))
    o.B(-6, .8, -1, 11, 6, 7.4, "paja", tex="th").T(-6, 7, -1, 4.4, .8, "madera", eje="z")
    o.C(5, .8, 3, 3.6, .8, "blanco").E(5, 2.4, 3, 2.2, 1.6, 2.2, "naranja")
    return o.C(9, .8, -4, 1.7, 6, "verde").C(9, 6.6, -4, .8, 2.6, "verde")


# ── guardar y exponer ────────────────────────────────────────────────────

def _cajonera(o, w, h, d, filas, cols=1, m="madera"):
    o.B(0, 1.6, 0, w, h, d, m); o.B(0, 0, 0, w - 2, 2, d - 2, "oscura"); o.B(0, h + 1, 0, w + 2, 2, d + 1.6, m)
    a, b = (w - 2) / cols, (h - 1.5) / filas
    for i in range(cols):
        for j in range(filas):
            x, y = -(w - 2) / 2 + a * (i + .5), 2.4 + b * j
            o.B(x, y, d / 2, a - 1.4, b - 1.3, 1.4, "clara", r=.4); o.E(x, y + b / 2 - .6, d / 2 + 1.2, .9, mat="oro")
    return o


@deco
def nightstand():
    o = _cajonera(Obj(), 16, 15, 11, 2)
    return o.C(-4, 18, 0, 1.4, 5, "crema").E(-4, 24.6, 0, 1.1, 1.9, 1.1, "fuego").B(3.6, 18, 0, 7, 2.2, 6, "rojo")


@deco
def dresser():
    o = _cajonera(Obj(), 25, 14, 11, 3)
    o.C(-4, 22.6, -3, 5.4, 1.8, "oro", eje="z").C(-4, 22.6, -2, 4, 1.4, "cristal", eje="z")
    return frasco(o, 7, 17.6, 0, "amatista", 2.6, 4.6)


@deco
def vanity_mirror():
    o = _cajonera(Obj(), 23, 10, 11, 2)
    o.C(0, 25, -3, 9.6, 2.4, "oro", eje="z").C(0, 25, -2, 7.6, 2, "cristal", eje="z", tex=lambda x, y, z: 1.2 * (np.abs(x + z * 0 - y * 0 + 2) < 1.4))
    return frasco(o, 8, 13.4, 3, "rosa", 1.5, 2.4)


@deco
def wardrobe():
    o = Obj()
    o.B(0, 1.6, 0, 19, 31, 11, "madera"); o.B(0, 0, 0, 21, 3, 12.6, "oscura"); o.B(0, 32, 0, 22, 3, 13.6, "oscura")
    for k in (-1, 1):
        o.B(k * 4.7, 4, 5.6, 8.2, 27, 1.2, "madera"); o.B(k * 4.7, 6, 6.2, 5.4, 10, 1, "clara"); o.B(k * 4.7, 18, 6.2, 5.4, 11, 1, "clara")
        o.E(k * 1.5, 17, 7.4, .9, mat="oro")
    return o


@deco
def estante_bajo():
    o = Obj()
    o.B(0, 0, 0, 33, 20, 9, "madera"); o.B(0, 2, 4, 29.6, 16.4, 9, "oscura", quita=True); o.B(0, 2, -3, 29.6, 16, 1, "oscura")
    o.B(0, 9.6, .6, 30, 1.6, 7, "clara"); o.B(0, 20, 0, 35, 2, 11, "madera")
    libros(o, -14, 3, 2, 1, 7, 3); libros(o, -4, 14, 11.2, 1, 6.6, 41)
    frasco(o, 7, 2, 2, "verde", 2, 3); frasco(o, 11.6, 2, 2, "rosa", 2, 3); o.E(-10, 14.2, 1.6, 2.8, mat="cristal")
    return o.C(-9, 22, 0, 2.6, 4, "ladrillo", r2=3.4).E(-9, 28, 0, 4, mat="hoja", tex="mota").B(8, 22, 0, 8, 2, 6, "azul").B(8, 24, 0, 7, 2, 5.4, "rojo")


@deco
def shelf():
    o = Obj()
    o.B(0, 0, 0, 45, 21, 8, "madera"); o.B(0, 2, 3.6, 42, 17.6, 8, "oscura", quita=True); o.B(0, 2, -2.6, 42, 17, 1, "oscura")
    o.B(0, 10, .6, 42, 1.6, 6.4, "clara")
    libros(o, -20, 4, 11.6, 1, 7, 9); libros(o, -8, 20, 2, 1, 7.4, 60)
    frasco(o, 8, 11.6, 1, "azul", 2, 3.4); frasco(o, 13, 11.6, 1, "rojo", 2, 3.4); frasco(o, 18, 11.6, 1, "verde", 1.8, 3.4)
    return o.E(-16, 5.2, 1.4, 3, mat="amatista").C(-11, 2, 1.4, 1.8, 4.6, "oro")


@deco
def wall_shelf_books():
    o = pared()
    o.B(0, 3, 0, 28, 2.2, 7, "madera")
    for x in (-9, 9):
        o.B(x, 0, -1, 2, 4, 4, "oscura")
    return libros(o, -12, 12, 5.2, 0, 9, 14)


@deco
def potion_rack():
    o = Obj()
    o.B(0, 0, 0, 30, 23, 8, "madera"); o.B(0, 2, 3.6, 26.6, 19.4, 8, "oscura", quita=True); o.B(0, 2, -2.6, 26.6, 19, 1, "oscura")
    o.B(0, 11, .6, 27, 1.6, 6.4, "clara"); o.B(0, 23, 0, 32, 2, 9.4, "madera")
    for i, m in enumerate(("naranja", "turquesa", "verde", "violeta", "rosa", "amatista", "rojo", "azul")):
        frasco(o, -10 + (i % 4) * 6.7, 12.6 if i < 4 else 2, 1.4, m, 2.4, 3.8)
    return o


@deco
def display_case():
    """Vacía por dentro: lo que se expone lo pone el juego (scripts/gameplay/vitrina.gd)."""
    o = Obj()
    o.B(0, 0, 0, 27, 8, 9, "madera"); o.B(0, 2, 4.4, 21, 4, 1.4, "clara"); o.E(0, 4, 5.4, .9, mat="oro")
    o.B(0, 8, 0, 27, 21, 6, "madera"); o.B(0, 9.6, 3, 23, 17.8, 7, "violeta", quita=True); o.B(0, 8.4, .6, 23, 1.4, 5, "rojo")
    o.B(0, 29, 0, 29, 1.6, 7.4, "oro")
    return o.D(-8, 24, 4, ["...w", "..w.", ".w..", "w..."], w=("violeta", 4)).D(-5, 24, 4, ["..w", ".w.", "w.."], w=("violeta", 4))


@deco
def jewelry_box():
    o = Obj()
    o.B(0, 0, 0, 26, 9, 13, "oscura"); o.B(0, 6, 0, 22, 5, 10, "rojo", quita=True); o.B(0, 5, 0, 22, 1.4, 10, "rojo")
    o.B(0, 8, -7, 26, 12, 2.6, "rojo", rx=-14, tex="silla"); o.B(0, 3, 6.6, 27, 1.4, 1, "oro")
    for x, z, m in ((-7, 1, "azul"), (-2, 3, "verde"), (3, 0, "amatista"), (7.6, 2.4, "oro"), (-4, -2, "oro"), (0, -1, "rosa")):
        o.E(x, 8.6, z, 2.3, mat=m)
    return o.B(0, 3, 7, 4, 4, 1.4, "oro")


@deco
def treasure_chest():
    o = Obj()
    o.B(0, 0, 0, 27, 11, 15, "madera", tex="th"); o.B(0, 8, 0, 23, 5, 11.6, "oscura", quita=True)
    o.E(0, 9, 0, 11.4, 4.6, 6, "oro", tex="mota")
    for x, z, m in ((-6, 3, "rojo"), (5, 4, "cristal"), (0, 5, "amatista"), (8, 0, "verde")):
        o.E(x, 12.6 - abs(x) * .16, z, 1.9, mat=m)
    o.C(0, 17, -9, 6.6, 27, "madera", eje="x")
    for x in (-11, 11):
        o.B(x, 0, 0, 2.6, 11.4, 15.8, "oro"); o.C(x, 17, -9, 7.1, 2.6, "oro", eje="x")
    return o.B(0, 5, 7.8, 5, 5, 1.4, "oro").D(0, 7.4, 9, ["k", "k"], k="2b1b35")


@deco
def blanket_chest():
    return cofre().B(-2, 14.4, .6, 14, 5.4, 15.4, "azul", r=1.6, tex="silla").B(-2, 10, 7.8, 14, 7, 1.6, "azul", r=.6, tex="tv")


@deco
def caja_madera():
    o = Obj()
    o.B(0, 0, 0, 20, 16, 13, "madera", tex="th")
    for x in (-8.6, 8.6):
        o.B(x, 0, 0, 3, 16.4, 13.8, "clara")
    return o.B(0, 0, 0, 20.6, 3, 13.8, "clara").B(0, 13.6, 0, 20.6, 3, 13.8, "clara").L((-6.6, 3.6, 7), (6.6, 13, 7), 1.1, "clara")


@deco
def barril_deco():
    o = Obj()
    duela = lambda x, y, z: -1. * ((np.arctan2(z, x) * 9 + 60) % 3.6 < .8)
    o.C(0, 0, 0, 7.4, 11, "madera", r2=9.4, tex=duela); o.C(0, 11, 0, 9.4, 11, "madera", r2=7.4, tex=duela)
    for y, r in ((2, 8.3), (7.4, 9.5), (14, 9.5), (19.4, 8.3)):
        o.T(0, y, 0, r - .5, 1.1, "hierro")
    return o.C(0, 20, 0, 6, 2.6, "oscura", quita=True)


@deco
def compost_bin():
    o = Obj()
    o.B(0, 0, 0, 18, 15, 13, "madera", tex="th"); o.B(0, 12, 0, 14.6, 5, 10, "tierra", quita=True); o.B(0, 11, 0, 14.6, 2, 10, "tierra", tex="mota")
    for x in (-8, 8):
        o.B(x, 0, 5.6, 2.6, 16.6, 2.6, "clara")
    for x in (-4, 0, 4):
        o.L((x, 13, 0), (x, 17, 0), .8, "hoja").E(x - 1.4, 18, 0, 1.7, 1, 1, "verde", rz=-30).E(x + 1.4, 18, 0, 1.7, 1, 1, "verde", rz=30)
    return o


@deco
def reception_desk():
    o = _cajonera(Obj(), 43, 12, 11, 1, 3)
    o.C(-15, 15, 0, 3.6, 1, "oro").E(-15, 16.4, 0, 2.8, 2.6, 2.8, "oro").E(-15, 19.4, 0, .8, mat="oro")
    o.B(-1, 15, 1, 11, 1.2, 8, "crema").D(-1, 17, 1, ["kkk.kk", "......", "kk.kkk"], k="8f6a5c")
    o.C(14, 15, 0, 2.6, 4, "ladrillo", r2=3.4)
    return mata(o, 14, 21.6, 0, 3.6, "hoja", 4)


@deco
def workbench():
    o = mesa(Obj(), 31, 14, 12, pata=3.4)
    o.B(0, 3, 0, 27, 1.8, 11, "oscura").B(-7, 4.8, 1, 8, 5, 7, "clara")
    o.L((-10, 15.4, 3), (0, 15.6, -1), .9, "clara").B(.6, 14.6, -1.4, 3.4, 3, 6, "hierro", ry=-20)
    return o.B(11, 14.6, 1, 7, 4, 6, "hierro").B(11, 18.4, 1, 8, 2, 2, "hierro").C(6, 14.6, -4, 1.8, 4, "rojo")


@deco
def cash_register():
    o = Obj()
    o.B(0, 0, 0, 22, 7, 14, "oro"); o.B(0, 1.4, 7, 18, 4, 1.2, "oscura"); o.E(0, 3.4, 8, 1, mat="oro")
    o.B(0, 7, -1, 19, 9, 10, "rojo", rx=-16); o.B(0, 16, -4, 13, 6.6, 5, "oro", r=1.4); o.B(0, 17.4, -1.4, 10, 4, 1, "verde")
    o.D(0, 19.4, -.6, ["w.ww.w"], w="fffbe8")
    for j in range(3):
        for i in range(4):
            o.E(-6 + i * 4, 9.6 + j * 2.6, 4.6 - j * .9, 1.15, mat="crema")
    return o.L((11, 9, 0), (13.4, 15, 1), 1, "hierro").E(13.6, 16, 1, 1.7, mat="oro")


@deco
def business_card_holder():
    o = Obj()
    return o.B(0, 0, 0, 14, 4, 8, "oro").B(0, 3, -1, 11, 8, 1.4, "blanco", rx=-12).B(0, 3, 1.4, 11, 5.4, 1.4, "crema", rx=-12).D(0, 7, 2, ["kkkk.k"], k="842840")


# ── luz y fuego ──────────────────────────────────────────────────────────

@deco
def candle():
    o = Obj()
    return o.C(0, 0, 0, 4, 1.6, "oro", red=.6).C(0, 1, 0, 2.2, 8.4, "crema").E(-1.8, 7, 1, .9, 1.8, .9, "blanco").E(0, 12.4, 0, 1.5, 2.8, 1.5, "fuego")


@deco
def torch():
    o = Obj(sombra=False)
    o.C(0, 0, 0, 1.6, 15, "madera", r2=2); o.C(0, 13, 0, 2.4, 5, "hierro", r2=4); o.T(0, 14.6, 0, 2.6, .7, "oro")
    return llama(o, 0, 17, 0, 1.0)


@deco
def torch_stake():
    o = Obj(t=1.1)
    o.C(0, 0, 0, 1.5, 17, "oscura", r2=2, tex="th"); o.C(0, 16, 0, 2.6, 5, "hierro", r2=4.4)
    return llama(o, 0, 20, 0, 1.15)


@deco
def brazier():
    o = Obj()
    for i in range(3):
        a = i * 2.1 + .5
        o.L((9 * sin(a), 0, 7 * cos(a)), (4 * sin(a), 11, 3 * cos(a)), 1.4, "hierro")
    o.C(0, 10, 0, 5.4, 6, "hierro", r2=11); o.T(0, 16, 0, 10.4, 1.2, "hierro"); o.C(0, 14.4, 0, 9.4, 1.6, "fuego", tex="mota")
    return llama(o, 0, 16, 0, 1.6, 1)


@deco
def lantern():
    o = Obj()
    o.C(0, 0, 0, 6, 2.6, "piedra", red=.8).C(0, 2.4, 0, 1.5, 15, "hierro").T(0, 9, 0, 1.6, .8, "oro")
    o.B(0, 17, 0, 8.6, 1.8, 8.6, "hierro").B(0, 18.8, 0, 6.4, 8, 6.4, "fuego", tex=lambda x, y, z: 1. - .3 * np.hypot(x, y))
    for x in (-3.6, 3.6):
        o.B(x, 18, 3.6, 1.3, 9, 1.3, "hierro"); o.B(x, 18, -3.6, 1.3, 9, 1.3, "hierro")
    return o.C(0, 26.6, 0, 6.8, 5, "hierro", r2=1).E(0, 32.6, 0, 1.5, mat="oro")


@deco
def floor_lamp():
    o = Obj()
    o.C(0, 0, 0, 5, 2, "oro", red=.8).C(0, 1.6, 0, 1.1, 19, "oro").E(0, 9, 0, 1.8, mat="oro")
    return o.C(0, 18, 0, 8, 9, "crema", r2=4.8, tex=lambda x, y, z: .8 - 1. * (np.cos(np.arctan2(z, x) * 9) > .75)).T(0, 18.4, 0, 7.6, .7, "rojo")


@deco
def wall_lamp():
    o = pared()
    o.B(-6, 6, -2, 3, 11, 2, "hierro").L((-5, 14, -1), (3, 16, 2), 1.1, "hierro").L((3, 16, 2), (3, 12, 2), .9, "hierro")
    return o.C(3, 5, 2, 6.4, 7, "crema", r2=3, tex=lambda x, y, z: 0 * x + .8).T(3, 5.4, 2, 6, .8, "oro").E(3, 4.4, 2, 2.4, mat="fuego")


@deco
def fireplace():
    o = Obj()
    o.B(0, 0, 0, 30, 20, 11, "piedra", tex="ladrillo"); o.B(0, 2, 5, 17, 13, 12, "negro", quita=True); o.B(0, 2, -2, 17, 13, 1, "negro")
    o.B(0, 20, .6, 34, 3, 14, "madera"); o.B(0, 0, 3, 34, 2, 17, "piedra")
    o.L((-6, 3.4, 4), (6, 3.6, 3), 1.5, "oscura"); o.L((-5, 3.4, 2), (5, 4.6, 5), 1.4, "oscura")
    return llama(o, 0, 4.4, 4, 1.15, 2)


@deco
def kitchen_stove():
    o = Obj()
    o.B(0, 2, 0, 25, 17, 13, "hierro"); o.B(0, 19, 0, 27, 2, 15, "hierro"); o.C(8, 21, -3, 2.6, 11, "hierro"); o.C(8, 31, -3, 3.4, 2, "hierro")
    for x in (-10, 10):
        o.B(x, 0, 4, 3, 3, 3, "oro")
    o.B(0, 4, 6, 16, 9, 4, "negro", quita=True); llama(o, 0, 4.4, 6, .9, 1); o.B(0, 3, 7, 17, 1.6, 1.4, "oro")
    for x in (-8, 0, 8):
        o.E(x, 16.4, 7, 1.3, mat="oro")
    return o.C(-5, 21, 1, 4.6, 5, "rojo").C(-5, 25.6, 1, 4.9, 1.4, "rojo").E(-5, 27.8, 1, 1, mat="oro")


@deco
def butterfly_jar():
    o = Obj(t=1.35)
    o.C(0, 0, 0, 5, 11, "cristal", red=1.6, tex=lambda x, y, z: -.9 + 0 * x).C(0, 11, 0, 3.4, 1.6, "cristal").C(0, 12.4, 0, 3.8, 2.4, "madera", red=.7)
    return o.D(-1, 7, 5, ["y..", "...", "..y", ".y."], y="ffe07a").D(0, 2.6, 5, [".g.g.", "ggggg"], g="3b7d4f")


@deco
def soul_bowl():
    o = Obj(t=1.4)
    o.C(0, 0, 0, 4, 2, "hierro", red=.7).C(0, 1.6, 0, 3, 5, "hierro", r2=7.4).T(0, 6.6, 0, 6.8, .9, "oro").C(0, 5.6, 0, 6, 1, "cristal")
    for x, h, r in ((-1.8, 6, 2.2), (1.6, 8, 2.4), (0, 12, 1.8)):
        o.C(x, 6, .5, r, h, "cristal", r2=.3)
    return o


# ── cristales y magia ────────────────────────────────────────────────────

@deco
def crystal_ball():
    o = Obj(t=1.25)
    for i in range(3):
        a = i * 2.1 + .5
        o.L((5.6 * sin(a), 0, 5 * cos(a)), (4 * sin(a), 4.4, 3.5 * cos(a)), 1.3, "oro")
    return o.T(0, 4.6, 0, 4.8, 1.2, "oro").E(0, 11, 0, 7.4, mat="cristal", tex=lambda x, y, z: .9 * np.sin(x * .8 + np.sin(y * .9) * 1.6) - .5)


@deco
def crystal_cluster():
    o = Obj()
    o.E(0, 2, 0, 13, 4.4, 9, "piedra", tex="mota")
    cristal(o, 0, -1, 25, 4.4); cristal(o, -6.4, 1, 17, 3.4, "cristal", rz=16); cristal(o, 6.4, 1, 18, 3.6, rz=-15)
    return cristal(cristal(o, -2.6, 5, 11, 2.6, "amatista", rx=18), 5, 5, 9, 2.4, "cristal", rx=16, rz=-20)


@deco
def altar():
    o = Obj()
    o.B(0, 0, 0, 28, 4, 17, "piedra", tex="ladrillo").B(0, 4, 0, 22, 9, 12, "piedra", tex="ladrillo").B(0, 13, 0, 27, 3, 16, "piedra")
    o.B(0, 11, 1, 9, 5.6, 15.4, "violeta", r=.6).D(0, 13, 9, [".o.", "ooo", ".o."], o="f6c964")
    o.C(0, 16, 0, 3, 1.4, "oro").E(0, 20.4, 0, 3.8, mat="amatista")
    for x in (-10, 10):
        o.C(x, 16, 0, 1.6, 4.6, "crema").E(x, 22, 0, 1.2, 2, 1.2, "fuego")
    return o


@deco
def dreamcatcher():
    o = pared(1.5)
    o.T(0, 20, 0, 7, 1.1, "madera", eje="z")
    for i in range(3):
        a = i * pi / 3
        o.L((6.6 * cos(a), 20 + 6.6 * sin(a), 0), (-6.6 * cos(a), 20 - 6.6 * sin(a), 0), .5, "crema")
    o.E(0, 20, .6, 2, mat="cristal")
    for x, l in ((-5, 5), (0, 8), (5, 5)):
        o.L((x, 14, 0), (x, 13 - l * .4, 0), .5, "crema").E(x, 12 - l * .9, 0, 1.6, 3.4, .8, "turquesa" if x else "violeta")
    return o


@deco
def meteor_crater():
    o = Obj(sombra=False)
    o.C(0, 0, 0, 15.6, 6, "tierra", r2=11, tex="mota").C(0, 3, 0, 9.6, 6, "tierra", quita=True).C(0, .6, 0, 9.6, 3, "tierra", tex="mota")
    for i in range(7):
        a = i * .9
        o.E(12 * cos(a), 5.4, 10 * sin(a), 2.6, 1.8, 2.2, "calida")
    return o.E(0, 6, 0, 5.6, 5, 5.4, "amatista", tex=lambda x, y, z: -1.4 * (np.sin(x * 1.3 + y) * np.sin(z + y * 1.7) > .3))


@deco
def zodiac_wheel():
    o = pared()
    o.C(0, 16, 0, 14.6, 2.4, "azul", eje="z").T(0, 16, 1, 14, 1.4, "oro", eje="z").T(0, 16, 1, 8, .9, "oro", eje="z")
    for i in range(12):
        a = i * pi / 6
        o.E(11 * cos(a), 16 + 11 * sin(a), 1.4, 1.3, mat="crema" if i % 2 else "cristal")
    for i in range(8):
        a = i * pi / 4
        o.L((0, 16, 1), (6.6 * cos(a), 16 + 6.6 * sin(a), 1), 1.3 if i % 2 == 0 else .8, "oro", .4)
    return o.E(0, 16, 2, 2.8, mat="naranja")


@deco
def compass_rose():
    o = pared()
    o.C(0, 14, 0, 13, 2.4, "madera", eje="z").C(0, 14, .8, 10.6, 2, "crema", eje="z", tex=lambda x, y, z: 0 * x + .6).T(0, 14, 1, 11, 1, "oro", eje="z")
    for i in range(8):
        a = i * pi / 4
        r = 9.6 if i % 2 == 0 else 5.6
        o.L((0, 14, 2), (r * cos(a), 14 + r * sin(a), 2), 1.8, ("rojo" if i == 2 else "azul") if i % 2 == 0 else "oro", .2)
    return o.E(0, 14, 3, 1.8, mat="oro")


# ── papeles, libros, escritorio ──────────────────────────────────────────

@deco
def tome_stack():
    o = Obj()
    for i, (m, w, g, d) in enumerate((("rojo", 23, 5.4, 15), ("azul", 20, 5, 14), ("verde", 17, 4.6, 12))):
        y = sum((5.4, 5, 4.6)[:i])
        o.B((i % 2) * 1.5, y + .8, .4, w - 2, g - 1.6, d - .6, "crema", tex=lambda x, y, z: -.9 * ((y + 50) % 1.8 < .7), ry=i * 5 - 4)
        o.B((i % 2) * 1.5, y, 0, w, 1.3, d, m, ry=i * 5 - 4); o.B((i % 2) * 1.5, y + g - 1.2, 0, w, 1.3, d, m, ry=i * 5 - 4)
    return o


@deco
def spellbook_open():
    o = Obj()
    o.B(0, 0, 0, 26, 1.6, 17, "violeta")
    for k in (-1, 1):
        o.B(k * 6, 1.6, 0, 11.6, 2.6, 15, "crema", r=1, rz=k * 7)
    return o.D(-6, 6, 0, [".aaa.", "a.a.a", "aa.aa", "a.a.a", ".aaa."], a="7440a8").D(6.4, 6, 0, ["kkkkk", ".....", "kkk.k", ".....", "kk.kk"], k="8f6a5c").B(0, 3.6, 7, 1.8, 1, 5, "rojo")


@deco
def guest_book():
    o = Obj()
    o.B(0, 0, 0, 23, 1.6, 14, "rojo")
    for k in (-1, 1):
        o.B(k * 5.3, 1.6, 0, 10.2, 2, 12, "crema", r=.9, rz=k * 6)
    return o.D(-5, 5, 0, ["kkkkk", ".....", "kkkk.", ".....", "kkk.."], k="4b6cc0").L((3, 4.6, 3), (10, 9, -5), .8, "oro", 1.3)


@deco
def letter_seal():
    o = Obj()
    o.B(0, 0, 0, 18, 1.6, 12, "crema"); o.L((-8.4, 1.6, -5), (0, 1.8, 1), .7, "crema"); o.L((8.4, 1.6, -5), (0, 1.8, 1), .7, "crema")
    o.D(0, 2, -2, ["k.........k", ".k.......k.", "..k.....k..", "...k...k..."], k="a8876c")
    return o.C(0, 1.4, 1.6, 3, 1.4, "rojo", red=.7)


@deco
def inkwell():
    o = Obj()
    o.C(0, 0, 0, 5.4, 6, "azul", r2=4.6, red=1).C(0, 6, 0, 2.6, 2, "azul").C(0, 7.4, 0, 3.2, 1.2, "oro")
    return o.L((0, 8, 0), (3, 13, -1), .7, "crema").L((3, 13, -1), (6, 23, -2), 2, "blanco", .6)


@deco
def quill_stand():
    o = Obj()
    o.B(0, 0, 0, 13, 4, 9, "madera").B(0, 4, 0, 10, 2, 7, "clara")
    for x, m in ((-4.4, "blanco"), (0, "rosa"), (4.4, "turquesa")):
        o.L((x, 6, 0), (x * 1.3, 11, 0), .7, "oro").L((x * 1.3, 11, 0), (x * 1.8, 22, -1), 2, m, .7)
    return o


@deco
def tarot_pile():
    o = Obj()
    o.B(5, 0, -1, 9, 5, 12, "violeta", tex="th").B(5, 5, -1, 9.2, .8, 12.2, "oro").D(5, 6.6, -1, [".o.", "ooo", ".o."], o="7440a8")
    return o.B(-6, 0, 2, 8.6, .9, 11.6, "crema", ry=14).D(-6, 1.6, 2, ["..o..", ".ooo.", "..o..", ".o.o."], o="e29a40")


@deco
def business_license():
    o = pared()
    return o.B(0, 0, 0, 22, 26, 2, "madera").B(0, 2.4, .8, 17, 21, 1.4, "crema").D(0, 19, 2, ["rrrrrrrrr"], r="842840").D(0, 13, 2, ["kkkkkkkkk", ".........", "kkkkkkk..", ".........", "kkkkkkkk."], k="8f6a5c").C(5, 6, 2, 2.6, 1, "rojo", eje="z")


@deco
def map_scroll():
    o = pared()
    o.B(0, 3, 0, 25, 16, 1.4, "crema", tex=lambda x, y, z: -.9 * (azar(x / 3 + 30, y / 2 + 30, 4) > .85))
    for x in (-13, 13):
        o.C(x, 1.6, .6, 1.9, 19, "madera"); o.E(x, .8, .6, 1.5, mat="oro"); o.E(x, 21.4, .6, 1.5, mat="oro")
    o.D(5, 12, 1, ["..aaaaa", ".aaaaaa", "aaaaaaa", "aaaaaaa", ".aaaaaa", "..aaaaa"], a="8cd6ff")
    return o.D(-4, 11, 1, ["r.r....", ".r.....", "r.r.k..", ".....k.", "......k"], r="bd3644", k="8f6a5c")


@deco
def chalkboard():
    o = Obj(cara=14)
    for x in (-12, 12):
        o.B(x, 0, -1, 2.4, 6, 4, "oscura")
    o.B(0, 4, 0, 30, 18, 2.4, "madera").B(0, 6, .8, 26, 14, 1.8, "hoja", tex=lambda x, y, z: 0 * x - 1.6)
    return o.D(-3, 13.4, 2, ["w.ww.www.w.", "...........", "ww.www.ww..", "...........", "wwww.ww...."], w="dff0e4").D(8.6, 15, 2, [".y.", "yyy", ".y."], y="ffe07a").B(0, 4, 2, 24, 1.4, 2, "clara")


@deco
def price_board():
    o = Obj(cara=14)
    for x in (-8, 8):
        o.L((x * 1.2, 0, 3), (x, 25, 0), 1.3, "madera")
    o.B(0, 7, 1, 21, 20, 2.4, "madera").B(0, 9, 1.8, 17.4, 16, 1.8, "hierro", tex=lambda x, y, z: 0 * x - 1.4)
    return o.D(0, 21, 3, [".oooooo.", "........"], o="f6c964").D(0, 15, 3, ["www....o", "........", "ww.w...o", "........", "wwww...o"], w="e4e6ee", o="f6c964")


@deco
def quest_board():
    o = Obj(cara=14)
    for x in (-13, 13):
        o.B(x, 0, 0, 3, 28, 3, "oscura")
    o.B(0, 7, 0, 25, 17, 2, "madera", tex="th"); o.B(0, 24, .6, 34, 2, 6, "rojo", rx=20); o.B(0, 26, -.6, 30, 2, 4, "rojo")
    for x, y, w, h, m, r in ((-7, 14.4, 7, 7, "crema", 5), (1.4, 13, 7, 9, "blanco", -4), (8, 16, 5.4, 6, "crema", 7), (-6, 8.4, 8, 4.4, "blanco", -3), (7, 8.6, 6, 5, "rosa", 4)):
        o.B(x, y, 1.4, w, h, .9, m, rz=r, r=.2); o.E(x, y + h - .8, 2.4, .8, mat="rojo")
    return o


@deco
def arrow_marker():
    o = Obj(cara=14)
    o.B(0, 0, -.6, 3, 17, 3, "oscura").B(-2, 8, 1, 18, 8, 2.4, "madera", tex="th").B(7, 9.2, 1, 5.7, 5.7, 2.4, "madera", rz=45)
    return o.D(-1, 12.4, 3, ["....y..", "yyyyyy.", "....y.."], y="fdf0b8")


@deco
def signpost():
    o = Obj(cara=16)
    o.C(0, 0, 0, 1.9, 29, "oscura").E(0, 29.6, 0, 2.2, mat="oro").E(0, .6, 0, 6, 1.8, 4, "hoja")
    o.B(3, 20, 1.6, 20, 6, 2, "madera", tex="veta").B(13, 21, 1.6, 4.2, 4.2, 2, "madera", rz=45).B(-3, 11, 1.6, 19, 6, 2, "clara", tex="veta").B(-12.4, 12, 1.6, 4.2, 4.2, 2, "clara", rz=45)
    return o.D(3, 23, 3, ["kk.kkk.k"], k="52333f").D(-3, 14, 3, ["kkk.k.kk"], k="8a5540")


LETRAS = {"T": "111 010 010 010 010", "I": "1 1 1 1 1", "E": "111 100 110 100 111", "N": "1001 1101 1011 1001 1001",
          "D": "110 101 101 101 110", "A": "010 101 111 101 101"}


@deco
def shop_sign():
    o = pared()
    filas = [".".join(LETRAS[c].split()[j].replace("0", ".").replace("1", "o") for c in "TIENDA") for j in range(5)]
    o.C(0, 21, 0, 1.2, 28, "hierro", eje="x")
    for x in (-9, 9):
        o.B(x, 16, 0, 1.4, 5, 1.4, "hierro")
    return o.B(0, 2, 0, 29, 15, 2.4, "oro", r=1).B(0, 3.6, .8, 26, 11.8, 2, "violeta", tex=lambda x, y, z: 0 * x - .8).D(0, 9.6, 2, filas, o="fdf0b8")


# ── relojes, espejos, cuadros, ventanas ──────────────────────────────────

@deco
def clock():
    o = pared()
    o.B(0, 2, 0, 21, 24, 4, "violeta", r=1).B(0, 25, 0, 24, 3, 5, "oro").B(0, 0, 0, 24, 3, 5, "oro").B(0, 4, 1.6, 8, 5, 2, "oscura", quita=True)
    return esfera_reloj(o, 17, 2, 6.4).L((0, 9, 2.4), (0, 6, 2.4), .6, "oro").E(0, 5.4, 2.6, 1.8, mat="oro")


@deco
def clock_round():
    return esfera_reloj(pared(), 10, 0, 7, "madera")


def _reloj_pie(m):
    o = Obj(cara=14)
    o.B(0, 0, 0, 17, 5, 8, m).B(0, 5, 0, 13, 15, 6, m).B(0, 20, 0, 17, 14, 8, m).C(0, 34, 0, 6.4, 6, m, eje="z").E(0, 41.4, 0, 1.5, mat="oro")
    o.B(0, 6, 2.6, 8, 13, 3, "negro", quita=True).B(0, 6, 0, 8, 13, 1, "negro")
    return esfera_reloj(o, 27, 4, 5).L((0, 19, 2), (0, 11, 2), .6, "oro").E(0, 10, 2.4, 2.4, mat="oro")


@deco
def reloj_abuelo():
    return _reloj_pie("madera")


@deco
def wall_clock_pendulum():
    return _reloj_pie("oscura")


@deco
def cuckoo_clock():
    o = pared()
    o.B(0, 8, 0, 14, 13, 5, "madera", tex="tv")
    for k in (-1, 1):
        o.B(k * 5, 20, 1, 13, 2.4, 8, "rojo", rz=-k * 36); o.L((k * 3, 8, 1), (k * 3, 3, 1), .5, "oro"); o.C(k * 3, 0, 1, 1.4, 4, "oro")
    return esfera_reloj(o, 13, 2.4, 3.8).E(0, 20.6, 4, 1.8, mat="azul").E(0, 20.2, 6, .9, mat="naranja")


@deco
def pocket_watch():
    o = pared()
    return esfera_reloj(o, 8, 0, 6).C(0, 15.6, 0, 1.4, 2, "oro").T(0, 19, 0, 2, .7, "oro", eje="z")


@deco
def hourglass():
    o = Obj(cara=16)
    o.C(0, 0, 0, 6.6, 2.4, "madera").C(0, 20, 0, 6.6, 2.4, "madera")
    o.C(0, 2.4, 0, 4.6, 8.6, "cristal", r2=1).C(0, 11, 0, 1, 9, "cristal", r2=4.6)
    o.C(0, 2.4, .6, 4.5, 4, "oro", r2=2).C(0, 12, .6, 1, 4.6, "oro", r2=3)
    for x in (-5.8, 5.8):
        o.C(x, 2, 2, .9, 18.4, "oro")
    return o


@deco
def mirror():
    o = Obj(cara=14)
    o.B(0, 2, 0, 20, 25, 2.6, "oro", r=1).B(0, 4.4, 1, 15.6, 20, 1.6, "azul", tex=lambda x, y, z: 1.2 + 1.2 * (np.abs(x + y * .8 - 2) < 1.6) + .9 * (np.abs(x + y * .8 + 3) < .8))
    return o.E(0, 27.6, .6, 2.8, mat="amatista").B(0, 0, 1, 15, 3, 5, "madera")


@deco
def espejo_pie():
    o = Obj(cara=14)
    for x in (-8, 8):
        o.B(x, 0, 0, 2.4, 22, 2.4, "oscura"); o.B(x, 0, 0, 2.6, 2, 9, "oscura"); o.E(x, 23, 0, 1.6, mat="oro")
    return o.E(0, 17, 0, 7.4, 13, 1.6, "oro").E(0, 17, 1, 5.6, 11, 1.4, "azul", tex=lambda x, y, z: 1.6 + 1. * (np.abs(x + y * .5 - 1) < 1))


@deco
def framed_photo():
    o = Obj(cara=14)
    o.B(0, 1, 0, 17, 17, 2.4, "oro").B(0, 3.4, .8, 12.6, 12.4, 1.6, "agua").B(0, 3.4, 1.2, 12.6, 4, 1.6, "verde")
    for x, m, p in ((-2.8, "rojo", "oscura"), (2.8, "violeta", "naranja")):
        o.C(x, 3.4, 2, 2.4, 5, m, r2=1.6).E(x, 9.8, 2.2, 1.9, mat="crema").E(x, 11, 1.7, 2.1, 1.5, 1.7, p)
    return o


@deco
def painting():
    o = pared()
    o.B(0, 0, 0, 29, 26, 2.6, "oro", r=1).B(0, 3, 1, 23.4, 20, 1.6, "violeta", tex=lambda x, y, z: -1.1 + .06 * -y)
    o.E(6, 17, 1.8, 3.6, 3.6, .6, "crema").E(4.4, 17.8, 2, 3.2, 3.2, .7, "violeta", tex=lambda x, y, z: 0 * x - 2)
    for x, h in ((-8, 8), (-2, 11), (4.6, 7), (9, 9)):
        o.C(x, 3.4, 1.6, 4.4, h, "azul", r2=.3, tex=lambda x, y, z: 0 * x - 1)
    return o.D(-6, 18, 3, ["w...w.", "......", "..w...", ".....w"], w="fbe8b8")


def _vidrio(x, y, z):
    return 1.6 + 1.1 * (np.abs(x + y * .7) < 1.2)


@deco
def window():
    o = pared()
    o.B(0, 0, 0, 14, 16, 2.4, "madera").B(0, 1.8, .6, 10.6, 12.4, 2, "azul", tex=_vidrio)
    return o.B(0, 1, 1.4, 1.4, 14, 1.6, "madera").B(0, 7.4, 1.4, 12, 1.4, 1.6, "madera").B(0, -1, 1, 16, 2, 4, "clara")


@deco
def window_curtain():
    o = pared()
    o.B(0, 2, 0, 22, 25, 2.4, "madera").B(0, 4, .6, 18, 21, 2, "azul", tex=_vidrio).B(0, 4, 1.4, 1.6, 21, 1.6, "madera").B(0, 14, 1.4, 18, 1.6, 1.6, "madera")
    o.C(0, 28.6, 2.6, 1.1, 29, "oro", eje="x").B(0, 23.6, 2.8, 26, 5, 2, "rojo", r=.8, tex="tv")
    for k in (-1, 1):
        o.B(k * 9.4, 13, 2.8, 7, 13, 2, "rojo", r=.8, tex="tv").B(k * 10.6, 2, 2.8, 5, 11, 2, "rojo", r=.8, tex="tv").T(k * 10.4, 13, 2.8, 2.4, .9, "oro"); o.E(k * 14.6, 28.6, 2.6, 1.6, mat="oro")
    return o


@deco
def arch_window():
    o = pared()
    o.B(0, 0, 0, 17, 17, 3, "piedra").C(0, 17, 0, 8.5, 3, "piedra", eje="z").B(0, 2, 1, 12.4, 15, 3, "azul", tex=_vidrio).C(0, 17, 1, 6.2, 3, "amatista", eje="z")
    o.B(0, 2, 2, 1.3, 21, 1.6, "hierro").B(0, 9, 2, 12.4, 1.3, 1.6, "hierro").B(0, 16.4, 2, 12.4, 1.3, 1.6, "hierro")
    return o.B(0, -1.6, 1, 20, 2.6, 5, "piedra")


@deco
def tapestry():
    o = pared()
    o.C(0, 27, 0, 1.3, 27, "madera", eje="x").E(-14, 27, 0, 1.8, mat="oro").E(14, 27, 0, 1.8, mat="oro")
    o.B(0, 3, 0, 22, 24, 1.6, "violeta").B(0, 4.6, .4, 18, 20, 1.5, "azul", tex=lambda x, y, z: 0 * x - .7)
    o.C(0, 15, 1, 6, 1, "oro", eje="z").C(2.2, 16.4, 1.4, 5, 1.2, "azul", eje="z", tex=lambda x, y, z: 0 * x - .7)
    for i in range(6):
        o.B(-9.5 + i * 3.8, 0, 0, 1.6, 3.6, 1.2, "oro")
    return o.D(4, 14, 2, [".w.", "www", ".w."], w="fdf0b8").D(-5, 22, 2, ["w......w"], w="fdf0b8")


@deco
def pennant():
    o = pared()
    o.C(0, 14, 0, 1, 31, "oscura", eje="x").E(-16, 14, 0, 1.6, mat="oro").E(16, 14, 0, 1.6, mat="oro")
    for i, m in enumerate(("rojo", "naranja", "verde", "azul", "violeta")):
        o.C(-12 + i * 6, 2, .4, .3, 11.4, m, r2=2.9)
    return o


@deco
def antlers():
    o = pared()
    o.E(0, 8, 0, 6, 8, 2, "madera").E(0, 8, 2, 2.6, 4, 2.4, "crema")
    for k in (-1, 1):
        o.L((k * 2, 11, 2), (k * 8, 14, 2), 1.5, "crema").L((k * 8, 14, 2), (k * 12, 21, 2), 1.4, "crema", .7)
        o.L((k * 6, 13, 2), (k * 6, 19, 2), 1.2, "crema", .6).L((k * 10, 17, 2), (k * 14, 17.4, 2), 1.1, "crema", .6)
    return o


@deco
def crossed_swords():
    o = pared()
    for k in (-1, 1):
        o.L((k * 7, 7, k), (-k * 11, 25, k), 1.7, "blanco", .7).L((k * 9.6, 9.6, k), (k * 4.8, 4.8, k), 1.2, "oro").L((k * 7, 7, k), (k * 11, 3, k), 1.2, "madera").E(k * 11.6, 2.4, k, 1.7, mat="oro")
    return o.C(0, 14, 0, 6, 2.4, "rojo", eje="z").T(0, 14, 1.4, 5.6, .9, "oro", eje="z").E(0, 14, 2, 2, mat="oro")


@deco
def biombo():
    o = Obj(cara=18)
    for x, a, z in ((-12, 24, 0), (0, -24, 0), (12, 24, 0)):
        o.B(x, 0, z, 13, 28, 2, "oscura", ry=a).B(x, 3, z + .4, 10, 22, 2, "rosa", ry=a, tex=lambda x, y, z: -1.2 * (np.abs(np.sin(y * .5) * 2.6 - x) < .8))
    return o


# ── plantas, comida y cacharros ──────────────────────────────────────────

@deco
def plant():
    o = maceta(Obj(), 6, 9, "azul")
    o.L((0, 9, 0), (0, 21, 0), 1.1, "hoja")
    for k in (-1, 1):
        o.E(k * 4.4, 13, 1, 4.6, 1.5, 2.2, "verde", rz=k * 32).E(k * 3.6, 17, -1, 3.8, 1.4, 2, "verde", rz=k * 38)
    for i in range(6):
        a = i * pi / 3
        o.E(3.8 * cos(a), 24 + 3.8 * sin(a), 0, 2.7, mat="violeta")
    return o.E(0, 24, 1.4, 2.7, mat="oro")


@deco
def flower_pot():
    o = maceta(Obj(t=1.55), 5, 7)
    for x, h, m in ((-3.4, 13, "rosa"), (0, 16, "rojo"), (3.4, 13.4, "oro")):
        o.L((x * .4, 7, 0), (x, h, 0), .8, "hoja"); flor(o, x, h + 1, 0, m, 2.2)
    return o.E(-3, 9, 1.6, 2.6, 1.2, 1.5, "verde", rz=25).E(3, 9, 1.6, 2.6, 1.2, 1.5, "verde", rz=-25)


@deco
def flower_vase():
    o = Obj()
    o.C(0, 0, 0, 3.4, 4, "azul", r2=5.4).E(0, 6, 0, 5.8, 5, 5.8, "azul").C(0, 9, 0, 2.6, 4, "azul", r2=3.6).T(0, 6, 0, 5.5, .8, "oro")
    mata(o, 0, 18, 0, 6, "hoja", 5)
    for i, m in enumerate(("rosa", "oro", "rojo", "blanco", "violeta", "rosa", "naranja")):
        a = i * 2 * pi / 6
        r = 5.4 if i < 6 else 0
        flor(o, r * cos(a), 19 + r * .9 * sin(a), 4 - abs(r) * .1, m, 2.4)
    return o


@deco
def maceta_grande():
    o = maceta(Obj(), 8, 11)
    for i in range(7):
        a = i * 2 * pi / 7
        o.L((0, 11, 0), (7.6 * cos(a), 20 + 4 * sin(a * 2 + 1), 5 * sin(a)), .9, "hoja")
        o.E(7.6 * cos(a), 21 + 4 * sin(a * 2 + 1), 5 * sin(a), 3.6, mat="verde", tex="mota")
    return o.E(0, 26, 0, 4.4, mat="verde", tex="mota")


@deco
def palm_plant():
    o = maceta(Obj(), 6, 8)
    o.L((0, 8, 0), (.6, 16, 0), 1.6, "madera")
    for i in range(9):
        a = i * 2 * pi / 9 + .2
        p = np.array([.6, 16, 0])
        for j in range(3):
            q = p + np.array([4.2 * cos(a), (4.2, .6, -3.6)[j], 3.6 * sin(a)])
            o.L(p, q, (1.4, 1.7, 1.2)[j], "verde" if i % 2 else "hoja", (1.7, 1.2, .4)[j]); p = q
    return o


@deco
def bonsai():
    o = Obj()
    o.B(0, 1, 0, 19, 5, 11, "azul", r=1).B(0, 0, 0, 15, 2, 8, "azul").B(0, 5.4, 0, 16, 1, 8.6, "hoja")
    o.L((0, 6, 0), (3, 11, 0), 2, "oscura", 1.7).L((3, 11, 0), (-2, 17, 0), 1.7, "oscura", 1.3).L((2, 11, 0), (9, 15, 0), 1.1, "oscura")
    o.E(-3, 20, 0, 8, 4, 5.4, "rosa", tex="mota").E(9.4, 17, 0, 5, 2.8, 3.8, "rosa", tex="mota")
    return o.E(1, 24, 0, 5, 2.8, 4, "rosa", tex="mota").E(-9, 14.4, 1, 3.8, 2.4, 3, "rosa", tex="mota").L((-1, 13, 0), (-8, 14, 0), .9, "oscura")


@deco
def apple_tree():
    o = Obj(t=1.1)
    o.C(0, 0, 0, 3.4, 11, "madera", r2=2.4, tex="tv")
    mata(o, 0, 19, 0, 11, "hoja", 8)
    for x, y in ((-6, 17), (1, 14), (6.6, 19), (-2, 23), (4, 26)):
        o.E(x, y, 9 - abs(y - 19) * .5, 1.7, mat="rojo")
    return o


@deco
def lavender_bush():
    o = Obj()
    o.E(0, 3, 0, 10, 4.4, 6, "hoja", tex="mota")
    for i in range(9):
        x = -8 + i * 2
        h = 10 + 4 * sin(i * 1.9)
        o.L((x * .8, 4, (i % 3) - 1), (x, h, (i % 3) - 1), .6, "verde").E(x, h, (i % 3) - 1, 1.4, 3, 1.4, "violeta" if i % 2 else "amatista")
    return o


@deco
def garden_patch():
    o = Obj(t=1.5)
    o.E(0, 1, 0, 11, 2.4, 7, "hoja", tex="mota")
    for x, z, h, m in ((-7, 0, 6, "rosa"), (-3, -3, 9, "rojo"), (1, 0, 7, "oro"), (5, -3, 9, "violeta"), (7.6, 1, 5, "blanco"), (-3, 4, 4.4, "naranja"), (3.4, 4.4, 4, "rosa")):
        o.L((x, 1, z), (x, h, z), .7, "verde"); flor(o, x, h + 1, z, m, 2.1)
    return o


@deco
def garden_arch():
    o = Obj()
    for x in (-11, 11):
        o.B(x, 0, 0, 2.4, 20, 4, "clara")
    for i in range(9):
        a = i * pi / 8
        o.E(11 * cos(a), 20 + 9 * sin(a), 0, 3, 3, 3.4, "hoja", tex="mota")
        if i % 2 == 0:
            flor(o, 11 * cos(a), 20 + 9 * sin(a), 3, ("rojo", "rosa", "blanco")[i // 2 % 3], 2)
    for x in (-11, 11):
        for y in (3, 8, 13, 17):
            o.E(x + (y % 2 - .5) * 2, y, 1.6, 2.4, mat="hoja", tex="mota")
        flor(o, x, 6, 4, "rosa", 1.8); flor(o, x, 14, 4, "rojo", 1.8)
    return o


@deco
def garden_gnome():
    o = Obj()
    for x in (-3, 3):
        o.E(x, 1.6, 2, 2.8, 1.9, 3.6, "oscura")
    o.C(0, 2, 0, 6.4, 9, "azul", r2=5).T(0, 6, 0, 5.7, 1, "oscura").B(0, 5, 5.6, 2.6, 2.4, 1.4, "oro")
    o.E(0, 13.6, 0, 5, mat="crema").E(0, 10.6, 3, 4.8, 5.4, 2.8, "blanco").E(0, 13.6, 5.4, 1.5, mat="rosa")
    o.C(0, 15.4, -.4, 6, 14, "rojo", r2=.6)
    return o.L((-5, 9, 1), (-7, 5, 3), 1.7, "azul").L((5, 9, 1), (7, 5, 3), 1.7, "azul").D(0, 15, 5, ["k...k"], k="2b1b35")


@deco
def mushroom():
    o = Obj(t=1.4)
    o.C(0, 0, 0, 3, 8, "crema", r2=2.2).E(5, 1.6, 2, 1.4, 2, 1.4, "crema").E(5, 4, 2, 2.8, 2, 2.8, "violeta")
    o.E(0, 9, 0, 7.6, 6, 7.6, "rojo").B(0, 0, 0, 20, 7.6, 20, "crema", quita=True)
    o.C(0, 0, 0, 3, 8, "crema", r2=2.2).E(5.4, 3.4, 3, 2.8, 2.2, 2.8, "violeta").C(5.4, 0, 3, 1.2, 3, "crema")
    for a, b in ((-.5, .5), (.6, .75), (.1, .1), (-1, .85), (1.1, .3)):
        o.E(7 * sin(a) * cos(b), 9 + 5.6 * sin(b), 7 * cos(a) * cos(b), 1.4, mat="blanco")
    return o


@deco
def pumpkin():
    o = Obj()
    for i in range(8):
        a = i * pi / 4 + .39
        o.E(5.6 * sin(a), 8.4, 5 * cos(a), 6.4, 8.2, 6, "naranja")
    o.C(0, 15, 0, 1.9, 5, "hoja", r2=1.4, rz=-12)
    return o.D(0, 8, 11, ["..y......y..", ".yyy....yyy.", ".yyyy..yyyy.", "............", "y..........y", "yyy.yyyy.yyy", ".yyyyyyyyyy.", "...yy..yy..."], y="ffe07a")


@deco
def fruit_bowl():
    o = Obj(t=1.35)
    o.C(0, 0, 0, 4, 2, "madera").C(0, 1.4, 0, 4.4, 5, "madera", r2=9)
    for x, z, m in ((-4.4, 0, "rojo"), (0, 2.4, "naranja"), (4.6, 0, "verde"), (-1.6, -3, "oro"), (2.4, -3, "rosa")):
        o.E(x, 8, z, 3, mat=m)
    return o.E(0, 11, -.6, 2.8, mat="rojo").L((0, 13, -.6), (.8, 15, -.6), .6, "oscura")


@deco
def teapot():
    o = Obj()
    o.C(0, 0, 0, 5, 1.6, "azul").E(0, 8, 0, 9, 7.6, 8.6, "azul").T(0, 8, 0, 8.7, .8, "oro").C(0, 14.4, 0, 4, 1.8, "azul", red=.8).E(0, 17.4, 0, 1.7, mat="oro")
    return o.L((7.6, 6.6, 0), (12, 10, 0), 2, "azul", 1.5).L((12, 10, 0), (14, 14.6, 0), 1.5, "azul", 1.2).T(-9.6, 9, 0, 4.2, 1.1, "oro", eje="z")


@deco
def mortar_pestle():
    o = Obj(t=1.4)
    o.C(0, 0, 0, 4.4, 2, "piedra", red=.7).C(0, 1.6, 0, 4.2, 8, "piedra", r2=7).C(0, 6, 0, 5.4, 6, "piedra", quita=True).C(0, 5, 0, 5.2, 2.6, "hoja", tex="mota")
    return o.L((1, 7, 0), (6.4, 16, -1), 1.3, "calida", 1.9)


@deco
def potion_jar():
    o = Obj(t=1.25)
    return o.E(0, 6, 0, 5.8, 6, 5.8, "verde", tex=lambda x, y, z: -1.1 * (np.sin(x * 1.4 + y) > .72)).C(0, 10.6, 0, 2, 5, "cristal").T(0, 15.4, 0, 2.2, .7, "cristal").C(0, 15.6, 0, 1.6, 2.6, "madera").D(0, 6, 6, ["bbb", "bkb", "bbb"], b="fbe8b8", k="bd3644")


@deco
def chess_set():
    o = Obj()
    o.B(0, 0, 0, 23, 3, 16, "madera").B(0, 3, 0, 20, .8, 14, "crema", tex=lambda x, y, z: -2.8 * (((np.floor((x + 50) / 2.5) + np.floor((z + 49) / 2.5)) % 2) < 1))
    for x, z, m, h in ((-7, -4, "blanco", 5), (-2, -5, "blanco", 7), (3, -4, "blanco", 4), (-5, 3, "hierro", 4), (1, 4, "hierro", 7), (6.4, 2, "hierro", 5), (7, -4, "blanco", 4)):
        o.C(x, 3.8, z, 1.5, h, m, r2=.8).E(x, 4.4 + h, z, 1.4, mat=m)
    return o


@deco
def skull():
    o = Obj()
    o.E(0, 9, 0, 7, 6.6, 7.4, "crema").B(0, 1, 2.6, 7.4, 5, 7, "crema", r=1.4)
    return o.D(0, 7.6, 7, ["kkk.kkk", "kck.kck", "kkk.kkk", "...k...", ".......", ".k.k.k."], k="2b1b35", c="9cecd0")


@deco
def skull_trophy():
    o = pared(1.3)
    o.E(0, 10, -1, 9, 10, 1.6, "madera").E(0, 12, 1.4, 5.6, 5, 4, "crema").C(0, 3, 2, 2.2, 6, "crema", r2=3.8)
    for k in (-1, 1):
        o.L((k * 4.6, 14, 1), (k * 10, 15.6, 1), 1.9, "calida", 1.4).L((k * 10, 15.6, 1), (k * 11.6, 21, 1), 1.4, "calida", .5)
    return o.D(0, 11, 5, ["kk...kk", "kk...kk", ".......", "..k.k.."], k="2b1b35")


@deco
def bell_service():
    o = Obj()
    return o.C(0, 0, 0, 7.4, 2, "madera", red=.7).C(0, 2, 0, 6.6, 1.4, "oro").E(0, 3.4, 0, 5.8, 5.4, 5.8, "oro").C(0, 8.4, 0, 1, 1.8, "oro").E(0, 10.6, 0, 1.4, mat="oro")


@deco
def witch_hat():
    o = Obj()
    o.C(0, 0, 0, 14.4, 2, "violeta", red=.9).C(0, 1.6, 0, 8.4, 9, "violeta", r2=5.4).C(.6, 10, 0, 5.4, 7, "violeta", r2=3, rz=-9)
    return o.L((1.6, 16.6, 0), (6.6, 21.4, 0), 2.8, "violeta", .9).C(0, 2.4, 0, 8.7, 3.4, "oro", r2=7.8).B(0, 2.6, 8.4, 4.6, 4, 1.4, "crema")


@deco
def pillow_pile():
    o = Obj()
    return o.B(-5, 0, 1, 12, 5, 10, "rojo", r=2.3).B(6, 0, 1, 11, 5, 10, "azul", r=2.3).B(0, 4.4, 0, 13, 5, 10, "oro", r=2.3, ry=9).E(0, 9.4, 0, .9, mat="crema")


@deco
def globe():
    o = Obj(cara=16)
    o.C(0, 0, 0, 7, 2.6, "madera", red=.8).C(0, 2, 0, 1.6, 4, "oro").T(0, 16.4, 0, 11, 1, "oro", eje="z")
    return o.E(0, 16.4, 0, 9.8, mat="azul", tex=lambda x, y, z: .4 + 0 * x).E(-3, 19, 7, 4, 3.4, 2.6, "verde").E(4, 13, 7, 3, 4, 2.6, "verde").E(-4.4, 11, 7, 2.4, 1.6, 1.6, "verde").E(0, 28.4, 0, 1.4, mat="oro")


@deco
def telescope():
    o = Obj()
    for x, z in ((-7, 4), (7, 4), (0, -6)):
        o.L((x, 0, z), (0, 12, 0), 1.2, "oscura")
    o.E(0, 12.4, 0, 2, mat="oro").L((-8, 10, 0), (2, 16, 0), 2.4, "oro", 2.8).L((2, 16, 0), (9, 20.2, 0), 3.4, "oro", 3.6)
    return o.L((8.4, 19.8, 0), (9.6, 20.6, 0), 4.2, "madera").L((-10, 8.8, 0), (-8, 10, 0), 1.6, "hierro").L((1, 15.4, 0), (2, 16, 0), 3.6, "madera")


@deco
def coat_rack():
    o = Obj()
    for i in range(3):
        a = i * 2.1 + .5
        o.L((5.6 * sin(a), .6, 4.6 * cos(a)), (0, 4, 0), 1.2, "madera")
    o.C(0, 3, 0, 1.4, 25, "madera").E(0, 28.6, 0, 1.8, mat="oro")
    o.L((-5.4, 26, 0), (0, 23, 0), 1, "madera").L((5.4, 26, 0), (0, 23, 0), 1, "madera")
    return o.B(-4.6, 9, 1, 5, 15, 4, "rojo", r=1.5, tex="tv").C(5, 23.4, 0, 4.4, 1.4, "violeta").C(5, 24.6, 0, 2.8, 5, "violeta", r2=.5)


@deco
def queue_rope():
    o = Obj()
    for x in (-11, 11):
        o.C(x, 0, 0, 4, 2, "oro", red=.7).C(x, 1.6, 0, 1.4, 15, "oro").E(x, 18.4, 0, 2.6, mat="oro")
    p = [(-10, 14.4, 1), (-6, 10.4, 1.4), (0, 8.6, 1.6), (6, 10.4, 1.4), (10, 14.4, 1)]
    for a, b in zip(p, p[1:]):
        o.L(a, b, 1.7, "rojo")
    return o


# ── jardín ───────────────────────────────────────────────────────────────

@deco
def bird_bath():
    o = Obj()
    o.C(0, 0, 0, 6.4, 2.4, "piedra", red=.8).C(0, 2, 0, 3.4, 12, "piedra", r2=2.6).C(0, 13, 0, 4, 4, "piedra", r2=10.4).C(0, 16, 0, 8.6, 3, "piedra", quita=True)
    o.C(0, 14.6, 0, 8.6, 1.6, "agua", tex=lambda x, y, z: .9 * (np.sin(np.hypot(x, z) * 1.5) > .7))
    return o.E(7.4, 19.4, 0, 2.6, 2.3, 2.3, "rojo").E(5.6, 21.6, .6, 1.8, mat="rojo").L((4.4, 21.4, 1), (3, 21, 1), .8, "oro", .4)


@deco
def birdfeeder():
    o = Obj()
    o.C(0, 0, 0, 4, 1.6, "tierra").B(0, 0, 0, 2.6, 16, 2.6, "oscura").B(0, 15, 0, 17, 2, 13, "madera")
    for x in (-6.6, 6.6):
        o.B(x, 17, 0, 1.6, 8, 1.6, "oscura")
    for k in (-1, 1):
        o.B(k * 5, 25, 0, 13, 2, 14, "rojo", rz=-k * 32)
    return o.E(-3, 17.4, 2, 3, 1, 2, "oro").E(2.6, 20, 2, 3, 2.6, 2.6, "azul").E(.6, 22, 3, 1.9, mat="azul").L((-.8, 21.8, 4), (-2, 21.4, 4.4), .7, "oro", .3)


@deco
def birdhouse():
    o = Obj()
    o.B(0, 0, 0, 2.6, 11, 2.6, "oscura").B(0, 10, 0, 13, 12, 10, "crema", tex="tv")
    for k in (-1, 1):
        o.B(k * 4.4, 22, 0, 13, 2.2, 14, "rojo", rz=-k * 40)
    return o.C(0, 17, 4.6, 3.4, 1.4, "madera", eje="z").C(0, 17, 5, 2.5, 1.6, "negro", eje="z").C(0, 12.6, 6.4, .8, 4, "madera", eje="z")


@deco
def fountain():
    o = Obj()
    o.C(0, 0, 0, 15, 6, "piedra", tex="ladrillo").C(0, 3, 0, 12.6, 6, "piedra", quita=True).C(0, 1, 0, 12.6, 3.4, "agua", tex=lambda x, y, z: .9 * (np.sin(np.hypot(x, z) * 1.3) > .75))
    o.T(0, 6, 0, 13.8, 1.2, "piedra").C(0, 3, 0, 2.6, 13, "piedra", r2=2).C(0, 13, 0, 2.4, 3.4, "piedra", r2=7.4).C(0, 16, 0, 6, 1, "agua")
    for i in range(6):
        a = i * pi / 3 + .5
        o.L((6.4 * cos(a), 15.6, 6.4 * sin(a)), (8.6 * cos(a), 5, 8.6 * sin(a)), .8, "agua")
    return o.C(0, 16, 0, 1.4, 5, "agua", r2=.8).E(0, 22, 0, 2.6, 2, 2.6, "agua")


@deco
def wishing_well():
    o = Obj()
    o.C(0, 0, 0, 11, 9, "piedra", tex="ladrillo").C(0, 5, 0, 8.4, 6, "piedra", quita=True).C(0, 3, 0, 8.4, 3, "agua").T(0, 9, 0, 9.8, 1.4, "piedra")
    for x in (-9.4, 9.4):
        o.B(x, 8, 0, 2, 15, 2.4, "madera")
    o.C(0, 20, 0, 1.1, 19, "madera", eje="x").L((0, 20, 0), (0, 14, 0), .5, "crema").C(0, 10.4, 0, 2.2, 4, "madera", r2=2.8)
    o.B(0, 22, 4.6, 27, 2, 11, "rojo", rx=34, tex="tv").B(0, 22, -4.6, 27, 2, 11, "rojo", rx=-34, tex="tv")
    return o


@deco
def garden_pond():
    o = Obj(sombra=False)
    o.C(0, 0, 0, 14.4, 1.6, "agua", tex=lambda x, y, z: .9 * (np.sin(x * .8 + np.sin(z)) > .8))
    for i in range(15):
        a = i * 2 * pi / 15
        o.E(15 * cos(a), 1.4, 12 * sin(a), 2.8 + .6 * sin(i * 2.7), 2, 2.3, "piedra")
    o.B(0, -4, 0, 60, 3.6, 60, "agua", quita=True)
    for x, z in ((-6, -3), (6, 3), (-2, 5)):
        o.C(x, 1.4, z, 3, .8, "verde", red=.3)
    return flor(o, -6, 3, -3, "rosa", 2).E(4, 1.8, -4, 3, .8, 1.3, "naranja")


@deco
def water_pool():
    o = Obj(sombra=False)
    o.C(0, 0, 0, 14, 4, "piedra", tex="ladrillo").C(0, 2, 0, 11.6, 4, "piedra", quita=True).C(0, .6, 0, 11.6, 2.6, "cristal", tex=lambda x, y, z: 1.1 * np.sin(np.hypot(x, z) * 1.2) - .8)
    return cristal(cristal(cristal(o, 0, 0, 16, 3), -4, 1, 10, 2.2, rz=16), 4, 1, 10, 2.2, rz=-16)


@deco
def stone_cairn():
    o = Obj(t=1.1)
    for y, w, h, m in ((3, 11, 3.6, "piedra"), (8.6, 8, 3.2, "calida"), (13.4, 5.6, 2.6, "piedra"), (17.4, 3.4, 2, "calida")):
        o.E((y % 3) - 1, y, 0, w, h, w * .8, m, tex="mota")
    return o.E(-6, 1.6, 5, 4, 1.4, 2, "hoja", tex="mota")


@deco
def fallen_log():
    o = Obj()
    o.C(0, 5, 0, 5, 28, "madera", eje="x", tex=lambda x, y, z: -1. * (azar((np.arctan2(z, x) * 5 + 30) / 2, (y + 40) / 6, 3) > .7))
    o.C(-14.4, 5, 0, 3.6, 1, "clara", eje="x").L((4, 8, 0), (7, 12, 0), 1.5, "madera")
    return o.E(-4, 9.6, 1, 5, 1.6, 3.4, "hoja", tex="mota").C(10, 9, 2, 1, 2.4, "crema").E(10, 11.6, 2, 2.2, 1.5, 2.2, "rojo")


@deco
def log_stump():
    o = Obj()
    for i in range(5):
        a = i * 1.26 + .3
        o.L((7 * sin(a), 2.4, 6 * cos(a)), (11 * sin(a), .8, 9.4 * cos(a)), 2, "madera", 1)
    o.C(0, 0, 0, 9.6, 9, "madera", r2=8.6, tex=lambda x, y, z: -1. * ((np.arctan2(z, x) * 9 + 60) % 4 < .9))
    return o.C(0, 8.6, 0, 7.8, .9, "clara", tex=lambda x, y, z: -1.1 * (np.hypot(x, z) % 2.6 < .9)).E(6.4, 5, 6, 2.6, 1.4, 1.4, "hoja")


@deco
def haybale():
    o = Obj()
    o.B(0, 0, 0, 23, 13, 13, "paja", r=1.6, tex="paja")
    for x in (-6, 6):
        o.B(x, -.1, 0, 1.5, 13.6, 13.8, "madera")
    return o.L((8, 13, 2), (12, 16, 2), .6, "paja").L((-10, 12.6, 3), (-13, 14, 4), .6, "paja")


@deco
def scarecrow():
    o = Obj()
    o.C(0, 0, 0, 1.4, 20, "madera").L((-12, 17, 0), (12, 17, 0), 1.2, "madera")
    o.C(0, 8, 0, 5.4, 11, "rojo", r2=4, tex="silla").L((-9, 17, 0), (0, 17, 0), 2.2, "rojo").L((9, 17, 0), (0, 17, 0), 2.2, "rojo")
    for x in (-11, 11):
        o.E(x, 16.6, 0, 2.2, 2.6, 1.6, "paja", tex="paja")
    o.E(0, 22, 0, 4.4, mat="crema").C(0, 25, 0, 8, 1.4, "paja", red=.6).C(0, 26, 0, 4.4, 5, "paja", r2=2.6)
    return o.C(0, 6.4, 0, 4.4, 3, "paja", tex="paja").D(0, 22, 4.4, ["k..k", "....", "kkkk"], k="52333f")


@deco
def wheelbarrow():
    o = Obj()
    o.C(-9, 4.6, 0, 4.8, 2.4, "hierro", eje="z").C(-9, 4.6, .4, 3, 2.6, "madera", eje="z").C(-9, 4.6, 1, 1.1, 3, "oro", eje="z")
    o.L((-9, 5, 3), (14, 11, 4), 1, "oscura").L((-9, 5, -3), (14, 11, -4), 1, "oscura").B(6, 0, 3, 1.8, 7, 1.8, "oscura")
    o.B(0, 7, 0, 17, 7, 12, "madera", tex="th").B(0, 11, 0, 14, 5, 9, "tierra", quita=True).B(0, 10, 0, 14, 3, 9, "tierra", tex="mota")
    for x, m in ((-4, "rosa"), (0, "oro"), (4, "violeta")):
        o.L((x, 13, 0), (x, 16, 0), .7, "hoja"); flor(o, x, 17, 0, m, 2)
    return o


@deco
def marble_pedestal():
    o = Obj()
    o.B(0, 0, 0, 16, 3, 12, "blanco").C(0, 3, 0, 5.2, 19, "blanco", tex=lambda x, y, z: -1.1 * (np.cos(np.arctan2(z, x) * 11) > .55))
    return o.C(0, 21, 0, 5.4, 2, "blanco", r2=7).B(0, 23, 0, 17, 3, 13, "blanco")


# ── recuerdos de los episodios (godot/scripts/data/episodios.gd) ─────────
@deco
def nabo_tallado():
    """El que trae Inés: un nabo con la cara de Tomás, en su peana."""
    o = Obj()
    o.C(0, 0, 0, 8.6, 2.6, "madera", red=.8).C(0, 2.6, 0, 6.4, 1.2, "oro")
    o.E(0, 11.6, 0, 8.2, 8, 7.6, "crema").E(0, 16.4, 0, 6.6, 3.4, 6, "violeta")
    for x, y, r in ((-4.6, 25, 1.5), (0, 28, 1.8), (4.8, 25.4, 1.5)):
        o.L((x * .3, 18, 0), (x, y, 0), 1, "verde", .8).E(x, y, 0, r + 1, r + 1.6, r, "hoja")
    return o.D(0, 12.8, 9, ["k...k", "k...k", ".....", "k...k", ".kkk."], k="70503f")


@deco
def pecera():
    """La que regala el estanque a quien ya conoce a medio vecindario."""
    o = Obj()
    o.C(0, 0, 0, 9, 2.4, "madera", red=.8).E(0, 11, 0, 11.4, 10, 9, "agua").C(0, 18, 0, 8, 2.4, "blanco", red=.6)
    o.E(0, 4.4, 1, 8, 2.2, 6.6, "paja").L((-5, 4, 6), (-6, 13, 6), 1, "hoja").L((-3.4, 4, 7), (-3, 10, 7), .9, "verde")
    o.E(-6.4, 15, 6, 1.3, 2.4, .8, "blanco")
    return o.D(2.4, 11, 9.4, ["o..ooo.", "oooookw", "oooooko", "o..ooo."], o="ee8434", k="2b1b35", w="ffffff")


@deco
def partitura():
    """La canción del emporio, en su atril."""
    o = Obj()
    o.C(0, 0, 0, 6, 1.8, "madera", red=.8).L((0, 1.4, 0), (0, 12, 0), 1.2, "madera")
    o.B(0, 11, 1.4, 21, 2, 4, "oro")
    for k in (-1, 1):
        o.B(k * 5.2, 12.6, 0, 10, 14, 1.4, "crema", rx=-12)
    return o.D(0, 20, 3, ["kkkk...kkkk", ".n.......n.", "kkkk...kkkk", "...n...n...", "kkkk...kkkk"], k="cdb08c", n="7440a8")


@deco
def farol_tejado():
    """El que Nyx dejaba encendido en el tejado."""
    o = Obj()
    o.C(0, 0, 0, 7.4, 2.4, "negro", red=.7).C(0, 2.4, 0, 5.2, 11, "fuego", red=.8)
    for x, z in ((-5.4, 3), (5.4, 3), (0, 6)):
        o.L((x, 2, z), (x, 14, z), .9, "caldero")
    o.C(0, 13.4, 0, 8, 5, "caldero", r2=2.4, red=.6).E(0, 19, 0, 1.6, mat="oro")
    return o.T(0, 23, 0, 3.4, .9, "oro", eje="z").D(0, 8, 8, ["..w..", ".www.", "..w.."], w="ffffff")


@deco
def tambor():
    """El de ensayar: cabe por la puerta."""
    o = Obj().C(0, 0, 0, 9, 14, "madera", r2=10, tex="tv").C(0, 0, 0, 9.8, 2, "rojo").C(0, 11.6, 0, 10.8, 2.6, "rojo").C(0, 14, 0, 9.6, .8, "crema")
    for i in range(5):
        a = i * pi / 4
        o.L((9.6 * cos(a), 2, 9.6 * sin(a)), (10.6 * cos(a + .3), 11.6, 10.6 * sin(a + .3)), .6, "crema")
    return o.L((-6, 15.6, 5), (8, 17, 1), .9, "clara").E(-6.6, 15.8, 5, 2.2, None, None, "blanco")


@deco
def yunque_ogro():
    """El de bolsillo, para un bolsillo de ogro."""
    o = Obj().C(0, 0, 0, 9, 7, "oscura", r2=8, tex="tv").B(0, 7, 0, 9, 4, 7, "hierro").B(0, 11, 0, 18, 6, 9, "hierro", r=1)
    o.C(12, 14, 0, 3, 8, "hierro", r2=.6, eje="x").B(-4, 17, 0, 6, 1.6, 4, "fuego", r=.6)
    return o.L((1, 18, 3), (11, 21, 6), .9, "clara").B(1, 17, 3, 5, 4, 4, "piedra", r=.6)


@deco
def taza_rey():
    """La de la sopa: sesenta años prestada."""
    o = Obj().B(0, 0, 0, 20, 5, 13, "violeta", r=2).C(0, 5, 0, 7, 11, "crema", r2=7.6, red=.8).C(0, 15.4, 0, 6.2, .8, "naranja")
    o.T(8.8, 10.5, 0, 3.2, 1.1, "crema", eje="z").D(-1, 9.6, 8, ["..v..", ".vvv.", "vvvvv", ".nnn.", ".nnn."], v="9d6dff", n="dba561")
    return o.D(0, 22, 0, ["w..", ".w.", "w..", ".w."], w="efeef4")


@deco
def farol_migas():
    """Hecho con lo que sobró del grande. Está un poco torcido."""
    o = Obj().C(0, 0, 0, 6.6, 2.4, "hierro", red=.7).C(0, 2.4, 0, 5, 11, "fuego", r2=6, red=.8, rz=5)
    for x in (-5.4, 5.4):
        o.L((x, 2, 3), (x * 1.1 - 1, 14, 3), .9, "oscura")
    o.C(-1, 13.4, 0, 7.6, 5, "hierro", r2=2, rz=7).T(-1.6, 20.6, 0, 2.4, .8, "oro", eje="z")
    return o.B(0, 2, 6, 6, 3, 1.6, "rojo", rz=-8).D(0, 8, 7, ["..w..", ".www.", "..w.."], w="ffffff")


@deco
def dibujo_migas():
    """La tienda, dibujada por Migas, en un marco de palos."""
    o = Obj()
    for k in (-1, 1):
        o.L((k * 6, 0, -3), (k * 4, 13, 0), 1.2, "madera")
    o.B(0, 8, 0, 23, 17, 1.6, "crema", rx=-8)
    for y in (8, 25):
        o.L((-13, y, .8), (13, y, .8), 1.3, "madera")
    for x in (-11.4, 11.4):
        o.L((x, 6.4, 1), (x, 26.6, 1), 1.3, "madera")
    return o.D(0, 17, 4, ["......v.......ss", "....vvvvv.....ss", "..vvvvvvvvv.....", ".vvvvvvvvvvv....", "...nnnnnnn...g.g", "...nynknyn...ggg", "...nnnknnn....g.", "...nnnknnn...ggg", "llllllllllllllll"],
               v="9d6dff", n="e8a868", y="fffbe8", k="753027", s="ff8933", g="4f7a4a", l="7fa84a")


# --- Los recuerdos de la historia de la maga -----------------------------------------
@deco
def sombrero_nina():
    """El de cuando tenía siete años, con el mordisco de la cabra, en su palo."""
    o = Obj()
    o.C(0, 0, 0, 7.6, 2.4, "madera", red=.8).C(0, 2.4, 0, 1.3, 7, "clara")
    o.C(0, 9, 0, 11, 1.8, "azul", red=.6).E(10.4, 10, 5, 3.6, 3, 3.6, quita=True).E(7, 10, 9, 2.6, 3, 2.6, quita=True)
    o.C(0, 10.4, 0, 6.8, 9, "azul", r2=3.4).C(1, 18.6, 0, 3.5, 6, "azul", r2=.8, rz=-24)
    return o.C(0, 11, 0, 7, 2.2, "oro").E(0, 12.2, 6.8, 1.5, None, None, "amatista")


@deco
def tarro_deseos():
    """Monedas con una muesca: una por mañana."""
    o = Obj()
    o.C(0, 0, 0, 9, 2.2, "madera", red=.8).C(0, 2.2, 0, 8.6, 14, "cristal", r2=8.4, red=1).C(0, 16, 0, 6.4, 2, "cristal").C(0, 18, 0, 7.4, 3, "clara")
    o.L((-7, 19.4, 4), (7, 19.4, 4), .8, "rojo").E(-5.4, 14, 7, 1, 2, .6, "blanco")
    return o.D(0, 7, 9, [".............", "...oo........", "..owwo...oo..", ".oo..ooowwo.k", "owwooowwok.oo", "okkoowkoookww", "ooowwokoowwoo", "kowwkooowwkok", "okookowokookk"],
               o="f6c964", w="fdf0b8", k="a5582c")


@deco
def campanilla():
    """La de la puerta, pegada entre dos. Suena ronca."""
    o = Obj()
    o.C(0, 0, 0, 9, 2.4, "madera", red=.8).L((-8, 2, 0), (-8, 24, 0), 1.3, "clara").L((-8, 24, 0), (3, 24, 0), 1.3, "clara").L((-8, 17, 0), (-2, 23.4, 0), .9, "clara")
    o.L((2, 23, 0), (2, 20, 0), .7, "rojo")
    o.C(2, 9, 0, 7.4, 2, "oro", red=.8).C(2, 10.6, 0, 6.4, 6, "oro", r2=4.2).E(2, 16.6, 0, 4.4, 3.4, 4.2, "oro").E(2, 8.2, 2, 2, None, None, "hierro")
    return o.D(2, 13, 7, ["..k..", ".k...", "..k..", "...k.", "..k.."], k="7a3a28")


@deco
def cuadro_villa():
    """Tres hojas del revés: la villa entera, con las ventanas encendidas."""
    o = Obj()
    for k in (-1, 1):
        o.L((k * 7, 0, -3), (k * 5, 14, 0), 1.2, "madera")
    o.B(0, 7, 0, 27, 19, 1.6, "oro", rx=-8).B(0, 8.6, 1, 23.6, 15.6, 1.2, "crema", rx=-8)
    return o.D(0, 16.4, 5, ["......|......|......", ".v....|..b...|...aa.", "vvv...|.bbb..|..aaaa", "nyn.r.|.nyn..|..nyyn", "...rrr|......|......", ".b.nyn|.ttt..|.v...r", "bbb...|ttttt.|vvv.rr", "nyn.v.|.ttt..|nyn.ny", "...vvv|......|......", "...nyn|......|......"],
               v="9d6dff", b="4fa4b8", r="d86a78", a="7440a8", n="b87f4b", y="ffb040", t="6dc2ca", **{"|": "c8a47c"})


@deco
def carta():
    """Empezada mil noventa y cinco veces. Acabada, una."""
    o = Obj()
    for k in (-1, 1):
        o.L((k * 5, 0, -3), (k * 4, 14, 0), 1.2, "madera")
    o.B(0, 6, 0, 20, 23, 1.6, "violeta", rx=-8).B(0, 7.4, 1, 16.6, 20, 1.2, "crema", rx=-8)
    return o.D(0, 17, 5, ["kkkkk.......", "............", "kkkkkkkkkkk.", "kkkkkkkkk...", "............", "kkkkkkkkkkk.", "kkkkkkkkkk..", "............", "kkkkkkk.....", "............", "......ppppp.", ".rr.........", "rrrr........", ".rr........."], k="8a6a5c", p="7440a8", r="bd3644")


@deco
def retrato():
    """Las dos, con el sombrero puesto."""
    o = Obj()
    for k in (-1, 1):
        o.L((k * 6, 0, -3), (k * 5, 14, 0), 1.2, "madera")
    o.B(0, 6, 0, 25, 24, 1.8, "oro", r=1, rx=-8).B(0, 8, 1, 21, 20, 1.2, "turquesa", rx=-8)
    return o.D(0, 19.6, 5, ["................", "...v............", "..vvv......u....", ".vvvvv....uuu...", ".vvvvv....uuu...", "vvvvvvv..uuuuu..", ".wsssw..uuuuuuu.", ".wkskw...hssshh.", ".wsssw...hkskhh.", "..sss....hssshh.", ".mmmmm....sss...", "wmmmmmm..ppppp..", "wvcccvv.ppcccpp.", "wvcccvv.ppcccpp.", ".vcccvv.ppcccpp."],
               v="8a50c8", u="56648f", w="efeef4", s="ffd0a0", k="2b1b35", h="8a4a3c", m="bd3c5c", p="56648f", c="f6f2f8")
