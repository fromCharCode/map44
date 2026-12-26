"""Villen am Elbufer in Blasewitz -> godot/assets/models/blasewitz/ufer/<name>.glb

  haeuser.py <karte/tiles> [Name ...]

Baukörper und Dach: LoD2 des GeoSN. Ansichten: nach frei lizenzierten Fotos bei Wikimedia Commons (nur angesehen), je Haus genannt. Was das Foto nicht zeigt, ist ANNAHME und schlicht gehalten.
"""
import functools
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from villa import *  # noqa: E402,F401,F403

V = Sammlung("ufer")
Villa.OEFFNEN = True
REST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "restdach.json")      # flache Dachstücke über Winkeln des Grundrisses, die weder LoD2-Dach noch eigenes Dach deckt: {Haus: [Dreiecke]}
REST = json.load(open(REST)) if os.path.exists(REST) else {}


def haus_(name, gids, kachel, nimm=V.haus):
    def mit(fn):
        @functools.wraps(fn)
        def bau(h):
            a = fn(h)
            for r in REST.get(name, ()):
                h.dazu("dachstueck", r, "Dachbahn")
            return a
        return nimm(name, gids, kachel)(bau)
    return mit


V.haus = haus_


P92 = "Putz#cdbf9b"


def loch(x, b, ab, bis, form="gerade"):
    """Öffnung ohne Fenster, etwa die offene Seite einer Loggia"""
    return e(x, je={0: dict(art="loch", o=oeffnung(x, b, ab, bis, form), bau=lambda *_: None)})


@V.haus("kku92", "HGHh", "414_5656")
def kku92(h):
    """Käthe-Kollwitz-Ufer 92, Villa Morgenstern (1896/97). Foto Käthekollwitzufer92 dresden.JPG (2011) von Norden. ANNAHME: Süd- und Ostseite, Fenster der Westseite hinter dem Turm"""
    A = stil(P92, [(1.5, 0.7, 2.2), (5.6, 0.6, 2.1), (9.6, 0.6, 1.8)], sockel=1.45, rahmen="Fensterdunkel", sockelstoff=P92)
    L = h.lang(0)
    rund = dict(form="korb", gewaende=None)
    h.rundum(A, {
        0: dict(oben=5.45, achsen=[e(2.6, b=2.1, fh=2.1, form="korb", gewaende=None, teilung="drei"), e(7.4, je={0: dict(art="loggia", o=1, bb=2.7, ab=-0.7, bis=2.9, bogen="rund", platte=0)})]),
        1: dict(oben=5.45, achsen=[]), 2: [], 3: "weg", 4: [], 5: [],
        6: [e(2.3, b=1.3, **rund)], 8: [e(1.7, b=1.2, **rund)], 10: [e(1.4, b=0.9)],
        14: dict(achsen=[loch(h.lang(14) - 1.05, 1.75, 5.7, 8.0, "korb"), e(2.0, je={1: dict(art="-")}), e(4.9, je={1: dict(art="-")})])}, schlicht=dict(gewaende=None))
    h.dazu("loggia", 0, 0.12, L - 0.02, 5.45, 8.15, 2.0, [(3.0, 1.5, 0.05, 2.35, "korb"), (7.2, 1.5, 0.05, 2.35, "korb")], seiten=(True, True))
    h.dazu("laube", 0, -0.1, L + 0.05, 5.5, 0.28, 2.65, 4, "docken", dach=None, seiten=(False, False), pfosten=0.2, buege=0.7)
    h.dazu("bruestung", [h.bei(1, 0.12), h.bei(1, -0.05)], 5.5, "docken", "Holzbraun", 0.9, pfosten=0.0)
    G = dreieck(-0.35, L + 0.35, 11.7)
    m = L / 2
    h.dazu("giebelwand", 0, G, P92, [(m, 1.05, 1.0, 2.75), (m - 0.95, 0.62, 1.0, 2.75), (m + 0.95, 0.62, 1.0, 2.75)], y=8.15, stein="Holzbraun", kante=0.1, first=(m, 11.6), tiefe=5.0,
           fach=rauten(G, 2.05, 1.3, [(m - 1.6, m + 1.6, 0.0, 3.2)]) + [(-0.3, 0.12, L + 0.3, 0.12, 0.26), (m - 1.55, 0.1, m - 1.55, 3.2), (m + 1.55, 0.1, m + 1.55, 3.2), (m - 2.2, 3.15, m + 2.2, 3.15, 0.2), (m - 1.6, 0.85, m + 1.6, 0.85)])
    h.dazu("ortgang", 0, G, 0.55, y=8.15)
    h.dazu("turm", (4718.15, -774.37), 2.15, 15.7, seiten=8, nach=25, reihen=[(1.6, 1.5, 0.6), (6.5, 1.6, 0.6), (11.0, 1.6, 0.6), (13.5, 0.45, 0.42)], wo=(25, 340), helm=HAUBE, helmstoff="Schiefer", form="korb", sockel=False)
    h.dazu("podest", 0, -4.0, 5.0, 3.0, 1.6, P92)
    h.dazu("kamin", h.bei(11, 6.2, 4.5), 17.0, 21.0, f=11)
    return dict(dach="Ziegeldach", giebelstoff=P92, ohnedach=(2,), kranz_ohne=(0, 1, 2, 12, 13, 14), auch_weg=("BxH2",), tuer=[(0, 7.4, 0.0)])


@V.haus("kku91", "CmYn", "414_5656")
def kku91(h):
    """Käthe-Kollwitz-Ufer 91. Foto Käthekollwitzufer91 dresden.JPG von Norden. Der flache Vorbau des LoD2 vor dem linken Giebel ist auf dem Foto nicht vorhanden und entfällt. ANNAHME: Süd- und Ostseite"""
    P, S = "Putz#d3c5a4", "Stein#b9a682"
    A = stil(P, [(1.3, 0.6, 2.4), (5.9, 0.9, 2.0)], sockel=1.2, stein=S, rahmen="Fensterweiss", sockelstoff=S)
    h.traufen({(4, 5): 10.3, 2: 9.4, 3: 9.4, 24: 10.3})
    h.ohne.append(h.f(((4687.5, -797.0), (4681.4, -800.2))))              # Vorderkante des LoD2-Vorbaus
    G1 = (h.bei(((4687.5, -797.0), (4681.4, -800.2)), 1.5), (4681.4, -800.2))
    L1, L4 = h.lang(G1), h.lang(4)
    bogen_ = dict(form="korb")
    h.rundum(A, {0: "weg", 1: "weg", (25, 30): "weg",
                 2: dict(oben=5.7, achsen=[e(2.1, b=2.4, form="korb", teilung="drei")]), 3: dict(oben=5.7, achsen=[e(0.95, b=0.6)]),
                 4: [e(2.6, je={0: dict(b=1.7, form="korb", teilung="drei"), 1: dict(b=1.0, drilling=True, fh=2.3, dach="dreieck")})],
                 5: [], 6: [e(1.15, b=0.9)], 7: [e(3.4, je={0: dict(art="tuer", ab=1.3, bis=3.9, b=1.4, form="rund")}), e(6.6, b=1.0), e(9.6, b=1.0)]})
    h.front(*G1, {**A, "oben": 10.3, "achsen": [e(2.7, je={0: dict(b=1.3, x=1.9, **bogen_), 1: dict(b=0.85, drilling=True, dach="dreieck")})]})
    h.front((4686.4, -794.4), G1[0], {**A, "oben": 10.3, "achsen": []})
    # Balkonzimmer über dem mittleren Vorbau: zurückgesetzte Wand, davor Holzlaube mit Dach
    h.dazu("loggia", 2, 0.05, 4.13, 5.7, 9.4, 1.5, [(1.3, 1.0, 0.05, 2.5), (2.6, 1.2, 0.05, 2.5)], seiten=(False, True), stoff=P)
    h.dazu("laube", 2, 0.05, 4.13, 5.75, 0.45, 3.0, 3, "docken", dach=("pult", "Dach#7a4034", 0.6), pfosten=0.17, buege=0.7)
    h.dazu("dachgaube", 2, 2.1, 10.35, b=2.1, h=1.15, doppel=True, tief=3.2, t=0.5, rahmen="Fensterweiss", stein="Holzbraun", giebel=False, fern=False)
    h.dazu("helm", h.bei(2, 2.1, 1.3), 11.7, [(1.25, -0.1), (0.8, 0.35), (0.36, 0.95), (0.12, 1.6), (0.02, 2.2)], 4, 25.0, "Blech", True, 0.5)
    for F, m, top in ((G1, L1 / 2, 1.08), (4, L4 / 2, 1.0)):
        b = 2 * m / 2
        K = schweif(m, [(b, 0.0), (b, 0.7), (b - 0.75, 1.75, 0.18), (b - 1.15, 2.6 * top, -0.2), (b - 1.15, 3.1 * top), (0.72, 3.1 * top), (0.72, 4.3 * top), (0.45, 4.3 * top), (0.0, 4.9 * top, 0.25)])
        h.dazu("giebelwand", F, K, P, [(m - 0.55, 0.45, 0.7, 2.0), (m, 0.62, 0.7, 2.3), (m + 0.55, 0.45, 0.7, 2.0)] if F != 4 else [(m, 0.7, 0.9, 2.3)], y=10.3, first=(m, 4.2), tiefe=5.0, kappe=((m, 4.9 * top, "zapfen"),))
    h.dazu("giebelwand", 6, stufen(1.15, [(1.15, 1.6), (0.8, 2.9), (0.45, 4.2)]), P, [(1.15, 0.5, 0.6, 1.8)], y=9.17, first=(1.15, 3.9), tiefe=3.0)
    h.dazu("steinfeld", 4, [(1.9, 3.3, 5.55, 6.35)], S, 0.35, fern=False)
    h.dazu("turm", (4687.1, -795.6), 1.55, 4.3, seiten=16, reihen=[(1.9, 1.7, 0.55)], wo=(20, 65, 335), helm=[(1.15, 0), (1.05, 0.25), (0.85, 0.62), (0.45, 0.95), (0.16, 1.15), (0.06, 1.6), (0.02, 1.9)], helmstoff="Blech", stoff=S)
    h.dazu("laube", 7, 2.2, 4.6, 1.3, 1.9, 2.9, 1, None, dach=("pult", "Blech", 0.9), pfosten=0.2, buege=0.8, kragen=False, unterbau=S, fern=False)
    h.dazu("helm", h.bei(7, 3.4, -0.9), 4.75, [(1.0, 0.0), (0.85, 0.35), (0.4, 0.65), (0.08, 0.85), (0.02, 1.4)], 8, 0.0, "Blech", True, 0.4, fern=False)
    h.dazu("treppe", 7, 3.4, 1.6, 1.3, 7, "vor", 1.9, fern=False)
    h.dazu("kamin", h.bei(4, 1.0, 5.2), 13.0, 17.4, f=4)
    h.dazu("pult", (h.bei(2, 0.0, 1.9), h.bei(2, 4.18, 1.9)), 0.0, 4.18, 1.9, 9.4, 11.4, ueber=0.2)
    return dict(dach="Dach#7a4034", giebelstoff=P, ohnedach=(2, 3), kranz_ohne=(0, 1, 2, 3, 6, 30))


@V.haus("kku82", "Fv6Z", "414_5656")
def kku82(h):
    """Käthe-Kollwitz-Ufer 82. Foto Käthekollwitzufer82 dresden2.JPG von Norden. ANNAHME: Süd-, Ost- und Westseite"""
    P, S = "Putz#cbc6b6", "Stein#b3a585"
    A = stil(P, [(1.6, 1.0, 2.4, dict(form="korb")), (6.4, 1.2, 2.2)], sockel=1.5, stein=S, rahmen="Fensterweiss", b=1.25, sockelstoff=S, baender=[(7.0, 0.16, 0.05)])
    h.traufen({(5, 8): 7.0}, sonst=11.7)
    h.ohne += [h.f(k) for k in (5, 6, 7, 8)]
    F = ((4324.3, -921.0), (4318.9, -921.9))
    m = h.lang(F) / 2
    h.rundum(A, {(0, 2): "weg", 31: [], (32, 34): "weg", 3: dict(achsen=[e(1.75)]), 4: [], 5: dict(oben=7.0, achsen=[e(0.68, b=0.6)]), 6: dict(oben=7.0, achsen=[e(1.66, b=1.7, form="rund", fh=2.7, teilung="drei")]),
                 7: dict(oben=7.0, achsen=[e(0.9, b=0.6)]), 8: dict(oben=7.0, achsen=[]), 9: [], 10: [], 11: [e(1.3)], 12: [e(2.6)], 13: []})
    h.front(*F, {**A, "oben": 11.7, "achsen": [e(m, b=1.3, drilling=True, je={0: dict(art="-"), 1: dict(art="laden", ab=7.1, bis=9.8)})]})
    h.dazu("altan", h.zug(5, 8), 7.0)
    h.dazu("giebelwand", F, schweif(m, [(m, 0.0), (m, 0.9), (m - 0.75, 1.9, 0.16), (m - 1.35, 3.4, -0.18), (m - 1.35, 3.9), (0.95, 3.9), (0.85, 4.9), (0.0, 5.9, 0.22)]), P, [(m - 0.5, 0.7, 1.1, 2.9), (m + 0.5, 0.7, 1.1, 2.9)], y=11.7, first=(m, 3.4), tiefe=5.0,
           kappe=((m, 5.9, "zapfen"), (m - 1.2, 3.9, "kugel"), (m + 1.2, 3.9, "kugel")))
    T = (4328.25, -917.15)
    h.dazu("turm", T, 1.75, 12.3, seiten=16, nach=3.75, reihen=[(2.6, 1.8, 0.45), (7.5, 2.1, 0.45)], wo=(3.75, 26.25, 71, 318), helm=None, baender=[(5.9, 0.25, 0.08)])
    h.dazu("turm", T, 2.0, 14.8, seiten=16, nach=3.75, y0=12.4, kragen=0.55, reihen=[(13.0, 1.1, 0.5)], wo=(3.75, 26.25, 71, 318), helm=[(1.2, 0), (1.0, 0.16), (0.9, 0.55), (0.62, 1.05), (0.25, 1.4), (0.02, 1.7)], stoff=S, spitze=1.0)
    h.dazu("eckquader", None, S)
    h.dazu("kamin", (4320.0, -912.0), 13.0, 17.0, f=6)
    return dict(dach="Dach#8a4637", giebelstoff=P, dachmin={0: 11.72}, kranz_ohne=(5, 6, 7, 8), dachloch=[(F, -0.1, 2 * m + 0.6, 0.05), (((4329.8, -920.0), (4326.6, -919.2)), 0.0, 3.3, 3.6)])


@V.haus("kku86", "IWZt", "414_5656")
def kku86(h):
    """Käthe-Kollwitz-Ufer 86. Foto Käthekollwitzufer86 dresden.JPG von Nordwesten. ANNAHME: Süd- und Ostseite"""
    K, S, D, W = "Klinker#8a4736", "Stein#bdaa82", "Dach#854535", "Putz#d5cbb0"
    A = stil(K, [(1.6, 0.9, 2.1), (5.2, 0.9, 1.9)], sockel=1.5, stein=S, rahmen="Glatt#6e4a30", b=1.15, sockelstoff=S)
    h.traufen({(1, 7): 8.2, (9, 12): 4.6})
    h.rundum(A, {0: [e(1.4, b=0.9), e(3.8, b=0.9)], 1: [], 2: [e(2.5, je={0: dict(b=1.6, form="segment"), 1: dict(b=1.5)})], (3, 6): "weg", 13: None, 7: [], 8: [e(3.6, je={0: dict(art="-")})],
                 9: dict(wandstoff=W, achsen=[]), 10: dict(wandstoff=W, achsen=[e(1.4, je={0: dict(art="tuer", ab=1.0, bis=3.5, b=1.2, form="rund"), 1: dict(art="-")}), e(3.4, b=0.6, je={1: dict(art="-")})]), 11: dict(wandstoff=W, achsen=[]), 12: dict(wandstoff=W, achsen=[e(3.0, je={1: dict(art="-")})])})
    stufe(h, A, 13, (0.0, 1.17, 4.6, []), (1.17, 10.13, 8.2, [e(0.75), e(3.9), e(7.15)]))
    G = [(0.0, 0.0), (0.0, 2.2), (2.5, 5.7), (5.21, 3.3), (5.21, 0.0)]
    h.dazu("giebelwand", 2, G, K, [(2.5, 0.8, 1.2, 2.2)], y=8.2, tiefe=5.0, kante=0.05)
    h.dazu("ortgang", 2, [(-0.5, 1.5), (2.5, 5.7), (5.7, 2.86)], 0.95, y=8.2, sprengwerk=0.55, tief=0.6)
    h.dazu("steinfeld", 2, [(1.95, 3.05, 9.2, 9.4), (0.0, 0.3, 1.5, 8.1)], S, 0.05)
    T = (4490.0, -870.95)
    h.dazu("turm", T, 1.55, 4.9, seiten=8, nach=15, reihen=[(2.3, 2.0, 0.62)], wo=(15, 60, 330, 285), helm=None, stoff=S)
    h.dazu("turm", T, 1.50, 9.5, seiten=8, nach=15, y0=4.95, kragen=0.05, reihen=[(5.9, 2.0, 0.62)], form="rund", wo=(15, 60, 330, 285), baender=[(5.4, 0.2, 0.05), (8.3, 0.3, 0.05)], helm=[(1.38, -0.12), (1.3, 0.0), (0.85, 0.45), (0.45, 1.15), (0.02, 2.3)], helmstoff="Blech", spitze=0.8)
    h.dazu("baenderung", 2, 1.9, 8.0, 9, 0.14, "KlinkerDunkel", 0.012, [(1.3, 3.7)])
    h.dazu("baenderung", 0, 1.9, 6.6, 7, 0.14, "KlinkerDunkel", 0.012, [(0.7, 2.1), (3.1, 4.5)])
    h.dazu("baenderung", 8, 4.9, 8.0, 5, 0.14, "KlinkerDunkel", 0.012, [(2.8, 4.4)])
    I = ((4486.2, -867.0), h.bei(13, 1.17))
    h.front(*I, {**A, "oben": 8.2, "achsen": [e(6.5, je={0: dict(art="-")})]})
    h.dazu("pult", I, 0.0, h.lang(I), 2.2, 4.6, 6.0, wange=W)
    h.dazu("podest", 0, 0.1, 5.2, 1.7, 1.5, S)
    h.dazu("bruestung", [h.bei(0, 0.2, -0.05), h.bei(0, 0.2, -1.6), h.bei(0, 5.1, -1.6), h.bei(0, 5.1, -0.05)], 1.5, "kreuz", "Holzdunkel", 0.95)
    B, C, G0, P0 = (4494.8, -865.0, 10.4), (4493.0, -859.3, 10.3), (4493.9, -862.1, 12.8), (4491.05, -863.0, 12.8)
    h.dazu("dachstueck", [(B, G0, P0), (G0, C, P0)])
    h.dazu("giebelwand", 20, [(0.0, 0.0), (0.0, 3.75), (1.85, 3.65), (3.45, 2.35), (5.75, 0.55), (5.75, 0.0)], K, [], y=7.2, t=0.04, kante=0.0, ersetzt=False)      # schließt die Schlitze im Ostgiebel
    h.dazu("ueberstand", 0.55, 0.75, fries=S)
    return dict(dach=D, giebelstoff=K, ohnedach=(3,), kranz_ohne=(9, 10, 11, 12, 13, 14), kranz_dazu=[(8.2, [h.bei(13, 1.17), h.f(13)[1], h.f(14)[1]])])


@V.haus("kku83", "JCKa", "414_5656")
def kku83(h):
    """Käthe-Kollwitz-Ufer 83. Foto Käthekollwitzufer83 dresden.JPG von Norden. ANNAHME: Süd- und Ostseite"""
    P, S = "Putz#d2ccbc", "Stein#c3b797"
    A = stil(P, [(1.9, 0.8, 2.1)], sockel=1.8, stein=S, rahmen="Fensterdunkel", b=1.2, sockelstoff=P, baender=[(1.8, 0.16, 0.06)])
    h.traufen({}, sonst=7.0)
    F = ((4366.3, -907.7), (4359.1, -909.0))
    L = h.lang(F)
    h.rundum(A, {0: "weg", 1: "weg", 11: "weg", 10: [e(1.6)], 2: [e(1.7)], 3: [e(x) for x in verteile(0.6, 16.3, 5)]})
    h.front(*F, {**A, "oben": 9.9, "reihen": A["reihen"] + [{"y": 7.1, "stoff": P, "br": 0.75, "fh": 1.55}],
                 "achsen": [e(1.3, b=1.0), e(L / 2, b=1.4, je={0: dict(art="tuer", ab=1.95, bis=5.3, b=1.5, form="rund")}), e(L - 1.3, b=1.0)]})
    h.dazu("arkade", F, 0.0, L, 1.9, 7.05, 2.35, 3, stoff=P, saeulen=S, brust="gitter", unterbau="Sockelstein", obenhoch=0.9)
    h.dazu("gesims", 9.6, 0.32, 0.3, [F[0], F[1]])
    h.dazu("treppe", 2, 1.3, 1.9, 1.9, 10, "vor", 0.4, S)
    h.dazu("treppe", 10, -1.3 + h.lang(10), 1.9, 1.9, 10, "vor", 0.4, S)
    for x in (2.6, 6.2, 10.4, 14.2):
        h.dazu("dachgaube", 3, x, 7.65, b=1.0, h=1.4, t=0.35, tief=1.6)
    h.dazu("kamin", h.bei(4, 6.5, 6.0), 11.5, 13.6, f=4)
    return dict(dach="Schiefer", giebelstoff=P, ohnedach=(1,), kranz_ohne=(0, 1, 11, F), tuer=[(10, h.lang(10) - 1.3, -3.4)])


@V.haus("kku88", "Idr0", "414_5656")
def kku88(h):
    """Käthe-Kollwitz-Ufer 88, Villa zur Lippe. Foto Käthekollwitzufer88 dresden2.JPG von Norden. ANNAHME: Süd-, Ost- und Westseite. Das Wappen im Giebel ist als schlichte Kartusche gebaut"""
    P, S = "Putz#bea488", "Stein#ad9676"
    A = stil(P, [(3.0, 0.35, 2.5, dict(form="rund")), (7.2, 0.9, 1.95)], sockel=2.9, stein=S, rahmen="Fensterweiss", b=1.3, sockelstoff=S)
    h.traufen({}, sonst=10.6)
    F = ((4584.4, -837.8), (4570.1, -841.25))                             # Hauptflucht zwischen den Türmen, reicht bis in den rechten Turm
    L = h.lang(F)
    M = (h.bei(F, 3.3, -0.7), h.bei(F, 10.9, -0.7))
    m = h.lang(M) / 2
    seg = dict(dach="segment")
    h.rundum(A, {(1, 4): "weg", (5, 7): "weg", 8: [], 28: [], (29, 32): "weg", 0: "weg"})
    h.front(F[0], h.bei(F, 3.3), {**A, "oben": 10.6, "achsen": [e(1.75)]})
    h.front(h.bei(F, 10.9), F[1], {**A, "oben": 10.6, "achsen": [e(1.45)]})
    h.front(h.bei(F, 3.3), M[0], {**A, "oben": 10.6, "achsen": []})
    h.front(M[1], h.bei(F, 10.9), {**A, "oben": 10.6, "achsen": []})
    h.front(*M, {**A, "oben": 10.6, "achsen": [e(m - 2.35), e(m, je={0: dict(b=1.15, fh=2.7)}), e(m + 2.35)]})
    h.dazu("giebelwand", M, schweif(m, [(m, 0.0), (m, 0.25), (m - 0.9, 0.75, 0.12), (m - 1.7, 1.9, -0.16), (0.0, 2.85, -0.13)], 7), P, y=10.6, tiefe=5.0, first=(m, 2.1))
    h.dazu("steinfeld", M, [(m - 0.62, m + 0.62, 11.0, 12.7), (0.0, 0.35, 3.0, 10.3), (2 * m - 0.35, 2 * m, 3.0, 10.3), (m - 0.35, m + 0.35, 6.3, 6.95)], S, 0.09)
    for t in ((4584.45, -833.95), (4568.3, -839.4)):
        o = 18 if t[0] > 4580 else 20
        h.dazu("turm", t, 2.42, 10.6, seiten=8, nach=o, reihen=[(3.35, 2.5, 1.05, "rund"), (8.1, 1.95, 1.05)], wo=(o, o + 45, o - 45, o + 90 if o == 18 else o - 90), baender=[(6.9, 0.45, 0.28)], sockel=True,
               helm=[(1.2, 0), (1.08, 0.12), (1.0, 0.42), (1.02, 0.46), (0.86, 0.95), (0.55, 1.4), (0.2, 1.66), (0.02, 1.78)], spitze=1.0, stein=S)
    # Terrasse mit doppelläufiger Treppe und Brunnenwand
    h.dazu("podest", F, 1.2, L - 1.0, 3.4, 3.0, S)
    Z = [h.bei(F, 1.3, -1.7), h.bei(F, 1.3, -3.3), h.bei(F, L - 1.1, -3.3), h.bei(F, L - 1.1, -1.7)]
    h.dazu("bruestung", Z, 3.0, "steindocken", S)
    h.dazu("treppe", F, 1.2, 1.6, 3.0, 14, "links", 1.7, S)
    h.dazu("treppe", F, L - 1.0, 1.6, 3.0, 14, "rechts", 1.7, S)
    T = (h.bei(F, 0.0, -3.4), h.bei(F, L, -3.4))
    h.dazu("steinfeld", T, [(L / 2 - 1.5, L / 2 - 1.1, 0.0, 2.7), (L / 2 + 1.1, L / 2 + 1.5, 0.0, 2.7), (L / 2 - 1.7, L / 2 + 1.7, 2.7, 3.1), (L / 2 - 1.8, L / 2 + 1.8, 0.0, 0.55)], S, 0.3)
    return dict(dach="Dach#8c4436", giebelstoff=P, dachhub=(8.0, 10.6), kranz_ohne=(0, 1, 2, 3, 4), kranz_dazu=[(10.6, [F[0], h.bei(F, 4.4)]), (10.6, [h.bei(F, 9.8), F[1]])], dachloch=[(F, 0.0, L, 0.0)])


@V.haus("kku90", "Eed9", "414_5656")
def kku90(h):
    """Käthe-Kollwitz-Ufer 90. Foto Käthekollwitzufer90 dresden.JPG von Nordwesten. ANNAHME: Süd- und Ostseite"""
    P, S, D = "Putz#bfa679", "Stein#a5926f", "Dach#833f31"
    A = stil(P, [(2.6, 0.6, 2.5), (6.6, 0.8, 2.2)], sockel=2.2, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=S)
    h.traufen({(1, 3): 6.4, (15, 20): 11.2, 4: 11.2, 11: 11.0})
    F = ((4641.6, -815.7), (4630.9, -820.4))
    L = h.lang(F)
    h.ohne += [h.f(k) for k in (1, 2, 3)]
    h.rundum(A, {0: dict(oben=11.2, achsen=[e(2.0, b=2.2, teilung="drei")]), 1: [e(1.45, b=1.3)], 2: [e(1.75, b=2.4, teilung="drei")], 3: [e(1.3, b=1.3)], 4: [e(1.8, je={0: dict(art="-")})], 5: [], 6: [],
                 7: [], 8: [e(1.7, je={0: dict(art="tuer", ab=1.5, bis=4.0, b=1.2, form="rund"), 1: dict(b=1.4, fh=0.9)}), e(5.6, b=0.9)]})
    h.front((4637.6, -817.4), F[1], {**A, "oben": 11.2, "achsen": [e(1.9, je={0: dict(art="-"), 1: dict(art="laden", ab=6.45, bis=9.2, b=1.3)}), e(5.0, je={0: dict(art="-"), 1: dict(art="laden", ab=6.45, bis=9.2, b=1.3)})]})
    h.dazu("altan", h.zug(1, 3), 6.4, "brett", S, pfosten=(12.0, "Holzdunkel", 0.2))
    h.dazu("giebelwand", F, [(0.0, 0.0), (0.0, 0.3), (3.4, 3.7), (8.3, 3.7), (L, 0.3), (L, 0.0)], "Schieferschuppen", [(x, 0.95, 1.95, 3.25) for x in (3.55, 5.1, 6.65, 8.2)], y=11.2, tiefe=3.0, stein="Fensterweiss", kante=0.05)
    h.dazu("pult", F, -0.6, 4.4, 0.7, 10.9, 12.0, ueber=0.3)
    h.dazu("ortgang", F, [(0.0, 0.3), (3.4, 3.7), (8.3, 3.7), (L, 0.3)], 0.45, y=11.2)
    h.dazu("laube", 8, 0.2, 3.3, 1.5, 1.8, 2.7, 1, None, "Holzbraun", ("pult", D, 1.3), pfosten=0.26, buege=0.5, kragen=False, unterbau=S)
    h.dazu("treppe", 8, 1.7, 1.6, 1.5, 5, "vor", 1.8, S, fern=False)
    h.dazu("ueberstand", 0.75, 0.6)
    h.dazu("kamin", h.bei(8, 2.0, 5.0), 12.1, 17.6, f=8)
    return dict(dach=D, giebelstoff="Schieferschuppen", kranz_ohne=(0, 1, 2, 3), ohnegiebel=(3,), walm=[(F, 14.95, 1.0, 3.3, 8.4, 17.2)])


@V.haus("kku81", "H1GS", "414_5656")
def kku81(h):
    """Käthe-Kollwitz-Ufer 81. Foto Käthekollwitzufer81 dresden.JPG von Norden. ANNAHME: Süd- und Westseite"""
    P, S, LI = "Putz#c39a50", "Stein#94805c", "Putz#957b52"
    A = stil(P, [(2.7, 0.4, 2.1), (6.4, 0.8, 1.7), (9.9, 0.5, 1.45)], sockel=2.5, stein=S, rahmen="Glatt#33706a", b=1.0, sockelstoff="Sockelstein")
    h.traufen({0: 9.4, (1, 3): 10.6, 4: 12.75, (5, 7): 10.6})
    L2, L4, L6 = h.lang(2), h.lang(4), h.lang(6)
    seit = lambda x, b: e(x, je={0: dict(b=b), 2: dict(art="-")})
    h.rundum(A, {0: [e(1.7, je={0: dict(b=1.5, form="korb", fh=2.2), 1: dict(b=2.9, fh=1.9, br=0.7, teilung="drei", gewaende=None)})], 1: [], 3: [], 5: [],
                 2: [seit(1.5, 2.1), seit(L2 - 1.2, 1.0)], 4: [e(L4 / 2, b=1.0, drilling=True, je={0: dict(drilling=False, b=2.5, ab=2.6, bis=5.3, art="laden", teilung="drei")})], 6: [seit(1.2, 1.0), seit(L6 - 1.5, 2.1)]})
    for k, L in ((2, L2), (6, L6)):
        h.dazu("steinfeld", k, [(0.05, 0.45, 2.5, 10.1), (L / 2 - 0.1, L / 2 + 0.55, 2.5, 10.1), (L - 0.45, L - 0.05, 2.5, 10.1)], LI, 0.03)
        h.dazu("zwerchhaus", k, L / 2 - 1.15, L / 2 + 1.15, 10.7, 12.6, [(L / 2, 1.2, 11.0, 12.3)], "segment", 0.35, 3.2, t=-0.36, ueber=0.12)
    h.dazu("podest", 4, 0.0, L4, 3.2, 2.5, P)
    h.dazu("bruestung", [h.bei(4, 0.1, -1.4), h.bei(4, 0.1, -3.1), h.bei(4, L4 - 0.1, -3.1), h.bei(4, L4 - 0.1, -1.4)], 2.55, "gitter")
    h.dazu("kamin", h.bei(4, 2.0, 4.0), 14.0, 16.6, f=4)
    return dict(dach="Dach#5b4a44", giebelstoff=P)


@V.haus("kku80", "C0iD", "414_5656")
def kku80(h):
    """Käthe-Kollwitz-Ufer 80. Foto Käthekollwitzufer80 dresden.JPG von Norden. ANNAHME: Süd-, Ost- und Westseite. Das Relief im Segmentgiebel ist als schlichte Kartusche gebaut"""
    P, S = "Putz#c0c9a6", "Stein#a08d72"
    A = stil(P, [(1.7, 1.0, 2.3), (5.6, 1.1, 1.8)], sockel=1.3, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S)
    h.traufen({(0, 1): 9.3, (5, 6): 9.3, (9, 11): 9.3})
    m = 7.5
    h.rundum(A, {0: [e(2.9, je={0: dict(b=2.1, teilung="drei")}), e(m, je={0: dict(b=1.7, drilling=True, b2=0.75), 1: dict(b=1.7, drilling=True, b2=0.75, br=0.8, fh=2.1)}), e(12.4, je={0: dict(b=2.5, teilung="drei")})],
                 2: [e(1.24, je={0: dict(art="tuer", ab=1.4, bis=4.2, b=1.5, form="rund"), 1: dict(art="-")})], 3: [], 4: []})
    li = [(x, x + 0.42, 1.3, 9.0) for x in (0.1, 0.75, 4.35, 4.95, 9.75, 10.35, 14.55, 15.2)]
    h.dazu("steinfeld", 0, li, P, 0.10)
    h.dazu("steinfeld", 0, [(m - 1.75 + 0.36 * i, m - 1.55 + 0.36 * i, 5.15, 6.25) for i in range(10)] + [(m - 1.9, m + 1.9, 6.22, 6.38)], P, 0.12, fern=False)
    h.dazu("steinfeld", 0, [(m - 1.9, m + 1.9, 4.95, 5.15), (2.1, 3.7, 5.3, 5.5), (11.6, 13.2, 5.3, 5.5)], S, 0.10)
    h.dazu("giebelwand", 0, schweif(m, [(3.0, 0.0), (0.0, 1.95, 0.17)], 9), P, y=9.25, tiefe=4.0, first=(m, 1.7), stein="Stein#d9d4c0", kante=0.28)
    h.dazu("steinfeld", 0, [(m - 1.6, m + 1.6, 9.55, 9.95), (m - 0.6, m + 0.6, 9.55, 10.6)], S, 0.06)
    h.dazu("treppe", 2, 1.24, 1.7, 1.4, 7, "vor", 0.0)
    tafel(h, strecke(h, 9, 11.2, 16.5, 8.0, 16.5), 0.0, 3.2, 2.9, 9.36, P, [(1.6, 1.15, 3.8, 5.6)])      # Wand über dem Eingangsvorbau
    tafel(h, strecke(h, 9, 1.4, 8.25, 1.4, -0.02), 0.0, 8.27, 5.5, 9.36, P, [(x, 1.15, 1.7, 3.1) for x in (1.5, 4.1, 6.7)])      # Wand über dem niedrigen Vorbau
    return dict(dach="Dach#6f473a", giebelstoff=P, dachmin={1: 9.35}, kranz_dazu=[(9.3, [h.bei(0, 0.0), h.bei(0, 4.6)]), (9.3, [h.bei(0, 10.4), h.f(0)[1]])])


@V.haus("kku79", "E6QH", "414_5656")
def kku79(h):
    """Käthe-Kollwitz-Ufer 79. Foto Käthekollwitzufer79 dresden.JPG von Nordwesten. ANNAHME: Süd- und Ostseite, linkes Drittel der Nordfront (vom Baum verdeckt). Der Pavillon an der Gartenmauer fehlt"""
    P, S = "Putz#d6c9a4", "Stein#b0a07e"
    A = stil(P, [(2.4, 0.6, 2.4), (6.8, 0.7, 2.3)], sockel=2.2, stein=S, rahmen="Fensterdunkel", b=1.15, sockelstoff=S, baender=[(6.3, 0.18, 0.06)])
    h.rundum(A, {0: [e(2.4, je={0: dict(b=1.8, form="rund"), 1: dict(b=1.6)})], 1: [], 2: [e(2.3, b=1.6)], 3: [], 4: [e(1.5), e(3.7, je={0: dict(art="tuer", ab=1.4, bis=4.9, b=1.7, form="rund"), 1: dict(b=1.3)}), e(5.8)], (5, 8): "weg",
                 9: [e(2.3, je={0: dict(b=1.3), 1: dict(b=2.6, fh=2.9, br=0.6, teilung="drei")})], 10: [e(1.8), e(4.6), e(8.6, doppel=True, b=0.95), e(12.6, doppel=True, b=0.95), e(16.2), e(19.0)]})
    T = (4214.25, -947.0)
    h.dazu("turm", T, 2.75, 15.2, seiten=8, nach=15, reihen=[(3.0, 2.4, 1.05), (7.5, 2.3, 1.05), (12.6, 1.7, 1.0)], wo=(15, 60, 330), helm=[(1.16, 0), (0.99, 0.18), (0.86, 0.85), (0.05, 1.75)], baender=[(11.9, 0.3, 0.12)], spitze=1.2)
    c = h.bei(2, 2.31, 2.4)
    h.dazu("helm", c, 12.05, [(2.75, 0.0), (2.45, 0.4), (2.0, 2.6), (0.05, 4.9)], 4, 163.0 - 90.0, "Dach#96482f", True, 0.9)
    h.dazu("steinfeld", 9, [(1.0, 3.6, 6.85, 7.35)], S, 0.12)
    h.dazu("zwerchhaus", 4, 1.7, 5.6, 12.1, 14.2, [(2.7, 1.0, 12.6, 14.1), (4.6, 1.0, 12.6, 14.1)], "segment", 0.95, 4.5, t=0.15)
    h.dazu("zwerchhaus", 9, 1.2, 3.4, 12.2, 13.6, [(2.3, 1.5, 12.5, 13.7)], "segment", 0.55, 3.5, t=0.3, ueber=0.15)
    for x in (1.9, 4.3, 12.0, 14.6, 18.2):
        h.dazu("zwerchhaus", 10, x - 0.75, x + 0.75, 12.2, 13.7, [(x, 0.95, 12.6, 13.8)], "segment", 0.4, 3.0, t=0.4, ueber=0.12, fern=x in (4.3, 14.6))
    h.dazu("zwerchhaus", 10, 6.6, 10.6, 12.1, 14.2, [(7.4, 0.8, 12.6, 14.0), (8.6, 0.8, 12.6, 14.0), (9.8, 0.8, 12.6, 14.0)], "walm", 2.2, 5.0, t=0.1)
    return dict(dach="Dach#96482f", giebelstoff=P)


@V.haus("kku76", "GZq5", "414_5656")
def kku76(h):
    """Käthe-Kollwitz-Ufer 76. Foto Käthekollwitzufer76 dresden.JPG von Nordwesten, zum Teil hinter einem Baum. ANNAHME: Fenster rechts im Obergeschoss, Süd- und Ostseite"""
    P, S, D = "Putz#cdb57f", "Stein#9a8f79", "Dach#7b3d33"
    A = stil(P, [(1.4, 0.8, 2.8), (6.4, 1.2, 2.4, dict(form="rund"))], sockel=0.9, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=P)
    h.traufen({13: 12.45})
    V1 = (h.f(2)[0], h.bei(2, 13.7))                                      # Haupthaus, dahinter folgt der niedrige Treppenanbau
    h.rundum(A, {0: [e(2.9)], 1: [], 2: None, 3: [e(2.6, b=0.9, je={1: dict(art="-")})], 4: [], 5: [e(2.0, b=0.9), e(5.6, b=0.9)], 6: [], 8: [], 10: [], 11: []})
    h.front(*V1, {**A, "oben": 11.63, "achsen": [e(1.3, je={0: dict(art="-")}), e(3.2, je={0: dict(b=1.7, drilling=True, b2=1.0, fh=3.2)}), e(5.1, je={0: dict(art="-")}), e(8.0, je={1: dict(art="-")}), e(10.3, je={1: dict(b=1.5)}), e(12.7)]})
    h.front(V1[1], h.f(2)[1], {**A, "oben": 8.96, "achsen": []})
    h.front((4106.0, -970.1), (4104.1, -960.0), {**A, "oben": 12.5, "achsen": []})
    h.dazu("zwerchhaus", 2, 0.0, 6.4, 11.4, 14.3, [(1.6, 0.8, 12.3, 13.5), (3.2, 0.8, 12.3, 13.5), (4.8, 0.8, 12.3, 13.5)], "walm", 3.6, 6.0, ueber=0.6)
    h.dazu("zwerchhaus", 2, 8.0, 11.6, 12.4, 13.7, [(8.7, 0.8, 12.65, 13.5), (9.8, 0.8, 12.65, 13.5), (10.9, 0.8, 12.65, 13.5)], "pult", 1.0, 2.2, t=0.1, stoff=D)
    h.dazu("zwerchhaus", 7, 0.3, 4.5, 13.0, 14.2, [(0.9 + 1.0 * i, 0.75, 13.2, 14.0) for i in range(4)], "pult", 0.9, 2.4, t=0.5, stoff=D)
    h.dazu("ueberstand", 0.7, 0.7)
    tafel(h, strecke(h, 0, 6.35, 24.97, 0.95, 24.97), 0.0, 5.4, 6.1, 12.5, P)      # Rückwand über dem niedrigen Anbau
    tafel(h, strecke(h, 0, 0.95, 24.97, 1.0, 23.4), 0.0, 1.57, 6.1, 12.5, P)
    h.dazu("kamin", h.bei(2, 9.5, 6.5), 14.2, 19.6, f=2, b=1.1, stoff=P)
    return dict(dach=D, giebelstoff=P)


@V.haus("kku97", "GIGL", "414_5656")
def kku97(h):
    """Käthe-Kollwitz-Ufer 97. Foto Dresden-HS-Kirchenmusik.jpg von Norden. ANNAHME: Süd- und Ostseite. Die Schrifttafel an der Westwand ist leer"""
    P, S, D = "Putz#cda458", "Stein#c6b996", "Dach#97503a"
    A = stil(P, [(2.3, 0.9, 2.1), (5.9, 1.2, 2.0)], sockel=1.6, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=P, baender=[(1.55, 0.14, 0.05)])
    h.traufen({(1, 3): 9.7}, sonst=7.9)
    L2 = h.lang(2)
    m = L2 / 2
    h.rundum(A, {0: [e(1.9, b=2.0, teilung="drei")], 1: [], 3: [], 2: [e(m - 1.35, b=0.95, fh=2.5), e(m, b=0.95, fh=2.5), e(m + 1.35, b=0.95, fh=2.5)], 4: [e(2.0, b=2.0, teilung="drei")], 5: [e(1.8, je={0: dict(art="-")})], 6: [], 7: []})
    h.dazu("giebelwand", 2, dreieck(-0.35, L2 + 0.35, 3.5), P, [(m, 0.75, 0.75, 1.95, "auge")], y=9.65, first=(m, 3.4), tiefe=7.0, stein=S, kante=0.3)
    h.dazu("steinfeld", 2, [(x, x + 0.26, 1.7, 9.2) for x in (0.05, m - 2.05, m - 0.81, m + 0.55, m + 1.79, L2 - 0.31)], S, 0.10)
    h.dazu("gesims", 9.3, 0.4, 0.35, h.zug(1, 3), S)
    h.dazu("steinfeld", 5, [(1.2, 2.7, 3.9, 5.6)], "Stein#d8d0ba", 0.06)
    for k, x in ((0, 1.9), (4, 2.2)):
        h.dazu("zwerchhaus", k, x - 0.7, x + 0.7, 8.6, 8.75, [], "segment", 0.55, 2.4, t=0.75, stoff="GlasHaus", ueber=0.1, fern=False)
    h.dazu("laube", 5, 4.0, 6.7, 1.9, 1.9, 2.8, 1, None, P, ("pult", D, 1.2), pfosten=0.4, buege=0.0, kragen=False, unterbau=P)
    h.dazu("treppe", 5, 4.0, 1.3, 1.9, 9, "links", 0.3, "Sockelstein", fern=False)
    h.dazu("kamin", h.bei(5, 4.6, 3.2), 9.5, 14.6, f=5)
    return dict(dach=D, giebelstoff=P)


@V.haus("vog1", "I1Zp", "414_5656")
def vog1(h):
    """Vogesenweg 1, Ecke Käthe-Kollwitz-Ufer. Foto Vogesenweg1 dresden.JPG von Norden. ANNAHME: Südseite, hintere Achsen der Westseite"""
    K, S = "Klinker#bb9660", "Stein#a79677"
    A = stil(K, [(0.5, 0.6, 1.35, dict(stoff=S)), (3.4, 0.9, 2.3), (7.5, 0.9, 2.0)], sockel=0.5, stein=S, rahmen="Fensterdunkel", b=1.15, sockelstoff=S, baender=[(3.2, 0.24, 0.08), (7.2, 0.2, 0.06)])
    h.traufen({}, sonst=11.4)
    seg = dict(form="segment")
    h.rundum(A, {0: None, 1: [], 2: [e(2.1, je={1: seg}), e(5.8, je={1: dict(art="-"), 2: dict(art="-")})], 3: [e(x, je={1: seg}) for x in (2.0, 4.9, 7.8, 10.7, 13.4)]})
    F1, F2 = (h.bei(0, 0.0), h.bei(0, 8.9)), (h.bei(0, 8.9), h.f(0)[1])
    rund = dict(form="rund")
    h.front(*F1, {**A, "oben": 11.46, "reihen": [{**r, "stoff": S} for r in A["reihen"]], "achsen": [e(x, b=0.95, je={1: rund, 2: rund}) for x in (3.1, 4.7, 6.3, 7.9)]})
    m = h.lang(F2) / 2
    h.front(*F2, {**A, "oben": 11.46, "achsen": [e(m, b=0.85, drilling=True, je={0: dict(drilling=False, b=1.2), 1: dict(rund, b2=0.6), 2: dict(rund, b2=0.6)})]})
    h.dazu("giebelwand", F2, schweif(m, [(m, 0.0), (m, 0.9), (1.75, 1.0), (1.75, 1.9), (1.15, 2.7, -0.2), (1.1, 3.6), (0.62, 4.1, -0.2), (0.55, 4.9), (0.0, 5.5, 0.22)]), K, [(m, 0.8, 0.9, 2.3), (m, 0.45, 3.0, 3.7)], y=11.4, first=(m, 2.4), tiefe=4.0, kante=0.24, kappe=((m, 5.5, "zapfen"), (m - 1.95, 1.0, "kugel"), (m + 1.95, 1.0, "kugel")))
    h.dazu("steinfeld", F2, [(m - 1.3, m + 1.3, 3.65, 4.15), (m - 1.3, m + 1.3, 7.75, 8.25)], S, 0.10)
    h.dazu("turm", h.bei(0, 1.2, 0.45), 1.3, 11.6, seiten=8, nach=38, reihen=[(1.1, 1.3, 0.6), (4.3, 2.2, 0.7, "rund"), (8.4, 2.0, 0.7)], wo=(38, 83, 353), helm=[(1.3, 0), (1.05, 0.25), (0.7, 1.0), (0.05, 2.7)], stoff=S, helmstoff="Schiefer", baender=[(3.2, 0.3, 0.1), (7.2, 0.3, 0.1)])
    h.dazu("erker", *h.f(2), 5.8, 3.0, 3.2, 11.0, [(4.2, 6.6), (8.3, 10.4)], S, 0.8, "Schiefer", "Fensterdunkel", S)
    h.dazu("eckquader", (3, 0), S)
    for f, x in ((F1, 3.7), (F1, 6.9), (2, 2.1), (2, 6.4), (3, 3.4), (3, 7.8), (3, 12.0)):
        h.dazu("zwerchhaus", f, x - 0.65, x + 0.65, 11.7, 13.3, [(x, 0.85, 12.0, 13.2)], "walm", 0.7, 2.6, t=-0.32, stoff="Holzrot", ueber=0.15, rahmen="Fensterweiss", stein="Holzrot")
    return dict(dach="Schiefer", giebelstoff=S, rueckwand=K, kranz_ohne=(F2,), kranz_dazu=[(11.4, [h.bei(0, 7.5), h.bei(0, 9.2)])])


@V.haus("vog2", "IZ6F", "414_5656")
def vog2(h):
    """Vogesenweg 2. Foto Vogesenweg 2 Dresden.jpg von Osten. ANNAHME: Schweifgiebel der Nordseite nach der Seitenansicht auf dem Foto, West- und Südseite schlicht"""
    K, S = "Klinker#b0875a", "Stein#b0a084"
    A = stil(K, [(0.9, 0.5, 1.25), (3.6, 0.7, 2.2)], sockel=0.8, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=S)
    h.traufen({}, sonst=8.3)
    L9, L11, L13 = h.lang(9), h.lang(11), h.lang(13)
    m, z = L11 / 2, 2.75
    schlitz = lambda x, g: e(x, b=0.42, je={0: dict(fh=0.7), 1: dict(fh=1.0, br=0.6) if g else dict(art="-"), 2: dict(art="-")})
    h.rundum(A, {0: [e(2.6), e(6.9)], 1: [], 2: [e(3.3)], 10: [], 12: [],
                 9: [schlitz(1.2, False), e(3.0), e(4.6)],
                 11: dict(reihen=A["reihen"] + [{"y": 6.0, "stoff": K, "br": 0.2, "fh": 1.6}],
                          achsen=[schlitz(0.5, True), e(m, je={0: dict(art="tuer", ab=1.7, bis=4.6, b=1.35, form="rund"), 1: dict(art="-"), 2: dict(o=bogen(m, 2.6, 6.45, 6.2, None, 10), teilung="drei")}), schlitz(L11 - 0.5, True)]),
                 13: [schlitz(0.7, True), e(z, je={0: dict(b=1.0, fh=0.9), 1: dict(art="loggia", o=1, bb=2.3, ab=0.35, bis=3.3, bogen="rund", b=1.2, platte=0)})]})
    h.dazu("giebelwand", 11, schweif(m, [(m, 0.0), (m, 0.35), (1.35, 1.75, -0.2), (1.2, 2.6), (0.0, 3.95, 0.24)], 7), K, [(m, 0.95, 1.0, 1.75, "auge")], y=8.3, first=(m, 3.0), tiefe=6.0, kante=0.22, stein=S, kappe=((m, 3.95, "haube"),))
    h.dazu("steinfeld", 11, [(m - 1.1, m + 1.1, 5.1, 5.35), (m - 1.45, m - 1.2, 1.0, 5.1), (m + 1.2, m + 1.45, 1.0, 5.1)], S, 0.10)
    h.dazu("zwerchhaus", 13, z - 1.25, z + 1.25, 7.3, 8.5, [(z - 0.7, 0.55, 7.6, 8.7), (z, 0.7, 7.6, 9.0), (z + 0.7, 0.55, 7.6, 8.7)], "segment", 0.95, 3.4, t=-0.45, stoff=S, ueber=0.15)
    h.dazu("bruestung", [h.bei(13, z - 1.1, 0.05), h.bei(13, z + 1.1, 0.05)], 3.95, "steindocken", S, 0.85, pfosten=0.0)
    # Seitengiebel über die ganze Haustiefe, Scheitel nahe der Straßenseite
    L0, L8 = h.lang(0), h.lang(8)
    G0 = [(0.0, 0.0), (0.0, 0.9), (0.25, 1.35), (0.7, 1.6), (1.15, 1.75), (1.55, 2.2), (1.9, 2.9), (2.3, 3.45), (2.3, 4.1), (2.7, 4.6), (3.7, 4.95), (4.7, 4.6), (5.1, 4.1), (5.1, 3.9), (L0, 3.8), (L0, 0.0)]
    G2 = [(0.0, 0.0), (0.0, 3.6), (2.8, 3.45), (3.3, 2.9), (3.8, 2.2), (4.3, 1.75), (5.2, 1.5), (5.7, 0.9), (5.7, 0.0)]
    h.dazu("giebelwand", 0, G0, K, [(2.8, 0.9, 1.0, 2.5), (4.6, 0.9, 1.0, 2.5), (7.2, 0.9, 1.0, 2.5)], y=8.3, kante=0.28, stein=S, kappe=((3.7, 4.95, "haube"),))
    h.dazu("giebelwand", 2, G2, K, [], y=8.3, kante=0.28, stein=S)
    h.dazu("giebelwand", 8, [(0.0, 0.0), (0.0, 3.8)] + [(L8 - x, y) for x, y in G0[:-2][::-1]], K, [(L8 - 2.8, 0.9, 1.0, 2.5), (L8 - 4.6, 0.9, 1.0, 2.5)], y=8.3, kante=0.28, stein=S, kappe=((L8 - 3.7, 4.95, "haube"),))
    h.dazu("giebelwand", 6, [(5.51 - x, y) for x, y in G2[::-1] if x < 5.6], K, [], y=8.3, kante=0.28, stein=S)
    for k, frei in ((9, [(2.2, 5.4)]), (11, [(m - 1.6, m + 1.6)]), (13, [(z - 1.4, z + 1.4)]), (0, [(1.8, 3.4), (6.1, 7.7)]), (2, [(2.5, 4.1)])):
        h.dazu("baenderung", k, 1.2, 8.0, 5, 0.24, S, 0.02, frei)
    h.dazu("eckquader", None, S)
    h.dazu("treppe", 11, m, 2.0, 1.7, 8, "vor", 0.0, S)
    for k, x in ((9, 2.4), (9, 4.6), (13, 0.9)):
        h.dazu("zwerchhaus", k, x - 0.4, x + 0.4, 9.7, 9.95, [(x, 0.4, 9.72, 9.92)], "dreieck", 0.35, 1.2, t=1.3, stoff="Schiefer", ueber=0.12, fern=False)
    return dict(dach="Schiefer", giebelstoff=K, rueckwand=K)


@V.haus("goe55", "ElaI", "414_5656")
def goe55(h):
    """Goetheallee 55, Villa Weigang, Gartenseite zum Elbufer. Foto Dresden, villa weigang.jpg von Nordwesten. ANNAHME: Ostseite und Straßenseite im Süden (Giebelform nach dem LoD2, Fensterachsen, Gesims). Malereien sind als ockerfarbene Felder angedeutet"""
    P, S, R_, D = "Putz#cdbb9a", "Stein#a18c6b", "Stein#87694f", "Dach#96432f"
    A = stil(P, [(1.8, 1.0, 2.6), (6.9, 0.8, 2.2)], sockel=1.7, stein=S, rahmen="Fensterdunkel", b=1.2, sockelstoff=R_, baender=[(1.65, 0.25, 0.1), (6.5, 0.22, 0.08)])
    h.traufen({(3, 5): 12.4, 9: 12.4, 12: 12.4})
    m = 5.65
    h.rundum(A, {0: [e(1.6, je={1: dict(art="-")})], (6, 8): "weg", 3: [], 4: [e(1.5), e(4.1)],
                 5: [e(1.2, je={0: dict(b=0.8, form="rund", fh=1.9), 1: dict(art="-")}), e(3.05, je={0: dict(b=1.3, form="korb"), 1: dict(b=1.1)}), e(m, je={0: dict(art="-"), 1: dict(b=0.95, drilling=True, b2=0.6, fh=2.3)})]})
    K = [(1.95, 0.0), (1.95, 1.3), (1.6, 1.45), (1.6, 2.3), (1.2, 2.45), (1.2, 3.2), (0.8, 3.7, -0.2), (0.75, 4.5), (0.4, 4.9, -0.2), (0.35, 5.5), (0.0, 6.0, 0.2)]
    h.dazu("giebelwand", 5, schweif(m, [(x, y * 1.32, *w) for x, y, *w in K]), P, [(m - 0.42, 0.6, 0.4, 2.3, "rund"), (m + 0.42, 0.6, 0.4, 2.3, "rund"), (m, 0.5, 3.9, 4.5, "rund")], y=11.6, first=(m, 7.0), tiefe=6.0, kante=0.26, stein=S, kappe=((m, 7.92, "zapfen"), (m - 1.8, 1.85, "kugel"), (m + 1.8, 1.85, "kugel")))
    h.dazu("giebelwand", 5, schweif(1.5, [(0.95, 0.0), (0.95, 1.6), (0.5, 2.1, -0.2), (0.45, 2.7), (0.0, 3.1, 0.2)]), S, [(1.5 - 0.38, 0.55, 0.3, 1.5, "rund"), (1.5 + 0.38, 0.55, 0.3, 1.5, "rund")], y=12.3, first=(1.5, 1.9), tiefe=3.5, kante=0.14, stein=S, kappe=((1.5, 3.1, "kugel"),))
    h.dazu("giebelwand", 5, [(0.0, 0.0), (3.6, 4.0), (5.8, 6.5), (8.8, 3.4), (11.6, 0.3), (11.6, 0.0)], D, [], y=12.4, t=0.35, kante=0.0, ersetzt=False)      # Dachfläche hinter den Schweifgiebeln
    h.dazu("steinfeld", 5, [(0.8, 1.6, 7.6, 10.0)], "Putz#b08d4a", 0.03)
    h.dazu("steinfeld", 5, [(0.0, 0.4, 1.6, 11.2), (2.0, 2.25, 1.6, 6.3), (3.75, 4.0, 1.6, 11.2)], S, 0.10)
    # Standerker mit Blechhaube, daneben Altan
    E_ = [h._pkt(5, 4.35, 0.0), h._pkt(5, 4.85, -1.25), h._pkt(5, 6.5, -1.25), h._pkt(5, 7.0, 0.0)]
    for a, b in zip(E_, E_[1:]):
        L = math.dist(a, b)
        h.front(a, b, {**A, "oben": 6.3, "reihen": [{**A["reihen"][0], "stoff": S}], "achsen": [e(L / 2, b=min(0.85, L - 0.4))] if L < 1.5 else [e(L * 0.27, b=0.65), e(L * 0.73, b=0.65)]})
    h.dazu("altan", E_, 6.35, None, S)
    h.dazu("dachstueck", [((*E_[0], 6.4), (*E_[1], 6.4), (*h._pkt(5, 5.3, -0.1), 7.2)), ((*E_[1], 6.4), (*E_[2], 6.4), (*h._pkt(5, 6.05, -0.1), 7.2)), ((*E_[1], 6.4), (*h._pkt(5, 6.05, -0.1), 7.2), (*h._pkt(5, 5.3, -0.1), 7.2)), ((*E_[2], 6.4), (*E_[3], 6.4), (*h._pkt(5, 6.05, -0.1), 7.2))], "Blech")
    h.dazu("platte", 5, 3.05, 1.8, 6.8, "mauer", 0.8)
    h.dazu("turm", (4991.2, -544.2), 1.9, 15.6, seiten=8, nach=305, reihen=[(2.8, 2.5, 0.8, "rund"), (7.7, 2.1, 0.75), (12.2, 1.8, 0.6, "rund")], wo=(305, 350, 260), helm=[(1.16, 0), (1.0, 0.14), (0.99, 0.5), (0.8, 0.95), (0.46, 1.3), (0.2, 1.6), (0.1, 2.1), (0.02, 3.1)], helmstoff="Blech", stoff=P, baender=[(1.65, 0.25, 0.1), (6.5, 0.3, 0.12), (11.2, 0.3, 0.12), (14.4, 0.35, 0.12)], spitze=1.6)
    h.front((4990.3, -543.5), (4989.5, -542.7), {**A, "oben": 12.46, "achsen": []})                     # Anschluss Turm an den Seitenflügel
    h.dazu("eckquader", (4, 5), S)
    h.dazu("bruestung", h.zug(0, 2), 2.5, "steindocken", S)
    h.dazu("kamin", h.bei(5, 3.6, 4.2), 13.5, 19.2, f=5)
    h.dazu("giebelwand", 11, [(0.0, 0.0), (4.7, 4.65), (8.9, 8.85), (13.2, 4.75), (16.62, 1.45), (16.62, 0.0)], P, [(x, 1.2, 0.05, 2.25) for x in (5.0, 8.34, 11.68, 14.6)] + [(8.9 - 0.75, 0.9, 4.1, 5.8), (8.9 + 0.75, 0.9, 4.1, 5.8), (8.9, 0.6, 6.7, 7.5, "rund")], y=7.65, stein=S, kante=0.24)
    h.dazu("steinfeld", 11, [(3.4, 14.4, 10.95, 11.17), (0.0, 0.45, 1.6, 7.6), (16.2, 16.65, 1.6, 8.9)], S, 0.10)
    return dict(dach=D, giebelstoff=P, ohnedach=(1,), ohnegiebel=(0, 1, 2), kranz_ohne=(9,), flachstoff="Dachbahn")



def kasten(h, f, x0, x1, t, A, oben, achsen, brust=None, stein="Sandstein"):
    """Vorbau mit drei Fronten vor der Front f, oben Terrasse"""
    E_ = [h._pkt(f, x0, 0.0), h._pkt(f, x0, -t), h._pkt(f, x1, -t), h._pkt(f, x1, 0.0)]
    for i, (a, b) in enumerate(zip(E_, E_[1:])):
        h.front(a, b, {**A, "oben": oben, "reihen": [w for w in A["reihen"] if w["y"] < oben - 2.0], "achsen": achsen if i == 1 else []})
    h.dazu("altan", E_, oben, brust, stein)


@V.haus("goe24", "E0a6", "414_5656")
def goe24(h):
    """Goetheallee 24, Villa Muttersegen. Foto Blasewitz Goetheallee 24.JPG von Norden. ANNAHME: Süd- und Ostseite. Die Malereien sind als ockerfarbene Felder angedeutet"""
    P, S, O, D = "Putz#cbbd98", "Stein#a0906c", "Putz#b39a62", "Dach#5e463c"
    A = stil(P, [(2.3, 0.9, 2.2), (7.7, 0.9, 2.1)], sockel=2.0, stein=S, rahmen="Fensterdunkel", b=1.1, sockelstoff="Stein#8a7a5c", baender=[(1.95, 0.2, 0.08)])
    h.traufen({(4, 5): 12.9}, sonst=11.6)
    L, m = h.lang(2), 5.4
    h.rundum(A, {(12, 14): "weg", (0, 1): "weg", 4: [e(1.7)], 5: [e(1.8), e(5.0)],
                 2: [e(1.7, je={0: dict(art="tuer", ab=2.2, bis=4.8, b=1.2, form="rund"), 1: dict(art="-")}), e(4.6, je={0: dict(b=0.9), 1: dict(b=1.0, fh=1.5, br=1.5)}), e(8.4, je={0: dict(b=2.7, form="korb", fh=3.0, br=0.1, teilung="drei"), 1: dict(b=3.1, fh=1.5, br=1.5, teilung="drei")})],
                 3: [e(2.2, je={0: dict(art="-"), 1: dict(b=0.8, form="rund", fh=2.0)}), e(4.4, je={0: dict(art="-"), 1: dict(b=0.8, form="rund", fh=2.0)}), e(8.0), e(11.0, je={1: dict(b=0.9)})]})
    h.dazu("giebelwand", 2, [(0.0, 0.0), (0.0, 3.6), (3.9, 7.7), (4.6, 8.35), (5.4, 8.6), (6.2, 8.35), (6.9, 7.7), (L, 1.5), (L, 0.0)], P, [(m - 0.5, 0.75, 2.6, 4.5, "rund"), (m + 0.5, 0.75, 2.6, 4.5, "rund")], y=11.6, kante=0.2, stein=S, kappe=((m, 8.6, "zapfen"),))
    h.dazu("ortgang", 2, [(0.0, 3.6), (4.4, 8.4), (6.4, 8.4), (L, 1.5)], 0.35, y=11.6, stoff=D, holz="Stein#a0906c", seite=0.2)
    h.dazu("laube", 2, m - 1.35, m + 1.35, 13.9, 0.9, 0.95, 2, "docken", "Holzrot", None, fern=False)
    h.dazu("arkade", 2, 6.2, L - 0.05, 2.3, 7.6, 3.7, 1, stoff=P, saeulen=S, kaempfer=5.1, brust="steindocken", oben="steindocken", unterbau="Stein#8a7a5c", dick=0.5, pfeiler=0.7)
    # Terrasse vor der östlichen Hälfte, Treppe vor der Loggia
    h.dazu("podest", 2, -2.7, 6.12, 5.8, 2.25, "Stein#8a7a5c", S)
    h.dazu("bruestung", [h._pkt(2, -2.55, -1.8), h._pkt(2, -2.55, -5.65), h._pkt(2, 5.97, -5.65)], 2.25, "steindocken", S)
    h.dazu("treppe", 2, 6.2, 1.7, 2.25, 12, "rechts", 3.95, S)
    h.dazu("steinfeld", 2, [(1.6, 2.7, 11.2, 12.6), (4.2, 6.6, 16.6, 17.2), (8.2, 9.2, 12.0, 13.2)], O, 0.03)
    h.dazu("turm", (4721.2, -621.3), 2.3, 15.8, seiten=8, nach=28, reihen=[(3.1, 2.1, 0.95, "rund"), (7.4, 2.2, 0.8), (11.6, 2.2, 0.85)], wo=(28, 73, 343, 118), stoff=P, stein=S, helmstoff="Blech",
           helm=[(1.14, 0), (0.98, 0.12), (0.99, 0.45), (0.84, 0.85), (0.5, 1.15), (0.2, 1.4), (0.09, 1.9), (0.02, 3.0)], baender=[(1.95, 0.25, 0.12), (6.2, 0.3, 0.12), (10.6, 0.3, 0.12)], spitze=1.4)
    # Fachwerk am Seitenflügel
    HZ = "Holzrot"
    for f in (4, 5):
        b = h.lang(f)
        h.dazu("steinfeld", f, [(0.0, b, 7.3, 7.55), (0.0, b, 12.0, 12.25), (0.0, b, 9.1, 9.25), (0.0, b, 10.9, 11.05)] + [(x - 0.09, x + 0.09, 7.5, 12.0) for x in ([0.1, 0.9, 2.5, b - 0.1] if f == 4 else [0.1, 1.0, 2.6, 3.4, 4.2, 5.8, b - 0.1])], HZ, 0.05)
    h.dazu("eckquader", (3,), S)
    h.dazu("kamin", h.bei(3, 6.5, 2.6), 14.0, 19.6, f=3)
    return dict(dach=D, giebelstoff=P, ohnegiebel=(1,), kranz_ohne=(2,), auch_weg=("D6mo",))


@V.haus("goe23", "Bgye", "414_5656")
def goe23(h):
    """Goetheallee 23. Foto Goetheallee23schräg.jpg von Süden. ANNAHME: Nord- und Ostseite; Seitenflügel im Westen mit schlichtem Fachwerk. Der Jugendstilschmuck ist als glatte Felder gebaut"""
    P, S, D = "Putz#c9c0a9", "Stein#aa9a78", "Dach#95482f"
    A = stil(P, [(2.0, 0.9, 2.4), (7.2, 0.8, 2.4), (12.0, 0.8, 1.6)], sockel=1.7, stein=S, rahmen="Fensterweiss", b=1.25, sockelstoff=S, baender=[(1.65, 0.2, 0.08)])
    h.traufen({(11, 12): 14.4, 13: 7.2, 14: 7.2, (1, 3): 7.1, (6, 8): 3.1}, sonst=12.3)
    G = (h.bei(10, 0.0), h.bei(10, 4.24))
    W = 10.2
    F = (h._pkt(10, 0.0, 0.0), h._pkt(10, W, 0.0))
    n = h.lang(12) / 2
    drei = dict(teilung="drei")
    h.rundum(A, {10: [e(2.3, je={0: dict(b=1.3), 1: dict(b=1.7, **drei), 2: dict(art="-")})], 11: [], 13: [],
                 12: [e(n, je={0: dict(b=2.2, br=0.6, fh=2.4, **drei), 1: dict(b=2.5, form="korb", fh=2.7, **drei), 2: dict(b=2.5, fh=1.5, **drei)})],
                 14: [e(3.0, je={0: dict(art="loggia", o=1, bb=4.0, ab=0.3, bis=4.2, bogen="rund", b=1.2, platte=0), 1: dict(art="-")})],
                 15: None, 7: [d(2.0)], 8: None, 5: [e(2.0), e(5.2), e(8.6)]})
    h.front(h._pkt(14, 0.0, 1.55), h._pkt(14, 5.99, 1.55), {**A, "oben": 12.36, "achsen": [e(x, je={0: dict(art="-"), 2: dict(art="-")}) for x in (1.9, 4.4)]})
    stufe(h, A, 8, (0.0, 1.99, 3.1, []), (1.99, 3.7, 12.3, []))
    stufe(h, A, 15, (0.0, 1.55, 7.2, []), (1.55, 8.13, 12.3, [e(3.05), e(5.25)]))
    m = W / 2
    h.dazu("giebelwand", F, schweif(m, [(m, 0.0), (m, 2.3), (4.7, 2.9, 0.2), (3.1, 4.3, -0.22), (2.3, 6.2, -0.05), (1.5, 7.2, -0.2), (1.55, 7.9, 0.15), (1.1, 8.6, 0.2), (0.35, 9.9, -0.2), (0.0, 10.0)], 6), P,
           [(2.9, 2.5, 0.4, 2.0), (m, 1.5, 4.4, 5.8)], y=12.3, first=(m, 8.4), tiefe=9.0, kante=0.2, stein=S, kappe=((m, 10.0, "zapfen"), (0.35, 2.7, "kugel"), (W - 0.35, 2.7, "kugel")))
    h.dazu("steinfeld", F, [(m - 0.6, m + 0.6, 19.7, 20.9)], S, 0.06)
    h.dazu("steinfeld", 12, [(n - 1.25, n + 1.25, 6.0, 7.5), (n - 1.4, n + 1.4, 10.9, 12.4), (0.0, 0.6, 1.7, 13.4), (2 * n - 0.6, 2 * n, 1.7, 13.4)], S, 0.10)
    h.dazu("zwerchhaus", 12, 0.0, 2 * n, 14.35, 14.4, [], "walm", 1.9, 3.0, dach="Blech", ueber=0.35)
    h.dazu("altan", [h.bei(13, 0.0), h.bei(14, 0.0), h._pkt(14, 5.99, 0.0), h.bei(15, 1.7)], 7.2, "gitter", S)
    h.dazu("bruestung", [h.bei(14, 1.0, 0.1), h.bei(14, 5.0, 0.1)], 2.3, "gitter", S, 0.85, pfosten=0.0)
    h.dazu("zwerchhaus", 5, 5.2, 8.6, 11.9, 13.9, [(6.9, 2.0, 12.4, 13.6)], "walm", 2.4, 3.5, t=0.0, stoff=P, ueber=0.45, stein="Holzrot")
    h.dazu("treppe", 7, 2.0, 1.8, 1.7, 9, "rechts", 0.0, S)
    h.dazu("dachgaube", (h._pkt(14, 0.0, 1.55), h._pkt(14, 5.99, 1.55)), 3.4, 13.2)
    h.dazu("eckquader", (10,), S)
    h.dazu("knauf", h.bei(F, m, 0.2), 22.2, 1.9)
    return dict(dach=D, giebelstoff=P, ohnedach=(1,), ohnegiebel=(1,), teiltraufe={1: 12.3}, rueckwand=P, kranz_ohne=(8, 10, 11, 12, 13, 14, *range(15, 23), 0),
                kranz_dazu=[(12.3, [h._pkt(14, 0.4, 1.55), h.bei(15, 1.55)] + [h.f(i)[1] for i in (*range(15, 23), 0)]), (12.3, [h.bei(8, 1.99), h.f(8)[1]])])


@V.haus("goe20", "DanV", "414_5656")
def goe20(h):
    """Goetheallee 20. Foto Goetheallee 20 Dresden.JPG von Norden. ANNAHME: Ost-, West- und Südseite"""
    P, S, D, LA = "Putz#c3c5c2", "Stein#b3b2aa", "Dach#5d4a42", "Glatt#46504a"
    A = stil(P, [(2.2, 0.8, 2.3), (6.9, 0.8, 2.1)], sockel=2.0, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=P, baender=[(1.95, 0.2, 0.1), (6.2, 0.2, 0.07)])
    h.traufen({(15, 19): 4.4}, sonst=10.6)
    a, b = h.bei(20, 4.8), h.bei(14, 3.0)
    h.rundum(A, {(22, 24): "weg", 0: "weg", (1, 4): "weg", 14: None, 20: None, 5: [e(3.2)], 6: [], 7: [e(1.2, je={1: dict(art="-")}), e(3.4, je={0: dict(art="-")})], 9: [], 12: [], 13: [], (15, 19): dict(achsen=[], oben=4.46), 21: [e(2.2)]})
    N = {**A, "oben": 4.46, "reihen": A["reihen"][:1]}
    h.front(h.bei(20, 0.0), a, {**N, "achsen": [e(2.4, je={0: dict(fh=1.4)})]})
    h.front(a, h.f(20)[1], {**A, "oben": 10.66, "achsen": [e(x) for x in (1.8, 4.6, 7.4, 10.4)]})
    h.front(h.f(14)[0], b, {**A, "oben": 10.66, "achsen": [e(1.5)]})
    h.front(b, h.f(14)[1], {**N, "achsen": []})
    h.front(b, a, {**A, "oben": 10.66, "achsen": [e(x, je={0: dict(art="-")}) for x in (2.5, 6.0, 9.5, 13.0)]})
    h.dazu("turm", (4611.4, -699.6), 4.12, 11.9, seiten=16, nach=16, reihen=[(0.6, 0.9, 0.7, "rund"), (3.2, 2.5, 1.15, "korb"), (7.6, 2.2, 1.15), (10.75, 0.6, 1.1, "segment")], wo=(16, 61, 331, 286, 106), stoff=P, stein=S, helmstoff=D,
           helm=[(1.13, 0), (0.86, 0.28), (0.02, 1.4)], baender=[(1.95, 0.25, 0.12), (6.2, 0.3, 0.1), (10.3, 0.35, 0.22)], spitze=0.5)
    for f, x, y0, y1 in ((5, 3.2, 3.0, 5.3), (5, 3.2, 7.7, 9.8), (21, 2.2, 3.0, 5.3), (21, 2.2, 7.7, 9.8), (7, 3.4, 7.7, 9.8)):
        h.dazu("steinfeld", f, [(x - 1.35, x - 0.8, y0, y1), (x + 0.8, x + 1.35, y0, y1)], LA, 0.05)
    kasten(h, 7, 2.0, 5.1, 1.4, A, 5.3, [e(1.55, je={0: dict(art="tuer", ab=1.5, bis=4.6, b=1.7, form="rund")})], "steindocken", S)
    h.dazu("treppe", 7, 3.55, 2.6, 1.5, 8, "vor", 1.4, S)
    for f, x in ((7, 2.6), (5, 2.4)):
        h.dazu("zwerchhaus", f, x - 0.6, x + 0.6, 11.3, 12.5, [(x, 0.8, 11.4, 12.4)], "walm", 0.8, 2.4, t=0.9, stoff=P, ueber=0.2)
    # Luftbild 2025: Walmdach über dem Hauptbau, der niedrige Anbau an der Südseite trägt eine Terrasse
    dachkasten(h, 20, 4.8, 17.1, 0.0, 17.1, [(-0.6, 10.75), (0.4, 11.5), (6.1, 18.2)], D)
    dachkasten(h, 20, 4.3, 15.3, 11.5, 22.0, [(-0.6, 10.75), (0.4, 11.5), (5.2, 16.2)], D)
    h.dazu("altan", [b] + list(h.zug(15, 19)) + [a], 4.46, "steindocken", S)
    return dict(dach=D, giebelstoff=P, rueckwand=P, kranz_ohne=(0, 1, 2, 3, 4, 14, 20, 22, 23, 24) + tuple(range(15, 20)), kranz_dazu=[(10.6, [a, h.f(20)[1]]), (10.6, [h.f(14)[0], b]), (10.6, [b, a])], ohnedach=(0,), ohnegiebel=(0,), flachstoff="Dachbahn")


@V.haus("goe14", "Egf3", "414_5656")
def goe14(h):
    """Goetheallee 14, Villa Jacoby. Foto Goetheallee 14 Dresden.JPG von Nordosten. ANNAHME: Süd- und Westseite, Lage der Freitreppe"""
    P, S, D = "Putz#c4a675", "Stein#b09a70", "Dach#8d4f3d"
    A = stil(P, [(2.2, 0.8, 2.3), (7.0, 0.7, 2.0)], sockel=1.9, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(1.85, 0.2, 0.1), (6.3, 0.2, 0.07)])
    h.traufen({(9, 10): 8.9, (12, 13): 3.8, (15, 17): 13.0}, sonst=11.3)
    h.rundum(A, {(19, 21): "weg", (0, 1): "weg", 2: [e(1.3, b=0.9)], 3: [], 4: [e(1.3), e(3.6)], 5: [], 6: [], 7: [e(1.2)], 18: [e(2.6)], 17: [], 15: [], 16: [e(2.0)], 14: None, 11: None, 12: [], 13: [e(1.6, je={0: dict(fh=1.2)}), e(3.5, je={0: dict(fh=1.2)}), e(5.4, je={0: dict(fh=1.2)})]})
    aus = dict(art="-")
    stufe(h, A, 11, (0.0, 2.02, 8.9, [e(1.0)]), (2.02, 9.56, 11.3, [e(1.0, je={0: aus}), e(3.0), e(5.9)]))
    stufe(h, A, 14, (0.0, 1.24, 3.8, []), (1.24, 7.66, 11.3, [e(0.8, je={0: aus}), e(3.96)]))
    c = (4272.95, -785.8)
    h.dazu("turm", c, 2.5, 7.1, seiten=8, nach=17, reihen=[(2.9, 2.3, 1.0)], wo=(17, 62, 107), stoff=P, stein=S, helm=None, baender=[(1.85, 0.25, 0.12), (6.2, 0.3, 0.12)])
    h.dazu("turm", c, 1.45, 14.0, seiten=8, nach=17, y0=7.1, kragen=0.05, reihen=[(7.5, 2.5, 0.8), (11.6, 1.9, 0.8)], wo=(17, 62, 107, 152), stoff=P, stein=S, helm=None)
    # offene Loggien: Pfeiler, Brüstungen und Stürze auf den acht Ecken
    k = 2.42 / math.cos(math.pi / 8)
    E_ = [(c[0] + k * math.sin(math.radians(w)), c[1] - k * math.cos(math.radians(w))) for w in (17 + 22.5 - i * 45 for i in range(8))]
    for a, b in [w for i, w in enumerate(zip(E_, E_[1:] + E_[:1])) if i in (0, 5, 6, 7)]:
        l = math.dist(a, b)
        h.dazu("steinfeld", (a, b), [(0.0, l, 9.9, 10.4), (0.0, l, 13.5, 14.6)], P, 0.02, fern=False)
        h.dazu("bruestung", [a, b], 7.15, "steindocken", S, 0.95, pfosten=0.0, fern=False)
        h.dazu("bruestung", [a, b], 11.3, "steindocken", S, 0.8, pfosten=0.0, fern=False)
    for i in (0, 1, 5, 6, 7):
        a, b = E_[i], E_[(i + 1) % 8]
        h.dazu("steinfeld", ((a[0] * 0.93 + c[0] * 0.07, a[1] * 0.93 + c[1] * 0.07), (b[0] * 0.93 + c[0] * 0.07, b[1] * 0.93 + c[1] * 0.07)), [(-0.17, 0.17, 7.1, 14.55)], P, 0.34)
    h.dazu("turm", c, 2.4, 14.9, seiten=8, nach=17, y0=14.5, kragen=0.02, reihen=[], stoff=P, stein=S, helmstoff="Blech", helm=[(1.18, 0), (0.9, 0.2), (0.8, 0.6), (0.58, 0.95), (0.3, 1.15), (0.27, 1.45), (0.3, 1.5), (0.12, 1.75), (0.02, 2.2)], spitze=0.8)
    h.dazu("turm", c, 2.4, 11.35, seiten=8, nach=17, y0=10.25, kragen=0.02, reihen=[], stoff=P, stein=S, helm=None)
    for f, x, b in ((14, 4.6, 3.0),):
        h.dazu("zwerchhaus", f, x - b / 2, x + b / 2, 12.0, 13.8, [(x - b / 3, 0.8, 12.4, 13.6), (x, 0.8, 12.4, 13.6), (x + b / 3, 0.8, 12.4, 13.6)], "walm", 0.9, 1.6, t=1.0, stoff=P, ueber=0.25, rahmen="Fensterweiss")
    h.dazu("treppe", 7, 0.4, 1.6, 2.1, 12, "rechts", 0.0, S)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(5,), ohnegiebel=(2, 3, 4, 5), flachstoff="Dachbahn", kranz_ohne=(9, 10, 11, 14, (h.f(11)[1], h.bei(14, 1.24))),
                kranz_dazu=[(11.3, [h.bei(11, 2.02), h.f(11)[1], h.bei(14, 1.24), h.f(14)[1]]), (8.9, [h.f(9)[0], h.f(9)[1], h.f(10)[1], h.bei(11, 2.02)])])


@V.haus("vog4", "DbT9", "414_5656")
def vog4(h):
    """Vogesenweg 4. Foto Villa Vogesenweg 4 Dresden.JPG von Osten. ANNAHME: Nord-, West- und Südseite. Das LoD2 führt am Giebel die Höhe des Baums davor, der Giebel folgt dem Foto. Bauplastik als glatter Stein"""
    P, S, D, HZ = "Putz#c2ad6e", "Stein#aa9c7c", "Dach#54423a", "Holzdunkel"
    A = stil(P, [(2.9, 0.9, 2.2), (7.3, 0.9, 1.9)], sockel=2.6, stein=S, rahmen="Fensterdunkel", b=1.1, sockelstoff="Quaderstein", baender=[(2.55, 0.2, 0.1)])
    h.traufen({(16, 19): 10.8, (9, 10): 11.7, (11, 13): 12.6, 14: 11.6}, sonst=8.6)
    L = h.lang(18)
    m = L / 2
    h.rundum(A, {18: [e(1.75, je={0: dict(art="loggia", o=1, bb=2.0, ab=0.3, bis=3.5, bogen="rund", b=1.1, platte=0), 1: dict(art="-")}), e(4.7, je={0: dict(b=1.5), 1: dict(b=2.0)})], 17: [], 19: [e(1.3, b=0.8)],
                 20: [e(2.0, je={0: dict(b=2.8, form="rund", br=0.1, fh=3.0, teilung="drei"), 1: dict(art="-")})], 21: [], 22: [e(1.1, b=0.9)], (1, 3): [], 5: [], 7: [], 8: [], 9: [], 10: [], 11: [], 13: [], 14: []})
    K = [(0.0, 0.0), (m - 1.0, 5.0), (m + 1.0, 5.0), (L, 0.0)]
    h.dazu("giebelwand", 18, K, P, [(m, 2.3, 1.0, 2.9)], y=10.8, first=(m, 6.2), tiefe=8.0, kante=0.05, stein=HZ, holz=HZ, balkenbreit=0.2,
           fach=[(0.0, 0.12, L, 0.12, 0.26), (1.0, 0.95, L - 1.0, 0.95), (1.9, 3.05, L - 1.9, 3.05, 0.22), (m - 1.25, 0.1, m - 1.25, 4.4), (m + 1.25, 0.1, m + 1.25, 4.4), (0.5, 0.2, m - 1.3, 2.9), (L - 0.5, 0.2, m + 1.3, 2.9), (1.3, 1.6, m - 1.3, 0.2), (L - 1.3, 1.6, m + 1.3, 0.2), (m, 3.0, m, 5.0), (m - 1.2, 3.1, m - 0.1, 4.8), (m + 1.2, 3.1, m + 0.1, 4.8)])
    h.dazu("ortgang", 18, K, 0.9, y=10.8, stoff=D, holz=HZ, seite=0.7)
    h.dazu("dachstueck", [((*h._pkt(18, m - 1.35, -0.95), 15.45), (*h._pkt(18, m + 1.35, -0.95), 15.45), (*h._pkt(18, m, 1.2), 17.05)),
                         ((*h._pkt(18, 0.0, 8.0), 10.8), (*h._pkt(18, 0.0, 10.5), 10.8), (*h._pkt(18, m, 7.9), 17.0)), ((*h._pkt(18, L, 8.0), 10.8), (*h._pkt(18, L, 10.5), 10.8), (*h._pkt(18, m, 7.9), 17.0)),
                         ((*h._pkt(18, 0.0, 10.5), 10.8), (*h._pkt(18, L, 10.5), 10.8), (*h._pkt(18, m, 7.9), 17.0))], D)
    h.dazu("turm", h.bei(18, 0.15, 0.15), 1.15, 11.2, seiten=8, nach=122, y0=7.9, kragen=1.5, reihen=[(8.6, 1.7, 0.6)], wo=(122, 167, 212), stoff=S, stein=S, helmstoff=S, helm=[(1.12, 0), (0.95, 0.15), (0.75, 0.5), (0.3, 0.8), (0.02, 0.9)], spitze=0.3)
    h.dazu("zwerchhaus", 16, 0.0, 5.39, 10.75, 10.8, [], "walm", 3.4, 5.0, dach=D, ueber=0.4)
    for x0, x1, y in ((0.0, 1.65, 11.5), (14.24, 15.96, 10.8)):              # Seitenwände der höheren Teile über der Traufe der Südwestseite
        tafel(h, 15, x0, x1, 8.6, y, P, kante=0.0, dicke=0.1)
    # Terrasse, Balkon und Giebelgaube rechts
    h.dazu("podest", 20, 0.0, 4.0, 2.6, 2.8, "Quaderstein")
    h.dazu("bruestung", [h._pkt(20, 0.05, -2.5), h._pkt(20, 3.95, -2.5), h._pkt(20, 3.95, 0.0)], 2.8, "steindocken", S)
    h.dazu("bruestung", [h._pkt(18, 0.4, -0.12), h._pkt(18, 3.1, -0.12)], 2.8, "mauer", S, 0.9)
    h.dazu("laube", 20, 0.5, 3.5, 7.0, 1.1, 2.5, 2, "docken", HZ, ("pult", D, 0.5))
    h.dazu("zwerchhaus", 20, 0.6, 3.4, 8.5, 9.9, [(2.0, 1.6, 7.3, 9.6)], "dreieck", 1.9, 4.0, stoff=HZ, ueber=0.45, stein=HZ)
    h.dazu("eckquader", (18,), S)
    h.dazu("kamin", h.bei(20, 2.0, 4.6), 9.9, 16.4, f=20)
    return dict(dach=D, giebelstoff=P, ohnedach=(1, 4), ohnegiebel=(1, 4), teiltraufe={4: 10.76}, kranz_ohne=(17, 18, 20), rueckwand=P)


@V.haus("reg1", "GViG", "416_5656")
def reg1(h):
    """Regerstraße 1. Foto Regerstraße 1 03-2013.jpg von Westen. ANNAHME: Nord-, Ost- und Südseite"""
    K, S, D, HZ = "Klinker#8d7755", "Stein#a89b80", "Dach#7a4238", "Holzdunkel"
    A = stil(K, [(2.3, 0.9, 2.6)], sockel=1.9, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=K, baender=[(1.85, 0.22, 0.08), (6.6, 0.18, 0.06)])
    h.traufen({(12, 13): 6.4, 0: 6.4}, sonst=7.9)
    h.rundum(A, {1: [e(1.6), e(4.6)], 2: [e(2.6), e(7.4)], 3: [e(3.2)], 4: [e(1.2, b=0.9)], 5: [], 6: [e(2.3, b=1.9, form="korb", teilung="drei")], 7: [e(2.3, b=1.9, form="korb", teilung="drei"), e(5.9)], 11: []})
    c = h.bei(6, 2.3, 2.3)
    h.dazu("turm", c, 2.32, 10.9, seiten=4, nach=319, y0=7.75, kragen=0.05, reihen=[(8.6, 1.5, 2.2)], stoff="Putz#b9b2a0", stein=HZ, rahmen="Fensterdunkel", helmstoff=D, helm=[(1.2, 0), (0.98, 0.3), (0.02, 3.3)], spitze=1.5)
    k = 2.32
    n = [math.radians(w) for w in (319, 229, 139, 49)]
    for w in n:
        u, t = np.array([math.sin(w), -math.cos(w)]), np.array([-math.sin(w - math.pi / 2), math.cos(w - math.pi / 2)]) * -1
        a, b = np.array(c) + u * k + t * k, np.array(c) + u * k - t * k
        if (b - a) @ np.array([u[1], -u[0]]) < 0:
            a, b = b, a
        h.dazu("steinfeld", (tuple(a), tuple(b)), [(0.0, 2 * k, 7.75, 8.0), (0.0, 2 * k, 10.4, 10.65), (0.0, 1.2, 8.45, 8.58), (2 * k - 1.2, 2 * k, 8.45, 8.58)] + [(x - 0.1, x + 0.1, 7.9, 10.5) for x in (0.1, 0.65, 1.15, 2 * k - 1.15, 2 * k - 0.65, 2 * k - 0.1)], HZ, 0.05)
    h.dazu("zwerchhaus", 7, 4.7, 7.17, 7.8, 7.85, [], "walm", 1.9, 4.6, dach=D, ueber=0.3)
    h.dazu("zwerchhaus", 2, 3.9, 7.1, 8.1, 10.1, [(4.9, 0.9, 8.3, 9.9), (6.1, 0.9, 8.3, 9.9)], "walm", 1.8, 3.4, t=0.5, stoff=HZ, ueber=0.5, stein=HZ)
    h.dazu("laube", 2, 4.1, 6.9, 8.1, 0.25, 2.0, 2, "docken", HZ, None, kragen=False, fern=False)
    for f, x in ((3, 2.6),):
        h.dazu("zwerchhaus", f, x - 0.55, x + 0.55, 9.5, 10.6, [(x, 0.75, 9.6, 10.5)], "walm", 0.9, 2.0, t=1.3, stoff=HZ, ueber=0.25, stein=HZ)
    h.dazu("eckquader", (1, 2, 3, 6, 7), S)
    h.dazu("kamin", h.bei(2, 8.0, 5.4), 10.9, 16.9, f=2)
    return dict(dach=D, giebelstoff=K, ohnedach=(1,), ohnegiebel=(1,), dachmin={3: 6.4}, rueckwand=K)


@V.haus("gau2", "Hvvq", "416_5656")
def gau2(h):
    """Gautschweg 2. Foto Gautschweg 2 08-2012.jpg von Süden. ANNAHME: Nord- und Ostseite"""
    P, S, D, CU = "Putz#c4bd9f", "Stein#b0a888", "Dach#8e4c39", "Glatt#76a090"
    A = stil(P, [(2.2, 0.8, 2.4), (6.6, 0.8, 2.2)], sockel=1.8, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(1.75, 0.18, 0.08)])
    h.traufen({}, sonst=10.7)
    h.rundum(A, {(10, 13): "weg", 9: [e(2.3)], 8: [e(2.6)], 7: [], 6: [e(1.6), e(4.4, je={1: dict(b=0.9)}), e(6.6, je={1: dict(b=0.9)}), e(10.2, je={0: dict(art="tuer", ab=2.2, bis=5.0, b=1.4), 1: dict(b=2.4, teilung="drei")})], 14: [e(1.8)], 15: [], 16: [], (0, 4): [], (18, 19): []})
    h.dazu("turm", (5280.6, -324.7), 3.92, 10.7, seiten=16, nach=142, reihen=[(3.0, 2.4, 1.1), (7.4, 2.2, 1.1)], wo=(187, 142, 97), stoff=P, stein=S, rahmen="Fensterweiss", helmstoff=CU, sockel=True, baender=[(1.75, 0.2, 0.1), (6.0, 0.25, 0.08)],
           helm=[(1.08, 0), (1.05, 0.06), (1.01, 0.28), (0.88, 0.58), (0.62, 0.8), (0.32, 0.92), (0.02, 0.96)], spitze=0.0)
    h.dazu("steinfeld", 8, [(1.95, 3.25, 7.4, 9.6)], "Glatt#3f6a58", 0.08)
    h.dazu("steinfeld", 9, [(1.65, 2.95, 7.4, 9.6)], "Glatt#3f6a58", 0.08)
    h.dazu("laube", 6, 8.5, 11.8, 2.2, 2.0, 3.0, 1, None, P, ("flach", S, 0.3), pfosten=0.45, buege=0.6, kragen=False, unterbau=S)
    h.dazu("treppe", 6, 10.2, 2.0, 2.2, 12, "vor", 2.0, S)
    for f, x, b in ((9, 1.2, 1.1), (9, 3.6, 1.1), (14, 1.7, 1.1)):
        h.dazu("zwerchhaus", f, x - b / 2, x + b / 2, 11.3, 12.7, [(x, 0.7, 11.6, 12.7, "rund")], "segment", 0.45, 2.4, t=0.2, stoff=S, ueber=0.1)
    for f, x, b in ((8, 2.6, 2.4), (6, 5.2, 2.6)):
        h.dazu("zwerchhaus", f, x - b / 2, x + b / 2, 11.3, 13.0, [(x - b / 4, 0.8, 11.6, 12.8), (x + b / 4, 0.8, 11.6, 12.8)], "pult", 0.4, 2.4, t=0.3, stoff=P, ueber=0.15)
    h.dazu("kamin", (5276.6, -329.1), 17.8, 19.9, b=2.4, t=1.8, stoff=CU, f=9, kopf=CU)
    h.dazu("kamin", h.bei(6, 5.0, 4.6), 14.5, 18.6, f=6)
    return dict(dach=D, giebelstoff=P)


@V.haus("hb3", "Efri", "416_5656")
def hb3(h):
    """Hans-Böhm-Straße 3. Foto Hans-Böhm-Straße 3 09-2012.jpg von Westen. ANNAHME: Süd- und Ostseite"""
    P, S = "Putz#c6c2b0", "Stein#bcb6a2"
    A = stil(P, [(1.6, 0.8, 2.1), (5.6, 0.8, 2.1)], sockel=1.3, stein=S, rahmen="Fensterdunkel", b=1.1, sockelstoff=S, baender=[(1.25, 0.18, 0.08), (5.1, 0.18, 0.06)])
    h.traufen({}, sonst=9.4)
    rund = dict(form="rund")
    h.rundum(A, {0: [e(0.9, b=0.8)], 1: [], 3: [], 5: [], 7: [], 8: [], 2: [e(1.3, b=1.3, form="korb")], 6: [e(1.42, b=1.4, form="korb")],
                 4: [e(1.7, je={0: rund, 1: rund}), e(4.3, je={0: rund, 1: rund}), e(7.6, je={0: dict(art="tuer", ab=1.2, bis=4.2, b=1.5), 1: dict(art="-")}), e(10.6, je={0: rund, 1: rund})],
                 9: [e(x, je={1: dict(form="segment")}) for x in (2.6, 5.4, 8.3, 11.0, 13.6)]})
    GI = ((2, (h.bei(0, 0.0), h.bei(4, 0.3))), (6, (h.bei(4, 11.9), h.bei(8, 1.54))))
    for f, F in GI:
        L = h.lang(F)
        m = L / 2 if f == 6 else L / 2 + 0.2
        w = min(m, L - m) - 0.02
        h.dazu("giebelwand", F, schweif(m, [(w, 0.0), (w, 0.5), (w - 0.25, 0.9), (0.85, 4.5, -0.05), (0.85, 4.9), (0.0, 5.75, 0.24)], 6), P, [(m - 0.4, 0.7, 0.35, 2.3), (m + 0.4, 0.7, 0.35, 2.3), (m, 0.5, 3.4, 3.9, "auge")], y=9.4, first=(m, 5.1), tiefe=4.5, kante=0.16, stein=S)
        h.dazu("altan", h.zug(f - 1, f + 1), 9.4, "gitter", S)
        h.dazu("steinfeld", f, [(0.0, 0.3, 1.3, 9.0), (h.lang(f) - 0.3, h.lang(f), 1.3, 9.0), (0.45, h.lang(f) - 0.45, 5.3, 6.1), (0.45, h.lang(f) - 0.45, 1.5, 2.2)], S, 0.06)
    h.dazu("erker", *h.f(4), 7.6, 2.6, 4.9, 8.4, [(5.7, 7.7)], S, 1.0, "Schiefer", "Fensterdunkel", S)
    for x in (6.45, 8.75):
        h.dazu("kamin", h._pkt(4, x, -0.8), 0.0, 4.75, 0.36, 0.36, S, 4, S)
    h.dazu("treppe", 4, 7.6, 1.8, 1.2, 6, "vor", 0.0, S)
    b = 5.4
    h.dazu("giebelwand", 9, schweif(b, [(1.6, 0.0), (1.6, 0.5), (1.3, 0.9), (0.6, 3.7, -0.05), (0.6, 4.0), (0.0, 4.6, 0.24)], 6), P, [(b, 0.9, 0.9, 2.5)], y=9.4, first=(b, 3.9), tiefe=4.0, kante=0.16, stein=S)
    for f, x in ((9, 2.4), (9, 9.0), (9, 11.6), (9, 14.0), (4, 2.6), (4, 5.2), (4, 7.6), (4, 9.8)):
        h.dazu("zwerchhaus", f, x - 0.65, x + 0.65, 9.7, 11.8, [(x, 0.8, 10.0, 11.6)], "dreieck", 0.55, 2.4, t=0.12 if f == 9 else -0.12, stoff=S, ueber=0.12, rahmen="Fensterweiss")
    # Schieferflächen der Mansarde, im LoD2 senkrecht: vorn hinter den Giebeln durchlaufend, hinten über die ganze Länge
    Z = (h.bei(0, 0.0), h.bei(8, 1.54))
    for f, x0, x1, xa, xb, t in ((Z, 0.0, h.lang(Z), 2.3, h.lang(Z) - 2.1, 0.12), (10, 0.0, h.lang(10), 2.8, 18.8, 0.0)):
        a, c, u, o = h.bei(f, x0, t), h.bei(f, x1, t), h.bei(f, xb, t + 0.05), h.bei(f, xa, t + 0.05)
        h.dazu("dachstueck", [((*a, 9.5), (*c, 9.5), (*u, 15.42)), ((*a, 9.5), (*u, 15.42), (*o, 15.42))], "Schiefer")
    h.dazu("eckquader", (9,), S)
    return dict(dach="Schiefer", giebelstoff="Schiefer", flachstoff="Dachbahn", kranz_ohne=(1, 2, 3, 5, 6, 7), ohnegiebel=(0,), kranz_dazu=[(9.4, [h.bei(9, 0.0), h.bei(9, b - 1.6)]), (9.4, [h.bei(9, b + 1.6), h.f(9)[1]])], dachloch=[(F, 0.0, h.lang(F), 0.0) for _, F in GI])


@V.haus("goe47", "ERYv", "414_5656")
def goe47(h):
    """Goetheallee 47, Villa Dittmayer. Foto Villa Dittmayer Goetheallee 47 Dresden 2.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite, Eingang im kleinen Vorbau der Nordwestseite"""
    P, S, K, D = "Putz#b4c1ac", "Stein#c4c2b2", "Putz#cbc7b6", "Dach#9c5a3c"
    A = stil(P, [(0.0, 0.45, 0.8, dict(form="gerade")), (1.55, 1.0, 2.2, dict(form="segment"))], sockel=0.2, eg=K, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S, baender=[(1.5, 0.2, 0.1)])
    h.traufen({0: 5.8, (12, 13): 5.8, (14, 17): 5.8, (18, 19): 5.8, 20: 5.8, 24: 5.8})
    h.rundum(A, {13: [e(2.0), e(4.1)], (14, 17): "weg", 18: [e(1.3), e(3.4)], 4: [e(0.9, je={0: dict(art="tuer", ab=0.2, bis=2.5, b=1.1), 1: dict(art="-")})], (2, 3): [], (5, 6): [], 8: [], 10: [], 11: [], (20, 23): []})
    c, r = (4789.09, -661.54), 3.38
    h.dazu("turm", c, r, 5.85, seiten=10, nach=208.5, reihen=[(0.45, 0.8, 1.1), (2.55, 2.2, 1.1, "segment")], wo=(208.5, 172.5, 244.5), helm=None, stoff=P, stein=S, rahmen="Fensterweiss", baender=[(1.5, 0.2, 0.1)], gw=0.2, sockel=False)
    bg = [(c[0] + 3.62 * math.sin(math.radians(208.5 + w)), c[1] - 3.62 * math.cos(math.radians(208.5 + w))) for w in range(80, -81, -20)]
    h.dazu("altan", bg, 5.95, "gitter", S)
    F, m = (13, 18), 9.06
    h.dazu("zwerchhaus", F, m - 5.9, m + 5.9, 6.05, 8.45, [(m + x, 1.0, 6.75, 8.25) for x in (-4.4, -2.0, 0.0, 2.0, 4.4)], "pult", 0.35, 2.6, t=-0.5, stoff=P, ueber=0.2)
    for x in (-3.0, 3.0):
        h.dazu("zwerchhaus", F, m + x - 1.0, m + x + 1.0, 10.2, 10.5, [(m + x, 1.1, 10.3, 10.85, "korb")], "segment", 0.6, 1.9, t=1.75, stoff=D, ueber=0.12)
    h.dazu("kamin", h.bei(F, 4.0, 5.0), 11.5, 14.6, f=13, stoff=K)
    return dict(dach=D, giebelstoff=P, ohnedach=(1,), kranz_ohne=(14, 15, 16, 17))


@V.haus("hae2", "EPws", "414_5656")
def hae2(h):
    """Händelallee 2. Foto Händelallee 2 Dresden.JPG von Osten. ANNAHME: Nord-, West- und Südseite, linkes Viertel der Ostseite (vom Baum verdeckt). Stuckfelder als glatte Rechtecke"""
    P, S, D = "Putz#d0c8c4", "Stein#c6c0b6", "Dach#a4604a"
    A = stil(P, [(0.6, 0.9, 1.9), (4.8, 0.8, 2.3)], sockel=0.6, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=S)
    h.traufen({(2, 7): 8.6, 10: 8.6, 13: 8.6, (14, 15): 4.6, (16, 18): 8.75, 19: 4.6, (0, 1): 4.6})
    breit = dict(b=2.0, teilung="drei")
    h.rundum(A, {19: [e(1.6), e(4.4)], 17: [e(1.92, je={0: dict(art="loggia", o=1, bb=2.7, ab=0.1, bis=3.5, bogen="gerade", platte=0), 1: dict(b=3.0, teilung="drei")})], 15: [e(1.5), e(3.6)], 13: [e(1.5)], (3, 6): [], 1: [], 14: [], 16: [], 18: [], 9: [], 11: []})
    G = ((4034.1, -963.0), (4037.6, -976.07))
    L, m = h.lang(G), 6.72
    k = [(6.4, 3.95), (5.6, 5.0), (5.1, 6.1), (4.8, 7.4)]
    kontur = [(0.0, 0.0), (0.0, 3.9)] + [(m - x, y) for x, y in k] + [(m, 11.15)] + [(m + x, y) for x, y in k[::-1]] + [(L, 3.9), (L, 0.0)]
    h.dazu("giebelwand", G, kontur, P, [(m + x, 1.2, 5.0, 6.9) for x in (-2.9, 0.0, 2.9)] + [(m, 0.7, 8.6, 9.3, "auge")], y=4.6, first=(m, 11.1), tiefe=6.0, stein=S, kante=0.3)
    for x in (-4.4, 4.4):
        a, b = max(m + x - 2.45, 0.05), m + x + 2.4
        h.dazu("zwerchhaus", G, a, b, 4.6, 8.4, [(m + x, 2.0, 5.6, 7.9)], "dreieck", 1.45, 0.7, t=-0.6, stoff=P, ueber=0.2)
        h.dazu("pult", G, a, b, 1.2, 4.65, 5.25, 0.25, D)
    h.dazu("steinfeld", G, [(m + x - 0.22, m + x + 0.22, 4.8 + 4.6, 7.0 + 4.6) for x in (-4.4, -1.45, 1.45, 4.4)] + [(m - 4.7, m + 4.7, 12.0, 12.15)], S, 0.05)
    # Dach: Satteldach des LoD2 (First quer zur Straße), vorn hinter dem Schweifgiebel abgewalmt, ringsum steile Mansarde. Punkte (längs der Ostfront, Tiefe, Höhe)
    u, t = [(G[1][i] - G[0][i]) / L for i in (0, 1)], []
    o = lambda a, b, y: (G[0][0] + a * u[0] + b * u[1], G[0][1] + a * u[1] - b * u[0], y)
    vier = lambda *q: t.extend([(o(*q[0]), o(*q[1]), o(*q[2])), (o(*q[0]), o(*q[2]), o(*q[3]))])
    sw, no, fi, hi = -1.85, 13.6, 6.35, 15.7
    vier((sw - 0.35, 0.05, 8.7), (sw - 0.35, hi, 8.7), (sw, hi, 12.2), (sw, 0.5, 12.2))
    vier((no + 0.35, hi, 8.7), (no + 0.35, 0.05, 8.7), (no, 0.5, 12.2), (no, hi, 12.2))
    vier((no + 0.35, 0.05, 8.7), (sw - 0.35, 0.05, 8.7), (sw, 0.5, 12.2), (no, 0.5, 12.2))
    vier((sw, 0.5, 12.2), (sw, hi, 12.2), (fi, hi, 15.9), (fi, 7.5, 15.9))
    vier((no, hi, 12.2), (no, 0.5, 12.2), (fi, 7.5, 15.9), (fi, hi, 15.9))
    t.append((o(no, 0.5, 12.2), o(sw, 0.5, 12.2), o(fi, 7.5, 15.9)))
    vier((no - 0.05, 0.0, 5.25), (no - 0.05, 5.4, 5.25), (no + 1.4, 5.4, 4.65), (no + 1.4, -0.85, 4.65))
    h.dazu("dachstueck", t, D)
    W = (o(no, hi, 0)[:2], o(sw, hi, 0)[:2])
    h.dazu("giebelwand", W, [(0.0, 0.0), (0.0, 3.6), (no - fi, 7.3), (no - sw, 3.6), (no - sw, 0.0)], P, [(no - fi + x, 1.0, 1.0, 2.8) for x in (-3.0, 3.0)], y=8.6, stein=S, kante=0.12, ersetzt=False)
    vier_ = [o(4.2, hi + 1.0, 8.65), o(8.0, hi + 1.0, 8.65), o(8.0, hi, 9.4), o(4.2, hi, 9.4)]
    h.dazu("dachstueck", [vier_[:3], [vier_[0], *vier_[2:]]], D)
    h.dazu("steinfeld", 17, [(0.4, 3.45, 4.75, 5.5), (0.1, 3.75, 8.3, 8.6)], S, 0.08)
    h.dazu("altan", h.zug(16, 18), 8.8, None, S)
    return dict(dach=D, giebelstoff=P, ohnedach=(1, 3), teiltraufe={1: 8.6}, kranz_ohne=(16, 17, 18), tuer=[(17, 1.92, 0.0)])


# ---------------------------------------------------------------------- Bausteine der zweiten Reihe
def dachkasten(h, F, x0, x1, t0, t1, ringe, stoff=None, deck="Dachbahn"):
    """Eigenes Dach über dem Rechteck x0 bis x1 (längs der Front F), t0 bis t1 (Tiefe dahinter), wo das LoD2 die Form verfehlt.
    ringe: [(Einzug, Höhe)] von der Traufe nach oben, so entstehen Walm, Mansarde und abgeplattetes Dach; ein Einzug bis zur Mitte ergibt den First"""
    halb, R, T = min(x1 - x0, t1 - t0) / 2, [], []
    for i, y in ringe:
        i = min(i, halb)
        R.append([(*h._pkt(F, a, b), y) for a, b in ((x0 + i, t0 + i), (x1 - i, t0 + i), (x1 - i, t1 - i), (x0 + i, t1 - i))])
    for A, B in zip(R, R[1:]):
        for k in range(4):
            a, b, c, d_ = A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]
            T += [t for t in ((a, b, c), (a, c, d_)) if min(math.dist(t[0], t[1]), math.dist(t[1], t[2]), math.dist(t[0], t[2])) > 0.02]
    h.dazu("dachstueck", T, stoff)
    if ringe[-1][0] < halb - 0.05:
        a, b, c, d_ = R[-1]
        h.dazu("dachstueck", [(a, b, c), (a, c, d_)], deck)


def erkerdach(h, punkte, wand, y0, y1, stoff, ueber=0.25):
    """Dach über einem Erker: von den Außenpunkten (Höhe y0) hinauf zu ebenso vielen Punkten an der Wand (Höhe y1)"""
    m = np.mean(np.array(wand, float), axis=0)
    aus = [tuple(np.array(p) + (np.array(p) - m) / math.dist(p, m) * ueber) for p in punkte]
    T = []
    for a, b, c, d_ in zip(aus, aus[1:], wand[1:], wand):
        T += [((*a, y0), (*b, y0), (*c, y1)), ((*a, y0), (*c, y1), (*d_, y1))]
    h.dazu("dachstueck", [t for t in T if min(math.dist(t[0], t[1]), math.dist(t[1], t[2]), math.dist(t[0], t[2])) > 0.02], stoff)


def fachwerk(h, F, senkrecht, waagerecht, y0, y1, holz, b=0.18):
    """Hölzer auf der Wand über F: Ständer bei x von y0 bis y1, Riegel (Höhe) oder (x0, x1, Höhe) über die ganze Länge"""
    L = h.lang(F)
    h.dazu("steinfeld", F, [(max(x - b / 2, 0.0), min(x + b / 2, L), y0, y1) for x in senkrecht], holz, 0.045, fern=False)
    h.dazu("steinfeld", F, [(w[0], w[1], w[2] - b / 2, w[2] + b / 2) if isinstance(w, tuple) else (0.0, L, w - b / 2, w + b / 2) for w in waagerecht], holz, 0.05)


def quer(h, f, x0, x1, t):
    """Front parallel zur Front f, t Meter davor (negativ: dahinter), von x0 bis x1"""
    return h._pkt(f, x0, -t), h._pkt(f, x1, -t)


# ---------------------------------------------------------------------- Goetheallee, zweite Reihe
@V.haus("goe4", "Ekan", "414_5656")
def goe4(h):
    """Goetheallee 4. Foto Villa Königswald - Goetheallee 4 Dresden-Blasewitz.jpg von Nordosten. ANNAHME: West- und Südseite, Erdgeschoss des Seitenbaus hinter dem Efeu"""
    P, S, W = "Putz#bcbeb8", "Stein#aaa99e", "Fensterweiss"
    A = stil(P, [(0.7, 0.45, 2.3, dict(dach="gerade")), (4.6, 0.9, 2.05, dict(dach="gerade")), (8.6, 0.8, 1.1)], sockel=0.65, stein=S, rahmen=W, b=1.05, sockelstoff=S, baender=[(4.3, 0.2, 0.08), (8.1, 0.18, 0.06)])
    h.traufen({(10, 12): 8.05}, sonst=11.42)
    glas = lambda x: e(x, gewaende=None, je={0: dict(art="-"), 1: dict(b=1.35, br=0.55, fh=2.3, teilung="drei")})
    h.rundum(A, {0: [e(2.9)] + [e(x, je={0: dict(br=0.05, fh=2.7, b=b), 1: dict(b=b), 2: dict(b=b)}) for x, b in ((6.5, 0.8), (8.4, 1.05), (10.3, 0.8))], 1: [], 2: [e(2.75)],
                 12: [glas(0.95), e(2.5, gewaende=None, je={0: dict(b=1.1), 1: dict(b=1.35, br=0.55, fh=2.3, teilung="drei")}), glas(4.05)], 11: [glas(0.8), glas(2.2), glas(3.6)], 10: [glas(1.2), glas(3.6)], 5: [], 7: [], 9: [e(2.4)], 13: [e(2.5)]})
    for f in (10, 11, 12):
        h.dazu("steinfeld", f, [(0.0, h.lang(f), 4.15, 5.05)], "Glatt#9c8058", 0.06)
    h.dazu("altan", h.zug(10, 12), 8.05, "docken", "Glatt#8d8c84")
    h.dazu("steinfeld", 0, [(5.65, 5.95, 0.7, 11.0), (10.86, 11.16, 0.7, 11.0)], S, 0.06)
    h.dazu("zwerchhaus", 0, 5.65, 11.15, 11.35, 12.0, [], "walm", 0.6, 3.0, dach="Blech", ueber=0.3, t=-0.06)
    h.dazu("giebelwand", 0, dreieck(7.2, 9.6, 1.0), P, [], y=12.0, first=(8.4, 0.9), tiefe=1.6, stein=S, kante=0.16, t=-0.1)
    h.dazu("platte", 0, 8.4, 2.7, 4.6, "gitter", 1.0, S)
    h.dazu("podest", 0, 5.7, 11.1, 1.8, 0.7, S, S)
    h.dazu("bruestung", [h._pkt(0, 5.8, 0.0), h._pkt(0, 5.8, -1.7), h._pkt(0, 11.0, -1.7), h._pkt(0, 11.0, 0.0)], 0.7, "gitter", None, 0.9, pfosten=0.0)
    h.dazu("eckquader", (0, 2), S)
    h.dazu("kamin", h.bei(3, 6.0, 5.0), 12.0, 14.4, f=3)
    return dict(dach="Dach#5b5a57", giebelstoff=P, ohnedach=(0,), kranz_ohne=(10, 11, 12))


@V.haus("goe7", "BJ0Z", "414_5656")
def goe7(h):
    """Goetheallee 7. Foto Goetheallee 7 Dresden.JPG von Süden. ANNAHME: Nord-, West- und Ostseite, rechter Vorbau hinter der Weide. Das LoD2-Dach beginnt zu hoch, das Dach folgt Foto und Luftbild (rote Schrägen um eine flache Mitte)"""
    P, S, D, HZ, W = "Putz#d3b26c", "Stein#b5a47c", "Dach#96543f", "Holzrot", "Fensterweiss"
    F_ = "Putz#d6c391"
    A = stil(P, [(1.6, 0.8, 1.95), (5.4, 0.9, 1.95)], sockel=1.25, stein=S, rahmen=W, b=1.1, sockelstoff=S, baender=[(5.1, 0.2, 0.08)])
    h.traufen({}, sonst=9.2)
    drei = dict(teilung="drei")
    h.rundum(A, {9: [e(2.4, je={0: dict(b=2.5, **drei), 1: dict(b=2.6, **drei)})], 10: [], 7: [], 8: [], 14: [], 15: [], 12: [e(0.95, b=0.6, je={0: dict(form="rund"), 1: dict(art="-")})],
                 11: [e(4.45, je={0: dict(b=1.25), 1: dict(b=1.2)})], 13: [e(2.5, je={0: dict(art="loggia", o=1, bb=2.5, ab=0.1, bis=3.1, bogen="korb", platte=0), 1: dict(b=1.8, **drei)})], 2: [], 3: []})
    dachkasten(h, 9, -0.4, 17.9, 0.0, 19.0, [(-0.5, 9.2), (1.4, 13.9), (4.4, 17.0)], D)
    # Mitte: runder Erker, Ziegelfeld, darüber der große Fachwerkgiebel
    h.dazu("turm", h._pkt(11, 1.7, 0.15), 1.5, 9.2, seiten=12, nach=198, reihen=[(2.4, 1.95, 0.62), (6.3, 1.95, 0.62)], wo=(198, 168, 228), stoff=P, stein=S, rahmen=W, helm=None, baender=[(5.1, 0.2, 0.08)])
    h.dazu("steinfeld", 11, [(3.35, 3.7, 5.35, 9.15), (5.2, 5.7, 5.35, 9.15), (3.7, 5.2, 5.35, 6.1), (3.7, 5.2, 8.45, 9.15)], "Klinker#9a5443", 0.04)
    fachwerk(h, 11, (3.35, 5.75), ((3.3, 5.8, 5.35), (3.3, 5.8, 6.15), (3.3, 5.8, 8.45), (3.3, 5.8, 9.1)), 5.3, 9.15, HZ)
    m = 3.1
    K = [(-0.5, 0.0), (-0.5, 1.3), (m, 6.2), (6.7, 1.3), (6.7, 0.0)]
    h.dazu("giebelwand", 11, K, F_, [(1.75, 1.8, 1.0, 2.7), (4.6, 1.7, 0.15, 2.8, "korb")], y=9.2, first=(m, 6.1), tiefe=7.0, t=-0.4, stein=HZ, rahmen=W, holz=HZ, kante=0.05,
           fach=[(-0.5, 0.12, 6.7, 0.12, 0.26), (0.0, 0.95, 3.6, 0.95), (0.45, 2.95, 5.75, 2.95, 0.22), (1.7, 4.4, 4.5, 4.4)] + [(x, 0.1, x, 2.9) for x in (-0.3, 0.3, 0.75, 2.75, 3.6, 5.6, 6.5)] + [(m, 3.0, m, 6.0), (2.2, 3.0, 2.2, 4.9), (4.0, 3.0, 4.0, 4.9), (-0.2, 0.2, 0.3, 1.9), (6.4, 0.2, 5.7, 1.9)])
    h.dazu("ortgang", 11, [K[1], K[2], K[3]], 0.7, y=9.2, stoff=D, holz=HZ, t=-0.4)
    h.dazu("laube", quer(h, 11, 0.0, 6.16, 0.4), 3.65, 5.55, 9.35, 0.25, 0.95, 2, "docken", HZ, None, kragen=False, fern=False)
    # links: Holzloggia und kleiner Giebel
    h.dazu("laube", 9, 0.15, 4.7, 5.35, 1.15, 3.5, 3, "brett", HZ, ("pult", D, 0.75), pfosten=0.2)
    K = [(-0.1, 0.0), (-0.1, 2.3), (2.45, 5.8), (5.0, 2.3), (5.0, 0.0)]
    h.dazu("giebelwand", 9, K, F_, [(1.55, 0.8, 1.0, 2.7), (3.3, 0.8, 1.0, 2.7)], y=9.2, first=(2.45, 5.7), tiefe=6.0, stein=HZ, rahmen=W, holz=HZ, kante=0.05,
           fach=[(0.0, 0.95, 5.0, 0.95), (0.0, 2.85, 5.0, 2.85, 0.2)] + [(x, 0.1, x, 2.8) for x in (0.1, 1.0, 2.1, 2.8, 3.9, 4.85)] + [(2.45, 2.9, 2.45, 5.6), (0.2, 0.2, 0.9, 2.7), (4.75, 0.2, 4.0, 2.7)])
    h.dazu("ortgang", 9, [K[1], K[2], K[3]], 0.6, y=9.2, stoff=D, holz=HZ)
    # rechts: Vorbau mit Bogenloggia und Holzbalkon
    h.dazu("zwerchhaus", 13, 0.0, 4.92, 9.15, 9.2, [], "walm", 3.4, 7.0, dach=D, ueber=0.45)
    h.dazu("laube", 13, 0.35, 4.55, 5.4, 0.95, 3.4, 2, "docken", HZ, None)
    h.dazu("zwerchhaus", 13, 1.6, 3.2, 9.9, 11.3, [(2.4, 0.9, 10.1, 11.2)], "walm", 0.9, 2.6, t=1.1, stoff=F_, ueber=0.25, rahmen=W, stein=HZ)
    for f, x in ((16, 5.0), (16, 12.0), (6, 5.0), (6, 12.5)):
        h.dazu("dachgaube", f, x, 10.6)
    h.dazu("kamin", h.bei(9, 12.0, 7.0), 15.5, 19.0, f=9)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), rueckwand=P)


@V.haus("goe8", "IxWy", "414_5656")
def goe8(h):
    """Goetheallee 8. Foto Goetheallee 8 Dresden.JPG von Norden. ANNAHME: West-, Süd- und Ostseite, Erdgeschoss hinter den Rhododendren"""
    P, S, D, HD = "Putz#bdbebb", "Stein#a8a499", "Dach#50494a", "Holzdunkel"
    A = stil(P, [(2.4, 0.7, 2.1), (5.9, 0.9, 1.95)], sockel=2.0, stein=S, rahmen="Fensterdunkel", b=1.1, sockelstoff="Quaderstein", baender=[(9.3, 0.22, 0.08)])
    h.traufen({(13, 15): 6.9, (17, 22): 5.5, (3, 7): 5.6}, sonst=10.0)
    G2, G1 = (h.f(2)[1], h.f(8)[1]), (h.bei(0, 2.85), h.f(0)[1])
    L2, L1 = h.lang(G2), h.lang(G1)
    bogen_ = dict(art="loggia", o=1, bb=1.75, ab=0.0, bis=2.95, bogen="rund", b=0.9, platte=0)
    h.rundum(A, {0: [e(1.4, je={0: dict(art="-")}), e(4.2, je={0: dict(art="-"), 1: bogen_}), e(5.15, je={0: dict(b=2.7, form="korb", br=0.4, fh=2.5, teilung="drei"), 1: dict(art="-")}), e(6.15, je={0: dict(art="-"), 1: bogen_})], 1: [], 2: [e(1.6, je={0: dict(art="-")})],
                 3: [], 4: [e(0.83, b=0.8)], 5: [e(1.0, b=1.2)], 6: [e(0.76, b=0.8)], 7: [], 8: "weg", 26: [], 27: [], 28: [], 29: [], 24: [], 12: [], 10: [], 15: []})
    h.front(*G2, {**A, "oben": 10.06, "achsen": [e(L2 / 2, je={0: dict(art="-"), 1: dict(b=2.4, br=1.0, fh=1.95, teilung="drei")})]})
    E_ = [tuple(p) for p in h.zug(3, 7)]
    erkerdach(h, E_, [h.bei(G2, x) for x in (0.3, 0.9, 1.7, 3.4, 4.4, 4.9)], 5.65, 6.75, "Blech")
    m = L2 / 2
    h.dazu("giebelwand", G2, schweif(m, [(m, 0.0), (m, 0.6), (2.2, 0.7), (1.05, 2.6, 0.24), (1.15, 2.7), (1.15, 3.25), (0.95, 3.35), (0.45, 4.3, -0.2), (0.3, 4.7, 0.1), (0.0, 5.1)], 6), P, [(m, 1.4, 0.45, 1.95, "korb")], y=10.0, first=(m, 3.4), tiefe=6.0, stein=S, kante=0.2,
           kappe=((m, 5.1, "zapfen"), (0.25, 0.65, "kugel"), (L2 - 0.25, 0.65, "kugel")))
    h.dazu("steinfeld", G2, [(m - 1.15, m + 1.15, 12.75, 13.2)], S, 0.1)
    h.dazu("laube", G2, m - 1.25, m + 1.25, 10.05, 0.85, 0.95, 2, "docken", HD, None, pfosten=0.12)
    m = L1 / 2
    h.dazu("giebelwand", G1, schweif(m, [(m, 0.0), (m, 0.5), (1.8, 0.6), (1.75, 1.3), (1.6, 1.4), (0.72, 2.5, -0.2), (0.75, 2.6), (0.7, 2.85), (0.0, 3.6, 0.25)], 6), P, [(m, 0.8, 0.1, 1.25, "korb")], y=10.0, first=(m, 2.8), tiefe=6.0, stein=S, kante=0.18, kappe=((0.2, 0.6, "kugel"), (L1 - 0.2, 0.6, "kugel")))
    h.dazu("platte", 0, 5.17, 4.4, 5.9, "baluster", 0.75, S)
    h.dazu("podest", 0, 2.9, 10.3, 2.6, 2.1, "Quaderstein", S)
    h.dazu("bruestung", [h._pkt(0, 3.0, 0.0), h._pkt(0, 3.0, -2.5), h._pkt(0, 10.2, -2.5)], 2.1, "steindocken", S)
    h.dazu("steinfeld", quer(h, 0, 2.9, 10.3, 2.6), [(0.6, 1.9, 0.0, 1.6), (2.6, 3.9, 0.0, 1.6)], "Glatt#26282a", 0.03)
    h.dazu("turm", h.bei(0, 0.35, 0.5), 1.75, 5.2, seiten=12, nach=65, reihen=[(3.0, 1.7, 0.6)], wo=(5, 65, 125), stoff=P, stein=S, helmstoff="Blech", helm=[(1.14, 0), (0.95, 0.12), (0.7, 0.35), (0.35, 0.5), (0.02, 0.62)], spitze=0.5)
    h.dazu("zwerchhaus", 2, 0.7, 2.6, 10.9, 12.3, [(1.25, 0.65, 11.1, 12.2), (2.05, 0.65, 11.1, 12.2)], "segment", 0.45, 3.0, t=1.0, stoff=S, ueber=0.15)
    h.dazu("kamin", h.bei(11, 3.0, 5.5), 12.8, 19.6, f=11)
    # Das LoD2-Dach verfehlt die Giebel: Walmdach mit kurzem First, niedrige Dächer der Südanbauten
    dachkasten(h, 0, -0.3, 15.9, 0.0, 15.3, [(-0.45, 10.05), (6.4, 17.7)], D)
    dachkasten(h, 0, 12.8, 17.8, 10.7, 17.9, [(-0.3, 6.95), (2.5, 9.3)], D)
    dachkasten(h, 0, -4.4, 2.1, 12.2, 19.9, [(-0.3, 5.55), (3.25, 8.2)], D)
    h.dazu("zwerchhaus", 11, 0.0, h.lang(11), 9.95, 10.0, [], "walm", 4.0, 6.0, dach=D, ueber=0.4)
    for a, b in (((15.9, 10.7), (15.9, 15.3)), ((15.9, 15.3), (12.8, 15.3)), ((2.1, 15.3), (-0.4, 15.3)), ((-0.4, 15.3), (-0.4, 12.2))):
        h.front(h._pkt(0, *a), h._pkt(0, *b), {**A, "oben": 10.06, "achsen": []})
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), kranz_umriss=True, kranz_ohne=(3, 4, 5, 6, 7), kranz_dazu=[(10.0, [G2[0], G2[1]])])


@V.haus("goe9", "AzMg", "414_5656")
def goe9(h):
    """Goetheallee 9. Foto Goetheallee 9 Dresden.JPG von Südwesten. ANNAHME: Nord- und Ostseite"""
    P, S, D, HZ, FW, W = "Putz#cbbfa9", "Stein#aca48f", "Dach#96543f", "Glatt#603a33", "Putz#d5cec2", "Fensterweiss"
    A = stil(P, [(2.2, 0.85, 2.35, dict(form="korb")), (6.5, 0.85, 2.25, dict(form="korb"))], sockel=2.0, stein=S, rahmen=W, b=1.2, sockelstoff="Quaderstein", baender=[(1.95, 0.18, 0.08)])
    h.traufen({(8, 13): 10.2}, sonst=10.4)
    gl = lambda x, b=0.95: e(x, b=b, gewaende=None, form="gerade", je={0: dict(br=0.35, fh=3.2, teilung="drei"), 1: dict(br=0.75, fh=2.6, teilung="drei")})
    h.rundum(A, {10: dict(achsen=[gl(0.65), gl(1.72), gl(2.79)], wandstoff=HZ), 8: dict(achsen=[gl(0.82)], wandstoff=HZ), 9: dict(achsen=[], wandstoff=HZ), 11: dict(achsen=[], wandstoff=HZ), 12: [], 13: [], 15: [], 17: [], 14: [e(1.5)], 16: [e(2.75)], 18: [e(1.7, b=1.4)], 1: [], 2: [], 4: [], 6: []})
    h.dazu("altan", h.zug(8, 12), 10.25, "brett", HZ, boden="Dachbahn")
    h.dazu("turm", h._pkt(10, 1.35, 2.35), 1.85, 14.9, seiten=8, nach=194, y0=10.2, kragen=0.02, reihen=[(12.2, 1.5, 0.75)], wo=(194, 239, 149, 284), stoff=FW, stein=HZ, rahmen=W, helmstoff=D, helm=[(1.18, 0), (0.95, 0.3), (0.02, 1.95)], baender=[(10.5, 0.2, 0.05), (11.9, 0.18, 0.05), (13.95, 0.18, 0.05)], spitze=1.1)
    # Fachwerkgeschoss über den beiden mittleren Achsen, links noch ein Stock höher
    F = quer(h, 16, -2.6, 5.7, 0.35)
    L = h.lang(F)
    h.dazu("zwerchhaus", F, 0.0, L, 10.35, 13.5, [(1.35, 1.35, 11.5, 13.1), (5.3, 1.45, 11.5, 13.1)], "walm", 3.6, 6.0, stoff=FW, stein=HZ, rahmen=W, dach=D, ueber=0.5)
    fachwerk(h, F, (0.1, 0.55, 2.15, 2.6, 3.2, 3.8, 4.4, 6.2, 6.8, 7.5, L - 0.1), (10.5, 11.4, 13.35), 10.4, 13.4, HZ)
    U = quer(h, 16, -2.1, 2.8, 0.1)
    h.dazu("zwerchhaus", U, 0.0, h.lang(U), 13.4, 15.9, [(1.6, 0.85, 14.6, 15.7), (3.3, 0.85, 14.6, 15.7)], "walm", 2.1, 5.0, stoff=FW, stein=HZ, rahmen=W, dach=D, ueber=0.55)
    fachwerk(h, U, (0.1, 0.9, 2.45, 4.0, h.lang(U) - 0.1), (13.6, 14.5, 15.8), 13.5, 15.9, HZ)
    h.dazu("laube", 18, 0.1, 1.5, 10.5, 0.9, 2.6, 1, "docken", HZ, None)
    h.dazu("steinfeld", 16, [(0.35, 5.5, 5.75, 6.05), (0.15, 5.7, 6.05, 6.35)], S, 0.3)
    for f, x in ((19, 6.0), (19, 13.0), (3, 3.5)):
        h.dazu("dachgaube", f, x, 12.0)
    h.dazu("kamin", h.bei(19, 9.0, 5.5), 16.5, 19.5, f=19)
    return dict(dach=D, giebelstoff=P, kranz_ohne=(8, 9, 10, 11, 12, 13), ohnedach=(1,), dachmin={3: 10.4}, rueckwand=P)


@V.haus("goe11", "HZyk", "414_5656")
def goe11(h):
    """Goetheallee 11. Foto Goetheallee 11 Dresden.JPG von Süden. ANNAHME: Nord- und Westseite, linkes Drittel hinter den Bäumen, Tiefe der Holzveranda an der Ostseite"""
    K, S, D, HZ = "Klinker#c0804c", "Stein#b3b0a6", "Dach#5c4b44", "Holzrot"
    A = stil(K, [(1.7, 0.75, 2.3), (6.3, 0.8, 2.15)], sockel=1.5, stein=S, rahmen="Fensterrot", b=1.15, sockelstoff=S, baender=[(1.6, 0.22, 0.08), (5.75, 0.3, 0.08)])
    h.traufen({}, sonst=10.6)
    striche(h, ((-8.09, -6.56), (-7.71, -6.47)), ((4.45, 10.92), (4.31, 11.45)), ((1.55, 10.22), (1.41, 10.76)))
    G, O = (h.f(16)[0], h.f(20)[1]), (h.f(20)[1], h.f(24)[1])
    L, m = h.lang(G), 2.95
    breit = dict(b=1.75, teilung="drei")
    st_ = lambda *x: dict(achsen=list(x), wandstoff=S)
    h.rundum(A, {14: [e(1.4, je={0: dict(dach="dreieck", **breit), 1: dict(dach="gerade", **breit)}), e(4.35, je={0: dict(dach="dreieck", **breit), 1: dict(dach="gerade", **breit)})], 13: [], 15: [], 12: [e(1.8)], 9: [], 10: [e(1.5)], 11: [],
                 16: [], 17: st_(e(0.62, b=0.5)), 18: st_(e(0.95, b=1.15)), 19: st_(e(0.64, b=0.5)), 20: [], (21, 24): "weg", 0: [e(2.2)], 1: [], 3: [], 7: []})
    h.front(*O, {**A, "oben": 10.66, "achsen": [e(1.6, je={0: dict(art="-"), 1: dict(art="-")}), e(3.6, je={1: dict(br=0.1, fh=2.8)}), e(5.4)]})
    h.dazu("altan", h.zug(17, 19), 10.6, "gitter", S)
    KO = [(-0.25, 0.0), (-0.25, 0.3), (m, 5.3), (L + 0.25, 0.3), (L + 0.25, 0.0)]
    h.dazu("giebelwand", G, KO, K, [(m - 0.62, 1.05, 0.1, 2.5), (m + 0.62, 1.05, 0.1, 2.5)], y=10.6, first=(m, 5.2), tiefe=7.0, stein=S, rahmen="Fensterrot", kante=0.05)
    h.dazu("ortgang", G, KO[1:4], 0.95, y=10.6, stoff=D, holz=HZ, sprengwerk=0.5, brett=0.32)
    h.dazu("knauf", h.bei(G, m, -0.8), 16.0, 1.2)
    for x in (1.35, 4.35):
        h.dazu("zwerchhaus", 14, x - 0.65, x + 0.65, 11.2, 12.9, [(x, 0.8, 11.5, 12.8)], "dreieck", 1.1, 2.6, t=-0.05, stoff=HZ, stein=HZ, rahmen="Fensterweiss", ueber=0.4)
    h.dazu("laube", O, 1.35, 6.35, 1.7, 1.6, 3.9, 3, None, HZ, None, unterbau="Sockelstein")
    h.dazu("laube", O, 1.35, 6.35, 5.65, 1.6, 0.98, 3, "kreuz", HZ, None, kragen=False)
    h.dazu("eckquader", (12, 14, 16, 20, 25), S)
    for f, x in ((25, 6.0), (5, 5.0)):
        h.dazu("dachgaube", f, x, 11.4)
    return dict(dach=D, giebelstoff=K, dachloch=[(G, 1.3, 4.45, 0.0), (O, 0.0, h.lang(O), 0.0)], ohnegiebel=(0,), rueckwand=K)


@V.haus("goe13", "Ep1T", "414_5656")
def goe13(h):
    """Goetheallee 13. Foto Goetheallee 13 Dresden.JPG von Süden. ANNAHME: Nord-, Ost- und Westseite. Dach mit Walm nach Foto und Luftbild, das LoD2 zeigt an der Straße einen Giebel"""
    K, S, D, W = "Klinker#bf7f4b", "Stein#b2b0a4", "Dach#54504c", "Fensterweiss"
    A = stil(K, [(3.2, 0.8, 2.15, dict(dach="dreieck")), (7.1, 0.9, 1.95, dict(dach="gerade"))], sockel=3.05, stein=S, rahmen=W, b=1.15, sockelstoff=S, baender=[(3.0, 0.25, 0.1), (6.55, 0.3, 0.08)])
    h.traufen({(0, 1): 10.2}, sonst=11.4)
    L = h.lang(8)
    h.rundum(A, {6: [e(2.75, je={0: dict(b=2.2, teilung="drei", dach="segment"), 1: dict(b=2.2, teilung="drei")}), e(7.55), e(10.2)], 7: [], 8: dict(achsen=[], oben=3.15), 1: [], 4: []})
    dachkasten(h, 6, 0.0, 18.75, 0.0, 19.1, [(-0.5, 11.45), (9.3, 16.0)], D)
    striche(h, ((-6.76, 9.26), (-6.87, 9.65)), ((-10.49, 2.62), (-10.86, 2.53)))
    # Loggia über zwei Geschosse
    for y0, y1, tuer in ((3.2, 6.5, 2.3), (7.1, 10.5, 2.4)):
        h.dazu("loggia", 8, 0.0, L - 0.25, y0, y1, 1.9, [(1.7, 1.2, 0.05, tuer), (4.4, 1.2, 0.05, tuer)], K)
        for x in (0.22, 2.15, 4.15, L - 0.22):
            h.dazu("steinfeld", quer(h, 8, x - 0.19, x + 0.19, -0.36), [(0.0, 0.38, y0, y1)], S, 0.36)
        h.dazu("bruestung", [h._pkt(8, 0.3, 0.18), h._pkt(8, L - 0.3, 0.18)], y0 + 0.02, "mauer", S, 0.95, pfosten=0.0)
    h.dazu("steinfeld", quer(h, 8, 0.0, L, -0.4), [(0.0, L, 6.45, 7.12), (0.0, L, 10.45, 11.4)], S, 0.42)
    h.dazu("gesims", 6.8, 0.2, 0.1, [h._pkt(8, 0.0, 0.0), h._pkt(8, L, 0.0)], S)
    h.dazu("dachstueck", [((*h._pkt(8, 0.0, 0.0), 11.42), (*h._pkt(8, L, 0.0), 11.42), (*h._pkt(8, L, 2.0), 11.42)), ((*h._pkt(8, 0.0, 0.0), 11.42), (*h._pkt(8, L, 2.0), 11.42), (*h._pkt(8, 0.0, 2.0), 11.42))], D)
    # Dachaufbau mit Dreiecksgiebel
    FW = "Putz#d8cba4"
    h.dazu("zwerchhaus", 6, 5.7, 12.3, 11.45, 13.4, [(x, 1.15, 11.95, 13.2) for x in (7.0, 9.0, 11.0)], "dreieck", 1.9, 6.5, t=0.05, stoff=FW, dach=D, ueber=0.45, stein="Putz#d8d5c8", rahmen=W)
    h.dazu("steinfeld", 6, [(1.3, 2.3, 1.1, 2.1), (3.2, 4.2, 1.1, 2.1), (7.1, 8.0, 1.1, 2.1), (9.75, 10.65, 1.1, 2.1)], "Glatt#2c2f31", 0.02, fern=False)
    h.dazu("steinfeld", 6, [(5.0, 5.4, 3.2, 11.0)], S, 0.05)
    h.dazu("eckquader", (6,), S)
    h.dazu("kamin", h.bei(6, 4.5, 8.0), 13.5, 17.0, f=6)
    return dict(dach=D, giebelstoff=K, ohnedach=(1,), rueckwand=K)


@V.haus("goe15", "J0qT", "414_5656")
def goe15(h):
    """Goetheallee 15. Foto Goetheallee 15.JPG von Süden. ANNAHME: Nord- und Ostseite, Tiefe der Veranda an der Westseite"""
    P, S, D, HZ, HR = "Putz#c1bda6", "Stein#aea893", "Dach#504f50", "Glatt#5e3a36", "Fensterrot"
    A = stil(P, [(2.6, 0.75, 2.5, dict(dach="gerade")), (7.5, 0.85, 2.3, dict(dach="dreieck"))], sockel=2.45, stein=S, rahmen=HR, b=1.15, sockelstoff=S, baender=[(2.4, 0.22, 0.1), (7.0, 0.2, 0.07)])
    h.traufen({(7, 10): 12.75, (1, 3): 10.4}, sonst=12.5)
    h.rundum(A, {5: [e(x) for x in (1.7, 4.7, 7.7, 10.7)], 6: [e(2.1), e(4.75)], 7: [e(1.3, b=0.75)], 8: [e(1.63, je={0: dict(art="tuer", ab=2.6, bis=5.75, b=1.45, form="rund"), 1: dict(b=1.3)})], 9: [e(1.05, b=0.75)], 10: [], 11: [e(2.1)], 1: [], 3: []})
    Z = (h.f(6)[1], h.f(11)[0])
    L = h.lang(Z)
    m = L / 2
    h.dazu("altan", h.zug(7, 10), 12.8, None, S, boden="Dachbahn")
    h.dazu("giebelwand", Z, schweif(m, [(m, 0.0), (m, 3.1), (2.65, 3.2), (2.5, 4.0), (1.15, 5.7, -0.22), (1.15, 6.4)], 6), P, [(m - 1.0, 0.75, 1.0, 2.3), (m, 1.0, 1.0, 2.3), (m + 1.0, 0.75, 1.0, 2.3)], y=12.6, first=(m, 5.2), tiefe=7.0, stein=S, rahmen=HR, kante=0.2, kappe=((m - 2.6, 3.9, "kugel"), (m + 2.6, 3.9, "kugel")))
    h.dazu("steinfeld", Z, [(0.0, L, 15.55, 15.85), (m - 0.45, m + 0.45, 16.6, 17.6), (m - 1.2, m + 1.2, 18.85, 19.05)], S, 0.12)
    for f, x in ((6, 2.1), (6, 4.75), (11, 2.1), (12, 4.5), (12, 9.0), (12, 13.5)):
        h.dazu("zwerchhaus", f, x - 0.62, x + 0.62, 12.75, 14.6, [(x, 0.75, 13.1, 14.45)], "pult", 0.12, 2.4, t=0.3, stoff=S, ueber=0.12, rahmen=HR, dach=D)
    h.dazu("podest", 8, -0.7, 4.0, 1.7, 2.6, S, S)
    h.dazu("treppe", 8, 1.63, 2.2, 2.6, 14, "vor", 1.7, S)
    for a, b in ((-0.6, 0.35), (2.9, 3.9)):
        h.dazu("bruestung", [h._pkt(8, a, -1.6), h._pkt(8, b, -1.6)], 2.6, "steindocken", S)
    # Veranda an der Westseite: unten gemauert, oben dunkles Holz
    Y0, Y1, T = 12.4, 16.9, 2.3
    SF, WF = (h._pkt(5, Y1, -T), h._pkt(5, Y1, 0.0)), (h._pkt(5, Y0, -T), h._pkt(5, Y1, -T))
    h.front(*SF, {**A, "oben": 7.3, "reihen": A["reihen"][:1], "achsen": [e(1.15, b=1.5, form="korb", fh=2.9, br=0.6, teilung="drei", dach=None)]})
    h.front(*WF, {**A, "oben": 7.3, "reihen": A["reihen"][:1], "achsen": [e(1.2, dach=None), e(3.3, dach=None)]})
    h.dazu("zwerchhaus", SF, 0.0, T, 7.25, 12.3, [(T / 2, 1.6, 8.3, 11.2)], "pult", 0.05, Y1 - Y0, stoff=HZ, stein=HZ, rahmen="Fensterweiss", ueber=0.2, dach="Blech")
    h.dazu("bruestung", [h._pkt(5, Y0, -T + 0.1), h._pkt(5, Y1 - 0.1, -T + 0.1), h._pkt(5, Y1 - 0.1, 0.0)], 12.4, "brett", HZ, 0.9, pfosten=0.0)
    h.dazu("eckquader", (6, 11), S)
    return dict(dach=D, giebelstoff=P, ohnedach=(1,), tuer=[(8, 1.63, -5.9)])


@V.haus("goe19", ["G0sy", "GFMW"], "414_5656")
def goe19(h):
    """Goetheallee 19 und 21, Doppelhaus. Foto Goetheallee 19-21 Dresden.JPG von Südwesten. ANNAHME: Nordseite, Ost- und Westflügel. Das Dach folgt dem Foto: ziegelgedeckte Mansarde mit flachem Walm darüber"""
    P, S, D, CU, W = "Putz#c0c2be", "Stein#aeb0a8", "Dach#94563f", "Glatt#7c8f80", "Fensterweiss"
    A = stil(P, [(0.2, 0.7, 1.4), (3.0, 0.8, 2.5), (7.3, 0.85, 2.3)], sockel=0.5, stein=S, rahmen=W, b=1.3, sockelstoff=P, baender=[(2.65, 0.2, 0.07)])
    h.traufen({(11, 13): 7.4, (15, 17): 7.4, 0: 11.6, (1, 3): 4.8, (6, 8): 9.3, (19, 21): 5.0}, sonst=11.6)
    F = (h.f(9)[1], h.f(18)[0])
    L = h.lang(F)
    paar = lambda x: [e(x + v, b=0.95) for v in (-0.6, 0.6)]
    h.rundum(A, {10: "weg", 14: "weg", 11: [e(0.65, b=0.75)], 12: [e(1.15, b=1.5, teilung="drei")], 13: [e(0.7, b=0.75)], 15: [e(0.75, b=0.75)], 16: [e(1.3, b=1.5, teilung="drei")], 17: [e(0.85, b=0.75)], 1: [], 3: [], 6: [], 8: [], 19: [], 21: []})
    nur = lambda x, b: e(x, b=b, je={0: dict(art="-"), 1: dict(art="-")})
    h.front(*F, {**A, "oben": 11.66, "achsen": [nur(2.7, 1.6)] + paar(7.0) + paar(11.3) + [nur(15.5, 1.6)]})
    for a, b, x0, x1 in ((11, 13, 0.75, 4.75), (15, 17, 13.2, 17.6)):
        E_ = [tuple(p) for p in h.zug(a, b)]
        erkerdach(h, E_, [h.bei(F, x0 + 0.2), h.bei(F, x0 + 0.9), h.bei(F, x1 - 0.9), h.bei(F, x1 - 0.2)], 7.4, 8.35, CU, 0.3)
        h.dazu("gesims", 7.2, 0.22, 0.12, E_, S)
    dachkasten(h, F, 0.0, L, 0.0, 20.3, [(-0.75, 11.65), (0.35, 13.0), (1.5, 15.0), (6.5, 16.6)], D)
    m, b = L / 2, 4.75
    bg = [(m - b * math.cos(math.pi * i / 14), 3.0 + 1.75 * math.sin(math.pi * i / 14) ** 0.85) for i in range(15)]
    h.dazu("giebelwand", F, [(m - b, 0.0)] + bg + [(m + b, 0.0)], P, [(m + v + u, 0.95, 0.55, 2.35) for v in (-2.15, 2.15) for u in (-0.6, 0.6)], y=11.6, first=(m, 4.4), tiefe=1.0, stein=S, rahmen=W, kante=0.28, t=-0.12)
    T = []
    for (xa, ya), (xb, yb) in zip(bg, bg[1:]):
        p, q, r, s_ = (*h._pkt(F, xa, -0.35), 11.62 + ya), (*h._pkt(F, xb, -0.35), 11.62 + yb), (*h._pkt(F, xb, 6.0), 11.62 + yb), (*h._pkt(F, xa, 6.0), 11.62 + ya)
        T += [(p, q, r), (p, r, s_)]
    h.dazu("dachstueck", T, D)
    h.dazu("steinfeld", F, [(x - 0.14, x + 0.14, 10.3, 11.3) for x in (0.4, 5.0, 9.13, 13.2, L - 0.4)], S, 0.1)
    h.dazu("steinfeld", F, [(x - 1.2, x + 1.2, 6.5, 7.6) for x in (7.0, 11.3)], "Putz#c6c8c4", 0.04)
    h.dazu("kamin", h.bei(F, 2.6, 4.5), 14.5, 18.4, f=9)
    h.dazu("kamin", h.bei(F, 13.5, 11.0), 14.5, 18.0, f=9)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(1, 11, 12, 13, 15, 16, 17, 2, 3, 19, 20, 21), rueckwand=P, flachstoff="Dachbahn")


@V.haus("goe22", "I0Wc", "414_5656")
def goe22(h):
    """Goetheallee 22. Foto Goetheallee 22 Dresden 2.JPG von Nordosten. ANNAHME: Süd- und Westseite. Bauplastik des Giebels als glatte Voluten"""
    K, S, SO, D, BL = "Klinker#ab6340", "Stein#b2aa98", "Quaderstein", "Dach#494c51", "Glatt#59666e"
    A = stil(K, [(3.3, 0.85, 2.2, dict(dach="gerade")), (7.75, 0.75, 1.95, dict(dach="gerade"))], sockel=2.75, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff=SO, baender=[(3.25, 0.55, 0.06), (7.7, 0.9, 0.06), (11.3, 0.5, 0.05)])
    h.traufen({(14, 15): 7.4}, sonst=11.85)
    hoch = {0: dict(br=0.05, fh=2.95, b=1.15), 1: dict(br=0.05, fh=2.6, b=1.15)}
    drei = {0: dict(br=0.05, fh=2.9, b=2.9, teilung="drei"), 1: dict(br=0.05, fh=2.6, b=2.9, teilung="drei")}
    aus = {1: dict(art="-")}
    h.rundum(A, {0: [e(2.3, je=hoch)], 1: [], 2: [e(1.8, je=aus), e(4.5, je=aus), e(3.15, je={0: dict(art="-"), 1: dict(art="loggia", o=1, bb=4.9, ab=0.05, bis=2.85, bogen="gerade", b=1.0, platte=0)}), e(8.75)], 3: [], 6: [], 8: [], 11: [], 13: [], 16: [], 18: [], 19: [], 17: [e(3.3, je=drei)]})
    # Turm an der Nordostecke
    dachkasten(h, 0, 0.0, 4.6, 0.0, 6.0, [(-0.5, 11.9), (0.1, 13.0), (1.35, 18.6)], D)
    h.dazu("altan", [h._pkt(0, x, t) for x, t in ((1.35, 4.6), (1.35, 1.35), (3.25, 1.35), (3.25, 4.6))], 18.6, "gitter", BL, boden="Dachbahn", fern=False)
    h.dazu("zwerchhaus", 0, 1.25, 3.35, 12.0, 14.2, [(2.3, 0.85, 12.35, 13.95)], "dreieck", 1.1, 2.0, t=0.1, stoff=S, stein=S, dach=D, ueber=0.2)
    h.dazu("zwerchhaus", 19, 2.0, 4.1, 12.0, 14.2, [(3.05, 0.85, 12.35, 13.95)], "dreieck", 1.1, 2.0, t=0.1, stoff=S, stein=S, dach=D, ueber=0.2)
    h.dazu("platte", 0, 2.3, 2.7, 7.75, "gitter", 1.05, S)
    h.dazu("steinfeld", 0, [(1.2, 1.5, 3.3, 7.4), (3.1, 3.4, 3.3, 7.4)], S, 0.22)
    # Säulenloggia
    h.dazu("steinfeld", quer(h, 2, 3.0, 3.3, -0.34), [(0.0, 0.3, 7.8, 10.6)], S, 0.34)
    h.dazu("steinfeld", 2, [(0.45, 5.85, 7.3, 8.65), (0.45, 5.85, 10.6, 11.2), (0.4, 0.75, 8.6, 10.7), (5.55, 5.9, 8.6, 10.7)], S, 0.07)
    # Schweifgiebel über der rechten Achse
    m = 8.75
    h.dazu("giebelwand", 2, schweif(m, [(2.1, 0.0), (2.1, 0.5), (1.95, 0.7), (1.05, 1.8, -0.25), (1.05, 2.85), (1.25, 2.9), (1.25, 3.1), (0.0, 4.1)], 6), S, [(m, 0.75, 0.75, 2.3)], y=11.9, first=(m, 3.2), tiefe=4.0, stein=S, kante=0.2, kappe=((m, 4.1, "zapfen"), (m - 1.95, 0.6, "kugel"), (m + 1.95, 0.6, "kugel")))
    h.dazu("steinfeld", 2, [(6.15, 6.5, 3.8, 11.3), (10.65, 11.0, 3.8, 11.3)], S, 0.08)
    for x in (1.6, 4.3):
        h.dazu("zwerchhaus", 2, x - 0.5, x + 0.5, 12.7, 13.3, [(x, 0.5, 12.85, 13.4, "auge")], "segment", 0.45, 1.8, t=0.7, stoff=BL, stein=BL, dach=BL, ueber=0.1, fern=False)
    # Terrasse über dem Quadersockel, Eingang darunter. In der Karte ein eigenes Haus (DYRq), dessen LoD2-Dach die Villenwand mitnimmt und bis 12,6 m steigt: ausgeblendet
    Q = [h._pkt(0, x, -t) for x, t in ((0.0, 0.0), (0.0, 3.2), (9.9, 3.2), (9.9, 1.4), (15.45, 1.4), (15.45, 0.0))]
    for a, b in zip(Q, Q[1:]):
        h.front(a, b, {**A, "oben": 3.1, "sockel": 3.0, "baender": [], "achsen": [], "reihen": [{**A["reihen"][0], "y": 3.0}]})
    h.dazu("altan", Q, 3.2, "steindocken", S)
    V0 = quer(h, 0, 0.0, 9.9, 3.2)
    h.dazu("steinfeld", V0, [(6.6, 8.3, 0.0, 2.35)], "Holzdunkel", 0.05)
    h.dazu("steinfeld", V0, [(6.15, 6.5, 0.0, 2.45), (8.4, 8.75, 0.0, 2.45), (6.0, 8.9, 2.45, 2.85)], S, 0.2)
    h.dazu("platte", 17, 3.3, 3.4, 7.75, "gitter", 0.95, S)
    h.dazu("platte", 17, 3.3, 6.0, 3.25, "gitter", 2.0, S)
    h.dazu("eckquader", (0, 17), S)
    # Westwand über dem niedrigen Vorbau samt Giebeldreieck
    WW = strecke(h, 0, 4.45, 21.3, 4.45, 12.6)
    tafel(h, WW, 1.8, 8.7, 7.35, 11.9, K, [(3.4, 1.05, 1.15, 3.1), (6.4, 1.05, 1.15, 3.1)], stein=S, rahmen="Fensterdunkel")
    h.dazu("giebelwand", WW, [(0.0, 0.0), (1.8, 1.7), (3.6, 3.38), (12.1, 3.45), (8.7, 0.0)], K, [], y=11.85, kante=0.05, ersetzt=False)
    h.dazu("kamin", h.bei(2, 5.5, 5.0), 13.6, 17.2, f=2, stoff=S)
    return dict(dach=D, giebelstoff=K, ohnedach=(0,), ohnegiebel=(1, 2), rueckwand=K, flachstoff="Dachbahn", auch_weg=("DYRq",), tuer=[(0, 7.45, -3.2)])


@V.haus("goe25", ["DbvF", "BOs7"], "414_5656")
def goe25(h):
    """Goetheallee 25 und 27, Doppelhaus. Foto Goetheallee 25-27 Dresden 2.JPG von Südwesten. ANNAHME: Nord-, Ost- und Westseite. Dach nach dem Foto: links quer stehender Giebel, rechts Walm; das LoD2 zeigt nur grobe Flächen"""
    P, G, GG, S, D, D2, W = "Putz#e0b47e", "Putz#918873", "Putz#a9a598", "Stein#b8b09a", "Dach#a65f41", "Dach#7a5747", "Fensterweiss"
    A = stil(P, [(2.0, 0.7, 2.3), (6.5, 0.65, 2.2)], sockel=1.5, stein=S, rahmen=W, b=1.2, sockelstoff=S)
    h.traufen({(12, 19): 6.0, 20: 9.4, 21: 9.4}, sonst=8.8)
    o = lambda x, t: h._pkt(12, x, t)
    h.rundum(A, {(12, 20): "weg", 0: [], 1: [], 3: [], 4: [], 6: [], 7: [], 8: [], 9: [], 10: [], 22: [], 23: [], 24: []})
    W0, V1, R1, R2 = (o(0.0, 0.0), o(10.0, 0.0)), (o(5.2, -1.1), o(10.0, -1.1)), (o(10.0, 1.1), o(13.7, 1.1)), (o(13.6, 0.7), o(18.4, 0.7))
    aus = dict(art="-")
    h.front(*W0, {**A, "reihen": A["reihen"][:1], "oben": 6.05, "achsen": [e(2.8, b=1.3, teilung="drei")]})
    h.front(o(5.2, 0.0), o(5.2, -1.1), {**A, "reihen": A["reihen"][:1], "oben": 6.05, "achsen": []})
    h.front(*V1, {**A, "reihen": A["reihen"][:1], "oben": 6.05, "achsen": [e(2.4, b=3.2, fh=2.45, br=0.6, teilung="drei")]})
    h.front(o(10.0, -1.1), o(10.0, 1.1), {**A, "reihen": A["reihen"][:1], "oben": 6.05, "achsen": []})
    dunkel = {**A, "reihen": [{**r, "stoff": G} for r in A["reihen"]]}
    h.front(*R1, {**dunkel, "oben": 9.45, "achsen": [e(1.0, b=0.75), e(1.85, je={1: aus}, b=0.75), e(2.7, b=0.75), e(1.85, je={0: aus}, b=0.75)]})
    h.front(o(13.6, 1.1), o(13.6, 0.7), {**dunkel, "oben": 9.45, "achsen": []})
    h.front(*R2, {**dunkel, "reihen": dunkel["reihen"][:1], "oben": 6.05, "achsen": []})
    h.front(o(18.4, 0.7), o(18.6, 2.7), {**dunkel, "oben": 9.4, "achsen": []})
    # Haus 25: Giebel, davor der Mansardvorbau
    m = 5.7
    h.dazu("giebelwand", W0, [(0.35, 0.0), (0.75, 3.3), (m, 8.5), (10.0, 4.0), (10.0, 0.0)], P, [(2.9, 1.3, 0.6, 3.0), (5.6, 1.05, 5.4, 6.8)], y=6.0, first=(m, 8.4), tiefe=0.6, stein=P, kante=0.12)
    h.dazu("steinfeld", W0, [(2.2, 3.6, 6.55, 9.05)], "Glatt#2f4a3f", 0.03)
    T = []
    vier = lambda a, b, c, d_: T.extend([(a, b, c), (a, c, d_)])
    q = lambda x, t, y: (*o(x, t), y)
    vier(q(-0.4, -0.2, 8.75), q(-0.4, 17.9, 8.75), q(m, 17.9, 14.55), q(m, -0.2, 14.55))
    vier(q(10.6, 17.9, 9.3), q(10.6, -0.2, 9.3), q(m, -0.2, 14.55), q(m, 17.9, 14.55))
    vier(q(4.7, 0.0, 6.0), q(4.7, -1.6, 6.0), q(5.5, -0.85, 10.1), q(5.5, 0.0, 10.1))
    vier(q(10.5, -1.6, 6.0), q(10.5, 1.1, 6.0), q(9.7, 1.1, 10.1), q(9.7, -0.85, 10.1))
    vier(q(4.7, -1.6, 6.0), q(10.5, -1.6, 6.0), q(9.7, -0.85, 7.0), q(5.5, -0.85, 7.0))
    h.dazu("dachstueck", T, D)
    h.dazu("giebelwand", (o(10.0, 17.6), o(0.0, 17.6)), [(0.0, 0.0), (0.0, 0.9), (10.0 - m, 5.7), (10.0, 0.4), (10.0, 0.0)], P, [(4.3, 1.0, 1.6, 3.0)], y=8.75, stein=P, kante=0.1, ersetzt=False)
    h.dazu("pult", W0, -0.2, 4.9, 0.5, 5.95, 6.7, 0.2, D)
    h.dazu("zwerchhaus", (o(5.2, -0.8), o(10.0, -0.8)), 0.25, 4.55, 6.3, 10.1, [(2.4, 1.45, 7.1, 9.3)], "walm", 2.7, 4.5, stoff=P, dach=D, ueber=0.45, stein=P)
    for x in (5.3, 9.9):
        h.dazu("turm", o(x, -1.15), 0.42, 5.95, seiten=8, nach=194, reihen=[], stoff=P, stein=S, helm=None, sockel=False)
    h.dazu("podest", W0, 0.0, 5.0, 2.4, 2.0, P, S)
    h.dazu("bruestung", [o(0.1, 0.0), o(0.1, -2.3), o(5.0, -2.3)], 2.0, "mauer", P, 0.95, pfosten=0.0)
    # Haus 27: Walmdach, geschweifter Giebel mit rundem Erker
    dachkasten(h, 12, 10.0, 18.6, 1.0, 17.5, [(-0.45, 9.45), (4.3, 14.4)], D2)
    h.dazu("pult", R1, 0.1, 3.6, 0.55, 5.85, 6.6, 0.15, D2)
    h.dazu("giebelwand", R2, [(0.0, 0.0), (0.2, 1.6), (0.25, 3.1), (0.75, 3.75), (1.6, 4.1), (3.0, 4.1), (4.0, 3.75), (4.5, 3.1), (4.55, 1.6), (4.8, 0.0)], GG, [(2.3, 1.15, 0.9, 3.0)], y=6.0, first=(2.4, 4.0), tiefe=3.5, stein=S, kante=0.16)
    h.dazu("turm", h.bei(R2, 2.6, 0.2), 1.75, 5.2, seiten=12, nach=194, reihen=[(2.75, 2.1, 0.75)], wo=(194, 164, 224, 134), stoff=G, stein=S, rahmen=W, helmstoff="Glatt#8a4d44", helm=[(1.12, 0), (0.95, 0.28), (0.6, 0.5), (0.02, 0.68)], spitze=0.0)
    h.dazu("podest", 12, 10.05, 18.3, 1.3, 2.0, G, S)
    h.dazu("bruestung", [o(10.15, -1.2), o(18.2, -1.2), o(18.2, 0.6)], 2.0, "mauer", GG, 0.9, pfosten=0.0)
    h.dazu("kamin", o(9.6, 6.0), 9.7, 15.6, f=12)
    h.dazu("kamin", o(15.6, 5.5), 9.7, 15.4, f=12)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=tuple(range(12, 22)), rueckwand=P)


@V.haus("goe28", "Inrc", "414_5656")
def goe28(h):
    """Goetheallee 28. Foto Villa Lürmann Goetheallee 28 Dresden.JPG von Osten (Vogesenweg). ANNAHME: Nord-, West- und Südseite, rechtes Drittel der Ostseite hinter der Fichte. Stuck um das Ovalfenster als glatter Rahmen"""
    P, S, D, HZ, W = "Putz#cdc09c", "Stein#a9a28c", "Dach#6b4c44", "Holzdunkel", "Fensterweiss"
    A = stil(P, [(2.9, 0.8, 2.25), (6.8, 0.8, 1.95)], sockel=2.6, stein=S, rahmen=W, b=1.15, sockelstoff=S, baender=[(2.55, 0.2, 0.08)])
    h.traufen({(21, 23): 5.4, (0, 3): 5.4, (9, 11): 5.7}, sonst=10.35)
    h.rundum(A, {14: [e(2.7), e(6.75, je={0: dict(b=1.2), 1: dict(b=2.0, form="rund", fh=2.3)})], 13: [e(0.6, b=0.75)], 12: [e(1.4, b=1.0)], 15: [], 16: [], 17: [e(1.2)], 18: [], 19: [], 0: [], 1: [], 2: [], 22: [], 23: []})
    dachkasten(h, 14, -0.9, 12.7, 0.0, 15.6, [(-0.7, 10.3), (0.4, 11.6), (6.6, 16.4)], D)
    m = 3.4
    K = [(-0.15, 0.0), (-0.15, 2.7), (m, 6.5), (6.95, 2.7), (6.95, 0.0)]
    h.dazu("giebelwand", 14, K, P, [(m - 1.05, 0.95, 0.75, 2.35), (m, 0.95, 0.75, 2.35), (m + 1.05, 0.95, 0.75, 2.35), (m, 0.85, 3.65, 4.6, "auge")], y=10.35, first=(m, 6.4), tiefe=7.0, t=-0.35, stein=S, rahmen=W, holz=HZ, kante=0.05,
           fach=[(-0.15, 0.12, 6.95, 0.12, 0.28), (-0.15, 0.62, 6.95, 0.62), (-0.15, 2.85, 6.95, 2.85, 0.28), (-0.15, 1.6, m - 1.6, 1.6), (m + 1.6, 1.6, 6.95, 1.6)] + [(x, 0.1, x, 2.8) for x in (0.0, 0.85, m - 1.6, m + 1.6, 6.0, 6.8)])
    h.dazu("ortgang", 14, K[1:4], 0.7, y=10.35, stoff=D, holz=HZ, t=-0.35, brett=0.32)
    h.dazu("kamin", h.bei(14, 1.0, 6.0), 12.0, 17.6, f=14)
    return dict(dach=D, giebelstoff=P, ohnedach=(1, 3), rueckwand=P)


@V.haus("goe34", "JMqC", "416_5656")
def goe34(h):
    """Goetheallee 34. Foto Goetheallee 34 Dresden 2.JPG von Nordosten. ANNAHME: Nordwest-, Südwest- und Südostseite, Mitte hinter der Fichte"""
    P, S, D, HZ, GR, W = "Putz#c6c9ca", "Stein#b9bbb8", "Dach#5d4c49", "Glatt#6d4038", "Glatt#2f3b36", "Fensterweiss"
    A = stil(P, [(0.9, 0.35, 2.05)], sockel=0.7, stein=S, rahmen=W, b=1.1, sockelstoff=S)
    T = {**A, "reihen": [{**A["reihen"][0], "y": 0.5, "br": 2.95, "fh": 2.1}, {**A["reihen"][0], "y": 7.7, "br": 0.45, "fh": 1.35}], "baender": [(7.55, 0.22, 0.1), (9.75, 0.2, 0.08)]}
    aus = dict(art="-")
    h.traufen({(1, 3): 10.6, 8: 4.3, 9: 4.3, 11: 4.3, 13: 4.3, 10: 4.3, 12: 4.3}, sonst=5.5)
    h.rundum(A, {1: dict(T, achsen=[e(1.9, je={0: dict(b=1.3, dach="dreieck"), 1: aus}), e(0.85, b=0.85, je={0: aus}), e(2.95, b=0.85, je={0: aus})]), 2: dict(T, achsen=[e(1.5, b=0.85), e(4.1, b=0.85)]), 3: dict(T, achsen=[e(1.9, b=0.85)]),
                 0: [], 4: [], 9: [e(1.7)], 10: [], 11: [e(1.5, br=0.1, fh=2.3), e(3.7, br=0.1, fh=2.3)], 12: [], 13: [e(1.8)]})
    h.front(h._pkt(9, 12.4, 7.1), h._pkt(9, 12.4, 1.5), {**T, "oben": 10.66, "achsen": [], "reihen": A["reihen"]})
    h.dazu("steinfeld", 1, [(1.05, 1.35, 0.0, 2.35), (2.45, 2.75, 0.0, 2.35), (0.95, 2.85, 2.35, 2.75)], S, 0.14)
    h.dazu("steinfeld", 1, [(1.35, 2.45, 0.0, 2.35)], GR, 0.03)
    K = [(-0.2, 0.0), (-0.2, 2.1), (2.6, 3.9), (5.4, 2.1), (5.4, 0.0)]
    h.dazu("giebelwand", 11, K, P, [(1.55, 1.05, 0.1, 2.15), (3.65, 1.05, 0.1, 2.15)], y=4.3, first=(2.6, 3.8), tiefe=5.0, stein=S, rahmen=W, kante=0.05)
    h.dazu("ortgang", 11, K[1:4], 1.5, y=4.3, stoff=D, holz=HZ, brett=0.36, seite=0.6)
    h.dazu("laube", 11, 0.1, 5.1, 0.85, 1.5, 3.35, 2, None, HZ, None, unterbau=S, pfosten=0.17)
    h.dazu("laube", 11, 0.1, 5.1, 4.3, 1.5, 0.98, 2, "brett", HZ, None, kragen=False)
    for f, y0, y1, X in ((11, 4.45, 6.4, (0.75, 2.35, 2.85, 4.45)), (11, 1.0, 3.3, (0.7, 2.3, 2.9, 4.5)), (9, 1.25, 3.3, (0.85, 2.55)), (13, 1.25, 3.3, (0.95, 2.65))):
        h.dazu("steinfeld", f, [(x - 0.24, x + 0.24, y0, y1) for x in X], GR, 0.05, fern=False)
    return dict(dach=D, giebelstoff=P, rueckwand=P, tuer=[(1, 1.9, 0.0)])


@V.haus("goe36", "JdM3", "416_5656")
def goe36(h):
    """Goetheallee 36, Villa Bartheldes. Foto Villa Bartheldes Goetheallee 36 Dresden 1.JPG von Osten. ANNAHME: Nordwest- und Südwestseite"""
    P, S, D, HZ = "Putz#dcbd58", "Stein#aea995", "Dach#707173", "Holzdunkel"
    A = stil(P, [(1.5, 0.75, 2.3, dict(dach="dreieck")), (5.6, 0.75, 2.1, dict(dach="gerade"))], sockel=1.35, stein=S, rahmen="Fensterdunkel", b=1.1, sockelstoff=S, baender=[(1.3, 0.2, 0.09), (5.2, 0.22, 0.08), (5.95, 0.12, 0.05)])
    h.traufen({}, sonst=9.65)
    aus = dict(art="-")
    h.rundum(A, {15: [e(2.75)], 16: [], 17: [e(2.87, je={1: aus}), e(2.3, b=0.8, je={0: aus}), e(3.45, b=0.8, je={0: aus})], 14: [e(2.8)], 13: [], 12: [], 11: [e(2.05)], 10: [], 9: [e(1.3)], 1: [e(1.4, b=0.9)], 3: [], 5: [], 6: []})
    m = h.lang(17) / 2
    K = [(-0.35, 0.0), (m, 2.25), (2 * m + 0.35, 0.0)]
    h.dazu("giebelwand", 17, K, P, [(m, 0.75, 0.25, 1.4)], y=9.6, first=(m, 2.15), tiefe=5.0, stein=S, kante=0.05)
    h.dazu("ortgang", 17, K, 0.95, y=9.6, stoff=D, holz=HZ, sprengwerk=0.55, seite=0.75)
    h.dazu("ueberstand", 0.75, 0.3, HZ, D, 0.95)
    h.dazu("eckquader", (15, 17, 14, 11, 0, 2), S, 0.42, 0.75, 0.5)
    h.dazu("kamin", h.bei(15, 4.0, 6.0), 12.0, 14.4, f=15, stoff=S)
    return dict(dach=D, giebelstoff=P, rueckwand=P)


@V.haus("goe41", "DSjh", "414_5656")
def goe41(h):
    """Goetheallee 41. Foto Goetheallee 41 Dresden.JPG von Süden. ANNAHME: West-, Ost- und Nordseite. Stuckgehänge weggelassen"""
    P, S, D, W = "Putz#c9c6c3", "Stein#bdbab3", "Dach#a55b3e", "Fensterweiss"
    A = stil(P, [(2.2, 0.7, 2.45, dict(form="korb")), (6.1, 0.85, 1.95)], sockel=2.0, stein=S, rahmen=W, b=1.05, sockelstoff=P, baender=[(1.95, 0.2, 0.08)])
    h.traufen({(3, 5): 5.55, (7, 9): 5.55, 0: 5.4, 13: 5.4}, sonst=10.0)
    o = lambda x, t: h._pkt(6, x, t)
    gross = lambda x: e(x, je={0: dict(b=2.35, fh=2.45, br=0.55, form="gerade", teilung="drei")})
    h.rundum(A, {1: "weg", 3: [], 6: "weg", 10: "weg", 2: [], 5: [], 7: [], 9: [], 4: [gross(2.15)], 8: [gross(1.95)]})
    H, aus = (o(-4.9, 0.0), o(12.8, 0.0)), dict(art="-")
    tuer = {0: aus, 1: dict(br=0.05, fh=2.75, b=1.2)}
    h.front(*H, {**A, "oben": 10.06, "achsen": [e(2.7, je=tuer), e(6.55), e(9.0), e(11.45), e(15.05, je=tuer)]})
    h.front(o(-4.9, 16.5), o(-4.9, 11.3), {**A, "oben": 5.46, "reihen": A["reihen"][:1], "achsen": [e(2.6)]})
    h.front(o(-4.9, 11.3), o(-4.9, 0.0), {**A, "oben": 10.06, "achsen": [e(x) for x in (2.0, 5.6, 9.2)]})
    h.front(o(5.4, 11.3), o(-4.9, 11.3), {**A, "oben": 10.06, "achsen": [e(x, je={0: aus}) for x in (2.5, 5.2, 7.9)]})
    for a, b in ((3, 5), (7, 9)):
        h.dazu("altan", h.zug(a, b), 5.55, "gitter", S)
        L = h.lang(a + 1)
        h.dazu("steinfeld", a + 1, [(0.05, 0.42, 2.1, 5.2), (0.55, 0.9, 2.1, 5.2), (L - 0.42, L - 0.05, 2.1, 5.2), (L - 0.9, L - 0.55, 2.1, 5.2)], S, 0.1)
    dachkasten(h, 6, -4.9, 12.8, 0.0, 11.3, [(-0.6, 10.05), (5.65, 15.7)], D)
    dachkasten(h, 6, -4.9, 5.4, 11.3, 16.5, [(-0.2, 5.45), (2.6, 6.8)], D)
    for x in (3.6, 6.2, 8.8, 11.4, 14.0):
        h.dazu("zwerchhaus", H, x - 0.85, x + 0.85, 10.6, 12.0, [(x, 0.8, 10.95, 12.25, "gerade")], "segment", 0.75, 3.0, t=0.55, stoff="Putz#d2d0cb", stein="Putz#d2d0cb", rahmen=W, dach=D, ueber=0.18)
    h.dazu("steinfeld", H, [(x - 0.45, x + 0.45, 0.6, 1.6) for x in (6.55, 9.0, 11.45)], "Glatt#2c2f31", 0.02, fern=False)
    h.dazu("kamin", h.bei(H, 6.5, 5.0), 13.5, 16.8, f=6)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(1, 3, 4, 5, 7, 8, 9), kranz_dazu=[(10.0, [o(5.4, 11.3), o(-4.9, 11.3), o(-4.9, 0.0)])], rueckwand=P)


@V.haus("goe49", "JJUh", "414_5656")
def goe49(h):
    """Goetheallee 49. Foto Goetheallee 49 Dresden 1.JPG von Südwesten. ANNAHME: Nord- und Ostseite, rechtes Drittel der Südseite hinter der Säuleneibe, Durchmesser des Spitzturms"""
    P, S, D, HZ, FW = "Putz#cfc3a6", "Stein#aba391", "Dach#9a553f", "Glatt#573731", "Putz#d3c9b6"
    A = stil(P, [(1.7, 0.8, 2.15, dict(form="korb")), (5.7, 0.8, 2.05, dict(form="korb"))], sockel=1.4, stein=S, rahmen="Fensterrot", b=1.15, sockelstoff=S)
    h.traufen({(0, 1): 9.5, 12: 9.5, 13: 9.5, 4: 8.9, (5, 6): 9.6}, sonst=10.4)
    h.rundum(A, {8: [e(3.3, b=2.0, teilung="drei"), e(8.3)], 7: [e(2.6)], 6: [e(1.35, b=0.9)], 5: [e(1.6), e(4.2)], 9: [], 10: [e(1.2, b=0.9)], 4: [], 1: []})
    fachwerk(h, 8, [0.1 + 0.92 * i for i in range(8)], ((0.0, 6.7, 9.35), (0.0, 6.7, 10.25)), 9.3, 10.3, HZ, 0.16)
    fachwerk(h, 7, [0.1 + 0.98 * i for i in range(6)], (9.35, 10.25), 9.3, 10.3, HZ, 0.16)
    h.dazu("ueberstand", 0.85, 0.45, HZ, D, 0.9)
    # Holzgiebel über der zweiten Achse
    F = quer(h, 8, 6.9, 10.6, 0.7)
    h.dazu("zwerchhaus", F, 0.0, 3.7, 9.2, 13.0, [(1.05, 1.15, 10.7, 12.4), (2.65, 1.15, 10.7, 12.4)], "walm", 1.9, 6.0, stoff=FW, stein=HZ, rahmen="Fensterrot", dach=D, ueber=0.6)
    fachwerk(h, F, (0.1, 0.42, 1.85, 3.28, 3.6), (9.35, 10.5, 12.55, 12.9), 9.25, 12.95, HZ, 0.17)
    h.dazu("laube", F, 0.3, 3.4, 9.45, 0.3, 1.0, 3, "docken", HZ, None, kragen=False, fern=False)
    for x in (0.2, 3.5):
        h.dazu("steinfeld", quer(h, 8, 6.9 + x - 0.1, 6.9 + x + 0.1, 0.0), [(0.0, 0.2, 8.0, 9.3)], HZ, 0.5)
    h.dazu("knauf", h.bei(F, 1.85, 1.6), 14.8, 1.8)
    dachkasten(h, 8, -2.85, 1.5, 5.2, 10.9, [(-0.7, 9.4), (2.17, 11.4)], D)
    h.dazu("turm", h._pkt(8, -1.2, 7.4), 1.75, 11.3, seiten=8, nach=211, y0=9.0, kragen=0.05, reihen=[(9.9, 0.9, 0.6)], stoff=FW, stein=HZ, rahmen="Fensterrot", helmstoff=D, helm=[(1.25, 0), (0.92, 0.45), (0.02, 4.3)], baender=[(9.3, 0.2, 0.05), (11.0, 0.2, 0.05)], spitze=1.3)
    h.dazu("zwerchhaus", 8, 4.15, 5.55, 11.3, 12.6, [(4.85, 0.85, 11.5, 12.5)], "dreieck", 1.0, 2.6, t=1.0, stoff=HZ, stein=HZ, rahmen="Fensterweiss", dach=D, ueber=0.3)
    h.dazu("kamin", h.bei(8, 6.6, 5.5), 15.0, 18.0, f=8)
    return dict(dach=D, giebelstoff=P, ohnedach=(2,), ohnegiebel=tuple(range(len(h.teile))), rueckwand=P)


@V.haus("goe51", "BzJx", "414_5656")
def goe51(h):
    """Goetheallee 51. Foto Goetheallee 51 Dresden 3.JPG von Süden. ANNAHME: West- und Nordseite, Holzwerk der Ostseite nur angedeutet"""
    P, S, D, HR = "Putz#c6b48d", "Stein#a8a08a", "Dach#9d4c40", "Glatt#6b332d"
    A = stil(P, [(0.7, 0.8, 2.35), (5.15, 0.85, 2.05)], sockel=0.8, stein=S, rahmen="Fensterrot", b=1.1, sockelstoff=S)
    h.traufen({(0, 1): 4.8, (11, 12): 4.8, (6, 8): 10.4}, sonst=8.5)
    aus = dict(art="-")
    h.rundum(A, {4: [e(1.7, b=0.85, je={0: aus}), e(3.75, je={1: aus}), e(6.2), e(8.75)], 5: [], 6: [], 7: [e(1.9), e(5.0), e(7.8)], 11: [], 12: []})
    m = 6.9
    h.dazu("giebelwand", 4, schweif(m, [(3.95, 0.0), (3.95, 2.0), (3.75, 2.1), (3.6, 3.6), (2.15, 6.3, -0.14), (2.1, 7.6), (1.6, 7.6), (1.45, 7.15), (0.5, 7.0), (0.4, 7.4), (0.0, 7.4)], 6), P, [(m + x, 0.75, 5.0, 6.1) for x in (-0.95, 0.0, 0.95)], y=8.5, first=(m, 6.9), tiefe=7.0, stein=S, kante=0.16, kappe=((m - 1.85, 7.6, "zapfen"), (m + 1.85, 7.6, "zapfen")))
    h.dazu("steinfeld", 4, [(x - 0.55, x + 0.55, 3.95, 4.6) for x in (3.75, 6.2, 8.75)], S, 0.05)
    h.dazu("erker", *h.f(4), 6.55, 2.5, 9.2, 12.0, [(9.9, 11.6)], HR, 0.7, D, "Fensterrot", HR)
    # Erker in der Ecke: unten gemauert, darüber dunkelrotes Holz
    F = quer(h, 6, -0.1, 2.7, 2.35)
    h.front(*F, {**A, "oben": 5.2, "reihen": A["reihen"][:1], "achsen": [e(1.4, b=1.7, form="rund", fh=2.4)]})
    h.front(F[1], h._pkt(6, 2.7, 0.0), {**A, "oben": 5.2, "reihen": A["reihen"][:1], "achsen": []})
    h.dazu("steinfeld", F, [(0.4, 2.4, 0.75, 1.35)], S, 0.06)
    h.dazu("zwerchhaus", F, -0.05, 2.85, 5.15, 8.9, [(0.75, 1.0, 6.1, 8.4), (2.0, 1.0, 6.1, 8.4)], "pult", 1.0, 1.7, stoff=HR, stein=HR, dach=D, ueber=0.3)
    h.dazu("zwerchhaus", F, 0.1, 2.6, 9.3, 12.5, [(1.35, 1.3, 10.3, 12.2, "korb")], "walm", 1.3, 4.5, t=1.4, stoff=HR, stein=S, rahmen="Fensterrot", dach=D, ueber=0.35)
    # Dach nach Foto und Luftbild: Walm hinter dem Schweifgiebel, quer dazu der Ostflügel mit Holzgiebel
    q = lambda x, t, y: (*h._pkt(4, x, t), y)
    dachkasten(h, 4, 0.0, 13.0, 0.25, 12.8, [(-0.4, 8.5), (6.3, 15.4)], D)
    dachkasten(h, 4, 2.8, 14.0, 8.0, 18.9, [(-0.4, 8.5), (5.45, 14.4)], D)
    h.dazu("dachstueck", [(q(6.6, 1.4, 9.95), q(19.4, 1.4, 9.95), q(19.4, 6.75, 15.9)), (q(6.6, 1.4, 9.95), q(19.4, 6.75, 15.9), q(6.6, 6.75, 15.9)),
                          (q(19.4, 12.1, 9.95), q(6.6, 12.1, 9.95), q(6.6, 6.75, 15.9)), (q(19.4, 12.1, 9.95), q(6.6, 6.75, 15.9), q(19.4, 6.75, 15.9))], D)
    h.dazu("giebelwand", 7, [(0.0, 0.0), (4.85, 5.35), (9.7, 0.0)], P, [(3.9, 0.9, 1.0, 2.6), (5.8, 0.9, 1.0, 2.6)], y=10.4, stein=HR, holz=HR, kante=0.05, fach=[(0.3, 0.12, 9.4, 0.12, 0.26), (2.5, 2.8, 7.2, 2.8, 0.2), (3.2, 0.1, 3.2, 2.8), (4.85, 0.1, 4.85, 5.2), (6.5, 0.1, 6.5, 2.8), (1.7, 0.1, 1.7, 1.8), (8.0, 0.1, 8.0, 1.8)])
    h.dazu("ortgang", 7, [(0.0, 0.0), (4.85, 5.35), (9.7, 0.0)], 0.6, y=10.4, stoff=D, holz=HR)
    h.dazu("laube", 7, 2.9, 7.0, 5.1, 0.9, 2.7, 3, "brett", HR, ("pult", D, 0.5))
    h.front(h.f(11)[0], h.bei(1, 3.3), {**A, "oben": 8.56, "achsen": []})
    tafel(h, h.f(1), 3.3, h.lang(1), 4.75, 8.56, P, [(5.0, 1.1, 1.25, 3.3), (7.6, 1.1, 1.25, 3.3)], stein=S, rahmen="Fensterrot")      # Obergeschoss über dem niedrigen Vorbau
    h.dazu("kamin", h.bei(6, 1.6, 4.0), 13.0, 17.0, f=6)
    return dict(dach=D, giebelstoff=P, ohnedach=(1, 2, 3), ohnegiebel=(1, 2, 3), kranz_umriss=True, teiltraufe={3: 8.5}, rueckwand=P)


@V.haus("goe53", "CQCq", "414_5656")
def goe53(h):
    """Goetheallee 53, kleines Fachwerkhaus. Foto Goetheallee 53 Dresden 2.JPG von Süden. ANNAHME: Nord- und Westseite, Erdgeschoss der Straßenseite hinter der Mauer"""
    K, S, D, HZ, T = "Klinker#a88c60", "Stein#a59d8a", "Dach#46474c", "Glatt#2e2a27", "Putz#c9a27a"
    A = stil(K, [(0.6, 0.8, 1.75)], sockel=0.5, stein=S, rahmen="Fensterdunkel", b=0.95, sockelstoff=S)
    h.traufen({8: 3.7}, sonst=5.05)
    h.rundum(A, {8: [e(1.8), e(4.4)], 9: [e(1.3, b=0.75), e(2.5, b=0.75)], 10: [e(1.4, b=1.6, fh=2.0, br=0.5, teilung="drei"), e(3.8, b=1.6, fh=2.0, br=0.5, teilung="drei")], 11: [e(2.9)], 1: [], 2: [], 3: [], 4: [], 6: []})
    m = 3.1
    KO = [(-0.1, 0.0), (-0.1, 1.35), (m, 3.75), (6.3, 1.35), (6.3, 0.0)]
    x4 = [(0.1 + 1.5 * i, 0.15, 1.6 + 1.5 * i, 1.0) for i in range(4)]
    h.dazu("giebelwand", 8, KO, K, [(m - 0.55, 0.9, 1.15, 2.35), (m + 0.55, 0.9, 1.15, 2.35)], y=3.7, first=(m, 3.65), tiefe=5.4, t=-0.12, stein=HZ, holz=HZ, kante=0.05, balkenbreit=0.17,
           fach=[(-0.1, 0.1, 6.3, 0.1, 0.26), (-0.1, 1.05, 6.3, 1.05, 0.2), (1.4, 2.45, 4.8, 2.45, 0.2)] + [(x, 0.1, x, 1.05) for x in (0.05, 1.6, m, 4.6, 6.15)] + x4 + [(c, b, a, d_) for a, b, c, d_ in x4] + [(x, 1.1, x, 2.4) for x in (1.3, m - 1.15, m + 1.15, 4.9)] + [(m, 2.5, m, 3.6)])
    h.dazu("ortgang", 8, KO[1:4], 1.2, y=3.7, stoff=D, holz=HZ, sprengwerk=0.35, seite=0.8, t=-0.12, brett=0.3)
    for f in (7, 9):
        L = h.lang(f)
        fachwerk(h, f, [0.08 + (L - 0.16) * i / 4 for i in range(5)], (3.75, 4.75), 3.7, 4.9, HZ, 0.17)
    h.dazu("steinfeld", 8, [(x - 0.12, x + 0.12, 3.35, 3.65) for x in (0.4, 1.5, 2.6, 3.7, 4.8, 5.9)], S, 0.25, fern=False)
    h.dazu("ueberstand", 0.8, 0.5, HZ, D, 0.9)
    h.dazu("laube", 10, 0.05, 5.25, 3.05, 2.4, 2.1, 4, "brett", HZ, ("pult", D, 0.8), pfosten=0.13)
    h.dazu("steinfeld", quer(h, 10, 0.05, 5.25, 2.42), [(0.0, 5.2, 2.7, 3.15)], T, 0.05)
    h.dazu("steinfeld", quer(h, 10, 0.05, 5.25, 2.2), [(5.0, 5.2, 0.0, 2.8), (2.5, 2.65, 0.0, 2.8)], T, 0.2)
    h.dazu("kamin", h.bei(9, 3.4, 1.6), 5.4, 8.4, f=9, stoff=T, b=0.9)
    return dict(dach=D, giebelstoff=K, ohnegiebel=tuple(range(len(h.teile))), kranz_ohne=(8,), rueckwand=K)


@V.haus("goe61", "DQ0D", "416_5656")
def goe61(h):
    """Goetheallee 61. Foto Goetheallee 61 Dresden.JPG von Westen. ANNAHME: Nordwest-, Nordost- und Südostseite"""
    P, S, D, W = "Putz#cdb39d", "Stein#b3b0a2", "Dach#9b553f", "Fensterweiss"
    A = stil(P, [(1.35, 0.75, 2.05, dict(dach="gerade")), (5.4, 0.6, 1.6)], sockel=1.1, stein=S, rahmen=W, b=1.15, sockelstoff=S, baender=[(1.05, 0.18, 0.07)])
    h.traufen({(6, 10): 8.0, (0, 4): 6.3}, sonst=5.2)
    h.rundum(A, {5: [e(2.05)], 6: [], 7: [e(1.2, b=1.0)], 8: [e(1.4, b=1.2, je={0: dict(dach="segment")})], 9: [e(1.25, b=0.75)], 10: [], 11: [e(2.0)], 3: [e(0.9, je={0: dict(art="tuer", ab=1.1, bis=3.6, b=1.15, form="rund")})], 1: [], 2: [], 4: []})
    E_ = [tuple(p) for p in h.zug(6, 10)]
    o = lambda x, t: h._pkt(5, x, t)
    ring = [tuple(np.array(p) + (np.array(p) - np.array(o(7.0, 0.8))) * 0.13) for p in E_[1:-1]] + [o(10.6, 1.2), o(10.3, 3.0), o(3.7, 3.0), o(3.4, 1.2)]
    h.dazu("dachstueck", [((*a, 8.0), (*b, 8.0), (*o(7.0, 0.8), 11.2)) for a, b in zip(ring, ring[1:] + ring[:1])], D)
    h.dazu("knauf", o(7.0, 0.8), 11.1, 1.2, S)
    h.dazu("gesims", 5.25, 0.2, 0.08, E_, S)
    for f, x in ((5, 2.05), (11, 2.0)):
        h.dazu("zwerchhaus", f, x - 1.0, x + 1.0, 5.55, 7.35, [(x - 0.45, 0.72, 5.85, 7.15), (x + 0.45, 0.72, 5.85, 7.15)], "pult", 0.2, 2.2, t=0.05, stoff=S, stein=S, rahmen=W, dach=D, ueber=0.15)
    h.dazu("steinfeld", 8, [(0.0, 0.18, 1.1, 7.8), (2.62, 2.8, 1.1, 7.8)], S, 0.04)
    h.dazu("pult", 3, 0.0, 1.8, 0.7, 3.9, 4.6, 0.2, D)
    h.dazu("eckquader", (5, 11), S)
    h.dazu("kamin", o(4.3, 4.0), 9.0, 13.6, f=5, stoff=P)
    return dict(dach=D, giebelstoff=P, rueckwand=P, tuer=[(3, 0.9, 0.0)])


# ---------------------------------------------------------------------- Händelallee und Waldparkstraße
@V.haus("hae6", "Fmfx", "414_5656")
def hae6(h):
    """Händelallee 6. Foto Händelallee 6 Dresden.JPG von Osten. ANNAHME: Nord-, West- und Südseite, linkes Ende der Straßenseite hinter der Tanne. Bemalte Friesfelder als glatte braune Flächen"""
    P, S, D, HZ, B = "Putz#cd9f45", "Stein#c3bca8", "Dach#5c6068", "Holzdunkel", "Putz#7d5a3c"
    A = stil(P, [(0.75, 0.8, 2.2), (5.1, 0.85, 2.05)], sockel=0.6, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=S, baender=[(1.4, 0.16, 0.05), (5.75, 0.2, 0.08)])
    h.traufen({}, sonst=9.4)
    gross = dict(b=2.5, form="korb", fh=2.6, teilung="drei")
    h.rundum(A, {5: [e(1.6, je={0: dict(art="loggia", o=1, bb=2.7, ab=0.0, bis=3.75, bogen="korb", b=1.4, platte=0), 1: dict(art="loggia", o=1, bb=2.8, ab=0.75, bis=3.1, bogen="gerade", b=2.2, platte=0)}), e(5.3), e(7.65), e(11.8, je={0: gross, 1: dict(gross, fh=2.3)})]})
    h.dazu("steinfeld", 5, [(0.0, 15.4, 8.15, 9.2)], B, 0.03)
    fachwerk(h, 5, [0.1, 3.2, 5.0, 6.0, 6.9, 7.9, 8.8, 10.4, 11.8, 13.3, 15.25], (8.15, 9.2), 8.1, 9.3, HZ, 0.17)
    for f in (0, 4):
        L = h.lang(f)
        fachwerk(h, f, [0.1 + (L - 0.2) * i / 8 for i in range(9)], (8.15, 9.2), 8.1, 9.3, HZ, 0.17)
    # Holzlaube im Obergeschoss über dem Bogen
    h.dazu("laube", 5, 0.05, 3.2, 4.95, 0.55, 3.2, 2, "brett", HZ, None, pfosten=0.17)
    F = quer(h, 5, 0.05, 3.2, 0.56)
    h.dazu("steinfeld", F, [(0.12 + 0.75 * i, 0.72 + 0.75 * i, 5.25, 5.6) for i in range(4)], P, 0.02, fern=False)
    h.dazu("bruestung", [h._pkt(5, 0.2, -0.05), h._pkt(5, 3.0, -0.05)], 0.6, "steindocken", S, 0.95)
    dachkasten(h, 5, -0.2, 3.5, -0.6, 3.6, [(-0.25, 9.35), (0.7, 11.0), (1.8, 11.35)], "Dach#7c828a")
    h.dazu("knauf", h.bei(5, 3.0, 0.4), 10.7, 1.2)
    h.dazu("zwerchhaus", 5, 5.9, 8.1, 9.9, 10.75, [(6.6, 0.7, 10.0, 10.8, "korb"), (7.4, 0.7, 10.0, 10.8, "korb")], "dreieck", 0.75, 3.6, t=0.35, stoff=HZ, stein=HZ, rahmen="Fensterweiss", dach=D, ueber=0.35)
    h.dazu("eckquader", (5,), S)
    h.dazu("ueberstand", 0.6, 0.3, HZ, D, 0.95)
    return dict(dach=D, giebelstoff=P, rueckwand=P)


@V.haus("hae8", "B754", "414_5656")
def hae8(h):
    """Händelallee 8, Villa Kraft. Foto Villa Kraft Händelallee 8 Dresden.jpg von Osten. ANNAHME: Nord-, West- und Südseite. Dach nach dem Foto als Walm hinter dem Schweifgiebel"""
    P, S, D, Z = "Putz#c9c8c5", "Stein#aaa598", "Dach#5f554d", "Dach#a2553e"
    A = stil(P, [(2.5, 0.6, 2.4, dict(form="rund")), (6.5, 0.75, 2.0, dict(form="rund"))], sockel=0.5, stein=P, rahmen="Fensterweiss", b=1.15, sockelstoff=S)
    h.traufen({(13, 16): 6.5, 5: 5.5, 4: 5.5, 6: 5.5, 0: 10.4, 17: 10.4, (7, 12): 10.4}, sonst=10.4)
    o = lambda x, t: h._pkt(17, x, t)
    aus = dict(art="-")
    h.rundum(A, {17: "weg", 13: [], 16: [], 8: [], 9: [], 11: [], 4: [], 6: [], 1: [], 3: [],
                 15: [e(2.05, je={1: aus, 0: dict(art="loggia", o=1, bb=3.3, ab=0.6, bis=3.3, bogen="korb", b=1.2, platte=0)})],
                 14: [e(1.55, b=1.0, je={1: aus}), e(4.3, je={1: aus, 0: dict(art="loggia", o=1, bb=1.3, ab=0.6, bis=3.2, bogen="rund", b=0.8, platte=0)})]})
    h.front(o(-5.9, 0.0), o(5.4, 0.0), {**A, "oben": 10.46, "achsen": [e(3.45, je={0: aus, 1: dict(br=0.05, fh=2.7)}), e(7.8)]})
    h.front(o(-5.9, 2.5), o(-5.9, 0.0), {**A, "oben": 10.46, "achsen": []})
    F = (o(-5.9, 0.0), o(5.4, 0.0))
    m = 5.65
    h.dazu("giebelwand", F, schweif(m, [(3.3, 0.0), (3.35, 2.35), (2.6, 2.75), (2.2, 3.6, 0.12), (1.75, 4.6), (1.1, 4.9), (1.0, 5.3), (0.75, 5.8, -0.1), (0.35, 6.2), (0.27, 6.7), (0.0, 6.7)], 6), P, [(m - 0.7, 0.85, 0.1, 1.8), (m + 0.6, 0.85, 0.1, 1.8)], y=10.4, first=(m, 5.9), tiefe=6.5, stein=P, kante=0.14, kappe=((m, 6.7, "zapfen"),))
    dachkasten(h, 17, -5.9, 5.4, 0.0, 13.2, [(-0.55, 10.35), (0.5, 11.2), (5.6, 16.3)], D)
    dachkasten(h, 17, 5.0, 8.5, 7.4, 13.2, [(-0.4, 10.35), (1.75, 12.0)], D)
    # Rückwand über dem niedrigen Anbau und dessen Pultdach
    h.front(o(5.4, 13.2), o(-1.3, 13.2), {**A, "oben": 10.46, "achsen": []})
    a, b, c, d = (*o(-1.55, 15.1), 5.5), (*o(5.6, 15.1), 5.5), (*o(5.6, 13.15), 6.5), (*o(-1.55, 13.15), 6.5)
    h.dazu("dachstueck", [(a, b, c), (a, c, d)], D)
    # Loggia mit Terrasse, schräger Flügel mit eigenem kleinen Giebel
    h.dazu("altan", [h._pkt(14, 3.35, 0.0), h.f(14)[1], h.f(15)[1], h.f(16)[1]], 6.5, "gitter", P)
    G = (h._pkt(14, 0.0, 0.0), h._pkt(14, 3.3, 0.0))
    h.dazu("giebelwand", G, schweif(1.65, [(1.65, 0.0), (1.7, 0.45), (1.25, 1.0), (0.9, 1.9, -0.12), (0.5, 2.25), (0.4, 2.6), (0.0, 2.6)], 6), P, y=6.45, first=(1.65, 2.2), tiefe=4.5, stein=P, kante=0.14, kappe=((1.65, 2.6, "zapfen"),))
    h.dazu("bruestung", [h._pkt(15, 0.3, -0.05), h._pkt(15, 3.8, -0.05)], 2.35, "steindocken", S, 0.8)
    # Gestufter Strebepfeiler rechts am Loggiaerker, die Absätze mit roten Ziegeln gedeckt
    for t, y0, y1 in ((0.95, 2.05, 3.3), (0.55, 4.8, 6.1)):
        h.dazu("steinfeld", 16, [(0.0, 0.6, -0.6, y0 + 0.02)], P, t)
        h.dazu("pult", 16, 0.0, 0.6, t, y0, y1, 0.07, Z, P)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 2, 3), teiltraufe={0: 10.4}, kranz_umriss=True, kranz_ohne=(13, 14, 15, 16), rueckwand=P)


@V.haus("hae10", "GFrd", "414_5656")
def hae10(h):
    """Händelallee 10. Foto Händelallee 10 10-2012.jpg von Osten. ANNAHME: Nord-, West- und Südseite, Straßenseite hinter der Blaufichte"""
    K, S, D, L, W = "Klinker#8d5b49", "Stein#c2b592", "Dach#606062", "Glatt#dadad4", "Fensterweiss"
    A = stil(K, [(0.1, 0.1, 2.9), (4.35, 0.1, 3.0)], sockel=0.25, stein=L, rahmen=W, b=1.05, sockelstoff=S, baender=[(7.95, 0.5, 0.06)])
    F = {**A, "reihen": A["reihen"][:1], "baender": [(3.55, 0.45, 0.06)]}
    h.traufen({(6, 9): 4.2, (1, 3): 3.4, 0: 8.4, 10: 8.4, 11: 8.4}, sonst=6.2)
    h.rundum(A, {11: [e(3.55)], 10: [], 9: dict(F, achsen=[e(1.2), e(3.6)]), 8: dict(F, achsen=[e(x) for x in (1.8, 4.2, 6.6, 9.0)]), 7: dict(F, achsen=[e(x) for x in (1.8, 4.6)]), 6: dict(F, achsen=[]), (1, 3): dict(F, achsen=[]), 4: [], 5: [e(2.0, je={0: dict(br=0.8, fh=1.9), 1: dict(art="-")})], 0: [e(2.7, je={0: dict(br=0.9, fh=1.9), 1: dict(br=0.9, fh=1.9)})]})
    laeden = lambda f, X, Y: h.dazu("steinfeld", f, [(x + v * 0.86 - 0.26, x + v * 0.86 + 0.26, a, b) for x in X for v in (-1, 1) for a, b in Y], L, 0.06)
    laeden(11, (3.55,), ((0.25, 3.1), (4.5, 7.45)))
    laeden(9, (1.2, 3.6), ((0.25, 3.1),))
    laeden(8, (1.8, 4.2, 6.6, 9.0), ((0.25, 3.1),))
    h.dazu("platte", 11, 3.55, 3.0, 4.3, "gitter", 0.95, S)
    h.dazu("steinfeld", 11, [(x - 0.13, x + 0.13, 3.75, 4.15) for x in (2.3, 3.15, 3.95, 4.8)], S, 0.7, fern=False)
    h.dazu("eckquader", (9, 11, 10), S, 0.5, 0.65, 0.4)
    o = lambda x, t: h._pkt(11, x, t)
    for a, b in ((o(6.9, 5.4), o(0.0, 5.4)), (o(0.0, 5.4), o(0.0, 1.9))):
        h.front(a, b, {**A, "oben": 8.46, "achsen": []})
    dachkasten(h, 11, 0.0, 6.9, 0.0, 5.4, [(-0.55, 8.4), (2.7, 9.9)], D)
    return dict(dach=D, giebelstoff=K, ohnedach=(1,), kranz_umriss=True, rueckwand=K)


@V.haus("wal1", "CmYH", "414_5656")
def wal1(h):
    """Waldparkstraße 1, Villa Siems. Foto Villa Siems Waldparkstraße 1 Dresden 1.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite, Giebelspitze hinter der Kiefer"""
    K, S, D, P, W = "Klinker#c29a50", "Stein#aca189", "Dach#484c54", "Putz#cfbcb1", "Fensterweiss"
    A = stil(K, [(3.35, 0.85, 2.1, dict(dach="gerade")), (7.45, 0.8, 1.95, dict(dach="gerade"))], sockel=3.0, stein=S, rahmen=W, b=1.05, sockelstoff=K, baender=[(3.0, 0.2, 0.06), (7.55, 0.2, 0.08), (10.75, 0.2, 0.06)])
    N = {**A, "reihen": [{**r, "stoff": P} for r in A["reihen"]], "baender": [], "sockelstoff": P}
    h.traufen({10: 7.8, 9: 7.8, 11: 7.8, (0, 3): 6.5, 17: 6.5}, sonst=11.3)
    o = lambda x, t: h._pkt(12, x, t)
    aus = dict(art="-")
    h.rundum(A, {12: "weg", 8: "weg", 9: [], 11: [], 10: [e(1.75, je={0: dict(b=1.9, br=0.85, fh=2.6, dach=None, teilung="drei"), 1: aus})], 13: [], 14: dict(N, achsen=[e(1.55, b=0.85, je={0: dict(form="rund", br=1.15, fh=1.6, dach=None), 1: aus})], oben=10.4), 15: dict(N, achsen=[], oben=10.4), 16: dict(N, achsen=[], oben=10.4), 1: [], 2: [], 3: [], 6: []})
    h.front(o(8.2, 0.0), o(8.2, 18.1), {**A, "oben": 11.36, "achsen": []})
    h.front(o(-5.1, 0.0), o(8.2, 0.0), {**A, "oben": 11.36, "achsen": [e(3.2, je={0: aus, 1: dict(b=1.75, teilung="drei")}), e(7.65), e(10.65)]})
    h.dazu("steinfeld", (o(-3.5, -1.0), o(0.0, -1.0)), [(0.0, 3.5, 7.2, 7.75), (0.0, 0.4, 3.2, 7.2), (3.1, 3.5, 3.2, 7.2), (0.4, 3.1, 3.2, 4.0)], S, 0.07)
    erkerdach(h, [o(-3.5, 0.0), o(-3.5, -1.0), o(0.0, -1.0), o(0.0, 0.0)], [o(-3.3, 0.0), o(-2.9, 0.0), o(-0.6, 0.0), o(-0.2, 0.0)], 7.8, 8.4, "Blech", 0.2)
    F, m = (o(-5.1, 0.0), o(8.2, 0.0)), 3.25
    h.dazu("giebelwand", F, schweif(m, [(3.25, 0.0), (3.25, 0.95), (2.6, 1.05), (2.1, 1.55, -0.1), (2.05, 2.8), (1.4, 3.3), (1.3, 4.0, -0.08), (0.65, 4.5), (0.6, 5.0), (0.0, 5.0)], 5), K, [(m, 1.1, 0.65, 1.95)], y=11.3, first=(m, 4.4), tiefe=6.5, stein=S, kante=0.2, kappe=((0.25, 0.95, "kugel"), (m, 5.0, "zapfen")))
    h.dazu("steinfeld", F, [(a, a + (0.75 if i % 2 else 0.5), 3.4 + 0.82 * i, 3.4 + 0.82 * i + 0.4) for i in range(10) for a in (0.0,)] + [(b - (0.75 if i % 2 else 0.5), b, 3.4 + 0.82 * i, 3.4 + 0.82 * i + 0.4) for i in range(9) for b in (6.5, 13.3)], S, 0.06)
    for x in (7.65, 10.65):
        h.dazu("zwerchhaus", F, x - 0.6, x + 0.6, 11.7, 13.1, [(x, 0.75, 12.05, 12.95)], "walm", 1.5, 2.4, t=0.35, stoff="Holzbraun", stein="Holzbraun", rahmen=W, dach=D, ueber=0.18)
        h.dazu("knauf", h.bei(F, x, 0.95), 14.0, 0.7)
    dachkasten(h, 12, -5.1, 8.2, 0.0, 18.1, [(-0.45, 11.3), (4.6, 16.3)], D)
    dachkasten(h, 12, 3.9, 9.9, 15.6, 22.0, [(-0.35, 6.5), (3.0, 9.5)], D)
    dachkasten(h, 12, 8.2, 9.9, 5.6, 18.4, [(-0.3, 6.5), (0.85, 7.4)], D)
    dachkasten(h, 12, 8.2, 11.9, 0.35, 5.7, [(-0.12, 10.4), (0.1, 10.5)], "Blech", "Dachbahn")
    h.dazu("kamin", o(3.0, 8.0), 15.0, 18.0, f=12)
    return dict(dach=D, giebelstoff=K, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(9, 10, 11, 14, 15, 16), rueckwand=K)


@V.haus("wal3", "DGdP", "414_5656")
def wal3(h):
    """Waldparkstraße 3. Foto Waldparkstraße 3 Dresden.JPG von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite. Fenster im Erdgeschoss, auf dem Foto hinter geschlossenen Rollläden, wie im Obergeschoss"""
    P, S, D = "Putz#cbc3b5", "Stein#bfa372", "Dach#50514e"
    A = stil(P, [(2.2, 0.75, 2.2, dict(dach="gerade")), (6.35, 0.7, 1.5)], sockel=2.1, stein=S, rahmen="Fensterrot", b=1.15, sockelstoff=P, baender=[(2.1, 0.22, 0.08), (6.35, 0.3, 0.07), (5.75, 0.14, 0.05), (8.55, 0.2, 0.05)])
    h.traufen({}, sonst=9.0)
    h.rundum(A, {4: [e(2.4), e(5.0)], 3: [], 2: [e(1.9), e(4.2)], 1: [e(1.9), e(5.0), e(8.2), e(11.4)], 5: [e(2.1)], 6: [], 7: [], 8: [], 9: [], 12: []})
    for f, X in ((4, (2.4, 5.0)), (2, (1.9, 4.2)), (1, (1.9, 5.0, 8.2, 11.4))):
        h.dazu("steinfeld", f, [(x - 0.45, x + 0.45, 0.65, 1.35) for x in X], "Glatt#2f3033", 0.02, fern=False)
    h.dazu("eckquader", (4, 2, 1, 5, 11), S, 0.4, 0.55, 0.36)
    # Dachaufbau mit flachem Walm hinter dem rechten Teil
    F = (h._pkt(4, 5.4, 4.6), h._pkt(4, 9.4, 4.6))
    h.dazu("zwerchhaus", F, 0.0, 4.0, 9.0, 11.2, [(1.1, 0.8, 9.9, 10.9), (2.9, 0.8, 9.9, 10.9)], "walm", 0.9, 4.2, stoff=P, stein=S, rahmen="Fensterrot", dach=D, ueber=0.35)
    dachkasten(h, 4, -6.0, 9.7, 1.6, 13.1, [(-0.5, 8.95), (5.7, 11.5)], D)
    dachkasten(h, 4, 0.0, 7.1, 0.0, 8.0, [(-0.5, 8.95), (3.5, 10.8)], D)
    dachkasten(h, 4, -6.1, 0.7, 8.0, 15.0, [(-0.5, 8.95), (3.4, 10.8)], D)
    h.dazu("kamin", h.bei(4, 1.5, 6.0), 10.5, 13.2, f=4)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, rueckwand=P)


@V.haus("wal6", "IRsK", "416_5656")
def wal6(h):
    """Waldparkstraße 6. Foto Waldparkstraße 6 01-2013.jpg von Norden. ANNAHME: Südost- und Südwestseite, linke Hälfte der Straßenseite hinter der Fichte (gleicher Takt), Lage des Eckbalkons am schrägen Vorbau der Ostecke"""
    P, K, D, S, W = "Putz#c6c5c0", "Klinker#7c4b40", "Dach#85888a", "Stein#b5b0a4", "Fensterweiss"
    A = stil(P, [(0.6, 1.1, 0.95), (3.6, 0.9, 1.55)], sockel=0.35, stein=K, rahmen=W, b=1.9, sockelstoff=K)
    h.traufen({5: 3.4, 6: 3.4}, sonst=7.05)
    eg, og = {1: dict(art="-")}, {0: dict(art="-")}
    h.rundum(A, {1: [e(1.05, b=1.3, je=eg), e(4.5, b=1.9, je=eg), e(6.95, b=1.9, je=eg), e(9.5, b=2.0, je=eg), e(11.5, b=0.65, je={0: dict(br=0.6, fh=1.5)}), e(13.7, b=1.8, je={0: dict(br=0.45, fh=1.6)}),
                     e(2.0, b=1.9, je=og), e(4.6, b=1.9, je=og), e(7.0, b=1.9, je=og), e(9.5, b=1.95, je=og)],
                 0: [e(1.25, b=1.5, je=og)], 14: [e(1.4, b=1.6, je=og)], 13: [], 2: [e(2.4, teilung="drei")], 4: None, 3: [], 11: [], 9: [], 6: [], 5: [e(3.1, b=2.2, je={1: dict(art="-")})]})
    stufe(h, A, 4, (0.0, 5.12, 7.05, [e(1.5), e(3.8)]), (5.12, 9.44, 3.4, [e(2.2)]))
    # Klinkerbänder zwischen den Fenstern beider Geschosse, Klinkernische unter dem Eckbalkon
    zw = lambda F: [(a, b) for a, b in zip([0.0] + [x + b / 2 for x, b in F], [x - b / 2 for x, b in F] + [15.5]) if b - a > 0.05]
    OG, EG = [(2.0, 1.9), (4.6, 1.9), (7.0, 1.9), (9.5, 1.95), (11.5, 0.65), (13.7, 1.8)], [(1.05, 1.3), (4.5, 1.9), (6.95, 1.9), (9.5, 2.0), (11.5, 0.65), (13.7, 1.8)]
    h.dazu("steinfeld", 1, [(a, b, 4.42, 6.1) for a, b in zw(OG)][1:-1] + [(0.0, 1.05, 4.42, 6.1), (0.9, 14.75, 4.3, 4.45)], K, 0.03)
    h.dazu("steinfeld", 1, [(a, b, 1.6, 2.7) for a, b in zw(EG)][:-1] + [(0.0, 10.5, 1.5, 1.65), (12.7, 14.8, 0.9, 1.05), (14.6, 15.5, 1.0, 2.7)], K, 0.03)
    for f in (0, 14):
        h.dazu("steinfeld", f, [(0.05, h.lang(f) - 0.05, 0.3, 3.0)], K, 0.03)
    E_ = [h.f(14)[0], h.f(14)[1], h.f(0)[1]]
    h.dazu("gesims", 3.5, 0.32, 0.75, E_, S)
    h.dazu("steinfeld", 14, [(0.75, 1.75, 0.3, 2.4)], "Glatt#3a332f", 0.05)
    h.dazu("ueberstand", 0.95, 0.12, W, "Glatt#46605d", None)
    dachkasten(h, 1, -4.2, 15.0, 0.0, 9.9, [(-0.9, 7.0), (4.95, 8.6)], D)
    q = lambda x, t, y: (*h._pkt(1, x, t), y)
    h.dazu("dachstueck", [(q(-4.6, 0.2, 7.05), q(-1.8, -2.8, 7.05), q(-1.8, 1.5, 7.6)), (q(-1.8, -2.8, 7.05), q(1.0, 0.2, 7.05), q(-1.8, 1.5, 7.6))], D)
    a, b, c, d_ = ((*p, 3.43) for p in (h.bei(4, 5.12), h.f(4)[1], h.f(5)[1], h.f(6)[1]))
    h.dazu("dachstueck", [(a, b, c), (a, c, d_)], "Dachbahn")
    h.dazu("kamin", h.bei(1, 8.5, 5.5), 7.8, 9.3, f=1, stoff=K)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(*range(5), *range(7, 15)), kranz_dazu=[(7.05, [h.f(i)[0] for i in (*range(7, 15), *range(5))] + [h.bei(4, 5.12), h.f(7)[0]])], rueckwand=P)


@V.haus("wal7", "GWDW", "414_5656")
def wal7(h):
    """Waldparkstraße 7. Foto Waldparkstraße 7.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite, linkes Ende der Straßenseite hinter der Eibe. Dachhöhen nach dem Foto, das LoD2 führt den Hauptbau zu hoch"""
    P, S, D, HZ, GR = "Putz#d6c5a0", "Stein#b99f72", "Dach#b05c42", "Holzdunkel", "Fensterdunkel"
    A = stil(P, [(1.0, 0.9, 1.85), (4.75, 0.9, 1.65)], sockel=0.8, stein=S, rahmen=GR, b=1.0, sockelstoff=P, baender=[])
    h.traufen({(0, 1): 5.0, 13: 5.0, (8, 9): 7.0, 10: 7.0, 11: 7.0, 12: 7.0, 7: 7.4}, sonst=7.85)
    o = lambda x, t: h._pkt(4, x, t)
    aus = dict(art="-")
    h.rundum(A, {4: [e(3.4), e(6.9, je={0: dict(br=0.7, fh=1.85), 1: dict(br=0.05, fh=2.4)}), e(9.15, b=0.75, je={0: dict(br=1.1, fh=1.65, form="rund"), 1: dict(br=1.0, fh=1.5, form="rund")})], 5: "weg", 6: "weg", 7: [], 8: [], 0: [], 1: [], 13: [], 12: [], 11: []})
    # Turm mit flachem Walmdach, rechts daneben der niedrigere Eingangsbau
    T = {**A, "reihen": [dict(A["reihen"][0], y=2.4, br=0.9, fh=1.4), dict(A["reihen"][1], y=5.0, br=0.85, fh=1.5), dict(A["reihen"][1], y=8.9, br=0.95, fh=1.95)]}
    h.front(o(9.7, -0.8), o(14.0, -0.8), {**T, "oben": 12.8, "achsen": [e(2.15, b=0.95, je={2: dict(b=1.15)})]})
    h.front(o(9.7, 4.0), o(9.7, -0.8), {**T, "oben": 12.8, "achsen": []})
    h.front(o(14.0, -0.8), o(14.0, 4.0), {**T, "oben": 12.8, "achsen": [e(2.4, je={0: aus, 1: aus})]})
    h.front(o(14.0, 4.0), o(9.7, 4.0), {**T, "oben": 12.8, "achsen": []})
    R = (o(14.0, -0.8), o(16.8, -0.8))
    h.front(*R, {**A, "oben": 7.45, "achsen": [e(1.4, b=1.35, je={0: dict(b=2.0, br=0.6, fh=2.3, teilung="drei"), 1: dict(teilung="drei")})]})
    F = (o(9.7, -0.8), o(14.0, -0.8))
    for y in (4.75, 7.35):
        h.dazu("giebelwand", F, schweif(2.15, [(0.75, 0.0), (0.75, 0.15), (0.6, 0.55, 0.12), (0.25, 0.75), (0.0, 0.8)], 5), S, y=y, stein=S, dicke=0.12, t=-0.12, kante=0.05, ersetzt=False)
        h.dazu("steinfeld", F, [(2.15 - 0.78, 2.15 - 0.55, y - 1.75, y), (2.15 + 0.55, 2.15 + 0.78, y - 1.75, y)], S, 0.06)
    h.dazu("gesims", 5.35, 0.12, 0.08, [o(9.7, -0.8), o(14.0, -0.8), o(16.8, -0.8)], HZ)
    h.dazu("steinfeld", F, [(1.05, 1.95, 0.0, 2.0)], "Glatt#3b322b", 0.03)
    h.dazu("zwerchhaus", F, 0.7, 2.3, 2.05, 2.1, [], "dreieck", 0.55, 0.9, t=-0.9, stoff="Blech", dach="Blech", ueber=0.1)
    h.dazu("laube", 4, 6.0, 9.65, 4.55, 1.05, 1.0, 3, "brett", HZ, None, pfosten=0.12)
    dachkasten(h, 4, 9.7, 14.0, -0.8, 4.0, [(-0.7, 12.7), (2.1, 14.0)], D)
    dachkasten(h, 4, 0.0, 9.7, 0.0, 10.1, [(-0.75, 7.65), (2.6, 10.2)], D)
    dachkasten(h, 4, 12.0, 17.3, 2.9, 10.2, [(-0.4, 7.0), (2.65, 9.6)], D)
    dachkasten(h, 4, 14.0, 16.8, -0.8, 2.9, [(-0.2, 7.45), (0.05, 7.55)], "Blech")
    h.dazu("zwerchhaus", 4, 0.8, 4.4, 7.8, 8.3, [], "walm", 2.4, 5.0, t=-0.1, stoff=P, dach=D, ueber=0.7)
    h.dazu("kamin", o(7.2, 3.6), 9.3, 11.2, f=4)
    h.dazu("knauf", o(11.85, 1.6), 13.9, 2.2)
    tafel(h, strecke(h, 6, 2.5, 11.0, -3.8, 11.0), 0.0, 6.3, 4.8, 7.8, P)      # Rückwand über dem niedrigen Anbau
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1, 3), teiltraufe={3: 7.4}, kranz_umriss=True, kranz_ohne=(4, 7), rueckwand=P, tuer=[(6, 1.5, 0.0)])


# ---------------------------------------------------------------------- Regerstraße und Hans-Böhm-Straße
def glasfront(h, F, y0, y1, n, holz, geschosse, rahmen, sockel, stein="Sandstein", schmal=0.16):
    """Verglaste Holzveranda: Unterbau bis y0, darüber Holzwand bis y1 mit n breiten Fenstern je Geschoss (Sohle, Kopf)"""
    w = h.lang(F) / n
    A = stil(holz, [(s, 0.0, k - s) for s, k in geschosse], sockel=y0, stein=holz, rahmen=rahmen, b=w - schmal, sockelstoff=sockel)
    h.front(*F, {**A, "oben": y1, "achsen": [e(w * (i + 0.5), teilung="drei") if w > 1.3 else e(w * (i + 0.5)) for i in range(n)]})


@V.haus("reg3", "GU1p", "416_5656")
def reg3(h):
    """Regerstraße 3. Foto Regerstraße 3 09-2012.jpg von Nordwesten. ANNAHME: Südwest-, Südost- und Nordostseite"""
    P, S, D = "Putz#cdb387", "Stein#a3a294", "Dach#4b4e52"
    A = stil(P, [(1.6, 0.9, 1.95, dict(dach="gerade")), (5.3, 0.9, 2.0, dict(dach="gerade"))], sockel=1.2, stein=S, rahmen="Fensterrot", b=1.05, sockelstoff=S, baender=[(5.2, 0.2, 0.07), (8.95, 0.12, 0.05)])
    h.traufen({}, sonst=9.45)
    h.rundum(A, {0: [e(2.7), e(5.7, je={1: dict(dach=None)}), e(7.3, je={1: dict(br=0.2, fh=2.7, dach=None)}), e(8.9, je={1: dict(dach=None)}), e(11.8)]})
    h.dazu("platte", 0, 7.3, 5.4, 5.45, "gitter", 1.1, S)
    h.dazu("steinfeld", 0, [(x - 0.14, x + 0.14, 4.75, 5.3) for x in (4.9, 6.5, 8.1, 9.7)], S, 0.85, fern=False)
    h.dazu("steinfeld", 0, [(4.7, 9.9, 8.35, 8.62)], S, 0.22)
    h.dazu("steinfeld", 0, [(x - 0.14, x + 0.14, 5.5, 8.35) for x in (4.9, 6.5, 8.1, 9.7)], S, 0.07)
    for x in (4.3, 9.4):
        h.dazu("kamin", h.bei(0, x, 3.2), 10.0, 12.0, f=0, stoff="Schiefer#4a4d52")
    return dict(dach=D, giebelstoff=P, rueckwand=P)


@V.haus("reg6", "FM0w", "416_5656")
def reg6(h):
    """Regerstraße 6. Foto Regerstraße 6 09-2012.jpg von Südosten. ANNAHME: Südwest-, Nordwest- und Nordostseite, rechtes Drittel und linkes Erdgeschoss der Straßenseite hinter Bäumen. Stuckranken im Giebel weggelassen, die Kragung des Fachwerks vereinfacht"""
    P, S, D, HZ = "Putz#d0b552", "Stein#aaa690", "Dach#94523f", "Holzdunkel"
    A = stil(P, [(1.6, 0.8, 2.6), (6.1, 0.85, 2.0)], sockel=1.4, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S)
    h.traufen({}, sonst=10.0)
    B = (h.f(8)[0], h.f(10)[1])
    p = lambda x, t: h._pkt(B, x, t)
    aus = dict(art="-")
    h.rundum(A, {8: "weg", 9: "weg", 10: "weg", 0: [], 1: [], 2: [], 3: [], 12: []})
    K = [p(3.4, 0.0), p(4.3, -1.0), p(8.9, -1.0), p(9.9, 0.0)]
    h.front(p(0.0, 0.0), K[0], {**A, "oben": 10.06, "achsen": [e(1.95, je={1: dict(b=1.8, form="rund", br=0.9, fh=2.1)})]})
    h.front(K[0], K[1], {**A, "oben": 9.7, "achsen": [e(0.68, b=0.55)]})
    h.front(K[1], K[2], {**A, "oben": 9.7, "achsen": [e(2.25, je={0: dict(b=2.9, teilung="drei"), 1: aus}), e(1.5, b=1.35, je={0: aus}), e(3.0, b=1.35, je={0: aus})]})
    h.front(K[2], K[3], {**A, "oben": 9.7, "achsen": [e(0.72, b=0.55)]})
    h.front(K[3], p(15.6, 0.0), {**A, "oben": 10.06, "achsen": [e(1.6), e(4.0)]})
    dachkasten(h, B, 0.0, 15.6, 0.0, 16.4, [(-0.65, 9.95), (7.4, 16.2)], D)
    # Fachwerkgeschoss mit großem Giebel über dem Erker
    F, L = (p(3.1, -1.05), p(10.2, -1.05)), 7.1
    m = L / 2
    ko = [(0.0, 0.0), (0.0, 2.7), (m, 6.4), (L, 2.7), (L, 0.0)]
    h.dazu("giebelwand", F, ko, P, [(m + d_, 0.68, 1.15, 2.5) for d_ in (-1.14, -0.38, 0.38, 1.14)] + [(m, 1.05, 4.0, 5.05, "auge")], y=9.65, first=(m, 6.3), tiefe=9.0, stein=S, holz=HZ, kante=0.05, balkenbreit=0.17,
           fach=[(0.0, 0.12, L, 0.12, 0.28), (0.0, 0.85, L, 0.85), (0.0, 2.72, L, 2.72, 0.24), (0.0, 1.9, m - 1.6, 1.9), (m + 1.6, 1.9, L, 1.9)] + [(x, 0.1, x, 2.7) for x in (0.1, 1.0, m - 1.6, m + 1.6, L - 1.0, L - 0.1)] + [(x, 0.1, x, 0.85) for x in (m - 0.8, m, m + 0.8)])
    h.dazu("ortgang", F, ko[1:4], 0.95, y=9.65, stoff=D, holz=HZ, brett=0.4, seite=1.0)
    for a, b in ((p(3.1, 0.6), F[0]), (F[1], p(10.2, 0.6))):
        h.dazu("giebelwand", (a, b), [(0.0, 0.0), (0.0, 2.7), (1.65, 2.7), (1.65, 0.0)], P, [(0.85, 0.6, 1.15, 2.4)], y=9.65, stein=S, holz=HZ, kante=0.02, fach=[(0.0, 0.12, 1.65, 0.12, 0.28), (0.0, 0.85, 1.65, 0.85), (0.0, 2.6, 1.65, 2.6), (0.1, 0.1, 0.1, 2.7), (1.55, 0.1, 1.55, 2.7)], ersetzt=False)
    h.dazu("steinfeld", (p(3.1, 0.0), p(10.2, 0.0)), [(0.0, L, 9.45, 9.68)], HZ, 1.05)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(8, 9, 10), rueckwand=P)


@V.haus("reg8", "GQAU", "416_5656")
def reg8(h):
    """Regerstraße 8, Ecke Goetheallee. Foto Regerstraße 8 01-2013.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite. Dach auf dem Foto verschneit, Dachton nach dem Luftbild"""
    P, S, D, V_, HZ = "Putz#d2c9b0", "Stein#bba87c", "Dach#565a5f", "Glatt#4b565b", "Holzbraun"
    A = stil(P, [(1.2, 0.75, 1.95, dict(dach="gerade")), (4.95, 0.75, 1.75, dict(dach="gerade"))], sockel=1.0, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=S, baender=[(5.35, 0.18, 0.06), (0.95, 0.14, 0.05)])
    h.traufen({}, sonst=8.7)
    drei = dict(b=2.2, teilung="drei")
    h.rundum(A, {7: [e(2.7), e(7.65, je={0: dict(drei, br=0.3, fh=2.4, dach=None), 1: dict(drei, dach=None)}), e(12.6)], 0: [], 1: [], 2: [], 3: [], 5: [], 10: [], 12: [], 13: []})
    h.dazu("ueberstand", 0.7, 0.25, V_, D, 0.95)
    dachkasten(h, 7, 0.0, 15.3, 0.0, 12.2, [(-0.65, 8.75), (6.05, 11.9)], D)
    dachkasten(h, 7, 5.1, 10.6, 10.0, 15.4, [(-0.4, 8.75), (2.7, 11.6)], D)
    h.dazu("laube", 7, 5.35, 9.95, 1.15, 1.9, 3.85, 3, "brett", V_, None, unterbau=S, pfosten=0.17)
    h.dazu("laube", 7, 5.35, 9.95, 5.1, 1.9, 0.98, 4, "brett", V_, None, kragen=False)
    for x0 in (3.75, 10.35):
        h.dazu("steinfeld", 7, [(x0 + 0.38 * i, x0 + 0.38 * i + 0.07, 0.4, 5.1) for i in range(4)] + [(x0, x0 + 1.21, 0.9 + 0.7 * i, 0.96 + 0.7 * i) for i in range(6)], HZ, 0.06, fern=False)
    h.dazu("zwerchhaus", 7, 6.6, 8.7, 9.0, 10.3, [(7.65, 1.15, 9.2, 10.25)], "dreieck", 1.0, 3.6, t=0.35, stoff=V_, stein=V_, rahmen="Fensterweiss", dach=D, ueber=0.45)
    h.dazu("kamin", h.bei(7, 4.3, 4.6), 10.0, 12.3, f=7)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, rueckwand=P)


@V.haus("reg14", "IsBW", "416_5656")
def reg14(h):
    """Regerstraße 14. Foto Regerstraße 14 09-2012.jpg von Südosten. ANNAHME: Südwest-, Nordwest- und Nordostseite, Tiefe des Turms und der Dachterrasse. Wendeltreppe auf dem Dach weggelassen"""
    P, S, D, B = "Putz#cdc6c2", "Stein#aaa48c", "Dach#4e5257", "Glatt#8d989c"
    A = stil(P, [(0.9, 0.75, 1.9), (4.75, 0.75, 1.95)], sockel=0.6, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S)
    T = {**A, "reihen": [dict(A["reihen"][0], form="korb", b=1.8), dict(A["reihen"][1], form="korb", b=1.8), dict(A["reihen"][1], y=8.5, br=0.85, fh=1.6)], "baender": [(8.9, 0.22, 0.12), (11.3, 0.14, 0.06), (11.9, 0.25, 0.2)]}
    h.traufen({}, sonst=8.9)
    p = lambda x, t: h._pkt(6, x, t)
    aus = dict(art="-")
    h.rundum(A, {5: "weg", 6: "weg", 7: [], 8: [e(2.0, je={0: dict(br=0.1, fh=2.5), 1: dict(br=0.1, fh=2.6, dach="gerade")})], 0: [], 3: [], 10: [], 11: []})
    zwei = {0: aus, 1: aus}
    h.front(p(0.0, 0.0), p(5.1, 0.0), {**T, "oben": 12.1, "achsen": [e(2.5, b=1.8, je={2: aus}), e(2.05, b=0.85, je=zwei), e(3.0, b=0.85, je=zwei)]})
    h.front(p(0.0, 5.5), p(0.0, 0.0), {**T, "oben": 12.1, "achsen": [e(2.75)]})
    h.front(p(5.1, 0.0), p(5.1, 5.5), {**T, "oben": 12.1, "achsen": []})
    h.front(p(5.1, 5.5), p(0.0, 5.5), {**T, "oben": 12.1, "achsen": []})
    h.front(p(5.1, 0.0), p(10.3, 0.0), {**A, "oben": 8.9, "achsen": [e(x, b=1.18, je={1: dict(br=0.7, fh=2.05)}) for x in (1.45, 2.85, 4.25)]})
    h.front(p(0.0, 18.1), p(0.0, 5.5), {**A, "oben": 8.9, "achsen": [e(x) for x in (2.2, 5.6, 9.0)]})
    h.dazu("altan", [p(5.1, 5.5), p(0.0, 5.5), p(0.0, 0.0), p(5.1, 0.0), p(5.1, 5.5)], 12.1, "steindocken", S, 0.3)
    h.dazu("altan", [p(5.1, 0.0), p(10.3, 0.0), p(10.3, 3.6)], 8.95, "steindocken", S, 0.25)
    dachkasten(h, 6, 0.0, 14.8, 3.6, 18.1, [(-0.25, 8.9), (0.9, 11.4), (1.3, 11.5)], D)
    dachkasten(h, 6, 5.1, 14.8, 13.0, 20.0, [(-0.25, 8.9), (0.9, 11.4)], D)
    h.dazu("zwerchhaus", 8, 1.2, 2.8, 8.95, 10.7, [(2.0, 0.9, 9.35, 10.6)], "pult", 0.3, 1.6, t=0.1, stoff=P, stein=S, dach="Blech", ueber=0.15)
    # runder Balkon mit Stütze
    K = [h._pkt(8, x, -t) for x, t in ((0.1, 0.0), (0.25, 0.9), (0.95, 1.6), (2.0, 1.85), (3.05, 1.6), (3.75, 0.9), (3.9, 0.0))]
    h.dazu("bruestung", K, 4.75, "gitter", "Glatt#a9b0b0", 1.0, pfosten=0.0)
    h.dazu("gesims", 5.0, 0.55, 0.02, K, "Glatt#b9c0c0")
    h.dazu("dachstueck", [((*K[3], 4.75), (*a, 4.75), (*b, 4.75)) for a, b in zip(K, K[1:]) if K[3] not in (a, b)] + [((*K[3], 4.55), (*b, 4.55), (*a, 4.55)) for a, b in zip(K, K[1:]) if K[3] not in (a, b)], B)
    h.dazu("gesims", 4.5, 0.26, 0.04, K, B)
    h.dazu("kamin", h._pkt(8, 2.35, -1.75), 0.0, 6.0, b=0.2, t=0.2, stoff="Glatt#6e7f8c", f=8, kopf="Glatt#6e7f8c")
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(6, 5, 7), teiltraufe={0: 8.9, 1: 8.9, 2: 8.9}, rueckwand=P)


@V.haus("reg15", "C5l5", "414_5656")
def reg15(h):
    """Regerstraße 15. Foto Regerstraße 15 09-2012.jpg von Nordwesten. ANNAHME: Nordost-, Südost- und Südwestseite. Relief im Dachgiebel als glattes Steinfeld"""
    P, S, D, HR = "Putz#c6c6c3", "Stein#a39c84", "Dach#474d50", "Glatt#5a3237"
    A = stil(P, [(1.85, 0.3, 2.1, dict(dach="segment")), (5.7, 0.75, 1.85, dict(dach="gerade"))], sockel=1.75, stein=S, rahmen="Glatt#2f4540", b=1.05, sockelstoff=S, baender=[(1.75, 0.24, 0.1)])
    h.traufen({}, sonst=9.85)
    h.rundum(A, {4: [e(2.0), e(5.2)], 5: [], 6: "weg", 7: "weg", 2: [], 3: [], 0: "weg", 1: "weg", 22: "weg", 21: [], 20: [], 8: [], 11: [], 13: [], 14: [], 15: [], 16: [], 17: []})
    h.dazu("steinfeld", 4, [(x + v * 0.75 - 0.2, x + v * 0.75 + 0.2, 2.0, 4.6) for x in (2.0, 5.2) for v in (-1, 1)], S, 0.07)
    dachkasten(h, 19, 0.0, 12.1, 0.4, 15.9, [(-0.55, 9.9), (4.7, 14.4)], D)
    # Eckturm aus Sandstein mit geschweifter Haube
    h.dazu("turm", h._pkt(19, 10.35, 0.95), 1.95, 10.0, seiten=8, nach=338, reihen=[(2.4, 2.1, 0.62), (6.4, 1.9, 0.62)], wo=(338, 293, 23), stoff=S, stein=S, rahmen="Glatt#2f4540", helmstoff=D, helm=[(1.12, 0.0), (0.92, 0.3), (0.94, 1.1), (0.9, 1.75), (0.74, 2.2), (0.42, 2.5), (0.03, 2.65)], baender=[(5.3, 0.35, 0.14), (1.75, 0.24, 0.1), (9.6, 0.3, 0.16)], spitze=1.6)
    # Steingiebel über der Mitte
    h.dazu("zwerchhaus", 4, 2.3, 5.0, 10.0, 12.3, [(3.2, 0.72, 10.35, 11.75, "rund"), (4.1, 0.72, 10.35, 11.75, "rund")], "segment", 0.75, 3.8, t=0.1, stoff=S, stein=S, rahmen="Glatt#2f4540", dach=D, ueber=0.2)
    h.dazu("steinfeld", 4, [(1.95, 2.35, 9.95, 10.9), (4.95, 5.35, 9.95, 10.9), (2.2, 5.1, 12.2, 12.4)], S, 0.12)
    h.dazu("helm", h.bei(4, 3.65, 0.6), 12.95, [(0.8, 0.0), (0.7, 0.3), (0.35, 0.5), (0.03, 0.6)], 8, 0.0, D, True, 1.3)
    # Veranda rechts: unten Säulen vor Glas, oben Holz
    for Q, n in ((h.f(6), 3), (h.f(7), 2)):
        w = h.lang(Q)
        VA = stil(HR, [(2.0, 0.0, 2.6), (5.2, 1.3, 1.75)], sockel=1.75, stein=HR, rahmen="Glatt#2f4540", b=w / n - 0.3, sockelstoff=S)
        VA["reihen"][0]["stoff"] = S
        h.front(*Q, {**VA, "oben": 9.9, "achsen": [e(w * (k + 0.5) / n, teilung="drei") for k in range(n)]})
        h.dazu("steinfeld", Q, [(0.0, w, 4.85, 5.2)] + [(max(w * k / n - 0.15, 0.0), min(w * k / n + 0.15, w), 1.75, 4.85) for k in range(n + 1)], S, 0.14)
        h.dazu("steinfeld", Q, [(0.0, w, y, y + 0.12) for y in (5.5, 6.3, 8.4)], HR, 0.09)
        h.dazu("pult", Q, 0.0, w, 0.55, 8.85, 9.35, 0.2, D)
    h.dazu("kamin", h.bei(4, 6.9, 4.0), 12.5, 15.3, f=4, stoff=D)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(0, 1, 6, 7, 22), rueckwand=P)


@V.haus("reg16", "HbPI", "414_5656")
def reg16(h):
    """Regerstraße 16. Foto Regerstraße 16 09-2012.jpg von Südosten. ANNAHME: Südwest-, Nordwest- und Nordostseite"""
    P, S, D, GR = "Putz#cbcdce", "Stein#bcb193", "Dach#5a5d61", "Glatt#496a60"
    A = stil(P, [(1.9, 0.8, 1.9, dict(dach="gerade")), (5.45, 0.75, 1.9, dict(dach="gerade"))], sockel=1.2, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S)
    h.traufen({1: 8.4, 2: 8.4}, sonst=9.3)
    B = (h.f(4)[0], h.f(12)[1])
    h.rundum(A, {(5, 11): "weg", 4: [e(2.65)], 12: [e(2.1)], 1: [], 2: []})
    R = quer(h, B, 4.8, 10.6, 1.0)
    h.front(h._pkt(B, 4.8, 0.0), R[0], {**A, "oben": 9.36, "achsen": []})
    h.front(*R, {**A, "oben": 9.36, "achsen": [e(1.75, je={0: dict(br=0.1, fh=2.6, dach=None), 1: dict(br=0.4, fh=2.25)}), e(4.05, je={0: dict(br=0.1, fh=2.6, dach=None), 1: dict(br=0.4, fh=2.25)})]})
    h.front(R[1], h._pkt(B, 10.6, 0.0), {**A, "oben": 9.36, "achsen": []})
    ko = [(-0.05, 0.0), (-0.05, 0.4), (2.9, 2.55), (5.85, 0.4), (5.85, 0.0)]
    h.dazu("giebelwand", R, ko, P, y=9.3, first=(2.9, 2.5), tiefe=7.0, stein=P, kante=0.05, fach=[(1.6, 0.35, 4.2, 0.35, 0.07), (1.6, 0.35, 1.6, 1.3, 0.07), (4.2, 0.35, 4.2, 1.3, 0.07), (1.6, 1.3, 2.9, 2.1, 0.07), (4.2, 1.3, 2.9, 2.1, 0.07)], holz="Putz#a9acac")
    h.dazu("ortgang", R, ko[1:4], 0.85, y=9.3, stoff=D, holz=GR, brett=0.3, seite=0.8)
    h.dazu("ortgang", 13, [(0.0, 9.3), (6.1, 12.3), (11.42, 9.72)], 0.6, y=0.02, stoff=D, holz=GR, brett=0.3, seite=0.6)
    h.dazu("ueberstand", 0.6, 0.3, GR, D, 0.9)
    h.dazu("laube", R, 0.45, 5.35, 1.95, 1.85, 3.9, 2, "brett", GR, None, unterbau=S, pfosten=0.17)
    h.dazu("laube", R, 0.45, 5.35, 6.0, 1.85, 1.05, 2, "brett", GR, None, kragen=False)
    h.dazu("eckquader", (3, 4, 12, 13), "Putz#d6d8d8", 0.42, 0.6, 0.4)
    h.dazu("kamin", h.bei(B, 4.2, 4.0), 10.5, 12.6, f=3)
    return dict(dach=D, giebelstoff=P, rueckwand=P, kranz_ohne=(5, 6, 7, 8, 9, 10, 11, 13))


@V.haus("reg22", "Hq87", "414_5656")
def reg22(h):
    """Regerstraße 22. Foto Regerstraße 22 09-2012.jpg von Südosten. ANNAHME: Südwest-, Nordwest- und Nordostseite, rechte Hälfte des Erdgeschosses hinter dem Strauch. Der Vorbau des LoD2 ist die Holzveranda und als solche gebaut"""
    K, S, D, HR, W = "Klinker#a9593f", "Stein#bbad88", "Dach#4c5256", "Glatt#4a2f2b", "Glatt#cfcdc2"
    A = stil(K, [(0.75, 0.1, 2.5), (5.55, 0.45, 2.05)], sockel=0.7, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(8.45, 0.16, 0.05), (5.3, 0.2, 0.05), (9.0, 0.2, 0.08)])
    h.traufen({}, sonst=9.3)
    p = lambda x, t: h._pkt(5, x, t)
    F = (p(18.1, 2.1), p(18.1, 10.6))
    h.rundum(A, {(8, 14): "weg", 6: [], 0: [], 1: [], 2: [], 16: [], 17: [], 18: []})
    h.front(*F, {**A, "oben": 9.36, "achsen": [e(2.3, je={0: dict(b=1.5, fh=2.6)}), e(5.9, je={0: dict(b=1.3, fh=2.6), 1: dict(art="-")}), e(7.75, b=0.7, je={0: dict(art="-"), 1: dict(art="-")})]})
    # flacher Risalit mit Lünette, darüber der Steingiebel
    R = quer(h, F, 4.55, 7.25, 0.3)
    h.front(h._pkt(F, 4.55, 0.0), R[0], {**A, "oben": 10.45, "achsen": []})
    h.front(*R, {**A, "oben": 10.45, "baender": [(8.45, 0.16, 0.05), (10.2, 0.3, 0.14)], "achsen": [e(1.35, b=1.35, je={0: dict(fh=2.6), 1: dict(br=0.0, fh=2.85)})]})
    h.front(R[1], h._pkt(F, 7.25, 0.0), {**A, "oben": 10.45, "achsen": []})
    h.dazu("giebelwand", R, [(1.35 - 0.95 * math.cos(math.pi * i / 10), 0.95 * math.sin(math.pi * i / 10)) for i in range(11)], "Putz#cdbf8f", y=8.7, stein=S, dicke=0.1, t=-0.08, kante=0.14, ersetzt=False)
    h.dazu("giebelwand", R, schweif(1.35, [(1.2, 0.0), (1.2, 0.35), (0.85, 0.75, -0.15), (0.68, 0.9), (0.68, 1.85), (0.85, 1.9), (0.85, 2.05), (0.0, 2.65)], 5), S, [(1.35, 0.55, 0.65, 1.2, "auge")], y=10.45, first=(1.35, 1.6), tiefe=2.5, stein=S, kante=0.12, kappe=((1.35, 2.65, "kugel"),))
    dachkasten(h, 5, 6.0, 18.1, 2.1, 10.6, [(-0.5, 9.3), (4.2, 12.7)], D)
    dachkasten(h, 5, 0.0, 12.7, 0.0, 9.75, [(-0.5, 9.3), (4.8, 13.4)], D)
    h.dazu("steinfeld", F, [(1.75, 2.85, 8.62, 8.98)], S, 0.05)
    # Holzveranda mit Terrasse und weißem Eisengitter
    h.dazu("laube", F, -0.7, 8.6, 0.6, 2.3, 4.7, 5, None, HR, ("flach", HR, 0.22), pfosten=0.2, unterbau=S)
    h.dazu("bruestung", [h._pkt(F, *w) for w in ((-0.65, 0.0), (-0.65, -2.35), (8.55, -2.35), (8.55, 0.0))], 5.55, "gitter", W, 1.0, pfosten=0.0)
    h.dazu("kamin", h.bei(F, 3.4, 3.0), 10.5, 14.2, f=F)
    return dict(dach=D, giebelstoff=K, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(9, 10, 11, 12, 13, 14), rueckwand=K)


@V.haus("reg24", "Du93", "414_5656")
def reg24(h):
    """Regerstraße 24. Foto Regerstraße 24 09-2012.jpg von Süden. ANNAHME: Nordwest- und Nordostseite, rechte Hälfte der Straßenseite hinter der Kiefer. Die Büste über der Balkontür ist als schlichte Kartusche angelegt"""
    P, S, D = "Putz#c5c5bd", "Stein#b0a893", "Dach#51555b"
    A = stil(P, [(1.0, 0.5, 2.5, dict(dach="gerade")), (5.55, 0.8, 2.2, dict(dach="gerade"))], sockel=0.9, stein=S, rahmen="Fensterweiss", b=1.2, sockelstoff=S, baender=[(9.55, 0.24, 0.08)])
    h.traufen({(17, 18): 8.1, (10, 14): 6.0}, sonst=10.1)
    q = lambda x, t: h._pkt(5, x, t)
    aus = dict(art="-")
    h.rundum(A, {15: [e(2.6), e(5.7), e(8.8)], 0: "weg", 10: [], 11: [e(1.6, je={0: dict(b=2.3, form="korb", br=0.6, fh=2.6, teilung="drei", dach=None), 1: aus})], 12: [], 13: [], 14: [], 6: [], 7: [], 8: [], 9: [], 1: [], 3: [], 16: [], 17: []})
    E_ = [h.f(10)[0], h.f(10)[1], h.f(11)[1], h.f(12)[1]]
    h.dazu("altan", E_, 6.0, "gitter", S)
    F = (E_[0], E_[3])
    L = h.lang(F)
    h.front(*F, {**A, "oben": 10.4, "achsen": [e(L / 2, b=1.15, je={0: aus, 1: dict(br=0.5, fh=2.75, dach=None)})]})
    h.dazu("steinfeld", F, [(0.25, 0.6, 9.0, 10.3), (L - 0.6, L - 0.25, 9.0, 10.3), (L / 2 - 0.4, L / 2 + 0.4, 9.2, 9.7)], S, 0.2)
    bogen_ = lambda r, n=12: [(L / 2 - r * math.cos(math.pi * i / n), r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    r = L / 2 + 0.05
    h.dazu("giebelwand", F, bogen_(r), S, y=10.4, stein=S, kante=0.32, t=-0.15, first=(L / 2, r - 0.2), tiefe=2.5, kappe=((L / 2, r, "zapfen"),))
    h.dazu("giebelwand", F, bogen_(r - 0.5), "Putz#9c9886", y=10.4, stein=S, dicke=0.05, kante=0.1, t=-0.2, ersetzt=False, fern=False)
    h.dazu("steinfeld", F, [(L / 2 - 0.3, L / 2 + 0.3, 10.4, 11.35)], "Glatt#5d6d66", 0.4)
    h.dazu("steinfeld", 11, [(0.05, 0.4, 0.9, 5.9), (h.lang(11) - 0.4, h.lang(11) - 0.05, 0.9, 5.9), (0.0, h.lang(11), 5.2, 5.5)], S, 0.08)
    for a, b, o in ((q(0.0, 17.1), q(0.0, 14.4), 8.16), (q(0.0, 14.4), q(0.0, 10.5), 10.16), (q(13.8, 14.4), q(0.0, 14.4), 10.16), (q(13.8, 3.0), q(13.8, 3.75), 10.16)):
        h.front(a, b, {**A, "oben": o, "achsen": []})
    au = [(*q(*w), 10.1) for w in ((-0.55, -0.55), (11.2, -0.55), (14.35, 2.6), (14.35, 14.8), (-0.55, 14.8))]
    inn = [(*q(*w), 12.3) for w in ((2.7, 2.7), (10.2, 2.7), (11.1, 3.6), (11.1, 11.9), (2.7, 11.9))]
    h.dazu("dachstueck", [t for i in range(5) for t in ((au[i], au[(i + 1) % 5], inn[(i + 1) % 5]), (au[i], inn[(i + 1) % 5], inn[i]))], D)
    h.dazu("dachstueck", [(inn[0], inn[i], inn[i + 1]) for i in (1, 2, 3)], "Dachbahn")
    dachkasten(h, 5, 0.0, 13.5, 14.0, 17.1, [(-0.4, 8.1), (1.5, 9.4)], D)
    dachkasten(h, 5, -1.8, 1.0, 6.6, 10.5, [(-0.5, 10.1), (1.4, 11.1)], D)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(0, 16), rueckwand=P)


@V.haus("reg27", "B1HQ", "414_5656")
def reg27(h):
    """Regerstraße 27. Foto Regerstraße 27 09-2012.jpg von Nordwesten. ANNAHME: Nordost-, Südost- und Südwestseite, linker Anbau hinter der Zypresse"""
    P, S, D, HZ = "Putz#cfbd84", "Stein#bca673", "Dach#b05a3e", "Glatt#70513d"
    A = stil(P, [(1.0, 0.75, 2.3, dict(form="rund")), (5.2, 0.7, 2.0)], sockel=1.0, stein=S, rahmen="Fensterrot", b=1.1, sockelstoff=S, baender=[(5.45, 0.16, 0.06), (0.95, 0.14, 0.05)])
    h.traufen({1: 9.3, (5, 6): 8.4, (7, 10): 10.6, 11: 7.4}, sonst=11.0)
    aus = dict(art="-")
    h.rundum(A, {1: [e(1.8), e(5.35), e(7.35)], 2: dict(oben=13.1, achsen=[]), 0: None, 7: dict(oben=8.4, achsen=[e(1.7), e(4.65), e(7.6), e(10.6)]), 3: [e(1.2), e(3.55), e(6.25)], 5: [], 8: [], 10: [], 11: []})
    stufe(h, A, 0, (0.0, 2.43, 7.4, [e(1.6)]), (2.43, 11.97, 11.0, [e(2.17), e(4.97), e(7.82)]), (11.97, 13.76, 9.3, []))
    for f, y, K_ in ((1, 9.3, [(0.36, 0.0), (3.58, 3.5), (3.58, 0.0)]), (7, 8.4, [(1.9, 0.0), (1.9, 2.2), (12.29, 2.2), (12.29, 0.0)])):
        h.dazu("giebelwand", f, K_, P, y=y, stein=P, kante=0.0, dicke=0.1, ersetzt=False)      # Wand bis unter die Dachschräge
    # Holzloggia und Fachwerkgiebel
    h.dazu("loggia", 1, 3.6, 8.92, 9.35, 12.3, 1.5, [(1.9 + 3.6, 0.7, 1.0, 2.2), (2.7 + 3.6, 0.9, 0.1, 2.3), (3.5 + 3.6, 0.7, 1.0, 2.2)], P)
    h.dazu("laube", 1, 3.55, 9.05, 9.4, 0.35, 2.9, 3, None, HZ, None, kragen=True, pfosten=0.2)
    h.dazu("steinfeld", quer(h, 1, 3.6, 9.0, 0.22), [(0.0, 5.4, 9.42, 10.35)], P, 0.1)
    h.dazu("steinfeld", quer(h, 1, 3.6, 9.0, 0.22), [(0.0, 5.4, 10.33, 10.45)], HZ, 0.14)
    ko = [(3.5, 0.0), (6.3, 4.0), (9.1, 0.0)]
    h.dazu("giebelwand", 1, ko, P, [(6.3, 0.85, 1.0, 1.95)], y=12.25, first=(6.3, 3.9), tiefe=7.0, t=-0.35, stein=HZ, holz=HZ, kante=0.05, balkenbreit=0.16, fach=[(3.6, 0.1, 9.0, 0.1, 0.24), (4.2, 0.85, 8.4, 0.85), (5.0, 2.1, 7.6, 2.1), (5.6, 0.1, 5.6, 2.9), (7.0, 0.1, 7.0, 2.9), (6.3, 2.1, 6.3, 3.8)])
    h.dazu("ortgang", 1, ko, 0.6, y=12.25, stoff=D, holz=HZ, brett=0.3, t=-0.35, seite=0.55)
    # Erkerturm mit Zeltdach
    h.dazu("zwerchhaus", 3, 4.7, 7.95, 10.9, 14.0, [(6.3, 1.35, 11.2, 13.5, "rund")], "walm", 0.7, 3.4, stoff=P, stein=S, rahmen="Fensterrot", dach="Blech", ueber=0.5)
    h.dazu("platte", 3, 6.3, 2.1, 11.15, "gitter", 0.85, S)
    h.dazu("helm", h.bei(3, 6.3, 1.6), 14.2, [(1.75, 0.0), (1.35, 0.7), (0.03, 4.0)], 4, 302.0 - 45.0, D, True, 0.8)
    h.dazu("zwerchhaus", 3, 0.6, 2.0, 11.2, 12.4, [(1.3, 0.8, 11.35, 12.3)], "pult", 0.4, 2.0, t=0.15, stoff=P, stein=S, rahmen="Fensterrot", dach=D, ueber=0.3)
    h.dazu("kamin", h.bei(3, 4.0, 5.5), 15.0, 17.6, f=3)
    return dict(dach=D, giebelstoff=P, ohnegiebel=(3,), kranz_umriss=True, rueckwand=P, kranz_ohne=(0, 1, 2, 7, 8, 9, 10, 11),
                kranz_dazu=[(7.4, [*h.f(11), h.bei(0, 2.43)]), (11.0, [h.bei(0, 2.43), h.bei(0, 11.97)]), (9.3, [h.bei(0, 11.97), h.f(1)[0], h.f(1)[1], h.f(2)[1]]), (10.6, [h.bei(7, 1.9)] + [h.f(i)[1] for i in (7, 8, 9, 10)])])


@V.haus("reg28", "BBJg", "414_5656")
def reg28(h):
    """Regerstraße 28. Foto Regerstraße 28 09-2012.jpg von Süden. ANNAHME: Nordwest- und Nordostseite. Der rechte Teil des Grundrisses ist im Erdgeschoss die Glasveranda, das Obergeschoss steht zurück"""
    P, S, D, HZ = "Putz#cfcfcb", "Stein#b8aa86", "Dach#55585c", "Glatt#4d312e"
    A = stil(P, [(1.2, 0.75, 1.9), (4.95, 0.75, 1.95)], sockel=0.9, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff=S)
    h.traufen({(6, 7): 5.0}, sonst=9.3)
    p = lambda x, t: h._pkt(5, x, t)
    L = h.lang(5)
    h.rundum(A, {5: [e(2.55, je={0: dict(dach="gerade")})], 6: "weg", 7: "weg", 0: "weg", 2: []})
    h.front(p(L, 0.0), p(L, 1.1), {**A, "oben": 9.36, "achsen": []})
    h.front(p(L, 1.1), p(10.9, 1.1), {**A, "oben": 8.86, "achsen": [e(1.5, je={0: dict(br=0.1, fh=2.5)}), e(3.75, je={0: dict(br=0.1, fh=2.5)})]})
    h.front(p(10.9, 1.1), p(10.5, 10.0), {**A, "oben": 8.86, "achsen": [e(x) for x in (2.0, 5.0, 8.0)]})
    V0, V1 = h.f(7)
    VF = (h.f(6)[1], V1)
    glasfront(h, (h.f(6)[0], h.f(6)[1]), 1.9, 5.0, 2, HZ, [(2.3, 4.7)], HZ, P)
    glasfront(h, VF, 1.9, 5.0, 6, HZ, [(2.3, 4.7)], HZ, P)
    glasfront(h, (V1, p(10.9, 1.1)), 1.9, 5.0, 3, HZ, [(2.3, 4.7)], HZ, P)
    q = lambda x, t, y: (*p(x, t), y)
    a, b, c, d_ = q(L - 0.3, -1.85, 4.95), q(11.3, -1.85, 4.95), q(11.3, 1.1, 5.55), q(L - 0.3, 1.1, 5.55)
    h.dazu("dachstueck", [(a, b, c), (a, c, d_)], D)
    ko = [(-0.05, 0.0), (-0.05, 0.35), (2.5, 2.1), (L + 0.05, 0.35), (L + 0.05, 0.0)]
    h.dazu("giebelwand", 5, ko, P, [(2.2, 0.5, -0.05, 0.95), (2.85, 0.5, -0.05, 0.95)], y=9.3, stein=S, rahmen="Fensterrot", kante=0.05)
    h.dazu("ortgang", 5, ko[1:4], 1.0, y=9.3, stoff=D, holz=HZ, sprengwerk=0.6, seite=0.95, brett=0.3)
    ya, yb, x1 = 8.95, 11.45, L + 0.95
    h.dazu("dachstueck", [(q(-0.95, 12.4, ya), q(-0.95, 0.0, ya), q(2.5, 0.0, yb)), (q(-0.95, 12.4, ya), q(2.5, 0.0, yb), q(2.5, 12.4, yb)), (q(x1, 0.0, ya), q(x1, 12.4, ya), q(2.5, 12.4, yb)), (q(x1, 0.0, ya), q(2.5, 12.4, yb), q(2.5, 0.0, yb))], D)
    h.dazu("giebelwand", (p(L, 12.1), p(0.0, 12.1)), [(0.0, 0.0), (0.0, 0.3), (L - 2.5, 2.0), (L, 0.3), (L, 0.0)], P, y=9.3, stein=P, kante=0.05, ersetzt=False)
    dachkasten(h, 5, 2.0, 10.9, 1.1, 11.4, [(-0.75, 8.75), (4.0, 10.9)], D)
    h.dazu("knauf", h.bei(5, 2.5, -0.9), 11.4, 1.5, HZ)
    h.dazu("ortgang", (p(L, 12.1), p(0.0, 12.1)), [(0.0, 0.35), (L - 2.5, 2.1), (L, 0.35)], 0.8, y=9.3, stoff=D, holz=HZ, seite=0.95, brett=0.3)
    h.dazu("ueberstand", 0.9, 0.3, HZ, D, 0.8)
    h.dazu("steinfeld", 5, [(0.0, L, y, y + 0.05) for y in (4.6, 5.3, 7.9)], "Putz#b9b9b4", 0.015, fern=False)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(3, 5), rueckwand=P)


@V.haus("reg32", "CPzj", "414_5656")
def reg32(h):
    """Regerstraße 32. Foto Regerstraße 32 09-2012.jpg von Südosten. ANNAHME: Südwest-, Nordwest- und Nordostseite, unterer Teil des Erdgeschosses hinter Rhododendren"""
    P, S, D, HZ, K = "Putz#cbab78", "Stein#a8a8a4", "Dach#53626c", "Glatt#3c4349", "Klinker#80584c"
    A = stil(P, [(1.6, 0.9, 2.2, dict(form="korb")), (5.55, 0.85, 1.95, dict(form="korb"))], sockel=1.4, stein=S, rahmen="Glatt#3a4a50", b=1.1, sockelstoff=S)
    h.traufen({}, sonst=9.2)
    p = lambda x, t: h._pkt(5, x, t)
    aus = dict(art="-")
    h.rundum(A, {4: "weg", 5: "weg", 6: [], 7: [e(1.2, je={1: dict(form="auge", b=0.75, br=1.5, fh=0.75)})], 1: []})
    h.front(h.f(4)[0], p(0.0, 2.6), {**A, "oben": 9.26, "achsen": [e(x) for x in (1.95, 5.45, 8.95, 12.45)]})   # endet an der Seitenwand der Veranda
    # links die zweigeschossige Holzveranda
    F = (p(0.0, 0.0), p(4.7, 0.0))
    glasfront(h, F, 1.3, 8.75, 4, HZ, [(2.4, 4.6), (6.35, 7.85)], "Glatt#3a4a50", S)
    glasfront(h, (p(0.0, 2.6), p(0.0, 0.0)), 1.3, 8.75, 2, HZ, [(2.4, 4.6), (6.35, 7.85)], "Glatt#3a4a50", S)
    h.dazu("steinfeld", F, [(0.0, 4.7, y, y + 0.14) for y in (5.0, 5.35, 6.1, 8.1)] + [(1.175 * i - 0.09 * (i > 0), 1.175 * i + 0.1, 1.4, 8.7) for i in range(5)], "Glatt#333a40", 0.07)
    M = (p(4.7, 0.0), p(11.1, 0.0))
    L, m = 6.4, 3.2
    h.front(*M, {**A, "oben": 9.26, "achsen": [e(m, b=2.05, teilung="drei")]})
    h.dazu("steinfeld", M, [(m - 1.0, m + 1.0, 8.42, 8.62), (m - 1.0, m + 1.0, 4.76, 4.96)], K, 0.07)
    h.dazu("steinfeld", M, [(m - 1.35, m + 1.35, 6.1, 6.35), (m - 1.0, m - 0.8, 5.3, 6.1), (m + 0.8, m + 1.0, 5.3, 6.1), (0.0, 0.45, 6.3, 6.9), (L - 0.45, L, 6.3, 6.9), (0.0, 0.45, 4.2, 4.7), (L - 0.45, L, 4.2, 4.7)], S, 0.07, fern=False)
    ko = [(0.0, 0.0), (0.0, 0.5), (m, 5.0), (L, 0.5), (L, 0.0)]
    h.dazu("giebelwand", M, ko, P, [(m, 0.85, 0.35, 1.95), (m - 0.85, 0.5, 0.85, 1.75), (m + 0.85, 0.5, 0.85, 1.75)], y=9.2, first=(m, 4.9), tiefe=8.0, stein=S, kante=0.05)
    h.dazu("steinfeld", M, [(m - 0.55, m + 0.55, 11.55, 11.75)], K, 0.05, fern=False)
    h.dazu("ortgang", M, ko[1:4], 0.95, y=9.2, stoff=D, holz=HZ, sprengwerk=0.45, seite=0.7, brett=0.36)
    h.dazu("laube", M, m - 1.0, m + 1.0, 9.35, 0.9, 1.0, 2, "docken", HZ, None, pfosten=0.12)
    dachkasten(h, 5, 0.0, 11.1, 0.0, 17.0, [(-0.65, 9.1), (5.4, 13.6)], D)
    dachkasten(h, 5, 8.0, 14.4, 2.1, 15.5, [(-0.6, 9.15), (3.1, 12.0)], D)
    h.dazu("zwerchhaus", F, 2.5, 3.9, 9.3, 10.9, [(3.2, 0.85, 9.5, 10.85)], "dreieck", 1.0, 3.0, t=0.5, stoff=HZ, stein=HZ, rahmen="Glatt#8e989c", dach=D, ueber=0.3)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(5,), rueckwand=P)


@V.haus("reg29", "HBil", "414_5656")
def reg29(h):
    """Regerstraße 29. Fotos Regerstraße 29 Dresden 2020-04-22 2.jpg und Regerstraße 29 Dresden 2020-04-22 .jpg von Süden, Regerstraße 29, Dresden (516).jpg von Nordwesten, Regerstraße 29, Dresden (522).jpg von Westen.
    Das LoD2 zieht das Dach der Nordseite bis auf den Boden, Mansarde und Walme sind deshalb nach den Fotos gebaut. ANNAHME: Ostseite, linkes Drittel der Nordseite, Neigung über der Mansarde. Ohne das Glasdach über der Treppe"""
    Q, K, S, D, HZ = "Stein#c8c0ae", "Klinker#a88a5c", "Stein#a9a498", "Schiefer#6e7678", "Glatt#5a2a22"
    A = stil(Q, [(1.1, 0.95, 2.35)], sockel=1.1, stein=S, rahmen="Fensterdunkel", b=1.1, sockelstoff=S, baender=[(1.85, 0.16, 0.07), (4.75, 0.16, 0.06), (5.75, 0.55, 0.05)])
    h.traufen({}, sonst=6.35)
    kl = lambda *a: dict(achsen=list(a), wandstoff=K)
    h.rundum(A, {0: kl(e(2.7)), 1: kl(), (2, 6): "weg", 7: kl(), 8: kl(e(2.6)), 9: kl(e(2.8)), 10: [], 11: [], 12: [e(1.1, b=0.95)], 13: [e(1.07)], 14: [e(1.1, b=0.95)], 15: [],
                 16: dict(oben=4.95, achsen=[e(2.5, b=2.9, fh=2.1, teilung="drei")], baender=[(1.85, 0.16, 0.07), (4.45, 0.4, 0.06)]),
                 17: [], 18: [e(1.07, b=0.95)], 19: [e(1.07)], 20: [e(1.02, b=0.95)], 21: [], 22: [], 23: kl(e(3.0), e(8.8))})
    # Mitte der Nordseite: Treppenhaus mit kleinen Fenstern, davor der hölzerne Windfang
    M = (h.f(2)[0], h.f(6)[1])
    h.front(*M, {**A, "oben": 6.41, "reihen": [{"y": 1.1, "stoff": K, "br": 3.55, "fh": 0.85}], "baender": [(1.85, 0.16, 0.07), (5.75, 0.55, 0.05)], "achsen": [e(x, b=0.42) for x in (0.7, 1.75, 2.85, 3.95, 5.0)]})
    for f, n in ((3, 2), (4, 2), (5, 2)):
        glasfront(h, h.f(f), 1.35, 4.0, n, HZ, [(2.1, 3.7)], HZ, S)
    a, b, c, d_ = (h._pkt(4, x, t) for x, t in ((-0.25, -0.25), (2.4, -0.25), (2.4, 1.9), (-0.25, 1.9)))
    h.dazu("dachstueck", [((*a, 4.02), (*b, 4.02), (*c, 4.3)), ((*a, 4.02), (*c, 4.3), (*d_, 4.3))], "Blech")
    h.dazu("steinfeld", 4, [(0.0, 2.15, 3.8, 4.02)], HZ, 0.2)
    h.dazu("treppe", 5, 0.9, 1.4, 1.35, 8, "vor", 0.0, S)
    h.dazu("eckquader", (0, 2, 9), S)
    h.dazu("eckquader", (7,), S)
    # Westseite: blindes Klinkerfeld mit rotem Rahmen
    h.dazu("steinfeld", 9, [(6.9, 10.9, 2.35, 2.6), (6.9, 10.9, 4.35, 4.6), (6.9, 7.15, 2.6, 4.35), (10.65, 10.9, 2.6, 4.35)], "Klinker#7d3f2e", 0.02, fern=False)
    for f in (13, 19):
        h.dazu("steinfeld", f, [(0.5, 1.6, 0.35, 0.8)], "Gusseisen", 0.06, fern=False)
    # Mansarde: zwei Flügel zur Straße, dazwischen setzt sie tiefer an
    F, E_, T_, U_ = ((4779.01, 78.68), (4795.33, 76.05)), 6.35, 9.35, 10.2
    L, W = h.lang(F), 11.89
    q = lambda x, t, y: (*h._pkt(F, x, t), y)
    vier = lambda a, b, c, d: [(a, b, c), (a, c, d)]
    r, s, i, k = -0.35, 1.1, 4.6, 0.15
    T = vier(q(r, r, E_), q(5.8, r, E_), q(5.8, s, T_), q(s, s, T_)) + vier(q(10.75, r, E_), q(L - r, r, E_), q(L - s, s, T_), q(10.75, s, T_))
    T += vier(q(5.8 + k, -0.3, 4.97), q(10.75 - k, -0.3, 4.97), q(10.75, s, T_), q(5.8, s, T_))
    T += [(q(5.8, r, E_), q(5.8 + k, -0.3, 4.97), q(5.8, s, T_)), (q(10.75 - k, -0.3, 4.97), q(10.75, r, E_), q(10.75, s, T_))]
    T += vier(q(L - r, r, E_), q(L - r, W - r, E_), q(L - s, W - s, T_), q(L - s, s, T_)) + vier(q(L - r, W - r, E_), q(r, W - r, E_), q(s, W - s, T_), q(L - s, W - s, T_)) + vier(q(r, W - r, E_), q(r, r, E_), q(s, s, T_), q(s, W - s, T_))
    o, u = [q(s - 0.12, s - 0.12, T_ + 0.04), q(L - s + 0.12, s - 0.12, T_ + 0.04), q(L - s + 0.12, W - s + 0.12, T_ + 0.04), q(s - 0.12, W - s + 0.12, T_ + 0.04)], [q(i, i, U_), q(L - i, i, U_), q(L - i, W - i, U_), q(i, W - i, U_)]
    h.dazu("dachstueck", T, D)
    h.dazu("dachstueck", [w for j in range(4) for w in vier(o[j], o[(j + 1) % 4], u[(j + 1) % 4], u[j])] + vier(*u), "Dachbahn")
    for P, x in (([h.f(12)[0], h.f(12)[1], h.f(13)[1], h.f(14)[1]], 0.55), ([h.f(18)[0], h.f(18)[1], h.f(19)[1], h.f(20)[1]], 10.85)):
        I = [q(x + v_, t, 0)[:2] for v_, t in ((0.75, 1.3), (1.6, 0.15), (3.55, 0.15), (4.4, 1.3))]
        erkerdach(h, P, I, E_, T_, D, 0.3)
        h.dazu("dachstueck", vier(*((*w, T_ + 0.02) for w in I)), "Dachbahn")
    N = [h.f(1)[0], h.f(1)[1], h.f(7)[0], h.f(7)[1]]
    I = [q(x, t, 0)[:2] for x, t in ((8.35, 10.7), (8.0, 11.75), (4.5, 11.75), (4.15, 10.7))]
    erkerdach(h, N, I, E_, T_, D, 0.3)
    h.dazu("dachstueck", vier(*((*w, T_ + 0.02) for w in I)), "Dachbahn")
    for f in (13, 19):
        h.dazu("dachgaube", f, 1.07, 6.85, b=1.6, h=1.05, doppel=True, tief=2.4, t=0.05, stoff=D, stein=S, rahmen="Fensterweiss", giebel=False)
        h.dazu("helm", h.bei(f, 1.07, 0.95), 8.15, [(1.15, -0.05), (0.72, 0.4), (0.36, 1.05), (0.1, 1.75), (0.02, 1.95)], 4, 11.0, D, True, 0.3)
    for f, x in ((16, 2.5), (8, 2.6), (0, 2.7), (9, 2.8), (9, 8.9)):
        h.dazu("dachgaube", f, x, 6.0 if f == 16 else 7.0, b=0.85, h=1.3, tief=2.2, t=0.0 if f == 16 else -0.05, stoff=D, stein=S, rahmen="Fensterweiss", giebel=False, gesims=True)
    h.dazu("kamin", q(5.6, 5.2, 0)[:2], 9.6, 11.4, f=16)
    h.dazu("kamin", q(11.0, 5.2, 0)[:2], 9.6, 11.4, f=16)
    return dict(dach=D, giebelstoff=K, rueckwand=K, ohnedach=tuple(range(len(h.teile))), ohnegiebel=tuple(range(len(h.teile))), teiltraufe={i_: 6.3 for i_ in range(len(h.teile))}, kranz_umriss=True, kranz_ohne=(1, 2, 3, 4, 5, 6, 7, 16), kranz_dazu=[(4.95, list(h.f(16))), (6.35, [h.f(1)[0], *M, h.f(7)[1]])], tuer=[(5, 0.9, 0.0)])


@V.haus("reg36", "FoJJ", "414_5656")
def reg36(h):
    """Regerstraße 36. Foto Regerstraße 36 09-2012.jpg von Süden. ANNAHME: Nordwest- und Nordostseite, linke Hauswand hinter der Zypresse"""
    P, S, D, HZ = "Putz#cbc9b9", "Stein#bdb8a2", "Dach#4e5560", "Glatt#523733"
    A = stil(P, [(1.5, 0.85, 2.1), (5.6, 0.85, 1.9)], sockel=1.4, stein=S, rahmen="Fensterweiss", b=1.0, sockelstoff=P, baender=[(5.45, 0.18, 0.06), (8.5, 0.12, 0.05)])
    h.traufen({}, sonst=9.45)
    p = lambda x, t: h._pkt(5, x, t)
    h.rundum(A, {5: "weg", 4: "weg", 3: [], 6: [], 2: [e(2.4), e(6.6)]})
    B = (p(5.1, 0.0), p(10.1, 0.0))
    h.front(p(5.1, 2.1), B[0], {**A, "oben": 9.5, "achsen": []})
    h.front(*B, {**A, "oben": 9.5, "achsen": [e(1.55, b=0.85, je={1: dict(form="rund", fh=2.0)}), e(3.2, b=0.85, je={1: dict(form="rund", fh=2.0)})]})
    h.dazu("steinfeld", B, [(x - 0.12, x + 0.12, 8.62, 9.2) for x in (0.3, 1.3, 2.3, 3.3, 4.6)], S, 0.22, fern=False)
    h.dazu("steinfeld", B, [(0.75, 4.0, 6.15, 6.35)], S, 0.14)
    # Holzerker auf Steinpfeilern
    F, G = (p(0.0, 0.0), p(5.1, 0.0)), (p(0.0, 2.1), p(0.0, 0.0))
    for Q, n in ((F, 3), (G, 1)):
        glasfront(h, Q, 2.5, 8.55, n, HZ, [(2.75, 4.95), (6.6, 8.25)], HZ, P)
        w = h.lang(Q)
        h.dazu("steinfeld", Q, [(0.0, 0.5, 1.4, 5.25), (w - 0.5, w, 1.4, 5.25)], P, 0.12)
        h.dazu("steinfeld", Q, [(0.0, w, 5.25, 5.6), (0.0, w, 6.42, 6.54), (0.0, w, 7.72, 7.8)], HZ, 0.12)
    q = lambda x, t, y: (*p(x, t), y)
    a, b, c, d_, f_ = q(-0.6, -0.6, 8.6), q(5.2, -0.6, 8.6), q(5.2, 2.1, 9.3), q(-0.1, 2.1, 9.3), q(-0.6, 2.1, 8.6)
    h.dazu("dachstueck", [(a, b, c), (a, c, d_), (f_, a, d_)], D)
    dachkasten(h, 2, 0.0, 9.7, 0.0, 14.0, [(-0.65, 9.45), (4.85, 12.6)], D)
    dachkasten(h, 2, 5.5, 11.8, 5.6, 10.6, [(-0.65, 9.45), (2.5, 11.3)], D)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(4, 5), rueckwand=P)


@V.haus("reg38", "I5JA", "414_5656")
def reg38(h):
    """Regerstraße 38. Foto Regerstraße 38.jpg von Süden. ANNAHME: Nordwest- und Nordostseite. Schriftzug und Jahreszahl der Straßenseite weggelassen, die Glasveranda ohne Rankpflanzen"""
    P, S, D, GR = "Putz#d3d3d0", "Stein#cdc2a2", "Dach#484c54", "Glatt#2f5a49"
    A = stil(P, [(1.6, 0.85, 1.95), (5.4, 0.75, 1.85, dict(dach="gerade"))], sockel=1.4, stein=S, rahmen=GR, b=1.0, sockelstoff=P, baender=[(5.25, 0.26, 0.09), (8.65, 0.16, 0.06)])
    h.traufen({}, sonst=9.65)
    p = lambda x, t: h._pkt(9, x, t)
    h.rundum(A, {9: "weg", 11: [], 7: [], 5: [], 2: [], 8: None})
    h.front(h.f(8)[0], p(0.0, 1.5), {**A, "oben": 9.71, "achsen": [e(1.6), e(3.8)]})
    h.front(p(0.0, 1.5), p(5.2, 1.5), {**A, "oben": 9.7, "achsen": [e(1.4), e(3.7)]})
    B = (p(5.2, 0.0), p(10.5, 0.0))
    h.front(p(5.2, 1.5), B[0], {**A, "oben": 9.7, "achsen": []})
    h.front(*B, {**A, "oben": 9.7, "achsen": [e(1.75), e(3.5)]})
    h.dazu("steinfeld", B, [(x - 0.13, x + 0.13, 8.8, 9.4) for x in (0.25, 1.75, 3.5, 5.05)] + [(x - 0.6, x + 0.6, 5.55, 6.0) for x in (1.75, 3.5)], S, 0.14, fern=False)
    h.dazu("steinfeld", B, [(2.45, 2.8, 6.7, 8.2)], S, 0.06)
    F = (p(0.75, 0.05), p(5.2, 0.05))
    for Q, n in ((F, 3), ((p(0.75, 1.5), p(0.75, 0.05)), 1)):
        glasfront(h, Q, 1.4, 8.75, n, GR, [(2.1, 4.6), (6.4, 8.35)], GR, P)
        w = h.lang(Q)
        h.dazu("steinfeld", Q, [(0.0, w, 5.05, 5.35)], S, 0.1)
        h.dazu("steinfeld", Q, [(0.0, w, 6.2, 6.32), (0.0, w, 7.75, 7.83)], GR, 0.07)
    q = lambda x, t, y: (*p(x, t), y)
    a, b, c, d_ = q(0.2, -0.6, 8.75), q(5.2, -0.6, 8.75), q(5.2, 1.5, 9.25), q(0.2, 1.5, 9.25)
    h.dazu("dachstueck", [(a, b, c), (a, c, d_)], D)
    dachkasten(h, 8, -8.1, 4.7, 0.0, 10.5, [(-0.7, 9.65), (5.2, 12.2)], D)
    dachkasten(h, 8, -8.1, 1.1, 6.0, 13.0, [(-0.7, 9.65), (3.5, 11.4)], D)
    dachkasten(h, 8, 0.0, 6.2, 5.2, 10.5, [(-0.7, 9.65), (2.65, 11.2)], D)
    h.dazu("kamin", h.bei(8, 1.0, 3.6), 11.0, 13.4, f=8, stoff=D)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=tuple(range(12)), kranz_dazu=[(9.65, [h.f(i)[0] for i in (10, 11, *range(9))] + [p(0.0, 1.5), p(5.2, 1.5), B[0], B[1]])], rueckwand=P)


@V.haus("hb2", "D6FS", "416_5656")
def hb2(h):
    """Hans-Böhm-Straße 2. Foto Hans-Böhm-Straße 2 05-2013.jpg von Osten. ANNAHME: Nordwest- und Südwestseite, Teile der Straßenseite hinter dem Baum. Mansarde nach dem Foto, das LoD2 führt die Wände bis zum Dachknick"""
    P, S, D, L = "Putz#cdbf93", "Stein#c3b48c", "Dach#ab5a40", "Glatt#3f7f64"
    A = stil(P, [(0.6, 0.85, 1.7), (3.95, 0.8, 1.75)], sockel=0.5, stein=S, rahmen="Fensterweiss", b=1.0, sockelstoff=S, baender=[(3.75, 0.14, 0.05)])
    h.traufen({(16, 18): 7.5, (0, 2): 7.5}, sonst=7.6)
    aus = dict(art="-")
    X = (2.0, 5.3, 8.6)
    h.rundum(A, {14: [e(x) for x in X], 15: [e(1.8, je={1: aus})], 3: [], 16: [e(1.3, je={0: dict(br=0.1, fh=2.4)})], 17: [e(0.55, b=0.85)], 18: [e(0.45, b=0.75)], 0: [e(1.35, b=1.7, teilung="drei")], 1: [e(0.85, b=1.2)], 2: [], 6: [], 7: [], 8: [], 9: [], 10: [], 11: [], 12: [], 13: []})
    laeden = [(x + v * 0.82 - 0.25, x + v * 0.82 + 0.25, a, b) for x in X for v in (-1, 1) for a, b in ((1.4, 3.2), (4.7, 6.55))]
    h.dazu("steinfeld", 14, laeden, L, 0.06)
    dachkasten(h, 14, 0.0, 10.25, 0.0, 13.4, [(-0.45, 7.55), (0.25, 8.6), (1.3, 11.2), (5.1, 14.2)], D)
    dachkasten(h, 14, -2.4, 1.5, 3.6, 9.6, [(-0.4, 7.55), (0.9, 10.6), (3.0, 12.0)], D)
    dachkasten(h, 14, -4.4, 0.0, 5.5, 7.8, [(-0.35, 7.55), (1.15, 9.6)], D)
    G = (h.f(15)[0], h.f(3)[1])
    ko = [(2.3, 0.0), (2.3, 2.6), (6.6, 6.6), (10.9, 2.6), (10.9, 0.0)]
    h.dazu("giebelwand", G, ko, P, [(6.15, 0.6, 3.6, 4.6), (7.05, 0.6, 3.6, 4.6), (4.0, 1.0, 0.1, 2.3), (6.6, 1.3, 0.1, 2.3), (9.2, 1.0, 0.1, 2.3)], y=7.6, first=(6.6, 6.5), tiefe=5.2, stein=S, kante=0.06)
    h.dazu("ortgang", G, ko[1:4], 0.25, y=7.6, stoff=D, holz=P, seite=0.2, brett=0.16)
    h.dazu("altan", h.zug(16, 2), 7.55, "gitter", S)
    for x in X:
        h.dazu("zwerchhaus", 14, x - 0.75, x + 0.75, 8.1, 9.9, [(x, 0.95, 8.35, 9.75)], "pult", 0.25, 2.0, t=0.1, stoff=P, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.15)
    h.dazu("kamin", h.bei(14, 4.6, 5.0), 11.5, 15.6, f=14)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz_umriss=True, kranz_ohne=(16, 17, 18, 0, 1, 2), rueckwand=P)


# ---------------------------------------------------------------------- Rest des Elbufers, Barteldesplatz, Wägnerstraße
def stufe(h, A, k, *stuecke):
    """Kante k in Stücken verschiedener Höhe, wo das Haus hinter einem niedrigen Vorbau zurückspringt: (x0, x1, Oberkante, Achsen ab x0). In rundum steht die Kante auf None"""
    for x0, x1, oben, achsen in stuecke:
        R = [r for r in A["reihen"] if r is A["reihen"][0] or r["y"] + r["br"] + r["fh"] * 0.8 < oben]
        for w in achsen:
            w["je"] = {**{g: dict(art="-") for g, r in enumerate(R) if r["y"] + r["br"] + r["fh"] > oben - 0.35}, **w.get("je", {})}
        h.front(h.bei(k, x0), h.bei(k, x1), {**A, "reihen": R, "oben": oben + 0.06, "achsen": achsen})


def striche(h, *paare):
    """Kurze Fortsätze im LoD2-Umriss, die als freie Wand vor dem Haus stünden: Punktpaare (x, z) ab Hausmitte"""
    for a, b in paare:
        a, b = np.array(a, float) + h.ort, np.array(b, float) + h.ort
        h.ohne += [(a, b), (b, a)]


def satteldach(h, F, kontur, y, t0, t1, stoff=None):
    """Dach mit dem Querschnitt kontur (x längs der Front F, Höhe über y) von der Tiefe t0 bis t1: Giebeldach, Mansardgiebel"""
    P = lambda a, b, t: (*h._pkt(F, a, t), y + b)
    T = []
    for (a, ya), (b, yb) in zip(kontur, kontur[1:]):
        T += [(P(a, ya, t0), P(b, yb, t0), P(b, yb, t1)), (P(a, ya, t0), P(b, yb, t1), P(a, ya, t1))]
    h.dazu("dachstueck", T, stoff)


def tafel(h, F, x0, x1, y0, y1, stoff, loecher=(), t=0.0, **k):
    """Wandscheibe vor der Front F mit Fenstern (x, Breite, Sohle, Oberkante[, Form]) in Höhen über y0: Holzgeschoss, Fachwerkwand"""
    h.dazu("giebelwand", F, [(x0, 0.0), (x0, y1 - y0), (x1, y1 - y0), (x1, 0.0)], stoff, loecher, y=y0, t=t, **{"kante": 0.05, "ersetzt": False, **k})


def klapp(h, F, achsen, y0, y1, stoff, ab=0.85, b=0.5):
    """Klappläden neben den Achsen"""
    h.dazu("steinfeld", F, [(x + v * ab - b / 2, x + v * ab + b / 2, y0, y1) for x in achsen for v in (-1, 1)], stoff, 0.06)


@V.haus("hae4", "ItEt", "414_5656")
def hae4(h):
    """Händelallee 4. Foto Händelallee 4 Dresden.JPG von Nordosten. ANNAHME: Süd- und Westseite, Mitte des Erdgeschosses hinter den Bäumen, Fenster im blechgedeckten Aufbau"""
    P, S, D, L = "Putz#c6c1b3", "Stein#aaa597", "Dach#8c5c4d", "Glatt#74806f"
    A = stil(P, [(0.95, 0.55, 2.15)], sockel=0.8, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=S, gewaende=None)
    h.traufen({(6, 11): 6.6}, sonst=5.2)
    h.ohne += [tuple(np.array(h._pkt(4, x, -3.4)) for x in (5.5, 10.25))]            # Wandstück des LoD2 über dem Dach des Erkers
    h.dazu("dachstueck", [tuple((*h._pkt(4, x, t), 6.99) for x, t in w) for w in (((5.5, -3.45), (10.25, -3.45), (10.25, -2.6)), ((5.5, -3.45), (10.25, -2.6), (5.5, -2.6)))], D)
    F = (h.f(14)[0], h.f(16)[1])
    B = h.lang(F)
    h.rundum(A, {14: "weg", 15: "weg", 16: "weg", 13: [], 12: [e(1.7)], 9: [e(1.5, b=1.4)], 0: [e(2.4), e(5.6)]})
    X = (2.0, B / 2, B - 2.0)
    h.front(*F, {**A, "oben": 5.2, "achsen": [e(X[0], b=1.75, teilung="drei"), e(X[1], b=1.2, je={0: dict(art="-")}), e(X[2], b=1.75, teilung="drei")]})
    h.dazu("steinfeld", F, [(x - 1.25 + i * 2.3, x - 1.05 + i * 2.3, 0.8, 4.3) for x in X for i in (0, 1)] + [(x - 1.05, x + 1.05, 4.15, 4.3) for x in X], S, 0.05, fern=False)
    K = [(0.0, 0.0), (0.45, 3.2), (B / 2, 7.1), (B - 0.45, 3.2), (B, 0.0)]
    h.dazu("giebelwand", F, K, P, [(x, 1.15, 0.75, 2.45) for x in X] + [(B / 2, 1.0, 3.95, 4.95, "auge")], y=5.2, stein=P, kante=0.08)
    klapp(h, F, X, 5.95, 7.7, L, 0.88, 0.52)
    h.dazu("steinfeld", F, [(0.0, B, 5.0, 5.3)], S, 0.16)
    h.dazu("steinfeld", F, [(0.35, B - 0.35, 8.25, 8.45)], S, 0.1)
    h.dazu("ortgang", F, K, 0.5, y=5.2, stoff=D, holz="Glatt#5b4d44", seite=0.25)
    satteldach(h, F, [(-0.25, -0.1), (0.4, 3.25), (B / 2, 7.2), (B - 0.4, 3.25), (B + 0.25, -0.1)], 5.2, 0.0, 9.0, D)
    r, *w = [(*h._pkt(F, x, t), y) for x, t, y in ((B / 2, 9.0, 12.4), (0.4, 9.0, 8.45), (0.4, 13.0, 8.45), (B - 0.4, 13.0, 8.45), (B - 0.4, 9.0, 8.45))]
    h.dazu("dachstueck", [(w[i], w[i + 1], r) for i in range(3)], D)      # hinterer Abschluss des Giebeldachs im Hauptdach
    dachkasten(h, F, -3.4, 9.7, 1.5, 15.8, [(-0.3, 5.1), (0.55, 8.4), (6.4, 11.5)], D)
    BL = "Glatt#9ba0a5"
    h.dazu("zwerchhaus", 0, 1.6, 7.6, 5.1, 9.2, [(x, 1.1, 6.2, 7.9) for x in (2.7, 4.6, 6.5)], "segment", 0.9, 4.6, t=0.25, stoff=BL, stein=BL, dach="Glatt#a4aab2", ueber=0.15)
    h.dazu("zwerchhaus", 6, 0.6, 2.2, 5.2, 7.9, [(1.4, 1.0, 6.0, 7.6)], "walm", 0.6, 2.2, t=0.4, dach=D, ueber=0.25)
    h.dazu("kamin", h._pkt(F, B / 2 + 0.8, 7.5), 11.0, 13.4, f=14)
    return dict(dach=D, giebelstoff=P, ohnedach=(1, 2, 3), kranz_umriss=True, rueckwand=P, flachstoff="Dachbahn")


@V.haus("wal11", "Hzus", "414_5656")
def wal11(h):
    """Waldparkstraße 11. Foto Waldparkstraße 11 Dresden.JPG von Süden. ANNAHME: Nordwest-, Nordost- und Südostseite. Die Figuren auf der Terrasse sind weggelassen"""
    P, S, D, HZ = "Putz#a8946f", "Stein#d8d6cb", "Dach#75655d", "Glatt#a8642c"
    A = stil(P, [(1.4, 0.75, 1.95), (4.75, 0.75, 1.0)], sockel=1.3, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff="Putz#a7a496")
    h.traufen({(5, 11): 4.7, 15: 5.0, (0, 1): 5.0}, sonst=6.9)
    F = (h.f(6)[0], h.f(10)[1])
    q = lambda x, t: h._pkt(4, x, t)
    h.rundum(A, {4: [e(1.6)], 5: [e(1.7, je={1: dict(art="-")})], 6: "weg", 7: "weg", 8: "weg", 9: "weg", 10: "weg", 11: [], 12: [e(1.45)], 13: [e(2.6), e(5.2), e(7.9)], 3: [e(2.4), e(5.2), e(8.0)]})
    h.front(*F, {**A, "oben": 4.72, "achsen": [e(2.75, je={0: dict(art="tuer", b=1.15, fh=2.35), 1: dict(art="-")})]})
    h.dazu("altan", [q(3.2, 0.0), F[0], F[1], q(9.0, -0.2)], 4.72, None, P)
    G = (q(3.2, -0.45), q(9.0, -0.45))
    h.front(*G, {**A, "oben": 7.1, "achsen": []})
    m = 2.9
    K = [(0.0, 0.0), (m, 2.5), (5.8, 0.0)]
    h.dazu("giebelwand", G, [(0.0, -2.4), (0.0, 0.0), (m, 2.5), (5.8, 0.0), (5.8, -2.4)], P, [(m, 1.05, -2.0, 0.35)], y=7.1, t=-0.03, stein=S, kante=0.06, ersetzt=False)
    h.dazu("ortgang", G, K, 0.75, y=7.1, stoff=D, holz="Glatt#5a4c42", seite=0.75, sprengwerk=False)
    satteldach(h, G, [(-0.7, -0.6), (m, 2.6), (6.5, -0.6)], 7.1, 0.0, 6.0, D)
    klapp(h, 12, (1.45,), 2.1, 4.15, "Glatt#8d8478", 0.82, 0.48)
    h.dazu("laube", F, 1.15, 4.3, 1.35, 1.45, 2.35, 3, None, HZ, None, kragen=False, unterbau="Stein#a7a496", pfosten=0.24, buege=0.5)
    for x in (1.3, 3.65):
        h.dazu("steinfeld", quer(h, F, x, x + 0.5, 1.42), [(0.0, 0.5, 1.4, 2.3), (0.22, 0.28, 2.3, 3.6)] + [(0.0, 0.5, y, y + 0.05) for y in (2.6, 2.9, 3.2)], HZ, 0.04, fern=False)
    dachkasten(h, F, 0.85, 4.6, -1.85, 1.0, [(0.0, 3.65), (1.3, 4.5)], "Schiefer#7f868b")
    h.dazu("treppe", quer(h, F, 0.0, 5.75, 1.45), 2.75, 1.7, 1.35, 5)
    # Giebelseiten und Anbau: Dachüberstand an den Schrägen, keine Traufe am Giebelfuß
    for f, k in ((3, [(0.0, 6.92), (5.25, 10.34), (10.38, 6.92)]), (13, [(0.0, 6.92), (5.2, 10.34), (10.43, 6.92)]), (1, [(-0.4, 4.75), (2.75, 6.75)]), (15, [(0.5, 6.75), (3.65, 4.75)])):
        h.dazu("ortgang", f, k, 0.5, y=0.02, stoff=D, holz="Glatt#5a4c42", seite=0.8 if len(k) > 2 else 0.35)
    h.dazu("ueberstand", 0.7, 0.55, "Glatt#5a4c42", D)
    h.dazu("kamin", q(8.2, 3.6), 8.5, 11.4, f=4, stoff="Putz#c9c0a6")
    return dict(dach=D, giebelstoff=P, rueckwand=P, flachstoff="Dachbahn", kranz=False, kranz_umriss=True, kranz_ohne=(1, 3, 5, 6, 7, 8, 9, 10, 11, 13, 15), dachloch=[(h.f(4), 3.2, 9.0, 0.0)])


@V.haus("goe63", "HfVX", "416_5656")
def goe63(h):
    """Goetheallee 63. Foto Goetheallee 63 Dresden.JPG von Westen, Erdgeschoss hinter der Hecke. ANNAHME: Erdgeschoss, Nordost- und Südostseite, Maß des gerundeten Glaserkers"""
    P, D, HZ = "Putz#d9dad6", "Dach#63656a", "Glatt#8e4c37"
    A = stil(P, [(0.8, 0.8, 1.6), (3.7, 0.7, 1.55, dict(form="segment"))], sockel=0.6, stein=P, rahmen="Fensterweiss", b=1.05, sockelstoff="Stein#a9a79d", gewaende=None)
    h.traufen({(2, 3): 6.6}, sonst=6.0)
    h.rundum(A, {0: [e(1.8), e(4.0), e(7.4)], 1: [e(2.3)], 2: [e(1.5, je={1: dict(form="gerade")})], 3: [e(1.5), e(3.9)], 4: [e(1.4)], 5: [e(2.2)], 6: [e(2.0), e(4.8), e(7.6)], 7: [e(2.2), e(5.0), e(9.0), e(12.0)]})
    K = [(0.0, 0.0), (4.8, 4.5), (9.6, 0.0)]
    for f in (0, 6):
        h.dazu("giebelwand", f, K, P, [(4.8, 0.9, 1.2, 2.5)] if f else [], y=6.0, stein=P, kante=0.05)
        h.dazu("ortgang", f, K, 0.55, y=6.0, stoff=D, holz=HZ, brett=0.34, seite=0.6)
    satteldach(h, 0, [(-0.6, -0.5), (4.8, 4.6), (10.2, -0.5)], 6.0, 0.0, 14.5, D)
    G = [(0.0, 0.0), (2.75, 2.9), (5.5, 0.0)]
    h.dazu("giebelwand", 3, G, P, [], y=6.6, stein=P, kante=0.05)
    h.dazu("ortgang", 3, G, 0.55, y=6.6, stoff=D, holz=HZ, brett=0.34, seite=0.5)
    satteldach(h, 3, [(-0.5, -0.45), (2.75, 3.0), (6.0, -0.45)], 6.6, 0.0, 7.0, D)
    GL = "Glatt#8fa6b8"
    h.dazu("turm", h.bei(3, 1.6, 0.35), 1.15, 7.2, seiten=16, y0=3.9, kragen=0.3, reihen=[(4.5, 2.3, 0.4)], stoff=GL, stein="Fensterweiss", rahmen="Fensterweiss", helmstoff=GL, helm=[(1.04, 0), (0.8, 0.3), (0.02, 0.55)], spitze=0.0)
    h.dazu("zwerchhaus", 1, 1.4, 2.9, 5.9, 7.7, [(2.15, 0.95, 6.3, 7.5)], "dreieck", 0.8, 3.0, t=0.5, stoff=P, stein=HZ, dach=D, ueber=0.25)
    h.dazu("ueberstand", 0.55, 0.9, HZ, D)
    h.dazu("kamin", h.bei(0, 5.6, 7.4), 9.0, 11.6, f=0, stoff="Putz#8b8983")
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), kranz=False, rueckwand=P)


@V.haus("bar2", "B8y1", "416_5656")
def bar2(h):
    """Barteldesplatz 2. Foto Barteldesplatz 2.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite, Erdgeschoss der linken Holzveranda hinter dem Gesträuch"""
    P, S, D, HZ = "Putz#dedad0", "Stein#aca595", "Dach#8f5a47", "Glatt#3c4a3c"
    A = stil(P, [(2.4, 0.3, 2.05, dict(form="rund")), (5.75, 0.6, 1.7)], sockel=0.6, stein=S, rahmen="Fensterdunkel", b=1.1, sockelstoff=S, baender=[(2.25, 0.18, 0.06), (5.6, 0.2, 0.06)])
    h.traufen({(5, 7): 8.5, (10, 12): 4.6, 4: 7.7, 8: 7.7, 0: 8.4}, sonst=8.0)
    F = (h.f(4)[0], h.f(8)[1])
    B, m = h.lang(F), 4.5
    aus = dict(art="-")
    h.rundum(A, {4: [e(1.0, b=1.0, je={1: aus})], 5: [], 6: [e(1.6, b=1.5, je={1: dict(b=1.15)})], 7: [], 8: [e(1.6, b=1.15, je={1: aus})], 9: [e(1.9), e(4.4)], 10: [], 11: [e(2.1, je={0: dict(form="gerade")})], 12: [], 1: [], 14: []})
    # Schweifgiebel vor dem Satteldach, daneben dunkelgrün verschalte Zwickel
    h.dazu("giebelwand", F, [(0.0, 0.0), (0.0, 0.3), (4.3, 3.9), (B, 0.0)], HZ, y=7.7, stein=HZ, kante=0.05, ersetzt=False)
    h.dazu("giebelwand", F, schweif(m, [(2.6, -7.0), (2.6, 1.7), (2.05, 2.7, 0.32), (0.8, 3.65, -0.26), (0.55, 4.35, -0.1), (0.0, 4.85, 0.3)], 7), P, [(m, 0.95, 2.15, 3.1, "auge")], y=7.7, t=-0.14, stein=S, kante=0.2, abdeckung=S)
    h.dazu("knauf", h.bei(F, m, -0.1), 12.5, 1.0, S)
    dachkasten(h, F, 2.6, 6.4, -1.8, 1.6, [(-0.12, 8.45), (0.2, 8.85), (0.55, 9.35), (1.1, 9.7), (1.7, 9.8)], D)
    # Holzverandenanbauten im Obergeschoss
    tafel(h, quer(h, F, -0.1, 1.95, 0.35), 0.0, 2.05, 5.0, 7.8, HZ, [(0.6, 0.7, 0.9, 2.3), (1.45, 0.7, 0.9, 2.3)], stein=HZ, rahmen="Fensterweiss")
    tafel(h, quer(h, F, 7.2, B, 0.3), 0.0, B - 7.2, 5.0, 7.8, HZ, [(1.15, 0.95, 0.9, 2.45)], stein=HZ, rahmen="Fensterweiss")
    h.dazu("pult", F, -0.35, 1.95, 0.9, 7.55, 8.9, 0.3, D, HZ)
    h.dazu("laube", 3, 11.6, 15.8, 2.3, 1.5, 2.6, 3, "docken", HZ, ("pult", D, 0.7), kragen=False, unterbau=P)
    satteldach(h, F, [(-0.6, -0.4), (4.3, 4.2), (B + 0.6, -0.55)], 7.7, 0.1, 16.0, D)
    h.dazu("ortgang", 0, [(0.0, 9.52), (3.45, 11.3), (5.57, 8.36)], 0.5, y=0.02, stoff=D, holz=HZ, seite=0.5)
    h.dazu("ueberstand", 0.5, 0.9, HZ, D)
    h.dazu("kamin", h.bei(F, 5.4, 8.0), 10.5, 13.4, f=4)
    return dict(dach=D, giebelstoff=P, ohnedach=(2,), kranz=False, kranz_ohne=(0,), rueckwand=P, flachstoff="Dachbahn")


@V.haus("bar4", "IMCl", "416_5656")
def bar4(h):
    """Barteldesplatz 4. Foto Barteldesplatz 4 08-2012.jpg von Südwesten. ANNAHME: Nordwest- und Nordostseite, Südostseite nach der Straßenseite"""
    P, S, D, L, HZ, SF = "Putz#f0bf7a", "Stein#a9a392", "Dach#b3664a", "Glatt#3f7a5c", "Glatt#3a2a27", "Schiefer#7d838a"
    A = stil(P, [(1.6, 1.0, 2.0), (5.75, 1.0, 1.95)], sockel=1.15, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff="Putz#d9c59c", baender=[(1.15, 0.45, 0.07)])
    h.traufen({(3, 7): 8.4, (10, 13): 9.75}, sonst=10.5)
    aus = dict(art="-")
    q = lambda x, t: h._pkt(14, x, t)
    h.front(q(-9.8, 12.3), q(-9.8, 4.5), {**A, "oben": 10.5, "achsen": []})

    h.rundum(A, {9: [d(2.75)], 10: [e(0.75, b=0.85)], 11: [e(0.68, b=0.85)], 12: [e(0.75, b=0.85)], 13: [], 14: [e(1.75), e(4.9, je={0: dict(b=1.2, form="rund"), 1: aus})], 15: [d(2.6)], 16: [], 17: [e(2.0)], 22: [e(1.3), e(3.6)], 8: [e(2.2)]})
    for f, X, ab in ((9, (2.75,), 1.5), (14, (1.75,), 0.88), (15, (2.6,), 1.5)):
        for y in (2.6, 6.75):
            klapp(h, f, X, y, y + 2.0, L, ab, 0.55)
            h.dazu("giebelwand", f, [w for x in X for w in ((x - ab - 0.2, 0.0), (x - ab, 0.75), (x - ab + 0.2, 0.0), (x - ab, -0.75))], "Fensterweiss", y=y + 1.0, t=-0.13, dicke=0.04, kante=0.0, ersetzt=False, fern=False)
            h.dazu("giebelwand", f, [w for x in X for w in ((x + ab - 0.2, 0.0), (x + ab, 0.75), (x + ab + 0.2, 0.0), (x + ab, -0.75))], "Fensterweiss", y=y + 1.0, t=-0.13, dicke=0.04, kante=0.0, ersetzt=False, fern=False)
    for f in (10, 11, 12):
        h.dazu("steinfeld", f, [(0.0, h.lang(f), y, z) for y, z in ((2.2, 2.6), (4.62, 5.0), (6.35, 6.75), (8.7, 9.1))], S, 0.06, fern=False)
    # verschieferter Aufbau mit Zeltdach über dem Rundererker
    c = h._pkt(14, -2.4, 1.75)
    h.dazu("turm", c, 3.0, 12.7, seiten=8, nach=221, y0=9.7, kragen=0.35, reihen=[(10.6, 1.4, 1.5)], stoff=SF, stein=SF, rahmen="Fensterweiss", helmstoff=D, helm=[(1.13, 0), (0.92, 0.17), (0.02, 1.15)], spitze=1.8)
    # Holzveranda im Obergeschoss rechts
    tafel(h, quer(h, 14, 3.55, 6.35, 0.3), 0.0, 2.8, 5.3, 8.7, HZ, [(0.75, 1.0, 1.1, 2.7), (2.05, 1.0, 1.1, 2.7)], stein="Fensterweiss", rahmen="Fensterweiss")
    h.dazu("pult", 14, 3.4, 6.5, 0.8, 8.75, 9.55, 0.3, D, HZ)
    dachkasten(h, 14, 2.0, 6.2, 0.0, 5.5, [(-1.0, 9.95), (0.4, 10.75), (2.0, 12.4)], D)
    dachkasten(h, 14, -9.8, 4.65, 0.0, 18.5, [(-1.0, 9.95), (0.4, 10.75), (6.9, 17.3)], D)
    dachkasten(h, 14, -12.0, -8.6, 4.5, 12.3, [(-0.45, 8.2), (1.6, 10.0)], D)
    h.dazu("steinfeld", 14, [(3.5, 6.2, 5.05, 5.3)], S, 0.25)
    h.dazu("ueberstand", 0.95, 0.55, HZ, D, 0.8)
    return dict(dach=D, giebelstoff=P, kranz=False, kranz_umriss=True, kranz_ohne=(10, 11, 12, 13, 3, 4, 5, 6, 7), ohnedach=(0,), rueckwand=P)


@V.haus("wae3", "H6MA", "414_5656")
def wae3(h):
    """Wägnerstraße 3. Foto Wägnerstraße 3 09-2012.jpg von Südwesten. Das Dach war 2012 rot gedeckt, das Luftbild 2025 zeigt es dunkelgrau. ANNAHME: Nordost- und Südostseite, Gauben der Südostseite nach dem Luftbild"""
    P, S, D, HZ = "Putz#ac8a5c", "Stein#9b978c", "Dach#66666a", "Glatt#6e675c"
    A = stil("Putz#93826a", [(1.3, 0.55, 1.95), (5.4, 0.5, 1.95)], sockel=1.1, stein=S, rahmen="Fensterweiss", b=1.15, eg=P, sockelstoff=S, gewaende=None)
    h.traufen({7: 8.65, 0: 8.0}, sonst=9.25)
    B = h.lang(4)
    X = (2.15, 4.6, 7.0, 9.4)
    h.rundum(A, {4: [e(x) for x in X[:3]] + [e(X[3], je={0: dict(art="-")})], 3: [e(x) for x in (2.2, 5.4, 8.6, 11.8)], 5: [e(1.6), e(4.6)], 7: [e(1.9)], 6: [], 8: [], 9: [e(2.6)], 1: []})
    bo = [(-0.62, 0.0)] + [(-0.62 * math.cos(math.pi * i / 10), 0.62 * math.sin(math.pi * i / 10)) for i in range(11)] + [(0.62, 0.0)]
    for x in X[:3]:
        h.dazu("giebelwand", 4, [(x + a, b) for a, b in bo[1:-1]], "Putz#c6b592", y=3.86, t=-0.05, dicke=0.05, kante=0.08, stein=S, ersetzt=False, fern=False)
    h.dazu("steinfeld", 4, [(0.0, B, 7.6, 8.4)], "Putz#8f8980", 0.03, fern=False)
    h.dazu("steinfeld", 4, [(x - 0.7, x + 0.7, 5.62, 5.86) for x in X], "Glatt#7f9488", 0.1, fern=False)
    # geschweifter Glockengiebel, unten ausschwingend, hinter dem durchlaufenden Dachrand
    m = B / 2
    G = quer(h, 4, 0.0, B, -0.75)
    K = schweif(m, [(4.1, 0.0), (3.1, 1.0, -0.2), (2.6, 2.5, -0.06), (1.95, 3.9, 0.08), (0.0, 5.7, 0.2)], 7)
    h.dazu("giebelwand", G, K, "Putz#c0b398", [(m + v, 0.95, 1.0, 2.55) for v in (-1.25, 0.0, 1.25)], y=9.2, stein=S, kante=0.12, ersetzt=False)
    satteldach(h, G, K, 9.2, 0.0, 5.0, D)
    KU = "Glatt#8fae9c"
    h.dazu("zwerchhaus", 4, 8.45, 10.75, 0.6, 3.75, [(9.0, 0.55, 1.7, 3.4), (9.75, 0.75, 1.7, 3.4), (10.4, 0.4, 1.7, 3.4)], "walm", 0.45, 1.0, t=-0.95, stoff=S, stein=S, dach=KU, ueber=0.15)
    for x in (5.6, 9.8):
        h.dazu("zwerchhaus", 3, x - 0.95, x + 0.95, 9.0, 10.9, [(x, 0.95, 9.7, 10.9)], "segment", 0.75, 3.2, t=0.5, stoff=P, dach=D, ueber=0.12)
    for f, x in ((5, 1.7), (5, 4.6), (7, 1.9)):
        h.dazu("zwerchhaus", f, x - 0.75, x + 0.75, 9.2, 10.7, [(x, 0.95, 9.6, 10.6)], "walm", 0.6, 3.0, t=0.7, stoff=D, dach=D, ueber=0.2)
    h.dazu("ueberstand", 1.05, 0.35, HZ, D, None)
    h.dazu("kamin", h.bei(4, 3.6, 5.6), 12.0, 16.2, f=4, stoff="Putz#a59c8d")
    return dict(dach=D, giebelstoff=P, kranz=False, kranz_ohne=(8,), rueckwand=P)


@V.haus("wae12", "C8mh", "414_5656")
def wae12(h):
    """Wägnerstraße 12. Foto Wägnerstraße 12 09-2012.jpg von Nordosten. ANNAHME: Südwest- und Nordwestseite, Südostseite nur im Anschnitt sichtbar"""
    P, S, D, HZ, FW = "Putz#dbab55", "Stein#a89f8c", "Dach#6b4b45", "Glatt#3b2d29", "Putz#d8c9a4"
    A = stil(P, [(1.1, 0.75, 1.95), (4.7, 0.7, 1.75)], sockel=0.9, stein=S, rahmen="Fensterweiss", b=1.0, sockelstoff=S)
    h.traufen({(14, 17): 5.6, (5, 7): 7.5}, sonst=7.9)
    q = lambda x, t: h._pkt(27, x, t)
    aus = dict(art="-")
    F = (h.f(25)[0], h.f(27)[1])
    B = h.lang(F)
    h.rundum(A, {25: "weg", 26: "weg", 27: "weg", 28: "weg", 29: "weg", 0: "weg", 1: "weg", 2: "weg", 3: [e(1.45)], 4: [], 5: [e(1.55)], 24: [e(1.4, je={1: aus}), e(3.4, je={1: aus})], 22: [e(1.5), e(3.9)], 20: [e(1.9)], 6: [e(2.4), e(4.9), e(7.4)]})
    h.front(*F, {**A, "oben": 7.9, "achsen": [e(3.45, je={0: dict(b=1.15, br=0.1, fh=2.75, form="rund"), 1: aus})]})
    # vorkragender Fachwerkgiebel
    V_ = quer(h, F, -0.05, B - 0.05, 0.32)
    K = [(0.0, 0.0), (0.0, 3.3), (2.4, 8.7), (B, 3.5), (B, 0.0)]
    fach = [(0.1, 0.0, 0.1, 3.3), (1.6, 0.0, 1.6, 3.4), (2.6, 0.0, 2.6, 3.4), (0.0, 0.1, B, 0.1), (0.0, 1.35, 2.6, 1.35), (0.0, 3.3, B, 3.3), (0.3, 3.85, B - 0.3, 3.85), (1.45, 3.85, 1.45, 6.3), (3.45, 3.85, 3.45, 6.0), (0.95, 6.3, B - 1.0, 6.3, 0.32),
            (1.35, 7.0, 3.45, 7.0), (2.4, 6.3, 2.4, 8.5), (1.5, 6.4, 2.3, 7.6), (3.3, 6.4, 2.5, 7.6), (0.15, 0.2, 1.5, 2.2), (0.15, 3.2, 1.5, 1.45), (0.6, 3.9, 1.4, 5.6), (1.7, 0.15, 2.5, 1.3), (2.5, 0.15, 1.7, 1.3), (3.5, 3.9, 4.2, 4.5), (4.2, 3.9, 3.5, 4.8)]
    h.dazu("giebelwand", V_, K, FW, [(2.0, 0.82, 4.35, 5.95), (2.93, 0.82, 4.35, 5.95), (3.5, 0.95, 0.35, 2.6)], y=4.6, stein=HZ, rahmen="Fensterweiss", kante=0.06, fach=fach, holz=HZ, ersetzt=False)
    h.dazu("ortgang", V_, [(-0.35, 2.5), (2.4, 8.7), (B, 3.5)], 0.6, y=4.6, stoff=D, holz=HZ, brett=0.34, seite=0.3)
    h.dazu("knauf", h._pkt(V_, 2.4, -0.4), 13.2, 0.5, D)
    h.dazu("laube", V_, 2.75, B + 0.35, 4.85, 1.15, 2.75, 2, "docken", HZ, ("pult", D, 0.55), kragen=True, buege=0.4)
    SV = (h._pkt(24, -0.0, -0.12), h._pkt(24, h.lang(24) + 0.3, -0.12))
    tafel(h, SV, 0.0, h.lang(SV), 4.6, 7.95, FW, [(1.5, 0.8, 0.8, 2.3), (3.3, 0.8, 0.8, 2.3)], stein=HZ, holz=HZ, t=-0.2, fach=[(x, 0.0, x, 3.3) for x in (0.1, 1.0, 2.0, 2.8, 3.8, h.lang(SV) - 0.1)] + [(0.0, y, h.lang(SV), y) for y in (0.1, 0.75, 2.4, 3.25)])
    h.dazu("zwerchhaus", F, 0.0, 2.35, 0.5, 4.0, [(0.5, 0.6, 1.8, 3.6), (1.45, 1.1, 1.8, 3.6)], "walm", 0.65, 1.15, t=-1.05, stoff=HZ, stein=HZ, rahmen="Fensterweiss", dach="Schiefer#5f6167", ueber=0.3)
    # Rundturm mit Spitzhelm, unten rauer Putz
    c = q(5.9, -0.15)
    h.dazu("turm", c, 2.05, 11.1, seiten=16, reihen=[(9.0, 1.6, 0.62)], wo=(35, 80, 350, 305), stoff=P, stein=S, rahmen="Fensterweiss", helmstoff=D, helm=[(1.3, 0), (0.98, 0.2), (0.02, 2.15)], baender=[(4.5, 0.18, 0.09)], spitze=2.0)
    h.dazu("turm", c, 2.13, 4.5, seiten=16, reihen=[], stoff="Putz#b08c4c", stein=S, helm=None)
    # Dächer: Giebeldach über dem Fachwerkgiebel, quer dazu der Nordwestflügel
    satteldach(h, 27, [(-1.95, -0.6), (1.65, 5.35), (4.9, -0.1)], 7.9, -0.6, 14.4, D)
    h.dazu("giebelwand", (q(4.9, 14.1), q(-1.6, 14.1)), [(0.0, 0.0), (3.25, 5.1), (6.5, 0.0)], P, [(3.25, 0.9, 1.4, 2.7)], y=7.9, stein=S, kante=0.05, ersetzt=False)
    satteldach(h, 6, [(-0.55, -0.45), (4.9, 4.9), (10.15, -0.45)], 7.6, -0.45, 11.5, D)
    h.dazu("giebelwand", 6, [(0.0, 0.0), (4.9, 4.75), (9.6, 0.0)], P, [(4.8, 1.0, 1.3, 2.7)], y=7.5, stein=S, kante=0.05)
    h.dazu("ortgang", 6, [(-0.55, -0.45), (4.9, 4.9), (10.15, -0.45)], 0.5, y=7.6, stoff=D, holz=HZ, brett=0.3, seite=0.1, tief=0.1)
    dachkasten(h, 27, 3.9, 10.4, 0.2, 4.0, [(-0.4, 7.7), (1.9, 9.5)], D)
    dachkasten(h, 27, -2.3, 1.0, 10.1, 14.1, [(-0.4, 7.7), (1.65, 9.55)], D)
    dachkasten(h, 27, -0.6, 4.9, 14.0, 17.8, [(-0.3, 5.5), (1.9, 6.5)], D)
    for x in (3.4, 6.6):
        h.dazu("zwerchhaus", (q(-1.3, 10.0), q(-1.3, 0.0)), x - 0.75, x + 0.75, 8.0, 10.0, [(x, 0.95, 8.7, 9.9)], "walm", 0.9, 2.6, t=0.35, stoff=HZ, stein=HZ, rahmen="Fensterweiss", dach=D, ueber=0.3)
    h.dazu("ueberstand", 0.4, 0.6, HZ, D)
    h.dazu("kamin", q(2.6, 9.0), 10.4, 14.6, f=27)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), ohnegiebel=tuple(range(len(h.teile))), kranz=False, kranz_umriss=True, teiltraufe={2: 7.9, 3: 7.9, 4: 7.9, 5: 7.9}, kranz_ohne=(6, 25, 26, 27, 28, 29, 0, 1, 2, 24), rueckwand=P, flachstoff="Dachbahn")


@V.haus("wae14", "IDe3", "414_5656")
def wae14(h):
    """Wägnerstraße 14, Villa Elisabeth. Foto Wägnerstraße 14.jpg von Südosten (Paulusplatz). ANNAHME: Nordost- und Nordwestseite, Flügel im Westen nur zum Teil sichtbar"""
    P, S, D, HZ = "Putz#d9ced1", "Stein#a8a18f", "Schiefer#6b6a68", "Glatt#83707a"
    A = stil(P, [(1.9, 1.0, 1.95), (5.75, 0.6, 1.5)], sockel=1.7, stein=P, rahmen="Fensterweiss", b=1.05, sockelstoff=S, gewaende=None)
    h.traufen({(16, 18): 6.6, (19, 21): 6.6, (0, 1): 6.6, (8, 11): 4.6, (12, 15): 4.4, (2, 7): 8.6}, sonst=6.6)
    q = lambda x, t: h._pkt(19, x, t)
    aus = dict(art="-")
    h.rundum(A, {19: [e(0.95, b=0.8, je={1: aus}), e(8.6, b=1.6, je={0: dict(teilung="drei", form="korb", fh=2.1), 1: aus})], 20: [e(2.0, je={1: aus}), e(4.7, je={1: aus})], 0: [e(2.2), e(4.6)], 21: [], 17: [], 18: [], 16: [e(1.6, je={1: aus}), e(4.6, je={1: aus})],
                 15: [e(2.1, je={0: dict(b=2.4, br=-0.6, fh=3.0, form="rund", teilung="drei"), 1: aus})], 14: [], 13: [], 12: [e(0.75, je={1: aus})], 11: [e(x, b=1.3, je={0: dict(br=0.35, fh=1.85), 1: aus}) for x in (2.2, 5.7, 9.2)], 9: [e(x, je={0: dict(br=0.35, fh=1.85), 1: aus}) for x in (3.0, 6.5, 10.0)], 7: "weg"})
    # Rückseite: hoch nur vor dem Hauptbau, daneben der niedrige Zwischenbau
    h.front(h.f(7)[0], h.bei(7, 4.0), {**A, "oben": 8.66, "achsen": [e(2.0)]})
    h.front(h.bei(7, 4.0), h.f(7)[1], {**A, "reihen": A["reihen"][:1], "oben": 4.5, "achsen": [e(2.2)]})
    dachkasten(h, 19, -0.9, 8.8, 12.6, 16.3, [(-0.45, 8.45), (1.7, 10.4)], D)
    dachkasten(h, 11, 0.0, h.lang(11), 0.0, 6.95, [(-0.4, 4.45), (1.7, 6.0)], D)
    # Fachwerkstreifen unter der Traufe
    fachwerk(h, 19, [0.15, 1.3, 2.4, 3.6, 4.8, 6.0], ((0.0, 6.2, 5.5), (0.0, 6.2, 6.45)), 5.5, 6.5, HZ, 0.16)
    # Krüppelwalmgiebel rechts mit Balkon
    G = quer(h, 19, 6.05, 11.3, 0.25)
    m = 2.62
    K = [(0.0, -1.1), (0.0, 0.0), (0.5, 0.75), (1.75, 3.0), (3.5, 3.0), (4.75, 0.75), (5.25, 0.0), (5.25, -1.1)]
    h.dazu("giebelwand", G, K, P, [(m, 1.35, -0.75, 1.55)], y=6.6, stein=HZ, rahmen="Fensterdunkel", kante=0.08, ersetzt=False, holz=HZ, balkenbreit=0.17,
           fach=[(0.0, -1.0, 5.25, -1.0), (0.0, 0.0, 1.8, 0.0), (3.4, 0.0, 5.25, 0.0), (0.9, 1.9, 4.35, 1.9), (1.8, -1.0, 1.8, 1.9), (3.44, -1.0, 3.44, 1.9), (m, 1.9, m, 3.0), (0.1, -0.95, 1.7, -0.05), (0.1, -0.05, 1.7, -0.95), (3.5, -0.95, 5.1, -0.05), (3.5, -0.05, 5.1, -0.95)])
    h.dazu("laube", G, m - 1.05, m + 1.05, 5.75, 0.9, 0.95, 1, "docken", "Glatt#cfc5c7", None, kragen=True, buege=0.0, pfosten=0.1)
    Kd = [(-0.75, -0.75), (0.4, 0.75), (1.65, 3.1), (3.6, 3.1), (4.85, 0.75), (6.0, -0.75)]
    satteldach(h, G, Kd[:3], 6.6, -0.65, 6.5, D)
    satteldach(h, G, Kd[3:], 6.6, -0.65, 6.5, D)
    w = lambda x, t, y: (*h._pkt(G, x, t), 6.6 + y)
    a, b, c, d1, e1, f1 = w(1.65, -0.65, 3.1), w(3.6, -0.65, 3.1), w(m, 0.9, 4.25), w(m, 6.5, 4.25), w(1.65, 6.5, 3.1), w(3.6, 6.5, 3.1)
    h.dazu("dachstueck", [(a, b, c), (a, c, d1), (a, d1, e1), (b, f1, d1), (b, d1, c)], D)
    h.dazu("ortgang", G, Kd[1:5], 0.6, y=6.6, stoff=D, holz=HZ, seite=1.5, brett=0.3)
    h.dazu("knauf", w(m, 1.0, 0.0)[:2], 10.8, 1.5, "Schiefergrat")
    # steiles Hauptdach mit Dachterrasse und Glasaufbau
    dachkasten(h, 19, -0.2, 11.2, 0.0, 13.3, [(-0.75, 6.2), (0.35, 7.1), (3.3, 12.2)], D)
    U = [q(3.1, 3.3), q(7.9, 3.3), q(7.9, 10.0), q(3.1, 10.0), q(3.1, 3.3)]
    h.dazu("bruestung", U, 12.2, "gitter", "Gusseisen", 0.95, pfosten=0.0)
    h.dazu("turm", q(4.4, 7.5), 1.05, 14.3, seiten=8, y0=12.2, kragen=0.02, reihen=[(12.4, 1.7, 0.7)], stoff="Glatt#5a6065", stein="Glatt#5a6065", rahmen="Fensterdunkel", helmstoff="Schiefer#55595e", helm=[(1.2, 0), (1.15, 0.12), (0.02, 0.3)], spitze=0.0)
    h.dazu("kamin", q(3.6, 5.6), 11.4, 14.0, f=19, stoff="Putz#a9a59a")
    # verglaster Erker im Erdgeschoss
    h.dazu("zwerchhaus", 19, 1.75, 6.05, 0.2, 5.2, [(2.3, 0.7, 2.6, 4.75), (3.3, 0.7, 2.6, 4.75), (4.45, 1.3, 2.6, 4.75), (5.55, 0.6, 2.6, 4.75)], "walm", 0.35, 1.2, t=-1.15, stoff=HZ, stein="Glatt#d9d2d3", rahmen="Fensterweiss", dach="Dachbahn", ueber=0.35)
    h.dazu("steinfeld", quer(h, 19, 1.75, 6.05, 1.15), [(0.0, 4.3, 0.2, 1.7)], S, 0.05)
    # Dachhäuschen
    for x in (3.75,):
        h.dazu("zwerchhaus", 19, x - 0.7, x + 0.7, 6.5, 8.0, [(x, 0.85, 6.7, 7.9)], "dreieck", 1.3, 3.0, t=-0.1, stoff=P, stein=HZ, dach=D, ueber=0.45)
    h.dazu("zwerchhaus", 16, 5.6, 6.9, 6.5, 7.9, [(6.25, 0.8, 6.7, 7.8)], "dreieck", 1.2, 3.0, t=0.1, stoff=P, stein=HZ, dach=D, ueber=0.45)
    # Turm links hinten mit Pyramidenhelm
    c = q(0.35, 6.6)
    h.dazu("turm", c, 1.9, 9.3, seiten=4, nach=138, reihen=[(6.5, 1.5, 0.75)], stoff=P, stein=HZ, rahmen="Fensterweiss", helmstoff=D, helm=[(1.32, 0), (0.95, 0.28), (0.45, 1.2), (0.02, 2.1)], baender=[(8.4, 0.16, 0.05)], spitze=2.2)
    TF = (h._pkt(19, -1.55, 4.7), h._pkt(19, 2.25, 4.7))
    h.dazu("zwerchhaus", TF, 1.3, 2.5, 9.5, 10.4, [(1.9, 0.7, 9.6, 10.35)], "dreieck", 0.9, 1.5, t=0.15, stoff=P, stein=HZ, dach=D, ueber=0.3)
    # Seitengiebel nach Nordosten
    satteldach(h, 0, [(-0.6, -0.4), (3.3, 4.6), (7.2, -0.4)], 6.6, -0.5, 5.0, D)
    h.dazu("giebelwand", 0, [(0.0, 0.0), (3.3, 4.2), (6.6, 0.0)], P, [(3.3, 1.2, 0.6, 2.2)], y=6.6, stein=HZ, kante=0.08)
    h.dazu("ortgang", 0, [(0.0, 0.1), (3.3, 4.4), (6.6, 0.1)], 0.5, y=6.6, stoff=D, holz=HZ, seite=0.5)
    h.dazu("ueberstand", 0.7, 0.55, HZ, D)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 2, 3, 4, 5), ohnegiebel=(0, 2, 3, 4, 5), kranz=False, kranz_umriss=True, kranz_ohne=(0, 7, 13, 14, 17, 18, 21), kranz_dazu=[(8.6, [h.f(7)[0], h.bei(7, 4.0)])], rueckwand=P, flachstoff="Dachbahn")


@V.haus("wae16", "FGQp", "414_5656")
def wae16(h):
    """Wägnerstraße 16. Foto Wägnerstraße 16 links.jpg von Osten (Ecke Thielaustraße). ANNAHME: Nordwest- und Südwestseite schlicht, Nordostseite hinter der Fichte nach dem Muster der Straßenecke, steile Dachfläche an der Rückseite gedeckt wie das übrige Dach"""
    K_, S, D, HZ, GR, DU = "Klinker#dba048", "Stein#a59d8b", "Dach#5f5a5c", "Holzdunkel", "Stein#66735f", "Klinker#54423a"
    A = stil(K_, [(2.2, 0.8, 2.3, dict(form="korb")), (6.6, 0.75, 2.75, dict(form="rund"))], sockel=2.0, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff="Klinker#a5644c", gewaende=None)
    h.traufen({(15, 17): 10.9}, sonst=12.1)
    F, N = 18, 1
    aus = dict(art="-")
    lg = lambda bb, form="korb": dict(art="loggia", o=1, bb=bb, b=1.2, ab=0.15, bis=2.95, bogen=form, platte=0)
    X, Y = (1.35, 4.05, 7.75), (2.1, 5.6)
    h.rundum(A, {18: [e(x) for x in X], 1: [e(x) for x in Y], 16: [e(2.35, je={0: lg(3.3), 1: lg(3.3)})], 15: [e(0.8, b=0.6)], 17: [e(0.75, b=0.6)], 14: [e(1.5, b=0.7)], 20: [e(1.35, je={0: lg(1.9, "rund"), 1: dict(b=1.35, fh=2.2, form="korb")})], 19: [], 0: [],
                 13: [e(1.9), e(4.2)], 11: [e(1.4), e(3.6)], 12: [], 9: [e(1.5), e(4.2)], 8: [e(x) for x in (1.6, 4.4, 7.2, 9.7)], 3: [e(2.3)], 5: [e(2.2)], 6: [e(1.8), e(5.0)]})
    # Schichten: dunkle Ziegelbänder, grün glasierte Gesimse
    for f in (18, 1, 20, 16, 14):
        h.dazu("baenderung", f, 2.6, 10.6, 9, hoch=0.09, stoff=DU, fern=False)
    h.dazu("gesims", 11.0, 0.32, 0.22, stoff=GR)
    h.dazu("gesims", 6.2, 0.2, 0.08, stoff=DU, fern=False)
    h.dazu("gesims", 2.0, 0.22, 0.12, stoff=GR, fern=False)
    for f, xs in ((18, X), (1, Y)):
        h.dazu("steinfeld", f, [(x - 0.7, x + 0.7, y, y + 0.28) for x in xs for y in (2.72, 7.05)], GR, 0.12, fern=False)
        h.dazu("steinfeld", f, [(x - 0.62, x + 0.62, 5.75, 6.15) for x in xs], GR, 0.03, fern=False)
    # Dachhäuser über den Achsen
    for f, xs in ((18, X[:2]), (1, Y[1:])):
        for x in xs:
            h.dazu("zwerchhaus", f, x - 0.95, x + 0.95, 11.2, 14.4, [(x, 1.05, 11.9, 14.0, "rund")], "walm", 1.5, 3.2, t=-0.06, stoff=K_, stein=DU, dach=D, ueber=0.2)
    # Treppengiebel beiderseits der Ecke
    for f, x, w in ((18, 7.75, 1.95), (1, 2.0, 1.85)):
        h.dazu("giebelwand", f, stufen(x, [(w, 4.6), (w * 0.72, 5.5), (w * 0.42, 6.4), (w * 0.24, 7.3)]), K_, [(x - 0.47, 0.72, 0.9, 3.6, "rund"), (x + 0.47, 0.72, 0.9, 3.6, "rund"), (x, 0.5, 5.0, 6.1, "rund")], y=11.1, t=-0.12, stein=DU, first=(x, 5.4), tiefe=5.0, abdeckung=GR)
    # Eckerker: offene Holzlaube mit Zeltdach über der Bogenloggia
    L = h.lang(20)
    h.dazu("gesims", 11.0, 0.4, 0.3, [h.f(19)[0], h.f(19)[1], h.f(20)[1], h.f(0)[1]], GR)
    h.dazu("turm", h.bei(20, L / 2, 1.7), 1.65, 14.8, seiten=8, nach=h.azimut(*h.f(20)), y0=11.1, kragen=0.02, reihen=[(11.9, 2.3, 1.05, "rund")], wo=[h.azimut(*h.f(20))], stoff=K_, stein=DU, helm=None)
    h.dazu("laube", 20, -0.35, L + 0.35, 11.35, 0.5, 3.55, 2, "brett", HZ, None, kragen=False, pfosten=0.22, buege=0.9, fern=False)
    h.dazu("turm", h.bei(20, L / 2, 1.55), 1.95, 15.1, seiten=8, nach=h.azimut(*h.f(20)), y0=14.7, kragen=0.02, reihen=[], stoff=HZ, stein=HZ, helmstoff=D, helm=[(1.32, 0), (0.95, 0.22), (0.02, 0.85)], spitze=0.8)
    h.dazu("altan", h.zug(15, 17), 10.95, "mauer", GR, fern=False)
    h.dazu("zwerchhaus", 16, 0.7, 4.0, 11.1, 14.6, [(1.75, 0.8, 11.9, 13.6, "rund"), (2.95, 0.8, 11.9, 13.6, "rund")], "walm", 1.9, 4.0, t=1.3, stoff=K_, stein=DU, dach=D, ueber=0.2)
    # steile Dachfläche hinten, in den Kartendaten senkrecht über der Traufe
    h.dazu("giebelwand", 8, [(0.0, 0.0), (0.0, 3.0), (8.9, 3.0), (11.25, 0.0)], D, [], y=12.12, t=-0.03, stein=D, kante=0.0, ersetzt=False)
    return dict(dach=D, giebelstoff=K_, kranz=False, kranz_ohne=(19, 20, 0), rueckwand=K_, flachstoff="Dachbahn")


@V.haus("wae18", "BXbO", "416_5656")
def wae18(h):
    """Wägnerstraße 18. Foto Wägnerstraße 18 von links.jpg von Osten. ANNAHME: Südost-, Südwest- und Nordwestseite, Erdgeschoss der Mitte hinter Tor und Hecke, Ausladung der Erker"""
    P, S, D, HZ, HL = "Putz#86b39c", "Stein#a9a28d", "Dach#a65f48", "Glatt#4a2f2f", "Putz#b9c9b4"
    A = stil(P, [(0.95, 1.0, 2.0, dict(form="korb")), (4.55, 0.35, 2.45), (8.65, 0.35, 2.4)], sockel=0.8, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S, gewaende=None)
    h.traufen({}, sonst=12.7)
    aus = dict(art="-")
    tuer = {1: dict(form="korb", br=0.05, fh=2.7), 2: dict(form="korb", br=0.05, fh=2.7)}
    q = lambda x, t: h._pkt(0, x, t)
    B = h.lang(0)
    h.rundum(A, {0: [e(2.3, b=1.7, teilung="drei", je={1: aus, 2: aus})] + [e(x, je=tuer) for x in (7.8, 9.85, 11.9)], 1: [], 2: [e(2.0, je={1: aus, 2: aus}), e(4.05, b=2.1, teilung="drei", je={0: aus, 1: dict(art="-"), 2: aus}), e(6.1, je={1: aus, 2: aus})],
                 18: [e(x) for x in (2.2, 5.0, 8.0, 10.2)], 7: [e(x) for x in (2.0, 5.0, 8.0, 10.8)], 5: [e(2.3)], 9: [e(x) for x in (2.2, 5.2, 8.2)], 15: [e(1.6), e(4.0)], 3: [], 4: [], 10: [e(2.0)], 14: [], 11: [], 12: []})
    # zweigeschossiger Holzerker links mit Zwischendach
    c = q(2.45, 1.35)
    N_ = h.azimut(*h.f(0))
    h.dazu("turm", c, 2.6, 8.75, seiten=8, nach=N_, y0=4.7, kragen=0.45, reihen=[(6.05, 2.25, 1.75)], wo=[N_, N_ - 45, N_ + 45, N_ + 90, N_ - 90], stoff=HL, stein=HZ, rahmen="Fensterweiss", helmstoff=D, helm=[(1.14, 0), (1.02, 0.12), (0.96, 0.6)], baender=[(4.7, 0.3, 0.06), (5.65, 0.25, 0.05), (8.3, 0.4, 0.06)], spitze=0.0, gw=0.3)
    h.dazu("turm", c, 2.5, 12.75, seiten=8, nach=N_, y0=10.1, kragen=0.02, reihen=[(10.55, 1.8, 1.6)], wo=[N_, N_ - 45, N_ + 45, N_ + 90, N_ - 90], stoff=D, stein=HZ, rahmen="Fensterweiss", helmstoff=D, helm=[(1.2, 0), (1.0, 0.3), (0.72, 1.15), (0.3, 1.6)], baender=[(12.35, 0.3, 0.08)], spitze=0.0, gw=0.26)
    # Mittelgiebel mit großer Bogennische
    G = quer(h, 0, 5.2, 14.4, 0.75)
    W, m, r, sp = 9.2, 4.65, 3.4, 9.25

    weit = loch(m, 2 * r, 4.6, sp + r, "rund")["je"][0]
    h.front(*G, {**A, "oben": 12.8, "achsen": [e(m, je={1: weit, 2: aus})] + [e(x, je={1: aus, 2: aus}) for x in (2.3, 7.0)]})
    ring = [(m + (r + 0.2) * math.cos(math.pi * i / 16), sp - 12.75 + (r + 0.2) * math.sin(math.pi * i / 16)) for i in range(17)]
    h.dazu("giebelwand", G, [(0.0, 0.0), (m, 3.75), (W, 0.0)], P, [], y=12.75, stein=S, kante=0.0, ersetzt=False, holz=S, fach=[(*a, *b, 0.42) for a, b in zip(ring, ring[1:])])

    satteldach(h, G, [(-0.5, 8.15), (m, 12.55), (W + 0.4, 8.15)], 4.2, -0.35, 6.0, D)
    h.dazu("ortgang", G, [(0.0, 8.5), (m, 12.4), (W, 8.5)], 0.4, y=4.2, stoff=D, holz=S, brett=0.3, seite=0.3)
    for y in (4.45, 8.55):
        h.dazu("platte", G, m, 6.4, y, "gitter", 1.1, S, fern=False)
    # Turm rechts: Steinerker, Holzgeschoss, geschweifter Helm mit Spitze
    T = quer(h, 0, 14.5, 22.4, 1.35)
    L = 7.9
    tafel(h, T, 0.0, L, 9.5, 12.7, HZ, [(0.55 + 0.97 * i, 0.74, 0.7, 2.75) for i in range(8)], stein=HZ, rahmen="Fensterweiss", t=0.0)
    h.dazu("steinfeld", T, [(0.0, L, 9.5, 9.75), (0.0, L, 12.4, 12.7)], HZ, 0.1, fern=False)
    h.dazu("steinfeld", T, [(0.05 + 0.97 * i + 0.1, 0.05 + 0.97 * i + 0.85, 9.8, 10.1) for i in range(8)], HL, 0.03, fern=False)
    h.dazu("zwerchhaus", 2, 1.3, 6.8, 3.6, 9.5, [(2.9, 1.0, 5.0, 7.6, "korb"), (4.05, 1.0, 5.0, 7.6, "korb"), (5.2, 1.0, 5.0, 7.6, "korb")], "walm", 0.1, 0.7, t=-0.62, stoff=P, stein=S, rahmen="Fensterweiss", ueber=0.02)
    h.dazu("steinfeld", quer(h, 2, 1.3, 6.8, 0.62), [(0.8, 4.7, 4.6, 4.95), (0.8, 4.7, 7.7, 8.0)], S, 0.14, fern=False)
    dachkasten(h, 0, 14.4, 22.5, -1.35, 6.6, [(-0.6, 12.45), (0.35, 13.2), (1.3, 15.4), (2.5, 17.6), (4.0, 19.2)], D)
    h.dazu("knauf", q(18.45, 2.6), 19.0, 3.0, "Schiefergrat")
    # Mansarddach mit flachem Deck
    dachkasten(h, 0, -1.35, 22.5, 0.0, 17.6, [(-0.55, 12.4), (0.4, 13.3), (2.6, 16.6)], D)
    h.dazu("ueberstand", 0.5, 0.5, HZ, D)
    for x in (4.0, 8.4):
        h.dazu("zwerchhaus", 18, x - 0.9, x + 0.9, 12.9, 14.8, [(x, 1.1, 13.3, 14.6)], "walm", 0.8, 3.0, t=0.4, stoff=D, dach=D, ueber=0.25)
        h.dazu("zwerchhaus", 7, x - 0.9, x + 0.9, 12.9, 14.8, [(x, 1.1, 13.3, 14.6)], "walm", 0.8, 3.0, t=0.4, stoff=D, dach=D, ueber=0.25, fern=False)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), ohnegiebel=tuple(range(len(h.teile))), kranz=False, kranz_umriss=True, kranz_ohne=(0, 1, 2, 11, 12, 13, 3, 4), rueckwand=P)


@V.haus("wae19", "G6Vh", "416_5656")
def wae19(h):
    """Wägnerstraße 19. Foto Wägnerstraße 19 09-2012.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite, rechtes Drittel der Straßenseite hinter dem Baum"""
    P, S, D, HZ = "Putz#ebd094", "Stein#b5ab93", "Dach#66696a", "Glatt#86483a"
    A = stil(P, [(1.9, 0.75, 1.95, dict(dach="gerade")), (5.95, 0.6, 2.05, dict(dach="gerade"))], sockel=1.6, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=S)
    h.traufen({2: 11.05})
    fr = {0: dict(br=0.05, fh=2.6, dach=None), 1: dict(br=0.05, fh=2.6)}
    h.rundum(A, {6: [d(2.0, je={0: dict(dach="dreieck")})], 7: [], 8: [e(1.0, je=fr), e(2.6, je=fr), e(4.2, je=fr), e(8.4, b=1.2), e(10.9, b=1.2)], 9: [e(x) for x in (2.2, 5.0, 7.8, 10.3)], 5: [e(2.2), e(4.9)], 3: [e(2.0), e(4.6)], 4: []})
    h.dazu("ortgang", 6, [(0.0, 0.25), (2.4, 1.5), (h.lang(6), 0.0)], 0.75, y=9.85, stoff=D, holz="Glatt#6d4a3c", seite=0.5, brett=0.24)
    # Holzveranda mit Altan
    h.dazu("laube", 8, 0.1, 5.75, 1.9, 2.05, 3.75, 4, "docken", HZ, None, kragen=False, unterbau=S, pfosten=0.18, buege=0.75)
    V_ = [h.bei(8, 0.1, 0.0), h.bei(8, 0.1, -2.05), h.bei(8, 5.75, -2.05), h.bei(8, 5.75, 0.0)]
    h.dazu("altan", V_, 5.95, "docken", HZ, boden=HZ)
    h.dazu("steinfeld", quer(h, 8, 0.1, 5.75, 2.05), [(0.0, 5.65, 5.3, 5.6)], HZ, 0.06)
    h.dazu("ueberstand", 0.65, 0.3, "Glatt#cfc3a2", D, None)
    h.dazu("kamin", h.bei(8, 3.6, 4.5), 11.0, 13.9, f=8)
    h.dazu("kamin", h.bei(8, 7.2, 4.5), 11.0, 14.1, f=8)
    return dict(dach=D, giebelstoff=P, kranz=False, rueckwand=P)


@V.haus("wae21", "ISOm", "416_5656")
def wae21(h):
    """Wägnerstraße 21. Foto Wägnerstraße 21.jpg von Westen (Ecke Eichstraße). ANNAHME: Nordost- und Südostseite, Südwestseite nach der Ansicht an der Eichstraße"""
    P, S, D, HZ = "Putz#dcdcd8", "Stein#b9a77f", "Dach#7e4238", "Glatt#2f2623"
    A = stil(P, [(1.9, 0.75, 2.2, dict(form="korb")), (6.6, 0.7, 2.15)], sockel=1.75, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff="Putz#d3d3cf", baender=[(1.75, 0.26, 0.09)])
    F = (h.f(1)[0], h.f(3)[1])
    aus = dict(art="-")
    lg = {0: aus, 1: dict(b=0.75, br=0.2, fh=2.9, form="rund")}
    h.rundum(A, {1: "weg", 2: "weg", 3: "weg", 4: [e(0.7, je=lg)], 5: [e(1.2, je={0: dict(b=1.6), 1: dict(art="loggia", o=1, b=1.2, bb=1.85, ab=0.1, bis=3.3, bogen="rund", platte=0)})], 6: [e(0.7, je=lg)],
                 7: [e(1.1), e(3.0)], 9: [e(1.5), e(3.6)], 8: [], 17: [e(x) for x in (2.0, 4.6, 7.0)], 0: [e(1.8)], 18: [], 12: [], 13: [e(1.6)], 14: [], 11: [e(1.0)], 10: [e(1.6), e(4.2)]})
    h.front(*F, {**A, "oben": 10.67, "achsen": [e(2.45), e(4.75), e(9.6)]})
    E_ = h.zug(4, 6)
    h.dazu("gesims", 6.35, 0.35, 0.28, E_, S)
    h.dazu("bruestung", [(p[0], p[1]) for p in (h.bei(4, -0.05, -0.2), h.bei(4, h.lang(4) + 0.08, -0.2), h.bei(5, h.lang(5) + 0.08, -0.2), h.bei(6, h.lang(6) + 0.05, -0.2))], 6.65, "steindocken", S, 0.95)
    # dunkle Traufe mit gemaltem Fries und Konsolen
    h.dazu("ueberstand", 1.15, 0.28, HZ, D, 0.75, fries=HZ)
    L = h.lang(F)
    h.dazu("steinfeld", F, [(0.3 + 1.05 * i, 0.9 + 1.05 * i, 9.75, 10.35) for i in range(int((L - 0.6) / 1.05))], "Glatt#7d6236", 0.05, fern=False)
    h.dazu("steinfeld", F, [(0.0, L, 9.6, 10.5)], "Glatt#54402f", 0.03)
    for x in (4.0, 9.6):
        h.dazu("zwerchhaus", F, x - 1.05, x + 1.05, 11.0, 13.2, [(x - 0.45, 0.75, 11.6, 13.0), (x + 0.45, 0.75, 11.6, 13.0)], "walm", 1.0, 3.6, t=0.7, stoff=D, stein=HZ, rahmen="Fensterdunkel", dach=D, ueber=0.45)
        h.dazu("knauf", h.bei(F, x, 1.8), 14.1, 0.9)
    h.dazu("zwerchhaus", 9, 1.9, 4.0, 11.0, 13.2, [(2.5, 0.75, 11.6, 13.0), (3.4, 0.75, 11.6, 13.0)], "walm", 1.0, 3.0, t=0.7, stoff=D, stein=HZ, rahmen="Fensterdunkel", dach=D, ueber=0.45)
    dachkasten(h, 3, -8.45, 6.3, -0.3, 13.6, [(0.0, 10.65), (6.4, 15.4)], D)
    h.dazu("knauf", h._pkt(3, -1.0, 6.6), 15.3, 1.8)
    # Holzveranda links mit Altan
    h.dazu("laube", 0, 0.3, 3.6, 1.9, 1.9, 3.6, 3, "docken", HZ, None, kragen=False, unterbau=S, buege=0.7)
    h.dazu("altan", [h.bei(0, 0.3, 0.0), h.bei(0, 0.3, -1.9), h.bei(0, 3.6, -1.9), h.bei(0, 3.6, 0.0)], 5.7, "docken", HZ, boden=HZ)
    h.dazu("kamin", h._pkt(3, -2.6, 6.2), 14.0, 16.6, f=3)
    return dict(dach=D, giebelstoff=P, ohnedach=(0,), kranz=False, kranz_umriss=True, rueckwand=P)


@V.haus("wae27", "GMi5", "416_5656")
def wae27(h):
    """Wägnerstraße 27. Foto Wägnerstraße 27 09-2012.jpg von Süden. ANNAHME: Nordwest- und Nordostseite, Gartenseite des Seitengiebels. Der Schriftzug im Giebel ist weggelassen"""
    P, S, D, HZ = "Putz#e3e1da", "Stein#b1a78e", "Schiefer#747b84", "Glatt#3f3738"
    A = stil(P, [(1.2, 0.75, 2.0, dict(dach="gerade")), (4.95, 0.75, 2.0, dict(dach="gerade"))], sockel=1.0, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff=S, baender=[(4.55, 0.26, 0.09), (1.0, 0.16, 0.06)])
    h.traufen({(14, 16): 8.2, (6, 8): 7.1, (0, 1): 7.7}, sonst=8.4)
    B = h.lang(12)
    q = lambda x, t: h._pkt(12, x, t)
    h.rundum(A, {12: [e(2.6), e(6.0)], 13: [e(1.75)], 14: [], 15: [e(1.5), e(3.8)], 16: [], 17: [e(1.8)], 7: [e(1.45)], 6: [], 8: [], 11: [e(1.9)], 0: [e(2.4)], 3: [e(1.9)]})
    h.dazu("eckquader", stoff="Putz#d2d0c8")
    m = B / 2
    K = [(0.0, 0.0), (m, 4.5), (B, 0.0)]
    r = 3.0
    bo = [(m - r * math.cos(math.pi * i / 10), 0.1 + 2.75 * math.sin(math.pi * i / 10)) for i in range(11)]
    h.dazu("giebelwand", 12, K, P, [(m, 1.15, 0.35, 2.55)], y=8.4, stein=HZ, rahmen="Fensterdunkel", kante=0.1, holz=HZ, balkenbreit=0.24, fach=[(*a, *b) for a, b in zip(bo, bo[1:])] + [(0.0, 0.1, B, 0.1), (m - 1.6, 2.75, m + 1.6, 2.75)])
    h.dazu("giebelwand", quer(h, 12, m - 1.75, m + 1.75, 0.75), [(0.0, 0.0), (1.75, 1.75), (3.5, 0.0)], HZ, [], y=11.25, stein=HZ, kante=0.12, ersetzt=False)
    h.dazu("ortgang", 12, K, 1.0, y=8.4, stoff=D, holz=HZ, sprengwerk=False, seite=0.9, brett=0.36)
    h.dazu("laube", 12, m - 1.1, m + 1.1, 8.65, 1.0, 3.1, 1, "docken", HZ, None, kragen=True, buege=0.5, pfosten=0.15)
    satteldach(h, 12, [(-0.75, -0.65), (m, 4.6), (B + 0.75, -0.65)], 8.4, 0.0, 12.4, D)
    h.dazu("giebelwand", (h._pkt(12, B, 12.3), h._pkt(12, 0.0, 12.3)), K, P, [(m, 1.0, 1.2, 2.6)], y=8.4, stein=S, kante=0.06, ersetzt=False)
    W = h.lang(15)
    G = [(0.0, 0.0), (W / 2, 3.1), (W, 0.0)]
    h.dazu("giebelwand", 15, G, P, [(W / 2, 1.0, 0.4, 1.9)], y=8.2, stein=HZ, kante=0.08, holz=HZ, fach=[(0.0, 0.1, W, 0.1), (0.9, 1.0, W - 0.9, 1.0), (1.5, 0.1, 1.5, 1.7), (W - 1.5, 0.1, W - 1.5, 1.7)])
    h.dazu("ortgang", 15, G, 0.8, y=8.2, stoff=D, holz=HZ, sprengwerk=0.7, seite=0.7, brett=0.32)
    satteldach(h, 15, [(-0.6, -0.6), (W / 2, 3.2), (W + 0.6, -0.6)], 8.2, 0.0, 6.4, D)
    dachkasten(h, 12, -2.0, 0.6, 4.8, 7.7, [(-0.35, 6.95), (1.2, 8.1)], D)
    dachkasten(h, 12, 2.0, 6.95, 11.8, 13.9, [(-0.3, 7.55), (1.0, 8.3)], D)
    h.dazu("ueberstand", 0.6, 0.85, HZ, D)
    h.dazu("kamin", q(m + 1.6, 6.2), 10.6, 14.4, f=12)
    return dict(dach=D, giebelstoff=P, ohnedach=tuple(range(len(h.teile))), ohnegiebel=tuple(range(len(h.teile))), kranz=False, kranz_umriss=True, kranz_ohne=(12, 15, 9, 10, 14, 16), rueckwand=P)


@V.haus("wae6", "H6Cc", "414_5656")
def wae6(h):
    """Wägnerstraße 6, Villa Fabrisius. Foto Wägnerstraße 6 Dresden.JPG von Osten, Mitte hinter der Birke. ANNAHME: Südwest- und Nordwestseite, Form der beiden Schweifgiebel zwischen den sichtbaren Spitzen und Schultern"""
    P, S, D, HZ = "Putz#b3bfae", "Stein#aeaa99", "Dach#6e4a40", "Glatt#6d3630"
    A = stil(P, [(0.75, 0.75, 2.3, dict(form="korb")), (4.6, 0.7, 2.2), (8.6, 0.75, 1.95, dict(form="rund"))], sockel=0.6, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=S, gewaende=None, baender=[(4.05, 0.2, 0.08)])
    h.traufen({15: 8.9, (0, 1): 8.9, (9, 11): 8.6}, sonst=11.86)
    aus = dict(art="-")
    h.rundum(A, {13: [e(x) for x in (1.8, 5.0, 8.2, 11.4, 14.4)], 14: [], 15: [], 0: [e(2.2, b=3.0, teilung="drei", je={0: dict(br=0.5, fh=2.75, form="rund"), 1: aus, 2: aus})], 1: [],
                 2: [e(1.6), e(4.6)], 3: [], 4: [], 5: [], 6: [e(1.7)], 7: [e(x) for x in (2.2, 5.6, 9.0, 12.4, 15.0)], 8: [e(1.7), e(4.3)], 10: [d(2.5)], 9: [], 11: [], 12: []})
    # Vorbau: Holzloggia über dem großen Bogenfenster, darüber Altan
    T = (h._pkt(0, 0.05, -0.28), h._pkt(0, 4.4, -0.28))
    tafel(h, T, 0.0, 4.35, 4.3, 7.9, HZ, [(0.8, 1.15, 1.35, 3.25, "korb"), (2.18, 1.15, 1.35, 3.25, "korb"), (3.55, 1.15, 1.35, 3.25, "korb")], stein=HZ, rahmen="Fensterweiss", holz="Putz#c3c8ba", balkenbreit=0.12,
          fach=[(0.1 + 1.38 * i, 0.15, 1.45 + 1.38 * i, 1.1) for i in range(3)] + [(0.1 + 1.38 * i, 1.1, 1.45 + 1.38 * i, 0.15) for i in range(3)])
    h.dazu("gesims", 8.0, 0.35, 0.35, [h.f(15)[0], h.f(15)[1], h.f(0)[1], h.f(1)[1]], S)
    h.dazu("altan", [h.f(15)[0], h.f(15)[1], h.f(0)[1], h.f(1)[1]], 8.95, "steindocken", S)
    # schmaler zweigeschossiger Erker mit Haube
    c = h._pkt(2, 6.95, 0.35)
    N_ = h.azimut(*h.f(2))
    h.dazu("turm", c, 0.95, 8.0, seiten=8, nach=N_, reihen=[(1.0, 2.2, 0.55), (5.3, 2.1, 0.55)], wo=[N_, N_ - 45, N_ + 45], stoff=P, stein=S, rahmen="Fensterweiss", helmstoff=D, helm=[(1.25, 0), (0.9, 0.35), (0.45, 1.0), (0.02, 1.4)], baender=[(4.05, 0.25, 0.1), (4.9, 0.2, 0.08)], spitze=0.0)
    # zwei große Schweifgiebel nach Südosten, ein kleiner über dem Erker
    for x in (5.0, 11.4):
        h.dazu("giebelwand", 13, schweif(x, [(2.9, 0.0), (2.9, 0.8), (2.35, 1.7, 0.3), (1.35, 3.0, -0.25), (1.25, 3.9), (0.7, 4.6, -0.2), (0.6, 5.2), (0.0, 5.9, 0.3)], 6), P, [(x, 1.9, 0.1, 2.5, "rund")], y=11.86, t=-0.1, stein=S, kante=0.16, first=(x, 3.9), tiefe=6.0, kappe=((x, 5.9, "zapfen"),))
    h.dazu("giebelwand", 2, schweif(5.0, [(1.15, 0.0), (1.15, 0.5), (0.7, 1.4, -0.2), (0.6, 2.0), (0.0, 2.6, 0.3)], 6), P, [(5.0, 0.6, 0.5, 1.6, "rund")], y=11.86, t=-0.08, stein=S, kante=0.12, first=(5.0, 1.9), tiefe=3.0, kappe=((5.0, 2.6, "zapfen"),))
    h.dazu("zwerchhaus", 13, 1.2, 2.6, 12.0, 13.6, [(1.9, 0.9, 12.4, 13.5)], "segment", 0.55, 2.6, t=0.3, stoff="Fensterweiss", stein=HZ, dach="Schiefer#7d8a86", ueber=0.12)
    dachkasten(h, 13, 0.0, 16.4, 0.0, 13.4, [(-0.4, 11.75), (0.5, 12.9), (5.6, 17.6)], D)
    dachkasten(h, 13, 12.3, 16.4, 9.0, 15.6, [(-0.4, 11.75), (0.5, 12.9), (2.0, 14.4)], D)
    return dict(dach=D, giebelstoff=P, ohnedach=(0, 1), ohnegiebel=(0, 1), kranz_umriss=True, kranz_ohne=(0, 1, 3, 4, 5, 14, 15), rueckwand=P, flachstoff="Dachbahn")


# ---------------------------------------------------------------------- Nachträge: Ufer, Friedensplatz, Eichstraße, Forsthausstraße
AUS = dict(art="-")


def offen(x, b, *hoehen):
    """Achse mit offenen Loggien statt Fenstern: je Geschoss (Unterkante, Oberkante) oder None"""
    return e(x, je={i: dict(art="loch", o=oeffnung(x, b, w[0], w[1], w[2] if len(w) > 2 else "gerade"), bau=lambda *_: None) if w else AUS for i, w in enumerate(hoehen)})


@V.haus("goe37", "BYWA", "414_5656")
def goe37(h):
    """Goetheallee 37. Foto Goetheallee 37 Dresden.JPG von Süden. ANNAHME: Nord- und Ostseite, Fenster der Westseite"""
    P, D = "Putz#d6d8d7", "Dach#5d5048"
    A = stil(P, [(1.2, 0.4, 3.3), (6.2, 0.8, 1.9)], sockel=0.55, stein="Putz#cfd1d0", rahmen="Fensterweiss", b=1.4, sockelstoff="Putz#b7aba2", baender=[(9.75, 0.35, 0.1)])
    h.traufen({(0, 3): 2.6}, sonst=10.4)
    h.rundum(A, {6: [e(x) for x in (2.1, 5.4, 8.7, 12.0, 15.2)], 5: [e(10.6, je={0: dict(b=0.9, fh=1.4, br=1.6)}), e(13.2, je={0: dict(b=0.9)}), e(16.0, b=1.1), e(18.8, b=1.1, je={0: AUS}), e(3.0)], 7: None, 0: [], 1: [], 2: [], 3: [], 4: [e(2.9)]})
    N = (h.bei(7, 22.54), h.f(4)[0])
    stufe(h, A, 7, (0.0, 22.54, 10.4, [e(x) for x in (2.6, 6.8, 11.2, 15.6, 20.0)]), (22.54, 23.5, 2.6, []))
    h.front(*N, {**A, "oben": 10.45, "achsen": [e(2.4, je={0: AUS}), e(5.9, je={0: AUS}), e(9.4, je={0: AUS})]})
    for f, X in ((6, (0.55, 3.75, 7.05, 10.35, 13.6, 16.85)), (7, (0.55, 4.7, 9.0, 13.4, 17.8))):
        h.dazu("steinfeld", f, [(x - 0.4, x + 0.4, 0.55, 9.7) for x in X], P, 0.07)
    h.dazu("turm", h.bei(5, 7.6, 0.35), 1.75, 10.1, seiten=16, nach=284, reihen=[(2.0, 0.8, 0.5), (5.4, 0.9, 0.5), (8.4, 0.9, 0.55)], wo=(284, 239), stoff=P, stein=P, rahmen="Fensterweiss", helmstoff=D, helm=[(1.22, 0), (0.6, 1.3), (0.02, 2.2)], spitze=0.0)
    # Vordach über der Einfahrt
    h.dazu("altan", [h.bei(5, 17.6, 0.0), h.bei(5, 17.6, -4.2), h.bei(5, 20.6, -4.2), h.bei(5, 20.6, 0.0)], 3.75, None, P, pfosten=(0.0, P, 0.35))
    h.dazu("kamin", h.bei(7, 7.0, 5.0), 13.0, 15.4, 0.5, 0.4, "Blech", 7)
    return dict(dach=D, giebelstoff=P, rueckwand=P, flachstoff="Dachbahn", kranz_ohne=(4, 5, 6, 7, N), kranz_dazu=[(10.4, [N[0], N[1], h.f(4)[1], h.f(5)[1], h.f(6)[1], N[0]])])


@V.haus("goe3", "GBIn", "414_5656")
def goe3(h):
    """Goetheallee 3. Fotos Goetheallee 3, Dresden (1771).jpg von Südwesten und (1763).jpg von Nordwesten. ANNAHME: Ostseite, Erdgeschoss hinter den Sträuchern"""
    P, D, W = "Putz#dccb98", "Dach#84452f", "Glatt#dcdcd6"
    A = stil(P, [(1.1, 0.5, 2.0), (4.5, 0.5, 2.0)], sockel=0.6, stein="Putz#cfc3a0", rahmen="Fensterweiss", b=1.05, sockelstoff="Putz#c9bfa4", gewaende=None)
    T = {**A, "reihen": A["reihen"] + [{**A["reihen"][1], "y": 7.8, "br": 0.5, "fh": 1.7}]}
    h.traufen({9: 10.6}, sonst=9.1)
    h.rundum(A, {(12, 15): "weg", 7: [e(1.5), e(3.4)], 9: dict(T, achsen=[e(1.7), e(4.7)]), 11: [e(1.5, b=1.2)], 8: [], 10: [], 6: [], 5: [], 3: [], 2: [], 1: [], 16: [e(3.6, b=1.6), e(7.2, b=1.6)], 20: [e(1.9, b=1.6), e(5.1, b=1.6)], 17: [], 18: [], 19: [], 21: [], 22: [], 24: [], 26: [],
                 4: [e(1.8), e(5.1)], 0: [e(1.8), e(5.1)], 23: [e(1.6), e(4.0)], 25: [e(2.3)], 27: [e(1.6), e(4.0)], 28: [], 29: []})
    # Hauptdach, davor Giebel und Dachhäuser
    dachkasten(h, 14, -15.2, 2.1, 0.5, 21.3, [(-0.45, 9.1), (1.3, 11.5), (8.6, 16.1)], D)
    K = [(0.0, 0.0), (1.35, 2.7), (5.05, 2.7), (6.38, 0.0)]
    h.dazu("giebelwand", 9, K, P, [(2.25, 1.35, 0.55, 2.2), (4.1, 1.35, 0.55, 2.2)], y=10.6, stein=P, rahmen="Fensterweiss", kante=0.05)
    satteldach(h, 9, [(-0.45, -0.7), (1.3, 2.8), (2.2, 3.75), (4.2, 3.75), (5.1, 2.8), (6.8, -0.7)], 10.6, 0.9, 8.5, D)
    h.dazu("ortgang", 9, [(-0.1, -0.2), (1.35, 2.8), (3.2, 3.3), (5.05, 2.8), (6.48, -0.2)], 0.45, y=10.6, stoff=D, holz="Holzbraun", brett=0.24, seite=0.2)
    for f, x0, x1, X in ((16, 1.9, 9.2, (3.6, 5.6, 7.6)), (20, 0.2, 6.8, (1.6, 3.5, 5.4)), (4, 0.2, 6.8, (1.8, 5.1)), (0, 0.2, 6.8, (1.8, 5.1))):
        h.dazu("zwerchhaus", f, x0, x1, 9.0, 11.7, [(x, 1.2, 9.5 if f > 9 else 9.9, 11.4) for x in X], "walm", 2.7, 10.0, t=0.05, stoff=P, stein=P, rahmen="Fensterweiss", dach=D, ueber=0.4)
    for f, x in ((11, 1.5), (7, 1.5), (7, 3.5), (25, 2.3), (23, 2.8), (27, 2.8)):
        h.dazu("zwerchhaus", f, x - 0.65, x + 0.65, 9.6, 11.0, [(x, 0.8, 9.8, 10.85)], "dreieck", 0.5, 2.0, t=0.5, stoff=D, stein="Fensterweiss", rahmen="Fensterweiss", dach=D, ueber=0.25, fern=False)
    for f, a, b in ((16, 2.2, 9.1), (20, 0.3, 6.7)):
        h.dazu("podest", f, a, b, 1.6, 1.0, P, "Putz#c9bfa4")
        for y, hoch in ((4.4, 3.3), (7.7, 2.9)):
            h.dazu("laube", f, a, b, y, 1.6, hoch, 2, "brett", W, None if y < 7 else ("flach", W, 0.15), kragen=False, pfosten=0.22, buege=0.0, fern=False)
        h.dazu("steinfeld", f, [(a, a + 0.22, 1.0, 4.3), (b - 0.22, b, 1.0, 4.3)], W, 1.6, fern=False)
    # achteckiger Eckturm mit spitzem Ziegelhelm
    h.dazu("turm", h.bei(14, 1.07, 2.45), 2.6, 12.0, seiten=8, nach=290, reihen=[(1.6, 2.1, 1.3), (5.0, 2.1, 1.3), (8.6, 1.8, 1.3)], wo=(290, 245, 200, 335), stoff=P, stein=P, rahmen="Fensterweiss", helmstoff=D, helm=[(1.13, 0), (0.96, 0.45), (0.02, 5.6)], spitze=0.6, baender=[(11.55, 0.4, 0.14)])
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=tuple(range(len(h.teile))), ohnegiebel=tuple(range(len(h.teile))), kranz=False, kranz_umriss=True, teiltraufe={i: 9.1 for i in (0, 1, 2, 3, 5)}, flachstoff="Dachbahn")


@V.haus("kku96", "FIOU", "414_5656")
def kku96(h):
    """Käthe-Kollwitz-Ufer 96. Fotos Käthe-Kollwitz-Ufer 96, Dresden (1493).jpg von Nordosten und (1477).jpg von Norden. ANNAHME: Südwest- und Südostseite"""
    P, S, D, LA, RB = "Putz#dba24c", "Putz#e6cb92", "Dach#a4594c", "Glatt#74a5a0", "Glatt#7ba19c"
    A = stil(P, [(1.9, 0.9, 2.2), (6.1, 0.75, 2.1)], sockel=0.3, stein=S, rahmen=RB, b=1.55, sockelstoff=P)
    h.traufen({(22, 24): 5.7, (0, 3): 5.7, 25: 5.7, 21: 5.5, 20: 5.5, 5: 5.5, 4: 5.5, 6: 5.5, (14, 16): 11.0}, sonst=9.9)
    F = (h.f(19)[0], h.f(7)[1])
    L = h.lang(F)
    tuer_ = dict(b=1.0, br=0.1, fh=2.6, form="rund")
    h.rundum(A, {19: "weg", 7: "weg", 20: [], 22: [], 23: [], 24: [], 2: [], 3: [], 4: [], 6: [], 21: [e(1.55, b=1.8, teilung="drei")], 5: [e(1.55, b=1.8, teilung="drei")], 25: [e(1.25, b=0.8, form="rund", br=0.7, fh=2.4)], 1: [e(0.75, b=0.8, form="rund", br=0.7, fh=2.4)], 0: [e(1.16, b=1.75, form="rund", br=0.05, fh=3.2, teilung="drei")],
                 8: [e(1.8), e(4.15, b=1.7, teilung="drei", je={0: AUS, 1: dict(br=0.15, fh=2.7)}), e(6.6)], 9: [], 10: [], 11: [], 12: [], 13: [e(2.4)], 14: [], 16: [], 15: [e(1.6, b=1.5), e(4.0, b=1.5)], 17: [e(2.8)], 18: [e(2.2), e(5.2), e(8.4), e(11.2)]})
    h.front(*F, {**A, "oben": 9.95, "achsen": [e(2.3, je={0: AUS}), e(L / 2 - 1.65, je={0: AUS, 1: tuer_}), e(L / 2, je={0: AUS, 1: tuer_}), e(L / 2 + 1.65, je={0: AUS, 1: tuer_}), e(L - 2.4, je={0: AUS})]})
    klapp(h, F, [2.3, L - 2.4], 6.8, 9.05, LA, 1.2, 0.65)
    klapp(h, 8, [1.8, 6.6], 6.8, 9.05, LA, 1.2, 0.65)
    klapp(h, 8, [1.8, 6.6], 2.75, 5.1, LA, 1.2, 0.65)
    B = [h.f(24)[0], h.f(25)[0], h.f(0)[0], h.f(1)[0], h.f(2)[0], h.f(2)[1]]
    h.dazu("altan", B, 5.75, None, "Blech", boden="Blech")
    h.dazu("bruestung", [h.bei(F, L / 2 - 2.75, 0.0), h.bei(F, L / 2 - 2.6, -1.0), h.bei(F, L / 2, -1.55), h.bei(F, L / 2 + 2.6, -1.0), h.bei(F, L / 2 + 2.75, 0.0)], 5.85, "gitter")
    h.dazu("platte", 0, 1.16, 2.2, 1.95, "gitter", 0.7, S)
    for f in (21, 5):
        h.dazu("pult", f, 0.0, h.lang(f), 0.6, 5.5, 5.95, 0.15, "Blech")
    dachkasten(h, F, 0.0, L, 0.0, 13.3, [(-0.55, 9.95), (1.2, 13.4), (5.0, 14.6)], D, "Blech")
    h.dazu("zwerchhaus", F, L / 2 - 3.8, L / 2 + 3.8, 10.9, 12.55, [(L / 2 + 1.2 * i, 1.05, 11.2, 12.35) for i in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)], "pult", 0.3, 2.2, t=0.1, stoff="Blech", stein="Blech", rahmen="Fensterdunkel", dach="Blech", ueber=0.2)
    h.dazu("zwerchhaus", 8, 1.6, 6.8, 10.9, 12.55, [(4.2 + 1.2 * i, 1.05, 11.2, 12.35) for i in (-1.5, -0.5, 0.5, 1.5)], "pult", 0.3, 2.2, t=0.1, stoff="Blech", stein="Blech", rahmen="Fensterdunkel", dach="Blech", ueber=0.2)
    h.dazu("kamin", h.bei(F, L / 2 + 2.0, 7.0), 14.2, 15.6, f=F)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 2), ohnegiebel=(0, 2), kranz=False, kranz_umriss=True, kranz_ohne=(0, 1, 2, 3, 4, 5, 6, 7, 19, 20, 21, 22, 23, 24, 25), kranz_dazu=[(9.9, list(F))], flachstoff="Blech")


@V.haus("vog6", "IHLS", "414_5656")
def vog6(h):
    """Vogesenweg 6. Foto Vogesenweg 6 Dresden.JPG von Nordwesten. Loggia und Erker neben dem Turm fehlen im Kartenumriss und sind ergänzt. ANNAHME: Tiefe der beiden Vorbauten, Nordost-, Südwest- und Südostseite"""
    P, S, D = "Putz#b9bbb6", "Stein#aeb0a8", "Dach#5f6872"
    A = stil(P, [(1.6, 0.75, 1.95), (5.1, 0.75, 1.8)], sockel=1.45, stein=S, rahmen="Fensterweiss", b=1.0, sockelstoff=P, baender=[(1.45, 0.2, 0.08)])
    h.traufen({(4, 6): 9.7, 0: 4.2, 1: 4.2, 17: 4.2, (10, 14): 4.0}, sonst=8.6)
    h.rundum(A, {5: [e(1.67, je={0: dict(dach="segment", b=1.1), 1: dict(dach="dreieck")})], 4: [], 6: [], 3: [e(1.5, b=1.2, je={1: dict(x=1.2, dach="gerade", b=0.9)}), e(3.0, je={0: AUS, 1: dict(dach="gerade", b=0.9)})], 7: [], 8: [e(1.7), e(4.4), e(7.2), e(9.9)], 2: [e(1.7), e(3.9)], 0: [e(2.0)], 1: [], 15: [], 16: [e(1.5)], 9: [], 10: [], 11: [e(2.5)], 12: [], 13: [e(2.2)], 14: [], 17: []})
    # Loggia links mit Balkon darüber
    h.dazu("podest", 3, 0.3, 3.95, 3.5, 2.4, P, S)
    h.dazu("altan", [h.bei(3, 0.3, 0.0), h.bei(3, 0.3, -3.5), h.bei(3, 3.95, -3.5), h.bei(3, 3.95, 0.0)], 4.95, "kreuz", "Glatt#c9ccca", pfosten=(2.4, P, 0.42))
    # zweigeschossiger Erker rechts
    E_ = [h.bei(7, 0.0, 0.0), h.bei(7, 0.0, -3.6), h.bei(7, 3.3, -3.6), h.bei(7, 3.3, 0.0)]
    h.front(E_[0], E_[1], {**A, "oben": 8.6, "achsen": []})
    h.front(E_[1], E_[2], {**A, "oben": 8.6, "achsen": [e(1.6, b=1.5, teilung="drei", je={0: dict(b=0.95, drilling=True, fh=2.2)})]})
    h.front(E_[2], E_[3], {**A, "oben": 8.6, "achsen": [e(0.9, b=0.75), e(2.5, b=0.75)]})
    h.dazu("altan", E_, 8.65, None, S, boden="Blech")
    h.dazu("gesims", 5.05, 0.25, 0.1, E_, S)
    dachkasten(h, 5, 0.0, 3.34, 0.0, 4.3, [(-0.45, 9.75), (0.1, 10.7), (1.67, 13.7)], D)
    h.dazu("zwerchhaus", 5, 1.05, 2.3, 9.9, 11.4, [(1.67, 0.6, 10.3, 11.25, "rund")], "dreieck", 0.5, 1.6, t=0.35, stoff=S, stein=S, dach=D, ueber=0.15)
    h.dazu("knauf", h.bei(5, 1.67, 0.4), 11.9, 0.5, S, fern=False)
    h.dazu("knauf", h.bei(5, 1.67, 2.1), 13.6, 0.9)
    dachkasten(h, 2, -7.2, 5.25, 0.0, 12.3, [(-0.5, 8.65), (6.1, 12.7)], D)
    dachkasten(h, 11, 0.0, h.lang(11), 0.0, 2.1, [(-0.2, 4.0), (1.0, 4.7)], D)
    dachkasten(h, 13, 0.0, h.lang(13), 0.0, 1.5, [(-0.2, 4.0), (0.7, 4.5)], D)
    tafel(h, strecke(h, 10, 0.0, 0.0, 0.7, 0.0), 0.0, 0.7, 3.9, 8.65, P)      # Außenwand über dem niedrigen Anbau
    h.dazu("kamin", h.bei(8, 4.0, 4.0), 11.0, 13.2, f=8)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(1, 2, 3), ohnegiebel=(1, 2, 3), teiltraufe={2: 9.7}, flachstoff="Blech")


@V.haus("eic5", "CZrh", "416_5656")
def eic5(h):
    """Eichstraße 5. Foto Eichstraße 5 08-2012.jpg von Nordwesten. ANNAHME: Nordost- und Südostseite"""
    P, S, D = "Putz#cbdba8", "Stein#c6c0ad", "Dach#5d6871"
    A = stil(P, [(1.6, 0.75, 2.3), (6.0, 0.75, 2.2)], sockel=1.45, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=P, baender=[(1.45, 0.2, 0.08)])
    h.traufen({}, sonst=10.2)
    aussen, mitte = dict(je={0: dict(dach="dreieck"), 1: dict(dach="gerade")}), dict(b=1.0, je={0: dict(dach="gerade"), 1: dict(dach="gerade", br=0.15, fh=2.8)})
    h.rundum(A, {1: [e(1.9, **aussen), e(6.4, **mitte), e(8.1, **mitte), e(9.8, **mitte), e(14.1, **aussen)], 2: [e(2.4, je={1: dict(dach="gerade")}), e(7.2, je={1: dict(dach="gerade")})], 0: [e(2.6), e(7.2)], 3: [e(2.8)], 9: [e(3.2)], 4: [], 8: [], 5: [e(0.57, b=0.75)], 7: [e(0.57, b=0.75)], 6: [e(1.15, b=1.1)]})
    h.dazu("steinfeld", 1, [(4.9, 5.25, 1.5, 10.0), (10.95, 11.3, 1.5, 10.0)], P, 0.12)
    h.dazu("platte", 1, 8.1, 5.9, 6.0, "gitter", 1.25, S)
    dachkasten(h, 1, 0.0, 16.15, 0.0, 9.79, [(-0.45, 10.25), (1.0, 13.5), (4.8, 14.6)], D)
    dachkasten(h, 3, 5.7, 10.6, -2.6, 3.2, [(-0.35, 10.25), (2.4, 12.9)], D)
    for x in (6.7, 9.5):
        h.dazu("zwerchhaus", 1, x - 1.05, x + 1.05, 10.5, 12.95, [(x - 0.45, 0.7, 10.85, 12.65), (x + 0.45, 0.7, 10.85, 12.65)], "dreieck", 0.8, 2.4, t=0.1, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.15)
    for f, x in ((1, 2.0), (1, 14.1), (2, 4.9), (0, 4.9)):
        h.dazu("zwerchhaus", f, x - 0.8, x + 0.8, 10.5, 13.2, [(x, 1.0, 10.85, 12.85)], "pult", 0.2, 2.0, t=0.1, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.2)
    h.dazu("kamin", h.bei(1, 10.5, 6.0), 13.6, 15.8, f=1)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz_umriss=True)


@V.haus("eic6", "Dubo", "416_5656")
def eic6(h):
    """Eichstraße 6. Foto Eichstraße 6.jpg von Süden. ANNAHME: Nordost- und Nordwestseite"""
    P, S, D, RA = "Putz#e2dfd2", "Stein#b9b3a0", "Dach#5a535d", "Glatt#34493f"
    A = stil(P, [(1.4, 0.85, 2.35, dict(form="segment")), (5.9, 0.9, 2.2)], sockel=1.25, stein=S, rahmen=RA, b=1.15, sockelstoff=P, baender=[(1.25, 0.2, 0.08), (5.55, 0.3, 0.1)])
    h.traufen({}, sonst=11.0)
    v_ = dict(je={1: dict(dach="gerade")})
    h.rundum(A, {7: [e(2.7, **v_), e(6.7, b=1.0, je={1: dict(dach="gerade", br=0.15, fh=2.9)}), e(8.9, b=1.0, je={1: dict(dach="gerade", br=0.15, fh=2.9)}), e(12.7, **v_)], 6: [e(2.6), e(6.1), e(9.4)], 5: [e(2.4), e(6.4)], 4: [], 3: [], 2: [], 1: [e(2.1)], 0: [e(2.5), e(6.4)]})
    for y in (2.0, 2.65, 3.3, 3.95, 4.6):
        h.dazu("steinfeld", 7, [(0.0, 1.9, y, y + 0.05), (3.5, 6.0, y, y + 0.05), (9.6, 11.9, y, y + 0.05), (13.5, 15.1, y, y + 0.05)], "Putz#b3afa0", 0.015, fern=False)
    h.dazu("platte", 7, 7.8, 4.6, 5.9, "gitter", 1.2, S)
    h.dazu("zwerchhaus", 7, 5.3, 10.3, 10.9, 14.3, [(6.7, 1.0, 11.8, 13.6), (8.9, 1.0, 11.8, 13.6)], "dreieck", 1.45, 5.0, t=-0.04, stoff=P, stein=S, rahmen=RA, dach=D, ueber=0.3)
    for x, y in ((7.8, 15.85), (5.35, 14.45), (10.25, 14.45)):
        h.dazu("knauf", h.bei(7, x, -0.05), y, 0.85, S, fern=False)
    dachkasten(h, 7, 0.0, 9.0, 0.0, 11.9, [(-0.5, 11.05), (1.0, 14.3), (4.4, 15.2)], D)
    dachkasten(h, 7, 0.0, 15.15, 0.0, 9.1, [(-0.5, 11.05), (1.0, 14.3), (4.4, 15.22)], D)
    for f, x in ((7, 2.7), (7, 12.7), (6, 2.4), (6, 6.0), (6, 9.5), (0, 4.5)):
        h.dazu("zwerchhaus", f, x - 0.75, x + 0.75, 11.3, 13.85, [(x, 0.95, 11.65, 13.5)], "pult", 0.2, 2.0, t=0.1, stoff=S, stein=S, rahmen=RA, dach=D, ueber=0.2)
    h.dazu("kamin", h.bei(7, 11.0, 6.5), 14.3, 16.2, f=7)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz_umriss=True)


@V.haus("eic8", "IXRl", "416_5656")
def eic8(h):
    """Eichstraße 8. Foto Eichstraße 8.jpg von Osten. ANNAHME: Südwest- und Nordwestseite, Kellerfenster hinter den Sträuchern"""
    P, S, D = "Putz#efdca8", "Stein#82523f", "Dach#5b6067"
    A = stil(P, [(1.1, 0.7, 2.1), (4.8, 0.65, 2.1)], sockel=0.95, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff=P)
    h.traufen({}, sonst=8.35)
    v_ = dict(je={1: dict(dach="gerade")})
    m = dict(b=0.95, je={1: dict(dach="gerade", br=0.1, fh=2.65), 0: dict(br=0.2, fh=2.6)})
    h.rundum(A, {7: [e(2.3, **v_), e(5.8, **m), e(7.4, **m), e(9.0, **m), e(12.1, **v_)], 0: [e(3.4, **v_), e(8.8, **v_)], 6: [e(3.0), e(8.6)], 1: [e(3.4)], 2: [], 3: [], 4: [], 5: [e(2.9)]})
    h.dazu("gesims", 0.95, 0.2, 0.08, None, P)
    h.dazu("gesims", 4.4, 0.3, 0.09, None, P)
    h.dazu("steinfeld", 7, [(4.75, 5.0, 1.0, 8.2), (9.8, 10.05, 1.0, 8.2)], P, 0.12)
    K = [(4.7, 0.0), (7.4, 1.9), (10.1, 0.0)]
    h.dazu("giebelwand", 7, K, P, [(7.4, 0.5, 0.65, 1.15, "auge")], y=8.4, stein=S, kante=0.12, t=-0.02)
    h.dazu("ortgang", 7, K, 0.35, y=8.4, stoff=D, holz=S, brett=0.28, seite=0.35)
    satteldach(h, 7, [(4.3, -0.28), (7.4, 2.0), (10.5, -0.28)], 8.4, 0.0, 6.0, D)
    h.dazu("platte", 7, 7.4, 5.2, 4.8, "gitter", 1.15, S)
    h.dazu("kamin", h.bei(0, 5.2, 3.0), 9.6, 12.6, 0.9, 0.7, "Schiefer", 0)
    return dict(dach=D, giebelstoff=P, rueckwand=P)


def dachhaus_(h, f, x, y0, y1, stein, rahmen, dach, t=0.35, b=1.55):
    """Steinerne Mansardgaube mit Dreiecksgiebel und seitlichen Schnecken"""
    h.dazu("zwerchhaus", f, x - b / 2, x + b / 2, y0, y1, [(x, b - 0.42, y0 + 0.35, y1 - 0.22)], "dreieck", 0.55, 2.2, t=t, stoff=stein, stein=stein, rahmen=rahmen, dach=dach, ueber=0.15)


@V.haus("for9", "ERFp", "414_5656")
def for9(h):
    """Forsthausstraße 9. Foto Forsthausstr9 dresden.jpg von Westen. ANNAHME: Nord-, Süd- und Ostseite"""
    P, S, D, RA = "Putz#cfd1cb", "Stein#a99d82", "Dach#525d67", "Glatt#5a352c"
    A = stil(P, [(1.8, 0.8, 2.3), (5.9, 0.8, 2.1)], sockel=1.6, stein=S, rahmen=RA, b=1.0, sockelstoff=P, baender=[(1.6, 0.2, 0.09)])
    T = {**A, "reihen": A["reihen"] + [{**A["reihen"][1], "y": 10.1, "br": 0.7, "fh": 1.55}], "baender": [(1.6, 0.2, 0.09), (9.75, 0.4, 0.28)]}
    h.traufen({}, sonst=10.0)
    X = 6.55
    h.rundum(A, {1: [e(2.4, je={0: dict(dach="dreieck"), 1: dict(dach="gerade")})], 2: [], 3: None, 4: [e(x) for x in (2.2, 6.2, 9.8, 13.4)], 5: [e(2.0), e(5.4)], 6: [], 7: [e(2.2), e(6.2)], 0: [e(3.0), e(7.8), e(12.4)]})
    h.front(h.f(3)[0], h.bei(3, X), {**T, "oben": 12.95, "achsen": [e(3.3, je={0: dict(b=0.95, drilling=True, dach="dreieck"), 1: dict(b=0.95, drilling=True, dach="gerade"), 2: dict(x=2.2, b=0.9, dach="gerade")}), e(4.4, je={0: AUS, 1: AUS, 2: dict(b=0.9, dach="gerade")})]})
    L = h.lang(3)
    h.front(h.bei(3, X), h.f(3)[1], {**A, "oben": 10.05, "achsen": [offen((L - X) / 2, 4.2, (2.75, 5.35), (6.9, 9.4))]})
    for y0, y1 in ((1.8, 5.5), (5.9, 9.6)):
        h.dazu("loggia", 3, X + 0.1, L - 0.1, y0, y1, 2.3, [(X + 2.4, 1.3, 0.1, 2.5)], stoff=P)
        h.dazu("steinfeld", 3, [((X + L) / 2 - 0.17, (X + L) / 2 + 0.17, y0 + 0.9, y1 - 0.1)], S, 0.1)
    h.dazu("steinfeld", 3, [(X + 0.3, L - 0.3, 5.45, 5.95), (X + 0.3, L - 0.3, 6.6, 6.9), (X + 0.3, L - 0.3, 2.45, 2.75)], S, 0.12)
    h.dazu("bruestung", [h.bei(3, X + 0.35, -0.05), h.bei(3, L - 0.35, -0.05)], 5.95, "steindocken", S, 0.9, fern=False)
    K = [(-0.15, 0.0), (X / 2, 2.15), (X + 0.15, 0.0)]
    h.dazu("giebelwand", 3, K, P, [], y=12.95, first=(X / 2, 2.1), tiefe=6.0, stein=S, kante=0.2)
    h.dazu("ortgang", 3, K, 0.3, y=12.98, stoff=D, holz=S, brett=0.26, seite=0.2)
    h.dazu("steinfeld", 3, [(X / 2 - 0.42, X / 2 + 0.42, 13.4, 14.2)], S, 0.09)
    h.dazu("knauf", h.bei(3, X / 2, -0.1), 15.2, 0.9, S)
    dachkasten(h, 3, -4.9, 11.4, 0.2, 16.0, [(-0.4, 10.05), (0.95, 13.4), (7.8, 16.6)], D)
    dachhaus_(h, 3, -2.5, 10.4, 12.9, S, RA, D, 0.5)
    dachhaus_(h, 3, 9.0, 10.4, 12.9, S, RA, D, 0.3)
    for x in (3.4, 7.8, 12.2):
        dachhaus_(h, 4, x, 10.4, 12.9, S, RA, D, 0.15)
    h.dazu("kamin", h.bei(4, 8.5, 5.5), 15.0, 17.4, f=4)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz_umriss=True)


@V.haus("for11", "BB2F", "414_5656")
def for11(h):
    """Forsthausstraße 11. Foto Forsthausstr11 dresden.jpg von Westen. ANNAHME: Nord-, Süd- und Ostseite"""
    P, S, D, RA = "Putz#d0d1ca", "Stein#aa9f86", "Dach#525d67", "Glatt#2f535c"
    A = stil(P, [(1.8, 0.8, 2.3), (5.9, 0.8, 2.1)], sockel=1.6, stein=S, rahmen=RA, b=1.1, sockelstoff=P, baender=[(1.6, 0.2, 0.09)])
    T = {**A, "reihen": A["reihen"] + [{**A["reihen"][1], "y": 9.9, "br": 0.8, "fh": 1.5}]}
    h.traufen({5: 12.95, (10, 11): 13.6, 0: 13.6}, sonst=10.0)
    h.rundum(A, {3: [e(2.35, je={0: dict(dach="dreieck"), 1: dict(dach="gerade")})], 4: [], 6: [], 5: dict(T, achsen=[e(3.05, b=0.95, drilling=True, je={0: dict(dach="dreieck"), 1: dict(dach="dreieck"), 2: dict(b=0.8, dach="gerade")})]), 7: [e(2.6, b=3.5, teilung="drei", br=0.75, fh=2.35)],
                 8: [e(x) for x in (2.4, 6.2, 9.8, 13.2)], 9: [e(2.4), e(6.2), e(10.0)], 10: [], 11: [e(1.6)], 0: [], 1: [], 2: [e(3.2), e(7.8), e(12.2)]})
    h.dazu("steinfeld", 7, [(0.6, 4.6, 5.55, 6.4), (0.6, 4.6, 1.75, 2.35)], S, 0.06)
    K = schweif(3.07, [(3.07, 0.0), (3.07, 0.45), (2.05, 1.55, -0.28), (1.35, 1.85, 0.1), (1.1, 2.35), (0.6, 3.05, -0.28), (0.6, 3.5), (0.75, 3.5), (0.0, 4.0)])
    h.dazu("giebelwand", 5, K, P, [(3.07, 0.95, 0.35, 1.75, "rund")], y=12.9, first=(3.07, 3.2), tiefe=6.0, stein=S, rahmen=RA, kante=0.16, abdeckung=S)
    h.dazu("knauf", h.bei(5, 3.07, 0.05), 16.85, 0.9, S)
    for x in (0.25, 5.9):
        h.dazu("knauf", h.bei(5, x, 0.05), 13.35, 0.9, S)
    dachkasten(h, 5, -4.75, 11.2, 0.35, 16.2, [(-0.4, 10.05), (0.95, 13.4), (7.8, 16.6)], D)
    dachhaus_(h, 3, 2.35, 10.4, 12.9, S, RA, D, 0.2)
    dachhaus_(h, 7, 2.6, 10.4, 12.9, S, RA, D, 0.3)
    for x in (3.2, 7.6, 12.0):
        dachhaus_(h, 8, x, 10.4, 12.9, S, RA, D, 0.15)
    h.dazu("kamin", h.bei(8, 8.0, 8.0), 15.6, 17.6, f=8)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(1,), ohnegiebel=(1,), kranz_umriss=True, kranz_ohne=(5,), flachstoff="Blech")


@V.haus("fri1", "Iyup", "414_5656")
def fri1(h):
    """Friedensplatz 1. Foto Friedensplatz 1 10-2012.jpg von Westen, zur Hälfte hinter Bäumen. ANNAHME: Mitte der Westseite, Nord-, Süd- und Ostseite mit dem Rundbau"""
    P, S, D, HZ = "Putz#dcdcd5", "Stein#cbc9bc", "Dach#7d838a", "Glatt#cfcdc0"
    A = stil(P, [(1.3, 0.8, 1.9), (5.5, 0.8, 1.9)], sockel=1.1, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=S, baender=[(1.05, 0.2, 0.07)])
    T = {**A, "reihen": A["reihen"] + [{**A["reihen"][1], "y": 9.7, "br": 0.8, "fh": 1.7}], "baender": [(1.05, 0.2, 0.07), (9.5, 0.3, 0.12)]}
    h.traufen({(7, 9): 12.7, (10, 16): 4.1}, sonst=9.85)
    h.rundum(A, {3: [e(1.7), e(4.5), e(7.2)], 4: [], 5: [e(1.8, je={0: AUS}), e(4.4, je={0: AUS})], 6: [e(2.8)], 7: dict(T, achsen=[]), 8: dict(T, achsen=[e(2.75, je={2: dict(b=0.95, drilling=True)})]), 9: dict(T, achsen=[e(2.75, je={2: dict(b=0.95, drilling=True)})]), 0: [e(2.0), e(4.9), e(7.6)], 1: [], 2: [], 10: [], 16: [e(2.1, b=1.2)], **{k: [e(1.1, b=1.3, fh=1.9, br=0.3)] for k in range(11, 16)}, 17: [e(3.2)]})
    h.dazu("zwerchhaus", 7, 0.0, 2.84, 9.8, 12.7, [(1.42, 1.6, 10.4, 12.2)], "pult", 0.05, 0.3, t=-0.03, stoff=P, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.0, fern=False)
    kasten(h, 5, 0.0, 6.0, 1.6, A, 5.5, [e(2.0, b=0.95, drilling=True), e(4.9, b=0.9)], "docken", HZ)
    h.dazu("altan", [h.bei(0, 5.4, 0.0), h.bei(0, 5.4, -2.3), h.bei(0, 9.4, -2.3), h.bei(0, 9.4, 0.0)], 5.2, "docken", HZ, pfosten=(1.2, HZ, 0.24))
    h.dazu("podest", 0, 5.4, 9.4, 2.3, 1.2, S)
    h.dazu("ueberstand", 0.65, 0.25, HZ, D, 0.7)
    return dict(dach=D, giebelstoff=P, rueckwand=P, kranz=False, flachstoff="Dachbahn")


@V.haus("fri2", "DFAd", "414_5656")
def fri2(h):
    """Friedensplatz 2, Landhaus. Foto Friedensplatz 2 01-2013.jpg von Westen. ANNAHME: Nord-, Süd- und Ostseite, Ziegelton unter dem Schnee nach dem Luftbild"""
    P, S, D, HZ = "Putz#cbccc8", "Stein#8a7b69", "Dach#a5604a", "Holzdunkel"
    A = stil(P, [(1.0, 0.45, 1.0)], sockel=0.3, stein=P, rahmen="Fensterdunkel", b=0.75, sockelstoff=S, gewaende=None)
    B2 = {**A, "reihen": A["reihen"] + [{**A["reihen"][0], "y": 3.7, "br": 0.4, "fh": 1.5}]}
    h.traufen({0: 3.5, 11: 3.5, (8, 10): 3.6, 1: 3.6, 2: 7.0, 3: 7.0, (5, 7): 6.6}, sonst=5.8)
    h.rundum(A, {1: [e(2.6), e(8.0, b=0.6), e(10.5, b=0.6)], 0: [e(2.6, b=1.4), e(6.0, b=1.4), e(12.6, b=1.4), e(16.2, b=1.4)], 2: dict(B2, achsen=[e(2.7, b=1.6)]), 3: [], 4: dict(B2, achsen=[e(1.6, b=1.2), e(4.0, b=1.6, je={0: dict(art="tuer", ab=0.95, bis=3.1, b=1.8)}), e(6.4, b=1.2)]), 5: [], 6: dict(B2, achsen=[e(2.7, b=1.6)]), 7: [], 8: [e(1.7, b=1.8)], 9: [e(1.4, b=1.6), e(3.8, b=1.6)], 10: [], 11: [e(1.8)]})
    # Westseite: steiler Hauptgiebel, rechts die Traufe des Südflügels
    K = [(0.0, 0.0), (4.25, 8.6), (7.75, 3.25), (11.44, 3.25), (11.44, 0.0)]
    h.dazu("giebelwand", 1, K, P, [(2.25, 0.6, 0.4, 2.0), (6.3, 0.65, 0.4, 2.0), (3.65, 0.5, 4.6, 5.15), (4.25, 0.5, 4.6, 5.15), (4.85, 0.5, 4.6, 5.15)], y=3.6, stein=P, rahmen="Fensterdunkel", kante=0.05)
    h.dazu("steinfeld", 1, [(3.1, 5.4, 8.95, 9.1)], P, 0.16)
    h.dazu("ortgang", 1, [(-0.1, -0.2), (4.25, 8.65), (7.6, 3.5)], 0.16, y=3.6, stoff=D, holz=P, brett=0.16, seite=0.1)
    h.dazu("turm", h.bei(1, 4.25, 0.1), 1.0, 5.9, seiten=8, nach=281, reihen=[(1.4, 1.2, 0.6), (3.9, 1.6, 0.6)], wo=(281, 236, 326), stoff=P, stein=HZ, rahmen="Fensterdunkel", helmstoff=D, helm=[(1.45, -0.1), (0.9, 0.7), (0.02, 2.5)], spitze=0.0, baender=[(3.2, 0.2, 0.06)])
    E_ = (h.f(6)[1], h.f(11)[1])
    B, m = h.lang(E_), h.lang(E_) - 4.3
    h.dazu("giebelwand", E_, [(0.0, 0.0), (0.0, 3.0), (m - 3.6, 3.1), (m, 8.6), (B, 0.0)], P, [(m, 1.2, 3.2, 4.6), (m - 1.6, 0.9, 0.5, 1.9), (m + 1.2, 0.9, 0.5, 1.9)], y=3.6, stein=P, rahmen="Fensterdunkel", kante=0.05)
    satteldach(h, 1, [(-0.6, -1.0), (4.25, 8.75), (9.2, 1.2)], 3.6, -0.15, 18.9, D)
    for f, y, k in ((2, 7.0, 5.3), (6, 6.6, 5.1)):
        G = [(0.0, 0.0), (2.7, k - 0.1), (5.39, 0.0)]
        h.dazu("giebelwand", f, G, P, [(2.7, 1.1, 0.6, 1.9)], y=y, stein=P, rahmen="Fensterdunkel", kante=0.05)
        h.dazu("ortgang", f, G, 0.25, y=y, stoff=D, holz=HZ, brett=0.2, seite=0.3)
        satteldach(h, f, [(-0.35, -0.6), (2.7, k), (5.75, -0.6)], y, 0.0, 7.5, D)
    h.dazu("zwerchhaus", 0, 7.6, 10.8, 3.4, 7.4, [(8.6, 0.9, 5.4, 6.8), (9.8, 0.9, 5.4, 6.8)], "dreieck", 3.0, 4.2, t=0.35, stoff=P, stein=P, rahmen="Fensterdunkel", dach=D, ueber=0.25)
    h.dazu("dachstueck", [(h.bei(4, 0.0, -0.5) + (5.6,), h.bei(4, 7.96, -0.5) + (5.6,), h.bei(4, 7.96, 3.4) + (10.4,)), (h.bei(4, 0.0, -0.5) + (5.6,), h.bei(4, 7.96, 3.4) + (10.4,), h.bei(4, 0.0, 3.4) + (10.4,))], D)
    dachkasten(h, 9, 0.0, 5.27, 0.0, 3.3, [(-0.15, 3.6), (0.4, 3.75)], "Blech", "Glatt#8fa6b8")
    h.dazu("kamin", h.bei(1, 9.15, -0.25), -0.9, 13.0, 1.05, 0.7, P, 1, P)
    h.dazu("pult", 1, 8.2, 11.44, 0.45, 6.2, 6.7, 0.1, D)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=tuple(range(len(h.teile))), ohnegiebel=tuple(range(len(h.teile))), kranz=False, saum=False)


@V.haus("fri4", "J7UI", "414_5656")
def fri4(h):
    """Friedensplatz 4. Foto Friedensplatz 4 10-2012.jpg von Osten. ANNAHME: Nord-, West- und Südseite"""
    P, S, D, HZ = "Putz#c4a466", "Stein#b9b6a4", "Dach#59605f", "Glatt#4a2b25"
    A = stil(P, [(1.7, 0.75, 2.25), (5.7, 0.75, 2.15)], sockel=1.5, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff="Putz#a5706a", baender=[(1.5, 0.2, 0.09), (5.35, 0.18, 0.06), (9.0, 0.22, 0.07)])
    h.traufen({}, sonst=9.55)
    v_ = lambda d_: dict(je={0: dict(dach=d_), 1: dict(dach="gerade")})
    h.rundum(A, {19: [e(1.9, **v_("gerade")), e(5.0, **v_("dreieck")), e(8.3, **v_("gerade"))], 17: [e(3.0, b=1.1, je={0: dict(br=0.1, fh=2.6), 1: dict(br=0.1, fh=2.6)})], 18: [], 16: [], 15: [], 13: [], 14: [e(2.0), e(5.2), e(8.4)], 12: [e(2.7)], 10: [], 11: [], 9: [e(1.8), e(4.6)], 8: [], 6: [], 7: [e(1.2), e(3.3)], 5: [e(2.8)], 4: [e(2.0), e(4.9)], 3: [], 1: [], 2: [e(2.2)], 0: [e(2.6)]})
    # Eckrisalit mit Holzbalkonen und weit vorstehendem Giebel
    h.dazu("laube", 17, 1.3, 4.6, 1.7, 1.25, 3.85, 2, "kreuz", HZ, None, kragen=False, pfosten=0.16, buege=0.5)
    h.dazu("laube", 17, 1.3, 4.6, 5.7, 1.25, 1.0, 2, "kreuz", HZ, None, kragen=False, pfosten=0.16, buege=0.0)
    K = [(-0.05, 0.0), (0.95, 2.6), (2.1, 3.7), (3.25, 2.6), (4.25, 0.0)]
    h.dazu("giebelwand", 17, K, P, [(2.1, 1.0, 0.35, 2.45)], y=9.6, stein=S, rahmen="Fensterweiss", kante=0.05)
    h.dazu("ortgang", 17, [(-0.5, -0.4)] + K[1:4] + [(4.7, -0.4)], 0.85, y=9.62, stoff=D, holz=HZ, brett=0.26, seite=0.15)
    satteldach(h, 17, [(-0.6, -0.5), (0.95, 2.7), (2.1, 3.8), (3.25, 2.7), (4.8, -0.5)], 9.62, 0.0, 6.0, D)
    h.dazu("laube", 17, 1.0, 3.3, 9.85, 0.9, 0.95, 1, "kreuz", HZ, None, kragen=True, pfosten=0.13, buege=0.0)
    dachkasten(h, 19, -4.2, 10.5, 0.0, 16.4, [(-0.9, 9.45), (2.9, 12.6), (3.8, 13.3)], D, "Blech")
    dachkasten(h, 7, 0.0, 4.48, 0.0, 5.0, [(-0.8, 9.5), (2.2, 11.9)], D)
    h.dazu("zwerchhaus", 19, 1.3, 4.7, 9.9, 12.3, [(1.95, 0.8, 10.5, 12.0), (3.0, 0.8, 10.5, 12.0), (4.05, 0.8, 10.5, 12.0)], "walm", 1.2, 3.6, t=0.6, stoff=D, stein=HZ, rahmen="Fensterweiss", dach=D, ueber=0.45)
    h.dazu("zwerchhaus", 19, 7.4, 8.9, 9.9, 11.4, [(8.15, 0.75, 10.2, 11.2)], "dreieck", 0.75, 2.4, t=0.6, stoff=D, stein=HZ, rahmen="Fensterweiss", dach=D, ueber=0.35)
    h.dazu("ueberstand", 0.9, 0.55, HZ, D, 0.8)
    h.dazu("kamin", h.bei(17, 1.2, 5.2), 12.4, 15.4, 1.2, 0.6, "Putz#8f8c86", 17)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz=False, kranz_umriss=True, kranz_ohne=(17,), saum=False)


@V.haus("fri5", "CMZP", "414_5656")
def fri5(h):
    """Friedensplatz 5. Foto Friedensplatz 5 10-2012.jpg von Südosten. ANNAHME: Nord- und Westseite, Erdgeschoss hinter der Hecke"""
    P, S, D, HZ = "Putz#d0a28c", "Stein#c8c1a6", "Dach#5f6467", "Holzdunkel"
    A = stil(P, [(1.4, 0.75, 2.0), (5.0, 0.75, 2.05)], sockel=1.2, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=P, baender=[(1.2, 0.18, 0.07), (4.65, 0.25, 0.09), (8.05, 0.22, 0.08)])
    h.traufen({(8, 12): 4.85}, sonst=9.25)
    F = (h.f(7)[1], h.f(13)[0])
    B = h.lang(F)
    h.rundum(A, {7: [], 13: [e(1.8), e(4.6)], 8: [], 12: [], 9: [e(0.78, b=1.0)], 10: [e(0.83, b=1.05)], 11: [e(0.88, b=1.05)], 6: [e(x) for x in (1.8, 5.0, 7.6, 11.0)], 5: [e(2.4), e(6.0), e(9.7)], 4: [e(2.9)], 3: [], 1: [], 2: [e(1.25)], 0: [e(2.4)]})
    h.front(*F, {**A, "oben": 9.25, "achsen": [e(B / 2 - 0.95, je={0: AUS, 1: dict(br=0.1, fh=2.7)}), e(B / 2 + 0.95, je={0: AUS, 1: dict(br=0.1, fh=2.7)})]})
    h.dazu("altan", h.zug(8, 12), 4.9, "docken", S)
    h.dazu("ueberstand", 0.95, 0.38, HZ, D, 0.8, ab=6.0, fries=HZ)
    for f, L in ((13, 6.52), (6, 13.05), (F, B), (7, 1.52)):
        n = max(1, round(L / 1.15))
        h.dazu("steinfeld", f, [(L / n * i + 0.12, L / n * (i + 1) - 0.12, 8.35, 8.95) for i in range(n)], "Putz#cfc9ae", 0.07)
    h.dazu("zwerchhaus", 6, 2.6, 6.6, 9.3, 11.6, [(3.5, 1.1, 10.2, 11.3), (5.6, 1.1, 10.2, 11.3)], "walm", 0.9, 4.5, t=0.0, stoff="Putz#d9d3c2", stein=HZ, rahmen="Fensterweiss", dach=D, ueber=0.6)
    dachkasten(h, 6, 0.0, 13.05, 0.0, 12.1, [(0.0, 9.3), (6.05, 13.0)], D)
    h.dazu("kamin", h.bei(6, 8.6, 6.4), 11.6, 13.6, f=6)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1), ohnegiebel=(0, 1), kranz=False, teiltraufe={1: 4.85}, kranz_dazu=[(9.25, list(F))])


@V.haus("fri6", "CRSK", "414_5656")
def fri6(h):
    """Friedensplatz 6. Foto Friedensplatz 6 10-2012.jpg von Osten. ANNAHME: Nord- und Westseite, flacher Westteil nach dem Luftbild"""
    P, S, D, HZ = "Putz#d2cfb2", "Stein#c2bda2", "Dach#b8674f", "Glatt#4a352c"
    A = stil(P, [(1.2, 0.8, 1.8), (5.0, 0.6, 1.3)], sockel=0.9, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S, baender=[(4.55, 0.2, 0.06)])
    E1 = {**A, "reihen": A["reihen"][:1], "baender": []}
    h.traufen({(1, 7): 4.2, (12, 14): 4.4}, sonst=7.3)
    H = {**E1, "oben": 4.4, "wandstoff": HZ, "stein": HZ}
    h.rundum(A, {13: dict(H, achsen=[e(1.55, b=1.9, form="rund", br=0.3, fh=2.6, teilung="drei"), e(3.95, b=1.9, form="rund", br=0.3, fh=2.6, teilung="drei")]), 12: dict(H, achsen=[e(1.8, b=1.9, form="rund", br=0.3, fh=2.6, teilung="drei")]), 14: dict(H, achsen=[e(1.8, b=1.9, form="rund", br=0.3, fh=2.6, teilung="drei")]),
                 9: [e(2.3, je={1: dict(b=1.1, br=1.1, fh=0.6)})], 17: [e(2.3, je={1: dict(b=1.1, br=1.1, fh=0.6)})], 8: [e(2.4), e(5.8)], 0: [e(2.4), e(5.6)], **{k: dict(E1, achsen=[]) for k in (1, 5, 6, 7)}, 2: dict(E1, achsen=[e(2.2), e(5.8)]), 3: dict(E1, achsen=[e(2.4), e(6.0), e(9.4), e(12.8)]), 4: dict(E1, achsen=[e(2.5)]), 10: [], 11: [], 15: [], 16: []})
    # Zwerchgiebel hinter der Veranda
    F = quer(h, 13, -0.35, 5.85, -3.3)
    K = [(0.0, 0.0), (0.0, 3.3), (3.1, 6.1), (6.2, 3.3), (6.2, 0.0)]
    h.dazu("giebelwand", F, K, P, [(2.1, 1.2, 1.2, 2.55), (4.1, 1.2, 1.2, 2.55)], y=4.3, stein=S, rahmen="Fensterweiss", kante=0.05)
    G = [(-0.5, 2.85), (3.1, 6.1), (6.7, 2.85)]
    h.dazu("ortgang", F, G, 0.85, y=4.32, stoff=D, holz=HZ, brett=0.3, seite=0.2, sprengwerk=True)
    satteldach(h, F, [(-0.7, 2.75), (3.1, 6.2), (6.9, 2.75)], 4.32, 0.0, 6.0, D)
    dachkasten(h, 13, 0.0, 5.47, 0.0, 3.6, [(-0.35, 4.4), (0.25, 4.65)], "Blech", "Glatt#8a979c")
    W_ = (h.f(0)[1], h.f(8)[0])
    h.front(*W_, {**A, "oben": 7.4, "achsen": [e(x, je={0: AUS}) for x in (2.6, 6.4, 10.2, 13.6)]})
    # Haupthaus mit Giebeln nach Süden und Norden
    for f, m in ((8, 4.3), (0, 4.4)):
        g = [(0.0, 0.0), (m, 2.95), (h.lang(f), 0.45), (h.lang(f), 0.0)]
        h.dazu("giebelwand", f, g, P, [(m, 1.0, 0.5, 1.7)], y=7.3, stein=S, rahmen="Fensterweiss", kante=0.05)
        h.dazu("ortgang", f, g[:3], 0.7, y=7.32, stoff=D, holz=HZ, brett=0.28, seite=0.5)
    satteldach(h, 8, [(-0.9, -0.62), (4.3, 3.05), (9.6, -0.62)], 7.32, 0.0, 16.0, D)
    dachkasten(h, 13, -5.1, 10.2, 16.2, 21.3, [(-0.2, 4.2), (0.15, 4.4)], "Blech")
    dachkasten(h, 13, -2.4, 10.2, 11.4, 16.4, [(-0.2, 4.2), (0.15, 4.4)], "Blech")
    h.dazu("kamin", h.bei(8, 5.0, 5.5), 9.2, 11.4, 0.6, 0.5, f=8)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz=False, saum=False)


# ---------------------------------------------------------------------- Gustav-Freytag-Straße und Traubestraße
@V.haus("gfr7", "J50J", "416_5654")
def gfr7(h):
    """Gustav-Freytag-Straße 7. Foto Gustav-Freytag-Straße 7 09-2012.jpg von Westen. ANNAHME: Nordost- und Südostseite, Erdgeschoss hinter dem Baum"""
    P, S, D = "Putz#e2d3b8", "Stein#c9bda2", "Dach#5d626c"
    A = stil(P, [(0.9, 0.6, 2.1), (4.5, 0.65, 2.05)], sockel=0.8, stein=S, rahmen="Fensterweiss", b=1.05, sockelstoff=S, baender=[(0.8, 0.2, 0.08)])
    h.traufen({(1, 3): 9.5, (6, 8): 4.55, (11, 13): 9.5}, sonst=8.9)
    F = (h.f(6)[0], h.f(8)[1])
    h.rundum(A, {0: [e(2.1)], 1: [], 3: [], 2: [e(2.1)], 4: [e(2.7)], 5: [], 6: [], 8: [], 7: [e(1.1, b=0.8, fh=2.3, br=0.4), e(2.8, b=0.8, fh=2.3, br=0.4)], 9: [e(2.5), e(6.6, b=1.8, teilung="drei")], 10: [], 11: [], 12: [e(1.9, b=1.6)], 13: [], 14: [e(2.4), e(6.6)], 15: [e(2.4), e(6.6), e(10.8)]})
    h.front(*F, {**A, "oben": 8.95, "achsen": [e(2.3, b=1.5, je={0: AUS, 1: dict(br=0.1, fh=2.6, teilung="drei")})]})
    h.dazu("altan", h.zug(6, 8), 4.55, "gitter", S)
    # Treppengiebel mit Balkon
    K = [(0.55, 0.0), (0.55, 1.5), (0.95, 1.5), (0.95, 2.2), (2.5, 5.0), (4.05, 2.2), (4.05, 1.5), (4.45, 1.5), (4.45, 0.0)]
    h.dazu("giebelwand", 9, K, P, [(1.95, 0.75, 0.15, 2.45), (3.05, 0.75, 0.15, 2.45)], y=8.95, first=(2.5, 4.6), tiefe=4.0, stein=S, rahmen="Fensterweiss", kante=0.12, abdeckung=S)
    h.dazu("platte", 9, 2.5, 2.6, 9.0, "gitter", 0.95, S)
    dachkasten(h, 9, -4.85, 8.8, 0.0, 13.7, [(-0.4, 8.95), (1.1, 12.4), (2.6, 13.4)], D)
    dachkasten(h, 2, 0.0, 4.23, 0.0, 3.0, [(-0.35, 9.55), (1.4, 10.3)], D)
    h.dazu("knauf", h.bei(2, 2.1, 1.5), 10.2, 1.1)
    h.dazu("altan", h.zug(11, 13), 9.55, None, S, boden="Blech")
    for f, x, w in ((F, 2.2, 52), (9, 6.6, 52), (4, 2.7, 142), (14, 4.6, 142), (15, 6.6, 52)):
        h.dazu("zwerchhaus", f, x - 0.75, x + 0.75, 9.2, 11.5, [(x, 0.9, 9.6, 11.2)], "pult", 0.1, 2.0, t=0.15, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.15)
        h.dazu("helm", h.bei(f, x, 0.75), 11.55, [(1.0, 0.0), (0.85, 0.35), (0.42, 0.85), (0.12, 1.15), (0.02, 1.5)], 4, w, D, True, 0.4, fern=False)
    h.dazu("kamin", h.bei(4, 1.4, 4.0), 12.4, 14.8, f=4)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), kranz_umriss=True, kranz_ohne=(6, 7, 8), kranz_dazu=[(8.9, list(F))], teiltraufe={1: 4.55})


@V.haus("gfr8", "D9jD", "416_5654")
def gfr8(h):
    """Gustav-Freytag-Straße 8. Foto Gustav-Freytag-Straße 8 08-2012.jpg von Osten. ANNAHME: Südwest- und Nordwestseite, Erdgeschoss der Veranda"""
    P, S, D, HZ = "Putz#a0957a", "Glatt#dedcd2", "Dach#6d7276", "Glatt#5a3b2e"
    A = stil(P, [(0.9, 0.6, 2.0), (4.4, 0.85, 1.7)], sockel=0.5, stein=S, rahmen="Fensterweiss", b=0.95, sockelstoff=P)
    h.traufen({(4, 6): 7.6, (10, 12): 4.35}, sonst=6.1)
    HW = {**A, "wandstoff": HZ, "stein": HZ, "oben": 4.35, "reihen": A["reihen"][:1]}
    F = quer(h, 11, 0.0, 4.98, -1.65)
    h.rundum(A, {8: dict(A, oben=5.0, achsen=[e(2.5), e(6.2)]), 2: dict(A, oben=5.0, achsen=[e(2.6), e(6.4)]), 9: [e(2.0)], 1: [e(2.0)], 11: dict(HW, achsen=[e(1.35, b=1.7, form="korb", br=0.45, fh=2.6, teilung="drei"), e(3.6, b=1.7, form="korb", br=0.45, fh=2.6, teilung="drei")]), 10: dict(HW, achsen=[]), 0: dict(HW, achsen=[]), 5: [e(1.5), e(3.9)], 4: [], 6: [], 3: [e(1.9)], 7: [e(1.9)]})
    for f in (8, 2):
        L = h.lang(f)
        h.dazu("giebelwand", f, [(0.0, 0.0), (0.0, 1.05), (L / 2, 4.55), (L, 1.05), (L, 0.0)], P, [(L / 2 - 0.45, 0.75, 0.45, 2.1), (L / 2 + 0.45, 0.75, 0.45, 2.1)], y=5.0, stein=S, rahmen="Fensterweiss", kante=0.05)
        h.dazu("ortgang", f, [(0.0, 1.05), (L / 2, 4.55), (L, 1.05)], 0.3, y=5.02, stoff=D, holz=S, brett=0.22, seite=0.4)
    satteldach(h, 8, [(-0.45, 0.7), (4.47, 4.65), (9.4, 0.7)], 5.02, 0.0, 13.35, D)
    # Holzveranda: unten verglast, oben offen unter dem Giebeldach
    h.front(*F, {**A, "oben": 7.4, "reihen": A["reihen"][1:], "achsen": [e(1.4, b=0.95, br=0.1, fh=2.2), e(3.5, b=0.95, br=0.1, fh=2.2)]})
    h.dazu("laube", F, 0.0, 4.98, 4.4, 1.65, 3.05, 3, "brett", HZ, None, kragen=False, pfosten=0.17, buege=0.8)
    G = [(0.0, 0.0), (2.49, 1.85), (4.98, 0.0)]
    h.dazu("giebelwand", F, G, P, [], y=7.4, stein=P, kante=0.05)
    h.dazu("ortgang", 11, G, 0.55, y=7.45, stoff=D, holz=HZ, brett=0.26, seite=0.45, sprengwerk=True)
    satteldach(h, 11, [(-0.45, -0.3), (2.49, 1.92), (5.43, -0.3)], 7.45, 0.0, 6.4, D)
    G5 = [(0.0, 0.0), (2.7, 1.8), (5.4, 0.0)]
    h.dazu("giebelwand", 5, G5, P, [], y=7.6, stein=S, kante=0.05)
    satteldach(h, 5, [(-0.4, -0.25), (2.7, 1.9), (5.8, -0.25)], 7.6, -0.35, 6.4, D)
    h.dazu("zwerchhaus", 9, 1.2, 2.9, 6.2, 8.2, [(2.05, 0.75, 6.5, 7.95)], "dreieck", 0.75, 3.2, t=0.35, stoff="Schiefer", stein=S, rahmen="Fensterweiss", dach=D, ueber=0.25)
    h.dazu("kamin", h.bei(8, 6.2, 4.5), 7.6, 10.6, 0.85, 0.6, f=8)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), kranz=False, saum=False)


@V.haus("gfr11", "GIFV", "416_5654")
def gfr11(h):
    """Gustav-Freytag-Straße 11. Foto Gustav-Freytag-Straße 11 09-2012.jpg von Westen. ANNAHME: Nordwest-, Nordost- und Südostseite, Fenster hinter dem Baum"""
    P, S, D = "Putz#e6e1cb", "Putz#d8d0b4", "Dach#b2613c"
    A = stil(P, [(1.2, 0.7, 2.1), (5.0, 0.7, 2.1)], sockel=0.8, stein=S, rahmen="Fensterdunkel", b=1.5, sockelstoff="Putz#cfc8b2", gewaende=None)
    h.traufen({}, sonst=9.3)
    h.rundum(A, {7: [e(2.0, b=1.7, teilung="drei"), e(5.9, b=1.9, teilung="drei")], 9: [e(2.7, b=1.6, teilung="drei")], 8: [], 6: [], 5: [], 3: [], 1: [], 11: [], 13: [], 0: [e(2.6)], 2: [e(1.7)], 4: [e(2.8)], 10: [e(1.9)], 12: [e(1.9), e(5.0)], 14: [e(1.8)], 15: [e(2.8), e(6.9), e(11.0)]})
    dachkasten(h, 7, -0.5, 13.45, 1.4, 15.9, [(-0.5, 9.3), (0.35, 10.6), (1.3, 13.0), (6.9, 15.3)], D)
    K = [(0.0, 0.0), (0.3, 1.7), (1.0, 4.0), (4.1, 5.95), (7.2, 4.0), (7.9, 1.7), (8.22, 0.0)]
    h.dazu("giebelwand", 7, K, P, [(1.75, 0.75, 0.75, 2.6), (3.15, 0.75, 0.75, 2.6), (4.55, 0.75, 0.75, 2.6), (6.25, 1.6, 0.75, 2.5), (4.1, 0.75, 4.2, 4.95, "auge")], y=9.3, stein="Fensterweiss", rahmen="Fensterweiss", kante=0.05)
    G = [(-0.35, -0.1), (0.05, 1.75), (0.8, 4.1), (4.1, 6.15), (7.4, 4.1), (8.17, 1.75), (8.57, -0.1)]
    satteldach(h, 7, G, 9.3, -0.3, 8.0, D)
    h.dazu("ortgang", 7, G, 0.3, y=9.3, stoff=D, holz="Dach#a5573a", brett=0.2, seite=0.0)
    h.dazu("pult", 7, 0.0, 8.22, 0.5, 9.2, 9.95, 0.2, D)
    for f, x0, x1, X in ((9, 1.2, 4.0, (1.95, 3.25)), (12, 1.4, 5.4, (2.1, 3.4, 4.7)), (15, 4.4, 9.4, (5.3, 6.9, 8.5)), (2, 0.3, 3.2, (1.0, 2.5))):
        h.dazu("zwerchhaus", f, x0, x1, 9.7, 11.9, [(x, 0.95, 10.05, 11.6) for x in X], "pult", 0.25, 2.6, t=0.35, stoff=P, stein=P, rahmen="Fensterweiss", dach=D, ueber=0.3)
    h.dazu("kamin", h.bei(7, 7.5, 9.0), 14.2, 16.4, f=7)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1), ohnegiebel=(0, 1), kranz_umriss=True, saum=False)


@V.haus("gfr15", "HGTv", "416_5654")
def gfr15(h):
    """Gustav-Freytag-Straße 15. Foto Gustav-Freytag-Straße 15 09-2012.jpg von Westen. ANNAHME: Nordost- und Südostseite, Erdgeschoss links hinter dem Baum"""
    P, S, D = "Putz#bfd6a5", "Stein#c4b28c", "Dach#6e625c"
    A = stil(P, [(1.3, 0.75, 2.1), (5.4, 0.75, 2.15)], sockel=1.1, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S, baender=[(1.1, 0.2, 0.08), (8.75, 0.18, 0.07)])
    h.traufen({}, sonst=10.1)
    b_ = dict(dach="segment")
    h.rundum(A, {1: [e(2.6, je={1: b_}), e(6.0, je={0: b_, 1: AUS}), e(7.9, je={0: b_, 1: dict(x=6.95, b=0.95, drilling=True, dach="dreieck")}), e(12.2, b=2.5, teilung="drei", br=0.6, je={0: dict(form="korb", fh=2.4), 1: dict(fh=2.5)})],
                 0: [e(2.4, je={1: dict(dach="dreieck")}), e(6.2, je={1: b_}), e(9.9, je={1: b_}), e(13.4, je={1: dict(dach="dreieck")})], 2: [e(x) for x in (2.4, 6.2, 9.9, 13.4)], 3: [e(2.6), e(7.4), e(12.0)]})
    h.dazu("steinfeld", 1, [(9.75, 9.95, 1.1, 9.9)], P, 0.14)
    h.dazu("steinfeld", 1, [(10.6, 13.8, 4.6, 5.9), (10.3, 10.75, 5.6, 8.7), (13.65, 14.1, 5.6, 8.7)], S, 0.06)
    for f in (0, 1, 2, 3):
        L = h.lang(f)
        n = round(L / 1.05)
        h.dazu("steinfeld", f, [(L / n * i + 0.4, L / n * i + 0.65, 9.35, 9.85) for i in range(n)], S, 0.25, fern=False)
    h.dazu("zwerchhaus", 1, 5.8, 8.2, 10.4, 12.7, [(6.55, 0.75, 10.9, 12.3), (7.45, 0.75, 10.9, 12.3)], "dreieck", 1.0, 3.6, t=0.9, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.25)
    for f, x in ((0, 7.6), (2, 7.6)):
        h.dazu("zwerchhaus", f, x - 1.2, x + 1.2, 10.5, 12.5, [(x - 0.5, 0.75, 10.9, 12.1), (x + 0.5, 0.75, 10.9, 12.1)], "pult", 0.4, 3.6, t=0.9, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.25)
    h.dazu("kamin", h.bei(1, 9.0, 8.5), 13.7, 16.0, f=1)
    return dict(dach=D, giebelstoff=P, rueckwand=P)


@V.haus("gfr21", "GR1V", "416_5654")
def gfr21(h):
    """Gustav-Freytag-Straße 21. Foto Gustav-Freytag-Straße 21 09-2012.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite"""
    P, S, D, HZ = "Putz#e4d2c4", "Stein#c3b69c", "Dach#54525a", "Glatt#a8413f"
    A = stil(P, [(1.8, 0.7, 2.2), (5.7, 0.7, 2.15)], sockel=1.6, stein=S, rahmen="Glatt#7a3a34", b=1.1, sockelstoff=S, baender=[(1.6, 0.2, 0.08), (5.35, 0.2, 0.06)])
    h.traufen({}, sonst=9.8)
    t_ = dict(b=0.9, je={0: dict(br=0.1, fh=2.8), 1: dict(br=0.1, fh=2.7)})
    h.rundum(A, {3: [e(1.75), e(5.3, **t_), e(6.8, b=1.2, je={0: dict(br=0.1, fh=2.8), 1: dict(br=0.1, fh=2.7)}), e(8.3, **t_), e(11.8)], 2: [e(2.6), e(6.4), e(10.2)], 4: [e(2.6), e(6.4), e(10.2)], 5: [e(2.9)], 7: [e(2.5, b=1.5)], 0: [], 6: [], 1: [e(1.4)]})
    for y, hoch, brust in ((1.8, 3.9, "brett"), (5.7, 3.9, "brett"), (9.6, 1.05, "brett")):
        h.dazu("laube", 3, 4.1, 9.5, y, 1.7, hoch, 4, brust, HZ, None, kragen=False, pfosten=0.17, buege=0.75 if hoch > 2 else 0.0, unterbau=S if y < 2 else None)
    dachkasten(h, 3, 0.0, 13.58, 0.0, 12.75, [(-0.45, 9.85), (1.1, 13.1), (6.3, 16.6)], D)
    h.dazu("zwerchhaus", 3, 3.7, 9.9, 9.7, 13.5, [(5.5, 1.3, 11.0, 12.15), (8.1, 1.3, 11.0, 12.15)], "walm", 1.9, 6.0, t=-0.05, stoff="Putz#e6e1da", stein=S, rahmen="Fensterdunkel", dach=D, ueber=0.6)
    for f, x in ((3, 1.8), (3, 11.8), (2, 3.6), (2, 9.2), (4, 3.6), (4, 9.2)):
        h.dazu("zwerchhaus", f, x - 0.85, x + 0.85, 10.1, 12.6, [(x, 1.05, 10.5, 12.25)], "pult", 0.2, 2.2, t=0.2, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.25)
    h.dazu("kamin", h.bei(3, 9.0, 5.2), 14.6, 17.0, f=3)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz_umriss=True)


@V.haus("gfr23", "DOyl", "416_5654")
def gfr23(h):
    """Gustav-Freytag-Straße 23. Foto Gustav-Freytag-Straße 23 09-2012.jpg von Westen. ANNAHME: Nordost- und Südostseite, linke Hälfte der Nordwestseite hinter der Birke"""
    P, G, S, D, HZ = "Putz#b9b19f", "Putz#c79a35", "Putz#d9d2bd", "Dach#a55e49", "Glatt#96474a"
    A = stil(P, [(1.0, 0.8, 1.9), (4.6, 0.7, 2.0), (8.2, 0.7, 1.9, dict(stoff="Schiefer"))], sockel=0.8, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff="Stein#a59b88")
    B2 = {**A, "reihen": A["reihen"][:2] + [{**A["reihen"][2], "stoff": P}]}
    h.traufen({}, sonst=11.7)
    tb = dict(b=0.95, je={1: dict(br=0.1, fh=2.4), 2: dict(br=0.1, fh=2.4)})
    h.rundum(A, {7: dict(B2, achsen=[e(1.15, **tb), e(6.65, **tb)]), 5: [e(1.25)], 9: [e(1.25)], 6: [], 8: [], 4: [e(2.4)], 2: [e(2.4)], 0: [e(2.2), e(5.0), e(7.7)], 1: [], 3: [], 10: [e(2.3)], 11: [], 12: [e(2.4)], 13: [], 14: [e(2.0)], 15: [e(1.6)], 16: [], 17: [], 18: [e(1.9)], 19: [e(2.4), e(6.0)]})
    # Treppenhausrisalit mit gelbem Bogengiebel
    V_ = [h.bei(7, 2.35, 0.0), h.bei(7, 2.35, -0.85), h.bei(7, 5.45, -0.85), h.bei(7, 5.45, 0.0)]
    R_ = {**B2, "oben": 11.0, "reihen": [B2["reihen"][0], {**B2["reihen"][1], "y": 5.6, "br": 0.3, "fh": 2.3}, {**B2["reihen"][1], "y": 8.6, "br": 0.3, "fh": 2.1}]}
    h.front(V_[0], V_[1], {**R_, "achsen": []})
    h.front(V_[1], V_[2], {**R_, "achsen": [e(1.55, b=1.3, je={0: dict(art="tuer", ab=0.4, bis=3.0, b=1.5)})]})
    h.front(V_[2], V_[3], {**R_, "achsen": []})
    Q = (V_[1], V_[2])
    K = schweif(1.55, [(1.55, 0.0), (1.5, 1.9), (0.85, 3.7, 0.16), (0.0, 4.15, 0.12)])
    h.dazu("giebelwand", Q, K, G, [(1.55, 0.85, 1.35, 2.2, "auge")], y=11.0, stein=S, rahmen="Fensterweiss", kante=0.12, ersetzt=False)
    h.dazu("steinfeld", Q, [(1.15, 1.95, 8.05, 8.75)], S, 0.05)
    h.dazu("steinfeld", Q, [(0.0, 0.8, 0.8, 3.6), (2.3, 3.1, 0.8, 3.6)], G, 0.04)
    satteldach(h, Q, K, 11.02, 0.05, 5.5, "Blech")
    h.dazu("pult", Q, 0.55, 2.55, 0.9, 3.3, 4.6, 0.25, "Blech", "Blech")
    for x0, x1 in ((0.1, 2.3), (5.5, 7.7)):
        Z = lambda a, t: h.bei(7, a, -t)
        h.dazu("altan", [Z(x0, 0.0), Z(x0, 1.15), Z(x1, 1.15), Z(x1, 0.0)], 4.6, "brett", HZ, boden="Holzbraun", fern=False)
        u = x0 if x0 < 1 else x1 - 0.4
        kasten(h, 7, u, u + 0.4, 1.05, {**A, "baender": [], "sockel": 0.0}, 4.35, [], None, P)
        h.dazu("altan", [Z(x0, 0.0), Z(x0, 1.15), Z(x1, 1.15), Z(x1, 0.0)], 8.2, "brett", HZ, boden="Holzbraun", fern=False)
    h.dazu("ueberstand", 0.7, 0.45, "Glatt#7d5550", D, 0.9)
    h.dazu("zwerchhaus", 4, 0.8, 4.4, 12.4, 13.8, [(1.7, 1.2, 12.6, 13.6), (3.4, 1.2, 12.6, 13.6)], "pult", 0.3, 3.2, t=1.3, stoff="Glatt#d9d9d5", stein="Fensterweiss", rahmen="Fensterweiss", dach="Blech", ueber=0.2)
    h.dazu("kamin", h.bei(7, 4.6, 7.0), 15.6, 18.2, f=7)
    return dict(dach=D, giebelstoff=P, rueckwand=P, kranz=False)


@V.haus("gfr25", "GF1S", "416_5654")
def gfr25(h):
    """Gustav-Freytag-Straße 25, Schweizerhaus. Foto Gustav-Freytag-Straße 25 09-2012.jpg von Südwesten. ANNAHME: Nordwest-, Nordost- und Südostseite, Tiefe der Veranda"""
    P, S, D, HZ, RA = "Putz#e6e2da", "Stein#c2bdb0", "Dach#6f7674", "Glatt#93604a", "Glatt#a9672f"
    A = stil(P, [(1.1, 0.6, 2.1), (4.4, 0.5, 1.9)], sockel=0.8, stein=S, rahmen=RA, b=1.0, sockelstoff=P)
    E1 = {**A, "reihen": A["reihen"][:1]}
    X, T = 6.9, 2.2
    h.traufen({(0, 4): 7.3, 5: 7.3}, sonst=5.7)
    h.rundum(A, {5: None, 6: None, 7: None, 0: [e(2.2)], 1: [], 3: [], 2: [e(2.0)], 4: [e(1.6), e(3.6)]})
    a, b, c, d_ = h.bei(5, X), h.bei(5, X, T), h.bei(6, T), h.bei(7, h.lang(7) - X)
    h.front(h.f(5)[0], a, {**A, "oben": 7.3, "achsen": [e(2.0, je={1: AUS}), e(4.9, je={1: AUS}), e(2.05, b=0.75, je={0: AUS}), e(3.45, b=1.0, je={0: AUS}), e(4.85, b=0.75, je={0: AUS})]})
    h.front(a, b, {**A, "oben": 7.3, "achsen": []})
    h.front(b, c, {**E1, "oben": 5.75, "achsen": [e(1.6), e(4.0, je={0: dict(art="tuer", ab=1.1, bis=3.5, b=1.1)})]})
    h.front(c, h.f(6)[1], {**E1, "oben": 5.75, "achsen": [e(2.4), e(6.0), e(9.4)]})
    h.front(h.f(7)[0], d_, {**E1, "oben": 5.75, "achsen": [e(1.8), e(4.4)]})
    h.front(d_, h.f(7)[1], {**A, "oben": 7.3, "achsen": [e(2.0), e(4.9)]})
    # Hauptgiebel mit Laubsägewerk, dahinter das quer liegende niedrigere Dach
    K = [(0.0, 0.0), (X / 2, 2.6), (X, 0.0)]
    for f in ((h.f(5)[0], a), (d_, h.f(7)[1])):
        h.dazu("giebelwand", f, K, P, [], y=7.3, stein=P, kante=0.05)
        h.dazu("ortgang", f, K, 0.9, y=7.32, stoff=D, holz=HZ, brett=0.4, seite=0.8, sprengwerk=True)
    satteldach(h, 5, [(-0.85, -0.64), (X / 2, 2.7), (X + 0.85, -0.64)], 7.32, 0.0, 12.95, D)
    SG = (c, h.f(6)[1])
    k = h.lang(SG)
    h.dazu("giebelwand", SG, [(0.0, 0.0), (k / 2, 2.6), (k, 0.0)], P, [(k / 2, 1.0, 0.3, 1.6)], y=5.75, stein=S, rahmen=RA, kante=0.05)
    h.dazu("ortgang", SG, [(0.0, 0.0), (k / 2, 2.6), (k, 0.0)], 0.6, y=5.77, stoff=D, holz=HZ, brett=0.28, seite=0.6)
    satteldach(h, SG, [(-0.6, -0.28), (k / 2, 2.7), (k + 0.6, -0.28)], 5.77, 0.0, h.lang(5) - X, D)
    satteldach(h, SG, [(k * 0.24, 1.35), (k / 2, 2.7), (k * 0.76, 1.35)], 5.77, h.lang(5) - X, 8.5, D)
    h.dazu("laube", 5, 1.15, 5.75, 4.3, 1.15, 1.0, 3, "docken", HZ, None, kragen=True, pfosten=0.13, buege=0.0)
    W = (b, c)
    h.dazu("laube", W, 0.0, h.lang(W), 1.0, T, 3.0, 3, "brett", HZ, ("pult", D, 0.55), kragen=False, unterbau=P, pfosten=0.17, buege=0.95)
    h.dazu("zwerchhaus", W, 1.7, 3.5, 5.0, 6.9, [(2.6, 0.85, 5.2, 6.65)], "dreieck", 0.75, 3.4, t=-0.05, stoff=P, stein=HZ, rahmen=RA, dach=D, ueber=0.4)
    dachkasten(h, 2, 0.0, 4.05, 0.0, 4.5, [(-0.35, 7.3), (2.0, 9.7)], D)
    h.dazu("knauf", h.bei(5, X / 2, 0.6), 9.9, 1.4)
    h.dazu("kamin", h.bei(5, 5.8, 3.2), 7.5, 10.6, 0.65, 0.5, f=5)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1), ohnegiebel=(0, 1), kranz=False, saum=False)


@V.haus("gfr28", "BqyZ", "416_5654")
def gfr28(h):
    """Gustav-Freytag-Straße 28. Foto Gustav-Freytag-Straße 28.jpg von Nordosten. ANNAHME: Südost-, Südwest- und Nordwestseite"""
    P, S, D, HZ = "Putz#dfdac2", "Stein#a19c90", "Dach#777872", "Glatt#5c4040"
    A = stil(P, [(1.2, 0.7, 2.1), (4.95, 0.75, 2.0)], sockel=1.0, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff="Stein#b9b4a4", baender=[(1.0, 0.18, 0.08)])
    h.traufen({(6, 8): 9.4, 0: 9.4}, sonst=9.4)
    v_ = dict(je={0: dict(dach="dreieck"), 1: dict(dach="gerade")})
    F = quer(h, 7, 0.0, 5.21, -1.96)
    h.rundum(A, {7: "weg", 6: "weg", 0: "weg", 5: [e(2.6, **v_)], 1: [e(2.95, **v_)], 2: [e(2.6), e(7.4), e(12.2)], 4: [e(2.6), e(7.4), e(12.2)], 3: [e(2.2), e(6.2), e(10.0), e(14.0)]})
    h.front(*F, {**A, "oben": 9.45, "achsen": [e(1.5, b=0.95), e(3.7, b=0.95)]})
    h.dazu("laube", F, 0.0, 5.21, 1.2, 1.96, 3.7, 3, "brett", HZ, None, kragen=False, pfosten=0.17, buege=0.8, unterbau="Stein#b9b4a4")
    h.dazu("laube", F, 0.0, 5.21, 4.95, 1.96, 4.35, 3, "brett", HZ, None, kragen=False, pfosten=0.17, buege=0.8)
    G = [(0.0, 0.0), (2.6, 1.7), (5.21, 0.0)]
    h.dazu("giebelwand", F, G, P, [], y=9.4, stein=P, kante=0.05, ersetzt=False)
    h.dazu("ortgang", 7, G, 0.8, y=9.35, stoff=D, holz=HZ, brett=0.3, seite=0.7, sprengwerk=True)
    satteldach(h, 7, [(-0.75, -0.5), (2.6, 1.8), (5.96, -0.5)], 9.35, 0.0, 8.0, D)
    h.dazu("kamin", h.bei(5, 3.6, 4.2), 11.0, 13.2, 0.7, 0.55, "Klinker#54423a", 5)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,))


@V.haus("tra3", "Fry3", "416_5654")
def tra3(h):
    """Traubestraße 3. Foto Traubestraße 3.JPG von Westen. ANNAHME: Nordost- und Südostseite, linke Hälfte hinter dem Baum"""
    P, S, D = "Klinker#c49462", "Stein#cbbf9f", "Dach#5d6268"
    A = stil(P, [(1.5, 0.7, 2.15), (5.3, 0.7, 2.2)], sockel=1.25, stein=S, rahmen="Fensterdunkel", b=1.0, sockelstoff=S, baender=[(1.25, 0.2, 0.08), (4.9, 0.3, 0.09)])
    h.traufen({}, sonst=9.3)
    v_ = dict(je={1: dict(dach="gerade")})
    h.rundum(A, {8: [e(1.4, je={0: dict(br=0.1, fh=2.75), 1: dict(br=0.1, fh=2.8, dach="gerade")}), e(3.4, je={0: dict(br=0.1, fh=2.75), 1: dict(br=0.1, fh=2.8, dach="gerade")})], 6: [e(1.7, **v_)], 10: [e(1.55, **v_)], 7: [], 9: [], 5: [e(2.2), e(6.0), e(9.6)], 11: [e(2.2), e(6.0), e(9.6)], 4: [], 3: [], 2: [], 1: [], 0: [e(1.0, b=0.8)], 15: [], 14: [], 13: [], 12: [e(1.8)]})
    h.dazu("platte", 8, 2.4, 4.3, 5.3, "gitter", 1.15, S)
    h.dazu("podest", 8, 0.0, 4.79, 1.3, 1.5, S)
    h.dazu("bruestung", [h.bei(8, 0.15, 0.0), h.bei(8, 0.15, -1.2), h.bei(8, 4.64, -1.2), h.bei(8, 4.64, 0.0)], 1.5, "steindocken", S)
    K = schweif(2.4, [(1.75, 0.0), (1.75, 0.45), (0.0, 2.35, 0.36)])
    h.dazu("giebelwand", 8, K, P, [], y=9.35, stein=S, kante=0.16, abdeckung=S)
    h.dazu("steinfeld", 8, [(2.0, 2.8, 10.2, 11.1)], S, 0.09)
    h.dazu("knauf", h.bei(8, 2.4, 0.1), 11.75, 0.9, S)
    satteldach(h, 8, K, 9.35, 0.05, 4.5, "Blech")
    dachkasten(h, 8, 0.0, 4.79, 0.0, 6.0, [(-0.3, 9.35), (2.35, 10.9)], D)
    h.dazu("kamin", h.bei(11, 4.0, 4.0), 10.4, 12.8, f=11)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(1,), ohnegiebel=(1,), kranz_umriss=True)


@V.haus("tra8", "H3UE", "416_5654")
def tra8(h):
    """Traubestraße 8. Foto Traubestraße 8 08-2012.jpg von Osten. ANNAHME: Nordwest- und Südwestseite, Maß des Holzerkers hinter dem Baum"""
    P, S, D, HZ = "Putz#d6cdb4", "Stein#b9b199", "Dach#5c5c60", "Glatt#4b322a"
    A = stil(P, [(1.4, 0.75, 2.0), (5.1, 0.75, 2.0), (8.8, 0.7, 1.95)], sockel=1.1, stein=S, rahmen="Fensterdunkel", b=1.05, sockelstoff="Stein#a9a18c", baender=[(1.1, 0.18, 0.07), (4.75, 0.2, 0.06)])
    h.traufen({}, sonst=12.2)
    h.rundum(A, {15: [e(1.2), e(3.3)], 17: [e(1.35), e(3.65)], 16: [], 18: [], 19: [], 13: [], 14: [e(2.8, b=0.9)], 12: [e(1.6, je={0: dict(art="tuer", ab=1.0, bis=3.5, b=1.2)}), e(4.8)], 11: [], 10: [e(1.3)], 0: [], 1: [], 3: [], 2: [e(1.5), e(4.2)], 4: [e(1.8), e(4.6), e(7.2)], 5: [], 6: [], 8: [], 7: [e(1.4, b=1.3), e(4.1, b=1.3)], 9: [e(1.8), e(5.2)]})
    h.dazu("steinfeld", 17, [(x - 0.55, x + 0.55, y, y + 0.75) for x in (1.35, 3.65) for y in (4.95, 8.2)], S, 0.06)
    K = schweif(2.5, [(2.5, 0.0), (2.5, 0.55), (1.75, 2.0, -0.26), (1.2, 2.55, 0.18), (1.0, 3.0), (0.45, 4.2, -0.22), (0.4, 4.7), (0.0, 5.0)])
    h.dazu("giebelwand", 17, K, P, [(2.5, 0.85, 0.5, 2.05)], y=12.2, first=(2.5, 3.6), tiefe=5.0, stein=S, rahmen="Fensterdunkel", kante=0.18, abdeckung=S)
    h.dazu("knauf", h.bei(17, 2.5, 0.1), 17.1, 1.5, S)
    for x in (0.2, 4.8):
        h.dazu("knauf", h.bei(17, x, 0.1), 12.75, 0.7, S, fern=False)
    H = {**A, "stein": HZ, "sockelstoff": HZ, "baender": [], "reihen": [{**w, "stoff": HZ} for w in A["reihen"]], "oben": 11.6}
    E_ = [h.bei(19, 0.5, 0.0), h.bei(19, 0.5, -1.35), h.bei(19, 4.3, -1.35), h.bei(19, 4.3, 0.0)]
    h.front(E_[0], E_[1], {**H, "achsen": [e(0.7, b=0.8)]})
    h.front(E_[1], E_[2], {**H, "achsen": [e(0.75, b=0.85), e(1.9, b=0.95), e(3.05, b=0.85)]})
    h.front(E_[2], E_[3], {**H, "achsen": [e(0.65, b=0.8)]})
    h.dazu("altan", E_, 11.65, None, HZ, boden="Blech")
    h.dazu("treppe", 12, 1.6, 1.6, 1.0, 6, "vor", 0.2)
    h.dazu("kamin", h.bei(15, 1.6, 5.0), 13.8, 16.6, f=15)
    return dict(dach=D, giebelstoff=P, rueckwand=P, flachstoff="Dachbahn")


@V.haus("tra16", "DvMt", "416_5654")
def tra16(h):
    """Traubestraße 16, Eckhaus. Foto Traubestraße 16 Dresden.JPG von Osten. ANNAHME: Nordwest- und Südwestseite"""
    P, S, D = "Putz#e0ddd2", "Putz#c9ba94", "Dach#8f463c"
    A = stil(P, [(0.7, 0.75, 1.95), (4.3, 0.75, 1.95)], sockel=0.35, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff=P, baender=[])
    T = {**A, "reihen": A["reihen"] + [{**A["reihen"][1], "y": 8.0, "br": 0.75, "fh": 1.6}]}
    h.traufen({(15, 17): 11.2, 21: 11.2, 22: 11.2, 0: 11.2, (2, 4): 11.2}, sonst=8.0)
    p_ = [e(1.0, b=0.95), e(2.6, b=0.5), e(3.4, b=0.5), e(5.2, b=1.05)]
    h.rundum(A, {15: dict(T, achsen=[]), 17: dict(T, achsen=[]), 21: dict(T, achsen=[]), 0: dict(T, achsen=[]), 16: dict(T, achsen=p_), 22: dict(T, achsen=p_), 18: [e(2.0, b=1.2, je={0: dict(b=2.0, br=0.1, fh=2.5, teilung="drei"), 1: dict(br=0.1, fh=2.55)})], 19: [e(0.71, b=0.9, je={0: dict(br=0.4, fh=2.2), 1: AUS})], 20: [e(1.8, b=1.2, je={0: dict(b=2.0, br=0.1, fh=2.5, teilung="drei")})],
                 14: [e(2.0)], 1: [e(1.9)], 2: dict(T, achsen=[e(1.8), e(5.6)]), 3: dict(T, achsen=[]), 4: dict(T, achsen=[e(2.0)]), 5: [], 6: [e(1.5)], 7: [e(2.4)], 8: [e(1.4)], 9: [e(2.0)], 10: [], 11: [e(2.0)], 12: [], 13: [e(2.1)]})
    for f in (16, 22):
        h.dazu("pult", f, 0.0, h.lang(f), 0.5, 7.85, 8.45, 0.15, D)
    # Dach über den höheren Risaliten bis an die Mauerkrone
    for f in (2, 4, 16, 22):
        a, b, c, d_ = [(*h._pkt(f, x, t), y) for x, t, y in ((-0.1, -0.1, 11.3), (h.lang(f) + 0.1, -0.1, 11.3), (h.lang(f) + 0.1, 2.3, 12.1), (-0.1, 2.3, 12.1))]
        h.dazu("dachstueck", [(a, b, c), (a, c, d_)], D)
    h.dazu("platte", 18, 2.0, 2.7, 4.3, "gitter", 1.15, S)
    h.dazu("steinfeld", 19, [(0.3, 1.12, 5.0, 6.3), (0.45, 0.97, 6.3, 6.75)], S, 0.07)
    for f, x in ((18, 1.7), (20, 2.2)):
        h.dazu("zwerchhaus", f, x - 0.75, x + 0.75, 8.5, 10.7, [(x, 1.0, 8.8, 10.4)], "pult", 0.15, 2.2, t=-0.3, stoff=S, stein=S, rahmen="Fensterweiss", dach=D, ueber=0.2)
    return dict(dach=D, giebelstoff=P, rueckwand=P, flachstoff="Dachbahn")


# ---------------------------------------------------------------------- Elbufer und Goetheallee, dritte Reihe
def strecke(h, f, x0, t0, x1, t1):
    """Eigene Front zwischen zwei Punkten im Maß der Front f (x längs, t dahinter)"""
    return h._pkt(f, x0, t0), h._pkt(f, x1, t1)


def fensterband(h, F, x0, x1, n, hoehen, stoff, b=1.15, rand=0.09):
    """Dunkle Felder zwischen n Fenstern: durchlaufendes Fensterband, in der Fernstufe ein Streifen je Geschoss. Gibt die Achsen zurück"""
    w = (x1 - x0) / n
    X = [x0 + (i + 0.5) * w for i in range(n)]

    def felder(s):
        p, q = h.f(F)
        R = Rahmen(h.lokal(p), q - p)
        k = [x0] + [v_ for x in X for v_ in (x - b / 2, x + b / 2)] + [x1]
        for u, o in hoehen:
            for a, c in zip(k[::2], k[1::2]) if s < 2 else [(x0, x1)]:
                h.netze[s].vieleck(stoff, [R.p(*z, -0.02) for z in ((a, u - rand), (c, u - rand), (c, o + rand), (a, o + rand))], st(0.45, 0.0), None, R.a)
            if s == 0:
                for y in (u - rand, o):
                    h.netze[s].vieleck(stoff, [R.p(*z, -0.02) for z in ((x0, y), (x1, y), (x1, y + rand), (x0, y + rand))], st(0.45, 0.0), None, R.a)
    h.fensterfelder = felder if not hasattr(h, "fensterfelder") else (lambda s, alt=h.fensterfelder: (alt(s), felder(s)))
    if not any(w[0] == "fensterfelder" for w in h.liste):
        h.dazu("fensterfelder")
    return X


def handlauf(h, zug, y, hoch=0.8, stoff="Gusseisen", abstand=1.8):
    """Schlichtes Geländer aus Pfosten und zwei Rohren über einem Linienzug"""
    def rohre(s):
        for a, b in zip(zug, zug[1:]) if s < 2 else ():
            a, b = np.asarray(a, float), np.asarray(b, float)
            R, L = Rahmen(h.lokal(a), b - a), math.dist(a, b)
            for u in (0.45, 1.0):
                kiste(h.netze[s], stoff, R, 0.0, L, y + hoch * u - 0.04, y + hoch * u, -0.02, 0.02)
            n = max(1, round(L / abstand))
            for i in range(n + 1):
                kiste(h.netze[s], stoff, R, L * i / n - 0.02, L * i / n + 0.02, y, y + hoch, -0.02, 0.02)
    h.handlaeufe = rohre
    h.dazu("handlaeufe")


@V.haus("kku84", "DhOJ", "414_5656")
def kku84(h):
    """Käthe-Kollwitz-Ufer 84, Verwaltungsbau mit Saal. Fotos 20080125280DR und 20080125285DR von Westen und Südwesten, 19880514400AR von Südwesten.
    ANNAHME: Nord- und Ostseite des Verwaltungsbaus wie die Westseite, der Flügel zur Elbe zweigeschossig mit denselben Fensterbändern"""
    P, B, K, G = "Klinker#dcdad4", "Glatt#2e2622", "Blech#7d9786", "Glatt#4a2c26"
    A = stil(P, [(0.6, 0.95, 1.5), (4.1, 0.95, 1.5), (7.6, 0.95, 1.5)], sockel=0.55, stein=B, rahmen=B, b=1.15, gewaende=None, teilung="einfach")
    zwei = {**A, "reihen": A["reihen"][:2]}
    H3, F = [(1.55, 3.05), (5.05, 6.55), (8.55, 10.05)], lambda *w: strecke(h, 5, *w)
    h.rundum(A, {(0, 21): "weg"})
    # Verwaltungsbau: drei Geschosse, das vierte steht im Süden bündig, nach Norden zurückgesetzt
    W, O, N, X = F(0, 0, 22.4, 0), F(22.4, 12.4, 0, 12.4), F(0, 12.4, 0, 0), 22.4
    h.front(*W, {**A, "oben": 11.7, "achsen": [e(x) for x in fensterband(h, W, 0.3, 22.1, 12, H3, B)]})
    S_ = F(X, 0, X, 12.4)
    h.front(*S_, {**A, "oben": 13.5, "achsen": []})
    h.dazu("steinfeld", S_, [(6.2, 6.95, 7.0, 13.45)], "Glatt#39434a", 0.04)
    h.front(*O, {**A, "oben": 11.7, "achsen": [e(x, b=5.4) for x in fensterband(h, O, 0.4, 19.2, 3, H3, B, 5.4)]})
    h.front(*N, {**A, "oben": 11.7, "achsen": []})
    fen = lambda x0, x1, n: [(x0 + (i + 0.5) * (x1 - x0) / n, min(1.15, (x1 - x0) / n - 0.4) if n > 3 or x1 < 6.5 and x0 < 0.2 and n == 3 else (x1 - x0) / n - 0.7, 0.12, 1.6) for i in range(n)]
    st_ = dict(stein=B, rahmen=B, dicke=0.2, kante=0.0)
    tafel(h, W, 13.4, X - 0.05, 11.7, 13.5, B, fen(13.5, 22.3, 5), **st_)
    tafel(h, O, 0.0, X - 13.4, 11.7, 13.5, B, fen(0.2, 8.8, 2), **st_)
    tafel(h, F(13.4, 12.4, 13.4, 0), 0, 12.4, 11.7, 13.5, P)
    tafel(h, F(7.3, 2.2, 13.4, 2.2), 0, 6.1, 11.6, 13.1, B, fen(0.1, 6.0, 3), **st_)
    tafel(h, F(13.4, 10.6, 7.3, 10.6), 0, 6.1, 11.6, 13.1, B, [], **st_)
    tafel(h, F(7.3, 10.6, 7.3, 2.2), 0, 8.4, 11.6, 13.1, B, [], **st_)
    dachkasten(h, 5, 13.4, X, 0.0, 12.4, [(-0.22, 13.45), (-0.22, 13.6), (0.55, 15.1), (6.2, 15.7)], K)
    dachkasten(h, 5, 7.3, 13.6, 2.2, 10.6, [(-0.22, 13.05), (-0.22, 13.2), (0.5, 14.4)], K, K)
    dachkasten(h, 5, 0.0, 13.4, 0.0, 12.4, [(0.0, 11.7), (0.25, 11.72), (0.26, 11.5)], P)
    handlauf(h, [h._pkt(5, *w) for w in ((7.2, 0.3), (0.3, 0.3), (0.3, 12.1), (7.2, 12.1))], 11.55)
    # Eingang zwischen den Baukörpern, davor die Freitreppe
    E_ = F(X, 1.0, 28.2, 1.0)
    h.dazu("loggia", E_, 0.0, 5.8, 1.2, 5.6, 2.0, [(1.3, 1.5, 0.05, 3.4), (2.9, 1.5, 0.05, 3.4), (4.5, 1.5, 0.05, 3.4)], stoff=G, seiten=(True, True), decke=G)
    tafel(h, E_, 0.0, 5.8, 5.6, 6.9, "Glatt#514a44")
    h.dazu("treppe", E_, 2.9, 5.0, 1.2, 7, "vor", 0.3, wangen=False, fern=False)
    # Weißer Block neben dem Eingang und flache Trakte
    fl = {**A, "reihen": A["reihen"][:1]}
    for w, o in ((F(28.2, 3.0, 28.2, 1.1), 7.1), (F(28.2, 1.1, 33.6, 1.1), 7.1), (F(33.6, 1.1, 33.6, 9.7), 7.1), (F(43.6, 27.4, 34.0, 27.4), 7.5), (F(34.0, 27.4, 34.0, 32.3), 6.9), (F(34.0, 32.3, 21.9, 32.3), 6.9), (F(21.9, 32.3, 21.9, 12.4), 6.9),
                 (F(33.6, 9.7, 43.6, 9.7), 7.5), (F(43.6, 9.7, 43.6, 27.4), 7.5)):
        L = math.dist(*w)
        h.front(*w, {**fl, "oben": o, "achsen": [e(x) for x in verteile(0.6, L - 0.6, int(L / 2.6))] if w[0] == h._pkt(5, 21.9, 32.3) or w[0] == h._pkt(5, 34.0, 32.3) else []})
    h.dazu("steinfeld", F(33.6, 1.1, 33.6, 9.7), [(1.3, 2.3, 0.3, 6.7)], "Glatt#39434a", 0.04)
    for x0, x1, t0, t1, y in ((22.4, 28.2, 1.0, 9.7, 6.9), (28.2, 33.6, 1.1, 9.7, 7.1), (21.9, 29.0, 9.7, 32.3, 6.9), (29.0, 34.0, 27.4, 32.3, 6.9)):
        dachkasten(h, 5, x0, x1, t0, t1, [(0.0, y), (0.02, y + 0.01)], P)
    # Saal: geschlossene Wände, schmales Oberlichtband, Kupferdach
    for w in (F(29.0, 9.7, 43.6, 9.7), F(43.6, 9.7, 43.6, 27.4), F(43.6, 27.4, 29.0, 27.4), F(29.0, 27.4, 29.0, 9.7)):
        L = math.dist(*w)
        if w[0] == h._pkt(5, 29.0, 9.7):
            tafel(h, w, 0.0, 4.6, 6.8, 7.5, P)
        elif w[1] != h._pkt(5, 43.6, 27.4):
            tafel(h, w, 9.6 if L < 15 else 0.0, L, 6.8, 7.5, P)
        tafel(h, w, 0.12, L - 0.12, 7.4, 8.2, "Glatt#2f3436", t=0.12)
    dachkasten(h, 5, 29.0, 43.6, 9.7, 27.4, [(-0.3, 8.1), (-0.3, 8.3), (0.55, 9.8), (7.3, 10.8)], K)
    h.dazu("kamin", h._pkt(5, 27.6, 12.6), 6.8, 16.2, 1.35, 1.1, "Klinker#8a5a46", f=5, kopf="Klinker#6f4636")
    # Flügel zur Elbe
    H2 = H3[:2]
    for w, n in ((F(2.9, 12.4, 2.9, 32.1), 2), (F(2.9, 32.1, -10.0, 32.1), 2), (F(-10.0, 32.1, -10.0, 23.9), 2), (F(-10.0, 23.9, -5.4, 23.9), 0), (F(-5.4, 23.9, -5.4, 6.6), 4), (F(-5.4, 6.6, 0.0, 6.6), 0)):
        L = math.dist(*w)
        h.front(*w, {**zwei, "oben": 8.2, "achsen": [e(x, b=L / n - 0.9) for x in fensterband(h, w, 0.4, L - 0.4, n, H2, B, L / n - 0.9)] if n else []})
    dachkasten(h, 5, -5.4, 2.9, 12.4, 31.0, [(-0.22, 8.1), (-0.22, 8.25), (0.5, 9.4)], K, K)
    dachkasten(h, 5, -10.0, 2.9, 23.9, 32.1, [(-0.21, 8.11), (-0.21, 8.26), (0.5, 9.43)], K, K)
    dachkasten(h, 5, -5.4, 0.0, 6.6, 12.8, [(-0.22, 8.1), (-0.22, 8.25), (0.5, 9.4)], K, K)
    return dict(dach=K, giebelstoff=P, rueckwand=P, ohnedach=tuple(range(8)), ohnegiebel=tuple(range(8)), kranz=False, saum=False, tuer=[(E_, 2.9, 0.0)])


@V.haus("kku85", "HNeh", "414_5656")
def kku85(h):
    """Käthe-Kollwitz-Ufer 85. Foto Käthe-Kollwitz-Ufer 85c, Dresden (1460).jpg von Nordosten. ANNAHME: Süd- und Westseite, die beiden hinteren Achsen der Ostseite"""
    P, S, D, L_ = "Putz#dfc083", "Stein#b5b09c", "Dach#865240", "Glatt#34453b"
    A = stil(P, [(1.9, 0.75, 1.75), (5.6, 0.7, 1.75)], sockel=1.8, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff="Stein#9a9484")
    h.traufen({}, sonst=9.9)
    F = lambda *w: strecke(h, 4, *w)
    O, N1, N2 = F(-8.1, 14.5, -8.1, -0.9), F(-8.1, -0.9, 0.0, -0.9), F(0.0, 0.0, 4.0, 0.0)
    h.rundum(A, {(0, 4): "weg", 13: "weg", 5: [e(1.8), e(4.4)], 6: [], 7: [], (8, 10): "weg", 11: [e(2.0)], 12: [e(2.0), e(4.8), e(7.4), e(10.0)]})
    h.front(*O, {**A, "oben": 9.96, "achsen": [e(x) for x in (2.4, 5.6, 8.8, 12.6)]})
    glas = dict(b=2.4, br=0.05, fh=2.35, teilung="drei", rahmen="Fensterdunkel", gewaende=None)
    h.front(*N1, {**A, "oben": 9.96, "achsen": [e(3.9, je={0: dict(glas), 1: dict(glas)})]})
    h.front(*F(0.0, -0.9, 0.0, 0.0), {**A, "oben": 9.96, "achsen": []})
    h.front(*N2, {**A, "oben": 9.96, "achsen": []})
    klapp(h, O, (2.4, 5.6, 8.8), 2.6, 4.45, L_)
    klapp(h, O, (2.4, 5.6, 8.8), 6.25, 8.1, L_)
    # Rankgitter neben der vorderen Achse
    for x in (10.9, 14.2):
        h.dazu("steinfeld", O, [(x - 0.42 + i * 0.28, x - 0.36 + i * 0.28, 2.1, 8.6) for i in range(4)] + [(x - 0.45, x + 0.5, 2.2 + i * 0.8, 2.26 + i * 0.8) for i in range(8)], "Glatt#5c5544", 0.05, fern=False)
    h.dazu("steinfeld", O, [(15.4 - (0.62 if i % 2 else 0.4), 15.4, 1.8 + i * 0.4, 2.17 + i * 0.4) for i in range(20)], S, 0.04, fern=False)
    h.dazu("steinfeld", N1, [(0.0, 0.4 if i % 2 else 0.62, 1.8 + i * 0.4, 2.17 + i * 0.4) for i in range(20)], S, 0.04, fern=False)
    # Terrasse, darüber der Balkon
    Z = [h._pkt(4, *w) for w in ((-8.1, -0.9), (-8.1, -3.8), (-2.2, -3.8), (-2.2, -0.9))]
    for a, b in zip(Z, Z[1:]):
        h.front(a, b, {**A, "reihen": A["reihen"][:1], "oben": 1.9, "achsen": []})
    h.dazu("altan", Z, 1.9, "mauer", P)
    h.dazu("platte", N1, 3.7, 6.2, 5.6, "gitter", 1.7, "Glatt#6d7176")
    # Eckerker mit Ziegelhaube
    h.dazu("turm", h._pkt(4, 2.0, 0.1), 1.75, 9.75, seiten=8, nach=17, reihen=[(2.65, 1.75, 0.8), (6.3, 1.75, 0.8)], wo=(17, 62, 332), helm=[(1.16, 0.0), (0.95, 0.2), (0.45, 0.62), (0.05, 1.0), (0.02, 1.2)], helmstoff=D, stein=S, baender=[(5.2, 0.35, 0.05), (9.3, 0.4, 0.06)], spitze=0.8)
    for x in (4.2, 7.0, 9.8, 12.4):
        h.dazu("dachgaube", O, x, 10.55, b=1.0, h=1.15, tief=2.4, t=0.55, stoff=D, stein="Glatt#a3281c", rahmen="Fensterweiss", giebel=True)
    schraeg = lambda x0, x1, t0, t1: [(*h._pkt(4, x, t), 10.62 + 1.42 * t) for x, t in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))]
    for w in ((-4.6, -3.65, 0.5, 1.3), (-3.55, -2.6, 0.5, 1.3), (-4.6, -3.65, 1.38, 2.15), (-3.55, -2.6, 1.38, 2.15), (-2.5, -1.7, 2.45, 2.95)):
        a, b, c, d_ = schraeg(*w)
        h.dazu("dachstueck", [(a, b, c), (a, c, d_)], "Glatt#2a323a")
    h.dazu("kamin", h._pkt(4, 0.6, 9.4), 12.0, 17.6, 0.8, 0.6, "Klinker#a04a38", f=4)
    Q = F(3.9, 7.2, 3.9, 10.4)
    kasten(h, Q, 0.0, 3.2, 3.2, {**A, "reihen": A["reihen"][:1]}, 2.6, [], None, S)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 2), ohnegiebel=(0, 2))


@V.haus("kku89", "FkJH", "414_5656")
def kku89(h):
    """Käthe-Kollwitz-Ufer 89. Fotos Käthe-Kollwitz-Ufer 89, Dresden (1488).jpg und (1830).jpg von Norden und Nordwesten, 20080125240DR von Süden. ANNAHME: Ostseite. Der Schriftzug über der Haustür entfällt"""
    P, S, Z, SO, D, HO = "Putz#e4e2dc", "Stein#c3b69c", "Klinker#b4603f", "Stein#b0945f", "Dach#54342f", "Glatt#83473a"
    A = stil(P, [(1.7, 0.85, 2.25), (6.1, 0.9, 2.05)], sockel=1.7, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=SO, baender=[(5.75, 0.22, 0.06)])
    R = {**A, "reihen": [A["reihen"][0], {**A["reihen"][1], "stoff": Z}]}
    h.traufen({(0, 3): 10.3, 23: 10.3}, sonst=10.5)
    F = lambda *w: strecke(h, 2, *w)
    k, rot = dict(form="korb"), dict(form="segment")
    ro = lambda *X: dict(reihen=R["reihen"], achsen=[e(x, je={0: rot}) for x in X])
    h.rundum(A, {0: [e(2.15, b=2.0, teilung="drei")], 1: [], 2: [e(2.1, je={0: dict(k, b=1.25), 1: dict(b=1.25)})], 3: [e(1.7, je={0: k}), e(3.9, b=0.45, je={0: AUS, 1: dict(br=1.3, fh=0.8)})],
                 (4, 7): "weg", 8: ro(1.5), 9: ro(), 10: ro(), 11: ro(1.1, 3.4), 12: ro(), 13: ro(1.6, 4.4), 14: ro(), 15: ro(1.6), 16: ro(1.6, 4.0), 17: [e(1.4)], 18: [], 19: [], 20: [], 21: [e(1.9)], 22: [e(2.1, je={0: k})], 23: []})
    h.front(h.f(3)[1], h.f(8)[0], {**A, "oben": 10.5, "achsen": []})
    # Risalit zur Elbe: Lisenen, Relieffeld, Dachterrasse und Dachhaus mit rundem Aufsatz
    h.dazu("steinfeld", 0, [(0.2, 0.75, 1.7, 10.0), (3.55, 4.1, 1.7, 10.0)], P, 0.13)
    h.dazu("steinfeld", 0, [(1.35, 2.95, 5.05, 6.0)], S, 0.07)
    h.dazu("altan", [h._pkt(2, *w) for w in ((-4.3, 1.5), (-4.3, -0.5), (0.0, -0.5), (0.0, 1.5))], 10.4, "gitter", P)
    for x in (0.35, 3.95):
        h.dazu("steinfeld", 0, [(x - 0.28, x + 0.28, 10.4, 11.6)], P, 0.2)
        h.dazu("kamin", h.bei(0, x, 0.12), 10.4, 11.55, 0.5, 0.5, P, f=0, kopf=P, fern=False)
    h.dazu("zwerchhaus", 0, 0.45, 3.85, 10.4, 13.05, [(2.15, 1.7, 10.5, 12.5)], "segment", 0.75, 4.2, t=2.3, stoff=P, stein=P, dach="Blech#74777a", ueber=0.3)
    h.dazu("knauf", h.bei(0, 2.15, 2.4), 13.7, 1.0, P)
    Q = [(-0.02, -0.35, 10.2), (5.1, -0.35, 10.2), (4.72, 1.52, 10.75), (-0.02, 1.52, 11.3)]
    Q = [(*h._pkt(2, x, t), y) for x, t, y in Q]
    h.dazu("dachstueck", [(Q[0], Q[1], Q[2]), (Q[0], Q[2], Q[3])], D)
    # Treppenturm mit hohem Maßwerkfenster, davor der Eingang unter dem Ziegelgiebel
    h.dazu("turm", h._pkt(2, 4.25, 7.45), 2.35, 11.35, seiten=16, nach=302.5, reihen=[(4.95, 1.75, 0.76), (7.0, 1.95, 0.76, "rund")], wo=(302.5, 280.0), helm=[(1.0, 0.0), (0.02, 0.05)], helmstoff=D, stoff=P, baender=[(4.65, 0.2, 0.08), (10.95, 0.4, 0.14)], spitze=0.0)
    e1, e2, r1, r2, g1, g2 = [(*h._pkt(2, x, t), y) for x, t, y in ((7.05, 4.65, 11.3), (7.05, 10.25, 11.3), (4.7, 7.45, 13.75), (0.4, 7.45, 13.9), (3.2, 4.65, 11.3), (3.2, 10.25, 11.3))]
    h.dazu("dachstueck", [(e1, e2, r1), (g1, e1, r1), (g1, r1, r2), (e2, g2, r2), (e2, r2, r1)], D)
    E_ = F(7.0, 5.7, 7.0, 8.9)
    h.dazu("steinfeld", F(6.95, 5.7, 6.95, 8.9), [(0.45, 2.75, 0.3, 4.0)], S, 0.02)
    for a, b, X in (((5.6, 5.7), (7.0, 5.7), []), ((7.0, 5.7), (7.0, 8.9), [e(1.6, je={0: dict(art="tuer", ab=0.5, bis=3.5, b=1.5, form="rund", rahmen="Holzbraun")})]), ((7.0, 8.9), (5.6, 8.9), [])):
        h.front(h._pkt(2, *a), h._pkt(2, *b), {**A, "reihen": A["reihen"][:1], "baender": [], "oben": 3.9, "achsen": X})
    G = dreieck(-0.1, 3.3, 1.75)
    h.dazu("giebelwand", E_, G, P, [], y=3.9, first=(1.6, 1.7), tiefe=1.2, kante=0.1, stein=S)
    h.dazu("ortgang", E_, G, 0.65, y=3.95, stoff="Dach#8c3a2c", holz="Holzbraun", seite=0.35, sprengwerk=True)
    satteldach(h, E_, [(-0.45, -0.25), (1.6, 1.8), (3.65, -0.25)], 3.95, 0.0, 2.2, "Dach#8c3a2c")
    h.dazu("treppe", E_, 1.6, 1.7, 0.5, 3, "vor", 0.8, fern=False)
    # Östlicher Flügel: Querfirst mit Walm, kleines Dach über der gerundeten Ecke
    p = lambda *w: [(*h._pkt(2, x, t), y) for x, t, y in w]
    f1, f2, s1, s2, n1, n2 = p((-2.6, 10.0, 13.6), (-10.9, 10.0, 13.4), (-3.4, 13.5, 10.45), (-14.2, 14.05, 10.45), (-14.2, 7.5, 10.45), (-6.4, 7.5, 10.45))
    h.dazu("dachstueck", [(s1, s2, f2), (s1, f2, f1), (s2, n1, f2), (n1, n2, f1), (n1, f1, f2)], D)
    q = p((-11.2, 8.0, 10.45), (-11.3, 6.3, 10.45), (-10.0, 5.1, 10.45), (-8.5, 5.1, 10.45), (-8.4, 8.6, 12.1))
    h.dazu("dachstueck", [(a, b, q[4]) for a, b in zip(q[:3], q[1:4])], D)
    # Gartenseite: Holzbalkone über drei Geschosse, darüber der Fachwerkgiebel
    g = dreieck(-0.15, 7.55, 3.75)
    h.dazu("giebelwand", 11, g, P, [(3.4, 1.5, 0.15, 2.15)], y=10.55, first=(3.7, 3.7), tiefe=4.5, stein=HO, kante=0.1,
           fach=[(0.0, 0.1, 7.4, 0.1, 0.2), (1.2, 1.15, 6.2, 1.15), (2.1, 2.25, 5.3, 2.25), (1.2, 0.1, 2.4, 2.2), (6.2, 0.1, 5.0, 2.2), (2.4, 0.1, 2.4, 2.2), (4.5, 0.1, 4.5, 2.2), (5.4, 0.1, 5.4, 2.0), (3.7, 2.25, 3.7, 3.6), (2.9, 2.25, 3.7, 3.1), (4.5, 2.25, 3.7, 3.1)], holz=HO)
    h.dazu("ortgang", 11, g, 0.5, y=10.6, stoff=D, holz=HO, seite=0.3)
    for y, hoch in ((1.7, 4.2), (6.1, 4.2)):
        h.dazu("laube", 11, 0.6, 5.6, y, 1.6, hoch, 2, "docken", HO, None, pfosten=0.18, buege=0.6, fern=y > 5)
    h.dazu("laube", 11, 0.6, 5.6, 10.45, 1.6, 0.95, 2, "docken", HO, None, pfosten=0.16, buege=0.0)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(1, 3, 4, 5), ohnegiebel=(1, 2, 3, 4, 5), kranz_ohne=(4, 5, 6, 7, 11), tuer=[(E_, 1.6, 0.0)])


@V.haus("kku75", "GNp5", "414_5656")
def kku75(h):
    """Käthe-Kollwitz-Ufer 75. Fotos Käthekollwitzufer75 dresden.JPG (2011) und Käthe-Kollwitz-Ufer 75, Dresden (1444).jpg von Norden. ANNAHME: Ost-, Süd- und Westseite, rechter Teil der Nordseite hinter den Nadelbäumen"""
    P, S, D = "Putz#d9d3c0", "Stein#b3a78c", "Schiefer#5f666e"
    A = stil(P, [(2.4, 0.95, 2.2), (6.7, 0.95, 2.1)], sockel=2.3, stein="Putz#cfc7b0", rahmen="Fensterweiss", b=1.15, sockelstoff=S, baender=[(2.3, 0.16, 0.06)])
    h.traufen({(11, 15): 10.1}, sonst=11.3)
    log = lambda x: offen(x, 2.1, (2.95, 5.55, "korb"), (7.25, 9.85, "korb"))
    h.rundum(A, {0: [e(1.5), e(4.0, je={0: dict(b=0.8)})], 1: [], 2: [log(1.75), e(4.3), e(6.5), e(8.7)], 3: [], 4: [e(1.9), e(4.2), e(6.5)]})
    for y in (2.4, 6.7):
        h.dazu("loggia", 2, 0.45, 3.05, y, y + 3.6, 1.5, [(1.75, 1.2, 0.1, 2.45)], stoff=P)
        h.dazu("steinfeld", 2, [(0.7, 2.8, y + 0.45, y + 0.6)], S, 0.1)
    # Vorbau über dem Eingang mit dunklem Zeltdach
    h.dazu("laube", 0, 2.9, 5.1, 1.5, 1.7, 2.9, 1, None, "Glatt#4c463e", dach=("pult", "Schiefer#4b4a48", 1.1), pfosten=0.2, buege=0.5, kragen=False, unterbau=S)
    h.dazu("treppe", 0, 4.0, 1.7, 1.5, 7, "vor", 1.7)
    # Dachhäuser zur Elbe
    for f, x in ((0, 2.7), (2, 2.4)):
        h.dazu("zwerchhaus", f, x - 1.15, x + 1.15, 11.5, 13.3, [(x - 0.5, 0.8, 11.85, 13.1), (x + 0.5, 0.8, 11.85, 13.1)], "walm", 0.9, 3.4, t=0.9, stoff=D, stein="Glatt#d6d2c6", dach=D, ueber=0.3)
    # Dächer: langer Walm parallel zum Ufer, Walm über dem vortretenden Teil, Flügel zum Garten
    dachkasten(h, 2, -5.4, 17.6, 0.0, 12.35, [(-0.45, 11.3), (6.2, 15.2)], D)
    dachkasten(h, 2, -5.5, 0.4, -0.9, 7.0, [(-0.45, 11.32), (2.95, 14.0)], D)
    dachkasten(h, 2, -5.2, 6.2, 8.0, 20.5, [(-0.45, 11.28), (5.7, 14.7)], D)
    dachkasten(h, 2, 5.8, 8.3, 11.0, 15.8, [(-0.45, 11.27), (1.25, 12.6)], D)
    for f, X in ((2, (4.3, 6.5, 8.7)), (4, (1.9, 4.2, 6.5)), (0, (1.5,))):
        h.dazu("steinfeld", f, [(x - 0.5, x + 0.5, 0.7, 1.65) for x in X], "Glatt#333a3e", 0.03, fern=False)
    h.dazu("kamin", h._pkt(2, 5.6, 5.6), 13.0, 17.0, 1.3, 0.6, "Klinker#8a5244", f=2)
    h.dazu("kamin", h._pkt(2, 12.6, 7.4), 13.0, 16.6, f=2)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(1, 2, 3, 5), ohnegiebel=(1, 2, 3, 5), tuer=[(0, 4.0, 0.0)])


@V.haus("kku98", "BWPd", "414_5656")
def kku98(h):
    """Käthe-Kollwitz-Ufer 98, neuerer Wohnbau. Foto Dresden, Käthe-Kollwitz-Ufer 98, 17.6.2.40-090782.jpg von Nordosten. ANNAHME: übrige Seiten mit denselben Fensterformaten"""
    P, B, HO, D = "Putz#d5d6d4", "Glatt#5d6468", "Glatt#6b4c38", "Blech#8a8f92"
    A = stil(P, [(0.2, 0.75, 1.55), (3.05, 0.45, 1.85), (6.05, 0.45, 1.85)], sockel=0.3, stein=B, rahmen=B, b=2.7, gewaende=None, teilung="drei")
    h.traufen({}, sonst=9.4)
    X = lambda *w: [e(x) for x in w]
    mitte = lambda *w: [e(x, b=b, je={0: AUS}) for x, b in w]
    h.rundum(A, {10: [e(2.85, je={0: dict(b=2.0)})], 2: [e(2.85, je={0: dict(b=2.0)})], 11: [], 1: [], 12: mitte((1.1, 1.2), (3.3, 2.4)), 0: mitte((1.5, 2.4), (3.7, 1.2)),
                 3: X(3.2, 7.9, 12.6), 9: X(3.2, 7.9, 12.6), 4: X(2.8), 6: X(2.4, 7.0), 8: X(2.8), 5: [], 7: []})
    # Geländer vor den bodentiefen Fenstern, dunkle Haustür unter dem gerundeten Vorbau
    for f, w in ((10, (1.5, 4.2)), (2, (1.5, 4.2)), (12, (0.5, 4.6)), (0, (0.2, 4.3))):
        for y in (3.45, 6.45):
            h.dazu("bruestung", [h.bei(f, w[0], -0.06), h.bei(f, w[1], -0.06)], y, "gitter", "Gusseisen", 0.55, pfosten=0.0, fern=False)
    h.dazu("steinfeld", 12, [(0.0, 4.82, 0.3, 2.75)], "Putz#8f9290", 0.02)
    h.dazu("steinfeld", 0, [(0.0, 4.78, 0.3, 2.75)], "Putz#8f9290", 0.02)
    h.dazu("steinfeld", 12, [(3.2, 4.6, 0.3, 2.5)], "Glatt#2d3336", 0.05)
    h.dazu("steinfeld", 0, [(1.0, 2.2, 1.0, 2.3)], "Glatt#2d3336", 0.05)
    # Zurückgesetztes Dachgeschoss aus Holz unter dem weit auskragenden Dach
    V_, H_2 = 10, strecke(h, 10, 20.9, 15.8, 0.0, 15.8)
    zeile = lambda *w: [(x, b, 9.75, 11.75) for x, b in w]
    h.dazu("zwerchhaus", V_, 2.4, 18.5, 9.4, 12.2, zeile((3.9, 1.6), (6.6, 2.0), (9.2, 2.0), (11.8, 2.0), (14.4, 2.0), (17.0, 1.6)), "walm", 1.35, 7.0, t=1.6, stoff=HO, stein=HO, rahmen=B, dach=D, ueber=2.3)
    h.dazu("zwerchhaus", H_2, 2.4, 18.5, 9.4, 12.2, zeile((4.4, 2.0), (8.2, 2.0), (12.6, 2.0), (16.4, 2.0)), "walm", 1.35, 7.4, t=1.4, stoff=HO, stein=HO, rahmen=B, dach=D, ueber=2.3)
    dachkasten(h, 10, 0.0, 20.9, 0.0, 15.8, [(0.0, 9.45), (0.3, 9.46), (0.31, 9.2)], P)
    dachkasten(h, 10, 5.8, 15.2, 15.6, 17.3, [(0.0, 9.3), (0.02, 9.31)], P)
    b_ = [(*h._pkt(10, *w), 9.42) for w in ((5.7, 0.2), (5.7, -0.8), (10.5, -1.5), (15.2, -0.8), (15.2, 0.2))]
    h.dazu("dachstueck", [(b_[0], b_[i], b_[i + 1]) for i in (1, 2, 3)], "Dachbahn")
    G_ = [h._pkt(10, *w) for w in ((5.5, 0.25), (0.25, 0.25), (0.25, 15.5), (5.6, 15.5))], [h._pkt(10, *w) for w in ((15.4, 15.5), (20.6, 15.5), (20.6, 0.25), (15.4, 0.25))]
    for z in G_:
        h.dazu("bruestung", z, 9.4, "gitter", "Gusseisen", 0.85, pfosten=0.0, fern=False)
    # helle Untersicht des Flugdachs, sie steigt von der Holzwand nach außen an
    innen, aussen = [(2.4, 1.6), (18.5, 1.6), (18.5, 14.4), (2.4, 14.4)], [(0.15, -0.65), (20.75, -0.65), (20.75, 16.65), (0.15, 16.65)]

    def untersicht(s):
        for i in range(4):
            q = [(*h.lokal(h._pkt(10, *w)), y) for w, y in ((innen[i], 11.8), (innen[(i + 1) % 4], 11.8), (aussen[(i + 1) % 4], 12.12), (aussen[i], 12.12))]
            flaeche(h.netze[s], "Glatt#b9946c", [v(a, y, b) for a, b, y in q], st(0.5, 0.0), -UP)
    h.untersicht = untersicht
    h.dazu("untersicht")
    h.dazu("kamin", h._pkt(10, 8.4, 7.4), 13.0, 14.6, 0.9, 0.7, HO, f=10, kopf="Blech")
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz=False, saum=False, tuer=[(12, 3.9, 0.0)])


@V.haus("hae1", "JZaL", "414_5656")
def hae1(h):
    """Händelallee 1. Fotos Händelallee 1 Dresden.jpg von Nordwesten und Händelallee 1, Dresden (1759).jpg von Westen. ANNAHME: Süd- und Ostseite, drittes Geschoss des östlichen Teils hinter den Bäumen"""
    P, D = "Putz#bdb596", "Schiefer#565b62"
    A = stil(P, [(1.3, 0.75, 1.95), (5.35, 0.75, 2.05)], sockel=1.2, stein="Putz#c1b99c", rahmen="Fensterweiss", b=1.05, sockelstoff=P, baender=[(4.85, 0.3, 0.12), (4.5, 0.12, 0.05)])
    T = {**A, "reihen": A["reihen"] + [{**A["reihen"][1], "y": 9.3, "br": 0.8, "fh": 1.5}]}
    h.traufen({(4, 14): 10.4}, sonst=12.4)
    dr, gr = {0: dict(dach="gerade"), 1: dict(dach="dreieck")}, {0: dict(dach="gerade"), 1: dict(dach="gerade")}
    F = lambda *w: strecke(h, 4, *w)
    W = F(12.4, 0.0, 12.4, 10.6)
    t3 = lambda *X, **k_: dict(reihen=T["reihen"], achsen=[e(x, **k_) for x in X])
    h.rundum(A, {0: t3(), 1: t3(), 2: t3(0.9, b=0.9), 3: t3(), 4: [e(1.7, je=dict(dr)), e(4.9, je=dict(gr)), e(7.4, je=dict(gr)), e(10.6, je=dict(dr))], (5, 9): "weg", 10: [], 16: t3(1.4, 3.7), 17: t3(2.0, 5.7, 9.2), 15: t3()})
    h.front(*W, {**A, "oben": 10.46, "achsen": [e(6.9, je={0: AUS, 1: dict(dach="gerade")}), e(9.0, je={0: AUS, 1: dict(dach="gerade")})]})
    tafel(h, F(0.45, -0.1, 0.45, 11.4), 0.0, 11.5, 10.2, 12.5, P)
    # Eingangsvorbau an der Händelallee mit Holztür und großem Sprossenfenster
    kasten(h, W, 4.9, 10.5, 1.35, {**A, "reihen": A["reihen"][:1], "baender": []}, 4.75, [e(1.15, je={0: dict(art="tuer", ab=1.3, bis=3.9, b=1.15)}), e(3.8, je={0: dict(b=2.1, br=0.2, fh=2.9, teilung="drei")})], None, P)
    V_ = quer(h, W, 4.9, 10.5, 1.35)
    h.dazu("treppe", V_, 1.15, 1.5, 1.3, 7, "links", 1.0)
    # Dächer: flaches Walmdach mit breiter Gaube zur Elbe, höherer Ostteil
    dachkasten(h, 4, 0.3, 12.4, 0.0, 10.6, [(-0.5, 10.5), (5.3, 12.95)], D)
    dachkasten(h, 4, -4.65, 0.45, -0.1, 11.4, [(-0.45, 12.5), (2.55, 13.9)], D)
    dachkasten(h, 4, -3.4, -0.9, -1.1, 1.2, [(-0.3, 12.45), (1.1, 13.0)], D)
    h.dazu("zwerchhaus", 4, 3.4, 9.6, 10.6, 12.2, [(4.05 + i * 1.22, 0.95, 10.95, 12.0) for i in range(5)], "walm", 0.75, 4.4, t=1.0, stoff="Glatt#cfccbe", stein="Glatt#d8d5c8", dach=D, ueber=0.3)
    h.dazu("zwerchhaus", W, 7.1, 8.8, 10.7, 11.9, [(7.95, 1.1, 10.95, 11.7)], "walm", 0.4, 3.4, t=0.9, stoff="Glatt#cfccbe", stein="Glatt#d8d5c8", dach=D, ueber=0.25)
    h.dazu("kamin", h._pkt(4, 10.0, 3.6), 11.0, 14.6, 1.1, 0.8, D, f=4, kopf=D)
    h.dazu("kamin", h._pkt(4, 9.6, 8.0), 11.2, 14.2, 0.75, 0.6, "Klinker#a5523c", f=4)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1), ohnegiebel=(0, 1), kranz_umriss=True, kranz_dazu=[(10.4, list(W))], tuer=[(V_, 1.15, 0.0)])


@V.haus("goe29", "DwIi", "414_5656")
def goe29(h):
    """Goetheallee 29. Fotos Goetheallee 29 Dresden 1.JPG und Goetheallee 29, Dresden (786).jpg von Südwesten. ANNAHME: Nord- und Ostseite, Fenster der Westseite hinter dem Vorbau"""
    P, HO, D = "Putz#ced0c4", "Schieferschuppen#41352f", "Dach#b4694a"
    A = stil(P, [(1.0, 0.95, 2.0), (4.9, 0.95, 2.0), (8.8, 0.8, 1.5)], sockel=0.8, stein="Putz#c3c4b6", rahmen="Fensterweiss", b=1.15, sockelstoff=P)
    h.traufen({(2, 4): 11.0, (12, 16): 2.9}, sonst=11.9)
    F = lambda *w: strecke(h, 6, *w)
    S_, W = F(0.0, 0.0, 12.0, 0.0), h.f(5)
    rund = dict(form="rund")
    h.rundum(A, {(6, 10): "weg", 5: [e(1.7, je={0: rund, 1: rund, 2: AUS}), e(3.9, je={0: rund, 1: rund, 2: AUS})], 3: [e(1.3, b=0.9), e(3.4, b=0.9)], 2: [], 4: [], 11: [e(2.4, je={0: AUS})], 12: [], 13: [], 14: [e(2.0, b=2.2, teilung="drei")], 15: [], 16: []})
    h.front(*S_, {**A, "oben": 11.96, "achsen": [e(2.9, je={0: rund, 1: rund, 2: AUS}), e(7.15, b=0.95, je={1: AUS, 2: AUS}), e(8.6, b=0.95, je={1: AUS, 2: AUS})]})
    # Verschindeltes Dachgeschoss, darunter der Erker über den gerauteten Feldern
    tafel(h, S_, 2.0, 10.3, 8.9, 11.9, HO, [(3.5, 0.75, 1.0, 2.5), (4.35, 0.75, 1.0, 2.5), (5.95, 0.72, 1.0, 2.5), (6.75, 0.72, 1.0, 2.5), (7.55, 0.72, 1.0, 2.5), (9.05, 0.68, 1.0, 2.5), (9.8, 0.6, 1.0, 2.5)], t=-0.38, stein="Fensterweiss", rahmen="Fensterweiss")
    for x in (2.0, 10.3):
        h.dazu("steinfeld", F(x, 0.0, x, -0.38) if x < 5 else F(x, -0.38, x, 0.0), [(0.0, 0.38, 8.9, 11.9)], HO, 0.01)
    h.dazu("turm", h.bei(S_, 7.9, 0.35), 1.7, 8.0, seiten=8, nach=194, y0=4.05, reihen=[(5.2, 2.05, 0.85)], wo=(194, 149, 239), helm=[(1.12, 0.0), (0.98, 0.35), (0.8, 0.75), (0.76, 0.95)], helmstoff=HO, stoff=HO, stein=HO, spitze=0.0, kragen=0.35)
    for x0, x1 in ((6.1, 6.55), (7.68, 8.07), (9.2, 9.65)):
        K = [(x0, 0.0), (x0, 2.1), (x1, 2.1), (x1, 0.0)]
        h.dazu("giebelwand", S_, K, "Putz#e2d9cc", [], y=1.9, t=-0.06, kante=0.03, ersetzt=False, stein="Putz#e2d9cc", fach=rauten(K, 0.42, 1.4), holz="Glatt#a5483a", balkenbreit=0.07, fern=False)
    h.dazu("steinfeld", S_, [(4.1 + i * 0.3, 4.16 + i * 0.3, 0.9, 4.0) for i in range(6)] + [(4.1, 5.66, 1.1 + i * 0.7, 1.16 + i * 0.7) for i in range(5)], "Glatt#5a3a2c", 0.06, fern=False)
    # Außenwand über dem Anbau
    tafel(h, F(12.0, 4.8, 13.55, 4.8), 0.0, 1.55, 2.8, 12.9, P)
    # Kleiner Anbau mit Ziegeldach und Bogenöffnung an der Ostseite
    h.dazu("knauf", h._pkt(6, 6.5, 3.8), 18.3, 0.7, "Dach#b4694a")
    h.dazu("kamin", h._pkt(6, 4.9, 6.0), 14.5, 19.0, 0.8, 0.6, "Klinker#a5573f", f=6)
    h.dazu("dachgaube", 5, 2.4, 12.4, b=2.6, h=1.1, doppel=True, tief=3.4, t=0.8, stoff=D, stein="Glatt#41352f", giebel=False)
    return dict(dach=D, giebelstoff=P, rueckwand=P)


@V.haus("goe29a", "JUmo", "414_5656")
def goe29a(h):
    """Kleiner Anbau östlich an Goetheallee 29, auf den Fotos des Hauses rechts angeschnitten: heller Putz, Bogenöffnung, Ziegeldach. ANNAHME: Rückseite"""
    P = "Putz#ced0c4"
    A = stil(P, [(0.5, 0.9, 1.6)], sockel=0.4, stein="Putz#c3c4b6", rahmen="Fensterweiss", b=0.9, sockelstoff=P)
    h.rundum(A, {0: [], 1: None, 2: [e(1.4, b=1.3, br=0.3, fh=2.6, form="rund")], 3: [e(2.4)]})
    return dict(dach="Dach#b4694a", giebelstoff=P, rueckwand=P)


@V.haus("goe39", "Hy4z", "414_5656")
def goe39(h):
    """Goetheallee 39. Fotos Goetheallee 39, Dresden (813).jpg und (820).jpg von Südwesten und Südosten. ANNAHME: Nord- und Ostseite, hintere Achsen der Westseite. Die Fahnen vor der Front entfallen"""
    P, S, D = "Putz#dbc3a0", "Putz#d3b993", "Schiefer#363a42"
    A = stil(P, [(1.7, 0.95, 2.25), (6.15, 0.95, 2.1)], sockel=1.5, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff="Stein#a88c62", baender=[(5.85, 0.3, 0.12), (1.5, 0.14, 0.06)])
    h.traufen({(0, 1): 2.5, 13: 2.5, (9, 10): 6.9}, sonst=10.4)
    F = lambda *w: strecke(h, 8, *w)
    M, FL = F(0.0, 0.0, 12.2, 0.0), F(12.2, 0.0, 15.3, 0.0)
    h.rundum(A, {8: "weg", 7: [], 6: [e(1.2, je={0: dict(art="tuer", ab=1.7, bis=4.3, b=1.2)})], 5: [], 4: [], 3: [e(x) for x in (2.2, 5.2, 8.2, 11.0)], 9: [e(1.5, b=1.2), e(3.3, b=1.2)], 10: [], 0: [e(1.8, b=1.6), e(5.4, b=1.6)]})
    h.front(*M, {**A, "oben": 10.46, "achsen": [e(2.4), e(6.1), e(9.8)]})
    h.front(*FL, {**A, "oben": 6.9, "achsen": [e(1.55, b=2.0, br=0.7, fh=2.6, teilung="drei", je={1: AUS})]})
    tafel(h, F(12.2, 0.0, 12.2, 4.8), 0.0, 4.8, 6.9, 10.4, P, [(2.4, 1.1, 0.3, 2.4)])
    h.dazu("altan", [h._pkt(8, *w) for w in ((12.2, 0.0), (15.3, 0.0), (15.3, 4.8), (12.2, 4.8))], 6.95, None, S)
    for w in ((15.05, 0.25), (15.05, 4.5)):
        h.dazu("knauf", h._pkt(8, *w), 7.0, 1.3, S)
    # Lisenen und Putzfelder bis zum Gurtgesims, Segmentgiebel mit Reliefkartusche über der Mitte
    h.dazu("steinfeld", M, [(x - 0.32, x + 0.32, 1.64, 5.85) for x in (0.45, 4.25, 7.95, 11.75)], P, 0.08)
    h.dazu("steinfeld", M, [(x - 0.5, x + 0.5, 0.45, 1.2) for x in (2.4, 6.1, 9.8)], "Glatt#333a3e", 0.03, fern=False)
    h.dazu("steinfeld", M, [(x - 0.75, x + 0.75, 5.2, 5.6) for x in (2.4, 6.1, 9.8)], S, 0.05, fern=False)
    k = 10
    B_ = [(6.1 - 2.1 * math.cos(math.pi * i / k), 1.05 * math.sin(math.pi * i / k)) for i in range(k + 1)]
    h.dazu("giebelwand", M, B_, P, [], y=10.4, first=(6.1, 1.0), tiefe=2.6, stein=S, kante=0.2, t=-0.06)
    h.dazu("steinfeld", M, [(5.0, 7.2, 10.6, 11.0), (5.5, 6.7, 11.0, 11.2)], "Putz#cdb086", 0.13)
    # Eingang im Winkel an der Westseite: Freitreppe und dunkelrotes Vordach
    h.dazu("treppe", 6, 1.2, 1.7, 1.7, 9, "vor", 1.2)
    h.dazu("laube", 6, -0.3, 2.45, 1.7, 1.7, 2.85, 1, None, "Glatt#5a2f2a", dach=("pult", "Blech#6b3a34", 0.6), pfosten=0.12, buege=0.0, kragen=False, unterbau="Stein#a88c62")
    h.dazu("kamin", h._pkt(8, -1.4, 9.2), 11.0, 15.0, 1.0, 0.7, "Klinker#a5573f", f=8)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(3,), ohnegiebel=(3,), kranz_dazu=[(10.4, list(M))], tuer=[(6, 1.2, 0.0)])


@V.haus("goe43", "Dzf5", "414_5656")
def goe43(h):
    """Goetheallee 43, Klinkervilla mit Kuppelturm. Fotos Goetheallee 43 Dresden.JPG und Goetheallee 43, Dresden (823).jpg von Süden. ANNAHME: Nord- und Ostseite"""
    P, S, D = "Klinker#a65a43", "Stein#bfb299", "Dach#b65a3c"
    A = stil(P, [(1.7, 0.9, 2.1), (5.55, 0.95, 1.75)], sockel=1.6, stein=S, rahmen="Fensterweiss", b=1.1, sockelstoff=S, baender=[(1.6, 0.18, 0.06)])
    h.traufen({(3, 5): 6.2}, sonst=9.3)
    F = lambda *w: strecke(h, 0, *w)
    h.rundum(A, {0: [e(1.8), e(4.4), e(7.0)], 1: [e(1.9), e(5.4)], 2: [e(1.55, je={0: AUS})], 3: [e(3.0, b=0.9)], 4: [e(2.7, je={0: dict(art="tuer", ab=1.7, bis=4.75, b=1.5, form="rund"), 1: AUS})], 5: [e(3.4, b=0.9)], (6, 10): "weg", 11: [e(2.0)]})
    klapp(h, 2, (1.55,), 6.5, 8.25, "Glatt#477a6c", 0.86, 0.52)
    # Höherer Teil neben dem Turm mit Drillingsfenster unter flachem Bogen
    O = F(5.55, 7.8, 0.0, 7.8)
    tafel(h, O, 0.0, 5.55, 6.2, 12.0, P, [(1.55, 0.72, 3.2, 4.75), (2.5, 0.95, 3.2, 5.15), (3.45, 0.72, 3.2, 4.75)])
    h.dazu("steinfeld", O, [(0.0, 5.5, 11.6, 11.95), (0.9, 4.1, 9.05, 9.3)], S, 0.09)
    tafel(h, F(5.55, 3.6, 5.55, 7.8), 0.0, 4.2, 9.2, 12.0, P)
    tafel(h, F(0.0, 7.8, 0.0, 3.6), 0.0, 4.2, 9.2, 12.0, P)
    dachkasten(h, 0, 0.0, 5.55, 3.6, 7.8, [(-0.18, 12.0), (0.75, 12.75)], D, D)
    dachkasten(h, 0, 0.0, 8.7, 0.0, 7.8, [(-0.45, 9.25), (0.5, 9.95), (3.9, 14.9)], D)
    # Achteckiger Turm mit gebauchter Ziegelhaube und Wetterfahne
    m = h._pkt(0, -0.35, 5.95)
    h.dazu("turm", m, 1.95, 12.1, seiten=8, nach=29, reihen=[(2.7, 1.9, 0.6), (6.6, 1.7, 0.6), (9.6, 1.4, 0.55)], wo=(119, 74), stoff=P, stein=S, helmstoff=D, helm=[(1.1, 0.0), (1.0, 0.12), (1.09, 0.45), (1.1, 0.8), (0.98, 1.15), (0.7, 1.42), (0.3, 1.58), (0.07, 1.68), (0.03, 2.0)],
           baender=[(1.6, 0.2, 0.06), (5.2, 0.3, 0.05), (6.4, 0.22, 0.04), (7.4, 0.22, 0.04), (8.4, 0.22, 0.04), (9.4, 0.22, 0.04), (10.4, 0.22, 0.04), (11.7, 0.4, 0.1)], spitze=1.9)
    # Portalvorbau: geschweifter Giebel mit Muschelkartusche, Bogenportal, Freitreppe
    L = h.lang(4)
    K = schweif(L / 2, [(L / 2, 0.0), (L / 2, 0.35), (L / 2 - 0.55, 0.75, -0.12), (1.3, 1.45, -0.25), (1.12, 2.0, -0.05), (0.7, 2.75, 0.16), (0.0, 3.05, 0.1)])
    h.dazu("giebelwand", 4, K, P, [], y=6.2, first=(L / 2, 2.6), tiefe=4.5, stein=S, kante=0.24, kappe=((L / 2, 3.05, "kugel"),))
    h.dazu("steinfeld", 4, [(L / 2 - w, L / 2 + w, a, b) for w, a, b in ((0.42, 8.45, 8.7), (0.58, 8.0, 8.45), (0.46, 7.7, 8.0), (0.3, 7.35, 7.7), (0.16, 7.05, 7.35), (0.22, 4.95, 5.45))], S, 0.1)
    h.dazu("steinfeld", 4, [(1.55, 1.95, 1.6, 4.3), (L - 1.95, L - 1.55, 1.6, 4.3)], S, 0.12)
    h.dazu("eckquader", stoff=S)
    satteldach(h, 4, [(-0.3, -0.15), (L / 2, 2.75), (L + 0.3, -0.15)], 6.25, 0.25, 6.2, D)
    h.dazu("treppe", 4, L / 2, 1.9, 1.7, 9, "vor", 0.7, gelaender="Gusseisen")
    # Schornstein mit Werksteinquadern an der Südfront, zweiter dahinter
    c = h._pkt(0, 5.75, 7.7)
    h.dazu("kamin", c, 5.5, 14.6, 0.95, 0.8, P, f=0, kopf=S)
    for i in range(5):
        h.dazu("kamin", c, 6.4 + i * 1.7, 6.75 + i * 1.7, 1.02, 0.87, S, f=0, kopf=S, fern=False)
    h.dazu("turm", c, 0.36, 15.7, seiten=8, y0=14.7, reihen=[], helm=[(1.3, 0.0), (0.9, 0.4), (0.4, 0.8), (0.05, 1.0)], stoff=S, helmstoff=S, spitze=0.0, kragen=0.05, fern=False)
    h.dazu("kamin", h._pkt(0, 6.6, 5.0), 11.0, 15.2, 0.8, 0.7, D, f=0, kopf=D)
    # Gartenlaube an der Ostseite
    h.dazu("laube", 5, 0.6, 5.2, 1.5, 2.2, 3.1, 2, "docken", "Glatt#5b3a30", dach=("pult", D, 0.7), pfosten=0.22, buege=0.6, kragen=False, unterbau=P)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1, 2), ohnegiebel=(0, 1, 2), kranz_umriss=True, kranz_ohne=(3, 4, 5, 6, 7, 8, 9, 10), tuer=[(4, L / 2, 0.0)])


@V.haus("goe43a", "IkMb", "414_5656")
def goe43a(h):
    """Neuer Anbau westlich an Goetheallee 43: Glasfassade, davor Metalllamellen. Fotos wie Goetheallee 43. ANNAHME: West- und Nordseite"""
    P, B, G = "Putz#b4beb2", "Glatt#cfd4d2", "Glatt#2b363b"
    A = stil(P, [(1.4, 0.15, 3.6)], sockel=1.3, stein=B, rahmen=B, b=1.7, gewaende=None, sockelstoff=P)
    h.traufen({}, sonst=5.85)
    L = h.lang(2)
    h.rundum(A, {0: [e(x) for x in (1.6, 3.8, 6.0, 8.2)], 1: [e(x) for x in (1.8, 4.2, 6.6, 9.0, 11.2)], 2: [e(x) for x in (1.2, 3.3, 5.4, 7.5, 10.4, 12.6)], 3: [e(1.5), e(3.6)], 4: None, 5: None})
    # waagerechte Lamellen auf Stützen vor dem linken Teil der Straßenseite
    h.dazu("steinfeld", 2, [(0.0, 9.2, 1.5 + i * 0.2, 1.57 + i * 0.2) for i in range(21)], "Blech#a7adac", 0.3, fern=False)
    h.dazu("steinfeld", 2, [(x, x + 0.08, 1.4, 5.7) for x in (0.02, 3.0, 6.1, 9.1)], "Blech#8f9696", 0.24)
    h.dazu("steinfeld", 2, [(0.0, L, 5.35, 5.85)], "Blech#b4bab8", 0.08)
    h.dazu("steinfeld", 2, [(1.0, 2.6, 0.35, 1.05), (4.6, 6.2, 0.35, 1.05)], G, 0.03)
    dachkasten(h, 2, 0.0, L, 0.0, 12.4, [(-0.06, 5.86), (-0.06, 6.05), (0.3, 6.06), (0.31, 5.8)], "Blech#b4bab8")
    return dict(dach="Dachbahn", giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), kranz=False, saum=False)


@V.haus("goe30", "CkgA", "414_5656")
def goe30(h):
    """Goetheallee 30. Fotos Goetheallee 30, Dresden (929).jpg und Goetheallee 30 Dresden 2022-03-09 1.jpg von Norden und Nordosten. ANNAHME: Süd- und Westseite"""
    P, L_, D = "Putz#d6caa3", "Glatt#33291f", "Dach#7f5b4c"
    A = stil(P, [(0.7, 0.9, 1.5), (4.5, 0.95, 1.3)], sockel=0.5, stein="Putz#d6caa3", rahmen="Fensterweiss", b=1.1, sockelstoff="Stein#968c78", gewaende=None)
    h.traufen({(3, 7): 5.0, (8, 9): 4.3}, sonst=7.35)
    F = lambda *w: strecke(h, 0, *w)
    N = F(0.0, 1.5, 11.2, 1.5)
    h.rundum(A, {(0, 2): "weg", 3: [], 4: [], 5: [e(1.5, b=1.8, teilung="drei")], 6: [], 7: "weg", 8: [e(2.5, b=1.8, teilung="drei")], 9: [], 10: [e(1.6), e(4.4)], 11: "weg"})
    h.front(*F(0.0, 11.0, 0.0, 1.5), {**A, "oben": 7.41, "achsen": [e(2.2, je={0: dict(b=1.4)}), e(6.0)]})
    band_ = [(1.15 + i * 1.55, 0.62) for i in range(5)]
    h.front(*N, {**A, "oben": 7.41, "achsen": [e(x, b=b, je={0: AUS, 1: dict(br=1.45, fh=0.95)}) for x, b in band_]})
    k = [0.35] + [w for x, b in band_ for w in (x - b / 2, x + b / 2)] + [7.8]
    h.dazu("steinfeld", N, [(a + 0.04, c - 0.04, 5.9, 6.95) for a, c in zip(k[::2], k[1::2])], L_, 0.06)
    h.front(*F(11.2, 1.5, 11.2, 11.0), {**A, "oben": 7.41, "achsen": [e(5.6), e(8.0)]})
    h.front(*F(11.2, 11.0, 11.2, 13.2), {**A, "reihen": A["reihen"][:1], "oben": 4.36, "achsen": []})
    tafel(h, F(11.2, 11.0, 6.0, 11.0), 0.0, 5.2, 4.0, 7.4, P, [(2.6, 1.1, 2.0, 3.0)])
    # Eingeschossiger Vorbau mit Pultdach zur Straße
    V_ = F(0.0, 0.0, 8.0, 0.0)
    for w, X in ((F(0.0, 1.5, 0.0, 0.0), []), (V_, [e(1.5, b=1.2, je={0: dict(br=1.2, fh=0.95)}), e(5.2, je={0: dict(art="tuer", ab=0.6, bis=2.8, b=1.1)})]), (F(8.0, 0.0, 8.0, 1.5), [])):
        h.front(*w, {**A, "reihen": A["reihen"][:1], "oben": 4.6, "achsen": X})
    a, b, c, d_ = [(*h._pkt(0, x, t), y) for x, t, y in ((-0.25, -0.35, 4.55), (8.25, -0.35, 4.55), (8.25, 1.5, 5.65), (-0.25, 1.5, 5.65))]
    h.dazu("dachstueck", [(a, b, c), (a, c, d_)], D)
    for x in (0.0, 8.0):
        G_ = F(x, 1.5, x, 0.0) if x < 1 else F(x, 0.0, x, 1.5)
        tafel(h, G_, 0.0, 1.5, 4.5, 5.0, P)
    h.dazu("treppe", V_, 5.2, 1.5, 0.6, 3, "vor", 0.8, fern=False)
    dachkasten(h, 0, 0.0, 11.2, 1.5, 11.0, [(-0.55, 7.3), (4.7, 11.6)], D)
    dachkasten(h, 0, 11.0, 12.5, 2.5, 5.5, [(-0.12, 5.0), (-0.12, 5.15), (0.2, 5.16)], "Blech", "Dachbahn")
    h.dazu("kamin", h._pkt(0, 3.6, 4.6), 9.5, 13.1, 0.9, 0.6, "Klinker#8a5646", f=0)
    h.dazu("kamin", h._pkt(0, 7.0, 5.0), 10.0, 13.2, 0.6, 0.5, "Klinker#8a5646", f=0)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(0, 1), ohnegiebel=(0, 1), kranz_ohne=tuple(range(12)), kranz_dazu=[(7.35, [h._pkt(0, *w) for w in ((5.9, 11.0), (0.0, 11.0), (0.0, 1.5), (11.2, 1.5), (11.2, 11.0), (5.9, 11.0))])], tuer=[(V_, 5.2, 0.0)])


@V.haus("vog8", "HnSd", "414_5656")
def vog8(h):
    """Anbau der Tennishalle am Vogesenweg. Das LoD2 führt ihn mit 20 m Höhe, auf dem Luftbild ist er niedriger als die Halle daneben und wirft keinen Turmschatten. ANNAHME: Putz, zwei Fenster, flaches Ziegeldach"""
    P = "Putz#cfc8b6"
    A = stil(P, [(0.3, 1.0, 1.4)], sockel=0.3, stein=P, rahmen="Fensterweiss", b=1.1, gewaende=None)
    h.traufen({}, sonst=3.9)
    h.rundum(A, {0: [e(1.7)], 1: [e(1.8), e(4.4)], 2: [e(1.7)], 3: []})
    dachkasten(h, 0, 0.0, h.lang(0), 0.0, h.lang(1), [(-0.3, 3.9), (1.75, 4.9)], "Dach#8f5a46")
    return dict(dach="Dach#8f5a46", giebelstoff=P, rueckwand=P, ohnedach=(0,), ohnegiebel=(0,), teiltraufe={0: 3.9})


@V.haus("goe28a", "Ewir", "414_5656")
def goe28a(h):
    """Goetheallee 28a, Stadtvilla von 1995. Kein Foto gefunden. Nach Luftbild und Karte: rotes Zeltdach mit hellem Blech auf der Spitze, je Seite eine breite und zwei schmale Gauben, Rundvorbau zur Straße. ANNAHME: alle Fenster und der Putzton"""
    P, S, D = "Putz#d9cba6", "Putz#e6dfcc", "Dach#a5634a"
    A = stil(P, [(0.95, 0.8, 1.6), (3.85, 0.8, 1.6), (6.75, 0.8, 1.6)], sockel=0.7, stein=S, rahmen="Fensterweiss", b=1.15, sockelstoff="Putz#a9a294")
    h.traufen({(6, 8): 9.2}, sonst=10.0)
    schmal = lambda x: [e(x, b=0.62)]
    h.rundum(A, {0: [e(0.84, b=1.0)], 1: schmal(0.49), 2: schmal(0.47), 12: schmal(0.47), 13: schmal(0.5), 3: [e(1.8), e(4.7)], 11: [e(1.95), e(4.85)], 4: [e(x) for x in (1.9, 5.4, 8.8, 12.3)],
                 10: [e(x) for x in (1.9, 5.4, 8.8, 12.3)], 5: [e(1.5), e(3.9)], 9: [e(1.4), e(3.8)], 7: [e(1.6, b=1.5, je={2: dict(fh=1.3)}), e(4.3, b=1.5, je={2: dict(fh=1.3)})], 6: [], 8: []})
    q = lambda x, t, y: (*h._pkt(10, x, t), y)
    a, b, c, d_, s = q(4.6, 5.3, 15.3), q(9.6, 5.3, 15.3), q(9.6, 11.0, 15.3), q(4.6, 11.0, 15.3), q(7.1, 8.15, 18.05)
    h.dazu("dachstueck", [(a, b, s), (b, c, s), (c, d_, s), (d_, a, s)], "Blech")
    F = (h.f(11)[0], h.f(3)[1])                                       # Dach über dem Rundvorbau, im LoD2 fällt es unter die Traufe
    erkerdach(h, [h.f(12)[0], h.f(12)[1], h.f(13)[1], h.f(0)[1], h.f(1)[1], h.f(2)[1]], [h._pkt(F, x, 1.0) for x in (7.0, 7.4, 7.9, 8.5, 9.0, 9.4)], 10.0, 11.15, D, 0.3)
    for f, L in ((F, 16.4), (10, 14.2), (4, 14.2), ((h.f(5)[0], h.f(9)[1]), 16.4)):
        for x, b_ in ((3.85, 1.2), (L / 2, 2.8), (L - 3.85, 1.2)):
            h.dazu("dachgaube", f, x, 11.6, b=b_, h=1.35, doppel=b_ > 2, tief=2.4, t=1.5, stoff=D, stein=S, rahmen="Fensterweiss", giebel=False)
    return dict(dach=D, giebelstoff=P, rueckwand=P, dachloch=[(F, 6.6, 9.8, 0.0)])


@V.haus("ber14", "EdRl", "416_5656")
def ber14(h):
    """Berggartenstraße 14. Fotos Berggartenstraße 14 Dresden 2021-04-09 1.jpg von Osten, 2.jpg von Nordosten, 3.jpg von Norden. Der Efeu an der Nordecke ist weggelassen. ANNAHME: Gartenseite im Südwesten, Erdgeschoss der Nordwestseite"""
    P, W, D, GR, HZ = "Putz#b3863f", "Glatt#e4e0d4", "Dach#87503f", "Glatt#1f4a3c", "Glatt#a47a3a"
    A = stil(P, [(0.95, 0.95, 1.45), (3.85, 0.72, 1.5)], sockel=0.75, stein=W, rahmen="Fensterweiss", b=0.95, sockelstoff="Putz#9a8a70")
    h.traufen({}, sonst=5.8)
    F = (h.f(13)[0], h.f(3)[1])
    q = lambda x, t: h._pkt(F, x, t)
    klein, aus = dict(br=0.72, fh=0.65, b=1.2), dict(art="-")
    h.rundum(A, {0: "weg", 1: "weg", 2: "weg", 14: "weg", 15: "weg", 13: [e(2.2, je={1: klein})], 3: [e(2.0, je={1: klein})], 12: dict(oben=4.4, achsen=[e(3.2), e(5.5)]),
                 4: "weg", 5: [e(1.75, je={1: klein})], 6: [], 7: [e(1.0, je={1: klein})], 8: [], 9: [e(1.0, je={1: klein})], 10: [e(1.6, je={1: klein})], 11: [e(1.3, je={1: klein}), e(3.1, je={1: klein})]})
    NW, FL = (h.f(4)[0], h.bei(4, 8.87)), (h.bei(4, 8.87), h.f(4)[1])
    h.front(*NW, {**A, "reihen": A["reihen"][:1], "oben": 4.4, "achsen": [e(3.45), e(5.0), e(7.2, b=0.8)]})
    h.front(*FL, {**A, "oben": 5.86, "achsen": [e(1.3, b=0.7, je={0: aus, 1: dict(br=0.72, fh=0.65)})]})
    for f, B, X in ((12, 8.9, [(1.85, 0.95, 0.2, 1.72), (3.2, 0.95, 0.2, 1.72), (5.5, 0.95, 0.2, 1.72)]), (NW, 8.87, [(3.45, 0.95, 0.2, 1.72), (5.0, 0.95, 0.2, 1.72), (7.2, 0.8, 0.2, 1.72), (4.3, 0.6, 2.75, 3.4)])):
        h.dazu("giebelwand", f, [(0.0, 0.0), (0.0, 1.55), (B / 2, 4.6), (B, 1.55), (B, 0.0)], P, X, y=4.4, stein=W, rahmen="Fensterweiss", kante=0.02, dicke=0.3, abdeckung=P)
    # Mittelgiebel, vier Handbreit vor der Front
    G = (q(4.3, -0.4), q(9.0, -0.4))
    for w in ((q(4.3, 0.9), G[0]), (G[1], q(9.0, 0.9))):
        h.front(*w, {**A, "oben": 6.45, "achsen": []})
    h.front(*G, {**A, "oben": 6.45, "achsen": [e(1.45, je={0: aus}), e(3.4, b=0.95, je={0: aus, 1: dict(br=0.05, fh=2.17)})]})
    h.dazu("giebelwand", G, [(0.0, 0.0), (0.0, 0.1), (2.35, 2.65), (4.7, 0.1), (4.7, 0.0)], P, [(2.25, 0.55, 0.95, 1.65)], y=6.4, stein=W, rahmen="Fensterweiss", kante=0.03, ersetzt=False, abdeckung=P)
    KD = [(-0.45, -0.1), (0.3, 0.55), (2.35, 2.78), (4.4, 0.55), (5.15, -0.1)]
    satteldach(h, G, KD, 6.4, -0.1, 5.0, D)
    h.dazu("ortgang", G, KD, 0.25, y=6.4, stoff=D, holz=HZ, brett=0.2, seite=0.02, tief=0.1, dick=0.1)
    # Verglaste Veranda mit Balkon
    V_ = (q(4.6, -1.95), q(9.0, -1.95))
    L_, R_ = (q(4.6, -0.4), V_[0]), (V_[1], q(9.0, -0.4))
    glasfront(h, V_, 0.75, 3.7, 4, W, [(1.75, 3.1)], "Fensterweiss", W)
    glasfront(h, L_, 0.75, 3.7, 1, W, [(1.75, 3.1)], "Fensterweiss", W)
    h.front(*R_, {**stil(W, [(0.75, 0.0, 2.1)], sockel=0.75, stein=W, rahmen="Fensterweiss", b=0.95, sockelstoff=W), "oben": 3.7, "achsen": [e(0.78, art="tuer")]})
    h.dazu("treppe", R_, 0.78, 1.2, 0.75, 4, "vor", 0.0, "Stein#a5a097")
    h.dazu("altan", [L_[0], *V_, R_[1]], 3.72, "brett", W, vor_=0.2, boden="Dachbahn")
    for f, ax, y0, y1 in ((G, (1.45, 3.4), 4.55, 6.1), (13, (2.2,), 1.9, 3.35), (3, (2.0,), 1.9, 3.35), (12, (1.85, 3.2, 5.5), 4.55, 6.1), (12, (3.2, 5.5), 1.9, 3.35), (4, (3.45, 5.0), 4.55, 6.1), (4, (3.45, 5.0), 1.9, 3.35)):
        klapp(h, f, ax, y0, y1, GR, 0.76 if f == 12 or f == 4 else 0.82, 0.38 if f == 12 or f == 4 else 0.42)
    h.dazu("steinfeld", 12, [(x - 0.17, x + 0.17, 7.15, 7.85) for x in (4.15, 4.75)], "Fensterdunkel", 0.02, fern=False)
    h.dazu("ortgang", 12, [(0.0, 5.95), (4.45, 9.02), (8.9, 5.95)], 0.22, y=0.03, stoff=D, holz=HZ, brett=0.2, seite=0.35, dick=0.1)
    h.dazu("ortgang", 4, [(0.0, 5.95), (4.45, 9.02), (8.85, 5.95)], 0.22, y=0.03, stoff=D, holz=HZ, brett=0.2, seite=0.35, dick=0.1)
    h.dazu("ueberstand", 0.35, 0.55, HZ, D, None)
    h.dazu("kamin", q(3.6, 5.0), 8.4, 9.9, 0.75, 0.5, "Klinker#8a4a38", f=F)
    return dict(dach=D, giebelstoff=P, rueckwand=P, ohnedach=(2,), ohnegiebel=(2,), kranz=False, kranz_umriss=True, kranz_ohne=(0, 1, 2, 4, 5, 6, 7, 8, 9, 12, 14, 15), kranz_dazu=[(5.8, [h.bei(4, 8.9), h.f(4)[1]])])


if __name__ == "__main__":
    V.lauf()
