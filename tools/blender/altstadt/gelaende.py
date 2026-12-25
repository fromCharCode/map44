"""Geländehöhen des Spiels (Raster 1 m, Höhe über BASE_HEIGHT) für Prüfung und Backen.

hoehe() liest das Rohraster, Feld() ein Fenster mit den Korrekturen aus altstadt.gd (GELAENDE), wie es im Spiel ankommt."""
import json
import os
import re
import numpy as np
DATA = os.environ.get('MAP44_DATA', os.path.expanduser('~/Library/Application Support/Godot/app_userdata/Dresden/data'))
_c = {}


def _kachel(e, n):
    k = f'{e}_{n}'
    if k not in _c:
        p = os.path.join(DATA, 'tiles', k, 'terrain.f32')
        _c[k] = np.memmap(p, '<f4', 'r', shape=(2000, 2000)) if os.path.exists(p) else None
    return _c[k]


def hoehe(x, z):
    E, N = x + 411000.0, 5656200.0 - z
    e, n = int(E // 2000) * 2, int(N // 2000) * 2
    T = _kachel(e, n)
    if T is None:
        return 0.0
    c, r = np.clip(E - e * 1000 - .5, 0, 1998.99), np.clip((n + 2) * 1000 - N - .5, 0, 1998.99)
    i, j = int(r), int(c)
    a, b = r - i, c - j
    return float((T[i, j] * (1 - b) + T[i, j + 1] * b) * (1 - a) + (T[i + 1, j] * (1 - b) + T[i + 1, j + 1] * b) * a)


GD = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', 'godot', 'scripts', 'altstadt.gd')


def vorgaben():
    t = open(GD).read()
    t = t[t.index('# GELAENDE ANFANG'):t.index('# GELAENDE ENDE')]
    t = t[t.index('{'):]
    t = re.sub(r'#.*', '', t)
    return json.loads(re.sub(r',(\s*[\]}])', r'\1', t))


def _innen(P, x, z):
    c = np.zeros(np.shape(x), bool)
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        if z0 != z1:
            c ^= ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / (z1 - z0) + x0)
    return c


class Feld:
    """korrigiertes Geländefenster; gleiche Regeln wie Altstadt._gelaende in altstadt.gd"""

    def __init__(self, x0, z0, x1, z1, gang=False, punkte=True):
        self.x0, self.z0 = int(np.floor(x0)), int(np.floor(z0))
        nx, nz = int(np.ceil(x1)) - self.x0, int(np.ceil(z1)) - self.z0
        self.X, self.Z = np.meshgrid(self.x0 + np.arange(nx) + .5, self.z0 + np.arange(nz) + .5)
        self.h = np.array([[hoehe(x, z) for x in self.X[0]] for z in self.Z[:, 0]])
        V = vorgaben()
        for f in V['flaechen']:
            m = _innen(f['poly'], self.X, self.Z)
            (ax, az), (bx, bz) = f['achse']
            t = np.clip(((self.X - ax) * (bx - ax) + (self.Z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
            self.h[m] = (f['y'][0] + (f['y'][1] - f['y'][0]) * t)[m]
        for w in V['mauern']:
            P = np.array(w['linie'], float)
            alt = self.h.copy()
            for kappen in (False, True):            # Kappen zuletzt, siehe Altstadt._anpassen
                for a, b in zip(P, P[1:]):
                    L = np.hypot(*(b - a))
                    t = (b - a) / L
                    s, d = (self.X - a[0]) * t[0] + (self.Z - a[1]) * t[1], -(self.X - a[0]) * t[1] + (self.Z - a[1]) * t[0]
                    m = (s >= -.5) & (s <= L + .5) & (d > -3.6) & (d < 4.0) & ((d > -1.45) == kappen)
                    for j, i in np.argwhere(m):
                        p = a + t * min(max(s[j, i], 0), L)
                        if kappen:
                            y = min(alt[j, i], self._lies(alt, p[0] - t[1] * w.get('vorn', 5), p[1] + t[0] * w.get('vorn', 5)))
                            self.h[j, i] = min(y, self.h[j, i])
                        else:
                            self.h[j, i] = max(self.h[j, i], self._lies(alt, p[0] + t[1] * w.get('hinten', 4.5), p[1] - t[0] * w.get('hinten', 4.5)))

        for x, z, y in V.get('kappen', ()) if punkte else ():        # einzelne Zellen unter Stufen und Belägen, nur absenken
            i, j = z - self.z0, x - self.x0
            if 0 <= i < self.h.shape[0] and 0 <= j < self.h.shape[1]:
                self.h[i, j] = min(self.h[i, j], y / 100)

        for q in V['gaenge'] if gang else ():       # Kollisionsraster: Durchfahrten auf Fahrbahnhöhe
            a, b = np.array(q['a'][:2]), np.array(q['b'][:2])
            L = np.hypot(*(b - a))
            t = (b - a) / L
            s, d = (self.X - a[0]) * t[0] + (self.Z - a[1]) * t[1], (self.X - a[0]) * t[1] - (self.Z - a[1]) * t[0]
            y = q['a'][2] + (q['b'][2] - q['a'][2]) * np.clip(s / L, 0, 1)
            m = (s > -1) & (s < L + 1) & (np.abs(d) < q['breite'] / 2 + .8)
            self.h[m] = np.minimum(self.h, y)[m]

    def _lies(self, h, x, z):
        c, r = np.clip(x - self.x0 - .5, 0, h.shape[1] - 1.001), np.clip(z - self.z0 - .5, 0, h.shape[0] - 1.001)
        i, j = int(r), int(c)
        a, b = r - i, c - j
        return float((h[i, j] * (1 - b) + h[i, j + 1] * b) * (1 - a) + (h[i + 1, j] * (1 - b) + h[i + 1, j + 1] * b) * a)

    def __call__(self, x, z):
        return self._lies(self.h, x, z)


_felder = {}


def belag(x, z, k=64):
    """Höhe des korrigierten Geländes an einem Punkt, wie es im Spiel ankommt (Fenster werden zwischengespeichert)"""
    i, j = int(np.floor(x / k)), int(np.floor(z / k))
    if (i, j) not in _felder:
        _felder[i, j] = Feld(i * k - 9, j * k - 9, (i + 1) * k + 9, (j + 1) * k + 9)
    F = _felder[i, j]
    return F._lies(F.h, x, z)
