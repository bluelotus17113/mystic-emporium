#!/usr/bin/env python3
"""Icono, versión a una tinta y portada de cada propuesta.   python3 tools/marca/variantes.py DESTINO ESCENA.png"""
import pathlib
import sys

import numpy as np
from PIL import Image

from logos import guarda, h, logos


VACIO = dict(caldero="2b1b35 5a3aa8 d8c8ff", tienda="2b1b35 5a3aa8", farol="2b1b35 3c2f74 5a3f9e a88cff", puerta="241c33",
             sombrero="2b1b35 4b3190 2a2054 f08ab0 d1477a 8c2a5c", villa="2b1b35 5a3aa8 4a3a78 3c2f66 30254f ffd98a f0c070")


def una_tinta(a, c, vacio):
    """Una sola tinta: se vacían el contorno, el canto y los huecos de cada dibujo."""
    b = np.zeros_like(a); m = a[..., 3] > 0
    for v in vacio.split():
        m &= (a != h(v)).any(-1)
    b[m] = h(c); return b


def icono(s, fondo, luz, n=64):
    """Casilla de la interfaz del juego: esquina cortada, filo claro arriba."""
    f = np.zeros((n, n, 4), np.uint8); f[:] = h(fondo)
    f[1:3] = h(luz); f[:, :1] = f[:, -1:] = f[:1] = f[-1:] = h("14101b")
    for i in range(3):
        for j in range(3 - i):
            for y, x in ((i, j), (i, n - 1 - j), (n - 1 - i, j), (n - 1 - i, n - 1 - j)): f[y, x] = 0
    m = s[..., 3] > 0; al, w = s.shape[:2]; y, x = (n - al) // 2 + 1, (n - w) // 2
    f[y:y + al, x:x + w][m] = s[m]; return f


if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]); L = logos()
    fondos = dict(caldero=("241c33", "403456"), tienda=("3c2f74", "6a55b0"), sombrero=("f2c978", "fff0b8"), farol=("1d1630", "403456"), puerta=("241c33", "403456"), villa=("2a2054", "4b3d86"))
    for n, (s, l) in L.items():
        if n == "villa":
            q = s[:, 32:80][:64]; i = np.zeros((56, 64, 4), np.uint8); i[:] = s[6:62, 24:88]
            ic = icono(i, *fondos[n]); ic[61:63, 3:61] = h("2a2054")
        else:
            ic = icono(s, *fondos[n])
        guarda(ic, d / f"{n}_icono.png", 8)
        guarda(una_tinta(l, "ffffff", VACIO[n]), d / f"{n}_blanco.png", 8); guarda(una_tinta(l, "2b1b35", VACIO[n]), d / f"{n}_tinta.png", 8)
    # portadas: los tejados de noche y la maga del juego
    UI = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/ui"
    cielo = Image.open(UI / "episodios/tejado.png").convert("RGBA")
    maga = Image.open(UI / "maga/cuerpo.png").convert("RGBA").crop((0, 0, 260, 308))
    for n, (s, l) in L.items():
        p = cielo.crop((0, 30, 640, 330)); lo = Image.fromarray(l)
        lo = lo.resize((lo.width * 2, lo.height * 2), 0)
        if n == "farol":
            p.alpha_composite(lo, ((640 - lo.width) // 2, 90))
        else:
            p.alpha_composite(maga, (374, 18)); p.alpha_composite(lo, ((376 - lo.width) // 2, max(8, (228 - lo.height) // 2)))
        p.resize((1280, 600), 0).convert("RGB").save(d / f"{n}_portada.png", optimize=True)
    # aplicaciones de la recomendada
    lo = Image.fromarray(L["tienda"][1])
    f = Image.new("RGBA", (300, 450), cielo.getpixel((5, 2))); f.paste(cielo.crop((172, 0, 472, 330)), (0, 120))
    az = np.random.default_rng(7)
    for x, y in zip(az.integers(4, 296, 26), az.integers(4, 118, 26)):
        f.putpixel((int(x), int(y)), (168, 140, 255, 255))
    f.alpha_composite(lo.resize((226, 134), 0), (37, 14)); f.alpha_composite(maga, (20, 148))
    f.resize((600, 900), 0).convert("RGB").save(d / "vertical.png", optimize=True)
    m = Image.open(sys.argv[2]).convert("RGBA"); m.paste(m.getpixel((430, 275)), (430, 215, 850, 285))
    m.alpha_composite(lo.resize((339, 201), 0), (471, 66)); m.convert("RGB").save(d / "menu.png", optimize=True)
