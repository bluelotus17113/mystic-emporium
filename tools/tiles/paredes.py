"""Paredes, puertas y ventanas del Taller y la Recepción (vista 3/4, como la villa).

La geometría es la de siempre (suelo, puerta y ventanas en su sitio), porque de ella
dependen la zona donde se cuelgan cosas y los límites de cada sala.
"""
import numpy as np

from generar import azar, hx
from ciudad import CONTORNO, LUZ, SILLAR, TEJADOS, VIGA, Pieza, hiedra, sillares

ROBLE = "3a2430 5c3636 844f3c a9704a d09a62"
ORO = "7a3a28 b8662e e29a40 f6c964 fdf0b8"


def poste(p, x, y0, y1, w=8):
    m = p.caja(x, y0, x + w, y1)
    p.rampa(m, 2 + (p.x < x + 2) - (p.x >= x + w - 2) - (azar(p.x // 2, p.y // 6, 4) > .8), ROBLE); p.linea(m)
    for a, b, s in ((y0, y0 + 5, 0), (y1 - 7, y1, 1)):                 # capitel de roble y basa de piedra
        m = p.caja(x - 2, a, x + w + 2, b)
        p.rampa(m, 3 - (p.y >= b - 2) - (p.x > x + w - 1), SILLAR if s else ROBLE); p.linea(m)


def aplique(p, x, y):
    """Vela en brazo de forja, con su cerco de luz sobre la pared."""
    d = np.hypot(p.x - x, (p.y - y + 6) * 1.1)
    for r, k in ((15, .10), (10, .14), (6, .18)):
        m = p.a & (d < r); p.c[m] = (p.c[m] * (1 - k) + LUZ[2] * k).astype(np.uint8)
    p.pon(p.caja(x - 1, y, x + 2, y + 5), CONTORNO); p.pon(p.caja(x - 3, y, x + 4, y + 2), hx(ORO)[2]); p.pon(p.caja(x - 3, y, x + 4, y + 1), hx(ORO)[3])
    p.pon(p.caja(x - 1, y - 4, x + 2, y), hx("f6e4c0")[0]); p.pon(p.caja(x + 1, y - 4, x + 2, y), hx("cdb08c")[0])
    p.pon(p.oval(x + .5, y - 6.5, 1.8, 3), LUZ[1]); p.pon(p.oval(x + .5, y - 5.8, 1, 1.7), LUZ[3])


def estandarte(p, x, y, alto, tejado, dibujo):
    p.rampa(p.caja(x - 8, y, x + 9, y + 2), 3 - (p.y > y), ORO)
    d = np.abs(p.x - x)
    m = (d < 7) & (p.y >= y + 2) & (p.y < y + alto - (d < 4) * (4 - d))
    p.rampa(m, 2 + (p.x < x - 4) - (p.x > x + 3) - (p.x % 5 == 0) * (p.y > y + alto * .6), tejado)
    p.linea(m); p.pon(m & ((d == 5)) & (p.y < y + alto - 3), hx(ORO)[3])
    for j, f in enumerate(dibujo):
        for i, c in enumerate(f):
            if c == "o":
                p.c[y + 6 + j, x - len(f) // 2 + i] = hx(ORO)[4 if i < len(f) // 2 else 3]


def ventanal(p, cx, y0, w, h, cortina=None, planta=False):
    """Ventana en arco con vidriera, dovelas de piedra y alféizar."""
    r = w / 2
    arco = lambda e: p.oval(cx, y0 + r, r + e, r + e) & (p.y < y0 + r) | p.caja(cx - r - e, y0 + r, cx + r + e, y0 + h + min(e, 1))
    a = np.arctan2(p.y - y0 - r, p.x + .5 - cx)
    m = arco(4); p.rampa(m, 2 + (np.where(p.y < y0 + r, np.floor(a * 3.2), p.y // 5) % 2) + (p.x < cx - r) - (p.x > cx + r + 1), SILLAR); p.linea(m)
    p.pon(arco(1), CONTORNO)
    cielo = hx("3b4a8c 4b6cc0 6f9ce2 9cc8f0")
    m = arco(0); t = np.clip((p.y - y0) / h * 3.4 - .3, 0, 3)
    p.rampa(m, t, cielo)
    p.pon(m & (np.abs((p.x - cx) + (p.y - y0 - h * .55)) < 1.6), hx("d6ecfa")[0])           # reflejo
    p.pon(m & (np.abs((p.x - cx) + (p.y - y0 - h * .55) - 4) < .8), hx("b8d8f6")[0])
    cr = y0 + r * .72
    ros = p.oval(cx, cr, r * .5, r * .5)
    p.rampa(ros, 1 + ((a * 4 / np.pi).astype(int) % 2) * 1 + (p.y < y0 + r), "54307c 7440a8 9668d0 c4a0f0")
    p.pon(p.oval(cx, cr, 1.6, 1.6), hx(ORO)[3])
    aro = p.oval(cx, cr, r * .5 + 1, r * .5 + 1) & ~ros
    for q in (aro, m & (np.abs(p.x + .5 - cx) < .8) & (p.y > cr + r * .5), m & (p.y == int(y0 + h * .68)) & ~ros):
        p.pon(q, VIGA[0])
    if cortina:
        for k in (-1, 1):
            d = (p.x + .5 - cx) * k
            c = (d > r - 3 - np.abs(p.y - y0 - h * .62) * .16) & (d < r + 6) & (p.y >= y0 + 2) & (p.y < y0 + h + 2)
            p.rampa(c, 2 + (p.x % 4 == 0) - (p.x % 4 == 2), cortina); p.linea(c)
            p.pon(p.caja(cx + k * (r + 1) - 3, y0 + int(h * .62), cx + k * (r + 1) + 3, y0 + int(h * .62) + 2), hx(ORO)[3])
        p.rampa(p.caja(cx - r - 9, y0 - 1, cx + r + 9, y0 + 2), 3 - (p.y > y0), ORO)
    m = p.caja(cx - r - 6, y0 + h, cx + r + 6, y0 + h + 4); p.rampa(m, 4 - (p.y > y0 + h) * 2, SILLAR); p.linea(m)
    if planta:
        for i, (dx, c) in enumerate(((-8, "ac5648"), (7, "4098aa"))):
            q = p.caja(cx + dx - 2, y0 + h - 4, cx + dx + 3, y0 + h); p.pon(q, hx(c)[0]); p.pon(q & (p.x == cx + dx + 2), CONTORNO)
            f = p.oval(cx + dx + .5, y0 + h - 6, 3.2, 3); p.rampa(f, 1 + (p.x < cx + dx) + (p.y < y0 + h - 7), "2f6f57 459a58 74c060 c4e47c")
            p.pon(f & (azar(p.x, p.y, 31 + i) > .8), hx("f8a692 fdf0b8")[i])


def portada(p, cx, base, w, h, doble=False, hoja="4b2f33 753940 9a5038 bb6a42"):
    """Puerta grande en arco: dovelas, clave con gema, herrajes y escalón."""
    r = w / 2; y0 = base - h
    arco = lambda e: p.oval(cx, y0 + r, r + e, r + e) & (p.y < y0 + r) | p.caja(cx - r - e, y0 + r, cx + r + e, base)
    a = np.arctan2(p.y - y0 - r, p.x + .5 - cx)
    m = arco(5); p.rampa(m, 2 + np.where(p.y < y0 + r, np.floor(a * 3.5 + 20), p.y // 6) % 2 + (p.x < cx - r) - (p.x > cx + r + 2), SILLAR); p.linea(m)
    p.pon(arco(1), CONTORNO)
    m = arco(0); p.rampa(m, 2 - ((p.x - int(cx)) % 4 == 0) * 1 - (p.x > cx + r * .55) + (azar(p.x // 4, 1, 6) > .6), hoja)
    if doble:
        p.pon(m & (np.abs(p.x + .5 - cx) < 1), CONTORNO)
    for y in (y0 + int(h * .38), base - 8):                              # bandas de hierro
        p.rampa(m & (p.y >= y) & (p.y < y + 2), 2 - (p.y > y), "2f354f 454e74 6b75a0")
    for k in ((-1, 1) if doble else (1,)):
        x = cx + (k * 3 if doble else r - 4)
        p.pon(p.oval(x, base - h * .4, 1.8, 1.8), hx(ORO)[3])
    if not doble:                                                         # mirilla encendida
        q = p.oval(cx, y0 + r * .95, 3, 3); p.pon(p.oval(cx, y0 + r * .95, 4, 4), CONTORNO); p.rampa(q, 2 + (p.x < cx), LUZ)
    g = np.abs(p.x + .5 - cx) + np.abs(p.y + .5 - y0 + 1.6); p.pon(g < 5, CONTORNO); p.rampa(g < 4, 2 + (p.x < cx) - (p.y > y0), "3a2058 6e3aa0 9d6dff e4ccff")
    m = p.caja(cx - r - 7, base - 2, cx + r + 7, base + 3); p.rampa(m, 4 - (p.y > base - 1) * 2, SILLAR); p.linea(m)


def abrir(a, cx, base, w, h):
    """Recorta en la pared el hueco de la portada y devuelve la tira de la puerta:
    cuatro fotogramas, de cerrada a abierta, con las hojas plegándose a las jambas."""
    H, W = a.shape[:2]; p = Pieza(W, H); r = w / 2; y0 = base - h
    hueco = p.oval(cx, y0 + r, r, r) & (p.y < y0 + r) | p.caja(cx - r, y0 + r, cx + r, base - 3)
    hueco &= np.abs(p.x + .5 - cx) + np.abs(p.y + .5 - y0 + 1.6) >= 5              # la gema se queda en su sitio
    x0, x1, yy0, yy1 = int(cx - r), int(cx + r), int(y0), int(base - 3)
    hoja, m = a[yy0:yy1, x0:x1].copy(), hueco[yy0:yy1, x0:x1]
    n, tira = (x1 - x0) // 2, []
    for ancho in (n, n - 5, n - 9, 3):
        f = np.zeros_like(hoja)
        if ancho < n:                                                            # penumbra bajo el dintel
            f[:, :] = [*CONTORNO, 0]; f[:7, :, 3] = 90; f[7:10, :, 3] = 45
        k = np.arange(ancho) * n // ancho
        som = 1 - .13 * (n - ancho) / n * 2
        for lado in (0, 1):
            col = k if lado == 0 else 2 * n - 1 - k
            des = np.arange(ancho) if lado == 0 else 2 * n - 1 - np.arange(ancho)
            f[:, des] = hoja[:, col]; f[:, des, :3] = (f[:, des, :3] * som).astype(np.uint8)
            if ancho < n:
                f[:, des[-1], :3] = CONTORNO
        f[~m] = 0
        tira.append(f)
    a[hueco] = 0
    return np.hstack(tira)


def remate(p, m, x, y, r):
    """Canto superior de los muros que se ven desde arriba: losas claras."""
    p.rampa(m, np.where((x % 15 == 0) | (y % 15 == 0), 0, 2 + np.round((azar(x // 15, y // 15, 8) - .5) * 1.7)), r)


def pinta(a, nombre, fx0, fy0, fx1, fy1):
    """Dibuja todo lo que no es suelo. (fx0..fy1) = caja del suelo, inclusive."""
    H, W = a.shape[:2]
    taller = nombre == "taller"
    p = Pieza(W, H)
    puerta, ventanas = W // 2, ((111, 449) if taller else (98, 382))
    pared = p.caja(0, 0, W, fy0)
    if taller:
        p.rampa(pared, sillares(p.x, p.y + 3, 4, 16, 8) - (p.y < 9) + (azar(p.x // 3, p.y // 2, 2) > .95), "3c4468 565d85 6f78a2 8890b8 aab0d2")
        zoc = p.caja(0, fy0 - 9, W, fy0)
        p.rampa(zoc, sillares(p.x, p.y - fy0 + 709, 9, 22, 9) + (p.y == fy0 - 9), "343a57 454e74 5d668e 7b84ac a3a7c2"); p.pon(p.caja(0, fy0 - 10, W, fy0 - 9), CONTORNO)
    else:
        # papel con rombos sobre zócalo de roble
        d = np.abs((p.x + p.w) % 12 - 6) + np.abs((p.y + 4) % 12 - 6)
        p.rampa(pared, 2 + (d == 6) * -1 + (d < 2) * 2 - (p.y < 9), "3f1f42 5c2a50 7a3658 96486a c98a72")
        zoc = p.caja(0, fy0 - 15, W, fy0)
        u, v = p.x % 14, p.y - fy0 + 15
        t = 2 + ((v == 0) | (v == 4) & (u > 1) & (u < 12)) * 1 - ((u == 0) | (v == 13)) * 1 - ((v == 11) & (u > 1) & (u < 12)) - ((u == 12) & (v > 3))
        p.rampa(zoc, t, ROBLE); p.pon(p.caja(0, fy0 - 16, W, fy0 - 15), CONTORNO); p.rampa(p.caja(0, fy0 - 15, W, fy0 - 13), 4 - (p.y > fy0 - 15), ROBLE)
    # cornisa con canecillos
    m = p.caja(0, 0, W, 5); p.rampa(m, 3 - (p.y > 2) - (p.y > 3), ROBLE); p.pon(p.caja(0, 5, W, 6), CONTORNO)
    p.rampa(p.caja(0, 6, W, 8) & (p.x % 8 < 4), 1 + (p.x % 8 == 0), ROBLE)
    v0, v1 = ventanas
    postes = [fx0 + 1, (v0 + puerta) // 2 - 4, (v1 + puerta) // 2 - 4, fx1 - 8]
    for x in postes:
        poste(p, x, 4, fy0)
    for x in ventanas:
        ventanal(p, x, 9, 24, 22, None if taller else TEJADOS[2], planta=taller)
    portada(p, puerta, fy0 - 2, 22 if taller else 28, 31, doble=not taller)
    luna = [".ooo.", "oo...", "o....", "oo...", ".ooo."]; est = ["..o..", ".ooo.", "ooooo", ".ooo.", "..o.."]
    if taller:
        estandarte(p, puerta - 32, 9, 24, TEJADOS[0], est); estandarte(p, puerta + 32, 9, 24, TEJADOS[0], luna)
        hiedra(p, p.caja(fx0 + 12, 8, fx0 + 24, 30) & (p.x - fx0 + p.y * .6 < 29), 7)
        hiedra(p, p.caja(fx1 - 23, 8, fx1 - 9, 26) & (fx1 - p.x + p.y * .7 < 29), 9)
    for x in (v0 - 34, v0 + 34, v1 - 34, v1 + 34) if taller else (puerta - 34, puerta + 34, v0 - 36, v1 + 36):
        aplique(p, x, 22)
    p.rampa(p.caja(0, fy0 - 2, W, fy0), 1 - (p.y == fy0 - 1), ROBLE)          # rodapié
    # muros laterales e inferior, vistos por su canto
    r = "3c4468 5d668e 7b84ac 989fc2 bcc2de" if taller else "4a2c34 70443c 8f5a48 b07a5c d2a07a"
    for m, (ex, ey) in ((p.caja(0, fy0 - 3, fx0, H), (0, 5)), (p.caja(fx1 + 1, fy0 - 3, W, H), (3, 5)), (p.caja(0, fy1 + 1, W, H), (7, H - fy1 - 1 - 15))):
        remate(p, m, p.x + ex, p.y + ey, r)
    for m, k in ((p.caja(fx0 - 2, fy0 - 3, fx0, fy1 + 3), 1), (p.caja(fx1 + 1, fy0 - 3, fx1 + 3, fy1 + 3), 3), (p.caja(fx0 - 2, fy1 + 1, fx1 + 3, fy1 + 3), 3)):
        p.rampa(m, k, ROBLE)
    for m in (p.caja(fx0 - 3, fy0 - 3, fx0 - 2, fy1 + 4), p.caja(fx1 + 3, fy0 - 3, fx1 + 4, fy1 + 4), p.caja(fx0 - 3, fy1 + 3, fx1 + 4, fy1 + 4)):
        p.pon(m, CONTORNO)
    for x in (0, W - 1):
        p.pon(p.x == x, CONTORNO)
    p.pon((p.y == 0) | (p.y == H - 1), CONTORNO)
    for x, y in ((0, H - 14), (W - 14, H - 14), (0, fy0 - 4), (W - 14, fy0 - 4)):          # remates de esquina
        m = p.caja(x, y, x + 14, y + 14); p.rampa(m, 3 + (p.y < y + 3) - (p.x > x + 10) - (p.y > y + 10), r); p.linea(m)
        q = np.abs(p.x + .5 - x - 7) + np.abs(p.y + .5 - y - 7); p.pon(q < 4.4, CONTORNO); p.rampa(q < 3.2, 2 + (p.x < x + 7), ORO if not taller else "3a2058 6e3aa0 9d6dff e4ccff")
    m = ~p.caja(fx0, fy0, fx1 + 1, fy1 + 1)
    a[m, :3] = p.c[m]; a[m, 3] = 255
    return a
