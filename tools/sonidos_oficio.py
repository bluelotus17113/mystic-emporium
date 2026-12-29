#!/usr/bin/env python3
"""Sonidos del toque, las mezclas y la villa. Todo en la misma escala (re mayor
pentatónica) para que, si coinciden, suenen juntos.

    python3 tools/sonidos_oficio.py
"""
import pathlib
import wave

import numpy as np

DEST = pathlib.Path(__file__).resolve().parent.parent / "godot/audio/sfx"
SR = 44100
RE, MI, FA, LA, SI = 587.33, 659.26, 739.99, 880.0, 987.77
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(SR * d)) / SR


def env(x, ataque=.004, cae=5.0):
    d = x[-1]
    return np.minimum(x / ataque, 1) * np.exp(-cae * x / d) * np.clip((d - x) / .02, 0, 1)


def campana(f, d=.7, cae=5.0, parciales=((1, 1), (2.76, .35), (5.4, .12))):
    x = t(d)
    return sum(a * np.sin(2 * np.pi * f * k * x) * np.exp(-cae * k ** .6 * x / d) for k, a in parciales) * env(x, cae=.5)


def madera(f, d=.12):
    x = t(d)
    return np.sin(2 * np.pi * (f + f * .6 * np.exp(-x * 90)) * x) * env(x, .001, 7)


def soplo(d, bajo, alto, forma):
    """Ruido entre dos frecuencias (filtrado por espectro) con una envolvente."""
    n = int(SR * d)
    s = np.fft.rfft(rng.normal(0, 1, n)); fr = np.fft.rfftfreq(n, 1 / SR)
    s *= np.exp(-((np.log2(np.maximum(fr, 1)) - np.log2((bajo * alto) ** .5)) / (np.log2(alto / bajo) / 2)) ** 2)
    y = np.fft.irfft(s, n)
    return y / np.abs(y).max() * forma(np.linspace(0, 1, n))


def desliza(f0, f1, d, forma):
    x = np.linspace(0, 1, int(SR * d))
    return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** x) / SR) * forma(x)


def junta(*partes):
    """partes: (segundo en que entra, volumen, onda)"""
    n = max(int(a * SR) + len(o) for a, _, o in partes)
    y = np.zeros(n)
    for a, v, o in partes:
        i = int(a * SR); y[i:i + len(o)] += v * o
    return y


def burbuja(f, d=.11):
    return desliza(f, f * 2.1, d, lambda x: np.sin(np.pi * x) ** .7 * (1 - x * .5))


arco = lambda x: np.sin(np.pi * x)
golpe = lambda x: np.exp(-6 * x) * np.minimum(x / .01, 1)

SONIDOS = {
    # un material por estación; el acierto cambia el tono al reproducirlo
    "toque_caldero": (.40, junta((0, 1, burbuja(300)), (.07, .7, burbuja(430, .09)), (0, .35, soplo(.25, 300, 1200, arco)))),
    "toque_forja": (.50, junta((0, .9, campana(RE, .5, 6, ((1, 1), (2.32, .7), (4.25, .5), (6.6, .3)))), (0, .6, madera(170)), (0, .3, soplo(.05, 2000, 9000, golpe)))),
    "toque_runa": (.36, junta((0, 1, campana(LA, .8)), (.05, .3, campana(LA * 2, .6)))),
    "toque_pluma": (.30, junta((0, .9, soplo(.16, 2500, 8000, arco)), (.12, .5, soplo(.09, 3000, 9000, arco)))),
    "toque_invocar": (.45, junta((0, .9, desliza(RE / 4, RE / 2, .35, arco)), (0, .4, soplo(.4, 200, 900, arco)), (.2, .4, campana(RE, .6)))),
    "toque_lente": (.32, junta((0, .5, madera(900, .04)), (.04, .9, campana(SI * 1.5, .7, 4)))),
    "toque_fallo": (.34, junta((0, 1, madera(150, .16)), (.03, .3, soplo(.1, 150, 600, golpe)))),
    "toque_buena": (.40, junta((0, .8, campana(FA, .6)), (.09, 1, campana(LA, .8)))),
    "toque_perfecta": (.48, junta(*[(i * .075, .8 + .1 * i, campana(f, .9)) for i, f in enumerate((RE, FA, LA, RE * 2))], (.3, .25, soplo(.7, 5000, 12000, lambda x: arco(x) ** 2)))),
    # mezclas
    "mezcla_nada": (.34, junta((0, 1, burbuja(170, .2)), (.16, .8, burbuja(120, .22)), (.1, .3, soplo(.3, 200, 700, arco)))),
    "mezcla_cerca": (.40, junta((0, .8, burbuja(300)), (.1, .8, burbuja(400)), (.2, .8, burbuja(520)), (.28, .5, campana(MI, .7)))),
    "mezcla_nueva": (.50, junta((0, .7, soplo(.5, 400, 5000, lambda x: x ** 2 * (x < .97))), (.45, .6, madera(120, .2)),
                               *[(.48 + i * .09, .8, campana(f, 1.2, 4)) for i, f in enumerate((RE, LA, RE * 2, FA * 2))])),
    # villa
    "villa_restaura": (.50, junta(*[(i * .13, .8, madera(240 + 40 * (i % 3), .1)) for i in range(6)], (.1, .3, soplo(.9, 400, 2500, arco)),
                                 *[(.85 + i * .1, .8, campana(f, 1.5, 4)) for i, f in enumerate((RE, FA, LA, RE * 2))], (.85, .5, campana(RE / 2, 1.6, 4)))),
    "villa_cohete": (.36, junta((0, .5, desliza(500, 1500, .5, lambda x: arco(x) * .8)), (.5, 1, soplo(.7, 90, 900, golpe)),
                               (.62, .35, soplo(.9, 4000, 11000, lambda x: golpe(x) * (rng.random(len(x)) > .6))))),
    "villa_hola": (.34, junta((0, .9, campana(LA, .35, 5, ((1, 1), (2, .3)))), (.1, 1, campana(RE * 2, .5, 5, ((1, 1), (2, .3)))))),
}

if __name__ == "__main__":
    for nombre, (pico, y) in SONIDOS.items():
        y = y / np.abs(y).max() * pico
        with wave.open(str(DEST / f"{nombre}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        print(f"{nombre:16} {len(y) / SR:.2f} s  pico {pico:.2f}  rms {np.sqrt((y ** 2).mean()):.3f}")
