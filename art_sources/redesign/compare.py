#!/usr/bin/env python3
"""Hoja de aprobacion: ANTES / DESPUES / como se ve jugando (x2).

    python3 art_sources/redesign/compare.py <nombre> [...]  -> COMPARATIVA_<lote>.png

Es la imagen que ve el usuario para decidir si se integra o no.
"""
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GAME = os.path.join(ROOT, "godot", "art", "sprites", "environment")
STAGING = os.path.join(os.path.dirname(os.path.abspath(__file__)), "staging")

Z = 7                      # zoom de inspeccion
BG = (26, 21, 34, 255)
FG = (238, 232, 248, 255)
DIM = (152, 142, 178, 255)
LINE = (78, 60, 108, 255)


def cell(im, box_w, box_h, zoom):
    canvas = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    if im is None:
        return canvas
    r = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
    canvas.alpha_composite(r, ((box_w - r.width) // 2, (box_h - r.height) // 2))
    return canvas


def main():
    names = sys.argv[1:]
    if not names:
        print(__doc__)
        return 2

    pairs = []
    for n in names:
        a = os.path.join(GAME, n + ".png")
        b = os.path.join(STAGING, n + ".png")
        if not os.path.exists(b):
            print("  aviso: sin rediseño en staging:", n)
            continue
        pairs.append((n,
                      Image.open(a).convert("RGBA") if os.path.exists(a) else None,
                      Image.open(b).convert("RGBA")))
    if not pairs:
        print("nada que comparar")
        return 1

    mw = max(max(i.width for i in (a, b) if i) for _, a, b in pairs)
    mh = max(max(i.height for i in (a, b) if i) for _, a, b in pairs)
    cw, ch = mw * Z + 24, mh * Z + 20
    row_h = ch + 34
    W = cw * 2 + mw * 2 + 60
    sheet = Image.new("RGBA", (W, row_h * len(pairs) + 44), BG)
    dr = ImageDraw.Draw(sheet)

    dr.text((16, 12), "ANTES  (en el juego)", fill=DIM)
    dr.text((16 + cw, 12), "DESPUES  (staging)", fill=DIM)
    dr.text((16 + cw * 2, 12), "x2 = como se ve jugando", fill=DIM)

    for i, (n, a, b) in enumerate(pairs):
        y = 44 + i * row_h
        dr.text((16, y), n.replace("decoration_", ""), fill=FG)
        dr.line([(0, y - 8), (W, y - 8)], fill=LINE)
        sheet.alpha_composite(cell(a, cw, ch, Z), (0, y + 16))
        sheet.alpha_composite(cell(b, cw, ch, Z), (cw, y + 16))
        sheet.alpha_composite(cell(b, mw * 2 + 60, ch, 2), (cw * 2, y + 16))

    tag = names[0] if len(names) == 1 else "lote%d" % len(pairs)
    out = os.path.join(ROOT, "COMPARATIVA_%s.png" % tag)
    sheet.save(out)
    print(out, sheet.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
