"""Las siete criaturas de la isla, de perfil: cuatro fotogramas quietas (dos de ellos
comiendo o mirando) y cuatro andando. Mismo volcado que los personajes."""
from math import cos, pi, sin

import numpy as np

import motor
from motor import MATS, PERFIL, SUELO, TILT, doble, hx, pintar, rot

motor.RAMPA.update({k: [hx(c) for c in v.split()] for k, v in {
    "ciervo": "7c4238 a5633f c98a52 ebb878", "zorro": "8f8aa8 c4c6dc ecebf4 ffffff", "conejo": "7a5648 a5795c c99c76 e8c8a0",
    "puas": "35222a 52383a 7a5648 a87c5c", "salamandra": "1f1d25 33303f 4d4860 756f8c", "ascua": "d8432f ff7a30 ffb040 ffe07a",
    "lagarto": "8a5c28 b98a34 dcb04c f2d070", "rana": "2f5753 3b7d4f 63ab3e 9ccb52", "panza": "cdb08c ead2a6 f6e4c0 fffbe8"}.items()})
MATS[:] = list(motor.RAMPA)


def manchas(base, otra, cada=1.9, corte=.8):
    def f(q):
        m = np.full(len(q), MATS.index(base))
        m[(np.sin(q[:, 2] * cada) * np.sin(q[:, 1] * cada + 1) > corte - .35) & (q[:, 1] > 0)] = MATS.index(otra)
        return m
    return f


def panza(base):
    def f(q):
        m = np.full(len(q), MATS.index(base)); m[q[:, 1] < -1.4] = MATS.index("panza")
        return m
    return f


def bestia(c, F, p):
    """Cuatro patas. h: alto de la pata, r: grosor, L: medio largo, k: cabeza."""
    m, h, r, L, k = F["piel"], F["h"], F["r"], F["L"], F["k"]
    come = not p.anda and p.f >= 2
    y = p.bob * .7
    for s in (-1, 1):
        for z0, d in ((L * .68, 0), (-L * .68, pi)):
            w = p.w + (0 if s < 0 else pi) + d
            z = z0 + (h * .38 * cos(w) if p.anda else 0)
            alto = max(0, -sin(w)) * h * .28 if p.anda else 0
            c.tubo((s * r * .5, h + y, z0), (s * r * .5, 1 + alto, z), F["pata"] * 1.25, F["pata"], m, f"pata{s}{z0}")
            c.eli((s * r * .5, .9 + alto, z + .4), (F["pata"], .9, F["pata"] * 1.2), F.get("casco", m), f"pata{s}{z0}")
    c.eli((0, h + r * .55 + y, 0), (r * .86, r, L), m, "torso", pinta=F.get("pinta") or panza(m))
    H = np.array([0, h + F["cuello"] + y, L + F["adel"]]) if not come else np.array([0, F.get("come", k + 1.2) + p.f % 2 * .5, L + F["adel"] + 1])
    c.tubo((0, h + r * .8 + y, L * .72), H - [0, 0, .6], r * .5, k * .62, m, "cuello")
    c.eli(H, (k * .85, k * .9, k), m, "cabeza")
    c.eli(H + [0, -k * .28, k * .95], (k * .42, k * .4, k * F.get("morro", .7)), F.get("hocico", m), "cabeza")
    c.eli(H + [0, -k * .16, k * (.95 + F.get("morro", .7))], (.8, .8, .7), "negro", "nariz")
    e = F["oreja"]
    for s in (-1, 1):
        a = H + [s * k * .5, k * .6, -k * .2]
        c.tubo(a, a + [s * .6, e * (.5 if come and e > 5 else 1), -e * (.75 if come and e > 5 else .28)], F.get("gorda", 1.1), .5, m, f"oreja{s}")
        if F.get("astas"):
            b = H + [s * .8, k * .7, -.2]
            t1, t2 = b + [s * 1.6, 3.6, -2.2], b + [s * 2, 7.6, -.8]
            c.tubo(b, t1, .75, .65, "hueso", f"asta{s}"); c.tubo(t1, t2, .65, .5, "hueso", f"asta{s}")
            c.tubo(t1, t1 + [0, 2.4, -2.6], .6, .45, "hueso", f"asta{s}"); c.tubo(b + [s * .8, 1.8, -1], b + [s * .8, 3.6, 1.6], .6, .45, "hueso", f"asta{s}")
    cola, q = F["cola"], p.lag * .5
    a = np.array([0, h + r * .9 + y, -L * .9])
    if cola == "pompon":
        c.eli(a + [0, .2, -.8], (1.5, 1.6, 1.5), "blanco", "cola")
    elif cola == "larga":
        for i in range(8):
            t = i / 7
            c.eli(a + [0, -1.4 * t + 2.2 * t * t + q * t, -8.4 * t], (1.4 + 1.7 * sin(pi * t),) * 3, m if i < 6 else F["punta"], "cola")
    if F.get("puas"):
        for i in range(5):
            for j in range(-2, 3):
                b = np.array([j * r * .32, h + r * (1.15 - abs(j) * .16) + y, -L * .85 + i * L * .4])
                c.tubo(b, b + [j * .5, 2.3, -1.7], 1.1, .4, "puas", f"pua{i}")
    return H


def reptil(c, F, p):
    """Pegado al suelo, patas a los lados y la cola haciendo eses."""
    m, w = F["piel"], p.w
    y = 3.1 + (.4 if p.f % 2 else 0)
    for s in (-1, 1):
        for z0, d in ((4, 0), (-4, pi)):
            z = z0 + (2 * cos(w + d + (s > 0) * pi) if p.anda else .6)
            c.tubo((s * 1.6, y - .4, z0), (s * 4, 1, z), 1.2, 1, m, f"pata{s}{z0}")
    for i in range(12):
        t = i / 11
        c.eli((1.4 * sin(t * 5 + w * p.anda), y - 1.6 * t + (2.6 * max(0, t - .6) if F.get("alza") else 0), -5 - 9 * t), (2.4 * (1 - t) + .6,) * 3, m if i % 4 or not F.get("moteado") else F["moteado"], "cola")
    c.eli((0, y + .5, 0), (3.2, 2.9, 6.6), m, "torso", pinta=manchas(m, F["moteado"]) if F.get("moteado") else panza(m))
    H = np.array([0, y + 2 + (1 if not p.anda and p.f >= 2 else 0), 8])
    c.eli(H, (2.9, 2.5, 3.4), m, "cabeza"); c.eli(H + [0, -.5, 2.2], (2.2, 1.5, 2), m, "cabeza")
    if F.get("cresta"):
        for i in range(6):
            c.tubo((0, y + 2.6, 5 - i * 2), (0, y + 6.4 - abs(i - 2) * .6, 3.6 - i * 2), 1.3, .7, F["cresta"], "cresta")
    return H


def rana(c, F, p):
    salto = (0, 3.6, 5, 1.4)[p.f // 2] if p.anda else 0
    est = salto > 3
    y = 4.4 + salto + (.4 if not p.anda and p.f % 2 else 0)
    for s in (-1, 1):
        if est:
            c.tubo((s * 3, y - 1, -3), (s * 3.4, y - 2.6, -8.4), 1.7, 1.1, "rana", f"pata{s}")
            c.tubo((s * 2.6, y - 1, 3), (s * 3, y - 3, 5.6), 1.1, .9, "rana", f"mano{s}")
        else:
            c.eli((s * 3.8, y - 1.6, -2.4), (2, 2.4, 3.6), "rana", f"pata{s}"); c.eli((s * 4.4, y - 3.6, 0), (1.5, .9, 2.8), "rana", f"pata{s}")
            c.tubo((s * 2.8, y - .6, 3), (s * 3.2, y - 3.6, 4.4), 1.1, .9, "rana", f"mano{s}")
    c.eli((0, y, 0), (4.6, 3.9, 5.8), "rana", "torso", pinta=panza("rana"), R=rot("x", -.3))
    H = np.array([0, y + 2, 3.8])
    c.eli(H, (4.2, 2.9, 3.8), "rana", "cabeza", pinta=panza("rana"))
    if not p.anda and p.f == 3:
        c.eli(H + [0, -2.2, 2.4], (2.8, 2.6, 2.6), "panza", "papo")
    for s in (-1, 1):
        c.eli(H + [s * 2.4, 2.6, .4], (1.5, 1.6, 1.5), "rana", f"ojo{s}")
    return H


motor.CUERPO.update(bestia=bestia, reptil=reptil, rana=rana)
B = dict(cuerpo="bestia", cara=False)
FAUNA = {   # ojo: dónde cae respecto al centro de la cabeza (y, z)
    "ciervo": dict(B, piel="ciervo", h=8.4, r=4.2, L=6.6, k=2.9, pata=1.05, casco="negro", cuello=9, adel=2.4, come=5, oreja=2.4, astas=True, cola="pompon", ojo=(.4, .6), pinta=manchas("ciervo", "panza", 2.1, 1.15)),
    "zorro": dict(B, piel="zorro", h=4.6, r=3.3, L=5.6, k=3.1, pata=1.05, cuello=5.6, adel=1.6, oreja=3.4, gorda=1.4, cola="larga", punta="blanco", morro=.9, ojo=(.5, .8)),
    "conejo": dict(B, piel="conejo", h=2.4, r=3.6, L=4.4, k=2.9, pata=1.2, cuello=5.6, adel=.6, oreja=6.4, gorda=1.2, cola="pompon", morro=.35, ojo=(.5, .6)),
    "erizo": dict(B, piel="panza", h=1.6, r=4, L=5, k=2.5, pata=1, cuello=2.6, adel=1.2, oreja=1.2, cola="", puas=True, pinta=lambda q: np.full(len(q), MATS.index("puas")), morro=.9, ojo=(.5, .8)),
    "rana": dict(cuerpo="rana", cara=False, ojo=(2.8, 1.2)),
    "lagarto": dict(cuerpo="reptil", cara=False, piel="lagarto", cresta="ascua", alza=True, ojo=(.8, .8)),
    "salamandra": dict(cuerpo="reptil", cara=False, piel="salamandra", moteado="ascua", ojo=(.8, .8)),
}


def hoja_fauna(nombre):
    F, filas = FAUNA[nombre], []
    for anim, fs in (("idle", (0, 1, 2, 3)), ("walk", (0, 2, 4, 6))):
        t = []
        for f in fs:
            im = pintar(F, anim, f, PERFIL)
            H = motor.CUERPO[F["cuerpo"]](motor.Cuerpo(), F, motor.Pose(anim, f, PERFIL))
            q = rot("x", TILT) @ rot("y", PERFIL) @ (H + [0, *F["ojo"]])
            x, y = int(np.floor(q[0] + 16)), int(np.floor(SUELO - q[1]))
            for dy, col in ((0, "2b1b35"), (-1, "2b1b35")):
                im[y + dy, x] = (*hx(col), 255)
            if im[y - 1, x + 1, 3]:
                im[y - 1, x + 1] = (*hx("fffbe8"), 255)
            t.append(doble(im))
        filas.append(np.hstack(t))
    return np.vstack(filas)


HOJAS = {f"fauna_{k}": (lambda k=k: hoja_fauna(k)) for k in FAUNA}
