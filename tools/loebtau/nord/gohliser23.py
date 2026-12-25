"""Gohliser Straße 23, Eckhaus zur Grumbacher Straße: roter Klinker mit gelben Bändern, Sandsteingewänden, Mansarddach und Eckbau mit Attika.

Das Foto 17.6.2.40-040293 der Serie „Stadtbildfotografie Dresden“ (21.04.2022, Wikimedia Commons, nur angesehen) zeigt im Hintergrund die Westseite und schräg die Südfront. Entzerrt mit Grundriss, Gelände,
First aus dem DOM1 und der Turmspitze von Gohliser Straße 24 (1,1 px): Traufe 11,95 m, Knick 14,46 m, Attika 15,3 m. Gauben, Balkone, Weg und Nordfront nach den Orthophotos 2009 bis 2025, Dachneigung nach dem DOM1.
Das LoD2 führt Mansarde und Wand als eine Fläche bis 14,5 m. ANNAHME: Erdgeschoss, Sockel und Haustür, Fenster der Ostfront (Achsen der Gauben) und des Eckbaus, Verdachungen der Ostfront, unterer Hofbalkon
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon

from dach import _halb
from gohliser import neue_ecken
from haus import UP, e, flaeche, kiste, prisma, rahmen, st, v
from nachbarn import fallrohre
from platz import giebelchen, konsole

T, KNICK, TIEF, STEIG, K, G, F = 11.95, 14.46, 0.93, 0.55, "KlinkerOrange", "Klinkergelb", "Fensterweiss"
ATTIKA, KRANZ = 15.30, 14.62


def schnitt(p, u, q, w):
    """Schnittpunkt zweier Geraden (Punkt, Richtung)"""
    a = np.linalg.solve(np.array([u, -np.asarray(w)]).T, np.subtract(q, p))
    return np.asarray(p) + np.asarray(u) * a[0]


def innenring(P, d):
    """Vieleck mit gleicher Eckenzahl, jede Kante um d nach innen versetzt. P läuft von außen gesehen von links nach rechts"""
    k = []
    for p, q in zip(P, P[1:] + P[:1]):
        u = np.subtract(q, p) / math.dist(p, q)
        k.append((np.asarray(p) + np.array([u[1], -u[0]]) * d, u))
    return [schnitt(*k[i - 1], *k[i]) for i in range(len(P))]


class Walm:
    """Oberes Dach: je Flügel die kleinste seiner Traufebenen, sichtbar bleibt der höhere Flügel"""

    def __init__(self, fluegel, steig=STEIG, knick=KNICK):
        self.koerper, self.knick = [], knick
        for linien in fluegel:                    # Traufkanten (p, q) auf Höhe KNICK, im Umlauf
            E, U = [], []
            for p, q in linien:
                u = np.subtract(q, p) / math.dist(p, q)
                n = np.array([u[1], -u[0]])
                E.append((*(n * steig), knick - float(np.dot(n, p)) * steig))
                U.append((np.asarray(p), u))
            self.koerper.append((Polygon([schnitt(*U[i - 1], *U[i]) for i in range(len(U))]), E))

    def hoehe(self, p):
        return max((min(a * p[0] + b * p[1] + c for a, b, c in E) for G_, E in self.koerper), default=self.knick)

    def kante(self, a, c):
        """Verlauf der Dachfläche über der Knickkante a-c: [(Anteil, Höhe)] mit den Knickpunkten"""
        W = [(t, max(self.knick, self.hoehe(np.asarray(a) + (np.asarray(c) - a) * t))) for t in np.linspace(0.0, 1.0, 81)]
        P = [W[0]]
        for i in range(1, 80):
            if abs(W[i - 1][1] - 2 * W[i][1] + W[i + 1][1]) > 1e-4:
                P.append((W[i][0], W[i][1] + 0.01))
        return [*P, W[-1]]

    def dreiecke(self, umriss):
        D = []
        for i, (P0, E) in enumerate(self.koerper):
            for j, ebene in enumerate(E):
                P = P0.intersection(umriss)
                for g in E[:j] + E[j + 1:]:
                    P = _halb(P, *(np.subtract(g, ebene) + (0, 0, 1e-9)))
                for k, (P2, E2) in enumerate(self.koerper):
                    if k != i and not P.is_empty:
                        Q = P2
                        for g in E2:
                            Q = _halb(Q, *(np.subtract(g, ebene) + (0, 0, -1e-6 if k > i else 1e-6)))
                        P = P.difference(Q) if not Q.is_empty else P
                for V in getattr(P, "geoms", [P]):
                    if V.geom_type == "Polygon" and V.area > 1e-3:
                        for d in shapely.constrained_delaunay_triangles(V.simplify(1e-4)).geoms:
                            for x, z in list(d.exterior.coords)[:3]:
                                D += [x, ebene[0] * x + ebene[1] * z + ebene[2], z]
        return D


def baender(h, s, f, offen):
    """Gelbe Klinkerbänder zwischen den Gewänden, Zahnschnitt über dem Gurtgesims. offen: [(x0, x1, y0, y1)]"""
    if s == 2:
        return
    L = math.dist(*f)
    for y, d in ((11.30, 0.13), (10.72, 0.16), (8.87, 0.14), (7.50, 0.16), (5.60, 0.15), (5.02, 0.14), (4.37, 0.18)):
        x = 0.0
        for a, c in sorted((a, c) for a, c, u, o in offen if u < y + d and o > y) + [(L, L)]:
            if a - x > 0.05:
                h.feld(s, *f, ([(x, y), (a, y)], [(x, y + d), (a, y + d)]), G, 0.010)
                if y == 5.02 and s == 0:
                    k = max(1, round((a - x) / 0.26))
                    h.pilaster(s, *f, [(x + (a - x) * (i + 0.27) / k, x + (a - x) * (i + 0.73) / k, y + 0.01, y + d - 0.01) for i in range(k)], G, 0.05)
            x = max(x, c)


def bogen(h, s, f, x, y, halb, stich, dick, stoff, vor_):
    """Flacher Bogen über einem Fenster"""
    if s == 2:
        return
    k = 6 if s == 0 else 3
    P = [(x + halb * math.cos(math.pi * i / k), y + stich * math.sin(math.pi * i / k)) for i in range(k + 1)]
    for a, b in zip(P, P[1:]):
        prisma(h.netze[s], stoff, rahmen(h, f), [a, (a[0], a[1] + dick), (b[0], b[1] + dick), b], -vor_, 0.0)


def gitterbalkon(h, s, f, x0, x1, y, t, stuetzen=(), konsolen=()):
    """Platte mit senkrechtem Stabgitter, wahlweise auf Steinkonsolen oder Stahlstützen"""
    n, R, g = h.netze[s], rahmen(h, f), "Gittergrau"
    kiste(n, "Blechgrau" if stuetzen else "Sandstein", R, x0, x1, y - 0.18, y, -t, 0.0)
    if s < 2 and not stuetzen:
        kiste(n, "Sandstein", R, x0 - 0.05, x1 + 0.05, y - 0.09, y - 0.02, -t - 0.05, 0.0)
    for x in konsolen:
        konsole(n, R, x, y - 0.18, t - 0.10, s, b=0.34, hoch=0.68)
    P = [R.p(x0 + 0.05, y, 0.0), R.p(x0 + 0.05, y, -t + 0.05), R.p(x1 - 0.05, y, -t + 0.05), R.p(x1 - 0.05, y, 0.0)]
    if s == 2:
        flaeche(n, "Gitterfern", [P[1], P[2], P[2] + UP * 1.0, P[1] + UP * 1.0], st(0.5, 0.0), R.a)
        return
    for p, q in zip(P, P[1:]):
        for dy, r in ((0.09, 0.016), (1.0, 0.024)):
            n.rohr(g, [p + UP * dy, q + UP * dy], r, 4, enden=False)
        k = max(1, round(float(np.linalg.norm(q - p)) / (0.13 if s == 0 else 0.40)))
        for i in range(k + 1):
            a = p + (q - p) * i / k
            n.rohr(g, [a + UP * 0.09, a + UP * 1.0], 0.009 if s == 0 else 0.016, 3, enden=False)


def gohliser23(h):
    """Gohliser Straße 23, Ecke Grumbacher Straße, siehe gohliser23.py"""
    r5, r6, r9 = (-2443.88, 331.81), (-2444.20, 331.90), (-2440.12, 347.90)          # Risalitkante der Ostfront nach den Orthophotos 1,0 m nördlicher als im Kataster
    neue_ecken(h, [((-2443.65, 332.75), r5), ((-2443.97, 332.83), r6), ((-2440.19, 347.86), r9), ((-2440.05, 347.94), r9)])
    S, Z, E, Y, O, P = [(-2458.01, 353.99), (-2445.17, 351.06)], [(-2445.14, 351.21), (-2441.49, 350.47)], [(-2441.49, 350.47), r9], [r9, (-2441.16, 343.81)], [(-2441.26, 343.84), r6], [r5, (-2445.17, 326.62)]
    N, X, D, M, W, V = [P[1], (-2459.69, 330.25)], [(-2459.69, 330.25), (-2457.74, 337.91)], [(-2457.74, 337.91), (-2458.53, 339.38)], [(-2458.53, 339.38), (-2460.62, 339.86)], [(-2460.62, 339.86), (-2459.49, 347.51)], [(-2458.91, 347.38), S[0]]
    alle = [S, Z, E, Y, O, P, N, X, D, M, W, V]
    lang = {id(f): math.dist(*f) for f in alle}
    A = dict(sockel=1.50, sockelstoff="Quaderstein", stein="Sandstein", rahmen=F, tuer="Holzbraun", teilung="T", b=1.0, oben=T, baender=[(4.86, 0.14, 0.10)], reihen=[
        dict(y=1.50, stoff=K, br=0.95, fh=1.65, gw=0.17), dict(y=5.0, stoff=K, br=0.91, fh=1.61, gw=0.17), dict(y=8.30, stoff=K, br=0.81, fh=1.63, gw=0.17)])
    tuer = dict(br=0.10, fh=2.42)
    LO, LP, LN = lang[id(O)], lang[id(P)], lang[id(N)]
    xs, xo, xp, xn, xw = (2.10, 3.70, 6.55, 9.15, 11.65), [0.81 + 1.765 * i for i in range(7)], (0.82, 2.59, 4.35), (3.15, 7.80, 10.40, 12.85), (2.13, 4.23, 6.29)
    achsen = {id(S): xs, id(Z): (lang[id(Z)] / 2,), id(E): (lang[id(E)] / 2,), id(Y): (lang[id(Y)] / 2,), id(O): xo, id(P): xp, id(N): xn, id(X): (3.40, 6.70), id(D): (), id(M): (), id(W): xw, id(V): (3.55,)}
    tueren = {(id(S), 3.70, 0): dict(art="tuer", ab=0.85, bis=3.60, b=1.20, gw=0.20, tuerglas=True)}
    for f, x in ((S, 3.70), (X, 3.40)):
        tueren.update({(id(f), x, g): tuer for g in (1, 2)})
    B = {id(O): 0.90, id(P): 0.90}
    for f in alle:
        h.front(*f, {**A, "b": B.get(id(f), 1.0), **({"felder": [(0.0, lang[id(f)], {g: "Werkstein" for g in range(3)})]} if f is E else {}),
                     "achsen": [e(x, je={g: tueren[(id(f), x, g)] for g in range(3) if (id(f), x, g) in tueren}) for x in achsen[id(f)]]})
    umlauf_ = []
    for f in alle:
        for p in f:
            if not umlauf_ or math.dist(umlauf_[-1], p) > 1e-6:
                umlauf_.append(p)
    umlauf_ = umlauf_[:-1] if math.dist(umlauf_[0], umlauf_[-1]) < 1e-6 else umlauf_
    ring = innenring(umlauf_, TIEF)
    innen = {tuple(p): q for p, q in zip(umlauf_, ring)}
    kante = lambda a, b: (innen[tuple(a)], innen[tuple(b)])                                                           # noqa: E731
    ost, sued, west = kante(*P), kante(*S), (innen[W[0]], innen[W[1]])
    dach = Walm([[kante(*N), kante(*X), sued, ost], [kante(*M), west, sued, ost]])
    b = h.haupt
    b["roof"], b["gables"], b["eave"] = dach.dreiecke(Polygon(ring)), [], T
    zwickel = [innen[X[1]], innen[D[1]], schnitt(innen[X[1]], np.subtract(X[1], X[0]), innen[M[1]], np.subtract(M[0], M[1]))]
    b["roof"] += [w for p in zwickel for w in (p[0], max(KNICK, dach.hoehe(p)) if p is zwickel[2] else KNICK, p[1])]

    def oben(h, s):
        n = h.netze[s]
        L3 = lambda p, y: v(h.lokal(p)[0], y, h.lokal(p)[1])                                                          # noqa: E731
        # Mansarde zwischen Traufkante und Knick, darüber der Überstand des oberen Dachs
        ecke = {tuple(Z[0]), tuple(E[0]), tuple(E[1])}
        for i, p in enumerate(umlauf_):
            q, a, c = umlauf_[(i + 1) % len(umlauf_)], ring[i], ring[(i + 1) % len(ring)]
            if tuple(p) in ecke:
                continue
            u = np.subtract(q, p) / math.dist(p, q)
            aus = v(-u[1], 0, u[0])
            flaeche(n, "Schieferschuppen", [L3(p, T), L3(q, T), L3(c, KNICK), L3(a, KNICK)], st(0.42, 1.0), aus + UP)
            zug = dach.kante(a, c)
            for (t0, y0), (t1, y1) in zip(zug, zug[1:]):
                if max(y0, y1) > KNICK + 0.005:
                    g0, g1 = a + (c - a) * t0, a + (c - a) * t1
                    flaeche(n, "Schiefergrat", [L3(g0, KNICK - 0.02), L3(g1, KNICK - 0.02), L3(g1, y1 + 0.02), L3(g0, y0 + 0.02)], st(0.4), aus)
            if math.dist(p, q) > 1.5 and s < 2:
                R = rahmen(h, (a, c))
                kiste(n, "Schiefergrat", R, 0.0, math.dist(a, c), KNICK - 0.10, KNICK + 0.015, -0.10, 0.05)
        mitte = tuple(np.mean(V, axis=0))         # Stoß in der Mitte der Westfront, damit jede Ecke auf Gehrung sitzt
        h.traufgesims(s, [mitte, *umlauf_, mitte], T, vor_=0.40, hoch=0.32)
        # Blechstreifen über der Rinne
        if s < 2:
            for f, li, re in ((S, 1, 0), (O, 0, 0), (P, 0, 1), (N, 1, 1), (X, 1, -0.38), (D, -0.38, -0.44), (M, -0.44, 1), (W, 1, 0), (V, 0, 1)):
                R, L = rahmen(h, f), lang[id(f)]
                for y in (0.0, -0.012)[:2 - s]:   # Unterseite mitzeichnen, an den Ecken sieht man von oben dahinter
                    flaeche(n, "Blechgrau", [R.p(-0.38 * li, T + 0.05 + y, -0.38), R.p(L + 0.38 * re, T + 0.05 + y, -0.38), R.p(L - 0.09 * re, T + 0.36 + y, 0.09), R.p(0.09 * li, T + 0.36 + y, 0.09)], st(0.5, 0.0), (UP + R.a) * (1 if y == 0 else -1))
        # Bänder, Schürzen und Verdachungen
        vorn = (S, Z, E, Y, O, P)
        for f in alle:
            w = B.get(id(f), 1.0) / 2 + 0.17
            offen = [(x - w, x + w, u, o) for x in achsen[id(f)] for u, o in ((2.28, 4.27), (5.74, 7.69), (8.94, 10.91))]
            offen += [(x - w, x + w, u, o) for g, x, _ in tueren if g == id(f) for u, o in ((5.0, 7.7), (8.3, 10.9))] + ([(3.70 - 0.82, 3.70 + 0.82, 0.8, 3.9)] if f is S else [])
            if f is not E:
                baender(h, s, f, offen)
            if s == 2:
                continue
            for x in achsen[id(f)]:
                if (id(f), x, 2) not in tueren and f is not E:
                    h.feld(s, *f, ([(x - w, 8.70), (x + w, 8.70)], [(x - w, 8.85), (x + w, 8.85)]), G, 0.012)
                h.pilaster(s, *f, [(x - w, x - w + 0.17, 7.69, 7.98), (x + w - 0.17, x + w, 7.69, 7.98)], vor_=0.05)
                h.pilaster(s, *f, [(x - w + 0.17, x + w - 0.17, 7.69, 7.96)], "Werkstein", 0.02)
                if f not in vorn:
                    bogen(h, s, f, x, 7.98, w, 0.13, 0.13, G, 0.05)
        for f in (S, O, P):
            for x in achsen[id(f)]:
                if f is not S or x > 5:
                    giebelchen(h, s, f, x, 7.96, 0.72, 0.36)
        for x in xs[:2]:                          # Bogenverdachungen über den beiden Fenstern am oberen Balkon
            h.pilaster(s, *S, [(x - 0.70, x + 0.70, 10.91, 11.03)], vor_=0.12)
            h.pilaster(s, *S, [(x - 0.56, x + 0.56, 11.03, 11.40)], "Werkstein", 0.03)
            bogen(h, s, S, x, 11.03, 0.66, 0.42, 0.12, "Sandstein", 0.13)
        for f in (Z, E, Y):
            x = achsen[id(f)][0]
            h.pilaster(s, *f, [(x - 0.78, x + 0.78, 7.98, 8.10)], vor_=0.16)
            h.pilaster(s, *f, [(x - 0.84, x + 0.84, 8.10, 8.22)], vor_=0.24)
            h.pilaster(s, *f, [(x - 0.30, x + 0.30, 10.95, 11.55)], vor_=0.07)
        # Balkone: Südfront auf Steinkonsolen, Hofseite als Stahlgerüst
        for y in (5.05, 8.38):
            gitterbalkon(h, s, S, 1.0, 4.8, y, 0.85, konsolen=(1.24, 2.90, 4.56))
            gitterbalkon(h, s, X, 1.9, 5.9, y, 1.15, stuetzen=(1,))
        R = rahmen(h, X)
        for x in (2.0, 5.8):
            kiste(n, "Gittergrau", R, x - 0.05, x + 0.05, h.grund(*X) - 0.3, 8.30, -1.10, -1.00)
        treppe(h, s, S, 3.70)
        # Gauben
        for f, reihe in ((S, ((2.90, 0.72), (6.55, 0.72), (9.15, 0.72), (11.65, 0.72))), (O, [(x, 0.72) for x in xo]), (P, ((1.70, 1.90),)), (N, [(x, 0.72) for x in xn]), (X, ((3.40, 0.72), (6.70, 0.72))), (W, [(x, 0.72) for x in xw]), (V, ((3.55, 0.72),))):
            for x, b_ in reihe:
                h.gaube(s, *f, x, 12.44, b_, 1.33, t=0.13, tief=0.95, stoff="Schieferschuppen", giebel=False, doppel=b_ > 1, rahmen=F, kopf=0.19, gesims=True, teilung="T")
                R, a = rahmen(h, f), b_ / 2 + 0.34
                prisma(n, "Sandstein", R, [(x - a, 13.96), (x + a, 13.96), (x, 14.18)], 0.0, 0.16)
                for vz in (-1, 1):
                    P_ = [R.p(x + vz * (a + 0.04), 13.97, -0.03), R.p(x, 14.22, -0.03), R.p(x, 14.22, 1.0), R.p(x + vz * (a + 0.04), 13.97, 1.0)]
                    flaeche(n, "Blechgrau", P_, st(0.5, 0.0), UP + R.u * vz * 0.3)
        # Eckbau: Attikageschoss, Kranzgesims, Brüstung mit Klinkerpfeilern, flaches Blechdach
        lz, le, ly = lang[id(Z)], lang[id(E)], lang[id(Y)]
        g = h.turm(s, Z, E, Y, lz, ly, KRANZ - T, K, first=0.0, fenster=[(0.92, 0.55, 1.95, "gerade", "T")] * 3, rahmen=F)
        h.traufgesims(s, [g[4], *g[:4], g[4]], KRANZ, vor_=0.30, rinne=False, hoch=0.36, ende=0.05)
        for f, L in ((Z, lz), (E, le), (Y, ly)):
            R = rahmen(h, f)
            kiste(n, K, R, 0.0, L, KRANZ, ATTIKA - 0.08, 0.0, 0.30)
            kiste(n, "Sockelstein", R, -0.05, L + 0.05, ATTIKA - 0.08, ATTIKA, -0.07, 0.37)
            if s < 2:
                h.pilaster(s, *f, [(0.62, L - 0.62, KRANZ + 0.10, ATTIKA - 0.12)], "Sandstein", 0.03)
                h.feld(s, *f, ([(0.0, 14.02), (L, 14.02)], [(0.0, 14.16), (L, 14.16)]), G, 0.012)
        for (p, q), x0, x1 in (((g[4], g[0]), None, 0.0), ((g[3], g[4]), 0.0, None)):          # Brüstung über den Rückseiten bis zur Dachfläche
            R, L = rahmen(h, (p, q)), math.dist(p, q)
            a, c = (0.0 if x0 is None else x0, L) if x1 is not None else (0.0, L)
            kiste(n, K, R, a, c, KRANZ, ATTIKA - 0.08, 0.0, 0.28)
            kiste(n, "Sockelstein", R, a, c, ATTIKA - 0.08, ATTIKA, -0.05, 0.33)
        flaeche(n, "Blechgrau", [L3(p, 15.08) for p in g], st(0.5, 0.0), UP)
        # Schornstein und Entlüfter
        c = h.lokal((-2451.4, 334.5))
        quer = v(0.970, 0, -0.2425)
        n.quader(K, v(c[0], 17.9, c[1]), (1.40, 1.6, 0.55), quer)
        n.quader("Sockelstein", v(c[0], 18.74, c[1]), (1.52, 0.10, 0.67), quer)
        if s < 2:
            for x, z in ((-2450.4, 340.4), (-2448.0, 342.1), (-2451.8, 342.2)):
                y = dach.hoehe((x, z))
                n.rohr("Eisengrau", [L3((x, z), y - 0.1), L3((x, z), y + 0.55)], 0.06, 6)
        for f, xs_ in ((S, (5.20,)), (N, (6.90,)), (O, (0.10,)), (W, (lang[id(W)] - 0.12,))):
            fallrohre(h, s, f, xs_, T)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckwand=K, rueckreihen=(1.50, 5.0, 8.30), zutaten=[oben])


def treppe(h, s, f, x):
    """Haustreppe nach den Orthophotos, rund 1,7 m lang"""
    from fotos22 import freitreppe
    freitreppe(h, s, f, x, 1.70, 0.85, stufen=6, tritt=0.28)


GOHLISER23 = {"F5j3": (["F5j3"], "408_5654", gohliser23)}
