"""Burgkstraße 32 und 34, Doppelmietshaus zwischen zwei Durchfahrten. Aufruf über haeuser.py.

Foto (Wikimedia Commons, nur angesehen): Burgkstr32-34-DD.jpg (2013) von Südwesten. Kamera an Grundriss (LoD2) und Dachkante (DOM1) angepasst, Fehler 4,3 Bildpunkte; Dach nach Orthophoto 2018 und 2025.
"""
import math

import numpy as np

from dach import walmdach
from fotos22 import kellerfenster, versetzt
from haus import UP, e, flaeche, kiste, prisma, rahmen, st
from kessel import innen, schornstein
from nachbarn import fallrohre
from platz import dachfenster, giebelchen, konsole


def wangenbalkon(h, s, f, m, y, b, t=0.95, kragsteine=3, hoch=0.80, g="Gusseisen"):
    """Sandsteinplatte auf Voluten, seitlich geschlossene Steinwangen mit Deckplatte, vorn ein Eisengitter mit gewellten Stäben und Lilie in der Mitte (vereinfacht)"""
    n, R = h.netze[s], rahmen(h, f)
    x0, x1 = m - b / 2, m + b / 2
    kiste(n, "Sandstein", R, x0, x1, y - 0.12, y, -t, 0.0)
    if s < 2:
        kiste(n, "Sandstein", R, x0 + 0.07, x1 - 0.07, y - 0.22, y - 0.12, -t + 0.08, 0.0)
        for i in range(kragsteine):
            konsole(n, R, x0 + 0.42 + (b - 0.84) * i / (kragsteine - 1), y - 0.22, t - 0.16, s, b=0.26, hoch=hoch)
    for a in (x0 + 0.05, x1 - 0.27):
        kiste(n, "Sandstein", R, a, a + 0.22, y, y + 0.90, -t + 0.05, 0.0)
        kiste(n, "Sandstein", R, a - 0.05, a + 0.27, y + 0.90, y + 1.00, -t, 0.0)
    a, c, z = x0 + 0.27, x1 - 0.27, -t + 0.14
    if s == 2:
        flaeche(n, "Gitterfern", [R.p(a, y, z), R.p(c, y, z), R.p(c, y + 0.92, z), R.p(a, y + 0.92, z)], st(0.5, 0.0), R.a)
        return
    for v, r in ((0.08, 0.018), (0.80, 0.014), (0.92, 0.024)):
        n.rohr(g, [R.p(a, y + v, z), R.p(c, y + v, z)], r, 4, enden=False)
    k = round((c - a) / (0.135 if s == 0 else 0.27))
    for i in range(1, k):
        x = a + (c - a) * i / k
        if abs(x - m) > 0.40:
            n.rohr(g, [R.p(x + 0.022 * math.sin(math.pi * 2 * j / 4 + 0.6), y + 0.08 + 0.18 * j, z) for j in range(5 if s == 0 else 2)], 0.011, 3, enden=False)
            if s == 0:
                n.rohr(g, [R.p(x, y + 0.80, z), R.p(x, y + 0.92, z)], 0.026, 3, enden=False)
    if s == 0:
        for vz in (-1, 1):
            for lauf in (((0.0, 0.08), (0.03, 0.36), (0.16, 0.56), (0.30, 0.60), (0.36, 0.50), (0.29, 0.42), (0.21, 0.47)), ((0.02, 0.10), (0.16, 0.20), (0.32, 0.18), (0.37, 0.28), (0.28, 0.34), (0.22, 0.28)), ((0.0, 0.38), (0.07, 0.56), (0.0, 0.78))):
                n.rohr(g, [R.p(m + vz * x, y + v, z) for x, v in lauf], 0.015, 4, enden=False)


def bogengiebel(h, s, f, m, y, halb, hoch):
    """Flacher Bogengiebel über einem Fensterpaar: Gesims, gebogenes Kranzgesims, im Feld angedeutete Ranken"""
    n, R, k = h.netze[s], rahmen(h, f), (14, 6, 3)[s]
    W = np.linspace(0.0, math.pi, k + 1)
    r = lambda a, w, z: R.p(m + (halb - w) * math.cos(a), y + 0.10 + (hoch - w) * math.sin(a), z)                   # noqa: E731
    flaeche(n, "Sandstein", [r(a, 0.10, -0.08) for a in W], st(0.42, 0.0, 0.9), R.a)
    if s == 2:
        return
    kiste(n, "Sandstein", R, m - halb, m + halb, y, y + 0.10, -0.24, 0.0)
    for a, c in zip(W, W[1:]):
        flaeche(n, "Sandstein", [r(a, 0.0, -0.24), r(c, 0.0, -0.24), r(c, 0.13, -0.24), r(a, 0.13, -0.24)], st(0.52, 0.0), R.a)
        flaeche(n, "Blechgrau", [r(a, 0.0, -0.24), r(c, 0.0, -0.24), r(c, 0.0, 0.0), r(a, 0.0, 0.0)], st(0.55, 0.0), UP + R.u * math.cos((a + c) / 2))
        flaeche(n, "Sandstein", [r(a, 0.13, -0.24), r(c, 0.13, -0.24), r(c, 0.13, -0.08), r(a, 0.13, -0.08)], st(0.36, 0.0, 0.8), -UP)
    for vz in (-1, 1):
        for lauf in (((0.02, 0.10), (0.22, 0.34), (0.52, 0.42), (0.74, 0.30), (0.62, 0.17), (0.46, 0.24)), ((0.20, 0.12), (0.52, 0.10), (0.86, 0.12), (1.12, 0.22), (1.00, 0.30))):
            n.rohr("Werkstein", [R.p(m + vz * x, y + 0.10 + v, -0.09) for x, v in lauf], 0.030, 4 if s == 0 else 3, enden=False)


def zacken(h, s, f, xs, y0, y1):
    """Drei kleine Steinkeile über der geraden Verdachung, der mittlere nach oben breiter"""
    if s < 2:
        n, R = h.netze[s], rahmen(h, f)
        for x in xs:
            prisma(n, "Sandstein", R, [(x - 0.09, y0), (x + 0.09, y0), (x + 0.17, y1), (x - 0.17, y1)], -0.09, 0.0)
            for vz in (-1, 1):
                a, c = sorted((x + vz * 0.60, x + vz * 0.42))
                prisma(n, "Sandstein", R, [(a, y0), (c, y0), (x + vz * 0.50 + 0.03, y1 - 0.04), (x + vz * 0.50 - 0.03, y1 - 0.04)], -0.09, 0.0)


def glasgaube(h, s, f, x, T, steig, t0, halb, stoff="Blechgrau"):
    """Verglaste Satteldachgaube mit dreieckiger Glasfront über einer Balkonachse; t0: Tiefe der Front hinter der Wand"""
    n, R, y0 = h.netze[s], rahmen(h, f), T + steig * t0
    t1 = t0 + halb
    a, c, o, i_ = R.p(x - halb, y0 + 0.04, t0), R.p(x + halb, y0 + 0.04, t0), R.p(x, y0 + steig * halb + 0.04, t0), R.p(x, y0 + steig * halb + 0.04, t1)
    flaeche(n, "GlasHaus", [a, c, o], st(0.5, 0.0), R.a)
    flaeche(n, "GlasHaus", [a, o, i_], st(0.5, 0.0), UP - R.u)
    flaeche(n, "GlasHaus", [c, i_, o], st(0.5, 0.0), UP + R.u)
    if s < 2:
        for p, q in ((a, c), (a, o), (c, o), (o, i_), (a, i_), (c, i_), (R.p(x, y0, t0), o)):
            n.rohr(stoff, [p, q], 0.045, 4, enden=False)


def burgk32(h):
    """Burgkstraße 32 und 34 (1906): rote Klinker über glattem Sandsteinerdgeschoss, je Haus ein flacher Balkonrisalit an der Außenseite. Die Hälften sind bis auf Zentimeter gespiegelt.
    ANNAHME: Nordseite wie Südseite, Hofseite, zweites Balkonfenster im Norden (im Foto hinter einem Baum)"""
    T, F, K, ST = 11.75, "Fensterrot", "KlinkerZiegel", 0.95
    W = [(-2335.91, 164.24), (-2329.81, 190.54)]
    L, N_, S_ = math.dist(*W), 4.50, 21.70        # Risalite bis N_ und ab S_
    W1, WM, W2 = versetzt(W, 0.0, N_), versetzt(W, N_, S_, -0.10), versetzt(W, S_, L)
    A = dict(sockel=0.50, sockelstoff="Quaderstein", stein="Sandstein", rahmen=F, tuer="Holzdunkel", b=0.94, oben=T, baender=[(0.50, 0.10, 0.05), (1.30, 0.14, 0.03), (3.98, 0.12, 0.05), (4.10, 0.18, 0.15), (4.84, 0.18, 0.05), (8.44, 0.18, 0.05)], reihen=[
        dict(y=0.50, stoff="Quaderstein", br=0.95, fh=1.86, gewaende=None), dict(y=4.28, stoff=K, br=0.75, fh=1.88, gw=0.16), dict(y=7.75, stoff=K, br=0.90, fh=1.85, gw=0.16)])
    xm = [x - N_ for x in (5.45, 7.77, 10.17, 11.84, 14.26, 15.96, 18.40, 20.87)]
    tuer = {1: dict(br=0.05, fh=2.58), 2: dict(br=0.05, fh=2.70)}
    b1, b2 = (1.45, 3.10), (23.45 - S_, 25.25 - S_)
    S = [[W[1], (-2324.74, 189.36)], [(-2324.51, 190.35), (-2320.68, 189.48)], [(-2320.84, 188.81), (-2317.28, 188.00)]]
    N = [[(-2323.51, 162.04), (-2327.03, 162.85)], [(-2327.34, 161.50), (-2331.11, 162.35)], [(-2330.94, 163.09), W[0]]]
    seiten = [(S[0], 3.44), (S[1], 2.04), (S[2], 1.70), (N[2], math.dist(*N[2]) - 3.44), (N[1], math.dist(*N[1]) - 2.04), (N[0], math.dist(*N[0]) - 1.70)]
    # Fronten von links nach rechts, sonst fehlen die Wangen der Risalite
    for f, xs in [(f, [e(x)]) for f, x in seiten[:2:-1]] + [(W1, [e(x, je=tuer) for x in b1]), (WM, [e(x) for x in xm]), (W2, [e(x, je=tuer) for x in b2])] + [(f, [e(x)]) for f, x in seiten[:3]]:
        h.front(*f, {**A, "achsen": xs})
    # Walmdach mit flachem Deckel (DOM1: 14,0 bis 14,1 m), Querwalme über den Risaliten der Schmalseiten und den Treppenhäusern
    q = ST
    walmdach(h, W, T, [(0.66, 27.0, 0.0, 12.57, (q, q, q, q)), (0.0, 20.0, 0.0, 7.0, (0.747, None, q, None)), (12.0, 27.34, 7.17, 12.80, (None, 0.833, None, q)), (7.24, 20.54, 6.0, 13.09, (None, None, None, q)),
                       (-0.75, 12.0, 5.10, 8.97, (q, None, 1.19, 1.19)), (15.0, 28.01, 5.21, 9.13, (None, q, 1.175, 1.175)), (5.37, 9.11, 6.0, 14.62, (1.23, 1.23, None, q)), (18.65, 22.43, 6.0, 14.64, (1.22, 1.22, None, q))], 14.05)

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [N[0][0], N[0][1], N[1][0], N[1][1], N[2][0], W1[0], W1[1], WM[0], WM[1], W2[0], W2[1], S[0][1], S[1][0], S[1][1], S[2][0], S[2][1]], T, hoch=0.55)
        for x in (xm[0], xm[1], xm[6], xm[7]):
            giebelchen(h, s, WM, x, 7.18, 0.88, 0.74)
        for i in (2, 4):
            bogengiebel(h, s, WM, (xm[i] + xm[i + 1]) / 2, 7.18, 1.64, 0.80)
        for f, x in (seiten[1], seiten[4]):
            giebelchen(h, s, f, x, 7.18, 0.88, 0.74)
        gerade2 = [(WM, xm), (W1, b1), (W2, b2), (seiten[1][0], (seiten[1][1],)), (seiten[4][0], (seiten[4][1],))]
        gerade1 = [(f, (x,)) for f, x in (seiten[0], seiten[2], seiten[3], seiten[5])]
        for f, xs in gerade2:
            zacken(h, s, f, xs, 10.92, 11.28)
        if s < 2:
            for f, xs in gerade2 + gerade1:
                y = 10.76 if (f, xs) in gerade2 else 7.18
                h.pilaster(s, *f, [(x - 0.63, x + 0.63, y - 0.11, y + 0.08) for x in xs], vor_=0.07)
                h.pilaster(s, *f, [(x - 0.74, x + 0.74, y + 0.08, y + 0.18) for x in xs], vor_=0.20)
            for f, xs in ((WM, xm), (seiten[1][0], (seiten[1][1],)), (seiten[4][0], (seiten[4][1],))):
                h.pilaster(s, *f, [(x - 0.63, x + 0.63, 7.05, 7.20) for x in xs], vor_=0.07)
            for f, xs in [(WM, xm)] + [(f, (x,)) for f, x in seiten]:                # Ohren am Fuß der Gewände
                h.pilaster(s, *f, [(x + vz * 0.665 - 0.035, x + vz * 0.665 + 0.035, y, y + 0.42) for x in xs for y in (5.02, 8.62) for vz in (-1, 1)], vor_=0.05)
            for f, xs in ((WM, xm), (W1, b1), (W2, b2)):                             # Spiegel zwischen den Fenstern des Erdgeschosses
                l = math.dist(*f)
                k = [0.12] + [w for x in xs for w in (x - 0.62, x + 0.62)] + [l - 0.12]
                h.pilaster(s, *f, [(a, c, y0, y1) for a, c in zip(k[::2], k[1::2]) if c - a > 0.35 for y0, y1 in ((1.50, 2.16), (2.24, 2.62), (2.70, 3.30))], "Quaderstein", 0.03)
        for f, m, b in ((W1, 2.25, 3.90), (W2, 24.30 - S_, 4.10)):
            wangenbalkon(h, s, f, m, 4.28, b, hoch=0.86)
            wangenbalkon(h, s, f, m, 7.78, b, hoch=0.72)
        glasgaube(h, s, W, 2.60, T, ST, 0.95, 1.30)
        glasgaube(h, s, W, 24.60, T, ST, 0.95, 1.30)
        dachfenster(h, s, W, T, ST, [(x + N_, 0.75) for x in xm], 0.62, 0.80)
        O = [innen(W, L, 12.80), innen(W, 0.0, 12.57)]
        dachfenster(h, s, O, T, ST, ((2.6, 0.6), (10.6, 0.7), (13.2, 0.7), (16.0, 0.7), (24.0, 0.6)), 0.75, 0.95)
        dachfenster(h, s, S[1], T, ST, ((1.97, 0.35),), 0.55, 0.75)
        for x, t in ((4.3, 4.5), (9.6, 5.9)):
            schornstein(h, s, W, x, t, 14.0, 14.8, 0.95, 0.50)
        if s < 2:
            for a in (6.6, 21.07):                # Lichtkuppeln über den Treppenhäusern
                kiste(n, "Putzweiss", rahmen(h, W), a - 0.6, a + 0.6, 14.05, 14.35, 8.8, 10.2)
                R = rahmen(h, W)
                flaeche(n, "GlasHaus", [R.p(a + u, 14.36, t) for u, t in ((-0.5, 8.9), (0.5, 8.9), (0.5, 10.1), (-0.5, 10.1))], st(0.5, 0.0), UP)
            for f in (WM, W1, W2, S[0]):          # Schneefanggitter
                R, l = rahmen(h, f), math.dist(*f)
                for dy in (0.10, 0.24):
                    n.rohr("Rinne", [R.p(0.1, T + 0.12 * ST + dy, 0.12), R.p(l - 0.1, T + 0.12 * ST + dy, 0.12)], 0.012, 3, enden=False)
        kellerfenster(h, s, WM, (xm[1], xm[3], xm[4], xm[6], xm[7]), -0.22, 0.66, 0.32)
        kellerfenster(h, s, W1, (b1[0],), -0.22, 0.66, 0.32)
        kellerfenster(h, s, W2, b2, -0.22, 0.66, 0.32)
        fallrohre(h, s, WM, (0.10, S_ - N_ - 0.10), T)
    return dict(traufe=T, flachstoff="Blech", dach="Schiefer", mansarde=False, rueckwand="PutzHell", rueckreihen=(0.6, 4.2, 7.8), zutaten=[oben])


DOPPELHAUS = {"G5Z3": (["G5Z3", "Ce7m"], "408_5656", burgk32)}
