"""Los dieciséis peces del estanque (godot/scripts/data/peces.gd), de perfil y mirando a la derecha."""
from iconos import O
from iconos_mas import lote

OJO = ["kw", "kk"]


def pez(m, aleta, /, largo=11., alto=6.4, cola=6.4, lomo=4., vientre=None, dibujo=None, ojo=OJO, oy=1.6, **col):
    """Cuerpo de bola aplastada, cola en dos lóbulos y aletas. `dibujo` va en el costado."""
    o = O(8)
    for k in (-1, 1):                                  # cola
        o.E(-largo - cola * .5, 10 + k * cola * .52, 0, cola * .78, cola * .36, 1.2, aleta, rz=-k * 38)
    o.E(-1, 10 + alto * .8, 0, 5.4, lomo, 1.2, aleta, rz=-16).E(-1, 10 - alto * .85, .6, 3.4, lomo * .7, 1, aleta, rz=24)
    o.E(0, 10, 0, largo, alto, 4.6, m)
    if vientre:
        o.E(.8, 10 - alto * .42, 1.1, largo * .8, alto * .55, 4, vientre)
    o.E(1.4, 9, 4.6, 3, 1.9, .8, aleta, rz=-24)        # aleta del costado
    if dibujo:
        o.D(-3.4, 11, 5, dibujo, **col)
    return o.D(largo * .62, 10 + oy, 5, ojo, k="2b1b35", w="ffffff", **({"y": "ffe07a"} if ojo is not OJO else {}))


def anguila(m, aleta, vientre, n=9):
    o = O(8)
    from math import sin
    for i in range(n * 3):
        u = i / (n * 3 - 1)
        x, y = -14 + 27 * u, 10 + 5.4 * sin(u * 6.6)
        r = 1.1 + 2.9 * min(1, u * 2.2)
        o.E(x, y + r * .9, 0, 2.2, 1.6, .8, aleta).E(x, y, 0, r, r, r, m)
        if i % 4 == 2:
            o.E(x, y, r * .8, .9, .9, .6, vientre)
    return o.E(14, 10 + 5.4 * sin(6.6) + .6, 0, 4.8, 3.8, 3.8, m).D(15, 11 + 5.4 * sin(6.6) + .6, 5, OJO, k="2b1b35", w="ffffff")


def redondo(m, aleta, dibujo, /, **col):
    return pez(m, aleta, 9, 9.2, 5.4, 3.4, None, dibujo, oy=2.4, **col)


lote(
    pez_mojarra=lambda: pez("turquesa", "azul", 9.5, 5.4, 5.6, vientre="crema"),
    pez_carpa=lambda: pez("naranja", "crema", 11.4, 7.4, 7, vientre="crema", dibujo=["o.o.o", ".o.o.", "o.o.."], o="c85a2c"),
    pez_tenca=lambda: pez("tierra", "oscura", 11, 7, 5.4, 3, vientre="madera"),
    pez_perca=lambda: pez("verde", "rojo", 11, 6.2, 6, 5.2, vientre="crema", dibujo=["o.o.o", "o.o.o", "o.o.o", "o.o.o"], o="2f5753"),
    pez_farolito=lambda: pez("negro", "violeta", 9, 7, 5, 3.4, dibujo=[".yy.", "yyyy", ".yy."], y="ffe07a").L((7, 17, 0), (13, 20, 0), .7, "oscura").E(14, 19, 0, 2.3, mat="fuego"),
    pez_luna=lambda: redondo("blanco", "azul", [".bb..", "bb...", "bb...", ".bb.."], b="b3aec6"),
    pez_anguila=lambda: anguila("violeta", "amatista", "paja"),
    pez_alba=lambda: pez("rosa", "paja", 10.4, 5.6, 7.4, 4.6, vientre="blanco"),
    pez_brasa=lambda: pez("rojo", "fuego", 10.4, 6, 7.4, 5, vientre="naranja", dibujo=["y..y.", ".y..y"], y="ffe07a"),
    pez_petalo=lambda: pez("cerezo", "cerezo", 8.4, 6, 8.6, 5.6, vientre="blanco"),
    pez_libelulo=lambda: pez("turquesa", "cristal", 11.6, 4, 5, 2.6).E(-2, 17, 0, 2.2, 6.4, .9, "cristal", rz=24).E(2.6, 17, 0, 2.2, 6, .9, "cristal", rz=-10),
    pez_hojarasca=lambda: pez("paja", "naranja", 10.6, 7.4, 5, 3.4, dibujo=["..n...", "nnnnnn", "..n..."], n="b8662e"),
    pez_carambano=lambda: pez("cristal", "blanco", 12, 4.6, 6.6, 4.8, dibujo=["w..w.", ".w..w"], w="ffffff"),
    pez_abisal=lambda: pez("caldero", "turquesa", 11, 7.6, 5.4, 4.4, dibujo=["t.t.t", ".....", "t.t.t"], t="62bcc4", ojo=["yy", "yk"]),
    pez_estrella=lambda: pez("amatista", "oro", 10.4, 6.2, 8.4, 5, dibujo=["..y..", "yyyyy", ".y.y."], y="fdf0b8"),
    pez_abuelo=lambda: pez("hierro", "oro", 12.6, 8.4, 6.6, 4.4, vientre="crema", dibujo=["g.g.g.g", ".g.g.g.", "g.g.g.g"], g="6b75a0")
        .L((11, 6, 3), (15, 2, 3), .7, "crema").L((9, 5, 3), (11, 0, 3), .7, "crema"),
)
