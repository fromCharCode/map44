"""Bausteine der fernsten Stufe: geschlossene, unterteilungsfreie Körper aus wenigen Dreiecken.
Alle Werkstoffe sind die Bauteilschlüssel aus cotta.py, das Baumodul benennt sie am Ende um."""
import math
import numpy as np
import lmlib
from lmlib import Wand
from blasewitz import fuge
from kirchenlib import duenn, fernprofil, punkt
import cotta
from cotta import g_poly

P, S, T, K, GL = cotta.P, cotta.S, cotta.T, cotta.K, cotta.GL
FERN_GLAS, FERN_STEIN, FERN_PUTZ, FERN_DUNKEL = dict(ash=0, age=.5), dict(ash=0, age=.42), dict(ash=0, age=.30), dict(ash=0, age=.80)


class Fern:
    def __init__(self, g):
        self.g = g
        self.alt = lmlib.GROB, lmlib.FLACH, lmlib.RASTER
        lmlib.GROB, lmlib.FLACH, lmlib.RASTER = .02, True, 1e9

    def ende(self):
        lmlib.GROB, lmlib.FLACH, lmlib.RASTER = self.alt

    def feld(self, w, V, d, mat=P, **k):
        """ebene Fläche aus Punkten (Laufmaß, Höhe) im Abstand d vor der Wand w"""
        g_poly(self.g, mat, [punkt(w, s, y, d) for s, y in V], w.n[0], **(k or FERN_PUTZ))

    def zug(self, V, y0, y1, mat=P, zu=False, **k):
        """Wände über einem Grundriss, Außenseite rechts des Wegs wie bei Wand"""
        V = list(V) + ([V[0]] if zu else [])
        for a, b in zip(V[:-1], V[1:]):
            l = math.dist(a, b)
            if l > .02:
                self.feld(Wand([a, b]), [(0, y0), (l, y0), (l, y1), (0, y1)], 0, mat, **(k or (FERN_STEIN if mat == S else FERN_PUTZ)))

    def kranz(self, V, y, aus, h=.6, mat=S, zu=False, **k):
        """Gesims als dreieckiger Wulst: Ausladung aus, Höhe h, Oberkante y"""
        self.g.sweep(mat, V, [(0, y - h), (aus, y - .06), (0, y + .02)], closed=zu, caps=not zu, smooth=False, **(k or FERN_STEIN))

    def helm(self, R, y0, c, y1, r=0.0, mat=T, **k):
        """Zelt oder Stumpf über dem Ring R bis zum r-fachen Ring um c"""
        n = len(R)
        for i in range(n):
            a, b = R[i], R[(i + 1) % n]
            A, B = ((c[0] + (p[0] - c[0]) * r, y1, c[1] + (p[1] - c[1]) * r) for p in (a, b))
            q = [(a[0], y0, a[1]), (b[0], y0, b[1]), B, A] if r else [(a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y1, c[1])]
            if r > 1 or y1 < y0:                                         # ausladende Teile zeigen nach unten
                fuge(self.g, mat, q, ((a[0] + b[0]) / 2 - c[0], -.3, (a[1] + b[1]) / 2 - c[1]), **(k or cotta.TK))
            else:
                self.g.dach(mat, q, **(k or cotta.TK))

    def fenster(self, w, X, y0, y1, b, rand=.24, mat=GL, bogen=0, d=.06):
        """Rechteckfenster an den Laufmaßen X, bogen = Eckenzahl des Rundbogens unter y1"""
        for s in X:
            if rand:
                self.feld(w, [(s - b / 2 - rand, y0 - .2), (s + b / 2 + rand, y0 - .2), (s + b / 2 + rand, y1 + .26), (s - b / 2 - rand, y1 + .26)], d - .03, S, **FERN_STEIN)
            V = [(s + b / 2 * math.cos(a), y1 - b / 2 + b / 2 * math.sin(a)) for a in np.linspace(0, math.pi, bogen + 1)] if bogen else [(s + b / 2, y1), (s - b / 2, y1)]
            self.feld(w, [(s - b / 2, y0), (s + b / 2, y0)] + V, d, mat, **FERN_GLAS)

    def scheibe(self, w, s, y, r, mat, n=8, d=.06, **k):
        self.feld(w, [(s + r * math.cos(a), y + r * math.sin(a)) for a in (np.arange(n) + .5) * 2 * math.pi / n], d, mat, **(k or FERN_GLAS))

    def giebel(self, w, m, F, y0, R=None, dick=.5, t=.22, d=0.0, mat=P, hinten=None, k=FERN_PUTZ, rk=FERN_DUNKEL):
        """freistehender Giebel mit den Flanken F = [(halbe Breite, y)] von unten nach oben, auf Abweichung t verringert: Vorder-, Rück- und Randflächen"""
        A, B = duenn(F, t), duenn(R or F, t)
        A, B = ([p for i, p in enumerate(Q) if i in (0, len(Q) - 1) or p[1] > y0] for Q in (A, B))
        V = [(m - A[0][0], y0)] + [(m - x, y) for x, y in A if y > y0] + [(m + x, y) for x, y in reversed(B) if y > y0 and not (x == 0 and A[-1][0] == 0)] + [(m + B[0][0], y0)]
        g = self.g
        h = y0 if hinten is None else hinten
        v = Wand([w.xz(w.L, d - dick), w.xz(0, d - dick)])
        s = [p[0] for p in V]
        for u, e, z in ((w, d, y0), (v, 0, h)):
            Q = V if u is w else [(w.L - a, b) for a, b in V[::-1]]
            for (a, y), (b, x) in zip(Q[:-1], Q[1:]):                     # Streifen bis zur Unterkante, die Flanken laufen nach oben nur zusammen
                if b - a > 1e-4:
                    self.feld(u, [(a, z), (b, z), (b, max(x, z)), (a, max(y, z))] if min(x, y) > z + 1e-6 else [(a, z), (b, z), (b, x) if x > y else (a, y)], e, mat, **k)
        for (a, y), (b, x) in zip(V[:-1], V[1:]):
            if max(y, x) <= h + 1e-6:
                continue
            l = math.hypot(b - a, x - y)
            n = np.array(w.t[0]) * -(x - y) / l
            g.poly(S, [punkt(w, a, y, d), punkt(w, b, x, d), punkt(w, b, x, d - dick), punkt(w, a, y, d - dick)], n=(n[0], (b - a) / l, n[1]), **rk)
        return s

    def spitze(self, c, y0, y1, r=.24, mat=S, **k):
        self.helm([(c[0] - r, c[1] + r), (c[0] + r, c[1] + r), (c[0] + r, c[1] - r), (c[0] - r, c[1] - r)], y0, c, y1, 0, mat, **(k or FERN_DUNKEL))

    def stab(self, c, y0, y1, r=.06, mat='Gold', **k):
        fernprofil(self.g, mat, c, [(r, y0), (r * .7, y1)], 3, **(k or cotta.ZK))
