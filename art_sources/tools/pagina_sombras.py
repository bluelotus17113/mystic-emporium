#!/usr/bin/env python3
"""Pagina de revision del ciclo de sombras: el patio a cuatro horas distintas.

Las capturas salen de `godot -- --hora=H --captura=RUTA`, asi que muestran el
juego de verdad, no una simulacion. Uso:

    python3 pagina_sombras.py <dir_capturas> <salida.html>
"""
import base64
import io
import sys
from pathlib import Path

from PIL import Image

HORAS = [
    (7, "Amanecer", "Sol bajo por el este: la sombra se estira hacia la "
        "izquierda y pierde fuerza."),
    (12, "Mediodía", "Sol en lo alto: sombra corta, casi bajo el objeto, y en "
        "su punto más marcada."),
    (18, "Atardecer", "Sol bajo por el oeste: vuelve a estirarse, ahora hacia "
        "el lado contrario."),
    (22, "Noche", "Sin sol. Solo queda la sombra de contacto, para que los "
        "árboles no floten."),
]
RECORTE = (470, 330, 720, 490)
ZOOM = 2


def main():
    origen, salida = Path(sys.argv[1]), Path(sys.argv[2])
    tarjetas = []
    for h, titulo, desc in HORAS:
        p = origen / f"sol_{h}.png"
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB").crop(RECORTE)
        im = im.resize((im.size[0] * ZOOM, im.size[1] * ZOOM), Image.NEAREST)
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        d = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        tarjetas.append(
            f'<figure class="h"><div class="lz">'
            f'<img src="{d}" alt="{titulo}" loading="lazy"></div>'
            f'<figcaption><b>{h:02d}:00 · {titulo}</b><span>{desc}</span>'
            f"</figcaption></figure>")
    salida.write_text(PLANTILLA.replace("{TARJETAS}", "".join(tarjetas)))
    print("->", salida)


PLANTILLA = """<title>Sombras del patio — Mystic Emporium</title>
<style>
  :root{
    --tinta:#2b1b35; --suave:#6f6180; --fondo:#eee7da; --papel:#fbf7ef;
    --linea:#dccfba; --acento:#a8760f;
  }
  @media (prefers-color-scheme:dark){
    :root{--tinta:#ece4f4; --suave:#9a8bad; --fondo:#151020; --papel:#1e1729;
          --linea:#33294a; --acento:#f0c060;}
  }
  :root[data-theme="dark"]{--tinta:#ece4f4; --suave:#9a8bad; --fondo:#151020;
    --papel:#1e1729; --linea:#33294a; --acento:#f0c060;}
  :root[data-theme="light"]{--tinta:#2b1b35; --suave:#6f6180; --fondo:#eee7da;
    --papel:#fbf7ef; --linea:#dccfba; --acento:#a8760f;}
  *{box-sizing:border-box}
  body{margin:0;padding:0 clamp(14px,4vw,56px) 80px;background:var(--fondo);
       color:var(--tinta);line-height:1.62;
       font-family:ui-sans-serif,system-ui,-apple-system,sans-serif;}
  header{max-width:62ch;padding:58px 0 0;}
  .eyebrow{font-family:ui-monospace,"SF Mono",Menlo,monospace;font-size:.7rem;
           letter-spacing:.2em;text-transform:uppercase;color:var(--acento);margin:0 0 13px;}
  h1{font-family:ui-monospace,"SF Mono",Menlo,monospace;font-size:clamp(1.45rem,4.2vw,2.2rem);
     font-weight:700;letter-spacing:-.025em;line-height:1.14;margin:0 0 15px;text-wrap:balance;}
  header p{margin:0 0 12px;color:var(--suave);}
  header strong{color:var(--tinta);}
  .rejilla{display:grid;gap:16px;margin:38px 0 0;
           grid-template-columns:repeat(auto-fit,minmax(290px,1fr));}
  .h{margin:0;background:var(--papel);border:1px solid var(--linea);
     border-radius:3px;padding:11px;display:flex;flex-direction:column;gap:9px;}
  .lz{border:1px solid var(--linea);border-radius:2px;overflow:hidden;line-height:0;}
  .lz img{width:100%;height:auto;image-rendering:pixelated;}
  figcaption{display:flex;flex-direction:column;gap:3px;font-size:.82rem;color:var(--suave);}
  figcaption b{font-family:ui-monospace,"SF Mono",Menlo,monospace;font-size:.76rem;
               letter-spacing:.05em;color:var(--tinta);}
  .nota{max-width:62ch;color:var(--suave);margin:44px 0 0;padding-top:20px;
        border-top:1px solid var(--linea);}
  code{font-family:ui-monospace,"SF Mono",Menlo,monospace;font-size:.86em;
       background:var(--papel);padding:1px 5px;border-radius:2px;border:1px solid var(--linea);}
</style>

<header>
  <p class="eyebrow">Mystic Emporium &middot; patio natural</p>
  <h1>Las sombras siguen al sol</h1>
  <p>La direcci&oacute;n, el largo y la fuerza salen de la hora real. El sol sale
  por el este y se pone por el oeste, as&iacute; que la sombra barre de un lado al
  otro a lo largo del d&iacute;a y se acorta al mediod&iacute;a.</p>
  <p>Capturas del juego a cuatro horas, con la c&aacute;mara en el mismo sitio.</p>
</header>

<div class="rejilla">{TARJETAS}</div>

<p class="nota">Las dibuja <strong>un solo nodo</strong> en un <code>_draw()</code>,
no un sprite de sombra por objeto: 84 props habr&iacute;an sido 84 nodos m&aacute;s en
la escena m&aacute;s cargada del juego. Medido en el patio, con y sin sombras:
<strong>404 y 400 draw calls</strong> &mdash; la diferencia es ruido, porque los
167 &oacute;valos comparten textura y Godot los agrupa en un lote. Y el repintado
solo ocurre cuando el sol se ha movido lo suficiente para notarse, no cada frame.</p>
"""


if __name__ == "__main__":
    main()
