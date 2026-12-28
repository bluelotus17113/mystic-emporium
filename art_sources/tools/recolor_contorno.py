#!/usr/bin/env python3
"""Unifica el color del contorno de los sprites contra el contrato de Guia_Estilo.

El contrato admite DOS contornos y los sprites que ya cumplen se reparten solos:
entorno -> #2b1b35 (arcano), items/personajes/minish -> #21181b. Esto lleva a esa
convencion a los que se quedaron con el tinte que eligio PixelLab en su lote.

Solo toca pixeles que YA son contorno: los colores oscuros que forman el borde
del sprite. No redibuja, no cambia tamaño, no toca rellenos claros. Cada PNG se
copia antes a originales_contorno/.

Uso:
  python3 recolor_contorno.py --dry-run      # que haria, sin escribir
  python3 recolor_contorno.py --aplicar      # lo hace
"""
import argparse
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import sprite_check

RAIZ = Path(__file__).resolve().parents[2]
ARTE = RAIZ / "godot" / "art" / "sprites"
COPIA = RAIZ / "art_sources" / "redesign" / "originales_contorno"

ARCANO = (0x2b, 0x1b, 0x35)
MINISH = (0x21, 0x18, 0x1b)
# A que color converge cada familia (el que ya domina entre los que cumplen).
DESTINO = {
    "environment": ARCANO,
    "items": MINISH,
    "characters": MINISH,
    "characters/minish": MINISH,
    "minish_objects": MINISH,
    "ui": MINISH,
}
# Familias que por contrato NO llevan contorno sticker.
EXENTAS = ("tiles", "fx", "ui/theme")
# Suelos y alfombras: lineless aunque vivan en environment/.
SUELO = re.compile(r"(suelo|terreno|_tile|tile_|rug|carpet|alfombra|welcome_mat"
                   r"|particle)")

MAX_CANAL = 100   # un color de contorno es oscuro: ningun canal por encima
MAX_CROMA = 34    # y casi neutro: un verde o marron oscuro es RELLENO, no borde
CUOTA_MIN = 0.06  # y aporta al menos este % de los pixeles de borde
ALPHA_MIN = sprite_check.ALPHA_MIN


def familia(p: Path) -> str:
    rel = p.relative_to(ARTE)
    return str(rel.parent) if str(rel.parent) != "." else "(raiz)"


def es_contorno(c) -> bool:
    """Oscuro Y poco saturado.

    Solo con "oscuro" se colaban rellenos legitimos del contrato: el verde
    #2d5f26 de la vegetacion, los marrones #5c3c32 de la madera y el purpura
    arcano #3a2058. Todos son colores de relleno que casualmente tocan el borde.
    Un contorno de verdad es casi neutro: los del contrato tienen croma 9-26 y
    los tintes a migrar 8-32.
    """
    return max(c) < MAX_CANAL and (max(c) - min(c)) <= MAX_CROMA


def colores_a_migrar(im: Image.Image, destino) -> list:
    """Colores del BORDE que hacen de contorno y no son ya el destino."""
    bc = sprite_check.border_colors(im)
    total = sum(bc.values()) or 1
    out = []
    for col, n in bc.most_common(4):
        if col == destino:
            continue
        if not es_contorno(col):
            continue
        if n / total < CUOTA_MIN:
            continue
        out.append(col)
    return out


def recolorear(ruta: Path, destino) -> dict:
    im = Image.open(ruta).convert("RGBA")
    migrar = colores_a_migrar(im, destino)
    if not migrar:
        return {"cambiado": False, "px": 0, "de": []}
    px = im.load()
    w, h = im.size
    objetivo = set(migrar)
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= ALPHA_MIN and (r, g, b) in objetivo:
                px[x, y] = (*destino, a)
                n += 1
    return {"cambiado": n > 0, "px": n,
            "de": ["#%02x%02x%02x" % c for c in migrar], "img": im}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--auditoria", default=None,
                    help="JSON de auditoria.py para saltar los huerfanos")
    a = ap.parse_args()
    if not a.aplicar and not a.dry_run:
        ap.error("elige --dry-run o --aplicar")

    muertos = set()
    if a.auditoria:
        muertos = {f["file"] for f in json.load(open(a.auditoria)) if f.get("muerto")}

    plan = []
    for p in sorted(ARTE.rglob("*.png")):
        if "OLD" in p.parts:
            continue
        fam = familia(p)
        if any(fam.startswith(e) for e in EXENTAS):
            continue
        if SUELO.search(p.name):
            continue
        if p.name in muertos:
            continue
        destino = DESTINO.get(fam)
        if destino is None:
            continue
        r = recolorear(p, destino)
        if r["cambiado"]:
            plan.append((p, fam, destino, r))

    print("=" * 70)
    print("RECOLOREADO DE CONTORNO — %d sprites a tocar" % len(plan))
    print("=" * 70)
    resumen = Counter()
    for _, fam, destino, r in plan:
        for c in r["de"]:
            resumen["%s  %s -> #%02x%02x%02x" % (fam, c, *destino)] += 1
    for k, n in resumen.most_common():
        print("  %4d  %s" % (n, k))
    total_px = sum(r["px"] for _, _, _, r in plan)
    print("\n  pixeles reemplazados: %d" % total_px)

    if a.dry_run:
        print("\n(dry-run: no se ha escrito nada)")
        return 0

    COPIA.mkdir(parents=True, exist_ok=True)
    for p, _, _, r in plan:
        dst = COPIA / p.name
        if not dst.exists():
            shutil.copy2(p, dst)
        r["img"].save(p)
    print("\n  originales -> %s" % COPIA.relative_to(RAIZ))
    print("  %d PNG reescritos" % len(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
