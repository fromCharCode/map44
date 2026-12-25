"""Burgkstraße 30 und 33, Eckhäuser an der Braunsdorfer Straße. Aufruf über haeuser.py.

Fotos (Wikimedia Commons, nur angesehen): Burgkstr30-DD.jpg und Burgkstr33-DD.jpg (2013), Dresden, Burgkstraße 33 und Braunsdorfer Straße 3 (beide Juni 2022). Beide Aufnahmen je Haus sind ohne stürzende Linien, Höhen je Senkrechte
zwischen Gurtgesims und Traufe abgelesen, Achsen aus Orthophoto 2025 und Kataster. Wo sich 2013 und 2022 unterscheiden, gilt 2022 (Läden mit Brüstung statt tiefer Schaufenster).
"""
import math

import numpy as np

from fotos22 import freitreppe, kellerfenster, versetzt
from haus import UP, d, e, flaeche, frei, kiste, prisma, rahmen, st
from kessel import innen, schornstein
from nachbarn import fallrohre
from platz import bankkonsolen, giebelchen, konsole, tonnengaube
from renner import zierbogen


def pfostenbalkon(h, s, f, m, y, b, t=0.95, pfosten=True, g="Gittergrau", kugel=True):
    """Steinplatte auf zwei Konsolen, Steinpfosten mit Kugeln an den Ecken, dazwischen Jugendstilgitter (Ranken vereinfacht)"""
    n, R = h.netze[s], rahmen(h, f)
    x0, x1 = m - b / 2, m + b / 2
    kiste(n, "Sandstein", R, x0, x1, y - 0.14, y, -t, 0.0)
    P = [R.p(x0 + 0.13, y, 0.0), R.p(x0 + 0.13, y, -t + 0.13), R.p(x1 - 0.13, y, -t + 0.13), R.p(x1 - 0.13, y, 0.0)]
    if s == 2:
        flaeche(n, "Gitterfern", [P[1], P[2], P[2] + UP * 0.92, P[1] + UP * 0.92], st(0.5, 0.0), R.a)
        return
    kiste(n, "Sandstein", R, x0 + 0.08, x1 - 0.08, y - 0.26, y - 0.14, -t + 0.09, 0.0)
    for vz in (-1, 1):
        konsole(n, R, m + vz * (b / 2 - 0.30), y - 0.26, t - 0.18, s, b=0.26, hoch=0.72)
        if pfosten:
            c = m + vz * (b / 2 - 0.13)
            kiste(n, "Sandstein", R, c - 0.12, c + 0.12, y, y + 1.02, -t + 0.01, -t + 0.25)
            if not kugel:
                kiste(n, "Sandstein", R, c - 0.16, c + 0.16, y + 0.90, y + 1.05, -t - 0.03, -t + 0.29)
                continue
            h.helm(s, innen(f, c, -t + 0.13), y + 1.02, [(0.15, 0.0), (0.15, 0.05), (0.06, 0.08), (0.12, 0.16), (0.14, 0.24), (0.11, 0.33), (0.03, 0.38)], seiten=6, stoff="Sandstein", grat=False)
    for p, q in zip(P, P[1:]):
        for dy, r in ((0.10, 0.018), (0.90, 0.024)):
            n.rohr(g, [p + UP * dy, q + UP * dy], r, 4, enden=False)
        l = float(np.linalg.norm(q - p))
        k, u = max(2, round(l / 0.42)), (q - p) / l
        for i in range(k):
            a = u * l / k * i
            for vz in (-1, 1):
                w = l / k
                n.rohr(g, [p + a + u * w * (0.5 + vz * 0.42 * math.sin(math.pi * j / 5)) + UP * (0.10 + 0.80 * j / 5) for j in range(6)], 0.015, 3, enden=False)


def bossenreihen(h, s, f, ys, weg, hoch=0.30, stoff="Sandstein", vor_=0.07):
    """Raue Quaderlagen im Erdgeschoss zwischen den Öffnungen: weg [(x0, x1, y0, y1)]"""
    if s < 2:
        L = math.dist(*f)
        for y in ys:
            h.pilaster(s, *f, [(a, b, y, y + hoch) for a, b in frei([(0.0, L)], [(p, q) for p, q, y0, y1 in weg if y0 < y + hoch and y1 > y])], stoff, vor_)


def burgk30(h):
    """Burgkstraße 30 (1904), Ecke Braunsdorfer Straße: Klinkerhaus mit drei Eckgiebeln und Schieferhaube. ANNAHME: Hofseiten"""
    T, K, G = 15.08, "KlinkerOrange", "Fenstertuerkis"
    A = dict(sockel=0.92, sockelstoff="Quaderstein", stein="Sandstein", rahmen=G, tuer=G, b=0.94, oben=T, teilung="T", baender=[(4.44, 0.32, 0.14), (5.58, 0.15, 0.03), (9.16, 0.15, 0.03), (12.42, 0.15, 0.03)], reihen=[
        dict(y=0.92, stoff="Werkstein", br=0.93, fh=1.95, gewaende=None), dict(y=4.76, stoff=K, br=1.00, fh=1.86, gw=0.17), dict(y=8.35, stoff=K, br=0.97, fh=1.70, gw=0.17), dict(y=11.85, stoff=K, br=0.72, fh=1.36, gw=0.17)])
    W, E, S1, S2 = [(-2327.1, 203.3), (-2324.2, 215.4)], [(-2324.2, 215.4), (-2321.5, 217.1)], [(-2321.5, 217.1), (-2318.1, 216.3)], [(-2318.2, 216.0), (-2304.0, 212.8)]
    LW, LE, L1, L2 = (math.dist(*f) for f in (W, E, S1, S2))
    W1, W2, LK = versetzt(W, 0.0, LW - 3.5, -0.12), versetzt(W, LW - 3.5, LW), 3.5
    laden = {0: dict(b=1.62, br=0.93, fh=2.10)}
    xw, xs = (1.30, 3.10, 5.30, 7.10), (1.10, 3.12, 5.15, 6.88, 8.99, 11.36, 12.90)
    h.front(*W1, {**A, "achsen": [e(x) for x in xw]})
    h.front(*W2, {**A, "achsen": [e(LK / 2, je=laden)]})
    m = LE / 2
    h.front(*E, {**A, "achsen": [e(m, je={0: dict(art="tuer", b=1.12, ab=0.12, bis=3.80), 1: dict(br=0.08, fh=2.75, b=0.98), 2: dict(br=0.08, fh=2.55, b=0.96), 3: dict(b=1.00)})]})
    h.front(*S1, {**A, "achsen": [e(L1 / 2, je=laden)]})
    h.front(*S2, {**A, "achsen": [e(x) for x in xs]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, W1, T)
        h.traufgesims(s, [W2[0], E[0], E[1], S1[1]], T)
        h.traufgesims(s, S2, T)
        ecke = ((W2, LK / 2), (S1, L1 / 2))
        # erstes Obergeschoss: Dreiecke und gerade Verdachungen im Wechsel, zweites: Rundbogen und gerade, jeweils über einem Steinfeld
        for f, dr, ge in ((W1, xw[1:3], (xw[0], xw[3])), (S2, xs[0:5:2], (xs[1], xs[3], xs[5], xs[6]))):
            for x in dr:
                giebelchen(h, s, f, x, 8.02, 0.66, 0.60)
            zierbogen(h, s, f, dr, 11.42, 0.36, b=0.96, breit=0.14, ohr=0.03, schluss=0.0, strahlen=0, feld="Sandstein")
            if s < 2:
                h.pilaster(s, *f, [(x - 0.56, x + 0.56, 7.72, 8.02) for x in dr] + [(x - 0.55, x + 0.55, 11.12, 11.40) for x in dr] + [(x - 0.56, x + 0.56, 13.98, 14.20) for x in dr], vor_=0.06)
                h.pilaster(s, *f, [(x - 0.66, x + 0.66, y, y + 0.14) for x in ge for y in (7.80, 11.24) if (x, y) != (xs[1], 11.24)] + [(x - 0.66, x + 0.66, 14.20, 14.32) for x in dr], vor_=0.17)
            for y in (5.63, 9.19, 12.44):
                bankkonsolen(h, s, f, xw if f is W1 else xs, y, 1.22)
        for f, x in ecke:
            giebelchen(h, s, f, x, 8.12, 0.74, 0.64)
            zierbogen(h, s, f, (x,), 11.50, 0.42, b=1.02, breit=0.16, ohr=0.04, schluss=0.0, strahlen=0, feld="Sandstein")
            if s < 2:                             # durchgehende Steinfelder zwischen den Fenstern der Eckachsen
                h.pilaster(s, *f, [(x - 0.60, x + 0.60, a, b) for a, b in ((4.80, 5.62), (7.72, 8.12), (8.90, 9.18), (11.14, 11.48), (12.05, 12.46), (13.98, 14.46))], vor_=0.06)
                h.pilaster(s, *f, [(x - 0.72, x + 0.72, y, y + 0.12) for y in (5.62, 9.18, 12.44, 14.06)], vor_=0.17)
        giebelchen(h, s, E, m, 11.42, 0.80, 0.66)
        if s < 2:
            h.pilaster(s, *E, [(m - 0.60, m + 0.60, 11.08, 11.42), (m - 0.60, m + 0.60, 13.98, 14.46)], vor_=0.06)
            h.pilaster(s, *E, [(m - 0.76, m + 0.76, 14.02, 14.14), (m - 0.76, m + 0.76, 12.44, 12.56)], vor_=0.17)
        for y in (4.80, 8.40):
            pfostenbalkon(h, s, E, m, y, 2.60)
        # raue Quaderlagen im Erdgeschoss
        ys = (1.98, 2.62, 3.26, 3.86)
        for f, og in ((W1, [(x, 0.47, 3.80) for x in xw]), (W2, [(LK / 2, 0.81, 3.95)]), (E, [(m, 0.60, 3.95)]), (S1, [(L1 / 2, 0.81, 3.95)]), (S2, [(x, 0.47, 3.80) for x in xs])):
            bossenreihen(h, s, f, ys, [(x - b - 0.02, x + b + 0.02, 0.0, o) for x, b, o in og])
        # drei Eckgiebel: außen mit runder Haube, in der Schräge ein schlichtes Dreieck
        k = [(0.0, 0.0), (0.0, 1.55), (0.22, 1.66), (1.22, 3.02), (2.30, 3.02), (3.22, 2.02), (3.5, 2.0)]
        gr = "Schiefergrat"
        for f, x, q in ((W2, 1.76, k), (S1, L1 - 1.76 * L1 / LK, [((LK - a) * L1 / LK, b) for a, b in k[::-1]])):
            h.giebel(s, *f, q, K, [(x, 0.52, T + 0.27, T + 1.32, "rund")], first=(x, 2.7), rahmen=G, kante=0.09, abdeckung=gr, unter=0.0, tiefe=3.0)
            R, vz = rahmen(h, f), 1 if f is W2 else -1
            prisma(n, "Sandstein", R, [(x - 0.42, T + 2.96), (x + 0.42, T + 2.96), (x + 0.42, T + 3.30), (x - 0.42, T + 3.30)], -0.10, 0.36)
            w = [(x + 0.62 * math.cos(a), T + 3.38 + 0.66 * math.sin(a)) for a in np.linspace(0.0, math.pi, 11 if s == 0 else 6)]
            prisma(n, "Sandstein", R, w, -0.22, 0.42)
            kiste(n, "Sandstein", R, x - 0.70, x + 0.70, T + 3.28, T + 3.40, -0.28, 0.48)
            if s < 2:
                prisma(n, "Sockelstein", R, [(x + 0.40 * math.cos(a), T + 3.42 + 0.44 * math.sin(a)) for a in np.linspace(0.0, math.pi, 9)], -0.235, -0.21)
                prisma(n, "Sandstein", R, [(x + a, T + 2.20 + b) for a, b in ((0.0, -0.46), (0.16, -0.24), (0.27, -0.10), (0.27, 0.10), (0.16, 0.24), (0.0, 0.46), (-0.16, 0.24), (-0.27, 0.10), (-0.27, -0.10), (-0.16, -0.24))], -0.04, 0.0)
                L_ = math.dist(*f)
                h.pilaster(s, *f, [(a, b, T + 1.0, T + 1.14) for a, b in frei([(0.0, L_)], [(x - 0.42, x + 0.42)])], vor_=0.03)
                h.pilaster(s, *f, [(x - 0.09, x + 0.09, T + 1.34, T + 1.62)], vor_=0.10)
                for c, y in ((x - vz * 1.60 * L_ / LK, 1.62), (x + vz * 1.62 * L_ / LK, 2.02)):
                    kiste(n, "Sandstein", R, c - 0.16, c + 0.16, T + y - 0.28, T + y + 0.06, -0.10, 0.40)
                    h.helm(s, innen(f, c, 0.14), T + y + 0.06, [(0.12, 0.0), (0.07, 0.08), (0.16, 0.20), (0.18, 0.30), (0.14, 0.42), (0.03, 0.50)], seiten=6, stoff="Sandstein", grat=False)
        h.giebel(s, *E, [(0.0, 2.0), (0.30, 2.0), (m, 2.95), (LE - 0.30, 2.0), (LE, 2.0)], K, [(m, 0.64, T + 0.27, T + 1.36, "rund")], first=(m, 2.6), rahmen=G, kante=0.09, abdeckung=gr, unter=0.0, tiefe=1.2)
        if s < 2:
            h.pilaster(s, *E, [(0.0, m - 0.48, T + 1.0, T + 1.14), (m + 0.48, LE, T + 1.0, T + 1.14)], vor_=0.03)
            h.pilaster(s, *E, [(m - 0.10, m + 0.10, T + 1.38, T + 1.68)], vor_=0.10)
        h.helm(s, (-2321.7, 214.7), T + 1.4, [(1.28, 0.0), (1.33, 1.2), (1.36, 2.4), (1.35, 3.1), (1.24, 3.55), (0.95, 3.90), (0.55, 4.08), (0.12, 4.22), (0.02, 4.26)], 8, -32, grat=False)
        h.gaube(s, *W1, 6.2, T + 0.62, 0.95, 1.15, t=0.35, stein="Schiefer", rahmen=G, tief=2.4)
        h.gaube(s, *S2, 5.5, T + 0.55, 1.20, 1.32, t=0.12, tief=3.0, rahmen=G, doppel=True)
        if s < 2:                                 # Voluten und Kugel an der großen Gaube
            R = rahmen(h, S2)
            for vz in (-1, 1):
                prisma(n, "Sandstein", R, [(5.5 + vz * (0.80 + 0.30 * math.cos(a)), T + 0.62 + (0.50 if math.sin(a) > 0 else 0.30) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], 0.10, 0.28)
            h.helm(s, innen(S2, 5.5, 0.05), T + 2.62, [(0.10, 0.0), (0.07, 0.08), (0.14, 0.18), (0.15, 0.27), (0.11, 0.37), (0.02, 0.44)], seiten=6, stoff="Sandstein", grat=False)
        kellerfenster(h, s, W1, xw, 0.25, 0.55, 0.36)
        kellerfenster(h, s, W2, (LK / 2,), 0.25, 0.60, 0.36)
        for f, x in ((W1, LW - 3.58), (S2, 0.10), (E, 0.02), (E, LE - 0.02)):
            if f is E:
                if s < 2:
                    n.rohr("Rinne", [rahmen(h, E).p(x, T + 1.9, -0.08), rahmen(h, E).p(x, T + 0.1, -0.08)], 0.045, 5 if s == 0 else 4, enden=False)
            else:
                fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueck_eg="PutzHell", rueckreihen=(1.0, 4.75, 8.35, 11.7), zutaten=[oben])


def knauf(h, s, f, x, y0, y1, r=0.26, stoff="Werkstein"):
    """Halbrunder Pfeiler an der Gebäudekante, unten ausgerundet, oben mit Deckplatte"""
    o = innen(f, x, -0.02)
    h.helm(s, o, y0, [(0.05, 0.0), (r * 0.62, 0.08), (r, 0.30), (r, y1 - y0 - 0.16), (r + 0.05, y1 - y0 - 0.12), (r + 0.05, y1 - y0)], seiten=8 if s == 0 else 6, stoff=stoff, grat=False)


def burgk33(h):
    """Burgkstraße 33 (1905), Ecke Braunsdorfer Straße: Eckbau ganz in Werkstein mit geschweifter Brüstung, halbrunden Pfeilern und achteckiger Haube. ANNAHME: Hofseiten"""
    T, W, K = 15.03, "Werkstein", "KlinkerHonig"
    A = dict(sockel=0.85, sockelstoff=W, stein=W, rahmen="Fensterdunkel", tuer="Fensterdunkel", b=0.90, oben=T, baender=[(4.20, 0.10, 0.05)], teilung="T", reihen=[
        dict(y=0.90, stoff=W, br=0.76, fh=1.62, b=1.12, form="korb", gewaende=None), dict(y=4.4, stoff=K, br=0.68, fh=1.80, gw=0.19), dict(y=8.05, stoff=K, br=0.50, fh=1.76, gw=0.19), dict(y=11.6, stoff=K, br=0.42, fh=1.70, gw=0.19)])
    O, E, N1, N2 = [(-2337.0, 261.3), (-2340.4, 244.9)], [(-2340.4, 244.9), (-2343.1, 243.2)], [(-2343.1, 243.2), (-2347.6, 244.2)], [(-2347.6, 244.6), (-2358.7, 247.1)]
    LO, LE, L1, L2 = (math.dist(*f) for f in (O, E, N1, N2))
    ohne = dict(gewaende=None)
    paar = {0: dict(art="-"), 1: ohne, 2: ohne, 3: dict(art="-")}
    allein = lambda b: {0: dict(b=b, fh=1.58, **ohne), 1: dict(art="-"), 2: dict(art="-"), 3: dict(b=1.28, form="korb", fh=1.72, **ohne)}                     # noqa: E731
    einzel = {0: dict(b=1.35, **ohne), 1: dict(b=1.20, **ohne), 2: dict(b=1.20, **ohne), 3: dict(b=1.12, form="korb", fh=1.72, **ohne)}
    xo, xn, a, c = (4.40, 7.60, 10.90), (1.15, 3.85, 6.50), LO - 2.05, L1 / 2
    h.front(*O, {**A, "achsen": [e(1.4, je=einzel)] + [e(x) for x in xo] + [e(a, je=allein(2.10))] + [e(a + vz * 0.53, b=0.74, je=paar) for vz in (-1, 1)],
                 "felder": [(0.0, 2.8, {"wand": W}), (2.8, LO - 4.1, {}), (LO - 4.1, LO, {"wand": W})], "frei": [(0.0, 2.8), (LO - 4.1, LO)]})
    h.front(*E, {**A, "achsen": [e(LE / 2, b=1.02, je={0: dict(art="tuer", b=1.32, form="korb", ab=0.10, bis=3.22, **ohne), 1: ohne, 2: ohne, 3: dict(form="korb", b=1.02, fh=1.78, **ohne)})], "felder": [(0.0, LE, {"wand": W})], "frei": [(0.0, LE)]})
    h.front(*N1, {**A, "achsen": [e(c, je=allein(2.20))] + [e(c + vz * 0.53, b=0.74, je=paar) for vz in (-1, 1)], "felder": [(0.0, L1, {"wand": W})], "frei": [(0.0, L1)]})
    h.front(*N2, {**A, "achsen": [e(x) for x in xn] + [e(9.7, b=1.42)]})

    def oben(h, s):
        n = h.netze[s]
        for z in ([(x, y) for x, y in versetzt(O, 2.8, LO - 4.1)], N2):          # nur die Rinne, kein Steingesims
            h.traufgesims(s, z, T, K, vor_=0.20, ende=0.04)
        R = rahmen(h, O)                          # Dachfuß der Burgkstraße: das LoD2 setzt dort zum Eck hin höher an als die Traufe
        flaeche(n, "Schiefer", [R.p(2.8, T + 0.05, -0.16), R.p(LO - 4.1, T + 0.05, -0.16), R.p(LO - 4.1, T + 0.62, 0.55), R.p(2.8, T + 0.62, 0.55)], st(0.42, 1.0), UP)
        welle = lambda L, m, w: [(0.0, 0.62), (0.25, 0.60), (m - w, 0.46), (m - w * 0.72, 0.66), (m - w * 0.45, 0.98), (m - w * 0.20, 1.19), (m, 1.25),
                                 (m + w * 0.20, 1.19), (m + w * 0.45, 0.98), (m + w * 0.72, 0.66), (m + w, 0.46), (L - 0.25, 0.60), (L, 0.62)]                 # noqa: E731
        g = dict(stein=W, kante=0.10, unter=0.0)
        h.giebel(s, *O, [(LO - 4.1 + x, y) for x, y in welle(4.1, 2.05, 1.45)], W, first=(a, 0.9), tiefe=2.4, **g)
        h.giebel(s, *N1, welle(L1, c, 1.50), W, first=(c, 0.9), tiefe=2.4, **g)
        h.giebel(s, *E, welle(LE, LE / 2, 1.05), W, **g)
        h.giebel(s, *O, [(x, y) for x, y in welle(2.8, 1.4, 1.0)], W, first=(1.4, 0.9), tiefe=2.0, **g)
        for f, xs in ((O, (0.12, 2.74, LO - 4.04)), (N1, (L1 - 0.08,)), (E, (0.0, LE))):
            for x in xs:
                knauf(h, s, f, x, 13.10, T + 0.76)
        # flache Reliefs zwischen erstem und zweitem Obergeschoss
        if s < 2:
            for f, x, b in ((O, a, 0.98), (N1, c, 0.98), (E, LE / 2, 0.52), (O, 1.4, 0.62)):
                h.pilaster(s, *f, [(x - b, x + b, 7.32, 8.32)], "Sandstein", 0.025)
                R = rahmen(h, f)
                for o in ((-0.55, 0.0, 0.55) if b > 0.9 else (0.0,)):
                    n.rohr(W, [R.p(x + o + 0.34 * math.cos(q), 7.82 + 0.34 * math.sin(q), -0.035) for q in np.linspace(0, 2 * math.pi, 5)], 0.022, 3, enden=False)
                    n.rohr(W, [R.p(x + o + 0.10 * math.cos(q), 7.82 + 0.13 * math.sin(q), -0.035) for q in np.linspace(0, 2 * math.pi, 7)], 0.022, 3, enden=False)
        h.helm(s, (-2343.3, 246.6), T + 0.4, [(2.60, 0.0), (2.18, 0.60), (1.76, 1.35), (1.42, 2.15), (1.16, 2.95), (1.00, 3.70), (1.10, 3.78), (1.06, 4.05), (0.70, 4.18)], 8, 58, grat=False)
        kellerfenster(h, s, E, (0.62, LE - 0.62), 0.18, 0.55, 0.34)
        for f, x in ((O, 2.92), (O, LO - 4.22), (N2, 0.12)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, flachstoff="Blech", dach="Schiefer", rueckwand="PutzHell", rueckreihen=(0.9, 4.4, 8.05, 11.5), dachloch=[(O, 0.0, 2.8, 0.36), (O, LO - 4.1, LO, 0.36), (E, 0.0, LE, 0.36), (N1, 0.0, L1, 0.36)], zutaten=[oben])


def ohrrahmen(h, s, f, achsen, reihen, gw=0.17, vor_=0.05):
    """Verkröpfte Ecken der Fenstergewände: achsen [(x, halbe Öffnung)], reihen [(Sohlbank, Sturz)]"""
    if s < 2:
        h.pilaster(s, *f, [(x + vz * (b + gw + 0.045) - 0.045, x + vz * (b + gw + 0.045) + 0.045, *z) for x, b in achsen for y0, y1 in reihen for vz in (-1, 1) for z in ((y0 - 0.02, y0 + 0.30), (y1 - 0.24, y1 + gw + 0.02))], vor_=vor_)


def relief(h, s, f, m, b, y0, y1, faecher):
    """Sandsteinfeld unter einem Fenster: Palmette oder Raute im Rahmen (vereinfacht)"""
    if s == 2:
        return
    n, R, c = h.netze[s], rahmen(h, f), (y0 + y1) / 2
    h.pilaster(s, *f, [(m - b, m + b, y0, y1)], vor_=0.045)
    zug = lambda P: n.rohr("Werkstein", [R.p(m + x, y, -0.055) for x, y in P], 0.026, 4 if s == 0 else 3, enden=False)                     # noqa: E731
    if faecher:
        for q in np.linspace(0.18, math.pi - 0.18, 5):
            zug([(0.05 * math.cos(q), y0 + 0.08), (0.30 * math.cos(q), y0 + 0.08 + 0.26 * math.sin(q)), (0.46 * math.cos(q), y0 + 0.08 + 0.34 * math.sin(q))])
    else:
        a, o = b - 0.10, (y1 - y0) / 2 - 0.08
        zug([(0.0, c - o), (a, c), (0.0, c + o), (-a, c), (0.0, c - o)])
        zug([(0.0, c - o * 0.5), (a * 0.5, c), (0.0, c + o * 0.5), (-a * 0.5, c), (0.0, c - o * 0.5)])


def burgk28(h):
    """Burgkstraße 28 (1906), Ecke Braunsdorfer Straße: gelber Klinkerbau mit zwei geschweiften Giebeln und Eckturm mit Laterne.
    Foto Burgkstr28-DD.jpg (Commons, 2013), Kamera zurückgerechnet (2,4 Bildpunkte, Turmspitze stimmt mit DOM1 überein), Gauben nach Orthophoto 2025. ANNAHME: Hofseite; Ladenschilder von 2013 weggelassen"""
    T, K, F = 14.25, "KlinkerHonig", "Fensterweiss"
    N, E, W = [(-2306.14, 234.8), (-2317.4, 237.44)], [(-2317.4, 237.44), (-2318.45, 239.13)], [(-2318.45, 239.13), (-2314.62, 255.71)]
    LN, LE, LW = (math.dist(*f) for f in (N, E, W))
    A = dict(sockel=0.95, sockelstoff="Quaderstein", stein="Sandstein", rahmen=F, tuer="Tuergruen", b=0.92, oben=T, teilung="T", baender=[(1.13, 0.12, 0.05), (3.62, 0.27, 0.12)], reihen=[
        dict(y=0.95, stoff="Quaderstein", br=0.32, fh=1.73, gewaende=None), dict(y=3.76, stoff=K, br=0.91, fh=1.66, gw=0.17), dict(y=7.10, stoff=K, br=0.95, fh=1.72, gw=0.17), dict(y=10.45, stoff=K, br=0.95, fh=1.65, gw=0.17)])
    xn, xw, xd, ln, lw = (3.0, 5.7), (5.15, 6.70, 8.72, 10.60, 12.25), 14.93, LN - 4.80, 4.80
    en, ew = LN - 2.33, 2.33
    laden = {0: dict(art="laden", b=1.86, ab=0.50, bis=2.98)}
    h.front(*N, {**A, "achsen": [*(e(x) for x in xn), e(en, je=laden)]})
    h.front(*E, {**A, "achsen": [e(LE / 2, je={0: dict(art="tuer", b=1.00, ab=0.56, bis=2.76), 1: dict(br=0.16, fh=2.41, b=0.92), 2: dict(br=0.24, fh=2.43, b=0.92)})]})
    h.front(*W, {**A, "achsen": [e(ew, je=laden)] + [e(x, je={0: dict(art="tuer", b=1.02, form="rund", ab=0.38, bis=2.30, gewaende="Sandstein", gw=0.22)} if x == 8.72 else {}) for x in xw] + [d(xd, b=0.78)]})
    r = h.haupt["roof"]                           # DOM1: hinter dem Mansarddach der Straßenseiten liegt das Dach flach auf 17,8 m
    h.haupt["roof"] = [17.85 if i % 3 == 1 and y > 16.9 else y for i, y in enumerate(r)]
    g = h.haupt["gables"]                         # Giebeldreiecke der Straßenseiten entfallen (dort steht die Mansarde), die Brandwand folgt dem Dach
    h.haupt["gables"] = [17.85 if j in (3, 6, 9) and y > 16.9 else y for i in range(0, len(g), 11) if g[i] * -0.85 + g[i + 1] * -0.53 < 0.5 for j, y in enumerate(g[i:i + 11])]
    #: Giebelumriss vom äußeren Fuß zum Eck hin
    k = [(0.0, 0.0), (0.0, 2.15), (0.30, 2.25), (0.42, 2.55), (0.68, 2.88), (1.05, 3.16), (1.36, 3.30), (1.40, 3.46), (1.58, 3.84), (1.92, 4.12), (2.40, 4.24), (2.88, 4.12), (3.22, 3.84), (3.40, 3.46), (3.44, 3.30), (3.75, 3.16), (4.12, 2.88), (4.38, 2.50), (4.48, 2.10), (4.80, 2.06)]

    def oben(h, s):
        n = h.netze[s]
        auf_ = lambda f, x: innen(f, x, 0.0)                              # noqa: E731
        h.traufgesims(s, [N[0], auf_(N, ln - 0.05)], T, stein="Putzweiss", vor_=0.34, ende=0.10)
        h.traufgesims(s, [auf_(W, lw + 0.05), W[1]], T, stein="Putzweiss", vor_=0.34, ende=0.10)
        for f, a, b in ((N, ln - 0.05, LN), (E, 0.0, LE), (W, 0.0, lw + 0.05)):   # Steingesims unter den Giebeln
            h.pilaster(s, *f, [(a, b, T - 0.42, T - 0.12)], vor_=0.10)
            h.pilaster(s, *f, [(a, b, T - 0.12, T + 0.04)], vor_=0.22)
        g = dict(kante=0.12, unter=0.0, tiefe=2.4, rahmen=F, abdeckung="Schiefergrat")
        h.giebel(s, *N, [(ln + a, b) for a, b in k], K, [(en, 0.98, T + 0.18, T + 1.82, "rund")], first=(en, 3.4), **g)
        h.giebel(s, *W, [(lw - a, b) for a, b in k[::-1]], K, [(ew, 0.98, T + 0.18, T + 1.82, "rund")], first=(ew, 3.4), **g)
        h.giebel(s, *E, [(0.0, 1.98), (LE, 1.98)], "Sandstein", [(LE / 2, 0.92, T + 0.18, T + 1.18, "segment")], kante=0.10, unter=0.0, rahmen=F)
        h.traufgesims(s, [auf_(E, -0.04), auf_(E, LE + 0.04)], T + 1.98, vor_=0.20)
        for f, eck, fuss in ((N, LN - 0.30, ln + 0.16), (W, 0.30, lw - 0.16)):
            h.pilaster(s, *f, [(eck - 0.30, eck + 0.30, T + 0.04, T + 1.86), (fuss - 0.16, fuss + 0.16, T + 0.04, T + 2.05)], vor_=0.05)
            h.pilaster(s, *f, [(eck - 0.36, eck + 0.32, T + 1.80, T + 1.96), (fuss - 0.26, fuss + 0.22, T + 2.05, T + 2.20)], vor_=0.14)
        # Eckachsen: Reliefs, Gesims und Dreieck
        for f, x, o in ((N, en, LN - 0.03), (W, ew, 0.03)):
            relief(h, s, f, x, 0.60, 4.02, 4.60, True)
            relief(h, s, f, x, 0.60, 7.12, 7.96, False)
            h.pilaster(s, *f, [(x - 0.63, x + 0.63, 6.50, 6.84), (x - 0.66, x + 0.66, 9.92, 10.24)], vor_=0.06)
            h.pilaster(s, *f, [(x - 0.76, x + 0.76, 6.84, 6.98)], vor_=0.18)
        for f, x in ((N, en), (E, LE / 2), (W, ew)):
            giebelchen(h, s, f, x, 10.24, 0.83, 0.60)
        if s < 2:
            h.pilaster(s, *E, [(LE / 2 - 0.66, LE / 2 + 0.66, 9.92, 10.24)], vor_=0.06)
        h.pilaster(s, *W, [(xd - 1.02, xd + 1.02, 6.50, 6.82)], vor_=0.06)
        giebelchen(h, s, W, xd, 6.82, 1.12, 0.72)
        R_ = [(4.67, 6.33), (8.05, 9.77), (11.40, 13.05)]
        ohrrahmen(h, s, N, [(x, 0.46) for x in (*xn, en)], R_)
        ohrrahmen(h, s, W, [(x, 0.46) for x in (ew, *xw)], R_)
        ohrrahmen(h, s, E, [(LE / 2, 0.46)], [(8.1, 9.77), (11.40, 13.05)])
        # Balkone der Schräge: unten Steinbrüstung mit Blendbögen, oben Gitter
        R, m, t = rahmen(h, E), LE / 2, 0.75
        for y, b, hk in ((3.89, 1.72, 0.60), (7.32, 1.74, 0.74)):
            kiste(n, "Sandstein", R, m - b / 2 - 0.05, m + b / 2 + 0.05, y - 0.20, y, -t - 0.05, 0.0)
            if s < 2:
                for vz in (-1, 1):
                    konsole(n, R, m + vz * (b / 2 - 0.22), y - 0.20, t - 0.10, s, b=0.26, hoch=hk)
        a, b = m - 0.80, m + 0.80
        for x0, x1, t0, t1 in ((a, b, -t, -t + 0.14), (a, a + 0.14, -t + 0.14, 0.0), (b - 0.14, b, -t + 0.14, 0.0)):
            kiste(n, "Sandstein", R, x0, x1, 3.89, 4.72, t0, t1)
        kiste(n, "Sandstein", R, a - 0.04, b + 0.04, 4.72, 4.82, -t - 0.04, 0.0)
        if s == 0:
            for i in range(4):
                x = m + (i - 1.5) * 0.33
                flaeche(n, "Sockelstein", [R.p(x + u * 0.12, v, -t - 0.004) for u, v in ((-1, 4.05), (1, 4.05), (1, 4.42), (0.55, 4.55), (0, 4.62), (-0.55, 4.55), (-1, 4.42))], st(0.4, 0.0, 0.8), R.a)
        P = [R.p(a, 7.32, 0.0), R.p(a, 7.32, -t + 0.03), R.p(b, 7.32, -t + 0.03), R.p(b, 7.32, 0.0)]
        if s == 2:
            flaeche(n, "Gitterfern", [P[1], P[2], P[2] + UP * 0.93, P[1] + UP * 0.93], st(0.5, 0.0), R.a)
        else:
            for p, q in zip(P, P[1:]):
                for dy in (0.06, 0.74, 0.92):
                    n.rohr("Gittergruen", [p + UP * dy, q + UP * dy], 0.017, 4, enden=False)
                l = float(np.linalg.norm(q - p))
                for i in range(1 + round(l / 0.13)):
                    c = p + (q - p) * i / round(l / 0.13)
                    if l < 1.0 or abs(i / round(l / 0.13) - 0.5) > 0.30:
                        n.rohr("Gittergruen", [c + UP * 0.06, c + UP * 0.92], 0.010, 3, enden=False)
            for vz in (-1, 1):                    # Rankenwerk im Mittelfeld
                for lauf in (((0.0, 0.08), (0.10, 0.30), (0.30, 0.48), (0.42, 0.36), (0.34, 0.24), (0.24, 0.30)), ((0.04, 0.08), (0.24, 0.12), (0.44, 0.22), (0.45, 0.60), (0.30, 0.70), (0.20, 0.60)), ((0.0, 0.40), (0.08, 0.58), (0.16, 0.64), (0.14, 0.72), (0.0, 0.62))):
                    n.rohr("Gittergruen", [R.p(m + vz * x, 7.32 + y, -t + 0.03) for x, y in lauf], 0.015, 4 if s == 0 else 3, enden=False)
        # Turm: Schieferhaube, achteckige Laterne mit runden Blenden, geschweifte Spitze mit Kugel und Fahne
        c, Z = (-2316.25, 239.23), "Blechgrau"
        h.helm(s, c, T + 1.96, [(1.94, 0.0), (1.86, 0.70), (1.75, 1.25), (1.45, 2.15), (1.12, 2.68), (0.82, 3.02)], 8, 54.4, grat=False)
        h.helm(s, c, 19.20, [(0.80, 0.0), (0.80, 0.54), (0.98, 0.62), (0.98, 0.96), (0.74, 1.14), (0.52, 1.50), (0.33, 2.15), (0.19, 2.95), (0.09, 3.75), (0.06, 3.90), (0.15, 4.02), (0.02, 4.18)], 8, 54.4, Z, False)
        if s < 2:
            ort = lambda y: R.p(0.0, y, 0.0) + np.array([c[0] - E[0][0], 0.0, c[1] - E[0][1]])                                # noqa: E731
            for i in range(8):
                w = math.radians(54.4 + 22.5 + 45 * i)
                v = np.array([math.cos(w), 0.0, math.sin(w)])
                q, u = ort(19.47) + v * 0.752, np.array([-v[2], 0.0, v[0]])
                n.rohr(Z, [q + (u * math.cos(z) + UP * math.sin(z)) * 0.17 for z in np.linspace(0, 2 * math.pi, 9)], 0.022, 3, enden=False)
            p = ort(23.3)
            n.rohr("Eisengrau", [p, p + UP * 0.95], 0.022, 4, enden=False)
            n.rohr("Eisengrau", [p + UP * 0.70 + np.array([-0.38, -0.05, 0.0]), p + UP * 0.80 + np.array([0.42, 0.10, 0.0])], 0.035, 4)
        for f, xs in ((N, xn), (W, xw)):
            for x in xs:
                tonnengaube(h, s, f, x, 1.05, 0.10, T + 0.45, T + 2.30, 2.0, rahmen_=F, stoff=Z, rund=True)
        z = [(-1.42, 0.0), (-1.42, 0.30), (-1.30, 0.62), (-1.10, 0.88), (-0.98, 1.20), (-0.98, 1.72), (-1.06, 1.76), (0.0, 2.62), (1.06, 1.76), (0.98, 1.72), (0.98, 1.20), (1.10, 0.88), (1.30, 0.62), (1.42, 0.30), (1.42, 0.0)]
        h.giebel(s, *W, [(xd + a, b) for a, b in z], "Sandstein", [(xd, 0.80, T + 0.20, T + 1.30)], first=(xd, 2.2), tiefe=2.6, kante=0.09, unter=0.0, rahmen=F, abdeckung="Schiefergrat")
        if s < 2:
            h.pilaster(s, *W, [(xd - 0.98, xd + 0.98, T + 1.62, T + 1.74)], vor_=0.14)
            h.pilaster(s, *W, [(xd - 0.98, xd + 0.98, T + 0.02, T + 0.12)], vor_=0.10)
        freitreppe(h, s, E, LE / 2, 1.30, 0.56, stufen=4, tritt=0.27, wangen=False)
        freitreppe(h, s, W, 8.72, 1.36, 0.38, stufen=2, tritt=0.20, wangen=False)
        kellerfenster(h, s, W, (2.5, 5.38, 12.45, 15.25), -0.10, 0.62, 0.34)
        kellerfenster(h, s, N, (*xn, en), 0.20, 0.62, 0.34)
        fallrohre(h, s, N, (ln - 0.12,), T)
        fallrohre(h, s, W, (lw + 0.12, 13.22), T)
        if s < 2:
            n.rohr("Rinne", [rahmen(h, E).p(LE - 0.05, y, -0.10) for y in (T + 1.8, 0.2)], 0.05, 5 if s == 0 else 4, enden=False)
    return dict(traufe=T, flachstoff="Blech", dach="Schiefer", rueckreihen=(1.0, 4.45, 7.8, 11.1), zutaten=[oben])


def braunsdorfer6(h):
    """Braunsdorfer Straße 6 (1905), Ecke Burgkstraße: dunkelroter Klinkerbau mit zwei Haubengiebeln und abgeschrägter Ecke.
    Foto BraunsdorferStr6-DD.jpg (Commons, 2013, unsaniert), Kamera zurückgerechnet (3,1 Bildpunkte). ANNAHME: Hofseiten; Schaufenster und Tür statt der damals geschlossenen Rollläden"""
    T, K, F = 15.04, "KlinkerDunkel", "Fensterweiss"
    S_, E, O = [(-2364.62, 227.28), (-2347.63, 223.34)], [(-2347.63, 223.34), (-2346.15, 220.02)], [(-2346.15, 220.02), (-2350.28, 202.87)]
    LS, LE, LO = (math.dist(*f) for f in (S_, E, O))
    A = dict(sockel=1.05, sockelstoff="Quaderstein", stein="Sandstein", rahmen=F, tuer="Holztuer", b=0.92, oben=T, teilung="T", baender=[(4.14, 0.31, 0.14), (5.17, 0.13, 0.03), (12.02, 0.14, 0.03)], reihen=[
        dict(y=1.05, stoff="Quaderstein", br=0.88, fh=1.56, gewaende=None), dict(y=4.45, stoff=K, br=0.88, fh=1.77, gw=0.17), dict(y=7.95, stoff=K, br=0.92, fh=1.77, gw=0.17, form="segment"), dict(y=11.35, stoff=K, br=0.80, fh=1.65, gw=0.17)])
    xs, xo, xe, oe, pa = (1.75, 3.35, 5.45, 7.20, 9.35, 11.07, 12.97), (4.14, 5.86, 7.87, 9.59, 11.28, 12.95), LS - 1.71, 1.64, 15.45
    b_ = 3.38                                     # Breite der Eckgiebel
    kopf = {0: dict(art="laden", b=1.70, ab=1.12, bis=3.49), 3: dict(form="segment", fh=1.72)}
    h.front(*S_, {**A, "achsen": [*(e(x) for x in xs), e(xe, je=kopf)], "felder": [(0.0, LS - b_, {}), (LS - b_, LS, {0: "PutzHell"})], "frei": [(LS - b_, LS)]})
    h.front(*E, {**A, "achsen": [e(LE / 2, b=0.98, je={0: dict(art="tuer", b=1.06, ab=0.70, bis=3.48), 3: dict(form="segment", fh=1.72)})], "felder": [(0.0, LE, {0: "PutzHell"})], "frei": [(0.0, LE)]})
    h.front(*O, {**A, "achsen": [e(oe, je=kopf), *(e(x) for x in xo), d(pa, b=0.74, je={1: dict(art="balkon", bb=2.5, form="gerade"), 2: dict(art="balkon", bb=2.5, form="gerade")})], "felder": [(0.0, b_, {0: "PutzHell"}), (b_, LO, {})], "frei": [(0.0, b_)]})
    #: Umriss der Haubengiebel vom äußeren Fuß zum Eck hin
    k = [(0.0, 0.0), (0.0, 0.70), (0.08, 0.92), (0.30, 1.45), (0.62, 2.18), (0.92, 2.66), (1.06, 2.80), (2.70, 2.80), (2.86, 2.32), (3.08, 1.52), (3.24, 0.98), (b_, 0.86)]

    def oben(h, s):
        n, m = h.netze[s], 1.92                  # m: Mitte der Haube im Giebel
        h.traufgesims(s, [S_[0], innen(S_, LS - b_ - 0.02, 0.0)], T, ende=0.10)
        h.traufgesims(s, [innen(O, b_ + 0.02, 0.0), O[1]], T, ende=0.10)
        g = dict(kante=0.12, unter=0.0, first=None, rahmen=F, abdeckung="Schiefergrat")
        for f, q, x in ((S_, [(LS - b_ + a, b) for a, b in k], LS - b_ + m), (O, [(b_ - a, b) for a, b in k[::-1]], b_ - m)):
            h.giebel(s, *f, q, K, **{**g, "first": (x, 2.5)}, tiefe=3.0)
            R = rahmen(h, f)
            h.pilaster(s, *f, [(x - 0.80, x + 0.80, T + 2.66, T + 2.82)], vor_=0.10)
            kiste(n, "Sandstein", R, x - 0.80, x + 0.80, T + 2.80, T + 3.10, -0.06, 0.42)
            kiste(n, "Sandstein", R, x - 0.98, x + 0.98, T + 3.10, T + 3.22, -0.16, 0.54)
            w = [(x + 0.88 * math.cos(a), T + 3.22 + 0.74 * math.sin(a)) for a in np.linspace(0.0, math.pi, (13, 7, 4)[s])]
            prisma(n, "Sandstein", R, w, -0.10, 0.46)
            if s < 2:
                prisma(n, "Sockelstein", R, [(x + 0.58 * math.cos(a), T + 3.24 + 0.50 * math.sin(a)) for a in np.linspace(0.0, math.pi, 11 if s == 0 else 6)], -0.115, -0.09)
                h.pilaster(s, *f, [(x - 0.035, x + 0.035, T + 0.78, T + 1.55), (x - 0.15, x + 0.15, T + 1.18, T + 1.25)], "Eisengrau", 0.05)
                h.pilaster(s, *f, [(x - 0.11, x - 0.05, T + 1.25, T + 1.50), (x + 0.05, x + 0.11, T + 1.25, T + 1.50)], "Eisengrau", 0.04)
                a = LS - b_ if f is S_ else b_
                h.pilaster(s, *f, [(a - 0.14, a + 0.14, T - 0.42, T + 0.62)], vor_=0.10)
                h.pilaster(s, *f, [(a - 0.22, a + 0.22, T + 0.62, T + 0.80)], vor_=0.22)
        # Brüstung der Schräge mit Steingebälk zwischen kurzen Pfeilern auf Konsolen
        h.giebel(s, *E, [(0.0, 0.84), (LE, 0.84)], K, kante=0.10, unter=0.0, abdeckung="Blechgrau")
        h.pilaster(s, *E, [(0.0, LE, T + 0.32, T + 0.42), (0.0, LE, T + 0.66, T + 0.82)], vor_=0.13)
        h.pilaster(s, *E, [(0.0, LE, T + 0.42, T + 0.66)], vor_=0.06)
        for f, x in ((S_, LS), (E, 0.0), (E, LE), (O, 0.0)):
            a, b = (x - 0.15, x) if x > 0 else (0.0, 0.15)
            h.pilaster(s, *f, [(a, b, T - 0.42, T + 0.84)], vor_=0.17)
            h.pilaster(s, *f, [(a - (x > 0) * 0.07, b + (x == 0) * 0.07, T - 0.44, T - 0.34), (a - (x > 0) * 0.07, b + (x == 0) * 0.07, T + 0.72, T + 0.88)], vor_=0.24)
        # Gewände, Verdachungen und Brüstungsfelder
        z1, z2, z3 = (5.33, 7.10), (8.87, 10.64), (12.15, 13.80)
        ohrrahmen(h, s, S_, [(x, 0.46) for x in xs], [z1, z2, z3])
        ohrrahmen(h, s, O, [(x, 0.46) for x in xo], [z1, z2, z3])
        for f, x in ((S_, xe), (E, LE / 2), (O, oe)):
            ohrrahmen(h, s, f, [(x, 0.49 if f is E else 0.46)], [z1, z2, (12.15, 13.87)])
        if s < 2:
            for f, x_, eck, dach in ((S_, xs, xe, ((0.90, 4.10), (4.75, 6.05), (6.50, 7.90), (8.55, 11.85), (12.27, 13.62))), (O, xo, oe, ((3.46, 4.84), (5.16, 6.56), (7.17, 10.30), (10.58, 11.98), (12.25, 13.65)))):
                h.pilaster(s, *f, [(a, b, 7.32, 7.44) for a, b in dach] + [(x - 0.72, x + 0.72, 14.22, 14.34) for x in x_], vor_=0.17)
                h.pilaster(s, *f, [(x - 0.60, x + 0.60, 13.96, 14.22) for x in x_], vor_=0.05)
                h.pilaster(s, *f, [(x - 0.09, x + 0.09, 10.66, 10.98) for x in (*x_, eck)] + [(eck - 0.09, eck + 0.09, 13.89, 14.20)], vor_=0.10)
                h.pilaster(s, *f, [(eck - 0.60, eck + 0.60, 7.90, 8.76)], vor_=0.05)
                h.pilaster(s, *f, [(eck - 0.76, eck + 0.76, 8.74, 8.88)], "Eisengrau", 0.15)
                h.pilaster(s, *f, [(x - 0.58, x + 0.58, 4.60, 5.17) for x in ((x_[0], x_[1], x_[4], eck) if f is S_ else (x_[2], eck))], vor_=0.05)
            m_ = LE / 2
            h.pilaster(s, *E, [(m_ - 0.10, m_ + 0.10, y, y + 0.32) for y in (10.66, 13.89)] + [(m_ - 0.62, m_ - 0.46, 4.45, 5.33), (m_ + 0.46, m_ + 0.62, 4.45, 5.33)], vor_=0.08)
            h.pilaster(s, *E, [(m_ - 0.78, m_ + 0.78, 7.32, 7.46)], vor_=0.17)
        giebelchen(h, s, S_, xe, 7.36, 0.80, 0.60)
        giebelchen(h, s, O, oe, 7.36, 0.80, 0.60)
        for f, x, t, o in ((O, 11.0, 6.0, 4.4), (O, 4.4, 6.0, 4.4), (S_, 5.1, 5.0, 3.5)):
            schornstein(h, s, f, x, t, T + 1.6, T + o)
        freitreppe(h, s, E, LE / 2, 1.24, 0.70, stufen=3, tritt=0.28, wangen=False)
        kellerfenster(h, s, O, (1.95, 4.3, 7.9, 11.3), 0.10, 0.62, 0.34)
        kellerfenster(h, s, S_, (3.35, 7.20, 11.07), 0.10, 0.62, 0.34)
        fallrohre(h, s, S_, (LS - b_ - 0.22,), T)
        fallrohre(h, s, O, (LO - 0.25,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand="PutzHell", rueckreihen=(1.0, 4.45, 8.0, 11.3), zutaten=[oben])


BRAUNSDORFER = {"EpQt": (["EpQt"], "408_5654", braunsdorfer6), "HgNR": (["HgNR"], "408_5654", burgk28), "FjSg": (["FjSg"], "408_5654", burgk30), "C7Wt": (["C7Wt"], "408_5654", burgk33)}
