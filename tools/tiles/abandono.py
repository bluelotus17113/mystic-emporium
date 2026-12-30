#!/usr/bin/env python3
"""La tienda antes de abrirla: telaraña, montón de polvo y la sábana del mostrador.

    python3 tools/tiles/abandono.py
"""
import pathlib
from math import cos, pi, sin

from PIL import Image, ImageDraw

SALE = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/environment"
L, G1, G2, G3 = "#2b1b35", "#a3a7c2", "#dfe0e8", "#f5ffe8"


def telarana(n=30):
    """De esquina: el centro es el píxel (0, 0) y los hilos van hacia abajo y a la derecha."""
    im = Image.new("RGBA", (n, n)); d = ImageDraw.Draw(im)
    rayos = [(i * pi / 10, n - 2 - (i % 2) * 5) for i in range(6)]
    for a, r in rayos:
        d.line([(0, 0), (round(r * cos(a)), round(r * sin(a)))], fill=G1)
    for k in (7, 13, 19, 24):
        for (a, r), (b, s) in zip(rayos, rayos[1:]):
            if k > min(r, s):
                continue
            m = (a + b) / 2                       # el hilo cuelga hacia el centro
            p = [(round(q * cos(t)), round(q * sin(t))) for t, q in ((a, k), (m, k * .86), (b, k))]
            d.line(p, fill=G2 if k < 20 else G1)
    return im


def polvo():
    im = Image.new("RGBA", (22, 9)); d = ImageDraw.Draw(im)
    d.ellipse((1, 3, 14, 12), fill=G1, outline=L); d.ellipse((10, 5, 20, 12), fill=G1, outline=L)
    d.rectangle((11, 6, 13, 8), fill=G1)
    d.line((4, 5, 9, 4), fill=G2); d.line((13, 7, 16, 6), fill=G2); d.point([(7, 7), (17, 8), (3, 8)], fill=G2)
    d.line((1, 8, 20, 8), fill=L)
    d.point([(0, 8), (21, 8)], fill=L)
    return im


def sabana(w=44, h=27):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    bajo = [h - 1 - (1, 0, 0, 1, 2, 2, 1, 0, 0, 0, 1, 2, 1, 0, 1)[x % 15] for x in range(w)]
    for x in range(w):
        alto = 2 if 1 < x < w - 2 else 4
        for y in range(alto, bajo[x] + 1):
            pliegue = (x * 2 + y // 5) % 11
            c = G3 if y < 8 else G1 if pliegue in (0, 1) else G2 if pliegue in (2, 3, 4, 5) else G3
            im.putpixel((x, y), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    d.line((2, 8, w - 3, 8), fill=G2)
    s = im.getchannel("A").load(); o = im.copy()
    for x in range(w):
        for y in range(h):
            if s[x, y] and any(not (0 <= a < w and 0 <= b < h) or not s[a, b] for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                o.putpixel((x, y), (0x2b, 0x1b, 0x35, 255))
    return o


if __name__ == "__main__":
    for n, f in (("telarana", telarana), ("polvo", polvo), ("sabana", sabana)):
        f().save(SALE / f"abandono_{n}.png")
