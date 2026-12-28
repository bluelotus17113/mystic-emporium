#!/usr/bin/env python3
"""Verificador OBJETIVO de sprites contra el contrato de Guia_Estilo.

Existe para que el agente verificador no juzgue "a ojo": estas metricas son
reproducibles y dan el mismo numero siempre. El agente las lee, ademas de mirar
la imagen, y solo puede aprobar si los HARD pasan.

Uso:
    python3 sprite_check.py <sprite.png> [--ref <original.png>] [--json]
    python3 sprite_check.py --batch <dir_o_lista.txt>

Reglas duras (HARD) — bloquean la aprobacion:
  size      El PNG conserva el tamaño del original (cambiarlo exige tocar la
            escena: region AtlasTexture + colision + escala, mismo commit).
  outline   Contorno de 1 px en el color del contrato, y NUNCA negro puro.

Pistas (SOFT) — se reportan, NO bloquean:
  topslab   Alto de la banda ancha superior.
  symmetry  Simetria en espejo de la silueta.
  light     Luz arriba-izquierda: esa mitad deberia ser mas clara.
  shadow    Sombra de contacto en la base.

SOBRE LA PERSPECTIVA — leer antes de añadir un check automatico:
  Se probaron TRES detectores de vista 3/4 (proporcion de bordes diagonales,
  pendiente del borde superior, area clara pegada al techo) contra los 16
  sprites frontales ya aprobados y los 8 marcados como 3/4. NINGUNO separa los
  grupos: los rangos se solapan por completo (p.ej. diagonales 0.081-0.163 en los
  buenos frente a 0.056-0.131 en los malos). Un objeto macizo y ancho como la
  forja da los mismos numeros que una mesa en escorzo.
  => La perspectiva la juzga el agente MIRANDO el sprite, no una formula.
     No reintroducir un umbral aqui sin volver a validarlo contra ambos grupos.
"""
import argparse
import collections
import json
import os
import sys

from PIL import Image

# --- contrato -------------------------------------------------------------
OUTLINE_OK = {(0x21, 0x18, 0x1b), (0x2b, 0x1b, 0x35)}  # Minish / arcano
ALPHA_MIN = 40          # por debajo de esto se considera transparente
SLAB_WIDTH_FRAC = 0.70  # una fila "ancha" cubre >=70% del ancho maximo
SLAB_MAX_FRAC = 0.34    # la franja ancha superior no debe pasar del 34% del alto
SYM_MIN = 0.80          # simetria esperada en mobiliario frontal


def load(path):
    return Image.open(path).convert("RGBA")


def mask(im):
    w, h = im.size
    px = im.load()
    return [[px[x, y][3] >= ALPHA_MIN for x in range(w)] for y in range(h)], px, w, h


def border_colors(im):
    """Colores de los pixeles OPACOS que tocan transparencia = el contorno real.

    Solo alpha>200: los halos y auras semitransparentes (torretas, trampas de
    fuego) tambien tocan el vacio y falseaban el reparto del contorno.
    """
    m, px, w, h = mask(im)
    cnt = collections.Counter()
    for y in range(h):
        for x in range(w):
            if not m[y][x] or px[x, y][3] <= 200:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not m[ny][nx]:
                    cnt[px[x, y][:3]] += 1
                    break
    return cnt


def top_slab(im):
    """Alto de la franja ancha continua desde la primera fila ancha.

    En una mesa FRONTAL la tapa es un tablon fino (pocas filas anchas seguidas)
    y debajo vienen las patas (filas estrechas). En 3/4 la tapa se ve como
    elipse/paralelogramo y genera muchas filas anchas seguidas.
    """
    m, _, w, h = mask(im)
    widths = [sum(row) for row in m]
    mx = max(widths) if widths else 0
    if mx == 0:
        return 0.0, 0, 0
    thr = mx * SLAB_WIDTH_FRAC
    first = next((y for y, wd in enumerate(widths) if wd >= thr), None)
    if first is None:
        return 0.0, 0, mx
    run = 0
    for y in range(first, h):
        if widths[y] >= thr:
            run += 1
        else:
            break
    filled_h = sum(1 for wd in widths if wd > 0)
    return run / max(filled_h, 1), run, mx


def symmetry(im):
    m, _, w, h = mask(im)
    xs = [x for y in range(h) for x in range(w) if m[y][x]]
    ys = [y for y in range(h) for x in range(w) if m[y][x]]
    if not xs:
        return 0.0
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    same = tot = 0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            mx = x1 - (x - x0)
            tot += 1
            if m[y][x] == m[y][mx]:
                same += 1
    return same / max(tot, 1)


def light_bias(im):
    """Luminancia media mitad izquierda vs derecha (luz arriba-izquierda)."""
    m, px, w, h = mask(im)
    xs = [x for y in range(h) for x in range(w) if m[y][x]]
    if not xs:
        return 0.0
    x0, x1 = min(xs), max(xs)
    mid = (x0 + x1) / 2
    acc = {0: [0, 0], 1: [0, 0]}
    for y in range(h):
        for x in range(w):
            if not m[y][x]:
                continue
            r, g, b, _ = px[x, y]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            side = 0 if x < mid else 1
            acc[side][0] += lum
            acc[side][1] += 1
    left = acc[0][0] / max(acc[0][1], 1)
    right = acc[1][0] / max(acc[1][1], 1)
    return left - right


def contact_shadow(im):
    """Pixeles semitransparentes (alpha 60-160) en el tercio inferior."""
    _, px, w, h = mask(im)
    n = 0
    for y in range(int(h * 0.66), h):
        for x in range(w):
            a = px[x, y][3]
            if 60 <= a <= 160:
                n += 1
    return n


def check(path, ref=None):
    im = load(path)
    r = {"file": os.path.basename(path), "size": list(im.size), "hard": {}, "soft": {}}

    if ref and os.path.exists(ref):
        rs = load(ref).size
        r["ref_size"] = list(rs)
        r["hard"]["size"] = {"ok": rs == im.size, "got": list(im.size), "want": list(rs)}

    bc = border_colors(im)
    top = bc.most_common(1)[0] if bc else ((0, 0, 0), 0)
    total = sum(bc.values()) or 1
    r["hard"]["outline"] = {
        "ok": top[0] in OUTLINE_OK and top[1] / total >= 0.55,
        "dominant": "#%02x%02x%02x" % top[0],
        "share": round(top[1] / total, 2),
        "want": sorted("#%02x%02x%02x" % c for c in OUTLINE_OK),
    }
    r["hard"]["no_pure_black"] = {"ok": (0, 0, 0) not in bc}

    frac, run, mx = top_slab(im)
    r["soft"]["topslab"] = {"ok": frac <= SLAB_MAX_FRAC, "frac": round(frac, 2), "rows": run}

    sym = symmetry(im)
    r["soft"]["symmetry"] = {"ok": sym >= SYM_MIN, "value": round(sym, 3)}
    lb = light_bias(im)
    r["soft"]["light_upper_left"] = {"ok": lb > 0, "left_minus_right": round(lb, 1)}
    cs = contact_shadow(im)
    r["soft"]["contact_shadow"] = {"ok": cs > 0, "pixels": cs}

    r["verdict"] = "PASS" if all(v.get("ok") for v in r["hard"].values()) else "FAIL"
    r["failed_hard"] = [k for k, v in r["hard"].items() if not v.get("ok")]
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--ref", default=None, help="PNG original para comparar tamaño")
    ap.add_argument("--refdir", default=None, help="dir con los originales (mismo nombre)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    out = []
    for p in a.paths:
        ref = a.ref
        if a.refdir:
            cand = os.path.join(a.refdir, os.path.basename(p))
            ref = cand if os.path.exists(cand) else None
        out.append(check(p, ref))

    if a.json:
        print(json.dumps(out, indent=2))
        return 0 if all(o["verdict"] == "PASS" for o in out) else 1

    print("%-34s %-6s %-9s %-7s %-6s %-6s %s" %
          ("sprite", "fallo", "contorno", "tapa", "simetr", "luz", "hard fallados"))
    for o in out:
        h = o["hard"]
        print("%-34s %-6s %-9s %-7s %-6s %-6s %s" % (
            o["file"][:34], o["verdict"],
            h["outline"]["dominant"],
            "%.2f" % o["soft"]["topslab"]["frac"],
            "%.2f" % o["soft"]["symmetry"]["value"],
            "%+.0f" % o["soft"]["light_upper_left"]["left_minus_right"],
            ",".join(o["failed_hard"]) or "-"))
    return 0 if all(o["verdict"] == "PASS" for o in out) else 1


if __name__ == "__main__":
    sys.exit(main())
