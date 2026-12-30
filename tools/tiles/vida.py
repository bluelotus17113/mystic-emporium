"""Lo que se mueve en la villa y en las paredes: tiras de fotogramas en horizontal.

Todo a tamaño de píxel de arte (villa_viva.gd lo dobla, como la villa).
"""
import numpy as np
from PIL import Image

from generar import RAIZ, azar, hx
from ciudad import CONTORNO, LUZ, MAGIA, VIGA, Pieza

PERS = RAIZ / "godot/art/sprites/characters"


def tira(fotos):
    return np.hstack([np.dstack([p.c, p.a * 255]).astype(np.uint8) for p in fotos])


def llama(f):
    p = Pieza(9, 11)
    s, h = (0, .7, 0, -.7)[f], (0, 1, 0, -1)[f]
    d = np.abs(p.x + .5 - 4.5 - s * (9 - p.y) / 5)
    p.pon((p.y > 2 - h) & (p.y < 10) & (d < np.minimum((p.y - 1.5 + h) * .55, 2.4)), LUZ[1])
    p.pon((p.y > 5 - h) & (p.y < 10) & (d < np.minimum((p.y - 4 + h) * .5, 1.4)), LUZ[3])
    p.pon((p.y == 9) & (d < 1), LUZ[0])
    return p


def humo(f):
    """Tres bocanadas en cadena: cada una sube, engorda y se deshace."""
    p = Pieza(26, 44)
    for i in range(3):
        t = (f / 8 + i) / 3
        cx, cy, r = 9 + 10 * t ** 1.5 + 1.5 * np.sin(t * 9), 41 - 36 * t, 1.6 + 4.2 * t
        d = np.hypot(p.x + .5 - cx, (p.y + .5 - cy) * 1.15)
        ralo = azar(p.x, p.y, i + 3) > (t - .55) * 2.3
        p.pon((d < r) & ralo, hx("c0bacb")[0]); p.pon((np.hypot(p.x + .5 - cx + 1, p.y + .5 - cy + 1) < r * .62) & ralo, hx("ecebf0")[0])
    return p


def paloma(f):
    """0 quieta, 1 picotea, 2 da un paso, 3-5 vuela. Mira a la derecha."""
    p = Pieza(16, 14)
    g, pata = "656e97 8f95b8 c6c9da", hx("d27d2c")[0]
    if f < 3:
        cab = (10.5, 5 if f != 1 else 9.5)
        for x in (7, 9 + (f == 2)):
            p.pon(p.caja(x, 11, x + 1, 13), pata)
        p.rampa(p.oval(7.5, 8.6, 4.2, 2.8), 1 + (p.y < 8) - (p.y > 9), g)
        p.pon(p.caja(2, 8, 5, 10), hx("404973")[0])
        p.rampa(p.oval(*cab, 2, 2), 1 + (p.y < cab[1] - .5), g)
        p.pon(p.caja(12, int(cab[1]), 14, int(cab[1]) + 1), hx("f0c060")[0]); p.pon(p.caja(11, int(cab[1]) - 1, 12, int(cab[1])), CONTORNO)
        p.pon(p.oval(9.6, 7.4, 1.2, 1) & (p.y > cab[1]), hx("4fa4b8")[0])
    else:
        p.rampa(p.oval(8, 8, 4.2, 2), 1, g); p.rampa(p.oval(11.6, 6.8, 1.8, 1.8), 2, g)
        p.pon(p.caja(13, 7, 15, 8), hx("f0c060")[0]); p.pon(p.caja(2, 8, 5, 9), hx("404973")[0])
        k = (-1, 0, 1)[f - 3]
        d = np.abs(p.x + .5 - 7.5)
        ala = (d < 2.6) & ((p.y >= 2) & (p.y < 8) if k < 0 else (p.y >= 7) & (p.y < 9) if k == 0 else (p.y >= 8) & (p.y < 13))
        p.rampa(ala, 2 - (np.abs(p.y - 8) > 3), g)
    return p.cierra()


def charla(f):
    p = Pieza(17, 14)
    m = p.oval(8.5, 5.5, 7, 4.6) | (p.x >= 6) & (p.x < 9) & (p.y > 8) & (p.y < 13 - (p.x - 6)); p.pon(m, hx("f5ffe8")[0]); p.cierra()
    if f < 3:
        for i in range(f + 1):
            p.pon(p.caja(4 + i * 4, 5, 6 + i * 4, 7), hx("656e97")[0])
    else:
        for y, a, b in ((3, 6, 8), (3, 9, 11), (4, 5, 12), (5, 5, 12), (6, 6, 11), (7, 7, 10), (8, 8, 9)):
            p.pon(p.caja(a, y, b, y + 1), hx("df5235")[0])
    return p


def fuente(f):
    """Gotas de los dos chorros y ondas del vaso; encaja sobre ciudad.fuente()."""
    p = Pieza(76, 66)
    for k in (-1, 1):
        for i in range(4):
            t = (i + f / 6) / 4
            x, y = 38 + k * (11 + 9 * t), 22 - 5 * np.sin(t * np.pi) + 19 * t ** 2
            p.pon(p.caja(int(x), int(y), int(x) + 2, int(y) + 2), MAGIA[3 if i % 2 else 2])
        r = 1 + f * 1.1
        d = np.hypot((p.x + .5 - 38 - k * 20), (p.y + .5 - 43) * 2.2)
        p.pon((np.abs(d - r) < .7) & (np.hypot((p.x + .5 - 38) / 30, (p.y + .5 - 42) / 10.5) < 1), MAGIA[3 if f < 3 else 2])
    if f % 3 == 0:
        p.pon(p.caja(36, 4, 37, 6), MAGIA[3])
    return p


def escoba(f, quien):
    """Quien sea (o nadie), sentado en una escoba. Mira a la izquierda."""
    p = Pieza(52, 40)
    y = 31
    p.rampa(p.caja(3, y, 38, y + 2), 2 - (p.y > y), VIGA)
    d = np.abs(p.y + .5 - y - 1); u = p.x - 36
    m = (u >= 0) & (u < 13) & (d < 2 + u * .32 + (u + f * 2) % 4 * .3)
    p.rampa(m, 1 + (azar(p.y, f, 3) > .5) + (p.y < y), "ab5130 d27d2c ee9e57 f0c060"); p.pon(p.caja(36, y - 2, 38, y + 4), hx("a02b63")[0])
    p.cierra()
    if quien is None:                                             # la monta quien sea, en el juego
        return p
    s = np.array(Image.open(PERS / f"{quien}_sit.png").convert("RGBA"))[::2, 128::2][:32, :32]
    ys = np.where(s[..., 3] > 0)[0].max()
    capa = Pieza(52, 40); y0 = y + 3 - ys
    capa.c[y0:y0 + 32 - max(0, y0 - 8), 8:40] = s[:40 - y0, :, :3]; capa.a[y0:y0 + 32 - max(0, y0 - 8), 8:40] = s[:40 - y0, :, 3] > 0
    p.pon(capa.a, capa.c)
    return p


def portal(f):
    """Un óvalo de luz de pie en la acera, con los brazos de la espiral girando."""
    p = Pieza(34, 46)
    u, v = (p.x + .5 - 17) / 13, (p.y + .5 - 23) / 20
    r, a = np.hypot(u, v), np.arctan2(v, u)
    giro = np.sin(3 * a + 7 * r - f * np.pi / 3)                   # 6 fotogramas = una vuelta de brazo
    r += .035 * np.sin(5 * a + f * np.pi / 3)                     # el borde ondea
    p.rampa(r < 1, np.where(r > .84, 3.4 - (r > .94), np.where(r < .22, 4, 1 + 1.3 * giro - .5 * (r > .6))), "3a1a5c 6a3aa8 a06ae0 d8b4ff fff4ff")
    p.cierra()
    for i in range(5):                                            # motas que se escapan
        t = (f / 6 + i * .37) % 1
        x, y = 17 + (13 + 3 * t) * np.cos(i * 2.4 + t), 23 + (18 + 3 * t) * np.sin(i * 2.4 + t)
        p.pon(p.caja(int(x), int(y), int(x) + 1 + (t < .5), int(y) + 1 + (t < .5)), hx("d8b4ff")[0])
    return p


def todas():
    return {"villa_llama": tira([llama(f) for f in range(4)]), "villa_humo": tira([humo(f) for f in range(8)]),
            "villa_paloma": tira([paloma(f) for f in range(6)]), "villa_charla": tira([charla(f) for f in range(4)]),
            "villa_fuente": tira([fuente(f) for f in range(6)]),
            "villa_escoba_a": tira([escoba(f, "npc_mago_iniciado") for f in range(2)]),
            "villa_escoba_b": tira([escoba(f, "npc_archimago") for f in range(2)]),
            "villa_escoba": tira([escoba(f, None) for f in range(2)]),
            "villa_portal": tira([portal(f) for f in range(6)])}
