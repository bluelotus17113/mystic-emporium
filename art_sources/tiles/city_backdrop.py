#!/usr/bin/env python3
"""Mystic Emporium :: telon de fondo — ciudad medieval de fantasia al anochecer.

UNA ilustracion, no un set de assets: un panorama en capas con perspectiva aerea
(cuanto mas lejos, mas claro y desaturado por la bruma) para ir detras de todas
las zonas y rellenar el vacio negro que rodea al emporio.

Tipologia MEDIEVAL, no skyline moderno:
  - casas estrechas y altas de entramado de madera, con vuelo (jetty) en los pisos
    altos y tejados a dos aguas enormes (el tejado pesa tanto como el muro),
  - ventanas pocas, pequenas e irregulares, con contraventanas,
  - los hitos altos son escasos: campanario, torre de mago torcida, catedral con
    roseton, y una muralla almenada con torreones al fondo.

SEAMLESS en horizontal: el ruido usa senos de frecuencia entera sobre el ancho y
todo se pinta con x % W, asi que el telon se repite sin costura.

Estilo: paleta arcana (violetas frios + ambar calido), nada de negro puro
(el tono mas oscuro es #2b1b35), dithering bayer en todos los degradados.
"""
import math
import os
import random

from PIL import Image

W, H = 2048, 1024
OUT = "/tmp/claude-1000/-home-vaknadesu/d2d9f5c4-561f-4cd0-9f4f-c484d8229340/scratchpad/audit"

BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
OUTLINE = (43, 27, 53)


def bayer(x, y):
    return BAYER4[y % 4][x % 4] / 16.0 - 0.5


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return (int(round(lerp(c1[0], c2[0], t))),
            int(round(lerp(c1[1], c2[1], t))),
            int(round(lerp(c1[2], c2[2], t))))


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def wave(x, freqs, seed):
    v = 0.0
    for i, (f, a) in enumerate(freqs):
        v += a * math.sin(2.0 * math.pi * f * x / W + seed * (i + 1) * 1.7)
    return v


# ------------------------------------------------------------------ paletas

SKY = [
    (0.00, (20, 16, 36)), (0.22, (32, 23, 52)), (0.42, (52, 33, 71)),
    (0.58, (84, 45, 84)), (0.70, (128, 62, 88)), (0.79, (178, 96, 84)),
    (0.88, (224, 142, 94)),
]
HORIZON_GLOW = (255, 186, 120)
MOON = (240, 236, 250)

WIN_WARM = [(255, 214, 132), (255, 184, 96), (236, 152, 76)]
WIN_ARCANE = [(190, 152, 255), (150, 105, 235)]
LANTERN = (255, 198, 120)


def sky_color(y):
    t = y / (H * 0.88)
    if t >= 1.0:
        return SKY[-1][1]
    for i in range(len(SKY) - 1):
        t0, c0 = SKY[i]
        t1, c1 = SKY[i + 1]
        if t0 <= t <= t1:
            return mix(c0, c1, (t - t0) / (t1 - t0))
    return SKY[-1][1]


def shade(col, t):
    """t<0 aclara hacia la luz de luna, t>0 hunde hacia la sombra."""
    return mix(col, (216, 202, 242), -t) if t < 0 else mix(col, (22, 15, 30), t)


# ------------------------------------------------------------------ lienzo

class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, H))
        self.px = self.img.load()

    def put(self, x, y, c):
        if 0 <= y < H:
            self.px[int(x) % W, int(y)] = c

    def get(self, x, y):
        return self.px[int(x) % W, clamp(int(y), 0, H - 1)]

    def blend(self, x, y, c, a):
        if 0 <= y < H:
            xx = int(x) % W
            self.px[xx, y] = mix(self.px[xx, y], c, a)


# ------------------------------------------------------------------ cielo


def draw_sky(cv):
    for y in range(H):
        base, nxt = sky_color(y), sky_color(y + 3)
        for x in range(W):
            cv.px[x, y] = mix(base, nxt, clamp(0.5 + bayer(x, y), 0.0, 1.0))


def draw_glow(cv, gx, gy, r, col, strength):
    for y in range(max(0, gy - r), min(H, gy + r)):
        for x in range(gx - r, gx + r):
            d = math.hypot(x - gx, (y - gy) * 1.15) / r
            if d >= 1.0:
                continue
            cv.blend(x, y, col, (1.0 - d) ** 2.2 * strength * (1.0 + bayer(x, y) * 0.25))


def draw_stars(cv, rng):
    for _ in range(560):
        x, y = rng.randrange(W), rng.randrange(0, int(H * 0.55))
        if rng.random() > 1.0 - (y / (H * 0.55)) ** 0.7:
            continue
        b = rng.random()
        c = (255, 250, 240) if b > 0.9 else ((214, 208, 235) if b > 0.55 else (166, 158, 198))
        cv.put(x, y, c)
        if b > 0.94:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.blend(x + dx, y + dy, c, 0.45)


def draw_moon(cv, mx, my, r):
    draw_glow(cv, mx, my, r * 7, (188, 168, 230), 0.42)
    draw_glow(cv, mx, my, r * 2, MOON, 0.28)
    for y in range(my - r - 1, my + r + 2):
        for x in range(mx - r - 1, mx + r + 2):
            d = math.hypot(x - mx, y - my)
            if d <= r:
                sh = (x - mx) * 0.4 + (y - my) * 0.5
                c = MOON if sh < -r * 0.15 else mix(MOON, (204, 196, 226), 0.6)
                if math.sin(x * 0.19 + y * 0.13) > 0.72:
                    c = mix(c, (194, 186, 220), 0.7)
                cv.put(x, y, c)


# ------------------------------------------------------------------ relieve


def draw_ridge(cv, base_y, amp, col, freqs, seed, haze):
    for x in range(W):
        top = int(base_y - amp - wave(x, freqs, seed))
        for y in range(top, min(H, base_y + amp + 40)):
            f = clamp((y - top) / 130.0, 0.0, 1.0)
            c = mix(col, sky_color(y), haze * (1.0 - f * 0.55))
            if y - top < 2:
                c = mix(c, (168, 148, 202), 0.26)     # cresta con luz de luna
            cv.put(x, y, c)


# ------------------------------------------------------------------ arquitectura


def fill(cv, x0, x1, y0, y1, col, haze, bevel=True):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        cc = mix(col, sky_color(y), haze)
        for x in range(int(x0), int(x1)):
            c = cc
            if bevel:
                u = (x - x0) / max(x1 - x0 - 1, 1)
                if u < 0.09:
                    c = shade(cc, -0.18)
                elif u > 0.90:
                    c = shade(cc, 0.22)
            cv.put(x, y, c)


def window(cv, x, y, w, h, rng, haze, arcane_p=0.10, lit_p=0.55):
    """Ventana pequena con contraventanas. Si esta apagada, hueco oscuro."""
    if rng.random() < lit_p:
        col = rng.choice(WIN_ARCANE) if rng.random() < arcane_p else rng.choice(WIN_WARM)
        col = mix(col, sky_color(y), haze * 0.5)
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                cv.put(xx, yy, col if yy < y + h - 1 else shade(col, 0.34))
        for dy in range(-1, h + 1):              # derrame de luz sobre el muro
            for dx in (-1, w):
                cv.blend(x + dx, y + dy, col, 0.30)
        if h >= 5:                                # peinazo del bastidor
            for xx in range(x, x + w):
                cv.put(xx, y + h // 2, shade(col, 0.30))
    else:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                cv.put(xx, yy, mix((26, 18, 36), sky_color(yy), haze * 0.6))


def gable_roof(cv, cx, half, height, y_base, roof, haze, ridge_light=True, flat_top=0):
    """Tejado simetrico con hiladas de teja. flat_top>0 -> tejado a cuatro aguas
    (limatesa horizontal) en vez de dos aguas; da variedad a la silueta."""
    y_top = y_base - height
    for y in range(int(y_top), int(y_base)):
        t = (y - y_top) / max(height, 1)
        hw = int(flat_top + (half - flat_top) * t)
        cc = mix(roof, sky_color(y), haze)
        for x in range(cx - hw, cx + hw + 1):
            u = (x - (cx - hw)) / max(2 * hw, 1)
            c = shade(cc, -0.20) if u < 0.44 else shade(cc, 0.18)
            if int(y - y_top) % 4 == 0:           # hiladas
                c = shade(c, 0.14)
            cv.put(x, y, c)
        if hw > 0:
            cv.put(cx - hw, y, shade(cc, -0.32))  # limatesa izquierda
            cv.put(cx + hw, y, shade(cc, 0.30))   # derecha
    if ridge_light:
        for x in range(cx - 1, cx + 2):
            cv.put(x, y_top, mix(shade(roof, -0.45), sky_color(y_top), haze))
    # alero que sobresale
    for x in range(cx - half - 2, cx + half + 3):
        cv.put(x, y_base, mix(shade(roof, 0.36), sky_color(y_base), haze))


def spire(cv, cx, half, height, y_base, roof, haze, banner_rng=None):
    y_top = y_base - height
    for y in range(int(y_top), int(y_base)):
        t = ((y - y_top) / max(height, 1)) ** 0.88
        hw = int(half * t)
        cc = mix(roof, sky_color(y), haze)
        for x in range(cx - hw, cx + hw + 1):
            u = (x - (cx - hw)) / max(2 * hw, 1)
            c = shade(cc, -0.24) if u < 0.22 else (shade(cc, -0.04) if u < 0.56 else shade(cc, 0.24))
            cv.put(x, y, c)
    if banner_rng is not None:
        for y in range(y_top - 14, y_top):
            cv.put(cx, y, mix(shade(roof, -0.5), sky_color(y), haze))
        n = banner_rng.randrange(5, 9)
        for i in range(n):
            yy = y_top - 13 + i
            for k in range(1, n - i + 2):
                cv.put(cx + k, yy, mix((198, 86, 96), sky_color(yy), haze * 0.7))


def half_timber(cv, x0, x1, y0, y1, beam, haze):
    """Entramado: montantes, carreras de forjado y una cruz de San Andres."""
    for x in range(int(x0) + 3, int(x1) - 2, 11):
        for y in range(int(y0), int(y1)):
            cv.put(x, y, mix(beam, sky_color(y), haze))
    storey = 26
    y = int(y0) + storey
    while y < y1 - 6:
        for x in range(int(x0), int(x1)):
            cv.put(x, y, mix(beam, sky_color(y), haze))
            cv.put(x, y + 1, mix(shade(beam, 0.25), sky_color(y), haze))
        # aspa entre dos montantes
        span = min(int(x1) - int(x0) - 6, storey - 6)
        for i in range(max(span, 0)):
            cv.put(x0 + 3 + i, y - 3 - i * (span and (storey - 8) / span or 0),
                   mix(beam, sky_color(y), haze))
        y += storey


def house(cv, x, w, base_y, wall, roof, beam, haze, rng, timber=True):
    """Casa medieval: planta baja estrecha, pisos en vuelo, tejado enorme."""
    # 2 a 5 alturas: la silueta debe subir y bajar, no ser un peine regular
    storeys = rng.choice([2, 2, 3, 3, 3, 4, 4, 5])
    wall_h = storeys * 26 + rng.randrange(2, 16)
    y0 = base_y - wall_h
    jetty = 3 if w > 34 else 2

    # planta baja (mas estrecha que los pisos altos)
    fill(cv, x + jetty, x + w - jetty, base_y - 26, base_y, shade(wall, 0.16), haze)
    # cuerpo superior en vuelo
    fill(cv, x, x + w, y0, base_y - 26, wall, haze)
    # viga de vuelo
    for xx in range(x, x + w):
        cv.put(xx, base_y - 26, mix(shade(beam, -0.10), sky_color(base_y - 26), haze))
        cv.put(xx, base_y - 25, mix(shade(beam, 0.30), sky_color(base_y - 25), haze))

    if timber:
        half_timber(cv, x, x + w, y0, base_y - 26, beam, haze)

    # ventanas: 1-2 por piso, colocadas de forma irregular
    for s in range(storeys):
        sy = y0 + 5 + s * 26
        if sy + 6 > base_y - 28:
            continue
        for slot in range(rng.randrange(1, 3)):
            wx = x + 4 + slot * (w // 2) + rng.randrange(0, max(1, w // 2 - 9))
            if wx + 5 < x + w - 3:
                window(cv, wx, sy, 5, 6, rng, haze)
    # puerta en la planta baja
    dx = x + w // 2 - 3
    fill(cv, dx, dx + 6, base_y - 15, base_y, shade(wall, 0.42), haze, bevel=False)
    if rng.random() < 0.5:
        draw_glow(cv, dx + 3, base_y - 8, 13, LANTERN, 0.30)

    # tejado (pesa tanto como el muro). Tres tipologias para que la fila de
    # cubiertas no lea como una sierra regular.
    kind = rng.random()
    if kind < 0.55:                                   # dos aguas normal
        rh = int(w * rng.uniform(0.46, 0.78))
        gable_roof(cv, x + w // 2, w // 2 + 3, rh, y0 + 1, roof, haze)
    elif kind < 0.80:                                 # cuatro aguas (limatesa plana)
        rh = int(w * rng.uniform(0.34, 0.52))
        gable_roof(cv, x + w // 2, w // 2 + 3, rh, y0 + 1, roof, haze,
                   flat_top=rng.randrange(4, max(5, w // 4)))
    else:                                             # dos aguas muy empinado
        rh = int(w * rng.uniform(0.95, 1.35))
        gable_roof(cv, x + w // 2, w // 2 + 2, rh, y0 + 1, roof, haze)
        # buhardilla asomando en el faldon
        if rng.random() < 0.5:
            dw = rng.randrange(6, 10)
            dcx = x + w // 2 + rng.choice([-1, 1]) * rng.randrange(6, max(7, w // 3))
            dy = y0 - rh // 3
            fill(cv, dcx - dw // 2, dcx + dw // 2, dy, dy + 12, roof, haze)
            gable_roof(cv, dcx, dw // 2 + 2, 9, dy + 1, roof, haze, ridge_light=False)
            window(cv, dcx - 2, dy + 3, 4, 5, rng, haze, lit_p=0.6)

    # chimenea de piedra
    if rng.random() < 0.6:
        chx = x + rng.choice([3, w - 8])
        chh = rng.randrange(14, 28)
        fill(cv, chx, chx + 6, y0 - rh // 2 - chh, y0 - rh // 2 + 6, shade(wall, 0.30), haze)
        for xx in range(chx - 1, chx + 7):       # remate
            cv.put(xx, y0 - rh // 2 - chh, mix(shade(wall, -0.10), sky_color(y0), haze))
        if rng.random() < 0.55:
            for i in range(rng.randrange(8, 22)):
                sx = chx + 3 + int(math.sin(i * 0.5) * 3) + i // 3
                sy = y0 - rh // 2 - chh - i * 2
                if sy > 0:
                    cv.blend(sx, sy, (176, 156, 196), 0.22)


def tower(cv, x, w, base_y, wall, roof, haze, rng, crooked=False):
    """Campanario o torre de mago: estrecha, alta, con chapitel y estandarte."""
    th = rng.randrange(150, 260)
    y0 = base_y - th
    lean = rng.choice([-1, 1]) if crooked else 0
    seg = 26
    y = base_y
    k = 0
    while y > y0:
        off = lean * k
        hh = min(seg, y - y0)
        fill(cv, x + off, x + w + off, y - hh, y, wall, haze)
        # cornisa de cada cuerpo
        for xx in range(x + off - 1, x + w + off + 1):
            cv.put(xx, y - hh, mix(shade(wall, -0.22), sky_color(y - hh), haze))
        if k % 2 == 0 and hh > 12:
            window(cv, x + off + w // 2 - 2, y - hh + 7, 5, 8, rng, haze,
                   arcane_p=0.45, lit_p=0.72)
        y -= hh
        k += 1
    off = lean * k
    spire(cv, x + w // 2 + off, w // 2 + 4, int(w * rng.uniform(2.0, 3.0)), y0 + 3,
          roof, haze, banner_rng=rng if rng.random() < 0.3 else None)


def cathedral(cv, x, w, base_y, wall, roof, haze, rng):
    """Hito principal: nave con roseton y dos agujas."""
    nave_h = rng.randrange(120, 170)
    y0 = base_y - nave_h
    fill(cv, x, x + w, y0, base_y, wall, haze)
    gable_roof(cv, x + w // 2, w // 2 + 2, int(w * 0.55), y0 + 1, roof, haze)

    # roseton
    cx, cy, r = x + w // 2, y0 + 34, 13
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = math.hypot(xx - cx, yy - cy)
            if d <= r:
                if d > r - 2:
                    c = shade(wall, -0.30)
                else:
                    c = mix((236, 176, 110) if (int(d) + int(math.atan2(yy - cy, xx - cx) * 3)) % 2
                            else (188, 150, 250), sky_color(yy), haze * 0.5)
                cv.put(xx, yy, mix(c, sky_color(yy), haze))
    # ventanas ojivales de la nave
    for i in range(3):
        wx = x + 10 + i * ((w - 20) // 3)
        window(cv, wx, y0 + 66, 6, 16, rng, haze, arcane_p=0.30, lit_p=0.8)
    # agujas gemelas
    for sx in (x + 7, x + w - 15):
        fill(cv, sx, sx + 9, y0 - 60, base_y, wall, haze)
        spire(cv, sx + 4, 7, 46, y0 - 58, roof, haze,
              banner_rng=rng if rng.random() < 0.35 else None)


def city_wall(cv, base_y, wall, haze, rng):
    """Muralla almenada con torreones: cierra la capa lejana."""
    h = 46
    fill(cv, 0, W, base_y - h, base_y, wall, haze, bevel=False)
    for x in range(0, W, 12):                    # almenas
        fill(cv, x, x + 7, base_y - h - 7, base_y - h + 1, wall, haze, bevel=False)
    for x in range(0, W, 210):                   # torreones
        tw = 34
        fill(cv, x, x + tw, base_y - h - 40, base_y, shade(wall, 0.10), haze)
        for bx in range(x, x + tw, 10):
            fill(cv, bx, bx + 6, base_y - h - 48, base_y - h - 38, shade(wall, 0.10), haze, bevel=False)
        window(cv, x + tw // 2 - 2, base_y - h - 24, 4, 7, rng, haze, lit_p=0.6)


# ------------------------------------------------------------------ capas


def draw_town(cv, rng, base_y, wall, roof, beam, haze,
              wmin, wmax, tower_p, cathedral_p, timber=True):
    # suelo macizo de la capa: sin esto asoma el cielo naranja entre franjas
    fill(cv, 0, W, base_y, H, shade(wall, 0.42), haze * 0.5, bevel=False)

    x = rng.randrange(-50, 10)
    while x < W + 70:
        r = rng.random()
        # las manzanas se escalonan: cada casa apoya a distinta cota
        step = rng.randrange(-9, 10)
        by = base_y + step
        if r < cathedral_p:
            w = rng.randrange(78, 116)
            cathedral(cv, x, w, by, wall, roof, haze, rng)
        elif r < cathedral_p + tower_p:
            w = rng.randrange(20, 30)
            tower(cv, x, w, by, wall, roof, haze, rng, crooked=rng.random() < 0.35)
        else:
            w = rng.randrange(wmin, wmax)
            house(cv, x, w, by, wall, roof, beam, haze, rng, timber=timber)
        x += w + rng.randrange(-4, 5)             # casas pegadas, como en un burgo


def draw_lanterns(cv, rng, base_y, count):
    for _ in range(count):
        x, y = rng.randrange(W), base_y - rng.randrange(6, 70)
        draw_glow(cv, x, y, 15, LANTERN, 0.32)
        cv.put(x, y, (255, 236, 176))
        cv.put(x, y + 1, LANTERN)
        for k in range(1, rng.randrange(4, 12)):
            cv.blend(x, y - k, (128, 106, 158), 0.55)


def draw_fog(cv, y0, y1, col, strength):
    for y in range(max(0, y0), min(H, y1)):
        t = 1.0 - abs((y - (y0 + y1) / 2) / max((y1 - y0) / 2, 1))
        a = strength * (t ** 1.4)
        for x in range(W):
            cv.blend(x, y, col, clamp(a * (1.0 + bayer(x, y) * 0.5)
                                      + wave(x, [(3, 0.05), (7, 0.03)], 1.3), 0, 1))


def draw_vignette(cv):
    """El emporio se dibuja encima: el telon se hunde en los bordes para no competir."""
    cy = H * 0.60
    for y in range(H):
        dy = abs(y - cy) / (H * 0.60)
        v = clamp((dy - 0.42) / 0.58, 0.0, 1.0) ** 1.5 * 0.42
        if v <= 0.004:
            continue
        for x in range(W):
            cv.blend(x, y, OUTLINE, v * (1.0 + bayer(x, y) * 0.3))


# ------------------------------------------------------------------ main


def main():
    rng = random.Random(20260724)
    cv = Canvas()

    draw_sky(cv)
    draw_stars(cv, rng)
    draw_moon(cv, 1520, 158, 34)
    draw_glow(cv, 420, 700, 430, HORIZON_GLOW, 0.30)

    # capa 1 — cordillera lejanisima
    draw_ridge(cv, 690, 120, (72, 56, 100), [(2, 30), (5, 15), (11, 8)], 0.4, haze=0.44)
    # capa 2 — cerros + muralla + ciudadela (mucha bruma)
    draw_ridge(cv, 748, 78, (62, 48, 90), [(3, 24), (7, 12), (13, 6)], 2.1, haze=0.30)
    draw_town(cv, rng, 756, (80, 64, 110), (72, 56, 98), (60, 46, 84), 0.42,
              wmin=26, wmax=44, tower_p=0.09, cathedral_p=0.04, timber=False)
    city_wall(cv, 772, (72, 57, 100), 0.40, rng)
    draw_fog(cv, 700, 800, (152, 124, 168), 0.46)

    # capa 3 — ciudad media
    draw_town(cv, rng, 884, (52, 38, 74), (46, 32, 64), (36, 25, 52), 0.16,
              wmin=36, wmax=68, tower_p=0.06, cathedral_p=0.03)
    draw_fog(cv, 832, 906, (116, 92, 138), 0.26)

    # capa 4 — el burgo pegado al emporio: casi silueta, con los vanos encendidos
    # haciendo todo el trabajo. Es lo que da profundidad frente a las capas claras.
    draw_town(cv, rng, H + 52, (32, 21, 46), (26, 17, 38), (20, 13, 30), 0.0,
              wmin=58, wmax=104, tower_p=0.04, cathedral_p=0.015)
    draw_lanterns(cv, rng, 1004, 22)
    draw_fog(cv, 962, H, (58, 40, 76), 0.14)

    draw_vignette(cv)

    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "new_city_backdrop.png")
    cv.img.save(dst)
    print("ok", dst, cv.img.size)


if __name__ == "__main__":
    main()
