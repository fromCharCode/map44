"""Ersetzt im Bauablauf der Wahrzeichen (landmarks/build.py, altstadt/build_alt.py) alles, was Blender braucht, durch NumPy.

Vor build_alt laden, danach einrichten(build_alt, stufen) aufrufen. Ersetzt werden
  * das Backen der Verdeckung: Strahlen durch ein Voxelgitter mit drei Rasterstufen, gleiche Reichweite wie in build.py (3,5 m),
  * das Verringern der Figuren: Eckpunkte in Zellen zusammenziehen, je Zelle an der Stelle des kleinsten Fehlers (Quadriken nach Lindstrom),
  * die Suche nach den nächsten Eckpunkten für die Fernstufen.
Anstrahlung wird nicht gerechnet: Bauten mit Strahlern brauchen weiter Blender.
"""
import math
import sys
import types

import numpy as np

RICHTUNGEN = 96
REICHWEITE = 3.5


def platzhalter():
    """leere Module, damit die Skripte der Wahrzeichen sich laden lassen"""
    for nm in ('bpy', 'mathutils', 'mathutils.kdtree'):
        sys.modules.setdefault(nm, types.ModuleType(nm))
    sys.modules['mathutils.kdtree'].KDTree = Baum
    sys.modules['mathutils'].kdtree = sys.modules['mathutils.kdtree']


# ---------------------------------------------------------------- nächste Eckpunkte
class Raster:
    """Punkte in Würfelzellen, sucht die k nächsten für viele Stellen auf einmal"""

    def __init__(self, P, h=None):
        self.P = np.asarray(P, float)
        self.lo = self.P.min(0)
        g = np.ptp(self.P, axis=0)
        self.h = h or max(1e-6, float(g.max()) / 60)
        self.ab = {}

    def _stufe(self, h):
        if h not in self.ab:
            c = np.floor((self.P - self.lo) / h).astype(np.int64) + 2
            n = c.max(0) + 4
            key = (c[:, 0] * n[1] + c[:, 1]) * n[2] + c[:, 2]
            o = np.argsort(key, kind='stable')
            self.ab[h] = (key[o], o, n)
        return self.ab[h]

    def suche(self, Q, k):
        """-> Nummern und Abstände (Stellen x k)"""
        Q = np.asarray(Q, float)
        k = min(k, len(self.P))
        J, D = np.zeros((len(Q), k), int), np.full((len(Q), k), np.inf)
        offen, h = np.arange(len(Q)), self.h
        nb = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)])
        while len(offen):
            key, o, n = self._stufe(h)
            rest = []
            for t in np.array_split(offen, max(1, len(offen) // 3000)):
                c = np.floor((Q[t] - self.lo) / h).astype(np.int64) + 2
                C = c[:, None] + nb[None]
                gut = ((C >= 0) & (C < n)).all(-1)
                kk = np.where(gut, (C[..., 0] * n[1] + C[..., 1]) * n[2] + C[..., 2], -1)
                a, b = np.searchsorted(key, kk, 'left'), np.searchsorted(key, kk, 'right')
                m = (b - a).ravel()
                q = np.repeat(np.repeat(np.arange(len(t)), 27), m)
                j = o[np.repeat(a.ravel() - (np.cumsum(m) - m), m) + np.arange(m.sum())]
                d = np.linalg.norm(self.P[j] - Q[t][q], axis=1)
                s = np.lexsort((d, q))
                q, j, d = q[s], j[s], d[s]
                erst = np.searchsorted(q, np.arange(len(t)))
                anz = np.bincount(q, minlength=len(t))
                fertig = anz >= k
                f = np.where(fertig)[0]
                ii = erst[f][:, None] + np.arange(k)
                # sicher ist ein Treffer nur, wenn der k-te näher liegt als der Rand der durchsuchten Zellen
                ok = (d[ii[:, -1]] <= h) if len(f) else np.zeros(0, bool)
                J[t[f[ok]]], D[t[f[ok]]] = j[ii[ok]], d[ii[ok]]
                nein = np.ones(len(t), bool)
                nein[f[ok]] = False
                rest.append(t[nein])
            offen, h = np.concatenate(rest), h * 2
        return J, D


class Baum:
    """Schnittstelle von mathutils.kdtree, soweit stufen.py sie benutzt; gesucht wird stapelweise über Raster"""

    def __init__(self, n):
        self.P = np.zeros((n, 3))

    def insert(self, p, i):
        self.P[i] = p

    def balance(self):
        self.r = Raster(self.P)

    def find(self, p):
        j, d = self.r.suche(np.array([p]), 1)
        return self.P[j[0, 0]], int(j[0, 0]), float(d[0, 0])


class Naechste:
    """wie stufen.Naechste, alle Stellen in einem Zug"""

    def __init__(self, V, N, W):
        self.N, self.W, self.r = N, W, Raster(V, .4)

    def __call__(self, V, N, k=6):
        j, d = self.r.suche(V, k)
        g = np.maximum(.02, np.einsum('ijk,ik->ij', self.N[j], N)) ** 2 / (d * d + .01)
        return np.einsum('ij,ijk->ik', g, self.W[j]) / g.sum(1)[:, None]


# ---------------------------------------------------------------- Netze verringern
def _zellen(v, f, h, lo):
    c = np.floor((v - lo) / h).astype(np.int64)
    _, inv = np.unique(c @ np.array([1 << 40, 1 << 20, 1]), return_inverse=True)
    inv = inv.ravel()
    F = inv[f]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    if len(F):
        F = F[np.unique(np.sort(F, 1), axis=0, return_index=True)[1]]
    return inv, F


def verringern(v, f, ziel):
    """höchstens rund 'ziel' Dreiecke: Zellgröße suchen, je Zelle ein Punkt mit kleinstem Abstand zu allen Dreiecksebenen darin"""
    v, f = np.asarray(v, float), np.asarray(f)
    if len(f) <= ziel:
        return v, f
    lo = v.min(0) - 1e-6
    a, b, gut = np.ptp(v, axis=0).max() / 400, np.ptp(v, axis=0).max() / 3, None
    for _ in range(12):
        h = math.sqrt(a * b)
        inv, F = _zellen(v, f, h, lo)
        if len(F) > ziel:
            a = h
        else:
            b = h
            if len(F):
                gut = h, inv, F
    if gut is None:
        return v, f
    h, inv, F = gut
    n = inv.max() + 1
    zahl = np.bincount(inv, minlength=n)
    m = np.stack([np.bincount(inv, v[:, i], n) / zahl for i in range(3)], 1)
    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    A, B = np.zeros((n, 3, 3)), np.zeros((n, 3))
    for e in range(3):
        z = inv[f[:, e]]
        d = np.einsum('ij,ij->i', g, v[f[:, 0]] - m[z])
        for i in range(3):
            B[:, i] += np.bincount(z, g[:, i] * d, n)
            for j in range(3):
                A[:, i, j] += np.bincount(z, g[:, i] * g[:, j], n)
    sp = np.trace(A, axis1=1, axis2=2)
    A += np.eye(3) * (.02 * sp + 1e-30)[:, None, None]
    x = np.linalg.solve(A, B[..., None])[..., 0]
    l = np.linalg.norm(x, axis=1)
    x *= np.minimum(1, .75 * h / np.maximum(l, 1e-12))[:, None]
    u, i = np.unique(F, return_inverse=True)
    return (m + x)[u], i.reshape(-1, 3)


# ---------------------------------------------------------------- Verdeckung
def flaechenpunkte(V, F, ab):
    """Punkte im Abstand von höchstens rund 'ab' auf allen Dreiecken, stückweise"""
    P = V[F]
    k = np.maximum(1, np.ceil(np.max(np.linalg.norm(P - np.roll(P, 1, 1), axis=2), axis=1) / ab)).astype(int)
    for n in np.unique(k):
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing='ij')
        w = i + j <= n
        g = np.stack([n - i[w] - j[w], i[w], j[w]], 1) / n
        T = P[k == n]
        for t in np.array_split(T, max(1, len(T) * len(g) // 2000000 + 1)):
            if len(t):
                yield np.einsum('pk,tki->tpi', g, t).reshape(-1, 3)


class Himmel:
    """Belegtes Gitter mit drei Rasterstufen; frei(P, N) = Anteil des Himmels je Stelle, nach dem Kosinus gewichtet, Hindernisse bis 'weite'"""

    def __init__(self, netze, weite=REICHWEITE, h=.10, box=None):
        lo = np.min([V.min(0) for V, _ in netze[:1]], 0) if box is None else box[0]
        hi = np.max([V.max(0) for V, _ in netze[:1]], 0) if box is None else box[1]
        self.h, self.weite = h, weite
        self.lo = lo - weite - 6 * h
        n = (np.ceil((hi - lo + 2 * weite + 12 * h) / h / 4) * 4).astype(int)
        occ = np.zeros(n, bool)
        for V, F in netze:
            for P in flaechenpunkte(V, F, h * .8):
                c = np.floor((P - self.lo) / h).astype(np.int32)
                c = c[((c >= 0) & (c < n)).all(1)]
                occ[c[:, 0], c[:, 1], c[:, 2]] = True
        self.occ = [occ]
        for _ in range(2):
            o = self.occ[-1]
            self.occ.append(o.reshape(o.shape[0] // 2, 2, o.shape[1] // 2, 2, o.shape[2] // 2, 2).any((1, 3, 5)))
        # Schritte entlang des Strahls: fein nah am Punkt, gröber mit der Entfernung
        s = [(0, h * q) for q in (1, 2, 3, 4)] + [(1, h * q) for q in (5.5, 7.5, 9.5, 11.5)]
        t = 14.5 * h
        while t < weite:
            s.append((2, t))
            t += 4 * h
        self.schritte = s
        i = np.arange(RICHTUNGEN) + .5
        y, a = 1 - 2 * i / RICHTUNGEN, math.pi * (1 + 5 ** .5) * i
        r = np.sqrt(1 - y * y)
        self.R = np.stack([r * np.cos(a), y, r * np.sin(a)], 1).astype(np.float32)

    def frei(self, P, N):
        P0 = ((np.asarray(P) + np.asarray(N) * 1.1 * self.h - self.lo) / self.h).astype(np.float32)
        N = np.asarray(N, np.float32)
        summe, gew = np.zeros(len(P0), np.float32), np.zeros(len(P0), np.float32)
        flach = [(o.ravel(), np.array([o.shape[1] * o.shape[2], o.shape[2], 1], np.int64), np.array(o.shape)) for o in self.occ]
        for d in self.R:
            c = N @ d
            i = np.where(c > .12)[0]
            if not len(i):
                continue
            p, zu = P0[i], np.zeros(len(i), bool)
            for st, t in self.schritte:
                o, m, n = flach[st]
                q = ((p + d * np.float32(t / self.h)) * np.float32(.5 ** st)).astype(np.int32)
                np.clip(q, 0, n - 1, out=q)
                zu |= o[q[:, 0] * m[0] + q[:, 1] * m[1] + q[:, 2]]
            summe[i] += np.where(zu, 0, c[i])
            gew[i] += c[i]
        return np.clip(summe / np.maximum(gew, 1e-6) / .97, 0, 1).astype(float)


# ---------------------------------------------------------------- Einbau in den Ablauf
class _Objekt:
    def __init__(self, name, V, F):
        self.name, self.V, self.F, self.N = name, np.asarray(V, float), np.asarray(F), None


def einrichten(build_alt, stufen, figuren):
    build, szene = build_alt.build, []

    def leeren():
        szene.clear()
        licht = types.SimpleNamespace(distance=REICHWEITE)
        return types.SimpleNamespace(world=types.SimpleNamespace(light_settings=licht, color=(0, 0, 0)))

    def netz_objekt(name, V, F):
        szene.append(_Objekt(name, V, F))
        return szene[-1]

    def normalen_setzen(ob, N):
        ob.N = N

    cache = {}

    def backen(ob, art, proben, **k):
        if art != 'AO':
            return np.zeros(len(ob.V))
        if 'h' not in cache:
            # Messdreiecke werfen keinen Schatten. Der Bau steht zuerst, er bestimmt den Ausschnitt des Gitters
            L = [(q.V, q.F) for q in szene if q.name != 'mess']
            cache['h'] = Himmel(L)
        if ob.name == 'mess':
            P = ob.V.reshape(-1, 3, 3)
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            n /= np.maximum(1e-30, np.linalg.norm(n, axis=1, keepdims=True))
            return np.repeat(cache['h'].frei(P.mean(1), n), 3)
        return cache['h'].frei(ob.V, ob.N)

    def figuren_bauen():
        geo, nutz = build_alt.AKT['geo'], {}
        for nm, p, yaw, s in geo.inst:
            nutz[nm] = max(nutz.get(nm, 0), s)
        out = {}
        for nm, gr in sorted(nutz.items()):
            fn = figuren.FIGUREN[nm]
            V, N, F = figuren.netz(fn, 130)
            V, F = verringern(V, F, getattr(fn, 'tris', build_alt.tris(gr)))
            N = figuren.normalen(fn, V)
            g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            um = np.einsum('ij,ij->i', g, N[F].sum(1)) < 0
            F[um] = F[um][:, [0, 2, 1]]
            C = np.ones((len(V), 4))
            C[:, 0] = Himmel([(V, F)], weite=.5, h=.016).frei(V, N)
            C[:, 1], C[:, 2], C[:, 3] = 0, .82, 0
            out[nm] = V, N, F, C
            print(f'   Figur {nm}: {len(F)} Dreiecke', flush=True)
        cache.clear()
        return out

    boden = build_alt.netz_objekt                      # legt das echte Gelände unter den Bau
    build_alt._netz = netz_objekt
    build.netz_objekt, build.leeren, build.normalen_setzen, build.backen, build.figuren_bauen = boden, leeren, normalen_setzen, backen, figuren_bauen
    build_alt.ausduennen = stufen.ausduennen = verringern
    stufen.Naechste = Naechste
