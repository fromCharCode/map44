"""Weinberg unter dem Lingnerschloss: drei Trockenmauern, Mitteltreppe zum Elbweg, aus der Ferne die Rebzeilen als Laubbänder.

Lage nach Luftbild 2024 (0,2 m), Höhen aus dem Gelände des Spiels. Die Reben selbst pflanzt altstadt.gd (REBEN) als Vielfachnetz.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
import gelaende
from lingnerlib import *

INFO = {"file": "lingner_wein.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 40.0, "zelle": 30.0, "boden": .1,
        "notes": "Lingnerschloss, Weinberg: Mauern und Treppe nach Luftbild, Höhen aus dem Geländemodell."}
_an = lambda e, z, f, su=(205, 40): ((e[0] + OX, e[1] + OY, e[2] + OZ), (z[0] + OX, z[1] + OY, z[2] + OZ), f, su)
ANSICHTEN = {'unten': _an((6, -36, 98), (-2, -14, 30), 56), 'mauer': _an((14, -12.4, 44), (-2, -13, 35), 60), 'treppe': _an((-1, -20, 62), (-.5, -14, 36), 60),
             'ost': _an((70, -14, 60), (20, -18, 50), 56)}
MAUERN = ((36.4, -58.0, 57.8), (52.4, -58.0, 59.8), (68.9, -57.0, 49.0))      # Front z, West- und Ostende
WEG = (-1.75, .85)                                                  # Mitteltreppe
ZW0, ZW1 = 24.7, 84.5
_c, _s = math.cos(math.radians(GRAD)), math.sin(math.radians(GRAD))
welt = lambda x, z: (OX + _c * x - _s * z, OZ + _s * x + _c * z)
_F = []


def boden(x, z):
    if not _F:
        E = [welt(a, b) for a in (-66, 70) for b in (14, 96)]
        _F.append(gelaende.Feld(min(e[0] for e in E) - 3, min(e[1] for e in E) - 3, max(e[0] for e in E) + 3, max(e[1] for e in E) + 3, punkte=False))      # ohne Einzelpunkte, die sich nach diesem Modell richten
    return float(_F[0](*welt(x, z))) - OY


def zeilen():
    """Rebzeilen: (z, x0, x1); in der Mitte bleiben die Treppe und oben die Schlossterrasse frei"""
    A = []
    for z0, z1 in ((20.9, 34.9), (37.8, 51.0), (53.8, 67.4), (70.3, 83.6)):
        n = int(round((z1 - z0) / 1.35))
        for z in np.linspace(z0, z1, n + 1):
            ost = 55.4 + (z - 21) * .115 if z < 68 else 44.0
            m = 12.4 if z < 25.9 else 0
            A += [(float(z), -57.0, min(-2.3, -m)), (float(z), max(1.4, m), float(ost))]
    return A


def weg_hoehe():
    """Profil der Treppe: Gelände geglättet, fällt stetig"""
    Z = np.arange(ZW0, ZW1 + .01, .25)
    xm = sum(WEG) / 2
    H = np.array([boden(xm, z) for z in np.arange(ZW0 - 4, ZW1 + 4.01, .25)])
    H = np.convolve(H, np.ones(25) / 25, 'same')[16:16 + len(Z)]
    return Z, np.minimum.accumulate(H) + .04


def bau():
    g = Geo()
    rng = np.random.default_rng(11)
    for zf, xa, xb in MAUERN:
        for a, b in ((xa, WEG[0] - .22), (WEG[1] + .22, xb)):
            n = max(1, int(round((b - a) / (3.0 if not lmlib.GROB else 7.5))))
            X = np.linspace(a, b, n + 1)
            T = np.array([boden(x, zf - 2.3) for x in X]) + .10 + (rng.uniform(-.04, .04, n + 1) if not lmlib.GROB else 0)
            U = np.array([min(boden(x, zf + .3), boden(x, zf + 1.4)) for x in X]) - .5
            H = np.array([boden(x, zf - 2.5) for x in X]) + .02
            for i in range(n):
                x0, x1 = float(X[i]), float(X[i + 1])
                g.poly('Bruch', [(x0, U[i], zf + .16), (x1, U[i + 1], zf + .16), (x1, T[i + 1], zf), (x0, T[i], zf)], n=(0, .06, 1), **k(.75, 1.0))
                g.poly('Bruch', [(x0, T[i], zf), (x1, T[i + 1], zf), (x1, T[i + 1] + .01, zf - .55), (x0, T[i] + .01, zf - .55)], n=(0, 1, 0), **k(.55, 1.0))
                g.poly('Bruch', [(x1, H[i + 1] - .3, zf - .55), (x0, H[i] - .3, zf - .55), (x0, T[i] + .01, zf - .55), (x1, T[i + 1] + .01, zf - .55)], n=(0, 0, -1), **k(.7, 1.0))
                g.poly('Rasen', [(x0, T[i] - .06, zf - .54), (x1, T[i + 1] - .06, zf - .54), (x1, H[i + 1], zf - 2.5), (x0, H[i], zf - 2.5)], n=(0, 1, .1), **k(.5))
            for x, q, i in ((a, -1, 0), (b, 1, n)):                 # Mauerköpfe
                g.poly('Bruch', [(x, U[i], zf + .16), (x, T[i], zf), (x, T[i], zf - .55), (x, H[i] - .3, zf - 2.5), (x, U[i], zf - 2.5)][::q], n=(q, 0, 0), **k(.7, 1.0))
    # Mitteltreppe mit niedrigen Wangen
    Z, H = weg_hoehe()
    x0, x1 = WEG
    if not lmlib.GROB:
        rise = .175
        y, zv = float(H[0]), ZW0
        g.poly('Platten', [(x0, y, ZW0 - .8), (x1, y, ZW0 - .8), (x1, y, ZW0), (x0, y, ZW0)], n=(0, 1, 0), **k(.7))
        while zv < ZW1 - .3:
            i = np.nonzero(H <= y - rise)[0]
            zn = float(Z[i[0]]) if len(i) else ZW1
            zn = max(zn, zv + .27)
            y2 = y - rise
            g.poly(ST, [(x0, y2 - .02, zv), (x1, y2 - .02, zv), (x1, y, zv), (x0, y, zv)], n=(0, 0, 1), **k(.72))
            g.poly(ST, [(x0, y2, zv), (x1, y2, zv), (x1, y2, zn), (x0, y2, zn)], n=(0, 1, 0), **k(.62))
            y, zv = y2, zn
    else:
        Q = np.linspace(ZW0, ZW1, 16)
        q = np.interp(Q, Z, H)
        for i in range(15):
            g.poly(ST, [(x0, q[i], Q[i]), (x1, q[i], Q[i]), (x1, q[i + 1], Q[i + 1]), (x0, q[i + 1], Q[i + 1])], n=(0, 1, .4), **k(.66))
    Q = np.arange(ZW0 - .8, ZW1 + .01, 1.5 if not lmlib.GROB else 6.0)
    q = np.interp(Q, Z, H) + .13
    for xi, xo, d in ((x0, x0 - .24, -1), (x1, x1 + .24, 1)):
        for i in range(len(Q) - 1):
            a, b, ya, yb = float(Q[i]), float(Q[i + 1]), float(q[i]), float(q[i + 1])
            for x, e in ((xo, d), (xi, -d)):
                P = [(x, ya - 1.1, a), (x, yb - 1.1, b), (x, yb, b), (x, ya, a)]
                g.poly('Bruch', P[::-e], n=(e, 0, 0), **k(.7, 1.0))
            P = [(xi, ya, a), (xo, ya, a), (xo, yb, b), (xi, yb, b)]
            g.poly('Bruch', P, n=(0, 1, .3), **k(.6, 1.0))
    if lmlib.FLACH:                                                 # Rebzeilen als senkrechte Laubbänder
        for z, a, b in zeilen():
            n = max(1, int(round((b - a) / 14)))
            X = np.linspace(a, b, n + 1)
            Y = [boden(x, z) for x in X]
            for i in range(n):
                g.poly('Laub', [(float(X[i]), Y[i] + .62, z), (float(X[i + 1]), Y[i + 1] + .62, z), (float(X[i + 1]), Y[i + 1] + 1.85, z), (float(X[i]), Y[i] + 1.85, z)], n=(0, .5, 1), **k(.5))
    kollision(g, Z, H)
    return g


def kollision(g, Z, H):
    R = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)] if flaeche2([(a, c), (b, c), (b, d), (a, d)]) < 0 else [(a, d), (b, d), (b, c), (a, c)]
    for zf, xa, xb in MAUERN:
        for a, b in ((xa, WEG[0] - .24), (WEG[1] + .24, xb)):
            n = max(1, int(round((b - a) / 10)))
            X = np.linspace(a, b, n + 1)
            for u, v in zip(X, X[1:]):
                m = float(u + v) / 2
                g.kol(R(float(u), float(v), zf - .55, zf + .1), boden(m, zf + 1.4) - .8, boden(m, zf - 2.3) + .05)
    Q = np.linspace(ZW0, ZW1, 24)
    q = np.interp(Q, Z, H)
    for i in range(23):
        P = [(WEG[0], q[i], Q[i]), (WEG[1], q[i], Q[i]), (WEG[1], q[i + 1], Q[i + 1]), (WEG[0], q[i + 1], Q[i + 1])]
        g.col.extend([tuple(map(float, P[j])) for j in (0, 1, 2, 0, 2, 3)])
