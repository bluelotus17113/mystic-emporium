#!/usr/bin/env python3
"""Pagina de revision de los 38 props rehechos por codigo.

Antes / ahora al mismo zoom, agrupados por el motivo de la ruta.

Uso:  python3 pagina_codigo.py <rutas.json> <salida.html>
"""
import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
OLD = RAIZ / "art_sources" / "redesign" / "originals"
NEW = RAIZ / "godot" / "art" / "sprites" / "environment"
ZOOM = 4


def uri(p: Path):
    im = Image.open(p).convert("RGBA")
    b = io.BytesIO()
    im.save(b, format="PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), im.size


def carta(x: dict) -> str:
    png = x["png"]
    if not (OLD / png).exists() or not (NEW / png).exists():
        return ""
    paneles = []
    for et, ruta in (("antes", OLD / png), ("ahora", NEW / png)):
        d, s = uri(ruta)
        paneles.append(
            f'<figure class="sp {et}"><div class="lz"><img src="{d}" alt="{et}" '
            f'style="width:{s[0]*ZOOM}px;height:{s[1]*ZOOM}px" loading="lazy"></div>'
            f'<figcaption>{et}<span class="dim">{s[0]}&times;{s[1]}</span></figcaption>'
            f"</figure>")
    return (f'<article class="carta"><h3>{x["nombre"]}</h3>'
            f'<div class="par">{"".join(paneles)}</div>'
            f'<p class="mot">{x["motivo"]}</p></article>')


def main():
    rutas = json.load(open(sys.argv[1]))
    geo = [x for x in rutas if x["ruta"] == "codigo" and not x["tapa"]]
    grupos = [
        ("Tapa horizontal", "Los ocho que PixelLab nunca pudo. Aqu&iacute; la "
         "perspectiva se <em>construye</em>: una superficie plana es una elipse "
         "aplastada vista desde arriba, con su canto debajo y ninguna cara en fuga.",
         [x for x in rutas if x["tapa"]]),
        ("Marcos, cajas y papeles", "Los cinco que compart&iacute;an literalmente "
         "el mismo dibujo de casita, m&aacute;s sus vecinos.", geo[:10]),
        ("Altos y estrechos", "Eran palotes de 2-3 p&iacute;xeles. A 16 px de ancho "
         "solo se distinguen por la silueta, as&iacute; que cada uno lleva un remate "
         "distinto arriba y una base distinta abajo.", geo[10:20]),
        ("Carteles, relojes y muebles", "Tres de estos son relojes y a &times;2 "
         "podr&iacute;an confundirse: cada uno tiene una silueta deliberadamente "
         "distinta.", geo[20:]),
    ]
    sec = []
    for titulo, intro, items in grupos:
        cards = "".join(carta(x) for x in items)
        n = sum(1 for x in items if (OLD / x["png"]).exists())
        sec.append(f'<h2>{titulo} <small>&middot; {n}</small></h2>'
                   f'<p class="intro">{intro}</p><div class="rej">{cards}</div>')
    Path(sys.argv[2]).write_text(PLANTILLA.replace("{SECCIONES}", "".join(sec)))
    print("->", sys.argv[2])


PLANTILLA = """<title>38 props rehechos por código — Mystic Emporium</title>
<style>
  :root{--tinta:#2b1b35;--suave:#6f6180;--fondo:#efe9dd;--papel:#fbf7ef;
        --linea:#ddd2c0;--tablero:#e3dacb;--acento:#7b3fd4;--bien:#4c8a22;}
  @media (prefers-color-scheme:dark){
    :root{--tinta:#ece4f4;--suave:#9a8bad;--fondo:#161020;--papel:#1e1729;
          --linea:#332943;--tablero:#271f36;--acento:#b391ff;--bien:#8ad356;}}
  :root[data-theme="dark"]{--tinta:#ece4f4;--suave:#9a8bad;--fondo:#161020;
    --papel:#1e1729;--linea:#332943;--tablero:#271f36;--acento:#b391ff;--bien:#8ad356;}
  :root[data-theme="light"]{--tinta:#2b1b35;--suave:#6f6180;--fondo:#efe9dd;
    --papel:#fbf7ef;--linea:#ddd2c0;--tablero:#e3dacb;--acento:#7b3fd4;--bien:#4c8a22;}
  *{box-sizing:border-box}
  body{margin:0;padding:0 clamp(14px,4vw,60px) 90px;background:var(--fondo);
       color:var(--tinta);line-height:1.6;
       font-family:ui-sans-serif,system-ui,-apple-system,sans-serif;}
  header{max-width:64ch;padding:60px 0 0;}
  .eyebrow{font-family:ui-monospace,Menlo,monospace;font-size:.7rem;letter-spacing:.2em;
           text-transform:uppercase;color:var(--acento);margin:0 0 13px;}
  h1{font-family:ui-monospace,Menlo,monospace;font-size:clamp(1.5rem,4.4vw,2.4rem);
     font-weight:700;letter-spacing:-.025em;line-height:1.12;margin:0 0 16px;text-wrap:balance;}
  header p{margin:0 0 12px;color:var(--suave);} header strong{color:var(--tinta);}
  .marcador{display:grid;gap:1px;margin:32px 0 0;padding:0;list-style:none;
            grid-template-columns:repeat(auto-fit,minmax(140px,1fr));
            background:var(--linea);border:1px solid var(--linea);}
  .marcador li{background:var(--papel);padding:14px 16px;}
  .marcador b{display:block;font-family:ui-monospace,Menlo,monospace;font-size:1.6rem;
              font-weight:700;font-variant-numeric:tabular-nums;line-height:1.1;}
  .marcador span{font-size:.76rem;color:var(--suave);}
  .marcador li.ok b{color:var(--bien);}
  h2{font-family:ui-monospace,Menlo,monospace;font-size:.8rem;letter-spacing:.16em;
     text-transform:uppercase;color:var(--suave);margin:60px 0 4px;padding-bottom:10px;
     border-bottom:1px solid var(--linea);}
  h2 small{letter-spacing:0;text-transform:none;}
  .intro{max-width:64ch;color:var(--suave);margin:14px 0 22px;}
  .intro em{color:var(--tinta);font-style:normal;font-weight:600;}
  .rej{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));}
  .carta{background:var(--papel);border:1px solid var(--linea);border-radius:3px;padding:12px;}
  .carta h3{margin:0 0 10px;font-size:.84rem;font-weight:600;
            font-family:ui-monospace,Menlo,monospace;}
  .par{display:grid;grid-template-columns:1fr 1fr;gap:8px;}
  .sp{margin:0;display:flex;flex-direction:column;gap:5px;}
  .lz{display:flex;align-items:flex-end;justify-content:center;height:150px;padding:6px;
      border:1px solid var(--linea);border-radius:2px;background-color:var(--tablero);
      background-image:
        linear-gradient(45deg,transparent 75%,color-mix(in srgb,var(--tinta) 8%,transparent) 75%),
        linear-gradient(-45deg,transparent 75%,color-mix(in srgb,var(--tinta) 8%,transparent) 75%),
        linear-gradient(45deg,color-mix(in srgb,var(--tinta) 8%,transparent) 25%,transparent 25%),
        linear-gradient(-45deg,color-mix(in srgb,var(--tinta) 8%,transparent) 25%,transparent 25%);
      background-size:12px 12px;background-position:0 0,0 6px,6px -6px,-6px 0;overflow:hidden;}
  .lz img{image-rendering:pixelated;max-width:100%;max-height:100%;}
  figcaption{display:flex;justify-content:space-between;gap:5px;
             font-family:ui-monospace,Menlo,monospace;font-size:.62rem;
             letter-spacing:.08em;text-transform:uppercase;color:var(--suave);}
  .ahora figcaption{color:var(--bien);font-weight:700;}
  .dim{opacity:.6;letter-spacing:0;font-variant-numeric:tabular-nums;}
  .mot{margin:9px 0 0;font-size:.76rem;color:var(--suave);line-height:1.45;}
</style>

<header>
  <p class="eyebrow">Mystic Emporium &middot; rediseño por c&oacute;digo</p>
  <h1>38 props que el generador antiguo no sab&iacute;a dibujar</h1>
  <p>Ninguno pas&oacute; por PixelLab. Son simetr&iacute;a, rectas y piezas
  repetidas &mdash; justo lo que mejor se le da al c&oacute;digo, que adem&aacute;s
  sale <strong>gratis y es regenerable</strong>.</p>
  <p>Los ocho de tapa horizontal van por aqu&iacute; por necesidad: el modelo les
  dibuja la cara superior en fuga las ocho veces, y eso rompe el contrato.</p>
  <ul class="marcador">
    <li class="ok"><b>38</b><span>rehechos</span></li>
    <li class="ok"><b>0</b><span>generaciones gastadas</span></li>
    <li class="ok"><b>74/74</b><span>pasan las reglas duras</span></li>
    <li><b>31</b><span>fallos de contorno restantes (eran 242)</span></li>
  </ul>
</header>

{SECCIONES}
"""


if __name__ == "__main__":
    main()
