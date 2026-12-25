"""Schloss Albrechtsberg, Fahrweg am Osthang: Kehre zwischen zwei Futtermauern und Viadukt mit fünf Bögen über die Mulde.

Lage der Mauern aus der Karte, Fahrbahnhöhe aus der Befliegung (31,5 m in der Kehre, 27,6 m am Ostende). Teilung und Weite der Bögen
(6,46 und 5,03 m) aus Foto 9 über die Blickwinkel zurückgerechnet, das Mittelstück verdecken dort Bäume.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from albrlib import *
from albrlib import _an_ as _an
from akademie_nord import efeu

INFO = {"file": "albr_viadukt.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 14.0, "zelle": 28.0, "boden": -14.0,
        "notes": "Schloss Albrechtsberg, Viadukt am Osthang: Lage nach Karte und Befliegung, Bögen nach Foto."}
ANSICHTEN = {
    'foto9': _an((4.6, -17.2, 99.6), (74, -7.5, 63), 34, (190, 40)), 'sued': _an((88, -10, 98), (86, -8, 64), 62, (190, 40)), 'nord': _an((78, 2, 30), (80, -8, 62), 62, (120, 40)), 'oben': _an((40, 14, 84), (70, -6, 57), 60, (190, 45)),
}
# Außen- und Innenrand des Wegs, jeweils von der Kehre zum Viadukt
AUSSEN = [(50.2, 45.4), (50.2, 48.4), (50.5, 51.3), (51.4, 54.2), (52.8, 56.7), (54.8, 59.0), (57.2, 60.8), (59.9, 62.0), (62.8, 62.7), (67.7, 63.1)]
INNEN = [(58.8, 43.2), (57.4, 45.0), (56.6, 47.2), (56.4, 49.4), (56.9, 51.6), (57.9, 53.7), (59.5, 55.3), (61.4, 56.5), (63.7, 57.0), (68.1, 57.2)]
A0, A1 = np.array((67.7, 63.1)), np.array((110.9, 67.8))            # Südseite des Viadukts
B0, B1 = np.array((68.1, 57.2)), np.array((111.6, 62.9))            # Nordseite
ENDE = [(122.5, 68.9), (122.5, 64.0)]
Y0, Y1, Y2 = -4.70, -8.45, -9.36                                    # Fahrbahn am West- und Ostende des Viadukts, Auslauf
T0, TT, BR = 1.77 + 2.515, 6.46, 5.03                               # erste Bogenachse, Teilung, lichte Weite
FUSS = -16.2


def fahrbahn(x, z):
    """Höhe der Fahrbahn: eben in der Kehre, dann gleichmäßig fallend"""
    return float(np.interp(x, (56, 67.9, 111.2, 122.5), (-4.48, Y0, Y1, Y2)))


def brust(g, P, seite=1):
    """Mauerkrone längs P mit Deckplatte, darauf niedriges Geländer aus Eisenstäben; P in Wandrichtung"""
    w = Wand(P)
    s = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(P, P[1:])])])
    pk = [(float(a), fahrbahn(*p)) for a, p in zip(s, P)]
    Q_ = offen(P, .0)
    U, V = offen(P, .10), offen(P, -.46)
    for i in range(len(P) - 1):
        ya, yb = pk[i][1], pk[i + 1][1]
        r = lambda a, b, ya, yb, n: g.poly(ST, [(a[0], ya[0], a[1]), (b[0], yb[0], b[1]), (b[0], yb[1], b[1]), (a[0], ya[1], a[1])], n=n, **k(.8))
        n = np.array(Wand([P[i], P[i + 1]]).n[0])
        n3 = (float(n[0]), 0, float(n[1]))
        r(U[i], U[i + 1], (ya + .06, ya + .26), (yb + .06, yb + .26), n3)
        r(V[i], V[i + 1], (ya - .25, ya + .26), (yb - .25, yb + .26), tuple(-c for c in n3))
        g.poly(ST, [(U[i][0], ya + .26, U[i][1]), (U[i + 1][0], yb + .26, U[i + 1][1]), (V[i + 1][0], yb + .26, V[i + 1][1]), (V[i][0], ya + .26, V[i][1])], n=(0, 1, 0), **k(.85))
        g.poly(ST, [(U[i][0], ya + .06, U[i][1]), (U[i + 1][0], yb + .06, U[i + 1][1]), (P[i + 1][0], yb + .06, P[i + 1][1]), (P[i][0], ya + .06, P[i][1])], n=(0, -1, 0), **k(.85))
    if lmlib.FLACH:
        return
    M = offen(P, -.18)
    L = [((m[0], y + .26, m[1])) for m, (_, y) in zip(M, pk)]
    for h in (.45, .82):
        g.tube('Eisen', [(a, b + h, c) for a, b, c in L], .020, 5, **k(0))
    t = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(L, L[1:])])])
    for u in np.linspace(.15, t[-1] - .15, max(2, int(t[-1] / 2.1) + 1)):
        q = [float(np.interp(u, t, [v[i] for v in L])) for i in range(3)]
        g.tube('Eisen', [(q[0], q[1] - .02, q[2]), (q[0], q[1] + .84, q[2])], .024, 5, **k(0))


def mauer(g, P, fuss):
    """Futtermauer: Quaderwerk bis unter die Deckplatte, Oberkante folgt der Fahrbahn"""
    for a, b in zip(P, P[1:]):
        w = Wand([a, b])
        n = (float(w.n[0][0]), 0, float(w.n[0][1]))
        ya, yb = fahrbahn(*a) + .07, fahrbahn(*b) + .07
        g.poly(ST, [(a[0], fuss, a[1]), (b[0], fuss, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])], n=n, **k(.68, 1.0))


def viadukt(g):
    """fünf Bögen quer durch den Damm; Süd- und Nordseite haben dieselben Achsen"""
    s, no = Wand([tuple(A0), tuple(A1)]), Wand([tuple(B1), tuple(B0)])
    r = BR / 2
    fall = (Y1 - Y0) / s.L
    achsen = [T0 + TT * i for i in range(5)]
    kaempfer = [Y0 + fall * c - .42 - r for c in achsen]
    for w, um in ((s, lambda u: u), (no, lambda u: no.L * (1 - u / s.L))):
        ops = [Op(um(c), BR, FUSS + .01, y, 'arch') for c, y in zip(achsen, kaempfer)]
        yo = lambda u: float(np.interp(u, (0, w.L), (fahrbahn(*w.xz(0, 0)), fahrbahn(*w.xz(w.L, 0))))) + .07
        # senkrechte Streifen je Joch, damit der Rand der Schräge folgt
        n3 = (float(w.n[0][0]), 0, float(w.n[0][1]))
        g0 = sorted([o.a for o in ops] + [o.b for o in ops])
        kanten = [0.0] + g0 + [w.L]
        for a, b in zip(kanten[::2], kanten[1::2]):                  # Pfeiler
            g.poly(ST, [raum(w, a, FUSS, 0), raum(w, b, FUSS, 0), raum(w, b, yo(b), 0), raum(w, a, yo(a), 0)], n=n3, **k(.72, 1.0))
        seg = 8 if lmlib.GROB else 20
        for o in ops:                                               # Zwickel über dem Bogen
            T = np.linspace(math.pi, 0, seg + 1)
            U, Y = o.c + r * np.cos(T), o.y1 + r * np.sin(T)
            for i in range(seg):
                g.poly(ST, [raum(w, U[i], Y[i], 0), raum(w, U[i + 1], Y[i + 1], 0), raum(w, U[i + 1], yo(U[i + 1]), 0), raum(w, U[i], yo(U[i]), 0)], n=n3, **k(.72, 1.0))
            if not lmlib.FLACH:
                bogenring_(g, w, o, .48, 0, .62, False)
    # Laibungen und Gewölbe
    seg = 8 if lmlib.GROB else 20
    for c, y in zip(achsen, kaempfer):
        T = np.linspace(math.pi, 0, seg + 1)
        U = np.concatenate([[c - r], c + r * np.cos(T), [c + r]])
        Y = np.concatenate([[FUSS], y + r * np.sin(T), [FUSS]])
        q = lambda u, y_: (raum(s, u, y_, 0), raum(no, no.L * (1 - u / s.L), y_, 0))
        t3 = np.array([s.t[0][0], 0, s.t[0][1]])
        for i in range(len(U) - 1):
            (a, a2), (b, b2) = q(U[i], Y[i]), q(U[i + 1], Y[i + 1])
            m = (T[max(0, min(seg, i - 1))] + T[max(0, min(seg, i))]) / 2
            n = t3 if i == 0 else -t3 if i == len(U) - 2 else -math.cos(m) * t3 + np.array([0, -math.sin(m), 0])
            g.poly(ST if i in (0, len(U) - 2) else 'Bruch', [a, a2, b2, b], n=tuple(map(float, n)), **k(.8, 1.0))


def decke(g):
    """Fahrbahn: Kies, zwischen den Mauerkronen"""
    A, B = offen(AUSSEN[::-1], 0)[::-1], INNEN
    for i in range(len(A) - 1):
        a, b, c, d = A[i], A[i + 1], B[i + 1], B[i]
        g.poly('Kies', [(p[0], fahrbahn(*p), p[1]) for p in (a, b, c, d)], n=(0, 1, 0), **k(.6))
    a, b, c, d = tuple(A0), tuple(A1), tuple(B1), tuple(B0)
    n = 8
    for i in range(n):
        q = lambda p, r, t: (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)
        R = [q(a, b, i / n), q(a, b, (i + 1) / n), q(d, c, (i + 1) / n), q(d, c, i / n)]
        g.poly('Kies', [(p[0], fahrbahn(*p), p[1]) for p in R], n=(0, 1, 0), **k(.6))
    R = [b, ENDE[0], ENDE[1], c]
    g.poly('Kies', [(p[0], fahrbahn(*p), p[1]) for p in R], n=(0, 1, 0), **k(.6))


def bau():
    g = Geo()
    sued, nord = [tuple(A0), tuple(A1), ENDE[0]], [ENDE[1], tuple(B1), tuple(B0)]
    mauer(g, AUSSEN, -14.5)
    mauer(g, INNEN[::-1], -13.0)
    viadukt(g)
    mauer(g, sued[1:], -11.5)
    mauer(g, nord[:2], -11.5)
    brust(g, AUSSEN + sued[1:])
    brust(g, nord + INNEN[::-1][1:])
    decke(g)
    if not lmlib.FLACH:                                             # Efeu links neben dem ersten Bogen (Foto 9)
        w = Wand([AUSSEN[-2], AUSSEN[-1]])
        efeu(g, w, 1.4, w.L - .3, -13.0, Y0 - .1, [], np.random.default_rng(9), 1.0)
    for P in (AUSSEN + sued[1:], nord + INNEN[::-1][1:]):
        I = offen(P, -.40)
        for i in range(len(P) - 1):
            y = max(fahrbahn(*P[i]), fahrbahn(*P[i + 1]))
            f = [(P[i][0], y, P[i][1]), (P[i + 1][0], y, P[i + 1][1])]
            viad = P[i] in (tuple(A0), tuple(B1)) and P[i + 1] in (tuple(A1), tuple(B0))
            g.kol(ecke_z([P[i], P[i + 1], I[i + 1], I[i]]), (y - 5.0 if viad else -14.0) if not viad else min(fahrbahn(*P[i]), fahrbahn(*P[i + 1])) - .3, y + 1.0)
    A = AUSSEN + [tuple(A1), ENDE[0]]
    B = INNEN + [tuple(B1), ENDE[1]]
    for i in range(len(A) - 1):
        q = [(p[0], fahrbahn(*p), p[1]) for p in (A[i], A[i + 1], B[i + 1], B[i])]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
    s, no = Wand([tuple(A0), tuple(A1)]), Wand([tuple(B0), tuple(B1)])
    k_ = [0.0] + [T0 + TT * i + e * BR / 2 for i in range(5) for e in (-1, 1)] + [s.L]
    for a, b in zip(k_[::2], k_[1::2]):                              # Pfeiler
        f = no.L / s.L
        g.kol(ecke_z([s.xz(a, 0), s.xz(b, 0), no.xz(b * f, 0), no.xz(a * f, 0)]), FUSS, Y0 + (Y1 - Y0) * b / s.L - .1)
    return g
