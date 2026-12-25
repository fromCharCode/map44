"""Eckhäuser an der Kreuzung Gohliser Straße und Grumbacher Straße. Maße aus zwei Fotos je Haus gerechnet (Kamera aus Grundriss und Gelände bestimmt)."""
import math

import numpy as np
from shapely.geometry import Polygon

from braunsdorfer import pfostenbalkon
from burgkstrasse import nutenquader, rautengitter, segmentrahmen
from fotos22 import freitreppe, kellerfenster
from haus import adikula, e, flaeche, kiste, oeffnung, prisma, rahmen, st, UP
from nachbarn import fallrohre
from platz import bankkonsolen, giebelchen, konsole
from renner import klosterhaube


def neue_ecken(h, tausch):
    """Grundrissecken des Katasters durch gemessene ersetzen: [(alt, neu)]"""
    b = h.haupt
    neu = lambda p: next((n for a, n in tausch if math.dist(a, p) < 0.15), tuple(p))                                   # noqa: E731
    b["rings"][0] = [neu(p) for p in b["rings"][0]]
    h.umriss = Polygon([neu(p) for p in list(h.umriss.exterior.coords)[:-1]])


def lunette(h, s, f, m, y, r, hoch, ring=0.17, relief=False):
    """Halbrundes Blendfeld auf einem Gesims über dem Fenster, mit Schlussstein; relief: Rankenwerk angedeutet"""
    n, R, k = h.netze[s], rahmen(h, f), (12, 7, 4)[s]
    P = lambda i, d: (m + (r - d) * math.cos(math.pi * i / k), y + (hoch - d) * math.sin(math.pi * i / k))              # noqa: E731
    prisma(n, "Werkstein", R, [P(i, ring * 0.5) for i in range(k + 1)], -0.03, 0.0)
    if s == 2:
        return
    for i in range(k):
        prisma(n, "Sandstein", R, [P(i, ring), P(i, 0.0), P(i + 1, 0.0), P(i + 1, ring)], -0.09, 0.0)
    h.pilaster(s, *f, [(m - 0.05, m + 0.05, y + hoch - ring - 0.05, y + hoch + 0.05)], vor_=0.13)
    if relief and s == 0:
        for q in np.linspace(0.25, math.pi - 0.25, 7):
            n.rohr("Werkstein", [R.p(m + d * (r - ring) * math.cos(q + w), y + 0.04 + d * (hoch - ring) * math.sin(q + w), -0.05) for d, w in ((0.15, 0.0), (0.55, 0.10), (0.92, -0.06))], 0.045, 4, enden=False)
        for x, u in ((0.0, 0.22), (-0.24, 0.14), (0.24, 0.14)):
            n.quader("Werkstein", R.p(m + x, y + u, -0.05), (0.13, 0.17, 0.08), R.u)


def schulterfeld(h, s, f, m, y, b, oben, gw=0.17):
    """Ausladendes Steinfeld mit hohem Schlussstein über einem Fenster, bis unter das Kranzgesims. y: Scheitel der Öffnung, b: ihre Breite"""
    a = b / 2 + gw
    h.feld(s, *f, ([(m - a - 0.24, y + 0.18), (m - a, y - 0.16), (m - a + 0.002, y + gw - 0.02), (m + a - 0.002, y + gw - 0.02), (m + a, y - 0.16), (m + a + 0.24, y + 0.18)], [(m - a - 0.24, oben), (m + a + 0.24, oben)]), "Sandstein", 0.05)
    if s < 2:
        prisma(h.netze[s], "Sandstein", rahmen(h, f), [(m - 0.10, y - 0.03), (m + 0.10, y - 0.03), (m + 0.17, oben), (m - 0.17, oben)], -0.11, 0.0)


def eckkonsole(h, s, f, x0, x1, y0, y1):
    """Gesimskonsole am Kopf einer Lisene: Platte mit Kugel oben und schmalem Spiegel darunter"""
    if s < 2:
        m, w = (x0 + x1) / 2, (x1 - x0) / 2
        h.pilaster(s, *f, [(m - w, m + w, y1 - 0.42, y1)], vor_=0.13)
        h.pilaster(s, *f, [(m - w * 0.78, m + w * 0.78, y0 + 0.08, y1 - 0.46), (m - w * 0.78, m + w * 0.78, y0, y0 + 0.08)], vor_=0.10)
        if s == 0:
            R = rahmen(h, f)
            h.netze[0].rohr("Sandstein", [R.p(m, y1 - 0.62, -0.10), R.p(m, y1 - 0.62, -0.17)], 0.09, 8)
            h.netze[0].rohr("Sandstein", [R.p(m, y1 - 0.22, -0.13), R.p(m, y1 - 0.22, -0.20)], 0.11, 8)


def gohliser22(h):
    """Gohliser Straße 22, Ecke Grumbacher Straße. Fotos GohliserStr22-DD.jpg (2013) und 17.6.2.40-040296 vom April 2022, beide von Nordwesten: orangefarbene Klinker mit Sandstein, gemauerte Fensternischen im
    Erdgeschoss, an der Ecke flache Risalite mit Lisenen und ein drittes Obergeschoss unter dem Zeltdach. Aus beiden Fotos gerechnet: Ecke 2,86 m breit (Kataster 3,77 m), Traufe 12,0 m, Turmtraufe 14,7 m.
    ANNAHME: Hofseiten, Tiefe der Eckbalkone"""
    T, K, F = 12.02, "KlinkerOrange", "Fenstergruen"
    a, b = (-2414.81, 367.02), (-2413.31, 364.59)
    N1, N2, E, W1, W2 = [(-2395.15, 360.71), (-2409.03, 363.87)], [(-2409.08, 363.63), b], [b, a], [a, (-2413.85, 371.16)], [(-2413.49, 371.08), (-2410.32, 384.89)]
    neue_ecken(h, [((-2408.49, 363.75), N1[1]), ((-2408.55, 363.51), N2[0]), ((-2412.72, 364.46), b), ((-2414.65, 367.70), a), ((-2413.76, 371.53), W1[1]), ((-2413.41, 371.44), W2[0])])
    LN, LR, LE, LQ, LW = (math.dist(*f) for f in (N1, N2, E, W1, W2))
    A = dict(sockel=1.17, stein="Sandstein", rahmen=F, tuer=F, b=0.92, oben=T, baender=[(2.64, 0.17, 0.02), (4.35, 0.34, 0.10), (5.20, 0.17, 0.02), (7.31, 0.17, 0.02), (8.74, 0.17, 0.02), (10.90, 0.17, 0.02), (11.07, 0.08, 0.09)], reihen=[
        dict(y=1.20, stoff=K, br=0.61, fh=1.84), dict(y=4.53, stoff=K, br=0.89, fh=1.81, gw=0.15), dict(y=8.05, stoff=K, br=0.95, fh=1.68, gw=0.15)])
    ni = dict(art="nische", b=0.82, nb=1.08, nbis=2.71)
    bk = {1: dict(br=0.05, fh=2.65), 2: dict(br=0.05, fh=2.61, form="rund")}
    xn, xw = (1.54, 3.46, 5.47, 7.42, 9.42, 11.37, 13.30), [x + 0.37 for x in (0.86, 2.80, 4.77, 6.72, 8.68, 12.00)]
    eck = {0: dict(b=1.90, br=0.67, fh=1.73, teilung="drei", gw=0.13), 2: dict(form="rund", b=0.90, fh=1.72)}
    ex, qx = 2.14, 1.97                           # Achsen der Risalite
    h.front(*N1, {**A, "felder": [(0.0, LN, {"sockel": K})], "achsen": [e(x, je={0: ni, **(bk if i == 3 else {})}) for i, x in enumerate(xn)]})
    h.front(*N2, {**A, "achsen": [e(ex, je=eck)], "lisenen": [(0.0, 0.55, 1.17, T), (LR - 0.60, LR, 1.17, T)]})
    h.front(*E, {**A, "achsen": [e(1.42, je={0: dict(b=1.32, br=0.67, fh=1.75, gw=0.12), 1: dict(b=0.95, br=0.05, fh=2.63), 2: dict(b=0.90, br=0.05, fh=2.61, form="rund", gw=0.19)})], "lisenen": [(0.0, 0.16, 1.17, T), (LE - 0.20, LE, 1.17, T)]})
    h.front(*W1, {**A, "achsen": [e(qx, je=eck)], "lisenen": [(0.0, 0.42, 1.17, T), (LQ - 0.60, LQ, 1.17, T)]})
    h.front(*W2, {**A, "felder": [(0.0, LW, {"sockel": K})], "achsen": [e(x, je={0: ni, **(bk if i == 2 else {2: dict(form="rund", fh=1.72)} if i == 5 else {})}) for i, x in enumerate(xw)]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [N1[0], N1[1], N2[0], N2[1], W1[0], W1[1], W2[0], W2[1]], T, hoch=0.60)
        h.turm(s, N2, E, W1, LR, LQ, 2.64, K, first=2.2, dach="Biberschwanz", fenster=[(0.80, 0.60, 2.05, "segment"), (0.80, 0.60, 2.05, "segment"), (0.80, 0.60, 2.05, "segment")], rahmen=F)
        Z = T + 2.64
        # Sockel und Erdgeschoss
        for f, L, xs, ziegel in ((N1, LN, xn, True), (N2, LR, (ex,), False), (E, LE, (1.42,), False), (W1, LQ, (qx,), False), (W2, LW, xw, True)):
            if s < 2:
                h.pilaster(s, *f, [(0.0, L, 0.88, 1.17)], vor_=0.07)
            if ziegel:
                h.pilaster(s, *f, [(0.0, L, -0.3, 0.12)], "Quaderstein", 0.04)
                strecken = [(0.0, L)] if f is N1 else [(0.0, 9.95), (11.80, 13.05)]
                k = [v_ for x in xs for v_ in (x - 0.54, x + 0.54)]
                w = [(p, q) for p, q in zip([strecken[0][0]] + k[1::2], k[::2] + [L])]                 # Klinkerpfeiler zwischen den Nischen
                h.pilaster(s, *f, [(p, q, 3.93, 4.35) for p, q in strecken], vor_=0.02)
                h.pilaster(s, *f, [(p, q, 3.71, 3.93) for p, q in w], vor_=0.02)
                if s < 2:
                    h.pilaster(s, *f, [(p, q, 1.81, 2.00) for p, q in w], vor_=0.02)
                    h.pilaster(s, *f, [(x - 0.52, x + 0.52, 1.17, 1.79) for x in xs], "Werkstein", 0.015)
                    h.pilaster(s, *f, [(x - 0.55, x + 0.55, 1.76, 1.83) for x in xs], vor_=0.05)
                    for x in xs:                  # Schlussstein und Wulst über dem Nischenbogen
                        prisma(n, "Sandstein", rahmen(h, f), [(x - 0.08, 3.90), (x + 0.08, 3.90), (x + 0.12, 4.34), (x - 0.12, 4.34)], -0.05, 0.0)
                        bg = [(x + vz * d, y) for vz, d, y in ((-1, 0.62, 3.76), (-1, 0.36, 3.89), (-1, 0.0, 3.93), (1, 0.36, 3.89), (1, 0.62, 3.76))]
                        for (x0, y0), (x1, y1) in zip(bg, bg[1:]):
                            prisma(n, "Sandstein", rahmen(h, f), [(x0, y0), (x1, y1), (x1, y1 + 0.07), (x0, y0 + 0.07)], -0.06, 0.0)
                    h.pilaster(s, *f, [(x + vz * 0.36 - 0.06, x + vz * 0.36 + 0.06, 0.15, 0.70) for x in xs for vz in (-1, 1)] + [(x - 0.30, x + 0.30, 0.56, 0.70) for x in xs], vor_=0.03)
                kellerfenster(h, s, f, xs, 0.20, 0.58, 0.36)
            elif s < 2:
                m, w = xs[0], 1.09 if f is not E else 0.78
                h.pilaster(s, *f, [(p, q, y0, y1) for p, q in ((0.0, m - w), (m + w, L)) for y0, y1 in ((1.80, 2.02),)] + [(0.0, L, 3.71, 3.87)], vor_=0.02)
                h.pilaster(s, *f, [(m - w, m + w, 1.17, 1.76)], "Sandstein", 0.02)
                h.pilaster(s, *f, [(m - w + 0.16, m + w - 0.16, 1.28, 1.66)], "Werkstein", 0.035)
                h.pilaster(s, *f, [(m - w - 0.03, m + w + 0.03, 1.76, 1.87)], vor_=0.10)
                if f is not E:
                    kellerfenster(h, s, f, (m + 0.10,), 0.32, 0.55, 0.36)
        h.pilaster(s, *E, [(0.0, LE, 3.86, 4.35)], vor_=0.02)
        if s < 2:                                 # Stichbogen über dem Eckfenster, Schlussstein bis unter den Balkon
            R, r = rahmen(h, E), 2.2
            bg = [(1.42 + r * math.sin(w), 3.98 - r + r * math.cos(w)) for w in np.linspace(-0.36, 0.36, 7)]
            for (x0, y0), (x1, y1) in zip(bg, bg[1:]):
                prisma(n, "Sandstein", R, [(x0, y0), (x1, y1), (x1, y1 + 0.09), (x0, y0 + 0.09)], -0.08, 0.0)
            prisma(n, "Sandstein", R, [(1.32, 3.92), (1.52, 3.92), (1.58, 4.35), (1.26, 4.35)], -0.12, 0.0)
        # Obergeschosse: Verdachungen, Sohlbänke, Blendbögen
            for f, xs1, xs2 in ((N1, [x for i, x in enumerate(xn) if i != 3], [x for i, x in enumerate(xn) if i != 3]), (W2, [x for i, x in enumerate(xw) if i != 2], [x for i, x in enumerate(xw) if i != 2]), (N2, [ex], [ex]), (W1, [qx], [qx])):
                bankkonsolen(h, s, f, xs1, 5.31, 1.56)
                bankkonsolen(h, s, f, xs2, 8.89, 1.56)
                hoch = [x for x in xs1 if not (f in (N2, W1) or (f is W2 and x == xw[5]))]
                h.pilaster(s, *f, [(x - 0.60, x + 0.60, 7.38, 7.60) for x in xs1], vor_=0.045)
                h.pilaster(s, *f, [(x - 0.72, x + 0.72, 7.60, 7.69) for x in hoch], vor_=0.12)
                h.pilaster(s, *f, [(x - 0.79, x + 0.79, 7.69, 7.79) for x in hoch], vor_=0.20)
        for f, m, r in ((N2, ex, True), (W1, qx, False), (W2, xw[5], False)):
            t = 0.78 if f is not W2 else 0.62
            if s < 2:
                h.pilaster(s, *f, [(m - t - 0.05, m + t + 0.05, 7.68, 7.76)], vor_=0.13)
                h.pilaster(s, *f, [(m - t - 0.11, m + t + 0.11, 7.76, 7.86)], vor_=0.19)
            lunette(h, s, f, m, 7.86, t, 0.76, relief=r)
        # Lisenen der Risalite: Profile auf halber Geschosshöhe und Gurte
        lis = [(N2, 0.0, 0.55), (N2, LR - 0.60, LR), (E, 0.0, 0.16), (E, LE - 0.20, LE), (W1, 0.0, 0.42), (W1, LQ - 0.60, LQ)]
        if s < 2:
            for f, x0, x1 in lis:
                h.pilaster(s, *f, [(x0, x1, y, y + v_) for y, v_ in ((2.64, 0.17), (5.20, 0.17), (6.26, 0.16), (7.31, 0.17), (8.74, 0.17), (10.12, 0.13), (10.90, 0.17))], vor_=0.08)
                h.pilaster(s, *f, [(x0, x1, y, y + 0.05) for y in (6.42, 10.25)], vor_=0.12)
        # Eckgeschoss
        for f, L, m in ((N2, LR, LR / 2), (E, LE, LE / 2), (W1, LQ, LQ / 2)):
            kiste(n, "Sandstein", rahmen(h, f), 0.0, L, T + 0.36, T + 0.44, -0.06 if s < 2 else -0.015, 0.0)
            kiste(n, "Sandstein", rahmen(h, f), 0.0, L, T + 0.44, T + 0.54, -0.14 if s < 2 else -0.02, 0.0)
            h.pilaster(s, *f, [(0.0, L, Z - 0.36, Z)], vor_=0.03)
            if s < 2:
                h.pilaster(s, *f, [(p, q, 13.49, 13.64) for p, q in ((0.0, m - 0.57), (m + 0.57, L))], vor_=0.02)
                h.pilaster(s, *f, [(m - 0.70, m + 0.70, T + 0.46, T + 0.58)], vor_=0.17)
                h.pilaster(s, *f, [(0.0, L, Z - 0.10, Z)], vor_=0.16)
            schulterfeld(h, s, f, m, T + 2.05, 0.80, Z)
        for f, x0, x1 in lis:
            h.pilaster(s, *f, [(x0, x1, T + 0.54, Z)], vor_=0.05)
            if x1 - x0 > 0.3:
                m = (x0 + x1) / 2
                eckkonsole(h, s, f, m - 0.17, m + 0.17, 13.45, Z)
        # Balkone
        for f, m, bb, t in ((N1, xn[3], 2.60, 0.85), (W2, xw[2], 2.60, 0.80), (E, LE / 2, 2.84, 0.85)):
            for y in (4.55, 8.06):
                rautengitter(h, s, f, m, y, bb, t, hoch=0.98, aus=0.0, ringe=False)
        # Gauben: über den Fensterachsen, außen gekuppelt
        dx = lambda i, j: (xn[i] + xn[j]) / 2                                                                       # noqa: E731
        for x, dop in ((dx(0, 1), True), (xn[2], False), (xn[3], False), (xn[4], False), (dx(5, 6), True)):
            h.gaube(s, *N1, x, T + 0.58, 1.72 if dop else 0.86, 1.30, t=0.10, stoff="Biberschwanz", giebel=False, doppel=dop, rahmen=F)
        for x, dop in ((1.62, True), (5.35, True), (9.25, True), (12.25, False)):
            h.gaube(s, *W2, x, T + 0.58, 1.72 if dop else 0.86, 1.30, t=0.10, stoff="Biberschwanz", giebel=False, doppel=dop, rahmen=F)
        H, S = [(-2400.4, 375.9), (-2392.1, 374.0)], [(-2410.3, 384.9), (-2400.5, 382.6)]             # Hofseiten nach dem Orthophoto 2025/26
        for f, x, w in ((H, 1.3, 0.8), (H, 4.4, 1.5), (H, 7.3, 0.8), (S, 3.1, 1.0), (S, 6.8, 1.0)):
            h.gaube(s, *f, x, T + 0.58, w, 1.30, t=0.0, stoff="Biberschwanz", giebel=False, doppel=w > 1.2, rahmen="Fensterweiss")
        R = rahmen(h, H)
        for y in (1.20, 4.53, 8.05):
            kiste(n, "Blech", R, 3.0, 5.8, y - 0.22, y, -1.5, 0.0, st(0.3))
            if s < 2:
                for x0, x1, t0, t1 in ((3.0, 5.8, -1.5, -1.45), (3.0, 3.05, -1.5, 0.0), (5.75, 5.8, -1.5, 0.0)):
                    kiste(n, "Gittergrau", R, x0, x1, y, y + 1.0, t0, t1, st(0.3))
        fallrohre(h, s, N1, (LN - 0.12,), T)
        fallrohre(h, s, W2, (0.12, 10.78), T)
    return dict(traufe=T, dach="Biberschwanz", mansardstoff="Biberschwanz", giebelstoff="Biberschwanz", rueckwand=K, rueckreihen=(1.20, 4.53, 8.05), zutaten=[oben],
                neben=[dict(bei=(-2396.2, 374.95), stoff="PutzHell", achsen=3), dict(bei=(-2401.1, 380.2), stoff="PutzHell"), dict(bei=(-2401.0, 376.8), stoff="PutzHell")])



def wappenfeld(h, s, f, xs, y):
    """Verdachung mit liegendem Schmuckfeld (Ring zwischen zwei Rechtecken) im Fries über den Fenstern der betonten Achsen"""
    if s == 2:
        return
    R = rahmen(h, f)
    for x in xs:
        h.pilaster(s, *f, [(x - 0.66, x + 0.66, y - 0.08, y)], vor_=0.10)
        h.pilaster(s, *f, [(x - 0.72, x + 0.72, y, y + 0.09)], vor_=0.18)
        h.pilaster(s, *f, [(x - 0.56, x + 0.56, y + 0.13, y + 0.50)], vor_=0.05)
        h.pilaster(s, *f, [(x + vz * 0.36 - 0.16, x + vz * 0.36 + 0.16, y + 0.20, y + 0.43) for vz in (-1, 1)], "Werkstein", 0.075)
        if s == 0:
            h.netze[0].rohr("Sandstein", [R.p(x + 0.11 * math.cos(w), y + 0.315 + 0.13 * math.sin(w), -0.06) for w in np.linspace(0.0, 2 * math.pi, 9)], 0.03, 4, enden=False)


def gohliser24(h):
    """Gohliser Straße 24, Ecke Grumbacher Straße. Foto GohliserStr24-DD.jpg (2013) von Südwesten: honiggelbe Klinker mit Sandstein, Eckladen mit Freitreppe, Eckgeschoss mit Attika und Zwiebelhaube. Aus dem Foto gerechnet
    (Kamera auf den Stufen gegenüber angenommen, Höhen am Gelände und an der Attika im DOM1 geprüft): Traufe 12,0 m, Attika 15,3 m, Spitze 20,7 m. ANNAHME: Hofseiten, Tiefe der Balkone; Ladenschild ohne Schrift"""
    T, K, F = 12.02, "KlinkerHonig", "Fensterweiss"
    a, b = (-2420.22, 343.45), (-2417.90, 344.89)
    W1, W2, E, S1, S2 = [(-2424.20, 325.42), (-2420.95, 339.50)], [(-2421.13, 339.54), a], [a, b], [b, (-2414.10, 344.04)], [(-2414.18, 343.70), (-2400.47, 340.60)]
    neue_ecken(h, [((-2420.87, 339.83), W1[1]), ((-2421.05, 339.87), W2[0]), ((-2413.88, 343.99), S1[1]), ((-2413.96, 343.65), S2[0])])
    LW, LQ, LE, LR, LS = (math.dist(*f) for f in (W1, W2, E, S1, S2))
    A = dict(sockel=1.50, sockelstoff="Quaderstein", stein="Sandstein", rahmen=F, tuer=F, b=0.92, oben=T, baender=[(1.95, 0.17, 0.02), (2.96, 0.17, 0.02), (3.98, 0.17, 0.02), (4.65, 0.34, 0.10), (11.07, 0.17, 0.02)], reihen=[
        dict(y=1.50, stoff=K, br=0.61, fh=1.79), dict(y=4.85, stoff=K, br=0.79, fh=1.83, gw=0.15), dict(y=8.35, stoff=K, br=0.65, fh=1.87, gw=0.15)])
    ni = dict(art="nische", b=0.80, nb=1.08, nbis=2.57)
    laden = {0: dict(art="laden", b=1.86, ab=0.69, bis=3.90)}
    xw, xs = (2.10, 5.50, 7.55, 9.57, 11.62, 13.62), (0.62, 2.52, 4.53, 6.58, 8.62, 12.00)
    qx, ex, lx, rx = 1.97, 1.92, 2.22, 1.76       # Achsen der Risalite und ihrer Schaufenster
    zeile = lambda x: {0: ni}                                                                                         # noqa: E731
    h.front(*W1, {**A, "felder": [(0.0, LW, {"sockel": K})], "achsen": [e(x, je=zeile(x)) for x in xw]})
    h.front(*W2, {**A, "achsen": [e(qx, je={0: {**laden[0], "x": lx}})]})
    h.front(*E, {**A, "achsen": [e(LE / 2, b=1.36, teilung="T", je={0: dict(art="tuer", b=0.97, ab=0.58, bis=3.94, tuerglas=True, gewaende=None), 1: dict(br=0.05, fh=2.76, form="segment", gw=0.18), 2: dict(br=0.05, fh=2.70, form="segment", gewaende=None)})]})
    h.front(*S1, {**A, "achsen": [e(ex, je={0: {**laden[0], "x": rx}})]})
    h.front(*S2, {**A, "felder": [(0.0, LS, {"sockel": K})], "achsen": [e(x, je=zeile(x)) for x in xs]})
    N = [(-2411.1, 322.4), (-2424.2, 325.4)]       # nach dem Orthophoto 2021
    h.front(*N, {**A, "baender": [], "achsen": [e(x_, b=0.62) for x_ in (2.4, 6.7, 11.0)]})

    def oben(h, s):
        n, m = h.netze[s], LE / 2
        h.traufgesims(s, N, T)
        h.traufgesims(s, [W1[0], W1[1], W2[0], W2[1], S1[0], S1[1], S2[0], S2[1]], T, hoch=0.32)
        for x_ in (2.4, 6.7, 11.0):
            h.gaube(s, *N, x_, T + 0.45, 0.85, 1.35, stoff="Schieferschuppen", giebel=False)
        betont = ((W1, xw[::2]), (W2, (qx,)), (S1, (ex,)), (S2, xs[1::2]))
        schlicht = ((W1, xw[1::2]), (S2, xs[::2]))
        # Fries unter dem Kranzgesims
        for f, L in ((W1, LW), (W2, LQ), (E, LE), (S1, LR), (S2, LS)):
            h.pilaster(s, *f, [(0.0, L, 11.47, 11.74)], vor_=0.02)
        for f, xs_ in betont:
            wappenfeld(h, s, f, xs_, 11.32)
            for x in xs_:
                if s < 2:
                    h.pilaster(s, *f, [(x - 0.66, x + 0.66, 7.80, 7.88)], vor_=0.12)
                    h.pilaster(s, *f, [(x - 0.79, x + 0.79, 7.88, 7.98)], vor_=0.20)
                    prisma(n, "Sandstein", rahmen(h, f), [(x - 0.07, 8.52), (x + 0.07, 8.52), (x + 0.16, 8.87), (x - 0.16, 8.87)], -0.10, 0.0)
                lunette(h, s, f, x, 7.98, 0.60, 0.62, 0.15, relief=True)
        if s < 2:
            for f, xs_ in schlicht:
                h.pilaster(s, *f, [(x - 0.70, x + 0.70, 7.80, 7.88) for x in xs_], vor_=0.12)
                h.pilaster(s, *f, [(x - 0.79, x + 0.79, 7.88, 7.98) for x in xs_], vor_=0.20)
            for f, xs_ in betont + schlicht:
                h.pilaster(s, *f, [(x - 0.61, x + 0.61, 7.58, 7.80) for x in xs_], vor_=0.045)
                bankkonsolen(h, s, f, xs_, 5.53, 1.50)
                h.pilaster(s, *f, [(x - 0.71, x + 0.71, 8.88, 9.00) for x in xs_], vor_=0.13)
        # Sockel und Erdgeschoss: Nischen unter Steinbögen
        for f, L, xs_ in ((W1, LW, xw), (S2, LS, xs)):
            k = [v_ for x in xs_ for v_ in (x - 0.54, x + 0.54)]
            w = [(p, q) for p, q in zip([0.0] + k[1::2], k[::2] + [L]) if q > p]
            h.pilaster(s, *f, [(0.0, L, 1.18, 1.50)], vor_=0.05)
            if s < 2:
                h.pilaster(s, *f, [(0.0, L, 1.18, 1.32)], vor_=0.10)
                h.pilaster(s, *f, [(p, q, 1.95, 2.12) for p, q in w], vor_=0.02)
                h.pilaster(s, *f, [(max(x - 0.52, 0.02), x + 0.52, 1.50, 1.95) for x in xs_], "Werkstein", 0.015)
                h.pilaster(s, *f, [(max(x - 0.55, 0.0), x + 0.55, 2.05, 2.12) for x in xs_], vor_=0.05)
                R = rahmen(h, f)
                for x in xs_:
                    r, y0 = 1.20, 4.07
                    P = lambda d, g: (x + d * math.sin(g), y0 - r + d * math.cos(g))                                  # noqa: E731
                    W = np.linspace(0.47, -0.47, 7 if s == 0 else 4)
                    for g0, g1 in zip(W, W[1:]):
                        prisma(n, "Sandstein", R, [P(r, g0), P(r + 0.20, g0 * 1.12), P(r + 0.20, g1 * 1.12), P(r, g1)], -0.045, 0.0)
                    prisma(n, "Sandstein", R, [(x - 0.10, 4.03), (x + 0.10, 4.03), (x + 0.15, 4.64), (x - 0.15, 4.64)], -0.08, 0.0)
                h.pilaster(s, *f, [(x + vz * 0.35 - 0.07, x + vz * 0.35 + 0.07, 0.0, 0.62) for x in xs_ for vz in (-1, 1)] + [(x - 0.42, x + 0.42, 0.56, 0.70) for x in xs_], vor_=0.03)
            kellerfenster(h, s, f, xs_, 0.02, 0.56, 0.54)
        for f, L, x in ((W2, LQ, lx), (S1, LR, rx)):
            w = 0.93 + 0.17
            if s < 2:
                h.pilaster(s, *f, [(p, q, y, y + 0.17) for p, q in ((0.0, x - w), (x + w, L)) for y in (1.95, 2.96)] + [(0.0, L, 3.98, 4.15)], vor_=0.02)
                h.pilaster(s, *f, [(x + vz * 1.015 - 0.085, x + vz * 1.015 + 0.085, 0.55, 3.98) for vz in (-1, 1)] + [(x - w, x + w, 3.90, 3.98)], vor_=0.05)
                h.pilaster(s, *f, [(x - w, x + w, 0.55, 0.69)], vor_=0.10)
                h.pilaster(s, *f, [(p, q, 1.18, 1.32) for p, q in ((0.0, x - w), (x + w, L))], vor_=0.10)
                h.pilaster(s, *f, [(p, q, 1.32, 1.50) for p, q in ((0.0, x - w), (x + w, L))], vor_=0.05)
                kellerfenster(h, s, f, (x - 0.12,), -0.20, 0.55, 0.42)
            kiste(n, "Fensterdunkel", rahmen(h, f), x - 0.90, x + 0.90, 3.52, 3.87, 0.02, 0.06, st(0.35, 0.0))
        # Ladentür an der Ecke
        R = rahmen(h, E)
        kiste(n, "Sandstein", R, m - 0.49, m + 0.49, 2.90, 3.07, 0.0, 0.33)
        if s < 2:
            h.pilaster(s, *E, [(m + vz * 0.55 - 0.065, m + vz * 0.55 + 0.065, 0.58, 3.96) for vz in (-1, 1)] + [(p, q, 1.32, 1.50) for p, q in ((0.0, m - 0.62), (m + 0.62, LE))], vor_=0.05)
            h.pilaster(s, *E, [(p, q, 1.18, 1.32) for p, q in ((0.0, m - 0.62), (m + 0.62, LE))], vor_=0.10)
            r, y0 = 0.95, 4.12
            P = lambda d, g: (m + d * math.sin(g), y0 - r + d * math.cos(g))                                          # noqa: E731
            W = np.linspace(0.62, -0.62, 7)
            for g0, g1 in zip(W, W[1:]):
                prisma(n, "Sandstein", R, [P(r, g0), P(r + 0.22, g0 * 1.15), P(r + 0.22, g1 * 1.15), P(r, g1)], -0.05, 0.0)
            prisma(n, "Sandstein", R, [(m - 0.09, 4.05), (m + 0.09, 4.05), (m + 0.14, 4.50), (m - 0.14, 4.50)], -0.10, 0.0)
        freitreppe(h, s, E, m, 1.35, 0.58, stufen=5, tritt=0.24, wangen=False)
        # Eckfenster mit Stichbogen, darunter Steinfeld; Läufer aus Sandstein an den Klinkerkanten
        segmentrahmen(h, s, E, (m,), 1.36, 8.40, 11.05, 0.18, 0.42)
        if s < 2:
            h.pilaster(s, *E, [(m - 1.02, m + 1.02, 7.66, 7.98)], vor_=0.03)
            prisma(n, "Sandstein", R, [(m - 0.10, 7.55), (m + 0.10, 7.55), (m + 0.15, 7.98), (m - 0.15, 7.98)], -0.09, 0.0)
            h.pilaster(s, *E, [(p, q, y, y + 0.16) for p, q in ((0.0, m - 0.88), (m + 0.88, LE)) for y in (6.25, 6.97, 9.83, 10.44)], vor_=0.02)
            for f, x0 in ((W2, 0.0), (S1, LR - 0.46)):
                h.pilaster(s, *f, [(x0, x0 + 0.46, y, y + 0.16) for y in (5.58, 6.28, 6.97, 7.70, 8.42, 9.15, 9.83, 10.50)], vor_=0.02)
        for y in (4.83, 8.35):
            pfostenbalkon(h, s, E, m, y, 3.02, 0.92, g="Gusseisen", kugel=False)
        # Eckgeschoss mit Attika
        g = h.turm(s, W2, E, S1, LQ, LR, 3.12, K, first=0.0, fenster=[(0.66, 0.44, 1.85, "gerade"), (0.70, 0.44, 1.85, "gerade"), (0.66, 0.44, 1.85, "gerade")], rahmen=F)
        for f, L in ((W2, LQ), (E, LE), (S1, LR)):
            h.pilaster(s, *f, [(0.0, L, 14.11, 14.54)], vor_=0.03)
            h.pilaster(s, *f, [(0.0, L, 14.78, 15.34)], vor_=0.05)
            if s < 2:
                h.pilaster(s, *f, [(0.0, L, 15.24, 15.36), (0.0, L, 14.95, 15.03)], vor_=0.10)
                h.pilaster(s, *f, [(0.0, L, T + 0.32, T + 0.42)], vor_=0.06)
        h.traufgesims(s, [g[4], *g[:4], g[4]], 14.76, vor_=0.30, rinne=False, hoch=0.26)
        for f, x0, x1 in ((E, 0.0, 0.34), (E, LE - 0.34, LE), (W2, 0.0, 0.32), (S1, LR - 0.32, LR), (W2, LQ - 0.10, LQ), (S1, 0.0, 0.10)):
            h.pilaster(s, *f, [(x0, x1, T + 0.42, 14.54)], vor_=0.06)
            if f is E and s < 2:
                c = (x0 + x1) / 2
                konsole_ = [(0.0, 14.10), (-0.10, 14.14), (-0.16, 14.30), (-0.24, 14.52), (0.0, 14.52)]
                for (t0, y0), (t1, y1) in zip(konsole_[:-2], konsole_[1:-1]):
                    kiste(n, "Sandstein", R, c - 0.14, c + 0.14, y0, y1, t1, 0.0)
                h.pilaster(s, *E, [(x0, x1, 14.78, 15.40)], vor_=0.12)
                h.pilaster(s, *E, [(x0 - 0.03, x1 + 0.03, 15.32, 15.46), (x0 - 0.03, x1 + 0.03, 14.54, 14.80)], vor_=0.34 if s == 0 else 0.30)
        for f, x in ((W2, 0.22), (S1, LR - 0.22)):
            u = np.subtract(f[1], f[0]) / math.dist(*f)
            ort = np.asarray(f[0]) + u * x + np.array([u[1], -u[0]]) * 0.18
            h.helm(s, ort, 15.34, [(0.13, 0.0), (0.13, 0.10), (0.06, 0.14), (0.16, 0.24), (0.21, 0.36), (0.16, 0.50), (0.04, 0.58)], seiten=8, stoff="Sandstein", grat=False)
        h.zelt(s, g, 15.10, 0.35, "Schiefergrat", -0.30)
        u = np.subtract(E[1], E[0]) / LE
        mitte = np.mean(E, axis=0) + np.array([u[1], -u[0]]) * 2.0
        w = math.degrees(math.atan2(-u[1], u[0]))
        klosterhaube(h, s, mitte, 15.10, [(1.62, 0.0), (1.70, 0.7), (1.72, 1.45), (1.62, 2.0), (1.42, 2.35), (1.10, 2.60), (0.84, 2.72), (0.62, 2.82), (0.62, 2.88)], w, "Schieferschuppen", "Schieferschuppen", fase=0.16)
        klosterhaube(h, s, mitte, 17.95, [(0.48, 0.0), (0.45, 0.06), (0.45, 0.68), (0.56, 0.74), (0.56, 0.86), (0.40, 1.02), (0.31, 1.35), (0.22, 1.85), (0.10, 2.30), (0.05, 2.42)], w, "Blechgrau", "Blechgrau", fase=0.10)
        h.helm(s, mitte, 20.33, [(0.04, 0.0), (0.12, 0.08), (0.13, 0.16), (0.03, 0.26)], seiten=6, stoff="Blechgrau", grat=False, spitze=0.2)
        # Gauben: abwechselnd einfach und gekuppelt
        for f, reihe in ((W1, ((2.10, False), (6.52, True), (9.57, False), (11.62, False), (13.55, False))), (S2, ((1.57, True), (4.60, False), (7.60, True), (12.00, False)))):
            for x, dop in reihe:
                h.gaube(s, *f, x, T + 0.52, 1.75 if dop else 0.80, 1.18, t=0.06, stoff="Schieferschuppen", giebel=False, doppel=dop, rahmen=F)
        fallrohre(h, s, W1, (4.10, LW - 0.12), T)
        fallrohre(h, s, S2, (0.12, 10.05), T)
    return dict(traufe=T, dach="Schieferschuppen", mansardstoff="Schieferschuppen", giebelstoff="Schieferschuppen", rueckwand="PutzHell", neben=[dict(bei=(-2401.55, 335.85), stoff=K)], rueckreihen=(1.50, 4.85, 8.35), zutaten=[oben])


def balusterbalkon(h, s, f, m, y, b, t, platte=0.17, sockel=0.21, hoch=0.86, stein="Sandstein"):
    """Steinbalkon auf zwei Voluten: Platte, Eckpostamente, gedrehte Baluster und breiter Handlauf. y: Oberkante der Platte"""
    n, R = h.netze[s], rahmen(h, f)
    x0, x1, p = m - b / 2, m + b / 2, 0.34
    kiste(n, stein, R, x0 - 0.12, x1 + 0.12, y - platte, y, -t - 0.12, 0.0)
    if s < 2:
        kiste(n, stein, R, x0 - 0.05, x1 + 0.05, y - platte - 0.09, y - platte, -t - 0.05, 0.0)
        for vz in (-1, 1):
            konsole(n, R, m + vz * (b / 2 - 0.38), y - platte - 0.09, t - 0.12, s, b=0.34, hoch=0.72)
    kiste(n, stein, R, x0, x1, y, y + sockel, -t, 0.0)
    if s == 2:
        kiste(n, stein, R, x0, x1, y + sockel, y + hoch, -t, 0.0)
        return
    kiste(n, stein, R, x0 - 0.05, x1 + 0.05, y + hoch - 0.13, y + hoch, -t - 0.05, -t + 0.24)
    for vz in (-1, 1):
        a = sorted((m + vz * b / 2, m + vz * (b / 2 - p)))
        kiste(n, stein, R, *a, y + sockel, y + hoch - 0.13, -t, -t + 0.22)
        a = sorted((m + vz * (b / 2 + 0.05), m + vz * (b / 2 - 0.24)))
        kiste(n, stein, R, *a, y + hoch - 0.13, y + hoch, -t + 0.24, 0.0)
        a = sorted((m + vz * b / 2, m + vz * (b / 2 - 0.20)))
        kiste(n, stein, R, *a, y + sockel, y + hoch - 0.13, -0.14, 0.0)
    H = hoch - 0.13 - sockel
    profil = [(0.075, 0.0), (0.045, 0.10 * H), (0.085, 0.38 * H), (0.040, 0.70 * H), (0.070, 0.90 * H), (0.070, H)]
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    ort = lambda x, w: np.asarray(f[0]) + u * x - np.array([u[1], -u[0]]) * w                                          # noqa: E731
    k = max(4, round((b - 2 * p) / 0.265))
    orte = [ort(x0 + p + (b - 2 * p) * (i + 0.5) / k, t - 0.11) for i in range(k)] + [ort(m + vz * (b / 2 - 0.11), 0.14 + (t - 0.36) * q) for vz in (-1, 1) for q in ((0.28, 0.76) if t > 0.65 else (0.5,))]
    for o in orte:
        h.helm(s, o, y + sockel, profil if s == 0 else [(0.06, 0.0), (0.06, H)], 6 if s == 0 else 4, 0.0, stein, False)


def tafelsturz(h, s, f, xs, b, y, oben, halb=0.80, gw=0.15):
    """Gerader Sturz mit vertieftem Spiegel und waagerechter Verdachung über einem Fenster. y: Oberkante der Öffnung, oben: Oberkante der Verdachung"""
    if s == 2:
        return
    for x in xs:
        a = b / 2 + gw
        h.pilaster(s, *f, [(x - a, x + a, y + gw, oben - 0.22)], vor_=0.05)
        h.pilaster(s, *f, [(x - a - 0.05, x - a + 0.13, y - 0.05, oben - 0.22), (x + a - 0.13, x + a + 0.05, y - 0.05, oben - 0.22)], vor_=0.075)
        h.pilaster(s, *f, [(x - b / 2 + 0.04, x + b / 2 - 0.04, y + gw + 0.03, oben - 0.28)], "Werkstein", 0.075)
        h.pilaster(s, *f, [(x - a - 0.06, x + a + 0.06, oben - 0.22, oben - 0.11)], vor_=0.13)
        h.pilaster(s, *f, [(x - halb, x + halb, oben - 0.11, oben)], vor_=0.22)


def diamant(h, s, f, xs, y, b, hoch):
    """Kleiner Diamantquader mit Randleiste in der Wandfläche"""
    if s == 2:
        return
    n, R = h.netze[s], rahmen(h, f)
    h.pilaster(s, *f, [(x - b / 2, x + b / 2, y, y + hoch) for x in xs], vor_=0.03)
    for x in xs:
        P, c = [(x - b * 0.36, y + hoch * 0.14), (x + b * 0.36, y + hoch * 0.14), (x + b * 0.36, y + hoch * 0.86), (x - b * 0.36, y + hoch * 0.86)], R.p(x, y + hoch / 2, -0.11)
        for (xa, ya), (xb, yb) in zip(P, P[1:] + P[:1]):
            m = R.u * ((xa + xb) / 2 - x) + UP * ((ya + yb) / 2 - y - hoch / 2)
            flaeche(n, "Sandstein", [R.p(xa, ya, -0.03), R.p(xb, yb, -0.03), c], st(0.5, 0.0), R.a + m * 2)


def gohliser21(h):
    """Gohliser Straße 21, Ecke Grumbacher Straße. Foto GohliserStr21-DD.jpg (2013) von Norden: rote Klinker mit hellem Sandstein, verputztes Erdgeschoss, Eckgeschoss mit zwei Giebeln,
    Schieferpyramide, offener Laterne und Zwiebel. Aus dem Foto gerechnet (Kamera aus Grundriss und Gelände, Mauerfuß als Höhenmarke, 1,3 px): Traufe 11,8 m, Giebelspitzen 19 m, Kugel 23,4 m.
    ANNAHME: Südseite, Rückseite, Fenster hinter der Fichte an der Ostfront; Klingeltafel, Leuchten und Schilder weggelassen"""
    T, K, H_, F = 11.80, "KlinkerDunkel", "PutzHell", "Fensterdunkel"
    a, b = (-2437.26, 370.52), (-2434.80, 372.04)
    O, OR, E, NR, N = [(-2430.87, 389.77), (-2434.23, 375.57)], [(-2433.98, 375.51), b], [b, a], [a, (-2441.01, 371.35)], [(-2440.93, 371.69), (-2452.90, 374.36)]
    neue_ecken(h, [((-2433.83, 376.14), OR[0]), ((-2434.08, 376.20), O[1]), ((-2440.42, 371.58), N[0]), ((-2440.50, 371.24), NR[1])])
    LO, LOR, LE, LNR, LN = (math.dist(*f) for f in (O, OR, E, NR, N))
    A = dict(sockel=1.20, sockelstoff=H_, stein="Sandstein", rahmen=F, tuer=F, b=0.89, teilung="T", oben=T, baender=[(3.68, 0.14, 0.06), (6.81, 0.17, 0.02), (8.48, 0.17, 0.02), (10.98, 0.16, 0.07)], reihen=[
        dict(y=1.20, stoff=H_, br=0.60, fh=1.84, gewaende=None), dict(y=4.56, stoff=K, br=0.60, fh=1.81, gw=0.16), dict(y=8.04, stoff=K, br=0.60, fh=1.65, gw=0.16)])
    G = {**A, "sockel": 0.40}
    laden = {0: dict(art="laden", b=1.86, ab=1.14, bis=3.33)}
    xo, xn = (1.61, 3.70, 5.75, 7.80, 9.85, 11.88, 13.80), (1.08, 3.03, 4.98, 6.91, 8.86, 10.80)
    m, mo, mn = LE / 2, LOR / 2, LNR / 2
    h.front(*O, {**A, "achsen": [e(x, je={0: dict(b=1.02)}) for x in xo]})
    h.front(*OR, {**G, "achsen": [e(mo, je=laden)]})
    h.front(*E, {**G, "achsen": [e(m, b=1.14, je={0: dict(art="tuer", b=1.28, ab=0.92, bis=3.31, tuerglas=True), 1: dict(br=-0.09, fh=2.52), 2: dict(br=-0.17, fh=2.55)})]})
    h.front(*NR, {**G, "achsen": [e(mn, je=laden)]})
    h.front(*N, {**A, "achsen": [e(x, je={0: dict(b=1.02), 2: dict(teilung="kreuz")} if i > 3 else {0: dict(b=1.02)}) for i, x in enumerate(xn)]})
    S = [(-2442.6, 392.5), (-2430.9, 389.8)]       # nach dem Orthophoto 2025/26
    h.front(*S, {**A, "baender": [], "achsen": [e(3.8, b=0.8), e(7.8, b=0.8)]})
    alle = ((O, LO), (OR, LOR), (E, LE), (NR, LNR), (N, LN))

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, S, T)
        for x in (3.8, 7.8):
            h.gaube(s, *S, x, T + 0.65, 1.4, 1.3, giebel=True, doppel=True, rahmen=F)
        zug = [O[0], O[1], OR[0], b, a, NR[1], N[0], N[1]]
        h.traufgesims(s, zug, T, hoch=0.32, vor_=0.46)
        # Fries, Gurtgesims und Brüstungszone zwischen Erdgeschoss und erstem Obergeschoss
        for f, L in alle:
            h.pilaster(s, *f, [(0.0, L, 11.14, 11.50)], H_, 0.03)
            h.pilaster(s, *f, [(0.0, L, 3.82, 4.04), (0.0, L, 4.55, 5.03)], H_, 0.03)
            h.pilaster(s, *f, [(0.0, L, 4.36, 4.55)], "Sandstein", 0.09)
            h.pilaster(s, *f, [(0.0, L, 5.16, 5.33)] if f is not E else [(0.0, m - 0.73, 5.16, 5.33), (m + 0.73, L, 5.16, 5.33)], "Sandstein", 0.02)
        h.traufgesims(s, zug, 4.33, vor_=0.24, rinne=False, hoch=0.29, ende=0.05)
        for f, L in alle:                          # Sohlbankgesims, an der Ecke durch die Balkontür unterbrochen
            for p, q in ([(0.0, L)] if f is not E else [(0.0, m - 0.6), (m + 0.6, L)]):
                h.pilaster(s, *f, [(p, q, 5.03, 5.15)], vor_=0.15)
        # Erdgeschoss der Flügel in glatten Quaderlagen, darunter der abgesetzte Sockel
        for f, L, xs in ((O, LO, xo), (N, LN, xn)):
            nutenquader(h, s, f, [1.80 + 0.332 * i for i in range(6)], 0.305, [(x - 0.51, x + 0.51, 1.0, 3.64) for x in xs], 0.04, H_)
            h.pilaster(s, *f, [(0.0, L, 1.04, 1.20)], H_, 0.10)
            h.pilaster(s, *f, [(0.0, L, 0.0, 1.04)], H_, 0.05)
            d = xs[:2] + xs[-2:]                    # äußere Achsen betont, die mittleren schlicht
            g_ = xs[2:-2]
            tafelsturz(h, s, f, d, 0.89, 10.29, 10.95)
            for x in d:
                giebelchen(h, s, f, x, 7.35, 0.81, 0.60)
            if s < 2:
                h.pilaster(s, *f, [(x - 0.605, x + 0.605, 7.13, 7.35) for x in d + g_], vor_=0.05)
                h.pilaster(s, *f, [(x - 0.55, x + 0.55, 7.55, 8.25) for x in d] + [(x - 0.66, x + 0.66, 8.18, 8.48) for x in d], vor_=0.045)
                h.pilaster(s, *f, [(x - 0.79, x + 0.79, 7.35, 7.50) for x in g_], vor_=0.20)
                h.pilaster(s, *f, [(x - 0.66, x + 0.66, 7.50, 7.74) for x in g_], vor_=0.05)
            diamant(h, s, f, g_, 7.94, 0.30, 0.32)
        for f, L, x in ((OR, LOR, mo), (NR, LNR, mn)):
            tafelsturz(h, s, f, (x,), 0.89, 10.29, 11.0)
            lunette(h, s, f, x, 7.50, 0.80, 0.60, 0.16)
            if s < 2:
                h.pilaster(s, *f, [(x - 0.605, x + 0.605, 7.13, 7.36)], vor_=0.05)
                h.pilaster(s, *f, [(x - 0.80, x + 0.80, 7.36, 7.50)], vor_=0.20)
                h.pilaster(s, *f, [(x - 0.55, x + 0.55, 7.95, 8.25), (x - 0.66, x + 0.66, 8.18, 8.48)], vor_=0.045)
                h.pilaster(s, *f, [(x - 1.09, x - 0.93, 1.0, 3.40), (x + 0.93, x + 1.09, 1.0, 3.40), (x - 0.93, x + 0.93, 3.33, 3.40), (x - 0.93, x + 0.93, 0.98, 1.14)], H_, 0.03)
        # Ecke: Haustür mit Freitreppe, zwei Balkone
        tafelsturz(h, s, E, (m,), 1.14, 10.42, 11.0, 0.86)
        if s < 2:
            h.pilaster(s, *E, [(m - 0.79, m - 0.64, 0.92, 3.39), (m + 0.64, m + 0.79, 0.92, 3.39), (m - 0.64, m + 0.64, 3.31, 3.39)], H_, 0.03)
            h.pilaster(s, *E, [(m + vz * 1.18 - 0.13, m + vz * 1.18 + 0.13, 9.34, 9.51) for vz in (-1, 1)], vor_=0.12)
        freitreppe(h, s, E, m, 1.60, 0.90, stufen=4, tritt=0.30, wangen=False)
        R = rahmen(h, E)
        for i, (y, w) in enumerate(((0.47, 1.35), (0.25, 1.60))):
            kiste(n, "Sockelstein", R, m - w, m + w, -0.4, y, -1.45 - 0.32 * i, 0.0)
        if s == 0:
            for vz in (-1, 1):
                n.rohr("Gusseisen", [R.p(m + vz * 0.95, 1.95, -0.02), R.p(m + vz * 0.95, 1.92, -0.10), R.p(m + vz * 1.40, 1.30, -0.85), R.p(m + vz * 1.40, 0.30, -0.85)], 0.02, 5)
        balusterbalkon(h, s, E, m, 4.42, 2.80, 0.72, 0.16, 0.12, 0.74)
        balusterbalkon(h, s, E, m, 7.83, 2.80, 0.72)
        # Eckgeschoss
        g = h.turm(s, OR, E, NR, LOR, LNR, 3.55, K, first=0.0, fenster=[(0.74, 0.34, 1.70, "gerade")] * 3, rahmen=F)
        y = T + 3.55
        for f, L, x in ((OR, LOR, mo), (E, LE, m), (NR, LNR, mn)):
            h.pilaster(s, *f, [(0.0, L, T + 0.05, 12.05)], vor_=0.03)
            h.pilaster(s, *f, [(p, q, 12.05, 12.35) for p, q in ((0.0, x - 0.37), (x + 0.37, L))], vor_=0.05)
            tafelsturz(h, s, f, (x,), 0.74, 13.50, 14.20, 0.73, 0.16)
            h.pilaster(s, *f, [(0.0, L, 14.20, 14.47)], H_, 0.05)
            if s < 2:
                h.pilaster(s, *f, [(0.0, L, 13.90, 14.20)], vor_=0.035)
                for p, q in ((0.0, 0.44), (L - 0.44, L)):
                    h.pilaster(s, *f, [(p, q, 12.35, 13.90)], vor_=0.07)
                    h.pilaster(s, *f, [(p + 0.09, q - 0.09, 12.46, 13.78)], "Werkstein", 0.085)
        ring = [g[4], *g[:4], g[4]]
        h.traufgesims(s, ring, 14.76, vor_=0.32, rinne=False, hoch=0.29, ende=0.05)
        h.traufgesims(s, ring, y + 0.10, vor_=0.30, hoch=0.24)
        h.zelt(s, g, y + 0.12, 0.8, "Schiefer", 0.20)
        # Giebel mit Rundfenster: gelbe Klinker, darin das abgetreppte rote Feld; obenauf ein Tempelchen
        yg = 15.45
        for f, L, x in ((OR, LOR, mo), (NR, LNR, mn)):
            kon = [(-1.76, 0.0), (-1.27, 0.72), (-0.80, 1.45)]
            h.giebel(s, *f, [(x + p, q) for p, q in kon] + [(x - p, q) for p, q in kon[::-1]], "KlinkerHonig", [(x, 0.74, 15.70, 16.44, "auge")], y=yg, first=(x, 1.35), tiefe=1.9, rahmen=F, abdeckung="Schiefergrat")
            if s < 2:
                w = [(1.36, 15.72), (1.14, 15.99), (0.92, 16.26), (0.70, 16.53), (0.48, 16.84)]
                o = [(x - w[0][0], w[0][1])]
                for (p, q), (p1, q1) in zip(w, w[1:]):
                    o += [(x - p1 - 0.002, q), (x - p1, q1)]
                h.feld(s, *f, ([(x - 1.36, yg + 0.02), (x + 1.36, yg + 0.02)], o + [(2 * x - p, q) for p, q in o[::-1]], [oeffnung(x, 0.74, 15.70, 16.44, "auge")]), K)
                h.pilaster(s, *f, [(x - 0.66, x - 0.48, 16.0, 16.14), (x + 0.48, x + 0.66, 16.0, 16.14), (x - 0.08, x + 0.08, 16.55, 16.74), (x - 0.08, x + 0.08, 15.47, 15.60)], vor_=0.06)
            Rg = rahmen(h, f)
            kiste(n, "Sandstein", Rg, x - 0.90, x + 0.90, 16.86, 16.98, -0.10, 0.44)
            kiste(n, "Sandstein", Rg, x - 1.00, x + 1.00, 16.98, 17.10, -0.20, 0.54)
            adikula(n, "Sandstein", Rg, x, 17.06, 1.62, 1.10, s)
        # Schieferpyramide, Kranz, offene Laterne und Zwiebel
        u = np.subtract(E[1], E[0]) / LE
        mitte = np.mean(E, axis=0) + np.array([u[1], -u[0]]) * 1.95
        w = math.degrees(math.atan2(-u[1], u[0]))
        h.helm(s, mitte, 15.50, [(1.62, 0.0), (1.30, 0.45), (1.00, 1.70), (0.64, 3.20)], 4, w)
        h.helm(s, mitte, 18.64, [(0.66, 0.0), (0.72, 0.08), (0.72, 0.20), (0.80, 0.28), (0.80, 0.40), (0.60, 0.48)], 4, w, "Eisengrau", False)
        h.laterne(s, mitte, 19.10, 0.52, 1.40, w, "Eisengrau")
        h.helm(s, mitte, 20.46, [(0.56, 0.0), (0.84, 0.06), (0.84, 0.15), (0.62, 0.28), (0.44, 0.62)], 4, w, "Eisengrau", False)
        h.helm(s, mitte, 21.05, [(0.42, 0.0), (0.78, 0.16), (0.99, 0.42), (1.03, 0.62), (0.94, 0.88), (0.68, 1.14), (0.44, 1.34), (0.29, 1.52), (0.17, 1.80), (0.07, 2.12), (0.03, 2.34)][::1 if s < 2 else 2], 10 if s < 2 else 6, w, "Eisengrau", False)
        h.helm(s, mitte, 23.32, [(0.03, 0.0), (0.12, 0.06), (0.15, 0.14), (0.11, 0.23), (0.02, 0.29)], 6, w, "Eisengrau", False, spitze=0.45)
        # Gauben: außen gekuppelt mit Dreiecksgiebel, dazwischen flach verdacht
        for f, reihe in ((O, ((2.35, 2, True), (6.50, 2, False), (9.55, 1, False), (12.55, 2, True))), (N, ((2.05, 2, True), (4.98, 1, False), (6.87, 1, False), (9.78, 2, True)))):
            for x, k, gi in reihe:
                h.gaube(s, *f, x, T + 0.24, 1.58 if k == 2 else 0.80, 1.24, t=0.10, stoff="Schiefer", giebel=gi, doppel=k == 2, rahmen=F, kopf=0.55 if gi else 0.62, gesims=True)
        fallrohre(h, s, O, (LO - 0.10,), T)
        fallrohre(h, s, N, (0.12,), T)
    return dict(traufe=T, dach="Schiefer", mansardstoff="Schiefer", giebelstoff="Schiefer", rueckwand="PutzHell", rueckreihen=(1.20, 4.56, 8.04), zutaten=[oben])
