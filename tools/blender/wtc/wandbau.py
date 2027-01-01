"""Fassadenbau für das World Trade Center: Wände mit Öffnungen, Glasfelder und Kragdächer in drei Stufen (0 nah, 1 mittel, 2 fern).

Achsen des Modells: x = s (entlang der Freiberger Straße nach Osten), y = Höhe im Spiel, z = t (entlang der Passage nach Süden).
Umrisse laufen auf der Karte gegen den Uhrzeigersinn, dann liegt außen rechts der Laufrichtung.
Werkstoffe: wtc_platte (UV in Metern, COLOR = Verdeckung, Fugen, Zufall, Kunstlicht) und wtc_glas (siehe Shader), fern nur "Fern" (wtc_fern).
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stadtteile"))
from lib import Netz, schreibe  # noqa: E402,F401

UP = np.array([0.0, 1.0, 0.0])

# Farben der Fernstufe (linear), dieselben Werte wie in wtc.gd
FERN = {
    "Sandstein": (0.393, 0.301, 0.187), "Putz": (0.560, 0.555, 0.525), "Putzgelb": (0.470, 0.290, 0.095), "Beton": (0.300, 0.300, 0.290),
    "Rahmen": (0.045, 0.050, 0.055), "Lamelle": (0.150, 0.155, 0.158), "Dachblech": (0.290, 0.312, 0.326), "Kies": (0.200, 0.184, 0.158),
    "Granit": (0.145, 0.138, 0.130), "Stahl": (0.330, 0.345, 0.355), "Weiss": (0.620, 0.620, 0.600), "Lindgruen": (0.420, 0.520, 0.035),
    "Schrift": (0.018, 0.028, 0.090), "Rotbraun": (0.160, 0.045, 0.030), "Leuchte": (0.700, 0.680, 0.620), "Wasser": (0.030, 0.050, 0.050),
    "Laub": (0.045, 0.075, 0.022), "Gitter": (0.110, 0.115, 0.120),
    "Paneel": (0.500, 0.480, 0.450), "Gruenblech": (0.020, 0.185, 0.140), "Glasstein": (0.260, 0.330, 0.310), "Ziegelorange": (0.540, 0.260, 0.100),
    "Hallenblech": (0.440, 0.445, 0.440), "Dachbahn": (0.520, 0.520, 0.505), "Gruendach": (0.120, 0.075, 0.060),
}
VORN = {"Bueroglas": 0.11, "Turmglas": 0.26, "Dachglas": 0.12, "Gruenglas": 0.17}


def zufall(*a):
    """Fester Zufallswert aus ganzen Zahlen, auf 2/255 gerastert: So schalten nahe und ferne Stufe dieselben Räume (COLOR hat 8 Bit)"""
    h = 2166136261
    for x in a:
        h = ((h ^ (int(x) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
        h ^= h >> 13
    return 2 * (h % 127) / 255.0


def h11(p):
    p = (p * 0.1031) % 1.0
    p *= p + 33.33
    p *= p + p
    return p % 1.0


class Stufe:
    def __init__(self, s):
        self.s, self.n, self.nr = s, Netz(), 0

    def quad(self, mat, p, n, uv=None, col=(1, 1, 0.5, 0)):
        p = np.asarray(p, float)
        n = np.asarray(n, float)
        if n.ndim == 1:
            n = np.repeat(n[None], len(p), 0)
        c = np.asarray(col, float)
        c = np.repeat(c[None], len(p), 0) if c.ndim == 1 else c
        uv = np.zeros((len(p), 2)) if uv is None else np.asarray(uv, float)
        if self.s == 2:
            if mat in VORN:
                hr = h11(c[0][2] * 131.0 + 0.7)
                hoch = max(uv[:, 1].max() - uv[:, 1].min(), 0.5)
                rollo = 0.0 if hr < 0.45 or c[0][1] > 0.03 else (0.8 if hr < 0.62 else 0.8 * min((hr - 0.62) * 4.6 / hoch, 1.0))
                c = np.repeat(np.array([[VORN[mat], 0.8 if abs(c[0][1] - 1 / 16) < 0.01 else 0.0, rollo, c[0][2] / 2]]), len(p), 0)
            else:
                f = np.array(FERN[mat])
                c = np.c_[np.outer(0.55 + 0.45 * c[:, 0], f), 1.0 - np.clip(c[:, 3], 0, 1) ** 1 / 2]
            mat, uv = "Fern", np.zeros((len(p), 2))
        i = [k for d in range(1, len(p) - 1) for k in (0, d, d + 1)]
        self.n._rein(mat, p[i], n[i], uv[i], c[i])

    def eck(self, mat, p, col=(1, 1, 0.5, 0), uv=None):
        """Ebenes konvexes Vieleck mit Normale aus dem Umlauf"""
        p = np.asarray(p, float)
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
        n = n / max(np.linalg.norm(n), 1e-12)
        self.quad(mat, p, n, Netz.uv_wand(p, n) if uv is None else uv, col)

    def flaeche(self, mat, umriss, y, col=(1, 1, 0.5, 0), oben=True):
        """Waagerechtes Vieleck (auch mit einspringenden Ecken) über einem Umriss [(x, z)]"""
        p = np.array([(a, y, b) for a, b in umriss], float)
        if not oben:
            p = p[::-1]
        n = UP if oben else -UP
        if sum(np.cross(p[i] - p[0], p[(i + 1) % len(p)] - p[0]) @ n for i in range(len(p))) < 0:
            p = p[::-1]
        for d in Netz.zerlegen(p, n):
            q = p[list(d)]
            self.quad(mat, q, n, q[:, [0, 2]], col)

    def kasten(self, mat, x0, x1, y0, y1, z0, z1, col=(1, 1, 0.5, 0), boden=False):
        E = [((x0, z1), (x1, z1)), ((x1, z1), (x1, z0)), ((x1, z0), (x0, z0)), ((x0, z0), (x0, z1))]
        for a, b in E:
            Wand(self, a, b).recht(mat, 0, math.dist(a, b), y0, y1, 0, col)
        self.quad(mat, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], UP, [(x0, z1), (x1, z1), (x1, z0), (x0, z0)], col)
        if boden:
            self.quad(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], -UP, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], col)

    def stab(self, mat, a, b, r, seiten=6, col=(1, 0, 0.5, 0)):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        L = np.linalg.norm(d)
        d = d / max(L, 1e-9)
        q = np.cross(d, UP if abs(d[1]) < 0.9 else np.array([1.0, 0, 0]))
        q /= np.linalg.norm(q)
        o = np.cross(q, d)
        w = np.arange(seiten + 1) * 2 * math.pi / seiten
        N = np.cos(w)[:, None] * q + np.sin(w)[:, None] * o
        for k in range(seiten):
            self.quad(mat, [a + N[k] * r, b + N[k] * r, b + N[k + 1] * r, a + N[k + 1] * r], [N[k], N[k], N[k + 1], N[k + 1]], [(0, 0), (L, 0), (L, r), (0, r)], col)


class Wand:
    """Ebene Wand von A nach E, außen rechts der Laufrichtung. u läuft in Metern ab A, d nach außen"""

    def __init__(self, st, A, E, seed=0):
        self.st, self.A, self.E = st, np.array(A, float), np.array(E, float)
        v = self.E - self.A
        self.L = float(np.hypot(*v))
        v = v / max(self.L, 1e-9)
        self.u = np.array([v[0], 0.0, v[1]])
        self.n = np.array([-v[1], 0.0, v[0]])
        self.seed = seed or int(abs(A[0] * 7 + A[1] * 131 + E[0] * 17 + E[1] * 3) * 10)
        self.licht = 0.0                     # Schein der Passagenleuchten auf den Wänden bei Nacht

    def p(self, u, y, d=0.0):
        q = np.array([self.A[0], y, self.A[1]], float)
        return q + self.u * u + self.n * d

    def recht(self, mat, u0, u1, y0, y1, d=0.0, col=(1, 1, 0.5, 0), uv=None):
        if u1 - u0 < 1e-3 or y1 - y0 < 1e-3:
            return
        self.st.quad(mat, [self.p(u0, y0, d), self.p(u1, y0, d), self.p(u1, y1, d), self.p(u0, y1, d)], self.n,
                     [(u0, y0), (u1, y0), (u1, y1), (u0, y1)] if uv is None else uv, col)

    def seite(self, mat, u, y0, y1, d0, d1, rechts, col=(1, 0, 0.5, 0)):
        """Senkrechte Fläche quer zur Wand bei u, Blick in Laufrichtung (rechts) oder dagegen"""
        p = [self.p(u, y0, d1), self.p(u, y0, d0), self.p(u, y1, d0), self.p(u, y1, d1)]
        uv = [(d1, y0), (d0, y0), (d0, y1), (d1, y1)]
        if not rechts:
            p, uv = p[::-1], uv[::-1]
        self.st.quad(mat, p, self.u if rechts else -self.u, uv, col)

    def lage(self, mat, u0, u1, y, d0, d1, oben, col=(1, 0, 0.5, 0)):
        """Waagerechte Fläche zwischen den Tiefen d0 (hinten) und d1 (vorn)"""
        p = [self.p(u0, y, d1), self.p(u1, y, d1), self.p(u1, y, d0), self.p(u0, y, d0)]
        uv = [(u0, d1), (u1, d1), (u1, d0), (u0, d0)]
        if not oben:
            p, uv = p[::-1], uv[::-1]
        self.st.quad(mat, p, UP if oben else -UP, uv, col)

    def leiste(self, mat, u0, u1, y0, y1, d0, d1, seiten="lrou", col=(1, 0, 0.5, 0)):
        """Vorstehender Kasten von d0 bis d1 ohne Rückseite"""
        self.recht(mat, u0, u1, y0, y1, d1, col)
        if "l" in seiten:
            self.seite(mat, u0, y0, y1, d0, d1, False, col)
        if "r" in seiten:
            self.seite(mat, u1, y0, y1, d0, d1, True, col)
        if "o" in seiten:
            self.lage(mat, u0, u1, y1, d0, d1, True, col)
        if "u" in seiten:
            self.lage(mat, u0, u1, y0, d0, d1, False, col)

    def leibung(self, mat, u0, u1, y0, y1, tief):
        c = (0.72, 0, 0.5, self.licht * 0.8)
        self.seite(mat, u0, y0, y1, -tief, 0, True, c)
        self.seite(mat, u1, y0, y1, -tief, 0, False, c)
        self.lage(mat, u0, u1, y0, -tief, 0, True, (0.9, 0, 0.5, self.licht * 0.8))
        self.lage(mat, u0, u1, y1, -tief, 0, False, (0.55, 0, 0.5, self.licht))

    def scheibe(self, mat, u0, u1, y0, y1, d, um, hb, art, z, hell=1.0, oben=None):
        o = y1 if oben is None else oben
        self.recht(mat, u0, u1, y0, y1, d, (hell, art / 16.0, z, min(hb / 8.0, 1.0)), [(u0 - um, y0 - o), (u1 - um, y0 - o), (u1 - um, y1 - o), (u0 - um, y1 - o)])

    def flaeche(self, mat, y0, y1, oeff, u0=0.0, u1=None, col=None):
        """Wandfläche mit rechteckigen Öffnungen [(u0, u1, y0, y1)]. Fern entfällt das Ausschneiden, dort liegen die Scheiben davor"""
        u1 = self.L if u1 is None else u1
        col = (1, 1, 0.5, self.licht) if col is None else col
        if self.st.s == 2 or not oeff:
            self.recht(mat, u0, u1, y0, y1, 0, col)
            return
        ys = sorted({y0, y1} | {min(max(q, y0), y1) for o in oeff for q in o[2:4]})
        for a, b in zip(ys[:-1], ys[1:]):
            if b - a < 1e-3:
                continue
            m = (a + b) / 2
            x = u0
            for o in sorted(o for o in oeff if o[2] < m < o[3]):
                self.recht(mat, x, o[0], a, b, 0, col)
                x = o[1]
            self.recht(mat, x, u1, a, b, 0, col)

    def fenster(self, u0, u1, y0, y1, stein, fluegel=2, gitter=False, art=0, nr=0, glas="Bueroglas", tief=0.24, raum=None, z=None):
        s = self.st.s
        um, hb = raum or ((u0 + u1) / 2, (u1 - u0) / 2 + 0.7)
        z = zufall(self.seed, nr, int(y0 * 10)) if z is None else z
        if s == 2:
            self.scheibe(glas, u0, u1, y0, y1, 0.06, um, hb, art, z)
            return
        self.leibung(stein, u0, u1, y0, y1, tief)
        self.scheibe(glas, u0, u1, y0, y1, -tief + 0.02, um, hb, art, z)
        b = 0.075
        if s == 1:
            for k in range(1, fluegel):
                m = u0 + (u1 - u0) * k / fluegel
                self.recht("Rahmen", m - b / 2, m + b / 2, y0, y1, -tief + 0.05, (0.9, 0, 0.5, 0))
            return
        r = -tief + 0.08
        for a, e in ((u0, u0 + b), (u1 - b, u1)):
            self.leiste("Rahmen", a, e, y0, y1, -tief + 0.02, r, "lr", (0.85, 0, 0.5, 0))
        for a, e in ((y0, y0 + b), (y1 - b, y1)):
            self.leiste("Rahmen", u0 + b, u1 - b, a, e, -tief + 0.02, r, "ou", (0.85, 0, 0.5, 0))
        for k in range(1, fluegel):
            m = u0 + (u1 - u0) * k / fluegel
            self.leiste("Rahmen", m - 0.055, m + 0.055, y0 + b, y1 - b, -tief + 0.02, r + 0.01, "lr", (0.9, 0, 0.5, 0))
        self.leiste("Rahmen", u0 - 0.03, u1 + 0.03, y0 - 0.05, y0, -0.02, 0.05, "lrou")
        if gitter:
            for h in (0.22, 0.40, 0.58):
                self.leiste("Rahmen", u0, u1, y0 + h, y0 + h + 0.028, -0.09, -0.06, "ou")

    def glasfeld(self, u0, u1, ys, breite, d=-0.15, art=0, glas="Bueroglas", je=3, nr=0, pf=0.07, vor=0.10, arten=None, riegel=None, hell=1.0):
        """Pfosten-Riegel-Verglasung: ys = Höhen der Riegel, breite = Feldbreite, je = Felder je Raum. riegel: Höhen ohne eigenen Raum dahinter"""
        s = self.st.s
        n = max(1, int(round((u1 - u0) / breite)))
        b = (u1 - u0) / n
        riegel = riegel or []
        stock = [y for y in ys if y not in riegel]
        for g in range(0, n, je):
            a, e = u0 + g * b, u0 + min(g + je, n) * b
            um, hb = (a + e) / 2, (e - a) / 2
            for k in range(len(stock) - 1):
                z = zufall(self.seed, nr + g, int(stock[k] * 10))
                at = art if arten is None else arten[k]
                self.scheibe(glas, a, e, stock[k], stock[k + 1], 0.06 if s == 2 and d < 0.06 else d, um, hb, at, z, hell)
        if s == 2:
            return
        for k in range(n + 1):
            u = min(max(u0 + k * b, u0 + pf / 2), u1 - pf / 2)
            if s == 0:
                self.leiste("Rahmen", u - pf / 2, u + pf / 2, ys[0], ys[-1], d, d + vor, "lr", (0.9, 0, 0.5, 0))
            else:
                self.recht("Rahmen", u - pf / 2, u + pf / 2, ys[0], ys[-1], d + 0.05, (0.9, 0, 0.5, 0))
        for y in ys:
            a, e = max(y - pf / 2, ys[0]), min(y + pf / 2, ys[-1])
            if s == 0:
                self.leiste("Rahmen", u0, u1, a, e, d, d + vor * 0.8, "ou", (0.9, 0, 0.5, 0))
            else:
                self.recht("Rahmen", u0, u1, a, e, d + 0.05, (0.9, 0, 0.5, 0))


def versetzt(P, w):
    """Umriss um w je Kante nach außen versetzt (negativ nach innen), an den Ecken auf Gehrung"""
    P = [np.array(p, float) for p in P]
    m = len(P)
    aus = []
    for i in range(m):
        a, b, c = P[i - 1], P[i], P[(i + 1) % m]
        d1, d2 = (b - a) / np.hypot(*(b - a)), (c - b) / np.hypot(*(c - b))
        n1, n2 = np.array([-d1[1], d1[0]]), np.array([-d2[1], d2[0]])
        p1, p2 = b + n1 * w[i - 1], b + n2 * w[i]
        k = d1[0] * d2[1] - d1[1] * d2[0]
        aus.append((p1 + p2) / 2 if abs(k) < 1e-6 else p1 + d1 * (((p2 - p1)[0] * d2[1] - (p2 - p1)[1] * d2[0]) / k))
    return aus


def kragdach(st, P, ueber, hu, licht=0.3, rippe=3.6, steigt=0.75, dick=0.18, attika=0.55, innen=0.5):
    """Weit auskragendes Dach: Untersicht aus Lamellen, schräge Rippen, dünner Rand, außen helles Blech, innen Kies"""
    m = len(P)
    A = versetzt(P, ueber)
    I = versetzt(P, [-innen if q > 0.05 else 0.0 for q in ueber])
    lo = hu + steigt
    for i in range(m):
        j = (i + 1) % m
        p, q, a, b = np.array(P[i], float), np.array(P[j], float), A[i], A[j]
        if ueber[i] < 0.05:
            continue
        r = (q - p) / np.hypot(*(q - p))
        k = lambda x: float((x - p) @ r)          # noqa: E731  Lage entlang der Kante, damit die Lamellen gleichmäßig laufen
        w = ueber[i]
        # Je Feld zwischen zwei Rippen strahlt unten an der Wand ein Leuchter nach oben: In der Feldmitte ist die Untersicht hell, an den Rippen und
        # zum Rand hin dunkler. Die Teilung folgt den Rippen weiter unten
        f = 2 * max(1, int(round(float(np.hypot(*(q - p))) / rippe))) if st.s < 2 and w >= 1.2 else 1
        for e in range(f):
            p1, q1, a1, b1 = p + (q - p) * e / f, p + (q - p) * (e + 1) / f, a + (b - a) * e / f, a + (b - a) * (e + 1) / f
            l1, l2 = (0.7, 0.7) if f == 1 else ((1.0, 0.42) if e % 2 == 0 else (0.42, 1.0))
            st.eck("Lamelle", [(p1[0], hu, p1[1]), (q1[0], hu, q1[1]), (b1[0], lo, b1[1]), (a1[0], lo, a1[1])],
                   [(0.7, 1, 0.5, licht * l1), (0.7, 1, 0.5, licht * l2), (1.0, 1, 0.5, licht * l2 * 0.5), (1.0, 1, 0.5, licht * l1 * 0.5)],
                   [(k(p1), 0), (k(q1), 0), (k(b1), w), (k(a1), w)])
        st.eck("Rahmen" if st.s == 2 else "Stahl", [(a[0], lo, a[1]), (b[0], lo, b[1]), (b[0], lo + dick, b[1]), (a[0], lo + dick, a[1])])
        c, d = I[i], I[j]
        st.eck("Dachblech", [(a[0], lo + dick, a[1]), (b[0], lo + dick, b[1]), (d[0], hu + attika, d[1]), (c[0], hu + attika, c[1])], (1, 1, 0.5, 0),
               [(k(a), 0), (k(b), 0), (k(d), w + innen), (k(c), w + innen)])
        st.eck("Dachblech", [(c[0], hu + attika, c[1]), (d[0], hu + attika, d[1]), (d[0], hu + 0.25, d[1]), (c[0], hu + 0.25, c[1])], (0.8, 0, 0.5, 0))
        if st.s == 2 or w < 1.2:
            continue
        n = np.array([-r[1], r[0]])
        L = float(np.hypot(*(q - p)))
        z = max(1, int(round(L / rippe)))
        for e in range(z):
            u = L * (e + 0.5) / z
            _rippe(st, p + r * u, n, w * 0.9, hu, steigt * 0.9)
    if st.s < 2:                                  # Gratrippen
        for i in range(m):
            v = A[i] - np.array(P[i], float)
            l = float(np.hypot(*v))
            if ueber[i] > 1.2 and ueber[i - 1] > 1.2:
                d1, d2 = np.array(P[i], float) - P[i - 1], np.array(P[(i + 1) % m], float) - P[i]
                if d1[0] * d2[1] - d1[1] * d2[0] < 0:
                    _rippe(st, np.array(P[i], float), v / l, l * 0.94, hu, steigt * 0.94, 0.2)
    st.flaeche("Kies", [tuple(p) for p in I], hu + 0.25, (0.95, 0, 0.5, 0))


def _rippe(st, p, n, w, hu, steigt, dick=0.13):
    q = np.array([-n[1], n[0]]) * dick / 2
    prof = [(0.0, hu - 0.62), (w, hu + steigt - 0.10), (w, hu + steigt), (0.0, hu)]
    pk = lambda s, x, y: (p[0] + n[0] * x + q[0] * s, y, p[1] + n[1] * x + q[1] * s)          # noqa: E731
    c = (0.85, 0, 0.5, 0)
    st.eck("Rahmen", [pk(-1, x, y) for x, y in prof][::-1], c)
    st.eck("Rahmen", [pk(1, x, y) for x, y in prof], c)
    if st.s == 0:
        st.eck("Rahmen", [pk(1, *prof[1]), pk(1, *prof[0]), pk(-1, *prof[0]), pk(-1, *prof[1])], c)


# Großbuchstaben als Linienzüge im Einheitsfeld
SCHRIFT = {}



def zeile(st, mat, ort, text, hoch, lage="l", licht=0.0):
    """Kleine Textzeile aus einzelnen Zeichen. ort wie bei schrift(), lage = l, m oder r (Bezugspunkt links, mittig, rechts). Liefert die Breite"""
    if not SCHRIFT:
        SCHRIFT.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "schrift.json"), encoding="utf-8")))
    Z, k = SCHRIFT["_zeichen"], hoch / 46.0
    breite = sum(Z[c][0] for c in text) * k
    x = {"l": 0.0, "m": -breite / 2, "r": -breite}[lage]
    for c in text:
        vor, P = Z[c]
        for d in np.array(P, float).reshape(-1, 3, 2):
            a, b = d[1] - d[0], d[2] - d[0]
            if a[0] * b[1] - a[1] * b[0] < 0:
                d = d[::-1]
            E = [ort(x + q[0] * k, (q[1] + 25.0) * k) for q in d]
            st.quad(mat, [q[0] for q in E], [q[1] for q in E], None, (1, 0, 0.5, licht))
        x += vor * k
    return breite


def schrift(st, mat, ort, text, hoch, weite=0.86, dick=None, licht=0.0):
    """ort(x, y): Punkt und Normale für die Lage x ab dem linken Rand und die Höhe y über der Grundlinie. hoch = Höhe der Großbuchstaben.
    Umrisse aus schrift.json (erzeugt schrift.gd). Mehrere Wörter füllen die Breite len(text) * hoch * weite, ein einzelner Eintrag läuft natürlich"""
    if not SCHRIFT:
        SCHRIFT.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "schrift.json"), encoding="utf-8")))
    worte = [text] if text in SCHRIFT else text.split(" ")
    F, x = [], 0.0
    for w in worte:
        p = np.array(SCHRIFT[w], float)
        p[:, 0] += x - p[:, 0].min()
        x = p[:, 0].max() + 20.0
        F.append(p)
    p = np.concatenate(F)
    sy = hoch / 46.0                          # 46 Einheiten hoch, Grundlinie bei -25: so steht es in der Datei
    sx = sy if len(worte) == 1 else len(text) * hoch * weite / (x - 20.0)
    for d in p.reshape(-1, 3, 2):
        a, b = d[1] - d[0], d[2] - d[0]
        if a[0] * b[1] - a[1] * b[0] < 0:
            d = d[::-1]
        E = [ort(q[0] * sx, (q[1] + 25.0) * sy) for q in d]
        st.quad(mat, [k[0] for k in E], [k[1] for k in E], None, (1, 0, 0.5, licht))
