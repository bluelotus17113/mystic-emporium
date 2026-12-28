# -*- coding: utf-8 -*-
"""Genera las 32 decoraciones de naturaleza con PixelLab (MCP) en dos escalones.

POR QUE EL MCP Y NO LA REST v1: en /generate-image-pixflux el parametro `view`
esta marcado "(weakly guiding)" — el modelo lo trata como sugerencia y por eso
salian isometricas. Las tools del MCP tratan la vista como geometria. Ademas la
REST cobra del saldo USD (a 0) y el MCP de las generaciones de la suscripcion.

COSTE MEDIDO: create_map_object = 1 generacion por objeto (446 -> 445 -> 444 en
dos llamadas). No 20-40 como create_1_direction_object.

SE GENERA A 64x64 AUNQUE EL DESTINO SEA MENOR. Probado: a 32x32 (el minimo de
PixelLab, o sea cero reescalado) el modelo NO tiene sitio para componer y el
manzano sale con la copa despegada del tronco y manzanas flotando sueltas. Una
composicion buena reducida gana a un dibujo roto sin reducir. 64x64 tambien hace
que los dos escalones caigan en division entera:

  T32 (19 objetos grandes)   -> 64/2 = 32x32
  T16 (13 objetos pequeños)  -> 64/4 = 16x16

REDUCCION CON BOX + RECUANTIZADO, no NEAREST. NEAREST se queda un pixel de cada
dos y deja la copa moteada y las manzanas partidas; BOX promedia el bloque y
luego se fuerza cada pixel al color mas cercano de la paleta del original, asi
no aparecen tonos inventados. La diferencia se ve a simple vista.

Nada se escribe en godot/art/. Salida a pixellab_raw/ y pixellab_fit/.
"""
import base64
import io
import json
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

import fit_pixellab

MCP = "https://api.pixellab.ai/mcp"
KEY = (Path.home() / ".config/pixellab/api_key").read_text().strip()
AQUI = Path(__file__).parent
RAW = AQUI / "pixellab_64"           # todos generados a 64x64
FIT = AQUI / "pixellab_fit"

ESTILO = ("Zelda Minish Cap style cute cartoon pixel art, bright flat colors, "
          "clean dark outline, cozy fantasy, single object centered")

NO_ISO = ("front view, flat, no isometric, no visible side faces, "
          "no 3D block, no pedestal")

# ANCLAS OBLIGATORIAS (Guia_Estilo). Generar solo con `view` no basta: el primer
# lote uso "low top-down" y aun asi salieron isometricos 13 de 21 (rombo de
# tierra con dos caras). Probado tambien "high top-down": salio isometrico
# igual, tal y como avisa el contrato ("NUNCA high top-down, esa vista genera el
# pedestal isometrico"). Lo que si lo arregla son las dos anclas de imagen:
#
#   color_image -> paleta Minish forzada ("NO usar la paleta arcana vieja")
#   init_image  -> el sprite ACTUAL del juego, feo pero FRONTAL; a fuerza baja
#                  solo conserva la composicion, y con ella la perspectiva.
PALETA = Path("/home/vaknadesu/Proyectos/MysticEmporium/art_reference/paleta_minish.png")
# La paleta Minish no tiene purpuras arcanos: solo dos magentas de flor. Anclar
# una bola de cristal a ella la vuelve turquesa, porque el purpura pedido no
# existe en el ancla. El contrato SI permite "purpuras #3a2058/#6e3aa0/#9d6dff/
# #c89bff para magia/gemas", asi que los objetos magicos usan la extendida.
PALETA_ARCANA = Path("/home/vaknadesu/Proyectos/MysticEmporium/art_reference/paleta_minish_arcana.png")
ARCANOS = {"decoration_crystal_ball", "decoration_crystal_cluster",
           "decoration_soul_bowl", "decoration_witch_hat"}
ARTE_JUEGO = Path("/home/vaknadesu/Proyectos/MysticEmporium/godot/art/sprites/environment")
FUERZA_INIT = 90        # 500 casi no cambia, 50 solo deja la composicion

# id -> (escalon, alto original, descripcion). El alto original se usa para
# recolocar el sprite en la escena sin que la base se mueva.
T32, T16 = 32, 16
OBJETOS = {
    # --- LOTE ORGANICOS (auditoria 2026-08-01): los 20 que el DSL de
    # rectangulos/discos dibuja como manchas. Solo eje vertical: ninguno tiene
    # tapa horizontal, que es el caso donde PixelLab falla siempre.
    "decoration_bonsai":         (T32, 24, "small bonsai tree with twisted trunk and round green canopy in a blue ceramic pot"),
    "decoration_butterfly_jar":  (T32, 24, "glass jar with cork lid holding glowing yellow butterflies"),
    "decoration_crystal_ball":   (T32, 32, "round glass crystal ball with violet glow resting on a small golden claw stand"),
    "decoration_crystal_cluster": (T32, 24, "tall cluster of six jagged violet amethyst crystal shards of different heights"),
    "decoration_dreamcatcher":   (T32, 32, "woven dreamcatcher hoop with web strings and hanging feathers"),
    "decoration_flower_pot":     (T32, 24, "terracotta pot with pink and yellow blooming flowers and green leaves"),
    "decoration_fruit_bowl":     (T32, 20, "wooden bowl piled with red apples, purple grapes and a yellow pear"),
    "decoration_garden_gnome":   (T32, 24, "cheerful garden gnome with red pointy hat, white beard and blue coat"),
    "decoration_hammock":        (T32, 24, "striped cloth hammock hanging in a gentle curve between two wooden posts"),
    "decoration_log_stump":      (T32, 20, "cut oak tree stump with visible growth rings, green moss and rough bark"),
    "decoration_meteor_crater":  (T32, 32, "cracked grey meteorite rock with glowing orange fissures"),
    "decoration_plant":          (T32, 32, "leafy green houseplant with broad fanning leaves in a clay pot"),
    "decoration_skull_trophy":   (T32, 32, "polished white animal skull with curved horns mounted on wood"),
    "decoration_stone_cairn":    (T32, 24, "tower of four flat grey rounded stones stacked on top of each other, balanced cairn"),
    "decoration_witch_hat":      (T32, 24, "floppy purple witch hat with wide brim, leather buckle and a star"),

    # Estos cinco estaban en T16 y al reducir /4 desde 64x64 se convertian en
    # manchas de color: a 16 px no cabe el dibujo. Pasan a T32 (/2), que es la
    # misma reduccion que aguantan bien los otros quince.
    "decoration_mortar_pestle":  (T32, 18, "stone mortar bowl with wooden pestle and crushed green herbs"),
    "decoration_mushroom":       (T32, 20, "red magic mushroom with white spots and a pale thick stem"),
    "decoration_pumpkin":        (T32, 20, "plump orange pumpkin with ribbed sides and a curly green stem"),
    "decoration_soul_bowl":      (T32, 20, "shallow stone bowl with a pale blue spirit wisp rising from it"),
    "decoration_teapot":         (T32, 16, "round ceramic teapot with curved spout, lid and handle"),
}


def rpc(tool, args, reintentos=4):
    cuerpo = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                         "params": {"name": tool, "arguments": args}}).encode()
    req = urllib.request.Request(MCP, data=cuerpo, headers={
        "Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"})
    for intento in range(reintentos):
        try:
            crudo = urllib.request.urlopen(req, timeout=120).read().decode()
            for linea in crudo.splitlines():
                if linea.startswith("data: "):
                    return json.loads(linea[6:])["result"]["content"][0]["text"]
            return json.loads(crudo)["result"]["content"][0]["text"]
        except (urllib.error.HTTPError, urllib.error.URLError, KeyError):
            if intento == reintentos - 1:
                raise
            time.sleep(10 * (intento + 1))     # 502/429: el servidor se satura


def _b64(im):
    b = io.BytesIO()
    im.save(b, format="PNG")
    return base64.b64encode(b.getvalue()).decode()


def _init_frontal(nombre):
    """Sprite actual x2 centrado en 64x64: ancla de composicion frontal."""
    im = Image.open(ARTE_JUEGO / f"{nombre}.png").convert("RGBA")
    im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST)
    c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    c.alpha_composite(im, ((64 - im.size[0]) // 2, 64 - im.size[1]))
    return c


def descargar_url(url, destino):
    destino.write_bytes(urllib.request.urlopen(url, timeout=120).read())


def descargar(oid, destino):
    req = urllib.request.Request(f"{MCP}/map-objects/{oid}/download",
                                 headers={"Authorization": f"Bearer {KEY}"})
    destino.write_bytes(urllib.request.urlopen(req, timeout=120).read())


def _paleta(im):
    a = np.array(im).reshape(-1, 4)
    return np.unique(a[a[:, 3] > 128], axis=0)


def _cuantizar(im, pal):
    """Cada pixel al color mas cercano del original: BOX promedia y crea tonos
    que no estaban en la paleta; esto los devuelve al redil."""
    a = np.array(im).astype(int)
    h, w, _ = a.shape
    opaco = a[:, :, 3] > 100
    rgb = a[:, :, :3].reshape(-1, 3)
    dist = ((rgb[:, None, :] - pal[None, :, :3].astype(int)) ** 2).sum(2)
    q = pal[dist.argmin(1)][:, :3].reshape(h, w, 3)
    return Image.fromarray(
        np.dstack([q, np.where(opaco, 255, 0)]).astype("uint8"), "RGBA")


def _caja_alineada(bb, f, lado=64):
    """Recorte alineado a multiplo de f: si no, la division deja de ser exacta."""
    x0, y0, x1, y1 = bb
    x0 -= x0 % f
    y0 -= y0 % f
    x1 += (-(x1 - x0)) % f
    y1 += (-(y1 - y0)) % f
    return (x0, y0, min(x1, lado), min(y1, lado))


def reducir(src, dst, destino):
    """64x64 -> destino (32 o 16) con BOX + recuantizado, anclado abajo."""
    raw = Image.open(src).convert("RGBA")
    f = 64 // destino
    bb = raw.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    obj = raw.crop(_caja_alineada(bb, f))
    nw, nh = max(1, obj.size[0] // f), max(1, obj.size[1] // f)
    obj = _cuantizar(obj.resize((nw, nh), Image.BOX), _paleta(raw))

    hueco = destino - 2                        # 2 filas reservadas para la sombra
    if nw > destino or nh > hueco:
        e = min(destino / nw, hueco / nh)
        nw, nh = max(1, int(nw * e)), max(1, int(nh * e))
        obj = obj.resize((nw, nh), Image.NEAREST)

    lienzo = Image.new("RGBA", (destino, destino), (0, 0, 0, 0))
    ox, oy = (destino - nw) // 2, destino - nh - 2
    lienzo.alpha_composite(obj, (ox, oy))
    fit_pixellab.recolor_outline(lienzo)
    lienzo = fit_pixellab.sombra_contacto(lienzo, (ox, oy, ox + nw, oy + nh + 1))
    lienzo.save(dst)


def uno(nombre):
    escalon, _alto_viejo, desc = OBJETOS[nombre]
    crudo = RAW / f"{nombre}.png"
    if not crudo.exists():
        txt = rpc("create_image_pixflux", {
            "description": f"{desc}, {ESTILO}, {NO_ISO}",
            "width": 64, "height": 64, "no_background": True,
            "view": "low top-down", "direction": "south", "isometric": False,
            "outline": "single color outline", "shading": "flat shading",
            "detail": "medium detail",
            "color_image_base64": _b64(Image.open(
                PALETA_ARCANA if nombre in ARCANOS else PALETA).convert("RGBA")),
            "init_image_base64": _b64(_init_frontal(nombre)),
            "init_image_strength": FUERZA_INIT,
        })
        jid = txt.split("job_id:")[-1].split()[0].strip() if "job_id" in txt \
            else txt.split("id:")[1].split()[0].strip()
        for _ in range(50):
            time.sleep(6)
            est = rpc("get_image", {"job_id": jid})
            if "completed" in est:
                urls = [w for w in est.split() if w.startswith("http")]
                if not urls:
                    return f"FALLO {nombre}: sin url"
                descargar_url(urls[0], crudo)
                break
            if "failed" in est:
                return f"FALLO {nombre}"
        else:
            return f"TIMEOUT {nombre}"
    reducir(crudo, FIT / f"{nombre}.png", escalon)
    return f"ok {nombre} -> {escalon}x{escalon}"


def main():
    RAW.mkdir(exist_ok=True)
    FIT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as ex:   # mas concurrencia da 502
        for r in ex.map(uno, OBJETOS):
            print(r, flush=True)


if __name__ == "__main__":
    main()
