"""Burgkstraße 1, Wohnhaus an der Ecke zur Kesselsdorfer Straße (nach 2010).

Eingemessen (0,6 bis 2,2 px) aus drei Fotos, alle nur angesehen: 17.6.2.40-040301 der Serie „Stadtbildfotografie Dresden“ (April 2022, Wikimedia Commons, Nord- und Nordostfront) und
zwei Straßenbilder von KartaView (Folge 170399, 15.05.2017, Kesselsdorfer Seite). Attika 15,5 m, Terrassenbrüstung 13,0 m und Dachaufbauten nach DOM1, Terrassen und Balkone nach den Orthophotos 2015 bis 2025.
„B1“ ist die Hausnummer als Fassadengrafik.
ANNAHME: Fenster der weißen West-, Südwest- und Hofseiten, Türen hinter den Balkonen, Tiefe der Loggien, Ladeninneres
"""
import math

import numpy as np

from bau import fenster, leibung, wand
from fotos22 import flach
from haus import R0, UP, auf, e, flaeche, kiste, oeffnung, rahmen, scheibe, spann, st, v
from modern import geschoss

T, BODEN, ATTIKA = 13.0, 12.30, 15.5
SW, SO, N, NW = (-2250.84, 655.2), (-2232.03, 642.33), (-2249.88, 616.24), (-2263.6, 619.35)
WS, IN, IS, SN = (-2260.76, 631.88), (-2255.27, 630.44), (-2247.77, 641.4), (-2256.29, 647.23)
HOF = "Putzweiss"


def innen(f, t):
    """Gerade der Front f, um t nach innen versetzt"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    return np.asarray(f[0]) + np.array([u[1], -u[0]]) * t, u


def schnitt(a, b):
    (p, u), (q, w) = a, b
    return tuple(p + u * np.linalg.solve(np.array([u, -w]).T, q - p)[0])


def ebene(h, s, P, y, stoff):
    d = flach([tuple(p) for p in P], y)
    for i in range(0, len(d), 9):
        flaeche(h.netze[s], stoff, [v(h.lokal((d[i + k], 0))[0], y, h.lokal((0, d[i + k + 2]))[1]) for k in (0, 3, 6)], st(0.45, 0.0), UP)


def loggia(tief=1.5, tuer=1.1):
    """Weiß geputzte Loggia hinter der bündigen Öffnung"""
    def bau(h, s, R, o):
        n, (x0, x1, y0, y1), t = h.netze[s], spann(o), tief if s < 2 else 0.3
        leibung(n, HOF, R, o, t, st(0.40, 0.0, 0.75))
        q = oeffnung((x0 + x1) / 2, tuer, y0 + 0.02, y1 - 0.12)
        wand(n, HOF, R0(R, t), [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], [q], st(0.36, 0.0, 0.7))
        scheibe(n, R0(R, t), q, s, "Fensterweiss", (x0, y0, 7), "zwei", tief=0.0)
    return bau


def glas(senk=(), waag=(), tief=0.12, raum=1, rahmen_="Fensterweiss"):
    """Verglasung in weißer Leibung, senk in Anteilen der Breite, waag in Höhen"""
    def bau(h, s, R, o):
        n, t = h.netze[s], tief if s < 2 else 0.0
        if s < 2:
            leibung(n, HOF, R, o, tief, st(0.40, 0.0, 0.8))
        fenster(n, R, o, t, rahmen_, "GlasHaus", senk, waag, 0.055, 0.05, s, 0.4, raum)
    return bau


def eingang(h, s, R, o):
    """Eingangsnische: weiße Lamellenwände, dazwischen die verglasten Türen hinter dunklen Stäben"""
    n, (x0, x1, y0, y1) = h.netze[s], spann(o)
    t = 0.55 if s < 2 else 0.0
    a, b, tiefer = x0 + 1.95, x0 + 6.85, 1.15
    if s < 2:
        leibung(n, HOF, R, o, t, st(0.38, 0.0, 0.75))
    H = R0(R, t)
    for p, q in ((x0, a), (b, x1)):
        wand(n, HOF, H, [(p, y0), (q, y0)], [(p, y1), (q, y1)], [], st(0.40, 0.0, 0.85))
        if s < 2:
            m = round((q - p) / (0.13 if s == 0 else 0.40))
            for i in range(m):
                c = p + (i + 0.5) * (q - p) / m
                kiste(n, "Fensterweiss", H, c - (0.035 if s == 0 else 0.10), c + (0.035 if s == 0 else 0.10), y0 + 0.02, y1 - 0.02, -0.08, 0.0)
    tor = oeffnung((a + b) / 2, b - a, y0, y1)
    if s < 2:
        leibung(n, HOF, H, tor, tiefer, st(0.34, 0.0, 0.6))
    fenster(n, H, tor, tiefer if s < 2 else 0.0, "Ladengrau", "GlasHaus", (0.25, 0.5, 0.75), (y0 + 2.2,), 0.055, 0.05, s, 0.5, 1)
    if s == 0:
        for i in range(1, 16):
            kiste(n, "Ladengrau", H, a + i * 0.155 - 0.02, a + i * 0.155 + 0.02, y0 + 0.03, y1 - 0.02, 0.02, 0.08)


def hausnummer(h, s, f):
    """B1 in hellgrauer Farbe neben dem Eckladen"""
    n, R, t = h.netze[s], rahmen(h, f), -0.006 if s < 2 else -0.02
    zeig = lambda P: flaeche(n, "Attika", [R.p(x, y, t) for x, y in P], st(0.5, 0.0), R.a)                             # noqa: E731
    zeig([(1.67, 0.76), (2.05, 0.76), (2.05, 2.87), (1.67, 2.87)])
    k = 8 if s == 0 else 4
    for (ya, yb), (ia, ib), xa, xi in (((1.72, 2.87), (2.00, 2.63), 3.20, 2.86), ((0.76, 2.00), (1.04, 1.72), 3.30, 2.94)):
        bogen_ = lambda y0, y1, x, c: [(2.05, y1)] + [(c + (x - c) * math.sin(math.pi * i / k), (y0 + y1) / 2 + (y1 - y0) / 2 * math.cos(math.pi * i / k)) for i in range(k + 1)] + [(2.05, y0)]      # noqa: E731
        A, B = bogen_(ya, yb, xa, 2.68), bogen_(ia, ib, xi, 2.60)
        for i in range(len(A) - 1):
            zeig([A[i], A[i + 1], B[i + 1], B[i]])
    zeig([(3.92, 0.76), (4.33, 0.76), (4.33, 2.87), (3.92, 2.87)])
    zeig([(3.61, 2.46), (3.73, 2.22), (3.92, 2.38), (3.92, 2.87)])


def balkone(h, s, f, x0, x1, tief, hoehen, tueren):
    """Weiß geputzte Balkone mit geschlossener Brüstung"""
    n, R = h.netze[s], rahmen(h, f)
    for y in hoehen:
        kiste(n, HOF, R, x0, x1, y - 0.20, y + 0.02, -tief, 0.0)
        for a, b, t0, t1 in ((x0, x1, -tief, -tief + 0.12), (x0, x0 + 0.12, -tief + 0.12, 0.0), (x1 - 0.12, x1, -tief + 0.12, 0.0)):
            kiste(n, HOF, R, a, b, y + 0.02, y + 0.86, t0, t1)
            if s < 2:
                kiste(n, "Attika", R, a - 0.015, b + 0.015, y + 0.86, y + 0.89, t0 - 0.015, t1 + (0.015 if t1 < 0 else 0.0))


def burgk1(h):
    """Burgkstraße 1, siehe burgk1.py"""
    K, L, R_, W, H1, H2, H3, S_ = [SW, SO], [SO, N], [N, NW], [NW, WS], [WS, IN], [IN, IS], [IS, SN], [SN, SW]
    alle = [K, L, R_, W, H1, H2, H3, S_]
    reihen = lambda stoff: [dict(y=y, stoff=stoff, br=br, fh=1.45, gewaende=None, leibung=HOF) for y, br in ((0.0, 1.25), (2.95, 1.25), (5.90, 1.23), (8.85, 1.21))]       # noqa: E731
    grund = dict(sockel=0.10, rahmen="Fensterweiss", teilung="zwei", oben=T, b=2.0)
    braun, weiss = {**grund, "sockelstoff": "Putzbraun", "reihen": reihen("Putzbraun")}, {**grund, "sockelstoff": "Putzgrau", "reihen": reihen(HOF)}
    fe = lambda a, b, eg=True, **k: e((a + b) / 2, b=b - a, **k, **({} if eg else {"je": {0: dict(art="-")}}))             # noqa: E731

    def loch(a, b, y0, y1, bau, g):
        """Öffnung mit eigenem Inhalt im Geschoss g, Höhen über dem Hausfuß"""
        zu = {i: dict(art="-") for i in range(4)}
        r = braun["reihen"][g]
        zu[g] = dict(art="loch", bau=bau, br=y0 - r["y"], fh=y1 - y0)
        return e((a + b) / 2, b=b - a, je=zu)
    sohlen = [r["y"] + r["br"] for r in braun["reihen"]]
    log = [loch(10.37, 12.17, y, y + 1.45, loggia(), g) for g, y in enumerate(sohlen) if g]
    achsen = {
        id(K): [fe(6.16, 9.27, False), fe(12.25, 13.49, False, teilung="einfach"), fe(15.06, 17.93, False, teilung="einfach"), fe(19.65, 21.72, False)] + log
        + [loch(6.25, 10.70, 0.05, 2.80, glas((0.22, 0.45), (2.35,)), 0), loch(10.82, 12.62, 0.05, 2.80, glas((0.5,), (2.25,), 0.90), 0), loch(12.74, 15.80, 0.05, 2.80, glas(), 0),
           loch(19.60, 22.49, 0.05, 2.80, glas((0.10,)), 0)],
        id(L): [fe(4.77, 6.78, False), fe(7.81, 9.80, False), fe(12.74, 15.04, False), fe(16.51, 18.91, False), fe(20.28, 22.31, False), fe(23.72, 25.76), fe(27.47, 29.86),
                loch(0.30, 0.95, 0.05, 2.80, glas(), 0), loch(7.95, 21.40, 0.05, 2.78, eingang, 0)],
        id(R_): [fe(2.60, 4.57), fe(6.17, 8.15), fe(9.75, 12.07)],
        id(W): [fe(2.0, 3.4), fe(5.6, 7.0), e(11.0, b=1.8, je={g: dict(br=0.35, fh=2.30) for g in (1, 2, 3)})],
        id(H1): [fe(0.9, 3.3)],
        id(H2): [fe(1.2, 2.6), e(5.4, b=1.6, je={g: dict(br=0.35, fh=2.30) for g in (1, 2, 3)}), e(8.0, b=1.6, je={g: dict(br=0.35, fh=2.30) for g in (1, 2, 3)}), fe(10.6, 12.0)],
        id(H3): [fe(2.4, 4.0), fe(6.4, 8.0)],
        id(S_): [e(2.4, b=2.2, je={g: dict(br=0.35, fh=2.30) for g in (1, 2, 3)}), fe(6.1, 7.9)],
    }
    for f in alle:
        h.front(*f, {**(braun if f in (K, L, R_) else weiss), "achsen": achsen[id(f)]})
    for b in h.teile:
        b["roof"], b["gables"], b["eave"] = [], [], T + h.ref - b["ref"]
    # Staffelgeschoss: bündig an der Ecke Kesselsdorfer Straße, an der Nordfront und zum Hof, sonst hinter Terrassen
    k_, l_, w_, h_, s_ = innen(K, 1.25), innen(L, 1.39), innen(W, 0.90), innen(H1, 1.0), innen(S_, 1.40)
    lk, ll, lr = 9.70, 9.74, 1.46
    P = [schnitt(k_, s_), tuple(k_[0] + k_[1] * lk), auf(K, lk), SO, auf(L, ll), tuple(l_[0] + l_[1] * ll), schnitt(l_, innen(R_, 0.0)), schnitt(w_, innen(R_, 0.0)),
         schnitt(w_, h_), schnitt(h_, innen(H2, 0.0)), IS, schnitt(innen(H3, 0.0), s_)]
    lr = math.dist(N, P[6])
    o_ = lambda a, b, y0=13.04, y1=14.50: oeffnung((a + b) / 2, b - a, y0, y1)                                       # noqa: E731
    f_ = lambda i: [P[i], P[(i + 1) % 12]]                                                                          # noqa: E731
    d7 = lambda a, b: (o_(a - lr, b - lr), glas((0.26, 0.45, 0.55, 0.74), raum=0))                                     # noqa: E731
    # Fenster hinter der Terrasse der Nordostfront, Lage bei 1,39 m Rücksprung aus dem Foto
    nordost = [(11.1, 12.7, "zwei"), (13.9, 14.55, "einfach"), (16.75, 17.4, "einfach"), (19.3, 21.05, "zwei"), (23.5, 25.3, "zwei"), (27.8, 29.1, "zwei")]
    hinten = [(o_(a - ll, b - ll), t) for a, b, t in nordost]
    plan = [
        (f_(0), BODEN, HOF, [(o_(1.4, 3.8, 12.36), "zwei"), (o_(5.0, 6.6, 12.36), "zwei")]), (f_(1), BODEN, HOF, []),
        (f_(2), T, "Putzbraun", [(o_(11.0 - lk, 15.2 - lk), "zwei"), (o_(17.16 - lk, 21.73 - lk), "drei_")]),
        (f_(3), T, "Putzbraun", [(o_(0.50, 2.24), loggia(1.6, 0.9)), (o_(5.67, 8.90), "zwei")]), (f_(4), BODEN, HOF, []), (f_(5), BODEN, HOF, hinten),
        (f_(6), T, "Putzbraun", [d7(3.28, 7.08), (o_(9.45 - lr, 11.37 - lr), "zwei")]), (f_(7), BODEN, HOF, [(o_(2.0, 3.6), "zwei"), (o_(6.5, 8.1), "zwei")]),
        (f_(8), BODEN, HOF, [(o_(1.2, 3.2, 12.36), "zwei")]), ([P[9], IN], BODEN, HOF, []), (H2, T, HOF, [(o_(5.4 - 0.8, 5.4 + 0.8), "zwei"), (o_(8.0 - 0.8, 8.0 + 0.8), "zwei")]), (f_(10), T, HOF, [(o_(5.6, 7.0), "zwei")]), (f_(11), BODEN, HOF, [(o_(2.4, 4.4, 12.36), "zwei")])]

    def oben(h, s):
        n = h.netze[s]
        for f, y, stoff, lo in plan:
            geschoss(h, s, f, y, ATTIKA, stoff, [(o, glas((0.34, 0.67), raum=0) if t == "drei_" else t) for o, t in lo], "Fensterweiss", bank="Fensterweiss" if s == 0 else None)
        ebene(h, s, P, 15.12, "Attika")
        for i in range(12):                       # Attika: heller Blechrand
            R, L_ = rahmen(h, f_(i)), math.dist(*f_(i))
            kiste(n, "Attika", R, -0.02, L_ + 0.02, ATTIKA, ATTIKA + 0.05, -0.03, 0.34)
            flaeche(n, HOF, [R.p(0, 15.1, 0.32), R.p(L_, 15.1, 0.32), R.p(L_, ATTIKA + 0.01, 0.32), R.p(0, ATTIKA + 0.01, 0.32)], st(0.4, 0.0), -R.a)
        # Terrassen mit Brüstung
        for Q in ([SW, auf(K, lk), P[1], P[0]], [SN, SW, P[0], P[11]], [auf(L, ll), N, P[6], P[5]], [P[7], NW, WS, P[8]], [P[8], WS, IN, P[9]]):
            ebene(h, s, Q, BODEN, "Dachbahn")
        for f, a, b in ((K, 0.0, lk), (L, ll, math.dist(*L)), (R_, 0.0, lr), (R_, math.dist(N, P[7]), math.dist(*R_)), (W, 0.0, math.dist(*W)), (H1, 0.0, math.dist(*H1)), (H3, math.dist(IS, P[11]), math.dist(*H3)), (S_, 0.0, math.dist(*S_))):
            R, a, b = rahmen(h, f), a + 0.012, b - 0.012             # Enden bleiben hinter der Nachbarfront
            kiste(n, HOF, R, a, b, BODEN - 0.05, T - 0.012, 0.004, 0.20)
            kiste(n, "Attika", R, a, b, T - 0.012, T + 0.025, -0.025, 0.22)
        hausnummer(h, s, L)
        if s < 2:
            for f, y0, y1, a, b in ((K, 0.05, 2.80, 22.49, math.dist(*K)), (L, 0.05, 2.80, 0.0, 0.30)):      # helle Eckstütze des Ladens
                kiste(n, HOF, rahmen(h, f), a, b, y0, y1, -0.012, 0.0)
            for f in alle[:3]:                    # weiße Fensterbänke
                R = rahmen(h, f)
                for ax in achsen[id(f)]:
                    for g, y in enumerate(sohlen):
                        art = ax.get("je", {}).get(g, {}).get("art")
                        if art == "-" or (art == "loch" and g == 0):
                            continue
                        kiste(n, "Fensterweiss", R, ax["x"] - ax["b"] / 2 - 0.03, ax["x"] + ax["b"] / 2 + 0.03, y - 0.05, y, -0.05, 0.0)
            R = rahmen(h, K)                      # breites Fenster der Kesselsdorfer Seite: Feld zwischen den Flügeln, Teilung rechts
            for y in sohlen[1:]:
                kiste(n, "Attikagrau", R, 15.86, 16.52, y, y + 1.45, 0.06, 0.17)
                kiste(n, "Fensterweiss", R, 17.155, 17.245, y, y + 1.45, 0.08, 0.17)
            R = rahmen(h, L)                      # Fallrohr mit Kasten
            kiste(n, "Eisengrau", R, 22.92, 23.22, 11.90, 12.25, -0.26, 0.0)
            n.rohr("Eisengrau", [R.p(23.07, 11.95, -0.10), R.p(23.07, 0.0, -0.10)], 0.055, 6, enden=False)
        balkone(h, s, W, 9.55, 12.70, 1.30, (3.28, 6.23, 9.18), ())
        balkone(h, s, H2, 3.90, 9.35, 1.60, (3.28, 6.23, 9.18, 12.13), ())
        balkone(h, s, S_, 0.60, 4.20, 1.50, (3.28, 6.23, 9.18), ())
        # Dach: Aufzugsköpfe, Lichtkuppeln, Lüfter
        ort = lambda x, z, y: v(h.lokal((x, z))[0], y, h.lokal((x, z))[1])                                            # noqa: E731
        ul, ur = np.subtract(SO, SW) / math.dist(SW, SO), np.subtract(N, NW) / math.dist(N, NW)
        n.quader(HOF, ort(-2250.2, 644.0, 15.58), (2.6, 0.92, 2.7), v(ul[0], 0, ul[1]))
        n.quader(HOF, ort(-2252.6, 627.0, 15.56), (2.3, 0.88, 1.7), v(ur[0], 0, ur[1]))
        if s < 2:
            for x, z, u in ((-2255.8, 625.4, ur), (-2253.6, 623.9, ur), (-2246.0, 637.0, ul), (-2242.4, 638.9, ul), (-2244.7, 640.4, ul)):
                n.quader("Attika", ort(x, z, 15.22), (1.25, 0.22, 1.25), v(u[0], 0, u[1]))
                n.quader("GlasHaus", ort(x, z, 15.35), (1.05, 0.06, 1.05), v(u[0], 0, u[1]))
            for x, z in ((-2246.7, 632.0), (-2240.3, 638.9)):
                n.rohr("Gittergrau", [ort(x, z, 15.1), ort(x, z, 15.62)], 0.24, 8)
    return dict(traufe=T, dach="Dachbahn", mansarde=False, rueckwand=HOF, rueckreihen=(0.0, 2.95, 5.90), zutaten=[oben])


BURGK1 = {"Burgkstrasse1": (["DESNATP16f00004C"], "408_5654", burgk1)}
