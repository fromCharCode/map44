"""Die übrigen Häuser um den Schillerplatz: Nr. 7, 10, 12, 14, 15, Naumannstraße 7, Angelsteg 5, Hüblerstraße 1 bis 3, Loschwitzer Straße 54, 56, 58.

Achsen aus den Fotos (Frontlänge im LoD2 als Maßstab), Geschosshöhen nach der Traufe im LoD2 und dem Fassadenverhältnis im Foto. Schriften bleiben weg.
"""
import math

import numpy as np

from haus import UP, d, e, flaeche, kiste, rahmen, st
from ecken import winkel
from fotos22 import versetzt
from kessel import innen, schornstein
from nachbarn import fallrohre
from shapely.geometry import Polygon

from teile import (BAND, KRANZ, bauteil, bruestung, dachhaus, eckquader, fledermaus, ganz, gauben, glashaus, halb, kartuschen, markise, nur_eg, ohne_eg, plandach, ring, rundbau, schild, schweifgiebel, staffelglas, umriss, walm, zahnung, zwerch)
from zeile_platz import bogen_eg, grund, zaehne

G, Q = "SandsteinGelb", "QuaderGelb"
D, DQ, DW = "SandsteinDunkel", "QuaderDunkel", "WerkDunkel"         # verwitterter Elbsandstein der Hüblerstraße
HELL = "Putz#cfcabd"                              # gebrochenes Weiß
RUND = [(0.0, 0.0), (0.16, 0.10), (0.16, 0.22), (0.0, 0.26)]


def kopf(h, s, f, x, y, b=1.9, hoch=0.95, stein=G):
    """Runder Aufsatz mit Muschel über der Traufe"""
    H = halb((b / 2, 0.0), (b / 2, 0.12), (0.0, hoch, "bauch"))
    h.giebel(s, *f, ganz(x, H), stein, y=y, stein=stein, t=-0.05, dicke=0.3, kante=0.12)
    if s == 0:
        kartuschen(h, s, f, [(x, y + hoch * 0.45)], b * 0.35, hoch * 0.5, stein)


def schillerplatz7(h):
    """Schillerplatz 7 (1892/93), Eckhaus an der Loschwitzer Brücke: Achteckerker mit Kupferhelm zwischen zwei steilen Zeltdächern, je ein Schweifgiebel am Platz und zur Brücke. Fotos Schillerplatz7 dresden2.JPG und Dresden, Schillerplatz 7, 17.6.2.40-090750.jpg: beide Straßenseiten. Das LoD2 führt den verglasten Vorbau zur Brücke als hohen Bauteil, Umriss und Dach sind deshalb neu gesetzt. ANNAHME: Hofseite, Teilung des Vorbaus, Erdgeschoss dahinter"""
    T, Z, eg, og, K = 13.0, 16.9, 4.6, 8.75, "KlinkerOrange"
    X = (5471.33, -167.87)
    B = (5457.9, -190.4)
    S, N = [(5454.66, -158.02), X], [X, B]
    LS, LN = math.dist(*S), math.dist(*N)
    A = grund(K, T, eg, og, rahmen_="Fensterweiss", b=1.05, fh1=2.1, fh2=2.1)
    A4 = {**A, "oben": Z, "steilbis": False, "reihen": [*A["reihen"], dict(y=T - 0.15, stoff=K, br=0.75, fh=1.85, gw=0.16)]}
    F1, F2, F3 = versetzt(S, 0.0, 6.3, 0.12), versetzt(S, 6.3, 12.7), versetzt(S, 12.7, LS, 0.12)
    g1 = {0: dict(art="tuer", b=1.7, bis=3.6, form="rund"), 1: dict(art="balkon", drilling=True, b=1.0, b2=0.75, bb=4.2, bt=1.15), 2: dict(art="balkon", drilling=True, b=1.0, b2=0.75, bb=3.7, bt=0.95)}
    h.front(*F1, {**A, "steilbis": False, "achsen": [e(3.15, je=g1), nur_eg(1.15, b=1.5, bis=3.4), nur_eg(5.15, b=1.5, bis=3.4)]})
    h.front(*F2, {**A, "steilbis": (-6.3, 6.4), "achsen": [ohne_eg(1.9), ohne_eg(4.4), nur_eg(1.7, b=2.4, bis=3.4), nur_eg(4.75, b=2.4, bis=3.4)]})
    h.front(*F3, {**A4, "achsen": [ohne_eg(2.35, b=1.25), nur_eg(2.35, b=2.4, bis=3.4)]})
    N1, N2, N3, N4 = versetzt(N, 0.0, 6.5, 0.12), versetzt(N, 6.5, 11.8), versetzt(N, 11.8, 21.6, 1.3), versetzt(N, 21.6, LN)
    blk = lambda bb: dict(art="balkon", bb=bb, bt=1.05, b=1.25)                                        # noqa: E731
    h.front(*N1, {**A4, "achsen": [e(4.1, b=1.25, je={0: dict(ab=0.9, bis=3.1), 1: dict(), 2: blk(2.7), 3: blk(2.4)})]})
    h.front(*N2, {**A, "steilbis": (0.0, LN - 6.5), "achsen": [e(1.4), e(3.7)]})
    bog = dict(art="loggia", bb=1.9, b=1.0, bis=3.1, bogen="rund", platte=0)
    h.front(*N3, {**A, "steilbis": False, "achsen": [e(1.1, je={0: dict(b=0.8), 1: bog, 2: dict(b=1.3)}), e(4.3, b=0.9), e(6.0, je={2: dict(b=0.95)}), e(7.8, b=0.9)]})
    h.front(*N4, {**A, "steilbis": False, "achsen": [e(2.3, je={1: dict(art="loggia", bb=2.0, b=0.9, bis=3.1, bogen="rund", platte=2.7, bt=0.9), 2: dict(art="loggia", bb=2.0, b=0.9, bis=3.1, bogen="rund", platte=2.7, bt=0.9)})]})

    def giebel(h, s, f, c, w):
        H = halb((w, 0.0), (w, 0.9), (w - 0.25, 1.35), (w - 1.35, 2.5, "hohl"), (w - 1.45, 3.0), (1.05, 4.7, "hohl"), (0.62, 5.0), (0.62, 5.35), (0.0, 6.0, "bauch"))
        schweifgiebel(h, s, f, c, H, K, [(c - 0.95, 0.85, T + 0.55, T + 2.2), (c, 0.95, T + 0.05, T + 2.2), (c + 0.95, 0.85, T + 0.55, T + 2.2), (c, 0.8, T + 3.2, T + 4.0, "auge")], kopf=4.95, first=(c, 4.3), tiefe=6.5, stein=G, rahmen_="Fensterweiss", rollen=[(w - 0.45, 1.45, 0.42), (1.35, 4.0, 0.32)], kappe=((c, 5.95, "kugel"),))

    def oben(h, s):
        n = h.netze[s]
        for f in (F2, N2, N4):
            h.traufgesims(s, f, T, stein=G)
        for f in (F1, N3):
            h.traufgesims(s, f, T, stein=G, rinne=False, vor_=0.22)
        giebel(h, s, F1, 3.15, 3.0)
        giebel(h, s, N3, 5.6, 3.6)
        R3 = rahmen(h, N3)                        # Seitenwände des vorspringenden Risalits
        for x, vz in ((0.0, -1), (9.8, 1)):
            flaeche(n, K, [R3.p(x, eg, 0.0), R3.p(x, T, 0.0), R3.p(x, T, 1.3), R3.p(x, eg, 1.3)], st(0.38), R3.u * vz)
            flaeche(n, Q, [R3.p(x, -0.6, 0.0), R3.p(x, eg, 0.0), R3.p(x, eg, 1.3), R3.p(x, -0.6, 1.3)], st(0.38), R3.u * vz)
        kiste(n, G, R3, 0.0, 2.2, T - 0.2, T, -0.25, 1.3)          # Altan über dem Eingangsfeld
        from haus import gitter
        gitter(n, R3, 0.0, 2.2, T, 0.2, "Gusseisen", s)
        for f, L, a, b in ((F3, LS - 12.7, 0.0, 4.9), (N1, 6.5, 1.6, 6.5)):
            h.traufgesims(s, f, Z, stein=G, vor_=0.34)
            zwerch(h, s, f, a, b, T, Z, K, tief=4.6, dach="Ziegeldach", anstieg=0.1)
            P = [innen(f, a, 0.0), innen(f, b, 0.0), innen(f, b, 4.9), innen(f, a, 4.9)]
            h.zelt(s, P, Z + 0.05, 6.9, "Ziegeldach", 0.35)
            m = innen(f, (a + b) / 2, 2.45)
            h.helm(s, m, Z + 6.6, [(0.20, 0.0), (0.05, 0.75)], 8, 0.0, "Kupfergruen", False, 0.35)
            kopf(h, s, f, 2.35 if f is F3 else 4.1, Z, 2.0, 1.1)
        dachhaus(h, s, N2, 1.6, 2.0, T + 0.3, 1.7, "spitz", [(0.0, 1.25, 0.3, 1.7)], G, "Ziegeldach", 0.12, 2.2)
        gauben(h, s, N2, T, [3.55, 4.75], G, "Ziegeldach", kopf="spitz", hoch=1.35, b=0.72)
        gauben(h, s, F2, T, [1.9, 3.3], G, "Ziegeldach", kopf="spitz", hoch=1.35, b=0.72)
        gauben(h, s, N4, T, [2.3], G, "Ziegeldach", kopf="spitz", hoch=1.35, b=0.8)
        for f, x, vz in ((F1, 0.0, 1), (F1, 6.3, -1), (N3, 0.0, 1), (N3, 9.8, -1), (N4, LN - 21.6, -1), (N1, 6.5, -1), (F3, 0.0, 1)):
            eckquader(h, s, f, x, vz, eg, (Z if f in (N1, F3) else T) - 0.65, G)
        zaehne(h, s, F2, (1.9, 4.4), eg, og, 1.05, 0.95, 0.80, 2.1, 2.1)
        zaehne(h, s, N2, (1.4, 3.7), eg, og, 1.05, 0.95, 0.80, 2.1, 2.1)
        # Achteckerker: Werkstein unten und an den Kanten, Klinker dazwischen, Dreiecksgiebel am Kranz, Kupferhelm mit offener Laterne
        c, r, w = (5470.45, -168.12), 1.78, 104.0
        rundbau(h, s, c, 1.25, -0.6, eg, Q, [(w, 0.98, 0.15, 3.0, "rund")], 8, w, (w - 95, w + 95), None, "Holzrot")
        h.helm(s, c, eg - 1.5, [(1.0, 0.0), (1.25, 0.4), (1.62, 1.0), (1.92, 1.25), (1.92, 1.55)], 8, -w, G, False)
        az = [w + k * 45 for k in (-2, -1, 0, 1, 2)]
        for y0, y1, stoff in ((eg, og - 0.1, G), (og - 0.1, og + 0.75, K), (og + 0.75, T - 0.3, G), (T - 0.3, T + 0.6, K), (T + 0.6, Z + 0.2, G)):
            fen = [(q, 0.78, a, b) for q in az for a, b in ((eg + 0.85, eg + 3.0), (og + 0.85, og + 2.95), (T + 0.65, T + 2.65)) if y0 <= a and b <= y1]
            rundbau(h, s, c, r, y0, y1, stoff, fen, 8, w, None, None, "Fensterweiss", 0.12)
        for y in (og - 0.2, og + 0.62, T - 0.4, T + 0.42):
            ring(h, s, c, r, y, BAND, 8, w, G)
        ring(h, s, c, r, Z - 0.05, [(0.0, 0.0), (0.18, 0.12), (0.26, 0.30), (0.0, 0.36)], 8, w, G)
        if s < 2:                                 # Dreiecksgiebel auf jeder Seite
            hb = r * math.tan(math.pi / 8)
            for q in az:
                a = np.array([math.sin(math.radians(q)), -math.cos(math.radians(q))])
                u = np.array([a[1], -a[0]])
                p = np.asarray(c) + a * (r + 0.1)
                h.giebel(s, tuple(p - u * hb), tuple(p + u * hb), [(0.0, 0.0), (hb, 0.95), (2 * hb, 0.0)], G, y=Z + 0.25, stein=G, dicke=0.3, kante=0.12)
        h.helm(s, c, Z + 0.3, [(1.80, 0.0), (1.86, 0.5), (1.66, 1.1), (1.15, 1.65), (0.98, 1.95)], 8, -w, "Schiefer", False)
        h.helm(s, c, Z + 2.2, [(0.98, 0.0), (0.62, 1.9), (0.48, 3.3), (0.62, 3.4), (0.62, 3.55)], 8, -w, "Kupfergruen", False)
        h.helm(s, c, Z + 5.7, [(0.34, 0.0), (0.34, 1.35)], 8, -w, "Eisengrau", False)
        if s < 2:
            for q in range(8):
                a = math.radians(w + 22.5 + q * 45)
                p = h.lokal((c[0] + 0.48 * math.sin(a), c[1] - 0.48 * math.cos(a)))
                n.rohr("Kupfergruen", [(p[0], Z + 5.7, p[1]), (p[0], Z + 7.05, p[1])], 0.07, 4, enden=False)
        h.helm(s, c, Z + 7.0, [(0.66, 0.0), (0.66, 0.15), (0.50, 0.3), (0.50, 0.8), (0.36, 1.1), (0.10, 1.35), (0.05, 3.2)], 8, -w, "Kupfergruen", False, 0.9)
        schild(h, s, F2, 0.3, 6.0, 3.7, 0.5)
        schild(h, s, F3, 0.4, 4.6, 3.7, 0.5)
        schild(h, s, N1, 2.4, 5.8, 3.7, 0.5)
        glashaus(h, s, N, 7.2, 24.0, 7.8, 2.9, 4.1)
        schornstein(h, s, S, 5.2, 8.0, 17.0, 21.5, 1.4, 0.6)
        schornstein(h, s, N, 18.0, 9.0, 17.0, 21.5, 1.4, 0.6)
        fallrohre(h, s, F2, (0.12, 6.28), T)
        fallrohre(h, s, N2, (0.12,), T)
    h.teile = [b for b in h.teile if b is h.haupt]                  # der Vorbau ist ein eigenes Bauteil (glashaus)
    plandach(h, [S[0], X, *N2, *N3, *N4[:1], B, (5446.18, -183.85), (5450.86, -175.60), (5446.07, -172.85)], 17.3)
    return dict(traufe=T, dach="Ziegeldach", mansardstoff="Ziegeldach", steigung=1.7, rueckwand="KlinkerOrange", flachstoff="Schiefer", rueckreihen=(0.8, 5.4, 9.5), zutaten=[oben])


def naumann7(h):
    """Naumannstraße 7 (1892), fünf Achsen Sandstein, Balkon auf Konsolen über der Mitte. Foto 2022113029 Naumannstrasse 7 Zentralperspektive 2022.jpg: ganze Straßenfront. ANNAHME: Hofseite"""
    T, eg, og = 12.75, 5.05, 8.9
    F = [(5326.98, -114.06), (5338.61, -110.60)]
    L = math.dist(*F)
    A = grund(G, T, eg, og, rahmen_="Fensterweiss", b=1.02, fh1=2.0, fh2=1.95, br1=0.80, br2=0.75)
    xs = (1.25, 3.57, 5.98, 8.30, 10.60)
    ach = [ohne_eg(x, {1: dict(dach="dreieck", brust_="gefuellt")}) for x in xs if x != 5.98]
    ach += [e(5.98, je={0: dict(art="tuer", b=1.45, bis=3.55, form="rund"), 1: dict(art="balkon", b=1.05, bb=2.3, bt=0.35, dach="dreieck"), 2: dict(art="balkon", b=1.05, bb=2.5, bt=1.25)})]
    ach += [nur_eg(1.95, b=2.5, bis=3.75, rahmen="Holzrot"), nur_eg(4.15, "tuer", 0.95, 3.5, ab=0.1, tuerglas=True), nur_eg(7.85, b=1.0, bis=3.6), nur_eg(10.0, b=2.7, bis=3.75)]
    h.front(*F, {**A, "achsen": ach})

    def oben(h, s):
        h.traufgesims(s, F, T, stein=G, hoch=0.8)
        if s == 0:                                # Zahnschnitt
            R = rahmen(h, F)
            for i in range(int(L / 0.42)):
                kiste(h.netze[s], G, R, 0.12 + i * 0.42, 0.30 + i * 0.42, T - 0.50, T - 0.30, -0.26, 0.0)
        gauben(h, s, F, T, [(1.55, 2), 3.65, 5.98, 8.3, (10.55, 2)], G, "Schiefer", kopf="gerade", hoch=1.4, b=0.82, ab=0.3)
        for x in (5.98 - 0.85, 5.98 + 0.85):      # Konsolen des Balkons neben der Haustür
            kiste(h.netze[s], G, rahmen(h, F), x - 0.18, x + 0.18, eg - 1.0, eg - 0.2, -0.45, 0.0)
        schild(h, s, F, 0.65, 3.25, 3.85, 0.42)
        schornstein(h, s, F, 2.0, 5.5, 15.5, 19.3, 1.2, 0.55)
        fallrohre(h, s, F, (0.10, L - 0.10), T)
    return dict(traufe=T, dach="Schiefer", mansardstoff="Schiefer", steigung=3.4, brandstoff="Putz#8b857a", rueckwand="Putz", rueckreihen=(0.8, 5.4, 9.4), zutaten=[oben])


def angelsteg5(h):
    """Angelsteg 5 (1890er), Eckhaus zur Naumannstraße mit Zwiebelhaube, Sandstein an Ecke und Risaliten, dazwischen Putz. Fotos Angelsteg 5.jpg und Dresden, Angelsteg 5, 17.6.2.40-090742.jpg: beide Straßenseiten. ANNAHME: Hofseite, verdeckte Fenster links im Erdgeschoss"""
    T, Z, eg, og, P = 12.0, 15.35, 4.5, 8.35, "Putzcreme"
    N, C, S = [(5329.02, -138.95), (5312.45, -123.08)], [(5312.45, -123.08), (5313.03, -119.84)], [(5313.03, -119.84), (5326.98, -114.06)]
    LN, LS, LC = math.dist(*N), math.dist(*S), math.dist(*C)
    A = grund(P, T, eg, og, rahmen_="Fensterweiss", b=1.02, fh1=1.95, fh2=1.8, br1=0.8, br2=0.8)
    R4 = {**A, "oben": Z, "steilbis": False, "reihen": [A["reihen"][0], *[{**r, "stoff": G} for r in A["reihen"][1:]], dict(y=T, stoff=G, br=0.7, fh=1.6, gw=0.16)]}
    a = LN - 6.4
    N0, N1, N2 = versetzt(N, 0.0, 3.6, 0.15), versetzt(N, 3.6, a), versetzt(N, a, LN, 0.15)
    h.front(*N0, {**A, "steilbis": (0.0, LN), "achsen": [e(1.8, doppel=True, b=0.85, je={1: dict(dach="segment")})]})
    h.front(*N1, {**A, "steilbis": (0.0, a - 3.6), "achsen": [e(1.6, je={1: dict(dach="gerade")}), e(4.4, doppel=True, b=0.85, je={1: dict(dach="gerade")}), e(7.6, doppel=True, b=0.85, je={0: dict(art="tuer", b=1.4, bis=3.4, form="rund", doppel=False), 1: dict(dach="gerade")}), e(10.9, je={1: dict(dach="gerade")})]})
    h.front(*N2, {**R4, "achsen": [e(1.6, b=1.0, je={1: dict(dach="gerade")}), e(4.3, doppel=True, b=0.95, je={1: dict(dach="segment")})]})
    blk = dict(art="balkon", bb=LC - 0.1, bt=1.0, b=1.15)
    h.front(*C, {**R4, "achsen": [e(LC / 2, je={0: dict(art="tuer", b=1.5, bis=3.5, form="korb", tuerglas=True), 1: {**blk, "dach": "dreieck"}, 2: blk, 3: dict(b=1.1)})]})
    S1, S2, S3 = versetzt(S, 0.0, 4.0, 0.15), versetzt(S, 4.0, 11.6), versetzt(S, 11.6, LS, 0.15)
    h.front(*S1, {**R4, "achsen": [ohne_eg(2.2, {1: dict(dach="segment")}, doppel=True, b=0.95), nur_eg(2.1, b=2.6, bis=3.5)]})
    h.front(*S2, {**A, "steilbis": (0.0, 7.6), "achsen": [ohne_eg(x, {1: dict(dach="dreieck")}) for x in (1.3, 3.8, 6.3)] + [nur_eg(1.5, b=2.3, bis=3.5), nur_eg(3.8, "tuer", 1.2, 3.4, ab=0.1), nur_eg(6.1, b=2.3, bis=3.5)]})
    h.front(*S3, {**A, "steilbis": (0.0, 9.0), "reihen": [A["reihen"][0], *[{**r, "stoff": G} for r in A["reihen"][1:]]], "achsen": [ohne_eg(1.75, {1: dict(art="balkon", bb=2.6, bt=0.9, dach="dreieck"), 2: dict(art="balkon", bb=2.4, bt=0.9)}, b=1.15), nur_eg(1.75, b=2.4, bis=3.5)]})

    def oben(h, s):
        n = h.netze[s]
        for f in (N0, N1, S2, S3):
            h.traufgesims(s, f, T, stein=G)
        h.traufgesims(s, [N2[0], N2[1], C[0], C[1], S1[0], S1[1]], Z, stein=G)
        for f in (N2, C, S1):
            h.pilaster(s, *f, [(0.0, math.dist(*f), T - 0.25, T)], G, 0.12)
        ruecken = [N2[0], N2[1], C[0], C[1], S1[0], S1[1], innen(S1, 4.0, 5.2), innen(N2, 0.0, 5.2)]
        for f, x in ((N2, 0.0), (S1, 4.0)):
            R = rahmen(h, f)
            flaeche(n, G, [R.p(x, T, 0.0), R.p(x, Z, 0.0), R.p(x, Z, 5.2), R.p(x, T, 5.2)], st(0.4), R.u * (-1 if x == 0.0 else 1))
        h.zelt(s, ruecken, Z + 0.05, 1.9, "Schiefer", 0.3, spitze=(5316.6, -122.3))
        # Der Ostflügel endet mit flachem Dach auf Traufhöhe: Giebelwand des Haupthauses darüber und Rückseite der Dachschräge, die an der Straße bis zur Hausecke ausläuft
        R, g = rahmen(h, N), 7.47
        flaeche(n, "Putzcreme", [R.p(g, y, t) for t, y in ((0.0, T - 0.3), (0.0, T), (1.59, 16.13), (4.1, 17.6), (8.2, 15.17), (8.2, T - 0.3))], st(0.45, 1.0), -R.u)
        A_, B_, C_, D_ = (4.67, 13.1, 0.28), (g, 16.11, 1.6), (g, T + 0.03, 5.0), (4.67, T + 0.03, 1.6)
        for w in (((0.0, T, -0.15), A_, D_), (A_, B_, C_), (A_, C_, D_)):
            flaeche(n, "Schiefer", [R.p(*x) for x in w], st(0.42, 1.0), UP)
        if s < 2:                                 # Rückwand des ersten Dachhauses, hinter dem die Hofseite des Daches tiefer liegt
            flaeche(n, "Schiefer", [R.p(x, y, 1.6) for x, y in ((0.72, T), (2.88, T), (2.88, T + 1.9), (0.72, T + 1.9))], st(0.42, 1.0), -R.a)
        for f, x, vz in ((N0, 0.0, -1), (S3, math.dist(*S3), 1)):         # Stirn der vorgezogenen Fronten an den Hausenden
            R = rahmen(h, f)
            flaeche(n, "Putzcreme", [R.p(x, -0.5, 0.0), R.p(x, -0.5, 0.3), R.p(x, T, 0.3), R.p(x, T, 0.0)], st(0.45), R.u * vz)
        for f, xs in ((N0, [(1.8, 2)]), (N1, [1.5, (4.4, 2), (7.6, 2), 10.9]), (S2, [1.3, 3.8, 6.3]), (S3, [(1.75, 2)])):
            gauben(h, s, f, T, xs, G, "Schiefer", kopf="gerade", hoch=1.35, b=0.8, ab=0.3)
        # Zwiebelhaube mit Laterne und Kugeln
        c, w = (5314.35, -121.75), winkel(C)
        h.helm(s, c, Z + 0.05, [(1.75, 0.0), (1.55, 0.35), (1.35, 0.9), (1.55, 1.15), (1.95, 1.75), (1.85, 2.3), (1.35, 2.85), (0.80, 3.4), (0.48, 4.1), (0.40, 4.6)], 8, w, "Schiefer", False)
        h.helm(s, c, Z + 4.6, [(0.55, 0.0), (0.55, 0.15), (0.32, 0.2), (0.32, 1.1), (0.55, 1.15), (0.50, 1.35), (0.22, 1.75), (0.08, 2.1), (0.05, 3.4)], 8, w, "Schiefer", False, 1.1)
        for y, r in ((7.2, 0.17), (8.2, 0.13)):
            h.helm(s, c, Z + y, [(0.02, -r), (r * 0.8, -r * 0.6), (r, 0.0), (r * 0.8, r * 0.6), (0.02, r)], 6, w, "Goldkugel", False)
        for f, x, vz in ((N2, 0.0, 1), (S1, 4.0, -1), (S3, LS - 11.6, -1), (N0, 0.0, 1), (N0, 3.6, -1), (S3, 0.0, 1)):
            eckquader(h, s, f, x, vz, eg, (Z if f in (N2, S1) else T) - 0.65, G)
        from haus import gitter                   # Vorgarten zum Angelsteg
        R = rahmen(h, N)
        for u, o in ((-0.5, 0.35),):
            kiste(n, "Sockelstein", R, 0.0, LN - 1.0, u, o, -3.1, -2.85)
        gitter(n, R, 0.0, LN - 1.0, 0.35, 3.0, "Gusseisen", s, 1.0)
        fallrohre(h, s, N1, (0.1, a - 3.7), T)
        fallrohre(h, s, S2, (0.1, 7.5), T)
    return dict(traufe=T, dach="Schiefer", mansardstoff="Schiefer", steigung=2.6, rueckwand="Putzcreme", rueckreihen=(0.8, 5.2, 9.1), zutaten=[oben])


def anker(h, s, f, c, w, y, stein, stoff, fenster=(), hoch=2.6, first=2.2, rahmen_="Fensterweiss", tiefe=4.0, dach=None):
    """Kleiner Volutengiebel über der Traufe: w halbe Breite"""
    H = halb((w, 0.0), (w, 0.35), (w * 0.62, hoch * 0.55, "hohl"), (w * 0.55, hoch * 0.62), (0.0, hoch, "bauch"))
    schweifgiebel(h, s, f, c, H, stoff, fenster, y=y, first=(c, first), tiefe=tiefe, stein=stein, rahmen_=rahmen_, rollen=[(w * 0.86, 0.55, 0.26)], kappe=((c, hoch - 0.05, "kugel"),))


def pfosten(h, s, f, xs, y, stein, hoch=0.9):
    """Brüstungspfosten mit Deckplatte auf dem Kranzgesims"""
    if s < 2:
        R = rahmen(h, f)
        for x in xs:
            kiste(h.netze[s], stein, R, x - 0.2, x + 0.2, y, y + hoch, -0.2, 0.2)
            kiste(h.netze[s], stein, R, x - 0.26, x + 0.26, y + hoch, y + hoch + 0.12, -0.26, 0.26)


def dunkel(T, eg, og, **mehr):
    A = grund(D, T, eg, og, rahmen_="Fensterweiss", b=1.0, fh1=2.05, fh2=2.0, br1=0.8, br2=0.8)
    A["stein"] = "SandsteinGelb" if mehr.pop("hell", False) else D
    A["reihen"] = [{**A["reihen"][0], "stoff": DQ}, *({**r, "stoff": DW} for r in A["reihen"][1:])]
    return {**A, **mehr}


def eckerker(h, s, c, w, r, y0, y1, reihen, stein, hoch=2.7, kupfer="Kupfergruen", b=0.6, seiten=8):
    """Vieleckiger Erker auf Kragstein mit geschweifter Kupferhaube. w: Azimut der Mittelseite, reihen: [(Sohle, Sturz)]"""
    h.helm(s, c, y0 - 1.5, [(0.12, 0.0), (r * 0.45, 0.45), (r * 0.85, 1.05), (r + 0.14, 1.35), (r + 0.14, 1.55)], seiten, -w, stein, False)
    az = [w + k * 360.0 / seiten for k in (-2, -1, 0, 1, 2)]
    rundbau(h, s, c, r, y0, y1, stein, [(q, b, *z) for q in az for z in reihen], seiten, w, None, None, "Fensterweiss", 0.1)
    for a, _ in reihen[1:]:
        ring(h, s, c, r, a - 0.75, BAND, seiten, w, stein)
    ring(h, s, c, r, y1 - 0.05, RUND, seiten, w, stein)
    h.helm(s, c, y1 + 0.18, [(r + 0.16, 0.0), (r + 0.20, hoch * 0.13), (r * 0.98, hoch * 0.33), (r * 0.62, hoch * 0.52), (r * 0.26, hoch * 0.66), (0.06, hoch)], seiten, -w, kupfer, False, 0.9)


def huebler1(h):
    """Hüblerstraße 1 (1898/99), Eckhaus am Schillerplatz, verwitterter Sandstein, zwei Eckerker unter Kupferhauben, Dachreiter. Fotos Hüblerstraße 1 08-2012.jpg (Hüblerstraße), Dresden, Schillerplatz 15, 17.6.2.40-090752.jpg und Schillerplatz 15 08-2012.jpg (Platzseite). ANNAHME: Hofseite, Einzelheiten der kurzen Nordseite"""
    T, eg, og = 12.9, 4.5, 8.65
    F, N, O = [(5360.20, -83.25), (5341.49, -71.23)], [(5366.29, -83.18), (5361.81, -83.64)], [(5376.69, -75.73), (5368.06, -82.45)]
    L, LO, LNo = math.dist(*F), math.dist(*O), math.dist(*N)
    A = dunkel(T, eg, og)
    F1, F2, F3 = versetzt(F, 0.0, 10.75), versetzt(F, 10.75, 14.1, 1.05), versetzt(F, 14.1, L)
    stein, eisen = dict(art="balkon", bb=2.5, bt=1.0, brust="baluster"), dict(art="balkon", bb=2.5, bt=1.0)
    h.front(*F1, {**A, "steilbis": (0.0, L), "achsen": [ohne_eg(2.2), ohne_eg(5.1, doppel=True, b=0.85), ohne_eg(9.2, {1: stein, 2: eisen}, b=1.1), nur_eg(2.2, b=2.6, bis=3.5), nur_eg(5.6, b=2.6, bis=3.5), nur_eg(9.0, "tuer", 1.4, 3.4, ab=0.1)]})
    h.front(*F2, {**A, "steilbis": False, "achsen": [ohne_eg(1.67, {1: dict(form="rund", b=1.15), 2: dict(form="rund", b=1.15)}), nur_eg(1.67, b=1.9, bis=3.1, form="rund")]})
    h.front(*F3, {**A, "steilbis": False, "achsen": [ohne_eg(1.6, {1: stein, 2: stein}, b=1.1), ohne_eg(3.7), ohne_eg(6.2, doppel=True, b=0.85), nur_eg(2.1, b=2.7, bis=3.5), nur_eg(5.9, b=2.2, bis=3.7, form="korb")]})
    for f in ([N[1], F[0]], [O[1], N[0]]):            # Wandstücke unter den Eckerkern
        h.front(*f, {**A, "steilbis": False, "achsen": []})
    h.front(*N, {**A, "steilbis": (0.0, LNo), "achsen": [ohne_eg(LNo / 2, {1: stein, 2: dict(form="rund")}, b=1.3), nur_eg(LNo / 2, "tuer", 1.6, 3.6, form="rund", tuerglas=True)]})
    h.front(*O, {**A, "steilbis": (0.0, LO), "achsen": [ohne_eg(1.7), ohne_eg(4.6, {1: dict(art="balkon", bb=3.2, bt=1.05, doppel=True, b=0.95), 2: dict(art="balkon", bb=3.2, bt=1.05, doppel=True, b=0.95, brust="baluster")}), ohne_eg(8.4, doppel=True, b=0.85), nur_eg(2.0, b=2.8, bis=3.5), nur_eg(5.4, b=2.6, bis=3.5), nur_eg(8.8, b=2.6, bis=3.5)]})

    def oben(h, s):
        n = h.netze[s]
        for f in (F1, F3, N, O):
            h.traufgesims(s, f, T, stein=D)
        h.traufgesims(s, [F1[1], F2[0], F2[1], F3[0]], T, stein=D, rinne=False)
        R = rahmen(h, F2)
        flaeche(n, "Kupfergruen", [R.p(0.0, T + 0.05, 0.0), R.p(3.35, T + 0.05, 0.0), R.p(3.35, T + 0.4, 1.3), R.p(0.0, T + 0.4, 1.3)], st(0.4), UP)
        for f, w, y0, y1 in ((F1, 10.6, T, 0), (F3, L - 14.1, T, 0), (O, LO, T, 0)):
            pfosten(h, s, f, [0.4 + i * 2.05 for i in range(int(w / 2.05) + 1) if 0.4 + i * 2.05 < w - 0.1], T + 0.05, D)
        R1 = rahmen(h, F1)
        gauben(h, s, F1, T, [(5.1, 2), 7.5], D, "Ziegeldach", kopf="gerade", hoch=1.6, b=0.85, ab=0.35)
        gauben(h, s, F3, T, [1.4, (4.2, 2), (6.9, 2)], D, "Ziegeldach", kopf="gerade", hoch=1.6, b=0.85, ab=0.35)
        gauben(h, s, O, T, [(2.0, 2), (8.6, 2)], D, "Ziegeldach", kopf="gerade", hoch=1.6, b=0.85, ab=0.35)
        anker(h, s, F1, 2.6, 1.35, T, D, D, [(2.6, 0.9, T + 0.5, T + 1.7)], 2.7)
        anker(h, s, F, 12.4, 1.75, T, D, D, [(12.4 - 0.5, 0.75, T + 0.6, T + 2.1), (12.4 + 0.5, 0.75, T + 0.6, T + 2.1)], 3.4, 2.9)
        anker(h, s, N, LNo / 2, 1.7, T, D, D, [(LNo / 2, 1.0, T + 0.6, T + 2.1, "rund")], 3.6, 3.0)
        anker(h, s, O, 5.0, 1.7, T, D, D, [(4.5, 0.75, T + 0.6, T + 2.1), (5.5, 0.75, T + 0.6, T + 2.1)], 3.4, 2.9)
        for c, w in (((5361.0, -83.75), 345.0), ((5367.15, -83.2), 20.0)):
            eckerker(h, s, c, w, 1.02, eg + 0.1, T + 2.3, [(eg + 0.9, eg + 2.8), (og + 0.8, og + 2.75), (T + 0.55, T + 1.95)], D)
        # Zeltdach über der Ecke und Dachreiter mit offener Laterne
        c = (5363.9, -79.6)
        P = [(5361.4, -82.0), (5366.6, -81.5), (5368.2, -77.4), (5359.9, -78.2)]
        h.zelt(s, P[::-1], T + 2.9, 3.4, "Ziegeldach", 0.1)
        h.helm(s, c, T + 5.2, [(0.72, 0.0), (0.72, 1.5), (0.95, 1.6), (0.95, 1.75)], 8, 0.0, "Kupfergruen", False)
        h.helm(s, c, T + 6.95, [(0.5, 0.0), (0.5, 0.95)], 8, 0.0, "Eisengrau", False)
        if s < 2:
            for q in range(8):
                a = math.radians(22.5 + q * 45)
                p = h.lokal((c[0] + 0.72 * math.cos(a), c[1] + 0.72 * math.sin(a)))
                n.rohr("Kupfergruen", [(p[0], T + 6.95, p[1]), (p[0], T + 7.9, p[1])], 0.09, 4, enden=False)
        h.helm(s, c, T + 7.85, [(1.05, 0.0), (1.05, 0.15), (0.86, 0.5), (0.42, 0.95), (0.14, 1.4), (0.05, 3.2)], 8, 0.0, "Kupfergruen", False, 1.0)
        schild(h, s, F1, 0.9, 7.2, 3.72, 0.5)
        schild(h, s, O, 0.5, LO - 0.5, 3.72, 0.5, "Ladengrau")
        schornstein(h, s, F, 7.0, 6.5, 15.5, 18.6, 1.3, 0.6)
        fallrohre(h, s, F3, (L - 14.2,), T)
        fallrohre(h, s, F1, (6.7,), T)
    glatt = [(5349.90, -58.44), (5356.80, -63.02), (5359.0, -62.8), (5360.6, -64.51), (5359.87, -65.81), (5364.02, -68.78), (5368.00, -65.37)]
    plandach(h, [F1[0], F1[1], F2[0], F2[1], F3[0], F3[1], *glatt, O[0], O[1], N[0], N[1]], 16.2)
    return dict(traufe=T, dach="Ziegeldach", flachstoff="Glatt#64655f", mansardstoff="Ziegeldach", steigung=2.4, rueckwand=HELL, rueckreihen=(0.8, 5.3, 9.4, 13.3), zutaten=[oben])


def huebler3(h):
    """Hüblerstraße 3 (1898/99), großer Volutengiebel mit Muschelfeldern, vieleckiger Erker, Balkonachsen an beiden Enden. Foto Hüblerstraße 3 08-2012.jpg: ganze Straßenfront schräg. ANNAHME: Hofseite, Ladenteilung hinter den Autos"""
    T, eg, og = 12.65, 4.4, 8.45
    F = [(5341.49, -71.23), (5329.03, -63.19)]
    L = math.dist(*F)
    A = dunkel(T, eg, og)
    ei, sr = dict(art="balkon", bb=3.1, bt=1.05, doppel=True, b=0.95), dict(art="balkon", bb=2.7, bt=1.0, doppel=True, b=0.95, brust="baluster")
    h.front(*F, {**A, "steilbis": (0.0, L), "achsen": [ohne_eg(2.2, {1: sr, 2: ei}), ohne_eg(5.0, b=0.9), ohne_eg(9.8, b=0.9), ohne_eg(12.6, {1: ei, 2: ei}), nur_eg(1.4, "tuer", 1.1, 3.4, ab=0.1, tuerglas=True), nur_eg(3.6, b=2.4, bis=3.5), nur_eg(7.4, "tuer", 1.5, 3.3, ab=0.1, form="rund"), nur_eg(5.75, b=1.1, bis=3.4), nur_eg(11.8, b=4.4, bis=3.6)]})

    def oben(h, s):
        h.traufgesims(s, F, T, stein=D)
        c = 7.4
        W = 3.9
        H = halb((W, 0.0), (W, 2.3), (W - 0.1, 2.5), (W - 1.3, 4.1, "bauch"), (W - 1.45, 4.3), (W - 1.45, 4.6), (0.85, 6.3, "bauch"), (0.42, 6.5), (0.42, 7.2), (0.0, 7.2))
        schweifgiebel(h, s, F, c, H, DW, [(c + q, 0.8, T + 0.5, T + 2.0) for q in (-2.7, -1.0, 1.0, 2.7)] + [(c - 0.5, 0.75, T + 2.9, T + 4.2), (c + 0.5, 0.75, T + 2.9, T + 4.2)], first=(c, 4.6), tiefe=7.0, stein=D, baender=[(2.35, W), (4.45, W - 1.4)], rollen=[(W - 0.5, 2.6, 0.5), (1.6, 4.9, 0.45)], kappe=((c, 7.15, "kugel"),))
        if s < 2:                                 # Muschelfelder: strahlenförmige Rippen in den Viertelkreisen
            from haus import leiste
            R = rahmen(h, F)
            for vz in (-1, 1):
                for q in ((0.35, 0.75), (0.9, 0.95), (1.25, 0.75)) if s == 0 else ():
                    a = math.pi / 2 * q[0] / 1.6
                    x0, y0 = c + vz * (W - 1.45), T + 2.55
                    p1, p2 = (x0, y0), (x0 + vz * 1.15 * math.cos(a), y0 + 1.35 * math.sin(a))
                    leiste(h.netze[s], D, R, *((p1, p2) if vz > 0 else (p2, p1)), 0.12, 0.0, 0.07, f=st(0.5, 0.0))
        for x in (1.6, 13.2):
            gauben(h, s, F, T, [(x, 1, "bogen")], D, "Ziegeldach", hoch=1.6, b=1.05, ab=0.35)
        pfosten(h, s, F, (0.3, 2.9, 11.9, L - 0.3), T + 0.05, D)
        # Erker über drei Seiten des Achtecks
        R = np.subtract(F[1], F[0]) / L
        aus = np.array([-R[1], R[0]]) * -1.0
        cc = innen(F, c, 0.45)
        w = math.degrees(math.atan2((innen(F, c, 0.0)[0] - innen(F, c, 1.0)[0]), -(innen(F, c, 0.0)[1] - innen(F, c, 1.0)[1])))
        r = 1.35
        h.helm(s, cc, eg - 1.2, [(0.7, 0.0), (0.95, 0.5), (1.3, 1.0), (r + 0.14, 1.2), (r + 0.14, 1.4)], 8, -w, D, False)
        rundbau(h, s, cc, r, eg + 0.1, T - 0.75, D, [(w + q, b, a, o, "rund") for q, b in ((0, 0.86), (45, 0.5), (-45, 0.5)) for a, o in ((eg + 0.85, eg + 2.95), (og + 0.85, og + 2.85))], 8, w, None, None, "Fensterweiss", 0.1)
        ring(h, s, cc, r, og - 0.15, BAND, 8, w, D)
        h.helm(s, cc, T - 0.8, [(r + 0.2, 0.0), (r + 0.24, 0.2), (0.35, 0.95)], 8, -w, "Schiefer", False)
        schild(h, s, F, 9.5, 14.1, 3.72, 0.55, "Ladengrau")
        schild(h, s, F, 2.4, 4.8, 3.72, 0.45)
        schornstein(h, s, F, 11.0, 6.0, 15.0, 18.4, 1.3, 0.6)
        fallrohre(h, s, F, (0.10, L - 0.10), T)
    plandach(h, [F[0], F[1], (5336.37, -50.40), (5341.80, -53.92), (5342.42, -52.96), (5345.44, -54.37), (5344.97, -55.93), (5349.57, -58.96)], 15.8)
    return dict(traufe=T, dach="Ziegeldach", flachstoff="Glatt#64655f", mansardstoff="Ziegeldach", steigung=2.4, rueckwand=HELL, rueckreihen=(0.8, 5.2, 9.2, 13.0), zutaten=[oben])


def schillerplatz15(h):
    """Schillerplatz 15 (1898/99), großer gestufter Volutengiebel, rechts Balkonachse unter offener Altane, weiße Brandwand zu Nr. 14. Fotos Schillerplatz 15 08-2012.jpg, Dresden, Schillerplatz 15, 17.6.2.40-090752.jpg. ANNAHME: Hofseite"""
    T, eg, og = 12.7, 4.4, 8.45
    F = [(5385.12, -68.11), (5376.69, -75.73)]
    L = math.dist(*F)
    a = 6.9
    A = dunkel(T, eg, og)
    F1, F2 = versetzt(F, 0.0, a, 0.15), versetzt(F, a, L)
    drei = dict(drilling=True, b=0.85, b2=0.62)
    h.front(*F1, {**A, "steilbis": False, "achsen": [ohne_eg(1.95, **drei), ohne_eg(5.0, **drei), nur_eg(3.4, b=5.4, bis=3.5)]})
    st1, st2 = dict(art="balkon", bb=3.0, bt=1.05, b=1.15), dict(art="balkon", bb=2.9, bt=1.0, b=1.15, brust="baluster")
    h.front(*F2, {**A, "steilbis": (-a, L - a), "achsen": [ohne_eg(1.7, {1: dict(doppel=True, b=0.9), 2: st2}), ohne_eg(3.7, b=0.85), nur_eg(1.35, b=1.9, bis=3.5), nur_eg(3.4, "tuer", 1.2, 3.2, ab=0.1)]})

    def oben(h, s):
        for f in (F1, F2):
            h.traufgesims(s, f, T, stein=D, rinne=f is F2)
        c, W = a / 2, a / 2
        H = halb((W, 0.0), (W, 2.55), (W - 0.2, 2.75), (W - 1.0, 3.7, "hohl"), (W - 1.0, 4.4), (W - 1.2, 4.55), (W - 2.1, 5.7, "hohl"), (W - 2.1, 6.1), (0.55, 6.9, "hohl"), (0.45, 7.3), (0.0, 7.75, "bauch"))
        schweifgiebel(h, s, F1, c, H, DW, [(c + q, 0.85, T + 0.65, T + 2.1) for q in (-1.95, -1.05, 1.05, 1.95)] + [(c + q, 0.62, T + 3.1, T + 4.3) for q in (-0.75, 0.0, 0.75)] + [(c, 0.6, T + 5.0, T + 5.7, "rund")], first=(c, 5.6), tiefe=8.0, stein=D, baender=[(2.6, W), (4.45, W - 0.95), (6.1, W - 2.05)], rollen=[(W - 0.35, 2.9, 0.36), (W - 1.5, 4.8, 0.36)], kappe=((c, 7.7, "kugel"),))
        bruestung(h, s, F1, 0.0, a, T + 0.05, D, 0.6, t=-0.12)
        bruestung(h, s, F2, 0.05, L - a - 0.05, T + 0.05, D, 0.85)
        gauben(h, s, F2, T, [(1.7, 2)], D, "Ziegeldach", kopf="gerade", hoch=1.6, b=0.9, ab=0.4)
        gauben(h, s, F2, T, [3.7], D, "Ziegeldach", kopf="gerade", hoch=1.6, b=0.7, ab=0.4)
        schild(h, s, F1, 0.6, a - 0.6, 3.72, 0.55, "Holzrot")
        schild(h, s, F2, 0.4, 2.3, 3.72, 0.5, "Holzrot")
        fallrohre(h, s, F2, (L - a - 0.1,), T)
    plandach(h, [F[0], F[1], (5368.00, -65.37), (5370.19, -63.50), (5372.03, -63.22), (5365.33, -55.15), (5367.87, -53.04)], 16.4)
    h.teile = [b for b in h.teile if b is h.haupt]
    return dict(traufe=T, dach="Ziegeldach", flachstoff="Glatt#64655f", mansardstoff="Ziegeldach", steigung=2.4, rueckwand=HELL, rueckreihen=(0.8, 5.2, 9.2, 13.2), zutaten=[oben])


def huebler2(h):
    """Hüblerstraße 2 (1901/02), Putzbau mit rundem Eckturm unter Kegeldach und weißer Laterne, Volutengiebel zur Hüblerstraße. Fotos Hüblerstraße 2 Dresden 2020-04-28 2.jpg (Ecke, beide Seiten schräg), Dresden, Hüblerstraße 2, 17.6.2.40-090746.jpg. ANNAHME: Nordseite jenseits der Ecke, linker Teil der Südseite, Hofseite"""
    T, eg, og, P = 12.3, 4.5, 8.4, "Putz#ddd3c0"
    S, O, N = [(5315.65, -71.05), (5336.88, -84.62)], [(5339.09, -88.71), (5339.74, -91.55)], [(5339.74, -91.55), (5320.83, -93.62)]
    LS, LO, LN = (math.dist(*f) for f in (S, O, N))
    A = grund(P, T, eg, og, rahmen_="Fensterweiss", b=1.05, fh1=2.1, fh2=1.95, br1=0.8, br2=0.8)
    A["reihen"][0]["stoff"] = "Quaderstein"
    A["stein"] = "Sandstein"
    Z = 15.2
    A4 = {**A, "oben": Z, "steilbis": False, "reihen": [*A["reihen"], dict(y=T, stoff=P, br=0.7, fh=1.4, gw=0.14)]}
    x0, x1 = 8.6, 16.6
    S1, S2, S3 = versetzt(S, 0.0, x0), versetzt(S, x0, x1, 0.12), versetzt(S, x1, LS)
    h.front(*S1, {**A, "steilbis": (0.0, LS), "achsen": [ohne_eg(1.5), ohne_eg(4.2, doppel=True, b=0.85), ohne_eg(7.0), nur_eg(2.2, b=2.8, bis=3.5), nur_eg(6.2, b=2.8, bis=3.5)]})
    c = (x1 - x0) / 2
    h.front(*S2, {**A, "steilbis": False, "achsen": [ohne_eg(1.7, {1: dict(art="balkon", bb=3.0, bt=1.35, doppel=True, b=0.9, brust="baluster"), 2: dict(art="balkon", bb=2.9, bt=1.2, doppel=True, b=0.9, brust="gemauert")}), ohne_eg(4.4, b=0.9), ohne_eg(6.6), nur_eg(1.7, "tuer", 1.5, 3.5, form="rund"), nur_eg(5.4, b=3.2, bis=3.5)]})
    h.front(*S3, {**A, "steilbis": False, "achsen": [ohne_eg(1.9), ohne_eg(5.4), nur_eg(1.9, b=2.8, bis=3.5), nur_eg(5.4, b=2.8, bis=3.5)]})
    breit = {k: dict(b=2.1, form="segment", teilung="drei") for k in (1, 2)}
    h.front(*O, {**A4, "achsen": [ohne_eg(LO / 2, {**breit, 3: dict(b=1.5, teilung="drei")}), nur_eg(LO / 2, b=2.2, bis=3.5)]})
    n1 = 6.2
    N1, N2 = versetzt(N, 0.0, n1), versetzt(N, n1, LN)
    h.front(*N1, {**A4, "achsen": [ohne_eg(1.7, {**breit, 3: dict(b=1.5, teilung="drei")}), ohne_eg(4.7, {3: dict(b=1.05)}), nur_eg(1.8, b=2.4, bis=3.5), nur_eg(4.7, b=2.0, bis=3.5)]})
    h.front(*N2, {**A, "steilbis": (0.0, LN - n1 + 4.0), "achsen": [ohne_eg(x) for x in (1.4, 4.0, 6.6, 9.2, 11.6)] + [nur_eg(1.6, b=2.2, bis=3.5), nur_eg(4.6, b=2.2, bis=3.5), nur_eg(7.2, "tuer", 1.4, 3.4, form="rund"), nur_eg(10.4, b=2.6, bis=3.5)]})

    def oben(h, s):
        n = h.netze[s]
        for f in (S1, S3, N2):
            h.traufgesims(s, f, T, stein="Sandstein")
        h.traufgesims(s, [O[0], O[1], N1[0], N1[1]], T, stein="Sandstein", rinne=False)
        h.traufgesims(s, [O[0], O[1], N1[0], N1[1]], Z, stein="Sandstein")
        P4 = [O[0], O[1], N1[1], innen(N, n1, 5.5), innen(N, 1.0, 5.0)]
        h.zelt(s, P4, Z + 0.02, 0.6, "Blech", 0.05)
        R = rahmen(h, N1)
        flaeche(n, P, [R.p(n1, T, 0.0), R.p(n1, Z, 0.0), R.p(n1, Z, 5.5), R.p(n1, T, 5.5)], st(0.4), R.u)
        W = c
        H = halb((W, 0.0), (W, 0.8), (W - 0.2, 1.1), (W - 1.0, 2.3, "hohl"), (W - 1.0, 2.75), (W - 1.15, 2.95), (W - 2.2, 4.4, "hohl"), (W - 2.2, 4.8), (0.62, 6.0, "hohl"), (0.5, 6.5), (0.0, 7.0, "bauch"))
        schweifgiebel(h, s, S2, c, H, P, [(c + q, 0.95, T + 0.55, T + 2.1) for q in (-1.7, 0.0, 1.7)] + [(c + q, 0.7, T + 3.2, T + 4.4) for q in (-0.55, 0.55)], first=(c, 5.0), tiefe=7.0, stein="Sandstein", baender=[(2.75, W - 0.95), (4.75, W - 2.15)], rollen=[(W - 0.4, 1.25, 0.42), (W - 1.6, 3.15, 0.4)], kappe=((c, 6.95, "kugel"),))
        h.traufgesims(s, S2, T, stein="Sandstein", rinne=False, vor_=0.22)
        gauben(h, s, S1, T, [2.8, 6.0], "Putzcreme", "Ziegeldach", kopf="spitz", hoch=1.35, b=0.85)
        gauben(h, s, S3, T, [(3.6, 2)], "Putzcreme", "Ziegeldach", kopf="spitz", hoch=1.35, b=0.75)
        gauben(h, s, N2, T, [2.7, 5.9, 9.4], "Putzcreme", "Ziegeldach", kopf="spitz", hoch=1.35, b=0.85)
        # Rundturm: Quader bis zum ersten Gesims, vier Fenstergeschosse, Kegeldach, Laterne
        o_, r = (5337.75, -86.75), 2.2
        w = 97.5
        rundbau(h, s, o_, r - 0.12, -0.6, eg, "Quaderstein", [(w + 45, 0.0, 0, 0)][:0], 16, w - 7.5, None, None)
        az = [w - 7.5 + q for q in (-67.5, -22.5, 22.5, 67.5)]
        rundbau(h, s, o_, r, eg, Z + 3.0, P, [(q, 0.84, y, z) for q in az for y, z in ((eg + 0.8, eg + 2.9), (og + 0.8, og + 2.75), (T + 0.75, T + 2.2), (Z + 0.95, Z + 2.05))], 16, w - 7.5, None, "Sandstein", "Fensterweiss", 0.0)
        for y in (eg - 0.25, og - 0.25, T - 0.35, Z - 0.35):
            ring(h, s, o_, r, y, KRANZ, 16, w - 7.5, "Sandstein")
        ring(h, s, o_, r, Z + 2.75, [(0.0, 0.0), (0.08, 0.05), (0.42, 0.30), (0.46, 0.42), (0.0, 0.5)], 16, w - 7.5, "Sandstein")
        h.helm(s, o_, Z + 3.15, [(r + 0.52, 0.0), (r * 0.80, 0.75), (r * 0.52, 1.75), (0.75, 2.75)], 16 if s < 2 else 8, 0.0, "Ziegelbraun", False)
        h.helm(s, o_, Z + 5.85, [(0.80, 0.0), (0.80, 0.25), (0.62, 0.3), (0.62, 1.5), (0.86, 1.55), (0.86, 1.7)], 8, 0.0, "Putzweiss", False)
        if s < 2:
            for q in range(8):
                rundbau(h, s, o_, 0.63, Z + 6.2, Z + 7.3, "Putzweiss", [(q * 45, 0.3, Z + 6.35, Z + 7.15, "rund", "einfach")], 8, 0.0, (q * 45 - 1, q * 45 + 1), None, "Ladengrau", 0.0) if s == 0 else None
        h.helm(s, o_, Z + 7.5, [(0.84, 0.0), (0.78, 0.35), (0.50, 0.75), (0.15, 0.95), (0.04, 1.9)], 8, 0.0, "Blech", False, 0.5)
        for f, L_ in ((S3, LS - x1), (N1, n1)):
            markise(h, s, f, 0.5, L_ - 1.2, 3.5, "Markise")
        fallrohre(h, s, S3, (0.1,), T)
        schornstein(h, s, S, 20.0, 5.5, 15.0, 18.6, 1.2, 0.6)
    glatt = [(5316.94, -86.83), (5317.98, -84.98), (5319.49, -84.86), (5319.71, -82.88), (5318.18, -81.89), (5317.35, -83.17), (5310.61, -78.79)]
    plandach(h, [S[0], S[1], innen(N, 1.0, 5.0), innen(N, n1, 5.5), N1[1], N[1], *glatt], 16.6)                # die Ecke mit dem Turm bleibt niedriger (oben)
    return dict(traufe=T, dach="Ziegeldach", flachstoff="Glatt#64655f", mansardstoff="Ziegeldach", steigung=1.5, rueckwand="Putzcreme", rueckreihen=(0.8, 5.3, 9.2, 13.0), zutaten=[oben])


def loschwitzer58(h):
    """Loschwitzer Straße 58 (1904), Jugendstil, zwei ungleiche Zwerchhäuser mit Schieferhauben, dazwischen Mansarde, blaue Fenster. Foto Loschwitzer Straße 58.jpg: ganze Straßenfront. ANNAHME: Hofseite"""
    T, Z, eg, og, P = 12.0, 15.0, 4.4, 8.1, HELL
    F = [(5320.75, -93.50), (5297.55, -94.40)]
    L = math.dist(*F)
    A = grund(P, T, eg, og, rahmen_="Fensterpetrol", b=1.05, fh1=2.0, fh2=1.95, br1=0.75, br2=0.75)
    A["baender"] = A["baender"][:1]
    A["reihen"][0]["stoff"] = "Quaderstein"
    A["stein"] = "SandsteinGelb"
    A4 = {**A, "oben": Z, "steilbis": False, "reihen": [*A["reihen"], dict(y=T - 0.2, stoff=P, br=0.75, fh=1.6, gw=0.16)]}
    a, b = 5.4, 13.6
    F1, F2, F3 = versetzt(F, 0.0, a, 0.10), versetzt(F, a, b), versetzt(F, b, L, 0.10)
    h.front(*F1, {**A4, "oben": T + 2.35, "achsen": [ohne_eg(1.4, doppel=True, b=0.62), ohne_eg(3.9, doppel=True, b=0.78), nur_eg(1.4, b=1.9, bis=3.5), nur_eg(3.9, b=2.2, bis=3.5)]})
    blk = dict(art="balkon", b=1.05, bb=4.3, bt=1.15)
    h.front(*F2, {**A, "steilbis": (0.0, b - a), "achsen": [e(1.0, je={0: dict(art="-"), 1: dict(art="tuer", ab=0.0, bis=2.75, b=1.0, tuerglas=True), 2: dict(art="tuer", ab=0.0, bis=2.7, b=1.0, tuerglas=True)}, tuer="Fensterpetrol")][:0] + [ohne_eg(1.0), ohne_eg(2.9, {1: blk, 2: blk}), ohne_eg(5.0), ohne_eg(7.1), nur_eg(2.0, b=3.0, bis=3.5, rahmen="Tuergruen"), nur_eg(6.1, b=3.0, bis=3.5, rahmen="Tuergruen")]})
    b2 = dict(art="balkon", b=1.15, bb=3.5, bt=1.2)
    seg = {k: dict(doppel=True, b=1.05) for k in (1, 2)}
    h.front(*F3, {**A4, "achsen": [ohne_eg(1.5, {1: b2, 2: b2, 3: dict(art="-")}), e(2.2, je={k: dict(art="-") for k in (0, 1, 2)}, doppel=True, b=0.9, form="korb"), ohne_eg(3.9, {3: dict(art="-")}), e(7.4, je={0: dict(art="-"), **seg, 3: dict(doppel=True, b=1.05, form="korb")}), nur_eg(1.5, "tuer", 1.9, 3.6, ab=0.1, form="rund", tuer="Tuergruen"), nur_eg(6.6, b=4.6, bis=3.5)]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, F2, T, stein="SandsteinGelb")
        if s < 2:                                 # Reliefband unter dem Kranz
            kiste(n, "Sandsteingrau", rahmen(h, F2), 0.1, b - a - 0.1, T - 1.35, T - 0.72, -0.05, 0.0)
        gauben(h, s, F2, T, [(2.3, 2), (5.7, 2)], "SandsteinGelb", "Schiefer", rahmen_="Fensterpetrol", form="korb", hoch=1.5, b=0.95, ab=0.3)
        for f, c, w, y, hoch, sp in ((F1, a / 2, a / 2, T + 2.35, 1.7, 2.6), (F3, 2.7, 2.9, Z, 1.75, 2.3)):
            H = halb((w, 0.0), (w, 0.15), (w * 0.72, hoch * 0.8, "hohl"), (w * 0.62, hoch))
            K = ganz(c, H)
            h.giebel(s, *f, K, P, [(c, 1.25, y - 0.25, y + 0.75, "auge")] if f is F1 else [], y=y, stein="SandsteinGelb", dicke=0.3, kante=0.12, rahmen="Fensterpetrol")
            if s < 2 and f is F3:
                kiste(n, "Sandsteingrau", rahmen(h, f), c - 1.5, c + 1.5, y + 0.1, y + 0.95, -0.07, 0.0)
            h.zelt(s, [innen(f, c - w * 0.66, -0.1), innen(f, c + w * 0.66, -0.1), innen(f, c + w * 0.9, 4.6), innen(f, c - w * 0.9, 4.6)], y + hoch, sp, "Schiefer", 0.3)
            zwerch(h, s, f, c - w, c + w, T, y + 0.1, P, tief=4.8, dach="Schiefer", stein="SandsteinGelb", gesims=False)
        LR = L - b
        h.traufgesims(s, versetzt(F, b + 5.6, L, 0.10), Z, stein="SandsteinGelb")
        R3 = rahmen(h, F3)
        for x, vz in ((0.0, -1), (LR, 1)):
            flaeche(n, P, [R3.p(x, T, 0.0), R3.p(x, Z, 0.0), R3.p(x, Z, 5.5), R3.p(x, T, 5.5)], st(0.4), R3.u * vz)
        for x in (0.15, a - 0.15):                # Konsolköpfe am linken Zwerchhaus
            h.helm(s, innen(F1, x, -0.05), T + 0.9, [(0.05, 0.0), (0.24, 0.5), (0.24, 1.2), (0.32, 1.25), (0.2, 1.5), (0.03, 1.75)], 6, 0.0, "Sandsteingrau", False)
        schild(h, s, F3, 4.3, 9.0, 3.6, 0.5, "Holzbraun")
        schild(h, s, F2, 0.4, 3.6, 3.6, 0.42, "Holzbraun")
        schild(h, s, F2, 4.5, 7.8, 3.6, 0.42, "Tuergruen")
        fallrohre(h, s, F2, (0.1,), T)
        fallrohre(h, s, F3, (LR - 0.12,), Z)
        schornstein(h, s, F, 11.0, 6.5, 15.0, 19.6, 1.2, 0.55)
    return dict(traufe=T, dach="Schiefer", mansardstoff="Schiefer", steigung=2.4, rueckwand="Putzcreme", rueckreihen=(0.8, 5.2, 8.9), zutaten=[oben])


def loschwitzer56(h):
    """Loschwitzer Straße 56 (1880er), fünf Achsen, cremefarbener Putz, Schiefermansarde mit drei Doppelgauben. Foto Loschwitzer Straße 56 01-2013.jpg: ganze Straßenfront. ANNAHME: Hofseite"""
    T, eg, og, P = 12.0, 4.3, 8.0, "Putzcreme"
    F = [(5297.41, -94.43), (5286.90, -94.66)]
    L = math.dist(*F)
    A = grund(P, T, eg, og, rahmen_="Holzrot", b=1.0, fh1=2.05, fh2=1.95, br1=0.85, br2=0.85)
    A["reihen"][0]["stoff"] = "Quaderstein"
    A["stein"] = "Sandstein"
    xs = (1.2, 3.25, 5.3, 7.3, 9.3)
    h.front(*F, {**A, "achsen": [ohne_eg(x, {1: dict(dach="gerade", **(dict(art="balkon", bb=2.6, bt=1.0) if x == 5.3 else {})), 2: dict(dach="gerade")}) for x in xs] + [nur_eg(2.0, b=3.0, bis=3.5), nur_eg(5.3, "tuer", 1.35, 3.4, ab=0.1), nur_eg(8.3, b=2.6, bis=3.5)]})

    def oben(h, s):
        h.traufgesims(s, F, T, stein="Sandstein")
        gauben(h, s, F, T, [(1.95, 2, "gerade"), (5.3, 2, "spitz"), (8.6, 2, "gerade")], "Sandstein", "Schiefer", rahmen_="Holzrot", hoch=1.5, b=0.72, ab=0.3)
        schild(h, s, F, 0.4, 4.0, 3.6, 0.42)
        schild(h, s, F, 7.0, 9.9, 3.6, 0.42, "Ladengrau")
        markise(h, s, F, 1.2, 3.1, 3.4, "Markise")
        fallrohre(h, s, F, (0.1, L - 0.1), T)
        schornstein(h, s, F, 6.5, 5.5, 14.5, 17.8, 1.1, 0.5)
    return dict(traufe=T, dach="Schiefer", mansardstoff="Schiefer", steigung=2.8, rueckwand="Putzcreme", rueckreihen=(0.8, 5.0, 8.8), zutaten=[oben])


def loschwitzer54(h):
    """Loschwitzer Straße 54 (1880er), drei Achsen rosa Klinker, runde Mittelgaube mit Haube. Fotos Loschwitzer Straße 54 01-2013.jpg und Loschwitzer Straße 56 01-2013.jpg. ANNAHME: Hofseite"""
    T, eg, og, K = 11.7, 4.2, 7.9, "Klinker#a8665c"
    F = [(5286.90, -94.66), (5279.01, -94.98)]
    L = math.dist(*F)
    A = grund(K, T, eg, og, rahmen_="Holzrot", b=0.95, fh1=1.9, fh2=1.85, br1=0.85, br2=0.85)
    A["reihen"][0]["stoff"] = "Quaderstein"
    A["stein"] = "Sandstein"
    xs = (1.45, 3.95, 6.45)
    h.front(*F, {**A, "achsen": [ohne_eg(x, {1: dict(dach="dreieck" if x == 3.95 else "gerade")}) for x in xs] + [nur_eg(1.2, "tuer", 1.1, 3.3, ab=0.1), nur_eg(3.8, b=2.5, bis=3.4), nur_eg(6.6, "tuer", 1.1, 3.3, ab=0.1, tuerglas=True)]})

    def oben(h, s):
        h.traufgesims(s, F, T, stein="Sandstein")
        gauben(h, s, F, T, [1.45, 6.45], "Sandstein", "Ziegelbraun", rahmen_="Holzrot", kopf="gerade", hoch=1.35, b=0.9, ab=0.3)
        dachhaus(h, s, F, 3.95, 2.4, T + 0.1, 2.0, "bogen", [(0.0, 0.95, 0.4, 1.8)], "Sandstein", "Ziegelbraun", 0.05, 2.4, "Holzrot")
        zaehne(h, s, F, xs, eg, og, 0.95, 0.85, 0.85, 1.9, 1.85)
        c = innen(F, 3.95, 1.5)
        h.helm(s, c, T + 2.2, [(1.25, 0.0), (0.95, 0.7), (0.72, 1.3), (0.72, 1.6)], 4, winkel(F), "Ziegelbraun", False)
        h.helm(s, c, T + 3.75, [(0.95, 0.0), (0.45, 0.45), (0.12, 0.95), (0.03, 1.5)], 4, winkel(F), "Blech", False, 0.5)
        for x, vz in ((0.0, 1), (L, -1)):
            eckquader(h, s, F, x, vz, eg, T - 0.65, "Sandstein")
        markise(h, s, F, 0.5, 5.2, 3.75, "Goldocker", 0.9, 0.4)
        fallrohre(h, s, F, (L - 0.1,), T)
    return dict(traufe=T, dach="Ziegelbraun", mansardstoff="Ziegelbraun", steigung=2.8, rueckwand="Putzcreme", rueckreihen=(0.8, 4.9, 8.7), zutaten=[oben])


def schillerplatz14(h):
    """Schillerplatz 14, zweigeschossiges Haus mit Schiefermansarde, weißer Putz, gekuppelte Fenster in grauem Sandstein. Foto Schillerplatz 14 08-2012.jpg: ganze Straßenfront. ANNAHME: Hofseite"""
    T, eg, P = 8.2, 4.1, HELL
    F = [(5395.42, -55.59), (5385.12, -68.11)]
    L = math.dist(*F)
    A = dict(sockel=0.5, sockelstoff="Sockelstein", stein="Sandsteingrau", rahmen="Holzbraun", tuer="Holztuer", b=1.0, oben=T, baender=[(eg - 0.4, 0.3, 0.12), (eg + 0.5, 0.1, 0.03)],
             reihen=[dict(y=0.3, stoff=HELL, br=0.85, fh=2.0, gewaende=None), dict(y=eg, stoff=P, br=0.85, fh=2.0, gw=0.16)])
    h.front(*F, {**A, "achsen": [ohne_eg(2.3, {1: dict(dach="dreieck")}, doppel=True, b=0.95), ohne_eg(6.3, {1: dict(dach="gerade")}, doppel=True, b=0.95), ohne_eg(9.4, {1: dict(dach="gerade")}), ohne_eg(11.6, {1: dict(art="balkon", dach="dreieck", bb=2.4, bt=0.9)}), ohne_eg(14.4, {1: dict(dach="gerade")}, doppel=True, b=0.8),
                                 nur_eg(2.3, b=2.4, bis=3.4), nur_eg(6.4, b=3.0, bis=3.4), nur_eg(9.2, b=1.2, bis=3.4), nur_eg(11.6, "tuer", 1.6, 3.3, ab=0.1), nur_eg(14.4, b=1.9, bis=3.4)]})

    def oben(h, s):
        h.traufgesims(s, F, T, stein="Sandsteingrau", hoch=0.5)
        gauben(h, s, F, T, [(2.3, 2), (6.1, 2), (14.2, 2)], "Sandsteingrau", "Schiefer", rahmen_="Holzbraun", kopf="gerade", hoch=1.55, b=0.95, ab=0.45)
        dachhaus(h, s, F, 10.4, 4.6, T + 0.1, 2.75, "gerade", [(q, 0.85, 0.7, 2.25) for q in (-0.98, 0.0, 0.98)], P, "Schiefer", 0.05, 3.2, "Holzbraun")
        if s < 2:
            kiste(h.netze[s], "Sandsteingrau", rahmen(h, F), 8.0, 12.8, T + 2.8, T + 2.98, -0.12, 0.1)
        eckquader(h, s, F, 0.0, 1, 0.5, eg - 0.4, HELL)
        schild(h, s, F, 0.6, 4.0, 3.55, 0.42, "Tuerblau")
        schild(h, s, F, 4.6, 8.6, 3.55, 0.42, "Ladengrau")
        fallrohre(h, s, F, (4.25, L - 0.12), T)
        schornstein(h, s, F, 5.5, 5.5, 11.0, 14.2, 1.1, 0.5)
    h.haupt["eave"] = 11.4
    plandach(h, [F[0], F[1], (5376.37, -60.41), (5380.75, -55.31), (5379.90, -53.43), (5382.59, -50.15), (5383.91, -51.12), (5386.34, -48.19)], 11.6)
    return dict(traufe=T, dach="Schiefer", flachstoff="Glatt#64655f", mansardstoff="Schiefer", steigung=2.2, rueckwand=HELL, rueckreihen=(0.8, 5.0, 8.6), zutaten=[oben])


def schillergarten(h):
    """Schillerplatz 12: historischer Gasthof (zwei Geschosse, Walmdach mit Fledermausgauben) und Einkaufszentrum von 1998 in rotbraunem Klinker mit gläsernem Staffelgeschoss. Fotos Schillerplatz 12 03-2013.jpg (Gasthof), Dresden, Schillerplatz 12, 17.6.2.40-090754.jpg (Tolkewitzer Straße), Orthophoto 2025 (Dächer). Das LoD2 führt alles als einen Block, Umrisse und Dächer sind neu gesetzt. ANNAHME: Rundung am Platz nach dem Muster der Tolkewitzer Front, Höfe, Ostflügel"""
    K, W = "Klinker#8f5f4c", HELL
    P0, P1, P2, P3 = (5454.00, -114.29), (5430.41, -97.10), (5436.78, -86.40), (5461.00, -104.05)
    T1, B_ = 6.7, 13.3
    gast = bauteil(h, [P0, P1, P2, P3], T1, walm([P0, P1, P2, P3], T1, 12.3, 6.0))
    g = [(5422.46, -86.48), (5420.03, -84.21), (5415.18, -78.72), (5411.50, -73.21), (5420.36, -60.35), (5421.50, -61.07), (5424.49, -56.20), (5423.33, -55.49), (5439.49, -29.17), (5452.35, -37.53), (5444.39, -50.56), (5432.4, -70.2), (5431.72, -82.46), (5426.33, -91.23)]
    eben = lambda R, y: [[(x, y, z) for x, z in R]]                                                          # noqa: E731
    gal = bauteil(h, g, B_, eben(g, B_ - 0.35))
    o = [(5444.39, -50.56), (5454.87, -56.99), (5474.46, -70.54), (5465.50, -83.21), (5453.49, -74.42), (5444.83, -86.74), (5436.78, -86.40), (5431.72, -82.46), (5432.4, -70.2)]
    ost = bauteil(h, o, 10.0, eben(o, 10.0))
    h.teile = [gal, ost, gast]
    h.haupt = gal
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    u = unary_union([Polygon(q).buffer(0.1, join_style=2) for q in (g, o, [P0, P1, P2, P3])]).buffer(-0.1, join_style=2)
    h.umriss = u if u.geom_type == "Polygon" else max(u.geoms, key=lambda q: q.area)

    # Einkaufszentrum: Achsen zu 4,4 m, unten Pfeiler aus Sandstein, darüber je drei schmale Fenster
    ladenbau = dict(sockel=0.0, stein=None, rahmen="Ladengrau", b=0.72, oben=B_, steilbis=False, tuer="Ladengrau",
                    reihen=[dict(y=0.0, stoff="Sandstein", br=0.3, fh=2.6, gewaende=None), dict(y=3.9, stoff=K, br=0.3, fh=2.2, gewaende=None), dict(y=7.0, stoff=K, br=0.75, fh=1.95, gewaende=None), dict(y=10.15, stoff=K, br=0.75, fh=1.95, gewaende=None)], baender=[])
    weg = {k: dict(art="-") for k in (0, 1)}

    def zeile(p, q, tuer=None):
        L = math.dist(p, q)
        n = max(1, round(L / 4.4))
        ach = []
        for i in range(n):
            x = L * (i + 0.5) / n
            b = L / n - 1.0
            ach += [e(x + v, je=weg) for v in (-1.12, 0.0, 1.12)]
            ach += [e(x, je={0: dict(art="laden", b=b, ab=0.12, bis=3.0), 1: dict(art="laden", b=b, ab=4.35, bis=6.7), 2: dict(art="-"), 3: dict(art="-")})]
        h.front(p, q, {**ladenbau, "achsen": ach})
        return (p, q, n, L)
    fr = [zeile(g[0], g[1]), zeile(g[1], g[2]), zeile(g[2], g[3]), zeile(g[3], g[4]), zeile(g[7], g[8])]
    h.front(g[5], g[6], {**ladenbau, "achsen": [e(2.85, je={0: dict(art="laden", b=4.6, ab=0.12, bis=3.3), 1: dict(art="laden", b=4.6, ab=4.1, bis=6.7), 2: dict(art="laden", b=4.6, ab=7.2, bis=9.8), 3: dict(art="laden", b=4.6, ab=10.35, bis=12.95)})]})
    h.front(g[8], g[9], {**ladenbau, "stein": None, "reihen": [dict(y=0.0, stoff=W, br=1.0, fh=2.0, gewaende=None)], "achsen": []})
    # Gasthof
    P = "Putz#e2d2a4"
    gb = dict(sockel=0.35, sockelstoff="Sockelstein", stein="PutzHell", rahmen="Holzbraun", tuer="Holzbraun", b=1.05, oben=T1, steilbis=False, baender=[(3.25, 0.16, 0.08)],
              reihen=[dict(y=0.3, stoff=P, br=0.7, fh=1.55, gw=0.13), dict(y=3.45, stoff=P, br=0.85, fh=1.6, gw=0.13)])
    N, SW = [P0, P1], [P1, P2]
    h.front(*N, {**gb, "achsen": [e(x) for x in (1.7, 4.0, 6.3)] + [e(9.0), e(11.1, je={0: dict(art="-")}), e(13.3, je={0: dict(art="-")}), e(15.5, je={0: dict(art="-")}), e(17.7)] + [e(x) for x in (21.4, 24.3, 27.2)] + [nur_eg(13.3, "tuer", 3.2, 2.85, ab=0.0, form="korb")]})
    h.front(*SW, {**gb, "achsen": [e(2.5), e(6.2), e(9.9)]})

    def oben(h, s):
        n = h.netze[s]
        R = rahmen(h, N)
        h.traufgesims(s, [P3, P0, P1, P2], T1, stein="PutzHell", hoch=0.45, vor_=0.5)
        nei = (12.3 - T1) / 6.23
        for x in (4.6, 13.3, 21.6):
            fledermaus(h, s, N, x, 5.6, 1.5, T1 + 1.5 * nei, 1.15, nei)
        for x in (9.0, 17.6):
            fledermaus(h, s, N, x, 3.6, 3.7, T1 + 3.7 * nei, 0.75, nei, glas=0.4)
        for x in (9.0, 20.5):
            schornstein(h, s, N, x, 6.2, 11.5, 13.6, 0.8, 0.6, "Putzcreme")
        kiste(n, "Sandstein", R, 11.3, 11.75, 0.0, 2.3, -0.12, 0.0)
        kiste(n, "Sandstein", R, 14.85, 15.3, 0.0, 2.3, -0.12, 0.0)
        # Attika, Blenden über den Läden, Brüstungsgitter
        for p, q, k, L in fr:
            R = rahmen(h, (p, q))
            kiste(n, "Blech", R, 0.0, L, B_ - 0.05, B_ + 0.12, -0.08, 0.3)
            kiste(n, "Ladengrau", R, 0.0, L, 3.25, 3.85, -0.05, 0.0)
            if s < 2:
                for i in range(k):
                    x, b = L * (i + 0.5) / k, L / k - 1.0
                    for y in (4.75, 5.05, 5.35):
                        n.rohr("Gusseisen", [R.p(x - b / 2, y, -0.06), R.p(x + b / 2, y, -0.06)], 0.025, 4, enden=False)
            for i in range(int(L / 1.4) + 1 if s == 0 else 0):
                n.rohr("Blech", [R.p(min(L, i * 1.4), B_, 0.15), R.p(min(L, i * 1.4), B_ + 1.05, 0.15)], 0.03, 4, enden=False)
            if s < 2:
                n.rohr("Blech", [R.p(0.0, B_ + 1.05, 0.15), R.p(L, B_ + 1.05, 0.15)], 0.03, 4, enden=False)
        S_ = Polygon(g).buffer(-1.6, join_style=2)
        teile_ = [S_] if S_.geom_type == "Polygon" else list(S_.geoms)
        for t in teile_:
            staffelglas(h, s, [tuple(p) for p in t.simplify(0.3).exterior.coords[:-1]], B_ - 0.3, 2.7)
        R = rahmen(h, (g[8], g[9]))
        kiste(n, "Blech", R, 0.0, 15.34, B_ - 0.05, B_ + 0.12, -0.06, 0.3)
    return dict(traufe=T1, dach="Ziegeldach", flachstoff="Glatt#7d8184", mansardstoff=None, mansarde=False, rueckwand=W, neben=[dict(bei=(5420.93, -60.71), stoff=K), dict(bei=(5423.91, -55.85), stoff=K), dict(bei=(5424.4, -88.86), stoff=K), dict(bei=(5429.0, -86.85), stoff=K)], rueckreihen=(0.9, 4.1, 7.2), zutaten=[oben])


def fleischerei(h):
    """Schillerplatz 10, langer eingeschossiger Bau am Weg zum Elbufer: weißer Putz über rotem Fliesensockel, drei große Fenster an der Stirn, Ziegelwalm. Foto Schillerplatz 10 Dresden 2020-05-30.jpg: Stirn und Westseite schräg. ANNAHME: Ostseite"""
    T, P = 4.6, HELL
    N, W = [(5472.70, -128.37), (5466.84, -123.70)], [(5466.84, -123.70), (5484.61, -101.04)]
    gb = dict(sockel=1.1, sockelstoff="Fliesenrot", stein="Sandstein", rahmen="Fenstersalbei", tuer="Holztuer", b=1.35, oben=T, steilbis=False, reihen=[dict(y=0.3, stoff=P, br=0.75, fh=2.35, gw=0.16)], baender=[])
    h.front(*N, {**gb, "achsen": [e(1.4), e(3.7), e(6.0)]})
    h.front(*W, {**gb, "achsen": [e(2.4, je={0: dict(art="tuer", b=1.2, bis=2.9)}), e(4.8, b=1.1)] + [e(x, b=0.75, fh=1.3, br=1.6) for x in (8.6, 11.4, 14.2, 17.0, 19.8, 22.6, 25.4)]})

    def oben(h, s):
        h.traufgesims(s, [N[0], N[1], W[1]], T, stein="PutzHell", hoch=0.35, vor_=0.45)
        if s < 2:
            R = rahmen(h, W)
            for x in (8.6, 11.4, 14.2, 17.0, 19.8, 22.6, 25.4):
                for vz in (-1, 1):
                    kiste(h.netze[s], "Fenstersalbei", R, *sorted((x + vz * 0.42, x + vz * 0.86)), 1.88, 3.24, -0.07, -0.01)
    return dict(traufe=T, dach="Ziegeldach", mansarde=False, rueckwand=P, rueckreihen=(1.2, 9.0), zutaten=[oben])


HAEUSER = {"Schiller7": (["DagR", "DESNATP13q0001UA"], "416_5656", schillerplatz7), "Naumann7": (["ChYy"], "416_5656", naumann7), "Angelsteg5": (["DoiM"], "416_5656", angelsteg5),
           "Huebler1": (["BCqf"], "416_5656", huebler1), "Huebler2": (["FCif"], "416_5656", huebler2), "Huebler3": (["EEhq"], "416_5656", huebler3), "Schiller15": (["G0NV"], "416_5656", schillerplatz15),
           "Loschwitzer58": (["IFVN"], "416_5656", loschwitzer58), "Loschwitzer56": (["CGNQ"], "416_5656", loschwitzer56), "Loschwitzer54": (["ELYo"], "416_5656", loschwitzer54),
           "Schiller14": (["B8QC"], "416_5656", schillerplatz14), "Schiller12": (["IogJ"], "416_5656", schillergarten), "Schiller10": (["FDsH"], "416_5656", fleischerei)}
