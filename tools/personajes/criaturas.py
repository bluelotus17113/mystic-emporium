"""Gato y ogros: mismo volcado que los personajes, otro esqueleto."""
from math import cos, pi, sin

import numpy as np

import motor
from motor import ESPALDA, FRENTE, MATS, PERFIL, SUELO, TILT, doble, hx, pintar, rot

motor.RAMPA.update({k: [hx(c) for c in v.split()] for k, v in {
    "gato": "ab5130 d9742c ff9a42 ffb866", "gato2": "8e4326 ab5130 d9742c e8893a", "ogro": "3a4a52 4f7a4a 7fa84a a8c860",
    "ogro_rey": "52264a 8a3350 c04a50 e4785c", "colmillo": "cdb08c f6e4c0 fffbe8 fffbe8"}.items()})
MATS[:] = list(motor.RAMPA)


def rayas(q):
    m = np.full(len(q), MATS.index("gato"))
    m[(np.sin(q[:, 0] * 1.5 + q[:, 2] * 1.1) > .78) & (q[:, 1] > .4)] = MATS.index("gato2")
    return m


def gato(c, F, p):
    """`modo`: anda (también quieto), duerme, sienta, lame, agacha."""
    modo, f, per = F["modo"], p.f, p.perfil
    y = p.y * .7
    if modo == "duerme":
        r = .35 * (f % 2)
        c.eli((1.5, 4.2 + r * .5, -1), (9.4, 4.8 + r, 6.6), "gato", "torso", pinta=rayas)
        for k in range(12):                                   # la cola lo abraza
            a = -.5 + k * .24
            c.eli((1.5 + 9.6 * cos(a), 2, -1 + 8.4 * sin(a)), (1.7, 1.6, 1.7), "gato2" if k % 4 > 1 else "gato", "cola")
        H = np.array([-6.2, 5.8 + r * .3, 4.6])
    else:
        sen = modo in ("sienta", "lame")
        baja = 1.6 if modo == "agacha" else 0
        if sen:
            c.eli((0, 5, -1), (5, 5, 4.6), "gato", "torso", pinta=rayas)
            c.eli((0, 6, 2.2), (2.9, 3.6, 2.2), "blanco", "torso")
            for s in (-1, 1):
                c.eli((s * 4, 2.4, 1.4), (2.4, 2.4, 3), "gato", f"muslo{s}")
        else:
            largo = 5.4
            c.eli((0, 5.4 + y - baja, -2), (4.3, 3.7, largo + 1), "gato", "torso", pinta=rayas)
            c.eli((0, 5.8 + y - baja, 3.2), (3.2, 3, 2.4), "blanco", "pecho")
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
                c.tubo((s * 2.4, 4.8 - baja, z0), pie, 1.6, 1.4, "gato", f"pata{s}{z0}")
                c.eli(pie, (1.7, 1.3, 2), "blanco", f"pata{s}{z0}")
        q = p.lag * .9 + (f % 2) * .8 * (modo != "anda")
        a = np.array([0, 5.4 + y - baja * .3, -7.4 if not sen else -4])
        if per:
            pts = [a, a + [0, 3.4, -3], a + [0, 7.6 + q * .3, -2.6 + q * .4], a + [0, 9.4, -.6 + q]]
        elif sen:
            pts = [np.array([3, 1.6, -3]), np.array([8, 1.8, -1]), np.array([9.4, 4.4, -1]), np.array([8.8 + q * .5, 7.4, -1])]
        else:
            pts = [a, a + [3.6, 2.4, 0], a + [6.6 + q * .4, 5.4, 0], a + [6 + q, 8.6, 0]]
        for i in range(3):
            c.tubo(pts[i], pts[i + 1], 1.45, 1.35, "gato2" if i == 2 else "gato", "cola", n=6)
        H = np.array([p.lad, 12.4 + y - baja * 1.6, 4.4 if not sen else 1.6])
        if sen:
            H[1] += 1
        if modo == "lame":
            H += [.6, -1 + f % 2 * .5, 1]
        c.eli(H + [0, -4.4, 0], (3.9, 1, 3.7), "turquesa", "collar")
        c.eli(H + [0, -5, 4], (1, 1, .9), "oro", "cascabel")

    def cara(q):
        m = np.full(len(q), MATS.index("gato"))
        m[(np.abs(q[:, 0]) < .9) & (q[:, 1] > 2.6) | (np.abs(np.abs(q[:, 0]) - 2.7) < .6) & (q[:, 1] > 3)] = MATS.index("gato2")
        m[(q[:, 2] > 2.4) & (q[:, 1] < -1.2) & (np.abs(q[:, 0]) < 3.6)] = MATS.index("blanco")
        return m
    c.eli(H, (6.3, 5.1, 5.4), "gato", "cabeza", pinta=cara)
    for s in (-1, 1):
        x = s * (2.8 if per else 4)
        c.tubo(H + [x, 3, -.2], H + [x * 1.22, 7.6, -.6], 2.3, .7, "gato", f"oreja{s}", .7)
        c.tubo(H + [x, 3.4, 1.2], H + [x * 1.16, 6, .8], 1.2, .4, "rosa", f"oreja{s}", .6)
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


def cara_gato(im, F, f, vista):
    """La cabeza cambia de sitio según el modo: ojos y hocico se estampan aquí."""
    if vista == ESPALDA:
        return im
    modo = F["modo"]
    c, p = motor.Cuerpo(), motor.Pose("walk" if F.get("anda") else "idle", f, vista)
    H = gato(c, F, p); V = rot("x", TILT) @ rot("y", vista)
    q = V @ (H + ((0, -.6, 5.) if vista == FRENTE else (0, -.4, .6)))
    x, y = int(np.floor(q[0] + 16)), int(np.floor(SUELO - q[1]))
    K, W, R = "2b1b35", "f5ffe8", "c85a6a"

    def pon(dx, dy, col):
        if 0 <= y + dy < 32 and 0 <= x + dx < 32:
            im[y + dy, x + dx] = (*hx(col), 255)
    if vista == PERFIL:
        for d in (0, 1):
            pon(1, d - 1, K)
        pon(2, 0, K); pon(2, -1, W); pon(4, 1, R)
        return im
    for x0 in (-4, 2):
        if modo in ("duerme", "lame"):
            pon(x0, 0, K); pon(x0 + 1, 0, K); pon(x0 - (x0 < 0), -1 if modo == "lame" else 0, K)
        else:
            for i in (0, 1):
                for j in (-2, -1, 0):
                    pon(x0 + i, j, K)
            pon(x0, -2, W)
    pon(-1, 1, R); pon(0, 1, R)
    if modo == "lame" and f % 2:
        pon(0, 2, "f8a692"); pon(0, 3, "f8a692")
    return im


def hoja_gato():
    H = np.zeros((640, 256, 4), np.uint8)
    G = dict(cuerpo="gato", piel="gato", cara=False)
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
    t = []
    for k in range(4):
        im = pintar(F, "walk", k * 2, GIRO)
        H = ogro(motor.Cuerpo(), F, motor.Pose("walk", k * 2, GIRO)); V = rot("x", TILT) @ rot("y", GIRO)
        q = V @ (H + [0, 0, 4.6]); x, y = int(np.floor(q[0] + 16)), int(np.floor(SUELO - q[1]))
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


HOJAS = {"ogro_migas_anim": hoja_migas, "ogre_walk_coraza": lambda: hoja_ogro(dict(OGRO, coraza=True)), "cat_anim": hoja_gato, "ogre_walk": lambda: hoja_ogro(OGRO), "ogre_boss_walk": lambda: hoja_ogro(REY)}
