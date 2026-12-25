"""Burgkstraße 13, Wohnhaus um 1995 zwischen dem Parkplatz an der Stollestraße und Nr. 15.

Foto 17.6.2.40-040300 der Serie „Stadtbildfotografie Dresden“ (21.04.2022, Wikimedia Commons, nur angesehen) zeigt Süd- und Ostfront, mit Grundriss, Gelände und Dachtraufe des DOM1 entzerrt (0,5 px):
Geschosshöhe 2,81 m, Attika 11,74 m, Traufe des Blechdachs 14,0 m, First 16,4 m. Dach, Balkone der Westseite und Vordächer nach den Orthophotos 2015 bis 2025.
ANNAHME: Westfront spiegelbildlich zur Ostfront, Fenster und Haustür der Nordfront, Ostfenster des Staffelgeschosses
"""
import math

import numpy as np

from haus import UP, e, flaeche, kiste, oeffnung, rahmen, st, v
from modern import boden, fugen, gelaender, geschoss, parallel, plattenbalkon
from nachbarn import fallrohre

T, TERRASSE, TRAUFE, FIRST = 11.74, 11.50, 14.0, 16.41
SW, SO, NO, NW = (-2299.59, 487.15), (-2284.61, 483.68), (-2288.03, 468.92), (-2303.04, 472.41)


def burgk13(h):
    """Burgkstraße 13, siehe burgk13.py"""
    A, B, C = [SW, (-2294.86, 486.05)], [(-2294.75, 486.54), (-2289.25, 485.27)], [(-2289.36, 484.77), SO]
    D, E, F = [SO, (-2285.4, 480.27)], [(-2284.91, 480.15), (-2286.74, 472.22)], [(-2287.23, 472.33), NO]
    G, H, I = [NO, (-2290.46, 469.49)], [(-2290.58, 469.0), (-2300.69, 471.37)], [(-2300.58, 471.84), NW]
    J, K, M = [NW, (-2302.39, 475.19)], [(-2302.87, 475.31), (-2300.87, 483.85)], [(-2300.40, 483.73), SW]
    alle = [A, B, C, D, E, F, G, H, I, J, K, M]
    W = dict(sockel=0.10, sockelstoff="Sockelstein", rahmen="Fensterblau", tuer="Tuerblau", teilung="zwei", b=0.77, oben=T, reihen=[
        dict(y=0.0, stoff="PutzHell", br=1.05, fh=1.33, gewaende=None), dict(y=3.03, stoff="PutzHell", br=0.85, fh=1.33, gewaende=None),
        dict(y=5.86, stoff="PutzHell", br=0.85, fh=1.31, gewaende=None), dict(y=8.68, stoff="PutzHell", br=0.86, fh=1.30, gewaende=None)])
    tuer = {1: dict(br=-0.09, fh=2.27), 2: dict(br=-0.11, fh=2.26), 3: dict(br=-0.12, fh=2.27)}
    schmal = lambda b: {g: dict(b=b, teilung="einfach") for g in range(4)}                                           # noqa: E731
    haus = {5: dict(art="tuer", b=1.30, ab=0.15, bis=2.38, x=5.19, tuerglas=True)}
    plan = [(A, (1.22, 3.97), ()), (B, (), (2.20, 3.48)), (C, (0.88, 3.64), ()), (D, (), ()), (E, (6.27,), (3.20, 4.48)), (F, (), ()), (G, (1.25,), ()), (H, (1.55, 3.55, 6.85, 8.85), ()), (I, (1.25,), ()),
            (J, (), ()), (K, (2.50,), (4.29, 5.57)), (M, (), ())]
    enge = {id(D): (1.33, 0.68), id(F): (2.17, 0.68), id(J): (1.43, 0.68), id(M): (2.18, 0.68)}
    offen = {}
    for f, fenster, tueren in plan:
        ax = [e(x, **({"b": 0.60} if f in (E, K) else {})) for x in fenster] + [e(x, je=tuer) for x in tueren]
        if id(f) in enge:
            ax.append(e(enge[id(f)][0], je=schmal(enge[id(f)][1])))
        if f is H:
            ax.append(e(5.19, je={0: haus[5], **{g: dict(b=1.10, br=0.0, fh=1.35) for g in (1, 2, 3)}}))
        h.front(*f, {**W, "achsen": ax})
        offen[id(f)] = [(x - 0.39, x + 0.39, 1.05, 2.38) for x in (*fenster, *tueren)] + ([(4.54, 5.84, 0.15, 2.38)] if f is H else []) + ([(enge[id(f)][0] - 0.34, enge[id(f)][0] + 0.34, 1.05, 2.38)] if id(f) in enge else [])
    for b in h.teile:
        b["roof"], b["gables"], b["eave"] = [], [], T + h.ref - b["ref"]
    ring = [p for f in alle for p in f]
    ring = [p for i, p in enumerate(ring) if p != ring[i - 1]]
    kern = [SW, SO, NO, NW]
    staffel = parallel(kern, [1.02, 1.02, 1.02, 1.15])
    S_, O_, N_, W_ = (list(p) for p in zip(staffel, staffel[1:] + staffel[:1]))

    def oben(h, s):
        n = h.netze[s]
        L3 = lambda p, y: v(h.lokal(p)[0], y, h.lokal(p)[1])                                                          # noqa: E731
        for f in alle:
            R, L = rahmen(h, f), math.dist(*f)
            kiste(n, "PutzHell", R, 0.0, L, TERRASSE - 0.05, T - 0.015, 0.004, 0.22)
            kiste(n, "Eisengrau", R, -0.02, L + 0.02, T - 0.015, T + 0.02, -0.04, 0.25)
            fugen(h, s, f, [3.26 - 0.235 * i for i in range(13)], offen[id(f)])
        for f, fenster, _ in plan:                # dunkle Fensterbänke
            if s < 2:
                b = 0.60 if f in (E, K) else 0.77
                xs = [(x, b) for x in fenster] + ([enge[id(f)]] if id(f) in enge else [])
                for x, b in xs:
                    for y in (1.05, 3.88, 6.71, 9.54):
                        kiste(n, "Eisengrau", rahmen(h, f), x - b / 2 - 0.03, x + b / 2 + 0.03, y - 0.05, y, -0.06, 0.0)
        boden(h, s, ring, TERRASSE, "Dachbahn")
        gelaender(h, s, parallel(ring, 0.10), T + 0.02, hoch=0.92, zu=True)
        # Staffelgeschoss unter dem auskragenden Blechdach
        a0 = float(np.dot(np.subtract(S_[0], SW), np.subtract(SO, SW) / math.dist(SW, SO)))
        tuer_ = lambda x, b=0.76, t="zwei": (oeffnung(x - a0, b, TERRASSE + 0.12, 13.78), t)                          # noqa: E731
        geschoss(h, s, S_, TERRASSE, TRAUFE, "PutzHell", [tuer_(2.33), tuer_(3.61), tuer_(7.78, 2.54, "laden"), tuer_(11.93), tuer_(13.17)], "Fensterblau")
        for f in (O_, W_, N_):
            L = math.dist(*f)
            geschoss(h, s, f, TERRASSE, TRAUFE, "PutzHell", [(oeffnung(x * L, 0.76, TERRASSE + 0.12, 13.78), "zwei") for x in (0.22, 0.42, 0.62, 0.82)] if f is not N_ else [(oeffnung(x * L, 0.76, 12.4, 13.78), "zwei") for x in (0.2, 0.8)], "Fensterblau", bank="Eisengrau")
        dach(h, s, L3)
        if s < 2:
            for x in (0.37, 5.45):                # Stützen des Vordachs an der Südseite
                p = rahmen(h, B).p(x, T, 0.10)
                n.rohr("Eisengrau", [p, p + UP * (TRAUFE - T)], 0.045, 6, enden=False)
        # Balkone an drei Seiten, darüber Lamellendächer
        for f, x0, x1, t, w0, w1 in ((B, 1.42, 4.22, 1.30, 1.30, 4.35), (E, 0.68, 5.20, 1.10, 0.68, 5.20), (K, 3.57, 8.09, 1.10, 3.57, 8.09)):
            R = rahmen(h, f)
            for y in (2.97, 5.74, 8.55):
                plattenbalkon(h, s, f, x0, x1, y, t, felder=(3 if f is B else 5, 1), seil=2.5)
            if s < 2:
                for x in (w0, w1):
                    n.rohr("Eisengrau", [R.p(x, 2.8, -0.07), R.p(x, 11.08, -0.07)], 0.045, 6, enden=False)
            for x in (w0, (w0 + w1) / 2, w1):
                n.rohr("Gittergrau", [R.p(x, 11.06, 0.0), R.p(x, 10.88, -t)], 0.025, 4)
            for i in range(6 if s < 2 else 2):
                q = i / (5 if s < 2 else 1)
                kiste(n, "Gittergrau", R, w0 - 0.03, w1 + 0.03, 11.07 - 0.18 * q, 11.09 - 0.18 * q, -t * q - 0.10, -t * q)
        fallrohre(h, s, A, (0.45,), T)
        fallrohre(h, s, C, (4.33,), T)
        if s < 2:                                 # Fallrohre führen vor der Terrasse bis zur Traufe
            for f, x in ((A, 0.45), (C, 4.33)):
                n.rohr("Rinne", [rahmen(h, f).p(x, T - 0.2, -0.10), rahmen(h, f).p(x, TRAUFE, -0.10)], 0.05, 6, enden=False)
    return dict(traufe=T, dach="Blechgrau", mansarde=False, rueckwand="PutzHell", rueckreihen=(0.0, 3.03, 5.86), zutaten=[oben])


def dach(h, s, L3):
    """Flach geneigtes Zeltdach aus Blech über der Terrasse, Untersicht verbrettert, mit Lüfterkasten und Empfangsschüssel"""
    n, K = h.netze[s], [SW, SO, NO, NW]
    K = parallel(K, -0.04)
    spitze = (-2293.85, 478.05)
    for p, q in zip(K, K[1:] + K[:1]):
        u = np.subtract(q, p) / math.dist(p, q)
        a = v(-u[1], 0, u[0])
        flaeche(n, "Blechgrau", [L3(p, TRAUFE + 0.08), L3(q, TRAUFE + 0.08), L3(spitze, FIRST)], st(0.5, 0.0), UP)
        flaeche(n, "Eisengrau", [L3(p, TRAUFE - 0.08), L3(q, TRAUFE - 0.08), L3(q, TRAUFE + 0.08), L3(p, TRAUFE + 0.08)], st(0.4, 0.0), a)
        if s < 2:
            R = rahmen(h, (p, q))
            kiste(n, "Rinne", R, 0.0, math.dist(p, q), TRAUFE - 0.06, TRAUFE + 0.05, -0.12, 0.0)
            n.rohr("Eisengrau", [L3(p, TRAUFE + 0.10), L3(spitze, FIRST + 0.02)], 0.03, 4, enden=False)
            L = math.dist(p, q)                   # Stehfalze
            for i in range(1, round(L / 0.6) if s == 0 else 1):
                x = i * L / round(L / 0.6)
                w = 1 - abs(2 * x / L - 1)
                c = np.array(p) + u * x
                m = np.array(spitze) - (np.array(p) + np.array(q)) / 2
                n.rohr("Blechgrau", [L3(c, TRAUFE + 0.09), L3(c + m * w, TRAUFE + 0.09 + (FIRST - TRAUFE - 0.08) * w)], 0.014, 3, enden=False)
    flaeche(n, "Kiesbraun", [L3(p, TRAUFE - 0.07) for p in K], st(0.4, 0.0), -UP)
    quer = v(0.974, 0, -0.226)
    n.quader("Eisengrau", L3((-2294.6, 476.0), 16.15), (1.25, 0.55, 0.50), quer)
    n.quader("Blechgrau", L3((-2294.6, 476.9), 16.25), (1.45, 0.30, 1.35), quer)
    # Schüssel, rund 1,25 m, nach Süden
    c = L3((-2293.2, 478.9), 17.0)
    if s < 2:
        n.rohr("Gittergrau", [L3((-2293.2, 478.7), 15.9), c], 0.04, 5)
        k = 16 if s == 0 else 8
        a = v(0.15, 0.45, 0.88) / np.linalg.norm((0.15, 0.45, 0.88))
        x_ = np.cross(UP, a) / np.linalg.norm(np.cross(UP, a))
        y_ = np.cross(a, x_)
        K_ = [c + a * 0.16 + (x_ * math.cos(2 * math.pi * i / k) + y_ * math.sin(2 * math.pi * i / k)) * 0.62 for i in range(k)]
        for i in range(k):
            for vz in (1, -1):
                flaeche(n, "Blechgrau", [c, K_[i], K_[(i + 1) % k]], st(0.5, 0.0), a * vz)
        n.rohr("Gittergrau", [K_[k * 3 // 4], c + a * 0.62], 0.012, 3)
        n.quader("Eisengrau", c + a * 0.62, (0.10, 0.10, 0.12), x_)


BURGK13 = {"GWUU": (["GWUU"], "408_5654", burgk13)}
