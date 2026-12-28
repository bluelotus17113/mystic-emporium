#!/usr/bin/env python3
"""Rehace los tres items que PixelLab devolvio como 'casita'.

brujula_magica, madera_arcana y arcane_coin eran literalmente el mismo dibujo:
una casa de tejado morado. Es el mismo modo de fallo que ya arreglamos en las
decoraciones de entorno, pero en la carpeta de items, que no se habia auditado
a ojo hasta ahora.

Convencion de items (medida sobre los que estan bien, p.ej. lingote_hierro):
  * lienzo 32x32 y el objeto llena casi todo (bbox tipico 3..30);
  * contorno #21181b — el de la familia items, NO el #2b1b35 del entorno;
  * sin pixeles semitransparentes y SIN sombra de contacto: son iconos de
    inventario, no props apoyados en el suelo;
  * luz arriba-izquierda.

Uso:
    python3 items_arreglo.py            # escribe en staging_items/
    python3 items_arreglo.py --aplicar  # copia a godot/art/sprites/items/
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.expanduser("~/Proyectos/sd-pixel"))

from cozy_all.core import C, hx, outlined, glass_shine  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
JUEGO = os.path.join(RAIZ, "godot", "art", "sprites", "items")
STAGING = os.path.join(os.path.dirname(os.path.abspath(__file__)), "staging_items")
COPIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "originals_items")

OUTLINE = hx("21181b")

OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))
XD, DK, MD, LT, XL = OAK
GOLD_D, GOLD_M, GOLD_L, GOLD_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
PUR_D, PUR_M, PUR_L, PUR_XL = hx("3a2058"), hx("6e3aa0"), hx("9d6dff"), hx("c89bff")
IRON_D, IRON_M, IRON_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
CREAM_M, CREAM_L = hx("e8dcc0"), hx("f4f0e8")
RED_M = hx("d04648")
GLASS_M, GLASS_L = hx("8fa4c4"), hx("cfe0f2")

P = {}


def d(name):
    def deco(fn):
        P[name] = fn
        return fn
    return deco


# ===========================================================================
@d("brujula_magica")
def _brujula(c):
    """Brujula de laton abierta: caja redonda, esfera con rosa de los vientos y
    aguja imantada. El toque 'magica' son las chispas violetas, no un aura que
    tapase el dibujo.
    """
    # caja
    c.disc(15.5, 17, 13.0, 13.0, GOLD_M)
    c.disc(15.5, 17, 11.4, 11.4, GOLD_D)
    c.disc(15.5, 17, 10.2, 10.2, CREAM_M)
    c.disc(12.5, 13.5, 5.0, 4.4, CREAM_L)        # luz arriba-izquierda
    c.ring(15.5, 17, 13.0, 13.0, GOLD_L)
    c.dot(7, 10, GOLD_XL)                        # brillo del laton
    # marcas cardinales
    for dx, dy in ((0, -8), (8, 0), (0, 8), (-8, 0)):
        c.dot(15 + dx, 17 + dy, PUR_D)
    for dx, dy in ((6, -6), (6, 6), (-6, 6), (-6, -6)):
        c.dot(15 + dx, 17 + dy, hx("8a7a6a"))
    # rosa de los vientos: cuatro puntas finas
    for dx, dy in ((0, -6), (6, 0), (0, 6), (-6, 0)):
        c.line(15, 17, 15 + dx, 17 + dy, hx("b8a890"))
    # aguja: mitad roja al norte, mitad clara al sur
    c.line(15, 17, 19, 11, RED_M)
    c.line(16, 17, 20, 11, hx("9c3038"))
    c.line(15, 17, 11, 23, hx("d8dce8"))
    c.dot(15, 17, GOLD_D)
    c.dot(16, 17, GOLD_M)
    # bisagra y anilla arriba
    c.rect(13, 2, 18, 4, GOLD_M)
    c.row(13, 18, 2, GOLD_XL)
    c.ring(15.5, 1, 2.4, 1.8, GOLD_M)
    # chispas arcanas
    c.dot(4, 6, PUR_L)
    c.dot(27, 8, PUR_XL)
    c.dot(25, 27, PUR_L)


@d("madera_arcana")
def _madera(c):
    """Haz de tres leños atados con cuerda: se ven los ANILLOS de la testa, que
    es lo que dice 'madera cortada'. Las vetas rúnicas violetas la hacen arcana.
    """
    # tres leños apilados, el de arriba centrado
    for x0, y0, x1, y1 in ((2, 14, 17, 24), (14, 16, 29, 26), (7, 3, 22, 13)):
        c.rect(x0, y0, x1, y1, MD)
        c.row(x0, x1, y0, LT)                    # canto iluminado
        c.row(x0, x1, y1, XD)
        for y in range(y0 + 2, y1, 3):           # corteza
            c.row(x0 + 1, x1 - 1, y, DK)
        # testa con anillos, en el extremo IZQUIERDO de cada leño
        cx, cy = x0 + 3, (y0 + y1) // 2
        ry = (y1 - y0) / 2.0
        c.disc(cx, cy, 3.4, ry, LT)
        c.disc(cx, cy, 2.4, ry * 0.7, MD)
        c.disc(cx, cy, 1.3, ry * 0.4, DK)
        c.dot(cx - 1, cy - 1, XL)
    # runas grabadas que brillan
    for x, y in ((11, 7), (14, 9), (18, 6), (6, 19), (21, 21), (25, 19)):
        c.dot(x, y, PUR_L)
        c.dot(x + 1, y + 1, PUR_M)
    # cuerda que ata el haz
    c.col(12, 3, 26, hx("8a6a3a"))
    c.col(13, 3, 26, hx("6a4e28"))
    for y in range(4, 26, 3):
        c.dot(12, y, hx("b09050"))


@d("arcane_coin")
def _moneda(c):
    """UNA moneda grande con un ojo rúnico acuñado, y el canto de otras dos
    asomando por debajo.

    El primer intento apilaba tres discos grandes solapados y la silueta salia
    con dos orejas: a 32x32 no hay sitio para tres circulos. Aqui manda una
    sola, y la 'pila' se sugiere con dos franjas de canto abajo, que ademas es
    frontal puro.
    """
    # canto de las dos de abajo: franjas planas, no discos
    for y, tono in ((27, GOLD_D), (24, GOLD_M)):
        c.row(6, 25, y, tono)
        c.row(7, 24, y + 1, GOLD_D)
        c.dot(6, y, GOLD_L)
    # moneda principal
    c.disc(16, 15, 13.0, 13.0, GOLD_D)           # canto
    c.disc(16, 14, 12.0, 12.0, GOLD_M)           # cara
    c.disc(12, 10, 6.4, 5.6, GOLD_L)             # luz arriba-izquierda
    c.ring(16, 14, 12.0, 12.0, GOLD_XL)
    c.ring(16, 14, 9.4, 9.4, GOLD_D)             # orla interior
    # ojo runico: almendra + iris
    c.disc(16, 14, 7.0, 4.0, GOLD_D)
    c.disc(16, 14, 5.8, 3.0, GOLD_XL)
    c.disc(16, 14, 2.8, 2.8, PUR_M)
    c.disc(16, 14, 1.5, 1.5, PUR_XL)
    c.dot(15, 13, hx("f0e8ff"))
    for dx in (-8, -5, 5, 8):                    # pestañas radiales
        c.dot(16 + dx, 14 - 5 + abs(dx) // 3, GOLD_D)
        c.dot(16 + dx, 14 + 5 - abs(dx) // 3, GOLD_D)
    c.dot(8, 6, GOLD_XL)                         # destello del oro
    # chispas arcanas
    c.dot(28, 4, PUR_L)
    c.dot(3, 20, PUR_XL)


def main():
    aplicar = "--aplicar" in sys.argv
    os.makedirs(STAGING, exist_ok=True)
    os.makedirs(COPIA, exist_ok=True)
    for name, fn in sorted(P.items()):
        c = C(32, 32)
        fn(c)
        im = outlined(c, OUTLINE)
        dst = os.path.join(STAGING, name + ".png")
        im.save(dst)
        bb = im.split()[3].point(lambda v: 255 if v > 100 else 0).getbbox()
        print("  ok  %-18s 32x32  bbox %s -> %s" % (name, bb, dst))
        if aplicar:
            juego = os.path.join(JUEGO, name + ".png")
            bak = os.path.join(COPIA, name + ".png")
            if os.path.exists(juego) and not os.path.exists(bak):
                shutil.copy2(juego, bak)
            shutil.copy2(dst, juego)
    if aplicar:
        print("\nOBLIGATORIO: godot --headless --import")
    return 0


if __name__ == "__main__":
    sys.exit(main())
