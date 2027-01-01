"""Las cosas que salen en los fondos de novela: maderas, piedras, árboles, montañas, casas…"""
from math import cos, pi, sin

import numpy as np

from luz_vn import (H, W, X, Y, Trazo, borroso, caja, curva, elipse, mezcla, mueve, poli, rampa, rgb, ruido, suave)


# --- Materiales -------------------------------------------------------------------------
def madera(f, m, osc, cla, s=1, de_pie=False, rel=2, **k):
    """Veta a lo largo; `de_pie` = tabla vertical."""
    a, b = (5, 90) if de_pie else (90, 5)
    v = ruido(a, b, s, 3)
    hilo = ruido(a * .5, b * 1.6, s + 50, 2)
    nudo = np.abs(np.sin((v * 2.2 + (X if de_pie else Y) * .16) * pi))
    t = .5 + .34 * v + .22 * hilo - .2 * (nudo < .16)
    k.setdefault("pulido", .18)
    return f.pon(m, mezcla(osc, cla, np.clip(t, 0, 1)), rel, alto=hilo * .5, **k)


def piedra(f, m, osc, cla, s=1, rel=3, musgo=None, **k):
    v = ruido(26, 20, s, 5)
    c = mezcla(osc, cla, np.clip(.5 + .6 * v, 0, 1))
    if musgo is not None:
        c = np.where((ruido(34, 22, s + 9, 4) > .28)[..., None], mezcla(musgo, cla, np.clip(.15 + .3 * v, 0, 1)), c)
    return f.pon(m, c, rel, alto=v * 2.2, **k)


def metal(f, m, col, rel=3, **k):
    v = ruido(40, 30, 3, 4)
    k.setdefault("pulido", .7)
    return f.pon(m, rgb(col) * (1 + .22 * v)[..., None], rel, **k)


def tela(f, m, col, pliegue=11, s=1, fuerza=1.3, **k):
    """Cortina: pliegues verticales que se abren hacia abajo."""
    u = X / pliegue + ruido(70, 120, s, 2) * 1.1
    k.setdefault("pulido", .1)
    return f.pon(m, rgb(col) * (1 + .1 * ruido(3, 3, s, 1))[..., None], 1,
                 n=np.stack([np.sin(u * 2 * pi) * fuerza, np.zeros_like(X), np.ones_like(X)], 2), **k)


def sillares(f, x0, y0, an, al, osc, cla, s=1, ancho=34, alto=17, junta="2a2030", musgo=None, mascara=None, **k):
    """Pared de piedra a hiladas, cada bloque con su tono y su canto."""
    todo = caja(x0, y0, an, al) if mascara is None else mascara
    f.pon(todo, junta, **k)
    g = np.random.default_rng(s)
    t = Trazo()
    for i in range(int(al / alto) + 2):
        x = x0 - g.random() * ancho
        while x < x0 + an:
            w = ancho * (.7 + g.random() * .7)
            v = .84 + .3 * g.random()
            y = y0 + i * alto
            j = g.random(4) * min(2, alto / 9 - .6)
            t.poli([(x + 1 + j[0], y + 1 + j[1]), (x + w - 1 - j[2], y + 1 + j[3]), (x + w - 1 - j[1], y + alto - 1 - j[0]),
                    (x + 1 + j[3], y + alto - 1 - j[2])], (v / 1.3, v / 1.3, v / 1.3))
            x += w
    c, m = t.leer()
    v = ruido(20, 14, s, 5)
    col = mezcla(osc, cla, np.clip(.5 + .5 * v, 0, 1)) * (c[..., :1] * 1.3)
    if musgo is not None:
        q = (ruido(50, 30, s + 9, 4) > .34)[..., None]
        col = np.where(q, rgb(musgo) * c[..., :1] * 1.3, col)
    return f.pon(m & todo, col, 2 if alto > 13 else 1, alto=v * 1.8, **k)


# --- Cielo ------------------------------------------------------------------------------
def cielo(f, cols, hasta, sol=None, sol_col="fff0c0", r=200, k=.5):
    t = Y / hasta + ruido(260, 26, 77, 3) * .03
    c = rampa(cols, t)
    if sol:
        d = np.sqrt((X - sol[0]) ** 2 + ((Y - sol[1]) * 1.25) ** 2) / r
        c = c + rgb(sol_col) * (np.clip(1 - d, 0, 1) ** 2.2 * k)[..., None]
    f.pon(np.ones((H, W), bool), (0, 0, 0))
    f.propia[:] = c
    return c


def estrellas(f, n, hasta, s=1, k=1.):
    g = np.random.default_rng(s)
    for i in range(n):
        x, y = int(g.integers(2, W - 2)), int(g.random() ** 1.5 * hasta) + 2
        c = rgb(("dfe6ff", "aab4e0", "ffe9c0")[i % 3]) * (.25 + .75 * g.random() ** 2) * k * (1 - .6 * y / hasta)
        f.suma[y, x] += c
        if i % 14 == 0:
            for d in (-1, 1):
                f.suma[y + d, x] += c * .45
                f.suma[y, x + d] += c * .45


def nubes(f, cy, grueso, cols, sol, s=1, umbral=.05, sx=150, sy=34, fuerza=1., hasta=None):
    """Banco de nubes con volumen: la luz viene de `sol` (x, y)."""
    d = ruido(sx, sy, s, 5) + .35 * ruido(sx / 4, sy / 3, s + 3, 3)
    cuerpo = d - ((Y - cy) / grueso) ** 2
    a = suave(umbral, umbral + .34, cuerpo) * fuerza
    lx, ly = sol[0] - X, sol[1] - Y
    q = np.sqrt(lx * lx + ly * ly) + 1
    gy, gx = np.gradient(borroso(np.clip(cuerpo, 0, 1.2), 2))
    t = .5 - (gx * lx / q + gy * ly / q * 1.6) * 9 - .2 * np.clip(cuerpo - .5, 0, 1) + np.clip(1 - q / 260, 0, 1) * .3
    c = rampa(cols, t)
    if hasta:
        a = a * (1 - suave(hasta - 20, hasta, Y))
    f.propia = f.propia * (1 - a[..., None]) + c * a[..., None]


def cumulo(f, x, y, k, cols, sol=(-.5, -.8), s=1, fog=0.):
    """Nube suelta de algodón, hecha de bolas."""
    g = np.random.default_rng(s)
    alto = np.full((H, W), -1., np.float32)
    nx, ny = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for i in range(46):
        u = g.random() * 2 - 1
        h = (1 - abs(u) ** 1.7)
        bx, by = x + u * 52 * k, y - g.random() * 26 * h * k
        r = (4 + 10 * h * (.5 + .5 * g.random())) * k
        dx, dy = (X - bx) / r, (Y - by) / (r * .86)
        z = 1 - dx * dx - dy * dy
        q = (z > 0) & (Y < y + 3 * k + 2 * np.sin(X * .2 / k)) & (z * r + (by - y) * -.15 > alto)
        alto[q] = (z * r + (by - y) * -.15)[q]
        nx[q], ny[q] = dx[q], dy[q]
    m = alto > -1
    t = .46 + .42 * (nx * sol[0] + ny * sol[1]) + (y - Y) / (46 * k) * .34 - .1 + ruido(9, 7, s, 3) * .07
    c = rampa(cols, t)
    f.propia[m] = (c * (1 - fog) + f.propia * fog)[m]


# --- Lejos ------------------------------------------------------------------------------
def montes(f, picos, base, roca, nieve, s=1, fog=0., cota=.45, luz=-1):
    """Sierra: cada pico (x, ancho, alto) con aristas; nieve por encima de `cota`.
    `luz` = -1 si le da por la izquierda."""
    for i, (px, an, al) in enumerate(picos):
        z = s * 17 + i * 5
        h = np.clip(1 - np.abs(X[0] - px) / an, 0, 1)
        perfil = base - al * (h ** 1.12 + .1 * curva(X[0], 46, z, 5) * h ** .6 * (1.15 - h)) + (h <= 0) * 400
        m = Y >= perfil[None]
        m &= Y < base + 30
        bajo = (Y - (base - al)) / al        # 0 arriba, 1 abajo
        # Aristas: la principal baja en zigzag y de ella salen otras.
        eje = px + 20 * ruido(1, 30, z, 4, np.zeros_like(X), Y) * np.clip(bajo * 2, 0, 1)
        u = (X - eje) / (an * np.clip(bajo, .05, 2))
        pliegue = ruido(al * .34, al * .6, z + 2, 5, X + u * 14, Y - np.abs(X - eje) * .9)
        cara = np.tanh((X - eje) / 4) * .9 + pliegue * 1.15
        t = .5 + ruido(18, 12, z + 3, 4) * .35
        col = mezcla(*roca, np.clip(t, 0, 1))
        frio = bajo + pliegue * .2 + .08 * ruido(12, 9, z + 4, 3) + .1 * np.sign(cara) * luz * -1 * 0
        q = frio < cota
        col = np.where(q[..., None], mezcla(*nieve, np.clip(.75 + .3 * pliegue, 0, 1)), col)
        fb = np.clip(fog + suave(.35, 1.1, bajo) * .45, 0, 1)
        f.pon(m, col, n=np.stack([cara, np.full_like(X, -.45) + pliegue * .2, np.full_like(X, .8)], 2), alto=ruido(14, 10, z + 7, 4) * 1.6, fog=fb)


def loma(f, y, alto, cols, s=1, fog=0., escala=170, mata=.35, rel=10, ancho=30, **k):
    """Terreno ondulado; devuelve la línea de cresta."""
    c = y - alto * (.5 + .5 * curva(X[0], escala, s, 3)) + curva(X[0], 14, s + 5, 3) * mata * 2
    m = Y >= c[None]
    t = .5 + .4 * ruido(ancho * 2, ancho * .5, s + 1, 4) + .2 * ruido(7, 3, s + 2, 2)
    n = np.stack([ruido(escala * .6, 40, s + 3, 3) * .6, np.full_like(X, -1.), np.full_like(X, .55)], 2)
    f.pon(m, mezcla(*cols, np.clip(t, 0, 1)), n=n, alto=ruido(9, 4, s + 4, 3) * .7, fog=fog, **k)
    return c


# --- Plantas ----------------------------------------------------------------------------
class Copas:
    """Muchas hojas de una vez: se dibuja el color y, aparte, hacia dónde mira cada una."""

    def __init__(self):
        self.c, self.n = Trazo(), Trazo()

    def hoja(self, x, y, rx, ry, col, n, giro=0):
        n = np.array(n, float)
        n /= np.linalg.norm(n) + 1e-6
        self.c.elipse(x, y, rx, ry, col, giro)
        self.n.elipse(x, y, rx, ry, n * .5 + .5, giro)

    def pon(self, f, **k):
        c, m = self.c.leer()
        n = self.n.leer()[0] * 2 - 1
        return f.pon(m, c, n=n, **k)


def arbol(f, x, y, k, tonos, tronco, s=1, fog=0., sombra=None, flor=None):
    """Árbol de copa redonda hecho de matas de hojas."""
    g = np.random.default_rng(s)
    t = Trazo()
    t.poli([(x - 5 * k, y + 2), (x - 2.6 * k, y - 14 * k), (x - 2.4 * k, y - 34 * k), (x + 2.4 * k, y - 34 * k), (x + 2.8 * k, y - 14 * k), (x + 6 * k, y + 2)])
    for a, b in ((-12, -38), (11, -40), (1, -48)):
        t.linea([(x, y - 18 * k), (x + a * .4 * k, y - 28 * k), (x + a * k, y + b * k)], max(1, 2.4 * k))
    madera(f, t.m, *tronco, s=s, de_pie=True, rel=max(1, 2 * k), fog=fog)
    bolas = [(-15, -34, 13), (15, -35, 13), (0, -32, 14), (-9, -48, 13), (10, -50, 12), (0, -58, 11), (-20, -42, 8), (21, -45, 8)]
    cop = Copas()
    todo = []
    for bx, by, r in bolas:
        for _ in range(int(34 * min(1.4, max(.6, k)))):
            a, q = g.random() * 2 * pi, g.random() ** .5
            todo.append((bx + cos(a) * r * q, by + sin(a) * r * q * .9, bx, by, r, q))
    g.shuffle(todo)
    todo.sort(key=lambda p: -p[1] * .25 - (1 - p[5]) * 3 + p[5] * 0)
    todo = sorted(todo, key=lambda p: -(1 - p[5] ** 2) * 0 - p[1])      # de abajo arriba
    for hx, hy, bx, by, r, q in todo:
        n = np.array([(hx - bx) / r + hx / 34 + g.normal() * .28, (hy - by) / r * 1.1 + (hy + 42) / 34 + g.normal() * .28, .75])
        v = np.clip(.45 - n[1] * .28 - n[0] * .1 + g.normal() * .13, 0, 1)
        col = rampa(tonos, np.array([v]))[0]
        if flor and g.random() < .09:
            col = rgb(flor)
        rr = max(1, (1.7 + g.random() * 1.9) * k)
        cop.hoja(x + hx * k, y + hy * k, rr * 1.2, rr * .8, col, n, g.random() * pi)
    m = cop.pon(f, fog=fog)
    return m


def pino(f, x, y, k, tonos, tronco, nieve=None, s=1, fog=0.):
    g = np.random.default_rng(s)
    madera(f, caja(x - 2.5 * k, y - 12 * k, 5 * k, 13 * k), *tronco, de_pie=True, rel=1, fog=fog)
    cop = Copas()
    pisos = 8
    for i in range(pisos):
        y0 = y - (8 + i * 9) * k
        an = (27 - i * 3.1) * k
        for cap in range(2 if nieve else 1):
            for _ in range(int(46 - i * 3)):
                u = g.random() * 2 - 1
                hx = u * an
                hy = y0 - (1 - abs(u)) * 14 * k * (.25 + .75 * g.random())
                if cap:
                    if g.random() < .42:
                        continue
                    hy -= 3.2 * k
                    col, n = rgb(nieve) * (.9 + .12 * g.random()), (u * .6, -1, .5)
                    cop.hoja(x + hx, hy, 2.6 * k, 1.3 * k, col, n, u * .5)
                else:
                    v = np.clip(.5 + .3 * (1 - abs(u)) - .2 + g.normal() * .2 - (hy > y0 - 3 * k) * .25, 0, 1)
                    n = (u * 1.2 + g.normal() * .2, -.35 + g.normal() * .25, .7)
                    cop.hoja(x + hx, hy, 4.2 * k, 1.5 * k, rampa(tonos, np.array([v]))[0], n, u * .75 + g.normal() * .12)
    return cop.pon(f, fog=fog)


def hierba(f, zona, n, cols, s=1, y0=230, flores=(), alto=(2, 10), solo=None, clave=1.6):
    """Briznas sueltas, más altas cuanto más cerca; sólo donde `zona` es cierta."""
    g = np.random.default_rng(s)
    man = ruido(70, 26, s + 1, 3)
    q = []
    for _ in range(n):
        x, y = g.random() * W, y0 + (H + 8 - y0) * g.random() ** .8
        ix, iy = min(W - 1, int(x)), min(H - 1, int(y))
        if zona[iy, ix]:
            q.append((y, x, man[iy, ix]))
    q.sort()
    cop = Copas()
    for y, x, v in q:
        u = (y - y0) / (H - y0)
        h = (alto[0] + (alto[1] - alto[0]) * u ** clave) * (.6 + .8 * g.random())
        d = g.normal() * h * .35
        c = rampa(cols, np.array([np.clip(.5 + .4 * v + g.normal() * .2, 0, 1)]))[0]
        cop.c.linea([(x, y), (x + d * .4, y - h * .6), (x + d, y - h)], 1 + (u > .55) * .8, c)
        cop.n.linea([(x, y), (x + d * .4, y - h * .6), (x + d, y - h)], 1 + (u > .55) * .8, np.array([.5 + d / h * .5, .15, .8]))
        if flores and g.random() < .05:
            r = 1 + 1.3 * u
            cop.hoja(x + d, y - h - r, r * 1.2, r, flores[int(g.integers(len(flores)))], (0, -.7, .7))
    return cop.pon(f)


# --- Casas ------------------------------------------------------------------------------
def casa(f, x, y, an, al, muro, teja, luz="ffd98a", s=1, fog=0., encendida=1., alto_tejado=.86, chimenea=True, puerta=True, nieve=None):
    """Casa de entramado con tejado de tejas; `y` = suelo, `x` = su izquierda."""
    g = np.random.default_rng(s)
    h = an * alto_tejado
    if chimenea:
        cx = x + an * .72
        sillares(f, cx, y - al - h * .92, an * .13, h * .6, "6a5560", "9a8288", s, an * .1, an * .07, "3a2b38", fog=fog)
        f.pon(caja(cx - 1, y - al - h * .96, an * .13 + 2, max(1, an * .04)), "4a3844", fog=fog)
    m = caja(x, y - al, an, al)
    f.pon(m, mezcla(rgb(muro) * .82, muro, np.clip(.6 + .5 * ruido(12, 9, s, 4), 0, 1)), 1, fog=fog)
    f.rincon(caja(x - an * .1, y - al - 2, an * 1.2, max(3, al * .16)), max(1, al * .07), .75, m)
    g_ = max(1, round(an * .045))
    viga = Trazo()
    for bx in (x, x + an - g_, x + an * .5 - g_ / 2):
        viga.caja(round(bx), y - al, g_, al)
    viga.caja(x, round(y - al * .44), an, g_)
    viga.linea([(x + 2, y - al * .42), (x + an * .22, y)], g_)
    viga.linea([(x + an - 2, y - al * .42), (x + an * .78, y)], g_)
    f.pon(viga.m & m, "4f3540", 1, fog=fog)
    v = max(2, an * .17)
    for dx in (.16, .64):
        vx, vy = round(x + an * dx), round(y - al * .84)
        f.pon(caja(vx - 1, vy - 1, v + 2, v * 1.15 + 2), "3c2835", 1, fog=fog)
        c = mezcla(luz, "ffffff", np.clip(.2 - (Y - vy) / v * .2, 0, 1)) if encendida else rgb("4a5a86")
        f.pon(caja(vx, vy, v, v * 1.15), c, luz=encendida or .25, fog=fog * .5)
        if an > 18:
            f.pon(caja(vx + v / 2 - .5, vy, 1, v * 1.15) | caja(vx, vy + v * .55, v, 1), "3c2835", fog=fog)
        if an > 24:
            f.pon(caja(vx - 1, vy + v * 1.15 + 1, v + 2, 2), "6b4450", 1, fog=fog)
    if puerta and an > 20:
        px = x + an * .41
        f.pon(caja(px, y - al * .4, an * .18, al * .4) | elipse(px + an * .09, y - al * .4, an * .09, an * .07), "6b3f3c", 1, fog=fog)
    t = poli((x - an * .17, y - al + 2), (x + an * .1, y - al - h * .34), (x + an * .46, y - al - h), (x + an * .54, y - al - h), (x + an * .9, y - al - h * .34), (x + an * 1.17, y - al + 2))
    f.sombra(t, 1, max(1, al * .1), 1, .6, m)
    hil = max(2.2, an * .085)
    fila = np.floor((Y - (y - al)) / hil)
    u = (X - x) / (hil * 1.25) + (fila % 2) * .5
    w = (Y - (y - al)) / hil - fila
    tono = np.random.default_rng(s + 3).random((64, 64))[(fila.astype(int)) % 64, np.floor(u).astype(int) % 64]
    c = rgb(teja) * (.78 + .36 * tono + .12 * ruido(20, 12, s, 3))[..., None]
    c = c * np.where((w > .8) | (np.abs(u - np.floor(u) - .5) > .46), .62, 1.)[..., None]
    f.pon(t, c, 1, n=np.stack([(u - np.floor(u) - .5) * .8 + (X - x - an / 2) / an * .9, np.full_like(X, -.75) + w * .3, np.full_like(X, .8)], 2), fog=fog, pulido=.12)
    if nieve:
        b = y - al - h * .45 + curva(X[0], 9, s, 3)[None] * h * .2
        f.pon(t & (Y < b) | mueve(t, 0, -1) & (Y < b), nieve, 2, fog=fog)
    f.pon(caja(x + an * .5 - .5, y - al - h - an * .07, 1, an * .09), "d8b070", fog=fog)
    return m | t


# --- Objetos ----------------------------------------------------------------------------
def frasco(f, x, y, k, col, tipo=0, lleno=.7, brilla=.25):
    """Frasco de cristal apoyado en y."""
    if tipo == 0:
        m = elipse(x, y - 7 * k, 7 * k, 7 * k) | caja(x - 2.4 * k, y - 18 * k, 4.8 * k, 8 * k)
        al = 18
    elif tipo == 1:
        m = poli((x - 7 * k, y), (x - 2.4 * k, y - 12 * k), (x - 2.4 * k, y - 19 * k), (x + 2.4 * k, y - 19 * k), (x + 2.4 * k, y - 12 * k), (x + 7 * k, y))
        al = 19
    else:
        m = caja(x - 4.6 * k, y - 15 * k, 9.2 * k, 15 * k) | caja(x - 3 * k, y - 17 * k, 6 * k, 3 * k)
        al = 17
    m &= Y < y
    nivel = y - al * .62 * k * lleno * 1.2
    c = np.where((Y > nivel)[..., None], rgb(col), rgb(col) * .25 + rgb("8fa0b8") * .42)
    c = np.where((np.abs(Y - nivel) < .8)[..., None], np.minimum(rgb(col) * 1.5 + .12, 1), c)
    f.pon(m, c, max(1, 2.6 * k), pulido=1., luz=np.where(Y > nivel, brilla, .05))
    f.pon(caja(x - 2.6 * k, y - (al + 3) * k, 5.2 * k, 4 * k), "b98a5c", 1)
    q = caja(x - 4 * k, y - 10 * k, max(1, 1.4 * k), 5 * k) & m
    f.col[q] = 1
    f.propia[q] += .35
    return m


def libro(f, x, y, an, al, col, s=0):
    m = caja(x, y - al, an, al)
    f.pon(m, rgb(col) * (.95 + .12 * ruido(4, 14, s, 2))[..., None], 1, n=np.stack([(X - x - an / 2) / an * 1.6, np.zeros_like(X), np.ones_like(X)], 2), pulido=.15)
    for d in (.16, .8):
        f.pon(caja(x, round(y - al * d), an, 1), "e0b860", pulido=.6)
    return m


def vela(f, x, y, k=1., al=18, luz=1., r=90):
    """Vela con su llama; devuelve dónde está la llama."""
    f.pon(caja(x - 3 * k, y - al * k, 6 * k, al * k), "f2e2c4", 2, luz=.18 * luz)
    f.pon(elipse(x, y - al * k, 3 * k, 1.2 * k), "fff3d8", luz=.5 * luz)
    f.pon(elipse(x - 3 * k, y - (al - 5) * k, 1.3 * k, 4 * k), "f8ead0", 1, luz=.2 * luz)
    if luz:
        llama(f, x, y - al * k - 1, k * .9)
        f.foco(x, y - al * k - 6, 26, r, "ffae5a", 1.5 * luz)
        f.halo(x, y - al * k - 6, r * .85, "ff9a48", .2 * luz)
        f.halo(x, y - al * k - 6, 17 * k, "ffc070", .5 * luz)
    return x, y - al * k - 6


def llama(f, x, y, k):
    for d, c in ((1., "ff8a30"), (.7, "ffc250"), (.4, "fff4cf")):
        m = Trazo().curva([(x, y - 15 * k * d, 1), (x + 3.4 * k * d, y - 5 * k * d), (x, y), (x - 3.4 * k * d, y - 5 * k * d)], c)
        f.pon(m.m, c, luz=1.)


def hoguera(f, x, y, an, al, s=1, lenguas=9):
    """Fuego grande, por capas de lenguas."""
    for d, c in ((1., "c8402c"), (.84, "ee6a28"), (.64, "ffa038"), (.44, "ffd468"), (.24, "fff6d6")):
        u = (X - x) / (an * .5 * (.55 + .45 * d))
        c0 = np.clip(1 - u * u, 0, 1)
        h = al * d * c0 ** .6 * (.62 + .5 * np.abs(np.sin(X * lenguas / an * pi * .5 + 2.2 * ruido(40, 28, s, 2) + s)) + .25 * ruido(9, 30, s + 1, 2))
        m = (Y > y - h) & (Y <= y) & (c0 > 0)
        f.pon(m, c, luz=1.)


def brasas(f, x, y, n, rx, ry, s=1):
    g = np.random.default_rng(s)
    for i in range(n):
        a, q = -pi * g.random(), .25 + .75 * g.random()
        px, py = int(x + cos(a) * rx * q), int(y + sin(a) * ry * q)
        if 1 < px < W - 2 and 1 < py < H - 2:
            b = .5 + .5 * g.random()
            f.suma[py:py + 1 + (i % 4 == 0), px:px + 1 + (i % 4 == 0)] += rgb(("ffcf70", "ff8a3a", "ffe9b0")[i % 3]) * b


def humo(f, x, y, al, an, col, s=1, k=.5):
    """Columna de humo que se tuerce y se abre."""
    u = np.clip((y - Y) / al, 0, 1)
    eje = x + 16 * np.sin(u * 5 + s) * u + 12 * ruido(1, 40, s, 3, np.zeros_like(X), Y) * u
    r = an * (.25 + .9 * u)
    a = np.clip(1 - ((X - eje) / r) ** 2, 0, 1) * suave(0, .08, u) * (1 - suave(.55, 1, u)) * (.65 + .5 * ruido(26, 22, s + 1, 4))
    a = np.clip(a * k, 0, 1)[..., None]
    f.propia = f.propia * (1 - a) + rgb(col) * a
    f.col *= 1 - a


def rayos(f, m, col, k=.3, b=5):
    f.suma += rgb(col) * (borroso(m.astype(np.float32), b) * k)[..., None]


def rama(f, lado, s, hoja, tronco, arriba=True, n=150, largo=170, caida=46):
    """Rama oscura que enmarca una esquina. `lado` = -1 izquierda, 1 derecha."""
    g = np.random.default_rng(s)
    x0 = 0 if lado < 0 else W
    pts = [(x0 - lado * -12, 8 + 10)]
    t, cop = Trazo(), Copas()
    eje = [(x0 - lado * largo * i / 5, 14 + caida * (i / 5) ** 1.6 + g.normal() * 3) for i in range(6)]
    t.linea([(x0 + lado * 14, 10)] + eje, 4)
    for i in range(1, 6):
        t.linea([eje[i - 1], (eje[i][0] + lado * 4, eje[i][1] + 14 + g.random() * 12)], 1.6)
    f.pon(t.m, tronco, 1)
    for _ in range(n):
        u = g.random()
        x = x0 - lado * largo * u * 1.04
        y = 14 + caida * u ** 1.6 + (g.normal() * .6 - .1) * 20 * (1.15 - u * .6)
        r = 2.2 + g.random() * 2.4
        cop.hoja(x, y, r * 1.5, r * .7, rampa(hoja, np.array([g.random()]))[0], (g.normal() * .5, -.4 + g.normal() * .4, .8), g.random() * pi)
    cop.pon(f)


# --- Para la nieve y el agua --------------------------------------------------------------
def nevada(f, y, alto, cols, s=1, fog=0., escala=220, chispas=0):
    """Suelo de nieve con ventisqueros; devuelve su máscara."""
    c = y - alto * (.5 + .5 * curva(X[0], escala, s, 2))
    m = Y >= c[None]
    d = ruido(190, 26, s + 1, 3)
    f.pon(m, mezcla(*cols, np.clip(.62 + .3 * d + .14 * ruido(9, 3, s + 2, 3), 0, 1)), n=(0, -.85, .6), alto=d * 4.5 + ruido(16, 5, s + 3, 3) * .7, fog=fog)
    g = np.random.default_rng(s)
    for _ in range(chispas):
        x, yy = int(g.integers(W)), int(g.integers(min(H - 1, int(y)), H))
        if m[yy, x]:
            f.propia[yy, x] += .3
    return m


def huella(f, x, y, k, hueco, labio, m):
    """Pisada enorme, hundida: cuatro dedos y la planta."""
    t, b = Trazo(), Trazo()
    for dx, dy, rx, ry in ((0, 0, 23, 9), (-21, -9, 5.4, 3.3), (-8, -13, 5.8, 3.5), (7, -13, 5.8, 3.5), (20, -9, 5.4, 3.3)):
        t.elipse(x + dx * k, y + dy * k, rx * k, ry * k)
        b.elipse(x + dx * k, y + dy * k + .6 * k, (rx + 2.4) * k, (ry + 2) * k)
    f.pon(b.m & m, labio, 2.2 * k, n=(0, -.8, .6))
    f.pon(t.m & m, hueco, 3 * k, n=(0, -.55, .8), bulto=-1.3)
    f.rincon(t.m & ~mueve(t.m, 0, max(1, 3 * k)), 1, .5, t.m)


def agua(f, y0, tinte, k=.55, s=1, olas=1.):
    """Lo de arriba, del revés y temblando. Se llama con el paisaje ya puesto."""
    m = Y >= y0
    fb = f.fog[..., None]
    v = (f.col * .5 + f.propia) * (1 - fb) + f.niebla * fb
    d = np.clip((Y - y0) / 40, .1, 3)
    on = ruido(60, 5, s, 3) * d * 4 * olas
    sy = np.clip(np.round(2 * y0 - Y + on * .6).astype(int), 0, H - 1)
    sx = np.clip(np.round(X + on).astype(int), 0, W - 1)
    r = v[sy, sx]
    c = r * k + rgb(tinte) * (1 - k)
    b = ruido(46, 3.2, s + 4, 3)
    c = c + (suave(.34, .6, b) * .13 - suave(.3, .7, -b) * .08)[..., None]
    f.pon(m, c * .5, n=(0, -.9, .4), luz=1.3, pulido=.3)
    return m


def hielo(f, pts, cols=("3f6cae", "8cc4ee", "e4f6ff"), s=1, eje=None, rel=2, luz=.1, **k):
    """Bloque de hielo: dos caras, vetas dentro y canto brillante."""
    m = poli(*pts)
    xs = [p[0] for p in pts]
    x0, x1 = min(xs), max(xs)
    eje = x0 + (x1 - x0) * .58 if eje is None else eje
    cara = np.where(X < eje, -.5, .75)
    v = ruido(16, 70, s, 4, X + Y * .22)
    veta = np.abs(ruido(22, 50, s + 5, 3, X - Y * .35)) < .05
    t = np.clip(.5 + .36 * v - .16 * (X > eje), 0, 1)
    c = rampa(cols, t)
    c = np.where(veta[..., None], c * .5 + rgb(cols[-1]) * .5, c)
    f.pon(m, c, rel, n=np.stack([cara, np.full_like(X, -.25), np.full_like(X, .8)], 2), alto=v * 1.6, pulido=1., luz=luz, **k)
    ar = m & (np.abs(X - eje) < 1)
    f.propia[ar] += rgb(cols[-1]) * .22
    bo = m & ~mueve(m, 1, 1)
    f.propia[bo] += rgb(cols[-1]) * .25
    return m


def pelaje(f, m, col, s=1, rel=8, **k):
    v = ruido(5, 15, s, 3)
    return f.pon(m, rgb(col) * (1 + .3 * v)[..., None], rel, alto=v * 1.1, **k)


def junco(f, x, y, h, k, s=1, fog=0.):
    g = np.random.default_rng(s)
    cop = Copas()
    for i in range(9):
        d = g.normal() * .34
        q = h * (.5 + .5 * g.random())
        cop.c.linea([(x + i - 4, y), (x + d * q * .35, y - q * .6), (x + d * q, y - q)], 2 * k, rampa(("1d3a34", "3f6a4c", "7c9c58"), np.array([g.random()]))[0])
        cop.n.linea([(x + i - 4, y), (x + d * q * .35, y - q * .6), (x + d * q, y - q)], 2 * k, np.array([.5 + d, .3, .85]))
    cop.pon(f, fog=fog)
    for d, q in ((-.07, 1.), (.1, .84)):
        f.pon(Trazo().linea([(x, y), (x + d * h * .4, y - h * q * .6), (x + d * h, y - h * q)], 1.6 * k).m, "5c7a4c", fog=fog)
        a = Trazo().linea([(x + d * h * .9, y - h * q * .9), (x + d * h, y - h * q)], 5.5 * k).m
        f.pon(a, mezcla("5a3430", "8c5a40", np.clip(.5 + ruido(4, 4, s, 2), 0, 1)), 2, fog=fog)


def rana(f, x, y, k):
    V = ("3c7a42", "86c85a")
    def piel(m, r=2.):
        f.pon(m, mezcla(*V, np.clip(.55 + .4 * ruido(6 * k + 1, 5 * k + 1, 3, 3), 0, 1)), max(1, r * k), pulido=.5)
    for s in (-1, 1):
        piel(elipse(x + s * 11 * k, y - 4 * k, 7 * k, 5 * k))
        piel(elipse(x + s * 12 * k, y, 6 * k, 2 * k), 1)
    piel(elipse(x, y - 9 * k, 12 * k, 9.5 * k), 4)
    f.pon(elipse(x, y - 5 * k, 8 * k, 5 * k), "d8e8a8", 2 * k)
    for s in (-1, 1):
        piel(elipse(x + s * 7 * k, y - 18 * k, 4.6 * k, 4.6 * k))
        f.pon(elipse(x + s * 7 * k, y - 18.4 * k, 3 * k, 3 * k), "fbf3d0", luz=.25)
        f.pon(elipse(x + s * 6.5 * k, y - 18 * k, max(.8, 1.5 * k), max(.8, 1.9 * k)), "20202c")
    f.pon(Trazo().linea([(x - 6 * k, y - 11 * k), (x, y - 9.4 * k), (x + 6 * k, y - 11 * k)], max(1, 1.1 * k)).m, "2c5434")
