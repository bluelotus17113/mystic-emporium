#!/usr/bin/env python3
"""Interfaz en pixel art: marcos de 9 trozos, glifos, iconos grandes y fuente.

    python3 tools/ui/generar.py

Un punto de interfaz = 3 unidades: la ventana de 1280 reduce el HUD de 1920 a 2/3, así que
cada punto son 2 píxeles exactos (3 a pantalla completa). Todo se dibuja a tamaño de punto
y se triplica. Los colores son los de UIPalette.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parents[2]
UI = RAIZ / "godot/art/sprites/ui"
P = 3


def rgb(h, a=255):
    return (*(int(h[i:i + 2], 16) for i in (0, 2, 4)), a)


K = "120d1c"                              # contorno de toda la interfaz
COL = {"W": "eee8f6", "w": "b2a8c8", "G": "f6c26a", "g": "c07f38", "Y": "fff0b8", "A": "a88cff", "a": "6a4fc0",
       "V": "7ed694", "v": "3f8f63", "R": "e8776b", "r": "a83c50", "B": "8fd0f0", "b": "4b7fc4", "O": "ee8434", "o": "a8542c",
       "P": "f8b4c8", "p": "d06a90", "M": "a5633f", "m": "6a3c38", "C": "f6e4c0", "c": "c9a87c", "S": "8a91b4", "s": "565d85", "K": K}


def guarda(a, ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.asarray(a, np.uint8).repeat(P, 0).repeat(P, 1)).save(ruta, optimize=True)


# ── marcos ───────────────────────────────────────────────────────────────
# De fuera a dentro: contorno, filo (luz arriba, sombra abajo) y relleno.

def marco(relleno, luz, lado, bajo, alfa=255, labio=None, oro=False, n=13, hundido=False, abierto=False):
    a = np.zeros((n, n, 4), np.uint8)
    y, x = np.mgrid[0:n, 0:n]; m = n - 1
    a[:] = rgb(relleno, alfa)
    a[(x == 1) | (x == m - 1)] = rgb(lado); a[y == 1] = rgb(luz); a[y == m - 1] = rgb(bajo)
    if labio:                                               # canto inferior: el botón tiene grosor
        a[y == m - 1] = rgb(labio); a[y == m - 2] = rgb(labio); a[(y == m - 3)] = rgb(bajo)
    if hundido:
        a[y == 2] = rgb(bajo)
    if oro:                                                 # cantoneras
        d = np.minimum(x, m - x) + np.minimum(y, m - y)
        a[(d <= 4) & ((np.minimum(x, m - x) == 1) | (np.minimum(y, m - y) == 1))] = rgb(COL["G"])
        a[(d == 2)] = rgb(COL["Y"])
    borde = (x == 0) | (x == m) | (y == 0) | (y == m)
    a[borde] = rgb(K)
    esq = np.minimum(x, m - x) + np.minimum(y, m - y) == 0
    a[esq] = 0
    if abierto:                                             # pestaña: sin canto inferior
        a[-2:] = a[4]
    return a


MARCOS = {
    "chip": marco("302642", "8b76b4", "54446f", "1f1830", 245),
    "chip_hover": marco("403456", "c4b0ea", "7a669e", "2a2040", 250),
    "chip_pressed": marco("241c33", "c99b47", "c99b47", "f6c26a", 255, hundido=True),
    "bandeja": marco("1a1426", "7a669e", "4a3c64", "2f2544", 245, oro=True, n=17),
    "boton": marco("3a2e50", "8b76b4", "54446f", "2a2040", 255, labio="1f1730"),
    "boton_hover": marco("4a3c66", "fff0b8", "f6c26a", "c99b47", 255, labio="6a4a30"),
    "boton_pressed": marco("241c33", "c99b47", "c99b47", "f6c26a", 255, hundido=True),
    "boton_disabled": marco("221a30", "3c3052", "32283f", "1a1426", 235, labio="171122"),
    "seg_hover": marco("54446f", "8b76b4", "6a5888", "3a2e50"),
    "seg_pressed": marco("5a4438", "f6c26a", "c99b47", "8a6238"),
    "panel": marco("1a1426", "8b76b4", "54446f", "3a2e50", 250, oro=True, n=17),
    "tooltip": marco("14101b", "7a669e", "4a3c64", "3a2e50", 250),
    "campo": marco("14101b", "0e0a16", "3a2e50", "54446f"),
    "campo_foco": marco("14101b", "c99b47", "c99b47", "f6c26a"),
    "pestana": marco("1e172c", "54446f", "3a2e50", "1e172c", 250, abierto=True),
    "pestana_activa": marco("302642", "f6c26a", "7a669e", "302642", 255, abierto=True),
}
_f = np.zeros((13, 13, 4), np.uint8)                        # anillo de foco: hueco por dentro
_y, _x = np.mgrid[0:13, 0:13]; _d = np.minimum(np.minimum(_x, 12 - _x), np.minimum(_y, 12 - _y))
_f[_d == 0] = rgb(COL["G"]); _f[(np.minimum(_x, 12 - _x) + np.minimum(_y, 12 - _y)) == 0] = 0
MARCOS["foco"] = _f



def medalla(aro, luz, sombra, fondo, centro, gemas=None):
    """Medallón redondo del árbol de estudios: 30 puntos, luz de arriba a la izquierda."""
    n = 30; y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; d = np.hypot(x, y)
    a = np.zeros((n, n, 4), np.uint8)
    a[d <= 14.6] = rgb(K); a[d <= 13.6] = rgb(aro)
    a[(d <= 13.6) & (d > 12.5) & (x + y < -6)] = rgb(luz); a[(d <= 13.6) & (d > 12.5) & (x + y > 6)] = rgb(sombra)
    a[d <= 11.4] = rgb(K); a[d <= 10.4] = rgb(fondo); a[np.hypot(x + 1, y + 2) <= 7.4] = rgb(centro)
    for gx, gy in ((0, -1), (0, 1), (-1, 0), (1, 0)) if gemas else ():
        q = np.abs(x - gx * 12.5) + np.abs(y - gy * 12.5)
        a[q <= 3] = rgb(K); a[q <= 2] = rgb(gemas); a[(q <= 1) & (x + y < gx * 12.5 + gy * 12.5)] = rgb(COL["W"])
    return a


MARCOS |= {
    "medalla_off": medalla("3a3050", "54446f", "2a2040", "1a1426", "211a30"),
    "medalla_lista": medalla("c99b47", "fff0b8", "8a6238", "3a2e50", "54446f", "f6c26a"),
    "medalla_estudio": medalla("7a5fd0", "d8c8ff", "4a3494", "2c2150", "46358a", "a88cff"),
    "medalla_hecha": medalla("5f9a72", "c4f0c8", "356048", "26403c", "35594c", "7ed694"),
}

# ── glifos: 10x10 más contorno ───────────────────────────────────────────
GLIFOS = {
    "auto": "....WW....|.WW.WW.WW.|.WWWWWWWW.|..WWwwWW..|WWWw..wWWW|wwWw..wWww|..WWwwWW..|.WWWWWWWW.|.ww.WW.ww.|....ww....",
    "zone_prev": "......WW..|.....WWW..|....WWW...|...WWW....|..WWW.....|..WWW.....|...WWW....|....WWW...|.....www..|......ww..",
    "zone_next": "..WW......|..WWW.....|...WWW....|....WWW...|.....WWW..|.....WWW..|....WWW...|...WWW....|..www.....|..ww......",
    "follow": "....WW....|..WWWWWW..|.WW....WW.|.W......W.|WW..GG..WW|WW..GG..WW|.W......W.|.WW....WW.|..wwwwww..|....ww....",
    "research": "..WWWWWW..|...W..W...|...W..W...|...W..W...|..WA..AW..|..WAAAAW..|.WAAWAAAW.|.WAAAAWAW.|.WaaaaaaW.|..wwwwww..",
    "quest": "...GGGG...|.CCGGGGCC.|.CCCCCCCC.|.CCCCCCvC.|.CCCCCvvC.|.CvCCvvCC.|.CvvvvCCC.|.CCvvCCCC.|.CCCCCCCC.|.cccccccc.",
    "phase_dawn": "....GG....|.G..GG..G.|..G....G..|...GGGG...|G.GYYGGG.G|..GYGGGG..|GGGGGGGGGG|BBBBBBBBBB|.bbbbbbbb.|...bbbb...",
    "phase_day": "....GG....|.G..GG..G.|..GYYYYG..|..YYYYGY..|GGYYYYGGGG|GGYYYGGGGG|..YYGGGY..|..GYGGYG..|.G..GG..G.|....GG....",
    "phase_dusk": "..........|....OO....|.O......O.|...OOOO...|..OGGOOO..|O.OGOOOO.O|OOOOOOOOOO|pppppppppp|.aaaaaaaa.|...aaaa...",
    "phase_night": "...AAAA..Y|..AAA.....|.AWA...Y..|.AWA......|.AAA......|.AAAA....A|.aAAAA..AA|..aAAAAAA.|...aaaaa..|..........",
    "save": "WWWWWWWW..|WWsssWsWW.|WWsssWsWWW|WWsssssWWW|WWWWWWWWWW|WWCCCCCCWW|WWCccccCWW|WWCCCCCCWW|WWCccccCWW|wwwwwwwwww",
    "rel_amigo": "..........|.VV....VV.|VWVV..VVVV|VWVVVVVVVV|VVVVVVVVVv|VVVVVVVVVv|.VVVVVVVv.|..VVVVVv..|...VVvv...|....vv....",
    "rel_rina": "..........|.RR....RR.|RWRR..RRRR|RWRRR..RRR|RRRR..RRRr|RRRRR..RRr|.RRR..RRr.|..RRR.Rr..|...R..r...|....r.....",
    "auto_craft": "......SSS.|.....SSSSS|....SSWSSs|.....SSSs.|....MM.ss.|...MM.....|..MM......|.MM.......|Mm........|m.........",
    "auto_orders": "...GG.....|..GggG....|.CCGGCCCC.|MCCCCCCCCm|MMCCCCCCmm|MMMMGGmmmm|MMMMGGmmmm|MMMMMmmmmm|.MMMMmmmm.|...Mmmm...",
    "auto_research": "..WWWWWW..|...W..W...|...W..W...|...W..W...|..WA..AW..|..WAAAAW..|.WAAWAAAW.|.WAAAAWAW.|.WaaaaaaW.|..wwwwww..",
    "auto_shop": "...VVVV...|..VVVVVV..|.VVVVVVVV.|VVWKVVWKVV|.VWKVVWKV.|..VVVVVV..|..VvrrvV..|...VVVV...|..OOOOOO..|.OOOOOOOO.",
    "tab_upgrade": "....GG....|...GYGG...|..GYGGGG..|.GYGGGGGg.|GYGGGGGGgg|...GGGg...|...GGGg...|...GGGg...|..........|...GGgg...",
    "tab_build": "RRRRRRRR..|RrrrrrrRR.|.r.MM.r.R.|...MM.....|...MM.....|...MM.....|...MM.....|...MM.....|...MM.....|...mm.....",
    "tab_workers": "...VVVV...|..VVVVVV..|.VVVVVVVV.|VVWKVVWKVV|.VWKVVWKV.|..VVVVVV..|..VvrrvV..|...VVVV...|..OOOOOO..|.OOOOOOOO.",
    "tab_recipes": ".CCCC.CCCC|CCCCCCCCCC|CrrrCCrrrC|CCCCCcCCCC|CccCCcCccC|CCCCCcCCCC|CcccCcCccC|CCCCCcCCCC|MMMMMmMMMM|.mmmmmmmm.",
    "tab_progress": "........VV|........VV|.....BB.VV|.....BB.VV|.....BB.VV|..GG.BB.VV|..GG.BB.VV|..GG.BB.VV|..GG.BB.VV|wwwwwwwwww",
    "tab_album": "WWWWWWWWWW|WBBBBBBYYW|WBBBBBBYYW|WBBBBBBBBW|WBBVBBBBBW|WBVVVBBVBW|WVVVVVVVVW|WvvvvvvvvW|WWWWWWWWWW|wwwwwwwwww",
    "tab_wardrobe": ".AAA..AAA.|AAAAYYAAAA|AAAAAAAAAA|AA.AAAA.AA|...AAAA...|...GGGG...|..AAAAAA..|..AAAAAA..|.AAAAAAAA.|.aaaaaaaa.",
    "tab_villa": "....RR....|...RRRR.SS|..RRRRRRSS|.RRRRRRRRS|RRRRRRRRRR|.CCCCCCCC.|.CBBCCMMC.|.CBBCCMMC.|.CCCCCMMC.|.cccccmmc.",
    "tab_isla": "...WW.....|..WWWW.WW.|.VVVVVVWWV|VVVVVVVVVV|GGGGGGGGYY|GGGGGGGYYY|.GGGGGGYY.|BB.GGYY.BB|.BBB..BBB.|...BBBB...",
    "reloj": "MMMMMMMMMM|.W......W.|.WGGGGGGW.|..WGGGGW..|...WGGW...|...W.GW...|..W..G.W..|.W..GG..W.|.WGGGGGGW.|mmmmmmmmmm",
    "notas": ".CCCCCCCC.|.CCCCCCCC.|.CssssssC.|.CCCCCCCCO|.CssssCCOO|.CCCCCCOO.|.CsssCOO..|.CCCCOOC..|.CCCCKCCC.|.cccccccc.",
    "ambiente": "...WWWW...|..WWWWWW..|.WWWWWWWW.|WWWWWWWWWW|WWWWWWWWWw|.wwwwwwww.|.B..B..B..|B..B..B...|..B..B..B.|.B..B..B..",
    "tamano": "SSSSSSSSSS|S........S|S........S|S........S|S........S|S...GGGGGG|S...GYYYYG|S...GYYYYG|SSSSGYYYYG|....gggggg",
    "candado": "...WWWW...|..WW..WW..|..W....W..|..W....W..|.GGGGGGGG.|.GGGKKGGg.|.GGGKKGGg.|.GGGGKGGg.|.GGGGGGGg.|.gggggggg.",
    "hecho": "..VVVVVV..|.VVVVVVVV.|VVVVVVVWWV|VVVVVVWWWV|VWWVVWWWVV|VWWWWWWVVV|VVWWWWVVVv|vVVWWVVVvv|.vvvvvvvv.|..vvvvvv..",
    "mezcla": "...WWWW...|....WW....|....WW....|...W..W...|...W..W...|..W.V..W..|.WVVVVVVW.|.WVVYVVVW.|.WvvvvvvW.|..wwwwww..",
    "objetivo": ".G........|.GRRRR....|.GRRRRRRR.|.GRRWRRRR.|.GRRRRRRR.|.GrrrrRRR.|.G...rrrr.|.G........|.G........|GGG.......",
    "duda": "..WWWWWW..|.WW....WW.|.WW....WW.|.......WW.|.....WWW..|....WW....|....WW....|..........|....WW....|....ww....",
    "siege": "SS.SSSS.SS|SS.SSSS.SS|SSSSSSSSSS|.SsSSSSsS.|.SSSSSSSS.|.SSSKKSSS.|.sSKKKKSs.|.SSKKKKSS.|.SSKKKKSS.|ssssssssss",
    "res_coin": "...GGGG...|..GYYGGG..|.GYYGGGGg.|GYYGgYGGGg|GYGGgYGGGg|GYGGgYGGGg|GGGGgYGGgg|.GGGGGGgg.|..GGGggg..|...gggg...",
    "res_bag": "...M..M...|..MMMMMM..|...GGGG...|..MMMMMm..|.MCMMMMMm.|MCMMMMMMMm|MCMMGGMMMm|MMMMGGMMmm|.MMMMMMmm.|..mmmmmm..",
    "res_star": "....GG....|....GG....|...YYGG...|GGGYYGGGGG|.GYYGGGGg.|..GYGGGg..|..GGGGGg..|.GGGggGgg.|.GGg..ggg.|.g......g.",
}
CASILLAS = {
    "casilla": "ssssss|sKKKKs|sKKKKs|sKKKKs|sKKKKs|ssssss",
    "casilla_si": "GGGGGG|GKKKYG|GKKYYG|GYKYKG|GKYKKG|GGGGGG",
}
ESTACIONES = {                                              # 6x6: caben junto al nombre
    "season_spring": ".PP.PP|PPPPPP|.PGGP.|.PGGP.|PPPPPP|PP.PP.",
    "season_summer": "G.GG.G|.YYYY.|GYYGGG|GYGGGG|.GGGG.|G.GG.G",
    "season_autumn": "...OO.|.OOOOO|OOoOOO|OOOoOo|.OOOo.|m.....",
    "season_winter": "B.BB.B|.BWWB.|BWWWWB|BWWWWB|.BWWB.|B.BB.B",
}


def glifo(txt):
    f = txt.split("|"); h, w = len(f), len(f[0])
    assert all(len(q) == w for q in f), txt
    a = np.zeros((h + 2, w + 2, 4), np.uint8)
    for j, q in enumerate(f):
        for i, c in enumerate(q):
            if c != ".":
                a[j + 1, i + 1] = rgb(COL[c])
    s = np.pad(a[..., 3] > 0, 1)
    b = (s[:-2, 1:-1] | s[2:, 1:-1] | s[1:-1, :-2] | s[1:-1, 2:]) & (a[..., 3] == 0)
    a[b] = rgb(K)
    return a


# ── iconos grandes: los mismos volúmenes que los muebles del juego ───────

def grandes():
    sys.path.append(str(RAIZ / "tools/objetos"))
    from estaciones import cofre
    from iconos import rollo
    from motor import Obj

    def puesto():
        o = Obj(sombra=False, cara=18)
        o.B(0, 0, 0, 24, 9, 10, "madera", tex="tv").B(0, 9, 0, 26, 2, 12, "clara")
        for x in (-11, 11):
            o.B(x, 10, 0, 2, 13, 2, "madera")
        for i in range(6):
            x = -12.5 + i * 5
            o.B(x, 20, 1, 5, 5, 13, "blanco" if i % 2 else "rojo").E(x, 19.6, 7.4, 2.5, 2.4, 1.6, "blanco" if i % 2 else "rojo")
        for x, m in ((-7, "violeta"), (0, "verde"), (7, "azul")):
            o.E(x, 13.4, 3, 2.6, mat=m).C(x, 15.4, 3, 1, 2, "crema")
        return o

    def pergamino():
        o = Obj(sombra=False, cara=4).B(0, 2, 0, 16, 20, 1.6, "crema", r=.3)
        for y in (1.6, 22):
            o.C(0, y, .6, 2.4, 20, "crema", eje="x")
        for y, w in ((17.4, 9), (14, 10), (10.6, 7)):
            o.B(-.5, y, 1, w, 1.4, .6, "tierra", r=.1)
        return o.C(4.6, 6, 1.4, 3, 1.6, "rojo", eje="z")

    def libros():
        o = Obj(sombra=False, cara=20)
        for i, (m, w, dx, a) in enumerate((("azul", 24, 0, 0), ("rojo", 22, -1, 6), ("violeta", 21, 1, -7))):
            y = i * 7
            o.B(dx, y, 0, w, 6.4, 15, m, r=.8, ry=a).B(dx + 1, y + 1.3, .8, w - 1, 3.8, 15, "crema", r=.3, ry=a)
            o.B(dx - w * .3, y - .1, .4, 2, 6.7, 15.6, "oro", r=.2, ry=a)
        return o

    def castillo():
        o = Obj(sombra=False, cara=16).B(0, 0, 0, 18, 15, 8, "piedra", tex="ladrillo")
        for x in (-10, 10):
            o.C(x, 0, 1, 5, 20, "piedra", tex="ladrillo")
            for k in (-3.4, 0, 3.4):
                o.B(x + k, 20, 4 - abs(k) * .5, 2.2, 3.4, 2.4, "piedra", r=.2)
        for x in (-4, 0, 4):
            o.B(x, 15, 3, 2.4, 3, 2.4, "piedra", r=.2)
        o.C(0, 6, 4, 3.6, 1.6, "negro", eje="z").B(0, 0, 4, 7.2, 6, 1.6, "negro").L((0, 14, 0), (0, 29, 0), .7, "madera")
        return o.B(4, 23, 0, 8, 5, .8, "rojo", r=.2)

    for n, o in {"inventory": cofre(), "commerce": puesto(), "orders": pergamino(), "archive": libros(), "siege": castillo()}.items():
        a = o.pinta(20, 20, 17, ancho=18, alto=18)
        y = np.where(a[..., 3] > 0)[0]
        a = np.roll(a, (19 - y.min() - y.max()) // 2, 0)
        guarda(a, UI / f"big/{n}.png")


# ── fuente del HUD ─────────────────────────────────────────────────────
# 5 puntos de alto y trazo de 1; solo mayúsculas (las minúsculas las repiten): con la
# ventana en mosaico el HUD baja a la mitad y una fuente más fina no se lee.
LETRAS = {
    "0": "111|101|101|101|111", "1": "11.|.1.|.1.|.1.|111", "2": "111|..1|111|1..|111", "3": "111|..1|.11|..1|111", "4": "101|101|111|..1|..1",
    "5": "111|1..|111|..1|111", "6": "111|1..|111|101|111", "7": "111|..1|..1|.1.|.1.", "8": "111|101|111|101|111", "9": "111|101|111|..1|111",
    "A": ".1.|101|111|101|101", "B": "11.|101|11.|101|11.", "C": ".11|1..|1..|1..|.11", "D": "11.|101|101|101|11.", "E": "111|1..|11.|1..|111",
    "F": "111|1..|11.|1..|1..", "G": ".11|1..|101|101|.11", "H": "101|101|111|101|101", "I": "111|.1.|.1.|.1.|111", "J": "..1|..1|..1|101|.1.",
    "K": "101|101|11.|101|101", "L": "1..|1..|1..|1..|111", "M": "1...1|11.11|1.1.1|1...1|1...1", "N": "1..1|11.1|1.11|1..1|1..1", "O": "111|101|101|101|111",
    "P": "11.|101|11.|1..|1..", "Q": ".1.|101|101|11.|.11", "R": "11.|101|11.|101|101", "S": ".11|1..|.1.|..1|11.", "T": "111|.1.|.1.|.1.|.1.",
    "U": "101|101|101|101|111", "V": "101|101|101|101|.1.", "W": "1...1|1...1|1.1.1|11.11|1...1", "X": "101|101|.1.|101|101", "Y": "101|101|.1.|.1.|.1.",
    "Z": "111|..1|.1.|1..|111", ".": ".|.|.|.|1", ",": ".|.|.|.|1|1", ":": ".|1|.|1|.", "·": ".|.|1|.|.", "/": "..1|..1|.1.|1..|1..", "+": "...|.1.|111|.1.|...",
    "-": "...|...|111|...|...", "×": "...|101|.1.|101|...", "%": "1.1|..1|.1.|1..|1.1", "!": "1|1|1|.|1", "¡": "1|.|1|1|1", "?": "11.|..1|.1.|...|.1.", "¿": ".1.|...|.1.|1..|.11",
    "(": ".1|1.|1.|1.|.1", ")": "1.|.1|.1|.1|1.", "'": "1|1|.|.|.", "—": "....|....|1111|....|....", "…": ".....|.....|.....|.....|1.1.1",
    "✓": "....1|...1.|1.1..|.1...|.....", "★": "..1..|11111|.111.|.1.1.|.....", "♥": "11.11|11111|.111.|..1..|.....", "→": "..1.|...1|1111|...1|..1.",
    "Á": "..1|...|.1.|101|111|101|101", "É": "..1|...|111|1..|11.|1..|111", "Í": "..1|...|111|.1.|.1.|.1.|111", "Ó": "..1|...|111|101|101|101|111",
    "Ú": "..1|...|101|101|101|101|111", "Ü": "1.1|...|101|101|101|101|111", "Ñ": "1111|....|1..1|11.1|1.11|1..1|1..1", " ": "..|..|..|..|..",
}


def fuente():
    """Un punto = 100 unidades y em = 1000: a cuerpo 30 cada punto mide 3."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    n = {c: f"g{ord(c):04x}" for c in LETRAS}
    cmap = {ord(c): g for c, g in n.items()} | {ord(c.lower()): g for c, g in n.items() if c.isalpha()}
    gl, met = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": (400, 0)}
    for c, d in LETRAS.items():
        p = TTGlyphPen(None); f = d.split("|")
        for j, q in enumerate(f):
            i = 0
            while i < len(q):                               # tramos horizontales: sin costuras entre puntos
                if q[i] == "1":
                    k = i
                    while k < len(q) and q[k] == "1":
                        k += 1
                    y = (4 - j + (2 if len(f) == 7 else 0)) * 100
                    p.moveTo((i * 100, y)); p.lineTo((i * 100, y + 100)); p.lineTo((k * 100, y + 100)); p.lineTo((k * 100, y)); p.closePath()
                    i = k
                else:
                    i += 1
        gl[n[c]] = p.glyph(); met[n[c]] = ((len(f[0]) + 1) * 100, 0)
    b = FontBuilder(1000, isTTF=True)
    b.setupGlyphOrder(list(gl)); b.setupCharacterMap(cmap); b.setupGlyf(gl)
    b.setupHorizontalMetrics({g: (w, b.font["glyf"][g].xMin if hasattr(b.font["glyf"][g], "xMin") else 0) for g, (w, _) in met.items()})
    b.setupHorizontalHeader(ascent=700, descent=-100); b.setupOS2(sTypoAscender=700, sTypoDescender=-100, usWinAscent=700, usWinDescent=100)
    b.setupNameTable({"familyName": "Emporio Pixel", "styleName": "Regular"}); b.setupPost()
    b.font["head"].created = b.font["head"].modified = 3800000000
    b.save(RAIZ / "godot/fonts/EmporioPixel.ttf")


if __name__ == "__main__":
    for n, a in MARCOS.items():
        guarda(a, UI / f"pixel/{n}.png")
    for n, t in (GLIFOS | CASILLAS | ESTACIONES).items():
        guarda(glifo(t), UI / (f"{n}.png" if n.startswith("res_") else f"glyph/{n}.png"))
    grandes(); fuente()
    from simbolos import simbolos
    simbolos()
    print(f"{len(MARCOS)} marcos, {len(GLIFOS | CASILLAS | ESTACIONES)} glifos, 5 iconos y la fuente")
