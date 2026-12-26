"""Häuser an Tolkewitzer Straße, Draesekestraße, Maystraße und Umgebung -> godot/assets/models/blasewitz/ost/<name>.glb

  haeuser.py <karte/tiles> [Name ...]

Baukörper und Dach: LoD2 des GeoSN. Ansichten: nach frei lizenzierten Fotos bei Wikimedia Commons (nur angesehen), je Haus genannt. Was das Foto nicht zeigt, ist ANNAHME und schlicht gehalten.
Firmennamen und Hausinschriften sind weggelassen. Vorgaben für die übrigen Häuser: vorgaben.py -> aussehen.json.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teile import *  # noqa: E402,F401,F403

V = Sammlung("ost")
S4, S6 = "416_5654", "416_5656"


@V.haus("t34", "BVAm", S4)
def t34(h):
    """Tolkewitzer Straße 34 und Draesekestraße 1. Fotos Tolkewitzer Straße 2011-09 017.jpg, Draesekestraße 1 Tolkewitzer 34 Dresden 2021-02-14 6.jpg. Eckerker aus Sandstein auf Konsolen mit steilem Helm.
    ANNAHME: Südost- und Gartenseite"""
    K, Q = "Klinker#a3583c", "Stein#c3b79e"
    A = stil(K, [(0.4, 0.85, 2.0), (4.3, 0.95, 2.0), (8.1, 0.75, 1.9, dict(form="segment"))], sockel=0.35, rahmen="Fenstergruen", b=1.0, eg=Q, baender=[(3.95, 0.5, 0.10), (8.5, 0.2, 0.06)])
    weg = None
    laden = dict(b=2.0, br=0.35, fh=2.55, teilung="drei")
    rund(h, A, {
        0: [fenster(1.145, dict(art="tuer", b=1.25, form="rund", bis=3.25, tuer="Tuergruen"), weg, weg)],
        1: [fenster(2.3, laden, dict(dach="segment"), dict(dach="gerade")), fenster(7.3, dict(art="tuer", b=1.1, bis=3.1, tuer="Tuergruen"), {}, {})],
        2: [e(2.2), e(5.0)], 3: [], 4: [e(1.9), e(4.6), e(7.2)], 5: [], 6: [], 8: [], 9: [],
        10: dict(achsen=[fenster(2.06, dict(doppel=True, b=0.8), dict(doppel=True, b=0.85), dict(drilling=True, b=0.9, b2=0.55, form="korb"))], reihen=[{**A["reihen"][0]}, {**A["reihen"][1], "stoff": Q}, A["reihen"][2]]),
        11: [], 12: [], 13: [], 14: [e(1.0), fenster(2.85, {}, dict(dach="dreieck"), {}), e(4.7)], 15: [],
        16: [fenster(2.45, laden, dict(dach="segment"), dict(dach="gerade"))]}, 12.7, [])
    z = [np.array(h.bei(10, x, w)) for x, w in ((0.05, 0.0), (0.05, -1.03), (4.07, -1.03), (4.07, 0.0))]
    for i, ax in enumerate(([], [d(2.0, b=0.8)], [])):
        h.front(z[i], z[i + 1], {**A, "oben": 4.35, "reihen": A["reihen"][:1], "baender": [], "achsen": ax, "steilbis": False})
    h.dazu("eckquader", [2, 4, 5, 7, 8, 10, 11, 1, 16], y0=4.5)
    h.dazu("steinfeld", 1, [(4.3, 4.85, 4.5, 12.2)])
    h.dazu("steinfeld", 16, [(0.0, 0.5, 4.5, 12.2)])
    for f, L in ((0, [(0.3, 2.0)]), (1, [(1.05, 3.55), (6.6, 8.0)]), (2, [(1.5, 2.9), (4.3, 5.7)]), (3, []), (4, [(1.2, 2.6), (3.9, 5.3), (6.5, 7.9)]), (14, [(0.3, 1.7), (2.15, 3.55), (4.0, 5.4)]), (16, [(1.2, 3.7)]), (7, [(0, 99)]), ((z[1], z[2]), [(0.9, 3.1)])):
        h.dazu("baenderung", f, 0.45, 3.9, 9, 0.035, "Stein#8d8370", 0.006, L)
    h.dazu("arkade", 10, 0.12, 4.0, 4.45, 8.25, 0.95, 1, False, Q, Q, brust="steindocken", oben="steindocken", unterbau=None, seitlich=0)
    T = h.bei(0, 1.145, 0.80)
    h.dazu("turm", T, 1.2, 15.9, seiten=4, y0=4.5, nach=3, reihen=[(5.25, 2.2, 1.45), (8.85, 2.1, 1.4), (13.35, 1.8, 1.2)], wo=(3,), stoff=Q, kragen=1.0,
           baender=[(4.5, 0.5, 0.12), (7.9, 0.6, 0.16), (12.3, 0.6, 0.22), (15.1, 0.3, 0.08)], helm=[(1.22, 0.0), (1.0, 0.28), (0.55, 2.2), (0.03, 5.0)], spitze=1.3, gw=0.12)
    h.dazu("dachgaube", 0, 1.145, 17.2, b=0.6, h=0.55, t=0.25, tief=0.6, stein="Holzrot", rahmen="Holzrot")
    for f, x in ((16, 2.3), (1, 3.0)):
        spitzgaube(h, f, x, 13.2, 0.75, 1.15, False, 0.15, 1.6, stein="Holzrot", rahmen="Fenstergruen")
    for f, x, y in ((14, 2.8, 13.6), (1, 7.6, 13.3), (2, 3.4, 13.2)):
        h.dazu("dachgaube", f, x, y, b=0.8, h=1.05, t=0.35, stein="Holzrot", rahmen="Fenstergruen")
    spitz(h, 4, h.bei(4, 2.2, 2.2), 12.75, [(2.35, 0.0), (2.05, 0.4), (0.04, 6.4)], spitze=1.4)
    for f, x in ((4, 2.2), (3, 0.95)):
        h.dazu("dachgaube", f, x, 13.1, b=0.6, h=0.95, t=0.25, tief=1.5, stein="Holzrot", rahmen="Fenstergruen")
    return dict(rueck_eg=Q, steigung=1.7)


@V.haus("t35", "AyOA", S4)
def t35(h):
    """Tolkewitzer Straße 35. Foto Tolkewitzer Straße 2011-09 015.jpg. Grüner Putz, weiße Quaderstreifen, abgeschrägte Ecke mit zwei Balkonen, vier Gauben mit Spitzhelm.
    ANNAHME: Rückseite und Nordostgiebel, Lage der Achsen am hinteren Ende der Seitenfront"""
    W, F = "Putz#d2d1ca", "Stein#a9a9a4"
    A = stil("Putz#a7b89d", [(0.6, 0.75, 2.0), (4.15, 0.85, 1.95, dict(dach="gerade")), (8.0, 0.6, 1.5)], sockel=0.55, sockelstoff="Putz#b3b0a4", stein="Stein#cbc5b6", b=1.0, baender=[(3.75, 0.3, 0.12)])
    H, wz = 10.31, {"wand": W}
    dr = dict(dach="dreieck")
    tief = rund(h, A, {
        7: dict(oben=8.0, achsen=[], steilbis=False), 9: dict(achsen=[e(2.2), e(5.2)], felder=[(0, 0.55, wz), (0.55, 6.86, {})]), 10: [],
        11: dict(achsen=[fenster(2.1, dict(b=1.3, br=0.2, fh=2.55), {}, dict(doppel=True, b=0.75))], felder=[(0, 0.6, wz), (0.6, 4.21, {})]),
        12: dict(achsen=[fenster(0.995, dict(art="tuer", b=1.3, ab=0.5, bis=3.2, tuer="Fensterweiss", tuerglas=True), dict(art="balkon", bb=2.5, dach=None), dict(art="balkon", bb=2.5))], felder=[(0, 1.99, wz)]),
        13: dict(achsen=[fenster(2.6, dict(b=1.45, br=0.5, fh=2.3), dr, dict(doppel=True, b=0.75))], felder=[(0, 4.5, {}), (4.5, 5.05, wz)]), 14: [],
        15: dict(achsen=[e(1.1), e(3.2), fenster(5.9, {}, dr), e(8.6), e(10.7), fenster(13.4, dict(art="tuer", b=1.1, bis=3.2), {}), e(15.5)], felder=[(0, 12.0, {}), (12.0, 12.5, wz), (12.5, 16.7, {}), (16.7, 17.24, wz)])},
        8.0, [8, 9, 15, 16, 0])
    for f, L in ((9, 0.55), (11, 0.6)):
        fugen(h, f, 0.6, 7.6 if f == 9 else 9.9, F, [(L, 99)])
    fugen(h, 12, 0.6, 9.9, F, [(0.2, 1.8)])
    fugen(h, 13, 0.6, 9.9, F, [(0, 4.5)])
    fugen(h, 15, 0.6, 7.6, F, [(0, 12.0), (12.5, 16.7)])
    h.dazu("platte", 15, 14.45, 3.4, 4.1)
    h.dazu("wange", 9, 6.86, 0.95, 8.0, 10.7)
    L7 = h.lang(7)                                                            # Vorbau im Garten: links tritt die Mansarde vor ihn, rechts steht er davor
    h.dazu("rueckgiebel", 7, [(0.0, 0.0), (L7, 0.0), (L7 - 0.86, H - 8.0), (0.0, H - 8.0)], 8.0, 0.0, "Putz#a7b89d", True)
    h.dazu("wange", 0, h.lang(0), 0.95, 8.0, 11.58, 11.1, None, 0.52)
    hinten = (h.kanten[1][0], h.kanten[7][1])
    h.dazu("rueckgiebel", hinten, [(0.0, -0.06), (math.dist(*hinten), -0.06), (math.dist(*hinten), 0.16), (0.0, 0.84)], H, 0.05, "Schiefer", True)
    h.dazu("wange", 15, 0.0, 0.95, 8.0, 10.7)
    for f, x in ((9, 3.9), (15, 2.15), (15, 5.9), (15, 9.65), (15, 14.4)):
        spitzgaube(h, f, x, 8.45, hoch=2.1, stein="Stein#cbc5b6")
    h.dazu("giebelwand", 12, dreieck(-0.35, 2.35, 0.95), W, y=H, first=(1.0, 0.9), tiefe=2.4, ersetzt=False)
    h.dazu("knauf", h.bei(12, 1.0, 0.3), 11.2, 1.7)
    h.dazu("kamin", h.bei(13, 1.2, 4.0), 12.0, 14.9, f=13)
    k = h.kanten
    h.dazu("decke", [k[i][0] for i in range(1, 8)] + [k[7][1]] + [k[i][j] + np.array([1.2, 2.3]) for i, j in ((7, 1), (1, 0))], H - 0.03)      # flaches Dach des Eckvorbaus
    return dict(kranz_ohne=tief + (7,))


@V.haus("t41", "DG7m", S4)
def t41(h):
    """Tolkewitzer Straße 41. Foto Tolkewitzer Straße 41 08-2012.jpg. Heller Putzbau mit Volutengiebeln beiderseits der abgeschrägten Ecke, dahinter schlanker Turm mit offener Laterne.
    ANNAHME: vom Baum verdeckte Mitte der Südwestfront, Nord- und Ostseite"""
    stueck(h, 9, 5.2)
    ROT, SCH = "Glatt#5e2a2c", "Schiefer#4e5255"
    A = stil("Putz#d0cdc4", [(0.9, 0.7, 2.2), (4.5, 0.85, 2.3), (8.5, 0.8, 1.9)], sockel=0.9, stein="Stein#b3a488", rahmen="Fensterdunkel", b=1.0)
    korb = dict(br=0.35, fh=2.75, form="korb", teilung="drei", rahmen=ROT)
    paar, g = dict(doppel=True, b=0.72, form="rund"), dict(dach="gerade")
    tief = rund(h, A, {
        3: [fenster(2.95, dict(b=2.4, **korb), None, paar), nur(1, 1.95, dach="gerade"), nur(1, 3.95, dach="gerade")], 4: [], 6: [], 11: [], 14: [], 5: [fenster(1.6, dict(rahmen=ROT), g, {})],
        7: [fenster(2.45, dict(b=2.4, **korb), dict(doppel=True, b=0.95, dach="gerade"), paar)],
        8: [fenster(1.4, dict(art="tuer", b=1.5, ab=0.9, bis=3.7, form="korb", tuer="Fensterrot"), dict(doppel=True, b=0.7, dach="gerade"), dict(b=0.9, form="rund"))],
        9: [fenster(2.7, dict(b=1.5, **korb), dict(b=1.1, **g), paar)],
        10: [d(2.4, je={0: dict(rahmen=ROT, b=0.85), 1: dict(b=0.9, dach="gerade")}), d(6.2, je={0: dict(rahmen=ROT, b=0.85), 1: dict(b=0.9, dach="gerade")})],
        12: [fenster(2.4, dict(doppel=True, b=0.8), dict(art="balkon", bb=2.5, b=1.2, dach="dreieck"), paar)]}, 8.75, [10])
    for f in (1, 4, 6, 14):                                                   # Mansarde über den kurzen Rücksprüngen
        h.dazu("stufe", f, h.hoehe(*h.f(f)))
    h.dazu("wange", 10, 0.0, 2.3, 8.7, 14.6, 12.15)
    h.dazu("wange", 10, 8.94, 2.3, 8.7, 14.6, 12.15)
    for f, m, k in ((9, 2.6, 1.0), (7, 2.46, 0.95)):
        G = schweif(m, [(2.6 * k, 0), (2.5 * k, 0.8, -0.12), (1.75 * k, 1.45, 0.2), (1.25 * k, 2.5, -0.2), (0.78, 2.9, 0.15), (0.6, 4.1)])
        h.dazu("giebelwand", f, G, loecher=[(m, 0.8, 1.3, 2.1, "auge")], first=(m, 3.9), tiefe=5.0, kappe=[(m, 4.1, "haube")])
    h.dazu("giebelwand", 12, schweif(2.39, [(2.35, 0), (2.2, 0.7, -0.15), (1.25, 1.35, 0.2), (0.85, 2.1, -0.2), (0.5, 2.4, 0.15), (0.42, 2.9)]), loecher=[(2.39, 0.6, 1.05, 1.65, "auge")], first=(2.39, 2.6), tiefe=4.0, kappe=[(2.39, 2.9, "kugel")])
    h.dazu("giebelwand", 8, schweif(1.4, [(1.4, 0), (1.25, 0.8, -0.2), (0.7, 1.4, 0.2), (0.6, 2.2)]), first=(1.4, 1.8), tiefe=3.0, kappe=[(1.4, 2.2, "kugel")])
    T, h.a["dach"] = h.bei(8, 1.4, 3.6), "Schiefer"
    dr = 90.0 - h.azimut(*h.f(8))
    spitz(h, 8, T, 12.6, [(2.5, 0.0), (2.2, 0.4), (0.82, 6.2)], "Schiefer#8b8d8c")
    h.dazu("laterne", T, 18.75, 0.70, 2.3, dr, "Stein#77796f")
    spitz(h, 8, T, 21.0, [(1.05, 0.0), (0.80, 0.22), (0.74, 0.8), (0.62, 1.25), (0.32, 1.6), (0.24, 1.9), (0.03, 2.1)], "Schiefer#75797a", 1.4)
    h.dazu("dachgaube", 10, 5.6, 9.5, b=1.7, h=1.5, t=0.3, doppel=True, giebel=False, gesims=True, rahmen="Fensterdunkel")
    h.dazu("treppe", 8, 1.4, 1.9, 0.9, 5)
    return dict(kranz_ohne=tief, mansardstoff=SCH)


@V.haus("t54", "GYLM", S4)
def t54(h):
    """Tolkewitzer Straße 54. Foto Tolkewitzer Straße 54 08-2012.jpg. Eingeschossige Villa mit dreiseitigem Quadervorbau unter sehr steilem Helm.
    ANNAHME: Gartenseite. Die grüne Holzveranda reicht wie im LoD2 bis zur Traufe des Hauses"""
    P, Q, HO = "Putz#d9c79f", "Putz#cdd0d0", "Glatt#4b665b"
    A = stil(P, [(1.7, 1.0, 2.4)], sockel=1.65, stein="Stein#b0a893", b=1.2, sockelstoff="Putz#cdbb88")
    g = dict(dach="gerade")
    hz = dict(reihen=[dict(y=1.7, stoff=HO, br=0.9, fh=1.9)], stein=HO, sockelstoff=HO, rahmen="Fensterweiss")
    quader = lambda L: [(0, L, {"wand": Q, "sockel": "Putz#bfb99f"})]  # noqa: E731
    schmal = lambda L: dict(achsen=[e(L / 2, b=0.62, br=0.85, fh=2.5)], felder=quader(L), steilbis=False)  # noqa: E731
    tief = rund(h, A, {1: [fenster(1.8, dict(art="balkon", bb=2.6, brust="baluster", **g))], 4: [e(1.7, **g), e(4.4, **g), e(7.1, **g)], 5: [], 7: dict(achsen=[], **hz), 8: dict(achsen=[e(1.25)], **hz), 9: dict(achsen=[e(0.9), e(2.55), e(4.2)], **hz), 10: dict(achsen=[e(1.25)], **hz), 11: dict(achsen=[], **hz),
                 12: dict(achsen=[], steilbis=(0.0, h.lang(12))), 13: [e(2.6, **g)], 14: [e(2.0, **g)], 15: schmal(h.lang(15)), 16: dict(achsen=[], felder=quader(h.lang(16))), 17: schmal(h.lang(17)), 18: [e(2.05, **g)]}, 7.2, range(19))
    h.dazu("stufe", 11, 7.2)
    h.dazu("zwickel", 12, h.lang(12), 7.2)
    for f, L in ((15, 1.90), (16, 0.74), (17, 1.59)):
        fugen(h, f, 1.8, 6.4, "Stein#9b9d9c", [(L / 2 - 0.48, L / 2 + 0.48)] if f != 16 else ())
    h.dazu("gesims", 1.55, 0.16, 0.10)
    h.dazu("gesims", 6.3, 0.5, 0.05, stoff="Putz#d3d3ce")
    for f, x in ((14, 1.95), (18, 2.0), (0, 3.6), (13, 2.6), (4, 2.4), (4, 6.4)):
        h.dazu("dachgaube", f, x, 7.75, b=0.95, h=1.45, t=0.2, giebel=False, gesims=True, stein="Stein#a8a290", kopf=0.35)
    h.dazu("helm", h.bei((15, 17), 1.75, 0.35), 7.25, [(1.72, 0.0), (1.42, 0.35), (0.20, 5.9), (0.13, 6.9)], 8, 90 - 65, "Schiefer", spitze=1.4)
    h.dazu("knauf", h.bei((15, 17), 1.75, 0.35), 13.9, 1.1, "Glatt#5f7f73")
    h.dazu("kamin", h.bei(4, 4.6, 4.0), 10.3, 12.2, f=4)
    return dict(kranz_ohne=tief, steigung=2.0)


@V.haus("t33", "CQHn", S4)
def t33(h):
    """Tolkewitzer Straße 33. Foto Tolkewitzer Straße 33 08-2012.jpg. Dreigeschossiger Mittelrisalit mit flachem Giebel, seitlich Balkone auf Konsolen und Balkongauben mit Bogengiebel in der Mansarde.
    ANNAHME: Seiten und Rückseite schlicht, mit gleicher Traufe"""
    A = stil("Putz#dacaa4", [(1.0, 0.55, 1.9), (4.5, 0.5, 2.0), (7.9, 0.45, 1.9)], sockel=1.1, stein="Stein#bdb49e", b=1.0, baender=[(4.2, 0.24, 0.12)])
    g, T = dict(dach="gerade"), 8.15
    fl = lambda x: [fenster(x, {}, dict(art="balkon", bb=2.7, bt=1.05))]  # noqa: E731
    tief = rund(h, A, {5: fl(2.0), 6: [], 7: [fenster(1.75, {}, g, {}), fenster(4.95, {}, g, {})], 8: [], 9: fl(2.15), 11: [], 3: dict(oben=T, achsen=[], steilbis=False)}, T, [1, 2, 4, 5, 9, 10, 11, 12, 13])
    for f, x in ((5, 2.0), (9, 2.15)):
        h.dazu("platte", f, x, 2.6, T + 0.1, tiefe=1.0)
        h.dazu("dachgaube", f, x, T + 0.2, b=0.9, h=2.0, t=0.12, giebel=False, gesims=True, kopf=0.30, tief=2.0)
        h.dazu("bogenkopf", f, x, T + 2.5, 0.74)
    h.dazu("mansarddach", innen(block(h, 4, 0.0, h.lang(4), 4.5), 0.06), T - 0.05, 2.5, 1.0)     # schließt die Schräge über dem niedrigen Flügel
    h.dazu("decke", [h._pkt(4, x, t) for x, t in ((0.0, 0.95), (h.lang(4), 0.95), (h.lang(4), 6.0), (0.0, 6.0))], 10.72)
    h.dazu("mansarddach", innen(ring(h, 2, 5, 12, 13), 1.15), 10.7, 0.85, 0.25)               # Schräge zwischen Gesims und oberem Dach auf der Gartenseite
    h.dazu("stufe", 3, T)
    h.dazu("kasten", 4, 0.0, h.lang(4), 1.03, 1.34, 10.5, 10.86, "Schiefer")     # Stufe zwischen den beiden Schrägen
    h.dazu("wange", 5, 4.22, 1.1, T, 11.5)
    h.dazu("wange", 9, 0.0, 1.1, T, 11.5)
    h.dazu("giebelwand", 7, dreieck(-0.2, 6.93, 1.4), first=(3.36, 1.35), tiefe=5.0)
    h.dazu("steinfeld", 7, [(2.2, 2.7, 10.95, 11.45), (4.03, 4.53, 10.95, 11.45), (2.7, 4.03, 10.95, 11.05), (2.7, 4.03, 11.38, 11.45)] + [(2.82 + 0.2 * i, 2.93 + 0.2 * i, 11.05, 11.38) for i in range(6)], "Stein#8f7c62")
    h.dazu("kamin", h.bei(12, 4.0, 4.5), 13.0, 16.2, f=12)
    U = Polygon(h.teile[2]["rings"][0]).buffer(0)
    for r, y in ((U, T - 0.03), (U.buffer(-1.15, join_style=2), 10.75)):                             # Abdeckung hinter den Schrägen und neben dem Risalit
        for g_ in getattr(r, "geoms", [r]):
            h.dazu("decke", list(g_.exterior.coords)[:-1], y)
    R = h.teile[2]["rings"][0]
    hinten = (R[8][:2], R[9][:2])                                              # Bauteilkante über Front 2 und hinter dem Flügel: Ihr Gesims stünde frei vor der Schräge

    def keil(h, s):                                                         # Schräge des Flügels bis an seinen Rücksprung
        K = lambda x, w, y: np.array(h.lokal(h._pkt(4, x, w)))[[0, 0, 1]] * (1, 0, 1) + np.array((0, y, 0))  # noqa: E731
        for a, u, c, o in ((0.04, T - 0.05, 0.61, T + 1.5), (0.61, T + 1.5, 1.06, T + 2.45)):
            flaeche(h.netze[s], "Schiefer", [K(0.0, a, T + 2.7 * a), K(a, a, u), K(c, c, o), K(0.0, c, T + 2.7 * c)], st(0.42, 1.0), UP)
    return dict(kranz_ohne=tief + (hinten,), zutaten=[keil])


@V.haus("t39", "IGQY", S4)
def t39(h):
    """Tolkewitzer Straße 39. Foto Tolkewitzer Straße 2011-09 014.jpg. Breiter geschweifter Mittelgiebel mit Muschelaufsatz, Balkon über beide Achsen, seitlich Mansarde mit Doppelgauben.
    ANNAHME: linke Achse der Mitte (vom Baum verdeckt), Seiten und Rückseite"""
    stueck(h, 5, 6.55)
    P = "Putz#dcc592"
    A = stil(P, [(1.25, 0.8, 2.0), (5.0, 0.6, 2.0), (8.6, 0.5, 1.55)], sockel=1.2, sockelstoff="Klinkerrot", stein="Stein#cdc3a2", b=1.05)
    T, tuer = 8.65, dict(br=0.08, fh=2.55)
    tief = rund(h, A, {3: [e(2.45)], 4: [], 5: [fenster(1.75, {}, tuer, {}), fenster(4.8, {}, tuer, {})], 6: [e(2.4)], 9: [], 10: []}, T, [1, 2, 3, 6, 7, 8])
    h.dazu("platte", 5, 3.28, 5.3, 5.05, tiefe=1.1)
    h.dazu("wange", 6, 0.0, 1.1, T, 11.4, None, P)
    h.dazu("wange", 3, 4.84, 1.1, T, 11.4, None, P)
    h.dazu("giebelwand", 5, schweif(3.27, [(3.27, 0), (3.2, 0.35), (2.5, 1.15, 0.22), (1.45, 1.85, -0.2), (1.0, 2.05), (1.0, 2.4), (0.72, 2.4), (0.72, 2.55), (0.02, 3.25, 0.38)], 6), P, first=(3.27, 2.4), tiefe=6.0, kante=0.13)
    h.dazu("bogenkopf", 5, 3.27, 13.5, 0.55, t0=-0.10, t1=0.2, stoff="Stein#9b7a45", stich=0.85)
    for f, x in ((3, 2.5), (6, 2.4)):
        h.dazu("dachgaube", f, x, T + 0.65, b=1.8, h=1.35, t=0.15, doppel=True, gesims=True, stein=P)
    h.dazu("kamin", h.bei(2, 14.5, 3.0), 11.5, 14.6, f=2)
    return dict(kranz_ohne=tief + ((8, 1),), dach="Schiefer#5b534c", mansardstoff="Schiefer#5b534c")


@V.haus("t22", "EKVe", S4)
def t22(h):
    """Tolkewitzer Straße 22. Foto Tolkewitzer Straße 2011-09 019.jpg. Eckhaus mit dreigeschossigem abgeschrägtem Kopf, flachem Dach mit dünnem Geländer, seitlich Schiefermansarde.
    ANNAHME: vom Baum verdeckter linker Teil, Hofseiten"""
    P, T = "Putz#d9cdb1", 9.15
    A = stil(P, [(1.5, 0.9, 1.9, dict(form="segment")), (5.25, 0.8, 1.9, dict(dach="gerade")), (9.15, 0.65, 1.6)], sockel=1.5, sockelstoff="Klinker#94583f", stein="Stein#b5a78e", rahmen="Fensterdunkel", b=0.95, baender=[(4.85, 0.28, 0.14)])
    lg = dict(art="loggia", bb=2.3, bis=2.95, brust="baluster", bt=0.35)
    abheben(h, 0, 1, 2, y=T)
    kopf = lambda *w: dict(oben=12.45, achsen=list(w))  # noqa: E731
    h.rundum(A, {
        6: [e(1.4), e(3.4), e(6.4), e(9.0), e(11.1)], 7: kopf(), 8: kopf(fenster(2.35, dict(b=1.6), dict(b=1.5), dict(doppel=True, b=0.8))),
        9: kopf(fenster(1.27, dict(b=1.2), dict(b=1.3), dict(br=0.05, fh=2.15, b=1.2, dach="gerade"))), 10: kopf(fenster(2.5, dict(b=1.1), dict(b=1.15), dict(doppel=True, b=0.62))), 11: kopf(),
        12: [e(1.0), e(2.9), e(5.0), e(7.1), e(9.0)], 13: [], 14: [fenster(2.53, {**lg, "bogen": "korb"}, {**lg, "bogen": "gerade", "dach": None})], 2: []})
    k = h.kanten
    h.dazu("mansarddach", [w[0] for w in k[:7]] + [schnitt(k[6], k[12])] + [w[0] for w in k[12:]], T, 3.05, 1.15, 0.0, "Schiefer", "Dachbahn")
    innen = k[8][0] + k[10][1] - schnitt(k[8], k[10])
    h.dazu("aufbau", [k[11][1], innen, k[7][0], k[8][0], k[9][0], k[10][0], k[11][0]], T - 0.2, 12.44, P, innen=3)
    h.dazu("platte", 9, 1.27, 2.5, T + 0.1, "baluster", 1.0)
    h.dazu("steinfeld", 9, [(0.25, 0.5, 5.2, 8.6), (2.04, 2.29, 5.2, 8.6)])
    h.dazu("steinfeld", 14, [(0.75, 1.25, 1.6, 8.6), (3.81, 4.31, 1.6, 8.6), (1.25, 3.81, 8.25, 8.6), (1.25, 3.81, 4.5, 5.3)])
    h.dazu("gesims", 9.0, 0.3, 0.2, h.zug(7, 11))
    h.dazu("bruestung", h.zug(8, 10), 12.45, "gitter", "Gittergrau", 0.95, 0.0)
    for f, x in ((6, 2.4), (6, 6.4), (6, 10.0), (12, 1.5), (12, 5.0), (12, 8.3)):
        h.dazu("dachgaube", f, x, T + 0.55, b=0.95, h=1.6, t=0.2, giebel=False, gesims=True, rahmen="Fensterdunkel", tief=1.6)
    h.dazu("dachgaube", 14, 2.53, T + 0.55, b=1.7, h=1.6, t=0.15, doppel=True, gesims=True, rahmen="Fensterdunkel", tief=1.6)
    return dict(kranz_ohne=(7, 8, 9, 10, 11), flachstoff="Dachbahn")


@V.haus("t32", "FeBk", S4)
def t32(h):
    """Tolkewitzer Straße 32. Foto Tolkewitzer Straße 32 08-2012.jpg. Villa in Sandsteinton, Mittelrisalit mit drei Rundbogenfenstern, Balkon auf Konsolen und drittem Geschoss mit Attika.
    ANNAHME: Erdgeschoss (hinter Sträuchern), Seiten und Garten"""
    P = "Putz#cab88d"
    A = stil(P, [(1.0, 0.8, 2.3), (4.9, 0.8, 2.1), (8.75, 0.55, 1.5)], sockel=1.0, stein="Stein#b8aa8b", b=1.05, baender=[(4.5, 0.3, 0.14)])
    bg = {0: {}, 1: dict(form="rund", br=0.1, fh=2.9), 2: {}}
    tief = rund(h, A, {1: [e(1.84)], 7: [e(1.8, je={1: dict(dach="gerade")})], 8: [], 9: dict(oben=11.5, achsen=[e(x, je=bg) for x in (1.3, 2.96, 4.62)], baender=[(4.5, 0.3, 0.14), (8.3, 0.4, 0.2)], steilbis=False), 10: [], 11: [e(2.0, je={1: dict(dach="gerade")})]}, 8.81, [])
    h.dazu("kasten", 9, 0.0, 5.92, 0.3, 5.5, 8.4, 11.5)
    h.dazu("mansarddach", innen(ring(h, 0, 1, 6, 11), 0.06), 8.75, 2.55, 1.05)          # durchlaufende Schräge hinter dem Vorbau
    vier = [h.bei(9, 0.0), h.bei(9, 5.92), h.bei(9, 5.92, 5.5), h.bei(9, 0.0, 5.5)]
    h.dazu("traufe_an", vier + vier[:1], 11.6, True, 0.36)
    h.dazu("kasten", 9, 0.0, 5.92, 0.0, 5.5, 11.55, 12.15, "Stein#b8aa8b")
    h.dazu("rueckgiebel", 9, [(0.0, 0.0), (5.92, 0.0), (5.92, 0.6), (0.0, 0.6)], 11.55, 5.5, "Stein#b8aa8b")
    h.dazu("platte", 9, 2.96, 5.3, 5.0, "baluster", 1.2)
    h.dazu("steinfeld", 9, [(0.05, 0.45, 5.0, 8.2), (5.47, 5.87, 5.0, 8.2), (0.05, 0.45, 8.8, 11.1), (5.47, 5.87, 8.8, 11.1)])
    for f, x in ((7, 1.8), (11, 2.0), (1, 1.84), (5, 1.8), (0, 3.0), (0, 8.0), (6, 3.0), (6, 8.0)):
        h.dazu("dachgaube", f, x, 9.25, b=0.9, h=1.4, t=0.25, giebel=False, gesims=True, tief=1.6)
    return dict(kranz_ohne=(9,), steigung=2.4)


@V.haus("t37", "Ifjl", S4)
def t37(h):
    """Tolkewitzer Straße 37. Foto Tolkewitzer Straße 37 08-2012.jpg. Zwerchhaus mit Balkonen vor zwei Geschossen und geknicktem Giebel, Klinkerbögen über den Fenstern, Schiefermansarde.
    ANNAHME: rechtes Drittel der Straßenfront (vom Baum verdeckt), Seiten und Rückseite"""
    T, P = 8.75, "Putz#d8c5a0"
    A = stil(P, [(0.95, 0.8, 2.05), (4.75, 0.7, 2.0)], sockel=0.95, stein="Stein#c9c0ac", b=1.0, baender=[(4.35, 0.22, 0.10)])
    tuer = dict(doppel=True, b=0.95)
    abheben(h, 0, 1, 2, 3, y=T)
    h.rundum(A, {7: [e(1.8)], 8: [], 9: [e(0.95), e(2.7), fenster(5.0, tuer, dict(art="balkon", bb=3.0, bt=1.1, **tuer)), e(7.6)], 10: dict(achsen=[e(2.4), e(5.1), e(7.8)])})
    h.dazu("mansarddach", [w[0] for w in h.kanten], T, 3.3, 1.45, 1.1)
    for x in (0.95, 2.7, 7.6):
        h.dazu("lunette", 9, x, 7.68, 1.25, 0.5)
        h.dazu("steinfeld", 9, [(x - 0.11, x + 0.11, 7.68, 8.2)], None, 0.05)
    G = [(3.2, 0), (3.2, 0.9), (3.75, 3.5), (5.0, 5.0), (6.25, 3.5), (6.8, 0.9), (6.8, 0)]
    h.dazu("giebelwand", 9, G, P, [(4.45, 0.95, 0.55, 2.5), (5.55, 0.95, 0.55, 2.5)], y=T, kante=0.08, ersetzt=False)
    h.dazu("zwerchdach", 9, G, 5.0, T, "Schiefer", 0.25)
    h.dazu("platte", 9, 5.0, 2.9, T + 0.25, tiefe=1.05)
    for f, x in ((9, 1.5), (7, 1.8), (10, 2.6), (10, 7.4), (15, 3.0), (15, 8.4), (2, 2.4), (2, 6.6)):
        h.dazu("dachgaube", f, x, T + 0.75, b=0.9, h=1.3, t=0.3, giebel=False, gesims=True)
    h.dazu("kamin", h.bei(9, 7.6, 5.5), 11.5, 14.6, f=9)
    return dict(grate=False)


@V.haus("t46", "HE5y", S4)
def t46(h):
    """Tolkewitzer Straße 46. Foto Tolkewitzer Straße 46 Dresden.JPG. Klinkervilla mit Sandsteinbändern und Eckquadern, Doppelfenster mit Balkon in der Mitte, Schiefermansarde mit Steingauben.
    ANNAHME: Garten- und Südseite. Das Dach ist nach dem Foto als Mansarde gebaut, das LoD2 führt dort ein Walmdach"""
    K, ST = "Klinker#ab5d42", "Stein#c0b08c"
    A = stil(K, [(1.4, 0.8, 2.1), (5.0, 0.9, 2.05)], sockel=1.4, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(4.55, 0.45, 0.14)])
    g = dict(dach="gerade")
    abheben(h, 0)
    h.rundum(A, {0: [e(2.2, je={1: g}), e(5.9, je={1: g}), e(9.6, je={1: g})], 1: [], 2: [], 3: [fenster(2.6, dict(doppel=True), dict(doppel=True, **g))], 4: [], 5: [], 6: [e(2.2, je={1: g}), e(5.9, je={1: g}), e(9.6, je={1: g})],
                 7: [fenster(2.1, {}, g), fenster(5.76, dict(doppel=True, b=0.95), dict(art="balkon", doppel=True, b=0.95, bb=3.1, dach="gerade")), fenster(9.4, {}, g)]})
    h.dazu("eckquader", [7, 0, 1, 6], y0=1.4)
    for f, ax in ((7, (2.1, 5.76, 9.4)), (0, (2.2, 5.9, 9.6)), (6, (2.2, 5.9, 9.6))):
        frei = [(x - (1.35 if x == 5.76 else 0.72), x + (1.35 if x == 5.76 else 0.72)) for x in ax]
        for y0, y1, n in ((1.6, 4.4, 3), (5.3, 8.9, 4)):
            h.dazu("baenderung", f, y0, y1, n, 0.16, ST, 0.02, frei)
    for x in (4.15, 7.37):
        h.dazu("steinfeld", 7, [(x - 0.22, x + 0.22, y, y + 0.36) for y in (1.6, 2.35, 3.1, 3.85, 5.3, 6.05, 6.8, 7.55, 8.3)], ST, 0.03)
    Z = [h.kanten[7][0], h.kanten[7][1], h.kanten[0][1], h.kanten[6][0]]
    h.dazu("mansarddach", Z, 9.75, 2.6, 1.15, 0.9)
    h.dazu("mansarddach", h.zug(2, 4)[:4], 9.75, 1.0, 0.7, 0.2)
    for f, x in ((7, 2.1), (7, 9.4), (0, 2.2), (0, 5.9), (0, 9.6), (6, 2.2), (6, 9.6)):
        h.dazu("dachgaube", f, x, 10.2, b=0.85, h=1.45, t=0.15, giebel=False, gesims=True, rahmen="Fensterdunkel", tief=1.7, stein=ST)
    h.dazu("dachgaube", 7, 5.76, 10.2, b=1.65, h=1.5, t=0.05, doppel=True, gesims=True, rahmen="Fensterdunkel", tief=2.0, stein=ST)
    h.dazu("knauf", h.bei(7, 5.76, 0.1), 12.5, 1.1, ST)
    return {}


@V.haus("t47", "EoP2", S4)
def t47(h):
    """Tolkewitzer Straße 47. Foto Tolkewitzer Straße 2011-09 011.jpg von Norden. Polygonaler Turmerker mit geschweiftem Spitzhelm, Giebel mit Obelisken, rotbraunes Ziegeldach, Vordach am Eingang.
    ANNAHME: Straßen- und Südfront schlicht mit gleichem Giebel im Westen, belegt ist dort nur der Obelisk über dem First"""
    DA = "Dach#8a4a36"
    P, ST = "Putz#d9ceb2", "Stein#b9a888"
    A = stil(P, [(1.7, 0.9, 2.2), (5.7, 0.9, 2.1)], sockel=1.6, stein=ST, rahmen="Fensterdunkel", b=1.05, baender=[(5.2, 0.25, 0.12)])
    g = dict(dach="gerade")
    B = 10.72
    abheben(h, 1, 3, y=B, decke="Dachbahn")
    abheben(h, 0, y=6.58, decke="Dachbahn")
    abheben(h, 2, y=3.68)
    stueck(h, 11, 18.16)                                                      # dahinter der niedrige Anbau
    aus = dict(steilbis=False)
    h.rundum(A, {0: [], 1: [], 2: dict(achsen=[fenster(3.3, {}, g)], **aus), 3: [fenster(2.2, {}, g), fenster(10.6, {}, g)], 4: [], 5: [e(2.7, je={1: g})], 7: dict(achsen=[e(0.97)], **aus), 8: dict(achsen=[e(0.85)], **aus), 9: dict(achsen=[e(0.9)], **aus),
                 10: dict(achsen=[fenster(4.15, dict(drilling=True, b=1.1), dict(drilling=True, b=1.1, dach="dreieck"))], **aus), 6: dict(achsen=[e(2.1)], **aus), 13: dict(achsen=[e(3.0)], **aus), 11: [fenster(x, {}, g) for x in (2.2, 5.7, 9.2, 12.7, 16.2)], 12: dict(oben=6.58, achsen=[e(1.95)]), 14: [], 15: dict(oben=3.68, achsen=[]), 16: dict(oben=3.68, achsen=[]), 17: dict(oben=3.68, achsen=[])})
    NO, NW, SW, SO = (5887.0, 634.8), (5870.55, 643.05), (5878.8, 658.8), (5895.0, 650.6)
    h.dazu("walmdach", [NO, NW, SW, SO], B, 7.4, 0.55, DA)
    h.dazu("kasten", 5, -0.3, 5.37, -1.2, 0.1, B - 0.25, B - 0.02, ST)
    h.dazu("zelt", [h.bei(6, 4.2, 1.0), h.kanten[7][0], h.kanten[8][0], h.kanten[9][0], h.kanten[9][1], h.bei(10, 0.05, 1.0)], B, 2.0, DA, 0.4, h.bei(8, 0.85, 1.9))
    h.dazu("zelt", [h.kanten[15][1], (5895.8, 649.2), (5894.6, 649.8), (5889.3, 639.4), h.kanten[1][0], h.kanten[17][1], h.kanten[16][1]][::-1], 3.68, 0.45, DA, 0.2, (5891.6, 644.2))
    T = h.bei(3, 6.4, 0.55)
    h.dazu("turm", T, 1.65, 14.6, seiten=8, y0=5.4, nach=h.azimut(*h.f(3)), reihen=[(6.6, 2.1, 0.75), (11.6, 2.1, 0.8)], wo=(333, 288, 18), stoff=ST, form="rund", kragen=1.4, baender=[(5.4, 0.3, 0.12), (10.6, 0.45, 0.16)],
           helm=[(1.20, 0.0), (1.0, 0.25), (0.62, 1.0), (0.32, 1.9), (0.10, 2.8), (0.02, 3.3)], helmstoff="Dach#7f4433", spitze=1.3)
    for f, m, w in ((2, 2.58, 2.55), (10, 4.15, 3.4)):
        G = stufen(m, [(w, 0.9), (w * 0.72, 2.3), (w * 0.44, 3.7), (w * 0.16, 5.0)])
        h.dazu("giebelwand", f, G, P, [(m, 1.1, 0.7, 2.3), (m, 0.6, 3.1, 3.9)], first=(m, 4.6), tiefe=6.0, kante=0.14)
        for x, y in ((m - w + 0.15, 1.0), (m + w - 0.15, 1.0), (m - w * 0.58, 2.4), (m + w * 0.58, 2.4)):
            h.dazu("knauf", h.bei(f, x, 0.17), h.hoehe(*h.f(f)) + y, 1.0, ST)
        h.dazu("knauf", h.bei(f, m, 0.17), h.hoehe(*h.f(f)) + 5.1, 1.9, ST)
    h.dazu("zelt", [h._pkt(2, x, w) for x, w in ((-0.2, -2.6), (5.4, -2.6), (5.4, 0.0), (-0.2, 0.0))], 3.75, 1.5, "Dach#8a4a36", 0.4, h.bei(2, 2.6, 0.3))
    h.dazu("untersicht", [h._pkt(2, x, w) for x, w in ((-0.2, -2.6), (5.4, -2.6), (5.4, 0.0), (-0.2, 0.0))], 3.75, "Holzdunkel")
    h.dazu("dachgaube", 3, 10.4, 12.2, b=0.9, h=0.9, t=1.6, stein="Holzrot", rahmen="Fensterdunkel", giebel=False)
    h.dazu("kamin", h.bei(11, 9.0, 6.5), 15.5, 20.0, f=11)
    return dict(dach=DA, kranz=False)


def ecklaube(h, q, dach, holz):
    """Laube auf der Gartenmauer: geschlossene Brüstung mit zwei Lattenöffnungen, breite Putzpfeiler, Ziegelwalm. q: Ecken im Umlauf, vorn beginnend"""
    P, ST = "Putz#cdc7ba", "Stein#b3a894"
    n = len(q)
    h.dazu("aufbau", q, -0.9, 1.46, P)
    for i in range(n):
        f = (q[i], q[(i + 1) % n])
        L = math.dist(*f)
        h.dazu("kasten", f, -0.07, L + 0.07, -0.07, 0.5, 1.42, 1.56, ST)
        for x in (0.25, L / 2, L - 0.25) if L > 3.2 else (0.25, L - 0.25):
            h.dazu("kasten", f, x - 0.25, x + 0.25, 0.0, 0.42, 1.5, 2.7, P)
            h.dazu("steinfeld", f, [(x - 0.06, x + 0.06, 1.65, 2.5)], ST, 0.03, fern=False)
        h.dazu("kasten", f, 0.0, L, 0.04, 0.3, 2.5, 2.72, holz)
        if i == 0:
            for x in (0.95, L - 0.95):
                h.dazu("steinfeld", f, [(x - 0.24, x + 0.24, 0.6, 1.3)], "Glatt#34332f", 0.012, fern=False)
                h.dazu("steinfeld", f, [(x - 0.29, x + 0.29, 0.5, 0.6)], ST, 0.08, fern=False)
                h.dazu("steinfeld", f, [(x + j * 0.12 - 0.03, x + j * 0.12 + 0.03, 0.6, 1.3) for j in range(-2, 3)], "Glatt#dcdad2", 0.03, fern=False)
    h.dazu("walmdach", q, 2.7, 1.25, 0.38, dach, holz)


@V.haus("t49", "B1Lk", S4)
def t49(h):
    """Tolkewitzer Straße 49. Fotos Dresden Tolkewitzer Straße 49 (17.6.2.40.090292), Tolkewitzer Straße 49.JPG, Tolkewitzer Straße 49 Ecklaube Blasewitz.JPG. Landhaus mit Ziegelwalmdach, Klebdach zwischen den Geschossen, grünblauen Läden und dunkler Holzveranda an der Ecke.
    Dazu die Ecklaube auf der Gartenmauer, Lage nach dem Luftbild. ANNAHME: Nord- und Ostseite"""
    stueck(h, 18, 13.5)
    P, HO, DA = "Putz#d8c9b0", "Glatt#3a2823", "Dach#9c5843"
    B = 8.72
    abheben(h, 1, y=8.25)
    abheben(h, 3, 4, y=B)
    abheben(h, 5)
    A = stil(P, [(0.95, 0.5, 2.3), (5.0, 0.95, 1.7)], sockel=0.9, stein="Stein#cfc5b2", b=1.05, sockelstoff="Stein#bdb3a0")
    ver = lambda L, n: dict(reihen=[dict(y=0.95, stoff=HO, br=0.95, fh=1.7), dict(y=5.0, stoff=HO, br=1.05, fh=1.75, form="rund")], stein=HO, achsen=[e(L * (i + 0.5) / n, b=1.05) for i in range(n)])  # noqa: E731
    h.rundum(A, {3: [], 5: [], 6: [], 7: [], 8: [], 9: [], 13: [e(1.5), e(4.1), e(6.7)], 14: [], 15: ver(4.41, 3), 16: ver(3.0, 2), 17: [], 18: dict(oben=B, achsen=[e(2.4), e(5.3), e(8.4), e(11.2)]), 19: dict(oben=6.56, achsen=[fenster(3.0, dict(drilling=True, b=1.0), None)]), 20: dict(oben=6.56, achsen=[fenster(x, {}, None) for x in (1.6, 4.5)]), 0: dict(oben=6.56, achsen=[fenster(x, {}, None) for x in (1.5, 4.0)])})
    h.dazu("kasten", 18, 13.2, 14.1, 0.02, 0.3, 6.4, B - 0.05, P)
    k = h.kanten
    an = [k[0][1], (5882.3, 700.4), k[20][0], k[0][0]]
    h.dazu("aufbau", an, 6.3, 6.6, P, innen=2)
    h.dazu("bruestung", [(5882.3, 700.4), k[20][0], k[0][0], k[0][1]], 6.56, "mauer", P, 0.9)
    laeden(h, 13, (1.5, 4.1, 6.7), 5.9, 7.7)
    laeden(h, 18, (2.4, 5.3, 8.4, 11.2), 5.9, 7.7)
    h.dazu("klebdach", h.zug(18, 18), 4.15, 0.85, 0.85, DA)
    h.dazu("klebdach", h.zug(13, 13), 4.15, 0.85, 0.85, DA)
    h.dazu("steinfeld", 15, [(0.0, 4.41, 4.3, 5.9)], "Glatt#2f201c", 0.06)
    h.dazu("steinfeld", 16, [(0.0, 3.0, 4.3, 5.9)], "Glatt#2f201c", 0.06)
    for f, m, w in ((18, 6.9, 2.4), (13, 4.1, 2.1)):
        G = dreieck(m - w, m + w, w * 0.95)
        h.dazu("kasten", f, m - w + 0.25, m + w - 0.25, 0.6, 4.5, B - 0.1, B + 1.75, P)
        h.dazu("dachgaube", f, m, B + 0.35, b=1.5, h=1.2, t=0.33, doppel=True, giebel=False, tief=0.3, kopf=0.1, stein="Stein#cfc5b2")
        laeden(h, (h.bei(f, 0.0, 0.33), h.bei(f, 8.0, 0.33)), (m,), B + 0.35, B + 1.55, 1.5)
        h.dazu("giebelwand", f, G, P, y=B + 1.75, t=0.33, kante=0.06, ersetzt=False)
        h.dazu("zwerchdach", f, G, 6.5, B + 1.75, DA, 0.5)
    h.dazu("walmdach", [(5869.3, 709.9), (5882.0, 700.6), (5873.8, 689.4), (5861.1, 698.7)], B, 6.4, 0.75, DA)
    h.dazu("walmdach", [h.kanten[15][0], h.kanten[15][1], h.kanten[16][1], h.bei(15, 0.0, 3.0)], B - 0.05, 1.5, 0.5, DA)
    h.dazu("kamin", h.bei(18, 9.0, 6.0), 12.0, 16.6, f=18)
    ecklaube(h, [(5865.36, 715.88), (5869.08, 716.83), (5869.78, 714.12), (5866.06, 713.17)], DA, HO)
    return dict(dach=DA, kranz=False)


@V.haus("t53", "FXQe", S4)
def t53(h):
    """Tolkewitzer Straße 53. Foto Tolkewitzer Straße 53.JPG. Rosa Villa mit großen Einzelfenstern auf hohem Sockel, zweigeschossiger Mittelrisalit mit flachem Walmdach.
    ANNAHME: Seiten und Gartenseite"""
    P, ST = "Putz#d08075", "Stein#d3cbbf"
    A = stil(P, [(2.3, 0.55, 2.75), (6.85, 0.55, 1.55)], sockel=2.2, sockelstoff="Putz#c7796e", stein=ST, rahmen="Fensterdunkel", b=1.25)
    g, H = dict(dach="gerade"), 9.5
    tz = dict(b=1.5, teilung="drei", **g)
    aus = dict(steilbis=False)
    abheben(h, 1, 2)
    h.rundum(A, {4: [fenster(1.2, dict(art="tuer", b=1.2, ab=1.2, bis=4.6), None)], 9: [fenster(2.75, tz, None)], 10: [], 11: dict(oben=H, **aus, achsen=[fenster(2.73, tz, dict(doppel=True, b=0.8))]), 12: [], 13: [fenster(2.8, tz, None)], 14: [], 0: dict(achsen=[e(2.1, je={1: dict(art="-")})], **aus), 8: dict(achsen=[e(1.9, je={1: dict(art="-")})], **aus), 20: dict(achsen=[], **aus)})
    h.dazu("walmdach", [(5937.4, 750.4), (5944.6, 765.6), (5955.5, 760.6), (5948.1, 745.4)], 6.95, 2.9, 0.55, "Schiefer", ST)
    h.dazu("zelt", [h.bei(15, 0.0, 1.5)] + h.zug(15, 19) + [h.bei(19, 0.7, 1.5)], 6.99, 0.8, "Schiefer", 0.4)
    h.dazu("kasten", 11, 0.0, 5.47, 0.3, 5.4, 6.3, H)
    vier = [h.bei(11, 0.0), h.bei(11, 5.47), h.bei(11, 5.47, 5.4), h.bei(11, 0.0, 5.4)]
    h.dazu("walmdach", vier, H, 1.2, 0.5, "Schiefer", ST)
    h.dazu("gesims", H - 0.3, 0.26, 0.14, vier + vier[:1])
    h.dazu("gesims", 2.15, 0.18, 0.10)
    h.dazu("gesims", 6.35, 0.16, 0.05)
    for f, L in ((9, 5.67), (11, 5.47), (13, 5.6)):
        y = 9.0 if f == 11 else 6.3
        h.dazu("steinfeld", f, [(0.05, 0.42, 2.4, y), (L - 0.42, L - 0.05, 2.4, y)], ST, 0.03)
    return dict(kranz=False)


@V.haus("t13", "FveJ", S6)
def t13(h):
    """Tolkewitzer Straße 13. Fotos Tolkewitzer Straße 13 08-2012.jpg, Dresden Tolkewitzer Straße 13 (17.6.2.40.090757). Dreigeschossiger Putzbau mit Rundbogenfenstern im Erdgeschoss, neugotischem Giebel und rotem Zahnfries.
    ANNAHME: Seiten zum Hof, Anbau als offene Holzveranda"""
    P, ST = "Putz#dacead", "Stein#c8bea6"
    A = stil(P, [(0.4, 0.75, 2.15, dict(form="rund")), (3.75, 0.55, 1.85), (7.25, 0.5, 1.65)], sockel=0.4, stein=ST, rahmen="Fensterrot", b=0.95, baender=[(3.35, 0.16, 0.08), (7.0, 0.16, 0.08)])
    ax = [0.99 + 1.975 * i for i in range(8)]
    h.rundum(A, {0: [], 2: [e(2.6), e(8.6)], 10: [e(1.9), e(5.8)], 3: [e(x) for x in ax], 4: [fenster(1.05, dict(art="tuer", b=1.2, form="rund", bis=3.0), dict(art="balkon", bb=2.4), {})], 5: [e(1.4)], 6: [], 7: [e(1.6), e(4.7)], 8: [], 9: []})
    h.dazu("gesims", 9.95, 0.24, 0.05, stoff="Klinkerrot")
    h.dazu("eckquader", [3, 4, 5], y0=0.4)
    m = 7.9
    G = [(m - 2.3, 0), (m - 2.3, 1.2), (m - 1.95, 1.45), (m - 0.42, 4.1), (m - 0.42, 4.7), (m, 5.3), (m + 0.42, 4.7), (m + 0.42, 4.1), (m + 1.95, 1.45), (m + 2.3, 1.2), (m + 2.3, 0)]
    h.dazu("giebelwand", 3, G, P, [(m - 1.0, 0.75, 0.35, 2.15, "rund"), (m + 1.0, 0.75, 0.35, 2.15, "rund"), (m, 0.5, 3.0, 3.5, "auge")], first=(m, 3.9), tiefe=6.0, ersetzt=False, kante=0.13)
    for x in (m - 1.0, m + 1.0):
        h.dazu("lunette", 3, x, 10.85 + 2.2, 1.35, 0.42, "Klinkerrot", 0.05)
    for f, x in ((3, 3.4), (3, 12.6), (7, 3.2)):
        h.dazu("dachgaube", f, x, 11.75, b=1.1, h=1.15, t=0.9, giebel=False, stein="Holzrot", rahmen="Fensterrot", tief=2.0)
        h.dazu("bogenkopf", (h.bei(f, 0.0, 0.9), h.bei(f, 6.0, 0.9)), x, 13.1, 0.8, t1=2.4, stoff="Holzrot", stich=0.4)
    h.dazu("laube", 7, 0.3, 6.2, 0.35, 3.4, 2.8, 2, "gitter", dach=("flach", None, 0.4), unterbau="Sockelstein")
    h.dazu("kamin", h.bei(3, 12.4, 6.0), 14.0, 16.4, f=3)
    return {}


@V.haus("t38", "F5YW", S4)
def t38(h):
    """Straßenbahnhof Tolkewitzer Straße 38, Halle. Foto Tolkewitzer Straße 2011-09 013.jpg. Betonwerkstein mit Segmentbogengiebel, Reihen spitz geschlossener Öffnungen und breiter Einfahrt, Oberlichter mit Rautengitter auf dem Tonnendach.
    ANNAHME: Rück- und Nordseite wie die sichtbare Seite, Tiefe der offenen Einfahrt"""
    BE, DU, L, B, T = "Stein#a99f8a", "Glatt#3b3935", h.lang(3), 5.4, 6.18
    A = stil(BE, [(1.0, 0.7, 2.4)], sockel=0.55, sockelstoff="Stein#968e7e", stein=BE)
    abheben(h, 0)
    h.rundum(A, {0: [], 1: dict(oben=T, achsen=[]), 2: [], 3: "weg"})
    r = (L * L / 4 + B * B) / (2 * B)
    bogen = lambda x: B - r + math.sqrt(max(0.0, r * r - (x - L / 2) ** 2))  # noqa: E731
    K = [(L * i / 20, bogen(L * i / 20)) for i in range(21)]
    h.dazu("tonne", 3, 0.0, L, T, B, 0.0, 93.5, "Dach#8f8d86", 0.0, hinten=1)
    for f in (3, 1):
        g = h.lang(f) / L                                                     # die Rückwand ist 1 m kürzer als die Vorderwand
        h.dazu("giebelwand", f, [(x * g, y) for x, y in K], BE, y=T, ersetzt=False, kante=0.30, dicke=0.45, stein=BE)
        for x0, x1, n in ((3.4, 6.1, 4), (6.9, 10.6, 5), (11.4, L - 11.4, 11), (L - 10.6, L - 6.9, 5), (L - 6.1, L - 3.4, 4)):
            h.dazu("spitzreihe", f, x0, x1, n, T + 0.55, lambda x: T + bogen(x) - 0.75, BE, steg=0.24)
    # Einfahrt: offener Vorraum hinter dem Sturz
    h.dazu("kasten", 3, 0.0, L, -0.05, 0.5, 4.75, T + 0.05, BE)
    for x0, x1 in ((0.0, 1.1), (L - 1.1, L)):
        h.dazu("kasten", 3, x0, x1, -0.08, 0.9, -1.2, T, BE)
    h.dazu("kasten", 3, 0.3, L - 0.3, 14.0, 14.3, -1.2, T, DU)
    h.dazu("kasten", 3, 0.3, L - 0.3, 0.5, 14.0, 5.3, 5.5, "Glatt#6d675b")
    for x in (10.6, 21.5):
        for z in (3.5, 9.5):
            h.dazu("kasten", 3, x - 0.3, x + 0.3, z - 0.3, z + 0.3, -1.2, 5.3, BE)
    for x0, x1 in ((0.05, 0.3), (L - 0.3, L - 0.05)):
        h.dazu("kasten", 3, x0, x1, 0.5, 14.0, -1.2, T, "Glatt#6d675b")
    for f in (0, 2):
        M = h.lang(f)
        for i in range(13):
            m = (M - 1.2) * (i + 0.5) / 13 + 0.6
            h.dazu("spitzreihe", f, m - 2.4, m + 2.4, 5, 1.75, 4.35, BE)
            if i:
                h.dazu("kasten", f, m - (M - 1.2) / 26 - 0.3, m - (M - 1.2) / 26 + 0.3, -0.22, 0.0, -1.0, 5.75, BE)
    h.dazu("gesims", T - 0.12, 0.3, 0.32, h.zug(0, 0), BE)
    h.dazu("gesims", T - 0.12, 0.3, 0.32, h.zug(2, 2), BE)
    for z in (17.0, 38.0, 59.0):
        h.dazu("oberlicht", 3, 7.0, L - 7.0, T + bogen(7.0) - 0.05, B - bogen(7.0) + 1.5, z, z + 9.0)
    return dict(dach="Dach#8f8d86", kranz=False)


@V.haus("t38k", ["GWNq", "015q", "FXby"], S4)
def t38k(h):
    """Kopfbau des Straßenbahnhofs. Foto Tolkewitzer Straße 2011-09 013.jpg. Zwei Geschosse aus hellem Bruchstein, breiter flacher Giebel mit Dachüberstand, gekuppelte Fenster, unten verglaste Tore.
    Kleiner Anbau zur Halle mit eigenem Walm nach dem Luftbild. ANNAHME: linkes Drittel spiegelbildlich, Rück- und Seitenfronten, Dachdeckung"""
    BR, BO, DA = "Stein#b9ad92", "Stein#c6bba1", "Schiefer#5f5c59"
    f, T = max(range(len(h.kanten)), key=lambda i: h.lang(i) if abs(h.azimut(*h.f(i)) - 48.5) < 5 else 0), 9.9
    L, m = h.lang(f), h.lang(f) / 2 - 0.92
    abheben(h, 0, 1, 2, y=T, decke="Dachbahn")
    A = stil(BR, [(0.55, 1.1, 2.4), (5.55, 1.05, 2.1)], sockel=0.5, stein=BO, rahmen="Fensterdunkel", b=0.95, baender=[(5.3, 0.22, 0.10)])
    tor, paar = dict(art="tuer", b=2.0, br=0.0, bis=3.75, ab=0.3), dict(doppel=True, b=0.95)
    h.rundum(A, {f: [e(1.55), fenster(m - 3.05, tor, paar), fenster(m, tor, paar), fenster(m + 3.05, tor, paar), e(L - 3.5), e(L - 1.5)], 3: [], 4: [], 5: []}, teil=3.0)
    h.dazu("walmdach", block(h, 4, 0.0, h.lang(4), 3.4), T, 1.5, 0.25, DA)                             # kleiner Anbau zur Halle
    for x in (m - 4.75, m + 4.75):
        h.dazu("kasten", f, x - 0.18, x + 0.18, -0.1, 0.0, -0.6, T + 2.2, BR)
    G = [(0.0, 0.0), (0.0, 0.86), (m, 4.5), (L, 0.0)]
    h.dazu("rueckgiebel", f, [(-1.85, 0.0), (0.0, 0.86), (0.0, 0.0)], T, 1.2, BR, True)
    for i, w in ((f, 17.45), ((f + len(h.kanten) // 2) % len(h.kanten), None)):
        if w:
            h.dazu("giebelwand", i, G, BR, [(m - 0.65, 0.85, 1.4, 2.6), (m + 0.65, 0.85, 1.4, 2.6)], y=T, kante=0.05, ersetzt=False)
            h.dazu("zwerchdach", i, [(-2.45, -0.3), (m, 4.5), (L + 0.6, -0.3)], w, T, DA, 0.6, "Holzbraun")
    h.dazu("rueckgiebel", f, [(-1.85, 0.0), (m, 4.5), (L, 0.0)], T, 17.26, BR)
    return dict(dach=DA, kranz=False)


@V.haus("d12", "DFQt", S4)
def d12(h):
    """Draesekestraße 12. Foto Draesekestraße 12 08-2012.jpg. Zwei Ecktürme mit steilen Schieferhelmen und Kugelspitzen, dazwischen Mansarde mit zwei Giebelgauben, links Volutengiebel.
    ANNAHME: Erdgeschoss und rechte Langseite (hinter Bäumen), Rückseite"""
    P, ST, T = "Putz#dacdaa", "Stein#c3b592", 8.6
    A = stil(P, [(0.95, 0.9, 2.1), (4.9, 0.85, 2.05)], sockel=0.95, stein=ST, rahmen="Fensterrot", b=1.0, baender=[(4.5, 0.24, 0.12)])
    g = dict(dach="gerade")
    lang = [fenster(x, {}, g) for x in (1.6, 4.4, 7.2, 10.0, 12.8, 15.4)]
    abheben(h, *range(len(h.teile)), y=T)
    h.rundum(A, {6: lang, 14: lang, 8: [e(1.28, b=0.85)], 12: [e(1.31, b=0.85)], 10: [fenster(1.35, {}, g), fenster(3.65, {}, g)], 7: [], 9: [], 11: [], 13: []})
    mansarde(h, (0, 1, 2, 3, 4, 5, 6, 10, 14, 15, 16, 17, 18, 19), T, 3.6, 1.35, 0.3)
    for f, m in ((8, 1.28), (12, 1.31)):
        a = h.azimut(*h.f(f))
        h.dazu("turm", h.bei(f, m, 1.35), 1.52, 11.1, seiten=8, y0=T - 0.2, nach=a, reihen=[(9.3, 0.95, 0.7)], wo=(a, a + 45, a - 45), form="rund", stoff=P, stein=ST, kragen=0.3, baender=[(T, 0.25, 0.10), (10.7, 0.35, 0.16)],
               helm=[(1.22, 0.0), (1.0, 0.24), (0.55, 1.6), (0.02, 3.1)], helmstoff="Schiefer", spitze=1.5)
    for x in (1.35, 3.65):
        h.dazu("dachgaube", 10, x, T + 0.45, b=0.95, h=1.45, t=0.25, gesims=True, rahmen="Fensterrot", stein=ST, tief=1.8)
    for f, xs in ((6, (2.2, 13.4)), (14, (3.0, 8.6, 14.0))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.45, b=0.95, h=1.45, t=0.25, gesims=True, rahmen="Fensterrot", stein=ST, tief=1.8)
    m = 8.4
    h.dazu("giebelwand", 6, schweif(m, [(2.1, 0.0), (2.1, 0.7), (1.35, 1.9, -0.25), (1.0, 2.8, 0.25), (0.55, 3.5, -0.2), (0.0, 3.9, 0.25)]), P, [(m, 1.05, 0.55, 2.25)], y=T, first=(m, 3.2), tiefe=4.0, kante=0.13, ersetzt=False)
    h.dazu("kamin", h.bei(6, 5.0, 6.0), 12.0, 14.2, f=6)
    return {}


@V.haus("d5", "BdP8", S4)
def d5(h):
    """Draesekestraße 5. Foto Draesekestraße 5 08-2012.jpg. Eingebautes Mietshaus, vier Achsen und rechts eine höhere Turmachse mit Portal, Segment- und Dreiecksverdachungen und flacher Dachhaube.
    ANNAHME: Hofseite"""
    P, ST, T = "Putz#e2c5a8", "Stein#c2b49a", 12.5
    stueck(h, 0, 7.15)
    A = stil(P, [(0.85, 1.0, 2.1, dict(form="segment")), (5.0, 0.8, 2.05), (8.75, 0.75, 1.95), (12.7, 0.8, 1.7)], sockel=0.85, stein=ST, b=1.0, baender=[(4.65, 0.26, 0.13)])
    ga = dict(dach="gerade")
    abheben(h, *range(len(h.teile)), y=T, decke="Dachbahn")
    h.rundum(A, {0: [fenster(x, {}, {}, {}) for x in (1.0, 2.7, 4.4, 6.1)], 1: dict(oben=16.6, achsen=[fenster(1.36, dict(art="tuer", b=1.35, br=0.0, ab=0.7, bis=3.7), dict(dach="segment"), dict(dach="dreieck"), dict(doppel=True, b=0.62, **ga))], baender=[(4.65, 0.26, 0.13), (12.4, 0.4, 0.22)]),
                 2: None, 3: None, 4: [], 5: [fenster(1.77, {}, {}, {})], 6: None})
    mansarde(h, (0, 2, 5, 6), T, 2.7, 1.15, 1.2)
    p = [h.bei(1, 0.0), h.bei(1, 2.71), h.bei(1, 2.71, 3.6), h.bei(1, 0.0, 3.6)]
    h.dazu("aufbau", [p[1], p[2], p[3], p[0]], 12.0, 16.58, P, innen=4)
    h.dazu("traufe_an", p + p[:1], 16.65, True, 0.36)
    h.dazu("mansarddach", p, 16.7, 1.5, 0.75, 0.0)
    h.dazu("bruestung", [h.bei(1, 0.8, 0.8), h.bei(1, 1.95, 0.8), h.bei(1, 1.95, 2.8), h.bei(1, 0.8, 2.8)], 18.2, "gitter", None, 0.4, geschlossen=True)
    for x in (1.0, 2.7, 4.4, 6.1):
        h.dazu("dachgaube", 0, x, T + 0.4, b=0.85, h=1.35, t=0.2, giebel=False, gesims=True, tief=1.6)
        h.dazu("bogenkopf", 0, x, T + 1.75, 0.68, t1=1.6, stoff=ST, stich=0.3)
    return dict(kranz_ohne=(1,))


@V.haus("sp1", "Dx9Z", S4)
def sp1(h):
    """Spohrstraße 1. Foto Spohrstraße 1 08-2012.jpg. Weiße Villa mit rotem Ziegeldach, Mittelrisalit mit Schweifgiebel und Fächerfeld über dem Drillingsfenster, rechts steinerne Loggien, seitlich zweiter Schweifgiebel und Vordach.
    ANNAHME: Nord- und Ostseite"""
    P, ST, D, T = "Putz#d8cdb6", "Stein#c9b78f", "Dach#8e3c2d", 9.6
    A = stil(P, [(1.5, 0.9, 2.2), (5.6, 0.8, 2.05)], sockel=1.4, stein=ST, b=1.0, baender=[(5.15, 0.24, 0.12)])
    lg = dict(art="loggia", bb=3.4, bis=3.0, brust="baluster", bt=0.4, bogen="gerade")
    abheben(h, *range(len(h.teile)), y=T)
    h.rundum(A, {5: [e(1.6), e(7.8)], 6: [], 7: [fenster(1.6, None, dict(b=0.5, fh=0.8, br=1.2)), fenster(4.4, None, {})], 8: [fenster(2.4, dict(doppel=True, b=1.05), dict(doppel=True, b=0.95))], 9: [],
                 10: [fenster(1.75, {}, None), fenster(4.2, {}, None), fenster(2.96, None, dict(drilling=True, b=0.95))], 11: [], 12: [fenster(2.35, lg, lg)]})
    mansarde(h, (15, 0, 1, 2, 3, 4, 5, 8), T, 4.9, 2.6, 0.7, D)
    m = 2.96
    h.dazu("lunette", 10, m, 8.5, 2.7, 0.95, ST, 0.07)
    G = [(2.95, 0.0), (2.95, 1.9), (1.9, 3.1, -0.3), (1.35, 4.3, 0.2), (0.75, 5.3, -0.3), (0.5, 6.0), (0.32, 6.6), (0.0, 7.0, 0.2)]
    h.dazu("giebelwand", 10, schweif(m, G), P, [(m - 0.5, 0.8, 0.8, 2.5), (m + 0.5, 0.8, 0.8, 2.5), (m, 0.7, 3.9, 4.9)], y=T, first=(m, 4.6), tiefe=5.0, kante=0.16, ersetzt=False)
    for x, y in ((m - 2.75, 1.9), (m + 2.75, 1.9), (m - 1.6, 3.6), (m + 1.6, 3.6), (m, 7.0)):
        h.dazu("knauf", h.bei(10, x, 0.17), T + y, 1.0, ST)
    for x in (0.25, 5.65):
        h.dazu("steinfeld", 10, [(x - 0.2, x + 0.2, y, y + 0.42) for y in (1.6, 2.6, 3.6, 5.6, 6.6, 7.6, 8.6)], ST, 0.05)
    h.dazu("giebelwand", 5, schweif(5.2, [(2.7, 0.0), (2.7, 1.3), (1.8, 2.7, -0.3), (1.2, 4.0, 0.2), (0.5, 5.1, -0.25), (0.0, 5.7, 0.25)]), P, [(4.6, 0.8, 0.9, 2.5, "rund"), (5.8, 0.8, 0.9, 2.5, "rund")], y=T, first=(5.2, 4.4), tiefe=5.0, kante=0.14, ersetzt=False)
    h.dazu("knauf", h.bei(5, 5.2, 0.17), T + 5.7, 0.9, ST)
    h.dazu("dachgaube", 8, 2.4, T + 0.7, b=1.7, h=1.6, t=0.3, doppel=True, giebel=False, gesims=True, stein=ST, tief=2.4)
    h.dazu("dachgaube", 12, 2.35, T + 0.3, b=2.6, h=2.0, t=0.7, doppel=True, giebel=False, gesims=True, stein=ST, tief=2.4)
    h.dazu("bruestung", h.zug(12, 12), T + 0.05, "steindocken", ST, 0.85, einzug=0.1)
    h.dazu("laube", 5, 8.0, 10.2, 1.3, 1.7, 2.6, 1, None, "Holzdunkel", dach=("pult", D, 1.0), unterbau="Sockelstein")
    return dict(dach=D)


@V.haus("sp3", "BLLP", S4)
def sp3(h):
    """Spohrstraße 3. Fotos Spohrstraße 3 08-2012.jpg, Dresden Spohrstraße 3 (17.6.2.40.090296). Große weiße Villa, rotes Mansarddach mit Spitzhelmgauben, Renaissancegiebel über drei Balkonen, runder Eckturm mit rotem Zwiebelhelm, dunkelgrüner Holzvorbau.
    ANNAHME: Nord- und Ostseite"""
    P, ST, D, T = "Putz#d8cfba", "Stein#c6b48d", "Dach#8b3a2c", 9.9
    A = stil(P, [(1.7, 0.9, 2.2), (5.9, 0.75, 2.15)], sockel=1.5, stein=ST, b=1.0)
    bt = dict(art="balkon", doppel=True, b=0.95, bb=2.7, bt=1.0)
    abheben(h, *range(len(h.teile)), y=T)
    h.rundum(A, {6: [e(2.2), e(6.3)], 12: [], 13: [e(1.5), e(4.2)], 14: [e(1.9), e(4.9)], 15: [], 16: [fenster(2.77, dict(drilling=True, b=0.95, br=0.1, fh=2.8), bt)], 17: [], 18: [e(2.0)], 19: "weg", 20: "weg", 21: "weg", 11: [fenster(1.6, {}, {}), fenster(5.2, dict(art="tuer", b=1.3), {})]})
    mansarde(h, (6, 11, 14, 22), T, 5.2, 2.7, 0.5, D)
    h.dazu("mansarddach", ring(h, 0, 22, 23, 24), T, 2.8, 1.1, 0.4, D)
    m = 2.77
    G = [(2.77, 0.0), (2.77, 0.6), (2.2, 0.6), (2.2, 2.9), (1.55, 3.6, -0.3), (1.55, 4.6), (0.95, 5.3, -0.3), (0.95, 6.1), (0.0, 6.9, 0.2)]
    h.dazu("giebelwand", 16, schweif(m, G), P, [(m - 0.55, 0.85, 0.35, 2.55), (m + 0.55, 0.85, 0.35, 2.55), (m - 0.42, 0.6, 3.7, 4.7), (m + 0.42, 0.6, 3.7, 4.7)], y=T, first=(m, 5.2), tiefe=5.5, kante=0.16, ersetzt=False)
    h.dazu("platte", 16, m, 2.7, T + 0.25, tiefe=1.0)
    for x, y in ((0.25, 0.6), (5.3, 0.6), (m - 1.9, 3.2), (m + 1.9, 3.2), (m - 1.25, 5.0), (m + 1.25, 5.0), (m, 6.9)):
        h.dazu("knauf", h.bei(16, x, 0.17), T + y, 0.95, ST)
    h.dazu("arkade", 16, 0.0, 9.2, 0.2, 1.65, 1.9, 3, True, ST, oben="steindocken", unterbau=None, seitlich=0)
    O = h.bei(20, 1.47, 1.55)
    h.dazu("turm", O, 1.62, 12.3, seiten=8, nach=103, reihen=[(2.6, 2.1, 0.7), (6.65, 2.1, 0.7), (10.0, 1.6, 0.65)], wo=(103, 148, 193, 58), stoff=P, stein=ST, baender=[(5.3, 0.3, 0.12), (9.4, 0.4, 0.16), (12.0, 0.3, 0.14)],
           helm=[(1.24, 0.0), (1.05, 0.22), (0.62, 0.75), (0.80, 1.15), (0.72, 1.55), (0.36, 2.0), (0.10, 2.7), (0.02, 3.6)], helmstoff=D, spitze=1.4)
    for f, x in ((14, 1.9), (14, 4.9), (18, 2.0)):
        spitzgaube(h, f, x, T + 1.0, 1.0, 1.5, False, 0.4, 1.9, D, stein=ST)
    h.dazu("dachgaube", 11, 3.5, T + 0.8, b=1.7, h=1.5, t=0.4, doppel=True, gesims=True, stein=ST, tief=2.6)
    h.dazu("laube", 11, 3.7, 6.7, 1.5, 2.2, 2.9, 2, "brett", "Glatt#33473a", dach=("pult", D, 1.1), unterbau="Sockelstein")
    h.dazu("kamin", h.bei(14, 1.5, 7.0), 14.0, 17.0, f=14)
    return dict(dach=D)


@V.haus("hs6", "DMJy", S4)
def hs6(h):
    """Heinrich-Schütz-Straße 6. Foto Heinrich-Schütz-Straße 6 08-2012.jpg. Grauweiße Villa, links drei Achsen, rechts vorgezogenes Feld mit drei Rundbogenfenstern, Kniestock mit kleinen Öffnungen, helles Geländer auf der Traufe.
    ANNAHME: übrige Seiten"""
    P, ST, SK, T = "Putz#d2ccba", "Stein#ccc3aa", "Putz#d9d5c8", 9.94
    A = stil(P, [(1.2, 0.95, 1.95), (5.0, 0.7, 2.0)], sockel=1.1, stein=ST, rahmen="Fensterrot", b=1.0, baender=[(4.85, 0.26, 0.13), (8.55, 0.12, 0.05)])
    ge = dict(dach="gerade")
    li, re = (1.85, 4.0, 6.1), (8.75, 10.2, 11.65)
    h.rundum(A, {4: [fenster(x, {}, ge) for x in li] + [fenster(x, {}, dict(form="rund", fh=2.65)) for x in re], 3: [fenster(x, {}, ge) for x in (2.0, 5.0, 8.1, 11.2, 14.2)], 0: []})
    abheben(h, 0, 1, y=T)
    h.dazu("walmdach", ring(h, 2, 3, 4, 5), T + 0.06, 3.3, 0.42, "Schiefer", ST)
    h.dazu("steinfeld", 4, [(x - 0.45, x + 0.45, 5.22, 5.48) for x in li + re] + [(x - 0.5, x + 0.5, 8.0, 8.25) for x in li], SK, 0.05)
    h.dazu("steinfeld", 4, [(7.3, 7.85, 5.15, 9.25), (12.55, 13.1, 5.15, 9.25), (7.3, 7.85, 1.2, 4.8), (12.55, 13.1, 1.2, 4.8)], ST, 0.07)
    h.dazu("steinfeld", 4, [(7.42, 7.73, 7.0, 8.9), (12.67, 12.98, 7.0, 8.9)], SK, 0.13)
    h.dazu("steinfeld", 4, [(x - 0.26, x + 0.26, 8.82, 9.12) for x in (1.3, 2.4, 3.45, 4.55, 5.55, 6.65)], "Glatt#34383b", 0.03)
    h.dazu("steinfeld", 4, [(8.0, 12.4, 8.85, 9.2)], SK, 0.05)
    e4 = ring(h, 2, 3, 4, 5)
    h.dazu("bruestung", [e4[2], e4[3]], T + 0.1, "gitter", "Fensterweiss", 0.42)
    h.dazu("bruestung", [e4[1], e4[2]], T + 0.1, "gitter", "Fensterweiss", 0.42)
    h.dazu("kamin", h.bei(4, 6.5, 6.5), 12.6, 14.2, f=4, stoff="Putz#cfc9ba")
    return {}


@V.haus("hs8", "DD46", S4)
def hs8(h):
    """Heinrich-Schütz-Straße 8. Foto Heinrich-Schütz-Straße 8 08-2012.jpg. Weiße Villa mit Schiefermansarde und dunkelbrauner zweigeschossiger Holzveranda mit Andreaskreuzen, Dreiecksverdachungen im Erdgeschoss, Eckpilaster.
    ANNAHME: übrige Seiten"""
    P, ST, T, H = "Putz#d6cdb9", "Stein#cbc1a8", 9.2, "Holzdunkel"
    A = stil(P, [(1.3, 0.8, 2.15, dict(dach="dreieck")), (5.35, 0.75, 1.95, dict(dach="gerade"))], sockel=1.2, stein=ST, b=0.98, baender=[(4.95, 0.28, 0.14)])
    k = h.kanten
    p, q = k[6][1], k[12][0]
    abheben(h, *range(len(h.teile)), y=T)
    h.rundum(A, {0: [], 1: [], 2: [], 3: [], 6: [e(1.3), e(3.6), e(5.9)], 7: "weg", 8: "weg", 9: "weg", 10: "weg", 11: "weg", 12: [e(x) for x in (1.6, 4.4, 7.2, 10.0, 12.3)]})
    h.front(p, q, {**A, "oben": T, "achsen": [fenster(2.9, dict(art="tuer", b=1.5, form="rund", bis=3.1), dict(drilling=True, b=1.0, br=0.1, fh=2.5))], "steilbis": False})
    v0 = (p, q)
    mansarde(h, (4, 5, 6, 12), T, 3.0, 1.1, 1.5)
    h.dazu("zelt", [w[0] for w in k[0:4]] + [k[3][1]], T, 0.8, "Schiefer", 0.3)
    h.dazu("laube", v0, 0.9, 4.9, 5.2, 2.5, 3.2, 2, "kreuz", H, dach=("flach", "Dach#9a4a36", 0.3), kragen=False, pfosten=0.2, buege=0.7)
    h.dazu("laube", v0, 0.9, 4.9, 1.2, 2.5, 3.85, 2, None, H, dach=None, pfosten=0.2, buege=0.7, unterbau="Sockelstein")
    h.dazu("bruestung", [h._pkt(v0, x, t) for x, t in ((0.95, 0.0), (0.95, -2.45), (4.85, -2.45), (4.85, 0.0))], 8.75, "kreuz", H, 0.95)
    for x0, x1 in ((0.05, 0.4), (7.1, 7.46)):
        h.dazu("steinfeld", 6, [(x0, x1, 1.3, 4.9), (x0, x1, 5.3, 8.6)], ST, 0.05)
    for x0, x1 in ((0.05, 0.45), (12.85, 13.25)):
        h.dazu("steinfeld", 12, [(x0, x1, 1.3, 4.9), (x0, x1, 5.3, 8.6)], ST, 0.05)
    for f, xs in ((6, (1.3, 3.6, 5.9)), (12, (2.2, 6.6, 11.0)), (5, (2.5, 5.8, 9.0)), (4, (2.5, 7.0))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.5, b=0.9, h=1.45, t=0.2, giebel=False, gesims=True, tief=1.8, stein=ST)
    h.dazu("dachgaube", v0, 2.9, T + 0.35, b=2.2, h=2.0, t=0.3, doppel=True, giebel=False, gesims=True, tief=2.0, stein=ST)
    return {}


@V.haus("m1", "DbiY", S4)
def m1(h):
    """Maystraße 1. Foto Maystraße 1 09-2012.jpg. Apricotfarbenes Eckhaus mit abgeschrägter, dreigeschossiger Ecke, Balkone auf Konsolen, Schiefermansarde.
    ANNAHME: Mitte der Straßenfront (hinter einer Birke), Rückseiten"""
    P, ST, T, TE = "Putz#deb587", "Stein#d6ba95", 8.8, 12.0
    stueck(h, 3, 2.8)
    stueck(h, 1, 9.85)
    A = stil(P, [(0.75, 0.9, 1.95), (4.65, 0.75, 2.15, dict(dach="gerade")), (8.9, 0.65, 1.75)], sockel=0.75, stein=ST, rahmen="Fensterrot", b=1.0, baender=[(4.2, 0.28, 0.14)])
    ba = dict(art="balkon", bb=2.4, bt=1.0, dach="gerade")
    eck = lambda *w: dict(oben=TE, achsen=list(w), baender=[(4.2, 0.28, 0.14), (8.55, 0.3, 0.16)])  # noqa: E731
    abheben(h, 0, y=T)
    h.rundum(A, {1: [e(x) for x in (1.5, 3.6, 5.7, 7.8)], 2: eck(e(1.4)), 3: eck(fenster(1.27, dict(b=1.2), {**ba, "bb": 2.3, "dach": "segment"}, {})), 4: eck(e(1.4)), 5: [e(1.0), e(2.95), e(4.9), e(6.8), fenster(8.9, {}, ba)]})
    h.dazu("mansarddach", ring(h, 0, 1, 3, 5, 6, 7, 8), T, 2.6, 1.05, 1.2)
    k = h.kanten
    E = [k[4][1], h.bei(4, 2.8, 4.2), h.bei(2, 0.0, 4.2), k[2][0], k[3][0], k[4][0]]
    h.dazu("aufbau", E, T - 0.2, TE, P, innen=4)
    h.dazu("traufe_an", E + E[:1], TE + 0.05, True, 0.4)
    h.dazu("zelt", E, TE + 0.1, 0.9, "Schiefer", 0.35)
    for f, xs in ((5, (2.0, 5.4, 8.8)), (1, (2.2, 6.4)), (6, (3.0, 6.5, 10.0))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.6, b=0.9, h=1.3, t=0.35, giebel=False, gesims=True, tief=1.8, stein=ST, rahmen="Fensterrot")
    return dict(kranz_ohne=(2, 3, 4))


@V.haus("m3", "JEAh", S4)
def m3(h):
    """Maystraße 3. Foto Maystraße 3 09-2012.jpg. Zartrosa Villa, davor zweigeschossige gesägte Holzveranda mit weitem Bogen und Giebel, je eine Achse daneben mit Dreiecksverdachung unten und gerader oben, Eckquader.
    ANNAHME: Seiten und Garten. Dachneigung nach dem Foto, das LoD2 ist steiler"""
    P, ST, T, H, DU = "Putz#e1b9aa", "Stein#cfc3a4", 8.99, "Glatt#74492f", "Glatt#4d3122"
    A = stil(P, [(0.95, 0.8, 2.0, dict(dach="dreieck")), (4.6, 0.75, 2.1, dict(dach="gerade"))], sockel=0.9, stein=ST, b=1.0)
    k = h.kanten
    v = (k[1][1], k[5][0])
    L = math.dist(*v)
    abheben(h, 0, y=T)
    h.rundum(A, {1: [e(2.05)], 2: "weg", 3: "weg", 4: "weg", 5: [e(2.3)], 8: [], 0: [e(x) for x in (2.0, 5.3, 8.6, 11.9)], 6: [e(x) for x in (2.0, 5.9, 9.8)]})
    ohne = dict(dach=None, br=0.1, fh=2.6)
    h.front(*v, {**A, "oben": T, "achsen": [fenster(x, ohne, ohne) for x in (L / 2 - 1.15, L / 2 + 1.15)], "steilbis": False})
    h.dazu("walmdach", ring(h, 0, 1, 6, 9), T + 0.05, 2.7, 0.5, "Schiefer", ST)
    m = L / 2
    for y, hoch, bg in ((0.95, 3.35, 1.05), (4.6, 4.35, 2.35)):
        h.dazu("laube", v, m - 2.75, m + 2.75, y, 2.35, hoch, 1, "brett", H, dach=None, buege=bg, pfosten=0.2, kragen=False, unterbau="Klinkerrot" if y < 2 else None)
        for x in (m - 2.2, m + 2.2):
            h.dazu("kasten", v, x - 0.08, x + 0.08, -2.35, -2.19, y, y + hoch - 0.1, H)
            for i in range(4):
                h.dazu("kasten", v, min(x, x + math.copysign(0.45, x - m)), max(x, x + math.copysign(0.45, x - m)), -2.31, -2.23, y + 1.3 + i * (hoch - 1.6) / 3.2, y + 1.42 + i * (hoch - 1.6) / 3.2, H)
    G = [(-0.15, 0.0), (2.8, 2.1), (5.75, 0.0)]
    h.dazu("giebelwand", 3, G, DU, y=8.95, kante=0.05, ersetzt=False, dicke=0.12, fach=[(2.8, 0.0, 2.8, 2.0, 0.16), (1.2, 0.95, 4.4, 0.95, 0.16), (0.2, 0.1, 5.4, 0.1, 0.2), (1.5, 0.1, 2.8, 1.3, 0.12), (4.1, 0.1, 2.8, 1.3, 0.12), (2.1, 0.95, 2.8, 1.75, 0.1), (3.5, 0.95, 2.8, 1.75, 0.1)], holz=H)
    h.dazu("zwerchdach", 3, [(-0.85, -0.5), (2.8, 2.1), (6.45, -0.5)], 7.5, 8.95, "Schiefer", 0.75, H)
    h.dazu("eckquader", [1, 6, 0], y0=0.9)
    h.dazu("kamin", h.bei(6, 5.0, 5.0), 10.8, 13.0, f=6)
    return {}


@V.haus("m4", "ClqN", S4)
def m4(h):
    """Maystraße 4. Foto Maystraße 4 08-2012.jpg. Eingeschossige helle Villa mit hoher Schiefermansarde und Rundgauben, Mittelbau mit Erker, Balkon, drei Bogenfenstern, Segmentgiebel und Aufsatz mit fünf Rundfenstern unter einer Haube.
    ANNAHME: Höhen nach dem Foto (das LoD2 führt den Erker nur als Schräge), Seiten und Garten"""
    P, ST, T = "Putz#d2cbb8", "Stein#d6d0be", 5.6
    A = stil(P, [(1.5, 0.95, 2.2, dict(dach="segment"))], sockel=1.4, stein=ST, b=1.05)
    k = h.kanten
    v = (k[7][1], k[3][0])
    u = (h._pkt(v, 0.1, -0.5), h._pkt(v, math.dist(*v) - 0.1, -0.5))
    L = math.dist(*u)
    m = L / 2
    abheben(h, 0, y=T)
    abheben(h, 1, y=5.2)
    h.rundum(A, {0: [e(1.2, b=0.9)], 10: [e(1.2, b=0.9)], 1: [], 2: [], 8: [], 9: [], 3: [e(1.9)], 7: [e(2.5)], 11: [fenster(2.42, dict(drilling=True, b=1.2, dach="gerade", fh=2.5))], 4: [e(x) for x in (2.2, 6.1, 10.0)], 6: [e(x) for x in (2.2, 6.1, 10.0)]})
    h.front(*u, {**A, "oben": 9.5, "reihen": [dict(y=5.35, stoff=P, br=0.15, fh=2.65, form="rund", dach=None)], "achsen": [e(m - 1.65), e(m), e(m + 1.65)], "steilbis": False})
    h.dazu("mansarddach", ring(h, 3, 4, 5, 6), T, 3.3, 1.3, 1.3)
    B = [u[1], h.bei(u, L, 5.5), h.bei(u, 0.0, 5.5), u[0]]
    h.dazu("aufbau", B, 5.0, 9.5, P, innen=4)
    h.dazu("traufe_an", B + B[:1], 9.55, True, 0.3)
    h.dazu("aufbau", B, 9.5, 11.0, "Schiefer", innen=4)
    h.dazu("giebelwand", u, [(0.0, 0.0), (0.0, 1.45), (L, 1.45), (L, 0.0)], "Holzdunkel", [(m + i * 1.08, 0.72, 0.38, 1.1, "auge") for i in (-2, -1, 0, 1, 2)], y=9.6, kante=0.05, ersetzt=False)
    h.dazu("traufe_an", B + B[:1], 11.1, True, 0.42)
    h.dazu("mansarddach", B, 11.15, 1.5, 1.7, 0.25)
    h.dazu("knauf", np.mean(B, axis=0), 12.8, 1.2, ST)
    h.dazu("lunette", u, m, 8.5, 2.7, 0.85, ST, 0.22)
    h.dazu("aufbau", [k[11][0], k[0][0], k[0][1], k[10][0]], 5.0, 5.25, ST, "Sockelstein")
    h.dazu("bruestung", [k[10][0], k[11][0], k[11][1], k[0][1]], 5.27, "gitter", None, 0.95)
    for f, L_ in ((3, 4.01), (7, 4.45), (4, 12.31), (6, 12.3)):
        fugen(h, f, 1.7, 5.0, "Stein#b9b29f", [(x - 0.75, x + 0.75) for x in {3: (1.9,), 7: (2.5,)}.get(f, (2.2, 6.1, 10.0))], 0.45)
    for f, xs in ((3, (1.9,)), (7, (2.3,)), (4, (2.6, 6.1, 9.6)), (6, (2.6, 6.1, 9.6)), (5, (3.2, 7.2, 11.2))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.75, b=0.95, h=1.35, t=0.3, giebel=False, tief=1.8, stein=ST)
            h.dazu("bogenkopf", f, x, T + 2.05, 0.72, t1=1.7, stoff=ST, stich=0.6)
    return dict(kranz_ohne=(0, 1, 2, 8, 9, 10, 11))


@V.haus("m8", "C3R8", S4)
def m8(h):
    """Maystraße 8. Foto Maystraße 8 08-2012.jpg. Villa aus gelbem Klinker und Sandstein, links Pavillon mit Drillingsfenster und flachem Zeltdach, rechts Turm mit steiler Schieferpyramide, dazwischen Fachwerk, ganz links Anbau mit Balustrade.
    ANNAHME: Garten- und Seitenfronten, Turmhöhe nach dem Foto (im LoD2 gekappt)"""
    K, ST, T, TT = "Klinker#c4975a", "Stein#cdbf9c", 7.4, 10.4
    A = stil(K, [(1.2, 0.8, 2.15), (5.0, 0.75, 1.6)], sockel=1.2, stein=ST, b=0.95, baender=[(4.35, 0.75, 0.10), (3.35, 0.18, 0.05), (1.9, 0.14, 0.04)])
    abheben(h, 0, y=T, decke="Dachbahn")
    abheben(h, 1, y=T, decke="Dachbahn")
    abheben(h, 2, y=4.9)
    abheben(h, 3, y=T, decke="Dachbahn")
    k = h.kanten
    tw = lambda *w: dict(oben=TT, achsen=list(w), reihen=A["reihen"] + [dict(y=8.0, stoff=ST, br=0.55, fh=1.35, b=0.75)], baender=A["baender"] + [(7.7, 0.35, 0.16)])  # noqa: E731
    h.rundum(A, {0: [], 1: [fenster(1.24, None, dict(doppel=True, b=0.7))], 2: [e(1.6)], 3: tw(e(1.47)), 4: tw(e(1.8)), 5: [], 11: [], 13: [e(1.2)], 14: [],
                 15: dict(oben=8.55, achsen=[fenster(2.96, dict(drilling=True, b=1.15, dach="segment"), dict(drilling=True, b=1.15, dach="dreieck"))]), 10: [fenster(x, {}, None) for x in (1.8, 4.3, 6.8, 9.3)]})
    h.dazu("walmdach", ring(h, 1, 2, 7, 12), T, 3.6, 0.45, "Schiefer", ST)
    p = [h.bei(15, 0.0), h.bei(15, 5.92), h.bei(15, 5.92, 5.2), h.bei(15, 0.0, 5.2)]
    h.dazu("aufbau", [p[1], p[2], p[3], p[0]], T - 1.0, 8.55, ST, innen=4)
    h.dazu("walmdach", p, 8.55, 1.75, 0.5, "Schiefer", ST)
    h.dazu("walmdach", [h.bei(13, 0.0), h.bei(13, 2.62), h.bei(13, 2.62, 4.0), h.bei(13, 0.0, 4.0)], T, 1.2, 0.35, "Schiefer", ST)
    h.dazu("gesims", 8.2, 0.3, 0.14, p + p[:1])
    w = [k[3][0], k[3][1], k[4][1], h.bei(3, 0.0, 3.63)]
    h.dazu("aufbau", [w[2], w[3], w[0], w[1]], T - 2.5, TT, ST, innen=3)
    h.dazu("traufe_an", w + w[:1], TT + 0.05, True, 0.36)
    c = np.mean(w, axis=0)
    h.dazu("zelt", [h.bei(6, 0.0), h.bei(6, 5.67), h.bei(6, 5.67, 3.2), h.bei(6, 0.0, 3.2)], T, 1.9, "Schiefer", 0.3, h.bei(6, 2.8, 3.0))
    spitz(h, 3, c, TT + 0.06, [(1.9, 0.0), (1.55, 0.35), (0.03, 4.7)], "Schiefer", 1.0)
    h.dazu("eckquader", [15, 0, 13, 3, 4], ST, y0=1.2)
    for f, L in ((15, 5.92),):
        h.dazu("steinfeld", f, [(0.0, 0.55, 1.2, 8.2), (L - 0.55, L, 1.2, 8.2), (0.8, L - 0.8, 4.4, 5.7)], ST, 0.05)
    h.dazu("aufbau", [h.bei(10, 0.0, -0.02), h.bei(10, h.lang(10) + 0.02, -0.02), h.bei(11, h.lang(11), -0.02), h.bei(10, 0.0, 1.8)], 4.7, 4.95, ST, "Dachbahn")
    h.dazu("bruestung", [h.bei(10, 0.1, 1.7), h.bei(10, 0.1, 0.1), h.bei(10, 10.95, 0.1), h.bei(11, 1.7, 0.1)], 4.97, "steindocken", ST, 0.85)
    h.dazu("steinfeld", 1, [(0.0, 0.45, 5.2, 7.2), (2.05, 2.48, 5.2, 7.2)], "Putz#cbbfa6", 0.02)
    h.dazu("steinfeld", 1, [(x - 0.08, x + 0.08, 5.2, 7.2) for x in (0.08, 0.45, 2.03, 2.4)] + [(0.0, 2.48, y, y + 0.15) for y in (5.2, 7.1)], "Holzrot", 0.05)
    h.dazu("kamin", h.bei(15, 5.0, 6.5), 9.5, 11.8, f=15, stoff="Schiefer")
    return dict(kranz_ohne=(0, 3, 4, 10, 11, 13, 14, 15))


KLINKER25, KLINKER27, HELL = "Klinker#a4523a", "Klinker#b05a37", "Stein#cdbd97"


@V.haus("j25", "GTQR", S4)
def j25(h):
    """Jüngststraße 25. Foto Jüngststraße 25 09-2012.jpg. Roter Klinker mit Sandsteinquadern, Giebelrisalit mit eingezogenen Flanken und Aufsatz, Doppelfenster, hohe Schiefermansarde.
    ANNAHME: Garten- und Seitenfronten. Traufe nach dem Foto, das LoD2 gibt die Mansardkante als Traufe an"""
    K, ST, T = KLINKER25, HELL, 8.9
    A = stil(K, [(1.5, 0.8, 2.1), (5.3, 0.75, 2.1)], sockel=1.4, stein=ST, b=1.0, baender=[(4.85, 0.28, 0.12), (8.15, 0.3, 0.06)])
    do = dict(doppel=True, b=0.9)
    abheben(h, 0, y=T)
    h.rundum(A, {0: [], 1: [], 2: [e(1.8)], 3: [], 4: [fenster(2.56, dict(dach="gerade", **do), do)], 5: [], 6: [fenster(1.9, dict(dach="dreieck"), {})], 8: [], 10: [], 13: [], 15: [], 17: [], 19: []})
    h.dazu("mansarddach", ring(h, 6, 7, 12, 16), T, 4.0, 1.55, 1.2)
    h.dazu("mansarddach", [h.bei(9, 0.0), h.bei(9, 5.96), h.bei(9, 5.96, 5.0), h.bei(9, 0.0, 5.0)], T, 3.6, 1.4, 0.1)
    h.dazu("zelt", [h.kanten[18][1], h.kanten[0][0], h.kanten[1][0], h.kanten[2][0]], T, 1.6, "Schiefer", 0.4)
    m = 2.56
    h.dazu("giebelwand", 4, schweif(m, [(2.56, 0.0), (2.56, 0.45), (1.75, 1.7, -0.22), (0.62, 4.2, -0.12), (0.62, 4.6), (0.42, 4.6), (0.42, 5.4), (0.0, 5.6, 0.2)]), K, [(m - 0.5, 0.8, 0.85, 2.45), (m + 0.5, 0.8, 0.85, 2.45)], y=T, first=(m, 4.0), tiefe=5.0, kante=0.24, ersetzt=False, stein=ST)
    h.dazu("steinfeld", 4, [(m - 0.62, m + 0.62, T + 4.35, T + 5.3)], ST, 0.12)
    h.dazu("lunette", 4, m, 8.3, 1.3, 0.75, ST, 0.12)
    h.dazu("eckquader", [4, 5, 2, 7, 12, 16], ST, y0=1.4)
    for f, x in ((6, 1.9), (6, 4.0), (2, 1.8), (7, 3.0), (12, 3.0), (12, 6.2), (12, 9.4), (16, 3.4)):
        h.dazu("dachgaube", f, x, T + 0.75, b=0.9, h=1.4, t=0.35, giebel=False, tief=1.8, stein="Schiefer")
    h.dazu("platte", 7, 3.1, 2.8, 5.35, tiefe=1.2)
    h.dazu("kamin", h.bei(6, 3.0, 7.0), 13.0, 15.6, f=6)
    return {}


@V.haus("j27", "Hbs8", S4)
def j27(h):
    """Jüngststraße 27. Foto Jüngststraße 27 09-2012.jpg. Oranger Klinker mit Sandsteingliederung, Erker mit steinernem Balkon, darüber Bogentür und schmaler Giebel mit Pfeileraufsatz, gekuppelte Fenster, Schiefermansarde mit Gauben.
    ANNAHME: Garten- und Seitenfronten"""
    K, ST, T = KLINKER27, HELL, 8.7
    A = stil(K, [(1.6, 0.8, 2.0), (5.2, 0.75, 2.05)], sockel=1.5, sockelstoff="Stein#b9ab86", stein=ST, b=1.0, baender=[(4.65, 0.26, 0.12), (3.9, 0.2, 0.04), (7.9, 0.34, 0.06)])
    do, g = dict(doppel=True, b=0.9), dict(dach="gerade")
    k = h.kanten
    v = (k[1][1], k[5][0])
    L = math.dist(*v)
    m = L / 2
    erk = lambda *w: dict(oben=4.75, reihen=A["reihen"][:1], baender=[(3.9, 0.2, 0.04), (4.4, 0.35, 0.16)], achsen=list(w))  # noqa: E731
    abheben(h, 0, y=T)
    h.rundum(A, {1: [fenster(2.1, do, {**do, **g})], 2: erk(), 3: erk(fenster(1.6, dict(doppel=True, b=0.95, form="rund", fh=2.2))), 4: erk(), 5: [fenster(2.3, do, {**do, **g})], 7: [], 9: [], 10: [], 11: []})
    h.front(*v, {**A, "oben": T, "achsen": [fenster(m, None, dict(doppel=True, b=0.8, form="rund", br=0.05, fh=2.55))], "steilbis": False})
    h.dazu("aufbau", [k[2][0], k[3][0], k[4][0], k[5][0]], 4.5, 4.78, ST, "Sockelstein")
    h.dazu("bruestung", [k[2][0], k[3][0], k[4][0], k[5][0]], 4.8, "mauer", ST, 0.75)
    h.dazu("mansarddach", ring(h, 0, 5, 8, 12), T, 3.0, 1.45, 0.15)
    h.dazu("mansarddach", [h.bei(6, 0.0), h.bei(6, 5.94), h.bei(6, 5.94, 5.0), h.bei(6, 0.0, 5.0)], T, 3.0, 1.45, 0.1)
    h.dazu("kasten", 10, 0.0, 3.6, -1.9, 0.0, T - 0.3, T - 0.02, ST)
    h.dazu("giebelwand", v, schweif(m, [(1.95, 0.0), (1.95, 0.55), (1.3, 1.5, -0.2), (0.5, 3.4, -0.1), (0.5, 3.7), (0.34, 3.7), (0.34, 4.6), (0.0, 4.75, 0.2)]), K, [(m, 0.95, 0.7, 2.1)], y=T, first=(m, 3.2), tiefe=5.0, kante=0.22, ersetzt=False, stein=ST)
    h.dazu("steinfeld", v, [(m - 0.5, m + 0.5, T + 3.45, T + 4.5)], ST, 0.12)
    h.dazu("lunette", v, m, T + 2.45, 0.95, 0.6, ST, 0.08)
    h.dazu("lunette", v, m, 8.0, 2.0, 0.6, ST, 0.10)
    h.dazu("gesims", T - 0.42, 0.42, 0.22, [k[2][0], k[5][0]])
    for x in (m - 1.95, m + 1.95):
        h.dazu("knauf", h.bei(v, x, 0.17), T + 0.55, 0.9, ST)
        h.dazu("steinfeld", v, [(x - 0.2, x + 0.2, y, y + 0.4) for y in (5.3, 6.2, 7.1)], ST, 0.04)
    h.dazu("eckquader", [1, 6, 12, 13], ST, y0=1.5)
    for f, x, b, d_ in ((1, 2.1, 0.95, False), (5, 2.3, 1.7, True), (6, 3.0, 0.95, False), (8, 3.6, 1.7, True), (12, 3.0, 0.95, False), (12, 7.4, 0.95, False), (0, 6.0, 0.95, False)):
        h.dazu("dachgaube", f, x, T + 0.7, b=b, h=1.35, t=0.3, giebel=False, gesims=True, doppel=d_, tief=1.8, stein=ST)
    h.dazu("kamin", h.bei(5, 3.0, 6.0), 11.5, 13.6, f=5)
    return dict(kranz_ohne=(2, 3, 4))


@V.haus("m5", "H5iL", S4)
def m5(h):
    """Maystraße 5. Foto Maystraße 5 09-2012.jpg. Weiße Villa mit zurückgesetztem, verschiefertem Dachgeschoss unter flachem Dach, Doppelachse mit Dreiecksverdachungen, rechts zweigeschossig verglaste Loggia, links Türmchen mit spitzem Helm.
    ANNAHME: Garten- und Nordostseite, Fenster des Dachgeschosses"""
    P, ST, T, TT = "Putz#cbcbc7", "Stein#c2bda9", 9.4, 9.75
    dr, g = dict(dach="dreieck"), dict(dach="gerade")
    A = stil(P, [(1.3, 0.85, 2.1), (5.25, 0.8, 2.15)], sockel=1.2, stein=ST, b=1.0, baender=[(4.75, 0.26, 0.10)])
    h.teile[1]["eave"] = TT + h.ref - h.teile[1]["ref"]
    abheben(h, 0, y=T)
    tu = lambda *w: dict(oben=TT, achsen=list(w))  # noqa: E731
    lo = dict(drilling=True, b=1.0, br=0.55, fh=2.45, gw=0.12)
    h.rundum(A, {0: [e(2.4)], 1: tu(), 2: tu(), 3: tu(e(1.37)), 4: tu(), 5: tu(), 6: [e(2.6)], 7: [fenster(2.6, dr, g)], 8: [], 9: [fenster(2.0, dr, g), fenster(4.3, dr, g), fenster(8.75, lo, lo)]})
    for x in (6.95, 7.95, 9.5, 10.5):
        h.dazu("steinfeld", 9, [(x - 0.13, x + 0.13, y, y + 2.75) for y in (1.7, 5.6)], ST, 0.09)
    h.dazu("steinfeld", 9, [(6.7, 10.75, y, y + 0.3) for y in (4.45, 8.35)] + [(6.7, 10.75, y, y + 0.2) for y in (1.5, 5.4)], ST, 0.12)
    h.dazu("steinfeld", 9, [(0.0, 0.35, 1.3, 9.1), (6.3, 6.65, 1.3, 9.1)], "Putz#c4c4bf", 0.05)
    for x in (2.0, 4.3):
        laeden(h, 9, [x], 2.2, 4.25, 1.0, "Gittergrau", 0.46)
    R = ring(h, 6, 9, 10, 11)
    I = innen(R, 1.25)
    h.dazu("aufbau", I, T - 0.1, 11.3, "Schiefer")
    h.dazu("walmdach", R, 11.3, 2.2, 0.12, "Schiefer#8b9296", "Gittergrau")
    h.dazu("untersicht", R, 11.28, "Gittergrau")
    for i, xs in ((1, (2.6, 6.0, 10.0)), (0, (4.5,)), (2, (4.0, 9.0))):
        f = (I[i], I[(i + 1) % 4])
        h.dazu("steinfeld", f, [(x - 0.75, x + 0.75, T + 0.55, T + 1.55) for x in xs], "Fensterweiss", 0.04)
        h.dazu("steinfeld", f, [(x + a - 0.3, x + a + 0.3, T + 0.65, T + 1.45) for x in xs for a in (-0.35, 0.35)], "Glatt#3a4046", 0.06)
    J = innen(R, 0.25)
    h.dazu("bruestung", J + J[:1], T + 0.35, "gitter", "Gittergrau", 0.55, 0.0)
    return dict(kranz_ohne=(1, 2, 3, 4, 5))


@V.haus("m6", "I4Wv", S4)
def m6(h):
    """Maystraße 6. Foto Maystraße 6 08-2012.jpg. Landhaus mit hohem, unten ausschwingendem Giebel zur Straße über einem polygonalen Vorbau, seitlich niedrige Trauffronten mit weißen Klappläden, unten Bogenfenster.
    ANNAHME: linke Hälfte der Straßenfront (hinter Bäumen) wie die rechte, übrige Seiten. Der Giebel fehlt im LoD2 und folgt dem Foto"""
    P, D, T = "Putz#cdcfc0", "Dach#96685a", 7.43
    A = stil(P, [(1.0, 0.8, 1.75, dict(form="rund")), (4.35, 0.85, 1.55)], sockel=0.9, stein="Putz#d2d2c8", b=1.1, baender=[(3.95, 0.16, 0.05)])
    s = dict(b=0.72)
    h.rundum(A, {0: [e(0.86, je={0: s, 1: s})], 1: [e(2.3)], 13: [e(2.45)], 14: [e(0.83, je={0: s, 1: s})], 15: [e(1.26)], 2: [e(2.3), e(5.0), e(7.6)], 12: [e(2.0), e(5.0), e(7.8)]})
    laeden(h, 1, [2.3], 5.2, 6.75, 1.1, "Fensterweiss", 0.5)
    laeden(h, 13, [2.45], 5.2, 6.75, 1.1, "Fensterweiss", 0.5)
    k = h.kanten
    v, m = (k[13][0], k[1][1]), 7.25
    G = schweif(m, [(4.3, 0.0), (3.3, 0.95, -0.25), (0.0, 6.5)])
    h.dazu("giebelwand", v, G, P, [(m - 1.0, 0.85, 0.75, 2.1), (m + 1.0, 0.85, 0.75, 2.1), (m, 0.6, 3.5, 4.4)], y=T, first=(m, 6.2), tiefe=6.0, kante=0.14, ersetzt=False, t=-0.12, stein="Fensterweiss")
    for x in (m - 1.0, m + 1.0):
        h.dazu("steinfeld", v, [(x + a - 0.2, x + a + 0.2, T + 0.75, T + 2.1) for a in (-0.68, 0.68)], "Fensterweiss", 0.17)
    h.dazu("aufbau", [k[14][0], k[15][0], k[0][0], k[1][0]], T - 0.15, T + 0.12, "Putz#d2d2c8", "Schiefer")
    for a, b in ((0.0, 3.0), (11.5, 14.45)):
        h.dazu("klebdach", [h._pkt(v, a, 0.0), h._pkt(v, b, 0.0)], T + 0.15, 1.05, 1.25, D, "Fensterweiss")
    return dict(dach=D, dachloch=[(v, 4.4, 10.1, 0.25)], kranz=False)


@V.haus("m11", "Ic4P", S4)
def m11(h):
    """Maystraße 11. Foto Maystraße 11 09-2012.jpg. Heller Putzbau mit weit überstehendem dunklem Holzdach, über den Fenstern des Kniestocks kleine Bogengiebel, in der Mitte ein großer mit Drillingsfenstern unter Dreiecksverdachungen.
    ANNAHME: rechter Teil des Erdgeschosses (hinter Büschen), Garten- und Südostseite"""
    P, ST, T, H = "Putz#cfcdc6", "Stein#aaa088", 10.6, "Holzdunkel"
    A = stil(P, [(1.1, 0.85, 2.15, dict(dach="gerade")), (4.95, 0.85, 2.2), (8.35, 0.45, 1.35, dict(form="segment", b=0.85))], sockel=1.0, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(8.1, 0.16, 0.06)])
    dl = dict(drilling=True, b=0.78, dach="dreieck")
    h.rundum(A, {0: [e(3.2), e(6.4), e(9.7)], 1: [e(2.35), fenster(7.3, dl, dl, dict(b=1.0, fh=1.85, form="rund"))], 2: [], 3: [e(2.3)], 4: [], 5: [], 6: [fenster(2.35, dict(drilling=True, b=1.0), None, None)], 7: []})
    for f, a, b in ((0, 0.0, 13.08), (1, 0.0, 1.0), (1, 3.7, 4.55), (1, 10.05, 10.19), (3, 0.0, 1.05), (3, 3.55, 4.65), (8, 0.0, 7.99), (9, 0.0, 14.82)):
        h.dazu("klebdach", [h._pkt(f, a - (0.7 if a == 0 and f != 3 else 0.0), 0.0), h._pkt(f, b + (0.7 if (f, b) in ((0, 13.08), (3, 4.65), (8, 7.99), (9, 14.82)) else 0.0), 0.0)], T - 0.3, 0.72, 0.36, "Schiefer", H)
    for f, m, b, hh, t in ((1, 2.35, 1.35, 0.95, 3.0), (1, 7.3, 2.75, 1.75, 5.0), (3, 2.3, 1.25, 0.9, 3.0)):
        h.dazu("giebelwand", f, bogen(m, b, hh), P, [], y=T - 0.05, kante=0.02, ersetzt=False, dicke=0.2, t=-0.05)
        h.dazu("zwerchdach", f, [(m - b - 0.3, -0.32)] + bogen(m, b, hh)[1:-1] + [(m + b + 0.3, -0.32)], t, T, "Schiefer", 0.6, H)
    for x in (0.55, 4.15, 4.75, 9.85):
        h.dazu("kasten", 1, x - 0.07, x + 0.07, -0.5, 0.0, T - 0.75, T - 0.05, H)
    return dict(kranz=False)


@V.haus("m17", "JcoJ", S4)
def m17(h):
    """Maystraße 17. Foto Maystraße 17 09-2012.jpg. Schmaler Putzbau mit Kranzgesims und zwei Fensterachsen mit geraden Verdachungen, rechts anschließend zweigeschossige verglaste Veranda aus rotbraunem Holz mit grünen Oberlichtern.
    ANNAHME: Garten- und Südostseite"""
    P, ST, T, H = "Putz#c6c9bf", "Stein#b8ae95", 8.45, "Glatt#6a3437"
    stueck(h, 1, 6.0)
    A = stil(P, [(1.0, 0.85, 2.0, dict(dach="gerade")), (4.75, 0.85, 2.1, dict(dach="gerade"))], sockel=0.9, stein=ST, b=1.0, baender=[(4.35, 0.14, 0.05)])
    abheben(h, 0, 1, 2, y=T)                                                  # Teil 2 steht in der Karte als 4 m hoher Kasten auf dem Dach, das Luftbild zeigt dort durchgehendes Dach
    ve = lambda *x: dict(oben=T, wandstoff=H, sockelstoff=H, baender=[], achsen=[fenster(a, dict(b=0.86, br=0.7, fh=2.25, dach=None), dict(b=0.86, br=0.75, fh=2.2, dach=None), gewaende=None) for a in x])  # noqa: E731
    h.rundum(A, {0: [e(2.2), e(5.6), e(9.0), e(12.2)], 1: [e(2.05), e(4.3)], 2: ve(0.62, 1.73, 2.84), 3: ve(), 4: ve(), 6: [e(1.8), e(4.4)], 7: []})
    for y in (3.35, 7.0):
        h.dazu("steinfeld", 2, [(x - 0.38, x + 0.38, y, y + 0.42) for x in (0.62, 1.73, 2.84)], "Glatt#7f9470", 0.02)
    for y in (3.32, 6.97):
        h.dazu("steinfeld", 2, [(x - 0.42, x + 0.42, y, y + 0.05) for x in (0.62, 1.73, 2.84)], "Fensterweiss", 0.04)
    h.dazu("steinfeld", 2, [(x - 0.06, x + 0.06, 0.9, 7.9) for x in (0.06, 1.17, 2.28, 3.4)] + [(0.0, 3.46, 4.2, 4.4)], H, 0.06)
    h.dazu("steinfeld", 2, [(0.0, 3.46, 7.65, 8.05)], "Holzdunkel", 0.25)
    h.dazu("walmdach", ring(h, 0, 1, 5, 8), T + 0.1, 2.0, 0.35, "Schiefer", ST)
    h.dazu("gesims", T - 0.5, 0.5, 0.2, h.zug(0, 1), ST)
    for x, t in ((1.6, 3.2), (4.6, 4.4)):
        h.dazu("kamin", h.bei(1, x, t), 9.0, 11.2, f=1)
    return {}


@V.haus("m21", "IDC0", S4)
def m21(h):
    """Maystraße 21. Foto Maystraße 21 09-2012.jpg. Rotes Eckhaus mit Schieferdach: zur Hofmannstraße ein zweigeschossiger Giebelrisalit mit rundbogigen Fenstern im Erdgeschoss, daneben niedrige Traufseiten, Giebelwand zur Maystraße.
    ANNAHME: Lage nach Denkmalpunkt und Umriss, linker Teil der Front und Gartenseiten"""
    P, ST, T, TR = "Putz#c1765e", "Stein#c3b698", 6.21, 8.35
    A = stil(P, [(1.35, 0.65, 2.35, dict(form="rund")), (5.25, 0.75, 1.75, dict(dach="gerade"))], sockel=1.2, sockelstoff="Putz#aa6a5a", stein=ST, b=1.0)
    og = dict(dach="gerade")
    h.rundum(A, {1: [e(2.0)], 3: dict(oben=TR, achsen=[fenster(1.35, {}, og), fenster(3.98, {}, og)]), 5: [fenster(1.85, dict(dach="gerade"), None)], 2: dict(oben=TR, achsen=[]), 4: dict(oben=TR, achsen=[]),
                 6: [fenster(2.6, {}, {}), fenster(5.45, {}, {}), fenster(8.3, {}, {})]})
    risalit(h, 3, 0.0, 5.33, 5.6, T - 0.6, TR, P, "Schiefer")
    m = 2.665
    G = [(0.0, 0.0), (m, 2.15), (5.33, 0.0)]
    h.dazu("giebelwand", 3, G, P, [], y=TR, kante=0.05, ersetzt=False)
    h.dazu("lunette", 3, m, TR + 1.15, 0.34, 0.17, "Glatt#6e3a30", 0.03)
    h.dazu("zwerchdach", 3, [(-0.45, -0.36), (m, 2.15), (5.78, -0.36)], 5.6, TR, "Schiefer", 0.45, ST)
    h.dazu("steinfeld", 3, [(0.35, 4.98, TR - 0.32, TR - 0.12)], ST, 0.06)
    for f, L in ((1, 3.75), (3, 5.33), (5, 3.73)):
        h.dazu("steinfeld", f, [(x - 0.4, x + 0.4, 0.45, 0.85) for x in ((1.35, 3.98) if f == 3 else (L / 2,))], "Glatt#4a3a36", 0.02)
    return dict(dach="Schiefer", kranz_ohne=(2, 3, 4))


@V.haus("m30", "CXHk", S4)
def m30(h):
    """Maystraße 30. Foto Maystraße 30 09-2012.jpg. Kleine helle Villa: links Pavillon mit breitem Dachüberstand, Drillings- und Doppelfenster, rechts zurückgesetzter Flügel, am Pavillon links Holzbalkon über einer Laube.
    Schriftzug weggelassen. ANNAHME: Gartenseiten"""
    P, ST, T, H = "Putz#cccbc4", "Stein#b9ae90", 6.65, "Holzdunkel"
    A = stil(P, [(0.7, 0.75, 1.7), (3.95, 0.75, 1.6)], sockel=0.7, stein=ST, rahmen="Fensterdunkel", b=0.95, baender=[(3.45, 0.13, 0.05)])
    abheben(h, 0, y=T)
    tu = dict(art="tuer", b=1.0, bis=2.75)
    h.rundum(A, {0: [], 1: dict(oben=T + 0.45, achsen=[fenster(2.65, dict(doppel=True, b=1.0), dict(b=1.75, teilung="drei"))]), 2: dict(oben=T + 0.45, achsen=[]), 3: [e(2.1), fenster(5.75, {}, None)],
                 12: [fenster(3.3, tu, dict(b=0.95, br=0.05, fh=2.3))], 4: [e(2.0), e(5.8)], 10: [e(2.5)]})
    p = risalit(h, 1, 0.0, 5.28, 5.0, T - 0.6, T + 0.45, P)
    h.dazu("walmdach", ring(h, 3, 4, 7, 10), T, 2.75, 0.35, "Schiefer", ST)
    h.dazu("walmdach", p, T + 0.45, 1.05, 0.85, "Schiefer", H)
    for x in (0.18, 5.1):
        h.dazu("steinfeld", 1, [(x - 0.18, x + 0.18, 4.0, T + 0.2)], ST, 0.05)
    h.dazu("steinfeld", 1, [(0.4, 4.9, 3.6, 3.68), (0.4, 4.9, 4.1, 4.18)], ST, 0.05)
    h.dazu("laube", 12, 1.6, 4.95, 0.7, 2.0, 2.75, 1, None, "Fensterweiss", dach=None, kragen=False, pfosten=0.26, unterbau="Sockelstein")
    h.dazu("laube", 12, 1.6, 4.95, 3.7, 2.0, 2.6, 2, "kreuz", H, dach=None, pfosten=0.02, buege=0.0, kragen=False)
    h.dazu("kamin", h.bei(3, 1.0, 3.6), 8.2, 10.4, f=3, stoff="Schiefer")
    h.dazu("kamin", h.bei(1, 1.2, 3.8), 7.6, 9.2, f=1, stoff="Schiefer")
    return dict(kranz_ohne=(1, 2))


@V.haus("m25", ["I4JT", "000856"], S4)
def m25(h):
    """Maystraße 25. Foto 2023-12-24-Dresden-Maystraße-1.jpg, dazu das Luftbild der Stadt. Kleines mintgrünes Wohnhaus mit steilem rotem Ziegeldach, links ein vorgezogener Dachteil mit flacherer Neigung über einem auskragenden Obergeschoss
    mit dunkel verkleideter Wange, rechts Holzbalkon mit Bretterbrüstung vor breiter Fenstertür, eingerollte Markise unter der Traufe, fensterloser Giebel nach Südosten mit Pfettenköpfen, zwei dunkle Schornsteine mit gewölbten Blechhauben.
    ANNAHME: Erdgeschoss zur Straße (hinter der Hecke), Haustür und Pfosten unter dem auskragenden Teil, Nordwestgiebel, Gartenseite (die Schleppgaube dort folgt Traufe und Schatten im Luftbild)"""
    P, H, D, T = "Putz#c3ccb6", "Holzdunkel", "Dach#a04a34", 5.3
    abheben(h, 0, 1, y=T)
    stueck(h, 5, 10.1)
    G, N = h.lang(3), h.lang(4)                                               # Straßenfront des rechten Teils, Tiefe des Hauses
    fi, dk = N / 2, 0.16
    F, k0, m1, m2 = 9.74, 1.67, 0.53, 0.55                                    # Firsthöhe, Knick zur flacheren Fläche, deren Neigung vorn und hinten
    yk, tk = T + k0, fi + 1.9
    vorn, hinten = lambda a: yk - (k0 - a) * m1, lambda a: F - 1.9 - (a - tk) * m2  # noqa: E731
    A = stil(P, [(0.35, 0.85, 1.35, dict(gw=0.05)), (2.95, 0.85, 1.3, dict(gw=0.05))], sockel=0.35, sockelstoff="Putz#8f9088", stein="Putz#d6d9cd", rahmen="Holzbraun", b=1.1)
    tuer = dict(art="tuer", b=1.0, bis=2.42, tuer="Holzbraun", gewaende=None)
    L1, NW = h.lang(1), h.lang(0)
    glatt = dict(gewaende=None)
    h.rundum(A, {0: [fenster(3.0, dict(b=0.8, fh=0.9, br=1.25), dict(b=1.0))],
                 1: dict(oben=2.75, achsen=[fenster(1.0, dict(b=0.75, fh=0.9, br=1.2), None), fenster(2.35, tuer, None)]), 2: dict(oben=2.75, achsen=[]),
                 3: [fenster(1.7, {}, dict(b=1.0)), fenster(4.0, {}, None), fenster(6.4, dict(b=1.9, teilung="drei"), dict(b=2.35, br=0.06, fh=1.98, teilung="drei", **glatt)), fenster(8.55, dict(b=1.1), dict(b=0.8, br=0.7, fh=1.34, teilung="hoch", **glatt))],
                 4: [], 5: dict(oben=hinten(N) + 0.05, achsen=[e(1.8), fenster(4.4, dict(b=1.7, teilung="drei"), {}), e(6.9), fenster(9.0, dict(b=0.8), dict(b=0.8))]), 6: [fenster(1.7, {}, dict(fh=1.2))]})
    # Giebel: rechts bis zur Schleppgaube, links bis zum vorgezogenen Dachteil
    h.dazu("giebelwand", 4, [(0.0, 0.0), (fi, F - T), (tk, F - 1.9 - T), (N, hinten(N) - T), (N, 0.0)], P, [], y=T, kante=0.0, ersetzt=False)
    x0 = -L1
    lk = lambda a: N - a                                                      # Tiefe a hinter der Straßenfront -> Meter auf der Nordwestseite  # noqa: E731
    h.dazu("giebelwand", 0, [(0.0, 0.0), (lk(fi), F - T), (lk(k0), k0), (NW, vorn(N - NW) - T), (NW, 0.0)], P, [(lk(fi), 0.9, 1.2, 2.2)], y=T, kante=0.0, ersetzt=False)
    # auskragendes Obergeschoss links
    v, uk, W = -1.25, 2.75, h._pkt
    a, b = W(3, x0, v), W(3, 0.0, v)
    h.front(a, b, {**A, "oben": vorn(v) + 0.02, "sockel": 3.0, "sockelstoff": P, "reihen": [dict(y=3.0, stoff=P, br=0.75, fh=1.35, gw=0.05)], "achsen": [e(L1 / 2, b=1.7, teilung="drei")], "steilbis": False})
    h.dazu("flaechig", 0, [[(NW, uk), (lk(v), uk), (lk(v), vorn(v)), (NW, vorn(N - NW))]], P)
    wange = (W(3, 0.0, 0.0), W(3, 0.0, 1.0))
    h.dazu("flaechig", wange, [[(v, uk), (0.0, uk), (0.0, T), (v, vorn(v))], [(0.0, T), (k0, yk), (v, vorn(v))]], H)
    h.dazu("flaechig", wange, [[(x, max(uk, T + x if x > 0 else uk)), (x + 0.045, max(uk, T + x if x > 0 else uk)), (x + 0.045, vorn(x + 0.045)), (x, vorn(x))] for x in [v + 0.18 * i for i in range(1, 14)] if x < k0 - 0.3], H, -0.022, nur_=0)
    h.dazu("untersicht", [a, b, W(3, 0.0, 1.0), W(3, x0, 1.0)], uk, H)
    h.dazu("kasten", 3, x0, 0.02, v - 0.03, v + 0.13, uk - 0.2, uk + 0.02, H)
    for x in (x0 + 0.12, -0.14):
        h.dazu("kasten", 3, x - 0.08, x + 0.08, v + 0.02, v + 0.18, -0.4, uk - 0.1, H)
        h.dazu("fest", [W(3, x - 0.1, v), W(3, x + 0.1, v), W(3, x + 0.1, v + 0.2), W(3, x - 0.1, v + 0.2)], -0.4, uk)
    # rückwärtige Wange der Schleppgaube
    h.dazu("flaechig", 0, [[(lk(tk), F - 1.9), (lk(N), hinten(N)), (lk(N), F - (N - fi))]], "Schiefer", L1)
    # Dachflächen
    r, l, f1 = G + 0.32, x0 - 0.28, (fi, F)
    h.dazu("dachplatte", 3, 0.0, r, (-0.25, T - 0.25), f1, D, H, dk, True, (False, True))
    h.dazu("dachplatte", 3, l, 0.0, (k0, yk), f1, D, H, dk, False, (True, False))
    h.dazu("dachplatte", 3, l, 0.14, (v - 0.33, vorn(v - 0.33)), (k0, yk), D, H, dk, True)
    h.dazu("dachplatte", 3, l, 0.0, (N + 0.3, F - (N + 0.3 - fi)), f1, D, H, dk, True, (True, False))
    h.dazu("dachplatte", 3, 0.0, r, (tk, F - 1.9), f1, D, H, dk, False, (False, True))
    h.dazu("dachplatte", 3, -0.14, r, (N + 0.35, hinten(N + 0.35)), (tk, F - 1.9), D, H, dk, True)
    h.dazu("firstziegel", 3, l - 0.03, r + 0.03, fi, F + dk + 0.02, D)
    for t, y in ((0.06, T - 0.02), (2.25, T + 2.2), (fi, F - 0.04), (tk + 0.3, F - 2.12)):   # Pfettenköpfe an beiden Giebeln
        h.dazu("kasten", 4, t - 0.09, t + 0.09, -0.26, 0.1, y - 0.2, y, H)
        h.dazu("kasten", 0, lk(t) - 0.09, lk(t) + 0.09, -0.24, 0.1, y - 0.2, y, H)
    # Balkon, Markise, Fallrohre
    bx, bt, by = 4.75, 1.7, 2.92
    h.dazu("kasten", 3, bx, G + 0.06, -bt, 0.0, by - 0.2, by, H)
    h.dazu("brettbruestung", 3, [(bx + 0.02, 0.0), (bx + 0.02, -bt), (G + 0.04, -bt), (G + 0.04, 0.0)], by, 1.0, H)
    for x in (bx + 0.15, G - 0.1):
        h.dazu("kasten", 3, x - 0.07, x + 0.07, -bt + 0.06, -bt + 0.2, -0.4, by - 0.1, H)
        h.dazu("fest", [W(3, x - 0.09, -bt + 0.04), W(3, x + 0.09, -bt + 0.04), W(3, x + 0.09, -bt + 0.22), W(3, x - 0.09, -bt + 0.22)], -0.4, by)
    h.dazu("kasten", 3, 5.1, G - 0.15, -0.17, 0.0, T - 0.33, T - 0.19, "Glatt#c9cac6", fern=False)
    h.dazu("kasten", 3, 5.15, G - 0.2, -0.2, -0.05, T - 0.37, T - 0.33, "Glatt#5b5e60", fern=False)
    h.dazu("fallrohr", 3, 0.22, T - 0.2, 0.3)
    h.dazu("fallrohr", 5, 0.25, hinten(N) - 0.1, 0.35)
    # Schornsteine, Dachfenster, Tritte
    for x, hh in ((1.0, 10.35), (6.3, 10.7)):
        o = W(3, x, fi - 0.35)
        h.dazu("kamin", o, 8.9, hh, b=0.95, t=0.62, stoff="Schiefer", f=3, kopf="Blech")
        h.dazu("blechhaube", o, hh + 0.1, 0.8, 1.05, 0.24, 3)
    y = lambda t: T + t + dk  # noqa: E731
    h.dazu("dachluke", 3, 4.8, 0.85, (1.35, y(1.35)), (2.45, y(2.45)))
    for x, t in ((-1.7, 3.1), (-1.7, 3.7), (5.6, 3.3)):
        h.dazu("kasten", 3, x - 0.2, x + 0.2, t - 0.16, t + 0.1, y(t) + 0.03, y(t) + 0.06, "Glatt#4a2f28", fern=False)
        h.dazu("kasten", 3, x - 0.03, x + 0.03, t - 0.04, t + 0.04, y(t) - 0.1, y(t) + 0.03, "Glatt#4a2f28", fern=False)
    return dict(dach=D, kranz=False, grate=False, tuer=[(1, 2.35, 0.0)])


@V.haus("m25g", "00085I", S4)
def m25g(h):
    """Garage der Maystraße 25. Grundriss und Höhe aus dem LoD2, Luftbild der Stadt. Niedriger Putzbau mit Flachdach, Tor zur gepflasterten Einfahrt.
    ANNAHME: Tor, Tür und Fenster zum Garten, Farbe wie das Wohnhaus"""
    P, T = "Putz#c3ccb6", 2.5
    abheben(h, 0, y=T, decke="Dachbahn")
    A = stil(P, [(0.1, 1.15, 0.65)], sockel=0.25, sockelstoff="Putz#8f9088", stein="Putz#d6d9cd", rahmen="Holzbraun", b=1.0)
    m = h.lang(2) / 2
    h.rundum(A, {0: [], 1: [], 2: [e(m, je={0: dict(art="loch", b=2.5, o=oeffnung(m, 2.5, 0.04, 2.14), bau=garagentor())})],
                 3: [fenster(1.6, dict(art="tuer", b=0.9, bis=2.1, tuer="Holzbraun", gewaende=None)), e(4.6)], 4: []})
    R = [k[0] for k in h.kanten]
    h.dazu("traufe_blech", R, T)
    h.dazu("fallrohr", 3, 0.2, T - 0.05, 0.1)
    h.tueren = lambda wege: []                                                # die Zufahrt steht in raum/zufahrt.py, kein Gartenweg
    return dict(kranz=False, grate=False)


@V.haus("d15", "BK3l", S4)
def d15(h):
    """Draesekestraße 15. Fotos Drasekestraße Dresden 2020-04-06.jpg, Draesekestraße Dresden 2020-04-19 .jpg, dazu das Luftbild der Stadt. Fast weißes, spiegelgleiches Mietshaus zwischen zwei Nachbarn: beiderseits enge Fensterpaare, in der Mitte drei Achsen
    auf leicht vortretendem Mittelteil mit der Haustür, im ersten Obergeschoss drei kleine Dreiecksgiebel mit dunkler Abdeckung, kräftiges verkröpftes Hauptgesims unter dem vollen Dachgeschoss, Fallrohre in den beiden Winkeln, flaches helles Blechdach zwischen Brandmauern.
    ANNAHME: Erdgeschoss links und rechts der Tür (hinter der Hecke), Hofseite"""
    P, ST, T, TH, vor_ = "Putz#dcdcd5", "Putz#e4e3dc", 13.7, 13.3, 0.28
    stueck(h, 0, 3.6, 9.59)
    h.traufen({(0, 2): T}, TH)
    h.traufen({5: 13.07, 6: 13.07, 7: 13.07})
    A = stil(P, [(0.95, 0.85, 1.8), (4.05, 0.8, 1.85), (7.2, 0.8, 1.8), (10.75, 0.72, 1.45)], sockel=0.95, sockelstoff="Putz#a3a39c", stein=ST, b=0.92, rahmen="Fensterweiss", tuer="Holzdunkel")
    paar = dict(b=0.86)
    ohne = dict(gewaende=None)
    h.rundum(A, {0: [e(1.05, **paar), e(2.2, **paar)], 1: "weg", 2: [e(1.4, **paar), e(2.55, **paar)], 3: None, 4: [e(1.3), e(3.2)], 5: [], 6: [fenster(1.2, dict(art="tuer", b=1.0, bis=3.0), ohne, ohne, ohne), e(3.2, b=0.8)], 7: [], 8: [e(2.0, b=1.1)], 9: None})
    W = (h.bei(1, 0.0, -vor_), h._pkt(1, h.lang(1), -vor_))
    L = math.dist(*W)
    mitte = (L / 2 - 1.8, L / 2, L / 2 + 1.8)
    h.front(*W, {**A, "oben": T + 0.06, "steilbis": False, "achsen": [e(mitte[0]), fenster(L / 2, dict(art="tuer", b=1.35, ab=0.75, bis=3.75, gw=0.14), {}, {}, {}), e(mitte[2])]})
    for f, x in ((0, h.lang(0)), (2, 0.0)):                                   # Laibungen des Mittelteils
        p, q = h._pkt(f, x, 0.0), h._pkt(f, x, -vor_)
        h.dazu("flaechig", (p, q) if f == 0 else (q, p), [[(0.0, -0.5), (vor_, -0.5), (vor_, 0.95), (0.0, 0.95)]], "Putz#a3a39c")
        h.dazu("flaechig", (p, q) if f == 0 else (q, p), [[(0.0, 0.95), (vor_, 0.95), (vor_, T), (0.0, T)]], P)
    zug = [h.kanten[0][0], h.kanten[0][1], *W, h.kanten[2][0], h.kanten[2][1]]
    h.dazu("traufe_an", zug, 10.72, False, 0.40, 0.72, ST, rinne=False)       # Hauptgesims mit Blechabdeckung
    h.dazu("gesimsdach", zug, 10.73, 0.42, 0.24, "Schiefer")
    h.dazu("traufe_an", zug, T, False, 0.42, 0.42, ST)
    for x in mitte:
        h.dazu("spitzverdachung", W, x, 1.32, 7.12, 0.46, 0.36, ST, "Schiefer")
    h.dazu("gesims", 4.0, 0.12, 0.05, zug, ST)
    for f, x in ((0, h.lang(0) - 0.13), (2, 0.13)):
        h.dazu("fallrohr", f, x, T + 0.02, 0.44, t=-0.1, r=0.055, stoff="Blech")
    h.dazu("treppe", W, L / 2, 1.9, 0.75, 4)
    h.dazu("kasten", W, L / 2 + 0.99, L / 2 + 1.11, -0.14, 0.0, 2.85, 3.07, "Eisengrau", fern=False)
    for f in (3, 9):                                                          # Brandmauern über dem Dach, hell abgedeckt
        n_ = h.lang(f)
        k = [(0.0, T), (n_ / 2, 15.5), (n_, TH)] if f == 3 else [(0.0, TH), (n_ / 2, 15.5), (n_, T)]
        for (xa, ya), (xb, yb) in zip(k, k[1:]):
            h.dazu("schraege", f, xa, xb, ya - 0.2, yb - 0.2, 0.42, 0.26, P, "Blech")
    for x in (2.5, 9.87):
        h.dazu("kamin", h.bei(0, x, 5.9) if x < 3.6 else h._pkt(0, x, 5.9), 14.6, 16.7, b=0.62, t=0.5, f=0)
    return dict(dach="Blech", kranz_ohne=(0, 1, 2), rueckwand=P)


@V.haus("j12", "DzND", S4)
def j12(h):
    """Jüngststraße 12. Foto Jüngststraße 12 08-2012.jpg. Pfirsichfarbene Villa mit dreigeschossigen Ecken unter flachem Dach (gekuppelte Rundbogenfenster), dazwischen verschieferte Mansarde, rechts Risalit mit Balkon.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, TE = "Putz#d9ac8b", "Stein#d3c8b2", 8.35, 11.05
    stueck(h, 6, 4.9)
    stueck(h, 5, 8.6)
    dr, g, pa = dict(dach="dreieck"), dict(dach="gerade"), dict(doppel=True, b=0.72, form="rund", br=0.75, fh=1.45)
    A = stil(P, [(1.1, 0.85, 2.05), (4.75, 0.85, 2.1)], sockel=1.0, stein=ST, b=1.0, baender=[(4.3, 0.26, 0.12)])
    og = lambda stoff: A["reihen"] + [dict(y=8.6, stoff=stoff, br=0.7, fh=1.5)]  # noqa: E731
    ecke = lambda *w: dict(oben=TE, reihen=og(P), baender=A["baender"] + [(8.2, 0.42, 0.24)], achsen=list(w))  # noqa: E731
    mans = lambda *w: dict(oben=TE, reihen=og("Schiefer"), baender=A["baender"] + [(8.2, 0.42, 0.24)], achsen=list(w))  # noqa: E731
    do = dict(doppel=True, b=0.75)
    abheben(h, 0, 1, y=TE, decke="Dachbahn")
    h.rundum(A, {5: mans(e(1.9), e(5.6)), 6: ecke(fenster(2.2, {}, g, pa)), 7: ecke(fenster(2.5, {}, g, pa)), 8: mans(fenster(1.35, {}, dr, None), fenster(3.3, {}, dr, None), fenster(2.33, None, None, do)), 9: ecke(),
                 10: ecke(fenster(2.2, dict(b=1.1, br=0.1, fh=2.75), dict(b=1.1, br=0.05, fh=2.85, dach="gerade"), pa)), 11: mans(e(2.0), e(5.0), e(8.0), e(11.0)), 0: mans(e(2.5)), 4: mans(e(1.9))})
    h.dazu("platte", 10, 2.2, 2.5, 4.75, "baluster", 1.0, ST)
    for x in (1.9, 5.6):
        h.dazu("dachgaube", 5, x, 9.0, b=0.95, h=1.55, t=-0.25, giebel=False, gesims=True, tief=0.6, stein=ST)
    h.dazu("dachgaube", 8, 1.2, 11.9, b=1.9, h=1.0, t=1.8, doppel=True, giebel=False, gesims=True, tief=2.0)
    h.dazu("walmdach", ring(h, 0, 5, 10, 11), TE + 0.1, 2.7, 0.5, "Schiefer", ST)
    return {}


@V.haus("j14", "Hfqx", S4)
def j14(h):
    """Jüngststraße 14. Foto Jüngststraße 14 08-2012.jpg. Eckhaus mit dreigeschossigem, abgeschrägtem Kopf, Balkon über der Ladentür, dunkelbraune Gliederung auf hellgrauer Wand, seitlich rote Mansarde mit Gauben.
    Ladenschilder weggelassen. ANNAHME: Hofseiten"""
    P, ST, T, TE, D = "Putz#c2c2bc", "Stein#776c60", 8.35, 12.1, "Dach#7c4540"
    stueck(h, 12, 3.3)
    stueck(h, 10, 6.0)
    BR = "Glatt#574b43"
    A = stil(P, [(1.0, 0.85, 2.1), (4.75, 0.85, 2.1, dict(dach="gerade"))], sockel=1.0, stein=ST, rahmen="Fensterrot", b=0.95)
    dr = dict(dach="dreieck")
    eck = lambda *w: dict(oben=TE, reihen=A["reihen"] + [dict(y=8.75, stoff=P, br=0.75, fh=1.75)], achsen=list(w))  # noqa: E731
    sch = dict(b=1.55, br=0.35, fh=2.55)
    abheben(h, 0, y=T, decke="Dachbahn")
    h.rundum(A, {10: [e(1.6), e(4.3)], 11: eck(fenster(1.75, sch, dr, {})), 12: eck(fenster(1.295, dict(art="tuer", b=1.2, bis=3.7, ab=0.45), dict(art="balkon", bb=2.35, bt=0.95, dach="dreieck"), dict(b=1.0))), 13: eck(fenster(1.6, sch, dr, {})),
                 14: [e(1.1), e(2.5), e(4.9), e(6.3), fenster(10.3, dict(b=1.1), dict(art="balkon", bb=2.4, bt=0.95, dach="dreieck"))]})
    h.dazu("treppe", 12, 1.295, 2.3, 0.45, 3)
    h.dazu("gesims", 4.25, 0.32, 0.08, None, BR)
    h.dazu("gesims", 8.3, 0.4, 0.14, h.zug(11, 13), BR)
    k = h.kanten
    h.dazu("mansarddach", ring(h, 4, 9, 10, 12, 14), T, 2.5, 1.0, 1.1, D)
    h.dazu("aufbau", block(h, 7, 0.0, 6.17, 2.6), T - 0.1, T + 0.12, ST)
    E = [k[13][1], h.bei(13, 3.3, 4.4), h.bei(11, 0.0, 4.4), k[11][0], k[12][0], k[13][0]]
    h.dazu("aufbau", E, T - 0.2, TE, P, innen=4)
    h.dazu("traufe_an", E + E[:1], TE + 0.05, True, 0.42)
    h.dazu("zelt", E, TE + 0.1, 1.0, D, 0.4)
    for f, xs in ((10, (1.6, 4.3)), (14, (10.4,)), (9, (2.0, 5.0))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.55, b=0.95, h=1.55, t=0.15, giebel=f == 14, gesims=True, tief=1.7, stein=P, rahmen="Fensterrot")
    for x in (1.8, 5.6):
        h.dazu("dachgaube", 14, x, T + 0.55, b=1.8, h=1.55, t=0.15, doppel=True, giebel=False, gesims=True, tief=1.7, stein=P, rahmen="Fensterrot")
    h.dazu("kamin", h.bei(12, 1.3, 5.2), 11.5, 14.4, f=12)
    return dict(kranz_ohne=(11, 12, 13))


@V.haus("j17", "H5WJ", S4)
def j17(h):
    """Jüngststraße 17. Foto Jüngststraße 17 09-2012.jpg. Langes hellgelbes Mietshaus mit dreigeschossigen Endrisaliten unter Schweifgiebeln, dazwischen fünf Achsen mit abwechselnden Verdachungen und Schiefermansarde.
    ANNAHME: linker Risalit wie der rechte, Hof- und Gartenseiten"""
    P, ST, T, TE = "Putz#d3cca8", "Stein#c8c4ae", 8.5, 12.1
    stueck(h, 2, 4.8)
    stueck(h, 1, 4.3, 14.45)
    A = stil(P, [(1.2, 0.8, 2.1), (4.8, 0.7, 2.0, dict(dach="gerade"))], sockel=1.1, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(4.4, 0.26, 0.12)])
    dr = dict(dach="dreieck")
    ri = lambda *w: dict(oben=TE, reihen=A["reihen"] + [dict(y=8.8, stoff=P, br=0.75, fh=1.75)], baender=A["baender"] + [(8.1, 0.4, 0.16)], achsen=list(w))  # noqa: E731
    abheben(h, 0, y=T)
    n = len(h.kanten)
    h.rundum(A, {0: ri(), 1: ri(fenster(2.15, {}, dr, {})), 2: [fenster(x, {}, dr if i % 2 else {}) for i, x in enumerate((1.15, 3.1, 5.07, 7.05, 9.0))],
                 3: ri(fenster(2.15, dict(b=2.0, br=0.1, fh=2.9, teilung="drei"), dr, {})), 4: ri(fenster(2.4, {}, dict(dach="gerade"), {})), 5: [e(1.9)], **{i: [] for i in (7, 8, 10, 11, 16, 18)}})
    f16, f14, f11, f10, f3 = n - 1, n - 3, 14, 13, 6
    q = h.f(f16)
    h.dazu("mansarddach", ring(h, 0, 2, 5, f3, f16), T, 3.0, 1.2, 0.0, "Schiefer", "Dachbahn")
    h.dazu("mansarddach", ring(h, 12, f10, f11, f14), T, 3.03, 1.2, 0.0, "Schiefer", "Dachbahn")
    a, b, c, d_ = [schnitt(h.f(0), q), schnitt(h.f(2), h.f(0))], schnitt(h.f(2), h.f(9)), schnitt(h.f(f11), h.f(9)), schnitt(h.f(f11), q)
    h.dazu("mansarddach", [d_, *a, b, c], T, 3.06, 1.2, 0.0, "Schiefer", "Dachbahn")
    for f in (1, 3):
        p = risalit(h, f, 0.0, 4.3, 4.8, T - 0.2, TE, P)
        h.dazu("traufe_an", p + p[:1], TE + 0.05, True, 0.32)
        h.dazu("walmdach", p, TE + 0.1, 1.5, 0.1, "Schiefer", ST)
        G = [(1.95, 0.0), (1.95, 0.7), (1.35, 1.5, -0.25), (1.05, 2.5, 0.1), (0.8, 2.9, -0.1), (0.0, 3.6, 0.35)]
        h.dazu("giebelwand", f, schweif(2.15, G), P, [(2.15, 0.8, 0.75, 1.9)], y=TE + 0.1, first=(2.15, 2.6), tiefe=2.6, kante=0.16, ersetzt=False, stein=ST)
        for x in (0.25, 4.05):
            h.dazu("knauf", h.bei(f, x, 0.17), TE + 0.8, 1.0, ST)
        h.dazu("knauf", h.bei(f, 2.15, 0.17), TE + 3.65, 0.9, ST)
    for x in (1.15, 3.1, 5.07, 7.05, 9.0):
        h.dazu("dachgaube", 2, x, T + 0.5, b=0.95, h=1.6, t=0.15, giebel=False, gesims=True, tief=1.8, stein=P, rahmen="Fensterdunkel")
    for x in (2.5, 6.0, 9.5):
        h.dazu("dachgaube", f16, x, T + 0.5, b=0.95, h=1.6, t=0.15, giebel=False, gesims=True, tief=1.8, stein=P, rahmen="Fensterdunkel")
    h.dazu("kamin", h.bei(3, 3.0, 6.0), 11.0, 13.6, f=3)
    return dict(kranz_ohne=(0, 1, 3, 4))


@V.haus("j22", "HDGE", S4)
def j22(h):
    """Jüngststraße 22. Foto Jüngststraße 22 08-2012.jpg. Mietshaus mit breitem Giebel zur Straße, oben braunes Fachwerk mit Fenstergruppe, links verglaste rotbraune Holzveranda, rechts offene Holzbalkone, kleines Vordach über dem Eingang.
    ANNAHME: linke Veranda oben (hinter dem Baum), Seiten- und Hoffronten"""
    P, H, D, T = "Putz#ccc6b8", "Glatt#74363a", "Dach#a3573e", 12.3
    A = stil(P, [(1.2, 0.8, 2.15), (4.85, 0.8, 2.2), (8.5, 0.85, 1.9)], sockel=1.0, stein="Stein#c9b898", rahmen="Fensterrot", b=1.1)
    vg = lambda *x: dict(wandstoff=H, sockelstoff=H, achsen=[fenster(a, *[dict(b=1.45, br=0.75, fh=2.0, teilung="drei", gewaende=None)] * 3) for a in x])  # noqa: E731
    k = h.kanten
    q = h._pkt(29, 13.55, 0.0)
    h.rundum(A, {26: vg(), 27: vg(1.0, 2.75), 28: vg(), 29: [fenster(1.7, {}, {}, dict(doppel=True, b=0.8)), fenster(4.9, dict(art="tuer", b=1.15, bis=3.4, ab=0.8), {}, {}), fenster(8.0, {}, {}, dict(drilling=True, b=0.6))],
                 30: "weg", 31: "weg", 32: "weg", 33: []})
    h.front(k[29][1], q, {**A, "oben": T, "achsen": [fenster(1.9, *[dict(b=1.6, br=0.05, fh=2.6, teilung="drei")] * 3)], "steilbis": False})
    h.front(q, k[33][0], {**A, "oben": T, "achsen": [], "steilbis": False})     # Rückseite der Loggia bis zur Seitenwand
    v = (k[29][1], q)
    for y in (1.2, 4.85, 8.5):
        h.dazu("laube", v, 0.05, 3.75, y, 1.6, 3.4, 2, "docken", H, dach=("flach", D, 0.25) if y > 8 else None, pfosten=0.17, buege=0.7 if y < 8 else 0.4, kragen=False, unterbau="Sockelstein" if y < 2 else None, fern=y > 2)
    m = 4.855
    G = [(0.0, 0.0), (m, 5.6), (9.71, 0.0)]
    F = [(0.6, 0.55, 9.1, 0.55), (2.3, 2.45, 7.4, 2.45)] + [(x, 0.6, x, 5.6 - abs(x - m) * 1.153 - 0.1) for x in (1.2, 2.2, 3.2, 4.0, 5.7, 6.5, 7.5, 8.5)]
    h.dazu("giebelwand", 29, G, P, [(m + a, 0.55, 1.0, 2.2) for a in (-1.2, -0.4, 0.4, 1.2)], y=T, first=(m, 5.5), tiefe=6.0, fach=F, holz="Glatt#7b5a48", kante=0.05, stein="Glatt#7b5a48")
    h.dazu("zwerchdach", 29, [(-0.45, -0.52), (m, 5.6), (10.16, -0.52)], 6.0, T, D, 0.35, "Glatt#7b5a48")
    h.dazu("treppe", 29, 4.9, 1.7, 0.8, 4, fern=False)
    h.dazu("walmdach", [h._pkt(29, 3.8, -1.3), h._pkt(29, 6.0, -1.3), h._pkt(29, 6.0, 0.6), h._pkt(29, 3.8, 0.6)], 3.75, 1.1, 0.15, D, "Holzbraun", fern=False)
    for x in (3.95, 5.85):
        h.dazu("kasten", 29, x - 0.17, x + 0.17, -1.2, -0.85, 0.0, 3.8, P, fern=False)
    return dict(dach=D)


@V.haus("j24", "GcXt", S4)
def j24(h):
    """Jüngststraße 24. Foto Jüngststraße 24 08-2012.jpg. Weißes Mietshaus mit großem Schweifgiebel, links Vorbau mit gemauertem Bogen, darüber offene rotbraune Holzloggia, rechts Fachwerkerker im Dachgeschoss, rote Ziegelmansarde.
    ANNAHME: Seiten- und Hoffronten"""
    P, H, D, T = "Putz#cecdc9", "Glatt#7d3438", "Dach#a25446", 8.75
    A = stil(P, [(1.1, 0.8, 2.05), (4.8, 0.75, 2.05)], sockel=1.0, stein="Putz#c6c3b8", b=1.1)
    abheben(h, 0, 1, 2, 3, y=T, decke="Dachbahn")
    lg = dict(art="loggia", bt=0.3, brust=None)
    rs = dict(form="rund", b=1.25)
    h.rundum(A, {19: [fenster(2.3, dict(b=3.3, br=0.75, fh=2.75, form="segment", teilung="drei"), {**lg, "bb": 3.95, "bis": 2.95, "bogen": "gerade"})], 20: [], 21: [fenster(2.2, rs, dict(drilling=True, b=0.7))], 22: [],
                 23: [fenster(1.42, dict(b=0.8), dict(b=1.2))], 24: [], 16: [e(1.6), e(4.1), e(6.6)], 2: [e(1.7), e(4.2), e(6.7)], 25: [fenster(2.0, rs, dict(drilling=True, b=0.62))], 26: [], 27: [e(1.8), e(4.6)]})
    h.dazu("mansarddach", ring(h, 4, 9, 18, 25), T, 5.6, 2.7, 0.0, D, "Dachbahn")
    h.dazu("mansarddach", block(h, 19, 0.0, 4.59, 4.2), T, 3.7, 1.5, 0.9, D)
    for f, L in ((16, 8.19), (2, 8.42)):
        w = schweif(L / 2, [(L / 2, 0.0), (L / 2, 2.8), (L / 2 - 0.8, 3.8, -0.3), (2.0, 6.0, -0.1), (1.0, 7.1, 0.25), (0.0, 7.45, 0.2)])
        h.dazu("giebelwand", f, w, P, [(L / 2 + a, 1.0, 0.9, 2.5) for a in (-2.4, 0.0, 2.4)] + [(L / 2, 1.3, 4.4, 5.6, "segment")], y=T, first=(L / 2, 6.8), tiefe=4.0, kante=0.14, ersetzt=False, stein="Putz#c6c3b8")
        h.dazu("rueckgiebel", f, [(L / 2 - 0.9, 5.4), (L / 2, 6.8), (L / 2 + 0.9, 5.4)], T, 3.97, D)
    h.dazu("steinfeld", 19, [(0.0, 4.59, 7.85, 8.3)], H, 0.12)
    h.dazu("kasten", 19, 0.1, 4.5, -0.37, 0.05, 4.5, 5.78, H)
    h.dazu("steinfeld", 19, [(x - 0.11, x + 0.11, 5.7, 7.9) for x in (0.11, 1.55, 3.05, 4.48)], H, 0.12)
    h.dazu("steinfeld", 19, [(0.1, 4.5, 5.64, 5.8), (0.1, 4.5, 4.5, 4.66)], "Glatt#5f282b", 0.41)
    v, m = (h.kanten[21][0], h._pkt(21, 6.9, 0.0)), 3.45
    G = schweif(m, [(3.5, 0.0), (3.5, 3.6), (2.7, 4.5, -0.3), (1.7, 6.6, -0.1), (0.9, 7.7, 0.25), (0.0, 8.05, 0.2)])
    h.dazu("giebelwand", v, G, P, [(1.55, 0.95, 0.65, 2.75, "rund"), (2.75, 0.95, 0.65, 2.75, "rund"), (5.35, 0.9, 1.0, 2.75, "rund"), (m, 1.6, 4.9, 6.1, "segment")], y=T, first=(m, 7.4), tiefe=5.0, kante=0.14, ersetzt=False, stein="Putz#c6c3b8", t=-0.05)
    h.dazu("rueckgiebel", v, [(m - 1.0, 5.4), (m, 7.4), (m + 1.0, 5.4)], T, 4.97, D)
    h.dazu("platte", v, 2.15, 3.4, T + 0.35, "gitter", 0.8)
    h.dazu("klebdach", [h.kanten[23][0], h.kanten[23][1]], T - 0.15, 0.7, 0.6, D)
    h.dazu("zwerchhaus", 25, 0.15, 3.85, T, T + 3.0, [(2.0, 1.7, T + 0.75, T + 2.2)], "walm", 0.8, 3.0, P, D, t=-0.35)
    h.dazu("steinfeld", (h._pkt(25, 0.0, -0.35), h._pkt(25, 4.0, -0.35)), [(x - 0.07, x + 0.07, T + 0.05, T + 2.95) for x in (0.25, 1.05, 2.95, 3.75)] + [(0.15, 3.85, y, y + 0.14) for y in (T, T + 0.6, T + 2.25, T + 2.82)], H, 0.05)
    for f, x in ((19, 2.3), (27, 1.8)):
        h.dazu("dachgaube", f, x, T + 0.8, b=1.2, h=1.5, t=0.35, giebel=True, tief=2.6, stoff=H, stein=H)
    return dict(dach=D)


@V.haus("sf3", "JTcG", S4)
def sf3(h):
    """Schaufußstraße 3. Foto Schaufußstraße 3 08-2012.jpg. Cremefarbene Villa mit rotem Mansarddach, Fachwerkgiebel unter weit überstehendem Schwebedach mit Balkon, rechts zweigeschossige offene Holzloggia.
    ANNAHME: Fenster unter dem Giebel (hinter dem Baum), Garten- und Seitenfronten"""
    P, ST, T, H, D = "Putz#d2caae", "Stein#c3b48c", 9.5, "Holzdunkel", "Dach#a5533a"
    A = stil(P, [(1.25, 0.85, 2.15), (5.2, 0.8, 2.15)], sockel=1.1, stein=ST, b=1.0)
    abheben(h, 0, 1, y=T)
    lo = dict(b=1.15, br=0.05, fh=2.75)
    do = dict(doppel=True, b=0.8)
    h.rundum(A, {0: [e(2.6), e(6.2), e(9.4), e(12.8)], 1: [e(2.6, b=0.85)], 3: [fenster(2.5, do, do)], 5: [fenster(1.5, lo, lo), fenster(3.9, lo, lo)], 6: [e(2.0), e(5.4), e(8.8), e(12.2)], 7: [e(2.2), e(5.8), e(9.4), e(13.0)]})
    R = ring(h, 0, 1, 6, 7)
    h.dazu("mansarddach", R, T, 3.9, 2.4, 0.0, D, "Dachbahn")
    h.dazu("klebdach", R, T - 0.4, 0.9, 0.8, D, H, True)
    h.dazu("untersicht", block(h, 5, 0.0, 5.46, -1.75), T - 0.24, H)
    for y, hh in ((1.25, 3.8), (5.2, 4.1)):
        h.dazu("laube", 5, 0.05, 5.42, y, 1.7, hh, 2, "docken", H, dach=None, pfosten=0.17, buege=0.85, kragen=False, unterbau=P if y < 2 else None, fern=y > 2)
    G = [(0.0, 0.0), (0.0, 0.9), (0.9, 2.7), (1.9, 3.9), (2.5, 4.3), (3.1, 3.9), (4.1, 2.7), (5.0, 0.9), (5.0, 0.0)]
    F = [(0.0, 0.2, 5.0, 0.2), (0.35, 1.45, 4.65, 1.45), (0.95, 2.65, 4.05, 2.65)] + [(x, 0.2, x, z) for x, z in ((0.7, 2.2), (1.75, 3.6), (3.25, 3.6), (4.3, 2.2))] + [(0.1, 1.4, 0.7, 0.3), (0.75, 0.3, 1.7, 1.4), (4.9, 1.4, 4.3, 0.3), (4.25, 0.3, 3.3, 1.4), (1.75, 2.7, 2.5, 3.9), (3.25, 2.7, 2.5, 3.9)]
    h.dazu("giebelwand", 3, G, P, [(2.5, 1.1, 0.35, 2.4)], y=T, kante=0.03, ersetzt=False, fach=F, holz=H, stein=H)
    h.dazu("zwerchdach", 3, [(-0.55, -0.2), (0.9, 2.75), (1.9, 3.95), (2.5, 4.35), (3.1, 3.95), (4.1, 2.75), (5.55, -0.2)], 5.5, T, D, 1.0, H)
    h.dazu("rueckgiebel", 3, [(-0.3, 0.3), (0.9, 2.75), (1.9, 3.98), (2.5, 4.4), (3.1, 3.98), (4.1, 2.75), (5.3, 0.3)], T, 5.48, D)
    h.dazu("knauf", h.bei(3, 2.5, -0.55), T + 4.45, 1.4)
    h.dazu("laube", 3, 1.45, 3.55, T + 0.3, 0.9, 0.95, 1, "docken", H, dach=None, buege=0.0)
    for f, x, t in ((5, 2.8, -0.75), (1, 2.3, 0.35), (6, 3.5, 0.35), (6, 8.0, 0.35), (6, 11.8, 0.35), (0, 4.0, 0.35), (0, 11.0, 0.35), (7, 4.5, 0.35), (7, 10.5, 0.35)):
        h.dazu("dachgaube", f, x, T + 0.75, b=0.95, h=1.35, t=t, giebel=True, tief=2.0, stoff=D, stein=H)
    h.dazu("kamin", h.bei(5, 1.2, 4.0), 12.8, 14.6, f=5)
    return dict(dach=D, kranz=False)


@V.haus("sf9", "IKkr", S4)
def sf9(h):
    """Schaufußstraße 9. Foto Schaufußstraße 9 08-2012.jpg. Heller Putzbau mit drei Achsen, breitem Fachwerkaufbau über der Traufe, daneben dunkle Holzloggien in zwei Geschossen mit Altan und rechts eine schmale Achse unter spitzem Zeltdach.
    ANNAHME: Garten- und Seitenfronten, Achse unter dem Zeltdach"""
    P, ST, T, H, D = "Putz#d0c7b4", "Stein#b3a87e", 10.7, "Holzdunkel", "Dach#a8583a"
    A = stil(P, [(2.2, 0.8, 2.4), (6.3, 0.85, 2.15)], sockel=1.9, sockelstoff="Putz#b9b1a0", stein=ST, rahmen="Fensterdunkel", b=1.05, baender=[(1.8, 0.18, 0.07)])
    abheben(h, 0, 1, 2, y=T)
    k = h.kanten
    q = h._pkt(7, -3.35, 0.0)
    v, lo = (q, k[7][0]), dict(b=1.3, br=0.05, fh=2.8)
    h.rundum(A, {0: [e(2.0), e(5.0), e(8.0)], 2: [e(2.9)], 3: [e(2.0), e(4.65), e(7.2)], 4: "weg", 5: "weg", 6: "weg", 7: [e(1.6, b=0.8)], 9: dict(oben=T - 0.4, achsen=[e(2.0), e(5.2)]), 10: dict(oben=T - 0.4, achsen=[]), 11: dict(oben=T - 0.4, achsen=[e(1.75)]), 12: dict(oben=T - 0.4, achsen=[]), 8: [e(2.4), e(5.9), e(9.4), e(12.9)]})
    h.front(k[3][1], q, {**A, "oben": T, "achsen": [], "steilbis": False})
    h.front(q, k[7][0], {**A, "oben": T, "achsen": [fenster(1.7, lo, lo)], "steilbis": False})
    for f, xs in ((3, (2.0, 4.65, 7.2)),):
        h.dazu("steinfeld", f, [(x - 0.55, x + 0.55, 0.35, 1.2) for x in xs], "Glatt#3c3a38", 0.02)
    R = ring(h, 2, 3, 8, 9)
    h.dazu("walmdach", R, T, 5.0, 0.65, D, H)
    for y, hh in ((2.2, 3.95), (6.35, 4.05), (T + 0.1, 0.95)):
        h.dazu("laube", v, 0.05, 3.3, y, 1.67, hh, 2 if y < 10 else 1, "docken", "Glatt#4a453f", dach=None, pfosten=0.16, buege=0.75 if y < 10 else 0.0, kragen=False, unterbau="Putz#b9b1a0" if y < 3 else None)
    x0, x1 = 2.75, 7.75
    G = [(x0, -0.3), (x0, 2.7), (x0 + 0.95, 4.1), (x1 - 0.95, 4.1), (x1, 2.7), (x1, -0.3)]
    F = [(x0, -0.2, x1, -0.2, 0.2), (x0, 0.75, x1, 0.75), (x0, 2.55, x1, 2.55), (x0 + 0.5, 3.4, x1 - 0.5, 3.4)] + [(x, -0.2, x, z) for x, z in ((x0 + 0.1, 2.7), (3.6, 3.7), (4.75, 4.0), (5.75, 4.0), (6.9, 3.7), (x1 - 0.1, 2.7))]
    F += [(x0 + 0.1, 1.9, 3.55, 0.8), (x1 - 0.1, 1.9, 6.95, 0.8), (3.6, 2.6, 4.3, 4.0), (6.9, 2.6, 6.2, 4.0)]
    h.dazu("giebelwand", 3, G, P, [(4.18, 0.9, 0.85, 2.45), (6.32, 0.9, 0.85, 2.45)], y=T, kante=0.03, ersetzt=False, fach=F, holz=H, stein=H, t=-0.12)
    h.dazu("kasten", 3, x0 + 0.02, x1 - 0.02, 0.1, 5.0, T - 0.3, T + 2.7, P)
    h.dazu("zwerchdach", 3, [(x0 - 0.5, 2.0), (x0 + 0.9, 4.12), (x1 - 0.9, 4.12), (x1 + 0.5, 2.0)], 6.0, T, D, 0.75, H)
    spitz(h, 7, h.bei(7, 1.5, 1.45), T - 0.1, [(2.15, 0.0), (1.8, 0.45), (0.05, 4.7)], D, spitze=1.2)
    for f, x in ((8, 4.0), (8, 10.5), (0, 5.0)):
        h.dazu("dachgaube", f, x, T + 0.7, b=1.0, h=1.2, t=0.7, giebel=True, tief=2.4, stoff=D, stein=H)
    return dict(dach=D, kranz=False)


def schau(h, K, D, ST, f, L, T=8.86):
    """Gemeinsame Teile der beiden Klinkerhäuser Schaufußstraße 20 und 22: Bänder, Schweifgiebel über dem Risalit f, Mansarde"""
    m, b = L / 2, min(L / 2, 2.4)
    G = schweif(m, [(b, 0.0), (b, 3.75), (b - 0.35, 4.0), (1.3, 4.5, -0.3), (1.05, 5.3, 0.1), (0.0, 6.35, 0.42)])
    h.dazu("giebelwand", f, G, K, [(m - 0.5, 0.82, 0.75, 2.6), (m + 0.5, 0.82, 0.75, 2.6)], y=T, kante=0.13, ersetzt=False, stein=ST)
    h.dazu("kasten", f, m - b + 0.02, m + b - 0.02, 0.2, 3.0, T - 0.3, T + 3.7, K)
    h.dazu("zwerchdach", f, [(m - b - 0.05, 3.62), (m, 4.45), (m + b + 0.05, 3.62)], 4.6, T, D, -0.25, ST)
    h.dazu("steinfeld", f, [(m - b, m + b, y, y + 0.26) for y in (T - 0.32, T + 3.05)] + [(m - 0.6, m + 0.6, T + 2.65, T + 2.95)], ST, 0.07)
    h.dazu("steinfeld", f, [(m - 0.14, m + 0.14, T + 4.1, T + 5.2)], "Stein#8f7c66", 0.05, fern=False)
    for x in (m - b + 0.22, m + b - 0.22):
        h.dazu("knauf", h.bei(f, x, 0.17), T + 3.95, 0.95, "Stein#6e655c")


@V.haus("sf20", "Iv6n", S4)
def sf20(h):
    """Schaufußstraße 20. Foto Schaufußstraße 20 08-2012.jpg. Rotes Klinkerhaus mit hellen Steinbändern, Risalit mit hohem Schweifgiebel, rechts zweigeschossige verglaste Veranda aus dunklem Holz, braune Mansarde mit spitzen Gauben.
    ANNAHME: Garten- und Seitenfronten"""
    K, ST, T, D, H = "Klinker#9f5f55", "Stein#cdc2a6", 8.86, "Dach#66584e", "Glatt#493a34"
    A = stil(K, [(0.6, 0.75, 2.2, dict(dach="segment")), (4.7, 0.75, 2.2)], sockel=0.55, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(4.0, 0.24, 0.06), (7.95, 0.26, 0.06)])
    abheben(h, 0, y=T)
    ve = lambda *x: dict(oben=7.6, wandstoff=H, sockelstoff=H, baender=[], achsen=[fenster(a, *[dict(b=w, br=0.9, fh=2.1, teilung="drei", dach=None, gewaende=None)] * 2) for a, w in x])  # noqa: E731
    do = dict(doppel=True, b=0.8)
    h.rundum(A, {0: [e(2.4), e(6.2), e(10.0)], 6: [e(2.4), e(6.2), e(10.0)], 7: [e(2.0)], 9: [fenster(2.32, {**do, "dach": "segment"}, {**do, "dach": "segment"})], 10: ve(), 11: ve((1.1, 1.5), (2.84, 1.5)), 12: ve((1.0, 1.3)), 13: []})
    h.dazu("steinfeld", 11, [(x - 0.07, x + 0.07, 0.5, 7.5) for x in (0.07, 1.97, 3.87)] + [(0.0, 3.94, y, y + 0.16) for y in (1.3, 3.85, 4.4, 5.45)], "Holzdunkel", 0.06)
    h.dazu("kasten", 11, 0.0, 3.94, 1.95, 2.3, 7.0, T, K)
    h.dazu("walmdach", block(h, 11, 0.0, 3.94, 2.1), 7.6, 0.75, 0.3, D, "Holzdunkel")
    h.dazu("mansarddach", ring(h, 0, 1, 6, 7), T, 4.6, 2.4, 0.0, D, "Dachbahn")
    h.dazu("walmdach", block(h, 3, 0.0, 3.72, 2.3), T, 1.0, 0.25, D, ST)
    schau(h, K, D, ST, 9, 4.64)
    for f, x, t in ((7, 1.9, 0.3), (11, 2.1, 2.3), (6, 3.5, 0.3), (6, 9.0, 0.3), (0, 3.5, 0.3), (0, 9.0, 0.3), (1, 2.0, 0.3), (5, 2.6, 0.3)):
        spitzgaube(h, f, x, T + 0.6, 0.85, 1.45, False, t, 1.5, D, stein="Stein#b5aa92")
    return dict(dach=D, kranz_ohne=(10, 11, 12))


@V.haus("sf22", "EGrk", S4)
def sf22(h):
    """Schaufußstraße 22. Foto Schaufußstraße 22 08-2012.jpg. Schwesterhaus der Nummer 20 in gelbem Klinker mit roter Mansarde, Schweifgiebel zur Straße und kleinerer Giebel an der linken Seitenfront.
    ANNAHME: Garten- und Nordostseite"""
    K, ST, T, D = "Klinker#bd9659", "Stein#cbbd97", 8.86, "Dach#a9553b"
    A = stil(K, [(0.6, 0.75, 2.2, dict(dach="segment")), (4.7, 0.75, 2.2)], sockel=0.55, stein=ST, b=0.95, baender=[(4.0, 0.22, 0.06), (7.95, 0.24, 0.06)])
    abheben(h, 1, y=T)
    stueck(h, 6, 3.5)
    do = dict(doppel=True, b=0.8)
    h.rundum(A, {0: [e(2.4), e(6.2), e(10.0)], 6: [e(1.75)], 7: [e(1.9), e(6.4)], 8: [e(1.75)], 10: [fenster(2.77, {**do, "dach": "segment"}, {**do})], 12: [e(1.75, b=0.75)]})
    h.dazu("mansarddach", ring(h, 0, 1, 7, 8), T, 4.6, 2.4, 0.0, D, "Dachbahn")
    schau(h, K, D, ST, 10, 5.54)
    G = schweif(1.75, [(1.75, 0.0), (1.75, 2.5), (1.4, 2.8), (0.95, 3.1, -0.3), (0.75, 3.8), (0.0, 4.5, 0.4)])
    h.dazu("giebelwand", 6, G, K, [(1.75, 0.8, 0.7, 2.2)], y=T, kante=0.13, ersetzt=False, stein=ST)
    h.dazu("kasten", 6, 0.05, 3.45, 0.2, 2.6, T - 0.3, T + 2.5, K)
    h.dazu("zwerchdach", 6, [(-0.05, 2.45), (1.75, 3.3), (3.55, 2.45)], 3.6, T, D, -0.25, ST)
    for f, x in ((8, 1.75), (7, 1.9), (7, 6.4), (12, 1.75), (0, 3.5), (0, 9.0)):
        h.dazu("dachgaube", f, x, T + 0.6, b=0.8, h=1.5, t=0.2, giebel=True, gesims=True, tief=2.0, stoff=D, stein="Stein#b9b2a2")
    h.dazu("kamin", h.bei(8, 1.5, 5.0), 12.8, 14.6, f=8)
    return dict(dach=D)


@V.haus("sf29", "DvNT", S4)
def sf29(h):
    """Schaufußstraße 29. Foto Schaufußstraße 29 08-2012.jpg. Kleine Villa mit Klinkergiebel über verputztem Erdgeschoss, weit überstehendes Dach mit Sprengwerk und Zinkspitze, zwei Fenstertüren unter kleinen Helmdächern, rechts niedriger Flügel mit Holzveranda.
    ANNAHME: Garten- und Seitenfronten"""
    K, EG, ST, T, T2, D, H = "Klinker#a05c42", "Putz#cfbb90", "Stein#cbc5b4", 9.0, 7.5, "Dach#8a5342", "Holzdunkel"
    A = stil(K, [(1.7, 0.7, 2.0), (5.75, 0.2, 1.95)], sockel=0.9, stein=ST, rahmen="Fensterdunkel", b=0.95, eg=EG)
    abheben(h, 1, y=T2, decke="Dachbahn")
    stueck(h, 13, 3.25)
    dt = dict(b=1.0, br=0.2, fh=2.35)
    h.rundum(A, {0: [e(1.6), e(3.8)], 1: [fenster(1.1, dict(b=0.7), None)], 2: dict(oben=T, achsen=[]), 3: dict(oben=T, achsen=[fenster(1.6, dt, None), fenster(4.1, dt, None), fenster(2.85, None, dict(doppel=True, b=0.9, dach="segment"))]),
                 4: [], 5: [fenster(1.1, dict(b=1.2, br=0.1, fh=2.5), dict(b=0.95)), fenster(2.6, dict(b=0.9), None)], 8: [e(2.0), e(5.8)], 14: dict(oben=6.34, achsen=[e(1.0, b=0.7)])})
    h.dazu("steinfeld", 3, [(0.0, 5.69, 5.35, 5.6), (0.0, 5.69, 7.75, 7.9)], ST, 0.06)
    qs = [(0.25, 0.0), (5.44, 0.0)]
    for x, _ in qs:
        qsteine(h, 3, x, 5.65, T - 0.1, ST, 0.7, 0.36, 0.7)
    p = risalit(h, 3, 0.0, 5.69, 10.6, 6.0, T, K)
    m = 2.845
    G = [(0.0, 0.0), (m, 3.0), (5.69, 0.0)]
    h.dazu("giebelwand", 3, G, K, [(m, 0.7, 0.35, 1.3)], y=T, kante=0.03, ersetzt=False)
    h.dazu("steinfeld", 3, [(m - 0.55, m - 0.38, T + 0.25, T + 1.45), (m + 0.38, m + 0.55, T + 0.25, T + 1.45), (m - 0.55, m + 0.55, T + 1.32, T + 1.52), (m - 0.6, m + 0.6, T + 0.15, T + 0.33)], ST, 0.07)
    h.dazu("rueckgiebel", 3, G, T, 10.6, K)
    h.dazu("zwerchdach", 3, [(-0.85, -0.9), (m, 3.0), (6.54, -0.9)], 11.0, T, D, 0.0, H)
    h.dazu("ortgang", 3, G, 1.15, T, D, H, sprengwerk=0.75, seite=1.2)
    spitz(h, 3, h.bei(3, m, -0.6), T + 2.75, [(0.62, 0.0), (0.26, 0.85), (0.03, 2.3)], "Schiefer#8b9296", spitze=0.6)
    for x in (1.6, 4.1):
        h.dazu("kasten", 3, x - 0.85, x + 0.85, -0.75, 0.0, 4.42, 4.55, H)
        spitz(h, 3, h.bei(3, x, -0.33), 4.55, [(0.88, 0.0), (0.45, 0.42), (0.10, 0.75), (0.03, 1.2)], "Schiefer")
    h.dazu("walmdach", block(h, 5, -2.4, 3.48, 8.05), T2, 2.3, 0.6, D, H)
    h.dazu("laube", 5, 0.15, 3.5, 1.6, 1.35, 3.3, 2, "docken", H, dach=("pult", D, 0.6), unterbau=EG, buege=0.6, ueber=0.45)
    h.dazu("ueberstand", 0.5, 0.7, H)
    return dict(dach=D, kranz=False, kranz_ohne=tuple(range(2, 14)))


@V.haus("sb5", "GFQE", S6)
def sb5(h):
    """Sebastian-Bach-Straße 5. Foto Sebastian-Bach-Straße 5 09-2012.jpg. Cremegelbe Villa mit flachem Mittelrisalit, davor zweigeschossige braune Holzveranda mit offenem Obergeschoss, Schiefermansarde mit hell gerahmten Gauben, in der Mitte eine breite.
    ANNAHME: Garten- und Seitenfronten"""
    P, ST, T, H = "Putz#d2cbab", "Stein#c3b999", 10.67, "Glatt#604640"
    g = dict(dach="gerade")
    A = stil(P, [(2.4, 0.85, 2.1, g), (6.5, 0.85, 2.05, g)], sockel=2.1, sockelstoff="Putz#c3bb9c", stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(6.0, 0.24, 0.10), (2.0, 0.16, 0.06)])
    abheben(h, 0, 1, y=T)
    k = h.kanten
    v, w, tu = (k[0][1], k[4][0]), (k[0][0], k[4][1]), dict(b=1.15, br=0.05, fh=2.85, dach="gerade")
    h.rundum(A, {0: [e(1.75)], 1: "weg", 2: "weg", 3: "weg", 4: [e(1.6)], 5: [e(2.2), e(5.0), e(8.0), e(10.8)], 6: [e(2.0), e(4.7), e(7.4), e(10.1)], 7: [e(2.2), e(5.0), e(8.0), e(10.8)]})
    h.front(*v, {**A, "oben": T, "achsen": [fenster(1.5, tu, tu), fenster(3.85, tu, tu)], "steilbis": False})
    h.dazu("steinfeld", w, [(3.2, 3.55, 6.3, T - 0.6), (8.6, 8.95, 6.3, T - 0.6)], P, 0.12)
    h.dazu("steinfeld", w, [(3.1, 9.05, T - 0.75, T - 0.15)], ST, 0.18)
    h.dazu("laube", v, 0.0, 5.35, 2.45, 2.06, 3.95, 3, "mauer", H, dach=None, pfosten=0.17, buege=0.6, kragen=False, unterbau="Putz#c3bb9c")
    h.dazu("laube", v, -0.1, 5.45, 6.6, 2.16, 1.15, 3, "mauer", H, dach=None, pfosten=0.14, buege=0.0, bhoch=1.1, kragen=False, platte=0.22)
    h.dazu("steinfeld", (h._pkt(v, 0.0, -2.0), h._pkt(v, 5.35, -2.0)), [(x - 0.3, x + 0.3, 5.45, 6.2) for x in (0.4, 1.9, 3.45, 4.95)], H, 0.04)
    R = ring(h, 0, 5, 6, 7)
    h.dazu("mansarddach", R, T, 2.45, 1.15, 0.3, "Schiefer")
    h.dazu("traufe_an", R + R[:1], T + 0.02, True, 0.45, 0.55)
    h.dazu("steinfeld", (h._pkt(v, 0.0, -2.05), h._pkt(v, 5.35, -2.05)), [(x - 0.03, x + 0.03, y, y + 0.85) for x in (0.9, 1.8, 2.7, 3.6, 4.5) for y in (2.5, 6.75)], "Glatt#4b3630", 0.05, fern=False)
    for x in (1.95, 10.1):
        h.dazu("dachgaube", w, x, T + 0.4, b=0.95, h=1.5, t=0.0, giebel=False, gesims=True, tief=1.8, stein=P, rahmen="Fensterdunkel")
    h.dazu("dachgaube", w, 6.05, T + 0.4, b=2.0, h=1.65, t=-0.1, doppel=True, giebel=False, gesims=True, tief=2.0, stein=P, rahmen="Fensterdunkel", kopf=0.35)
    for f, xs in ((5, (2.6, 6.5, 10.4)), (6, (2.4, 6.0, 9.7)), (7, (2.6, 6.5, 10.4))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.4, b=0.95, h=1.5, t=0.0, giebel=False, gesims=True, tief=1.8, stein=P, rahmen="Fensterdunkel")
    return dict(kranz=False)


@V.haus("sb18", "JcK6", S4)
def sb18(h):
    """Sebastian-Bach-Straße 18. Foto Sebastian-Bach-Straße 18 08-2012.jpg. Weiße Villa mit steilem Schieferdach: links Flügel mit rotbraunem Holzgiebel, an der rechten Ecke Loggia mit Spitzbögen unter schlankem Turmhelm, kleine Dreiecksgauben.
    ANNAHME: Erdgeschoss (hinter Büschen), Garten- und Südwestseite"""
    P, ST, T, TG, H = "Putz#cfcfca", "Stein#b8b1a1", 7.86, 8.6, "Glatt#6f3f35"
    A = stil(P, [(0.9, 0.85, 1.95), (4.45, 0.85, 1.9)], sockel=0.8, stein=ST, rahmen="Fensterdunkel", b=0.95)
    abheben(h, 2, y=TG)
    h.traufen({18: 8.5, 14: 8.5, 6: 7.9})
    lg = dict(art="loggia", bt=0.45, brust="baluster", bis=2.95)
    h.rundum(A, {14: [e(2.3)], 15: dict(oben=TG, achsen=[]), 16: dict(oben=TG, reihen=[A["reihen"][0], {**A["reihen"][1], "stoff": H}], achsen=[fenster(2.25, dict(doppel=True, b=0.8), dict(drilling=True, b=0.75, gewaende=None))]), 17: dict(oben=TG, achsen=[]),
                 18: [e(1.6), e(4.4), fenster(7.1, {}, {})], 19: [fenster(0.98, dict(b=0.85), {**lg, "bb": 1.25})], 20: [fenster(1.33, dict(b=0.9), {**lg, "bb": 1.6})], 0: [fenster(1.0, dict(b=0.8), None)], 1: [e(2.0), e(5.5)]})
    G = [(0.0, 0.0), (2.25, 3.9), (4.5, 0.0)]
    F = [(0.1, 0.1, 4.4, 0.1), (1.0, 1.6, 3.5, 1.6)] + [(x, 0.1, x, 3.9 - abs(x - 2.25) * 1.73 - 0.1) for x in (0.75, 1.5, 2.25, 3.0, 3.75)]
    h.dazu("giebelwand", 16, G, H, [], y=TG, kante=0.03, ersetzt=False, fach=F, holz="Glatt#55302a", stein=H)
    h.dazu("steinfeld", 16, [(0.0, 4.5, y, y + 0.18) for y in (4.3, 5.35, 7.35)] + [(x - 0.08, x + 0.08, 4.4, TG) for x in (0.08, 0.75, 3.75, 4.42)], "Glatt#55302a", 0.09)
    h.dazu("zwerchdach", 16, [(-0.45, -0.78), (2.25, 3.9), (4.95, -0.78)], 7.2, TG, "Schiefer", 0.0, H)
    h.dazu("ortgang", 16, G, 0.75, TG, "Schiefer", H, sprengwerk=True, seite=0.9)
    h.dazu("knauf", h.bei(16, 2.25, -0.6), TG + 4.0, 1.2)
    h.dazu("steinfeld", 14, [(0.0, 4.55, 7.88, 8.42)], P, 0.012)             # Putz vor dem Schiefergiebel der Karte, der in derselben Ebene liegt
    c = h.bei(20, 1.33, 1.55)
    h.dazu("helm", c, T + 0.55, [(1.75, 0.0), (1.25, 0.75), (0.05, 5.6)], 8, 90.0 - 87.0, "Schiefer", spitze=1.6)
    for f, x, y, t in ((18, 6.7, T + 2.5, 1.5), (18, 4.6, T + 2.5, 1.5), (1, 3.5, T + 1.3, 1.5)):
        h.dazu("dachgaube", f, x, y, b=0.75, h=0.5, t=t, giebel=True, tief=1.6, stein=H, rahmen="Fensterrot", kopf=0.1)
    h.dazu("dachgaube", 18, 2.0, T + 2.3, b=1.9, h=0.5, t=1.2, doppel=True, giebel=False, tief=1.6, stein=H, rahmen="Fensterrot", kopf=0.1)
    h.dazu("kamin", h.bei(18, 4.6, 5.2), 11.8, 13.6, f=18, stoff="Schiefer")
    h.dazu("ueberstand", 0.55, 0.65, "Holzdunkel")
    return dict(kranz=False, giebelstoff="Schiefer")


@V.haus("ta34", "IeEO", S4)
def ta34(h):
    """Tauscherstraße 34. Foto Tauscherstraße 34 09-2012.jpg. Ockergelbe Villa, in der Mitte große braune Holzloggia in zwei Geschossen unter weit vorgezogenem Giebel mit Schnitzwerk, Seitenachsen mit Dreiecksverdachung.
    ANNAHME: Garten- und Seitenfronten"""
    P, ST, T, H, H2 = "Putz#dbab5a", "Stein#c2ae7c", 9.6, "Glatt#5d3c30", "Glatt#452b23"
    A = stil(P, [(1.6, 0.85, 2.05, dict(dach="dreieck")), (5.6, 0.85, 2.05, dict(dach="gerade"))], sockel=1.4, stein=ST, rahmen="Fensterdunkel", b=1.05, baender=[(1.4, 0.18, 0.08)])
    abheben(h, 2, y=5.0)
    k = h.kanten
    v, lo = (k[0][1], k[4][0]), dict(b=1.2, br=0.05, fh=2.85, dach=None)
    h.rundum(A, {0: [e(2.2)], 1: "weg", 2: "weg", 3: "weg", 4: [e(1.95)], 5: [e(2.2), e(5.0), e(7.9), e(10.7)], 6: [e(2.0), e(4.7), e(7.4)], 11: [e(2.2), e(5.0), e(7.9), e(10.7)]})
    h.front(*v, {**A, "oben": T, "achsen": [fenster(1.6, lo, lo), fenster(4.1, lo, lo)], "steilbis": False})
    for y, hh in ((1.55, 4.0), (5.6, 3.95)):
        h.dazu("laube", v, 0.0, 5.76, y, 2.0, hh, 3, "mauer", H, dach=None, pfosten=0.2, buege=0.7, kragen=False, unterbau="Sockelstein" if y < 2 else None)
    f = (h._pkt(v, 0.0, -1.95), h._pkt(v, 5.76, -1.95))
    h.dazu("steinfeld", f, [(0.0, 5.76, y, y + d_) for y, d_ in ((4.95, 0.62), (9.0, 0.55))], H, 0.08)
    h.dazu("steinfeld", f, [(x - 0.42, x + 0.42, y, y + 0.3) for x in (0.9, 2.0, 3.0, 3.9, 4.9) for y in (5.12, 9.12)], H2, 0.11, fern=False)
    for y in (2.5, 6.55):
        h.dazu("steinfeld", f, [(3.95, 5.6, y, y + 2.2)], "Glatt#7d868a", 0.0)
        h.dazu("steinfeld", f, [(x - 0.035, x + 0.035, y, y + 2.2) for x in (3.98, 4.38, 4.78, 5.18, 5.57)] + [(3.95, 5.6, z, z + 0.06) for z in (y, y + 0.75, y + 1.45, y + 2.14)], H2, 0.04)
    G = [(0.0, 0.0), (2.88, 3.05), (5.76, 0.0)]
    F = [(0.5, 0.45, 5.26, 0.45), (1.3, 1.3, 4.46, 1.3)] + [(x, 1.3, x, 3.05 - abs(x - 2.88) * 1.06 - 0.1, 0.1) for x in (1.75, 2.2, 2.65, 3.1, 3.55, 4.0)]
    h.dazu("giebelwand", f, G, H, [], y=T - 0.05, kante=0.03, ersetzt=False, fach=F, holz=H2, stein=H)
    h.dazu("zwerchdach", f, [(-0.95, -1.0), (2.88, 3.05), (6.71, -1.0)], 8.4, T, "Schiefer", 0.0, H)
    h.dazu("ortgang", f, G, 0.95, T, "Schiefer", H, sprengwerk=0.55, seite=1.35)
    h.dazu("kamin", h.bei(4, 1.0, 5.4), 12.4, 15.0, f=4)
    h.dazu("ueberstand", 0.65, 0.57, "Holzdunkel")
    return dict(kranz=False)


@V.haus("ta44", "EyfM", S4)
def ta44(h):
    """Tauscherstraße 44. Foto Tauscherstraße 44 08-2012.jpg. Ockerfarbene Villa mit hohem Schieferdach: links achteckiges Türmchen, in der Mitte Fachwerkturm über dem Eingang mit Freitreppe und Vordach, beiderseits lange Schleppgauben.
    ANNAHME: Front hinter dem Baum links vom Eingang, Garten- und Seitenfronten"""
    P, ST, T, TT, H = "Putz#d3a253", "Stein#bdb08c", 6.9, 9.9, "Holzdunkel"
    A = stil(P, [(1.7, 1.0, 2.45, dict(dach="gerade"))], sockel=1.5, sockelstoff="Putz#c29a5a", stein=ST, rahmen="Fensterdunkel", b=1.15, baender=[(1.5, 0.2, 0.08)])
    abheben(h, 0, 1, 2, 3, 4, y=T)
    h.rundum(A, {0: [], 1: [], 2: [e(0.8, b=0.8)], 3: [], 4: [e(1.05, b=0.8)], 5: [e(2.05)], 6: dict(oben=TT, achsen=[]), 7: dict(oben=TT, achsen=[fenster(1.5, dict(art="tuer", b=1.35, form="rund", ab=1.75, bis=4.75, tuer="Holztuer"))]), 8: dict(oben=TT, achsen=[]),
                 9: [e(2.45)], 10: [e(2.4), e(5.6), e(8.6)], 13: [e(2.1)], 15: [e(1.8), e(4.4), e(7.0)], 16: [e(2.8)], 18: [e(2.9)], 20: [e(2.2)]})
    h.dazu("steinfeld", 9, [(1.15, 3.75, -0.65, 1.3)], "Fensterweiss", 0.03)
    h.dazu("steinfeld", 9, [(1.2, 3.7, y, y + 0.03) for y in (-0.15, 0.35, 0.85)], "Gittergrau", 0.05, fern=False)
    risalit(h, 7, 0.0, 3.01, 5.0, T - 0.7, TT, P)
    h.dazu("giebelwand", 7, [(0.02, 0.0), (0.02, 3.0), (2.99, 3.0), (2.99, 0.0)], P, [(1.5, 0.95, 1.15, 2.7)], y=T, kante=0.0, ersetzt=False, holz=H, stein=H, t=-0.06,
           fach=[(0.0, 0.1, 3.0, 0.1), (0.0, 1.0, 3.0, 1.0), (0.0, 2.8, 3.0, 2.8), (0.08, 0.1, 0.08, 2.9), (2.93, 0.1, 2.93, 2.9), (0.9, 0.1, 0.9, 2.8), (2.1, 0.1, 2.1, 2.8), (0.95, 0.15, 2.05, 0.95), (2.05, 0.15, 0.95, 0.95), (0.1, 2.7, 0.85, 1.05), (2.9, 2.7, 2.15, 1.05)])
    h.dazu("walmdach", block(h, 7, 0.0, 3.01, 5.2), TT, 1.7, 0.55, "Schiefer", H)
    h.dazu("treppe", 7, 1.5, 1.9, 1.7, 10, stoff="Sandstein")
    h.dazu("zwerchdach", 7, [(-0.15, -0.55), (0.55, 0.35), (1.5, 0.95), (2.45, 0.35), (3.15, -0.55)], 0.05, 5.15, "Schiefer", 1.35, H)
    for x in (0.12, 2.88):
        h.dazu("kasten", 7, x - 0.08, x + 0.08, -1.15, -1.0, 3.2, 4.75, H, fern=False)
        h.dazu("kasten", 7, x - 0.07, x + 0.07, -1.15, 0.0, 4.6, 4.75, H, fern=False)
    spitz(h, 7, h.bei(7, 1.5, -0.6), 5.8, [(0.6, 0.0), (0.03, 1.1)], "Schiefer", spitze=0.4)
    for f, x0, x1, xs in ((5, 0.35, 4.0, (0.85, 1.75, 2.6, 3.5)), (9, 0.35, 3.6, (0.95, 1.98, 3.0))):
        h.dazu("zwerchhaus", f, x0, x1, T + 0.4, T + 1.95, [(x, 0.72, T + 0.6, T + 1.75) for x in xs], "pult", 0.7, 3.4, "Fensterweiss", "Schiefer", t=0.55, stein="Fensterweiss")
    k = h.kanten
    c = np.mean([k[1][0], k[2][0], k[3][0], k[4][0], k[4][1]], axis=0) * 0.6 + np.asarray(h._pkt(5, 0.0, 1.0)) * 0.4
    h.dazu("turm", c, 1.75, 9.6, seiten=8, y0=T - 0.2, nach=16, reihen=[(7.5, 1.35, 0.75, "rund")], wo=(16, 331, 286, 241, 61), stoff="Stein#c4b792", stein=ST, kragen=0.25, helm=[(1.28, 0.0), (1.05, 0.14), (0.03, 1.75)], helmstoff="Schiefer", baender=[(6.9, 0.2, 0.08)], spitze=0.9)
    h.dazu("kamin", h.bei(7, 1.0, 7.0), 12.0, 14.6, f=7)
    R = ring(h, 9, 10, 15, 20)
    h.dazu("mansarddach", R, T, 5.2, 4.2, 1.1, "Schiefer")
    h.dazu("klebdach", R, T - 0.35, 0.65, 0.5, "Schiefer", H, True)
    h.dazu("walmdach", block(h, 18, 0.0, 5.78, 3.6), T + 0.05, 2.2, 0.55, "Schiefer", H)
    for f, xs in ((10, (3.2, 7.4)), (15, (2.4, 6.4)), (20, (2.4,))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.9, b=1.0, h=1.2, t=0.7, giebel=True, tief=2.4, stein=H)
    return dict(kranz=False)


@V.haus("ho12", "IG4b", S4)
def ho12(h):
    """Hofmannstraße 12. Foto Hofmannstraße 12 08-2012.jpg. Weiße Villa mit dunklen Sandsteinquadern und grünen Fenstern, Schweifgiebel in der Straßenfront, an der rechten Ecke zweigeschossige steinerne Loggia mit Terrasse, hohe Schiefermansarde mit Haubengauben.
    ANNAHME: Garten- und Nordostseite, Südwestfront hinter dem Baum"""
    P, ST, T = "Putz#c8c8c4", "Stein#9f947b", 8.99
    stueck(h, 3, 4.3)
    stueck(h, 2, 11.2)
    A = stil(P, [(1.1, 0.85, 2.1, dict(form="segment")), (4.95, 0.8, 2.1, dict(form="segment"))], sockel=0.95, stein=ST, rahmen="Fenstergruen", b=0.95, baender=[(4.55, 0.16, 0.06)])
    abheben(h, 0, y=T)
    gl = lambda *x: dict(wandstoff=ST, achsen=[fenster(a, dict(b=w, br=0.35, fh=2.75, teilung="drei", form="gerade", gewaende=None), dict(b=w, br=0.65, fh=2.55, teilung="drei", form="gerade", gewaende=None)) for a, w in x])  # noqa: E731
    h.rundum(A, {0: [e(2.3)], 2: [e(1.9), e(4.35), e(5.85), e(9.0)], 3: dict(wandstoff=ST, achsen=[fenster(1.55, dict(art="tuer", b=1.45, bis=4.0, ab=1.1, tuer="Tuergruen"), dict(b=1.7, br=0.65, fh=2.55, teilung="drei", form="gerade", gewaende=None))]),
                 4: gl((1.2, 1.4), (3.1, 1.4)), 5: [e(1.8), e(4.4), e(7.0), e(9.8)], 6: [e(2.2), e(5.5), e(8.8)], 7: [e(2.4), e(6.4), e(10.4), e(14.4)]})
    for f, L in ((3, 3.07), (4, 4.3)):
        xs = (0.22, L - 0.22) if f == 3 else (0.22, 2.15, L - 0.22)
        h.dazu("steinfeld", f, [(x - 0.2, x + 0.2, y, y + 2.85) for x in xs for y in (1.3, 5.4)], ST, 0.14)
        h.dazu("steinfeld", f, [(0.0, L, y, y + d_) for y, d_ in ((4.2, 0.5), (5.2, 0.2), (8.25, 0.35))], ST, 0.2)
    h.dazu("treppe", 3, 1.55, 1.7, 1.1, 6)
    for f, x in ((2, 0.3), (2, 3.15), (2, 7.05), (2, 10.9), (5, 0.35), (5, 11.2)):
        qsteine(h, f, x, 1.2, T - 0.6, "Stein#7f7560", 0.5, 0.32, 0.72)
    k = h.kanten
    h.dazu("bruestung", [h._pkt(3, 0.1, 0.1), h._pkt(3, 2.97, 0.1), h._pkt(4, 4.2, 0.1)], T + 0.12, "gitter", "Gittercreme", 1.0, 0.0)
    h.dazu("mansarddach", ring(h, 0, 2, 4, 6, 7), T, 5.2, 3.0, 0.0, "Schiefer", "Dachbahn")
    m = 5.1
    G = schweif(m, [(2.1, 0.0), (2.1, 0.7), (1.55, 1.5, -0.3), (1.4, 2.9), (1.05, 3.6, -0.2), (0.85, 4.5, 0.15), (0.0, 5.2, 0.3)])
    h.dazu("giebelwand", 2, G, P, [(m - 0.45, 0.72, 0.6, 2.35), (m + 0.45, 0.72, 0.6, 2.35), (m, 0.5, 3.5, 4.0, "auge")], y=T, first=(m, 4.4), tiefe=4.2, kante=0.17, ersetzt=False, stein=ST)
    h.dazu("knauf", h.bei(2, m, 0.17), T + 5.25, 1.2, ST)
    for x in (m - 1.75, m + 1.75):
        h.dazu("knauf", h.bei(2, x, 0.17), T + 1.0, 1.0, ST)
    for f, xs in ((2, (1.7, 8.9)), (5, (1.5, 5.6, 9.6)), (7, (3.0, 8.5, 14.0)), (6, (3.2, 7.8)), (0, (2.3,))):
        for x in xs:
            h.dazu("dachgaube", f, x, T + 0.5, b=0.9, h=1.45, t=0.15, giebel=False, gesims=True, tief=2.0, stein="Stein#b5ab95", rahmen="Fenstergruen", kopf=0.3)
            spitz(h, f, h.bei(f, x, 0.75), T + 2.35, [(0.8, 0.0), (0.76, 0.3), (0.42, 0.68), (0.08, 0.95), (0.03, 1.4)], "Schiefer#8d8b84", seiten=8)
    h.dazu("kamin", h.bei(3, 1.5, 5.4), 11.0, 15.2, f=3)
    return {}


@V.haus("ho46", "B7Je", S4)
def ho46(h):
    """Hofmannstraße 46. Foto Hofmannstraße 46 08-2012.jpg. Hellgelbe Villa mit reichem Schweifgiebel über einem eingeschossigen Vorbau, zweiter kleiner Giebel daneben, Ecktürmchen mit roter Haube, rechts Standerker mit dunklem Holzaufbau, rote Mansarde.
    ANNAHME: Garten- und Nordostseite, Traufhöhe einheitlich"""
    P, ST, T, D = "Putz#cfc89f", "Stein#c6b98f", 10.0, "Dach#a8563c"
    A = stil(P, [(0.9, 0.85, 2.15, dict(form="segment")), (4.85, 0.85, 2.2, dict(dach="gerade"))], sockel=0.85, stein=ST, b=0.95)
    abheben(h, 0, 1, 2, 3, 4, y=T)
    k = h.kanten
    V_ = (k[6][0], k[14][1])
    wo = lambda n_: dict(oben=4.4, achsen=n_)  # noqa: E731
    do = dict(doppel=True, b=0.82)
    ek = lambda *w: dict(oben=8.3, reihen=[{**A["reihen"][0], "stoff": ST}, {**A["reihen"][1], "stoff": "Holzdunkel"}], achsen=list(w))  # noqa: E731
    hl = dict(drilling=True, b=0.72, br=0.95, fh=1.9, dach=None, gewaende=None)
    h.rundum(A, {4: [], 5: [], 6: [fenster(2.7, {}, dict(b=0.9))], 8: [], 9: wo([]), 10: wo([fenster(1.2, dict(form="rund", b=1.05)), fenster(3.1, dict(form="rund", b=1.05))]), 11: wo([]), 12: [], 13: [], 14: [fenster(2.5, dict(form="rund", b=1.25), do)],
                 15: [], 16: ek(fenster(0.98, dict(b=0.8), dict(b=1.1, br=0.95, fh=1.9, dach=None, gewaende=None))), 17: ek(fenster(1.45, dict(doppel=True, b=0.8, form="rund"), hl)), 18: ek(), 19: [e(1.7), e(4.7)], 0: [e(2.0)], 20: [e(2.3)], 22: [e(2.0), e(5.6)], 25: [e(2.2)]})
    h.front(k[8][1], k[12][0], {**A, "oben": T, "achsen": [fenster(1.45, None, dict(b=0.85)), fenster(2.9, None, dict(b=0.85))], "steilbis": False})
    h.dazu("aufbau", block(h, 10, 0.0, 4.32, 1.6), 4.2, 4.45, ST)
    h.dazu("traufe_an", [k[9][0], k[9][1], k[10][1], k[11][1]], 4.45, False, 0.25, 0.4)
    h.dazu("walmdach", block(h, 17, 0.0, 2.91, 2.3), 8.35, 0.5, 0.5, "Schiefer", "Holzdunkel")
    h.dazu("steinfeld", 17, [(0.0, 2.91, 4.3, 4.6), (0.0, 2.91, 5.35, 5.55)], ST, 0.1)
    h.dazu("steinfeld", 17, [(x - 0.09, x + 0.09, 4.6, 5.35) for x in (0.1, 0.65, 1.2, 1.75, 2.3, 2.8)], ST, 0.07, fern=False)
    for y in (1.6, 5.6):                                                  # Blendfenster
        h.dazu("steinfeld", 15, [(1.35, 1.5, y, y + 2.3), (2.3, 2.45, y, y + 2.3), (1.25, 2.55, y + 2.3, y + 2.55), (1.25, 2.55, y - 0.15, y)], ST, 0.07)
    h.dazu("kasten", (k[15][1], k[19][0]), 0.0, math.dist(k[15][1], k[19][0]), 0.0, 0.35, 7.9, T, P)
    R = ring(h, 0, 14, 19, 20)
    h.dazu("mansarddach", R, T, 4.7, 3.2, 0.0, D, "Dachbahn")
    h.dazu("untersicht", R, T - 0.02, P)
    h.dazu("traufe_an", R + R[:1], T + 0.02, True, 0.42, 0.55)
    m = 7.45
    G = schweif(m, [(2.6, 0.0), (2.6, 1.0), (2.0, 1.7, -0.3), (1.85, 2.9), (1.2, 3.6, -0.25), (1.0, 4.7), (0.7, 5.1, -0.2), (0.0, 5.9, 0.4)])
    h.dazu("giebelwand", V_, G, P, [(m - 0.5, 0.78, 0.6, 2.3), (m + 0.5, 0.78, 0.6, 2.3)], y=T, first=(m, 4.6), tiefe=4.6, kante=0.17, ersetzt=False, stein=ST)
    h.dazu("steinfeld", V_, [(m - 1.8, m + 1.8, T + 2.75, T + 2.95), (m - 2.5, m + 2.5, T - 0.05, T + 0.15), (m - 0.45, m + 0.45, T + 3.5, T + 4.5)], ST, 0.09)
    for x, y in ((m, 5.95), (m - 2.25, 1.35), (m + 2.25, 1.35), (m - 1.5, 3.2), (m + 1.5, 3.2)):
        h.dazu("knauf", h.bei(V_, x, 0.17), T + y, 0.8, ST)
    m2 = 12.6
    G2 = schweif(m2, [(1.15, 0.0), (1.15, 1.7), (0.75, 2.4, -0.3), (0.55, 3.0), (0.0, 3.5, 0.4)])
    h.dazu("giebelwand", V_, G2, P, [(m2, 1.0, 0.5, 2.0)], y=T, first=(m2, 2.6), tiefe=2.6, kante=0.15, ersetzt=False, stein=ST)
    h.dazu("knauf", h.bei(V_, m2, 0.17), T + 3.55, 0.8, ST)
    for f, x in ((19, -4.8), (19, 1.7), (19, 4.7), (20, 2.2), (20, 7.0), (20, 11.0), (0, 2.2), (0, 7.0)):
        h.dazu("dachgaube", f, x, T + 0.45, b=0.9, h=1.45, t=0.15, giebel=True, gesims=True, tief=2.2, stoff=D, stein=ST)
    c = h._pkt(6, 0.55, 0.85)
    h.dazu("turm", c, 1.3, 9.4, seiten=8, nach=309, reihen=[(5.6, 1.9, 0.7), (1.7, 1.9, 0.7)], wo=(309, 354, 39), stoff=P, stein=ST, helm=[(1.25, 0.0), (1.05, 0.25), (0.6, 1.3), (0.03, 1.9)], helmstoff=D, baender=[(4.5, 0.22, 0.08)], spitze=0.9)
    return dict(dach=D, kranz=False)


@V.haus("rb22", "Cs5E", S4)
def rb22(h):
    """Reinhold-Becker-Straße 22. Foto Reinhold-Becker-Straße 22.jpg. Helle Villa mit hohem, hohl geschweiftem Giebel, bräunlichen Quadern an allen Kanten, rundbogigen Fenstern im Erdgeschoss und kleinem Eingangsvorbau unter Schieferhaube an der rechten Seite.
    ANNAHME: Garten- und Südwestseite, Lage des Vorbaus längs der Seitenfront"""
    P, ST, T, D = "Putz#cecfc2", "Stein#a5937a", 8.73, "Dach#8f4b3c"
    A = stil(P, [(0.8, 0.85, 2.1, dict(form="rund")), (4.35, 0.85, 2.0, dict(dach="gerade"))], sockel=0.75, stein=ST, b=1.05)
    do = dict(doppel=True, b=0.78, dach="gerade")
    h.rundum(A, {8: [e(2.3)], 10: [fenster(3.13, dict(b=1.5), do)], 12: [e(2.1)], 13: [], 15: [], 16: [fenster(1.7, dict(art="tuer", b=1.15, bis=3.4, ab=1.0), dict(b=0.9)), fenster(3.5, dict(b=0.8), dict(b=0.8))], 2: [e(1.8), e(4.8)], 4: [e(2.0), e(5.2), e(8.4)], 5: [e(2.0), e(6.0)]})
    for f, x in ((8, 0.35), (10, 0.35), (10, 5.92), (12, 3.95), (13, 0.35), (13, 4.8), (16, 4.0)):
        qsteine(h, f, x, 1.0, T - 0.5, ST, 0.72, 0.36, 0.76)
    h.dazu("steinfeld", 13, [(1.9, 2.05, 4.6, 6.9), (3.0, 3.15, 4.6, 6.9), (1.75, 3.3, 6.9, 7.15), (1.75, 3.3, 4.4, 4.6)], ST, 0.08)
    h.dazu("steinfeld", 13, [(2.05, 3.0, 4.6, 6.9)], "Stein#a88f80", 0.03)
    h.dazu("lunette", 13, 2.52, 7.15, 1.2, 0.4, ST, 0.07)
    m = 3.13
    G = schweif(m, [(3.13, 0.0), (3.13, 1.3), (2.75, 1.45), (1.35, 3.6, -0.32), (1.05, 4.4), (1.05, 4.75), (0.7, 4.85), (0.62, 5.7), (0.0, 6.2, 0.3)])
    h.dazu("giebelwand", 10, G, P, [(m, 0.85, 1.0, 2.5)], y=T, first=(m, 4.6), tiefe=6.5, kante=0.19, ersetzt=False, stein=ST)
    h.dazu("steinfeld", 10, [(m - 0.7, m + 0.7, T + 2.65, T + 2.85), (m - 0.62, m - 0.45, T + 0.9, T + 2.65), (m + 0.45, m + 0.62, T + 0.9, T + 2.65), (0.0, 0.5, T + 0.3, T + 0.9), (5.77, 6.27, T + 0.3, T + 0.9), (m - 1.5, m - 1.15, T + 1.5, T + 1.95), (m + 1.15, m + 1.5, T + 1.5, T + 1.95)], ST, 0.08)
    h.dazu("arkade", 16, 0.2, 3.2, 0.95, 4.05, 2.3, 1, True, P, oben=None, brust=None, unterbau="Sockelstein", seitlich=1)
    spitz(h, 16, h.bei(16, 1.7, -1.1), 4.1, [(1.9, 0.0), (1.75, 0.45), (1.35, 1.15), (0.6, 1.75), (0.12, 2.3), (0.03, 3.0)], "Schiefer", spitze=0.7, seiten=4)
    h.dazu("kasten", 4, 8.48, 10.59, 0.0, 0.3, 8.5, 9.78, P)
    h.dazu("treppe", 16, 1.7, 1.5, 0.95, 5, tiefe=2.3)
    return dict(dach=D)


@V.haus("lh19", "IgoS", S4)
def lh19(h):
    """Ludwig-Hartmann-Straße 19. Foto Ludwig-Hartmann-Straße 19.JPG. Rechts zweigeschossiger Putzwürfel unter flachem, weit überstehendem Zeltdach mit Sandsteinerker an der Seite, links Flügel mit zwei Fachwerkgiebeln unter Schiefer.
    Lage nach dem Denkmalpunkt. ANNAHME: Höhen der Giebel (im LoD2 eingeebnet), Garten- und Nordostseite"""
    P, ST, H, TW, T = "Putz#c9c7bd", "Stein#b0a58c", "Holzdunkel", 8.16, 6.4
    A = stil(P, [(1.1, 0.8, 1.9), (4.6, 0.65, 1.75)], sockel=0.8, stein=ST, b=0.95)
    B = [A["reihen"][0], dict(y=4.65, stoff=P, br=0.55, fh=2.1, dach="gerade")]
    abheben(h, 0, 1, 2, y=T)
    wu = lambda *w: dict(oben=TW, reihen=B, baender=[(4.55, 0.2, 0.08)], achsen=list(w))  # noqa: E731
    er = lambda *w: dict(oben=4.6, reihen=[dict(y=1.1, stoff=ST, br=0.75, fh=2.1)], achsen=list(w))  # noqa: E731
    k = h.kanten
    h.rundum(A, {0: [e(2.0), e(5.0), e(8.0)], 5: dict(oben=4.35, reihen=A["reihen"][:1], achsen=[fenster(1.92, dict(drilling=True, b=0.7))]), 6: [], 7: [fenster(1.1, {}, None), fenster(3.0, {}, None), fenster(5.0, {}, None), fenster(3.7, None, dict(doppel=True, b=0.72, gewaende=None)), fenster(7.8, {}, {})],
                 8: wu(), 9: wu(e(2.5)), 10: wu(), 11: er(), 12: er(fenster(1.42, dict(doppel=True, b=0.85))), 13: er(), 14: wu(e(0.9, b=0.55)), 15: wu(e(2.6))})
    h.front(k[10][1], k[14][0], {**A, "oben": TW, "reihen": B, "baender": [], "achsen": [fenster(1.42, None, dict(b=0.95, dach="gerade"))], "steilbis": False})
    h.dazu("aufbau", block(h, 12, 0.0, 2.85, 1.1), 4.4, 4.72, ST)
    h.dazu("traufe_an", [k[11][0], k[11][1], k[12][1], k[13][1]], 4.72, False, 0.2, 0.35, ST)
    q = risalit(h, 9, 0.0, 5.24, 6.14, 4.5, TW, P)
    h.dazu("walmdach", q, TW, 1.15, 1.0, "Schiefer", H)
    h.dazu("mansarddach", ring(h, 0, 7, 16, 19), T, 2.7, 3.7, 0.0, "Schiefer", "Dachbahn")
    h.dazu("klebdach", [h._pkt(7, 5.9, 0.0), h._pkt(7, 9.43, 0.0)], T - 0.35, 0.7, 0.55, "Schiefer", H)
    G = [(0.0, 0.0), (0.0, 2.05), (1.92, 5.2), (3.84, 2.05), (3.84, 0.0)]
    F = [(0.0, y, 3.84, y) for y in (0.08, 0.95, 2.1)] + [(x, 0.0, x, z) for x, z in ((0.08, 2.05), (1.0, 3.6), (2.84, 3.6), (3.76, 2.05))] + [(x, 0.12, x + 0.7, 0.9, 0.09) for x in (0.15, 1.1, 1.9, 2.95)] + [(x + 0.7, 0.12, x, 0.9, 0.09) for x in (0.15, 1.1, 1.9, 2.95)] + [(1.0, 3.55, 2.84, 3.55), (0.1, 1.05, 0.95, 2.05), (3.74, 1.05, 2.89, 2.05)]
    h.dazu("giebelwand", 5, G, P, [(1.5, 0.7, 1.05, 2.6), (2.34, 0.7, 1.05, 2.6), (1.92, 0.7, 3.65, 4.2)], y=4.35, kante=0.03, ersetzt=False, fach=F, holz=H, stein=H, t=-0.1)
    h.dazu("zwerchdach", 5, [(-0.6, 1.07), (1.92, 5.2), (4.44, 1.07)], 6.5, 4.35, "Schiefer", 0.75, H)
    h.dazu("rueckgiebel", 5, [(-0.4, 1.4), (1.92, 5.25), (4.24, 1.4)], 4.35, 6.48, "Schiefer")
    m, b = 3.7, 2.35
    G = [(m - b, 0.0), (m, 3.2), (m + b, 0.0)]
    F = [(m - b, y, m + b, y) for y in (-2.0, -0.95, 0.1)] + [(x, -2.0, x, z) for x, z in ((m - b, 0.1), (m - 0.95, 1.8), (m + 0.95, 1.8), (m + b, 0.1))] + [(m - 1.0, 1.75, m + 1.0, 1.75), (m - b, -0.9, m - 1.0, 0.05), (m + b, -0.9, m + 1.0, 0.05), (m, 1.75, m, 3.0)]
    h.dazu("giebelwand", 7, G, P, [(m, 0.6, 0.6, 1.45)], y=T, kante=0.03, ersetzt=False, fach=F, holz=H, stein=H, t=-0.04)
    h.dazu("zwerchdach", 7, [(m - b - 0.6, -0.82), (m, 3.2), (m + b + 0.6, -0.82)], 6.0, T, "Schiefer", 0.75, H)
    h.dazu("rueckgiebel", 7, [(m - b - 0.4, -0.5), (m, 3.25), (m + b + 0.4, -0.5)], T, 5.98, "Schiefer")
    h.dazu("kamin", h.bei(7, 6.6, 3.2), 8.0, 10.2, f=7, stoff="Schiefer")
    return dict(kranz=False)


def dachfenster(h, f, xs, T, hoch, einzug, b=0.8, u=0.2, o=0.52, stoff="Glatt#4a545c"):
    """Liegende Dachfenster in der steilen Fläche von mansarddach(ring, T, hoch, einzug)"""
    P = lambda x, a: (lambda p: (p[0], p[1], T + hoch * a + 0.05))(h._pkt(f, x, einzug * 0.55 * a / 0.62 - 0.05))  # noqa: E731
    h.dazu("dachstueck", [t for x in xs for t in ((P(x - b / 2, u), P(x + b / 2, u), P(x + b / 2, o)), (P(x - b / 2, u), P(x + b / 2, o), P(x - b / 2, o)))], stoff, fern=False)


@V.haus("lh1", "Em3Z", S4)
def lh1(h):
    """Ludwig-Hartmann-Straße 1. Foto Ludwig-Hartmann-Straße 1.JPG. Eckhaus mit rundbogigem Erdgeschoss, schmale dreigeschossige Ecke mit Eingang, Freitreppe und Balkon, Schiefermansarde mit dichter Gaubenreihe.
    ANNAHME: Rückseite und Treppenhausvorbau"""
    P, ST, T = "Putz#cbb9a0", "Stein#b9ab90", 8.3
    A = stil(P, [(0.9, 0.75, 2.2, dict(form="rund")), (4.75, 0.8, 2.05)], sockel=0.8, stein=ST, b=0.85, baender=[(4.35, 0.25, 0.1)])
    abheben(h, 0, y=T)
    k = h.kanten
    D3 = [*A["reihen"], dict(y=8.45, stoff=P, br=0.6, fh=1.85)]
    vb = lambda *w: dict(oben=10.9, reihen=D3, achsen=list(w))  # noqa: E731
    h.rundum(A, {0: dict(oben=11.5, reihen=D3, achsen=[fenster(1.755, dict(art="tuer", b=1.3, form="rund", ab=0.95, bis=3.75, tuer="Holzdunkel"), dict(art="balkon", b=1.35, bb=3.3, bt=1.1), dict(doppel=True, b=0.75))]),
                 1: [e(1.7), e(5.4), e(7.8), e(10.2), e(12.5)], 2: [e(2.8)], 3: vb(), 4: vb(), 5: vb(fenster(1.5, dict(b=0.9), dict(b=0.9), dict(b=0.9))), 6: vb(), 7: vb(), 8: [e(2.4), e(5.4), e(8.2)], 9: [e(1.6), e(3.3), e(5.0), e(6.7), e(8.4), e(12.0)]})
    R = ring(h, 0, 1, 2, 8, 9)
    h.dazu("mansarddach", R, T, 2.9, 1.1, 1.4, "Schiefer")
    h.dazu("traufe_an", R + R[:1], T + 0.02, True, 0.42, 0.5)
    q = risalit(h, 0, 0.0, 3.51, 3.2, T - 0.3, 11.5, P)
    h.dazu("traufe_an", q + q[:1], 11.52, True, 0.32, 0.4)
    h.dazu("walmdach", q, 11.55, 1.2, 0.2, "Schiefer", ST)
    h.dazu("aufbau", [k[7][1], h._pkt(5, 3.6, 2.6), h._pkt(5, -0.6, 2.6), k[3][0], k[3][1], k[4][1], k[5][1], k[6][1]], T - 0.3, 10.9, P, "Dachbahn", innen=4)
    for x in (2.0, 3.65, 5.3, 6.95, 8.6):
        h.dazu("dachgaube", 9, x, T + 0.5, b=0.8, h=1.5, t=0.3, giebel=True, tief=1.6, stein=ST)
    dachfenster(h, 1, (5.4, 7.6, 9.8, 12.0), T, 2.9, 1.1)
    h.dazu("treppe", 0, 1.755, 2.6, 0.95, 6)
    h.dazu("kamin", h.bei(1, 7.0, 4.6), 11.0, 13.6, f=1)
    return dict(kranz=False)


@V.haus("lh5", "BywJ", S4)
def lh5(h):
    """Ludwig-Hartmann-Straße 5. Foto Ludwig-Hartmann-Straße 5.JPG. Beiderseits zweigeschossige verglaste Vorbauten mit roten Rahmen und Dachbalkon, in der Mitte Giebel mit Rundbogenfenster über dem Eingang unter gewölbtem Blechdach, weit überstehendes Walmdach.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, L, D, H = "Putz#cdbd97", "Stein#c3b592", 12.34, 8.6, "Dach#8a4b3c", "Holzbraun"
    A = stil(P, [(1.0, 0.8, 2.05), (5.0, 0.8, 2.05), (8.75, 0.75, 1.95)], sockel=0.9, stein=ST, rahmen="Fensterrot", b=0.95, baender=[(4.75, 0.2, 0.08)])
    abheben(h, 0, 1, 2, y=T)
    abheben(h, 3, 4, y=L)
    stueck(h, 8, 1.77)
    stueck(h, 2, 12.6)
    k = h.kanten
    lo = lambda *w: dict(oben=L, baender=[(4.3, 0.35, 0.08)], achsen=list(w))  # noqa: E731
    gl = fenster(2.55, dict(doppel=True, b=1.75, br=0.05, fh=2.95, gewaende=None), dict(b=4.1, br=0.1, fh=2.6, teilung="drei", gewaende=None))
    se = fenster(0.88, dict(b=1.15, br=0.05, fh=2.95, gewaende=None), dict(b=1.15, br=0.1, fh=2.6, gewaende=None))
    do = dict(doppel=True, b=0.7)
    h.rundum(A, {2: [e(2.0), e(5.6), e(9.4)], 3: lo(se), 4: lo(gl), 5: lo(), 6: [fenster(3.2, dict(art="tuer", b=1.4, bis=3.6, tuer="Holzrot"), None, None), fenster(1.7, None, {}, do), fenster(4.7, None, {}, do)], 7: lo(), 8: lo(gl), 9: lo(se),
                 10: [fenster(2.3, None, dict(b=1.8, br=1.35, fh=1.25, form="korb"), None), fenster(7.4, {}, {}, do), fenster(10.4, do, do, do)], 11: [], 12: [e(2.3)]})
    tu = dict(doppel=True, b=0.95, br=0.05, fh=2.5)
    for a, b in ((k[3][0], k[5][1]), (k[7][0], k[9][1])):
        h.front(a, b, {**A, "oben": T, "baender": [], "achsen": [fenster(2.55, None, None, tu)], "steilbis": False})
    h.dazu("altan", [k[3][0], k[4][0], k[4][1], k[5][1]], L + 0.05, "gitter")
    h.dazu("altan", [k[7][0], k[8][0], k[8][1], k[9][1]], L + 0.05, "gitter")
    R = ring(h, 6, 10, 13, 2)
    h.dazu("walmdach", R, T, 4.6, 0.0, D, H)
    h.dazu("klebdach", [k[6][1], R[1], R[2], R[3], R[0], k[6][0]], T - 0.35, 0.95, 0.5, D, H)
    m = 3.195
    G = [(0.0, 0.0), (0.0, 0.7), (m, 3.2), (6.39, 0.7), (6.39, 0.0)]
    h.dazu("giebelwand", 6, G, P, [(m, 1.2, 0.75, 1.95, "rund")], y=T, first=(m, 3.0), tiefe=5.0, kante=0.16, ersetzt=False, stein=ST)
    h.dazu("steinfeld", 6, [(0.0, 6.39, T - 0.1, T + 0.12), (0.9, 5.5, 8.1, 8.6), (0.15, 0.5, T + 0.12, T + 0.75), (5.9, 6.25, T + 0.12, T + 0.75)], ST, 0.07)
    h.dazu("steinfeld", 10, [(x, x + 0.25, 8.75, 11.7) for x in (6.1, 8.7, 9.2, 11.8)] + [(5.7, 12.4, 11.7, 11.9), (5.3, 5.6, 0.9, 11.9)], ST, 0.06, fern=False)
    h.dazu("tonne", 6, 2.15, 4.25, 3.75, 0.85, -1.25, 0.0, "Schiefer#8a9096", stirn="Schiefer#8a9096")
    h.dazu("zwerchhaus", 10, 2.2, 4.9, T + 0.75, T + 2.2, [(x, 0.75, T + 0.95, T + 2.05) for x in (2.75, 3.55, 4.35)], "walm", 0.6, 3.6, "Schiefer", "Schiefer", t=1.1, stein="Fensterrot")
    for f, x, t in ((6, 0.4, 3.2), (10, 3.2, 5.2)):
        h.dazu("kamin", h.bei(f, x, t), 13.4, 17.2, f=f)
    return dict(dach=D, kranz=False)


@V.haus("lh7", "CE3r", S4)
def lh7(h):
    """Ludwig-Hartmann-Straße 7. Foto Ludwig-Hartmann-Straße 7.JPG. Rosafarbener dreigeschossiger Bau mit Mittelrisalit, beiderseits offene weiße Holzloggien über zwei Geschosse mit Balkon darüber.
    ANNAHME: Rückseite, rechte Loggia (hinter dem Baum) wie die linke"""
    P, ST, T, W = "Putz#c79f8a", "Stein#b9ab93", 12.6, "Fensterweiss"
    A = stil(P, [(1.3, 0.75, 2.1), (5.05, 0.75, 2.1), (8.8, 0.7, 2.0)], sockel=1.15, stein=ST, b=1.0, baender=[(4.7, 0.2, 0.06)])
    abheben(h, 0, 1, 2, 3, y=T)
    k = h.kanten
    M = lambda x: h._pkt(1, x, 0.0)  # noqa: E731
    br = dict(b=1.3, dach="gerade")
    h.rundum(A, {0: [e(1.8), e(4.8), e(8.0), e(11.0)], 1: [], (2, 4): "weg", 5: dict(oben=T, achsen=[e(0.95, b=0.7), fenster(2.95, br, br, dict(b=1.3)), e(4.95, b=0.7)]), (6, 8): "weg", 9: [], 10: [e(2.0), e(5.0), e(8.0), e(11.0)]})
    fr = {**A, "oben": T, "steilbis": False}
    tu = dict(b=0.95, br=0.05, fh=2.75)
    h.front(M(1.01), M(5.31), {**fr, "achsen": [fenster(1.2, tu, tu, tu), fenster(3.1, tu, tu, tu)]})
    h.front(M(5.31), k[5][0], {**fr, "achsen": []})
    h.front(k[5][1], M(11.21), {**fr, "achsen": []})
    h.front(M(11.21), k[9][0], {**fr, "achsen": [fenster(1.2, tu, tu, tu), fenster(3.1, tu, tu, tu)]})
    for a, b in ((1.05, 5.28), (11.24, 15.45)):
        for y, hh in ((1.3, 3.72), (5.05, 3.72)):
            h.dazu("laube", 1, a, b, y, 1.8, hh, 2, "docken", W, dach=None, pfosten=0.16, buege=0.95, kragen=False, unterbau="Sockelstein" if y < 2 else None)
        h.dazu("laube", 1, a - 0.08, b + 0.08, 8.8, 1.92, 0.95, 1, "docken", W, dach=None, buege=0.0, kragen=False)
        h.dazu("steinfeld", (h._pkt(1, a, -1.8), h._pkt(1, b, -1.8)), [(x, x + 0.05, y, y + 0.55) for y in (4.2, 7.95) for x in np.arange(0.2, b - a - 0.2, 0.22)] + [(0.1, b - a - 0.1, y, y + 0.05) for y in (4.2, 7.95)], W, 0.03, fern=False)
    h.dazu("walmdach", ring(h, 1, 10, 11, 0), T, 3.9, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 5, 0.0, 5.9, 5.5), T, 1.7, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 13, 0.0, 5.77, 5.5), T, 1.7, 0.0, "Schiefer", ST)
    Z = [k[0][0], k[0][1], M(5.31), k[5][0], k[5][1], M(11.21), k[9][1], k[10][1], k[11][1], k[12][1], k[13][1], k[14][1]]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.42, 0.55)
    h.dazu("kamin", h.bei(1, 5.0, 6.0), 14.6, 17.6, f=1)
    return dict(kranz=False)


@V.haus("lh9", "IZFT", S4)
def lh9(h):
    """Ludwig-Hartmann-Straße 9. Fotos Ludwig-Hartmann-Straße 9.JPG, 2024-08-03 Ludwig-Hartmann-Straße 9, Dresden-Neugruna.jpg. Ockerfarbener dreigeschossiger Bau, an beiden Enden der Straßenfront vieleckige Standerker aus grauem Holz mit großen Fenstern unter weit überstehendem Dach.
    ANNAHME: Rückseite und Nordostseite"""
    P, ST, T, G = "Putz#d0a77a", "Stein#a39a88", 12.3, "Glatt#8d9193"
    A = stil(P, [(1.1, 0.85, 2.05, dict(form="segment")), (4.9, 0.75, 2.05, dict(dach="segment")), (8.6, 0.75, 1.95)], sockel=1.0, stein=ST, rahmen="Fensterdunkel", b=0.98, baender=[(4.45, 0.22, 0.08), (8.2, 0.1, 0.05)])
    abheben(h, 0, y=T)
    er = lambda x=None, b=1.0: dict(oben=T + 0.15, wandstoff=G, stein=G, rahmen="Glatt#a9adad", baender=[(1.55, 0.12, 0.05), (4.1, 0.4, 0.1), (5.2, 0.1, 0.05), (7.85, 0.4, 0.1), (8.95, 0.1, 0.05), (11.9, 0.35, 0.1)], achsen=[] if x is None else [fenster(x, dict(b=b, br=0.75, fh=2.15, form="rund" if b > 1.2 else "gerade"), dict(b=b, br=0.6, fh=2.25, form="korb" if b > 1.2 else "gerade", dach=None), dict(b=b, br=0.6, fh=2.3), gw=0.09)])  # noqa: E731
    h.rundum(A, {0: [e(2.8)], 2: [e(1.8), e(4.8), e(7.8), e(10.6)], 3: er(0.54, 0.62), 4: er(0.97, 1.5), 5: er(0.83, 0.9), 6: [e(x) for x in (1.15, 3.05, 4.95, 6.85, 8.75)], 7: er(), 8: er(0.62, 0.75), 9: er(1.0, 1.55), 10: er(0.52, 0.62), 11: [e(2.4), e(4.9, b=0.8)], 12: [], 13: [e(1.7), e(5.0)], 14: [], 15: [e(2.8)]})
    R = ring(h, 6, 13, 16, 2)
    h.dazu("mansarddach", R, T, 4.5, 6.4, 0.0, "Schiefer", "Dachbahn")
    h.dazu("untersicht", R, T - 0.02, P)
    k = h.kanten
    Z = [k[6][0], k[6][1]]
    h.dazu("traufe_an", Z, T + 0.02, False, 0.42, 0.55)
    h.dazu("traufe_an", [k[i][0] for i in range(11, 21)] + [k[0][0], k[1][0], k[2][0], k[2][1]], T + 0.02, False, 0.42, 0.55)
    for f, a, b in ((4, -0.8, 2.55), (9, -0.95, 2.8)):
        h.dazu("walmdach", block(h, f, a, b, 3.4), T + 0.2, 0.95, 0.75, "Schiefer", "Holzbraun")
        h.dazu("steinfeld", f, [(0.0, 0.1, 1.2, T - 0.4), (math.dist(*k[f]) - 0.1, math.dist(*k[f]), 1.2, T - 0.4)], G, 0.05, fern=False)
    h.dazu("zwerchhaus", 6, 3.3, 6.0, T + 0.55, T + 2.0, [(x, 0.85, T + 0.7, T + 1.85) for x in (4.1, 5.2)], "walm", 0.55, 3.6, "Holzdunkel", "Schiefer", t=0.7, stein="Holzdunkel")
    h.dazu("kamin", h.bei(6, 5.0, 7.5), 15.0, 18.2, f=6)
    return dict(kranz=False)


@V.haus("lh11", "BwS0", S4)
def lh11(h):
    """Ludwig-Hartmann-Straße 11. Foto Ludwig-Hartmann-Straße 11.JPG. Heller dreigeschossiger Bau, zwei schmale Risalite mit Rundbogenloggia und dunklem Holzbalkon im obersten Geschoss unter weit überstehenden steilen Giebeldächern, an der Seite Blendfenster.
    ANNAHME: Rückseite und Nordostseite, Erdgeschoss hinter den Bäumen"""
    P, ST, T, H, HR = "Putz#c6c5bf", "Stein#a89f8b", 12.5, "Holzdunkel", "Glatt#5a352b"
    A = stil(P, [(1.0, 0.85, 2.1), (4.85, 0.8, 2.1, dict(dach="segment")), (8.65, 0.8, 1.95)], sockel=0.9, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(4.35, 0.25, 0.1)])
    abheben(h, 0, y=T)
    ri = lambda: [fenster(2.03, dict(drilling=True, b=0.85, b2=0.6), dict(art="balkon", b=1.7, bb=3.0, bt=0.7, brust="steindocken", dach=None), dict(art="loggia", bb=2.6, ab=0.02, bis=3.7, bogen="rund", platte=0))]  # noqa: E731
    h.rundum(A, {0: [e(2.6)], 2: [e(2.0), e(5.0), e(8.4)], 3: [], 4: [], 5: ri(), 6: [], 7: [e(x) for x in (0.95, 2.85, 4.75, 6.67)], 8: [], 9: ri(), 10: [], 11: [], 12: [], 13: [], 14: [e(1.3), e(3.05), e(4.8)], 15: [], 16: [e(1.5), e(3.8)], 17: [e(2.2), e(5.6), e(8.6), e(11.6), e(14.8)]})
    for y in (1.85, 5.65, 9.45):                                           # Blendfenster
        h.dazu("steinfeld", 12, [(1.85, 2.02, y, y + 1.95), (2.95, 3.12, y, y + 1.95), (1.75, 3.22, y + 1.95, y + 2.15), (1.75, 3.22, y - 0.14, y)], ST, 0.07)
    R = ring(h, 7, 14, 17, 2)
    h.dazu("mansarddach", R, T, 4.1, 5.8, 0.0, "Schiefer", "Dachbahn")
    h.dazu("untersicht", R, T - 0.02, P)
    k = h.kanten
    h.dazu("traufe_an", [k[7][0], k[7][1]], T + 0.02, False, 0.42, 0.55)
    h.dazu("traufe_an", [k[i][0] for i in range(11, 18)] + [k[0][0], k[1][0], k[2][0], k[3][0], k[3][1]], T + 0.02, False, 0.42, 0.55)
    for f in (5, 9):
        L = math.dist(*k[f])
        m = L / 2
        h.dazu("giebelwand", f, [(0.0, 0.0), (0.0, 0.35), (m, 2.75), (L, 0.35), (L, 0.0)], P, [], y=T, kante=0.03, ersetzt=False)
        h.dazu("kasten", f, 0.0, L, 0.02, 0.5, T - 0.1, T + 0.34, P)
        K = [(-0.75, -0.55), (m, 2.8), (L + 0.75, -0.55)]
        h.dazu("zwerchdach", f, K, 5.0, T, "Schiefer", 1.05, H)
        h.dazu("rueckgiebel", f, K, T, 4.98, "Schiefer")
        h.dazu("steinfeld", f, [(0.0, 0.32, 4.7, T), (L - 0.32, L, 4.7, T)], P, 0.07)
        h.dazu("laube", f, 0.62, L - 0.62, 8.65, 0.5, 0.95, 1, "docken", HR, dach=None, buege=0.0, kragen=True)
    h.dazu("kamin", h.bei(7, 3.8, 8.0), 16.0, 18.4, f=7)
    return dict(kranz=False)


@V.haus("lh16", "CLWF", S4)
def lh16(h):
    """Ludwig-Hartmann-Straße 16. Foto Ludwig-Hartmann-Straße 16 08-2012.jpg. Zweigeschossige Villa in Weiß mit mintgrünem Mittelteil, links verglaste Loggien über beide Geschosse mit Balustrade, Gauben mit Sandsteinrahmen.
    ANNAHME: rechter Teil hinter dem Baum, Garten- und Nordostseite"""
    P, GR, ST, T = "Putz#ccd3d1", "Putz#a8dab7", "Stein#b5a98f", 9.93
    A = stil(P, [(1.2, 0.8, 2.15), (5.25, 0.8, 2.2, dict(dach="gerade"))], sockel=1.0, stein=ST, b=0.95)
    gl = dict(b=3.1, br=0.45, fh=2.9, teilung="drei", gewaende=None, dach=None)
    h.rundum(A, {2: [e(1.6), e(4.4), e(7.4), fenster(10.6, dict(form="rund"), dict(form="rund", b=0.85, dach=None)), e(13.9, b=0.75)],
                 3: dict(felder=[(0.0, 4.95, {}), (4.95, 9.09, {"wand": GR})], achsen=[fenster(2.48, dict(gl), dict(gl)), fenster(7.0, dict(b=1.05, dach="segment"), dict(drilling=True, b=0.95, b2=0.5, dach="dreieck"))]), 4: [], 5: [e(2.3)]})
    h.dazu("steinfeld", 3, [(0.0, 0.75, 1.0, 9.4), (4.2, 4.95, 1.0, 9.4), (0.75, 4.2, 4.35, 4.75)], P, 0.09)
    h.dazu("steinfeld", 3, [(-0.05, 0.85, y, y + 0.16) for y in (4.3, 8.3)] + [(4.1, 5.0, y, y + 0.16) for y in (4.3, 8.3)], P, 0.16, fern=False)
    h.dazu("steinfeld", 3, [(0.8, 4.15, 8.62, 8.85)], "Holzbraun", 0.1)
    for y in (1.1, 5.0):
        h.dazu("kasten", 3, 0.8, 4.15, -0.32, 0.0, y - 0.15, y, ST)
        h.dazu("bruestung", [h._pkt(3, 0.9, -0.18), h._pkt(3, 4.05, -0.18)], y, "steindocken", ST, hoch=0.68, pfosten=0.2)
    h.dazu("kasten", 3, 1.0, 3.95, -0.4, -0.2, 5.7, 5.9, "Glatt#7a4a34", fern=False)
    for f, x in ((3, 5.9), (2, 11.8), (2, 3.6), (0, 7.5)):
        h.dazu("dachgaube", f, x, T + 0.55, b=0.8, h=1.35, t=0.55, giebel=False, gesims=True, tief=2.6, stein=ST)
        h.dazu("kasten", f, x - 0.75, x + 0.75, 0.45, 1.6, T + 2.2, T + 2.32, "Schiefer", fern=False)
    h.dazu("kamin", h.bei(3, 3.0, 6.0), 12.0, 14.0, f=3, stoff="Schiefer")
    return dict(dach="Schiefer")


@V.haus("lh18", "I75f", S4)
def lh18(h):
    """Ludwig-Hartmann-Straße 18. Foto Ludwig-Hartmann-Straße 18 Dresden.JPG. Ockerfarbene Villa mit hellen Wandstreifen, rotem Mansarddach mit kleinen Bogengauben, an der Seite geschweifter Giebel mit Rundfenster über dem Eingangsvorbau, grüne Fensterläden und Relieftafel.
    ANNAHME: Garten- und Südwestseite"""
    P, ST, T, D = "Putz#d8b388", "Stein#bdb8ae", 7.8, "Dach#a8604f"
    A = stil(P, [(1.0, 0.8, 1.9), (4.7, 0.75, 1.6)], sockel=0.5, stein=ST, b=0.95)
    abheben(h, 1, 2, y=T)
    k = h.kanten
    N = (k[14][1], k[1][1])
    h.rundum(A, {0: [fenster(1.3, dict(b=0.7), None), fenster(3.4, dict(art="tuer", b=1.05, bis=3.0), None)], 2: [e(1.4), e(3.7)], 3: [e(1.7)], 5: [e(2.4)], 7: [e(1.9)], 8: [e(2.2), e(5.6), e(9.6), e(13.2)], 9: [], 10: [], 11: [fenster(2.5, dict(doppel=True, b=1.0), dict(b=1.15, form="segment", dach="segment"))], 12: [], 13: [], 14: [fenster(2.7, {}, dict(b=0.85, br=1.5, fh=0.95))]})
    h.front(*N, {**A, "oben": T, "achsen": [fenster(1.0, None, dict(b=0.55)), fenster(2.6, None, dict(b=0.8)), fenster(4.2, None, dict(b=0.55))], "steilbis": False})
    li = [(9, 0.0, 0.5), (9, 3.1, 3.66), (13, 0.0, 0.5), (13, 2.75, 3.42), (14, 0.0, 0.65), (14, 4.95, 5.35)]
    for f, a, b in li:
        h.dazu("steinfeld", f, [(a, b, 0.5, T - 0.75)], ST, 0.05)
        h.dazu("steinfeld", f, [(a - 0.02, b + 0.02, T - 0.75, T - 0.2)], "Stein#a9a396", 0.09, fern=False)
    laeden(h, 11, (2.5,), 5.45, 7.05, 1.15, "Fenstergruen", 0.5)
    laeden(h, 11, (2.5,), 1.8, 3.7, 2.2, "Fenstergruen", 0.5)
    h.dazu("steinfeld", 11, [(1.4, 3.6, 4.05, 5.05)], "Stein#8f8c84", 0.06)
    h.dazu("steinfeld", 11, [(x, x + 0.22, 4.2, 4.2 + z) for x, z in ((1.55, 0.6), (1.95, 0.7), (2.35, 0.55), (2.75, 0.7), (3.2, 0.6))], "Stein#a5a196", 0.1, fern=False)
    R = ring(h, 13, 14, 7, 8)
    h.dazu("mansarddach", R, T, 3.0, 1.5, 2.2, D)
    h.dazu("untersicht", R, T - 0.02, P)
    h.dazu("traufe_an", R + R[:1], T + 0.02, True, 0.5, 0.25, "Stein#8d857a")
    G = schweif(2.6, [(2.5, 0.0), (2.5, 1.7), (2.05, 1.85), (1.65, 2.05, -0.1), (0.0, 3.05, 0.27)])
    h.dazu("giebelwand", N, G, P, [(2.6, 1.05, 0.75, 2.2, "rund")], y=T, first=(2.6, 2.5), tiefe=3.6, kante=0.14, ersetzt=False, stein=ST)
    F = (R[0], R[1])
    for f, x in ((F, 1.9), (F, 6.0), (F, 10.4), ((R[3], R[0]), 5.0), ((R[3], R[0]), 11.0)):
        h.dazu("zwerchhaus", f, x - 0.5, x + 0.5, T + 0.8, T + 1.2, [(x, 0.7, T + 0.84, T + 1.18)], "segment", 0.4, 1.6, "Holzdunkel", "Schiefer", t=0.42, stein="Holzdunkel", rahmen="Fensterdunkel")
    h.dazu("kamin", h.bei(13, 0.5, 5.2), 11.0, 14.0, b=1.0, t=0.65, f=13)
    return dict(dach=D, kranz=False)


@V.haus("lh20", "GQdo", S4)
def lh20(h):
    """Ludwig-Hartmann-Straße 20. Foto Ludwig-Hartmann-Straße 20 Dresden.JPG. Eingeschossige Villa mit Schiefermansarde, in der Mitte zweigeschossiger vieleckiger Vorbau mit Freitreppe, umlaufendem Balustradenbalkon und zurückgesetztem Obergeschoss vor einem höheren Mittelbau mit Attika.
    ANNAHME: Fenster der seitlichen Teile (hinter Bäumen), Garten- und Seitenfronten"""
    P, W, T = "Putz#c0ccb6", "Stein#c9c7ba", 4.35
    A = stil(P, [(1.0, 0.8, 2.0)], sockel=0.9, stein=W, rahmen="Fensterdunkel", b=1.0)
    abheben(h, 0, 1, y=T)
    k = h.kanten
    vo = lambda *w: dict(oben=T, wandstoff=W, baender=[(3.7, 0.12, 0.06)], achsen=list(w))  # noqa: E731
    h.rundum(A, {7: [e(1.6)], 8: vo(e(1.2, b=0.8, br=0.2, fh=2.4)), 9: vo(e(1.01, art="tuer", b=1.15, ab=1.0, bis=3.5, tuer="Holzdunkel", tuerglas=True)), 10: vo(e(1.0, b=0.8, br=0.2, fh=2.4)), 11: vo(), 12: [e(2.1)], 0: [e(2.0), e(5.0), e(7.6)], 6: [e(1.8), e(4.6), e(7.2)]})
    for f in (0, 5, 6, 7, 12, 1):
        h.dazu("steinfeld", f, [(0.0, math.dist(*k[f]), 3.55, 3.85)], W, 0.04)
    R = ring(h, 12, 0, 1, 6)
    h.dazu("mansarddach", R, T, 2.85, 0.95, 1.3, "Schiefer")
    h.dazu("traufe_an", R + R[:1], T + 0.02, True, 0.35, 0.35, W)
    C = (k[8][0], k[11][1])
    n_ = math.dist(*C)
    B = block(h, C, -0.05, n_ + 0.05, 7.4)
    h.dazu("aufbau", B, T, 8.6, W)
    h.dazu("traufe_an", B + B[:1], 8.62, True, 0.35, 0.4, W)
    h.dazu("aufbau", block(h, C, 0.3, n_ - 0.3, 6.9), 8.6, 9.35, W)
    B2 = block(h, C, 0.3, n_ - 0.3, 6.9)
    h.dazu("traufe_an", B2 + B2[:1], 9.37, True, 0.16, 0.2, W)
    Q = [k[8][0], k[8][1], k[9][1], k[10][1], k[11][1]]
    h.dazu("altan", Q, T + 0.05, "steindocken", W)
    c = (np.asarray(k[8][0]) + np.asarray(k[11][1])) / 2
    q = [c + (np.asarray(p) - c) * 0.8 for p in Q]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        l_ = math.dist(a, b)
        h.front(a, b, {**A, "oben": 7.15, "sockel": T, "reihen": [dict(y=T, stoff=W, br=0.45, fh=2.0)], "baender": [(6.9, 0.2, 0.08)], "achsen": [e(l_ / 2, b=1.0 if i == 1 else 0.75)] if l_ > 1.2 else [], "steilbis": False})
    h.dazu("mansarddach", q, 7.15, 0.55, 0.7, 0.0, "Schiefer")
    h.dazu("traufe_an", q, 7.17, False, 0.25, 0.25, W)
    h.dazu("treppe", 9, 1.01, 1.6, 1.0, 6)
    for f, x in ((7, 1.75), (12, 1.95), (0, 2.6), (0, 6.4), (6, 2.6), (6, 6.4)):
        h.dazu("dachgaube", f, x, T + 0.5, b=0.95, h=1.45, t=0.2, giebel=False, gesims=True, tief=1.6, stein=W)
    return dict(kranz=False)


@V.haus("lh23", "IPBK", S4)
def lh23(h):
    """Ludwig-Hartmann-Straße 23. Fotos Ludwig-Hartmann-Straße 23.JPG, Ludwig-Hartmann-Straße 23, Dresden (2165).jpg. Hellgrün verputzte Villa, links zweigeschossige verglaste Holzveranda mit grünen Bogenfeldern, daneben Risalit mit flachem Dreiecksgiebel und drei Steinaufsätzen, rechte Kante gequadert.
    ANNAHME: Garten- und Seitenfronten"""
    P, ST, H, T = "Putz#c3cbb0", "Stein#bdb387", "Glatt#5e604c", 9.29
    A = stil(P, [(1.2, 0.8, 1.95), (4.95, 0.8, 2.0, dict(dach="dreieck"))], sockel=1.0, stein="Stein#bdb496", b=1.0)
    ve = fenster(0, dict(b=1.32, br=0.85, fh=2.35, form="korb", gewaende=None), dict(b=1.32, br=0.95, fh=2.55, form="korb", dach=None, gewaende=None))
    X = (0.92, 2.47, 4.02)
    h.rundum(A, {1: dict(wandstoff=H, sockelstoff=H, rahmen="Glatt#8f9080", baender=[(4.55, 0.25, 0.1), (5.7, 0.1, 0.06), (1.9, 0.1, 0.06)], stein=H, achsen=[{**ve, "x": x} for x in X]), 2: [], 3: [e(1.55), e(4.25)], 4: [], 5: [e(2.5)]})
    for y in (3.72, 7.75):
        for x in X:
            h.dazu("lunette", 1, x, y, 1.2, 0.62, "Glatt#7fa58a", 0.0)
    h.dazu("steinfeld", 1, [(x - 0.09, x + 0.09, 1.0, T - 0.5) for x in (0.09, 1.7, 3.24, 4.85)], H, 0.12)
    h.dazu("steinfeld", 1, [(x - 0.02, x + 0.02, y, y + 0.8) for y in (1.05, 4.85) for x in np.arange(0.35, 4.8, 0.2)], "Glatt#47493a", 0.03, fern=False)
    m = 2.91
    h.dazu("giebelwand", 3, [(0.0, 0.0), (m, 1.75), (2 * m, 0.0)], P, [], y=T + 0.1, first=(m, 1.6), tiefe=4.4, kante=0.22, ersetzt=False, stein="Stein#8b8e62")
    h.dazu("lunette", 3, m, T + 0.5, 0.55, 0.65, ST, 0.12)
    for x, y in ((0.15, 0.1), (m, 1.8), (2 * m - 0.15, 0.1)):
        h.dazu("kasten", 3, x - 0.22, x + 0.22, -0.2, 0.24, T + y, T + y + 0.45, ST)
        h.dazu("knauf", h.bei(3, x, 0.02), T + y + 0.45, 0.7, ST)
    for y0, y1 in ((1.0, 4.4), (4.9, 8.6)):
        qsteine(h, 5, 4.95, y0, y1, "Stein#cbc9bb", 0.62, 0.34, 0.6)
        qsteine(h, 6, 0.3, y0, y1, "Stein#cbc9bb", 0.62, 0.34, 0.6)
    h.dazu("kamin", h.bei(3, 4.0, 7.5), 10.8, 12.8, f=3)
    return dict(dach="Dach#7b5548")


@V.haus("lh26", "IgzE", S4)
def lh26(h):
    """Ludwig-Hartmann-Straße 26. Foto Ludwig-Hartmann-Straße 26 08-2012.jpg. Weiße Villa mit geschweiftem Giebel und Kugelaufsatz, links breite Loggienbögen in beiden Geschossen, im Erdgeschoss Rundbogenfenster, blaugrüne Fensterrahmen, rotes Ziegeldach.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, D = "Putz#d1d0ca", "Stein#b3a78f", 9.49, "Dach#a4553f"
    A = stil(P, [(1.2, 0.75, 2.15, dict(form="rund")), (5.1, 0.85, 1.95, dict(dach="gerade"))], sockel=1.0, stein=ST, rahmen="Fenstertuerkis", b=0.95)
    abheben(h, 2, y=5.47, decke="Dachbahn")
    h.rundum(A, {8: [e(1.6), e(4.4), e(7.2), fenster(10.2, {}, dict(dach=None)), fenster(13.2, dict(b=0.75), dict(b=0.75, form="rund", dach=None))],
                 9: [fenster(2.2, dict(b=2.8, br=0.2, fh=2.75, form="korb", teilung="drei"), dict(b=2.75, br=0.75, fh=2.2, form="korb", teilung="drei", dach=None, gw=0.3))], 10: [],
                 11: [fenster(2.6, dict(b=1.35, br=0.6, fh=2.35), dict(b=1.45, teilung="drei")), e(7.2)]})
    h.dazu("steinfeld", 9, [(0.35, 3.95, 5.55, 5.75), (0.5, 3.8, 5.2, 5.35)], ST, 0.14)
    h.dazu("steinfeld", 9, [(x, x + 0.16, 5.35, 5.55) for x in np.arange(0.7, 3.6, 0.32)], ST, 0.1, fern=False)
    m = 2.62
    G = schweif(m, [(2.62, 0.0), (2.55, 0.35), (1.5, 2.45, -0.24), (1.28, 3.35), (0.95, 3.75, -0.12), (0.0, 4.45, 0.32)])
    h.dazu("giebelwand", 11, G, P, [(m, 0.72, 0.85, 2.25, "rund")], y=T, first=(m, 3.4), tiefe=5.6, kante=0.2, ersetzt=False, stein=ST)
    h.dazu("knauf", h.bei(11, m, 0.17), T + 4.45, 0.95, ST)
    h.dazu("steinfeld", 11, [(0.0, 5.24, T - 0.2, T + 0.2)], P, 0.06)
    for x in (0.25, 5.1):
        h.dazu("kasten", 11, x - 0.3, x + 0.3, -0.45, 0.0, T - 0.65, T - 0.05, ST)
        h.dazu("kasten", 11, x - 0.42, x + 0.42, -0.55, 0.0, T - 0.02, T + 0.2, D)
    h.dazu("aufbau", block(h, 5, 0.0, 5.06, 3.94), 5.2, 5.47, P)
    h.dazu("traufe_an", [h._pkt(11, 5.35, 0.0), h.kanten[11][1]], T + 0.02, False, 0.42, 0.5)
    h.dazu("kamin", h.bei(8, 6.0, 5.0), 11.5, 14.4, f=8)
    return dict(dach=D, kranz_ohne=(11,))


@V.haus("lh30", "Brba", S4)
def lh30(h):
    """Ludwig-Hartmann-Straße 30. Foto Ludwig-Hartmann-Straße 30 Dresden.JPG. Blassgrüne Villa mit Mittelrisalit, im Erdgeschoss Muschelbögen und Dreiecksgiebel über den Fenstern, im Obergeschoss gerade Verdachungen auf Konsolen, Eckquader im Erdgeschoss.
    Hausinschrift weggelassen. ANNAHME: Eingang an der Nordostseite, Garten- und Südwestseite"""
    P, ST, T = "Putz#bdc9c1", "Stein#c6bf9f", 8.95
    A = stil(P, [(1.35, 0.6, 2.05, dict(dach="dreieck")), (4.95, 0.75, 2.1, dict(dach="gerade"))], sockel=1.1, stein=ST, b=1.05, baender=[(5.0, 0.14, 0.05)])
    abheben(h, 0, 1, y=T)
    k = h.kanten
    mu = dict(dach="segment")
    h.rundum(A, {0: [fenster(1.5, dict(art="tuer", b=1.1, bis=3.7, dach=None), {}), e(3.9)], 4: [e(2.2)], 10: [e(1.8), e(4.6), e(7.4), e(10.2)], 11: [e(2.15)], 12: [], 13: [fenster(1.35, mu, {}), fenster(3.95, mu, {})], 14: [], 15: [e(1.75)]})
    for x in (1.35, 3.95):
        h.dazu("lunette", 13, x, 4.32, 1.5, 0.62, ST, 0.13)
        for w in (-0.45, -0.15, 0.15, 0.45):
            h.dazu("steinfeld", 13, [(x + w - 0.03, x + w + 0.03, 4.36, 4.62)], "Stein#a89f80", 0.15, fern=False)
    for f, X in ((11, (2.15,)), (13, (1.35, 3.95)), (15, (1.75,))):
        for x in X:
            h.dazu("steinfeld", f, [(x + w - 0.09, x + w + 0.09, 5.15, 5.6) for w in (-0.55, 0.55)], ST, 0.14, fern=False)
    for f, x in ((11, 0.32), (10, 11.6), (15, 3.14), (0, 0.32)):
        qsteine(h, f, x, 1.15, 4.7, ST, 0.62, 0.3, 0.6)
    h.dazu("walmdach", ring(h, 11, 4, 5, 10), T, 2.2, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 0, 0.0, 5.41, 7.0), T, 1.2, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 2, 0.0, 2.14, 5.0), T, 0.8, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 13, 0.0, 5.33, 4.5), T, 1.2, 0.0, "Schiefer", ST)
    Z = [k[i][0] for i in (11, 12, 13, 14, 15, 0, 1, 2, 3, 4, 5)] + [k[5][1], k[9][1]]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.42, 0.55)
    h.dazu("kasten", 0, 0.6, 2.4, -1.1, 0.0, 4.0, 4.06, "Gittergrau")
    h.dazu("kamin", h.bei(13, 2.6, 6.0), 10.6, 12.6, f=13)
    return dict(kranz=False)


def fachwand(h, f, y, hoch, K, H, posten, loecher=(), riegel=(), streben=(), glas=None):
    """Fachwerkwand vor der Front f: Rähm, Schwelle, Posten bei x, Riegel und Streben, Fenster mit Holzrahmen"""
    p, q = h.f(f)
    L = math.dist(p, q)
    F = [(0.0, 0.08, L, 0.08), (0.0, hoch - 0.08, L, hoch - 0.08)] + [(x, 0.0, x, hoch) for x in posten] + [(a, z, b, z) for a, b, z in riegel] + list(streben)
    h.dazu("giebelwand", f, [(0.0, 0.0), (0.0, hoch), (L, hoch), (L, 0.0)], K, loecher, y=y, kante=0.0, ersetzt=False, holz=H, stein=H, t=-0.17, fach=F, balkenbreit=0.17)


@V.haus("lh36", "JJuX", S4)
def lh36(h):
    """Ludwig-Hartmann-Straße 36. Foto Ludwig-Hartmann-Straße 36 08-2012.jpg. Hellgelbes zweigeschossiges Haus unter hohem rotem Mansarddach mit breitem Dachaufbau und ziegelgedecktem Traufgesims, an der Seite dreigeschossige Balkonanlage aus Stahl.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, D = "Putz#d6cfb2", "Stein#bdb59a", 6.95, "Dach#a45a49"
    A = stil(P, [(1.0, 0.8, 1.75), (4.05, 0.8, 1.75)], sockel=0.9, stein=ST, b=1.05, sockelstoff="Putz#b7ae8f")
    abheben(h, 0, 1, 2, y=T)
    h.rundum(A, {0: [e(x) for x in (2.2, 5.6, 9.4, 13.2, 17.0)], 6: [e(1.6), e(4.6), e(7.4)], 10: [e(1.8), e(4.8), e(7.2, b=0.85)], 11: [d(2.4, b=0.72)], 13: [e(1.15), e(3.0)], 15: [e(1.4), e(3.7)]})
    R = ring(h, 13, 0, 3, 10)
    h.dazu("mansarddach", R, T, 3.3, 1.5, 3.2, D)
    h.dazu("untersicht", R, T - 0.3, P)
    h.dazu("klebdach", R, T - 0.3, 0.55, 0.5, D, ST, True)
    F = (R[0], R[1])
    L = math.dist(*F)
    m = L / 2 + 0.2
    h.dazu("zwerchhaus", F, m - 3.5, m + 3.5, T + 0.45, T + 2.75, [(m + x, 0.72, T + 1.0, T + 2.35) for x in (-2.2, -1.35, 1.35, 2.2)], "walm", 0.9, 4.0, P, D, t=0.3, ueber=0.5, stein=ST)
    for x in (2.5, 7.2):
        h.dazu("dachgaube", (R[3], R[0]), x + 6.5, T + 0.6, b=0.95, h=1.35, t=0.35, giebel=False, gesims=True, tief=2.0, stoff=D, stein=P)
    for y in (1.05, 4.05):
        h.dazu("laube", 6, 3.0, 8.2, y, 1.7, 3.0, 2, "gitter", "Gittergrau", dach=None, pfosten=0.1, buege=0.0, kragen=False)
    h.dazu("laube", 6, 3.0, 8.2, 7.05, 1.7, 1.0, 1, "gitter", "Gittergrau", dach=None, pfosten=0.1, buege=0.0, kragen=False)
    h.dazu("kamin", h.bei(10, 6.2, 4.0), 9.6, 13.6, f=10, stoff="Schiefer")
    return dict(dach=D, kranz=False)


@V.haus("lh45", ["EGMy", "BFHr"], S4)
def lh45(h):
    """Ludwig-Hartmann-Straße 45. Foto Ludwig-Hartmann-Straße 45.JPG. Großes Eckhaus in hellem Gelb mit rotem Mansarddach, breiter Giebel mit Lünettenfenster zur Nebenstraße, zweiter geschweifter Giebel in der Straßenfront, dazwischen Gaubenreihe. Zwei Bauteile der Karte.
    Beschriftungen weggelassen. ANNAHME: Süd- und Hofseite, Achsen hinter den Bäumen"""
    P, ST, T, D = "Putz#d9cca8", "Stein#cdc2a4", 11.1, "Dach#9c5341"
    A = stil(P, [(1.2, 0.8, 1.9), (4.75, 0.8, 1.85), (8.15, 0.75, 1.7)], sockel=1.0, stein=ST, b=1.1, baender=[(4.35, 0.2, 0.1), (7.85, 0.25, 0.12)])
    abheben(h, 0, 1, 3, y=T, decke="Dachbahn")
    abheben(h, 2, y=8.1)
    k = h.kanten
    V_ = (k[15][0], k[2][1])
    dr = lambda x: fenster(x, dict(doppel=True, b=0.75), dict(doppel=True, b=0.75), dict(doppel=True, b=0.75))  # noqa: E731
    h.rundum(A, {0: [e(1.5), e(4.4)], 1: [], 2: [e(1.5)], 3: [e(1.6), e(4.4), e(7.2), e(10.0), fenster(12.8, dict(art="tuer", b=1.3, ab=1.2, bis=3.7, tuer="Holzdunkel"), {}, {})], 4: [], 5: [e(1.7), dr(4.28), e(6.9)], 6: [], 7: [e(x) for x in (2.0, 5.2, 8.4, 11.6, 14.8, 18.0)], 8: [e(x) for x in (2.2, 6.1, 10.0, 13.9, 17.8)], 9: [e(x) for x in (3.2, 10.0, 16.8)], 10: [e(3.5)], 14: [e(x) for x in (3.2, 9.7, 16.2)], 15: [e(1.4)], 16: []})
    h.front(k[15][1], k[2][0], {**A, "oben": T, "baender": [], "achsen": [fenster(1.6, None, None, {}), fenster(4.4, None, None, {})], "steilbis": False})
    A0, B0 = np.asarray(V_[0]), np.asarray(V_[1])
    u = (np.asarray(k[3][1]) - np.asarray(k[3][0])) / math.dist(*k[3])
    R1 = [A0, B0, B0 + u * 23.6, A0 + u * 23.6]
    R2 = ring(h, 7, 8, 9, 10)
    for R, z in ((R1, 2.9), (R2, 2.6)):
        h.dazu("mansarddach", R, T, 3.7, 2.1, z, D)
        h.dazu("untersicht", R, T - 0.02, P)
    h.dazu("traufe_an", [k[5][1], k[6][1], *[k[i][1] for i in range(7, 15)]], T + 0.02, False, 0.5, 0.45, ST)
    h.dazu("traufe_an", [V_[1], k[3][1]], T + 0.02, False, 0.5, 0.45, ST)
    m = math.dist(*V_) / 2
    G = [(m - 3.7, 0.0), (m - 3.7, 2.9), (m, 6.2), (m + 3.7, 2.9), (m + 3.7, 0.0)]
    h.dazu("giebelwand", V_, G, P, [(m - 1.4, 0.95, 0.65, 2.2), (m + 1.4, 0.95, 0.65, 2.2), (m, 1.3, 3.75, 4.4, "rund")], y=T, kante=0.1, ersetzt=False, stein=ST)
    h.dazu("kasten", V_, m - 3.7, m + 3.7, 0.05, 3.2, T, T + 2.9, P)
    h.dazu("zwerchdach", V_, [(m - 4.0, 2.65), (m, 6.2), (m + 4.0, 2.65)], 6.0, T, D, 0.35, ST)
    for a, b in ((0.0, m - 3.7), (m + 3.7, 2 * m)):
        h.dazu("traufe_an", [h._pkt(V_, a, 0.0), h._pkt(V_, b, 0.0)], T + 0.02, False, 0.5, 0.45, ST)
    m = 4.285
    G = [(0.0, 0.0), (0.12, 1.2), (0.55, 2.7), (1.1, 3.6), (m, 6.9), (7.47, 3.6), (8.02, 2.7), (8.45, 1.2), (8.57, 0.0)]
    h.dazu("giebelwand", 5, G, P, [(m - 1.3, 0.85, 0.6, 2.1), (m, 0.85, 0.6, 2.1), (m + 1.3, 0.85, 0.6, 2.1), (m, 1.1, 4.0, 4.55, "rund")], y=T, kante=0.05, ersetzt=False, stein=ST)
    h.dazu("zwerchdach", 5, [(-0.2, -0.1), (0.05, 1.2), (0.45, 2.75), (1.05, 3.7), (m, 7.0), (7.52, 3.7), (8.12, 2.75), (8.52, 1.2), (8.77, -0.1)], 7.0, T, D, 0.3, D)
    h.dazu("steinfeld", 5, [(0.2, 0.75, 1.2, T), (7.82, 8.37, 1.2, T), (2.55, 2.85, 4.8, T), (5.7, 6.0, 4.8, T)], P, 0.1)
    h.dazu("zwerchhaus", 3, 1.6, 5.0, T + 0.3, T + 2.9, [(x, 0.8, T + 0.8, T + 2.4) for x in (2.6, 4.0)], "walm", 0.5, 3.6, P, D, t=0.5, stein=ST)
    for f, X in ((3, (7.1, 9.4, 11.7)), (7, (2.0, 5.2, 8.4, 11.6, 14.8, 18.0)), (8, (4.0, 10.0, 16.0)), (9, (4.0, 16.0)), (14, (4.0, 10.0))):
        for x in X:
            h.dazu("dachgaube", f, x, T + 0.65, b=0.85, h=1.6, t=0.55, giebel=False, gesims=True, tief=2.2, stoff=D, stein=P, fern=f == 3)
    h.dazu("treppe", 3, 12.8, 2.4, 1.22, 7, stoff="Klinkerrot")
    h.dazu("altan", [k[16][0], k[0][0], k[0][1], k[1][1]], 8.15, "gitter")
    return dict(dach=D, kranz=False)


@V.haus("oe3", "Fiy3", S4)
def oe3(h):
    """Oehmestraße 3. Foto Oehmestraße 3 08-2012.jpg. Cremefarbene Villa, in der Mitte dreigeschossiger Risalit mit breitem Rundgiebel, beiderseits Schiefermansarde mit Rundbogengauben, links Balkon im Obergeschoss.
    ANNAHME: rechter Teil hinter dem Baum wie links, Garten- und Seitenfronten"""
    P, ST, T, T2 = "Putz#e2d2b2", "Stein#bdae90", 8.0, 10.85
    A = stil(P, [(1.1, 0.8, 2.05, dict(dach="dreieck")), (4.75, 0.8, 2.05, dict(dach="gerade"))], sockel=0.95, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(4.4, 0.22, 0.1)])
    abheben(h, 0, 1, y=T, decke="Dachbahn")
    stueck(h, 0, 3.95, 10.75)
    D3 = [*A["reihen"], dict(y=8.1, stoff=P, br=0.55, fh=1.7, form="segment")]
    h.rundum(A, {0: [fenster(2.1, dict(dach=None), dict(art="balkon", bb=2.7, dach=None))], 1: dict(oben=T2, reihen=D3, achsen=[e(1.75), e(5.05)]), 2: [e(1.75)], 3: [e(2.2), e(5.4), e(8.8), e(12.0)], 9: [e(2.2), e(5.4), e(8.8), e(12.0)]})
    R = ring(h, 0, 3, 8, 9)
    h.dazu("mansarddach", R, T, 2.8, 1.05, 2.4, "Schiefer")
    h.dazu("traufe_an", R + R[:1], T + 0.02, True, 0.42, 0.5)
    q = risalit(h, 1, 0.0, 6.8, 5.0, T - 0.3, T2, P)
    h.dazu("steinfeld", 1, [(0.0, 0.45, 1.0, T2 - 0.4), (6.35, 6.8, 1.0, T2 - 0.4)], P, 0.07)
    h.dazu("traufe_an", [q[3], q[0], q[1], q[2]], T2 + 0.02, False, 0.36, 0.45)
    m = 3.4
    G = schweif(m, [(3.4, 0.0), (3.4, 0.3), (2.75, 0.45), (2.35, 0.95, -0.2), (1.2, 1.95, 0.16), (0.0, 2.25, 0.08)])
    h.dazu("giebelwand", 1, G, P, [], y=T2, first=(m, 1.9), tiefe=4.5, kante=0.17, ersetzt=False, stein=ST)
    for f, x in ((0, 1.9), (2, 1.8), (3, 3.6), (3, 10.6), (9, 3.6), (9, 10.6)):
        h.dazu("dachgaube", f, x, T + 0.45, b=0.85, h=1.35, t=0.25, giebel=False, gesims=True, tief=1.6, stein=ST)
        h.dazu("lunette", f, x, T + 2.0, 1.25, 0.4, ST, 0.02)
    h.dazu("kamin", h.bei(3, 5.0, 5.0), 11.4, 14.4, f=3)
    return dict(kranz=False)


@V.haus("oe6", "Bnj2", S4)
def oe6(h):
    """Oehmestraße 6. Foto Oehmestraße 6 08-2012.jpg. Bräunliche unsanierte Villa, links Risalit mit breiten dreiteiligen Fenstern und Dreiecksgiebel, daneben zurückgesetzt der Balkon, an der linken Seite offene Loggia im Obergeschoss, Kranzgesims auf Konsolen.
    ANNAHME: rechter Teil und Erdgeschoss hinter der Hecke, Garten- und Nordostseite"""
    P, ST, T = "Putz#b39f82", "Stein#a3937a", 9.75
    A = stil(P, [(1.35, 0.8, 2.15, dict(dach="dreieck")), (5.35, 0.75, 2.2)], sockel=1.2, stein=ST, b=1.0, baender=[(4.9, 0.18, 0.08)])
    abheben(h, 0, 1, 2, y=T)
    dl = dict(drilling=True, b=1.0, b2=0.6)
    h.rundum(A, {1: [e(2.0), e(5.0), e(9.4), e(11.8)], 3: [e(1.6)], 4: [fenster(2.23, dl, dl)], 5: [], 6: [fenster(1.75, {}, dict(art="balkon", bb=2.9, bt=1.2, dach="gerade")), e(4.5)], 8: [e(2.4)]})
    R = ring(h, 6, 9, 0, 1)
    h.dazu("walmdach", R, T, 3.3, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 4, 0.0, 4.47, 5.5), T, 1.2, 0.0, "Schiefer", ST)
    h.dazu("untersicht", R, T - 0.02, P)
    k = h.kanten
    Z = [k[i][0] for i in range(10)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.45, 0.35)
    for f in (3, 4, 6, 8, 1):
        L = math.dist(*k[f])
        h.dazu("steinfeld", f, [(x, x + 0.14, T - 0.62, T - 0.3) for x in np.arange(0.2, L - 0.1, 0.55)], ST, 0.24, fern=False)
        h.dazu("steinfeld", f, [(0.0, L, T - 0.78, T - 0.66)], ST, 0.05)
    h.dazu("laube", 1, 8.0, 13.1, 5.2, 2.0, 3.6, 3, "docken", ST, dach=("flach", "Dachbahn", 0.35), pfosten=0.26, buege=0.0, unterbau=P, ueber=0.25)
    h.dazu("kamin", h.bei(6, 1.0, 7.0), 11.8, 14.2, f=6)
    return dict(kranz=False)


@V.haus("oe10", "CIan", S4)
def oe10(h):
    """Oehmestraße 10. Foto Oehmestraße 10 08-2012.jpg. Eckhaus aus gelbem Klinker mit roten Klinkerstreifen, dreigeschossiger Eckkopf mit abgeschrägter Kante, Eingang und Balkon, oben Fenster unter Rundbogengiebeln, sonst Schiefermansarde.
    ANNAHME: Straßenfront hinter dem Baum, Garten- und Nordostseite"""
    K, ROT, ST, T, T2 = "Klinker#c09a68", "Klinker#a9644f", "Stein#c5bfae", 7.95, 10.75
    A = stil(K, [(0.75, 0.95, 2.05), (4.45, 0.85, 2.05)], sockel=0.6, sockelstoff="Putz#c3b08c", stein=ST, b=1.0, baender=[(4.05, 0.3, 0.12)])
    abheben(h, 0, y=T)
    stueck(h, 5, 4.7)
    stueck(h, 3, 7.73)
    k = h.kanten
    D3 = [*A["reihen"], dict(y=8.05, stoff=K, br=0.6, fh=1.6)]
    rt = {"wand": ROT}
    kopf = lambda L, *w: dict(oben=T2, reihen=D3, felder=[(0.0, 0.62, rt), (0.62, L - 0.62, {}), (L - 0.62, L, rt)], achsen=list(w))  # noqa: E731
    h.rundum(A, {0: [], 1: [], 2: [e(2.4), e(6.0), e(9.6)], 3: [e(2.2), e(5.4)], 4: kopf(4.7, e(2.35)), 5: dict(oben=T2, reihen=D3, achsen=[fenster(1.2, dict(art="tuer", b=1.0, ab=0.85, bis=3.55, tuer="Fensterweiss", tuerglas=True), dict(art="balkon", b=1.0, bb=2.4, bt=1.1), dict(b=0.85))]),
                 6: kopf(4.7, fenster(2.35, dict(b=1.45), {}, {})), 7: [e(1.6), e(4.2), e(6.6)], 8: [e(2.4), e(5.4), e(8.4)]})
    R = ring(h, 0, 1, 2, 3, 5, 7, 8)
    h.dazu("mansarddach", R, T, 2.7, 0.95, 0.0, "Schiefer", "Schiefer")
    Z = [k[i][0] for i in range(9)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.4, 0.45, ST)
    B = [k[6][1], h._pkt(6, 4.7, 4.9), h._pkt(4, 0.0, 4.9), k[4][0], k[4][1], k[5][1]]
    h.dazu("aufbau", B, T - 0.3, T2, K, "Schiefer", innen=4)
    h.dazu("traufe_an", B[3:] + B[:1], T2 + 0.02, False, 0.36, 0.42, ST)
    for f, m, b in ((4, 2.35, 0.95), (5, 1.2, 0.95), (6, 2.35, 0.95)):
        h.dazu("giebelwand", f, bogen(m, b, 1.0), ST, [], y=T2, first=(m, 0.85), tiefe=1.8, kante=0.2, ersetzt=False, stein=ST)
        h.dazu("steinfeld", f, [(m - 0.85, m - 0.66, 8.2, T2), (m + 0.66, m + 0.85, 8.2, T2), (m - 0.85, m + 0.85, T2 - 0.4, T2)], ST, 0.1)
    for f, X in ((3, (2.2, 5.4)), (7, (1.6, 4.2, 6.6)), (8, (2.6, 7.4)), (2, (3.0, 8.0))):
        for x in X:
            h.dazu("dachgaube", f, x, T + 0.45, b=0.9, h=1.5, t=0.2, giebel=False, gesims=True, tief=1.6, stein="Fensterweiss")
    h.dazu("treppe", 5, 1.2, 1.5, 0.85, 5)
    h.dazu("kamin", h.bei(7, 1.5, 5.5), 10.6, 13.4, f=7)
    return dict(kranz=False)


@V.haus("oe12", "BOsU", S4)
def oe12(h):
    """Oehmestraße 12. Foto Oehmestraße 12 08-2012.jpg. Rosa Villa, auf allen Seiten dreigeschossige Risalite mit flachem Dach, dazwischen Schiefermansarde mit Doppelgauben, zur Straße Balkon über zwei Achsen, Dreiecksgiebel über den unteren Fenstern.
    ANNAHME: Garten- und Nordostseite wie die gezeigten"""
    P, ST, T, T2 = "Putz#dac3b0", "Stein#b1a593", 7.95, 10.95
    A = stil(P, [(1.0, 0.75, 2.05, dict(dach="dreieck")), (4.6, 0.8, 2.05, dict(dach="gerade"))], sockel=0.9, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(4.3, 0.16, 0.07)])
    abheben(h, 0, 1, 2, y=T)
    k = h.kanten
    D3 = [*A["reihen"], dict(y=8.1, stoff=P, br=0.6, fh=1.75)]
    ri = lambda *w: dict(oben=T2, reihen=D3, achsen=list(w))  # noqa: E731
    h.rundum(A, {1: [e(1.9)], 2: [e(1.9)], 3: ri(), 4: ri(e(1.5), e(3.8)), 5: ri(), 6: [e(2.6)], 7: [e(1.9)], 8: ri(), 9: ri(e(1.25), e(3.45)), 10: ri(), 11: [e(2.2)], 12: [e(2.1)], 13: ri(),
                 14: ri(fenster(1.75, {}, dict(art="balkon", bb=4.6, bt=1.1, dach=None, x=2.785), {}), fenster(3.8, {}, {}, {})), 15: ri(), 16: [e(2.2)], 17: [e(2.3)], 18: ri(), 19: ri(e(1.25), e(3.45)), 0: ri()})
    R = ring(h, 12, 17, 2, 7)
    h.dazu("mansarddach", R, T, 2.75, 1.0, 2.0, "Schiefer")
    Z = [k[i][0] for i in range(20)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.36, 0.42, ST)
    for f, t in ((14, 5.0), (9, 5.0), (19, 5.0), (4, 6.0)):
        L = math.dist(*k[f])
        q = risalit(h, f, 0.0, L, t, T - 0.3, T2, P)
        h.dazu("traufe_an", [q[3], q[0], q[1], q[2]], T2 + 0.02, False, 0.34, 0.4, ST)
        h.dazu("walmdach", q, T2 + 0.04, 0.5, 0.0, "Schiefer", ST)
    for f, x in ((12, 2.1), (16, 2.2), (11, 2.2), (17, 2.3), (7, 1.7), (1, 1.9)):
        h.dazu("dachgaube", f, x, T + 0.5, b=1.6, h=1.4, t=0.25, giebel=False, gesims=True, doppel=True, tief=1.6, stein="Holzdunkel", rahmen="Fensterweiss")
    h.dazu("kamin", h.bei(12, 2.0, 6.0), 11.0, 14.0, f=12)
    return dict(kranz=False)


@V.haus("hs11", "DYVV", S4)
def hs11(h):
    """Heinrich-Schütz-Straße 11. Foto Heinrich-Schütz-Straße 11 09-2012.jpg. Dreigeschossiges graugrünes Eckhaus, davor eingeschossiger Gastraum aus rotbraunem Fachwerk mit gelben Klinkerfeldern und Rundbogenfenstern auf Sandsteinsockel, am Eingang Holzbalkon.
    Firmenschilder weggelassen. ANNAHME: Straßenfront, Dachgauben, Hofseite"""
    P, ST, T, K, H, D = "Putz#c9cab3", "Stein#bcae90", 11.5, "Klinker#c1995c", "Glatt#74402e", "Dach#8d4f40"
    A = stil(P, [(1.2, 0.85, 2.0), (4.75, 0.8, 2.0, dict(dach="dreieck")), (8.3, 0.75, 1.8)], sockel=1.0, stein=ST, rahmen="Fensterdunkel", b=1.0, baender=[(4.4, 0.2, 0.08)])
    k = h.kanten
    pa = dict(oben=4.35, sockel=1.25, sockelstoff="Stein#c4b28c", baender=[], achsen=[], wandstoff=K)
    do = dict(doppel=True, b=0.8)
    h.rundum(A, {0: [e(1.8), fenster(4.9, do, do, do), e(8.2), e(11.6)], 3: [fenster(1.07, dict(art="tuer", b=1.35, ab=1.15, bis=4.0, tuer="Fensterweiss", tuerglas=True), dict(b=1.25, br=0.1, fh=2.75, dach=None), {})], 6: dict(pa), 7: dict(pa), 8: dict(pa), 9: dict(pa), 11: [e(2.0)], 13: [e(1.7), e(4.9)], 15: [e(2.4)]})
    E_ = np.array((5664.4, 631.8))
    h.front(k[4][1], E_, {**A, "oben": T, "baender": [], "achsen": [fenster(2.5, None, {}, {}), fenster(5.9, None, {**do, "dach": None}, do), fenster(9.3, None, {}, {})], "steilbis": False})
    h.front(E_, k[9][1], {**A, "oben": T, "baender": [], "achsen": [], "steilbis": False})
    y, hh = 1.25, 3.1
    kr = lambda a, b: [(a, 2.3, b, 3.0), (b, 2.3, a, 3.0)]  # noqa: E731
    fachwand(h, 6, y, hh, K, H, (0.09, 0.8, 1.9, 3.0), [(1.35, 0.8, 2.35, 2.85, "rund")], [(0.0, 3.1, 0.75), (0.0, 3.1, 2.25)])
    fachwand(h, 7, y, hh, K, H, (0.09, 0.95, 1.12, 2.53, 2.7, 3.56), [(1.825, 1.2, 0.8, 2.9, "rund")], [(0.0, 3.65, 0.72), (0.0, 0.95, 2.25), (2.7, 3.65, 2.25)], kr(0.12, 0.92) + kr(2.75, 3.5))
    X = (1.05, 3.2, 5.35, 7.5)
    fachwand(h, 8, y, hh, K, H, [w for x in X for w in (x - 0.6, x + 0.6)] + [0.09, 8.8], [(x, 0.95, 0.8, 2.85, "rund") for x in X], [(0.0, 8.89, 0.72)] + [(a, b, 2.25) for a, b in ((1.65, 2.6), (3.8, 4.75), (5.95, 6.9), (8.1, 8.8))], [z for a in (1.7, 3.85, 6.0) for z in kr(a, a + 0.85)])
    fachwand(h, 9, y, hh, K, H, (0.09, 2.0, 3.9, 5.8, 7.76), [(2.95, 0.95, 0.8, 2.85, "rund"), (6.8, 0.95, 0.8, 2.85, "rund")], [(0.0, 7.85, 0.72), (0.0, 7.85, 2.25)])
    h.dazu("steinfeld", 7, [(0.95, 2.7, 1.4, 1.95)], "Glatt#6a2f24", 0.09)
    Z = [k[6][0], k[7][0], k[8][0], k[9][0], k[9][1]]
    h.dazu("traufe_an", Z, 4.6, False, 0.6, 0.22, "Holzdunkel")
    h.dazu("aufbau", [*Z, k[5][1]], 4.4, 4.66, "Holzdunkel", "Dachbahn")
    h.dazu("laube", 3, -0.2, 2.34, 4.75, 1.0, 0.95, 1, "docken", H, dach=None, buege=0.0)
    h.dazu("treppe", 3, 1.07, 1.7, 1.15, 6, gelaender="Gittergrau")
    for f, x in ((0, 3.5), (0, 9.5), (13, 1.2), (13, 5.4)):
        h.dazu("dachgaube", f, x, T + 0.7, b=1.0, h=1.3, t=0.8, giebel=True, tief=2.6, stoff=D, stein=ST)
    h.dazu("kamin", h.bei(0, 6.5, 6.0), 15.5, 18.4, f=0)
    return dict(dach=D, kranz_ohne=(6, 7, 8, 9), kranz_dazu=[(T, [k[4][1], E_, k[9][1]])], tuer=[(3, 1.07, 1.8)])


@V.haus("ho23", "C2VL", S4)
def ho23(h):
    """Hofmannstraße 23. Foto Hofmannstraße 23 08-2012.jpg. Weißes dreigeschossiges Haus mit gequadertem Erdgeschoss, Mittelrisalit mit steilem Dreiecksgiebel, drei kleinen Rundbogenfenstern und Aufsätzen, beiderseits Balkone im ersten Obergeschoss, rotes Steildach.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, D = "Putz#d3d2cb", "Stein#c3bcab", 11.1, "Dach#a35c4d"
    A = stil(P, [(1.0, 0.8, 2.0), (4.7, 0.8, 2.1, dict(dach="dreieck")), (8.2, 0.75, 1.8, dict(dach="gerade"))], sockel=0.9, stein=ST, b=0.98, baender=[(4.25, 0.22, 0.1), (7.95, 0.12, 0.06)])
    h.traufen({}, sonst=T)
    ba = dict(art="balkon", bb=2.3, bt=0.95, dach="segment", b=1.0)
    h.rundum(A, {0: [e(2.2), e(5.6)], 2: [e(2.4)], 3: [e(2.4)], 5: [], 6: [e(1.16)], 7: [], 9: [e(2.4)], 10: [e(2.2)], 12: [e(1.95)], 14: [e(2.6)], 15: [fenster(1.75, {}, ba, {})], 17: [e(1.75), e(4.6)], 19: [fenster(1.8, {}, ba, {})]})
    for f in (10, 12, 14, 15, 17, 19, 0):
        fugen(h, f, 1.0, 4.2, "Stein#a9a295", teil=0.42)
    m = 3.17
    G = [(0.0, 0.0), (0.0, 0.75), (0.35, 0.75), (m, 4.0), (5.99, 0.75), (6.34, 0.75), (6.34, 0.0)]
    h.dazu("giebelwand", 17, G, P, [(m - 0.62, 0.45, 0.85, 1.95, "rund"), (m, 0.5, 0.85, 2.15, "rund"), (m + 0.62, 0.45, 0.85, 1.95, "rund")], y=T, first=(m, 3.7), tiefe=5.0, kante=0.17, ersetzt=False, stein=ST)
    h.dazu("steinfeld", 17, [(m - 1.1, m + 1.1, T + 0.55, T + 0.7), (m - 1.1, m + 1.1, T + 2.3, T + 2.5), (m - 0.4, m + 0.4, T + 2.65, T + 3.2)], ST, 0.08)
    for x, y in ((0.18, 0.75), (m, 4.0), (6.16, 0.75)):
        h.dazu("knauf", h.bei(17, x, 0.15), T + y, 0.9, ST)
    h.dazu("kamin", h.bei(15, 1.0, 5.0), 13.4, 16.4, f=15)
    return dict(dach=D)


@V.haus("ho37", ["CPF2", "COMo"], S4)
def ho37(h):
    """Hofmannstraße 37 und 39. Foto Hofmannstraße 37-39 08-2012.jpg. Doppelhaus in hellem Grau, zwei hohe geschweifte Giebel mit vortretendem Mittelfeld unter Bogengesims und drei kleinen Dachfenstern, dazwischen Loggien in drei Geschossen mit Ziegeldach über dem zweiten, rotes Steildach.
    ANNAHME: Garten- und Nordostseite, Nr. 39 spiegelgleich"""
    P, ST, D, BL, Y = "Putz#d0c9c2", "Stein#bbb2a6", "Dach#a5574a", "Glatt#a7b3b0", 8.9
    A = stil(P, [(1.2, 0.8, 1.75), (4.7, 0.8, 1.75), (8.2, 0.8, 1.7)], sockel=1.0, stein=ST, sockelstoff="Putz#b0a294", b=1.15, baender=[(4.3, 0.12, 0.05)])
    abheben(h, 1, 7, y=Y)
    abheben(h, 0, 5, y=11.45, decke="Dachbahn")
    k = h.kanten
    h.dazu("aufbau", [k[3][0], k[4][0], k[4][1], k[5][1]], 11.0, 11.55, P)
    h.dazu("aufbau", [k[11][0], k[12][0], k[13][0], k[14][0], k[14][1]], 11.0, 11.55, P)
    for P_, o in (([k[3][0], k[4][0], k[4][1], k[5][1]], (5751.9, 897.3)), ([k[11][0], k[12][0], k[13][0], k[14][0], k[14][1]], (5738.2, 916.5))):
        h.dazu("zelt", P_, 11.5, 2.3, D, 0.3, o)                              # Eckvorbauten: Ziegelschräge bis unter das Hauptdach
    mb = lambda x: [e(x, b=1.75, teilung="drei")]  # noqa: E731
    lg = lambda x: fenster(x, dict(art="loggia", bb=4.3, ab=0.02, bis=2.85, bogen="gerade", platte=0), dict(art="loggia", bb=4.3, ab=0.85, bis=2.75, bogen="korb", platte=0), dict(art="loggia", bb=4.3, ab=0.95, bis=2.75, bogen="gerade", platte=0))  # noqa: E731
    zu = lambda *w: dict(oben=Y, achsen=list(w))  # noqa: E731
    bo = dict(form="rund", b=1.15, br=0.6, fh=2.1)
    h.rundum(A, {0: [e(2.4), e(6.0)], 2: [e(2.2), e(5.6)], 3: [e(2.1)], 4: [], 5: [], 6: [], 8: [e(x) for x in (2.0, 5.4, 9.0, 12.4)], 10: [], 12: [e(2.1)], 14: [], 15: [e(2.4), e(5.8)], 17: [e(2.0), e(4.6), fenster(7.4, bo, bo, None)], 18: [], 19: [], 20: zu(e(1.95)), 21: dict(oben=12.3, achsen=[]), 22: dict(oben=12.3, achsen=mb(1.9)), 23: dict(oben=12.3, achsen=[]), 24: zu(e(1.6, b=0.7)), 25: [],
                 26: [lg(2.85), lg(8.18)], 27: [], 28: zu(e(1.1, b=0.7)), 29: dict(oben=12.3, achsen=[]), 30: dict(oben=12.3, achsen=mb(1.9)), 31: dict(oben=12.3, achsen=[]), 32: zu(e(1.85)), 33: [], 34: []})
    for a, b, f, xs in ((20, 24, 22, ((1.95, 1.15), (9.1, 0.7))), (28, 32, 30, ((1.1, 0.7), (8.36, 1.15)))):
        W = (k[a][0], k[b][1])
        L = math.dist(*W)
        m = L / 2
        G = [(0.02, 0.0), (0.12, 1.5), (0.6, 3.35), (m, 8.05), (L - 0.6, 3.35), (L - 0.12, 1.5), (L - 0.02, 0.0)]
        h.dazu("giebelwand", W, G, P, [(x, w, 0.45, 2.1) for x, w in xs] + [(m + i, 0.62, 4.45, 5.4) for i in (-1.1, 0.0, 1.1)], y=Y, kante=0.03, ersetzt=False, stein=ST)
        h.dazu("zwerchdach", W, [(-0.4, -0.15), (-0.1, 1.5), (0.4, 3.4), (m, 8.2), (L - 0.4, 3.4), (L + 0.1, 1.5), (L + 0.4, -0.15)], 8.2, Y, D, 0.6, BL)
        l_ = math.dist(*k[f])
        h.dazu("aufbau", block(h, f, 0.0, l_, 1.1), Y, 12.3, P)
        h.dazu("giebelwand", f, bogen(l_ / 2, l_ / 2, 0.75), P, [], y=12.3, first=(l_ / 2, 0.6), tiefe=1.0, kante=0.2, ersetzt=False, stein=ST)
        h.dazu("steinfeld", f, [(0.1, 0.5, 1.2, 11.9), (l_ - 0.5, l_ - 0.1, 1.2, 11.9)], P, 0.08)
        h.dazu("lunette", f, l_ / 2, 7.6, 1.0, 0.5, ST, 0.07, fern=False)
    h.dazu("klebdach", [k[26][0], k[26][1]], 7.75, 0.75, 0.5, D, BL)
    h.dazu("steinfeld", 26, [(x - 0.14, x + 0.14, y, y + 2.8) for x in (1.4, 4.3, 6.75, 9.6) for y in (1.2,)], P, 0.0)
    for x in (2.0, 4.4, 6.8, 9.2):
        h.dazu("dachgaube", 8, x + 1.5, 12.3, b=1.0, h=1.3, t=0.7, giebel=False, gesims=True, tief=2.4, stoff=D, stein=P, fern=False)
    h.dazu("kamin", h.bei(26, 5.5, 7.0), 17.5, 20.4, f=26)
    return dict(dach=D, kranz_ohne=(18, 19, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 33))


@V.haus("ho41", "GRDJ", S4)
def ho41(h):
    """Hofmannstraße 41. Foto Hofmannstraße 41 08-2012.jpg. Olivbraunes Haus mit weißen Sprossenfenstern, hoher Giebel mit geschweiften Dachkanten und Ziegelbord, dahinter Dachturm mit Walmdach, an der linken Ecke zweigeschossiger hellgelber Anbau mit Dachraum darüber.
    ANNAHME: Front hinter dem Nadelbaum, Garten- und Nordostseite"""
    P, G2, ST, T, D, H = "Putz#a89a78", "Putz#d2c9a3", "Stein#a99c80", 8.75, "Dach#ae6045", "Holzdunkel"
    A = stil(P, [(1.1, 0.75, 1.8), (4.5, 0.75, 1.8), (7.9, 0.6, 1.7)], sockel=0.95, sockelstoff="Putz#c9c1a6", stein=ST, b=1.15)
    abheben(h, 1, 2, y=T, decke="Dachbahn")
    ge = dict(wandstoff=G2)
    w3 = dict(b=1.5, teilung="drei")
    h.rundum(A, {14: [e(1.6), e(4.2)], 16: [e(2.2)], 18: [e(1.4)], 19: [], 20: dict(ge, achsen=[fenster(1.44, w3, w3, None)]), 21: dict(ge, achsen=[fenster(1.9, w3, w3, None)]), 22: dict(oben=T, achsen=[]), 23: dict(oben=T, achsen=[fenster(2.0, w3, w3, None), fenster(5.3, w3, w3, None)]), 24: dict(oben=T, achsen=[]), 25: [e(2.1, b=0.8)]})
    R = ring(h, 21, 26, 13, 16)
    h.dazu("mansarddach", R, T, 6.9, 5.6, 0.0, D)
    h.dazu("untersicht", R, T - 0.3, P)
    h.dazu("klebdach", R, T - 0.35, 0.75, 0.6, D, H, True)
    m = 3.605
    G = [(0.0, 0.0), (0.12, 1.3), (0.6, 2.9), (m, 7.0), (6.61, 2.9), (7.09, 1.3), (7.21, 0.0)]
    h.dazu("giebelwand", 23, G, P, [(2.2, 1.15, 0.35, 2.0), (5.0, 1.15, 0.35, 2.0), (m, 0.8, 3.5, 4.6)], y=T, kante=0.03, ersetzt=False, stein="Fensterweiss")
    h.dazu("zwerchdach", 23, [(-0.55, -0.3), (-0.15, 1.3), (0.4, 3.0), (m, 7.1), (6.81, 3.0), (7.36, 1.3), (7.76, -0.3)], 6.0, T, D, 0.65, H)
    h.dazu("rueckgiebel", 23, [(-0.4, 0.0), (0.4, 3.0), (m, 7.1), (6.81, 3.0), (7.6, 0.0)], T, 5.98, D)
    B = block(h, 23, -0.6, 2.9, 7.2)
    B[0], B[1] = h._pkt(23, -0.6, 3.4), h._pkt(23, 2.9, 3.4)
    h.dazu("aufbau", B, 12.5, 17.3, "Glatt#93604e")
    h.dazu("walmdach", B, 17.3, 1.2, 0.6, D, H)
    h.dazu("steinfeld", (B[0], B[1]), [(0.5, 1.5, 15.4, 16.7), (2.0, 3.0, 15.4, 16.7)], "Fensterweiss", 0.03)
    h.dazu("steinfeld", (B[0], B[1]), [(0.6, 1.4, 15.5, 16.6), (2.1, 2.9, 15.5, 16.6)], "Glatt#3a4046", 0.04)
    q = [h._pkt(21, x, z) for x, z in ((0.1, 0.35), (3.7, 0.35), (3.7, 4.8), (0.1, 4.8))]
    au = {**A, "oben": 11.65, "sockel": 9.1, "reihen": [dict(y=9.1, stoff=P, br=0.75, fh=1.5)], "steilbis": False}
    h.front(q[0], q[1], {**au, "achsen": [e(0.8, b=0.95), e(2.55, b=1.5, teilung="drei")]})
    h.front(q[3], q[0], {**au, "achsen": [e(2.9, b=0.95)]})
    h.dazu("aufbau", [q[1], q[2], q[3], q[0]], 9.0, 11.7, P, "Dachbahn", innen=3)
    h.dazu("walmdach", q, 11.72, 0.45, 0.6, "Schiefer", H)
    h.dazu("kamin", h.bei(23, 5.6, 6.5), 14.5, 17.4, f=23)
    return dict(dach=D, kranz=False, kranz_ohne=(22, 23, 24))


@V.haus("ho47", "Ddpf", S4)
def ho47(h):
    """Hofmannstraße 47. Foto Hofmannstraße 47 08-2012.jpg. Weiße symmetrische Villa, in der Mitte zweigeschossige dunkle Holzloggia unter vorgezogenem Giebeldach mit Bretterverkleidung, weit überstehende flache Dachkanten, Fenster mit Gesimsverdachung.
    Bewuchs an der Loggia weggelassen. ANNAHME: Garten- und Seitenfronten"""
    P, ST, H, T = "Putz#d2d3cc", "Stein#c2bdae", "Holzdunkel", 9.6
    A = stil(P, [(1.4, 0.8, 2.0), (5.1, 0.8, 2.0, dict(dach="gerade"))], sockel=1.1, stein=ST, rahmen="Fensterdunkel", b=1.05)
    abheben(h, 0, 1, y=T)
    k = h.kanten
    h.rundum(A, {0: [e(2.4), e(5.6), e(8.8)], 2: [e(2.4), e(5.6), e(8.8)], 3: [e(2.2)], (4, 10): "weg", 11: [e(2.0)]})
    W = (k[3][1], k[11][0])
    L = math.dist(*W)
    m = L / 2
    tu = dict(b=1.05, br=0.0, fh=2.75, dach=None)
    h.front(*W, {**A, "oben": T, "achsen": [fenster(m - 1.15, tu, tu), fenster(m + 1.15, tu, tu)], "steilbis": False})
    for y, hh in ((1.4, 3.55), (5.1, 4.2)):
        h.dazu("laube", W, m - 2.2, m + 2.2, y, 2.0, hh, 2 if y > 2 else 3, "brett", H, dach=None, pfosten=0.2, buege=0.7, kragen=False, unterbau=P if y < 2 else None)
    F = (h._pkt(W, m - 2.9, -2.0), h._pkt(W, m + 2.9, -2.0))
    G = [(0.0, 0.0), (0.35, 0.35), (2.9, 1.65), (5.45, 0.35), (5.8, 0.0)]
    h.dazu("giebelwand", F, G, "Glatt#8c8a86", [], y=T - 0.25, kante=0.04, ersetzt=False, stein=H)
    h.dazu("steinfeld", F, [(x, x + 0.03, T - 0.2, T - 0.2 + max(0.1, 1.5 - abs(x - 2.9) * 0.52)) for x in np.arange(0.6, 5.4, 0.3)], "Glatt#6a6864", 0.05, fern=False)
    h.dazu("zwerchdach", F, [(-0.6, -0.25), (2.9, 1.75), (6.4, -0.25)], 5.0, T - 0.25, "Schiefer", 0.7, H)
    h.dazu("untersicht", block(h, F, 0.0, 5.8, 2.0), T - 0.26, H)
    h.dazu("walmdach", ring(h, 3, 0, 1, 2), T + 0.4, 2.9, 0.75, "Schiefer", H)
    h.dazu("traufe_an", [k[11][0], k[0][0], k[1][0], k[2][0], k[3][0], k[3][1]], T + 0.42, False, 0.1, 0.42, ST)
    for f, x in ((3, 3.4), (11, 0.8)):
        h.dazu("kamin", h.bei(f, x, 4.0), 11.4, 13.2, f=f)
    return dict(dach="Schiefer", kranz=False, kranz_ohne=tuple(range(4, 11)))


def satteldach(h, f, y, hoch, tief, stoff, holz, aus=0.7, ort=0.6, links=(), rechts=(), ende=True, sprengwerk=False):
    """Eigenes Satteldach hinter der Giebelseite f bis zur Tiefe tief. links, rechts: Abschnitte (von, bis) der Tiefe, in denen die Traufe wegen eines Vorbaus nicht übersteht. ende=False: hinten ohne Ortgang"""
    L = math.dist(*h.f(f))
    s, X = 2 * hoch / L, sorted({0.0, tief, *[w for a in (*links, *rechts) for w in a]})
    for a, b in zip(X, X[1:]):
        o = [0.0 if any(u < (a + b) / 2 < w for u, w in S) else aus for S in (links, rechts)]
        F = (h._pkt(f, 0.0, a), h._pkt(f, L, a))
        h.dazu("zwerchdach", F, [(-o[0], -o[0] * s), (L / 2, hoch), (L + o[1], -o[1] * s)], b - a, y, stoff, 0.0, brett=False)
        t0, t1 = -ort if a == 0 else 0.0, b - a + (ort if ende and b == tief else 0.0)
        for x0, x1, r in ((-o[0], 0.0, -o[0]), (L, L + o[1], L + o[1])):
            if x1 - x0 > 0.1:
                yt = y - aus * s
                h.dazu("untersicht", [h._pkt(F, x, t) for x, t in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))], yt - 0.02, holz)
                h.dazu("kasten", F, r - 0.05, r + 0.05, t0, t1, yt - 0.1, yt + 0.13, holz)
    for E in [(h._pkt(f, 0.0, 0.0), h._pkt(f, L, 0.0)), (h._pkt(f, L, tief), h._pkt(f, 0.0, tief))][:2 if ende else 1]:
        h.dazu("ortgang", E, [(0.0, 0.0), (L / 2, hoch), (L, 0.0)], ort, y, stoff, holz, sprengwerk=sprengwerk, seite=aus)


def aufsatz(h, f, x0, x1, vor, tief, y0, y1, A, stoff, achsen, br=0.6, fh=1.4, dach=(0.4, 0.4, "Dachbahn", "Holzdunkel")):
    """Kastenförmiger Dachaufbau hinter der Front f, vor: Abstand der Stirn von der Wand"""
    q = [h._pkt(f, x, z) for x, z in ((x0, vor), (x1, vor), (x1, vor + tief), (x0, vor + tief))]
    h.front(q[0], q[1], {**A, "oben": y1, "sockel": y0, "baender": [], "reihen": [dict(y=y0, stoff=stoff, br=br, fh=fh)], "achsen": achsen, "steilbis": False})
    h.dazu("aufbau", [q[1], q[2], q[3], q[0]], y0 - 0.1, y1 + 0.02, stoff, "Dachbahn", innen=4)
    h.dazu("walmdach", q, y1, *dach)


@V.haus("ta7", "FIeE", S4)
def ta7(h):
    """Tauscherstraße 7. Foto Tauscherstraße 7 08-2012.jpg. Ockergelbe Villa, dreigeschossiger Mittelrisalit mit zwei breiten Balkonen, der obere mit grünem Behang, darauf Attika mit Muschelaufsatz und Knäufen, Seitenachsen unter Schieferwalmdach mit kleinem Dreiecksfenster.
    Hausinschrift weggelassen. ANNAHME: linke Achse hinter der Fichte wie rechts, Garten- und Seitenfronten"""
    P, ST, T, T2 = "Putz#dfae62", "Stein#cdc6b3", 8.25, 10.9
    A = stil(P, [(0.6, 0.65, 1.95), (3.5, 0.7, 1.95, dict(dach="gerade"))], sockel=0.55, sockelstoff="Stein#b9ad94", stein=ST, rahmen="Fenstergruen", b=1.0, baender=[(3.25, 0.16, 0.08), (7.45, 0.12, 0.05)])
    abheben(h, 0, y=T)
    k = h.kanten
    D3 = [*A["reihen"], dict(y=6.95, stoff=P, br=0.1, fh=2.25)]
    ba, tu = dict(art="balkon", bb=3.7, bt=1.15, x=2.105, dach=None), dict(br=0.05, fh=2.55, dach=None)
    h.rundum(A, {2: [e(2.07)], 6: [e(2.4)], 7: dict(oben=T2, achsen=[]), 8: dict(oben=T2, reihen=D3, achsen=[fenster(1.3, {}, ba, ba), fenster(2.9, {}, tu, {})]), 9: dict(oben=T2, achsen=[]), 10: [e(2.1)]})
    h.dazu("kasten", 8, 0.25, 3.95, -1.2, -1.16, 7.0, 7.88, "Glatt#4a6b5c")
    h.dazu("walmdach", ring(h, 0, 5, 6, 11), T, 3.3, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 2, 0.0, 4.15, 4.5), T, 1.7, 0.0, "Schiefer", ST)
    q = risalit(h, 8, 0.0, 4.21, 4.6, T - 0.3, T2, P)
    h.dazu("walmdach", q, T2 + 0.03, 0.8, 0.0, "Schiefer", ST)
    Z = [k[i][0] for i in range(12)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.34, 0.4, ST)
    h.dazu("traufe_an", [q[3], q[0], q[1], q[2]], T2 + 0.02, False, 0.34, 0.42, ST)
    h.dazu("steinfeld", 8, [(0.0, 0.3, 0.6, T2 - 0.4), (3.91, 4.21, 0.6, T2 - 0.4)], P, 0.06)
    G = schweif(2.105, [(1.25, 0.0), (1.25, 0.18), (0.85, 0.32, -0.08), (0.45, 0.72, 0.1), (0.0, 1.0, 0.06)])
    h.dazu("giebelwand", 8, G, ST, [], y=T2 + 0.05, kante=0.05, ersetzt=False, stein=ST)
    h.dazu("lunette", 8, 2.105, T2 + 0.15, 0.95, 0.6, "Stein#a9a18d", 0.07)
    for x in (0.2, 4.0):
        h.dazu("knauf", h.bei(8, x, 0.15), T2 + 0.05, 0.8, ST)
    h.dazu("giebelwand", 10, [(1.2, 0.0), (2.2, 1.0), (3.2, 0.0)], "Glatt#444c52", [], y=T + 0.35, first=(2.2, 0.98), tiefe=2.0, t=0.5, kante=0.12, ersetzt=False, stein="Schiefer")
    h.dazu("kamin", h.bei(10, 0.8, 5.0), 10.6, 12.8, f=10)
    return dict(kranz=False)


@V.haus("ta8", "EMPA", S4)
def ta8(h):
    """Tauscherstraße 8. Foto Tauscherstraße 8 08-2012.jpg. Blassgelbe Villa, rechts Giebelrisalit mit Rundfenster im Dreiecksgiebel, davor massiver Balkon auf Konsolen über einer Terrasse, links zwei Achsen mit rotbraunen Fenstern und verschiefertem Dachaufbau.
    ANNAHME: Garten- und Seitenfronten, Anbau hinten"""
    P, ST, T, T0 = "Putz#cfc69c", "Stein#ab9b76", 9.0, 10.97
    A = stil(P, [(1.15, 0.85, 1.95), (4.75, 0.85, 1.95)], sockel=1.0, stein=ST, sockelstoff="Putz#b9b08c", rahmen="Fensterrot", b=1.05, baender=[(4.4, 0.2, 0.09)])
    abheben(h, 0, y=T0, decke="Dachbahn")
    abheben(h, 1, 2, y=T, decke="Dachbahn")
    k = h.kanten
    W = (k[2][0], k[6][1])
    L = math.dist(*W)
    m, do = L / 2, dict(doppel=True, b=0.8)
    h.rundum(A, {0: [e(1.8), fenster(4.95, do, do)], 1: [], (2, 6): "weg", 8: [], 9: [e(2.0)], 10: [e(2.0), e(5.9)], 11: [e(1.5)], 12: [], 13: [], 14: [e(1.8)]})
    h.front(*W, {**A, "oben": T, "achsen": [fenster(m - 0.85, {}, dict(art="balkon", bb=3.9, bt=1.3, brust="massiv", x=m, dach=None)), fenster(m + 0.85, {}, dict(br=0.05, fh=2.75))], "steilbis": False})
    h.dazu("podest", W, m - 1.95, m + 1.95, 1.3, 1.1, "Putz#b9b08c", ST)
    h.dazu("bruestung", [h._pkt(W, m + x, z) for x, z in ((-1.9, 0.0), (-1.9, -1.25), (1.9, -1.25), (1.9, 0.0))], 1.1, "gitter", "Gittergrau", 0.6, 0.0)
    h.dazu("walmdach", ring(h, 0, 7, 14, 15), T, 3.1, 0.0, "Schiefer", ST)
    h.dazu("traufe_an", [k[i][0] for i in (12, 13, 14, 15, 0, 1, 2, 7)] + [k[7][1]], T + 0.02, False, 0.45, 0.6, ST)
    h.dazu("giebelwand", W, [(-0.35, 0.0), (m, 2.35), (L + 0.35, 0.0)], P, [(m, 0.55, 0.85, 1.4, "auge")], y=T + 0.08, first=(m, 2.3), tiefe=6.5, kante=0.3, ersetzt=False, stein=ST)
    aufsatz(h, 0, 3.3, 7.1, 0.8, 4.0, T + 0.15, T + 2.05, A, "Schiefer", [e(1.95, b=2.3, teilung="drei", gewaende=None)], 0.5, 1.05)
    risalit(h, 10, 0.0, 8.15, 3.95, T - 0.5, T0, P)
    h.dazu("walmdach", block(h, 10, 0.0, 8.15, 3.95), T0, 1.4, 0.35, "Schiefer", ST)
    h.dazu("kamin", h.bei(0, 7.3, 4.2), 10.9, 13.0, f=0, stoff="Schiefer")
    return dict(kranz=False)


@V.haus("ta9", "GmT0", S4)
def ta9(h):
    """Tauscherstraße 9. Foto Tauscherstraße 9.jpg. Cremefarbene Villa mit einem Hauptgeschoss über hohem Sockel, Mittelrisalit mit Zwillingsfenster unter weit vorgezogenem Flachgiebel mit dunkelrotem Schnitzwerk, davor Balkon, in den Seitenteilen kleine Rundfenster unter der Traufe, Schiefersatteldach.
    ANNAHME: Garten- und Nordostseite, Fenster im Sockel"""
    P, ST, H, T, T2 = "Putz#ddd0b1", "Stein#b9ad94", "Glatt#5e352f", 6.5, 7.35
    A = stil(P, [(1.65, 0.9, 2.0, dict(dach="gerade")), (5.0, 0.62, 0.42, dict(form="auge"))], sockel=1.55, stein=ST, sockelstoff="Putz#c4b79a", rahmen="Fensterrot", b=1.0, baender=[(1.45, 0.16, 0.08)])
    abheben(h, 0, y=T)
    k = h.kanten
    tu = dict(br=0.05, fh=2.75, dach=None)
    ba = {**tu, "art": "balkon", "bb": 3.9, "bt": 1.1, "x": 2.555}
    zw = dict(doppel=True, b=0.55, dach=None)
    D2 = [A["reihen"][0], dict(y=4.8, stoff=P, br=0.7, fh=1.25)]
    kl = dict(b=0.42)
    h.rundum(A, {0: [fenster(x, {}, None) for x in (2.0, 5.3, 8.6, 12.0)], 1: [fenster(x, {}, None) for x in (2.2, 5.3, 8.4)], 7: [fenster(x, {}, None) for x in (2.2, 5.3, 8.4)], 2: [fenster(2.1, {}, kl)], 3: dict(oben=T2, achsen=[]), 4: dict(oben=T2, reihen=D2, achsen=[fenster(1.8, ba, None), fenster(3.3, tu, None), fenster(2.555, None, zw)]), 5: dict(oben=T2, achsen=[]), 6: [fenster(2.4, {}, kl)]})
    h.dazu("steinfeld", 4, [(0.95, 4.15, 4.62, 4.8), (1.0, 4.1, 4.5, 4.62)], ST, 0.14)
    risalit(h, 4, 0.0, 5.11, 4.0, T - 0.3, T2, P)
    satteldach(h, 1, T, 2.5, 13.98, "Schiefer", H, 0.65, 0.65, rechts=[(4.33, 9.44)], sprengwerk=0.5)
    for f in (1, 7):
        h.dazu("giebelwand", f, [(0.0, 0.0), (5.29, 2.5), (10.58, 0.0)], P, [(4.5, 0.75, 0.25, 1.3), (6.1, 0.75, 0.25, 1.3)], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    G = [(0.0, 0.0), (2.555, 1.3), (5.11, 0.0)]
    h.dazu("giebelwand", 4, G, P, [], y=T2, kante=0.03, ersetzt=False, stein=H)
    h.dazu("zwerchdach", 4, [(-0.9, -0.46), (2.555, 1.3), (6.01, -0.46)], 5.5, T2, "Schiefer", 0.0, H)
    h.dazu("ortgang", 4, G, 0.9, T2, "Schiefer", H, sprengwerk=0.5, seite=0.9)
    for x in (-0.9, 5.11):
        h.dazu("untersicht", block(h, 4, x, x + 0.9, 1.5), T2 - 0.47, H)
    h.dazu("steinfeld", 4, [(0.0, 0.3, 1.6, T2), (4.81, 5.11, 1.6, T2)], P, 0.06)
    return dict(kranz=False)


@V.haus("ta10", "BxPO", S4)
def ta10(h):
    """Tauscherstraße 10. Foto Tauscherstraße 10 08-2012.jpg. Hellgelbe Villa mit rotem Mansarddach und Rundbogengauben, in der Mitte dreigeschossiger Vorbau mit Doppelfenstern und Ziegelstreifen, beiderseits massive Balkone vor je zwei Achsen.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, T2, D = "Putz#dcc78b", "Stein#c2b48f", 8.93, 11.5, "Dach#ab583b"
    A = stil(P, [(1.15, 0.85, 1.95), (4.9, 0.75, 1.95)], sockel=1.0, stein=ST, b=0.95, sockelstoff="Putz#c4b27d")
    abheben(h, 0, 1, 2, y=T)
    k = h.kanten
    W1, W2, do = (k[2][0], k[6][1]), (k[10][0], k[14][1]), dict(doppel=True, b=0.72)
    D3 = [*A["reihen"], dict(y=9.15, stoff=P, br=0.75, fh=1.45)]
    h.rundum(A, {0: [], (2, 6): "weg", 7: dict(oben=T2, achsen=[]), 8: dict(oben=T2, reihen=D3, achsen=[fenster(2.3, do, do, {}), fenster(5.7, do, do, {})]), 9: dict(oben=T2, achsen=[]), (10, 14): "weg", 15: [e(1.6), e(4.4), e(7.6)], 16: [], 17: [e(2.0), e(5.1)], 20: []})
    for W in (W1, W2):
        m = math.dist(*W) / 2
        h.front(*W, {**A, "oben": T + 0.06, "achsen": [fenster(m - 0.85, {}, dict(art="balkon", bb=3.2, bt=1.3, brust="massiv", x=m)), fenster(m + 0.85, {}, dict(br=0.05, fh=2.65))], "steilbis": False})
    for w in (ring(h, 1, 2, 17, 18), block(h, 15, 0.0, 9.82, 9.0), block(h, 21, 0.0, 5.87, 7.0)):
        h.dazu("mansarddach", w, T, 3.3, 1.5, 2.2, D)
    Z = [k[i][0] for i in (0, 1, 2, 7, 8, 9, 10, 15, 16, 17, 18, 19, 20, 21)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.4, 0.35, ST)
    q = risalit(h, 8, 0.0, 8.02, 5.5, T - 0.3, T2, P)
    h.dazu("walmdach", q, T2, 1.4, 0.3, D, ST)
    h.dazu("klebdach", [k[8][0], k[8][1]], T + 0.05, 0.42, 0.3, D, ST)
    h.dazu("steinfeld", 8, [(1.3, 3.3, 4.6, 4.72), (4.7, 6.7, 4.6, 4.72)], "Klinkerrot", 0.1)
    for f, x in ((W1, 2.0), (W2, 2.4), (15, 2.9), (15, 7.0), (17, 3.4), (18, 3.5), (18, 7.9), (18, 12.3), (19, 2.5), (21, 3.0)):
        h.dazu("dachgaube", f, x, T + 0.55, b=0.95, h=1.35, t=0.35, giebel=False, tief=1.9, stoff=D, stein=ST, fern=f != 18)
        h.dazu("bogenkopf", f, x, T + 1.9, 0.72, t0=0.2, t1=2.2, stoff=ST, dach=D, stich=0.75)
    for f, x, t in ((8, 5.8, 6.5), (15, 6.0, 5.0)):
        h.dazu("kamin", h.bei(f, x, t), 12.4, 15.0, f=f, stoff="Putz#b9ab8d")
    return dict(dach=D, kranz=False)


@V.haus("ta14", "JAUe", S4)
def ta14(h):
    """Tauscherstraße 14. Foto Tauscherstraße 14 08-2012.jpg. Cremefarbene Villa, Mittelrisalit mit drei Fenstertüren und Eisenbalkon, darüber Zwillingsfenster mit Rundbogen unter weit überstehendem Giebel mit dunklem Schnitzwerk, Seitenteile mit kleinen Fenstern unter der Traufe.
    ANNAHME: Garten- und Seitenfronten"""
    P, ST, H, T, T2 = "Putz#dfd1ad", "Stein#cab58a", "Glatt#4d403b", 8.3, 9.0
    A = stil(P, [(0.95, 0.75, 1.9, dict(dach="gerade")), (4.3, 0.75, 1.75, dict(dach="gerade")), (7.0, 0.3, 0.6)], sockel=0.8, stein=ST, b=0.95, baender=[(3.95, 0.14, 0.06)])
    abheben(h, 0, y=T)
    k = h.kanten
    W = (k[0][0], k[2][1])
    M = (h._pkt(W, 3.75, -0.4), h._pkt(W, 9.13, -0.4))
    kl = dict(b=0.6)
    h.rundum(A, {(0, 2): "weg", 3: [fenster(x, {}, {}, None) for x in (2.2, 5.1, 8.0)], 4: [fenster(x, {}, {}, kl) for x in (1.9, 5.1, 8.3, 11.4)], 5: [fenster(x, {}, {}, None) for x in (2.2, 5.1, 8.0)]})
    fr = lambda p, q, y, *w, **z: h.front(p, q, {**A, "oben": y, "achsen": list(w), "steilbis": False, **z})  # noqa: E731
    fr(W[0], h._pkt(W, 3.75, 0.0), T + 0.06, fenster(2.2, {}, {}, kl))
    fr(h._pkt(W, 3.75, 0.0), M[0], T2, baender=[])
    fr(M[1], h._pkt(W, 9.13, 0.0), T2, baender=[])
    fr(h._pkt(W, 9.13, 0.0), W[1], T + 0.06, fenster(2.1, {}, {}, kl))
    m, tu = 2.69, dict(br=0.05, fh=2.45, dach=None, b=0.85)
    D3 = [A["reihen"][0], A["reihen"][1], dict(y=7.0, stoff=P, br=0.55, fh=1.25)]
    fr(*M, T2, fenster(1.35, {}, tu, None), fenster(m, {}, {**tu, "art": "balkon", "bb": 4.9, "bt": 1.3}, dict(doppel=True, b=0.62, form="rund")), fenster(4.03, {}, tu, None), reihen=D3)
    h.dazu("steinfeld", M, [(0.6, 4.78, 6.98, 7.14), (0.7, 4.68, 6.82, 6.98)], ST, 0.13)
    risalit(h, M, 0.0, 5.38, 4.5, T - 0.3, T2, P)
    satteldach(h, 5, T, 2.5, 13.27, "Schiefer", H, 0.65, 0.65, rechts=[(3.75, 9.13)], sprengwerk=0.5)
    for f in (3, 5):
        h.dazu("giebelwand", f, [(0.0, 0.0), (5.095, 2.5), (10.19, 0.0)], P, [(5.095, 0.8, 0.3, 1.3)], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    G = [(0.0, 0.0), (m, 1.65), (5.38, 0.0)]
    h.dazu("giebelwand", M, G, P, [], y=T2, kante=0.03, ersetzt=False, stein=H)
    h.dazu("zwerchdach", M, [(-0.95, -0.58), (m, 1.65), (6.33, -0.58)], 5.4, T2, "Schiefer", 0.0, H)
    h.dazu("ortgang", M, G, 0.95, T2, "Schiefer", H, sprengwerk=0.5, seite=0.95)
    for x in (-0.95, 5.38):
        h.dazu("untersicht", block(h, M, x, x + 0.95, 1.6), T2 - 0.59, H)
    h.dazu("kamin", h.bei(5, 5.6, 9.6), 10.2, 12.0, f=5)
    return dict(kranz=False)


@V.haus("ta32", "Daba", S4)
def ta32(h):
    """Tauscherstraße 32. Foto Tauscherstraße 32 08-2012.jpg. Großes blassgelbes Mietshaus mit weit überstehendem dunklem Dachrand, links breiter Vorbau mit hohem Giebel, vier Fenstern im zweiten Obergeschoss und ziegelverkleideter Spitze, rechts Drillingsfenster und zweigeschossiger Eckvorbau mit Dachterrasse.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, D, H = "Putz#dbd0ab", "Stein#c3b48e", 12.18, "Dach#ab5c41", "Glatt#3f3d36"
    A = stil(P, [(1.7, 0.9, 1.75), (5.2, 0.75, 1.85), (8.7, 0.7, 1.75)], sockel=1.5, stein=ST, sockelstoff="Putz#c6bb98", rahmen="Fenstergruen", b=1.05, baender=[(9.1, 0.18, 0.09)])
    abheben(h, 0, 2, 3, 5, y=T)
    abheben(h, 1, y=10.1)
    abheben(h, 4, y=9.25)
    k = h.kanten
    dr = dict(drilling=True, b=0.5, b2=0.45)
    h.rundum(A, {0: [], 1: [e(2.0)], 2: [], 3: [], 4: [e(1.7), e(4.9), e(8.6)], 5: [], 6: [fenster(2.3, dr, dr, dr)], 7: [], 8: [e(0.8, b=0.8)], 9: [e(1.5)], 10: [], 11: [e(1.6), e(4.2)], 12: [], 13: [e(2.0), e(5.3)], 14: [], 15: [], 16: [e(1.86)], 17: [], 18: [e(2.0), e(5.6)], 19: [], 20: [e(2.6)], 21: [e(2.4), e(6.0)], 22: [], 23: [e(1.5), e(3.9)]})
    for p, q, w in ((k[2][1], k[6][0], []), (k[7][1], k[13][0], [fenster(1.6, None, None, {}), fenster(4.4, None, None, {}), fenster(7.2, None, None, {})])):
        h.front(p, q, {**A, "oben": T, "baender": [], "achsen": w, "steilbis": False})
    h.dazu("aufbau", [k[i][0] for i in (8, 9, 10, 11, 12)] + [k[12][1]], 9.0, 10.16, P)
    h.dazu("steinfeld", 9, [(0.0, 3.04, 10.05, 10.2)], ST, 0.08)
    h.dazu("walmdach", ring(h, 1, 2, 13, 20), T, 5.8, 0.6, D, H)
    for f, x, t, z in ((16, 3.72, 3.0, 0.9), (18, 7.61, 4.5, 2.0), (23, 5.44, 4.0, 1.7)):
        h.dazu("walmdach", block(h, f, 0.0, x, t), T, z, 0.5, D, H)
    m, y = 6.48, 9.25
    G = [(1.5, 0.0), (1.5, 1.75), (m, 8.2), (11.46, 1.75), (11.46, 0.0)]
    h.dazu("giebelwand", 4, G, P, [(x, 1.05, 0.2, 1.95) for x in (2.75, 5.2, 7.75, 10.2)] + [(m + x, 0.55, 3.55, 4.6) for x in (-1.65, -0.55, 0.55, 1.65)], y=y, kante=0.04, ersetzt=False, stein=ST)
    h.dazu("kasten", 4, 1.5, 11.46, 0.36, 1.7, y - 0.2, y + 1.7, P)
    h.dazu("kasten", 4, 0.0, 1.5, 0.0, 1.55, y - 0.2, y + 0.65, P)
    h.dazu("giebelwand", 4, [(m - 2.2, 0.0), (m, 2.85), (m + 2.2, 0.0)], D, [], y=y + 5.1, t=-0.07, kante=0.0, ersetzt=False, stein=D)
    h.dazu("kasten", 4, m - 4.35, m + 4.35, -0.35, 0.05, y + 2.4, y + 2.62, H)
    h.dazu("zwerchdach", 4, [(0.8, 0.9), (m, 8.25), (12.16, 0.9)], 1.6, y, D, 0.65, H)
    h.dazu("zwerchdach", (h._pkt(4, 0.0, 1.5), h._pkt(4, 11.46, 1.5)), [(2.2, 2.7), (m, 8.25), (10.76, 2.7)], 8.0, y, D, 0.0, brett=False)
    h.dazu("rueckgiebel", 4, [(1.5, 1.75), (m, 8.2), (11.46, 1.75)], y, 9.4, D)
    h.dazu("steinfeld", 4, [(x - 0.12, x + 0.12, 8.2, 8.6) for x in (3.3, 6.75, 10.4)], ST, 0.05, fern=False)
    h.dazu("steinfeld", 6, [(x - 0.12, x + 0.12, 8.05, 8.45) for x in (0.8, 3.8)], ST, 0.05, fern=False)
    for f, x, t in ((6, 1.5, 6.5), (13, 3.0, 5.0)):
        h.dazu("kamin", h.bei(f, x, t), 13.6, 18.2, f=f)
    return dict(dach=D, kranz=False)


@V.haus("sb3", "CnYs", S6)
def sb3(h):
    """Sebastian-Bach-Straße 3. Foto Sebastian-Bach-Straße 3 09-2012.jpg. Apricotfarbene Villa mit genuteten Hausecken, davor dunkle Holzveranda mit Bogenstellung und Altan, Brüstungen mit Andreaskreuzen, Schiefermansarde mit weißer Doppelgaube unter Muschelgiebel und zwei einzelnen Gauben.
    ANNAHME: Garten- und Seitenfronten"""
    P, ST, H, T = "Putz#dfb67f", "Stein#dcd2bd", "Glatt#3a3832", 10.8
    A = stil(P, [(1.95, 0.9, 1.95, dict(dach="gerade")), (5.8, 0.85, 1.95, dict(dach="gerade"))], sockel=1.85, stein=ST, sockelstoff="Putz#caa879", b=1.05, baender=[(1.8, 0.2, 0.1), (5.45, 0.24, 0.1)])
    abheben(h, 0, 1, y=T)
    k = h.kanten
    W = (k[0][0], k[7][1])
    L = math.dist(*W)
    h.rundum(A, {(0, 7): "weg"})
    tu, br = dict(br=0.1, fh=2.75, dach=None), dict(b=1.25)
    h.front(*W, {**A, "oben": T, "achsen": [e(2.0), fenster(5.05, tu, tu), fenster(7.15, tu, tu), fenster(L - 1.75, br, br)], "steilbis": False})
    h.dazu("laube", W, 3.6, 8.5, 2.0, 1.75, 3.6, 4, "kreuz", H, dach=None, pfosten=0.17, buege=0.6, kragen=False, unterbau="Putz#caa879")
    h.dazu("laube", W, 3.5, 8.6, 5.7, 1.85, 0.95, 4, "kreuz", H, dach=None, pfosten=0.15, buege=0.0, kragen=False)
    V_ = (h._pkt(W, 3.6, -1.75), h._pkt(W, 8.5, -1.75))
    for x in (1.35, 3.55):
        h.dazu("lunette", V_, x, 0.7, 1.15, 0.55, "Glatt#3b3d3e", 0.03)
    h.dazu("steinfeld", W, [(L - 2.25, L - 1.25, 0.85, 1.35), (1.5, 2.5, 0.85, 1.35)], "Glatt#3b3d3e", 0.02)
    for f, z in ((W, L), (8, 12.97), (10, 12.98)):
        fugen(h, f, 2.1, 10.2, "Putz#c0976a", [(1.0, z - 1.0)], teil=0.42)
    h.dazu("mansarddach", ring(h, 0, 8, 9, 10), T, 2.6, 0.95, 1.4, "Schiefer")
    Z = [k[0][0], k[7][1], k[8][1], k[9][1]]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.5, 0.45, ST)
    g = dict(giebel=False, gesims=True, tief=1.7, t=0.25, stein="Fensterweiss")
    h.dazu("dachgaube", W, 6.1, T + 0.35, b=1.75, h=1.65, doppel=True, **g)
    h.dazu("bogenkopf", W, 6.1, T + 2.1, 0.95, t0=0.12, t1=1.9, stoff=ST, stich=0.85)
    h.dazu("lunette", (h._pkt(W, 0.0, 0.12), h._pkt(W, L, 0.12)), 6.1, T + 2.2, 1.3, 0.55, "Stein#c9b48f", 0.05)
    for f, x in ((W, 2.0), (W, L - 1.75), (8, 3.0), (8, 9.9), (9, 3.0), (9, 9.1), (10, 3.0), (10, 9.9)):
        h.dazu("dachgaube", f, x, T + 0.35, b=1.0, h=1.5, **g)
    h.dazu("kamin", h.bei(8, 6.0, 5.0), 13.4, 16.0, f=8)
    return dict(kranz=False)


@V.haus("sb13", "G4ET", S4)
def sb13(h):
    """Sebastian-Bach-Straße 13. Foto Sebastian-Bach-Straße 13 09-2012.jpg. Unsanierter brauner Putzbau mit weit ausladendem Gesims unter dem helleren Attikageschoss, halbrunder Sandsteinvorbau mit hohen Fenstern und Balusterbrüstung.
    ANNAHME: linker Teil hinter der Fichte, Garten- und Seitenfronten"""
    P, P2, ST, T, D = "Putz#b9a076", "Putz#cbb98f", "Stein#bba981", 13.54, "Dach#9c5744"
    A = stil(P, [(2.6, 0.7, 2.2), (6.8, 1.1, 1.95)], sockel=2.4, stein=ST, sockelstoff="Putz#a5916c", b=1.05, baender=[(10.95, 0.38, 0.55)])
    A["reihen"].append(dict(y=11.2, stoff=P2, br=0.45, fh=1.45))
    abheben(h, 0, y=6.75)
    k = h.kanten
    bo = lambda x, b: dict(oben=6.7, baender=[], wandstoff=ST, reihen=[dict(y=2.6, stoff=ST, br=0.55, fh=2.95)], achsen=[e(x, b=b, gewaende=None)])  # noqa: E731
    h.rundum(A, {0: [e(1.7), e(4.4), e(7.2)], 1: bo(0.84, 1.1), 2: bo(0.84, 1.1), 3: bo(0.56, 0.75), 4: bo(0.56, 0.75), 5: bo(0.84, 1.1), 6: []})
    h.front(k[0][1], k[6][0], {**A, "oben": T, "achsen": [fenster(1.5, None, dict(br=0.15, fh=2.9), {}), fenster(4.4, None, dict(br=0.15, fh=2.9), {})], "steilbis": False})
    Z = [k[i][0] for i in (1, 2, 3, 4, 5)] + [k[5][1]]
    h.dazu("traufe_an", Z, 6.72, False, 0.35, 0.5, ST)
    h.dazu("altan", Z, 6.75, "steindocken", ST)
    for f in range(1, 6):
        h.dazu("steinfeld", f, [(0.0, 0.17, 2.4, 6.2), (math.dist(*k[f]) - 0.17, math.dist(*k[f]), 2.4, 6.2)], ST, 0.12)
    h.dazu("traufe_an", [*[k[i][0] for i in (0, 7, 8, 9)], k[0][0]], T + 0.02, True, 0.2, 0.25, ST)
    h.dazu("kamin", h.bei(8, 6.0, 5.0), 16.0, 19.0, f=8)
    return dict(dach=D, kranz=False)


@V.haus("sb15", "BEAi", S4)
def sb15(h):
    """Sebastian-Bach-Straße 15. Foto Sebastian-Bach-Straße 15 09-2012.jpg. Gelbes Haus mit rotem Satteldach, Mittelrisalit mit eigenem Giebel und gekuppelten Fenstern, beiderseits je eine Achse mit steinerner Giebelgaube, Giebelseite mit zwei Achsen in drei Geschossen.
    Spaliere weggelassen. ANNAHME: Garten- und Nordostseite"""
    P, ST, T, D, H = "Putz#dcca82", "Stein#b9ab82", 8.72, "Dach#a35c43", "Holzbraun"
    A = stil(P, [(1.2, 0.9, 1.65, dict(dach="gerade")), (4.45, 0.85, 1.65, dict(dach="gerade")), (7.6, 0.55, 1.35)], sockel=0.9, stein=ST, rahmen="Fensterdunkel", b=0.95)
    abheben(h, 1, y=T, decke="Dachbahn")
    k = h.kanten
    do = dict(doppel=True, b=0.62)
    h.rundum(A, {2: [], 3: [e(2.1)], 4: dict(oben=T + 0.8, achsen=[]), 5: dict(oben=T - 0.56, achsen=[fenster(2.485, do, do, None)]), 6: dict(oben=T + 0.8, achsen=[]), 7: [e(2.1)], 8: [e(2.6), e(6.2)], 9: [e(2.2)], 10: [], 12: []})
    h.front(k[12][1], k[2][0], {**A, "oben": T, "baender": [], "achsen": [], "steilbis": False})
    satteldach(h, 8, T, 3.45, 13.57, D, H, 0.45, 0.25, links=[(4.3, 9.27)], rechts=[(4.37, 13.57)])
    G = [(0.0, 0.0), (4.525, 3.45), (9.05, 0.0)]
    h.dazu("giebelwand", 8, G, P, [(2.6 + 0.35, 0.8, 0.15, 1.35), (6.1, 0.8, 0.15, 1.35)], y=T, kante=0.0, ersetzt=False, stein=ST)
    h.dazu("giebelwand", (h._pkt(8, 9.05, 13.57), h._pkt(8, 0.0, 13.57)), G, P, [], y=T, kante=0.0, ersetzt=False, stein=ST)
    y = T + 0.8
    h.dazu("kasten", 5, 0.0, 4.97, 0.36, 3.0, T - 0.6, y, P)
    h.dazu("giebelwand", 5, [(0.0, -1.3), (0.0, 0.0), (2.485, 2.45), (4.97, 0.0), (4.97, -1.3)], P, [(2.1, 0.62, -1.15, 0.15), (2.87, 0.62, -1.15, 0.15)], y=y, t=-0.02, kante=0.0, ersetzt=False, stein=ST)
    h.dazu("zwerchdach", 5, [(-0.4, -0.4), (2.485, 2.45), (5.37, -0.4)], 5.0, y, D, 0.25, H)
    for f in (3, 7):
        h.dazu("dachgaube", f, 2.1, T + 0.45, b=0.85, h=1.45, t=0.35, giebel=True, tief=2.6, stoff=D, stein=ST)
    h.dazu("kamin", h.bei(8, 5.0, 6.5), 11.4, 13.2, f=8)
    return dict(dach=D, kranz=False)


@V.haus("sb17", "GQ1M", S4)
def sb17(h):
    """Sebastian-Bach-Straße 17. Foto Sebastian-Bach-Straße 17 01-2013.jpg. Graubraune unsanierte Villa, Mittelrisalit mit zwei Achsen unter Dreiecksverdachungen, seitlich Segmentverdachungen, über der Traufe verschieferter Dachaufbau mit Giebel und dreiteiligem Fenster.
    ANNAHME: Garten- und Seitenfronten"""
    P, ST, T = "Putz#a89d8a", "Stein#968c79", 8.27
    A = stil(P, [(0.75, 0.85, 1.75, dict(dach="gerade")), (4.1, 0.9, 1.65, dict(dach="segment"))], sockel=0.65, stein=ST, b=0.95)
    abheben(h, 0, 1, y=T)
    k = h.kanten
    dr = dict(dach="dreieck")
    h.rundum(A, {2: [], 3: [e(2.05)], 4: [], 5: [fenster(1.65, {}, dr), fenster(3.5, {}, dr)], 6: [], 7: [e(2.2)], 8: [e(2.4), e(6.6)], 9: [e(2.1)], 10: [], 11: [e(1.6), e(3.8)], 12: [], 13: [e(1.9)], 14: [e(2.3)]})
    h.dazu("walmdach", ring(h, 3, 8, 9, 14), T, 3.0, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 5, 0.0, 5.16, 5.0), T, 1.4, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 11, 0.0, 5.38, 5.5), T, 1.7, 0.0, "Schiefer", ST)
    h.dazu("traufe_an", [k[i][0] for i in range(2, 15)] + [k[14][1]], T + 0.02, False, 0.45, 0.5, ST)
    h.dazu("steinfeld", 5, [(0.0, 5.16, T - 0.75, T - 0.6)], ST, 0.05)
    h.dazu("zwerchhaus", 5, 0.95, 4.2, T + 0.1, T + 1.6, [(1.85, 0.5, T + 0.4, T + 1.35), (2.575, 0.8, T + 0.4, T + 1.35), (3.3, 0.5, T + 0.4, T + 1.35)], "dreieck", 1.0, 5.0, "Schiefer", "Schiefer", ueber=0.22, t=0.35, stein=ST)
    h.dazu("kamin", h.bei(7, 0.6, 4.6), 10.6, 12.4, f=7)
    return dict(kranz=False)


@V.haus("sb22", "CV1R", S4)
def sb22(h):
    """Sebastian-Bach-Straße 22. Foto Sebastian-Bach-Straße 22 08-2012.jpg. Helles Haus mit zartem Grünton, Risalit und Giebelseite unter steilen Satteldächern mit weit überstehenden dunklen Dachkanten, Fenster mit cremefarbenen Rahmen, an der Giebelseite Veranda mit weißer Brüstung.
    Bewuchs weggelassen. ANNAHME: Garten- und Südwestseite"""
    P, ST, T, D, H = "Putz#d3d9d5", "Stein#d3c9a4", 9.66, "Dach#8f5142", "Glatt#46403c"
    A = stil(P, [(1.6, 0.9, 1.65), (4.75, 0.85, 1.65), (7.7, 0.5, 0.7, dict(b=0.75))], sockel=1.0, stein=ST, b=0.95, baender=[(7.55, 0.12, 0.05)])
    abheben(h, 2, 3, y=T)
    k = h.kanten
    F = (k[18][0], k[2][1])
    L = math.dist(*F)
    gr = dict(b=0.8, br=0.5, fh=1.35)
    do, d3 = dict(doppel=True, b=0.78), dict(doppel=True, b=0.72, br=0.5, fh=1.35)
    h.rundum(A, {2: [], 3: [], 13: [e(2.1)], 14: [], 15: [fenster(2.645, do, do, d3)], 16: [], 17: [e(2.0)], 18: [], 19: [e(0.93, b=0.8)], 0: [e(1.2), e(2.95)], 1: []})
    h.front(*F, {**A, "oben": T, "achsen": [fenster(1.9, None, dict(br=0.15, fh=2.35), gr), fenster(4.1, None, dict(br=0.15, fh=2.35), gr)], "steilbis": False})
    satteldach(h, F, T, 2.7, 13.4, D, H, 0.75, 0.8, links=[(3.97, 9.26)], rechts=[(0.92, 12.5)], ende=False)
    h.dazu("giebelwand", F, [(0.0, 0.0), (L / 2, 2.7), (L, 0.0)], P, [(L / 2, 0.35, 0.9, 1.35)], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    h.dazu("giebelwand", (h._pkt(F, L, 13.4), h._pkt(F, 0.0, 13.4)), [(0.0, 0.0), (L / 2, 2.5), (L, 0.0)], P, [], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    G = [(0.0, 0.0), (2.645, 2.65), (5.29, 0.0)]
    h.dazu("giebelwand", 15, G, P, [], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    h.dazu("zwerchdach", 15, [(-0.8, -0.8), (2.645, 2.65), (6.09, -0.8)], 4.0, T, D, 0.0, H)
    h.dazu("ortgang", 15, G, 0.8, T, D, H, seite=0.8)
    for x in (-0.8, 5.29):
        h.dazu("untersicht", block(h, 15, x, x + 0.8, 1.1), T - 0.82, H)
    abheben(h, 4, y=4.66)
    Z = [k[19][0], k[0][0], k[1][0], k[1][1]]
    h.dazu("aufbau", [*Z], 4.3, 4.68, P)
    h.dazu("altan", Z, 4.7, None, "Fensterweiss")
    h.dazu("bruestung", Z, 4.72, "docken", "Fensterweiss", 0.95, 0.12)
    return dict(dach=D, kranz=False)


@V.haus("sb24", "JgIx", S4)
def sb24(h):
    """Sebastian-Bach-Straße 24. Foto Sebastian-Bach-Straße 24 08-2012.jpg. Weiße Villa mit steilem rotem Mansarddach, an der Südwestseite Schweifgiebel über Zierfries und großem Rundbogenfenster, daneben Doppelgaube, an der Ostecke dreigeschossiger Turm mit Pyramidendach und zwei Spitzen.
    ANNAHME: Garten- und Nordostseite, Achsen am Turm"""
    P, ST, T, T2, D = "Putz#d4d3cd", "Stein#b5a98c", 9.0, 11.9, "Dach#a85f4c"
    A = stil(P, [(1.4, 0.9, 1.75), (4.9, 0.85, 1.85)], sockel=1.2, stein=ST, rahmen="Fenstergruen", b=1.0)
    abheben(h, 0, 1, y=T)
    k = h.kanten
    s7, D3 = dict(b=0.7), [*A["reihen"], dict(y=9.0, stoff=P, br=0.6, fh=1.6)]
    h.rundum(A, {2: [], 3: [e(0.9, b=0.85)], 4: [], 5: [e(1.3)], 6: [], 7: [e(2.3), e(5.8)], 8: [fenster(0.95, s7, s7), fenster(2.2, s7, s7), fenster(3.9, {}, dict(form="rund", b=1.25, br=0.7, fh=2.1)), e(7.4), e(10.3)], 9: [e(2.6), e(6.4)],
                 10: dict(oben=T2, achsen=[]), 11: dict(oben=T2, reihen=D3, achsen=[e(1.7), e(4.2)]), 12: dict(oben=T2, reihen=D3, achsen=[e(2.3)]), 13: []})
    R = ring(h, 7, 8, 9, 12)
    V_ = (k[1][0], k[5][1])
    for w in (R, block(h, V_, 0.0, math.dist(*V_), 9.42)):
        h.dazu("mansarddach", w, T, 3.9, 2.6, 0.3, D, "Dachbahn")
    h.dazu("walmdach", block(h, 3, 0.0, 1.8, 1.2), T - 0.3, 0.8, 0.2, D, ST)
    h.dazu("traufe_an", [h._pkt(8, 5.6, 0.0), k[9][0], k[9][1]], T + 0.02, False, 0.4, 0.4, ST)
    h.dazu("traufe_an", [k[13][0], k[0][0], k[1][0], k[6][0], k[7][0], k[8][0]], T + 0.02, False, 0.4, 0.4, ST)
    m = 2.8
    G = schweif(m, [(2.8, 0.0), (2.8, 1.3), (2.2, 1.95, -0.12), (1.5, 2.9, -0.12), (0.75, 4.0, -0.15), (0.7, 4.6), (0.0, 5.15, 0.2)])
    h.dazu("giebelwand", 8, G, P, [(x, 0.6, 0.35, 1.75) for x in (1.2, 1.95, 3.55, 4.3)], y=T, first=(m, 3.8), tiefe=6.0, kante=0.14, ersetzt=False, stein=ST)
    h.dazu("steinfeld", 8, [(0.0, 5.6, 8.85, 9.05), (0.0, 5.6, 8.0, 8.12)], ST, 0.12)
    h.dazu("steinfeld", 8, [(x - 0.2, x + 0.2, 8.25, 8.72) for x in np.arange(0.4, 5.5, 0.6)], ST, 0.07, fern=False)
    h.dazu("steinfeld", 8, [(0.0, 5.6, 8.12, 8.85)], "Stein#c9bfa4", 0.04)
    q = risalit(h, 11, 0.0, 5.91, 4.7, T - 0.3, T2, P)
    h.dazu("walmdach", q, T2, 3.5, 0.35, D, ST)
    h.dazu("steinfeld", 11, [(0.0, 5.91, T - 0.1, T + 0.1)], ST, 0.08)
    h.dazu("steinfeld", 12, [(0.0, 4.68, T - 0.1, T + 0.1)], ST, 0.08)
    for x in (2.36, 3.55):
        h.dazu("knauf", h.bei(11, x, 2.35), T2 + 3.55, 1.1, "Gittergrau")
    h.dazu("dachgaube", 8, 8.6, T + 0.6, b=1.9, h=1.5, t=0.5, giebel=True, doppel=True, tief=2.4, stoff=D, stein=ST)
    for f, x in ((9, 4.6), (0, 3.0), (0, 6.6), (7, 4.0)):
        h.dazu("dachgaube", f, x, T + 0.7, b=0.95, h=1.35, t=0.5, giebel=True, tief=2.2, stoff=D, stein=ST)
    h.dazu("kamin", h.bei(9, 5.0, 6.0), 12.6, 15.0, f=9)
    return dict(dach=D, kranz=False)


def balken(h, f, xs, y0, y1, aus, stoff, b=0.14):
    """Reihe kleiner Kragbalken unter einem Dachüberstand, nur aus der Nähe und in der Mittelstufe"""
    for x in xs:
        h.dazu("kasten", f, x - b / 2, x + b / 2, -aus, 0.0, y0, y1, stoff, fern=False)


@V.haus("sf5", ["BSvl", "Eiw3"], S4)
def sf5(h):
    """Schaufußstraße 5 und 7. Foto Schaufußstraße 5-7 08-2012.jpg. Doppelhaus unter hohem rotem Walmdach, links hellgraue, rechts cremefarbene Hälfte, je ein breiter Dachaufbau mit geschweiften Flanken und eigenem Dach, links Bogen des Hauseingangs, rechts Loggien, linke Seitenwand im Obergeschoss mit Ziegeln behängt.
    Bewuchs weggelassen. ANNAHME: Eingang der rechten Hälfte, Garten- und Südwestseite"""
    P, P2, ST, T, D = "Putz#c6c7ca", "Putz#e0d5b8", "Stein#b9a99c", 8.9, "Dach#ab5a40"
    A = stil(P, [(1.7, 0.9, 1.85), (5.1, 0.95, 1.7)], sockel=1.4, stein=ST, sockelstoff="Putz#a9a9aa", b=1.05)
    abheben(h, 0, 2, 3, y=T, decke="Dachbahn")
    k = h.kanten
    lo = lambda ab, bis: dict(art="loggia", bb=2.6, ab=ab, bis=bis, bogen="gerade", platte=0)  # noqa: E731
    AB = [A["reihen"][0], {**A["reihen"][1], "stoff": D}]
    ni = lambda: dict(oben=6.2, achsen=[])  # noqa: E731
    h.rundum(A, {0: ni(), 1: ni(), 2: ni(), 3: ni(), 4: dict(reihen=AB, achsen=[e(2.2), e(5.6), e(9.0)]), 5: "weg",
                 7: dict(wandstoff=P2, achsen=[]), 8: dict(wandstoff=P2, achsen=[e(1.5), e(4.0)]), 9: dict(wandstoff=P2, achsen=[]), 10: dict(oben=T, achsen=[e(1.6), e(4.0)]), 16: ni(), 17: ni()})
    mi, B2 = h._pkt(5, 7.68, 0.0), {**A, "oben": T, "steilbis": False}
    h.front(k[5][0], mi, {**B2, "achsen": [fenster(1.05, dict(art="tuer", b=1.45, form="rund", ab=1.45, bis=4.7, tuer="Holzdunkel"), {}), fenster(2.75, dict(b=0.5, br=1.3, fh=1.1), None), e(4.5), e(6.5)]})
    h.front(mi, k[5][1], {**B2, "reihen": [{**w, "stoff": P2} for w in A["reihen"]], "achsen": [e(1.3), e(3.2), fenster(5.9, lo(0.3, 2.7), lo(0.9, 2.75))]})
    pl = lambda a, b: h.front(a, b, {**A, "oben": T, "achsen": [], "steilbis": False})  # noqa: E731
    pl(k[6][1], k[9][1])
    pl(k[11][1], k[14][1])
    h.dazu("altan", [k[7][0], k[8][0], k[8][1], k[9][1]], 3.3, "gitter")
    c = schnitt(k[4], k[15])
    pl(k[15][1], c)
    pl(c, k[3][1])
    h.dazu("aufbau", [k[15][1], k[16][1], k[17][1], k[0][1], k[1][1], k[2][1], k[3][1]], 5.9, 6.3, P)
    R = ring(h, 4, 5, 6, 11)
    h.dazu("walmdach", R, T, 5.4, 0.45, D, "Holzbraun")
    for x0, x1, s in ((2.9, 7.5, P), (7.9, 12.5, P2)):
        G = [(x0, 0.0), (x0 + 0.12, 0.9), (x0 + 0.45, 1.7), (x0 + 0.95, 2.35), (x0 + 1.0, 2.8), (x1 - 1.0, 2.8), (x1 - 0.95, 2.35), (x1 - 0.45, 1.7), (x1 - 0.12, 0.9), (x1, 0.0)]
        m = (x0 + x1) / 2
        h.dazu("giebelwand", 5, G, s, [(m + x, 0.75, 0.7, 1.95) for x in (-1.15, 0.0, 1.15)], y=T, kante=0.07, ersetzt=False, stein=ST)
        h.dazu("kasten", 5, x0 + 0.1, x1 - 0.1, 0.36, 3.2, T, T + 1.0, s)
        h.dazu("kasten", 5, x0 + 0.95, x1 - 0.95, 0.36, 3.4, T + 0.9, T + 2.75, s)
        h.dazu("zwerchdach", (h._pkt(5, 0.0, 0.3), h._pkt(5, 15.36, 0.3)), [(x0 - 0.05, 0.0), (x0 + 0.07, 0.95), (x0 + 0.42, 1.75), (x0 + 0.95, 2.45), (x1 - 0.95, 2.45), (x1 - 0.42, 1.75), (x1 - 0.07, 0.95), (x1 + 0.05, 0.0)], 4.0, T, D, 0.0, brett=False)
        h.dazu("walmdach", block(h, 5, x0 + 0.9, x1 - 0.9, 4.2), T + 2.8, 1.5, 0.3, D, ST)
    h.dazu("treppe", 5, 1.05, 1.6, 1.45, 7)
    h.dazu("klebdach", [h._pkt(5, 12.1, 0.0), h._pkt(5, 15.1, 0.0)], 4.85, 0.4, 0.35, D, "Holzbraun")
    for f, x, t in ((4, 9.6, 2.0), (4, 6.0, 3.6), (5, 7.7, 4.6)):
        h.dazu("kamin", h.bei(f, x, t), 9.8, 14.6 if f == 4 and x < 7 else 13.2, f=f)
    return dict(dach=D, kranz=False)


@V.haus("sf6", "Edbl", S4)
def sf6(h):
    """Schaufußstraße 6. Foto Schaufußstraße 6 08-2012.jpg. Eingeschossiges Haus aus orangerotem Klinker mit Sandsteingliederung und roten Bögen, Giebelrisalit mit steinernen Schrägen, Rundfenster und Aufsatz, daneben Dach mit dunklen Holzgauben unter kleinen Ziegelhelmen, heller Kamin.
    ANNAHME: rechte Hälfte der Straßenfront, Garten- und Nordostseite"""
    K, ST, T, D = "Klinker#c0804f", "Stein#bdb39c", 5.74, "Dach#a85f4f"
    A = stil(K, [(1.35, 0.95, 1.9, dict(form="segment"))], sockel=1.2, stein=ST, sockelstoff="Klinker#b0704c", b=1.0, baender=[(4.75, 0.12, 0.07)])
    k = h.kanten
    h.rundum(A, {0: [e(x) for x in (2.2, 5.4, 8.6, 11.8)], 7: [], 8: [e(x) for x in (1.8, 4.9, 8.0, 11.2)], 9: [e(2.6)], 10: [], 11: [e(1.8), e(4.2), e(7.6), e(10.2)]})
    for f, X in ((8, (1.8, 4.9, 8.0, 11.2)), (9, (2.6,)), (11, (1.8, 4.2, 7.6, 10.2))):
        for x in X:
            h.dazu("lunette", f, x, 4.3, 1.55, 0.3, "Klinker#9c4636", 0.05)
    for f, L in ((8, 13.37), (9, 5.21), (11, 12.06), (10, 0.4)):
        h.dazu("steinfeld", f, [(0.0, L, y, y + 0.1) for y in (1.9, 5.0)], "Klinker#a04a38", 0.02, fern=False)
    m = 3.0
    G = [(0.0, 0.0), (0.0, 1.0), (0.32, 1.12), (0.55, 1.35), (m - 0.38, 5.0), (m - 0.38, 5.35), (m, 5.65), (m + 0.38, 5.35), (m + 0.38, 5.0), (5.45, 1.35), (5.68, 1.12), (6.0, 1.0), (6.0, 0.0)]
    h.dazu("giebelwand", 11, G, K, [(m - 0.45, 0.68, 0.35, 1.85, "segment"), (m + 0.45, 0.68, 0.35, 1.85, "segment"), (m, 0.55, 3.35, 3.9, "auge")], y=T - 0.05, first=(m, 4.9), tiefe=6.5, kante=0.2, ersetzt=False, stein=ST)
    h.dazu("steinfeld", 11, [(0.0, 0.42, T - 0.9, T + 0.35), (5.58, 6.0, T - 0.9, T + 0.35)], ST, 0.08)
    h.dazu("steinfeld", 11, [(0.1, 5.9, T + 0.45, T + 0.55), (0.5, 5.5, T + 0.05, T + 0.15)], "Klinker#a04a38", 0.03)
    h.dazu("lunette", 11, m, T + 1.9, 1.9, 0.42, "Klinker#9c4636", 0.05)
    for f, x in ((8, 5.2), (8, 9.6), (9, 3.0)):
        aufsatz(h, f, x - 1.0, x + 1.0, 0.3, 3.2, T + 0.55, T + 2.35, A, "Holzdunkel", [e(1.0, b=1.2, teilung="drei", gewaende=None)], 0.5, 1.1, (0.85, 0.5, D, "Holzdunkel"))
    h.dazu("kamin", h.bei(11, 0.4, 2.6), 6.6, 11.2, b=0.8, t=0.8, f=11, stoff="Putz#c9c4bd")
    h.dazu("traufe_an", [h._pkt(11, 6.0, 0.0), k[11][1]], T, False, 0.42, 0.5, ST)
    return dict(dach=D)


@V.haus("sf8", "EJtB", S4)
def sf8(h):
    """Schaufußstraße 8. Foto Schaufußstraße 8 08-2012.jpg. Pfirsichfarbene Villa mit weißlichen Gewänden und flachem Dach, davor dunkelgrüne zweigeschossige Holzveranda mit Bogenstellung und kleinem Giebel.
    ANNAHME: Front hinter dem Nadelbaum, Garten- und Nordostseite"""
    P, ST, T, H = "Putz#e3ba91", "Stein#d3cdc3", 9.18, "Glatt#53574a"
    A = stil(P, [(1.6, 0.9, 1.95), (5.15, 0.75, 1.9)], sockel=1.5, stein=ST, sockelstoff="Putz#cdc6bb", b=1.0, baender=[(4.95, 0.18, 0.08), (1.35, 0.16, 0.08)])
    abheben(h, 0, 1, 2, y=T)
    k = h.kanten
    W = (k[11][0], k[15][1])
    L = math.dist(*W)
    tu = dict(br=0.05, fh=2.6, b=1.1)
    h.rundum(A, {2: [], 3: [], 4: [], 5: [e(0.98, b=0.8)], 6: [], 7: [], 8: [], 10: [e(3.4), e(6.4), e(9.4)], (11, 15): "weg"})
    h.front(*W, {**A, "oben": T, "achsen": [e(2.2), fenster(5.6, tu, tu), fenster(7.9, tu, tu), e(L - 2.0)], "steilbis": False})
    h.dazu("laube", W, 4.25, 9.2, 1.6, 2.7, 3.5, 3, "brett", H, dach=None, pfosten=0.2, buege=0.75, kragen=False, unterbau="Sockelstein")
    h.dazu("laube", W, 4.25, 9.2, 5.15, 2.7, 3.6, 3, "brett", H, dach=None, pfosten=0.18, buege=0.75, kragen=False)
    F = (h._pkt(W, 4.25, -2.7), h._pkt(W, 9.2, -2.7))
    G = [(0.0, 0.0), (2.475, 1.35), (4.95, 0.0)]
    h.dazu("giebelwand", F, G, H, [], y=8.75, kante=0.03, ersetzt=False, stein=H)
    h.dazu("zwerchdach", F, [(-0.45, -0.25), (2.475, 1.35), (5.4, -0.25)], 5.0, 8.75, "Schiefer", 0.45, H)
    h.dazu("ortgang", F, G, 0.45, 8.75, "Schiefer", H, sprengwerk=0.6, seite=0.4)
    h.dazu("untersicht", block(h, F, 0.0, 4.95, 2.7), 8.74, H)
    h.dazu("walmdach", ring(h, 0, 1, 10, 11), T, 2.4, 0.0, "Schiefer", ST)
    h.dazu("aufbau", [k[i][0] for i in range(2, 9)] + [k[8][1]], T - 0.4, T + 0.05, P)
    Z = [k[i][0] for i in range(12)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.42, 0.5, ST)
    h.dazu("kamin", h.bei(10, 6.0, 5.0), 10.6, 12.8, f=10)
    return dict(kranz=False)


@V.haus("sf18", "FQwT", S4)
def sf18(h):
    """Schaufußstraße 18. Foto Schaufußstraße 18 08-2012.jpg. Weißes Haus, dessen Front als breiter Mansardgiebel bis unter die gemusterte Traufkante reicht, im Erdgeschoss Kastenerker mit braunem Holzbalkon, durchgehender Blumenkasten unter den Dachfenstern.
    Hausinschrift weggelassen. ANNAHME: linke Kante hinter dem Baum, Garten- und Seitenfronten"""
    P, ST, T, D, H = "Putz#d6d6d3", "Stein#aaa598", 8.1, "Dach#a4584a", "Glatt#5b3a30"
    A = stil(P, [(1.45, 0.75, 1.9), (4.95, 0.9, 1.75)], sockel=1.3, stein=ST, sockelstoff="Stein#a39a88", b=1.0)
    abheben(h, 0, 1, y=T)
    abheben(h, 2, y=4.7)
    k = h.kanten
    W = (k[13][0], k[17][1])
    L = math.dist(*W)
    br = dict(b=1.4, teilung="drei")
    D3 = [*A["reihen"], dict(y=8.1, stoff=P, br=0.7, fh=1.5)]
    ri = lambda w: dict(oben=10.4, reihen=D3, achsen=w)  # noqa: E731
    h.rundum(A, {0: ri([e(1.2), e(2.8)]), 1: ri([]), 19: ri([]), 9: ri([]), 10: ri([e(1.95)]), 11: ri([]), 13: "weg", 17: "weg", 14: [e(0.78, b=0.55)], 15: [fenster(2.105, dict(drilling=True, b=1.15, b2=0.65))], 16: [e(0.78, b=0.55)]})
    h.front(*W, {**A, "oben": T, "achsen": [fenster(2.0, br, br), fenster(6.4, None, dict(br=0.05, fh=2.6)), e(L - 2.1)], "steilbis": False})
    h.dazu("aufbau", [k[14][0], k[15][0], k[16][0], k[16][1]], 4.4, 4.75, P)
    h.dazu("traufe_an", [k[14][0], k[15][0], k[16][0], k[16][1]], 4.75, False, 0.3, 0.35, ST)
    h.dazu("laube", W, 4.15, 8.2, 4.85, 1.5, 0.95, 1, "brett", H, dach=None, pfosten=0.14, buege=0.0, kragen=False)
    G = [(0.0, 0.0), (0.25, 1.5), (0.85, 3.2), (L - 0.85, 3.2), (L - 0.25, 1.5), (L, 0.0)]
    h.dazu("giebelwand", W, G, P, [(x, 1.0, 0.75, 2.25) for x in (3.2, L / 2 + 0.05, L - 3.1)], y=T, kante=0.03, ersetzt=False, stein=ST)
    tief = 14.1
    B = (h._pkt(W, L, tief), h._pkt(W, 0.0, tief))
    h.dazu("giebelwand", B, G, P, [(x, 1.0, 0.75, 2.25) for x in (3.2, L - 3.1)], y=T, kante=0.03, ersetzt=False, stein=ST)
    M = [(-0.3, -0.2), (0.15, 1.55), (0.8, 3.3), (L - 0.8, 3.3), (L - 0.15, 1.55), (L + 0.3, -0.2)]
    h.dazu("zwerchdach", W, M, tief + 0.4, T, D, 0.4, H)
    h.dazu("walmdach", block(h, W, 0.7, L - 0.7, tief), T + 3.3, 3.2, 0.45, D, H)
    h.dazu("steinfeld", W, [(0.95, L - 0.95, T + 2.72, T + 3.1)], "Stein#9a958c", 0.05)
    h.dazu("steinfeld", W, [(x, x + 0.26, T + 2.79, T + 3.03) for x in np.arange(1.1, L - 1.2, 0.5)], "Glatt#e0ddd4", 0.08, fern=False)
    h.dazu("kasten", W, 1.5, L - 1.4, -0.35, 0.0, T + 0.42, T + 0.64, H)
    for f, x, t in ((0, 3.92, 4.0), (10, 3.89, 4.5)):
        q = risalit(h, f, 0.0, x, t, 7.8, 10.4, P)
        h.dazu("walmdach", q, 10.4, 1.3, 0.35, D, H)
    h.dazu("walmdach", block(h, 5, 0.0, 4.15, 3.0), T, 1.4, 0.35, D, H)
    h.dazu("kamin", h.bei(W, 5.2, 4.0), 12.5, 15.0, f=13)
    return dict(dach=D, kranz=False)


@V.haus("sf19", "D4qs", S4)
def sf19(h):
    """Schaufußstraße 19. Foto Schaufußstraße 19 09-2013.JPG. Große Villa im italienischen Stil: gequaderter Mittelbau mit Säulenvorhalle, Terrasse und drei Rundbogenfenstern, seitlich rosafarbene Blöcke mit Eckquadern und Dreiecksverdachungen, an der Südwestseite Vorbau mit drei hohen Bogenfenstern, weit überstehende flache Schieferdächer auf Kragbalken.
    ANNAHME: linker Teil hinter dem Baum, Garten- und Nordostseite"""
    P, Q, ST, T, T2, H = "Putz#e6cbb0", "Stein#cfc3a3", "Stein#c3b795", 11.03, 12.3, "Glatt#4a4038"
    A = stil(P, [(2.0, 0.95, 2.2, dict(dach="dreieck")), (6.4, 1.0, 2.25, dict(dach="gerade"))], sockel=1.9, stein=ST, b=1.05, baender=[(6.75, 0.24, 0.12)])
    abheben(h, 0, 1, 3, 4, y=T)
    k = h.kanten
    bo = dict(form="rund", b=1.0, br=0.35, fh=3.1, dach=None)
    q_ = lambda y, w: dict(oben=y, wandstoff=Q, achsen=w)  # noqa: E731
    h.rundum(A, {0: q_(T, [e(1.6), e(4.3)]), 1: q_(T, []), 21: q_(T, []), 3: [e(1.6), e(4.3)], 4: q_(T2, []), 6: q_(T2, []), 7: [e(2.6)], 8: [e(1.55)], 9: q_(T, []), 11: q_(T, []),
                 5: q_(T2, [fenster(3.2, dict(dach=None), bo), fenster(4.84, dict(art="tuer", b=1.3, ab=2.0, bis=4.9, tuer="Holzbraun", dach=None), bo), fenster(6.48, dict(dach=None), bo)]),
                 10: q_(T, [fenster(x, dict(dach=None), {**bo, "br": 0.1, "fh": 3.35, "b": 0.95}) for x in (1.75, 3.27, 4.79)]), 14: dict(oben=T, achsen=[]), 16: [], 17: [], 18: []})
    h.front(k[15][1], k[19][0], {**A, "oben": T, "achsen": [], "steilbis": False})
    for f, L, y in ((5, 9.68, T2 - 0.6), (10, 6.54, T - 0.6), (9, 1.51, T - 0.6), (0, 5.94, T - 0.6)):
        fugen(h, f, 2.0, y, "Stein#aa9f80", teil=0.44)
    for f, L in ((7, 5.94), (8, 3.06), (3, 5.87)):
        for x in ((0.3, L - 0.3) if f != 8 else (0.3,)):
            qsteine(h, f, x, 2.0, T - 0.5, ST, 0.6, 0.4, 0.86)
    h.dazu("arkade", 5, 2.2, 7.5, 1.9, 6.35, 2.1, 3, False, "Stein#d2ba8b", "Stein#d2ba8b", oben="gitter", unterbau="Sockelstein", dick=0.3)
    h.dazu("walmdach", ring(h, 2, 3, 8, 15), T, 2.5, 0.95, "Schiefer", H)
    for f, x, t, y, z in ((5, 9.68, 7.5, T2, 1.5), (10, 6.54, 5.5, T, 1.3), (0, 5.94, 5.0, T, 1.2)):
        q = block(h, f, 0.0, x, t)
        if y > T:
            risalit(h, f, 0.0, x, t, T - 0.3, y, Q)
        h.dazu("walmdach", q, y, z, 0.95, "Schiefer", H)
    for f, L, y in ((7, 5.94, T), (8, 3.06, T), (3, 5.87, T), (5, 9.68, T2), (10, 6.54, T), (15, 14.37, T)):
        balken(h, f, np.arange(0.3, L, 0.85), y - 0.5, y - 0.28, 0.75, H)
    for f, x, t in ((7, 2.0, 5.5), (3, 3.0, 5.5)):
        h.dazu("kamin", h.bei(f, x, t), 12.0, 14.6, f=f, stoff="Putz#d8bd88")
    return dict(kranz=False)


@V.haus("sf31", "Dn5y", S4)
def sf31(h):
    """Schaufußstraße 31. Foto Schaufußstraße 31 08-2012.jpg. Weißes dreigeschossiges Mietshaus, an beiden Enden Risalite mit Balkonen und niedrigen Schweifgiebeln mit Kugeln und Aufsatz, dazwischen drei Achsen, im ersten Obergeschoss die mittlere mit Segmentverdachung, grüne Fenster.
    ANNAHME: rechter Risalit hinter dem Baum wie links, Garten- und Seitenfronten"""
    P, ST, T = "Putz#d5d5d1", "Stein#c3bdaa", 13.1
    A = stil(P, [(0.95, 0.85, 1.95), (4.6, 0.9, 2.0, dict(dach="gerade")), (8.2, 1.0, 1.75)], sockel=0.8, stein=ST, rahmen="Fenstergruen", b=1.0, baender=[(4.45, 0.26, 0.12)])
    abheben(h, 0, 1, y=T)
    k = h.kanten
    ba = lambda **w: dict(art="balkon", b=1.15, bb=3.0, bt=1.1, **w)  # noqa: E731
    h.rundum(A, {1: [fenster(2.715, dict(b=1.2), ba(dach=None), ba(dach="dreieck"))], 2: [], 3: [e(1.7), fenster(4.215, {}, dict(dach="segment"), {}), e(6.73)], 4: [], 5: [fenster(2.735, dict(b=1.2), ba(dach=None), ba(dach="dreieck"))]})
    h.dazu("walmdach", ring(h, 0, 3, 6, 7), T, 3.0, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 9, 0.0, 4.26, 3.5), T, 0.9, 0.0, "Schiefer", ST)
    Z = [k[i][0] for i in range(12)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.45, 0.6, ST)
    for f, L in ((1, 5.43), (5, 5.47)):
        for x in (0.28, L - 0.28):
            qsteine(h, f, x, 0.9, T - 0.6, "Stein#cbc8bd", 0.55, 0.4, 0.86)
        m = L / 2
        G = schweif(m, [(m - 0.05, 0.0), (m - 0.05, 0.4), (1.75, 0.62, -0.12), (1.0, 1.35, -0.12), (0.55, 1.95, 0.12), (0.0, 2.2, 0.06)])
        h.dazu("giebelwand", f, G, P, [], y=T + 0.05, first=(m, 1.4), tiefe=3.0, kante=0.13, ersetzt=False, stein=ST)
        h.dazu("lunette", f, m, T + 0.65, 0.8, 0.6, ST, 0.07)
        for x, y in ((0.2, 0.4), (m, 2.15), (L - 0.2, 0.4)):
            h.dazu("knauf", h.bei(f, x, 0.15), T + y, 0.75, ST)
    for f, x, t in ((3, 4.2, 6.5), (0, 5.0, 4.0)):
        h.dazu("kamin", h.bei(f, x, t), 14.6, 17.0, f=f)
    return dict(kranz=False)


@V.haus("sf33", "DbXS", S4)
def sf33(h):
    """Schaufußstraße 33. Foto Schaufußstraße 33 09-2012.jpg. Mintgrünes dreigeschossiges Mietshaus, rechts zwei Achsen mit breiten Balkonen auf Konsolen, darüber steinerner Dachaufsatz mit Fenster, Bogengiebel und Kugeln, im ersten Obergeschoss abwechselnde Verdachungen.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T = "Putz#cfe0d6", "Stein#bdb5a2", 12.05
    A = stil(P, [(0.8, 0.8, 1.75, dict(form="segment")), (4.2, 0.95, 1.9, dict(dach="gerade")), (7.9, 0.9, 1.85)], sockel=0.7, stein=ST, rahmen="Fensterrot", b=1.0, baender=[(3.95, 0.2, 0.1)])
    abheben(h, 0, y=T)
    k = h.kanten
    dr, m = dict(dach="dreieck"), 12.1
    ba, tu = dict(art="balkon", bb=3.7, bt=1.3, x=m, dach=None), dict(br=0.05, fh=2.75, dach=None)
    h.rundum(A, {1: [fenster(1.3, {}, dr, {}), e(3.1), e(4.9), e(6.7), fenster(8.7, {}, dr, {}), fenster(m - 0.95, {}, ba, ba), fenster(m + 0.95, {}, tu, tu)], 2: [e(5.4), e(7.7), e(10.0)], 3: []})
    h.dazu("walmdach", block(h, 1, 0.0, 14.71, 11.12), T, 3.0, 0.0, "Schiefer", ST)
    h.dazu("walmdach", block(h, 5, 0.0, 11.75, 9.0), T, 2.4, 0.0, "Schiefer", ST)
    Z = [k[i][0] for i in range(8)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.45, 0.5, ST)
    h.dazu("kasten", 1, m - 2.3, m + 2.3, 0.0, 0.4, T, T + 0.75, ST)
    h.dazu("steinfeld", 1, [(m - 2.4, m + 2.4, T + 0.68, T + 0.8)], ST, 0.08)
    G = [(m - 1.35, 0.0), (m - 1.3, 0.35), (m - 1.0, 0.6), (m - 0.8, 1.1), (m - 0.8, 1.75), *[(m - 0.85 * math.cos(w), 1.85 + 0.7 * math.sin(w)) for w in np.linspace(0.0, math.pi, 7)], (m + 0.8, 1.75), (m + 0.8, 1.1), (m + 1.0, 0.6), (m + 1.3, 0.35), (m + 1.35, 0.0)]
    h.dazu("giebelwand", 1, G, ST, [(m, 0.75, 0.15, 1.45)], y=T + 0.75, first=(m, 2.2), tiefe=2.2, kante=0.08, ersetzt=False, stein=ST)
    for x, y, z in ((m - 2.1, 0.78, 0.65), (m + 2.1, 0.78, 0.65), (m, 3.25, 1.0)):
        h.dazu("knauf", h.bei(1, x, 0.18), T + y, z, ST)
    for f, x, t in ((1, 5.0, 5.5), (2, 5.0, 4.0)):
        h.dazu("kamin", h.bei(f, x, t), 14.0, 16.2, f=f)
    return dict(kranz=False)


@V.haus("sf35", "InZy", S4)
def sf35(h):
    """Schaufußstraße 35. Foto Schaufußstraße 35 08-2012.jpg. Blassgrünes dreigeschossiges Eckhaus, an der Ecke höherer Kopf mit steilem Schieferhelm und großen Fenstertüren im Erdgeschoss, zur Seitenstraße Balkone vor einer Doppelachse, grüne Fenster.
    ANNAHME: Straßenfront hinter dem Baum, Garten- und Nordostseite, Umriss des Helms"""
    P, ST, T, T2 = "Putz#d9dfcb", "Stein#c2b999", 11.25, 12.2
    A = stil(P, [(0.35, 0.75, 1.95), (3.85, 0.9, 1.9), (7.15, 0.8, 1.75)], sockel=0.3, stein=ST, rahmen="Fenstergruen", b=0.95, baender=[(3.6, 0.18, 0.08)])
    abheben(h, 0, y=T)
    k = h.kanten
    ba, tu, la = dict(art="balkon", bb=3.5, bt=1.1), dict(br=0.05, fh=2.75, dach=None), dict(b=1.6, br=0.05, fh=2.7)
    dr = dict(dach="dreieck")
    ko = lambda w: dict(oben=T2, achsen=w)  # noqa: E731
    h.rundum(A, {1: [fenster(2.4, la, {**ba, "bb": 2.6}, {}), e(5.4), fenster(8.4, {}, dr, {}), e(11.4), fenster(14.4, la, {}, {})], 2: ko([]), 3: ko([fenster(1.485, {**la, "b": 1.9}, dr, {})]), 4: ko([]), 5: [e(1.5), fenster(4.2, {}, {**ba, "x": 5.15}, {**ba, "x": 5.15}), fenster(6.1, {}, tu, tu), fenster(8.9, {}, dr, {})], 9: [], 10: []})
    h.dazu("walmdach", ring(h, 0, 1, 5, 6), T, 3.2, 0.0, "Schiefer", ST)
    h.dazu("untersicht", ring(h, 0, 1, 5, 6), T, ST)                          # das Dach läuft über den Rücksprung der Wand hinweg
    Z = [k[i][0] for i in range(12)]
    h.dazu("traufe_an", Z + Z[:1], T + 0.02, True, 0.4, 0.45, ST)
    c = np.asarray(h.bei(3, 1.485, 2.75))
    a, b = h._pkt(1, 17.22 - 2.2, 0.0), h._pkt(5, 2.2, 0.0)
    B = [a, k[2][0], k[3][0], k[4][0], k[5][0], b, h.bei(5, 2.2, 4.5), h.bei(1, 17.22 - 2.2, 4.5)]
    h.dazu("aufbau", B, T - 0.3, T2, P, "Schiefer")
    h.dazu("traufe_an", B + B[:1], T2 + 0.02, True, 0.36, 0.4, ST)
    r = max(math.dist(c, w) for w in B[1:5]) + 0.35
    p, q = k[3]
    h.dazu("helm", c, T2, [(r, 0.0), (r * 0.5, 3.5), (0.03, 3.9)], 8, math.atan2(q[1] - p[1], q[0] - p[0]), "Schiefer", True, 1.1)
    for f, x, t in ((1, 7.0, 6.0), (5, 7.5, 5.0)):
        h.dazu("kamin", h.bei(f, x, t), 13.4, 15.6, f=f)
    return dict(kranz=False)


@V.haus("rb5", "JLfV", S4)
def rb5(h):
    """Reinhold-Becker-Straße 5. Fotos Tolkewitzer Straße 2011-09 022.jpg, Tolkewitzer Straße 2011-09 024.jpg, Bruecke-Most-Villa Dresden.JPG, Reinhold-Becker-Straße 5, Dresden (2686).jpg. Orangefarbene Villa mit weißen Ecklisenen. Zur Tolkewitzer Straße breiter Mansardgiebel mit grauem Schieferbehang und vorgezogener ockergelber Dachuntersicht, Vorbau mit Drillingsfenster und Balusterbalkon, dahinter gerundeter Erker mit drei kleinen Fenstern. Zeltdach, im Nordwesten quadratischer Turm mit dreistufigem Helm, im Nordosten Anbau mit runder Dachterrasse, im Südosten Altan.
    Stuckgirlanden weggelassen. ANNAHME: Fenster der Nordwest- und Nordostseite, Form des Schweifgiebels unter dem Turm (nur von der Seite zu sehen), Windfang, Erdgeschoss im Südosten"""
    P, W_, S_, ST, T = "Putz#dc9e51", "Putz#d9d2c0", "Schiefer#9c9a94", "Stein#d8d0bc", 7.1
    D, DU, G_, HO = "Dach#9a4a36", "Dach#6e3f34", "Glatt#d3a04c", "Glatt#4a3630"
    A = stil(P, [(0.3, 0.85, 2.2), (4.0, 0.8, 1.75)], sockel=1.0, stein=ST, sockelstoff="Putz#c9bfae", b=1.0, baender=[(4.6, 0.16, 0.06)])
    for i, y in enumerate((4.5, 8.4, 4.1, 8.4, T, T, 4.5)):
        abheben(h, i, y=y)
    k = h.kanten
    W = (k[8][0], k[12][1])
    L, B = math.dist(*W), 13.46
    SO, NW = (W[1], h._pkt(W, L, B)), (h._pkt(W, 0.0, B), W[0])
    NO = (SO[1], NW[0])
    an = lambda *x: dict(oben=4.1, baender=[], sockel=0.3, reihen=[dict(y=0.3, stoff=P, br=0.35, fh=2.95)], achsen=[e(w, b=1.4) for w in x])  # noqa: E731
    at = lambda *x: dict(oben=4.5, baender=[], achsen=[nur(0, w) for w in x])  # noqa: E731
    te = lambda *x, b=0.75: dict(oben=8.4, achsen=[e(w, b=b) for w in x])  # noqa: E731
    h.rundum(A, {7: [e(2.2)], 8: [e(2.65)], 9: an(2.0), 10: an(1.23, 3.22, 5.21), 11: an(1.9), 12: [e(2.1)], 13: "weg", 14: at(2.0), 15: at(1.6, 4.5), 16: at(), 17: at(1.2), 18: at(), 19: at(),
                 20: dict(oben=8.4, achsen=[nur(1, 1.0, b=0.6)]), 21: te(1.75, b=1.0), 22: te(), 23: te(), 24: te(0.6), 25: te(0.6), 26: te(0.99), 0: te(0.8), 1: te(0.8), 2: te(), 3: te(1.6, b=1.0), 4: [nur(1, 1.6), nur(1, 4.2)], 5: [e(1.6), nur(1, 4.53), e(7.4)], 6: []})
    h.front(*SO, {**A, "oben": T, "achsen": [nur(1, 4.15), nur(1, 8.95, doppel=True, b=0.95), nur(0, 2.2)], "steilbis": False})
    for F, n in ((W, L), (SO, B)):                                                                 # weiße Ecklisenen
        h.dazu("steinfeld", F, [(0.0, 0.95, 1.0, T), (n - 0.95, n, 1.0, T)], W_, 0.04)
    h.dazu("steinfeld", 7, [(h.lang(7) - 0.95, h.lang(7), 1.0, T)], W_, 0.04)
    # Vorbau mit Balkon und gerundetem Erker
    X0, X1 = 4.36, 10.8
    V_ = [h._pkt(W, *w) for w in ((X0, 0.0), (X0, -1.6), (X1, -1.6), (X1, 0.0))]
    for i, ax in enumerate(([], [fenster(3.22, dict(drilling=True, b=1.15, b2=0.95))], [])):
        h.front(V_[i], V_[i + 1], {**A, "oben": 8.1, "sockel": 4.1, "baender": [], "reihen": [dict(y=4.1, stoff=P, br=0.75, fh=1.9)], "achsen": ax, "steilbis": False})
    h.dazu("altan", V_, 8.1, None, ST)
    v = [h._pkt(W, x, -1.6) for x in (X0 + 1.05, X1 - 1.05)]
    h.dazu("bruestung", [V_[0], V_[1], v[0]], 8.13, "mauer", W_, 1.0, fern=False)
    h.dazu("bruestung", v, 8.13, "steindocken", "Stein#cdb98c", 1.0, fern=False)
    h.dazu("bruestung", [v[1], V_[2], V_[3]], 8.13, "mauer", W_, 1.0, fern=False)
    h.dazu("traufe_an", h.zug(9, 11), 4.15, False, 0.25, 0.35, ST)
    h.dazu("pult", (V_[1], V_[2]), 0.0, X1 - X0, 2.28, 4.22, 4.6, 0.12, "Schiefer#5a5d60", P)
    m, y = (X0 + X1) / 2, 8.1
    bw = [h._pkt(W, m + x, -t) for x, t in ((-3.0, 0.0), (-2.35, 0.75), (-0.95, 1.2), (0.95, 1.2), (2.35, 0.75), (3.0, 0.0))]
    h.dazu("aufbau", bw, y - 0.1, T + 4.35, S_, "Schiefer")
    for i, b in ((1, 0.8), (2, 1.05), (3, 0.8)):
        l_ = math.dist(bw[i], bw[i + 1])
        h.dazu("steinfeld", (bw[i], bw[i + 1]), [(l_ / 2 - b / 2 - 0.1, l_ / 2 + b / 2 + 0.1, 8.75, 10.3)], ST, 0.03, fern=False)
        h.dazu("steinfeld", (bw[i], bw[i + 1]), [(l_ / 2 - b / 2, l_ / 2 + b / 2, 8.85, 10.2)], "Glatt#444a50", 0.045)
    # Mansarde mit Schiefergiebeln und ockergelber Untersicht
    G = [(0.0, 0.0), (0.7, 1.5), (1.45, 2.9), (2.65, 4.3)]
    M = [(-0.5, 0.6), (0.28, 1.75), (0.95, 3.1), (1.7, 4.6)]
    G, M = [w + [(L - a, b) for a, b in w[::-1]] for w in (G, M)]
    fe = dict(stein="Stein#a8a59d", kante=0.03, ersetzt=False, y=T, t=-0.015)
    h.dazu("giebelwand", W, G, S_, [(2.8, 1.1, 1.9, 3.45), (12.85, 1.1, 1.9, 3.45)], **fe)
    h.dazu("giebelwand", NO, G, S_, [(4.0, 1.0, 1.9, 3.4), (L / 2, 1.0, 1.4, 3.4), (L - 4.0, 1.0, 1.9, 3.4)], **fe)
    U = 1.1
    h.dazu("zwerchdach", (h._pkt(W, 0.0, -U), h._pkt(W, L, -U)), M, B + 2 * U, T, DU, 0.0, brett=False)
    mix = lambda p, q, w: (p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w - 0.015)  # noqa: E731
    for F, g, a, t in ((W, G, M, U), (NO, G, M, U), (SO, [(0.0, 0.0), (B, 0.0)], [(-U, 0.7), (B + U, 0.7)], 0.5), (NW, [(0.0, 0.0), (B, 0.0)], [(-U, 0.7), (B + U, 0.7)], 0.5)):
        h.dazu("kehle", F, g, a, t, T, G_)
        for p, q, r, s in zip(g, g[1:], a, a[1:]):
            n = max(2, round(math.dist(p, q) / 0.75))
            for i in range(n):
                u, w = (i + 0.42) / n, (i + 0.58) / n
                h.dazu("kehle", F, [mix(p, q, u), mix(p, q, w)], [mix(r, s, u), mix(r, s, w)], t - 0.02, T, "Glatt#5d4a38", fern=False)
    for F in (SO, NW):
        h.dazu("kasten", F, -U, B + U, -0.62, -0.48, T + 0.62, T + 0.76, "Rinne")
    for F in (W, NO):
        h.dazu("zwerchdach", (h._pkt(F, 0.0, -U), h._pkt(F, L, -U)), M, 0.1, T, DU, 0.05, "Holzdunkel", fern=False)
    h.dazu("zeltdach", [h._pkt(W, *w) for w in ((1.55, -U - 0.12), (L - 1.55, -U - 0.12), (L - 1.55, B + U + 0.12), (1.55, B + U + 0.12))], h.bei(W, L / 2, B / 2), T + 4.6, 7.0, D)
    h.dazu("knauf", h.bei(W, L / 2, B / 2), T + 11.5, 1.2, "Gittergrau", fern=False)
    h.dazu("kasten", SO, 6.7, 7.35, 4.9, 5.5, 14.5, 18.9, "Putz#c0973f")
    h.dazu("kasten", SO, 6.62, 7.43, 4.82, 5.58, 18.9, 19.05, "Stein#8f8a7e", fern=False)
    for a, b, ax in ((2.95, 4.75, [0.9]), (7.2, 10.95, [1.05, 2.7])):                              # Schleppgauben im Südosten
        q = [h._pkt(SO, *w) for w in ((a, 0.12), (b, 0.12), (b, 2.4), (a, 2.4))]
        h.front(q[0], q[1], {**A, "oben": T + 3.95, "sockel": T + 1.6, "baender": [], "reihen": [dict(y=T + 1.6, stoff=HO, br=0.35, fh=1.6)], "achsen": [e(x, b=1.25) for x in ax], "steilbis": False})
        h.dazu("aufbau", [q[1], q[2], q[3], q[0]], T + 1.5, T + 3.97, HO, "Dachbahn", innen=4)
        h.dazu("pult", (h._pkt(SO, 0.0, 1.75), h._pkt(SO, B, 1.75)), a - 0.1, b + 0.1, 1.63, T + 4.05, T + 4.78, 0.2, D, HO)
    # Turm und Schweifgiebel im Nordwesten
    K = [(0.0, 0.0), (0.2, 1.3), (0.9, 2.2), (1.8, 2.6), (2.5, 3.4), (3.4, 3.9), (4.535, 4.05)]
    K += [(9.07 - a, b) for a, b in K[-2::-1]]
    h.dazu("giebelwand", 5, K, P, [(4.535, 1.1, 0.9, 2.5)], y=T, kante=0.28, ersetzt=False, stein=ST)
    h.dazu("zwerchdach", 5, K[2:-2], 3.6, T, DU, 0.0, brett=False)
    q = [h._pkt(k[5], *w) for w in ((2.46, 0.5), (6.56, 0.5), (6.56, 4.6), (2.46, 4.6))]
    for a, b in zip(q, q[1:] + q[:1]):
        h.front(a, b, {**A, "oben": 15.4, "sockel": T, "baender": [(13.55, 0.16, 0.08)], "reihen": [dict(y=T, stoff=S_, br=1.0, fh=1.0), dict(y=13.65, stoff=HO, br=0.25, fh=1.05)], "achsen": [nur(1, x, b=0.95) for x in (0.8, 2.05, 3.3)], "steilbis": False})
    h.dazu("traufe_an", q + q[:1], 15.45, True, 0.5, 0.4, "Holzdunkel")
    spitz(h, 5, h.bei(5, 4.51, 2.55), 15.45, [(2.62, 0.0), (2.2, 0.75), (1.9, 1.45), (2.05, 1.42), (1.65, 2.1), (1.3, 2.65), (1.45, 2.62), (1.0, 3.15), (0.45, 3.65), (0.06, 4.05)], D, 1.7)
    # Dachterrasse, Altan, Windfang
    h.dazu("altan", h.zug(20, 3), 8.4, None, ST)
    h.dazu("bruestung", h.zug(20, 3), 8.43, "mauer", W_, fern=False)
    h.dazu("altan", h.zug(14, 19), 4.5, None, ST)
    h.dazu("bruestung", h.zug(14, 19), 4.53, "steindocken", W_, fern=False)
    for z, y in ((V_, 8.1), (h.zug(20, 3), 8.4), (h.zug(14, 19), 4.5)):
        h.dazu("fernwand", z, y, y + 0.95, W_)
    q = [h._pkt(k[4], *w) for w in ((1.5, 0.0), (1.5, -1.7), (5.4, -1.7), (5.4, 0.0))]
    h.dazu("aufbau", q, -0.5, 3.6, P, "Glatt#8f979c")
    h.dazu("traufe_an", q, 3.45, False, 0.2, 0.3, ST, fern=False)
    h.dazu("steinfeld", (q[1], q[2]), [(1.25, 2.65, -0.3, 2.75)], ST, 0.05, fern=False)
    h.dazu("steinfeld", (q[1], q[2]), [(1.4, 2.5, -0.3, 2.6)], "Glatt#5a4030", 0.065)
    return dict(dach=D, kranz=False, tuer=[((q[1], q[2]), 1.95, 0.0)])


@V.haus("rb8", "CgTQ", S4)
def rb8(h):
    """Reinhold-Becker-Straße 8. Foto Reinhold-Becker-Straße 8 08-2012.jpg. Helle Villa, in der Mitte steinerner Vorbau mit zwei breiten dunklen Fenstern, darüber offene dunkle Holzveranda mit Dachterrasse, Schieferdach mit weißen Giebelgauben, Eckquader.
    ANNAHME: Achsen hinter den Bäumen, Garten- und Seitenfronten"""
    P, ST, T, H = "Putz#d9d9d4", "Stein#c4b9a2", 10.2, "Glatt#4a4340"
    A = stil(P, [(1.5, 1.0, 2.2), (5.95, 0.9, 2.05, dict(dach="gerade"))], sockel=1.35, stein=ST, rahmen="Fensterdunkel", b=1.1, baender=[(5.6, 0.2, 0.1), (1.3, 0.14, 0.07)])
    abheben(h, 0, y=5.6)
    abheben(h, 1, y=T)
    k = h.kanten
    W = (k[2][0], k[6][1])
    tu = dict(br=0.05, fh=2.7, dach=None)
    gl = dict(b=1.85, br=0.75, fh=2.35, teilung="drei", gewaende=None)
    h.rundum(A, {2: [e(3.0)], 3: dict(baender=[], achsen=[e(1.07, b=1.1)]), 4: dict(baender=[], achsen=[fenster(1.35, gl), fenster(3.5, gl)]), 5: dict(baender=[], achsen=[e(1.07, b=1.1)]), 6: [e(2.8)]})
    h.front(k[2][1], k[6][0], {**A, "oben": T, "achsen": [fenster(1.35, None, tu), fenster(3.5, None, tu)], "steilbis": False})
    h.dazu("steinfeld", 4, [(x - 0.17, x + 0.17, 1.4, 5.3) for x in (0.2, 2.425, 4.65)], ST, 0.1)
    h.dazu("altan", [k[3][0], k[4][0], k[5][0], k[5][1]], 5.65, None)
    h.dazu("laube", W, 6.1, 10.9, 5.75, 2.05, 4.0, 2, "docken", H, dach=("flach", "Dachbahn", 0.3), pfosten=0.2, buege=0.8, kragen=False, ueber=0.55)
    h.dazu("laube", W, 6.4, 10.6, 10.15, 1.8, 0.95, 1, "brett", H, dach=None, pfosten=0.12, buege=0.0, kragen=False)
    satteldach(h, 1, T, 3.35, 16.43, "Schiefer", ST, 0.35, 0.25, rechts=[(5.4, 11.6)])
    for f in (1, 7):
        h.dazu("giebelwand", f, [(0.0, 0.0), (6.0, 3.35), (12.0, 0.0)], P, [(4.8, 0.9, 0.5, 1.9), (7.2, 0.9, 0.5, 1.9)], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    for w in ([k[1][1], k[2][1]], [k[6][0], k[6][1]], [k[0][0], k[0][1]]):
        h.dazu("traufe_an", w, T - 0.12, False, 0.3, 0.4, ST)
    for f, x in ((2, 0.3), (6, 5.23), (1, 11.7), (7, 0.3)):
        qsteine(h, f, x, 1.5, T - 0.6, "Stein#cbc5b6", 0.55, 0.4, 0.86)
    for x, b, z in ((3.4, 0.95, 1.6), (8.5, 1.5, 1.95), (13.4, 0.95, 1.6)):
        h.dazu("dachgaube", W, x, T + 0.5, b=b, h=z, t=0.6, giebel=True, tief=3.0, stein="Glatt#d4d8d2", doppel=b > 1)
    for x in (4.0, 8.2, 12.4):
        h.dazu("dachgaube", 0, x, T + 0.5, b=1.0, h=1.5, t=0.6, giebel=True, tief=3.0, stein="Glatt#d4d8d2", fern=False)
    h.dazu("kamin", h.bei(W, 11.0, 5.0), 12.8, 15.0, f=6)
    return dict(kranz=False)


@V.haus("rb10", "Cmhr", S4)
def rb10(h):
    """Reinhold-Becker-Straße 10. Foto Reinhold-Becker-Straße 10 08-2012.jpg. Weiße Villa, links Giebelflügel mit vieleckigem Erkervorbau und Balkon, darüber Doppelfenster unter Bogenverdachung und weit überstehender Giebel mit dunklen Streben, rechts zurückgesetzter Teil mit dunkler Holzveranda in zwei Geschossen.
    ANNAHME: Veranda hinter dem Nadelbaum, Garten- und Seitenfronten"""
    P, ST, T, H = "Putz#d8d9d7", "Stein#c9c6bb", 7.6, "Glatt#3d3c37"
    A = stil(P, [(0.9, 0.85, 1.95), (4.4, 0.75, 1.85)], sockel=0.8, stein=ST, b=0.95, baender=[(4.0, 0.12, 0.05)])
    abheben(h, 0, 1, y=T)
    abheben(h, 2, y=0.85)
    k = h.kanten
    W, W3, tu = (k[7][1], k[10][1]), (k[12][0], k[16][1]), dict(br=0.05, fh=2.55)
    L = math.dist(*W)
    er = lambda w: dict(oben=4.15, baender=[], achsen=w)  # noqa: E731
    h.rundum(A, {4: [e(1.2)], 5: [], 6: [e(1.2)], 7: [e(1.8), e(4.3)], 8: er([e(0.75, b=0.7)]), 9: er([fenster(1.45, dict(doppel=True, b=0.75))]), 10: er([e(0.81, b=0.75)]), 11: [], (12, 16): "weg"})
    h.front(*W, {**A, "oben": T, "achsen": [fenster(L / 2, None, dict(doppel=True, b=0.78, br=0.05, fh=2.5, dach="segment"))], "steilbis": False})
    V_ = math.dist(*W3)
    h.front(*W3, {**A, "oben": T, "achsen": [e(1.1), fenster(3.2, tu, tu), fenster(5.2, tu, tu), e(V_ - 1.3)], "steilbis": False})
    Z = [k[8][0], k[9][0], k[10][0], k[10][1]]
    h.dazu("altan", Z, 4.2, None, ST)
    h.dazu("bruestung", Z, 4.22, "gitter", "Gittergrau", 0.95, 0.0)
    satteldach(h, W, T, 1.95, 12.2, "Schiefer", H, 0.75, 0.95, rechts=[(1.3, 12.2)], sprengwerk=0.5)
    h.dazu("giebelwand", W, [(0.0, 0.0), (L / 2, 1.95), (L, 0.0)], P, [], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    h.dazu("giebelwand", (h._pkt(W, L, 12.2), h._pkt(W, 0.0, 12.2)), [(0.0, 0.0), (L / 2, 1.95), (L, 0.0)], P, [], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    satteldach(h, 17, T, 2.2, 9.3, "Schiefer", H, 0.75, 0.8, ende=False, sprengwerk=0.6)
    h.dazu("giebelwand", 17, [(0.0, 0.0), (5.04, 2.2), (10.08, 0.0)], P, [(5.04, 0.8, 0.35, 1.35)], y=T - 0.02, kante=0.0, ersetzt=False, stein=ST)
    h.dazu("aufbau", [k[4][0], k[5][0], k[6][0], k[6][1]], T - 0.5, T + 0.08, P)
    for y, z in ((0.9, 3.5), (4.4, 2.95)):
        h.dazu("laube", W3, 2.1, 6.3, y, 1.95, z, 3, "docken", H, dach=None if y < 2 else ("flach", "Schiefer", 0.2), pfosten=0.17, buege=0.6, kragen=False, unterbau="Sockelstein" if y < 2 else None)
    h.dazu("kamin", h.bei(W, L - 0.3, 3.2), 8.4, 11.0, f=9)
    return dict(kranz=False)


@V.haus("ta9b", "Ce7Q", S4)
def ta9b(h):
    """Tauscherstraße 9b. Foto Tauscherstraße 9b 08-2012.jpg. Helles Mietshaus mit rotem Mansarddach, langer verputzter Dachaufbau über der Straßenfront, braune Fensterläden im Obergeschoss, an der Ecke Erkervorbau mit Terrasse und darüber geschwungener Balkon auf dünner Stütze.
    ANNAHME: Garten- und Nordostseite"""
    P, ST, T, D = "Putz#dad2bd", "Stein#c6bda7", 8.0, "Dach#994838"
    A = stil(P, [(1.0, 0.75, 1.8), (4.4, 0.8, 1.65)], sockel=0.9, stein=ST, b=1.05, baender=[(4.2, 0.1, 0.05)])
    abheben(h, 0, y=T, decke="Dachbahn")
    abheben(h, 1, y=5.2, decke="Dachbahn")
    k = h.kanten
    W2 = (k[1][1], k[7][0])
    L2 = math.dist(*W2)
    X = (5.2, 8.0, 10.9, 14.3)
    br = dict(b=1.55, teilung="drei")
    h.rundum(A, {1: [e(1.2), e(3.3)], 2: [], 3: [e(2.2)], 4: [], 5: [], 6: [fenster(1.9, br)], 7: [fenster(2.3, {}, br), *[e(x) for x in X]]})
    h.front(*W2, {**A, "oben": T, "achsen": [fenster(2.4, None, {}), fenster(5.4, None, dict(br=0.05, fh=2.4))], "steilbis": False})
    h.dazu("aufbau", [k[i][0] for i in range(2, 7)] + [k[6][1]], 4.9, 5.25, P)
    h.dazu("traufe_an", [k[i][0] for i in range(2, 7)] + [k[6][1]], 4.45, False, 0.14, 0.2, ST)
    laeden(h, 7, X, 5.15, 6.9, 1.05, "Glatt#5d4238")
    laeden(h, 7, [2.3], 5.15, 6.9, 1.55, "Glatt#5d4238")
    laeden(h, 1, [1.2, 3.3], 5.15, 6.9, 1.05, "Glatt#5d4238", 0.4)
    R = ring(h, 0, 1, 7, 8)
    h.dazu("mansarddach", R, T, 3.0, 1.2, 3.4, D)
    h.dazu("traufe_an", [*R, R[0]], T + 0.02, True, 0.4, 0.35, ST)
    F = (R[2], R[3])
    LF = math.dist(*F)
    aufsatz(h, F, 1.7, LF - 1.0, 0.25, 4.5, T + 0.25, T + 3.0, A, P, [e(1.6, b=1.6, teilung="drei"), e(6.8, b=1.35, teilung="drei"), e(LF - 4.4, b=1.05)], 0.95, 1.45, (0.7, 0.3, D, ST))
    F1 = (R[1], R[2])
    aufsatz(h, F1, 1.4, 9.0, 0.3, 4.0, T + 0.25, T + 2.9, A, P, [e(1.6), e(4.6, b=1.2)], 1.0, 1.4, (0.6, 0.3, D, ST))
    B = [h._pkt(W2, x, -t) for x, t in ((2.4, 0.0), (2.9, 0.75), (4.0, 1.3), (5.6, 1.45), (7.4, 1.15), (L2 - 0.4, 0.5), (L2, 0.0))]
    h.dazu("aufbau", B, 7.72, 8.85, P)
    h.dazu("untersicht", B, 7.72, P)
    h.dazu("kasten", W2, 2.45, L2 - 0.05, 0.02, 0.6, T - 0.1, 8.84, P)
    h.dazu("traufe_an", B, 8.85, False, 0.1, 0.16, ST)
    h.dazu("kasten", W2, 5.5, 5.62, -1.3, -1.18, 5.2, 7.75, "Fensterweiss")
    for f, x, t in ((F, 4.0, 5.5), (0, 5.0, 4.5)):
        h.dazu("kamin", h.bei(f, x, t), 12.5, 15.6, f=7)
    return dict(dach=D, kranz=False)


@V.haus("ho21", "GA4R", S4)
def ho21(h):
    """Hofmannstraße 21. Foto Hofmannstraße 21 08-2012.jpg. Hellgraues dreigeschossiges Eckhaus mit braunen Fenstern, an der vorgezogenen Ecke Balkon und Dachaufsatz mit flachem Giebel, im ersten Obergeschoss wechselnd Dreiecks- und gerade Verdachungen, links Achse mit Doppelfenstern und Balkon.
    ANNAHME: Sockel hinter der Hecke, Gartenseiten"""
    P, ST, T = "Putz#d3d2c8", "Stein#a8a193", 12.3
    A = stil(P, [(1.3, 0.85, 1.95), (5.05, 0.85, 2.0, dict(dach="gerade")), (8.6, 0.85, 1.8)], sockel=1.2, stein=ST, rahmen="Glatt#94602f", b=0.95, baender=[(4.85, 0.26, 0.12), (8.45, 0.08, 0.04)])
    dr, dop = dict(dach="dreieck"), dict(doppel=True, b=0.6)
    h.rundum(A, {6: [fenster(1.5, dop, dict(art="balkon", b=1.1, bb=2.4, bt=1.1, dach="segment"), dop), e(4.0), fenster(6.0, {}, dr, {}), fenster(8.0, {}, dr, {}), e(10.0), e(12.0), e(14.2)], 7: [], 8: [fenster(2.4, {}, dr, {})], 9: [], 10: [],
                 11: [fenster(1.095, dict(b=1.35), dict(art="balkon", b=1.1, bb=2.15, bt=0.95, dach="dreieck"), dict(b=1.15))], 12: [], 13: [], 14: [], 15: [fenster(1.9, {}, dr, {})], 16: [], 17: [e(1.2), fenster(3.2, {}, dr, {}), fenster(5.1, {}, dr, {}), fenster(7.0, {}, dr, {}), e(8.9)]})
    a, b, m = -0.2, 2.39, 1.095
    h.dazu("kasten", 11, a, b, -0.05, 3.4, T, T + 1.7, P)
    G = [(a, 0.0), (a, 1.65), (m, 2.25), (b, 1.65), (b, 0.0)]
    F = (h._pkt(11, 0.0, -0.08), h._pkt(11, 2.19, -0.08))
    h.dazu("giebelwand", F, G, P, [], y=T, kante=0.03, ersetzt=False, stein=ST)
    h.dazu("steinfeld", F, [(a, b, T + 0.55, T + 0.65), (a, b, T + 1.05, T + 1.15)], ST, 0.04)
    h.dazu("zwerchdach", F, [(a - 0.35, 1.5), (m, 2.4), (b + 0.35, 1.5)], 3.6, T, "Schiefer", 0.35, "Holzdunkel")
    return {}


@V.haus("si1", "ErYT", S4)
def si1(h):
    """Simrockstraße 1. Foto Simrockstraße 1 08-2012.jpg. Blassblaues Wohnhaus der zwanziger Jahre auf rotbraunem Klinkersockel, weit ausladende gekehlte Traufe, darüber auf jeder Seite ein breiter verputzter Dachaufbau mit eigenem Ziegelwalm, hohes rotes Walmdach.
    Nach dem Luftbild: Aufbauten auch an den Gartenseiten. ANNAHME: Fenster der Garten- und Schmalseiten"""
    P, ST, T, D = "Putz#c0cacd", "Stein#dcd9cd", 10.4, "Dach#bd5f45"
    A = stil(P, [(1.3, 0.9, 1.5), (4.5, 0.95, 1.55), (7.55, 0.9, 1.45)], sockel=1.4, stein=ST, sockelstoff="Klinker#7d4b40", b=1.0, baender=[(8.2, 0.12, 0.05)])
    abheben(h, 0, y=T)
    br = dict(b=1.35)
    h.rundum(A, {0: [e(3.0), e(8.4)], 1: [e(2.55, b=0.85), e(5.9), e(7.8), e(9.7), e(11.6), fenster(14.7, br, br, br)], 2: [e(3.2), e(8.2)], 3: [e(2.4), e(5.6), e(8.6), e(11.6), e(14.8)]})
    R = ring(h, 0, 1, 2, 3)
    h.dazu("walmdach", R, T, 6.0, 0.0, D, ST)
    h.dazu("traufe_an", [*R, R[0]], T + 0.02, True, 0.75, 0.5, P)
    for f, x0, x1, X in ((1, 3.3, 14.2, (5.9, 7.8, 9.7, 11.6)), (2, 2.7, 8.8, (3.7, 5.05, 6.4, 7.75)), (3, 3.0, 13.9, (5.6, 7.6, 9.6, 11.6)), (0, 2.7, 8.8, (3.7, 5.05, 6.4, 7.75))):
        aufsatz(h, f, x0, x1, 0.3, 4.2, T + 0.25, 13.15, A, P, [e(x - x0, b=0.8 if f in (1, 3) else 0.65) for x in X], 1.0, 1.3, (0.9, 0.45, D, ST))
    h.dazu("kamin", h.bei(1, 7.5, 5.0), 14.0, 17.0, f=1)
    return dict(dach=D, kranz=False)


@V.haus("si2", "Ck4R", S4)
def si2(h):
    """Simrockstraße 2. Foto Simrockstraße 2 08-2012.jpg. Dreigeschossiges Mietshaus aus rotem Klinker mit reicher Sandsteingliederung, Achsen paarweise an den Seiten, im ersten Obergeschoss Doppelgiebel über den Paaren, breiter Sandsteinfries unter der Traufe.
    ANNAHME: Erdgeschoss hinter den Sträuchern, Garten- und Nordwestseite"""
    P, ST, T = "Klinker#b8685d", "Stein#cbc0a4", 13.08
    A = stil(P, [(1.55, 0.85, 1.95), (5.4, 0.85, 2.05, dict(dach="gerade")), (9.2, 0.85, 1.85)], sockel=1.3, stein=ST, b=0.95, baender=[(4.95, 0.3, 0.14), (9.55, 0.16, 0.06)])
    dr = dict(dach="dreieck")
    X = (1.4, 2.8, 5.0, 7.1, 9.3, 10.7)
    h.rundum(A, {6: [e(2.6), e(5.3), e(8.6)], 7: [e(x) if 4 < x < 8 else fenster(x, {}, dr, {}) for x in X], 0: [e(2.6), e(5.9), e(9.2)], 1: [e(2.0)], 2: [], 3: [e(2.07)], 4: [], 5: [e(1.9)]})
    for f, L in ((6, 11.83), (7, 12.11), (0, 11.83), (1, 4.14), (3, 4.15), (5, 3.83)):
        h.dazu("steinfeld", f, [(0.0, L, T - 1.15, T - 0.4)], ST, 0.05)
    h.dazu("steinfeld", 7, [(x - 0.6, x + 0.6, y, y + 0.55) for x in X for y in (1.7, 5.55, 9.0)], ST, 0.05)
    for f, x in ((7, 0.32), (7, 3.75), (7, 8.35), (7, 11.79), (6, 11.5), (6, 0.33)):
        qsteine(h, f, x, 1.45, 4.7, ST, 0.55, 0.4, 0.9)
    return {}


@V.haus("vs4", "EI0R", S4)
def vs4(h):
    """Voglerstraße 4. Foto Voglerstraße 4 08-2012.jpg. Blassgelbe Villa mit symmetrischer Front, in der Mitte leicht vorgezogen mit Dreierfenstern, oben halbrunder Aufsatz über der Verdachung, unten Dreiecksverdachungen, rechts zweigeschossige verglaste Veranda in Mintgrün.
    ANNAHME: linke Achse hinter dem Baum wie rechts, Sockel hinter der Hecke, Garten- und Südwestseite"""
    P, M, ST, T = "Putz#e4dfc4", "Glatt#b7d3c3", "Stein#b9b29c", 8.88
    A = stil(P, [(0.5, 0.75, 2.05, dict(dach="dreieck")), (4.45, 0.85, 2.0, dict(dach="gerade"))], sockel=0.45, stein=ST, b=1.0)
    abheben(h, 0, y=T)
    abheben(h, 1, y=8.38)
    k = h.kanten
    B = {**A, "oben": T, "steilbis": False}
    gl = lambda b: dict(b=b, br=0.6, fh=2.35, teilung="drei", dach=None, gewaende=None)  # noqa: E731
    ve = lambda w: dict(wandstoff=M, stein=M, achsen=w)  # noqa: E731
    h.rundum(A, {0: ve([]), 3: "weg", 4: "weg", 5: [], 6: "weg", 7: ve([fenster(1.35, gl(1.9), gl(1.9)), fenster(3.55, gl(1.9), gl(1.9))])})
    q = [h._pkt(4, x, t) for x, t in ((0.0, 0.3), (4.1, 0.3), (4.1, 0.0))]
    h.front(k[3][0], q[0], {**B, "achsen": [e(2.4), e(6.4), e(10.4)]})
    h.front(q[0], q[1], {**B, "achsen": [e(2.2)]})
    h.front(q[1], q[2], {**B, "achsen": []})
    dri = dict(drilling=True, b=1.05, b2=0.65)
    h.front(q[2], k[4][1], {**B, "achsen": [fenster(2.95, dri, dri)]})
    v = h._pkt(6, 4.67, 0.0)
    h.front(k[6][0], v, {**B, "achsen": [e(2.1)]})
    h.front(v, k[6][1], {**B, "oben": 8.38, "stein": M, "sockel": 0.45, "reihen": [{**w, "stoff": M} for w in A["reihen"]], "achsen": [fenster(1.0, gl(1.6), gl(1.6))]})
    for w in ((v, k[6][1]), 7, 0):
        L = math.dist(*(w if isinstance(w, tuple) else k[w]))
        h.dazu("steinfeld", w, [(0.0, L, y, y + 0.16) for y in (0.95, 3.75, 4.9, 7.9)], "Glatt#a3c4b2", 0.05)
    h.dazu("lunette", 4, 7.05, 7.75, 1.7, 0.75, ST, 0.12)
    h.dazu("steinfeld", 4, [(4.1, 4.35, 0.5, T - 0.5), (9.76, 10.01, 0.5, T - 0.5)], P, 0.05)
    h.dazu("kamin", h.bei(4, 6.0, 5.5), 10.8, 12.6, f=4, stoff="Putz#cfcabb")
    h.dazu("walmdach", ring(h, 1, 2, 3, 6), T, 2.8, 0.0, "Schiefer", ST)
    Z = [v, k[1][1], k[2][1], *q, k[4][1], k[5][1], v]
    h.dazu("traufe_an", Z, T + 0.02, True, 0.4, 0.5, ST)
    Y = [v, k[6][1], k[7][1], k[0][1]]
    h.dazu("aufbau", Y, 8.2, 8.42, M)
    h.dazu("traufe_an", Y, 8.4, False, 0.35, 0.3, M)
    return dict(kranz=False)


@V.haus("ta27", "C2FJ", S4)
def ta27(h):
    """Tauscherstraße 27. Fotos Tolkewitzer Straße 2011-09 009.jpg, Tauscherstraße 27 09-2012.jpg und Tolkewitzer Straße 42–44, Dresden (2297).jpg (rechter Bildrand). Ockergelbes Haus der Wohnanlage von 1924 bis 1926 mit dunkelgrünen Klappläden, umlaufendem rotem Musterband unter der Traufe, Rundbogenfenstern an den Ecken und breiten Dachaufbauten unter flachem Giebel.
    Nach dem Luftbild: Aufbau auch an der Nordostseite, drei Gauben hinten. ANNAHME: Erdgeschoss hinter der Hecke, Fenster der Gartenseite"""
    P, ST, T, D, L_, R_ = "Putz#dfc997", "Stein#c8b98f", 7.74, "Dach#ab5a48", "Glatt#2f5448", "Glatt#b06a50"
    A = stil(P, [(1.05, 0.85, 1.45), (3.9, 0.85, 1.45)], sockel=1.0, stein=ST, sockelstoff="Stein#8d7058", b=1.0)
    abheben(h, 0, y=T)
    k = h.kanten
    ru = dict(form="rund", b=1.35, br=0.65, fh=1.95, teilung="drei")
    bo = lambda x: fenster(x, ru, ru)  # noqa: E731
    X2 = [4.52 + 1.884 * i for i in range(8)]
    X1, X3 = (1.9, 3.7, 5.5), (5.85, 7.65, 9.45)
    h.rundum(A, {0: [e(x) for x in (2.0, 5.0, 8.0, 11.1, 14.2, 17.2, 20.2)], 1: [*[e(x) for x in X1], bo(7.7), bo(9.8)], 2: [bo(1.2), *[e(x) for x in X2], bo(21.0)], 3: [bo(1.55), bo(3.65), *[e(x) for x in X3]]})
    for f, X in ((1, X1), (2, X2), (3, X3)):
        for y in (1.9, 4.75):
            laeden(h, f, X, y, y + 1.45, 1.0, L_, 0.42 if f == 2 else 0.4)
    for f in range(4):
        L = math.dist(*k[f])
        h.dazu("steinfeld", f, [(0.0, L, T - 1.08, T - 0.56)], R_, 0.03)
        h.dazu("steinfeld", f, [(x - w, x + w, T - 0.82 - z, T - 0.82 + z) for i, x in enumerate(np.arange(0.3, L - 0.1, 0.4)) for w, z in (((0.12, 0.05), (0.045, 0.13))[i % 2],)], "Glatt#e0cfa4", 0.045, fern=False)
    R = ring(h, 0, 1, 2, 3)
    h.dazu("walmdach", R, T, 6.0, 0.0, D, ST)
    h.dazu("traufe_an", [*R, R[0]], T + 0.02, True, 0.55, 0.42, P)
    for f, x0, x1, X in ((2, 5.2, 17.2, [6.8 + 1.76 * i for i in range(6)]), (1, 2.9, 8.45, (3.95, 5.675, 7.4)), (3, 2.9, 8.45, (3.95, 5.675, 7.4))):
        F, m, z = (h._pkt(f, 0.0, 0.3), h._pkt(f, math.dist(*k[f]), 0.3)), (x0 + x1) / 2, 0.95 if f == 2 else 0.7
        h.dazu("giebelwand", F, [(x0, 0.0), (x0, 2.75), (m, 2.75 + z), (x1, 2.75), (x1, 0.0)], P, [(x, 0.95, 1.1, 2.4) for x in X], y=T, kante=0.03, ersetzt=False, stein=ST)
        h.dazu("kasten", F, x0, x1, 0.36, 4.6, T, T + 2.72, P)
        h.dazu("zwerchdach", F, [(x0 - 0.25, 2.68), (m, 2.86 + z), (x1 + 0.25, 2.68)], 5.4, T, "Schiefer#8d979c", 0.3, ST)
        h.dazu("steinfeld", F, [(x0, x1, T + 2.58, T + 2.74)], ST, 0.06)
        laeden(h, F, X, T + 1.1, T + 2.4, 0.95, L_, 0.36)
    for x in (5.5, 11.1, 16.7):
        h.dazu("dachgaube", 0, x, T + 0.9, b=1.7, h=1.5, t=0.35, giebel=False, tief=3.0, stein="Glatt#d8d4c6", doppel=True)
    for x, t in ((15.6, 4.8), (7.0, 4.8)):
        h.dazu("kamin", h.bei(2, x, t), 11.8, 14.6, f=2)
    return dict(dach=D, kranz=False)


@V.haus("hs1", "DeKc", S4)
def hs1(h):
    """Heinrich-Schütz-Straße 1. Foto Heinrich-Schütz-Straße 1 03-2013.jpg. Rosafarbene Villa in barocken Formen, Gartenfront mit zwei Eckpavillons unter rotbraunen Mansarddächern, dazwischen halbrunder Vorbau mit hohen Fenstern, Bogentür, Freitreppe und weißem Balkongeländer, dahinter breites Dachfenster.
    ANNAHME: Straßen- und Südseite, Dach dort als umlaufende Mansarde, Turmkappe nach dem LoD2"""
    P, ST, W_, T, D = "Putz#e6b39f", "Stein#dcdad4", "Glatt#e0dfda", 4.74, "Dach#8f4d43"
    A = stil(P, [(0.75, 0.85, 2.15, dict(form="segment"))], sockel=0.7, stein=ST, sockelstoff="Putz#d3a08e", b=1.0)
    abheben(h, 0, 1, 4, y=T, decke="Dachbahn")
    k = h.kanten
    wa = lambda w: dict(oben=T, achsen=w)  # noqa: E731
    hoch = lambda b: dict(b=b, br=0.15, fh=3.55, form=None, teilung="drei", wand=ST)  # noqa: E731
    vb = lambda w: dict(oben=5.48, achsen=w)  # noqa: E731
    pa = dict(b=1.65, teilung="drei")
    h.rundum(A, {0: wa([fenster(0.7, dict(b=0.6))]), 1: wa([]), 2: wa([e(1.6), e(3.8)]), 3: wa([]), 4: wa([e(1.5), e(4.35)]), 5: wa([]), 6: wa([]), 7: wa([e(1.8), e(4.3), e(6.8), e(9.3)]), 8: [], 9: [], 10: [fenster(0.84, dict(b=0.7))], 11: [], 12: [], 13: [e(2.1)], 14: [e(1.7), e(4.9)], 15: [e(2.1)],
                 16: wa([e(1.7), e(4.2)]), 17: wa([]), 18: wa([fenster(0.68, dict(b=0.6))]), 19: wa([fenster(1.75, pa)]), 20: vb([fenster(1.06, hoch(1.6))]), 21: vb([fenster(1.225, dict(art="tuer", b=1.6, form="rund", ab=0.75, bis=4.2, tuer=W_))]), 22: vb([fenster(1.23, hoch(1.75))]), 23: wa([fenster(1.4, pa)])})
    A_, B_ = schnitt(k[16], k[19]), schnitt(k[23], k[2])
    F = (A_, B_)
    LF = math.dist(*F)
    a, b = h._pkt(F, 0.0, 1.0), h._pkt(F, LF, 1.0)
    h.dazu("mansarddach", [b, schnitt(k[2], k[7]), schnitt(k[7], k[16]), a], T, 3.4, 1.15, 4.2, D)
    for f, x0, x1 in ((19, -0.95, 3.5), (23, -0.1, 4.1)):
        h.dazu("mansarddach", block(h, f, x0, x1, 4.6), T, 3.2, 0.8, 1.3, D)
        h.dazu("dachgaube", f, 1.75 if f == 19 else 1.4, T + 0.75, b=0.95, h=1.6, t=0.0, giebel=False, gesims=True, tief=1.6, stein=W_)
        h.dazu("lunette", f, 1.75 if f == 19 else 1.4, T + 2.42, 1.25, 0.35, W_, 0.1)
        h.dazu("knauf", h.bei(f, (x0 + x1) / 2, 2.3), T + 4.4, 0.6, "Gittergrau")
    h.dazu("mansarddach", block(h, 4, 0.0, 5.85, 3.2), T, 3.0, 0.8, 1.0, D)
    h.dazu("traufe_an", [k[22][1], *[k[i][0] for i in (0, 1, 2, 3, 4, 5, 6, 7)], k[7][1]], T + 0.02, False, 0.36, 0.42, ST)
    h.dazu("traufe_an", [*[k[i][0] for i in (16, 17, 18, 19)], k[19][1]], T + 0.02, False, 0.36, 0.42, ST)
    Z = [k[20][0], k[21][0], k[22][0], k[22][1]]
    h.dazu("altan", Z, 5.48, None, ST)
    h.dazu("bruestung", Z, 5.5, "docken", "Fensterweiss", 0.95, 0.0)
    p, q = np.asarray(F[0], float), np.asarray(F[1], float)
    m = float((np.asarray(h.bei(21, 1.225, 0.0)) - p) @ (q - p)) / LF
    aufsatz(h, F, m - 2.0, m + 2.0, 1.05, 3.6, 5.3, 8.1, A, P, [e(2.0, b=2.5, teilung="drei")], 0.6, 1.7, (0.35, 0.3, "Schiefer", ST))
    h.dazu("treppe", 21, 1.225, 2.3, 0.75, 5)
    for x, t in ((LF * 0.5 - 1.2, 6.2),):
        h.dazu("kamin", h.bei(F, x, t), 11.0, 13.6, f=19, stoff="Putz#c9c4bb")
    return dict(dach=D, kranz=False)


@V.haus("t42", ["GdoV", "Esw2"], S4)
def t42(h):
    """Tolkewitzer Straße 42 und 44. Foto Tolkewitzer Straße 42–44, Dresden (2297).jpg. Doppelhaus der Wohnanlage von 1924 bis 1926: cremefarbener Putz auf braunem Steinsockel, dunkelgrüne Klappläden, rotes Band unter dem zweiten Obergeschoss, zur Gartenseite zwei Vorbauten mit Loggia und Blumenfenster, hohes Walmdach mit weißen Spitzgauben.
    Zweiter Vorbau und Gauben der Straßenseite nach dem Luftbild. ANNAHME: Straßenseite und Nordwestseite"""
    P, ST, T, D, L_, R_ = "Putz#e0d7bf", "Stein#cdc3a8", 9.1, "Dach#b0553f", "Glatt#2f5448", "Glatt#9c5a45"
    A = stil(P, [(0.85, 0.75, 1.45), (3.8, 0.8, 1.45), (6.8, 0.6, 1.2)], sockel=0.9, stein=ST, sockelstoff="Stein#8d7058", b=0.95)
    abheben(h, 0, 1, y=T)
    k = h.kanten
    F, G = (k[1][0], k[5][1]), (k[7][0], k[10][1])
    LF, LG = math.dist(*F), math.dist(*G)
    B = {**A, "oben": T, "steilbis": False}
    h.rundum(A, {i: "weg" for i in range(11)})
    kl, tu = dict(b=0.5, fh=0.9), dict(art="tuer", b=1.2, ab=0.3, bis=2.6, tuer="Holzbraun")
    XF, XG, XS = (1.5, 12.5, 15.15, LF - 1.5), (1.8, 4.6, 10.0, 12.6, LG - 12.6, LG - 10.0, LG - 4.6, LG - 1.8), (4.2, 8.2)
    BX = (8.57, LF - 8.57)
    h.front(*F, {**B, "achsen": [*[e(x) for x in XF], *[fenster(x, kl, kl, kl) for x in (3.9, LF - 3.9)], *[fenster(x, None, None, {}) for x in BX]]})
    h.front(*G, {**B, "achsen": [*[e(x) for x in XG], *[fenster(x, tu, kl, kl) for x in (7.3, LG - 7.3)]]})
    h.front(*k[6], {**B, "achsen": [e(x) for x in XS]})
    h.front(*k[0], {**B, "achsen": [e(10.68 - x) for x in XS[::-1]]})
    for f, X, L in ((F, XF, LF), (G, XG, LG), (6, XS, 10.74), (0, [10.68 - x for x in XS[::-1]], 10.68)):
        for y, z in ((1.6, 1.45), (4.6, 1.45), (7.4, 1.2)):
            laeden(h, f, X, y, y + z, 0.95, L_, 0.42)
        h.dazu("steinfeld", f, [(0.0, L, 6.3, 6.66)], R_, 0.03)
        h.dazu("steinfeld", f, [(0.0, L, 6.66, 6.8)], ST, 0.1, fern=False)
    for m in BX:
        q = [h._pkt(F, m + x, -z) for x, z in ((-2.57, 0.0), (-2.57, 0.95), (-1.75, 1.75), (1.75, 1.75), (2.57, 0.95), (2.57, 0.0))]
        C = {**B, "oben": 6.55, "reihen": A["reihen"][:2], "baender": [(3.6, 0.1, 0.05), (6.35, 0.16, 0.08)]}
        lo = dict(art="loggia", bb=2.7, ab=0.95, bis=3.1, bogen="gerade", platte=0)
        for i in range(5):
            l_ = math.dist(q[i], q[i + 1])
            h.front(q[i], q[i + 1], {**C, "achsen": [fenster(l_ / 2, lo, dict(drilling=True, b=0.85, b2=0.8))] if i == 2 else [fenster(l_ / 2, dict(b=0.75), dict(b=0.75))] if i in (1, 3) else []})
        h.dazu("aufbau", q, 6.2, 6.56, P)
    R = ring(h, 0, 1, 6, 7)
    h.dazu("walmdach", R, T, 6.0, 0.0, D, ST)
    h.dazu("traufe_an", [*R, R[0]], T + 0.02, True, 0.5, 0.36, P)
    W_ = "Glatt#dcdad2"
    for f, X in ((F, [3.2, 8.5, LF / 2, LF - 8.5, LF - 3.2]), (G, [6.0, 9.2, 12.3, LG - 12.3, LG - 9.2, LG - 6.0]), (6, [5.37]), (0, [5.34])):
        J = (h._pkt(f, 0.0, 1.05), h._pkt(f, math.dist(*(f if isinstance(f, tuple) else k[f])), 1.05))
        for x in X:
            h.dazu("giebelwand", J, [(x - 0.62, 0.0), (x - 0.62, 0.95), (x, 2.3), (x + 0.62, 0.95), (x + 0.62, 0.0)], W_, [(x, 0.6, 0.25, 1.05)], y=T + 1.15, kante=0.03, ersetzt=False, stein=W_, fern=False)
            h.dazu("kasten", J, x - 0.6, x + 0.6, 0.36, 1.6, T + 1.0, T + 2.1, W_)
            h.dazu("zwerchdach", J, [(x - 0.8, 0.7), (x, 2.42), (x + 0.8, 0.7)], 2.6, T + 1.15, D, 0.12, W_)
    for x, z in ((5.8, 3.9), (11.9, 3.9), (21.7, 3.9), (14.8, 7.0), (24.4, 6.2)):
        h.dazu("kamin", h.bei(F, x, z), 12.6, 16.2, f=F, stoff="Klinker#bf8f5e", fern=x < 14 or x == 21.7)
    return dict(dach=D, kranz=False)


@V.haus("ta20", "DGLs", S4)
def ta20(h):
    """Tauscherstraße 20. Fotos Tauscherstraße 18 Blasewitz, Dresden, Germany - panoramio (2511).jpg, Tauscherstraße 18 Blasewitz, Dresden, Germany - panoramio (2605).jpg (links hinter der Nummer 18). Zweigeschossige Villa mit hellem Putz und dunklen Fenstern, in der Mitte der Straßenfront vieleckiger Erker über beide Geschosse mit eigenem Schieferwalm, seitlich davon flache Blechdächer, dahinter das Hauptdach.
    ANNAHME: linkes Feld der Straßenfront spiegelbildlich, Garten- und Nordostseite, Vorbau im Südwesten"""
    P, ST, SF, T = "Putz#d1cab9", "Stein#d6ceb9", "Schiefer#656a6e", 7.4
    A = stil(P, [(1.1, 0.9, 1.55), (4.2, 0.95, 1.5)], sockel=1.0, stein=ST, rahmen="Fensterdunkel", b=1.0)
    abheben(h, 0, 1, y=T)
    k = h.kanten
    h.rundum(A, {0: [e(0.9, b=0.6), e(2.5)], 1: [e(1.0, b=0.75)], 2: [e(0.97, b=1.15)], 3: [e(1.15, b=0.75)], 4: [], 5: [e(1.25), e(2.85, b=0.6)], 6: [e(5.55)], 7: [], 8: [e(1.03)], 9: [], 10: [e(1.1)], 11: [e(1.6), e(4.2), e(6.8)], 12: [], 13: [e(2.0)], 14: [e(2.0), e(5.7), e(9.4)]})
    F = (k[0][0], k[5][1])
    L = math.dist(*F)
    H = (h._pkt(F, 0.0, 2.5), h._pkt(F, L, 2.5))
    h.dazu("walmdach", innen([schnitt(*w) for w in ((k[14], H), (H, k[6]), (k[6], k[11]), (k[11], k[14]))], 0.08), T + 0.03, 3.65, 0.0, SF)
    a, b = h.lang(0), L - h.lang(5)
    for x0, x1 in ((0.0, a), (b, L)):
        h.dazu("pult", (h._pkt(F, 0.0, 2.6), h._pkt(F, L, 2.6)), x0 + 0.05, x1 - 0.05, 2.6, T + 0.12, T + 0.6, 0.2, "Glatt#8a5a50", P)
    E_ = (k[1][0], k[4][1])
    w = math.dist(*E_)
    c = h._pkt(E_, w / 2, 0.0)
    aus = lambda p: tuple(np.asarray(p) + (np.asarray(p) - np.asarray(c)) / math.dist(p, c) * 0.38)  # noqa: E731
    Z = [aus(p) for p in h.zug(1, 4)]
    h.dazu("zeltdach", Z, c, T + 0.05, 1.75, SF, zu=False)
    h.dazu("zwerchdach", E_, [(-0.38, 0.0), (w / 2, 1.63), (w + 0.38, 0.0)], 5.2, T + 0.05, SF, 0.0, brett=False)
    h.dazu("traufe_an", h.zug(0, len(k) - 1), T + 0.02, True, 0.32, 0.42)
    h.dazu("walmdach", block(h, 8, 0.0, h.lang(8), 2.0), T, 0.7, 0.0, SF)
    h.dazu("kamin", h._pkt(F, 4.4, 7.4), 9.6, 12.0, f=5)
    return dict(dach=SF, kranz=False)


@V.haus("sb2", "JOqe", S6)
def sb2(h):
    """Sebastian-Bach-Straße 2. Fotos Sebastian-Bach-Straße 2 08-2012.jpg (Giebel zur Straße), Pavillon Sebastian-Bach-Straße 2 Blasewitz 1.JPG, Pavillon Sebastian-Bach-Straße 2 Blasewitz 2.JPG (Gartenhäuschen auf der Mauer an der Tolkewitzer Straße).
    Schlichtes Haus mit steilem Ziegeldach, sandfarbener Giebel mit zwei weiß gefassten Fenstern. Lage des Häuschens nach dem Luftbild (weiße Ortgangkante).
    ANNAHME: Fenster unterhalb des Giebels (auf dem Foto zugewachsen), Längsseiten, Tiefe des Häuschens; die Laubsägearbeit in seinem Giebel ist vereinfacht"""
    P, ST, DA = "Putz#cbb39c", "Stein#d3cec3", "Dach#8b5a48"
    A = stil(P, [(1.0, 0.95, 1.6), (4.2, 0.95, 1.5)], sockel=0.7, stein=ST, rahmen="Fensterweiss", b=1.0)
    h.rundum(A, {4: dict(oben=5.95, achsen=[nur(0, 1.9), nur(0, 4.45), nur(0, 7.0)]), 2: [e(2.4), e(6.5)], 3: [e(1.7), e(4.6), e(7.5), e(10.4)], 1: [], 5: [], 0: [], 6: [], 7: [e(1.2, b=0.9), e(3.3, b=0.9)]})
    L, u = h.lang(4), 5.95
    G = [(0.0, 0.0), (0.0, 7.33 - u), (L / 2, 10.72 - u), (L, 7.33 - u), (L, 0.0)]
    h.dazu("giebelwand", 4, G, P, [(3.75, 0.95, 0.3, 1.9), (5.15, 0.95, 0.3, 1.9)], y=u, kante=0.02, dicke=0.3, stein=ST, abdeckung=DA)
    h.dazu("traufe_an", h.zug(3, 3), 7.33, False, 0.4, 0.45, ST)
    h.dazu("kasten", 4, -0.35, 0.55, -0.32, 0.1, 6.9, 7.3, ST)
    h.dazu("kasten", 4, L - 0.55, L + 0.35, -0.32, 0.1, 6.9, 7.3, ST)
    h.dazu("kamin", h.bei(3, 4.2, 3.6), 9.4, 11.5, f=3)
    gartenhaus(h, (5517.45, 117.6), (5516.2, 115.2))
    return dict(dach=DA, tuer=[(h.f(7), 2.25, 0.0)])


def gartenhaus(h, a, b):
    """Holzhäuschen auf der Gartenmauer: Giebelfront von a nach b mit Sprossenfenster zwischen Rautengittern, dahinter Bretterwände und ein niedrigerer Anbau"""
    HO, BR, GI, RO, DA = "Glatt#3b302d", "Glatt#6b5a55", "Glatt#74645f", "Glatt#6e4034", "Schiefer#66735f"
    f, L, y, T = (a, b), math.dist(a, b), 1.9, 2.7
    b0 = h.boden(*a) - h.ref
    y += b0
    o = y + 1.95
    h.dazu("kasten", f, -1.25, L + 0.5, -0.12, 0.35, b0 - 0.5, y - 0.14, "Sockel#77746d")
    h.dazu("kasten", f, -1.3, L + 0.55, -0.18, 0.41, y - 0.14, y, "Sockel#67655f")
    q = [h._pkt(f, x, t) for x, t in ((0.0, 0.0), (L, 0.0), (L, T), (0.0, T))]
    h.dazu("aufbau", q, b0 - 0.4, o, BR)
    an = [h._pkt(f, x, t) for x, t in ((0.0, T), (L, T), (L, T + 2.0), (0.0, T + 2.0))]
    h.dazu("aufbau", an, b0 - 0.4, o - 0.3, BR)
    h.dazu("fest", [h._pkt(f, x, t) for x, t in ((-1.25, -0.12), (L + 0.5, -0.12), (L + 0.5, T + 2.0), (-0.1, T + 2.0), (-1.25, 0.4))], b0 - 0.5, o)
    h.dazu("pult", (q[2], q[3]), -0.15, L + 0.15, 2.05, o - 0.45, o - 0.1, 0.15, DA, BR)
    S_ = (h._pkt(f, 0.0, T + 2.0), h._pkt(f, 0.0, 0.0))                       # linke Seite: Bretter mit dunklen Fugen, kleines Fenster im Anbau
    for i in range(12):
        h.dazu("steinfeld", S_, [(0.02, T + 1.95, y - 0.75 + i * 0.22, y - 0.735 + i * 0.22)], HO, 0.012, fern=False)
    h.dazu("steinfeld", S_, [(0.65, 1.25, y + 0.75, y + 1.5)], BR, 0.05, fern=False)
    h.dazu("steinfeld", S_, [(0.72, 1.18, y + 0.82, y + 1.43)], "Glatt#8f9aa2", 0.06, fern=False)
    m = L / 2
    h.dazu("steinfeld", f, [(0.0, 0.1, y, o), (L - 0.1, L, y, o), (0.66, 0.76, y, o), (L - 0.76, L - 0.66, y, o), (0.0, L, o - 0.12, o + 0.02), (0.0, L, y, y + 0.08)], HO, 0.07)
    h.dazu("steinfeld", f, [(0.76, L - 0.76, y + 0.08, o - 0.12)], "Glatt#c3c5c1", 0.02)
    h.dazu("steinfeld", f, [(m - 0.05, m + 0.05, y + 0.08, o - 0.12)] + [(x - 0.018, x + 0.018, y + 0.08, o - 0.12) for x in (m - 0.31, m + 0.31)] + [(0.76, L - 0.76, y + 0.08 + k * 0.4375 - 0.018, y + 0.08 + k * 0.4375 + 0.018) for k in (1, 2, 3)], HO, 0.045, fern=False)
    for x0, x1 in ((0.1, 0.66), (L - 0.66, L - 0.1)):
        h.dazu("steinfeld", f, [(x0, x1, y + 0.08, o - 0.12)], "Glatt#a39a93", 0.012)
        h.dazu("flaechig", f, lattenwerk(x0, x1, y + 0.08, o - 0.12, 0.135, 0.032), GI, -0.03, nur_=1)
    N_ = (h._pkt(f, L, 0.0), h._pkt(f, L, T))
    h.dazu("flaechig", N_, lattenwerk(0.05, T, y + 0.02, o - 0.05, 0.15, 0.034), HO, -0.03, nur_=1)
    hoch = 1.27
    h.dazu("flaechig", f, [[(0.0, o), (L, o), (m, o + hoch)]], "Glatt#2c1f1b", 0.0)
    h.dazu("flaechig", (h._pkt(f, L, T), h._pkt(f, 0.0, T)), [[(0.0, o), (L, o), (m, o + hoch)]], BR, 0.0)
    dreieck_ = Polygon([(0.16, o + 0.06), (L - 0.16, o + 0.06), (m, o + hoch - 0.12)])
    zier = [list(g.exterior.coords)[:-1] for v_ in lattenwerk(0.0, L, o, o + hoch, 0.19, 0.075) for g in [Polygon(v_).intersection(dreieck_)] if g.geom_type == "Polygon" and g.area > 0.002]
    h.dazu("flaechig", f, zier, RO, -0.04, nur_=1)
    h.dazu("steinfeld", f, [(m - 0.05, m + 0.05, o, o + hoch - 0.1)], HO, 0.07, fern=False)
    ue, st_ = 0.42, hoch / m
    K = [(-ue, -ue * st_), (m, hoch), (L + ue, -ue * st_)]
    h.dazu("zwerchdach", f, K, T + 0.12, o, DA, 0.38, holz="Glatt#a7a9a6")
    h.dazu("dachunter", f, K, -0.36, T + 0.1, o, HO)


@V.haus("rb7", "08hg", S4)
def rb7(h):
    """Ecklaube Tolkewitzer Straße / Reinhold-Becker-Straße. Fotos Ecklaube Tolkewitzer Straße-Reinhold-Becker-Straße Blasewitz 1.JPG, Ecklaube Tolkewitzer Straße-Reinhold-Becker-Straße Blasewitz 2.JPG, Reinhold-Becker-Straße 7 09-2012.jpg. Offene, fast schwarze Holzlaube
    auf einer Sandsteinmauer, gestrecktes Achteck, die breite Seite zur Kreuzung, Schindeldach mit kleinem Aufsatz. Lage nach Luftbild und Straßenachsen. ANNAHME: Rückseite wie vorn"""
    HO, ST, DA = "Glatt#3a342f", "Quaderstein", "Schiefer#666c62"
    C, u, w = np.array([5553.4, 205.1]), np.array([0.954, 0.30]), np.array([-0.30, 0.954])
    Z = lambda P: [tuple(C + u * a_ + w * b_) for a_, b_ in reversed(P)]  # noqa: E731
    # Mauer: vorn unter der Laube, seitlich weiter bis zu den Zäunen
    M = Z([(-3.75, 0.55), (-1.52, -1.95), (1.52, -1.95), (3.6, 0.7), (2.6, 2.0), (-2.6, 2.0)])
    Frei.ort(h, C, M, 1.6)
    b0 = min(h.boden(*p) for p in M) - h.ref
    y = b0 + 1.5
    h.rundum(stil("Putz#8f8674", [(1.0, 1.0, 1.0)], sockel=0.0), {i: "weg" for i in range(len(M))})
    h.dazu("aufbau", M, b0 - 0.6, y - 0.14, ST)
    D = [tuple(np.asarray(p) + (np.asarray(p) - C) * 0.018) for p in M]
    h.dazu("rahmendach", D, M, y - 0.14, y, "Sockel#85806f", "Sockel#85806f", dick=0.12)
    h.dazu("aufbau", M, y - 0.02, y + 0.002, "Sockel#85806f", "Sockel#85806f")
    O = Z([(-1.4, -1.7), (1.4, -1.7), (2.57, -0.2), (2.57, 0.2), (1.4, 1.7), (-1.4, 1.7), (-2.57, 0.2), (-2.57, -0.2)])
    yf, yt = y + 1.2, y + 1.68                                                # Fries zwischen yf und yt
    for i, a in enumerate(O):
        f = (a, O[(i + 1) % 8])
        L = math.dist(*f)
        n = 3 if L > 2.5 else 2 if L > 1.0 else 1
        t = L / n
        for j in range(n):
            h.dazu("kasten", f, j * t - 0.06, j * t + 0.06, -0.06, 0.06, y, yt, HO)
            h.dazu("kasten", f[::-1], L - j * t - 0.06, L - j * t + 0.06, -0.06, 0.06, y, yt, HO)          # Innenseite, kasten zeichnet hinten keine Fläche
            h.dazu("kasten", f, j * t - 0.085, j * t + 0.085, -0.085, 0.085, yf - 0.24, yf - 0.17, HO, fern=False)
        h.dazu("kasten", f, 0.0, L, -0.05, 0.05, yt - 0.06, yt + 0.03, HO)
        h.dazu("kasten", f[::-1], 0.0, L, -0.05, 0.05, yf - 0.05, yf + 0.02, HO, fern=False)
        h.dazu("kasten", f, 0.0, L, -0.05, 0.05, yf - 0.05, yf + 0.02, HO, fern=False)
        for j in range(n):                                                    # Fries mit rautenförmigen Löchern, darunter ausgeschnittene Bögen
            x0, x1 = j * t + 0.06, (j + 1) * t - 0.06
            k = max(1, round((x1 - x0) / 0.17))
            c = (x1 - x0) / k
            g = Polygon([(x0, yf), (x1, yf), (x1, yt - 0.06), (x0, yt - 0.06)])
            loch, m_ = [], (yf + yt - 0.06) / 2
            for i_ in range(k):
                mx = x0 + (i_ + 0.5) * c
                r = [(mx - c / 2, yf), (mx + c / 2, yf), (mx + c / 2, yt - 0.06), (mx - c / 2, yt - 0.06)]
                l = [(mx, m_ - 0.13), (mx + 0.05, m_), (mx, m_ + 0.13), (mx - 0.05, m_)]
                loch += [[r[0], r[1], l[0]], [r[1], l[1], l[0]], [r[1], r[2], l[1]], [r[2], l[2], l[1]], [r[2], r[3], l[2]], [r[3], l[3], l[2]], [r[3], r[0], l[3]], [r[0], l[0], l[3]]]
            h.dazu("flaechig", f, loch, HO, 0.0, nur_=0)
            h.dazu("flaechig_ab", f, [list(g.exterior.coords)[:-1]], HO, 0.0, 1)
            if t > 0.5:
                q_ = 0.26
                for sg, xa in ((1, x0), (-1, x1)):
                    B = [(xa, yf - 0.05)] + [(xa + sg * q_ * (1 - math.sin(v_)), yf - 0.05 - q_ * (1 - math.cos(v_))) for v_ in (0.0, 0.52, 1.05, 1.57)]
                    h.dazu("flaechig", f, [[B[0], p_, r_] for p_, r_ in zip(B[1:], B[2:])], HO, 0.0, nur_=1)
    tr = Z([(-1.55, -2.0), (1.55, -2.0), (2.88, -0.27), (2.88, 0.27), (1.55, 2.0), (-1.55, 2.0), (-2.88, 0.27), (-2.88, -0.27)])
    kr = lambda r: Z([(-1.1 - r, -0.36 - r), (1.1 + r, -0.36 - r), (1.36 + r, -0.1 - r / 2), (1.36 + r, 0.1 + r / 2), (1.1 + r, 0.36 + r), (-1.1 - r, 0.36 + r), (-1.36 - r, 0.1 + r / 2), (-1.36 - r, -0.1 - r / 2)])  # noqa: E731
    h.dazu("rahmendach", tr, kr(0.0), yt, yt + 1.5, DA, HO)
    h.dazu("aufbau", kr(-0.03), yt + 1.45, yt + 1.62, HO, "Holzdunkel")
    h.dazu("rahmendach", kr(0.14), kr(-0.3), yt + 1.6, yt + 1.82, DA, "Glatt#8f8f80", dick=0.09)
    h.dazu("aufbau", kr(-0.3), yt + 1.75, yt + 1.822, DA, DA, fern=False)
    return dict(kranz=False, dach=DA)


@V.haus("sb4", "HYrY", S6)
def sb4(h):
    """Sebastian-Bach-Straße 4, Vorderhaus. Foto Sebastian-Bach-Straße 4 08-2012.jpg. Fast weißes Haus mit Ziegeldach, Stichbogenfenster mit weißen Fensterfaschen, in der Mitte ein breites Zwerchhaus mit geradem Abschluss,
    davor eine tannengrüne Holzveranda mit Bögen und Balkon darüber. ANNAHME: Fenster des Erdgeschosses hinter der Hecke, Nordost- und Hofseite"""
    P, ST, DA, H = "Putz#d6d2c6", "Stein#d9d7d0", "Dach#a2573f", "Glatt#2c5a4e"
    k = h.kanten
    k[8:13] = [k[8], (k[8][1], k[12][0]), k[12]]
    h.teile.pop(2)
    A = stil(P, [(0.95, 0.9, 1.6), (4.25, 0.95, 1.65)], sockel=0.55, stein=ST, rahmen="Fensterweiss", b=0.95, form="segment")
    G = [(0.0, 0.0), (0.0, 1.55), (4.62, 3.14), (h.lang(7), 0.0)]             # links reicht das Dach der Karte nur bis 9,4 m herab
    h.rundum(A, {7: [e(2.6), nur(0, 6.3)], 8: [e(1.85)], 9: dict(oben=7.89, achsen=[e(1.45), e(3.45)]), 10: [e(1.95)], 11: [e(2.6), e(6.4)], 0: [], 1: [], 2: [], 3: [], 5: [e(1.55)], 6: [e(2.0)]})
    h.dazu("giebelwand", 7, G, P, [(2.6, 0.9, -0.05, 1.35, "segment"), (6.3, 0.7, -0.05, 1.05, "segment")], y=7.89, kante=0.0, dicke=0.05)
    F = (k[8][0], k[10][1])
    a, L = h.lang(8), h.lang(9)
    h.dazu("zwerchhaus", F, a, a + L, 7.6, 10.35, [(a + 1.45, 0.9, 8.15, 9.75, "segment"), (a + 3.45, 0.9, 8.15, 9.75, "segment")], "walm", 0.75, 4.2, P, DA, t=-0.06, stein=ST)
    h.dazu("gesims", 7.55, 0.2, 0.1, [h._pkt(F, a - 0.02, -0.06), h._pkt(F, a + L + 0.02, -0.06)], ST)
    h.dazu("laube", 9, -0.1, L + 0.25, 0.35, 2.05, 2.95, 4, None, H, dach=None, pfosten=0.17, buege=0.62, kragen=False, unterbau="Sockelstein")
    h.dazu("laube", 9, -0.1, L + 0.25, 3.52, 2.1, 1.0, 4, "docken", H, dach=None, pfosten=0.13, buege=0.0, kragen=False, platte=0.24)
    h.dazu("kamin", h.bei(7, 4.4, 6.5), 10.4, 12.0, f=7)
    return dict(dach=DA, tuer=[(h.f(9), 2.4, -2.1)])


@V.haus("sb4n", "BX6A", S6)
def sb4n(h):
    """Sebastian-Bach-Straße 4, kleines Giebelhaus im Vorgarten. Foto Sebastian-Bach-Straße 4 08-2012.jpg (links). Weißer Giebel zur Straße mit zwei sandsteingefassten Fenstern unter flachem Ziegelüberstand.
    ANNAHME: Erdgeschoss (auf dem Foto hinter Hecke und Sonnenschirm) und Längsseiten"""
    P, ST, DA = "Putz#d9d7cf", "Stein#cdbf9c", "Dach#a2573f"
    klein(h, P, ST, DA, "Fensterweiss", (1.85, 4.05), 3.75, 1.3, 0.75)
    return dict(dach=DA, tuer=[(h.f(3), 4.5, 0.0)])


@V.haus("sb6", "HkxW", S6)
def sb6(h):
    """Sebastian-Bach-Straße 6. Foto Sebastian-Bach-Straße 6 08-2012.jpg. Niedriges ziegelrotes Haus, Giebel zur Straße mit weißem Ortgang und zwei breit sandsteingefassten Fenstern mit braunen Rahmen, gemauerter Schornstein.
    Dachaufbauten nach dem Luftbild (zwei Schleppgauben nach Südwesten, eine nach Nordosten). ANNAHME: Erdgeschoss, Längsseiten"""
    P, ST, DA = "Putz#b8442f", "Stein#d6cfba", "Dach#a85c42"
    klein(h, P, ST, DA, "Holzbraun", (2.0, 3.75), 3.95, 1.2, 0.8, "Glatt#d3d0c8")
    for x in (4.3, 9.0):
        h.dazu("dachgaube", 1, h.lang(1) - x, 4.75, b=1.3, h=0.85, t=0.9, giebel=False, stein="Holzbraun", rahmen="Holzbraun", tief=1.8)
    h.dazu("dachgaube", 3, 5.4, 4.75, b=1.5, h=0.85, t=0.9, giebel=False, stein="Holzbraun", rahmen="Holzbraun", tief=1.8)
    h.dazu("kamin", h.bei(3, 2.6, 1.75), 5.2, 7.75, 0.85, 0.7, f=3)
    return dict(dach=DA, tuer=[(h.f(3), 6.6, 0.0)])


def klein(h, P, ST, DA, rahmen, xs, sohle, fh, b, ort="Glatt#c9c6bd"):
    """Niedriges Giebelhaus: Straßengiebel ist Kante 2 mit zwei Fenstern im Dachraum"""
    T, L = h.hoehe(*h.f(2)), h.lang(2)
    A = stil(P, [(0.8, 0.85, 1.35)], sockel=0.45, stein=ST, rahmen=rahmen, b=0.9)
    u = sohle - 0.35
    first = max(max(w["roof"][1::3]) + w["ref"] for w in h.teile) - h.ref
    G = [(0.0, 0.0), (0.0, T - u), (L / 2, first - u + 0.04), (L, T - u), (L, 0.0)]
    n = lambda f: [e(h.lang(f) * (i + 0.5) / 3) for i in range(3)]  # noqa: E731
    h.rundum(A, {2: dict(oben=u, achsen=[e(x) for x in (L * 0.27, L * 0.73)]), 0: [], 1: n(1), 3: n(3)})
    h.dazu("giebelwand", 2, G, P, [(x, b, 0.35, 0.35 + fh) for x in xs], y=u, kante=0.02, dicke=0.3, stein=ST, abdeckung=DA)
    h.dazu("ortgang", 2, [(0.0, 0.0), (L / 2, first - T + 0.06), (L, 0.0)], 0.22, T, DA, ort, dick=0.1, brett=0.2, seite=0.35, tief=0.1)
    h.dazu("ueberstand", 0.3, 0.8, "Holzdunkel", ab=2.0)
    h.a["kranz"] = False


@V.haus("sb8", "HzGT", S6)
def sb8(h):
    """Sebastian-Bach-Straße 8. Foto Sebastian-Bach-Straße 6 08-2012.jpg (links im Bild), dazu das Luftbild. Neubau mit weißen Wänden, das oberste Geschoss rotbraun mit kleinen quadratischen Fenstern in Zweiergruppen,
    flaches dunkelbraunes Satteldach mit weitem Überstand. ANNAHME: untere Geschosse, Straßen- und Südwestseite"""
    P, B, DA = "Putz#d3d5d8", "Glatt#46312d", "Schiefer#5a5350"
    A = stil(P, [(0.6, 0.95, 1.45), (3.5, 0.95, 1.45), (6.95, 1.1, 0.75)], sockel=0.35, stein=P, rahmen="Fensterweiss", b=1.1, gewaende=None)
    paar_ = lambda m: [e(m - 0.62, b=0.8), e(m + 0.62, b=0.8)]  # noqa: E731
    h.rundum(A, {1: [w for m in (2.4, 7.2, 11.9) for w in paar_(m)], 3: [w for m in (2.4, 7.2, 11.9) for w in paar_(m)], 2: [e(1.7), e(4.1), e(6.5), e(8.9)], 0: [e(2.0), e(5.3), e(8.5)]})
    for f in range(4):
        L = h.lang(f)
        m = [w for q in (2.4, 7.2, 11.9) for w in (q - 0.62, q + 0.62)] if f % 2 else [1.7, 4.1, 6.5, 8.9] if f == 2 else [2.0, 5.3, 8.5]
        r = 0.4 if f % 2 else 0.55
        xs = [0.0] + [w for x in m for w in (x - r - 0.04, x + r + 0.04)] + [L]
        y0, y1 = 8.02, 8.84
        h.dazu("steinfeld", f, [(-0.03, L + 0.03, 7.0, y0), (-0.03, L + 0.03, y1, 9.42 if f % 2 else 9.53)] + [(a, b, y0, y1) for a, b in zip(xs[::2], xs[1::2])], B, 0.03)
        h.dazu("fernwand", [h._pkt(f, 0.0, -0.03), h._pkt(f, L, -0.03)], 7.0, 9.42, B)
    for f in (0, 2):
        G = dreieck(0.0, h.lang(f), 1.9)
        h.dazu("giebelwand", f, G, B, y=9.4, kante=0.0, dicke=0.1, abdeckung=B)
        h.dazu("ortgang", f, G, 1.0, 9.42, DA, "Holzdunkel", dick=0.16, brett=0.22, seite=1.0)
    h.dazu("ueberstand", 0.95, 0.36, "Holzdunkel")
    return dict(dach=DA, kranz=False, tuer=[(h.f(1), 9.5, 0.0)])


@V.haus("rb12", "BMcE", S4)
def rb12(h):
    """Reinhold-Becker-Straße 12. Foto Reinhold-Becker-Straße 12 08-2012.jpg. Blassrosa Putzbau mit Schieferdach im Schweizer Stil: tannengrüne Windbretter mit durchbrochenem Brettfeld in der Giebelspitze, flacher Quergiebel
    zur Straße, grüne Fenster in Sandsteinrahmen. ANNAHME: rechter Teil der Straßenfront hinter Bäumen, Hof- und Nordostseite"""
    P, ST, H, D = "Putz#cdbcb0", "Stein#bcb39f", "Glatt#2d554b", "Schiefer#6b6f74"
    T, F = 7.16, 9.33
    A = stil(P, [(0.85, 0.75, 1.95), (4.35, 0.85, 1.55)], sockel=0.55, sockelstoff="Putz#b7a69b", stein=ST, rahmen="Fenstertuerkis", b=1.0)
    s_ = [e(3.0, b=0.8), e(4.97, b=0.55), e(6.9, b=0.8)]
    h.rundum(A, {6: [e(1.5), e(3.85), e(6.6), e(8.35), e(10.1), e(13.2)], 5: s_, 7: s_, 1: [], 3: []})
    for f in (5, 7):
        L = h.lang(f)
        G = dreieck(0.0, L, F - T)
        h.dazu("giebelwand", f, G, P, y=T - 0.02, kante=0.0, dicke=0.1, abdeckung=D)
        h.dazu("ortgang", f, G, 0.75, T, D, H, brett=0.3, seite=0.7)
        h.dazu("flaechig", f, [[(L / 2 - 2.2, F - 0.98), (L / 2 + 2.2, F - 0.98), (L / 2, F)]], H, -0.6)
        h.dazu("flaechig", f, [[(L / 2 + a, F - 0.92), (L / 2 + a + 0.16, F - 0.72), (L / 2 + a, F - 0.52), (L / 2 + a - 0.16, F - 0.72)] for a in (-0.75, -0.38, 0.0, 0.38, 0.75)], P, -0.63, nur_=1)
        h.dazu("kasten", f, L / 2 - 0.06, L / 2 + 0.06, -0.72, -0.6, T + 1.15, F, H, fern=False)
    x0, x1 = 5.2, 11.6
    m, hh = (x0 + x1) / 2, 1.5
    G = [(x0, 0.0), (m, hh), (x1, 0.0)]
    h.dazu("giebelwand", 6, G, P, y=T - 0.02, kante=0.0, dicke=0.1, ersetzt=False, abdeckung=D)
    h.dazu("zwerchdach", 6, [(x0 - 0.6, -0.28), (m, hh), (x1 + 0.6, -0.28)], 4.2, T + 0.02, D, 0.0, brett=False)
    h.dazu("ortgang", 6, G, 0.75, T + 0.04, D, H, brett=0.28, seite=0.65)
    h.dazu("flaechig", 6, [[(m - 1.9, T + hh - 0.9), (m + 1.9, T + hh - 0.9), (m, T + hh)]], H, -0.6)
    h.dazu("flaechig", 6, [[(m + a, T + hh - 0.86), (m + a + 0.15, T + hh - 0.67), (m + a, T + hh - 0.48), (m + a - 0.15, T + hh - 0.67)] for a in (-0.7, -0.35, 0.0, 0.35, 0.7)], P, -0.63, nur_=1)
    h.dazu("kasten", 6, m - 0.06, m + 0.06, -0.72, -0.6, T + hh - 1.05, T + hh, H, fern=False)
    h.dazu("knauf", h.bei(6, m, -0.6), T + hh + 0.1, 1.1, "Glatt#4c5559")
    h.dazu("ueberstand", 0.6, 0.43, H)
    h.dazu("kamin", h.bei(6, 4.2, 4.4), 8.8, 10.4, f=6)
    return dict(dach=D, kranz=False, tuer=[(h.f(5), 5.0, 0.0)])


@V.haus("rb1", "Ds1v", S6)
def rb1(h):
    """Reinhold-Becker-Straße 1. Foto Reinhold-Becker-Straße 1 08-2012.jpg. Weiße Villa unter hohem Ziegelwalm, vorspringender Eckbau, in der Nische daneben ein runder Erker mit dunkler Blechhaube, tiefere Südwestseite mit grünen Läden
    und langer Schleppgaube, heller Schornstein auf dem First. ANNAHME: Garten- und Nordostseite, Erdgeschoss hinter der Mauer"""
    P, ST, DA, L_ = "Putz#d8d8d3", "Stein#b5a88e", "Dach#b2633f", "Glatt#8fb0a2"
    A = stil(P, [(1.0, 1.35, 1.3), (5.0, 1.55, 1.85)], sockel=0.8, stein=ST, rahmen="Fensterweiss", b=0.95)
    k, T, N = h.kanten, 10.55, 1.136                                          # eigenes Dach: Hauptwalm, Walm des Eckbaus in derselben Ebene, Schleppe im Südwesten, Anbau im Nordosten
    abheben(h, 0, 1, 2)
    abheben(h, 3, 4, y=T)
    R = ring(h, 3, 6, 11, 12)
    h.dazu("walmdach", R, T, min(math.dist(R[0], R[1]), math.dist(R[1], R[2])) / 2 * N, 0.45, DA, P)
    h.dazu("walmdach", block(h, 5, 0.0, h.lang(5), 7.5), T, h.lang(5) / 2 * N, 0.45, DA, P)
    v_ = (schnitt(k[7], k[6]), schnitt(k[9], k[10]))
    h.dazu("pult", v_, 0.0, math.dist(*v_), h.lang(7), 9.11, T + 0.05, 0.45, DA, P)
    n_ = (schnitt(k[13], k[2]), k[2][1])
    h.dazu("walmdach", block(h, n_, 0.0, math.dist(*n_), 5.4), 9.84, 2.9, 0.4, DA, P)
    b_ = h.zug(14, 1)
    h.dazu("zeltdach", b_, tuple((np.asarray(b_[0]) + np.asarray(b_[-1])) / 2), 7.25, 1.3, DA, P, zu=False)
    stueck(h, 3, 2.75)                                                        # vorn liegt das Dach des Anbaus auf der Wand, ab hier zählen die Kanten eins weiter
    h.rundum(A, {3: dict(oben=9.84, achsen=[e(1.4)]), 4: [e(0.95, b=0.7), e(2.1, b=0.7), fenster(4.65, None)], 5: [], 6: [e(2.3)], 7: [e(1.75), e(3.05)], 8: [], 9: [nur(1, 1.0), e(2.7), e(4.6), e(6.5), e(8.4)], 10: [], 11: [e(1.4)], 12: [e(1.8), e(4.3), e(6.8), e(9.3)], 13: [e(2.0)], 14: []})
    h.dazu("steinfeld", 9, [(x - 0.42, x, 6.6, 8.35) for x in (2.7, 4.6, 6.5, 8.4)], L_, 0.03, fern=False)
    h.dazu("gesims", 5.0, 0.16, 0.06, h.zug(8, 10), P)
    o = h.bei(4, 4.7, 0.15)
    h.dazu("turm", o, 1.65, 4.35, seiten=16, reihen=[(2.3, 1.45, 0.52)], stoff=P, stein=P, b=0.52, wo=(327, 282, 12), helm=[(1.12, 0.0), (1.08, 0.3), (0.92, 0.68), (0.62, 0.98), (0.28, 1.12), (0.02, 1.17)], helmstoff="Schiefer#3a4045", spitze=0.0)
    h.dazu("zwerchhaus", 9, 2.9, 6.3, 10.0, 11.15, [(x, 0.5, 10.25, 10.95) for x in (3.4, 4.0, 4.6, 5.2, 5.8)], "pult", 0.85, 4.2, P, DA, t=0.9, stein="Fensterweiss", gw=0.05)
    c = h._pkt(7, 6.4, 5.0)
    h.dazu("kamin", c, 14.6, 18.2, 0.95, 0.75, "Putz#d3cdbd", f=7, kopf="Putz#d3cdbd")
    return dict(dach=DA, kranz=False, tuer=[(h.f(10), 1.0, 0.0)])


@V.haus("ta11", "IyhQ", S4)
def ta11(h):
    """Tauscherstraße 11. Fotos Tauscherstraße 11 08-2012.jpg. Dreigeschossiges gelbes Miethaus mit Ziegelwalmdach, dunkles Gurtgesims unter dem zweiten Obergeschoss, helle Spitzbogenfelder über den Fenstern des ersten,
    Risalit mit weißem Gebälk und flachem Mittelgiebel. ANNAHME: Nordost- und Hofseite"""
    P, ST, W, DA = "Putz#d6c088", "Stein#8f8a78", "Stein#d8d6ce", "Dach#9c5240"
    T = 10.57
    A = stil(P, [(0.75, 0.9, 1.75), (4.05, 0.9, 1.75), (7.35, 0.8, 1.6)], sockel=0.5, stein=P, rahmen="Fensterweiss", b=1.0)
    s_ = [e(1.5), e(3.7, b=0.6), e(5.3, b=0.6), e(7.6), e(9.9, b=0.6), e(11.5, b=0.6), e(13.6), e(15.7)]
    h.rundum(A, {2: [e(1.85)], 3: [], 4: [e(2.2, b=1.75), e(5.85, b=1.75)], 5: [], 6: [e(1.85)], 1: [e(17.13 - x, b=0.6 if x in (3.7, 5.3, 9.9, 11.5) else 1.0) for x in (1.5, 3.7, 5.3, 7.6, 9.9, 11.5, 13.6, 15.7)], 7: s_, 0: [e(2.2), e(5.6), e(9.8), e(13.2)]})
    h.dazu("gesims", 7.2, 0.2, 0.09, None, "Glatt#6f6a5c")
    bo = lambda x, b: [(x - b / 2, 0.0), (x - b * 0.42, 0.4), (x, 0.95), (x + b * 0.42, 0.4), (x + b / 2, 0.0)]  # noqa: E731
    for f, X in ((2, (1.85,)), (4, (1.75, 2.65, 5.4, 6.3)), (6, (1.85,)), (1, (15.63, 9.53, 3.53, 1.43)), (7, (1.5, 7.6, 13.6, 15.7))):
        h.dazu("flaechig", f, [[(a, 6.83 + b * 0.36 / 0.36 * 0.36) for a, b in bo(x, 0.86 if f == 4 else 1.0)] for x in X], W, -0.03, nur_=1)
        h.dazu("steinfeld", f, [(x - 0.6, x + 0.6, y - 0.12, y + 0.01) for x in X for y in (1.65, 4.95)] if f != 4 else [(x - 1.0, x + 1.0, y - 0.12, y + 0.01) for x in (2.2, 5.85) for y in (1.65, 4.95, 8.15)], ST, 0.08, fern=False)
    for x in (2.2, 5.85):
        h.dazu("steinfeld", 4, [(x - 0.07, x + 0.07, y, y + 1.75) for y in (1.65, 4.95)] + [(x - 0.07, x + 0.07, 8.15, 9.75)], "Fensterweiss", 0.0, fern=False)
    L = h.lang(4)
    p = [h._pkt(4, *w) for w in ((-0.02, -0.02), (L + 0.02, -0.02), (L + 0.02, 1.6), (-0.02, 1.6))]
    h.dazu("aufbau", p, T - 0.05, T + 1.0, W, "Dachbahn")
    h.dazu("gesims", T - 0.45, 0.42, 0.28, [p[3], p[0], p[1], p[2]], W)
    h.dazu("gesims", T + 0.72, 0.28, 0.22, [p[3], p[0], p[1], p[2]], W)
    h.dazu("giebelwand", 4, [(L / 2 - 1.7, 0.0), (L / 2 - 1.5, 0.35), (L / 2, 0.95), (L / 2 + 1.5, 0.35), (L / 2 + 1.7, 0.0)], W, y=T + 1.0, t=0.1, kante=0.1, ersetzt=False, stein=W)
    for f, X in ((1, (4.0, 8.6, 12.8)), (7, (4.0, 8.2, 12.4))):
        for x in X:
            h.dazu("dachgaube", f, x, T + 0.95, b=1.0, h=1.0, t=1.3, giebel=True, stein=DA, rahmen="Fensterweiss", tief=2.2)
    h.dazu("kamin", h.bei(4, 4.0, 6.8), 14.8, 17.9, f=4)
    return dict(dach=DA, kranz_ohne=(3, 4, 5), tuer=[(h.f(1), 8.6, 0.0)])


@V.haus("s11", ("D46p", "DVFG", "Fh0M"), S4)
def s11(h):
    """Schaufußstraße 11, 11b, 11c. Foto Schaufußstraße 11-11c 08-2012.jpg. Weißes Reihenhaus aus drei Teilen unter gemeinsamem Ziegelwalm, braune Klappläden, breite Giebelgaube über der Mitte, zwei Dreiecksgauben,
    offener Vorbau mit Pfeilern und Ziegeldach. ANNAHME: Garten- und Schmalseiten"""
    P, ST, DA, BR, T = "Putz#d8d8d2", "Stein#d6cfb4", "Dach#a8523c", "Glatt#5a4640", 6.85
    abheben(h, 1, 3, y=4.0)
    abheben(h, 2, y=6.5)
    abheben(h, 0, 4, 5, y=T)
    k = h.kanten
    for a, b in (((5792.0, 1230.4), k[11][1]), ((5794.1, 1227.5), k[15][0])):      # mittlerer Anbau im Garten: niedrig, eigener Körper
        q = h.teile[5]["rings"][0]
        n = min(range(len(q)), key=lambda j: math.dist(q[j][:2], a))
        q[n] = [float(b[0]), float(b[1])] + list(q[n][2:])
    anbau = [k[12][0], k[12][1], k[13][1], k[14][1]]
    hinten = (k[11][0], k[15][1])
    R = [schnitt(*w) for w in ((hinten, k[2]), (k[2], k[3]), (k[3], k[4]), (k[4], hinten))]
    k[12:15] = [(k[11][1], k[15][0])]
    stueck(h, 8, 3.8)                                                         # dahinter nur noch der niedrige Gartenanbau
    A = stil(P, [(0.5, 0.9, 1.55), (3.9, 1.0, 1.5)], sockel=0.45, stein=ST, rahmen="Fensterdunkel", b=1.2, gewaende=None)
    X = (2.95, 6.8, 9.6, 13.4)
    h.rundum(A, {3: [e(2.95), e(6.8), nur(1, 9.6), e(13.4)], 0: [e(2.7)], 1: [], 2: [e(2.3)], 4: [e(2.1)], 5: [], 6: [e(1.05, b=0.8)], 7: [], 8: [e(1.9)], 9: dict(oben=4.0, achsen=[]), 10: [e(1.8, b=2.0)], 11: [], 12: [nur(1, 0.92, b=0.9)], 13: [nur(1, h.lang(13) / 2)], 14: [e(1.9)], 15: [], 16: [e(1.66, b=2.0)], 17: [], 18: []})
    laeden(h, 3, X[:2] + X[3:], 1.4, 2.95, 0.95, BR, 0.55)
    laeden(h, 3, X, 4.9, 6.4, 0.95, BR, 0.55)
    h.dazu("gesims", 4.62, 0.16, 0.05, h.zug(2, 4), ST)
    for x in (X[0], X[3]):
        h.dazu("flaechig", 3, [[(x - 0.85, 3.5), (x - 0.42, 3.62), (x, 4.12), (x, 4.28), (x - 0.5, 3.76), (x - 0.95, 3.62)], [(x + 0.85, 3.5), (x + 0.42, 3.62), (x, 4.12), (x, 4.28), (x + 0.5, 3.76), (x + 0.95, 3.62)]], ST, -0.05, nur_=1)
        h.dazu("giebelwand", 3, dreieck(x - 0.85, x + 0.85, 0.95), "Glatt#84908b", y=8.15, t=1.25, kante=0.08, ersetzt=False, stein="Fensterweiss")
        h.dazu("zwerchdach", (h._pkt(3, 0.0, 1.25), h._pkt(3, 16.3, 1.25)), dreieck(x - 0.95, x + 0.95, 1.05), 1.3, 8.1, DA, 0.08, brett=False)
    for y0, y1, x0, x1 in ((0.95, 3.1, 8.75, 9.95),):
        h.dazu("steinfeld", 3, [(x0, x1, y0 - 0.2, y1)], ST, 0.03)
        h.dazu("steinfeld", 3, [(x0 + 0.14, x1 - 0.14, y0 - 0.2, y1 - 0.14)], "Glatt#a8743a", 0.05)
        h.dazu("steinfeld", 3, [(x0 + 0.34, x1 - 0.34, y0 + 0.75, y1 - 0.35)], "Glatt#3a3f42", 0.06, fern=False)
    # Vorbau
    v = lambda x, t: h._pkt(3, x, t)  # noqa: E731
    h.dazu("kasten", 3, 5.4, 11.3, -1.75, 0.0, -0.6, 0.7, "Sockel#a99c8c")
    for x in (5.6, 8.35, 11.1):
        h.dazu("kasten", 3, x - 0.17, x + 0.17, -1.72, -1.4, 0.7, 3.25, P)
    h.dazu("kasten", 3, 5.4, 11.3, -1.76, -1.36, 3.0, 3.3, P)
    h.dazu("walmdach", [v(5.4, -1.75), v(11.3, -1.75), v(11.3, 1.2), v(5.4, 1.2)], 3.32, 0.75, 0.3, DA)
    h.dazu("treppe", (v(0.0, -1.75), v(16.3, -1.75)), 9.35, 1.2, 0.7, 4)
    h.dazu("walmdach", R, T, 5.0, 0.45, DA, P)
    h.dazu("walmdach", block(h, 0, 0.0, h.lang(0), 4.4), 6.5, 2.0, 0.3, DA, P)
    h.dazu("walmdach", [h.kanten[6][0], h.kanten[6][1], h._pkt(6, h.lang(6), 3.6), h._pkt(6, 0.0, 3.6)], T, 1.0, 0.3, DA, P)
    h.dazu("aufbau", anbau, -0.6, 4.0, P)
    for f in ((10, 11), (16, 17)):
        a, b, c = h.kanten[f[0]][0], h.kanten[f[0]][1], h.kanten[f[1]][1]
        h.dazu("aufbau", [a, b, c, tuple(np.asarray(a) + np.asarray(c) - np.asarray(b))], 3.7, 4.02, P)
    # Giebelgaube über der Mitte
    m, t = 8.2, 1.0
    f = (v(0.0, t), v(16.3, t))
    h.dazu("aufbau", block(h, f, m - 2.4, m + 2.4, 3.0), 7.4, 9.15, P, DA)
    h.dazu("steinfeld", f, [(m - 2.4, m - 2.25, 7.75, 9.15), (m + 2.25, m + 2.4, 7.75, 9.15), (m - 2.4, m + 2.4, 7.7, 7.85), (m - 1.55, m - 1.4, 7.8, 9.15), (m + 1.4, m + 1.55, 7.8, 9.15), (m - 0.18, m + 0.18, 7.8, 9.15), (m - 1.55, m + 1.55, 8.98, 9.15)], BR, 0.04)
    for x in (m - 0.8, m + 0.8):
        h.dazu("steinfeld", f, [(x - 0.6, x + 0.6, 8.0, 8.95)], "Fensterweiss", 0.03, fern=False)
        h.dazu("steinfeld", f, [(x - 0.52, x - 0.04, 8.08, 8.87), (x + 0.04, x + 0.52, 8.08, 8.87)], "Glatt#50575c", 0.04)
    h.dazu("traufe_an", [v(m - 2.4, t + 1.2), v(m - 2.4, t), v(m + 2.4, t), v(m + 2.4, t + 1.2)], 9.15, False, 0.2, 0.18, P)
    h.dazu("giebelwand", f, dreieck(m - 1.65, m + 1.65, 1.95), P, y=9.12, kante=0.05, ersetzt=False, stein=P)
    h.dazu("zwerchdach", f, dreieck(m - 1.85, m + 1.85, 2.15), 3.4, 9.02, DA, 0.25, "Holzdunkel")
    h.dazu("kamin", h._pkt(3, 4.6, 5.2), 10.8, 12.4, f=3)
    return dict(dach=DA, kranz=False, tuer=[(h.f(3), 9.35, -3.0)])


@V.haus("d3", "ClKK", S4)
def d3(h):
    """Draesekestraße 3. Foto Draesekestraße 3 Dresden 2021-02-14 1.jpg, Draesekestraße 3 Dresden 2021-02-14 2.jpg, Draesekestraße 3 Dresden 2021-02-14 4.jpg. Orangefarbene Villa, zweigeschossiger Block mit flachem Walm,
    runder Eckturm mit Schieferkegel und ovalem Fenster, Haustür unter Dreiecksgiebel zwischen Turm und Block, daneben niedriger Flügel mit gerundeter Front, Drillingsfenster und Blumenkasten. Der Schriftzug im Fries ist weggelassen.
    ANNAHME: Rückseite, Höhen aus dem Bild geschätzt (das LoD2 zeigt nur ein schiefes Satteldach)"""
    P, ST, D, T, TF = "Putz#d08a35", "Stein#cdc3ae", "Dach#9c5d4b", 8.8, 5.0
    abheben(h, 0, 1, 2, y=T)
    k = h.kanten
    u = lambda x, t: h._pkt(5, x, t)  # noqa: E731
    A = stil(P, [(1.05, 0.95, 1.75, dict(dach="gerade")), (4.55, 0.85, 1.65)], sockel=0.8, stein=ST, b=1.0, baender=[(4.4, 0.24, 0.12), (7.75, 0.16, 0.06)])
    F = dict(oben=TF, baender=[])
    drei = [dict(e(x, b=0.62), je={0: {"dach": None}}) for x in (0.45, 1.27, 2.09)]
    auf = lambda *w: dict(F, achsen=list(w))  # noqa: E731
    h.rundum(A, {5: [e(1.45), e(4.6)], 4: [nur(1, 1.5, n=2, b=0.95)], 3: [fenster(0.82, dict(art="tuer", b=1.0, br=0.0, ab=0.5, bis=3.1, dach="dreieck", tuer="Holzbraun"), None)], 6: auf(), 7: auf(*drei), 8: auf(e(1.15, b=0.9)), 9: auf(),
                 10: auf(e(2.2), e(6.2)), 11: auf(e(2.4)), 12: [], 13: [e(1.6), e(4.6)], 14: [], 15: "weg", 16: "weg", 17: "weg", 0: "weg", 1: "weg", 2: []})
    # Oberwände des Blocks über Flügel und neben dem Turm
    h.dazu("aufbau", [u(6.17, 0.0), u(6.17, 11.9), u(0.0, 11.9), u(0.0, 0.0)], TF - 0.6, T, P, innen=2)
    h.dazu("aufbau", [u(0.0, 11.9), u(0.0, 3.0), u(3.0, 3.0), u(3.0, 11.9)], TF - 0.6, T, P, innen=2)
    h.dazu("traufe_an", [u(0.0, 11.9), u(0.0, 0.0), u(6.17, 0.0), u(6.17, 11.9), u(0.0, 11.9)][::-1], T, True, 0.4)
    h.dazu("walmdach", [u(0.0, 0.0), u(6.17, 0.0), u(6.17, 11.9), u(0.0, 11.9)], T + 0.1, 1.9, 0.45, D)
    # Flügel
    h.dazu("zelt", [k[6][0], k[7][0], k[7][1], k[8][1], u(9.0, 4.0), u(6.1, 4.0)], TF, 1.35, D, 0.3, u(8.2, 3.6))
    h.dazu("walmdach", [u(2.4, 1.2), u(10.75, 1.2), u(10.75, 10.75), u(2.4, 10.75)], TF, 2.3, 0.45, D, "Holzdunkel")
    h.dazu("kasten", 7, 0.1, 2.45, -0.28, 0.0, 1.78, 1.98, "Fensterweiss", fern=False)
    # Schmucktafeln zwischen den Fenstern der Front
    for y in (2.1, 5.45):
        h.dazu("steinfeld", 5, [(2.62, 3.42, y, y + 1.6)], ST, 0.03)
        h.dazu("steinfeld", 5, [(2.72, 3.32, y + 0.1, y + 1.5)], P, 0.04)
        h.dazu("steinfeld", 5, [(2.98, 3.06, y + 0.2, y + 1.4), (2.84, 3.2, y + 1.05, y + 1.13), (2.84, 3.2, y + 0.6, y + 0.68), (2.88, 3.16, y + 0.3, y + 0.36), (2.8, 3.24, y + 1.6, y + 1.72)], ST, 0.05, fern=False)
    c = (5661.45, 533.75)
    h.dazu("turm", c, 2.3, T - 0.35, seiten=16, nach=318, reihen=[(5.4, 0.8, 0.6, "auge")], wo=(3,), stoff=P, stein=ST, baender=[(7.45, 0.18, 0.06), (T - 0.55, 0.22, 0.16)],
           helm=[(1.12, 0.0), (0.64, 0.42), (0.60, 0.5), (0.02, 4.7)], helmstoff="Schiefer", spitze=0.7)
    h.dazu("decke", [k[2][0], k[3][0], k[4][0], u(0.4, 6.5), c], T - 0.03, "Schiefer")      # über der Haustür
    h.dazu("kamin", u(4.4, 8.2), 9.4, 12.0, f=5)
    return dict(dach=D, kranz=False, tuer=[(h.f(3), 0.82, 0.0)])


@V.haus("hke1", "HKE1", S6)
def hke1(h):
    """Haus zwischen Reinhold-Becker-Straße 1 und 5. Kein Foto, Umriss, Höhen und Vorbau nach dem LoD2, weiße Wände und rotes Dach nach dem Luftbild. ANNAHME: Fenster, Haustür im Vorbau; ohne jeden Schmuck"""
    P, D, T = "Putz#d6d4cc", "Dach#a65846", 7.7
    abheben(h, 1, 2, y=T, decke="Dachbahn")
    abheben(h, 0, y=3.1)
    k = h.kanten
    A = stil(P, [(0.75, 0.9, 1.5), (3.75, 0.9, 1.5)], sockel=0.6, stein="Putz#c9c6bc", b=1.05, gewaende=None)
    v = dict(oben=3.1)
    h.rundum(A, {0: [e(1.8)], 4: [e(1.9)], 1: dict(v, achsen=[e(1.05, b=0.6)]), 3: dict(v, achsen=[e(1.05, b=0.6)]), 2: dict(v, achsen=[fenster(2.25, dict(art="tuer", b=1.05, br=0.0, ab=0.5, bis=2.75, tuer="Holzbraun"))]),
                 5: [e(2.2), e(6.6)], 6: [e(1.8)], 7: [], 8: [e(1.5, b=1.3), e(3.6, b=1.3)], 9: [], 10: [e(1.6)], 11: [e(2.2), e(6.6)]})
    W, L = (k[0][1], k[4][0]), h.lang(8)
    w = math.dist(*W)
    h.ohne.append(W)                                                          # die Innenwand des LoD2 läge genau dahinter
    h.dazu("giebelwand", W, [(0.0, 0.0), (0.0, T - 2.94), (w, T - 2.94), (w, 0.0)], P, [(1.05, 1.05, 1.9, 3.15), (w - 1.05, 1.05, 1.9, 3.15)], y=3.0, kante=0.0, ersetzt=False)
    h.dazu("walmdach", ring(h, 0, 5, 6, 11), T, 3.5, 0.45, D)
    h.dazu("giebelwand", 8, dreieck(0.0, L, 2.7), P, [(L / 2, 0.9, 0.5, 1.5)], y=T, kante=0.0, ersetzt=False)
    h.dazu("zwerchdach", 8, [(-0.45, -0.45), (L / 2, 2.7), (L + 0.45, -0.45)], 6.0, T, D, 0.35, "Holzdunkel")
    h.dazu("walmdach", [k[1][0], k[1][1], k[2][1], k[3][1]][::-1], 3.1, 1.3, 0.3, D)
    return dict(dach=D, kranz=False, tuer=[(h.f(2), 2.25, 0.0)])


@V.haus("t18", "JOI9", S4)
def t18(h):
    """Tolkewitzer Straße 18. Foto Tolkewitzer Straße 18 08-2012.jpg. Zweigeschossiger heller Putzbau mit sieben Achsen, graue Steingewände, oben gerade Verdachungen und in der Mitte ein Blindfenster mit Dreiecksgiebel,
    unten Ladenfenster und zwei Türen, auf dem Ziegeldach drei breite Gauben mit rotem Biberschwanzbehang und je zwei Fenstern. Werbetafeln weggelassen. ANNAHME: Fenster der Rückseite und des Südostgiebels"""
    P, ST, D, B, T = "Putz#cdc8b8", "Stein#8f8a7c", "Dach#8f4f3f", "Dach#8a4337", 7.74
    A = stil(P, [(0.0, 1.0, 1.35), (3.3, 1.0, 1.5)], sockel=0.25, stein=ST, sockelstoff="Putz#a9a496", b=0.85)
    ob = dict(dach="gerade")
    tuer = lambda y: dict(art="tuer", b=0.95, br=0.0, bis=y, tuer="Fensterweiss")  # noqa: E731
    h.rundum(A, {3: [fenster(1.85, dict(b=1.35, br=0.35, fh=2.0), None), fenster(2.1, None, ob), fenster(3.7, tuer(2.45), ob), fenster(5.2, {}, ob), fenster(6.65, {}, None), fenster(8.23, {}, ob), fenster(9.85, tuer(2.45), ob), fenster(11.46, dict(b=1.2, br=0.35, fh=2.0), ob)],
                 0: [nur(0, 5.6, n=2, b=0.6)], 1: [e(1.6), e(4.4), e(6.8), e(9.2), e(12.0)], 2: [e(2.2), e(6.2)]})
    for f, l in ((0, [(3.6, 0.6, 0.2, 1.25), (5.4, 0.6, 0.2, 1.25)]), (2, [(3.2, 0.8, 0.25, 1.5), (5.3, 0.8, 0.25, 1.5)])):
        h.dazu("giebelwand", f, dreieck(0.0, h.lang(f), 2.95), P, l, y=T, kante=0.03, dicke=0.3, abdeckung=D)
    x = 6.65                                                                  # Blindfenster
    h.dazu("steinfeld", 3, [(x - 0.55, x - 0.42, 4.3, 5.9), (x + 0.42, x + 0.55, 4.3, 5.9), (x - 0.55, x + 0.55, 5.8, 5.93), (x - 0.66, x + 0.66, 4.18, 4.3)], ST, 0.06)
    h.dazu("flaechig", 3, [[(x - 0.72, 6.12), (x + 0.72, 6.12), (x + 0.72, 6.2), (x, 6.56), (x - 0.72, 6.2)]], ST, -0.09)
    h.dazu("flaechig", 3, [[(x - 0.42, 6.21), (x + 0.42, 6.21), (x, 6.42)]], P, -0.1)
    for x in (2.91, 6.74, 10.66):
        h.dazu("zwerchhaus", 3, x - 1.05, x + 1.05, T + 0.05, T + 1.75, [(x - 0.45, 0.68, T + 0.15, T + 1.5), (x + 0.45, 0.68, T + 0.15, T + 1.5)], "dreieck", 0.85, 3.2, B, D, ueber=0.22, t=0.25, stein=D, rahmen="Fensterweiss", gw=0.05)
    h.dazu("kamin", h.bei(3, 5.6, 4.6), 10.3, 11.2, f=3)
    return dict(dach=D, kranz=False, tuer=[(h.f(3), 3.7, 0.0), (h.f(3), 9.85, 0.0)])


Frei.namen["rb7"] = "08hg"


Villa.OEFFNEN = True                                                          # Fenster hinter Putzstücken öffnen, vor allem unter Balkonen und an Türmen

if __name__ == "__main__":
    Frei.lauf(V)
