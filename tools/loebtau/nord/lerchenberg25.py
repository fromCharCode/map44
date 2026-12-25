"""Am Lerchenberg 25, Eckhaus am nördlichen Ende der Burgkstraße: Klinkerbau mit zwei Eckerkern, die als Türme über das Dach steigen.

Belege: Commons-Foto 040414 (17. Juni 2022, von der Pennricher Straße), Foto der Erdgeschossfront (AmLerchenberg25 Rest DD), Straßenbilder von 2017 (KartaView), DOM1, Orthophotos 2012 bis 2025.
Kamera des Fotos an Grundriss, Dachkante und Turmtraufe angepasst (0,6 px); daraus Achsen, Gesimse, Fensterhöhen und der Balkon an der Burgkstraße.
"""
import math

import numpy as np

from bau import leibung, umlauf, wand
from fotos22 import flach, gesims, kellerfenster
from haus import e, flaeche, kiste, oeffnung, rahmen, scheibe, st
from nachbarn import fallrohre
from platz import bankkonsolen, dachfenster, giebelchen, steinbalkon
from suedhaeuser import Mansarde
from zeile import brandwand, innen, versatz

K, ST, WE, FR = "KlinkerDunkel", "Sandstein", "Werkstein", "Fenstergruen"
G0, H1, H2, H3, H4, T, KN, TOP = 4.28, 5.15, 8.55, 11.92, 13.98, 14.88, 17.00, 17.92          # Gurte und Sohlbänke, Traufe, Dachkante, Traufe der Türme


def eckerker(h, s, f, m, b, vor, seite, dachstoff="Blechgrau"):
    """Werksteinerker vor der Ecke f, Mitte m: Fächerkonsole, drei Geschosse mit Gesimsen, darüber der Turm auf quadratischem Grundriss mit flachem Zeltdach. seite: Putz der Turmseiten"""
    n = h.netze[s]
    p, q, a, c = innen(f, m - b / 2, -vor), innen(f, m + b / 2, -vor), innen(f, m - b / 2, 0.02), innen(f, m + b / 2, 0.02)
    F, R, L = (p, q), rahmen(h, (p, q)), b
    zug = [tuple(a), tuple(p), tuple(q), tuple(c)]
    fen = [oeffnung(b / 2, 0.80, y, y + w) for y, w in ((H1, 1.66), (H2, 1.66), (H3, 1.60))]
    wand(n, WE, R, [(0, G0), (L, G0)], [(0, T), (L, T)], fen, st(0.42))
    for u, w in ((a, p), (q, c)):
        r = rahmen(h, (u, w))
        flaeche(n, WE, [r.p(0, G0, 0), r.p(math.dist(u, w), G0, 0), r.p(math.dist(u, w), T, 0), r.p(0, T, 0)], st(0.42), r.a)
    for i, o in enumerate(fen):
        if s < 2:
            leibung(n, ST, R, o, 0.16, st(0.4, 0.0, 0.8))
        scheibe(n, R, o, s, FR, (i, round(b, 2), h.ort[0]), "T", tief=0.16 if s < 2 else -0.004)
    if s < 2:
        for y, w in ((H1, 1.66), (H2, 1.66), (H3, 1.60)):
            x0, x1 = b / 2 - 0.40, b / 2 + 0.40
            h.pilaster(s, *F, [(x0 - 0.17, x0, y, y + w), (x1, x1 + 0.17, y, y + w), (x0 - 0.17, x1 + 0.17, y + w, y + w + 0.17), (x0 - 0.26, x1 + 0.26, y + w + 0.17, y + w + 0.29)], ST, 0.08)
        h.pilaster(s, *F, [(b / 2 - 0.62, b / 2 + 0.62, G0 + 0.34, H1 - 0.16)], WE, 0.05)
        umlauf(n, ST, [h.lokal(x) for x in zug], [(0.0, H1 - 0.14), (0.07, H1 - 0.12), (0.07, H1 - 0.02), (0.0, H1)], st(0.5, 0.0, 0.9), offen=True)
        umlauf(n, ST, [h.lokal(x) for x in zug], [(0.0, H4), (0.05, H4 + 0.02), (0.05, H4 + 0.13), (0.0, H4 + 0.15)], st(0.5, 0.0, 0.9), offen=True)
    # Fußgesims, Gesims zwischen den Obergeschossen, Kranzgesims
    for y, prof in ((G0, [(0.0, -0.02), (0.14, 0.02), (0.20, 0.12), (0.20, 0.20), (0.05, 0.27), (0.0, 0.28)]), (H2 - 0.95, [(0.0, -0.14), (0.08, -0.10), (0.17, 0.02), (0.17, 0.10), (0.04, 0.17), (0.0, 0.18)]),
                    (H3 - 0.62, [(0.0, -0.08), (0.10, 0.0), (0.10, 0.07), (0.0, 0.12)]), (T, [(0.0, -0.42), (0.06, -0.36), (0.10, -0.22), (0.30, -0.10), (0.34, 0.0), (0.34, 0.05), (0.0, 0.14)])):
        umlauf(n, ST, [h.lokal(x) for x in zug], [(x, y + v_) for x, v_ in (prof if s < 2 else [prof[0], prof[-3], prof[-1]])], st(0.5, 0.0, 0.9), offen=True)
    # Fächerkonsole: halbe Muschel, nach unten auf die Wand zulaufend
    W, k, z = rahmen(h, f), (12, 8, 4)[s], (5, 3, 2)[s]
    ringe = []
    for j in range(z + 1):
        r = math.cos(math.pi / 2 * j / z) ** 0.75 if j < z else 0.0
        y = G0 - 1.12 * math.sin(math.pi / 2 * j / z)
        w = [math.pi * i / k for i in range(k + 1)]
        eckig = lambda c_: math.copysign(abs(c_) ** (0.45 + 0.35 * j / z), c_)              # noqa: E731, B023
        ringe.append([W.p(m - (b / 2 + 0.02) * r * eckig(math.cos(a_)), y, -(vor + 0.02) * r * abs(math.sin(a_)) ** (0.45 + 0.35 * j / z)) for a_ in w])
    for A, B in zip(ringe, ringe[1:]):
        for i in range(k):
            aus = (A[i] + A[i + 1]) / 2 - W.p(m, G0 + 0.4, 0.0)
            flaeche(n, ST, [A[i], A[i + 1], B[i + 1], B[i]] if B is not ringe[-1] else [A[i], A[i + 1], B[i]], st(0.5, 0.0, 0.85), aus)
    if s == 0:                                    # Kanneluren als Stäbe
        for i in range(1, k):
            n.rohr(ST, [r_[i] for r_ in ringe[:-1]] + [ringe[-1][i]], 0.028, 4, enden=False)
    # Turm über dem Kranzgesims
    ht = b
    a2, c2 = innen(F, 0.0, ht), innen(F, L, ht)
    o = oeffnung(b / 2, 0.52, T + 0.22, T + 1.36, "rund")
    wand(n, WE, R, [(0, T), (L, T)], [(0, TOP), (L, TOP)], [o], st(0.42))
    if s < 2:
        leibung(n, ST, R, o, 0.16, st(0.4, 0.0, 0.8))
        h.pilaster(s, *F, [(b / 2 - 0.44, b / 2 - 0.27, T + 0.14, T + 1.12), (b / 2 + 0.27, b / 2 + 0.44, T + 0.14, T + 1.12), (0.10, 0.78, TOP - 0.86, TOP - 0.52), (0.88, L - 0.88, TOP - 0.86, TOP - 0.52), (L - 0.78, L - 0.10, TOP - 0.86, TOP - 0.52)], ST, 0.045)
    scheibe(n, R, o, s, FR, (7, round(b, 2), h.ort[0]), "T", tief=0.16 if s < 2 else -0.004)
    for u, w in ((q, c2), (c2, a2), (a2, p)):
        r, l_ = rahmen(h, (u, w)), math.dist(u, w)
        flaeche(n, seite, [r.p(0, T - 0.1, 0), r.p(l_, T - 0.1, 0), r.p(l_, TOP, 0), r.p(0, TOP, 0)], st(0.45), r.a)
        if s == 0 and (u is q or w is p):         # Eckquader an der Vorderkante
            for i in range(5):
                b_ = 0.42 if i % 2 else 0.26
                kiste(n, WE, r, *((0.0, b_) if u is q else (l_ - b_, l_)), T + 0.16 + i * 0.46, T + 0.60 + i * 0.46, -0.012, 0.0)
    ring = [tuple(x) for x in (p, q, c2, a2)]
    umlauf(n, ST, [h.lokal(x) for x in ring], [(x, TOP + v_) for x, v_ in ([(0.0, -0.44), (0.06, -0.40), (0.08, -0.26), (0.22, -0.12), (0.26, 0.0), (0.0, 0.03)] if s < 2 else [(0.0, -0.4), (0.26, 0.0), (0.0, 0.03)])], st(0.5, 0.0, 0.9))
    h.zelt(s, ring, TOP + 0.02, 0.50, dachstoff, 0.40)


def lerchenberg25(h):
    """Am Lerchenberg 25 / Burgkstraße: roter Klinkerbau mit Sandstein, zwei Eckerkern mit Türmen, einachsigen Risaliten, wechselnden Dreiecks-, Segment- und geraden Verdachungen, Erdgeschoss in Quadern,
    steilem Schieferrand und Flachdach. Belegt: Nordfront vollständig, Achsen der Burgkstraßenseite ab der dritten, Balkon dort, Südgiebel mit zwei Achsen, Dach mit Schornsteinen, siehe lerchenberg25.py.
    ANNAHME: fünf Achsen und Haustür der Nordostseite, Verdachungen und Balkontür der Burgkstraßenseite nach der Nordfront, Erdgeschoss der Nordostecke, Hofseite.
    Die verblassten Wirtshausinschriften im Erdgeschoss sind weggelassen"""
    F_, A_, B_, B2, C, GG, W1, W2, SW, SO = (-2320.91, 128.67), (-2323.67, 127.96), (-2337.68, 128.35), (-2337.69, 127.88), (-2341.42, 127.98), (-2343.59, 130.68), (-2342.61, 134.67), (-2342.05, 134.58), (-2339.03, 148.54), (-2330.07, 146.5)
    H0, K1, K2, K3 = (-2315.1, 137.13), (-2331.59, 139.81), (-2327.4, 139.78), (-2324.47, 144.0)
    NOF, NOE, N, RN, NWE, RW, W, S_ = [H0, F_], [F_, A_], [A_, B_], [B2, C], [C, GG], [GG, W1], [W2, SW], [SW, SO]
    LNO, LE, LN, LRN, LC, LRW, LW, LS = (math.dist(*x) for x in (NOF, NOE, N, RN, NWE, RW, W, S_))
    h.haupt["rings"] = [[H0, F_, A_, B_, B2, C, GG, W1, W2, SW, SO, K1, K2, K3][::-1]]
    umriss = [H0, F_, A_, C, GG, SW, SO, K1, K2, K3]
    TI = 0.92
    m = Mansarde(h, umriss, [TI] * 7 + [0.80, TI, 0.0], T - 0.06, KN, 0.02, [])
    h.haupt["roof"] = flach(m.innen, KN)
    eg = dict(y=0.45, stoff="Quaderstein", br=0.62, fh=1.92, b=1.00, form="segment", gewaende=None)
    A = dict(sockel=0.42, sockelstoff="Sockelstein", stein=ST, rahmen=FR, tuer="Tuergruen", teilung="T", b=0.88, oben=T - 0.35, steilbis=False,
             baender=[(G0 - 0.12, 0.30, 0.16), (H1 - 0.15, 0.13, 0.03), (H2 - 0.13, 0.13, 0.03), (H3 - 0.13, 0.13, 0.03), (H4, 0.14, 0.03)],
             reihen=[eg, dict(y=H1 - 0.8, stoff=K, br=0.8, fh=1.70, dach="gerade", gw=0.19), dict(y=H2 - 0.8, stoff=K, br=0.8, fh=1.70, dach="gerade", gw=0.19), dict(y=H3 - 0.8, stoff=K, br=0.8, fh=1.62, gw=0.17)])
    mitte = {1: dict(dach="dreieck"), 2: dict(dach="segment")}
    risalit = {1: dict(dach="segment"), 2: dict(dach="dreieck")}
    leer = {g: dict(art="-") for g in (1, 2, 3)}
    aN = (1.13, 3.20, 5.24, 7.20, 9.20, 11.17, 13.12)
    aW = (2.0, 3.88, 5.75, 7.70, 9.55, 11.35, 13.13)
    aO = [1.19 + 1.97 * i for i in range(5)]
    tuer = {0: dict(art="tuer", b=1.25, ab=0.30, bis=2.95, form="segment", tuerglas=False)}
    h.front(*S_, {**A, "stein": ST, "reihen": [dict(y=0.45, stoff="PutzHell", br=0.75, fh=1.75, gw=0.14)] + [dict(y=y - 0.8, stoff=K, br=0.8, fh=1.65, gw=0.16) for y in (H1, H2, H3)], "achsen": [e(2.65), e(6.25)]})
    h.front(K3, H0, dict(sockel=0.3, sockelstoff="Putz", oben=T - 0.1, steilbis=False, reihen=[dict(y=0.3, stoff="Putz")], achsen=[]))
    h.front(*NOF, {**A, "achsen": [e(x, je={**(mitte if i == 2 else {}), **(tuer if i == 2 else {})}) for i, x in enumerate(aO)]})
    h.front(*NOE, {**A, "achsen": [e(LE / 2, je=leer)]})
    h.front(*N, {**A, "achsen": [e(x, je=mitte if i == 3 else {0: dict(art="-")} if i == 6 else {}) for i, x in enumerate(aN)]})
    h.front(*RN, {**A, "achsen": [e(1.72, je=risalit)]})
    h.front(*NWE, {**A, "achsen": [e(1.72, je={**leer, 0: dict(art="tuer", b=0.98, ab=0.18, bis=2.90, form="segment", tuerglas=False)})]})
    h.front(*RW, {**A, "achsen": [e(1.88, je=risalit)]})
    h.front(*W, {**A, "achsen": [e(x, je={**(mitte if i == 3 else {}), **({1: dict(br=0.05, fh=2.45, dach="gerade")} if i == 4 else {})}) for i, x in enumerate(aW)]})

    def oben(h, s):
        n = h.netze[s]
        m.zeichnen(h, s, "Schiefer", {9: (0.0, 0.0)})
        g = dict(ende=0.06, hoch=0.52, vor_=0.40)
        h.traufgesims(s, [SW, SO, K1, K2, K3], T - 0.15, "KlinkerDunkel", 0.22, ende=0.06, hoch=0.30)
        h.traufgesims(s, [H0, F_], T - 0.15, **g)
        h.traufgesims(s, [A_, B_, B2, C, GG, W1, W2, SW], T - 0.15, **g)
        eckerker(h, s, NOE, LE / 2, 2.66, 0.84, "PutzHell")
        eckerker(h, s, NWE, LC / 2, 2.50, 0.92, "Putz")
        brandwand(h, s, (K3, H0), T - 0.12, T - 0.1, lambda p: min(KN + 0.02, T + (KN - T) / TI * min(math.dist(p, K3), math.dist(p, H0))), "Putz")
        # Sohlbänke auf Konsolen, Brüstungsfelder unter dem ersten Obergeschoss
        for f, xs in ((NOF, aO), (N, aN), (RN, (1.72,)), (RW, (1.88,)), (W, aW)):
            for y in (H2, H3):
                bankkonsolen(h, s, f, xs, y - 0.13, 1.30)
            if s < 2:
                x_ = [x for x in xs if not (f is W and x == aW[4])]
                h.pilaster(s, *f, [(x - 0.63, x + 0.63, G0 + 0.19, H1 - 0.02) for x in x_], ST, 0.05)
                h.pilaster(s, *f, [(x - 0.47, x + 0.47, G0 + 0.30, H1 - 0.20) for x in x_], WE, 0.075)
                h.pilaster(s, *f, [(x - 0.09, x + 0.09, 2.90, 3.34) for x in xs], WE, 0.09)          # Schlusssteine
        if s < 2:                                 # vermauertes Fenster der siebten Achse
            h.pilaster(s, *N, [(aN[6] - 0.50, aN[6] + 0.50, 1.07, 2.90)], "Putz", 0.012)
            h.pilaster(s, *NWE, [(LC / 2 - 0.09, LC / 2 + 0.09, 2.90, 3.12)], WE, 0.06)
        steinbalkon(h, s, W, 6.72, 11.72, G0 + 0.16, (7.05, 8.60, 10.15, 11.40), 0.92)
        for f, xs in ((N, (1.0, 4.7, 8.0, 11.7, 15.0)), (S_, (2.6, 6.6)), (NOF, (3.2, 7.2)), (W, (1.6, 3.0, 5.3, 8.6, 12.0))):
            f2 = {id(N): [A_, C], id(W): [GG, SW]}.get(id(f), f)
            dachfenster(h, s, f2, T - 0.06, (KN - T + 0.06) / TI, [(x + (3.6 if f is W else 0.0), 0.38) for x in xs], b=0.52, hoch=0.32)
        for x, z, b, l, y in ((-2339.6, 134.2, 0.95, 0.62, 18.55), (-2334.2, 133.4, 0.95, 0.55, 18.35), (-2326.5, 133.4, 0.50, 0.50, 18.25), (-2324.6, 134.4, 0.50, 0.50, 18.30), (-2322.5, 137.6, 0.45, 0.45, 18.10),
                              (-2320.8, 139.8, 0.50, 0.50, 18.20), (-2336.6, 138.5, 0.45, 0.45, 18.15), (-2334.7, 144.3, 0.45, 0.45, 18.10)):
            c = h.lokal((x, z))
            n.quader("Klinkerrot", np.array([c[0], (KN + y) / 2, c[1]]), (b, y - KN, l), np.array([1.0, 0.0, 0.0]))
            if s < 2:
                n.quader("Eisengrau", np.array([c[0], y + 0.03, c[1]]), (b + 0.10, 0.06, l + 0.10), np.array([1.0, 0.0, 0.0]))
        if s < 2:
            c = h.lokal((-2328.9, 136.9))
            n.quader("Attika", np.array([c[0], KN + 0.15, c[1]]), (0.95, 0.35, 0.95), np.array([1.0, 0.0, 0.0]))
            kellerfenster(h, s, W, aW, 0.02, 0.34, 0.80)
            kellerfenster(h, s, N, aN[:6], 0.02, 0.34, 0.80)
            for f, x in ((N, (LN - 0.12,)), (W, (0.12,)), (S_, (LS - 0.15,)), (NOF, (0.15,))):
                fallrohre(h, s, f, x, T - 0.05)
    return dict(traufe=T - 0.06, dach="Dachbahn", mansarde=False, rueckwand=K, rueck_eg="PutzHell", rueckreihen=(0.45, H1 - 0.8, H2 - 0.8, H3 - 0.8), zutaten=[oben])


L25 = {"CLkb": (["CLkb"], "408_5656", lerchenberg25)}
