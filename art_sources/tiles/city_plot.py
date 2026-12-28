#!/usr/bin/env python3
"""Mystic Emporium :: entorno urbano a medida del emporio (cenital).

A diferencia de city_topdown.py (textura tileable), esto es UNA ilustracion
compuesta para la parcela concreta del emporio:

  - una CALLE EMPEDRADA que rodea el local por los cuatro lados, con bordillo,
  - manzanas de la villa a partir del bordillo hacia afuera,
  - los ARBOLES son los sprites reales del juego (tree_oak, tree_pine, ...),
    los mismos de la zona natural, no copas cenitales inventadas.

Sistema de coordenadas: la imagen (0,0) equivale al punto de mundo ORIGIN, de
modo que el sprite se coloca en Godot en ORIGIN y todo cuadra con las zonas.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import city_topdown as ct

SPR = "/home/vaknadesu/Proyectos/MysticEmporium/godot/art/sprites/environment"
OUT = "/tmp/claude-1000/-home-vaknadesu/d2d9f5c4-561f-4cd0-9f4f-c484d8229340/scratchpad/audit"

# --- encuadre en coordenadas de mundo -------------------------------------
# El emporio ocupa x -1875..180, y -220..220 (Taller + Recepcion, escala 2).
ORIGIN = (-2600, -820)
W, H = 3500, 1640
SHOP = (-1875, -220, 180, 220)

RING_IN = 26        # holgura entre el muro del local y el bordillo
RING_OUT = 168      # ancho total de la calle perimetral

ct.W, ct.H = W, H
ct.OCC = np.zeros((H, W), bool)

TREES = ["tree_oak", "tree_pine", "tree_cherry", "tree_willow", "tree_birch"]
BUSHES = ["tree_bush_big", "biome_rock"]
_cache = {}


def sprite(name, scale=2):
    key = (name, scale)
    if key not in _cache:
        im = Image.open(f"{SPR}/{name}.png").convert("RGBA")
        _cache[key] = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    return _cache[key]


def w2i(x, y):
    return int(x - ORIGIN[0]), int(y - ORIGIN[1])


# --------------------------------------------------------------------------


def paste_sprite(cv, name, cx, base_y, scale=2):
    """Pega un sprite del juego anclado por su base (los arboles llevan tronco,
    asi que se apoyan por abajo, igual que en la zona natural)."""
    im = sprite(name, scale)
    x0, y0 = int(cx - im.width // 2), int(base_y - im.height)
    # sombra de contacto elíptica bajo la copa
    rx, ry = im.width * 0.34, im.height * 0.09
    for y in range(int(base_y - ry), int(base_y + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if 0 <= x < W and 0 <= y < H:
                d = ((x - cx) / rx) ** 2 + ((y - (base_y - 2)) / max(ry, 1)) ** 2
                if d <= 1.0:
                    cv.blend(x, y, ct.OUTLINE, 0.34 * (1 - d * 0.6))
    cv.img.paste(im, (x0, y0), im)
    ct.mark(max(x0, 0), max(y0, 0), min(x0 + im.width, W), min(y0 + im.height, H), pad=6)


def tree_sprite(cv, cx, cy, r, rng):
    """Reemplaza la copa cenital procedural por el arbol real del juego."""
    name = rng.choice(TREES if r > 26 else BUSHES)
    paste_sprite(cv, name, cx, cy + r // 2, scale=2 if r > 40 else 1)


ct.tree = tree_sprite     # el resto del generador ya llama a ct.tree


# --------------------------------------------------------------------------


def road_ring(cv, rect, rng):
    """Calle empedrada que rodea el local por los cuatro lados, con bordillo."""
    x0, y0, x1, y1 = rect
    ix0, iy0, ix1, iy1 = x0 - RING_IN, y0 - RING_IN, x1 + RING_IN, y1 + RING_IN
    ox0, oy0, ox1, oy1 = x0 - RING_OUT, y0 - RING_OUT, x1 + RING_OUT, y1 + RING_OUT

    for y in range(max(oy0, 0), min(oy1, H)):
        for x in range(max(ox0, 0), min(ox1, W)):
            if ix0 <= x < ix1 and iy0 <= y < iy1:
                continue                     # el hueco del local
            # losa grande de calzada, mas noble que el empedrado de barrio
            P = 22
            lx, ly = (x - ox0) % P, (y - oy0) % P
            cell = ((x - ox0) // P, (y - oy0) // P)
            idx = 1 + int(ct.h2(cell[0], cell[1], 21.0) * 2.6)
            if lx < 2 or ly < 2:
                idx += 2                     # junta
            elif lx < 3 or ly < 3:
                idx -= 1                     # canto iluminado de la losa
            if ct.h2(x, y, 22.0) > 0.90:
                idx += 1
            cv.put(x, y, ct.STONE[ct.clampi(idx, 0, 4)])

    # bordillos: interior (pegado al local) y exterior (contra las manzanas)
    for (bx0, by0, bx1, by1, k) in ((ix0, iy0, ix1, iy1, -1), (ox0, oy0, ox1, oy1, 1)):
        for t in range(5):
            xa, ya = bx0 + k * t, by0 + k * t
            xb, yb = bx1 - k * t, by1 - k * t
            c = ct.STONE[0] if t < 2 else ct.STONE[3]
            for x in range(max(xa, 0), min(xb, W)):
                cv.put(x, ya, c); cv.put(x, yb - 1, c)
            for y in range(max(ya, 0), min(yb, H)):
                cv.put(xa, y, c); cv.put(xb - 1, y, c)

    ct.mark(max(ox0, 0), max(oy0, 0), min(ox1, W), min(oy1, H))

    # farolas repartidas por el perimetro
    step = 210
    for x in range(ox0 + 90, ox1 - 60, step):
        for y in (oy0 + 32, oy1 - 32):
            if 0 <= x < W and 0 <= y < H:
                ct.lamp(cv, x, y)
    for y in range(oy0 + 150, oy1 - 100, step):
        for x in (ox0 + 32, ox1 - 32):
            if 0 <= x < W and 0 <= y < H:
                ct.lamp(cv, x, y)

    # arbolado de alineacion en la acera exterior, como en la zona natural
    for x in range(ox0 + 150, ox1 - 100, 250):
        for y in (oy0 + 40, oy1 - 20):
            if 40 < x < W - 40 and 40 < y < H - 10:
                paste_sprite(cv, rng.choice(TREES), x + rng.randrange(-30, 30), y, scale=2)


def fill_region(cv, x0, y0, x1, y1, rng):
    """Rellena una franja libre con manzanas: tejados, patios y huertos."""
    if x1 - x0 < 140 or y1 - y0 < 140:
        return
    for (px0, py0, px1, py1) in ct.split((x0, y0, x1, y1), rng, min_size=210):
        gap = rng.randrange(18, 34)
        px0, py0, px1, py1 = px0 + gap, py0 + gap, px1 - gap, py1 - gap
        if px1 - px0 < 100 or py1 - py0 < 100:
            continue
        if ct.blocked(px0, py0, px1, py1):
            continue
        r = rng.random()
        if r < 0.14:                                   # patio con arbol
            ct.ground_patch(cv, px0, py0, px1, py1, ct.DIRT, rng)
            paste_sprite(cv, rng.choice(TREES), (px0 + px1) // 2, (py0 + py1) // 2 + 40)
            for _ in range(rng.randrange(1, 4)):
                ct.crate(cv, rng.randrange(px0 + 10, max(px0 + 11, px1 - 40)),
                         rng.randrange(py0 + 10, max(py0 + 11, py1 - 40)), 26, rng)
        elif r < 0.24:                                 # huerto
            ct.garden(cv, px0, py0, px1, py1, rng)
        elif r < 0.32:                                 # arboleda
            ct.ground_patch(cv, px0, py0, px1, py1, ct.GRASS, rng)
            for _ in range(rng.randrange(3, 7)):
                paste_sprite(cv, rng.choice(TREES + BUSHES),
                             rng.randrange(px0 + 40, max(px0 + 41, px1 - 40)),
                             rng.randrange(py0 + 60, max(py0 + 61, py1 - 10)))
        else:
            ct.roof(cv, px0, py0, px1, py1, rng.choice(ct.ROOFS), rng)
        ct.mark(px0, py0, px1, py1)


def main():
    rng = random.Random(77012026)
    cv = ct.Canvas(ct.cobble_base())

    sx0, sy0 = w2i(SHOP[0], SHOP[1])
    sx1, sy1 = w2i(SHOP[2], SHOP[3])
    shop = (sx0, sy0, sx1, sy1)

    # nada se construye dentro de la calle perimetral
    ct.FORBID = (sx0 - RING_OUT - 6, sy0 - RING_OUT - 6,
                 sx1 + RING_OUT + 6, sy1 + RING_OUT + 6)

    fx0, fy0, fx1, fy1 = ct.FORBID
    fill_region(cv, 0, 0, W, max(fy0, 0), rng)                  # manzanas al norte
    fill_region(cv, 0, min(fy1, H), W, H, rng)                  # al sur
    fill_region(cv, 0, max(fy0, 0), max(fx0, 0), min(fy1, H), rng)   # al oeste
    fill_region(cv, min(fx1, W), max(fy0, 0), W, min(fy1, H), rng)   # al este

    road_ring(cv, shop, rng)
    ct.street_dressing(cv, rng)
    ct.moss_pass(cv, rng)

    # OJO: nada de recortar el hueco del local. Los fondos de zona se ocultan
    # por zona (solo la activa es visible), asi que un hueco transparente dejaria
    # un agujero negro donde esta la zona inactiva. Debajo va calzada continua.
    out = cv.img.convert("RGBA")

    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "new_city_plot.png")
    out.save(dst)
    print("ok", dst, out.size, "| ORIGIN mundo =", ORIGIN)


if __name__ == "__main__":
    main()
