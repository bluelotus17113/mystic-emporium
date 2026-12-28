# -*- coding: utf-8 -*-
"""Monta una pagina HTML con los sprites embebidos para revisarlos de un vistazo.

El PNG suelto en disco no sirve: hay que abrirlo uno a uno y no se comparan. Aqui
cada decoracion sale con su version vieja y la nueva al MISMO zoom, para que la
diferencia de tamaño (la jerarquia) se vea, no solo la de dibujo.

Uso:  python3 hoja_visual.py > /ruta/pagina.html
"""
import base64
import io
import sys
from pathlib import Path

from PIL import Image

import pixellab_batch as batch

AQUI = Path(__file__).parent
FIT = AQUI / "pixellab_fit"
JUEGO = Path("/home/vaknadesu/Proyectos/MysticEmporium/godot/art/sprites/environment")
ZOOM = 7          # px de pantalla por px de arte, igual en antes y despues


def dato(p: Path) -> tuple:
    im = Image.open(p).convert("RGBA")
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return (f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}",
            im.size)


def tarjeta(nombre: str, escalon: int) -> str:
    nuevo = FIT / f"{nombre}.png"
    viejo = JUEGO / f"{nombre}.png"
    if not nuevo.exists():
        return ""
    d_new, s_new = dato(nuevo)
    d_old, s_old = dato(viejo)
    etiqueta = nombre.replace("decoration_", "").replace("_", " ")
    paneles = []
    for titulo, d, s in (("antes", d_old, s_old), ("ahora", d_new, s_new)):
        paneles.append(
            f'<figure class="pane {titulo}">'
            f'<div class="lienzo"><img src="{d}" alt="{etiqueta} {titulo}" '
            f'style="width:{s[0]*ZOOM}px;height:{s[1]*ZOOM}px"></div>'
            f'<figcaption>{titulo}<span class="dim">{s[0]}&times;{s[1]}</span></figcaption>'
            f"</figure>")
    return (f'<article class="carta"><h3>{etiqueta}'
            f'<span class="tier t{escalon}">T{escalon}</span></h3>'
            f'<div class="par">{"".join(paneles)}</div></article>')


def main():
    hechos = [(n, v[0]) for n, v in batch.OBJETOS.items()
              if (FIT / f"{n}.png").exists()]
    grandes = "".join(tarjeta(n, e) for n, e in hechos if e == 32)
    chicos = "".join(tarjeta(n, e) for n, e in hechos if e == 16)
    n32 = sum(1 for _, e in hechos if e == 32)
    n16 = len(hechos) - n32
    sys.stdout.write(PLANTILLA.format(
        grandes=grandes, chicos=chicos, n=len(hechos), n32=n32, n16=n16,
        total=len(batch.OBJETOS)))


PLANTILLA = """<title>Decoraciones de naturaleza — revision</title>
<style>
  :root {{
    --fondo:#f6f2ea; --papel:#fffdf8; --tinta:#2b1b35; --suave:#6d5f7e;
    --linea:#e0d7ca; --acento:#7b3fd4; --oro:#b8791a; --tablero:#e8e0d2;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --fondo:#17111f; --papel:#1f1829; --tinta:#efe8f5; --suave:#9b8bb0;
      --linea:#332a44; --acento:#b391ff; --oro:#f0c060; --tablero:#2a2136;
    }}
  }}
  :root[data-theme="dark"] {{
    --fondo:#17111f; --papel:#1f1829; --tinta:#efe8f5; --suave:#9b8bb0;
    --linea:#332a44; --acento:#b391ff; --oro:#f0c060; --tablero:#2a2136;
  }}
  :root[data-theme="light"] {{
    --fondo:#f6f2ea; --papel:#fffdf8; --tinta:#2b1b35; --suave:#6d5f7e;
    --linea:#e0d7ca; --acento:#7b3fd4; --oro:#b8791a; --tablero:#e8e0d2;
  }}
  body {{
    margin:0; padding:0 clamp(16px,4vw,56px) 72px; background:var(--fondo);
    color:var(--tinta); font-family:ui-sans-serif,system-ui,-apple-system,sans-serif;
    line-height:1.6;
  }}
  header {{ max-width:66ch; padding:56px 0 8px; }}
  .eyebrow {{
    font-family:ui-monospace,"SF Mono",Menlo,monospace; font-size:.72rem;
    letter-spacing:.18em; text-transform:uppercase; color:var(--acento); margin:0 0 12px;
  }}
  h1 {{
    font-family:ui-monospace,"SF Mono",Menlo,monospace; font-weight:700;
    font-size:clamp(1.5rem,4vw,2.3rem); letter-spacing:-.02em; line-height:1.15;
    margin:0 0 14px; text-wrap:balance;
  }}
  header p {{ margin:0 0 10px; color:var(--suave); }}
  .cuenta {{
    display:flex; flex-wrap:wrap; gap:8px; margin:22px 0 0; padding:0; list-style:none;
    font-family:ui-monospace,"SF Mono",Menlo,monospace; font-size:.78rem;
  }}
  .cuenta li {{
    border:1px solid var(--linea); border-radius:2px; padding:4px 10px;
    background:var(--papel); font-variant-numeric:tabular-nums;
  }}
  h2 {{
    font-family:ui-monospace,"SF Mono",Menlo,monospace; font-size:.8rem;
    letter-spacing:.16em; text-transform:uppercase; color:var(--suave);
    margin:56px 0 4px; padding-bottom:10px; border-bottom:1px solid var(--linea);
  }}
  h2 small {{ text-transform:none; letter-spacing:0; color:var(--suave); font-weight:400; }}
  .rejilla {{
    display:grid; gap:20px; margin-top:22px;
    grid-template-columns:repeat(auto-fill,minmax(290px,1fr));
  }}
  .carta {{
    background:var(--papel); border:1px solid var(--linea); border-radius:3px;
    padding:14px 14px 12px;
  }}
  .carta h3 {{
    display:flex; align-items:center; justify-content:space-between; gap:10px;
    margin:0 0 12px; font-size:.9rem; font-weight:600; letter-spacing:.01em;
  }}
  .tier {{
    font-family:ui-monospace,"SF Mono",Menlo,monospace; font-size:.66rem;
    letter-spacing:.08em; padding:2px 7px; border-radius:2px; font-weight:700;
  }}
  .t32 {{ background:color-mix(in srgb,var(--acento) 18%,transparent); color:var(--acento); }}
  .t16 {{ background:color-mix(in srgb,var(--oro) 22%,transparent); color:var(--oro); }}
  .par {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }}
  .pane {{ margin:0; display:flex; flex-direction:column; gap:6px; }}
  .lienzo {{
    display:flex; align-items:flex-end; justify-content:center; min-height:238px;
    padding:8px; border:1px solid var(--linea); border-radius:2px;
    background-color:var(--tablero);
    background-image:
      linear-gradient(45deg,transparent 75%,color-mix(in srgb,var(--tinta) 7%,transparent) 75%),
      linear-gradient(-45deg,transparent 75%,color-mix(in srgb,var(--tinta) 7%,transparent) 75%),
      linear-gradient(45deg,color-mix(in srgb,var(--tinta) 7%,transparent) 25%,transparent 25%),
      linear-gradient(-45deg,color-mix(in srgb,var(--tinta) 7%,transparent) 25%,transparent 25%);
    background-size:14px 14px;
    background-position:0 0,0 7px,7px -7px,-7px 0;
  }}
  .lienzo img {{ image-rendering:pixelated; max-width:100%; }}
  figcaption {{
    display:flex; justify-content:space-between; gap:6px;
    font-family:ui-monospace,"SF Mono",Menlo,monospace; font-size:.68rem;
    letter-spacing:.1em; text-transform:uppercase; color:var(--suave);
  }}
  .ahora figcaption {{ color:var(--acento); font-weight:700; }}
  .dim {{ font-variant-numeric:tabular-nums; letter-spacing:0; opacity:.75; }}
</style>

<header>
  <p class="eyebrow">Mystic Emporium &middot; decoraciones de naturaleza</p>
  <h1>Las organicas, rehechas con PixelLab</h1>
  <p>Los sprites viejos estaban dibujados por codigo con rectangulos y discos: es
  lo que peor le sale a un arbol o a una seta. Estos vienen del MCP de PixelLab,
  que trata la vista cenital como geometria y no como sugerencia de texto.</p>
  <p>Ambas columnas estan al <strong>mismo zoom</strong>, asi que la diferencia de
  tamaño que ves es real y no un recorte de la pagina.</p>
  <ul class="cuenta">
    <li>{n} de {total} listas</li>
    <li>T32 &middot; {n32}</li>
    <li>T16 &middot; {n16}</li>
    <li>1 generacion por objeto</li>
  </ul>
</header>

<h2>Escalon grande <small>&mdash; 64&times;64 reducido &divide;2 &rarr; 32&times;32</small></h2>
<div class="rejilla">{grandes}</div>

<h2>Escalon pequeño <small>&mdash; 64&times;64 reducido &divide;4 &rarr; 16&times;16</small></h2>
<div class="rejilla">{chicos}</div>
"""


if __name__ == "__main__":
    main()
