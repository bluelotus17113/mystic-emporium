"""Gato y ogros: mismo volcado que los personajes, otro esqueleto."""
from math import cos, pi, sin

import numpy as np

import motor
from motor import ESPALDA, FRENTE, MATS, PERFIL, SUELO, TILT, doble, hx, pintar, rot

motor.RAMPA.update({k: [hx(c) for c in v.split()] for k, v in {
    "gato": "ab5130 d9742c ff9a42 ffb866", "gato2": "8e4326 ab5130 d9742c e8893a", "ogro": "3a4a52 4f7a4a 7fa84a a8c860",
    "ogro_rey": "52264a 8a3350 c04a50 e4785c", "colmillo": "cdb08c f6e4c0 fffbe8 fffbe8",
    "m_negro": "2b2440 3d3458 564a78 7a6ea0", "m_gris": "56506c 7c7590 a39cb4 c8c2d4", "m_gris2": "433c58 56506c 7c7590 a39cb4",
    "m_crema": "cdb08c ead2a6 f6e4c0 fffbe8", "m_canela": "7a4a30 a56a3c cf9450 ecba78", "m_cuero": "523428 7a4a30 94583a b87248",
    "m_nieve": "a9a0c8 d4cce6 f0ecf8 ffffff", "m_malva": "4b2f86 6e3aa0 9d6dff c89bff", "m_zorro": "96382c c4502e ee7436 ffa25a",
    "m_dragon": "1f5a5e 2f8a84 4fb8a4 92e8c0", "m_panza": "b98a34 dcb04c f2d070 ffeeb0"}.items()})
MATS[:] = list(motor.RAMPA)


# Mascotas: el mismo esqueleto y las mismas posturas; cambian pelaje, orejas, cola y adornos.
NARANJA = dict(pelo="gato", raya="gato2", claro="blanco", collar="turquesa")
MASCOTAS = {
    "medianoche": dict(pelo="m_negro", claro="m_negro", collar="rojo", iris="f0c060"),
    "ceniza": dict(pelo="m_gris", raya="m_gris2", claro="m_crema", collar="oro", iris="9ccb52"),
    "perro": dict(pelo="m_canela", claro="m_crema", mancha="m_crema", collar="rojo", oreja="caida", cola="corta"),
    "conejo": dict(pelo="m_nieve", claro="m_nieve", collar="m_malva", oreja="larga", cola="pompon", iris="c85a6a"),
    "zorro": dict(pelo="m_zorro", claro="blanco", bota="m_negro", collar="turquesa", oreja="ancha", cola="gorda", punta="blanco"),
    "mapache": dict(pelo="m_gris", claro="m_crema", antifaz="m_negro", bota="m_negro", iris="f6e4c0", collar="verde", oreja="redonda", cola="gorda", anillas="m_negro"),
    "dragon": dict(pelo="m_dragon", claro="m_panza", collar=None, oreja="cuernos", cola="dragon", alas="m_malva", iris="f0c060", liso=True),
}


def rayas(T):
    def f(q):
        m = np.full(len(q), MATS.index(T["pelo"]))
        if T.get("raya"):
            m[(np.sin(q[:, 0] * 1.5 + q[:, 2] * 1.1) > .78) & (q[:, 1] > .4)] = MATS.index(T["raya"])
        if T.get("mancha"):
            m[(np.sin(q[:, 2] * .8 + 1) > .2) & (q[:, 0] > .6)] = MATS.index(T["mancha"])
        return m
    return f


def gato(c, F, p):
    """`modo`: anda (también quieto), duerme, sienta, lame, agacha."""
    modo, f, per = F["modo"], p.f, p.perfil
    T = F.get("traje", NARANJA)
    piel, claro, bota = T["pelo"], T["claro"], T.get("bota", T["claro"])
    osc, ore, cola = T.get("raya", piel), T.get("oreja", "gato"), T.get("cola", "fina")
    fina = {"gorda": 1.75, "dragon": 1.15}.get(cola, 1)
    y = p.y * .7
    if modo == "duerme":
        r = .35 * (f % 2)
        c.eli((1.5, 4.2 + r * .5, -1), (9.4, 4.8 + r, 6.6), piel, "torso", pinta=rayas(T))
        for k in range(12):                                   # la cola lo abraza
            a = -.5 + k * .24
            c.eli((1.5 + 9.6 * cos(a), 2, -1 + 8.4 * sin(a)), (1.7 * fina, 1.6 * fina, 1.7 * fina), (T.get("anillas") or osc) if k % 4 > 1 else piel, "cola") if cola not in ("pompon", "corta") else None
        H = np.array([-6.2, 5.8 + r * .3, 4.6])
    else:
        sen = modo in ("sienta", "lame")
        baja = 1.6 if modo == "agacha" else 0
        if sen:
            c.eli((0, 5, -1), (5, 5, 4.6), piel, "torso", pinta=rayas(T))
            c.eli((0, 6, 2.2), (2.9, 3.6, 2.2), claro, "torso")
            for s in (-1, 1):
                c.eli((s * 4, 2.4, 1.4), (2.4, 2.4, 3), piel, f"muslo{s}")
        else:
            largo = 5.4
            c.eli((0, 5.4 + y - baja, -2), (4.3, 3.7, largo + 1), piel, "torso", pinta=rayas(T))
            c.eli((0, 5.8 + y - baja, 3.2), (3.2, 3, 2.4), claro, "pecho")
        for s in (-1, 1):
            for z0, d in ((3.4, 0), (-5.4, pi)):
                if sen and z0 < 0:
                    continue
                w = p.w + (0 if s < 0 else pi) + d
                z = z0 + (2.4 * cos(w) if p.anda else 0) + (2.2 if modo == "agacha" and z0 > 0 else 0)
                alto = max(0, -sin(w)) * 1.8 if p.anda else 0
                pie = np.array([s * 2.5, 1.2 + alto, z])
                if modo == "lame" and s > 0:
                    pie = np.array([2.4, 8.4 + f % 2 * 1.2, 6.4])
                c.tubo((s * 2.4, 4.8 - baja, z0), pie, 1.6, 1.4, piel, f"pata{s}{z0}")
                c.eli(pie, (1.7, 1.3, 2), bota, f"pata{s}{z0}")
        q = p.lag * .9 + (f % 2) * .8 * (modo != "anda")
        a = np.array([0, 5.4 + y - baja * .3, -7.4 if not sen else -4])
        if per:
            pts = [a, a + [0, 3.4, -3], a + [0, 7.6 + q * .3, -2.6 + q * .4], a + [0, 9.4, -.6 + q]]
        elif sen:
            pts = [np.array([3, 1.6, -3]), np.array([8, 1.8, -1]), np.array([9.4, 4.4, -1]), np.array([8.8 + q * .5, 7.4, -1])]
        else:
            pts = [a, a + [3.6, 2.4, 0], a + [6.6 + q * .4, 5.4, 0], a + [6 + q, 8.6, 0]]
        if cola == "pompon":
            c.eli(a + ([0, .6, 0] if not sen else [0, -2, -1]), (2.1, 2.1, 2.1), claro, "cola")
        elif cola == "corta":
            c.tubo(a, a + [(1.4 + q * .8) * (not per), 4.2, -1.8 + q * .5 * per], 1.5, 1, piel, "cola", n=6)
        else:
            for i in range(3):
                an = T.get("anillas") if i == 1 else None
                c.tubo(pts[i], pts[i + 1], 1.45 * (fina if i else 1), 1.35 * fina * (.5 if cola == "dragon" and i == 2 else 1), an or (T.get("punta", osc) if i == 2 else piel), "cola", n=6)
            if cola == "dragon":
                c.eli(pts[3], (1.9, 1.9, .9), T["alas"], "cola")
        H = np.array([p.lad, 12.4 + y - baja * 1.6, 4.4 if not sen else 1.6])
        if sen:
            H[1] += 1
        if modo == "lame":
            H += [.6, -1 + f % 2 * .5, 1]
        if T["collar"]:
            c.eli(H + [0, -4.4, 0], (3.9, 1, 3.7), T["collar"], "collar")
            c.eli(H + [0, -5, 4], (1, 1, .9), "oro", "cascabel")
        if T.get("alas"):                                     # cerradas; al andar se abren un poco
            ab = 1.4 * sin(p.w) if p.anda else .4 * (f % 2)
            for s in (-1, 1):
                h = np.array([s * 2.6, 8.4 + y - baja, -1.6])
                c.tubo(h, h + [s * (4.6 + ab), 4.6 + ab, -2], 1.3, .7, piel, f"ala{s}", .6)
                c.eli(h + [s * 2.9, 1.6 + ab * .4, -1.4], (2.9, 2.6, .8), T["alas"], f"ala{s}")

    def cara(q):
        m = np.full(len(q), MATS.index(piel))
        m[(np.abs(q[:, 0]) < .9) & (q[:, 1] > 2.6) | (np.abs(np.abs(q[:, 0]) - 2.7) < .6) & (q[:, 1] > 3)] = MATS.index(osc)
        if T.get("antifaz"):
            m[(np.abs(q[:, 1] + .2) < 1.7) & (q[:, 2] > 0)] = MATS.index(T["antifaz"])
        m[(q[:, 2] > 2.4) & (q[:, 1] < -1.2) & (np.abs(q[:, 0]) < 3.6)] = MATS.index(claro)
        return m
    c.eli(H, (6.3, 5.1, 5.4), piel, "cabeza", pinta=cara)
    for s in (-1, 1):
        x = s * (2.8 if per else 4)
        b, g = H + [x, 3, -.2], f"oreja{s}"
        if ore == "larga":
            k = .5 * p.lag + (3 if modo == "duerme" else 0)
            c.tubo(b - [x * .3, 0, 0], H + [x * .95, 9.6 - k, -1.6 - k * .5], 1.7, 1.2, piel, g, .8)
            c.tubo(b - [x * .3, -.6, -1], H + [x * .93, 8.6 - k, -.6 - k * .5], .9, .6, "rosa", g, .6)
        elif ore == "caida":
            c.tubo(H + [s * 4.6, 3, 0], H + [s * 7, -1.6 + .3 * p.lag, .6], 1.9, 1.6, "m_cuero", g, .8)
        elif ore == "redonda":
            c.eli(H + [x * 1.05, 4.6, -.4], (2.1, 2.1, 1.1), piel, g); c.eli(H + [x * 1.05, 4.5, .5], (1.1, 1.1, .6), T["antifaz"], g)
        elif ore == "cuernos":
            c.tubo(H + [x * .8, 3.6, -.6], H + [x * 1.3, 8, -2.4], 1.3, .5, "colmillo", g, .9)
            c.tubo(H + [s * 5.4, .6, -.6], H + [s * 8.4, 2, -1.6], 1.5, .5, T["alas"], f"aleta{s}", .6)
        else:
            an = 2.7 if ore == "ancha" else 2.3
            c.tubo(b, H + [x * 1.22, 7.6, -.6], an, .7, piel, g, .7)
            c.tubo(H + [x, 3.4, 1.2], H + [x * 1.16, 6, .8], 1.2, .4, "rosa" if ore == "gato" else bota, g, .6)
    if ore == "cuernos":                                      # cresta
        c.tubo(H + [0, 4.4, 1], H + [0, 6.4, -2], 1.1, .6, T["alas"], "cresta")
    return H


def ogro(c, F, p):
    """Mole de brazos largos; el Rey añade corona, hombreras de púas y capa. Con `coraza`
    va de hierro, y Migas lleva bufanda en lugar de garrote."""
    piel, rey, y, per = F["piel"], F.get("rey"), p.y, p.perfil
    hierro, migas = F.get("coraza"), F.get("migas")
    for s, fase in ((-1, 0), (1, pi)):
        z = 3.2 * cos(p.w + fase)
        alto = max(0, -sin(p.w + fase)) * 2.2
        pie = np.array([s * 3.5, 1.7 + alto, z + .4])
        c.tubo((s * 3, 6 + p.bob, 0), pie + [0, 1, 0], 2.6, 2.3, piel, f"pierna{s}")
        c.eli(pie, (2.7, 1.8, 3.4), "cuero" if not rey else "negro", f"bota{s}")
        bz = -3 * cos(p.w + fase)
        hom, puno = np.array([s * 6.4, 12.4 + y, -.4]), np.array([s * 9, 5.6 + y + abs(bz) * .2, bz + 1])
        c.tubo(hom, puno, 2.6, 2.3, piel, f"brazo{s}")
        c.eli(puno, (2.7, 2.6, 2.7), piel, f"brazo{s}")
        c.eli(puno + [-s * .5, 2.7, -.2], (2.6, 1, 2.6), "oro" if rey else "cuero", f"brazo{s}")
        if rey:
            c.eli(hom + [s * 1.2, .6, 0], (3.2, 2.3, 3.4), "noche", f"hombro{s}")
            c.tubo(hom + [s * 2, 2, 0], hom + [s * 3.6, 5, 0], 1.2, .5, "hueso", f"hombro{s}", n=5)
        if hierro:
            c.eli(hom + [s * .8, .8, 0], (3.6, 2.8, 3.8), "acero", f"hombro{s}")
        if s < 0 and not migas:                                 # garrote en la mano cercana
            m = puno + [-.6, 0, 1.6]
            fin = m + [-2.6, 9, .6]
            c.tubo(m - [-.8, 2.6, 0], fin, 1, 2.5 if not rey else 1, "cuero", "garrote", n=12)
            if rey:
                c.eli(fin, (3, 3, 3), "acero", "garrote")
            for dx, dy in ((-3.4, .6), (3.2, 1), (0, 3.6), (-2.6, -2.2)):
                c.tubo(fin + [dx * .6, dy * .6, .6], fin + [dx * 1.15, dy * 1.15, .6], 1, .5, "hueso", "garrote", n=4)

    def panza(q):
        m = np.full(len(q), MATS.index("acero" if hierro else "cuero" if migas else piel))
        m[q[:, 1] < -2.8] = MATS.index("cuero" if not rey else "vino")
        m[np.abs(q[:, 1] + 2.4) < .8] = MATS.index("oro" if rey else "negro")
        m[np.abs(q[:, 0] - q[:, 1] * .9 + (q[:, 2] if per else 0) * .8) < 1] = MATS.index("negro" if hierro else "cuero" if not rey else "oro")
        return m
    if rey:
        for t in np.linspace(0, 1, 9):
            c.eli((0, 14.6 + y - 12 * t, -4.6 - 2 * t - .5 * p.lag * t), (6 + 2 * t, 1.6, 1.1), "vino", "capa")
    c.eli((p.lad * .5, 9.2 + y, 0), (6.4, 5.8, 5.6), piel, "torso", pinta=panza)
    H = np.array([p.lad, 16.4 + y, 2.6])
    c.eli(H, (5.4, 4.5, 4.8), piel, "cabeza")
    c.eli(H + [0, -2.4, 1.2], (4.8, 2.3, 4.2), piel, "cabeza")
    for s in (-1, 1):
        c.tubo(H + [s * 4.8, .4, -1], H + [s * 8, 1.8 + p.aleteo * .5, -1.8], 1.7, .6, piel, f"oreja{s}", .6)
        if not rey:
            c.tubo(H + [s * 3.2, 3, 0], H + [s * 4.8, 5.8, 0], 1.4, .6, "hueso", f"cuerno{s}")
    if hierro:
        c.eli(H + [0, 1.9, -.4], (5.8, 3.4, 5.2), "acero", "casco")
        c.eli(H + [0, 1.2, -.2], (6, .9, 5.5), "oro", "casco")
    if migas:
        c.eli(H + [0, 2.6, -.6], (5, 2.5, 4.5), "castano", "pelo")
        c.eli((p.lad * .5, 12.9 + y, .8), (5.4, 1.7, 5), "vino", "bufanda")
        c.tubo((-3.2, 12 + y, 5.2), (-3.6, 7.6 + y + p.lag * .4, 6), 1.5, 1.5, "vino", "bufanda", .6)
    if rey:
        c.eli(H + [0, 3.6, 0], (4.6, 1.2, 4.3), "oro", "corona")
        for k in range(7):
            a = 2 * pi * k / 7
            c.tubo(H + [4 * sin(a), 4, 3.7 * cos(a)], H + [4.3 * sin(a), 6.2, 4 * cos(a)], 1, .5, "oro", "corona", n=4)
        c.eli(H + [0, 3.8, 4.4], (1, 1, .7), "rojo", "gema")
    return H


motor.CUERPO.update(gato=gato, ogro=ogro)
OGRO = dict(cuerpo="ogro", piel="ogro", cara=False)
REY = dict(OGRO, piel="ogro_rey", rey=True)


MENUDO = .7                           # las mascotas, con el punto del mismo grueso que la gente


def cara_gato(im, F, f, vista):
    """La cabeza cambia de sitio según el modo: ojos y hocico se estampan aquí."""
    if vista == ESPALDA:
        return im
    modo = F["modo"]
    c, p = motor.Cuerpo(), motor.Pose("walk" if F.get("anda") else "idle", f, vista)
    H = gato(c, F, p); V = rot("x", TILT) @ rot("y", vista)
    q = V @ (H + ((0, -.6, 5.) if vista == FRENTE else (0, -.4, .6)))
    x, y = int(np.floor(q[0] * MENUDO + 16)), int(np.floor(SUELO - q[1] * MENUDO))
    K, W, R = "2b1b35", "f5ffe8", "c85a6a"
    T = F.get("traje", NARANJA)
    iris, noche = T.get("iris"), T["pelo"] == "m_negro" or T.get("antifaz")
    if noche:
        R = "f07f98"

    def pon(dx, dy, col):
        if 0 <= y + dy < 32 and 0 <= x + dx < 32:
            im[y + dy, x + dx] = (*hx(col), 255)
    if vista == PERFIL:
        for d in (0, 1):
            pon(1, d - 1, K)
        pon(2, 0, iris or K); pon(2, -1, W); pon(4, 1, R)
        return im
    for x0 in (-3, 1):
        if modo in ("duerme", "lame"):
            pon(x0, 0, K); pon(x0 + 1, 0, K); pon(x0 - (x0 < 0), -1 if modo == "lame" else 0, K)
        else:
            for i in (0, 1):
                for j in (-1, 0):
                    pon(x0 + i, j, K)
            pon(x0, -1, W)
            if iris:
                pon(x0 + 1, 0, iris)
    pon(-1, 1, R); pon(0, 1, R)
    if modo == "lame" and f % 2:
        pon(0, 2, "f8a692"); pon(0, 3, "f8a692")
    return im


def hoja_gato(traje=NARANJA):
    H = np.zeros((640, 256, 4), np.uint8)
    G = dict(cuerpo="gato", piel="gato", cara=False, traje=traje, esc=MENUDO)
    filas = [(FRENTE, "anda", 0, 4), (FRENTE, "anda", 1, 4), (ESPALDA, "anda", 0, 4), (ESPALDA, "anda", 1, 4), (PERFIL, "anda", 0, 4), (PERFIL, "anda", 1, 4),
             (FRENTE, "duerme", 0, 2), (FRENTE, "sienta", 0, 2), (FRENTE, "lame", 0, 2), (PERFIL, "agacha", 0, 2)]
    # orden de filas de cat.tscn: abajo, arriba y lado (quieto, andando), dormir, sentarse, lamerse, agacharse
    for i, (v, modo, anda, n) in enumerate(filas):
        for k in range(n):
            F = dict(G, modo=modo, anda=anda); f = k * 2 if anda else k
            im = pintar(F, "walk" if anda else "idle", f, v)
            H[i * 64:i * 64 + 64, k * 64:k * 64 + 64] = doble(cara_gato(im, F, f, v))
    return H


GIRO = .55                            # el ogro anda en 3/4, mirando a la derecha


def hoja_ogro(F):
    """`esc` y `lienzo` son los del explorador y el coloso: nunca se estira un dibujo."""
    t, e, n = [], F.get("esc", 1), F.get("lienzo", 32)
    for k in range(4):
        im = pintar(F, "walk", k * 2, GIRO)
        H = ogro(motor.Cuerpo(), F, motor.Pose("walk", k * 2, GIRO)); V = rot("x", TILT) @ rot("y", GIRO)
        q = V @ (H + [0, 0, 4.6]); x, y = int(np.floor(q[0] * e + n / 2)), int(np.floor(SUELO + n - 32 - q[1] * e))
        L, O, D = "2b1b35", "ffe07a", "fffbe8"
        for j, fila in enumerate(("LL...LL", ".LO.OL.", ".......", "D.....D", "DLLLLLD", ".......")):
            for i, z in enumerate(fila):
                if z != ".":
                    im[y - 2 + j, x - 3 + i] = (*hx({"L": L, "O": O, "D": D}[z]), 255)
        t.append(doble(im))
    return np.hstack(t)


def hoja_migas():
    """Como la de un cliente: quieto y andando, de frente, de espaldas y de perfil."""
    F = dict(OGRO, migas=True)
    H = np.zeros((384, 256, 4), np.uint8)
    K, W, D = "2b1b35", "f5ffe8", "fffbe8"
    for fila, (an, v) in enumerate([(a, v) for v in (FRENTE, ESPALDA, PERFIL) for a in ("idle", "walk")]):
        for k in range(4):
            f = k * 2 if an == "walk" else k
            im = pintar(F, an, f, v)
            q = rot("x", TILT) @ rot("y", v) @ (ogro(motor.Cuerpo(), F, motor.Pose(an, f, v)) + [0, 0, 4.6])
            x, y = int(np.floor(q[0] + 16)), int(np.floor(SUELO - q[1]))
            cara = {FRENTE: ("KW...KW", "KK...KK", ".......", ".D...D.", "..KKK.."), PERFIL: ("KW.", "KK.", "...", "..D", ".KK")}.get(v, ())
            for j, t in enumerate(cara):
                for i, z in enumerate(t):
                    if z != ".":
                        im[y - 2 + j, x - (3 if v == FRENTE else 2) + i] = (*hx({"K": K, "W": W, "D": D}[z]), 255)
            H[fila * 64:fila * 64 + 64, k * 64:k * 64 + 64] = doble(im)
    return H


HOJAS = {"ogro_migas_anim": hoja_migas, "ogre_walk_coraza": lambda: hoja_ogro(dict(OGRO, coraza=True)), "cat_anim": hoja_gato, "ogre_walk": lambda: hoja_ogro(OGRO), "ogre_boss_walk": lambda: hoja_ogro(dict(REY, esc=1.85, lienzo=64)),
         "ogre_walk_chico": lambda: hoja_ogro(dict(OGRO, esc=.8)), "ogre_walk_grande": lambda: hoja_ogro(dict(OGRO, esc=1.35, lienzo=46)),
         "ogre_walk_coraza_grande": lambda: hoja_ogro(dict(OGRO, coraza=True, esc=1.35, lienzo=46)),
         **{f"mascota_{k}": (lambda T=T: hoja_gato(T)) for k, T in MASCOTAS.items()}}
