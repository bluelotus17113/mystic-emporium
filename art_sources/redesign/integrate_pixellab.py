# -*- coding: utf-8 -*-
"""Integra las decoraciones de PixelLab. SOLO tras aprobacion del usuario.

Cambia el tamaño de los PNG (a 32x32 o 16x16), asi que ademas de copiar hay que
recolocar el sprite en su escena: el Sprite2D esta centrado, asi que si cambia el
alto de la textura la base del objeto se despega del suelo. Se compensa con

    offset.y = (alto_viejo - alto_nuevo) / 2

que deja el borde inferior exactamente donde estaba. El ancho no necesita nada:
al estar centrado, crece simetrico.

Uso:  python3 integrate_pixellab.py            (simulacro, no escribe)
      python3 integrate_pixellab.py --aplicar
"""
import re
import shutil
import sys
from pathlib import Path

import pixellab_batch as batch

AQUI = Path(__file__).parent
FIT = AQUI / "pixellab_fit"
COPIA = AQUI / "originales_pixellab"
JUEGO = Path("/home/vaknadesu/Proyectos/MysticEmporium/godot")
ARTE = JUEGO / "art/sprites/environment"
ESCENAS = JUEGO / "scenes/environment/decorations"


def patch_offset(tscn: Path, dy: int, aplicar: bool) -> str:
    txt = tscn.read_text()
    if re.search(r"^offset = ", txt, re.M):
        txt = re.sub(r"^offset = Vector2\([^)]*\)$", f"offset = Vector2(0, {dy})",
                     txt, flags=re.M)
        accion = "actualizado"
    else:
        # se inserta justo bajo la cabecera del nodo Sprite2D
        m = re.search(r'^\[node name="[^"]+" type="Sprite2D"[^\]]*\]$', txt, re.M)
        if not m:
            return "SIN Sprite2D"
        txt = txt[:m.end()] + f"\noffset = Vector2(0, {dy})" + txt[m.end():]
        accion = "insertado"
    if aplicar:
        tscn.write_text(txt)
    return accion


def main(aplicar: bool):
    COPIA.mkdir(exist_ok=True)
    cambios = 0
    for nombre, (escalon, alto_viejo, _d) in batch.OBJETOS.items():
        src = FIT / f"{nombre}.png"
        if not src.exists():
            continue                      # solo se integra lo aprobado
        dst = ARTE / f"{nombre}.png"
        bak = COPIA / f"{nombre}.png"
        if not bak.exists() and dst.exists():
            if aplicar:
                shutil.copy2(dst, bak)
        dy = (alto_viejo - escalon) // 2
        nota = ""
        if dy != 0:
            nota = f" | offset y={dy:+d} ({patch_offset(ESCENAS / f'{nombre}.tscn', dy, aplicar)})"
        if aplicar:
            shutil.copy2(src, dst)
        print(f"  {nombre:30} {escalon}x{escalon}{nota}")
        cambios += 1
    print(f"\n{cambios} decoraciones {'integradas' if aplicar else 'listas (simulacro)'}")
    if aplicar:
        print("\nOBLIGATORIO ahora, o el juego usa la cache vieja:")
        print("  godot --headless --import --path", JUEGO)


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
