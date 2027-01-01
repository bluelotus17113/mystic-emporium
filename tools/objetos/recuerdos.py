#!/usr/bin/env python3
"""Lo que deja cada cliente al acabar su episodio (godot/scripts/data/episodios).

    python3 tools/objetos/recuerdos.py      # fichas y escenas de Godot (no pisa las que haya)
    python3 tools/objetos/generar.py …      # los dibujos, como cualquier otra decoración
"""
import pathlib
from math import cos, pi, sin

from decoracion import DECO, deco, flor, mata
from estaciones import llama
from motor import Obj

# nombre: (lo que pone, lo que se cuenta, [ancho, alto, fila de los pies, cuerpo ancho, cuerpo alto])
R = {
    "vaina": ("La Vaina Cara", "De Iker. Costó más que la espada, y la espada lo sabe.", [24, 30, 27, 18, 26]),
    "arena_decimo": ("Arena del Décimo Desierto", "De Brunilda. Con migas: merendaron en la primera duna.", [22, 30, 27, 17, 26]),
    "caja_azul": ("La Caja Azul", "De Zoraida. Está vacía, y nunca había valido tanto.", [28, 28, 25, 24, 22]),
    "pila_libros": ("Toma Uno, Trae Otro", "De Don Anselmo. Cada mañana hay un libro distinto encima.", [26, 30, 27, 21, 26]),
    "pizarra_lucio": ("La Pregunta 41", "De Lucio. La borra y la escribe otra vez, por si cambia.", [30, 32, 29, 25, 29]),
    "salero": ("El Salero de Paprika", "Es sal. Lo ha comprobado tres veces, y una más la reina.", [22, 28, 25, 16, 24]),
    "maletin": ("El Maletín de Galeno", "Ya no viaja. Dentro hay pañuelos y un sombrero malo.", [30, 28, 25, 26, 22]),
    "sillita_plaza": ("La Silla de la Plaza", "De Sir Alarico, en pequeño. La grande está ocupada.", [26, 32, 29, 18, 29]),
    "diploma": ("Diploma con Quemadura", "De Merlín Jr. Se le acercó la vela. Le tiene cariño.", [32, 30, 27, 27, 26]),
    "maceta_salvia": ("El Primer Jardín", "De Salvia. Los jardines grandes empiezan así.", [26, 32, 29, 21, 29]),
    "campana_mano": ("La Campana de la Cosecha", "De Prudencio. Dentro cabe un nido, pero pequeño.", [24, 30, 27, 19, 26]),
    "monedero": ("El Último Monedero", "De Dedos. Este sí es el tuyo.", [26, 26, 23, 21, 21]),
    "caracola": ("La Caracola de Malamar", "Se oye el mar y, al fondo, a una gaviota que protesta.", [28, 26, 23, 23, 21]),
    "flauta": ("La Flauta de Faelar", "Se sabe una canción de doscientos años, con retoques.", [28, 28, 25, 24, 23]),
    "martillo_abuelo": ("El Martillo del Abuelo", "De Yunque. Si se le escucha de cerca, tararea.", [26, 32, 29, 20, 28]),
    "cesto_lana": ("El Cesto de Grumo", "Lana para cuarenta bufandas más. O para un cuello de ogro.", [28, 28, 25, 24, 24]),
    "bote_cucharas": ("Ciento Diez Cucharas", "De Bizcocho. Faltan dos. Nadie ha confesado.", [24, 32, 29, 19, 29]),
    "camita_hada": ("La Camita de Pizca", "Una caja de cerillas con colcha. Cuidado al estornudar.", [28, 26, 23, 24, 20]),
    "amanecer": ("El Amanecer de Vladimiro", "Pintado con lo que le contó cada vecino.", [32, 30, 27, 28, 26]),
    "ramo_mordido": ("El Ramo Mordido", "De Aullón. Las flores son para ti. El mordisco, sin querer.", [26, 32, 29, 21, 29]),
    "bollo_bu": ("El Bollo de Bú", "Cada noche falta un pellizco. Se va acercando.", [26, 32, 29, 23, 19]),
    "pluma_angel": ("La Pluma de Serafina", "Escribe sola las postales que da pereza mandar.", [22, 32, 29, 16, 29]),
    "seis_caras": ("Las Seis Caras", "De Huesitos. Hoy toca la del bigote.", [34, 30, 27, 30, 26]),
    "botella_cortinas": ("La Botella con Cortinas", "De Frasquito. Se alquila. Preguntar en el cuarto de al lado.", [24, 30, 27, 18, 26]),
    "senal_favor": ("La Señal de Pañuelo", "Indica el camino y además da las gracias.", [28, 32, 29, 24, 29]),
    "periodico": ("«Hoy Tampoco Llueve»", "De Tinta. La mejor noticia que no publicó.", [30, 32, 29, 23, 29]),
    "llave_sobrante": ("La Llave que Sobra", "De Quién Sabe. Abre otra cosa. Los jueves.", [24, 28, 25, 17, 24]),
    "balanza_aurelia": ("La Balanza de Aurelia", "En un plato, la verdad. En el otro, la cena.", [32, 30, 27, 28, 26]),
    "paraguero": ("El Paragüero de Cósimo", "Dentro hay un bastón. Cógelo solo si es sin querer.", [24, 34, 31, 17, 31]),
    "yelmo_lila": ("El Yelmo Lila", "De Azabache. Le queda muy bien. De verdad.", [24, 30, 27, 18, 26]),
    "nido_gorrion": ("El Nido del Jefe", "De Malaquías. El gorrión pasa revista los lunes.", [28, 30, 27, 25, 26]),
    "lampara_chispas": ("La Lámpara de Chispas", "Da luz y no quema. En su casa aún no se lo creen.", [22, 32, 29, 17, 29]),
    "vela_torcida": ("La Vela de Violeta", "Torcida, pero alumbra igual.", [22, 30, 27, 16, 27]),
    "ajedrez_dragon": ("La Partida del Domingo", "De Florián. Mueve el dragón. Lleva una hora pensando.", [32, 28, 25, 28, 23]),
    "escoba_real": ("La Escoba Real", "De Baldo. Lo primero que ve terminado en su vida.", [26, 34, 31, 18, 31]),
    "mapa_estrellas": ("El Cielo de Isaura", "Hay una estrella nueva, y lleva el nombre de una panadera.", [32, 30, 27, 28, 26]),
    "taburete_imperial": ("El Taburete Imperial", "De Máximo. Para los estantes altos. Ya se puede comentar.", [28, 26, 23, 24, 21]),
    "lupa_lupa": ("La Lupa de Lupa", "Para encontrar lo que nadie ha perdido todavía.", [26, 30, 27, 21, 26]),
    "sello_dorado": ("El Sello Dorado", "Un diez. Un poco torcido, y por eso es un diez.", [26, 28, 25, 21, 24]),
    "plato_quemado": ("Dos Estrellas", "De Paladar. Su primer plato. Se lo comió entero.", [30, 32, 29, 26, 21]),
    "cartel_estrella": ("El Cartel sin Nombre", "De Estrella. Se anuncia una clase, los sábados, en la plaza.", [28, 34, 31, 22, 31]),
}


def libro_(o, y, w, d, h, m, ry=0, x=0):
    return o.B(x, y, 0, w, h, d, m, r=.6, ry=ry).B(x + 1, y + .8, .9, w - 1, h - 1.6, d, "crema", ry=ry)


def marco(w, h, m="madera", dentro="crema", y=3, pie=True):
    """Un cuadro de sobremesa, apoyado en su pata."""
    o = Obj()
    if pie:
        for k in (-1, 1):
            o.L((k * w * .3, 0, 2), (k * w * .2, h * .7, -3), 1.2, "oscura")
    return o.B(0, y, 0, w, h, 2.4, m, r=.8, rx=-8).B(0, y + 2.2, 1.2, w - 4.4, h - 4.4, 1.6, dentro, rx=-8, tex=lambda a, b, c: 0 * a + 1)


@deco
def vaina():
    o = Obj().C(0, 0, 0, 8, 2.6, "madera", red=.8).C(0, 2.6, 0, 5, 1.4, "oro")
    o.B(0, 4, 0, 6.4, 21, 3.4, "azul", r=1.4).C(0, 3, 0, 1, 3, "oro", r2=3)
    for y in (9, 16, 23):
        o.B(0, y, 0, 7.6, 1.8, 4.4, "oro", r=.6)
    o.B(0, 25, 0, 14, 2.4, 4, "oro", r=.8).C(0, 27, 0, 1.6, 6, "oscura").E(0, 34, 0, 2.2, mat="rojo")
    return o.L((3.4, 20, 2), (8, 12, 3), .8, "rojo").L((8, 12, 3), (6.6, 6, 3), .8, "rojo")


@deco
def arena_decimo():
    o = Obj().C(0, 0, 0, 7.6, 13, "cristal", r2=8, red=1).C(0, 1, 0, 7.8, 8, "paja", r2=8.4, red=1, tex="mota").C(0, 13, 0, 8, 3.4, "cristal", r2=4.4)
    o.C(0, 16, 0, 4.4, 2, "cristal").C(0, 17.6, 0, 3.8, 4.4, "madera", red=.8)
    return o.B(0, 7, 8, 9, 6, 1, "crema").D(0, 10, 9.4, ["k.kkk", "k.k.k", "k.k.k", "k.kkk"], k="842840").T(0, 16.6, 0, 4.6, .8, "rojo")


@deco
def caja_azul():
    o = Obj().B(0, 0, 0, 24, 11, 15, "azul", r=1).B(0, 10, 0, 20, 3, 11, "negro", quita=True)
    o.B(0, 10, -8, 24, 13, 3, "azul", r=1, rx=-14).B(0, 12, -6, 18, 9, 1.6, "violeta", rx=-14, tex="silla")
    for x in (-10.5, 10.5):
        o.B(x, 0, 0, 2.4, 11.4, 15.8, "oro")
    return o.B(0, 5, 7.6, 5, 5, 1.6, "oro").D(0, 7, 9.4, ["k", "k"], k="2b1b35").B(0, 9.4, 0, 19, .8, 10, "violeta")


@deco
def pila_libros():
    o = Obj()
    libro_(o, 0, 22, 15, 4.6, "rojo"); libro_(o, 4.6, 19, 14, 4, "verde", 10); libro_(o, 8.6, 20, 14, 5, "azul", -7); libro_(o, 13.6, 16, 12, 3.6, "violeta", 6)
    o.B(-1, 17.2, 0, 15, 1.4, 11, "crema", ry=-8).B(-5, 17.6, 1, 7.4, 2, 10, "crema", rz=10, ry=-8).B(4, 17.6, 1, 7.4, 2, 10, "crema", rz=-10, ry=-8)
    return o.T(-3, 21, 3, 2.2, .5, "oro").T(3, 21, 3, 2.2, .5, "oro").D(0, 3, 9, ["oooo"], o="f6c964")


@deco
def pizarra_lucio():
    o = Obj()
    for k in (-1, 1):
        o.L((k * 11, 0, 3), (k * 7, 27, -1), 1.3, "madera")
    o.L((0, 0, -7), (0, 26, -1), 1.2, "oscura").B(0, 7, 1, 24, 18, 2, "madera", r=.6, rx=-6).B(0, 9, 2, 20, 14, 2, "pino", rx=-6, tex=lambda a, b, c: 0 * a - .6)
    o.B(0, 6, 3, 18, 1.6, 3, "madera").B(5, 7.6, 3.6, 4, 1.4, 1.4, "blanco")
    return o.D(0, 17, 4, ["w.w..w....www.", "w.w.ww......w.", "www..w....ww..", "..w..w........", "..w.www...w..."], w="efeef4")


@deco
def salero():
    o = Obj().C(0, 0, 0, 6, 14, "cristal", r2=5, red=1).C(0, 1, 0, 6.2, 8, "blanco", r2=5.6, red=1).C(0, 13.6, 0, 5.4, 2.4, "hierro", red=1).E(0, 16, 0, 5.4, 4.6, 5.4, "hierro")
    return o.D(0, 19, 3, ["k.k", ".k.", "k.k"], k="1f1d25").D(0, 7, 7, [".kkk", "k...", ".kk.", "...k", "kkk."], k="4b6cc0")


@deco
def maletin():
    o = Obj().B(0, 0, 0, 27, 15, 11, "oscura", r=2.4).B(0, 13, 0, 27.6, 2.2, 11.6, "oro", r=.6)
    o.T(0, 17, 0, 4.4, 1.2, "madera", eje="z").B(0, 9.6, 5.6, 5, 4, 1.6, "oro")
    return o.D(0, 6.4, 7.4, ["..rr..", "..rr..", "rrrrrr", "rrrrrr", "..rr..", "..rr.."], r="e2614f")


@deco
def sillita_plaza():
    o = Obj()
    for x in (-6, 6):
        for z in (-5, 5):
            o.B(x, 0, z, 2.2, 10, 2.2, "madera")
        o.B(x, 10, -5, 2.4, 17, 2.4, "madera").E(x, 28, -5, 1.8, mat="oro")
    o.B(0, 9, 0, 16, 2.4, 14, "madera", tex="tz").B(0, 11, 1, 12.4, 2.2, 10.6, "rojo", r=1)
    for y in (15, 20, 24.4):
        o.B(0, y, -5, 12, 2.6, 1.8, "clara")
    return o.D(0, 21.6, -2, ["w.w", "www", ".w."], w="f6c964")


@deco
def diploma():
    o = marco(28, 21, "oro", "crema")
    o.E(11, 8, 4, 3.4, 3.4, 1.6, "rojo").B(9.6, 1.4, 4, 2, 5, 1, "rojo", rz=-10).B(12.4, 1.4, 4, 2, 5, 1, "rojo", rz=10)
    return o.D(0, 15, 6, ["..kkkkkkk..", "...........", "nnnnnnnnnnn", "...........", "nnnnnnnn...", "...........", "nnnnn......"], k="7440a8", n="cdb08c").D(10.6, 21, 6, [".bbbb", "..bkk", "...bk", "....b"], b="a5633f", k="35222a")


@deco
def maceta_salvia():
    o = Obj().C(0, 0, 0, 6.6, 9, "ladrillo", r2=8.4).C(0, 8, 0, 9.4, 3, "ladrillo").C(0, 10.4, 0, 7.8, 1, "tierra")
    o.L((0, 11, 0), (1, 19, 0), 1, "madera", .8).L((1, 16, 0), (-5, 20, 1), .8, "madera").L((1, 17, 0), (6, 21, 1), .8, "madera")
    for x, y, r in ((-5.4, 21.4, 4), (6, 22.6, 4), (.6, 25, 4.8)):
        mata(o, x, y, 0, r, "verde", 4)
    flor(o, -6.6, 22.6, 4, "rosa", 1.6); flor(o, 2, 27, 4, "blanco", 1.6); flor(o, 7.4, 21, 4, "violeta", 1.6)
    return o.D(0, 6, 9, ["w.w", "www", ".w."], w="f0ac7c")


@deco
def campana_mano():
    o = Obj().C(0, 0, 0, 9.6, 3, "oro", r2=8.4).C(0, 3, 0, 8.2, 11, "oro", r2=5.4, red=1).E(0, 14, 0, 5.4, 3, 5.4, "oro").C(0, 16, 0, 2, 2, "oro")
    o.C(0, 17.6, 0, 1.9, 9, "madera", r2=2.4, red=.8)
    o.T(0, 17.6, 0, 2.6, .9, "rojo").E(-3.4, 17, 2, 2.6, 1.6, 1, "rojo", rz=20).E(3.4, 17, 2, 2.6, 1.6, 1, "rojo", rz=-20)
    return o.D(0, 8, 9, ["p.p.p", ".ppp.", "..p..", "..p.."], p="b8662e")


@deco
def monedero():
    o = Obj().E(0, 7.4, 0, 10.4, 8, 8, "madera").C(0, 13, 0, 5, 3, "madera", r2=7).T(0, 13.4, 0, 5, 1.1, "oro")
    o.L((4, 13, 3), (9, 9, 6), .7, "oro").C(-9, 0, 7, 3.2, 1.4, "oro").C(-8, 1.4, 7, 3.2, 1.4, "oro").C(9.6, 0, 6, 3.2, 1.4, "oro")
    return o.D(0, 8, 9, [".ooo.", "o.o..", ".ooo.", "..o.o", ".ooo."], o="f6c964")


@deco
def caracola():
    o = Obj().B(0, 0, 0, 22, 2.6, 12, "madera", r=1)
    for i in range(7):
        a = i / 6
        o.E(-8 + 15 * a, 5 + 5.4 * a, 0, 2 + 6 * a, 2 + 6 * a, 2 + 5 * a, ("rosa", "crema")[i % 2])
    o.E(8, 9, 3, 6, 6.6, 5, "crema").E(9, 8.4, 6, 4, 5, 3, "rosa")
    for k in (-.4, .3, 1.):
        o.L((6, 14, 0), (6 + 6 * sin(k), 14 + 6 * cos(k), 0), 1.2, "crema", .4)
    return o.D(10, 8, 9, [".k.", "kkk", "kk."], k="a04a68")


@deco
def flauta():
    o = Obj().B(0, 0, 0, 24, 2.6, 10, "oscura", r=1)
    for x in (-8, 8):
        o.B(x, 2, 0, 2, 7, 4, "oscura").E(x, 9, 0, 2, mat="oscura")
    o.L((-13, 9, 1), (13, 13, 1), 2, "clara").L((-13, 9, 1), (-10.4, 9.4, 1), 2.4, "oro").L((11, 12.6, 1), (13, 13, 1), 2.4, "oro")
    o.L((5, 12, 2), (7, 4, 4), .6, "hoja").E(7.4, 3.6, 4, 2.4, 1.6, 1, "verde", rz=-40).E(4.6, 6, 4, 2.2, 1.4, 1, "hoja", rz=30)
    return o.D(0, 11.6, 4, ["..........k..k", ".....k..k.....", "k..k.........."], k="52333f").D(-5, 20, 0, ["..v.", "..vv", "..v.", "vvv.", "vvv."], v="9ccb52")


@deco
def martillo_abuelo():
    o = Obj().C(0, 0, 0, 9, 6, "oscura", r2=8.4, tex="tv").C(0, 6, 0, 7.6, .8, "clara")
    o.B(0, 6, 0, 19, 9, 9, "hierro", r=1.2).B(-8, 5.6, 0, 2.4, 9.8, 9.8, "oro", r=.6).B(8, 5.6, 0, 2.4, 9.8, 9.8, "oro", r=.6)
    o.C(0, 15, 0, 1.9, 14, "madera").C(0, 22, 0, 2.3, 6, "rojo", tex="th").E(0, 29, 0, 2.4, mat="oro")
    return o.D(8, 25, 0, ["..n.", "..nn", "..n.", "nnn.", "nnn."], n="f6c964")


@deco
def cesto_lana():
    o = Obj().C(0, 0, 0, 9, 10, "paja", r2=11.4, red=.8, tex="paja").T(0, 10, 0, 11, 1.4, "paja")
    for x, z, m, y in ((-5, 2, "rojo", 12), (5, 2, "azul", 12), (0, -3, "violeta", 14), (0, 5, "verde", 12)):
        o.E(x, y, z, 5.4, mat=m, tex=lambda a, b, c: -1. * ((a + b * 1.6 + 60) % 3 < 1))
    o.L((-6, 10, 2), (9, 25, -2), .8, "clara").E(9, 25, -2, 1.5, mat="oro").L((6, 10, 2), (-8, 24, -2), .8, "clara").E(-8, 24, -2, 1.5, mat="oro")
    return o.B(10.6, 1, 6, 4.6, 11, 1.4, "rojo", r=.6, tex="th")


@deco
def bote_cucharas():
    o = Obj().C(0, 0, 0, 8, 13, "crema", r2=8.6, red=.9).C(0, 3, 0, 8.6, 2, "azul", red=.9).C(0, 9, 0, 8.9, 2, "azul", red=.9).C(0, 12, 0, 7.4, 1.4, "oscura", red=.9)
    for i, (x, y, m) in enumerate(((-8, 23, "madera"), (-3.6, 27, "hierro"), (1.4, 24, "oro"), (5.4, 28, "clara"), (9.4, 22, "hierro"))):
        o.L((x * .4, 11, 0), (x, y, 0), .9, m).E(x * 1.04, y + 2, 0, 2.3, 3, 1, m, rz=-x * 2)
    return o.D(0, 7.6, 9, ["k..k..kkk", "k..k..k.k", "k..k..k.k", "k..k..kkk"], k="842840")


@deco
def camita_hada():
    o = Obj().B(0, 0, 0, 27, 7, 14, "rojo", r=.6).B(1, 5, 0, 24, 3, 11, "crema", r=1)
    o.B(-8, 7, 0, 6.6, 3.4, 9, "blanco", r=1.6).B(4, 7, 0, 17, 2.6, 12.4, "violeta", r=1.2, tex="silla").B(-3.6, 8.4, 0, 3, 2, 12.6, "crema", r=.8)
    o.L((11, 7, -5), (11, 16, -5), .7, "clara").E(11, 17, -5, 1.5, mat="rojo").L((-11, 7, -5), (-11, 16, -5), .7, "clara").E(-11, 17, -5, 1.5, mat="rojo")
    return o.D(0, 3.6, 8, ["..o..", "ooooo", ".ooo.", ".o.o."], o="f6c964").D(5, 18, 0, ["..w..", ".w.w.", "..w.."], w="fdf0b8")


@deco
def amanecer():
    o = marco(30, 21, "madera", "azul")
    F = ["vvvvvvvvvvvvvvvvvvvvvvvv", "vvvvvvvvvvvvvvvvvvvvvvvv", "rrrrrrrvvvrrrrrrrrrrrrrr", "rrrrrrrrrrryyrrrrrrrrrrr", "oooooooooyyyyyyooooooooo", "ooooooooyyyyyyyyoooooooo",
         "llllllllyywwwwyyllllllll", "lllllllyywwwwwwyylllllll", "hhhhhhhhhwwwwwwhhhhhhhhh", "hhghhhhhhhhhhhhhhhhhgghh", "gggggghhhhhhhhhhgggggggg", "gggggggggggggggggggggggg"]
    return o.D(0, 13.6, 6, F, v="5b4a8c", r="c0607c", o="ee8434", l="ffb050", y="ffe07a", w="fffbe0", h="459a58", g="2f6f57")


@deco
def ramo_mordido():
    o = Obj().C(0, 0, 0, 5.4, 11, "cristal", r2=6.6, red=.9).C(0, 1, 0, 5.6, 6, "agua", r2=6.2, red=.9).T(0, 9, 0, 6.4, .9, "rojo").E(-3, 8, 6, 2.6, 1.7, 1, "rojo", rz=24).E(3, 8, 6, 2.6, 1.7, 1, "rojo", rz=-24)
    for x, y, m in ((-8, 20, "rosa"), (-3, 25, "rojo"), (3.4, 21, "blanco"), (8, 25, "violeta"), (1, 17, "oro")):
        o.L((x * .3, 9, 0), (x, y, 0), .8, "hoja")
        for i in range(5):
            if (i + int(x)) % 5 < 4:      # a cada una le falta un pétalo: el mordisco
                o.E(x + 2.6 * cos(i * 2 * pi / 5), y + 2.6 * sin(i * 2 * pi / 5), 1, 2, 2, 1, m)
        o.E(x, y, 2.4, 1.5, mat="oro" if m != "oro" else "naranja")
    return o.E(-6, 13, 1, 3, 1.4, 1, "verde", rz=-30).E(6, 14, 1, 3, 1.4, 1, "verde", rz=30)


@deco
def bollo_bu():
    o = Obj().C(0, 0, 0, 8, 1.6, "blanco", r2=12, red=1).C(0, 1.4, 0, 11, .8, "azul", red=1).C(0, 1.8, 0, 9.6, .8, "blanco", red=1)
    o.E(0, 5.6, 0, 9, 6.6, 7.6, "naranja").E(0, 9.4, 0, 7, 3.6, 6, "crema").E(0, 13, 0, 1.9, mat="rojo")
    o.E(8.4, 9.4, 4, 4, mat="tierra", quita=True)
    return o.D(-3, 7, 8, ["k..k"], k="7a3a28").D(5, 21, 0, [".www.", "wkwkw", "wwwww", "wwwww", "w.w.w"], w="e4f8ff", k="6f79a6")


@deco
def pluma_angel():
    o = Obj().C(0, 0, 0, 7.4, 8, "azul", r2=6, red=.8).C(0, 8, 0, 4, 2.4, "oro").C(0, 9.6, 0, 3, .8, "negro")
    o.L((0, 9, 0), (5, 30, 0), .7, "crema")
    for i in range(8):
        a = i / 7
        x, y, r = .9 + 4 * a, 13.4 + 16 * a, 4.4 * sin(.5 + 2.2 * a)
        o.E(x - r * .5, y + 1, 0, r, 1.8, .9, "blanco", rz=-38).E(x + r * .5, y, 0, r, 1.8, .9, "blanco", rz=38)
    return o.T(0, 20, -3, 7.4, .7, "oro", rx=14).D(0, 4.6, 7, ["..w..", ".www.", "..w.."], w="b8d8f6")


@deco
def seis_caras():
    o = marco(32, 23, "oscura", "crema", 2)
    C = [[".ppppp.", "ppppppp", "fkfffkf", "fffffff", ".frrrf.", "..fff.."], ["..ooo..", ".ooooo.", "fkfffkf", "fffffff", ".kkkkk.", "..fff.."], [".......", ".fffff.", "fkfffkf", "fffffff", ".bbbbb.", "..bbb.."],
         ["..rrr..", ".rrrrr.", "rkfffkr", "rfffffr", "r.fkf.r", "r.fff.r"], [".nnnnn.", "nnnnnnn", "nggfggn", "fffffff", ".ffrff.", "..fff.."], [".......", ".wwwww.", "wwwwwww", "wkkwkkw", ".wwwww.", ".wkwkw."]]
    for i, c in enumerate(C):
        o.D(-9 + 9 * (i % 3), 18.4 - 9.4 * (i // 3), 6, c, p="70443c", f="f4c49c", k="2b1b35", r="bd3644", o="e29a40", b="a8949c", n="3e4364", g="6f9ce2", w="d6d3e2")
    return o


@deco
def botella_cortinas():
    o = Obj().C(0, 0, 0, 7.4, 3, "amatista", r2=9).C(0, 3, 0, 9, 9, "amatista", red=1).C(0, 12, 0, 9, 5, "amatista", r2=3.4).C(0, 17, 0, 2.8, 5, "amatista").T(0, 21.4, 0, 3, 1, "oro").E(0, 24, 0, 2.6, 2.4, 2.6, "madera")
    return o.D(0, 8, 10, ["ooooooooo", "rryyyyyrr", "rryywyyrr", "ryyywyyyr", "rywwwwwyr", "ryyywyyyr", "ryyywyyyr", "ooooooooo"], o="a5633f", r="e2614f", y="ffe07a", w="c98a52")


@deco
def senal_favor():
    o = Obj().C(0, 0, 0, 6, 2.6, "piedra", r2=4).C(0, 2, 0, 1.8, 27, "madera", tex="veta")
    o.B(1.4, 17, 2, 22, 8, 2, "clara", r=.6).C(12.4, 21, 2, 5.6, 2, "clara", r2=5.6, eje="z", red=1)
    o.B(-2, 8, 2, 17, 6.4, 2, "madera", r=.6, rz=4)
    o.E(0, 29.4, 0, 3, 2, 3, "rojo").E(3, 27, 2, 2.4, 1.6, 1, "rojo", rz=-40)
    return o.D(3, 21, 4, ["...........k..", "...........kk.", "kkkkkkkkkkkkkk", "...........kk.", "...........k.."], k="70443c").D(-2, 11.4, 4, ["r.r..", "rrr..", ".r..."], r="f9a888")


@deco
def periodico():
    o = marco(24, 27, "madera", "crema", 1)
    F = ["kkkkkkkkkkkkkkkk", "................", "kk.kkk.kk.kkk.kk", "................", "bbbbbbbb..nnnnnn", "bbbbyybb..n.nnnn", "bbbyyyyb..nnnn.n", "bbbyyyyb..n.nnnn", "bbbbyybb..nnnnnn", "gggggggg..nnn.nn", "................", "nnnnnn..nnnn.nnn", "n.nnnn..nnnnnn.n", "nnn.nn..nn.nnnnn"]
    return o.D(0, 14.6, 6, F, k="2b1b35", n="b08c78", b="8cd6ff", y="ffc040", g="74c060")


@deco
def llave_sobrante():
    o = Obj().C(0, 0, 0, 7.6, 2.4, "negro", red=.9).C(0, 2.4, 0, 6, 2, "violeta", red=.9)
    o.L((0, 4, 0), (0, 17, 0), 1.3, "oro").B(3, 5, 0, 5, 2, 1.8, "oro").B(2.6, 8.6, 0, 4, 2, 1.8, "oro").T(0, 16, 0, 1.8, .8, "oro")
    o.T(0, 21.6, 0, 4.4, 1.3, "oro", eje="z").E(0, 21.6, 0, 1.8, 2, 1, "amatista")
    return o.D(7, 26, 0, [".w.", "www", ".w."], w="f5ecff").D(-7, 13, 0, ["w"], w="f5ecff")


@deco
def balanza_aurelia():
    o = Obj().B(0, 0, 0, 15, 3, 10, "oscura", r=1).C(0, 3, 0, 1.8, 20, "oro", r2=1.2).E(0, 24, 0, 2.2, mat="oro").L((-12, 21, 0), (12, 21, 0), 1, "oro")
    for k in (-1, 1):
        for d in (-4, 4):
            o.L((k * 12, 21, 0), (k * 12 + d, 10, 0), .4, "oro")
        o.C(k * 12, 7, 0, 3, 3, "oro", r2=6)
    o.E(-12, 11.6, 0, 3, 3.4, 2, "blanco").C(12, 10, 0, 3.4, 3.4, "rojo", r2=3.8).C(12, 13.4, 0, 3.8, 1, "hierro").E(12, 15, 0, .9, mat="hierro")
    return o.D(-12, 12, 3, ["k", "k", ".", "k"], k="4b6cc0")


@deco
def paraguero():
    o = Obj().C(0, 0, 0, 6.6, 15, "turquesa", r2=7.6, red=.9).C(0, 2, 0, 7.4, 1.6, "oro").C(0, 13, 0, 8.2, 2.4, "oro").C(0, 14.6, 0, 6.6, 1, "negro")
    o.L((-2, 13, 0), (-4.4, 33, 0), 1.2, "oscura").T(-4.6, 35, 0, 2.6, 1, "oro", eje="z").E(-4.6, 35, 0, 1.8, mat="amatista")
    o.L((3, 13, 0), (5, 27, 0), 2.6, "rojo", 1).T(6.4, 29, 0, 1.9, .7, "madera", eje="z").L((4.8, 25, 0), (5, 29, 0), .8, "madera")
    return o.D(0, 8, 8, ["..w..", ".www.", "wwwww", ".www.", "..w.."], w="a8ece0")


@deco
def yelmo_lila():
    o = Obj().C(0, 0, 0, 7, 2.4, "madera", red=.9).C(0, 2, 0, 5, 4, "oscura").C(0, 5, 0, 8.4, 11, "violeta", r2=8, red=1).E(0, 16, 0, 8, 6.6, 8, "violeta").B(0, 5, 0, 17.6, 2, 15, "amatista", r=1)
    o.B(0, 12.6, 7, 13, 2, 3, "negro").B(0, 6, 8, 1.8, 7, 1.8, "amatista")
    for i in range(5):
        o.E(0, 22.6 + 1.6 * sin(i * .8), 4 - i * 3, 2, 3, 2.6, "rosa")
    return o.D(0, 8.6, 9, ["k.....k", "k.k.k.k", "..k.k.."], k="3a2058")


@deco
def nido_gorrion():
    o = Obj().C(0, 0, 0, 9, 7, "paja", r2=12.6, red=.8, tex="paja").T(0, 7, 0, 11, 2, "madera", tex="paja")
    for i in range(7):
        a = i * 2.3
        o.L((10 * cos(a), 6, 8 * sin(a)), (14 * cos(a + .4), 9, 9 * sin(a + .4)), .6, "madera")
    for x in (-8, -4):
        o.E(x, 9, 4, 2.6, 3, 2.4, "agua")
    o.E(4, 13, 0, 6, 5.6, 5, "rojo").E(4, 20, 1, 4.8, mat="azul").E(4, 12.4, 3.4, 4.4, 4.4, 2.6, "crema").L((9, 12, -2), (15, 16, -3), 1.8, "azul", .9)
    return o.D(2.6, 20, 6, ["k..k", ".oo."], k="2b1b35", o="ffb050").D(4, 25.4, 2, ["o.o.o", "ooooo"], o="f6c964")


@deco
def lampara_chispas():
    o = Obj().C(0, 0, 0, 7, 3, "oro", r2=4.4).C(0, 3, 0, 1.6, 9, "oro").C(0, 8, 0, 2.6, 1.6, "oro").C(0, 12, 0, 9, 11, "fuego", r2=5.4, red=1)
    o.T(0, 12.6, 0, 9, .9, "rojo").T(0, 22.6, 0, 5.4, .8, "rojo").E(0, 24.6, 0, 1.4, mat="oro")
    for k in (-1, 1):
        o.L((k * 3.4, 23, 0), (k * 5.6, 28, 0), 1.3, "rojo", .4)
    return o.L((6, 12, 5), (6, 7, 5), .4, "oro").E(6, 6.6, 5, 1, mat="rojo").D(0, 17, 9, ["k...k", ".....", "k...k", ".kkk."], k="c85a2c")


@deco
def vela_torcida():
    o = Obj().C(0, 0, 0, 8.4, 2, "oro", r2=9, red=.9).C(0, 2, 0, 5, 1.4, "oro").T(9.4, 3, 0, 2, .8, "oro", eje="z")
    p = [(0, 2), (-2.4, 7), (1.8, 12), (-1, 17), (1.6, 21)]
    for (a, b), (c, d) in zip(p, p[1:]):
        o.L((a, b, 0), (c, d, 0), 3, "crema", 2.8)
    o.L((1.6, 22, 0), (1.9, 26, 0), .6, "negro")
    llama(o, 1.9, 24.6, 0, 1.)
    return o.L((-4, 9, 2), (-4.4, 5, 2), .9, "blanco").E(3.4, 4, 3, 2, 1.2, 2, "blanco")


@deco
def ajedrez_dragon():
    o = Obj().B(0, 0, 0, 29, 3, 21, "oscura", r=.6)
    o.B(0, 3, 0, 26, 1, 18, "crema", tex=lambda x, y, z: -3.4 * ((np_f(x / 3.25) + np_f(z / 2.25)) % 2 == 0))
    for x, z, m, k in ((-9, -5, "rojo", 1.15), (-5, 2, "rojo", .8), (-10, 4, "rojo", .8), (8, -5, "blanco", 1.1), (5, 1, "blanco", .8), (10, 4, "blanco", .8)):
        o.C(x, 4, z, 2.4 * k, 2, m).C(x, 5.6, z, 1.6 * k, 5 * k, m, r2=1 * k).E(x, 11 * k + 1, z, 1.9 * k, mat=m)
    o.E(-9, 15, -5, 1, 1.6, 1, "oro")
    o.C(1, 4, -3, 2.6, 2, "violeta").E(1, 8, -3, 2.2, 3.4, 2, "violeta").E(2, 12, -2, 2.8, 2, 1.8, "violeta").L((-.6, 13, -3), (-2, 16, -4), .9, "violeta", .3)
    return o


def np_f(v):
    import numpy as np
    return np.floor(v + 100).astype(int)


@deco
def escoba_real():
    o = Obj().C(0, 0, 0, 6, 2, "piedra", red=.8)
    o.C(0, 1, 0, 7, 9, "paja", r2=4, red=.6, tex="paja").T(0, 9, 0, 4, 1, "rojo").C(0, 9.6, 0, 3.4, 2.4, "paja", r2=1.6).C(0, 11, 0, 1.2, 20, "madera")
    o.C(0, 29, 0, 4, 3, "oro", r2=4.6)
    for i in range(5):
        a = i * 2 * pi / 5 + pi / 2
        o.C(4.2 * cos(a), 31.6, 4.2 * sin(a), 1.4, 3, "oro", r2=.2).E(4.2 * cos(a), 35, 4.2 * sin(a), .9, mat="rojo")
    return o


@deco
def mapa_estrellas():
    o = marco(30, 22, "oro", "negro")
    F = ["....w.........y.......", "..........w.......w...", ".w...y................", "....b.b....w....y.....", "...b...b.......b......", "..w.....yb....b....w..", "..........b..b........", ".....w.....wb.........", "...................w..", ".w......w....w........", "..............YYY.....", "....w.........YYY..w.."]
    return o.D(0, 14, 6, F, w="d6d3e2", y="f6c964", b="6f79a6", Y="fdf0b8")


@deco
def taburete_imperial():
    o = Obj()
    for x in (-9, 9):
        o.C(x, 0, 5, 2, 7, "oro", r2=1.4).C(x, 0, -5, 2, 7, "oro", r2=1.4)
    o.B(0, 6.4, 0, 25, 3.4, 16, "oro", r=.8).B(0, 9.6, 0, 23, 5, 14.6, "rojo", r=2, tex="silla")
    for x in (-10, -5, 0, 5, 10):
        o.L((x, 8, 8.6), (x, 4, 8.6), .8, "oro")
    return o.E(0, 15, 0, 1.4, 1, 1.4, "oro").D(0, 9.4, 9, ["w..w..w", "ww.w.ww", "wwwwwww"], w="fdf0b8")


@deco
def lupa_lupa():
    o = Obj().B(0, 0, 0, 16, 3, 11, "oscura", r=1).L((-6, 4, 2), (1, 14, 0), 1.9, "madera").L((0, 12.6, 0), (2, 15.4, 0), 2.1, "oro")
    o.T(5, 21, 0, 7, 1.5, "oro", eje="z").C(5, 21, -.6, 6.4, 1, "cristal", eje="z", tex=lambda a, b, c: 1. * (abs(a - b) < 1.4))
    return o.D(7, 21.6, 2, ["..f..", ".ffff", "f.ff.", "..ff.", ".f..f"], f="2f7f9e").B(5, 3, 4, 7, .6, 5, "crema", ry=14)


@deco
def sello_dorado():
    o = Obj().C(0, 0, 0, 9, 3, "oro", red=.9).C(0, 3, 0, 7.4, 2, "oro", r2=4, red=.9).C(0, 5, 0, 2.6, 7, "madera", r2=2, rz=4).E(-.6, 15, 0, 5, 4.6, 5, "madera").E(-.6, 19.4, 0, 1.6, mat="oro")
    o.B(10, 0, 7, 11, .8, 9, "crema", ry=-16)
    return o.D(10, 1, 9, [".r.rrr", "rr.r.r", ".r.r.r", "rrrrrr"], r="bd3644")


@deco
def plato_quemado():
    o = Obj().C(0, 0, 0, 9, 2, "blanco", r2=14, red=1).C(0, 1.8, 0, 12.6, .8, "azul", red=1).C(0, 2.2, 0, 11, .8, "blanco", red=1)
    o.E(0, 4.4, 0, 8, 3.6, 6, "tierra", tex="mota").E(-3, 6.4, 1, 3.6, 2.4, 3, "negro").E(4, 6, 2, 3, 2, 2.6, "oscura").E(6, 5, 3, 2, 1, 1.6, "hoja")
    for x, y in ((-5, 19), (4, 20)):
        o.D(x, y + 1, 0, ["...o...", "...o...", "ooooooo", ".ooooo.", "..ooo..", ".oo.oo."], o="f6c964")
    return o.D(0, 11.6, 0, ["h..h", ".h..h", "h..h."], h="a8949c")


@deco
def cartel_estrella():
    o = marco(23, 29, "madera", "violeta", 1)
    F = [".......oo.......", ".......oo.......", "......oooo......", "oooooooooooooooo", "..oooowwoooooo..", "....oooooooo....", "...oooooooooo...", "...oooo..oooo...", "..ooo......ooo..", "................", "..cccccccccccc..", "................", "....cccccccc....", "................", "..rrr......rrr.."]
    return o.D(0, 15.6, 6, F, o="f6c964", w="fffbe0", c="ead2a6", r="f4a4ac")


if __name__ == "__main__":
    import json
    import re
    G = pathlib.Path(__file__).resolve().parents[2] / "godot"
    M = pathlib.Path(__file__).with_name("medidas.json")
    t = M.read_text().rstrip().removesuffix("}").rstrip()
    viejas = json.loads(M.read_text())
    assert set(R) <= set(DECO), set(R) - set(DECO)
    for n, (nombre, texto, med) in R.items():
        d = f"decoration_{n}"
        if d not in viejas:
            t += f',\n "{d}": {json.dumps(med)}'
        else:
            t = re.sub(rf'"{d}": \[[^\]]*\]', f'"{d}": {json.dumps(med)}', t)
        esc = G / f"scenes/environment/decorations/{d}.tscn"
        png = f"res://art/sprites/environment/{d}.png"
        nodo = "Deco" + "".join(p.title() for p in n.split("_"))
        if not esc.exists():
            esc.write_text(f'''[gd_scene load_steps=2 format=3]

[ext_resource type="Texture2D" path="{png}" id="1_tex"]

[node name="{nodo}" type="Node2D"]
y_sort_enabled = true

[node name="Sprite2D" type="Sprite2D" parent="."]
texture_filter = 1
scale = Vector2(2, 2)
texture = ExtResource("1_tex")
''')
        (G / f"data/buildables/{d}.tres").write_text(f'''[gd_resource type="Resource" script_class="BuildableData" load_steps=4 format=3]

[ext_resource type="Script" path="res://scripts/data/buildable_data.gd" id="1_bd"]
[ext_resource type="PackedScene" path="res://scenes/environment/decorations/{d}.tscn" id="2_scene"]
[ext_resource type="Texture2D" path="{png}" id="3_icon"]

[resource]
script = ExtResource("1_bd")
icon = ExtResource("3_icon")
id = &"deco_{n}"
display_name = "{nombre}"
description = "{texto}"
scene = ExtResource("2_scene")
cost = 0
allowed_zone = 0
size = Vector2i(1, 1)
unlocked_by_default = false
is_decorative = true
decoration_category = &"trophy"
''')
    M.write_text(t + "\n}\n")
    json.loads(M.read_text())
