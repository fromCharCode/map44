"""Bauschmuck aus Netzen: Quaderung mit gefasten Steinen, Blattwerk, Schnecken, Kartuschen und Buchstaben aus Schriftumrissen."""
import os
import struct

import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union

from bau import UP, _kurve, _sohle, st
from lib import eins, kasten_profil

ORT = os.path.dirname(os.path.abspath(__file__))
SERIFE = os.path.join(ORT, "../../../godot/assets/fonts/NotoSerif-SemiBold.ttf")


# ---- Quader ----
def quaderung(n, mat, R, x0, x1, y0, y1, t, loecher=(), schicht=0.46, lang=0.95, vor=0.05, fase=0.03, fuge=0.012, rand=0.0, farbe=None):
    """Gequaderte Fläche: je Stein eine vortretende Tafel mit gefasten Kanten, Verband von Schicht zu Schicht versetzt. Öffnungen samt rand bleiben frei"""
    m = max(1, int(round((y1 - y0) / schicht)))
    h = (y1 - y0) / m
    rs = np.random.default_rng(int(abs(x0 * 131 + y0 * 17) * 10) + 5)
    for r in range(m):
        a, b = y0 + r * h, y0 + (r + 1) * h
        frei = [(x0, x1)]
        for o in loecher:
            ob, un = o["oben"], _sohle(o)
            xs = [x for x in np.linspace(ob[0][0], ob[-1][0], 41) if _kurve(un, x) - rand < b - 0.02 and _kurve(ob, x) + rand > a + 0.02]
            if xs:
                u, w = xs[0] - rand, xs[-1] + rand
                frei = [q for p in frei for q in ((p[0], min(p[1], u)), (max(p[0], w), p[1])) if q[1] - q[0] > 0.10]
        for p, q in frei:
            k = max(1, int(round((q - p) / lang)))
            g = np.linspace(p, q, k + 1)
            if k == 1 and q - p > lang * 0.75 and r % 2:
                g = np.array([p, p + (q - p) * 0.55, q])
            elif k > 1 and r % 2:
                g = np.r_[p, (g[:-1] + g[1:]) / 2, q]
            for c, d in zip(g[:-1], g[1:]):
                stein(n, mat, R, c + fuge, d - fuge, a + fuge, b - fuge, t, vor, fase, farbe or st(float(np.clip(0.42 + rs.normal(0, 0.09), 0.2, 0.7)), 0.0))


def stein(n, mat, R, x0, x1, y0, y1, t, vor, fase, f):
    """Tafel mit umlaufender Fase, vier Schrägen und Spiegel"""
    i = min(fase, (x1 - x0) * 0.4)
    A = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B = [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)]
    d = (0.55,) + tuple(f[1:])
    n.vieleck(mat, [R.p(x, y, t - vor) for x, y in B], f, None, R.a)
    for k in range(4):
        j = (k + 1) % 4
        n.vieleck(mat, [R.p(*A[k], t), R.p(*A[j], t), R.p(*B[j], t - vor), R.p(*B[k], t - vor)], [d, d, f, f])


def bossenbogen(n, mat, R, xm, ym, r, breit, t, vor=0.07, steine=11, stich=None, f=None):
    """Keilsteine um einen Rundbogen (oder Stichbogen mit halbem Winkel stich), leicht vortretend und gefast"""
    w = np.linspace(0, np.pi, steine + 1) if stich is None else np.linspace(np.pi / 2 - stich, np.pi / 2 + stich, steine + 1)
    for k, (a, c) in enumerate(zip(w[:-1], w[1:])):
        e, g = 0.012 / r, 0.03
        p = lambda q, s, d: R.p(xm + np.cos(q) * s, ym + np.sin(q) * s, t - d)          # noqa: E731
        A = [p(a + e, r, 0), p(a + e, r + breit, 0), p(c - e, r + breit, 0), p(c - e, r, 0)]
        B = [p(a + e + g / r, r + g, vor), p(a + e + g / r, r + breit - g, vor), p(c - e - g / r, r + breit - g, vor), p(c - e - g / r, r + g, vor)]
        q = f or st(0.35 + 0.16 * ((k * 5) % 3) / 2, 0.0)
        d = (0.55,) + tuple(q[1:])
        n.vieleck(mat, B, q, None, R.a)
        for i in range(4):
            j = (i + 1) % 4
            n.vieleck(mat, [A[i], A[j], B[j], B[i]], [d, d, q, q])


# ---- Blattwerk ----
def blatt(n, mat, R, x, y, t, winkel, lang, breit, hoch=0.05, f=st(0.55, 0.0), lappen=2):
    """Akanthusblatt als gewölbte Fläche mit Mittelrippe und eingeschnittenem Rand, Spitze nach winkel (Bogenmaß, 0 = rechts)"""
    c, s = np.cos(winkel), np.sin(winkel)
    p = lambda a, b, d: R.p(x + (a * c - b * s), y + (a * s + b * c), t - d)          # noqa: E731
    k = np.linspace(0, 1, 2 * lappen + 2)
    form = np.sin(np.pi * np.clip(k * 0.92 + 0.08, 0, 1)) ** 0.7
    form[2:-1:2] *= 0.55
    form[-1] = 0.0
    mitte = [p(lang * a, 0, hoch * (0.45 + 0.9 * np.sin(np.pi * min(a * 1.15, 1)))) for a in k]
    dunkel = (0.35,) + tuple(f[1:])
    for vz in (1, -1):
        rd = [p(lang * a + (0.05 * lang if i % 2 else -0.02 * lang), vz * breit / 2 * w, 0.004) for i, (a, w) in enumerate(zip(k, form))]
        for i in range(len(k) - 1):
            q = [mitte[i], rd[i], rd[i + 1], mitte[i + 1]] if vz < 0 else [mitte[i + 1], rd[i + 1], rd[i], mitte[i]]
            n.vieleck(mat, q[:3], [f, dunkel, dunkel] if vz < 0 else [f, dunkel, dunkel])
            n.vieleck(mat, [q[0], q[2], q[3]], [f, dunkel, f] if vz < 0 else [f, dunkel, f])


def ranke(n, mat, R, x, y, t, r, vz=1, dreh=0.0, kraft=1.0, f=st(0.5, 0.0), stufe=0, auge=True):
    """Spiralranke mit Blättern am äußeren Rand. vz: Drehsinn, dreh: Anfangswinkel"""
    m = 15 if stufe == 0 else 7
    w = np.linspace(0, 1.55 * np.pi, m)
    q = [(x + r * (1 - 0.115 * a) * np.cos(dreh + vz * a), y + r * (1 - 0.115 * a) * np.sin(dreh + vz * a)) for a in w]
    n.zug(mat, [R.p(a, b, t - 0.03) for a, b in q], kasten_profil(0.055 * kraft, 0.06), R.a, farbe=f, enden=False)
    if stufe:
        return
    for i in range(1, m - 1, 2):
        a = dreh + vz * w[i]
        blatt(n, mat, R, *q[i], t, a + vz * 0.7, r * 0.62 * kraft, r * 0.36 * kraft, 0.06, f)
    if auge:
        rosette(n, mat, R, x, y, t, r * 0.42, 6, f)


def rosette(n, mat, R, x, y, t, r, z=8, f=st(0.5, 0.0)):
    for i in range(z):
        blatt(n, mat, R, x, y, t, 2 * np.pi * (i + 0.5) / z, r, r * 2.4 / z, 0.05, f, 1)
    kuppel(n, mat, R, x, y, t - 0.02, r * 0.28, 0.05, f)


def kuppel(n, mat, R, x, y, t, r, hoch, f=st(0.5, 0.0), seg=8, ry=None, ringe=2):
    """Flacher Buckel, auch oval"""
    ry = ry or r
    w = np.arange(seg) * 2 * np.pi / seg
    P = [[R.p(x + r * np.cos(a) * np.cos(e), y + ry * np.sin(a) * np.cos(e), t - hoch * np.sin(e)) for a in w] for e in np.linspace(0, np.pi / 2, ringe + 1)[:-1]]
    s = R.p(x, y, t - hoch)
    for A, B in zip(P[:-1], P[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            n.vieleck(mat, [A[i], A[j], B[j], B[i]], f)
    for i in range(seg):
        n.vieleck(mat, [P[-1][i], P[-1][(i + 1) % seg], s], f)


def schnecke(n, mat, R, x, y, t, r, vz=1, dreh=0.0, dick=0.12, vor=0.12, um=2.1, f=st(0.45, 0.0), stufe=0):
    """Volute: Band, das sich zum Auge hin verjüngt"""
    m = (24 if stufe == 0 else 11)
    w = np.linspace(0, um * np.pi, m)
    for a, b in zip(w[:-1], w[1:]):
        ra, rb = (r * np.exp(-0.24 * q) for q in (a, b))
        da, db = dick * ra / r, dick * rb / r
        A = [(x + s * np.cos(dreh + vz * q), y + s * np.sin(dreh + vz * q)) for q, s in ((a, ra), (b, rb), (b, max(rb - db, 0.01)), (a, max(ra - da, 0.01)))]
        A = A if vz < 0 else A[::-1]
        n.vieleck(mat, [R.p(*p, t - vor) for p in A[::-1]] if _umlauf(A) < 0 else [R.p(*p, t - vor) for p in A], f, None, R.a)
        for i in (0, 2):
            p, q = (A[0], A[1]) if i == 0 else (A[2], A[3])
            n.vieleck(mat, [R.p(*p, t), R.p(*q, t), R.p(*q, t - vor), R.p(*p, t - vor)], (0.7,) + tuple(f[1:]), doppelt=True)
    kuppel(n, mat, R, x, y, t - vor * 0.6, r * np.exp(-0.24 * w[-1]) * 1.05, vor * 0.6, f, 8 if stufe == 0 else 6)


def kartusche(n, mat, R, x, y, t, b, h, f=st(0.45, 0.0), stufe=0):
    """Schild mit Rollwerk: ovaler Buckel, vier Schnecken, Blatt oben und unten"""
    form = [(x + b * 0.40 * np.cos(a) * (1 + 0.12 * np.cos(2 * a)), y + h * 0.42 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 17 if stufe == 0 else 9)[:-1]]
    tafel(n, mat, R, form, t, 0.07, f)
    kuppel(n, mat, R, x, y, t - 0.07, b * 0.25, 0.07, f, 10 if stufe == 0 else 6, h * 0.29)
    for vz in (1, -1):
        schnecke(n, mat, R, x + vz * b * 0.36, y + h * 0.30, t, b * 0.19, vz, np.pi / 2 if vz > 0 else np.pi / 2, b * 0.08, 0.13, 1.6, f, stufe)
        schnecke(n, mat, R, x + vz * b * 0.30, y - h * 0.30, t, b * 0.15, -vz, -np.pi / 2, b * 0.07, 0.11, 1.6, f, stufe)
    if stufe == 0:
        for w in (np.pi / 2 - 0.6, np.pi / 2 + 0.6, np.pi / 2):
            blatt(n, mat, R, x, y + h * 0.34, t - 0.05, w, h * 0.26, b * 0.22, 0.07, f)
        blatt(n, mat, R, x, y - h * 0.34, t - 0.05, -np.pi / 2, h * 0.24, b * 0.24, 0.07, f)


def _umlauf(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def tafel(n, mat, R, form, t, vor, f=st(0.4, 0.0), rand=True):
    """Ebene Tafel beliebiger Form [(x, y)] mit Rand, um vor aus der Wand gehoben"""
    p = list(form) if _umlauf(form) > 0 else list(form)[::-1]
    flaeche(n, mat, R, Polygon(p), t - vor, f)
    if rand:
        for a, b in zip(p, p[1:] + p[:1]):
            n.vieleck(mat, [R.p(*a, t), R.p(*b, t), R.p(*b, t - vor), R.p(*a, t - vor)], f)


def koerper(n, mat, R, poly, t0, t1, f=st(0.45, 0.0), hinten=True):
    """Freistehende Scheibe aus einem Umriss: Vorderseite bei t0, Rückseite bei t1, Rand ringsum"""
    for g in getattr(poly, "geoms", [poly]):
        flaeche(n, mat, R, g, t0, f)
        if hinten:
            for d in getattr(shapely.constrained_delaunay_triangles(g), "geoms", []):
                q = list(d.exterior.coords)[:3]
                n.vieleck(mat, [R.p(*p, t1) for p in (q[::-1] if _umlauf(q) > 0 else q)], f, None, -R.a)
        for r, vz in [(g.exterior, 1)] + [(r, -1) for r in g.interiors]:
            p = list(r.coords)[:-1]
            p = p if _umlauf(p) * vz > 0 else p[::-1]
            for a, b in zip(p, p[1:] + p[:1]):
                n.vieleck(mat, [R.p(*a, t1), R.p(*b, t1), R.p(*b, t0), R.p(*a, t0)], f)


def laterne(n, R, x, y, t, stufe=0, eisen="Gusseisen", glas="Laternenglas", weit=0.45, g=1.0):
    """Wandlaterne an einem Arm: sechseckige Glashaube mit Dach und Spitze"""
    from bau import dreh
    if stufe == 2:
        return
    m = R.p(x, 0, t - weit)[[0, 2]]
    n.quader(eisen, R.p(x, y - 0.32 * g, t - 0.02), (0.1, 0.34 * g, 0.04), R.u, UP, st(0.4, 0.0))
    n.rohr(eisen, [R.p(x, y - 0.42 * g, t - 0.03), R.p(x, y - 0.50 * g, t - weit * 0.55), R.p(x, y - 0.30 * g, t - weit), R.p(x, y - 0.18 * g, t - weit)], 0.018, 5)
    dreh(n, eisen, m, [(0.05 * g, y - 0.2 * g), (0.11 * g, y - 0.15 * g), (0.11 * g, y - 0.12 * g), (0.0, y - 0.12 * g)], 6, st(0.4, 0.0), False)
    dreh(n, glas, m, [(0.105 * g, y - 0.12 * g), (0.165 * g, y + 0.24 * g)], 6, st(0.4, 0.0), False)
    dreh(n, eisen, m, [(0.19 * g, y + 0.23 * g), (0.19 * g, y + 0.26 * g), (0.10 * g, y + 0.37 * g), (0.05 * g, y + 0.42 * g), (0.02 * g, y + 0.46 * g), (0.0, y + 0.56 * g)], 6, st(0.4, 0.0), False)
    if stufe == 0:
        for i in range(6):
            a = i * np.pi / 3
            d = np.array([np.cos(a), 0, -np.sin(a)])
            c = np.array([m[0], 0, m[1]])
            n.stab(eisen, c + d * 0.108 * g + UP * (y - 0.12 * g), c + d * 0.168 * g + UP * (y + 0.24 * g), kasten_profil(0.016, 0.016), R.a, enden=False)


def flaeche(n, mat, R, poly, t, f):
    for g in getattr(shapely.constrained_delaunay_triangles(poly), "geoms", []):
        q = list(g.exterior.coords)[:3]
        n.vieleck(mat, [R.p(*p, t) for p in (q if _umlauf(q) > 0 else q[::-1])], f, None, R.a)


# ---- Buchstaben aus der Schriftdatei ----
class Schrift:
    def __init__(self, pfad=SERIFE):
        b = self.b = open(pfad, "rb").read()
        self.t = {b[12 + 16 * i:16 + 16 * i].decode(): struct.unpack(">II", b[20 + 16 * i:28 + 16 * i]) for i in range(struct.unpack(">H", b[4:6])[0])}
        h = self.t["head"][0]
        self.em, self.lang = struct.unpack(">H", b[h + 18:h + 20])[0], struct.unpack(">h", b[h + 50:h + 52])[0]
        self.nh = struct.unpack(">H", b[self.t["hhea"][0] + 34:self.t["hhea"][0] + 36])[0]
        c = self.t["cmap"][0]
        for i in range(struct.unpack(">H", b[c + 2:c + 4])[0]):
            p, e, o = struct.unpack(">HHI", b[c + 4 + 8 * i:c + 12 + 8 * i])
            if struct.unpack(">H", b[c + o:c + o + 2])[0] == 4:
                self.c = c + o

    def nummer(self, z):
        b, c, z = self.b, self.c, ord(z)
        s = struct.unpack(">H", b[c + 6:c + 8])[0] // 2
        a = lambda k, art="H": struct.unpack(">%d%s" % (s, art), b[c + 14 + k:c + 14 + k + 2 * s])          # noqa: E731
        ende, start, delta, ro = a(0), a(2 + 2 * s), a(2 + 4 * s, "h"), a(2 + 6 * s)
        for i in range(s):
            if start[i] <= z <= ende[i]:
                if ro[i] == 0:
                    return (z + delta[i]) & 0xFFFF
                q = c + 16 + 6 * s + 2 * i + ro[i] + 2 * (z - start[i])
                return struct.unpack(">H", b[q:q + 2])[0]
        return 0

    def breite(self, g):
        o = self.t["hmtx"][0] + 4 * min(g, self.nh - 1)
        return struct.unpack(">H", self.b[o:o + 2])[0] / self.em

    def ringe(self, g):
        b, l, o = self.b, self.t["loca"][0], self.t["glyf"][0]
        u, w = struct.unpack(">II", b[l + 4 * g:l + 4 * g + 8]) if self.lang else (2 * x for x in struct.unpack(">HH", b[l + 2 * g:l + 2 * g + 4]))
        if u == w:
            return []
        p = o + u
        k = struct.unpack(">h", b[p:p + 2])[0]
        p += 10
        if k < 0:
            aus, mehr = [], True
            while mehr:
                f, z = struct.unpack(">HH", b[p:p + 4])
                p += 4
                dx, dy = struct.unpack(">hh", b[p:p + 4]) if f & 1 else struct.unpack(">bb", b[p:p + 2])
                p += (4 if f & 1 else 2) + (2 if f & 8 else 4 if f & 0x40 else 8 if f & 0x80 else 0)
                aus += [[(x + dx / self.em, y + dy / self.em) for x, y in r] for r in self.ringe(z)]
                mehr = f & 0x20
            return aus
        enden = struct.unpack(">%dH" % k, b[p:p + 2 * k])
        p += 2 * k
        p += 2 + struct.unpack(">H", b[p:p + 2])[0]
        m, fl = enden[-1] + 1, []
        while len(fl) < m:
            f = b[p]
            p += 1
            fl.append(f)
            if f & 8:
                fl += [f] * b[p]
                p += 1
        ko = []
        for kurz, gleich in ((2, 16), (4, 32)):
            w, l = 0, []
            for f in fl:
                if f & kurz:
                    w += b[p] if f & gleich else -b[p]
                    p += 1
                elif not f & gleich:
                    w += struct.unpack(">h", b[p:p + 2])[0]
                    p += 2
                l.append(w / self.em)
            ko.append(l)
        aus, a = [], 0
        for e in enden:
            q = [(ko[0][i], ko[1][i], fl[i] & 1) for i in range(a, e + 1)]
            a = e + 1
            v = []
            for i, (x, y, an) in enumerate(q):           # fehlende Stützpunkte zwischen zwei Anfassern ergänzen
                x1, y1, an1 = q[(i + 1) % len(q)]
                v.append((x, y, an))
                if not an and not an1:
                    v.append(((x + x1) / 2, (y + y1) / 2, 1))
            while not v[0][2]:
                v = v[1:] + v[:1]
            r = []
            for i, (x, y, an) in enumerate(v):
                if an:
                    r.append((x, y))
                else:
                    (xa, ya, _), (xb, yb, _) = v[i - 1], v[(i + 1) % len(v)]
                    r += [((1 - s) ** 2 * xa + 2 * s * (1 - s) * x + s * s * xb, (1 - s) ** 2 * ya + 2 * s * (1 - s) * y + s * s * yb) for s in (0.33, 0.67)]
            aus.append(r)
        return aus

    def form(self, text, fett=0.0, sperr=0.0):
        """Umriss des Textes in Geviert-Einheiten, Grundlinie 0"""
        x, t = 0.0, []
        for z in text:
            g = self.nummer(z)
            aussen, innen = [], []
            for r in self.ringe(g):
                (aussen if _umlauf(r) < 0 else innen).append(Polygon([(a + x, b) for a, b in r]).buffer(0))
            q = unary_union(aussen)
            if innen:
                q = q.difference(unary_union(innen))
            t.append(q.buffer(fett, quad_segs=2) if fett else q)
            x += self.breite(g) + sperr + fett
        return unary_union(t).simplify(0.004), x


_schriften = {}


def text(n, mat, R, zeichen, xm, y, hoch, t, vor=0.06, fett=0.02, sperr=0.0, pfad=SERIFE, breit=None, f=(1, 0, 0.5, 1), rand=True):
    """Plastische Buchstaben, mittig um xm auf der Grundlinie y. hoch: Versalhöhe in Metern, breit: höchste Gesamtbreite"""
    s = _schriften.setdefault(pfad, None) or Schrift(pfad)
    _schriften[pfad] = s
    q, w = s.form(zeichen, fett, sperr)
    k = hoch / 0.714
    if breit and w * k > breit:
        k = breit / w
    for g in getattr(q, "geoms", [q]):
        g = Polygon([(xm + (a - w / 2) * k, y + b * k) for a, b in g.exterior.coords], [[(xm + (a - w / 2) * k, y + b * k) for a, b in r.coords] for r in g.interiors])
        flaeche(n, mat, R, g, t - vor, f)
        if rand:
            for r, vz in [(g.exterior, 1)] + [(r, -1) for r in g.interiors]:
                p = list(r.coords)[:-1]
                p = p if _umlauf(p) * vz > 0 else p[::-1]
                for a, b in zip(p, p[1:] + p[:1]):
                    n.vieleck(mat, [R.p(*a, t), R.p(*b, t), R.p(*b, t - vor), R.p(*a, t - vor)], f)
    return w * k
