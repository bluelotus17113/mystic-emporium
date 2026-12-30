"""La isla del Patio Natural: la pradera de siempre y, alrededor, un continente que explorar.

    python3 tools/tiles/isla.py            (también lo llama generar.py; unos cinco minutos)
    python3 tools/tiles/isla.py 6,2 7,2    solo esos trozos

Pinta el suelo por TROZOS de 1024 píxeles (se dobla en el juego), una vista general a 1/8,
otra para el minimapa y `isla_datos.gd`: una letra por celda que dice qué hay. Entera serían 60 millones de píxeles:
no cabe en memoria ni aquí ni en el juego.

Todo se razona en celdas de la PRIMERA isla (180×120), que sigue igual y en su sitio en la
esquina de levante; lo nuevo son las celdas negativas y las que pasan de 120 hacia abajo. El
ruido y los azares van por coordenada, así que los trozos casan sin costura.
La montaña va por pisos: cada uno es una mancha subida `PISO` píxeles con su pared debajo.
"""
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageFilter

from generar import N, RAIZ, UMBRA, VERDE, azar, hx, variantes

COLS, FILAS, MARGEN = 570, 380, 10          # celdas del mapa y mar pintado alrededor
VX, VY = 390, 130                           # dónde cae la primera isla dentro del mapa
OX, OY = 30, 24                             # y la pradera antigua dentro de la primera isla
PCOLS, PFILAS = 120, 72
TROZO, BORDE = 1024, 144                    # lo que se guarda y lo que se pinta de más alrededor
W = H = TROZO + 2 * BORDE
X0 = Y0 = 0                                 # esquina de lo que se está pintando, en píxeles
PISO = 24
CONTORNO = hx("2b1b35")[0]
AGUA, HONDO, CASCADA = hx("52b9fe 3a7fc0 5cc4fe")   # el shader anima AGUA y CASCADA por su color exacto
ESTANQUE = [((96, 14.5), (5.0, 4.1)), ((100.5, 16.5), (4.4, 2.9))]       # como estanque.gd

NIEVE = dict(b="e6eefb", d="b4c6e6", c="ffffff", m="d3dff3")
DUNA = dict(b="ecd096", d="d2a566", c="f9e6b8", m="e2c184")
CIENAGA = dict(b="6f8f4a", d="4b6a44", c="98ad58", m="628246")
ROCA = "565575 6e7097 8d91b4 abb0cd c9cfe4"
MESA = "5a2f3c 84433f ad6142 cc8450 e6ae74"
BASALTO = "2f2838 40374a 554a60 6d6078 8d7f96"
DORADO = dict(b="c9a24c", d="97713a", c="ecc968", m="b89042")
CENIZA = dict(b="5f566a", d="463d52", c="7d7288", m="554c60")

# En celdas de la pradera antigua, como el resto del juego.
SENDAS = [
    [(74, 38), (83, 36), (90, 28), (96, 19)],
    [(45, 38), (33, 40), (22, 34), (12, 37), (-3, 35), (-14, 32)],
    [(64, 45), (70, 52), (80, 53), (95, 57), (108, 57), (120, 50), (127, 46)],
    [(48, 26), (46, 14), (43, 2), (42, -8), (43, -16)],
    [(22, 34), (17, 46), (8, 58), (-2, 68), (-8, 76)],
]

# De aquí abajo, en celdas de la primera isla.
SENDAS_NUEVAS = [                           # las tres primeras siguen donde acababan las de arriba
    [(16, 56), (-18, 50), (-45, 38), (-80, 30), (-115, 42), (-150, 36), (-190, 48), (-235, 44), (-280, 58), (-318, 70)],
    [(73, 8), (62, -20), (40, -40), (20, -62), (-15, -75), (-60, -80), (-105, -92), (-150, -88), (-200, -78), (-250, -50), (-285, -5), (-280, 58)],
    [(22, 100), (4, 116), (-5, 135), (20, 165), (60, 185), (110, 190), (135, 168)],
    [(-5, 135), (-50, 150), (-100, 160), (-150, 172), (-205, 175), (-260, 180), (-300, 150), (-318, 110), (-318, 70)],
    [(-115, 42), (-122, 80), (-116, 120), (-100, 160)],
    [(40, -40), (80, -62), (110, -72)],
    [(-190, 48), (-185, 0), (-200, -40), (-200, -78)],
]
BIOMAS = [(-30, 45, "b"), (-60, 62, "b"), (-25, 100, "c"), (-20, 5, "n"), (30, -30, "n"), (90, -28, "n"), (150, -25, "n"),
          (128, -95, "v"), (165, -70, "v"), (70, -95, "."), (15, -100, "b"), (-50, -100, "b"), (-60, -45, "."), (-110, -60, "n"),
          (-150, -110, "o"), (-205, -105, "o"), (-160, -35, "n"), (-250, -75, "n"), (-300, -60, "n"), (-95, 15, "."), (-120, 55, "."),
          (-165, 20, "o"), (-175, 60, "o"), (-215, 15, "b"), (-250, 15, "b"), (-320, 0, "o"), (-245, 70, "."), (-345, 70, "v"),
          (-325, 120, "v"), (-290, 95, "v"), (-190, 110, "."), (-140, 120, "b"), (-75, 110, "."), (-30, 150, "c"), (30, 145, "c"),
          (90, 145, "."), (155, 150, "d"), (150, 215, "d"), (100, 205, "o"), (45, 215, "o"), (-15, 205, "."), (-75, 200, "b"),
          (-135, 165, "."), (-150, 215, "c"), (-205, 210, "."), (-250, 160, "d"), (-275, 215, "d"), (-335, 185, "d")]
LAGOS = [(-95, 8, 9, 5), (-213, 84, 12, 7), (-40, 182, 10, 6), (75, 150, 9, 5), (-150, 208, 8, 5), (-268, -22, 9, 5), (62, -92, 8, 4.5),
         (-2, -43, 7, 4), (-165, 76, 6, 3.6), (-250, 205, 7, 4)]
RIOS = [[(-95, 8), (-97, 35), (-88, 60), (-90, 95), (-75, 130), (-72, 155), (-60, 185), (-64, 260)],
        [(-213, 84), (-235, 100), (-240, 140), (-225, 178), (-236, 215), (-232, 260)],
        [(-140, -62), (-128, -90), (-134, -112), (-130, -145)],
        [(-2, -43), (-10, -75), (0, -100), (-6, -145)]]
# (rampa, por dónde va, media anchura, altura, cumbres)
SIERRAS = [(ROCA, [(-62, -36), (-100, -28), (-135, -42), (-160, -22)], 9, 1.1, 1), (ROCA, [(-228, -100), (-268, -90), (-305, -62)], 9, 1.1, 1),
           (ROCA, [(95, -38), (128, -34), (152, -20)], 8, 1.1, 1), (ROCA, [(-58, 72), (-72, 95), (-62, 120)], 7, .9, 0),
           (ROCA, [(-150, 96), (-172, 116), (-200, 132)], 7, .9, 0), (ROCA, [(58, 212), (85, 220), (112, 213)], 7, .9, 0),
           (ROCA, [(-215, 25), (-238, 18), (-255, 28)], 6, .8, 0), (ROCA, [(-30, -108), (-60, -112), (-88, -106)], 6, .8, 0),
           (BASALTO, [(-345, 25), (-354, 62), (-346, 100), (-335, 135)], 8, 1.1, 0), (BASALTO, [(92, -104), (128, -108), (158, -92)], 8, 1.0, 0),
           (MESA, [(-262, 150), (-250, 146)], 5, 1.0, 0), (MESA, [(-285, 212), (-272, 206)], 6, 1.1, 0), (MESA, [(-322, 178), (-318, 186)], 5, .8, 0),
           (MESA, [(150, 146), (158, 152)], 6, 1.1, 0), (MESA, [(140, 208), (152, 214)], 6, 1.0, 0)]
VOLCANES = [(-340, 92, 520, 330), (131, -84, 480, 300)]          # celda x, celda y de la base, ancho, alto


def px(c, r):
    """Celda de la pradera antigua → píxel de esta imagen."""
    return (c + OX + MARGEN) * N, (r + OY + MARGEN) * N


def malla(w, h):
    y, x = np.mgrid[Y0:Y0 + h, X0:X0 + w]
    return x, y


def corre(m, dy, dx=0):
    """La imagen desplazada; lo que entra por el borde es cero."""
    s = np.zeros_like(m)
    h, w = m.shape
    s[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return s


def lejos(m, tope):
    """Distancia de cada píxel a la zona `m`, exacta hasta `tope`."""
    g = np.where(m, 0, tope + 1).astype(np.float32)
    alto = len(g)
    for f in range(1, alto):
        np.minimum(g[f], g[f - 1] + 1, out=g[f])
    for f in range(alto - 2, -1, -1):
        np.minimum(g[f], g[f + 1] + 1, out=g[f])
    g *= g
    d = g.copy()
    for k in range(1, tope + 1):
        np.minimum(d[:, k:], g[:, :-k] + k * k, out=d[:, k:])
        np.minimum(d[:, :-k], g[:, k:] + k * k, out=d[:, :-k])
    return np.sqrt(d)


def crece(m, n):
    return lejos(m, n + 1) <= n


def mengua(m, n):
    return ~crece(~m, n)


def abre(m, n):
    """Quita púas e islotes más finos que 2n."""
    return crece(mengua(m, n), n)


def ruido(paso, s):
    """Ondas suaves de -1 a 1, con bultos de unos `paso` píxeles (bicúbica, por coordenada)."""
    def eje(o, n):
        u = (np.arange(o, o + n) + .5) / paso + .5
        i = np.floor(u).astype(int)
        t = np.abs(u[:, None] - (i[:, None] + np.arange(-1, 3)))
        p = np.where(t < 1, 1.5 * t ** 3 - 2.5 * t ** 2 + 1, np.where(t < 2, -.5 * t ** 3 + 2.5 * t ** 2 - 4 * t + 2, 0))
        m = np.zeros((n, i[-1] - i[0] + 4), np.float32)
        for k in range(4):
            m[np.arange(n), i - i[0] + k] = p[:, k]
        return m, i[0] - 1
    mx, gx = eje(X0, W)
    my, gy = eje(Y0, H)
    y, x = np.mgrid[gy:gy + my.shape[1], gx:gx + mx.shape[1]]
    g = azar(x.ravel(), y.ravel(), s).reshape(x.shape).astype(np.float32)
    return my @ g @ mx.T * 2 - 1


def curva(puntos, paso=2.0):
    """Puntos cada `paso` píxeles por una Catmull-Rom."""
    p = np.array([px(*q) for q in puntos], float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    sale = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = np.linspace(0, 1, max(2, int(np.hypot(*(c - b)) / paso)))[:, None]
        sale.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(sale)


def filo(m):
    """Los píxeles de `m` que tocan fuera."""
    return m & ~(corre(m, 1) & corre(m, -1) & corre(m, 0, 1) & corre(m, 0, -1))


def alza(m, k):
    """La mancha, `k` píxeles más arriba."""
    return corre(m, -k)


def meseta(a, niveles, rampa, techo, nevada=None, nieve_desde=99, s=0):
    """Levanta pisos encajados sobre `a`. Devuelve lo que ocupan en pantalla."""
    r = hx(rampa)
    x, y = malla(W, H)
    ocupa = np.zeros((H, W), bool)
    suelo = niveles[0]
    # Sombra en el suelo, hacia abajo a la derecha.
    sombra = np.zeros_like(suelo)
    for k in range(0, 15, 2):
        sombra |= corre(suelo, k // 2, k)
    a[sombra] = (a[sombra] * .8).astype(np.uint8)
    for l, m in enumerate(niveles, 1):
        if not m.any():
            break
        cara = np.zeros_like(m)
        prof = np.zeros((H, W), np.int16)
        for k in range(PISO):
            q = alza(m, (l - 1) * PISO + k)
            cara |= q
            prof[q] = k                                      # al final, altura máxima en que se ve
        alto = alza(m, l * PISO)
        pared = cara & ~alto
        # Cuánto mira la pared a la izquierda (luz) o a la derecha (sombra).
        g = np.asarray(Image.fromarray((alto * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
        lado = np.gradient(g, axis=1) * 26
        # Bajo el canto: distancia vertical hasta la tapa.
        d = np.zeros((H, W), np.int16)
        cae = alto.copy()
        for k in range(1, PISO + 1):
            cae = corre(cae, 1)
            d[cae & (d == 0)] = k
        col = x + np.round(ruido(26, s + 40 + l) * 3).astype(int)
        t = 2.1 + np.clip(lado, -1.4, 1.4)
        t += (azar(col // 7, y // 11 + l * 9, s + 3).reshape(H, W) - .5) * 1.3      # lajas
        t -= (d > PISO * .72) * .7
        t += (d <= 3) * 1.0
        t -= (azar(col, 0, s + 5).reshape(H, W) > .86) * (azar(col, y // 9, s + 6).reshape(H, W) > .35) * 1.2   # grietas
        a[pared] = r[np.clip(np.round(t[pared]), 0, 4).astype(int)]
        nevado = l >= nieve_desde
        if nevado:                                            # la nieve asoma por el canto
            cuelga = 4 + (azar(x // 4, 0, s + l) * 6).reshape(H, W)
            a[pared & (d <= cuelga)] = hx(NIEVE["b"])[0]
            a[pared & (d > cuelga - 2) & (d <= cuelga)] = hx(NIEVE["d"])[0]
        a[alto] = (nevada if nevado else techo)[alto]
        fil = filo(alto)
        a[fil] = hx(NIEVE["c"] if nevado else rampa.split()[4])[0]
        pie = filo(cara | alto)
        a[pie] = CONTORNO
        # Sombra que este piso echa sobre el de abajo.
        ocupa |= cara | alto
        if l < len(niveles):
            z = alza(niveles[l], l * PISO)
            ss = np.zeros_like(z)
            for k in range(0, 9, 2):
                ss |= corre(z, k // 2, k)
            ss &= alto
            a[ss] = (a[ss] * .86).astype(np.uint8)
    return ocupa


def pico(a, ocupa, cx, base, w, h, s, volcan=False):
    """Una cumbre: cresta quebrada, solana a la izquierda, umbría a la derecha y nieve en lo alto."""
    x0, x1 = (min(max(int(q) - X0, 0), W) for q in (cx - w / 2 - 4, cx + w / 2 + 4))
    y0, y1 = (min(max(int(q) - Y0, 0), H) for q in (base - h - 8, base + 14))
    if x0 >= x1 or y0 >= y1:
        return
    c, o = a[y0:y1, x0:x1], ocupa[y0:y1, x0:x1]
    y, x = np.mgrid[y0 + Y0:y1 + Y0, x0 + X0:x1 + X0]

    def quiebro(t, paso, k):                                  # línea quebrada, sin curvas: es piedra
        f = np.floor(t / paso).astype(int)
        u = t / paso - f
        r = lambda q: azar(q.ravel(), 0, s + k).reshape(q.shape) * 2 - 1
        return r(f) * (1 - u) + r(f + 1) * u
    u = np.abs(x - cx) / (w / 2)
    alto = h * np.clip(1 - u, 0, 1) ** 1.12 + quiebro(x, 13, 1) * 9 * np.minimum(1, u * 3) + quiebro(x, 5, 2) * 2.5
    if volcan:                                                # sin punta: un cráter
        alto = np.minimum(alto, h * .72 + np.abs(x - cx) * .12)
    m = (y > base - alto) & (y < base + 7 * np.sqrt(np.clip(1 - u ** 2, 0, 1))) & (u < 1)
    baja = np.clip((y - (base - h)) / h, 0, 1)
    cresta = cx + quiebro(y, 21, 3) * w * .075 * np.minimum(1, baja * 4) + baja * w * .07
    luz = x < cresta
    lejos_c = np.abs(x - cresta)
    # Espolones: facetas que bajan de la cresta a los lados.
    f = (y - lejos_c * 1.15 + quiebro(x, 17, 4) * 9) / (h * .36)
    u2 = f - np.floor(f)
    t = np.where(luz, 3.0, 1.0) + np.where(u2 < .42, .0, -1.0) + (luz & (u2 < .07))
    t -= (baja > .9) * .6
    r = hx(BASALTO if volcan else ROCA)
    c[m] = r[np.clip(np.round(t[m]), 0, 4).astype(int)]
    if volcan:                                                # lava en el borde y tres coladas
        sube = y - (base - alto)
        cola = np.minimum.reduce([np.abs(x - cx - k * w * .05 - quiebro(y, 19, 7 + k) * 7) + (y - base + h * q) * .03
                                  for k, q in ((-1, .3), (0, .1), (2, .4))])
        lava = m & ((np.abs(x - cx) < w * .13) & (sube < 9) | (cola < 3.2) & (sube > 4) & (baja < .86))
        c[crece(lava, 2) & m] = hx("8a2f34")[0]
        c[lava] = hx("f0733a")[0]
        c[lava & ((sube < 4) | (cola < 1.4))] = hx("ffd071")[0]
        c[filo(m)] = CONTORNO
        o |= m
        return
    cota = h * .52 + quiebro(x, 9, 5) * h * .10 + np.where(u2 < .42, h * .06, -h * .05)
    nieve = m & (y - (base - h) < cota)
    c[nieve] = hx("9fb2dd b4c6e6 e6eefb ffffff")[np.clip(np.round(t[nieve]), 0, 3).astype(int)]
    c[nieve & ~corre(nieve, -2) & m & corre(m, -3)] = hx("8a9bc9")[0]
    c[filo(m)] = CONTORNO
    pie = m & (y > base - 2 + quiebro(x, 7, 6) * 6)           # la nieve se amontona al pie
    c[pie] = hx(NIEVE["b"])[0]
    c[pie & ~corre(pie, 2)] = hx(NIEVE["c"])[0]
    o |= m


def teselas(p, reparto, s):
    """Suelo de celdas que casan: `reparto` = [(hasta, variante)] sobre un azar 0..1."""
    t = np.stack(variantes(p))
    y, x = np.mgrid[Y0 // N:(Y0 + H) // N, X0 // N:(X0 + W) // N]
    k = azar(x.ravel(), y.ravel(), s).reshape(H // N, W // N)
    v = np.zeros_like(k, int)
    for hasta, cual in reversed(reparto):
        v[k < hasta] = cual
    return t[v].transpose(0, 2, 1, 3, 4).reshape(H, W, 3).copy()


def cerca(puntos):
    """Celdas hasta una línea de puntos (en píxeles). Aproximada: vale para lo ancho."""
    q = puntos[(np.abs(puntos[:, 0] - X0 - W / 2) < W / 2 + 480) & (np.abs(puntos[:, 1] - Y0 - H / 2) < H / 2 + 480)][::4]
    if not len(q):
        return np.full((H, W), 99, np.float32)
    gx, gy = X0 + 4 + 8 * np.arange(W // 8), Y0 + 4 + 8 * np.arange(H // 8)
    d = np.full((H // 8, W // 8), 1e9, np.float32)
    for x, y in q:
        np.minimum(d, (gx - x) ** 2 + ((gy - y) ** 2)[:, None], out=d)
    return np.asarray(Image.fromarray(np.sqrt(d) / N).resize((W, H), Image.BILINEAR))


def traza(lineas):
    """Los píxeles por los que pasan esas curvas."""
    t = np.zeros((H, W), bool)
    q = np.round(np.vstack(lineas)).astype(int) - (X0, Y0)
    q = q[(q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < H)]
    t[q[:, 1], q[:, 0]] = True
    return t


def elipse(cx, cy, d, n):
    ex, ey, rx, ry = d
    return ((cx - ex) / rx) ** 2 + ((cy - ey) / ry) ** 2 + n < 1


def cumbres():
    """Los picos de las sierras altas: uno cada pocas celdas, de atrás hacia delante."""
    sale = []
    for i, (_, linea, _, _, con) in enumerate(SIERRAS):
        c = VIEJA(linea) / N - MARGEN
        for k, (x, y) in enumerate(c[90::150] if con else ()):
            u, v, w = (float(azar(k, i, 300 + j)[0]) for j in range(3))
            an = 150 + 150 * u
            sale.append((x + v * 2 - 1, y + 1 + w * 2.4, an, an * (.62 + .18 * v), 400 + i * 40 + k * 7, False))
    return sale + [(x, y, an, al, 900 + i, True) for i, (x, y, an, al) in enumerate(VOLCANES)]


def VIEJA(linea):
    """Curva dada en celdas de la primera isla."""
    return curva([(x - OX, y - OY) for x, y in linea])


def componer():
    x, y = malla(W, H)
    # Celdas de la primera isla, con decimales.
    cx, cy = x / N - MARGEN, y / N - MARGEN
    n1, n2, n3 = ruido(210, 1), ruido(70, 2), ruido(22, 3)

    # ── tierra y agua ──
    e = (np.abs((cx - 90) / 88) ** 2.6 + np.abs((cy - 60) / 58) ** 2.6) ** (1 / 2.6)
    tierra = e + n1 * .055 + n2 * .025 + n3 * .004 < .965
    n0, nn = ruido(1100, 60), ruido(420, 61)
    borde = np.minimum(np.minimum(cx + VX, COLS - VX - cx), np.minimum(cy + VY, FILAS - VY - cy))
    e = (np.abs((cx + 97) / 275) ** 2.6 + np.abs((cy - 60) / 183) ** 2.6) ** (1 / 2.6)
    tierra |= e + n0 * .15 + nn * .07 + n1 * .03 + n2 * .012 + n3 * .002 + np.clip((34 + nn * 8 - borde) / 34, 0, 1) ** 2 * .5 + np.clip((cx - 118 + nn * 9) / 50, 0, 1) * .4 < .95
    sendas = [curva(q) for q in SENDAS] + [VIEJA(q) for q in SENDAS_NUEVAS]
    rios = [VIEJA(q) for q in RIOS]
    d_senda, d_rio = cerca(np.vstack(sendas)), cerca(np.vstack(rios))
    tierra |= d_senda + n2 * 2 < 7
    d_sierra = [cerca(VIEJA(q[1])) for q in SIERRAS]
    for q, d in zip(SIERRAS, d_sierra):
        tierra |= d + n2 * 2 < q[2] + 4
    for vx, vy, an, _ in VOLCANES:
        tierra |= elipse(cx, cy, (vx, vy - 3, an / N * .5 + 6, 15), n1 * .15 + n2 * .1)
    if not tierra.any():                                      # mar adentro
        return np.broadcast_to(HONDO, (TROZO, TROZO, 3)), np.full((TROZO // N,) * 2, ord(" "), np.uint8)
    fx, fy = np.maximum(np.abs(cx - 90) - PCOLS / 2, 0), np.maximum(np.abs(cy - 60) - PFILAS / 2, 0)
    claro = np.hypot(fx, fy)                                  # distancia a la pradera antigua, en celdas
    tierra |= np.hypot(np.maximum(np.abs(cx - 90) - PCOLS / 2 + 4, 0), np.maximum(np.abs(cy - 60) - PFILAS / 2 + 4, 0)) + n2 < 8
    estanque = np.zeros((H, W), bool)
    for (ex, ey), (rx, ry) in ESTANQUE:
        estanque |= ((cx - OX - ex) / rx) ** 2 + ((cy - OY - ey) / ry) ** 2 + n3 * .05 < 1
    lago = ((cx - 113) / 7.5) ** 2 + ((cy - 20.4) / 2.7) ** 2 + n3 * .06 < 1
    oasis = ((cx - 159) / 5.2) ** 2 + ((cy - 66) / 3.1) ** 2 + n3 * .08 < 1
    rio = tierra & (lejos(traza(rios), 40) + n2 * 5 + n3 * 1.5 < 18)
    lagos = np.zeros((H, W), bool)
    for q in LAGOS:
        lagos |= elipse(cx, cy, q, n2 * .3 + n3 * .06)
    lagos &= d_senda > 2.6
    dulce = estanque | lago | oasis | rio | lagos

    # ── biomas: n nieve, b bosque, d dunas, c ciénaga ──
    onda = n1 * 5 + n2 * 2.5 + n3 * .7
    bio = np.full((H, W), ord("."), np.uint8)
    bosque = (cx + onda < 42) | (((cx - 48) / 15) ** 2 + ((cy - 36.5) / 9.5) ** 2 + n2 * .25 < 1)
    bio[bosque] = ord("b")
    bio[(cx * .8 - (cy - 88) * .75 + onda < 40) & (cy + onda * .6 > 78)] = ord("c")
    bio[(cx + (cy - 60) * .22 + onda > 145) & (cy + onda > 44)] = ord("d")
    bio[cy + onda * .8 + np.abs(cx - 90) * .03 < 30] = ord("n")
    nueva = (cx + onda < 0) | (cy + onda * .6 < 0) | (cy + onda * .6 > 120)
    mx, my = cx + ruido(700, 62) * 15 + onda, cy + ruido(700, 63) * 15 + ruido(210, 65) * 5 + n2 * 2.5 + n3 * .7
    mejor = np.full((H, W), 1e9)
    for sx, sy, q in BIOMAS:
        d = (mx - sx) ** 2 + (my - sy) ** 2
        k = nueva & (d < mejor)
        mejor[k] = d[k]
        bio[k] = ord(q)

    # ── suelos ──
    suelo = {
        ".": teselas(VERDE, [(.66, 0), (.82, 1), (.90, 2), (.955, 3), (.97, 4), (.985, 5), (1, 6)], 11),
        "b": teselas(UMBRA, [(.5, 0), (.7, 1), (.82, 2), (.95, 3), (1, 6)], 12),
        "c": teselas(CIENAGA, [(.6, 0), (.8, 1), (.9, 2), (1, 3)], 13),
        "d": teselas(DUNA, [(1, 0)], 14),
        "n": teselas(NIEVE, [(1, 0)], 15),
        "o": teselas(DORADO, [(.6, 0), (.8, 1), (.93, 2), (1, 3)], 17),
        "v": teselas(CENIZA, [(.62, 0), (.8, 1), (.92, 2), (1, 0)], 18),
    }
    # Dunas y ventisqueros: lomos largos con su luz y su sombra, no un dibujo por celda.
    for k, p, paso, inc in (("d", DUNA, 30, .10), ("n", NIEVE, 46, .05)):
        f = (y + n2 * 26 + n3 * 3 + x * inc) / paso
        u = f - np.floor(f)
        rompe = ruido(60, 31) > -.12
        suelo[k][(u < 1.4 / paso) & rompe] = hx(p["c"])[0]
        suelo[k][(u >= 1.4 / paso) & (u < 5 / paso) & rompe] = hx(p["m"])[0]
        z = azar(x, y, 33).reshape(H, W)
        suelo[k][z > .9985] = hx(p["d"])[0]

    a = np.empty((H, W, 3), np.uint8)
    a[:] = HONDO
    for k, img in suelo.items():
        m = bio == ord(k)
        a[m] = img[m]
    # Linde entre biomas: un filete del tono de fondo de cada uno.
    for k, p in (("n", NIEVE), ("d", DUNA), ("c", CIENAGA), ("b", UMBRA), ("o", DORADO), ("v", CENIZA)):
        m = bio == ord(k)
        a[m & ~mengua(m, 2)] = hx(p["m"])[0]
        a[filo(m)] = hx(p["d"])[0]
    prado = ((cx - 126) / 17) ** 2 + ((cy - 81) / 10) ** 2 + n2 * .3 < 1
    prado |= nueva & (ruido(340, 64) > .45)
    flor = teselas(VERDE, [(.25, 8), (.45, 9), (.6, 10), (.7, 11), (1, 0)], 16)
    m = prado & (n3 > -.05) & (bio == ord("."))
    a[m] = flor[m]
    ribera = crece(oasis, 26) & (n3 > -.6)
    a[ribera] = suelo["."][ribera]

    # Manchas de sombra grandes y pocas.
    um = ruido(150, 5) + n3 * .03
    for lim, f in ((.42, .94), (.46, .88)):
        m = (um > lim) & (bio != ord("n")) & (bio != ord("d"))
        a[m] = (a[m] / (.94 if f < .9 else 1) * f).astype(np.uint8)

    # ── sendas ──
    bio[oasis | ribera] = ord(".")
    dist = lejos(traza(sendas), 34) + n3 * 2.5
    senda = dist < 14
    a[dist < 16] = (a[dist < 16] * .84).astype(np.uint8)
    a[senda] = hx("dcb07a")[0]
    a[senda & (dist > 11.5)] = hx("cb9a66")[0]
    k = azar(x // 3, y // 2, 21).reshape(H, W)
    a[senda & (dist < 11) & (k > .985)] = hx("bb8a58")[0]
    a[senda & (dist < 11) & (k < .012)] = hx("f4dfbd")[0]

    # ── charcas de la ciénaga ──
    charca = (ruido(64, 7) + n3 * .1 > .43 + np.clip(2.5 - claro, 0, 2.5) * .4) & (lejos(bio != ord("c"), 16) > 14) & (dist > 26)
    charca = abre(charca & mengua(tierra, 22), 4)
    a[crece(charca, 3)] = hx("4b6a44")[0]
    a[charca] = hx("3f8a8c")[0]
    a[charca & ~corre(charca, 4)] = hx("2f6a72")[0]
    a[charca & (azar(x // 7, y // 2, 23).reshape(H, W) > .965)] = hx("6dc2b4")[0]

    lava = (ruido(72, 8) + n3 * .1 > .5) & (lejos(bio != ord("v"), 20) > 18) & (dist > 28) & mengua(tierra, 24) & ~crece(dulce, 20)
    lava = abre(lava, 4)
    a[crece(lava, 4)] = hx("352c40")[0]
    a[lava] = hx("e2602f")[0]
    a[mengua(lava, 3)] = hx("f58b3a")[0]
    a[mengua(lava, 3) & (azar(x // 6, y // 3, 24).reshape(H, W) > .9)] = hx("ffd071")[0]

    # ── agua: arena, espuma, bajío y fondo ──
    puente = (dist < 14) & crece(rio, 7) & ~(lagos & ~rio)
    seco = tierra & ~dulce
    fuera, dentro = lejos(seco, 75), lejos(~seco, 16)
    playa = 5 + n2 * 2.5 + (bio == ord("d")) * 5
    a[seco & (dentro <= playa + 2) & (bio != ord("d")) & (bio != ord("n"))] = hx("539a42")[0]
    a[seco & (dentro <= playa)] = hx("f4dfbd")[0]
    a[seco & (dentro <= playa * .55)] = hx("e8bb84")[0]
    a[seco & (dentro <= 1.5)] = hx("d9a877")[0]
    bajo = 46 + n2 * 12 + n1 * 10
    a[~seco] = HONDO
    a[~seco & (fuera < bajo + 5)] = hx("4699dc")[0]
    a[~seco & ((fuera < bajo) | dulce)] = AGUA
    a[~seco & (fuera <= 2.6)] = hx("f5ffe8")[0]
    a[~seco & (fuera > 6) & (fuera <= 7.2) & (n3 > .05)] = hx("a8dcff")[0]

    if puente.any():                                          # tablones, y un pretil a cada lado
        a[puente] = hx("a5744a")[0]
        a[puente & (azar(x // 6, 0, 25).reshape(H, W) > .6)] = hx("94653f")[0]
        a[puente & (x % 6 == 0)] = hx("6a4632")[0]
        a[puente & (dist > 9.5)] = hx("c08a5a")[0]
        a[puente & (dist > 11.5)] = hx("6a4632")[0]
        a[crece(rio, 7) & (dist >= 14) & (dist < 15.6) & tierra] = CONTORNO
    dulce &= ~puente

    # ── montañas ──
    # Cordillera del norte: un lomo con cumbres, abierto por el puerto de la senda.
    eje = 13.5 + n1 * 2.0 + np.abs(cx - 92) * .035
    ancho = 8.0 + n1 * 1.2
    cuerpo = 1 - np.abs(cy - eje) / ancho
    punta = np.clip(np.minimum((cx - 34) / 14, (150 - cx) / 14), -1, 1)
    paso = 1 - 1.9 * np.exp(-((cx - 73) / 6.2) ** 2)
    alt = (cuerpo * .8 + .15) * np.minimum(punta, paso) + n2 * .07 + n3 * .025
    alt -= np.clip(cy - 20.5 - n2 + 3.2 * np.exp(-((cx - 113) / 8.5) ** 4), 0, 9) * .3   # hueco para el lago
    alt[(cy > 23.2) | (cy < 1) | (np.abs(cx - 90) > 72) | (cuerpo < -.19)] = -1
    alt[~mengua(tierra, 8)] = -1
    corte = [.08, .46]
    pisos = [abre(alt > c, 5) & ~crece(lago, 2) for c in corte]
    z = azar(x // 5, y // 3, 27).reshape(H, W)
    roca = np.zeros((H, W), bool)
    if pisos[0].any():
        roca |= meseta(a, pisos, ROCA, suelo["n"], suelo["n"], 1, s=50)
    for i, (rampa, linea, ancho, sube, con) in enumerate(SIERRAS):
        d = d_sierra[i]
        if d.min() > ancho * 1.5:
            continue
        alt = (1 - d / ancho) * sube + n1 * .16 + n2 * .12 + n3 * .03
        alt = np.minimum(alt, np.minimum(d_senda - 3.2, d_rio - 2.6) * .3)
        alt[~mengua(tierra & ~lagos & ~lava & ~charca, 10)] = -1
        pisos = [abre(alt > c, 5) for c in (.1, .5, .82)]
        roca |= meseta(a, pisos, rampa, suelo["n"] if con else a.copy(), suelo["n"], 1 if con else 99, s=500 + i * 20)
    # Cumbres de atrás hacia delante: (celda x, celda y de la base, ancho, alto).
    viejas = sorted((
            (43, 13.6, 170, 120), (52, 12.6, 260, 205), (62, 13.6, 170, 122), (84, 12.8, 210, 160),
            (95, 12.2, 290, 222), (107, 12.6, 210, 150), (118, 12.4, 220, 175), (129.5, 12.4, 290, 230),
            (141, 13.4, 190, 135), (47, 16.2, 140, 78), (57.5, 16.4, 140, 88), (88.5, 16.2, 160, 98),
            (100.5, 15.8, 150, 82), (124.5, 16.0, 160, 94), (136, 16.2, 150, 86)), key=lambda q: q[1])
    todas = [(*q, 200 + i * 10, False) for i, q in enumerate(viejas)] + cumbres()
    for px_, py_, an, al, sem, volcan in sorted(todas, key=lambda q: q[1]):
        pico(a, roca, (px_ + MARGEN) * N, (py_ + MARGEN) * N, an, al, sem, volcan)
    # Mesas rojas al sudeste, en las dunas.
    mesa = np.full((H, W), -1.0)
    for mx, my, rx, ry, k in ((160, 88, 7.5, 4.6, 1.15), (152, 101.8, 4.6, 2.9, .85), (166.5, 77.5, 3.4, 2.3, .75)):
        mesa = np.maximum(mesa, (1 - np.sqrt(((cx - mx) / rx) ** 2 + ((cy - my) / ry) ** 2)) * 1.3 * k)
    mesa += n3 * .05
    mesa[~mengua(tierra, 14) | (cx < OX + PCOLS + 1) & (cy < OY + PFILAS + 1)] = -1
    cima = suelo["d"].copy()
    cima[:] = hx("dd9a62")[0]
    cima[z > .95] = hx("eab57c")[0]; cima[z < .04] = hx("c98552")[0]
    pisos = [abre(mesa > c, 4) for c in (.05, .62)]
    if pisos[0].any():
        roca |= meseta(a, pisos, MESA, cima, s=80)

    # Cascada: cae del segundo piso al lago.
    lx, col = int((113 + MARGEN) * N), np.abs(x - (113 + MARGEN) * N + np.round(n3 * 1.2)) < 11
    if X0 + 20 < lx < X0 + W - 20 and lago[:, lx - X0].any():
        borde_n = Y0 + np.where(lago[:, lx - X0])[0].min()
        cae = col & (y > borde_n - PISO * 3) & (y < borde_n + 5)
        a[crece(cae, 1) & roca] = CONTORNO
        a[cae] = CASCADA
        esp = ((x - lx) / 17) ** 2 + ((y - borde_n - 6) / 5) ** 2 + n3 * .3 < 1
        a[esp] = hx("f5ffe8")[0]

    # ── una letra por celda ──
    dentro = np.s_[BORDE:-BORDE, BORDE:-BORDE]
    lleno = lambda m: m[dentro].reshape(TROZO // N, N, TROZO // N, N).mean((1, 3))
    letra = bio[dentro][N // 2::N, N // 2::N].copy()
    letra[lleno(senda) > .45] = ord("=")
    letra[lleno(ribera) > .5] = ord(".")
    letra[lleno(charca | dulce | lava) > .4] = ord("~")
    letra[lleno(~tierra) > .3] = ord(" ")
    letra[lleno(roca) > .2] = ord("^")
    letra[lleno(puente) > .35] = ord("=")
    return a[dentro], letra


def trozo(t):
    """Pinta y guarda uno. Devuelve sus letras y su dibujo a 1/8."""
    global X0, Y0
    X0, Y0 = t[0] * TROZO - VX * N - BORDE, t[1] * TROZO - VY * N - BORDE
    a, letra = componer()
    if (a != HONDO).any():                                    # mar adentro no hace falta: detrás ya hay mar
        col, idx = np.unique(a.reshape(-1, 3) @ np.array([65536, 256, 1]), return_inverse=True)
        if len(col) <= 256:
            im = Image.fromarray(idx.reshape(TROZO, TROZO).astype(np.uint8), "P")
            im.putpalette(np.stack([col >> 16, col >> 8 & 255, col & 255], 1).astype(np.uint8).tobytes())
        else:
            im = Image.fromarray(a)
        im.save(SALE / f"t_{t[0]}_{t[1]}.png", optimize=True)
    return letra, np.asarray(Image.fromarray(a).reduce(8))


def datos(letra):
    """Repasa las letras del mapa entero y escribe el guion."""
    v = letra[VY:, VX:]                                       # la primera isla
    gy, gx = np.mgrid[0:PFILAS, 0:PCOLS] + .5                 # el estanque manda con la cuenta exacta de estanque.gd
    est = np.zeros((PFILAS, PCOLS), bool)
    for (ex, ey), (rx, ry) in ESTANQUE:
        est |= ((gx - ex) / rx) ** 2 + ((gy - ey) / ry) ** 2 < 1
    prad = v[OY:OY + PFILAS, OX:OX + PCOLS]
    prad[prad == ord("~")] = ord(".")
    prad[est] = ord("~")
    # Tierra a la que no se llega andando: como la roca.
    firme = ~np.isin(letra, [ord(c) for c in " ~^"])
    llega = np.zeros_like(firme)
    llega[VY + 60, VX + 90] = True
    n = 0
    while llega.sum() != n:
        n = llega.sum()
        for _ in range(8):
            q = np.pad(llega, 1)
            llega = firme & (llega | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
    print(f"tierra {firme.sum()} celdas; sin acceso {(firme & ~llega).sum()}")
    letra[firme & ~llega] = ord("^")
    malas = np.argwhere(np.isin(prad, [ord(" "), ord("^")]))
    if len(malas):
        print("OJO: la pradera antigua pierde celdas (fila, columna):", malas.tolist())
    cortes = set()
    for s in SENDAS_NUEVAS:                                   # y todas las sendas se andan de punta a punta
        for x, y in np.floor(VIEJA(s)[::20] / N - MARGEN).astype(int):
            if 4 < x + VX < COLS - 4 and 4 < y + VY < FILAS - 4 and not llega[y + VY, x + VX]:
                cortes.add((int(x), int(y)))
    if cortes:
        print("OJO: sendas cortadas en", sorted(cortes)[:20])
    (RAIZ / "godot/scripts/world/isla_datos.gd").write_text(
        "class_name IslaDatos\n## Lo escribe tools/tiles/isla.py. No editar a mano.\n"
        "## ' ' mar · ~ agua · ^ roca · = senda · . pradera · b bosque · n nieve · d dunas · c ciénaga · o otoño · v ceniza\n\n"
        f"const VIEJA := Rect2i({VX}, {VY}, 180, 120)   ## la primera isla\nconst FILAS: PackedStringArray = [\n"
        + "".join(f'\t"{"".join(map(chr, f))}",\n' for f in letra) + "]\n")


SALE = RAIZ / "godot/art/sprites/tiles/isla"


def escribe(procesos=4, solo=None):
    """Todo, o `solo` unos trozos sobre lo que ya hay."""
    SALE.mkdir(exist_ok=True)
    nx, ny = -(-(COLS + 2 * MARGEN) * N // TROZO), -(-(FILAS + 2 * MARGEN) * N // TROZO)
    todos = solo or [(i, j) for j in range(ny) for i in range(nx)]
    for i, j in todos:
        (SALE / f"t_{i}_{j}.png").unlink(missing_ok=True)
    c = TROZO // N
    letra, vista = np.zeros((ny * c, nx * c), np.uint8), np.zeros((ny * TROZO // 8, nx * TROZO // 8, 3), np.uint8)
    if solo:
        vista[:] = np.asarray(Image.open(SALE / "general.png").convert("RGB"))
        guion = (RAIZ / "godot/scripts/world/isla_datos.gd").read_text().split("[\n")[1]
        m = [list(f.strip(',').strip('"').encode()) for f in guion.replace("\t", "").splitlines() if f.startswith('"')]
        letra[:] = ord(" ")
        letra[MARGEN:MARGEN + FILAS, MARGEN:MARGEN + COLS] = m
    with Pool(procesos, maxtasksperchild=8) as p:
        for (i, j), (l, v) in zip(todos, p.imap(trozo, todos)):
            letra[j * c:(j + 1) * c, i * c:(i + 1) * c] = l
            vista[j * TROZO // 8:(j + 1) * TROZO // 8, i * TROZO // 8:(i + 1) * TROZO // 8] = v
    Image.fromarray(vista).quantize(255, dither=0).save(SALE / "general.png", optimize=True)
    m = MARGEN * N // 8                                       # y otra diminuta, sin margen, para el minimapa
    Image.fromarray(vista[m:m + FILAS * 2, m:m + COLS * 2]).reduce(4).save(SALE / "mini.png")
    datos(letra[MARGEN:MARGEN + FILAS, MARGEN:MARGEN + COLS].copy())


if __name__ == "__main__":
    escribe(solo=[tuple(map(int, q.split(","))) for q in sys.argv[1:]])   # isla.py 6,2 7,2 repinta esos dos
