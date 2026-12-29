"""El resto del inventario, por familias. Mismas reglas que iconos.py: 32x32, sin sombra."""
from math import cos, pi, sin

from decoracion import cristal
from iconos import O, icono, rollo

CHISPA = [".w.", "www", ".w."]
LUNA = [".yyy.", "yy...", "y....", "yy...", ".yyy."]
ESTRELLA = ["..s..", "sssss", ".sss.", ".s.s."]
RAYO = ["..yy", ".yy.", "yyyy", ".yy.", "yy.."]
CRUZ = [".c.", "ccc", ".c."]
CALAVERA = [".www.", "wkwkw", "wwwww", ".w.w."]


def lote(**k):
    """Registra varios iconos que solo cambian en los datos."""
    for n, f in k.items():
        f.__name__ = n
        icono(f)


# ── frascos ──────────────────────────────────────────────────────────────

def botella(m, forma="bola", dibujo=None, tapon="madera", /, **col):
    """bola, recta, matraz o gota: la forma dice la familia y el líquido, cuál es."""
    o = O(12)
    if forma == "bola":
        o.E(0, 8.4, 0, 8.8, 8.4, 7, m); y, z = 15.4, 7
    elif forma == "recta":
        o.C(0, 0, 0, 6.6, 14, m, red=1.6).C(0, 13, 0, 6.2, 3, "blanco", r2=3, red=.6); y, z = 15.4, 6.6
    elif forma == "matraz":
        o.C(0, 0, 0, 9.4, 13.6, m, r2=3.2, red=1.4); y, z = 13, 7.6
    else:
        o.E(0, 6.4, 0, 7, 6.6, 6, m).C(0, 7.4, 0, 6.4, 10, m, r2=2.2); y, z = 16, 6.4
    o.C(0, y, 0, 2.8, 4.4, "blanco").C(0, y + 3.6, 0, 3.7, 1.5, "blanco").C(0, y + 5, 0, 2.5, 3.2, tapon)
    o.E(-3.6, 11.6 if forma != "matraz" else 6, z * .72, 1.3, 2.2, .8, "blanco")
    return o.D(1, 7 if forma != "matraz" else 5, z, dibujo, **col) if dibujo else o


def tarro(m, tapa="madera", dibujo=None, /, **col):
    o = O(16).C(0, 0, 0, 8.4, 13, m, red=1.6).C(0, 12.4, 0, 7, 2.4, "blanco").C(0, 14.4, 0, 8, 3.6, tapa, red=1)
    o.E(-5, 9, 6.4, 1.1, 2.4, .8, "blanco")
    return o.D(1, 6.4, 8, dibujo, **col) if dibujo else o


lote(
    pocion_curacion_menor=lambda: botella("rojo", "recta", CRUZ, c="fffbe8"),
    pocion_curacion_mayor=lambda: botella("rojo", "bola", ["..c..", "..c..", "ccccc", "..c..", "..c.."], "oro", c="fffbe8"),
    pocion_fuerza_menor=lambda: botella("naranja", "recta", [".f.", "fff", ".f."], f="fdf0b8"),
    pocion_fuerza=lambda: botella("naranja", "matraz", ["..f..", ".fff.", "fffff"], f="fdf0b8"),
    pocion_fuerza_mayor=lambda: botella("naranja", "bola", ["..f..", ".fff.", "ff.ff", "..f..", ".fff.", "ff.ff"], "oro", f="fdf0b8"),
    pocion_mana=lambda: botella("azul", "bola", ["..g..", ".ggg.", "ggggg", "ggggg", ".ggg."], g="b8d8f6"),
    pocion_velocidad=lambda: botella("turquesa", "matraz", ["f.f..", ".f.f.", "..f.f", ".f.f.", "f.f.."], f="fffbe8"),
    pocion_resistencia=lambda: botella("hierro", "recta", ["eeeee", "eeeee", "eeeee", ".eee.", "..e.."], e="a9b0d0"),
    pocion_invisibilidad=lambda: botella("blanco", "bola", [".ooo.", "o.k.o", ".ooo."], o="8f8aa8", k="2b1b35"),
    antidoto=lambda: botella("verde", "gota", ["h.h", "hhh", ".h.", ".h."], h="dcea86"),
    elixir_vida=lambda: botella("rosa", "gota", ["r.r", "rrr", ".r."], "oro", r="bd3644"),
    elixir_sombrio=lambda: botella("caldero", "gota", LUNA, "violeta", y="b48ae8"),
    tonico_abisal=lambda: botella("cristal", "matraz", [".ooo.", "o.k.o", ".ooo."], "azul", o="fffbe8", k="2b1b35"),
    extracto_umbrio=lambda: botella("violeta", "gota", ["v.v", ".v.", "v.v"], "negro", v="c4a0f0"),
    sangre_vampiro=lambda: botella("rojo", "matraz", ["wwwww", "w...w", "w...w"], "negro", w="fffbe8"),
    aceite_bestia=lambda: botella("paja", "recta", ["g.g.g", "g.g.g", ".g.g."], g="8a5c28"),
    agua_arcana=lambda: botella("agua", "gota", ["w...w", ".w.w.", "w.w.w"], w="fffbe8"),
    balsamo_lunar=lambda: tarro("azul", "oro", LUNA, y="fdf0b8"),
    pasta_mandragora=lambda: tarro("verde", "madera", ["g.g", "ggg", "g.g"], g="2f5753"),
    pigmento_runico=lambda: tarro("cristal", "oro", ["r.r", "rr.", "r.r", "r.r"], r="7240b8"),
)


def tintero(m, pluma, dibujo, /, **col):
    o = O(18).B(0, 0, 0, 16, 9, 13, m, r=2).C(0, 8.4, 0, 4, 3, "oro").C(0, 10.6, 0, 3, .8, "negro")
    o.L((1, 10, 0), (9, 25, 0), .7, "crema").E(7.4, 20.6, 0, 2.2, 5.6, 1, pluma, rz=-28)
    return o.D(0, 4.4, 7, dibujo, **col)


lote(tinta_arcana=lambda: tintero("violeta", "blanco", ["c.c", ".c.", "c.c"], c="e4ccff"),
     tinta_celestial=lambda: tintero("azul", "oro", CHISPA, w="fdf0b8"))


# ── polvos y sales ───────────────────────────────────────────────────────

def cuenco(m, arriba, brillo="fffbe8"):
    """Montoncito sobre un platillo, con chispas."""
    o = O(24).C(0, 0, 0, 5, 2, "oro").C(0, 1.6, 0, 7, 3.6, "madera", r2=11).C(0, 4.6, 0, 9.4, 7, m, r2=1.4, tex="mota").E(0, 11, 0, 2, 1.4, 2, arriba)
    return o.D(-7, 15, 0, ["w"], w=brillo).D(6, 17, 0, CHISPA, w=brillo).D(-1, 20, 0, ["w"], w=brillo)


def saco(m, dibujo, /, polvo="blanco", **col):
    o = O(14).E(0, 7, 0, 9.4, 7.4, 7.6, m).C(0, 11, 0, 6.4, 4.4, m, r2=3.6).T(0, 14.8, 0, 3.6, 1.1, "oro").C(0, 15.4, 0, 3.6, 3, m, r2=6)
    return o.E(0, 18.4, 0, 4.8, 2, 4.4, polvo).D(0, 7, 8, dibujo, **col)


lote(polvo_celestial=lambda: cuenco("blanco", "cristal"),
     polvo_constelaciones=lambda: cuenco("amatista", "oro", "f6c964"),
     polvo_espectro=lambda: cuenco("cristal", "blanco"),
     ceniza_estelar=lambda: cuenco("calida", "fuego", "ffb040"),
     sal_cristalizada=lambda: cuenco("blanco", "blanco", "b8d8f6"),
     polvo_estrella=lambda: saco("azul", ESTRELLA, polvo="oro", s="f6c964"),
     polvo_hueso=lambda: saco("ladrillo", CALAVERA, polvo="crema", w="fffbe8", k="4a1c34"))


@icono
def sal_abisal():
    o = O(28).B(1, 0, -2, 13, 13, 13, "turquesa", r=.3, ry=38).B(-9, 0, 5, 8, 8, 8, "cristal", r=.3, ry=20).B(8.6, 0, 7, 6.4, 6.4, 6.4, "cristal", r=.3, ry=55)
    return o.D(10, 17, 0, CHISPA, w="f5ffe8").D(-9, 12, 5, ["w"], w="ffffff")


# ── minerales, lingotes y gemas ──────────────────────────────────────────

def lingote(m, dibujo, /, **col):
    o = O(30)
    o.B(0, 0, 0, 24, 3, 12, m, r=1).B(0, 2.4, 0, 21, 3, 9.6, m, r=1).B(0, 4.8, 0, 18, 2.4, 7.4, m, r=.9)
    return o.D(0, 7.2, 0, dibujo, **col).D(10.6, 12, 0, CHISPA, w="ffffff")


def mena(roca, veta, brillo):
    o = O(20)
    for x, y, z, r in ((0, 7, 0, 8.4), (-6.6, 4, 1, 5.6), (6.6, 4.4, 1, 6), (0, 3, 5, 5)):
        o.E(x, y, z, r, r * .86, r * .8, roca, tex="mota")
    for x, y, z, r in ((-3, 10, 6, 2.6), (4, 6, 7, 2.4), (-7, 4, 6, 2.2), (2.4, 13.6, 2, 2.2), (0, 2.4, 9.4, 1.7)):
        o.B(x, y - r, z, r * 1.7, r * 1.7, r * 1.7, veta, r=.3, rz=30, ry=30)
    return o.D(7.6, 15, 0, CHISPA, w=brillo)


lote(lingote_hierro=lambda: lingote("hierro", ["k.k", ".k.", "k.k"], k="2f354f"),
     lingote_mithril=lambda: lingote("cristal", ["..k..", ".k.k.", "k.k.k"], k="2f7f9e"),
     lingote_oro=lambda: lingote("oro", [".k.", "kkk", ".k."], k="b8662e"),
     lingote_plata=lambda: lingote("blanco", [".kk", "k..", ".kk"], k="8f8aa8"),
     aleacion_estelar=lambda: lingote("azul", ESTRELLA, s="f6c964"),
     mena_hierro=lambda: mena("piedra", "naranja", "ffe0a0"),
     mithril_raw=lambda: mena("piedra", "cristal", "f5ffe8"))


def gema(m, w=8.4, h=22, dibujo=None, /, **col):
    """Bipirámide tallada."""
    o = O(8).C(0, 0, 0, .3, h * .56, m, r2=w, red=.1).C(0, h * .56, 0, w, h * .18, m, red=.1).C(0, h * .74, 0, w, h * .26, m, r2=w * .45, red=.1)
    return o.D(0, h * .54, w, dibujo, **col).D(w, h, 0, CHISPA, w="fffbe8") if dibujo else o.D(w, h, 0, CHISPA, w="fffbe8")


def racimo(m, base, puntas=None):
    o = O()
    cristal(o, 0, 0, 22, 5, m, rz=4); cristal(o, -6.4, 1, 15, 3.6, puntas or m, rz=22); cristal(o, 6.4, 1, 14, 3.4, puntas or m, rz=-24)
    return o.E(0, 0, 1, 8.4, 2.8, 5, base, tex="mota")


lote(cristal_abisal=lambda: gema("cristal", 7.6, 24, ["w..", ".w.", "..w"], w="f5ffe8"),
     piedra_abisal=lambda: gema("caldero", 9.6, 20, ["v...v", ".v.v.", "..v.."], v="9d6dff"),
     cristal_cuarzo=lambda: racimo("piedra", "calida", "blanco"))


@icono
def fragmento_celestial():
    o = O(8).L((-4, 0, 0), (1, 13, 0), 3.4, "azul", 5.4).L((1, 12, 0), (6, 25, 0), 5.2, "azul", .5).L((-7, 2, 1), (-6, 11, 1), 2.6, "agua", .5)
    return o.D(0, 11, 5, ["w....", "..y..", ".....", "y...w", "..w.."], w="fffbe8", y="f6c964")


@icono
def nucleo_obsidiana():
    o = O(14).E(0, 9, 0, 10, 9.4, 9, "negro")
    for x, y, z, a in ((-7, 14, 2, 30), (7.6, 12, 2, -34), (-7.6, 4, 3, 60), (6, 3, 4, -50), (0, 18, 0, 0)):
        o.B(x, y - 3, z, 6, 6, 6, "negro", r=.4, rz=a)
    return o.D(0, 9, 10, ["..r....", ".rr..r.", "..yrr..", ".ryyr..", "..yy.r.", ".r..rr.", "r......"], r="d8432f", y="ffb040")


@icono
def corazon_magmatico():
    o = O(8).E(-5, 14, 0, 6.6, 6.4, 6, "rojo").E(5, 14, 0, 6.6, 6.4, 6, "rojo").C(0, 0, 0, 1, 13, "rojo", r2=10.4, red=.8)
    return o.D(0, 11, 9, ["..y...y..", ".yy..yy..", "..yyyy...", "...yy.yy.", "..yyy....", "...yy....", "....y...."], y="ffb040").D(-6, 17, 6, ["ww", "w."], w="fffbe0")


@icono
def vidrio_obsidiana():
    """Trozo de luna de vidrio: una placa con las esquinas saltadas."""
    o = O(6).B(0, 0, 0, 20, 23, 2.4, "violeta", r=.2, rz=12)
    for x, y, a in ((13, 16, 28), (-14, -4, 34), (12, -7, 58), (-13, 19, 20)):
        o.B(x, y - 1, 0, 14, 14, 8, "amatista", r=.2, rz=a, quita=True)
    return o.D(-2, 13, 2, ["....ww", "...ww.", "..ww..", ".ww...", "ww...."], w="c4a0f0").D(3, 8, 2, ["..w", ".w.", "w.."], w="e4ccff")


@icono
def amalgama_arcana():
    o = O(12).E(-4, 6, 0, 7, 6.4, 6, "amatista").E(5, 7, 1, 6.4, 6, 6, "cristal").E(-.6, 13, 0, 6.4, 6, 5.6, "violeta")
    return o.D(0, 9, 7, ["w..", ".ww", "ww.", "..w"], w="fffbe8").D(8, 18, 0, CHISPA, w="e4ccff")


@icono
def rayo_cristalizado():
    o = racimo("cristal", "piedra", "agua")
    return o.D(0, 13, 6, ["...yy", "..yy.", ".yyyy", "..yy.", ".yy..", ".y..."], y="ffe07a")


def gota(m, dibujo, /, **col):
    return O(8).E(0, 7.4, 0, 8, 7.4, 6.6, m).C(0, 9.4, 0, 7.2, 14, m, r2=.4, red=.1).E(-3.4, 9.4, 5.4, 1.4, 2.4, .8, "blanco").D(2, 6, 7, dibujo, **col)


@icono
def savia_ancestral():
    """Ámbar con una hoja atrapada."""
    o = O(12).E(0, 9, 0, 9.6, 9, 7, "paja").E(-4, 13.6, 4.4, 2.2, 1.6, .8, "blanco").B(0, -.6, 0, 14, 3, 9, "madera", r=1.2)
    return o.D(1, 8, 7, ["...hh", ".hhhh", ".hhh.", "hh...", "h...."], h="3b7d4f")


lote(resina_encantada=lambda: gota("naranja", CHISPA, w="ffe07a"),
     lagrima_hada=lambda: gota("cristal", ["w.w", ".w.", "w.w"], w="ffffff"))


# ── plantas y bichos ─────────────────────────────────────────────────────

@icono
def hierba_lunar():
    o = O(12)
    for a, h in ((-52, 13), (-26, 18), (26, 18), (52, 13)):
        s = a * pi / 180
        o.L((0, 0, 0), (h * sin(s), h * cos(s), 0), 1.4, "hoja", 2.4)
    o.L((0, 0, 0), (0, 16, 1), 1, "bosque").E(0, 19.6, 1, 4.4, 5, 4, "cristal").C(0, 21, 1, 3.6, 5.4, "cristal", r2=.3)
    return o.D(0, 19, 5, LUNA, y="fffbe8")


@icono
def flor_sol():
    o = O(4).L((0, 0, -1), (0, 14, -1), 1.2, "hoja").E(-5, 3.4, -1, 4.4, 1.8, 1, "hoja", rz=-24).E(5, 2.4, -1, 4.4, 1.8, 1, "hoja", rz=24)
    for i in range(10):
        a = i * pi / 5
        o.L((4 * cos(a), 16 + 4 * sin(a), 0), (9.6 * cos(a), 16 + 9.6 * sin(a), 0), 2.2, "oro" if i % 2 else "naranja", .9)
    return o.C(0, 16, 1, 5, 2.4, "madera", eje="z", tex="mota").D(0, 16, 3, ["f.f", ".f.", "f.f"], f="ffb040")


@icono
def ortiga_sombria():
    o = O(12).L((0, 0, 0), (0, 21, 0), 1.2, "violeta")
    for y, l in ((4, 9), (10, 8), (16, 6)):
        for s in (-1, 1):
            o.L((0, y, 0), (s * l, y + 4, .4), 2.6, "caldero" if s > 0 else "violeta", .3)
    o.L((0, 19, 0), (0, 26, 0), 2.4, "violeta", .3)
    for x, y in ((-6, 8.6), (5, 14), (-3.6, 20), (6.4, 7)):
        o.D(x, y, 3, ["r"], r="f4a4ac")
    return o


@icono
def champinon_sangrante():
    o = O(20).C(0, 0, 0, 5, 10, "crema", r2=3.8, red=1).E(0, 12, 0, 11.4, 7.4, 10, "rojo").C(0, 2, 0, 13, 8, "crema", quita=True)
    o.C(0, 0, 0, 4.6, 11, "crema", r2=3.8, red=1)
    for x, y, z in ((-5, 16, 6), (4, 17.4, 4), (0, 13, 9.6), (8, 13, 5)):
        o.E(x, y, z, 1.7, mat="blanco")
    for x, y in ((-8, 6), (7.4, 5.4)):
        o.L((x, 10, 5), (x, y, 5), .9, "rojo", 1.6)
    return o


@icono
def raiz_mandragora():
    o = O(10).E(0, 9, 0, 6, 7.4, 5, "clara").L((-3, 4, 0), (-5, -2, 0), 2.6, "clara", .8).L((3, 4, 0), (5, -2, 0), 2.6, "clara", .8)
    o.L((-5, 10, 0), (-11, 14, 0), 2, "clara", .6).L((5, 10, 0), (11, 14, 0), 2, "clara", .6)
    for a in (-40, -14, 14, 40):
        s = a * pi / 180
        o.L((0, 15, 0), (12 * sin(s), 15 + 10 * cos(s), 0), 1, "hoja", 2.4)
    return o.D(0, 10, 5, ["kk.kk", ".....", ".kkk.", ".krk.", ".kkk."], k="52333f", r="bd3644")


@icono
def raiz_umbria():
    """Raíz pivotante, negra y con vetas que brillan."""
    o = O(10).L((0, 18, 0), (2, 8, 0), 5.4, "tierra", 3.6).L((2, 8, 0), (-1, -4, 0), 3.6, "tierra", .5)
    for a, b in (((2, 13, 1), (10, 7, 1)), ((-1, 14, 1), (-9, 9, 1)), ((1, 7, 1), (7, 0, 1)), ((0, 5, 1), (-6, 0, 1))):
        o.L(a, b, 1.6, "tierra", .4)
    for x in (-4, 0, 4):
        o.L((x * .5, 21, 0), (x * 1.5, 27, 0), 1.3, "violeta", .6)
    return o.D(1, 13, 6, [".v...", "..v.v", "...v.", "..v..", ".v...", "..v..", ".v..."], v="9d6dff")


@icono
def pluma_grifo():
    o = O(4)
    for i in range(9):                                       # barbas a los dos lados del raquis
        t = i / 8; x, y = -6 + 13 * t, 3 + 20 * t; l = 6.4 * (1 - abs(t - .42) * 1.1)
        o.L((x, y, 0), (x - l, y + l * .5, 0), 1.7, "naranja" if i % 3 else "madera", .8).L((x, y, 0), (x + l * .7, y - l * .35, 0), 1.7, "oro", .8)
    return o.L((-10, -3, 1), (8, 25, 1), .9, "crema", .5)


# ── tejidos y ropa ───────────────────────────────────────────────────────

@icono
def hilo_tela_magica():
    o = O(20).C(0, 0, 0, 8.6, 3, "madera").C(0, 17, 0, 8.6, 3, "madera").C(0, 3, 0, 6.6, 14, "amatista", tex="th")
    return o.L((6, 5, 3), (12, 1, 5), .8, "amatista").L((12, 1, 5), (10, -4, 6), .8, "amatista").D(8, 21, 0, CHISPA, w="e4ccff")


def capa(m, forro, cuello, broche):
    o = O(10).C(0, 0, 0, 11.6, 20, m, r2=4.6, red=1).B(0, -1, 7.6, 7, 18, 9, forro, r=.6)
    for x in (-8, -4.6, 4.6, 8):
        o.L((x, 0, 7), (x * .5, 17, 4), .9, m)
    for s in (-1, 1):
        o.L((s * 2, 18, 3), (s * 7, 23.6, 0), 2.6, cuello, .8)
    return o.E(0, 18, 5.4, 2, mat=broche)


lote(capa_sombria=lambda: capa("azul", "negro", "azul", "blanco"),
     capa_vampirica=lambda: capa("negro", "rojo", "rojo", "oro"))


@icono
def botas_velocidad():
    o = O(12)
    for x, z in ((3, -4), (-3, 3)):
        o.C(x, 5, z, 4.6, 12, "madera", r2=5).B(x - 3.4, 1.4, z, 13, 6, 8.4, "madera", r=2.4).B(x - 3.4, 0, z, 14, 1.8, 9, "oscura", r=.5).C(x, 15.6, z, 5.8, 2.6, "clara")
    for i in range(3):
        o.L((3, 9 + i * 2.6, 7), (12 - i * 1.6, 13 + i * 3.6, 6), 1.8, "blanco", .8)
    return o


def coraza(m, m2, dibujo, /, **col):
    """Peto: pecho marcado, cintura estrecha, hombreras y faldar de láminas."""
    o = O(8).C(0, 5, 0, 6.4, 14, m, r2=9, red=1.4).C(0, 17.4, 2, 4, 5, m, quita=True).T(0, 17.6, 0, 4.4, 1.2, m2)
    for s in (-1, 1):
        o.E(s * 4, 14, 5, 4.4, 4, 3.4, m).E(s * 10, 17, 0, 4.2, 3.4, 4.6, m2).E(s * 11, 14.4, 0, 3, 2, 3.8, m2)
        o.B(s * 5, -1, 3, 6, 6, 5, m2, r=1, rz=s * 14)
    o.B(0, -1.6, 4.4, 5.4, 6.4, 5, m, r=1).C(0, 4, 0, 7.4, 2.4, "oro")
    return o.D(0, 10, 9, dibujo, **col)


lote(armadura_celestial=lambda: coraza("blanco", "oro", ["..s..", ".sss.", "sssss", ".sss.", "..s.."], s="f6c964"),
     armadura_wyvern=lambda: coraza("verde", "bosque", ["g.g.g", ".g.g.", "g.g.g", ".g.g."], g="2f5753"))


@icono
def casco_runico():
    o = O(12).E(0, 10, 0, 10, 10.4, 9.4, "hierro").B(0, -4, 0, 24, 6, 22, "hierro", quita=True).C(0, 1, 0, 10.6, 3, "oro")
    o.B(0, 2, 9, 3, 12, 3, "oro", r=.6).B(0, 18, 0, 3, 3.6, 14, "oro", r=1)
    for s in (-1, 1):
        o.L((s * 9, 12, 0), (s * 14, 22, 0), 2.4, "crema", .4)
    return o.D(-5, 10, 8, ["c.", "cc", "c.", "c."], c="8cd6ff").D(5.4, 10, 8, ["c.c", ".c.", "c.c"], c="8cd6ff")


@icono
def brazalete_fuerza():
    o = O(24).C(0, 0, 0, 10.6, 11, "hierro", r2=11.4).C(0, 8, 0, 9, 6, "negro").T(0, .6, 0, 10.6, 1.3, "oro").T(0, 11, 0, 11.4, 1.3, "oro")
    o.E(0, 5.6, 10.6, 3.4, 3.4, 2, "rojo")
    for s in (-1, 1):
        o.C(s * 7.4, 5.6, 8.4, 1.5, 2, "oro", eje="z")
    return o


@icono
def anillo_sabiduria():
    o = O(8).T(0, 8, 0, 8, 1.9, "oro", eje="z").C(0, 14.6, 0, 3, 3.4, "oro", r2=5)
    o.C(0, 17.6, 0, 5, 2.6, "agua", red=.2).C(0, 20, 0, 5, 2.6, "agua", r2=2.8, red=.2)
    return o.D(7.4, 23, 0, CHISPA, w="fffbe8")


def amuleto(m, marco, dibujo, /, **col):
    o = O(4)
    for s in (-1, 1):
        o.L((s * 1.4, 17, 0), (s * 6.4, 27, 0), .9, "oro")
    o.L((-6.4, 27, 0), (6.4, 27, 0), .9, "oro")
    o.C(0, 8.4, 0, 9, 3, marco, eje="z").E(0, 8.4, 1.6, 6.8, 6.8, 3, m).E(0, 17.4, 0, 2, mat=marco)
    return o.D(0, 8.4, 5, dibujo, **col)


lote(amuleto_constelacion=lambda: amuleto("azul", "oro", ["w...y", ".l.l.", "..w..", ".l...", "y...."], w="fffbe8", y="f6c964", l="6f9ce2"),
     amuleto_fenix=lambda: amuleto("rojo", "oro", ["y...y", "yy.yy", ".yyy.", "..y..", ".y.y."], y="ffe07a"),
     amuleto_proteccion=lambda: amuleto("hoja", "hierro", ["eeeee", "eeeee", ".eee.", "..e.."], e="fffbe8"))


@icono
def talisman_suerte():
    """Trébol de cuatro hojas en un aro."""
    o = O(4).T(0, 10, -1, 10.4, 1.4, "oro", eje="z").T(0, 22.4, 0, 2, .9, "oro", eje="z")
    for i in range(4):
        a = i * pi / 2 + pi / 4
        o.E(4.4 * cos(a), 10.6 + 4.4 * sin(a), 0, 4, 4, 2, "hoja")
    return o.L((0, 9, 1), (3, 2, 1), .9, "bosque").D(0, 10.6, 3, ["c.c", ".c.", "c.c"], c="c4e47c")


def corona(m, joya, punta):
    o = O(16).C(0, 0, 0, 10, 6, m, r2=10.8).C(0, 2.4, 0, 9, 6, "negro").T(0, .6, 0, 10.2, 1.1, punta)
    for i in range(8):
        a = i * pi / 4 + pi / 2
        x, z = 10.4 * cos(a), 10.4 * sin(a)
        o.C(x, 5, z, 3, 7 + 3 * (i == 0), m, r2=.5, red=.2).E(x, 12.4 + 3 * (i == 0), z, 1.5, mat=punta)
    return o.E(0, 4.6, 10.4, 2.4, 2.8, 1.6, joya)


lote(corona_runica=lambda: corona("oro", "amatista", "rojo"),
     corona_escarcha=lambda: corona("agua", "blanco", "blanco"))


# ── armas ────────────────────────────────────────────────────────────────

def espada(hoja, guarda, pomo, largo=1., r=2.3, brillo=None):
    """En diagonal, como todas: empuñadura abajo a la izquierda."""
    p = lambda t, n=0: (-10 + 20 * t - n * .72, 24 * t + n * .6, 0)
    o = O(4).L(p(.02), p(.22), 1.3, "madera").E(*p(0), 2.1, mat=pomo).L(p(.25, -5.4), p(.25, 5.4), 1.5, guarda)
    o.L(p(.28), p(.28 + .5 * largo), r, hoja).L(p(.27 + .5 * largo), p(.28 + .74 * largo), r, hoja, .3)
    for i in range(int(5 * largo)):
        o.D(*p(.38 + i * .1)[:2], 3, ["w"], w=brillo or "fffbe8")
    return o


lote(espada_encantada=lambda: espada("cristal", "oro", "rojo", r=2.6),
     espada_astral=lambda: espada("azul", "blanco", "amatista", r=2.9, brillo="f6c964"),
     daga_encantada=lambda: espada("amatista", "oro", "oro", .62, 2.7))


@icono
def lanza_elfica():
    o = O(4).L((-12, -2, 0), (6, 19, 0), 1.2, "clara").L((4, 17, 0), (8, 21.4, 0), 1.4, "blanco", 3.2).L((8, 21.4, 0), (13, 27.4, 0), 3.2, "blanco", .3)
    return o.E(4, 16.6, 0, 1.9, mat="oro").E(1.6, 17.6, 1, 3.6, 1.4, 1, "hoja", rz=20).E(6, 13, 1, 1.4, 3.6, 1, "hoja", rz=20)


@icono
def arco_cazador():
    o = O(4); q = [(9 * cos(a) - 2, 12 + 13 * sin(a), 0) for a in (-1.35 + i * .27 for i in range(11))]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        o.L(a, b, 1.6 if 2 < i < 7 else 1.2, "madera" if i not in (4, 5) else "rojo")
    o.L(q[0], q[-1], .5, "blanco").L((-9, 12, 1), (12, 12, 1), .8, "clara").L((11, 12, 1), (15, 12, 1), 2, "hierro", .3)
    for s in (-1, 1):
        o.L((-6, 12, 1), (-9.4, 12 + s * 2.6, 1), .9, "rojo")
    return o


@icono
def martillo_obsidiana():
    o = O(8).L((-8, -2, 0), (4, 15, 0), 1.7, "madera").B(5, 11, 0, 19, 10, 9, "negro", r=.8, rz=-35)
    for d in (-6.6, 6.6):
        o.B(5 + d * .82, 10.6 - d * .57, 0, 2, 11, 10, "oro", r=.4, rz=-35)
    return o.D(5, 16, 6, ["v.v", ".v.", "v.v"], v="9d6dff").E(-8, -2, 0, 2.2, mat="oro")


def baston(cabeza, palo="madera"):
    o = O(6).L((-10, -3, 0), (4, 15, 0), 1.4, palo).E(-10, -3, 0, 1.7, mat="oro")
    return cabeza(o)


def _garra(o, m, m2):
    for a in (-.9, .1, 1.1, 2.1):
        o.L((4, 15, 0), (7 + 6 * cos(a + .3), 19 + 6 * sin(a + .3), 0), 1.3, m2, .5)
    return o.E(7, 19, 1, 4.6, mat=m).D(5.4, 20.6, 5, ["w"], w="fffbe8")


def _espiral(o):
    q = [(6 + (2 + i * .52) * cos(i * .7 - 2.2), 18.6 + (2 + i * .52) * sin(i * .7 - 2.2), 0) for i in range(10)]
    for a, b in zip(q, q[1:]):
        o.L(a, b, 1.4, "clara")
    return o.E(6, 18.6, 1, 2.4, mat="cristal").D(13, 24, 0, CHISPA, w="f5ffe8")


def _aspas(o):
    for a in range(4):
        b = a * pi / 2 + .9
        o.L((7, 19, 0), (7 + 7.6 * cos(b), 19 + 7.6 * sin(b), 0), 2, "oro", .4)
    return o.T(7, 19, 0, 5, 1, "oro", eje="z").E(7, 19, 1.4, 3.6, mat="amatista")


def _tormenta(o):
    o.E(5, 19, 0, 4.6, 3.6, 3.6, "piedra").E(9.6, 20.4, 0, 4, 3.4, 3.4, "piedra").E(7, 22, 0, 3.6, 3, 3, "blanco")
    return o.D(9, 14.4, 5, RAYO, y="ffe07a")


lote(baston_arcano=lambda: baston(lambda o: _garra(o, "amatista", "madera")),
     baston_espiritual=lambda: baston(_espiral, "clara"),
     cetro_arcano=lambda: baston(_aspas, "oro"),
     cetro_tormenta=lambda: baston(_tormenta, "hierro"))


def escudo(m, borde, dibujo, /, **col):
    o = O(4)
    for k, mat, z in ((1.18, borde, -4), (1.04, m, 0)):
        o.C(0, 12 - 12 * k, z, .8, 12 * k, mat, r2=9.4 * k, red=.3).C(0, 12, z, 9.4 * k, 8.6 * k, mat, red=.3)
    return o.D(0, 12.4, 9, dibujo, **col)


lote(escudo_bendecido=lambda: escudo("blanco", "oro", ["...o...", "...o...", ".ooooo.", "...o...", "...o...", "...o...", "...o..."], o="e29a40"),
     escudo_dragon=lambda: escudo("rojo", "hierro", ["y.....y", "yy...yy", ".yyyyy.", ".ykyky.", "..yyy..", "..yyy..", "...y..."], y="ffb040", k="4a1c34"))


# ── artefactos ───────────────────────────────────────────────────────────

def orbe(m, pie, dibujo, /, **col):
    o = O(12).C(0, 0, 0, 7.4, 2.6, pie, r2=6.4).C(0, 2.4, 0, 4, 3, pie, r2=6).E(0, 13, 0, 9.4, mat=m).E(-4, 17, 6.4, 1.8, 1.4, .8, "blanco")
    return o.D(.6, 12.4, 9.4, dibujo, **col)


lote(orbe_astral=lambda: orbe("azul", "oro", [".www...w", "w...w...", "w.yy..w.", ".wyyw.w.", ".w..w...", "w.www..w"], w="b8d8f6", y="fdf0b8"),
     orbe_fusion=lambda: orbe("naranja", "hierro", ["..rrr..", ".r...b.", "r.ww..b", "r.ww..b", ".r...b.", "..bbb.."], r="d8432f", b="4b6cc0", w="fffbe0"))


def estrella(m, dibujo=None, /, **col):
    o = O(4)
    for i in range(5):
        a = pi / 2 + i * 2 * pi / 5
        o.L((0, 0, 0), (12.6 * cos(a), 12.6 * sin(a), 0), 5, m, 1.1)
    return o.D(0, 0, 5, dibujo, **col) if dibujo else o


@icono
def estrella_emporio():
    o = estrella("oro")
    for i in range(5):
        a = pi / 2 + i * 2 * pi / 5
        o.E(7.6 * cos(a), 7.6 * sin(a), 2.8, 1.5, mat=("rojo", "agua", "hoja", "naranja", "rosa")[i])
    return o.E(0, 0, 4, 3.2, mat="amatista").D(-1, 1, 7.6, ["w"], w="fffbe8")


lote(cristal_reputacion=lambda: estrella("amatista", CHISPA, w="fffbe8"))


@icono
def arcane_coin():
    o = O(6).C(0, 0, 0, 11.6, 3, "oro", eje="z").T(0, 0, 1.6, 10.4, 1.1, "oro", eje="z").C(0, 0, .6, 8.4, 2.4, "naranja", eje="z")
    return o.D(0, 0, 2, ["...v...", "..vvv..", ".vvwvv.", "vvwwwvv", ".vvwvv.", "..vvv..", "...v..."], v="7240b8", w="e4ccff")


@icono
def token_evento():
    o = O(6).L((-5, 2, -1), (-8, -9, -1), 2.6, "rojo").L((5, 2, -1), (8, -9, -1), 2.6, "rojo")
    for i in range(12):
        a = i * pi / 6
        o.E(9 * cos(a), 6 + 9 * sin(a), 0, 2.6, 2.6, 1.6, "azul")
    return o.C(0, 6, 1, 7.6, 2.4, "oro", eje="z").D(0, 6, 3, ESTRELLA, s="b8662e")


@icono
def brujula_magica():
    o = O(8).C(0, 0, 0, 11, 3, "oro", eje="z").C(0, 0, 1, 8.8, 2.4, "azul", eje="z").T(0, 12.8, 0, 2, .9, "oro", eje="z")
    o.L((0, 0, 3), (4.6, 6, 3), 1.7, "rojo", .3).L((0, 0, 3), (-4.6, -6, 3), 1.7, "blanco", .3).E(0, 0, 3.6, 1.2, mat="oro")
    return o.D(0, 7.4, 3, ["w"], w="fffbe8").D(0, -7.4, 3, ["w"], w="fffbe8").D(-7.4, 0, 3, ["w"], w="fffbe8").D(7.4, 0, 3, ["w"], w="fffbe8")


@icono
def reloj_celestial():
    o = O(8).C(0, 0, 0, 11, 3, "oro", eje="z").C(0, 0, 1, 8.8, 2.4, "crema", eje="z", tex=lambda x, y, z: 0 * x + 1).C(0, 11, 0, 2, 3.4, "oro").T(0, 16, 0, 2, .8, "oro", eje="z")
    o.D(-3.4, 2.4, 3, LUNA, y="4b6cc0").D(4, 3, 3, [".s.", "sss", ".s."], s="e29a40")
    return o.L((0, 0, 3), (0, -5.4, 3), .8, "azul").L((0, 0, 3), (4.4, -2, 3), .8, "rojo")


@icono
def reloj_arena_tiempo():
    o = O(12)
    for y in (0, 21):
        o.C(0, y, 0, 8.6, 2.6, "madera").C(0, y + (2 if y == 0 else -.6), 0, 7.4, 1, "oro")
    for s in (-1, 1):
        o.L((s * 7.2, 2, 0), (s * 7.2, 21, 0), 1, "oro")
    o.C(0, 3, 0, 6, 9, "blanco", r2=1.2).C(0, 11.6, 0, 1.2, 9, "blanco", r2=6)
    return o.C(0, 2.8, 1, 5.6, 5, "naranja", r2=1).C(0, 13.4, 1, 1, 5, "naranja", r2=4.4).D(0, 11, 4, ["n", "n", "n"], n="ee8434")


@icono
def linterna_eterna():
    o = O(12).C(0, 0, 0, 7.6, 2.6, "hierro").C(0, 2.4, 0, 6, 11, "fuego").C(0, 13, 0, 7.6, 2, "hierro").C(0, 14.8, 0, 6.8, 4.4, "hierro", r2=2)
    for i in range(6):
        a = i * pi / 3 + pi / 6
        o.L((6.4 * cos(a), 2, 6.4 * sin(a)), (6.4 * cos(a), 14, 6.4 * sin(a)), .8, "hierro")
    return o.T(0, 21.4, 0, 3, .9, "oro", eje="z").D(0, 7.6, 7, [".w.", ".w.", "www", "www", ".w."], w="fffbe0")


@icono
def llave_maestra():
    p = lambda t, n=0: (-9 + 19 * t + n * .7, 2 + 19 * t - n * .7, 0)
    o = O(4)
    for i in range(3):
        a = pi / 4 + pi + (i - 1) * 1.5
        o.T(p(0)[0] + 3.6 * cos(a), p(0)[1] + 3.6 * sin(a), 0, 2.8, 1.2, "oro", eje="z")
    o.L(p(.06), p(1), 1.5, "oro").L(p(.94), p(.94, 5), 1.4, "oro").L(p(.74), p(.74, 4), 1.4, "oro")
    return o.E(*p(.06)[:2], 1.4, 2.3, mat="amatista")


@icono
def bomba_humo():
    o = O(14).E(0, 8.4, 0, 9, mat="negro").C(0, 16, 0, 3.4, 2.6, "hierro").L((0, 18, 0), (4, 23, 0), .9, "clara")
    o.E(8, 24, -2, 3.4, 2.8, 2.6, "piedra").E(11.4, 21, -2, 2.4, 2, 2, "piedra").E(4.4, 23.6, 0, 1.5, mat="fuego").E(-4, 12, 6.6, 1.8, 1.4, .8, "blanco")
    return o.D(1, 7, 9, CALAVERA, w="d6d3e2", k="17151d")


@icono
def circulo_invocacion():
    o = O(62).C(0, 0, 0, 12.6, 1.4, "caldero").T(0, 1.4, 0, 11.4, 1, "amatista").T(0, 1.4, 0, 6.4, .8, "amatista")
    q = [(11 * cos(pi / 2 + i * 4 * pi / 5), 1.6, 11 * sin(pi / 2 + i * 4 * pi / 5)) for i in range(6)]
    for a, b in zip(q, q[1:]):
        o.L(a, b, .6, "violeta")
    for x, _, z in q[:5]:
        o.C(x, 1, z, 1.4, 3, "crema").E(x, 5.4, z, 1.1, 1.6, 1.1, "fuego")
    return o.E(0, 2.4, 0, 2.4, 1.6, 2.4, "cristal")


@icono
def incienso_espiritual():
    o = O(18).C(0, 0, 0, 7.4, 5, "violeta", r2=9, red=1).C(0, 4.4, 0, 8, 1.4, "oro").C(0, 5, 0, 7, 1.2, "piedra")
    for x, h in ((-3, 11), (0, 14), (3, 11)):
        o.L((x * .5, 5, 0), (x * 1.3, 5 + h, 0), .8, "madera").E(x * 1.3, 5.4 + h, 0, 1.2, mat="fuego")
    return o.D(0, 24, 0, ["..w...", ".w..w.", "..w..w", "...w.w", "..w.w."], w="d6d3e2")


# ── libros, tablas y pergaminos ──────────────────────────────────────────

def libro(m, dibujo, /, **col):
    o = O(12).B(0, 0, 0, 18, 23, 3, m, r=.8).B(.8, .9, -2.6, 16.4, 21.2, 4, "crema", r=.3, tex="tz").B(0, 0, -5, 18, 23, 2, m, r=.8).B(-8, 0, -2, 2.6, 23, 7, m, r=1)
    for x, y in ((7.6, 1.4), (7.6, 21.6), (-5, 1.4), (-5, 21.6)):
        o.B(x, y - 1.4, 1, 2.8, 2.8, 1.8, "oro", r=.4)
    o.B(9, 9.6, -2, 2, 4, 7, "oro", r=.4)
    return o.D(1, 11.6, 2, dibujo, **col)


lote(libro_hechizos=lambda: libro("rojo", ["..oo..", ".o..o.", "o.oo.o", "o.oo.o", ".o..o.", "..oo.."], o="f6c964"),
     tomo_astral=lambda: libro("azul", ["w....y.", ".l..l..", "..yl...", "..l....", ".l..w..", "w....l.", "......w"], w="fffbe8", y="f6c964", l="6f9ce2"),
     pergamino_blanco=lambda: rollo("crema", ["lllllll", ".......", "lllll..", ".......", "llllll."], l="cdb08c"),
     pergamino_fuego=lambda: rollo("rojo", ["...y....", "..yy.y..", "..yyyy..", ".yywyyy.", ".ywwwyy.", ".ywwwwy.", "..yyyy.."], y="ffb040", w="fffbe0"),
     pergamino_hielo=lambda: rollo("agua", ["...w...", ".w.w.w.", "..www..", "wwwwwww", "..www..", ".w.w.w.", "...w..."], w="3b4a8c"),
     pergamino_rayo=lambda: rollo("caldero", ["....yy.", "...yy..", "..yy...", ".yyyyy.", "...yy..", "..yy...", ".yy...."], y="ffe07a"))


@icono
def madera_arcana():
    o = O(14)
    for x, y in ((-6.2, 5.6), (6.2, 5.6), (0, 16)):
        o.C(x, y, -4, 5.9, 18, "oscura", eje="z").C(x, y, 5.4, 4.8, 1, "clara", eje="z")
        o.D(x, y, 6, [".vvv.", "v...v", "v.v.v", "v...v", ".vvv."], v="9668d0")
    return o


@icono
def tabla_encantada():
    o = O(8).B(0, 0, 0, 22, 22, 3, "madera", r=1, tex="veta")
    for y in (2, 17.6):
        o.B(0, y, .4, 23.4, 2.6, 3.4, "oro", r=.5)
    return o.D(0, 11, 2, ["..c.c..", ".c.c.c.", "c..c..c", ".ccccc.", "...c...", "..c.c.."], c="9cecd0")
