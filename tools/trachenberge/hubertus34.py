"""Hubertusstraße 32 und 34, spiegelgleiches Doppelhaus der Zeit um 1900 (zwei Bauteile der Karte, ein Modell).

Belegt
  Freie Fotos „Dresden, Hubertusstraße 34“ (Reihe 17.6.2.40-020139) und „Hubertusstraße 32-34 Dresden“ 01 bis 05 (Wikimedia Commons, nur angesehen): honiggelber Klinker über hohem Bruchsteinsockel,
  Eckrisalite mit geschweiftem Ziergiebel und Drillingsfenster, darunter Austritte mit grünem Gitter, Rücklagen mit drei Achsen, Dreiecksverdachung im ersten Obergeschoss, heller Putzfries unter der
  Traufe, zwei schmale Risalite mit achteckigem Aufbau und Zwiebelhaube, dazwischen Loggien, Schiefermansarde mit Gauben, grüne Fenster, fast fensterlose Nordseite. Südlich von Nr. 32 zweiflügliges grünes Gittertor zwischen Steinpfosten, dann ein Stück Klinkermauer und ein dunkler Zaun (Bild 05).
  Grundriss: LoD2. DOM1 (GeoSN): Oberdach im Mittel 0,58 m je Meter bis 17,7 m, Hauben 5 m neben der Mitte. Orthophotos: helle Hauben, Gaubenreihe zum Hof.
ANNAHME: Höhe der Traufe (12,2 m, aus den Verhältnissen der Fotos), Tiefe der Risalite, Hofseite, Südseite, Zahl der Hofgauben, Maße von Tor und Mauer, Muster des Torgitters. Haustüren sind auf keinem Foto der Straßen- und Nordseite zu sehen,
  sie sitzen deshalb am Hof.
"""
import math

import numpy as np

from bau import gelaender, st
from fotos22 import kellerfenster
from grundlage import klotz, richtung
from haus import UP, auf, e, d, flaeche, oeffnung, rahmen
from nachbarn import fallrohre
from suedhaeuser import Mansarde

GIDS = ["I2oH", "Gvwv"]
KACHEL = "410_5660"
TOR = [(-352.13, -4433.88), (-356.06, -4424.53)]             # Ecke von Nr. 32 bis Ecke von Nr. 30 im LoD2


def hubertus34(h):
    """Hubertusstraße 32 und 34: Doppelhaus aus gelbem Klinker mit zwei Ziergiebeln und zwei Zwiebelhauben, siehe hubertus34.py"""
    NW, NO, SO, SW = (-338.61, -4467.23), (-325.67, -4461.92), (-339.37, -4428.64), (-352.13, -4433.88)
    T, KN = 12.20, 14.50
    K, STEIN, SOCKEL, FRIES, GRUEN = "KlinkerTrachen", "Sandstein", "Quaderstein", "Putzcreme", "Fenstergruen"
    W, O, NF, SF = [NW, SW], [SO, NO], [NO, NW], [SW, SO]
    L, LO, LN, LS = (math.dist(*f) for f in (W, O, NF, SF))
    m = Mansarde(h, [NW, SW, SO, NO], [1.5] * 4, T, KN, 0.58, [[0, 1, 2, 3]])
    h.haupt["rings"] = [[NW, SW, SO, NO][::-1]]
    aus = lambda f, x, t: tuple(np.asarray(auf(f, x)) - innen_(f) * t)                             # noqa: E731  Punkt t Meter vor der Front
    def innen_(f):
        u = np.subtract(f[1], f[0]) / math.dist(*f)
        return np.array([u[1], -u[0]])
    stueck = lambda f, a, b, t: [aus(f, a, t), aus(f, b, t)]                                       # noqa: E731
    G, R1, KU, VG, VK = 4.60, 11.27, 14.67, 0.30, 0.35                                             # Grenzen von Giebelrisalit, Rücklage und Haubenrisalit, Vorsprünge
    yg = (1.25, 4.90, 8.25)
    reihen = [dict(y=yg[0], stoff=K, br=0.85, fh=2.00, gw=0.16), dict(y=yg[1], stoff=K, br=0.85, fh=1.90, gw=0.15), dict(y=yg[2], stoff=K, br=0.85, fh=1.75, gw=0.15)]
    A = dict(sockel=2.0, sockelstoff=SOCKEL, stein=STEIN, rahmen=GRUEN, teilung="T", b=0.98, oben=T, baender=[(4.62, 0.24, 0.10), (11.10, 0.12, 0.04)], reihen=reihen, steilbis=False)
    austritt = dict(art="balkon", drilling=True, b=0.95, b2=0.50, luft=0.18, bt=0.85, gitter="Gittergruen", dach="gerade")
    giebel = {**A, "achsen": [e(1.28, b=1.10, je={0: dict(form="segment", fh=2.25, gw=0.22), 1: dict(art="-"), 2: dict(art="-")}), e(3.32, b=1.10, je={0: dict(form="segment", fh=2.25, gw=0.22), 1: dict(art="-"), 2: dict(art="-")}),
                              e(G / 2, je={0: dict(art="-"), 1: {**austritt, "bb": 3.00}, 2: {**austritt, "bb": 2.75}})]}
    mitte = {1: dict(doppel=False, b=1.62, teilung="drei", dach="dreieck")}
    x_r = (0.95, 3.30, 5.62)
    rueck = lambda s: {**A, "achsen": [e(x if s > 0 else R1 - G - x) if i != 1 else d(x if s > 0 else R1 - G - x, b=0.78, je=mitte) for i, x in enumerate(x_r)]}      # noqa: E731
    haube = {**A, "achsen": [d((KU - R1) / 2, b=0.72, je={1: dict(dach="dreieck")})]}
    b = L - 2 * KU                                # Mittelteil mit zwei Loggien und breitem Pfeiler
    laube = dict(art="loggia", bogen="gerade", bb=1.95, bis=2.72, b=0.80, gitter="Gittergruen", bt=0.62, platte=2.15)
    loggien = {**A, "achsen": [d(x, b=0.78, je={1: laube, 2: laube}) for x in (1.66, b - 1.66)]}
    for f, a in ((stueck(W, 0, G, VG), giebel), (stueck(W, G, R1, 0), rueck(1)), (stueck(W, R1, KU, VK), haube), (stueck(W, KU, L - KU, 0), loggien),
                 (stueck(W, L - KU, L - R1, VK), haube), (stueck(W, L - R1, L - G, 0), rueck(-1)), (stueck(W, L - G, L, VG), giebel)):
        h.front(*f, a)
    # Südseite mit flachem Risalit, Hofseite, Nordseite: hinten eine Fensterachse, zur Straße hin geschlossen
    schlicht = {**A, "tuer": "Tuergruen", "baender": [(4.62, 0.24, 0.06), (11.10, 0.12, 0.04)], "b": 0.90}
    h.front(*stueck(SF, 0, 5.10, 0), {**schlicht, "achsen": []})
    h.front(*stueck(SF, 5.10, 8.99, 0.50), {**schlicht, "achsen": [e(1.95)]})
    h.front(*stueck(SF, 8.99, LS, 0), {**schlicht, "achsen": []})
    xo = [LO * (i + 0.5) / 12 for i in range(12)]
    h.front(*O, {**schlicht, "b": 1.02, "achsen": [e(x, je={0: dict(art="tuer", b=1.25, ab=0.30, bis=3.55, tuerglas=True)} if i in (2, 9) else {}) for i, x in enumerate(xo)]})
    h.front(*stueck(NF, 0, 8.28, 0.35), {**schlicht, "achsen": [e(6.30)]})
    h.front(*stueck(NF, 8.28, LN, 0), {**schlicht, "achsen": []})

    def oben(h, s):
        n = h.netze[s]
        m.zeichnen(h, s, "Schiefer")
        # Gesims und Putzfries der Wände unter der Mansarde
        for f, st_ in ((W, ((G, R1, 0), (KU, L - KU, 0), (L - R1, L - G, 0))), (SF, ((0, 5.10, 0), (5.10, 8.99, 0.50), (8.99, LS, 0))), (NF, ((0, 8.28, 0.35), (8.28, LN, 0))), (O, ((0, LO, 0),))):
            for x0, x1, t in st_:
                g = stueck(f, x0, x1, t)
                h.traufgesims(s, g, T, STEIN, 0.38, ende=0.10, hoch=0.46)
                h.pilaster(s, *g, [(0.02, x1 - x0 - 0.02, 11.22, T - 0.44)], FRIES, 0.015)
                if t:                             # Decke des Vorsprungs unter der Dachkante
                    R = rahmen(h, f)
                    flaeche(n, "Schiefer", [R.p(x0, T + 0.06, -t), R.p(x1, T + 0.06, -t), R.p(x1, T + 0.12, 0.05), R.p(x0, T + 0.12, 0.05)], st(0.4, 0.0), UP)
        if s == 0:                                # Vorsprünge auch in der Kollision, der Grundriss allein liegt dahinter
            for f, x0, x1, t in ((W, 0, G, VG), (W, R1, KU, VK), (W, L - KU, L - R1, VK), (W, L - G, L, VG), (SF, 5.10, 8.99, 0.50), (NF, 0, 8.28, 0.35)):
                R = rahmen(h, f)
                for (a_, u_), (b_, w_) in (((x0, -t), (x1, -t)), ((x0, 0.0), (x0, -t)), ((x1, -t), (x1, 0.0))):
                    h.kollision.vieleck("Putz", [R.p(a_, -0.5, u_), R.p(b_, -0.5, w_), R.p(b_, T, w_), R.p(a_, T, u_)], doppelt=True)
        # Ziergiebel
        c = G / 2
        halb = [(0.0, 0.0), (0.0, 1.02), (0.44, 1.10), (0.47, 1.50), (0.62, 1.88), (0.88, 2.20), (1.20, 2.43), (1.44, 2.60), (1.47, 3.30), (1.38, 3.36), (1.38, 3.50), (1.50, 3.56), (1.58, 3.90), (1.76, 4.22), (2.02, 4.47), (c, 4.60)]
        kontur = halb + [(G - x, y) for x, y in halb[-2::-1]]
        fen = [{**oeffnung(c + x, b_, T + 0.42, T + o, "rund"), "art": a} for x, b_, o, a in ((-0.80, 0.52, 1.45, "einfach"), (0.0, 0.74, 2.02, "T"), (0.80, 0.52, 1.45, "einfach"))]
        for x0 in (0.0, L - G):
            g = stueck(W, x0, x0 + G, VG)
            h.giebel(s, *g, kontur, K, fen, dicke=0.42, kante=0.17, stein=STEIN, rahmen=GRUEN, first=(c, 2.55), tiefe=2.6, unter=0.02)
            h.pilaster(s, *g, [(0.0, 0.46, T + 0.14, T + 0.98), (G - 0.46, G, T + 0.14, T + 0.98)], STEIN, 0.06)       # Postamente
            h.pilaster(s, *g, [(-0.04, G + 0.04, T - 0.10, T + 0.14)], STEIN, 0.12)
            if s < 2:
                R = rahmen(h, g)
                klotz(n, STEIN, R, -0.10, 0.52, T + 0.98, T + 1.12, -0.12, 0.50)
                klotz(n, STEIN, R, G - 0.52, G + 0.10, T + 0.98, T + 1.12, -0.12, 0.50)
                h.pilaster(s, *g, [(c - 0.05, c + 0.05, T + 3.30, T + 3.85), (c - 0.18, c + 0.18, T + 3.53, T + 3.62)], "Eisengrau", 0.05)      # Zieranker
        # Achteckiger Aufbau mit Zwiebelhaube über den schmalen Risaliten
        for x0 in (R1, L - KU):
            B, y1 = KU - R1, T + 2.75
            k = B * 0.2929
            P = [aus(W, x0 + x, t) for x, t in ((0, -2.4), (0, VK - k), (k, VK), (B - k, VK), (B, VK - k), (B, -2.4))]
            for i, (p, q) in enumerate(zip(P, P[1:])):
                l = math.dist(p, q)
                lo = [oeffnung(l / 2 + v_ * 0.31, 0.46, T + 0.55, T + 2.10) for v_ in (-1, 1)] if i == 2 else [oeffnung(l / 2, 0.50, T + 0.55, T + 2.10)] if i in (1, 3) else []
                h.giebel(s, p, q, [(0.0, 2.75), (l, 2.75)], K, [{**o, "art": "T"} for o in lo], dicke=0.25, kante=0.10, stein=STEIN, rahmen=GRUEN, unter=0.05)
            g = stueck(W, x0, x0 + B, VK)
            h.pilaster(s, *g, [(-0.04, B + 0.04, T - 0.14, T + 0.10)], STEIN, 0.12)
            R = rahmen(h, g)
            for vz, x in ((1, 0.0), (-1, B)):     # Zwickel vom Viereck zum Achteck
                spitze = R.p(x + vz * k / 2, T + 0.80, k / 2)
                a_, b_, c_ = R.p(x, T + 0.09, 0), R.p(x + vz * k, T + 0.09, 0), R.p(x, T + 0.09, k)
                for u, w, soll in ((a_, b_, R.a), (a_, c_, -R.u * vz)):
                    flaeche(n, "Schiefer", [u, w, spitze], st(0.42, 1.0), soll + UP)
            h.traufgesims(s, P, y1 + 0.22, STEIN, 0.26, ende=0.05, hoch=0.42)
            o, w = aus(W, x0 + B / 2, VK - B / 2), richtung(W)
            h.helm(s, o, y1 + 0.22, [(1.98, 0.0), (2.02, 0.14), (1.98, 0.48), (1.80, 0.88), (1.48, 1.28), (1.08, 1.64), (0.72, 2.00), (0.44, 2.42), (0.25, 2.90), (0.15, 3.30)], 8, w, "SchieferHell", s == 0)
            if s < 2:
                h.helm(s, o, y1 + 3.50, [(0.17, 0.0), (0.09, 0.45), (0.07, 0.85), (0.19, 1.00), (0.19, 1.14), (0.06, 1.28), (0.05, 1.75), (0.012, 2.45)], 6, w, "Blechgrau", False)
        # Gauben: einfach, gekoppelt, einfach über jeder Rücklage, eine je Loggienachse
        ga = dict(t=0.14, tief=2.0, stein=STEIN, giebel=False, rahmen=GRUEN, teilung="T", kopf=0.24)
        for x, dop in [(G + x_r[0], 0), (G + x_r[1], 1), (G + x_r[2] - 0.12, 0), (KU + 1.60, 0)]:
            for u in (x, L - x):
                h.gaube(s, *W, u, T + 0.46, 1.62 if dop else 0.92, 1.45, doppel=bool(dop), **ga)
        for x in [LO * (i + 0.5) / 10 for i in range(10)]:
            h.gaube(s, *O, x, T + 0.46, 1.25, 1.35, doppel=True, **ga)
        h.gaube(s, *NF, 6.30, T + 0.46, 1.62, 1.45, doppel=True, **ga)
        h.gaube(s, *SF, 7.05, T + 0.46, 1.62, 1.45, doppel=True, **ga)
        # Hofeinfahrt zwischen Nr. 32 und Nr. 30: Tor, Klinkermauer, Zaun
        R = rahmen(h, TOR)
        bd = lambda x: h.boden(*auf(TOR, x)) - h.ref                                               # noqa: E731
        for x in (0.28, 4.02):
            y = bd(x)
            klotz(n, STEIN, R, x - 0.24, x + 0.24, y - 0.3, y + 2.05, -0.24, 0.24)
            klotz(n, STEIN, R, x - 0.30, x + 0.30, y + 2.05, y + 2.20, -0.30, 0.30)
        y = bd(5.7)
        klotz(n, K, R, 4.26, 7.20, y - 0.3, y + 1.85, -0.13, 0.13)
        klotz(n, STEIN, R, 4.26, 7.24, y + 1.85, y + 1.95, -0.17, 0.17)
        for a_, b_, hoch, stoff, k_ in ((0.55, 2.13, 1.75, "Gittergruen", 0.0), (2.17, 3.75, 1.75, "Gittergruen", 0.0), (7.26, math.dist(*TOR) - 0.06, 1.15, "Eisengrau", 0.0)):
            y = bd((a_ + b_) / 2) + 0.08
            gelaender(n, stoff, [R.p(a_, y, 0.0), R.p(b_, y, 0.0)], hoch, 1.6, 0.12 if s == 0 else 0.0, s, (0.94, 0.55, 0.10) if s == 0 else (0.94, 0.45), 0.016)
        if s == 0:
            for a_, b_, hoch in ((0.0, 7.24, 1.85), (7.24, math.dist(*TOR), 1.15)):
                y = bd((a_ + b_) / 2)
                h.kollision.vieleck("Putz", [R.p(a_, y - 0.3, 0.0), R.p(b_, y - 0.3, 0.0), R.p(b_, y + hoch, 0.0), R.p(a_, y + hoch, 0.0)], doppelt=True)
        if s < 2:
            for x in (G + 0.16, R1 - 0.16, KU + 0.16):
                fallrohre(h, s, W, (x, L - x), T)
            fallrohre(h, s, NF, (8.45,), T)
            fallrohre(h, s, O, (0.2, LO / 2, LO - 0.2), T)
            for x in (G + x_r[0], G + x_r[1] - 0.45, G + x_r[1] + 0.45, G + x_r[2], KU + 1.66):
                kellerfenster(h, s, W, (x, L - x), 0.55, 0.62, 0.36)
            for x0 in (0.0, L - G):
                kellerfenster(h, s, stueck(W, x0, x0 + G, VG), (1.28, 3.32), 0.55, 0.62, 0.36)
    return dict(traufe=T, dach="Schieferplatte", mansarde=False, rueckwand=K, rueckreihen=yg, zutaten=[oben],
                fassade={K: ("c9a570", 4, "FassadeKlinker"), STEIN: ("b5a78c", 7), SOCKEL: ("9c9078", 2), FRIES: ("d8bb92", 1), "Sockelstein": ("9c9078", 7)})
