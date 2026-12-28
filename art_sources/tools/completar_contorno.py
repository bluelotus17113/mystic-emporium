#!/usr/bin/env python3
"""Añade el contorno de contrato a sprites de PixelLab que salieron sin él.

PixelLab acepta `outline: "single color outline"` pero no siempre lo aplica a
toda la silueta: de los 20 organicos generados, cuatro llegaron con el borde a
medias y `soul_bowl` sin contorno ninguno (0% del borde en color de contrato).

NO se puede usar `cozy_all.core.outlined()` tal cual: considera silueta
cualquier alpha>0, y estos PNG llevan la sombra de contacto pintada a alpha 90.
El resultado seria un anillo opaco alrededor de la sombra — el mismo fallo que
ya documenta `props.py`. Aqui la silueta se toma solo de lo OPACO.

Uso:
  python3 completar_contorno.py --dry-run <sprite.png> [...]
  python3 completar_contorno.py --aplicar <sprite.png> [...]
"""
import argparse
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

RAIZ = Path(__file__).resolve().parents[2]
COPIA = RAIZ / "art_sources" / "redesign" / "originales_contorno"
OUTLINE = (0x2b, 0x1b, 0x35, 255)
OPACO = 200        # por encima de esto es cuerpo; la sombra va a 90
CONTRATO = {(0x2b, 0x1b, 0x35), (0x21, 0x18, 0x1b)}


def cuota_contrato(im: Image.Image) -> float:
    """Fraccion del borde opaco que ya esta en color de contrato."""
    px = im.load()
    w, h = im.size
    n = ok = 0
    for y in range(h):
        for x in range(w):
            if px[x, y][3] <= OPACO:
                continue
            vecino_libre = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or px[nx, ny][3] <= OPACO:
                    vecino_libre = True
                    break
            if vecino_libre:
                n += 1
                if px[x, y][:3] in CONTRATO:
                    ok += 1
    return ok / n if n else 1.0


def completar(im: Image.Image) -> Image.Image:
    """Pinta el contorno 1 px POR DEBAJO de los rellenos, alrededor de lo opaco."""
    cuerpo = im.split()[3].point(lambda v: 255 if v > OPACO else 0)
    borde = ImageChops.subtract(cuerpo.filter(ImageFilter.MaxFilter(3)), cuerpo)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", im.size, OUTLINE), (0, 0), borde)
    out.alpha_composite(im)     # los rellenos y la sombra quedan encima
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sprites", nargs="+")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not a.aplicar and not a.dry_run:
        ap.error("elige --dry-run o --aplicar")

    COPIA.mkdir(parents=True, exist_ok=True)
    for s in a.sprites:
        p = Path(s)
        im = Image.open(p).convert("RGBA")
        antes = cuota_contrato(im)
        nueva = completar(im)
        despues = cuota_contrato(nueva)
        print("  %-30s borde en contrato %3d%% -> %3d%%   (tamaño %s)" % (
            p.name, round(antes * 100), round(despues * 100), im.size))
        if a.aplicar:
            bak = COPIA / p.name
            if not bak.exists():
                shutil.copy2(p, bak)
            nueva.save(p)
    if a.aplicar:
        print("\nOBLIGATORIO: godot --headless --import")
    return 0


if __name__ == "__main__":
    sys.exit(main())
