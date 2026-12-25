"""Häuser am Conertplatz und am Anger von Altlöbtau.
Conertplatz 1 bis 3, Straßenfront nach Westen: Maße aus dem Foto Dresden, Conertplatz 2, Straßenbahnhaltestelle (Commons, 17.04.2022): frontal und ohne stürzende Linien, Maßstab über die Hauslängen des Katasters, Höhe über Gehweg und Traufe des DOM1.
Dazu Conertplatz 1, 2 und 3 DD.JPG (Commons, um 2012). Beschriftung der Läden, Markisen und Verkleidungen der Balkongitter weggelassen."""
import math

import numpy as np

from ecken import winkel
from fotos22 import freitreppe, kellerfenster, versetzt
from geschaeft import aufbau, glas
from haus import R0, auf, auge, e, flaeche, gewaende, kiste, oeffnung, prisma, rahmen, scheibe, st
from kessel import innen, schornstein
from nachbarn import dachknoten, fallrohre

UP = np.array([0.0, 1.0, 0.0])


def konsole(n, R, x, y, tief, s, b=0.30, hoch=1.05, stoff="Sandstein"):
    """Gründerzeitlicher Balkonkragstein: Volute von der Seite, y: Unterkante der Platte"""
    k = 7 if s == 0 else 3
    seite = [(0.0, y - hoch)] + [(-tief * (1 - math.cos(math.pi / 2 * i / k)) ** 0.8, y - hoch * (1 - math.sin(math.pi / 2 * i / k) * 0.62)) for i in range(1, k + 1)] + [(-tief, y), (0.0, y)]
    for vz in (-1, 1):
        flaeche(n, stoff, [R.p(x + vz * b / 2, h, t) for t, h in seite], st(0.52, 0.0, 0.85), R.u * vz)
    for (ta, ha), (tb, hb) in zip(seite[:-2], seite[1:-1]):
        flaeche(n, stoff, [R.p(x - b / 2, ha, ta), R.p(x + b / 2, ha, ta), R.p(x + b / 2, hb, tb), R.p(x - b / 2, hb, tb)], st(0.55, 0.0, 0.75), R.a - UP * 0.6)


def steinbalkon(h, s, f, x0, x1, y, xs, t=1.0, g="Gusseisen", khoch=1.05):
    """Sandsteinplatte mit Profil auf Voluten, davor ein Gitter mit geschweiften Stäben (Kreise und Bögen vereinfacht)"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, "Sandstein", R, x0, x1, y - 0.24, y, -t, 0.0)
    ecken = [R.p(x0 + 0.06, y, 0.0), R.p(x0 + 0.06, y, -t + 0.06), R.p(x1 - 0.06, y, -t + 0.06), R.p(x1 - 0.06, y, 0.0)]
    if s == 2:
        flaeche(n, "Gitterfern", [ecken[1], ecken[2], ecken[2] + UP * 0.95, ecken[1] + UP * 0.95], st(0.5, 0.0), R.a)
        return
    kiste(n, "Sandstein", R, x0 - 0.06, x1 + 0.06, y - 0.12, y - 0.02, -t - 0.06, 0.0)
    for x in xs:
        konsole(n, R, x, y - 0.24, t - 0.15, s, hoch=khoch)
    for p, q in zip(ecken, ecken[1:]):
        for dy, r in ((0.08, 0.016), (0.80, 0.012), (0.95, 0.024)):
            n.rohr(g, [p + UP * dy, q + UP * dy], r, 4, enden=False)
        L = float(np.linalg.norm(q - p))
        k = max(1, round(L / (0.24 if s == 0 else 0.45)))
        u = (q - p) / L
        for i in range(k + 1):
            a = p + (q - p) * i / k
            n.rohr(g, [a + UP * 0.08, a + UP * 0.95], 0.011 if s == 0 else 0.017, 3, enden=False)
            if s == 0 and i < k:                  # S-Bogen zwischen zwei Stäben
                w = L / k
                n.rohr(g, [a + u * w * (0.5 + 0.36 * math.sin(2 * math.pi * j / 6)) + UP * (0.12 + 0.64 * j / 6) for j in range(7)], 0.009, 3, enden=False)


def giebelchen(h, s, f, m, y, halb, hoch):
    """Dreiecksverdachung auf Konsolen: Gesims, Schrägen und Relief im Feld (vereinfacht)"""
    n, R = h.netze[s], rahmen(h, f)
    d = [(m - halb, y + 0.10), (m + halb, y + 0.10), (m, y + 0.10 + hoch)]
    flaeche(n, "Sandstein", [R.p(a, b, -0.09) for a, b in d], st(0.40, 0.0, 0.9), R.a)
    if s == 2:
        return
    kiste(n, "Sandstein", R, m - halb, m + halb, y, y + 0.10, -0.26, 0.0)
    for vz, a in ((-1, d[0]), (1, d[1])):
        o, i_ = R.p(m, d[2][1], -0.26), R.p(m, d[2][1] - 0.15, -0.26)
        flaeche(n, "Sandstein", [R.p(a[0], a[1], -0.26), o, i_, R.p(a[0] - vz * 0.24, a[1], -0.26)], st(0.50, 0.0), R.a)
        flaeche(n, "Sandstein", [R.p(a[0], a[1], -0.26), o, R.p(m, d[2][1], 0.0), R.p(a[0], a[1], 0.0)], st(0.55, 0.0), UP + R.u * vz)
        flaeche(n, "Sandstein", [R.p(a[0] - vz * 0.24, a[1], -0.26), i_, R.p(m, d[2][1] - 0.15, -0.09), R.p(a[0] - vz * 0.24, a[1], -0.09)], st(0.38, 0.0, 0.8), -UP)
    h.pilaster(s, *f, [(m + vz * (halb - 0.22) - 0.08, m + vz * (halb - 0.22) + 0.08, y - 0.26, y) for vz in (-1, 1)], vor_=0.15)


def bankkonsolen(h, s, f, xs, y, b=1.16):
    """Sohlbank auf zwei kleinen Konsolen"""
    if s < 2:
        h.pilaster(s, *f, [(x - b / 2, x + b / 2, y, y + 0.11) for x in xs], vor_=0.14)
        h.pilaster(s, *f, [(x + vz * (b / 2 - 0.17) - 0.08, x + vz * (b / 2 - 0.17) + 0.08, y - 0.24, y) for x in xs for vz in (-1, 1)], vor_=0.09)


def gelbe_front(h, W, T, y0, xs, mitte, rahmen_, tuer, tuerbreit, dach="Schiefer"):
    """Conertplatz 1 und 3 sind bis auf Rahmenfarbe und Tür gleich: sieben Achsen, zwei Balkone über drei Achsen, Attikafries mit Konsolen. y0: Unterschied des Hausfußes"""
    K, L = "KlinkerHonig", math.dist(*W)
    A = dict(sockel=1.12 + y0, stein="Sandstein", rahmen=rahmen_, tuer=tuer, b=0.86, oben=T, teilung="T", sockelstoff="Quaderstein",
             baender=[(4.62 + y0, 0.34, 0.16), (5.68 + y0, 0.12, 0.03), (8.28 + y0, 0.36, 0.16), (11.50 + y0, 0.13, 0.03), (12.84 + y0, 0.13, 0.05), (15.24 + y0, 0.10, 0.07), (15.34 + y0, T - 15.34 - y0, 0.03)], reihen=[
                 dict(y=1.12 + y0, stoff="Quaderstein", br=0.94, fh=1.88, gewaende=None), dict(y=4.96 + y0, stoff=K, br=0.84, fh=1.86, gw=0.17), dict(y=8.64 + y0, stoff=K, br=0.80, fh=1.84, gw=0.17), dict(y=12.10 + y0, stoff=K, br=0.88, fh=1.80, gw=0.17)])
    tief = {1: dict(br=0.04, fh=2.66), 2: dict(br=0.04, fh=2.60)}
    eingang = {**tief, 0: dict(art="tuer", b=tuerbreit, ab=0.12 + y0, bis=3.98 + y0)}
    h.front(*W, {**A, "achsen": [e(x, je=eingang if i == mitte else tief if abs(i - mitte) == 1 else {}) for i, x in enumerate(xs)]})
    aussen, innen_ = [x for i, x in enumerate(xs) if abs(i - mitte) > 1], [x for i, x in enumerate(xs) if abs(i - mitte) < 2]

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, W)
        h.traufgesims(s, W, T, vor_=0.38, ende=0.10)
        b0, b1 = innen_[0] - 1.10, innen_[-1] + 1.10
        ks = [b0 + 0.22 + (b1 - b0 - 0.44) * i / 3 for i in range(4)]
        for y in (4.98 + y0, 8.66 + y0):
            steinbalkon(h, s, W, b0, b1, y, ks)
        for x in innen_:
            giebelchen(h, s, W, x, 11.88 + y0, 0.78, 0.50)
        if s < 2:
            for x in aussen:                      # helle Putzfelder zwischen zweitem und drittem Obergeschoss, Steinfelder unter den Fenstern
                kiste(n, "PutzHell", R, x - 0.63, x + 0.63, 11.63 + y0, 12.84 + y0, -0.03, 0.0)
                kiste(n, "Sandstein", R, x - 0.63, x + 0.63, 8.64 + y0, 9.38 + y0, -0.03, 0.0)
            for x in innen_:
                kiste(n, "PutzHell", R, x - 0.63, x + 0.63, 12.30 + y0, 12.84 + y0, -0.02, 0.0)
            bankkonsolen(h, s, W, aussen, 5.68 + y0)
            h.pilaster(s, *W, [(x - 0.60, x + 0.60, 9.36 + y0, 9.46 + y0) for x in aussen], vor_=0.10)
            m = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
            h.pilaster(s, *W, [(x - 0.13, x + 0.13, 15.40 + y0, T - 0.12) for x in m], vor_=0.16)
            h.pilaster(s, *W, [(x - 0.09, x + 0.09, 14.94 + y0, 15.40 + y0) for x in m], vor_=0.11)
            # Werksteingliederung des Erdgeschosses: Lisenen neben den Fenstern, Sohlbank, Sturzband
            h.pilaster(s, *W, [(x + vz * 0.60 - 0.09, x + vz * 0.60 + 0.09, 1.12 + y0, 4.12 + y0) for i, x in enumerate(xs) if i != mitte for vz in (-1, 1)], vor_=0.05)
            h.pilaster(s, *W, [(x - 0.69, x + 0.69, 4.12 + y0, 4.26 + y0) for i, x in enumerate(xs) if i != mitte] + [(x - 0.52, x + 0.52, 1.95 + y0, 2.06 + y0) for i, x in enumerate(xs) if i != mitte], vor_=0.09)
            kellerfenster(h, s, W, [x for i, x in enumerate(xs) if i != mitte], 0.16 + y0, 0.72, 0.52)
        fallrohre(h, s, W, (L - 0.05,), T)
    return oben


def conertplatz1(h):
    """Conertplatz 1, weiße Fenster, Erdgeschosstür aus Glas und hellem Metall"""
    T = 16.2
    dachknoten(h, 16.48, 16.56, T)
    W = h.wand_nach(-1, 0.25)
    oben = gelbe_front(h, W, T, 0.0, (1.40, 3.39, 5.34, 7.25, 9.15, 11.10, 13.05), 3, "Fensterweiss", "Fensterweiss", 1.35)

    def dach(h, s):
        oben(h, s)
        for x in (0.75, 3.15):
            schornstein(h, s, W, x, 7.2, 19.6, 21.0, 0.75, 0.50)
        dachfenster(h, s, W, T, 0.585, ((5.45, 1.0), (10.2, 1.0)), 0.40, 0.55)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckreihen=(1.2, 5.0, 8.65, 12.1), zutaten=[dach])


def dachfenster(h, s, f, T, steig, lage, b=0.62, hoch=0.95):
    """Liegende Dachfenster: lage [(x, Tiefe der Unterkante)], steig: Anstieg des Dachs je Meter Tiefe"""
    if s == 2:
        return
    n, R = h.netze[s], rahmen(h, f)
    for x, t in lage:
        for d, o, stoff in ((0.0, 0.08, "Blechgrau"), (0.07, 0.10, "GlasHaus")):
            flaeche(n, stoff, [R.p(a, T + steig * w + o, w) for a, w in ((x - b / 2 + d, t + d), (x + b / 2 - d, t + d), (x + b / 2 - d, t + hoch - d), (x - b / 2 + d, t + hoch - d))], st(0.45, 0.0), UP)


def conertplatz3(h):
    """Conertplatz 3, dunkelgrüne Fenster und zweiflügelige grüne Haustür; die drei südlichen Achsen nach dem Foto von 2012"""
    T = 16.2
    dachknoten(h, 16.2, 16.35, T)
    W = [(-2596.90, 459.26), (-2593.60, 473.41)]
    oben = gelbe_front(h, W, T, -0.05, (1.28, 3.24, 5.23, 7.26, 9.29, 11.28, 13.24), 3, "Fenstergruen", "Tuergruen", 1.36)

    def dach(h, s):
        oben(h, s)
        schornstein(h, s, W, 12.1, 6.9, 19.6, 21.0, 1.25, 0.55, stoff="Eisengrau")
        dachfenster(h, s, W, T, 0.60, ((0.4, 1.0), (2.6, 1.0), (4.9, 1.0), (8.9, 1.0)))
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckreihen=(1.2, 5.0, 8.65, 12.1), zutaten=[dach])


def conertplatz2(h):
    """Conertplatz 2, roter Klinker mit zwei Risaliten, großen Korbbogenfenstern, Reliefplatten, Zickzackfries und eigenem Walmdach über der Mitte (First dort 21,6 m, sonst 20,2 m nach DOM1).
    Linker Laden wie 2022: zwei Fenster über verputzter Brüstung (2012 noch Ladentür). ANNAHME: Hofseite"""
    T, K, G, L = 16.4, "KlinkerDunkel", "Fenstergruen", 16.98
    W = [(-2600.75, 442.72), (-2596.90, 459.26)]
    a, b = 4.30, 13.02
    RL, M, RR = versetzt(W, 0.0, a, 0.13), versetzt(W, a, b), versetzt(W, b, L, 0.13)
    LR = L - b
    A = dict(sockel=1.12, sockelstoff="Quaderstein", stein="Sandstein", rahmen=G, tuer="Tuergruen", b=0.88, oben=T, teilung="T", steilbis=False,
             baender=[(4.55, 0.40, 0.18), (8.28, 0.44, 0.18), (12.86, 0.14, 0.05), (15.30, 0.12, 0.06)], reihen=[
                 dict(y=1.12, stoff="Quaderstein", br=0.88, fh=1.93, gewaende=None), dict(y=4.95, stoff=K, br=0.90, fh=1.93, gw=0.17), dict(y=8.72, stoff=K, br=0.82, fh=1.86, gw=0.17), dict(y=12.10, stoff=K, br=0.92, fh=1.84, gw=0.17, form="rund", fenster=dict(b=0.82))])
    xm = [x - a for x in (4.86, 6.64, 8.43, 10.23, 12.00)]
    gross = {0: dict(art="-"), 1: dict(b=2.24, br=0.05, fh=2.78, gewaende=None, teilung="laden"), 2: dict(b=2.24, br=0.05, fh=2.63, gewaende=None, teilung="laden"), 3: dict(b=2.30, br=0.96, fh=1.84, form="korb", gewaende=None, teilung="laden")}
    nur0 = {1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")}
    stein = [(0.0, a, {1: "Werkstein"})], [(0.0, LR, {1: "Werkstein"})]
    m1, m2 = 2.0, LR - 2.0
    h.front(*RL, {**A, "felder": stein[0], "achsen": [e(m1, je=gross)] + [e(x, b=1.06, je={**nur0, 0: dict(br=0.78, fh=2.05, rahmen="Fensterdunkel")}) for x in (1.20, 2.72)]})
    h.front(*M, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.38, ab=0.12, bis=4.00)} if i == 2 else {}) for i, x in enumerate(xm)]})
    h.front(*RR, {**A, "felder": stein[1], "achsen": [e(m2, je=gross)] + [e(m2 + vz * 0.86, b=0.86, je=nur0) for vz in (-1, 1)]})
    # Dach: Satteldach 20,25 m und darüber der höhere Walm der Mitte
    TH, F1, F2, D, B = 16.55, 20.25, 21.60, 7.0, 13.22
    p = lambda x, t, y: (*innen(W, x, t), y)                          # noqa: E731
    v1, v2, r1, r2 = 1.4, 15.2, 6.4, 10.4
    dach = [[p(0, 0, T), p(v1, 0, T), p(3.2, D, F1), p(0, D, F1)], [p(v2, 0, T), p(L, 0, T), p(L, D, F1), p(14.0, D, F1)], [p(0, D, F1), p(3.2, D, F1), p(v1, B, TH), p(0, B, TH)], [p(14.0, D, F1), p(L, D, F1), p(L, B, TH), p(v2, B, TH)],
            [p(v1, 0, T), p(v2, 0, T), p(r2, D, F2), p(r1, D, F2)], [p(v2, B, TH), p(v1, B, TH), p(r1, D, F2), p(r2, D, F2)], [p(v1, 0, T), p(r1, D, F2), p(3.2, D, F1)], [p(3.2, D, F1), p(r1, D, F2), p(v1, B, TH)],
            [p(v2, 0, T), p(14.0, D, F1), p(r2, D, F2)], [p(14.0, D, F1), p(v2, B, TH), p(r2, D, F2)],
            [(-2585.02, 452.23, 16.55), (-2586.44, 445.83, 16.55), (-2584.76, 445.44, 15.22), (-2583.27, 451.82, 15.22)]]
    h.haupt["roof"] = [w for V in dach for i in range(1, len(V) - 1) for x, z, y in (V[0], V[i], V[i + 1]) for w in (x, y, z)]
    u = np.subtract(W[1], W[0]) / L
    TR = 15.22                                    # Höhe des Treppenhausvorsprungs, darüber laufen Brandwände und Hofwand bis zur Traufe weiter
    A_, E_ = (-2587.87, 439.72), (-2584.08, 456.27)
    I1, I2 = (-2586.44, 445.83), (-2585.02, 452.23)
    waende = [((vz * u[0], vz * u[1]), P) for vz, x in ((-1, 0.0), (1, L)) for P in ((p(x, 0, T), p(x, D, F1), p(x, B, TH)), (p(x, 0, TR), p(x, 0, T), p(x, B, TH)), (p(x, 0, TR), p(x, B, TH), p(x, B, TR)))]
    waende += [((u[1], -u[0]), P) for q1, q2 in ((A_, I1), (I2, E_)) for P in (((*q1, TR), (*q2, TR), (*q2, TH)), ((*q1, TR), (*q2, TH), (*q1, TH)))]
    for q, r, vz in ((I1, (-2584.76, 445.44), -1), (I2, (-2583.27, 451.82), 1)):
        waende.append(((vz * u[0], vz * u[1]), ((*q, TR), (*q, TH), (*r, TR))))
    h.haupt["gables"] = [w for nn, P in waende for w in (*nn, *(c for q in P for c in (q[0], q[2], q[1])))]
    h.haupt["eave"] = 15.22

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [W[0], W[1]], T, vor_=0.44, ende=0.10)
        for f, m, l in ((RL, m1, a), (RR, m2, LR)):
            for y in (4.98, 8.74):
                steinbalkon(h, s, f, m - 1.92, m + (1.92 if f is RL else 1.86), y, (m - 1.62, m + 1.58), g="Gittergrau")
            R = rahmen(h, f)
            if s == 2:
                continue
            h.pilaster(s, *f, [(m - 1.22, m + 1.22, 11.92, 12.86)], vor_=0.05)
            h.pilaster(s, *f, [(m + x - 0.07, m + x + 0.07, 11.92, 12.86) for x in (-1.19, -0.56, 0.56, 1.19)], vor_=0.10)
            for x, r in ((0.0, 0.30), (-0.87, 0.19), (0.87, 0.19)):                                   # Reliefs vereinfacht: Kranz und Ranken
                w = [2 * math.pi * i / 10 for i in range(11)]
                n.rohr("Sandstein", [R.p(m + x + r * math.cos(c), 12.38 + r * math.sin(c), -0.08) for c in w], 0.05, 4, enden=False)
            h.pilaster(s, *f, [(0.0, m - 1.22, y, y + 0.16) for y in (11.55, 14.02)] + [(m + 1.22, l, y, y + 0.16) for y in (11.55, 14.02)], vor_=0.03)
            h.pilaster(s, *f, [(m - 0.13, m + 0.13, 14.92, 16.02)], vor_=0.12)                       # Schlussstein
            h.pilaster(s, *f, [(m + vz * 1.62 - 0.14, m + vz * 1.62 + 0.14, 15.10, 15.95) for vz in (-1, 1)], vor_=0.12)
            h.pilaster(s, *f, [(m + vz * 1.42 - 0.16, m + vz * 1.42 + 0.16, 4.95, 7.95) for vz in (-1, 1)] + [(m - 1.40, m + 1.40, 7.78, 7.95)], vor_=0.06)
            for vz in (-1, 1):
                h.pilaster(s, *f, [(m + vz * 1.62 - 0.12, m + vz * 1.62 + 0.12, 1.12, 4.10)], vor_=0.06)
        if s < 2:
            R = rahmen(h, RL)
            for x in (1.20, 2.72):                # verputzte Brüstung der früheren Ladenöffnung
                kiste(n, "PutzHell", R, x - 0.62, x + 0.62, 0.45, 1.86, -0.06, 0.0)
        for f, x0, x1 in ((RL, 0.0, a), (M, 0.0, b - a), (RR, 0.0, LR)):                             # gelber Ziegelfries mit rotem Zickzack
            R = rahmen(h, f)
            if s < 2:
                kiste(n, "KlinkerHonig", R, x0, x1, 15.42, 16.0, -0.012, 0.0)
                L_ = x1 - x0
                k = max(2, int(L_ / 0.62)) * 2
                for i in range(k):
                    c, d_ = x0 + L_ * i / k, x0 + L_ * (i + 1) / k
                    u_, o_ = (15.56, 15.86) if i % 2 == 0 else (15.86, 15.56)
                    flaeche(n, K, [R.p(c, u_ - 0.08, -0.020), R.p(d_, o_ - 0.08, -0.020), R.p(d_, o_ + 0.08, -0.020), R.p(c, u_ + 0.08, -0.020)], st(0.4), R.a)
        for i, x in enumerate(xm):
            if i % 2 == 0:
                giebelchen(h, s, M, x, 11.90, 0.80, 0.72)
            elif s < 2:
                h.pilaster(s, *M, [(x - 0.74, x + 0.74, 11.90, 12.02)], vor_=0.20)
        if s < 2:
            h.pilaster(s, *M, [(x + vz * 0.62 - 0.07, x + vz * 0.62 + 0.07, 11.64, 11.90) for x in xm for vz in (-1, 1)], vor_=0.12)
            h.pilaster(s, *M, [(x - 0.10, x + 0.10, 14.98, 15.30) for x in xm], vor_=0.10)
        bankkonsolen(h, s, M, xm, 5.74)
        bankkonsolen(h, s, M, xm, 9.43)
        if s < 2:
            ohne = [x for i, x in enumerate(xm) if i != 2]
            h.pilaster(s, *M, [(x + vz * 0.60 - 0.09, x + vz * 0.60 + 0.09, 1.12, 4.12) for x in ohne for vz in (-1, 1)], vor_=0.05)
            h.pilaster(s, *M, [(x - 0.69, x + 0.69, 4.12, 4.24) for x in ohne] + [(x - 0.52, x + 0.52, 1.88, 2.00) for x in ohne], vor_=0.09)
            h.pilaster(s, *M, [(xm[2] + vz * 0.82 - 0.10, xm[2] + vz * 0.82 + 0.10, 0.0, 4.10) for vz in (-1, 1)] + [(xm[2] - 0.95, xm[2] + 0.95, 4.10, 4.28)], vor_=0.07)
            kellerfenster(h, s, M, [xm[i] for i in (0, 1, 4)], 0.10, 0.68, 0.50)
        for f, x, vz in ((RL, 0.0, -1), (RR, LR, 1)):      # Stirnseiten der Risalite an den Brandwänden
            R = rahmen(h, f)
            for y0, y1, stoff in ((-0.6, 4.95, "Quaderstein"), (4.95, 8.72, "Werkstein"), (8.72, T, K)):
                flaeche(n, stoff, [R.p(x, y0, 0.0), R.p(x, y0, 0.16), R.p(x, y1, 0.16), R.p(x, y1, 0.0)], st(0.40), R.u * vz)
        for x, b_ in ((2.95, 0.55), (6.93, 1.00), (9.87, 1.00), (13.05, 0.65)):
            schornstein(h, s, W, x, 6.6, 19.5, 22.5, b_, 0.55)
        st1 = (F2 - T) / D
        dachfenster(h, s, W, T, st1, ((3.65, 0.9), (6.25, 0.9), (9.35, 0.9), (11.7, 0.9), (5.2, 3.3), (7.4, 3.3), (9.5, 3.3)), 0.60, 0.70)
        fallrohre(h, s, RR, (LR - 0.04,), T)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckwand="Putz", rueckreihen=(1.2, 5.0, 8.7, 12.1), zutaten=[oben])


def grumbacher37(h):
    """Grumbacher Straße 37, Ecke Conertplatz, roter Klinker mit gelbem Zickzackfries. Westfront vermessen nach dem Foto vom Conertplatz (Commons, 17.04.2022), Ecke und Nordfront nach Grumbacher Straße 37 DD.JPG (Commons, um 2012).
    Laden im Risalit und an der Ecke ohne Schrift und Markise. ANNAHME: Lage der fünf Einzelachsen im Norden auf 0,3 m genau, Hofseite"""
    T, K, F = 16.35, "KlinkerHell", "Fensterdunkel"
    N, C, W = [(-2590.71, 406.78), (-2606.49, 410.45)], [(-2606.49, 410.45), (-2607.79, 412.55)], [(-2607.79, 412.55), (-2604.04, 428.60)]
    LN, LC, LW = (math.dist(*f) for f in (N, C, W))
    # Dach nach DOM1: zwei Flügel mit gleichem First, Walm nach Osten, im Süden an Conertplatz 1 anschließend
    FI, D = 20.35, 6.8
    ecke = np.array(auf(W, float(np.dot(np.subtract(N[1], W[0]), np.subtract(W[1], W[0]))) / LW))                               # Schnittpunkt der beiden rechtwinkligen Fronten
    x0 = float(np.dot(ecke - W[0], np.subtract(W[1], W[0]))) / LW
    g = lambda q, y=T: (*q, y)                                        # noqa: E731
    M, R1, E1 = g(innen(W, x0 + 6.6, D), FI), g(innen(W, LW, D), FI), g(innen(N, 5.6, 6.6), FI)
    hof = [(-2591.18, 425.60), (-2592.11, 421.62), (-2591.36, 419.63), (-2588.00, 418.82), (-2588.45, 416.96), (-2587.93, 416.83), (-2589.07, 412.11), (-2589.39, 412.19), N[0]]
    dach = [[g(N[0]), g(N[1]), M, E1], [g(C[0]), g(C[1]), M], [g(W[0]), g(W[1]), R1, M], [R1, g(hof[0]), g(hof[1]), M], [M, g(hof[1]), g(hof[2])], [M, g(hof[2]), g(hof[3]), E1]] + [[E1, g(q), g(r)] for q, r in zip(hof[3:], hof[4:])]
    h.haupt["roof"] = [w for V in dach for i in range(1, len(V) - 1) for x, z, y in (V[0], V[i], V[i + 1]) for w in (x, y, z)]
    u = np.subtract(W[1], W[0]) / LW
    h.haupt["gables"] = [*map(float, u), *(c for q in (g(W[1]), R1, g(hof[0])) for c in (q[0], q[2], q[1]))]
    h.haupt["eave"] = T
    A = dict(sockel=1.25, sockelstoff="Quaderstein", stein="Sandstein", rahmen=F, tuer=F, b=0.86, oben=T, teilung="T", baender=[(4.70, 0.38, 0.17), (8.12, 0.66, 0.05), (8.62, 0.20, 0.17), (15.14, 0.11, 0.06)], reihen=[
        dict(y=1.25, stoff="Quaderstein", br=1.00, fh=1.90, gewaende=None), dict(y=5.08, stoff=K, br=0.89, fh=1.87, gw=0.17), dict(y=8.82, stoff=K, br=0.80, fh=1.80, gw=0.17), dict(y=12.20, stoff=K, br=0.94, fh=1.82, gw=0.17)])
    mw, mn, mr = 2.26, LN - 2.26, 14.30
    paar = lambda m, a, b, je=None: [e(m + vz * a, b=b, je={0: dict(art="-"), **(je or {})}) for vz in (-1, 1)]                     # noqa: E731
    schau = lambda m: e(m, b=2.20, je={0: dict(br=0.52, fh=2.35, teilung="laden"), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})             # noqa: E731
    xn, xw = (1.35, 3.72, 6.09, 8.46, 10.80), (5.50, 7.48, 9.44, 11.44)
    h.front(*N, {**A, "achsen": [e(x) for x in xn] + paar(mn, 0.55, 0.78) + [schau(mn)]})
    auf_ = dict(br=0.04, fh=2.72), dict(br=0.04, fh=2.56)
    h.front(*C, {**A, "achsen": [e(LC / 2, b=1.00, je={0: dict(art="tuer", b=1.10, ab=0.55, bis=4.15, form="rund"), 1: auf_[0], 2: auf_[1]})]})
    gross = {0: dict(art="laden", b=2.25, ab=0.20, bis=4.12), 1: dict(auf_[0], b=2.21, teilung="laden"), 2: dict(auf_[1], b=2.21, teilung="laden"), 3: dict(art="-")}
    h.front(*W, {**A, "achsen": paar(mw, 0.55, 0.78) + [schau(mw)] + [e(x) for x in xw] + [e(mr, je=gross)] + paar(mr, 0.58, 0.84, {1: dict(art="-"), 2: dict(art="-")})})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [N[0], N[1], W[0], W[1]], T + 0.10, vor_=0.38, ende=0.02)
        steinbalkon(h, s, C, 0.02, LC - 0.02, 5.10, (0.32, LC - 0.32), t=0.95)
        steinbalkon(h, s, C, 0.02, LC - 0.02, 8.84, (0.32, LC - 0.32), t=0.95)
        for y in (5.10, 8.84):
            steinbalkon(h, s, W, mr - 2.0, mr + 2.0, y, (mr - 1.72, mr + 1.72))
        if s == 2:
            for f, m, b in ((N, mn, 1.12), (W, mw, 1.12), (C, LC / 2, 0.66)):
                h.pilaster(s, *f, [(m - b, m + b, 12.02, 13.0)], vor_=0.05)
            return
        # Zickzackfries je Abschnitt, an den Enden Rauten
        for f, x0, x1 in ((N, 0.0, 11.65), (N, 11.75, LN), (C, 0.0, LC), (W, 0.0, 4.48), (W, 4.56, 12.25), (W, 12.35, LW)):
            h.zickzack(s, *f, 15.40, hoch=0.26, teil=0.70, x0=x0 + 0.62, x1=x1 - 0.62)
            R = rahmen(h, f)
            for x in (x0 + 0.36, x1 - 0.36):
                for a_, c, st_ in ((0.20, -0.010, "Klinkergelb"), (0.09, -0.016, K)):
                    flaeche(n, st_, [R.p(x - a_, 15.53, c), R.p(x, 15.53 - a_, c), R.p(x + a_, 15.53, c), R.p(x, 15.53 + a_, c)], st(0.4), R.a)
        # Steinbänder nur an Eckfeldern und Risalit
        def baender(f, x0, x1, m, halb, hoehen):
            h.pilaster(s, *f, [(a_, b_, y, y + 0.14) for y in hoehen for a_, b_ in ((x0, m - halb), (m + halb, x1)) if b_ - a_ > 0.05], vor_=0.03)
        for f, x0, x1, m, halb in ((N, 11.75, LN, mn, 1.10), (C, 0.0, LC, LC / 2, 0.67), (W, 0.0, 4.48, mw, 1.10), (W, 12.35, LW, mr, 1.24)):
            baender(f, x0, x1, m, halb, (5.84, 9.50, 11.50, 13.02))
        # Reliefplatten der Eckfelder (Ranken vereinfacht), glattes Putzfeld im Risalit
        for f, m, b in ((N, mn, 1.10), (W, mw, 1.10), (C, LC / 2, 0.64)):
            R = rahmen(h, f)
            h.pilaster(s, *f, [(m - b, m + b, 12.10, 13.0)], vor_=0.04)
            h.pilaster(s, *f, [(m - b - 0.16, m + b + 0.16, 11.90, 12.04)], vor_=0.22)
            for x, r in ((0.0, 0.24),) + (((-0.66, 0.17), (0.66, 0.17)) if b > 1 else ((-0.42, 0.12), (0.42, 0.12))):
                n.rohr("Sandstein", [R.p(m + x + r * math.cos(2 * math.pi * i / 9), 12.55 + r * math.sin(2 * math.pi * i / 9), -0.06) for i in range(10)], 0.045, 4, enden=False)
            if b > 1:
                h.pilaster(s, *f, [(m - b, m + b, 8.90, 9.46)], vor_=0.04)
                h.pilaster(s, *f, [(m - b - 0.12, m + b + 0.12, 9.46, 9.58), (m - b - 0.12, m + b + 0.12, 5.80, 5.92)], vor_=0.14)
                h.pilaster(s, *f, [(m + x - 0.08, m + x + 0.08, 5.56, 5.80) for x in (-0.95, 0.0, 0.95)], vor_=0.09)
        R = rahmen(h, W)
        kiste(n, "PutzHell", R, mr - 1.22, mr + 1.22, 11.72, 12.98, -0.03, 0.0)
        # Einzelachsen: Sohlbänke auf Konsolen, gerade Verdachung im zweiten Obergeschoss
        for f, xs in ((N, xn), (W, xw)):
            bankkonsolen(h, s, f, xs, 5.80)
            bankkonsolen(h, s, f, xs, 9.44)
            h.pilaster(s, *f, [(x - 0.80, x + 0.80, 11.92, 12.04) for x in xs], vor_=0.20)
            h.pilaster(s, *f, [(x - 0.62, x + 0.62, 11.60, 11.92) for x in xs], vor_=0.07)
            h.pilaster(s, *f, [(x + vz * 0.58 - 0.08, x + vz * 0.58 + 0.08, 1.25, 4.30) for x in xs for vz in (-1, 1)] + [(x - 0.66, x + 0.66, 4.30, 4.42) for x in xs] + [(x - 0.50, x + 0.50, 2.14, 2.25) for x in xs], vor_=0.05)
            kellerfenster(h, s, f, xs, 0.30, 0.66, 0.55)
        kellerfenster(h, s, N, (mn,), 0.30, 0.80, 0.42)
        kellerfenster(h, s, W, (mw,), 0.30, 0.80, 0.42)
        for f, m in ((N, mn), (W, mw), (W, mr)):
            b = 1.30
            h.pilaster(s, *f, [(m + vz * b - 0.10, m + vz * b + 0.10, 1.25, 4.30) for vz in (-1, 1)] + [(m - b - 0.1, m + b + 0.1, 4.30, 4.44)], vor_=0.06)
        h.pilaster(s, *C, [(LC / 2 - 0.10, LC / 2 + 0.10, 4.22, 4.62)], vor_=0.14)
        freitreppe(h, s, C, LC / 2, 1.30, 0.55, stufen=3, wangen=False)
        fallrohre(h, s, W, (4.52,), T)
        fallrohre(h, s, N, (11.70,), T)
        dachfenster(h, s, W, T, (FI - T) / D, ((2.95, 1.6), (6.5, 1.6), (9.9, 1.6), (11.2, 1.6), (14.3, 1.6)), 1.10, 1.30)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckreihen=(1.3, 5.1, 8.8, 12.2), zutaten=[oben])


def tonnengaube(h, s, f, x, b, t, y0, y1, tief, rahmen_="Fensterblau", stoff="Schiefer", rund=False):
    """Gaube mit gewölbtem Blechdach und Bogenfenster: t Tiefe der Stirn, y0 und y1 Höhe von Brüstung und Scheitel"""
    n, R = h.netze[s], rahmen(h, f)
    k, pfeil = (10, 6, 3)[s], b * (0.50 if rund else 0.24)
    bogen_ = lambda b_, o: [(x + b_ / 2 * math.cos(a), o - pfeil + pfeil * math.sin(a)) for a in np.linspace(0, math.pi, k + 1)]                                  # noqa: E731
    prisma(n, stoff, R, [(x - b / 2, y0), (x + b / 2, y0), *bogen_(b, y1)], t, t + tief, boden=False)
    d = bogen_(b + 0.24, y1 + 0.07)
    for (xa, ya), (xb, yb) in zip(d, d[1:]):
        flaeche(n, "Blechgrau", [R.p(xa, ya, t - 0.16), R.p(xb, yb, t - 0.16), R.p(xb, yb, t + tief), R.p(xa, ya, t + tief)], st(0.45, 0.0), UP + R.u * ((xa + xb) / 2 - x))
        flaeche(n, "Blechgrau", [R.p(xa, ya, t - 0.16), R.p(xb, yb, t - 0.16), R.p(xb, yb - 0.12, t - 0.16), R.p(xa, ya - 0.12, t - 0.16)], st(0.45, 0.0), R.a)
    o = oeffnung(x, b * 0.62, y0 + 0.22, y1 - 0.24, "rund" if rund else "korb")
    if s < 2:
        gewaende(n, R0(R, t), [o], rahmen_, s, 0.08, True)
    scheibe(n, R0(R, t), o, s, rahmen_, (x, y0), "kreuz", 0, -0.012 if s < 2 else -0.002)


def conertplatz9(h):
    """Conertplatz 9, Endhaus der Südreihe mit Ecktürmchen, zwei Ziergiebeln und Tonnengauben. Nordfront nach Conertplatz 9 DD.JPG (Commons, um 2012, Kamera zurückgerechnet), Westseite und heutige Farbe (heller, blasser Putz statt des früheren Orange) nach Conertplatz 9e (Commons, 17.04.2022).
    Maske und Girlanden über den Fenstern vereinfacht. ANNAHME: Westseite unter dem zweiten Obergeschoss (von Bäumen verdeckt), Hofseite"""
    T, K, F = 15.75, "PutzApricot", "Fensterblau"
    N, W = [(-2691.71, 536.19), (-2704.03, 539.17)], [(-2704.03, 539.17), (-2700.33, 554.71)]
    LN, LW = math.dist(*N), math.dist(*W)
    A = dict(sockel=0.75, sockelstoff="Quaderstein", stein="Werkstein", rahmen=F, tuer=F, b=1.22, oben=T, teilung="kreuz", steilbis=False, baender=[(4.80, 0.24, 0.16), (9.14, 0.16, 0.05)], reihen=[
        dict(y=0.75, stoff="Quaderstein", br=1.60, fh=1.66, gewaende=None, form="segment"), dict(y=4.95, stoff=K, br=0.90, fh=1.68, gw=0.19), dict(y=8.40, stoff=K, br=0.95, fh=1.69, gw=0.19), dict(y=12.0, stoff=K, br=0.90, fh=1.54, gw=0.19)])
    m = 10.10
    tief = {1: dict(br=0.22, fh=2.36), 2: dict(br=0.28, fh=2.36), 3: dict(br=0.18, fh=2.26)}
    h.front(*N, {**A, "frei": [(7.55, LN)], "felder": [(0.0, 7.55, {}), (7.55, LN, {})], "achsen": [e(1.0, b=0.80), e(3.33), e(5.95)] + [e(m + vz * 0.52, b=0.84, je={0: dict(art="-"), **tief}) for vz in (-1, 1)] + [
        e(m, je={0: dict(b=1.60, br=1.83, fh=1.60, form="auge"), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})]})
    w = 2.60
    xw = (6.15, 7.90, 9.90, 11.85, 13.75)
    h.front(*W, {**A, "frei": [(0.0, 5.15)], "felder": [(0.0, 5.15, {}), (5.15, LW, {})], "b": 0.92, "achsen": [e(w + vz * 0.52, b=0.84) for vz in (-1, 1)] + [e(x) for x in xw]})

    # Dach nach DOM1 und Orthophoto: First 19,3 m, Walm nach Westen (das LoD2 führt den Südstreifen als eigenes Satteldach)
    g = lambda q, y=T: (*q, y)                                        # noqa: E731
    F0, F1 = g(innen(N, 0.0, 6.7), 19.3), g(innen(N, 6.2, 6.9), 19.35)
    S0, S1, S2, S3 = W[1], (-2690.49, 552.38), (-2691.10, 550.02), (-2688.67, 549.45)
    dach = [[g(N[0]), g(N[1]), F1, F0], [g(W[0]), g(S0), F1], [g(S0), g(S1), F1], [g(S1), g(S2), F0, F1], [g(S2), g(S3), F0]]
    for b in h.teile:
        b["roof"], b["gables"], b["eave"] = [], [], T + h.ref - b["ref"]
    h.haupt["roof"] = [c for V in dach for i in range(1, len(V) - 1) for x, z, y in (V[0], V[i], V[i + 1]) for c in (x, y, z)]
    u = np.subtract(N[0], N[1]) / LN
    h.haupt["gables"] = [*map(float, u), *(c for q in (g(N[0]), F0, g(S3)) for c in (q[0], q[2], q[1]))]

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [N[0], innen(N, 7.5, 0.0)], T, stein="Putzweiss", vor_=0.40, ende=0.10)
        h.traufgesims(s, [innen(W, 5.2, 0.0), W[1]], T, stein="Putzweiss", vor_=0.40, ende=0.10)
        k = [(-2.55, 0.0), (-2.55, 0.60), (-1.68, 0.60), (0.0, 3.85), (1.68, 0.60), (2.55, 0.60), (2.55, 0.0)]
        for f, x in ((N, m), (W, w)):
            h.giebel(s, *f, [(x + a, b) for a, b in k], K, [(x, 1.12, T + 0.45, T + 1.57, "auge")], y=T, first=(x, 3.72), tiefe=2.6, kante=0.10, stein="Werkstein", rahmen=F, unter=0.0)
            R = rahmen(h, f)
            for vz in (-1, 1):                    # Gesimsstücke auf den Schultern
                kiste(n, "Werkstein", R, x + vz * 2.12 - 0.50, x + vz * 2.12 + 0.50, T + 0.34, T + 0.52, -0.14, 0.42)
                kiste(n, "Werkstein", R, x + vz * 2.12 - 0.58, x + vz * 2.12 + 0.58, T + 0.52, T + 0.66, -0.26, 0.50)
                kiste(n, "Schiefer", R, x + vz * 2.12 - 0.58, x + vz * 2.12 + 0.58, T + 0.66, T + 0.72, -0.28, 0.60)
            if s < 2:
                h.pilaster(s, *f, [(x + vz * 2.12 - 0.40, x + vz * 2.12 + 0.40, T - 1.5, T + 0.34) for vz in (-1, 1)], K, 0.06)
        C = innen(N, m, 2.55)
        d = winkel(N)
        h.helm(s, C, T + 0.30, [(2.62, 0.0), (1.95, 0.55), (1.35, 1.55), (0.95, 2.70), (0.70, 3.70), (0.60, 4.30)], seiten=4, drehung=d, grat=False)
        h.helm(s, C, 20.05, [(0.60, 0.0), (0.72, 0.10), (0.72, 0.24), (0.56, 0.30)], seiten=4, drehung=d, stoff="Schiefergrat", grat=False)
        h.laterne(s, C, 20.32, 0.52, 0.86, d)
        h.helm(s, C, 21.14, [(0.86, 0.0), (0.80, 0.12), (0.62, 0.26), (0.60, 0.55), (0.52, 0.88), (0.34, 1.18), (0.14, 1.40), (0.05, 1.72)], seiten=8, drehung=d, stoff="Schiefergrat", spitze=0.95)
        for x in (1.35, 3.85, 6.55):
            tonnengaube(h, s, N, x, 1.95, 1.05, 16.15, 18.25, 3.4)
        for x in (6.9, 10.3):
            tonnengaube(h, s, W, x, 1.90, 1.05, 16.15, 18.25, 3.2)
        for y in (5.15, 8.62, 12.12):             # Balkone am Eckrisalit
            steinbalkon(h, s, N, m - 1.42, m + 1.42, y, (m - 1.15, m, m + 1.15), t=0.95, g="Gittergrau")
        R = rahmen(h, N)
        auge(n, "Werkstein", R, m, 3.38, 0.80, s)
        if s == 2:
            return
        for x in (3.33, 5.95):                    # Bogenverdachung mit Fächerfeld über dem ersten Obergeschoss
            k_ = 10 if s == 0 else 5
            q = [(x + 0.98 * math.cos(a), 7.98 + 0.66 * math.sin(a)) for a in np.linspace(math.pi, 0, k_ + 1)]
            flaeche(n, "Sockelstein", [R.p(a, b, -0.04) for a, b in q], st(0.35, 0.0, 0.8), R.a)
            for (xa, ya), (xb, yb) in zip(q, q[1:]):
                i_ = lambda a, b: (x + (a - x) * 0.86, 7.98 + (b - 7.98) * 0.82)                    # noqa: E731
                flaeche(n, "Werkstein", [R.p(xa, ya, -0.18), R.p(xb, yb, -0.18), R.p(*i_(xb, yb), -0.18), R.p(*i_(xa, ya), -0.18)], st(0.5, 0.0), R.a)
                flaeche(n, "Werkstein", [R.p(xa, ya, -0.18), R.p(xb, yb, -0.18), R.p(xb, yb, 0.0), R.p(xa, ya, 0.0)], st(0.55, 0.0), UP + R.u * ((xa + xb) / 2 - x))
            if s == 0:
                for a in np.linspace(0.35, math.pi - 0.35, 7):
                    n.rohr("Werkstein", [R.p(x + 0.12 * math.cos(a), 8.02 + 0.08 * math.sin(a), -0.05), R.p(x + 0.76 * math.cos(a), 7.98 + 0.50 * math.sin(a), -0.05)], 0.028, 3, enden=False)
            h.pilaster(s, *N, [(x + vz * 0.98 - 0.20, x + vz * 0.98 + 0.20, 7.86, 8.02) for vz in (-1, 1)] + [(x - 0.86, x + 0.86, 7.70, 7.90)], "Werkstein", 0.14)
        # Maske mit Kopfputz und Girlanden über dem zweiten Obergeschoss
        c = 4.66
        for z, v_ in (([(-0.30, 10.95), (0.0, 10.70), (0.30, 10.95), (0.46, 11.45), (0.40, 11.95), (0.22, 12.05), (0.18, 12.28), (0.0, 12.34), (-0.18, 12.28), (-0.22, 12.05), (-0.40, 11.95), (-0.46, 11.45)], 0.07), ([(-0.16, 11.08), (0.16, 11.08), (0.24, 11.50), (0.14, 11.84), (-0.14, 11.84), (-0.24, 11.50)], 0.16)):
            prisma(n, "Putzweiss", R, [(c + a, b) for a, b in z], -v_, 0.0)
        for vz in (-1, 1):
            q = [(0.42, 11.62), (0.85, 11.60), (1.25, 11.32), (1.65, 11.36), (2.05, 11.58), (2.34, 11.46), (2.40, 11.05)]
            n.rohr("Putzweiss", [R.p(c + vz * a, b, -0.05) for a, b in q], 0.085, 6 if s == 0 else 4, enden=False)
            prisma(n, "Putzweiss", R, [(c + vz * a, b) for a, b in ([(0.40, 11.40), (0.95, 11.40), (0.80, 11.85), (0.45, 11.95)] if vz > 0 else [(0.95, 11.40), (0.40, 11.40), (0.45, 11.95), (0.80, 11.85)])], -0.06, 0.0)
        for x in (0.28, 2.30, 4.68, 7.10):        # weiße Konsolen unter der Traufe
            kiste(n, "Putzweiss", R, x - 0.20, x + 0.20, T - 0.72, T - 0.22, -0.16, 0.0)
            kiste(n, "Putzweiss", R, x - 0.13, x + 0.13, T - 0.98, T - 0.72, -0.09, 0.0)
        kiste(n, "Putzweiss", R, 0.0, 7.5, T - 0.66, T - 0.58, -0.04, 0.0)
        for f, xs in ((N, (1.0, 3.33, 5.95)),):
            h.pilaster(s, *f, [(x - 0.09, x + 0.09, 14.42, 14.80) for x in xs], "Werkstein", 0.11)
        h.pilaster(s, *W, [(w - 1.45, w + 1.45, 12.08, 12.24), (w - 1.30, w + 1.30, 12.24, 12.80)], "Werkstein", 0.10)
        kellerfenster(h, s, N, (1.0, 3.33, 5.95), 0.12, 0.70, 0.36)
        fallrohre(h, s, N, (0.04, 7.52), T)
        fallrohre(h, s, W, (5.18, 0.30), T)
    return dict(traufe=T, dach="Schiefer", mansarde=False, rueckwand=K, rueck_eg="Quaderstein", rueckreihen=(1.2, 5.0, 8.5, 12.0), zutaten=[oben])


def conertplatz17(h):
    """Conertplatz 17, Wohnhaus in hellem Rauputz mit blauen Klappläden, Bogenloggien an beiden Enden, Kastengesims und verglastem Dachaufbau. Fotos Conertplatz 17 (Commons, 17.04.2022, entzerrt) und Conertplatz 17 DD.JPG (um 2012); Dach und Gauben nach DOM1 und Orthophoto 2025.
    Rechter Teil des Erdgeschosses hinter einem Baum: Fenster gespiegelt zur linken Seite angenommen. ANNAHME: Hofseite"""
    T, K, L = 15.70, "PutzMint", 17.09
    F = [(-2684.73, 407.48), (-2668.12, 403.48)]
    A = dict(sockel=0.55, stein="Sandstein", rahmen="Fensterweiss", tuer="Tuerkoralle", b=1.08, oben=T, teilung="kreuz", baender=[(3.26, 0.12, 0.05), (3.40, 0.12, 0.11), (3.55, 0.14, 0.20), (4.42, 0.12, 0.10)], reihen=[
        dict(y=0.55, stoff=K, br=1.05, fh=1.45, gewaende=None), dict(y=3.70, stoff=K, br=0.86, fh=1.52, gewaende=None), dict(y=6.70, stoff=K, br=0.92, fh=1.56, gewaende=None), dict(y=9.80, stoff=K, br=0.97, fh=1.58, gewaende=None), dict(y=12.90, stoff=K, br=0.97, fh=1.43, gewaende=None)])
    li = lambda x, b=2.66: e(x, je={0: dict(art="-"), 1: dict(art="-"), 2: dict(art="loggia", bb=b, ab=0.92, bis=2.86, bogen="korb", platte=0), 3: dict(art="loggia", bb=b, ab=0.97, bis=2.84, bogen="korb", platte=0), 4: dict(art="loggia", bb=b, ab=0.97, bis=2.45, bogen="gerade", platte=0)})   # noqa: E731
    mitte, nur1, nur0 = (5.60, 8.50, 11.40), (0.97, 2.75, 14.34, 16.12), (0.97, 2.75, 4.52, 6.30, 10.79, 12.57, 14.34, 16.12)
    weg = {g: dict(art="-") for g in range(5)}
    xt = 8.20
    h.front(*F, {**A, "achsen": [li(1.88), li(L - 1.90)] + [e(x, je={0: dict(art="-")}) for x in mitte] + [e(x, je={**weg, 1: {}}) for x in nur1] + [e(x, je={**weg, 0: {}}) for x in nur0]
                 + [e(xt, je={**weg, 0: dict(art="tuer", b=1.06, ab=0.06, bis=2.86, gewaende="Sandstein", gw=0.24)})]})

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, F)
        # glattes Putzband über dem Erdgeschoss, Kastengesims mit Klötzchen
        kiste(n, "Putzweiss", R, 0.0, L, 3.69, 4.42, -0.05, 0.0)
        for y0, y1, v_ in ((15.30, 15.48, 0.10), (15.48, 15.58, 0.18)):
            kiste(n, "Putzweiss", R, 0.0, L, y0, y1, -v_, 0.0)
        kiste(n, "Putzweiss", R, 0.0, L, 15.72, 15.92, -0.62, 0.0)
        kiste(n, "Rinne", R, 0.0, L, 15.92, 16.04, -0.76, -0.60)
        flaeche(n, "Biberschwanz", [R.p(0.0, 15.93, -0.62), R.p(L, 15.93, -0.62), R.p(L, 16.18, 0.35), R.p(0.0, 16.18, 0.35)], st(0.40, 1.0), UP)
        if s < 2:
            k = 27
            for i in range(k):
                x = 0.32 + (L - 0.64) * i / (k - 1)
                kiste(n, "Putzweiss", R, x - 0.19, x + 0.19, 15.58, 15.72, -0.54, 0.0)
        # Klappläden, an den Außenachsen des Erd- und ersten Obergeschosses dicht gestellt
        if s < 2:
            for xs, y, hoch in ((nur0, 1.56, 1.52), (nur1 + mitte, 4.54, 1.62), (mitte, 7.58, 1.64), (mitte, 10.74, 1.64), (mitte, 13.84, 1.48)):
                for x in xs:
                    for vz in (-1, 1):
                        a = x + vz * (0.54 + 0.27)
                        if not 0.24 < a < L - 0.24 or (y < 2 and abs(a - xt) < 1.0):
                            continue
                        kiste(n, "Ladenblau", R, a - 0.24, a + 0.24, y, y + hoch, -0.085, -0.03)
                        if s == 0:                # Rahmenhölzer, dazwischen liegen die Lamellen zurück
                            for u, o in ((0.0, 0.10), (hoch * 0.66, hoch * 0.66 + 0.07), (hoch - 0.08, hoch)):
                                kiste(n, "Ladenblau", R, a - 0.24, a + 0.24, y + u, y + o, -0.11, -0.085)
                            for q in (a - 0.24, a + 0.19):
                                kiste(n, "Ladenblau", R, q, q + 0.05, y, y + hoch, -0.11, -0.085)
        if s < 2:                                 # Sohlbänke, Brüstungsstangen der Loggien
            for xs, y in ((nur0, 1.52), (mitte, 7.53), (mitte, 10.68), (mitte, 13.78)):
                for x in xs:
                    kiste(n, "Eisengrau", R, x - 0.60, x + 0.60, y, y + 0.06, -0.10, 0.02)
            for x in (1.88, L - 1.90):
                for y in (7.62, 10.77, 13.87):
                    kiste(n, "Eisengrau", R, x - 1.40, x + 1.40, y - 0.05, y + 0.02, -0.10, 0.10)
                    q = [R.p(x - 1.50, y + 0.12, 0.0), R.p(x - 1.50, y + 0.12, -0.12), R.p(x + 1.50, y + 0.12, -0.12), R.p(x + 1.50, y + 0.12, 0.0)]
                    n.rohr("Gusseisen", q, 0.018, 4, enden=False)
            h.pilaster(s, *F, [(xt - 0.80, xt + 0.80, 2.98, 3.26)], vor_=0.07)
        # verglaster Dachaufbau mit Kragplatte und Attika
        a, b = 3.85, 13.25
        kiste(n, K, R, a, b, 15.9, 18.15, 0.42, 3.4)
        kiste(n, "Putzweiss", R, a - 0.30, b + 0.30, 18.10, 18.32, 0.05, 3.4)
        kiste(n, "Putzweiss", R, a - 0.42, b + 0.42, 18.32, 18.46, -0.08, 3.4)
        kiste(n, K, R, a, b, 18.46, 19.20, 0.42, 0.62)
        for q in ((a, a + 0.2), (b - 0.2, b)):
            kiste(n, K, R, *q, 18.46, 19.20, 0.62, 3.2)
        flaeche(n, "Dachbahn", [R.p(a, 18.55, 0.6), R.p(b, 18.55, 0.6), R.p(b, 18.55, 3.6), R.p(a, 18.55, 3.6)], st(0.45, 0.0), UP)
        glas(h, s, R0(R, 0.40), a + 0.42, b - 0.42, 16.20, 17.98, 8, (17.02,), "Ladengrau", 1)
        # Schleppgauben daneben
        for x0, x1 in ((0.75, 3.45), (13.65, 16.35)):
            aufbau(h, s, F, x0, x1, 1.05, 16.2, 18.05, 0.34, 3.6, "PutzHell", "Biberschwanz")
            glas(h, s, R0(R, 1.03), x0 + 0.30, x1 - 0.30, 16.75, 17.85, 2, (), "Ladengrau", 1)
        schornstein(h, s, F, 8.3, 7.6, 19.6, 22.2, 1.5, 0.6)
        fallrohre(h, s, F, (0.05, L - 0.05), 15.9)
    return dict(traufe=T, dach="Biberschwanz", mansarde=False, rueckwand="PutzHell", rueckreihen=(0.6, 3.7, 6.7, 9.8, 12.9), zutaten=[oben])


def balken(n, R, a, b, dick=0.22, vor_=0.035, stoff="Holzdunkel"):
    """Fachwerkbalken von a nach b (x, y) auf der Wandfläche"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    q = np.array([-u[1], u[0]]) * dick / 2
    ecken = [a - q, b - q, b + q, a + q]
    flaeche(n, stoff, [R.p(*w, -vor_) for w in ecken], st(0.42, 0.0), R.a)
    for p, r in ((ecken[0], ecken[1]), (ecken[2], ecken[3])):
        flaeche(n, stoff, [R.p(*p, -vor_), R.p(*r, -vor_), R.p(*r, 0.0), R.p(*p, 0.0)], st(0.32, 0.0), -R.u * u[1] + UP * u[0] if p is ecken[2] else R.u * u[1] - UP * u[0])


def holzfenster(h, s, R, x, b, y0, y1, rahmen_="Gittergrau", tief=0.0):
    """Zweiflügeliges Fenster mit Brettrahmen, bündig im Fachwerk"""
    n = h.netze[s]
    if s < 2:
        for a in ((x - b / 2 - 0.09, x + b / 2 + 0.09, y0 - 0.09, y0), (x - b / 2 - 0.09, x + b / 2 + 0.09, y1, y1 + 0.09), (x - b / 2 - 0.09, x - b / 2, y0, y1), (x + b / 2, x + b / 2 + 0.09, y0, y1)):
            kiste(n, rahmen_, R, *a, -0.065, tief)
    glas(h, s, R0(R, -0.03), x - b / 2, x + b / 2, y0, y1, 2, (y0 + (y1 - y0) * 0.64,), "Fensterweiss", 1)


def altloebtau18(h):
    """Altlöbtau 18, Bauernhaus mit Fachwerkgiebel zum Anger, ockerfarbene Gefache, dunkle Balken, vier Giebelgauben nach Osten, Holztor daneben. Foto Dresden, Altlöbtau 18 (Commons, 21.04.2022) von Südosten; Höhen nach DOM1 (First 10,4 m, Traufe 4,8 m) und Gelände, Längen der Ostseite nach dem Orthophoto 2025.
    ANNAHME: Westseite, Nordgiebel, Breite des Hoftors auf 0,5 m genau, Nordende der Ostseite (im Foto von Büschen verdeckt)"""
    K, HO = "Putzorange", "Holzdunkel"
    S_, O_ = [(-2248.63, 378.96), (-2240.63, 376.78)], [(-2240.63, 376.78), (-2246.29, 355.99)]
    LS, LO = math.dist(*S_), math.dist(*O_)
    xf, F, TW, TO = 4.25, 10.42, 4.72, 5.30
    B0, B1, B2, B3, B4, B5 = 2.74, 4.86, 5.76, 6.69, 7.55, 8.67
    A = dict(sockel=0.35, sockelstoff=K, stein=K, rahmen="Gittergrau", tuer=HO, b=0.9, oben=TW - 0.04, reihen=[dict(y=0.35, stoff=K, br=0.75, fh=1.0, gewaende=None), dict(y=2.68, stoff=K)])
    ohne1 = {1: dict(art="-")}
    h.front(*S_, {**A, "achsen": [e(5.45, je=ohne1), e(2.4, je=ohne1)], "frei": [(0.0, LS)]})
    h.front(*O_, {**A, "oben": TO, "achsen": [e(x, je={**ohne1, **({0: dict(art="tuer", b=1.0, bis=2.25)} if i == 1 else {})}) for i, x in enumerate((6.6, 9.8, 13.0, 16.4, 19.4))]})
    # Dach mit Überstand an Traufen und Giebeln
    v, w = 0.35, 0.42
    kw, ko = (F - TW) / xf, (F - TO) / (LS - xf)
    p = lambda x, t, y: (*innen(S_, x, t), y)                         # noqa: E731
    dach = [[p(-w, -v, TW - w * kw), p(xf, -v, F), p(xf, LO + v, F), p(-w, LO + v, TW - w * kw)], [p(LS + w, -v, TO - w * ko), p(xf, -v, F), p(xf, LO + v, F), p(LS + w, LO + v, TO - w * ko)]]
    h.haupt["roof"] = [c for V in dach for i in range(1, 3) for x, z, y in (V[0], V[i], V[i + 1]) for c in (x, y, z)]
    u = np.subtract(O_[1], O_[0]) / LO
    h.haupt["gables"] = [c for V in (((0.0, TW), (LS, TW), (xf, F)), ((LS, TW), (LS, TO), (xf, F))) for c in (*map(float, u), *(k for x, y in V for k in (p(x, LO, y)[0], y, p(x, LO, y)[1])))]
    h.haupt["eave"] = TW - 0.04

    def oben(h, s):
        n, R, Q = h.netze[s], rahmen(h, S_), rahmen(h, O_)
        dl, dr = lambda y: (y - TW) / kw, lambda y: LS - (y - TO) / ko                                    # Wandbreite im Giebel auf Höhe y  # noqa: E731
        # Giebelwand
        flaeche(n, K, [R.p(x, y, 0.0) for x, y in ((0.0, TW - 0.04), (LS, TW - 0.04), (LS, TO - 0.03), (xf, F - 0.03), (0.0, TW - 0.03))], st(0.40), R.a)
        flaeche(n, K, [Q.p(x, y, 0.0) for x, y in ((0.0, TW - 0.04), (0.02, TW - 0.04), (0.02, TO), (0.0, TO))], st(0.40), Q.a)
        # Unterseiten der Dachüberstände und Ortbretter
        for V in dach:
            q = [np.array([h.lokal(a[:2])[0], a[2] - 0.10, h.lokal(a[:2])[1]]) for a in V]
            flaeche(n, HO, q, st(0.30, 0.0), -UP)
        for x0, y0 in ((-w, TW - w * kw), (LS + w, TO - w * ko)):
            for t, a in ((-v, R.a), (LO + v, -R.a)):
                flaeche(n, HO, [R.p(x0, y0 - 0.16, t - 0.01), R.p(xf, F - 0.20, t - 0.01), R.p(xf, F + 0.02, t - 0.01), R.p(x0, y0 + 0.06, t - 0.01)], st(0.36, 0.0), a)
        n.rohr("Schiefergrat" if s else "Biberschwanz", [R.p(xf, F + 0.03, -v), R.p(xf, F + 0.03, LO + v)], 0.12, 5 if s == 0 else 3, enden=False)
        y = TO - w * ko
        if s < 2:
            n.rohr("Rinne", [R.p(LS + w + 0.06, y, -v), R.p(LS + w + 0.06, y, LO + v)], 0.075, 6 if s == 0 else 4)
            n.rohr("Rinne", [R.p(LS + w, y, -0.05), R.p(LS + 0.06, y - 0.55, -0.08), R.p(LS + 0.06, B0 + 0.1, -0.08), R.p(LS - 0.30, B0 - 0.25, -0.08), R.p(LS - 0.30, 0.1, -0.08)], 0.05, 5 if s == 0 else 4, enden=False)
        # Fachwerk des Giebels: Schwelle, Riegel, Ständer
        balken(n, R, (0.0, B0), (LS, B0), 0.24)
        balken(n, R, (dl(B1) + 0.16, B1), (LS, B1), 0.24)
        for y in (B2, B3, B4, B5):
            balken(n, R, (dl(y) + 0.05, y), (dr(y) - 0.05, y), 0.17)
        for vz, x0, y0 in ((1, 0.0, TW), (-1, LS, TO)):
            balken(n, R, (x0 + vz * 0.10, y0 - 0.12), (xf, F - 0.27), 0.24)
        x1, x2, x3 = 2.16, 4.02, 5.86
        balken(n, R, (x2, B0), (x2, F - 0.25), 0.20)
        for x in (x1, x3):
            balken(n, R, (x, B1), (x, B4), 0.18)
        for x in (0.12, 1.62, 2.74, 5.30, 6.42, LS - 0.12):
            balken(n, R, (x, B0), (x, B1), 0.18)
        for a, b in ((0.0, 1.62), (2.74, x2), (x2, 5.30), (6.42, LS)):
            balken(n, R, (a, 3.72), (b, 3.72), 0.16)
        for x in (3.10, 4.90):
            balken(n, R, (x, B2), (x, B3), 0.14)
        for x in (2.18, 5.86):
            holzfenster(h, s, R, x, 0.90, 3.42, 4.60)
        for x in (2.63, 5.38):
            holzfenster(h, s, R, x, 0.68, 5.88, 6.54)
        for x in (3.62, 4.42):
            if s < 2:
                n.rohr("Gittercreme", [R.p(x + 0.12 * math.cos(i * math.pi / 5), 9.08 + 0.12 * math.sin(i * math.pi / 5), -0.02) for i in range(11)], 0.03, 4, enden=False)
                flaeche(n, "GlasHaus", [R.p(x + 0.11 * math.cos(i * math.pi / 5), 9.08 + 0.11 * math.sin(i * math.pi / 5), -0.012) for i in range(10)], st(0.4, 0.0), R.a)
        # Ostseite: Fachwerk bis 8,5 m, dahinter verputzt
        for y, d in ((B0, 0.24), (TO - 0.20, 0.22)):
            balken(n, Q, (0.0, y), (8.5, y), d)
        for x in (0.12, 1.45, 2.65, 4.15, 5.35, 6.60, 8.40):
            balken(n, Q, (x, B0), (x, TO - 0.20), 0.18)
        for a, b in ((0.12, 1.45), (2.65, 4.15), (5.35, 8.40)):
            balken(n, Q, (a, 3.86), (b, 3.86), 0.15)
        balken(n, Q, (6.75, B0 + 0.1), (8.25, TO - 0.25), 0.15)
        for x, b in ((2.05, 0.92), (4.75, 0.92), (9.75, 0.90), (11.55, 0.90), (12.95, 0.90), (15.60, 0.90), (17.10, 0.90), (20.1, 0.90)):
            holzfenster(h, s, Q, x, b, 3.45, 4.75)
        # Giebelgauben der Ostseite
        for x in (3.8, 10.2, 13.4, 19.0):
            b, t, y0, y1 = 1.25, 0.62, TO + 0.62 * ko, 7.62
            tb = (y1 - TO) / ko
            tg = (y1 + 0.55 - TO) / ko
            flaeche(n, K, [Q.p(a, y, t) for a, y in ((x - b / 2, y0 - 0.1), (x + b / 2, y0 - 0.1), (x + b / 2, y1), (x, y1 + 0.55), (x - b / 2, y1))], st(0.42), Q.a)
            for vz in (-1, 1):
                flaeche(n, K, [Q.p(x + vz * b / 2, y0 - 0.1, t), Q.p(x + vz * b / 2, y1, t), Q.p(x + vz * b / 2, y1, tb)], st(0.40), Q.u * vz)
                flaeche(n, "Biberschwanz", [Q.p(x + vz * (b / 2 + 0.18), y1 - 0.10, t - 0.22), Q.p(x, y1 + 0.62, t - 0.22), Q.p(x, y1 + 0.62, tg + 0.05), Q.p(x + vz * (b / 2 + 0.18), y1 - 0.10, tb - 0.05)], st(0.42, 1.0), UP + Q.u * vz)
                if s < 2:
                    flaeche(n, HO, [Q.p(x + vz * (b / 2 + 0.18), y1 - 0.20, t - 0.22), Q.p(x, y1 + 0.50, t - 0.22), Q.p(x, y1 + 0.63, t - 0.22), Q.p(x + vz * (b / 2 + 0.18), y1 - 0.08, t - 0.22)], st(0.36, 0.0), Q.a)
            holzfenster(h, s, R0(Q, t), x, 0.80, 6.45, 7.50)
        if s < 2:                                 # Dachflächenfenster, Schornsteine
            dachfenster(h, s, O_, TO, ko, ((7.0, 0.95), (16.2, 0.95)), 0.62, 0.85)
        schornstein(h, s, S_, xf + 0.45, 12.6, F - 0.9, F + 0.62, 0.55, 0.75)
        schornstein(h, s, S_, xf + 0.45, 18.6, F - 0.9, F + 0.62, 0.55, 0.75)
        # Hoftor in der Flucht des Giebels
        a, b = LS + 0.36, LS + 4.45
        k = [(a + (b - a) * i / 8, 2.18 + 0.36 * (1 - (i / 4 - 1) ** 2)) for i in range(9)]
        prisma(n, HO, R, [(a, 0.05), (b, 0.05), *k[::-1]], 0.18, 0.26)
        flaeche(n, HO, [R.p(x, y, 0.262) for x, y in [(a, 0.05), (b, 0.05), *k[::-1]]], st(0.35, 0.0), -R.a)
        if s == 0:
            for i in range(1, 26):                # Fugen der Bretter
                x = a + (b - a) * i / 26
                kiste(n, "Eisengrau", R, x - 0.008, x + 0.008, 0.08, 2.18 + 0.36 * (1 - (2 * i / 26 - 1) ** 2) - 0.02, 0.172, 0.18)
        kiste(n, K, R, LS + 0.0, a, 0.0, 2.52, -0.02, 0.36)
        kiste(n, "Biberschwanz", R, LS - 0.02, a + 0.06, 2.52, 2.62, -0.08, 0.42)
        kiste(n, "Sandstein", R, b, b + 0.42, 0.0, 2.35, 0.0, 0.42)
        kiste(n, "Sandstein", R, b - 0.05, b + 0.47, 2.35, 2.47, -0.05, 0.47)
    return dict(traufe=B1, dach="Biberschwanz", mansarde=False, rueckwand=K, sockelstoff=K, rueckreihen=(0.45, 2.75), zutaten=[oben])


PLATZ = {"H0zX": (["H0zX"], "408_5654", altloebtau18), "H7dU": (["H7dU"], "408_5654", conertplatz9), "IXZm": (["IXZm"], "408_5654", conertplatz17), "H4gj": (["H4gj"], "408_5654", conertplatz2), "IyXm": (["IyXm"], "408_5654", conertplatz3)}
