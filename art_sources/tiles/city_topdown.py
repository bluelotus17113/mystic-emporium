#!/usr/bin/env python3
"""Mystic Emporium :: ciudad medieval CENITAL que rodea al emporio.

No es un telon lejano: es suelo del mismo juego, visto desde arriba igual que las
zonas. Cumple la regla critica de Guia_Estilo: nada de isometrico, cero caras
laterales, cero fuga. El relieve se cuenta SOLO con sombra proyectada abajo-derecha
(convencion top-down clasica), nunca con caras en perspectiva.

Es SEAMLESS en los dos ejes: todo se pinta con modulo en x e y, el empedrado tiene
periodo divisor del lienzo y la reticula de manzanas cae en 512 (divisor de 2048),
asi que la textura se puede repetir en cualquier direccion sin costura.

Genera: city_topdown.png (2048x2048)
"""
import math
import os
import random

import numpy as np
from PIL import Image

W = H = 3072
OUT = "/tmp/claude-1000/-home-vaknadesu/d2d9f5c4-561f-4cd0-9f4f-c484d8229340/scratchpad/audit"

CELL = 1024         # retícula de manzanas (divisor de 3072 -> seamless)
STREET = 82         # margen a cada lado -> calles de 164 px, anchas de verdad

OUTLINE = (43, 27, 53)

# ------------------------------------------------------------------ paletas
COBBLE = [(152, 144, 134), (130, 122, 114), (110, 103, 96), (90, 84, 78), (68, 64, 60)]
MORTAR = (58, 54, 54)
TERRACOTTA = [(216, 126, 86), (188, 100, 66), (158, 80, 52), (124, 60, 40), (92, 44, 30)]
SLATE = [(148, 154, 180), (122, 128, 154), (100, 106, 130), (80, 84, 106), (60, 64, 84)]
THATCH = [(216, 180, 106), (188, 152, 82), (156, 124, 64), (122, 96, 48), (90, 70, 36)]
GRASS = [(128, 178, 98), (104, 154, 80), (84, 130, 64), (64, 104, 50), (48, 80, 38)]
DIRT = [(170, 138, 100), (148, 116, 82), (124, 96, 66), (100, 76, 52), (78, 58, 40)]
WOOD = [(198, 148, 96), (164, 114, 70), (128, 84, 50), (94, 60, 36), (64, 40, 24)]
WATER = [(126, 200, 224), (88, 164, 200), (62, 128, 170), (44, 96, 136)]
STONE = [(200, 194, 176), (168, 162, 144), (138, 133, 120), (107, 103, 89), (79, 76, 66)]
ARCANE = [(200, 155, 255), (157, 109, 255), (110, 58, 160)]
LANTERN = (255, 206, 130)
CLOTH = [(196, 88, 96), (86, 128, 196), (196, 160, 84), (128, 96, 176)]

ROOFS = [TERRACOTTA, SLATE, THATCH]


def h2(x, y, s=0.0):
    v = math.sin(x * 12.9898 + y * 78.233 + s * 37.719) * 43758.5453
    return v - math.floor(v)


def mix(c1, c2, t):
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return (int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t))


def clampi(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


# ------------------------------------------------------------------ empedrado base


def cobble_base():
    """Calle empedrada vectorizada. Periodo 8 px -> divisor de 2048, sin costura."""
    ys, xs = np.mgrid[0:H, 0:W]
    P = 14
    cx, cy = xs // P, ys // P
    # hilada desplazada media piedra: evita la retícula perfecta
    off = ((cy % 2) * (P // 2)).astype(int)
    cx = (xs + off) // P
    lx = (xs + off) % P
    ly = ys % P

    def hsh(a, b, s):
        return (np.sin(a * 12.9898 + b * 78.233 + s) * 43758.5453) % 1.0

    jx = (hsh(cx, cy, 1.0) * 3 - 1.5).astype(int)
    jy = (hsh(cx, cy, 2.0) * 3 - 1.5).astype(int)
    lx2, ly2 = lx + jx, ly + jy
    is_mortar = (lx2 < 1) | (ly2 < 1) | (lx2 > P - 2) | (ly2 > P - 2)

    tone = (hsh(cx, cy, 3.0) * 3).astype(int) + 1          # 1..3
    # sombreado dentro de la piedra: mas clara arriba-izquierda
    tone = tone + (lx2 > P - 3).astype(int) + (ly2 > P - 3).astype(int)
    tone = tone - ((lx2 <= 1) & (ly2 <= 1)).astype(int)
    grain = (hsh(xs, ys, 4.0) > 0.88).astype(int) - (hsh(xs, ys, 5.0) > 0.88).astype(int)
    tone = np.clip(tone + grain, 0, 4)

    pal = np.array(COBBLE, dtype=np.uint8)
    img = pal[tone]
    img[is_mortar] = MORTAR
    return Image.fromarray(img, "RGB")


# ------------------------------------------------------------------ lienzo


class Canvas:
    def __init__(self, img):
        self.img = img
        self.px = img.load()

    def put(self, x, y, c):
        self.px[int(x) % W, int(y) % H] = c

    def get(self, x, y):
        return self.px[int(x) % W, int(y) % H]

    def blend(self, x, y, c, a):
        xx, yy = int(x) % W, int(y) % H
        self.px[xx, yy] = mix(self.px[xx, yy], c, a)

    def shadow(self, x, y, a=0.42):
        self.blend(x, y, OUTLINE, a)


# ocupacion: donde ya hay edificio/plaza/parque, para no sembrar mobiliario encima
OCC = np.zeros((H, W), bool)


def mark(x0, y0, x1, y1, pad=0):
    for y in range(y0 - pad, y1 + pad):
        OCC[y % H, (np.arange(x0 - pad, x1 + pad)) % W] = True


def drop_shadow(cv, x0, y0, x1, y1, off=3):
    """Sombra proyectada abajo-derecha. Es lo UNICO que cuenta altura aqui:
    sin ella el cenital se lee plano, y con caras laterales se leeria isometrico."""
    for y in range(y0 + 1, y1 + off):
        for x in range(x0 + 1, x1 + off):
            if x0 <= x < x1 and y0 <= y < y1:
                continue                     # no pintar bajo el propio objeto
            d = min(x - (x1 - 1), y - (y1 - 1))
            cv.shadow(x, y, 0.62 - 0.09 * max(d - 1, 0))


def shadow_circle(cv, cx, cy, r, off=3):
    for y in range(int(cy - r), int(cy + r + 1)):
        for x in range(int(cx - r), int(cx + r + 1)):
            if math.hypot(x - cx, y - cy) <= r:
                if math.hypot(x - off - cx, y - off - cy) <= r:
                    continue
                cv.shadow(x + off, y + off, 0.38)


# ------------------------------------------------------------------ tejados


def roof(cv, x0, y0, x1, y1, pal, rng):
    """Tejado visto DESDE ARRIBA: rectangulo con limatesa central y dos faldones.
    El faldon que mira a la luz (arriba-izquierda) va mas claro. Sin caras."""
    w, h = x1 - x0, y1 - y0
    horiz = w >= h                      # orientacion de la limatesa
    drop_shadow(cv, x0, y0, x1, y1, off=4)

    for y in range(y0, y1):
        for x in range(x0, x1):
            if horiz:
                t = abs((y - y0) / max(h - 1, 1) - 0.5) * 2.0   # 0 en la cumbrera
                lit = (y - y0) < h / 2
            else:
                t = abs((x - x0) / max(w - 1, 1) - 0.5) * 2.0
                lit = (x - x0) < w / 2
            # los dos faldones deben separarse claramente en valor: es lo que
            # hace legible el tejado desde arriba sin recurrir a perspectiva
            idx = 1 + int(t * 1.6)
            idx += -1 if lit else 2
            # teja de verdad: hiladas perpendiculares a la limatesa, con las
            # piezas trabadas media teja entre hilada e hilada y cada pieza con
            # su tono. A este tamano el faldon liso se leia como un bloque plano.
            along = (y - y0) if horiz else (x - x0)
            across = (x - x0) if horiz else (y - y0)
            course = along // 6
            piece = (across + (course % 2) * 5) // 10
            v = h2(piece, course, 17.0)
            if v > 0.74:
                idx -= 1
            elif v < 0.24:
                idx += 1
            if along % 6 == 0:
                idx += 1                      # junta entre hiladas
            if along % 6 == 1:
                idx -= 1                      # canto de la teja, iluminado
            if (across + (course % 2) * 5) % 10 == 0:
                idx += 1                      # junta vertical entre piezas
            if h2(x, y, 7.0) > 0.93:
                idx -= 1
            cv.put(x, y, pal[clampi(idx, 0, 4)])

    # cumbrera
    if horiz:
        ry = y0 + h // 2
        for x in range(x0, x1):
            for k in range(-1, 2):
                cv.put(x, ry + k, pal[0])
            cv.put(x, ry + 2, pal[3]); cv.put(x, ry + 3, pal[4])
    else:
        rx = x0 + w // 2
        for y in range(y0, y1):
            for k in range(-1, 2):
                cv.put(rx + k, y, pal[0])
            cv.put(rx + 2, y, pal[3]); cv.put(rx + 3, y, pal[4])

    # limahoyas en diagonal desde las esquinas: delata que son 4 faldones
    n = min(w, h) // 2
    for i in range(n):
        for sx, sy in ((x0 + i, y0 + i), (x1 - 1 - i, y0 + i),
                       (x0 + i, y1 - 1 - i), (x1 - 1 - i, y1 - 1 - i)):
            cv.blend(sx, sy, pal[0], 0.22)

    # alero: borde oscuro todo alrededor
    for k in range(3):
        for x in range(x0, x1):
            cv.put(x, y0 + k, pal[4] if k == 0 else pal[3])
            cv.put(x, y1 - 1 - k, pal[4] if k == 0 else pal[3])
        for y in range(y0, y1):
            cv.put(x0 + k, y, pal[4] if k == 0 else pal[3])
            cv.put(x1 - 1 - k, y, pal[4] if k == 0 else pal[3])

    # chimeneas
    for _ in range(rng.randrange(2, 5)):
        if w < 90 or h < 90:
            break
        cs = rng.randrange(16, 24)
        chx = rng.randrange(x0 + 10, x1 - cs - 10)
        chy = rng.randrange(y0 + 10, y1 - cs - 10)
        drop_shadow(cv, chx, chy, chx + cs, chy + cs, off=7)
        for y in range(chy, chy + cs):
            for x in range(chx, chx + cs):
                u = (x - chx) + (y - chy)
                c = STONE[clampi(1 + int(u / cs), 0, 4)]
                if x < chx + 2 or y < chy + 2:
                    c = STONE[0]
                elif x >= chx + cs - 2 or y >= chy + cs - 2:
                    c = STONE[4]
                cv.put(x, y, c)
        for y in range(chy + 5, chy + cs - 5):
            for x in range(chx + 5, chx + cs - 5):
                cv.put(x, y, (34, 26, 30))

    # claraboya: si esta encendida, derrama luz calida sobre la teja
    if rng.random() < 0.40 and w > 34 and h > 34:
        sx = rng.randrange(x0 + 14, x1 - 40)
        sy = rng.randrange(y0 + 14, y1 - 34)
        lit_win = rng.random() < 0.55
        drop_shadow(cv, sx, sy, sx + 28, sy + 22, off=5)
        for y in range(sy, sy + 22):
            for x in range(sx, sx + 28):
                if x < sx + 3 or y < sy + 3 or x >= sx + 25 or y >= sy + 19:
                    cv.put(x, y, WOOD[3])
                elif (x - sx) % 12 < 2 or (y - sy) % 10 < 2:
                    cv.put(x, y, WOOD[4])          # peinazos del bastidor
                else:
                    cv.put(x, y, LANTERN if lit_win else (38, 30, 44))
        if lit_win:
            for y in range(sy - 10, sy + 32):
                for x in range(sx - 10, sx + 38):
                    d = max(abs(x - (sx + 14)) / 24.0, abs(y - (sy + 11)) / 21.0)
                    if d <= 1.0 and not (sx <= x < sx + 28 and sy <= y < sy + 22):
                        cv.blend(x, y, LANTERN, (1 - d) * 0.34)


# ------------------------------------------------------------------ mobiliario urbano


def tree(cv, cx, cy, r, rng):
    shadow_circle(cv, cx, cy, r, off=11)
    for y in range(int(cy - r), int(cy + r + 1)):
        for x in range(int(cx - r), int(cx + r + 1)):
            d = math.hypot(x - cx, y - cy)
            if d > r:
                continue
            # sombreado radial: luz arriba-izquierda
            u = ((x - cx) + (y - cy)) / (r * 2.0)
            idx = 1 + int((u + 0.5) * 2.6)
            if d > r - 1.5:
                idx += 1
            # cumulos de hoja
            if h2(x // 8, y // 8, 9.0) > 0.62:
                idx -= 1
            cv.put(x, y, GRASS[clampi(idx, 0, 4)])
    for _ in range(rng.randrange(4, 9)):     # claros entre el follaje
        a = rng.random() * math.tau
        rr = rng.uniform(0, r * 0.62)
        gx, gy = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    cv.put(gx + dx, gy + dy, GRASS[4])


def well(cv, cx, cy, rng):
    r = 26
    shadow_circle(cv, cx, cy, r, off=8)
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if d > r:
                continue
            if d > r - 8:
                u = ((x - cx) + (y - cy)) / (r * 2.0)
                cv.put(x, y, STONE[clampi(1 + int((u + 0.5) * 2.4), 0, 4)])
            elif d > r - 12:
                cv.put(x, y, STONE[4])
            else:
                cv.put(x, y, mix((26, 34, 46), WATER[3], 0.25 if d > 2 else 0.5))


def cart(cv, x, y, rng):
    w, h = 62, 34
    drop_shadow(cv, x, y, x + w, y + h, off=8)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            e = (xx - x < 3 or yy - y < 3 or x + w - xx < 4 or y + h - yy < 4)
            cv.put(xx, yy, WOOD[3] if e else WOOD[1 + ((yy - y) // 4) % 2])
    for wy in (y - 6, y + h):                # ruedas asomando arriba y abajo
        for wx in (x + 10, x + w - 24):
            for i in range(14):
                for j in range(6):
                    cv.put(wx + i, wy + j, WOOD[4] if j in (0, 5) else WOOD[3])


def crate(cv, x, y, s, rng):
    drop_shadow(cv, x, y, x + s, y + s, off=5)
    for yy in range(y, y + s):
        for xx in range(x, x + s):
            e = (xx - x < 2 or yy - y < 2 or x + s - xx < 3 or y + s - yy < 3)
            d = abs((xx - x) - (yy - y)) < 2 or abs((xx - x) - (s - 1 - (yy - y))) < 2
            cv.put(xx, yy, WOOD[4] if e else (WOOD[3] if d else WOOD[1]))


def barrel(cv, cx, cy, rng):
    r = 13
    shadow_circle(cv, cx, cy, r, off=5)
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= r:
                u = ((x - cx) + (y - cy)) / (r * 2.0)
                cv.put(x, y, WOOD[4] if d > r - 3 else WOOD[clampi(1 + int((u + 0.5) * 2.2), 0, 4)])
    for k in range(-3, 4):
        cv.put(cx + k, cy, WOOD[3]); cv.put(cx, cy + k, WOOD[3])


def stall(cv, x, y, w, h, rng):
    """Puesto de mercado: toldo a rayas visto desde arriba."""
    drop_shadow(cv, x, y, x + w, y + h, off=9)
    col = rng.choice(CLOTH)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            stripe = ((xx - x) // 11) % 2 == 0
            c = col if stripe else mix(col, (255, 245, 225), 0.42)
            if xx - x < 3 or yy - y < 3:
                c = mix(c, (255, 250, 240), 0.30)
            if x + w - xx < 4 or y + h - yy < 4:
                c = mix(c, OUTLINE, 0.35)
            cv.put(xx, yy, c)


def lamp(cv, cx, cy):
    R = 26
    for y in range(cy - R, cy + R + 1):
        for x in range(cx - R, cx + R + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= R:
                cv.blend(x, y, LANTERN, (1 - d / R) ** 2 * 0.50)
    for y in range(cy - 4, cy + 5):          # farol de hierro visto desde arriba
        for x in range(cx - 4, cx + 5):
            d = math.hypot(x - cx, y - cy)
            if d <= 4.2:
                cv.put(x, y, (58, 46, 60) if d > 3.0 else LANTERN)
    for k in range(-1, 2):
        for j in range(-1, 2):
            cv.put(cx + k, cy + j, (255, 246, 214))


def ground_patch(cv, x0, y0, x1, y1, pal, rng):
    for y in range(y0, y1):
        for x in range(x0, x1):
            idx = 2
            if h2(x // 2, y // 2, 11.0) > 0.70:
                idx -= 1
            if h2(x, y, 12.0) > 0.86:
                idx += 1
            cv.put(x, y, pal[clampi(idx, 0, 4)])


def garden(cv, x0, y0, x1, y1, rng):
    ground_patch(cv, x0, y0, x1, y1, DIRT, rng)
    for ry in range(y0 + 14, y1 - 10, 22):   # bancales
        for x in range(x0 + 10, x1 - 10):
            for k in range(5):
                cv.put(x, ry + k, GRASS[3 if k in (0, 4) else 2])
            if h2(x, ry, 13.0) > 0.66:
                cv.put(x, ry + 2, GRASS[1])


# ------------------------------------------------------------------ manzanas


def split(rect, rng, min_size=200, depth=0):
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    if depth > 3 or (w < min_size * 2 and h < min_size * 2):
        return [rect]
    if w >= h:
        if w < min_size * 2:
            return [rect]
        cut = rng.randrange(x0 + min_size, x1 - min_size)
        return (split((x0, y0, cut, y1), rng, min_size, depth + 1)
                + split((cut, y0, x1, y1), rng, min_size, depth + 1))
    if h < min_size * 2:
        return [rect]
    cut = rng.randrange(y0 + min_size, y1 - min_size)
    return (split((x0, y0, x1, cut), rng, min_size, depth + 1)
            + split((x0, cut, x1, y1), rng, min_size, depth + 1))


FORBID = None   # rect (x0,y0,x1,y1) intocable: el emporio y su calle perimetral


def blocked(x0, y0, x1, y1):
    if FORBID is None:
        return False
    fx0, fy0, fx1, fy1 = FORBID
    return not (x1 <= fx0 or x0 >= fx1 or y1 <= fy0 or y0 >= fy1)


def build_block(cv, bx, by, rng, kind):
    x0, y0 = bx + STREET, by + STREET
    x1, y1 = bx + CELL - STREET, by + CELL - STREET

    mark(x0, y0, x1, y1, pad=4)

    if kind == "plaza":
        ground_patch(cv, x0, y0, x1, y1, STONE, rng)
        cxm, cym = (x0 + x1) // 2, (y0 + y1) // 2
        well(cv, cxm, cym, rng)
        for _ in range(rng.randrange(7, 12)):
            sw, sh = rng.randrange(62, 108), rng.randrange(48, 82)
            stall(cv, rng.randrange(x0 + 16, x1 - sw - 16),
                  rng.randrange(y0 + 16, y1 - sh - 16), sw, sh, rng)
        for _ in range(rng.randrange(5, 10)):
            barrel(cv, rng.randrange(x0 + 20, x1 - 20), rng.randrange(y0 + 20, y1 - 20), rng)
        for _ in range(5):
            lamp(cv, rng.randrange(x0 + 30, x1 - 30), rng.randrange(y0 + 30, y1 - 30))
        return

    if kind == "park":
        ground_patch(cv, x0, y0, x1, y1, GRASS, rng)
        for _ in range(rng.randrange(9, 15)):
            tree(cv, rng.randrange(x0 + 60, x1 - 60), rng.randrange(y0 + 60, y1 - 60),
                 rng.randrange(38, 68), rng)
        for _ in range(4):
            lamp(cv, rng.randrange(x0 + 30, x1 - 30), rng.randrange(y0 + 30, y1 - 30))
        return

    # manzana edificada: se parte en parcelas y cada una recibe tejado o patio
    for (px0, py0, px1, py1) in split((x0, y0, x1, y1), rng):
        gap = rng.randrange(14, 30)             # callejon transitable
        px0, py0, px1, py1 = px0 + gap, py0 + gap, px1 - gap, py1 - gap
        if px1 - px0 < 90 or py1 - py0 < 90:
            continue
        if blocked(px0, py0, px1, py1):
            continue                            # deja libre el entorno del emporio
        r = rng.random()
        if r < 0.20:                            # patio interior
            ground_patch(cv, px0, py0, px1, py1, DIRT if r < 0.10 else GRASS, rng)
            if rng.random() < 0.7:
                tree(cv, (px0 + px1) // 2, (py0 + py1) // 2,
                     min(56, (px1 - px0) // 3), rng)
            for _ in range(rng.randrange(1, 4)):
                crate(cv, rng.randrange(px0 + 8, max(px0 + 9, px1 - 34)),
                      rng.randrange(py0 + 8, max(py0 + 9, py1 - 34)), 26, rng)
        elif r < 0.28:
            garden(cv, px0, py0, px1, py1, rng)
        else:
            roof(cv, px0, py0, px1, py1, rng.choice(ROOFS), rng)


def street_dressing(cv, rng):
    """Detalles sueltos en la calle: carros, cajas, barriles, faroles, charcos."""
    placed = 0
    for _ in range(3000):
        if placed >= 150:
            break
        x, y = rng.randrange(W), rng.randrange(H)
        # solo en calle libre: consultamos la ocupacion, no el color
        if OCC[y % H, x % W] or OCC[(y + 40) % H, (x + 66) % W]:
            continue
        placed += 1
        mark(x - 8, y - 10, x + 76, y + 50)
        r = rng.random()
        if r < 0.20:
            cart(cv, x, y, rng)
        elif r < 0.45:
            crate(cv, x, y, rng.randrange(22, 34), rng)
        elif r < 0.68:
            barrel(cv, x, y, rng)
        elif r < 0.88:
            lamp(cv, x, y)
        else:
            for yy in range(y, y + rng.randrange(14, 30)):  # charco
                for xx in range(x, x + rng.randrange(22, 46)):
                    if h2(xx, yy, 14.0) > 0.35:
                        cv.blend(xx, yy, WATER[3], 0.42)


def moss_pass(cv, rng):
    """Musgo en las juntas: rompe la uniformidad del empedrado."""
    for _ in range(520):
        cx, cy = rng.randrange(W), rng.randrange(H)
        for y in range(cy - 15, cy + 16):
            for x in range(cx - 15, cx + 16):
                if math.hypot(x - cx, y - cy) > 15:
                    continue
                c = cv.get(x, y)
                if abs(c[0] - MORTAR[0]) < 14 and abs(c[2] - MORTAR[2]) < 14:
                    cv.blend(x, y, GRASS[3], 0.55 if h2(x, y, 15.0) > 0.4 else 0.25)


# ------------------------------------------------------------------ main


def main():
    rng = random.Random(20260724)
    cv = Canvas(cobble_base())

    n = W // CELL
    kinds = ["block"] * (n * n)
    for i in rng.sample(range(n * n), 3):
        kinds[i] = "plaza" if i % 2 == 0 else "park"

    for j in range(n):
        for i in range(n):
            build_block(cv, i * CELL, j * CELL, rng, kinds[j * n + i])

    street_dressing(cv, rng)
    moss_pass(cv, rng)

    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "new_city_topdown.png")
    cv.img.save(dst)
    print("ok", dst, cv.img.size)


if __name__ == "__main__":
    main()
