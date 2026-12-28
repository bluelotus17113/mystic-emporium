#!/usr/bin/env python3
"""Grupo MESAS — rediseño FRONTAL de las 7 mesas marcadas 🟠 en Revision_Perspectiva.

El fallo comun del set original era el mismo en los 7: el tablero estaba dibujado
en escorzo (elipse o paralelogramo en fuga), o sea se veia la CARA SUPERIOR. La
Guia_Estilo prohibe ver 2+ caras de un mismo volumen.

Esqueleto compartido por las 7, en este orden de capas:
    1. sombra de contacto (elipse alpha 90) — lo unico que comunica altura
    2. patas / pedestal, con hueco transparente entre ellas
    3. tablero = FRANJA FINA en elevacion (nunca elipse)
    4. lo que la mesa lleva encima (identidad de cada una)

Luz arriba-izquierda: canto superior y columna izquierda claros, canto inferior y
columna derecha oscuros; el objeto "protagonista" de encima va a la izquierda.
"""
from props import d, shadow, C, hx, outlined, wood_fill, stone_fill, glass_shine  # noqa: F401

# --------------------------------------------------------------- paletas ---
# Rampas de madera (xdark, dark, mid, light, xlight). La rampa OAK es la misma
# que usa desk.png, el sprite frontal ya aprobado que sirve de norte.
OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))
HONEY = (hx("4a2f18"), hx("6b4526"), hx("8f6134"), hx("b9834a"), hx("d8a568"))
WALNUT = (hx("241611"), hx("3d271c"), hx("5a3a28"), hx("7d543a"), hx("a3744e"))

RED_XD, RED_D, RED_M, RED_L = hx("6e1f2a"), hx("9c3038"), hx("d04648"), hx("e88a8a")
GOLD_D, GOLD_M, GOLD_L, GOLD_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
CREAM_D, CREAM_M, CREAM_L = hx("b09a78"), hx("e8dcc0"), hx("f4f0e8")
CYAN_D, CYAN_M, CYAN_L = hx("3a7d88"), hx("6dc2ca"), hx("b8ecf0")
GRN_D, GRN_M, GRN_L = hx("346524"), hx("6daa2c"), hx("a8d959")
PUR_D, PUR_M, PUR_L = hx("3a2058"), hx("6e3aa0"), hx("9d6dff")
PINK_M, PINK_L = hx("d2739c"), hx("efa8c8")
GLASS_D, GLASS_M, GLASS_L = hx("6d8f9c"), hx("a9c8d2"), hx("d8ecf2")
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


def leg(c, x0, y0, x1, y1, ramp):
    """Pata frontal: columna izquierda clara, derecha en sombra."""
    xd, dk, md, lt, _ = ramp
    c.rect(x0, y0, x1, y1, md)
    c.col(x0, y0, y1, lt)
    c.col(x1, y0, y1, dk)
    c.row(x0, x1, y1, xd)


def hem(c, x0, x1, y, period=4):
    """Festón: muerde el borde inferior de un mantel para que no sea una recta."""
    for x in range(x0, x1 + 1):
        if (x - x0) % period == 0:
            c.dot(x, y, NADA)


def goblet(c, x, y):
    """Copa dorada de 3x4 con el pie apoyado en y."""
    c.row(x, x + 2, y - 3, GOLD_L)
    c.dot(x, y - 3, GOLD_XL)
    c.row(x, x + 2, y - 2, GOLD_M)
    c.dot(x + 1, y - 1, GOLD_D)
    c.row(x, x + 2, y, GOLD_M)
    c.dot(x, y, GOLD_L)


# =============================================================== 1. ROBLE ===
@d("decoration_wood_table", 32, 20)
def _wood_table(c):
    """Mesa rectangular solida de roble, con travesaño. Elevacion frontal."""
    shadow(c, 16, 17.5, 12, 1)
    leg(c, 3, 6, 7, 16, OAK)
    leg(c, 24, 6, 28, 16, OAK)
    panel(c, 7, 10, 24, 11, OAK)          # travesaño
    panel(c, 1, 1, 30, 5, OAK)            # tablero: franja fina, NO elipse
    veta(c, 1, 1, 30, 5, OAK, seed=3)
    c.row(1, 11, 1, OAK[4])               # canto iluminado arriba-izquierda
    c.row(2, 29, 6, OAK[0])               # sombra propia bajo el tablero
    # clavijas de ensamble
    c.dot(5, 3, OAK[4])
    c.dot(26, 3, OAK[1])


# ========================================================= 2. MANTEL ROJO ===
@d("decoration_round_table", 32, 24)
def _round_table(c):
    """Mesa redonda vestida: mantel rojo con borde dorado + centro de mesa."""
    shadow(c, 16, 21.5, 10, 1)
    # pie y pedestal
    c.row(8, 23, 21, OAK[1])
    c.row(9, 22, 20, OAK[2])
    c.row(11, 20, 19, OAK[3])
    c.col(8, 21, 21, OAK[3])
    leg(c, 13, 15, 18, 19, OAK)
    # mantel (mas estrecho que el tablero: se ve el canto de madera)
    c.rect(6, 8, 25, 15, RED_M)
    c.col(6, 8, 15, RED_L)
    c.col(7, 8, 15, RED_L)
    for x in range(10, 26, 4):            # pliegues verticales
        c.col(x, 9, 13, RED_D)
    c.col(25, 8, 15, RED_XD)
    c.row(6, 25, 14, GOLD_M)              # borde dorado
    c.row(6, 15, 14, GOLD_L)
    c.row(5, 26, 15, GOLD_D)              # fleco
    hem(c, 5, 26, 15, 3)
    # tablero redondo visto de canto: franja fina con extremos romos
    panel(c, 1, 6, 30, 7, OAK)
    c.row(3, 28, 5, OAK[3])
    c.row(3, 12, 5, OAK[4])
    c.dot(2, 6, OAK[3])
    c.dot(29, 6, OAK[1])
    # centro de mesa: jarroncito crema con florecita
    c.rect(11, 2, 15, 4, CREAM_M)
    c.col(11, 2, 4, CREAM_L)
    c.col(15, 2, 4, CREAM_D)
    c.row(11, 15, 4, CREAM_D)
    # La flor va apoyada en el pastel a y=1: a y=0 el contorno no cabe encima y
    # el remate salia rapado (se leia decapitada a ×2).
    c.row(12, 14, 1, PINK_M)
    c.dot(12, 1, PINK_L)
    c.dot(13, 1, GOLD_L)
    c.dot(13, 2, GRN_M)


# ============================================================ 3. CUADRADA ===
@d("decoration_mesa_cuadrada", 30, 26)
def _mesa_cuadrada(c):
    """Mesa cuadrada de madera clara: patas gruesas rectas + travesaño."""
    shadow(c, 15, 23.5, 12, 1)
    leg(c, 3, 8, 6, 22, HONEY)
    leg(c, 23, 8, 26, 22, HONEY)
    c.row(2, 7, 22, HONEY[1])             # zapatas
    c.row(22, 27, 22, HONEY[1])
    c.dot(2, 22, HONEY[3])
    c.dot(22, 22, HONEY[3])
    panel(c, 6, 16, 23, 17, HONEY)        # travesaño bajo
    panel(c, 3, 6, 26, 8, HONEY)          # faldón bajo el tablero
    c.row(4, 25, 8, HONEY[0])
    panel(c, 1, 1, 28, 5, HONEY)          # tablero
    veta(c, 1, 1, 28, 5, HONEY, seed=1)
    c.row(1, 10, 1, HONEY[4])
    c.dot(5, 7, HONEY[4])
    c.dot(24, 7, HONEY[1])


# ====================================================== 4. REDONDA MADERA ===
@d("decoration_mesa_redonda_madera", 32, 26)
def _mesa_redonda_madera(c):
    """Mesa redonda sencilla de madera: pedestal torneado y pie de tres patas."""
    shadow(c, 16, 23.5, 11, 1)
    # pie abierto
    c.row(11, 20, 18, OAK[2])
    c.row(9, 22, 19, OAK[2])
    c.row(8, 23, 20, OAK[2])
    c.row(7, 24, 21, OAK[1])
    c.row(6, 25, 22, OAK[0])
    for y, x0 in ((18, 11), (19, 9), (20, 8), (21, 7), (22, 6)):
        c.dot(x0, y, OAK[3])
        c.dot(x0 + 1, y, OAK[3])
    c.dot(15, 21, OAK[0])                 # hueco entre patas del pie
    c.dot(16, 21, OAK[0])
    # columna torneada
    leg(c, 14, 7, 17, 17, OAK)
    c.rect(12, 10, 19, 13, OAK[2])        # bulbo
    c.col(12, 10, 13, OAK[3])
    c.col(13, 10, 13, OAK[4])
    c.col(19, 10, 13, OAK[0])
    c.col(18, 10, 13, OAK[1])
    c.row(12, 19, 10, OAK[3])
    c.row(12, 19, 13, OAK[0])
    # tablero redondo de canto: franja fina con extremos romos
    panel(c, 1, 3, 30, 5, OAK)
    veta(c, 1, 3, 30, 5, OAK, seed=5)
    c.row(3, 28, 2, OAK[3])
    c.row(3, 13, 2, OAK[4])
    c.row(2, 29, 6, OAK[0])
    c.dot(1, 3, OAK[3])
    c.dot(30, 3, OAK[1])


# ============================================================ 5. ALQUIMIA ===
@d("decoration_mesa_alquimia", 36, 28)
def _mesa_alquimia(c):
    """Mesa de alquimia: nogal oscuro, balda inferior con tarros y frascos
    burbujeantes encima (matraz verde, botella purpura, redoma ambar)."""
    shadow(c, 17, 25.5, 15, 1)
    leg(c, 2, 16, 7, 24, WALNUT)
    leg(c, 28, 16, 33, 24, WALNUT)
    # balda inferior con tarros de reactivos
    panel(c, 7, 21, 28, 22, WALNUT)
    for x, col, lit, dk in ((9, GRN_M, GRN_L, GRN_D), (16, RED_M, RED_L, RED_D),
                            (23, PUR_M, PUR_L, PUR_D)):
        c.row(x + 1, x + 2, 17, WALNUT[3])   # tapa de corcho
        c.rect(x, 18, x + 3, 20, col)
        c.col(x, 18, 20, lit)
        c.col(x + 3, 18, 20, dk)
        c.row(x, x + 3, 20, dk)
        c.dot(x, 20, col)
    # tablero
    panel(c, 1, 12, 34, 15, WALNUT)
    veta(c, 1, 12, 34, 15, WALNUT, seed=7)
    c.row(1, 12, 12, WALNUT[4])
    c.row(2, 33, 16, WALNUT[0])
    # --- redoma ambar de fondo redondo (izquierda)
    c.row(5, 8, 7, GOLD_M)
    c.rect(4, 8, 9, 10, GOLD_M)
    c.row(5, 8, 11, GOLD_M)
    c.col(4, 8, 10, GOLD_L)
    c.dot(5, 7, GOLD_L)
    c.col(9, 8, 10, GOLD_D)
    c.row(5, 8, 11, GOLD_D)
    c.rect(6, 4, 7, 6, GLASS_M)           # cuello
    c.col(6, 4, 6, GLASS_L)
    c.row(5, 8, 3, WALNUT[3])             # corcho
    c.dot(5, 3, WALNUT[4])
    c.dot(5, 8, GLASS_L)                  # brillo del vidrio
    c.dot(6, 9, GLASS_L)
    # --- matraz conico con liquido verde burbujeante (centro-izquierda)
    c.row(14, 17, 3, GLASS_M)             # boca
    c.dot(14, 3, GLASS_L)
    c.dot(17, 3, GLASS_D)
    c.rect(15, 4, 16, 5, GLASS_M)         # cuello corto
    c.col(15, 4, 5, GLASS_L)
    c.row(14, 17, 6, GLASS_M)             # cono de vidrio
    c.row(13, 18, 7, GLASS_M)
    c.dot(14, 6, GLASS_L)
    c.dot(13, 7, GLASS_L)
    c.dot(17, 6, GLASS_D)
    c.dot(18, 7, GLASS_D)
    c.row(12, 19, 8, GRN_L)               # menisco
    c.row(12, 19, 9, GRN_M)
    c.rect(11, 10, 20, 11, GRN_M)
    c.col(11, 10, 11, GRN_L)
    c.dot(12, 9, GRN_L)
    c.col(20, 10, 11, GRN_D)
    c.dot(19, 9, GRN_D)
    c.row(11, 20, 11, GRN_D)
    c.dot(14, 10, GRN_L)                  # burbujas dentro
    c.dot(17, 11, GRN_L)
    c.dot(16, 9, GLASS_L)
    # --- botella purpura alta (derecha)
    c.rect(24, 6, 28, 11, PUR_M)
    c.col(24, 6, 11, PUR_L)
    c.col(28, 6, 11, PUR_D)
    c.row(24, 28, 11, PUR_D)
    c.rect(25, 2, 26, 5, PUR_D)
    c.dot(25, 3, PUR_L)
    c.row(24, 27, 1, GOLD_M)              # tapon dorado
    c.dot(24, 1, GOLD_L)
    c.dot(26, 8, PUR_L)
    # --- vial cyan pequeño (borde derecho)
    c.rect(30, 8, 32, 11, CYAN_M)
    c.col(30, 8, 11, CYAN_L)
    c.col(32, 8, 11, CYAN_D)
    c.row(30, 32, 7, WALNUT[3])


# ============================================================ 6. BANQUETE ===
@d("decoration_mesa_banquete", 48, 26)
def _mesa_banquete(c):
    """Mesa larga de banquete, vestida: faldon con galon dorado, caballetes y
    servicio puesto (candelabro, pan, asado en fuente, copa, botella)."""
    shadow(c, 23, 23.5, 19, 1)
    leg(c, 4, 13, 9, 22, OAK)
    leg(c, 38, 13, 43, 22, OAK)
    panel(c, 9, 17, 38, 18, OAK)          # travesaño largo
    # faldon del mantel
    c.rect(3, 10, 44, 13, CREAM_M)
    c.row(3, 44, 10, CREAM_L)
    c.col(3, 10, 13, CREAM_L)
    for x in range(7, 45, 5):             # pliegues
        c.col(x, 10, 11, CREAM_D)
    c.col(44, 10, 13, CREAM_D)
    c.row(3, 44, 12, GOLD_M)              # galon dorado
    c.row(3, 20, 12, GOLD_L)
    c.row(3, 44, 13, GOLD_D)
    hem(c, 3, 44, 13, 4)
    # tablero
    panel(c, 1, 7, 46, 9, OAK)
    veta(c, 1, 7, 46, 9, OAK, seed=2)
    c.row(1, 16, 7, OAK[4])
    # --- candelabro (izquierda)
    c.row(3, 8, 6, GOLD_M)
    c.row(3, 6, 6, GOLD_L)
    c.col(5, 4, 5, GOLD_M)
    c.col(6, 4, 5, GOLD_D)
    c.rect(5, 2, 6, 3, CREAM_L)
    c.dot(6, 3, CREAM_D)
    c.row(5, 6, 1, GOLD_L)
    c.dot(5, 1, GOLD_XL)                  # la punta se queda en y=1: a y=0 el
                                          # contorno no cabe y la llama salia cortada
    # --- pan
    c.rect(10, 4, 15, 6, OAK[3])
    c.row(10, 15, 4, OAK[4])
    c.dot(15, 6, OAK[1])
    c.dot(12, 5, OAK[1])
    c.dot(13, 5, OAK[1])
    # --- fuente con asado (centro)
    c.row(18, 30, 6, CREAM_M)
    c.row(18, 24, 6, CREAM_L)
    c.row(19, 29, 5, CREAM_L)
    c.rect(21, 3, 27, 4, RED_D)
    c.row(21, 27, 3, RED_M)
    c.dot(21, 3, RED_L)
    c.dot(27, 4, RED_XD)
    c.dot(20, 4, GRN_M)
    c.dot(28, 4, GRN_D)
    c.dot(24, 2, GOLD_L)
    # --- copa
    goblet(c, 33, 6)
    # --- botella de vino (derecha)
    c.rect(39, 3, 42, 6, GRN_D)
    c.col(39, 3, 6, GRN_M)
    c.col(42, 3, 6, hx("1e3d16"))
    c.rect(40, 1, 41, 2, GRN_D)           # cuello bajado 1 px: el tapon tocaba
    c.dot(40, 2, GRN_M)                   # y=0 y se quedaba sin contorno encima
    c.row(40, 41, 1, RED_D)
    c.dot(40, 4, GRN_L)
    # --- copita
    goblet(c, 44, 6)


# ================================================================= 7. TÉ ===
@d("decoration_mesa_te", 24, 24)
def _mesa_te(c):
    """Mesita de té: tablero redondo de canto, patas finas, balda con azucarero
    y encima la tetera humeante con su taza."""
    shadow(c, 11, 21.5, 9, 1)
    leg(c, 3, 11, 6, 20, HONEY)
    leg(c, 17, 11, 20, 20, HONEY)
    c.row(2, 7, 20, HONEY[1])             # pies
    c.row(16, 21, 20, HONEY[1])
    c.dot(2, 20, HONEY[3])
    c.dot(16, 20, HONEY[3])
    panel(c, 6, 15, 17, 16, HONEY)        # balda
    c.rect(8, 13, 15, 14, CREAM_M)        # dos platos apilados en la balda
    c.row(8, 15, 14, CREAM_D)
    c.dot(8, 13, CREAM_L)
    c.rect(9, 11, 14, 12, CREAM_M)
    c.row(9, 14, 12, CREAM_D)
    c.dot(9, 11, CREAM_L)
    # tablero
    panel(c, 1, 9, 22, 10, HONEY)
    c.row(3, 20, 8, HONEY[3])
    c.row(3, 10, 8, HONEY[4])
    c.row(2, 21, 11, HONEY[0])
    c.dot(2, 9, HONEY[3])
    c.dot(21, 9, HONEY[1])
    # --- tetera (izquierda): pitorro macizo a la izquierda, asa en C a la derecha
    c.dot(1, 3, CYAN_M)                   # pitorro
    c.row(1, 2, 4, CYAN_M)
    c.row(2, 3, 5, CYAN_D)
    c.dot(1, 4, CYAN_L)
    c.rect(10, 4, 11, 6, CYAN_D)          # asa en C
    c.dot(10, 5, NADA)
    c.rect(3, 4, 9, 6, CYAN_M)            # cuerpo panzudo
    c.row(4, 8, 3, CYAN_M)
    c.row(4, 8, 7, CYAN_D)
    c.row(5, 7, 8, CYAN_D)
    c.col(3, 4, 6, CYAN_L)
    c.dot(4, 3, CYAN_L)
    c.col(9, 4, 6, CYAN_D)
    c.dot(4, 4, CREAM_L)                  # brillo de porcelana arriba-izquierda
    c.dot(5, 4, CREAM_L)
    c.dot(4, 5, CYAN_L)
    c.row(4, 8, 2, CYAN_D)                # tapa
    c.row(4, 6, 2, CYAN_M)
    c.dot(6, 1, GOLD_L)                   # pomo
    # vapor: pegado en diagonal al pomo, si va suelto el contorno lo trocea
    c.dot(7, 1, CREAM_L)                  # vapor bajado a y=1: en y=0 se quedaba
    c.dot(8, 1, CREAM_M)                  # sin contorno y el pomo salia rapado
    # --- taza y platillo (derecha)
    c.row(13, 19, 8, CREAM_D)             # platillo
    c.row(13, 15, 8, CREAM_M)
    c.rect(14, 5, 18, 7, CREAM_M)         # taza
    c.col(14, 5, 7, CREAM_L)
    c.col(18, 5, 7, CREAM_D)
    c.row(15, 18, 7, CREAM_D)
    c.row(14, 18, 5, CYAN_M)              # filo cyan
    c.dot(18, 5, CYAN_D)
    c.dot(15, 6, CREAM_L)
    c.dot(19, 6, CREAM_D)                 # asita
