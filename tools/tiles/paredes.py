"""Paredes, puertas y ventanas del Taller y la Recepción (vista 3/4, como la villa).

La geometría es la de siempre (suelo, puerta y ventanas en su sitio), porque de ella
dependen la zona donde se cuelgan cosas y los límites de cada sala.
"""
import numpy as np
from PIL import Image

from generar import RAIZ, azar, hx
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
    p.pon(p.caja(x, y - 5, x + 1, y - 4), VIGA[0])                         # la llama la anima villa_viva.gd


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


def oscurece(p, m, k):
    p.c[m] = (p.c[m] * (np.array([k, k, min(1, k + .06)]))).astype(np.uint8)


def arco_ciego(p, x0, x1, y0, y1):
    """Hueco rebajado entre dos postes: dovelas claras, fondo en sombra y luz en el canto de abajo."""
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2
    techo = lambda e: y0 - e + 7 * np.clip(np.abs(p.x + .5 - cx) / (r + e), 0, 1) ** 2.6
    zona = lambda e: (np.abs(p.x + .5 - cx) < r + e) & (p.y >= techo(e)) & (p.y < y1)
    m = zona(4) & ~zona(0)
    k = np.where(p.y < y0 + 8, (p.x - x0) // 9, p.y // 7)
    p.rampa(m, 2 + k % 2 + (p.x < x0) - (p.x > x1), SILLAR)
    p.pon(m & np.where(p.y < y0 + 8, (p.x - x0) % 9 == 0, p.y % 7 == 0), hx(SILLAR)[0])
    p.linea(zona(4) & ~zona(0))
    d = zona(0)
    oscurece(p, d, .80)
    oscurece(p, d & (p.y < techo(0) + 4), .80); oscurece(p, d & (p.x < x0 + 3), .82)


def tornapunta(p, x, y, lado):
    """Codal curvo de roble entre el poste y la cornisa."""
    dx, dy = (p.x + .5 - x) * lado, p.y + .5 - y
    d = np.hypot(dx - 13, dy - 13)
    m = (d >= 11) & (d < 15.5) & (dx >= 0) & (dx < 13) & (dy >= 0) & (dy < 13)
    p.rampa(m, 2 + (d > 14) - (d < 12), ROBLE); p.linea(m)


def balda(p, x0, x1, y, cosas):
    """Estante con su género: (tipo, color) de izquierda a derecha."""
    x = x0 + 2
    for tipo, c in cosas:
        r = hx(c)
        if tipo == "libro":
            w, h = 3, 8 + (x * 7) % 3
            q = p.caja(x, y - h, x + w, y); p.pon(q, r[1]); p.pon(q & (p.x == x), r[2]); p.pon(q & (p.x == x + w - 1), r[0])
            p.pon(q & (p.y == y - h + 2), hx(ORO)[3]); x += w
        elif tipo == "frasco":
            q = p.oval(x + 3, y - 3.4, 3.4, 3.4) | p.caja(x + 2, y - 9, x + 4, y - 5)
            p.pon(p.oval(x + 3, y - 3.4, 4.2, 4.2) & (p.y < y), CONTORNO); p.pon(q, r[1]); p.pon(q & (p.y > y - 3), r[0])
            p.pon(p.caja(x + 1, y - 5, x + 2, y - 3), r[2]); p.pon(p.caja(x + 2, y - 10, x + 4, y - 8), hx(ROBLE)[3]); x += 8
        elif tipo == "bote":
            q = p.caja(x, y - 7, x + 6, y); p.pon(q, r[1]); p.pon(q & (p.x == x), r[2]); p.pon(q & (p.x == x + 5), r[0])
            p.pon(p.caja(x, y - 9, x + 6, y - 7), hx(ROBLE)[2]); p.pon(p.caja(x + 1, y - 5, x + 5, y - 2), hx("f6e4c0")[0]); x += 7
        else:
            x += 2
    m = p.caja(x0, y, x1, y + 3); p.rampa(m, 4 - (p.y > y), ROBLE); p.linea(m)
    oscurece(p, p.caja(x0 + 1, y + 3, x1 + 1, y + 5), .74)
    for q in (x0 + 3, x1 - 5):
        p.pon(p.caja(q, y + 3, q + 2, y + 6), hx(ROBLE)[1])


def herramientas(p, x, y):
    """Tabla con lo de la forja colgado: martillo, tenazas y sierra."""
    m = p.caja(x, y, x + 32, y + 21); p.rampa(m, 1 + (p.y % 7 == 0) + (azar(p.x // 6, p.y // 7, 3) > .6), ROBLE); p.linea(m)
    h = hx("454e74 7b84ac c6c9da")
    p.pon(p.caja(x + 7, y + 5, x + 9, y + 18), hx(ROBLE)[4]); p.pon(p.caja(x + 4, y + 4, x + 12, y + 8), h[1]); p.pon(p.caja(x + 4, y + 4, x + 12, y + 5), h[2])
    for k in (-1, 1):
        d = np.abs((p.x + .5 - x - 17) - k * np.abs(p.y - y - 9) * .32)
        p.pon((d < .9) & (p.y > y + 3) & (p.y < y + 18), h[1 if k < 0 else 2])
    p.pon(p.caja(x + 16, y + 9, x + 18, y + 11), hx(ORO)[3])
    q = (p.x >= x + 23) & (p.x < x + 29 - (p.y - y - 7) * .25) & (p.y > y + 7) & (p.y < y + 18)
    p.pon(q, h[2]); p.pon(q & (p.x == x + 23) & (p.y % 2 == 0), h[0]); p.pon(p.caja(x + 23, y + 4, x + 29, y + 8), hx(ROBLE)[4])


def manojos(p, x, y, colores):
    """Hierbas secándose en una cuerda, boca abajo."""
    n = len(colores)
    p.pon((np.abs(p.y - y - 2 * np.sin(np.clip((p.x - x) / (n * 9), 0, 1) * np.pi)) < .6) & (p.x >= x) & (p.x < x + n * 9), hx("cda67c")[0])
    for i, c in enumerate(colores):
        cx, cy = x + 5 + i * 9, y + 2 + (i % 2) * 2
        p.pon(p.caja(cx - 1, cy, cx + 1, cy + 4), hx("5a7a48")[0])
        d = np.abs(p.x + .5 - cx); m = (p.y >= cy + 3) & (p.y < cy + 14 - d) & (d < 1.2 + (p.y - cy - 3) * .45)
        p.pon((p.y >= cy + 2) & (p.y < cy + 15 - d) & (d < 2.2 + (p.y - cy - 3) * .45), CONTORNO)
        p.rampa(m, 2.4 * azar(p.x, p.y // 2, i + 5), c); p.pon(p.caja(cx - 2, cy + 3, cx + 2, cy + 4), hx("e29a40")[0])


def pizarra(p, x, y, w, h):
    """Encerado con la fórmula del día."""
    m = p.caja(x - 2, y - 2, x + w + 2, y + h + 2); p.rampa(m, 3 - (p.y > y + h - 1) - (p.x > x + w), ROBLE); p.linea(m)
    p.rampa(p.caja(x, y, x + w, y + h), 1 + (azar(p.x // 4, p.y // 3, 8) > .8), "1f3a3c 2a4c4a 35605a")
    t = hx("dcefe0")[0]
    d = np.hypot(p.x + .5 - x - 9, p.y + .5 - y - h / 2)
    p.pon((np.abs(d - 5.4) < .6), t)
    for k in range(3):
        a = k * 2 * np.pi / 3 - np.pi / 2
        p.pon((np.abs(np.cos(a) * (p.x + .5 - x - 9) + np.sin(a) * (p.y + .5 - y - h / 2) + 2.6) < .55) & (d < 5.4), hx("f6c964")[0])
    for j, n in enumerate((13, 9, 12, 6)):
        p.pon(p.caja(x + 18, y + 3 + j * 4, x + 18 + min(n, w - 20), y + 4 + j * 4) & (azar(p.x, j, 2) > .2), t)


def cuadro(p, x, y, w, h, tema):
    """Cuadro de marco dorado: el emporio al atardecer, o la luna sobre el bosque."""
    m = p.caja(x - 3, y - 3, x + w + 3, y + h + 3); oscurece(p, p.caja(x - 2, y + h + 3, x + w + 5, y + h + 5), .7)
    p.rampa(m, 2 + (p.y < y - 1) + (p.x < x - 1) - (p.y > y + h), ORO); p.linea(m); p.pon(p.caja(x - 1, y - 1, x + w + 1, y + h + 1), CONTORNO)
    c = p.caja(x, y, x + w, y + h); u, v = (p.x - x) / w, (p.y - y) / h
    if tema == "villa":
        p.rampa(c, v * 4.4, "6e3aa0 a0508c d0706c f0a060 fdd890")
        p.pon(p.oval(x + w * .55, y + h * .42, 2.6, 2.6) & c, hx("fff6cf")[0])
        p.pon(c & (v > .72 - .1 * np.sin(u * 7)), hx("3b6a58")[0]); p.pon(c & (v > .84), hx("2a4c48")[0])
        for a, b, k in ((.20, 7, "3a2058"), (.82, 6, "7a2430")):
            cx = x + int(w * a); by = y + int(h * .84)
            p.pon(p.caja(cx - 3, by - b + 3, cx + 3, by) & c, hx("ead2a6")[0]); p.pon(p.caja(cx - 1, by - 3, cx + 1, by), hx("ffb84e")[0])
            p.pon((np.abs(p.x + .5 - cx) < (p.y - by + b + 2) * .8) & (p.y < by - b + 4) & (np.abs(p.x + .5 - cx) < 5) & c, hx(k)[0])
    elif tema == "luna":
        p.rampa(c, v * 3.3, "1f2450 2f3a78 4a5ca0 7c90c8")
        p.pon(p.oval(x + w * .5, y + h * .34, 4.6, 4.6) & c, hx("fdf0b8")[0]); p.pon(p.oval(x + w * .5 + 2, y + h * .30, 3.6, 3.6) & c, hx("2f3a78")[0])
        p.pon(c & (azar(p.x, p.y, 12) > .965) & (v < .6), hx("f5ffe8")[0])
        for k in range(5):
            cx = x + 2 + k * (w - 3) / 4; t = y + h * (.5 + .12 * (k % 2))
            p.pon(c & (p.y > t) & (np.abs(p.x + .5 - cx) < (p.y - t) * .45), hx("1c3a48 24504e")[k % 2])
    else:                                                                    # retrato de la maga: su propio sprite
        p.rampa(c, 2.4 - np.hypot(u - .5, v - .4) * 2.6, "4a2c50 6a4468 8a6080")
        i = np.array(Image.open(RAIZ / "godot/art/sprites/characters/protagonist_anim.png").convert("RGBA"))[:64:2, :64:2]
        ys, xs = np.where(i[..., 3] > 0)
        x0, y0 = (xs.min() + xs.max() + 1) // 2 - w // 2, ys.min() + 3
        i = i[y0:y0 + h, x0:x0 + w]; m = np.zeros_like(c); m[y:y + h, x:x + w] = i[..., 3] > 0
        z = np.zeros_like(p.c); z[y:y + h, x:x + w] = i[..., :3]; p.pon(m, z)


def moldura(p, x0, y0, x1, y1):
    """Marco fino de listón dorado sobre el papel, con las esquinas mordidas."""
    m = p.caja(x0, y0, x1, y1); d = np.minimum(np.minimum(p.x - x0, x1 - 1 - p.x), np.minimum(p.y - y0, y1 - 1 - p.y))
    esq = np.minimum(p.x - x0, x1 - 1 - p.x) + np.minimum(p.y - y0, y1 - 1 - p.y)
    f = m & (((d == 0) & (esq >= 3)) | ((esq == 3) & (d >= 0)))
    p.pon(f, hx("c98a4c")[0]); p.pon(f & ((p.y < y0 + 4) & (p.y - y0 <= p.x - x0) | (p.x < x0 + 2)), hx("f0c070")[0])
    s = np.zeros_like(f); s[1:, 1:] = f[:-1, :-1]; oscurece(p, s & ~f & m, .72)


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


def muros_cortados(p, nombre, fx0, fy0, fx1, fy1, postes):
    """Muros laterales y sur, cortados a media altura: hoja de piedra por fuera (la de la
    fachada), forro de la sala por dentro, y los postes y ventanas de esa misma fachada."""
    import fachada
    W, H = p.w, p.h
    taller = nombre == "taller"
    forro = "3c4468 5d668e 7b84ac 989fc2 bcc2de" if taller else "3f1f42 5c2a50 7a3658 96486a c98a72"
    fuera = np.minimum(np.minimum(p.x, W - 1 - p.x), H - 1 - p.y)
    abajo = (H - 1 - p.y <= p.x) & (H - 1 - p.y <= W - 1 - p.x)
    largo = np.where(abajo, p.x, p.y)
    m = (p.caja(0, fy0 - 3, fx0 - 2, H) | p.caja(fx1 + 3, fy0 - 3, W, H) | p.caja(0, fy1 + 3, W, H))
    hoja = m & (fuera <= 6)
    if not taller:                                                          # el tabique con el taller es interior por los dos lados
        tab = hoja & (p.x <= 6) & ~abajo
        p.rampa(tab, 2 + (p.y // 9 % 2) - (p.y % 9 == 0) * 2, "3c4468 5d668e 7b84ac 989fc2 bcc2de")
        hoja &= ~tab
    k = largo // 14
    p.rampa(hoja, np.where(largo % 14 == 0, 0, 2 + np.round((azar(k, abajo, 8) - .5) * 1.6) + (fuera <= 2)), SILLAR)
    p.rampa(m & (fuera > 6), 2 + (largo % 10 < 1) * -1 + (azar(largo // 10, 1, 3) > .7), forro)
    p.pon(m & (fuera == 6), CONTORNO)
    # ventanas de la fachada, cortadas: se ve el canto del vidrio
    x0 = 0 if taller else 547
    for a, b in fachada.VENTANAS:
        a, b = a - fachada.IZQ - x0, b - fachada.IZQ - x0
        if a < fx0 or b > fx1:
            continue
        q = p.caja(a - 3, H - 8, b + 3, H); p.rampa(q, 2 + (p.y < H - 6), ROBLE); p.linea(q)
        p.rampa(p.caja(a, H - 5, b, H - 3), 2 + ((p.x - a) % 9 < 3), "4b6cc0 6f9ce2 9cc8f0 d6ecfa")
    # listón de remate por dentro
    for m, k in ((p.caja(fx0 - 2, fy0 - 3, fx0, fy1 + 3), 1), (p.caja(fx1 + 1, fy0 - 3, fx1 + 3, fy1 + 3), 3), (p.caja(fx0 - 2, fy1 + 1, fx1 + 3, fy1 + 3), 3)):
        p.rampa(m, k, ROBLE)
    for m in (p.caja(fx0 - 3, fy0 - 3, fx0 - 2, fy1 + 4), p.caja(fx1 + 3, fy0 - 3, fx1 + 4, fy1 + 4), p.caja(fx0 - 3, fy1 + 3, fx1 + 4, fy1 + 4)):
        p.pon(m, CONTORNO)
    # postes serrados: los del muro norte se repiten enfrente, y dos a cada lado
    alto = fy1 - fy0
    for x, y in [(x + 4, H - 6) for x in postes[1:-1]] + [(x, fy0 + alto * i // 3) for x in (6, W - 7) for i in (1, 2)]:
        m = p.caja(x - 6, y - 5, x + 6, y + 6); p.rampa(m, 3 - (p.x > x + 3) - (p.y > y + 3), ROBLE); p.linea(m)
        d = np.maximum(np.abs(p.x + .5 - x), np.abs(p.y - y))
        p.pon((d >= 2) & (d < 3), hx(ROBLE)[2]); p.pon(d < 1, hx(ROBLE)[1])


def velas(nombre, W):
    """Dónde hay candelabro. villa_viva.gd les pone la llama."""
    # en huecos que ningún estante, chimenea ni portal tapa, a los lados de ventanas y puerta
    return (86, 136, 424, 474) if nombre == "taller" else (W // 2 - 24, W // 2 + 24)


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
        # papel adamascado: rayas anchas de dos tonos y una flor en cada una
        c, k = p.x // 12, (p.y + (p.x // 12 % 2) * 8) % 16
        u = np.abs(p.x % 12 - 5.5)
        flor = (u + np.abs(k - 7.5) * .7 < 3.2) & ~(u + np.abs(k - 7.5) * .7 < 1.4) | (u < 1) & (k > 10) & (k < 14)
        p.rampa(pared, 1 + c % 2 + flor * 1 - (p.y < 9), "4a2044 632a54 74345e 8a4468 c98a72")
        p.pon(pared & (p.x % 12 == 0), hx("56244c")[0])
        z0 = fy0 - 16
        zoc = p.caja(0, z0, W, fy0); u, v = p.x % 20, p.y - z0
        t = np.full(p.x.shape, 2)                                     # cuarterón: bisel claro arriba, oscuro abajo
        den = (u > 2) & (u < 18) & (v > 3) & (v < 13)
        t[den] = 1; t[den & ((v == 12) | (u == 17))] = 3; t[(u > 4) & (u < 16) & (v > 5) & (v < 11)] = 2
        t[(u > 4) & (u < 16) & (v == 6)] = 3; t[den & ((v == 4) | (u == 3))] = 0
        p.rampa(zoc, t - (u == 0) * 1, ROBLE); p.pon(p.caja(0, z0 - 1, W, z0), CONTORNO)
        p.rampa(p.caja(0, z0, W, z0 + 3), 4 - (p.y - z0), ROBLE)
    # cornisa con canecillos
    m = p.caja(0, 0, W, 5); p.rampa(m, 3 - (p.y > 2) - (p.y > 3), ROBLE); p.pon(p.caja(0, 5, W, 6), CONTORNO)
    p.rampa(p.caja(0, 6, W, 8) & (p.x % 8 < 4), 1 + (p.x % 8 == 0), ROBLE)
    v0, v1 = ventanas
    postes = [fx0 + 1, (v0 + puerta) // 2 - 4, (v1 + puerta) // 2 - 4, fx1 - 8]
    oscurece(p, p.caja(0, 6, W, 11) & pared, .78)                          # la cornisa da sombra
    tramos = list(zip([x + 8 for x in postes], postes[1:]))
    zoc = fy0 - (10 if taller else 17)
    if taller:
        for x0, x1 in tramos:
            arco_ciego(p, x0 + 7, x1 - 7, 14, zoc)
    else:
        for x0, x1 in tramos:
            c = v0 if x0 < v0 < x1 else v1 if x0 < v1 < x1 else puerta
            r = 23 if c != puerta else 21
            moldura(p, x0 + 4, 11, c - r, zoc - 2); moldura(p, c + r, 11, x1 - 4, zoc - 2)
    for x in postes:
        poste(p, x, 4, fy0)
        if taller:
            for k in (-1, 1):
                if fx0 + 12 < x + 4 + k * 12 < fx1 - 11:
                    tornapunta(p, x + (8 if k > 0 else 0), 8, k)
    for x in ventanas:
        ventanal(p, x, 9, 24, 22, None if taller else TEJADOS[2], planta=taller)
    portada(p, puerta, fy0 - 2, 22 if taller else 28, 31, doble=not taller)
    luna = [".ooo.", "oo...", "o....", "oo...", ".ooo."]; est = ["..o..", ".ooo.", "ooooo", ".ooo.", "..o.."]
    if taller:
        estandarte(p, puerta - 26, 9, 24, TEJADOS[0], est); estandarte(p, puerta + 26, 9, 24, TEJADOS[0], luna)
        rojo, azul, malva, verde = "7a2430 bb4040 ec8a78", "234a75 4080b8 9cd0f0", "4a2478 8650c8 c8a0f4", "24583f 4a9a58 a8dc80"
        balda(p, 33, 68, 31, [("frasco", malva), ("frasco", verde), ("bote", rojo), ("frasco", azul)])
        herramientas(p, puerta - 74, 13)
        balda(p, puerta + 42, puerta + 74, 31, [("libro", rojo), ("libro", azul), ("libro", malva), ("libro", verde), ("", "000000"), ("libro", rojo), ("frasco", verde)])
        pizarra(p, 493, 14, 32, 17)
        manojos(p, 379, 15, ["3b6a48 5a9a58 a0c870", "6e3aa0 9668d0 c4a0f0", "93412e d07048 f0b080"])
        hiedra(p, p.caja(fx0 + 12, 8, fx0 + 24, 30) & (p.x - fx0 + p.y * .6 < 29), 7)
        hiedra(p, p.caja(fx1 - 23, 8, fx1 - 9, 26) & (fx1 - p.x + p.y * .7 < 29), 9)
    else:
        cuadro(p, 129, 14, 24, 10, "villa"); cuadro(p, 327, 14, 24, 10, "luna"); cuadro(p, 429, 11, 21, 14, "retrato")
    for x in velas(nombre, W):
        aplique(p, x, 22)
    p.rampa(p.caja(0, fy0 - 2, W, fy0), 1 - (p.y == fy0 - 1), ROBLE)          # rodapié
    muros_cortados(p, nombre, fx0, fy0, fx1, fy1, postes)
    for x in (0, W - 1):
        p.pon(p.x == x, CONTORNO)
    p.pon((p.y == 0) | (p.y == H - 1), CONTORNO)
    for x, y in ((0, H - 14), (W - 14, H - 14), (0, fy0 - 4), (W - 14, fy0 - 4)):          # remates de esquina
        m = p.caja(x, y, x + 14, y + 14); r = SILLAR; p.rampa(m, 3 + (p.y < y + 3) - (p.x > x + 10) - (p.y > y + 10), r); p.linea(m)
        q = np.abs(p.x + .5 - x - 7) + np.abs(p.y + .5 - y - 7); p.pon(q < 4.4, CONTORNO); p.rampa(q < 3.2, 2 + (p.x < x + 7), ORO if not taller else "3a2058 6e3aa0 9d6dff e4ccff")
    m = ~p.caja(fx0, fy0, fx1 + 1, fy1 + 1)
    a[m, :3] = p.c[m]; a[m, 3] = 255
    return a
