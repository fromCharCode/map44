"""Baukasten für die historischen Dresdner Straßenbahnwagen: Umriss, Außenhaut mit echten Öffnungen, Dach, Fahrwerk, Inneneinrichtung.

Koordinaten der Fahrzeuge wie in ../bahn/bahnlib.py: x in Fahrtrichtung, y = 0 auf der Schienenoberkante, z nach rechts. Der Kasten
entsteht mit senkrechten Wänden über einem geschlossenen Umriss und wird danach verformt (geneigte Scheiben, eingezogene Seiten).
Spurweite 1450 mm. Werkstoffe Tw* stehen in godot/scripts/strassenbahnmuseum_teile.gd.
"""
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
for o in ('bahn', 'moderne', 'altstadt', 'landmarks'):
    p = os.path.join(HIER, '..', o)
    if p not in sys.path:
        sys.path.append(p)
import bahnlib
import lmlib
from bahnlib import Op, Wand, dreh_x, klotz, rad
from stadtlib import N0

KLAR = 'TwGlas'
DICK = .07                      # Wandstärke bis zur Innenverkleidung


class Geo(bahnlib.Geo):
    def between(self, w, s, ya, yb, d, mat='Stone', **k):
        if np.max(np.asarray(yb) - np.asarray(ya)) < 1e-4:
            return
        super().between(w, s, ya, yb, d, mat, **k)

    def rect(self, w, s0, s1, y0, y1, d=0.0, mat='Stone', dy=1e9, **k):
        if not isinstance(w, Umriss):
            return super().rect(w, s0, s1, y0, y1, d, mat, dy, **k)
        if s1 - s0 < 1e-4 or y1 - y0 < 1e-4:
            return
        S = w.stellen(s0, s1)
        self.between(w, S, np.full(len(S), float(y0)), np.full(len(S), float(y1)), d, mat, **k)


class Umriss(Wand):
    """geschlossener Grundriss des Kastens; Ecken unter 40 Grad laufen weich, schärfere bleiben Kanten"""

    def __init__(self, pts, falz=40.0):
        super().__init__(pts)
        c = math.cos(math.radians(falz))
        n = self.n
        m = len(n)
        self.na, self.nb = n.copy(), n.copy()
        for i in range(m):
            j = (i + 1) % m
            if n[i] @ n[j] > c:
                q = n[i] + n[j]
                self.nb[i] = self.na[j] = q / np.hypot(*q)
        self.ds = .3

    def at(self, s):
        s = np.asarray(s, float)
        i = np.clip(np.searchsorted(self.c, s, side='right') - 1, 0, len(self.t) - 1)
        f = s - self.c[i]
        r = np.clip(f / (self.c[i + 1] - self.c[i]), 0, 1)[..., None]
        n = self.na[i] * (1 - r) + self.nb[i] * r
        return self.p[i] + self.t[i] * f[..., None], n / np.hypot(n[..., 0], n[..., 1])[..., None]

    def stellen(self, a, b, weite=1.5):
        k = [a] + [c for c in self.c[1:-1] if a + 1e-4 < c < b - 1e-4] + [b]
        S = [a]
        for u, v in zip(k, k[1:]):
            n = max(1, int(math.ceil((v - u) / weite)))
            S += [u + (v - u) * i / n for i in range(1, n + 1)]
        return np.array(S)

    def s(self, x, z):
        """Stelle des Umrisses, die dem Punkt am nächsten liegt"""
        q = np.array([x, z], float)
        A = self.p[:-1]
        B = self.p[1:] - A
        r = np.clip(((q - A) * B).sum(1) / (B ** 2).sum(1), 0, 1)
        d = np.hypot(*(A + r[:, None] * B - q).T)
        i = int(d.argmin())
        return float(self.c[i] + r[i] * (self.c[i + 1] - self.c[i]))


class Oef(Op):
    """Fenster mit gerundeten Ecken und wahlweise Stichbogen; kennt die Knicke der Wand"""

    def __init__(self, w, a, b, y0, y1, r=.06, rise=0.0):
        super().__init__((a + b) / 2, b - a, y0, y1)
        self.r, self.bogen, self.wand = min(r, (b - a) / 2 - .01, (y1 - y0) / 2 - .01), rise, w

    def ss(self, ds=1e9):
        s = {self.a, self.b}
        if self.r > 1e-3:
            for g in (30, 60, 90):
                e = self.r * (1 - math.cos(math.radians(g)))
                s |= {self.a + e, self.b - e}
        if self.bogen:
            s |= {self.a + self.w * i / 8 for i in range(1, 8)}
        if isinstance(self.wand, Umriss):
            s |= {float(c) for c in self.wand.c if self.a + 1e-3 < c < self.b - 1e-3}
        S = [min(s)]
        for q in sorted(s)[1:]:
            if q - S[-1] > 1e-4:
                S.append(q)
        S[-1] = self.b
        return np.array(S)

    def _ecke(self, s):
        if self.r < 1e-3:
            return np.zeros_like(s)
        q = np.clip(np.minimum(s - self.a, self.b - s), 0, self.r)
        return self.r - np.sqrt(np.maximum(0, self.r ** 2 - (self.r - q) ** 2))

    def hi(self, s):
        s = np.asarray(s, float)
        q = 2 * (s - self.c) / self.w
        return self.y1 - self.bogen * q * q - self._ecke(s)

    def lo(self, s):
        s = np.asarray(s, float)
        return self.y0 + self._ecke(s)

    def rand(self):
        s = self.ss()
        return [(a, b) for a, b in zip(s, self.lo(s))] + [(a, b) for a, b in zip(s[::-1], self.hi(s[::-1]))]


# --- kleine Körper ----------------------------------------------------------------------------------------------------

def kehr(g, h):
    """hängt die Teile von h mit umgedrehter Ansichtsseite an g an"""
    for (gr, m), L in h.ch.items():
        for V, N, U, C, F in L:
            g.ch.setdefault((gr, m), []).append((V, -N, U, C, F[:, ::-1]))


def prisma(g, mat, P, a, b, achse='z', enden=True):
    """konvexes Vieleck P, gezogen quer (achse z, P = (x, y)) oder längs (achse x, P = (z, y))"""
    if lmlib.GROB:
        return
    m = np.mean(P, 0)
    raum = (lambda p, t: (p[0], p[1], t)) if achse == 'z' else (lambda p, t: (t, p[1], p[0]))
    ri = (lambda p, t: np.array([p[0], p[1], t], float)) if achse == 'z' else (lambda p, t: np.array([t, p[1], p[0]], float))
    for i in range(len(P)):
        p, q = np.array(P[i], float), np.array(P[(i + 1) % len(P)], float)
        n = np.array([(q - p)[1], -(q - p)[0]])
        if np.hypot(*n) < 1e-6:
            continue
        if n @ (p - m) < 0:
            n = -n
        k = max(1, int(math.ceil(abs(b - a) / 1.6)))
        T = np.linspace(a, b, k + 1)
        for t0, t1 in zip(T, T[1:]):
            g.poly(mat, [raum(p, t0), raum(q, t0), raum(q, t1), raum(p, t1)], n=ri(n, 0), **N0)
    if enden:
        for t, s in ((a, -1 if b > a else 1), (b, 1 if b > a else -1)):
            g.poly(mat, [raum(p, t) for p in P], n=ri((0, 0), s), **N0)


def stange(g, mat, P, r=.014, segs=6):
    if not lmlib.GROB:
        g.tube(mat, P, r, segs, **N0)


def leiste(h, w, s0, s1, y0, y1, d, mat, d0=0.0):
    """Zierleiste oder Schürzenblech: Ansichtsfläche mit Ober- und Unterseite, folgt dem Umriss"""
    if lmlib.GROB and y1 - y0 < .09:
        return
    h.rect(w, s0, s1, y0, y1, d, mat, **N0)
    if lmlib.GROB:
        return
    S = w.stellen(s0, s1) if isinstance(w, Umriss) else np.array([s0, s1])
    for y, ny in ((y1, 1), (y0, -1)):
        SS, DD = np.meshgrid(S, [d0, d], indexing='ij')
        N = np.zeros(SS.shape + (3,))
        N[..., 1] = ny
        V, N = w.map(SS, np.full(SS.shape, y), DD, N)
        h.grid(mat, V, N, np.stack([SS, DD], -1), **N0)


def fenster(h, w, o, rahmen, d=0.0, tief=.030, br=.028, innen=None, klapp=None, glas=KLAR, naht=None, dick=DICK):
    """Laibung, Rahmen und Scheibe; innen: Werkstoff der Laibung bis zur Innenverkleidung, klapp: Höhe des Querstabs"""
    if lmlib.GROB:
        h.rect(w, o.a + .02, o.b - .02, o.y0 + .02, o.y1 - .02 - o.bogen * .7, d + .012, 'TwFern', **N0)
        return
    R = o.rand()
    m = np.array([o.c, (o.y0 + o.y1) / 2])
    k = np.array([1 - 2 * br / o.w, 1 - 2 * br / (o.y1 - o.y0)])
    I = [tuple(m + (np.array(p) - m) * k) for p in R]

    def zug(A, B, da, db, mat, n):
        for i in range(len(A)):
            j = (i + 1) % len(A)
            if math.hypot(A[i][0] - A[j][0], A[i][1] - A[j][1]) < 1e-5:
                continue
            S = np.array([A[i][0], A[j][0], B[j][0], B[i][0]])
            Y = np.array([A[i][1], A[j][1], B[j][1], B[i][1]])
            D = np.array([da, da, db, db], float)
            if n is None:
                t = np.array([A[j][0] - A[i][0], A[j][1] - A[i][1]])
                nn = np.array([-t[1], t[0], 0]) / np.hypot(*t)            # ins Fensterfeld
            else:
                nn = np.array([0, 0, n], float)
            V, N = w.map(S, Y, D, np.repeat(nn[None], 4, 0))
            h.add(mat, V, N, np.stack([S + D, Y], -1), [[0, 1, 2], [0, 2, 3]], **N0)

    zug(R, R, d, d - tief, rahmen, None)
    zug(R, I, d - tief + .006, d - tief + .006, rahmen, 1)
    if innen:
        zug(R, R, d - tief, d - dick, innen, None)
        zug(R, I, d - tief - .012, d - tief - .012, innen, -1)
    vor, h.grp = h.grp, 'glas'
    s = o.ss()
    s2 = o.c + (s - o.c) * k[0]
    h.between(w, s2, m[1] + (o.lo(s) - m[1]) * k[1], m[1] + (o.hi(s) - m[1]) * k[1], d - tief, glas, **N0)
    h.grp = vor
    if klapp:
        h.box(w, o.a + br * .5, o.b - br * .5, klapp - .018, klapp + .018, d - tief - .012, d - tief + .016, rahmen, faces='ftb', **N0)
        h.rect(w, o.a + br * .5, o.b - br * .5, klapp - .018, klapp + .018, d - tief - .012, innen or rahmen, **N0)
    if naht:
        for x in np.atleast_1d(naht):
            h.box(w, x - .02, x + .02, o.y0, o.y1, d - tief - .012, d - tief + .018, rahmen, faces='flr', **N0)


def verformen(g, h, f):
    """hängt h an g an, jeden Punkt durch f(V) verschoben; Normalen über die Ableitung"""
    e = 2e-3
    for (gr, m), L in h.ch.items():
        for V, N, U, C, F in L:
            W = f(V)
            J = np.stack([(f(V + e * np.eye(3)[i]) - f(V - e * np.eye(3)[i])) / (2 * e) for i in range(3)], -1)
            M = np.linalg.solve(np.transpose(J, (0, 2, 1)) + 1e-9 * np.eye(3), N[..., None])[..., 0]
            M /= np.maximum(1e-9, np.linalg.norm(M, axis=1, keepdims=True))
            g.ch.setdefault((gr, m), []).append((W, M, U, C, F))
    g.col += h.col


# --- Grundriss und Dach -------------------------------------------------------------------------------------------------

def rundung(P, r, n=4):
    """rundet die inneren Ecken eines offenen Linienzugs mit den Radien r (Zahl oder je Punkt)"""
    P = [np.array(p, float) for p in P]
    aus = [tuple(P[0])]
    for i in range(1, len(P) - 1):
        ri = r[i] if isinstance(r, (list, tuple)) else r
        a, b, c = P[i - 1], P[i], P[i + 1]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        w = math.acos(np.clip(u @ v, -1, 1))
        if ri < 1e-3 or w > math.pi - .02:
            aus.append(tuple(b))
            continue
        t = min(ri / math.tan(w / 2), .48 * np.linalg.norm(a - b), .96 * np.linalg.norm(c - b))
        A, B = b + u * t, b + v * t
        for k in range(n + 1):
            q = k / n
            aus.append(tuple((1 - q) ** 2 * A + 2 * q * (1 - q) * b + q * q * B))
    return aus + [tuple(P[-1])]


def umriss(vorn, hinten=None):
    """vorn: halbe Front [(x, z)] vom Ende der geraden Seitenwand bis zur Mitte (z = 0); hinten ebenso mit positivem x"""
    hinten = hinten or vorn
    L = [(-x, z) for x, z in hinten[::-1]] + list(vorn)
    L += [(x, -z) for x, z in vorn[-2::-1]] + [(-x, -z) for x, z in hinten]
    aus = [L[0]]
    for p in L[1:]:
        if math.hypot(p[0] - aus[-1][0], p[1] - aus[-1][1]) > 1e-4:
            aus.append(p)
    return Umriss(aus)


def dach(g, mat, w, xs, xl, zl, prof, innen=False, k=None):
    """Dachhaut vom Umriss w zu einem Rechteck (halbe Länge xl, halbe Breite zl). prof [(tx, tz, y)]: Anteil des Wegs längs und quer.
    xs: Beginn der Stirnpartie; innen: Unterseite (Decke)"""
    P = w.p[:-1]
    if lmlib.GROB:
        prof = prof[::2] + ([prof[-1]] if len(prof) % 2 == 0 else [])
    front = np.abs(P[:, 0]) > xs
    B = np.abs(P[:, 1]).max()
    T = np.stack([np.where(front, np.sign(P[:, 0]) * xl, P[:, 0] * xl / xs), P[:, 1] * zl / B], 1)
    T[~front, 1] = np.sign(P[~front, 1]) * zl
    K = [np.stack([P[:, 0] + (T[:, 0] - P[:, 0]) * tx, np.full(len(P), y), P[:, 1] + (T[:, 1] - P[:, 1]) * tz], 1) for tx, tz, y in prof]
    V = np.stack([np.vstack([q, q[:1]]) for q in K])                    # [Ring, Punkt]
    # lange Seiten unterteilen, damit Verdeckung und Lampenlicht Stützpunkte haben
    teil = [0.0]
    d = np.linalg.norm(np.diff(V[0], axis=0), axis=1)
    idx, f = [], []
    for i, l in enumerate(d):
        n = max(1, int(math.ceil(l / (1.6 if not lmlib.GROB else 9))))
        idx += [i] * n
        f += [j / n for j in range(n)]
    idx, f = np.array(idx + [len(d) - 1]), np.array(f + [1.0])[None, :, None]
    V = V[:, idx] * (1 - f) + V[:, idx + 1] * f
    du = np.empty_like(V)
    du[:, 1:-1] = V[:, 2:] - V[:, :-2]
    du[:, 0] = du[:, -1] = V[:, 1] - V[:, -2]
    dv = np.gradient(V, axis=0)
    N = np.cross(du, dv)
    ln = np.linalg.norm(N, axis=-1, keepdims=True)
    N = np.where(ln > 1e-7, N / np.maximum(ln, 1e-9), np.array([0, 1.0, 0]))
    N *= np.where((N[..., 1:2] < 0), -1, 1)
    U = np.stack([np.repeat(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V[0], axis=0), axis=1))])[None], len(V), 0),
                  np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V[:, 0], axis=0), axis=1))])[:, None].repeat(V.shape[1], 1)], -1)
    h = Geo()
    h.grid(mat, V, N, U, **N0)
    L = h.ch[('main', mat)][0]
    # Umlaufsinn an die Normale anpassen
    F = L[4]
    q = np.cross(L[0][F[:, 1]] - L[0][F[:, 0]], L[0][F[:, 2]] - L[0][F[:, 0]])
    s = (q * L[1][F[:, 0]]).sum(1)
    F = np.where((s < 0)[:, None], F[:, ::-1], F)[np.linalg.norm(q, axis=1) > 1e-7]
    h.ch[('main', mat)][0] = (*L[:4], F)
    (kehr(g, h) if innen else [g.ch.setdefault(a, []).extend(b) for a, b in h.ch.items()])


def tonne(y0, y1, n=6, tx=1.0):
    """Querschnitt eines flach gewölbten Dachs von der Kante y0 bis zum Scheitel y1"""
    P = []
    for i in range(n + 1):
        a = math.radians(90 * i / n)
        P.append((tx * (1 - math.cos(a)), 1 - math.cos(a), y0 + (y1 - y0) * math.sin(a)))
    return P


def laterne(g, xl, zl, y0, y1, n, mat, rahmen, decke, ueber=.10):
    """Oberlichtaufsatz: Fensterband auf beiden Seiten, flach gewölbter Deckel"""
    for q in (1, -1):
        w = bahnlib.seite(-xl, xl, zl, q)
        t = 2 * xl / n
        ops = [Oef(w, i * t + .045, (i + 1) * t - .045, y0 + .055, y1 - .045, r=.02) for i in range(n)]
        g.panel(w, 0, w.L, y0, y1, ops, mat=mat, **N0)
        for o in ops:
            fenster(g, w, o, rahmen, tief=.02, br=.014, glas='TwGlasMatt')
        if not lmlib.GROB:
            h = Geo()
            h.panel(w, 0, w.L, y0, y1, ops, d=-.03, mat=decke, **N0)
            kehr(g, h)
        e = Wand([(q * xl, zl * q), (q * xl, -zl * q)])
        g.rect(e, 0, e.L, y0, y1, 0, mat, **N0)
        h = Geo()
        h.rect(e, 0, e.L, y0, y1, -.03, decke, **N0)
        kehr(g, h)
    P = [(zl + ueber, y1), (zl + ueber, y1 + .035), (zl * .72, y1 + .085), (zl * .36, y1 + .108), (0, y1 + .115)]
    P = P + [(-z, y) for z, y in P[-2::-1]]
    bahnlib.haut(g, mat, P, -xl - ueber * 1.6, xl + ueber * 1.6, enden=(True, True))
    klotz(g, decke, -xl - ueber * 1.6, xl + ueber * 1.6, y1 - .012, y1 + .003, -zl - ueber, zl + ueber)


# --- Anbauten ---------------------------------------------------------------------------------------------------------------

def lampe(g, x, y, z, r=.11, q=1, ring='TwChrom', glas='TwScheinwerfer', tief=.07):
    """Scheinwerfer oder Schlusslicht, blickt in Fahrtrichtung q"""
    if lmlib.GROB:
        return
    dreh_x(g, ring, [(x - .02 * q, r * .8), (x + tief * .55 * q, r), (x + tief * q, r), (x + tief * q, r * .86)], y, z, 16)
    dreh_x(g, glas, [(x + tief * q, r * .86), (x + (tief + .012) * q, r * .5), (x + (tief + .016) * q, 0)], y, z, 16)


def stromabnehmer(g, x, y, hub=.55, mat='TwEisen', breit=.52, l=.85):
    """Scherenstromabnehmer auf Isolatoren, Höhe des Schleifstücks hub über dem Grundrahmen"""
    if lmlib.GROB:
        return
    for sx in (-l, l):
        for sz in (-breit, breit):
            g.lathe('TwIsolator', (x + sx * .8, z_(sz)), [(.055, y), (.035, y + .05), (.055, y + .07), (.03, y + .12)], 8, **N0)
    y += .14
    for sz in (-breit, breit):
        stange(g, mat, [(x - l, y, sz), (x + l, y, sz)], .022)
    for sx in (-l, l):
        stange(g, mat, [(x + sx, y, -breit), (x + sx, y, breit)], .022)
    knie = l * 1.22
    m = hub * .5
    for s in (-1, 1):
        for sz in (-breit * .9, breit * .9):
            stange(g, mat, [(x + s * .16, y + .03, sz), (x + s * knie, y + m, sz * .92)], .016)
            stange(g, mat, [(x + s * knie, y + m, sz * .92), (x - s * .02, y + hub, sz * .55)], .012)
        stange(g, mat, [(x + s * knie, y + m, -breit * .83), (x + s * knie, y + m, breit * .83)], .014)
        stange(g, mat, [(x + s * knie, y + m, breit * .83), (x, y + hub, -breit * .5)], .007, 4)
    for s in (-.07, .07):
        stange(g, mat, [(x + s, y + hub - .10, -.86), (x + s, y + hub + .02, -.62), (x + s, y + hub + .03, 0), (x + s, y + hub + .02, .62), (x + s, y + hub - .10, .86)], .014)
    for sz in (-.13, 0, .13):
        dreh_x(g, mat, [(x - .28, .028), (x + .28, .028)], y + .02, sz, 8)


def z_(v):
    return float(v)


def dachkasten(g, x, y, l, b, h, mat='TwDachgeraet', lamellen=True):
    klotz(g, mat, x - l / 2, x + l / 2, y, y + h, -b / 2, b / 2)
    if lamellen and not lmlib.GROB:
        for i in range(4):
            for q in (1, -1):
                klotz(g, 'TwSchwarz', x - l / 2 + .05, x + l / 2 - .05, y + h * (.2 + .18 * i), y + h * (.26 + .18 * i), *sorted((q * b / 2, q * (b / 2 + .006))))


def nummernkasten(g, x, y, br=.42, h=.42, t=.20, mat='TwDachgrau', q=1, bogen=False):
    """beleuchteter Linienkasten auf dem Dach, Ziffer setzt das Spiel"""
    klotz(g, mat, x - t / 2, x + t / 2, y - .15, y + h, -br / 2, br / 2)
    if not lmlib.GROB:
        for s in (1, -1):
            klotz(g, 'TwZiel', *sorted((x + s * t / 2, x + s * (t / 2 + .008))), y + .05, y + h - .05, -br / 2 + .05, br / 2 - .05)


def flansch(g, mat, x, oben, z, r=.026):
    # kleine Scheibe, mit der ein Halter unter der Decke sitzt; oben ist das Ende des Halters, sechs Millimeter in der Decke
    g.lathe(mat, (x, z), [(r * .45, oben - .024), (r, oben - .017), (r, oben - .007)], 10, **N0)


def wagenrad(g, x, r, s, rahmen, nabe, segs):
    # Radreifen dunkel, blank ist nur die Lauffläche. Ganz in hellem Stahl sah der Reifen nach Weißwand aus
    rad(g, x, .80, r, s, mat=rahmen, reif='TwEisen', breit=.11, nabe=nabe, segs=segs)
    if not lmlib.GROB:
        w = Wand([(x - 1, s * .80), (x + 1, s * .80)]) if s > 0 else Wand([(x + 1, s * .80), (x - 1, s * .80)])
        g.scheibe(w, 1.0, r, [(r + .0015, -.060), (r + .0015, -.010)], segs, 'TwStahl', **N0)


def achsen2(g, a, r, rahmen='TwRahmen', schutz=True, y_kasten=.78, breit=.93):
    """zweiachsiges Laufgestell: Radsätze, Blattfedern, Längsträger, Fahrmotoren, Schutzbretter"""
    for q in (-1, 1):
        x = q * a / 2
        for s in (1, -1):
            wagenrad(g, x, r, s, rahmen, .11, 28)
        klotz(g, rahmen, x - .10, x + .10, r - .10, r + .10, -.80, .80)
        for s in (1, -1):
            z = s * breit
            klotz(g, rahmen, x - .13, x + .13, r - .15, r + .13, *sorted((s * .82, s * (breit + .06))))
            if lmlib.GROB:
                continue
            w = Wand([(x - 1, z), (x + 1, z)]) if s > 0 else Wand([(x + 1, z), (x - 1, z)])
            g.scheibe(w, 1.0, r, [(.085, .06), (.075, .085), (0, .09)], 12, rahmen, **N0)
            for i in range(4):                                       # Blattfeder: Lagen werden nach oben länger
                l = .20 + .11 * i
                y = r + .15 + .024 * i
                P = [(x + l * t, y + .10 * t * t * (l / .53) ** 2) for t in (-1, -.5, 0, .5, 1)]
                for (x0, y0), (x1, y1) in zip(P, P[1:]):
                    prisma(g, rahmen, [(x0, y0), (x1, y1), (x1, y1 + .02), (x0, y0 + .02)], *sorted((s * (breit - .06), s * (breit + .02))))
            for t in (-.53, .53):
                klotz(g, rahmen, x + t - .025, x + t + .025, r + .24, y_kasten + .02, *sorted((s * (breit - .06), s * (breit + .02))))
        klotz(g, 'TwSchwarz', x - q * .28 - .30, x - q * .28 + .30, r - .24, r + .20, -.52, .52)
    for s in (1, -1):
        klotz(g, rahmen, -a / 2 - .55, a / 2 + .55, r + .02, r + .11, *sorted((s * (breit - .10), s * (breit - .03))))
        klotz(g, rahmen, -a / 2 + r + .12, a / 2 - r - .12, r - .14, r - .06, *sorted((s * (breit - .10), s * (breit - .03))))
        if schutz:
            klotz(g, rahmen, -a / 2 - .72, a / 2 + .72, .11, .27, *sorted((s * 1.00, s * 1.035)))
            for x in (-a / 2 - .5, 0, a / 2 + .5):
                klotz(g, rahmen, x - .03, x + .03, .20, r + .06, *sorted((s * (breit - .03), s * 1.0)))
    klotz(g, 'TwSchwarz', -.42, .42, .34, .72, -.62, .62)
    if not lmlib.GROB:
        for z in (-.30, .30):
            stange(g, rahmen, [(-a / 2 - .3, .32, z), (a / 2 + .3, .32, z)], .018, 5)


def drehgestell(g, x, a, r, rahmen='TwRahmen', rahmenhoch=.0):
    for q in (-1, 1):
        for s in (1, -1):
            wagenrad(g, x + q * a / 2, r, s, rahmen, .10, 24)
        klotz(g, 'TwSchwarz', x + q * (a / 2 - .32) - .24, x + q * (a / 2 - .32) + .24, .18, .50, -.55, .55)
    for s in (1, -1):
        Z = sorted((s * .84, s * .95))
        klotz(g, rahmen, x - a / 2 - .18, x + a / 2 + .18, r - .02, r + .12, *Z)
        for q in (-1, 1):
            klotz(g, rahmen, x + q * a / 2 - .14, x + q * a / 2 + .14, r - .13, r + .10, *sorted((s * .82, s * 1.0)))
            if not lmlib.GROB:
                w = Wand([(x - 1, s * 1.0), (x + 1, s * 1.0)]) if s > 0 else Wand([(x + 1, s * 1.0), (x - 1, s * 1.0)])
                g.scheibe(w, 1.0 + q * a / 2 * s, r, [(.08, 0), (.07, .02), (0, .025)], 10, rahmen, **N0)
        klotz(g, rahmen, x - .30, x + .30, .16, r + .06, *Z)
        klotz(g, rahmen, x - a / 2 + r + .05, x + a / 2 - r - .05, .085, .15, *sorted((s * .66, s * .80)))      # Schienenbremse
        if not lmlib.GROB:
            for t in (-.16, .16):
                g.lathe('TwSchwarz', (x + t, s * .90), [(.075, r + .10), (.075, r + .30)], 10, **N0)
    klotz(g, rahmen, x - .22, x + .22, r - .05, .74, -.90, .90)


def kupplung(g, x, q=1, y=.46, mat='TwSchwarz'):
    """Trichterkupplung mit Zugstange, dazu das Kabel der Lichtleitung"""
    if lmlib.GROB:
        return
    klotz(g, mat, *sorted((x - .50 * q, x + .26 * q)), y - .035, y + .035, -.035, .035)
    for d, b in ((.24, .055), (.30, .075), (.36, .095)):
        klotz(g, mat, *sorted((x + d * q, x + (d + .07) * q)), y - b, y + b, -b, b)
    klotz(g, 'TwStahl', *sorted((x + .43 * q, x + .436 * q)), y - .06, y + .06, -.06, .06)


def steckdose(g, x, y, z, q=1):
    if lmlib.GROB:
        return
    dreh_x(g, 'TwSchwarz', [(x, .05), (x + .06 * q, .05), (x + .07 * q, .035), (x + .07 * q, 0)], y, z, 10)
    stange(g, 'TwSchwarz', [(x + .05 * q, y - .02, z), (x + .09 * q, y - .16, z + .05), (x + .05 * q, y - .24, z + .16), (x + .03 * q, y - .12, z + .24)], .014)


# --- Einrichtung ---------------------------------------------------------------------------------------------------------------

def holzbank(g, x, z0, z1, y, q, mat, fuss='TwSchwarz', rueck=True):
    """Querbank mit geschweifter Lattenlehne, Sitzfläche ab x in Blickrichtung q"""
    X = lambda d: x + d * q
    prisma(g, mat, [(X(0), y + .40), (X(.20), y + .385), (X(.20), y + .415), (X(0), y + .43)], z0, z1)
    prisma(g, mat, [(X(.20), y + .385), (X(.40), y + .425), (X(.42), y + .40), (X(.42), y + .43), (X(.40), y + .455), (X(.20), y + .415)][:2] + [(X(.40), y + .455), (X(.20), y + .415)], z0, z1)
    if rueck:
        prisma(g, mat, [(X(0), y + .43), (X(.03), y + .43), (X(-.01), y + .66), (X(-.04), y + .66)], z0, z1)
        prisma(g, mat, [(X(-.01), y + .66), (X(-.04), y + .66), (X(-.075), y + .87), (X(-.045), y + .87)], z0, z1)
    for z in (z0 + .06, z1 - .06):
        prisma(g, fuss, [(X(.04), y), (X(.08), y), (X(.10), y + .40), (X(.02), y + .40)], z - .015, z + .015)
        prisma(g, fuss, [(X(.30), y), (X(.34), y), (X(.36), y + .41), (X(.28), y + .41)], z - .015, z + .015)
    if rueck:
        zi = min((z0, z1), key=abs)
        stange(g, 'TwMessing', [(X(-.05), y + .84, zi), (X(-.02), y + .95, zi), (X(.05), y + .95, zi), (X(.07), y + .80, zi)], .011)


def polstersitz(g, x, z0, z1, y, q, mat, holm='TwChrom'):
    """Kunstledersitz auf Rohrgestell mit Griffbügel über der Lehne"""
    X = lambda d: x + d * q
    prisma(g, mat, [(X(.02), y + .37), (X(.42), y + .39), (X(.43), y + .44), (X(.38), y + .465), (X(.02), y + .43)], z0, z1)
    prisma(g, mat, [(X(.0), y + .44), (X(.06), y + .44), (X(-.02), y + .82), (X(-.07), y + .82)], z0, z1)
    prisma(g, 'TwInnen', [(X(-.012), y + .44), (X(.0), y + .44), (X(-.07), y + .82), (X(-.082), y + .82)], z0, z1)
    stange(g, holm, [(X(-.02), y + .46, z0 + .02), (X(-.08), y + .86, z0 + .02), (X(-.085), y + .90, z0 + .06), (X(-.085), y + .90, z1 - .06), (X(-.08), y + .86, z1 - .02), (X(-.02), y + .46, z1 - .02)], .012)
    for z in (z0 + .05, z1 - .05):
        stange(g, holm, [(X(.05), y + .38, z), (X(.03), y, z)], .012, 5)
        stange(g, holm, [(X(.36), y + .39, z), (X(.38), y, z)], .012, 5)


def laengsbank(g, x0, x1, z, y, q, mat):
    """Holzbank unter den Fenstern, Lehne an der Wand; q = Seite"""
    Z = lambda d: q * (z - d)
    prisma(g, mat, [(Z(.02), y + .86), (Z(.045), y + .86), (Z(.10), y + .46), (Z(.06), y + .46)], x0, x1, 'x')
    for d0, d1, h0, h1 in ((.07, .24, .43, .405), (.24, .42, .405, .43), (.42, .47, .43, .40)):
        prisma(g, mat, [(Z(d0), y + h0 - .03), (Z(d1), y + h1 - .03), (Z(d1), y + h1), (Z(d0), y + h0)], x0, x1, 'x')
    prisma(g, mat, [(Z(.38), y), (Z(.40), y), (Z(.42), y + .38), (Z(.40), y + .38)], x0, x1, 'x')


def fahrschalter(g, x, z, y, q, mat, art='alt'):
    """Fahrschalter mit Kurbel; q: Blickrichtung des Fahrers. alt = runder Kasten, neu = schmaler Kasten"""
    if lmlib.GROB:
        return
    if art == 'alt':
        g.lathe(mat, (x, z), [(.19, y), (.19, y + .92), (.205, y + .93), (.205, y + .97)], 20, **N0)
        g.lathe('TwMessing', (x, z), [(.205, y + .97), (.19, y + .99), (0, y + .99)], 20, **N0)
    else:
        klotz(g, mat, x - .15, x + .15, y, y + .95, z - .17, z + .17)
        klotz(g, 'TwSchwarz', x - .16, x + .16, y + .95, y + .98, z - .18, z + .18)
    g.lathe('TwMessing', (x, z), [(.03, y + .98), (.03, y + 1.05), (0, y + 1.055)], 10, **N0)
    stange(g, 'TwMessing', [(x, y + 1.04, z), (x - .16 * q, y + 1.05, z + .10)], .014)
    g.lathe('TwHolzDunkel', (x - .16 * q, z + .10), [(.02, y + 1.05), (.026, y + 1.12), (.018, y + 1.17), (0, y + 1.175)], 10, **N0)
    g.lathe('TwMessing', (x + .08 * q, z - .11), [(.02, y + .98), (.02, y + 1.03), (0, y + 1.03)], 8, **N0)


def handbremse(g, x, z, y, q=1):
    if lmlib.GROB:
        return
    g.lathe('TwSchwarz', (x, z), [(.09, y), (.05, y + .04), (.028, y + .08), (.028, y + .98), (.05, y + 1.0), (.03, y + 1.04), (0, y + 1.04)], 10, **N0)
    stange(g, 'TwStahl', [(x, y + 1.02, z), (x - .22 * q, y + 1.06, z - .06)], .015)
    g.lathe('TwHolzDunkel', (x - .22 * q, z - .06), [(.022, y + 1.06), (.026, y + 1.13), (.018, y + 1.19), (0, y + 1.19)], 10, **N0)


def decke_ueber(g, x, y, z, sonst=.13):
    # Höhe der nächsten Fläche senkrecht über dem Punkt im Dachnetz, damit Halter und Pfosten nicht frei in der Luft enden
    best = None
    for V, N, U, C, F in g.merge().values():
        a, b, c = (np.asarray(V)[np.asarray(F)[:, i]] for i in range(3))
        d = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
        gut = np.abs(d) > 1e-9
        a, b, c, d = a[gut], b[gut], c[gut], d[gut]
        s = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / d
        t = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / d
        h = s * a[:, 1] + t * b[:, 1] + (1 - s - t) * c[:, 1]
        h = h[(s >= 0) & (t >= 0) & (s + t <= 1) & (h > y + .03)]
        if len(h) and (best is None or h.min() < best):
            best = float(h.min())
    return y + sonst if best is None or best > y + .75 else best + .006


def haltestangen(g, dachnetz, x0, x1, y, z, mat='TwMessing', riemen=True, leder='TwLeder'):
    if lmlib.GROB:
        return
    X = np.linspace(x0 + .1, x1 - .1, max(2, int((x1 - x0) / 1.4)))
    H = {(x, q): decke_ueber(dachnetz, x, y, q * (z + .02)) for x in X for q in (1, -1)}
    for q in (1, -1):
        stange(g, mat, [(x0, y, q * z), (x1, y, q * z)], .014)
        n = max(2, int((x1 - x0) / .62))
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n
            if riemen:
                klotz(g, leder, x - .014, x + .014, y - .20, y + .012, q * z - .004, q * z + .004)
                stange(g, leder, [(x, y - .19, q * z - .055), (x, y - .235, q * z - .045), (x, y - .25, q * z), (x, y - .235, q * z + .045), (x, y - .19, q * z + .055), (x, y - .19, q * z - .055)], .009, 5)
        for x in X:
            # Zwischenpunkt kurz unter der Decke: Das Ende steckt im dunklen Dachhohlraum und färbte sonst den ganzen Halter schwarz
            stange(g, mat, [(x, y, q * z), (x, H[x, q] - .04, q * (z + .02)), (x, H[x, q], q * (z + .02))], .009, 5)
            flansch(g, mat, x, H[x, q], q * (z + .02))


def deckenlampen(g, X, y, r=.10, art='rund', laenge=.9):
    if lmlib.GROB:
        return
    for x in X:
        if art == 'rund':
            g.lathe('TwMessing', (x, 0), [(r + .015, y), (r + .015, y - .02), (r, y - .03)], 14, **N0)
            g.lathe('TwLampe', (x, 0), [(r, y - .03), (r * .7, y - .075), (0, y - .09)][::-1], 14, **N0)
        else:
            klotz(g, 'TwLampe', x - laenge / 2, x + laenge / 2, y - .055, y - .01, -.055, .055)


def kol_wand(g, w, s0, s1, y0, y1, d=0.0):
    S = [s0] + [c for c in w.c[1:-1] if s0 < c < s1] + [s1]
    P = [w.xz(s, d) for s in S]
    for a, b in zip(P, P[1:]):
        q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def kol_kasten(g, x0, x1, z0, z1, y0, y1):
    g.kol([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1)
