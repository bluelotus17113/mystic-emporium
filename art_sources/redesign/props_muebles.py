#!/usr/bin/env python3
"""MUEBLES DE ALMACENAJE Y TRABAJO — rediseño FRONTAL (fachada, sin 3/4).

Los 6 originales estaban marcados 🟠 MODERADA en Revision_Perspectiva por
enseñar la cara superior en fuga y/o el lateral del mismo volumen. Aquí todo se
dibuja como ELEVACIÓN: el tablero es una franja fina vista de canto, las baldas
son franjas horizontales, los montantes son columnas verticales. La altura la
comunica SOLO la sombra de contacto (salvo la repisa de pared, que proyecta su
sombra bajo la balda porque no toca el suelo).

Luz arriba-izquierda: montante izquierdo claro, derecho oscuro; canto superior
de cada tabla iluminado, canto inferior en sombra; los objetos claros (dorados,
crema) se colocan a la izquierda y los oscuros a la derecha.

Contorno: lo pone props.build() con outlined(..., OUTLINE=#2b1b35). Aquí solo se
pintan los rellenos.
"""
from props import (  # noqa: F401
    d, shadow, C, hx, outlined, wood_fill, stone_fill, glass_shine,
)

# --- paleta (Guia_Estilo: maderas miel→chocolate, dorados, acentos DB16) ----
W_XL, W_L, W_M, W_D = hx("c89b6a"), hx("a87848"), hx("855a14"), hx("5c3c10")
W_XD = hx("3b260c")                       # hueco / trasera de un mueble

G_D, G_M, G_L, G_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
I_D, I_M, I_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
SILVER = hx("d8dce8")

RED = (hx("d04648"), hx("e88a8a"), hx("9c3038"))
BLUE = (hx("597dce"), hx("8fb0e8"), hx("30346d"))
GRN = (hx("6daa2c"), hx("a8d959"), hx("346524"))
CYAN = (hx("6dc2ca"), hx("b8ecf0"), hx("3a7d88"))
PUR = (hx("9d6dff"), hx("c89bff"), hx("6e3aa0"))
PINK = (hx("d2739c"), hx("efa8c8"), hx("9c3038"))
GOLD = (hx("d27d2c"), hx("f0c060"), hx("855a14"))
CREAM = (hx("e8dcc0"), hx("f4f0e8"), hx("a87848"))

SHINE = (244, 240, 232, 170)              # brillo de vidrio, alpha 120-230


# ------------------------------------------------------------- utilidades ---
def _over(c, x, y, col):
    """Composita `col` (con alpha) sobre lo ya pintado.

    C.dot ASIGNA el pixel, asi que pintar vidrio con dot agujerearia el mueble
    (se veria el suelo del juego a traves de la trasera). Con _over el vidrio
    tiñe lo que hay detras y solo queda translucido si no habia nada.
    """
    if not (0 <= x < c.w and 0 <= y < c.h):
        return
    r, g, b, a = c.p[x, y]
    if a == 0:
        c.p[x, y] = col
        return
    k = col[3] / 255.0
    c.p[x, y] = (int(r + (col[0] - r) * k),
                 int(g + (col[1] - g) * k),
                 int(b + (col[2] - b) * k), a)


def _film(c, x0, y0, x1, y1, col=(184, 224, 236, 46)):
    """Velo de vidrio sobre una vitrina: tiñe sin tapar el contenido."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            _over(c, x, y, col)


def _shine(c, x, y, n=2, thick=1):
    """Brillo diagonal del vidrio, alpha 205 (contrato: 120-230)."""
    for i in range(n):
        for t in range(thick):
            c.dot(x + i + t, y + i, SHINE)


def _grain(c, x0, y0, x1, y1, col=W_D, step=13, seed=0):
    """Veta de madera: rayitas de 2 px con hash espacial (no lineal)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x * 5 + y * 11 + seed) % step == 0:
                c.dot(x, y, col)
                c.dot(x + 1, y, col)


def _board(c, x0, y0, x1, y1, lit=0.6, joint=True):
    """Tabla horizontal vista de CANTO: canto superior lit, inferior en sombra.

    El cambio de tono cae sobre la junta entre dos tablones, para que la
    transicion clara/oscura se lea como carpinteria y no como un degradado.
    """
    c.rect(x0, y0, x1, y1, W_M)
    mid = int(x0 + (x1 - x0) * lit)
    c.row(x0, mid, y0, W_XL)
    c.row(mid + 1, x1, y0, W_L)
    if joint and x1 - x0 >= 12:
        c.col(mid, y0, y1, W_D)
    if y1 > y0:
        c.row(x0, x1, y1, W_D)


def _post(c, x0, y0, x1, y1, lit=True):
    """Montante vertical. El de la izquierda recibe la luz."""
    c.rect(x0, y0, x1, y1, W_L if lit else W_M)
    c.col(x0, y0, y1, W_XL if lit else W_L)
    c.col(x1, y0, y1, W_M if lit else W_D)


def _backing(c, x0, y0, x1, y1):
    """Trasera del hueco: oscura, con la luz entrando por arriba-izquierda."""
    c.rect(x0, y0, x1, y1, W_XD)
    c.row(x0, x1, y0, W_D)
    c.col(x0, y0, y1, W_D)


def _book(c, x, ybase, w, h, tone, band=False):
    base, light, dark = tone
    y0 = ybase - h + 1
    c.rect(x, y0, x + w - 1, ybase, base)
    c.col(x, y0, ybase, light)
    if w >= 3:
        c.col(x + w - 1, y0, ybase, dark)
    c.row(x, x + w - 1, y0, light)
    c.row(x, x + w - 1, ybase, dark)
    if band and h >= 5:
        c.row(x, x + w - 1, y0 + 2, G_L)


def _shelf_of_books(c, x0, x1, ybase, plan):
    """Coloca la lista (ancho, alto, tono, banda) mientras quepa."""
    x = x0
    for w, h, tone, band in plan:
        if x + w - 1 > x1:
            break
        _book(c, x, ybase, w, h, tone, band)
        x += w + 1
    return x


def _bottle(c, x, y, tone, w=5, h=7, cork=W_L):
    """Frasco frontal: corcho ancho, cuello de 1 px, hombro y panza.

    El estrangulamiento del cuello es lo que lo separa de un tarro: sin el, a
    esta escala un rectangulo con tapa se lee como bolsa o cajita.
    """
    base, light, dark = tone
    x1, cx = x + w - 1, x + w // 2
    c.row(x + 1, x1 - 1, y, cork)                 # corcho
    c.dot(x + 1, y, W_XL)
    c.dot(x1 - 1, y, W_D)
    c.dot(cx, y + 1, light)                       # cuello (vidrio vacio)
    c.row(x + 1, x1 - 1, y + 2, light)            # hombro
    c.rect(x, y + 3, x1, y + h - 1, base)         # panza con liquido
    c.col(x, y + 3, y + h - 2, light)
    c.col(x1, y + 3, y + h - 2, dark)
    c.row(x, x1, y + h - 1, dark)                 # fondo
    _shine(c, x + 1, y + (4 if h >= 7 else 3))    # brillo diagonal 2 px


def _crate(c, x0, y0, x1, y1, clasp=True):
    """Cajita de duelas verticales. El fleje va HORIZONTAL: en vertical se leia
    como una vela encendida."""
    c.rect(x0, y0, x1, y1, W_L)
    c.row(x0, x1, y0, W_XL)
    c.row(x0, x1, y1, W_D)
    c.col(x1, y0, y1, W_M)
    for x in range(x0 + 2, x1, 3):                # duelas
        c.col(x, y0 + 1, y1 - 1, W_M)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if clasp:                                     # cierre de 2x2, no un fleje
        c.row(cx - 1, cx, cy, G_L)                # entero: se leia como barra
        c.row(cx - 1, cx, cy + 1, G_D)


def _drawer(c, x0, y0, x1, y1, knob=True):
    """Frente de cajon: ranura oscura + cara con luz arriba-izquierda."""
    c.frame(x0, y0, x1, y1, W_D)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, W_L)
    c.row(x0 + 1, x1 - 1, y0 + 1, W_XL)
    c.col(x0 + 1, y0 + 1, y1 - 1, W_XL)
    c.row(x0 + 1, x1 - 1, y1 - 1, W_M)
    if knob:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        c.row(cx - 2, cx + 2, cy, G_L)
        if y1 - y0 >= 6:                          # tirador de 2 px solo si cabe
            c.row(cx - 2, cx + 2, cy + 1, G_D)


# ============================================================== 48 x 24 =====
@d("decoration_shelf", 48, 24)
def _dec_shelf(c):
    """Estante largo de madera con libros de colores, frasco y cajita."""
    shadow(c, 23.5, 21.5, 22, 1.5)

    c.rect(1, 1, 46, 21, W_M)
    _post(c, 1, 1, 3, 21, lit=True)
    _post(c, 44, 1, 46, 21, lit=False)
    _board(c, 1, 1, 46, 3)                      # remate superior
    _board(c, 1, 19, 46, 21, lit=0.5)           # zocalo
    _grain(c, 4, 2, 43, 2, seed=3)

    # hueco de arriba: libros
    _backing(c, 4, 4, 43, 10)
    _board(c, 4, 11, 43, 12)
    plan = [(3, 7, GOLD, True), (2, 6, CREAM, False), (3, 7, RED, True),
            (2, 5, CYAN, False), (3, 6, GRN, False), (2, 7, BLUE, False),
            (3, 6, PUR, True), (2, 5, PINK, False), (3, 7, BLUE, False),
            (2, 6, GRN, False), (3, 6, RED, False), (2, 7, PUR, False)]
    _shelf_of_books(c, 5, 42, 10, plan)

    # hueco de abajo: libros tumbados + frasco + cajita
    _backing(c, 4, 13, 43, 18)
    _book(c, 5, 18, 3, 6, CREAM, True)
    _book(c, 9, 18, 2, 5, BLUE, False)
    _book(c, 12, 18, 3, 6, GOLD, False)
    _bottle(c, 17, 12, CYAN, h=7)
    _crate(c, 24, 14, 31, 18)
    _book(c, 34, 18, 3, 6, PUR, True)
    _book(c, 38, 18, 2, 5, RED, False)
    _book(c, 41, 18, 2, 6, GRN, False)


# ============================================================== 48 x 24 =====
@d("decoration_reception_desk", 48, 24)
def _dec_reception_desk(c):
    """Mostrador largo con registro, campanita dorada y plantita."""
    shadow(c, 23.5, 21.5, 21, 1.5)

    # --- objetos sobre el mostrador (base en y=6) ---
    # campanita dorada (izquierda: lleva la luz)
    c.row(10, 11, 1, G_L)
    c.row(9, 12, 2, G_M)
    c.row(8, 13, 3, G_M)
    c.row(7, 14, 4, G_M)
    c.row(7, 14, 5, G_M)
    c.col(9, 2, 5, G_L)
    c.dot(8, 3, G_XL)
    c.dot(8, 4, G_XL)
    c.col(13, 3, 5, G_D)
    c.col(14, 4, 5, G_D)
    c.row(6, 15, 6, W_D)                        # peana

    # registro abierto
    c.row(21, 23, 2, CREAM[1])
    c.row(26, 28, 2, CREAM[0])
    c.row(20, 24, 3, CREAM[1])
    c.row(25, 29, 3, CREAM[0])
    c.row(19, 30, 4, CREAM[1])
    c.row(25, 30, 4, CREAM[0])
    c.row(19, 30, 5, CREAM[0])
    c.row(19, 30, 6, W_D)                       # tapa
    c.col(24, 2, 5, W_L)                        # lomo
    c.col(25, 3, 5, W_M)
    c.dot(28, 5, RED[0])                        # marcapaginas
    c.dot(28, 6, RED[2])

    # plantita
    c.row(36, 37, 1, GRN[1])
    c.row(39, 40, 1, GRN[0])
    c.row(35, 38, 2, GRN[1])
    c.row(39, 41, 2, GRN[0])
    c.row(35, 41, 3, GRN[0])
    c.row(38, 41, 3, GRN[2])
    c.row(36, 40, 4, G_M)                       # tiesto
    c.row(37, 40, 5, G_M)
    c.row(37, 40, 6, G_D)
    c.dot(36, 4, G_L)
    c.dot(37, 5, G_L)

    # --- mueble ---
    c.rect(2, 10, 45, 19, W_M)                  # cuerpo
    _board(c, 1, 7, 46, 9)                      # tablero de canto
    _grain(c, 3, 8, 44, 8, seed=5)
    for x0 in (2, 17, 32):
        _drawer(c, x0, 11, x0 + 13, 18)
    _board(c, 4, 20, 43, 21, lit=0.5)           # zocalo retranqueado
    c.col(2, 10, 19, W_L)                       # canto izquierdo iluminado
    c.col(45, 10, 19, W_D)


# ============================================================== 28 x 28 =====
@d("decoration_display_case", 28, 28)
def _dec_display_case(c):
    """Vitrina de vidrio con tesoros: moneda, cristal cyan, pocion y gema."""
    shadow(c, 13.5, 25.5, 12, 1.5)

    c.rect(1, 1, 26, 25, W_M)
    _board(c, 1, 1, 26, 2)                      # cornisa
    c.row(1, 26, 3, W_L)                        # travesaño superior
    _post(c, 1, 3, 3, 20, lit=True)
    _post(c, 24, 3, 26, 20, lit=False)
    c.col(13, 3, 20, W_L)                       # parteluz
    c.col(14, 3, 20, W_M)

    # --- vitrina de arriba: moneda + cristal cyan ---
    _backing(c, 4, 4, 12, 10)
    _backing(c, 15, 4, 23, 10)
    c.row(8, 10, 5, G_L)                        # moneda (disco de canto)
    c.row(7, 11, 6, G_M)
    c.row(7, 11, 7, G_M)
    c.row(7, 11, 8, G_M)
    c.row(8, 10, 9, G_D)
    c.col(7, 6, 7, G_L)
    c.dot(8, 6, G_XL)
    c.col(11, 7, 8, G_D)
    c.dot(10, 8, G_D)
    c.dot(9, 7, G_XL)
    c.dot(19, 4, CYAN[1])                       # cristal: punta superior
    c.row(18, 20, 5, CYAN[0])
    c.rect(17, 6, 21, 8, CYAN[0])               # cuerpo facetado
    c.col(17, 6, 8, CYAN[1])
    c.dot(18, 5, CYAN[1])
    c.col(21, 6, 8, CYAN[2])
    c.row(18, 20, 9, CYAN[2])                   # punta inferior
    c.dot(19, 10, CYAN[2])
    c.dot(18, 6, SILVER)

    # --- vitrina de abajo: pocion + gema ---
    _board(c, 4, 11, 23, 12, joint=False)
    _backing(c, 4, 13, 12, 18)
    _backing(c, 15, 13, 23, 18)
    _bottle(c, 6, 13, PUR, h=6)                 # pocion
    c.row(17, 21, 14, RED[1])                   # gema: mesa plana
    c.row(16, 22, 15, RED[0])                   # cintura (lo mas ancho)
    c.dot(16, 15, RED[1])
    c.dot(22, 15, RED[2])
    c.row(17, 21, 16, RED[0])
    c.dot(17, 16, RED[1])
    c.dot(21, 16, RED[2])
    c.row(17, 21, 17, RED[2])                   # pabellon (base ancha: en punta
    c.row(18, 20, 18, RED[2])                   # se leia como copa de vino)
    c.dot(18, 14, SILVER)

    # --- vidrio: velo + brillo diagonal en la esquina superior-izquierda ---
    _film(c, 4, 4, 12, 10)
    _film(c, 15, 4, 23, 10)
    _film(c, 4, 13, 12, 18)
    _film(c, 15, 13, 23, 18)
    _shine(c, 4, 4, n=2)
    _shine(c, 15, 4, n=2)
    _shine(c, 4, 13, n=2)
    _shine(c, 15, 13, n=2)

    # --- base con cajon ---
    c.row(1, 19, 19, W_XL)
    c.row(20, 26, 19, W_L)
    c.row(1, 26, 20, W_D)
    c.rect(1, 21, 26, 25, W_M)
    _drawer(c, 3, 21, 24, 24)
    c.row(2, 25, 25, W_D)
    c.col(1, 21, 25, W_L)
    c.col(26, 21, 25, W_D)


# ============================================================== 28 x 16 =====
@d("decoration_wall_shelf_books", 28, 16)
def _dec_wall_shelf_books(c):
    """Repisa de PARED con libros de colores y escuadras. Sin patas."""
    # libros (apoyan en y=8, la balda va justo debajo)
    plan = [(3, 8, CREAM, True), (2, 7, GOLD, False), (3, 8, RED, True),
            (2, 6, CYAN, False), (3, 7, BLUE, False), (2, 8, GRN, False),
            (3, 7, PUR, True), (2, 6, PINK, False), (3, 8, BLUE, False),
            (2, 7, GRN, False)]
    _shelf_of_books(c, 2, 25, 8, plan)

    # sombra PROYECTADA bajo la balda (no toca el suelo: no lleva elipse)
    col = (0x2b, 0x1b, 0x35, 90)
    c.rect(4, 11, 26, 12, col)
    c.row(6, 26, 13, col)

    # balda
    _board(c, 1, 9, 26, 10)
    _grain(c, 3, 9, 24, 9, col=W_M, seed=7)

    # escuadras
    for bx in (5, 18):
        c.rect(bx, 11, bx + 4, 11, W_L)
        c.rect(bx + 1, 12, bx + 3, 12, W_M)
        c.dot(bx + 2, 13, W_D)
        c.dot(bx, 11, W_XL)


# ============================================================== 32 x 24 =====
@d("decoration_potion_rack", 32, 24)
def _dec_potion_rack(c):
    """Estante de madera con 8 frascos de pociones de colores en 2 filas."""
    shadow(c, 15.5, 21.5, 14, 1.5)

    c.rect(1, 1, 30, 20, W_M)
    _board(c, 1, 1, 30, 2)
    _post(c, 1, 1, 2, 20, lit=True)
    _post(c, 29, 1, 30, 20, lit=False)

    _backing(c, 3, 3, 28, 9)
    _backing(c, 3, 12, 28, 18)

    fila_a = (GOLD, CYAN, GRN, PUR)
    fila_b = (CREAM, RED, BLUE, PINK)
    for i, tone in enumerate(fila_a):
        _bottle(c, 4 + i * 6, 3, tone, h=7)
    for i, tone in enumerate(fila_b):
        _bottle(c, 4 + i * 6, 12, tone, h=7)

    _board(c, 3, 10, 28, 11)                    # balda intermedia
    _board(c, 1, 19, 30, 20, lit=0.5)           # zocalo


# ============================================================== 32 x 24 =====
@d("decoration_workbench", 32, 24)
def _dec_workbench(c):
    """Banco de trabajo con martillo, madera, clavos y repisa inferior."""
    shadow(c, 15.5, 21.5, 14, 1.5)

    # --- herramientas encima: APOYAN en y=5, pegadas al tablero (y=6) ---
    c.rect(2, 3, 5, 5, I_M)                     # martillo: cabeza
    c.row(2, 5, 3, I_L)
    c.col(5, 3, 5, I_D)
    c.dot(2, 3, SILVER)
    c.rect(6, 4, 11, 5, W_L)                    # martillo: mango
    c.row(6, 11, 4, W_XL)
    c.row(6, 11, 5, W_M)

    c.rect(15, 2, 21, 3, W_L)                   # tablas apiladas
    c.row(15, 21, 2, W_XL)
    c.row(15, 21, 3, W_M)
    c.rect(14, 4, 22, 5, W_L)
    c.row(14, 22, 4, W_XL)
    c.row(14, 22, 5, W_M)

    for nx in (25, 28):                         # clavos
        c.row(nx, nx + 2, 3, I_L)
        c.dot(nx + 2, 3, I_D)
        c.col(nx + 1, 4, 5, I_M)

    # --- banco ---
    _board(c, 1, 6, 30, 8)                      # tablero de canto
    _grain(c, 3, 7, 28, 7, seed=2)
    for x0, x1 in ((2, 11), (14, 22), (25, 30)):
        c.row((x0 + x1) // 2, min(x1 + 1, 30), 6, W_M)   # sombra de la herramienta
    c.rect(3, 9, 28, 11, W_M)                   # faldon
    c.row(3, 28, 9, W_L)
    c.row(3, 28, 11, W_D)

    _post(c, 3, 12, 6, 20, lit=True)            # patas
    _post(c, 25, 12, 28, 20, lit=False)
    c.row(2, 7, 21, W_D)                        # pies
    c.row(24, 29, 21, W_D)

    # repisa inferior con carga (hueco oscuro = separacion entre las piezas)
    _backing(c, 7, 12, 24, 15)
    _crate(c, 7, 12, 14, 15, clasp=False)
    c.rect(18, 14, 24, 15, W_L)                 # tablones de repuesto
    c.row(18, 24, 14, W_XL)
    c.row(18, 24, 15, W_M)
    _board(c, 5, 16, 26, 17, joint=False)
