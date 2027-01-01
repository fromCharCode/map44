"""Döbelner Straße 76, Eckhaus der Zeit um 1900 an der Albert-Hensel-Straße.

Belegt
  Freies Foto „Dresden, Döbelner Straße 76“ (Reihe 17.6.2.40-020167, Wikimedia Commons, nur angesehen): gelber Putz auf Bruchsteinsockel, drei Geschosse, abgestumpfte Ecke mit Kastenerker aus Sandstein,
  darüber Turmgeschoss mit zwei Rundbogenfenstern und geschweiftem Ziegelhelm mit Kugel, zu beiden Seiten ein geschweifter Ziergiebel, dreiteilige Fenster darunter, niedrigere Endachsen, links ein
  Steinerker auf Konsolen, rechts Balkone mit grünen Holzbrüstungen auf grünen Stützen, weiße Fenster, im Erdgeschoss Stichbögen.
  Grundriss: LoD2. DOM1 (GeoSN): Traufe 12,0 m, Dachrand 14,1 m mit fast ebenem Dach dahinter, Pultdächer der Hofseiten und Endachsen von 11,3 auf 11,9 m, Turm über der Mitte der Westseite.
  Orthophotos 2009 bis 2022: hellgraues Flachdach, rote Ziegelstreifen, graue Pultdächer.
ANNAHME: Fenster der beiden Hofseiten, linkes Fenster neben dem Turm (vom Baum verdeckt, spiegelgleich ergänzt), Haustür am Hof.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon

from bau import gelaender, leibung, st, wand
from fotos22 import kellerfenster
from grundlage import balkonturm, innenpunkt, klotz, richtung
from haus import R0, UP, auf, d, e, flaeche, kiste, oeffnung, prisma, rahmen, scheibe
from nachbarn import fallrohre
from suedhaeuser import Mansarde

GIDS = ["Eay1"]
KACHEL = "410_5660"
ZAUN = [(11.44, -4817.06), (0.44, -4806.80), (-4.45, -4794.57), (3.86, -4782.30), (6.06, -4779.40)]          # Orthophoto 2018


def konsole(h, s, f, x, y0, y1, tief, stoff, b=0.26):
    R, k = rahmen(h, f), 5 if s == 0 else 2
    seite = [(-tief * math.sin(math.pi / 2 * i / k), y1 - (y1 - y0) * math.cos(math.pi / 2 * i / k)) for i in range(k + 1)]
    for (ta, ya), (tb, yb) in zip(seite, seite[1:]):
        flaeche(h.netze[s], stoff, [R.p(x - b / 2, ya, ta), R.p(x + b / 2, ya, ta), R.p(x + b / 2, yb, tb), R.p(x - b / 2, yb, tb)], st(0.5, 0.0, 0.8), R.a - UP)
    for vz in (-1, 1):
        flaeche(h.netze[s], stoff, [R.p(x + vz * b / 2, y, t) for t, y in seite] + [R.p(x + vz * b / 2, y1, 0.0)], st(0.5, 0.0, 0.85), R.u * vz)


def steinerker(h, s, f, x, b, y0, y1, tief, fenster, stein, rahmen_):
    """Kastenerker aus Werkstein: Vorderwand mit fertigen Öffnungen, zwei Seitenwände, Unter- und Oberseite"""
    n, W = h.netze[s], rahmen(h, f)
    R = R0(W, -tief)
    wand(n, stein, R, [(x - b / 2, y0), (x + b / 2, y0)], [(x - b / 2, y1), (x + b / 2, y1)], fenster, st(0.38, 0.0))
    for vz in (-1, 1):
        flaeche(n, stein, [W.p(x + vz * b / 2, y, t) for y, t in ((y0, 0.0), (y0, -tief), (y1, -tief), (y1, 0.0))], st(0.38, 0.0, 0.9), W.u * vz)
    for y, soll in ((y0, -UP), (y1, UP)):
        flaeche(n, stein, [W.p(x + i * b / 2, y, t) for i, t in ((-1, 0.0), (1, 0.0), (1, -tief), (-1, -tief))], st(0.45, 0.0, 0.75), soll)
    for i, o in enumerate(fenster):
        if s < 2:
            leibung(n, stein, R, o, 0.16, st(0.4, 0.0, 0.8))
        scheibe(n, R, o, s, rahmen_, (i, round(x, 1), h.ort[0]), o.get("art", "T"), tief=0.16 if s < 2 else -0.004)


def doebelner76(h):
    """Döbelner Straße 76: gelb verputztes Eckhaus mit Turm über der abgestumpften Ecke und zwei Ziergiebeln, siehe doebelner76.py"""
    P0, P1, P2, P3, P5, P6, P7 = (19.81, -4801.50), (17.23, -4799.05), (19.55, -4796.59), (8.79, -4786.43), (4.05, -4795.52), (5.01, -4802.75), (12.20, -4809.55)
    T, KN, UT, OT = 12.00, 14.10, 11.30, 11.95    # Haupttraufe, Dachrand, Trauf- und Anschlusshöhe der Pultdächer
    PUTZ, STEIN, WEISS, ROT, GRUEN, GRAU = "Putzgelb", "Sandstein", "Fensterweiss", "Ziegeldach", "PutzGruen", "Blechgrau"
    NW, WF, SW, SO, NO = [P7, P6], [P6, P5], [P5, P3], [P3, P2], [P0, P7]
    LN, LW, LS, LO, LH = (math.dist(*f) for f in (NW, WF, SW, SO, NO))
    q = lambda x, t: innenpunkt(SO, x, t)                                                          # noqa: E731  Punkt im Achskreuz der Südostseite
    GN, GS = (2.15, 6.45), (2.85, 7.00)           # Ziergiebel auf Nordwest- und Südwestseite
    A, B = auf(NW, GN[0]), auf(SW, GS[1])
    B2, C1, C2, C3 = q(3.4, 2.1), q(14.3, 2.1), q(14.3, 3.9), q(16.26, 3.9)
    ring = [A, P6, P5, B, B2, C1, C2, C3]
    m = Mansarde(h, ring, [1.1, 1.1, 1.1, 1.4, 1.4, 1.1, 1.1, 1.4], T, KN, 0.02, [])
    h.haupt["rings"], h.haupt["eave"] = [[P7, P6, P5, P3, P2, P1, P0][::-1]], UT
    h.haupt["roof"] = [float(w) for g in shapely.constrained_delaunay_triangles(Polygon(m.innen)).geoms for p in list(g.exterior.coords)[:3] for w in (p[0], KN, p[1])]
    yg = (0.65, 4.20, 7.90)
    reihen = [dict(y=yg[0], stoff=PUTZ, br=0.90, fh=2.10, gw=0.13, form="segment"), dict(y=yg[1], stoff=PUTZ, br=0.90, fh=2.10, gw=0.13), dict(y=yg[2], stoff=PUTZ, br=0.90, fh=1.85, gw=0.13)]
    G = dict(sockel=0.75, sockelstoff="Quaderstein", stein=STEIN, rahmen=WEISS, tuer="Holztuer", teilung="T", b=0.98, oben=T, baender=[(3.92, 0.16, 0.06)], reihen=reihen, steilbis=False)
    paar = {0: dict(doppel=True, b=0.74)}
    drei = dict(drilling=True, b=0.62, b2=0.62, luft=0.15)
    c1, c2 = sum(GN) / 2, sum(GS) / 2
    h.front(P7, A, {**G, "oben": UT, "achsen": [e(1.10)]})
    h.front(A, P6, {**G, "frei": [(0.0, GN[1] - GN[0])], "achsen": [e(c1 - GN[0], je={0: dict(b=1.30, form="rund", teilung="drei"), 1: dict(art="-"), 2: drei}), e(7.90 - GN[0])]})
    h.front(*WF, {**G, "achsen": [e(1.12), e(LW - 1.05)]})
    austritt = dict(doppel=True, b=0.88, br=0.08, fh=2.75, gewaende=None)
    h.front(P5, B, {**G, "frei": [GS], "achsen": [e(1.55, je=paar), e(c2, je={0: austritt, 1: austritt, 2: drei})]})
    h.front(B, P3, {**G, "oben": UT, "achsen": [e((LS - GS[1]) / 2, je=paar)]})
    hof = {**G, "oben": UT, "b": 1.02}
    h.front(*SO, {**hof, "achsen": [e(x, je={0: dict(art="tuer", b=1.20, ab=0.10, bis=3.20, tuerglas=True)} if i == 1 else {}) for i, x in enumerate((1.9, 4.7, 7.5, 10.3, 13.0))]})
    h.front(*NO, {**hof, "achsen": [e(x) for x in (1.6, 4.2, 6.9, 9.5)]})

    def oben(h, s):
        n = h.netze[s]
        P = lambda p, y: np.array([h.lokal(p)[0], y, h.lokal(p)[1]])                               # noqa: E731
        m.zeichnen(h, s, ROT)
        # graue Pultdächer der Hofseiten
        a1, n0 = auf(NW, 2.1), q(16.26, 3.38)
        for V in ([(P3, UT), (P2, UT), (q(14.8, 2.1), OT), (B2, OT)], [(P3, UT), (B2, OT), (B, OT)], [(P0, UT), (P7, UT), (a1, OT), (n0, OT)],
                  [(C1, OT), (q(14.8, 2.1), OT), (q(14.8, 3.9), OT), (C2, OT)], [(P1, OT), (n0, OT), (C3, OT), (q(14.8, 3.9), OT)]):
            flaeche(n, GRAU, [P(p, y + 0.06) for p, y in V], st(0.42, 0.0), UP)
        for f, k in (([P2, P1], [(0.0, UT), (2.1, OT), (3.38, OT)]), ([P1, P0], [(0.0, OT), (16.26 - 14.8, OT), (math.dist(P1, P0), UT)]), ([P7, A], [(0.0, UT), (GN[0], OT)]), ([B, P3], [(0.0, OT), (LS - GS[1], UT)])):
            wand(n, PUTZ, rahmen(h, f), [(k[0][0], UT - 0.05), (k[-1][0], UT - 0.05)], [(x, y + 0.06) for x, y in k], [], st(0.42, 0.0, 0.85))
        for f, x0, x1, ya, yb in ((NW, -0.32, GN[0], UT - 0.10, OT), (SW, GS[1], LS + 0.32, OT, UT - 0.10)):       # Ortgang der Endachsen
            prisma(n, GRAU, rahmen(h, f), [(x0, ya - 0.04), (x1, yb - 0.04), (x1, yb + 0.09), (x0, ya + 0.09)], -0.24, 0.05, st(0.42, 0.0))
        for zug in ([P3, P2], [P0, P7]):
            h.traufgesims(s, zug, UT, PUTZ, 0.30, ende=0.12, hoch=0.24)
        # Haupttraufe zwischen Giebeln und Turm
        E0, E1, EC, ET = 2.10, 5.25, 3.675, 0.55
        for zug in ([auf(NW, GN[1]), P6, auf(WF, E0)], [auf(WF, E1), P5, auf(SW, GS[0])]):
            h.traufgesims(s, zug, T, STEIN, 0.32, ende=0.10, hoch=0.34)
        # Ziergiebel mit flachem Kopf
        for f, (x0, x1) in ((NW, GN), (SW, GS)):
            b = x1 - x0
            halb = [(0.0, 0.0), (0.0, 0.42), (0.07, 0.80), (0.25, 1.12), (0.55, 1.42), (0.82, 1.72), (0.97, 2.05), (1.03, 2.42)]
            k = [(x0 + x, y) for x, y in halb] + [(x1 - x, y) for x, y in halb[::-1]]
            h.giebel(s, *f, k, PUTZ, [], dicke=0.36, kante=0.13, stein=STEIN, rahmen=WEISS, first=((x0 + x1) / 2, 2.0), tiefe=1.7, unter=0.02)
            R = rahmen(h, f)
            klotz(n, STEIN, R, x0 + 0.92, x1 - 0.92, T + 2.42, T + 2.58, -0.10, 0.46)
            klotz(n, STEIN, R, x0 + 0.84, x1 - 0.84, T + 2.58, T + 2.74, -0.18, 0.54)
        # Eckerker und Turm
        y0, y1, b = 4.00, T + 3.45, E1 - E0
        rund = lambda x, b_, u, o: {**oeffnung(x, b_, u, o, "rund"), "art": "T"}                   # noqa: E731
        steinerker(h, s, WF, EC, b, y0, T, ET, [rund(EC - 0.52, 0.80, 5.15, 7.30), rund(EC + 0.52, 0.80, 5.15, 7.30)] + [oeffnung(EC + v_ * 0.56, 0.86, 8.75, 10.55) for v_ in (-1, 1)], STEIN, WEISS)
        steinerker(h, s, NW, c1, 2.25, 4.00, 8.62, 0.62, [{**oeffnung(c1, 1.45, 5.15, 7.05, "rund"), "art": "drei"}], STEIN, WEISS)
        for f, x, b_, t in ((WF, EC, b, ET), (NW, c1, 2.25, 0.62)):
            for vz in (-1, 1):
                konsole(h, s, f, x + vz * (b_ / 2 - 0.22), 3.15, 3.98, t - 0.06, STEIN)
            R = R0(rahmen(h, f), -t)
            for u, o, v_ in ((3.90, 4.06, 0.12), (4.78, 4.90, 0.06), (7.62, 7.80, 0.10)) + (((8.48, 8.64, 0.08), (10.95, 11.10, 0.06), (T - 0.20, T + 0.02, 0.14)) if f is WF else ((8.52, 8.68, 0.10),)):
                kiste(n, STEIN, R, x - b_ / 2 - v_, x + b_ / 2 + v_, u, o, -v_ if s < 2 else -0.02, t)
        ecken = [innenpunkt(WF, x, t) for x, t in ((E0, b - ET), (E0, -ET), (E1, -ET), (E1, b - ET))]
        for i, (p, r) in enumerate(zip(ecken, ecken[1:] + ecken[:1])):
            lo = [rund(b / 2 + v_ * 0.52, 0.74, T + 1.12, T + 2.72) for v_ in (-1, 1)] if i < 3 else []
            h.giebel(s, p, r, [(0.0, y1 - T), (b, y1 - T)], STEIN, lo, dicke=0.22, kante=0.10, stein=STEIN, rahmen=WEISS, unter=0.02)
            R = rahmen(h, (p, r))
            for u, o, v_ in ((T + 0.42, T + 0.56, 0.07), (T + 0.92, T + 1.06, 0.08), (T + 2.95, T + 3.06, 0.05)):
                kiste(n, STEIN, R, -v_, b + v_, u, o, -v_ if s < 2 else -0.02, 0.0)
        h.traufgesims(s, ecken + ecken[:1], y1 + 0.24, STEIN, 0.30, ende=0.05, hoch=0.42)
        o, w = innenpunkt(WF, EC, b / 2 - ET), richtung(WF)
        h.helm(s, o, y1 + 0.24, [(1.98, 0.0), (1.96, 0.10), (1.52, 0.46), (1.12, 0.96), (0.78, 1.55), (0.50, 2.20), (0.30, 2.80), (0.17, 3.25)], 4, w, ROT, False)
        if s < 2:
            h.helm(s, o, y1 + 3.45, [(0.19, 0.0), (0.09, 0.42), (0.06, 0.58), (0.20, 0.70), (0.25, 0.86), (0.20, 1.02), (0.05, 1.12), (0.012, 1.90)], 8, w, "Turmblech", False)
        # Balkone der Südwestseite: grüne Bretterbrüstungen auf Stützen, Bögen unter den Platten
        x0, x1, t = c2 - 1.90, c2 + 1.90, 1.55
        balkonturm(h, s, SW, x0, x1, t, yg, brust=GRUEN, platte=GRUEN, stiel=GRUEN)
        if s < 2:
            R, k = rahmen(h, SW), 10 if s == 0 else 5
            for y in yg[1:]:
                n.rohr(GRUEN, [R.p((x0 + x1) / 2 - (x1 - x0 - 0.26) / 2 * math.cos(math.pi * i / k), y - 1.05 + 0.86 * math.sin(math.pi * i / k), -t + 0.13) for i in range(k + 1)], 0.05, 5, enden=False)
                for x in (x0 + 0.13, x1 - 0.13):
                    n.rohr(GRUEN, [R.p(x, y - 1.05 + 0.86 * math.sin(math.pi / 2 * i / 4), -t + 0.13 + (t - 0.2) * (1 - math.cos(math.pi / 2 * i / 4))) for i in range(5)], 0.045, 5, enden=False)
            for f, xs, top in ((NW, (0.12,), UT), (NW, (GN[1] + 0.25, LN - 0.14), T), (SW, (0.14,), T), (SW, (LS - 0.12,), UT), (SO, (0.15, LO - 0.15), UT), (NO, (0.15, LH - 0.15), UT)):
                fallrohre(h, s, f, xs, top)
            kellerfenster(h, s, WF, (1.12, EC, LW - 1.05), 0.18, 0.62, 0.34)
            kellerfenster(h, s, SW, (1.55, 8.60), 0.18, 0.62, 0.34)
            # weißer Stabzaun auf niedrigem Sockel an beiden Straßen
            for p, r in zip(ZAUN, ZAUN[1:]):
                k = max(1, round(math.dist(p, r) / 2.6))
                Z = [np.asarray(p) + np.subtract(r, p) * i / k for i in range(k + 1)]
                for a, c in zip(Z, Z[1:]):
                    ya, yc = (h.boden(*x) - h.ref for x in (a, c))
                    y, R, l = max(ya, yc) + 0.16, rahmen(h, (a, c)), math.dist(a, c)
                    klotz(n, "Sockelstein", R, 0.0, l, min(ya, yc) - 0.3, y, -0.11, 0.11)
                    gelaender(n, WEISS, [R.p(0.0, y, 0.0), R.p(l, y, 0.0)], 0.98, 2.7, 0.13 if s == 0 else 0.0, s, (0.88, 0.12) if s == 0 else (0.88, 0.45), 0.018)
        if s == 0:
            for p, r in zip(ZAUN, ZAUN[1:]):
                ya, yc = (h.boden(*x) - h.ref for x in (p, r))
                h.kollision.vieleck("Putz", [P(p, ya - 0.3), P(r, yc - 0.3), P(r, yc + 1.1), P(p, ya + 1.1)], doppelt=True)
    return dict(traufe=T, dach=ROT, flachstoff="Dachhell", mansarde=False, rueckwand=PUTZ, rueckreihen=yg, zutaten=[oben],
                fassade={PUTZ: ("dfc07e", 1), STEIN: ("d2c196", 7), "Quaderstein": ("b09a6e", 2), "Sockelstein": ("b3a586", 7)})
