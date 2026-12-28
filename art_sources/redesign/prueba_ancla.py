# -*- coding: utf-8 -*-
"""Prueba la receta del contrato: low top-down + paleta Minish + init_image frontal."""
import base64, io, json, sys, time, urllib.request
from pathlib import Path
from PIL import Image
import pixellab_batch as B

PAL = Path("/home/vaknadesu/Proyectos/MysticEmporium/art_reference/paleta_minish.png")
JUEGO = Path("/home/vaknadesu/Proyectos/MysticEmporium/godot/art/sprites/environment")


def b64(im):
    b = io.BytesIO(); im.save(b, format="PNG")
    return base64.b64encode(b.getvalue()).decode()


def init64(nombre):
    """El sprite actual del juego, ampliado x2 y centrado en 64x64: la
    composicion es fea pero es FRONTAL, y eso es justo lo que hay que anclar."""
    im = Image.open(JUEGO / f"{nombre}.png").convert("RGBA")
    im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST)
    c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    c.alpha_composite(im, ((64 - im.size[0]) // 2, 64 - im.size[1]))
    return c


def gen(nombre, desc, fuerza):
    args = {
        "description": f"{desc}, {B.ESTILO}, front view, flat, no isometric, no visible side faces",
        "width": 64, "height": 64, "no_background": True,
        "view": "low top-down", "direction": "south", "isometric": False,
        "outline": "single color outline", "shading": "flat shading",
        "detail": "medium detail",
        "color_image_base64": b64(Image.open(PAL).convert("RGBA")),
        "init_image_base64": b64(init64(nombre)),
        "init_image_strength": fuerza,
    }
    txt = B.rpc("create_image_pixflux", args)
    jid = txt.split("job_id:")[-1].split()[0].strip() if "job_id" in txt else txt.split("id:")[1].split()[0].strip()
    for _ in range(40):
        time.sleep(6)
        est = B.rpc("get_image", {"job_id": jid})
        if "completed" in est:
            url = [w for w in est.split() if w.startswith("http")]
            if url:
                d = Path(f"prueba_{nombre}_{fuerza}.png")
                d.write_bytes(urllib.request.urlopen(url[0], timeout=90).read())
                return f"ok -> {d}"
            return est[:200]
    return "timeout"


if __name__ == "__main__":
    print(gen(sys.argv[1], sys.argv[2], int(sys.argv[3])))
