#!/usr/bin/env python3
"""Efectos y ambientes del juego. Los tonos van en la misma escala que
sonidos_oficio.py (re mayor pentatónica) para que lo que coincida suene junto.

    python3 tools/sonidos_juego.py            todo
    python3 tools/sonidos_juego.py paso ola   solo lo que empiece así
"""
import subprocess
import sys
import wave

import numpy as np

from sonidos_oficio import (DEST, FA, LA, MI, RE, SI, SR, arco, burbuja, campana, desliza, golpe, junta, madera, soplo, t)

rng = np.random.default_rng(11)


def cuerda(f, d=.9, brillo=.5):
    """Cuerda pulsada (Karplus-Strong): arpa de juguete."""
    n = int(SR / f)
    y = np.zeros(int(SR * d)); b = rng.uniform(-1, 1, n)
    b = brillo * b + (1 - brillo) * np.convolve(np.r_[b, b], np.ones(9) / 9, "same")[:n]
    for i in range(0, len(y), n):
        y[i:i + n] = b[:len(y) - i]
        b = .996 * (.5 * b + .5 * np.roll(b, 1))
    x = t(d) * SR
    y = np.interp(x * f * n / SR, x, y)      # el periodo entero desafina los agudos
    return y * np.minimum(x / 90, 1) * np.clip((d - t(d)) / .08, 0, 1)


def sala(y, d=.35, cuanto=.16):
    """Un poco de habitación: sin ella los efectos suenan pegados al oído."""
    cola = soplo(d, 300, 5000, lambda x: np.exp(-6 * x))
    n = len(y) + len(cola)
    h = np.fft.irfft(np.fft.rfft(y, n) * np.fft.rfft(cola, n), n)
    s = np.r_[y, np.zeros(len(cola))]
    return s + h / (np.abs(h).max() + 1e-9) * np.abs(y).max() * cuanto


def arpegio(notas, paso, voz, sube=.05):
    return junta(*[(i * paso, .8 + sube * i, voz(f)) for i, f in enumerate(notas)])


def grave(f0, f1, d):
    return desliza(f0, f1, d, golpe)


cel = lambda f: campana(f, .9, 5, ((1, 1), (2, .25), (4, .08)))      # celesta: la voz de los premios
R, F, L, S, M = RE, FA, LA, SI, MI


def paso(bajo, alto, d, cuerpo):
    dentro = junta((0, 1, soplo(d, bajo, alto, lambda x: arco(x ** .6) * np.exp(-2 * x))), (d * .35, .5, soplo(d * .6, bajo * 1.2, alto, golpe)))
    return junta((0, 1, dentro), (0, cuerpo, madera(rng.uniform(95, 125), .07)))


def ogro(f0, f1, d):
    x = np.linspace(0, 1, int(SR * d)); fase = np.cumsum(f0 * (f1 / f0) ** x) / SR
    voz = sum(np.sin(2 * np.pi * k * fase) / k * np.exp(-((k * f0 - 420) / 420) ** 2) for k in range(1, 14))
    return voz * arco(x ** .5) * (1 + .3 * np.sin(2 * np.pi * 27 * x * d))


def cuerno(f, d):
    x = t(d); vib = f * (1 + .004 * np.sin(2 * np.pi * 5 * x))
    fase = np.cumsum(vib) / SR; abre = np.clip(x / .25, 0, 1)
    return sum(np.sin(2 * np.pi * k * fase) / k * abre ** (k * .5) for k in range(1, 7)) * np.clip(x / .05, 0, 1) * np.clip((d - x) / .25, 0, 1)


def maullido(f0, f1, d):
    x = np.linspace(0, 1, int(SR * d)); f = f0 + (f1 - f0) * np.sin(np.pi * x ** .7)
    fase = np.cumsum(f) / SR; boca = 700 + 900 * np.sin(np.pi * x)
    return sum(np.sin(2 * np.pi * k * fase) * np.exp(-((k * f - boca) / 600) ** 2) for k in range(1, 9)) * arco(x) ** .7


SONIDOS = {
    # interfaz: cortos, mates y por debajo de todo lo demás
    "ui_hover": (.10, junta((0, 1, madera(520, .035)))),
    "ui_click": (.24, junta((0, 1, madera(330, .06)), (0, .25, soplo(.02, 1500, 5000, golpe)))),
    "ui_open": (.24, junta((0, .5, soplo(.16, 900, 4500, arco)), (.03, .7, cuerda(R, .35, .3)), (.09, .7, cuerda(L, .4, .3)))),
    "ui_close": (.20, junta((0, .5, soplo(.14, 700, 3200, arco)), (.02, .7, cuerda(L, .3, .3)), (.08, .6, cuerda(R, .35, .3)))),
    "menu_select": (.22, junta((0, 1, madera(420, .07)), (.02, .4, cuerda(F, .3, .3)))),
    "notification": (.30, sala(arpegio((L, R * 2), .11, cel))),
    # construir
    "build_place": (.44, sala(junta((0, 1, madera(130, .16)), (.05, .6, madera(210, .1)), (0, .3, soplo(.12, 300, 1800, golpe))))),
    "build_error": (.26, junta((0, 1, madera(165, .12)), (.11, .9, madera(130, .16)))),
    "build_quita": (.38, sala(junta((0, .8, madera(200, .1)), (.07, .8, madera(150, .12)), (.15, .7, madera(105, .16)), (.03, .5, soplo(.3, 250, 1600, golpe))))),
    "mejora": (.36, sala(junta((0, .7, madera(240, .08)), (.09, .7, madera(300, .08)), (.18, .6, arpegio((R, L, R * 2), .07, cel))))),
    "tala": (.46, sala(junta((0, .9, madera(170, .09)), (.02, .5, soplo(.08, 700, 3500, golpe)), (.22, .7, soplo(.5, 250, 2600, lambda x: arco(x) ** 2)), (.55, 1, grave(120, 60, .25))))),
    "pico": (.16, sala(junta((0, 1, campana(L * 4, .16, 22, ((1, 1), (2.7, .5), (5.1, .2)))), (0, .6, madera(210, .05)), (.01, .3, soplo(.06, 1500, 6000, golpe))), .2, .1)),
    "hacha": (.20, sala(junta((0, 1, madera(190, .08)), (0, .35, soplo(.05, 600, 2800, golpe))), .2, .1)),
    "recoge": (.20, junta((0, .7, soplo(.07, 900, 3800, golpe)), (.03, .8, burbuja(420, .07)))),
    # tienda
    "coin_pickup": (.30, sala(junta((0, .8, campana(S * 2, .25, 6, ((1, 1), (2.41, .5), (3.9, .2)))), (.06, 1, campana(MI * 4, .45, 6, ((1, 1), (2.41, .4), (3.9, .15))))), .2, .1)),
    "doorbell": (.30, sala(junta((0, 1, campana(L * 2, .8)), (.13, .8, campana(F * 2, 1.0)), (.02, .2, campana(L * 2 * 1.013, .7))))),
    "order_complete": (.40, sala(junta((0, .5, madera(200, .08)), (.03, 1, arpegio((R, F, L), .09, cel)), (.3, .5, campana(R * 2, 1.0, 4))))),
    # taller
    "craft_bubble": (.32, junta((0, .9, burbuja(260, .13)), (.09, .7, burbuja(380, .1)), (.17, .8, burbuja(310, .12)), (.3, .5, burbuja(560, .07)))),
    "forge_clang": (.42, sala(junta((0, 1, campana(R * .75, .6, 6, ((1, 1), (2.32, .6), (4.25, .4), (6.6, .2)))), (0, .7, madera(150, .1)), (.16, .35, campana(R * .75, .5, 7, ((1, 1), (2.32, .6), (4.25, .3))))))),
    # premios: la misma idea, cada vez más larga
    "level_up": (.40, sala(arpegio((R, F, L, R * 2), .08, lambda f: junta((0, 1, cuerda(f, .8)), (0, .6, cel(f)))))),
    "achievement_unlock": (.44, sala(junta((0, 1, arpegio((R, L, R * 2, F * 2), .1, cel)), (0, .5, cuerda(R / 2, 1.3)), (.4, .15, soplo(.8, 5000, 11000, lambda x: arco(x) ** 2))), .6)),
    "research_complete": (.42, sala(junta((0, .35, soplo(.3, 2000, 7000, arco)), (.12, .9, arpegio((M, L, S, M * 2), .12, cel)), (.12, .5, cuerda(L / 2, 1.4))), .7)),
    "estudio_empieza": (.28, sala(junta((0, .7, soplo(.2, 2200, 7000, arco)), (.16, .6, soplo(.14, 2600, 8000, arco)), (.3, .8, cel(M))))),
    "puerta": (.30, sala(junta((0, .8, madera(210, .07)), (.03, .35, desliza(120, 190, .2, lambda x: arco(x) * (1 + .7 * np.sign(np.sin(x * 120))))), (.2, .5, madera(135, .12))), .3, .15)),
    "cofre": (.46, sala(junta((0, .5, desliza(180, 320, .3, lambda x: arco(x) * (1 + .6 * np.sign(np.sin(x * 160))))), (.28, .8, madera(110, .14)),
                             (.36, .9, arpegio((R, F, L, R * 2, F * 2), .07, cel)), (.5, .2, soplo(.9, 5000, 11000, lambda x: arco(x) ** 2))), .5)),
    "hallazgo": (.42, sala(junta((0, .8, arpegio((L / 2, R, M, L), .14, lambda f: cuerda(f, 1.4))), (.5, .6, campana(R * 2, 1.4, 4))), .7)),
    "claro": (.22, sala(junta((0, .7, soplo(.9, 500, 3000, lambda x: arco(x) ** 1.5)), (.25, .5, cuerda(M, .8, .3)), (.4, .5, cuerda(L, .9, .3))), .5, .25)),
    "portal": (.30, sala(junta((0, .7, soplo(.9, 250, 2600, lambda x: arco(x) ** 1.4)), (0, .5, desliza(150, 420, .7, arco)), (.3, .5, arpegio((M, L, M * 2), .09, cel))), .7, .3)),
    "escoba": (.22, sala(junta((0, 1, soplo(.8, 500, 3600, lambda x: arco(x ** .6))), (.1, .25, desliza(420, 760, .5, arco))), .5, .2)),
    # criaturas y agua
    "gato": (.26, junta((0, 1, maullido(520, 760, .34)))),
    "mascota_perro": (.30, junta((0, 1, maullido(300, 430, .11)), (.02, .35, soplo(.07, 500, 2200, golpe)), (.19, .9, maullido(320, 470, .12)))),
    "mascota_suave": (.22, junta((0, .8, maullido(820, 1150, .10)), (.13, 1, maullido(900, 1320, .13)))),
    "mascota_dragon": (.28, junta((0, 1, maullido(380, 620, .30)), (.16, .5, soplo(.28, 700, 4200, arco)), (.2, .3, desliza(500, 260, .2, arco)))),
    "chapuzon": (.34, junta((0, .8, soplo(.22, 500, 3500, golpe)), (.05, .8, burbuja(240, .14)), (.16, .5, burbuja(360, .1)))),
    "pica": (.40, junta((0, 1, burbuja(520, .08)), (.1, 1, burbuja(620, .08)), (.02, .3, soplo(.12, 900, 4000, golpe)))),
    # pasos, por lo que se pisa
    **{f"paso_hierba_{i}": (.16, paso(500, 2600, .11, .25)) for i in (1, 2, 3)},
    **{f"paso_madera_{i}": (.20, paso(300, 1500, .06, 1.4)) for i in (1, 2, 3)},
    **{f"paso_arena_{i}": (.15, paso(700, 3800, .14, .08)) for i in (1, 2, 3)},
    **{f"paso_nieve_{i}": (.17, junta(*[(k * .022, 1 - k * .12, paso(900, 3200, .05, .1)) for k in range(6)])) for i in (1, 2, 3)},
    # asedio
    "siege_horn": (.50, sala(junta((0, .8, cuerno(R / 4, .7)), (.55, 1, cuerno(L / 4, 1.1))), .8, .3)),
    "wave_alarm": (.40, sala(junta(*[(i * .22, 1, junta((0, 1, grave(150, 62, .3)), (0, .3, soplo(.06, 300, 1500, golpe)))) for i in range(3)]), .4)),
    "ogre_hit": (.42, junta((0, 1, grave(190, 80, .12)), (0, .5, soplo(.07, 400, 2200, golpe)))),
    "ogre_die": (.42, sala(junta((0, .9, ogro(130, 62, .5)), (.32, .9, grave(110, 45, .3))))),
    "tambor": (.52, sala(junta((0, 1, grave(118, 62, .5)), (0, .4, madera(150, .06)), (.42, .8, grave(118, 62, .4)), (.63, .9, grave(140, 74, .45))), .6, .25)),
    "coraza": (.26, sala(junta((0, 1, campana(R * 1.5, .22, 16, ((1, 1), (2.76, .6), (5.4, .3)))), (0, .5, madera(180, .05))), .2, .12)),
    "ascua": (.34, sala(junta((0, .7, soplo(.5, 500, 3600, lambda x: arco(x) ** 1.3)), (0, .4, desliza(260, 620, .4, arco)), (.1, .3, cuerda(L, .5, .4))), .3, .15)),
    "soplido": (.46, sala(junta((0, 1, soplo(1.3, 120, 1400, lambda x: arco(x ** .6) * (1 + .4 * np.sin(x * 34)))), (.1, .4, soplo(1.0, 900, 4200, lambda x: arco(x) ** 2))), .6, .25)),
    "maga_portazo": (.56, sala(junta((0, 1, grave(150, 44, .4)), (0, .9, madera(95, .18)), (0, .5, soplo(.12, 200, 1800, golpe)), (.34, .35, campana(L * 2, .3, 9)), (.52, .25, campana(F * 2.03, .25, 11)), (.64, .18, madera(240, .05))), .6, .25)),
    "maga_campanilla": (.30, sala(junta((0, 1, campana(L, .5, 9, ((1, 1), (1.06, .7), (2.32, .5), (3.7, .2)))), (.15, .8, campana(F, .7, 7, ((1, 1), (1.05, .7), (2.28, .5)))), (0, .25, madera(300, .05)), (.02, .2, soplo(.12, 1200, 4200, golpe))))),
    "maga_estrella": (.44, sala(junta((0, .35, soplo(1.6, 2500, 9000, lambda x: arco(x) ** 2)), (.1, .6, arpegio((R / 2, L / 2, R, F, L, R * 2, F * 2), .16, lambda f: cuerda(f, 1.8))), (.5, .8, arpegio((R, F, L, R * 2, L * 2), .2, cel)), (1.5, .5, campana(R * 4, 1.6, 3))), .9, .3)),
    "siege_victory": (.46, sala(junta((0, .7, arpegio((R / 2, F / 2, L / 2, R), .14, lambda f: cuerno(f, .5))), (.56, .7, arpegio((R, F, L, R * 2), .07, cel))), .7)),
    "siege_defeat": (.36, sala(arpegio((L / 2, F / 2, M / 2, R / 2), .22, lambda f: cuerda(f, 1.2, .3), -.05), .7)),
    "torreta": (.24, junta((0, .7, desliza(700, 330, .1, golpe)), (0, .4, soplo(.06, 1200, 5000, golpe)))),
    "torreta_rayo": (.24, junta((0, .8, soplo(.16, 1800, 7000, lambda x: golpe(x) * (.5 + .5 * np.sign(np.sin(x * 190))))), (0, .4, desliza(1500, 500, .12, golpe)))),
    "torreta_rota": (.44, sala(junta((0, 1, grave(130, 48, .35)), (0, .6, soplo(.3, 200, 2000, golpe)), (.12, .6, madera(170, .1)), (.22, .5, madera(120, .12))))),
    "trampa": (.28, junta((0, .8, madera(260, .05)), (.02, .4, campana(R * 1.5, .15, 7)))),
}

# ── ambientes ─────────────────────────────────────────────────────────────
# Dan la vuelta sin costura: el ruido nace periódico y lo suelto se escribe en círculo.
AR = 32000
DUR = 24.0
N = int(AR * DUR)
X = np.arange(N) / N


def ruido(bajo, alto, estereo=.7):
    """Ruido periódico de esa banda, algo distinto en cada oído."""
    fr = np.fft.rfftfreq(N, 1 / AR)
    forma = np.exp(-((np.log2(np.maximum(fr, 1)) - np.log2((bajo * alto) ** .5)) / (np.log2(alto / bajo) / 2)) ** 2)
    forma /= np.sqrt(np.maximum(fr, 20) / 20)
    a, b, c = [np.fft.irfft(np.fft.rfft(rng.normal(0, 1, N)) * forma, N) for _ in range(3)]
    y = np.stack([(1 - estereo) * a + estereo * b, (1 - estereo) * a + estereo * c])
    return y / y.std()


def vaiven(*ondas, base=.5):
    """Curva lenta que también cierra: suma de senos de vueltas enteras."""
    y = sum(np.sin(2 * np.pi * (k * X + rng.random())) / len(ondas) for k in ondas)
    return np.clip(base + (1 - base) * y, .03, None)


def pon(y, cuando, onda, vol=1.0, pan=0.0):
    i = (int(cuando * AR) + np.arange(len(onda))) % N
    y[0][i] += onda * vol * np.cos((pan + 1) * np.pi / 4)
    y[1][i] += onda * vol * np.sin((pan + 1) * np.pi / 4)


def eco(y, d=1.2, cuanto=.35):
    n = int(AR * d); k = np.zeros((2, N))
    k[:, :n] = rng.normal(0, 1, (2, n)) * np.exp(-6 * np.arange(n) / n)
    k = np.fft.rfft(k); k[:, int(4500 * DUR):] = 0
    h = np.fft.irfft(np.fft.rfft(y) * k, N)
    return y + h / (np.abs(h).max() + 1e-9) * np.abs(y).max() * cuanto


def trino(f, d, sube, vib=0.0, veces=14):
    x = np.arange(int(AR * d)) / (AR * d)
    ff = f * (1 + sube * np.sin(np.pi * x)) * (1 + vib * np.sin(2 * np.pi * veces * x * d * 2))
    return np.sin(2 * np.pi * np.cumsum(ff) / AR) * np.sin(np.pi * x) ** 1.3


def cantos(cuantos, tonos, vol=.3):
    y = np.zeros((2, N)); luego = 0.0
    for k in range(cuantos):
        ini = (k + rng.random() * .7) * DUR / cuantos; pan = rng.uniform(-.8, .8); f = rng.choice(tonos); v = vol * rng.uniform(.35, 1)
        for j in range(rng.integers(2, 6)):
            d = rng.uniform(.06, .15)
            pon(y, ini + luego, trino(f * rng.choice([1, 1.12, .89]), d, rng.uniform(-.15, .25), rng.choice([0, .03])), v, pan)
            luego += d + rng.uniform(.03, .12)
        luego = 0.0
    return eco(y)


def bichos(f, ritmo, voces, vol):
    y = np.zeros((2, N))
    for _ in range(voces):
        pan = rng.uniform(-.9, .9); ff = f * rng.uniform(.93, 1.07); veces = round(DUR * ritmo * rng.uniform(.85, 1.15)); v = vol * rng.uniform(.4, 1); fase = rng.random()
        for k in range(veces):
            if np.sin(2 * np.pi * (k / veces * 3 + fase)) < -.55:
                continue
            for p in range(3):
                x = np.arange(int(AR * .022)) / int(AR * .022)
                pon(y, (k + fase) * DUR / veces + p * .034, np.sin(2 * np.pi * ff * .022 * x) * np.sin(np.pi * x), v, pan)
    return y


def croar(f, d=.32):
    x = np.arange(int(AR * d)) / AR
    voz = sum(np.sin(2 * np.pi * f * k * x) * a for k, a in ((1, .5), (2, 1), (3, .7), (5, .3)))
    return voz * np.clip(np.sin(2 * np.pi * 26 * x), 0, 1) * np.sin(np.pi * x / d) ** .6


def ranas():
    y = np.zeros((2, N))
    for k in range(9):
        ini = (k + rng.random() * .6) * DUR / 9; f = rng.choice([150, 180, 225, 300]); pan = rng.uniform(-.9, .9); v = rng.uniform(.3, 1)
        for j in range(rng.integers(1, 4)):
            pon(y, ini + j * .45, croar(f), v, pan)
    return eco(y)


def gotas(cuantas, bajo, alto, vol, d=.1):
    y = np.zeros((2, N))
    for _ in range(cuantas):
        x = np.linspace(0, 1, int(AR * d * rng.uniform(.6, 1.4))); f = rng.uniform(bajo, alto)
        pon(y, rng.random() * DUR, np.sin(2 * np.pi * np.cumsum(f * 2.1 ** x) / AR) * np.sin(np.pi * x) ** .7, vol * rng.uniform(.2, 1), rng.uniform(-.8, .8))
    return y


def chasquidos(cuantos, vol):
    y = np.zeros((2, N))
    for _ in range(cuantos):
        n = int(AR * rng.uniform(.002, .012))
        pon(y, rng.random() * DUR, np.convolve(rng.normal(0, 1, n), np.ones(3) / 3, "same") * np.exp(-5 * np.arange(n) / n), vol * rng.uniform(.1, 1) ** 2, rng.uniform(-.5, .5))
    return y


def olas():
    y = .10 * ruido(120, 700)
    for k, v in enumerate((1, .75, .9, .65)):
        x = (X - k / 4 - .02 * rng.random()) % 1 * 4
        sube = np.where(x < .3, (x / .3) ** 2, np.exp(-(x - .3) * 4.2)) * (x < 2)
        fuera = np.where(x < .35, 0, np.minimum((x - .35) / .15, 1) * np.exp(-np.maximum(x - .5, 0) * 3.4)) * (x < 2)
        y += v * (.55 * sube * ruido(150, 1400) + .20 * fuera * ruido(1800, 7000))
    return y


def rasgueo(n, brillo):
    """Un trazo de pluma o el roce de una hoja: ruido con cuerpo de `n` segundos."""
    k = int(AR * n); r = np.convolve(rng.normal(0, 1, k + 8), np.ones(8 - brillo) / (8 - brillo), "same")[:k]
    x = np.arange(k) / k
    return (r - np.convolve(r, np.ones(24) / 24, "same")) * np.sin(np.pi * x) ** .7 * (.7 + .3 * np.sin(2 * np.pi * x * rng.uniform(2, 5)))


def pluma():
    """Renglones: unos cuantos trazos seguidos, y una pausa para mojar la pluma."""
    y = np.zeros((2, N)); ahora = 0.0
    while ahora < DUR - 1.4:
        for _ in range(rng.integers(5, 12)):
            d = rng.uniform(.05, .17)
            pon(y, ahora, rasgueo(d, 5), rng.uniform(.4, 1), rng.uniform(-.15, .15)); ahora += d + rng.uniform(.01, .07)
        ahora += rng.uniform(.5, 1.3)
    return y


def paginas():
    y = np.zeros((2, N))
    for k in range(8):
        ini = (k + rng.random() * .6) * DUR / 8
        pon(y, ini, rasgueo(.34, 3), .8, -.2); pon(y, ini + .2, rasgueo(.22, 5), .5, .3)
    return y


def cristales(cuantos, tonos, vol, dura):
    y = np.zeros((2, N))
    for k in range(cuantos):
        x = np.arange(int(AR * dura)) / AR; f = rng.choice(tonos)
        pon(y, (k + rng.random() * .8) * DUR / cuantos, sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * c) for m, a, c in ((1, 1, 3), (2.76, .3, 6), (5.4, .1, 10))) * np.minimum(x * 300, 1),
            vol * rng.uniform(.3, 1), rng.uniform(-.7, .7))
    return y


def zumbido(tonos):
    """Notas tenidas que laten; dan vueltas enteras, así que cierran."""
    return np.stack([sum(np.sin(2 * np.pi * round(f * DUR) * X + fase * i) * vaiven(2 + i, 3 + i, base=.55) / (i + 1) for i, f in enumerate(tonos)) for fase in (0, .6)])


def engranajes():
    y = eco(cristales(7, [LA * 2, MI * 2, SI * 2], .5, 2.2), 1.6, .4)
    for k in range(48):
        x = np.arange(int(AR * .03)) / AR
        pon(y, k * DUR / 48, np.sin(2 * np.pi * (1900 if k % 2 else 1500) * x) * np.exp(-x * 180), .35, -.3 + .6 * (k % 2))
    return y


AMBIENTES = {   # volumen RMS en dB: lo fino de la mezcla va en audio_manager.gd
    "ambient_birds": (-30, lambda: cantos(13, [2300, 2900, 3500, 4100]) + .012 * ruido(200, 900) * vaiven(1, 2)),
    "ambient_wind": (-27, lambda: ruido(110, 480) * vaiven(1, 2, 5) + .25 * ruido(500, 1500) * vaiven(2, 3) ** 2),
    "ambient_leaves": (-30, lambda: ruido(1400, 6000) * vaiven(1, 3, 7, base=.35) ** 2 + .5 * ruido(150, 500) * vaiven(1, 2)),
    "ambient_snow": (-29, lambda: ruido(90, 350) * vaiven(1, 2) + .35 * ruido(620, 800) * vaiven(1, 3, base=.2) ** 2 + .22 * ruido(980, 1180) * vaiven(2, 5, base=.1) ** 2),
    "ambient_desert": (-31, lambda: ruido(160, 700) * vaiven(1, 2, 3) + .5 * ruido(2500, 6500) * vaiven(2, 5, base=.2) ** 3 + bichos(5200, 1.1, 2, .25)),
    "ambient_frogs": (-30, lambda: ranas() + gotas(22, 380, 900, .35) + .05 * ruido(150, 700)),
    "ambient_ash": (-26, lambda: ruido(45, 200, .4) * vaiven(1, 2, 3) + .35 * gotas(26, 55, 120, 3, .3) + chasquidos(50, 1.2) + .12 * ruido(300, 900) * vaiven(1, 3)),
    "ambient_water": (-27, olas),
    "ambient_fountain": (-29, lambda: gotas(420, 600, 1900, 1, .05) + .12 * ruido(700, 3500)),
    "ambient_crickets": (-32, lambda: bichos(4300, 1.7, 3, .5) + bichos(3500, .9, 2, .3) + .02 * ruido(150, 600)),
    "ambient_fire": (-29, lambda: .5 * ruido(60, 260, .4) * vaiven(3, 7, 11) + .1 * ruido(700, 2500) * vaiven(5, 9) + chasquidos(190, 4)),
    "ambient_cauldron": (-29, lambda: gotas(150, 130, 420, 1, .09) + .10 * ruido(90, 400)),
    "ambient_pluma": (-31, lambda: pluma()),
    "ambient_paginas": (-32, lambda: paginas()),
    "ambient_encanto": (-31, lambda: eco(cristales(34, [RE * 4, FA * 4, LA * 4, SI * 4, RE * 8], .5, 1.4), 1.4, .4) + .015 * ruido(3500, 9000) * vaiven(2, 5) ** 2),
    "ambient_invocar": (-28, lambda: zumbido([RE / 4, LA / 4, RE / 2, FA / 2]) + .12 * ruido(250, 900) * vaiven(3, 5, base=.3)),
    "ambient_astros": (-32, lambda: engranajes()),
    "ambient_rain": (-28, lambda: ruido(900, 7000) * vaiven(1, 2, base=.8) + .3 * ruido(150, 600) + gotas(260, 900, 2200, .8, .03)),
}


def escribe(ruta, y, sr):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1 if y.ndim == 1 else 2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(y, -1, 1).T.reshape(-1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    solo = tuple(sys.argv[1:]) or ("",)
    for nombre, (pico, y) in SONIDOS.items():
        if nombre.startswith(solo):
            escribe(DEST / f"{nombre}.wav", y / np.abs(y).max() * pico, SR)
    for nombre, (db, hace) in AMBIENTES.items():
        if not nombre.startswith(solo):
            continue
        y = hace(); y *= 10 ** (db / 20) / y.std()
        y = np.tanh(y / .5) * .5            # un chasquido suelto no puede dar un susto
        tmp = DEST / f"_{nombre}.wav"
        escribe(tmp, y, AR)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-c:a", "libvorbis", "-q:a", "3", DEST / f"{nombre}.ogg"], check=True)
        tmp.unlink()
        print(f"{nombre:18} pico {np.abs(y).max():.2f}")
