"""Ballhaus Watzke, Kötzschenbroder Straße 1 (1898 bis 1899): Saalbau mit Schweifgiebel, Eingangsflügel, Eckturm, Holzterrasse am Biergarten.

    python ballhaus_watzke.py

Grundriss: LoD2 (© GeoSN, dl-de/by-2-0). Traufe 12,0 m, First 18,9 m, Flügelfirst 15,5 m und Terrasse 4,2 m: Oberflächenmodell DOM1 2024
(© GeoSN, dl-de/by-2-0). Straßen- und Ostseite, Turm: aus zwei freien Fotos (2010, 2023) mit nachgerechneter Kamera, auf rund 0,2 m genau.
Südseite: aus einem Foto vom anderen Elbufer (2025), auf rund 0,4 m genau. Westseite: Achsen gezählt, Lage gleichmäßig verteilt.
Nicht belegt und schlicht gehalten: Südostwand hinter den Bäumen, Hofwand neben dem Treppenhaus.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import UP, bogen, dreh, eck, fenster, leibung, oval, st, umlauf, wand, zwischen  # noqa: E402
from lib import Netz, kasten_profil, schreibe, v  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from zier import blatt, kartusche, koerper, laterne, quaderung, ranke, schnecke, text  # noqa: E402

NULL = np.array([-961.0, -3025.0])
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/stadtteile/ballhaus_watzke.glb")
A = lambda x, z: np.array([x, z]) - NULL  # noqa: E731
E1, K, F, SW, SO = A(-941.76, -3041.14), A(-957.8, -3037.55), A(-977.42, -3030.43), A(-970.56, -3011.48), A(-954.56, -3008.15)
Y1, E5, E4, E3, E2 = A(-945.18, -3021.95), A(-947.62, -3028.97), A(-941.29, -3031.17), A(-941.97, -3035.61), A(-940.95, -3035.77)
RING = [E1, K, F, SW, SO, Y1, E5, E4, E3, E2]
U1, U2 = (K - E1) / np.hypot(*(K - E1)), (F - K) / np.hypot(*(F - K))
IN = np.array([-U2[1], U2[0]]) * -1                                 # vom Giebel ins Haus
GB, FRIES, TR, UNTEN = 14.7, 11.35, 12.0, -3.2                     # Giebelbreite, Unterkante Fries, Traufe, Unterkante Sockel
MITTE = A(-943.55, -3038.47)                                       # Turmachse, aus beiden Kameras geschnitten
STEIN, ZIEGEL, DACH = "Sandsteingrau", "Klinkerocker", "Schieferschuppen"


def quad(m, u, b, c=0.0):
    """Quadrat (halbe Breite b) um m, Achse u nach Westen; c: Anteil der abgeschrägten Ecken"""
    e = np.array([-u[1], u[0]])
    e = e if e[1] > 0 else -e
    r = []
    for a, k in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p, q = m + u * a * b + e * k * b * (1 - c), m + u * a * b * (1 - c) + e * k * b
        r += [m + u * a * b + e * k * b] if c == 0 else ([p, q] if a * k > 0 else [q, p])
    return r


def innen(p, q):
    d = (q - p) / np.hypot(*(q - p))
    return np.array([d[1], -d[0]])


def schneide(poly, f):
    """Teil des Vielecks mit f(p) <= 0"""
    r = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = f(p), f(q)
        if a <= 1e-9:
            r.append(p)
        if a * b < -1e-12:
            r.append(p + (q - p) * a / (a - b))
    return r


class Haus:
    def __init__(self, stufe):
        self.n, self.s, self.z = Netz(), stufe, 0

    # ---- Kleinteile ----
    def q(self, mat, R, x, y, t, b, h, d, f=st(0.4, 0.0), ohne=("-z",)):
        """Quader: Mitte x, y; t = Tiefe der Vorderseite (negativ: vor der Wand)"""
        self.n.quader(mat, R.p(x, y, t + d / 2), (b, h, d), R.u, UP, f, ohne=ohne)

    def fen(self, R, o, senk=(1 / 3, 2 / 3), waag=(), t=0.0, tiefe=0.22, rahmen="Fensterrot", laib=STEIN, raum=0, licht=None, rb=None):
        self.z += 1
        if self.s < 2:
            leibung(self.n, laib, R, o, tiefe, st(0.4, 0.0, 0.75), t=t)
        fenster(self.n, R, o, t + (tiefe if self.s < 2 else -0.02), rahmen, "GlasHaus", senk, waag, br=0.07, spr=0.06, stufe=self.s, licht=(self.z * 37 % 101) / 101.0 if licht is None else licht, raum=raum, rb=rb)

    def rahmen(self, R, x0, x1, y0, y1, b=0.32, bank=True):
        if self.s == 2:
            return
        for x in (x0 - b / 2, x1 + b / 2):
            self.q(STEIN, R, x, (y0 + y1) / 2, -0.06, b, y1 - y0, 0.06)
        self.q(STEIN, R, (x0 + x1) / 2, y1 + b * 0.6, -0.07, x1 - x0 + 2 * b, b * 1.2, 0.07)
        if bank:
            self.q(STEIN, R, (x0 + x1) / 2, y0 - 0.14, -0.14, x1 - x0 + 2 * b + 0.1, 0.24, 0.14, st(0.5, 0.0))
        for x, k in ((x0 - b - 0.07, 1), (x1 + b + 0.07, 1)):          # Läuferquader in halber Höhe
            for y in (0.24, 0.74):
                self.q(STEIN, R, x, y0 + (y1 - y0) * y, -0.05, 0.2, 0.36, 0.05)

    def giebel(self, R, x0, x1, y0, h):
        """Dreieckgiebel über einem Fenster"""
        if self.s == 2:
            return
        m = (x0 + x1) / 2
        self.n.vieleck(STEIN, [R.p(x0 + 0.1, y0 + 0.1, -0.1), R.p(x1 - 0.1, y0 + 0.1, -0.1), R.p(m, y0 + h - 0.05, -0.1)], st(0.45, 0.0), None, R.a)
        self.q(STEIN, R, m, y0 + 0.05, -0.32, x1 - x0, 0.14, 0.32, st(0.5, 0.0))
        for a, b in (((x0, y0 + 0.1), (m, y0 + h)), ((m, y0 + h), (x1, y0 + 0.1))):
            self.n.stab(STEIN, R.p(a[0], a[1], -0.15), R.p(b[0], b[1], -0.15), kasten_profil(0.32, 0.13), UP, farbe=st(0.5, 0.0))

    def bogenrahmen(self, R, o, b, vor=0.07, stein=False):
        """Sandsteinband um einen Bogen, mit Quadern am Gewände und Schlussstein"""
        if self.s == 2:
            return
        l = o["oben"]
        x0, x1 = l[0][0], l[-1][0]
        m, r, yk = (x0 + x1) / 2, (x1 - x0) / 2, l[0][1]
        if stein:                                                     # Erdgeschoss: abgetreppte Werksteinfläche um den Bogen, Maße am Frontfoto abgelesen
            h, loch = max(y for _, y in l) - yk, Polygon([(x0, o["yb"] - 1)] + list(l) + [(x1, o["yb"] - 1)])
            f = unary_union([box(x0 - b, o["yb"], x1 + b, yk + 0.72 * h), box(m - 1.21 * r, yk, m + 1.21 * r, yk + 1.34 * h), box(m - 0.45 * r, yk + h, m + 0.45 * r, yk + 1.62 * h)])
            koerper(self.n, STEIN, R, f.difference(loch), -0.05, 0.0, st(0.4, 0.0), hinten=False)
            if self.s == 0:
                koerper(self.n, STEIN, R, loch.buffer(0.1).difference(loch).intersection(box(x0 - 1, yk, x1 + 1, yk + h + 1)), -0.08, -0.05, st(0.5, 0.0), hinten=False)
            return
        h = max(y for _, y in l) - yk
        w = np.linspace(np.pi, 0, 13 if self.s == 0 else 7)
        for a, c in zip(w[:-1], w[1:]):
            i, k = [[(m + np.cos(g) * (r + e), yk + np.sin(g) * (h + e)) for g in (a, c)] for e in (0, b)]
            self.n.vieleck(STEIN, [R.p(*i[0], -vor), R.p(*i[1], -vor), R.p(*k[1], -vor), R.p(*k[0], -vor)], st(0.4, 0.0), None, R.a)
            self.n.vieleck(STEIN, [R.p(*k[0], -vor), R.p(*k[1], -vor), R.p(*k[1], 0), R.p(*k[0], 0)], st(0.5, 0.0))
        for x in (x0 - b / 2, x1 + b / 2):
            self.q(STEIN, R, x, (o["yb"] + yk) / 2, -vor + 0.02, b * 0.75, yk - o["yb"], vor - 0.02)
        self.q(STEIN, R, m, yk + h + b * 0.55, -vor - 0.09, 0.5, b * 1.25, vor + 0.09, st(0.35, 0.0))

    def spitze(self, m, u, b, y0, y1):
        """Hohler Zeltdachhelm aus Blech mit Kugel"""
        h = y1 - y0
        p = [(0, y0), (-b * 0.3, y0 + h * 0.05), (-b * 0.5, y0 + h * 0.13), (-b * 0.64, y0 + h * 0.3), (-b * 0.76, y0 + h * 0.6), (-b * 0.87, y0 + h * 0.94)]
        umlauf(self.n, "Turmblech", quad(m, u, b), p if self.s == 0 else [p[0], p[2], p[-1]], st(0.4, 0.0))
        if self.s < 2:
            dreh(self.n, "Turmblech", m, [(0.0, y1 - 0.2), (0.08, y1 - 0.17), (0.11, y1 - 0.08), (0.08, y1 + 0.01), (0.0, y1 + 0.04)], 8)

    def pfeiler(self, m, u, b, yk, y0, y1, ys):
        """Eckpfeiler auf einer Konsole: Konsole ab yk, Schaft y0 bis y1, Helm bis ys"""
        n = self.n
        if self.s < 2:
            umlauf(n, STEIN, quad(m, u, b * 0.35), [(0, yk), (b * 0.12, yk + 0.35), (b * 0.2, yk + 0.55), (b * 0.6, y0 - 0.25), (b * 0.85, y0 - 0.12), (b * 0.85, y0), (b * 0.6, y0 + 0.02)], st(0.5, 0.0))
        umlauf(n, STEIN, quad(m, u, b * 0.92), [(0, y0 if self.s < 2 else yk), (0, y1 - 0.25), (b * 0.25, y1 - 0.08), (b * 0.25, y1)], st(0.4, 0.0), deckel="Turmblech")
        self.spitze(m, u, b * 0.97, y1, ys)

    # ---- Wände ----
    def mauer(self, p, q, mat, loecher, x0=0.0, x1=None, oben=None, sockel=True, fries=True):
        R, L = zwischen(p, q)
        x1 = L if x1 is None else x1
        n = self.n
        l = loecher if self.s < 2 else []
        yo = FRIES if fries else TR - 0.2
        ob = [dict(o, yb=max(o["yb"], 0.0)) for o in l]
        wand(n, mat, R, [(x0, 0.0), (x1, 0.0)], oben or [(x0, TR - 0.2), (x1, TR - 0.2)], ob, st(0.35, 1.0))
        if fries and not oben:
            wand(n, STEIN, R, [(x0, yo), (x1, yo)], [(x0, TR - 0.2), (x1, TR - 0.2)], [], st(0.45, 0.0), t=-0.03)
        so = ("Sockelstein" if self.s else STEIN) if sockel else mat
        ts = -0.06 if sockel and self.s < 2 else 0.0
        a, b = (x0 - (0.06 if x0 == 0 and sockel else 0), x1 + (0.06 if x1 == L and sockel else 0))
        wand(n, so, R, [(a, UNTEN), (b, UNTEN)], [(a, 0.0), (b, 0.0)], [eck(o["oben"][0][0], o["oben"][-1][0], o["yb"], 0.0) for o in l if o["yb"] < -0.01], (st(0.6, 1.0) if self.s else st(0.8, 0.0, 0.6)) if sockel else st(0.5, 1.0), t=ts)
        if sockel and self.s < 2:
            offen = sorted((o["oben"][0][0], o["oben"][-1][0]) for o in l if o["yb"] < -0.01 and max(y for _, y in o["oben"]) > 0)
            for c, d in zip([a] + [e for _, e in offen], [e for e, _ in offen] + [b]):
                n.vieleck(STEIN, [R.p(c, 0, ts), R.p(d, 0, ts), R.p(d, 0, 0), R.p(c, 0, 0)], st(0.6, 0.0), None, UP)
        if sockel and self.s == 0:                                     # große Quader mit schmalen Fugen, oben eine glatte Deckschicht
            tief = [dict(o, yb=UNTEN) if "unten" not in o else o for o in l if o["yb"] < -0.01]
            quaderung(n, STEIN, R, a, b, -2.3, -0.24, ts, tief, schicht=0.66, lang=1.45, vor=0.035, fase=0.014, fuge=0.007, farbe=None)
            quaderung(n, STEIN, R, a, b, -0.24, -0.01, ts, tief, schicht=0.23, lang=1.9, vor=0.06, fase=0.02, fuge=0.004)
        return R, L

    def zahnschnitt(self, R, x0, x1, y, t=0.0, b=0.13, h=0.14, d=0.12):
        k = int((x1 - x0) / (2 * b)) if self.s == 0 else 0
        for i in range(k):
            self.q(STEIN, R, x0 + (x1 - x0) * (i + 0.5) / k, y, t - d, b, h, d, st(0.5, 0.0))

    def keller(self, R, xs):
        for x in xs if self.s < 2 else ():
            self.q("Schildschwarz", R, x, -1.02, -0.105, 0.78, 0.30, 0.02)
            for k in range(6 if self.s == 0 else 0):
                self.q("Rinne", R, x - 0.33 + 0.132 * k, -1.02, -0.12, 0.02, 0.30, 0.015)

    def eckquader(self, R, xs, hoch=(2.65, 4.95, 7.0, 9.25, 11.0)):
        if self.s == 2:
            return
        for x, s in xs:
            for y in hoch:
                self.q(STEIN, R, x + s * 0.33, y, -0.025, 0.66, 0.5, 0.025)

    def strasse(self):
        """Eingangsflügel mit Turmfeld (links) und Saalbau mit Schweifgiebel"""
        W = (1 / 3, 2 / 3)
        zw = [bogen(2.12, 0.66, 9.05, 7.8, n=8), bogen(3.04, 0.66, 9.05, 7.8, n=8)]
        f1, eg = eck(1.86, 3.35, 2.72, 5.92), eck(1.86, 3.35, -0.88, 1.0)
        a, b = eck(7.15, 9.22, 5.02, 9.06), eck(12.38, 14.48, 5.02, 7.85)
        ab, tu = bogen(8.22, 2.4, 1.97, 0.12, n=12), bogen(13.45, 2.38, 1.94, -1.42, n=12)
        l = zw + [f1, eg, a, b, ab, tu]
        R, L = self.mauer(E1, K, ZIEGEL, l)
        for o in zw:
            self.fen(R, o, (0.5,), (8.6,))
        self.fen(R, f1, (0.5,), (3.8, 4.6))
        self.fen(R, eg, (0.5,), (0.1,))
        self.fen(R, a, W, (6.35, 7.7), raum=3, licht=0.12, rb=5.0)
        self.fen(R, b, W, (6.4,), raum=3, licht=0.12, rb=5.0)
        self.fen(R, ab, W, (0.95, 1.97), raum=2, rb=3.4)
        self.tuer(R, tu)
        self.zwilling(R, zw)
        self.rahmen(R, 1.86, 3.35, 2.72, 5.92, 0.27)
        self.rahmen(R, 1.86, 3.35, -0.88, 1.0, 0.24, bank=False)
        self.rahmen(R, 7.15, 9.22, 5.02, 9.06)
        self.rahmen(R, 12.38, 14.48, 5.02, 9.06)
        if self.s < 2:
            self.q(STEIN, R, 2.6, 6.36, -0.3, 2.6, 0.18, 0.3, st(0.55, 0.0))
            self.q(STEIN, R, 13.43, 8.45, -0.02, 2.1, 1.2, 0.02)          # Blendfeld mit zwei flachen Bögen
            for x in (12.95, 13.91):
                self.q(STEIN, R, x, 8.3, -0.05, 0.8, 0.7, 0.03)
        self.giebel(R, 6.48, 9.72, 9.62, 1.15)
        self.giebel(R, 11.78, 14.98, 9.62, 1.15)
        self.bogenrahmen(R, ab, 0.42, stein=True)
        self.bogenrahmen(R, tu, 0.42, stein=True)
        self.eckquader(R, ((0, 1), (L, -1)))
        self.zahnschnitt(R, 0.2, L - 0.2, TR - 0.42)
        self.keller(R, (7.7, 8.75))
        for x in (11.72, 15.18):                                       # Laternen beiderseits der Tür
            laterne(n=self.n, R=R, x=x, y=1.45, t=0.0, stufe=self.s, g=1.35)
        for i in range(5 if self.s < 2 else 1):                        # Freitreppe
            h = 0.68 * (5 - i) / 5 if self.s < 2 else 0.68
            self.q("Stufe", R, 13.45, -2.1 + h / 2 - 0.3, -0.7 - 0.34 * (i + 1), 4.2 + 0.5 * i, h + 0.6, 0.7 + 0.34 * (i + 1), st(0.55, 0.0))
        # Saalbau
        b1, b2, b3 = bogen(3.12, 2.42, 9.35, 5.0, n=14), bogen(7.32, 2.8, 9.45, 5.0, n=14), bogen(11.45, 2.42, 9.35, 5.0, n=14)
        e = [bogen(x, 2.36, 1.95, 0.1, n=12) for x in (3.14, 7.32, 11.45)]
        gf = bogen(7.32, 1.2, 17.35, 16.0, n=10)
        ok = [oval(x, 0.86, 16.07, 16.93, n=12) for x in (5.04, 9.63)]
        kl = [eck(x - 0.25, x + 0.25, 13.55, 14.1) for x in (2.18, 12.5)]
        kontur = [(0, 16.0), (2.78, 16.0), (2.785, 18.0), (3.6, 18.0), (6.25, 19.55), (8.42, 19.55), (11.1, 18.0), (11.9, 18.0), (11.905, 16.0), (GB, 16.0)]
        R, L = self.mauer(K, F, ZIEGEL, [b1, b2, b3, gf] + e + ok + kl, x1=GB, oben=kontur)
        for o, yk in ((b1, 9.16), (b2, 9.2), (b3, 9.16)):
            self.fen(R, o, W, (6.4, 7.75, yk), tiefe=0.28, raum=3, licht=0.12, rb=6.5)
            self.bogenrahmen(R, o, 0.4, 0.12)
            x0, x1 = o["oben"][0][0], o["oben"][-1][0]
            if self.s < 2:
                self.q(STEIN, R, (x0 + x1) / 2, 4.86, -0.2, x1 - x0 + 0.7, 0.2, 0.2, st(0.55, 0.0))
                self.zahnschnitt(R, x0 - 0.2, x1 + 0.2, 4.69, 0.0, 0.11, 0.13, 0.12)
                for x in (x0 - 0.3, x1 + 0.3):
                    self.q(STEIN, R, x, 9.32, -0.2, 0.62, 0.18, 0.2, st(0.5, 0.0))
        for o in e:
            self.fen(R, o, W, (0.95, 1.95), raum=2, rb=3.4)
            self.bogenrahmen(R, o, 0.42, stein=True)
        self.fen(R, gf, (0.5,), (17.2,))
        self.bogenrahmen(R, gf, 0.24)
        for o in ok:
            self.fen(R, o, (0.5,), (16.5,))
            if self.s < 2:
                m = (o["oben"][0][0] + o["oben"][-1][0]) / 2
                w = np.linspace(0, 2 * np.pi, 13)
                for a0, a1 in zip(w[:-1], w[1:]):
                    self.n.vieleck(STEIN, [R.p(m + np.cos(k) * r, 16.5 + np.sin(k) * r, -0.05) for k, r in ((a0, 0.43), (a0, 0.68), (a1, 0.68), (a1, 0.43))], st(0.4, 0.0), None, R.a)
        for o, x in zip(kl, (2.18, 12.5)):
            self.fen(R, o, (0.5,), ())
            self.rahmen(R, x - 0.25, x + 0.25, 13.55, 14.1, 0.14)
            self.giebel(R, x - 0.55, x + 0.55, 14.3, 0.38)
        self.keller(R, (2.6, 6.7, 7.75, 10.95, 12.0))
        self.eckquader(R, ((0, 1), (GB, -1)), (2.65, 4.95, 7.0, 9.25, 11.6))
        self.schweifgiebel(R, kontur)
        c, cb = eck(16.55, 18.6, 5.02, 8.95), bogen(17.55, 2.3, 1.9, 0.1, n=12)
        self.mauer(K, F, ZIEGEL, [c, cb], x0=GB)
        self.fen(R, c, W, (6.35, 7.65), raum=3, licht=0.12, rb=5.0)
        self.fen(R, cb, W, (0.95, 1.9), raum=2, rb=3.4)
        self.rahmen(R, 16.55, 18.6, 5.02, 8.95)
        self.giebel(R, 15.95, 19.2, 9.5, 1.15)
        self.bogenrahmen(R, cb, 0.42, stein=True)
        self.eckquader(R, ((L, -1),))
        self.zahnschnitt(R, GB + 0.2, L - 0.2, TR - 0.42)
        self.keller(R, (17.0, 18.1))
        laterne(self.n, R, L - 0.35, 1.45, 0.0, self.s, g=1.35)
        if self.s < 2:
            for x in (0.05, GB + 0.1):                                 # Fallrohre
                self.n.rohr("Rinne", [R.p(x, -2.0, -0.13), R.p(x, 11.9, -0.13)], 0.06, 6, enden=False)

    def zwilling(self, R, zw):
        """Gekuppeltes Rundbogenfenster des Turms mit Säulchen"""
        if self.s == 2:
            return
        x0, x1 = zw[0]["oben"][0][0], zw[1]["oben"][-1][0]
        for o in zw:
            self.bogenrahmen(R, o, 0.2, 0.05)
        self.q(STEIN, R, (x0 + x1) / 2, 7.68, -0.16, x1 - x0 + 0.6, 0.2, 0.16, st(0.5, 0.0))
        m = (x0 + x1) / 2
        self.n.rohr(STEIN, [R.p(m, 7.8, -0.03), R.p(m, 9.0, -0.03)], 0.09, 8, enden=False)

    def tuer(self, R, o):
        n = self.n
        self.fen(R, dict(o, yb=0.9), (1 / 3, 2 / 3), (1.94,), tiefe=0.4)
        if self.s == 2:
            return
        x0, x1 = o["oben"][0][0], o["oben"][-1][0]
        leibung(n, STEIN, R, eck(x0, x1, o["yb"], 0.9), 0.4, st(0.45, 0.0, 0.7))
        n.vieleck("Holztuer", [R.p(x, y, 0.4) for x, y in ((x0, o["yb"]), (x1, o["yb"]), (x1, 0.95), (x0, 0.95))], st(0.4, 0.0), None, R.a)
        for x, b in ((x0 + 0.36, 0.44), ((x0 + x1) / 2, 0.86), (x1 - 0.36, 0.44)):
            n.vieleck("GlasHaus", [R.p(x + a * b / 2, y, 0.38) for a, y in ((-1, -0.55), (1, -0.55), (1, 0.75), (-1, 0.75))], (1, 0, 0.6, 1), None, R.a)

    def schweifgiebel(self, R, kontur):
        n = self.n
        n.vieleck(ZIEGEL, [R.p(x, y, 0.45) for x, y in [(0, 12.0)] + kontur + [(GB, 12.0)]], st(0.5, 1.0), None, -R.a)
        for (x0, y0), (x1, y1) in zip(kontur[:-1], kontur[1:]):        # Abdeckung und Schrägen
            if abs(x1 - x0) < 0.1:
                continue
            if self.s == 2:
                n.vieleck(STEIN, [R.p(x0, y0, -0.1), R.p(x1, y1, -0.1), R.p(x1, y1, 0.5), R.p(x0, y0, 0.5)], st(0.5, 0.0))
                continue
            n.stab(STEIN, R.p(x0, y0 + 0.14, 0.12), R.p(x1, y1 + 0.14, 0.12), kasten_profil(0.86, 0.28), UP, farbe=st(0.5, 0.0))
            n.stab(STEIN, R.p(x0, y0 + 0.34, 0.1), R.p(x1, y1 + 0.34, 0.1), kasten_profil(1.04, 0.14), UP, farbe=st(0.55, 0.0))
        P = lambda x, t=0.12: R.p(x, 0, t)[[0, 2]]  # noqa: E731
        for x in (0.0, GB):
            self.pfeiler(P(x), R.u[[0, 2]], 0.45, 13.35, 14.95, 16.68, 18.2)
        for x in (3.17, 11.52):                                        # innere Pfeiler mit Nischen
            umlauf(n, STEIN, quad(P(x), R.u[[0, 2]], 0.42), [(0, 15.9), (0, 18.3), (0.14, 18.42), (0.14, 18.55)], st(0.4, 0.0), deckel="Turmblech")
            self.n.quader("Turmblech", R.p(x, 18.77, 0.12), (0.52, 0.44, 0.52), R.u, UP, st(0.6, 0.0))
            self.spitze(P(x), R.u[[0, 2]], 0.24, 18.99, 20.1)
            if self.s < 2:
                o = bogen(x, 0.44, 17.6, 16.3, n=6)
                n.vieleck(STEIN, [R.p(a, b, -0.31) for a, b in [(o["oben"][-1][0], 16.3)] + o["oben"][::-1] + [(o["oben"][0][0], 16.3)]], st(0.85, 0.0, 0.7), None, R.a)
        if self.s < 2:                                                 # Rollwerk zwischen Eckpfeiler und Innenpfeiler
            y0, ecken = 16.12, 20 if self.s == 0 else 10
            for x0, vz in ((0.45, 1), (GB - 0.45, -1)):
                rollen = [(0.42, 0.42, 0.27), (1.22, 0.92, 0.30), (2.02, 1.62, 0.31)]
                p = [(0.0, -0.1), (2.36, -0.1), (2.36, 1.95), (2.02, 1.9), (1.78, 1.28), (1.45, 1.05), (1.22, 1.18), (0.98, 0.72), (0.66, 0.5), (0.42, 0.66), (0.12, 0.42), (0.0, 0.42)]
                f = unary_union([Polygon([(x0 + vz * a, y0 + b) for a, b in p])] + [Point(x0 + vz * a, y0 + b).buffer(q, quad_segs=ecken // 4) for a, b, q in rollen])
                koerper(n, STEIN, R, f, -0.02, 0.36, st(0.55, 0.0))
                for a, b, q in rollen:
                    schnecke(n, STEIN, R, x0 + vz * a, y0 + b, -0.02, q, -vz, np.pi * (0.9 if vz > 0 else 0.1), q * 0.36, 0.09, 2.0, st(0.5, 0.0), self.s)
        m = 7.33                                                       # Bekrönung: geschweifte Kartusche mit Voluten und Wappenfeld
        if self.s == 2:
            self.n.quader(STEIN, R.p(m, 20.3, 0.12), (2.3, 1.6, 0.5), R.u, UP, st(0.45, 0.0))
        else:
            d = [(-1.3, 20.92), (-1.05, 20.94), (-0.85, 21.02), (-0.65, 21.13), (-0.45, 21.18), (-0.25, 21.1)]
            d += [(-a, y) for a, y in d[::-1]]
            koerper(n, STEIN, R, Polygon([(m + a, b) for a, b in [(-1.11, 19.62), (1.11, 19.62)] + [(min(max(a, -1.11), 1.11), y - 0.02) for a, y in d[::-1]]]), -0.1, 0.4, st(0.5, 0.0))
            self.n.quader(STEIN, R.p(m, 19.66, 0.12), (2.45, 0.22, 0.74), R.u, UP, st(0.55, 0.0))
            for hoch, b, h in ((-0.24, 0.66, 0.12), (-0.12, 0.8, 0.12), (0.0, 0.96, 0.12)):
                n.zug(STEIN, [R.p(m + a * (1 + hoch * 0.45), y + hoch, 0.13) for a, y in d], kasten_profil(b, h), UP, farbe=st(0.6, 0.0))
            for vz in (1, -1):
                schnecke(n, STEIN, R, m + vz * 0.3, 21.06, -0.36, 0.17, -vz, np.pi / 2, 0.08, 0.12, 1.8, st(0.5, 0.0), self.s)
                if self.s == 0:
                    ranke(n, STEIN, R, m + vz * 0.60, 20.55, -0.1, 0.20, vz, np.pi / 2, 1.1, st(0.6, 0.0))
                    ranke(n, STEIN, R, m + vz * 0.60, 20.08, -0.1, 0.19, -vz, -np.pi / 2, 1.1, st(0.6, 0.0))
            n.rohr(STEIN, [R.p(m, 21.08, -0.46), R.p(m, 21.08, 0.1)], 0.15, 8)
            kartusche(n, STEIN, R, m, 20.3, -0.1, 0.66, 0.95, st(0.45, 0.0), self.s)
            self.q(STEIN, R, 7.35, 13.8, -0.08, 7.2, 1.25, 0.08, st(0.45, 0.0))     # Namenstafel, nur die Gattung ohne Firmennamen
            text(n, "Gold", R, "Ballhaus", 7.35, 13.53, 0.60, -0.10, 0.05, 0.004, 0.06, rand=self.s == 0)
            for x in (3.86, 10.84):
                self.q(STEIN, R, x, 13.8, -0.12, 0.14, 1.1, 0.12, st(0.5, 0.0))
            for y in (13.2, 14.4):
                self.q(STEIN, R, 7.35, y, -0.14, 7.4, 0.12, 0.14, st(0.5, 0.0))
            for x in (3.7, 11.0):
                for y in (13.2, 14.4):
                    self.n.rohr(STEIN, [R.p(x, y, -0.16), R.p(x, y, 0.0)], 0.2, 8)
        self.n.quader("Turmblech", R.p(m, 21.34, 0.13), (0.54, 0.24, 0.54), R.u, UP, st(0.6, 0.0))
        umlauf(n, "Turmblech", quad(P(m), R.u[[0, 2]], 0.2), [(0, 21.45), (-0.1, 22.15)], st(0.4, 0.0), deckel="Turmblech")

    def seiten(self):
        W = (1 / 3, 2 / 3)
        # Westseite zum Biergarten: vier Achsen
        xs = (2.5, 7.3, 12.1, 16.9)
        o = [eck(x - 1.02, x + 1.02, 4.4, 8.95) for x in xs] + [bogen(x, 2.3, 1.9, 0.1 if i else -1.9, n=10) for i, x in enumerate(xs)]
        R, L = self.mauer(F, SW, ZIEGEL, o)
        for x, p in zip(xs, o[:4]):
            self.fen(R, p, W, (6.35, 7.65), raum=3, licht=0.12, rb=6.0)
            self.rahmen(R, x - 1.02, x + 1.02, 4.4, 8.95, bank=False)
            self.giebel(R, x - 1.62, x + 1.62, 9.5, 1.15)
        for p in o[4:]:
            self.fen(R, p, W, (0.95, 1.9), raum=2, rb=3.4)
            self.bogenrahmen(R, p, 0.42, stein=True)
        self.eckquader(R, ((0, 1), (L, -1)))
        self.terrasse(R)
        # Südseite zur Elbe
        o = [eck(2.8, 4.86, 5.2, 9.2), eck(6.3, 6.95, 7.0, 8.2), eck(8.4, 9.02, 7.0, 8.2), oval(8.62, 1.44, 2.55, 3.4, n=12), bogen(8.43, 1.24, 0.42, -1.8, n=10),
             bogen(3.58, 2.36, 1.9, -0.05, n=12), bogen(11.45, 1.85, 2.1, -0.05, n=12), bogen(14.5, 1.95, 2.1, -0.05, n=12)]
        R, L = self.mauer(SW, SO, ZIEGEL, o)
        self.fen(R, o[0], W, (6.9, 7.3))
        self.rahmen(R, 2.8, 4.86, 5.2, 9.2, bank=False)
        self.giebel(R, 2.2, 5.45, 9.7, 1.1)
        for p in o[1:3]:
            self.fen(R, p, (0.5,), ())
            self.rahmen(R, p["oben"][0][0], p["oben"][-1][0], 7.0, 8.2, 0.16)
        self.fen(R, o[3], (0.5,), ())
        self.fen(R, o[4], (0.5,), (0.42,), rahmen="Holztuer")
        self.bogenrahmen(R, o[4], 0.32, stein=True)
        for p in o[5:]:
            self.fen(R, p, W, (1.0, 1.95), raum=2, rb=3.4)
            self.bogenrahmen(R, p, 0.38, stein=True)
        self.eckquader(R, ((0, 1),))
        if self.s < 2:
            self.q(STEIN, R, 8.62, 2.97, -0.05, 2.1, 0.02, 0.05)
            w = np.linspace(0, 2 * np.pi, 13)
            for a0, a1 in zip(w[:-1], w[1:]):
                self.n.vieleck(STEIN, [R.p(8.62 + np.cos(k) * a, 2.975 + np.sin(k) * b, -0.05) for k, a, b in ((a0, 0.72, 0.43), (a0, 1.04, 0.68), (a1, 1.04, 0.68), (a1, 0.72, 0.43))], st(0.4, 0.0), None, R.a)
            for x0, x1, y0, y1 in ((11.1, 15.0, 4.1, 5.3), (10.5, 14.5, 7.1, 8.25)):   # Blendfelder
                self.rahmen(R, x0, x1, y0, y1, 0.2)
            self.balkon(R, 3.83)
        # Südostwand: zwei Bogenfenster sichtbar, danach verputzt
        o = [bogen(x, 1.9, 2.1, -0.05, n=10) for x in (2.2, 5.4)]
        R, L = self.mauer(SO, Y1, ZIEGEL, o, x1=7.6)
        for p in o:
            self.fen(R, p, W, (1.0, 1.95), raum=2, rb=3.4)
            self.bogenrahmen(R, p, 0.38, stein=True)
        self.mauer(SO, Y1, "Putzgelb", [], x0=7.6, sockel=False, fries=False)
        # Hofseite: verputzt
        o = [eck(1.8, 3.0, 10.0, 11.35), eck(1.35, 2.65, 5.35, 8.1), eck(1.2, 2.4, 0.4, 2.6)]
        R, L = self.mauer(Y1, E5, "Putzgelb", o, sockel=False, fries=False)
        for p in o:
            self.fen(R, p, (0.5,), (p["yb"] + 0.7 * (p["oben"][0][1] - p["yb"]),), laib="Putzgelb")
            self.rahmen(R, p["oben"][0][0], p["oben"][-1][0], p["yb"], p["oben"][0][1], 0.16)
        self.mauer(E5, E4, "Putzgelb", [], sockel=False, fries=False)
        # Ostseite des Turms und Rücksprung
        o = [eck(2.2, 3.14, y, h) for y, h in ((7.95, 9.57), (5.28, 6.32), (2.68, 3.76), (-0.9, 1.27))]
        R, L = self.mauer(E4, E3, ZIEGEL, o)
        for p in o:
            self.fen(R, p, (0.5,), (p["yb"] + 0.6 * (p["oben"][0][1] - p["yb"]),))
            self.rahmen(R, 2.2, 3.14, p["yb"], p["oben"][0][1], 0.2, bank=False)
        self.eckquader(R, ((0, 1),))
        self.mauer(E3, E2, ZIEGEL, [])
        zw = [bogen(2.27, 0.68, 9.0, 7.8, n=8), bogen(3.2, 0.68, 9.0, 7.8, n=8)]
        o = zw + [eck(1.98, 3.55, 2.72, 5.88), eck(2.0, 3.5, -1.6, 0.94)]
        R, L = self.mauer(E2, E1, ZIEGEL, o)
        for p in zw:
            self.fen(R, p, (0.5,), (8.6,))
        self.zwilling(R, zw)
        self.fen(R, o[2], (0.5,), (3.8, 4.6))
        self.rahmen(R, 1.98, 3.55, 2.72, 5.88, 0.27)
        self.rahmen(R, 2.0, 3.5, -1.6, 0.94, 0.26, bank=False)
        if self.s < 2:
            self.q(STEIN, R, 2.76, 6.3, -0.3, 2.7, 0.18, 0.3, st(0.55, 0.0))
            leibung(self.n, STEIN, R, o[3], 0.25, st(0.45, 0.0, 0.7))
        self.n.vieleck("Holztuer", [R.p(x, y, 0.25 if self.s < 2 else -0.08) for x, y in ((2.0, -1.6), (3.5, -1.6), (3.5, 0.94), (2.0, 0.94))], st(0.5, 0.0), None, R.a)
        self.eckquader(R, ((0, 1), (L, -1)))

    def balkon(self, R, m):
        """Steinbalkon der Südseite auf Konsolen"""
        self.q(STEIN, R, m, 4.98, -1.0, 3.2, 0.24, 1.0, st(0.55, 0.0))
        self.q(STEIN, R, m, 5.98, -0.98, 3.1, 0.16, 0.24, st(0.5, 0.0), ohne=())
        for s in (-1, 1):
            self.q(STEIN, R, m + s * 1.42, 5.98, -0.98, 0.24, 0.16, 0.98, st(0.5, 0.0))
            self.q(STEIN, R, m + s * 1.42, 5.5, -0.98, 0.26, 0.85, 0.26, ohne=())
            self.q(STEIN, R, m + s * 1.2, 4.45, -0.7, 0.3, 0.85, 0.7, st(0.6, 0.0))
        for i in range(9 if self.s == 0 else 0):
            self.n.rohr(STEIN, [R.p(m - 1.16 + i * 0.29, 5.1, -0.86), R.p(m - 1.16 + i * 0.29, 5.9, -0.86)], 0.07, 6, enden=False)

    def terrasse(self, R):
        """Holzterrasse vor den Saalfenstern: Boden 4,2 m (DOM1), 5 m tief, 15 m lang"""
        n, x0, x1, t = self.n, 0.0, 15.0, -5.05
        self.q("Holzrot", R, (x0 + x1) / 2, 4.08, t, x1 - x0, 0.2, 5.05, st(0.5, 0.0), ohne=("-z",))
        for y, b in (((3.75, 0.24), (3.3, 0.2)) if self.s < 2 else ((3.6, 0.5),)):
            self.q("Holzrot", R, (x0 + x1) / 2, y, t + 0.1, x1 - x0, b, 0.2, st(0.5, 0.0), ohne=())
        for i in range(5):
            x = x0 + 0.15 + (x1 - x0 - 0.3) * i / 4
            self.q("Holzrot", R, x, 0.75, t + 0.1, 0.24, 6.2, 0.24, st(0.5, 0.0), ohne=("-y",))
            if self.s < 2:
                self.q("Holzrot", R, x, 3.8, t + 0.1, 0.16, 0.24, 4.9, st(0.5, 0.0))
        l = [(x0, 0.0), (x0, t + 0.08), (x1, t + 0.08), (x1, 0.0)]
        for (a, ta), (b, tb) in zip(l[:-1], l[1:]):
            for y, h in ((5.2, 0.1), (4.35, 0.08)):
                n.stab("Holzrot", R.p(a, y, ta), R.p(b, y, tb), kasten_profil(0.12, h), UP, farbe=st(0.5, 0.0))
            w = np.hypot(b - a, tb - ta)
            k = int(w / 0.2) if self.s == 0 else 0
            for i in range(k):
                f = (i + 0.5) / k
                n.stab("Holzrot", R.p(a + (b - a) * f, 4.35, ta + (tb - ta) * f), R.p(a + (b - a) * f, 5.2, ta + (tb - ta) * f), kasten_profil(0.09, 0.03), R.a if ta == tb else R.u, enden=False, farbe=st(0.5, 0.0))
            for i in range(int(w / 2.4) if self.s == 0 else 0):         # Brettfelder mit Raute
                f = (i + 0.5) / int(w / 2.4)
                c, e, o = R.p(a + (b - a) * f, 4.775, ta + (tb - ta) * f), R.u if ta == tb else R.a, R.a if ta == tb else -R.u if a == x0 else R.u
                n.quader("Holzrot", c, (0.62, 0.8, 0.05), e, UP, st(0.5, 0.0))
                for g, mat in ((0.24, "Schildcreme"), (0.17, "Holzrot")):
                    for vo in (1, -1):
                        n.vieleck(mat, [c + e * g * x * vo + UP * g * 1.3 * y + o * vo * (0.028 if g > 0.2 else 0.031) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))], st(0.4, 0.0), doppelt=True)
            if self.s:
                n.vieleck("Holzrot", [R.p(a, 4.35, ta), R.p(b, 4.35, tb), R.p(b, 5.2, tb), R.p(a, 5.2, ta)], st(0.6, 0.0), doppelt=True)

    # ---- Dächer ----
    def flaechen(self, poly, ebenen):
        """Dachhaut über einem Vieleck als untere Hülle geneigter Ebenen [(Punkt, Richtung nach innen, Neigung)]"""
        H = [lambda p, e=e: TR + 0.02 + float((p - e[0]) @ e[1]) * e[2] for e in ebenen]
        for i, (o, a, k) in enumerate(ebenen):
            l = list(poly)
            for j in range(len(ebenen)):
                if j != i and len(l) > 2:
                    l = schneide(l, lambda p, j=j: H[i](p) - H[j](p))
            if len(l) < 3:
                continue
            d = np.array([a[1], -a[0]])
            pts = [v(p[0], H[i](p), p[1]) for p in l]
            uv = [(float((p - o) @ d), float((p - o) @ a) * np.hypot(1, k)) for p in l]
            N = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            if N[1] < 0:
                pts, uv = pts[::-1], uv[::-1]
            self.n.vieleck(DACH, pts, st(0.4, 1.0), uv)
        return H

    def dach(self):
        n = self.n
        T = K + U2 * GB
        W, S, SOE, O = [(p, innen(p, q), k) for p, q, k in ((F, SW, 0.5), (SW, SO, 1.0), (SO, Y1, 0.85), (Y1, E5, 0.5))]
        K5 = K + IN * 5.3
        ganz = [K, F, SW, SO, Y1, E5, K5]
        teil = lambda vz: schneide(ganz, lambda p: vz * (float((p - K) @ U2) - GB))  # noqa: E731
        hA = self.flaechen(teil(1), [W, S, SOE, O])
        hB = self.flaechen(teil(-1), [W, S, (K, IN, 0.62)])
        hoch = lambda H, p: min(h(p) for h in H)  # noqa: E731
        # Wangen des Saalbaus über den niedrigeren Dächern
        R, _ = zwischen(K5, K)
        n.vieleck(ZIEGEL, [v(p[0], y, p[1]) for p, y in ((K5, TR - 0.5), (K, TR - 0.5), (K, hoch(hA, K)), (K5, hoch(hA, K5)))], st(0.5, 1.0))
        t = 0.5 * (F - T) @ -W[1] * -1 / 0.62
        T5 = T + IN * abs(t)
        n.vieleck(ZIEGEL, [v(p[0], y, p[1]) for p, y in ((T, TR - 0.5), (T5, TR - 0.5), (T5, hoch(hA, T5)), (T, hoch(hA, T)))], st(0.5, 1.0))
        hC = self.flaechen([E1, K, K5, E5, E4, E3, E2], [(E1, innen(E1, K), 0.62), (E5, innen(E5, E4), 0.62), (E4, innen(E4, E3), 0.62)])
        for i in range(4):                                             # Kehle zwischen Saaldach und Flügeldach
            a, b = K5 + (E5 - K5) * i / 4, K5 + (E5 - K5) * (i + 1) / 4
            y = [f(hoch(h, p) for h in (hA, hC)) for p, f in ((a, min), (b, min), (b, max), (a, max))]
            n.vieleck(DACH, [v(p[0], h + d, p[1]) for p, h, d in zip((a, b, b, a), y, (-0.2, -0.2, 0.03, 0.03))], st(0.5, 1.0), doppelt=True)
        # Traufgesims mit Rinne: vom Giebel nach Westen ums ganze Haus bis zum Anschluss am Giebel
        l = [T, F, SW, SO, Y1, E5, E4, E3, E2, E1, K]
        umlauf(n, STEIN, l, [(0.0, TR - 0.34), (0.1, TR - 0.3), (0.16, TR - 0.18), (0.42, TR - 0.08), (0.46, TR)], st(0.45, 0.0), offen=True)
        umlauf(n, "Rinne", l, [(0.46, TR - 0.02), (0.56, TR + 0.02), (0.56, TR + 0.13), (-0.3, TR + 0.15)], st(0.5, 0.0), offen=True)
        if self.s == 2:
            return
        R, _ = zwischen(E1, K)
        for x in (8.7, 13.68):                                         # Spitzgauben über der Traufe
            self.spitzgaube(R, x, TR + 0.12, 0.8, 0.62)
        R2, _ = zwischen(SW, SO)
        self.spitzgaube(R2, 9.8, TR + 0.9, 0.9, 1.0, 0.9)
        R3, _ = zwischen(F, SW)
        for x in (7.0, 15.5):
            self.spitzgaube(R3, x, TR + 0.5, 0.9, 0.9, 1.0)
        for p, y0, y1 in ((A(-949.6, -3027.9), 11.0, 18.2), (A(-951.9, -3020.5), 13.0, 17.1)):    # Schornsteine nach DOM1
            n.quader("Klinker", v(p[0], (y0 + y1) / 2, p[1]), (0.9, y1 - y0, 0.9), R3.u, UP, st(0.6, 1.0), ohne=("-y",))
        self.q("Schildschwarz", R, 12.85, 12.92, 0.5, 6.9, 0.6, 0.06, st(0.3, 0.0), ohne=())
        for y in (12.66, 13.18):
            self.q("Schildcreme", R, 12.85, y, 0.49, 6.7, 0.025, 0.02, ohne=("-z",))
        for x in (9.6, 12.85, 16.1):
            self.q("Rinne", R, x, 12.6, 0.56, 0.06, 1.2, 0.06, st(0.5, 0.0), ohne=())

    def spitzgaube(self, R, x, y, b, h, t=0.0):
        n = self.n
        a, c, s = R.p(x - b, y, t - 0.1), R.p(x + b, y, t - 0.1), R.p(x, y + h, t - 0.1)
        i = R.p(x, y + h, t + 1.7)
        n.vieleck(DACH, [a, s, i], st(0.4, 1.0))
        n.vieleck(DACH, [c, i, s], st(0.4, 1.0))
        n.vieleck("Holztuer", [a, c, s], st(0.4, 0.0), None, R.a)
        dreh(n, "Turmblech", s[[0, 2]], [(0.12, s[1] - 0.05), (0.04, s[1] + 0.5), (0.13, s[1] + 0.68), (0.13, s[1] + 0.8), (0.02, s[1] + 0.92), (0.0, s[1] + 1.5)], 6)

    def turm(self):
        n, u = self.n, U1
        e = np.array([-u[1], u[0]])
        e = e if e[1] > 0 else -e
        m = MITTE
        s = self.s
        # Breiten am Foto von Osten (Ballhaus Watzke von Osten) mit eingemessener Kamera abgelesen
        kuppel = [(2.38, 12.12), (2.36, 12.6), (2.34, 13.4), (2.30, 14.3), (2.20, 15.0), (1.98, 15.8), (1.69, 16.45), (1.34, 17.0)]
        kuppel = kuppel if s < 2 else kuppel[::3] + [kuppel[-1]]
        umlauf(n, DACH, quad(m, u, 2.38), [(b - 2.38, y) for b, y in kuppel], st(0.4, 1.0))
        umlauf(n, "Turmblech", quad(m, u, 1.43, 0.3), [(-0.35, 16.98), (-0.05, 17.0), (0.27, 17.1), (0.3, 17.28), (-0.35, 17.42)], st(0.5, 0.0))
        umlauf(n, DACH, quad(m, u, 1.06, 0.3), [(0, 17.4), (0, 18.6)], st(0.4, 1.0))
        umlauf(n, "Turmblech", quad(m, u, 1.06, 0.3), [(0.0, 18.55), (0.12, 18.68), (0.4, 18.9), (0.42, 19.05), (-0.05, 19.15)], st(0.5, 0.0))
        helm = [(0.98, 0.32, 19.1), (0.90, 0.34, 19.9), (0.80, 0.375, 20.74), (0.60, 0.48, 21.7), (0.38, 0.61, 22.9), (0.24, 0.79, 23.73)]
        helm = helm if s < 2 else helm[::2] + [helm[-1]]
        E = [[v(q[0], y, q[1]) for q in quad(m, u, b, c)] for b, c, y in helm]
        for r0, r1 in zip(E[:-1], E[1:]):                              # Helm: die Eckflächen bleiben nach oben hin fast gleich breit
            for k in range(8):
                l = [r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]]
                w = np.linalg.norm(l[1] - l[0])
                a = [(-w / 2, l[0][1]), (w / 2, l[0][1]), (np.linalg.norm(l[2] - l[3]) / 2, l[2][1]), (-np.linalg.norm(l[2] - l[3]) / 2, l[2][1])]
                if np.cross(l[1] - l[0], l[2] - l[0]) @ (l[0] - v(m[0], l[0][1], m[1])) < 0:
                    l, a = l[::-1], a[::-1]
                n.vieleck(DACH, l, st(0.4, 1.0), a)
        if s < 2:                                                      # Grate über den Kanten von Haube, Laterne und Helm
            for pr in ([(b, 0.0, y) for b, y in kuppel], [(1.06, 0.3, 17.4), (1.06, 0.3, 18.55)], helm):
                E = [quad(m, u, b, c) for b, c, _ in pr]
                for k in range(len(E[0])):
                    l = [v(e2[k][0], q[2], e2[k][1]) for e2, q in zip(E, pr)]
                    a = l[0] - v(m[0], l[0][1], m[1])
                    n.zug("Schiefergrat", l, kasten_profil(0.13 if len(E[0]) == 4 else 0.06, 0.05), a, farbe=st(0.45, 0.0), enden=False)
        dreh(n, "Turmblech", m, [(0.27, 23.7), (0.17, 24.33), (0.21, 24.37), (0.21, 24.43), (0.13, 24.48), (0.06, 25.62), (0.17, 25.72), (0.17, 25.9), (0.05, 26.02), (0.04, 27.4), (0.09, 27.5), (0.0, 28.2)], 12 if s < 2 else 4)
        if s < 2:
            for a in (u, e, -u, -e):                                   # Laternenbögen und Gauben
                r = np.array([a[1], -a[0]])
                q = lambda x, y, d, a=a, r=r: v((m + r * x + a * d)[0], y, (m + r * x + a * d)[1])  # noqa: E731
                w = np.linspace(0, np.pi, 7)
                f = [q(0.29 * np.cos(k), 18.05 + 0.29 * np.sin(k), 1.09) for k in w] + [q(-0.29, 17.6, 1.09), q(0.29, 17.6, 1.09)]
                N = np.cross(f[1] - f[0], f[3] - f[0])
                n.vieleck("Turmblech", f if N @ v(a[0], 0, a[1]) > 0 else f[::-1], st(0.3, 0.0))
                self.scheibe(m + a * 1.3, a, 0.31)
                self.scheibe(m + (a + r) / np.sqrt(2) * 1.42, (a + r) / np.sqrt(2), 0.17)
                if a @ u > 0.5:
                    continue
                self.turmgaube(q, a)
                if s == 0:                                              # kleine Gauben auf halber Höhe des Helms
                    k = q(0, 21.45, 0.62)
                    n.quader(DACH, k, (0.36, 0.3, 0.32), v(r[0], 0, r[1]), UP, st(0.6, 1.0))
                    umlauf(n, DACH, quad(k[[0, 2]], u, 0.27), [(0, 21.56), (-0.13, 21.82), (-0.23, 22.4)], st(0.35, 1.0))
                    dreh(n, "Turmblech", k[[0, 2]], [(0.06, 22.3), (0.03, 22.46), (0.08, 22.52), (0.08, 22.62), (0.02, 22.7), (0.0, 23.0)], 6)
        for p in (E1, E2, E1 + u * 5.0):
            self.pfeiler(p, u, 0.46, 10.65, 12.25, 13.4, 16.45)

    def scheibe(self, m, a, r):
        """Halbrunde Blechscheibe mit Kugel auf dem Gesims der Laterne"""
        n, y = self.n, 19.08
        t = np.array([a[1], -a[0]])
        w = np.linspace(0, np.pi, 9 if self.s == 0 else 6)
        P = [[v((m + t * r * np.cos(k) + a * d)[0], y + 0.1 + r * np.sin(k), (m + t * r * np.cos(k) + a * d)[1]) for k in w] + [v((m + t * r * x + a * d)[0], y, (m + t * r * x + a * d)[1]) for x in (-1, 1)] for d in (0.04, -0.04)]
        for l, z in ((P[0], 1), (P[1], -1)):
            N = np.cross(l[1] - l[0], l[3] - l[0])
            n.vieleck("Turmblech", l if N @ v(a[0], 0, a[1]) * z > 0 else l[::-1], st(0.35, 0.0))
        for k in range(len(w) - 1):
            n.vieleck("Turmblech", [P[0][k], P[1][k], P[1][k + 1], P[0][k + 1]], st(0.4, 0.0), doppelt=True)
        dreh(n, "Turmblech", m, [(0.03, y + 0.08 + r), (0.09, y + 0.16 + r), (0.09, y + 0.22 + r), (0.0, y + 0.3 + r)], 6)

    def turmgaube(self, q, a):
        """Gaube auf der Haube: nach vorn geneigtes Holzfeld mit halbrundem Fenster, geschweiftes Zeltdach mit Kugel"""
        n, y0, y1, d = self.n, 13.67, 14.43, 2.60
        N = v(a[0], 0, a[1])
        vor = lambda y: d - 0.14 + 0.26 * (y - y0) / (y1 - y0)  # noqa: E731

        def flaeche(mat, pts, f):
            k = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            n.vieleck(mat, pts if k @ (N + UP * 0.2) > 0 else pts[::-1], f)
        flaeche("Holztuer", [q(-0.42, y0, vor(y0)), q(0.42, y0, vor(y0)), q(0.54, y1, vor(y1)), q(-0.54, y1, vor(y1))], st(0.4, 0.0))
        w = np.linspace(0, np.pi, 8)
        flaeche("GlasHaus", [q(0.27 * np.cos(k), y0 + 0.16 + 0.34 * np.sin(k), vor(y0 + 0.16 + 0.34 * np.sin(k)) + 0.02) for k in w], (1, 0, 0.5, 1))
        for x in (-1, 1):
            n.vieleck("Holztuer", [q(x * 0.42, y0, vor(y0)), q(x * 0.54, y1, vor(y1)), q(x * 0.54, y1, d - 0.55), q(x * 0.42, y0, d - 0.4)], st(0.6, 0.0), doppelt=True)
        s = q(0, y1 + 1.4, d - 0.2)
        E = [[q(-b, y, t), q(b, y, t), q(b, y, d - 0.75), q(-b, y, d - 0.75)] for b, y, t in ((0.68, y1 - 0.04, d + 0.26), (0.40, y1 + 0.32, d + 0.03))]
        for k in (3, 0, 1):
            i = (k + 1) % 4
            n.vieleck(DACH, [E[0][k], E[0][i], E[1][i], E[1][k]], st(0.4, 1.0), doppelt=True)
            n.vieleck(DACH, [E[1][k], E[1][i], s], st(0.4, 1.0), doppelt=True)
        dreh(n, "Turmblech", s[[0, 2]], [(0.16, s[1] - 0.5), (0.05, s[1]), (0.11, s[1] + 0.07), (0.11, s[1] + 0.18), (0.02, s[1] + 0.26), (0.0, s[1] + 0.65)], 8)

    def alles(self):
        self.strasse()
        self.seiten()
        self.dach()
        self.turm()
        return self.n


def kollision():
    n, f = Netz(), (1, 1, 1, 1)
    for p, q in zip(RING, RING[1:] + RING[:1]):
        h = 16.0 if p is K else TR
        a, b = v(p[0], 0, p[1]), v(q[0], 0, q[1])
        n.vieleck("Kollision", [a + UP * UNTEN, b + UP * UNTEN, b + UP * h, a + UP * h], f)
    R, _ = zwischen(F, SW)
    n.quader("Kollision", R.p(7.5, 1.0, -2.5), (15.0, 6.4, 5.05), R.u, UP, f, ohne=("-y",))
    g = [F, SW, SO, Y1, E5, K]                                         # Dach als flacher Kegel über dem Saal
    s = v(-0.4, 18.9, -1.0)
    for p, q in zip(g, g[1:] + g[:1]):
        n.vieleck("Kollision", [v(p[0], TR, p[1]), v(q[0], TR, q[1]), s], f)
    n.quader("Kollision", v(MITTE[0], 14.6, MITTE[1]), (4.8, 5.2, 4.8), v(U1[0], 0, U1[1]), UP, f, ohne=("-y",))
    return n


if __name__ == "__main__":
    k = {"wa_" + n: Haus(i).alles() for i, n in enumerate(("nah", "mittel", "fern"))}
    k["wa_kollision"] = kollision()
    schreibe(ZIEL, k)
