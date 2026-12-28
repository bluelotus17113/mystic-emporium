#!/usr/bin/env python3
"""Genera rediseños a STAGING. Nunca escribe en godot/art/.

    python3 art_sources/redesign/build.py <nombre> [<nombre>...]
    python3 art_sources/redesign/build.py --all

La integracion al juego es una decision del usuario, no de este script: para eso
esta integrate.py, que solo corre cuando el usuario aprueba.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

import props

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GAME = os.path.join(ROOT, "godot", "art", "sprites", "environment")
STAGING = os.path.join(os.path.dirname(os.path.abspath(__file__)), "staging")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    props.load_modules()
    names = sorted(props.P) if args[0] == "--all" else args

    os.makedirs(STAGING, exist_ok=True)
    rc = 0
    for name in names:
        if name not in props.P:
            print("  ERROR  %-30s no esta registrado en props.py" % name)
            rc = 1
            continue
        im = props.build(name)

        # El tamaño lo manda el original: cambiarlo obliga a tocar la escena
        # (region AtlasTexture + colision + escala) en el mismo commit.
        ref = os.path.join(GAME, name + ".png")
        if os.path.exists(ref):
            rs = Image.open(ref).size
            if rs != im.size:
                print("  ERROR  %-30s tamaño %s != original %s" % (name, im.size, rs))
                rc = 1
                continue

        dst = os.path.join(STAGING, name + ".png")
        im.save(dst)
        print("  ok     %-30s %dx%d -> %s" % (name, im.width, im.height, dst))
    return rc


if __name__ == "__main__":
    sys.exit(main())
