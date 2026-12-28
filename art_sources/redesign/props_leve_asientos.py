#!/usr/bin/env python3
"""Grupo ASIENTOS Y CAMAS (🟡 LEVE) — 5 rediseños en ALZADO FRONTAL.

El escorzo de estos 5 era suave, pero el fallo medido era otro y peor:

  sprite                   lienzo   arte original   contorno   luz
  decoration_dining_chair  14x24    4x11  (13%)     #52333f    -12 (derecha)
  decoration_silla_cojin   20x26    11x18 (38%)     #1f1d25     -8
  decoration_bed_single    32x20    17x12 (32%)     #1f1d25    -14
  decoration_straw_bed     32x16    17x7  (23%)     #1f1d25     +8
  rc_silla_espera          64x64    -                #52333f    +1

O sea: props diminutos flotando en lienzos grandes, contorno fuera de contrato y
cuatro de cinco iluminados desde la DERECHA. Aqui todos ocupan el lienzo (margen
de 1 px para el contorno + 2 filas libres abajo para la sombra que compone
build()) y la luz entra siempre por arriba-izquierda.

Convenciones del modulo:
  * NO se dibuja contorno ni sombra de contacto: los pone build().
  * margen de 1 px en todo el borde; nada de contenido en y=0 ni pegado a y=h-1.
  * madera = rampa OAK, la misma de props_mesas.py / desk.png (se copia el
    literal a proposito: no importo otro modulo de agente para no acoplarme a el).
  * cada asiento tiene un rasgo propio para que a x2 no se confundan entre si:
      taburete (ya en juego) -> sin respaldo
      dining_chair           -> estrecha, todo madera, dos vanos y pala central
      silla_cojin            -> cojin rojo gordo que vuela sobre el asiento
      rc_silla_espera        -> pieza grande: respaldo de barrotes, brazos,
                                medallon dorado y cojin azul
"""
from props import d, shadow, C, hx, outlined, wood_fill, stone_fill, glass_shine  # noqa: F401

# ------------------------------------------------------------------ paleta ---
# Rampa de madera del set (xdark, dark, mid, light, xlight).
OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))

RED_XD, RED_D, RED_M, RED_ML, RED_L = (
    hx("6e1f2a"), hx("9c3038"), hx("d04648"), hx("e0666a"), hx("e88a8a"))
BLU_XD, BLU_D, BLU_M, BLU_L, BLU_XL = (
    hx("232a52"), hx("30346d"), hx("597dce"), hx("8fb0e8"), hx("c2dcf5"))
CREAM_D, CREAM_M, CREAM_L = hx("b09a78"), hx("e8dcc0"), hx("f4f0e8")
TICK_D = hx("8f7a5c")             # canto inferior del colchon (cutí)
GOLD_D, GOLD_M, GOLD_L, GOLD_XL = (
    hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0"))
# Paja: MISMA rampa que decoration_haybale (props_leve_objetos.STRAW). Antes esta
# era propia y mas apagada, y el mismo material se leia como heno dorado en el fardo
# y como barro seco en el jergon. Lo pobre del jergon se cuenta con la silueta
# despeinada y el hundimiento, no ensuciando el color.
STRAW_XD, STRAW_D, STRAW_M, STRAW_L = (
    hx("6b4416"), hx("9c6a22"), hx("c8943c"), hx("e6bc66"))
SACK_D, SACK_M, SACK_L = hx("46331f"), hx("6b5136"), hx("917152")  # arpillera
NADA = (0, 0, 0, 0)


# -------------------------------------------------------------- utilidades ---
def panel(c, x0, y0, x1, y1, ramp, hl=True):
    """Superficie frontal plana: 3 tonos, luz arriba-izquierda."""
    _, dk, md, lt, xl = ramp
    c.rect(x0, y0, x1, y1, md)
    c.row(x0, x1, y1, dk)
    c.col(x1, y0, y1, dk)
    if hl:
        c.row(x0, x1, y0, lt)
        c.col(x0, y0, y1, lt)
        c.row(x0, x0 + max(1, (x1 - x0) // 3), y0, xl)


def veta(c, x0, y0, x1, y1, ramp, seed=0):
    """Veta de madera: rayitas horizontales cortas, no lineas continuas."""
    dk = ramp[1]
    for y in range(y0 + 1, y1):
        if (y * 37 + seed * 101) % 5 > 2:
            continue
        x = x0 + 1 + (y * 7 + seed) % 4
        while x < x1 - 1:
            ln = 1 + (x * 13 + y * 7 + seed) % 3
            c.row(x, min(x + ln, x1 - 1), y, dk)
            x += ln + 3 + (x * 5 + seed) % 4


def post(c, x0, y0, x1, y1, ramp, lit=True):
    """Montante / pata vista de frente: canto izquierdo claro, derecho oscuro."""
    xd, dk, md, lt, _ = ramp
    c.rect(x0, y0, x1, y1, md)
    c.col(x0, y0, y1, lt if lit else md)
    c.col(x1, y0, y1, dk if lit else xd)


def cushion(c, x0, y0, x1, y1, dk, md, lt, xl=None):
    """Cojin mullido visto de FRENTE (su cara delantera, nunca la de sentarse):
    esquinas comidas, canto superior claro, panza en sombra abajo-derecha."""
    c.rect(x0, y0, x1, y1, md)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        c.dot(x, y, NADA)
    c.row(x0 + 1, x1 - 1, y0, lt)
    c.col(x0, y0 + 1, y1 - 1, lt)
    if xl is not None:
        c.row(x0 + 1, x0 + max(1, (x1 - x0) // 3), y0, xl)
    c.row(x0 + 1, x1 - 1, y1, dk)
    c.col(x1, y0 + 1, y1 - 1, dk)


# ===========================================================================
# 1. SILLA DE COMEDOR — 14x24. "Silla de comedor de madera sencilla."
#    Sobria y estrecha: copete, pala central y dos vanos abiertos, sin
#    tapiceria ninguna. Antes eran
#    4x11 px de arte en 14x24: una astilla. Ahora ocupa 12x21.
# ===========================================================================
@d("decoration_dining_chair", 14, 24)
def dining_chair(c):
    # montantes del respaldo, que siguen hasta el suelo como patas
    post(c, 2, 1, 3, 21, OAK, lit=True)
    post(c, 10, 1, 11, 21, OAK, lit=False)

    # copete arqueado (las esquinas comidas evitan el bloque duro)
    panel(c, 2, 1, 11, 3, OAK)
    c.dot(2, 1, NADA)
    c.dot(11, 1, NADA)
    c.dot(11, 2, OAK[0])

    # travesano central del respaldo. Los huecos son de 3 filas a proposito:
    # con 2 el contorno de arriba y el de abajo se tocan, el vano se rellena de
    # tinta y el respaldo se lee como una tabla maciza.
    panel(c, 3, 7, 10, 9, OAK)
    veta(c, 3, 7, 10, 9, OAK, seed=6)
    c.row(3, 5, 7, OAK[4])

    # asiento: franja de canto, mas ancha que el respaldo
    panel(c, 1, 13, 12, 15, OAK)
    veta(c, 1, 13, 12, 15, OAK, seed=2)
    c.row(1, 5, 13, OAK[4])
    c.row(2, 11, 16, OAK[0])          # sombra propia bajo el asiento

    # faldon y travesano bajo entre patas
    panel(c, 4, 16, 9, 17, OAK, hl=False)
    panel(c, 4, 19, 9, 19, OAK)

    # zapatas
    c.row(1, 3, 21, OAK[1])
    c.row(10, 12, 21, OAK[0])
    c.dot(1, 21, OAK[3])


# ===========================================================================
# 2. SILLA CON COJIN — 20x26. Su identidad es el cojin: gordo, rojo, con
#    capiton y tachuelas, volando sobre el asiento. El copete con orejas la
#    separa del armario que parecia en las primeras pruebas.
# ===========================================================================
@d("decoration_silla_cojin", 20, 26)
def silla_cojin(c):
    # montantes / patas traseras
    post(c, 4, 2, 5, 23, OAK, lit=True)
    post(c, 14, 2, 15, 23, OAK, lit=False)

    # copete con OREJAS: vuela 2 px por fuera de los montantes. Es la senal que
    # convierte la silueta en "silla"; sin ella, marco + vano oscuro se leia
    # como la puerta de un armario.
    panel(c, 2, 1, 17, 3, OAK)
    veta(c, 2, 1, 17, 3, OAK, seed=9)
    c.row(3, 8, 1, OAK[4])
    for x, y in ((2, 1), (17, 1), (2, 3), (17, 3)):
        c.dot(x, y, NADA)
    c.dot(16, 2, OAK[0])

    # vano del respaldo (x=6..13, y=4..10) con las esquinas redondeadas
    for x, y in ((6, 4), (13, 4), (6, 10), (13, 10)):
        c.dot(x, y, OAK[2])
    c.dot(6, 4, OAK[3])
    # travesano bajo del respaldo
    panel(c, 4, 11, 15, 12, OAK)
    c.row(4, 7, 11, OAK[4])

    # cojin rojo: el rasgo propio de esta silla. Gordo (6 filas) y con la
    # coronilla mordida para que sea un bulto mullido y no una banda plana.
    cushion(c, 1, 13, 18, 18, RED_D, RED_M, RED_ML, RED_L)
    c.dot(2, 13, NADA)
    c.dot(17, 13, NADA)
    c.row(3, 16, 13, RED_ML)
    c.row(3, 8, 13, RED_L)
    c.row(2, 17, 17, RED_D)
    c.row(2, 17, 18, RED_XD)
    for x in (5, 10, 15):             # capiton (tres, no dos: dos = ojos)
        c.dot(x, 15, RED_XD)
        c.dot(x, 14, RED_L if x < 11 else RED_ML)
    for x in (3, 16):                 # tachuela dorada en cada esquina
        c.dot(x, 17, GOLD_M)
    c.dot(3, 17, GOLD_L)

    # armazon del asiento bajo el cojin
    panel(c, 2, 19, 17, 20, OAK)

    # patas delanteras con pie ensanchado + travesano
    panel(c, 6, 21, 13, 21, OAK)
    c.row(3, 6, 23, OAK[1])
    c.row(13, 16, 23, OAK[0])
    c.dot(3, 23, OAK[3])


# ===========================================================================
# 3. SILLA DE ESPERA — 64x64. "Silla de espera de madera con respaldo de
#    barrotes y cojin azul." Es la pieza grande del lote (recepcion): respaldo
#    alto de tres barrotes, medallon dorado en el copete, brazos con remate
#    redondeado, cojin azul mullido y travesano entre patas.
# ===========================================================================
@d("rc_silla_espera", 64, 64)
def rc_silla_espera(c):
    # --- montantes traseros (mueren detras del cojin) -------------------------
    post(c, 9, 4, 14, 39, OAK, lit=True)
    post(c, 49, 4, 54, 39, OAK, lit=False)
    for y0 in (18, 20):               # anillo torneado
        c.row(8, 15, y0, OAK[3])
        c.row(48, 55, y0, OAK[1])
    c.col(8, 18, 20, OAK[4])
    c.col(55, 18, 20, OAK[0])

    # --- copete arqueado ------------------------------------------------------
    panel(c, 9, 4, 54, 9, OAK)
    c.row(12, 51, 3, OAK[3])
    c.row(16, 47, 2, OAK[2])
    c.row(16, 30, 2, OAK[3])
    veta(c, 10, 4, 53, 9, OAK, seed=3)
    c.row(9, 24, 4, OAK[4])
    c.row(10, 53, 10, OAK[0])
    for x, y in ((9, 4), (54, 4), (12, 3), (51, 3), (16, 2), (47, 2)):
        c.dot(x, y, NADA)             # esquinas comidas -> arco, no ladrillo

    # medallon dorado del copete: rombo tallado (un rectangulo con ranura se
    # leia como una hebilla)
    for y in range(3, 10):
        r = 3 - abs(y - 6)
        c.row(31 - r, 32 + r, y, GOLD_M)
    c.dot(31, 3, GOLD_L)              # cara arriba-izquierda del rombo
    c.row(30, 32, 4, GOLD_L)
    c.row(29, 31, 5, GOLD_L)
    c.row(29, 30, 6, GOLD_L)
    c.dot(31, 4, GOLD_XL)
    c.dot(30, 5, GOLD_XL)
    c.row(32, 34, 7, GOLD_D)          # cara abajo-derecha en sombra
    c.row(32, 33, 8, GOLD_D)
    c.dot(32, 9, GOLD_D)
    c.rect(31, 5, 32, 7, OAK[0])      # calado central
    c.dot(31, 5, OAK[1])

    # --- barrotes del respaldo ------------------------------------------------
    for x0, lit in ((21, True), (30, True), (39, False)):
        c.rect(x0, 10, x0 + 3, 33, OAK[2])
        c.col(x0, 10, 33, OAK[3] if lit else OAK[2])
        c.col(x0 + 3, 10, 33, OAK[1] if lit else OAK[0])
        c.rect(x0, 19, x0 + 3, 21, OAK[3] if lit else OAK[2])   # torneado
        c.col(x0 + 3, 19, 21, OAK[1])
        c.row(x0, x0 + 3, 22, OAK[1])

    # --- travesano bajo del respaldo -----------------------------------------
    panel(c, 9, 34, 54, 38, OAK)
    veta(c, 10, 34, 53, 38, OAK, seed=8)
    c.row(9, 24, 34, OAK[4])

    # --- brazos: barra horizontal FUERA del montante, con remate redondo ------
    for x0, x1, lit in ((2, 9, True), (54, 61, False)):
        panel(c, x0, 28, x1, 32, OAK, hl=lit)
        c.dot(x0, 28, NADA)
        c.dot(x1, 28, NADA)
        c.dot(x0, 32, NADA)
        c.dot(x1, 32, NADA)
        if lit:
            c.row(x0 + 1, x1 - 2, 28, OAK[4])
            c.dot(x0, 29, OAK[4])
        else:
            c.row(x0 + 1, x1 - 1, 32, OAK[0])
            c.col(x1, 29, 31, OAK[0])

    # --- patas delanteras: bajan desde el brazo hasta el suelo ----------------
    post(c, 3, 32, 8, 60, OAK, lit=True)
    post(c, 55, 32, 60, 60, OAK, lit=False)
    for y0 in (43, 45):               # anillo torneado, hace juego con el respaldo
        c.row(2, 9, y0, OAK[3])
        c.row(54, 61, y0, OAK[1])
    c.col(2, 43, 45, OAK[4])
    c.col(61, 43, 45, OAK[0])
    c.row(2, 9, 59, OAK[1])           # zapata
    c.row(2, 9, 60, OAK[0])
    c.row(54, 61, 59, OAK[0])
    c.row(54, 61, 60, OAK[0])
    c.dot(2, 59, OAK[3])

    # --- cojin azul -----------------------------------------------------------
    cushion(c, 9, 38, 54, 48, BLU_D, BLU_M, BLU_L, BLU_XL)
    c.row(10, 53, 47, BLU_D)
    c.row(10, 53, 48, BLU_XD)
    c.row(10, 53, 39, BLU_L)          # vivo del cojin
    c.row(10, 25, 39, BLU_XL)
    for x in (17, 31, 45):            # capiton: hoyuelo de 2 px, no una raya
        c.row(x, x + 1, 43, BLU_D)    # (a 1 px se leian como velitas)
        c.row(x, x + 1, 44, BLU_XD)
        c.row(x, x + 1, 42, BLU_L if x < 32 else BLU_M)
    # sin galon dorado en el cojin: la linea de oro se leia como banda naranja y
    # las tachuelas sueltas como confeti. El unico oro de la pieza es el medallon.

    # --- faldon / armazon del asiento ----------------------------------------
    panel(c, 9, 49, 54, 53, OAK)
    veta(c, 10, 49, 53, 53, OAK, seed=11)
    c.row(9, 24, 49, OAK[4])
    for x in range(11, 53, 6):        # festoneado del faldon
        c.dot(x, 53, NADA)
        c.dot(x + 1, 53, NADA)

    # --- travesano entre patas delanteras ------------------------------------
    panel(c, 8, 54, 55, 56, OAK)
    c.row(8, 22, 54, OAK[4])


# ===========================================================================
# 4. CAMA INDIVIDUAL — 32x20. "Cama individual con cabecera de madera, manta
#    azul y almohada." ALZADO desde el lado largo: la cabecera es un panel
#    FRONTAL, el colchon una franja de canto y la manta cae por delante. En
#    ningun momento se ve la superficie de dormir.
# ===========================================================================
@d("decoration_bed_single", 32, 20)
def bed_single(c):
    # --- larguero del bastidor (debajo de todo) -------------------------------
    panel(c, 4, 12, 27, 13, OAK)
    c.row(4, 12, 12, OAK[4])

    # --- cabecera -------------------------------------------------------------
    panel(c, 1, 2, 8, 12, OAK)
    veta(c, 1, 2, 8, 12, OAK, seed=4)
    c.row(2, 7, 1, OAK[3])            # remate arqueado
    c.row(2, 4, 1, OAK[4])
    c.dot(2, 1, NADA)
    c.dot(7, 1, NADA)
    panel(c, 3, 4, 6, 10, OAK, hl=False)   # cuarteron hundido
    c.row(3, 6, 4, OAK[0])
    c.col(3, 4, 10, OAK[0])
    c.row(3, 6, 10, OAK[3])

    # --- piecero bajo ---------------------------------------------------------
    panel(c, 26, 9, 30, 12, OAK)
    c.row(27, 29, 9, OAK[3])

    # --- colchon: franja de canto, nunca la cara de dormir --------------------
    # en tono tostado, no crema: con el mismo valor que la almohada las dos
    # piezas se fundian en una sola mancha blanca.
    c.rect(8, 9, 25, 11, CREAM_D)
    c.row(8, 25, 9, CREAM_M)
    c.row(8, 25, 11, TICK_D)
    for x in range(9, 25, 4):         # pespunte del colchon
        c.dot(x, 10, TICK_D)

    # --- almohada apoyada en la cabecera --------------------------------------
    cushion(c, 8, 5, 16, 8, CREAM_D, CREAM_L, CREAM_L)
    c.row(9, 15, 6, CREAM_L)
    c.row(9, 12, 5, CREAM_L)
    c.row(10, 15, 8, CREAM_D)
    c.dot(15, 7, CREAM_D)

    # --- manta azul por delante del colchon -----------------------------------
    c.rect(13, 10, 25, 14, BLU_M)
    c.row(13, 25, 10, BLU_L)
    c.col(13, 10, 14, BLU_L)
    c.row(13, 25, 14, BLU_D)
    c.row(20, 25, 13, BLU_D)
    c.col(25, 11, 14, BLU_D)
    for x in (17, 21):                # pliegues de la caida
        c.col(x, 11, 13, BLU_D)
    c.dot(24, 14, NADA)               # dobladillo mordido: no es una recta
    c.dot(20, 14, NADA)
    c.dot(16, 14, NADA)
    # embozo de la sabana doblado sobre la manta
    c.row(13, 18, 10, CREAM_L)
    c.dot(13, 11, CREAM_L)
    c.dot(14, 11, CREAM_M)
    c.dot(15, 11, CREAM_M)
    c.dot(18, 10, CREAM_D)

    # --- patas ---------------------------------------------------------------
    post(c, 2, 14, 4, 17, OAK, lit=True)
    post(c, 26, 14, 28, 17, OAK, lit=False)
    c.row(2, 4, 17, OAK[1])
    c.row(26, 28, 17, OAK[0])


# ===========================================================================
# 5. JERGON DE PAJA — 32x16. "Cama de paja dorada con hundimiento central y
#    pajitas sueltas." Tiene que leerse POBRE al lado de bed_single: cero
#    madera, cero manta, silueta desigual, paja apagada y un rollo de
#    arpillera por almohada.
# ===========================================================================
def _straw_top(x):
    """Perfil superior del jergon: dos montones (cabecera y pies) con el
    HUNDIMIENTO central donde se tumba uno. El perfil va LISO: metiendo ruido
    columna a columna la silueta salia en dientes de sierra y a x2 se leia como
    un monton de oro, no como paja. Lo hirsuto lo dan las briznas sueltas."""
    if x <= 1:
        return 11
    if x == 2:
        return 10
    if x == 3:
        return 9
    if x <= 11:
        return 7                      # monton de la cabecera (bajo el rollo)
    if x <= 13:
        return 8
    if x <= 19:
        return 9                      # hundimiento central
    if x <= 21:
        return 8
    if x <= 27:
        return 7                      # monton de los pies
    if x == 28:
        return 8
    if x == 29:
        return 9
    return 11


def _straw_bottom(x):
    """El jergon se derrama en los extremos: el canto no es una recta."""
    if x <= 2 or x >= 29:
        return 12
    return 13


@d("decoration_straw_bed", 32, 16)
def straw_bed(c):
    # --- masa de paja ---------------------------------------------------------
    for x in range(1, 31):
        top, bot = _straw_top(x), _straw_bottom(x)
        for y in range(top, bot + 1):
            h = (x * 7 + y * 17) % 9
            if y == bot:                          # base pisada y sucia
                col = STRAW_XD if h % 3 else STRAW_D
            elif y == bot - 1:
                col = STRAW_D
            elif y == top:
                col = STRAW_L if x < 17 else STRAW_M
            else:
                col = STRAW_M
            c.dot(x, y, col)

    # briznas TUMBADAS: trazos horizontales de 2-3 px (la paja de un jergon esta
    # acostada). Claras a la izquierda, oscuras a la derecha = luz arriba-izq.
    for x in range(2, 29):
        top, bot = _straw_top(x), _straw_bottom(x)
        for dy, mod, off in ((1, 6, 0), (2, 5, 2), (3, 7, 1), (4, 4, 3)):
            y = top + dy
            if y >= bot - 1:
                continue
            if (x * 3 + off) % mod == 0:
                c.row(x, min(x + 1 + (x % 2), 29), y,
                      STRAW_L if x < 16 else STRAW_D)

    # sombra del hundimiento central: sin ella el hueco no se lee
    for x in range(12, 22):
        t = _straw_top(x)
        c.row(x, x, t, STRAW_D)
        if 13 <= x <= 20:
            c.dot(x, t + 1, STRAW_D if x < 17 else STRAW_XD)
    # tierra pisada
    for x, y in ((7, 12), (13, 12), (19, 12), (24, 11), (27, 12)):
        c.dot(x, y, STRAW_XD)

    # --- briznas asomando por el borde ---------------------------------------
    # De 2 px: una brizna de 1 px queda envuelta por el contorno y se convierte
    # en una mota oscura (trampa conocida del set). Y pegadas al perfil: si se
    # separan 1 px flotan como barritas sueltas.
    for x0, col in ((13, STRAW_L), (17, STRAW_M), (22, STRAW_M), (26, STRAW_D)):
        c.row(x0, x0 + 1, _straw_top(x0) - 1, col)
    for x0, y0, n, col in ((1, 10, 2, STRAW_L), (28, 11, 2, STRAW_D)):
        c.row(x0, x0 + n, y0, col)    # puntas de paja saliendo por los lados

    # --- rollo de arpillera por almohada -------------------------------------
    # (rectangular se leia como una piedra y con ataduras oscuras como una caja;
    #  ahora es un bulto elipsoidal y en marron tela, no en gris canto rodado)
    c.disc(7, 5.0, 4.2, 2.2, SACK_M)
    c.disc(6, 4.6, 3.2, 1.5, SACK_L)
    c.disc(6, 5.0, 2.4, 1.0, SACK_M)
    c.dot(4, 4, SACK_L)
    c.row(4, 10, 6, SACK_D)           # panza en sombra abajo-derecha
    c.dot(10, 5, SACK_D)
    c.dot(3, 5, SACK_M)
    c.col(9, 3, 6, SACK_D)            # costura del rollo
    c.dot(9, 4, SACK_M)
    c.dot(5, 5, SACK_D)               # remiendo
