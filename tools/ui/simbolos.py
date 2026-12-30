#!/usr/bin/env python3
"""Los emojis del juego, dibujados con los glifos de la interfaz: una fuente en color
que hace de reserva de las otras dos. El texto de los .gd sigue llevando el emoji.

    python3 tools/ui/simbolos.py     (o generar.py, que la llama)
"""
import pathlib
import re

from generar import COL, GLIFOS, K, RAIZ, glifo

DIBUJOS = {
    "✨✦✧✶✥⛧❦❧": "....G.....|....G.....|...GYG....|.GGYWYGG..|...GYG....|....G...A.|....G..AWA|........A.|.A........|..........",
    "✓✔✅👍": "..........|........VV|.......VVV|......VVV.|VV...VVV..|VVV.VVV...|.VVVVV....|..VVV.....|...v......|..........",
    "✕✖✗✘🚫": "..........|.RR....RR.|.RRR..RRR.|..RRRRRR..|...RRRR...|...RRRR...|..RRRRRR..|.RRR..RRR.|.rr....rr.|..........",
    "😊🙂😀😄😌☺😺😸🤩😆": "...GGGG...|.GGYYYYGG.|.GYYYYYYG.|GYYKYYKYYG|GYYKYYKYYG|GYYYYYYYYG|GYKYYYYKYG|.GYKKKKYG.|.GGYYYYGG.|...gggg...",
    "😐😑🧐🤔": "...GGGG...|.GGYYYYGG.|.GYYYYYYG.|GYYKYYKYYG|GYYKYYKYYG|GYYYYYYYYG|GYYYYYYYYG|.GYKKKKYG.|.GGYYYYGG.|...gggg...",
    "😔😒": "...bbbb...|.bbBBBBbb.|.bBBBBBBb.|bBBKBBKBBb|bBBKBBKBBb|bBBBBBBBBb|bBBKKKKBBb|.bKBBBBKb.|.bbBBBBbb.|...bbbb...",
    "😮": "...GGGG...|.GGYYYYGG.|.GYYYYYYG.|GYYKYYKYYG|GYYKYYKYYG|GYYYYYYYYG|GYYYKKYYYG|.GYYKKYYG.|.GGYYYYGG.|...gggg...",
    "😤😠": "...rrrr...|.rrRRRRrr.|.rRRRRRRr.|rRKRRRRKRr|rRRKRRKRRr|rRRRRRRRRr|rRRKKKKRRr|.rKRRRRKr.|.rrRRRRrr.|...rrrr...",
    "💢": "...R..R...|...R..R...|...R..R...|RRRR..RRRR|..........|..........|RRRR..RRRR|...r..r...|...r..r...|...r..r...",
    "😴💤": "AAAAAA....|....A.....|...A......|..A.......|AAAAAA....|......WWWW|........W.|.......W..|......WWWW|..........",
    "😽🐱": ".O......O.|.OO....OO.|.OOOOOOOO.|OOOOOOOOOO|OOKOOOOKOO|OOKOOOOKOO|OOOOPPOOOO|.OCCCCCCO.|..OOOOOO..|..........",
    "🐾": "...M..M...|..MM..MM..|M.MM..MM.M|MM......MM|MM.MMMM.MM|..MMMMMM..|.MMMMMMMM.|.MMMMMMMM.|..MM..MM..|..........",
    "🐟": "..........|...BBBB..b|..BBBBBBbb|.BKBBBBBb.|BBBBBBBBb.|.BBBWWBBb.|..BBBBBBbb|...bbbb..b|..........|..........",
    "🦋": "..........|.AA....AA.|AAAA..AAAA|APAAKKAAPA|AAAAKKAAAA|.AAAKKAAA.|..AAKKAA..|.APAKKAPA.|.AA....AA.|..........",
    "🧶": "...PPPP...|.PPpPPpPP.|.PpPPpPPP.|PpPPpPPpPP|PPPpPPpPPP|PPpPPpPPpP|.PPPpPPpP.|.PPpPPpPP.|...pppp.pp|.........p",
    "♪♫🎵": "....WWWWWW|....WWWWWW|....W....W|....W....W|....W....W|....W....W|.WWW..WWW.|WWWW.WWWW.|WWWW.WWWW.|.ww...ww..",
    "💬🗨💭": "..WWWWWW..|.WWWWWWWW.|WWWWWWWWWW|WWKWWKWWKW|WWWWWWWWWW|.WWWWWWWW.|..WWWWWW..|..WWW.....|.WW.......|..........",
    "👋✋👏🤝💪": "...C.C....|.C.C.C.C..|.C.C.C.C..|.C.C.C.C..|.CCCCCCC.C|.CCCCCCCCC|.CCCCCCCC.|.CCCCCCC..|..CCCCC...|..ccccc...",
    "🔮🟣": "...aaaa...|..aAAAAa..|.aAWWAAAa.|.aAWAAAAa.|.aAAAAPAa.|.aAAAPAAa.|..aAAAAa..|...aaaa...|..gGGGGg..|.gggggggg.",
    "🟢": "..........|...VVVV...|..VVVVVV..|.VVWVVVVV.|.VVVVVVVV.|.VVVVVVVV.|.VVVVVVVv.|..VVVVvv..|...vvvv...|..........",
    "🟡": "..........|...GGGG...|..GGGGGG..|.GGYGGGGG.|.GGGGGGGG.|.GGGGGGGG.|.GGGGGGGg.|..GGGGgg..|...gggg...|..........",
    "🟪◆▪": "..........|.AAAAAAAA.|.AWWAAAAA.|.AWAAAAAA.|.AAAAAAAA.|.AAAAAAAA.|.AAAAAAAa.|.AAAAAAaa.|.aaaaaaaa.|..........",
    "💎🧂": "..........|..BBBBBB..|.BWBBBBbB.|BWBBBBBBbB|bbbbbbbbbb|.BWBBBBb..|..BWBBb...|...BBb....|....b.....|..........",
    "⛏": "..SSSSS...|.SSSSSSSS.|....MM.SSS|...MM...SS|..MM.....S|.MM.......|MM........|M.........|..........|..........",
    "🪵": "..........|.......MMM|...MMMMMMM|.MMMMMMMMM|CCMMMMMMmm|CcCMMMmmm.|CcCMmmm...|CCCm......|.C........|..........",
    "🪓": "...MM.SSS.|...MMSSSSS|...MMSSSSS|...MMSSSSS|...MM.SSs.|...MM.....|...MM.....|...MM.....|...MM.....|...mm.....",
    "🛎": "....GG....|...GGGG...|..GYGGGG..|..GYGGGG..|.GGYGGGGG.|.GGGGGGGG.|.GGGGGGGg.|GGGGGGGGgg|....gg....|....gg....",
    "🏆🏅": "..GGGGGG..|GGGYGGGGGG|G.GYGGGG.G|G.GYGGGG.G|.GGYGGGGG.|...GGGG...|....GG....|....GG....|...gggg...|..gggggg..",
    "👑": "..........|G...GG...G|G...GG...G|GG.GGGG.GG|GGGGYYGGGG|GGRGGGGBGG|GGGGGGGGGG|GGGGGGGGGG|gggggggggg|..........",
    "🎉🎁": "..RR..RR..|..RYRRYR..|....RR....|AAAAYYAAAA|AAAAYYAAAA|.AAAYYAAA.|.YYYYYYYY.|.AAAYYAAA.|.aaaYYaaa.|..........",
    "🎀": "..........|PP......PP|PPPP..PPPP|PPPPppPPPP|PPPPppPPPP|PPPPppPPPP|PPPPPPPPPP|PP.PP.PP.P|..PP...PP.|..........",
    "🍅": "....vv....|..vVVVVv..|.RRRVVRRR.|RRWRRRRRRR|RRWRRRRRRR|RRRRRRRRRR|RRRRRRRRRr|.RRRRRRrr.|..rrrrrr..|..........",
    "🍉": "..........|VVVVVVVVVV|vRRRRRRRRv|vRRKRRKRRv|.vRRRRRRv.|.vRRKRRRv.|..vRRRRv..|...vvvv...|..........|..........",
    "🌀": "...AAAAA..|.AAA...AA.|AA..aaa..A|A..a...a.A|A.a.AA.a.A|A.a.A..a.A|A..a..a..A|AA..aa..AA|.AA....AA.|..AAAAAA..",
    "⚠❗": "....GG....|....GG....|...GGGG...|...GKKG...|..GGKKGG..|..GGKKGG..|.GGGGGGGG.|.GGGKKGGG.|GGGGGGGGGG|gggggggggg",
    "💀🌑": "..WWWWWW..|.WWWWWWWW.|WWWWWWWWWW|WKKWWWWKKW|WKKWWWWKKW|WWWWKKWWWW|.WWWWWWWW.|..WKWWKW..|..WKWWKW..|..wwwwww..",
    "🌋": "..R....O..|....RR....|...RRRR...|..mRORRm..|..mmRRmm..|.mmmROmmm.|.mmmmRmmm.|mmmmmmmmmm|mmmmmmmmmm|..........",
    "☄": "........OO|......OOO.|....OOGO..|...OGGO...|..OGYO....|.RGYYG....|.RGYGO....|.RRGO.....|..RR......|..........",
    "🍯": "..MMMMMM..|...CCCC...|..GGGGGG..|.GYGGGGGG.|.GYCCCCGG.|.GGCCCCGG.|.GGGGGGGg.|..GGGGgg..|...gggg...|..........",
    "🌊💧": "....BB....|....BB....|...BBBB...|..BBBBBB..|.BBBBBBBB.|.BWBBBBBB.|.BWBBBBBb.|.BWWBBBBb.|..BBBBbb..|...bbbb...",
    "🌧": "...WWWW...|.WWWWWWWW.|WWWWWWWWWW|WWWWWWWWWW|.wwwwwwww.|..........|.B..B..B..|.B..B..B..|..b..b..b.|..b..b..b.",
    "🌬": "....WWW...|...W...W..|......WW..|WWWWWWW...|..........|WWWWWWWWW.|.........W|.wwwww..W.|.....w....|...ww.....",
    "🔥♨": "....R.....|...RR..R..|...RRR.RR.|..RROR.RR.|.RROORRRR.|.ROOGOORR.|.ROGYGOOR.|.ROGYYGOR.|..ROYYOR..|...rrrr...",
    "⚡": ".....GGG..|....GGG...|...GGG....|..GGGGGG..|.....GGG..|....GG....|...GG.....|..GG......|..g.......|..........",
    "💥": "O...OO...O|.OO.OO.OO.|..OGGGGO..|.OGYYYYGO.|OOGYWWYGOO|OOGYWWYGOO|.OGYYYYGO.|..OGGGGO..|.OO.OO.OO.|O...OO...O",
    "☕🍵": "..W..W....|...W..W...|..W..W....|..........|CCCCCCCC..|CMMMMMMCCC|CCCCCCCC.C|CCCCCCCCCC|.CCCCCCc..|..cccccc..",
    "🌿🌱🍀": "........VV|..VV..VVVV|.VVVV.VVV.|.VVVV.VV..|..VVVvv...|....vv....|....vv....|....vv....|...vv.....|..........",
    "🍂🍃": ".......OO.|....OOOOO.|...OOOOoO.|..OOOOoOO.|.OOOOoOOO.|.OOOoOOO..|.OOoOOO...|..oOO.....|.o........|o.........",
    "🌳": "...VVVV...|..VVVVVV..|.VWVVVVVV.|VVVVVVVVVV|VVVVVVVVvv|.VVVVVVvv.|...vMMv...|....MM....|....MM....|...mmmm...",
    "🌸": "...PPPP...|...PPPP...|PPPpPPpPPP|PPPPGGPPPP|PPPGYYGPPP|.PPGYYGPP.|.PPpGGpPP.|PPPPPPPPPP|PPP.PP.PPP|..........",
    "❄": "....BB....|.B..WW..B.|..B.WW.B..|...BWWB...|BWWWWWWWWB|BWWWWWWWWB|...BWWB...|..B.WW.B..|.B..WW..B.|....BB....",
    "⏰⏱⏳⌛🕒": "GGGGGGGGGG|.W......W.|.WCCCCCCW.|..WCCCCW..|...WCCW...|...W.CW...|..W..C.W..|.W..CC..W.|.WCCCCCCW.|GGGGGGGGGG",
    "🔍🔎🔭": "..GGGG....|.GBBBBG...|GBWBBBBG..|GBWBBBBG..|GBBBBBBG..|GBBBBBBG..|.GBBBBG...|..GGGGMM..|.......MM.|........mm",
    "👀": "..........|.WWW..WWW.|WWWWWWWWWW|WWWWWWWWWW|WWKKWWWKKW|WWKKWWWKKW|WWWWWWWWWW|.WWW..WWW.|..........|..........",
    "🧙": "....AA....|....AAA...|...AAAAA..|...AAYAA..|..AAAAAAA.|..GGGGGGG.|AAAAAAAAAA|..CKCCKC..|..WCCCCW..|...WWWW...",
    "👻": "...WWWW...|..WWWWWW..|.WWWWWWWW.|.WWKWWKWW.|.WWKWWKWW.|.WWWWWWWW.|.WWWKKWWW.|.WWWWWWWW.|.WWWWWWWW.|.W.WW.WW.w",
    "🗿🤖": "..SSSSSS..|.SSSSSSSS.|.SSSSSSSS.|.SBBSSBBS.|.SBBSSBBS.|.SSSSSSSS.|.SSsssSSS.|SSSSSSSSSS|SSSSSSSSss|.ssssssss.",
    "🕯🏮": "....G.....|....GG....|...GYG....|....Y.....|...CCCC...|...CCCC...|...CCCC...|...CCCc...|..MMMMMM..|...mmmm...",
    "🍄": "...RRRR...|..RRWRRR..|.RWWRRRWR.|RRRRRWWRRR|RRRRRRRRRR|.rrCCCCrr.|...CKKC...|...CCCC...|...cccc...|..........",
    "✏✒📝": "......RR..|.....GRRR.|....GGGRR.|...GGGGG..|..GGGGG...|.GGGGG....|.CGGG.....|.CCG......|KC........|..........",
    "🗑🪣": "....SS....|.SSSSSSSS.|..........|.WWWWWWWW.|.WwWwWwWw.|.WwWwWwWw.|.WwWwWwWw.|.WwWwWwWw.|..wwwwww..|..........",
    "🚶🏃": "..MMM.....|..MMM.....|..MMM.....|..MMM.....|..MMMMM...|..MMMMMMM.|..MMMMMMMM|..mmmmmmmm|..CC.CC.CC|..........",
    "🎲": "..........|.WWWWWWWW.|.WKWWWWKW.|.WWWWWWWW.|.WWWKKWWW.|.WWWKKWWW.|.WWWWWWWW.|.WKWWWWKW.|.wwwwwwww.|..........",
    "🧣🩹": "..........|.RRRRRRRR.|RRRWWRRRRR|RRRWWRRRRR|.RRRRRRRR.|.....RRRR.|.....WWWW.|.....RRRR.|.....RRRR.|.....R.RR.",
    "↩↳↶🔄⇋⇅": "...WW.....|..WWW.....|.WWWWWWW..|WWWWWWWWW.|.WWW....WW|..WW....WW|........WW|...WWWWWW.|...wwwww..|..........",
    "▶⇱": "..VV......|..VVVV....|..VVVVVV..|..VVVVVVVV|..VVVVVVVV|..VVVVVV..|..VVVVvv..|..VVvv....|..vv......|..........",
    "⏸": "..........|.WWW..WWW.|.WWW..WWW.|.WWW..WWW.|.WWW..WWW.|.WWW..WWW.|.WWW..WWW.|.WWW..WWW.|.www..www.|..........",
    "⌨🖥": "WWWWWWWWWW|WbbbbbbbbW|WbBBbbbbbW|WbBbbbbbbW|WbbbbbbbbW|WbbbbbbbbW|WWWWWWWWWW|....ww....|..wwwwww..|..........",
    "⚖": "....GG....|GGGGGGGGGG|.G..GG..G.|.G..GG..G.|G.G.GG.G.G|GGG.GG.GGG|GGG.GG.GGG|....GG....|....GG....|..gggggg..",
    "🧱": "..........|RRRRKRRRRR|RRRRKRRRRR|KKKKKKKKKK|RKRRRRRKRR|RKRRRRRKRR|KKKKKKKKKK|RRRRKRRRRR|rrrrKrrrrr|..........",
    "🎯": "...RRRR...|.RRWWWWRR.|.RWWWWWWR.|RWWRRRRWWR|RWWRGGRWWR|RWWRGGRWWR|RWWRRRRWWR|.RWWWWWWR.|.RRWWWWRR.|...rrrr...",
    "→": "..........|....WW....|.....WW...|......WW..|WWWWWWWWW.|WWWWWWWWW.|......WW..|.....ww...|....ww....|..........",
}
# Los que ya tenían glifo en la interfaz.
IGUAL = {"⚜🪙💰": "res_coin", "★⭐🌟": "res_star", "🎒🧺": "res_bag", "🔨": "tab_build", "⚒🔩": "auto_craft", "⬆": "tab_upgrade",
         "🔒🔓": "candado", "📜📋📰🗓": "quest", "📚📔": "tab_recipes", "🌙☽": "phase_night", "☀": "phase_day", "⚗🧪": "mezcla",
         "👗": "tab_wardrobe", "🏠🏪🏗🚪": "tab_villa", "🏰🏛": "siege", "📊": "tab_progress", "💾": "save", "⚙": "auto", "📦": "auto_orders",
         "🖼": "tab_album", "♥💕💖💛": "rel_amigo", "❓❔": "duda", "🧝": "tab_workers", "🛒": "auto_shop", "🪄": "research",
         "🪑🫏": "follow"}


def simbolos():
    """12 puntos por glifo, 100 unidades por punto, una capa COLR por color."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    pal = list(COL)
    gl, cmap, capas, met = {".notdef": TTGlyphPen(None).glyph()}, {}, {}, {".notdef": (500, 0)}
    for i, (chars, d) in enumerate((DIBUJOS | {c: GLIFOS[g] for c, g in IGUAL.items()}).items()):
        a = glifo(d); h, w = a.shape[:2]; base = f"s{i}"
        for c in chars:
            assert ord(c) not in cmap, c
            cmap[ord(c)] = base
        rgba = {tuple(int(COL[k][j:j + 2], 16) for j in (0, 2, 4)): k for k in reversed(pal)}
        orden = []
        for k in [None, *pal]:                              # None: la silueta entera, por si no hay color
            p = TTGlyphPen(None); hay = False
            for y in range(h):
                x = 0
                while x < w:
                    si = lambda q: q < w and a[y, q, 3] and (k is None or rgba[tuple(int(v) for v in a[y, q, :3])] == k)
                    if not si(x):
                        x += 1
                        continue
                    z = x
                    while si(z):
                        z += 1
                    t = (h - 2 - y) * 100
                    p.moveTo((x * 100, t - 100)); p.lineTo((x * 100, t)); p.lineTo((z * 100, t)); p.lineTo((z * 100, t - 100)); p.closePath()
                    x, hay = z, True
            if hay:
                n = base if k is None else f"{base}.{k}"
                gl[n] = p.glyph(); met[n] = ((w + 1) * 100, 0)
                if k is not None:
                    orden.append((n, pal.index(k)))
        capas[base] = orden
    b = FontBuilder(1000, isTTF=True)
    b.setupGlyphOrder(list(gl)); b.setupCharacterMap(cmap); b.setupGlyf(gl)
    b.setupHorizontalMetrics({g: (w, getattr(b.font["glyf"][g], "xMin", 0)) for g, (w, _) in met.items()})
    b.setupHorizontalHeader(ascent=950, descent=-200); b.setupOS2(sTypoAscender=950, sTypoDescender=-200, usWinAscent=1000, usWinDescent=200)
    b.setupNameTable({"familyName": "Emporio Simbolos", "styleName": "Regular"}); b.setupPost()
    b.setupCOLR(capas, version=0); b.setupCPAL([[tuple(int(COL[k][j:j + 2], 16) / 255 for j in (0, 2, 4)) + (1.0,) for k in pal]])
    b.font["head"].created = b.font["head"].modified = 3800000000
    b.save(RAIZ / "godot/fonts/EmporioSimbolos.ttf")
    return cmap


def faltan(cmap):
    """Emojis que el juego escribe y la fuente no tiene."""
    r = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u231A-\u23FF\u269C\u25A0-\u25FF\u2190-\u21FF\u266A]")
    vistos = {}
    for e in ("gd", "tscn", "tres"):
        for f in (RAIZ / "godot").rglob(f"*.{e}"):
            if "tools" in f.parts or ".godot" in f.parts or "addons" in f.parts:
                continue
            for li in f.read_text(errors="ignore").splitlines():
                if not li.strip().startswith("#"):
                    for c in r.findall(li.split(" ## ")[0].split("  # ")[0]):
                        if ord(c) not in cmap:
                            vistos.setdefault(c, f.name)
    return vistos


if __name__ == "__main__":
    c = simbolos()
    print(f"{len(c)} símbolos; faltan: {faltan(c)}")
