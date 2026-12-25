"""Gohliser Straße 26, Mietshaus in rotem Klinker nördlich des Eckhauses Nr. 24.

Belege: zwei freie Straßenbilder von KartaView (15.05.2017, von Südwesten und Westen), eingemessen über Grundriss und Gelände (2,3 und 4,5 px Restfehler bei 1.600 px Breite); Orthophotos 2009 bis 2025
(Mittelvorlage und Fenster der Südseite, zwei Fensterachsen der Nordseite, Lage der Gauben); DOM1 und LoD2 (Dachknick, First).
"""
import math

import numpy as np

from fotos22 import freitreppe, kellerfenster
from gohliser import neue_ecken
from haus import e
from nachbarn import fallrohre
from platz import bankkonsolen

W = "Sandstein"
# (Unterkante, Höhe) der Sandsteinbänder im Klinker, an beiden Bildern gemessen
BAENDER = ((2.76, 0.15), (3.43, 0.15), (4.08, 0.14), (4.70, 0.14), (7.82, 0.13), (10.86, 0.14))


def lot(p, a, b):
    """Fußpunkt von p auf der Geraden durch a und b"""
    u, w = np.subtract(b, a), np.subtract(p, a)
    return tuple(float(x) for x in np.asarray(a) + u * (w @ u) / (u @ u))


def fenster(h, s, f, xs, brust=False, schlicht=False):
    """Zutaten der Fensterachsen: Brüstungsfeld unter dem Erdgeschossfenster, Bank und Verdachung im ersten, Bank im zweiten Obergeschoss"""
    h.pilaster(s, *f, [(x - 0.55, x + 0.55, 2.31, 2.76) for x in xs], W, 0.03)
    if s == 2:
        return
    h.pilaster(s, *f, [(x - 0.44, x + 0.44, 2.38, 2.68) for x in xs], "Werkstein", 0.045)
    h.pilaster(s, *f, [(x - 0.60, x + 0.60, 2.76, 2.88) for x in xs], W, 0.07)
    h.pilaster(s, *f, [(x - 0.66, x + 0.66, 9.09, 9.20) for x in xs], W, 0.12)
    if schlicht:
        h.pilaster(s, *f, [(x - 0.66, x + 0.66, 6.02, 6.13) for x in xs], W, 0.12)
        return
    h.pilaster(s, *f, [(x - 0.66, x + 0.66, 7.95, 8.24) for x in xs], W, 0.05)
    h.pilaster(s, *f, [(x - 0.73, x + 0.73, 8.24, 8.32) for x in xs], W, 0.13)
    h.pilaster(s, *f, [(x - 0.79, x + 0.79, 8.32, 8.42) for x in xs], W, 0.21)
    if brust:                                     # Endrisalite: Steinfeld bis auf das Gurtgesims
        h.pilaster(s, *f, [(x - 0.67, x + 0.67, 5.44, 6.01) for x in xs], W, 0.05)
        h.pilaster(s, *f, [(x - 0.45, x + 0.45, 5.53, 5.90) for x in xs], "Werkstein", 0.065)
        h.pilaster(s, *f, [(x - 0.79, x + 0.79, 6.01, 6.13) for x in xs], W, 0.17)
    else:
        bankkonsolen(h, s, f, xs, 6.02, 1.56)


def gohliser26(h):
    """Gohliser Straße 26: roter Klinker mit Sandsteinbändern, zwei flache Endrisalite, hellblaue Fensterrahmen, Mansarddach mit steinernen Doppelgauben.
    Belegt: Westfront mit sechs Achsen, Geschosshöhen, Bänder, Verdachungen, Traufe 12,0 m, eine Gaube je zwei Achsen, geschlossene Seitenwände, zwei Fensterachsen in der Mitte der Süd- und der Nordseite.
    ANNAHME: Hofseite mit Eingang, Fenstermaße der Süd- und Nordseite, Breite der Gauben außerhalb der Westfront"""
    T, K, F = 12.0, "KlinkerHell", "Fensterazur"
    so, m0, m1, m2, m3, sw = (-2413.52, 310.14), (-2417.16, 310.97), (-2417.04, 311.47), (-2422.02, 312.62), (-2422.13, 312.15), (-2427.37, 313.35)
    a, b, c, d, nw, no = (-2428.24, 309.57), (-2427.82, 309.42), (-2429.71, 301.21), (-2430.14, 301.30), (-2431.05, 297.28), (-2417.18, 294.11)
    # Eckpunkte des Katasters genau auf die Fluchten legen, sonst klafft das Mansarddach an der Ecke
    alt = (m3, m0, a, d)
    m3, m0, a, d = lot(m3, sw, so), lot(m0, sw, so), lot(a, nw, sw), lot(d, nw, sw)
    neue_ecken(h, list(zip(alt, (m3, m0, a, d))))
    S1, SM, S2, O, N, W1, WM, W2 = [sw, m3], [m2, m1], [m0, so], [so, no], [no, nw], [nw, d], [c, b], [a, sw]
    # Eigenes Dach: Das LoD2 lässt an der Südwestecke eine Lücke. First und Knickhöhe von dort, Vorlage der Südseite mit abgeschleppt
    f0, f1, kn = (-2421.68, 305.03), (-2422.30, 302.33), 14.29
    dach = [((sw, kn), (so, kn), (f0, 18.32)), ((so, kn), (no, kn), (f1, 18.32)), ((so, kn), (f1, 18.32), (f0, 18.32)), ((no, kn), (nw, kn), (f1, 18.32)), ((nw, kn), (sw, kn), (f0, 18.32)), ((nw, kn), (f0, 18.32), (f1, 18.32)),
            ((m2, kn - 0.24), (m1, kn - 0.24), (m0, kn)), ((m2, kn - 0.24), (m0, kn), (m3, kn))]
    h.teile[:] = [h.haupt]
    h.haupt["roof"] = [w for d in dach for (x, z), y in d for w in (x, y, z)]
    LM, LO, LN = math.dist(*SM), math.dist(*O), math.dist(*N)
    A = dict(sockel=2.05, sockelstoff=W, stein=W, rahmen=F, tuer="Holzbraun", teilung="T", b=0.95, oben=T, baender=[(y, z, 0.02) for y, z in BAENDER], reihen=[
        dict(y=2.05, stoff=K, br=0.83, fh=1.86, gw=0.10, leibung=0.24), dict(y=5.44, stoff=K, br=0.69, fh=1.65, gw=0.18), dict(y=8.45, stoff=K, br=0.75, fh=1.65, gw=0.18)])
    xm, xs, xn, xo = (1.16, 3.26, 5.31, 7.36), (1.60, 3.52), (5.55, 7.55), (3.1, 5.6, 8.3, 11.4, 14.1)
    schmal = dict(b=0.90)
    h.front(*S1, {**A, "achsen": []})
    h.front(*SM, {**A, "steilbis": False, "achsen": [e(x, **schmal) for x in xs]})
    h.front(*S2, {**A, "achsen": []})
    h.front(*O, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.15, ab=1.15, bis=3.75)} if x == 8.3 else {}) for x in xo]})
    h.front(*N, {**A, "achsen": [e(x, **schmal) for x in xn]})
    h.front(*W1, {**A, "achsen": [e(2.08, je={0: dict(b=1.02)})]})
    h.front(*WM, {**A, "steilbis": False, "achsen": [e(x) for x in xm]})
    h.front(*W2, {**A, "achsen": [e(1.95, je={0: dict(b=1.02)})]})
    alle = (S1, SM, S2, O, N, W1, WM, W2)
    zug = [no, nw, d, c, b, a, sw, m3, m2, m1, m0, so, no]

    def oben(h, s):
        h.traufgesims(s, zug, 5.44, W, vor_=0.20, rinne=False, hoch=0.30, ende=0.03)
        h.traufgesims(s, zug, 11.50, W, vor_=0.05, rinne=False, hoch=0.10, ende=0.02)
        h.traufgesims(s, zug, T, W, vor_=0.44, hoch=0.36)
        for f in alle:
            L = math.dist(*f)
            h.pilaster(s, *f, [(0.0, L, 2.05, 2.22)], W, 0.10)
            if s < 2:
                h.pilaster(s, *f, [(0.0, L, 2.22, 2.31)], W, 0.05)
        fenster(h, s, WM, xm)
        fenster(h, s, W1, (2.08,), brust=True)
        fenster(h, s, W2, (1.95,), brust=True)
        fenster(h, s, SM, xs)
        fenster(h, s, N, xn, schlicht=True)
        fenster(h, s, O, [x for x in xo if x != 8.3], schlicht=True)
        for f, xs_ in ((WM, xm), (W1, (2.08,)), (W2, (1.95,)), (SM, xs), (N, xn), (O, (3.1, 5.6, 11.4, 14.1)), (S1, (2.3,))):
            kellerfenster(h, s, f, xs_, 1.20, 0.62, 0.50)
        # Steinerne Gauben mit flachem Schieferdach
        art = dict(tief=2.2, stoff="Schiefer", stein=W, giebel=False, rahmen=F, gesims=True, kopf=0.28)
        for f, x, zwei in ((WM, 2.21, True), (WM, 6.33, True), (W1, 2.08, True), (W2, 1.95, True), (N, 3.1, False), (N, 5.7, False), (N, 7.7, False), (N, 11.6, False),
                           (O, 3.1, False), (O, 8.35, False), (O, 11.5, False), (O, 14.4, False), (S1, 2.5, False), (S2, 1.9, False)):
            h.gaube(s, *f, x, 12.72, 1.42 if zwei else 0.74, 0.98, doppel=zwei, t=-0.32 if f is WM else 0.10, **art)
        for x in (1.0, LM / 2, LM - 1.0):
            h.gaube(s, *SM, x, 12.72, 0.74, 0.98, t=0.55, **art)
        fallrohre(h, s, WM, (0.12, math.dist(*WM) - 0.12), T)
        fallrohre(h, s, S1, (math.dist(*S1) - 0.12,), T)
        fallrohre(h, s, S2, (0.12,), T)
        fallrohre(h, s, N, (0.15, LN - 0.15), T)
        fallrohre(h, s, O, (0.15, LO - 0.15), T)
        freitreppe(h, s, O, 8.3, 1.7, 1.15, stufen=7)
    return dict(traufe=T, dach="Schieferplatte", mansardstoff="Schiefer", zutaten=[oben])


G26 = {"Ffhz": (["Ffhz"], "408_5654", gohliser26)}
