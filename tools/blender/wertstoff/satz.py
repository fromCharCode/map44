"""Netzbau für den Bausatz der Wertstoffhöfe: ein Werkstoff für alles, Farbe und Art stecken in der Eckpunktfarbe.

Achsen wie im Spiel: x rechts, y oben, z hinten, Front nach -z, Meter. Nullpunkt: Mitte am Boden.
COLOR.rgb = Wurzel der linearen Farbe mal Verdeckung (8 Bit reichen dann auch im Dunkeln), COLOR.a = Art / 15.
UV in Metern, bei Tafeln die Lage im Schilderblatt.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stadtteile"))
from lib import Netz, eins, schreibe, v  # noqa: E402,F401
from schilder import B as BLATT_B, FELD, H as BLATT_H  # noqa: E402,F401

# Lack und Kunststoff nehmen die Farbe der Instanz an, alles andere behält seine eigene
LACK, FEST, MATT, ROH, BILD, NUMMER, TAFEL, KUNST, BETON, GLAS = range(10)
WEISS = (1.0, 1.0, 1.0)
SCHWARZ = (0.016, 0.016, 0.017)
STAHL = (0.30, 0.30, 0.31)
GUMMI = (0.014, 0.014, 0.015)
MAT = "Satz"


def farbe(c, art=FEST, ao=1.0):
    c = np.asarray(c, float)[:3] * ao
    return tuple(np.sqrt(np.clip(c, 0, 1))) + (art / 15.0,)


class Teil(Netz):
    """Netz mit Kurzschreibweisen. Farben immer als Ergebnis von farbe()"""

    def fenster(self, m, d, b, h, art=0, rahmen=(.60, .60, .58), fein=True):
        """Fenster vor einer Wand: m Mitte auf der Wand, d nach rechts von außen gesehen. Der Raum dahinter ist auf die Scheibe gemalt (Rückwand,
        Schrank, Tisch mit Bildschirm), davor Jalousie, Flügelrahmen und Fensterbank. art wählt, wie weit die Jalousie herunter ist"""
        m, d, o = np.asarray(m, float), eins(d), v(0, 1, 0)
        au = np.cross(d, o)
        P = lambda s, t, w: m + d * s * b / 2 + o * t * h / 2 + au * w          # noqa: E731
        feld = lambda s0, s1, t0, t1, w, c, ao=None: self.eck([P(s0, t0, w), P(s1, t0, w), P(s1, t1, w), P(s0, t1, w)], farbe(c, GLAS), ao)          # noqa: E731
        rf = farbe(rahmen, FEST)
        if not fein:
            self.eck([P(-1.08, -1.08, .010), P(1.08, -1.08, .010), P(1.08, 1.08, .010), P(-1.08, 1.08, .010)], rf)
            feld(-.94, .94, -.92, .92, .016, (.055, .056, .054), [.5, .5, 1.3, 1.3])
            return
        seite = -1 if art % 2 else 1
        q = lambda a, e: (a, e) if seite > 0 else (-e, -a)          # noqa: E731
        feld(-1, 1, -1, -.30, .010, (.030, .029, .027), [.5, .5, 1, 1])
        feld(-1, 1, -.30, 1, .010, (.072, .068, .060), [.6, .6, 1.2, 1.2])
        feld(*q(-.92, .18), -.55, .70, .012, (.150, .138, .115), [.55, .55, 1, 1])                     # helle Rückwand
        feld(*q(.34, .82), -1, .42, .013, (.060, .046, .033), [.6, .6, 1, 1])                          # Schrank
        feld(*q(-.5, .25), .80, .87, .013, (.60, .59, .54))                                            # Deckenleuchte
        feld(*q(-1, .55), -.74, -.62, .014, (.170, .125, .080))                                        # Tischkante
        feld(*q(-.62, -.24), -.56, -.12, .015, (.014, .015, .017))                                     # Bildschirm
        feld(*q(-.46, -.40), -.62, -.56, .015, (.030, .030, .032))
        tief = (.42, .22, 1.0, .60)[art % 4] * h
        for k in range(int(tief / .05)):                                         # Lamellen
            t = 1 - 2 * (k * .05 + .012) / h
            feld(-.97, .97, t - 2 * .036 / h, t, .018, (.40, .40, .375), [.62, .62, 1, 1])
        mitte = [0.0] if b > 1.1 else []
        for s in [-1, 1] + mitte:
            self.kiste(P(s, 0, .030), (.065 if s else .085, h + .065, .055), rf, d, o)
        for t in (-1, 1):
            self.kiste(P(0, t, .030), (b + .065, .065, .055), rf, d, o)
        self.kiste(P(0, -1, .055) - o * .045, (b + .14, .025, .12), farbe((.42, .43, .43), FEST), d, o)          # Fensterbank

    def eck(self, pts, f, ao=None, uv=None, n=None, doppelt=False):
        """Ebenes Vieleck gegen den Uhrzeigersinn von außen. ao: Verdeckung je Ecke"""
        if ao is not None:
            f = np.array([[*(np.asarray(f[:3]) * np.sqrt(a)), f[3]] for a in ao])
        self.vieleck(MAT, pts, f, uv, n, doppelt)

    def kiste(self, m, g, f, ux=(1, 0, 0), uy=(0, 1, 0), ohne=()):
        """Quader um m mit Kantenlängen g. ohne: weggelassene Seiten aus "x-", "x+", "y-", "y+", "z-", "z+" """
        m, ux, uy = np.asarray(m, float), eins(ux), eins(uy)
        uz = np.cross(ux, uy)
        a, b, c = ux * g[0] / 2, uy * g[1] / 2, uz * g[2] / 2
        for nm, n, s, t in (("x+", a, -c, b), ("x-", -a, c, b), ("y+", b, a, -c), ("y-", -b, a, c), ("z+", c, a, b), ("z-", -c, -a, b)):
            if nm in ohne:
                continue
            self.eck([m + n - s - t, m + n + s - t, m + n + s + t, m + n - s + t], f)

    def walze(self, a, b, r, f, n=10, enden=True, r2=None):
        """Kegelstumpf von a nach b mit weichen Normalen"""
        a, b = np.asarray(a, float), np.asarray(b, float)
        t = eins(b - a)
        q = eins(np.cross(t, (0, 1, 0) if abs(t[1]) < 0.9 else (1, 0, 0)))
        o = np.cross(q, t)
        r2 = r if r2 is None else r2
        w = np.linspace(0, 2 * np.pi, n + 1)
        R = [np.cos(x) * q + np.sin(x) * o for x in w]
        for i in range(n):
            p = [a + R[i] * r, a + R[i + 1] * r, b + R[i + 1] * r2, b + R[i] * r2]
            nn = np.array([R[i], R[i + 1], R[i + 1], R[i]])
            if np.cross(p[1] - p[0], p[3] - p[0]) @ R[i] < 0:
                p, nn = p[::-1], nn[::-1]
            self.vieleck(MAT, p, f, [(0, 0), (.1, 0), (.1, 1), (0, 1)], nn)
        if enden:
            for m, s, rr in ((a, -1, r), (b, 1, r2)):
                if rr < 1e-3:
                    continue
                p = [m + x * rr for x in R[:-1]]
                if np.cross(p[1] - p[0], p[2] - p[1]) @ t * s < 0:
                    p = p[::-1]
                self.eck(p, f)

    def scheibe(self, m, n, r, f, ecken=6):
        m, n = np.asarray(m, float), eins(n)
        a = eins(np.cross((0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0), n))
        b = np.cross(n, a)
        self.eck([m + r * (np.cos(w) * a + np.sin(w) * b) for w in np.linspace(0, 2 * np.pi, ecken + 1)[:-1]], f)

    def bild(self, m, b, h, name, rechts=(1, 0, 0), hoch=(0, 1, 0), art=BILD, ao=1.0, rand=0.0, zelle=0):
        """Aufkleber um m: Breite b, Höhe h, Feld des Schilderblatts. rechts: Leserichtung von vorn gesehen"""
        x, y, w, hh = FELD[name]
        x, y = x + zelle % 8 * w, y + zelle // 8 * hh
        m, r, o = np.asarray(m, float), eins(rechts) * b / 2, eins(hoch) * h / 2
        x0, x1, y0, y1 = (x + 2 + rand) / BLATT_B, (x + w - 2 - rand) / BLATT_B, (y + 2) / BLATT_H, (y + hh - 2) / BLATT_H
        self.eck([m - r - o, m + r - o, m + r + o, m - r + o], farbe(WEISS, art, ao), None, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])

    def rad(self, m, r, b, aussen, felge=(0.42, 0.42, 0.42), n=18, stollen=False):
        """Rad mit Achse in x. aussen: +1 oder -1, Seite der Felge"""
        m = np.asarray(m, float)
        x = b / 2
        prof = [(-x, r * .62), (-x, r * .90), (-x * .72, r), (x * .72, r), (x, r * .90), (x, r * .62)]
        w = np.linspace(0, 2 * np.pi, n + 1)
        g = farbe(GUMMI, FEST)
        for i in range(n):
            for (xa, ra), (xb, rb) in zip(prof[:-1], prof[1:]):
                p = [m + v(xx, rr * np.cos(a), rr * np.sin(a)) for xx, rr, a in ((xa, ra, w[i]), (xb, rb, w[i]), (xb, rb, w[i + 1]), (xa, ra, w[i + 1]))]
                c, s = np.cos((w[i] + w[i + 1]) / 2), np.sin((w[i] + w[i + 1]) / 2)
                nn = eins(v(-(rb - ra), (xb - xa) * c, (xb - xa) * s))
                if np.cross(p[1] - p[0], p[3] - p[0]) @ nn < 0:
                    p = p[::-1]
                self.eck(p, g, None, [(0, 0), (.1, 0), (.1, .1), (0, .1)], nn)
            if stollen and i % 2 == 0:
                c, s = np.cos(w[i]), np.sin(w[i])
                self.kiste(m + v(0, (r - .004) * c, (r - .004) * s), (b * .96, .06, r * .15), g, (1, 0, 0), (0, c, s), ("y-",))
        for s in (-1, 1):
            tief = x * (.45 if s == aussen else .8)
            for i in range(n):                                  # Flanke zwischen Reifenwulst und Felge
                p = [m + v(s * xx, r * .63 * np.cos(a), r * .63 * np.sin(a)) for xx, a in ((x, w[i]), (tief, w[i]), (tief, w[i + 1]), (x, w[i + 1]))]
                nn = -v(0, np.cos((w[i] + w[i + 1]) / 2), np.sin((w[i] + w[i + 1]) / 2))
                self.eck(p if np.cross(p[1] - p[0], p[3] - p[0]) @ nn > 0 else p[::-1], farbe((.10, .10, .10), FEST))
            k = [m + v(s * tief, r * .63 * np.cos(a), r * .63 * np.sin(a)) for a in w[:-1]]
            k = k if s < 0 else k[::-1]
            if np.cross(k[1] - k[0], k[2] - k[1])[0] * s < 0:
                k = k[::-1]
            self.eck(k, farbe(felge if s == aussen else (.05, .05, .05), FEST, .8))
        self.walze(m + v(aussen * x * .4, 0, 0), m + v(aussen * x * .95, 0, 0), r * .22, farbe(np.array(felge) * .7, FEST), 8)


def feld(t, b, l, nx, nz, hoehe, f, art=MATT):
    """Oberfläche aus einem Höhenraster: hoehe(x, z), f(x, z, y) liefert die Farbe. Weiche Normalen"""
    xs, zs = np.linspace(-b / 2, b / 2, nx + 1), np.linspace(-l / 2, l / 2, nz + 1)
    Y = np.array([[hoehe(x, z) for x in xs] for z in zs])
    gz, gx = np.gradient(Y, zs, xs)
    for i in range(nz):
        for j in range(nx):
            e = [(i + 1, j), (i + 1, j + 1), (i, j + 1), (i, j)]
            p = [v(xs[b_], Y[a, b_], zs[a]) for a, b_ in e]
            n = np.array([eins(v(-gx[a, b_], 1, -gz[a, b_])) for a, b_ in e])
            c = np.array([farbe(f(xs[b_], zs[a], Y[a, b_]), art) for a, b_ in e])
            for k in ((0, 1, 2), (0, 2, 3)):
                k = list(k)
                t.vieleck(MAT, [p[q] for q in k], c[k], [(p[q][0], p[q][2]) for q in k], n[k])


def drehung(z):
    """Zufällige Drehmatrix"""
    q = z.normal(size=4)
    q /= np.linalg.norm(q)
    a, b, c, d = q
    return np.array([[1 - 2 * (c * c + d * d), 2 * (b * c - a * d), 2 * (b * d + a * c)], [2 * (b * c + a * d), 1 - 2 * (b * b + d * d), 2 * (c * d - a * b)],
                     [2 * (b * d - a * c), 2 * (c * d + a * b), 1 - 2 * (b * b + c * c)]])
