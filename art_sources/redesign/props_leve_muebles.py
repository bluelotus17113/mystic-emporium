#!/usr/bin/env python3
"""MUEBLES Y ARCONES (lote 🟡 LEVE) — rediseño FRONTAL, fachada plana.

Los 6 originales estaban marcados LEVE porque el escorzo es suave, pero medido
fallaban tres cosas a la vez:

  * ocupacion ridicula del lienzo (dining_table usaba el 16% de 40x24, y
    estante_bajo el 21% de 36x26): a ×2 se leen como una mota en medio del hueco;
  * contorno fuera de contrato (#21181b, #1f1d25, #52333f, #2f354f — cuatro
    colores distintos en seis sprites);
  * luz sin criterio: nightstand -17 y treasure_chest -24 estaban iluminados
    desde la DERECHA, al reves del contrato.

Aqui todo se dibuja como ELEVACION: tableros y tapas son franjas horizontales
vistas de canto, los montantes son columnas, y la altura la comunica SOLO la
sombra de contacto que compone props.build(). Ningun volumen enseña dos caras.

Reglas de encuadre aprendidas de la tanda anterior:
  * nada de contenido en y=0 (el contorno necesita esa fila);
  * el objeto acaba en y = h-4, para que la sombra de build() tenga sitio;
  * el contenido vive entre x=1 y x=w-2, para que el contorno cierre por los
    lados y no se cuele color del mueble en el borde del PNG.

Contorno: lo pone props.build() con outlined(..., #2b1b35). Aqui solo rellenos.
"""
from props import (  # noqa: F401
    d, shadow, C, hx, outlined, wood_fill, stone_fill, glass_shine,
)

# ---------------------------------------------------------------- paleta ---
# Rampa OAK: la MISMA que props_mesas.py (y que desk.png, el frontal aprobado).
# Se repite el literal en vez de importar props_mesas para no acoplar dos
# modulos que editan agentes distintos en paralelo; los valores deben coincidir.
OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))
XD, DK, MD, LT, XL = OAK
HOLLOW = hx("2e1c10")          # fondo de un hueco abierto (NO es el contorno)

GOLD_D, GOLD_M, GOLD_L, GOLD_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
IRON_D, IRON_M, IRON_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
SILVER = hx("d8dce8")
CREAM_D, CREAM_M, CREAM_L = hx("b09a78"), hx("e8dcc0"), hx("f4f0e8")
BLUE_D, BLUE_M, BLUE_L = hx("30346d"), hx("597dce"), hx("8fb0e8")
RED_D, RED_M, RED_L = hx("9c3038"), hx("d04648"), hx("e88a8a")
GRN_D, GRN_M, GRN_L = hx("346524"), hx("6daa2c"), hx("a8d959")
PUR_D, PUR_M, PUR_L = hx("3a2058"), hx("6e3aa0"), hx("9d6dff")
CYAN_D, CYAN_M, CYAN_L = hx("3a7d88"), hx("6dc2ca"), hx("b8ecf0")
TERRA_D, TERRA_M, TERRA_L = hx("753027"), hx("ab5130"), hx("d0764a")
NADA = (0, 0, 0, 0)


# ------------------------------------------------------------ utilidades ---
def grain(c, x0, y0, x1, y1, seed=0, col=DK):
    """Veta: rayitas horizontales cortas repartidas por hash, no lineas rectas."""
    for y in range(y0, y1 + 1):
        if (y * 37 + seed * 101) % 5 > 2:
            continue
        x = x0 + 1 + (y * 7 + seed) % 4
        while x < x1:
            ln = 1 + (x * 13 + y * 7 + seed) % 3
            c.row(x, min(x + ln, x1 - 1), y, col)
            x += ln + 3 + (x * 5 + seed) % 4


def board(c, x0, y0, x1, y1, lit=0.55):
    """Tabla horizontal vista de CANTO: canto superior claro, inferior en sombra.

    El corte claro/oscuro del canto cae sobre la junta entre tablones para que se
    lea como carpinteria y no como un degradado.
    """
    c.rect(x0, y0, x1, y1, MD)
    mid = int(x0 + (x1 - x0) * lit)
    c.row(x0, mid, y0, XL)
    c.row(mid + 1, x1, y0, LT)
    c.col(x1, y0, y1, DK)
    if y1 > y0:
        c.row(x0, x1, y1, DK)


def post(c, x0, y0, x1, y1, lit=True):
    """Montante vertical. El de la izquierda recibe la luz."""
    c.rect(x0, y0, x1, y1, LT if lit else MD)
    c.col(x0, y0, y1, XL if lit else LT)
    c.col(x1, y0, y1, MD if lit else DK)
    c.row(x0, x1, y1, XD)


def leg(c, x0, y0, x1, y1):
    """Pata frontal: columna izquierda clara, derecha en sombra."""
    c.rect(x0, y0, x1, y1, MD)
    c.col(x0, y0, y1, LT)
    c.col(x1, y0, y1, DK)
    c.row(x0, x1, y1, XD)


def hollow(c, x0, y0, x1, y1):
    """Fondo de un hueco abierto: oscuro, con la luz entrando arriba-izquierda."""
    c.rect(x0, y0, x1, y1, HOLLOW)
    c.row(x0, x1, y0, XD)
    c.col(x0, y0, y1, XD)


def drawer(c, x0, y0, x1, y1, pull=True, pw=2):
    """Frente de cajon: cara clara con canto alto iluminado y ranura abajo."""
    c.rect(x0, y0, x1, y1, LT)
    c.row(x0, x1, y0, XL)
    c.col(x0, y0, y1, XL)
    c.col(x1, y0, y1, MD)
    c.row(x0, x1, y1, DK)
    if pull:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        c.row(cx - pw, cx + pw, cy, GOLD_L)
        c.dot(cx - pw, cy, GOLD_XL)
        c.dot(cx + pw, cy, GOLD_D)
        if y1 - y0 >= 4:
            c.row(cx - pw, cx + pw, cy + 1, GOLD_D)


def strap(c, x, y0, y1):
    """Fleje de hierro vertical de 2 px (x, x+1), tono medio.

    Con IRON_L los flejes se comian el arcon: a ×2 se leian como cuatro columnas
    metalicas y el mueble parecia una jaula. Van un escalon por debajo de la
    madera clara, con un solo destello arriba.
    """
    c.col(x, y0, y1, IRON_M)
    c.col(x + 1, y0, y1, IRON_D)
    c.dot(x, y0, IRON_L)


def gold_strap(c, x, y0, y1):
    """Cantonera dorada de 2 px: herraje de cofre rico, no de arcon de labranza."""
    c.col(x, y0, y1, GOLD_M)
    c.col(x + 1, y0, y1, GOLD_D)
    c.dot(x, y0, GOLD_L)


def crate(c, x0, y0, x1, y1):
    """Cajita de duelas verticales con fleje horizontal."""
    c.rect(x0, y0, x1, y1, LT)
    c.row(x0, x1, y0, XL)
    c.row(x0, x1, y1, DK)
    c.col(x1, y0, y1, MD)
    for x in range(x0 + 2, x1, 3):
        c.col(x, y0 + 1, y1 - 1, MD)
    cy = (y0 + y1) // 2
    c.row(x0, x1, cy, DK)
    c.row(x0, x0 + (x1 - x0) // 2, cy, MD)


def sack(c, x0, y0, x1, y1):
    """Saco de tela: cuello atado arriba, panza abajo."""
    c.rect(x0, y0 + 1, x1, y1, CREAM_M)
    c.col(x0, y0 + 2, y1, CREAM_L)
    c.col(x1, y0 + 2, y1, CREAM_D)
    c.row(x0, x1, y1, CREAM_D)
    c.row(x0 + 1, x1 - 1, y0, CREAM_D)      # cuello atado
    c.dot(x0 + 1, y0, CREAM_M)
    c.row(x0 + 1, x1 - 1, y0 + 1, CREAM_L)
    c.dot(x0 + 1, y0 + 2, CREAM_L)


def jar(c, x0, y0, x1, y1, tone):
    """Tarro frontal: tapa de corcho + cuerpo de color."""
    base, light, dark = tone
    c.row(x0, x1, y0, LT)                   # corcho
    c.dot(x0, y0, XL)
    c.rect(x0, y0 + 1, x1, y1, base)
    c.col(x0, y0 + 1, y1, light)
    c.col(x1, y0 + 1, y1, dark)
    c.row(x0, x1, y1, dark)
    c.dot(x0 + 1, y0 + 2, light)            # brillito


def pot(c, x0, y0, x1, y1):
    """Maceta de barro: labio ancho arriba y cuerpo que se estrecha."""
    c.rect(x0, y0, x1, y0 + 1, TERRA_M)     # labio
    c.row(x0, x0 + (x1 - x0) // 2, y0, TERRA_L)
    c.rect(x0 + 1, y0 + 2, x1 - 1, y1, TERRA_M)
    c.col(x0 + 1, y0 + 2, y1, TERRA_L)
    c.col(x1 - 1, y0 + 2, y1, TERRA_D)
    c.row(x0 + 1, x1 - 1, y1, TERRA_D)


# ============================================================== 40 x 24 =====
@d("decoration_dining_table", 40, 24)
def _dining_table(c):
    """Mesa de COMEDOR: tablon largo de roble con dos sillas asomando detras y el
    servicio puesto (candelabro bajo, plato con fruta, taza).

    Identidad frente a las otras mesas ya rediseñadas: wood_table (32) y
    mesa_cuadrada (30) van desnudas, y mesa_banquete (48) va vestida con mantel
    crema y galon dorado. Aqui NO hay mantel — lo que dice "comedor" son las dos
    sillas, que en elevacion frontal solo asoman por encima del tablero (su
    asiento queda tapado por la mesa, que es exactamente lo que se veria de
    frente).
    """
    # --- sillas detras: respaldo de ESCALERA (copete + hueco + travesaño), el
    # mismo lenguaje que el prop decoration_dining_chair, para que a ×2 la mesa y
    # las sillas sueltas de la sala parezcan del mismo juego de comedor. En
    # macizo oscuro se leian como dos cajas encima de la mesa.
    for bx, rail in ((7, LT), (24, MD)):
        c.rect(bx, 1, bx + 8, 6, XD)        # hueco del respaldo
        c.row(bx + 1, bx + 7, 1, rail)      # copete de esquinas romas
        c.row(bx, bx + 8, 2, rail)
        c.col(bx, 3, 6, rail)               # largueros
        c.col(bx + 8, 3, 6, DK if rail is LT else XD)
        c.row(bx, bx + 8, 5, rail)          # travesaño bajo
        c.row(bx + 5, bx + 8, 5, DK if rail is LT else XD)
        c.dot(bx, 2, XL if rail is LT else LT)
    # --- patas y travesaño
    leg(c, 3, 11, 7, 20)
    leg(c, 32, 11, 36, 20)
    c.row(2, 8, 20, DK)                     # zapatas
    c.row(31, 37, 20, DK)
    c.dot(2, 20, LT)
    c.dot(31, 20, LT)
    board(c, 7, 16, 32, 17)                 # travesaño largo
    # --- faldon y tablero (franja fina, nunca elipse)
    board(c, 5, 9, 34, 10, lit=0.5)
    c.row(6, 33, 10, XD)                    # sombra propia bajo el faldon
    board(c, 1, 6, 38, 8, lit=0.6)
    grain(c, 1, 7, 38, 8, seed=3)
    c.row(1, 23, 6, XL)                     # canto iluminado arriba-izquierda
    c.dot(4, 9, XL)                         # clavijas de ensamble
    c.dot(35, 9, DK)
    # --- candelabro bajo (izquierda: lo mas claro va al lado de la luz)
    c.row(2, 6, 5, GOLD_M)
    c.row(2, 4, 5, GOLD_L)
    c.col(4, 3, 4, GOLD_M)
    c.rect(3, 2, 4, 4, CREAM_M)             # vela
    c.col(3, 2, 4, CREAM_L)
    c.dot(4, 1, GOLD_L)                     # llama: se queda en y=1
    c.dot(3, 1, GOLD_XL)
    # --- plato con fruta (centro, entre las dos sillas)
    c.row(16, 23, 5, CREAM_D)
    c.row(16, 20, 5, CREAM_M)
    c.row(17, 22, 4, CREAM_L)
    c.row(18, 21, 3, RED_M)                 # manzana
    c.row(18, 21, 2, RED_M)
    c.dot(18, 2, RED_L)
    c.dot(21, 3, RED_D)
    c.dot(20, 1, GRN_M)                     # hojita
    c.dot(19, 1, GRN_L)
    # --- taza y platillo (derecha)
    c.row(33, 37, 5, CREAM_D)
    c.rect(34, 3, 36, 4, CREAM_M)
    c.col(34, 3, 4, CREAM_L)
    c.row(34, 36, 3, CYAN_M)                # filo cyan
    c.dot(37, 4, CREAM_D)                   # asita


# ============================================================== 36 x 26 =====
@d("decoration_estante_bajo", 36, 26)
def _estante_bajo(c):
    """Mueble bajo de almacenaje: cuatro huecos abiertos con genero dentro
    (cesta, tarros, cajon de embalaje, saco, macetas) y tapa corrida encima.

    No lleva libros a proposito: el que va lleno de libros es decoration_shelf,
    y a ×2 se confundirian.
    """
    # --- cosas encima de la tapa
    sack(c, 3, 1, 8, 4)                     # saco de harina (claro, a la luz)
    crate(c, 11, 2, 16, 4)
    pot(c, 26, 2, 30, 4)                    # maceta con brote
    c.dot(28, 1, GRN_M)
    c.dot(27, 1, GRN_L)
    c.dot(29, 1, GRN_D)
    # --- tapa corrida
    board(c, 1, 5, 34, 7, lit=0.6)
    grain(c, 1, 6, 34, 7, seed=1)
    # --- carcasa
    c.rect(2, 8, 33, 20, MD)
    post(c, 2, 8, 4, 20)                    # costado izquierdo
    post(c, 31, 8, 33, 20, lit=False)       # costado derecho
    post(c, 17, 8, 19, 20, lit=False)       # montante central
    hollow(c, 5, 8, 16, 12)                 # hueco superior izquierdo
    hollow(c, 20, 8, 30, 12)
    board(c, 5, 13, 30, 14, lit=0.45)       # balda intermedia
    hollow(c, 5, 15, 16, 20)                # hueco inferior izquierdo
    hollow(c, 20, 15, 30, 20)
    # --- genero: hueco superior izquierdo (cesta de mimbre)
    c.rect(6, 9, 11, 12, LT)
    c.row(6, 11, 9, XL)
    for x in range(7, 11, 2):
        c.col(x, 10, 12, MD)
    c.row(6, 11, 12, DK)
    jar(c, 13, 9, 15, 12, (CYAN_M, CYAN_L, CYAN_D))
    # --- hueco superior derecho (tarros)
    jar(c, 21, 9, 23, 12, (GRN_M, GRN_L, GRN_D))
    jar(c, 25, 9, 27, 12, (RED_M, RED_L, RED_D))
    c.rect(28, 10, 30, 12, PUR_M)           # cajita de tinte
    c.col(28, 10, 12, PUR_L)
    c.row(28, 30, 12, PUR_D)
    # --- hueco inferior izquierdo (cajon + saco)
    crate(c, 6, 15, 11, 20)
    sack(c, 12, 16, 16, 20)
    # --- hueco inferior derecho (macetas + rollo de tela)
    pot(c, 20, 16, 24, 20)
    c.rect(26, 17, 30, 20, BLUE_M)          # rollo de tela doblada
    c.row(26, 30, 17, BLUE_L)
    c.row(26, 30, 19, BLUE_D)
    c.row(26, 30, 20, BLUE_D)
    c.dot(26, 18, BLUE_L)
    # --- zocalo y pies
    board(c, 2, 21, 33, 21, lit=0.5)
    c.rect(2, 22, 7, 22, DK)
    c.rect(28, 22, 33, 22, DK)
    c.dot(2, 22, MD)
    c.dot(28, 22, MD)


# ============================================================== 24 x 24 =====
@d("decoration_dresser", 24, 24)
def _dresser(c):
    """Comoda con espejo: tres cajones de tirador dorado, espejo redondo encima
    y un frasco de tocador. El original ya aprovechaba el lienzo (73%), asi que
    aqui se conserva la densidad y se corrigen contorno, luz y el remate plano.
    """
    # --- espejo redondo (el elemento mas claro, a la izquierda = lado de la luz)
    c.disc(8.5, 4.5, 3, 3, GOLD_M)
    c.disc(8.5, 4.5, 2, 2, SILVER)
    c.row(7, 9, 1, GOLD_L)                  # brillo del marco arriba-izquierda
    c.dot(6, 2, GOLD_L)
    c.dot(11, 6, GOLD_D)
    c.dot(9, 7, GOLD_D)
    c.dot(7, 3, CREAM_L)                    # destello diagonal del cristal
    c.dot(8, 4, CREAM_L)
    c.dot(9, 5, CYAN_L)
    # --- frasco de tocador
    c.row(16, 18, 1, LT)                    # corcho
    c.dot(16, 1, XL)
    c.dot(17, 2, PUR_L)                     # cuello
    c.rect(15, 3, 19, 7, PUR_M)
    c.col(15, 3, 7, PUR_L)
    c.col(19, 3, 7, PUR_D)
    c.row(15, 19, 7, PUR_D)
    c.dot(16, 4, CREAM_L)
    # --- tapa
    board(c, 1, 8, 22, 9, lit=0.6)
    grain(c, 1, 9, 22, 9, seed=4)
    # --- cuerpo con tres cajones
    c.rect(1, 10, 22, 18, MD)
    post(c, 1, 10, 2, 18)
    post(c, 21, 10, 22, 18, lit=False)
    drawer(c, 3, 10, 20, 12)
    drawer(c, 3, 13, 20, 15)
    drawer(c, 3, 16, 20, 18)
    # --- zocalo
    board(c, 1, 19, 22, 19, lit=0.5)
    c.row(1, 22, 20, XD)
    c.dot(1, 20, DK)


# ============================================================== 20 x 24 =====
@d("decoration_nightstand", 20, 24)
def _nightstand(c):
    """Mesita de noche: un cajon arriba, puertita abajo y la velita encendida.

    El original iba iluminado desde la DERECHA (-17). Aqui la vela, que es el
    foco claro del sprite, va a la izquierda, y el costado derecho queda en
    sombra propia.
    """
    # --- velita encendida (izquierda)
    c.row(2, 6, 6, GOLD_M)                  # palmatoria
    c.row(2, 4, 6, GOLD_L)
    c.dot(6, 6, GOLD_D)
    c.rect(3, 3, 5, 5, CREAM_M)             # cabo de vela
    c.col(3, 3, 5, CREAM_L)
    c.col(5, 3, 5, CREAM_D)
    c.dot(4, 2, GOLD_L)                     # llama (arranca en y=1, no en y=0)
    c.dot(4, 1, GOLD_XL)
    c.dot(3, 2, GOLD_M)
    # --- libro apoyado (derecha)
    c.rect(11, 4, 17, 6, RED_M)
    c.row(11, 17, 4, RED_L)
    c.row(11, 17, 6, RED_D)
    c.col(17, 4, 6, RED_D)
    c.row(12, 16, 5, CREAM_M)               # canto de las hojas
    c.dot(16, 5, CREAM_D)
    # --- tapa
    board(c, 1, 7, 18, 8, lit=0.6)
    grain(c, 1, 8, 18, 8, seed=6)
    # --- cuerpo: cajon arriba, puerta abajo
    c.rect(2, 9, 17, 17, MD)
    post(c, 2, 9, 3, 17)
    post(c, 16, 9, 17, 17, lit=False)
    drawer(c, 4, 9, 15, 12)
    c.rect(4, 13, 15, 17, LT)               # hoja de la puerta
    c.frame(4, 13, 15, 17, MD)
    c.row(4, 15, 13, XL)
    c.frame(6, 14, 13, 16, DK)              # plafon rehundido
    c.row(7, 12, 15, LT)
    c.dot(14, 15, GOLD_L)                   # pomo
    c.dot(14, 16, GOLD_D)
    # --- patas
    leg(c, 2, 18, 4, 20)
    leg(c, 15, 18, 17, 20)


# ============================================================== 28 x 24 =====
@d("decoration_treasure_chest", 28, 24)
def _treasure_chest(c):
    """Cofre del tesoro ABIERTO: tapa arqueada levantada, oro y gemas rebosando
    por el filo, herrajes dorados y bocallave.

    Era el sprite peor iluminado del lote (-24, foco a la derecha). Ahora el
    monton de oro y el brillo de los herrajes cargan a la izquierda.
    """
    # --- tapa levantada: cupula maciza vista de FRENTE (ancha abajo, no en fuga)
    c.row(9, 18, 1, MD)
    c.row(6, 21, 2, MD)
    c.row(4, 23, 3, MD)
    c.rect(2, 4, 25, 6, MD)
    grain(c, 3, 4, 24, 5, seed=8)
    c.row(9, 15, 1, LT)                     # remate iluminado arriba-izquierda
    c.row(6, 14, 2, LT)
    c.row(4, 12, 3, LT)
    c.dot(9, 1, XL)
    c.dot(10, 1, XL)
    c.dot(6, 2, XL)
    c.dot(18, 1, DK)                        # canto derecho en sombra propia
    c.dot(21, 2, DK)
    c.dot(23, 3, DK)
    c.col(25, 4, 6, XD)
    gold_strap(c, 3, 4, 6)                  # cantoneras de la tapa
    gold_strap(c, 22, 4, 6)
    c.row(2, 25, 6, GOLD_M)                 # galon dorado del filo de la tapa
    c.row(2, 13, 6, GOLD_L)
    c.dot(25, 6, GOLD_D)
    # --- botin rebosando: monton alto en el centro, hueco oscuro a los lados
    c.rect(3, 8, 24, 9, GOLD_M)
    c.row(8, 19, 7, GOLD_M)
    c.row(8, 14, 7, GOLD_L)
    c.row(3, 15, 8, GOLD_L)
    c.row(3, 24, 9, GOLD_D)
    c.dot(3, 8, GOLD_M)
    c.dot(24, 8, GOLD_D)
    for x in (5, 11, 17, 22):               # cantos de moneda apilados
        c.dot(x, 8, GOLD_XL)
        c.dot(x + 1, 9, GOLD_M)
    c.dot(9, 7, GOLD_XL)
    c.rect(12, 7, 13, 8, PUR_M)             # gema violeta
    c.dot(12, 7, PUR_L)
    c.dot(13, 8, PUR_D)
    c.rect(16, 7, 17, 8, CYAN_M)            # gema cyan
    c.dot(16, 7, CYAN_L)
    c.rect(6, 8, 7, 9, RED_M)               # gema roja
    c.dot(6, 8, RED_L)
    # --- cuerpo del cofre
    c.rect(2, 10, 25, 18, MD)
    c.row(2, 25, 10, LT)                    # filo del arca
    c.row(2, 13, 10, XL)
    grain(c, 2, 12, 25, 17, seed=2)
    c.col(9, 11, 17, DK)                    # juntas de duela
    c.col(18, 11, 17, DK)
    c.col(25, 10, 18, XD)
    c.row(2, 25, 18, XD)
    gold_strap(c, 3, 10, 18)                # cantoneras: solo en los extremos,
    gold_strap(c, 22, 10, 18)               # en el centro parecian columnas
    c.row(2, 25, 17, GOLD_D)                # zuncho inferior
    c.row(2, 12, 17, GOLD_M)
    # --- bocallave: la placa va MACIZA. Dibujada como marco se leia como una
    # ventanita con madera dentro.
    c.rect(11, 12, 16, 16, GOLD_L)          # GOLD_M se perdia contra la madera
    c.row(11, 16, 12, GOLD_XL)
    c.col(11, 12, 16, GOLD_XL)
    c.col(16, 12, 16, GOLD_M)
    c.row(11, 16, 16, GOLD_D)
    c.rect(13, 13, 14, 14, XD)              # ojo de la cerradura
    c.dot(13, 15, XD)
    c.dot(14, 13, IRON_D)
    # --- moneda que se escapa por el filo izquierdo
    c.dot(6, 11, GOLD_L)
    c.dot(7, 11, GOLD_XL)
    c.dot(6, 12, GOLD_D)
    # --- pies
    c.rect(2, 19, 6, 20, DK)
    c.rect(21, 19, 25, 20, DK)
    c.row(2, 6, 19, MD)
    c.row(21, 25, 19, MD)
    c.dot(2, 19, LT)
    c.dot(21, 19, LT)


# ============================================================== 28 x 20 =====
@d("decoration_blanket_chest", 28, 20)
def _blanket_chest(c):
    """Baul de mantas: arcon CERRADO de tapa plana, sobrio, con una manta azul
    doblada encima y flejes de hierro.

    Se lee distinto del cofre del tesoro a ×2 por tres cosas: tapa plana en vez
    de arco, herrajes de HIERRO en vez de oro, y textil azul en vez de botin.
    """
    # --- tapa plana
    board(c, 2, 5, 25, 7, lit=0.55)
    grain(c, 2, 6, 25, 7, seed=5)
    c.row(2, 25, 7, DK)
    # --- cuerpo
    c.rect(2, 8, 25, 14, MD)
    c.row(2, 25, 8, LT)
    c.row(2, 13, 8, XL)
    grain(c, 2, 10, 25, 13, seed=9)
    c.col(10, 8, 14, DK)                    # juntas de duela
    c.col(17, 8, 14, DK)
    c.col(25, 8, 14, XD)
    c.row(2, 25, 14, XD)
    # --- flejes de hierro (tapa + cuerpo, continuos)
    strap(c, 4, 5, 14)
    strap(c, 22, 5, 14)
    # --- cierre de hierro en el centro
    c.rect(12, 6, 15, 10, IRON_M)
    c.row(12, 15, 6, IRON_L)
    c.col(12, 6, 10, IRON_L)
    c.col(15, 6, 10, IRON_D)
    c.row(12, 15, 10, IRON_D)
    c.row(13, 14, 8, IRON_D)                # ranura del cerrojo
    c.dot(13, 7, SILVER)
    # --- manta doblada encima (se dibuja LA ULTIMA: cuelga sobre la tapa).
    # Los dobleces van en piramide (el de abajo mas ancho); en rectangulo se leia
    # como un libro azul apoyado.
    c.row(9, 18, 1, BLUE_M)                 # doblez de arriba
    c.row(9, 15, 1, BLUE_L)                 # a la luz
    c.row(8, 19, 2, BLUE_M)
    c.row(8, 14, 2, BLUE_L)
    c.row(7, 20, 3, BLUE_M)                 # ranura entre dobleces
    c.row(14, 20, 3, BLUE_D)
    c.row(6, 21, 4, BLUE_D)                 # doblez de abajo, el mas ancho
    c.row(6, 12, 4, BLUE_M)
    c.dot(6, 4, BLUE_L)                     # canto plegado (no cosido)
    c.dot(7, 3, BLUE_L)
    c.row(10, 15, 2, CREAM_M)               # franja crema tejida
    c.dot(16, 2, CREAM_D)
    c.dot(11, 1, CREAM_L)
    c.dot(12, 1, CREAM_L)
    # punta de la manta cayendo por delante de la tapa: es lo que la separa de
    # un libro azul (un libro no se pliega sobre el canto del mueble)
    c.rect(18, 5, 21, 7, BLUE_M)
    c.col(18, 5, 7, BLUE_L)
    c.col(21, 5, 7, BLUE_D)
    c.row(19, 21, 7, BLUE_D)
    c.dot(21, 7, NADA)
    c.dot(19, 8, BLUE_D)
    c.dot(20, 8, BLUE_D)
    # --- pies
    c.rect(2, 15, 6, 16, DK)
    c.rect(21, 15, 25, 16, DK)
    c.row(2, 6, 15, MD)
    c.row(21, 25, 15, MD)
    c.dot(2, 15, LT)
    c.dot(21, 15, LT)
