"""Estaciones de trabajo y muebles que hacen algo. `f` = fotograma (0..5)."""
from math import cos, pi, sin

import numpy as np

from motor import Obj, azar


def llama(o, x, y, z, s=1.0, f=0):
    """Lengua de fuego que baila con el fotograma."""
    for i, (dx, h) in enumerate(((-2.6, 5), (2.4, 5.6), (0, 8.5))):
        k = 1 + .22 * sin(f * pi / 3 + i * 2.1)
        v = .7 * sin(f * pi / 3 + i)
        o.C(x + dx * s, y, z + (.8 if i == 2 else 0), 2.3 * s, h * s * k, "fuego", r2=.3, red=.2,
            tex=lambda a, b, c, e=h * s * k: 1.4 - (b / e + .5) * 2.6, rz=v * 7)
    return o


def libros(o, x0, x1, y, z, h, s=0, d=5):
    """Fila de lomos de colores."""
    x, i = x0, s
    col = ["rojo", "azul", "violeta", "verde", "oro", "turquesa", "crema", "rosa"]
    while x < x1 - 1.6:
        w = min(2 + int(azar(i, 1)[0] * 2.4), x1 - x)
        a = h * (.72 + .28 * azar(i, 2)[0])
        o.B(x + w / 2, y, z, w - .15, a, d, col[int(azar(i, 3)[0] * 8)], r=.3, tex=lambda p, q, r, a=a: -1. * (np.abs(q - a * .22) < .6))
        x += w; i += 1
    return o


def caldero(f=0):
    o = Obj()
    for a in (-60, 60, 180):                                          # patas
        x, z = 9 * sin(a * pi / 180), 9 * cos(a * pi / 180)
        o.L((x, 6, z), (x * 1.25, .8, z * 1.25), 2, "caldero", 1.5)
    o.E(0, 13, 0, 15.5, 12, 15.5, "caldero")
    o.C(0, 19.5, 0, 14, 8, "caldero", quita=True)
    o.C(0, 9, 0, 12, 14, "caldero", quita=True)
    o.T(0, 20.5, 0, 13.4, 1.9, "caldero")
    o.T(0, 13.2, 0, 15.3, .8, "oro")
    for k in (-1, 1):
        o.T(k * 16.4, 15.5, 1, 3, .9, "oro", eje="z")
    remolino = lambda x, y, z: 1.3 * np.sin(np.hypot(x, z) * .9 - np.arctan2(z, x) * 2 + f * pi / 3) - 1.3
    o.C(0, 9, 0, 12.6, 9.6, "amatista", tex=remolino)
    for i in range(4):                                                # burbujas que suben y revientan
        k = (f / 6 + i * .27) % 1
        x, z = 7.5 * sin(i * 2.4 + 1), 5 * cos(i * 2.4 + 1)
        o.E(x, 18.6 + k * 3, z, .9 + 1.7 * k, mat="amatista")
    k = f / 6
    for i, x in enumerate((-6, 3, 8)):
        e = (k + i / 3) % 1
        o.D(x + sin(e * 6), 25 + e * 9, 0, ["ab", "ba"] if e < .6 else ["a"], a="c89bff", b="9d6dff")
    o.D(0, 11.5, 15.6, ["..o..", ".ooo.", "ooooo", ".ooo.", "..o.."], o="f6c964")
    return o


def forja(f=0):
    o = Obj()
    o.B(0, 0, 0, 40, 5, 24, "piedra", tex="ladrillo")
    o.B(0, 5, -1, 36, 24, 20, "ladrillo", tex="ladrillo")
    o.C(0, 14, 6, 9, 14, "ladrillo", eje="z", quita=True); o.B(0, 5, 6, 18, 9, 14, "ladrillo", quita=True)
    o.B(0, 5, 3, 18, 14, 1, "negro")
    for i in range(9):                                                # arco de dovelas
        a = i * pi / 8
        o.B(10.6 * cos(a), 14 + 10.6 * sin(a) - 1.8, 9.4, 3.6, 3.6, 2.4, "piedra", rz=0)
    o.B(-10.6, 5, 9.4, 3.6, 9, 2.4, "piedra", tex="th"); o.B(10.6, 5, 9.4, 3.6, 9, 2.4, "piedra", tex="th")
    o.B(0, 5, 7, 16, 2.4, 5, "tierra", tex="mota")
    llama(o, 0, 6.5, 8, 1.35, f)
    o.B(0, 29, 0, 40, 3.4, 24, "hierro")
    o.B(0, 32, -3, 24, 10, 14, "ladrillo", tex="ladrillo"); o.B(0, 42, -3, 17, 9, 11, "ladrillo", tex="ladrillo")
    o.B(0, 51, -3, 20, 3, 14, "hierro")
    # yunque y herramientas
    o.C(17, 0, 16, 4.4, 6, "oscura"); o.B(17, 6, 16, 5, 3, 4, "hierro"); o.B(16.4, 9, 16, 12, 3, 5.4, "hierro")
    o.L((-17, 1, 15), (-14, 17, 12), .9, "madera"); o.B(-14, 16, 12, 7, 3.6, 3.6, "hierro", rz=-10)
    return o


def escritorio():
    o = Obj()
    for x in (-13, 13):
        o.B(x, 0, 0, 5, 15, 12, "oscura", tex="veta")
    o.B(0, 6, -4, 22, 9, 2, "oscura"); o.B(0, 15, 0, 32, 3, 16, "madera", tex="tv")
    for x in (-13, 13):
        o.E(x, 9, 6.4, .9, mat="oro")
    o.B(-2, 18, 2, 13, .8, 9, "crema", ry=-6)
    o.D(-2, 19, 2, ["kkk.kkk", ".......", "kkkk.k.", ".......", "kk.kkk."], k="8f6a5c")
    o.C(9.5, 18, -2, 2.6, 4, "violeta"); o.L((9.5, 21, -2), (14, 31, -4), 1.1, "blanco", 1.7)
    o.B(-11.5, 18, -3, 6.5, 2.4, 5.5, "rojo"); o.B(-11.2, 20.4, -3, 5.6, 2.2, 5, "azul")
    o.C(-11.5, 22.6, -3, 1.4, 5, "crema"); o.E(-11.5, 29, -3, 1.2, 2, 1.2, "fuego")
    return o


def estanteria():
    o = Obj()
    o.B(0, 0, 0, 44, 62, 10, "madera", tex="tv")
    o.B(0, 4, 5, 38, 53, 10, "oscura", quita=True)
    o.B(0, 4, -3.6, 38, 53, 1, "oscura", tex="tv")
    o.B(0, 61, .6, 48, 4, 13, "madera"); o.B(0, 0, .6, 47, 4, 12, "madera")
    o.C(0, 62, 2, 7, 5, "madera", eje="z"); o.E(0, 65.5, 5, 2.6, mat="amatista")
    for i, y in enumerate((4, 17.4, 30.8, 44.2)):
        if i:
            o.B(0, y - 1.6, 1, 39, 1.9, 8, "clara")
        libros(o, -18.6, (4 if i % 2 else 18), y, 1.5, 11, s=i * 23 + 2)
        if i % 2:                                                     # un hueco con cosas
            if i == 1:
                o.E(11.5, y + 4.6, 2, 4, mat="cristal"); o.C(11.5, y, 2, 3, 1.6, "oro")
            else:
                o.C(9, y, 2, 2.6, 4, "turquesa"); o.C(9, y + 4, 2, 1, 2.4, "blanco"); o.C(15, y, 2, 2.4, 5, "rosa"); o.C(15, y + 5, 2, .9, 2, "blanco")
    return o


def cofre(oro=False):
    o = Obj()
    m = "madera"
    o.B(0, 0, 0, 25, 11, 15, m, tex="tv"); o.C(0, 11, 0, 7.6, 25, m, eje="x", tex=lambda x, y, z: -1. * ((np.arctan2(z, x) * 7.6 + 40) % 4 < .9))
    for x in (-10.6, 0, 10.6):
        o.B(x, 0, 0, 2.6, 11, 15.8, "oro" if oro else "hierro"); o.C(x, 11, 0, 8.1, 2.6, "oro" if oro else "hierro", eje="x")
    o.B(0, 10, 0, 26, 1.8, 16, "oro" if oro else "hierro")
    o.B(0, 7, 8, 5, 6, 1.6, "oro"); o.D(0, 9.6, 9, ["k", "k"], k="2b1b35")
    return o


def grimorio():
    """La mesa de encantar: 16×16, así que solo lo esencial."""
    o = Obj()
    o.B(0, 0, 0, 14, 4, 10, "violeta"); o.B(0, 4, 0, 14.5, 1.2, 10.5, "oro")
    for k in (-1, 1):
        o.B(k * 3.1, 5.6, 0, 6, 1.4, 8, "crema", rz=k * 12)
    o.D(0, 9, 0, ["kk...kk", ".......", "kk...kk"], k="7440a8")
    o.D(0, 15, 0, [".a.", "aba", ".a."], a="c89bff", b="f5ecff")
    return o


def silla(lado="down", s=1.0):
    """Silla de la sala de espera, del color que pide su sprite de siempre."""
    o = Obj()
    g = {"down": 0, "up": 180, "right": 90, "left": -90}[lado] * pi / 180
    R = lambda x, z: (x * cos(g) + z * sin(g), -x * sin(g) + z * cos(g))
    for x, z in ((-6, -5), (6, -5), (-6, 6), (6, 6)):
        a, b = R(x, z); o.C(a, 0, b, 1.3, 9, "madera")
    v = abs(sin(g)) > .5
    o.B(0, 8.5, 0, 15 if not v else 14, 2, 14 if not v else 15, "madera"); o.B(0, 10.2, 0, 12.5, 2.4, 12.5, "rojo", r=1.1)
    for x in (-6, 6):
        a, b = R(x, -6); o.C(a, 9, b, 1.4, 15, "madera"); o.E(a, 25, b, 1.7, mat="oro")
    a, b = R(0, -6)
    o.B(a, 14, b, 11 if not v else 2, 9, 2 if not v else 11, "rojo", r=.8, tex="silla"); o.B(a, 22, b, 13 if not v else 2.6, 2.6, 2.6 if not v else 13, "madera")
    return o


def circulo(f=0):
    """Círculo de invocación: losa con runas que se encienden por turno y algo que quiere asomar."""
    o = Obj()
    o.C(0, 0, 0, 21, 4, "piedra", tex="ladrillo").C(0, 4, 0, 18.5, 1.6, "oscura")
    o.T(0, 5.8, 0, 16.4, 1.2, "turquesa").T(0, 5.8, 0, 9.4, .9, "violeta")
    for i in range(6):                                                # estrella de seis puntas
        a, b = i * pi / 3 + pi / 6, (i + 2) * pi / 3 + pi / 6
        o.L((15.6 * cos(a), 5.8, 15.6 * sin(a)), (15.6 * cos(b), 5.8, 15.6 * sin(b)), .8, "cristal")
    for i in range(6):                                                # velas y cristales alternos
        a = i * pi / 3
        x, z = 18.4 * cos(a), 18.4 * sin(a)
        if i % 2:
            o.C(x, 4, z, 1.9, 6, "crema"); llama(o, x, 10, z, .42, f + i)
        else:
            o.C(x, 4, z, 2.4, 9 + 1.6 * sin(f * pi / 3 + i), "amatista", r2=.5)
    y = 17 + 1.6 * sin(f * pi / 3)
    o.E(0, y, 0, 5.4, mat="amatista", tex=lambda x, y, z: 1.4 * np.sin(np.arctan2(z, x) * 3 + y * .8 - f * pi / 3))
    o.T(0, y, 0, 8.4, .8, "oro", rx=22 * sin(f * pi / 3), rz=20)
    for i in range(3):
        e = (f / 6 + i / 3) % 1
        o.D(9 * cos(i * 2.1 + e * 3), 9 + e * 22, 9 * sin(i * 2.1 + e * 3), ["w"] if e > .6 else ["bw", "wb"], w="f5ecff", b="c89bff")
    return o


def observatorio(f=0):
    """Observatorio de interior: un telescopio de latón sobre peana, con su esfera armilar."""
    o = Obj()
    o.C(0, 0, 0, 20, 3.6, "piedra", tex="ladrillo").C(0, 3.6, 0, 16.5, 2, "azul").T(0, 5.4, 0, 14.6, .8, "oro")
    for i in range(3):                                                # trípode
        a = i * 2.1 + .5
        o.L((9 * sin(a), 5, 8 * cos(a)), (0, 21, 0), 1.7, "madera", 1.3)
    o.E(0, 22, 0, 3.6, mat="oro")
    A, B = np.array((-13., 15., 7.)), np.array((14., 39., -3.))        # el tubo, de tu ojo al cielo
    p = lambda k: tuple(A + (B - A) * k)
    o.L(p(0), p(.35), 2.5, "oscura", 2.7).L(p(.3), p(.68), 3.7, "oro", 4).L(p(.64), p(1), 5, "azul", 5.8)
    o.L(p(.62), p(.68), 5.8, "oro").L(p(.96), p(1.02), 6.6, "oro").E(*p(1.05), 5, mat="cristal")
    o.C(-12, 5, -6, 1.4, 14, "oro")                                   # esfera armilar que gira
    o.E(-12, 25, -6, 2.6, mat="fuego").T(-12, 25, -6, 6.6, .8, "oro", rx=24, rz=f * 30).T(-12, 25, -6, 6.6, .8, "turquesa", rx=90, ry=f * 30)
    o.B(12, 5, 9, 9, 2.2, 7, "violeta", ry=-14).B(12, 7.2, 9, 8, .9, 6.2, "crema", ry=-14)
    for i, (x, y) in enumerate(((-3, 43), (19, 25), (4, 46))):        # estrellas que parpadean
        o.D(x, y, 0, [".w.", "www", ".w."] if (f + i * 2) % 6 < 2 else ["w"], w="fbe8a8")
    return o


# ── lo que gana cada estación al mejorar: g = 1 (nivel 3) o 2 (nivel 5) ──────────

def corona(o, r, y, n=6, f=0, z=1.0):
    """Cristales que dan vueltas despacio alrededor."""
    for i in range(n):
        a = i * 2 * pi / n + f * 2 * pi / n / 6
        o.E(r * cos(a), y + 1.2 * sin(f * pi / 3 + i * 2), z * r * sin(a), 1.7, 3, 1.7, "amatista" if i % 2 else "cristal")


def tarima(o, r, z=0, mat="oro"):
    o.C(0, -3.4, z, r, 3.4, "piedra", tex="ladrillo").T(0, -.4, z, r - .6, .9, mat)


def caldero_mejor(g, f=0):
    o = caldero(f)
    o.T(0, 20.6, 0, 13.6, 2.3, "oro")
    o.T(0, 9, 0, 14.2, .9, "oro")
    if g == 1:
        for i in range(8):                                            # leña y brasas debajo
            a = i * pi / 4
            o.L((12 * cos(a), .6, 12 * sin(a)), (4 * cos(a), 2.6, 4 * sin(a)), 1.5, "madera")
        llama(o, -5, 1, 9, .8, f); llama(o, 5, 1, 9, .8, f + 2)
        return o
    tarima(o, 21)
    for i in range(3):
        llama(o, -8 + 8 * i, 0, 13 - 2 * (i != 1), .9, f + i * 2)
    for k in (-1, 1):                                                 # dos columnillas con cristal
        o.C(k * 19, 0, -5, 2.2, 21, "oro", r2=1.6); o.E(k * 19, 24 + sin(f * pi / 3 + k), -5, 2.6, 4, 2.6, "cristal")
    return o


def forja_mejor(g, f=0):
    o = forja(f)
    if g == 2:
        o.B(0, 29.4, 0, 40.6, 3.4, 24.4, "violeta"); o.B(0, 51.4, -3, 20.6, 3, 14.4, "violeta")
    for y, z, w in ((29, 12, 41.6), (32.2, 12, 41.6), (51, 4, 21.6), (54, 4, 21.6)):   # molduras
        o.B(0, y, z, w, 1.3, 1.4, "oro")
    for k in (-1, 1):                                                 # estandartes
        o.B(k * 16, 11, 9.6, 5.6, 15, .8, "violeta" if g == 2 else "rojo"); o.B(k * 16, 25.4, 9.8, 7, 1.4, 1.4, "oro")
        o.D(k * 16, 18, 10.4, [".o.", "ooo", ".o."], o="f6c964")
    if g == 2:                                                        # dos hogares arriba y un fuego azul de estrella
        for k in (-1, 1):
            o.B(k * 16, 32, -2, 6, 8, 9, "ladrillo", tex="ladrillo"); o.B(k * 16, 40, -2, 7.4, 1.8, 10.4, "oro")
            llama(o, k * 16, 41, 0, .75, f + k)
        o.C(0, 36, 5, 4.4, 2, "oro", eje="z"); o.E(0, 36.4, 6.4, 3, mat="cristal")
        o.D(0, 13, 13, [".c.", "cwc", ".c."] if f % 2 else ["..c..", ".cwc.", "cwwwc", ".cwc.", "..c.."], c="8cd6ff", w="f5ffff")
    return o


def escritorio_mejor(g, f=0):
    o = escritorio()
    o.B(0, 17.4, 0, 33, 1, 17, "oro"); o.B(-2, 18.4, 2, 13, .8, 9, "crema", ry=-6)
    o.D(-2, 19.4, 2, ["kkk.kkk", ".......", "kkkk.k.", ".......", "kk.kkk."], k="8f6a5c")
    o.B(0, 18, -8, 32, 10 + 4 * g, 4, "oscura", tex="tv"); o.B(0, 20, -6, 28, 6 + 4 * g, 3, "negro")
    libros(o, -13.6, 13.6, 20, -5.4, 8, s=5, d=3)
    if g == 2:
        o.B(0, 32, -8, 34, 2, 6, "oro")
        for k in (-1, 1):
            o.C(k * 13, 34, -8, 1.6, 4, "crema"); o.E(k * 13, 39.6, -8, 1.4, 2.4, 1.4, "fuego")
        o.E(0, 37, -7, 3.4, mat="cristal"); o.C(0, 33.4, -7, 2.6, 1.6, "oro")
    return o


def encantar(g=0, f=0):
    """La mesa de encantamiento: tapete, libro abierto y lo que va ganando."""
    o = Obj()
    o.C(0, -5, 0, 5, 14, "madera", r2=3); o.C(0, -5, 0, 8, 2.4, "madera")
    o.C(0, 7.4, 0, 12.6, 4.2, "violeta", r2=12); o.T(0, 7.8, 0, 12.4, .8, "oro" if g else "azul")
    for k in (-1, 1):
        o.B(k * 3.6, 12, 1, 7, 1.6, 9, "crema", rz=k * 12)
    o.D(0, 14.6, 1.4, ["kkk.kkk", ".......", "kk...kk"], k="7440a8")
    o.D(0, 22, 0, [".a.", "aba", ".a."], a="c89bff", b="f5ecff")
    if g:
        for k in (-1, 1):
            o.C(k * 9.6, 11.4, -4, 1.5, 6 + g, "crema"); o.E(k * 9.6, 20 + g, -4, 1.4, 2.4, 1.4, "fuego")
    if g == 2:
        o.C(0, -8, 0, 13, 3, "piedra", tex="ladrillo").T(0, -5.4, 0, 12.6, .9, "oro")
        o.T(0, 25, 0, 9, .8, "oro", rx=16); corona(o, 12.5, 27, 4, f)
    return o


def circulo_mejor(g, f=0):
    o = circulo(f)
    o.T(0, 4.6, 0, 20.4, 1.1, "oro")
    if g == 1:
        for i in range(0, 6, 2):
            a = i * pi / 3; o.C(18.4 * cos(a), 4, 18.4 * sin(a), 2.8, 15, "amatista", r2=.5)
        return o
    tarima(o, 25)
    for i in range(4):                                                # cuatro obeliscos
        a = i * pi / 2 + pi / 4; x, z = 22 * cos(a), 22 * sin(a)
        o.B(x, 0, z, 4.4, 19, 4.4, "piedra", ry=45); o.B(x, 19, z, 5.6, 1.6, 5.6, "oro", ry=45)
        o.E(x, 24 + sin(f * pi / 3 + i), z, 2, 3.2, 2, "cristal")
    return o


def observatorio_mejor(g, f=0):
    o = observatorio(f)
    o.T(0, 3.6, 0, 19.6, 1.2, "oro"); o.T(0, 5.8, 0, 9, .7, "turquesa")
    p = lambda k: (-13 + 27 * k, 15 + 24 * k, 7 - 10 * k)
    o.L(p(.44), p(.5), 5, "violeta").L(p(.8), p(.86), 6.6, "oro")
    if g == 2:
        tarima(o, 24)
        o.T(0, 27, 0, 23, .9, "oro", rx=20, rz=12)                    # planetas en su órbita
        for i, (r, m) in enumerate(((3.4, "fuego"), (2.6, "turquesa"), (3, "rosa"))):
            a = i * 2.1 + f * pi / 18
            v = Obj._loc((0, 0, 0), rx=20, rz=12)(np.eye(3)).T @ np.array([23 * cos(a), 0, 23 * sin(a)])
            o.E(v[0], 27 + v[1], v[2], r, mat=m)
    return o
