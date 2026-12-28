#!/usr/bin/env python3
"""Mystic Emporium :: re-texturizado de suelo y pared (taller / recepcion).

Repinta UNICAMENTE los pixeles que pertenecen al ladrillo de pared y al suelo,
identificados por color exacto contra el fondo original. Puerta, ventanas,
molduras, zocalos y marco quedan intactos byte a byte.

Contrato de estilo (Guia_Estilo): contorno #2b1b35, paleta arcana, rampas de
5 tonos, moteado por hash + dithering bayer, bisel y oclusion ambiental.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

# Lee SIEMPRE del original preservado, nunca del fondo ya integrado: asi el
# script es idempotente y volver a ejecutarlo no re-textura sobre lo re-texturado.
SRC = "/home/vaknadesu/Proyectos/MysticEmporium/art_sources/tiles/originals"
OUT = "/tmp/claude-1000/-home-vaknadesu/d2d9f5c4-561f-4cd0-9f4f-c484d8229340/scratchpad/audit"

# ---------------------------------------------------------------- ruido

def h2(x, y, s=0.0):
    v = math.sin(x * 12.9898 + y * 78.233 + s * 37.719) * 43758.5453
    return v - math.floor(v)


BAYER = ((0, 2), (3, 1))


def dith(x, y):
    """Umbral bayer 2x2 normalizado a 0..1."""
    return BAYER[y % 2][x % 2] / 4.0


def clampi(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


# ---------------------------------------------------------------- paletas
# Rampas de 5 tonos (claro -> oscuro) manteniendo el tono original en el centro.

WALL_BLUE = [(152, 158, 198), (127, 133, 171), (106, 111, 146), (88, 92, 124), (70, 74, 102)]
MORT_BLUE = (56, 58, 84)
MORT_BLUE_HI = (80, 84, 114)

WALL_BROWN = [(180, 144, 126), (159, 124, 108), (138, 106, 92), (117, 88, 76), (95, 70, 60)]
MORT_BROWN = (78, 57, 49)
MORT_BROWN_HI = (106, 80, 70)

FLOOR_WOOD = [(202, 148, 90), (183, 128, 73), (168, 113, 62), (150, 98, 52), (126, 79, 40)]
WOOD_JOINT = (94, 58, 29)
WOOD_JOINT_HI = (142, 94, 49)
WOOD_KNOT = (112, 69, 34)
WOOD_NAIL = (128, 126, 140)

# marmol en losa grande: rampa desplazada hacia arriba para que la sala respire
FLOOR_MARBLE = [(230, 228, 238), (214, 211, 224), (198, 195, 209), (180, 176, 190), (158, 154, 170)]
MARBLE_GROUT = (128, 124, 142)
MARBLE_GROUT_HI = (182, 178, 194)
MARBLE_VEIN = (238, 236, 246)
ARCANE = (150, 95, 225)

# ---------------------------------------------------------------- config por zona

ZONES = {
    "taller": {
        "wall_px": [(106, 111, 146), (71, 74, 104)],
        "floor_px": [(181, 126, 72), (176, 122, 68), (169, 113, 61), (160, 106, 58),
                     (110, 69, 34), (138, 90, 48)],
        "wall_ramp": WALL_BLUE, "mortar": MORT_BLUE, "mortar_hi": MORT_BLUE_HI,
        "floor": "wood",
    },
    "recepcion": {
        "wall_px": [(138, 106, 92), (92, 68, 56)],
        "floor_px": [(183, 179, 192), (143, 139, 156), (216, 212, 224)],
        "wall_ramp": WALL_BROWN, "mortar": MORT_BROWN, "mortar_hi": MORT_BROWN_HI,
        "floor": "marble", "slab": 2,
    },
}

# ---------------------------------------------------------------- pared


def paint_wall(x, y, cfg, wall_bottom, W, H):
    """Ladrillo con junta biselada, variacion tono a tono y oclusion."""
    ramp, mort, mort_hi = cfg["wall_ramp"], cfg["mortar"], cfg["mortar_hi"]

    ROW, COL = 6, 24
    row = (y - 2) // ROW
    is_mortar_row = (y - 6) % ROW == 0
    stagger = 0 if row % 2 == 0 else COL // 2
    col_pos = (x + stagger) % COL
    is_mortar_col = col_pos == 0

    if is_mortar_row or is_mortar_col:
        # la junta recibe un reborde claro por arriba: da relieve al ladrillo
        c = mort_hi if (is_mortar_row and (y - 6) % ROW == 0 and h2(x, y, 3) > 0.55) else mort
    else:
        brick = ((x + stagger) // COL, row)
        # cada ladrillo arranca de un tono distinto de la rampa
        idx = 1 + int(h2(brick[0], brick[1], 1.0) * 3.0)
        yy = (y - 2) % ROW
        if yy == 1:
            idx -= 1                      # bisel superior iluminado
        elif yy == ROW - 1:
            idx += 1                      # bisel inferior en sombra
        if col_pos == 1:
            idx -= 1                      # canto izquierdo
        elif col_pos == COL - 1:
            idx += 1                      # canto derecho
        # moteado + dithering
        n = h2(x, y, 2.0)
        if n > 0.88:
            idx -= 1
        elif n < 0.12:
            idx += 1
        elif n + dith(x, y) * 0.20 > 1.02:
            idx += 1
        # desconchones ocasionales
        if h2(brick[0] * 7, brick[1] * 3, 5.0) > 0.93 and h2(x, y, 6.0) > 0.55:
            idx += 2
        c = ramp[clampi(idx, 0, 4)]

    # oclusion: la pared se oscurece al acercarse al suelo y en los extremos
    ao = 0.0
    d = wall_bottom - y
    if 0 <= d < 8:
        ao += 0.30 * (1.0 - d / 8.0)
    edge = min(x, W - 1 - x)
    if edge < 26:
        ao += 0.16 * (1.0 - edge / 26.0)
    if ao > 0.0:
        c = tuple(int(v * (1.0 - ao) + 34 * ao) for v in c)
    return c


# ---------------------------------------------------------------- suelo madera


def paint_wood(x, y, y0, y1, W, lights):
    PITCH = 7
    joint_y = (y - 49) % PITCH == 0
    row = (y - 49) // PITCH

    # juntas de testa escalonadas: periodo y desfase distintos por fila
    period = 56 + int(h2(row, 11, 4.0) * 40)
    offset = int(h2(row, 3, 9.0) * period)
    seam_x = (x + offset) % period == 0
    seg = (x + offset) // period

    if joint_y:
        c = WOOD_JOINT if h2(x, y, 7.0) > 0.25 else WOOD_JOINT_HI
    elif seam_x:
        c = WOOD_JOINT
    else:
        idx = 1 + int(h2(seg, row, 1.5) * 3.0)     # cada tabla, su tono
        yy = (y - 49) % PITCH
        if yy == 1:
            idx -= 1                                # canto superior de la tabla
        elif yy == PITCH - 1:
            idx += 1                                # canto inferior en sombra
        # veta: ruido alargado en horizontal
        g = h2(x // 4, y, 2.5)
        if g > 0.86:
            idx += 1
        elif g < 0.14:
            idx -= 1
        if h2(x, y, 8.0) + dith(x, y) * 0.18 > 1.03:
            idx += 1
        c = FLOOR_WOOD[clampi(idx, 0, 4)]

        # nudos ovalados ocasionales
        kx = seg * period - offset + int(h2(seg, row, 12.0) * period * 0.6) + 12
        ky = 49 + row * PITCH + 3
        if h2(seg * 5, row * 3, 13.0) > 0.91:
            dn = ((x - kx) / 4.2) ** 2 + ((y - ky) / 2.0) ** 2
            if dn <= 1.0:
                c = WOOD_KNOT if dn > 0.35 else FLOOR_WOOD[4]
        # clavos en los extremos de tabla
        if (x + offset) % period in (3, period - 3) and (y - 49) % PITCH == 3:
            c = WOOD_NAIL
    return shade_floor(c, x, y, y0, y1, W, lights)


# ---------------------------------------------------------------- suelo marmol


def paint_marble(x, y, y0, y1, W, lights, grid):
    GX, GY, ox, oy = grid
    cx_, cy_ = (x - ox) // GX, (y - oy) // GY
    lx, ly = (x - ox) % GX, (y - oy) % GY

    if lx == 0 or ly == 0:
        c = MARBLE_GROUT
        if lx == 1 or ly == 1:
            c = MARBLE_GROUT_HI
    else:
        idx = 1 + int(h2(cx_, cy_, 1.0) * 2.4)    # tono base de la losa
        if lx <= 1 or ly <= 1:
            idx -= 1                              # bisel claro arriba/izquierda
        elif lx >= GX - 2 or ly >= GY - 2:
            idx += 1                              # bisel oscuro abajo/derecha
        # nube de baja frecuencia: rompe el plano de la losa sin ensuciarla
        if h2(x // 7, y // 7, 3.0) > 0.82:
            idx -= 1
        # moteado muy tenue: solo dithering, sin sal y pimienta
        if h2(x, y, 2.0) + dith(x, y) * 0.30 > 1.22:
            idx += 1
        c = FLOOR_MARBLE[clampi(idx, 0, 4)]

        # veteado: diagonal continua de 1px (lx-ly, no lx+2ly, para que no puntee)
        if h2(cx_ * 3, cy_ * 7, 5.0) > 0.76:
            vph = int(h2(cx_, cy_, 6.0) * GX)
            if (lx - ly + vph) % (GX + 6) == 0 and 1 < lx < GX - 1 and 1 < ly < GY - 1:
                c = MARBLE_VEIN
        # incrustacion arcana en el centro de alguna losa suelta
        if h2(cx_ * 11, cy_ * 13, 8.0) > 0.978:
            if abs(lx - GX // 2) + abs(ly - GY // 2) <= 1:
                c = ARCANE
    return shade_floor(c, x, y, y0, y1, W, lights)


# ---------------------------------------------------------------- iluminacion comun


def shade_floor(c, x, y, y0, y1, W, lights):
    """Oclusion contra las paredes + charcos calidos bajo cada vano."""
    ao = 0.0
    d_top = y - y0
    if d_top < 10:
        ao += 0.34 * (1.0 - d_top / 10.0)
    d_bot = y1 - y
    if d_bot < 8:
        ao += 0.18 * (1.0 - d_bot / 8.0)
    edge = min(x, W - 1 - x)
    if edge < 30:
        ao += 0.16 * (1.0 - edge / 30.0)
    if ao > 0.0:
        c = tuple(int(v * (1.0 - ao) + 38 * ao) for v in c)

    warm = 0.0
    for lx, lw in lights:
        dx = abs(x - lx) / (lw * 1.5)
        dy = (y - y0) / 74.0
        d = math.sqrt(dx * dx + dy * dy)
        if d < 1.0:
            warm = max(warm, (1.0 - d) * 0.30)
    if warm > 0.0:
        # el dithering evita bandas visibles en el degradado
        w = warm * (0.75 + dith(x, y) * 0.5)
        c = (clampi(int(c[0] + 46 * w), 0, 255),
             clampi(int(c[1] + 34 * w), 0, 255),
             clampi(int(c[2] + 14 * w), 0, 255))
    return c


# ---------------------------------------------------------------- main


def detect_grid(mask, y0, y1, x0, x1, src):
    """Deduce el paso de la rejilla del marmol a partir del color de junta."""
    grout = np.array([143, 139, 156])
    row = y0 + (y1 - y0) // 2
    xs = [x for x in range(x0, x1) if abs(src[row, x].astype(int) - grout).sum() < 24]
    cols = [xs[i + 1] - xs[i] for i in range(len(xs) - 1) if xs[i + 1] - xs[i] > 1]
    gx = min(cols) if cols else 24
    col = x0 + (x1 - x0) // 2
    ys = [y for y in range(y0, y1) if abs(src[y, col].astype(int) - grout).sum() < 24]
    rows = [ys[i + 1] - ys[i] for i in range(len(ys) - 1) if ys[i + 1] - ys[i] > 1]
    gy = min(rows) if rows else 24
    return gx, gy, (xs[0] % gx if xs else 0), (ys[0] % gy if ys else 0)


def process(name):
    cfg = ZONES[name]
    img = Image.open(os.path.join(SRC, f"{name}_background.png")).convert("RGBA")
    a = np.asarray(img).astype(np.uint8).copy()
    rgb = a[:, :, :3].astype(int)
    H, W = rgb.shape[:2]

    def mask_of(cols):
        m = np.zeros((H, W), bool)
        for c in cols:
            m |= (rgb[:, :, 0] == c[0]) & (rgb[:, :, 1] == c[1]) & (rgb[:, :, 2] == c[2])
        return m

    wall_m = mask_of(cfg["wall_px"])
    floor_m = mask_of(cfg["floor_px"])

    ys, xs = np.where(floor_m)
    fy0, fy1, fx0, fx1 = ys.min(), ys.max(), xs.min(), xs.max()
    wall_rows = np.where(wall_m.any(1))[0]
    # la banda superior de pared termina donde empieza el suelo
    wall_bottom = fy0 - 1

    # vanos (puerta/ventanas): huecos anchos en la pared de la banda superior
    band = wall_m[4:wall_bottom - 6]
    colfill = band.mean(0)
    lights, run = [], []
    for x in range(W):
        if colfill[x] < 0.25:
            run.append(x)
        else:
            if len(run) >= 14:
                lights.append(((run[0] + run[-1]) / 2.0, len(run)))
            run = []
    if len(run) >= 14:
        lights.append(((run[0] + run[-1]) / 2.0, len(run)))

    grid = None
    if cfg["floor"] == "marble":
        gx, gy, ox, oy = detect_grid(floor_m, fy0, fy1, fx0, fx1, rgb)
        # la rejilla original es de 10px: la agrupamos en losas mayores para que
        # la sala respire (menos lineas de llaga, mas superficie continua)
        s = cfg.get("slab", 1)
        grid = (gx * s, gy * s, ox, oy)
    print(f"[{name}] {W}x{H} pared={wall_m.sum()}px suelo={floor_m.sum()}px "
          f"suelo_y={fy0}..{fy1} pared_bottom={wall_bottom} vanos={[(int(l), w) for l, w in lights]} grid={grid}")

    out = a.copy()
    for y in range(H):
        for x in range(W):
            if wall_m[y, x]:
                c = paint_wall(x, y, cfg, wall_bottom, W, H)
            elif floor_m[y, x]:
                if cfg["floor"] == "wood":
                    c = paint_wood(x, y, fy0, fy1, W, lights)
                else:
                    c = paint_marble(x, y, fy0, fy1, W, lights, grid)
            else:
                continue
            out[y, x, 0], out[y, x, 1], out[y, x, 2] = c

    dst = os.path.join(OUT, f"new_{name}_background.png")
    Image.fromarray(out, "RGBA").save(dst)
    print("   ->", dst)


if __name__ == "__main__":
    for z in (sys.argv[1:] or ["taller", "recepcion"]):
        process(z)
