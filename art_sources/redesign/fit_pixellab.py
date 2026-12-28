# -*- coding: utf-8 -*-
"""Encaja un PNG de PixelLab en el tamaño exacto que espera la escena de Godot.

EL PROBLEMA: PixelLab no genera por debajo de 32x32 y las decoraciones del juego
miden entre 16x20 y 32x32. No se puede pedir el tamaño final directamente.

LA SOLUCION: generar holgado, recortar al contenido y encajar. El recorte suele
bastar (el modelo deja margen alrededor del objeto), asi que en la mayoria de
casos NO hay reescalado y el pixel art queda intacto. Solo si el contenido sigue
sin caber se reduce, y siempre con NEAREST para no inventar colores intermedios.

Anclado abajo-centro: son props de suelo; la base es lo que toca el tile y lo que
la sombra de contacto necesita alineado.

Uso:  python3 fit_pixellab.py <entrada.png> <salida.png> <ancho> <alto>
"""
import sys
from PIL import Image

OUTLINE = (0x2b, 0x1b, 0x35)
ALPHA_MIN = 40          # por debajo de esto es halo, no silueta


def recolor_outline(im, umbral=90):
    """Los pixeles casi negros del contorno pasan al violeta del contrato."""
    px = im.load()
    w, h = im.size
    n = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > ALPHA_MIN and max(r, g, b) < umbral:
                px[x, y] = (*OUTLINE, a)
                n += 1
    return n


def sombra_contacto(lienzo, obj_box):
    """Elipse alpha 90 bajo la base — mismo criterio que props.build().

    Es la unica pista de altura que permite la vista cenital, y los 36 sprites ya
    integrados la llevan; sin ella el lote nuevo cantaria como cuerpo extraño.
    """
    x0, y0, x1, y1 = obj_box
    from PIL import ImageDraw
    cx = (x0 + x1) / 2.0
    rx = (x1 - x0) / 2.0 * 1.12
    base = min(y1, lienzo.size[1] - 1)
    s = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse([cx - rx, base - 1.3, cx + rx, base + 1.3],
                              fill=(*OUTLINE, 90))
    s.alpha_composite(lienzo)
    return s


def fit(src_path, dst_path, tw, th, con_sombra=True):
    im = Image.open(src_path).convert("RGBA")
    bbox = im.split()[3].point(lambda v: 255 if v > ALPHA_MIN else 0).getbbox()
    if bbox is None:
        raise SystemExit("la imagen esta vacia")
    obj = im.crop(bbox)
    ow, oh = obj.size

    # se reservan 2 filas abajo para que la sombra tenga sitio fisico
    th_obj = th - 2 if con_sombra else th
    escala = min(tw / ow, th_obj / oh, 1.0)
    if escala < 1.0:
        nw, nh = max(1, round(ow * escala)), max(1, round(oh * escala))
        obj = obj.resize((nw, nh), Image.NEAREST)
        print(f"  reducido {ow}x{oh} -> {nw}x{nh} (factor {escala:.2f})")
    else:
        print(f"  sin reescalar: el contenido {ow}x{oh} ya cabe en {tw}x{th}")

    lienzo = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ow2, oh2 = obj.size
    ox = (tw - ow2) // 2
    oy = th - oh2 - (2 if con_sombra else 0)   # anclado abajo, con hueco de sombra
    lienzo.alpha_composite(obj, (ox, oy))
    n = recolor_outline(lienzo)
    if con_sombra:
        lienzo = sombra_contacto(lienzo, (ox, oy, ox + ow2, oy + oh2 + 1))
    lienzo.save(dst_path)
    print(f"  contorno reteñido: {n} px -> #2b1b35")
    print(f"  guardado {dst_path} ({tw}x{th})")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    fit(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
