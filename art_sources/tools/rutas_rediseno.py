#!/usr/bin/env python3
"""Reparto de los 58 objetos de factura pobre entre las dos rutas de redibujo.

El criterio NO es solo "curvo vs recto". Manda esto, en orden:

  1. TAPA HORIZONTAL -> codigo, obligatorio. Da igual la forma: PixelLab siempre
     le dibuja la cara superior a un objeto con superficie plana arriba, y eso
     rompe la regla de perspectiva del contrato. Probado con cuatro recetas
     distintas; init_image tampoco lo salva porque hereda el escorzo del origen.
  2. ORGANICO -> PixelLab. Siluetas irregulares (plantas, setas, piedras, tela,
     bichos). El DSL de rectangulos y discos de cozy_all es justo lo que peor
     las dibuja: por eso salieron manchas.
  3. GEOMETRICO -> codigo. Simetria, lineas rectas, piezas repetidas. El codigo
     las clava, sale gratis y es regenerable.

Uso:  python3 rutas_rediseno.py            # imprime el reparto
      python3 rutas_rediseno.py --json f   # lo vuelca para el pipeline
"""
import argparse
import json
from pathlib import Path

# (nombre, ruta, motivo)
TAPA = [
    ("bird_bath", "pila de agua: cuenco abierto visto desde arriba"),
    ("birdfeeder", "bandeja horizontal bajo el tejadillo"),
    ("birdhouse", "tejado a dos aguas + repisa frontal"),
    ("brazier", "cuenco de brasas abierto"),
    ("fountain", "pilones escalonados, todos con lamina de agua"),
    ("garden_pond", "lamina de agua = superficie horizontal pura"),
    ("stone_path", "losas tumbadas en el suelo"),
    ("wishing_well", "brocal circular abierto"),
]

ORGANICO = [
    ("bonsai", "copa irregular y tronco retorcido"),
    ("crystal_ball", "esfera con degradado y reflejo"),
    ("crystal_cluster", "prismas irregulares"),
    ("dreamcatcher", "red tejida + plumas"),
    ("flower_pot", "la planta manda sobre la maceta"),
    ("fruit_bowl", "fruta apilada, formas blandas"),
    ("garden_gnome", "figura con cara: es un personaje diminuto"),
    ("hammock", "tela colgando en curva catenaria"),
    ("log_stump", "corteza y anillos de madera"),
    ("meteor_crater", "roca astillada, borde irregular"),
    ("mortar_pestle", "cuenco de piedra torneado"),
    ("mushroom", "sombrero organico con motas"),
    ("plant", "hojas sueltas en abanico"),
    ("pumpkin", "gajos curvos"),
    ("skull_trophy", "craneo: anatomia, nada de rectas"),
    ("soul_bowl", "cuenco + voluta de espiritu"),
    ("stone_cairn", "piedras apiladas, ninguna igual"),
    ("teapot", "panza curva + pitorro"),
    ("witch_hat", "fieltro blando con ala doblada"),
    ("butterfly_jar", "el tarro es simple pero las mariposas no"),
]

GEOMETRICO = [
    ("arrow_marker", "flecha sobre poste"),
    ("bell_service", "campana + base, simetria de revolucion"),
    ("business_card_holder", "bandeja + tarjetas rectas"),
    ("business_license", "documento enmarcado"),
    ("chess_set", "el tablero es una rejilla: el codigo lo clava"),
    ("clock_round", "circulo + agujas"),
    ("coat_rack", "poste + perchas"),
    ("compost_bin", "cajon de listones de madera"),
    ("cuckoo_clock", "caja + tejadillo + pesas"),
    ("espejo_pie", "ovalo en marco sobre patas"),
    ("floor_lamp", "pie + tulipa troncoconica"),
    ("framed_photo", "marco rectangular"),
    ("hourglass", "simetrico arriba-abajo"),
    ("inkwell", "tintero + pluma"),
    ("jewelry_box", "caja con tapa"),
    ("letter_seal", "sobre + lacre circular"),
    ("map_scroll", "pergamino enrollado, cilindros"),
    ("marble_pedestal", "columna con basa y capitel"),
    ("mirror", "marco + luna"),
    ("pennant", "banderin triangular"),
    ("pocket_watch", "circulo + cadena"),
    ("price_board", "pizarra con marco"),
    ("quill_stand", "soporte + tintero"),
    ("shop_sign", "cartel colgado de un brazo"),
    ("telescope", "tubo + tripode"),
    ("torch", "mango + llama (la llama es el unico trozo blando)"),
    ("vanity_mirror", "tocador: cajones + espejo"),
    ("wall_clock_pendulum", "caja alargada + pendulo"),
    ("wall_lamp", "brazo + tulipa"),
    ("wardrobe", "armario de dos puertas"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    grupos = [
        ("TAPA HORIZONTAL -> codigo (obligatorio)", TAPA, "codigo", 0),
        ("ORGANICO -> PixelLab", ORGANICO, "pixellab", 1),
        ("GEOMETRICO -> codigo", GEOMETRICO, "codigo", 0),
    ]
    total = 0
    salida = []
    for titulo, items, ruta, coste in grupos:
        print("\n%s  (%d)" % (titulo, len(items)))
        print("-" * 70)
        for nombre, motivo in items:
            print("  %-22s %s" % (nombre, motivo))
            salida.append({"nombre": nombre, "png": "decoration_%s.png" % nombre,
                           "ruta": ruta, "motivo": motivo,
                           "tapa": items is TAPA})
        total += len(items) * coste

    print("\n" + "=" * 70)
    print("  %d objetos: %d por PixelLab, %d por codigo" % (
        len(salida), len(ORGANICO), len(TAPA) + len(GEOMETRICO)))
    print("  coste estimado: %d generaciones (create_map_object = 1 c/u)" % total)
    print("=" * 70)

    if a.json:
        Path(a.json).write_text(json.dumps(salida, indent=1, ensure_ascii=False))
        print("-> %s" % a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
