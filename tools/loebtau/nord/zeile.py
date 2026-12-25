"""Burgkstraße 16 bis 22, Ostseite gegenüber der Einmündung der Grumbacher Straße.

Straßenbilder gibt es von diesem Abschnitt nicht. Die Dächer folgen dem DOM1, Achsen, Geschosse, Farben und Dachfenster den Orthophotos 2009 bis 2025: Sie zeigen die Wände schräg von oben, über Grundriss und
Traufecken entzerrt (Reste bis 0,3 m). Fensterteilung, Haustüren und Sockel sind ANNAHME.
"""
import math

import numpy as np
from shapely.geometry import Polygon

from bau import wand
from burgkstrasse import kastengaube
from fotos22 import dachprofil, kellerfenster
from gohliser23 import Walm, schnitt
from haus import UP, auf, d, e, flaeche, gewaende, kiste, oeffnung, rahmen, st
from kita import dachluke
from modern import bogengiebel, dachterrasse, deckeldach, dreiecke, parallel, stabbalkon, zwerchgiebel
from nachbarn import fallrohre


def innen(f, x, t):
    """Punkt bei x Metern längs der Front, t Meter hinter der Wand"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    return tuple(np.asarray(f[0]) + u * x + np.array([u[1], -u[0]]) * t)


def burgk20(h):
    """Burgkstraße 20, Eckhaus mit gelbem Putz und rotem Ziegeldach um einen flachen Blechdeckel, siehe zeile.py. Südfront aus den Orthophotos 2018 und 2025, Westfront 2012, Hofseite 2021.
    ANNAHME: Fenster der schrägen Südwestecke im Erdgeschoss, Haustür, Teilung der Fenster, Bauart der Hofbalkone, Fenster in den Zwerchgiebeln"""
    G, F, E, D, C, B, A, H = (-2304.53, 299.96), (-2300.94, 315.58), (-2298.9, 316.8), (-2280.74, 312.49), (-2283.09, 302.61), (-2287.66, 303.69), (-2289.7, 301.45), (-2290.86, 296.65)
    T, WAND, DECKEL, WEISS = 14.55, 14.90, 18.60, "Putzweiss"
    W, SW, S_, O, N, NO, HO = [G, F], [F, E], [E, D], [D, C], [C, B], [B, A], [A, H]
    P = deckeldach(h, [G, F, E, D, C, B, A, H], (0, 1, 2, 3, 4, 5, 6), (1,), WAND, 1.0, DECKEL)
    yg = [0.0, 4.40, 7.65, 10.90]                 # Geschossböden, Fenstermitten der Südfront bei 3,0, 6,3, 9,5 und 12,7 m
    fen = lambda g: dict(gewaende=WEISS, gw=0.17) if g else dict(gewaende=WEISS, gw=0.12)                            # noqa: E731
    reihen = [dict(y=y, stoff="Putzgelb" if g else "PutzHell", br=1.05 if g else 2.05, fh=1.75 if g else 1.70, **fen(g)) for g, y in enumerate(yg)]
    basis = dict(sockel=1.0, sockelstoff="Sockelstein", rahmen="Fensterweiss", tuer="Holztuer", teilung="T", b=1.05, stein=WEISS, reihen=reihen, oben=T + 0.05, baender=[(4.16, 0.22, 0.08)])
    ohne_eg, tuer = {0: dict(art="-")}, {g: dict(br=0.10, fh=2.55, gewaende=None) for g in (1, 2, 3)}
    fronten = [
        (W, [d(1.85, b=0.74), e(4.40), e(6.90, je={0: dict(art="tuer", b=1.45, ab=0.30, bis=3.35, x=6.75, tuerglas=True)}), d(9.45, b=0.74), e(13.70)]),
        (SW, [e(1.10, b=1.0, je={1: dict(br=0.10, fh=2.55)})]),
        (S_, [e(2.10, je=ohne_eg), e(1.62, b=0.72, je={g: dict(art="-") for g in (1, 2, 3)}), e(2.80, b=0.72, je={g: dict(art="-") for g in (1, 2, 3)}), *(e(x) for x in (5.90, 7.80, 9.70, 11.60, 13.50, 16.80))]),
        (O, [e(1.10), e(3.90, je=tuer), e(6.10, je=tuer), e(9.00)]), (N, [e(2.10), e(4.05, b=0.85)]), (NO, [e(1.60)]), (HO, [e(1.55, b=0.9), e(3.30, je=tuer)])]
    for f, ax in fronten:
        h.front(*f, {**basis, "achsen": ax})
    LO, LH = math.dist(*O), math.dist(*HO)

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [G, F, E, D, auf(O, LO / 2 - 3.3)], T, WEISS, 0.35, hoch=0.40)
        h.traufgesims(s, [auf(O, LO / 2 + 3.3), C, B, A], T, WEISS, 0.35, hoch=0.40)
        # Brandwand zu Nr. 22
        L = math.dist(H, G)
        wand(n, "PutzHell", rahmen(h, [H, G]), [(0.0, 13.9), (L, 13.9)], [(0.0, WAND), (3.70, DECKEL), (L - 3.70, DECKEL), (L, WAND)], [], st(0.42))
        zwerchgiebel(h, s, O, LO / 2, 3.3, T - 0.4, 15.95, 17.90, 3.6, "Putzgelb", "Biberschwanz", [(oeffnung(LO / 2 + a, 1.05, 14.35, 16.45), "T") for a in (-1.15, 1.15)], am_dach=WAND)
        zwerchgiebel(h, s, HO, LH / 2, LH / 2 - 0.05, T - 0.4, 15.30, 17.60, 3.4, "Putzgelb", "Biberschwanz", [(oeffnung(LH / 2, 1.05, 14.50, 16.40), "T")], am_dach=WAND, ueber=0.02)
        if s < 2:
            for f, ax in fronten[:3]:             # helle Felder unter den Fenstern
                R = rahmen(h, f)
                for a in ax:
                    if f is S_ and a["x"] in (1.62, 2.80):
                        continue
                    b = a["b"] + 0.11 if a.get("doppel") else a.get("b", 1.05) / 2
                    for g in (1, 2, 3):
                        if a.get("je", {}).get(g, {}).get("br", 1.05) > 0.5:
                            kiste(n, WEISS, R, a["x"] - b - 0.17, a["x"] + b + 0.17, yg[g] + 0.20, yg[g] + 0.92, -0.025, 0.0)
        stabbalkon(h, s, SW, 0.15, 2.20, yg[1] + 0.05, 1.05)
        for g in (1, 2, 3):
            stabbalkon(h, s, O, LO / 2 - 2.6, LO / 2 + 2.6, yg[g] + 0.05, 1.45)
            stabbalkon(h, s, HO, 2.0, 4.7, yg[g] + 0.05, 1.25)
        stabbalkon(h, s, O, LO / 2 - 1.9, LO / 2 + 1.9, 14.30, 1.45)
        if s < 2:
            R = rahmen(h, O)
            for x in (LO / 2 - 2.55, LO / 2 + 2.55):
                n.rohr("Gittergrau", [R.p(x, 0.0, -1.38), R.p(x, 11.0, -1.38)], 0.05, 6, enden=False)
        fallrohre(h, s, W, (11.40,), T)
        fallrohre(h, s, S_, (4.70, 14.90), T)
        for f, xs, b, l, t in ((W, (1.75, 4.70, 6.90, 9.40, 13.40), 1.0, 1.35, 1.35), (SW, (1.19,), 0.62, 0.95, 1.0), (S_, (2.10, 5.80, 8.60, 11.50, 13.40, 15.30), 1.0, 1.35, 1.35), (N, (1.9, 3.5), 0.75, 1.1, 1.6), (NO, (1.5,), 0.8, 1.1, 1.8)):
            for x in xs:
                dachluke(h, s, *innen(f, x, t), b, l)
        c = h.lokal((-2297.9, 302.0))             # Schornstein und Rand des Deckels
        n.quader("Eisengrau", np.array([c[0], DECKEL + 0.55, c[1]]), (0.55, 1.10, 1.05), (0.974, 0, -0.226))
        if s < 2:
            for p, q in zip(P, P[1:] + P[:1]):
                kiste(n, "Blechgrau", rahmen(h, (p, q)), 0.0, math.dist(p, q), DECKEL - 0.02, DECKEL + 0.05, -0.05, 0.12)
    return dict(traufe=T, dach="Biberschwanz", flachstoff="Blechgrau", mansarde=False, rueckwand="PutzHell", rueckreihen=(0.0, 4.40, 7.65, 10.90), zutaten=[oben],
                dachloch=[(O, LO / 2 - 3.3, LO / 2 + 3.3, 1.05), (HO, 0.05, LH - 0.05, 0.40)])


def versatz(p, q, d):
    """Kante um d nach außen versetzt"""
    u = np.subtract(q, p) / math.dist(p, q)
    n = np.array([-u[1], u[0]]) * d
    return tuple(np.asarray(p) + n), tuple(np.asarray(q) + n)


def brandwand(h, s, f, unten, wand_, hoehe, stoff="PutzHell"):
    """Freies Giebelfeld einer Brandwand bis unter die Dachfläche. hoehe: Funktion(Punkt) der Dachhöhe"""
    L = math.dist(*f)
    k = np.linspace(0.0, L, 41)
    y = [max(wand_, hoehe(np.asarray(f[0]) + np.subtract(f[1], f[0]) * x / L)) for x in k]
    P = [(k[0], y[0])] + [(k[i], y[i]) for i in range(1, 40) if abs(y[i - 1] - 2 * y[i] + y[i + 1]) > 1e-3] + [(k[-1], y[-1])]
    wand(h.netze[s], stoff, rahmen(h, f), [(0.0, unten), (L, unten)], P, [], st(0.42))


def burgk18(h):
    """Burgkstraße 18, heller Winkelbau mit rotem Ziegelwalmdach, siehe zeile.py. Dachflächen aus dem DOM1 (Rest 0,02 m), Burgkstraße aus dem Orthophoto 2012, Nordseite mit Vordach und dunklen Balkonen 2021,
    Hofseite 2018 und 2025. ANNAHME: Hoffronten nach Osten, Haustür, Teilung der Fenster, Bauart der Balkone, Ausbau der Dachterrassen"""
    C, P, Q, E, A, D = (-2296.2, 337.1), (-2291.75, 355.02), (-2280.09, 352.24), (-2281.57, 345.74), (-2273.21, 343.81), (-2275.84, 332.37)
    WAND, STEIG, UE, WEISS, Z = 14.0, 0.80, 0.35, "Putzweiss", "Biberschwanz"
    T = round(WAND - UE * STEIG, 2)
    W, OF, S_, O, N = [C, P], [Q, E], [E, A], [A, D], [D, C]
    vor = lambda f: versatz(*f, UE)                                                                # noqa: E731
    fern = versatz(P, Q, 30.0)
    dach = Walm([[vor(N), vor(W), vor(S_), vor(O)], [vor(N), vor(W), fern, vor(OF)]], STEIG, WAND - UE * STEIG)
    umriss = Polygon(parallel([C, P, Q, E, A, D], [-UE, 0.0, -UE, -UE, -UE, -UE]))
    roh = dach.dreiecke(umriss)
    h.teile[:] = [h.haupt]
    h.haupt["roof"], h.haupt["gables"], h.haupt["eave"] = roh, [], T
    h.haupt["rings"] = [[D, A, E, Q, P, C]]
    yg = [0.0, 4.10, 7.35, 10.60]                 # Fenstermitten der Nordseite bei 2,4, 5,9, 9,2 und 12,4 m
    reihen = [dict(y=y, stoff=WEISS, br=0.95 if g else 1.85, fh=1.62, gewaende="Fensterweiss", gw=0.13) for g, y in enumerate(yg)]
    basis = dict(sockel=0.9, sockelstoff="Sockelstein", rahmen="Fensterweiss", tuer="Holztuer", teilung="T", b=1.20, stein="Fensterweiss", reihen=reihen, oben=T + 0.05)
    tuer = {g: dict(br=0.10, fh=2.42, gewaende=None) for g in (1, 2, 3)}
    LN, LW, LO, LS, LF = (math.dist(*f) for f in (N, W, O, S_, OF))
    fronten = [
        (W, [e(x) for x in (2.90, 7.70, 10.35, 13.90, 16.50)]), (OF, [e(1.85, b=1.4, je=tuer), e(5.10)]),
        (S_, [e(1.45), e(4.20, b=1.4, je=tuer), e(6.50, b=0.80)]), (O, [e(2.10), e(4.90), e(8.20, b=1.4, je=tuer), e(10.60, b=0.9)]),
        (N, [e(2.35, b=1.3), e(7.10, b=1.3), e(10.05, b=1.3, je={0: dict(art="tuer", b=1.45, ab=0.15, bis=2.55, tuerglas=True)}), e(13.20, b=1.3), e(18.10, b=1.3, je=tuer)])]
    m, w = 9.15, 3.30                             # Zwerchgiebel zur Burgkstraße zwischen den beiden Fallrohren
    for f, ax in fronten:
        h.front(*f, {**basis, "achsen": ax, **(dict(frei=[(m - w, m + w)], felder=[(0.0, m - w, {}), (m - w, m + w, {}), (m + w, LW, {})]) if f is W else {})})

    def oben(h, s):
        h.traufgesims(s, [auf(W, m + w), P], T, WEISS, UE, ende=0.10, hoch=0.36)
        h.traufgesims(s, [Q, E, A, D, C, auf(W, m - w)], T, WEISS, UE, ende=0.10, hoch=0.36)
        zwerchgiebel(h, s, W, m, w, T + 0.05, 14.30, 16.55, 3.6, WEISS, Z, am_dach=WAND, steig=STEIG)
        dachterrasse(h, s, OF, 0.35, 3.40, 0.45, 3.20, 13.95, WAND, STEIG, Z)
        dachterrasse(h, s, O, 3.00, 6.20, 0.60, 2.95, 13.95, WAND, STEIG, Z)
        for g in (1, 2, 3):
            y = yg[g] + 0.05
            stabbalkon(h, s, OF, 0.20, 3.50, y, 1.20)
            stabbalkon(h, s, S_, 2.90, 5.60, y, 1.40)
            stabbalkon(h, s, O, 6.70, 9.70, y, 1.20)
            stabbalkon(h, s, N, 16.35, 20.0, y, 1.60, g="Eisengrau", platte="Eisengrau")
        n = h.netze[s]
        if s < 2:
            for f, xs, t in ((OF, (0.27, 3.43), 1.12), (S_, (2.97, 5.53), 1.32), (O, (6.77, 9.63), 1.12), (N, (16.42, 19.93), 1.52)):
                for x in xs:
                    n.rohr("Eisengrau" if f is N else "Gittergrau", [rahmen(h, f).p(x, 0.0, -t), rahmen(h, f).p(x, yg[3], -t)], 0.05, 6, enden=False)
        kiste(n, "Blechgrau", rahmen(h, N), 8.55, 11.75, 3.42, 3.58, -0.95, 0.0)
        fallrohre(h, s, W, (5.55, 12.65), T)
        fallrohre(h, s, N, (15.50,), T)
        for f, xs, b, l, t in ((N, (4.72, 5.68, 8.72, 9.68, 13.52, 14.48), 0.86, 1.55, 1.95), (W, (3.80, 4.85), 0.90, 1.05, 2.20), (W, (12.05,), 1.05, 1.05, 1.60), (W, (14.85, 15.95), 0.95, 1.10, 1.60), (S_, (0.60, 3.45), 0.95, 1.35, 1.40), (OF, (5.20,), 0.90, 1.10, 1.30)):
            for x in xs:
                dachluke(h, s, *innen(f, x, t), b, l)
        brandwand(h, s, [P, Q], T - 0.3, WAND, dach.hoehe)
        c = h.lokal((-2289.5, 341.7))
        n.quader("Klinkerrot", np.array([c[0], 18.70, c[1]]), (0.55, 2.0, 1.15), (0.971, 0, -0.241))
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=WEISS, rueckreihen=tuple(yg), zutaten=[oben],
                dachloch=[(W, m - w, m + w, 0.30), (OF, 0.35, 3.40, 3.20), (O, 3.00, 6.20, 2.95)])


def burgk16(h):
    """Burgkstraße 16, Mittelhaus mit flachem Risalit unter einem Segmentgiebel mit gewölbtem Blechdach, siehe zeile.py. Straßenfront aus dem Orthophoto 2012, Dach aus DOM1 und Orthophotos 2018 und 2025.
    ANNAHME: Fenster im Giebelfeld, Haustür, Teilung der Fenster, Fenster der Hofseite, Form der Hofgaube"""
    W1, W2, W3, W4, W5, W6 = (-2291.75, 355.02), (-2290.94, 358.28), (-2291.18, 358.34), (-2289.62, 365.17), (-2289.25, 365.09), (-2288.41, 368.44)
    O1, a, b, c, d_, e_, f_, g_, Q = (-2275.59, 365.45), (-2276.2, 362.8), (-2275.6, 362.64), (-2276.26, 359.84), (-2275.34, 359.64), (-2276.25, 355.8), (-2277.06, 356.0), (-2277.96, 351.73), (-2280.09, 352.24)
    WAND, STEIG, UE, WEISS, Z, PUTZ = 14.47, 0.80, 0.35, "Fensterweiss", "Biberschwanz", "Putz"
    T = round(WAND - UE * STEIG, 2)
    G = [(-2275.6, 362.64), (-2277.96, 351.73)]   # Hauptwand der Hofseite, davor der Risalit
    linie = lambda p, q: (np.asarray(p, float), np.subtract(q, p) / math.dist(p, q))                # noqa: E731
    kreuz = lambda f1, f2: tuple(schnitt(*linie(*f1), *linie(*f2)))                                # noqa: E731
    West, Ost = versatz(W1, W6, UE), versatz(*G, UE)
    dach = Walm([[West, versatz(W6, O1, 30.0), Ost, versatz(Q, W1, 30.0)]], STEIG, WAND - UE * STEIG)
    umriss = Polygon([kreuz(West, (Q, W1)), kreuz(West, (W6, O1)), kreuz(Ost, (W6, O1)), kreuz(Ost, (Q, W1))])
    h.teile[:] = [h.haupt]
    h.haupt["roof"], h.haupt["gables"], h.haupt["eave"] = dach.dreiecke(umriss), [], T
    h.haupt["rings"] = [[W1, Q, g_, f_, e_, d_, c, b, a, O1, W6, W5, W4, W3, W2]]
    yg = [0.0, 4.35, 7.65, 10.95]
    reihen = [dict(y=y, stoff=PUTZ, br=0.95 if g else 2.00, fh=1.65, gewaende=WEISS, gw=0.13) for g, y in enumerate(yg)]
    basis = dict(sockel=1.0, sockelstoff="Sockelstein", rahmen=WEISS, tuer="Holztuer", teilung="T", b=1.25, stein=WEISS, reihen=reihen, oben=T + 0.05, steilbis=False)
    tuer = {g: dict(br=0.10, fh=2.45, gewaende=None) for g in (1, 2, 3)}
    L1, R_, L3 = [W1, W2], [W3, W4], [W5, W6]
    LR = math.dist(*R_)
    KAEMPFER, SCHEITEL = 14.62, 16.55
    h.front(*L1, {**basis, "achsen": [e(1.75)]})
    h.front(*R_, {**basis, "oben": KAEMPFER - 0.02, "frei": [(0.0, LR)], "achsen": [e(2.10, je={0: dict(art="tuer", b=1.50, ab=0.30, bis=3.30, tuerglas=True)}), e(5.25)]})
    h.front(*L3, {**basis, "achsen": [e(1.75)]})
    hof = [([O1, a], [e(1.40)]), ([b, c], [e(1.45, b=1.5, je=tuer)]), ([d_, e_], [e(2.0, b=1.0)], 14.50), ([f_, g_], [e(2.30)]), ([g_, Q], [])]
    for f, ax, *hoch in hof:
        h.front(*f, {**basis, "achsen": ax, **({"oben": hoch[0]} if hoch else {})})
    LG, LH, SCHLEPP = math.dist(*G), math.dist(d_, e_), 0.45

    def oben(h, s):
        n = h.netze[s]
        for f in (L1, L3):
            h.traufgesims(s, f, T, WEISS, UE, ende=0.10, hoch=0.36)
        h.traufgesims(s, [kreuz(G, (W6, O1)), auf(G, 2.7)], T, WEISS, UE, ende=0.10, hoch=0.36)
        h.traufgesims(s, [auf(G, 6.9), G[1]], T, WEISS, UE, ende=0.10, hoch=0.36)
        bogengiebel(h, s, R_, 0.0, LR, KAEMPFER - 0.02, KAEMPFER, SCHEITEL, PUTZ, [(oeffnung(LR / 2 + x, 0.80, 14.76, 15.70), "einfach") for x in (-1.62, -0.54, 0.54, 1.62)], am_dach=WAND, steig=STEIG)
        brandwand(h, s, [W6, kreuz(G, (W6, O1))], T - 0.3, WAND, dach.hoehe, PUTZ)
        brandwand(h, s, [kreuz(G, (Q, W1)), W1], T - 0.3, WAND, dach.hoehe, PUTZ)
        dachterrasse(h, s, G, 7.60, 10.45, 0.70, 3.40, 14.35, WAND, STEIG, Z, wand_=PUTZ)
        zwerchgiebel(h, s, versatz(*G, -0.40), 5.97, 1.50, WAND, 15.75, 17.10, 3.2, PUTZ, Z, [(oeffnung(5.97, 0.95, 15.32, 16.45), "T")], am_dach=WAND + 0.32, steig=STEIG, ueber=0.15)
        # Schleppdach über dem Hofrisalit
        R, y = rahmen(h, (d_, e_)), lambda t: 14.60 + SCHLEPP * t
        flaeche(n, Z, [R.p(-0.12, y(-0.3), -0.3), R.p(LH + 0.12, y(-0.3), -0.3), R.p(LH + 0.12, y(2.5), 2.5), R.p(-0.12, y(2.5), 2.5)], st(0.4, 1.0), UP)
        flaeche(n, WEISS, [R.p(-0.12, y(-0.3) - 0.16, -0.3), R.p(LH + 0.12, y(-0.3) - 0.16, -0.3), R.p(LH + 0.12, y(-0.3), -0.3), R.p(-0.12, y(-0.3), -0.3)], st(0.45, 0.0), R.a)
        flaeche(n, WEISS, [R.p(-0.12, y(-0.3) - 0.16, -0.3), R.p(LH + 0.12, y(-0.3) - 0.16, -0.3), R.p(LH + 0.12, y(-0.3) - 0.16, 0.0), R.p(-0.12, y(-0.3) - 0.16, 0.0)], st(0.35, 0.0), -UP)
        for x, vz in ((0.0, -1), (LH, 1)):
            flaeche(n, PUTZ, [R.p(x, T - 0.1, 0.0), R.p(x, y(0.0), 0.0), R.p(x, y(2.5), 2.5), R.p(x, T - 0.1, 2.5)], st(0.4), R.u * vz)
        for g in (1, 2, 3):
            stabbalkon(h, s, [b, c], 0.05, 2.83, yg[g] + 0.05, 1.20, platte="Putzweiss")
        if s < 2:
            for x in (0.12, 2.76):
                n.rohr("Gittergrau", [rahmen(h, (b, c)).p(x, 0.0, -1.12), rahmen(h, (b, c)).p(x, yg[3], -1.12)], 0.05, 6, enden=False)
        fallrohre(h, s, L1, (3.24,), T)
        fallrohre(h, s, L3, (0.12,), T)
        for f, xs, b_, l, t in (([W1, W6], (1.63, 11.40), 1.15, 1.10, 1.60), ([W1, W6], (5.05, 6.65), 1.50, 1.62, 3.72), ([W1, W6], (5.05, 6.65), 1.50, 1.62, 5.06), (G, (6.60,), 0.80, 0.95, 5.90), (G, (2.85, 3.75), 0.85, 1.35, 2.75), (G, (-1.40,), 1.05, 1.15, 5.90), (G, (-0.55,), 0.80, 0.80, 2.30)):
            for x in xs:
                dachluke(h, s, *innen(f, x, t), b_, l)
        q = h.lokal((-2285.9, 354.35))
        n.quader("Klinkerrot", np.array([q[0], 19.70, q[1]]), (0.60, 1.9, 0.95), (0.971, 0, -0.241))
    return dict(traufe=T, dach=Z, mansarde=False, rueckwand=PUTZ, rueckreihen=tuple(yg), zutaten=[oben],
                dachloch=[(R_, 0.0, LR, 0.45), (G, 7.60, 10.45, 3.40)])


def burgk22(h):
    """Burgkstraße 22 in der Bauart der Nachbarn 24 und 26: Sandsteinerdgeschoss, rote Klinker, steiler Schieferstreifen mit zwei Gauben, kleiner Zwerchgiebel, siehe zeile.py.
    Belegt sind das Dach (DOM1, Orthophotos 2009 bis 2025), die Lage der Gauben und des Giebels, die Farben von Erdgeschoss und Obergeschossen (Orthophoto 2012, Vergleich mit Nr. 26) und ungefähr die Achsen (Helligkeitsverlauf 2012, Abstand rund 1,7 m wie bei Nr. 26).
    ANNAHME: Geschosshöhen nach Nr. 26, Haustür in der dunklen Mittelachse, Fensterformen, Gesimse, Fenster der Hofseite"""
    T, K, F, ST = 12.10, "KlinkerZiegel", "Fensterweiss", "Sandstein"
    NW, SW, SO, NO = (-2307.68, 286.22), (-2304.53, 299.96), (-2290.86, 296.65), (-2293.93, 283.05)
    r1, r2, r3, r4 = (-2291.7, 292.95), (-2290.56, 292.68), (-2291.99, 286.62), (-2293.07, 286.87)
    O = [NW, SW]
    L, m, w = math.dist(*O), 6.50, 1.90
    xs = (0.90, 2.50, 4.05, 8.90, 10.55, 12.25)
    A = dict(sockel=0.50, sockelstoff="Quaderstein", stein=ST, rahmen=F, tuer="Holztuer", b=0.86, teilung="T", baender=[(4.02, 0.12, 0.08), (4.14, 0.16, 0.16)], oben=T, reihen=[
        dict(y=0.50, stoff="Quaderstein", br=1.02, fh=1.80, gewaende=None), dict(y=4.30, stoff=K, br=0.80, fh=1.80, gw=0.17), dict(y=8.00, stoff=K, br=0.78, fh=1.78, gw=0.17)])
    h.teile[:] = [h.haupt]
    h.front(*O, {**A, "achsen": [e(x) for x in xs[:3]] + [e(m, je={0: dict(art="tuer", b=1.35, form="korb", ab=-0.15, bis=2.85, tuerglas=True)})] + [e(x) for x in xs[3:]]})
    seiten = dachprofil(h, O, [(0.0, T), (0.72, 14.30), (6.70, 17.40), (14.25, 13.40)], tief=13.95)
    h.haupt["rings"], HOF, TH = [[NW, NO, r4, r3, r2, r1, SO, SW]], "PutzHell", 13.40
    reihen = [dict(y=y, stoff=HOF, br=0.95, fh=1.60, gewaende=F, gw=0.12) for y in (0.5, 4.0, 7.25, 10.5)]
    B = dict(sockel=0.50, sockelstoff="Sockelstein", rahmen=F, tuer="Holztuer", teilung="T", b=1.05, stein=F, reihen=reihen, steilbis=False)
    hof = [([SO, r1], [e(1.90)], TH + 0.05), ([r2, r3], [e(1.55), e(4.65)], 14.15), ([r4, NO], [e(1.95)], TH + 0.05)]
    for f, ax, hoch in hof:
        h.front(*f, {**B, "achsen": ax, "oben": hoch})

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, O)
        seiten(h, s)
        for x0, x1 in ((0.0, m - w), (m + w, L)):
            h.traufgesims(s, [auf(O, x0), auf(O, x1)], T, vor_=0.34, hoch=0.42, ende=0.40)
        h.pilaster(s, *O, [(m - w, m + w, T - 0.26, T - 0.02)], vor_=0.07)
        o = oeffnung(m, 0.92, T + 0.62, T + 2.22)
        zwerchgiebel(h, s, O, m, w, T, 14.42, 16.10, 4.4, K, "Schiefer", [(o, "T")], ort=ST, am_dach=13.93, steig=0.52, ueber=0.12)
        for x, vz in ((m - w, -1), (m + w, 1)):
            flaeche(n, K, [R.p(x, T, 0.0), R.p(x, 13.9, 0.0), R.p(x, 14.32, 0.76)], st(0.4), R.u * vz)
        if s < 2:
            gewaende(n, R, [o], ST, s, 0.15, True)
        for x in (1.30, 10.00):
            kastengaube(h, s, O, x, 1.30, (x,), T + 0.02, T + 1.84, 0.62, fb=0.82)
            kiste(n, "Blechgrau", R, x - 0.80, x + 0.80, T + 1.95, T + 1.99, -0.14, 0.62)
        kellerfenster(h, s, O, xs, -0.14, 0.52, 0.32)
        fallrohre(h, s, O, (m - w + 0.16, m + w - 0.16), T)
        # Walmdach des Hofrisalits, läuft in die Hauptschräge
        f = [r2, r3]
        Q, LQ, hang, yw, u_ = rahmen(h, f), math.dist(*f), 0.47, 14.19, 0.30
        y = lambda t: yw + hang * t                                                             # noqa: E731
        mi = LQ / 2
        a, b, c, d_ = Q.p(-u_, y(-u_), -u_), Q.p(LQ + u_, y(-u_), -u_), Q.p(mi, y(mi), mi), Q.p(mi, y(mi), 5.2)
        for P in ([a, b, c], [a, c, d_, Q.p(-u_, y(-u_), 2.7)], [b, Q.p(LQ + u_, y(-u_), 2.7), d_, c]):
            flaeche(n, "Schiefer", P, st(0.4, 1.0), UP)
        h.traufgesims(s, [auf(f, 0.0), auf(f, LQ)], 14.03, F, 0.28, ende=0.05, hoch=0.25)
        for g in (hof[0][0], hof[2][0]):
            h.traufgesims(s, g, TH, F, 0.28, ende=0.05, hoch=0.25)
        fallrohre(h, s, [SO, r1], (3.6,), TH)
        dachluke(h, s, *innen(O, 3.05, 5.35), 0.75, 0.75)
        if s < 2:
            i, j = innen(O, 0.0, 6.70), innen(O, L, 6.70)
            n.rohr("Blechgrau", [np.array([*(h.lokal(p)[:1]), 17.42, h.lokal(p)[1]]) for p in (i, j)], 0.09, 6, enden=True)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckwand=HOF, rueckreihen=(0.5, 4.0, 7.25, 10.5), zutaten=[oben],
                dachloch=[(O, m - w, m + w, 0.95), (O, 1.30 - 0.62, 1.30 + 0.62, 0.45), (O, 10.0 - 0.62, 10.0 + 0.62, 0.45)])


ZEILE = {"Bgzj": (["Bgzj"], "408_5654", burgk20), "IsSd": (["IsSd"], "408_5654", burgk18), "DJ5Z": (["DJ5Z"], "408_5654", burgk16), "H6Zs": (["H6Zs"], "408_5654", burgk22)}
