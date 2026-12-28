#!/usr/bin/env python3
"""Genera la pagina HTML de la auditoria con los sprites embebidos en base64.

Un PNG suelto en disco obliga a abrirlo a mano y no deja comparar. Aqui cada
sprite va incrustado, al MISMO zoom, sobre tablero de transparencia, para que
la diferencia que se ve sea del dibujo y no del maquetado.

Uso:  python3 pagina_auditoria.py <auditoria.json> <salida.html>
"""
import base64
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
SUELO = re.compile(r"(suelo|terreno|_tile|tile_|rug|carpet|alfombra|welcome_mat"
                   r"|window|plot_|particle)")
CONTRATO = {"#2b1b35", "#21181b"}
ZOOM = 3


def uri(ruta: str) -> tuple:
    im = Image.open(RAIZ / ruta).convert("RGBA")
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


def ficha(reg: dict, nota: str = "") -> str:
    d, (w, h) = uri(reg["ruta"])
    nom = reg["file"].replace("decoration_", "").replace(".png", "")
    extra = f'<span class="nota">{nota}</span>' if nota else ""
    return (f'<figure class="sp">'
            f'<div class="lz"><img src="{d}" alt="{nom}" '
            f'style="width:{w * ZOOM}px;height:{h * ZOOM}px" loading="lazy"></div>'
            f'<figcaption>{nom}<span class="dim">{w}&times;{h}</span>{extra}</figcaption>'
            f"</figure>")


BACKUP = RAIZ / "art_sources" / "redesign" / "originales_pixellab"


def pareja(png: str) -> str:
    """Antes (backup) y ahora (juego) al mismo zoom, en una tarjeta."""
    viejo = BACKUP / png
    nuevo = RAIZ / "godot" / "art" / "sprites" / "environment" / png
    if not viejo.exists() or not nuevo.exists():
        return ""
    paneles = []
    for et, ruta in (("antes", viejo), ("ahora", nuevo)):
        im = Image.open(ruta).convert("RGBA")
        buf = io.BytesIO(); im.save(buf, format="PNG")
        d = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        w, h = im.size
        paneles.append(
            f'<figure class="sp {et}"><div class="lz"><img src="{d}" '
            f'style="width:{w * 4}px;height:{h * 4}px" loading="lazy"></div>'
            f'<figcaption>{et}<span class="dim">{w}&times;{h}</span></figcaption></figure>')
    nom = png.replace("decoration_", "").replace(".png", "")
    return (f'<article class="carta"><h3>{nom}</h3>'
            f'<div class="par">{"".join(paneles)}</div></article>')


def main():
    datos = json.load(open(sys.argv[1]))
    salida = Path(sys.argv[2])
    vivos = [f for f in datos if not f.get("muerto") and "error" not in f]
    objetos = [f for f in vivos if not SUELO.search(f["file"])]

    # --- 1. contornos ---
    grupos = {}
    for f in objetos:
        if f["exento_contorno"]:
            continue
        grupos.setdefault(f["contorno"], []).append(f)
    bloques = []
    for c, regs in sorted(grupos.items(), key=lambda kv: -len(kv[1]))[:5]:
        regs.sort(key=lambda r: r["file"])
        bien = c in CONTRATO
        etiqueta = "en contrato" if bien else "fuera de contrato"
        bloques.append(
            f'<section class="grupo {"ok" if bien else "mal"}">'
            f'<header class="gh">'
            f'<span class="chip" style="--c:{c}"></span>'
            f'<code>{c}</code>'
            f'<span class="sello">{etiqueta}</span>'
            f'<span class="cuenta">{len(regs)} sprites</span>'
            f"</header>"
            f'<div class="tira">{"".join(ficha(r) for r in regs[:14])}</div>'
            f"</section>")

    # --- 2. factura pobre ---
    nombres = [n.strip() for n in open(sys.argv[3]).read().split() if n.strip()]
    idx = {f["file"]: f for f in datos}
    crudos = [idx[n] for n in nombres if n in idx]
    rejilla = "".join(ficha(r) for r in sorted(crudos, key=lambda r: r["file"]))

    # --- 3. referencia buena ---
    buenos = [f for f in grupos.get("#2b1b35", [])]
    buenos.sort(key=lambda r: r["file"])
    ref = "".join(ficha(r) for r in buenos[:14])

    n_fuera = sum(len(v) for k, v in grupos.items() if k not in CONTRATO)

    # Tintes retirados: se leen del JSON de ANTES, si se pasa uno.
    retirados = ""
    n_antes = 0
    if len(sys.argv) > 4:
        prev = json.load(open(sys.argv[4]))
        pobj = [f for f in prev if not f.get("muerto") and "error" not in f
                and not SUELO.search(f["file"]) and not f.get("exento_contorno")]
        cuenta = {}
        for f in pobj:
            if f["contorno"] not in CONTRATO:
                cuenta[f["contorno"]] = cuenta.get(f["contorno"], 0) + 1
        n_antes = sum(cuenta.values())
        chips = "".join(
            f'<li><span class="chip" style="--c:{c}"></span>'
            f'<code>{c}</code><span class="dim">{n}</span></li>'
            for c, n in sorted(cuenta.items(), key=lambda kv: -kv[1])[:4])
        retirados = f'<ul class="retirados">{chips}</ul>'

    hechos = [r["png"] for r in json.load(open(sys.argv[5]))
              if r["ruta"] == "pixellab"] if len(sys.argv) > 5 else []
    organicos = "".join(pareja(n) for n in sorted(hechos))
    pendientes = [r for r in crudos
                  if r["file"] not in set(hechos)]
    rejilla = "".join(ficha(r) for r in sorted(pendientes, key=lambda r: r["file"]))

    html = PLANTILLA.format(
        contornos="".join(bloques), crudos=rejilla, referencia=ref,
        retirados=retirados, n_antes=n_antes, organicos=organicos,
        n_org=len(hechos), n_pend=len(pendientes),
        n_obj=len(objetos), n_fuera=n_fuera, n_crudos=len(crudos),
        n_huerf=sum(1 for f in datos if f.get("muerto")),
        n_colores=len([k for k in grupos if k not in CONTRATO]))
    salida.write_text(html)
    print("->", salida, len(html) // 1024, "KB")


PLANTILLA = """<title>Auditoría de arte — Mystic Emporium</title>
<style>
  :root {{
    --tinta:#2b1b35; --suave:#6f6180; --fondo:#efe9dd; --papel:#fbf7ef;
    --linea:#ddd2c0; --tablero:#e3dacb; --arcano:#7b3fd4; --oro:#a8760f;
    --mal:#c03a3c; --bien:#4c8a22;
  }}
  @media (prefers-color-scheme:dark) {{
    :root {{
      --tinta:#ece4f4; --suave:#9a8bad; --fondo:#161020; --papel:#1e1729;
      --linea:#332943; --tablero:#271f36; --arcano:#b391ff; --oro:#f0c060;
      --mal:#ff8688; --bien:#8ad356;
    }}
  }}
  :root[data-theme="dark"] {{
    --tinta:#ece4f4; --suave:#9a8bad; --fondo:#161020; --papel:#1e1729;
    --linea:#332943; --tablero:#271f36; --arcano:#b391ff; --oro:#f0c060;
    --mal:#ff8688; --bien:#8ad356;
  }}
  :root[data-theme="light"] {{
    --tinta:#2b1b35; --suave:#6f6180; --fondo:#efe9dd; --papel:#fbf7ef;
    --linea:#ddd2c0; --tablero:#e3dacb; --arcano:#7b3fd4; --oro:#a8760f;
    --mal:#c03a3c; --bien:#4c8a22;
  }}
  * {{ box-sizing:border-box; }}
  body {{
    margin:0; padding:0 clamp(14px,4vw,60px) 90px; background:var(--fondo);
    color:var(--tinta); line-height:1.6;
    font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
  }}
  .mono {{ font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace; }}
  header.top {{ max-width:64ch; padding:60px 0 0; }}
  .eyebrow {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    font-size:.7rem; letter-spacing:.2em; text-transform:uppercase;
    color:var(--arcano); margin:0 0 14px;
  }}
  h1 {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    font-size:clamp(1.5rem,4.4vw,2.4rem); font-weight:700; letter-spacing:-.025em;
    line-height:1.12; margin:0 0 16px; text-wrap:balance;
  }}
  header.top p {{ margin:0 0 12px; color:var(--suave); }}
  .marcador {{
    display:grid; gap:1px; margin:34px 0 0; padding:0; list-style:none;
    grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    background:var(--linea); border:1px solid var(--linea);
  }}
  .marcador li {{ background:var(--papel); padding:14px 16px; }}
  .marcador b {{
    display:block; font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    font-size:1.7rem; font-weight:700; font-variant-numeric:tabular-nums;
    line-height:1.1; letter-spacing:-.02em;
  }}
  .marcador span {{ font-size:.76rem; color:var(--suave); }}
  .marcador li.alerta b {{ color:var(--mal); }}
  h2 {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    font-size:.78rem; letter-spacing:.18em; text-transform:uppercase;
    color:var(--suave); margin:64px 0 6px; padding-bottom:10px;
    border-bottom:1px solid var(--linea);
  }}
  .intro {{ max-width:64ch; color:var(--suave); margin:14px 0 26px; }}
  .intro strong {{ color:var(--tinta); }}
  .grupo {{ margin:0 0 22px; }}
  .gh {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:9px; }}
  .chip {{
    width:19px; height:19px; border-radius:3px; background:var(--c);
    border:1px solid var(--linea); flex:none;
  }}
  .gh code {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    font-size:.86rem; font-weight:700;
  }}
  .sello {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    font-size:.62rem; letter-spacing:.09em; text-transform:uppercase;
    font-weight:700; padding:2px 8px; border-radius:2px;
  }}
  .ok .sello {{ background:color-mix(in srgb,var(--bien) 18%,transparent); color:var(--bien); }}
  .mal .sello {{ background:color-mix(in srgb,var(--mal) 18%,transparent); color:var(--mal); }}
  .cuenta {{ font-size:.76rem; color:var(--suave); margin-left:auto;
             font-variant-numeric:tabular-nums; }}
  .tira {{ display:flex; gap:8px; overflow-x:auto; padding-bottom:6px; }}
  .tira .sp {{ flex:0 0 106px; }}
  .rejilla {{
    display:grid; gap:9px; grid-template-columns:repeat(auto-fill,minmax(106px,1fr));
  }}
  .sp {{ margin:0; display:flex; flex-direction:column; gap:5px; }}
  .lz {{
    display:flex; align-items:center; justify-content:center; height:112px;
    padding:6px; border:1px solid var(--linea); border-radius:2px;
    background-color:var(--tablero); overflow:hidden;
    background-image:
      linear-gradient(45deg,transparent 75%,color-mix(in srgb,var(--tinta) 8%,transparent) 75%),
      linear-gradient(-45deg,transparent 75%,color-mix(in srgb,var(--tinta) 8%,transparent) 75%),
      linear-gradient(45deg,color-mix(in srgb,var(--tinta) 8%,transparent) 25%,transparent 25%),
      linear-gradient(-45deg,color-mix(in srgb,var(--tinta) 8%,transparent) 25%,transparent 25%);
    background-size:12px 12px; background-position:0 0,0 6px,6px -6px,-6px 0;
  }}
  .lz img {{ image-rendering:pixelated; max-width:100%; max-height:100%; }}
  figcaption {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    font-size:.62rem; color:var(--suave); display:flex; flex-direction:column;
    line-height:1.35; word-break:break-word;
  }}
  .dim {{ opacity:.6; font-variant-numeric:tabular-nums; }}
  .tabla-wrap {{ overflow-x:auto; margin-top:20px; }}
  table {{ border-collapse:collapse; width:100%; min-width:520px; font-size:.86rem; }}
  th, td {{ text-align:left; padding:11px 13px; border-bottom:1px solid var(--linea);
            vertical-align:top; }}
  th {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace; font-size:.66rem;
    letter-spacing:.13em; text-transform:uppercase; color:var(--suave);
  }}
  td.n {{ font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
          font-variant-numeric:tabular-nums; font-weight:700; white-space:nowrap; }}
  .coste {{ font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
            font-size:.72rem; padding:2px 7px; border-radius:2px; white-space:nowrap;
            background:color-mix(in srgb,var(--oro) 20%,transparent); color:var(--oro); }}
  .coste.libre {{ background:color-mix(in srgb,var(--bien) 18%,transparent); color:var(--bien); }}
  .hecho {{
    display:flex; align-items:baseline; gap:10px; flex-wrap:wrap; margin:20px 0 6px;
    padding:14px 16px; border:1px solid var(--linea); border-radius:2px;
    background:var(--papel); border-left:3px solid var(--bien);
  }}
  .hecho b {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace; color:var(--bien);
    font-size:.68rem; letter-spacing:.13em; text-transform:uppercase;
  }}
  .hecho span {{ color:var(--suave); font-size:.9rem; }}
  .retirados {{
    display:flex; gap:16px; flex-wrap:wrap; list-style:none; margin:14px 0 26px; padding:0;
  }}
  .retirados li {{ display:flex; align-items:center; gap:7px; }}
  .retirados code {{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace; font-size:.76rem;
    text-decoration:line-through; opacity:.65;
  }}
  .retirados .dim {{ font-size:.72rem; }}
  .parejas {{
    display:grid; gap:14px; margin-top:22px;
    grid-template-columns:repeat(auto-fill,minmax(250px,1fr));
  }}
  .carta {{
    background:var(--papel); border:1px solid var(--linea); border-radius:2px;
    padding:11px 11px 9px;
  }}
  .carta h3 {{
    margin:0 0 9px; font-size:.82rem; font-weight:600;
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  }}
  .par {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; }}
  .par .lz {{ height:140px; }}
  .par .ahora figcaption {{ color:var(--bien); font-weight:700; }}
</style>

<header class="top">
  <p class="eyebrow">Mystic Emporium &middot; auditor&iacute;a de arte</p>
  <h1>Qu&eacute; sigue rompiendo el contrato</h1>
  <p>Barrido de los <strong>{n_obj} objetos</strong> que el juego usa de verdad
  &mdash; suelos, VFX y assets hu&eacute;rfanos quedan fuera, porque el contrato
  no les pide lo mismo o porque no se ven.</p>
  <p>El contorno lo decide una m&eacute;trica objetiva. La <em>factura</em> del dibujo
  y la perspectiva las decide el ojo: est&aacute; probado que ning&uacute;n umbral
  separa un frontal de un 3/4.</p>
  <ul class="marcador">
    <li><b>{n_fuera}</b><span>con el contorno fuera de contrato</span></li>
    <li class="alerta"><b>{n_crudos}</b><span>de factura pobre (bloques y palotes)</span></li>
    <li><b>{n_colores}</b><span>colores de contorno de m&aacute;s conviviendo</span></li>
    <li><b>{n_huerf}</b><span>hu&eacute;rfanos: no rediseñar</span></li>
  </ul>
</header>

<h2>1 &middot; Contornos, unificados</h2>
<p class="intro">El contrato fija <strong>#2b1b35</strong> para lo arcano y
<strong>#21181b</strong> para los objetos Minish. Conviv&iacute;an otros tres, cada
uno consistente en decenas de sprites: lotes distintos de PixelLab que se
quedaron con el tinte que eligi&oacute; el modelo. El <strong>#2f354f</strong> era
azulado y el <strong>#52333f</strong> un ciruela claro &mdash; esos dos se
notaban a simple vista.</p>
<div class="hecho">
  <b>Resuelto</b>
  <span>256 PNG recoloreados. Se migraron solo los p&iacute;xeles que ya eran
  contorno: oscuros y casi neutros, para no tocar los rellenos verdes, marrones
  ni el p&uacute;rpura arcano <code>#3a2058</code>, que son colores legítimos.
  Los originales quedan en <code>art_sources/redesign/originales_contorno/</code>.</span>
</div>
<p class="intro" style="margin-bottom:0">Tintes retirados ({n_antes} sprites):</p>
{retirados}
{contornos}

<h2>2 &middot; La vara de medir: los que ya cumplen</h2>
<p class="intro">Estos salieron bien y marcan el list&oacute;n. Todo lo dem&aacute;s
deber&iacute;a leerse como parte de la misma familia.</p>
<div class="tira">{referencia}</div>

<h2>3 &middot; Los {n_org} org&aacute;nicos, rehechos</h2>
<p class="intro">Estos son los que el generador por c&oacute;digo no pod&iacute;a
dibujar: silueta irregular, nada de rectas. Vienen de PixelLab a 64&times;64 y
bajan por divisi&oacute;n entera a 32 o 16, con la base anclada al suelo. Ambas
columnas al mismo zoom.</p>
<div class="parejas">{organicos}</div>

<h2>4 &middot; {n_pend} objetos de factura pobre, pendientes</h2>
<p class="intro">Aqu&iacute; el problema no es el color del contorno sino el dibujo:
bloques, palotes y manchas que no se leen a su tama&ntilde;o real. Casi todos son
los que a&uacute;n vienen del generador por c&oacute;digo antiguo. Compara la
mancha verde del <em>bonsai</em> o el palo del <em>garden_gnome</em> con el
list&oacute;n de arriba.</p>
<div class="rejilla">{crudos}</div>

<h2>5 &middot; Rutas de arreglo</h2>
<div class="tabla-wrap">
<table>
  <thead><tr><th>Defecto</th><th>Cu&aacute;ntos</th><th>C&oacute;mo se arregla</th><th>Coste</th></tr></thead>
  <tbody>
    <tr>
      <td>Contorno fuera de contrato</td>
      <td class="n">{n_fuera}</td>
      <td>Recoloreado por lotes: se sustituye el tinte del borde por el del
          contrato y se deja todo lo dem&aacute;s intacto. No hay que redibujar nada.</td>
      <td><span class="coste libre">0 generaciones</span></td>
    </tr>
    <tr>
      <td>Factura pobre</td>
      <td class="n">{n_crudos}</td>
      <td>Redibujo real. Los org&aacute;nicos (setas, calabaza, bonsai, estanque)
          por PixelLab; los geom&eacute;tricos (estanter&iacute;as, relojes de pared,
          marcos) salen mejor y m&aacute;s baratos por c&oacute;digo.</td>
      <td><span class="coste">~40 generaciones</span></td>
    </tr>
    <tr>
      <td>Cara superior visible (3/4)</td>
      <td class="n">8</td>
      <td>Pozo, fuente, estanque, sendero, comederos y pila para p&aacute;jaros,
          brasero. PixelLab siempre les dibuja la tapa: hay que construir la
          perspectiva por c&oacute;digo, no pedirla.</td>
      <td><span class="coste libre">0 generaciones</span></td>
    </tr>
  </tbody>
</table>
</div>
"""


if __name__ == "__main__":
    main()
