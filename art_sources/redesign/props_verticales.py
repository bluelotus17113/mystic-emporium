#!/usr/bin/env python3
"""GEOMETRICOS lote 2 — objetos altos y estrechos.

Diez props que el generador antiguo resolvia con un palote de 2-3 pixeles: el
coat_rack era literalmente un monigote rojo y el torch una raya. Con lienzos de
16x32 hay sitio de sobra; lo que faltaba era dibujar.

El reto comun de este lote es la LEGIBILIDAD en poco ancho: a 16 px de ancho un
objeto solo se distingue por su silueta, asi que cada uno tiene un remate
distinto arriba (tulipa, llama, campana, esfera, capitel) y una base distinta
abajo (tripode, disco, zapata, patas).

Convenciones iguales que props_geometricos.py: elevacion frontal, nada en y=0,
final en y=h-4, contenido entre x=1 y x=w-2, luz arriba-izquierda. El contorno
y la sombra de contacto los pone props.build().

decoration_wall_lamp y decoration_wall_clock_pendulum estan en WALL_PROPS: van
colgados, asi que no llevan elipse de apoyo.
"""
from props import d, hx, glass_shine  # noqa: F401

OAK = (hx("3a2415"), hx("563620"), hx("7c5030"), hx("a27044"), hx("c49260"))
XD, DK, MD, LT, XL = OAK
GOLD_D, GOLD_M, GOLD_L, GOLD_XL = hx("855a14"), hx("d27d2c"), hx("f0c060"), hx("f8e0a0")
IRON_D, IRON_M, IRON_L = hx("45444f"), hx("6f6f7a"), hx("9a9aa8")
STONE_D, STONE_M, STONE_L = hx("6b6a77"), hx("9a99a6"), hx("c8c7d2")
CREAM_D, CREAM_M, CREAM_L = hx("b09a78"), hx("e8dcc0"), hx("f4f0e8")
FLAME_D, FLAME_M, FLAME_L = hx("c04a18"), hx("f08828"), hx("ffd070")
INK_D, INK_M = hx("1d2438"), hx("2f3c5c")
GLASS_M, GLASS_L = hx("8fa4c4"), hx("cfe0f2")
SAND_M, SAND_L = hx("e0b060"), hx("f4d898")
RED_D, RED_M = hx("9c3038"), hx("d04648")


def poste(c, x, y0, y1, dark, mid, light):
    """Poste de 3 px de frente: columna clara, nucleo medio y filo oscuro.

    Tres columnas bastan para que se lea cilindro sin insinuar ninguna cara
    lateral, que es lo que prohibe el contrato.
    """
    c.col(x, y0, y1, light)
    c.col(x + 1, y0, y1, mid)
    c.col(x + 2, y0, y1, dark)


def tulipa(c, cx, y0, y1, half_top, half_bot, dark, mid, light):
    """Pantalla troncoconica vista de frente: filas que se ensanchan al bajar."""
    n = y1 - y0
    for i in range(n + 1):
        t = i / max(1, n)
        hw = half_top + (half_bot - half_top) * t
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        c.row(x0, x1, y0 + i, mid)
        c.dot(x0, y0 + i, light)
        c.dot(x1, y0 + i, dark)
    c.row(int(cx - half_top), int(cx + half_top), y0, light)
    c.row(int(cx - half_bot), int(cx + half_bot), y1, dark)


def llama(c, cx, base_y, alto, d_, m_, l_):
    """Llama: tres lagrimas concentricas, la mas clara arriba-izquierda."""
    c.tri(cx, base_y - alto, base_y, alto * 0.42, d_)
    c.tri(cx, base_y - alto + 1, base_y - 1, alto * 0.30, m_)
    c.tri(cx - 0.4, base_y - alto + 2, base_y - 3, alto * 0.18, l_)


# ===========================================================================
@d("decoration_coat_rack", 16, 32)
def _coat_rack(c):
    """Perchero: poste con cuatro brazos en cruz, remate de bola y tripode.

    Antes era un palote rojo de 3 px. Lo que lo hace legible es la silueta en
    forma de arbol: brazos cortos arriba y patas abiertas abajo.
    """
    poste(c, 6, 4, 25, DK, MD, LT)
    c.disc(7.5, 3, 2.4, 2.2, MD)                 # bola de remate
    c.dot(6, 2, XL)
    # brazos: dos pares a distinta altura, con el gancho hacia arriba
    for y, largo in ((7, 4), (11, 3)):
        c.row(6 - largo, 6, y, MD)
        c.row(9, 9 + largo, y, DK)
        c.dot(6 - largo, y - 1, LT)              # ganchos
        c.dot(9 + largo, y - 1, MD)
        c.row(6 - largo, 6, y + 1, XD)
        c.row(9, 9 + largo, y + 1, XD)
    # una prenda colgada del brazo izquierdo, para que se entienda el mueble
    c.rect(2, 9, 5, 16, RED_M)
    c.col(2, 9, 16, RED_D)
    c.row(2, 5, 16, RED_D)
    # tripode
    c.line(7, 25, 3, 28, DK)
    c.line(8, 25, 12, 28, DK)
    c.col(7, 25, 28, MD)
    c.row(2, 5, 28, XD)
    c.row(10, 13, 28, XD)
    c.row(6, 9, 28, XD)


@d("decoration_floor_lamp", 16, 32)
def _floor_lamp(c):
    """Lampara de pie: tulipa de tela, vastago fino y peana en disco.

    La luz encendida se sugiere con el borde inferior de la tulipa mas claro,
    no con un halo: los halos los pone el juego con su propio FX.
    """
    tulipa(c, 7.5, 3, 10, 3.5, 6.0, hx("9a7020"), hx("d8a848"), hx("f2d488"))
    c.row(2, 13, 11, hx("f8e8b0"))               # boca iluminada
    poste(c, 6, 12, 25, IRON_D, IRON_M, IRON_L)
    c.disc(7.5, 26, 5.5, 1.8, IRON_M)            # peana
    c.row(3, 12, 25, IRON_L)
    c.row(3, 12, 27, IRON_D)


@d("decoration_torch", 16, 32)
def _torch(c):
    """Antorcha de pared apoyada en el suelo: mango de madera, aro de hierro y
    llama viva arriba. La llama es el unico trozo blando del lote.
    """
    poste(c, 6, 12, 26, DK, MD, LT)
    c.row(4, 11, 14, IRON_M)                     # aro
    c.row(4, 11, 15, IRON_D)
    c.dot(4, 14, IRON_L)
    # copa
    c.rect(4, 9, 11, 12, IRON_M)
    c.row(4, 11, 9, IRON_L)
    c.row(4, 11, 12, IRON_D)
    llama(c, 7.5, 9, 8, FLAME_D, FLAME_M, FLAME_L)
    c.row(5, 10, 27, XD)                         # zapata


@d("decoration_wall_lamp", 16, 24)
def _wall_lamp(c):
    """Aplique de pared: pletina, brazo curvo y farol de cristal.

    Va en WALL_PROPS: cuelga, no apoya, asi que no lleva elipse de contacto.
    """
    # Pletina estrecha: antes ocupaba 3 px de ancho y con el farol cuadrado al
    # lado el conjunto se leia como un cuadro colgado, no como una lampara.
    c.col(1, 5, 13, IRON_M)
    c.col(2, 5, 13, IRON_D)
    c.dot(1, 5, IRON_L)
    # brazo en L, fino
    c.row(3, 8, 7, IRON_M)
    c.row(3, 8, 8, IRON_D)
    # tulipa acampanada: la silueta troncoconica es lo que dice "lampara"
    tulipa(c, 9.0, 9, 14, 2.0, 5.0, hx("8a6a2a"), hx("c8a048"), hx("f0d080"))
    c.row(4, 14, 15, hx("f8e8b0"))               # boca encendida
    c.row(5, 13, 16, hx("f0d080"))
    # goterones de luz cayendo, para que se entienda que esta encendida
    c.dot(7, 18, hx("f4d070"))
    c.dot(11, 19, hx("f4d070"))


@d("decoration_wall_clock_pendulum", 16, 32)
def _wall_clock_pendulum(c):
    """Reloj de pared con caja de pendulo: esfera arriba, vitrina abajo con la
    lenteja dorada centrada. Colgado (WALL_PROPS).
    """
    # caja
    c.rect(2, 2, 13, 27, MD)
    c.row(2, 13, 2, LT)
    c.col(2, 2, 27, LT)
    c.row(2, 13, 27, XD)
    c.col(13, 2, 27, DK)
    c.row(1, 14, 3, LT)                          # cornisa
    c.row(1, 14, 4, DK)
    # esfera
    c.disc(7.5, 9, 4.6, 4.6, CREAM_M)
    c.ring(7.5, 9, 4.6, 4.6, GOLD_M)
    c.dot(5, 6, CREAM_L)
    c.col(7, 6, 9, INK_M)                        # agujas
    c.row(7, 10, 9, INK_M)
    for dx, dy in ((0, -4), (4, 0), (0, 4), (-4, 0)):
        c.dot(7 + dx, 9 + dy, INK_D)             # indices
    # vitrina del pendulo
    c.rect(4, 15, 11, 25, INK_D)
    c.frame(4, 15, 11, 25, GOLD_D)
    c.col(7, 16, 21, GOLD_D)                     # varilla
    c.disc(7.5, 23, 2.4, 2.4, GOLD_M)            # lenteja
    c.dot(6, 22, GOLD_XL)
    glass_shine(c, 5, 16)


@d("decoration_marble_pedestal", 20, 32)
def _marble_pedestal(c):
    """Pedestal de marmol: basa escalonada, fuste acanalado y capitel.

    Las acanaladuras son columnas alternas claro/oscuro — leen como estrias sin
    necesidad de escorzo.
    """
    # capitel
    c.rect(2, 4, 17, 7, STONE_M)
    c.row(2, 17, 4, STONE_L)
    c.row(1, 18, 5, STONE_L)
    c.row(1, 18, 6, STONE_M)
    c.row(1, 18, 7, STONE_D)
    # fuste acanalado
    c.rect(5, 8, 14, 23, STONE_M)
    for x in range(6, 14, 2):
        c.col(x, 8, 23, STONE_L)
        c.col(x + 1, 8, 23, STONE_D)
    c.col(5, 8, 23, STONE_L)
    c.col(14, 8, 23, STONE_D)
    # basa
    c.rect(3, 24, 16, 26, STONE_M)
    c.row(3, 16, 24, STONE_L)
    c.rect(1, 27, 18, 28, STONE_M)
    c.row(1, 18, 27, STONE_L)
    c.row(1, 18, 28, STONE_D)


@d("decoration_hourglass", 16, 24)
def _hourglass(c):
    """Reloj de arena: dos bulbos simetricos en un bastidor de madera, con la
    arena caida abajo y un hilo cayendo. La simetria arriba-abajo es su marca.
    """
    c.row(2, 13, 3, MD)                          # tapas
    c.row(2, 13, 4, DK)
    c.row(2, 13, 18, MD)
    c.row(2, 13, 19, XD)
    for x in (2, 13):                            # montantes
        c.col(x, 4, 18, MD)
        c.dot(x, 4, LT)
    # vidrio: dos triangulos enfrentados
    c.tri(7.5, 11, 5, 4.6, GLASS_M)
    c.tri(7.5, 11, 17, 4.6, GLASS_M)
    # arena
    c.tri(7.5, 10, 6, 2.2, SAND_M)
    c.row(4, 11, 16, SAND_M)
    c.row(5, 10, 15, SAND_M)
    c.row(4, 11, 17, SAND_L)
    c.col(7, 11, 14, SAND_L)                     # hilo que cae
    glass_shine(c, 4, 6)
    c.dot(5, 15, GLASS_L)


@d("decoration_quill_stand", 20, 24)
def _quill_stand(c):
    """Escribania: tintero de vidrio en su peana con la pluma clavada.

    Se distingue de decoration_inkwell en que aqui la PLUMA es el protagonista
    (larga, con barbas), y el tintero es la base.
    """
    # peana
    c.rect(2, 16, 17, 19, MD)
    c.row(2, 17, 16, LT)
    c.row(2, 17, 19, XD)
    c.col(17, 16, 19, DK)
    # tintero
    c.rect(4, 10, 11, 16, GLASS_M)
    c.rect(5, 12, 10, 15, INK_M)                 # tinta dentro
    c.row(4, 11, 10, IRON_M)                     # cuello
    c.row(4, 11, 9, IRON_L)
    glass_shine(c, 5, 11)
    # pluma: caña en diagonal + barbas escalonadas
    c.line(12, 15, 16, 3, CREAM_L)
    c.line(13, 15, 17, 3, CREAM_M)
    for i in range(6):
        y = 5 + i * 2
        c.row(13 - i // 2, 16 - i, y, CREAM_M)
        c.dot(13 - i // 2, y, CREAM_L)
    c.dot(16, 3, CREAM_L)
    c.dot(12, 15, INK_D)                         # punta mojada


@d("decoration_inkwell", 16, 24)
def _inkwell(c):
    """Tintero de sobremesa: bote de vidrio ancho con tapon de laton y una
    mancha de tinta al lado. Bajo y rechoncho, al reves que quill_stand.
    """
    # El vidrio manda: la tinta solo llena el TERCIO bajo. Antes ocupaba casi
    # todo el bote y el prop se leia como una piedra oscura sin mas.
    c.rect(3, 11, 12, 18, GLASS_M)
    c.rect(3, 11, 12, 14, GLASS_L)               # mitad alta: vidrio vacio
    c.col(3, 11, 18, GLASS_L)
    c.col(12, 11, 18, hx("5b6b8c"))
    c.rect(4, 15, 11, 17, INK_M)                 # lamina de tinta
    c.row(4, 11, 15, INK_D)                      # menisco
    c.row(5, 10, 16, hx("3b4c74"))               # reflejo dentro de la tinta
    c.row(3, 12, 18, INK_D)
    glass_shine(c, 4, 12)
    # cuello y tapon
    c.row(5, 10, 10, IRON_M)
    c.rect(6, 7, 9, 9, GOLD_M)
    c.row(6, 9, 7, GOLD_XL)
    c.row(6, 9, 9, GOLD_D)
    c.dot(7, 5, GOLD_L)
    c.dot(8, 6, GOLD_M)
    # mancha
    c.disc(13, 19, 2.2, 1.0, INK_M)
    c.dot(14, 18, INK_D)


@d("decoration_pocket_watch", 16, 20)
def _pocket_watch(c):
    """Reloj de bolsillo abierto sobre su cadena: caja dorada, esfera crema con
    agujas y la cadena enroscada bajo el.
    """
    c.disc(7.5, 8, 6.2, 6.2, GOLD_M)             # caja
    c.disc(7.5, 8, 5.0, 5.0, CREAM_M)            # esfera
    c.disc(6.5, 6.5, 2.6, 2.4, CREAM_L)          # brillo
    c.ring(7.5, 8, 5.0, 5.0, GOLD_D)
    for dx, dy in ((0, -4), (4, 0), (0, 4), (-4, 0)):
        c.dot(7 + dx, 8 + dy, INK_D)             # indices
    c.col(7, 5, 8, INK_M)                        # aguja larga
    c.row(7, 10, 8, INK_M)                       # aguja corta
    c.dot(7, 8, GOLD_D)
    # corona y anilla
    c.rect(7, 1, 8, 2, GOLD_L)
    c.ring(7.5, 1, 1.6, 1.4, GOLD_M)
    # cadena: eslabones alternos bajo la caja
    for i, x in enumerate(range(2, 14, 2)):
        c.dot(x, 15 + (i % 2), GOLD_M)
        c.dot(x + 1, 15 + (i % 2), GOLD_D)
