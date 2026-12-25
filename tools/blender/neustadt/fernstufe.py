"""Fernstufen der Neustadt: Dreieckszahl der Figuren nach ihrer Ansichtsfläche und eine grobe Form der Kapitelle.

landmarks/stufen.py und lmlib.py gehören allen Bauten der Stadt, deshalb liegen die Ergänzungen hier.
"""
import numpy as np

import lmlib

KANTE = .17                                         # Kantenlänge der Figurendreiecke in der Fernstufe: ab 70 m rund zwei Bildpunkte


class Fernfiguren(dict):
    """Figuren für die Fernstufen. stufen.py zählt nach der Höhe und greift Normale und Verdeckung am nächsten Punkt ab: Ein 13 m breites
    Giebelrelief bekam so viele Dreiecke wie ein Standbild, und eine einzelne tiefe Falte färbte ein ganzes Dreieck schwarz.
    Hier zählt die Ansichtsfläche, und beide Werte sind über die Umgebung gemittelt"""

    def __init__(self, figs, fest=None):
        super().__init__()
        self.figs, self.fest = figs, fest

    def __missing__(self, nm):
        v = self.figs[nm]
        self[nm] = (v[0],) + self._mitteln(*v)
        return self[nm]

    @staticmethod
    def _mitteln(v, n, f, c):
        from scipy.spatial import cKDTree
        z = np.unique(np.floor(v / (KANTE * .6)).astype(int), axis=0, return_inverse=True)[1].ravel()
        k = np.maximum(1, np.bincount(z))[:, None]
        summe = lambda w: np.stack([np.bincount(z, w[:, i]) for i in range(w.shape[1])], 1)
        m, nm, cm = summe(v) / k, summe(n), summe(c.astype(float)) / k
        d, j = cKDTree(m).query(v, min(4, len(m)))
        d, j = d.reshape(len(v), -1), j.reshape(len(v), -1)
        g = 1 / (d * d + 1e-4)
        g /= g.sum(1, keepdims=True)
        nn, cc = np.einsum('ij,ijk->ik', g, nm[j] / np.maximum(1e-9, np.linalg.norm(nm[j], axis=2, keepdims=True))), np.einsum('ij,ijk->ik', g, cm[j])
        l = np.linalg.norm(nn, axis=1, keepdims=True)
        gut = (l > .35) & (np.einsum('ij,ij->i', nn, n)[:, None] > 0)                    # dünne Teile: die Seiten heben sich auf
        return np.where(gut, nn / np.maximum(1e-9, l), n), f, cc

    def __getitem__(self, nm):
        w = super().__getitem__(nm)
        self.jetzt = w
        return w

    def ziel(self, hoehe):
        if self.fest:
            return self.fest if hoehe > 1.2 else 60
        b, h, t = np.ptp(self.jetzt[0], axis=0)
        s = hoehe / h
        return int(min(5000, max(40, 1.7 * max(b, t) * h * s * s / (KANTE * KANTE / 2))))


_kapitell = lmlib.Geo.capital


def capital(self, w, s, y0, h, wd, p, mat='Stone', full=True, rund=False, **k):
    """Aus der Ferne blieb vom Kapitell ein glatter Trichter, in der Weitstufe eine Lücke unter dem Gebälk. Zwei Wülste für die Blattkränze,
    Eckvoluten und Deckplatte geben den Umriss wieder"""
    if not lmlib.GROB or wd < .4:
        return _kapitell(self, w, s, y0, h, wd, p, mat, full, rund, **k)
    k.setdefault('ash', 0.0)
    r, e = wd / 2, wd * .17
    vorn, hinten = (p + r, p - r) if rund else (p, 0)
    if lmlib.FLACH:
        self.box(w, s - r * 1.15, s + r * 1.15, y0 - .02 * h, y0 + h, hinten, vorn + r * .15, mat, faces='flrb' if not rund else 'flrtb', **k)
        return
    P = [(.98, 0), (1.24, .36), (1.02, .43), (1.34, .67), (1.08, .74), (1.16, .86)]
    if rund:
        self.lathe(mat, (s, p), [(r * a, y0 + b * h) for a, b in P], 10, w=w, **k)
    else:
        self.sweep(mat, [(s - r, 0), (s - r, p), (s + r, p), (s + r, 0)], [((a - 1) * r, y0 + b * h) for a, b in P], w=w, **k)
    for q in (-1, 1):
        c = s + q * (r + e * .35)
        self.box(w, c - e, c + e, y0 + .58 * h, y0 + .87 * h, vorn - .3 * wd if rund else 0, vorn + e * .9, mat, faces='flrb', **k)
    self.box(w, s - r - e, s + r + e, y0 + .86 * h, y0 + h, hinten, vorn + e * .7, mat, faces='flrtb', **k)


_sweep = lmlib.Geo.sweep


def sweep(self, mat, path, prof, w=None, plane='h', **k):
    """Hohe Seitenflächen kleiner Rücksprünge bleiben stehen. lmlib lässt sie als zu kurz weg, dann klafft neben jedem Risalit ein Schlitz über
    die ganze Gebäudehöhe"""
    G = lmlib.GROB
    if G and plane == 'v' and np.ptp(np.asarray(path, float), axis=0).max() > 2 and np.ptp(np.asarray(prof, float), axis=0)[0] < .01 and .1 < np.ptp(np.asarray(prof, float), axis=0)[1] < G:
        path = lmlib._strecken(path, G * .4) if not k.get('closed') else path              # Laibungen großer Nischen
        lmlib.GROB = 0.0
        try:
            return _sweep(self, mat, path, prof, w=w, plane=plane, **k)
        finally:
            lmlib.GROB = G
    if not G or plane != 'h' or not .04 < np.ptp(np.asarray(path, float), axis=0).max() < G * 4 or np.ptp(np.asarray(prof, float)[:, 1]) < 2:
        return _sweep(self, mat, path, prof, w=w, plane=plane, **k)
    prof = [tuple(q) for q in lmlib._strecken(prof, G * .8)]
    lmlib.GROB = 0.0
    try:
        return _sweep(self, mat, path, prof, w=w, plane=plane, **k)
    finally:
        lmlib.GROB = G


_box = lmlib.Geo.box


def box(self, w, s0, s1, y0, y1, d0, d1, mat='Stone', faces='flrtb', c=0.0, **k):
    """Hohe Vorlagen behalten ihre Wangen. lmlib zeichnet flache Kästen nur von vorn, neben Lisenen blieb die Wand über die ganze Höhe offen"""
    G = lmlib.GROB
    if not G or not .1 < d1 - d0 < G or y1 - y0 < 2 or s1 - s0 < G or not set('lr') & set(faces):
        return _box(self, w, s0, s1, y0, y1, d0, d1, mat, faces, c, **k)
    lmlib.GROB = 0.0
    try:
        return _box(self, w, s0, s1, y0, y1, d0, d1, mat, faces, 0.0, **k)
    finally:
        lmlib.GROB = G


_balustrade = lmlib.Geo.balustrade


def balustrade(self, w, s0, s1, y0, h=1.05, dep=.34, d=0.0, step=.36, mat='Stone', r=.095, **k):
    """Weitstufe: geschlossene Brüstung, die dünnen Docken und Handläufe fielen sonst ganz weg"""
    if not lmlib.FLACH:
        return _balustrade(self, w, s0, s1, y0, h, dep, d, step, mat, r, **k)
    k.setdefault('ash', 0.0)
    self.box(w, s0, s1, y0, y0 + h, d - max(dep, .26) / 2, d + max(dep, .26) / 2, mat, faces='fbt', **k)


lmlib.Geo.capital, lmlib.Geo.sweep, lmlib.Geo.box, lmlib.Geo.balustrade = capital, sweep, box, balustrade
