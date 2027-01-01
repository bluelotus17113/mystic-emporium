#!/usr/bin/env python3
"""Genera todas las hojas de personaje y comprueba que ninguna sale mal.

    python3 tools/personajes/generar.py [--salida DIR] [nombre ...]

Sin --salida escribe en godot/art/sprites/characters. Después hay que reimportar:
    godot --headless --path godot --import
"""
import argparse
import os
import pathlib
from multiprocessing import Pool

import numpy as np
from PIL import Image

import criaturas
import fauna
import fichas
import motor

DEST = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/characters"


def revisar(nombre, a):
    """Un dibujo cortado se nota en que llega al borde de la celda sin contorno."""
    linea, mal = np.array(motor.hx(motor.LINEA)), []
    k = a.shape[0] if nombre.startswith("ogre_") else 64      # los ogros van cada uno en su lienzo
    for fy in range(0, a.shape[0], k):
        for fx in range(0, a.shape[1], k):
            c = a[fy:fy + k, fx:fx + k]
            for lado, b in (("arriba", c[0]), ("abajo", c[-1]), ("izq", c[:, 0]), ("der", c[:, -1])):
                if ((b[:, 3] > 0) & (b[:, :3] != linea).any(1)).any():
                    mal.append(f"{nombre} fila {fy // k} col {fx // k}: cortado {lado}")
    return mal


def tarea(t):
    nombre, F, tipo = t
    if tipo == "criatura":
        a = {**criaturas.HOJAS, **fauna.HOJAS}[nombre]()
        return {nombre: a}, revisar(nombre, a)
    hoja = motor.hoja(F, 8 if tipo != "npc" else 4)
    if tipo != "npc":
        out = {nombre: hoja}
        if tipo == "maga":
            out[f"{nombre}_sit"] = motor.compania(F)
            out[f"{nombre}_oficio"] = motor.oficio(F)
        cual = {"duende_anim": "recoge", "lenador_anim": "hacha", "golem_anim": "puno"}.get(nombre)
        if cual:
            out[nombre.replace("anim", "faena")] = motor.faena(F, cual)
        if nombre == "apprentice_anim":
            out["apprentice_estudio"] = motor.estudio(F)
        if nombre == "golem_anim":
            out["golem"] = hoja[:64, :64]
    else:
        ficha = np.zeros((48, 32, 4), np.uint8)       # la suelta de 32x48, sin doblar
        ficha[14:46] = hoja[:64:2, :64:2]
        out = {f"{nombre}_anim": hoja, f"{nombre}_64": hoja[:64, :64], f"{nombre}_sit": motor.sentado(F), nombre: ficha}
    return out, [m for n, a in out.items() if n != nombre or tipo != "npc" for m in revisar(n, a)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", type=pathlib.Path, default=DEST)
    ap.add_argument("nombres", nargs="*")
    o = ap.parse_args()
    T = [("protagonist_anim", fichas.MAGA, "maga")]
    T += [(f"protagonist_outfit_{k}", F, "maga") for k, F in fichas.TRAJES.items()]
    T += [(f"{k}_anim", F, "ayudante") for k, F in fichas.AYUDANTES.items()]
    T += [(f"npc_{k}", F, "npc") for k, F in fichas.NPCS.items()]
    T += [(k, None, "criatura") for k in [*criaturas.HOJAS, *fauna.HOJAS]]
    if o.nombres:
        T = [t for t in T if any(n in t[0] for n in o.nombres)]
    o.salida.mkdir(parents=True, exist_ok=True)
    n, mal = 0, []
    with Pool(max(1, (os.cpu_count() or 4) - 4)) as p:
        for out, m in p.imap_unordered(tarea, T, chunksize=1):
            mal += m
            for nombre, a in out.items():
                Image.fromarray(a).save(o.salida / f"{nombre}.png")
                n += 1
    print(f"{len(T)} personajes, {n} ficheros en {o.salida}")
    print("\n".join(sorted(mal)) or "ningún fotograma cortado")
    raise SystemExit(bool(mal))


if __name__ == "__main__":
    main()
