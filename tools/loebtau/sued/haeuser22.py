"""Häuser an Reisewitzer und Tharandter Straße nach einer Fotoreihe von 2022 -> godot/assets/models/loebtau/sued/bau_*.glb

  blender -b -P tools/loebtau/sued/haeuser22.py [-- name ...]

bau_rw78: Reisewitzer Straße 78, Ecke Mohorner Straße. bau_rw80: Bürohaus Reisewitzer Straße 80 mit Imbiss und Halle an der Mohorner Straße.
bau_rw72, bau_rw68 und bau_rw5: Reisewitzer Straße 72, 68 und 5. bau_th74: Tharandter Straße 74, Ecke Altfrankener Straße. bau_th13: Tharandter Straße 13.
Umrisse aus den Hausumringen, Höhen aus dem DOM1 vom 30.11.2024. Die Straßenfronten sind aus Fotos bei Wikimedia Commons (Juni 2022, nur angesehen, Quellen in
LICENSES.md) entzerrt; die Kameras passen auf 0 bis 4 Bildpunkte zu Umriss und Höhen. Ohne Firmennamen, Schilder bleiben leer.
ANNAHME: Hofseiten, soweit sie im Luftbild nicht zu erkennen sind, Südseite des Bürohauses, Südseite der Halle, Türen in den Loggien.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import knoten  # noqa: E402
import schule12  # noqa: E402
from knoten import NULL, L, Front, attika, box, build, deckel, dreiecke, flaeche, gelaender, innen, mantel, mat  # noqa: E402

bauten, MODELLE = knoten.bauten, {}
Haus = schule12.Haus


def stoffe():
    knoten.stoffe()
    mat("SuedKlinkerhell", "#b7a88f", 0.9)
    mat("SuedOrange", "#b5784a", 0.92)
    mat("SuedFeldgrau", "#b3b2b0", 0.92)
    mat("SuedProfilglas", "#6f7a72", 0.45)
    mat("SuedProfilfuge", "#535c56", 0.5)
    mat("SuedBetonband", "#8b8371", 0.95)
    mat("SuedBruestglas", "#8b9ba0", 0.2)
    mat("SuedKlinkerocker", "#9a7450", 0.9)
    mat("SuedPutzwarm", "#cfc6b9", 0.92)
    mat("SuedEgtaupe", "#8d8577", 0.9)
    schule12.stoffe()
    mat("Biberschwanz", "#8a4a34", 0.85)
    mat("Gelaenderglas", "#9fb8b0", 0.12)
    mat("SuedGelbputz", "#cfa04f", 0.92)
    mat("SuedCremeputz", "#d5cab0", 0.92)
    mat("SuedOckersockel", "#a88240", 0.92)
    mat("SuedKupferbraun", "#5b4a3f", 0.6, 0.2)
    mat("SuedPutzgruen", "#c9cfc0", 0.92)
    mat("SuedGruenputz", "#8b9b78", 0.92)
    mat("SuedHolzgruen", "#33443a", 0.7)
    mat("SuedHolzhell", "#a08d68", 0.75)
    mat("SuedTuergruen", "#1f4a35", 0.5)
    mat("SuedBlau", "#2b479a", 0.5)
    mat("SuedBlaupaneel", "#5a79ad", 0.25)
    mat("SuedGranit", "#8b8c8b", 0.8)
    mat("SuedZinkblech", "#6f7a80", 0.5, 0.3)
    mat("SuedJalousie", "#b3b2ae", 0.7)
    mat("SuedLila", "#bcbbc6", 0.92)


def modell(fn):
    MODELLE[fn.__name__] = fn
    return fn


def unten(h, r, hoehe, m):
    """Untersicht eines Überstands"""
    for d in dreiecke(r):
        h.eben([(x, z, hoehe) for x, z in d], m, (0, 0, -1))


def attika_innen(h, r, u, o, m, d=0.26):
    """Innenseiten einer Brüstung über dem Dach, sonst sieht man von oben hindurch"""
    r = innen(r, d)
    for i, a in enumerate(r):
        f = h.front(r[(i + 1) % len(r)], a)
        f.feld(0.0, f.l, u, o, 0.0, m, innen=True)
        f.fertig()


def krone(h, r, hoehe, breit, m):
    """Oberseite einer Brüstung entlang des Umrisses"""
    aussen, drin = innen(r, 0.0), innen(r, breit)
    for i in range(len(aussen)):
        j = (i + 1) % len(aussen)
        h.eben([(*aussen[i], hoehe), (*aussen[j], hoehe), (*drin[j], hoehe), (*drin[i], hoehe)], m)


def nische(f, a, b, u, o, tief, m, tuer=None, glas=True, bruestung=1.0):
    """Loggia mit verputzten Wangen, Tür an der Rückwand und Glasbrüstung; tuer: (Anfang, Ende) als Anteil der Breite"""
    f.laibung(a, b, u, o, tief, m)
    f.feld(a, b, u, o, -tief, m)
    if tuer:
        c, d = (a + (b - a) * t for t in tuer)
        f.kasten(c - 0.06, d + 0.06, u + 0.02, o - 0.24, -tief - 0.01, -tief + 0.05, "SuedAnthrazit")
        f.feld(c, d, u + 0.08, o - 0.3, -tief + 0.056, "GlasHaus", True)
    if bruestung:
        f.kasten(a, b, u, u + bruestung, -0.12, -0.09, "Gelaenderglas" if glas else "SuedAnthrazit", True)
        f.kasten(a, b, u + bruestung, u + bruestung + 0.04, -0.13, -0.08, "SuedAnthrazit", True)


def staebe(f, a, b, h, hoch=1.0, y=-0.06, schritt=0.22, m="SuedAnthrazit"):
    """Stabgeländer: Ober- und Untergurt, flache Stäbe (nur Vorder- und Rückseite)"""
    for v in (0.05, hoch):
        f.kasten(a, b, h + v - 0.025, h + v + 0.025, y - 0.03, y + 0.03, m, True)
    n = max(1, round((b - a) / schritt))
    for i in range(n + 1):
        c = a + (b - a) * i / n
        f.feld(c - 0.02, c + 0.02, h + 0.05, h + hoch, y, m)
        f.feld(c - 0.02, c + 0.02, h + 0.05, h + hoch, y - 0.004, m, innen=True)


def stahlbalkon(f, a, b, h, tief, hoch=1.05):
    """Vorgestellter Balkon mit dünner Platte und Stabgeländer an drei Seiten"""
    f.kasten(a, b, h - 0.14, h, 0.0, tief, "Beton", True)
    staebe(f, a, b, h, hoch, tief - 0.03, 0.13)
    for s in (a, b):
        for v in (0.05, hoch):
            f.kasten(s - 0.02, s + 0.02, h + v - 0.02, h + v + 0.02, 0.0, tief, "SuedAnthrazit", True)
        for i in range(1, 9):
            y = tief * i / 9
            f.kasten(s - 0.01, s + 0.01, h + 0.05, h + hoch, y - 0.015, y + 0.015, "SuedAnthrazit", True)


# ------------------------------------------------------------------ Reisewitzer Straße 78
R78 = {"SO": (-2014.21, 1677.86), "SW": (-2041.29, 1675.48), "NW": (-2040.27, 1663.93), "I": (-2028.32, 1664.98), "BW": (-2028.58, 1654.37), "BO": (-2014.07, 1653.95),
       "B1": (-2013.5, 1664.3), "F1": (-2014.6, 1664.35), "F2": (-2014.6, 1667.72), "NO": (-2013.52, 1667.8)}


@modell
def bau_rw78():
    """Reisewitzer Straße 78: heller Klinker, sechs Achsen Loggien zur Mohorner Straße, dunkles Staffelgeschoss unter weit ausladendem Flachdach, zurückgesetztes Erdgeschoss"""
    h, q = Haus("bau_rw78"), R78
    s, ort, K = h.s, h.ort, "SuedKlinkerhell"
    BO, U, O, D0, D1 = 15.3, 18.72, 27.96, 30.35, 30.9
    ober = [(19.42, 21.5), (22.18, 24.24), (24.95, 27.04)]
    # Südfront zur Mohorner Straße, s ab der Südwestecke
    f = h.front(q["SW"], q["SO"])
    log = [(a, a + 2.76, u, o) for a in (1.2, 5.35, 9.52, 13.72, 17.88, 22.03) for u, o in ober]
    f.wand(0.0, f.l, U, O, log, K)
    for a, b, u, o in log:
        nische(f, a, b, u, o, 1.6, "SuedPutzhell", (0.62, 0.95))
        f.kasten(a - 0.03, b + 0.03, u - 0.07, u, -0.02, 0.05, "SuedAnthrazit")
    staebe(f, 0.0, f.l, O + 0.02, 0.95)
    f.kasten(0.0, f.l, O - 0.02, O + 0.06, -0.3, 0.03, "SuedAnthrazit", True)
    # Erdgeschoss 1,5 m dahinter: Lamellen im Westen, Glas im Osten
    f.lamellen(4.2, 17.0, 16.0, U, -1.5, 0.18, "SuedLamelle")
    f.feld(4.2, f.l - 1.2, BO, 16.1, -1.5, "SuedGrausockel")
    f.feld(17.0, f.l - 1.2, 16.1, U, -1.6, "GlasHaus", True)
    for i in range(9):
        c = 17.0 + (f.l - 1.3 - 17.0) * i / 8
        f.kasten(c - 0.05, c + 0.05, 16.1, U, -1.62, -1.48, "SuedAnthrazit")
    f.kasten(17.0, f.l - 1.2, U - 0.3, U, -1.62, -1.46, "SuedAnthrazit")
    flaeche(f.g, [(-4.2, -1.5, BO), (-4.2, -1.5, U), (-4.2, -10.0, U), (-4.2, -10.0, BO)][::-1], "SuedPutzhell")
    f.fertig()
    # Ostfront zur Reisewitzer Straße: südlicher Teil
    f = h.front(q["SO"], q["NO"])
    fen = [(3.65, 6.38, u, o) for u, o in ober]
    f.wand(0.0, f.l, U, O, fen, K)
    for a, b, u, o in fen:
        f.fenster(a + 0.62, b, u, o, K, 0.16, 2, (), "SuedAnthrazit", 0.07, leibung=False)
        f.laibung(a, b, u, o, 0.16, K)
        f.kasten(a, a + 0.62, u, o, -0.16, -0.04, "SuedAnthrazit")
        f.kasten(a + 0.62, b, u + 0.02, u + 0.9, -0.08, -0.06, "SuedBruestglas", True)
        f.kasten(a - 0.03, b + 0.03, u - 0.07, u, -0.02, 0.05, "SuedAnthrazit")
    staebe(f, 0.0, f.l, O + 0.02, 0.95)
    f.kasten(0.0, f.l, O - 0.02, O + 0.06, -0.3, 0.03, "SuedAnthrazit", True)
    f.feld(1.2, f.l, BO, 16.1, -1.2, "SuedGrausockel")
    f.feld(1.2, f.l, 16.1, U, -1.25, "GlasHaus", True)
    for i in range(7):
        c = 1.25 + (f.l - 1.3) * i / 6
        f.kasten(c - 0.05, c + 0.05, 16.1, U, -1.27, -1.13, "SuedAnthrazit")
    f.fertig()
    unten(h, [q["SW"], q["SO"], q["NO"], (-2028.0, 1666.6), q["I"], q["NW"]], U, "SuedPutzhell")
    # Fuge zwischen beiden Teilen
    for a, b in ((q["NO"], q["F2"]), (q["F2"], q["F1"]), (q["F1"], q["B1"])):
        f = h.front(a, b)
        f.feld(0.0, f.l, U if a is q["NO"] else BO, O, 0.0, K if a is not q["F2"] else "SuedAnthrazit")
        if a is q["F2"]:
            f.kasten(0.9, 2.4, 15.7, 18.2, 0.0, 0.05, "SuedRahmen")
            f.feld(1.0, 2.3, 15.75, 18.1, 0.055, "GlasHaus", True)
            for u, o in ober:
                f.feld(0.8, 2.6, u, o, 0.01, "GlasHaus", True)
        f.fertig()
    # nördlicher Teil: Klinker bis zum Boden
    f = h.front(q["B1"], q["BO"])
    reihen = [(16.4, 18.75)] + ober
    fen = [(a, b, u, o) for a, b in ((0.75, 3.05), (4.85, 7.4)) for u, o in reihen]
    f.wand(0.0, f.l, BO, O, fen, K)
    for i, (a, b, u, o) in enumerate(fen):
        f.laibung(a, b, u, o, 0.16, K)
        c = a + 0.6
        f.kasten(a, c, u, o, -0.16, -0.04, "SuedAnthrazit")
        f.fenster(c, b, u, o, K, 0.16, 2, (), "SuedAnthrazit", 0.07, leibung=False)
        f.kasten(c, b, u + 0.02, u + 0.9, -0.08, -0.06, "SuedBruestglas", True)
    staebe(f, 0.0, f.l, O + 0.02, 0.95)
    f.fertig()
    # Nordseite, im Luftbild zwei Gruppen breiter Fenster; Westseiten: ANNAHME
    f = h.front(q["BO"], q["BW"])
    fen = [(a, a + 3.0, u, o) for a in (1.9, 7.8) for u, o in reihen]
    f.wand(0.0, f.l, BO, O, fen, K)
    for a, b, u, o in fen:
        f.fenster(a, b, u, o, K, 0.18, 3, (), "SuedAnthrazit", 0.07)
    f.fertig()
    f = h.front(q["BW"], q["I"])
    fen = [(a, a + 1.5, u, o) for a in (1.6, 5.9) for u, o in reihen]
    f.wand(0.0, f.l, BO, O, fen, K)
    for a, b, u, o in fen:
        f.fenster(a, b, u, o, K, 0.18, 2, (), "SuedAnthrazit", 0.07)
    f.fertig()
    f = h.front(q["I"], q["NW"])                                              # Laubengänge zum Hof: im Luftbild vier helle Streifen
    gang = [(0.0, f.l - 0.4, u, o) for u, o in ((19.75, 21.3), (22.5, 24.05), (25.25, 26.85))]
    f.wand(0.0, f.l, U, O, gang, K)
    for a, b, u, o in gang:
        f.laibung(a, b, u, o, 1.4, "SuedPutzhell")
        f.feld(a, b, u - 0.9, o, -1.4, "SuedPutzhell")
        for i in range(4):
            c = a + 0.8 + i * 2.8
            f.feld(c, c + 1.0, u - 0.85, o - 0.1, -1.38, "SuedAnthrazit")
    f.fertig()
    f = h.front(q["NW"], q["SW"])
    fen = [(5.2, 6.6, u, o) for u, o in ober]
    f.wand(0.0, f.l, U, O, fen, K)
    for a, b, u, o in fen:
        f.fenster(a, b, u, o, K, 0.18, 1, (), "SuedAnthrazit", 0.07)
    staebe(f, 0.0, f.l, O + 0.02, 0.95)
    f.fertig()
    # Terrasse, Staffelgeschoss und Dach
    ganz = [q[k] for k in ("SO", "SW", "NW", "I", "BW", "BO", "B1", "F1", "F2", "NO")]
    deckel(s, ort, ganz, O, "SuedKies")
    # Dach ohne die westlichen 2,5 m (dort liegt die offene Terrasse)
    e = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)      # noqa: E731
    dach = [q["SO"], e(q["SW"], q["SO"], 2.5 / 27.18), e(q["NW"], q["I"], 2.5 / 12.0), q["I"], q["BW"], q["BO"], q["B1"], q["NO"]]
    deckel(s, ort, dach, D1 - 0.12, "SuedKies")
    mantel(s, ort, dach, D0, D1, "SuedAnthrazit")
    unten(h, dach, D0, "SuedPutzhell")
    r = innen(dach, 0.35)
    attika_innen(h, dach, D1 - 0.14, D1, "SuedAnthrazit", 0.35)
    for a, b, c, d in zip(dach, dach[1:] + dach[:1], r[1:] + r[:1], r):
        h.eben([(*a, D1), (*b, D1), (*c, D1), (*d, D1)], "SuedAnthrazit")
    st = innen([q["SO"], e(q["SW"], q["SO"], 4.2 / 27.18), e(q["NW"], q["I"], 4.2 / 12.0), q["I"], q["BW"], q["BO"], q["B1"], q["NO"]], 1.9)
    m = len(st)
    for i in range(m):
        f = h.front(st[(i + 1) % m], st[i])
        if f.l < 1.0:
            f.feld(0, f.l, O, D0, 0.0, "SuedAnthrazit")
            f.fertig()
            continue
        n = max(1, int(f.l / 4.1))
        fen = [(f.l * (k + 0.5) / n - 0.95, f.l * (k + 0.5) / n + 0.95, O + 0.05, D0 - 0.15) for k in range(n)]
        f.wand(0.0, f.l, O, D0, fen, "SuedAnthrazit")
        for a, b, u, o in fen:
            f.fenster(a, b, u, o, "SuedAnthrazit", 0.1, 2, (), "SuedAnthrazit", 0.06)
        f.fertig()
    knoten.klotz(s, ort, -2022.6, 1659.0, -2020.0, 1661.2, D1 - 0.1, D1 + 0.7, "SuedPutzhell")
    mantel(s, ort, innen(ganz, 1.75), U - 0.02, O - 0.05, "SuedDunkel")
    mantel(s, ort, innen([e(q["SW"], q["SO"], 6.2 / 27.18), q["SO"], q["NO"], q["B1"], q["BO"], q["BW"], q["I"]], 1.9), BO, U, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Reisewitzer Straße 80
R80 = {"NO": (-2014.46, 1700.65), "SO": (-2015.83, 1719.85), "SW": (-2029.60, 1718.79), "NW": (-2028.13, 1699.70)}
HALLE80 = [(-2033.1, 1695.1), (-2034.2, 1710.5), (-2062.9, 1708.6), (-2088.1, 1706.9), (-2100.4, 1706.5), (-2099.8, 1689.9)]
IMBISS = [[(-2027.11, 1699.77), (-2026.79, 1694.99), (-2022.33, 1695.29), (-2022.69, 1700.08)], [(-2022.50, 1697.56), (-2019.89, 1697.81), (-2020.04, 1700.26), (-2022.69, 1700.08)],
          [(-2033.53, 1707.15), (-2032.95, 1699.64), (-2028.13, 1699.70), (-2028.73, 1707.52)]]


@modell
def bau_rw80():
    """Reisewitzer Straße 80: Bürohaus mit fünf Geschossen und Technikaufbau, orange Lisenen vor hellgrauen Feldern, daneben flacher Imbiss und die Halle mit Glasfront"""
    h, q = Haus("bau_rw80"), R80
    s, ort, P = h.s, h.ort, "SuedOrange"
    BO, T = 15.2, 33.46
    reihen = [(17.3 + 3.24 * i, 18.74 + 3.24 * i) for i in range(5)]
    for a, b in ((q["SO"], q["NO"]), (q["NW"], q["SW"])):                      # Westseite wie die Ostseite: ANNAHME
        f = h.front(a, b)
        n, br = 10, 0.58
        w = (f.l - br * (n + 1)) / n
        for i in range(n + 1):
            c = i * (w + br)
            f.kasten(c, c + br, BO, T - 0.12, -0.36, 0.0, P)
            if i < n:
                a0, b0 = c + br, c + br + w
                f.wand(a0, b0, BO + 0.9, T - 0.1, [(a0, b0, u, o) for u, o in reihen], "SuedFeldgrau", -0.18)
                f.feld(a0, b0, BO, BO + 0.9, -0.18, "SuedGrausockel")
                for u, o in reihen:
                    f.fenster(a0, b0, u, o, "SuedFeldgrau", 0.3, 2, (), "SuedRahmen", 0.055, leibung=False)
                    f.kasten(a0, b0, u - 0.05, u, -0.32, -0.12, "SuedRahmen")
        f.kasten(-0.04, f.l + 0.04, T - 0.12, T + 0.08, -0.35, 0.06, "SuedAnthrazit", True)
        f.fertig()
    for a, b, fs in ((q["NO"], q["NW"], (6.0, 7.75)), (q["SW"], q["SO"], (6.0, 7.75))):
        f = h.front(a, b)
        fen = [(*fs, u, o) for u, o in reihen[1:]]
        f.wand(0.0, f.l, BO, T, fen, P)
        for a0, b0, u, o in fen:
            f.fenster(a0, b0, u, o, P, 0.12, 2, (), "SuedRahmen", 0.06)
            for r in ((a0 - 0.09, b0 + 0.09, u - 0.09, u), (a0 - 0.09, b0 + 0.09, o, o + 0.09), (a0 - 0.09, a0, u, o), (b0, b0 + 0.09, u, o)):
                f.kasten(*r, -0.02, 0.03, "SuedCremedunkel")
        f.kasten(-0.04, f.l + 0.04, T, T + 0.08, -0.35, 0.05, "SuedAnthrazit", True)
        if a is q["NO"]:                                                       # leere Werbetafel an der Ecke
            f.kasten(2.0, 3.7, 19.2, 23.0, 0.05, 0.13, "SuedSchild")
            f.kasten(2.0, 3.7, 23.0, 23.8, 0.05, 0.14, P)
        f.fertig()
    ring = [q[k] for k in ("NO", "SO", "SW", "NW")]
    deckel(s, ort, ring, T, "SuedKies")
    # Technikaufbau: Betonkörper mit schräger Stirn, dahinter das Gerippe des Reklamegerüsts als Kasten (DOM1 36,6 m)
    f = h.front((-2017.6, 1702.6), (-2027.2, 1701.9))
    f.g.add(box(-9.2, -6.4, T, -3.0, 0.0, 36.5, "SuedBetonband", mats={"pz": "SuedBlech"}, skip=("nz",)))
    flaeche(f.g, [(-9.2, 0.0, T), (-9.2, 0.0, 36.5), (-10.0, 0.0, T)][::-1], "SuedBetonband")
    flaeche(f.g, [(-9.2, 0.0, 36.5), (-9.2, -3.0, 36.5), (-10.0, -3.0, T), (-10.0, 0.0, T)][::-1], "SuedBlech")
    flaeche(f.g, [(-9.2, -3.0, T), (-9.2, -3.0, 36.5), (-10.0, -3.0, T)], "SuedBetonband")
    f.fertig()
    for x, z in ((-2015.2, 1701.6), (-2016.6, 1718.6)):                       # Funkmasten
        s.add(L.tube([(x - ort[0], ort[1] - z, T - NULL), (x - ort[0], ort[1] - z, T + 4.2 - NULL)], 0.05, 6, "SuedBlech"))
        s.add(L.tube([(x - ort[0], ort[1] - z, T + 1.4 - NULL), (x - ort[0], ort[1] - z, T + 3.9 - NULL)], 0.13, 8, "SuedWeiss"))
    # Imbiss: flache Anbauten mit Glas nach Norden und Osten
    for i, r in enumerate(IMBISS):
        r = r if knoten.inhalt(r) > 0 else r[::-1]
        for a, b in zip(r, r[1:] + r[:1]):
            f = h.front(b, a)
            nord = (b[0] - a[0]) * 0 + (a[0] - b[0] < -1.5)                    # Außenseite nach Norden: von außen läuft die Wand nach Westen
            if nord and f.l > 2:
                f.wand(0.0, f.l, BO, 19.4, [(0.3, f.l - 0.3, 16.3, 18.7)], "SuedAnthrazit")
                f.fenster(0.3, f.l - 0.3, 16.3, 18.7, "SuedAnthrazit", 0.12, max(2, round(f.l / 1.2)), (), "SuedAnthrazit", 0.06)
            else:
                f.feld(0.0, f.l, BO, 19.4, 0.0, "SuedAnthrazit")
            f.kasten(-0.1, f.l + 0.1, 19.25, 19.5, -0.3, 0.12, "SuedLamelle", True)
            f.fertig()
        deckel(s, ort, r, 19.42, "SuedKies")
    # Halle an der Mohorner Straße: Giebel im Osten geschlossen, Nordfront aus Profilglas unter breitem Betonband
    r, TH = HALLE80, 29.1
    f = h.front(r[1], r[0])
    f.feld(0.0, f.l, BO, 29.75, 0.0, P)
    f.kasten(-0.02, f.l + 0.02, 29.72, 29.8, -0.32, 0.04, "SuedAnthrazit", True)
    f.feld(0.0, f.l, TH - 0.1, 29.75, -0.3, P, innen=True)
    f.fertig()
    f = h.front(r[0], r[5])
    felder = [(0.35, 46.9), (50.4, 63.6)]
    f.kasten(0.0, 0.35, BO, 29.75, -0.5, 0.0, P)
    for a, b in ((46.9, 50.4), (63.6, f.l)):
        f.kasten(a, b, BO, 28.7, -0.6, 0.0, P)
    for a, b in felder:
        f.feld(a, b, BO, 17.3, -0.25, "SuedGrauputz")
        f.fenster(a, b, 17.3, 19.0, "SuedGrauputz", 0.4, round((b - a) / 1.9), (18.2,), "SuedRahmen", 0.07, leibung=False)
        f.feld(a, b, 19.0, 26.6, -0.3, "SuedProfilglas")
        for v in (19.0, 21.3, 22.84, 26.55):
            f.kasten(a, b, v - 0.04, v + 0.04, -0.32, -0.2, "SuedRahmen")
        n = round((b - a) / 0.75)
        for i in range(1, n):
            c = a + (b - a) * i / n
            f.feld(c - 0.02, c + 0.02, 19.0, 26.6, -0.292, "SuedProfilfuge")
        f.feld(a, b, 26.55, 26.95, -0.3, "SuedLamelle")
        flaeche(f.g, [(-b, -0.3, 26.9), (-a, -0.3, 26.9), (-a, 0.3, 27.15), (-b, 0.3, 27.15)][::-1], "SuedBetonband")
    f.kasten(0.35, f.l, 27.15, 28.75, -0.3, 0.3, "SuedBetonband", True)
    f.kasten(0.35, f.l, 28.75, 29.16, -0.4, 0.34, "SuedBlech", True)
    f.kasten(45.2, 46.7, 24.2, 25.9, -0.2, -0.1, "SuedSchild")
    f.fertig()
    for a, b in ((r[2], r[1]), (r[3], r[2]), (r[4], r[3])):                    # Südseite: ANNAHME
        f = h.front(a, b)
        n = max(1, round(f.l / 5.0))
        fen = [(f.l * (k + 0.5) / n - 1.7, f.l * (k + 0.5) / n + 1.7, 24.4, 26.6) for k in range(n)]
        f.wand(0.0, f.l, BO, TH, fen, P)
        for w in fen:
            f.fenster(*w, P, 0.15, 3, (), "SuedRahmen", 0.06)
        f.kasten(0.0, f.l, TH - 0.05, TH + 0.1, -0.3, 0.12, "SuedBlech", True)
        f.fertig()
    f = h.front(r[5], r[4])
    f.feld(0.0, f.l, BO, TH + 0.3, 0.0, P)
    f.kasten(0.0, f.l, TH + 0.25, TH + 0.35, -0.3, 0.05, "SuedAnthrazit", True)
    f.fertig()
    deckel(s, ort, r, TH, "SuedBlechdach")
    mantel(s, ort, innen(ring, 1.4), BO, T - 0.3, "SuedDunkel")
    mantel(s, ort, innen(r, 1.6), BO, TH - 0.3, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Tharandter Straße 74
R74 = [(-2029.53, 1975.22), (-2031.70, 1990.25), (-2035.53, 1991.55), (-2033.97, 1995.90), (-2037.47, 2019.81), (-2048.75, 2018.15), (-2047.92, 2012.44), (-2046.47, 2012.64),
       (-2044.18, 1997.06), (-2041.90, 1996.33), (-2042.72, 1994.02), (-2045.01, 1994.81), (-2049.38, 1982.03)]
BAND = [(21.04, 22.52), (23.95, 25.38), (26.82, 28.24), (29.7, 31.1), (32.56, 34.16)]                      # helle Brüstungsbänder, dazwischen liegen die Fenster
ZEILE = [(BAND[i][1], BAND[i + 1][0]) for i in range(4)]


@modell
def bau_th74():
    """Tharandter Straße 74: fünf Obergeschosse mit hellen Bändern und Klinkerfeldern, offene Ecke mit Loggien, zurückgesetzte Läden, Nischen mit schmalen Balkonen, Staffelgeschoss"""
    h, r = Haus("bau_th74"), R74
    s, ort, W, Z, E = h.s, h.ort, "SuedPutzwarm", "SuedKlinkerocker", "SuedEgtaupe"
    BO, U, T3, T, TS = 17.6, BAND[0][0], BAND[3][1], BAND[4][1], 36.5
    boden = [q[0] + 0.28 for q in BAND]                                        # Fußboden der Obergeschosse, darüber die Brüstungsbänder
    e = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)      # noqa: E731
    am = lambda a, b, m: e(a, b, m / math.dist(a, b))                            # noqa: E731
    P4 = am(r[3], r[4], 20.12)                                                 # viertes Obergeschoss endet 4 m vor der Südwand, im Westen 1,4 m hinter der Flucht
    w = lambda q, d=1.4: (q[0] + 0.989 * d, q[1] + 0.145 * d)                     # noqa: E731
    Q4, N4 = am(w(r[6]), w(r[5]), 1.7), am(r[0], r[12], 19.41)
    ring4 = [r[0], r[1], r[2], r[3], P4, Q4, w(r[7]), w(r[8]), r[9], r[10], (r[11][0] + 1.32, r[11][1] - 0.45), N4]

    def zeile(f, i, teile):
        """Klinkerfelder und Fenster einer Fensterzeile; Rückgabe: Öffnungen für die Putzwand"""
        u, o = ZEILE[i]
        for a, b, art in teile:
            if art == "z":
                f.feld(a, b, u, o, -0.03, Z)
                f.laibung(a, b, u, o, 0.03, W)
            elif art == "f":
                f.fenster(a, b, u, o, W, 0.17, 1, (), "SuedBronzedunkel", 0.055)
                f.kasten(a, b, u + 0.3, u + 0.33, -0.03, 0.0, "SuedAnthrazit", True)
                f.kasten(a - 0.03, b + 0.03, u - 0.05, u, -0.02, 0.05, "SuedAnthrazit")
            elif art == "l":                                                   # Loggia hinter dem Band
                f.laibung(a, b, boden[i], o, 1.5, W)
                f.feld(a, b, boden[i], o, -1.5, W)
                f.feld(a, b, boden[i], u, -0.2, W, innen=True)
                f.kasten(b - 1.35, b - 0.45, boden[i], boden[i] + 2.2, -1.5, -1.45, "SuedBronzedunkel")
                f.feld(b - 1.27, b - 0.53, boden[i] + 0.1, boden[i] + 2.12, -1.445, "GlasHaus", True)
        return [(a, b, u, o) for a, b, _ in teile]

    def nische(f, a, b, stock, tief=0.5, breit=0.88):
        """Senkrechte Nische mit Balkontüren"""
        u, o = boden[stock[0]] - 0.02, ZEILE[stock[-1]][1]
        f.laibung(a, b, u, o, tief, W)
        f.feld(a, b, u, o, -tief, W)
        for i in stock:
            f.kasten(a, a + breit, boden[i], boden[i] + 2.25, -tief, -tief + 0.06, "SuedBronzedunkel")
            f.feld(a + 0.08, a + breit - 0.08, boden[i] + 0.1, boden[i] + 2.17, -tief + 0.065, "GlasHaus", True)
        return (a, b, u, o)

    def bruest(f, a, b, o, m="SuedAnthrazit"):
        f.kasten(a, b, o - 0.02, o + 0.05, -0.28, 0.035, m, True)

    # Ostfront am Eckbau, x(s) zählt ab der Nordostecke
    f = h.front(r[1], r[0])
    n = f.l
    x = lambda a, b: (n - b, n - a)                                            # noqa: E731
    loch = []
    for i in range(4):
        loch += zeile(f, i, [(*x(5.45, 6.55), "z"), (*x(6.55, 7.65), "f"), (*x(7.65, 11.56), "z"), (*x(11.56, 14.66), "l"), (*x(14.66, 15.12), "z")])
        loch.append((*x(0.0, 5.41), *ZEILE[i]))
    f.wand(0.0, n, U, T, loch, W)
    bruest(f, 0.0, n, T)
    f.fertig()
    # offene Ecke: Rückwand gleichlaufend mit der Ostfront, Wange im Süden, Boden und Innenseiten der Brüstungen
    u_o = ((r[1][0] - r[0][0]) / n, (r[1][1] - r[0][1]) / n)
    E1, N0 = am(r[0], r[1], 5.41), am(r[0], r[12], 2.38)
    t = (N0[0] - r[0][0]) * u_o[0] + (N0[1] - r[0][1]) * u_o[1]
    E2 = (N0[0] + u_o[0] * (5.41 - t), N0[1] + u_o[1] * (5.41 - t))
    ecke = [r[0], E1, E2, N0]
    for i in range(4):
        u, o = boden[i], ZEILE[i][1]
        g = h.front(E2, N0)
        g.feld(0.0, g.l, u, o, 0.0, W)
        g.kasten(1.35, 2.3, u, u + 2.2, 0.0, 0.05, "SuedBronzedunkel")
        g.feld(1.43, 2.22, u + 0.1, u + 2.12, 0.055, "GlasHaus", True)
        g.kasten(2.6, 2.75, u + 1.55, u + 1.85, 0.0, 0.1, "SuedAnthrazit")
        g.fertig()
        g = h.front(E1, E2)
        g.feld(0.0, g.l, u, o, 0.0, W)
        g.fertig()
        deckel(s, ort, ecke, u, "Beton")
        unten(h, ecke, o, W)
        k = innen(ecke, 0.2)
        for a, b in ((k[0], k[1]), (k[3], k[0])):                              # Innenseite der Brüstung
            g = h.front(a, b)
            g.feld(0.0, g.l, u, BAND[i][1], 0.0, W)
            g.fertig()
        for a, b, c, d in ((r[0], E1, k[1], k[0]), (N0, r[0], k[0], k[3])):
            h.eben([(*v, BAND[i][1]) for v in (a, b, c, d)], "SuedAnthrazit")
    # Nordfront
    f = h.front(r[0], r[12])
    a, b = 10.97, 12.0
    paar = [(16.18, 16.76, "f"), (17.57, 18.23, "f")]
    links = [(2.45, 4.16, "z"), (4.16, 4.78, "f"), (4.78, 6.29, "z"), (6.29, 6.91, "f")]
    loch = [nische(f, a, b, range(4))] + [(0.0, 2.38, *ZEILE[i]) for i in range(4)]
    for i in range(3):
        loch += zeile(f, i, links + [(6.91, 7.35, "z"), (9.89, 10.32, "f"), (12.83, 13.21, "f")] + paar)
    oben = zeile(f, 3, links + [(6.91, 10.85, "z"), (12.1, 12.75, "z"), (12.75, 13.3, "f"), (13.3, 16.18, "z"), (16.18, 16.76, "f"), (16.76, 18.2, "z")])
    f.wand(0.0, f.l, U, T3, loch, W)
    f.wand(0.0, 19.41, T3, T, loch + oben, W)
    bruest(f, 0.0, 19.41, T)
    bruest(f, 19.41, f.l, T3)
    for i in range(4):
        stahlbalkon(f, 10.9, 12.35, boden[i], 1.3)
    f.rohr([(10.72, 0.09, BO), (10.72, 0.09, BAND[4][0] + 0.55)], 0.05, "SuedBlech")
    EN = 1.98
    egn = [(8.35, 8.9, BO, 20.35), (11.08, 11.76, BO, 20.7), (12.5, 14.29, 19.95, 20.79), (15.19, 18.79, BO, 20.86)]
    f.wand(EN, f.l, BO, U, egn, E)
    for q in egn[:3]:
        f.fenster(*q, E, 0.17, 1, (), "SuedAnthrazit", 0.06)
    f.laibung(*egn[3], 0.2, E)
    f.lamellen(*egn[3], -0.18, 0.26, "SuedLamelle")
    f.rohr([(2.33, 0.05, BO), (2.33, 0.05, U)], 0.045, "SuedBlech")
    f.fertig()
    # Läden: eine Flucht von der Nordfront bis zum Südflügel
    CE = am(r[0], r[12], EN)
    f = h.front(r[3], CE)
    n = f.l
    x = lambda a, b: (n - b, n - a)                                            # noqa: E731
    ab = lambda v: v - 0.9                                                     # noqa: E731  Anfang der Flucht liegt 0,9 m südlich der Nordostecke
    glas = [(*x(ab(2.45), ab(6.5)), BO + 0.15, 20.62), (*x(ab(7.1), ab(10.9)), BO + 0.15, 20.62), (*x(ab(11.7), ab(15.55)), BO + 0.15, 20.62), (*x(ab(16.45), ab(17.35)), BO, 20.3)]
    f.wand(0.0, n, BO, U, glas, E)
    for k, q in enumerate(glas):
        f.fenster(*q, E, 0.22, 4 if k < 3 else 1, (19.85,), "SuedAnthrazit", 0.07)
    f.fertig()
    unten(h, [r[0], r[1], r[2], r[3], CE], U, W)
    # Rücksprung zwischen beiden Flügeln
    for a, b in ((r[2], r[1]), (r[3], r[2])):
        f = h.front(a, b)
        f.feld(0.0, f.l, U, T, 0.0, W)
        bruest(f, 0.0, f.l, T)
        f.fertig()
    # Südflügel zur Straße, x(s) zählt ab der Nordecke
    f = h.front(r[4], r[3])
    n = f.l
    x = lambda a, b: (n - b, n - a)                                            # noqa: E731
    vorn = [(*x(0.11, 4.05), "z"), (*x(4.1, 4.45), "f"), (*x(5.1, 6.25), "f"), (*x(6.4, 10.3), "z")]
    loch = [nische(f, *x(16.5, 17.7), range(3)), nische(f, *x(10.44, 11.5), [3])]
    for i in range(3):
        loch += zeile(f, i, vorn + [(*x(10.32, 10.6), "f"), (*x(10.62, 16.35), "z"), (*x(19.6, 20.7), "f")])
    oben = zeile(f, 3, vorn + [(*x(11.6, 15.4), "z")])
    f.wand(0.0, n, U, T3, loch, W)
    f.wand(n - 20.12, n, T3, T, loch + oben, W)
    bruest(f, n - 20.12, n, T)
    bruest(f, 0.0, n - 20.12, T3)
    for i in range(3):
        stahlbalkon(f, *x(16.6, 21.0), boden[i], 1.25)
    stahlbalkon(f, *x(10.4, 11.9), boden[3], 1.2)
    f.rohr([(n - 16.42, 0.09, BO), (n - 16.42, 0.09, BAND[4][0] + 0.4)], 0.05, "SuedBlech")
    eg = [(*x(a, b), BO + 0.2, 20.45) for a, b in ((2.7, 3.45), (6.6, 7.5), (10.5, 11.3), (14.5, 15.3), (18.6, 19.5), (21.6, 22.4))]
    f.wand(0.0, n, BO, U, eg, E)
    for q in eg:
        f.fenster(*q, E, 0.2, 1, (), "SuedAnthrazit", 0.06)
    f.fertig()

    def rueck(p, q, u4, stock, balk=(), eg=True):
        """Hofseite: Bänder wie vorn, Fenster und Klinker im Wechsel (ANNAHME), Balkone nach dem Luftbild"""
        f = h.front(p, q)
        k = max(1, round(f.l / 3.3))
        loch = []
        for i in range(stock):
            teile = []
            for j in range(k):
                c = f.l * (j + 0.5) / k
                teile += [(c - 0.55, c + 0.55, "f")] + ([(c + 0.55, min(c + 2.2, f.l * (j + 1.5) / k - 0.55), "z")] if j < k - 1 else [])
            loch += zeile(f, i, teile)
        f.wand(0.0, f.l, U, u4, loch, W)
        bruest(f, 0.0, f.l, u4)
        for a, b in balk:
            for i in range(3):
                stahlbalkon(f, a, b, boden[i], 1.5)
        if eg:
            f.feld(0.0, f.l, BO, U, 0.0, E)
        f.fertig()

    rueck(r[5], r[4], T3, 3)
    rueck(r[6], r[5], T3, 3)
    rueck(r[8], r[7], T3, 3, [(1.2, 4.4), (8.4, 14.6)])
    rueck(r[12], r[11], T3, 3)
    for a, b in ((r[7], r[6]), (r[9], r[8]), (r[10], r[9]), (r[11], r[10])):
        f = h.front(a, b)
        f.feld(0.0, f.l, BO, U, 0.0, E)
        f.feld(0.0, f.l, U, T3, 0.0, W)
        bruest(f, 0.0, f.l, T3)
        f.fertig()
    # viertes Obergeschoss und Staffel über den Terrassen
    deckel(s, ort, r, T3 - 0.35, "SuedKies")
    attika_innen(h, r, T3 - 0.35, T3, W)
    for i in range(4, len(ring4)):
        a, b = ring4[i], ring4[(i + 1) % len(ring4)]
        if i == len(ring4) - 1:
            continue                                                           # Nordfront steht schon
        f = h.front(b, a)
        k = int(f.l / 3.4)
        fen = [(f.l * (j + 0.5) / k - 0.8, f.l * (j + 0.5) / k + 0.8, T3 - 0.2, 32.95) for j in range(k)]
        f.wand(0.0, f.l, T3 - 0.35, T, fen, W)
        for q in fen:
            f.fenster(*q, W, 0.15, 2, (), "SuedBronzedunkel", 0.06)
        bruest(f, 0.0, f.l, T)
        f.fertig()
    deckel(s, ort, ring4, T - 0.4, "SuedKies")
    attika_innen(h, ring4, T - 0.4, T, W)
    st = innen(ring4, 1.0)
    d = math.dist(st[4], st[3])
    st[4] = am(st[3], st[4], 17.0)
    st[5] = am(st[6], st[5], max(0.4, math.dist(st[6], st[5]) - (d - 17.0)))
    st[5], st[6] = (st[5][0] - 0.9, st[5][1] - 0.13), (st[6][0] - 0.9, st[6][1] - 0.13)
    st[7] = (st[7][0] - 0.9, st[7][1] - 0.13)
    m = len(st)
    for i in range(m):
        f = h.front(st[(i + 1) % m], st[i])
        fen = []
        if i == m - 1:                                                         # nach Norden drei kleine Fenster
            fen = [(a, a + 1.2, 34.3, 35.25) for a in (3.0, 6.3, 10.0)]
        elif i == 0:
            fen = [(f.l - b, f.l - a, 34.2, 35.3) for a, b in ((3.2, 4.9), (7.9, 8.9), (11.0, 11.5))]
        elif i == 3:
            fen = [(f.l - b, f.l - a, 34.2, 35.55) for a, b in ((5.9, 6.4), (8.1, 8.6), (12.0, 13.4))]
        elif f.l > 4:
            k = int(f.l / 3.6)
            fen = [(f.l * (j + 0.5) / k - 0.9, f.l * (j + 0.5) / k + 0.9, T - 0.3, 36.0) for j in range(k)]
        f.wand(0.0, f.l, T - 0.4, TS, fen, W)
        for q in fen:
            f.fenster(*q, W, 0.14, 2 if q[1] - q[0] > 1.5 else 1, (), "SuedBronzedunkel", 0.055)
        bruest(f, 0.0, f.l, TS)
        f.fertig()
    deckel(s, ort, st, TS - 0.05, "SuedKies")
    # dunkler Kern hinter den Scheiben
    kern = [am(r[0], r[1], 7.2), r[1], r[2], r[3], *r[4:12], r[12], am(r[0], r[12], 5.2)]
    mantel(s, ort, innen(kern, 1.75), U, T3 - 0.45, "SuedDunkel")
    mantel(s, ort, innen([CE, *r[3:]], 1.9), BO, U - 0.05, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Hilfen für Bogenfenster und Dächer
def bogen(c, r, k, n=8):
    """Punkte eines Halbkreises von links nach rechts"""
    return [(c - r * math.cos(math.pi * i / n), k + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def bogenfenster(f, a, b, u, o, m, t=0.16, rahmen="SuedRahmenweiss"):
    """Rundbogenfenster in einer rechteckigen Aussparung (a, b, u, o): Zwickel, Laibung, Rahmen, Scheibe"""
    c, r = (a + b) / 2, (b - a) / 2
    k, y1 = o - r, -t + 0.05
    P, I = bogen(c, r, k), bogen(c, r - 0.07, k)
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        flaeche(f.g, [(-x1, 0.0, z1), (-x1, 0.0, o), (-x0, 0.0, o), (-x0, 0.0, z0)], m)
        flaeche(f.g, [(-x1, 0.0, z1), (-x0, 0.0, z0), (-x0, -t, z0), (-x1, -t, z1)], m)
    for q in ([(-a, -t, u), (-a, -t, k), (-a, 0.0, k), (-a, 0.0, u)], [(-b, 0.0, u), (-b, 0.0, k), (-b, -t, k), (-b, -t, u)], [(-b, -t, u), (-a, -t, u), (-a, 0.0, u), (-b, 0.0, u)]):
        flaeche(f.g, q, m)
    f.feld(a, b, u, o, -t, "GlasHaus", True)
    for (x0, z0), (x1, z1), (x2, z2), (x3, z3) in zip(P, P[1:], I[1:], I):
        flaeche(f.g, [(-x2, y1, z2), (-x1, y1, z1), (-x0, y1, z0), (-x3, y1, z3)], rahmen)
    for q in ((a, b, u, u + 0.07), (a, a + 0.07, u, k), (b - 0.07, b, u, k), (a, b, k - 0.05, k + 0.03)):
        f.kasten(*q, -t - 0.01, y1, rahmen)


def steinbogen(f, c, r0, r1, k, m="SuedSandstein", y=0.05):
    A, B = bogen(c, r0, k, 12), bogen(c, r1, k, 12)
    for (x0, z0), (x1, z1), (x2, z2), (x3, z3) in zip(A, A[1:], B[1:], B):
        flaeche(f.g, [(-x1, y, z1), (-x2, y, z2), (-x3, y, z3), (-x0, y, z0)], m)
        flaeche(f.g, [(-x2, y, z2), (-x2, 0.0, z2), (-x3, 0.0, z3), (-x3, y, z3)], m)


def paar(f, a, b, u, o, m, rund=False, stein="SuedSandstein", rahmen="SuedRahmenweiss"):
    """Zwillingsfenster mit steinernem Mittelpfosten; Rückgabe: Aussparungen für die Wand"""
    w, loch = (b - a - 0.22) / 2, []
    for c in (a, b - w):
        q = (c, c + w, u, o)
        if rund:
            bogenfenster(f, *q, stein, 0.17, rahmen)
        else:
            f.fenster(*q, stein, 0.17, 1, (o - 0.62,), rahmen, 0.06)
        loch.append(q)
    f.feld(a + w, b - w, u, o, 0.02, stein)
    f.kasten(a - 0.12, b + 0.12, u - 0.16, u, 0.0, 0.1, stein)
    if rund:
        steinbogen(f, (a + b) / 2, w + 0.13, w + 0.36, o - w / 2 - 0.05, stein)
        for q in ((a - 0.14, a, u, o - w / 2), (b, b + 0.14, u, o - w / 2)):
            f.kasten(*q, 0.0, 0.03, stein)
    else:
        for q in ((a - 0.14, a, u, o), (b, b + 0.14, u, o), (a - 0.14, b + 0.14, o, o + 0.18)):
            f.kasten(*q, 0.0, 0.04, stein)
    return loch


def dachring(h, r0, h0, r1, h1, m):
    """Dachflächen zwischen zwei Ringen gleicher Eckenzahl"""
    for i in range(len(r0)):
        j = (i + 1) % len(r0)
        h.eben([(*r0[i], h0), (*r0[j], h0), (*r1[j], h1), (*r1[i], h1)], m)


def gaube(f, c, u, breit, hoch, tief, wand, dach, y=0.0):
    """Stehende Gaube: Front bei y, dahinter bis ins Dach"""
    a, b = c - breit / 2, c + breit / 2
    f.g.add(box(-b, y - tief, u, -a, y, u + hoch, wand, skip=("nz", "ny")))
    f.kasten(a - 0.12, b + 0.12, u + hoch, u + hoch + 0.12, y - tief, y + 0.18, dach, True)
    f.kasten(a + 0.13, b - 0.13, u + 0.18, u + hoch - 0.12, y, y + 0.03, "SuedRahmenweiss")
    m = (a + b) / 2
    for q in ((a + 0.2, m - 0.04), (m + 0.04, b - 0.2)):
        f.feld(*q, u + 0.25, u + hoch - 0.19, y + 0.036, "GlasHaus", True)


# ------------------------------------------------------------------ Reisewitzer Straße 72
@modell
def bau_rw72():
    """Reisewitzer Straße 72: gelber Jugendstilbau, Mittelrisalit mit geschweiftem Giebel, Zwillingsfenster mit Steinrahmen, Mansarde mit roten Ziegeln"""
    h = Haus("bau_rw72")
    s, ort, G, C, ST = h.s, h.ort, "SuedGelbputz", "SuedCremeputz", "SuedSandstein"
    BO, SO, GU, TR = 14.9, 16.6, 19.6, 26.95
    og = [(20.17, 22.04), (23.6, 25.45)]
    SE, SR, NR, NE = (-2016.79, 1600.23), (-2016.36, 1596.73), (-2016.65, 1590.45), (-2017.38, 1587.21)

    def sockel(f):
        f.feld(0.0, f.l, BO, SO, 0.05, "SuedOckersockel")
        f.kasten(0.0, f.l, SO - 0.08, SO + 0.06, 0.0, 0.1, ST, True)

    def gurt(f):
        f.kasten(0.0, f.l, GU, GU + 0.15, 0.0, 0.09, ST, True)

    # Seitenteile der Straßenfront
    for p, q, a, b in ((SE, (-2016.95, 1596.76), 1.24, 3.16), ((-2017.23, 1590.48), NE, 0.25, 2.05)):
        f = h.front(p, q)
        loch = paar(f, a, b, 16.76, 18.62, C, True) + [w for u, o in og for w in paar(f, a, b, u, o, C)]
        f.wand(0.0, f.l, SO, TR - 0.4, loch, C)
        sockel(f)
        gurt(f)
        f.kasten(0.0, f.l, TR - 0.4, TR, 0.0, 0.32, ST, True)
        gaube(f, (a + b) / 2, TR + 0.35, 1.5, 1.75, 1.7, C, "SuedKupferbraun", -0.3)
        f.fertig()
    # Risalit
    f = h.front(SR, NR)
    n, c = f.l, f.l / 2
    grup = ((1.05, 2.79), (3.53, 5.27))
    loch = [w for a, b in grup for w in paar(f, a, b, 16.76, 18.62, G, True)] + [w for a, b in grup for u, o in og for w in paar(f, a, b, u, o, G)]
    f.wand(0.0, n, SO, 27.0, loch, G)
    sockel(f)
    gurt(f)
    for a, b in ((0.0, 0.86), (2.93, 3.39), (5.44, n)):                        # Lisenen bis unter die Bogenfenster
        f.kasten(a, b, GU + 0.15, 26.85, 0.0, 0.07, G, True)
    f.kasten(2.4, n - 2.4, 26.85, 26.98, 0.0, 0.16, ST, True)
    oben = [w for a, b in grup for w in paar(f, a, b, 27.07, 28.88, G, True)]
    f.wand(c - 2.2, c + 2.2, 27.0, 29.4, oben, G)
    dach = (c - 0.29, c + 0.29, 30.2, 31.35)
    bogenfenster(f, *dach, G, 0.16)
    steinbogen(f, c, 0.32, 0.46, 31.06, ST)
    f.wand(c - 0.8, c + 0.8, 29.4, 31.9, [dach], G)
    f.kasten(c - 0.42, c + 0.42, 30.08, 30.2, 0.0, 0.1, ST)
    for a, b in grup:
        f.kasten((a + b) / 2 - 0.14, (a + b) / 2 + 0.14, 29.15, 29.6, 0.0, 0.14, ST)
    um = [(27.0, n / 2), (27.5, 2.85), (28.2, 2.55), (29.4, 2.35), (29.75, 2.3), (30.1, 2.0), (30.9, 1.47), (31.6, 1.03), (31.9, 0.82)]
    for (h0, w0), (h1, w1) in zip(um, um[1:]):
        i = 2.2 if h1 <= 29.4 else 0.8
        for k in (-1, 1):
            q = [(-(c + k * i), 0.0, h0), (-(c + k * w0), 0.0, h0), (-(c + k * w1), 0.0, h1), (-(c + k * i), 0.0, h1)]
            flaeche(f.g, q[::-1] if k < 0 else q, G)
        flaeche(f.g, [(-(c - w0), -0.4, h0), (-(c + w0), -0.4, h0), (-(c + w1), -0.4, h1), (-(c - w1), -0.4, h1)][::-1], G)
    kopf = bogen(c, 0.82, 32.1, 10)
    flaeche(f.g, [(-x, 0.0, z) for x, z in [(c - 0.82, 31.9)] + kopf + [(c + 0.82, 31.9)]][::-1], G)
    flaeche(f.g, [(-x, -0.4, z) for x, z in [(c - 0.82, 31.9)] + kopf + [(c + 0.82, 31.9)]], G)
    for k in (-1, 1):
        f.rohr([(c + k * w, -0.18, z) for z, w in um], 0.17, "SuedKupferbraun", 4)
        f.kasten(c + k * 0.95 - 0.24, c + k * 0.95 + 0.24, 31.75, 31.92, -0.45, 0.14, ST, True)
        f.kasten(c + k * 0.95 - 0.17, c + k * 0.95 + 0.17, 31.92, 32.15, -0.42, 0.08, ST, True)
    f.rohr([(x, -0.18, z) for x, z in kopf], 0.19, ST, 4)
    # Dach hinter dem Giebel
    for k in (-1, 1):
        q = [(-(c + k * 2.9), -0.35, 27.4), (-c, -0.35, 32.0), (-c, -7.0, 32.0), (-(c + k * 2.9), -7.0, 27.4)]
        flaeche(f.g, q if k < 0 else q[::-1], "Biberschwanz")
    f.rohr([(c, -0.4, 32.02), (c, -7.0, 32.02)], 0.1, "SuedKupferbraun", 5)
    f.fertig()
    for p, q in (((-2016.95, 1596.76), SR), (NR, (-2017.23, 1590.48))):         # Wangen des Risalits
        f = h.front(p, q)
        f.feld(0.0, f.l, BO, 27.0, 0.0, G)
        f.fertig()
    # übrige Seiten: ANNAHME, Zwillingsfenster in vier Achsen
    NW, SW = (-2030.5, 1587.75), (-2029.88, 1601.35)
    SO2 = (-2016.76, 1600.9)
    for p, q in ((NE, NW), (NW, SW), (SW, SO2)):
        f = h.front(p, q)
        loch = []
        for i in range(4):
            a = f.l * (i + 0.5) / 4 - 0.75
            loch += [w for u, o in [(16.76, 18.62), *og] for w in paar(f, a, a + 1.5, u, o, C)]
        f.wand(0.0, f.l, SO, TR - 0.4, loch, C)
        sockel(f)
        f.kasten(0.0, f.l, TR - 0.4, TR, 0.0, 0.32, ST, True)
        for i in range(3):
            gaube(f, f.l * (i + 1) / 4, TR + 0.35, 1.5, 1.75, 1.7, C, "SuedKupferbraun", -0.3)
        f.fertig()
    f = h.front(SO2, SE)
    f.feld(0.0, f.l, BO, TR, 0.0, C)
    sockel(f)
    gurt(f)
    f.kasten(0.0, f.l, TR - 0.4, TR, 0.0, 0.32, ST, True)
    f.fertig()
    # Mansarde aus dem DOM1: Bruch 2,9 m über der Traufe, oben kleine ebene Fläche
    grund = [NE, SO2, SW, NW]
    r0, r1, r2 = innen(grund, -0.3), innen(grund, 1.25), innen(grund, 5.6)
    unten(h, r0, TR, ST)
    dachring(h, r0, TR, r1, TR + 2.95, "Biberschwanz")
    dachring(h, r1, TR + 2.95, r2, 32.7, "Biberschwanz")
    deckel(s, ort, r2, 32.7, "SuedKies")
    for x, z in ((-2024.5, 1591.5), (-2022.0, 1597.4)):
        knoten.klotz(s, ort, x - 0.35, z - 0.5, x + 0.35, z + 0.5, 30.5, 33.9, "SuedBacksteinbraun")
    mantel(s, ort, innen([NE, SO2, SW, NW], 1.3), BO, TR, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Reisewitzer Straße 68
@modell
def bau_rw68():
    """Reisewitzer Straße 68: Wohnhaus der neunziger Jahre, blassgrüner Putz, verglastes Treppenhaus in der Mitte, grünes Dachgeschoss mit Holzgliederung"""
    h = Haus("bau_rw68")
    s, ort, W, GR, A = h.s, h.ort, "SuedPutzgruen", "SuedGruenputz", "SuedAnthrazit"
    BO, L1, TR = 14.6, 24.6, 26.4
    r = [(-2019.41, 1542.25), (-2019.07, 1548.68), (-2019.9, 1548.72), (-2019.78, 1550.79), (-2018.96, 1550.73), (-2018.64, 1557.16), (-2023.12, 1557.39), (-2023.16, 1556.64),
         (-2025.04, 1556.75), (-2025.0, 1557.48), (-2030.17, 1557.74), (-2030.95, 1542.84), (-2025.76, 1542.58), (-2025.72, 1543.33), (-2023.84, 1543.22), (-2023.88, 1542.48)]
    reihen = [(16.55, 17.85), (19.25, 20.58), (22.0, 23.3)]

    def fen(f, a, b, u, o, m=W):
        f.fenster(a, b, u, o, m, 0.12, 1, (), "SuedRahmenweiss", 0.08)
        for q in ((a - 0.07, a, u - 0.07, o + 0.07), (b, b + 0.07, u - 0.07, o + 0.07), (a, b, o, o + 0.07)):
            f.kasten(*q, -0.01, 0.025, "SuedRahmenweiss")
        f.kasten(a - 0.08, b + 0.08, u - 0.08, u, -0.02, 0.06, "SuedRahmenweiss")
        return (a, b, u, o)

    def dachgeschoss(f, fens, m=GR):
        """Grüner Putz zwischen dunklen Hölzern über dem Gesimsblech"""
        loch = [fen(f, a, b, 24.85 + d, 25.95, m) for a, b, d in fens]
        f.wand(0.0, f.l, L1, TR, loch, m)
        f.kasten(-0.03, f.l + 0.03, L1 - 0.08, L1 + 0.02, -0.02, 0.1, A, True)
        k = max(1, round(f.l / 1.05))
        for i in range(k + 1):
            c = f.l * i / k
            if all(c < a - 0.1 or c > b + 0.1 for a, b, _ in fens):
                f.kasten(max(0.0, c - 0.04), min(f.l, c + 0.04), L1 + 0.02, TR, 0.0, 0.035, "SuedHolzgruen")
            else:
                f.kasten(max(0.0, c - 0.04), min(f.l, c + 0.04), 26.02, TR, 0.0, 0.035, "SuedHolzgruen")

    # Ostfront zur Straße: südlicher und nördlicher Teil, vom Betrachter aus links beginnend
    f = h.front(r[5], r[4])
    loch = [fen(f, a, b, *q) for a, b, i in ((1.05, 1.62, 0), (2.0, 2.7, 0), (1.05, 1.62, 1), (2.0, 2.7, 1), (4.74, 5.52, 1), (1.05, 1.62, 2), (2.0, 2.7, 2), (4.74, 5.52, 2)) for q in (reihen[i],)]
    f.wand(0.0, f.l, BO, L1, loch, W)
    dachgeschoss(f, [(1.3, 2.4, 0.0), (4.65, 5.7, 0.0)])
    f.fertig()
    f = h.front(r[1], r[0])
    e = lambda v: v - 8.48                                                     # noqa: E731  Maße im Foto zählen ab der Südostecke
    loch = [fen(f, e(a), e(b), *reihen[i]) for a, b, i in ((12.07, 12.86, 0), (13.2, 14.0, 0), (9.32, 10.13, 1), (12.07, 12.86, 1), (13.2, 14.0, 1), (9.32, 10.13, 2), (12.07, 12.86, 2), (13.2, 14.0, 2))]
    f.wand(0.0, f.l, BO, L1, loch, W)
    dachgeschoss(f, [(e(9.15), e(10.25), 0.0), (e(12.2), e(13.6), 0.0)])
    f.fertig()
    f = h.front(r[3], r[2])                                                   # Treppenhaus
    y = 0.62
    for a, b in ((r[4], r[3]), (r[2], r[1])):
        g = h.front(a, b)
        g.feld(0.0, g.l, BO, TR, 0.0, W)
        g.fertig()
    f.feld(0.0, f.l, BO, L1, y - 0.12, W)
    for u, o, rg in ((17.55, 19.55, (18.15,)), (20.1, 22.25, (20.85,)), (22.65, 23.35, ())):
        f.kasten(0.03, f.l - 0.03, u, o, y - 0.12, y - 0.02, "SuedRahmenweiss")
        for a, b in ((0.1, f.l / 2 - 0.05), (f.l / 2 + 0.05, f.l - 0.1)):
            for u1, o1 in zip([u + 0.07, *[v + 0.04 for v in rg]], [*[v - 0.04 for v in rg], o - 0.07]):
                f.feld(a, b, u1, o1, y - 0.012, "GlasHaus", True)
    f.kasten(-0.1, f.l + 0.1, 17.05, 17.35, y - 0.1, y + 1.1, "SuedHolzhell", True)      # Vordach
    f.kasten(0.05, 0.5, BO + 0.25, 16.95, y - 0.12, y - 0.04, "SuedRahmenweiss")
    f.kasten(0.55, 1.5, BO + 0.25, 16.95, y - 0.12, y - 0.03, "SuedTuergruen")
    f.feld(0.68, 1.37, BO + 0.5, 16.8, y - 0.024, "GlasHaus", True)
    f.kasten(1.55, f.l - 0.05, BO + 0.25, 16.95, y - 0.12, y - 0.04, "SuedRahmenweiss")
    f.feld(0.0, f.l, L1, TR, y - 0.12, GR)
    f.kasten(-0.02, f.l + 0.02, L1 - 0.08, L1 + 0.02, y - 0.1, y + 0.3, A, True)
    f.kasten(0.04, f.l - 0.04, 24.8, 26.0, y - 0.12, y - 0.03, "SuedRahmenweiss")
    for a, b in ((0.12, f.l / 2 - 0.05), (f.l / 2 + 0.05, f.l - 0.12)):
        f.feld(a, b, 24.88, 25.92, y - 0.024, "GlasHaus", True)
    f.fertig()
    # übrige Seiten: ANNAHME; in den Rücksprüngen der Schmalseiten Balkone
    for i in range(5, 16):
        a, b = r[(i + 1) % 16], r[i]
        f = h.front(a, b)
        if f.l < 1.5:
            f.feld(0.0, f.l, BO, TR, 0.0, W)
        elif f.l < 2.5:
            f.feld(0.0, f.l, BO, TR, 0.0, W)
            for j in range(4):
                u = 16.0 + 2.72 * j
                f.kasten(0.45, 1.4, u, u + 2.1, 0.0, 0.05, "SuedRahmenweiss")
                f.feld(0.53, 1.32, u + 0.1, u + 2.02, 0.055, "GlasHaus", True)
                if j:
                    f.kasten(0.0, f.l, u - 0.2, u, 0.0, 0.95, "Beton", True)
                    staebe(f, 0.0, f.l, u, 0.95, 0.9, 0.14)
        else:
            k = max(1, round(f.l / 3.4))
            loch = [fen(f, f.l * (j + 0.5) / k - 0.6, f.l * (j + 0.5) / k + 0.6, *q) for j in range(k) for q in reihen]
            f.wand(0.0, f.l, BO, L1, loch, W)
            dachgeschoss(f, [(f.l * (j + 0.5) / k - 0.6, f.l * (j + 0.5) / k + 0.6, 0.0) for j in range(k)])
        f.fertig()
    q = [(-2019.41, 1542.25), (-2018.64, 1557.16), (-2030.17, 1557.74), (-2030.95, 1542.84)]
    r0, r1 = innen(q, -0.5), innen(q, 4.9)
    unten(h, r0, TR, "SuedHolzhell")
    mantel(s, ort, r0, TR, TR + 0.16, A)
    dachring(h, r0, TR + 0.16, r1, 28.1, "SuedDachstein")
    deckel(s, ort, r1, 28.1, "SuedDachstein")
    knoten.klotz(s, ort, -2025.1, 1548.9, -2023.9, 1549.9, 27.6, 29.0, "SuedKlinkerhell")
    mantel(s, ort, innen(r, 0.9), BO, TR, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Reisewitzer Straße 5
def achsen(o, u):
    """Hausachsen: a läuft an der Straßenfront entlang (Richtung u), b in die Tiefe"""
    return lambda a, b: (o[0] + u[0] * a + u[1] * b, o[1] + u[1] * a - u[0] * b)


def balkon(f, a, b, u, tief=1.05):
    """Balkon mit dicker Betonplatte, das Stabgeländer hängt davor"""
    f.kasten(a, b, u - 0.32, u - 0.03, 0.0, tief - 0.05, "SuedPutzhell", True)
    staebe(f, a - 0.03, b + 0.03, u - 0.3, 1.38, tief, 0.125)
    f.kasten(a - 0.03, b + 0.03, u - 0.02, u + 0.05, tief - 0.02, tief + 0.02, "SuedAnthrazit", True)
    for c in (a, b):
        for v in (u - 0.25, u + 0.02, u + 1.08):
            f.kasten(c - 0.02, c + 0.02, v - 0.025, v + 0.025, 0.0, tief, "SuedAnthrazit", True)
        for i in range(1, 8):
            f.kasten(c - 0.01, c + 0.01, u - 0.25, u + 1.08, tief * i / 8 - 0.012, tief * i / 8 + 0.012, "SuedAnthrazit", True)


@modell
def bau_rw5():
    """Reisewitzer Straße 5: weißer Neubau, dreigeschossiger Vorbau im Norden mit Dachterrasse, darüber zwei Geschosse und Staffelgeschoss, zwei Balkonreihen zur Straße"""
    h, pt = Haus("bau_rw5"), achsen((-2083.57, 617.57), (0.2858, 0.9583))
    s, ort, W, A, T, HE = h.s, h.ort, "SuedWeiss", "SuedAnthrazit", "SuedEgtaupe", "SuedPutzwarm"
    BO, SO, EG, D1, D2, D3 = 13.4, 15.05, 17.46, 25.12, 31.25, 33.8
    OG = [(17.97, 20.33), (21.05, 23.45), (24.2, 26.45), (27.27, 29.7)]
    LU, LV, LS = 27.4, 14.5, 34.3                                              # Länge und Tiefe des Hauptbaus, Ende des Hofdecks

    def fen(f, a, b, u, o, m=W, gitter=False):
        f.fenster(a, b, u, o, m, 0.15, 2 if b - a > 1.3 else 1, (), A, 0.06)
        f.kasten(a - 0.05, b + 0.05, u - 0.07, u, -0.03, 0.06, A)
        if gitter:
            staebe(f, a - 0.08, b + 0.08, u, 1.02, 0.09, 0.12)
        return (a, b, u, o)

    # Nordseite des Vorbaus, von links (Osten) gezählt; die beiden östlichen Achsen verdeckt auf dem Foto ein Baum. ANNAHME
    f = h.front(pt(0, 15.1), pt(0, 0))
    q = lambda a, b: (15.1 - b, 15.1 - a)                                      # noqa: E731
    ax = [(1.05, 1.55), (4.0, 4.75), (5.7, 6.43), (7.4, 8.15), (10.4, 11.15), (12.1, 12.85)]
    f.wand(0.0, f.l, EG, D1, [fen(f, *q(a, b), u, o, W, True) for a, b in ax for u, o in OG[:2]], W)
    f.wand(0.0, f.l, BO, EG, [fen(f, *q(a, b), 16.05, 17.4, T) for a, b in ax], T)
    f.kasten(-0.03, f.l + 0.03, D1 - 0.02, D1 + 0.08, -0.3, 0.04, A, True)
    f.fertig()
    # Nordseite des Hauptbaus über der Dachterrasse
    f = h.front(pt(3, LV), pt(3, 0))
    q = lambda a, b: (LV - b, LV - a)                                          # noqa: E731
    loch = [fen(f, *q(0.84, 1.28), 27.42, 29.75, W, True), fen(f, *q(3.8, 4.5), 27.27, 29.7, W, True), fen(f, *q(5.5, 6.25), 27.27, 29.7, W, True), fen(f, *q(7.25, 7.95), 28.33, 29.62), fen(f, *q(9.7, 10.4), 28.33, 29.62),
            fen(f, *q(3.4, 5.2), 24.25, 26.45), fen(f, *q(6.2, 8.0), 24.25, 26.45)]
    f.wand(0.0, f.l, 24.1, D2, loch, W)
    f.kasten(*q(2.5, 9.0), 26.78, 26.95, 0.0, 0.85, A, True)
    f.feld(0.26, f.l - 0.26, 30.7, D2, -0.26, W, innen=True)
    f.kasten(-0.03, f.l + 0.03, D2 - 0.02, D2 + 0.08, -0.3, 0.04, A, True)
    f.rohr([(LV - 2.0, 0.09, 24.2), (LV - 2.0, 0.09, 30.3)], 0.05, "SuedZink", 6)
    f.kasten(LV - 2.16, LV - 1.84, 30.3, 30.62, 0.0, 0.24, "SuedZink", True)
    f.fertig()
    # Straßenfront nach Westen
    f = h.front(pt(0, 0), pt(LU, 0))
    nord = [(0.65, 2.3, *OG[0]), (0.65, 2.3, *OG[1]), (3.55, 7.2, *OG[0]), (3.55, 7.2, *OG[1]), (3.55, 7.2, *OG[2]), (3.6, 8.7, *OG[3])]
    sued = [(21.2, 26.7, u, o) for u, o in OG]
    mitte = [fen(f, a, b, u, o, W, True) for a, b in ((13.2, 14.5), (17.7, 18.9)) for u, o in OG[:3]] + [fen(f, a, b, 28.2, 29.7) for a, b in ((9.5, 10.8), (13.2, 14.5), (17.7, 18.9))]
    vor = [w for w in nord if w[1] < 3.0]
    f.wand(0.0, 3.0, EG, D1, vor, W)
    f.wand(3.0, LU, EG, 30.75, [w for w in nord if w[0] > 3.0] + sued + mitte, W)
    for a, b in ((3.0, 9.1), (12.1, LU)):
        f.feld(a, b, 30.75, D2, 0.0, W)
        f.feld(a, b, 30.7, D2, -0.26, W, innen=True)
        f.kasten(a - 0.02, b + 0.02, D2 - 0.02, D2 + 0.08, -0.3, 0.04, A, True)
    f.kasten(9.1, 12.1, 30.73, 30.83, -0.3, 0.04, A, True)
    f.kasten(-0.03, 3.0, D1 - 0.02, D1 + 0.08, -0.3, 0.04, A, True)
    for a, b, u, o in nord:
        nische(f, a, b, u, o, 0.5 if b < 3.0 else 1.3, W, (0.04, 0.96), bruestung=0)
    for a, b, u, o in sued:
        nische(f, a, b, u, o, 1.5, W, (0.04, 0.62), bruestung=0)
    for u, _ in OG[:3]:
        balkon(f, 0.45, 8.2, u)
    balkon(f, 3.4, 10.0, OG[3][0])
    for u, _ in OG:
        balkon(f, 20.7, LU, u)
    eg = [fen(f, a, b, u, o, HE) for a, b, u, o in ((0.62, 2.34, 16.0, 17.2), (3.5, 4.4, 16.0, 17.2), (6.8, 8.45, 16.0, 17.2), (15.8, 16.75, 16.1, 17.25), (18.0, 18.95, 16.1, 17.25))]
    tuer, log = (12.6, 14.1, 14.3, 17.25), (21.0, 26.7, 15.95, 17.4)
    f.wand(0.0, LU, SO, EG, eg + [(tuer[0], tuer[1], SO, tuer[3]), log], HE)
    f.wand(0.0, LU, BO, SO, [(tuer[0], tuer[1], tuer[2], SO)], T)
    f.laibung(*tuer, 0.4, HE)
    f.kasten(*tuer, -0.42, -0.36, A)
    f.feld(tuer[0] + 0.15, tuer[0] + 0.5, 14.5, 17.1, -0.35, "GlasHaus", True)
    f.feld(tuer[0] + 0.65, tuer[1] - 0.12, 15.3, 17.1, -0.35, "GlasHaus", True)
    f.kasten(14.55, 16.0, 14.85, 15.7, 0.25, 0.6, A, True)                     # Briefkästen neben der Tür
    nische(f, *log, 1.5, HE, (0.05, 0.6), bruestung=0)
    for a, o in ((0.1, D1 - 0.8), (9.2, 30.3), (12.2, 30.3), (20.2, 30.3), (LU - 0.12, 30.3)):
        f.rohr([(a, 0.09, 14.2), (a, 0.09, o)], 0.05, "SuedZink", 6)
        f.kasten(a - 0.15, a + 0.15, o, o + 0.32, 0.0, 0.22, "SuedZink", True)
    f.fertig()
    # Süd- und Ostseite: ANNAHME, im DOM1 durchlaufende Balkone nach Osten
    f = h.front(pt(LU, 0), pt(LU, LV))
    f.wand(0.0, f.l, EG, D2, [fen(f, a, a + 0.95, u + (0.95 if a > 6.0 else 0.0), o, W, a < 6.0) for a in (4.2, 7.4, 10.4) for u, o in OG], W)
    f.feld(0.0, f.l, BO, EG, 0.0, HE)
    f.feld(0.26, f.l - 0.26, 30.7, D2, -0.26, W, innen=True)
    f.kasten(-0.03, f.l + 0.03, D2 - 0.02, D2 + 0.08, -0.3, 0.04, A, True)
    f.fertig()
    f = h.front(pt(LU, LV), pt(3, LV))
    loch = [fen(f, a, a + 2.2, u, o) for a in (1.0, 5.2, 9.4, 13.6, 17.8, 21.4) for u, o in OG]
    f.wand(0.0, f.l, 18.0, D2, loch, W)
    f.feld(LU - 8.9, f.l, BO, 18.0, 0.0, W)
    f.feld(0.26, f.l - 0.26, 30.7, D2, -0.26, W, innen=True)
    f.kasten(-0.03, f.l + 0.03, D2 - 0.02, D2 + 0.08, -0.3, 0.04, A, True)
    for u, _ in OG[1:]:
        for a in (0.6, 12.6):
            balkon(f, a, a + 11.2, u, 2.4)
    f.fertig()
    for u0, u1, v, o in ((0.0, 3.0, 15.1, D1),):
        f = h.front(pt(u1, v), pt(u0, v))
        f.feld(0.0, f.l, BO, o, 0.0, W)
        f.kasten(-0.03, f.l + 0.03, o - 0.02, o + 0.08, -0.3, 0.04, A, True)
        f.fertig()
    f = h.front(pt(3, 15.1), pt(3, LV))
    f.feld(0.0, f.l, BO, D1, 0.0, W, innen=True)
    f.fertig()
    # Staffelgeschoss
    st = [pt(5.3, 12.9), pt(25.0, 12.9), pt(25.0, 2.2), pt(5.3, 2.2)]
    for i in range(4):
        f = h.front(st[(i + 1) % 4], st[i])
        n = max(2, round(f.l / 3.6))
        f.wand(0.0, f.l, 30.2, D3, [fen(f, f.l * (j + 0.5) / n - 0.85, f.l * (j + 0.5) / n + 0.85, 30.45, 32.75) for j in range(n)] if i else [], W)
        f.kasten(-0.03, f.l + 0.03, D3 - 0.02, D3 + 0.08, -0.3, 0.04, A, True)
        f.fertig()
    dach = [pt(3, LV), pt(LU, LV), pt(LU, 0), pt(3, 0)]
    vorb = [pt(0, 15.1), pt(3, 15.1), pt(3, 0), pt(0, 0)]
    for r, u, o, m in ((vorb, 24.1, D1, "SuedKies"), (dach, 30.25, 30.8, "SuedKies"), (st, 33.45, D3, "SuedKies")):
        deckel(s, ort, r, u, m)
        attika_innen(h, r, u, o, W)
    # Hofdeck über der Tiefgarage, 3,6 m über der Straße, bepflanzt. Wände ANNAHME
    deck = [pt(8.9, 21.9), pt(35.6, 21.9), pt(LS, 3.0), pt(LU, 3.0), pt(LU, LV), pt(8.9, LV)]
    deckel(s, ort, deck, 18.0, "SuedKies")
    mantel(s, ort, deck, BO, 18.3, HE)
    attika_innen(h, deck, 18.0, 18.3, HE, 0.2)
    krone(h, deck, 18.3, 0.2, HE)
    mantel(s, ort, innen(dach, 1.7), BO, 30.2, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Tharandter Straße 13
@modell
def bau_th13():
    """Tharandter Straße 13: weißes Bürohaus mit runder Südecke, blauem Glas, Zinkkranz am Dachgeschoss, blauen Ladenfronten und umlaufendem Vordach"""
    h = Haus("bau_th13")
    s, ort, W, B, G = h.s, h.ort, "SuedWeiss", "SuedBlau", "SuedGranit"
    BO, EG, O, D = 9.0, 14.1, 25.45, 28.2
    C, R = (-1813.54, 1093.11), 6.3
    reihen = [(15.5, 17.22), (18.88, 20.55), (22.15, 23.4)]
    kreis = lambda a, r: (C[0] + r * math.sin(math.radians(a)), C[1] - r * math.cos(math.radians(a)))      # noqa: E731
    wt = lambda a, b: (-1821.34 - 0.3651 * a + 0.9313 * b, 1089.97 - 0.9313 * a - 0.3651 * b)               # noqa: E731  Westwand nach Norden, in die Tiefe

    def band(f, a, b, n, u, o, jalousie=False):
        f.fenster(a, b, u, o, W, 0.14, n, (), B, 0.055)
        f.kasten(a - 0.03, b + 0.03, u - 0.06, u, -0.03, 0.07, "SuedZinkblech")
        if jalousie:
            f.kasten(a + 0.04, b - 0.04, u + (o - u) * jalousie, o - 0.02, -0.12, -0.05, "SuedJalousie")
        return (a, b, u, o)

    def laden(f, a, b, n):
        """Blaue Ladenfront mit Oberlichtern"""
        f.fenster(a, b, 10.15, 13.8, G, 0.2, n, (12.95,), B, 0.08)
        return (a, b, 10.15, 13.8)

    def dachrand(f):
        f.feld(0.0, f.l, 24.7, O, -0.25, W, innen=True)
        f.kasten(-0.02, f.l + 0.02, O - 0.02, O + 0.05, -0.28, 0.04, "SuedZinkblech", True)
        for v in (O + 0.32, O + 0.55):
            f.kasten(0.0, f.l, v - 0.018, v + 0.018, -0.22, -0.18, "SuedZinkblech", True)

    def vordach(f, a, b, m=B, tief=1.9):
        f.kasten(a, b, 14.24, 14.3, 0.0, tief, m, True)
        f.kasten(a, b, 14.18, 14.34, tief - 0.06, tief, m, True)
        n = max(1, round((b - a) / 1.4))
        for i in range(n + 1):
            c = min(max(a + (b - a) * i / n, a + 0.04), b - 0.04)
            f.kasten(c - 0.035, c + 0.035, 14.1, 14.24, 0.0, tief - 0.06, m, True)

    def flanke(p, q, gruppen, laeden, dach=None, zu=()):
        """Langseite: gruppen je Geschoss [(von, bis, Scheiben)], unten Granit mit Läden"""
        f = h.front(p, q)
        loch = [band(f, a, b, n, *reihen[g], 0.02 if (g, i) in zu else False) for g, r in enumerate(gruppen) for i, (a, b, n) in enumerate(r)]
        f.wand(0.0, f.l, EG, O, loch, W)
        f.wand(0.0, f.l, BO, EG, [laden(f, *q2) for q2 in laeden], G)
        dachrand(f)
        if dach:
            vordach(f, *dach)
        return f

    NB, SB, NA, SA = (-1834.19, 1056.72), (-1828.27, 1071.78), (-1826.97, 1075.61), (-1821.34, 1089.97)
    OA, OE = (-1804.97, 1092.18), (-1795.38, 1079.96)
    voll = [(0.55, 5.1, 4), (5.8, 10.1, 4), (10.8, 14.9, 4)]
    f = flanke(NA, SA, [voll, voll, [(2.0, 5.15, 3), (5.9, 10.1, 4), (10.8, 14.9, 4)]], [(1.5, 3.4, 2), (6.4, 14.6, 8)], (0.0, 15.4), {(0, 1), (0, 2), (1, 0)})
    f.fertig()
    acht = [(1.45, 5.3, 4), (5.9, 9.6, 4), (10.2, 13.7, 4)]
    f = flanke(NB, SB, [acht, acht, acht], [(2.3, 8.1, 6), (12.2, 13.3, 1)], (0.0, 16.2), {(0, 0), (1, 2)})
    f.feld(14.1, f.l, 22.1, 23.4, 0.012, "SuedLila")
    f.fertig()
    f = flanke(OA, OE, [[(0.2, 4.5, 4), (5.3, 9.5, 4), (10.3, 14.7, 4)]] * 2 + [[(1.4, 4.7, 3), (5.4, 9.5, 4), (10.2, 13.6, 3)]], [(0.6, 4.4, 4), (5.4, 9.4, 4), (10.4, 14.4, 4)], (0.0, 15.5), {(0, 0), (0, 1), (0, 2), (1, 1)})
    f.fertig()
    # Rücksprünge neben Rundung und Langseiten, in Höhe des dritten Obergeschosses helllila abgesetzt
    ecken = [((-1826.97, 1075.61), (-1825.16, 1074.9), (-1826.64, 1071.14), (-1828.27, 1071.78)), (kreis(258.3, R), (-1817.9, 1093.68), (-1819.62, 1089.29), (-1821.34, 1089.97)),
             ((-1804.97, 1092.18), (-1806.17, 1091.24), (-1808.89, 1094.7), kreis(113.1, R))]
    for e in ecken:
        for a, b in zip(e, e[1:]):
            f = h.front(b, a)
            f.feld(0.0, f.l, EG, O, 0.0, W)
            f.feld(0.0, f.l, BO, EG, 0.0, G)
            f.feld(0.0, f.l, 22.1, 23.4, 0.012, "SuedLila")
            dachrand(f)
            f.fertig()
    # runde Ecke: 13 Felder, von links (Westen) gezählt. Die Verglasung reicht je Geschoss zwei Felder weiter nach rechts
    grad = [258.3 - (258.3 - 113.1) * i / 13 for i in range(14)]
    for j in range(13):
        f = h.front(kreis(grad[j], R), kreis(grad[j + 1], R))
        n, loch = f.l, []
        for g, bis in enumerate((6, 8, 10)):
            u, o = reihen[g][0] + (0.05 if g == 2 else 0.0), reihen[g][1] + (0.38 if g == 2 else 0.05)
            if j <= bis:
                loch.append((0.0, n, u, o + 0.42))
                f.feld(0.0, n, u, o, -0.1, "GlasHaus", True)
                f.kasten(0.0, n, o, o + 0.3, -0.12, 0.05, W, True)              # Kasten der Jalousie
                f.kasten(0.0, n, o + 0.3, o + 0.42, -0.12, 0.0, B)
                for q in ((0.0, 0.1), (n - 0.1, n)):
                    f.kasten(*q, u, o, -0.1, 0.02, B)
                for q in ((u, u + 0.09), (o - 0.09, o), (o - 0.5, o - 0.44)):
                    f.kasten(0.1, n - 0.1, *q, -0.1, -0.02, B)
                if (g, j) in ((1, 7), (1, 8), (1, 6), (0, 6), (0, 4), (2, 9), (2, 10)):
                    f.kasten(0.11, n - 0.11, u + 0.2, o, -0.09, -0.03, "SuedJalousie")
                oben = 25.4 if g == 2 else reihen[g + 1][0]
                f.kasten(0.0, n, o + 0.42, oben, -0.05, 0.02, "SuedBlaupaneel") if g == 2 or j <= bis else None
                for q in ((0.0, 0.06), (n - 0.06, n)):
                    f.kasten(*q, o + 0.42, oben, 0.0, 0.05, B)
                loch.append((0.0, n, o + 0.42, oben))
            elif (g, j) in ((0, 9), (0, 10), (1, 10)):
                loch.append(band(f, 0.3, n - 0.3, 1, *reihen[g], 0.02))
        f.wand(0.0, n, EG, O, loch, W)
        dachrand(f)
        m = "SuedZinkblech" if 2 < j < 10 else B
        ecke = [kreis(grad[j], R), kreis(grad[j + 1], R), kreis(grad[j + 1], R + 1.9), kreis(grad[j], R + 1.9)]
        h.eben([(*q, 14.3) for q in ecke], m)
        h.eben([(*q, 14.24) for q in ecke], m, (0, 0, -1))
        rand = h.front(ecke[3], ecke[2])
        rand.kasten(0.0, rand.l, 14.16, 14.34, -0.08, 0.0, m, True)
        rand.fertig()
        f.kasten(n / 2 - 0.035, n / 2 + 0.035, 14.1, 14.24, 0.0, 1.85, m, True)
        if j in (1, 2, 9, 10):
            f.wand(0.0, n, BO, EG, [laden(f, 0.06, n - 0.06, 1)], G)
        elif j in (5, 6):                                                      # Eingang, 1,2 m zurück
            f.wand(0.0, n, BO, EG, [(0.0, n, 10.02, 13.7)], G)
            f.feld(0.0, n, 10.02, 13.7, -1.2, "GlasHaus", True)
            for q in ((0.0, 0.09, 10.02, 13.7), (n - 0.09, n, 10.02, 13.7), (0.0, n, 13.6, 13.7), (0.0, n, 12.6, 12.75), (0.0, n, 10.02, 10.35)):
                f.kasten(*q, -1.22, -1.1, B)
            flaeche(f.g, [(0.0, -1.2, 13.7), (-n, -1.2, 13.7), (-n, 0.0, 13.7), (0.0, 0.0, 13.7)], G)
            a = 0.0 if j == 5 else n
            q = [(-a, -1.2, 10.02), (-a, -1.2, 13.7), (-a, 0.0, 13.7), (-a, 0.0, 10.02)]
            flaeche(f.g, q[::-1] if j == 6 else q, G)
        else:
            f.feld(0.0, n, BO, EG, 0.0, G)
        f.fertig()
    # Seiten zum Hof: ANNAHME, Fensterbänder wie vorn, unten verputzt
    hof = [(-1834.19, 1056.72), (-1816.45, 1049.74), (-1816.0, 1049.88), (-1810.34, 1064.19), (-1815.7, 1066.31), (-1814.01, 1070.58), (-1798.18, 1064.33), (-1794.36, 1074.0), (-1794.58, 1074.42), (-1795.82, 1075.04),
           (-1795.02, 1077.15), (-1796.49, 1079.08), (-1795.38, 1079.96)]
    for a, b in zip(hof, hof[1:]):
        f = h.front(b, a)
        if f.l > 4.0:
            k = max(1, round(f.l / 4.8))
            loch = [band(f, f.l * (i + 0.5) / k - 1.6, f.l * (i + 0.5) / k + 1.6, 3, *r) for i in range(k) for r in [(11.4, 13.1), *reihen]]
            f.wand(0.0, f.l, BO, O, loch, W)
        else:
            f.feld(0.0, f.l, BO, O, 0.0, W)
        dachrand(f)
        f.fertig()
    bogen_r = lambda r: [kreis(a, r) for a in reversed(grad)]                  # noqa: E731
    ring = hof[5:] + [OA, (-1806.17, 1091.24), (-1808.89, 1094.7)] + bogen_r(R) + [(-1817.9, 1093.68), (-1819.62, 1089.29), SA, NA, (-1825.16, 1074.9), (-1826.64, 1071.14), SB] + hof[:5]
    deckel(s, ort, ring, 24.75, "SuedKies")
    mantel(s, ort, [wt(-3.0, 3.6), wt(33.0, 3.6), wt(33.0, 17.0), wt(21.0, 17.0), wt(21.0, 12.9), wt(13.5, 12.9), wt(13.5, 27.0), wt(5.0, 27.0), wt(-9.0, 7.0)][::-1], BO, 24.7, "SuedDunkel")
    # Dachgeschoss, 1,8 m zurückgesetzt, mit Kranz aus Zinkblech
    dg = [wt(15.3, 29.2), (-1795.97, 1074.65), (-1796.49, 1079.08), (-1806.17, 1091.24)] + [kreis(a, 4.6) for a in reversed(grad)] + [wt(26.4, 1.85), wt(26.4, 15.9), wt(20.0, 15.9), wt(20.0, 13.9), wt(15.3, 13.9)]
    for i in range(len(dg)):
        f = h.front(dg[(i + 1) % len(dg)], dg[i])
        k = max(1, round(f.l / 1.45))
        loch = []
        for j in range(k):
            m = f.l * (j + 0.5) / k
            if f.l > 0.8 and (f.l < 3.0 or j % 5 != 4):
                w = min(0.48, f.l / k / 2 - 0.12)
                f.fenster(m - w, m + w, 25.0, 27.1, W, 0.1, 1, (26.6,), B, 0.055)
                loch.append((m - w, m + w, 25.0, 27.1))
        f.wand(0.0, f.l, 24.7, 27.3, loch, W)
        f.fertig()
    kranz = innen(dg, -0.35)
    unten(h, kranz, 27.18, "SuedPutzhell")
    mantel(s, ort, kranz, 27.18, D, "SuedZinkblech")
    deckel(s, ort, kranz, D - 0.12, "SuedKies")
    attika_innen(h, kranz, D - 0.12, D, "SuedZinkblech", 0.12)
    krone(h, kranz, D, 0.12, "SuedZinkblech")
    aufbau = [wt(14.2, 12.8), wt(14.2, 7.0), wt(21.4, 7.0), wt(21.4, 12.8)]
    mantel(s, ort, aufbau, D - 0.2, 30.55, "SuedZinkblech", "SuedKies")
    return s


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, fn in MODELLE.items():
        if names and name not in names:
            continue
        L.reset()
        stoffe()
        L.finish(name, [build(fn(), name, smooth_angle=30)], fn.__doc__.strip())


if __name__ == "__main__":
    main()
