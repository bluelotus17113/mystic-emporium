"""Muñecos 3D por código -> pixel art de 32x32 (doblado a 64).

Cada personaje es un montón de elipsoides colgados del MISMO esqueleto. Una ficha
(ver fichas.py) solo elige piezas y colores, así que un personaje no puede cambiar
de cara, ropa o color entre fotogramas. La cara se estampa píxel a píxel en puntos
anclados a la cabeza: a 32 px la luz no sabe dibujarla.

Ejes: x derecha del que mira, y arriba, z hacia el que mira (personaje de frente).
"""
from math import cos, pi, radians, sin

import numpy as np

N, SS, SUELO = 32, 6, 27.6
TILT = radians(14)
FRENTE, ESPALDA, PERFIL = 0.0, pi, pi / 2
LINEA = "2b1b35"


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# Rampas de sombra a luz, con colores de art_reference/paleta_minish_arcana.png
RAMPA = {k: [hx(c) for c in v.split()] for k, v in {
    "goblin": "3b7d4f 63ab3e c8d45d c8d45d", "oido": "3b7d4f 3b7d4f 63ab3e 63ab3e",
    "gorro": "52333f 753027 8e4d57 b15d52", "flequillo": "ab5130 feae70 ffd196 ffd196",
    "tunica": "52333f 753027 ab5130 ab5130", "peto": "ab5130 ff8933 feae70 ffd196",
    "cinto": "52333f 52333f 753027 753027", "pantalon": "2f5753 3b7d4f 3b7d4f 3b7d4f",
    "bota": "52333f 753027 753027 8e4d57", "guante": "52333f 753027 ab5130 ab5130",
    "pompon": "feae70 ffd196 ffd196 f5ffe8",
    "piel": "bd6a62 feae70 ffd196 ffd196", "palida": "a3a7c2 dfe0e8 f5ffe8 f5ffe8",
    "morena": "753027 ab5130 d27d2c ee9e57", "gris_piel": "404973 656e97 a3a7c2 a3a7c2",
    "diablo": "753027 df5235 df5235 ff8933", "genio": "404973 4fa4b8 6dc2ca 92e8c0",
    "orco": "2f5753 3b7d4f 63ab3e 63ab3e", "hueso": "a3a7c2 f8e0a0 f5ffe8 f5ffe8",
    "noche": "2f354f 404973 656e97 656e97", "negro": "1f1d25 2f354f 2f354f 404973",
    "vino": "3a2058 6b2058 a02b63 a02b63", "violeta": "3a2058 6e3aa0 6e3aa0 9d6dff",
    "turquesa": "2f5753 4fa4b8 4fa4b8 6dc2ca", "menta": "4fa4b8 6dc2ca 92e8c0 92e8c0",
    "blanco": "a3a7c2 dfe0e8 f5ffe8 f5ffe8", "acero": "404973 656e97 a3a7c2 dfe0e8",
    "oro": "ab5130 ee9e57 f0c060 f8e0a0", "castano": "52333f 753027 8e4d57 8e4d57",
    "moreno": "1f1d25 52333f 52333f 753027", "azabache": "1f1d25 1f1d25 2f354f 404973",
    "rubio": "ab5130 d27d2c ee9e57 f0c060", "pelirrojo": "753027 ab5130 d27d2c ff8933",
    "rojo": "753027 df5235 df5235 ff8933", "rosa": "bd6a62 f8a692 f8a692 ffd196",
    "verde": "2f5753 3b7d4f 63ab3e 63ab3e", "lima": "3b7d4f 63ab3e c8d45d c8d45d",
    "crema": "ee9e57 ffd196 f8e0a0 f5ffe8", "cuero": "52333f 753027 ab5130 ab5130",
    "naranja": "ab5130 d27d2c ff8933 feae70", "paja": "ab5130 ee9e57 feae70 ffd196",
    "piedra": "753027 ab5130 d27d2c ee9e57", "azul": "2f354f 404973 4fa4b8 4fa4b8",
    "lobo": "52333f 753027 8e4d57 b15d52", "sombra": "1f1d25 1f1d25 1f1d25 2f354f",
}.items()}
MATS = list(RAMPA)
LUZ = np.array([-.38, .52, .76])
LUZ /= np.linalg.norm(LUZ)


def rot(eje, a):
    c, s = cos(a), sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]],
                     "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[eje])


class Cuerpo:
    def __init__(self):
        self.p = []

    def eli(self, c, r, mat, grupo, R=np.eye(3), pinta=None, corte=None):
        self.p.append((np.array(c, float), np.array(r, float), R, mat, grupo, pinta, corte))

    def tubo(self, a, b, ra, rb, mat, grupo, aplasta=1., n=9):
        a, b = np.array(a, float), np.array(b, float)
        for t in np.linspace(0, 1, n):
            r = ra + (rb - ra) * t
            self.eli(a + (b - a) * t, (r, r, r * aplasta), mat, grupo)


class Pose:
    """Dónde está cada articulación en un fotograma. Es lo único que se anima."""

    def __init__(self, anim, f, vista):
        w = 2 * pi * f / 8
        self.anda = anda = anim == "walk"
        self.sienta = anim == "sit"
        self.f, self.w, self.perfil = f, w, vista == PERFIL
        self.bob = (0, 1, 1, 0, 0, 1, 1, 0)[f] if anda else 0
        self.resp = (0, 0, -1, -1)[f] if anim == "idle" else 0
        self.lad = .5 * sin(w) if anda else 0
        # Para lo que cuelga: se mece al doble del paso y con retraso.
        self.lag = .8 * sin(2 * w - 1.2) if anda else .5 * (f in (1, 2) and not self.sienta)
        self.aleteo = .9 * sin(2 * w) if anda else .5 * (self.resp < 0)
        self.y = self.bob + self.resp - (3.6 if self.sienta else 0)


# Dónde están las manos en cada fotograma de cada oficio (de perfil, z es hacia delante).
OFICIO = {"cucharon": [(0, 8.6, 6.4), (0, 9.6, 8.0), (0, 8.8, 9.4), (0, 7.8, 7.8)],
          "martillo": [(0, 11.0, 7.6), (0, 12.4, 7.8), (0, 9.6, 7.6), (0, 7.4, 6.6)],
          "varita": [(0, 9.0, 7.6), (0, 11.0, 8.4), (0, 13.0, 8.0), (0, 11.0, 8.4)]}


def herramienta(c, cual, m, f):
    m = m + [2.2, 0, .6]
    if cual == "cucharon":                          # un palo largo que entra en el caldero
        c.tubo(m + [0, 4.4, -2.0], m + [0, -4.0, 3.4], .95, .95, "cuero", "objeto", n=14)
        c.eli(m + [0, 4.6, -2.0], (1.5, 1.3, 1.5), "oro", "objeto")
    elif cual == "martillo":
        d = np.array(((0, 5.2, 2.4), (0, 5.6, 1.4), (0, 3.0, 4.0), (0, .2, 4.8))[f])
        c.tubo(m, m + d, .95, .95, "cuero", "objeto", n=12)
        c.eli(m + d, (1.9, 2.0, 2.4) if f < 2 else (1.9, 2.6, 1.9), "acero", "objeto")
    else:
        c.tubo(m, m + [0, 3.2, 3.4], .85, .7, "cuero", "objeto", n=10)
        c.eli(m + [0, 3.8, 4.0], (1.5 + .5 * (f % 2),) * 3, "oro", "objeto")


# El aprendiz en la biblioteca: qué hace cada mano (izquierda, derecha) en cada fotograma.
ESTUDIO = {"alcanza": [((-5.4, 6.0, .4), (7.6, y, 0)) for y in (11.0, 14.0, 16.0, 14.0)],
           "lee": [((-4.0, 5.8, 5.0), (4.0, 5.8, 5.0))] * 4,
           "eureka": [((-6.4, y - 1, 1.5), (6.4, y, 1.5)) for y in (11.0, 14.0, 15.0, 14.0)]}


# Los ayudantes en el campo, de perfil: dónde están las manos y cuánto se agachan.
FAENA = {"recoge": ([(0, 6.0, 5.0), (0, 3.6, 7.4), (0, 2.4, 8.4), (0, 8.4, 6.4)], (0, -2.2, -3.4, 0)),
         "hacha": ([(0, 9.6, 6.0), (0, 12.6, 6.0), (0, 8.6, 6.4), (0, 7.2, 6.4)], (0, .6, -.8, -1.2)),
         "puno": ([(0, 12.0, 6.0), (0, 21.0, 3.6), (0, 9.0, 9.0), (0, 3.8, 9.6)], (0, .8, -1.0, -1.8))}


def libro(c, y, pasa, tapa="turquesa"):
    for s in (-1, 1):
        gira = rot("y", s * .3)
        c.eli((s * 2.5, 7.9 + y, 6.2), (2.8, 2.2, .7), "blanco", "hojas", gira)
        c.eli((s * 2.6, 6.2 + y, 7.0), (2.9, 2.3, .7), tapa, f"tapa{s}", gira)
    if pasa:
        c.eli((1.2, 9.4 + y, 7.0), (1.0, 2.4, .6), "crema", "pagina", rot("z", -.5))


def humanoide(c, F, p):
    """Cuerpo entero a partir de la ficha F. Devuelve el centro de la cabeza."""
    g = F.get
    piel, perfil, y = g("piel", "piel"), p.perfil, p.y
    anc = g("ancho", 1.)
    # --- piernas y brazos
    mano_obj = None
    for s, fase in ((-1, 0), (1, pi)):
        z = 3.6 * cos(p.w + fase) if p.anda else 0.
        alto = max(0, -sin(p.w + fase)) * 2.6 if p.anda else 0.
        pie = np.array([s * 2.7 * anc, 1.5 + alto, z + .5])
        cad = np.array([s * 2.0 * anc, 5.6 + p.bob, 0])
        if p.sienta:
            pie, cad = np.array([s * 3.0, 1.9, 5.6]), np.array([s * 2.2, 2.4, 0])
        c.tubo(cad, pie + [0, 1.2 if not p.sienta else 0, -.5], 1.9, 1.6, g("pantalon", "pantalon"), f"pierna{s}")
        c.eli(pie, (2.35, 1.6, 2.9) if not p.sienta else (1.9, 2.1, 1.7), g("bota", "bota"), f"bota{s}",
              rot("x", .35 * (alto > 1)))
        hom = np.array([s * 3.9 * anc, 9.6 + y, 0])
        bz = -3.4 * cos(p.w + fase) if p.anda else (-1.2 if perfil and not p.sienta else .4)
        sep = 5.6 if p.anda else 6.3
        mano = np.array([s * (sep + 3.9 * (anc - 1)), 5.6 + y + abs(bz) * .25, bz])
        if p.sienta:
            mano = np.array([s * 4.2, 5.4 + y, 3.6])
            if g("compania") == "libro":
                mano = np.array([s * 4.0, 5.8 + y, 5.0])
            elif g("compania") == "taza":
                mano = np.array([s * 1.9, 5.6 + y + 1.7 * p.f, 5.0])
        if g("oficio") and (s == 1 or g("oficio") != "martillo"):
            mano = np.array([s * 1.5, 0, 0]) + OFICIO[g("oficio")][p.f] + [0, y, 0]
        if g("faena"):
            mano = np.array([s * 1.4, 0, 0]) + FAENA[g("faena")][0][p.f]
        if g("estudio"):
            mano = np.array(ESTUDIO[g("estudio")][p.f][s > 0]) + [0, y, 0]
        c.tubo(hom, mano, 1.5, 1.35, g("manga", piel), f"brazo{s}")
        c.eli(mano, (1.55, 1.5, 1.55), g("guante", piel), f"brazo{s}")
        if s == g("lado_obj", 1):
            mano_obj = mano
    # --- torso
    peto, cinto, tun = g("peto"), g("cinto"), g("tunica", "tunica")
    dib = g("dibujo", "peto")

    def tela(q):
        m = np.full(len(q), MATS.index(tun))
        if peto:
            d = {"peto": (q[:, 2] > 1.2) & (np.abs(q[:, 0] - .4) < 2.3) & (q[:, 1] > -.9),
                 "abierto": (q[:, 2] > .8) & (np.abs(q[:, 0]) < 1.5),
                 "cuello": (q[:, 1] > 1.7),
                 "banda": (q[:, 2] > 0) & (np.abs(q[:, 0] - q[:, 1] * .9) < 1.2),
                 "medio": (q[:, 1] < .3)}[dib]
            m[d] = MATS.index(peto)
        if cinto:
            m[(q[:, 1] < -.9) & (q[:, 1] > -2.3)] = MATS.index(cinto)
        return m
    ty = 8.3 + p.bob + p.resp * .5 - (3.6 if p.sienta else 0)
    c.eli((p.lad * .5, ty, 0), (4.2 * anc, 3.9, (4.6 if perfil else 3.7) * (anc if anc > 1 else 1)), tun, "torso", pinta=tela)
    if g("falda"):
        mat, radio, bajo = g("falda")
        alto0 = 7.2 + p.bob - (3.6 if p.sienta else 0)
        bajo = max(1.4, bajo - 1.6) if p.sienta else bajo
        for t in np.linspace(0, 1, 8):
            r = 3.7 + (radio - 3.7) * t
            orla = g("orla") if t > .8 and g("orla") else mat
            c.eli((p.lad * .5 * (1 - t) + p.lag * .35 * t, alto0 + (bajo - alto0) * t, .5 * p.sienta * 3 * t),
                  (r, 1.3, r * .88), orla, "falda")
    if g("capa"):
        for t in np.linspace(0, 1, 9):
            c.eli((-p.lag * .5 * t, 11.2 + y + (max(1.6, 2.0) - 11.2 - y) * t, -3.2 - 1.3 * t - (.9 * t if p.anda else 0)),
                  (4.6 + (g("capa_ancho", 7.0) - 4.6) * t, 1.4, 1.0), g("capa"), "capa")
    if g("cuello"):
        c.eli((p.lad * .5, 11.3 + y, .2), (4.7, 1.5, 4.4), g("cuello"), "cuello")
    if g("alas"):
        for s in (-1, 1):
            ala = p.aleteo * .25 + .35
            for k, (dx, dy, r) in enumerate(((7.4, 11.6, 3.7), (6.6, 8.8, 2.8))):
                c.eli((s * dx, dy + y + p.aleteo * (1 - k * .5), -3.6), (r, 2.0, .8), g("alas"), f"ala{s}", rot("z", s * ala))
    if g("cola"):
        a = np.array([0, 5.2 + y, -3.4])
        b = np.array([(0 if perfil else 7.6) + p.lag, 7.4 + y, -6.8 if perfil else -4.4])
        m = np.array([(0 if perfil else 5.2), 3.6 + y, -6.0 if perfil else -4.4])
        gr = g("cola_grosor", 1.0)
        c.tubo(a, m, gr, gr * 1.15, g("cola"), "cola")
        c.tubo(m, b, gr * 1.15, gr * .8, g("cola"), "cola")
        if g("cola_punta"):
            c.eli(b + [0, .8, 0], (1.7, 1.7, 1.3), g("cola_punta"), "cola")
    if g("compania"):    # sentada en su cojín, con un libro o una taza
        c.eli((0, 1.0, 1.4), (8.8, 2.0, 6.6), "violeta", "cojin")
        if g("compania") == "libro":
            libro(c, y, p.f)
        else:
            alto = 6.0 + y + 1.7 * p.f
            c.eli((0, alto, 6.6), (2.0, 1.7, 1.8), "turquesa", "taza")
            c.eli((0, alto + 1.3, 6.6), (1.6, .5, 1.4), "blanco", "taza")
    if g("faena") == "hacha":
        m = np.array(FAENA["hacha"][0][p.f]) + [0, .4, .8]
        d = np.array(((0, 5.4, 2.4), (0, 6.2, 1.2), (0, 1.6, 4.4), (0, -.4, 4.6))[p.f])
        c.tubo(m - d * .35, m + d, .95, .95, "cuero", "objeto", n=14)
        c.eli(m + d + (np.array([0, -d[2], d[1]]) * -.28), (1.2, 2.6, 2.4), "acero", "objeto")
    if g("estudio") == "lee":
        libro(c, y, p.f == 3, "vino")
    if g("oficio"):
        herramienta(c, g("oficio"), np.array(OFICIO[g("oficio")][p.f]) + [0, y, 0], p.f)
    if g("objeto") and not p.sienta and not g("faena"):
        objeto(c, g("objeto"), mano_obj, g("lado_obj", 1), perfil)

    # --- cabeza
    H = np.array([p.lad, 16.2 - g("baja", 0.) + y, .3])
    masc = g("mascara")

    def cara(q):
        m = np.full(len(q), MATS.index(piel))
        if masc:
            m[(q[:, 1] < -2.6) & (q[:, 2] > -1)] = MATS.index(masc)
        return m
    c.eli(H, (6.6, 5.9, 6.5 if perfil else 5.8), piel, "cabeza", pinta=cara)
    orejas(c, F, p, H, piel)
    if g("pelo"):
        PELO[g("pelo")[1]](c, g("pelo")[0], p, H)
    if g("barba"):
        mat, largo = g("barba")
        c.eli(H + [0, -4.0, 3.7], (4.9, 2.9, 2.9), mat, "barba")
        if largo:
            c.tubo(H + [0, -5.4, 4.2], H + [p.lag * .3, -5.4 - largo, 4.6], 3.4, 1.3, mat, "barba")
    if g("hocico"):
        c.eli(H + [0, -2.5, 5.6], (2.9, 2.1, 3.0), g("hocico"), "hocico")
        c.eli(H + [0, -1.4, 8.4], (1.1, .9, .9), "sombra", "hocico")
    for s in g("sombreros", [g("sombrero")] if g("sombrero") else []):
        SOMBRERO[s[0]](c, p, H, *s[1:])
    return H


def objeto(c, o, m, s, perfil):
    """Lo que lleva en la mano. `m` es la mano y `s` su lado."""
    ad = np.array([0, 0, 1.]) if perfil else np.array([s * 1., 0, .3])
    m = m + ad * 1.4 + ([s * 1.2, 0, 0] if perfil else [0, 0, .8])   # separado del brazo, o no se ve
    tipo, mat = o
    if tipo == "espada":
        c.tubo(m, m + ad * 3.0 + [0, 7.4, 0], 1.15, .95, mat, "objeto", n=14)
        c.eli(m + ad * .4 + [0, 1.2, 0], (2.1, .8, 2.1), "oro", "objeto")
    elif tipo == "hacha":
        c.tubo(m - [0, 2.4, 0], m + ad * .8 + [0, 5.4, 0], 1.0, 1.0, "cuero", "objeto", n=12)
        c.eli(m + ad * 2.2 + [0, 4.8, 0], (2.4, 2.7, 2.0), mat, "objeto")
    elif tipo == "baston":
        c.tubo(m - [0, 4.6, 0], m + [0, 6.0, 0], 1.0, 1.0, "cuero", "objeto", n=16)
        c.eli(m + [0, 7.2, 0], (2.0, 2.0, 2.0), mat, "objeto")
    elif tipo == "tridente":
        c.tubo(m - [0, 4.4, 0], m + [0, 4.8, 0], .95, .95, mat, "objeto", n=16)
        c.eli(m + [0, 4.8, 0], (2.7, .9, 2.7), mat, "objeto")
        for d in (-2.0, 0, 2.0):
            c.tubo(m + ad * d + [0, 5.0, 0], m + ad * d + [0, 7.6, 0], .8, .7, mat, "objeto", n=5)
    elif tipo == "maletin":
        c.eli(m + [0, -2.2, .2], (2.7, 2.1, 1.7), mat, "objeto")
    elif tipo == "libreta":
        c.eli(m + [0, .8, 1.3], (1.9, 2.2, .8), mat, "objeto")
    elif tipo == "martillo":
        c.tubo(m - [0, 1.5, 0], m + [0, 4.0, 0], .75, .75, "cuero", "objeto", n=12)
        c.eli(m + [0, 4.8, 0], (2.5, 1.5, 1.6), mat, "objeto")
    elif tipo == "laud":
        c.eli(m + np.array([-s * 2.6, 1.0, 2.4]), (2.6, 2.8, 1.4), mat, "objeto")
        c.tubo(m + np.array([-s * 1.0, 2.6, 2.6]), m + np.array([s * 2.0, 5.8, 2.6]), .8, .8, "cuero", "objeto")
    elif tipo == "cucharon":
        c.tubo(m, m + ad * .6 + [0, 4.6, 0], .7, .7, mat, "objeto")
        c.eli(m + ad * .8 + [0, 5.6, 0], (1.6, 1.4, 1.4), mat, "objeto")


def orejas(c, F, p, H, piel):
    tipo = F.get("orejas", "humana")
    lados = (-1,) if p.perfil else (-1, 1)   # de perfil solo se ve la cercana
    for s in lados:
        if tipo == "humana":
            c.eli(H + [s * 6.5, -1.2, -.8], (1.1, 1.5, 1.2), piel, f"oreja{s}")
        elif tipo == "elfa":
            a = H + ([s * 6.4, -1.0, -1.2] if p.perfil else [s * 6.0, -1.0, -.6])
            b = H + ([s * 7.4, 1.4 + p.aleteo * .5, -6.6] if p.perfil else [s * 10.0, 1.4 + p.aleteo * .5, -1.8])
            c.tubo(a, b, 1.6, .6, piel, f"oreja{s}", .8)
        elif tipo == "goblin":
            a = H + ([s * 6.2, -.9, -2.0] if p.perfil else [s * 5.2, -.8, -.8])
            b = H + ([s * 7.6, 3.0 + p.aleteo, -9.6] if p.perfil else [s * 11.8, 3.0 + p.aleteo, -2.4])
            c.tubo(a, b, 2.0 if p.perfil else 2.7, .6, piel, f"oreja{s}", 1. if p.perfil else .6)
            if not p.perfil:
                c.tubo(a + (b - a) * .12 + [0, 0, 1.5], a + (b - a) * .6 + [0, 0, .9], 1.3, .5, "oido", f"oreja{s}", .6)
    if tipo == "lobo":
        for s in (-1, 1):
            x = s * (2.2 if p.perfil else 4.2)
            c.tubo(H + [x, 4.2, -.4], H + [x * 1.25, 8.8 + p.aleteo * .4, -.8], 2.4, .6, piel, f"oreja{s}", .6)


# ------------------------------------------------------------------ pelo
def _casquete(c, mat, H, p, borde=1.7, patilla=-3.0, extra=0.):
    """Pelo pegado a la cabeza: cubre atrás y arriba, y deja libre la cara."""
    def corte(q):
        arriba = q[:, 1] > borde - .20 * q[:, 0] + .5 * np.sin(q[:, 0] * 1.7)
        atras = q[:, 2] < (-.6 if p.perfil else .4)
        lado = (np.abs(q[:, 0]) > 5.4) & (q[:, 1] > patilla) & (q[:, 2] < (1.2 if p.perfil else 3.2))
        return arriba | atras | lado
    c.eli(H + [0, .3, 0], (7.0 + extra, 6.4 + extra, 7.0 if p.perfil else 6.2), mat, "pelo", corte=corte)


def pelo_corto(c, mat, p, H):
    _casquete(c, mat, H, p)


def pelo_largo(c, mat, p, H):
    _casquete(c, mat, H, p, patilla=-9)
    c.tubo(H + [0, -1.5, -3.0], H + [p.lag * .5, -9.0, -3.8], 5.6, 4.6, mat, "pelo", .5)
    if not p.perfil:
        for s in (-1, 1):
            c.tubo(H + [s * 6.0, -1.0, 0], H + [s * 6.3 + p.lag * .4, -7.6, .6], 1.6, 1.2, mat, "melena")


def pelo_trenza(c, mat, p, H):
    _casquete(c, mat, H, p, patilla=-4.5)
    a = H + ([-5.6, -2.0, -4.2] if p.perfil else [5.8, -2.4, -.4])
    b = H + ([-6.0, -9.0, -5.6 - p.lag] if p.perfil else [7.4 + p.lag * .6, -9.0, .6])
    for k in range(4):     # nudos: así se lee trenza y no manga
        c.eli(a + (b - a) * k / 3, (1.9 - k * .12, 1.45, 1.8 - k * .12), mat, "trenza")
    c.eli(b + [0, -1.5, 0], (1.0, 1.1, 1.0), "rojo", "trenza")


def pelo_coletas(c, mat, p, H):
    _casquete(c, mat, H, p)
    for s in ((-1,) if p.perfil else (-1, 1)):
        a = H + ([-6.4, -1.0, -3.6] if p.perfil else [s * 7.0, -1.0, -.8])
        c.tubo(a, a + [s * .8 + p.lag * .5, -6.0, -.4], 2.0, 1.3, mat, f"coleta{s}")


def pelo_flequillo(c, mat, p, H):
    k = 0. if p.perfil else -.26
    c.eli(H + [0, .3, .1], (6.8, 6.1, 6.7 if p.perfil else 6.0), mat, "cabeza",
          corte=lambda q: (q[:, 1] > 1.7 + k * q[:, 0]) & (q[:, 2] > -1.0))


PELO = {"corto": pelo_corto, "largo": pelo_largo, "trenza": pelo_trenza,
        "coletas": pelo_coletas, "flequillo": pelo_flequillo}


# ------------------------------------------------------------------ sombreros
def punta(c, p, H, mat, pompon="pompon"):
    k = 0. if p.perfil else -.26
    c.eli(H + [0, .7, -.3], (7.1, 6.0, 6.9 if p.perfil else 6.3), mat, "gorro",
          corte=lambda q: q[:, 1] > 3.0 + k * q[:, 0] - .30 * np.maximum(0, 2 - q[:, 2]))
    a = H + [0, 4.6, -1.2]
    b = H + ([0, 7.6 + p.lag * .5, -6.2] if p.perfil else [5.8, 7.4 + p.lag * .5, -1.6])
    c.tubo(a, b, 3.6, 1.7, mat, "gorro", n=12)
    if pompon:
        c.eli(b + ([0, .3 + p.lag * .4, -2.0] if p.perfil else [2.0, .3 + p.lag * .4, .2]), (1.8, 1.8, 1.8), pompon, "pompon")


def bruja(c, p, H, mat, banda="oro", ala=None, adorno=None):
    """Ala ancha y cono doblado hacia atrás."""
    def vuelo(q):   # el ala lleva las puntas de otro color
        k = np.full(len(q), MATS.index(mat))
        k[np.hypot(q[:, 0], q[:, 2] if p.perfil else 0 * q[:, 2]) > 6.6] = MATS.index(ala or mat)
        return k
    c.eli(H + [0, 4.4, -.4], (10.4, 1.0, 7.6 if not p.perfil else 9.8), mat, "ala", rot("z", 0 if p.perfil else -.10), pinta=vuelo)
    a = H + [0, 5.0, -.8]
    m = H + ([0, 8.6, -2.0] if p.perfil else [1.0, 8.6, -1.2])
    b = H + ([0, 9.6 + p.lag * .4, -6.4] if p.perfil else [5.6, 9.8 + p.lag * .4, -1.8])
    c.tubo(a, m, 5.0, 2.3, mat, "cono", n=12)
    c.tubo(m, b, 2.3, .8, mat, "cono", n=10)
    c.eli(H + [0, 6.2, -.8], (5.0, .95, 5.2), banda, "cono")
    if adorno:
        c.eli(H + ([-4.0, 6.2, 3.0] if p.perfil else [3.4, 6.0, 4.2]), (1.5, 1.4, 1.2), adorno, "adorno")


def ala_ancha(c, p, H, mat, banda="cuero"):
    c.eli(H + [0, 3.7, 0], (10.0, 1.0, 8.4), mat, "ala")
    c.eli(H + [0, 5.0, -.3], (5.9, 3.6, 5.7), mat, "cono")
    c.eli(H + [0, 4.8, -.3], (6.1, .95, 5.9), banda, "cono")


def capucha(c, p, H, mat, pico=False):
    def corte(q):
        return ~((q[:, 2] > 1.2) & ((q[:, 0] / 5.3) ** 2 + ((q[:, 1] + 1.3) / 4.5) ** 2 < 1))
    if p.perfil:
        def corte(q):
            return ~((q[:, 2] > 1.0) & (q[:, 1] < 2.4))
    c.eli(H + [0, .2, -.3], (7.5, 6.9, 7.5 if p.perfil else 7.0), mat, "capucha", corte=corte)
    if pico:
        c.tubo(H + [0, 4.6, -2.4], H + [0, 6.4, -6.0], 3.0, 1.0, mat, "capucha")


def gorra(c, p, H, mat, visera=None):
    c.eli(H + [0, 3.9, -.6], (7.4, 3.5, 7.0), mat, "gorra")
    c.eli(H + [0, 2.9, 5.0], (5.4, .9, 3.2), visera or mat, "visera")


def boina(c, p, H, mat):
    c.eli(H + ([0, 4.7, -.8] if p.perfil else [.8, 4.7, -.4]), (8.0, 2.9, 7.2), mat, "gorra", rot("z", 0 if p.perfil else -.14))
    c.eli(H + [.8, 7.7, -.4], (.8, .9, .8), mat, "gorra")


def elfico(c, p, H, mat):
    """Gorro largo que cae por detrás."""
    k = 0. if p.perfil else -.2
    c.eli(H + [0, .8, -.3], (7.2, 6.2, 6.9 if p.perfil else 6.4), mat, "gorro",
          corte=lambda q: q[:, 1] > 2.9 + k * q[:, 0] - .45 * np.maximum(0, 2 - q[:, 2]))
    a = H + [0, 4.0, -2.2]
    b = H + ([0, -.6 + p.lag * .6, -10.0] if p.perfil else [8.6, .6 + p.lag * .6, -3.4])
    c.tubo(a, b, 4.0, 1.2, mat, "gorro", n=12)


def cocinero(c, p, H, mat):
    c.eli(H + [0, 4.2, -.2], (6.4, 2.4, 6.2), mat, "gorro")
    for x, z in ((-3.6, 0), (3.6, 0), (0, 2.6), (0, -2.6)):
        c.eli(H + [x, 7.0 + p.lag * .3, z - .2], (4.0, 2.6, 3.8), mat, "globo")


def corona(c, p, H, mat="oro", gema="rojo"):
    c.eli(H + [0, 4.6, 0], (6.3, 1.5, 6.1), mat, "corona")
    for k in range(8):
        a = 2 * pi * k / 8
        c.tubo(H + [5.4 * sin(a), 5.4, 5.2 * cos(a)], H + [5.7 * sin(a), 7.9, 5.4 * cos(a)], 1.25, .6, mat, "corona", n=4)
    c.eli(H + [0, 4.9, 6.0], (1.1, 1.2, .8), gema, "gema")


def tiara(c, p, H, mat="oro", gema="turquesa"):
    c.eli(H + [0, 3.6, .3], (7.2, .9, 6.7), mat, "corona")
    c.tubo(H + [0, 4.2, 5.6], H + [0, 6.4, 5.0], 1.3, .7, mat, "corona", n=4)
    c.eli(H + [0, 4.4, 6.6], (1.0, 1.0, .8), gema, "gema")


def casco(c, p, H, mat, penacho=None, cerrado=False):
    def corte(q):
        if cerrado:
            return ~((q[:, 2] > 1.0) & (np.abs(q[:, 1] + 1.6) < 1.7) & (np.abs(q[:, 0]) < 5.2))
        return ~((q[:, 2] > (.6 if p.perfil else 1.4)) & (q[:, 1] < 1.6) & (np.abs(q[:, 0]) < (9 if p.perfil else 4.9)))
    c.eli(H + [0, .5, -.1], (7.3, 6.6, 7.3 if p.perfil else 6.7), mat, "casco", corte=corte)
    if penacho:
        c.tubo(H + [0, 6.6, 1.4], H + [p.lag * .4, 5.4, -6.4], 1.5, 1.7, penacho, "penacho")


def tricornio(c, p, H, mat, pluma="rojo"):
    c.eli(H + [0, 5.0, -.2], (5.9, 3.0, 5.7), mat, "gorro")
    c.eli(H + [0, 4.4, 0], (10.0, 2.1, 8.0), mat, "ala")
    c.eli(H + [0, 5.6, 6.6], (1.4, 1.2, .8), "blanco", "adorno")
    if pluma:
        x = -4.5 if p.perfil else 5.6
        c.tubo(H + [x, 5.6, 0], H + [x * 1.35, 9.0 + p.lag * .4, -2.4], 1.3, .8, pluma, "pluma")


def turbante(c, p, H, mat, gema="oro"):
    c.eli(H + [0, 3.9, -.2], (7.4, 3.4, 6.9), mat, "gorro")
    c.eli(H + [0, 6.8, -.4], (3.6, 2.0, 3.4), mat, "gorro2")
    c.eli(H + [0, 4.3, 6.6], (1.2, 1.3, .8), gema, "gema")


def halo(c, p, H, mat="oro"):
    for k in range(20):
        a = 2 * pi * k / 20
        c.eli(H + [4.6 * sin(a), 8.8 + p.lag * .3, 3.6 * cos(a)], (.95, .75, .95), mat, "halo")


def cuernos(c, p, H, mat, largo=4.0, abre=1.6):
    for s in (-1, 1):
        x = s * (2.6 if p.perfil else 4.4)
        c.tubo(H + [x, 4.4, .4], H + [x + s * abre, 4.8 + largo, -.4], 1.5, .7, mat, f"cuerno{s}")


def astas(c, p, H, mat):
    cuernos(c, p, H, mat, 4.4, 2.2)
    for s in (-1, 1):
        x = s * (2.6 if p.perfil else 4.4)
        c.tubo(H + [x + s * 1.2, 7.0, .1], H + [x + s * 3.8, 7.4, 0], .8, .6, mat, f"cuerno{s}", n=5)


def banda(c, p, H, mat):
    c.eli(H + [0, 2.9, .1], (7.3, 1.0, 6.8), mat, "corona")


def gafas_frente(c, p, H, mat="acero"):
    for x in ((-5.6,) if p.perfil else (-2.6, 2.6)):
        c.eli(H + ([x, 5.0, 3.2] if p.perfil else [x, 4.9, 6.4]), (2.0, 1.7, 1.2), mat, f"lente{x}")


SOMBRERO = {f.__name__: f for f in (punta, bruja, ala_ancha, capucha, gorra, boina, elfico, cocinero, corona, tiara,
                                    casco, tricornio, turbante, halo, cuernos, astas, banda, gafas_frente)}


# ------------------------------------------------------------------ otros cuerpos
def flotante(c, F, p):
    """Fantasma y espíritu: una gota que flota, con el bajo ondulado."""
    mat, bajo = F["piel"], F.get("bajo")
    sube = (0, .6, 1, .6)[p.f % 4] + (0 if p.sienta else 1.2)
    H = np.array([p.lad, 13.4 + sube, .2])
    c.eli(H, (8.0, 7.6, 7.4), mat, "cabeza")
    for t in np.linspace(0, 1, 6):
        c.eli((p.lad * (1 - t) - (0 if not p.anda else p.lag * .6 * t), 11.6 + sube - 6.2 * t, -.8 * t * p.anda),
              (8.0 + 1.0 * t, 2.2, 7.4 + .8 * t), bajo if bajo and t > .5 else mat, "cabeza")
    for k in range(9):
        a = 2 * pi * k / 9
        c.eli((8.0 * sin(a), 4.6 + sube + .8 * sin(3 * a + p.w * (1 if p.anda else 2)), 7.2 * cos(a)),
              (2.5, 2.1, 2.5), bajo or mat, "cabeza")
    return H + [0, 2.8, 1.8]


def golem(c, F, p):
    """Bloque de piedra: hombros y puños enormes, piernas cortas."""
    m, o = F["piel"], F.get("sombra", "cuero")
    y = p.y * (1 if not p.sienta else .5)
    for s, fase in ((-1, 0), (1, pi)):
        z = 2.8 * cos(p.w + fase) if p.anda else 0
        alto = max(0, -sin(p.w + fase)) * 2.0 if p.anda else 0
        pie = np.array([s * 3.6, 2.0 + alto, z + .4])
        c.tubo((s * 3.0, 6.0 + p.bob, 0), pie + [0, 1, 0], 2.4, 2.4, o, f"pierna{s}")
        c.eli(pie, (3.0, 2.1, 3.9), m, f"bota{s}")
        bz = -3.0 * cos(p.w + fase) if p.anda else .6
        hom, puno = np.array([s * 7.6, 13.4 + y, 0]), np.array([s * 10.2, 6.2 + y, bz])
        if F.get("faena"):
            puno = np.array([s * 5.0, 0, 0]) + FAENA["puno"][0][p.f]
        c.tubo(hom, puno, 2.3, 2.0, o, f"brazo{s}")
        c.eli(hom, (2.9, 2.6, 3.0), m, f"hombro{s}")
        c.eli(puno, (3.4, 3.3, 3.4), m, f"puno{s}")

    def losa(q):
        k = np.full(len(q), MATS.index(m))
        k[(np.abs(q[:, 1] + .6) < .6) | (np.abs(q[:, 1] + 3.4) < .5)] = MATS.index(o)
        return k
    c.eli((p.lad * .5, 10.2 + y, 0), (6.6, 5.6, 7.4 if p.perfil else 5.4), m, "torso", pinta=losa)
    H = np.array([p.lad, 19.0 + y, 1.0])

    def visor(q):
        k = np.full(len(q), MATS.index(m))
        k[(q[:, 2] > (0 if p.perfil else 1.4)) & (np.abs(q[:, 1] + .6) < 1.9) & (np.abs(q[:, 0]) < (9 if p.perfil else 4.2))] = MATS.index("sombra")
        return k
    c.eli(H, (5.8, 4.8, 6.0), m, "cabeza", pinta=visor)
    return H


CUERPO = {"humanoide": humanoide, "flotante": flotante, "golem": golem}


# ------------------------------------------------------------------ volcado a píxeles
def pintar(F, anim, f, vista):
    """`esc`: la misma figura en más o menos puntos, con los pies en su fila; `lienzo`: el lado del dibujo."""
    c, p = Cuerpo(), Pose(anim, f, vista)
    N, esc = F.get("lienzo", 32), F.get("esc", 1)
    if F.get("faena"):
        p.bob = FAENA[F["faena"]][1][f]
        p.resp, p.y = 0, p.bob
    tipo = F.get("cuerpo", "humanoide")
    H = CUERPO[tipo](c, F, p)
    V = rot("x", TILT) @ rot("y", vista)
    n = N * SS
    g = (np.arange(n) + .5) / SS
    X, Y = np.meshgrid((g - N / 2) / esc, (SUELO + N - 32 - g) / esc)
    X, Y = X.ravel(), Y.ravel()
    zb = np.full(n * n, -1e9)
    mat, gru = np.full(n * n, -1), np.full(n * n, -1)
    nor = np.zeros((n * n, 3))
    grupos = []
    for cen, r, R, m, gr, pinta, corte in c.p:
        if gr not in grupos:
            grupos.append(gr)
        A = V @ R
        cc = V @ cen
        o = np.stack([X - cc[0], Y - cc[1], 0 * X], 1) @ A / r
        d = A.T[:, 2] / r
        aa, bb = d @ d, o @ d
        q = bb * bb - aa * ((o * o).sum(1) - 1)
        i = np.where(q > 0)[0]
        t = (-bb[i] + np.sqrt(q[i])) / aa
        loc = (o[i] + t[:, None] * d) * r
        z = t + cc[2]
        ok = z > zb[i]
        if corte is not None:
            ok &= corte(loc)
        i, loc, z = i[ok], loc[ok], z[ok]
        nn = (loc / r ** 2) @ A.T
        nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        zb[i], nor[i], gru[i] = z, nn, grupos.index(gr)
        mat[i] = pinta(loc) if pinta else MATS.index(m)

    def bl(a):
        return a.reshape(N, SS, N, SS, -1).swapaxes(1, 2).reshape(N, N, SS * SS, -1)
    mb, gb, zz, nb = bl(mat)[..., 0], bl(gru)[..., 0], bl(zb)[..., 0], bl(nor)
    im = np.zeros((N, N, 4), np.uint8)
    G, M, T = (np.full((N, N), -1) for _ in range(3))
    Z = np.full((N, N), -1e9)
    luz = LUZ * [-1, 1, 1] if vista == PERFIL else LUZ   # de perfil la cara no queda en sombra
    for y in range(N):
        for x in range(N):
            v = mb[y, x] >= 0
            if v.sum() < SS * SS * .5:
                continue
            k = np.bincount(gb[y, x][v]).argmax()
            s = v & (gb[y, x] == k)
            mm = np.bincount(mb[y, x][s]).argmax()
            s &= mb[y, x] == mm
            nn = nb[y, x][s].mean(0)
            G[y, x], Z[y, x], M[y, x] = k, zz[y, x][s].mean(), mm
            T[y, x] = int(np.digitize(nn @ luz / np.linalg.norm(nn), (-.05, .42, .86)))
    # fuera los píxeles sueltos de la silueta, que con contorno se ven como espinas
    s = np.pad(G >= 0, 1)
    G[(s[:-2, 1:-1].astype(int) + s[2:, 1:-1] + s[1:-1, :-2] + s[1:-1, 2:]) <= 1] = -1
    linea = hx(LINEA)
    for y in range(N):
        for x in range(N):
            if G[y, x] < 0:
                continue
            col = RAMPA[MATS[M[y, x]]][T[y, x]]
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                a, b = y + dy, x + dx
                if 0 <= a < N and 0 <= b < N and G[a, b] >= 0 and G[a, b] != G[y, x] \
                        and Z[a, b] - Z[y, x] > (.2 if "oreja" in grupos[G[a, b]] else .9):
                    col = linea
            im[y, x] = (*col, 255)
    if F.get("cara", True):
        rostro(F, im, G, M, grupos, V, H, vista, tipo)
    s = im[..., 3] > 0
    P = np.pad(s, 1)
    im[(P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]) & ~s] = (*linea, 255)
    return im


def rostro(F, im, G, M, grupos, V, H, vista, tipo):
    if vista == ESPALDA:
        return
    lienzos = {MATS.index(F.get("piel", "piel"))} | ({MATS.index("sombra")} if tipo == "golem" else set())
    cab = grupos.index("cabeza")
    # Los ojos van por encima del flequillo; el resto de la cara, no.
    pelo = grupos.index("pelo") if "pelo" in grupos else -9

    def px(q):
        q = V @ (H + q)
        return int(np.floor(q[0] + 16)), int(np.floor(SUELO - q[1]))

    def pon(x, y, col, ojo=False):
        if 0 <= x < N and 0 <= y < N and (G[y, x] == cab and M[y, x] in lienzos or ojo and G[y, x] == pelo):
            im[y, x] = (*hx(col), 255)
    ojo, brillo = F.get("ojos", LINEA), F.get("brillo", "f5ffe8")
    boca, mej = F.get("boca", "bd6a62"), F.get("mejilla", "f8a692")
    alto = F.get("ojo_alto", 3)
    if vista == FRENTE:
        cx, cy = px((0, -1.6, 5.6))
        for lado, x0 in ((-1, cx - 4), (1, cx + 2)):
            if F.get("parche") and lado == 1:
                for i in range(-1, 3):
                    for j in range(3):
                        pon(x0 + i, cy - 2 + j, LINEA)
                continue
            for i in range(2):
                for j in range(alto):
                    pon(x0 + i, cy + 1 - alto + j, ojo, True)
            if brillo:
                pon(x0, cy + 1 - alto, brillo, True)
        if boca:
            pon(cx - 1, cy + 2, boca), pon(cx, cy + 2, boca)
        if mej:
            pon(cx - 5, cy + 1, mej), pon(cx + 4, cy + 1, mej)
        if F.get("gafas"):
            for x in (cx - 5, cx - 2, cx + 1, cx + 4, cx - 1, cx):
                pon(x, cy - 1, F["gafas"])
            for x in (cx - 4, cx - 3, cx + 2, cx + 3):
                pon(x, cy + 1, F["gafas"])
    else:
        cx, cy = px((0, -1.4, 3.6))
        for i in range(2):
            for j in range(alto):
                pon(cx + i, cy + 1 - alto + j, ojo, True)
        if brillo:
            pon(cx + 1, cy + 1 - alto, brillo, True)
        if mej:
            pon(cx, cy + 1, mej)
        if boca:
            pon(cx + 2, cy + 2, boca)
        if F.get("gafas"):
            pon(cx - 1, cy - 1, F["gafas"]), pon(cx - 2, cy - 1, F["gafas"]), pon(cx, cy + 1, F["gafas"]), pon(cx + 1, cy + 1, F["gafas"])


def hoja(F, pasos=8):
    """Filas idle/walk por frente, espalda y perfil. `pasos`: 8 los ayudantes, 4 los clientes."""
    H = np.zeros((384, pasos * 64, 4), np.uint8)
    for fila, (an, v) in enumerate([(a, v) for v in (FRENTE, ESPALDA, PERFIL) for a in ("idle", "walk")]):
        for k in range(4 if an == "idle" else pasos):
            H[fila * 64:fila * 64 + 64, k * 64:k * 64 + 64] = doble(pintar(F, an, k * 8 // pasos if an == "walk" else k, v))
    return H


def sentado(F):
    """Frente, espalda y perfil. OJO: customer_ai voltea esta hoja al sentarse mirando a la
    derecha, al revés que al andar, así que el perfil sentado mira a la IZQUIERDA."""
    d, u, l = (doble(pintar(F, "sit", 0, v)) for v in (FRENTE, ESPALDA, PERFIL))
    return np.concatenate([d, u, l[:, ::-1]], 1)


def compania(F):
    """Sentada de frente: leyendo (2 fotogramas) y con el té (2)."""
    return np.hstack([doble(pintar({**F, "compania": q, "ojo_alto": 2 if q == "libro" else 3, "brillo": None if q == "libro" else "f5ffe8"}, "sit", f, FRENTE)) for q in ("libro", "taza") for f in (0, 1)])


def oficio(F):
    """De perfil: removiendo, martillando y con la varita (4 fotogramas cada uno)."""
    return np.hstack([doble(pintar({**F, "oficio": q}, "idle", f, PERFIL)) for q in OFICIO for f in range(4)])


def estudio(F):
    """De espaldas buscando en el estante, de frente leyendo y el «¡lo tengo!» (4 de cada)."""
    return np.hstack([doble(pintar({**F, "estudio": q, **({"ojo_alto": 2} if q == "lee" else {})}, "idle", f, v))
                      for q, v in (("alcanza", ESPALDA), ("lee", FRENTE), ("eureka", FRENTE)) for f in range(4)])


def faena(F, cual):
    """De perfil, cuatro fotogramas: el golpe (o el tirón) cae en el tercero."""
    return np.hstack([doble(pintar({**F, "faena": cual}, "idle", f, PERFIL)) for f in range(4)])


def doble(a):
    return a.repeat(2, 0).repeat(2, 1)
