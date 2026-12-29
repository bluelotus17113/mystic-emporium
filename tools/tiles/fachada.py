"""El emporio visto desde fuera: tejado y fachada sur, en la misma vista 3/4 que la villa.

El lienzo empieza en el mundo (ORIGEN) y va a píxel de arte. La planta es la de las salas:
muro norte en NORTE, muro sur en SUR; la fachada sur baja hasta BASE. Las últimas filas,
de SUR a BASE, son también lo que asoma del muro cuando se ve el interior (`corte`).
"""
import numpy as np

from ciudad import CONTORNO, LUZ, MUROS, SILLAR, TEJADOS, VIGA, Pieza, hiedra, sillares, tejas, torre
from generar import azar, hx
from paredes import ORO, ROBLE, oscurece

MARGEN, ALTO = 24, 60
W, H = 1028 + 2 * MARGEN, ALTO + 220 + 16
ORIGEN = (-1875 - 2 * MARGEN, -220 - 2 * ALTO)
NORTE, SUR, BASE = ALTO, ALTO + 220, ALTO + 234
IZQ, DER, UNION = MARGEN, MARGEN + 1027, MARGEN + 554     # muros y tabique entre salas
ALERO = BASE - 54
CUMBRE = NORTE + 52
VENTANAS = [(IZQ + x - 11, IZQ + x + 11) for x in (72, 142, 412, 482)] + [(IZQ + 206, IZQ + 338)] \
    + [(UNION + a, UNION + b) for a, b in ((62, 146), (190, 210), (230, 250), (270, 290), (336, 420))]
PUERTA = (-300 - ORIGEN[0]) // 2
PUERTAS = ((IZQ + 280, 20, TEJADOS[1]), (PUERTA, 28, TEJADOS[2]))     # las del muro norte: taller y recepción
CAMINO = 40                                                           # lo que avanza la alfombra por la acera

LETRAS = {"M": "10001 11011 10101 10101 10001 10001 10001", "Y": "10001 10001 01010 00100 00100 00100 00100",
          "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
          "I": "111 010 010 010 010 010 111", "C": "01110 10001 10000 10000 10000 10001 01110",
          "E": "11111 10000 10000 11110 10000 10000 11111", "P": "11110 10001 10001 11110 10000 10000 10000",
          "O": "01110 10001 10001 10001 10001 10001 01110", "R": "11110 10001 10001 11110 10100 10010 10001",
          "U": "10001 10001 10001 10001 10001 10001 01110", " ": "000 000 000 000 000 000 000"}


def pega(p, q, cx, base, sombra=True):
    """Pone la pieza `q` en `p` con los pies en `base`; echa sombra hacia la derecha."""
    x0, y0 = int(cx - q.w // 2), int(base - q.h + 2)
    m = np.zeros_like(p.a); c = np.zeros_like(p.c)
    ys, xs = slice(max(y0, 0), min(y0 + q.h, p.h)), slice(max(x0, 0), min(x0 + q.w, p.w))
    m[ys, xs] = q.a[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    c[ys, xs] = q.c[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    if sombra:
        s = np.zeros_like(m); s[3:, 7:] = m[:-3, :-7]
        oscurece(p, s & p.a & ~m, .70)
    p.pon(m, c)


def faldon(p, x0, x1, tejado, s):
    """Tejado a cuatro aguas: faldón sur grande, norte corto y dos testeros."""
    a, b = x0 - 8, x1 + 8
    c0, c1 = a + 74, b - 74                                       # extremos de la cumbrera
    arriba, abajo = NORTE - 6, ALERO + 6
    x, y = p.x + .5, p.y + .5
    kn, ks = np.clip((CUMBRE - y) / (CUMBRE - arriba), 0, 1), np.clip((y - CUMBRE) / (abajo - CUMBRE), 0, 1)
    k = np.where(y < CUMBRE, kn, ks)
    izq, der = c0 - (c0 - a) * k, c1 + (b - c1) * k               # aristas
    todo = (x > a) & (x < b) & (y > arriba) & (y < abajo + 2 * np.sin(x / 5.5 * np.pi / 2) * .6)
    sur, norte = todo & (y >= CUMBRE) & (x >= izq) & (x <= der), todo & (y < CUMBRE) & (x >= izq) & (x <= der)
    oeste, este = todo & (x < izq), todo & (x > der)
    t = tejas(p.x, p.y, s)
    mancha = np.round(.7 * np.sin(p.x / 37 + np.sin(p.y / 19) * 2) * np.sin(p.y / 23 + p.x / 90))
    p.rampa(sur, t + mancha * (t > 0) + (ks < .12) - (ks > .93), tejado)
    p.rampa(norte, tejas(p.x, (p.y * 1.6).astype(int), s + 1) - 1, tejado)
    p.rampa(oeste, t + (t > 0), tejado); p.rampa(este, t - 1, tejado)
    for m in (np.abs(x - izq) < 2.6, np.abs(x - der) < 2.6):      # limas
        m &= todo; p.rampa(m, 3 - (p.y % 6 == 0) * 2, tejado)
    m = p.caja(c0 - 3, CUMBRE - 3, c1 + 3, CUMBRE + 3)            # cumbrera dorada
    p.rampa(m, 3 - (p.y > CUMBRE) * 1 - (p.x % 12 == 0) * 2 + (p.y < CUMBRE - 1), ORO); p.linea(m)
    for q in range(int(c0) + 20, int(c1) - 10, 48):
        r = np.abs(x - q) + np.abs(y - CUMBRE + 6) * .7
        p.pon(r < 5, CONTORNO); p.rampa(r < 3.6, 3 - (x > q), ORO)
    p.linea(todo)


def ventana_arco(p, cx, y0, w, h, escaparate=None):
    r = w / 2
    arco = lambda e: p.oval(cx, y0 + r, r + e, r + e) & (p.y < y0 + r) | p.caja(cx - r - e, y0 + r, cx + r + e, y0 + h + (e > 0))
    m = arco(4); p.rampa(m, 2 + ((p.x + p.y) // 5) % 2 + (p.x < cx - r) - (p.x > cx + r), SILLAR); p.linea(m)
    p.pon(arco(1), CONTORNO)
    vidrio(p, arco(0), cx, y0, h)
    for q in (np.abs(p.x + .5 - cx) < 1, p.y == int(y0 + h * .5)):
        p.pon(q & arco(0), VIGA[0])
    jardinera(p, cx - r - 4, cx + r + 4, y0 + h)


def vidrio(p, m, cx, y0, h):
    p.rampa(m, 1 + (p.y < y0 + h * .7) + (((p.x - cx) + (p.y - y0 - h * .4)) % 17 < 5), LUZ)


def jardinera(p, x0, x1, y):
    m = p.caja(x0, y, x1, y + 4); p.rampa(m, 2 - (p.y > y + 1), VIGA); p.linea(m)
    f = p.caja(x0 + 1, y - 3, x1 - 1, y) & (azar(p.x // 2, p.y // 2, 8) > .18); k = azar(p.x // 2, p.y // 2, 77)
    p.pon(f, hx("3b7d4f")[0]); p.pon(f & (k > .45), hx("63ab3e")[0]); p.pon(f & (k > .68), hx("f8a692")[0]); p.pon(f & (k > .86), hx("fdf0b8")[0])


def escaparate(p, x0, x1, toldo):
    """Luna grande con género dentro y toldo a rayas."""
    y0, y1 = ALERO + 14, BASE - 12
    m = p.caja(x0 - 3, y0 - 3, x1 + 3, y1 + 3); p.rampa(m, 2 + (p.y < y0) - (p.x > x1), ROBLE); p.linea(m)
    p.pon(p.caja(x0 - 1, y0 - 1, x1 + 1, y1 + 1), CONTORNO)
    vidrio(p, p.caja(x0, y0, x1, y1), x0, y0, y1 - y0)
    p.pon(p.caja(x0, y1 - 4, x1, y1), VIGA[1]); p.pon(p.caja(x0, y1 - 4, x1, y1 - 3), VIGA[2])
    for i, x in enumerate(range(x0 + 6, x1 - 4, 10)):                 # frascos a contraluz
        c = hx(["9d6dff", "4098aa", "df5235", "63ab3e", "c8507c"][i % 5])[0]
        q = p.oval(x, y1 - 7, 3.4, 3.4) | p.caja(x - 1, y1 - 13, x + 1, y1 - 9)
        p.pon(p.oval(x, y1 - 7, 4.3, 4.3) & (p.y < y1 - 3), CONTORNO); p.pon(q, c); p.pon(p.caja(x - 2, y1 - 9, x - 1, y1 - 7), hx("fdf0b8")[0])
    for x in (x0 + (x1 - x0) // 3, x0 + 2 * (x1 - x0) // 3):
        p.pon(p.caja(x, y0, x + 1, y1 - 14), VIGA[0])
    a, b = hx(toldo)[2], hx("fbf0d4")[0]
    ty = ALERO + 5
    u = (p.x - x0 + 6) % 10
    m = p.caja(x0 - 6, ty, x1 + 6, ty + 16) & (p.y < ty + 13 + 2.4 * np.sin(u / 10 * np.pi)) & (p.x >= x0 - 6 + (ty + 6 - p.y) * .4) & (p.x < x1 + 6 - (ty + 6 - p.y) * .4)
    p.pon(m, np.where(((p.x - x0 + 6) // 10 % 2)[..., None] == 0, a, b).astype(np.uint8))
    oscurece(p, m & (p.y > ty + 10), .84); p.linea(m)
    oscurece(p, p.caja(x0, ty + 16, x1, ty + 19), .72)


def buhardilla(p, cx, y, w=30, tejado=TEJADOS[0]):
    """Ventana que sale del faldón; `y` es donde apoya."""
    d = np.abs(p.x + .5 - cx); r = w / 2
    f = (d < r) & (p.y >= y - 24) & (p.y < y)
    sombra = (p.x > cx + r) & (p.x < cx + r + 8) & (p.y > y - 20) & (p.y < y + 3) & p.a
    oscurece(p, sombra, .68)
    p.rampa(f, 2 - (p.x > cx + r * .6) + (azar(p.x // 5, p.y // 3, 3) > .9), MUROS[0]); p.linea(f)
    for k in (-1, 1):
        p.rampa(p.caja(cx + k * (r - 2) - 2, y - 22, cx + k * (r - 2) + 1, y - 1), 1, VIGA)
    m = p.oval(cx, y - 11, 7.4, 8.4); p.pon(m, VIGA[0]); m = p.oval(cx, y - 11, 5.8, 6.8); vidrio(p, m, cx, y - 18, 14)
    p.pon(m & ((p.x == int(cx)) | (p.y == y - 11)), VIGA[1])
    g = (p.y >= y - 24 - r + d * .95) & (p.y < y - 15 - r + d * .95 + 3) & (d < r + 5)
    relleno = (p.y >= y - 24 - r + d * .95) & (p.y < y - 22) & (d < r); p.rampa(relleno & ~g, 2, MUROS[0])
    p.rampa(g, tejas(p.x, p.y, 5) + (p.x < cx) - (p.x > cx), tejado); p.linea(g)
    p.pon(p.oval(cx, y - 25 - r, 2.6, 2.6), CONTORNO); p.pon(p.oval(cx, y - 25 - r, 1.7, 1.7), hx(ORO)[3])


def claraboya(p, x0, y0, w, h):
    """Lucernario del taller: vidrio de color en el faldón."""
    m = p.caja(x0 - 3, y0 - 3, x0 + w + 3, y0 + h + 4); oscurece(p, p.caja(x0, y0 + h + 4, x0 + w + 8, y0 + h + 8) & p.a, .68)
    p.rampa(m, 3 - (p.y > y0 + h) * 2 - (p.x > x0 + w), ORO); p.linea(m); p.pon(p.caja(x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1), CONTORNO)
    c = p.caja(x0, y0, x0 + w, y0 + h); vidrio(p, c, x0, y0, h)
    k = ((p.x - x0) // 11 + (p.y - y0) // 11) % 3
    for i, col in ((1, "c89bff"), (2, "6dc2ca")):
        p.pon(c & (k == i), hx(col)[0])
    p.pon(c & (((p.x - x0) % 11 == 10) | ((p.y - y0) % 11 == 10)), VIGA[0])


def tiro(p, cx, base, w, alto):
    """Chimenea gorda de piedra sobre el tejado. Devuelve la boca."""
    x0, x1 = cx - w // 2, cx + w // 2
    s = np.zeros_like(p.a); s[:] = p.caja(x1, base - alto + 14, x1 + 11, base + 2); oscurece(p, s & p.a, .66)
    m = p.caja(x0, base - alto, x1, base); p.rampa(m, sillares(p.x, p.y, 5, 10, 6) + (p.x < x0 + 4) - (p.x > x1 - w * .3), SILLAR); p.linea(m)
    m = p.caja(x0 - 3, base - alto - 6, x1 + 3, base - alto + 2); p.rampa(m, 3 - (p.x > x1 - 4) - (p.y > base - alto - 1), SILLAR); p.linea(m)
    p.pon(p.caja(x0 + 2, base - alto - 4, x1 - 2, base - alto - 1), hx("35222a")[0])
    return cx, base - alto - 5


def rotulo(p, cx, y, texto):
    letras = [[list(f) for f in LETRAS[c].split()] for c in texto]
    w = sum(len(l[0]) + 1 for l in letras) - 1
    x = int(cx - w // 2)
    m = p.caja(x - 8, y - 5, x + w + 8, y + 13); p.rampa(m, 1 + (p.y % 6 == 0) - (p.y > y + 10), ROBLE); p.linea(m)
    b = p.caja(x - 7, y - 4, x + w + 7, y + 12) & ~p.caja(x - 5, y - 2, x + w + 5, y + 10); p.rampa(b, 3 - (p.y > y + 8), ORO)
    for l in letras:
        for j, f in enumerate(l):
            for i, v in enumerate(f):
                if v == "1":
                    p.c[y + 1 + j, x + i] = CONTORNO; p.c[y + j, x + i] = hx(ORO)[4 if j < 3 else 3]
        x += len(l[0]) + 1


def hastial(p, cx, w, tejado):
    """Cuerpo central de la recepción: hastial con rosetón, frasco y rótulo."""
    r, base, y1 = w / 2, BASE, ALERO - 4
    d = np.abs(p.x + .5 - cx); pico = y1 - 74
    linea = pico + (d / r) ** .86 * 74
    fondo = 34                                                    # el caballete huye hacia el norte
    tj = (d < r + 9) & (p.y >= linea - fondo) & (p.y < linea + 4)
    s = np.zeros_like(tj); s[6:, 10:] = tj[:-6, :-10]; oscurece(p, s & p.a & ~tj, .66)
    p.rampa(tj, tejas(p.x, (p.y - linea + 300).astype(int), 9) + (p.x < cx) - (p.x > cx), tejado); p.linea(tj)
    m = (d < r) & (p.y >= linea) & (p.y < base)
    p.rampa(m, 2 + (azar(p.x // 5, p.y // 3, 7) > .9) - (p.x > cx + r * .75), MUROS[0])
    for q in (np.abs(d - r + 3) < 2.4, (np.abs(p.y - y1 + 2) < 2.4), (np.abs(d - (p.y - pico) * .52) < 1.8) & (p.y < y1) & (p.y > pico + 34)):
        p.rampa(m & q, 1 + (p.x % 9 == 0), VIGA)
    z = m & (p.y >= SUR); p.rampa(z, sillares(p.x, p.y - SUR + 700, 9, 20, 7) + (p.y == SUR), SILLAR); p.pon(m & (p.y == SUR - 1), CONTORNO)
    canto = (d < r + 9) & (p.y >= linea - 2) & (p.y < linea + 6); p.rampa(canto, 3 - (p.x > cx) - (p.y > linea + 3), ORO); p.linea(canto)
    ry = pico + 38                                                # rosetón con el frasco de la casa
    p.rampa(p.oval(cx, ry, 17, 17), 2 + ((np.arctan2(p.y - ry, p.x - cx) * 3).astype(int) % 2), SILLAR); p.linea(p.oval(cx, ry, 17, 17))
    p.pon(p.oval(cx, ry, 14, 14), CONTORNO); vidrio(p, p.oval(cx, ry, 13, 13), cx, ry - 13, 26)
    q = p.oval(cx, ry + 3, 7.4, 6.6) | p.caja(cx - 2, ry - 8, cx + 3, ry); p.pon(q, hx("6e3aa0")[0]); p.pon(q & (p.y > ry + 2), hx("9d6dff")[0])
    p.pon(p.caja(cx - 3, ry - 11, cx + 4, ry - 8), hx(ROBLE)[3]); p.pon(p.caja(cx - 4, ry + 1, cx - 2, ry + 5), hx("e4ccff")[0]); p.linea(q)
    p.pon(p.oval(cx, pico - 3, 4.6, 4.6), CONTORNO); p.pon(p.oval(cx, pico - 3, 3.5, 3.5), LUZ[2])


def pinta():
    p = Pieza(W, H)
    # muros de la fachada: piedra en el taller, entramado en la recepción
    m = p.caja(IZQ, ALERO - 6, UNION, BASE); p.rampa(m, sillares(p.x, p.y + 3, 4, 16, 8) + (azar(p.x // 3, p.y // 2, 2) > .95), SILLAR)
    m = p.caja(UNION, ALERO - 6, DER, BASE); p.rampa(m, 2 + (azar(p.x // 5, p.y // 3, 6) > .9) - (azar(p.x // 4, p.y // 2, 7) > .93), MUROS[0])
    todo = p.caja(IZQ, ALERO - 6, DER, BASE)
    z = todo & (p.y >= SUR); p.rampa(z, sillares(p.x, p.y - SUR + 700, 9, 20, 7) + (p.y == SUR), SILLAR)   # zócalo corrido: es lo que asoma en el corte
    for x in [IZQ + q for q in (102, 182, 351, 440)] + [UNION + q for q in (44, 158, 318, 432)]:
        m = p.caja(x, ALERO, x + 7, SUR); p.rampa(m, 1 + (p.x < x + 2) - (p.x > x + 5) + (azar(p.x // 2, p.y // 6, 4) > .85), VIGA); p.linea(m)
    hiedra(p, p.caja(IZQ + 30, ALERO, IZQ + 62, BASE - 2) & (p.x - IZQ - 30 < 30 - (BASE - p.y) * .35), 7)
    hiedra(p, p.caja(DER - 60, ALERO, DER - 30, BASE - 2) & (DER - 30 - p.x < 34 - (BASE - p.y) * .4), 9)
    for x in (72, 142, 412, 482):                                 # ventanas del taller
        ventana_arco(p, IZQ + x, ALERO + 15, 22, 26)
    escaparate(p, IZQ + 206, IZQ + 338, TEJADOS[1])
    for a, b in ((62, 146), (336, 420)):
        escaparate(p, UNION + a, UNION + b, TEJADOS[2])
    oscurece(p, todo & (p.y < ALERO + 11), .68)                   # sombra del alero
    faldon(p, IZQ, UNION + 4, TEJADOS[0], 3); faldon(p, UNION - 4, DER, TEJADOS[0], 8)
    for cx, w, tj in PUERTAS:
        porche(p, cx, w, tj)
    bocas = [tiro(p, IZQ + 118, CUMBRE + 40, 34, 62), tiro(p, IZQ + 452, CUMBRE + 22, 20, 40), tiro(p, DER - 104, CUMBRE + 24, 20, 40)]
    claraboya(p, IZQ + 206, CUMBRE + 24, 54, 32); claraboya(p, IZQ + 284, CUMBRE + 24, 54, 32)
    for x in (96, 272, 448):
        buhardilla(p, IZQ + x, ALERO - 14)
    for x in (84, 396):
        buhardilla(p, UNION + x, ALERO - 14, tejado=TEJADOS[2])
    cx = UNION + 240
    hastial(p, cx, 132, TEJADOS[2])
    rotulo(p, cx, ALERO + 1, "MYSTIC EMPORIUM")
    for k in (-1, 0, 1):
        ventana_arco(p, cx + k * 40, ALERO + 21, 20, 20)
    pega(p, torre(11, 34, 58, TEJADOS[1], entrada=False), IZQ + 15, BASE); pega(p, torre(12, 34, 58, TEJADOS[1], entrada=False), DER - 15, BASE)
    pega(p, torre(14, 60, 122, TEJADOS[1], True, False), UNION + 2, BASE)
    return p.cierra(), bocas


def focos(bocas):
    """Luces y humo para fachada_emporio.gd, en mundo."""
    m = lambda x, y: (int(ORIGEN[0] + 2 * x), int(ORIGEN[1] + 2 * y))
    luz = [m((a + b) / 2, ALERO + 28) for a, b in VENTANAS] + [m(UNION + 240, ALERO - 40), m(IZQ + 233, CUMBRE + 40), m(IZQ + 311, CUMBRE + 40)]
    return luz, [m(*b) for b in bocas]


def porche(p, cx, w, tejado):
    """Tejadillo a dos aguas que sale del tejado hacia el norte, sobre una puerta."""
    r, y0, y1 = w // 2 + 8, NORTE - 20, NORTE + 16
    d = np.abs(p.x + .5 - cx)
    s = p.caja(cx + r, y0 + 8, cx + r + 7, y1 + 3); oscurece(p, s & p.a, .68)
    m = (d < r) & (p.y >= y0) & (p.y < y1 + (r - d) * .5)
    p.rampa(m, tejas(p.x, p.y, 4) + (p.x < cx) - (p.x > cx), tejado); p.linea(m)
    q = p.caja(cx - 2, y0 - 2, cx + 2, y1 + r // 2); p.rampa(q, 3 - (p.x > cx) - (p.y % 8 == 0), ORO); p.linea(q)
    q = p.caja(cx - r - 1, y0 - 2, cx + r + 1, y0 + 2); p.rampa(q, 3 - (p.y > y0), ORO); p.linea(q)
    p.pon(p.oval(cx, y0 - 3, 4, 4), CONTORNO); p.pon(p.oval(cx, y0 - 3, 2.8, 2.8), LUZ[2])


def umbral():
    """Escalón, alfombra y faroles delante de cada puerta. Va en el suelo y se ve siempre."""
    p = Pieza(W, CAMINO)
    for cx, w, _ in PUERTAS:
        r = w // 2 + 3
        e = p.caja(cx - r, CAMINO - 6, cx + r, CAMINO); p.rampa(e, 4 - (p.y > CAMINO - 5) * 2, SILLAR); p.linea(e)
        for k in (-1, 1):
            x = cx + k * (r + 6)
            p.rampa(p.caja(x - 1, 26, x + 2, CAMINO - 1), 1, VIGA)
            q = p.caja(x - 3, 18, x + 4, 27); p.pon(q, CONTORNO); p.rampa(p.caja(x - 1, 20, x + 2, 25), 2 + (p.x < x), LUZ)
            p.pon(p.caja(x - 2, 16, x + 3, 18), hx(ORO)[2])
    p.cierra()
    for cx, w, color in PUERTAS:                                  # la alfombra va sin contorno: es tela en el suelo
        r = w // 2 - 1; y0, y1 = 12, CAMINO - 6
        c = hx(color)
        m = p.caja(cx - r, y0, cx + r, y1); p.pon(m, c[1]); p.pon(m & (p.y % 3 == 0), (c[1] * .9).astype(np.uint8))
        d = np.minimum(np.minimum(p.x - cx + r, cx + r - 1 - p.x), p.y - y0)
        p.pon(m & (d == 1), hx(ORO)[2]); p.pon(m & (d == 0), c[0])
        q = np.abs(p.x + .5 - cx) + np.abs(p.y - (y0 + y1) / 2); p.pon((q < 6) & (q > 3.4), hx(ORO)[2])
        p.pon(p.caja(cx - r, y0 - 2, cx + r, y0) & (p.x % 2 == 0), hx(ORO)[1])
    return p


def corte(p):
    """Lo que asoma del muro sur con el tejado quitado."""
    q = Pieza(W, BASE + 2 - SUR); q.c = p.c[SUR:BASE + 2].copy(); q.a = p.a[SUR:BASE + 2].copy()
    q.pon((q.y == 0) & q.a, CONTORNO)
    return q
