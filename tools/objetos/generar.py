#!/usr/bin/env python3
"""Genera estaciones, muebles, decoración, nodos y parcelas.

    python3 tools/objetos/generar.py [--salida DIR] [nombre …]

Cada sprite conserva su tamaño y la fila de los pies (medidas.json, sacadas de los
originales), así que el juego no nota el cambio. Para retocar algo se cambia su ficha.
"""
import argparse
import json
import os
import pathlib
from multiprocessing import Pool

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from PIL import Image

import estaciones as est
from decoracion import DECO
import iconos_mas  # noqa: F401  (completa ICONOS)
import peces  # noqa: F401  (completa ICONOS)
import isla  # noqa: F401  (completa ICONOS y PATIO)
import recuerdos  # noqa: F401  (completa DECO)
from iconos import ICONOS
from nodos import NODOS, PARCELAS, parcela
from patio import PATIO, pajaro
from planos import PLANOS

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
MED = json.loads((AQUI / "medidas.json").read_text())

SUELTOS = {"cauldron": est.caldero, "forge": est.forja, "desk": est.escritorio, "bookshelf": est.estanteria,
           "chest": est.cofre, "spellbook": est.grimorio, "enchanting": est.encantar, "summoning": est.circulo, "observatory": est.observatorio}
SUELTOS |= {f"customer_chair_{d}": (lambda d=d: est.silla(d)) for d in ("down", "up", "left", "right")}
SUELTOS |= {f"decoration_{n}": f for n, f in DECO.items()}
SUELTOS |= {f"{n}_node": f for n, f in NODOS.items()}
TIRAS = {"cauldron_anim": est.caldero, "forge_anim": est.forja, "summoning_anim": est.circulo, "observatory_anim": est.observatorio}


# punto a punto: la manta de la siesta y el té de hacer las paces (se dibujan al doble)
LABRADOS = {
    "manta": ["..kkkkkkkkkk..", ".kmmymmmmymmk.", "kmmmymmmmymmmk", "krrryrrrryrrrk", "kmmmymmmmymmmk", "kmmmymmmmymmmk",
              "krrryrrrryrrrk", "kmmmymmmmymmmk", "kyyyyyyyyyyyyk", "kmrmrmrmrmrmrk", ".kkkkkkkkkkkk."],
    "taza_te": [".kkkkk..", "kttttkk.", "kcccckbk", "kbccckk.", "kbccck..", ".kkkk..."],
}


def patio(n):
    if n == "bird_fly":
        t, s = [], None
        for f in range(4):
            o = pajaro(f); a = o.pinta(24, 24, 19, s=s or .56); s = o.escala
            t.append(a.repeat(2, 0).repeat(2, 1))
        return np.hstack(t)
    if n == "butterfly":                             # dos fotogramas de 8x8
        F = ["kk...kk.", "kabkbak.", "kaakaak.", ".kakak..", ".kbkbk..", "..k.k...", "........", "........"], \
            ["........", ".kk.kk..", ".kakak..", ".kakak..", ".kbkbk..", "..kkk...", "........", "........"]
        C = {"k": (43, 27, 53, 255), "a": (255, 137, 51, 255), "b": (253, 240, 184, 255), ".": (0, 0, 0, 0)}
        return np.hstack([np.array([[C[c] for c in f] for f in q], np.uint8) for q in F])
    if n in LABRADOS:
        C = {"k": "2b1b35", "r": "a02b63", "m": "d1477a", "y": "fbd080", "c": "f2dcb4", "b": "fffbe8", "t": "b0603a"}
        return np.array([[(*bytes.fromhex(C[c]), 255) if c in C else (0,) * 4 for c in f] for f in LABRADOS[n]], np.uint8)
    g, _, w, h, base, ancho, alto, k = PATIO[n]
    return g().pinta(w // k, h // k, base // k, ancho=ancho / k, alto=alto / k).repeat(k, 0).repeat(k, 1)


def icono(g, lado=32):
    """Centrado y con el mismo cuerpo que los demás iconos: 25 px de 32, o 15 de 16 para el mundo."""
    o = g(); a = o.pinta(64, 64, 50, s=1.)
    y, x = np.where(a[..., 3] > 0)
    s = (25 if lado == 32 else 13.4) / max(np.ptp(y), np.ptp(x))
    a = g().pinta(64, 64, 50, s=s)
    y, x = np.where(a[..., 3] > 0)
    y0, x0 = (y.min() + y.max() + 1) // 2 - lado // 2, (x.min() + x.max() + 1) // 2 - lado // 2
    return a[y0:y0 + lado, x0:x0 + lado]


# nombre -> carpeta de lo que no sale de medidas.json
OTROS = {n: v[1] for n, v in PATIO.items()} | {"bird_fly": "environment", "butterfly": "environment"} | dict.fromkeys(LABRADOS, "environment")
OTROS |= {f"decoration_{n}": "environment" for n in PLANOS} | {f"items/{n}": "items" for n in ICONOS}
OTROS |= {f"mini/{n}": "items/mini" for n in ICONOS}          # los que se ven en el mundo, al doble


# Aspecto de nivel 3 y de nivel 5: misma escala y 32 px más de lienzo (16 por lado).
MEJORES = {"cauldron_anim": est.caldero_mejor, "forge_anim": est.forja_mejor, "desk": est.escritorio_mejor,
           "enchanting": est.encantar, "summoning_anim": est.circulo_mejor, "observatory_anim": est.observatorio_mejor}


def mejorada(n, g):
    w, h, base, ancho, alto = MED[n]
    o = (TIRAS.get(n) or SUELTOS[n])(); o.pinta(w, h, base, ancho=ancho, alto=alto)
    return np.hstack([MEJORES[n](g, f).pinta(w + 32, h + 32, base + 16 + 3 * (g == 2 and n not in ("desk", "forge_anim")), s=o.escala) for f in range(6 if n in TIRAS else 1)])


def uno(n):
    if n[:-2] in MEJORES:
        return n, mejorada(n[:-2], int(n[-1]))
    if n.startswith("items/"):
        return n, icono(ICONOS[n[6:]])
    if n.startswith("mini/"):
        return n, icono(ICONOS[n[5:]], 16)
    if n[11:] in PLANOS and n in OTROS:
        g, w, h = PLANOS[n[11:]]
        return n, g().c
    if n in OTROS:
        return n, patio(n)
    w, h, base, ancho, alto = MED[n]
    if n in SUELTOS:
        return n, SUELTOS[n]().pinta(w, h, base, ancho=ancho, alto=alto)
    if n in TIRAS:                                   # misma escala en los seis fotogramas
        t, s = [], None
        for f in range(6):
            o = TIRAS[n](f); t.append(o.pinta(w, h, base, s=s, ancho=ancho, alto=alto)); s = o.escala
        return n, np.hstack(t)
    planta = PARCELAS[n[5:-5]]
    suelo = parcela().pinta(40, 40, 38, ancho=38, alto=38)
    t = [suelo]
    adulto = planta(); adulto.pinta(40, 40, 33, ancho=33, alto=33)
    for k in (.3, .48, .66, .83, 1):                 # del brote al adulto, siempre a más
        p = planta().pinta(40, 40, 33, s=adulto.escala * k * (.8 if n == "plot_iron_anim" else 1))
        c = suelo.copy(); a = p[..., 3:] / 255
        c[..., :3] = (c[..., :3] * (1 - a) + p[..., :3] * a).astype(np.uint8); c[..., 3] = np.maximum(c[..., 3], p[..., 3])
        t.append(c)
    return n, np.hstack(t)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=pathlib.Path, default=RAIZ / "godot/art/sprites", help="carpeta sprites")
    p.add_argument("nombres", nargs="*")
    o = p.parse_args()
    todos = [*SUELTOS, *TIRAS, *(f"{n}_{g}" for n in MEJORES for g in (1, 2)), *(f"plot_{n}_anim" for n in PARCELAS), *OTROS]
    for c in ("environment", "minish_objects", "items/mini"):
        (o.salida / c).mkdir(parents=True, exist_ok=True)
    malos = []
    with Pool(max(1, (os.cpu_count() or 4) - 4)) as po:
        for n, a in po.imap_unordered(uno, [n for n in todos if not o.nombres or n in o.nombres]):
            f = o.salida / OTROS.get(n, "environment") / f"{n.split('/')[-1]}.png"
            Image.fromarray(a).save(f, optimize=True)
            if n.startswith("siege_"):
                Image.fromarray(a).save(f.with_name(f"{n}_icon.png"), optimize=True)
            w, h = MED[n][:2] if n in MED else (a.shape[1], a.shape[0])
            s = np.where(a[:, :w, 3] > 200)
            if a.shape[0] != h or len(s[0]) < 20:
                malos.append(n)
    print(len(todos) if not o.nombres else len(o.nombres), "objetos;", "sin problemas" if not malos else f"REVISAR {malos}")


if __name__ == "__main__":
    main()
