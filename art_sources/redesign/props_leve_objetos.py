#!/usr/bin/env python3
"""Grupo OBJETOS DE SOBREMESA Y EXTERIOR — los 7 sprites marcados 🟡 LEVE.

Fallo comun del set original (medido, no a ojo):

  * el objeto ocupaba entre el 17% y el 29% del PNG (tome_stack: 10x10 px dentro
    de un lienzo de 24x24) y se leia como una mota;
  * el "contorno" era el mismo azul marino #2f354f / #1f1d25 que servia de sombra,
    asi que ni habia contorno de contrato ni sombra direccional. En cash_register
    eso se veia claro: el tercio DERECHO entero era un bloque plano de #2f354f
    (32 px, el color mas usado del sprite) — de ahi el sesgo de luz +50, que no
    era iluminacion arriba-izquierda sino media cara apagada;
  * varios (tarot_pile, wheelbarrow, guest_book) ya no se reconocian: manchas
    diagonales sin silueta legible a x2.

Aqui se redibujan los 7 en ELEVACION FRONTAL plana, con el concepto que fija la
columna "Descripcion Sprite" del Catalogo (hoja Edificios) — no se cambia ningun
concepto, asi que no hay celda que actualizar:

  cash_register  Registradora de hierro con pantallita cyan y teclas doradas.
  chalkboard     Pizarra verde con marco de madera, escritura y tiza.
  guest_book     Libro de visitas rojo abierto con pluma dorada.
  tarot_pile     Mazo de cartas de tarot purpura con carta volteada (estrella).
  tome_stack     Pila de 3 tomos (rojo, azul, verde) con paginas visibles.
  wheelbarrow    Carretilla de madera con rueda de hierro y carga (planta, oro).
  haybale        Fardo de heno dorado con dos amarres de cuerda.

Reglas de composicion que respetan las 7 funciones:
  - nada de contenido en y=0 ni contorno propio: lo pone build().
  - el pixel mas bajo del objeto va en y = h-3, para que quepan la fila del
    contorno y la elipse de contacto que compone build().
  - luz arriba-izquierda: canto superior y columna izquierda claros, canto
    inferior y columna derecha oscuros.
"""
from props import d, shadow, C, hx, outlined, wood_fill, stone_fill, glass_shine  # noqa: F401
from props_mesas import OAK  # misma rampa de roble del set; no crear una cuarta

# ---------------------------------------------------------------- paletas ---
# (xdark, dark, mid, light, xlight)
IRON = (hx("1f1c2b"), hx("3b3849"), hx("5d5a70"), hx("8b88a0"), hx("bab7cc"))
STRAW = (hx("6b4416"), hx("9c6a22"), hx("c8943c"), hx("e6bc66"), hx("f8e0a0"))
ROPE = (hx("4a2f18"), hx("6b4526"), hx("8f6134"), hx("b9834a"), hx("d8a568"))
SOIL = (hx("2a1a10"), hx("40291a"), hx("563620"), hx("7c5030"), hx("8f6640"))

GOLD_D, GOLD_M, GOLD_L, GOLD_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
CYAN_D, CYAN_M, CYAN_L = hx("3a7d88"), hx("6dc2ca"), hx("b8ecf0")
PAGE_D, PAGE_M, PAGE_L = hx("b09a78"), hx("e8dcc0"), hx("f4f0e8")
INK = hx("4b3d6b")
CHALK_D, CHALK_M, CHALK_L = hx("8fa8a0"), hx("cfe0d8"), hx("f2f8f4")
SLATE_D, SLATE_M, SLATE_L = hx("14301f"), hx("1e4430"), hx("2e6045")
GRN_D, GRN_M, GRN_L = hx("346524"), hx("6daa2c"), hx("a8d959")

# tapas de libro (xdark, dark, mid, light)
COV_RED = (hx("5a1620"), hx("8c2630"), hx("c03c44"), hx("e07a80"))
COV_BLUE = (hx("1b2050"), hx("2c3a78"), hx("4a68b8"), hx("86a8e4"))
COV_GRN = (hx("1c3a1a"), hx("2f5a26"), hx("4e8c34"), hx("8cc457"))
# cartas
PUR_XD, PUR_D, PUR_M, PUR_L = hx("241338"), hx("3a2058"), hx("6e3aa0"), hx("9d6dff")

NADA = (0, 0, 0, 0)


# ------------------------------------------------------------- utilidades ---
def plate(c, x0, y0, x1, y1, ramp, lit=True):
    """Placa frontal plana de 3 tonos: claro arriba-izquierda, oscuro abajo-dcha."""
    _, dk, md, lt, xl = ramp
    c.rect(x0, y0, x1, y1, md)
    c.row(x0, x1, y1, dk)
    c.col(x1, y0, y1, dk)
    if lit:
        c.row(x0, x1, y0, lt)
        c.col(x0, y0, y1, lt)
        c.dot(x0, y0, xl)


def veta(c, x0, y0, x1, y1, ramp, seed=0):
    """Veta de madera: rayitas horizontales cortas (nunca lineas continuas)."""
    dk = ramp[1]
    for y in range(y0 + 1, y1):
        if (y * 37 + seed * 101) % 5 > 2:
            continue
        x = x0 + 1 + (y * 7 + seed) % 4
        while x < x1 - 1:
            ln = 1 + (x * 13 + y * 7 + seed) % 3
            c.row(x, min(x + ln, x1 - 1), y, dk)
            x += ln + 3 + (x * 5 + seed) % 4


def dashes(c, y, spans, col):
    """Renglon de escritura: trazos cortos separados, no una linea continua."""
    for x0, x1 in spans:
        c.row(x0, x1, y, col)


def tome(c, x0, y0, x1, y1, cov, spine_left=True):
    """Libro TUMBADO en elevacion frontal.

    De frente no se ve la portada (mira al techo): se ve el CANTO DE PAGINAS
    entre los dos labios de la tapa, y en un extremo el lomo redondeado con sus
    cabezadas. Eso lo separa de los libros de pie (lomos verticales de colores)
    de decoration_shelf y decoration_wall_shelf_books.
    """
    xd, dk, md, lt = cov
    # tapa superior (labio) y base
    c.rect(x0, y0, x1, y1, md)
    c.row(x0, x0 + (x1 - x0) // 3, y0, lt)     # canto iluminado arriba-izquierda
    c.row(x1 - 2, x1, y0, dk)                  # y su caida a la derecha, en 3 pasos
    c.row(x0, x1, y1 - 1, dk)
    c.row(x0, x1, y1, xd)
    # bloque de paginas, retranqueado del labio del corte delantero
    if spine_left:
        px0, px1 = x0 + 2, x1 - 1
    else:
        px0, px1 = x0 + 1, x1 - 2
    c.rect(px0, y0 + 1, px1, y1 - 2, PAGE_M)
    c.row(px0, px0 + (px1 - px0) * 2 // 3, y0 + 1, PAGE_L)
    c.row(px0, px1, y1 - 2, PAGE_D)
    x = px0 + 2                                # cuadernillos: ticks verticales,
    while x <= px1 - 1:                        # no un rayado horizontal continuo
        c.col(x, y0 + 2, y1 - 3, PAGE_D)
        x += 3 + (x * 7 + y0 * 5) % 3
    c.col(px1, y0 + 1, y1 - 2, PAGE_D)         # sombra propia a la derecha
    # lomo redondeado en un extremo + cabezadas
    if spine_left:
        c.rect(x0, y0, x0 + 1, y1, md)
        c.col(x0, y0 + 1, y1 - 1, lt)
        c.dot(x0 + 1, y0 + 2, GOLD_L)
        c.dot(x0 + 1, y1 - 3, GOLD_D)
        c.col(x1, y0, y1, dk)                  # labio del corte delantero
    else:
        c.rect(x1 - 1, y0, x1, y1, md)
        c.col(x1, y0, y1, dk)
        c.col(x1 - 1, y0 + 1, y1 - 1, md)
        c.dot(x1 - 1, y0 + 2, GOLD_L)
        c.dot(x1 - 1, y1 - 3, GOLD_D)
        c.col(x0, y0, y1, lt)
    # esquinas romas: el contorno de build() las redondea
    c.dot(x0, y0, NADA)
    c.dot(x1, y0, NADA)
    c.dot(x0, y1, NADA)
    c.dot(x1, y1, NADA)


# ================================================= 1. CAJA REGISTRADORA ====
@d("decoration_cash_register", 24, 24)
def _cash_register(c):
    """Registradora de hierro: corona con pantallita cyan, teclado de 8 teclas
    doradas y cajon con tirador. Elevacion frontal, tres cuerpos apilados.

    El teclado va en REJILLA 4x2: dos elementos claros simetricos sobre uno
    central se leerian como cara (le paso a kitchen_stove); ocho teclas iguales
    en cuadricula se leen como maquina.
    """
    # --- cajon / zocalo (el cuerpo mas ancho, abajo)
    plate(c, 1, 16, 22, 21, IRON)
    c.row(1, 11, 16, IRON[4])
    c.row(1, 22, 21, IRON[0])
    c.col(21, 16, 21, IRON[1])
    c.frame(3, 17, 20, 20, IRON[1])            # frente del cajon retranqueado
    c.rect(4, 18, 19, 19, IRON[2])
    c.row(4, 19, 18, IRON[3])
    c.row(9, 14, 18, GOLD_M)                   # tirador
    c.dot(9, 18, GOLD_L)
    c.dot(10, 18, GOLD_L)
    c.row(9, 14, 19, IRON[0])                  # sombra propia bajo el tirador

    # --- cuerpo del teclado
    plate(c, 3, 9, 20, 15, IRON)
    c.row(2, 21, 8, GOLD_M)                    # moldura dorada de separacion:
    c.row(2, 8, 8, GOLD_L)                     # tres pasos, nunca medio canto
    c.dot(2, 8, GOLD_XL)                       # claro y medio oscuro de golpe
    c.row(18, 21, 8, GOLD_D)
    c.row(4, 19, 15, IRON[0])
    for j, ky in enumerate((10, 13)):
        for i, kx in enumerate((5, 9, 13, 17)):
            base = GOLD_L if i < 2 else GOLD_M
            c.rect(kx, ky, kx + 1, ky + 1, base)
            c.dot(kx, ky, GOLD_XL if i < 2 else GOLD_L)
            c.dot(kx + 1, ky + 1, GOLD_D)
            c.dot(kx + 1, ky + 2, IRON[0])     # varilla de la tecla
            c.dot(kx, ky + 2, IRON[1])
    # manivela lateral (identidad de registradora antigua)
    c.col(21, 11, 13, IRON[2])
    c.dot(21, 11, IRON[3])
    c.rect(21, 10, 22, 10, GOLD_M)
    c.dot(22, 10, GOLD_L)

    # --- corona con la pantallita
    plate(c, 5, 3, 18, 7, IRON)
    c.row(6, 17, 2, GOLD_M)                    # remate dorado
    c.row(6, 10, 2, GOLD_L)
    c.row(16, 17, 2, GOLD_D)
    c.rect(11, 1, 12, 1, GOLD_L)               # florón (a y=1: en y=0 el contorno
    c.dot(12, 1, GOLD_M)                       # no cabe encima y sale rapado)
    c.rect(7, 4, 16, 6, CYAN_M)                # ventana
    c.row(7, 16, 4, CYAN_L)
    c.col(7, 4, 6, CYAN_L)
    c.row(7, 16, 6, CYAN_D)
    c.col(16, 4, 6, CYAN_D)
    for x in (9, 12, 15):                      # tres cifras (impar: no son ojos)
        c.dot(x, 5, IRON[0])
        c.dot(x + 1, 5, IRON[1])
    glass_shine(c, 8, 4)


# ========================================================= 2. PIZARRA =====
@d("decoration_chalkboard", 32, 24)
def _chalkboard(c):
    """Pizarra de avisos: marco de roble con repisa, superficie verde escrita a
    tiza (titulo subrayado + tres renglones) y la tiza en la repisa."""
    # patas
    plate(c, 4, 17, 8, 21, OAK)
    plate(c, 23, 17, 27, 21, OAK)
    c.row(3, 9, 21, OAK[1])
    c.row(22, 28, 21, OAK[1])
    c.dot(3, 21, OAK[3])
    c.dot(22, 21, OAK[3])

    # marco
    plate(c, 1, 1, 30, 17, OAK)
    veta(c, 1, 1, 30, 17, OAK, seed=4)
    c.row(1, 12, 1, OAK[4])
    c.row(2, 29, 17, OAK[0])
    c.dot(2, 2, OAK[4])                        # clavijas de ensamble
    c.dot(28, 2, OAK[1])
    c.dot(2, 15, OAK[3])
    c.dot(28, 15, OAK[1])

    # superficie de pizarra: la luz cae en CUÑA diagonal desde arriba-izquierda.
    # Un rectangulo claro dejaba un canto recto en mitad del tablero y se leia
    # como un borron cuadrado, no como iluminacion.
    c.rect(3, 3, 28, 15, SLATE_M)
    for i, y in enumerate(range(3, 12)):
        xe = 17 - 2 * i
        if xe > 3:
            c.row(3, xe, y, SLATE_L)
    c.row(3, 28, 3, SLATE_L)
    c.col(3, 3, 15, SLATE_L)
    c.row(3, 28, 15, SLATE_D)
    c.col(28, 3, 15, SLATE_D)
    c.row(24, 27, 12, SLATE_D)                 # esquina baja-derecha en penumbra
    c.row(25, 27, 11, SLATE_D)

    # escritura: titulo de 2 px + tres renglones de trazos cortos
    dashes(c, 5, ((5, 8), (10, 14), (16, 18)), CHALK_L)
    dashes(c, 6, ((5, 8), (10, 14), (16, 18)), CHALK_M)
    c.row(5, 18, 7, CHALK_D)                   # subrayado
    dashes(c, 9, ((5, 7), (9, 12), (14, 16), (18, 21)), CHALK_M)
    dashes(c, 11, ((5, 9), (11, 13), (15, 19)), CHALK_M)
    dashes(c, 13, ((5, 7), (9, 14)), CHALK_D)
    # estrellita dibujada a tiza
    c.dot(24, 6, CHALK_L)
    c.row(22, 26, 7, CHALK_M)
    c.row(23, 25, 8, CHALK_M)
    c.dot(23, 9, CHALK_D)
    c.dot(25, 9, CHALK_D)

    # repisa y tiza
    c.row(2, 29, 16, OAK[3])
    c.row(2, 12, 16, OAK[4])
    c.row(24, 29, 16, OAK[1])
    c.row(5, 7, 15, CHALK_L)                   # barra de tiza apoyada en la repisa
    c.dot(5, 15, CHALK_M)
    c.dot(8, 15, SLATE_D)                      # su sombra, para despegarla del verde
    c.rect(24, 14, 27, 15, OAK[2])             # borrador: madera arriba, fieltro
    c.row(24, 27, 14, OAK[3])                  # abajo (no un agujero oscuro)
    c.dot(24, 14, OAK[4])
    c.row(24, 27, 15, IRON[2])
    c.dot(27, 15, IRON[1])


# ================================================== 3. LIBRO DE VISITAS ===
@d("decoration_guest_book", 24, 16)
def _guest_book(c):
    """Libro de visitas abierto sobre el mostrador, visto en plano cenital
    (objeto plano: no hay volumen del que se vean dos caras). Tapa roja
    asomando por fuera, dos planas de papel con firmas y pluma dorada."""
    # tapa roja (asoma 1 px por todo el borde), esquinas romas para que no se
    # lea como un cuadro colgado
    c.rect(1, 3, 22, 13, COV_RED[2])
    c.row(1, 22, 3, COV_RED[3])
    c.col(1, 3, 13, COV_RED[3])
    c.row(1, 22, 13, COV_RED[0])
    c.col(22, 3, 13, COV_RED[1])
    for cx, cy in ((1, 3), (22, 3), (1, 13), (22, 13)):
        c.dot(cx, cy, NADA)

    # planas de papel
    c.rect(2, 4, 21, 12, PAGE_M)
    c.rect(2, 4, 11, 12, PAGE_L)               # plana izquierda, la iluminada
    c.row(3, 20, 4, PAGE_L)
    c.row(2, 21, 12, PAGE_D)
    c.col(21, 5, 12, PAGE_D)
    c.col(2, 5, 12, PAGE_L)
    # canal del lomo: se hunde hacia el centro, sin linea dura
    c.col(11, 5, 11, PAGE_D)
    c.col(12, 5, 11, PAGE_M)
    c.dot(12, 6, PAGE_D)
    c.dot(12, 10, PAGE_D)
    c.col(3, 6, 11, PAGE_D)                    # canto de las hojas de debajo
    c.col(20, 6, 11, PAGE_D)
    c.rect(17, 5, 19, 11, PAGE_M)              # plana derecha, en penumbra
    c.col(19, 5, 11, PAGE_D)

    # firmas: renglones de trazos cortos en la plana izquierda (y uno a medias
    # en la derecha, que es donde esta la pluma)
    dashes(c, 6, ((4, 6), (8, 9)), INK)
    dashes(c, 8, ((4, 5), (7, 10)), INK)
    dashes(c, 10, ((4, 7), (9, 10)), INK)
    dashes(c, 6, ((14, 16),), INK)

    # pluma dorada apoyada en la plana derecha: plumon ancho arriba-derecha,
    # canon fino hasta la punta entintada abajo-izquierda
    c.line(15, 11, 21, 5, PAGE_D)              # sombra de la pluma sobre la hoja
    c.line(14, 11, 20, 5, GOLD_L)              # canon, trazo continuo
    c.dot(15, 10, GOLD_L)
    c.dot(17, 8, GOLD_L)
    for bx, by in ((17, 6), (18, 6), (18, 5), (19, 5), (19, 4), (20, 4), (16, 7)):
        c.dot(bx, by, GOLD_XL)                 # plumon
    c.dot(20, 3, GOLD_L)
    c.dot(21, 4, GOLD_M)
    c.dot(19, 6, GOLD_M)
    c.dot(20, 5, GOLD_M)
    c.dot(14, 11, IRON[2])                     # canon metalico
    c.dot(13, 11, IRON[0])                     # punta entintada


# ==================================================== 4. CARTAS DE TAROT ==
@d("decoration_tarot_pile", 20, 16)
def _tarot_pile(c):
    """Mazo de tarot: tres cartas de espaldas apiladas en abanico (purpura con
    luna dorada) y delante una carta volteada boca arriba con la estrella.

    Son laminas PLANAS superpuestas, no un volumen en escorzo. Las cartas se
    distinguen de tome_stack por proporcion (verticales y finas) y por la cara
    crema con la estrella.
    """
    # dos cartas de debajo, desplazadas 1 px arriba-derecha cada una
    for x0, y0 in ((11, 1), (10, 2)):
        c.rect(x0, y0, x0 + 7, y0 + 10, PUR_M)
        c.frame(x0, y0, x0 + 7, y0 + 10, PUR_XD)
        c.row(x0 + 1, x0 + 6, y0 + 1, PUR_L)
        c.col(x0 + 6, y0 + 1, y0 + 9, PUR_D)
        c.row(x0 + 1, x0 + 6, y0 + 10, PAGE_D)   # canto de papel del mazo
        c.col(x0 + 7, y0 + 1, y0 + 9, PAGE_D)

    # carta de encima del mazo, con el dorso arcano
    c.rect(9, 3, 16, 13, PUR_M)
    c.frame(9, 3, 16, 13, PUR_XD)
    c.row(10, 15, 4, PUR_L)
    c.col(10, 4, 12, PUR_L)
    c.row(10, 15, 12, PUR_D)
    c.col(15, 4, 12, PUR_D)
    c.row(10, 15, 13, PAGE_D)                  # canto de papel de la carta
    c.dot(9, 13, PAGE_D)
    c.dot(10, 13, PAGE_M)
    c.frame(11, 5, 14, 11, PUR_D)              # orla interior
    c.dot(11, 5, PUR_L)
    # Dorso: retícula de estrellitas doradas. Cualquier figura maciza de 4x4 px
    # (luna, rombo) salia como un borron; una trama se lee a cualquier escala.
    for y in range(6, 11):
        for x in range(11, 15):
            if (x + y) % 3 == 0:
                c.dot(x, y, GOLD_M)
    c.dot(12, 8, GOLD_XL)                      # chispa central de 4 puntas
    c.dot(11, 8, GOLD_L)
    c.dot(13, 8, GOLD_L)
    c.dot(12, 7, GOLD_L)
    c.dot(12, 9, GOLD_L)

    # carta volteada boca arriba, delante y a la izquierda
    c.rect(1, 5, 8, 13, PAGE_L)
    c.frame(1, 5, 8, 13, PUR_M)
    c.row(2, 7, 6, PAGE_L)
    c.row(2, 7, 12, PAGE_D)
    c.col(7, 6, 12, PAGE_D)
    c.dot(1, 5, PUR_L)
    c.dot(8, 13, PUR_D)
    # estrella de cinco puntas (la carta volteada del contrato). Va en GOLD_M/D:
    # en GOLD_L sobre papel crema los dos tonos son casi iguales y la estrella
    # se deshacia en una mancha.
    c.dot(4, 7, GOLD_L)
    c.row(2, 6, 8, GOLD_M)
    c.dot(2, 8, GOLD_L)
    c.dot(3, 8, GOLD_L)
    c.row(3, 5, 9, GOLD_M)
    c.dot(3, 9, GOLD_L)
    c.dot(3, 10, GOLD_M)
    c.dot(5, 10, GOLD_M)


# ====================================================== 5. PILA DE TOMOS ==
@d("decoration_tome_stack", 24, 24)
def _tome_stack(c):
    """Tres tomos TUMBADOS uno sobre otro (rojo abajo, azul, verde arriba) con el
    canto de paginas a la vista y los lomos alternando de lado, mas una cinta
    marcapaginas asomando. Ocupa casi todo el lienzo: el original usaba 10x10 px
    de 24x24 y se leia como una mota."""
    tome(c, 1, 15, 22, 21, COV_RED, spine_left=True)
    tome(c, 3, 8, 21, 14, COV_BLUE, spine_left=False)
    tome(c, 2, 2, 18, 7, COV_GRN, spine_left=True)
    # cinta marcapaginas asomando del tomo azul por el corte delantero
    c.col(5, 12, 14, GOLD_M)
    c.dot(5, 12, GOLD_L)
    c.dot(5, 14, GOLD_D)
    c.dot(4, 14, GOLD_M)
    # cierre metalico del tomo verde
    c.dot(18, 4, GOLD_L)
    c.dot(18, 5, GOLD_D)


# ======================================================== 6. CARRETILLA ==
@d("decoration_wheelbarrow", 28, 20)
def _wheelbarrow(c):
    """Carretilla de madera vista de PERFIL estricto (una sola cara: la rueda
    obliga a esta vista, igual que los critters de perfil de la Guia). Rueda de
    hierro a la izquierda, artesa de tablas, mangos a la derecha y carga de
    tierra con brote y monedas."""
    # --- rueda de hierro: ANILLO claro sobre alma oscura y buje central.
    # Se dibuja antes que la artesa, que le tapa el cuarto superior derecho: la
    # rueda va delante y debajo, como en la carretilla real. El tono mas oscuro
    # de la llanta es IRON[2]: con IRON[1] se fundia con el contorno y la rueda
    # se leia como un pedrusco.
    for y in range(9, 18):
        for x in range(1, 10):
            dx, dy = x + 0.5 - 5.0, y + 0.5 - 13.0
            r2 = dx * dx + dy * dy
            if r2 > 4.2 * 4.2:
                continue
            if r2 >= 2.9 * 2.9:                # llanta
                if dx + dy < -2.0:
                    c.dot(x, y, IRON[4])
                elif dx + dy < 1.5:
                    c.dot(x, y, IRON[3])
                else:
                    c.dot(x, y, IRON[2])
            else:                              # alma, en sombra
                c.dot(x, y, IRON[0])
    # Buje en tono MEDIO, no claro: en claro se pegaba diagonalmente al arco
    # iluminado de la llanta y la rueda salia como una espiral.
    c.rect(4, 12, 5, 13, IRON[2])
    c.dot(4, 12, IRON[3])

    # --- pata trasera
    c.rect(18, 12, 19, 17, OAK[2])
    c.col(18, 12, 17, OAK[3])
    c.col(19, 12, 17, OAK[1])
    c.row(17, 17, 17, OAK[3])
    c.row(18, 20, 17, OAK[1])
    # --- larguero del chasis, visible entre la rueda y la pata
    c.row(7, 19, 11, OAK[2])
    c.row(7, 12, 11, OAK[3])
    c.row(8, 19, 12, OAK[0])

    # --- artesa: trapecio (mas ancha arriba), tablas horizontales
    for i, y in enumerate(range(3, 11)):
        x0 = 6 + (i * 3) // 8
        x1 = 22 - (i * 2) // 8
        c.row(x0, x1, y, OAK[2])
        c.dot(x0, y, OAK[3])
        c.dot(x1, y, OAK[1])
    c.row(6, 22, 3, OAK[3])                    # canto superior iluminado
    c.row(6, 14, 3, OAK[4])
    c.rect(7, 4, 13, 9, OAK[3])                # tabla izquierda, a la luz
    c.rect(16, 4, 21, 9, OAK[1])               # tabla derecha, en sombra
    for y in (5, 8):                           # juntas entre tablones
        c.row(7, 21, y, OAK[1])
        c.row(7, 13, y, OAK[2])
    c.col(14, 4, 9, OAK[1])                    # junta vertical central
    c.col(15, 4, 9, OAK[2])
    c.row(8, 20, 10, OAK[0])                   # fondo de la artesa en sombra
    c.dot(7, 4, OAK[4])

    # --- mangos (en perfil los dos se solapan: una sola barra). Van en tono
    # claro para despegarse de la tabla derecha, que esta en sombra.
    # Barra de 2 px con pomo al final: en 3 px salia como una cuña maciza y el
    # conjunto se leia como un pico de pato.
    c.line(21, 6, 25, 3, OAK[3])
    c.line(21, 7, 25, 4, OAK[1])
    c.dot(21, 5, OAK[4])
    c.rect(25, 2, 26, 4, OAK[2])               # empuñadura envuelta
    c.row(25, 26, 2, OAK[3])
    c.dot(25, 2, OAK[4])
    c.dot(26, 4, OAK[0])

    # --- carga: monton de tierra asomando por encima del canto
    c.row(7, 21, 2, SOIL[2])
    c.row(7, 13, 2, SOIL[3])
    c.row(12, 18, 1, SOIL[2])
    c.row(12, 14, 1, SOIL[3])
    c.row(19, 21, 2, SOIL[1])
    for x, y in ((9, 2), (13, 1), (16, 2), (19, 2), (17, 1)):
        c.dot(x, y, SOIL[0])                   # terrones
    for x, y in ((8, 2), (11, 2), (12, 1)):
        c.dot(x, y, SOIL[4])

    # --- brote verde a la izquierda (donde pega la luz)
    c.dot(9, 1, GRN_M)
    c.dot(8, 1, GRN_L)
    c.dot(10, 1, GRN_L)
    c.dot(9, 2, GRN_D)

    # --- monedas de oro asomando de la tierra
    for cx, cy in ((15, 2), (18, 2)):
        c.rect(cx, cy, cx + 1, cy, GOLD_M)
        c.dot(cx, cy, GOLD_L)


# ====================================================== 7. FARDO DE HENO ==
@d("decoration_haybale", 24, 20)
def _haybale(c):
    """Fardo de paja dorada atado con dos amarres de cuerda. Textura de briznas
    por hash espacial (no rayado lineal) y silueta despeinada arriba y a los
    lados. Sin una sola veta de madera: aqui todo es paja y soga."""
    x0, x1, y0, y1 = 2, 21, 3, 17
    c.rect(x0, y0, x1, y1, STRAW[2])
    # esquinas romas
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        c.dot(x0 + dx, y0 + dy, NADA)
        c.dot(x1 - dx, y0 + dy, NADA)
        c.dot(x0 + dx, y1 - dy, NADA)
        c.dot(x1 - dx, y1 - dy, NADA)

    # briznas: TRAZOS horizontales cortos colocados por hash espacial. Con motas
    # sueltas de 1 px el fardo se leia como ladrillo moteado, no como paja.
    for y in range(y0, y1 + 1):
        x = x0 + (y * 5 + 3) % 4
        while x <= x1:
            ln = 1 + (x * 7 + y * 11) % 3
            v = (x * 13 + y * 29) % 7
            left = x + ln // 2 < (x0 + x1) // 2
            if v < 2:
                tone = STRAW[4] if left else STRAW[3]
            elif v < 4:
                tone = STRAW[3] if left else STRAW[2]
            elif v < 6:
                tone = STRAW[1]
            else:
                tone = STRAW[0] if not left else STRAW[1]
            c.row(x, min(x + ln, x1), y, tone)
            x += ln + 2 + (x * 3 + y * 5) % 3
    c.row(x0 + 1, x1 - 1, y0, STRAW[3])        # canto superior iluminado
    c.row(x0 + 1, 10, y0, STRAW[4])
    c.row(x0 + 1, x1 - 1, y1, STRAW[0])        # base en sombra
    c.row(x0 + 1, x1 - 1, y1 - 1, STRAW[1])
    c.col(x1, y0 + 1, y1 - 1, STRAW[1])
    c.col(x0, y0 + 1, y1 - 1, STRAW[3])

    # briznas sueltas que rompen la silueta (que no parezca un ladrillo).
    # Se quedan DENTRO de x1..22 / y1: en el borde del lienzo no les cabe el
    # contorno y salen cortadas a cuchillo.
    for x, y in ((4, 2), (5, 2), (9, 2), (13, 2), (18, 2), (19, 2)):
        c.dot(x, y, STRAW[4] if x < 11 else STRAW[2])
    c.dot(3, 1, STRAW[4])
    c.dot(12, 1, STRAW[3])
    c.dot(1, 7, STRAW[3])
    c.dot(1, 13, STRAW[2])
    c.dot(22, 9, STRAW[1])
    c.dot(22, 15, STRAW[1])

    # dos amarres de cuerda trenzada: hilo continuo con el trenzado en diagonal
    for rx in (6, 15):
        for y in range(y0, y1 + 1):
            m = y % 3
            a = (ROPE[4], ROPE[3], ROPE[2])[m]
            b = (ROPE[2], ROPE[4], ROPE[3])[m]
            c.dot(rx, y, a if rx == 6 else ROPE[3])
            c.dot(rx + 1, y, b if rx == 6 else (ROPE[2], ROPE[3], ROPE[1])[m])
        c.col(rx + 2, y0 + 1, y1 - 1, STRAW[1])   # sombra propia de la cuerda
        c.dot(rx, y0, ROPE[4])
        c.dot(rx + 1, y1, ROPE[1])
