"""Burgkstraße, einzelne Häuser nach frontalen Fotos. Aufruf über haeuser.py.

Fotos (Wikimedia Commons, nur angesehen): Burgkstr19-DD.jpg und Burgkstr39-DD.jpg (2013); Burgkstraße 29, Januar 2009, fast frontal und entzerrt. Maße je Bildspalte zwischen Sockelkante und Brüstung abgelesen, Höhen am DOM1 geprüft (Brüstung 15,4 m, Dachfläche 17,5 m).
"""
import math

import numpy as np

from fotos22 import dachprofil, freitreppe, kellerfenster, versetzt
from haus import R0, UP, d, e, flaeche, frei, gewaende, kiste, leibung, oeffnung, prisma, rahmen, scheibe, st, wand
from kessel import innen, schornstein
from nachbarn import dachknoten, fallrohre
from platz import bankkonsolen, dachfenster, giebelchen, konsole
from renner import zierbogen
from werner import balkon_


def bauchbalkon(h, s, f, m, y, b, t=0.95, g="Gittergrau"):
    """Rau behauene Steinplatte mit gebogener Vorderkante auf drei Konsolen, Steinwangen, dazwischen gebauchtes Jugendstilgitter (Linien vereinfacht)"""
    n, R, k = h.netze[s], rahmen(h, f), (10, 6, 2)[s]
    X = np.linspace(-b / 2, b / 2, k + 1)
    tief = lambda x, z=0.0: -(t - z) * (0.66 + 0.34 * math.cos(math.pi * x / b))                                  # noqa: E731
    vorn = [(x, tief(x)) for x in X]
    flaeche(n, "Werkstein", [R.p(m + x, y, w) for x, w in vorn] + [R.p(m + b / 2, y, 0.0), R.p(m - b / 2, y, 0.0)], st(0.55, 0.0), UP)
    flaeche(n, "Werkstein", [R.p(m + x * 0.92, y - 0.20, w * 0.88) for x, w in vorn] + [R.p(m + b * 0.46, y - 0.20, 0.0), R.p(m - b * 0.46, y - 0.20, 0.0)], st(0.35, 0.0, 0.7), -UP)
    for (xa, a), (xb, c) in zip(vorn, vorn[1:]):
        flaeche(n, "Werkstein", [R.p(m + xa, y, a), R.p(m + xb, y, c), R.p(m + xb * 0.92, y - 0.20, c * 0.88), R.p(m + xa * 0.92, y - 0.20, a * 0.88)], st(0.5, 0.0, 0.9), R.a)
    for vz in (-1, 1):
        flaeche(n, "Werkstein", [R.p(m + vz * b / 2, y, 0.0), R.p(m + vz * b / 2, y, tief(b / 2)), R.p(m + vz * b * 0.46, y - 0.20, tief(b / 2) * 0.88), R.p(m + vz * b * 0.46, y - 0.20, 0.0)], st(0.5, 0.0, 0.9), R.u * vz)
    r = b / 2 - 0.10
    if s == 2:
        flaeche(n, "Gitterfern", [R.p(m - r, y, -t * 0.8), R.p(m + r, y, -t * 0.8), R.p(m + r, y + 0.88, -t * 0.8), R.p(m - r, y + 0.88, -t * 0.8)], st(0.5, 0.0), R.a)
        return
    for vz in (-1, 1):
        konsole(n, R, m + vz * (b / 2 - 0.22), y - 0.20, t * 0.62, s, b=0.26, hoch=0.62, stoff="Werkstein")
        x = m + vz * (b / 2 - 0.09)
        prisma(n, "Werkstein", rahmen(h, f), [(x - 0.09, y), (x + 0.09, y), (x + 0.07, y + 0.84), (x - 0.07, y + 0.84)], tief(b / 2) + 0.02, tief(b / 2) + 0.24)
    konsole(n, R, m, y - 0.20, t * 0.72, s, b=0.24, hoch=0.36, stoff="Werkstein")
    zug = lambda P, dick, ecken: n.rohr(g, [R.p(m + x, y + v, tief(x, 0.09) - u) for x, v, u in P], dick, ecken, enden=False)                       # noqa: E731
    for v in (0.10, 0.88):
        zug([(x, v, 0.0) for x in np.linspace(-r, r, 9 if s == 0 else 5)], 0.020, 4)
    for i in range(13 if s == 0 else 9):          # senkrechte Stäbe, unten nach außen gebaucht
        x = -r + 2 * r * (i + 0.5) / (13 if s == 0 else 9)
        zug([(x, 0.0, 0.0), (x, 0.18, 0.09), (x, 0.42, 0.07), (x, 0.88, 0.0)], 0.011, 3)
    if s == 0:
        for vz in (-1, 1):                        # ausschwingende Linien zu beiden Seiten
            zug([(vz * a, v, u) for a, v, u in ((0.10, 0.06, 0.02), (0.38, 0.22, 0.09), (0.62, 0.52, 0.06), (0.92, 0.72, 0.03), (r - 0.04, 0.60, 0.04), (r - 0.10, 0.30, 0.09), (0.72, 0.12, 0.05))], 0.016, 4)


def eigiebel(k, m):
    """Halben Umriss (Abstand von der Mitte, Höhe) von außen nach innen zum ganzen spiegeln"""
    return [(m - a, b) for a, b in k] + [(m + a, b) for a, b in k[::-1][1 if k[-1][0] == 0 else 0:]]


def burgk29(h):
    """Burgkstraße 29 (1903), Jugendstilhaus ganz in Werkstein, vom Bildhauer Adolf Heinrich: Seitenrisalite mit eingezogener Brüstung und Balkonnischen, Mittelgiebel mit ovalem Fenster, Portal mit geschweiftem Schieferdach.
    Vereinfacht: Bauplastik am Portal und die Reliefs. ANNAHME: Hofseite"""
    T, W, F = 14.28, "Werkstein", "Fensterweiss"
    O = [(-2329.7, 291.3), (-2333.7, 274.8)]
    L = math.dist(*O)
    a_, b_ = 3.88, 12.98                          # Kanten der Seitenrisalite
    R1, M, R2 = versetzt(O, 0.0, a_), versetzt(O, a_, b_, -0.14), versetzt(O, b_, L)
    LM, L2 = b_ - a_, L - b_
    A = dict(sockel=0.85, sockelstoff=W, stein=W, rahmen=F, tuer="Tuerblau", b=0.82, oben=T, teilung="T", reihen=[
        dict(y=0.85, stoff=W, br=0.90, fh=1.74, gewaende=None), dict(y=4.10, stoff=W, br=0.97, fh=1.77, gewaende=None), dict(y=7.64, stoff=W, br=0.78, fh=1.75, gewaende=None), dict(y=11.0, stoff=W, br=0.72, fh=1.60, gewaende=None)])
    band = [(3.95, 0.18, 0.13)]
    ris = {1: dict(art="loggia", bb=2.02, ab=0.03, bis=3.24, bogen="gerade", platte=0, b=0.80), 2: dict(art="loggia", bb=2.06, ab=0.04, bis=3.06, bogen="korb", platte=0, b=0.80), 0: dict(art="-")}
    x1, x2, m = 1.95, 14.98 - b_, 8.46 - a_
    eg = lambda x, c: [e(x + vz * c, je={g: dict(art="-") for g in (1, 2, 3)}) for vz in (-1, 1)]                              # noqa: E731
    h.front(*R1, {**A, "baender": band, "frei": [(0.0, a_)], "achsen": [d(x1, je=ris), *eg(x1, 0.59)]})
    nur = {g: dict(art="-") for g in (1, 2, 3)}
    h.front(*M, {**A, "frei": [(0.0, LM)], "achsen": [d(5.75 - a_), e(m, b=1.06, je={0: dict(art="tuer", b=1.36, ab=0.12, bis=3.45)}), d(11.20 - a_, je={0: dict(art="-")}),
                 e(10.77 - a_, je={0: dict(art="laden", b=1.58, ab=0.84, bis=3.41), **nur}), e(12.08 - a_, je={0: dict(art="laden", b=0.90, ab=0.45, bis=3.41), **nur})]})
    h.front(*R2, {**A, "baender": band, "frei": [(0.0, L2)], "achsen": [d(x2, je=ris), *eg(x2, 0.60)]})

    def oben(h, s):
        n, g = h.netze[s], dict(stein=W, kante=0.11, unter=0.0)
        # eingezogene Brüstungen der Risalite zwischen Eckpfeilern
        for f, l in ((R1, a_), (R2, L2)):
            p = 0.62
            k = [(0.0, 1.10), (p, 1.10), (p, 0.93)] + [(p + (l - 2 * p) * i / 8, 0.93 - 0.24 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(l - p, 0.93), (l - p, 1.10), (l, 1.10)]
            h.giebel(s, *f, k, W, **g)
            h.pilaster(s, *f, [(0.0, p, T - 0.40, T + 1.06), (l - p, l, T - 0.40, T + 1.06)], W, 0.07)
            h.pilaster(s, *f, [(p, l - p, T - 0.24, T - 0.15), (p, l - p, T + 0.44, T + 0.52)], W, 0.045)
            if s == 0:
                R = rahmen(h, f)
                for i in range(5):
                    c = l / 2 + (i - 2) * 0.54
                    n.rohr(W, [R.p(c + 0.16 * math.cos(q), T + 0.13 + 0.16 * math.sin(q), -0.015) for q in np.linspace(0, 2 * math.pi, 13)], 0.022, 4, enden=False)
        k = [(LM / 2, 0.72), (4.02, 1.0), (3.55, 1.33), (3.22, 1.56), (2.36, 1.60), (2.05, 1.86), (1.60, 2.36), (1.26, 2.92), (0.96, 3.50), (0.58, 3.86), (0.52, 3.98), (0.46, 4.20), (0.27, 4.52), (0.0, 4.75)]
        k = [(0.0, k[0][1])] + eigiebel(k[1:], m) + [(LM, k[0][1])]
        h.giebel(s, *M, k, W, first=(m, 3.0), tiefe=4.0, **g)
        R, z = rahmen(h, M), (24, 12, 8)[s]       # liegendes ovales Fenster ohne Gewände
        ei = lambda a, b, t: [R.p(m + a * math.cos(2 * math.pi * i / z), 14.67 + b * math.sin(2 * math.pi * i / z), t) for i in range(z)]     # noqa: E731
        flaeche(n, "GlasHaus", ei(0.68, 0.46, -0.012), st(0.4, 0.0), R.a)
        if s < 2:
            q = ei(0.68, 0.46, -0.02)
            n.rohr(F, q + q[:1], 0.030, 4, enden=False)
            for x in (-0.40, -0.13, 0.13, 0.40):
                y = 0.46 * math.sqrt(1 - (x / 0.68) ** 2)
                n.rohr(F, [R.p(m + x, 14.67 - y, -0.02), R.p(m + x, 14.67 + y, -0.02)], 0.016, 3, enden=False)
            for y in (-0.15, 0.15):
                n.rohr(F, [R.p(m - 0.64, 14.67 + y, -0.02), R.p(m + 0.64, 14.67 + y, -0.02)], 0.016, 3, enden=False)
        for vz in (-1, 1):                        # eiförmige Aufsätze auf den Schultern
            h.helm(s, innen(M, m + vz * 2.78, 0.18), T + 1.58, [(0.13, 0.0), (0.19, 0.12), (0.20, 0.30), (0.16, 0.47), (0.07, 0.56), (0.0, 0.58)], seiten=8 if s == 0 else 5, stoff=W, grat=False)
        h.pilaster(s, *M, [(m - 0.54, m + 0.54, T + 2.16, T + 2.66), (m - 0.68, m + 0.68, 10.24, 10.62)], "Sandstein", 0.05)
        if s == 0:                                # Reliefs als Rankenlinien angedeutet
            R = rahmen(h, M)
            for y, w in ((T + 2.41, 0.42), (10.43, 0.56)):
                for vz in (-1, 1):
                    n.rohr(W, [R.p(m + vz * w * q, y + 0.13 * math.sin(q * 2.6 * math.pi) * (1.1 - q * 0.5), -0.06) for q in np.linspace(0, 1, 12)], 0.028, 4, enden=False)
        for f, x in ((R1, x1), (R2, x2)):
            bauchbalkon(h, s, f, x, 4.13, 2.56)
            bauchbalkon(h, s, f, x, 7.68, 2.56)
        # Portal: Reliefblock mit herabhängenden Seitenteilen, darüber geschweiftes Schieferdach
        R = rahmen(h, M)
        kiste(n, W, R, m - 1.02, m + 1.02, 3.50, 4.14, -0.24, 0.0)
        for vz in (-1, 1):
            prisma(n, W, R, [(m + vz * a, y) for a, y in ((0.74, 3.50), (1.02, 3.50), (1.05, 2.95), (0.98, 2.46), (0.86, 2.36), (0.76, 2.50))], -0.20, 0.0)
        if s == 0:
            for vz in (-1, 1):
                n.rohr(W, [R.p(m + vz * (0.05 + 0.90 * q), 3.82 + 0.17 * math.sin(q * 3 * math.pi), -0.26) for q in np.linspace(0, 1, 14)], 0.045, 5)
                n.rohr(W, [R.p(m + vz * (0.88 + 0.07 * math.sin(q * 2.5 * math.pi)), 3.50 - 0.95 * q, -0.22) for q in np.linspace(0, 1, 9)], 0.040, 5)
        r = [(1.42, 0.86, 4.13), (1.16, 0.66, 4.31), (0.90, 0.42, 4.58), (0.72, 0.22, 4.84), (0.60, 0.10, 4.97)]
        for (b0, t0, y0), (b1, t1, y1) in zip(r, r[1:]):
            flaeche(n, "Schiefer", [R.p(m - b0, y0, -t0), R.p(m + b0, y0, -t0), R.p(m + b1, y1, -t1), R.p(m - b1, y1, -t1)], st(0.4, 1.0), R.a + UP)
            for vz in (-1, 1):
                flaeche(n, "Schiefer", [R.p(m + vz * b0, y0, -t0), R.p(m + vz * b0, y0, 0.0), R.p(m + vz * b1, y1, 0.0), R.p(m + vz * b1, y1, -t1)], st(0.4, 1.0), R.u * vz + UP)
        flaeche(n, "Schiefergrat", [R.p(m - 0.60, 4.97, 0.0), R.p(m - 0.60, 4.97, -0.10), R.p(m + 0.60, 4.97, -0.10), R.p(m + 0.60, 4.97, 0.0)], st(0.4), UP)
        flaeche(n, "Holzbraun", [R.p(m - 1.42, 4.12, 0.0), R.p(m - 1.42, 4.12, -0.86), R.p(m + 1.42, 4.12, -0.86), R.p(m + 1.42, 4.12, 0.0)], st(0.4, 0.0, 0.6), -UP)
        kiste(n, F, R, 12.08 - a_ - 0.44, 12.08 - a_ + 0.44, 0.45, 1.28, 0.05, 0.12)     # Holzfüllung der Ladentür
        # Brandwandköpfe in Blech, liegende Dachfenster
        R = rahmen(h, O)
        for x in (0.02, L - 0.30):
            P = [(0.34, T), (0.34, T + 0.95), (0.70, T + 1.35), (2.15, T + 3.45), (3.0, T + 3.45), (3.0, T)]
            for x_, vz in ((x, -1), (x + 0.28, 1)):
                flaeche(n, "Blechgrau", [R.p(x_, y, t) for t, y in P], st(0.4), R.u * vz)
            for (t0, y0), (t1, y1) in zip(P[1:-1], P[2:-1]):
                flaeche(n, "Blechgrau", [R.p(x, y0, t0), R.p(x + 0.28, y0, t0), R.p(x + 0.28, y1, t1), R.p(x, y1, t1)], st(0.45), UP - R.a * -0.2)
        dachfenster(h, s, O, T, 1.6, [(x, 0.78) for x in (1.45, 2.75, 4.25, 12.25, 14.15, 15.55)], b=0.95, hoch=0.85)
        freitreppe(h, s, M, m, 1.60, 0.12, stufen=1, tritt=0.30, wangen=False)
        kellerfenster(h, s, R1, (1.44, 2.50), 0.36, 0.62, 0.30)
        kellerfenster(h, s, M, (5.16 - a_, 6.17 - a_), 0.36, 0.64, 0.30)
        kellerfenster(h, s, R2, (14.47 - b_, 15.69 - b_), 0.30, 0.58, 0.30)
        fallrohre(h, s, O, (0.02, L - 0.02), T + 0.4)
    return dict(traufe=T, flachstoff="Dachbahn", dach="Biberschwanz", mansardstoff="Biberschwanz", steigung=1.6, rueckreihen=(0.85, 3.95, 7.45, 10.7), zutaten=[oben])


def pfeilerkopf(h, s, f, x, y, b=0.56):
    """Steinerner Abschluss eines Giebelpfeilers: vorkragende Platte mit flachem Zeltdach"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, "Sandstein", R, x - b / 2, x + b / 2, y - 0.10, y + 0.12, -0.10, 0.46)
    kiste(n, "Sandstein", R, x - b / 2 - 0.09, x + b / 2 + 0.09, y + 0.12, y + 0.24, -0.20, 0.54)
    E_, o = [R.p(x + a * (b / 2 + 0.09), y + 0.24, w) for a, w in ((-1, -0.20), (1, -0.20), (1, 0.54), (-1, 0.54))], R.p(x, y + 0.46, 0.17)
    for i, v in enumerate((R.a, R.u, -R.a, -R.u)):
        flaeche(n, "Sandstein", [E_[i], E_[(i + 1) % 4], o], st(0.5, 0.0), v + UP)


def nutenquader(h, s, f, ys, hoch, weg, vor_=0.045, stoff="Quaderstein"):
    """Glatte Quaderlagen mit breiten Fugen zwischen den Öffnungen des Erdgeschosses: weg [(x0, x1, Unterkante, Oberkante)]"""
    if s < 2:
        L = math.dist(*f)
        for y in ys:
            h.pilaster(s, *f, [(a, b, y, y + hoch) for a, b in frei([(0.0, L)], [(p, q) for p, q, u, o in weg if u < y + hoch and o > y])], stoff, vor_)


def burgk19(h):
    """Burgkstraße 19 (1903): roter Klinkerbau mit breitem Mittelrisalit und hohem Stufengiebel, Erdgeschoss in genutetem Sandstein.
    Foto Burgkstr19-DD.jpg (2013), Höhen aus der zurückgerechneten Kamera, Traufe und Giebelspitze am DOM1 geprüft (das LoD2 führt als Traufe die niedrigere Hofseite). Bauplastik vereinfacht. ANNAHME: Hofseite"""
    T, K, G = 16.2, "KlinkerDunkel", "Fenstergruen"
    O = [(-2306.8, 391.6), (-2310.8, 375.0)]
    L, a_, b_ = math.dist(*O), 3.45, 13.65
    dachknoten(h, 16.5, 17.0, T)
    S1, M, S2 = versetzt(O, 0.0, a_, -0.12), versetzt(O, a_, b_), versetzt(O, b_, L, -0.12)
    A = dict(sockel=0.9, sockelstoff="Quaderstein", stein="Sandstein", rahmen=G, tuer="Tuergruen", b=0.88, oben=T, teilung="T", baender=[(4.10, 0.12, 0.06), (4.74, 0.42, 0.16), (5.68, 0.13, 0.04), (7.92, 0.13, 0.03), (9.46, 0.13, 0.04), (12.98, 0.13, 0.04), (15.12, T - 15.12, 0.03)], reihen=[
        dict(y=0.9, stoff="Quaderstein", br=0.85, fh=1.95, gewaende=None), dict(y=5.2, stoff=K, br=0.65, fh=1.87), dict(y=9.0, stoff=K, br=0.65, fh=1.78), dict(y=12.6, stoff=K, br=0.58, fh=1.72)])
    m, x1, xm, x2 = 8.55 - a_, (0.96, 2.62), (4.6 - a_, 6.15 - a_, 10.95 - a_, 12.5 - a_), (14.45 - b_, 16.05 - b_)
    h.front(*S1, {**A, "achsen": [e(x) for x in x1]})
    h.front(*M, {**A, "achsen": [*(e(x) for x in xm), e(m, b=1.0, je={0: dict(art="tuer", b=1.62, bis=3.72)})]})
    h.front(*S2, {**A, "achsen": [e(x) for x in x2]})

    def oben(h, s):
        n = h.netze[s]
        for f in (S1, M, S2):
            h.traufgesims(s, f, T, ende=0.12)
        for f, xs, tuer in ((S1, x1, ()), (M, xm, (m,)), (S2, x2, ())):
            nutenquader(h, s, f, [1.02 + 0.385 * i for i in range(8)], 0.345, [(x - 0.60, x + 0.60, 1.72, 3.9) for x in xs] + [(x - 0.98, x + 0.98, 0.0, 3.9) for x in tuer])
            if s < 2:
                h.pilaster(s, *f, [(x + vz * 0.52 - 0.08, x + vz * 0.52 + 0.08, 1.75, 3.86) for x in xs for vz in (-1, 1)] + [(x - 0.60, x + 0.60, 3.70, 3.86) for x in xs], vor_=0.03)
            for y in (5.68, 9.46, 12.98):
                bankkonsolen(h, s, f, xs, y - 0.02, 1.14)
        # Seitenteile: Dreiecke und Steinfelder am ersten, durchgehendes Gesims am zweiten Obergeschoss
        for f, xs in ((S1, x1), (S2, x2)):
            for x in xs:
                giebelchen(h, s, f, x, 8.05, 0.80, 0.68)
            h.pilaster(s, *f, [(x - 0.60, x + 0.60, 5.16, 5.68) for x in xs], vor_=0.05)
            l = math.dist(*f)
            h.pilaster(s, *f, [(0.05, l - 0.05, 11.68, 11.80)], vor_=0.24)
            h.pilaster(s, *f, [(0.12, l - 0.12, 11.56, 11.68)], vor_=0.13)
        # Mitte: flache Bögen mit Relief, über dem Eingang Halbrund mit Muschel und Dreieck
        if s < 2:
            for x in xm:
                for y in (7.90, 11.60):
                    h.feld(s, *M, ([(x - 0.70, y), (x + 0.70, y)], [(x - 0.70, y + 0.14), (x - 0.42, y + 0.32), (x, y + 0.40), (x + 0.42, y + 0.32), (x + 0.70, y + 0.14)]), "Sandstein", 0.07)
                    h.feld(s, *M, ([(x - 0.42, y + 0.07), (x + 0.42, y + 0.07)], [(x - 0.42, y + 0.12), (x - 0.24, y + 0.24), (x, y + 0.29), (x + 0.24, y + 0.24), (x + 0.42, y + 0.12)]), "Sockelstein", 0.075)
            h.pilaster(s, *M, [(m - 0.62, m + 0.62, 5.16, 5.68), (m - 0.62, m + 0.62, 8.72, 9.46)], vor_=0.05)
            h.pilaster(s, *M, [(m - 0.84, m + 0.84, 9.46, 9.62), (m - 0.80, m + 0.80, 5.66, 5.82)], vor_=0.20)
        zierbogen(h, s, M, (m,), 7.98, 0.60, b=1.12, breit=0.16, ohr=0.10, schluss=0.0, strahlen=5)
        giebelchen(h, s, M, m, 11.58, 0.92, 0.76)
        # Stufengiebel: Schweifwerk zwischen Pfeilern, oben eine Ädikula mit Putzfeld
        k = [(-0.86, 0.0), (-0.90, 0.30), (-0.74, 0.60), (-0.48, 0.74), (-0.36, 1.05), (-0.22, 1.50), (-0.02, 1.72), (-0.02, 2.95), (0.56, 2.95), (0.58, 2.70), (0.92, 2.86), (1.42, 3.20), (1.84, 3.66), (1.85, 4.20), (2.46, 4.20), (2.48, 3.98), (2.90, 4.22), (3.40, 4.66), (3.86, 5.12), (3.90, 5.98)]
        fe = [(x - a_, 0.80, T + 0.50, T + 1.78) for x in (4.95, 6.3, 7.9, 9.2, 10.8, 12.15)]
        h.giebel(s, *M, k + [(m, 6.80)] + [(2 * m - a, b) for a, b in k[::-1]], K, fe + [(m, 0.70, T + 3.05, T + 4.10, "rund")], first=(m, 5.0), tiefe=5.0, rahmen=G, kante=0.12)
        R = rahmen(h, M)
        for vz in (-1, 1):
            c = lambda x: m + vz * (m - x)                                # noqa: E731
            pfeilerkopf(h, s, M, c(0.27), T + 2.98)
            pfeilerkopf(h, s, M, c(2.15), T + 4.24)
            pfeilerkopf(h, s, M, c(4.10), T + 6.02, 0.40)
            if s < 2:
                h.pilaster(s, *M, [tuple(sorted((c(p), c(q)))) + z for p, q, z in ((0.0, 0.54, (T, T + 2.92)), (1.93, 2.37, (T + 2.30, T + 4.18)), (3.92, 4.28, (T + 3.95, T + 5.95)))], vor_=0.09)
                for x, y in ((2.15, 2.30), (4.10, 3.95)):     # Pfeilerfüße auf Kragsteinen
                    prisma(n, "Sandstein", R, [(c(x) - 0.12, T + y - 0.34), (c(x) + 0.12, T + y - 0.34), (c(x) + 0.27, T + y), (c(x) - 0.27, T + y)], -0.14, 0.0)
                for x, y, q in ((-0.62, 0.36, 0.24), (0.86, 2.78, 0.17), (2.74, 4.08, 0.17)):    # Voluten
                    prisma(n, "Sandstein", R, [(c(x) + q * math.cos(w), T + y + q * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 13 if s == 0 else 8)[:-1]], -0.08, 0.40)
        prisma(n, "PutzHell", R, [(m - 0.84, T + 4.48), (m + 0.84, T + 4.48), (m + 0.84, T + 5.70), (m - 0.84, T + 5.70)], -0.05, 0.0)
        prisma(n, "PutzHell", R, [(m - 0.86, T + 6.02), (m + 0.86, T + 6.02), (m, T + 6.64)], -0.04, 0.0)
        if s < 2:
            h.pilaster(s, *M, [(m - 0.92, m + 0.92, T + 5.70, T + 5.82)], vor_=0.10)
            h.pilaster(s, *M, [(m - 0.98, m + 0.98, T + 5.92, T + 6.04)], vor_=0.20)
            h.pilaster(s, *M, [(m - 0.86 + 0.172 * i, m - 0.77 + 0.172 * i, T + 5.82, T + 5.92) for i in range(11)], vor_=0.14)
            for vz in (-1, 1):
                n.rohr("Sandstein", [R.p(m + vz * 0.98, T + 6.04, -0.10), R.p(m, T + 6.74, -0.10)], 0.07, 4)
            h.pilaster(s, *M, [(0.02, 2 * m - 0.02, T + 0.30, T + 0.44)], vor_=0.07)
        for f, xs in ((S1, (2.6,)), (M, xm[:2]), (S2, (14.4 - b_,))):
            kellerfenster(h, s, f, xs, 0.05, 0.66, 0.33)
        fallrohre(h, s, O, (a_ - 0.10, b_ + 0.10), T)
    return dict(traufe=T, dach="Schiefer", rueckreihen=(0.9, 5.2, 9.0, 12.4), zutaten=[oben])


def auf_(f, x):
    """Punkt x Meter vom Anfang der Front"""
    return versetzt(f, 0.0, x)[1]


def wellen(h, s, f, x0, x1, y0, y1):
    """Kammputzfries: dunkles Feld mit waagerechten Wellenlinien"""
    n, R = h.netze[s], rahmen(h, f)
    flaeche(n, "Kiesbraun", [R.p(x, y, -0.012) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], st(0.42, 0.0, 0.9), R.a)
    if s == 0:
        k = max(4, round((x1 - x0) / 0.36)) * 6
        xs = np.linspace(x0, x1, k + 1)
        w = 0.035 * np.sin(np.arange(k + 1) * math.pi / 3)
        for y in np.linspace(y0 + 0.08, y1 - 0.08, 4):
            for i in range(k):
                flaeche(n, "Putz39", [R.p(xs[i], y + w[i] - 0.022, -0.018), R.p(xs[i + 1], y + w[i + 1] - 0.022, -0.018), R.p(xs[i + 1], y + w[i + 1] + 0.022, -0.018), R.p(xs[i], y + w[i] + 0.022, -0.018)], st(0.5, 0.0), R.a)


def schachbrett(h, s, f, x0, y0, spalten, vor_, weiss=0, k=0.14):
    """Zwei Reihen grün und weiß glasierter Fliesen"""
    if s < 2:
        n, R = h.netze[s], rahmen(h, f)
        for i in range(spalten):
            for j in range(2):
                flaeche(n, "Putzweiss" if (i + j + weiss) % 2 == 0 else "Fenstergruen", [R.p(x0 + a * k, y0 + b * k, -vor_ - 0.006) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], st(0.5, 0.0), R.a)


def burgk39(h):
    """Burgkstraße 39 (1909), Naturstein und Putz: Eckrisalite mit gequaderten Pfeilern und Balkonen, Mitte mit sechs Achsen, gestuftem Gesims, Fliesenschmuck, Kammputzfries und breitem Zwerchhaus.
    Foto Burgkstr39-DD.jpg (2013, unsaniert), Maße aus der zurückgerechneten Kamera (Fehler 1,5 Bildpunkte), Traufe am DOM1 geprüft. Das Orthophoto 2025 zeigt ein neues rotes Ziegeldach ohne Schornsteine und Gauben mit
    Ziegelsattel. ANNAHME: heutige Farben (Fotostand vor der Sanierung), Erdgeschoss des nördlichen Risalits rechts, Rückseite"""
    T = 15.37
    B1, M, B2 = [(-2354.00, 185.12), (-2354.82, 181.64)], [(-2355.20, 181.72), (-2358.02, 169.65)], [(-2357.55, 169.53), (-2358.46, 165.65)]
    L1, LM, L2 = (math.dist(*f) for f in (B1, M, B2))
    X, m, SW = (0.89, 2.76, 4.92, 7.20, 9.47, 11.33), 6.11, dict(stein="Sandstein", rahmen="Fensterrot", tuer="Holzrot", b=0.87, sockel=1.12, teilung="T", oben=T)
    A = {**SW, "baender": [(3.96, 0.32, 0.20), (4.72, 0.28, 0.03), (7.54, 0.26, 0.08), (8.42, 0.28, 0.03), (12.01, 0.26, 0.05), (14.18, 0.24, 0.04)], "reihen": [
        dict(y=0.9, stoff="Quaderstein", br=0.30, fh=1.94, gewaende=None), dict(y=4.28, stoff="Putz39", br=0.73, fh=2.03), dict(y=7.80, stoff="Putz39", br=0.92, fh=2.05), dict(y=12.01, stoff="Kiesbraun", br=0.27, fh=1.82)]}
    tuer3 = {1: dict(art="laden", b=2.22, ab=4.32, bis=6.90), 2: dict(art="laden", b=2.22, ab=7.86, bis=10.50), 3: dict(art="-")}
    nur3 = {1: dict(art="-"), 2: dict(art="-")}
    c1, c2 = 1.535, L2 / 2
    S = {**A, "reihen": [A["reihen"][0]] + [{**r, "stoff": "Sandstein"} for r in A["reihen"][1:]], "baender": [w for w in A["baender"] if w[0] not in (4.72, 8.42)]}
    h.front(*B1, {**S, "achsen": [e(c1 - 0.70, b=0.77, je={**nur3, 0: dict(art="-")}), e(c1, je={**tuer3, 0: dict(art="laden", b=2.60, bis=3.13)}), e(c1 + 0.70, b=0.77, je={**nur3, 0: dict(art="-")})]})
    h.front(*M, {**A, "achsen": [e(x, je={0: dict(art="tuer", x=7.10, b=1.30, bis=3.11)} if i == 3 else {}) for i, x in enumerate(X)], "felder": [(0.0, 3.60, {}), (3.60, 8.60, {}), (8.60, LM, {})], "frei": [(3.6, 8.6)]})
    h.front(*B2, {**S, "achsen": [e(c2 - 0.70, b=0.77, je={**nur3, 0: dict(x=1.05, b=0.90)}), e(c2, je={**tuer3, 0: dict(art="-")}), e(c2 + 0.70, b=0.77, je={**nur3, 0: dict(x=L2 - 1.05, b=0.90)})]})

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, M)
        h.traufgesims(s, [B1[0], B1[1], M[0], versetzt(M, 0.0, 3.02)[1]], T, hoch=0.42)
        h.traufgesims(s, [versetzt(M, 9.20, LM)[0], M[1], B2[0], B2[1]], T, hoch=0.42)
        # Erdgeschoss: Lage großer Bossenquader unter dem Gurt
        if s < 2:
            for f, l in ((B1, L1), (M, LM), (B2, L2)):
                k = round(l / 0.98)
                h.pilaster(s, *f, [(l * i / k + 0.012, l * (i + 1) / k - 0.012, 3.20, 3.94) for i in range(k)], "Quaderstein", 0.06)
        # Fenster der Mitte: Sturzplatten, gestuftes Gesims, dunkler Putz darüber
        q = [0.0] + [w for x in X for w in (x - 0.46, x + 0.46)] + [LM]
        zw = list(zip(q[::2], q[1::2]))
        if s < 2:
            for y in (7.09, 10.83):
                h.pilaster(s, *M, [(x - 0.68, x + 0.68, y, y + 0.21) for x in X], "Sockelstein", 0.10)
            for a, z in ((0.0, 0.0), (0.09, 0.03)):
                h.pilaster(s, *M, [(x - 0.46 - z, x + 0.46 + z, 11.56 + a, 11.63 + a) for x in X] + [(a_ - z, b_ + z, 11.26 + a, 11.33 + a) for a_, b_ in zw], vor_=0.035 + z)
        h.pilaster(s, *M, [(x - 0.46, x + 0.46, 11.70, 12.01) for x in X] + [(a_, b_, 11.40, 12.01) for a_, b_ in zw], "Kiesbraun", 0.010)
        if s == 0:                                # Rillen an Kopf und Fuß der Gewände
            for x in X:
                for y in (5.05, 6.80, 8.76, 10.52):
                    for vz in (-1, 1):
                        for i in range(3):
                            flaeche(n, "Sockelstein", [R.p(x + vz * (0.435 + a), y + 0.07 * i + b, -0.075) for a, b in ((0.02, 0.0), (0.15, 0.0), (0.15, 0.028), (0.02, 0.028))], st(0.36, 0.0, 0.7), R.a)
        # Drittes Obergeschoss: helle Wandstreifen mit Fliesen
        st_ = [(x + vz * 0.74 - 0.14, x + vz * 0.74 + 0.14) for x in X for vz in (-1, 1)]
        if s < 2:
            h.pilaster(s, *M, [(max(a, 0.02), min(b, LM - 0.02), 12.27, 14.18) for a, b in st_], vor_=0.03)
            for i, (a, b) in enumerate(st_):
                schachbrett(h, s, M, a, 13.90, 2, 0.03, i % 2)
        # Kammputzfries zwischen Steinfeldern
        for x0, x1 in ((0.02, 2.46), (9.80, LM - 0.02)):
            wellen(h, s, M, x0, x1, 14.44, 14.95)
        h.pilaster(s, *M, [(2.48, 3.02, 14.42, 14.96), (9.20, 9.78, 14.42, 14.96)], vor_=0.05)
        # Zwerchhaus
        k = [(-3.07, 0.0), (-3.03, -0.02), (-2.80, 0.16), (-2.38, 0.78), (-2.08, 1.28), (-1.63, 2.02), (-1.24, 2.54)]
        K = [(m + a, b) for a, b in k] + [(m - a, b) for a, b in k[::-1]]
        h.giebel(s, *M, K, "Kiesbraun", [(m - 0.80, 0.34, 15.74, 17.10), (m, 0.36, 15.74, 17.12), (m + 0.80, 0.34, 15.74, 17.10)], rahmen="Fensterrot", kante=0.26, unter=0.0)
        hoehe = lambda x: T + float(np.interp(abs(x - m), [-a for a, _ in k[::-1]], [b for _, b in k[::-1]])) - 0.10        # noqa: E731
        for vz in (-1, 1):
            for a, b in ((0.29, 0.51), (1.09, 1.33), (1.69, 1.98)):
                x0, x1 = sorted((m + vz * a, m + vz * b))
                prisma(n, "Sandstein", R, [(x0, 14.42), (x1, 14.42), (x1, hoehe(x1)), (x0, hoehe(x0))], -0.02, 0.0)
        for (a, ya), (b, yb) in zip(K[1:], K[2:-1]):
            flaeche(n, "Biberschwanz", [R.p(a, T + ya + 0.05, 0.10), R.p(b, T + yb + 0.05, 0.10), R.p(b, T + yb + 0.05, 5.2), R.p(a, T + ya + 0.05, 5.2)], st(0.42, 1.0), UP)
        # Risalite: Quaderpfeiler, Fliesen, Bogenfeld über der oberen Balkontür
        for f, l, c in ((B1, L1, c1), (B2, L2, c2)):
            n_, Q = h.netze[s], rahmen(h, f)
            pf = [(0.0, c - 1.14), (c + 1.14, l)]
            if s < 2:
                h.pilaster(s, *f, [(a + 0.01, b - 0.01, y, y + 0.18) for a, b in pf for y in (5.02, 5.78, 6.54, 8.46, 9.22, 9.98, 10.74, 11.49, 12.01, 12.90)], "Sockelstein", 0.035)
                for (a, b), g in zip(pf, (0, 1)):
                    z = int((b - a) / 0.14)
                    schachbrett(h, s, f, (a + b) / 2 - z * 0.07, 13.74, z, 0.0, g)
                    h.pilaster(s, *f, [(a + 0.04, b - 0.04, 14.42, 14.92)], vor_=0.05)
                h.pilaster(s, *f, [(c - 0.14, c + 0.14, 12.27, 14.18)], vor_=0.03)
                schachbrett(h, s, f, c - 0.14, 13.90, 2, 0.03)
                h.pilaster(s, *f, [(c - 1.13, c + 1.13, 11.44, 11.52)], vor_=0.06)
            h.pilaster(s, *f, [(c - 1.13, c + 1.13, 11.52, 12.01)], "Kiesbraun", 0.010)
            wellen(h, s, f, c - 1.12, c + 1.12, 14.44, 14.95)
            r, y0, w0, N = 1.56, 9.47, math.asin(1.12 / 1.56), 9
            bg = [(c + r * math.sin(w), y0 + r * math.cos(w)) for w in np.linspace(w0, -w0, 11 if s == 0 else 7)]
            prisma(n_, "Naturstein", Q, bg, -0.02, 0.0)
            if s < 2:
                h.pilaster(s, *f, [(c - 1.12, c + 1.12, 10.50, 10.58)], vor_=0.07)
                au = lambda w: min(r + 0.62, (11.44 - y0) / math.cos(w), 1.42 / max(abs(math.sin(w)), 0.1))      # noqa: E731
                for i in range(N):
                    a, b = w0 - 2 * w0 * i / N, w0 - 2 * w0 * (i + 1) / N
                    prisma(n_, "Sandstein" if i % 2 == 0 else "Sockelstein", Q, [(c + d_ * math.sin(w), y0 + d_ * math.cos(w)) for d_, w in ((r, b), (r, a), (au(a), a), (au(b), b))], -0.07 if i % 2 == 0 else -0.05, 0.0)
            for y in (4.30, 7.82):
                balkon_(h, s, f, c, y, b=2.90, t=0.92)
            h.gaube(s, *f, c, 16.25, 1.05, 0.78, t=0.9, tief=2.2, stoff="Biberschwanz", stein="Holzdunkel", rahmen="Fensterrot", doppel=True)
        for x in (1.85, 10.25):
            h.gaube(s, *M, x, 16.25, 1.05, 0.78, t=0.55, tief=2.4, stoff="Biberschwanz", stein="Holzdunkel", rahmen="Fensterrot", doppel=True)
        kellerfenster(h, s, M, (0.95, 2.90, 4.95), -0.28, 0.70, 0.27)
        G = rahmen(h, [(-2371.55, 168.64), (-2370.06, 175.06)])         # Streifen unter dem Giebeldreieck an der Hofseite
        flaeche(n, "Putz", [G.p(x, y, -0.004) for x, y in ((1.5, T - 0.02), (6.59, T - 0.02), (6.59, T + 0.16), (1.5, T + 0.12))], st(0.42), G.a)
        fallrohre(h, s, M, (0.07, LM - 0.07), T)
    return dict(traufe=T, dach="Biberschwanz", mansardstoff="Biberschwanz", rueckreihen=(0.95, 5.0, 8.75, 12.0), zutaten=[oben])


def kastengaube(h, s, f, m, b, fenster, y0, y1, steil, fb=0.55, stein="Sandstein", rahmen_="Fensterweiss"):
    """Breite Gaube vor dem steilen Mansarddach: Werksteinfront mit einem oder zwei Fenstern, Schieferwangen, flaches Dach mit Überstand. fenster: Achsen, steil: Tiefe der Mansardkante auf Höhe y1"""
    n, R, t = h.netze[s], rahmen(h, f), 0.06
    a, c = m - b / 2, m + b / 2
    lo = [oeffnung(x, fb, y0 + 0.16, y1 - 0.24) for x in fenster]
    wand(n, stein, R, [(a, y0), (c, y0)], [(a, y1), (c, y1)], lo, st(0.45, 0.0), t)
    for vz, x in ((-1, a), (1, c)):
        flaeche(n, "Schiefer", [R.p(x, y0, t), R.p(x, y1, steil + 0.3), R.p(x, y1, t)], st(0.42, 0.0), R.u * vz)
    kiste(n, "Schiefergrat", R, a - 0.17, c + 0.17, y1, y1 + 0.10, -0.24, steil + 0.35)
    for i, o in enumerate(lo):
        if s < 2:
            leibung(n, stein, R, o, 0.12, st(0.4, 0.0, 0.8), t)
        scheibe(n, R0(R, t), o, s, rahmen_, (i, round(m, 1), h.ort[0]), "hoch" if fb < 0.7 else "kreuz", 0, 0.12 if s < 2 else -0.003)
    if s < 2:
        kiste(n, stein, R, a, c, y1 - 0.12, y1, -0.02, t)
        h.pilaster(s, *f, [(x - fb / 2 - 0.07, x + fb / 2 + 0.07, y0 + 0.08, y0 + 0.16) for x in fenster], stein, 0.04)


def rautengitter(h, s, f, m, y, b, t=0.85, g="Gittergrau", hoch=1.06, aus=0.13, ringe=True):
    """Balkon mit Rautengeflecht auf einer Steinplatte mit zwei hohen Konsolen (Schmiedewerk vereinfacht). aus: Ausladung des Handlaufs, ringe: Ringe in den Rauten, sonst Schnecken unter dem Handlauf"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, "Sandstein", R, m - b / 2, m + b / 2, y - 0.10, y, -t, 0.0)
    kiste(n, "Sandstein", R, m - b / 2 + 0.10, m + b / 2 - 0.10, y - 0.22, y - 0.10, -t + 0.10, 0.0)
    for vz in (-1, 1):
        konsole(n, R, m + vz * (b / 2 - 0.42), y - 0.22, t - 0.22, s, b=0.34, hoch=0.80)
    w, a = b / 2 - 0.13, aus                      # halbe Breite unten, Ausladung oben
    P = lambda u, v: [(-w - a * v, 0.0), (-w - a * v, -t + 0.13 - a * v), (w + a * v, -t + 0.13 - a * v), (w + a * v, 0.0)][u]                       # noqa: E731
    if s == 2:
        flaeche(n, "Gitterfern", [R.p(m - w, y, -t + 0.1), R.p(m + w, y, -t + 0.1), R.p(m + w, y + hoch, -t + 0.1), R.p(m - w, y + hoch, -t + 0.1)], st(0.5, 0.0), R.a)
        return
    for i in range(3):
        for v, q, r in ((0.06, 0.0, 0.018), (0.80, 0.25, 0.014), (hoch - 0.12, 0.85, 0.014), (hoch, 1.0, 0.024)):
            (x0, t0), (x1, t1) = P(i, q), P(i + 1, q)
            n.rohr(g, [R.p(m + x0, y + v, t0), R.p(m + x1, y + v, t1)], r, 4, enden=False)
        (x0, t0), (x1, t1) = P(i, 0.0), P(i + 1, 0.0)
        L = math.hypot(x1 - x0, t1 - t0)
        k = max(1, round(L / (0.27 if s == 0 else 0.54)))
        z = lambda q, v: R.p(m + x0 + (x1 - x0) * q, y + v, t0 + (t1 - t0) * q)                                     # noqa: E731
        for j in range(k):
            q0, q1 = j / k, (j + 1) / k
            for u0, u1 in ((0.06, 0.43), (0.43, 0.80)):
                n.rohr(g, [z(q0, u0), z(q1, u1)], 0.011, 3, enden=False)
                n.rohr(g, [z(q1, u0), z(q0, u1)], 0.011, 3, enden=False)
            if s == 0 and not ringe:
                if j % 3 == 1:                    # Schnecken zwischen Geflecht und Handlauf
                    c = (q0 + q1) / 2
                    n.rohr(g, [z(c + 0.075 / L * math.cos(w_), 0.88 + 0.065 * math.sin(w_)) for w_ in np.linspace(-0.6, 1.6 * math.pi, 7)], 0.011, 3, enden=False)
            elif s == 0:
                c = (q0 + q1) / 2
                n.rohr(g, [z(c + 0.10 / L * math.cos(w_), 0.43 + 0.10 * math.sin(w_)) for w_ in np.linspace(0, 2 * math.pi, 7)], 0.011, 3, enden=False)
    if s == 0:
        for i in range(4):                        # Eckstäbe, oben ausschwingend
            n.rohr(g, [R.p(m + P(i, q)[0], y + v, P(i, q)[1]) for v, q in ((0.0, 0.0), (0.80, 0.25), (hoch - 0.12, 0.85), (hoch, 1.0))], 0.018, 4, enden=False)


def burgk26(h):
    """Burgkstraße 26: rote Klinker, Mittelrisalit mit zwei Balkonen und Giebel zwischen Steinpfeilern, Mansarddach mit vier Werksteingauben. Foto 17.6.2.40-040420 (Commons, 12.06.2022), frontal,
    37,5 Bildpunkte je Meter; Dachneigung nach DOM1. Hofseite ANNAHME"""
    T, K, F = 12.15, "KlinkerZiegel", "Fensterweiss"
    O = [(-2314.62, 255.71), (-2311.34, 269.88)]
    L, m, xs = math.dist(*O), 7.19, (1.33, 3.09, 4.82, 9.60, 11.33, 13.08)
    A = dict(sockel=0.48, sockelstoff="Quaderstein", stein="Sandstein", rahmen=F, tuer="Fensterrot", b=0.86, teilung="T", baender=[(0.28, 0.30, 0.07), (4.02, 0.12, 0.08), (4.14, 0.16, 0.17)], reihen=[
        dict(y=0.48, stoff="Quaderstein", br=1.02, fh=1.82, gewaende=None), dict(y=4.30, stoff=K, br=0.78, fh=1.82, gw=0.19), dict(y=8.02, stoff=K, br=0.76, fh=1.80, gw=0.19)], oben=T)
    mitte = {0: dict(art="tuer", b=1.41, form="korb", ab=-0.20, bis=2.78, tuerglas=True), 1: dict(b=0.90, br=0.05, fh=2.55), 2: dict(b=0.90, br=0.10, fh=2.46)}
    h.front(*O, {**A, "achsen": [e(x) for x in xs[:3]] + [e(m, je=mitte)] + [e(x) for x in xs[3:]]})
    seiten = dachprofil(h, O, [(0.0, T), (0.78, 14.14), (6.9, 17.35), (13.9, 13.55)])

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, O)
        seiten(h, s)
        a, b = m - 1.70, m + 1.70
        for x0, x1 in ((0.0, a), (b, L)):
            h.traufgesims(s, [auf_(O, x0), auf_(O, x1)], T, vor_=0.34, hoch=0.42, ende=0.40)
        h.pilaster(s, *O, [(a, b, T - 0.30, T - 0.02)], vor_=0.09)
        k = [(0.0, 0.0), (0.0, 2.85), (0.56, 2.85), (0.58, 2.62), (1.50, 3.92), (1.50, 4.60)]
        h.giebel(s, *O, [(a + x, y) for x, y in k] + [(b - x, y) for x, y in k[::-1]], K, [{**oeffnung(x, 0.55, T + 0.22, T + 1.60), "art": "hoch"} for x in (m - 0.42, m + 0.42)], first=(m, 3.7), tiefe=5.5, kante=0.20, unter=0.0, abdeckung="Sandstein")
        for x in (a + 0.29, b - 0.29):            # Pfeiler am Fuß des Giebels, Schlussstein mit Haube
            h.pilaster(s, *O, [(x - 0.28, x + 0.28, T + 1.95, T + 2.72)], vor_=0.10)
            kiste(n, "Sandstein", R, x - 0.36, x + 0.36, T + 2.70, T + 2.90, -0.18, 0.44)
            kiste(n, "Schiefergrat", R, x - 0.39, x + 0.39, T + 2.90, T + 2.97, -0.21, 0.47)
            h.pilaster(s, *O, [(x - 0.15, x + 0.15, T + 2.08, T + 2.60)], vor_=0.13)
        prisma(n, "Sandstein", R, [(m - 0.17, T + 3.30), (m + 0.17, T + 3.30), (m + 0.24, T + 3.56), (m + 0.24, T + 4.45), (m - 0.24, T + 4.45), (m - 0.24, T + 3.56)], -0.20, 0.30)
        kiste(n, "Sandstein", R, m - 0.38, m + 0.38, T + 4.45, T + 4.64, -0.32, 0.42)
        prisma(n, "Schiefergrat", R, [(m - 0.42, T + 4.64), (m + 0.42, T + 4.64), (m + 0.16, T + 4.82), (m - 0.16, T + 4.82)], -0.34, 0.44)
        for x in (4.82 - 0.88, 9.60 + 0.89):
            kastengaube(h, s, O, x, 1.98, (x - 0.42, x + 0.42), T + 0.02, T + 1.74, 0.72, fb=0.53)
        for x in (xs[0], xs[5]):
            kastengaube(h, s, O, x, 1.26, (x,), T + 0.02, T + 1.74, 0.72, fb=0.82)
        rautengitter(h, s, O, m, 4.28, 2.45)
        rautengitter(h, s, O, m, 8.07, 2.45, g="Eisengrau")
        kellerfenster(h, s, O, xs, -0.14, 0.52, 0.32)
        fallrohre(h, s, O, (a + 0.03, b - 0.03), T)
        for x in (3.7, 9.6):
            schornstein(h, s, O, x, 5.4, 16.0, 17.6, 0.55, 0.9)
        flaeche(n, "Schiefer", [R.p(x, y, t) for x, y, t in ((4.32, 13.63, 13.9), (10.89, 13.63, 13.9), (10.89, 13.62, 15.34), (4.32, 13.62, 15.34))], st(0.4, 1.0), UP)
        if s == 2:
            return
        h.pilaster(s, *O, [(x - 0.66, x + 0.66, 1.38, 1.50) for x in xs], vor_=0.12)
        z = [(5.08, 6.90), (8.78, 10.58)]         # verkröpfte Gewände, oben und unten
        h.pilaster(s, *O, [(x + vz * 0.655 - 0.04, x + vz * 0.655 + 0.04, *w) for x in xs for vz in (-1, 1) for y0, y1 in z for w in ((y0 - 0.02, y0 + 0.52), (y1 - 0.22, y1 + 0.05))], vor_=0.05)
        h.pilaster(s, *O, [(m - 0.78, m + 0.78, 10.76, 10.94)], vor_=0.18)
        # Eingang: Bogen aus Werkstein mit Schlussstein, seitlich Spiegel
        for vz in (-1, 1):
            h.pilaster(s, *O, [tuple(sorted((m + vz * 0.70, m + vz * 0.98))) + (0.60, 2.44)], vor_=0.05)
            W = [(m + vz * (0.70 + g_) * math.cos(w_), 2.44 + (0.34 + g_) * math.sin(w_)) for g_, ww in ((0.0, np.linspace(0, math.pi / 2, 6)), (0.30, np.linspace(math.pi / 2, 0, 6))) for w_ in ww]
            prisma(n, "Sandstein", R, W if vz < 0 else W[::-1], -0.05, 0.0)
        prisma(n, "Sandstein", R, [(m - 0.10, 2.72), (m + 0.10, 2.72), (m + 0.19, 3.32), (m - 0.19, 3.32)], -0.14, 0.0)
        for x0, x1 in ((2.03, 2.91), (4.97, 5.45), (8.93, 9.45), (11.52, 12.40)):       # Schneefang zwischen den Gauben
            for y in (0.12, 0.30):
                n.rohr("Gittergrau", [R.p(x0, T + y, -0.02), R.p(x1, T + y, -0.02)], 0.012, 3, enden=False)
            for x in np.arange(x0, x1, 0.11 if s == 0 else 0.33):
                n.rohr("Gittergrau", [R.p(x, T + 0.12, -0.02), R.p(x, T + 0.30, -0.02)], 0.010, 3, enden=False)
    loch = [(O, m - 1.4, m + 1.4, 1.2)] + [(O, x - b / 2 + 0.03, x + b / 2 - 0.03, 0.50) for x, b in ((3.94, 1.98), (10.49, 1.98), (xs[0], 1.26), (xs[5], 1.26))]
    return dict(traufe=T, dach="Schiefer", mansarde=False, dachloch=loch, rueckreihen=(0.6, 4.2, 7.8, 10.7), zutaten=[oben])


def segmentrahmen(h, s, f, xs, b, y0, y1, gw=0.17, schluss=0.32):
    """Gewände unter einem Segmentbogen: gebogener Sturz, Ohren am Kämpfer, Schlussstein. Die Öffnung selbst zeichnet h.front mit form="segment" """
    if s == 2:
        return
    n, R, k = h.netze[s], rahmen(h, f), 6 if s == 0 else 3
    a, q = b / 2, 0.13
    r = (a * a + q * q) / (2 * q)
    w = math.asin((a + gw) / (r + gw + 0.05))
    v = math.asin(a / r)
    for x in xs:
        P = lambda d, g: (x + d * math.sin(g), y1 - r + d * math.cos(g))        # noqa: E731
        for i in range(k):
            i0, i1, a0, a1 = v - 2 * v * i / k, v - 2 * v * (i + 1) / k, w - 2 * w * i / k, w - 2 * w * (i + 1) / k
            prisma(n, "Sandstein", R, [P(r, i0), P(r + gw + 0.05, a0), P(r + gw + 0.05, a1), P(r, i1)], -0.06, 0.0)
        o = P(r + gw + 0.05, w)[1]
        h.pilaster(s, *f, [(x + vz * (a + gw / 2) - gw / 2, x + vz * (a + gw / 2) + gw / 2, y0, o) for vz in (-1, 1)], vor_=0.06)
        h.pilaster(s, *f, [(x + vz * (a + gw + 0.035) - 0.035, x + vz * (a + gw + 0.035) + 0.035, *z) for vz in (-1, 1) for z in ((o - 0.32, o), (y0 - 0.14, y0 + 0.26))], vor_=0.06)
        prisma(n, "Sandstein", R, [(x - 0.09, y1 - 0.02), (x + 0.09, y1 - 0.02), (x + 0.14, y1 + schluss), (x - 0.14, y1 + schluss)], -0.11, 0.0)


def pennricher1(h):
    """Pennricher Straße 1, Ecke Burgkstraße: Klinkerbau mit abgeschrägter Ecke zwischen zwei Haubengiebeln, Gaststätte im Erdgeschoss.
    Foto PennricherStr1-DD.jpg (2013) von Nordosten, Maße aus der über drei Fronten zurückgerechneten Kamera (Fehler 3,4 Bildpunkte). Dachfenster und Schornstein nach dem Orthophoto 2025, das auch die Nordfront schräg zeigt.
    Ohne Schrift und Leuchten. ANNAHME: Hofseiten"""
    T, K = h.traufe, "KlinkerDunkel"
    O, E, N = h.ecke(1, -1)
    LO, LE, LN = (math.dist(*x) for x in (O, E, N))
    A = dict(sockel=1.16, stein="Sandstein", rahmen="Fensterdunkel", tuer="Fensterdunkel", teilung="T", b=0.70, oben=T, baender=[(3.80, 0.22, 0.16), (4.60, 0.18, 0.03), (11.62, 0.18, 0.035)], reihen=[
        dict(y=1.16, stoff="Quaderstein", br=0.21, fh=1.84, gewaende=None), dict(y=4.02, stoff=K, br=0.80, fh=1.85), dict(y=7.80, stoff=K, br=0.60, fh=1.85, form="segment", gw=0.015), dict(y=11.62, stoff=K, br=0.19, fh=1.55)])
    ger, co, cn = {1: dict(dach="gerade"), 3: dict(dach="gerade")}, LO - 1.62, 1.55
    oben3 = {3: dict(dach="gerade")}
    kopf = {0: dict(art="laden", ab=1.20, bis=3.27), 3: dict(form="segment", gw=0.015)}
    zwei = {1: dict(br=0.10, fh=2.48), 2: dict(br=0.05, fh=2.33)}
    xo = (4.42, 6.27, 8.03, 10.02, 12.20, 13.88)
    h.front(*O, {**A, "achsen": [e(1.50, b=0.62, je=zwei), e(2.45, b=0.62, je=zwei)] + [e(x, je=ger if i in (2, 3, 4) else oben3) for i, x in enumerate(xo)] + [e(co, b=0.86, je={**kopf, 0: {**kopf[0], "b": 1.66}})],
                 "felder": [(0.0, LO - 3.24, {}), (LO - 3.24, LO, {})], "frei": [(LO - 3.24, LO)]})
    tueren = {0: dict(art="tuer", b=0.92, ab=0.69, bis=3.28), 1: dict(br=0.08, fh=2.62), 2: dict(br=0.02, fh=2.43), 3: dict(form="segment", fh=1.67, gw=0.015)}
    h.front(*E, {**A, "achsen": [e(LE / 2, b=1.00, je=tueren)], "felder": [(0.0, LE, {0: "Putzcreme"})], "frei": [(0.0, LE)]})
    xn = (3.70, 5.46, 7.60)
    h.front(*N, {**A, "achsen": [e(cn, b=0.86, je={**kopf, 0: {**kopf[0], "b": 1.60}})] + [e(x, je={**ger, 0: dict(art="tuer", b=0.78, ab=0.71, bis=3.27)} if i == 0 else ger) for i, x in enumerate(xn)],
                 "felder": [(0.0, 3.14, {}), (3.14, LN, {})], "frei": [(0.0, 3.14)]})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, versetzt(O, 0.0, LO - 3.26), T)
        h.traufgesims(s, versetzt(N, 3.16, LN), T)
        # Bogenfenster
        segmentrahmen(h, s, O, xo, 0.70, 8.40, 10.25)
        segmentrahmen(h, s, O, (1.50, 2.45), 0.62, 7.85, 10.18)
        segmentrahmen(h, s, O, (co,), 0.86, 8.40, 10.25)
        segmentrahmen(h, s, O, (co,), 0.86, 11.81, 13.36)
        segmentrahmen(h, s, N, xn, 0.70, 8.40, 10.25)
        segmentrahmen(h, s, N, (cn,), 0.86, 8.40, 10.25)
        segmentrahmen(h, s, N, (cn,), 0.86, 11.81, 13.36)
        segmentrahmen(h, s, E, (LE / 2,), 1.00, 7.82, 10.25)
        segmentrahmen(h, s, E, (LE / 2,), 1.00, 11.81, 13.48)
        for f, l, c, stein in ((O, LO, co, (10.02,)), (N, LN, cn, (7.60,))):
            R = rahmen(h, f)
            # Fensterachse unter dem Giebel: Brüstungsfeld, Dreiecksverdachung, Steinfeld bis zur oberen Sohlbank
            giebelchen(h, s, f, c, 7.08, 0.92, 0.56)
            if s < 2:
                h.pilaster(s, *f, [(c - 0.72, c + 0.72, 7.10, 8.26)] + [(x - 0.62, x + 0.62, 4.02, 4.62) for x in (c, *stein)], vor_=0.035)
                h.pilaster(s, *f, [(x - 0.42, x + 0.42, 4.12, 4.52) for x in (c, *stein)], vor_=0.055)
                h.pilaster(s, *f, [(c - 0.82, c + 0.82, 8.26, 8.40)], vor_=0.14)
                h.pilaster(s, *f, [(0.0, l, 3.32, 3.80)], "Putzcreme", 0.012)
            # Haubengiebel
            vz = 1 if f is O else -1                 # Seite der Ecke
            u = lambda x: c + vz * x                 # noqa: E731
            dom = [(0.76 * math.cos(w), 2.18 + 0.78 * math.sin(w)) for w in np.linspace(0.12, math.pi - 0.12, 11 if s == 0 else 7)]
            k = [(-1.62, 0.52), (-1.38, 0.58), (-1.22, 1.02), (-1.02, 1.68), (-0.86, 2.18)] + dom[::-1] + [(0.86, 2.18), (1.00, 1.68), (1.18, 1.05), (1.34, 0.70), (1.62, 0.70)]
            k = sorted((u(a), b) for a, b in k)
            h.giebel(s, *f, k, K, first=(c, 2.62), tiefe=4.4, kante=0.20, unter=0.0)
            halb = [(c + 0.72 * math.cos(w), T + 2.16 + 0.74 * math.sin(w)) for w in np.linspace(0, math.pi, 11 if s == 0 else 7)]
            flaeche(n, "Sandstein", [R.p(x, y, -0.03) for x, y in halb], st(0.42, 0.0, 0.88), R.a)
            if s < 2:
                h.pilaster(s, *f, [(c - 0.84, c + 0.84, T + 2.04, T + 2.18)], vor_=0.13)
                h.pilaster(s, *f, [(c - 0.03, c + 0.03, T - 0.25, T + 0.80), (c - 0.14, c + 0.14, T + 0.46, T + 0.51)], "Eisengrau", 0.04)
                for a, y in ((-1.46, T + 0.50), (1.44 if vz > 0 else 1.40, T + 0.66)):       # Pfeiler auf Kragsteinen an beiden Giebelenden
                    x0, x1 = sorted((u(a - 0.16), u(a + 0.16)))
                    h.pilaster(s, *f, [(x0, x1, T - 0.78, y)], vor_=0.07)
                    h.pilaster(s, *f, [(x0 - 0.03, x1 + 0.03, T - 0.84, T - 0.76), (x0 - 0.05, x1 + 0.05, y - 0.08, y + 0.04)], vor_=0.13)
                    prisma(n, "Sandstein", R, [(x0 + 0.08, T - 1.00), (x1 - 0.08, T - 1.00), (x1, T - 0.84), (x0, T - 0.84)], -0.10, 0.0)
            if s == 0:                               # Muschel
                for w in np.linspace(0.25, math.pi - 0.25, 9):
                    n.rohr("Sandstein", [R.p(c + 0.12 * math.cos(w), T + 2.22 + 0.10 * math.sin(w), -0.04), R.p(c + 0.54 * math.cos(w), T + 2.20 + 0.56 * math.sin(w), -0.04)], 0.028, 3, enden=False)
        # Ecke: Steingebälk mit Traufe, Balkone mit Steinplatten, Stufen
        h.giebel(s, *E, [(0.0, 0.70), (LE, 0.70)], K, kante=0.05, unter=0.0)
        h.pilaster(s, *E, [(0.0, LE, T - 0.14, T + 0.18)], vor_=0.05)
        h.traufgesims(s, [auf_(O, LO - 0.22), E[0], E[1], auf_(N, 0.22)], T + 0.72, hoch=0.52, vor_=0.36, ende=0.10)
        m = LE / 2
        if s < 2:
            h.pilaster(s, *E, [(m - 0.95, m + 0.95, 6.97, 7.50)], vor_=0.03)
        for y in (4.00, 7.78):
            balkon_(h, s, E, m, y, b=2.86, t=0.95)
            balkon_(h, s, O, 1.97, y, b=2.50, t=0.92)
        freitreppe(h, s, E, m, 1.95, 0.67, 3, 0.30, False)
        freitreppe(h, s, N, 3.70, 1.25, 0.69, 2, 0.30, False)
        fallrohre(h, s, O, (0.06, LO - 3.34), T)
        fallrohre(h, s, E, (LE - 0.10,), T + 0.72)
        fallrohre(h, s, N, (3.04,), T)
        dachfenster(h, s, O, T, 0.62, [(x, 1.6) for x in (1.8, 6.9, 9.2, 13.4)])
        schornstein(h, s, O, 5.5, 6.0, T + 2.5, T + 5.0, b=1.1, t=0.55, stoff="Schiefer")
    return dict(traufe=T, dach="Schiefer", rueckreihen=(1.0, 4.4, 8.0, 11.3), zutaten=[oben])


BURGKSTRASSE = {"IEWw": (["IEWw"], "408_5654", burgk26), "G2xW": (["G2xW"], "408_5656", burgk39), "Ej1L": (["Ej1L"], "408_5654", burgk19), "Grjp": (["Grjp"], "408_5654", burgk29)}
