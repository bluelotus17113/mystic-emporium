#!/usr/bin/env python3
"""Rediseños de props de Mystic Emporium — vista FRONTAL segun Guia_Estilo.

Un `@d("nombre", w, h)` por sprite. El tamaño DEBE coincidir con el PNG original
que hay en godot/art/sprites/environment/ (build.py lo verifica y aborta si no).

Se reutiliza el canvas de ~/Proyectos/sd-pixel/cozy_all/core.py (dot/row/col/rect/
frame/disc/ring/line/tri/dither + wood_fill/stone_fill/glass_shine) para no
inventar un motor de dibujo nuevo.

OJO: cozy_all/env_dec*.py esta OBSOLETO — ninguno de sus 131 sprites coincide ya
con lo que hay en el juego (los props se rehicieron el 16-17 jul con PixelLab).
Se usa su canvas, NO sus funciones de dibujo.
"""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/Proyectos/sd-pixel"))

from cozy_all.core import (  # noqa: E402
    C, hx, outlined, wood_fill, stone_fill, glass_shine,
)

# Contorno del set. Los 16 sprites ya aprobados (torretas de asedio, forja, desk)
# usan #2b1b35; es el valor por defecto de core.outlined().
OUTLINE = hx("2b1b35")

P = {}


def d(name, w, h):
    """Registra el dibujante de un sprite."""
    def deco(fn):
        P[name] = (w, h, fn)
        return fn
    return deco


def shadow(*_args, **_kw):
    """NO-OP. No dibujes la sombra: la pone build() sola.

    Se conserva para que los modulos antiguos sigan importando, pero ignora sus
    argumentos a proposito. Dos motivos:

    1. `outlined()` considera silueta CUALQUIER alpha>0 (`255 if v > 0`), asi que
       una elipse pintada en el lienzo del objeto salia cercada por un anillo
       opaco de #2b1b35 y el mueble parecia montado sobre un zocalo de piedra.
    2. Con tres agentes en paralelo salieron tres elipses distintas (ry 0.6 / 1 /
       ancha) y el mobiliario apoyaba a alturas aparentes distintas en la misma
       habitacion.

    build() la deriva de la huella real del objeto, igual para todos.
    """


# Props de PARED: no apoyan en el suelo, asi que no llevan elipse de contacto
# (su sombra proyectada bajo la balda la dibuja su propia funcion).
WALL_PROPS = {
    "decoration_wall_shelf_books",
    "decoration_wall_lamp",
    "decoration_wall_clock_pendulum",
    "decoration_pennant",
}


def _footprint(img):
    """Extension horizontal donde el objeto toca el suelo, y la fila de apoyo.

    Se toman las 3 filas mas bajas con pixeles opacos: en una mesa son las patas,
    en un armario el zocalo. Es la huella real, no el ancho maximo del mueble.
    """
    w, h = img.size
    px = img.load()
    rows = [y for y in range(h) if any(px[x, y][3] > 200 for x in range(w))]
    if not rows:
        return None
    base = rows[-1]
    xs = [x for y in rows[-3:] for x in range(w) if px[x, y][3] > 200]
    return min(xs), max(xs), base


def build(name):
    """Dibuja el prop y le compone DEBAJO una sombra de contacto uniforme.

    La sombra la pone build(), no cada sprite: los tres rediseñadores en paralelo
    eligieron tres elipses distintas (ry 0.6 / 1 / ancha) y el mobiliario acababa
    apoyando a alturas aparentes distintas dentro de la misma habitacion. Una sola
    regla derivada de la huella del objeto los deja coherentes.
    """
    w, h, fn = P[name]
    c = C(w, h)
    fn(c)
    obj = outlined(c, OUTLINE)          # contorno SOLO del objeto
    if name in WALL_PROPS:
        return obj

    fp = _footprint(obj)
    if fp is None:
        return obj
    x0, x1, base = fp
    cx = (x0 + x1) / 2.0
    rx = (x1 - x0 + 1) / 2.0 * 1.12     # sangra un poco por fuera de la huella
    s = C(w, h)
    s.disc(cx, min(base, h - 1), rx, 1.3, (OUTLINE[0], OUTLINE[1], OUTLINE[2], 90))
    s.im.alpha_composite(obj)
    return s.im


def load_modules():
    """Importa todos los props_*.py de esta carpeta.

    Cada agente rediseñador escribe en SU propio modulo (props_mesas.py,
    props_muebles.py, ...) para que varios puedan trabajar en paralelo sin
    pisarse el mismo fichero. Al importarse, sus @d se registran en P.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    for fn in sorted(os.listdir(here)):
        if fn.startswith("props_") and fn.endswith(".py"):
            __import__(fn[:-3])


# ===========================================================================
# Los rediseños viven en props_<grupo>.py — los escribe el sprite-redesigner.
# ===========================================================================
