"""Muebles y objetos: volúmenes 3D (campos de distancia) vistos en 3/4 y
volcados a pixel art con la luz, las rampas y el contorno de los personajes.

Un objeto se compone en unidades ≈ píxel: x a la derecha, y arriba, z hacia
quien mira. En cajas y cilindros `y` es la BASE; en bolas y toros, el centro.
El tamaño final lo manda la medida del sprite, no la ficha.
"""
from math import cos, sin, radians

import numpy as np

RAMPA = {k: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in v.split()], np.uint8) for k, v in {
    "madera": "52333f 7c4238 a5633f c98a52 ebb878", "oscura": "35222a 4f2f35 70443c 905f49 b58560",
    "clara": "8a5540 b87f4b dba561 f2cd8c fbe8b8", "hierro": "1f1d25 2f354f 454e74 6b75a0 a9b0d0",
    "piedra": "404973 656e97 8a91b4 aeb3cd e4e6ee", "calida": "5a4750 82707c a8949c cbb9b8 efe4d6",
    "oro": "7a3a28 b8662e e29a40 f6c964 fdf0b8", "rojo": "4a1c34 842840 bd3644 e2614f f9a888",
    "azul": "2a2f5c 3b4a8c 4b6cc0 6f9ce2 b8d8f6", "verde": "2f5753 3b7d4f 63ab3e 9ccb52 dcea86",
    "hoja": "234a55 2f6f57 459a58 74c060 c4e47c", "violeta": "3a2058 54307c 7440a8 9668d0 c4a0f0",
    "crema": "a8876c cdb08c ead2a6 f6e4c0 fffbe8", "blanco": "8f8aa8 b3aec6 d6d3e2 efeef4 ffffff",
    "cristal": "2f7f9e 4fa4b8 6dc2ca 9cecd0 f5ffe8", "amatista": "4a2878 7240b8 9d6dff c89bff f5ecff",
    "ladrillo": "52333f 82404a ac5648 d07c58 f0ac7c", "fuego": "d8432f ff7a30 ffb040 ffe07a fffbe0",
    "negro": "17151d 1f1d25 2b2c40 3e4364 6f79a6", "rosa": "a04a68 d87890 f4a4ac fcc8c4 fff0ea",
    "paja": "8a5c28 b98a34 dcb04c f2d070 fbeca8", "naranja": "8a3a28 c85a2c ee8434 ffb050 ffe0a0",
    "turquesa": "234a55 2f6f7e 4098aa 62bcc4 a8ece0", "tierra": "3a2830 523a3a 70503f 8d6a4e ac8860",
    "bosque": "1c3a48 24574e 34794f 55a056 8fcb66", "pino": "1a3344 204a4c 2b6650 45895a 74b46a", "cerezo": "7a3a5c b05a7c dc8a9c f6b4b8 ffe2dc",
    "agua": "2f6fae 3f8fd0 52b9fe 8cd6ff e4f8ff", "caldero": "17132a 261f42 383060 524a86 8880c8",
}.items()}
LUCE = {"fuego", "agua"}                      # apenas sombrean: brillan solos
CONTORNO = np.array([0x2B, 0x1B, 0x35], np.uint8)
LUZ = np.array([-.5, .74, .46]) / np.linalg.norm([-.5, .74, .46])
INCL = radians(30)
ARR, FRE = np.array([0, cos(INCL), -sin(INCL)]), np.array([0, sin(INCL), cos(INCL)])


def azar(a, b=0, s=0):
    a, b = np.atleast_1d(np.floor(a)).astype(np.int64), np.atleast_1d(np.floor(b)).astype(np.int64)
    n = (a * 73856093) ^ (b * 19349663) ^ (s * 83492791)
    n = ((n ^ (n >> 13)) * 1274126177) & 0x7FFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


# texturas: desplazan el tono según la posición local
TEX = {
    "tv": lambda x, y, z: -1. * ((x + 100.5) % 5 < 1),
    "th": lambda x, y, z: -1. * ((y + 100) % 5 < 1),
    "tz": lambda x, y, z: -1. * ((z + 100.5) % 4 < 1),
    "veta": lambda x, y, z: -.8 * (azar((x + 60) / 6, y + 60, 3) > .82),
    "ladrillo": lambda x, y, z: -1.3 * (((y + 100) % 4 < 1) | ((x + 100 + ((y + 100) // 4 % 2) * 3.5) % 7 < 1))
    + (azar((x + 100 + ((y + 100) // 4 % 2) * 3.5) / 7, (y + 100) / 4, 2) - .5) * 1.2,
    "silla": lambda x, y, z: -.9 * (np.abs((x + 100) % 6 - 3) + np.abs((y + 100) % 6 - 3) < 1.2),
    "mota": lambda x, y, z: (azar((x + 60) / 2, (y + z + 60) / 2, 5) > .85) * 1. - (azar((x + 61) / 2, (y - z + 60) / 2, 6) > .85),
    "paja": lambda x, y, z: (azar(x + 60, (y + 60) / 3, 5) > .72) * 1. - (azar(x + 60, (y + 60) / 3, 6) > .7) * 1.2,
}


class Obj:
    def __init__(self, sombra=True, t=1.0, cara=None):
        self.p, self.d = [], []
        self.sombra, self.t = sombra, t
        self.inc = INCL if cara is None else radians(cara)

    def _mas(self, f, mat, tex, quita=False):
        self.p.append((f, mat, TEX.get(tex, tex), quita))
        return self

    @staticmethod
    def _loc(c, rx=0, ry=0, rz=0):
        c = np.array(c, float)
        m = np.eye(3)
        for a, (i, j) in ((rx, (1, 2)), (ry, (2, 0)), (rz, (0, 1))):
            if a:
                r = np.eye(3); a = radians(a)
                r[i, i] = r[j, j] = cos(a); r[i, j], r[j, i] = -sin(a), sin(a)
                m = r @ m
        return lambda P: (P - c) @ m

    def B(self, x, y, z, w, h, d, mat="madera", r=.5, tex=None, quita=False, **rot):
        """Caja."""
        loc, m = self._loc((x, y + h / 2, z), **rot), np.array([w, h, d]) / 2 - r

        def f(P):
            q = loc(P); a = np.abs(q) - m
            return np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0) - r, q
        return self._mas(f, mat, tex, quita)

    def C(self, x, y, z, r, h, mat="madera", r2=None, eje="y", red=.4, tex=None, quita=False, **rot):
        """Cilindro o cono (r abajo, r2 arriba). Con eje x/z, `y` es el centro."""
        r2 = r if r2 is None else r2
        if eje == "y":
            loc = self._loc((x, y + h / 2, z), **rot)
        else:
            loc = self._loc((x, y, z), **({"rz": -90} if eje == "x" else {"rx": 90}))

        def f(P):
            q = loc(P)
            k = np.clip(q[:, 1] / h + .5, 0, 1)
            a = np.stack([(np.hypot(q[:, 0], q[:, 2]) - (r + (r2 - r) * k)) * h / np.hypot(h, r - r2) + red,
                          np.abs(q[:, 1]) - h / 2 + red], 1)
            return np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0) - red, q
        return self._mas(f, mat, tex, quita)

    def E(self, x, y, z, a, b=None, c=None, mat="madera", tex=None, quita=False, **rot):
        """Bola (radio a) o elipsoide (a, b, c)."""
        R = np.array([a, b or a, c or a], float); loc = self._loc((x, y, z), **rot)

        def f(P):
            q = loc(P); k0 = np.linalg.norm(q / R, axis=1); k1 = np.linalg.norm(q / R ** 2, axis=1)
            return k0 * (k0 - 1) / np.maximum(k1, 1e-6), q
        return self._mas(f, mat, tex, quita)

    def T(self, x, y, z, R, r, mat="madera", eje="y", tex=None, **rot):
        """Aro."""
        loc = self._loc((x, y, z), **({"rz": -90} if eje == "x" else {"rx": 90} if eje == "z" else rot))

        def f(P):
            q = loc(P)
            return np.hypot(np.hypot(q[:, 0], q[:, 2]) - R, q[:, 1]) - r, q
        return self._mas(f, mat, tex)

    def L(self, a, b, r, mat="madera", r2=None, tex=None):
        """Palo de a hasta b."""
        a, b = np.array(a, float), np.array(b, float); v = b - a; r2 = r if r2 is None else r2

        def f(P):
            t = np.clip((P - a) @ v / (v @ v), 0, 1)
            return np.linalg.norm(P - a - t[:, None] * v, axis=1) - (r + (r2 - r) * t), P - a
        return self._mas(f, mat, tex)

    def D(self, x, y, z, filas, /, **col):
        """Dibujo plano centrado en ese punto; cada letra es un color hex o (rampa, tono)."""
        self.d.append((x, y, z, filas, col))
        return self

    # ── volcado ──────────────────────────────────────────────────────────

    def _dist(self, P):
        d, q = np.full(len(P), 1e9), np.zeros(len(P), int)
        for i, (f, _, _, quita) in enumerate(self.p):
            e = f(P)[0]
            if quita:
                m = -e > d; d = np.where(m, -e, d)
            else:
                m = e < d; d = np.where(m, e, d)
            q = np.where(m, i, q)
        return d, q

    def _traza(self, w, h, ox, oy, s):
        """Rayos paralelos. (ox, oy) = píxel donde cae el origen del objeto."""
        arr = np.array([0, cos(self.inc), -sin(self.inc)]); fre = np.array([0, sin(self.inc), cos(self.inc)])
        y, x = np.mgrid[0:h, 0:w]
        u, v = ((x + .5 - ox) / s).ravel(), ((oy - y - .5) / s).ravel()
        P = u[:, None] * np.array([1., 0, 0]) + v[:, None] * arr + 90 * fre
        t, viva = np.zeros(len(P)), np.ones(len(P), bool)
        toca = np.zeros(len(P), bool)
        for _ in range(70):
            i = np.where(viva)[0]
            if not len(i):
                break
            d = self._dist(P[i] - t[i, None] * fre)[0]
            toca[i] = d < .06
            t[i] += np.maximum(d, .03) * .92
            viva[i] = ~toca[i] & (t[i] < 180)
        a = toca.reshape(h, w)
        ton, mat, prof = np.zeros((h, w)), np.full((h, w), -1), np.full((h, w), 1e3)
        i = np.where(toca)[0]
        if len(i):
            H = P[i] - t[i, None] * fre
            q = self._dist(H)[1]
            n = np.stack([self._dist(H + e)[0] - self._dist(H - e)[0] for e in np.eye(3) * .12], 1)
            n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
            l = n @ LUZ
            k = np.digitize(l, [.02, .3, .68, .93]).astype(float)
            for j in np.unique(q):
                m = q == j
                _, mt, tx, _ = self.p[j]
                if mt in LUCE:
                    k[m] = 1.6 + l[m]
                if tx:
                    k[m] += tx(*self.p[j][0](H[m])[1].T)
            ton.ravel()[i], mat.ravel()[i], prof.ravel()[i] = k, q, t[i]
        return a, ton, mat, prof

    def pinta(self, w, h, base, s=None, ancho=None, alto=None):
        """Devuelve RGBA w×h con los pies en la fila `base`."""
        if s is None:
            a = self._traza(160, 160, 80, 110, 1)[0]
            ys, xs = np.where(a)
            bw, bh = np.ptp(xs) + 1, np.ptp(ys) + 1
            s = min((w - 2) / bw, (base - 1) / bh, max(ancho / bw, alto / bh) * self.t)
        a = self._traza(2 * w, 2 * h, w, h, s)[0]
        ys, xs = np.where(a)
        cx = (xs.min() + xs.max() + 1) / 2                # centrado y con los pies en su sitio
        ox, oy = w - cx + w / 2, h - (ys.max() - base + 1)
        ox = np.floor(ox)
        a, ton, mat, prof = self._traza(w, h, ox, oy, s)
        c = np.zeros((h, w, 3), np.uint8)
        # un volumen que tapa a otro le echa una línea de sombra encima
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            v = np.roll(prof, (dy, dx), (0, 1)); vm = np.roll(mat, (dy, dx), (0, 1))
            ton = np.where(a & (prof - v > 1.6) & (vm != mat) & (vm >= 0), np.minimum(ton - 1.2, .6), ton)
        for j in np.unique(mat[a]):
            m = mat == j
            c[m] = RAMPA[self.p[j][1]][np.clip(np.round(ton[m]), 0, 4).astype(int)]
        arr = np.array([0, cos(self.inc), -sin(self.inc)])
        for x, y, z, filas, col in self.d:
            v = np.array([x, y, z], float) * s
            x0 = int(np.round(ox + v[0] - len(filas[0]) / 2)); y0 = int(np.round(oy - v @ arr - len(filas) / 2))
            for j, f in enumerate(filas):
                for i, k in enumerate(f):
                    if k != "." and 0 <= y0 + j < h and 0 <= x0 + i < w:
                        q = col[k]
                        c[y0 + j, x0 + i] = RAMPA[q[0]][q[1]] if isinstance(q, tuple) else [int(q[e:e + 2], 16) for e in (0, 2, 4)]
                        a[y0 + j, x0 + i] = True
        q = np.pad(a, 1)
        borde = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~a
        out = np.zeros((h, w, 4), np.uint8)
        if self.sombra:
            y, x = np.mgrid[0:h, 0:w]
            pies = np.where(a[max(base - 3, 0):base + 1].any(0))[0]
            if len(pies):
                m, r = (pies.min() + pies.max()) / 2 + 1, np.ptp(pies) / 2 + 2.5
                e = ((x - m) / r) ** 2 + ((y - base) / 2.2) ** 2 <= 1
                out[e] = [*CONTORNO, 80]
        out[a, :3], out[a, 3] = c[a], 255
        out[borde] = [*CONTORNO, 255]
        self.escala = s
        return out
