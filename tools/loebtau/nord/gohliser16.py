"""Gohliser Straße 16, Eckhaus zur Hermsdorfer Straße mit Eckgeschoss und Ladenlokal"""
import math

import numpy as np

from burgk15 import platte, spiegelfeld
from fotos22 import bogenfeld
from gohliser import neue_ecken
from haus import UP, e, flaeche, kiste, rahmen, st
from nachbarn import fallrohre
from platz import bankkonsolen


def markise(h, s, f, x0, x1, tief, hinten, vorn, volant):
    """Terrassendach vor dem Lokal: dunkle Bahnen, ringsum ein heller Volant, dunkle Stützen und Geländer"""
    n, R, fuss = h.netze[s], rahmen(h, f), h.grund(*f)
    D = [R.p(x0, hinten, 0.0), R.p(x1, hinten, 0.0), R.p(x1, vorn, -tief), R.p(x0, vorn, -tief)]
    flaeche(n, "Ladengrau", D, st(0.5, 0.0), UP)
    flaeche(n, "PutzHell", [p - UP * 0.03 for p in D], st(0.5, 0.0, 0.8), -UP)
    kiste(n, "Putzweiss", R, x0, x1, vorn - volant, vorn + 0.02, -tief - 0.02, -tief)
    for x, vz in ((x0, -1), (x1, 1)):             # Seiten, der Neigung folgend
        P = [(0.0, hinten + 0.02), (-tief, vorn + 0.02), (-tief, vorn - volant), (0.0, hinten - volant)]
        for q in (-1, 1):
            flaeche(n, "Putzweiss", [R.p(x + vz * 0.01 + q * 0.004, y, t) for t, y in P], st(0.5, 0.0), R.u * q)
    if s == 2:
        return
    for x in np.linspace(x0 + 0.05, x1 - 0.05, 4):
        kiste(n, "Eisengrau", R, x - 0.035, x + 0.035, fuss - 0.3, vorn - 0.03, -tief + 0.02, -tief + 0.09)
    for y in (0.35, 0.65, 0.95):
        kiste(n, "Eisengrau", R, x0 + 0.05, x1 - 0.05, fuss + y, fuss + y + 0.035, -tief + 0.04, -tief + 0.07)


def ziegelgaube(h, s, f, x, y, b, hoch, t, doppel, tief=2.6, kopf=0.34):
    """Schleppgaube mit Ziegelbehang, weitem dunklem Traufbrett und flachem Dach"""
    h.gaube(s, *f, x, y, b, hoch, t=t, tief=tief, stoff="Biberschwanz", stein="Biberschwanz", giebel=False, doppel=doppel, kopf=kopf, teilung="hoch")
    if s < 2:
        w, o = b / 2 + 0.2, y + hoch + kopf
        kiste(h.netze[s], "Eisengrau", rahmen(h, f), x - w - 0.17, x + w + 0.17, o - 0.17, o + 0.02, t - 0.24, t + 0.9)


def gohliser16(h):
    """Gohliser Straße 16, Ecke Hermsdorfer Straße. Foto 17.6.2.40-040297 von 2022 (dort als Burgkstraße 15 geführt), entzerrt über Grundriss, Gelände und Mauerfuß (1,0 px): Traufe 11,40 m, Traufe des
    Eckgeschosses 14,85 m, am DOM1 geprüft. Aufschriften und Leuchtkästen weggelassen, Lage des Terrassendachs nach dem Orthophoto 2021. ANNAHME: Erdgeschoss der Westfront hinter dem Terrassendach, Ost- und Südseite"""
    T, K, W, P = 11.40, "Klinkerrot", "Sandstein", "PutzHell"
    n0, n1, a, li = (-2376.44, 463.10), (-2384.93, 465.26), (-2384.98, 465.08), (-2389.09, 466.03)
    re, b, w0, w1 = (-2390.73, 468.68), (-2389.38, 472.20), (-2389.13, 472.12), (-2386.57, 480.45)
    neue_ecken(h, [((-2384.80, 465.31), n1)])
    neue_ecken(h, [((-2376.44, 463.12), n0)])
    N1, N2, E, W2, W1 = [n0, n1], [a, li], [li, re], [re, b], [w0, w1]
    L1, LN, LE, LW, L2 = (math.dist(*f) for f in (N1, N2, E, W2, W1))
    A = dict(sockel=0.78, stein=W, sockelstoff=K, rahmen="Fensterweiss", tuer="Fensterweiss", b=0.94, teilung="T", oben=T, reihen=[
        dict(y=0.78, stoff=K, br=0.53, fh=1.79, gw=0.10), dict(y=4.20, stoff=K, br=0.76, fh=1.68, gw=0.16), dict(y=7.50, stoff=K, br=0.92, fh=1.64, gw=0.16)])
    laden = lambda b_: {0: dict(art="laden", b=b_, ab=0.86, bis=3.14)}                                          # noqa: E731
    leer = {0: dict(art="-")}
    nur = lambda x, j: e(x, je={**j, 1: dict(art="-"), 2: dict(art="-")})                                       # noqa: E731
    xn, xw, mn, mw, me = (1.30, 2.90, 4.50, 6.12, 7.72), (1.70, 3.16, 4.62, 6.07, 7.42), 2.06, 1.77, 1.54
    balk = dict(art="balkon", bb=2.78, bt=0.90, gitter="Gittergrau", b=1.08)
    h.front(*N1, {**A, "achsen": [e(x, je=leer) for x in xn] + [nur(2.20, laden(1.95)), nur(5.33, laden(2.30)), nur(7.84, {0: dict(b=0.64, teilung="hoch")})]})
    h.front(*N2, {**A, "steilbis": False, "achsen": [e(mn, je=laden(1.90))]})
    h.front(*E, {**A, "steilbis": False, "achsen": [e(me, je={0: dict(art="tuer", b=1.08, ab=0.61, bis=2.92, tuerglas=True), 1: balk, 2: balk})]})
    h.front(*W2, {**A, "steilbis": False, "achsen": [e(mw, je=laden(1.60))]})
    h.front(*W1, {**A, "achsen": [e(x, je=leer) for x in xw] + [nur(1.6, laden(1.5)), nur(4.3, laden(1.5)), nur(6.7, {0: dict(art="tuer", b=1.0, ab=0.45, bis=3.0)})]})
    alle = ((N1, L1), (N2, LN), (E, LE), (W2, LW), (W1, L2))
    weg = {0: [(1.20, 3.20), (4.16, 6.50), (7.42, 8.26)], 1: [(mn - 0.98, mn + 0.98)], 2: [(me - 0.62, me + 0.62)], 3: [(mw - 0.83, mw + 0.83)], 4: [(0.83, 2.37), (3.53, 5.07), (6.1, 7.3)]}

    def oben(h, s):
        n = h.netze[s]
        zug = [N1[0], n1, a, li, re, b, w0, W1[1]]
        h.traufgesims(s, zug, 4.20, W, vor_=0.24, rinne=False, hoch=0.34, ende=0.04)
        h.traufgesims(s, zug, 10.67, W, vor_=0.11, rinne=False, hoch=0.17, ende=0.02)
        for z in (N1, W1):
            h.traufgesims(s, z, T, W, vor_=0.40, hoch=0.24)
        h.traufgesims(s, [a, li, re, b], T + 0.06, W, vor_=0.30, rinne=False, hoch=0.26, ende=0.10)
        for i, (f, L) in enumerate(alle):
            h.pilaster(s, *f, [(0.0, L, 10.67, T - 0.18), (0.0, L, 3.18, 3.88)], P, 0.014)                       # glatte Friese
            h.pilaster(s, *f, [(0.0, L, 0.0, 0.33)], "Sockelstein", 0.05)
            t = [x for x in weg[i] if i in (2, 4) and x[0] > (0.0 if i == 2 else 6.0)]                          # Türen unterbrechen das Sockelgesims
            x = 0.0
            for p, q in [*t, (L, L)]:
                h.pilaster(s, *f, [(x, p, 0.64, 0.78)], W, 0.07)
                x = q
            x = 0.0
            for p, q in [*weg[i], (L, L)]:                                                                      # raue Quaderbänder im Erdgeschoss
                if p - x > 0.05:
                    h.pilaster(s, *f, [(x, p, y, y + 0.21) for y in (1.17, 2.02, 2.97)], W, 0.05)
                x = q
            if i == 2:
                for y0, y1 in ((4.69, 4.82), (6.64, 6.80)):
                    h.pilaster(s, *f, [(0.0, me - 0.70, y0, y1), (me + 0.70, L, y0, y1)], W, 0.03)
            else:                                 # Sohlbank- und Sturzband des ersten Obergeschosses laufen zwischen den Rahmen durch
                xs, x = {0: xn, 1: (mn,), 3: (mw,), 4: xw}[i], 0.0
                for m in (*xs, None):
                    q = L if m is None else m - 0.63
                    if q - x > 0.03:
                        h.pilaster(s, *f, [(x, q, 4.69, 4.82), (x, q, 6.64, 6.80)], W, 0.03)
                    x = 0.0 if m is None else m + 0.63
        fenster = ((N1, xn), (N2, (mn,)), (W2, (mw,)), (W1, xw))
        for f, xs in fenster:
            for x in xs:
                bogenfeld(h, s, f, x, 0.92, 6.81, 0.13, K, K, 0.10)
                spiegelfeld(h, s, f, x - 0.62, x + 0.62, 4.21, 4.78, 0.10, 0.035)
            if s < 2:
                h.pilaster(s, *f, [(x - 0.70, x + 0.70, 4.80, 4.95) for x in xs], W, 0.13)
                for x in xs:                      # kleine Hörner über den Rahmen
                    h.pilaster(s, *f, [(x + vz * 0.58 - 0.055, x + vz * 0.58 + 0.055, 6.80, 6.96) for vz in (-1, 1)] + [(x + vz * 0.60 - 0.03, x + vz * 0.60 + 0.03, 6.96, 7.08) for vz in (-1, 1)], W, 0.05)
            bankkonsolen(h, s, f, xs, 8.27, 1.40)
        if s < 2:
            h.pilaster(s, *E, [(me - 0.12, me + 0.12, 7.03, 7.32)], W, 0.08)
            h.pilaster(s, *E, [(me + vz * 0.64 - 0.06, me + vz * 0.64 + 0.06, 6.78, 7.02) for vz in (-1, 1)], W, 0.05)
            # Raue Einzelquader an den Hausecken
            reihen = [5.34, 5.94, 6.61, 7.23, 7.84, 8.45, 9.06, 9.67 + 0.05]
            for f, L, seiten in ((N1, L1, (0,)), (N2, LN, (0,)), (E, LE, (0, 1)), (W2, LW, (1,)), (W1, L2, (1,))):
                h.pilaster(s, *f, [(0.0, 0.52, y, y + 0.21) if q == 0 else (L - 0.52, L, y, y + 0.21) for q in seiten for y in reihen], W, 0.05)
            for f, L, seiten in ((N2, LN, (0,)), (E, LE, (0, 1)), (W2, LW, (1,))):
                h.pilaster(s, *f, [(0.0, 0.50, y, y + 0.18) if q == 0 else (L - 0.50, L, y, y + 0.18) for q in seiten for y in (12.12, 12.67, 13.21)], W, 0.04)
        # Verkleidung hinter den Balkongittern: oben helle Bretter, unten dunkles Gewebe (Stand 2022)
        R = rahmen(h, E)
        for y, stoff in ((4.22, "Eisengrau"), (7.52, "Putzcreme")):
            u, o, k = y + 0.05, y + 0.84, 1.29
            for q in (-1, 1):                     # beide Seiten: von der Straße, von den Fenstern und von oben zu sehen
                flaeche(n, stoff, [R.p(me - k, u, -0.80 - 0.004 * q), R.p(me + k, u, -0.80 - 0.004 * q), R.p(me + k, o, -0.80 - 0.004 * q), R.p(me - k, o, -0.80 - 0.004 * q)], st(0.45, 0.0), R.a * q)
                for vz in (-1, 1):
                    x = me + vz * k + 0.004 * q
                    flaeche(n, stoff, [R.p(x, u, -0.80), R.p(x, u, -0.02), R.p(x, o, -0.02), R.p(x, o, -0.80)], st(0.45, 0.0), R.u * q)
        # Eckgeschoss mit eigenem Gesims, glattem Wandstreifen und Zeltdach
        g = h.turm(s, N2, E, W2, LN, LW, 3.42, K, first=0.0, fenster=[(0.84, 0.36, 1.78, "gerade", "hoch")] * 3)
        for f, L in ((N2, LN), (E, LE), (W2, LW)):
            h.pilaster(s, *f, [(0.0, L, 14.06, 14.80)], P, 0.014)
        h.traufgesims(s, [a, li, re, b], 14.12, W, vor_=0.30, rinne=False, hoch=0.24, ende=0.10)
        ring = [g[4], *g[:4], g[4]]
        h.traufgesims(s, ring[1:5], 14.84, "Eisengrau", vor_=0.40, hoch=0.12, ende=0.06)
        h.zelt(s, g, 14.86, 4.65, "Biberschwanz", 0.36, spitze=(-2386.2, 469.6))
        for f, m in ((N2, 1.42), (E, 1.52), (W2, 2.43)):
            ziegelgaube(h, s, f, m, 15.45, 0.66, 1.14, 0.55, False, 2.0, 0.36)
        # Gauben der Flügel
        for f, reihe in ((N1, ((2.06, 1.42), (5.38, 1.42), (7.95, 0.66))), (W1, ((1.70, 0.66), (3.68, 1.42), (6.60, 1.42)))):
            for x, b_ in reihe:
                ziegelgaube(h, s, f, x, 12.0, b_, 1.10, 0.25, b_ > 1)
        # Stufen und Handläufe vor der Ladentür
        fuss = h.grund(*E)
        for i, (q, t_) in enumerate(((0.80, 0.42), (1.08, 0.75), (1.32, 1.05), (1.58, 1.36))):
            c = t_ * 0.45
            platte(n, "Sockelstein", R, [(me - q, 0.0), (me - q, t_ - c), (me - q + c, t_), (me + q - c, t_), (me + q, t_ - c), (me + q, 0.0)], fuss - 0.4, 0.61 - i * (0.61 - fuss) / 4)
        if s == 0:
            for vz in (-1, 1):
                n.rohr("Putzweiss", [R.p(me + vz * 0.68, 1.46, -0.10), R.p(me + vz * 1.45, 1.00, -0.10)], 0.018, 5)
        markise(h, s, W2, 0.02, 6.10, 3.70, 3.10, 2.62, 0.46)
        fallrohre(h, s, N1, (L1 - 0.08,), T)
        fallrohre(h, s, W1, (0.08,), T)
    return dict(traufe=T, dach="Biberschwanz", mansardstoff="Biberschwanz", steigung=2.2, rueckwand=K, giebelstoff=K, rueckreihen=(0.78, 4.20, 7.50), zutaten=[oben])


GOHLISER16 = {"I1tz": (["I1tz"], "408_5654", gohliser16)}
