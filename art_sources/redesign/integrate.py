#!/usr/bin/env python3
"""Integra al juego los sprites APROBADOS por el usuario. Paso manual a proposito.

    python3 art_sources/redesign/integrate.py <nombre> [...]

Guarda el original en originals/ antes de sobrescribir (una sola vez, para que
re-integrar no destruya la copia buena) y recuerda el reimport de Godot, sin el
cual el juego sigue mostrando el cache viejo.
"""
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GAME = os.path.join(ROOT, "godot", "art", "sprites", "environment")
HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.join(HERE, "staging")
ORIGINALS = os.path.join(HERE, "originals")


def main():
    names = sys.argv[1:]
    if not names:
        print(__doc__)
        return 2
    os.makedirs(ORIGINALS, exist_ok=True)
    done = 0
    for n in names:
        src = os.path.join(STAGING, n + ".png")
        dst = os.path.join(GAME, n + ".png")
        if not os.path.exists(src):
            print("  ERROR  sin rediseño en staging:", n)
            continue
        bak = os.path.join(ORIGINALS, n + ".png")
        if os.path.exists(dst) and not os.path.exists(bak):
            shutil.copy2(dst, bak)
        shutil.copy2(src, dst)
        print("  ok     %s" % n)
        done += 1
    if done:
        print("\nAhora, obligatorio (si no, el juego muestra el cache viejo):")
        print("  cd %s/godot && godot --headless --import --path ." % ROOT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
