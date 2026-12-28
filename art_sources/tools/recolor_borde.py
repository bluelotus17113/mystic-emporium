#!/usr/bin/env python3
"""Recolorea SOLO los píxeles de contorno, dejando intacto el relleno.

Existe porque `recolor_contorno.py` no sirve para este caso: sustituye todos los
píxeles de un color, y hay sprites que usan el MISMO color como contorno y como
relleno. Los ogros llevan el púrpura arcano #3a2058 en el borde (535 px) y
también dentro del cuerpo (1396 px); un reemplazo global les repintaría medio
ogro. El contrato permite ese púrpura como relleno de magia — lo que no permite
es usarlo de contorno.

Un píxel es CONTORNO si es opaco y tiene algún vecino de 4 no opaco.

Uso:
  python3 recolor_borde.py --de 3a2058 --a 21181b [--dry-run|--aplicar] <png>...
"""
import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
COPIA = RAIZ / "art_sources" / "redesign" / "originales_contorno"
OPACO = 200


def borde(op: np.ndarray) -> np.ndarray:
    """Máscara de píxeles opacos con al menos un vecino de 4 transparente."""
    pad = np.pad(op, 1, constant_values=False)
    rodeado = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    return op & ~rodeado


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sprites", nargs="+")
    ap.add_argument("--de", required=True,
                    help="color a migrar, hex sin #, o `todos` para el borde entero")
    ap.add_argument("--a", required=True, help="color de contrato, hex sin #")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not a.aplicar and not a.dry_run:
        ap.error("elige --dry-run o --aplicar")
    # `--de todos`: hay sprites cuyo borde es una mezcla de cuatro o cinco
    # tintes sueltos de PixelLab (las alfombras llegan con #1f1d25, #2f354f,
    # #52333f y #6b2058 en el mismo contorno). Migrarlos de uno en uno no llega
    # al 55% que pide el checker; lo que toca es unificar el borde entero.
    todos = a.de.lower() == "todos"
    de = None if todos else tuple(int(a.de[i:i + 2], 16) for i in (0, 2, 4))
    dst = tuple(int(a.a[i:i + 2], 16) for i in (0, 2, 4))

    COPIA.mkdir(parents=True, exist_ok=True)
    for s in a.sprites:
        p = Path(s)
        im = Image.open(p).convert("RGBA")
        arr = np.array(im)
        op = arr[:, :, 3] > OPACO
        if todos:
            es_color = np.ones(op.shape, dtype=bool)
        else:
            es_color = ((arr[:, :, 0] == de[0]) & (arr[:, :, 1] == de[1])
                        & (arr[:, :, 2] == de[2]))
        objetivo = es_color & borde(op)
        dentro = 0 if todos else int((es_color & op & ~borde(op)).sum())
        arr[objetivo] = (*dst, 255)
        print("  %-28s borde recoloreado %4d px | relleno intacto %4d px" % (
            p.name, int(objetivo.sum()), dentro))
        if a.aplicar:
            bak = COPIA / p.name
            if not bak.exists():
                shutil.copy2(p, bak)
            Image.fromarray(arr, "RGBA").save(p)
    if a.aplicar:
        print("\nOBLIGATORIO: godot --headless --import")
    return 0


if __name__ == "__main__":
    sys.exit(main())
