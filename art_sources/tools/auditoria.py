#!/usr/bin/env python3
"""Auditoria completa del arte contra el contrato de Guia_Estilo.

Cruza tres cosas que por separado no deciden nada:
  1. sprite_check.py  -> reglas duras objetivas (contorno, negro puro)
  2. quien lo referencia en godot/ -> un asset muerto no se rediseña
  3. carpeta / familia -> el contrato no pide lo mismo a un suelo que a un mueble

Salida: JSON con todo, y un resumen legible por consola.

Uso:  python3 auditoria.py [--json salida.json]
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sprite_check

RAIZ = Path(__file__).resolve().parents[2]
ARTE = RAIZ / "godot" / "art" / "sprites"
GODOT = RAIZ / "godot"

# Familias a las que el contrato NO les exige contorno sticker.
SIN_CONTORNO = {
    "tiles",            # suelos: "lineless" por contrato
    "fx",               # partículas y glows
    "ui/theme",         # nine-patches y bordes de panel
}
# El contorno negro #21181b es el de los objetos Minish; #2b1b35 el arcano.
# Ambos estan en OUTLINE_OK del checker, asi que no hace falta duplicarlos aqui.

# Eximir SOLO por carpeta dejaba 43 falsos positivos: las texturas de terreno
# viven en `environment/` junto a los muebles, y a un suelo el contrato le pide
# justo lo contrario (es "lineless").
#
# INTENTO FALLIDO, no repetirlo: eximir por `decoration_category` del buildable.
# Para el juego "floor" significa "se coloca en el suelo", NO "es plano": con esa
# regla quedaban exentos `decoration_plant`, `decoration_barril_deco`,
# `decoration_caja_madera` y `decoration_floor_lamp`, que son objetos de pie.
# Habria tapado defectos de verdad.
#
# La regla buena no es una etiqueta sino la definicion: si el PNG no tiene NI UN
# pixel transparente, no hay silueta, luego no hay borde que contornear. Ahi la
# medida de contorno no es que falle, es que no significa nada — `border_colors`
# acabaria muestreando el canto del lienzo. Una textura de terreno cumple esto y
# una alfombra recortada no, que es exactamente la diferencia que importa.


def sin_silueta(im) -> bool:
    """True si el PNG es una textura maciza: ningun pixel transparente."""
    if im.mode != "RGBA":
        return True
    return im.getchannel("A").getextrema()[0] == 255


# Dos que si tienen silueta y aun asi no llevan contorno sticker, cada uno por su
# motivo. Se listan a mano porque son eso: dos.
SIN_CONTORNO_SUELTOS = {
    "dust_particle.png",           # particula de GPUParticles2D, vive en environment/
    "parchment_panel.png",         # nine-patch de panel, vive en ui/ y no en ui/theme
    "decoration_chalk_circle.png",  # trazo de tiza sobre el suelo: contornearlo lo
                                    # convertiria en un objeto solido, que es justo
                                    # lo contrario de lo que es
    "decoration_petals.png",       # petalos sueltos de 2-3 px: con 1px de contorno
                                   # cada uno seria mas borde que petalo
}


def familia(p: Path) -> str:
    rel = p.relative_to(ARTE)
    return str(rel.parent) if str(rel.parent) != "." else "(raiz)"


def indice_referencias() -> dict:
    """Mapa nombre_de_png -> lista de ficheros de godot/ que lo mencionan."""
    ref = defaultdict(list)
    patron = re.compile(r"([A-Za-z0-9_\-]+\.png)")
    for ext in ("*.tscn", "*.tres", "*.gd", "*.godot"):
        for f in GODOT.rglob(ext):
            if not f.is_file() or ".godot/" in str(f):
                continue
            try:
                txt = f.read_text(errors="ignore")
            except Exception:
                continue
            for m in set(patron.findall(txt)):
                ref[m].append(str(f.relative_to(GODOT)))
    return ref


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    refs = indice_referencias()
    vivos = [p for p in sorted(ARTE.rglob("*.png")) if "OLD" not in p.parts]

    filas = []
    for p in vivos:
        fam = familia(p)
        try:
            r = sprite_check.check(str(p))
        except Exception as e:
            filas.append({"file": p.name, "familia": fam, "error": str(e)})
            continue
        usos = refs.get(p.name, [])
        # Se guarda el MOTIVO, no un booleano: una exencion silenciosa es
        # justamente como el catalogo llego a decir "147/147 hecho".
        if any(fam.startswith(s) for s in SIN_CONTORNO):
            motivo_exento = "carpeta %s" % fam
        elif sin_silueta(sprite_check.load(str(p))):
            motivo_exento = "textura maciza: no tiene silueta que contornear"
        elif p.name in SIN_CONTORNO_SUELTOS:
            motivo_exento = "particula o nine-patch"
        else:
            motivo_exento = ""
        exento = bool(motivo_exento)
        fallos = [] if exento else list(r["failed_hard"])
        filas.append({
            "file": p.name,
            "ruta": str(p.relative_to(RAIZ)),
            "familia": fam,
            "size": r["size"],
            "contorno": r["hard"]["outline"]["dominant"],
            "cuota": r["hard"]["outline"]["share"],
            "negro_puro": not r["hard"]["no_pure_black"]["ok"],
            "tapa": r["soft"]["topslab"]["frac"],
            "simetria": r["soft"]["symmetry"]["value"],
            "luz_izq": r["soft"]["light_upper_left"]["left_minus_right"],
            "sombra_px": r["soft"]["contact_shadow"]["pixels"],
            "exento_contorno": exento,
            "motivo_exento": motivo_exento,
            "fallos": fallos,
            "usos": len(usos),
            "muerto": len(usos) == 0,
        })

    vivos_usados = [f for f in filas if not f.get("muerto") and "error" not in f]
    muertos = [f for f in filas if f.get("muerto")]
    con_fallo = [f for f in vivos_usados if f["fallos"]]

    print("=" * 74)
    print("AUDITORIA DE ARTE — %d PNG vivos (%d en uso, %d huerfanos)" % (
        len(filas), len(vivos_usados), len(muertos)))
    print("=" * 74)

    print("\n--- por familia: cuantos incumplen las reglas DURAS (solo en uso) ---")
    porfam = defaultdict(lambda: [0, 0])
    for f in vivos_usados:
        porfam[f["familia"]][1] += 1
        if f["fallos"]:
            porfam[f["familia"]][0] += 1
    for fam, (mal, tot) in sorted(porfam.items(), key=lambda kv: -kv[1][0]):
        marca = "  " if mal == 0 else "!!"
        print("%s %-26s %3d / %3d incumplen" % (marca, fam, mal, tot))

    print("\n--- exentos del contorno (no se les exige, y por que) ---")
    exentos = Counter(f["motivo_exento"] for f in vivos_usados if f["exento_contorno"])
    if not exentos:
        print("  (ninguno)")
    for m, n in exentos.most_common():
        print("  %4d  %s" % (n, m))

    print("\n--- motivo del fallo duro ---")
    motivos = Counter()
    for f in con_fallo:
        for m in f["fallos"]:
            motivos[m] += 1
    for m, n in motivos.most_common():
        print("  %4d  %s" % (n, m))

    print("\n--- contornos encontrados (los 12 mas comunes, solo en uso) ---")
    cont = Counter(f["contorno"] for f in vivos_usados if not f["exento_contorno"])
    for c, n in cont.most_common(12):
        ok = "OK " if c in {"#2b1b35", "#21181b"} else "MAL"
        print("  %s %-9s %4d" % (ok, c, n))

    print("\n--- pistas SOFT sobre los que ya pasan las duras ---")
    ok_duras = [f for f in vivos_usados if not f["fallos"] and not f["exento_contorno"]]
    sin_sombra = [f for f in ok_duras if f["sombra_px"] == 0]
    luz_mala = [f for f in ok_duras if f["luz_izq"] <= 0]
    tapa_alta = [f for f in ok_duras if f["tapa"] > sprite_check.SLAB_MAX_FRAC]
    print("  %4d sin sombra de contacto" % len(sin_sombra))
    print("  %4d con la luz al reves (deberia venir de arriba-izquierda)" % len(luz_mala))
    print("  %4d con franja superior ancha (>%.0f%% del alto) = posible tapa 3/4"
          % (len(tapa_alta), sprite_check.SLAB_MAX_FRAC * 100))

    if a.json:
        Path(a.json).write_text(json.dumps(filas, indent=1))
        print("\nJSON completo -> %s" % a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
