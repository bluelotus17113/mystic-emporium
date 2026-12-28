#!/usr/bin/env python3
"""Grupo ASIENTOS Y VARIOS — rediseño FRONTAL (Guia_Estilo · Perspectiva CRITICO).

Los 5 originales estaban en 3/4: se veia la superficie de sentarse (taburete,
sofa, sillon) o la tapa del fogon en escorzo. Aqui todo es ALZADO FRONTAL: se
ve el respaldo y la CARA DELANTERA del asiento, nunca la de sentarse; la altura
la comunica SOLO la sombra de contacto bajo las patas.

Convenciones del modulo:
  * margen de 1 px en todo el lienzo para que quepa el contorno de outlined().
  * la sombra se dibuja PRIMERO y el cuerpo encima: solo asoma entre las patas
    y una fila por debajo (igual que desk.png, el alzado ya aprobado). Se
    mantiene FINA a proposito: si es ancha y alta, outlined() la rodea de tinta
    opaca y el mueble parece montado sobre un zocalo negro.
  * luz arriba-izquierda LOCALIZADA (highlight corto en el extremo izquierdo +
    sombra propia en el canto derecho), no un 50/50 que parece una costura.
"""
from props import d, shadow, C, hx, outlined, wood_fill, stone_fill, glass_shine  # noqa: F401

# --- paleta local (subconjunto del contrato + acentos derivados) ------------
WOOD_D, WOOD_M, WOOD_L, WOOD_XL = hx("5c3c10"), hx("855a14"), hx("a87848"), hx("c89b6a")
IRON_D, IRON_M, IRON_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
IRON_XL = hx("c2c2cc")
# hierro del fogon: el tono mas oscuro NO puede acercarse al contorno #2b1b35 o
# el canto derecho del mueble desaparece contra su propio contorno.
STV_D, STV_M, STV_L = hx("3a3945"), hx("4f4e5c"), hx("6f6f7a")
RED_D, RED_M, RED_L = hx("9c3038"), hx("d04648"), hx("e88a8a")
RED_ML = hx("e0666a")          # paso intermedio: sin el, el highlight es mancha
MAROON = hx("8a3040")          # brazos oscuros
MAROON_D = hx("6b2432")        # faldon / sombra propia
GOLD_M, GOLD_L, GOLD_XL = hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
EMBER, WARM = hx("e05a20"), hx("8a5a4a")
DARK = hx("2b1b35")            # = contorno, para juntas y huecos


def contact(c, cx, cy, rx):
    """Sombra de contacto fina bajo las patas (alpha 90 del contrato)."""
    shadow(c, cx, cy, rx, 0.6)


def hl(c, x0, y, col, n=5):
    """Highlight corto arriba-izquierda."""
    c.row(x0, x0 + n, y, col)


def rrect(c, x0, y0, x1, y1, col):
    """Rectangulo con las 4 esquinas comidas (bulto mullido, no caja dura)."""
    c.rect(x0, y0, x1, y1, col)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        c.dot(x, y, (0, 0, 0, 0))


# ===========================================================================
# 1. TABURETE — 20x20. Madera. Asiento fino visto de canto, 3 patas y
#    travesano. Silueta simple: nada que se pierda a x2.
# ===========================================================================
@d("decoration_taburete", 20, 20)
def taburete(c):
    contact(c, 9.5, 16.5, 6.5)

    # pata trasera central (mas oscura: esta detras, no es otra cara del volumen)
    c.rect(9, 9, 10, 15, WOOD_D)

    # patas delanteras, ligeramente abiertas
    c.rect(4, 8, 5, 11, WOOD_M)
    c.rect(3, 12, 4, 16, WOOD_M)
    c.col(4, 8, 11, WOOD_L)
    c.col(3, 12, 16, WOOD_L)
    c.rect(14, 8, 15, 11, WOOD_M)
    c.rect(15, 12, 16, 16, WOOD_M)
    c.col(15, 8, 11, WOOD_D)
    c.col(16, 12, 16, WOOD_D)

    # travesano
    c.row(4, 15, 12, WOOD_M)
    c.row(4, 15, 13, WOOD_D)
    hl(c, 4, 12, WOOD_L, 3)

    # asiento: franja fina de canto, NO la cara de sentarse
    c.rect(3, 4, 16, 7, WOOD_M)
    c.rect(2, 5, 17, 6, WOOD_M)
    c.row(3, 16, 4, WOOD_L)               # canto superior iluminado
    hl(c, 3, 4, WOOD_XL, 4)
    c.dot(2, 5, WOOD_L)
    c.row(3, 16, 7, WOOD_D)               # sombra bajo el asiento
    c.col(16, 5, 6, WOOD_D)
    c.dot(17, 6, WOOD_D)
    c.dot(7, 6, WOOD_D)                   # veta
    c.dot(12, 5, WOOD_D)


# ===========================================================================
# 2. BANCO DE JARDIN — 28x16. "Banco de madera con patas de hierro."
#    Respaldo de dos listones + montantes, asiento, patas de hierro.
# ===========================================================================
@d("decoration_garden_bench", 28, 16)
def garden_bench(c):
    contact(c, 13.5, 13.5, 10.5)

    # montantes del respaldo (se ven en los huecos entre listones) -------------
    for x0 in (3, 22):
        c.rect(x0, 1, x0 + 2, 9, WOOD_D)
    c.col(3, 1, 9, WOOD_M)
    c.col(22, 1, 9, WOOD_M)

    # listones del respaldo (el hueco de 1 px lo pinta el contorno) ------------
    for y0 in (1, 4):
        c.rect(2, y0, 25, y0 + 1, WOOD_M)
        c.row(2, 25, y0, WOOD_L)
        hl(c, 2, y0, WOOD_XL, 4)
        c.row(21, 25, y0 + 1, WOOD_D)
        c.dot(25, y0, WOOD_D)

    # asiento: tablon mas ancho, visto de canto --------------------------------
    c.rect(1, 7, 26, 8, WOOD_M)
    c.row(1, 26, 7, WOOD_L)
    hl(c, 1, 7, WOOD_XL, 5)
    c.row(22, 26, 8, WOOD_D)
    c.dot(26, 7, WOOD_D)
    c.row(2, 25, 9, WOOD_D)               # faldon bajo el asiento
    hl(c, 2, 9, WOOD_M, 4)

    # patas de hierro ----------------------------------------------------------
    for x0 in (3, 22):
        c.rect(x0, 10, x0 + 2, 12, IRON_M)
        c.col(x0, 10, 12, IRON_L)
        c.col(x0 + 2, 10, 12, IRON_D)
        c.row(x0 - 1, x0 + 3, 13, IRON_D)  # zapata
        c.dot(x0 - 1, 13, IRON_M)
    c.row(6, 21, 11, IRON_D)              # travesano de hierro
    c.row(6, 11, 11, IRON_M)


# ===========================================================================
# 3. SILLON ACOGEDOR — 28x28. "Acolchado rojo, respaldo redondeado,
#    brazos oscuros y boton dorado." Alzado: respaldo + cara del cojin.
# ===========================================================================
@d("decoration_cozy_armchair", 28, 28)
def cozy_armchair(c):
    contact(c, 13.5, 25.5, 9.5)

    # respaldo redondeado ------------------------------------------------------
    c.rect(5, 4, 22, 14, RED_M)
    c.row(7, 20, 2, RED_M)
    c.row(6, 21, 3, RED_M)
    # volumen: luz corta arriba-izquierda con caida diagonal en 2 pasos
    hl(c, 7, 2, RED_ML, 9)
    hl(c, 6, 3, RED_ML, 10)
    c.rect(5, 4, 13, 6, RED_ML)
    c.rect(5, 7, 10, 9, RED_ML)
    hl(c, 7, 2, RED_L, 3)
    hl(c, 6, 3, RED_L, 3)
    c.rect(5, 4, 7, 5, RED_L)
    c.dot(5, 6, RED_L)
    c.col(20, 5, 14, RED_D)
    c.col(21, 4, 14, RED_D)
    c.col(22, 4, 14, RED_D)
    c.dot(21, 3, RED_D)
    c.row(6, 22, 14, RED_D)
    # capiton: boton dorado central + dos puntadas
    c.rect(12, 7, 13, 8, GOLD_M)
    c.dot(12, 7, GOLD_XL)
    c.dot(13, 8, WOOD_D)
    c.dot(9, 9, RED_D)
    c.dot(17, 9, RED_D)

    # cojin del asiento: se ve su CARA FRONTAL, no la de sentarse --------------
    rrect(c, 6, 15, 21, 20, RED_M)
    c.row(6, 21, 15, RED_ML)
    hl(c, 6, 15, RED_L, 3)
    hl(c, 6, 16, RED_ML, 2)
    c.row(7, 20, 20, RED_D)
    c.col(20, 16, 19, RED_D)
    c.col(21, 16, 19, RED_D)
    c.dot(13, 17, RED_D)                  # costura del cojin
    c.dot(14, 18, RED_D)

    # brazos oscuros -----------------------------------------------------------
    for x0, lit in ((1, True), (22, False)):
        c.rect(x0, 11, x0 + 4, 20, MAROON)
        c.row(x0 + 1, x0 + 3, 10, MAROON)
        if lit:
            c.col(x0, 11, 20, RED_D)
            c.row(x0 + 1, x0 + 3, 10, RED_M)
            c.col(x0 + 1, 11, 14, RED_M)
        else:
            c.col(x0 + 4, 11, 20, MAROON_D)
            c.rect(x0 + 3, 12, x0 + 4, 20, MAROON_D)
    c.dot(1, 11, MAROON)

    # faldon y patas -----------------------------------------------------------
    c.rect(3, 21, 24, 23, MAROON)
    hl(c, 3, 21, RED_D, 10)
    c.row(4, 24, 23, MAROON_D)
    c.col(24, 21, 23, MAROON_D)
    for x0 in (4, 20):
        c.rect(x0, 24, x0 + 3, 25, WOOD_M)
        c.col(x0, 24, 25, WOOD_L)
        c.col(x0 + 3, 24, 25, WOOD_D)


# ===========================================================================
# 4. SOFA ROJO — 40x26. Pieza grande del grupo: respaldo, tres cojines y
#    brazos, cada grupo con su propio valor.
# ===========================================================================
@d("decoration_sofa_rojo", 40, 26)
def sofa_rojo(c):
    contact(c, 19.5, 23.5, 15.5)

    # respaldo -----------------------------------------------------------------
    c.rect(4, 4, 35, 12, RED_M)
    c.row(6, 33, 2, RED_M)
    c.row(5, 34, 3, RED_M)
    hl(c, 6, 2, RED_ML, 11)
    hl(c, 5, 3, RED_ML, 12)
    c.rect(4, 4, 15, 6, RED_ML)
    c.rect(4, 7, 11, 9, RED_ML)
    hl(c, 6, 2, RED_L, 4)
    hl(c, 5, 3, RED_L, 4)
    c.rect(4, 4, 8, 5, RED_L)
    c.rect(4, 6, 5, 7, RED_L)
    c.col(33, 4, 12, RED_D)
    c.col(34, 3, 12, RED_D)
    c.col(35, 4, 12, RED_D)
    c.row(5, 35, 12, RED_D)
    for x in (14, 25):                    # tres almohadones de respaldo
        c.col(x, 3, 11, RED_D)

    # cojines del asiento (valor mas claro que el respaldo) --------------------
    for x0, x1 in ((7, 14), (16, 23), (25, 32)):
        rrect(c, x0, 13, x1, 18, RED_M)
        c.row(x0, x1, 13, RED_ML)
        hl(c, x0, 13, RED_L, 2)
        hl(c, x0, 14, RED_ML, 1)
        c.row(x0 + 1, x1 - 1, 18, RED_D)
        c.col(x1, 14, 17, RED_D)
        c.dot(x0 + 4, 16, RED_D)

    # brazos oscuros -----------------------------------------------------------
    for x0, lit in ((1, True), (33, False)):
        c.rect(x0, 8, x0 + 5, 18, MAROON)
        c.row(x0 + 1, x0 + 4, 7, MAROON)
        if lit:
            c.col(x0, 8, 18, RED_D)
            c.row(x0 + 1, x0 + 4, 7, RED_M)
            c.col(x0 + 1, 8, 12, RED_M)
        else:
            c.rect(x0 + 4, 9, x0 + 5, 18, MAROON_D)
            c.col(x0 + 5, 8, 18, MAROON_D)
    c.dot(1, 8, MAROON)

    # faldon y patas -----------------------------------------------------------
    c.rect(3, 19, 36, 21, MAROON)
    hl(c, 3, 19, RED_D, 14)
    c.row(4, 36, 21, MAROON_D)
    c.col(36, 19, 21, MAROON_D)
    for x0 in (5, 31):
        c.rect(x0, 22, x0 + 3, 23, WOOD_M)
        c.col(x0, 22, 23, WOOD_L)
        c.col(x0 + 3, 22, 23, WOOD_D)


# ===========================================================================
# 5. FOGON DE COCINA — 24x24. "Cocina de hierro con dos hornillas, horno con
#    llama y tubo." NO es un asiento. Alzado: dos hornillas asomando por
#    silueta sobre la placa (sin cara superior), mandos, boca del horno DE
#    FRENTE con fuego, y tubo de humo.
# ===========================================================================
@d("decoration_kitchen_stove", 24, 24)
def kitchen_stove(c):
    contact(c, 11.5, 21.5, 8.5)

    # tubo de humo con sombrerete ----------------------------------------------
    c.rect(15, 1, 19, 2, STV_M)
    c.row(15, 19, 1, STV_L)
    hl(c, 15, 1, IRON_L, 1)
    c.dot(19, 2, STV_D)
    c.rect(16, 3, 18, 6, STV_M)
    c.col(16, 3, 6, STV_L)
    c.col(18, 3, 6, STV_D)

    # dos hornillas: solo su bulto por encima de la placa (sin cara superior) ---
    for cx, lit in ((5, True), (11, False)):   # separadas: pegadas se leen como un borron
        c.rect(cx - 2, 4, cx + 2, 5, STV_D)
        c.row(cx - 1, cx + 1, 3, STV_M)
        c.row(cx - 2, cx + 2, 4, STV_M)
        c.row(cx - 1, cx + 1, 3, STV_L if lit else STV_M)
        if lit:
            c.dot(cx - 1, 3, IRON_L)
            c.dot(cx - 2, 4, STV_L)

    # placa superior (metal: highlight arriba) ---------------------------------
    c.rect(2, 6, 21, 7, STV_M)
    c.row(2, 21, 6, IRON_M)
    hl(c, 2, 6, IRON_L, 6)
    c.row(2, 21, 7, STV_D)

    # cuerpo de hierro ---------------------------------------------------------
    c.rect(3, 8, 20, 19, STV_M)
    c.col(3, 8, 19, STV_L)                # canto izquierdo iluminado
    c.col(20, 8, 19, STV_D)
    c.row(4, 19, 19, STV_D)

    # banda de mandos + dos tiradores dorados ----------------------------------
    c.row(4, 19, 8, STV_D)
    c.row(4, 19, 9, STV_M)
    for x0 in (6, 14):
        c.rect(x0, 8, x0 + 2, 9, GOLD_M)
        c.dot(x0, 8, GOLD_XL)
        c.dot(x0 + 2, 9, WOOD_D)

    # marco del horno: hierro CLARO, para que el hueco se lea hundido ----------
    c.rect(5, 10, 18, 18, STV_L)
    c.row(5, 18, 10, IRON_M)
    hl(c, 5, 10, IRON_L, 3)
    c.col(18, 11, 18, STV_D)
    c.row(6, 18, 18, STV_D)

    # boca del horno de frente (arco) ------------------------------------------
    c.rect(7, 13, 16, 17, DARK)
    c.row(9, 14, 11, DARK)
    c.row(8, 15, 12, DARK)

    # fuego dentro de la boca --------------------------------------------------
    c.rect(7, 15, 16, 17, RED_D)
    c.rect(7, 16, 16, 17, EMBER)
    c.tri(10, 12, 17, 3, EMBER)
    c.tri(13, 13, 17, 2, EMBER)
    c.tri(10, 13, 17, 2, GOLD_M)
    c.tri(13, 15, 17, 1, GOLD_M)
    c.tri(11, 15, 17, 1, GOLD_L)
    c.row(9, 13, 17, GOLD_L)
    c.dot(10, 16, GOLD_XL)
    c.dot(11, 16, GOLD_XL)
    c.dot(8, 17, GOLD_M)
    c.dot(15, 17, GOLD_M)

    # el fuego tiñe de caliente el canto de delante ----------------------------
    c.row(8, 15, 18, WARM)
    c.dot(6, 17, WARM)
    c.dot(17, 17, WARM)

    # patas --------------------------------------------------------------------
    for x0 in (3, 17):
        c.rect(x0, 20, x0 + 3, 21, STV_D)
        c.col(x0, 20, 21, STV_M)
