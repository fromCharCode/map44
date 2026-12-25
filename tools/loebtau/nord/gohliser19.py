"""Gohliser Straße 19 und 25, zwei freistehende Mietshäuser auf der Westseite nahe der Grumbacher Straße.

Von beiden gibt es kein freies Foto der Straßenseite. Belegt sind nur Dinge, die von oben zu sehen oder vermessen sind: Umriss, Dachform und Höhen (LoD2, DOM1), helle Wände, Fensterachsen und Loggien der Nord- und
Südseiten sowie die Lage aller Gauben (Orthophotos 2012 bis 2025, Achsen auf etwa 0,4 m genau). Die Straßenfronten sind als schlichte ANNAHME ohne Schmuck angelegt.
"""
import math

import numpy as np

from fotos22 import kellerfenster
from gohliser26 import lot
from gohliser import neue_ecken
from haus import e, flaeche, rahmen, st
from nachbarn import fallrohre

W = "Sandstein"


def stueck(p, q, *laengen):
    """Strecke p-q an den genannten Längen teilen: Liste der Teilstrecken"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    u = (q - p) / math.dist(p, q)
    k = [p, *[p + u * w for w in laengen], q]
    return [(tuple(map(float, a)), tuple(map(float, b))) for a, b in zip(k, k[1:])]


def ansatz(T, K, reihen, oben=None):
    """Gemeinsame Angaben der Fronten: Sockel, Gurte und Fenstermaße"""
    return dict(sockel=1.10, sockelstoff="Sockelstein", stein=W, rahmen="Fensterweiss", tuer="Holzbraun", teilung="T", b=0.98, oben=oben or T, baender=[(4.62, 0.26, 0.07), (8.02, 0.10, 0.04), (T - 0.62, 0.10, 0.03)],
                reihen=[dict(y=y, stoff=K, br=0.85, fh=fh, gw=0.15) for y, fh in reihen])


def baenke(h, s, f, xs, ys):
    if s < 2:
        h.pilaster(s, *f, [(x - 0.68, x + 0.68, y + 0.72, y + 0.84) for x in xs for y in ys], W, 0.11)


def bis_ecke(f, g):
    """Länge auf der Front f (ab ihrem Anfang) bis zum Schnitt mit der Geraden durch die Front g"""
    p, q, a, b = (np.asarray(w, float) for w in (*f, *g))
    u, w = (q - p) / math.dist(p, q), b - a
    return float(((a[0] - p[0]) * w[1] - (a[1] - p[1]) * w[0]) / (u[0] * w[1] - u[1] * w[0]))


def wangen(h, s, f, stoff, T, H, vor=0.0, steig=0.33, mans=2.7):
    """Seitenwände eines vollen Dachgeschosses, neben dem die Mansarde beginnt. H: Dachhöhe an der Wand, vor: Vorsprung vor die Nachbarfronten, steig: Neigung des oberen Dachs"""
    n, R, L = h.netze[s], rahmen(h, f), math.dist(*f)
    t = vor + (H - T + steig * vor) / (mans - steig)
    for x, vz in ((0.0, -1), (L, 1)):
        flaeche(n, stoff, [R.p(x, T - 0.3, 0.0), R.p(x, H, 0.0), R.p(x, H + steig * t, t), R.p(x, H + steig * t - 0.3, t), R.p(x, T - 0.3, vor + 0.01)], st(0.45, 1.0), R.u * vz)


def gohliser19(h):
    """Gohliser Straße 19: weißer Putzbau mit Schieferdach, zur Straße in der Mitte ein volles viertes Geschoss mit kleinem Dreiecksgiebel, sonst Mansarde mit Gauben.
    Belegt: Umriss, Höhen, Dachform, Farbe, fünf Fensterachsen der Nord- und Südseite, Gauben. ANNAHME: Fenster und Schmuck der Straßen- und der Hofseite, Lage des Eingangs. Balkone im Hof weggelassen"""
    T, K, H, RE = 11.70, "Putzweiss", 14.45, ((1.10, 1.75), (4.95, 1.80), (8.25, 1.70))
    sw, s1, s2, so, no, n1, n2, nw = (-2440.23, 422.71), (-2433.30, 421.10), (-2433.40, 420.73), (-2424.30, 418.60), (-2428.06, 402.59), (-2437.39, 404.79), (-2437.49, 404.34), (-2444.14, 405.89)
    S1, S2, N1, N2, WE = [sw, s1], [s2, so], [no, n1], [n2, nw], [nw, sw]
    O1, O2, O3 = stueck(so, no, 2.5, 13.45)
    A, B = ansatz(T, K, RE), ansatz(T, K, (*RE, (11.70, 1.45)), H)
    xs1, xs2, xn1, xn2, xw = (1.85, 4.35, 5.45), (1.0, 3.0, 6.6), (3.0, 6.5, 8.4), (1.50, 2.60, 5.05), (2.0, 5.1, 8.6, 12.0, 15.2)
    xo = (1.25, 3.36, 5.475, 7.59, 9.70)
    # Die Traufkanten der westlichen Hausteile laufen über die Rücksprünge hinweg bis zur Straßenecke
    h.front(*S1, {**A, "steillang": (0.0, bis_ecke(S1, O1)), "achsen": [e(x) for x in xs1]})
    h.front(*S2, {**A, "steilbis": False, "achsen": [e(x) for x in xs2]})
    h.front(*O1, {**A, "steilbis": (-0.7, 2.5), "steillang": (bis_ecke(O1, S1), 2.5), "achsen": [e(1.30)]})
    h.front(*O2, {**B, "steilbis": False, "achsen": [e(x) for x in xo]})
    h.front(*O3, {**A, "steilbis": (0.0, 3.7), "steillang": (0.0, bis_ecke(O3, N2)), "achsen": [e(1.50)]})
    h.front(*N1, {**A, "steilbis": False, "achsen": [e(x) for x in xn1]})
    h.front(*N2, {**A, "steillang": (bis_ecke(N2, O3), math.dist(*N2)), "achsen": [e(x) for x in xn2]})
    h.front(*WE, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.15, ab=0.45, bis=2.9)} if x == 8.6 else {}) for x in xw]})
    zug = [O1[1], so, s2, s1, sw, nw, n2, n1, no, O3[0]]

    def oben(h, s):
        h.traufgesims(s, zug[::-1], T, W, vor_=0.42, hoch=0.40)
        h.traufgesims(s, O2, H, W, vor_=0.36, hoch=0.36, ende=0.10)
        for f, xs in ((S1, xs1), (S2, xs2), (O1, (1.30,)), (O2, xo), (O3, (1.50,)), (N1, xn1), (N2, xn2), (WE, [x for x in xw if x != 8.6])):
            baenke(h, s, f, xs, [y for y, _ in RE] + ([11.70] if f is O2 else []))
            kellerfenster(h, s, f, xs, 0.35, 0.62, 0.40)
        wangen(h, s, O2, K, T, 14.62)
        h.giebel(s, *O2, [(3.975, 0.0), (5.475, 0.95), (6.975, 0.0)], K, [], y=H, tiefe=2.2, first=(5.475, 0.95), kante=0.12)
        for f, x, zwei in ((S1, 1.85, False), (S1, 4.90, True), (S2, 1.0, False), (S2, 3.0, False), (S2, 6.6, False), (N1, 3.0, False), (N1, 6.5, False), (N1, 8.4, False), (N2, 2.05, True), (N2, 5.05, False),
                           (WE, 3.4, False), (WE, 7.0, False), (WE, 9.5, False), (WE, 12.1, False), (WE, 15.3, False), (O1, 1.20, False), (O3, 1.70, False)):
            h.gaube(s, *f, x, T + 0.62, 1.70 if zwei else 0.86, 1.10, t={id(S2): -0.26, id(N1): -0.33}.get(id(f), 0.12), tief=2.0, stoff="Schiefer", stein="Attika", giebel=True, doppel=zwei, kopf=0.16)
        fallrohre(h, s, S1, (math.dist(*S1) - 0.12,), T)
        fallrohre(h, s, O2, (0.12, 10.83), T)
        fallrohre(h, s, N2, (0.12,), T)
    return dict(traufe=T, dach="Schieferplatte", mansardstoff="Schiefer", zutaten=[oben])


def gohliser25(h):
    """Gohliser Straße 25: heller Putzbau mit Schieferdach, zur Straße ein breiter Mittelrisalit mit viertem Geschoss und großem Dreiecksgiebel, an den Ostenden der Seiten Loggien.
    Belegt: Umriss, Höhen, Dachform mit Quergiebel, Farbe, Fensterachsen und je zwei Loggien der Nord- und Südseite, Gauben. ANNAHME: Fenster und Schmuck der Straßen- und der Hofseite, Lage des Eingangs, Tiefe der Loggien.
    Die Dachterrasse auf der Hofseite ist weggelassen, dort liegt ein flach geneigtes Dach"""
    T, K, H, RE = 11.60, "PutzHell", 14.05, ((1.10, 1.75), (4.90, 1.80), (8.20, 1.70))
    sw, a, b, c, d, so = (-2463.38, 321.77), (-2459.46, 320.86), (-2459.35, 321.36), (-2453.04, 319.90), (-2453.15, 319.35), (-2447.65, 318.12)
    o1, o2, o3, o4, no = (-2448.37, 314.95), (-2447.91, 314.83), (-2450.15, 305.27), (-2450.57, 305.36), (-2451.28, 302.37)
    n1, n2, n3, n4, nw = (-2456.79, 303.66), (-2456.90, 303.17), (-2463.29, 304.63), (-2463.18, 305.16), (-2467.08, 306.05)
    alt = (a, d, o1, o4, n1, n4)
    a, d, o1, o4, n1, n4 = lot(a, sw, so), lot(d, sw, so), lot(o1, so, no), lot(o4, so, no), lot(n1, no, nw), lot(n4, no, nw)
    neue_ecken(h, list(zip(alt, (a, d, o1, o4, n1, n4))))
    w1, w2, w3, w4 = lot((-2465.84, 311.30), nw, sw), (-2466.75, 311.53), (-2465.39, 317.41), lot((-2464.46, 317.19), nw, sw)
    neue_ecken(h, [((-2465.84, 311.30), w1), ((-2464.46, 317.19), w4)])
    S1, SM, S2, O1, OM, O2, N1, NM, N2, W1, WM, W2 = [sw, a], [b, c], [d, so], [so, o1], [o2, o3], [o4, no], [no, n1], [n2, n3], [n4, nw], [nw, w1], [w2, w3], [w4, sw]
    A = dict(ansatz(T, K, RE), dachteile=(max(range(len(h.teile)), key=lambda i: len(h.teile[i]["roof"])),))      # der Vorbau im Westen behält sein eigenes Dach
    vorbau = next(b for b in h.teile if b is not h.haupt)
    u = np.subtract(w3, w2) / math.dist(w2, w3)
    ein = np.array([u[1], -u[0]]) * (0.94 + 2.15 / 2.7)                # das Vorbaudach steigt bis auf die Mansardfläche dahinter
    e1, e2, e3, e4 = ((*w2, 11.85), (*w3, 11.85), (*(np.array(w3) + ein), 13.75), (*(np.array(w2) + ein), 13.75))
    vorbau["roof"] = [float(w) for x, z, y in (e1, e2, e3, e1, e3, e4) for w in (x, y - vorbau["ref"] + h.ref, z)]
    vorbau["eave"] = h.haupt["eave"] = T - 0.06
    B, V = ansatz(T, K, (*RE, (11.60, 1.45)), H), ansatz(T, K, RE, 11.80)
    LO, L1 = math.dist(*OM), math.dist(*O1)
    log = {g: dict(art="loggia", bb=2.6, b=0.86, bogen="gerade", platte=0, ab=0.95, bis=3.35 if g == 0 else 2.85) for g in (0, 1)}
    xm, xo, xw = (1.18, 3.26, 5.34), (1.45, 3.75, 6.07, 8.37), (1.05, 3.02, 4.99)
    h.front(*S1, {**A, "achsen": [e(2.0)]})
    h.front(*SM, {**A, "steilbis": False, "achsen": [e(x) for x in xm]})
    h.front(*S2, {**A, "achsen": [e(2.85, je=log)]})
    h.front(*O1, {**A, "steilbis": (-1.0, L1), "achsen": [e(1.60)]})
    h.front(*OM, {**B, "steilbis": False, "achsen": [e(x) for x in xo]})
    h.front(*O2, {**A, "steilbis": (0.0, 4.1), "achsen": [e(1.50)]})
    h.front(*N1, {**A, "achsen": [e(2.80, je=log)]})
    h.front(*NM, {**A, "steilbis": False, "achsen": [e(x) for x in xm]})
    h.front(*N2, {**A, "achsen": [e(1.95)]})
    h.front(*W1, {**A, "achsen": [e(1.45), e(3.90)]})
    h.front(*WM, {**V, "steilbis": False, "achsen": [e(x, je={0: dict(art="tuer", b=1.15, ab=0.45, bis=2.9)} if x == 3.02 else {}) for x in xw]})
    h.front(*W2, {**A, "achsen": [e(2.35)]})
    zug = [o1, so, d, c, b, a, sw, w4, w3, w2, w1, nw, n4, n3, n2, n1, no, o4]

    def oben(h, s):
        h.traufgesims(s, zug[::-1], T, W, vor_=0.42, hoch=0.40)
        wangen(h, s, OM, K, T, 14.0, vor=0.45)
        n, R, LV = h.netze[s], rahmen(h, WM), math.dist(*WM)
        for x, vz in ((0.0, -1), (LV, 1)):        # Seiten des Vorbaudachs
            flaeche(n, "Schiefer", [R.p(x, T - 0.1, 0.0), R.p(x, 11.85, 0.0), R.p(x, 13.75, 0.94 + 2.15 / 2.7), R.p(x, T - 0.1, 0.94)], st(0.42, 1.0), R.u * vz)
        h.giebel(s, *OM, [(0.0, 0.0), (LO / 2, 2.75), (LO, 0.0)], K, [(LO / 2 + vz * 0.75, 0.62, H + 0.55, H + 1.65, "gerade") for vz in (-1, 1)], y=H, tiefe=8.5, first=(LO / 2, 2.75), kante=0.20)
        for f, xs in ((S1, (2.0,)), (SM, xm), (O1, (1.60,)), (OM, xo), (O2, (1.50,)), (NM, xm), (N2, (1.95,)), (W1, (1.45, 3.90)), (WM, (1.05, 4.99)), (W2, (2.35,))):
            baenke(h, s, f, xs, [y for y, _ in RE] + ([11.60] if f is OM else []))
            kellerfenster(h, s, f, xs, 0.35, 0.62, 0.40)
        for f, xs, t in ((S1, (2.0,), 0.12), (SM, xm, 0.60), (S2, (3.3,), 0.12), (N1, (2.3,), 0.12), (NM, xm, 0.60), (N2, (1.95,), 0.12), (O1, (1.55,), 0.12), (O2, (1.45,), 0.12), (W1, (1.45, 3.90), 0.12), (W2, (2.35,), 0.12)):
            for x in xs:
                h.gaube(s, *f, x, T + 0.62, 0.86, 1.10, t=t, tief=2.0, stoff="Schiefer", stein="Attika", giebel=True, kopf=0.16)
        fallrohre(h, s, S1, (0.15, math.dist(*S1) - 0.12), T)
        fallrohre(h, s, S2, (0.12,), T)
        fallrohre(h, s, N1, (math.dist(*N1) - 0.12,), T)
        fallrohre(h, s, N2, (0.12,), T)
    return dict(traufe=T, dach="Schieferplatte", mansardstoff="Schiefer", dachloch=[(OM, 0.0, LO, 0.45)], rueckwand=K, rueckreihen=(1.10, 4.90, 8.20), zutaten=[oben])


G19 = {"HXUP": (["HXUP"], "408_5654", gohliser19), "H6gO": (["H6gO"], "408_5654", gohliser25)}
