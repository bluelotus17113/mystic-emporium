"""La isla del Patio Natural: pradera en el centro y un bioma en cada rumbo.

    python3 tools/tiles/isla.py       (también lo llama generar.py)

Pinta el suelo entero (3200×2240, se dobla en el juego) y escribe `isla_datos.gd`: una
letra por celda que dice qué hay. La pradera de siempre (120×72 celdas) queda en el
centro sin moverse: ahí están las cosas del jugador, y ahí no puede haber ni roca ni agua.
La montaña va por pisos: cada uno es una mancha subida `PISO` píxeles con su pared debajo.
"""
import numpy as np
from PIL import Image, ImageFilter

from generar import N, RAIZ, UMBRA, VERDE, azar, hx, malla, variantes

COLS, FILAS, MARGEN = 180, 120, 10          # celdas del mapa y mar pintado alrededor
OX, OY = 30, 24                             # dónde cae la pradera antigua dentro del mapa
PCOLS, PFILAS = 120, 72
W, H = (COLS + 2 * MARGEN) * N, (FILAS + 2 * MARGEN) * N
PISO = 24
CONTORNO = hx("2b1b35")[0]
AGUA, HONDO, CASCADA = hx("52b9fe 3a7fc0 5cc4fe")   # el shader anima AGUA y CASCADA por su color exacto
ESTANQUE = [((96, 14.5), (5.0, 4.1)), ((100.5, 16.5), (4.4, 2.9))]       # como estanque.gd

NIEVE = dict(b="e6eefb", d="b4c6e6", c="ffffff", m="d3dff3")
DUNA = dict(b="ecd096", d="d2a566", c="f9e6b8", m="e2c184")
CIENAGA = dict(b="6f8f4a", d="4b6a44", c="98ad58", m="628246")
ROCA = "565575 6e7097 8d91b4 abb0cd c9cfe4"
MESA = "5a2f3c 84433f ad6142 cc8450 e6ae74"

# En celdas de la pradera antigua, como el resto del juego.
SENDAS = [
    [(74, 38), (83, 36), (90, 28), (96, 19)],
    [(45, 38), (33, 40), (22, 34), (12, 37), (-3, 35), (-14, 32)],
    [(64, 45), (70, 52), (80, 53), (95, 57), (108, 57), (120, 50), (127, 46)],
    [(48, 26), (46, 14), (43, 2), (42, -8), (43, -16)],
    [(22, 34), (17, 46), (8, 58), (-2, 68), (-8, 76)],
]


def px(c, r):
    """Celda de la pradera antigua → píxel de esta imagen."""
    return (c + OX + MARGEN) * N, (r + OY + MARGEN) * N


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


def ruido(paso, s, w=W, h=H):
    """Ondas suaves de -1 a 1, con bultos de unos `paso` píxeles."""
    gw, gh = w // paso + 4, h // paso + 4
    y, x = np.mgrid[0:gh, 0:gw]
    g = azar(x.ravel(), y.ravel(), s).reshape(gh, gw).astype(np.float32)
    g = Image.fromarray(g).resize((gw * paso, gh * paso), Image.BICUBIC)
    return np.asarray(g)[paso:paso + h, paso:paso + w] * 2 - 1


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
    H, W = a.shape[:2]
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
        col = x + np.round(ruido(26, s + 40 + l, W, H) * 3).astype(int)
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


def pico(a, ocupa, cx, base, w, h, s):
    """Una cumbre: cresta quebrada, solana a la izquierda, umbría a la derecha y nieve en lo alto."""
    x0, y0 = int(cx - w / 2 - 4), int(base - h - 8)
    v = np.s_[y0:int(base) + 14, x0:x0 + int(w) + 8]
    c, o = a[v], ocupa[v]
    ah, aw = o.shape
    x, y = malla(aw, ah)
    x, y = x + x0, y + y0

    def quiebro(t, paso, k):                                  # línea quebrada, sin curvas: es piedra
        f = np.floor(t / paso).astype(int)
        u = t / paso - f
        r = lambda q: azar(q.ravel(), 0, s + k).reshape(q.shape) * 2 - 1
        return r(f) * (1 - u) + r(f + 1) * u
    u = np.abs(x - cx) / (w / 2)
    alto = h * np.clip(1 - u, 0, 1) ** 1.12 + quiebro(x, 13, 1) * 9 * np.minimum(1, u * 3) + quiebro(x, 5, 2) * 2.5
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
    r = hx(ROCA)
    c[m] = r[np.clip(np.round(t[m]), 0, 4).astype(int)]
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
    y, x = np.mgrid[0:H // N, 0:W // N]
    k = azar(x.ravel(), y.ravel(), s).reshape(H // N, W // N)
    v = np.zeros_like(k, int)
    for hasta, cual in reversed(reparto):
        v[k < hasta] = cual
    return t[v].transpose(0, 2, 1, 3, 4).reshape(H, W, 3).copy()


def componer():
    x, y = malla(W, H)
    # Celdas del mapa con decimales, para razonar en las mismas medidas que el juego.
    cx, cy = x / N - MARGEN, y / N - MARGEN
    n1, n2, n3 = ruido(210, 1), ruido(70, 2), ruido(22, 3)

    # ── tierra y agua ──
    e = (np.abs((cx - 90) / 88) ** 2.6 + np.abs((cy - 60) / 58) ** 2.6) ** (1 / 2.6)
    tierra = e + n1 * .055 + n2 * .025 + n3 * .004 < .965
    fx, fy = np.maximum(np.abs(cx - 90) - PCOLS / 2, 0), np.maximum(np.abs(cy - 60) - PFILAS / 2, 0)
    claro = np.hypot(fx, fy)                                  # distancia a la pradera antigua, en celdas
    tierra |= np.hypot(np.maximum(np.abs(cx - 90) - PCOLS / 2 + 4, 0), np.maximum(np.abs(cy - 60) - PFILAS / 2 + 4, 0)) + n2 < 8
    estanque = np.zeros((H, W), bool)
    for (ex, ey), (rx, ry) in ESTANQUE:
        estanque |= ((cx - OX - ex) / rx) ** 2 + ((cy - OY - ey) / ry) ** 2 + n3 * .05 < 1
    lago = ((cx - 113) / 7.5) ** 2 + ((cy - 20.4) / 2.7) ** 2 + n3 * .06 < 1
    oasis = ((cx - 159) / 5.2) ** 2 + ((cy - 66) / 3.1) ** 2 + n3 * .08 < 1
    dulce = estanque | lago | oasis

    # ── biomas: n nieve, b bosque, d dunas, c ciénaga ──
    onda = n1 * 5 + n2 * 2.5 + n3 * .7
    bio = np.full((H, W), ord("."), np.uint8)
    bosque = (cx + onda < 42) | (((cx - 48) / 15) ** 2 + ((cy - 36.5) / 9.5) ** 2 + n2 * .25 < 1)
    bio[bosque] = ord("b")
    bio[(cx * .8 - (cy - 88) * .75 + onda < 40) & (cy + onda * .6 > 78)] = ord("c")
    bio[(cx + (cy - 60) * .22 + onda > 145) & (cy + onda > 44)] = ord("d")
    bio[cy + onda * .8 + np.abs(cx - 90) * .03 < 30] = ord("n")

    # ── suelos ──
    suelo = {
        ".": teselas(VERDE, [(.66, 0), (.82, 1), (.90, 2), (.955, 3), (.97, 4), (.985, 5), (1, 6)], 11),
        "b": teselas(UMBRA, [(.5, 0), (.7, 1), (.82, 2), (.95, 3), (1, 6)], 12),
        "c": teselas(CIENAGA, [(.6, 0), (.8, 1), (.9, 2), (1, 3)], 13),
        "d": teselas(DUNA, [(1, 0)], 14),
        "n": teselas(NIEVE, [(1, 0)], 15),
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
    for k, p in (("n", NIEVE), ("d", DUNA), ("c", CIENAGA), ("b", UMBRA)):
        m = bio == ord(k)
        a[m & ~mengua(m, 2)] = hx(p["m"])[0]
        a[filo(m)] = hx(p["d"])[0]
    prado = ((cx - 126) / 17) ** 2 + ((cy - 81) / 10) ** 2 + n2 * .3 < 1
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
    traza = np.ones((H, W), bool)
    for s in SENDAS:
        q = np.round(curva(s)).astype(int)
        ok = (q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < H)
        traza[q[ok, 1], q[ok, 0]] = False
    dist = lejos(~traza, 34) + n3 * 2.5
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

    # ── agua: arena, espuma, bajío y fondo ──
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

    # ── montañas ──
    # Cordillera del norte: un lomo con cumbres, abierto por el puerto de la senda.
    eje = 13.5 + n1 * 2.0 + np.abs(cx - 92) * .035
    ancho = 8.0 + n1 * 1.2
    cuerpo = 1 - np.abs(cy - eje) / ancho
    punta = np.clip(np.minimum((cx - 34) / 14, (150 - cx) / 14), -1, 1)
    paso = 1 - 1.9 * np.exp(-((cx - 73) / 6.2) ** 2)
    alt = (cuerpo * .8 + .15) * np.minimum(punta, paso) + n2 * .07 + n3 * .025
    alt -= np.clip(cy - 20.5 - n2 + 3.2 * np.exp(-((cx - 113) / 8.5) ** 4), 0, 9) * .3   # hueco para el lago
    alt[cy > 23.2] = -1
    alt[~mengua(tierra, 8)] = -1
    corte = [.08, .46]
    norte = slice(0, 40 * N)                                  # no hace falta mirar más abajo
    pisos = [abre(alt[norte] > c, 5) for c in corte]
    pisos = [p & ~crece(lago[norte], 2) for p in pisos]
    z = azar(x // 5, y // 3, 27).reshape(H, W)
    roca = np.zeros((H, W), bool)
    roca[norte] = meseta(a[norte], pisos, ROCA, suelo["n"][norte], suelo["n"][norte], 1, s=50)
    # Cumbres de atrás hacia delante: (celda x, celda y de la base, ancho, alto).
    for i, (mx, my, an, al) in enumerate(sorted((
            (43, 13.6, 170, 120), (52, 12.6, 260, 205), (62, 13.6, 170, 122), (84, 12.8, 210, 160),
            (95, 12.2, 290, 222), (107, 12.6, 210, 150), (118, 12.4, 220, 175), (129.5, 12.4, 290, 230),
            (141, 13.4, 190, 135), (47, 16.2, 140, 78), (57.5, 16.4, 140, 88), (88.5, 16.2, 160, 98),
            (100.5, 15.8, 150, 82), (124.5, 16.0, 160, 94), (136, 16.2, 150, 86)), key=lambda q: q[1])):
        pico(a, roca, (mx + MARGEN) * N, (my + MARGEN) * N, an, al, 200 + i * 10)
    # Mesas rojas al sudeste, en las dunas.
    mesa = np.full((H, W), -1.0)
    for mx, my, rx, ry, k in ((160, 88, 7.5, 4.6, 1.15), (152, 101.8, 4.6, 2.9, .85), (166.5, 77.5, 3.4, 2.3, .75)):
        mesa = np.maximum(mesa, (1 - np.sqrt(((cx - mx) / rx) ** 2 + ((cy - my) / ry) ** 2)) * 1.3 * k)
    mesa += n3 * .05
    mesa[~mengua(tierra, 14) | (cx < OX + PCOLS + 1) & (cy < OY + PFILAS + 1)] = -1
    cima = suelo["d"].copy()
    cima[:] = hx("dd9a62")[0]
    cima[z > .95] = hx("eab57c")[0]; cima[z < .04] = hx("c98552")[0]
    sur = np.s_[75 * N:125 * N, 145 * N:190 * N]
    roca[sur] |= meseta(a[sur], [abre(mesa[sur] > c, 4) for c in (.05, .62)], MESA, cima[sur], s=80)

    # Cascada: cae del segundo piso al lago.
    lx = int((113 + MARGEN) * N)
    col = np.abs(x - lx + np.round(n3 * 1.2)) < 11
    borde_n = np.where(lago[:, lx])[0].min()
    arriba = np.where(~roca[:borde_n, lx])[0].max() if (~roca[:borde_n, lx]).any() else 0
    cae = col & (y > borde_n - PISO * 3) & (y < borde_n + 5)
    a[crece(cae, 1) & roca] = CONTORNO
    a[cae] = CASCADA
    esp = ((x - lx) / 17) ** 2 + ((y - borde_n - 6) / 5) ** 2 + n3 * .3 < 1
    a[esp] = hx("f5ffe8")[0]

    # ── una letra por celda ──
    lleno = lambda m: m.reshape(H // N, N, W // N, N).mean((1, 3))[MARGEN:-MARGEN, MARGEN:-MARGEN]
    centro = bio[MARGEN * N + N // 2:-MARGEN * N:N, MARGEN * N + N // 2:-MARGEN * N:N]
    letra = centro.copy()
    letra[lleno(senda) > .45] = ord("=")
    letra[lleno(ribera) > .5] = ord(".")
    letra[lleno(charca | dulce) > .4] = ord("~")
    letra[lleno(~tierra) > .3] = ord(" ")
    letra[lleno(roca) > .2] = ord("^")
    # El estanque manda con la cuenta exacta de estanque.gd.
    gy, gx = np.mgrid[0:PFILAS, 0:PCOLS] + .5
    est = np.zeros((PFILAS, PCOLS), bool)
    for (ex, ey), (rx, ry) in ESTANQUE:
        est |= ((gx - ex) / rx) ** 2 + ((gy - ey) / ry) ** 2 < 1
    prad = letra[OY:OY + PFILAS, OX:OX + PCOLS]
    prad[(prad == ord("~"))] = ord(".")
    prad[est] = ord("~")
    # Tierra a la que no se llega andando (la trasera de la montaña): como la roca.
    firme = ~np.isin(letra, [ord(c) for c in " ~^"])
    llega = np.zeros_like(firme); llega[60, 90] = True
    while True:
        q = np.pad(llega, 1)
        mas = firme & (llega | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
        if (mas == llega).all():
            break
        llega = mas
    letra[firme & ~llega] = ord("^")
    malas = np.argwhere(np.isin(prad, [ord(" "), ord("^")]))
    if len(malas):
        print("OJO: la pradera antigua pierde celdas (fila, columna):", malas.tolist())
    filas = ["".join(map(chr, f)) for f in letra]
    guion = ("class_name IslaDatos\n## Lo escribe tools/tiles/isla.py. No editar a mano.\n"
             "## ' ' mar · ~ agua · ^ roca · = senda · . pradera · b bosque · n nieve · d dunas · c ciénaga\n\n"
             f"const PRADERA := Vector2i({OX}, {OY})\nconst FILAS: PackedStringArray = [\n"
             + "".join(f'\t"{f}",\n' for f in filas) + "]\n")
    return a, guion, letra


def escribe_datos():
    """Escribe el guion con las celdas y devuelve el dibujo."""
    a, guion, _ = componer()
    (RAIZ / "godot/scripts/world/isla_datos.gd").write_text(guion)
    return a


if __name__ == "__main__":
    Image.fromarray(escribe_datos()).save(RAIZ / "godot/art/sprites/tiles/isla.png", optimize=True)
