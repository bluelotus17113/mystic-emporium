#!/usr/bin/env python3
"""La banda sonora de las escenas de novela visual: cada tema está escrito aquí, nota a
nota, y lo toca fluidsynth con los instrumentos de FluidR3 (licencia MIT).

    python3 tools/musica_escenas.py              todos
    python3 tools/musica_escenas.py luna mar     solo esos
    python3 tools/musica_escenas.py --mira       repasa las partituras sin tocar nada

Un tema son dos melodías de ocho compases (A y B) y un final de cuatro que sustituye a los
últimos de A. Notas: `F#5*2` dura dos tiempos; sin `*`, uno; `r` es silencio. La melodía de
la abuela (abuela, maga, estrella) es la misma tres veces: es el hilo de toda la historia.
"""
import os
import random
import re
import struct
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor

import numpy as np

BANCO = "/usr/share/soundfonts/FluidR3_GM.sf2"
DEST = os.path.join(os.path.dirname(__file__), "../godot/audio/escenas")
SR, TPQ, COLA = 44100, 480, 5.0
NIVEL = -19.0     # LUFS: un poco por debajo de la música del juego, que aquí se lee

PIANO, CLAVE, CELESTA, GLOCK, CAJITA, VIBRA, MARIMBA, ACORDEON, GUITARRA = 0, 6, 8, 9, 10, 11, 12, 21, 24
BAJO, VIOLIN, CHELO, PIZZ, ARPA, CUERDAS, CUERDAS2, CORO = 32, 40, 42, 45, 46, 48, 49, 52
TROMPA, OBOE, FAGOT, CLARINETE, FLAUTA, PICO, OCARINA = 60, 68, 70, 71, 73, 74, 79
PAN = {PIANO: 58, CELESTA: 80, GLOCK: 84, CAJITA: 72, VIBRA: 74, MARIMBA: 46, CLAVE: 54, ACORDEON: 48, GUITARRA: 50, BAJO: 64, VIOLIN: 54,
       CHELO: 76, PIZZ: 74, ARPA: 44, CUERDAS: 64, CUERDAS2: 64, CORO: 64, TROMPA: 48, OBOE: 70, FAGOT: 78, CLARINETE: 72, FLAUTA: 58, PICO: 60, OCARINA: 60}

ABUELA = dict(
    a="D A/C# Bm F#m G D/F# Em7 A7", b="Bm F#m G D Em Bm G A", fin="G A7 D D",
    A="F#5*2 A5 | E5*2 C#5 | D5*2 F#5 | C#5*3 | B4*2 D5 | A4*2 D5 | E5*2 G5 | E5*2 C#5",
    B="D5 E5 F#5 | A5*2 F#5 | B5*2 G5 | F#5*3 | G5 F#5 E5 | D5*2 B4 | B4 D5 G5 | E5*3",
    F="G5*2 B4 | C#5*2 E5 | D5*3 | D5*2 r")

# capas: (estilo, instrumento, fuerza). voz: (instrumento, octavas, fuerza)
TEMAS = {
    "abuela": dict(ABUELA, bpm=80, t=3, pases=[
        ("A", [(CAJITA, 1, 78)], [("arpegio", PIANO, 44)]),
        ("F", [(PIANO, 0, 74)], [("arpegio", PIANO, 46), ("colchon", CUERDAS2, 38)]),
        ("B", [(CLARINETE, 0, 66)], [("arpegio", ARPA, 52), ("colchon", CUERDAS2, 42)]),
        ("F", [(CAJITA, 1, 74), (PIANO, 0, 58)], [("arpegio", PIANO, 42), ("colchon", CUERDAS2, 40), ("guia", CHELO, 46)])]),
    "maga": dict(a=ABUELA["a"], b=ABUELA["b"], fin=ABUELA["fin"], bpm=112, t=4,
        A="F#5*1.5 F#5*.5 A5 F#5 | E5*1.5 D5*.5 C#5 r | D5*1.5 D5*.5 F#5 D5 | C#5*2 r*2 | B4 D5*.5 B4*.5 D5 G5 | F#5*1.5 E5*.5 D5 A4 | E5 G5*.5 E5*.5 B4 G4 | C#5*2 E5 r",
        B="D5 E5*.5 F#5*.5 F#5*2 | A5*1.5 F#5*.5 C#5*2 | B5*1.5 A5*.5 G5 D5 | F#5*3 r | G5 F#5*.5 E5*.5 B4 E5 | D5*1.5 C#5*.5 B4*2 | B4 D5 G5 B5 | A5*3 r",
        F="G5*1.5 F#5*.5 D5 B4 | C#5 E5 A4 C#5 | D5*2 r*2 | r*4", pases=[
        ("A", [(CLARINETE, 0, 74)], [("saltito", PIZZ, 62)]),
        ("F", [(FLAUTA, 0, 76), (CELESTA, 0, 50)], [("saltito", PIZZ, 62), ("colchon", CUERDAS2, 34)]),
        ("B", [(VIOLIN, 0, 66)], [("arpegio", ARPA, 52), ("bajo", PIZZ, 60), ("colchon", CUERDAS2, 38)]),
        ("F", [(CLARINETE, 0, 74), (GLOCK, 0, 42)], [("saltito", PIZZ, 64), ("guia", FAGOT, 52)])]),
    "estrella": dict(ABUELA, bpm=72, t=3, pases=[
        ("A", [(FLAUTA, 0, 66)], [("arpegio", ARPA, 54), ("colchon", CUERDAS2, 36)]),
        ("F", [(VIOLIN, 0, 72)], [("arpegio", ARPA, 56), ("colchon", CUERDAS, 46), ("guia", CHELO, 54)]),
        ("B", [(TROMPA, -1, 72), (VIOLIN, 0, 62)], [("arpegio", PIANO, 50), ("colchon", CUERDAS, 52), ("bajo", CHELO, 58)]),
        ("A", [(VIOLIN, 0, 78), (FLAUTA, 1, 52), (GLOCK, 0, 40)], [("arpegio", ARPA, 60), ("colchon", CUERDAS, 58), ("colchon", CORO, 42), ("bajo", CHELO, 60)]),
        ("F", [(CAJITA, 1, 70)], [("arpegio", ARPA, 46), ("colchon", CUERDAS2, 36)])]),
    "plaza": dict(bpm=106, t=4, a="G C G/B D Em C Am7 D7", b="Em Bm C G Am Em C D", fin="C D7 G G",
        A="D5 G5 B5*1.5 A5*.5 | G5*1.5 E5*.5 C5 E5 | D5 G5 B4 D5 | A4*3 r | B4 E5 G5*1.5 F#5*.5 | E5*1.5 D5*.5 C5 E5 | A4*.5 B4*.5 C5 E5 C5 | D5*3 r",
        B="E5*1.5 F#5*.5 G5 E5 | D5*3 B4 | C5 E5 G5 E5 | D5*3 r | C5*1.5 D5*.5 E5 A5 | G5*2 E5*2 | E5 D5 C5 E5 | D5*3 r",
        F="E5 G5 E5 C5 | D5 F#5 A5 F#5 | G5*3 r | r*4", pases=[
        ("A", [(PICO, 0, 72)], [("rasgueo", GUITARRA, 60)]),
        ("F", [(VIOLIN, 0, 68)], [("rasgueo", GUITARRA, 60), ("bajo", BAJO, 62), ("guia", CLARINETE, 46)]),
        ("B", [(CLARINETE, 0, 70)], [("arpegio", GUITARRA, 56), ("bajo", BAJO, 60), ("colchon", ACORDEON, 30)]),
        ("F", [(PICO, 0, 72), (MARIMBA, 0, 50)], [("rasgueo", GUITARRA, 62), ("bajo", BAJO, 62), ("segunda", VIOLIN, 50)])]),
    "fiesta": dict(bpm=336, t=6, a="D G D A D G A7 D", b="Bm G D A Bm G A D", fin="D G A7 D",
        A="D5 F#5 A5 A5 F#5 A5 | B5 A5 G5 B5*2 G5 | A5 F#5 D5 F#5*2 D5 | E5*2 C#5 A4*3 | D5 F#5 A5 A5 F#5 A5 | B5 A5 G5 B5*2 G5 | A5 G5 E5 C#5*2 E5 | D5*6",
        B="B5*2 F#5 D5*2 F#5 | G5*2 B5 D6*3 | A5*2 F#5 D5*2 F#5 | E5*3 A5*3 | B5*2 F#5 D5*2 F#5 | G5 A5 B5 D6*2 B5 | A5 B5 A5 G5 E5 C#5 | D5*6",
        F="D5 F#5 A5 A5 F#5 A5 | B5 A5 G5 B5*2 G5 | A5 G5 E5 C#5*2 E5 | D5*6", pases=[
        ("A", [(VIOLIN, 0, 74)], [("rasgueo", GUITARRA, 62), ("pandero", None, 48)]),
        ("A", [(VIOLIN, 0, 74), (ACORDEON, 0, 50)], [("rasgueo", GUITARRA, 62), ("bajo", BAJO, 66), ("pandero", None, 54)]),
        ("B", [(PICO, 0, 74)], [("rasgueo", GUITARRA, 62), ("bajo", BAJO, 66), ("pandero", None, 54), ("colchon", ACORDEON, 34)]),
        ("B", [(VIOLIN, 0, 76), (PICO, 0, 54)], [("rasgueo", GUITARRA, 64), ("bajo", BAJO, 68), ("pandero", None, 58), ("segunda", ACORDEON, 48)]),
        ("A", [(ACORDEON, 0, 62)], [("rasgueo", GUITARRA, 58), ("bajo", BAJO, 62)]),
        ("A", [(VIOLIN, 0, 76), (ACORDEON, 0, 50)], [("rasgueo", GUITARRA, 64), ("bajo", BAJO, 68), ("pandero", None, 58)])]),
    "noche": dict(bpm=98, t=4, swing=True, a="Bm Bm Em F#7 Bm G Em F#7", b="G D Em Bm G D F#7 F#7", fin="Em F#7 Bm Bm",
        A="B4 r*.5 B4*.5 D5 F#5 | E5*.5 D5*.5 C#5*.5 D5*.5 B4*2 | G4 r*.5 G4*.5 B4 E5 | C#5*.5 D5*.5 C#5*.5 B4*.5 A#4*2 | B4 r*.5 B4*.5 D5 F#5 | G5*1.5 F#5*.5 D5*2 | E5*.5 D5*.5 C#5*.5 B4*.5 G4 E5 | C#5*2 A#4*2",
        B="D5*2 B4*2 | A4*1.5 F#4*.5 A4*2 | G4 B4 E5 G5 | F#5*3 r | B4 D5 G5*2 | F#5*1.5 E5*.5 D5*2 | C#5 E5 A#4 C#5 | F#5*3 r",
        F="G5 E5 B4 E5 | C#5*1.5 A#4*.5 C#5 F#4 | B4*2 r*2 | r*4", pases=[
        ("A", [(PIZZ, 0, 78)], [("bajo", BAJO, 66), ("escobillas", None, 40)]),
        ("F", [(CLARINETE, 0, 74)], [("saltito", PIZZ, 58), ("bajo", BAJO, 64), ("escobillas", None, 42)]),
        ("B", [(VIBRA, 0, 72)], [("bajo", BAJO, 64), ("escobillas", None, 40), ("colchon", CUERDAS2, 36)]),
        ("F", [(CLARINETE, 0, 72), (PIZZ, 0, 58)], [("saltito", PIZZ, 56), ("bajo", BAJO, 66), ("escobillas", None, 42), ("guia", FAGOT, 48)])]),
    "luna": dict(bpm=62, t=4, a="Dmaj7 Bm7 Gmaj7 A F#m7 Bm7 Em7 A7", b="Gmaj7 A F#m Bm Gmaj7 D/F# Em7 A", fin="Gmaj7 A7 D D",
        A="F#5*3 E5 | D5*3 A4 | B4*2 D5*2 | C#5*3 r | A5*3 F#5 | D5*2 F#5*2 | G5*2 E5 D5 | E5*3 r",
        B="B5*2 A5 G5 | E5*3 A5 | A5*2 F#5 C#5 | D5*3 r | G5*2 F#5 B4 | A4*3 D5 | E5*2 G5 F#5 | E5*3 r",
        F="B4*2 D5 G5 | E5*2 C#5*2 | D5*4 | r*4", pases=[
        ("A", [(PIANO, 0, 66)], [("arpegio", PIANO, 40)]),
        ("B", [(CHELO, -1, 72)], [("arpegio", PIANO, 42), ("colchon", CUERDAS2, 38)]),
        ("F", [(PIANO, 0, 68), (CELESTA, 1, 36)], [("arpegio", PIANO, 42), ("colchon", CUERDAS2, 42)])]),
    "bosque": dict(bpm=74, t=4, a="D E D A Bm E G A", b="Bm G D A Em G A A", fin="G A D D",
        A="A5*1.5 F#5*.5 D5 F#5 | G#5*3 E5 | F#5*1.5 E5*.5 D5 A4 | C#5*3 r | D5*1.5 F#5*.5 B5 A5 | G#5*3 E5 | D5 G5 B5*1.5 G5*.5 | A5*3 r",
        B="F#5*2 D5 B4 | B4 D5 G5*2 | F#5*1.5 G5*.5 A5*2 | E5*3 r | G5*2 E5 B4 | D5 G5 B5*2 | A5 E5 C#5 E5 | A5*3 r",
        F="B5*1.5 A5*.5 G5 D5 | E5*2 C#5 E5 | D5*3 r | r*4", pases=[
        ("A", [(FLAUTA, 0, 72)], [("arpegio", ARPA, 56)]),
        ("B", [(OBOE, 0, 62)], [("arpegio", ARPA, 54), ("colchon", CUERDAS2, 38)]),
        ("F", [(FLAUTA, 0, 74)], [("arpegio", ARPA, 56), ("colchon", CUERDAS2, 40), ("guia", CLARINETE, 46)])]),
    "camino": dict(bpm=88, t=4, a="G D/F# Em C G D C D", b="C G Am Em C G/B Am D", fin="C D G G",
        A="G4*.5 A4*.5 B4 D5 G5 | F#5*1.5 E5*.5 D5*2 | E5 B4 G4 B4 | C5*3 r | D5*.5 E5*.5 D5 B4 G4 | A4*1.5 B4*.5 A4 F#4 | G4 C5 E5 G5 | D5*3 r",
        B="E5*1.5 G5*.5 G5 E5 | D5*3 B4 | C5 E5 A5 G5 | G5*2 E5 r | E5*1.5 D5*.5 C5 G4 | B4*2 D5*2 | C5 B4 A4 C5 | A4*3 r",
        F="E5 D5 C5 E5 | D5*1.5 C5*.5 A4 F#4 | G4*3 r | r*4", pases=[
        ("A", [(GUITARRA, 0, 80)], [("arpegio", GUITARRA, 48)]),
        ("F", [(PICO, 0, 68)], [("arpegio", GUITARRA, 58), ("bajo", BAJO, 58), ("colchon", CUERDAS2, 32)]),
        ("B", [(VIOLIN, 0, 66)], [("rasgueo", GUITARRA, 54), ("bajo", BAJO, 60), ("colchon", CUERDAS2, 36)]),
        ("F", [(PICO, 0, 70)], [("arpegio", GUITARRA, 58), ("bajo", BAJO, 60), ("segunda", VIOLIN, 50)])]),
    "mar": dict(bpm=172, t=6, a="Em Bm C G Em Bm C D", b="G D Em C G D Am D", fin="C D Em Em",
        A="E5*2 F#5 G5*2 E5 | D5*3 B4*3 | C5*2 D5 E5*2 G5 | D5*6 | E5*2 F#5 G5*2 B5 | B5*2 F#5 D5*3 | E5*2 D5 C5*2 E5 | D5*3 F#5*3",
        B="B5*3 G5*3 | A5*2 G5 F#5*3 | G5*2 F#5 E5*3 | E5*3 G5*3 | B5*3 G5*2 D5 | F#5*2 A5 D5*3 | C5*2 E5 A5*3 | F#5*6",
        F="E5*2 G5 C5*3 | D5*2 F#5 A5*2 F#5 | E5*6 | r*6", pases=[
        ("A", [(ACORDEON, 0, 62)], [("arpegio", GUITARRA, 54)]),
        ("F", [(VIOLIN, 0, 68)], [("arpegio", GUITARRA, 56), ("bajo", CHELO, 54), ("colchon", ACORDEON, 32)]),
        ("B", [(OCARINA, 0, 66), (VIOLIN, 0, 50)], [("arpegio", ARPA, 56), ("bajo", CHELO, 56), ("colchon", CUERDAS2, 42)]),
        ("F", [(ACORDEON, 0, 62)], [("arpegio", GUITARRA, 54), ("bajo", CHELO, 52), ("guia", VIOLIN, 42)])]),
    "aula": dict(bpm=100, t=4, a="A D E7 A F#m Bm E E7", b="D A Bm F#m D A Bm E", fin="D E7 A A",
        A="A4*.5 C#5*.5 E5 C#5*.5 E5*.5 A5 | F#5 r*.5 D5*.5 A4*2 | G#4*.5 B4*.5 E5 D5*.5 B4*.5 G#4 | C#5*2 r*2 | A4*.5 C#5*.5 F#5 E5*.5 C#5*.5 A4 | B4*.5 D5*.5 F#5 D5*2 | E5*1.5 F#5*.5 G#5 B5 | G#5*2 r*2",
        B="F#5*1.5 A5*.5 F#5*2 | E5*1.5 C#5*.5 E5*2 | D5 B4 D5 F#5 | C#5*3 r | F#5*1.5 A5*.5 F#5*2 | E5*1.5 A5*.5 C#5*2 | D5 F#5 B5 A5 | G#5*3 r",
        F="F#5 A5 F#5 D5 | E5 G#5 B4 D5 | C#5*2 A4 r | r*4", pases=[
        ("A", [(CELESTA, 0, 78)], [("saltito", PIZZ, 56)]),
        ("F", [(CLARINETE, 0, 70)], [("saltito", PIZZ, 58), ("guia", FAGOT, 48)]),
        ("B", [(FLAUTA, 0, 68)], [("arpegio", PIANO, 46), ("bajo", PIZZ, 58), ("colchon", CUERDAS2, 34)]),
        ("F", [(CELESTA, 0, 74), (CLARINETE, 0, 54)], [("saltito", PIZZ, 58), ("colchon", CUERDAS2, 32)])]),
    "cocina": dict(bpm=126, t=4, a="G G C D G Em Am D7", b="C G C G C G A7 D", fin="C D7 G G",
        A="G4*.5 B4*.5 D5 B4*.5 D5*.5 G5 | B4*.5 D5*.5 G5*2 r | E5*.5 G5*.5 E5 C5*.5 E5*.5 G5 | F#5*.5 E5*.5 D5*2 r | G4*.5 B4*.5 D5 B4*.5 D5*.5 G5 | B5*.5 G5*.5 E5*2 r | C5*.5 E5*.5 A5 G5*.5 E5*.5 C5 | D5*2 r*2",
        B="E5 G5*.5 E5*.5 C5*2 | D5 G5*.5 D5*.5 B4*2 | E5 G5*.5 E5*.5 C5 E5 | D5*3 r | E5 G5*.5 A5*.5 G5 E5 | D5 B4*.5 D5*.5 G5*2 | C#5 E5*.5 G5*.5 A5 E5 | D5*2 F#5 r",
        F="E5 G5*.5 E5*.5 C5 E5 | D5*.5 C5*.5 A4 F#4 A4 | G4*2 r*2 | r*4", pases=[
        ("A", [(MARIMBA, 0, 84)], [("saltito", PIZZ, 60), ("cacharros", None, 42)]),
        ("F", [(CLARINETE, 0, 72)], [("rasgueo", GUITARRA, 56), ("bajo", BAJO, 62), ("cacharros", None, 46)]),
        ("B", [(ACORDEON, 0, 60)], [("rasgueo", GUITARRA, 56), ("bajo", BAJO, 62), ("cacharros", None, 44)]),
        ("A", [(FLAUTA, 0, 72), (MARIMBA, 0, 62)], [("saltito", PIZZ, 60), ("bajo", BAJO, 62), ("cacharros", None, 46)]),
        ("F", [(ACORDEON, 0, 58), (MARIMBA, 0, 62)], [("rasgueo", GUITARRA, 58), ("bajo", BAJO, 64), ("cacharros", None, 48)])]),
    "corte": dict(bpm=94, t=4, a="D A/C# Bm F#m G D/F# Em A7", b="A D G D A Bm E7 A", fin="G A7 D D",
        A="D5 F#5*.5 E5*.5 D5 A5 | E5*1.5 F#5*.5 E5 C#5 | B4 D5*.5 C#5*.5 B4 F#5 | C#5*2 A4 r | B4 D5*.5 C#5*.5 B4 G5 | F#5*1.5 E5*.5 D5 A4 | G4 B4 E5*.5 F#5*.5 G5 | E5*2 C#5 r",
        B="C#5 E5*.5 D5*.5 C#5 A5 | F#5*1.5 E5*.5 D5*2 | B4 D5*.5 G5*.5 B5 G5 | F#5*3 r | E5 A5*.5 G5*.5 E5 C#5 | D5*1.5 E5*.5 F#5 B4 | G#4 B4 E5 D5 | C#5*2 E5 r",
        F="G5 B5*.5 A5*.5 G5 D5 | C#5 E5 G5*.5 F#5*.5 E5 | D5*2 r*2 | r*4", pases=[
        ("A", [(CLAVE, 0, 74)], [("bajo", CHELO, 56)]),
        ("F", [(OBOE, 0, 66)], [("arpegio", CLAVE, 48), ("bajo", CHELO, 58), ("colchon", CUERDAS2, 36)]),
        ("B", [(VIOLIN, 0, 70)], [("saltito", PIZZ, 56), ("guia", OBOE, 44), ("bajo", CHELO, 56)]),
        ("F", [(VIOLIN, 0, 72), (CLAVE, 0, 54)], [("arpegio", CLAVE, 44), ("bajo", CHELO, 60), ("colchon", CUERDAS, 42), ("segunda", OBOE, 46)])]),
    "consuelo": dict(bpm=70, t=4, a="D F#m G D/F# Em7 A7 Bm A", b="G A F#m Bm Em A D D7", fin="G A7 D D",
        A="A4 D5 F#5*1.5 E5*.5 | C#5*3 A4 | B4 D5 G5*1.5 F#5*.5 | D5*3 r | E5 D5 B4 G4 | A4*1.5 B4*.5 C#5 E5 | D5*2 F#5 D5 | C#5*3 r",
        B="B4*1.5 D5*.5 G5 D5 | E5*1.5 C#5*.5 A4*2 | A5*1.5 F#5*.5 C#5 F#5 | D5*3 r | G5 F#5 E5 B4 | C#5 E5 A5 G5 | F#5*3 D5 | C5*2 D5 r",
        F="B4 D5 G5 B4 | C#5*1.5 D5*.5 E5 C#5 | D5*3 r | r*4", pases=[
        ("A", [(GUITARRA, 0, 82)], [("arpegio", GUITARRA, 46)]),
        ("B", [(CLARINETE, 0, 64)], [("arpegio", GUITARRA, 54), ("colchon", CUERDAS2, 36)]),
        ("F", [(PIANO, 0, 68)], [("arpegio", GUITARRA, 50), ("colchon", CUERDAS2, 40), ("guia", CHELO, 50)])]),
    "fantasma": dict(bpm=94, t=3, a="Em B7 Em Am C Em F#dim B7", b="G D Am Em C G Am B7", fin="Am B7 Em Em",
        A="B4 E5 G5 | F#5*2 D#5 | E5*2 B4 | C5*3 | G5 E5 C5 | B4*2 E5 | A4 C5 F#5 | D#5*3",
        B="D5 G5 B5 | A5*2 F#5 | E5 C5 A4 | B4*3 | C5 E5 G5 | D5*2 B4 | C5 E5 A5 | F#5*2 D#5",
        F="C5 E5 A5 | F#5 D#5 B4 | E5*3 | r*3", pases=[
        ("A", [(VIBRA, 0, 74)], [("saltito", PIZZ, 52)]),
        ("F", [(OCARINA, 0, 66)], [("saltito", PIZZ, 54), ("colchon", CORO, 34)]),
        ("B", [(CAJITA, 1, 72)], [("arpegio", ARPA, 50), ("colchon", CUERDAS2, 38)]),
        ("A", [(CLARINETE, 0, 68)], [("saltito", PIZZ, 54), ("guia", FAGOT, 46)]),
        ("F", [(VIBRA, 0, 72), (OCARINA, 0, 48)], [("saltito", PIZZ, 54), ("colchon", CORO, 36)])]),
    "ogros": dict(bpm=82, t=4, a="Em D Em Bm Em G A Bm", b="C G Am Em C G D B7", fin="C D Em Em",
        A="E3*1.5 G3*.5 B3 A3 | F#3 D3 A3 F#3 | E3*1.5 G3*.5 B3 E4 | D4*2 B3 r | E4*1.5 D4*.5 B3 G3 | D4 B3 G3 B3 | A3 C#4 E4 C#4 | B3*3 r",
        B="G4*1.5 E4*.5 C4*2 | D4*1.5 B3*.5 G3*2 | C4 E4 A4 G4 | E4*3 r | G4*1.5 E4*.5 C4 E4 | D4*2 G4 B4 | A4 F#4 D4 F#4 | B3*3 r",
        F="E4 G4 E4 C4 | D4 A3 F#3 D4 | E4*2 r*2 | r*4", pases=[
        ("A", [(FAGOT, 0, 82)], [("tambores", None, 62), ("bajo", CHELO, 56)]),
        ("F", [(TROMPA, 0, 76), (FAGOT, 0, 60)], [("tambores", None, 66), ("saltito", PIZZ, 56), ("bajo", CHELO, 60)]),
        ("B", [(TROMPA, 0, 76)], [("colchon", CUERDAS, 46), ("bajo", CHELO, 60), ("tambores", None, 54)]),
        ("F", [(CLARINETE, 1, 68), (FAGOT, 0, 74)], [("tambores", None, 64), ("saltito", PIZZ, 58), ("bajo", CHELO, 60), ("colchon", CUERDAS2, 38)])]),
    "nieve": dict(bpm=70, t=4, a="D G D A Bm F#m G A", b="Em Bm G D Em Bm G A", fin="G A D D",
        A="D6*2 A5 F#5 | B5*3 G5 | A5*2 F#5 D5 | E5*3 r | F#5*2 B5 D6 | C#6*2 A5*2 | B5*2 G5 D5 | E5*3 r",
        B="G5*2 B5*2 | F#5*3 D5 | B5 D6 B5 G5 | A5*3 r | G5 B5 E6*2 | D6*2 B5 F#5 | G5 B5 D6*2 | C#6*3 r",
        F="B5*2 D6 G5 | A5*2 C#6*2 | D6*3 r | r*4", pases=[
        ("A", [(CELESTA, 0, 72)], [("arpegio", ARPA, 46)]),
        ("B", [(FLAUTA, 0, 62)], [("arpegio", ARPA, 50), ("colchon", CUERDAS2, 40)]),
        ("F", [(CELESTA, 0, 72), (FLAUTA, 0, 48)], [("arpegio", ARPA, 48), ("colchon", CUERDAS2, 40), ("colchon", CORO, 34)])]),
}

SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
TIPO = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11), "dim": (0, 3, 6)}


def tono(n):
    return SEMI[n[0]] + n.count("#")


def acorde(s):
    """(bajo, notas de 0 a 11)."""
    c, _, b = s.partition("/")
    r, tipo = re.fullmatch(r"([A-G]#?)(.*)", c).groups()
    return tono(b or r) % 12, [(tono(r) + i) % 12 for i in TIPO[tipo]]


def melodia(s, tiempos):
    """[(compás, tiempo, duración, nota midi)]"""
    sale = []
    for i, c in enumerate(s.split("|")):
        x = 0.0
        for n in c.split():
            n, _, d = n.partition("*")
            d = float(d or 1)
            if n != "r":
                sale.append((i, x, d, tono(n[:-1]) + 12 * (int(n[-1]) + 1)))
            x += d
        assert x == tiempos, f"compás {i + 1} de «{s[:30]}»: {x} tiempos"
    return sale


def pase(T, cual):
    ac, me = T["a"].split(), melodia(T["A"], T["t"])
    if cual == "B":
        return T["b"].split(), melodia(T["B"], T["t"])
    if cual == "F":
        return ac[:4] + T["fin"].split(), [n for n in me if n[0] < 4] + [(i + 4, *r) for i, *r in melodia(T["F"], T["t"])]
    return ac, me


def cerca(pcs, centro):
    """El acorde, cada nota lo más cerca posible de ese centro."""
    return sorted(centro + (p - centro + 6) % 12 - 6 for p in pcs)


def capa(estilo, ac, me, t):
    """[(compás, tiempo, duración, nota, acento)] de un acompañamiento."""
    s, previo = [], 59.0
    for i, c in enumerate(ac):
        bajo, pcs = acorde(c)
        b = 36 + (bajo - 4) % 12 + 4          # de Mi1 a Re#2
        quinta = b + 7 if (bajo + 7) % 12 in pcs else b + 12
        v = cerca(pcs, round(previo)); previo = .5 * 59 + .5 * sum(v) / len(v)
        mitad = 3 if t == 6 else 2
        if estilo == "colchon":
            s += [(i, 0, t * .99, n, 1) for n in v]
        elif estilo == "bajo":
            s.append((i, 0, mitad * .9 if t != 3 else 2.6, b, 1))
            if t != 3:
                s.append((i, mitad, mitad * .9, quinta if i % 2 == 0 else b, .85))
        elif estilo == "arpegio":
            e = [b + 12] + [n for o in (0, 12) for n in cerca(pcs, 62 + o)]
            e = sorted(set(e)); paso = 1 if t == 6 else .5
            orden = [0, 2, 3, 4, 3, 2] if t != 4 else [0, 2, 3, 4, 5, 4, 3, 2]
            s += [(i, k * paso, paso * 2.4, e[min(j, len(e) - 1)], 1.12 if k == 0 else .86 + .05 * (j / 5)) for k, j in enumerate(orden)]
        elif estilo == "saltito":
            s.append((i, 0, .45, b + 12, 1.1))
            if t == 4:
                s.append((i, 2, .45, quinta + (0 if quinta - b >= 12 else 12), 1))
            s += [(i, x, .4, n, .75) for x in ((1, 3) if t == 4 else (1, 2)) for n in v]
        elif estilo == "rasgueo":
            golpes = [(0, 1), (2, .7), (3, .9), (5, .7)] if t == 6 else [(0, 1), (1, .75), (1.5, .6), (2.5, .7), (3, .8)]
            s += [(i, x + k * .02, .9, n, f) for x, f in golpes for k, n in enumerate(([b + 12] if x in (0, 3) else []) + v)]
        elif estilo == "guia":                # una voz por debajo: la tercera, y que se mueva poco
            guia = cerca([pcs[1]], 57 if i == 0 else s[-1][3])[0]
            guia += 12 if guia < 50 else -12 if guia > 64 else 0
            s.append((i, 0, t * .97, guia, 1))
    if estilo == "segunda":                   # la melodía, a una nota del acorde por debajo
        for i, x, d, n in me:
            pcs = acorde(ac[i])[1]
            s.append((i, x, d * .95, next(n - k for k in range(3, 10) if (n - k) % 12 in pcs), .9))
    return s


PERC = {   # (tiempo, nota del juego de percusión, fuerza) por compás
    "pandero": [(0, 41, 1), (0, 54, .8), (1, 54, .4), (2, 54, .6), (3, 45, .7), (3, 54, .8), (4, 54, .4), (5, 54, .6)],
    "escobillas": [(0, 42, .8), (1, 37, .7), (1.5, 42, .45), (2, 42, .8), (3, 37, .7), (3.5, 42, .5)],
    "cacharros": [(0, 77, 1), (1, 76, .8), (1.5, 76, .55), (2, 77, .9), (3, 76, .8)] + [(k / 2, 70, .5 if k % 2 else .7) for k in range(8)],
    "tambores": [(0, 41, 1.1), (1.5, 41, .6), (2, 45, .8), (3, 41, .7), (3.5, 45, .55)],
}


def vlq(n):
    s = [n & 127]
    while n := n >> 7:
        s.append(n & 127 | 128)
    return bytes(reversed(s))


def midi(T, azar, prog, papel, notas):
    """Una sola capa de un solo pase, desde cero."""
    c, ev = 9 if prog is None else 0, []
    for x, d, n, f in notas:
        ini = max(0, round((x + azar.gauss(0, .006) * T["bpm"] / 90) * TPQ)); fin = max(ini + 30, round((x + d) * TPQ))
        ev += [(ini, 1, bytes([0x90 | c, n, max(1, min(127, round(f * azar.uniform(.94, 1.06))))])), (fin, 0, bytes([0x80 | c, n, 0]))]
    pan, eco = (64, 50) if prog is None else (PAN[prog], 30 if papel == "bajo" else 62)
    ev += [(0, -1, bytes([0xC0 | c, prog or 0])), (0, -1, bytes([0xB0 | c, 10, pan])), (0, -1, bytes([0xB0 | c, 91, eco]))]
    pista, antes = b"\0\xff\x51\x03" + struct.pack(">I", round(6e7 / T["bpm"]))[1:], 0
    for x, _, d in sorted(ev, key=lambda e: e[:2]):
        pista += vlq(x - antes) + d; antes = x
    pista += vlq(round(COLA * T["bpm"] / 60 * TPQ)) + b"\xff\x2f\0"
    return b"MThd" + struct.pack(">IHHH", 6, 0, 1, TPQ) + b"MTrk" + struct.pack(">I", len(pista)) + pista


def suena(m):
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/a.mid", "wb").write(m)
        subprocess.run(["fluidsynth", "-niq", "-F", f"{d}/a.wav", "-T", "wav", "-r", str(SR), "-g", ".5", "-o", "synth.reverb.room-size=0.55", "-o", "synth.reverb.level=0.5",
                        "-o", "synth.chorus.active=0", "-o", "synth.dynamic-sample-loading=1", BANCO, f"{d}/a.mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(f"{d}/a.wav") as w:
            return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(np.float32) / 32768


def fuerte(y):
    """Lo fuerte que se oye, en dB: pesan menos los graves, y solo cuenta mientras suena."""
    m = y.mean(1); Y = np.fft.rfft(m); f = np.fft.rfftfreq(len(m), 1 / SR)
    m = np.fft.irfft(Y * f ** 2 / (f ** 2 + 110 ** 2) * (1 + .58 * f ** 2 / (f ** 2 + 1700 ** 2)), len(m))
    k = SR // 10; r = np.sqrt((m[:len(m) // k * k].reshape(-1, k) ** 2).mean(1))
    return 20 * np.log10(np.percentile(r[r > r.max() / 60], 75) + 1e-9)


# dB por debajo de la melodía
PLANO = dict(voz=0, dobla=-6, bajo=-8, arpegio=-9, saltito=-9, rasgueo=-10, guia=-9, segunda=-7, colchon=-13,
             pandero=-14, escobillas=-15, cacharros=-15, tambores=-8)


def tocar(nombre):
    T = TEMAS[nombre]; t = T["t"]; azar = random.Random(nombre); tiempo = 60 / T["bpm"]
    corcheo = lambda x: x + .12 if T.get("swing") and x % 1 == .5 else x      # el de la noche, a saltos
    largo = round(8 * t * tiempo * SR); n = largo * len(T["pases"])
    mezcla = np.zeros((n, 2))
    for p, (cual, voces, capas) in enumerate(T["pases"]):
        ac, me = pase(T, cual); tocan = []
        for k, (prog, octava, f) in enumerate(voces):
            tocan.append((prog, "dobla" if k else "voz", [(i * t + corcheo(x), d * .96, m + 12 * octava, f * (.9 + .14 * np.sin(np.pi * ((i % 4) + x / t) / 4)) * (1.06 if x == 0 else 1)) for i, x, d, m in me]))
        for estilo, prog, f in capas:
            notas = [(i, x, .3, m, a) for i in range(8) for x, m, a in PERC[estilo]] if prog is None else capa(estilo, ac, me, t)
            tocan.append((prog, estilo, [(i * t + corcheo(x), d, m, f * a) for i, x, d, m, a in notas]))
        for prog, papel, notas in tocan:
            y = suena(midi(T, azar, prog, papel, notas))
            y *= 10 ** ((-22 + PLANO[papel] - fuerte(y)) / 20)
            np.add.at(mezcla, (np.arange(len(y)) + p * largo) % n, y)        # lo que resuena al final cae sobre el principio: no se nota la vuelta

    def guarda(z, f):
        with wave.open(f, "wb") as w:
            w.setparams((2, 2, SR, 0, "NONE", "")); w.writeframes((np.clip(z, -1, 1) * 32767).astype("<i2").tobytes())
    with tempfile.TemporaryDirectory() as d:
        guarda(mezcla, f"{d}/b.wav")
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{d}/b.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        mezcla *= 10 ** ((NIVEL - float(re.findall(r"I:\s+(-[\d.]+) LUFS", r)[-1])) / 20)
        pico = np.abs(mezcla).max()
        if pico > .9:                         # las puntas, redondeadas
            a = np.abs(mezcla); mezcla = np.where(a > .7, np.sign(mezcla) * (.7 + .2 * np.tanh((a - .7) / .2)), mezcla)
        guarda(mezcla, f"{d}/b.wav")
        os.makedirs(DEST, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/b.wav", "-c:a", "libvorbis", "-q:a", "2", "-map_metadata", "-1", f"{DEST}/{nombre}.ogg"], check=True)
    return f"{nombre:9s} {n / SR:5.1f} s  pico {pico:.2f}  {os.path.getsize(f'{DEST}/{nombre}.ogg') // 1024} KB"


def mirar():
    """Lo que un oído cantaría: notas largas o de primer tiempo fuera del acorde."""
    for nombre, T in TEMAS.items():
        for cual in "ABF":
            ac, me = pase(T, cual)
            assert len(ac) == 8 and max(n[0] for n in me) <= 7, nombre
            for i, x, d, n in me:
                pcs = acorde(ac[i])[1]
                if n % 12 in pcs:
                    continue
                roce = min((n - p) % 12 for p in pcs) == 1
                if x == 0 or d >= 2 or (roce and d >= 1.5):
                    print(f"{nombre} {cual} compás {i + 1} tiempo {x}: {n % 12} sobre {ac[i]}")


if __name__ == "__main__":
    mirar()
    if "--mira" not in sys.argv:
        with ThreadPoolExecutor(4) as e:
            print("\n".join(e.map(tocar, sys.argv[1:] or TEMAS)))
