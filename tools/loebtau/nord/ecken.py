"""Eckhäuser der Kesselsdorfer Straße mit Turm oder Haube, nach Fotos (Wikimedia Commons, nur angesehen). Aufruf über haeuser.py.

Maße: Fronten aus dem Foto entzerrt (vier Punkte je Front aus Kataster und DOM1), Achsen und Höhen daraus abgelesen. Schriften und Ladennamen bleiben weg.
"""
import math

import numpy as np

from fotos22 import bogenfeld, freitreppe, kellerfenster, versetzt
from haus import UP, Rahmen, d, e, eck, flaeche, kiste, leibung, prisma, rahmen, scheibe, st, umlauf, verteile, wand
from kessel import OHNE_EG, innen, laden, schornstein
from nachbarn import fallrohre


def winkel(f):
    """Drehung eines Turms, dessen Seite in der Front f liegt"""
    return math.degrees(math.atan2(-(f[1][1] - f[0][1]), f[1][0] - f[0][0]))


def keilsturz(h, s, f, xs, b, y, hoch=0.42, stein="Sandstein"):
    """Trapezförmiger Sturz mit Schlussstein über einem Fenster, y: Unterkante"""
    if s < 2:
        for x in xs:
            a, c = b / 2 + 0.12, b / 2 + 0.30
            prisma(h.netze[s], stein, rahmen(h, f), [(x - a, y), (x + a, y), (x + c, y + hoch * 0.55), (x + 0.20, y + hoch * 0.72), (x + 0.17, y + hoch), (x - 0.17, y + hoch), (x - 0.20, y + hoch * 0.72), (x - c, y + hoch * 0.55)], -0.09, 0.0)


def wange(h, s, f, x, vz, T, Z, K, tief=1.5):
    """Seitenwand eines aufgesetzten Geschosses quer zur Front, vz: Blickrichtung längs der Front"""
    R = rahmen(h, f)
    flaeche(h.netze[s], K, [R.p(x, T - 0.4, 0.0), R.p(x, Z, 0.0), R.p(x, Z, tief), R.p(x, T - 0.4, tief)], st(0.42), R.u * vz)


def platte(h, s, punkte, y, stoff="Dachbahn"):
    """Waagerechtes Dachstück über einem Linienzug von Spielkoordinaten"""
    P = [h.lokal(p) for p in punkte]
    flaeche(h.netze[s], stoff, [(p[0], y, p[1]) for p in P], st(0.42), UP)


def eckbau(h, s, links, eck, rechts, T, Z, K, stein="Sandstein", tief=1.6, zug=None):
    """Aufgesetztes Geschoss über Eckrisalit, Schräge und Eckrisalit: Gesimse, Wangen, Dachplatte. zug: Linienzug, wenn die Schräge vorspringt"""
    zug = zug or [links[0], links[1], eck[1], rechts[1]]
    h.traufgesims(s, zug, T, rinne=False, vor_=0.36, stein=stein)
    h.traufgesims(s, zug, Z, vor_=0.45, stein=stein)
    wange(h, s, links, 0.0, -1, T, Z, K, tief)
    wange(h, s, rechts, math.dist(*rechts), 1, T, Z, K, tief)
    platte(h, s, zug + [innen(rechts, math.dist(*rechts), tief), innen(links, 0.0, tief)], Z + 0.10)


def randbau(h, s, f, T, Z, K, links=False, rechts=False, stein="Sandstein", tief=1.6):
    """Aufgesetztes Geschoss am Ende einer Front"""
    L = math.dist(*f)
    h.traufgesims(s, f, T, rinne=False, vor_=0.36, stein=stein)
    h.traufgesims(s, f, Z, vor_=0.45, stein=stein)
    for an, x, vz in ((links, 0.0, -1), (rechts, L, 1)):
        if an:
            wange(h, s, f, x, vz, T, Z, K, tief)
    platte(h, s, [f[0], f[1], innen(f, L, tief), innen(f, 0.0, tief)], Z + 0.10)


def kesselsdorfer50(h):
    """Kesselsdorfer Straße 50 (1893), Eckhaus mit Kuppel. Fotos Kesselsdorfer Straße 50 DD.jpg (Commons, 2010: Straßenfront und Schräge) und Dresden, Kesselsdorfer Straße 50 (Juni 2022: Schräge und Ostfront). Schriften weggelassen.
    Kuppel und Dach nach DOM1. ANNAHME: West- und Hofseite"""
    T, Z, K = 12.6, 15.0, "KlinkerHonig"
    S, C, O = [(-2566.43, 765.73), (-2550.42, 762.79)], [(-2549.73, 763.23), (-2548.07, 760.63)], [(-2548.74, 760.50), (-2552.43, 745.02)]
    LO = math.dist(*O)
    S1, S2, S3 = versetzt(S, 0.0, 4.9), versetzt(S, 4.9, 12.25, -0.2), versetzt(S, 12.25, 16.28)
    O1, O2 = versetzt(O, 0.0, 3.8), versetzt(O, 3.8, LO, -0.2)
    band = [(1.75, 0.18, 0.02), (2.95, 0.18, 0.02), (4.58, 0.34, 0.20), (5.42, 0.16, 0.05), (6.45, 0.22, 0.02), (10.02, 0.30, 0.02), (11.70, 0.14, 0.05)]
    A = dict(sockel=0.95, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fensterdunkel", tuer="Holzdunkel", b=0.95, oben=T, baender=band, teilung="T", reihen=[
        dict(y=0.95, stoff=K, br=1.05, fh=1.90, form="segment", gw=0.12), dict(y=4.92, stoff=K, br=0.70, fh=1.83, gw=0.12), dict(y=8.55, stoff=K, br=0.75, fh=1.67, form="segment", gw=0.12)])
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.28, fh=1.38, b=0.70, form="rund", gw=0.13)]}
    kopf = {3: dict(b=0.70)}
    xm, xo = (1.55, 3.85, 6.15), tuple(x - 3.8 for x in (4.70, 7.05, 9.40, 11.75, 14.10))
    h.front(*S1, {**B, "steilbis": (-99.0, 4.9), "achsen": [e(2.45, je=kopf)], "lisenen": [(0.0, 0.36, 0.95, T - 0.6), (4.30, 4.90, 0.95, T - 0.6), (0.0, 0.30, T, Z - 0.6), (4.42, 4.90, T, Z - 0.6)]})
    h.front(*S2, {**A, "steilbis": (0.0, 7.35), "achsen": [e(xm[0]), e(xm[1]), e(xm[2], je=OHNE_EG), laden(xm[2] - 0.02, 1.22, 3.80, 1.05)]})
    h.front(*S3, {**B, "steilbis": (0.0, 99.0), "achsen": [e(2.12, je={**OHNE_EG, **kopf}), laden(2.32, 2.65, 3.80, 0.70)], "lisenen": [(0.12, 0.55, 0.95, T - 0.6), (3.62, 4.03, 0.95, T - 0.6), (3.70, 4.03, T, Z - 0.6)]})
    LC = math.dist(*C)
    m = LC / 2
    h.front(*C, {**B, "baender": [(4.58, 0.34, 0.20), (11.70, 0.14, 0.05)], "achsen": [e(m, je={0: dict(art="tuer", b=1.30, ab=0.32, bis=3.75, form="rund"), 1: dict(art="loggia", bb=1.90, b=0.72, bis=3.05, bogen="gerade", platte=2.75, bt=1.0, brust="baluster"),
                                                           2: dict(art="loggia", bb=1.90, b=0.72, bis=3.02, bogen="gerade", platte=2.65, bt=0.95, gitter="Eisengrau"), 3: dict(b=0.80)})],
                 "lisenen": [(a, a + 0.36, y0, y1) for a in (0.04, LC - 0.40) for y0, y1 in ((4.95, 8.05), (8.60, T - 0.62), (T + 0.10, Z - 0.62))]})
    for f in ([S[1], C[0]], [C[1], O[0]]):        # schmale Rücksprünge: die Schräge springt als Eckrisalit vor
        h.front(*f, {**B, "steilbis": False, "achsen": []})
    h.front(*O1, {**B, "steilbis": (-99.0, 3.8), "achsen": [e(1.75, je={**OHNE_EG, **kopf}), laden(1.65, 1.95, 3.80, 0.70)], "lisenen": [(0.0, 0.36, 0.95, T - 0.6), (3.30, 3.80, 0.95, T - 0.6), (3.36, 3.80, T, Z - 0.6)]})
    h.front(*O2, {**A, "steilbis": (0.0, 99.0), "achsen": [e(x) for x in xo]})

    def oben(h, s):
        for z in (S2, O2):
            h.traufgesims(s, z, T)
        randbau(h, s, S1, T, Z, K, links=True, rechts=True)
        eckbau(h, s, S3, C, O1, T, Z, K, zug=[S3[0], S[1], C[0], C[1], O[0], O1[1]])
        for f, xs, eg in ((S1, (2.45,), (2.45,)), (S2, xm, xm[:2]), (S3, (2.12,), ()), (O1, (1.75,), ()), (O2, xo, xo)):
            keilsturz(h, s, f, eg, 0.95, 3.95)
            keilsturz(h, s, f, xs, 0.95, 7.53)
            keilsturz(h, s, f, xs, 0.95, 11.05, 0.36)
            if s == 0:                            # schmiedeeiserne Zierstücke zwischen den Obergeschossen
                L = math.dist(*f)
                ank = sorted({round(a, 2) for x in xs for a in (x - 1.15, x + 1.15) if 0.3 < a < L - 0.1})
                h.pilaster(s, *f, [w for a in ank for w in ((a - 0.03, a + 0.03, 8.25, 8.85), (a - 0.15, a + 0.15, 8.62, 8.67), (a - 0.10, a + 0.10, 8.42, 8.46))], "Eisengrau", 0.05)
        for f, xs in ((S2, xm), (O2, xo)):
            for x in xs:
                h.gaube(s, *f, x, T + 0.22, 0.72, 1.12, t=0.05, giebel=False, rahmen="Fensterdunkel", tief=1.5)
        # flacher Dreiecksgiebel und Kuppel über der Schräge
        h.giebel(s, *C, [(0.0, 0.0), (0.0, 0.12), (m, 0.85), (LC, 0.12), (LC, 0.0)], "Sandstein", y=Z, first=(m, 0.75), tiefe=1.4, kante=0.12, unter=0.0)
        ort, w = innen(C, m, 2.05), winkel(C)
        h.helm(s, ort, Z + 0.05, [(1.86, 0.0), (1.86, 0.55), (2.02, 0.62), (2.02, 0.74)], drehung=w, stoff="Sandstein", grat=False)
        h.helm(s, ort, Z + 0.75, [(1.98, 0.0), (1.95, 0.45), (1.82, 1.00), (1.58, 1.52), (1.20, 1.95), (0.86, 2.18), (0.72, 2.24), (0.70, 2.62), (0.84, 2.68), (0.80, 2.80), (0.62, 3.05), (0.34, 3.24), (0.10, 3.34)], drehung=w, spitze=0.45)
        schornstein(h, s, S, 5.0, 5.6, 15.5, 18.8)
        schornstein(h, s, S, 13.6, 4.6, 15.5, 17.9)
        for f, x in ((S1, 4.78), (S3, 0.05), (O2, 0.12)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(0.95, 4.92, 8.55), zutaten=[oben])


def kesselsdorfer64(h):
    """Kesselsdorfer Straße 64, Eckhaus mit Balkonen an der Schräge und Haube. Foto Kesselsdorfer Straße 64 DD.jpg (Commons, um 2010): Straßenfront und Schräge vollständig, Westfront schräg. Schriften und Markisen weggelassen.
    Haube mit Blechlaterne: Höhen nach DOM1. ANNAHME: Ostseite, Hofseite, Achsen der Westfront"""
    T, Z, K = 11.8, 14.15, "KlinkerApricot"
    S, C, V = [(-2740.10, 799.14), (-2723.11, 795.72)], [(-2742.59, 797.36), (-2740.10, 799.14)], [(-2745.40, 784.10), (-2742.59, 797.36)]
    LS, LC, LV = (math.dist(*f) for f in (S, C, V))
    S1, S2, S3 = versetzt(S, 0.0, 3.85), versetzt(S, 3.85, 12.40, -0.3), versetzt(S, 12.40, LS)
    V1, V2 = versetzt(V, 0.0, LV - 3.85, -0.2), versetzt(V, LV - 3.85, LV)
    band = [(1.42, 0.17, 0.02), (2.58, 0.17, 0.02), (3.85, 0.34, 0.18), (10.80, 0.10, 0.04)]
    A = dict(sockel=0.65, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fenstergruen", tuer="Tuergruen", b=0.80, oben=T, baender=band, teilung="T", reihen=[
        dict(y=0.65, stoff=K, br=0.9, fh=1.75, gw=0.12), dict(y=4.22, stoff=K, br=0.94, fh=1.84, gw=0.15), dict(y=7.9, stoff=K, br=0.80, fh=1.62, gw=0.15)])
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.22, fh=1.22, b=0.72, gw=0.15)]}
    einz, dop = {**OHNE_EG, 1: dict(dach="dreieck"), 2: dict(dach="gerade"), 3: dict(b=0.72)}, {**OHNE_EG, 1: dict(dach="gerade", doppel=True, b=0.70), 2: dict(doppel=True, b=0.70)}
    h.front(*S1, {**B, "steilbis": (-99.0, 3.85), "achsen": [e(1.65, je=einz), laden(1.75, 2.30, 3.45, 0.75)]})
    h.front(*S2, {**A, "steilbis": (0.0, 99.0), "achsen": [e(1.23, je=dop), e(3.90, je=einz), e(6.55, je=dop), laden(1.30, 2.50, 3.35, 0.25), laden(3.87, 0.85, 3.35, 0.20, "tuer"), laden(6.55, 1.85, 3.25, 0.75)]})
    L3 = math.dist(*S3)
    h.front(*S3, {**A, "steilbis": (0.0, 99.0), "achsen": [e(1.33, je=einz), e(3.30, je=einz), laden(2.38, 2.80, 3.35, 0.28)]})
    m = LC / 2
    alt = dict(art="loggia", bb=1.42, b=0.56, bogen="korb", platte=2.70, gitter="Eisengrau")
    h.front(*C, {**B, "baender": band[:3], "achsen": [e(m, je={0: dict(art="tuer", b=1.02, ab=0.15, bis=3.45), 1: dict(alt, bis=3.15, bt=0.95), 2: dict(alt, bis=2.95, bt=0.90), 3: dict(alt, bis=1.95, bt=0.70)})]})
    wx = [e(x, je={1: dict(dach="gerade")}) for x in verteile(0.35, LV - 3.85 - 0.35, 4)]
    h.front(*V1, {**A, "steilbis": (-99.0, LV - 3.85), "achsen": wx})
    h.front(*V2, {**B, "steilbis": (0.0, 99.0), "achsen": [e(1.95, je=einz), laden(1.95, 1.9, 3.45, 0.75)]})

    def oben(h, s):
        for z in ([S2[0], S2[1]], [S3[0], S3[1], (-2723.99, 791.74)], V1):
            h.traufgesims(s, z, T)
        # Reihenfolge der Fronten: West, Schräge, Süd
        zug = [V2[0], C[0], S1[0], S1[1]]
        h.traufgesims(s, zug, T, rinne=False, vor_=0.36)
        h.traufgesims(s, zug, Z, vor_=0.45)
        wange(h, s, V2, 0.0, -1, T, Z, K)
        wange(h, s, S1, 3.85, 1, T, Z, K)
        platte(h, s, zug + [innen(S1, 3.85, 1.6), innen(V2, 0.0, 1.6)], Z + 0.10)
        if s < 2:
            for f, xs in ((S1, (1.65,)), (S2, (3.90,)), (S3, (1.33, 3.30)), (V2, (1.95,))):              # Brüstungsplatten mit Konsolen unter den Einzelfenstern
                h.pilaster(s, *f, [w for x in xs for w in ((x - 0.50, x + 0.50, 4.40, 5.02), (x - 0.50, x + 0.50, 8.22, 8.56), (x - 0.70, x - 0.55, 4.72, 5.02), (x + 0.55, x + 0.70, 4.72, 5.02))], vor_=0.06)
            for f in (S1, V2):                    # Pilaster des Eckgeschosses
                h.pilaster(s, *f, [(a, a + 0.36, T + 0.12, Z - 0.62) for a in (0.02, 3.46)], vor_=0.07)
            h.pilaster(s, *C, [(a, a + 0.40, T + 0.12, Z - 0.62) for a in (0.02, LC - 0.42)] + [(a, a + 0.34, y, y + 0.95) for a, t in ((0.18, 0), (LC - 0.52, 0)) for y in (4.25, 7.94)], vor_=0.07)
            for y, t in ((4.24, 0.95), (7.92, 0.90), (T + 0.02, 0.70)):                                  # steinerne Eckpfosten der Balkone
                R = rahmen(h, C)
                for a in (m - 1.35, m + 1.35 - 0.42):
                    prisma(h.netze[s], "Sandstein", R, [(a, y), (a + 0.42, y), (a + 0.42, y + 0.92), (a, y + 0.92)], -t - 0.03, -t + 0.34)
                    prisma(h.netze[s], "Sandstein", R, [(a - 0.05, y + 0.92), (a + 0.47, y + 0.92), (a + 0.47, y + 1.04), (a - 0.05, y + 1.04)], -t - 0.08, -t + 0.39)
        for f, x, dop_ in ((S2, 1.23, True), (S2, 3.90, False), (S2, 6.55, True), (S3, 2.32, True), (V1, 2.0, False), (V1, 4.75, False), (V1, 7.4, False)):
            h.gaube(s, *f, x, T + 0.18, 1.46 if dop_ else 0.68, 1.10, t=0.05, giebel=False, rahmen="Fenstergruen", doppel=dop_, tief=1.5)
        ort, w = innen(C, m, 1.75), winkel(C)
        k = dict(seiten=4, drehung=w)
        h.helm(s, ort, Z + 0.05, [(1.50, 0.0), (1.50, 1.30), (1.62, 1.36), (1.62, 1.52)], stoff="Sandstein", grat=False, **k)
        if s < 2:                                 # runde Kartusche vor dem Sockel der Haube
            R = rahmen(h, C)
            prisma(h.netze[s], "Sandstein", R, [(m + 0.52 * math.cos(a), Z + 0.92 + 0.60 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]], 0.10, 0.30)
        h.helm(s, ort, Z + 1.57, [(1.66, 0.0), (1.64, 0.42), (1.52, 0.92), (1.26, 1.36), (0.92, 1.66), (0.74, 1.76)], **k)
        h.helm(s, ort, Z + 3.30, [(0.64, 0.0), (0.64, 1.75), (0.76, 1.80), (0.76, 1.92), (0.05, 2.12)], stoff="Blechgrau", grat=False, **k)
        for f, x in ((S3, 0.05), (S1, 3.80)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(0.65, 4.22, 7.9), dachloch=[(C, -0.5, LC + 0.5, 1.2)], zutaten=[oben])


def kesselsdorfer66(h):
    """Kesselsdorfer Straße 66, Eckhaus aus rotem und gelbem Klinker mit Spitzhelm. Foto Kesselsdorfer Straße 66 DD.jpg (Commons, um 2010): Straßenfront, Schräge und Ostfront. Werbung weggelassen.
    Helm und Dach nach DOM1. ANNAHME: West- und Hofseite, hintere Achsen der Ostfront hinter dem Baum"""
    h.decke = 0.75
    T, Z, K, Q = 11.4, 14.0, "KlinkerHonig", "KlinkerZiegel"
    S, C, O = [(-2782.84, 807.04), (-2764.48, 803.45)], [(-2764.48, 803.45), (-2762.97, 800.74)], [(-2762.97, 800.74), (-2766.10, 788.30)]
    LS, LC, LO = (math.dist(*f) for f in (S, C, O))
    ring = h.haupt["rings"][0]                    # 25 cm vor der Schräge führt das Kataster die Ecklisenen mit, die Mauer liegt auf der Sehne
    ring[:] = [p for p in ring if min(math.dist(p, q) for q in ((-2764.15, 803.68), (-2762.59, 800.79))) > 0.05]
    S1, S2, S3 = versetzt(S, 0.0, 4.64), versetzt(S, 4.64, 14.08, -0.3), versetzt(S, 14.08, LS)
    O1, O2 = versetzt(O, 0.0, 4.60), versetzt(O, 4.60, LO, -0.55)
    band = [(3.72, 0.26, 0.16), (4.70, 0.14, 0.05), (7.30, 0.14, 0.05), (7.86, 0.12, 0.04)]
    A = dict(sockel=0.50, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fensterrot", tuer="Fensterweiss", b=0.74, oben=T, baender=band, teilung="T", reihen=[
        dict(y=0.50, stoff=K, br=0.70, fh=1.70, form="segment", gw=0.10), dict(y=3.98, stoff=K, br=0.92, fh=1.70, gw=0.15), dict(y=7.44, stoff=K, br=0.66, fh=1.80, gw=0.15)])
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.35, fh=1.42, b=0.52, form="rund", gw=0.12)]}
    dop = {**OHNE_EG, 1: dict(doppel=True), 2: dict(doppel=True), 3: dict(doppel=True, b=0.52)}
    x1, mx, L1, L3 = 2.36, (0.95, 2.45, 3.95, 5.45, 6.95, 8.45), 4.64, LS - 14.08
    h.front(*S1, {**A, "steilbis": (-99.0, 4.64), "achsen": [e(x1, je=dop), laden(x1, 2.35, 2.90, 0.30)]})
    h.front(*S2, {**A, "steilbis": (-99.0, 9.44), "achsen": [e(x, je=OHNE_EG if i > 1 else {0: dict(b=0.50)}) for i, x in enumerate(mx)] + [laden(4.92, 2.15, 2.90, 0.32), laden(7.95, 2.15, 2.90, 0.32)]})
    h.front(*S3, {**B, "steilbis": (0.0, 99.0), "achsen": [e(L3 / 2, je=dop), laden(L3 / 2, 2.15, 2.90, 0.32)]})
    m = LC / 2
    h.front(*C, {**B, "achsen": [e(m, je={0: dict(art="tuer", b=1.05, ab=0.10, bis=3.40, gewaende="PutzHell", form="gerade"), 1: dict(art="balkon", b=1.05, bb=2.1, bt=0.55, gitter="Eisengrau"), 2: dict(b=0.92, br=1.40, fh=1.62), 3: dict(b=0.86, br=0.42, fh=1.50)})], "baender": [band[0]]})
    h.front(*O1, {**B, "steilbis": (-99.0, 4.6), "achsen": [e(2.30, je=dop), laden(2.20, 2.25, 2.90, 0.10)]})
    for f in ([(-2785.58, 796.76), (-2784.62, 801.69)], [(-2783.91, 801.55), (-2782.84, 807.04)]):          # Westwand: Mansarde wie an der Straße, Fenster nicht belegt
        h.front(*f, {**A, "baender": [], "achsen": []})
    h.front(*O2, {**A, "steilbis": (0.0, 99.0), "achsen": [e(1.45, je=dop), e(4.75, je=OHNE_EG), e(6.65, je=OHNE_EG), laden(1.35, 2.05, 2.90, 0.10), laden(4.75, 0.95, 2.80, 0.10)]})

    def oben(h, s):
        n = h.netze[s]
        for z in ([(-2783.91, 801.55), S1[0], S1[1]], S2, O2, [(-2785.58, 796.76), (-2784.62, 801.69)]):
            h.traufgesims(s, z, T)
        eckbau(h, s, S3, C, O1, T, Z, K)
        # rote Ecklisenen, Blendbögen, Pilasterstreifen
        for f, L, hoch in ((S1, L1, T), (S3, L3, Z), (O1, 4.60, Z), (C, LC, Z)):
            b = 0.72 if f is not C else 0.62
            stufen = [(3.98, T - 0.62)] + ([(T + 0.08, Z - 0.62)] if hoch > T else [])
            h.pilaster(s, *f, [w for y0, y1 in stufen for w in ((0.0 if f in (S1, S3) else -0.06, b, y0, y1), (L - b, L if f in (S1, O1) else L + 0.06, y0, y1))], Q, 0.10)
            if f is not C:
                x = x1 if f is S1 else L / 2
                bogenfeld(h, s, f, x, 1.95, 10.18, 0.36, K, Q, 0.24)
                if s < 2:                         # gemeinsamer Dreiecksgiebel über dem Fensterpaar
                    prisma(n, "Sandstein", rahmen(h, f), [(x - 1.32, 7.05), (x + 1.32, 7.05), (x + 1.32, 7.18), (x, 7.78), (x - 1.32, 7.18)], -0.16, 0.0)
                    prisma(n, "Sandstein", rahmen(h, f), [(x - 1.0, 6.75), (x + 1.0, 6.75), (x + 1.0, 7.05), (x - 1.0, 7.05)], -0.05, 0.0)
        bogenfeld(h, s, C, m, 1.05, 10.60, 0.26, K, Q, 0.22)
        h.pilaster(s, *C, [(0.0, m - 0.70, 0.50, 3.0), (m + 0.70, LC, 0.50, 3.0)], Q, 0.03)
        h.pilaster(s, *S2, [(a - 0.17, a + 0.17, 7.50, T - 0.62) for a in [0.2] + [(p + q) / 2 for p, q in zip(mx, mx[1:])] + [9.24]], Q, 0.05)
        h.pilaster(s, *S2, [(3.55, 3.80, 0.5, 3.0), (6.05, 6.82, 0.5, 3.0), (9.08, 9.44, 0.5, 3.0)], Q, 0.03)
        h.pilaster(s, *O2, [(2.80, 3.35, 7.50, T - 0.62), (7.60, 8.10, 3.98, T - 0.62)], Q, 0.05)
        for f, a, b in ((S2, 3.55, 9.44), (S3, 0.0, L3), (C, 0.0, LC), (O1, 0.0, 4.60), (O2, 0.0, 2.6)):         # heller Streifen über den Schaufenstern
            h.pilaster(s, *f, [(a, b, 3.02, 3.72)], "PutzHell", 0.06)
        if s < 2:
            h.pilaster(s, *S2, [(3.95 - 0.62, 5.45 + 0.62, 6.86, 7.02)], vor_=0.16)
            R = rahmen(h, C)
            prisma(n, "Sandstein", R, [(m - 0.62, 7.85), (m + 0.62, 7.85), (m + 0.55, 8.22), (m + 0.25, 8.50), (m - 0.25, 8.50), (m - 0.55, 8.22)], -0.10, 0.0)
        # Eckgiebel über den beiden Risaliten am Turm
        for f, L in ((S3, L3), (O1, 4.60)):
            x = L / 2
            h.giebel(s, *f, [(x - 1.62, 0.0), (x - 0.72, 1.62), (x - 0.50, 1.76), (x + 0.50, 1.76), (x + 0.72, 1.62), (x + 1.62, 0.0)], Q, [(x, 0.52, Z + 0.66, Z + 1.18, "auge")], y=Z, first=(x, 1.65), tiefe=2.4, kante=0.12, stein="Sandstein", rahmen="Fensterweiss", unter=0.0)
        # westlicher Dachaufbau: sich verjüngende Giebelwand mit Bogenfenstern, darüber runder Kopf
        h.giebel(s, *S1, [(0.40, 0.0), (0.98, 2.10), (0.98, 2.28), (3.74, 2.28), (3.74, 2.10), (4.32, 0.0)], K, [(x1 + vz * 0.45, 0.52, T + 0.28, T + 1.62, "rund") for vz in (-1, 1)], first=(x1, 2.2), tiefe=2.6, kante=0.10, rahmen="Fensterrot", unter=0.0)
        h.giebel(s, *S1, [(x1 - 1.12, 0.0), (x1 - 1.00, 0.50), (x1 - 0.72, 0.86), (x1 - 0.55, 0.95), (x1 - 0.55, 1.42), (x1 + 0.55, 1.42), (x1 + 0.55, 0.95), (x1 + 0.72, 0.86), (x1 + 1.00, 0.50), (x1 + 1.12, 0.0)], Q, y=T + 2.32, first=(x1, 1.2), tiefe=2.0, kante=0.12, unter=0.0)
        if s < 2:
            h.pilaster(s, *S1, [(x1 - 1.55, x1 + 1.55, T + 2.18, T + 2.36)], vor_=0.24)
        for f, x, g in ((S2, 1.75, False), (S2, 4.70, True), (S2, 7.75, False), (O2, 1.45, False), (O2, 4.75, False), (O2, 6.65, False)):
            zwei = f is S2 or x < 2
            h.gaube(s, *f, x, T + 0.15, 1.60 if zwei else 0.72, 1.20, t=0.05, giebel=g, rahmen="Fensterrot", doppel=zwei, tief=1.5)
        h.helm(s, innen(C, m, 1.45), Z + 0.10, [(1.98, 0.0), (1.50, 0.42), (1.12, 0.95), (0.80, 1.60), (0.52, 2.40), (0.28, 3.20), (0.12, 3.90)], seiten=4, drehung=winkel(C), spitze=0.7)
        schornstein(h, s, S, 10.5, 5.8, 15.5, 18.4)
        for f, x in ((S1, 4.58), (S3, 0.05), (O2, 0.10)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(0.5, 3.98, 7.44), dachloch=[(S1, 0.4, 4.3, 0.9), (S3, L3 / 2 - 1.6, L3 / 2 + 1.6, 0.5), (O1, 0.7, 3.9, 0.5)], zutaten=[oben])


def muschel(h, s, f, xs, b, y, hoch=0.44):
    """Halbrundes Steinfeld mit Schlussstein über einem Fenster"""
    if s < 2:
        for x in xs:
            k = 8 if s == 0 else 5
            R, a = rahmen(h, f), b / 2
            prisma(h.netze[s], "Sandstein", R, [(x + a * math.cos(math.pi * i / k), y + hoch * math.sin(math.pi * i / k)) for i in range(k + 1)], -0.05, 0.0)
            prisma(h.netze[s], "Sandstein", R, [(x - 0.09, y + hoch * 0.7), (x + 0.09, y + hoch * 0.7), (x + 0.17, y + hoch + 0.34), (x - 0.17, y + hoch + 0.34)], -0.10, 0.0)


def zwiebelpfeiler(h, s, ort, y, w, K):
    """Vierkantiges Türmchen mit Blendnische, Gesims und schlanker Blechzwiebel"""
    h.helm(s, ort, y, [(0.56, 0.0), (0.56, 0.92)], seiten=4, drehung=w, stoff=K, grat=False)
    h.helm(s, ort, y + 0.92, [(0.62, 0.0), (0.76, 0.10), (0.76, 0.20), (0.60, 0.28), (0.30, 0.34)], seiten=4, drehung=w, stoff="Blechgrau", grat=False)
    h.helm(s, ort, y + 1.24, [(0.26, 0.0), (0.44, 0.16), (0.53, 0.38), (0.48, 0.60), (0.30, 0.80), (0.15, 1.02), (0.07, 1.40), (0.03, 1.85)], drehung=w, stoff="Blechgrau", grat=False)


def kesselsdorfer55(h):
    """Kesselsdorfer Straße 55, Eckhaus mit geschweiftem Giebel und zwei Türmchen. Foto KesselsdorferStr55-DD.jpg (Commons, 2012): Straßenfront, Schräge und Westfront vollständig. Die Wetterfahne bleibt ohne Jahreszahl.
    Maße entzerrt, Traufe nach DOM1. ANNAHME: Ost- und Hofseite"""
    T, K = 12.2, "KlinkerHonig"
    N, C, V = [(-2954.15, 838.71), (-2969.12, 838.86)], [(-2969.37, 838.64), (-2971.47, 841.11)], [(-2971.21, 841.33), (-2969.08, 854.33)]
    LN, LC, LV = (math.dist(*f) for f in (N, C, V))
    N1, N2, V1, V2 = versetzt(N, 0.0, 11.56), versetzt(N, 11.56, LN, 0.16), versetzt(V, 0.0, 3.20, 0.12), versetzt(V, 3.20, LV)
    A = dict(sockel=1.50, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fensterrot", tuer="Holzrot", b=0.82, oben=T, baender=[(2.12, 0.14, 0.05), (5.78, 0.10, 0.04)], teilung="T", reihen=[
        dict(y=1.50, stoff=K, br=0.80, fh=1.75, gw=0.13), dict(y=5.05, stoff=K, br=0.85, fh=1.80, gw=0.13), dict(y=8.95, stoff=K, br=0.35, fh=1.72, gw=0.12)])
    na, wa = (2.30, 3.86, 9.62, 11.0), (0.74, 2.58, 4.40, 6.26, 8.14)
    h.front(*N1, {**A, "achsen": [e(x, je=OHNE_EG if x < 4 else {}) for x in na] + [d(6.75, b=0.78), laden(3.12, 2.35, 4.0, 0.95)]})
    boeg = lambda x: e(x, je={0: dict(art="laden", b=1.45, ab=1.20, bis=3.98, form="rund"), 1: dict(), 2: dict()})          # noqa: E731
    ris = {**A, "baender": [(5.00, 0.22, 0.22)]}
    h.front(*N2, {**ris, "achsen": [boeg(2.05)]})
    m = LC / 2
    h.front(*C, {**ris, "achsen": [e(m, je={0: dict(art="tuer", b=1.12, ab=0.92, bis=3.78, form="rund"), 1: dict(art="balkon", b=1.0, bb=2.15, bt=0.85, gitter="Gittergrau"), 2: dict(b=0.96, br=0.40, fh=1.80)})]})
    h.front(*V1, {**ris, "achsen": [boeg(1.48)]})
    h.front(*V2, {**A, "achsen": [e(x) for x in wa]})
    for f in ([N2[1], C[0]], [C[1], V1[0]]):
        h.front(*f, {**ris, "steilbis": False, "achsen": []})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [N1[0], N1[1], N2[0], N2[1], C[0], C[1], V1[0], V1[1], V2[0], V2[1]], T)
        # Klinkerstreifen zwischen den Achsen, darüber Stichbögen
        L1 = 11.56
        for f, st_, bg in ((N1, [(0.0, 1.50), (4.55, 5.55), (7.95, 8.85), (11.52, L1)], ((3.08, 2.3), (6.75, 1.9), (10.31, 2.2))),
                           (V2, [(a + 0.60, b - 0.60) for a, b in zip(wa, wa[1:])] + [(wa[-1] + 0.60, LV - 3.20)], [(x, 1.1) for x in wa])):
            h.pilaster(s, *f, [(a, b, 1.50, 11.15) for a, b in st_] + ([(0.0, math.dist(*f), 11.42, T - 0.6)] if s < 2 else []), K, 0.10)
            for x, b in bg:
                bogenfeld(h, s, f, x, b, 11.12, 0.26, K, K, 0.22)
            if s == 0:                            # Zahnfries aus hochkant gestellten Ziegeln
                h.pilaster(s, *f, [(x + (i - 3.5) * 0.15 - 0.035, x + (i - 3.5) * 0.15 + 0.035, 4.62, 4.80) for x, _ in bg for i in range(8)], "KlinkerDunkel", 0.03)
        muschel(h, s, N1, na, 0.90, 7.86)
        muschel(h, s, N1, (6.75,), 1.75, 7.86, 0.68)
        muschel(h, s, V2, wa, 0.90, 7.86)
        for f, x in ((N2, 2.05), (V1, 1.48), (C, m)):        # Steinfelder zwischen den Fenstern der Eckrisalite
            if s < 2:
                h.pilaster(s, *f, [(x - 0.55, x + 0.55, 7.86, 8.95), (x - 0.55, x + 0.55, 11.10, T - 0.60)] + ([(x - 0.55, x + 0.55, 5.25, 5.75)] if f is not C else []), vor_=0.05)
        # Mittelgiebel: geschweifter Umriss, Pfeiler mit rundem Kopf
        k = [(-1.32, 0.0), (-1.32, 0.45), (-1.22, 1.10), (-0.98, 1.75), (-0.72, 2.35), (-0.56, 3.05), (-0.56, 3.25), (-0.42, 3.28), (-0.42, 4.25), (-0.54, 4.30), (-0.54, 4.46), (-0.40, 4.70), (-0.20, 4.86), (0.0, 4.90)]
        h.giebel(s, *C, [(m + a, b) for a, b in k] + [(m - a, b) for a, b in k[-2::-1]], K, [(m + vz * 0.48, 0.40, T + 0.30, T + 1.15, "rund") for vz in (-1, 1)], first=(m, 2.6), tiefe=3.4, kante=0.12, rahmen="Fensterrot", unter=0.0)
        if s < 2:
            R = rahmen(h, C)
            n.rohr("Eisengrau", [R.p(m, T + 4.9, 0.18), R.p(m, T + 5.75, 0.18)], 0.03, 5)
            kiste(n, "Eisengrau", R, m - 0.42, m - 0.02, T + 5.35, T + 5.58, 0.165, 0.195)
        # Seitengiebel über den Eckrisaliten, dahinter die Türmchen
        for f, x0, x1, x2, x3 in ((N2, 0.18, 1.32, 2.72, 3.28), (V1, 0.04, 0.55, 1.95, 3.05)):
            xm = (x1 + x2) / 2
            h.giebel(s, *f, [(x0, 0.0), (x1, 1.95), (x1, 2.10), (x2, 2.10), (x2, 1.95), (x3, 0.0)], K, [(xm, 0.50, T + 0.34, T + 0.84, "auge")], first=(xm, 1.9), tiefe=2.2, kante=0.12, rahmen="Fensterdunkel", unter=0.0)
            zwiebelpfeiler(h, s, innen(f, xm, 0.62), T + 2.05, winkel(f), K)
        for f, xs in ((N1, (4.9, 8.0, 11.2)), (V2, (0.5, 1.9, 3.35))):
            for x in xs:
                h.gaube(s, *f, x, T + 0.62, 0.95, 0.78, t=0.75, stein="Schiefer", giebel=False, rahmen="Fensterweiss", doppel=True, tief=2.4)
        kellerfenster(h, s, N1, (6.35, 7.15, 9.62, 11.0), 0.88, 0.55, 0.40)
        kellerfenster(h, s, V2, wa, 0.55, 0.70, 0.55)
        freitreppe(h, s, C, m, 2.3, 0.92)
        for f, x in ((N2, 0.05), (V1, 3.1)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(1.5, 5.05, 8.5), dachloch=[(C, 0.0, LC, 0.6), (N2, 0.4, 3.2, 0.5), (V1, 0.1, 3.0, 0.5)], zutaten=[oben])


def kesselsdorfer43(h):
    """Kesselsdorfer Straße 43, spitzes Eckhaus mit Giebel zur Kreuzung. Foto Kesselsdorfer Straße 43 DD.jpg (Commons, 2010): Giebelseite und Front zur Saalhausener Straße. Werbung weggelassen.
    Dach nach DOM1. ANNAHME: Front zur Kesselsdorfer Straße (nach der Front zur Saalhausener Straße), Rückseite"""
    T, Z, K, Q = 11.85, 14.5, "KlinkerHonig", "KlinkerZiegel"
    S1, S2, G = [(-2806.88, 851.96), (-2799.70, 844.17)], [(-2799.30, 844.56), (-2792.42, 837.40)], [(-2792.42, 837.40), (-2795.10, 832.53)]
    N1, N2 = [(-2795.10, 832.53), (-2804.47, 834.39)], [(-2804.34, 834.76), (-2815.21, 836.92)]
    band = [(3.58, 0.28, 0.18), (4.60, 0.12, 0.05), (8.18, 0.10, 0.04), (10.95, 0.10, 0.04)]
    A = dict(sockel=0.55, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fensterocker", tuer="Fensterocker", b=0.80, oben=T, baender=band, teilung="T", reihen=[
        dict(y=0.55, stoff="Quaderstein", br=0.55, fh=1.70, form="segment", gw=0.10), dict(y=3.86, stoff=K, br=1.0, fh=1.80, gw=0.14), dict(y=7.55, stoff=K, br=0.85, fh=1.85, gw=0.14)])
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.28, fh=1.42, gw=0.13)]}
    gr, sg = {1: dict(dach="gerade"), 2: dict(dach="gerade")}, {**OHNE_EG, 1: dict(dach="segment"), 2: dict(dach="gerade")}
    bog = lambda x: laden(x, 1.22, 2.95, 0.85, form="rund")           # noqa: E731
    xs, xb = (1.15, 3.22, 5.30, 7.38, 9.45), (1.75, 3.95, 6.10, 8.25)
    l1, l2 = math.dist(*N1), math.dist(*N2)
    h.front(*S1, {**A, "steilbis": (-99.0, 10.59), "achsen": [e(x, je=gr if x == xs[2] else {}) for x in xs]})
    h.front(*S2, {**B, "steilbis": (0.0, 99.0), "achsen": [e(x, je=sg if i else {**OHNE_EG, **gr}) for i, x in enumerate(xb)] + [bog(x) for x in (2.30, 3.85, 6.55, 8.10)]})
    LG = math.dist(*G)
    m = LG / 2
    h.front(*G, {**B, "achsen": [e(m + vz * 1.10, je=sg) for vz in (-1, 1)] + [laden(m, 2.75, 3.05, 0.15, form="segment")]})
    xn, xm = tuple(l1 - x for x in xb[::-1]), tuple(l2 - x - 0.25 for x in xs[::-1])
    h.front(*N1, {**B, "steilbis": (-99.0, l1), "achsen": [e(x - 0.0, je=sg) for x in xn] + [bog(x) for x in (1.45, 3.0, 5.7, 7.25)]})
    h.front(*N2, {**A, "steilbis": (0.0, 99.0), "achsen": [e(x, je=gr if x == xm[2] else {}) for x in xm]})

    def oben(h, s):
        for z in (S1, N2):
            h.traufgesims(s, z, T)
        zug = [S2[0], G[0], G[1], N1[1]]
        h.traufgesims(s, zug, T, rinne=False, vor_=0.36)
        h.traufgesims(s, zug, Z, vor_=0.42)
        wange(h, s, S2, 0.0, -1, T, Z, K)
        wange(h, s, N1, l1, 1, T, Z, K)
        platte(h, s, zug + [innen(N1, l1, 1.5), innen(S2, 0.0, 1.5)], Z + 0.10)
        for f, xs_, L in ((S1, xs, math.dist(*S1)), (S2, xb, math.dist(*S2)), (G, (m - 1.10, m + 1.10), LG), (N1, xn, l1), (N2, xm, l2)):
            if s < 2:                             # rote Streifen im gelben Klinker, von den Fenstern unterbrochen
                g = [0.0] + [w for x in xs_ for w in (x - 0.56, x + 0.56)] + [L]
                h.pilaster(s, *f, [(a, b, y, y + 0.12) for a, b in zip(g[::2], g[1::2]) for y in (4.86, 6.55, 8.40, 10.05)], Q, 0.012)
                h.pilaster(s, *f, [(x - 0.50, x + 0.50, y, y + dy) for x in xs_ for y, dy in ((4.02, 0.55), (7.70, 0.44))], vor_=0.05)
            if s == 0 and f in (S1, N2):
                h.pilaster(s, *f, [w for x in (xs_[0] + 1.03, xs_[3] + 1.03) for w in ((x - 0.04, x + 0.04, 7.15, 7.85), (x - 0.20, x + 0.20, 7.46, 7.54))], "Eisengrau", 0.05)
        q0 = [(3.90 + 0.60 * i, 0.62 if i % 2 else 0.42) for i in range(13)] + [(T + 0.06 + 0.60 * i, 0.62 if i % 2 else 0.42) for i in range(4)]
        if s < 2:                                 # Eckquader an den Gebäudekanten
            for f, li, re in ((S2, True, True), (G, True, True), (N1, True, True)):
                L = math.dist(*f)
                h.pilaster(s, *f, [w for y, b in q0 if y + 0.56 < Z - 0.5 and not T - 0.75 < y + 0.5 < T + 0.4 for w in ((-0.05, b, y, y + 0.54), (L - b, L + 0.05, y, y + 0.54))], vor_=0.07)
        k = [(-2.62, 0.0), (-2.62, 0.45), (-2.25, 0.52), (-1.98, 1.05), (-1.72, 1.32), (-1.45, 1.36), (-1.28, 1.55), (-1.24, 2.20), (-1.44, 2.26), (-1.44, 2.42), (-0.86, 2.58), (-0.56, 2.90), (-0.54, 3.50), (-0.66, 3.55), (-0.64, 3.66), (0.0, 4.0)]
        h.giebel(s, *G, [(m + a, b) for a, b in k] + [(m - a, b) for a, b in k[-2::-1]], "Sandstein", [(m + vz * 0.41, 0.52, Z + 0.30, Z + 1.75, "rund") for vz in (-1, 1)], y=Z, first=(m, 2.3), tiefe=2.5, kante=0.12, rahmen="Fensterocker", unter=0.0)
        if s < 2:
            h.pilaster(s, *G, [(m - 1.36, m + 1.36, Z + 2.18, Z + 2.32), (m - 0.60, m + 0.60, Z + 3.44, Z + 3.56)] + [(m + a, m + a + 0.16, Z + 0.2, Z + 2.18) for a in (-1.16, -0.86, -0.08, 0.70, 1.00)], vor_=0.10)
        for f, ys in ((S1, xs), (N2, xm)):
            for x in ys:
                h.gaube(s, *f, x, T + 0.30, 0.76, 1.35, t=0.05, giebel=False, rahmen="Fensterocker", tief=1.5)
        for f, ys in ((S2, (5.6, 9.0)), (N1, (l1 - 5.6,))):
            for x in ys:
                h.gaube(s, *f, x, Z + 0.62, 0.72, 0.78, t=0.75, stein="Schiefer", giebel=False, rahmen="Fensterocker", tief=2.2)
        for f, x in ((S1, 10.45), (N2, 0.12)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(0.55, 3.86, 7.55), dachloch=[(G, 0.3, LG - 0.3, 0.8)], zutaten=[oben])


def rahmenfeld(h, s, f, x0, x1, y0, y1, loecher, stoff="PutzHell", vor_=0.05):
    """Helle Einfassung um mehrere Ladenöffnungen: loecher [(x, Breite, unten, oben)]"""
    wand(h.netze[s], stoff, rahmen(h, f), [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], [eck(x - b / 2, x + b / 2, u, o) for x, b, u, o in loecher], st(0.45, 0.0), -vor_)


def holzerker(h, s, ring, y0, y1, fenster, kopf, stoff="Holzbraun", dach="Blechgruen"):
    """Mehrseitiger Holzerker: ring [(x, z)] von links nach rechts in Spielkoordinaten, erster und letzter Punkt an der Wand; fenster [(unten, oben)] je Geschoss; kopf: Dachspitze (x, z, Höhe)"""
    n, P = h.netze[s], [h.lokal(p) for p in ring]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        R, L = Rahmen(p, q - p), float(np.hypot(*(q - p)))
        b = min(L - 0.24, 1.45)
        lo = [eck(L / 2 - b / 2, L / 2 + b / 2, u, o) for u, o in fenster] if b > 0.35 else []
        wand(n, stoff, R, [(0.0, y0), (L, y0)], [(0.0, y1), (L, y1)], lo, st(0.42, 0.0))
        for j, o in enumerate(lo):
            if s < 2:
                leibung(n, stoff, R, o, 0.10, st(0.4, 0.0, 0.8))
            scheibe(n, R, o, s, stoff, (i, j, h.ort[1]), "kreuz" if b > 1.0 else "T", tief=0.10 if s < 2 else -0.003)
        if s < 2:                                 # Rahmenwerk der Brüstungen
            for u, o in zip([y0] + [w[1] for w in fenster], [w[0] for w in fenster]):
                if L > 0.7:
                    for a in (0.06, L / 2 - 0.04, L - 0.14):
                        kiste(n, stoff, R, a, a + 0.08, u + 0.18, o - 0.10, -0.035, 0.0)
    for y, hoch, vor_ in [(y0 - 0.02, 0.18, 0.09), (y1 - 0.42, 0.42, 0.16)] + [(o, 0.16, 0.10) for _, o in fenster[:-1]] + [(u - 0.12, 0.10, 0.09) for u, _ in fenster]:
        umlauf(n, stoff, P, [(0.0, y), (vor_, y + hoch * 0.35), (vor_, y + hoch), (0.0, y + hoch + 0.02)], st(0.42, 0.0), offen=True)
    m = (P[0] + P[-1]) / 2
    f3 = lambda p, y: np.array([p[0], y, p[1]])           # noqa: E731
    aus = lambda p, w: m + (p - m) * w                    # noqa: E731
    for p, q in zip(P, P[1:]):                    # Konsole unten, Haube oben in je drei Stufen
        for (w0, h0), (w1, h1) in zip([(1.0, y0), (0.92, y0 - 0.25), (0.62, y0 - 0.62)], [(0.92, y0 - 0.25), (0.62, y0 - 0.62), (0.30, y0 - 0.85)]):
            flaeche(n, stoff, [f3(aus(p, w0), h0), f3(aus(q, w0), h0), f3(aus(q, w1), h1), f3(aus(p, w1), h1)], st(0.42, 0.0, 0.8), f3((p + q) / 2 - m, 0.0) - UP)
        hk = kopf - y1
        for (w0, h0), (w1, h1) in zip([(1.10, 0.0), (1.02, hk * 0.35), (0.80, hk * 0.72)], [(1.02, hk * 0.35), (0.80, hk * 0.72), (0.40, hk)]):
            flaeche(n, dach, [f3(aus(p, w0), y1 + h0), f3(aus(q, w0), y1 + h0), f3(aus(q, w1), y1 + h1), f3(aus(p, w1), y1 + h1)], st(0.42, 0.0), f3((p + q) / 2 - m, 0.0) + UP)
    flaeche(n, dach, [f3(aus(p, 0.40), kopf) for p in P], st(0.42, 0.0), UP)


def kesselsdorfer41(h):
    """Kesselsdorfer Straße 41, grün verputztes Eckhaus mit Holzerker an der Schräge. Foto Kesselsdorfer Straße 41 DD.jpg (Commons, 2013): Straßenfront, Schräge, Westfront. Werbung weggelassen.
    Erker nach dem Grundriss im LoD2. ANNAHME: Anstrich heute wie 2013; Süd- und Ostseite, Anbau"""
    h.decke = 0.75
    T, K, D = 13.8, "PutzLaub", "PutzTanne"
    N1, N2, C = [(-2725.21, 819.29), (-2735.13, 821.21)], [(-2735.01, 820.89), (-2738.46, 821.54)], [(-2738.46, 821.54), (-2740.55, 824.51)]
    V1, V2, V3, V4 = [(-2740.55, 824.51), (-2740.25, 827.89)], [(-2739.91, 827.86), (-2739.18, 836.06)], [(-2739.65, 836.10), (-2738.95, 844.00)], [(-2738.48, 843.96), (-2738.27, 847.02)]
    ring = h.haupt["rings"][0]                    # der Erker steckt im Grundriss, die Mauer dahinter läuft gerade
    erk = [(-2738.79, 821.91), (-2740.00, 821.31), (-2740.75, 821.36), (-2741.47, 822.48), (-2741.32, 823.20), (-2740.19, 823.98)]
    ring[:] = [p for p in ring if min(math.dist(p, q) for q in erk) > 0.05]
    # Das LoD2 zieht das Dach über den Anbau im Süden. Nach DOM1 und Luftbild 2025 endet das Haus vor ihm, der Anbau ist nur 4 m hoch
    sued = {(-2738.07, 850.19): (-2738.27, 847.02), (-2731.21, 849.63): (-2731.46, 846.64), (-2734.9, 846.5): (-2735.1, 843.5)}
    neu = lambda x, z: next((b for a, b in sued.items() if math.dist(a, (x, z)) < 0.12), (x, z))          # noqa: E731
    ring[:] = [neu(*p) for p in ring]
    dach = h.haupt["roof"]
    for i in range(0, len(dach) - 2, 3):
        dach[i], dach[i + 2] = neu(dach[i], dach[i + 2])
    A = dict(sockel=0.45, sockelstoff="PutzHell", stein="Sandstein", rahmen="Fensterweiss", tuer="Fensterweiss", b=0.85, oben=T, baender=[(3.78, 0.20, 0.12), (10.42, 0.12, 0.05)], reihen=[
        dict(y=0.45, stoff=D, br=0.70, fh=1.75, gw=0.16), dict(y=3.98, stoff=K, br=0.90, fh=1.72, gw=0.18, dach="gerade"), dict(y=7.40, stoff=K, br=0.95, fh=1.68, gw=0.18, dach="gerade"), dict(y=10.54, stoff=K, br=0.96, fh=1.42, gw=0.18)])
    eck_ = {**OHNE_EG, 3: dict(doppel=True, b=0.68)}
    lad = [(1.62, 1.50, 0.55, 3.05), (3.10, 0.95, 0.15, 3.05), (4.58, 1.35, 0.55, 3.05), (6.55, 1.50, 0.55, 3.05), (7.95, 1.00, 0.15, 3.05), (9.18, 1.20, 0.55, 3.05)]
    h.front(*N1, {**A, "achsen": [e(x, je=OHNE_EG) for x in (1.68, 4.05, 6.36, 8.66)] + [laden(x, b, o, u) for x, b, u, o in lad]})
    h.front(*N2, {**A, "achsen": [e(1.88, je=eck_), laden(1.85, 2.05, 3.05, 0.65)]})
    LC = math.dist(*C)
    h.front(*C, {**A, "baender": [(3.78, 0.20, 0.12)], "achsen": [e(1.75, je={0: dict(art="laden", b=2.55, ab=1.0, bis=2.95), 1: dict(art="-"), 2: dict(art="-"), 3: dict(doppel=True, b=0.70, br=1.16, fh=1.36)})]})
    h.front(*V1, {**A, "achsen": [e(1.55, je=eck_), laden(1.55, 1.05, 3.0, 0.20)]})
    h.front(*V2, {**A, "achsen": [e(x, je=OHNE_EG) for x in (1.05, 3.65, 6.20)] + [laden(x, 1.35, 3.0, 0.50) for x in (1.05, 3.65, 6.20)]})
    tuer = {1: dict(art="balkon", bb=1.0, bt=0.2), 2: dict(art="balkon", bb=1.0, bt=0.2), 3: dict(br=0.10, fh=2.28)}
    h.front(*V3, {**A, "achsen": [e(1.30)] + [e(x, je={k: {**w, "art": "e", "br": 0.12, "fh": 2.45} if k < 3 else w for k, w in tuer.items()}) for x in (3.95, 6.55)]})
    h.front(*V4, {**A, "achsen": [e(1.55)]})

    def oben(h, s):
        n = h.netze[s]
        for z in (N1, [N2[0], C[0], V1[0], V1[1]], V2, V3, V4):
            h.traufgesims(s, z, T)
        A_ = [(-2738.27, 847.02), (-2738.07, 850.19), (-2731.21, 849.63), (-2731.46, 846.64)]      # eingeschossiger Anbau, ANNAHME: verputzt
        for f in zip(A_, A_[1:]):
            wand(n, "Putzgrau", rahmen(h, f), [(0.0, -0.6), (math.dist(*f), -0.6)], [(0.0, 4.0), (math.dist(*f), 4.0)], [], st(0.45, 0.0))
        platte(h, s, A_, 4.0, "Dachbahn")
        holzerker(h, s, erk, 4.05, 10.95, [(5.10, 7.00), (8.72, 10.40)], 11.55)
        if s < 2:
            for f, x0, x1, lo in ((N1, 0.65, 5.45, lad[:3]), (N1, 5.62, 9.95, lad[3:]), (N2, 0.62, 3.10, [(1.85, 2.05, 0.65, 3.05)]), (V2, 0.15, 1.95, [(1.05, 1.35, 0.50, 3.0)]), (V2, 2.70, 4.60, [(3.65, 1.35, 0.50, 3.0)]), (V2, 5.25, 7.15, [(6.20, 1.35, 0.50, 3.0)])):
                rahmenfeld(h, s, f, x0, x1, min(q[2] for q in lo) + 0.02, 3.28, lo)
            for f, x in ((N2, 1.88), (V1, 1.55), (V3, 1.30)):      # helle Felder zwischen 1. und 2. Obergeschoss
                h.pilaster(s, *f, [(x - 0.60, x + 0.60, 7.32, 8.15)], "PutzHell", 0.03)
        R, st_ = rahmen(h, V3), "Gittergrau"
        for y in (3.98, 7.40, 10.54):             # neuere Stahlbalkone an der Querstraße
            kiste(n, "Eisengrau", R, 2.65, 7.70, y - 0.14, y, -1.35, 0.0)
            if s < 2:
                z = [R.p(2.68, y, -0.05), R.p(2.68, y, -1.30), R.p(7.67, y, -1.30), R.p(7.67, y, -0.05)]
                for a, b in zip(z, z[1:]):
                    for dy in (0.12, 0.30, 0.48, 0.66, 0.84, 1.0):
                        n.rohr(st_, [a + UP * dy, b + UP * dy], 0.022 if dy < 1.0 else 0.03, 4, enden=False)
                for p in z + [R.p(4.35, y, -1.30), R.p(6.0, y, -1.30)]:
                    n.rohr(st_, [p, p + UP * 1.0], 0.025, 4, enden=False)
            else:
                flaeche(n, "Gitterfern", [R.p(2.68, y, -1.30), R.p(7.67, y, -1.30), R.p(7.67, y + 1.0, -1.30), R.p(2.68, y + 1.0, -1.30)], st(0.5, 0.0), R.a)
        for f, x, t in ((N1, 9.2, 3.2), (N2, 3.0, 4.2), (V2, 5.8, 4.0)):
            schornstein(h, s, f, x, t, 14.5, 16.9, 1.1, 0.6, "Schiefer")
        for f, x in ((N2, 0.06), (V2, 0.08), (V2, 8.1)):
            fallrohre(h, s, f, (x,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(0.45, 3.98, 7.40, 10.54), zutaten=[oben])


def kesselsdorfer35(h):
    """Kesselsdorfer Straße 35 (östliche Hälfte), orange verputztes Haus mit Gastwirtschaft im Sockelgeschoss. Foto Dresden, Kesselsdorfer Straße 35 (Commons, Juni 2022): Straßenfront und Ostwand mit grünen Klappläden. Wandmalerei, Ranken und Schriften weggelassen.
    Höhen nach DOM1. ANNAHME: Hofseite"""
    T, Z2, Z3, K = 11.5, 14.0, 13.7, "Putzorange"
    O, N = [(-2624.90, 811.90), (-2626.80, 801.29)], [(-2626.80, 801.29), (-2642.03, 803.91)]
    L = math.dist(*N)
    N1, N2, N3 = versetzt(N, 0.0, 4.45), versetzt(N, 4.45, 11.20, 0.06), versetzt(N, 11.20, L)
    A = dict(sockel=1.75, sockelstoff="Ladengrau", stein="PutzHell", rahmen="Fensterweiss", tuer="Holzdunkel", b=0.80, oben=T, baender=[(4.78, 0.16, 0.08)], reihen=[
        dict(y=1.75, stoff=K, br=0.78, fh=1.62, gw=0.16), dict(y=4.94, stoff=K, br=0.72, fh=1.52, gw=0.16), dict(y=8.00, stoff=K, br=0.55, fh=1.52, gw=0.16)])
    B = {**A, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.14, fh=1.12, b=0.76, gw=0.13)]}
    xo = (4.05, 7.25)
    h.front(*O, {**A, "achsen": [e(x) for x in xo]})
    h.front(*N1, {**A, "steilbis": (-99.0, 4.45), "achsen": [e(1.45), e(3.35)]})
    h.front(*N2, {**B, "steilbis": (0.0, 6.75), "oben": Z2, "achsen": [e(x) for x in (1.25, 3.38, 5.35)]})
    h.front(*N3, {**B, "steilbis": (0.0, 99.0), "oben": Z3, "achsen": [e(x) for x in (0.90, 2.92)]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [O[0], O[1], N1[1]], T, stein="PutzHell", vor_=0.38)
        h.traufgesims(s, [N2[0], N2[1]], T, stein="PutzHell", rinne=False, vor_=0.24)
        h.traufgesims(s, [N3[0], N3[1]], T, stein="PutzHell", rinne=False, vor_=0.24)
        h.traufgesims(s, N2, Z2, stein="Holzdunkel", vor_=0.45)
        h.traufgesims(s, N3, Z3, stein="Holzdunkel", vor_=0.45)
        wange(h, s, N2, 0.0, -1, T, Z2, K)
        wange(h, s, N2, 6.75, 1, Z3 - 0.2, Z2, K)
        wange(h, s, N3, L - 11.20, 1, T, Z3, K)
        for f, Z in ((N2, Z2), (N3, Z3)):
            platte(h, s, [f[0], f[1], innen(f, math.dist(*f), 1.3), innen(f, 0.0, 1.3)], Z + 0.10, "Schiefer")
        if s < 2:                                 # Klappläden der Ostwand
            for x in xo:
                h.pilaster(s, *O, [(x + a, x + a + 0.44, y, y + 1.52) for a in (-1.03, 0.59) for y in (2.55, 5.68, 8.57)], "Ladengruen", 0.05)
            R = rahmen(h, N)                      # Eingänge und Fenster der Gaststätte im dunklen Sockelgeschoss, hell eingefasst
            for x, b, y0, y1 in ((1.92, 0.85, -0.25, 1.42), (3.78, 0.95, -0.2, 1.42), (6.10, 0.85, 0.35, 1.40), (8.52, 0.70, 0.42, 1.40), (10.62, 0.85, 0.42, 1.40), (12.62, 0.60, 0.42, 1.40), (14.55, 0.60, 0.42, 1.30)):
                kiste(n, "PutzHell", R, x - b / 2 - 0.17, x + b / 2 + 0.17, y0 - 0.12, y1 + 0.16, -0.10, 0.0)
                kiste(n, "Holzdunkel" if y0 < 0 else "Fensterdunkel", R, x - b / 2, x + b / 2, y0, y1, -0.115, -0.09)
                flaeche(n, "GlasHaus", [R.p(a, y, -0.12) for a, y in ((x - b / 2 + 0.07, max(y0, 0.75) + 0.05), (x + b / 2 - 0.07, max(y0, 0.75) + 0.05), (x + b / 2 - 0.07, y1 - 0.07), (x - b / 2 + 0.07, y1 - 0.07))], (1, 0, 0.35, 0.2), R.a)
        h.gaube(s, *N1, 2.45, T + 0.22, 1.60, 1.12, t=0.05, stein="PutzHell", giebel=False, doppel=True, tief=1.5)
        for x in xo:
            h.gaube(s, *O, x, T + 0.22, 0.76, 1.12, t=0.05, stein="PutzHell", giebel=False, tief=1.5)
        fallrohre(h, s, N2, (0.06, 6.6), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, rueckreihen=(1.75, 4.94, 8.0), zutaten=[oben])


ECKEN = {k: ([k], "408_5654", fn) for k, fn in (("F3rb", kesselsdorfer50), ("CgFx", kesselsdorfer64), ("IzUZ", kesselsdorfer66), ("JgQF", kesselsdorfer55), ("Ga0B", kesselsdorfer43), ("DxYH", kesselsdorfer41), ("Ekn9", kesselsdorfer35))}
