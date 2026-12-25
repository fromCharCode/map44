"""Grumbacher Straße 35, frei stehendes Mietshaus mit Mansarddach.

Straßenbilder gibt es nicht. Maße aus DOM1 und den Orthophotos 2012, 2018, 2021 und 2025. Die Kippung ist an Dachspitze, Traufe und den Balkonstapeln der Straßenseite bestimmt, dort liegen je Geschoss
3,3 m zwischen den Balkonen.
"""
import math

import numpy as np

from fotos22 import freitreppe, kellerfenster
from haus import UP, auf, e, flaeche, kiste, oeffnung, rahmen, st
from kita import dachluke
from modern import zwerchgiebel
from nachbarn import fallrohre
from platz import dachfenster
from suedhaeuser import Mansarde, turm, walmgaube
from zeile import innen, versatz


def kastenbalkon(h, s, f, x0, x1, y, t, stoff="Ladengrau", platte="Putzgrau", hoch=0.98):
    """Balkon mit geschlossener dunkler Brüstung"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, platte, R, x0, x1, y - 0.18, y, -t, 0.0)
    for a, c, u, v_ in ((x0 + 0.02, x1 - 0.02, -t + 0.02, -t + 0.07), (x0 + 0.02, x0 + 0.07, -t + 0.07, 0.0), (x1 - 0.07, x1 - 0.02, -t + 0.07, 0.0)):
        kiste(n, stoff, R, a, c, y + 0.06, y + hoch, u, v_)
    if s < 2:
        for a, c, u, v_ in ((x0, x1, -t, -t + 0.09), (x0, x0 + 0.09, -t + 0.09, 0.0), (x1 - 0.09, x1, -t + 0.09, 0.0)):
            kiste(n, "Eisengrau", R, a, c, y + hoch, y + hoch + 0.05, u, v_)


def dachstreifen(h, s, dach, punkte, breit=0.17, stoff="Blechgrau"):
    """Schmales helles Band auf der Dachfläche. punkte: [(x, z, Höhe)], ohne Höhe gilt das obere Dach"""
    if s == 2:
        return
    P = [np.array([h.lokal(p[:2])[0], p[2] if len(p) > 2 else dach.hoehe(p[:2]) + 0.05, h.lokal(p[:2])[1]]) for p in punkte]
    for a, b in zip(P, P[1:]):
        q = np.cross(UP, b - a)
        q *= breit / 2 / np.linalg.norm(q)
        flaeche(h.netze[s], stoff, [a - q, a + q, b + q, b - q], st(0.5, 0.0), UP)


def grumbacher35(h):
    """Grumbacher Straße 35: weiß verputztes, frei stehendes Mietshaus mit drei Geschossen über hohem Sockel, graubraunem Mansarddach und Giebelhaus zur Straße, siehe grumbacher35.py.
    Belegt: Dach, Gauben und Dachfenster, an der Straßenseite außen je drei dunkle Balkone und dazwischen zwei Fensterachsen, breiter Balkon vor dem Dachgeschoss, Achsen und Stahlbalkone der Südseite.
    ANNAHME: Achsen der Ost- und Westseite (unter den Gauben angesetzt), Haustür im Osten, Sandsteingewände, Fensterteilung. Das helle Band auf dem Süddach ist belegt, sein Zweck nicht"""
    SW, NW, NO, SO, k1, k2 = (-2574.9, 419.56), (-2578.64, 403.68), (-2562.9, 399.96), (-2559.15, 415.85), (-2569.61, 418.31), (-2569.55, 418.51)
    T, KN, STEIG, TIEF, P, ST, Z = 11.90, 14.90, 0.58, 2.10, "Putzweiss", "Sandstein", "Dachstein"
    STEIL = (KN - T) / TIEF
    N, W, S1, S2, O = [NO, NW], [NW, SW], [SW, k1], [k2, SO], [SO, NO]
    LN, LW, L2, LO, M, B = math.dist(*N), math.dist(*W), math.dist(*S2), math.dist(*O), 8.2, 2.75
    S0 = [versatz(SW, k1, 0.2)[0], SO]
    m = Mansarde(h, [NO, NW, S0[0], SO], [TIEF] * 4, T, KN, STEIG, [[0, 1, 2, 3]])
    h.haupt["rings"] = [[NO, NW, SW, k1, k2, SO][::-1]]
    yg = (1.50, 4.85, 8.15)
    reihe = lambda fh: [dict(y=y, stoff=P, br=0.92, fh=fh, gw=0.12) for y in yg]              # noqa: E731
    A = dict(sockel=1.40, sockelstoff="Sockelstein", stein=ST, rahmen="Fensterweiss", tuer="Holztuer", teilung="T", b=1.02, oben=T, baender=[(1.40, 0.10, 0.04)], reihen=reihe(1.60), steilbis=False)
    tr = {g: dict(br=0.10, fh=2.35, b=1.10, gewaende=None) for g in range(3)}
    gl = {g: dict(br=0.10, fh=2.35, b=1.90, gewaende=None, teilung="drei") for g in range(3)}
    aN, aW, aO, aS = (2.75, 7.10, 9.15, 13.50), (3.1, 7.3, 10.9), (6.4, 9.8, 12.6), (4.8, 8.6, 11.8, 14.0)
    h.front(*N, {**A, "reihen": reihe(1.85), "achsen": [e(aN[0], je=tr), e(aN[1]), e(aN[2]), e(aN[3], je=tr)]})
    h.front(*W, {**A, "achsen": [e(x) for x in aW]})
    h.front(*S1, {**A, "achsen": [e(2.0), e(4.62)]})
    h.front(*S2, {**A, "achsen": [e(2.0), e(3.95), e(6.2), e(8.45, je=gl)]})
    h.front(*O, {**A, "achsen": [e(aO[0]), e(aO[1], je={0: dict(art="tuer", b=1.15, ab=1.05, bis=3.35, tuerglas=True)}), e(aO[2])]})

    def oben(h, s):
        n = h.netze[s]
        m.zeichnen(h, s, Z, {0: (0.0, (M - B) / LN)})
        m.zeichnen(h, s, Z, {0: ((M + B) / LN, 1.0), 1: (0.0, 0.0), 2: (0.0, 0.0), 3: (0.0, 0.0)})
        g = dict(ende=0.10, hoch=0.24)
        h.traufgesims(s, [auf(N, M + B), NW, S0[0], SO, NO, auf(N, M - B)], T, P, 0.36, **g)
        rund = oeffnung(M, 0.50, 15.05, 15.62, "rund")
        tueren = [(oeffnung(x, 1.05, 11.72, 13.95), "zwei") for x in (M - 1.08, M + 1.08)]
        zwerchgiebel(h, s, N, M, B, T - 0.06, 14.55, 17.0, 5.6, P, Z, [*tueren, (rund, "einfach")], am_dach=T, steig=STEIL, ueber=0.25)
        kastenbalkon(h, s, N, M - 2.08, M + 2.08, 11.66, 1.0)
        for x in (aN[0], aN[3]):
            for y in yg:
                kastenbalkon(h, s, N, x - 1.05, x + 1.05, y + 0.06, 1.10)
            if s < 2:
                for a in (x - 0.98, x + 0.98):
                    n.rohr("Eisengrau", [rahmen(h, N).p(a, h.grund(*N) - 0.2, -1.03), rahmen(h, N).p(a, yg[2], -1.03)], 0.05, 6, enden=False)
        turm(h, s, S2, 6.85, 10.05, 1.80, tuple(y + 0.06 for y in yg))
        # Gauben über den Achsen
        for f, reihe_ in ((N, ((aN[0], 1.30), (aN[3], 1.30))), (W, tuple((x, 1.35) for x in aW)), (O, tuple((x, 1.35) for x in aO)), (S0, tuple((x, 1.95 if i == 1 else 1.35) for i, x in enumerate(aS)))):
            for x, b in reihe_:
                walmgaube(h, s, f, x, b, (x - 0.45, x + 0.45) if b > 1.5 else (x,), T + 0.10, T + 2.15, Z, fb=0.70 if b > 1.5 else 0.88, tief=1.62, first=0.70, wange=P)
        dachfenster(h, s, S0, T, STEIL, [(2.15, 0.55)], b=0.95, hoch=0.75)
        for x, z, b, l in ((-2567.8, 411.7, 0.8, 1.1), (-2569.2, 413.7, 0.8, 1.1), (-2567.4, 413.4, 0.8, 1.1), (-2573.9, 408.9, 0.9, 1.0), (-2572.8, 408.6, 0.9, 1.0), (-2573.2, 411.3, 0.9, 1.0), (-2572.1, 411.0, 0.9, 1.0),
                           (-2564.7, 407.3, 0.7, 0.8), (-2563.7, 410.5, 0.7, 0.8), (-2573.4, 405.6, 0.9, 1.2), (-2567.6, 404.3, 0.9, 1.2)):
            dachluke(h, s, x, z, b, l)
        unten = lambda x, t: (*innen(S0, x, t), T + STEIL * t + 0.05)                          # noqa: E731
        dachstreifen(h, s, m.walm, [innen(S0, 10.95, 5.07), innen(S0, 7.9, TIEF)])
        dachstreifen(h, s, m.walm, [unten(7.9, TIEF), unten(5.85, 0.10)])
        if s < 2:
            kellerfenster(h, s, N, (7.10, 9.15), 0.45, 0.95, 0.85)
            kellerfenster(h, s, S2, (2.0, 3.95), 0.45, 0.95, 0.85)
            kellerfenster(h, s, W, aW, 0.45, 0.95, 0.85)
            freitreppe(h, s, O, aO[1], 1.70, 1.04, stufen=6)
            for f, x in ((N, (0.15, LN - 0.15)), (S1, (5.30,)), (S2, (L2 - 0.15,))):
                fallrohre(h, s, f, x, T)
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=P, rueckreihen=yg, zutaten=[oben])


G35 = {"Iezh": (["Iezh"], "408_5654", grumbacher35)}
