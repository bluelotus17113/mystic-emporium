"""Iconos del inventario cuyo dibujo no decía lo que son. 32x32, sin sombra."""
from math import cos, pi, sin

from decoracion import cristal, frasco
from motor import Obj

ICONOS = {}


def icono(f):
    ICONOS[f.__name__] = f
    return f


def O(cara=16):
    return Obj(sombra=False, cara=cara)


def esencia(m, m2, dibujo, /, **col):
    """Las cinco esencias son la misma ampolla con distinto espíritu dentro."""
    o = O(12).E(0, 9, 0, 8.6, 8.6, 6, m).C(0, 16, 0, 2.6, 4, m).C(0, 19.4, 0, 3.6, 1.6, "oro").C(0, 21, 0, 2.2, 3, "madera")
    o.C(0, -.6, 0, 5, 1.8, "oro", r2=4).E(-3.2, 12.6, 4.6, 1.5, 2, 1, m2)
    return o.D(.5, 8.6, 6, dibujo, **col)


@icono
def esencia_luz():
    return esencia("paja", "blanco", ["..w..", ".www.", "wwwww", ".www.", "..w.."], w="fffbe8")


@icono
def esencia_sombra():
    return esencia("caldero", "violeta", [".vvv.", "vv...", "v....", "vv...", ".vvv."], v="b48ae8")


@icono
def esencia_espiritual():
    return esencia("cristal", "blanco", [".www.", "wkwkw", "wwwww", "wwwww", "w.w.w"], w="fffbe8", k="2f7f9e")


@icono
def esencia_estabilizada():
    return esencia("azul", "blanco", ["wwwww", "w...w", "w.o.w", "w...w", "wwwww"], w="b8d8f6", o="f6c964")


@icono
def esencia_wyvern():
    return esencia("verde", "blanco", ["g...g", "gg.gg", "ggggg", ".g.g.", "..g.."], g="2f5753")


@icono
def cuarzo_purificado():
    o = O()
    cristal(o, 0, 0, 22, 4.6, "blanco"); cristal(o, -5.4, 1, 15, 3.4, "cristal", rz=18); cristal(o, 5.6, 1, 16, 3.4, "cristal", rz=-18)
    return o.C(0, -1, 0, 8, 2.6, "oro", r2=6.6).D(9, 22, 0, [".w.", "www", ".w."], w="fffbe8")


@icono
def cuerno_unicornio():
    o = O(5)
    for i in range(9):                                   # espiral de anillos que se afila
        t = i / 8
        o.E(-7.5 + 15 * t, 2 + 20 * t, 0, 4.4 - 3.5 * t, 3 - 1.7 * t, 4.2 - 3.4 * t, "crema" if i % 2 else "rosa", rz=-36)
    return o.E(-8, 1, 0, 5, 2.4, 4.6, "oro", rz=-36).D(8, 10, 0, [".w.", "www", ".w."], w="fffbe8")


@icono
def cuero_curtido():
    o = O(30).B(0, 0, 0, 20, 3, 14, "madera", r=1.4).B(0, 3, -.6, 18, 3, 12.6, "ladrillo", r=1.4).C(0, 8, -5, 3.4, 19, "madera", eje="x")
    o.C(9.6, 8, -5, 2, .8, "clara", eje="x")
    return o.B(3.6, -.2, 0, 1.8, 6.8, 15, "crema", r=.4)


@icono
def escama_dragon():
    """Una escama en abanico: nervios que nacen de la punta."""
    o = O(6)
    for i in range(-3, 4):
        o.L((i * .3, 0, 0), (i * 2.9, 17.4 - abs(i) * 1.5, 0), 1.2, "rojo" if i % 2 else "naranja", 2.7)
    return o.E(-3, 14, 2, 1.4, 2, 1, "fuego")


@icono
def escarcha_eterna():
    o = O(4)
    for i in range(6):
        a = i * pi / 3 + pi / 6
        o.L((0, 0, 0), (12 * cos(a), 12 * sin(a), 0), 1.5, "agua")
        for d in (-.5, .5):
            o.L((7 * cos(a), 7 * sin(a), 0), (11 * cos(a + d), 11 * sin(a + d), 0), 1.1, "cristal")
    return o.E(0, 0, 1, 3.4, mat="blanco")


def ovillo(m, m2):
    """Madeja retorcida y atada."""
    o = O(12)
    for i in range(6):
        x = -8 + i * 3.2
        o.E(x, 7 + 1.4 * sin(i * 2), 0, 2.9, 6.4, 4.4, m if i % 2 else m2, rz=-24)
    for x in (-10, 10):
        o.E(x, 7 + (x > 0) * 1, 0, 2.6, 3.2, 2.6, m)
    return o.C(0, 7, 0, 5.4, 3, "oro", eje="x").L((2, 2, 4), (6, -3, 5), 1, m2, .5)


@icono
def fibra_dragon():
    return ovillo("rojo", "naranja")


@icono
def filamento_estelar():
    return ovillo("oro", "crema").D(8, 17, 0, [".w.", "www", ".w."], w="fffbe8")


@icono
def fragmento_amatista():
    o = O()
    cristal(o, 0, 0, 21, 5, "amatista", rz=-8); cristal(o, -6, 2, 12, 3.2, "amatista", rz=24)
    return cristal(o, 6.6, 2, 11, 3, "amatista", rz=-28).E(0, 0, 1, 7, 2.4, 4, "violeta")


@icono
def fragmento_obsidiana():
    o = O(8)
    o.C(0, 0, 0, 7.6, 9, "negro", r2=8, rz=-10, red=.1).C(1.8, 8.6, 0, 8, 13, "negro", r2=.4, rz=-16, red=.1)
    return o.D(-1, 10, 8, ["...w", "..w.", ".ww.", ".w..", "w..."], w="a9b0d0").D(3.5, 6, 8, ["..v", ".v.", "v.."], v="7440a8")


@icono
def golem_arcilla():
    o = O(12)
    for s in (-1, 1):
        o.B(s * 3.4, 0, 0, 4.6, 5, 5, "ladrillo", r=1.4).E(s * 8.4, 7.4, .6, 3, 4, 3, "ladrillo").E(s * 6.8, 12, 0, 2.6, mat="ladrillo")
    o.B(0, 4, 0, 12, 9.6, 8, "ladrillo", r=2.4).B(0, 13, .6, 9.4, 7.6, 7.6, "ladrillo", r=2)
    return o.D(0, 17, 5, ["yy..yy", "yy..yy"], y="ffe07a").D(0, 9, 5, [".y.", "yyy", ".y."], y="f6c964")


@icono
def hueso_wyvern():
    o = O(4).L((-6, 4, 0), (6, 18, 0), 2.5, "crema")
    for x, y, a, b in ((-6, 4, -2.8, .6), (-6, 4, .8, -2.8), (6, 18, 2.8, -.6), (6, 18, -.8, 2.8)):
        o.E(x + a, y + b, 0, 3.1, mat="crema")
    return o.D(0, 11, 3, ["..k", ".k.", ".kk", "k.."], k="a8876c")


@icono
def invitacion_vip():
    o = O(6).B(0, 0, 0, 24, 16, 1.6, "crema", r=.5)
    o.L((-11, 15, 1.4), (0, 6.6, 1.6), .7, "clara").L((11, 15, 1.4), (0, 6.6, 1.6), .7, "clara")
    return o.C(0, 7, 2, 4.2, 1.6, "rojo", eje="z").D(0, 6.8, 3, [".o.", "ooo", "o.o"], o="fdf0b8")


def rollo(m, dibujo, /, **col):
    o = O(4).B(0, 2, 0, 17, 18, 1.4, m, r=.3)
    for y in (1.4, 20.6):
        o.C(0, y, .6, 2.2, 21, m, eje="x")
        for s in (-1, 1):
            o.C(s * 11.4, y, .6, 1.5, 2.4, "oro", eje="x")
    return o.D(0, 11, 1.4, dibujo, **col)


@icono
def mapa_constelaciones():
    return rollo("azul", ["w........w.", ".l......l..", "..l...yl...", "...lly.l...", "...w....l..", "....l...w..", ".....l.l...", "......w...."], w="fffbe8", l="9cc8f0", y="f6c964")


@icono
def mapa_tesoro():
    return rollo("crema", ["gg.........", "ggg....r.r.", ".g......r..", "......mr.r.", "...m.m.....", "..m........", "m.......aa.", ".......aaaa"], g="63ab3e", r="d8432f", m="8a5540", a="4b6cc0")


@icono
def pergamino_celeridad():
    return rollo("verde", ["....ww.....", "...wwww....", "www...w....", ".....ww....", "wwwwwww....", "..........."[:11], ".wwwwwww...", "......w...."], w="fffbe8")


@icono
def pergamino_teleport():
    return rollo("violeta", ["..wwwww..", ".w.....w.", "w..www..w", "w.w...w.w", "w.w.w.w.w", "w..ww...w", ".w.....w.", "..wwwww.."], w="e4ccff")


@icono
def oro_elfico():
    o = O(26)
    for x, y, z in ((-6.4, 0, 0), (6.4, 0, 0), (0, 5.4, 0)):
        o.B(x, y, z, 11.4, 5, 8, "oro", r=1.1)
    return o.D(0, 8, 5, [".gg", "ggg", "gg."], g="3b7d4f").D(9, 15, 0, [".w.", "www", ".w."], w="fffbe8")


@icono
def plata_pura():
    """Pepitas facetadas, blancas: el lingote es otra cosa."""
    o = O(24)
    for x, z, h, r, a in ((-7, 0, 9, 5, 12), (6.6, 1, 11, 5.6, -10), (0, -3, 16, 5.8, 3), (-.6, 6, 6, 4.4, -6)):
        o.C(x, 0, z, r, h * .6, "blanco", r2=r * 1.05, red=.2, rz=a).C(x - a * h * .008, h * .6, z, r * 1.05, h * .4, "blanco", r2=r * .5, red=.2, rz=a)
    return o.D(8, 18, 0, [".w.", "www", ".w."], w="ffffff")


@icono
def polvo_lunar():
    """Tarrito con luna: hermano de los demás polvos, pero reconocible."""
    o = O(14).C(0, 0, 0, 8, 13, "azul", r2=7.4, red=1.4).C(0, 13, 0, 5.8, 2, "blanco").C(0, 15, 0, 6.4, 3.4, "madera")
    return o.D(0, 6.4, 8, [".yyy.", "yy...", "y....", "yy...", ".yyy."], y="fdf0b8")


@icono
def trampa_magica():
    o = O(34).T(0, 1.6, 0, 11, 1.6, "hierro").C(0, 0, 0, 5, 2, "amatista")
    for i in range(10):
        a = i * 2 * pi / 10
        o.C(10.6 * cos(a), 1, 10.6 * sin(a), 1.7, 6, "hierro", r2=.2, red=.1)
    return o.D(0, 2, 0, [".w.", "www", ".w."], w="e4ccff")


@icono
def vale_gremio():
    o = O(6).B(0, 0, 0, 26, 14, 1.6, "turquesa", r=.6)
    for s in (-1, 1):
        o.C(s * 13, 7, 0, 2.6, 5, "turquesa", eje="z", quita=True)
    o.B(0, 1.6, .5, 17, 10.8, 1.4, "crema", r=.3)
    return o.D(0, 7, 2, ["..o..", ".ooo.", "ooooo", ".ooo.", ".o.o."], o="b8662e").D(-11, 7, 1.4, ["w", ".", "w", ".", "w"], w="a8ece0").D(11, 7, 1.4, ["w", ".", "w", ".", "w"], w="a8ece0")
