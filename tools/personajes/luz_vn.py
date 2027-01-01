"""Motor de los fondos de novela: se pinta material y relieve, y la luz se calcula al final.

Cada forma deja en el lienzo su color, hacia dónde mira cada punto y cuánta niebla tiene
delante. `revela` enciende las luces sobre todo eso a la vez, así que las sombras, los
reflejos y el color del ambiente salen iguales en toda la escena. Al final se reduce a una
paleta corta con trama, que es lo que la deja en pixel art.
"""
from math import cos, pi, sin

import cairo
import numpy as np
from PIL import Image

W, H = 640, 360
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 - .47
TRAMA = np.tile(BAYER, (H // 4, W // 4))


def rgb(c):
    if isinstance(c, str):
        return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
    return np.asarray(c, np.float32)


def mezcla(a, b, t):
    t = np.asarray(t, np.float32)
    return rgb(a) * (1 - t[..., None]) + rgb(b) * t[..., None]


def rampa(cols, t):
    """Color de una rampa; `t` de 0 a 1, con transición suave."""
    c = np.stack([rgb(x) for x in cols])
    t = np.clip(t, 0, 1) * (len(c) - 1)
    i = np.minimum(t.astype(int), len(c) - 2)
    u = (t - i)[..., None]
    return c[i] * (1 - u) + c[i + 1] * u


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def borroso(a, r):
    """Desenfoque (tres pasadas de caja) sin salir del lienzo."""
    r = int(round(r))
    if r < 1:
        return a.astype(np.float32)
    a = a.astype(np.float32)
    for eje in (0, 1) * 2:
        b = np.moveaxis(a, eje, 0)
        p = np.pad(b, [(r + 1, r)] + [(0, 0)] * (b.ndim - 1), "edge").cumsum(0, dtype=np.float64)
        a = np.moveaxis(((p[2 * r + 1:] - p[:-2 * r - 1]) / (2 * r + 1)).astype(np.float32), 0, eje)
    return a


def ruido(sx, sy, semilla, octavas=4, x=None, y=None):
    """Ruido de valor en -1..1; `sx`, `sy` = tamaño de la mancha más grande."""
    x, y = X if x is None else x, Y if y is None else y
    s, k, total = 0, 1., 0
    for o in range(octavas):
        g = np.random.default_rng(abs(int(semilla * 31)) + o).random((64, 64)).astype(np.float32) * 2 - 1
        u, v = x / sx * 2 ** o + 7.3 * o, y / sy * 2 ** o + 3.1 * o
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        u, v = u - i, v - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        i, j, i1, j1 = i % 64, j % 64, (i + 1) % 64, (j + 1) % 64
        s = s + k * ((g[j, i] * (1 - u) + g[j, i1] * u) * (1 - v) + (g[j1, i] * (1 - u) + g[j1, i1] * u) * v)
        total += k
        k *= .5
    return np.clip(s / total * 1.7, -1, 1)


def curva(x, escala, semilla, octavas=4):
    return ruido(escala, 1, semilla, octavas, np.asarray(x, np.float32)[None], np.zeros((1, len(x)), np.float32) + .5)[0]


class Trazo:
    """Dibujo de cairo sin suavizar: sirve de máscara y, si se pinta con colores, también de color."""

    def __init__(self):
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = self.c = cairo.Context(self.s)
        c.set_antialias(cairo.ANTIALIAS_NONE)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)

    def color(self, col):
        self.c.set_source_rgb(*map(float, rgb(col)))

    def poli(self, pts, col="ffffff"):
        self.color(col)
        self.c.move_to(*pts[0])
        for p in pts[1:]:
            self.c.line_to(*p)
        self.c.close_path()
        self.c.fill()
        return self

    def caja(self, x, y, an, al, col="ffffff"):
        self.color(col)
        self.c.rectangle(x, y, an, al)
        self.c.fill()
        return self

    def elipse(self, x, y, rx, ry, col="ffffff", giro=0):
        self.color(col)
        self.c.save()
        self.c.translate(x, y)
        self.c.rotate(giro)
        self.c.scale(max(rx, .1), max(ry, .1))
        self.c.arc(0, 0, 1, 0, 2 * pi)
        self.c.restore()
        self.c.fill()
        return self

    def curva(self, pts, col="ffffff"):
        """Forma cerrada que pasa redonda por los puntos; con un tercer valor, esquina viva."""
        self._por(pts, True)
        self.color(col)
        self.c.fill()
        return self

    def linea(self, pts, g=1, col="ffffff"):
        self._por(pts, False)
        self.color(col)
        self.c.set_line_width(g)
        self.c.stroke()
        return self

    def _por(self, pts, cerrada):
        n = len(pts)
        q = [np.array(p[:2], float) for p in pts]
        viva = [len(p) > 2 for p in pts]
        self.c.move_to(*q[0])
        for i in range(n if cerrada else n - 1):
            a, b = q[i], q[(i + 1) % n]
            if cerrada or 0 < i:
                p = q[i - 1]
            else:
                p = a
            s = q[(i + 2) % n] if cerrada or i + 2 < n else b
            ta = a if viva[i] else a + (b - p) / 6
            tb = b if viva[(i + 1) % n] else b - (s - a) / 6
            self.c.curve_to(*ta, *tb, *b)
        if cerrada:
            self.c.close_path()

    def leer(self):
        self.s.flush()
        a = np.frombuffer(self.s.get_data(), np.uint8).reshape(H, W, 4)
        return a[..., [2, 1, 0]].astype(np.float32) / 255, a[..., 3] > 127

    @property
    def m(self):
        return self.leer()[1]


def poli(*p):
    return Trazo().poli(p).m


def caja(x, y, an, al):
    m = np.zeros((H, W), bool)
    m[max(0, round(y)):max(0, round(y + al)), max(0, round(x)):max(0, round(x + an))] = True
    return m


def elipse(x, y, rx, ry, giro=0):
    return Trazo().elipse(x, y, rx, ry, giro=giro).m


def mueve(m, dx, dy):
    dx, dy = round(dx), round(dy)
    s = np.zeros_like(m)
    s[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
    return s


class Escena:
    def __init__(self, niebla="8090b0"):
        self.col = np.zeros((H, W, 3), np.float32)
        self.n = np.zeros((H, W, 3), np.float32)
        self.n[..., 2] = 1
        self.pulido = np.zeros((H, W), np.float32)      # cuánto brilla
        self.propia = np.zeros((H, W, 3), np.float32)   # luz que sale de la propia cosa
        self.fog = np.zeros((H, W), np.float32)
        self.sol = np.ones((H, W), np.float32)          # lo que llega de la luz grande
        self.oc = np.ones((H, W), np.float32)           # rincones
        self.suma = np.zeros((H, W, 3), np.float32)     # resplandores por encima de todo
        self.niebla = np.broadcast_to(rgb(niebla), (H, W, 3)).copy()
        self.focos = []

    # --- Poner cosas -----------------------------------------------------------------
    def pon(self, m, col, rel=0, n=(0, 0, 1), alto=None, pulido=0., fog=0., luz=0., bulto=1.):
        """Pinta la máscara. `rel` = radio del canto redondeado; `alto` = relieve fino (ruido)."""
        if not m.any():
            return m
        fy, fx = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))    # sólo el trozo que toca
        b = int(rel * 3) + 2
        z = np.s_[max(0, fy[0] - b):fy[-1] + b + 1, max(0, fx[0] - b):fx[-1] + b + 1]

        def corta(v):
            v = np.asarray(v, np.float32)
            return v[z] if v.shape[:2] == (H, W) else v
        mm = m[z]
        col = np.broadcast_to(corta(rgb(col)), mm.shape + (3,))
        nn = np.broadcast_to(corta(n), mm.shape + (3,)).astype(np.float32).copy()
        if rel:
            g = mm.astype(np.float32)
            h = (borroso(g, rel) + borroso(g, max(1, rel / 3)) * .45) * rel * 1.5 * bulto
            gy, gx = np.gradient(h)
            nn[..., 0] -= gx
            nn[..., 1] -= gy
        if alto is not None:
            gy, gx = np.gradient(corta(alto))
            nn[..., 0] -= gx
            nn[..., 1] -= gy
        nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-6
        lz = corta(luz)
        for a, v in ((self.col, col), (self.n, nn), (self.pulido, corta(pulido)), (self.fog, corta(fog)), (self.sol, 1), (self.oc, 1),
                     (self.propia, col * (lz[..., None] if lz.ndim == 2 else lz))):
            a[z][mm] = v[mm] if isinstance(v, np.ndarray) and v.ndim >= 2 else v
        return m

    def dibuja(self, t, rel=0, **k):
        """Un Trazo con sus propios colores."""
        c, m = t.leer()
        return self.pon(m, c, rel, **k)

    def sombra(self, m, dx=0, dy=0, b=2, k=.6, solo=None):
        """Sombra de `m` sobre lo que ya hay puesto; se llama antes de poner lo que la echa."""
        s = borroso(mueve(m, dx, dy), b) * k
        if solo is not None:
            s = s * solo
        self.sol *= 1 - s
        self.oc *= 1 - s * .55

    def rincon(self, m, b=5, k=.5, solo=None):
        s = borroso(m, b) * k
        self.oc *= 1 - (s if solo is None else s * solo)

    def proyecta(self, m, suelo, sesgo, largo, b=1, k=.65, solo=None):
        """Sombra tumbada en el suelo de algo plantado en y=`suelo`: por cada punto de alto,
        `largo` puntos hacia abajo y `sesgo` hacia un lado."""
        y = suelo - (Y - suelo) / largo
        x = X - (suelo - y) * sesgo
        iy, ix = np.round(y).astype(int), np.round(x).astype(int)
        ok = (iy >= 0) & (iy < H) & (ix >= 0) & (ix < W) & ((Y - suelo) * np.sign(largo) >= 0)
        s = np.zeros((H, W), bool)
        s[ok] = m[iy[ok], ix[ok]]
        self.sombra(s, 0, 0, b, k, solo)

    def foco(self, x, y, z, r, col, k=1.):
        self.focos.append((x, y, z, r, rgb(col), k))

    def halo(self, x, y, r, col, k=.5, ry=None, p=2.):
        d = np.sqrt(((X - x) / r) ** 2 + ((Y - y) / (ry or r)) ** 2)
        self.suma += rgb(col) * (np.clip(1 - d, 0, 1) ** p * k)[..., None]

    def velo(self, t, col=None):
        """Niebla por encima de lo puesto."""
        self.fog = 1 - (1 - self.fog) * (1 - np.clip(t, 0, 1))

    # --- Revelado --------------------------------------------------------------------
    def revela(self, ambiente, sol=None, dir_=(-.5, -.6, .6), colores=96, vin=.35, trama=.036, bloom=.25, abajo=None):
        """`ambiente` = color de la sombra; `abajo` = luz que rebota del suelo."""
        n = self.n
        amb = np.broadcast_to(rgb(ambiente), (H, W, 3)).copy()
        if abajo is not None:
            amb = amb + rgb(abajo) * np.clip(n[..., 1:2], 0, 1)
        amb = amb * (.82 - .25 * n[..., 1:2])
        luz = amb * self.oc[..., None]
        bri = np.zeros((H, W, 3), np.float32)

        def da(lx, ly, lz, c, peso):
            d = np.clip(n[..., 0] * lx + n[..., 1] * ly + n[..., 2] * lz, 0, None)
            hx, hy, hz = lx, ly, lz + 1
            q = np.sqrt(hx * hx + hy * hy + hz * hz) + 1e-6
            e = np.clip((n[..., 0] * hx + n[..., 1] * hy + n[..., 2] * hz) / q, 0, 1) ** 26
            return (c * (d * peso)[..., None], c * (e * peso * self.pulido)[..., None])

        if sol is not None:
            v = rgb(dir_) / np.linalg.norm(rgb(dir_))
            a, b = da(v[0], v[1], v[2], rgb(sol), self.sol)
            luz, bri = luz + a, bri + b
        for x, y, z, r, c, k in self.focos:
            dx, dy = x - X, y - Y
            d = np.sqrt(dx * dx + dy * dy + z * z)
            peso = k * np.clip(1 - np.sqrt(dx * dx + dy * dy) / (r * 2.6), 0, 1) ** 1.5 / (1 + (d / r) ** 2 * .9) * (.35 + .65 * self.oc)
            a, b = da(dx / d, dy / d, z / d, c, peso)
            luz, bri = luz + a, bri + b
        s = self.col * luz + bri + self.propia
        f = self.fog[..., None]
        s = s * (1 - f) + self.niebla * f + self.suma
        s = np.clip(s, 0, 2)
        if bloom:
            s = s + borroso(np.clip(s - .8, 0, 1), 7) * bloom * 2
        mx = s.max(2, keepdims=True) + 1e-6      # las luces no se queman: se comprime el brillo, no el color
        m2 = np.where(mx > .75, .75 + .25 * np.tanh((mx - .75) * 2.2), mx)
        bl = np.clip((mx - 1.05) / 2.2, 0, .6)
        suelto = np.where(s > .75, .75 + .25 * np.tanh((s - .75) * 2.2), s)     # mitad por canal: el fuego tira a amarillo
        s = .35 * (s * (m2 / mx) * (1 - bl) + m2 * bl) + .65 * suelto
        d = ((X - W / 2) / (W * .62)) ** 2 + ((Y - H * .46) / (H * .74)) ** 2
        s *= (1 - vin * np.clip(d - .35, 0, 1))[..., None]
        return reduce(s, colores, trama)


def reduce(s, colores, trama):
    s = np.clip(s, 0, 1)
    im = Image.fromarray((s * 255).astype(np.uint8))
    p = im.quantize(colores, Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE).getpalette()
    p = np.array(p, np.float32).reshape(-1, 3)[:colores] / 255
    q = s + (TRAMA * trama)[..., None]
    peso = np.array([.55, .75, .45], np.float32)
    mejor = np.full((H, W), 9., np.float32)
    sale = np.zeros((H, W, 3), np.float32)
    for c in p:
        d = (((q - c) * peso) ** 2).sum(2)
        k = d < mejor
        mejor[k] = d[k]
        sale[k] = c
    return (sale * 255 + .5).astype(np.uint8)
