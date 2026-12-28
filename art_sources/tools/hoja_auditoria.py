#!/usr/bin/env python3
"""Hojas de contacto para juzgar A OJO lo que ninguna metrica decide.

El checker resuelve el contorno (objetivo). La perspectiva no: esta probado que
ningun umbral separa los frontales de los 3/4, asi que hay que mirar. Esto monta
PNGs grandes agrupados por lo que se quiere juzgar.

Uso:  python3 hoja_auditoria.py contorno|perspectiva <salida.png>
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[2]
AUDIT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("/tmp/auditoria.json")
FONDO = (38, 32, 48)
TINTA = (235, 228, 245)


def celda(reg, lado, zoom):
    """Un sprite centrado en su celda, escalado a NEAREST sin recortar."""
    im = Image.open(RAIZ / reg["ruta"]).convert("RGBA")
    w, h = im.size
    e = min(zoom, max(1, (lado - 8) // max(w, h)))
    im = im.resize((w * e, h * e), Image.NEAREST)
    c = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    c.alpha_composite(im, ((lado - im.size[0]) // 2, (lado - im.size[1]) // 2))
    return c


def bloque(titulo, regs, lado=96, cols=10, zoom=4):
    filas = (len(regs) + cols - 1) // cols
    alto = 30 + filas * (lado + 16)
    img = Image.new("RGBA", (cols * lado + 20, alto), FONDO)
    d = ImageDraw.Draw(img)
    d.text((10, 8), titulo, fill=TINTA)
    for i, r in enumerate(regs):
        cx = 10 + (i % cols) * lado
        cy = 30 + (i // cols) * (lado + 16)
        img.alpha_composite(celda(r, lado, zoom), (cx, cy))
        nom = r["file"].replace("decoration_", "").replace(".png", "")[:15]
        d.text((cx + 2, cy + lado + 2), nom, fill=(160, 150, 180))
    return img


def apilar(bloques):
    ancho = max(b.size[0] for b in bloques)
    alto = sum(b.size[1] for b in bloques) + 12 * len(bloques)
    out = Image.new("RGBA", (ancho, alto), FONDO)
    y = 0
    for b in bloques:
        out.alpha_composite(b, (0, y))
        y += b.size[1] + 12
    return out


def main():
    modo, salida = sys.argv[1], sys.argv[2]
    datos = json.load(open(AUDIT))
    vivos = [f for f in datos if not f.get("muerto") and "error" not in f
             and not f.get("exento_contorno")]

    if modo == "contorno":
        grupos = {}
        for f in vivos:
            grupos.setdefault(f["contorno"], []).append(f)
        bl = []
        for c, regs in sorted(grupos.items(), key=lambda kv: -len(kv[1]))[:5]:
            ok = "CONTRATO" if c in {"#2b1b35", "#21181b"} else "FUERA DE CONTRATO"
            regs.sort(key=lambda r: r["file"])
            bl.append(bloque("%s  %s  (%d sprites)" % (c, ok, len(regs)),
                             regs[:20], cols=10, zoom=4))
        apilar(bl).save(salida)
    else:
        # Sospechosos de tapa 3/4: franja superior ancha, ordenados de peor a mejor.
        env = [f for f in vivos if f["familia"] == "environment"]
        env.sort(key=lambda r: -r["tapa"])
        bl = [bloque("Franja superior mas ancha = sospecha de cara superior visible",
                     env[:40], cols=10, zoom=4),
              bloque("Control: los de franja mas estrecha (deberian estar bien)",
                     env[-20:], cols=10, zoom=4)]
        apilar(bl).save(salida)
    print("->", salida)


if __name__ == "__main__":
    main()
