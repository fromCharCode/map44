"""Brücke Budapester Straße (1963 bis 1967): zwei Spannbeton-Überbauten nebeneinander über Bahn, Straßenbahn und Ammonstraße,
dazu zwei Rampen. Fahrbahn, Bordsteine und Gehwege bleiben aus den Kartendaten, das Skript baut alles darunter und am Rand:
gewölbte Untersicht, Kappen, Pfeiler, Geländer, Schutzdächer über den Gleisen, Entwässerung, Leuchten, Hilfsstützen von 2026.

Quellen: docs/bruecken.md. Decklage und Höhen aus LoD2 (Kartendatei), Querschnitt, Pfeilerlage und Einzelteile aus der
Rückrechnung von Fotos mit bekanntem Standort und bekannter Brennweite, Schutzdächer und Dehnfugen aus DOP20.
s läuft vom Westende (Nürnberger Straße) nach Osten zum Dippoldiswalder Platz, t nach Süden.

Aufruf: blender -b -P build_budapester.py -- <ausgabe.glb> [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bemalung as bm
import kit
from kit import Kit, V, unit, C_SIDE, C_PIER, C_SOFFIT, C_KAPPE, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "budapester.glb"
ORIGIN = (-361.0, 719.0)
AXIS = (.80294584, -.59605199)
up = V(0, 0, 1)
WALK = .15                              # Gehweg über der Deckfläche der Kartendatei
FL = 2.0                                # Pfostenabstand
RIM, SPINE, FLAT = .43, 1.60, 2.0       # Tiefe der Untersicht am Rand und in der Mitte, halbe Breite des ebenen Mittelstreifens

k = Kit(66.0)
kol = Kit(1000.0)


class Deck:
    """Überbau in eigenem System: r längs, q quer (positiv rechts); Tabelle r, q links, q rechts, y links, y rechts"""

    def __init__(self, name, o, d, tab):
        self.name, self.o, self.d = name, V(*o, 0), V(*d, 0)
        self.n = V(-d[1], d[0], 0)
        self.t = np.array(tab, float)
        self.r0, self.r1 = self.t[0, 0], self.t[-1, 0]

    def edge(self, r, sg):
        i = 1 if sg < 0 else 2
        return float(np.interp(r, self.t[:, 0], self.t[:, i])), float(np.interp(r, self.t[:, 0], self.t[:, i + 2]))

    def mid(self, r):
        return (self.edge(r, -1)[0] + self.edge(r, 1)[0]) / 2

    def __call__(self, r, q, dy=0.0):
        a, b = self.edge(r, -1), self.edge(r, 1)
        f = (q - a[0]) / (b[0] - a[0])
        p = self.o + self.d * r + self.n * q
        return V(p[0], p[1], a[1] + (b[1] - a[1]) * f + dy)

    def soffit(self, r, x):
        """Höhe der Untersicht unter der Deckfläche im Abstand x von der Mitte"""
        a, b = self.edge(r, -1)[0], self.edge(r, 1)[0]
        w = (b - a) / 2 - .28
        f = min(max((w - abs(x)) / (w - FLAT), 0.0), 1.0)
        return -RIM - (SPINE - RIM) * f ** 2.2


D1 = Deck("D1", (0, 0), (1, 0), [(-168.32, -20.079, -5.10, 13.69, 13.53), (-160, -20.163, -5.16, 13.69, 13.53), (-150, -20.229, -5.235, 13.677, 13.517), (-140, -20.252, -5.257, 13.642, 13.482), (-130, -20.274, -5.279, 13.607, 13.447), (-120, -20.296, -5.301, 13.571, 13.412), (-110, -20.318, -5.323, 13.536, 13.376), (-100, -20.341, -5.345, 13.501, 13.341), (-90, -20.363, -5.367, 13.466, 13.306), (-80, -20.385, -5.389, 13.431, 13.271), (-70, -20.408, -5.411, 13.396, 13.236), (-60, -20.32, -5.319, 13.336, 13.174), (-50, -20.136, -5.135, 13.253, 13.091), (-40, -19.952, -4.95, 13.17, 13.009), (-30, -19.767, -4.765, 13.088, 12.926), (-20, -19.616, -4.613, 13.0, 12.838), (-10, -19.592, -4.593, 12.876, 12.717), (0, -19.701, -4.703, 12.706, 12.547), (10, -19.811, -4.812, 12.535, 12.377), (20, -19.92, -4.922, 12.365, 12.206), (30, -20.03, -5.031, 12.195, 12.036), (40, -20.14, -5.141, 12.024, 11.866), (50, -20.249, -5.251, 11.854, 11.696), (60, -20.359, -5.36, 11.684, 11.525), (70, -20.44, -5.437, 11.512, 11.349), (80, -20.217, -5.217, 11.292, 11.123), (90, -19.92, -4.919, 11.054, 10.884), (100, -19.623, -4.621, 10.815, 10.645), (110, -19.327, -4.322, 10.576, 10.406), (120, -19.03, -4.024, 10.337, 10.168), (130, -18.733, -3.726, 10.099, 9.929), (140, -18.436, -3.427, 9.86, 9.69), (150, -18.139, -3.129, 9.621, 9.451), (160, -17.842, -2.831, 9.382, 9.212), (165.43, -17.681, -2.67, 9.252, 9.083)])
D2 = Deck("D2", (0, 0), (1, 0), [(-161.59, 4.286, 18.782, 13.62, 13.63), (-150, 4.292, 18.788, 13.61, 13.61), (-140, 4.281, 18.783, 13.568, 13.568), (-130, 4.269, 18.772, 13.525, 13.525), (-120, 4.257, 18.76, 13.482, 13.482), (-110, 4.245, 18.748, 13.439, 13.439), (-100, 4.233, 18.737, 13.397, 13.396), (-90, 4.222, 18.725, 13.354, 13.353), (-80, 4.21, 18.714, 13.311, 13.31), (-70, 4.198, 18.702, 13.268, 13.268), (-60, 4.186, 18.691, 13.225, 13.225), (-50, 4.472, 18.986, 13.163, 13.156), (-40, 4.927, 19.441, 13.085, 13.073), (-30, 5.076, 19.572, 12.998, 13.001), (-20, 4.972, 19.468, 12.903, 12.912), (-10, 4.877, 19.376, 12.807, 12.818), (0, 4.83, 19.338, 12.681, 12.69), (10, 4.888, 19.395, 12.496, 12.503), (20, 4.945, 19.451, 12.31, 12.316), (30, 5.003, 19.508, 12.124, 12.129), (40, 5.061, 19.565, 11.938, 11.941), (50, 5.119, 19.621, 11.752, 11.754), (60, 5.177, 19.678, 11.567, 11.567), (70, 5.234, 19.735, 11.381, 11.38), (80, 5.312, 19.809, 11.19, 11.186), (90, 5.442, 19.948, 10.96, 10.956), (100, 5.567, 20.074, 10.724, 10.719), (110, 5.693, 20.2, 10.487, 10.482), (120, 5.818, 20.327, 10.25, 10.246), (130, 5.944, 20.453, 10.013, 10.009), (140, 6.069, 20.579, 9.777, 9.772), (150, 6.195, 20.705, 9.54, 9.536), (160, 6.32, 20.832, 9.303, 9.299), (162.54, 6.353, 20.864, 9.243, 9.239)])
R1 = Deck("R1", (-20.4, -34.0), (-.34784, -.93755), [(-22.89, -7.424, 4.60, 13.035, 12.985), (-20, -7.435, 4.568, 12.966, 12.917), (-10, -7.489, 4.516, 12.73, 12.679), (0, -7.342, 4.678, 12.483, 12.42), (10, -6.989, 5.017, 12.156, 12.095), (20, -6.836, 5.17, 11.766, 11.705), (30, -6.682, 5.323, 11.375, 11.315), (40, -6.529, 5.476, 10.985, 10.926), (50, -6.376, 5.629, 10.595, 10.536), (60, -6.223, 5.783, 10.204, 10.146), (70, -6.069, 5.936, 9.814, 9.757), (78.93, -5.935, 6.07, 9.465, 9.41)])
R2 = Deck("R2", (5.399, 36.1), (.33445, .94241), [(-25.52, -5.689, 5.80, 12.888, 12.759), (-20, -5.71, 5.792, 12.724, 12.595), (-10, -5.74, 5.76, 12.427, 12.298), (0, -5.771, 5.728, 12.131, 12.001), (10, -5.767, 5.734, 11.738, 11.609), (20, -5.76, 5.741, 11.344, 11.217), (30, -5.753, 5.747, 10.95, 10.824), (40, -5.746, 5.754, 10.556, 10.431), (50, -5.74, 5.76, 10.162, 10.039), (60, -5.733, 5.767, 9.768, 9.646), (70, -5.726, 5.773, 9.374, 9.253), (75.59, -5.722, 5.777, 9.154, 9.033)])
DECKS = [D1, D2, R1, R2]
JR1 = (D1, -1, -23.4, -10.3)            # Lücke im Rand, wo die Rampe anschließt: Überbau, Seite, von, bis
JR2 = (D2, 1, -6.6, 5.6)
RAMP0 = {"R1": -15.6, "R2": -17.4}      # ab hier hat die Rampe eigene Ränder

# Pfeiler: Überbau, r, Gelände, Bauart (o rund, l länglich über den Gleisen). Lage siehe docs/bruecken.md
PIERS = [(D1, -153.0, 5.6, "l"), (D1, -120.0, 5.4, "l"), (D1, -87.0, 2.7, "l"), (D1, -52.2, 5.6, "o"), (D1, -18.7, 5.35, "o"), (D1, 17.6, 5.35, "o"), (D1, 54.9, 5.1, "o"), (D1, 90.6, 5.15, "o"), (D1, 125.6, 4.9, "o"),
         (D2, -139.7, 4.8, "l"), (D2, -105.8, 0.4, "l"), (D2, -69.8, 3.9, "l"), (D2, -37.4, 5.6, "o"), (D2, -3.0, 5.45, "o"), (D2, 31.3, 5.2, "o"), (D2, 65.5, 4.8, "o"), (D2, 99.5, 5.25, "o"), (D2, 134.0, 4.95, "o"),
         (R1, 11.0, 5.2, "o"), (R1, 45.0, 5.0, "o"), (R2, 11.0, 5.6, "o"), (R2, 44.0, 5.4, "o")]
# Hilfsstützen beiderseits der Ammonstraße (Juni 2026)
TOWERS = [(D1, 81.0, 5.0), (D1, 101.0, 5.0), (D2, 88.6, 5.1), (D2, 110.4, 5.2)]
RP = 1.15


# --------------------------------------------------------------------------------------------------- Überbau
def superstructure(d):
    r0 = d.r0 if d in (D1, D2) else {"R1": -20.0, "R2": -22.2}[d.name]
    n = int(round((d.r1 - r0) / (8.0 if k.grob else 2.6)))
    R = [r0 + (d.r1 - r0) * i / n for i in range(n + 1)]
    X = [1.0, .85, .66, .46, .30, .268] if k.grob else [1.0, .93, .85, .76, .66, .56, .46, .38, .30, .268]
    prof = []
    for r in R:
        w = (d.edge(r, 1)[0] - d.edge(r, -1)[0]) / 2 - .28
        m = d.mid(r)
        xs = [-w * x for x in X[:-1]] + [-FLAT, FLAT] + [w * x for x in reversed(X[:-1])]
        prof.append([(m + x, d.soffit(r, x), x) for x in xs])
    c = len(prof[0]) // 2
    for i in range(n):
        A, B = prof[i], prof[i + 1]
        va = [0.0]
        for j in range(1, len(A)):
            va.append(va[-1] + math.hypot(A[j][0] - A[j - 1][0], A[j][1] - A[j - 1][1]))
        va = [v - (va[c] + va[c - 1]) / 2 for v in va]
        for j in range(len(A) - 1):
            q = [d(R[i], A[j][0], A[j][1]), d(R[i + 1], B[j][0], B[j][1]), d(R[i + 1], B[j + 1][0], B[j + 1][1]), d(R[i], A[j + 1][0], A[j + 1][1])]

            def nrm(P, z):
                # glatt über den Bogen, am ebenen Mittelstreifen bleibt die Kehle scharf
                a, b = P[max(z - 1, 0)], P[min(z + 1, len(P) - 1)]
                if z == c - 1:
                    a, b = (P[z], P[z + 1]) if j == c - 1 else (P[z - 1], P[z])
                if z == c:
                    a, b = (P[z - 1], P[z]) if j == c - 1 else (P[z], P[z + 1])
                v = d.n * (b[0] - a[0]) + up * (b[1] - a[1])
                g = unit(np.cross(v, d.d))
                return g if g[2] < 0 else -g
            nn = [nrm(A, j), nrm(B, j), nrm(B, j + 1), nrm(A, j + 1)]
            y = (q[0][2] + q[2][2]) / 2
            k.quad("beton_unten", *q, nn, [(R[i], va[j]), (R[i + 1], va[j]), (R[i + 1], va[j + 1]), (R[i], va[j + 1])], kind=C_SOFFIT, width=1.0, top=y + 1.0, base=y - 6.0)
    # Stirnflächen an den Enden schließt das Widerlager


def edges(d, sg):
    """Abschnitte mit Rand: (von, bis)"""
    a, b = d.r0, d.r1
    if d.name in RAMP0:
        a = RAMP0[d.name] + (2.6 if (d is R1) == (sg > 0) else 0.0)
    for jd, js, s0, s1 in (JR1, JR2):
        if jd is d and js == sg:
            return [(a, s0), (s1, b)]
    return [(a, b)]


def outer(d, sg):
    """außen Matrizenbeton mit senkrechten Rillen und Füllstabgeländer, an der Innenseite der Hauptbrücken glatte Kappe"""
    return not ((d is D1 and sg > 0) or (d is D2 and sg < 0))


def caps(d):
    for sg in (-1, 1):
        for a, b in edges(d, sg):
            n = max(int((b - a) / 5.0), 1)
            R = [a + (b - a) * i / n for i in range(n + 1)]
            o = outer(d, sg)
            h = .56 if o else .60
            sec = [(-.30, WALK - .02), (-.30, WALK + .02), (-.02, WALK + .03), (.0, WALK + .01), (.0, -h + .015), (-.015, -h), (-.24, -h), (-.27, -h + .02), (-.30, -RIM + .01)]
            P = []
            for r in R:
                e = d.edge(r, sg)[0]
                P.append([d(r, e + sg * x, y) for x, y in sec])
            mats = ["kappe"] * 3 + ["kappe_rille" if o else "kappe"] + ["kappe"] * 4
            for j in range(len(sec) - 1):
                k.sweep(mats[j], [[p[j], p[j + 1]] for p in P], C_KAPPE, closed=False, flip=sg * (1.0 if d.d @ V(1, 0, 0) != 0 else 1.0), u=R, top=[p[3][2] for p in P])
            # Stirn der Kappe
            for r, q, e in ((a, P[0], -1), (b, P[-1], 1)):
                for t3 in kit._ears(q, d.d * e):
                    k.poly("kappe", t3, d.d * e, d.n, up, kind=C_KAPPE, width=.5)


# ----------------------------------------------------------------------------------------------------- Pfeiler
def outline(kind, n=28):
    """Grundriss (q, r) samt Normalen; länglich: 2,7 m quer, 1,2 m längs mit halbrunden Enden"""
    o = []
    for i in range(n):
        f = 2 * math.pi * i / n
        x, y = math.cos(f), math.sin(f)
        if kind == "o":
            o.append((x * RP, y * RP, x, y))
        else:
            o.append((x * .6 + (.75 if x > 1e-6 else -.75 if x < -1e-6 else 0), y * .6, x, y))
    return o


def pier(d, r, g, kind, i):
    m = d.mid(r)
    c = d(r, m, 0)
    yt = c[2] - SPINE - .16
    O = outline(kind, 12 if k.grob else 28)
    n = len(O)
    P = lambda z, e=0.0: [V(c[0], c[1], z) + d.n * (q + nx * e) + d.d * (s + ny * e) for q, s, nx, ny in O]
    N = [d.n * nx + d.d * ny for _, _, nx, ny in O]
    u = [0.0]
    for a in range(n):
        p, q = O[a], O[(a + 1) % n]
        u.append(u[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    ys = [g - 1.6, yt - .03]
    lo, hi = P(ys[0]), P(ys[1])
    tp = P(yt, -.03)
    for a in range(n):
        b = (a + 1) % n
        k.quad("beton_pfeiler", lo[a], lo[b], hi[b], hi[a], [N[a], N[b], N[b], N[a]], [(u[a], lo[a][2] - g), (u[a + 1], lo[a][2] - g), (u[a + 1], hi[a][2] - g), (u[a], hi[a][2] - g)], kind=C_SIDE, width=2.0, top=yt, base=g)
        k.quad("beton_pfeiler", hi[a], hi[b], tp[b], tp[a], [unit(N[a] + up), unit(N[b] + up), unit(N[b] + up), unit(N[a] + up)], kind=C_SIDE, width=.05, top=yt, base=g)
    k.poly("beton_pfeiler", tp, up, d.n, d.d, kind=C_SIDE, width=2.0)
    # Schalungsstöße: feine Wülste alle 1,25 m
    z = g + 1.05
    while z < yt - .3 and not k.grob:
        a, b = P(z - .006, .0), P(z, .006)
        e = P(z + .006, .0)
        for q in range(n):
            w = (q + 1) % n
            k.quad("beton_pfeiler", a[q], a[w], b[w], b[q], [unit(N[q] - up), unit(N[w] - up), unit(N[w] - up), unit(N[q] - up)], kind=C_SIDE, top=yt, base=g)
            k.quad("beton_pfeiler", b[q], b[w], e[w], e[q], [unit(N[q] + up), unit(N[w] + up), unit(N[w] + up), unit(N[q] + up)], kind=C_SIDE, top=yt, base=g)
        z += 1.25
    # Lager
    ct = V(c[0], c[1], yt)
    for e in (-1, 1):
        b0 = ct + d.n * e * (.55 if kind == "o" else .85)
        k.box("beton_pfeiler", b0 + up * .03, d.n * .34, d.d * .34, up * .03, C_SIDE)
        k.box("lager", b0 + up * .085, d.n * .27, d.d * .27, up * .025, S_WELD)
        k.box("gummi", b0 + up * .115, d.n * .22, d.d * .22, up * .012, S_RAIL)
        k.box("lager", b0 + up * .145, d.n * .29, d.d * .29, up * .02, S_WELD)
    # Fallrohr mit Schellen, oben an der Längsleitung
    sd = -1 if (d is D1 or d is R1) else 1
    ex = (RP if kind == "o" else 1.35) + .15
    f = V(c[0], c[1], 0) + d.n * sd * ex
    xq = m + sd * 2.55
    if d in (D1, D2):
        xx = 2.62
        ya = d(r, xq, d.soffit(r, xx) - .30)[2]
        k.tube("rohr", [f + up * (g + .02), f + up * (g + .9)], .085, 12, S_RAIL, caps=(False, True))
        k.tube("rohr", [f + up * (g + .9), f + up * (yt - .75), f + d.n * sd * .02 + up * (yt - .45), V(*(d(r + .5, xq)[:2]), ya - .28), V(*(d(r + .75, xq)[:2]), ya - .08), V(*(d(r + 1.1, xq)[:2]), ya)], .075, 12, S_RAIL)
        for y in np.arange(g + 1.3, yt - .9, 1.9):
            k.tube("rohr", [f + up * y, f + up * (y + .05)], .088, 12, S_RAIL)
            k.box("rohr", f - d.n * sd * .10 + up * (y + .025), d.n * .06, d.d * .02, up * .02, S_RAIL)
        # Längsleitung unter dem Überbau: beiderseits des Pfeilers, mit Abhängern an der Untersicht
        for e, L in ((1, 11.8), (-1, 12.6)):
            rs = [r + e * z for z in ([1.1, 4.0, 7.0, 10.0, L] if e > 0 else [-1.05, 1.4, 4.0, 7.0, 10.0, L])]
            rs = [z for z in rs if d.r0 + 3 < z < d.r1 - 3]
            if len(rs) < 2:
                continue
            pp = [d(z, xq, d.soffit(z, xx) - .30) for z in rs]
            k.tube("rohr", pp, .11, 12, S_RAIL)
            for z in np.arange(1.9, L - .3, 2.6):
                z = r + e * z
                if not (d.r0 + 3 < z < d.r1 - 3):
                    continue
                q = d(z, xq, d.soffit(z, xx) - .30)
                k.tube("rohr", [q - d.d * .03, q + d.d * .03], .122, 12, S_RAIL)
                k.tube("rohr", [q + up * .11, q + up * .32], .008, 5, S_RAIL, caps=(False, False))
                k.box("rohr", q + up * .305, d.d * .06, d.n * .05, up * .012, S_RAIL)
        # Einlauf von der Fahrbahn
        q = d(r + 11.0, m + sd * 6.4, d.soffit(r + 11.0, 6.4)) if r + 14 < d.r1 else None
        if q is not None:
            e = d(r + 11.0, xq, d.soffit(r + 11.0, xx) - .30)
            pts = [q]
            for x in (5.6, 4.8, 4.0, 3.3):
                pts.append(d(r + 11.0, m + sd * x, d.soffit(r + 11.0, x) - .10))
            k.tube("rohr", pts + [e], .055, 8, S_RAIL)
    # Bemalung: am Pfeiler neben der Baustelle ein blaugrünes Stück mit Zeile darunter, an anderen Kürzel (Fotos Juni 2026), jeder dritte sauber
    if kind == "o":
        f0 = .3 + 2.1 * i
        ra = lambda w: d.n * math.cos(w) + d.d * math.sin(w)
        sg = 1 if np.cross(ra(f0), up) @ (ra(f0 + .01) - ra(f0)) > 0 else -1

        def punkt(u, v):
            z = ra(f0 + sg * u / RP)
            return V(c[0], c[1], g + v) + z * RP, z, (u, v)
        K = lambda j: "K%d" % ((i * 3 + j) % 10)           # an jedem Pfeiler andere Zeichen
        L = ((("W4" if i < 6 else "W%d" % (i // 6), 0, 1.75, 1.10, 0), (K(1), .3, .62, 1.2, 0)), ((K(2), -1.0, 1.35, 1.25, 4), (K(5), 1.1, 1.10, 1.2, 0), ("B%d" % (i % 5 + 1), .9, 2.35, .50, -4)), (),
             (("P%d" % (i % 2 * 2 + 2), 0, 1.3, 1.05, 0), (K(4), -.3, 1.4, 1.2, 0), (K(7), 2.4, 1.6, 1.2, 5)), (("W%d" % (i % 4 + 2), .2, 1.2, .85, -3), (K(6), -2.2, 1.7, 1.4, 0)), ())[i % 6]
        bm.setzen(k, punkt, (-3.5, 3.5, .05, 3.4), L, teil=.3, ort="Pfeiler %d" % i)


# ------------------------------------------------------------------------------------------------- Widerlager
def abutments():
    for d, r, e, mat, g in ((D1, D1.r0, -1, "beton_alt", 9.5), (D2, D2.r0, -1, "beton_alt", 9.5), (D1, D1.r1 - 3.5, 1, "sandstein_rot", 4.6), (D2, D2.r1 - 3.0, 1, "sandstein_rot", 4.6), (R1, R1.r1 - 2.0, 1, "sandstein_rot", 4.6), (R2, R2.r1 - 2.0, 1, "sandstein_rot", 4.6)):
        n = -d.d * e
        a, b = d.edge(r, -1)[0] + .06, d.edge(r, 1)[0] - .06
        m = d.mid(r)
        w = (b - a) / 2
        X = [-w] + [-w * x for x in (.96, .85, .7, .55, .42)] + [-FLAT, FLAT] + [w * x for x in (.42, .55, .7, .85, .96)] + [w]
        for x0, x1 in zip(X[:-1], X[1:]):
            q = [d(r, m + x0), d(r, m + x1)]
            y0, y1 = (q[z][2] + d.soffit(r, x) - .02 for z, x in enumerate((x0, x1)))
            P = [V(q[0][0], q[0][1], g - 2.5), V(q[1][0], q[1][1], g - 2.5), V(q[1][0], q[1][1], y1), V(q[0][0], q[0][1], y0)]
            uv = [(m + x0, P[0][2]), (m + x1, P[1][2]), (m + x1, y1), (m + x0, y0)]
            k.quad(mat, *P, n, uv, kind=C_SIDE, width=0.0 if mat.startswith("sand") else 3.0, top=y0, base=g)
        # Seitenwangen
        for sg, x in ((-1, a), (1, b)):
            p, q = d(r, x), d(r + e * 9.0, x) if d.r0 < r + e * 9.0 < d.r1 else d(r, x) + d.d * e * 9.0
            P = [V(p[0], p[1], g - 2.5), V(q[0], q[1], g - 2.5), V(q[0], q[1], q[2] - .5), V(p[0], p[1], p[2] - .5)]
            if d in FLUEGEL:                               # vor dem Deckende folgt die Mauerkrone der Kappe
                w, z = Fluegel(d, sg), d(d.r1, x)
                m = V(z[0], z[1], z[2] - .4)
                P[2:4] = [V(q[0], q[1], w.hoch(LF, 0.0) - .5), m, V(p[0], p[1], p[2] - .4)]
                k.quad(mat, P[0], V(m[0], m[1], g - 2.5), m, P[4], d.n * sg, [(0, g - 2.5), (2, g - 2.5), (2, m[2]), (0, P[4][2])], kind=C_SIDE, width=0.0, top=p[2], base=g)
                P = [V(m[0], m[1], g - 2.5), P[1], P[2], m]
                k.quad(mat, *P, d.n * sg, [(2, g - 2.5), (9, g - 2.5), (9, P[2][2]), (2, m[2])], kind=C_SIDE, width=0.0, top=p[2], base=g)
                continue
            k.quad(mat, *P, d.n * sg, [(0, P[0][2]), (9, P[1][2]), (9, P[2][2]), (0, P[3][2])], kind=C_SIDE, width=0.0 if mat.startswith("sand") else 3.0, top=p[2], base=g)


def enden():
    """Deckenden dieser Brücke aus enden.json (enden.py)"""
    m = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "godot", "assets", "models", "bruecken", "enden.json")
    return json.load(open(m))["410_5654"]


def fugen():
    """Fahrbahnübergang an jedem Deckende: zwei Stahlprofile mit dunklem Dehnband, 30 cm breit, 12 mm über dem Belag. Verlauf, Borde und
    Höhen kommen aus enden.json, also aus dem Spieldeck (LoD2) selbst; eine Sehne zwischen den Rändern läge bis 3,5 cm daneben."""
    a = np.array(AXIS) / math.hypot(*AXIS)
    for e in enden():
        n = np.array([e["nx"], e["nz"]])
        o, q = np.array([e["x"], e["z"]]) - np.array(ORIGIN), np.array([-n[1], n[0]])
        st = np.array([x[:4] for x in e["st"]], float)
        (bl, _, yl, gl, *_), (br, _, yr, gr, *_) = e["b"]
        weg = [i for i, x in enumerate(e["st"]) if x[4] and not bl - 1.1 < x[0] < br + 1.1]
        l0, l1 = e["r"][0] + .32, e["r"][1] - .32                  # die Kappe unter dem Geländer bleibt frei

        def punkt(l, u, y):
            w = o + q * l + n * (float(np.interp(l, st[:, 0], st[:, 1])) + u)
            return V(float(w @ a), float(w @ np.array([-a[1], a[0]])), y + float(np.interp(l, st[:, 0], st[:, 3])) * u)
        links = [(l0, None)] + [(st[i, 0], st[i, 2]) for i in weg if l0 < st[i, 0] < bl] + [(bl, gl)]
        rechts = [(br, gr)] + [(st[i, 0], st[i, 2]) for i in weg if br < st[i, 0] < l1] + [(l1, None)]
        links[0], rechts[-1] = (l0, links[1][1]), (l1, rechts[-2][1])
        mitte = [(bl, yl)] + [(x[0], x[2]) for x in st if bl + .1 < x[0] < br - .1] + [(br, yr)]
        for zug in (links, mitte, rechts):
            if k.grob:
                zug = [zug[0], *zug[2:-2:4], zug[-1]] if len(zug) > 4 else zug
            for (la, ya), (lb, yb) in zip(zug[:-1], zug[1:]):
                for mat, u0, u1, h in (("dehnfuge", -.33, -.23, .012), ("dehnband", -.23, -.13, .008), ("dehnfuge", -.13, -.03, .012)):
                    k.quad(mat, punkt(la, u0, ya + h), punkt(lb, u0, yb + h), punkt(lb, u1, yb + h), punkt(la, u1, ya + h), up, kind=S_RAIL, width=.1)


# ------------------------------------------------------------------------------------------------ Flügelmauern
LF = 7.0                                # so weit reichen die Flügelmauern der beiden Rampen vor das Deckende
SENK = 2.0                              # auf den letzten Metern läuft die Randplatte auf den Boden aus
FLUEGEL = {R1: 2, R2: 3}                # Nummer des Endes in enden.json
PLATTE = 1.5                            # Breite der Randplatte ab dem Rand des Decks
QUER = 1.25                             # so weit reicht das Querfeld am Ende nach innen


class Fluegel:
    """Rand über einer Flügelmauer der Rampen: Kappe, Randplatte und Geländer laufen neben dem Gehweg der Straße weiter. Neben der
    Mauer liegt das Gelände bis 4,4 m tiefer, das Netz mit einem Meter Maschenweite bekäme dort weder Kante noch Gehweg hin.
    Die Höhe folgt dem Auslauf der Straße, den elb_bridge_ends.gd vor dem Deckende herstellt (level, _target, _an_wand)."""
    def __init__(self, d, sg):
        self.d, self.sg = d, sg
        e = enden()[FLUEGEL[d]]
        self.b = [x for x in e["b"] if x[1] == sg][0]
        st = np.array([x[:4] for x in e["st"]], float)
        o, n = np.array([e["x"], e["z"]]), np.array([e["nx"], e["nz"]])
        q, a = np.array([-n[1], n[0]]), np.array(AXIS) / math.hypot(*AXIS)
        boden = kit.Boden("410_5654", ORIGIN, AXIS)

        def roh(l, u):
            w = o + q * l + n * u - np.array(ORIGIN)
            return boden(float(w @ a), float(w @ np.array([-a[1], a[0]])))
        lauf = [min(max(6 + 25 * (abs(roh(x[0], x[1] + 7) - x[2]) - .15), 6), 14) for x in st]
        E = []
        for i, x in enumerate(st):
            r = float(np.mean(lauf[max(i - 3, 0):i + 4]))
            y = roh(x[0], x[1] + r)
            E.append([x[0], x[1], x[2], min(max(x[3], -.08), .08), r, y, min(max((roh(x[0], x[1] + r + 2) - y) * .5, -.08), .08)])
        self.E = np.array(E)
        # Der Gehweg der Straße fällt bis zum Ende seines Streifens nicht unter die Fahrbahn ab, wie in elb_bridge_ends.gd
        bl, weit = self.b[0], self.b[4]
        yr, sr = (float(np.interp(bl - sg * .7, self.E[:, 0], self.E[:, i])) for i in (5, 6))
        rest = yr - float(np.interp(bl + sg * (weit + .3), self.E[:, 0], self.E[:, 5]))
        for x in self.E:
            weg = (x[0] - bl) * sg
            if weg > weit + .3:
                x[5] += max(rest - .28 * (weg - weit - .3), 0.0)
            elif weg > 0 and x[5] < yr:
                x[5], x[6] = yr, sr
        self.aus = bl + sg * weit
        self.roh = roh
        self.saum = e["r"][1 if sg > 0 else 0]
        self.breit = abs(self.saum - self.b[0])
        self.rand = d.edge(d.r1, sg)[1] + WALK
        self.innen = min(PLATTE, self.breit - .45)
        self.quer = roh(self.saum - sg * .4, LF + .5) < self.ziel(self.aus, LF) - .35

    def ziel(self, l, u):
        """Boden vor dem Deckende (elb_bridge_ends.gd, _target)"""
        _, _, y0, s0, r, y1, s1 = [float(np.interp(l, self.E[:, 0], self.E[:, i])) for i in range(7)]
        x = min(max(u, 0) / r, 1)
        return (2 * x ** 3 - 3 * x * x + 1) * y0 + (x ** 3 - 2 * x * x + x) * r * s0 + (3 * x * x - 2 * x ** 3) * y1 + (x ** 3 - x * x) * r * s1

    def streif(self, u):
        """Oberseite des Gehwegstreifens der Straße"""
        f = kit.smoothstep(0, 1, u)
        return self.b[2] + (self.ziel(self.b[0] - self.sg * .7, u) - self.b[2]) * f + (self.b[3] - self.b[2]) + (.11 - self.b[3] + self.b[2]) * kit.smoothstep(0, 3, u)

    def hoch(self, u, x):
        """Randplatte im Abstand x vom Rand: am Deck dessen Höhe, danach knapp über dem Streifen, am Ende knapp über dem Boden"""
        am = self.rand + (self.b[3] - self.rand) * x / self.breit - self.b[3]
        y = self.streif(u) + am + (.006 + .010 * (1 - x / PLATTE) - am) * kit.smoothstep(0, 2.5, u)
        f = min(max((u - LF + SENK) / SENK, 0.0), 1.0)
        ende = max(self.ziel(self.aus, LF), self.ziel(self.saum - self.sg * max(x, .3), LF)) + .012
        return y + (ende - self.streif(LF)) * f if f > 0 else y

    def __call__(self, u, x, dy=0.0):
        p = self.d(self.d.r1, self.d.edge(self.d.r1, self.sg)[0] - self.sg * x) + self.d.d * u
        return V(p[0], p[1], self.hoch(u, max(x, 0)) + dy)


FU = [0.0, .5, 1.0, 1.75, 2.5, 3.75, LF - SENK, LF - SENK / 2, LF]


def fluegel():
    for d in FLUEGEL:
        for sg in (-1, 1):
            w = Fluegel(d, sg)
            h = .56
            sec = [(.30, .0), (.30, .02), (.02, .03), (.0, .01), (.0, -h - WALK + .015), (.015, -h - WALK), (.24, -h - WALK), (.27, -h - WALK + .02), (.30, -RIM - WALK + .01)]
            U = [0.0, 2.5, LF - SENK, LF] if k.grob else FU
            P = [[w(u, x, y) for x, y in sec] for u in U]
            R = [d.r1 + u for u in U]
            mats = ["kappe_fluegel"] * 3 + ["kappe_rille"] + ["kappe_fluegel"] * 4
            for j in range(len(sec) - 1):
                k.sweep(mats[j], [[p[j], p[j + 1]] for p in P], C_KAPPE, closed=False, flip=sg, u=R, top=[p[3][2] for p in P])
            for t3 in kit._ears(P[-1], d.d):
                k.poly("kappe_fluegel", t3, d.d, d.n, up, kind=C_KAPPE, width=.5)
            # Randplatte mit Stirn nach innen und am Ende
            X = [.29, w.innen]
            for a, b in zip(U[:-1], U[1:]):
                k.quad("kappe_fluegel", w(a, X[0]), w(b, X[0]), w(b, X[1]), w(a, X[1]), up, [(d.r1 + a, 0), (d.r1 + b, 0), (d.r1 + b, X[1]), (d.r1 + a, X[1])], kind=C_KAPPE, width=1.0)
                k.quad("kappe_fluegel", w(a, X[1]), w(b, X[1]), w(b, X[1], -.12), w(a, X[1], -.12), -d.n * sg, kind=C_KAPPE, width=.1)
            k.quad("kappe_fluegel", w(LF, X[0]), w(LF, X[1]), w(LF, X[1], -.6), w(LF, X[0], -.6), d.d, kind=C_KAPPE, width=.5)
            # Stirn der Mauer bis unter die Böschung
            a, b = w(LF, .06, -.5), w(LF, w.innen, -.5)
            g = min(w.roh(w.saum - sg * x, LF + v) for x in (0, .75, 1.5) for v in (0, 1)) - 1.0
            if g < min(a[2], b[2]) - .1:
                k.quad("sandstein_rot", a, b, V(b[0], b[1], g), V(a[0], a[1], g), d.d, kind=C_SIDE, width=0.0, top=a[2], base=g + 1.0)
            # Endpfosten, bei tief liegender Böschung mit einem kurzen Querfeld
            for x in (.17, QUER) if w.quer else (.17,):
                p = w(LF - .08, x, .02 if x < .3 else .0)
                k.box("gelaender", p + up * .535, d.d * .034, d.n * .034, up * .535, S_RAIL)
                k.box("gelaender", p + up * .009, d.d * .085, d.n * .075, up * .009, S_RAIL)


# -------------------------------------------------------------------------------------- Schutzdächer, Leuchten
CANOPY = [(D1, 1, -150.0, -60.0), (D1, -1, -155.0, -69.0), (D2, -1, -142.0, -57.0), (D2, 1, -136.0, -55.0)]


def canopies():
    """geneigte Schutzplatten außen an der Kappe über den Oberleitungen, darüber geschlossene Geländertafeln"""
    for d, sg, a, b in CANOPY:
        n = int(round((b - a) / 2.0))
        for i in range(n):
            r0, r1 = a + (b - a) * i / n + .006, a + (b - a) * (i + 1) / n - .006
            P = []
            for r in (r0, r1):
                e = d.edge(r, sg)[0]
                P.append([d(r, e + sg * x, y) for x, y in ((.01, WALK - .06), (1.28, -.30), (1.30, -.33), (1.28, -.36), (.01, WALK - .13))])
            k.sweep("schutzdach", P, C_KAPPE, top=P[0][0][2])
            k.quad("blechkante", *[P[z][w] + d.n * sg * .004 + up * (.02 if w == 1 else -.03) for z, w in ((0, 1), (1, 1), (1, 3), (0, 3))], unit(d.n * sg + up * .2), kind=S_WELD, width=.1)
            # Konsole aus Winkelstahl
            if i % 2 == 0:
                e = d.edge(r0, sg)[0]
                q = [d(r0 + .1, e + sg * .0, WALK - .15), d(r0 + .1, e + sg * 1.15, -.36), d(r0 + .1, e + sg * .0, -.52)]
                k.plate("stahl", q, d.d, .012, S_WELD)


def lamps():
    """Kastenleuchten an der Untersicht über Ammonstraße und Haltestelle"""
    for d, R in ((D1, (-34, -20, 34, 46, 60, 73, 86, 99, 112)), (D2, (-26, -12, 44, 56, 69, 82, 95, 108, 121))):
        for i, r in enumerate(R):
            for sg in (-1, 1):
                x = (d.edge(r, 1)[0] - d.edge(r, -1)[0]) / 2 - 1.05
                m = d.mid(r)
                c = d(r, m + sg * x, d.soffit(r, x))
                k.box("leuchtenkasten", c - up * .10, d.d * .30, d.n * .19, up * .055, S_WELD)
                k.box("leuchtenkasten", c - up * .02, d.d * .05, d.n * .05, up * .035, S_WELD)
                k.box("leuchte_licht", c - up * .165, d.d * .24, d.n * .14, up * .012, S_WELD)


def hazard():
    """rot-weiße Warnleisten an der Kante des Mittelstreifens über den Fahrbahnen"""
    for d, sg, a, b in ((D1, -1, 57.0, 79.0), (D2, 1, 68.0, 88.0)):
        n = int(round((b - a) / .36))
        for i in range(n):
            r0, r1 = a + .36 * i, a + .36 * (i + 1)
            m0, m1 = d.mid(r0), d.mid(r1)
            q = [d(r0, m0 + sg * (FLAT + .12), -SPINE - .16), d(r1, m1 + sg * (FLAT + .12), -SPINE - .16), d(r1 + .18, m1 + sg * (FLAT + .12), -SPINE + .16), d(r0 + .18, m0 + sg * (FLAT + .12), -SPINE + .16)]
            k.quad("schild_rot" if i % 2 else "schild_weiss", *q, d.n * sg, kind=S_RAIL, width=.3)
        for r in np.arange(a + .5, b, 2.4):
            c = d(r, d.mid(r) + sg * (FLAT + .06), -SPINE - .02)
            k.box("rohr", c, d.d * .02, d.n * .05, up * .10, S_RAIL)


# ---------------------------------------------------------------------------------------------- Hilfsstützen
def hbeam(m, p0, p1, b, h, face, tw=.012, tf=.02):
    """Breitflanschträger von p0 nach p1; face zeigt senkrecht auf die Flansche"""
    ax = unit(p1 - p0)
    f = unit(face)
    s = unit(np.cross(ax, f))
    for e in (-1, 1):
        k.box(m, (p0 + p1) / 2 + f * e * (h / 2 - tf / 2), (p1 - p0) / 2, s * b / 2, f * tf / 2, S_WELD)
    k.box(m, (p0 + p1) / 2, (p1 - p0) / 2, s * tw / 2, f * (h / 2 - tf), S_WELD)


def tower(d, r, g):
    m = d.mid(r)
    c = d(r, m, 0)
    yt = c[2] - SPINE
    o = V(c[0], c[1], 0)
    a, b = d.d, d.n                     # a längs, b quer
    m1, m2 = "traeger_rot", "traeger_rost"
    # Fundamentplatte bündig im Schotter
    k.box("beton_hell", o + up * (g - .02), a * 1.75, b * 1.9, up * .14, C_SIDE, top=g + .12, base=g)
    y0 = g + .12
    H = yt - .78 - y0                   # Oberkante Kopfträger
    yk = [y0 + .30, y0 + .30 + (H - .9) * .52, y0 + H - .30]
    for e in (-1, 1):
        w = o + a * e * .92
        # Schwelle, Zwischen- und Kopfträger
        hbeam(m1, w - b * 1.35 + up * (y0 + .15), w + b * 1.35 + up * (y0 + .15), .30, .30, up)
        for y in (yk[1], y0 + H - .15):
            hbeam(m1, w - b * 1.22 + up * y, w + b * 1.22 + up * y, .30, .30, up)
            for s in (-1, 1):
                k.box(m1, w + a * s * .17 + up * y, a * .012, b * 1.2, up * .14, S_WELD)
                for z in np.arange(-1.1, 1.11, .11):
                    for v in (-.09, .09):
                        k.tube(m2, [w + a * s * .18 + b * z + up * (y + v), w + a * s * .20 + b * z + up * (y + v)], .017, 6, S_RAIL)
        # vier Stiele je Wand, in zwei Schüssen
        for i in range(4):
            q = w + b * (-.93 + .62 * i)
            if k.grob:                  # Fernfassung: Stiel und Presse als ein Stück, sonst stünde die Bühne ohne Beine da
                k.box(m1, q + up * ((y0 + .30 + yt) / 2), a * .15, b * .15, up * ((yt - y0 - .30) / 2), S_WELD)
                continue
            hbeam(m2 if i % 2 else m1, q + up * (y0 + .30), q + up * (yk[1] - .15), .30, .30, a)
            hbeam(m1 if i % 2 else m2, q + up * (yk[1] + .15), q + up * (y0 + H - .30), .30, .30, a)
            for y in (yk[1] - .17, yk[1] + .17, y0 + .32, y0 + H - .32):
                k.box(m1, q + up * y, a * .19, b * .19, up * .016, S_WELD)
            # Presse mit Platten
            z0, z1 = y0 + H, yt
            k.box(m2, q + up * (z0 + .02), a * .20, b * .19, up * .02, S_WELD)
            k.tube("presse", [q + up * (z0 + .04), q + up * (z0 + .07), q + up * (z0 + .46)], .135, 20, S_WELD)
            k.tube("handlauf", [q + up * (z0 + .46), q + up * (z1 - .12)], .10, 16, S_WELD)
            k.tube("presse", [q + up * (z1 - .16), q + up * (z1 - .10)], .125, 16, S_WELD)
            k.box(m2, q + up * (z1 - .05), a * .22, b * .20, up * .05, S_WELD)
            k.tube("gummi", [q + a * e * -.14 + up * (z0 + .12), q + a * e * -.24 + up * (z0 + .05), o + a * e * .35 + b * (-.93 + .62 * i) + up * (z0 - .1)], .012, 6)
    # Querriegel zwischen den Wänden
    for y in (y0 + .62, yk[1], y0 + H - .16):
        for s in (-1, 1):
            hbeam(m1, o - a * .75 + b * s * .93 + up * y, o + a * .75 + b * s * .93 + up * y, .20, .24, up)
    # Schotterbett um das Fundament
    n = 26
    ring = lambda f, w: V(c[0], c[1], 0) + (a * 2.9 * math.cos(f) + b * 3.1 * math.sin(f)) * w
    for i in range(n):
        f0, f1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        z = [.9 + .12 * math.sin(3 * f + r) for f in (f0, f1)]
        for w0, w1, h0, h1 in ((.45, .8, .085, .07), (.8, 1.0, .07, -.12)):
            q = [ring(f0, w0 * z[0]) + up * (g + h0), ring(f0, w1 * z[0]) + up * (g + h1), ring(f1, w1 * z[1]) + up * (g + h1), ring(f1, w0 * z[1]) + up * (g + h0)]
            k.quad("schotter", *q, up, [(p[0], p[1]) for p in q])


# ---------------------------------------------------------------------------------------------------- Treppen
# Haltestelle Budapester Straße: Überbau, Seite, Oberkante der Treppe r, Gelände am Fuß. Podest 4,6 m lang, drei Läufe zu
# 15 Steigungen mit Zwischenpodesten, unten bei r + 16 m
STAIRS = [(D2, 1, -38.6, 5.58), (D1, -1, -56.5, 5.66)]
RUN, REST, ST = .325, 1.15, 3.05        # Auftritt, Zwischenpodest, Abstand der Treppenachse von der Deckkante


def stair_line(d, sg, rt, g):
    """liefert P(x, w, z): x Abstand von der Oberkante nach unten, w quer (positiv nach außen); Höhe oben, Steigung"""
    e, _ = d.edge(rt, sg)
    y0 = d(rt - 2.0, e, WALK)[2]
    return (lambda x, w, z: V(*(d.o + d.d * (rt + x) + d.n * (e + sg * (ST + w)))[:2], z)), y0, (y0 - g) / 45


def handrail(pts, side, first=True):
    """Füllstabgeländer entlang der Trittlinie pts"""
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = math.hypot(*(b - a)[:2])
        ax = (b - a) / 2
        k.box("gelaender", (a + b) / 2 + up * 1.05, ax, side * .025, up * .02, S_RAIL)
        k.box("gelaender", (a + b) / 2 + up * .12, ax, side * .012, up * .014, S_RAIL)
        k.tube("handlauf_grau", [a + up * .88 - side * .07, b + up * .88 - side * .07], .019, 8, S_RAIL)
        n = max(int(round(L / 1.6)), 1)
        for j in range(0 if (i == 0 and first) else 1, n + 1):
            p = a + (b - a) * j / n
            k.box("gelaender", p + up * .46, unit(V(ax[0], ax[1], 0)) * .02, side * .02, up * .60, S_RAIL)
            k.box("gelaender", p + up * .86 - side * .035, unit(V(ax[0], ax[1], 0)) * .008, side * .035, up * .008, S_RAIL)
        m = max(int(round(L / .13)), 1)
        for j in range(m):
            p = a + (b - a) * (j + .5) / m
            k.box("gelaender", p + up * .585, unit(V(ax[0], ax[1], 0)) * .006, side * .006, up * .465, S_RAIL)


def stairs(d, sg, rt, g):
    P, y0, rise = stair_line(d, sg, rt, g)
    o, a = d.n * sg, d.d
    FLT = 14 * RUN
    soff = lambda x: y0 - .72 - x * (45 * rise) / (3 * FLT + 2 * REST)
    hw, bw = 1.10, .82                  # halbe Breite der Stufen und des Laufträgers
    line = []
    for f in range(3):
        x0, z0 = f * (FLT + REST), y0 - 15 * rise * f
        line += [(x0, z0), (x0 + FLT, z0 - 15 * rise)]
        for i in range(15):
            xa, z = x0 + i * RUN, z0 - (i + 1) * rise
            xb = xa + (RUN if i < 14 else REST if f < 2 else 0)
            # Setzstufe
            k.quad("beton_alt", P(xa, -bw, z), P(xa, bw, z), P(xa, bw, z + rise), P(xa, -bw, z + rise), a, [(-bw, z), (bw, z), (bw, z + rise), (-bw, z + rise)], kind=C_SIDE, width=1.6, top=z + rise, base=z)
            if xb == xa:
                continue
            # Trittplatte, seitlich über den Träger auskragend
            c = P((xa + xb) / 2 - .015, 0, z - .035)
            k.box("gehweg_alt", c, a * ((xb - xa) / 2 + .015), o * hw, up * .035, C_KAPPE, top=z)
            for e in (-1, 1):
                q = [P(xa, e * bw, max(soff(xa), g - .6)), P(xb, e * bw, max(soff(xb), g - .6)), P(xb, e * bw, z - .07), P(xa, e * bw, z - .07)]
                k.quad("beton_alt", *q, o * e, [(xa, q[0][2]), (xb, q[1][2]), (xb, z), (xa, z)], kind=C_SIDE, width=.8, top=z, base=g)
    X = [0.0, FLT, FLT + REST, 2 * FLT + REST, 2 * (FLT + REST), 3 * FLT + 2 * REST]
    for xa, xb in zip(X[:-1], X[1:]):
        za, zb = soff(xa), max(soff(xb), g - .6)
        k.quad("beton_alt", P(xa, -bw, za), P(xb, -bw, zb), P(xb, bw, zb), P(xa, bw, za), -up, [(xa, -bw), (xb, -bw), (xb, bw), (xa, bw)], kind=C_SOFFIT, width=1.6, top=za + 1, base=za - 5)
    for e in (-1, 1):
        handrail([P(x, e * (hw - .05), z) for x, z in line], o * e)
    # Podest zwischen Deckkante und Treppe
    c = ST + hw + .06
    dk = lambda r, dy=0.0: d(r, d.edge(r, sg)[0] + sg * .012, WALK + dy)
    A = [dk(rt - 4.6), dk(rt + .12), P(.12, hw + .06, y0), P(-3.0, hw + .06, y0)]
    A = [V(p[0], p[1], y0 - .004) for p in A]
    B = [p - up * .34 for p in A]
    uv = lambda p: ((p - d.o) @ d.d, (p - d.o) @ d.n)
    k.quad("gehweg_alt", *A, up, [uv(p) for p in A], kind=C_KAPPE, width=2.0, top=y0)
    k.quad("beton_alt", *B, -up, [uv(p) for p in B], kind=C_SOFFIT, width=2.0, top=y0 + 1, base=g)
    cen = sum(A) / 4
    for i in range(1, 4):
        p, q = A[i], A[(i + 1) % 4]
        n = unit(np.cross(q - p, up))
        n = n if n @ ((p + q) / 2 - cen) > 0 else -n
        L = math.hypot(*(q - p)[:2])
        k.quad("beton_alt", p - up * .34, q - up * .34, q, p, n, [(0, p[2] - .34), (L, p[2] - .34), (L, p[2]), (0, p[2])], kind=C_SIDE, width=.3, top=p[2], base=g)
    ins = lambda p: p + unit(V(*(cen - p)[:2], 0)) * .09
    handrail([ins(A[0]), ins(A[3]), P(.0, hw - .05, y0)], unit(V(*((A[3] + A[0]) / 2 - cen)[:2], 0)))
    handrail([dk(rt + .05), P(.05, -hw + .02, y0)], a)
    # Stütze unter dem mittleren Lauf auf Fundamentsockel
    xs = 7.0
    k.box("beton_alt", P(xs, 0, (g + soff(xs)) / 2 - .2), a * .20, o * .30, up * ((soff(xs) - g) / 2 + .2), C_SIDE, top=soff(xs), base=g)
    k.box("beton_alt", P(xs, 0, g + .05), a * .55, o * .60, up * .30, C_SIDE, top=g + .35, base=g)


# -------------------------------------------------------------------------------------------------- Geländer
def bars(L=FL):
    """äußeres Füllstabgeländer 1,05 m: flacher Handlauf, Flachstahlstäbe alle 12,5 cm"""
    r = Kit(1000.0)
    r.box("gelaender", V(L / 2, 0, 1.045), V(L / 2, 0, 0), V(0, .045, 0), V(0, 0, .02), S_RAIL)
    r.box("gelaender", V(L / 2, 0, .115), V(L / 2, 0, 0), V(0, .02, 0), V(0, 0, .012), S_RAIL)
    r.box("gelaender", V(0, 0, .52), V(.028, 0, 0), V(0, .028, 0), V(0, 0, .52), S_RAIL)
    r.box("gelaender", V(0, 0, .008), V(.08, 0, 0), V(0, .07, 0), V(0, 0, .008), S_RAIL)
    for i in range(1, 16):
        r.box("gelaender", V(i * L / 16, 0, .575), V(.007, 0, 0), V(0, .014, 0), V(0, 0, .45), S_RAIL)
    r.quad("gelaender_fern", V(0, 0, .12), V(L, 0, .12), V(L, 0, 1.03), V(0, 0, 1.03), V(0, 1, 0), [(0, .12), (L, .12), (L, 1.03), (0, 1.03)])
    r.box("handlauf_grau", V(L / 2, 0, 1.0655), V(L / 2, 0, 0), V(0, .04, 0), V(0, 0, .002), S_RAIL)
    return r


def low(L=FL):
    """inneres Geländer: Pfosten aus Doppelflachstahl auf Fußplatten, breiter Handlauf, darunter ein Holm"""
    r = Kit(1000.0)
    r.sweep("holmgelaender", [[V(x, y, z) for y, z in ((-.06, .985), (.06, .985), (.065, 1.0), (.065, 1.03), (.05, 1.045), (-.05, 1.045), (-.065, 1.03), (-.065, 1.0))] for x in (0, L)], S_RAIL, caps=(False, False))
    r.box("holmgelaender", V(L / 2, 0, .55), V(L / 2, 0, 0), V(0, .022, 0), V(0, 0, .035), S_RAIL)
    for e in (-1, 1):
        r.box("holmgelaender", V(e * .036, 0, .49), V(.007, 0, 0), V(0, .045, 0), V(0, 0, .49), S_RAIL)
    r.box("holmgelaender", V(0, 0, .49), V(.03, 0, 0), V(0, .006, 0), V(0, 0, .48), S_RAIL)
    r.box("holmgelaender", V(0, 0, .010), V(.12, 0, 0), V(0, .10, 0), V(0, 0, .010), S_RAIL)
    for x in (-.09, .09):
        for y in (-.07, .07):
            r.tube("holmgelaender", [V(x, y, .02), V(x, y, .045)], .012, 6)
    f = "holmgelaender_fern"
    for y, w, h in ((1.015, .063, .03), (.55, .022, .035)):
        r.box(f, V(L / 2, 0, y), V(L / 2, 0, 0), V(0, w, 0), V(0, 0, h), S_RAIL, caps=(False, False))
    r.box(f, V(0, 0, .49), V(0, 0, .49), V(.043, 0, 0), V(0, .045, 0), S_RAIL, caps=(False, False))
    return r


def panel(L=FL):
    """geschlossene Tafeln vor dem Geländer über den Gleisen"""
    r = Kit(1000.0)
    r.box("schutztafel", V(L / 2, .05, .56), V(L / 2 - .012, 0, 0), V(0, .006, 0), V(0, 0, .46), S_WELD)
    for x in (.02, L - .02):
        r.box("schutztafel", V(x, .038, .56), V(.014, 0, 0), V(0, .008, 0), V(0, 0, .47), S_WELD)
    return r


def barrier(L=FL):
    """Absperrschranke der Baustelle: weißer Kunststoff, rote Felder, Fußplatte"""
    r = Kit(1000.0)
    for y, h in ((.86, .125), (.18, .045)):
        r.box("schild_weiss", V(L / 2, 0, y), V(L / 2 - .02, 0, 0), V(0, .022, 0), V(0, 0, h), S_RAIL)
    for i in range(4):
        x = L * (i + .5) / 4
        for e in (-1, 1):
            r.quad("schild_rot", *[V(x + a * .13, e * .0235, .86 + b * .115) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], V(0, e, 0), kind=S_RAIL, width=.2)
            r.quad("schild_rot", *[V(x + a * .10, e * .0235, .18 + b * .035) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], V(0, e, 0), kind=S_RAIL, width=.1)
    for i in range(13):
        r.box("schild_weiss", V(.10 + (L - .2) * i / 12, 0, .48), V(.018, 0, 0), V(0, .012, 0), V(0, 0, .27), S_RAIL)
    for x in (.03, L - .03):
        r.box("schild_weiss", V(x, 0, .52), V(.028, 0, 0), V(0, .028, 0), V(0, 0, .50), S_RAIL)
    r.box("gummi", V(.03, 0, .05), V(.13, 0, 0), V(0, .38, 0), V(0, 0, .05), S_RAIL)
    f = "schild_weiss_fern"
    for y, h in ((.86, .125), (.18, .045)):
        r.box(f, V(L / 2, 0, y), V(L / 2 - .02, 0, 0), V(0, .022, 0), V(0, 0, h), S_RAIL)
    for x, w in [(.10 + (L - .2) * i / 12, .018) for i in range(13)] + [(.03, .028), (L - .03, .028)]:
        r.doppel(f, x - w, x + w, -.012, .012, .02, 1.02 if w > .02 else .75)
    return r


def place(d, r0, r1, sg, inset, dy, side=None):
    """Feld in der Form [Seite, s0, |t0|, y0, s1, |t1|, y1]"""
    e0, e1 = d.edge(r0, sg)[0] - sg * inset, d.edge(r1, sg)[0] - sg * inset
    return richten(d, sg, d(r0, e0, dy), d(r1, e1, dy))


def richten(d, sg, p, q):
    # Seite so wählen, dass die Außenseite des Felds nach außen zeigt
    o = d.n * sg
    x = q - p
    out = V(-x[1], x[0], 0)
    if d.name in ("R1",):
        p, q = q, p
        o = d.n * sg
    s = 1 if o[1] > 0 or (abs(o[1]) < .5 and o[0] * (1 if d is R2 else -1) < 0) else -1
    return [s, round(p[0], 3), round(s * p[1], 3), round(p[2], 3), round(q[0], 3), round(s * q[1], 3), round(q[2], 3)]


def rails(d, sg):
    """Abschnitte mit Geländer: wie die Kappen, an den Treppen unterbrochen"""
    o = []
    for a, b in edges(d, sg):
        for sd, ss, rt, _ in STAIRS:
            if sd is d and ss == sg and a < rt < b:
                o.append((a, rt - 4.55))
                a = rt + .05
        o.append((a, b))
    return o


def endposts():
    """kräftigere Pfosten an den Enden der Geländerzüge (die Felder bringen nur je einen Pfosten mit)"""
    for d in DECKS:
        for sg in (-1, 1):
            for a, b in rails(d, sg):
                for r in (a, b):
                    p = d(r, d.edge(r, sg)[0] - sg * .17, WALK + .02)
                    if outer(d, sg):
                        k.box("gelaender", p + up * .535, d.d * .034, d.n * .034, up * .535, S_RAIL)
                        k.box("gelaender", p + up * .009, d.d * .085, d.n * .075, up * .009, S_RAIL)
                    else:
                        k.box("holmgelaender", p + up * .50, d.d * .046, d.n * .05, up * .50, S_RAIL)
                        k.box("holmgelaender", p + up * .011, d.d * .125, d.n * .105, up * .011, S_RAIL)


def reihen():
    A, B, C, E = [], [], [], []
    for d in DECKS:
        for sg in (-1, 1):
            for a, b in rails(d, sg):
                n = max(int(round((b - a) / FL)), 1)
                for i in range(n):
                    r0, r1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                    e = place(d, r0, r1, sg, .17, WALK + .02)
                    (A if outer(d, sg) else B).append(e)
                    m = (r0 + r1) / 2
                    if any(cd is d and cs == sg and c0 < m < c1 for cd, cs, c0, c1 in CANOPY):
                        C.append(e)
    for d in FLUEGEL:
        for sg in (-1, 1):
            w = Fluegel(d, sg)
            for i in range(4):
                A.append(richten(d, sg, w((LF - .08) * i / 4, .17, .02), w((LF - .08) * (i + 1) / 4, .17, .02)))
            if w.quer:
                a, b = (w(LF - .08, x, y) for x, y in ((.17, .02), (QUER, .0)))
                A.append([1, round(a[0], 3), round(a[1], 3), round(a[2], 3), round(b[0], 3), round(b[1], 3), round(b[2], 3)])
    for d, r, g in TOWERS:
        m = d.mid(r)
        q = lambda x, y: d.o + d.d * (r + x) + d.n * (m + y)
        far = 2.0 if (d is D2 and r < 95) else 4.0
        P = [(-far, -4), (4, -4), (4, 4), (-far, 4), (-far, -4)]
        for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
            n = max(int(round(math.hypot(x1 - x0, y1 - y0) / FL)), 1)
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                p, w = q(x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0), q(x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1)
                E.append([1, round(p[0], 3), round(p[1], 3), round(g + .02, 3), round(w[0], 3), round(w[1], 3), round(g + .02, 3)])
    # Treppen zur Haltestelle seit 2026 gesperrt: Schranke vor dem Antritt
    for d, sg, rt, g in STAIRS:
        P, _, _ = stair_line(d, sg, rt, g)
        p, w = P(16.9, -1.25, g), P(17.1, 1.25, g)
        E.append([1, round(p[0], 3), round(p[1], 3), round(g + .02, 3), round(w[0], 3), round(w[1], 3), round(g + .02, 3)])
    return [(bars(), A, FL), (low(), B, FL), (panel(), C, FL), (barrier(), E, FL)]


# ------------------------------------------------------------------------------------------------ Kollision
def collider():
    q = lambda *v: kol.quad("kollision", *v, uv=[(0, 0)] * 4)
    for d in DECKS:
        r0 = d.r0 if d in (D1, D2) else -20.0
        n = int((d.r1 - r0) / 10) + 1
        R = [r0 + (d.r1 - r0) * i / n for i in range(n + 1)]
        for a, b in zip(R[:-1], R[1:]):
            for x0, x1 in ((-7.2, -4.2), (-4.2, -FLAT), (-FLAT, FLAT), (FLAT, 4.2), (4.2, 7.2)):
                w = (d.edge(a, 1)[0] - d.edge(a, -1)[0]) / 2 / 7.5
                y0, y1 = d.soffit(a, x0 * w), d.soffit(a, x1 * w)
                m, o = d.mid(a), d.mid(b)
                q(d(a, m + x0 * w, y0), d(b, o + x0 * w, y0), d(b, o + x1 * w, y1), d(a, m + x1 * w, y1))
        for sg in (-1, 1):
            for a, b in rails(d, sg):
                n = max(int((b - a) / 10), 1)
                for i in range(n):
                    z0, z1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                    e0, e1 = d.edge(z0, sg)[0], d.edge(z1, sg)[0]
                    for x in (0.0, -.17):
                        q(d(z0, e0 + sg * x, -.56), d(z1, e1 + sg * x, -.56), d(z1, e1 + sg * x, WALK + (1.07 if x else .02)), d(z0, e0 + sg * x, WALK + (1.07 if x else .02)))
    for d in FLUEGEL:
        for sg in (-1, 1):
            w = Fluegel(d, sg)
            for a, b in zip(FU[:-1], FU[1:]):
                q(w(a, 0), w(b, 0), w(b, w.innen), w(a, w.innen))
                for x in (0.0, .17):
                    q(w(a, x, -.7), w(b, x, -.7), w(b, x, 1.07 if x else .02), w(a, x, 1.07 if x else .02))
            if w.quer:
                q(w(LF - .08, .17, -.3), w(LF - .08, QUER, -.3), w(LF - .08, QUER, 1.05), w(LF - .08, .17, 1.07))
    for d, r, g, kind in PIERS:
        c = d(r, d.mid(r), 0)
        O = outline(kind, 10)
        P = [V(c[0], c[1], 0) + d.n * a + d.d * b for a, b, _, _ in O]
        for i in range(10):
            a, b = P[i], P[(i + 1) % 10]
            q(a + up * (g - 1.5), b + up * (g - 1.5), b + up * (c[2] - SPINE), a + up * (c[2] - SPINE))
    for d, r, g in TOWERS:
        c = d(r, d.mid(r), 0)
        P = [V(c[0], c[1], 0) + d.d * x * 1.15 + d.n * y * 1.35 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            a, b = P[i], P[(i + 1) % 4]
            q(a + up * (g - .3), b + up * (g - .3), b + up * (c[2] - SPINE), a + up * (c[2] - SPINE))
    for d, sg, rt, g in STAIRS:
        P, y0, rise = stair_line(d, sg, rt, g)
        FLT = 14 * RUN
        X = [(-4.6, y0), (0.0, y0)]
        for f in range(3):
            X += [(f * (FLT + REST) + FLT + .12, y0 - 15 * rise * (f + 1)), ((f + 1) * (FLT + REST), y0 - 15 * rise * (f + 1))]
        for (xa, za), (xb, zb) in zip(X[:-1], X[1:]):
            wi = -ST if xa < 0 else -1.1
            q(P(xa, wi, za), P(xb, wi, zb), P(xb, 1.1, zb), P(xa, 1.1, za))
            for w in ((1.05,) if xa < 0 else (-1.05, 1.05)):
                q(P(xa, w, za - .4), P(xb, w, zb - .4), P(xb, w, zb + 1.07), P(xa, w, za + 1.07))
        q(P(-4.6, -ST, y0), P(-3.0, 1.1, y0), P(-3.0, 1.1, y0 + 1.07), P(-4.6, -ST, y0 + 1.07))


MATS = {"beton_unten": ("#8d8578", .9, 0), "beton_pfeiler": ("#a39a88", .9, 0), "beton_alt": ("#968f82", .9, 0), "beton_hell": ("#bdb7a9", .9, 0), "gehweg_alt": ("#a39c8e", .95, 0), "kappe": ("#8f8778", .95, 0), "kappe_fluegel": ("#8f8778", .95, 0), "kappe_rille": ("#b5b0a2", .95, 0), "sandstein_rot": ("#8a6a55", .95, 0),
        "stahl": ("#4a4d4f", .5, .3), "rohr": ("#a9aca9", .5, .5), "lager": ("#3f4446", .6, .3), "gummi": ("#151515", .9, 0), "dehnfuge": ("#7a7974", .5, .5), "dehnband": ("#1b1b1b", .9, 0), "schutzdach": ("#b3ada0", .9, 0), "blechkante": ("#d9d9d4", .4, .4), "schutztafel": ("#8c9193", .6, .2),
        "leuchtenkasten": ("#8f938f", .6, .2), "leuchte_licht": ("#f2efe2", .4, 0), "schild_rot": ("#b51f28", .5, 0), "schild_weiss": ("#e4e4df", .5, 0), "traeger_rot": ("#5e2620", .6, .2), "traeger_rost": ("#6b4636", .8, .1), "presse": ("#2558a0", .4, .1),
        "handlauf": ("#b4b7b8", .35, .8), "handlauf_grau": ("#8f979b", .4, .5), "gelaender": ("#33393d", .5, .3), "gelaender_fern": ("#4a5054", .6, .2), "holmgelaender": ("#8b9296", .45, .4), "schotter": ("#5a5a5a", 1, 0), **bm.MATS, "kollision": ("#ff00ff", 1, 0)}


def parts():
    for d in DECKS:
        superstructure(d)
        caps(d)
    for i, (d, r, g, kind) in enumerate(PIERS):
        pier(d, r, g, kind, i)
    abutments()
    fluegel()
    fugen()
    canopies()
    lamps()
    hazard()
    for d, r, g in TOWERS:
        tower(d, r, g)
    for q in STAIRS:
        stairs(*q)
    endposts()


def main():
    kit.reset()
    parts()
    collider()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    if not fast:
        k.bake_ao(rays=20, reach=5.0, late=bm.LAGEN, skip=("leuchte_licht", "schotter"))
    k.build(MATS)
    k.fern(__file__, MATS, reach=5.0, late=bm.LAGEN, skip=("leuchte_licht", "schotter"))
    R = reihen()
    meta = {}
    for (f, plz, ln), pre in zip(R, ("FELD", "HOLM", "TAFEL", "SCHRANKE")):
        if not fast:
            f.bake_ao(rays=12, reach=.3, skip=("gelaender_fern",))
        f.build(MATS, pre + "_")
        print(pre, f.tris(), "x", len(plz))
        if pre != "FELD":
            meta[pre] = {"len": ln, "platz": plz}
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": R[0][1], "reihen": meta},
              open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
