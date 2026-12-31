#!/usr/bin/env python3
"""Suelos, paredes y entorno de Mystic Emporium, por código.

    python3 tools/tiles/generar.py [--salida DIR]      (por defecto, godot/art)

Mismo método que los personajes: volúmenes con la luz arriba a la izquierda y
rampas cortas. Los suelos NO llevan contorno: dibujaría la rejilla.
Para cambiar un material se toca su función, nunca el PNG.
"""
import argparse
import pathlib

import numpy as np
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parents[2]
ORIG = RAIZ / "art_sources/tiles/originals"
N = 16


def hx(s):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], np.uint8)


def azar(a, b=0, s=0):
    """Ruido determinista 0..1 sobre enteros."""
    a, b = np.atleast_1d(np.asarray(a, np.int64)), np.atleast_1d(np.asarray(b, np.int64))
    n = (a * 73856093) ^ (b * 19349663) ^ (s * 83492791)
    n = ((n ^ (n >> 13)) * 1274126177) & 0x7FFFFFFF
    n = ((n ^ (n >> 15)) * 1103515245) & 0x7FFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def malla(w=N, h=N):
    y, x = np.mgrid[0:h, 0:w]
    return x, y


def liso(c, w=N, h=N):
    return np.broadcast_to(hx(c)[0], (h, w, 3)).copy()


def sello(a, filas, x, y, /, **col):
    """Estampa un dibujo; envuelve por los bordes para que tesele."""
    h, w = a.shape[:2]
    for j, f in enumerate(filas):
        for i, c in enumerate(f):
            if c != ".":
                a[(y + j) % h, (x + i) % w] = hx(col[c])[0]


# ── volúmenes ────────────────────────────────────────────────────────────

def celdas(x, y, cw, ch, jit=.5, per=None, s=0, traba=.5):
    """Piedras de Voronoi en hiladas. Devuelve (azar por piedra, canto, luz)."""
    fy = np.floor(y / ch).astype(int)
    d1 = np.full(x.shape, 1e9); d2 = d1.copy()
    ident = np.zeros(x.shape); lx = d1 * 0; ly = d1 * 0
    for dj in (-1, 0, 1):
        cy = fy + dj
        off = (cy % 2) * traba
        fx = np.floor(x / cw - off).astype(int)
        for di in (-1, 0, 1):
            cx = fx + di
            hx_, hy_ = (cx % per[0], cy % per[1]) if per else (cx, cy)
            px = (cx + off + .5 + (azar(hx_, hy_, s + 1) - .5) * jit) * cw
            py = (cy + .5 + (azar(hx_, hy_, s + 2) - .5) * jit) * ch
            ax, ay = (x + .5 - px) / cw, (y + .5 - py) / ch
            d = np.hypot(ax, ay)
            mas = d < d1
            d2 = np.where(mas, d1, np.minimum(d2, d))
            ident = np.where(mas, azar(hx_, hy_, s + 3), ident)
            lx, ly = np.where(mas, ax, lx), np.where(mas, ay, ly)
            d1 = np.where(mas, d, d1)
    return ident, d2 - d1, -(lx * .8 + ly)


def piedras(x, y, rampa, junta, cw, ch, borde=.14, varia=1.0, vol=1.6, **k):
    r = hx(rampa); m = len(r) - 1
    ident, canto, luz = celdas(x, y, cw, ch, **k)
    t = m / 2 + (ident - .5) * varia * 1.6 + np.where(np.abs(luz) > .24, np.sign(luz), 0) * vol * .6
    a = r[np.clip(np.round(t), 0, m).astype(int)]
    a[canto < borde] = hx(junta)[0]
    return a


def aparejo(x, y, rampa, junta, w, h, traba=.5, varia=1.0, s=0, per=None, chaflan=True):
    """Losas/ladrillos rectos: canto claro arriba e izquierda, oscuro abajo y derecha."""
    r = hx(rampa); m = len(r) - 1
    f = y // h
    des = (np.floor((f % 2) * traba * w)).astype(int)
    c = (x + des) // w
    lx, ly = (x + des) % w, y % h
    hc, hf = (c % per[0], f % per[1]) if per else (c, f)
    t = m / 2 + (azar(hc, hf, s) - .5) * 2 * varia
    t = np.round(t) + ((ly == 0) | (lx == 0)) - ((ly == h - 2) | (lx == w - 2))
    a = r[np.clip(t, 0, m).astype(int)]
    j = (ly == h - 1) | (lx == w - 1)
    if chaflan:                                   # esquinas romas
        j |= ((lx == 0) | (lx == w - 2)) & ((ly == 0) | (ly == h - 2))
    a[j] = hx(junta)[0]
    return a


def tablas(x, y, rampa, junta, alto, largo, s=0, per=None, nudos=.12):
    """Tablones: tono por tabla, canto claro arriba, veta larga y algún nudo."""
    r = hx(rampa); m = len(r) - 1
    f, ly = y // alto, y % alto
    des = (azar(f % per[1] if per else f, 0, s + 5) * largo).astype(int)
    c = (x + des) // largo
    lx = (x + des) % largo
    if per:
        c = c % per[0]
    ff = f % per[1] if per else f
    t = np.round(m / 2 + (azar(c, ff, s) - .5) * 1.7)
    veta = azar((x + des) // 7 % (N * 99 if not per else 99), y if not per else y % N, s + 7) > .86
    t = t - (veta & (ly > 0)) + (ly == 0)
    a = r[np.clip(t, 0, m).astype(int)]
    kx = (azar(c, ff, s + 9) * (largo - 12)).astype(int) + 5
    if nudos:
        hay = azar(c, ff, s + 11) < nudos
        a[hay & (np.abs(lx - kx) <= 2) & (ly == alto // 2)] = hx(junta)[0]
        a[hay & (np.abs(lx - kx) <= 1) & (np.abs(ly - alto // 2) == 1)] = r[0]
    a[(ly == alto - 1) | (lx == largo - 1)] = hx(junta)[0]
    return a


# ── hierba ───────────────────────────────────────────────────────────────

VERDE = dict(b="63ab3e", d="3b7d4f", c="c8d45d", m="539a42")
BOSQUE = dict(b="3b7d4f", d="2f5753", c="63ab3e", m="346d4c")
OTONO = dict(b="d9a03a", d="ab5130", c="f0c060", m="c98c31")
UMBRA = dict(b="539a42", d="346d4c", c="8fbf4a", m="478a42")
SECA = dict(b="cbb763", d="9a8440", c="f8e0a0", m="b9a453")
MATA = ["c...c", "cc.cc", ".dcd.", "..d.."]
BRIZNA = ["c.c", "dcd"]
SOMBRA = [".mmm.", "mmmmm", ".mmm."]
FLORON = [".pp.", "pyyp", "pyyp", ".pp.", ".dd."]
FLOR = [".p.", "pyp", ".p.", ".d."]


def hierba(p, matas=(), briznas=(), sombras=(), flores=()):
    a = liso(p["b"])
    for x, y in sombras:
        sello(a, SOMBRA, x, y, m=p["m"])
    for x, y in briznas:
        sello(a, BRIZNA, x, y, c=p["c"], d=p["d"])
    for x, y in matas:
        sello(a, MATA, x, y, c=p["c"], d=p["d"])
    for x, y, c in flores:
        sello(a, FLOR, x, y, p=c, y="f0c060", d=p["d"])
    return a


def campo(p):
    return hierba(p, [(2, 2), (9, 9)], [(11, 3), (3, 11)], [(8, 1), (1, 8)])


def variantes(p):
    """Celdas de pradera que casan entre sí: ningún dibujo toca el borde. Las cuatro últimas, macizos."""
    trebol = hierba(p, sombras=[(3, 5), (8, 7)])
    for x, y in ((4, 4), (9, 6), (6, 9)):
        sello(trebol, [".c.", "cdc", ".d."], x, y, c=p["c"], d=p["d"])
    canto = hierba(p, briznas=[(3, 3)])
    sello(canto, [".cb.", "cbbs", "ssss"], 8, 8, c="f5ffe8", b="dfe0e8", s="a3a7c2")

    def macizo(flores, matas):
        a = hierba(p, matas)
        for x, y, c in flores:
            sello(a, FLORON, x, y, p=c, y="f0c060", d=p["d"])
        return a
    return [liso(p["b"]), hierba(p, briznas=[(4, 6)]), hierba(p, briznas=[(3, 3), (10, 10)]),
            hierba(p, [(6, 6)], [(2, 11)]),
            hierba(p, flores=[(3, 3, "f8a692"), (9, 8, "f8a692")], briznas=[(10, 3)]),
            hierba(p, flores=[(8, 4, "f5ffe8"), (3, 9, "f5ffe8")]), trebol, canto,
            macizo([(1, 2, "f8a692"), (9, 8, "f5ffe8")], [(10, 2)]), macizo([(8, 1, "c79bf2"), (3, 9, "ffd196")], [(11, 10)]),
            macizo([(5, 5, "f5ffe8"), (11, 11, "f8a692")], [(1, 11)]), macizo([(2, 6, "c79bf2")], [(9, 3), (9, 11)])]


# ── terrenos sueltos ─────────────────────────────────────────────────────

GUIJA = ["ll.", "lbs", ".ss"]


def tierra(b, d, l, s=1):
    x, y = malla()
    a = piedras(x, y, f"{d} {b} {b} {b}", b, 8, 8, borde=0, jit=.8, per=(2, 2), s=s, varia=.6, vol=0)
    for i, (px, py) in enumerate(((2, 3), (10, 1), (6, 9), (12, 11))):
        sello(a, GUIJA if i % 2 else ["l.", "ss"], px, py, l=l, b=b, s=d)
    return a


def dunas(b, d, l):
    x, y = malla()
    v = (y + np.round(1.6 * np.sin(x * 2 * np.pi / N) + .8 * np.sin(x * 4 * np.pi / N + 1))).astype(int) % 8
    a = liso(b)
    corta = (x + (y // 8) * 7) % N < 11
    a[(v == 2) & corta] = hx(l)[0]
    a[(v == 3) & corta] = hx(d)[0]
    return a


def nieve(mata=False):
    x, y = malla()
    v = np.sin(x * 2 * np.pi / N + 1) + np.sin(y * 2 * np.pi / N) + .6 * np.sin((x + y) * 2 * np.pi / N * 2)
    r = hx("cfdcee e6eff7 e6eff7 f8fcff")
    a = r[np.digitize(v, [-1.3, 0, 1.2])]
    for p in ((4, 4), (12, 10)):
        a[p[1], p[0]] = 255
    if mata:
        sello(a, MATA, 2, 9, c="63ab3e", d="3b7d4f"); sello(a, BRIZNA, 10, 3, c="63ab3e", d="3b7d4f")
    return a


def hielo():
    a = liso("a9dcea")
    x, y = malla()
    v = (x + y) % N
    a[(v < 3)] = hx("c3eaf2")[0]
    a[(v == 5) & (y % 8 < 5)] = hx("e6eff7")[0]
    sello(a, ["d....", ".dd..", "...d.", "...dd"], 8, 9, d="6dc2ca")
    return a


def lava():
    x, y = malla()
    ident, canto, luz = celdas(x, y, 8, 8, jit=.7, per=(2, 2), s=4)
    a = hx("52333f 753027")[(luz > .15).astype(int)]
    for lim, c in ((.34, "ab5130"), (.24, "df5235"), (.15, "ff8933"), (.07, "f8e0a0")):
        a[canto < lim] = hx(c)[0]
    return a


def grietas():
    x, y = malla()
    return piedras(x, y, "d29a5c dcab6c e8bb84", "b07a45", 8, 8, borde=.1, jit=.9, per=(2, 2), s=9, varia=1, vol=0)


AGUA = dict(b="52b9fe", c="a8e4ff", d="3f9fe4")
HONDO = dict(b="3a7fc0", c="5aa3dc", d="326fae")


def agua(p, f=0):
    """Fotograma 0 = calma. El rizo nunca toca el borde: las celdas van desfasadas."""
    a = liso(p["b"])
    rizo = [None, (["ccc"], ["cc"]), ([".ccc.", "c.d.c"], ["cccc"]), (["cc..cc", ".dddd."], ["c..c", ".dd."])][f]
    if rizo:
        sello(a, rizo[0], 4, 4, **p); sello(a, rizo[1], 9, 11, **p)
    return a


# ── transiciones ─────────────────────────────────────────────────────────

DIRS = ["N", "S", "E", "W", "NE", "NW", "SE", "SW", "iNE", "iNW", "iSE", "iSW"]


def transicion(d_a_color, margen=4):
    """12 celdas (cantos, esquinas, rincones) a partir de la distancia al borde.

    Se montan por cuadrantes de 8 px, así que la ondulación es la misma función en
    todas y vale 0 en los empalmes.
    """
    x, y = malla()
    R = 4.0
    onda = lambda v: np.array([0, 0, 1, 1, 1, 1, 0, 0, 0, 0, -1, -1, 0, 0, 0, 0])[v]
    dist = {"N": y - margen - onda(x), "S": N - 1 - y - margen - onda(x),
            "W": x - margen - onda(y), "E": N - 1 - x - margen - onda(y)}
    out = {}
    for n in DIRS:
        k = n.lstrip("i")
        if len(k) == 1:
            d = dist[k]
        else:
            u, v = dist[k[0]] + .5, dist[k[1]] + .5
            if n[0] == "i":
                d = np.maximum(u, v) - .5              # solo asoma fuera por el rincón
            else:
                d = np.where((u < R) & (v < R), R - np.hypot(R - u, R - v), np.minimum(u, v)) - .5
        out[n] = d_a_color(np.round(d).astype(int), x, y)
    return out


def bandas(dentro, fuera, orilla, *cortes):
    """`fuera` manda hasta la distancia `orilla`; cada corte es (hasta dónde, color)."""
    def f(d, x, y):
        a = dentro.copy()
        for lim, c in reversed(cortes):
            a[d < lim] = hx(c)[0]
        a[d < orilla] = fuera[d < orilla]
        return a
    return f


def transiciones():
    t = lambda *a: transicion(bandas(*a))
    pra, ver = liso(VERDE["b"]), campo(VERDE)
    return {
        "orilla": t(pra, liso(AGUA["b"]), -2, (-1, "7fcdff"), (0, "f5ffe8"), (1, "d9a877"),
                    (3, "f4dfbd"), (4, "e8bb84"), (5, VERDE["m"])),
        "hondo": t(liso(HONDO["b"]), liso(AGUA["b"]), 0, (2, "469cdf")),
        "senda": t(pra, TERRENO["path"](), 0, (1, "8f5f43"), (2, VERDE["d"]), (3, VERDE["m"])),
        "grass_dirt": t(ver, TERRENO["dirt"](), 0, (1, "52333f"), (2, "3b7d4f"), (3, "c8d45d")),
        "grass_path": t(ver, TERRENO["path"](), 0, (1, "8f5f43"), (2, "3b7d4f"), (3, "c8d45d")),
    }


# ── catálogo ─────────────────────────────────────────────────────────────

def ladrillo():
    x, y = malla()
    return aparejo(x, y, "ab5130 c4643a d9804c ee9e57", "753027", 8, 4, per=(2, 4), varia=.7, s=3, chaflan=False)


def empedrado(r="656e97 868db0 a3a7c2 c6c9da", j="404973", s=2, cw=8, ch=4):
    x, y = malla()
    return piedras(x, y, r, j, cw, ch, borde=.17, jit=.3, per=(2, 4), s=s, varia=.7, vol=1)


def cueva():
    x, y = malla()
    return piedras(x, y, "3c3a4c 4a475a 595569", "2b2a38", 8, 8, borde=.12, jit=.8, per=(2, 2), s=6, vol=.9)


TERRENO = {
    "cave_floor": cueva, "desert_cracked": grietas, "path_brick": ladrillo, "path_cobble": empedrado,
    "dirt": lambda: tierra("bb8153", "966040", "e8bb84"),
    "dirt_dark": lambda: tierra("6f4a35", "523428", "956447", 3),
    "path": lambda: tierra("dcb07a", "bb8a58", "f4dfbd", 5),
    "dry_grass": lambda: campo(SECA), "grass_autumn": lambda: campo(OTONO), "grass_dark": lambda: campo(BOSQUE),
    "grass_flowers": lambda: hierba(VERDE, [(10, 1)], [(2, 1)], [(5, 6)], [(3, 5, "f8a692"), (10, 8, "f5ffe8"), (5, 11, "ffd196")]),
    "ice": hielo, "lava": lava, "snow": nieve, "snow_grass": lambda: nieve(True),
    "sand": lambda: dunas("f2b57c", "d9935c", "ffd9a8"), "sand_beach": lambda: dunas("f4dfa8", "dcbf82", "fff3cf"),
    "water": lambda: agua(AGUA, 2), "water_deep": lambda: agua(HONDO, 2),
}


def ajedrez():
    x, y = malla()
    p = ((x // 8 + y // 8) % 2).astype(bool)
    a = np.where(p[..., None], hx("404973")[0], hx("e9ebee")[0])
    lx, ly = x % 8, y % 8
    a[p & ((lx == 0) | (ly == 0))] = hx("656e97")[0]; a[p & ((lx == 7) | (ly == 7))] = hx("2f354f")[0]
    a[~p & ((lx == 0) | (ly == 0))] = hx("ffffff")[0]; a[~p & ((lx == 7) | (ly == 7))] = hx("bfc2d3")[0]
    return a


def alfombra(b, d, l, oro="f0c060"):
    x, y = malla()
    a = liso(b)
    a[(x + y) % 2 == 0] = hx(b)[0]
    a[(y % 2 == 1) & (x % 4 == (y // 2 % 2) * 2)] = hx(d)[0]         # punto tejido
    m = np.abs(x - 7.5) + np.abs(y - 7.5)
    a[np.abs(m - 8) < .6] = hx(l)[0]                                    # rombos enlazados
    a[m < 3.1] = hx(oro)[0]; a[m < 1.1] = hx(d)[0]
    e = np.minimum(x, 15 - x) + np.minimum(y, 15 - y)
    a[e < 2] = hx(oro)[0]
    return a


def hexagonos():
    x, y = malla()
    a = piedras(x, y, "4fa4b8 5cb3c1 6dc2ca", "2f5753", 8, 8, borde=.16, jit=0, per=(2, 2), s=5, varia=1.2, vol=0)
    junta = (a == hx("2f5753")[0]).all(2)
    a[~junta & np.roll(junta, 1, 0)] = hx("a8f0dc")[0]          # canto claro de cada hexágono
    a[~junta & np.roll(junta, -1, 0)] = hx("3f8fa0")[0]
    return a


def cesteria():
    """Ladrillo a cesta: parejas tumbadas y de pie."""
    x, y = malla()
    de_pie = ((x // 8 + y // 8) % 2).astype(bool)
    u, v = np.where(de_pie, y % 8, x % 8), np.where(de_pie, x % 8, y % 8)
    r = hx("a8544a bd6a62 cf8273 e09c88")
    t = 1 + (azar(x // 8 + 2 * (y // 8), v // 4, 8) > .5) + (v % 4 == 0) - (u == 6)
    a = r[np.clip(t, 0, 3)]
    a[(v % 4 == 3) | (u == 7)] = hx("753940")[0]
    return a


def tablero(r, j, s):
    """Tres tablas de 5, 5 y 6 px con la testa a distinta altura."""
    x, y = malla()
    f = np.digitize(y, [5, 10]); ly = y - np.array([0, 5, 10])[f]; al = np.array([5, 5, 6])[f]
    rr = hx(r); t = np.array([1, 2, 1])[f] + (ly == 0)
    t = t - ((azar(((x + f * 5) % N) // 5, y, s) > .78) & (ly > 0))
    a = rr[np.clip(t, 0, 3)]
    a[(ly == al - 1) | (x == np.array([3, 11, 6])[f])] = hx(j)[0]
    return a


def marmol(r, j, veta):
    x, y = malla()
    a = aparejo(x, y, r, j, 16, 16, traba=0, varia=0)
    sello(a, ["v......", ".vv....", "...v...", "...vv..", ".....vv"], 3, 4, v=veta)
    sello(a, ["vv", "..v"][:1], 11, 3, v=veta)
    return a


def mosaico():
    x, y = malla()
    a = aparejo(x, y, "404973 4a3f86 6e3aa0", "2f354f", 4, 4, traba=0, varia=.9, per=(4, 4), s=3, chaflan=False)
    m, q = np.abs(x - 7.5) + np.abs(y - 7.5), np.maximum(np.abs(x - 7.5), np.abs(y - 7.5))
    est = np.minimum(np.abs(x - 7.5), np.abs(y - 7.5)) * 2.2 + q < 7.6
    a[est | (q < 3)] = hx("ee9e57")[0]
    a[(est | (q < 3)) & (x + y < 15)] = hx("f8e0a0")[0]
    a[m < 2.1] = hx("9d6dff")[0]; a[(np.minimum(x, 15 - x) + np.minimum(y, 15 - y)) < 2] = hx("6dc2ca")[0]
    return a


def tatami():
    x, y = malla()
    a = hx("d9c27a e6d493")[((x // 2 + y) % 2)]
    a[y % 4 == 3] = hx("c9ae66")[0]
    a[(y == 0) | (y == 15)] = hx("3b7d4f")[0]
    a[(y == 1)] = hx("b39a55")[0]
    a[((y == 0) | (y == 15)) & (x % 4 == 1)] = hx("c8d45d")[0]
    return a


SUELO = {
    "adoquin": lambda: aparejo(*malla(), "6b4a57 85606b 9d7680 b8939a", "4a303c", 8, 8, per=(2, 2), varia=.8, s=2),
    "ajedrez": ajedrez,
    "alfombra_azul": lambda: alfombra("4a62b8", "404973", "6d8be0"),
    "alfombra_roja": lambda: alfombra("c23b4e", "8f2947", "e0626a"),
    "arenisca": lambda: aparejo(*malla(), "c98a60 dba073 e8b688 f6cda3", "a0674a", 16, 8, per=(1, 2), varia=.5, s=1),
    "hexagonal": hexagonos, "ladrillo": cesteria,
    "madera_clara": lambda: tablero("d09a62 deae74 ebc48c f6dcae", "a87446", 1),
    "madera_oscura": lambda: tablero("4b2f33 5d3c3c 714b45 8a5f52", "35222a", 2),
    "marmol": lambda: marmol("d3d5e2 e9ebf0 f8faf8", "b4b7cc", "cdd0df"),
    "marmol_oscuro": lambda: marmol("272b42 343a57 4a5273", "1f1d25", "656e97"),
    "mosaico_arcano": mosaico,
    "piedra": lambda: piedras(*malla(), "7d83a6 9499b8 aaaecb c6c9da", "565d85", 8, 8, borde=.12, jit=.7, per=(2, 2), s=12),
    "tatami": tatami,
}


# ── interiores ───────────────────────────────────────────────────────────

def suelo_sala(n, x, y):
    """La recepción: 1 baldosa de barro, 2 damero crema y miel, 3 mármol crema con taco de oro."""
    P = 20
    lx, ly, par = x % P, y % P, (x // P + y // P) % 2
    canto = ((lx == 0) | (ly == 0)) * 1 - ((lx == P - 2) | (ly == P - 2))
    ruido = (azar(x // 3, y // 2, 7) > .93) * 1
    if n == 1:
        r = hx("b9805a c8916a d6a37a e4b88e")
        s = r[np.clip(1 + (azar(x // P, y // P, 4) > .55) + canto - ruido, 0, 3)]
        s[(lx == P - 1) | (ly == P - 1)] = hx("9a6a4e")[0]
        return s
    if n == 2:
        a, b = hx("d8bd92 e6cfa6 f0dfbc f8edd2"), hx("b98a58 c99a66 d6ab78 e4c090")
        t = np.clip(1 + canto - ruido, 0, 3)
        s = np.where((par == 0)[..., None], a[t + (par == 0) * 0], b[t])
        s[(lx == P - 1) | (ly == P - 1)] = hx("a87f58")[0]
        return s
    r = hx("dccdb4 ebdfca f5ecdb fdf8ec")
    s = r[np.clip(1 + par + canto, 0, 3)]
    hay = azar(x // P, y // P, 5) < .2                    # una losa de cada cinco lleva veta
    s[hay & np.isin(lx - ly - np.round(np.sin(ly * .7) * 1.5), [2, 3]) & (lx > 3) & (lx < 16)] = r[0]
    s[(lx == P - 1) | (ly == P - 1)] = hx("c8b498")[0]
    u, v = (lx + 1 + P // 2) % P - P // 2, (ly + 1 + P // 2) % P - P // 2
    d = np.abs(u) + np.abs(v)
    s[d <= 3] = hx("b8662e")[0]; s[d <= 2] = hx("e29a40")[0]; s[(d <= 1) & (u + v <= 0)] = hx("fdf0b8")[0]
    return s


def suelo_taller(n, x, y):
    """El taller: 1 tablas viejas con polvo, 2 tablas enceradas, 3 espiga de roble con taco."""
    if n == 1:
        s = tablas(x, y, "8f6547 9a7050 a67c5a b08866", "6b4a38", 10, 78, s=3)
        k = azar(x // 4, y // 2, 11) + azar(x // 14, y // 7, 12)
        s[k > 1.74] = hx("b7a08a")[0]                      # pelusa
        return s
    if n == 2:
        return tablas(x, y, "a9713f b87f4b c68e58 d6a26b", "8a5a3a", 10, 78, s=3)
    A, L = 12, 44                                           # espiga: tramos en zigzag
    col = x // L
    v = y + np.where(col % 2 == 0, x % L, L - 1 - x % L) // 2
    r = hx("99603c a56a42 ae7349 b87d51 c48a5c")
    t = 1 + np.round(azar(col, v // A, 8) * 2) + (v % A == 1) * .6 - (azar(x // 5, v, 9) > .9)
    s = r[np.clip(np.round(t), 0, 4).astype(int)]
    s[(v % A == 0) | (x % L == 0)] = hx("8a5438")[0]
    return s


def interior(nombre, nivel=1):
    """Suelo de la sala (la caja sale del original) y paredes de paredes.py."""
    a = np.array(Image.open(ORIG / f"{nombre}_background.png").convert("RGBA"))
    H, W = a.shape[:2]
    cod = a[..., 0].astype(int) << 16 | a[..., 1].astype(int) << 8 | a[..., 2]
    taller = nombre == "taller"
    suelo = np.isin(cod, [0xb57e48, 0xb07a44, 0xa9713d, 0xa06a3a, 0x6e4522, 0x8a5a30] if taller
                    else [0xb7b3c0, 0x8f8b9c, 0xd8d4e0])
    f, c = np.where(suelo)
    suelo[f.min():f.max() + 1, c.min():c.max() + 1] = True
    x, y = malla(W, H)
    if taller:
        s = suelo_taller(nivel, x, y)
    else:
        s = suelo_sala(nivel, x, y)
    fy = np.where(suelo)[0].min()
    import paredes
    fx0, fx1 = np.where(suelo)[1].min(), np.where(suelo)[1].max()
    fy1 = np.where(suelo)[0].max()
    a = paredes.pinta(a, nombre, fx0, fy, fx1, fy1)
    a[suelo, :3] = s[suelo]
    if taller and nivel == 3:                              # cenefa de nogal con filete de oro
        d = np.minimum(np.minimum(x - fx0, fx1 - x), np.minimum(y - fy, fy1 - y))
        for q, c in ((suelo & (d < 9), "6e3f30"), (suelo & (d < 8), "7c4a36"), (suelo & ((d == 3) | (d == 6)), "c98a3c"), (suelo & ((d == 4) | (d == 5)), "5c3230")):
            a[q, :3] = hx(c)[0]
    # la pared pesa sobre el suelo: sombra de contacto en dos pasos, y un filo a los lados
    for z, k in ((y < fy + 9, .88), (y < fy + 4, .84), (x < fx0 + 3, .86)):
        z = suelo & z
        a[z, :3] = (a[z, :3] * np.array([k, k, min(1, k + .05)])).astype(np.uint8)
    return a


CAJA_SALA = (14, 46, 466, 208)
CAJA_TALLER = (14, 46, 546, 208)


def solo_suelo(a, caja=CAJA_SALA):
    """La caja del suelo de una sala, sin paredes (el juego la vuelve a colocar encima)."""
    x0, y0, x1, y1 = caja
    return a[y0:y1, x0:x1]


# ── guardar ──────────────────────────────────────────────────────────────

def guarda(a, ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(ruta, optimize=True)


def a18(t):
    """Los suelos construibles miden 18: la celda de 16 y un px de solape por lado."""
    i = (np.arange(18) - 1) % N
    return t[i][:, i]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=pathlib.Path, default=RAIZ / "godot/art")
    p.add_argument("--sin-ciudad", action="store_true")
    o = p.parse_args()
    env, mi, fon = o.salida / "sprites/environment", o.salida / "tiles/minish", o.salida / "sprites/tiles"
    for n, f in TERRENO.items():
        guarda(a18(f()), env / f"deco_terreno_{n}.png")
    for n, f in SUELO.items():
        guarda(a18(f()), env / f"decoration_suelo_{n}.png")

    # patio: atlas de pradera y de transiciones, más los sueltos con su nombre de siempre
    guarda(np.hstack(variantes(VERDE)), mi / "pradera.png")
    tr = transiciones()
    for n in ("orilla", "hondo", "senda"):
        guarda(np.vstack([np.hstack([tr[n][d] for d in DIRS[i:i + 4]]) for i in (0, 4, 8)]), mi / f"{n}.png")
    for n, f in TERRENO.items():
        guarda(f(), mi / f"{n}.png")
    for i in range(4):
        guarda(agua(AGUA, i), mi / f"water_{i}.png")
    v, u = variantes(VERDE), variantes(UMBRA)
    acan = aparejo(*malla(), "6b3f4a 8e4d57 a5636a bd6a62", "52333f", 8, 8, per=(2, 2), varia=.9, s=7)
    extra = {"grass": v[1], "grass2": v[3], "grass_flowers": v[4], "grass_dark": u[1], "water_deep": liso(HONDO["b"]),
             "stone": SUELO["piedra"](), "floor_stone": SUELO["marmol"](), "floor_wood": SUELO["madera_clara"](),
             "floor_wood_dark": SUELO["madera_oscura"](), "floor_carpet_red": SUELO["alfombra_roja"]()}
    extra |= {f"shore_{d}": tr["orilla"][d] for d in "NSEW"}
    extra |= {f"grass_path_{d}": tr["grass_path"][d] for d in "NSEW"}
    extra |= {f"grass_dirt_{d}": tr["grass_dirt"][d] for d in DIRS[:8]}
    extra |= {f"cliff_{n}": acan for n in ("bottom", "face", "face_BL", "face_BR", "face_TL", "face_TR")}
    extra |= {f"cliff_{n}": campo(VERDE) for n in ("top", "top_TL", "top_TR")}
    for n, a in extra.items():
        guarda(a, mi / f"{n}.png")
    guarda(np.tile(agua(AGUA, 2), (2, 2, 1)), mi / "water.png")
    guarda(interior("taller"), fon / "taller_background.png")
    sala = interior("recepcion")
    import paredes
    guarda(paredes.abrir(sala, sala.shape[1] // 2, 44, 28, 31), env / "puerta_recepcion.png")   # base = la de portada()
    guarda(sala, fon / "recepcion_background.png")
    for n in (2, 3):                                     # las otras dos salas: solo cambia el suelo
        guarda(solo_suelo(interior("recepcion", n)), fon / f"sala_suelo_{n}.png")
        guarda(solo_suelo(interior("taller", n), CAJA_TALLER), fon / f"taller_suelo_{n}.png")
    import fachada
    import vida
    fuera = fachada.pinta()[0]
    for n, q in (("emporio_fachada", fuera), ("emporio_corte", fachada.corte(fuera)), ("emporio_umbral", fachada.umbral())):
        guarda(np.dstack([q.c, q.a * 255]).astype(np.uint8), fon / f"{n}.png")
    for n, a in vida.todas().items():
        guarda(a, env / f"{n}.png")
    if not o.sin_ciudad:
        import ciudad
        import isla
        isla.escribe()
        villa, capa, guion, ruinas = ciudad.componer()
        guarda(villa, fon / "city_plot.png"); guarda(capa, fon / "city_capa.png")
        for n, a in ruinas.items():
            guarda(a, env / f"villa_ruina_{n}.png")
        if o.salida == RAIZ / "godot/art":
            (RAIZ / "godot/scripts/world/villa_datos.gd").write_text(guion)


if __name__ == "__main__":
    main()
