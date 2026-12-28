# -*- coding: utf-8 -*-
"""Pagina de estado de las decoraciones: que se salva, que no, y con que prueba."""
import base64, io, sys
from pathlib import Path
from PIL import Image

A = Path(__file__).parent
G = Path('/home/vaknadesu/Proyectos/MysticEmporium/godot/art/sprites/environment')
Z = 5

BUENOS = ['apple_tree','flower_vase','garden_arch','palm_plant','lantern','scarecrow','torch_stake','signpost']
MALOS  = ['garden_patch','stone_path','garden_pond','picnic_set','wheelbarrow','fountain',
          'wishing_well','birdfeeder','birdhouse','bird_bath','garden_bench','brazier','fallen_log']

def d64(p):
    im = Image.open(p).convert('RGBA'); b = io.BytesIO(); im.save(b, format='PNG')
    return f"data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}", im.size

def pane(t, p, cls=''):
    if not Path(p).exists(): return ''
    d, s = d64(p)
    return (f'<figure class="pane {cls}"><div class="lz"><img src="{d}" '
            f'style="width:{s[0]*Z}px;height:{s[1]*Z}px" alt="{t}"></div>'
            f'<figcaption>{t}<span class="dim">{s[0]}&times;{s[1]}</span></figcaption></figure>')

def carta(n, panes, veredicto, cls):
    return (f'<article class="carta {cls}"><h3>{n.replace("_"," ")}'
            f'<span class="sello">{veredicto}</span></h3>'
            f'<div class="par">{"".join(panes)}</div></article>')

buenos = ''.join(carta(n, [pane('antes', G/f'decoration_{n}.png'),
                           pane('PixelLab', A/f'recuperados_A/decoration_{n}.png','ok')],
                       'se queda','bien') for n in BUENOS)
malos = ''.join(carta(n, [pane('antes', G/f'decoration_{n}.png'),
                          pane('PixelLab (3/4)', A/f'recuperados_A/decoration_{n}.png','mal')],
                      'rompe el contrato','fallo') for n in MALOS)
pruebas = ''.join([
  carta('birdfeeder — las cuatro recetas', [
     pane('antes', G/'decoration_birdfeeder.png'),
     pane('A sin ancla', A/'recuperados_A/decoration_birdfeeder.png','mal'),
     pane('C f90 + paleta', A/'pixellab_64/decoration_birdfeeder.png','mal'),
     pane('C f50 sin paleta', A/'cafinada_decoration_birdfeeder.png','ok')], 'ninguna limpia','prueba'),
  carta('wishing_well — el ancla propaga el 3/4', [
     pane('antes (ya era 3/4)', G/'decoration_wishing_well.png'),
     pane('A sin ancla', A/'recuperados_A/decoration_wishing_well.png','mal'),
     pane('C f50 afinada', A/'cafinada_decoration_wishing_well.png','mal')], 'sigue en 3/4','prueba'),
])
sys.stdout.write(open(A/'plantilla_estado.html').read()
                 .replace('{{BUENOS}}', buenos).replace('{{MALOS}}', malos)
                 .replace('{{PRUEBAS}}', pruebas))
