"""Figuren der Villa Ilgen als Abstandsfunktionen: Grundlage für Reliefs, Greifen und Akrotere.

Bildmaß: X nach rechts vom Betrachter aus, Y hoch, Z zum Betrachter hin, in Metern. Die Bausteine aus tools/blender/carola/gestalt.py rechnen mit
Blick nach -z und +x nach links; q() setzt um. Alle Personen tragen lange Gewänder, auch wo die Vorbilder freier gestaltet sind.
"""
import ctypes as ct
import hashlib
import math
import os
import sys
import tempfile

import numpy as np

from netz import WURZEL, st

sys.path[:0] = [os.path.join(WURZEL, "tools", "blender", "carola"), os.path.join(WURZEL, "tools", "blender", "landmarks")]
import strahl  # noqa: E402

strahl.ersatz()
import figuren  # noqa: E402
from gestalt import (V3, Form, Lage, Person, bahn, blaetter, ein, ell, falte, figuren as _f, flussbart, glatt, kapsel, kasten, kette, laengs, locken, rot_x, rot_y, rot_z, smax, smin, straehne)  # noqa: E402,F401

KIND = dict(k=1.22, kopfmass=1.72, kurz=.92, saum=.75, weit=.016, aermel=.75, mehr=locken)
STUFE = (1.0, 0.16, 0.022)
GROB = (1.0, 2.2, 4.6)
KARTIERT = ("IlgenRelief", "IlgenReliefW", "IlgenGreif", "IlgenSchwarz")         # Werkstoffe, deren Normalen aus der Karte kommen


def q(X, Y, Z=0.0):
    """Bildmaß in das Maß der Figuren"""
    return V3(-X, Y, -Z)


def q_(p):
    return tuple(q(*p))


def fig(H, seed, B, C, arme, beine, K, art, quer=(-1, 0, 0), querb=(-1, 0, 0), klasse=Person, **kw):
    """Person der Größe H, Gelenke im Bildmaß. arme/beine: {1: rechts, -1: links von der Figur aus}"""
    f = lambda w: tuple((q(*w) / H).tolist())          # noqa: E731
    a = {s: (f(w[0]), f(w[1]), q_(w[2]), q_(w[3]), w[4]) for s, w in arme.items()}
    b = {s: (f(w[0]), f(w[1]), q_(w[2])) for s, w in beine.items()}
    return Lage(klasse(seed, f(B), f(C), a, b, f(K), art, quer=q_(quer), querb=q_(querb), **kw), (0, 0, 0), 0, H)


def leute(L, zelle=.0115, ziel=2400, kopfziel=1100, zk=.0062):
    return [(L, zelle, ziel), (Lage(L.fn.haupt(), L.o, -L.a, L.m), zk, kopfziel)]


class Flach:
    """drückt eine Form zur Wand hin zusammen, so wie der Bildhauer die Tiefe eines Reliefs verkürzt"""

    def __init__(self, fn, s):
        self.fn, self.s = fn, s
        self.lo, self.hi = fn.lo * V3(1, 1, s), fn.hi * V3(1, 1, s)

    def __call__(self, p):
        return self.fn(p / V3(1, 1, self.s)) * self.s


class Krieger(Person):
    """Brustpanzer mit Schuppen und Löwenmaske über dem langen Gewand, darunter Lederstreifen"""

    def rumpf(self, p):
        k, l = self.k, self.kurz
        t, b = (p - self.C) @ self.R[0], (p - self.B) @ self.R[1]
        m = np.stack([np.abs(t[:, 0]), t[:, 1], t[:, 2]], 1)
        r = ell(t, V3(0, -.01 * l, 0), V3(.108 * k, .130 * l, .080 * k))
        r = smin(r, kapsel(m, V3(.02, .082 * l, .004), V3(.106 * k, .072 * l, .004), .048 * k, .046 * k), .045)
        r = smin(r, ell(b, V3(0, .02, 0), V3(.094 * k, .095, .080 * k)), .06)
        r = r - .0050 * schuppen(np.arctan2(t[:, 0], -t[:, 2]) * .095, t[:, 1], .023) * glatt(.055, .045, t[:, 1])
        r = smin(r, np.maximum(np.abs(np.hypot(t[:, 0] / (.112 * k), t[:, 2] / (.084 * k)) - 1) * .09 - .006, np.abs(t[:, 1] - .060) - .006), .004)
        n = t - V3(0, .020, -.082 * k)                       # Maske auf der Brust
        nm = np.stack([np.abs(n[:, 0]), n[:, 1], n[:, 2]], 1)
        lo = smin(ell(n, V3(0, 0, 0), V3(.021, .024, .016)) - .0025 * np.cos(np.arctan2(n[:, 0], n[:, 1]) * 9), ell(n, V3(0, -.006, -.012), V3(.009, .010, .010)), .004)
        lo = smax(lo, -np.linalg.norm(nm - V3(.008, .005, -.018), axis=1) + .0042, .002)
        return smin(r, lo, .003)


def schuppen(u, w, g):
    """Schuppenreihen 0 bis 1, Spitze unten"""
    z = -w / g
    ro = np.floor(z)
    s = np.abs(np.mod(u / g + .5 * np.mod(ro, 2), 1) - .5) * 2
    return np.clip(1.15 * np.mod(z, 1) - .75 * s ** 2, 0, 1)


def feder(p, a, b, w, z, dick=.010, kipp=.22, kiel=.004):
    """einzelne Schwungfeder von a nach b (X, Y im Bildmaß), halbe Breite w, Lage z vor der Wand; kipp: Dachziegellage"""
    a, b = np.array([-a[0], a[1]]), np.array([-b[0], b[1]])
    L = np.linalg.norm(b - a)
    e = (b - a) / L
    r = p[:, :2] - a
    l, x = r @ e / L, r @ np.array([-e[1], e[0]])
    br = w * np.sqrt(np.clip(1 - np.clip((l - .5) / .5, 0, 1) ** 2.6, 0, 1)) * (.55 + .45 * np.clip(l / .3, 0, 1))
    y = np.abs(p[:, 2] + z - kipp * x) - dick - kiel * np.exp(-(x / (.16 * w)) ** 2) + .0022 * np.cos((np.abs(x) + .5 * l * L) * 500) * (w > .02)
    return np.maximum(np.maximum(np.abs(x) - br, np.maximum(-l, l - 1) * L) * .8, y)


def netz(fn, h):
    """Oberflächennetz mit der Zelle h, ohne Normalen"""
    def richtung(f, V, e=.01):
        a = figuren.werte(f, V)
        return np.stack([figuren.werte(f, V + np.eye(3)[i] * e) - a for i in range(3)], 1)
    alt, figuren.normalen = figuren.normalen, richtung
    try:
        V, _, F = figuren.netz(fn, int(math.ceil((fn.hi[1] - fn.lo[1]) / h)))
    finally:
        figuren.normalen = alt
    return V, F


def duenn(V, F, ziel):
    L = strahl.laden("stufen.c")
    w, t = np.ascontiguousarray(V, float), np.ascontiguousarray(F, np.int32).copy()
    neu = np.zeros(len(w), np.int32)
    n = L.verringere(w.ctypes.data_as(ct.c_void_p), len(w), t.ctypes.data_as(ct.c_void_p), len(t), int(min(ziel, len(t))), ct.c_double(1e9), ct.c_double(1.0), neu.ctypes.data_as(ct.c_void_p))
    return w, t[:n].copy()


def ablage(name, *quellen):
    """Zwischenablage außerhalb des Projekts, Schlüssel ist der Quelltext"""
    h = hashlib.sha1()
    for f in quellen:
        h.update(open(f, "rb").read())
    return os.path.join(tempfile.gettempdir(), f"map44_ilgen_{name}_{h.hexdigest()[:12]}.npz")


def bauen(T, stufen=(0, 1), flach=None, wand=False, karte=None, name=None, quellen=(), dichte=1.0):
    """T: [(Form, Zelle, Zielzahl, Werkstoff, Farbe)] -> {Stufe: [(Werkstoff, Farbe, P, N)]} im Bildmaß. wand: Rückseiten, die von vorn niemand sieht, fallen weg.
    karte: Karte oder Liste [(Karte, von hinten, Hälfte)], nimmt Normalen und Verschattung der vollen Form auf. Hälfte 1/-1: nur was vor/hinter Z = 0 liegt"""
    karten = [] if karte is None else karte if isinstance(karte, list) else [(karte, False, 0)]
    um = V3(-1, 1, -1)
    weg = ablage(name, os.path.abspath(__file__), *quellen) if name else None
    if weg and os.path.exists(weg):
        d = np.load(weg, allow_pickle=True)
        for i, (k, _, _) in enumerate(karten):
            k.Z, k.N = d[f"Z{i}"], d[f"N{i}"]
        return {s: [(str(m), tuple(f), d[f"p{s}_{i}"], d[f"n{s}_{i}"]) for i, (m, f) in enumerate(zip(d["m"], d["f"])) if f"p{s}_{i}" in d] for s in stufen}
    aus, D = {s: [] for s in stufen}, um
    ab, kopf_ = {}, []
    for i, (fn, zelle, ziel, mat, farbe) in enumerate(T):
        g = Flach(fn, flach) if flach else fn
        g.lo, g.hi = np.asarray(g.lo, float), np.asarray(g.hi, float)
        if wand:
            g.hi = np.minimum(g.hi, V3(9, 9, .02))
        V, F = netz(g, zelle)
        kopf_.append((mat, farbe))
        for k, hinten, halb in karten:
            m = F if not halb else F[-V[F][:, :, 2].mean(1) * halb > .03]
            if hinten:
                k.auf(V * D * um, m, lambda p, g=g: g(p * um))
            else:
                k.auf(V * D, m, g)
        if wand:
            c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            F = F[(V[F][:, :, 2] < .003).any(1) & (c[:, 2] < .45 * np.linalg.norm(c, axis=1))]
        for s in stufen:
            if s:                                            # grobe Stufen aus einem gröberen, etwas dickeren Netz: dünne Federn verschwinden sonst
                h = zelle * GROB[s]
                V, F = netz(Form(lambda p, g=g, h=h: g(p) - .33 * h, g.lo - h, g.hi + h), h)
            w, f = duenn(V, F, max(ziel * dichte * STUFE[s], 10))
            k, f = np.unique(f, return_inverse=True)
            w, f = w[k], f.reshape(-1, 3)
            N = figuren.normalen(g, w, (.005, .009, .02)[s])
            e = (mat, farbe, (w * D)[f].reshape(-1, 3), (N * D)[f].reshape(-1, 3))
            aus[s].append(e)
            ab[f"p{s}_{i}"], ab[f"n{s}_{i}"] = e[2], e[3]
    for i, (k, _, _) in enumerate(karten):
        k.fertig()
        ab.update({f"Z{i}": k.Z, f"N{i}": k.N})
    if weg:
        np.savez_compressed(weg, m=np.array([m for m, _ in kopf_]), f=np.array([f for _, f in kopf_]), **ab)
    return aus


class Karte:
    """Ansicht einer Form von vorn: Tiefe Z und Normale N je Bildpunkt, daraus die Verschattung. Bildmaß in Metern, Zeile 0 oben"""

    def __init__(self, x0, x1, y1, breit, hoch, tief=0.0):
        self.x0, self.y1, self.d, self.g = x0, y1, (x1 - x0) / breit, (breit, hoch)
        self.Z, self.nr, self.form = np.zeros((hoch, breit)), np.zeros((hoch, breit), int), [None]
        self.t, self.N = tief, np.zeros((hoch, breit, 3))
        self.N[..., 2] = 1

    def auf(self, V, F, fn=None, N=None):
        """Dreiecke aufnehmen, das vorderste gewinnt. N: feste Normale je Dreieck statt der Formfunktion"""
        self.form.append(fn)
        nr = len(self.form) - 1
        P = V[F].copy()
        P[..., 2] += self.t
        P[..., 0], P[..., 1] = (P[..., 0] - self.x0) / self.d - .5, (self.y1 - P[..., 1]) / self.d - .5
        lo, hi = np.ceil(P[..., :2].min(1)).astype(int), np.floor(P[..., :2].max(1)).astype(int)
        a, b, c = P[:, 0], P[:, 1], P[:, 2]
        fl = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        gut = (np.abs(fl) > 1e-9) & (hi >= lo).all(1)
        for j in range(int((hi - lo)[gut][:, 1].max(initial=-1)) + 1):
            for i in range(int((hi - lo)[gut][:, 0].max(initial=-1)) + 1):
                k = np.nonzero(gut & (lo[:, 0] + i <= hi[:, 0]) & (lo[:, 1] + j <= hi[:, 1]))[0]
                x, y = lo[k, 0] + i, lo[k, 1] + j
                m = (x >= 0) & (y >= 0) & (x < self.g[0]) & (y < self.g[1])
                k, x, y = k[m], x[m], y[m]
                u = ((x - a[k, 0]) * (c[k, 1] - a[k, 1]) - (y - a[k, 1]) * (c[k, 0] - a[k, 0])) / fl[k]
                w = ((b[k, 0] - a[k, 0]) * (y - a[k, 1]) - (b[k, 1] - a[k, 1]) * (x - a[k, 0])) / fl[k]
                m = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6)
                k, x, y, u, w = k[m], x[m], y[m], u[m], w[m]
                z = a[k, 2] + u * (b[k, 2] - a[k, 2]) + w * (c[k, 2] - a[k, 2])
                o = np.argsort(z, kind="stable")
                k, x, y, z = k[o], x[o], y[o], z[o]
                m = z > self.Z[y, x]
                k, x, y, z = k[m], x[m], y[m], z[m]
                self.Z[y, x], self.nr[y, x] = z, nr
                if N is not None:
                    self.N[y, x] = N[k]

    def fertig(self):
        """Normalen aus der Formfunktion, der Punkt rückt vorher auf die wahre Oberfläche"""
        E = np.eye(3) * .0022
        for nr, fn in enumerate(self.form):
            if fn is None:
                continue
            y, x = np.nonzero(self.nr == nr)
            if not len(y):
                continue
            p = np.stack([-(self.x0 + (x + .5) * self.d), self.y1 - (y + .5) * self.d, self.t - self.Z[y, x]], 1)
            for _ in range(2):
                a = figuren.werte(fn, p)
                g = (figuren.werte(fn, p + E[2]) - figuren.werte(fn, p - E[2])) / (2 * E[2, 2])
                p[:, 2] -= np.clip(a / np.where(np.abs(g) < .25, .25 * np.where(g < 0, -1, 1), g), -.006, .006)
            g = np.stack([figuren.werte(fn, p + e) - figuren.werte(fn, p - e) for e in E], 1)
            g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
            self.Z[y, x] = self.t - p[:, 2]
            self.N[y, x] = g * V3(-1, 1, -1)

    def saum(self, n=6):
        """Normalen über den Rand hinausziehen, damit an den Kanten keine fremden Farben einlaufen"""
        voll = self.nr > 0
        for _ in range(n):
            s, c = np.zeros_like(self.N), np.zeros(voll.shape)
            for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                v = np.roll(voll, (i, j), (0, 1))
                s += np.roll(self.N, (i, j), (0, 1)) * v[..., None]
                c += v
            neu = ~voll & (c > 0)
            self.N[neu] = s[neu] / np.maximum(np.linalg.norm(s[neu], axis=1, keepdims=True), 1e-9)
            voll = voll | neu

    def drin(self, P):
        """liegt jedes Dreieck ganz im Ausschnitt der Karte?"""
        x, y = (P[:, 0] - self.x0) / self.d, (self.y1 - P[:, 1]) / self.d
        return ((x > 2) & (x < self.g[0] - 2) & (y > 2) & (y < self.g[1] - 2)).reshape(-1, 3).all(1)

    def sichtbar(self, P, spiel=.022):
        """liegt jedes Dreieck (Ecken P, je drei) in der vordersten Fläche der Karte?"""
        Q = P.reshape(-1, 3, 3)
        gut = np.ones(len(Q), bool)
        for g in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)):
            p = np.einsum("nij,i->nj", Q, np.array(g) * .94 + .02)
            x = np.clip(((p[:, 0] - self.x0) / self.d).astype(int), 0, self.g[0] - 1)
            y = np.clip(((self.y1 - p[:, 1]) / self.d).astype(int), 0, self.g[1] - 1)
            gut &= self.Z[y, x] - self.t < p[:, 2] + spiel
        return gut

    def relief(self, h, wo=None):
        """kleine Erhebungen h (Meter) auf die Oberfläche legen"""
        gy, gx = np.gradient(h, self.d)
        n = self.N - np.stack([gx, -gy, 0 * gx], 2) * (1 if wo is None else wo[..., None])
        self.N = n / np.linalg.norm(n, axis=2, keepdims=True)

    def schatten(self, weiten=(.008, .018, .035, .065, .11, .18, .28), n=14):
        """Anteil des offenen Himmelsraums vor jedem Punkt"""
        s = np.zeros_like(self.Z)
        for w in np.arange(n) * 2 * np.pi / n:
            t = np.zeros_like(self.Z)
            for r in weiten:
                k = r / self.d
                i, j = int(round(k * np.cos(w))), int(round(k * np.sin(w)))
                q_ = np.full_like(self.Z, 0.0)
                H, B = self.Z.shape
                q_[max(-j, 0):H - max(j, 0), max(-i, 0):B - max(i, 0)] = self.Z[max(j, 0):H - max(-j, 0), max(i, 0):B - max(-i, 0)]
                t = np.maximum(t, (q_ - self.Z) / (np.hypot(i, j) * self.d))
            s += 1 - t / np.sqrt(1 + t * t)
        return np.clip(s / n, 0, 1)

    def bild(self, achsen):
        """RGBA: Normale in den Achsen des Modells (3 x 3, Spalten rechts, hoch, vor), Verschattung"""
        n = self.N @ np.asarray(achsen, float).T
        return np.concatenate([np.clip(np.round((n * .5 + .5) * 255), 0, 255), np.clip(np.round(self.schatten()[..., None] ** 1.6 * 63.75) * 4, 0, 255)], 2).astype(np.uint8)


def weich(a, r):
    """Weichzeichner mit der Reichweite r in Bildpunkten"""
    k = np.exp(-.5 * (np.arange(-int(3 * r), int(3 * r) + 1) / r) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        a = np.apply_along_axis(lambda z: np.convolve(np.pad(z, len(k) // 2, mode="edge"), k, "valid"), ax, a)
    return a


def png(datei, A):
    """8-Bit-Bild (h, b, 3 oder 4) schreiben"""
    import struct
    import zlib
    h, b, k = A.shape
    d = A.astype(np.int16)
    d[1:] -= A[:-1]
    z = np.concatenate([np.full((h, 1), 2, np.uint8), (d & 255).astype(np.uint8).reshape(h, -1)], 1).tobytes()
    z = [(b"IHDR", struct.pack(">IIBBBBB", b, h, 8, {3: 2, 4: 6}[k], 0, 0, 0)), (b"IDAT", zlib.compress(z, 9)), (b"IEND", b"")]
    with open(datei, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + b"".join(struct.pack(">I", len(q)) + t + q + struct.pack(">I", zlib.crc32(t + q)) for t, q in z))


def zug(x, y, P):
    """Abstand der Punkte (x, y) vom Linienzug P"""
    d = np.full(np.shape(x), 9.0)
    for a, b in zip(P[:-1], P[1:]):
        e = np.array(b, float) - a
        t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
    return d


def setzen(n, teile, R, x, y, t, mass=1.0, spiegel=False, uv=None, alter=None):
    """Teile in die Wandebene R stellen: Mitte x, Fuß y, Wand in der Tiefe t (negativ = davor). spiegel: seitenverkehrt, uv: (X, Y) -> Lage in der Karte, alter: Verwitterung statt der vorgegebenen"""
    M = np.array([R.u * (-1 if spiegel else 1), [0, 1, 0], R.a], float)
    o = R.p(x, y, t)
    for mat, farbe, P, N in teile:
        A, B = P @ M * mass + o, N @ M
        U = uv(P) if uv and mat in KARTIERT else np.c_[P[:, 0] + .7 * P[:, 2], P[:, 1] + .3 * P[:, 2]]
        if spiegel:                                          # Eckenfolge drehen, die Lage in der Karte wandert mit
            A, B, U = (z.reshape(-1, 3, z.shape[1])[:, [0, 2, 1]].reshape(-1, z.shape[1]) for z in (A, B, np.asarray(U)))
        C = np.repeat(np.array(farbe if alter is None or callable(alter) else (*farbe[:2], alter, farbe[3]), float)[None], len(A), 0)
        if callable(alter):                                 # Verwitterung je Ecke aus Lage und Normale
            C[:, 2] = alter(P, N)
            if spiegel:
                C = C.reshape(-1, 3, 4)[:, [0, 2, 1]].reshape(-1, 4)
        n._rein(mat, A, B, U, C)


def laub(O, D, N, l, w, mat, farbe, **kw):
    """Blätter im Bildmaß als fertiges Teil"""
    P, M = blaetter(*(np.asarray(z, float) for z in (O, D, N)), l, w, **kw)
    P, M = P.reshape(-1, 3), M.reshape(-1, 3)
    c = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3])
    f = (c * M[0::3]).sum(1) < 0
    P, M = P.reshape(-1, 3, 3), M.reshape(-1, 3, 3)
    P[f] = P[f][:, [0, 2, 1]]
    return mat, farbe, P.reshape(-1, 3), M.reshape(-1, 3)
