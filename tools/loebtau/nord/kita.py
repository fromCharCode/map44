"""Kindertagesstätte Grumbacher Straße 29. Aufruf über haeuser.py.

Zwei Fotos der Serie „Stadtbildfotografie Dresden“ vom 21.04.2022 (17.6.2.40-040295 Nordfront mit Eingang, -040294 Westseite, Wikimedia Commons, nur angesehen), beide mit Grundriss
und Gelände entzerrt (0,9 und 0,5 px). Dach nach DOM1: Traufe 8,45 m und First 12,75 m über dem Hausfuß, das LoD2 führt beide rund 1,5 m zu hoch. Dachfenster, Luken, Rutsche und die Zahl
der Nordfenster nach den Orthophotos 2015 bis 2025. ANNAHME: Fenster und Türen der Süd- und Ostseite, Stützen der Rutsche, Stufen des Eingangs im Einzelnen
"""
import math

import numpy as np

from haus import UP, Rahmen, e, flaeche, gewaende, kiste, oeffnung, prisma, rahmen, st, umlauf, v
from lib import eins

TRAUFE, WAND, FIRST = 8.45, 8.77, 12.75            # Rinne, Dachfläche über der Wandflucht, First
RING = [(-2489.10, 384.02), (-2511.68, 389.31), (-2511.91, 388.34), (-2520.53, 390.34), (-2520.30, 391.30), (-2529.17, 393.34), (-2525.91, 407.50), (-2515.13, 404.97), (-2515.81, 402.08), (-2486.48, 395.21)]


def dach_senken(h, alt=10.33, first=14.19):
    """Dach des LoD2 auf die Höhen des DOM1 bringen; der Grundriss von Walmen, Kehlen und Zwerchwalm stimmt"""
    b = h.haupt
    b["roof"] = [y if i % 3 != 1 else WAND + (y - alt) * (FIRST - WAND) / (first - alt) for i, y in enumerate(b["roof"])]
    b["gables"], b["eave"] = [], WAND


def dachpunkt(h, x, z):
    """Höhe und Normale der Dachfläche über einem Punkt in Spielkoordinaten"""
    D, best = h.haupt["roof"], (-9.0, 0.0, UP)
    for i in range(0, len(D), 9):
        a, b, c = (np.array(D[i + k:i + k + 3], float) for k in (0, 3, 6))
        A = np.array([[a[0], b[0], c[0]], [a[2], b[2], c[2]], [1, 1, 1]])
        if abs(np.linalg.det(A)) < 1e-6:
            continue
        w = np.linalg.solve(A, [x, z, 1])
        if w.min() > best[0]:
            m = np.cross(b - a, c - a)
            best = (w.min(), float(w @ [a[1], b[1], c[1]]), eins(m if m[1] > 0 else -m))
    return best[1], best[2]


def dachluke(h, s, x, z, b, l, stoff="GlasHaus", rand="Blechgrau"):
    """Liegendes Dachfenster an einem Punkt der Dachfläche, b quer und l bergauf"""
    if s == 2:
        return
    y, m = dachpunkt(h, x, z)
    q = eins(np.cross(UP, m))
    w = np.cross(m, q)
    p = h.lokal((x, z))
    o = v(p[0], y, p[1])
    for d, hoch, mat in ((0.0, 0.07, rand), (0.07, 0.09, stoff)):
        P = [o + q * i * (b / 2 - d) + w * j * (l / 2 - d) + m * hoch for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        flaeche(h.netze[s], mat, P, st(0.5, 0.0), m)
        if d == 0.0:
            for a, c in zip(P, P[1:] + P[:1]):
                flaeche(h.netze[s], mat, [a, c, c - m * 0.12, a - m * 0.12], st(0.45, 0.0), (a + c) / 2 - o)


def lamellen(n, s, p, q, unten, oben, dick=0.05, raster=0.115):
    """Brüstung oder Sichtschutz aus senkrechten Stahllamellen zwischen zwei Punkten (x, y, z); unten und oben: Höhen am Anfang und am Ende"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p
    d[1] = 0.0
    L = float(np.linalg.norm(d))
    R = Rahmen((p[0], p[2]), (d[0], d[2]))
    y = lambda k, x: k[0] + (k[1] - k[0]) * x / L                                             # noqa: E731
    P = [(0.0, unten[0]), (L, unten[1]), (L, oben[1]), (0.0, oben[0])]
    for t, r in ((0.0, R.a), (dick, -R.a)):
        flaeche(n, "Eisengrau" if s == 0 else "Ladengrau", [R.p(a, b, t) for a, b in P], st(0.35, 0.0), r)
    flaeche(n, "Bruestungsgrau", [R.p(0, oben[0], -0.02), R.p(L, oben[1], -0.02), R.p(L, oben[1], dick + 0.02), R.p(0, oben[0], dick + 0.02)], st(0.5, 0.0), UP)
    if s:
        return
    k = max(1, round(L / raster))
    for i in range(k):
        x0, x1 = L * (i + 0.18) / k, L * (i + 0.82) / k
        for t, vz in ((-0.018, 1), (dick + 0.018, -1)):
            flaeche(n, "Ladengrau", [R.p(x0, y(unten, x0), t), R.p(x1, y(unten, x1), t), R.p(x1, y(oben, x1), t), R.p(x0, y(oben, x0), t)], st(0.45, 0.0), R.a * vz)


def eingang(h, s, f):
    """Podest 2,6 m vor dem Mittelbau, Treppe nach Osten, Stahldach auf drei Stützen, im Westen eine Wand aus Lamellen; davor Pforte zur Straße. Maße aus dem entzerrten Foto"""
    n, R = h.netze[s], rahmen(h, f)
    B, D, t = "Bruestungsgrau", "Ladengrau", 2.6
    boden, decke, oben, rand = 1.60, 4.50, 4.88, 8.45
    x0, x1, xt, fuss = -4.46, rand, 0.23, 0.42
    unten = -2.47
    # Dach: Stahlträger ringsum, Untersicht aus dunklem Holz
    kiste(n, B, R, x0, x1, decke, oben, -t, 0.0)
    flaeche(n, "Blechgrau", [R.p(x0, oben + 0.015, -t), R.p(x1, oben + 0.015, -t), R.p(x1, oben + 0.015, 0.0), R.p(x0, oben + 0.015, 0.0)], st(0.45, 0.0), UP)
    flaeche(n, "Holzrot", [R.p(x0 + 0.12, decke - 0.01, -t + 0.12), R.p(x1 - 0.08, decke - 0.01, -t + 0.12), R.p(x1 - 0.08, decke - 0.01, -0.02), R.p(x0 + 0.12, decke - 0.01, -0.02)], st(0.5, 0.0), -UP)
    if s == 0:                                      # schmale Leuchten in der Untersicht
        for x in (-2.6, -0.4, 3.4, 5.6):
            flaeche(n, "Fensterweiss", [R.p(x, decke - 0.02, -1.35), R.p(x + 1.2, decke - 0.02, -1.35), R.p(x + 1.2, decke - 0.02, -1.30), R.p(x, decke - 0.02, -1.30)], st(0.6, 0.0), -UP)
        for y in (decke + 0.02, oben - 0.03):       # Flansche des Trägers
            kiste(n, B, R, x0 - 0.03, x1 + 0.03, y - 0.02, y + 0.02, -t - 0.05, -t)
    for x in (-2.87, 2.08, 7.00):
        kiste(n, B, R, x - 0.08, x + 0.08, fuss - 0.5, decke, -t + 0.02, -t + 0.18)
        kiste(n, B, Rahmen(R.p(x + 0.08, 0.0, -t + 0.18), -R.u), 0.0, 0.16, fuss - 0.5, decke, 0.0, 0.16)
    # Podest mit Randträger, darunter eine zurückgesetzte graue Wand
    kiste(n, B, R, xt, x1, 1.27, boden, -t, 0.0)
    flaeche(n, "Sockelstein", [R.p(xt, boden + 0.01, -t), R.p(x1, boden + 0.01, -t), R.p(x1, boden + 0.01, 0.0), R.p(xt, boden + 0.01, 0.0)], st(0.5, 0.0), UP)
    kiste(n, D, R, 0.95, x1 - 0.02, fuss - 0.5, 1.27, -t + 0.16, 0.0)
    # Treppe mit sieben Steigungen zwischen den Trägern
    k = 7
    for i in range(1, k):
        a, y = xt - i * (xt - unten) / k, boden - i * (boden - fuss) / k
        kiste(n, "Sockelstein", R, a, a + (xt - unten) / k + 0.02, y - 0.07, y, -t + 0.08, -0.05)
    for tz in (-t, -0.10):
        prisma(n, B, R, [(unten, fuss - 0.25), (unten + 0.30, fuss - 0.25), (xt, 1.27), (xt, boden), (unten, fuss + 0.02)], tz, tz + 0.08)
        flaeche(n, B, [R.p(*w, tz + 0.08) for w in ((unten, fuss - 0.25), (unten + 0.30, fuss - 0.25), (xt, 1.27), (xt, boden), (unten, fuss + 0.02))], st(0.4, 0.0), -R.a)
    # Brüstungen: Podest, Treppe, unterer Zugang; Sichtschutzwand im Westen bis unter das Dach
    lamellen(n, s, R.p(xt, 0, -t), R.p(x1, 0, -t), (boden, boden), (2.73, 2.73))
    lamellen(n, s, R.p(unten, 0, -t), R.p(xt, 0, -t), (fuss, boden), (1.51, 2.73))
    lamellen(n, s, R.p(-7.30, 0, -t), R.p(unten, 0, -t), (fuss - 0.1, fuss - 0.1), (1.54, 1.51))
    lamellen(n, s, R.p(x1, 0, -t), R.p(x1, 0, 0), (1.27, 1.27), (oben, oben))
    # Pforte quer zum Zugang: Wandscheibe mit Briefkasten, Türblatt daneben
    Q = Rahmen(R.p(-7.30, 0, -5.45), -R.a)
    for x_0, x_1, mat in ((0.0, 1.90, "Ladengrau"), (1.95, 2.85, "Bruestungsgrau")):
        kiste(n, mat, Q, x_0, x_1, fuss - 0.4, 1.86, 0.0, 0.14)
        kiste(n, mat, Rahmen(Q.p(x_1, 0, 0.14), -Q.u), 0.0, x_1 - x_0, fuss - 0.4, 1.86, 0.0, 0.14)
    if s == 0:
        kiste(n, "Eisengrau", Q, 0.20, 0.62, 1.42, 1.62, -0.015, 0.0)
        kiste(n, "Fensterweiss", Q, 0.82, 0.93, 1.42, 1.60, -0.012, 0.0)


def rutsche(h, s, f):
    """Gewendelte Fluchtrutsche aus blankem Blech an der Südostecke, vom Obergeschoss in den Garten: Lage, Umriss und Höhenverlauf nach DOM1 und den Orthophotos 2009 bis 2025"""
    n, R = h.netze[s], rahmen(h, f)
    m, r, lang = 27.60, 1.40, 3.10                  # Mitte längs der Front, Halbmesser der Mittellinie, gerader Teil
    nah, fern = -2.12, -2.12 - lang
    umfang = 2 * (math.pi * r + lang)

    def bahn(w):
        """Mittellinie nach w Metern: Lage, Richtung nach außen. Beginn am Scheitel vor der Wand, zuerst nach Osten"""
        w %= umfang
        q = math.pi * r / 2
        if w < q:
            a = w / r
            return (m + r * math.sin(a), nah + r * math.cos(a)), (math.sin(a), math.cos(a))
        w -= q
        if w < lang:
            return (m + r, nah - w), (1.0, 0.0)
        w -= lang
        if w < 2 * q:
            a = w / r
            return (m + r * math.cos(a), fern - r * math.sin(a)), (math.cos(a), -math.sin(a))
        w -= 2 * q
        if w < lang:
            return (m - r, fern + w), (-1.0, 0.0)
        a = (w - lang) / r
        return (m - r * math.cos(a), nah + r * math.sin(a)), (-math.cos(a), math.sin(a))

    halb, mat, ende = 0.58, "Blechgrau", 1.5 * umfang
    k = (56, 30, 16)[s]
    hoehe = lambda w: 4.70 - 5.55 * w / ende                                                   # noqa: E731
    P = []
    for i in range(k + 1):
        w = ende * i / k
        (x, t), (ax, at) = bahn(w)
        y = hoehe(w)
        P.append([R.p(x + ax * o, y + dy, t + at * o) for o, dy in ((halb, 0.72), (halb, 0.0), (-halb, 0.0), (-halb, 0.50))])
    for a, b in zip(P, P[1:]):
        for j in range(3):
            n.vieleck(mat, [a[j], b[j], b[j + 1], a[j + 1]], st(0.5, 0.0), doppelt=True)
    # Austritt vor der Tür im Obergeschoss
    kiste(n, mat, R, m - 1.35, m + 0.2, 4.72, 4.90, -1.30, 0.0)
    flaeche(n, mat, [R.p(m - 1.35, 4.90, -1.30), R.p(m + 0.2, 4.90, -1.30), R.p(m + 0.2, 4.90, 0.0), R.p(m - 1.35, 4.90, 0.0)], st(0.5, 0.0), UP)
    flaeche(n, mat, [R.p(m - 1.35, 4.72, -1.30), R.p(m + 0.2, 4.72, -1.30), R.p(m + 0.2, 4.72, 0.0), R.p(m - 1.35, 4.72, 0.0)], st(0.4, 0.0), -UP)
    if s < 2:
        fuss = h.grund(*f) - 0.3
        for t in (nah + 0.2, fern - 0.2):
            n.rohr(mat, [R.p(m, fuss, t), R.p(m, 4.6 if t > -3 else 3.4, t)], 0.09, 8 if s == 0 else 5, enden=False)
        for a, b in ((R.p(m - 1.33, 5.95, 0.0), R.p(m - 1.33, 5.95, -1.28)), (R.p(m - 1.33, 5.95, -1.28), R.p(m + 0.2, 5.95, -1.28))):
            for dy in (0.0, -0.35, -0.70):
                n.rohr(mat, [a + UP * dy, b + UP * dy], 0.018, 4, enden=False)
            n.rohr(mat, [b, b - UP * 1.05], 0.022, 4, enden=False)


def lueftung(n, s, R, x0, x1, y0, y1, rand="Blechgrau", grund="Eisengrau", streben=6, stehend=False):
    """Vergittertes Kellerfenster oder Lüftungsgitter"""
    kiste(n, grund, R, x0, x1, y0, y1, -0.012, 0.0)
    if s:
        return
    for i in range(streben):
        if stehend:
            x = x0 + (x1 - x0) * (i + 0.5) / streben
            kiste(n, rand, R, x - 0.012, x + 0.012, y0, y1, -0.035, -0.012)
        else:
            y = y0 + (y1 - y0) * (i + 0.5) / streben
            kiste(n, rand, R, x0, x1, y - 0.018, y + 0.018, -0.035, -0.012)


def kita29(h):
    """Grumbacher Straße 29, Kindertagesstätte. Fotos 17.6.2.40-040295 (Nordfront mit Eingang) und -040294 (Westseite) vom 21.04.2022, beide entzerrt (0,9 und 0,5 px); Traufe 8,45 m und
    First 12,75 m nach DOM1. Dachfenster, Fluchtrutsche und Zahl der Nordfenster nach den Orthophotos 2015 bis 2025.
    ANNAHME: Fenster und Türen der Süd- und Ostseite, Stützen und Austritt der Rutsche, Stufen des Eingangs im Einzelnen"""
    dach_senken(h)
    W, F = "Putzcreme", "Putzweiss"
    G = dict(stoff=W, gw=0.09)
    og, eg = dict(y=4.95, br=0.86, fh=1.58, **G), dict(y=1.60, br=0.86, fh=1.55, **G)
    ug = dict(y=-1.15, br=0.74, fh=1.38, **G)
    A = dict(stein=F, sockelstoff=W, rahmen="Attikagrau", tuer="Ladengrau", tuerglas=True, b=0.81, oben=WAND, teilung="unten")
    nord, sued = {**A, "sockel": -0.4, "reihen": [eg, og]}, {**A, "sockel": -1.9, "reihen": [ug, eg, og]}
    NO, NM, NW, We = (RING[0], RING[1]), (RING[2], RING[3]), (RING[4], RING[5]), (RING[5], RING[6])
    SW, SO, SM, Os = (RING[6], RING[7]), (RING[7], RING[8]), (RING[8], RING[9]), (RING[9], RING[0])
    no, nw, we = (6.34, 7.99, 9.63, 11.45, 13.07, 14.74, 17.06, 18.73, 20.35), (0.76, 2.37, 3.98, 5.59), (3.28, 5.08, 6.86, 8.63, 10.42, 12.20)
    h.front(*NO, {**nord, "achsen": [e(x) for x in no]})
    hoch = {0: dict(art="-"), 1: dict(b=1.29, br=0.33, fh=2.15)}
    h.front(*NM, {**nord, "achsen": [e(x, je=hoch) for x in (2.80, 4.60, 6.39)] + [
        e(4.66, je={0: dict(art="tuer", ab=1.62, bis=4.05, b=1.82), 1: dict(art="-")}), e(2.62, je={0: dict(b=0.91, fh=1.07), 1: dict(art="-")})]})
    h.front(*NW, {**nord, "achsen": [e(x) for x in nw]})
    zu = {0: dict(art="-"), 1: dict(art="-")}
    glas = dict(b=1.23, br=0.10, fh=2.02, teilung="zwei")
    h.front(*We, {**sued, "achsen": [e(we[0], je={0: {**glas, "x": 3.38}}), e(we[1]), e(we[2])] + [e(x, je=zu) for x in we[3:]]})
    h.front(*SW, {**sued, "achsen": [e(x) for x in (1.95, 3.74, 5.53, 7.32, 9.11)]})
    h.front(*SO, {**sued, "achsen": []})
    h.front(*SM, {**sued, "achsen": [e(2.8 + 1.79 * i, je={0: glas} if i == 2 else {}) for i in range(13)] + [e(26.95, je={2: dict(b=1.05, br=0.0, fh=2.44, teilung="einfach"), 1: dict(art="-"), 0: dict(art="-")})]})
    h.front(*Os, {**sued, "achsen": [e(x) for x in (2.3, 5.75, 9.2)]})

    def aussen(h, s):
        n = h.netze[s]
        ring = [h.lokal(p) for p in RING]
        # Traufe: zwei Leisten, darüber eine Kehle bis unter die Rinne; Dachüberstand 0,5 m
        prof = [(0.0, 7.90), (0.05, 7.92), (0.05, 8.02), (0.10, 8.05), (0.10, 8.16), (0.14, 8.20), (0.20, 8.32), (0.42, 8.41), (0.48, 8.41)]
        umlauf(n, W, ring, prof if s < 2 else [prof[0], prof[4], prof[-1]], st(0.5, 0.0, 0.92))
        umlauf(n, "Biberschwanz", ring, [(0.52, 8.41), (0.0, WAND)], st(0.4, 1.0))
        if s < 2:
            umlauf(n, "Blechgrau", ring, [(0.46, 8.32), (0.57, 8.33), (0.60, 8.44), (0.50, 8.44)], st(0.45, 0.0))
        if s == 0:                                  # Schneefang über der Rinne
            for dy, a in ((0.16, 0.36), (0.34, 0.36)):
                umlauf(n, "Rinne", ring, [(a, 8.45 + dy), (a, 8.475 + dy)], st(0.4, 0.0))
                umlauf(n, "Rinne", ring, [(a - 0.01, 8.475 + dy), (a - 0.01, 8.45 + dy)], st(0.4, 0.0))
            for i, p in enumerate(RING):
                f = (p, RING[(i + 1) % len(RING)])
                R, L = rahmen(h, f), math.dist(*f)
                for x in np.arange(0.12, L, 0.24):
                    for t, r in ((-0.36, R.a), (-0.355, -R.a)):
                        flaeche(n, "Rinne", [R.p(x, 8.50, t), R.p(x + 0.016, 8.50, t), R.p(x + 0.016, 8.82, t), R.p(x, 8.82, t)], st(0.4, 0.0), r)
        if s < 2:
            for f, x in ((NW, 0.12), (NO, 0.18), (We, 13.80)):                            # Fallrohre
                R = rahmen(h, f)
                n.rohr("Blechgrau", [R.p(x, 8.36, -0.50), R.p(x, 8.22, -0.46), R.p(x, 7.75, -0.12), R.p(x, h.grund(*f) - 0.1, -0.12)], 0.05, 7 if s == 0 else 4, enden=False)
            for f, xs in ((NW, nw), (NO, no[:6])):                                        # Kellerfenster
                for x in xs:
                    lueftung(n, s, rahmen(h, f), x - 0.41, x + 0.41, 0.49, 0.95)
            R = rahmen(h, We)
            lueftung(n, s, R, 4.78, 5.44, 1.68, 2.35, F, "Ladengrau", 9)
            for x_0, x_1 in ((8.77, 10.06), (10.74, 12.02)):                               # geschlossene rote Felder statt Fenstern
                gewaende(n, R, [oeffnung((x_0 + x_1) / 2, x_1 - x_0, 1.98, 4.05)], F, s, 0.09)
                kiste(n, "Tuerkoralle", R, x_0, x_1, 1.98, 4.05, -0.012, 0.0)
            kiste(n, "Ladengrau", R, 4.22, 4.38, 0.48, 0.96, -0.09, 0.0)
        else:
            h.pilaster(s, *We, [(8.77, 10.06, 1.98, 4.05), (10.74, 12.02, 1.98, 4.05)], "Tuerkoralle", 0.02)
        eingang(h, s, NM)
        rutsche(h, s, SM)
        # Dachfenster und Aufbauten, Lage aus den Orthophotos 2018 bis 2025
        for x, z in ((-2526.36, 396.37), (-2525.48, 400.40), (-2524.89, 403.49), (-2521.06, 404.38), (-2515.12, 399.67), (-2509.48, 398.42), (-2505.01, 397.35), (-2501.16, 396.39), (-2497.00, 395.33), (-2493.20, 394.54)):
            dachluke(h, s, x, z, 0.50, 0.62)
        dachluke(h, s, -2525.72, 398.23, 0.80, 1.20, rand="Eisengrau")
        dachluke(h, s, -2517.57, 397.26, 0.95, 1.15, "Blechgrau")
        if s < 2:
            for x, z, r, hoch, mat in ((-2524.62, 397.67, 0.22, 1.15, "Blechgrau"), (-2518.60, 401.04, 0.24, 1.35, "Blechgrau"), (-2519.18, 397.63, 0.07, 0.45, "Tuerkoralle"), (-2519.19, 399.23, 0.07, 0.45, "Tuerkoralle")):
                y, (p, q) = dachpunkt(h, x, z)[0], h.lokal((x, z))
                n.rohr(mat, [v(p, y - 0.3, q), v(p, y + hoch, q)], r, 10 if s == 0 else 6)
    return dict(traufe=WAND, dach="Biberschwanz", mansarde=False, rueckwand=W, giebelstoff=W, rueckreihen=(-1.15, 1.6, 4.95), zutaten=[aussen])


KITA = {"GDG9": (["GDG9"], "408_5654", kita29)}
