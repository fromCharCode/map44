"""Burgkstraße 7, 9 und 12, Emil-Ueberall-Straße 2, Hermsdorfer Straße 2, Dach und Hofseite von Burgkstraße 17.

Straßenbilder gibt es von Nr. 7, 9 und 12 nicht. Dächer nach DOM1, Fensterachsen und Farben nach Orthophotos 2009 bis 2025, die Kippung ist je Ort an den Traufecken bestimmt.
"""
import math

import numpy as np
import shapely
from shapely.geometry import Polygon

from bau import leibung, wand
from burgkstrasse import kastengaube
from fotos22 import freitreppe, kellerfenster
from gohliser23 import Walm, schnitt as schnitt_
from haus import R0, UP, auf, e, flaeche, kiste, oeffnung, rahmen, scheibe, st
from kessel import schornstein
from kita import dachluke
from modern import gelaender, parallel, stabbalkon
from nachbarn import fallrohre, gelb, gelbes_haus
from zeile import brandwand, innen, versatz


def walmdach(h, fluegel, umriss, wand_, steig, nur=True):
    """Dach gleicher Neigung über mehreren Flügeln: fluegel [[Traufkanten im Umlauf]], wand_: Dachhöhe über der Wandflucht, umriss: Grundriss mit Überstand. Setzt das Dach und liefert den Körper"""
    w = 1.5
    dach = Walm([[versatz(*f, w) for f in g] for g in fluegel], steig, wand_ - w * steig)
    if nur:
        h.teile[:] = [h.haupt]
    h.haupt["roof"], h.haupt["gables"], h.haupt["eave"] = dach.dreiecke(umriss), [], wand_ - 0.35 * steig
    return dach


def burgk12(h):
    """Burgkstraße 12, viergeschossiges Eckhaus mit abgeschrägtem Eckbau unter hellem Blechdach, siehe suedhaeuser.py. Achsen der Burgkstraße und der Nordseite aus dem Farbverlauf im Orthophoto 2012
    (helle Einfassungen, dunkle Fenster), Südseite 2021. Ostwand laut 2015 und 2018 hell und ohne erkennbare Fenster. ANNAHME: Lage der Haustür an der dunkelsten Stelle der Nordseite, Teilung der Fenster, Bauart der Balkone, Fenster im Hof"""
    O1, N2 = (-2252.15, 446.93), (-2265.12, 450.64)
    t1, t2, t3, t4 = (-2265.17, 450.46), (-2268.77, 451.52), (-2270.02, 453.76), (-2269.22, 457.48)
    W1, SW, s1, s2, SO, h1, h2, O2 = (-2269.01, 457.43), (-2265.7, 471.49), (-2257.19, 469.48), (-2257.08, 469.97), (-2252.45, 468.88), (-2253.92, 462.64), (-2253.12, 461.04), (-2248.29, 459.77)
    WAND, STEIG, UE, WEISS, OG, Z = 15.35, 0.55, 0.35, "Putzweiss", "Putzcreme", "Schiefer"
    T, TT = round(WAND - UE * STEIG, 2), 17.55
    T2 = round(T - 0.5 * STEIG, 2)                # der Südversatz steht 0,5 m weiter vorn unter derselben Dachfläche
    N, W, S1, S2, O, HS, OG_ = [O1, N2], [W1, SW], [SW, s1], [s2, SO], [SO, h1], [h2, O2], [O2, O1]
    I = (-2263.62, 456.18)                        # innere Ecke des Eckbaus
    ring = [O1, N2, t1, t2, t3, t4, W1, SW, s1, s2, SO, h1, h2, O2]
    aussen = Polygon(parallel([O1, N2, W1, SW, s1, s2, SO, h1, h2, O2], [-UE, 0.0, -UE, -UE, 0.0, -UE, -UE, -UE, -UE, 0.0]))
    turm = Polygon([t1, t2, t3, t4, I])
    fern = versatz(O2, O1, 30.0)
    dach = walmdach(h, [[N, W, S1, O], [N, W, HS, fern], [N, W, S1, fern, [h1, h2]]], aussen.difference(Polygon(parallel([t1, t2, t3, t4, I], [-1.0, -1.0, -1.0, 0.0, 0.0]))), WAND, STEIG)
    h.haupt["rings"] = [ring[::-1]]
    yg = [0.0, 4.35, 7.85, 11.35]
    fen = dict(gewaende=WEISS, gw=0.17)
    reihen = [dict(y=y, stoff=OG if g else WEISS, br=0.92 if g else 2.00, fh=1.78, **fen) for g, y in enumerate(yg)]
    basis = dict(sockel=1.0, sockelstoff="Sockelstein", rahmen="Fensterweiss", tuer="Holztuer", teilung="T", b=1.05, stein=WEISS, reihen=reihen, oben=T + 0.05, baender=[(4.10, 0.22, 0.08)], steilbis=False)
    turmbasis = {**basis, "oben": TT, "baender": [(4.10, 0.22, 0.08), (14.75, 0.20, 0.07)]}
    tuer = {g: dict(br=0.10, fh=2.55, gewaende=None) for g in (1, 2, 3)}
    fronten = [
        (N, basis, [e(2.55), e(4.45), e(6.30), e(8.45, je={0: dict(art="tuer", b=1.40, ab=0.15, bis=3.10, tuerglas=True)}), e(10.35), e(12.25)]),
        ([t1, t2], turmbasis, [e(1.95)]), ([t2, t3], turmbasis, [e(1.28)]), ([t3, t4], turmbasis, [e(1.85)]),
        (W, basis, [e(x) for x in (1.05, 3.20, 5.70, 7.95, 10.20, 12.65)]), (S1, basis, [e(2.55), e(6.60)]), (S2, {**basis, "oben": T2 + 0.05}, [e(2.40)]),
        (O, basis, [e(1.45, je=tuer), e(4.60, je=tuer)]), ([h1, h2], basis, []), (HS, basis, [e(1.35), e(3.75)]),
        (OG_, dict(sockel=1.0, sockelstoff="Sockelstein", stein=WEISS, reihen=[dict(y=0.0, stoff=WEISS, br=1.0, fh=1.0)], oben=T + 0.05, steilbis=False), [])]
    for f, a, ax in fronten:
        h.front(*f, {**a, "achsen": ax})

    def oben(h, s):
        n = h.netze[s]
        g = dict(ende=0.08, hoch=0.36)
        h.traufgesims(s, N, T, WEISS, UE, **g)
        h.traufgesims(s, [W1, SW, auf(S1, math.dist(*S1))], T, WEISS, UE, **g)
        h.traufgesims(s, S2, T2, WEISS, UE, **g)
        h.traufgesims(s, [auf(O, 0.62), h1, h2, O2], T, WEISS, UE, **g)
        # Eckbau: Wände über dem Hauptdach, flaches Blechdach
        for f in ([t4, I], [I, t1]):
            L = math.dist(*f)
            wand(n, OG, rahmen(h, f), [(0.0, T - 0.1), (L, T - 0.1)], [(0.0, TT + 0.1), (L, TT + 0.1)], [], st(0.42))
        h.traufgesims(s, [t1, t2, t3, t4], TT, WEISS, 0.32, ende=0.08, hoch=0.34)
        P = parallel([t1, t2, t3, t4, I], [-0.34, -0.34, -0.34, -0.12, -0.12])
        spitze = h.lokal(I)
        for p, q in zip(P, P[1:] + P[:1]):
            a, b = h.lokal(p), h.lokal(q)
            flaeche(n, "Blechgrau", [np.array([a[0], TT + 0.10, a[1]]), np.array([b[0], TT + 0.10, b[1]]), np.array([spitze[0], 18.42, spitze[1]])], st(0.45, 0.0), UP)
            if s < 2:
                flaeche(n, "Blechgrau", [np.array([x[0], y, x[1]]) for x, y in ((a, TT), (b, TT), (b, TT + 0.10), (a, TT + 0.10))], st(0.45, 0.0), rahmen(h, (p, q)).a)
        brandwand(h, s, OG_, T - 0.3, WAND, dach.hoehe, WEISS)
        if s < 2:                                 # Blechkante auf der Brandwand und Versatz der Südtraufe
            L = math.dist(*OG_)
            R = rahmen(h, OG_)
            K = [(x, max(WAND, dach.hoehe(np.asarray(O2) + np.subtract(O1, O2) * x / L)) + 0.10) for x in (0.0, L * 0.5, L)]
            for (xa, ya), (xb, yb) in zip(K, K[1:]):
                n.rohr("Blechgrau", [R.p(xa, ya, 0.05), R.p(xb, yb, 0.05)], 0.10, 6, enden=True)
        for y in yg[1:]:
            stabbalkon(h, s, O, 0.45, 5.60, y + 0.05, 1.30)
        if s < 2:
            for x in (0.52, 3.02, 5.53):
                n.rohr("Gittergrau", [rahmen(h, O).p(x, 0.0, -1.22), rahmen(h, O).p(x, yg[3], -1.22)], 0.05, 6, enden=False)
        fallrohre(h, s, N, (0.25, 12.95), T)
        fallrohre(h, s, W, (14.15,), T)
        fallrohre(h, s, S1, (8.55,), T)
        for f, xs, b, l, t in ((N, [7.85 + 0.93 * i for i in range(5)] + [0.55 + 0.98 * i for i in range(6)], 0.72, 1.40, 1.75), (W, (1.15, 2.65, 4.40, 6.0, 7.75, 8.65, 9.55, 10.7), 0.76, 1.35, 1.60),
                               (S1, (3.0, 4.6, 6.3, 7.9), 0.80, 1.40, 1.30), (O, (3.6, 5.4), 0.85, 0.85, 1.55), (HS, (1.2, 1.9, 3.2), 0.60, 1.20, 1.30)):
            for x in xs:
                dachluke(h, s, *innen(f, x, t), b, l)
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=WEISS, rueckreihen=tuple(yg), zutaten=[oben])


class Mansarde:
    """Steiler Dachstreifen zwischen Traufkante und Knick, darüber Walmflächen. ring: Grundriss von außen gesehen von links nach rechts, tief: Einzug des Knicks je Kante, fluegel: Kanten je Dachkörper,
    weg: Vieleck, das im oberen Dach frei bleibt"""

    def __init__(self, h, ring, tief, traufe, knick, steig, fluegel, weg=None):
        self.ring, self.innen, self.T, self.K = ring, parallel(ring, tief), traufe, knick
        k = [(self.innen[i], self.innen[(i + 1) % len(ring)]) for i in range(len(ring))]
        self.walm = Walm([[k[i] for i in g] for g in fluegel], steig, knick)
        flaeche_ = Polygon(self.innen)
        h.teile[:] = [h.haupt]
        teile = shapely.constrained_delaunay_triangles(flaeche_.difference(weg)).geoms if weg else [flaeche_]      # konvexe Teile, sonst zerfallen Dachebenen in Stücke
        h.haupt["roof"], h.haupt["gables"], h.haupt["eave"] = [w for g in teile if g.area > 1e-3 for w in self.walm.dreiecke(g)], [], traufe

    def zeichnen(self, h, s, stoff, nur=None):
        """nur: {Kante: (Anteil von, Anteil bis)} für Kanten, die der Eckbau teilweise ersetzt"""
        n = h.netze[s]
        P3 = lambda p, y: np.array([h.lokal(p)[0], y, h.lokal(p)[1]])                         # noqa: E731
        for i, p in enumerate(self.ring):
            t0, t1 = (nur or {}).get(i, (0.0, 1.0))
            if t1 <= t0:
                continue
            q, a, c = self.ring[(i + 1) % len(self.ring)], np.asarray(self.innen[i]), np.asarray(self.innen[(i + 1) % len(self.ring)])
            m = lambda u, v_, t: np.asarray(u) + np.subtract(v_, u) * t                       # noqa: E731
            aus = rahmen(h, (p, q)).a
            flaeche(n, stoff, [P3(m(p, q, t0), self.T), P3(m(p, q, t1), self.T), P3(m(a, c, t1), self.K), P3(m(a, c, t0), self.K)], st(0.42, 1.0), aus + UP)
            zug = self.walm.kante(a, c)
            for (u0, y0), (u1, y1) in zip(zug, zug[1:]):
                if max(y0, y1) > self.K + 0.005 and u1 > t0 and u0 < t1:
                    flaeche(n, stoff, [P3(m(a, c, u0), self.K - 0.02), P3(m(a, c, u1), self.K - 0.02), P3(m(a, c, u1), y1 + 0.02), P3(m(a, c, u0), y0 + 0.02)], st(0.4), aus)
            if s < 2 and math.dist(a, c) > 1.0:
                L = math.dist(a, c)
                kiste(n, "Blechgrau", rahmen(h, (a, c)), L * t0, L * t1, self.K - 0.07, self.K + 0.012, -0.07, 0.04)


def walmgaube(h, s, f, m, b, fenster, y0, y1, dach, fb=0.80, stein="Putzweiss", rahmen_="Fensterweiss", tief=1.15, first=0.62, wange=None, tuer=None):
    """Stehende Gaube mit abgewalmtem Dach. fenster: Achsen, y0/y1: Fuß und Traufe über dem Hausfuß, tuer: Fußhöhe einer Balkontür statt der Brüstung"""
    n, R, t = h.netze[s], rahmen(h, f), 0.10
    a, c, u = m - b / 2, m + b / 2, 0.16
    lo = [oeffnung(x, fb, tuer if tuer is not None else y0 + 0.42, y1 - 0.20) for x in fenster]
    wand(n, stein, R, [(a, y0), (c, y0)], [(a, y1), (c, y1)], lo, st(0.45, 0.0), t)
    for vz, x in ((-1, a), (1, c)):
        flaeche(n, wange or dach, [R.p(x, y0, t), R.p(x, y1, t), R.p(x, y1, tief), R.p(x, y0, tief)], st(0.45), R.u * vz)
    o = [R.p(a - u, y1, t - u), R.p(c + u, y1, t - u), R.p(c + u, y1, tief), R.p(a - u, y1, tief)]
    g, k = min(b / 2, 0.75), y1 + first
    v0, v1 = (m - b / 2 + g, m + b / 2 - g)
    f0, f1, h0, h1 = R.p(v0, k, t + 0.62), R.p(v1, k, t + 0.62), R.p(v0, k, tief + 0.9), R.p(v1, k, tief + 0.9)
    vorn = [o[0], o[1], f1, f0] if v1 - v0 > 0.02 else [o[0], o[1], f0]
    flaeche(n, dach, vorn, st(0.4, 1.0), R.a + UP)
    flaeche(n, dach, [o[0], f0, h0, o[3]], st(0.4, 1.0), UP - R.u)
    flaeche(n, dach, [o[1], f1, h1, o[2]], st(0.4, 1.0), UP + R.u)
    if v1 - v0 > 0.02:
        flaeche(n, dach, [f0, f1, h1, h0], st(0.4, 1.0), UP)
    if s < 2:
        kiste(n, stein, R, a - u + 0.02, c + u - 0.02, y1 - 0.10, y1 - 0.005, t - u + 0.02, t + 0.02)
    for i, q in enumerate(lo):
        if s < 2:
            leibung(n, stein, R, q, t + 0.10, st(0.4, 0.0, 0.8))
        scheibe(n, R, q, s, rahmen_, (i, round(m, 2), h.ort[0]), "T", tief=t + 0.10 if s < 2 else t - 0.004)


def turm(h, s, f, x0, x1, t, boeden, stufen=2):
    """Balkonturm aus Stahl: Platten mit Stabgeländer übereinander, vorn zwei Stützen"""
    for y in boeden:
        stabbalkon(h, s, f, x0, x1, y, t)
    if s < 2:
        R = rahmen(h, f)
        for x in (x0 + 0.08, x1 - 0.08):
            h.netze[s].rohr("Gittergrau", [R.p(x, h.grund(*f) - 0.2, -t + 0.08), R.p(x, boeden[-1], -t + 0.08)], 0.055, 6, enden=False)


def burgk9(h):
    """Burgkstraße 9: dreigeschossiges, hell verputztes Eckhaus mit rotem Mansardwalmdach, Walmgauben und einem Eckbau unter flachem Blechdach, siehe suedhaeuser.py.
    Belegt (DOM1, Orthophotos 2009 bis 2025): Dach, Gauben, Eckbau, Farben, Achsen der Nord-, West- und Südseite, Balkonturm im Hofwinkel, Stufen vor der schrägen Ecke.
    ANNAHME: Achsen und Balkone der Burgkstraße (DOM1 zeigt dort nur einen bis 9 m hohen Vorbau), Haustür in der Mittelachse der Nordseite, Gewände aus Sandstein, Fensterteilung"""
    NW, ta, tb, SE = (-2291.74, 533.84), (-2275.56, 530.23), (-2273.14, 531.73), (-2270.09, 545.53)
    s1, s2, SW, w4, w3, w2, w1 = (-2283.38, 548.47), (-2284.14, 545.07), (-2288.99, 546.14), (-2289.96, 541.76), (-2290.34, 541.84), (-2290.91, 539.29), (-2290.55, 539.21)
    T, KN, STEIG, ED, EB, W_, Z, ST = 11.95, 14.45, 0.66, 15.20, 14.72, "PutzHell", "Biberschwanz", "Sandstein"
    N, S2, HO, S1, O, EC, W = [ta, NW], [SW, s2], [s2, s1], [s1, SE], [SE, tb], [tb, ta], [NW, SW]
    LN, LO, xn, x2, x1 = math.dist(*N), math.dist(*O), 3.90, 7.85, 9.15
    ring = [ta, NW, SW, s2, s1, SE, tb]
    am = lambda y: (y - KN) / STEIG + 0.95                                                    # noqa: E731  Tiefe, in der das obere Dach die Höhe y erreicht
    ein = parallel(ring, am(ED))
    K = tuple(schnitt_(ein[1], np.subtract(NW, ta), ein[5], np.subtract(tb, SE)))
    fuss = [innen(N, xn, 0.0), tuple(schnitt_(np.asarray(ta), np.subtract(NW, ta), np.asarray(tb), np.subtract(tb, SE))), innen(O, x1, 0.0), innen(O, x1, am(ED)), K, innen(N, xn, am(ED))]
    weg = Polygon(fuss).union(Polygon([innen(O, x2, -0.1), innen(O, x1 + 0.1, -0.1), innen(O, x1 + 0.1, am(EB)), innen(O, x2, am(EB))]))
    m = Mansarde(h, ring, 0.95, T, KN, STEIG, [[0, 1, 2, 5], [0, 3, 4, 5]], weg)
    h.haupt["rings"] = [[ta, NW, w1, w2, w3, w4, SW, s2, s1, SE, tb][::-1]]
    yg = (0.90, 4.60, 8.25)
    reihen = [dict(y=y, stoff=W_, br=b, fh=fh, gw=0.16) for y, b, fh in ((yg[0], 0.95, 1.85), (yg[1], 0.82, 1.90), (yg[2], 0.82, 1.80))]
    A = dict(sockel=0.90, sockelstoff="Sockelstein", stein=ST, rahmen="Fensterweiss", tuer="Holztuer", teilung="T", b=0.90, oben=T, baender=[(4.18, 0.20, 0.09)], reihen=reihen, steilbis=False)
    E_ = {**A, "oben": ED, "reihen": reihen + [dict(y=11.95, stoff=W_, br=0.80, fh=1.55, gw=0.14)], "baender": A["baender"] + [(T - 0.10, 0.16, 0.10)]}
    bt = {g: dict(br=0.08, fh=2.45) for g in (1, 2)}
    tuer = {0: dict(art="tuer", b=1.25, ab=0.10, bis=2.95, tuerglas=True)}
    n1, e2, e1 = auf(N, xn), auf(O, x2), auf(O, x1)
    for f, a, ax in ((([ta, n1]), E_, [e(2.25)]), ([n1, NW], A, [e(1.50), e(2.46), e(5.05, je=tuer), e(7.65), e(8.70), e(11.50)]), ([NW, w1], A, []), ([w1, w2], A, []), ([w2, w3], A, [e(1.30)]), ([w3, w4], A, []),
                     ([w4, SW], A, [e(2.65)]), (S2, A, [e(1.95, je={g: bt[1] for g in (0, 1, 2)}), e(3.75)]), (HO, A, [e(1.80)]), (S1, A, [e(3.50), e(4.60), e(7.00)]),
                     ([SE, e2], A, [e(0.98), e(3.80, je=bt), e(5.45, je=bt), e(7.05)]), ([e2, e1], {**A, "oben": EB}, []), ([e1, tb], E_, [e(1.35), e(3.55)]),
                     (EC, E_, [e(1.42, je={0: dict(art="tuer", b=1.30, ab=0.88, bis=3.55, tuerglas=True)})])):
        h.front(*f, {**a, "achsen": ax})

    def oben(h, s):
        n = h.netze[s]
        m.zeichnen(h, s, Z, {0: (xn / LN, 1.0), 5: (0.0, x2 / LO), 6: (0.0, 0.0)})
        g = dict(ende=0.10, hoch=0.34)
        h.traufgesims(s, [auf(N, xn), NW, SW, s2, s1, SE, auf(O, x2)], T, ST, 0.36, **g)
        h.traufgesims(s, [auf(O, x1), tb, ta, auf(N, xn)], ED, ST, 0.28, ende=0.05, hoch=0.26)
        h.traufgesims(s, [auf(O, x2), auf(O, x1)], EB, ST, 0.26, ende=0.05, hoch=0.24)
        # Blechdächer des Eckbaus, Wangen über der Mansarde
        P3 = lambda p, y: np.array([h.lokal(p)[0], y, h.lokal(p)[1]])                         # noqa: E731
        aus = parallel(ring, -0.30)
        for P, y in (([innen(N, xn, -0.30), aus[0], K, innen(N, xn, am(ED))], ED), ([aus[0], aus[6], K], ED), ([aus[6], innen(O, x1, -0.30), innen(O, x1, am(ED)), K], ED),
                     ([innen(O, x2, -0.28), innen(O, x1, -0.28), innen(O, x1, am(EB)), innen(O, x2, am(EB))], EB)):
            flaeche(n, "Blechgrau", [P3(p, y + 0.03) for p in P], st(0.45, 0.0), UP)
        for f, x, y, vz in ((N, xn, ED, 1), (O, x2, EB, -1), (O, x1, ED, -1)):
            R = rahmen(h, f)
            flaeche(n, W_, [R.p(x, T - 0.05, 0.0), R.p(x, y + 0.03, 0.0), R.p(x, y + 0.03, am(y)), R.p(x, KN, 0.95)], st(0.42), R.u * vz)
        for f, reihe in ((N, ((5.88, 1.95, (5.40, 6.36)), (8.95, 1.15, (8.95,)), (12.08, 1.95, (11.60, 12.56)), (15.30, 1.10, (15.30,)))), (W, ((6.90, 1.15, (6.90,)), (10.80, 1.15, (10.80,)))),
                         (S1, ((4.05, 1.95, (3.57, 4.53)), (7.00, 1.10, (7.00,)))), (O, ((0.98, 1.10, (0.98,)), (3.80, 1.10, (3.80,)), (6.60, 1.10, (6.60,))))):
            for x, b, fe in reihe:
                walmgaube(h, s, f, x, b, fe, T + 0.06, T + 1.98, Z, fb=0.72)
        walmgaube(h, s, S2, 2.80, 1.30, (2.80,), T + 0.02, T + 2.25, Z, fb=0.90, tuer=T + 0.05)
        turm(h, s, S2, 1.0, 4.3, 2.60, (yg[0] + 0.02, yg[1] + 0.02, yg[2] + 0.02, T))
        turm(h, s, O, 2.95, 6.25, 1.25, (yg[1] + 0.02, yg[2] + 0.02))
        schornstein(h, s, S1, 6.75, 4.70, 16.0, 19.0, 0.95, 0.60)
        freitreppe(h, s, EC, 1.42, 1.90, 0.86, stufen=5, wangen=False)
        for f, x in (([n1, NW], (0.15, 12.50)), ([w4, SW], (4.30,)), (S1, (12.45,)), ([SE, e2], (0.15,)), ([e1, tb], (0.20,))):
            fallrohre(h, s, f, x, T)
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=W_, rueckreihen=yg, zutaten=[oben])


def burgk7(h):
    """Burgkstraße 7: dreigeschossiges Mietshaus mit Schiefermansarde, siehe suedhaeuser.py. Auf dem Dach laufen von der Mitte zu den beiden Straßenecken breite Kehlen, die an kleinen Kästen über der Traufe enden.
    Belegt: Dach und Balkone (DOM1, Orthophotos 2009 bis 2025), Achsen der Süd- und Nordseite, Wandfarbe (roter Backstein laut OpenStreetMap, im Orthophoto ein heller, lachsfarbener Ton).
    ANNAHME: Achsen der Burgkstraße und der Hofseite, Haustür im Hof, Gewände aus Sandstein, Bauart der Balkone. Der Dacheinschnitt der Hofseite ist nicht ausgeführt"""
    NO, SO, SW, NW, w1, w2, w3 = (-2267.98, 554.48), (-2263.99, 571.99), (-2276.51, 574.84), (-2280.47, 557.31), (-2281.65, 557.58), (-2279.87, 565.36), (-2278.71, 565.11)
    T, KN, STEIG, K_, Z, ST = 11.95, 14.35, 0.50, "Klinkerlachs", "Schiefer", "Sandstein"
    N, WN, WK, WS, S1, O = [NO, w1], [w1, w2], [w2, w3], [w3, SW], [SW, SO], [SO, NO]
    ring = [NO, w1, w2, w3, SW, SO]
    tief = [0.75, 0.75, 0.75, 0.75, 1.20, 0.75]
    knick = parallel(ring, tief)
    mitte = np.array([-2272.45, 564.85])
    kehlen = []
    for c in (np.asarray(knick[0]), np.asarray(knick[5])):
        u = (mitte - c) / np.linalg.norm(mitte - c)
        q = np.array([-u[1], u[0]])
        kehlen.append(([c + u * 0.8 + q * 0.8, mitte + q * 0.04], [c + u * 0.8 - q * 0.8, mitte - q * 0.04], c + u * 0.8))
    weg = Polygon([*kehlen[0][0], *kehlen[0][1][::-1]]).union(Polygon([*kehlen[1][0], *kehlen[1][1][::-1]]))
    m = Mansarde(h, ring, tief, T, KN, STEIG, [[0, 3, 4, 5], [0, 1, 2, 5]], weg)
    h.haupt["rings"] = [ring[::-1]]
    yg = (1.10, 4.75, 8.35)
    reihen = [dict(y=y, stoff=K_, br=b, fh=fh, gw=0.17) for y, b, fh in ((yg[0], 0.92, 1.85), (yg[1], 0.82, 1.90), (yg[2], 0.82, 1.80))]
    A = dict(sockel=1.10, sockelstoff="Quaderstein", stein=ST, rahmen="Fensterweiss", tuer="Holztuer", teilung="T", b=0.95, oben=T, baender=[(4.40, 0.18, 0.09), (8.10, 0.12, 0.05)], reihen=reihen, steilbis=False)
    bt = {g: dict(br=0.08, fh=2.50) for g in (1, 2)}
    xo = [1.60 + 2.46 * i for i in range(7)]
    for f, ax in ((N, [e(6.50), e(8.05), e(9.55), e(11.05), e(12.60)]), (WN, [e(1.55), e(3.70, je=bt), e(6.10, je=bt)]), (WK, []),
                  (WS, [e(2.10, je={0: dict(art="tuer", b=1.25, ab=0.12, bis=3.05, tuerglas=True)}), e(5.40, je=bt), e(8.40, je=bt)]), (S1, [e(2.55), e(6.42), e(10.42)]), (O, [e(x, je=bt if i == 3 else {}) for i, x in enumerate(xo)])):
        h.front(*f, {**A, "achsen": ax, "b": 0.80 if f is N else 0.95})

    def oben(h, s):
        n = h.netze[s]
        P3 = lambda p, y: np.array([h.lokal(p)[0], y, h.lokal(p)[1]])                         # noqa: E731
        m.zeichnen(h, s, Z)
        a = tuple(np.mean(S1, axis=0))
        h.traufgesims(s, [a, SO, *ring[:5], a], T, ST, 0.36, ende=0.10, hoch=0.36)
        # Kehlen: zwei geneigte Flächen, die unter der Dachfläche zusammenlaufen
        for links, rechts, c in kehlen:
            y0, y1 = KN - 0.10, m.walm.hoehe(mitte) - 0.05
            for a_, b_ in (links, rechts):
                a_, b_ = np.asarray(a_), np.asarray(b_)
                zug = m.walm.kante(a_, b_)
                for (t0, h0), (t1, h1) in zip(zug, zug[1:]):
                    M0, M1, q = c + (mitte - c) * t0, c + (mitte - c) * t1, c - a_
                    M0h, M1h = (min(y0 + (y1 - y0) * t, k - 0.04) for t, k in ((t0, h0), (t1, h1)))
                    r = -q / np.linalg.norm(q) * 0.05                                         # Rand greift unter das Dach
                    flaeche(n, Z, [P3(a_ + (b_ - a_) * t0 + r, h0 - 0.02), P3(a_ + (b_ - a_) * t1 + r, h1 - 0.02), P3(M1, M1h), P3(M0, M0h)], st(0.42, 1.0), UP * 2 + np.array([q[0], 0.0, q[1]]))
        R, L = rahmen(h, O), math.dist(*O)
        for x0, x1, t0, t1 in ((L - 1.95, L - 0.40, 0.30, 1.75), (0.55, 2.10, 0.30, 1.75)):
            kiste(n, Z, R, x0, x1, 12.75, KN + 0.28, t0, t1)
            kiste(n, "Blechgrau", R, x0 - 0.06, x1 + 0.06, KN + 0.28, KN + 0.34, t0 - 0.06, t1 + 0.06)
            flaeche(n, Z, [R.p(x0, 13.5, t1), R.p(x1, 13.5, t1), R.p(x1, KN + 0.28, t1), R.p(x0, KN + 0.28, t1)], st(0.42), -R.a)
        for x in (2.55, 6.42, 10.42):
            kastengaube(h, s, S1, x, 1.50, (x,), T + 0.06, T + 2.12, 1.05, fb=0.95, stein="Putzweiss")
            kiste(n, "Blechgrau", rahmen(h, S1), x - 0.88, x + 0.88, T + 2.23, T + 2.27, -0.12, 1.15)
        for f, x0, x1, t in ((O, 7.48, 10.48, 1.10), (WN, 2.60, 7.30, 1.25), (WS, 4.30, 9.50, 1.25)):
            turm(h, s, f, x0, x1, t, (yg[1] + 0.02, yg[2] + 0.02))
        for f, x in ((N, (0.20, 13.80)), (WS, (0.25,)), (S1, (0.20, 12.62)), (O, (0.20, 17.75))):
            fallrohre(h, s, f, x, T)
        kellerfenster(h, s, S1, (2.55, 6.42, 10.42), 0.20, 0.72, 0.80)
        kellerfenster(h, s, O, xo, 0.20, 0.72, 0.80)
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=K_, rueckreihen=yg, zutaten=[oben])


def plattenfeld(n, R, x0, x1, y, t, platte="Blechgrau", stahl="Eisengrau"):
    """Geländerfeld aus Rohrrahmen und heller Platte in der Ebene t vor der Wand, y: Boden"""
    for a, b in ((y + 0.10, y + 0.14), (y + 0.98, y + 1.03)):
        kiste(n, stahl, R, x0, x1, a, b, t - 0.02, t + 0.02)
    for x in (x0, x1 - 0.05):
        kiste(n, stahl, R, x, x + 0.05, y - 0.22, y + 0.98, t - 0.025, t + 0.025)
    kiste(n, platte, R, x0 + 0.09, x1 - 0.09, y + 0.17, y + 0.84, t - 0.012, t + 0.012)


def rahmenbalkon(h, s, f, felder, tief, boeden, stoff="Putzcreme", scheiben=(), decke=0.25, feld=2.2):
    """Balkonvorbau aus durchgehenden Platten zwischen Stützen und breiten Wandscheiben. felder: [(x0, x1)] offene Felder, dazwischen stehen Stützen oder Scheiben bis zur obersten Platte"""
    n, R, fuss, oben_ = h.netze[s], rahmen(h, f), h.grund(*f) - 0.3, boeden[-1]
    a, b = felder[0][0], felder[-1][1]
    rand = [(a - 0.28, a), *((p[1], q[0]) for p, q in zip(felder, felder[1:])), (b, b + 0.28)]
    for x0, x1 in rand:
        kiste(n, stoff, R, x0, x1, fuss, oben_ + 0.012, -tief, -tief + 0.30)
        flaeche(n, stoff, [R.p(x0, fuss, -tief + 0.30), R.p(x1, fuss, -tief + 0.30), R.p(x1, oben_, -tief + 0.30), R.p(x0, oben_, -tief + 0.30)], st(0.4), -R.a)
    for x0, x1 in scheiben:                       # geschlossene Seitenwände
        kiste(n, stoff, R, x0, x1, fuss, oben_ + 1.0, -tief + 0.30, 0.0)
    for y in boeden:
        kiste(n, stoff, R, a - 0.27, b + 0.27, y - decke, y, -tief + 0.012, 0.0)
        for x0, x1 in felder:
            m = max(1, round((x1 - x0) / feld))
            for i in range(m):
                plattenfeld(n, R, x0 + (x1 - x0) * i / m + 0.02, x0 + (x1 - x0) * (i + 1) / m - 0.02, y, -tief + 0.10)
    return a - 0.28, b + 0.28


def emil2(h):
    """Emil-Ueberall-Straße 2, Ecke Burgkstraße: fünfgeschossiger Neubau der Neunzigerjahre mit rotem Walmdach und einem Balkonvorbau vor der ganzen Südseite. Foto 040301 der Serie Stadtbildfotografie (Commons, April 2022):
    Südostecke mit Stützen, Platten, Geländern, Fallrohr und Holzwand. Südfelder und Wandscheiben, Balkone im Osten und Westen, Dach und Dreiecksgaube nach Orthophotos 2009 bis 2025 und DOM1.
    ANNAHME: Fenster hinter den Balkonen, Fenster der Nordseite nur ungefähr, Haustür auf der Westseite am Weg"""
    NW, NO, SO, SW = (-2278.06, 585.04), (-2262.05, 581.2), (-2258.45, 596.23), (-2274.47, 600.06)
    P, Z, WAND, STEIG, VOR, DG = "Putzcreme", "Biberschwanz", 14.20, 0.39, 1.40, 2.40
    sw, so = innen([NW, SW], math.dist(NW, SW) - VOR, 0.0), innen([SO, NO], VOR, 0.0)
    dw, do = innen([NW, SW], math.dist(NW, SW) - DG, 0.0), innen([SO, NO], DG, 0.0)
    N, W1, W2, S1, O2, O1, D = [NO, NW], [NW, dw], [dw, sw], [sw, so], [so, do], [do, NO], [dw, do]
    LN, LS = math.dist(*N), math.dist(*S1)
    kern = [NO, NW, dw, do]
    aus = parallel(kern, -0.30)
    dach = walmdach(h, [[N, W1, D, O1]], Polygon(aus), WAND, STEIG)
    h.haupt["rings"] = [[NO, NW, sw, so][::-1]]
    T = round(WAND - 0.30 * STEIG, 2)
    yg = (0.15, 2.90, 5.65, 8.40, 11.15)
    reihe = lambda y: dict(y=y, stoff=P, br=0.92, fh=1.35, gewaende=None)                     # noqa: E731
    A = dict(sockel=0.15, sockelstoff="Sockelstein", rahmen="Fensterweiss", tuer="Eisengrau", teilung="einfach", b=1.05, stein="Blechgrau", oben=T + 0.05, reihen=[reihe(y) for y in yg], steilbis=False)
    B = {**A, "oben": yg[4] + 1.0, "reihen": A["reihen"][:4]}
    tr = {g: dict(br=0.05, fh=2.20, b=1.0) for g in range(5)}
    fenster2 = lambda x: e(x, je={g: dict(b=1.45, teilung="zwei") for g in range(5)})         # noqa: E731
    h.front(*N, {**A, "achsen": [fenster2(5.80), e(8.23, je={g: dict(b=1.10, br=0.92 - 1.37 * (g > 0), fh=1.35) for g in range(1, 5)} | {0: dict(art="-")}), fenster2(10.70)]})
    h.front(*W1, {**A, "achsen": [e(2.20, je={0: dict(art="tuer", b=1.15, ab=0.05, bis=2.25, tuerglas=True)}), e(5.30, je=tr), fenster2(7.10), e(9.00, je=tr)]})
    h.front(*W2, {**B, "achsen": []})
    h.front(*S1, {**B, "achsen": [e(1.35, je=tr), fenster2(3.10), e(7.05, je=tr), fenster2(9.20), fenster2(13.10), e(15.00, je=tr)]})
    h.front(*O2, {**B, "achsen": []})
    h.front(*O1, {**A, "achsen": [e(4.40, je=tr), fenster2(6.30), e(8.20, je=tr)]})

    def oben(h, s):
        n = h.netze[s]
        # zurückgesetztes Dachgeschoss mit Terrasse auf der obersten Platte
        R, L = rahmen(h, D), math.dist(*D)
        lo = [oeffnung(x, b, yg[4] + (0.05 if t else 0.92), yg[4] + 2.27) for x, b, t in ((1.35, 1.0, 1), (3.10, 1.45, 0), (7.05, 1.0, 1), (9.20, 1.45, 0), (13.10, 1.45, 0), (15.00, 1.0, 1))]
        wand(n, P, R, [(0.0, yg[4] - 0.05), (L, yg[4] - 0.05)], [(0.0, T + 0.05), (L, T + 0.05)], lo, st(0.42))
        for i, q in enumerate(lo):
            if s < 2:
                leibung(n, P, R, q, 0.12, st(0.4, 0.0, 0.8))
            scheibe(n, R, q, s, "Fensterweiss", (i, 9.0, h.ort[0]), "einfach" if q["yb"] < yg[4] + 0.5 else "zwei", tief=0.12 if s < 2 else -0.003)
        flaeche(n, "Dachbahn", [R.p(0.0, yg[4] + 0.02, -1.0), R.p(L, yg[4] + 0.02, -1.0), R.p(L, yg[4] + 0.02, 0.05), R.p(0.0, yg[4] + 0.02, 0.05)], st(0.35), UP)
        for f in (W2, O2):                        # Oberseite der niedrigen Seitenwand
            q = rahmen(h, f)
            kiste(n, "Blechgrau", q, -0.02 if f is O2 else 0.0, math.dist(*f), yg[4] + 1.0, yg[4] + 1.05, -0.03, 0.22)
            flaeche(n, P, [q.p(0.0, yg[4], 0.2), q.p(math.dist(*f), yg[4], 0.2), q.p(math.dist(*f), yg[4] + 1.0, 0.2), q.p(0.0, yg[4] + 1.0, 0.2)], st(0.4), -q.a)
        h.traufgesims(s, [auf(N, 0.0), auf(N, 4.40)], T, P, 0.30, ende=0.05, hoch=0.16)
        h.traufgesims(s, [auf(N, 11.30), NW, dw, do, NO], T, P, 0.30, ende=0.05, hoch=0.16)
        rahmenbalkon(h, s, S1, [(0.28, 4.25), (5.95, 10.55), (11.95, LS - 0.28)], VOR, yg[1:])
        rahmenbalkon(h, s, W1, [(4.30, 10.0)], 1.30, yg[1:], scheiben=((10.0, 10.25),))
        rahmenbalkon(h, s, O1, [(3.40, 9.40)], 1.30, yg[1:], scheiben=((3.15, 3.40),))
        q = rahmen(h, S1)
        if s < 2:                                 # Seitengeländer und Holzwand am Ende des Vorbaus
            for x in (0.04, LS - 0.04):
                r = rahmen(h, (innen(S1, x, -VOR + 0.32), innen(S1, x, -0.05)))
                for y in yg[1:]:
                    plattenfeld(n, r, 0.0, VOR - 0.38, y, 0.0)
            r = rahmen(h, (innen(S1, LS - 0.10, -0.02), innen(S1, LS - 0.10, -VOR + 0.30)))
            for i in range(8):
                kiste(n, "Holzbraun", r, 0.02 + i * 0.135, 0.02 + i * 0.135 + 0.11, h.grund(*S1), h.grund(*S1) + 1.85, -0.015 if i % 2 else 0.015, 0.03 if i % 2 else 0.06)
            fallrohre(h, s, O2, (0.10,), yg[4] + 0.9)
            fallrohre(h, s, W2, (0.90,), yg[4] + 0.9)
        # Dreiecksgaube: flache, leicht angehobene Dachfläche mit schrägen Wangen
        r, xa, xb, H = rahmen(h, N), 4.40, 11.30, 0.55
        y = lambda t: WAND + STEIG * t                                                        # noqa: E731
        mi, tm = (xa + xb) / 2, 5.0
        l, m_, k = r.p(xa, y(-0.3) + H, -0.30), r.p(xb, y(-0.3) + H, -0.30), r.p(mi, y(tm) + H * 0.6, tm)
        l2, m2, k2 = r.p(xa - 0.5, y(-0.3), -0.30), r.p(xb + 0.5, y(-0.3), -0.30), r.p(mi, y(tm + 0.9), tm + 0.9)
        flaeche(n, Z, [l, m_, k], st(0.42, 1.0), UP)
        flaeche(n, Z, [l2, l, k, k2], st(0.42, 1.0), UP - r.u)
        flaeche(n, Z, [m_, m2, k2, k], st(0.42, 1.0), UP + r.u)
        kiste(n, P, r, xa, xb, T - 0.02, y(-0.3) + H - 0.03, -0.24, 0.02)
        for x, vz in ((xa, -1), (xb, 1)):
            flaeche(n, P, [r.p(x, T - 0.02, -0.24), r.p(x + vz * 0.5, T - 0.02, -0.24), r.p(x, y(-0.3) + H - 0.03, -0.24)], st(0.4), r.a)
        if s < 2:
            kiste(n, "Rinne", r, xa - 0.05, xb + 0.05, y(-0.3) + H - 0.06, y(-0.3) + H + 0.02, -0.42, -0.28)
        schornstein(h, s, N, 9.15, 4.1, 15.4, 17.45, 0.55, 0.55, "Blechgrau")
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=P, rueckreihen=yg, zutaten=[oben])


def einschnitt(h, s, dach, f, x0, x1, t0, t1, boden_, wand_="Blechgrau", belag="Holzbraun", tuer=2.4):
    """Dacheinschnitt mit Holzboden zwischen den Tiefen t0 und t1 hinter der Front f, Wände bis zur Dachfläche, heller Rand. Das Dach spart der Aufrufer im Umriss aus"""
    n, R = h.netze[s], rahmen(h, f)
    E = [(x0, t0), (x1, t0), (x1, t1), (x0, t1)]
    flaeche(n, belag, [R.p(x, boden_, t) for x, t in E], st(0.4), UP)
    for (a, ta), (b, tb) in zip(E, E[1:] + E[:1]):
        K = dach.kante(innen(f, a, ta), innen(f, b, tb))
        oben_ = [(a + (b - a) * w, ta + (tb - ta) * w, y) for w, y in K]
        nach_innen = R.u * ((x0 + x1) / 2 - (a + b) / 2) - R.a * ((t0 + t1) / 2 - (ta + tb) / 2)
        for (xa, sa, ya), (xb, sb, yb) in zip(oben_, oben_[1:]):
            flaeche(n, wand_, [R.p(xa, boden_, sa), R.p(xb, boden_, sb), R.p(xb, yb + 0.12, sb), R.p(xa, ya + 0.12, sa)], st(0.42), nach_innen)
            if s < 2:                             # Aufkantung außen und Abdeckung
                d = nach_innen / np.linalg.norm(nach_innen) * -0.12
                flaeche(n, wand_, [R.p(xa, ya - 0.10, sa) + d, R.p(xb, yb - 0.10, sb) + d, R.p(xb, yb + 0.12, sb) + d, R.p(xa, ya + 0.12, sa) + d], st(0.42), d)
                flaeche(n, wand_, [R.p(xa, ya + 0.12, sa), R.p(xb, yb + 0.12, sb), R.p(xb, yb + 0.12, sb) + d, R.p(xa, ya + 0.12, sa) + d], st(0.5), UP)
    o = oeffnung((x0 + x1) / 2, tuer, boden_ + 0.08, min(dach.hoehe(innen(f, (x0 + x1) / 2, t1)) - 0.10, boden_ + 2.2))
    scheibe(n, R0(R, t1 - 0.02), o, s, "Fensterweiss", (x0, t0, boden_), "zwei", tief=0.0 if s < 2 else -0.004)


def hermsdorfer2(h):
    """Hermsdorfer Straße 2, Ecke Burgkstraße: viergeschossiges Eckhaus, helles Erdgeschoss, ziegelrote Obergeschosse mit hellen Einfassungen, abgeschrägte Ecke aus hellem Stein. Straßenbilder gibt es nicht.
    Belegt: Dach mit Hofflügel, Flachdach des Hofanbaus und zwei Dacheinschnitten (DOM1, Orthophotos), Achsen, Fensterhöhen und Farben der Südseite (2025 entzerrt), Vorsprung des Eckfelds um rund 0,25 m, Balkone im Hof (2012).
    Weniger sicher: Achsen der Burgkstraße (2018 und 2021 im Schatten). ANNAHME: Haustür im nördlichen Vorsprung, Klinker statt Putz, Form der Verdachungen, Fensterteilung, Bauart der Balkone"""
    NW, H1, H2, SW = (-2317.0, 408.24), (-2315.79, 413.22), (-2318.12, 413.8), (-2314.87, 427.2)
    SO, EO, B1, B2, NO, N0 = (-2301.06, 423.85), (-2299.54, 421.57), (-2302.96, 407.72), (-2302.74, 407.67), (-2303.33, 405.31), (-2303.8, 405.25)
    WAND, STEIG, UE, V_, K, ST, EG, Z = 16.30, 0.65, 0.42, 0.25, "Klinkerlachs", "Sandstein", "PutzHell", "Schiefer"
    S0, E0, W1, WH, W2 = [SW, SO], [EO, B1], [NW, H1], [H1, H2], [H2, SW]
    LS, LE, LW = math.dist(*S0), math.dist(*E0), math.dist(*W2)
    XS, XE, TU = 10.0, 3.75, 3.05                 # Kanten des Eckfelds, Breite des Hofanbaus
    vor = parallel([SW, SO, EO, B1], [-V_, -V_, -V_, 0.0])
    s1, s1v, e1, e1v = innen(S0, XS, 0.0), innen(S0, XS, -V_), innen(E0, XE, 0.0), innen(E0, XE, -V_)
    S1, S2, EC, E2, E1, EN = [SW, s1], [s1v, vor[1]], [vor[1], vor[2]], [vor[2], e1v], [e1, B1], [B2, NO]
    lang = [NW, innen(W1, 12.0, 0.0)]             # Hofwand des Hauptflügels, über den Winkel hinaus verlängert
    aus = parallel([SW, SO, EO, B1, NW, H1, H2], [-UE, -UE, -UE, 0.0, -UE, -UE, -UE])
    aus[3], aus[4] = innen([EO, B1], math.dist(EO, NO) + 0.02, -UE), innen(W1, 0.0, -UE)
    umriss = Polygon([*aus[:4], N0, NW, *aus[4:]])
    ecke_ = lambda f, x0, x1, t0, t1: Polygon([innen(f, x0, t0), innen(f, x1, t0), innen(f, x1, t1), innen(f, x0, t1)])         # noqa: E731
    D1, D2 = (lang, 3.15, 7.15, 1.35, 3.95), (W2, 6.45, 11.45, 1.20, 3.55)
    anbau = ecke_(W2, -0.6, TU, -1.0, 2.45)
    dach = walmdach(h, [[S0, [SO, EO], E0, lang], [S0, [SO, EO], E0, WH, W2]], umriss, WAND, STEIG)
    h.haupt["roof"] = []
    rest = umriss.difference(anbau).difference(ecke_(*D1)).difference(ecke_(*D2))
    for d in shapely.constrained_delaunay_triangles(rest.buffer(0)).geoms:
        h.haupt["roof"] += dach.dreiecke(d)
    h.haupt["rings"] = [[SW, SO, EO, B1, B2, NO, N0, NW, H1, H2][::-1]]
    T, TA = round(WAND - UE * STEIG, 2), 17.25
    ys = (1.0, 4.6, 8.4, 12.2)
    reihen = [dict(y=y, stoff=EG if g == 0 else K, br=b, fh=fh, gw=0.17, **({"dach": "gerade"} if g in (1, 2) else {})) for g, (y, b, fh) in enumerate(zip(ys, (0.90, 0.90, 0.95, 0.90), (1.75, 2.10, 1.95, 1.85)))]
    A = dict(sockel=1.0, sockelstoff="Sockelstein", stein=ST, rahmen="Fensterweiss", tuer="Holztuer", teilung="T", b=0.98, oben=T + 0.05, baender=[(4.10, 0.46, 0.12), (8.30, 0.12, 0.05), (12.10, 0.12, 0.05), (15.45, T - 15.45, 0.05)], reihen=reihen, steilbis=False)
    G = {g: dict(dach="dreieck", b=1.10) for g in (1, 2)}
    C = {**A, "teilung": "drei", "b": 1.95, "reihen": [dict(y=y, stoff=EG if g == 0 else ST, br=r["br"], fh=r["fh"], gewaende=None) for g, (y, r) in enumerate(zip(ys, reihen))]}
    H = {**A, "baender": [], "reihen": [{**r, "dach": None, "gw": 0.14} for r in reihen]}
    tr = {g: dict(br=0.06, fh=2.55, b=1.0, gewaende=None) for g in (1, 2, 3)}
    for f, a, ax in ((S1, A, [e(x) for x in (1.35, 3.25, 5.17, 7.05, 8.95)]), (S2, A, [e(2.22, je=G)]), (EC, C, [e(math.dist(*EC) / 2)]), (E2, A, [e(math.dist(*E2) - XE + 1.95, je=G)]),
                     (E1, A, [e(x - XE) for x in (4.75, 6.45, 8.20, 9.95, 11.70, 13.35)]), ([B1, B2], A, []), (EN, A, [e(1.21, je={0: dict(art="tuer", b=1.35, ab=0.15, bis=3.35, tuerglas=True), **G})]),
                     ([NO, N0], A, []), ([N0, NW], H, []), (W1, H, [e(1.45), e(3.75, je=tr)]), (WH, {**H, "oben": TA}, []), ([H2, auf(W2, TU)], {**H, "oben": TA}, [e(1.55)]),
                     ([auf(W2, TU), SW], H, [e(x - TU, **k) for x, k in ((4.85, {}), (7.35, dict(je=tr)), (9.55, dict(je=tr)))])):
        h.front(*f, {**a, "achsen": ax})

    def oben(h, s):
        n = h.netze[s]
        g = dict(ende=0.08, hoch=0.30)
        h.traufgesims(s, [SW, SO, EO, innen(E0, math.dist(EO, NO), 0.0)], T, ST, UE, **g)
        h.traufgesims(s, [NW, auf(W1, 5.1)], T, ST, UE, **g)
        h.traufgesims(s, [auf(W2, TU), SW], T, ST, UE, **g)
        brandwand(h, s, [N0, NW], T - 0.1, WAND, dach.hoehe, EG)
        einschnitt(h, s, dach, *D1, 16.35)
        einschnitt(h, s, dach, *D2, 16.35)
        # Blechstreifen über der Traufe
        P3 = lambda q: np.array([h.lokal(q)[0], dach.hoehe(q) + 0.035, h.lokal(q)[1]])         # noqa: E731
        a_, i_ = parallel([SW, SO, EO, B1], [-UE + 0.03] * 3 + [0.0]), parallel([SW, SO, EO, B1], [0.5] * 3 + [0.0])
        q_ = [(innen(W2, TU, -UE + 0.03), a_[0], i_[0], innen(W2, TU, 0.5)), (a_[0], a_[1], i_[1], i_[0]), (a_[1], a_[2], i_[2], i_[1]), (a_[2], innen(E0, math.dist(EO, NO), -UE + 0.03), innen(E0, math.dist(EO, NO), 0.5), i_[2])]
        a_[0], i_[0] = (tuple(schnitt_(np.asarray(innen(W2, 0.0, d)), np.subtract(SW, H2), np.asarray(innen(S0, 0.0, d)), np.subtract(SO, SW))) for d in (-UE + 0.03, 0.5))
        q_[0], q_[1] = (q_[0][0], a_[0], i_[0], q_[0][3]), (a_[0], a_[1], i_[1], i_[0])
        if s < 2:
            for q in q_:
                flaeche(n, "Blechgrau", [P3(p) for p in q], st(0.42, 0.0), UP)
        # Hofanbau: Flachdach mit Blechrand, Wände über der Dachschräge
        R, y0 = rahmen(h, W2), TA + 0.10
        flaeche(n, "Blechgrau", [R.p(-0.12, y0, -0.12), R.p(TU + 0.12, y0, -0.12), R.p(TU + 0.12, y0, 2.57), R.p(-0.12, y0, 2.57)], st(0.5, 0.0), UP)
        for a, b in (((-0.12, -0.12), (TU + 0.12, -0.12)), ((TU + 0.12, -0.12), (TU + 0.12, 2.57)), ((TU + 0.12, 2.57), (-0.12, 2.57)), ((-0.12, 2.57), (-0.12, -0.12))):
            m = R.u * ((a[0] + b[0]) / 2 - TU / 2) - R.a * ((a[1] + b[1]) / 2 - 1.2)
            flaeche(n, "Blechgrau", [R.p(a[0], y0 - 0.22, a[1]), R.p(b[0], y0 - 0.22, b[1]), R.p(b[0], y0, b[1]), R.p(a[0], y0, a[1])], st(0.42, 0.0), m)
        flaeche(n, EG, [R.p(TU, T - 0.4, 0.0), R.p(TU, y0 - 0.02, 0.0), R.p(TU, y0 - 0.02, 1.62), R.p(TU, WAND - 0.05, 0.0)], st(0.4), R.u)
        flaeche(n, EG, [R.p(0.0, T - 0.4, 0.0), R.p(0.0, T - 0.4, 2.45), R.p(0.0, y0 - 0.02, 2.45), R.p(0.0, y0 - 0.02, 0.0)], st(0.4), -R.u)
        flaeche(n, EG, [R.p(0.0, 16.3, 2.45), R.p(TU, 16.3, 2.45), R.p(TU, y0 + 0.75, 2.45), R.p(0.0, y0 + 0.75, 2.45)], st(0.4), R.a)
        turm(h, s, W1, 2.45, 5.0, 1.55, (4.6, 8.4, 12.2))
        turm(h, s, W2, 6.30, 10.60, 1.55, (4.6, 8.4, 12.2))
        # helle Lagen im Ziegelwerk der Eckfelder
        for f, m, b in ((S2, 2.22, 0.85), (E2, math.dist(*E2) - XE + 1.95, 0.85), (EN, 1.21, 0.85)):
            L = math.dist(*f)
            h.pilaster(s, *f, [(a, c, y, y + 0.20) for y in (5.75, 6.95, 9.60, 10.80, 13.40, 14.60) for a, c in ((0.0, m - b), (m + b, L))], ST, 0.03)
        if s < 2:
            kellerfenster(h, s, S1, (1.35, 3.25, 5.17, 7.05, 8.95), 0.25, 0.70, 0.80)
            kellerfenster(h, s, E1, tuple(x - XE for x in (4.75, 6.45, 8.20, 9.95, 11.70, 13.35)), 0.35, 0.75, 0.80)
            fallrohre(h, s, S1, (0.15, XS - 0.12), T)
            fallrohre(h, s, E1, (0.12, LE - XE - 0.15), T)
            fallrohre(h, s, W2, (LW - 0.2,), T)
        for x, z, b, l in ((-2306.1, 407.1, 1.25, 1.0), (-2305.7, 408.7, 0.95, 1.1), (-2305.1, 411.1, 0.8, 1.1), (-2304.8, 413.3, 0.8, 1.1), (-2304.1, 415.5, 0.8, 1.1), (-2303.7, 417.3, 0.8, 1.1),
                           (-2309.9, 423.4, 0.8, 1.2), (-2306.7, 422.6, 0.8, 1.2), (-2304.9, 422.1, 0.8, 1.2), (-2314.6, 409.3, 1.0, 1.9), (-2315.2, 417.7, 0.9, 1.0)):
            dachluke(h, s, x, z, b, l)
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=K, rueckreihen=ys, zutaten=[oben])


def schleppgaube(h, s, f, x0, x1, t0, dach, y1, fenster, stoff, blech="Blechgrau", steig=0.08):
    """Breiter Dachaufbau hinter der Front f: Wand bei t0, flaches Blechdach bis in die Dachfläche. dach: Körper aus walmdach, y1: Oberkante vorn, fenster: [(Mitte, Breite, unten, oben, Teilung)]"""
    n, R = h.netze[s], rahmen(h, f)
    y = lambda t: dach.hoehe(innen(f, (x0 + x1) / 2, t))                                      # noqa: E731
    t1 = t0
    while y(t1) < y1 + steig * (t1 - t0) and t1 < 9.0:
        t1 += 0.02
    V = R0(R, t0)
    lo = [oeffnung(m, b, u, o) for m, b, u, o, _ in fenster]
    wand(n, stoff, V, [(x0, y(t0) - 0.05), (x1, y(t0) - 0.05)], [(x0, y1), (x1, y1)], lo, st(0.42))
    for q, (m, *_, art) in zip(lo, fenster):
        if s < 2:
            leibung(n, stoff, V, q, 0.10, st(0.4, 0.0, 0.8))
        scheibe(n, V, q, s, "Fensterweiss", (m, t0, y1), art, tief=0.10 if s < 2 else -0.004)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, stoff, [R.p(x, y(t0) - 0.05, t0), R.p(x, y1, t0), R.p(x, y1 + steig * (t1 - t0), t1)], st(0.4), R.u * vz)
    a, b, v_, h_ = x0 - 0.15, x1 + 0.15, t0 - 0.25, t1 + 0.1
    yo = lambda t: y1 + 0.10 + steig * (t - t0)                                               # noqa: E731
    flaeche(n, blech, [R.p(a, yo(v_), v_), R.p(b, yo(v_), v_), R.p(b, yo(h_), h_), R.p(a, yo(h_), h_)], st(0.5, 0.0), UP)
    flaeche(n, blech, [R.p(a, yo(v_) - 0.16, v_), R.p(b, yo(v_) - 0.16, v_), R.p(b, yo(v_), v_), R.p(a, yo(v_), v_)], st(0.42, 0.0), R.a)
    flaeche(n, blech, [R.p(a, yo(v_) - 0.16, v_), R.p(b, yo(v_) - 0.16, v_), R.p(b, y1, t0), R.p(a, y1, t0)], st(0.35, 0.0), -UP)
    for x, vz in ((a, -1), (b, 1)):
        flaeche(n, blech, [R.p(x, yo(v_) - 0.16, v_), R.p(x, yo(v_), v_), R.p(x, yo(h_), h_), R.p(x, yo(h_) - 0.16, h_)], st(0.42, 0.0), R.u * vz)


def burgk17(h):
    """Burgkstraße 17. Straßenfront nach Foto Burgkstr19-DD.jpg (2013, linker Rand): gelber Klinker, Sandstein im Erdgeschoss, blaue Fenster, gerade Verdachungen, Gesimse auf Höhe von Nr. 19; je drei Achsen
    beiderseits des Mittelvorsprungs, bestätigt an den Orthophotos 2015 und 2021. Dach mit breitem Aufbau, Hofanbau mit Dachterrasse, Dachfenster und Trittstufen nach DOM1 und Orthophotos 2012 bis 2025.
    ANNAHME: Tür in der Mitte, Türfarbe, Fenster und Farbe der Hofseite"""
    F = [(-2303.80, 405.25), (-2305.16, 398.97)], [(-2304.74, 398.88), (-2305.24, 396.70)], [(-2305.64, 396.78), (-2306.76, 391.57)]
    SO, NO, NW, w1, w2, w3, w4, SW = F[0][0], F[2][1], (-2320.53, 394.88), (-2319.74, 398.49), (-2321.34, 398.87), (-2319.88, 405.03), (-2317.88, 404.54), (-2317.0, 408.24)
    T, STEIG, UE, P, ST = 16.4, 0.63, 0.30, "Putzcreme", "Sandstein"
    W = [(-2320.2, 394.8), SW]                    # Hofwand des Haupthauses
    L3, xs = math.dist(*F[2]), lambda p: float(np.dot(np.subtract(p, W[0]), np.subtract(W[1], W[0])) / math.dist(*W))         # noqa: E731
    a0, a1 = xs(w1), xs(w4)
    umriss = Polygon([SO, F[0][1], F[2][0], NO, innen(W, 0.0, -UE), innen(W, a0, -UE), innen(W, a0, 0.0), innen(W, a1, 0.0), innen(W, a1, -UE), innen(W, math.dist(*W), -UE)])
    dach = walmdach(h, [[[SO, NO], versatz(NO, NW, 40.0), W, versatz(SW, SO, 40.0)]], umriss, T, STEIG)
    h.haupt["rings"] = [[*F[0], *F[1], *F[2], NW, w1, w2, w3, w4, SW][::-1]]
    ys = (1.2, 5.5, 9.3, 12.9)
    TH = round(T - UE * STEIG, 2)
    A = dict(sockel=1.1, sockelstoff="Sockelstein", stein=ST, rahmen="Fensterblau", tuer="Tuerblau", teilung="T", b=0.95, oben=TH + 0.05, reihen=[dict(y=y, stoff=P, br=0.80, fh=1.75, gw=0.13) for y in ys], steilbis=False)
    strasse = gelbes_haus(h, *F, (1.35, 3.2, 5.05), (L3 - 4.25, L3 - 2.7, L3 - 1.1), gelb(0.31, T, "Fensterblau", "Tuerblau"), T)
    for f, ax in (([NO, NW], []), ([NW, w1], [e(1.85)]), ([w1, w2], []), ([w2, w3], [e(1.55), e(4.75)]), ([w3, w4], []), ([w4, SW], [e(1.90, je={0: dict(art="tuer", b=1.10, bis=3.0)})]), ([SW, SO], [])):
        h.front(*f, {**A, "achsen": ax})

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, W)
        g = dict(ende=0.08, hoch=0.26)
        h.traufgesims(s, [auf(W, 0.0), auf(W, a0)], TH, ST, UE, **g)
        h.traufgesims(s, [auf(W, a1), auf(W, math.dist(*W))], TH, ST, UE, **g)
        for f in ([NO, W[0]], [SW, SO]):
            brandwand(h, s, f, TH - 0.1, T, dach.hoehe, P)
        # Hofanbau mit Holzdeck, Geländer im Westen und Süden, Brüstungsmauer im Norden
        y0, tief = 16.42, 2.06
        flaeche(n, "Holzbraun", [R.p(a0, y0, -tief), R.p(a1, y0, -tief), R.p(a1, y0, 0.52), R.p(a0, y0, 0.52)], st(0.45), UP)
        q = rahmen(h, [w2, w3])
        for f, x0, x1 in (([w2, w3], 0.0, math.dist(w2, w3)), ([w3, w4], 0.0, math.dist(w3, w4))):
            r = rahmen(h, f)
            kiste(n, "Blechgrau", r, x0 - 0.05, x1, TH - 0.05, y0 + 0.04, -0.07, 0.10)
            flaeche(n, P, [r.p(x0, TH - 0.1, 0.0), r.p(x1, TH - 0.1, 0.0), r.p(x1, y0, 0.0), r.p(x0, y0, 0.0)], st(0.4), r.a)
        if s < 2:
            gelaender(h, s, [innen([w2, w3], 0.2, 0.05), innen([w2, w3], math.dist(w2, w3) - 0.06, 0.05), innen([w3, w4], math.dist(w3, w4), 0.05)], y0 + 0.04, hoch=1.0)
        r = rahmen(h, [w1, w2])
        kiste(n, P, r, 0.0, math.dist(w1, w2), TH - 0.1, 17.30, 0.0, 0.22)
        kiste(n, "Blechgrau", r, -0.04, math.dist(w1, w2) + 0.04, 17.30, 17.36, -0.04, 0.26)
        schleppgaube(h, s, W, 2.90, 9.28, 0.50, dach, 18.62, [(3.75, 1.1, 17.25, 18.45, "zwei"), (5.35, 1.6, 16.50, 18.45, "zwei"), (7.10, 1.1, 17.25, 18.45, "zwei"), (8.55, 0.9, 16.50, 18.45, "einfach")], P)
        for x, z, b, l in ((-2308.9, 394.2, 1.15, 1.25), (-2307.6, 398.0, 0.95, 1.2), (-2307.3, 400.2, 1.1, 1.2), (-2306.9, 402.4, 1.1, 1.3), (-2317.7, 395.7, 1.1, 1.3), (-2315.7, 405.1, 1.1, 1.2)):
            dachluke(h, s, x, z, b, l)
        o = [SO, NO]
        m = lambda p: (float(np.dot(np.subtract(p, o[0]), np.subtract(o[1], o[0])) / math.dist(*o)))                          # noqa: E731
        x = m((-2312.0, 400.3))
        schornstein(h, s, o, x, 6.45, 19.6, 21.55, 0.75, 0.55)
        q = rahmen(h, o)
        if s < 2:
            for i in range(9):                    # Trittstufen zum Schornstein
                t = 0.7 + i * 0.66
                y = T + STEIG * t
                kiste(n, "Blechgrau", q, x + 0.55, x + 1.05, y + 0.10, y + 0.14, t - 0.12, t + 0.14)
            n.rohr("Rinne", [q.p(x - 0.35, 18.2, 3.75), q.p(x - 0.35, 19.45, 3.75)], 0.07, 6, enden=True)
            fallrohre(h, s, [w4, SW], (0.25,), TH)
            fallrohre(h, s, [NW, w1], (0.25,), TH)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckwand=P, rueckreihen=ys, zutaten=[strasse, oben])


SUED = {"HSR6": (["HSR6"], "408_5654", burgk17), "HF8j": (["HF8j"], "408_5654", burgk12), "CFX8": (["CFX8"], "408_5654", burgk9), "CALR": (["CALR"], "408_5654", burgk7), "J5TR": (["J5TR"], "408_5654", emil2), "FCaR": (["FCaR"], "408_5654", hermsdorfer2)}
