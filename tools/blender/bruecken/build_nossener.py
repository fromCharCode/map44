"""Nossener Brücke Dresden: Hochstraße von 1964 bis 1967 zwischen Ebertplatz und Nürnberger Straße, Stand Baubeginn Juni 2026.

Zwei Modelle aus einem Skript: „haupt“ (Rahmen über der Fabrikstraße, Balkenbrücke im Kraftwerksgelände, Stahlbrücke über den
Gleisen, dazwischen Dammstücke mit Sandsteinmauern) und „zwickauer“ (Rahmen über der Zwickauer Straße mit den Rampen).
Ränder und Höhen stammen aus der Kartendatei, die Bauteile aus Fotos und Luftbild; Belege und Annahmen in docs/bruecken_stadt.md.

Die Kartendatei führt den Verkehr beider Richtungen auf der Südfahrbahn, wie seit Juni 2026 in der ersten Bauphase. Die
Nordfahrbahn liegt deshalb leer hinter der Mittelwand und ist an allen vier Enden der beiden Modelle abgesperrt.

Aufruf: blender -b -P build_nossener.py -- <ausgabe.glb> haupt|zwickauer [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abschnitte
import absperrung
import bemalung as bm
import kit
import balken as bk
from kit import Curve, Kit, Line, V, unit, C_SIDE, C_PIER, C_SOFFIT, C_KAPPE, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "nossener.glb"
HAUPT = len(kit.args()) < 2 or kit.args()[1] != "zwickauer"
up = V(0, 0, 1)
UP = 0.15                              # Bordhöhe der Kartendatei
FL = 3.0                               # Geländerfeld
AUS = 2.2                              # Auskragung der Kappe vor Rahmenwand und Außensteg
MAUER = 0.30                           # Überstand der Kappe vor den Sandsteinmauern

# ------------------------------------------------------------------------------------------------ Lage
# Station, dann je Quer- und Höhenlage: Außenrand Nord, Bord Nord und Bord Süd der befahrenen Fahrbahn, Außenrand Süd
if HAUPT:
    ORIGIN, AXIS = (-1415.0, 1111.0), (0.8355, 0.5494)
    TAB = [(-194, -36.4, 13.95, -2.6, 13.68, 14.2, 13.60, 16.8, 13.745), (-186, -35.39, 14.002, -2.14, 13.732, 13.80, 13.671, 16.34, 13.814), (-178, -34.39, 14.061, -1.69, 13.791, 13.16, 13.739, 15.57, 13.880),
           (-170, -33.39, 14.119, -1.23, 13.850, 12.51, 13.801, 14.75, 13.942), (-162, -32.40, 14.177, -0.13, 13.907, 10.52, 13.868, 13.93, 14.004), (-154, -31.39, 14.234, -0.63, 13.970, 8.44, 13.935, 13.11, 14.067),
           (-146, -30.37, 14.289, -2.41, 14.034, 6.92, 13.999, 12.31, 14.128), (-138, -29.34, 14.341, -4.60, 14.099, 7.59, 14.053, 11.58, 14.188), (-130, -28.37, 14.392, -5.36, 14.158, 7.42, 14.110, 10.85, 14.247),
           (-122, -27.55, 14.445, -5.97, 14.216, 6.82, 14.169, 10.12, 14.306), (-114, -26.73, 14.497, -6.57, 14.274, 6.21, 14.227, 9.39, 14.365), (-106, -25.91, 14.547, -5.85, 14.323, 4.82, 14.286, 8.66, 14.421),
           (-98, -25.10, 14.597, -5.34, 14.374, 4.16, 14.341, 7.94, 14.477), (-90, -24.28, 14.647, -5.39, 14.426, 4.11, 14.394, 7.22, 14.533), (-82, -23.52, 14.697, -5.43, 14.479, 4.07, 14.446, 6.76, 14.586),
           (-74, -23.08, 14.746, -5.48, 14.531, 4.02, 14.497, 6.29, 14.639), (-66, -22.65, 14.795, -5.53, 14.584, 3.97, 14.549, 5.82, 14.692), (-58, -22.21, 14.844, -5.57, 14.636, 3.93, 14.600, 5.36, 14.744),
           (-50, -21.78, 14.893, -5.62, 14.688, 3.88, 14.651, 4.89, 14.797), (-42, -21.34, 14.939, -5.67, 14.736, 3.83, 14.701, 5.12, 14.846), (-34, -20.91, 14.984, -5.72, 14.782, 3.78, 14.748, 5.40, 14.891),
           (-26, -20.47, 15.029, -5.66, 14.829, 3.84, 14.794, 5.68, 14.937), (-18, -20.03, 15.074, -5.46, 14.874, 4.04, 14.840, 5.95, 14.982), (-10, -19.62, 15.121, -5.27, 14.920, 4.24, 14.885, 6.23, 15.028),
           (-2, -19.28, 15.165, -5.37, 14.963, 4.13, 14.928, 6.77, 15.067), (6, -18.95, 15.207, -5.34, 15.005, 4.16, 14.969, 7.42, 15.106), (14, -18.61, 15.249, -5.20, 15.047, 4.30, 15.010, 8.08, 15.145),
           (22, -18.28, 15.291, -5.30, 15.090, 4.20, 15.052, 8.73, 15.184), (30, -18.03, 15.326, -5.34, 15.129, 4.17, 15.094, 9.25, 15.225), (38, -17.79, 15.366, -5.07, 15.166, 4.43, 15.131, 9.58, 15.263),
           (46, -17.54, 15.406, -4.80, 15.203, 4.70, 15.170, 9.91, 15.302), (54, -17.29, 15.446, -4.54, 15.241, 4.97, 15.208, 10.23, 15.340), (62, -17.05, 15.475, -4.27, 15.282, 5.24, 15.246, 10.46, 15.374),
           (70, -16.58, 15.514, -4.00, 15.320, 5.51, 15.278, 10.62, 15.407), (78, -16.07, 15.546, -3.73, 15.351, 5.78, 15.310, 11.17, 15.440), (86, -15.56, 15.579, -3.23, 15.382, 6.29, 15.341, 11.71, 15.473),
           (94, -15.05, 15.611, -2.73, 15.413, 6.79, 15.374, 12.26, 15.506), (102, -14.53, 15.644, -2.23, 15.443, 7.29, 15.407, 12.80, 15.539), (110, -13.94, 15.675, -1.72, 15.474, 7.80, 15.440, 13.37, 15.573),
           (118, -12.96, 15.703, -1.22, 15.503, 8.30, 15.473, 14.23, 15.602), (126, -11.98, 15.729, -0.35, 15.532, 9.26, 15.501, 15.10, 15.627), (134, -11.01, 15.755, 0.89, 15.558, 10.50, 15.524, 15.96, 15.652),
           (142, -10.03, 15.782, 1.92, 15.586, 11.48, 15.548, 16.83, 15.677), (150, -9.05, 15.802, 2.85, 15.611, 12.41, 15.573, 17.70, 15.702), (158, -8.05, 15.826, 3.83, 15.634, 13.41, 15.598, 18.57, 15.727),
           (166, -7.06, 15.850, 4.97, 15.657, 14.17, 15.623, 19.44, 15.752), (174, -6.07, 15.874, 6.05, 15.680, 15.05, 15.648, 20.30, 15.777)]
    KNL = [(-194, -19.9), (-183, -19.5), (-136, -18.3), (-65, -16.5), (-10, -14.2), (17, -13.0), (45, -12.2), (83, -10.5), (125, -7.5), (145, -5.0), (172, -1.9)]
    U0, U1 = -188.0, 169.9             # Enden des alten Decks, schräg geschnitten
    SKEW = Line([(-188, 0.088), (-176, 0.0), (150, 0.0), (169.9, -0.23)])
    GRUND = 8.4
    SUED_BIS = 1e9
else:
    ORIGIN, AXIS = (-1185.0, 1327.0), (0.594, 0.804)
    R0 = Line([(36.4, 16.88), (77.9, 17.80), (93.7, 18.10), (111.5, 18.30), (122.0, 18.45)])            # Fahrbahnhöhe der Kartendatei
    TAB = [(s, n, 17.03, a, 16.88, b, 16.88, c, 17.03) for s, n, a, b, c in
           ((-48, -17.0, -4.67, 4.8, 9.5), (-38, -17.04, -4.65, 4.85, 9.35), (-22, -17.17, -4.56, 4.94, 9.08), (-6, -17.30, -4.58, 4.92, 8.82), (2, -17.17, -4.59, 4.91, 8.91), (18, -16.87, -4.61, 4.89, 9.40), (34, -16.62, -4.63, 4.87, 9.89))]
    TAB += [(s, n, R0(s) + 0.16, a, R0(s) + 0.01, 4.87, R0(s), 9.95, R0(s) + 0.15) for s, n, a in
            ((40, -16.6, -4.65), (50, -16.65, -4.65), (60, -16.7, -4.65), (70, -16.95, -4.65), (80, -17.3, -4.7), (90, -18.0, -4.9), (100, -18.9, -5.2), (112, -20.0, -5.6), (122, -20.05, -5.6))]
    KNL = [(-48, -12.3), (45, -12.4), (75, -13.3), (100, -14.2), (112, -15.2), (122, -15.3)]
    # Ostende schräg: Die Ebene, an die die Nordhälfte anschließt, beginnt in der Karte an der Mittelwand bei s = 111, am Rand erst bei 120
    U0, U1 = -42.7, 108.62
    SKEW = Line([(-42.7, 0.20), (-34, 0.0), (98, 0.0), (108.62, -0.619)])
    GRUND = 8.6
    SUED_BIS = 35.2                    # ab hier trägt der Damm die Südfahrbahn, die Kartendatei hat nur die Nordhälfte nicht

C = [Line([(r[0], r[i]) for r in TAB]) for i in range(1, 9)]
TN, YN, F0, Y0, F1, Y1, TS, YS = C
KN = Line(KNL)
# Mittelwand: Südfuß auf der Bordlinie der Kartendatei. Im Westen springt diese Linie bis auf 1,4 m an die Streifenmitte heran, dort
# läuft die Wand weiter nördlich über die gesperrte Fahrbahn. Die Kurve hat zwischen zwei Betonteilen höchstens 3 Grad Knick.
WAND = {-194: -2.6, -186: -2.45, -178: -2.35, -170: -2.35, -162: -2.5, -154: -2.95, -146: -3.75, -138: -4.75, -130: -5.6, -122: -6.2,
        -114: -6.6, -106: -6.5, -98: -6.1, -90: -5.7, -82: -5.5} if HAUPT else {}
WF = Curve([(r[0], WAND.get(r[0], r[3])) for r in TAB]) if HAUPT else F0
MB = lambda s: WF(s) - 0.31


def edge(sg, s):
    return TN(s) if sg < 0 else TS(s)


class Boden:
    """Höhenraster der Kartendatei, für den Anschluss der Nordhälfte ohne Stufe"""

    def __init__(self, kachel="408_5654"):
        self.h = np.memmap(os.path.join(bk.DATA, "tiles", kachel, "terrain.f32"), np.float32, "r", shape=(2000, 2000))
        e, n = map(int, kachel.split("_"))
        self.x, self.z = e * 1000 - 411000, 5656200 - (n * 1000 + 2000)

    def __call__(self, s, t):
        c = ORIGIN[0] + AXIS[0] * s - AXIS[1] * t - self.x - .5
        r = ORIGIN[1] + AXIS[1] * s + AXIS[0] * t - self.z - .5
        i, j = int(math.floor(r)), int(math.floor(c))
        u, v = c - j, r - i
        q = self.h[i:i + 2, j:j + 2]
        return float((q[0, 0] * (1 - u) + q[0, 1] * u) * (1 - v) + (q[1, 0] * (1 - u) + q[1, 1] * u) * v)


BODEN = None if HAUPT else Boden()


def anschluss(s, t, y):
    """Nordhälfte östlich der Zwickauer Straße: auf den letzten Metern Höhe, Bord und Quergefälle in das Gelände überführen"""
    if HAUPT or s < 98.0 or t > MB(s) + .4:
        return y
    ende = U1 + SKEW(U1) * t
    w = kit.smoothstep(ende - 10.0, ende, s)
    return y if w <= 0 else y * (1 - w) + (BODEN(s, t) + .012) * w


def walk(s, t):
    return anschluss(s, t, _walk(s, t))


def road(s, t):
    return anschluss(s, t, _road(s, t))


def _walk(s, t):
    """Höhe der Gehwegebene; nördlich der Mittelwand liegt auch die Fahrbahn an ihrer inneren Kante auf dieser Höhe"""
    if t <= F0(s):
        f = (t - TN(s)) / (F0(s) - TN(s))
        return YN(s) + (Y0(s) + UP - YN(s)) * f
    if t >= F1(s):
        f = (t - F1(s)) / max(TS(s) - F1(s), 1e-6)
        return Y1(s) + UP + (YS(s) - Y1(s) - UP) * f
    return Y0(s) + (Y1(s) - Y0(s)) * (t - F0(s)) / (F1(s) - F0(s)) + UP


def _road(s, t):
    """Fahrbahnhöhe: Süd genau das alte Deck, Nord mit Quergefälle zum Nordbord (12 cm Anschlag)"""
    if t > MB(s):
        return Y0(s) + (Y1(s) - Y0(s)) * (t - F0(s)) / (F1(s) - F0(s))
    return _walk(s, t) - 0.12 * (MB(s) - t) / (MB(s) - KN(s))


def at(u, f):
    """Schnitt der Linie f mit der (an den Enden schrägen) Station u"""
    s = u
    for _ in range(5):
        t = f(s)
        s = u + SKEW(u) * t
    return s, t


k = Kit(60.0)
kol = Kit(100000.0)
qk = lambda *p: kol.quad("kollision", *p, uv=[(0, 0)] * 4)


# ------------------------------------------------------------------------------------------------ Deck
def strip(mat, st, fa, fb, y, n=1, uvt=None, **kw):
    """waagerechter Streifen zwischen den Linien fa und fb auf der Höhe y(s, t)"""
    kw.setdefault("kind", C_KAPPE)
    for u0, u1 in zip(st[:-1], st[1:]):
        for i in range(n):
            g = [lambda s, h=h: fa(s) + (fb(s) - fa(s)) * h for h in (i / n, (i + 1) / n)]
            P = [at(u0, g[0]), at(u1, g[0]), at(u1, g[1]), at(u0, g[1])]
            m = mat((u0 + u1) / 2) if callable(mat) else mat
            if m:
                k.quad(m, *[V(s, t, y(s, t)) for s, t in P], up, [(s, t - uvt(s) if uvt else t) for s, t in P], **kw)


def off(f, d):
    return lambda s: f(s) + d


def bord(st, f, sg, unten, oben, kopf=0.18):
    """Bordstein aus Granit: Ansicht, Fase, Kopf; sg zeigt von der Fahrbahn weg"""
    for u0, u1 in zip(st[:-1], st[1:]):
        a, b = at(u0, f), at(u1, f)
        c, d = at(u0, off(f, sg * .02)), at(u1, off(f, sg * .02))
        e, h = at(u0, off(f, sg * kopf)), at(u1, off(f, sg * kopf))
        lo, hi = (lambda p, z=0: V(p[0], p[1], unten(*p) + z)), (lambda p, z=0: V(p[0], p[1], oben(*p) + z))
        k.quad("bord", lo(a, -.05), lo(b, -.05), hi(b, -.02), hi(a, -.02), V(0, -sg, 0), [(a[0], 0), (b[0], 0), (b[0], .18), (a[0], .18)])
        k.quad("bord", hi(a, -.02), hi(b, -.02), hi(d), hi(c), unit(V(0, -sg, 1)), [(a[0], .18), (b[0], .18), (b[0], .21), (a[0], .21)])
        k.quad("bord", hi(c), hi(d), hi(h), hi(e), up, [(a[0], .21), (b[0], .21), (b[0], .39), (a[0], .39)])


def kappe(st, sg):
    """Betonkappe: Ansicht 42 cm, Tropfnase, Rücksprung zur Kragplatte (Fotos Fabrikstraße)"""
    prof = [(-.38, .0), (-.03, .004), (0, -.025), (0, -.42), (-.05, -.45), (-.24, -.45), (-.24, -.40)]
    secs = []
    for u in st:
        s, t = at(u, lambda s: edge(sg, s))
        secs.append([V(s, t + sg * a, walk(s, t) + h) for a, h in prof])
    kinds = [C_KAPPE, C_KAPPE, C_SIDE, C_SIDE, C_SOFFIT, C_SIDE]
    k.sweep("kappe", secs, C_SIDE, closed=False, u=[p[0][0] for p in secs], flip=sg, top=[p[1][2] for p in secs], kinds=kinds)
    for p, e in ((secs[0], -1), (secs[-1], 1)):                         # Stirnen
        q = [p[i] for i in (0, 1, 2, 3, 4, 5)]
        k.poly("kappe", q, V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=p[0][2])
    for u0, u1 in zip(st[:-1], st[1:]):
        a, b = at(u0, lambda s: edge(sg, s) - sg * .06), at(u1, lambda s: edge(sg, s) - sg * .06)
        qk(V(*a, walk(*a) - .45), V(*b, walk(*b) - .45), V(*b, walk(*b) + 1.1), V(*a, walk(*a) + 1.1))


def mittelwand(st):
    """Betonschutzwand 0,81 m; ihr Fuß verdeckt den Höhenunterschied der beiden Fahrbahnen"""
    prof = [(-.31, -.1), (-.31, .08), (-.17, .30), (-.11, .81), (.11, .81), (.17, .30), (.31, .08), (.31, -.1)]
    secs, dk = [], []
    for u in st:
        s, t = at(u, MB)
        y = _road(s, t + .01)
        secs.append([V(s, t + a, y + h + (UP if a < 0 and h < .5 else 0)) for a, h in prof])
        dk.append(V(s, t, y))
    k.sweep("mittelkappe", secs, C_SIDE, closed=True, u=[p[0] for p in dk], top=[p[2] + .81 for p in dk], base=[p[2] for p in dk])
    for a, b in zip(dk[:-1], dk[1:]):
        for sg in (-1, 1):
            qk(a + V(0, sg * .24, 0), b + V(0, sg * .24, 0), b + V(0, sg * .12, .81), a + V(0, sg * .12, .81))


def fuge(c, m, t0=None, t1=None):
    """Fahrbahnübergang entlang s = c + m t: Stahlleisten auf Gehweg und Fahrbahnen"""
    solve = lambda f: fix(f, c, m)
    n = [solve(off(TN, .38)), solve(off(KN, -.02)), solve(off(KN, .02)), solve(off(MB, -.33)), solve(F0), solve(off(F1, -.02)), solve(off(F1, .02)), solve(off(TS, -.38))]
    for i, y in ((0, walk), (2, road), (4, road), (6, walk)):
        a, b = n[i], n[i + 1]
        if (t0 is not None and b[1] < t0) or (t1 is not None and a[1] > t1):
            continue
        p, q = V(*a, y(*a) + .006), V(*b, y(*b) + .006)
        d = unit(q - p)
        w = unit(np.cross(d, up))
        for e in (-.11, -.04, .04, .11):
            k.box("fugenstahl", (p + q) / 2 + w * e, (q - p) / 2, w * .016, up * .006, S_RAIL)
        k.box("gummi", (p + q) / 2 - up * .006, (q - p) / 2, w * .13, up * .008)


def fix(f, c, m):
    s = c
    for _ in range(8):
        t = f(s)
        s = c + m * t
    return s, t


def deck(st, sued=True, fein=1):
    platten = lambda u: "gehweg_alt" if any(a < u < b for a, b in PLATTEN) else "gehweg_asphalt"
    strip(platten, st, off(TN, .36), off(KN, -1.95), walk, 2 * fein, uvt=TN)
    strip("radweg", st, off(KN, -1.95), off(KN, -.18), walk, fein)
    bord(st, KN, -1, road, walk)
    strip("asphalt_alt", st, KN, off(MB, -.30), road, 2 * fein)
    if sued:
        strip(lambda u: "asphalt" if FRISCH[0] > u or FRISCH[1] < u < FRISCH[2] else "asphalt_alt", st, off(MB, .30), F1, road, 3)
        bord(st, F1, 1, road, walk)
        strip(lambda u: "radweg" if any(a < u < b for a, b in ROT) else platten(u), st, off(F1, .18), lambda s: F1(s) + min(1.9, .6 * (TS(s) - F1(s))), walk)
        strip(platten, st, lambda s: F1(s) + min(1.9, .6 * (TS(s) - F1(s))), off(TS, -.36), walk)
    for u0, u1 in zip(st[:-1], st[1:]):
        L = [(TN, KN, walk), (KN, MB, road)] + ([(MB, F1, road), (F1, TS, walk)] if sued else [])
        for f, g, y in L:
            for i in range(fein):
                a, b = [lambda s, h=h: f(s) + .01 + (g(s) - f(s) - .02) * h for h in (i / fein, (i + 1) / fein)]
                qk(*[V(*p, y(*p)) for p in (at(u0, a), at(u1, a), at(u1, b), at(u0, b))])


def linie(st, f, w, dash=None, mat="markierung"):
    """Markierung auf der Nordfahrbahn (die Südfahrbahn markiert das Spiel selbst)"""
    a = st[0]
    while a < st[-1] - .5:
        b = min(a + (dash[0] if dash else 4.0), st[-1])
        P = [(s, f(s) + e) for s, e in ((a, -w / 2), (b, -w / 2), (b, w / 2), (a, w / 2))]
        k.quad(mat, *[V(s, t, road(s, t) + .010) for s, t in P], up, [(s, t) for s, t in P])
        a = b + (dash[1] if dash else 0.0)


# ------------------------------------------------------------------------------------------------ Mauern
def mauer(pts, y0, y1, n, mat="bossen", ecke=(False, False)):
    """Sandsteinmauer entlang des Linienzugs pts [(s, t)], Oberkante y1(s, t); ecke: glatte Eckquader am Anfang oder Ende"""
    u = 0.0
    n = unit(V(*n, 0))
    for (a, b) in zip(pts[:-1], pts[1:]):
        L = math.dist(a, b)
        m = max(int(L / 8), 1)
        for i in range(m):
            p, q = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in (i / m, (i + 1) / m)]
            w = L / m
            k.quad(mat, V(*p, y0), V(*q, y0), V(*q, y1(*q)), V(*p, y1(*p)), n, [(u, y0), (u + w, y0), (u + w, y1(*q)), (u, y1(*p))], kind=C_SIDE, width=0.0, top=y1(*p), base=GRUND)
            u += w
        qk(V(*a, y0), V(*b, y0), V(*b, y1(*b)), V(*a, y1(*a)))
    if k.grob:
        return
    for on, p, q in ((ecke[0], pts[0], pts[1]), (ecke[1], pts[-1], pts[-2])):
        if on:
            d = unit(V(q[0] - p[0], q[1] - p[1], 0))
            y, i = GRUND - .3, 0
            while y < y1(*p) - .02:
                h = min((.46, .38, .52)[i % 3], y1(*p) - y)
                w = (.95, .58)[i % 2]
                c = V(*p, 0) + n * .018
                k.quad("quader", c + up * (y + .008), c + d * w + up * (y + .008), c + d * w + up * (y + h - .008), c + up * (y + h - .008), n, [(0, y), (w, y), (w, y + h), (0, y + h)],
                       kind=C_SIDE, width=h, top=y1(*p), base=GRUND)
                for e, z in ((1, y + h - .008), (-1, y + .008)):
                    k.quad("quader", c - n * .02 + up * z, c + d * w - n * .02 + up * z, c + d * w + up * z, c + up * z, up * e, [(0, 0), (w, 0), (w, .02), (0, .02)], kind=C_SIDE, width=.02)
                y += h
                i += 1


def rand(sg, a, b, d=MAUER, step=6.0):
    """Linienzug unter der Kappe von Station a bis b"""
    n = max(int(abs(b - a) / step), 1)
    return [(s, edge(sg, s) - sg * d) for s in np.linspace(a, b, n + 1)]


kante = lambda s, t: walk(s, t) - .44


# ------------------------------------------------------------------------------------------------ Rahmen
def rahmen(c, m, profil, xo, g, nische=None, anstrich=0.0):
    """Betonrahmen: Achse s = c + m t, Öffnung profil [(x, h)] vom linken Fuß bis zum rechten, halbe Außenlänge xo.
    Rückgabe: Punkt (x, y) der Ansicht auf Seite sg"""
    def P(x, y, sg, tief=0.0):
        s = c + x
        for _ in range(8):
            t = edge(sg, s) - sg * (AUS + tief)
            s = c + m * t + x
        return V(s, t, y)
    wurzel = lambda x, sg: (lambda p: walk(p[0], p[1]) - .74)(P(x, 0, sg))

    def flaeche(mat, pts, sg, tief=0.0):
        q = [P(x, y, sg, tief) for x, y in pts]
        n = V(0, sg, 0)
        for tr in kit._ears(q, n):
            k.tri(mat, tr, n, [(p[0], p[2]) for p in tr], kind=C_SIDE, top=wurzel(0, sg), base=g)
    N = len(profil)
    mitte = [i for i in range(N) if abs(profil[i][0]) <= xo - 3.6]
    i0, i1 = mitte[0], mitte[-1]
    for sg in (-1, 1):
        # Balken über der Öffnung
        for i in range(i0, i1):
            (x0, h0), (x1, h1) = profil[i], profil[i + 1]
            q = [P(x0, g + h0, sg), P(x1, g + h1, sg), P(x1, wurzel(x1, sg), sg), P(x0, wurzel(x0, sg), sg)]
            k.quad("rahmen", *q, V(0, sg, 0), [(p[0], p[2]) for p in q], kind=C_SIDE, top=q[3][2], base=g)
        for e in (-1, 1):
            bein = [(x * -e, h) for x, h in profil[:i0 + 1]]
            xt = bein[-1][0]
            W = lambda x: wurzel(x, sg) - g
            if nische is None:
                L = [(e * -xo * -1, -1.0)] + [(bein[0][0], -1.0)] + bein + [(xt, W(xt)), (e * xo, W(e * xo))]
                flaeche("rahmen", [(x, g + h) for x, h in L], sg)
            else:
                M = [(e * x, h) for x, h in nische["rand"]]
                xs, xk = M[0][0], M[nische["schlitz"]][0]
                j = nische["schlitz"]
                A = [(xs, -1.0), (bein[0][0], -1.0)] + bein + [(xt, W(xt)), (xk, W(xk))] + M[j:] + [M[0]]
                B = [(e * xo, -1.0), (xs, -1.0)] + M[:j + 1] + [(xk, W(xk)), (e * xo, W(e * xo))]
                for L in (A, B):
                    flaeche("rahmen", [(x, g + h) for x, h in L], sg)
                flaeche("rahmen", [(x, g + h) for x, h in M], sg, nische["tief"])
                cx, cy = sum(p[0] for p in M) / len(M), sum(p[1] for p in M) / len(M)
                for (x0, h0), (x1, h1) in zip(M, M[1:] + M[:1]):
                    a, b = P(x0, g + h0, sg), P(x1, g + h1, sg)
                    a1, b1 = P(x0, g + h0, sg, nische["tief"]), P(x1, g + h1, sg, nische["tief"])
                    n = unit(np.cross(b - a, V(0, 1, 0)))
                    n = n if n @ (P(cx, g + cy, sg) - (a + b) / 2) > 0 else -n
                    k.quad("rahmen", a, b, b1, a1, n, kind=C_SIDE, top=g + 6, base=g)
            if anstrich > 0:                       # heller Schutzanstrich im unteren Bereich
                w = abs(bein[0][0])
                q = [P(e * w, g - .3, sg, -.012), P(e * xo, g - .3, sg, -.012), P(e * xo, g + anstrich, sg, -.012), P(e * w, g + anstrich, sg, -.012)]
                k.quad("anstrich", *q, V(0, sg, 0), [(p[0], p[2]) for p in q], kind=C_SIDE, top=g + 6, base=g)
    # Laibung und Untersicht
    pts = [(profil[0][0], -1.0)] + list(profil) + [(profil[-1][0], -1.0)]
    nt, laenge = 8, 0.0
    for (x0, h0), (x1, h1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, h1 - h0)
        n = unit(V(-(h1 - h0), 0, x1 - x0))
        n = n if n @ V(-(x0 + x1) / 2, 0, 2.5 - (h0 + h1) / 2) > 0 else -n
        flach = abs(x1 - x0) > 2 * abs(h1 - h0)
        a0, a1, b0, b1 = P(x0, g + h0, -1), P(x0, g + h0, 1), P(x1, g + h1, -1), P(x1, g + h1, 1)
        for j in range(nt):
            f, h = j / nt, (j + 1) / nt
            q = [a0 + (a1 - a0) * f, a0 + (a1 - a0) * h, b0 + (b1 - b0) * h, b0 + (b1 - b0) * f]
            k.quad("rahmen_brett" if flach else "rahmen", *q, n, [(q[0][1], laenge), (q[1][1], laenge), (q[2][1], laenge + L), (q[3][1], laenge + L)], kind=C_SOFFIT if flach else C_SIDE,
                   width=3.0, top=g + 6, base=g)
            if anstrich > 0 and min(h0, h1) < 1.0 < max(h0, h1):
                z = [V(q[i][0], q[i][1], g + w) + n * .012 for i, w in ((0, -.3), (1, -.3), (1, anstrich), (0, anstrich))]
                k.quad("anstrich", *z, n, [(p[1], p[2]) for p in z], kind=C_SIDE, top=g + 6, base=g)
        qk(a0, a1, b1, b0)
        laenge += L
    # Fuge zwischen den beiden Überbauten: dunkler Schlitz in der Untersicht
    for (x0, h0), (x1, h1) in zip(profil[i0:i1], profil[i0 + 1:i1 + 1]):
        tm = lambda x, h: (P(x, g + h, -1) + P(x, g + h, 1)) / 2 - up * .006
        a, b = tm(x0, h0), tm(x1, h1)
        k.quad("dunkel", a - V(0, .28, 0), b - V(0, .28, 0), b + V(0, .28, 0), a + V(0, .28, 0), -up, kind=C_SOFFIT)
    # Kragplatte von der Rahmenwand zur Kappe
    X = np.linspace(-xo, xo, 9)
    for sg in (-1, 1):
        for x0, x1 in zip(X[:-1], X[1:]):
            q = [P(x0, wurzel(x0, sg), sg), P(x1, wurzel(x1, sg), sg)]
            r = [V(p[0], p[1] + sg * (AUS - .22), walk(p[0], p[1]) - .43) for p in q]
            k.quad("rahmen", q[0], q[1], r[1], r[0], unit(V(0, sg * .15, -1)), [(q[0][0], 0), (q[1][0], 0), (q[1][0], 2), (q[0][0], 2)], kind=C_SOFFIT, width=2.0)
        for e in (-1, 1):                          # vortretende Mauer neben dem Rahmen: glatte Quader, genau an der Rahmenkante, sonst bleibt ein Schlitz
            a = P(e * xo, 0, sg)
            b = fix(lambda s: edge(sg, s) - sg * MAUER, c + e * xo, m)
            mauer([(a[0], a[1]), b], g - 1.2, kante, (-e, 0), "quader")
    return P


# ------------------------------------------------------------------------------------------------ Treppen
def zug(pts, seite, abstand=0.2):
    """Stabgeländer entlang der Trittlinie pts"""
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        L = math.hypot(*(b - a)[:2])
        ax = (b - a) / 2
        k.box("gelaender", (a + b) / 2 + up * 1.0, ax, seite * .045, up * .02, S_RAIL)
        k.box("gelaender", (a + b) / 2 + up * .12, ax, seite * .012, up * .016, S_RAIL)
        h = unit(V(ax[0], ax[1], 0))
        n = max(int(round(L / 2.4)), 1)
        for j in range(min(i, 1), n + 1):          # Am Knick steht der Pfosten schon, doppelte Flächen verwirft die Ausgabe
            k.box("gelaender", a + (b - a) * j / n + up * .46, h * .025, seite * .025, up * .56, S_RAIL)
        n = max(int(round(L / abstand)), 1)
        for j in range(n):
            k.box("gelaender", a + (b - a) * (j + .5) / n + up * .55, h * .006, seite * .02, up * .43, S_RAIL)


def treppe(sg, s0, g, s1, laeufe=2, stufe=.14, podest=1.5, breit=3.0):
    """Freitreppe neben der Mauer: Antritt s0 auf Geländehöhe g, Austritt s1 auf Gehweghöhe, Steigung rund stufe"""
    e = 1 if s1 > s0 else -1
    yo = walk(s1, edge(sg, s1))
    n = int(round((yo - g) / stufe))
    rise = (yo - g) / n
    run = (abs(s1 - s0) - podest * (laeufe - 1)) / n
    innen = lambda s: edge(sg, s) - sg * MAUER + sg * .02
    X = lambda x, w, y: V(s0 + e * x, innen(s0 + e * x) + sg * w, y)
    line, x, i = [], 0.0, 0
    for l in range(laeufe):
        m = n * (l + 1) // laeufe - n * l // laeufe
        line.append((x, g + rise * i))
        for j in range(m):
            y = g + rise * i
            x2 = x + run + (podest if j == m - 1 and l < laeufe - 1 else 0)
            k.quad("stufe", X(x, 0, y), X(x, breit, y), X(x, breit, y + rise), X(x, 0, y + rise), V(-e, 0, 0), [(0, y), (breit, y), (breit, y + rise), (0, y + rise)], kind=C_SIDE, width=breit, top=y + rise, base=y)
            if not k.grob:                          # vorstehende Trittkante
                k.quad("stufe", X(x - .025, 0, y + rise - .05), X(x - .025, breit, y + rise - .05), X(x - .025, breit, y + rise), X(x - .025, 0, y + rise), V(-e, 0, 0), [(0, 0), (breit, 0), (breit, .05), (0, .05)], kind=C_SIDE, width=breit)
            k.quad("stufe", X(x - .025, 0, y + rise), X(x2, 0, y + rise), X(x2, breit, y + rise), X(x - .025, breit, y + rise), up, [(x, 0), (x2, 0), (x2, breit), (x, breit)], kind=C_KAPPE, width=breit)
            x, i = x2, i + 1
        line.append((x - (podest if l < laeufe - 1 else 0), g + rise * i))
    # Podest am Austritt bis zum Gehweg
    q = [X(x, -.1 - MAUER, yo - .004), X(x + 2.4, -.1 - MAUER, yo - .004), X(x + 2.4, breit, yo - .004), X(x, breit, yo - .004)]
    k.quad("gehweg_alt", *q, up, [(p[0], p[1]) for p in q], kind=C_KAPPE)
    # Wange mit Abdeckung an der freien Seite
    a = [X(x_, breit, y) for x_, y in line]
    for p, q in zip(a[:-1], a[1:]):
        for w, nn in ((.28, sg), (0.0, -sg)):
            z = [V(p[0], p[1] + sg * w, g - 1.5), V(q[0], q[1] + sg * w, g - 1.5), V(q[0], q[1] + sg * w, q[2] + .24), V(p[0], p[1] + sg * w, p[2] + .24)]
            if w == 0.0:
                z[0][2], z[1][2] = p[2] - .02, q[2] - .02
            k.quad("bossen" if w else "stufe", *z, V(0, nn, 0), [(v[0], v[2]) for v in z], kind=C_SIDE, width=0.0, top=p[2] + .2, base=g)
        k.beam("stufe", p + V(0, sg * .14, .28), q + V(0, sg * .14, .28), .36, .08, side=V(0, 1, 0), kind=C_KAPPE, caps=(True, True))
        qk(V(p[0], p[1] + sg * .1, p[2] - .3), V(q[0], q[1] + sg * .1, q[2] - .3), V(q[0], q[1] + sg * .1, q[2] + 1.1), V(p[0], p[1] + sg * .1, p[2] + 1.1))
    zug([p + V(0, sg * .14, .20) for p in a], V(0, sg, 0))
    b = [X(x_, .10, y + .88) for x_, y in line]
    k.tube("gelaender", b, .024, 8)
    for i, (p, q) in enumerate(zip(b[:-1], b[1:])):
        m = max(int(math.dist(p[:2], q[:2]) / 2.0), 1)
        for j in range(min(i, 1), m + 1):
            c = p + (q - p) * j / m
            k.tube("gelaender", [c - up * .03, c - up * .08 - V(0, sg * .09, 0)], .009, 6)
    # drei Vorstufen vor dem Antritt
    for j in range(3):
        d = 2.2 - .36 * j
        c = X(-d / 2, breit / 2 + .3, g - .42 + .14 * j)
        k.box("stufe", c, V(d / 2 + .1, 0, 0), V(0, breit / 2 + 1.0 - .34 * j, 0), up * .07, C_KAPPE, top=c[2] + .07, base=g - .5)
    P = [(0.0, g)] + line + [(x + 2.4, yo)]
    for (xa, ya), (xb, yb) in zip(P[:-1], P[1:]):
        if xb > xa:
            qk(X(xa, 0, ya), X(xb, 0, yb), X(xb, breit, yb), X(xa, breit, ya))


# ------------------------------------------------------------------------------------------------ Hauptbrücke
FAB = (-150.1, 0.2, 18.5)              # Rahmen Fabrikstraße: Achse, Schiefe, halbe Länge
KW = (-115.5, -7.7, 0.2)               # Balkenbrücke Kraftwerksgelände: Fugen im Luftbild
GLEIS = [(22.3, .33), (44.8, .21), (80.8, .15), (116.5, -.08), (142.0, 0.0)]       # Widerlager und Stützenreihen
ZW = (-3.1, 0.125, 17.9)               # Rahmen Zwickauer Straße
if HAUPT:
    PLATTEN = [(-174.0, -136.5), (-117.0, -9.5)]
    ROT = [(-150.0, -104.0), (23.0, 400.0)]
    FRISCH = (-171.0, -97.0, -25.0)
else:
    PLATTEN = [(-23.0, 16.0)]
    ROT = [(-26.0, 40.0)]
    FRISCH = (400.0, 0, 0)


def bogen(x0, h0, x1, h1, xk, hk, n=6):
    """quadratischer Ausrundungsbogen von (x0, h0) über den Knick (xk, hk) nach (x1, h1)"""
    o = []
    for i in range(n + 1):
        f = i / n
        o.append(((1 - f) ** 2 * x0 + 2 * f * (1 - f) * xk + f * f * x1, (1 - f) ** 2 * h0 + 2 * f * (1 - f) * hk + f * f * h1))
    return o


def spiegeln(L):
    return L + [(-x, h) for x, h in reversed(L) if x < -1e-6]


def profil_fabrik():
    L = [(-17.3, 0.0)] + bogen(-15.95, 3.38, -14.3, 4.18, -15.62, 4.05)
    L += [(x, 4.18 + .47 * (1 - (x / 14.3) ** 2)) for x in (-12, -9.5, -7, -4.5, -2.2, 0)]
    return spiegeln(L)


def profil_zwickauer():
    L = [(-14.5, 0.0), (-14.5, 3.0)] + bogen(-14.48, 4.55, -12.5, 6.42, -14.42, 6.36)
    L += [(x, 6.42 + .22 * (1 - (x / 12.5) ** 2)) for x in (-10, -7.5, -5, -2.5, 0)]
    return spiegeln(L)


NISCHE = {"tief": .35, "schlitz": 5, "rand": [(17.62, .72), (17.90, .80), (18.0, 1.05), (18.0, 3.95), (17.92, 4.17), (17.70, 4.25), (16.60, 4.25), (16.38, 4.17), (16.33, 3.95)]}


def fabrikstrasse():
    c, m, xo = FAB
    P = rahmen(c, m, profil_fabrik(), xo, GRUND, NISCHE)
    pr = Line(profil_fabrik())
    # Öffnungen in der Untersicht (ehemalige Leuchtenkästen) in zwei Reihen, mit Stahlrahmen
    a, b = P(0, 0, -1), P(0, 0, 1)
    if not k.grob:
        for x in (-7.6, 7.6):
            for j in range(9):
                t = a[1] + 2.4 + (b[1] - a[1] - 4.8) * j / 8
                if abs(t - (a[1] + b[1]) / 2) < 1.0:
                    continue
                y = GRUND + pr(x)
                z = lambda dx, dt, dy: V(c + m * (t + dt) + x + dx, t + dt, GRUND + pr(x + dx) + dy)
                for w, l, dy, mat in ((.52, .92, -.008, "rahmenstahl"), (.44, .84, -.013, "dunkel")):
                    k.quad(mat, z(-w / 2, -l / 2, dy), z(w / 2, -l / 2, dy), z(w / 2, l / 2, dy), z(-w / 2, l / 2, dy), -up, kind=C_SOFFIT)
    # Messstützen am Fahrbahnrand: Stahlprofile auf Betonklötzen (Fotos 2020 bis 2022)
    for t in (-26.0, -15.0, -4.0, 6.0):
        x = 5.1
        s, y = c + m * t + x, GRUND + pr(x)
        k.box("beton_hell", V(s, t, GRUND + .32), V(.55, 0, 0), V(0, .55, 0), up * .42, C_SIDE, top=GRUND + .75, base=GRUND)
        hprofil("traeger_rost", V(s, t, GRUND + .74), V(s, t, y - .05), .22)
        k.box("traeger_rost", V(s, t, y - .03), V(.22, 0, 0), V(0, .22, 0), up * .02, S_WELD)
        kol.box("kollision", V(s, t, GRUND + 2.2), V(.5, 0, 0), V(0, .5, 0), up * 2.2)


def hprofil(m, p0, p1, b, quer=None):
    """I-Träger als drei Bleche"""
    ax = (p1 - p0) / 2
    c = (p0 + p1) / 2
    d = unit(ax)
    f = unit(np.cross(d, V(0, 1, 0) if quer is None else quer))
    g = np.cross(d, f)
    for e in (-1, 1):
        k.box(m, c + f * e * (b / 2 - .008), ax, g * b / 2, f * .008, S_WELD)
    k.box(m, c, ax, f * (b / 2 - .016), g * .006, S_WELD)


def kraftwerk():
    """sechs Felder zu 18 m: Plattenbalken auf runden Stützen, schiefe Reihen"""
    a, b, m = KW
    nr, nf = 7, 6
    P = lambda f, q, y: (lambda s, t: V(s, t, walk(s, t) + y))(*fix(lambda s: TN(s) + AUS + .45 + (TS(s) - TN(s) - 2 * AUS - .9) * q, a + (b - a) * f, m))
    F = np.linspace(0, 1, nf * (1 if k.grob else 4) + 1)
    for j in range(nr):
        q = j / (nr - 1)
        secs = [[P(f, q, 0) + V(0, w, h) for w, h in ((-.45, -.50), (-.45, -1.35), (.45, -1.35), (.45, -.50))] for f in F]
        k.sweep("beton_balken", secs, C_SIDE, closed=False, u=[p[0][0] for p in secs], flip=-1, top=[p[0][2] for p in secs], kinds=[C_SIDE, C_SOFFIT, C_SIDE])
    # Platte zwischen den Balken und Kragarme
    for f0, f1 in zip(F[:-1], F[1:]):
        for j in range(nr - 1):
            q = [P(f0, j / (nr - 1), -.52), P(f1, j / (nr - 1), -.52), P(f1, (j + 1) / (nr - 1), -.52), P(f0, (j + 1) / (nr - 1), -.52)]
            k.quad("beton_balken", *q, -up, [(p[0], p[1]) for p in q], kind=C_SOFFIT, width=4.0)
        for sg, q in ((-1, 0), (1, 1)):
            w = [P(f, q, 0) + V(0, sg * .45, -.62) for f in (f0, f1)]
            r = [V(p[0], edge(sg, p[0]) - sg * .22, walk(p[0], edge(sg, p[0])) - .43) for p in w]
            k.quad("beton_balken", w[0], w[1], r[1], r[0], unit(V(0, sg * .1, -1)), [(w[0][0], 0), (w[1][0], 0), (w[1][0], 2.2), (w[0][0], 2.2)], kind=C_SOFFIT, width=2.2)
        qk(P(f0, 0, -1.35), P(f1, 0, -1.35), P(f1, 1, -1.35), P(f0, 1, -1.35))
    for i in range(1, nf):
        p, q = P(i / nf, 0, -1.0), P(i / nf, 1, -1.0)
        k.beam("beton_balken", p, q, .95, .92, n=6, kind=C_SIDE, caps=(True, True))
        for j in range(nr):
            c = P(i / nf, j / (nr - 1), -1.44)
            k.tube("beton_stuetze", [V(c[0], c[1], GRUND - .4), c], .33, 18, kind=C_PIER, caps=(False, False), top=c[2], base=GRUND)
            k.tube("beton_stuetze", [V(c[0], c[1], GRUND - .4), V(c[0], c[1], GRUND + .12)], .48, 18, kind=C_PIER, caps=(False, True), top=c[2], base=GRUND)
            kol.box("kollision", V(c[0], c[1], (GRUND + c[2]) / 2), V(.28, 0, 0), V(0, .28, 0), up * (c[2] - GRUND) / 2)
    # Auflagerbank und Lager an beiden Enden
    for f, e in ((0.0, 1), (1.0, -1)):
        for j in range(nr):
            c = P(f, j / (nr - 1), -1.35)
            k.box("lager", c + V(e * .32, 0, -.05), V(.20, 0, 0), V(0, .26, 0), up * .05, S_WELD)
        p, q = P(f, 0, -1.62), P(f, 1, -1.62)
        d = unit(q - p)
        k.box("beton_stuetze", (p + q) / 2 + V(e * .33, 0, 0), (q - p) / 2 + d * 2.2, V(.36, 0, 0), up * .17, C_SIDE)
    # Notunterstützung am südlichen Rand vor dem ersten Feld: Betonblöcke mit Stahlträgern (Foto Ansicht Richtung Nürnberger Straße)
    for s, w in ((-107.5, 1.2), (-103.4, .8)):
        t = TS(s) - AUS - .45
        yo = walk(s, t) - 1.35
        y = GRUND - .1
        while y < yo - .75:
            for h in (-1, 1):
                k.box("beton_hell", V(s, t + h * .81, y + .4), V(w - .06 * (y > GRUND + 3.6), 0, 0), V(0, .795, 0), up * .392, C_SIDE, top=yo, base=GRUND)
            y += .8
        kol.box("kollision", V(s, t, (y + GRUND) / 2), V(w, 0, 0), V(0, 1.6, 0), up * (y - GRUND) / 2)
        for h in (-1.0, -.35, .35, 1.0):
            hprofil("traeger_rost", V(s - w - .5, t + h, y + .15), V(s + w + .5, t + h, y + .15), .30)
        k.box("traeger_rot", V(s, t, (y + .3 + yo) / 2), V(.3, 0, 0), V(0, .5, 0), up * max((yo - y - .3) / 2, .02), S_WELD)


def gleisbruecke():
    """Stahlträger über den Gleisen: fünf Kastenträger, Stützenreihen in den Gleislücken"""
    nj = 5
    R = GLEIS
    linie_ = lambda q: (lambda s: TN(s) + 2.9 + (TS(s) - TN(s) - 5.8) * q)
    F = [(i, f) for i in range(4) for f in ([0, .12, .3, .5, .7, .88] if not k.grob else [0, .5])] + [(3, 1.0)]

    def P(i, f, q, y=0.0):
        c0, m0 = R[i]
        c1, m1 = R[i + 1]
        s, t = fix(linie_(q), c0 + (c1 - c0) * f, m0 + (m1 - m0) * f)
        return V(s, t, walk(s, t) + y)

    def tiefe(i, f):
        """Bauhöhe unter der Gehwegebene: 1,75 m im Feld, 2,25 m über den Stützen"""
        d = max(0.0, 1 - f / .32) if i > 0 else 0.0
        e = max(0.0, 1 - (1 - f) / .32) if i < 3 else 0.0
        return 1.75 + .5 * max(d, e) ** 1.6
    for j in range(nj):
        secs, tp = [], []
        for i, f in F:
            p = P(i, f, j / (nj - 1))
            u, z = -tiefe(i, f), -.42
            secs.append([p + V(0, x, y) for x, y in ((-.48, u), (.48, u), (.48, u + .035), (.40, u + .035), (.40, z), (-.40, z), (-.40, u + .035), (-.48, u + .035))])
            tp.append(p[2])
        k.sweep("stahl", secs, S_WELD, u=[p[0][0] for p in secs], top=tp)
    # Deckblech mit Querträgern
    for (i, f), (i1, f1) in zip(F[:-1], F[1:]):
        for j in range(nj - 1):
            q = [P(i, f, j / (nj - 1), -.40), P(i1, f1, j / (nj - 1), -.40), P(i1, f1, (j + 1) / (nj - 1), -.40), P(i, f, (j + 1) / (nj - 1), -.40)]
            k.quad("stahl", *q, -up, [(p[0], p[1]) for p in q], kind=S_WELD, width=5.0)
        for sg, q in ((-1, 0), (1, 1)):
            w = [P(*x, q, -.60) + V(0, sg * .40, 0) for x in ((i, f), (i1, f1))]
            r = [V(p[0], edge(sg, p[0]) - sg * .22, walk(p[0], edge(sg, p[0])) - .43) for p in w]
            k.quad("stahl", w[0], w[1], r[1], r[0], unit(V(0, sg * .1, -1)), [(w[0][0], 0), (w[1][0], 0), (w[1][0], 2.5), (w[0][0], 2.5)], kind=S_WELD, width=2.5)
        qk(P(i, f, 0, -tiefe(i, f)), P(i1, f1, 0, -tiefe(i1, f1)), P(i1, f1, 1, -tiefe(i1, f1)), P(i, f, 1, -tiefe(i, f)))
    if not k.grob:
        for i in range(4):
            n = int(round((R[i + 1][0] - R[i][0]) / 2.4))
            for z in range(1, n):
                p, q = P(i, z / n, 0, -.58), P(i, z / n, 1, -.58)
                k.box("stahl", (p + q) / 2, (q - p) / 2, V(.008, 0, 0), up * .17, S_WELD, caps=(False, False))
                k.box("stahl", (p + q) / 2 - up * .17, (q - p) / 2, V(.09, 0, 0), up * .008, S_WELD, caps=(False, False))
    for i in (1, 2, 3):
        p, q = P(i, 0, 0, 0), P(i, 0, 1, 0)
        d = tiefe(i, 0)
        c = (p + q) / 2 - up * (d + .5) / 2
        k.box("stahl", c, (q - p) / 2 + unit(q - p) * .5, V(.30, 0, 0), up * (d - .5) / 2, S_WELD)
        for j in range(nj):
            c = P(i, 0, j / (nj - 1), -d)
            g = 7.55
            k.box("stahl", c - up * .03, V(.36, 0, 0), V(0, .40, 0), up * .03, S_WELD)
            k.beam("stahl", V(c[0], c[1], g + .30), c - up * .06, .46, .56, side=V(1, 0, 0), lip=.03, tf=.03, kind=S_WELD)
            k.box("stahl", V(c[0], c[1], g + .30), V(.34, 0, 0), V(0, .42, 0), up * .025, S_WELD)
            k.box("beton_stuetze", V(c[0], c[1], g - .1), V(.45, 0, 0), V(0, .55, 0), up * .38, C_SIDE, top=g + .3, base=g)
            kol.box("kollision", V(c[0], c[1], (g + c[2]) / 2), V(.23, 0, 0), V(0, .28, 0), up * (c[2] - g) / 2)
    # Schutzdächer über den Oberleitungen
    for sg, a, b in ((-1, 39.5, 83.0), (-1, 101.5, 136.0), (1, 26.0, 86.5), (1, 100.0, 131.0)):
        n = int(round((b - a) / 2.0))
        S = np.linspace(a, b, n + 1)
        for i in range(0, n, 3 if k.grob else 1):
            s0, s1 = S[i], S[min(i + (3 if k.grob else 1), n)]
            q = []
            for s, z in ((s0, .012), (s1, -.012)):
                e = edge(sg, s)
                y = walk(s, e)
                q.append((V(s + z, e + sg * .02, y - .30), V(s + z, e + sg * 1.25, y - .10)))
            pl = [q[0][0], q[1][0], q[1][1], q[0][1]]
            nn = unit(np.cross(pl[1] - pl[0], pl[2] - pl[1]))
            k.plate("schutzdach_hell", pl, nn if nn[2] > 0 else -nn, .03, S_WELD)
            if not k.grob:
                k.box("schutzdach_hell", (q[0][0] + q[0][1]) / 2 - up * .05, (q[0][1] - q[0][0]) / 2, V(.02, 0, 0), up * .035, S_WELD)


# Enden der gesperrten Nordfahrbahn: Station der Schranken und Richtung ins Gesperrte. Die Baken stehen davor
ENDEN = [(-164.0, 1), (158.0, -1)] if HAUPT else [(-31.0, 1), (97.0, -1)]
BAKEN = 7


def sperrung():
    """Absperrung der Nordfahrbahn: Plätze der Schranken quer über die Fahrbahn, der Leitbaken davor und der Verbotszeichen daneben.
    Die Teile stehen in absperrung.glb und sind im Spiel umfahrbar, eine feste Kollision wäre hier eine unsichtbare Wand"""
    zaun, baken, zeichen = [], [], []
    for u, e in ENDEN:
        p, q = V(*at(u, off(KN, .45)), 0), V(*at(u, off(MB, -.55)), 0)
        n = max(round(math.dist(p[:2], q[:2]) / 2.0), 1)
        for i in range(n):
            a, b = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
            zaun.append([round(float(v), 3) for v in (a[0], a[1], road(a[0], a[1]), b[0], b[1], road(b[0], b[1]))])
        blick = 270 if e > 0 else 90                                    # die Vorderseite zeigt zum ankommenden Verkehr
        for i in range(BAKEN):
            h = i / (BAKEN - 1)
            s, t = at(u - e * (9.0 - 7.4 * h), lambda s: KN(s) + .55 + (MB(s) - KN(s) - 1.35) * h)
            y = road(s, t)
            baken.append([round(s, 2), round(t, 2), round(y, 3), blick])
        for f in (off(KN, .30), off(MB, -.75)):
            s, t = at(u - e * .75, f)
            zeichen.append([round(s, 2), round(t, 2), round(road(s, t), 3), blick])
    return zaun, baken, zeichen


def haupt():
    st = bk.stations(U0, U1, 6.0, (-177.0, -174.0, -171.0, -150.0, -136.5, -117.0, -104.0, -97.0, -25.0, -9.5, 23.0, 142.0))
    deck(st)
    for sg in (-1, 1):
        kappe(st, sg)
    mittelwand(st)
    # Westende: Grünstreifen zwischen den Fahrbahnen und im breiten Gehweg (Luftbild)
    west = [u for u in st if u <= -171.0]
    a, b = (lambda s: -11.2), (lambda s: MB(s) - 2.3)
    bord(west, a, 1, road, lambda s, t: road(s, t) + .14)
    bord(west, b, -1, road, lambda s, t: road(s, t) + .14)
    strip("gruen", west, off(a, .18), off(b, -.18), lambda s, t: road(s, t) + .15)
    for u0, u1 in zip(west[:-1], west[1:]):                             # sonst führen Räder 15 cm tief im Gras
        qk(*[V(*p, road(*p) + .15) for p in (at(u0, a), at(u1, a), at(u1, b), at(u0, b))])
    k.quad("bord", *[V(s, t, road(s, t) + h) for s, t, h in ((-171.0, -11.2, -.05), (-171.0, b(-171.0), -.05), (-171.0, b(-171.0), .15), (-171.0, -11.2, .15))], V(1, 0, 0), kind=C_SIDE, width=.2)
    strip("gruen", [u for u in st if u <= -177.0], off(TN, 2.4), off(TN, 10.2), lambda s, t: walk(s, t) + .015)
    fabrikstrasse()
    kraftwerk()
    gleisbruecke()
    c, m, xo = FAB
    wand = lambda sg, x: fix(lambda s: edge(sg, s) - sg * MAUER, x, m)[0]
    for sg in (-1, 1):
        # Rampe West, Dammstück zwischen Fabrikstraße und Kraftwerk, Dammstück vor den Gleisen, Rampe Ost
        ende = at(U0, lambda s: edge(sg, s))[0], at(U1, lambda s: edge(sg, s))[0]
        mauer(rand(sg, wand(sg, c - xo), ende[0]), 6.0, kante, (0, sg), ecke=(True, False))
        x0, x1 = wand(sg, c + xo), wand(sg, KW[0])
        mauer(rand(sg, x0, x1), GRUND - 1.2, kante, (0, sg), ecke=(True, True))
        x2, x3 = wand(sg, KW[1]), fix(lambda s: edge(sg, s) - sg * MAUER, *GLEIS[0])[0]
        mauer(rand(sg, x2, x3), 6.3, kante, (0, sg), ecke=(True, True))
        mauer(rand(sg, 142.0, ende[1]), 6.0, kante, (0, sg), ecke=(True, False))
    # Stirnflächen der Dammstücke unter den Brücken
    f = lambda s, t: walk(s, t) - .5
    for (cc, mm), e, g in (((KW[0], .2), 1, GRUND - 1.2), ((KW[1], .2), -1, GRUND - 1.2), (GLEIS[0], 1, 6.3), (GLEIS[4], -1, 6.0)):
        a, b = fix(off(TN, MAUER), cc, mm), fix(off(TS, -MAUER), cc, mm)
        mauer([a, b], g, f, (e, -e * mm), ecke=(True, True))
    # Stahltür und Fenster in der Nordmauer am Kraftwerksgelände
    s = -130.5
    t = TN(s) + MAUER - .03
    for dx, y, w, h, mat in ((0, GRUND + 1.1, .55, 1.1, "tuer"), (3.4, GRUND + 2.6, .35, .3, "dunkel")):
        k.box("fuge", V(s + dx, t + .02, y), V(w + .12, 0, 0), V(0, .03, 0), up * (h + .12), C_SIDE)
        k.box(mat, V(s + dx, t - .01, y), V(w, 0, 0), V(0, .03, 0), up * h, S_WELD)
    treppe(-1, -174.5, 8.55, -190.0)
    treppe(1, -166.4, 8.95, -185.6, 3, .14, 2.2)
    treppe(1, 144.5, 8.75, 162.8, 3, .15, 1.3)
    for c, m in ((KW[0], .2), (KW[1], .2), GLEIS[0], (142.6, 0.0)):
        fuge(c, m)
    # Markierung der gesperrten Nordfahrbahn: zwei Streifen, Randlinien, Sperrfläche
    S = [float(s) for s in np.arange(-186, 168.1, 6.0)]
    linie(S, off(KN, .35), .15)
    linie(S, off(MB, -.62), .15)
    linie(S, lambda s: (KN(s) + MB(s)) / 2, .15, (6.0, 12.0))
    if not k.grob:
        for s in np.arange(-92.0, -6.0, 3.6):
            w = 3.2 * min(1.0, (s + 95) / 25.0, (-3 - s) / 18.0)
            P = [(s, KN(s) + .5), (s + .8, KN(s) + .5), (s + .8 + w * .8, KN(s) + .5 + w), (s + w * .8, KN(s) + .5 + w)]
            k.quad("markierung", *[V(a, b, road(a, b) + .010) for a, b in P], up, P)


def zwickauer():
    st = bk.stations(U0, SUED_BIS, 6.0, (-26.0, -23.0, 16.0))
    ost = bk.stations(SUED_BIS, 98.0, 6.0)
    ende_ost = [98.0 + (U1 - 98.0) * i / 8 for i in range(9)]
    deck(st)
    deck(ost, sued=False)
    deck(ende_ost, sued=False, fein=5)
    ost += ende_ost[1:]
    # Kante am Ostende: Zwischen den Rasterpunkten bleiben höchstens wenige Zentimeter, die Schürze schließt sie
    for f, g, y, mat in ((off(TN, .36), KN, walk, "gehweg_asphalt"), (KN, off(MB, -.30), road, "asphalt_alt")):
        for i in range(8):
            a, b = [at(U1, lambda s, h=h: f(s) + (g(s) - f(s)) * h) for h in (i / 8, (i + 1) / 8)]
            k.quad(mat, V(*a, y(*a) - .5), V(*b, y(*b) - .5), V(*b, y(*b)), V(*a, y(*a)), V(1, 0, 0), kind=C_SIDE, width=.5)
    kappe(st + ost[1:], -1)
    kappe(st, 1)
    mittelwand(st + ost[1:])
    c, m, xo = ZW
    P = rahmen(c, m, profil_zwickauer(), xo, GRUND, None, 2.25)
    wand = lambda sg, x: fix(lambda s: edge(sg, s) - sg * MAUER, x, m)[0]
    for sg in (-1, 1):
        ende = at(U0, lambda s: edge(sg, s))[0], (at(U1, lambda s: edge(sg, s))[0] if sg < 0 else SUED_BIS)
        mauer(rand(sg, wand(sg, c - xo), ende[0]), GRUND - 1.2, kante, (0, sg), ecke=(True, False))
        mauer(rand(sg, wand(sg, c + xo), ende[1]), GRUND - 1.2, kante, (0, sg), ecke=(True, False))
    treppe(-1, wand(-1, c - xo) - .6, 8.95, -44.5, 3, .15)
    treppe(1, wand(1, c - xo) - .6, 9.25, -38.8, 3, .15, 1.3)
    S = [float(s) for s in np.arange(-40, 111.1, 6.0)]
    linie(S, off(KN, .35), .15)
    linie(S, off(MB, -.62), .15)
    linie(S, lambda s: (KN(s) + MB(s)) / 2, .15, (6.0, 12.0))
    # Kürzel auf dem hellen Anstrich
    g = GRUND
    for sg, e, L in ((1, -1, [("W2", -.5, .1, .62, 3), ("K5", .85, -.55, .5, -4)]), (1, 1, [("K3", -.3, 0, .8, 5)]), (-1, 1, [("W4", .1, .05, .7, -3)]), (-1, -1, [("K8", -.4, .1, .8, 4), ("K1", .7, -.5, .6, -6)])):
        q = [P(e * 14.5, g + .1, sg, -.012), P(e * 17.9, g + .1, sg, -.012), P(e * 17.9, g + 2.2, sg, -.012), P(e * 14.5, g + 2.2, sg, -.012)]
        fkt, feld = bm.eben(q, V(0, sg, 0))
        bm.setzen(k, fkt, feld, L, ort="Zwickauer %d %d" % (sg, e))
    for e, L in ((1, [("K2", -9, 0, 1.0, 3), ("K6", -5.5, -.2, .9, -5), ("W1", -1.5, .1, .6, 2), ("K9", 2.6, .3, 1.1, 0), ("KG", 6.2, -.2, .9, 4)]), (-1, [("K0", -7, .1, 1.0, -4), ("K4", -2.8, -.3, 1.0, 5), ("K7", 1.2, .2, .9, 0), ("W3", 5.5, 0, .55, -3)])):
        a, b = P(e * 14.5, 0, -1), P(e * 14.5, 0, 1)
        q = [V(p[0] - e * .014, p[1], y) for p, y in ((a, g + .1), (b, g + .1), (b, g + 2.2), (a, g + 2.2))]
        fkt, feld = bm.eben(q, V(-e, 0, 0))
        bm.setzen(k, fkt, feld, L, ort="Zwickauer innen %d" % e)


# ------------------------------------------------------------------------------------------------ Wiederholteile
def stabgelaender(L=FL, H=1.1, n=15):
    """blaugraues Stabgeländer: breiter flacher Holm, Flachstäbe alle 20 cm, Pfosten alle 3 m (Fotos)"""
    r = Kit(1000.0)
    m, f = "gelaender", .20
    r.sweep(m, [[V(x, f + a, H + b) for a, b in ((-.05, -.045), (.05, -.045), (.055, -.035), (.05, 0), (-.05, 0), (-.055, -.035))] for x in (0, L)], S_RAIL, caps=(False, False))
    r.box(m, V(L / 2, f, .11), V(L / 2, 0, 0), V(0, .022, 0), V(0, 0, .010), S_RAIL, caps=(False, False))
    r.box(m, V(0, f, (H - .05) / 2), V(0, 0, (H - .05) / 2), V(.022, 0, 0), V(0, .03, 0), S_RAIL)
    r.box(m, V(0, f, .008), V(.07, 0, 0), V(0, .08, 0), V(0, 0, .008), S_RAIL)
    for i in range(1, n):
        r.box(m, V(i * L / n, f, (H + .06) / 2), V(0, 0, (H - .16) / 2), V(.006, 0, 0), V(0, .020, 0), S_RAIL, caps=(False, False))
    r.quad(m + "_fern", V(0, f, .10), V(L, f, .10), V(L, f, H - .04), V(0, f, H - .04), V(0, -1, 0), [(0, .10), (L, .10), (L, H - .04), (0, H - .04)])
    r.box("handlauf_grau", V(L / 2, f, H + .001), V(L / 2, 0, 0), V(0, .049, 0), V(0, 0, .002), S_RAIL, caps=(False, False))
    return r


def peitsche(H=9.4, R=2.6):
    """Peitschenmast: konischer Stahlmast, im Viertelbogen zur Fahrbahn geführt, länglicher Kopf"""
    r = Kit(1000.0)
    gerade = H - 2.1
    n = 6
    for i in range(n):
        y0, y1 = gerade * i / n, gerade * (i + 1) / n
        r.tube("mast", [V(0, 0, y0), V(0, 0, y1)], .105 - .045 * (y0 + y1) / 2 / gerade, 12, caps=(False, False))
    B = [V(0, 0, gerade)] + [V(0, R * (1 - math.cos(a)), gerade + 2.0 * math.sin(a)) for a in np.linspace(.15, math.pi / 2 - .12, 8)]
    r.tube("mast", B, .052, 10)
    r.tube("mast", [V(0, 0, 0), V(0, 0, .5)], .125, 14, caps=(False, True))
    r.box("mast", V(0, 0, .012), V(.19, 0, 0), V(0, .19, 0), V(0, 0, .012), S_RAIL)
    r.box("mast", V(0, -.10, 1.0), V(.05, 0, 0), V(0, .006, 0), V(0, 0, .2), S_RAIL)
    e = B[-1]
    d = unit(B[-1] - B[-2])
    q = np.cross(d, V(1, 0, 0))
    q = q if q[2] > 0 else -q
    secs = [[e + d * x + V(1, 0, 0) * a * w + q * (b * h + .01) for a, b in ((-1, -.4), (-.7, .7), (0, 1), (.7, .7), (1, -.4), (.8, -.7), (-.8, -.7))] for x, w, h in ((-.05, .07, .05), (.12, .13, .075), (.55, .14, .08), (.78, .09, .05))]
    r.sweep("leuchte", secs, S_RAIL)
    c = [e + d * x + V(1, 0, 0) * w - q * .052 for x, w in ((.14, -.09), (.14, .09), (.62, .09), (.62, -.09))]
    r.quad("leuchte_licht", *c, -q, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return r, e + d * .38


if HAUPT:
    LAMPEN_N, LAMPEN_S = (-177.5, -132, -102, -68, -35.5, -4, 31.5, 66.8, 102.8, 133.5), (-178, -138, -105, -78.6, -39.7, 1.6, 30, 65.8, 101, 131)
    PLANKE = [(-1, -183.0, 166.0), (1, -138.0, -104.0), (1, 18.0, 164.0)]
    GEL = [(-1, -187.8, 168.0), (1, -183.0, 143.0), (1, 143.0, 162.0)]
else:
    LAMPEN_N, LAMPEN_S = (-23.6, 19.5, 59.0, 99.4), (-24.0, 19.0)
    PLANKE = [(-1, -40.0, 114.0), (1, -40.0, 34.0)]
    GEL = [(-1, -42.0, 120.0), (1, -37.8, 35.0)]
LAMPEN = [[s, round(KN(s) - .95, 2), round(walk(s, KN(s) - .95), 3), 0] for s in LAMPEN_N] + [[s, round(F1(s) + .95, 2), round(walk(s, F1(s) + .95), 3), 180] for s in LAMPEN_S]


def reihen():
    feld, planke = [], []
    for sg, a, b in GEL:
        feld += bk.places(FL, a, b, edge, lambda s: 0.0, sides=(sg,))
    for p in feld:                                       # Höhe erst hier, sie hängt an der Seite
        for i in (1, 4):
            p[i + 2] = round(float(walk(p[i], edge(p[0], p[i]))), 4)
    for sg, a, b in PLANKE:
        f = (lambda s: KN(s) - .50) if sg < 0 else (lambda s: F1(s) + .50)
        L = bk.places(2.0, a, b, lambda _, s: f(s), lambda s: 0.0, sides=(sg,))
        for p in L:
            for i in (1, 4):
                p[i + 2] = round(float(walk(p[i], f(p[i]))), 4)
        planke += L
    return feld, planke


MATS = {"stahl": ("#4a6264", .5, 0), "rahmen": ("#bdbcae", .8, 0), "rahmen_brett": ("#b6b5a7", .8, 0), "anstrich": ("#d6d6cc", .7, 0), "beton_balken": ("#a39d90", .9, 0), "beton_stuetze": ("#a8a294", .9, 0),
        "beton_hell": ("#b3ada0", .9, 0), "kappe": ("#958b7a", .9, 0), "mittelkappe": ("#a59b8c", .9, 0), "bossen": ("#8d7f68", .95, 0), "quader": ("#a09480", .9, 0), "stufe": ("#9d978a", .9, 0),
        "gehweg_alt": ("#b5aa9b", .9, 0), "gehweg_asphalt": ("#6e6c69", .95, 0), "radweg": ("#8a4a40", .9, 0), "gruen": ("#5c6b3a", 1, 0), "bord": ("#9d9184", .8, 0), "asphalt": ("#4c4c4e", .9, 0), "asphalt_alt": ("#7d7b77", .95, 0),
        "markierung": ("#e2e2dc", .7, 0), "fugenstahl": ("#8c8b86", .5, .5), "gummi": ("#151515", .9, 0), "dunkel": ("#1c1b19", .95, 0), "rahmenstahl": ("#8a7340", .7, .1), "lager": ("#3f4446", .6, .3),
        "traeger_rost": ("#5a3a2c", .8, .1), "traeger_rot": ("#4f1d19", .6, .2), "schutzdach_hell": ("#dfe2e0", .5, 0), "tuer": ("#6fa3c4", .5, 0), "fuge": ("#77705f", .9, 0), "rohr": ("#b9bcbc", .5, .5),
        "gelaender": ("#5d6b78", .5, .2), "gelaender_fern": ("#5d6b78", .5, .2), "handlauf_grau": ("#6a7884", .45, .2), "planke": ("#9da2a4", .45, .6), "mast": ("#4a4f54", .5, .3), "leuchte": ("#5b6064", .5, .3),
        "leuchte_licht": ("#f0ece0", .3, 0), **absperrung.MATS, **bm.MATS, "kollision": ("#ff00ff", 1, 0)}


def parts():
    haupt() if HAUPT else zwickauer()


def main():
    kit.reset()
    parts()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    ao = dict(late=bm.LAGEN, skip=("markierung", "dunkel"))
    abschnitte.schneide(k)
    if not fast:
        # lange Balken und Mauern feiner teilen, sonst zieht sich die Verdeckung einer Kehle über das ganze Feld
        k.split(("bossen", "rahmen", "stahl"), 5.0)
        k.bake_ao(rays=20, reach=5.0, **ao)
    k.build(MATS)
    if not fast:
        k.fern(__file__, MATS, lambda g: abschnitte.schneide(g["k"]), reach=5.0, **ao)
    feld, planke = reihen()
    r, p = stabgelaender(), bk.guard_rail(2.0)
    l, kopf = peitsche()
    if not fast:
        r.bake_ao(rays=12, reach=.3, skip=("gelaender_fern",))
        p.bake_ao(rays=12, reach=.3)
        l.bake_ao(rays=12, reach=.4, skip=("leuchte_licht",))
    r.build(MATS, "FELD_")
    p.build(MATS, "PLANKE_")
    l.build(MATS, "LEUCHTE_")
    meta = {"PLANKE": {"len": 2.0, "platz": planke}}
    zaun, baken, zeichen = sperrung()
    einzeln = {"LEUCHTE": LAMPEN}
    if fast:                                             # nur für die Vorschau, im Spiel stellt bridge_blocks.gd die Teile auf
        absperrung.bauen(MATS)
        meta["SCHRANKE"] = {"len": 2.0, "platz": [[1] + p for p in zaun]}
        einzeln.update(BAKE=baken, VERBOT=zeichen)
    for s, t, y, _ in LAMPEN:
        kol.box("kollision", V(s, t, y + 2.0), V(.10, 0, 0), V(0, .10, 0), V(0, 0, 2.0))
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    print("Geländer", r.tris(), "x", len(feld), "Planke", p.tris(), "x", len(planke), "Leuchten", l.tris(), "x", len(LAMPEN), "Schranken", len(zaun), "Baken", len(baken), "Zeichen", len(zeichen))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": feld, "reihen": meta,
               "einzeln": einzeln, "sperrung": {"SCHRANKE": zaun, "BAKE": baken, "VERBOT": zeichen}, "licht": {"LEUCHTE": [round(float(kopf[1]), 2), round(float(kopf[2]) - .1, 2), 3, 3.2, 0.0, 13.0]}},
              open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
