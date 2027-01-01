"""El gato del emporio con sombrero: retrato de la marca, 104×104 puntos."""
import numpy as np

from letras import CUENTO, SERIF, texto
from logos import K, L, ORO, borde, contorno, guarda, h, pega

PELO = ["ffb765", "f98f35", "cf6228"]
RAYA = "b9501f"
BLANCO = ["ffffff", "fbeee0", "d9c4cc"]
SOMB = ["9a63e2", "6f3cb8", "4b2590"]
DENTRO = ["3d1f78", "321a64", "271450"]
ROSA = ["ffa9a4", "f07f88", "c9586e"]
N = 104


def gato(cuerpo=True, guino=False):
    s = L(N, N)
    def capa(pinta, borde=True):
        t = L(N, N); pinta(t)
        a = contorno(t.a, K, False, 0) if borde else t.a
        m = a[..., 3] > 0; s.a[m] = a[m]
    ang = np.radians(11); cx, cy = 50, 46
    U = (s.X - cx) * np.cos(ang) + (s.Y - cy) * np.sin(ang); V = -(s.X - cx) * np.sin(ang) + (s.Y - cy) * np.cos(ang)
    ala = (U / 47) ** 2 + (V / 15) ** 2 <= 1
    frente = 3 + 5.5 * (1 - (U / 47) ** 2)               # el canto de delante cae un poco sobre la frente
    # 1 · el ala por dentro, detrás de la cabeza
    capa(lambda t: t.vol(t.b(ala), DENTRO, .2, .8))
    # 2 · capa de mago y cascabel
    if cuerpo:
        def manto(t):
            m = t.b(((t.X - 50) / 31) ** 2 + ((t.Y - 112) / 27) ** 2 <= 1) & t.caja(0, 84, N, N)
            t.vol(m, SOMB, .8, .2, .3, .7)
            t.pon(t.poli((28, 84), (50, 101), (74, 84), (78, 88), (50, 106), (24, 88)) & m, ORO[1])
            t.pon(t.poli((30, 82), (50, 98), (72, 82)) & m, PELO[2])
        capa(manto)
    # 3 · cabeza
    def cabeza(t):
        m = (((t.X - 50) / 27) ** 2 + ((t.Y - 66) / 21) ** 2 <= 1) | (((t.X - 50) / 30) ** 2 + ((t.Y - 72) / 14.5) ** 2 <= 1)
        m = t.b(m); t.vol(m, PELO, .62, .38, .30, .80)
        # mechones de las mejillas
        for p in (((21, 72), (16, 76), (23, 78)), ((79, 72), (84, 76), (77, 78))):
            q = t.poli(*p); t.pon(q, PELO[0] if p[0][0] < 50 else PELO[2])
        # rayas: tres en la frente y dos en cada mejilla
        for x0, x1, y1 in ((49, 51.5, 65), (42.5, 45, 62), (55.5, 58, 62)):
            t.pon(t.poli((x0 - 1.2, 50), (x1 + 1.2, 50), ((x0 + x1) / 2, y1)) & m, RAYA)
        for y in (72, 77):
            t.pon(t.poli((18, y - 1.4), (18, y + 1.4), (28, y + .6)) & m, RAYA)
            t.pon(t.poli((82, y - 1.4), (82, y + 1.4), (72, y + .6)) & m, RAYA)
        hoc = t.elip(44, 77.5, 8.6, 6.8) | t.elip(56, 77.5, 8.6, 6.8) | t.elip(50, 80, 9, 6.6) | t.poli((47, 74), (50, 62), (53, 74))
        t.vol(hoc & m, BLANCO, .5, .5, .55, .86)
    capa(cabeza)
    # 4 · cara
    def cara(t):
        for x in (36, 64):
            if guino and x == 64:
                for i in range(-6, 7):
                    y = 69 - round(3 * (1 - (i / 6) ** 2)); t.a[y:y + 2, x + i] = h(K)
                continue
            t.pon(t.elip(x, 68, 6.8, 7.8), K)
            t.pon(t.elip(x, 68.4, 5.5, 6.3), "3f9f7a"); t.pon(t.elip(x, 70.6, 5, 4), "8be0a4")
            t.pon(t.elip(x, 68, 3.6, 5.6), K)
            t.pon(t.elip(x - 2.4, 65, 2.1, 2.3), "ffffff"); t.pon(t.caja(x + 2, 71, x + 4, 73), "ffffff")
        t.pon(t.poli((46, 73), (54, 73), (50, 77.4)), ROSA[1]); t.pon(t.caja(47, 73, 50, 74), ROSA[0])
        boca = t.poli((45, 80.5), (55, 80.5), (53.6, 85), (50, 87.5), (46.4, 85)); t.pon(borde(boca)[1:-1, 1:-1], K); t.pon(boca, "7a2444")
        t.pon(t.elip(50, 86.5, 3.4, 3) & boca, ROSA[1])
        t.pon(t.caja(49, 77, 51, 79), K)
        for s_ in (-1, 1):
            for i, y in ((1, 79), (2, 80), (3, 80), (4, 80), (5, 79), (6, 78)):
                x = 49 + i if s_ > 0 else 50 - i; t.a[y, x] = h(K)
            for (x0, y0, x1, y1) in ((26, 79, 10, 77), (26, 83, 11, 86)):
                for k in range(17):
                    x = x0 + (x1 - x0) * k / 16; y = y0 + (y1 - y0) * k / 16
                    x = x if s_ < 0 else 99 - x; t.a[round(y), round(x)] = h(K)
    capa(cara, False)
    # 5 · copa: un tubo que se afina y se dobla
    P = [(51, 40, 20.5), (53, 30, 16.5), (57, 20, 12.4), (64, 11.5, 8.4), (73, 7.5, 5.4), (82, 9.5, 3.2), (88, 14, 1.6)]
    copa = np.zeros_like(s.X, bool)
    for (x0, y0, r0), (x1, y1, r1) in zip(P, P[1:]):
        for k in np.linspace(0, 1, 14):
            copa |= (s.X - x0 - (x1 - x0) * k) ** 2 + (s.Y - y0 - (y1 - y0) * k) ** 2 <= (r0 + (r1 - r0) * k) ** 2
    copa &= V < 2
    def parche(t, x, y, r, giro):
        """Remiendo cuadrado, cosido torcido."""
        g = np.radians(giro); a = (t.X - x) * np.cos(g) + (t.Y - y) * np.sin(g); b = -(t.X - x) * np.sin(g) + (t.Y - y) * np.cos(g)
        return t.b(np.maximum(abs(a), abs(b)) <= r)
    def pcopa(t):
        m = t.b(copa)
        # la luz entra por la izquierda de la copa a cada altura
        for y in np.nonzero(m.any(1))[0]:
            xs = np.nonzero(m[y])[0]; f = (xs - xs[0]) / max(1, np.ptp(xs))
            for k, q in enumerate((f < .30, (f >= .30) & (f < .70), f >= .70)): t.a[y, xs[q]] = h(SOMB[k])
        t.pon(t.poli((66, 18), (77, 13), (70, 21)) & m, SOMB[2])
        t.pon(t.luna(50, 22, 6, 2.8, -1.8, 4.9) & m, ORO[1])
        t.pon(parche(t, 66, 27, 2.5, 20) & m, "d98a3c")
        t.pon(parche(t, 71, 9, 1.9, 35) & m, ORO[1])
        t.estrella(60, 19, 2, ORO[0])
        b = t.b(copa & (V > -12.5 + 2.2 * (1 - (U / 22) ** 2)) & (V < 2)); t.pon(b, "2a1c40")
        t.pon(t.b(copa & (V > -12.5 + 2.2 * (1 - (U / 22) ** 2)) & (V < -11.3 + 2.2 * (1 - (U / 22) ** 2))), "4a3568")
    capa(pcopa)
    # 6 · el ala por delante
    def pala(t):
        m = t.b(ala & (V < frente) & ((V > -3.2 + 5.5 * (1 - (U / 22) ** 2).clip(0)) | (abs(U) > 21)))
        t.vol(m, SOMB, 1, 0, .34, .74)
        t.pon(t.b(ala & (V < frente) & (V > frente - 1.5)) & m, SOMB[2])
        for u, r, g in ((-36, 2.1, 30), (6, 2.5, 5), (35, 2.6, 25)):
            x = cx + u * np.cos(ang) - 3.6 * np.sin(ang); y = cy + u * np.sin(ang) + 3.6 * np.cos(ang) + (1.4 if u == 6 else -2.6)
            t.pon(parche(t, x, y, r, g) & m, ORO[1] if u < 20 else "d98a3c")
    capa(pala)
    # hebilla
    def hebilla(t):
        u0, v0 = -7, -4.2; a = abs(U - u0); b = abs(V - v0)
        t.pon(t.b((a < 6) & (b < 5)), ORO[1]); t.pon(t.b((a < 6) & (V - v0 < -3.4) & (b < 5)), ORO[0]); t.pon(t.b((a < 6) & (V - v0 > 3.6) & (b < 5)), ORO[2])
        t.pon(t.b((a < 3.6) & (b < 2.7)), "2a1c40")
    capa(hebilla)
    # 7 · orejas, por las ranuras del ala
    def oreja(x, y, g, alto):
        def f(t):
            q = np.radians(g); a = (t.X - x) * np.cos(q) + (t.Y - y) * np.sin(q); b = (t.X - x) * np.sin(q) - (t.Y - y) * np.cos(q)
            def gota(an, al, d=0): return t.b((b > d) & (b < al) & (abs(a) < an * (1 - (b / al).clip(0, 1) ** 1.7)))
            t.vol(gota(9.5, alto), PELO, 1, 0, .35, .7); t.vol(gota(5.6, alto - 4.5, 1), ROSA, 1, 0, .3, .8)
        return f
    capa(oreja(25, 43.5, -14, 20)); capa(oreja(76, 53.5, 20, 21))
    if cuerpo:
        def casc(t):
            t.vol(t.elip(50, 100, 4.6, 4.2), ORO, .6, .4); t.pon(t.caja(46, 100, 54, 101), ORO[2]); t.pon(t.caja(49, 101, 51, 104), K)
        capa(casc)
    return s.a


def doble(m):
    """Agranda la letra al doble redondeando los escalones (EPX), sin cambiar el tamaño del punto."""
    p = np.pad(m, 1); c = p[1:-1, 1:-1]; A, B, C, D = p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1]
    o = np.zeros((m.shape[0] * 2, m.shape[1] * 2), bool)
    o[::2, ::2] = np.where((C == A) & (C != D) & (A != B), A, c); o[::2, 1::2] = np.where((A == B) & (A != C) & (B != D), B, c)
    o[1::2, ::2] = np.where((D == C) & (D != B) & (C != A), C, c); o[1::2, 1::2] = np.where((B == D) & (B != A) & (D != C), D, c)
    return o


def letra(t, tipo, r, canto="5a3aa8", grosor=3, brillo=True):
    m = doble(texto(t, tipo)[0]); al, w = m.shape; k = 28 if tipo is SERIF else 26
    a = np.zeros((al + grosor, w, 4), np.uint8)
    for g in range(grosor, 0, -1):
        a[g:g + al][m] = h(canto)
    for j in range(al):
        a[j][m[j]] = h(r[0] if j < k * .34 else r[1] if j < k * .74 else r[2])
    return contorno(contorno(a, K, True), K, False)


def lienzo(w, al):
    return np.zeros((al, w, 4), np.uint8)


def composiciones():
    g, my, em = gato(), letra("MYSTIC", SERIF, ORO), letra("EMPORIUM", SERIF, ORO)
    o = {}
    # 1 · asomado: el gato sale de detrás de EMPORIUM
    f = lienzo(em.shape[1] + 18, 132); pega(f, my, f.shape[1] - my.shape[1], 62); pega(f, g[:100], 0, 0); pega(f, em, 18, 95); o["asomado"] = f
    # 2 · medallón: la luna detrás y el cartel delante
    n = em.shape[1] + 24; f = lienzo(n, 172); q = L(n, 172); c = n // 2
    q.vol(q.elip(c, 60, 55), ["fff0b8", "f9d68c", "f0b85e"], .55, .45, .30, .80)
    for x, y, r in ((c - 38, 78, 5), (c + 40, 40, 4), (c + 30, 90, 3), (c - 44, 36, 2.6)):
        q.pon(q.elip(x, y, r), "efc070")
    q.contorno(); pega(f, q.a, 0, 0); pega(f, g[:98], c - 50, 6)
    b = L(n, 172); b.vol(b.caja(2, 98, n - 2, 170), ["4a3a78", "3c2f66", "30254f"], 0, 1, .3, .85); b.pon(b.caja(4, 100, n - 4, 101), "7a669e")
    for x in (6, n - 9):
        for y in (104, 162): b.pon(b.caja(x, y, x + 3, y + 3), ORO[1])
    b.contorno(); pega(f, b.a, 0, 0); pega(f, my, (n - my.shape[1]) // 2, 102); pega(f, em, (n - em.shape[1]) // 2, 135); o["medallon"] = f
    # 3 · redondo: letra de cuento, apilado
    c1, c2 = letra("Mystic", CUENTO, ["fff8e4", "f8e4bc", "e0bf8c"]), letra("Emporium", CUENTO, ["fff8e4", "f8e4bc", "e0bf8c"])
    n = c2.shape[1]; f = lienzo(n, 170); pega(f, g[:100], (n - 100) // 2, 0); pega(f, c1, (n - c1.shape[1]) // 2, 88); pega(f, c2, 0, 124); o["redondo"] = f
    # 4 · solo la cabeza, guiñando
    o["cabeza"] = gato(False, True)[:92]
    return o


def icono():
    n = 112; f = lienzo(n, n); f[:] = h("3c2f74"); q = L(n, n); q.pon(q.elip(56, 58, 46), "f6c26a"); q.pon(q.elip(54, 56, 43.5), "ffdd94"); pega(f, q.a, 0, 0)
    pega(f, gato(), 5, 8); f[1:4] = np.where((f[1:4] == h("3c2f74")).all(-1)[..., None], h("6a55b0"), f[1:4])
    f[:1] = f[-1:] = h("14101b"); f[:, :1] = f[:, -1:] = h("14101b")
    for i in range(5):
        for j in range(5 - i):
            for y, x in ((i, j), (i, n - 1 - j), (n - 1 - i, j), (n - 1 - i, n - 1 - j)): f[y, x] = 0
    return f


if __name__ == "__main__":
    import pathlib
    import sys
    from PIL import Image
    d = pathlib.Path(sys.argv[1]); guarda(gato(), d / "gato.png", 8); guarda(icono(), d / "gato_icono.png", 8)
    UI = pathlib.Path(__file__).resolve().parents[2] / "godot/art/sprites/ui"
    cielo = Image.open(UI / "episodios/tejado.png").convert("RGBA").crop((0, 30, 640, 330))
    for k, a in composiciones().items():
        guarda(a, d / f"gato_{k}.png", 6); print(k, a.shape)
        p = cielo.copy(); im = Image.fromarray(a); im = im if a.shape[0] > 140 else im.resize((im.width * 2, im.height * 2), 0)
        p.alpha_composite(im, ((640 - im.width) // 2, max(4, (270 - im.height) // 2))); p.resize((1280, 600), 0).convert("RGB").save(d / f"gato_{k}_portada.png", optimize=True)
