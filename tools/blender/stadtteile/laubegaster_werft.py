"""Laubegaster Werft, Österreicher Straße 95 (Fabrikgebäude und Kesselhaus 1897 bis 1898): dreischiffige Schiffbauhalle, Kesselhaus mit Schornstein.

    python laubegaster_werft.py

Grundrisse: LoD2 (© GeoSN, dl-de/by-2-0). Dachquerschnitt, Giebellagen, Anbauten, Schornsteinhöhe: Oberflächenmodell DOM1 2024
(© GeoSN, dl-de/by-2-0). Straßenseite, Südostgiebel, Kesselhaus: aus zwei freien Fotos (2012) mit nachgerechneter Kamera, auf rund 0,3 m
genau. Elbseite: nur Gliederung aus einem Foto vom Fluss (2010), Fensterlage von der Straßenseite übernommen. Nicht belegt: Nordwestgiebel hinter
dem Vorbau, Vorbau, Anbau an der Elbseite, Fenster der Straßenseite zwischen dem zweiten Zwerchgiebel und den drei letzten Achsen.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import UP, bogen, dreh, eck, fenster, gelaender, leibung, st, umlauf, wand, zwischen  # noqa: E402
from lib import Netz, kasten_profil, schreibe, v  # noqa: E402

NULL = np.array([7850.0, 3666.0])
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/stadtteile/laubegaster_werft.glb")
O = np.array([7813.8, 3638.0]) - NULL                                  # Westecke der Halle
U = np.array([48.6, 71.5]) / np.hypot(48.6, 71.5)                      # längs nach Südosten
Q = np.array([U[1], -U[0]])                                            # quer nach Nordosten, zur Elbe
P = lambda s, w: O + U * s + Q * w  # noqa: E731
P3 = lambda s, y, w: v((O + U * s + Q * w)[0], y, (O + U * s + Q * w)[1])  # noqa: E731
L, B, UNTEN, EBEN = 86.42, 26.1, 1.6, 3.45                             # Länge, Breite, Unterkante, Gelände
PUTZ, ZIEGEL, STEIN = "Putzweiss", "Ziegelbraun", "Klinkerrot"
TR, KEHLE, KANTE, FIRST = 10.12, 10.65, 14.95, 15.35                   # Traufe, Fuß und Oberkante der Dachschräge, First
W0, W1 = 4.9, 8.65                                                     # Schräge des Mittelschiffs, quer
GIEBEL = (33.05, 53.1)
ACHSEN = [5.7, 11.26, 16.8, 22.37, 27.91, 33.05, 38.0, 43.0, 48.0, 53.1, 57.95, 62.95, 67.95, 72.9, 77.9, 82.9]
GLAS = [(4.45, 10.0), (15.6, 21.2), (26.8, 32.3), (39.2, 44.8), (52.6, 58.1), (63.5, 69.0), (74.5, 80.0)]

# Slipanlage: Lage der zehn Bahnen aus dem Luftbild, Gelände (quer zur Halle, Höhe) aus dem Geländemodell, auf ganzer Breite gleich
BAHNEN = [40.6, 48.9, 56.8, 63.5, 69.3, 75.1, 80.9, 87.9, 95.3, 102.9]
HANG = [(98.0, 1.40), (108.0, 0.50), (116.0, -0.10), (124.0, -0.82), (132.0, -1.46), (140.0, -2.43), (148.0, -3.55), (156.0, -4.70), (164.0, -5.88), (174.0, -7.20)]
WAGEN = (137.2, 149.4)
SPUR = 1.44            # ANNAHME: Spurweite der Slipwagen, nicht belegt. Im Luftbild sind nur die Bahnen zu sehen, nicht die einzelnen Schienen


def hang(w):
    return float(np.interp(w, *zip(*HANG)))


class Werft:
    def __init__(self, stufe):
        self.n, self.s, self.z = Netz(), stufe, 0

    # ---- Kleinteile ----
    def q(self, mat, R, x, y, t, b, h, d, f=st(0.4, 0.0), ohne=("-z",)):
        self.n.quader(mat, R.p(x, y, t + d / 2), (b, h, d), R.u, UP, f, ohne=ohne)

    def fen(self, R, o, senk, waag, rahmen, tiefe=0.2, br=0.06, spr=0.045):
        self.z += 1
        if self.s < 2:
            leibung(self.n, PUTZ, R, o, tiefe, st(0.4, 0.0, 0.75))
        fenster(self.n, R, o, tiefe if self.s < 2 else -0.03, rahmen, "GlasHaus", senk, waag, br=br, spr=spr, stufe=self.s, licht=((self.z // 8) * 37 % 101) / 101.0, raum=4, rb=7.0)

    def ziegelbogen(self, R, o, b, vor=0.05, bank=True):
        """Klinkerbogen über einer Öffnung mit überstehenden Kämpfern, Klinkerbank darunter"""
        if self.s == 2:
            return
        l = o["oben"]
        x0, x1 = l[0][0], l[-1][0]
        m, h = (x0 + x1) / 2, max(y for _, y in l) - l[0][1]
        r = ((x1 - x0) ** 2 / 4 + h * h) / (2 * h)
        a = np.arcsin(min((x1 - x0) / 2 / r, 1.0)) * 1.12
        c = l[0][1] + h - r
        w = np.linspace(-a, a, 9 if self.s == 0 else 5)
        for i, k in zip(w[:-1], w[1:]):
            p = [(m + np.sin(g) * d, c + np.cos(g) * d) for g, d in ((i, r), (k, r), (k, r + b), (i, r + b))]
            self.n.vieleck(STEIN, [R.p(x, y, -vor) for x, y in p], st(0.4, 0.0), None, R.a)
            self.n.vieleck(STEIN, [R.p(*p[3], -vor), R.p(*p[2], -vor), R.p(*p[2], 0), R.p(*p[3], 0)], st(0.5, 0.0))
        if bank:
            self.q(STEIN, R, m, o["yb"] - 0.1, -0.1, x1 - x0 + 0.5, 0.18, 0.1, st(0.5, 0.0))

    def kappe(self, m, u, bu, bw, y, h=0.45):
        """Ziegelkappe auf einem Pfeiler oder Giebelaufsatz: Mitte m, halbe Breiten längs u und quer"""
        e = np.array([-u[1], u[0]])
        r = [m + u * a * bu + e * k * bw for a, k in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        umlauf(self.n, STEIN, r, [(0.0, y - 0.18), (0.1, y - 0.12), (0.12, y)], st(0.4, 0.0))
        umlauf(self.n, ZIEGEL, r, [(0.2, y - 0.02), (0.18, y + 0.06), (-min(bu, bw) + 0.02, y + h)], st(0.4, 1.0), deckel=ZIEGEL)

    def pfeiler(self, s, w, b, y0, y1):
        m = P(s, w)
        r = [m + U * a * b + Q * k * b for a, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        umlauf(self.n, PUTZ, r, [(0.0, y0), (0.0, y1)], st(0.35, 0.0))
        self.kappe(m, U, b, b, y1)

    def flaeche(self, mat, s0, s1, a, b, f=st(0.4, 1.0)):
        """Dachstreifen längs der Halle zwischen den Querpunkten a und b (quer, Höhe), a liegt weiter südwestlich"""
        k = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        self.n.vieleck(mat, [P3(s0, a[1], a[0]), P3(s1, a[1], a[0]), P3(s1, b[1], b[0]), P3(s0, b[1], b[0])], f, [(s0, 0), (s1, 0), (s1, k), (s0, k)])

    # ---- Halle ----
    def laengswand(self, vorn):
        """Straßenseite (vorn) und Elbseite: Segmentbogenfenster unten, gekuppelte Fenster oben, zwei Zwerchgiebel"""
        n, s = self.n, self.s
        R, _ = zwischen(P(0, 0), P(L, 0)) if vorn else zwischen(P(L, B), P(0, B))
        X = (lambda x: x) if vorn else (lambda x: L - x)
        unten, oben = [], []
        for x in ACHSEN:
            b = 2.68 if x < 55 else 1.95
            if vorn:
                unten.append(bogen(X(x), b, 5.72, 3.92, 0.16, 6 if s == 0 else 4))
            oben += [bogen(X(x) + d, 0.98, 9.0, 7.64, 0.11, 4) for d in ((-0.96, 0.96) if x < 55 else (-0.85, 0.85))]
        wand(n, PUTZ, R, [(0, UNTEN), (L, UNTEN)], [(0, TR - 0.02), (L, TR - 0.02)], unten + oben if s < 2 else (), st(0.35, 0.0))
        for o in unten:
            b = o["oben"][-1][0] - o["oben"][0][0]
            self.fen(R, o, [i / 8 for i in range(1, 8)] if b > 2.3 else [i / 6 for i in range(1, 6)], [4.28, 4.64, 5.0, 5.36, 5.72], "Fensterweiss", 0.3, 0.05, 0.022)
            self.ziegelbogen(R, o, 0.36)
        for o in oben:
            self.fen(R, o, (0.5,), (8.55,), "Holzrot")
            self.ziegelbogen(R, o, 0.27)
        if s < 2:
            for x in (19.58, 65.45):                                 # Wandvorlagen mittig zwischen zwei Achsen
                self.q(PUTZ, R, X(x), 8.55, -0.13, 1.0, 2.5, 0.13)
                self.q("Beton", R, X(x), 7.22, -0.2, 1.05, 0.2, 0.2)
        if s < 2 and vorn:
            self.q("Sandstein", R, L / 2, 3.35, -0.05, L, 0.5, 0.05)
        kanten = [0.5] + [g + d for g in GIEBEL for d in (-2.8, 2.8)] + [L - 0.5]
        for a, b in zip(kanten[::2], kanten[1::2]):                    # Traufe mit Stahlträger und Rinne
            p, q = (P(a, 0), P(b, 0)) if vorn else (P(b, B), P(a, B))
            umlauf(n, PUTZ, [p, q], [(0.0, 9.62), (0.1, 9.7), (0.12, 9.82)], st(0.4, 0.0), offen=True)
            umlauf(n, "Holzrot", [p, q], [(0.0, 9.82), (0.14, 9.84), (0.14, 9.97), (0.0, 9.98)], st(0.4, 0.0), offen=True)
            umlauf(n, "Rinne", [p, q], [(0.0, 9.99), (0.34, 10.02), (0.36, 10.16), (-0.1, 10.2)], st(0.4, 0.0), offen=True)
        for g in GIEBEL:
            self.zwerchgiebel(R, X(g), 0.4)
            for x in ((g - 2.95, g + 2.95) if s < 2 else ()):
                n.rohr("Rinne", [R.p(X(x), 10.0, -0.12), R.p(X(x), EBEN if vorn else 7.4, -0.12)], 0.06, 6, enden=False)

    def zwerchgiebel(self, R, m, dick):
        n = self.n
        um = [(-2.8, 10.62), (-1.95, 10.5), (-0.9, 12.3), (0.9, 12.3), (1.95, 10.5), (2.8, 10.62)]
        vor = [(m + a, y) for a, y in um]
        n.vieleck(PUTZ, [R.p(m - 2.8, TR - 0.02), R.p(m + 2.8, TR - 0.02)] + [R.p(x, y) for x, y in vor[::-1]], st(0.35, 0.0), None, R.a)
        n.vieleck(PUTZ, [R.p(m + 2.8, TR - 0.02, dick), R.p(m - 2.8, TR - 0.02, dick)] + [R.p(x, y, dick) for x, y in vor], st(0.45, 0.0), None, -R.a)
        for (xa, ya), (xb, yb) in zip(vor[:-1], vor[1:]):              # Abdeckung
            if abs(yb - ya) > 0.01 or self.s == 2:
                n.vieleck("Rinne", [R.p(xa, ya + 0.04, -0.06), R.p(xb, yb + 0.04, -0.06), R.p(xb, yb + 0.04, dick + 0.06), R.p(xa, ya + 0.04, dick + 0.06)], st(0.5, 0.0), doppelt=True)
                if self.s < 2:
                    n.vieleck("Rinne", [R.p(xa, ya - 0.05, -0.06), R.p(xb, yb - 0.05, -0.06), R.p(xb, yb + 0.04, -0.06), R.p(xa, ya + 0.04, -0.06)], st(0.5, 0.0), doppelt=True)
        for x, z in ((m - 2.8, 1), (m + 2.8, -1)):
            f = [R.p(x, TR - 0.02, dick), R.p(x, TR - 0.02, 0), R.p(x, 10.62, 0), R.p(x, 10.62, dick)]
            n.vieleck(PUTZ, f if z > 0 else f[::-1], st(0.4, 0.0))
        c = R.p(m, 0, dick / 2)[[0, 2]]
        u = np.array([R.u[0], R.u[2]])
        e = np.array([-u[1], u[0]])
        r = [c + u * a * 0.92 + e * k * 0.27 for a, k in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        umlauf(n, PUTZ, r, [(0.0, 12.25), (0.05, 12.3), (0.05, 12.45), (0.16, 12.55), (0.16, 12.66)], st(0.4, 0.0))
        self.kappe(c, u, 1.0, 0.34, 12.72, 0.42)

    def stirn(self, s, vorn):
        """Stirnwand mit Eckpfeilern und überhöhtem Mittelteil. vorn: Südostseite"""
        n = self.n
        R, _ = zwischen(P(s, 0), P(s, B)) if vorn else zwischen(P(s, B), P(s, 0))
        hoehe = lambda a: [(a, 10.95), (W0 + 0.05, 10.95), (W0 + 0.06, 12.5), (W0 + 1.5, 12.62), (W0 + 3.75, 15.2), (W0 + 3.76, 16.0)]  # noqa: E731
        li = hoehe(0.0)
        oben = li + [(B - x, y) for x, y in li[::-1]]
        dick = 0.42
        wand(n, PUTZ, R, [(0, UNTEN), (B, UNTEN)], oben, (), st(0.35, 0.0))
        for (xa, ya), (xb, yb) in zip(oben[:-1], oben[1:]):            # Rückseite über Dach und Abdeckung
            if xb - xa > 0.05:
                n.vieleck(PUTZ, [R.p(xb, 10.0, dick), R.p(xa, 10.0, dick), R.p(xa, ya, dick), R.p(xb, yb, dick)], st(0.45, 0.0), None, -R.a)
                mat = ZIEGEL if ya == yb == 16.0 or ya > 12.4 and yb < 12.7 else "Rinne"
                n.vieleck(mat, [R.p(xa, ya + 0.05, -0.1), R.p(xb, yb + 0.05, -0.1), R.p(xb, yb + 0.05, dick + 0.1), R.p(xa, ya + 0.05, dick + 0.1)], st(0.5, 0.0), doppelt=True)
                if self.s < 2:
                    n.vieleck(mat, [R.p(xa, ya - 0.1, -0.1), R.p(xb, yb - 0.1, -0.1), R.p(xb, yb + 0.05, -0.1), R.p(xa, ya + 0.05, -0.1)], st(0.5, 0.0), doppelt=True)
        for x, z in ((W0 + 0.055, 1), (W0 + 3.755, 1), (B - W0 - 0.055, -1), (B - W0 - 3.755, -1)):
            ya, yb = (10.95, 12.5) if abs(x - B / 2) > 6 else (15.2, 16.0)
            f = [R.p(x, ya, dick), R.p(x, ya, 0), R.p(x, yb, 0), R.p(x, yb, dick)]
            n.vieleck(PUTZ, f if z > 0 else f[::-1], st(0.4, 0.0))
        if self.s < 2:
            self.q(PUTZ, R, B / 2, 15.28, -0.12, B - 2 * W0 - 7.5, 0.2, 0.12, st(0.5, 0.0))

    def halle(self):
        n, s = self.n, self.s
        self.laengswand(True)
        self.laengswand(False)
        self.stirn(L, True)
        self.stirn(0.0, False)
        for a in (0.05, L - 0.05):
            for w in (0.3, B - 0.3):
                self.pfeiler(a + (0.3 if a < 1 else -0.3), w, 0.4, 9.6, 11.35)
        a, b = 0.35, L - 0.35
        for z in (0, 1):
            g = lambda w, z=z: B - w if z else w  # noqa: E731
            d = lambda mat, s0, s1, p, q, f=st(0.4, 1.0), z=z: self.flaeche(mat, s0, s1, *(((B - q[0], q[1]), (B - p[0], p[1])) if z else (p, q)), f)  # noqa: E731
            d("Beton", a, b, (0.0, 10.17), (W0, KEHLE), st(0.6, 0.0))
            R, _ = zwischen(P(a, g(W0)), P(b, g(W0))) if not z else zwischen(P(b, g(W0)), P(a, g(W0)))
            wand(n, PUTZ, R, [(0, KEHLE - 0.05), (b - a, KEHLE - 0.05)], [(0, 11.2), (b - a, 11.2)], (), st(0.5, 0.0))
            fuss, kopf = (W0 - 0.15, 11.05), (W1, KANTE)
            lauf = a
            for x0, x1 in GLAS + [(b, b)]:
                d(ZIEGEL, lauf, x0, fuss, kopf)
                if x1 > x0:
                    d("Lichtplatte", x0, x1, (fuss[0], fuss[1] - 0.02), (kopf[0], kopf[1] - 0.02), st(0.4, 0.0))
                    if s < 2:
                        k = 8 if s == 0 else 4
                        for i in range(k + 1):
                            x = x0 + (x1 - x0) * i / k
                            n.stab("Fensterweiss" if i in (0, k) else "Eisengrau", P3(x, fuss[1] + 0.03, g(fuss[0])), P3(x, kopf[1] + 0.03, g(kopf[0])), kasten_profil(0.12 if i in (0, k) else 0.05, 0.08), UP, enden=False)
                        for h in (1 / 3, 2 / 3):
                            w, y = fuss[0] + (kopf[0] - fuss[0]) * h, fuss[1] + (kopf[1] - fuss[1]) * h
                            n.stab("Eisengrau", P3(x0, y + 0.02, g(w)), P3(x1, y + 0.02, g(w)), kasten_profil(0.05, 0.05), UP, enden=False)
                lauf = x1
            d("Beton", a, b, (W1 - 0.12, KANTE + 0.05), (B / 2, FIRST), st(0.6, 0.0))
            p = [P3(x, KANTE + 0.02, g(W1 - 0.12)) for x in (a, b)]
            n.stab("Rinne", p[0], p[1], kasten_profil(0.12, 0.16), UP, farbe=st(0.5, 0.0))
            p = [P3(x, 11.02, g(W0 - 0.2)) for x in (a, b)]
            n.stab("Rinne", p[0], p[1], kasten_profil(0.16, 0.14), UP, farbe=st(0.5, 0.0))
        self.n.quader(STEIN, P3(38.5, 13.4, 7.4), (0.65, 4.4, 0.65), v(U[0], 0, U[1]), UP, st(0.5, 1.0), ohne=("-y",))
        if s < 2:                                                      # Entlüfter auf dem First, aus dem Oberflächenmodell
            for x in (20.0, 30.5, 43.0, 56.0, 66.0):
                dreh(n, "Rinne", P(x, B / 2), [(0.2, FIRST - 0.1), (0.2, FIRST + 0.5), (0.34, FIRST + 0.55), (0.0, FIRST + 0.8)], 8)

    # ---- Anbauten ----
    def kasten(self, mat, s0, s1, w0, w1, y0, y1, neig=0.0, dach="Beton", rand=0.12, seiten="VREH"):
        """Quader mit Flachdach. Seiten: V Südwest, R Südost, H Nordost, E Nordwest; neig: Anstieg nach Nordosten"""
        n = self.n
        h = lambda w: y1 + (w - w0) * neig  # noqa: E731
        for k, p, q in (("V", (s0, w0), (s1, w0)), ("R", (s1, w0), (s1, w1)), ("H", (s1, w1), (s0, w1)), ("E", (s0, w1), (s0, w0))):
            if k in seiten:
                R, l = zwischen(P(*p), P(*q))
                wand(n, mat, R, [(0, y0), (l, y0)], [(0, h(p[1])), (l, h(q[1]))], (), st(0.4, 0.0))
                n.stab("Rinne", R.p(0, h(p[1]) + 0.02, -rand / 2), R.p(l, h(q[1]) + 0.02, -rand / 2), kasten_profil(rand, 0.18), UP, farbe=st(0.5, 0.0))
        n.vieleck(dach, [P3(s0, h(w0) + 0.05, w0), P3(s1, h(w0) + 0.05, w0), P3(s1, h(w1) + 0.05, w1), P3(s0, h(w1) + 0.05, w1)], st(0.6, 0.0))

    def kesselhaus(self):
        n, s = self.n, self.s
        E = 108.1
        R, l = zwischen(P(L, 0), P(E, 0))
        o = [bogen(x - L, 1.45, 6.2, 4.45, 0.2, 6 if s == 0 else 4) for x in (89.05, 94.8, 98.8)]
        wand(n, PUTZ, R, [(0, UNTEN), (l, UNTEN)], [(0, 9.0), (l, 9.0)], o if s < 2 else (), st(0.35, 0.0))
        for i, f in enumerate(o):
            self.fen(R, f, (0.25, 0.5, 0.75) if i < 2 else (0.5,), (5.0, 5.55, 6.1) if i < 2 else (5.9,), "Fensterweiss" if i < 2 else "Holzrot", 0.28, 0.05, 0.025)
            self.ziegelbogen(R, f, 0.38)
        if s < 2:
            self.ziegelbogen(R, bogen(105.1 - L, 1.9, 5.9, 4.7, 0.3, 6), 0.3, 0.05, False)
            self.q("Sandstein", R, (l - 0.95) / 2, 3.35, -0.05, l - 0.95, 0.5, 0.05)
            self.q("Eisengrau", R, 105.3 - L, 5.0, -0.12, 2.9, 0.14, 0.12)
            umlauf(n, PUTZ, [P(L + 0.1, 0), P(E - 0.9, 0)], [(0.0, 8.6), (0.1, 8.68), (0.12, 8.8)], st(0.4, 0.0), offen=True)
        umlauf(n, "Rinne", [P(L + 0.1, 0), P(E - 0.9, 0)], [(0.0, 8.8), (0.3, 8.86), (0.34, 9.08), (-0.1, 9.14)], st(0.5, 0.0), offen=True)
        self.flaeche("Beton", L, E - 0.4, (0.0, 9.08), (11.9, 10.3), st(0.6, 0.0))
        T, l = zwischen(P(L, 11.9), P(E, 11.9))                         # Absatz zum niedrigeren hinteren Dach
        n.vieleck(PUTZ, [T.p(l, 9.0), T.p(0, 9.0), T.p(0, 10.3), T.p(l, 10.3)], st(0.5, 0.0), None, -T.a)
        self.flaeche("Beton", L, E - 0.4, (11.9, 9.12), (15.3, 9.05), st(0.6, 0.0))
        self.flaeche("Beton", L, 92.6, (15.3, 9.05), (26.0, 9.0), st(0.6, 0.0))
        for p, q in (((E, 15.3), (92.6, 15.3)), ((92.6, 15.3), (92.6, 26.0)), ((92.6, 26.0), (L, 26.0))):
            R, l = zwischen(P(*p), P(*q))
            k = int(l / 2.6)
            o = [bogen(l * (i + 0.5) / k, 1.0, 8.05, 6.7, 0.11, 4) for i in range(k)]
            wand(n, PUTZ, R, [(0, UNTEN), (l, UNTEN)], [(0, 9.02), (l, 9.02)], o if s < 2 else (), st(0.4, 0.0))
            for f in o:
                self.fen(R, f, (0.5,), (7.7,), "Holzrot")
                self.ziegelbogen(R, f, 0.27)
            n.stab("Rinne", R.p(0, 9.05, -0.1), R.p(l, 9.05, -0.1), kasten_profil(0.26, 0.2), UP, farbe=st(0.5, 0.0))
        # Südostwand mit hochgezogener Brandmauer
        R, l = zwischen(P(E, 0), P(E, 15.3))
        oben = [(0, 11.0), (10.3, 11.0), (10.31, 10.8), (11.9, 10.8), (11.91, 9.1), (l, 9.1)]
        wand(n, PUTZ, R, [(0, UNTEN), (l, UNTEN)], oben, (), st(0.35, 0.0))
        for (xa, ya), (xb, yb) in zip(oben[:-1], oben[1:]):
            if xb - xa > 0.05:
                n.vieleck(PUTZ, [R.p(xb, 8.9, 0.4), R.p(xa, 8.9, 0.4), R.p(xa, ya, 0.4), R.p(xb, yb, 0.4)], st(0.45, 0.0), None, -R.a)
                n.quader("Rinne", R.p((xa + xb) / 2, ya + 0.02, 0.2), (xb - xa, 0.1, 0.56), R.u, UP, st(0.5, 0.0))
        for x, a, b in ((10.305, 10.8, 11.0), (11.905, 9.1, 10.8)):
            n.vieleck(PUTZ, [R.p(x, a, 0), R.p(x, a, 0.4), R.p(x, b, 0.4), R.p(x, b, 0)], st(0.4, 0.0))
        if s < 2:
            self.q("Beton", R, 5.6, 9.35, -0.12, 9.9, 0.16, 0.12)
        self.pfeiler(E - 0.42, 0.42, 0.47, UNTEN, 11.05)
        self.schornstein()
        # Anbau mit Bandfenstern
        self.kasten("Putz", E, 118.38, 0.55, 9.82, UNTEN, 7.68, 0.03, rand=0.5)
        if s < 2:
            R, _ = zwischen(P(E, 0.55), P(118.38, 0.55))
            for i in range(5):
                x = 111.18 - E + 1.36 * i
                self.schmal(R, x, 0.82, 6.82, 7.36)
                if i < 4:
                    self.q("Holzrot", R, x + 0.68, 7.09, -0.02, 0.5, 0.52, 0.02)
            self.q("Eisengrau", R, 109.1 - E, 4.75, -0.03, 0.95, 2.4, 0.03)
            self.schmal(R, 109.1 - E, 0.6, 6.82, 7.36)
            R, _ = zwischen(P(118.38, 0.55), P(118.38, 9.82))
            for x, y in ((1.35, 5.8), (4.3, 6.3)):
                self.q("Eisengrau", R, x, (3.6 + y) / 2, -0.04, 1.0, y - 3.6, 0.04)
                self.schmal(R, x + 0.1, 1.0, 6.75, 7.3)

    def schmal(self, R, x, b, y0, y1):
        self.z += 1
        fenster(self.n, R, eck(x - b / 2, x + b / 2, y0, y1), -0.03, "Eisengrau", "GlasHaus", (0.25, 0.5, 0.75), (), br=0.05, spr=0.03, stufe=self.s, licht=(self.z * 37 % 101) / 101.0)
        self.q("Beton", R, x, y0 - 0.06, -0.1, b + 0.2, 0.1, 0.1)

    def schornstein(self):
        n, s = self.n, self.s
        m, y0, y1 = P(101.6, 1.0), 9.75, 30.3
        r = [m + U * a * 1.36 + Q * k * 1.36 for a, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        umlauf(n, STEIN, r, [(0.0, UNTEN), (0.0, 8.65), (0.1, 8.83), (0.1, 9.3), (0.17, 9.4), (0.17, 9.55), (-0.1, 9.67)], st(0.5, 1.0), deckel="Beton")
        R = lambda y: 1.12 + (0.72 - 1.12) * (y - y0) / (y1 - y0)  # noqa: E731  # Durchmesser am Foto von 2012 abgelesen
        seg = 20 if s == 0 else 12 if s == 1 else 8
        dreh(n, "Klinkergelb", m, [(R(y0) + 0.15, y0), (R(y0) + 0.15, 10.5), (R(10.6), 10.7)], seg, st(0.5, 1.0))
        stufen = np.linspace(10.7, y1 - 0.6, 12 if s < 2 else 4)
        for a, b in zip(stufen[:-1], stufen[1:]):                       # Ruß im oberen Drittel, zur Krone hin dichter
            russ = max(0.0, (a - 23.0) / (y1 - 23.0))
            dreh(n, "Klinkergelb", m, [(R(a), a), (R(b), b)], seg, st(0.36 + 0.55 * russ, 1.0, 1.0 - 0.45 * russ))
        dreh(n, "Klinkergelb", m, [(R(y1 - 0.6), y1 - 0.6), (R(y1) + 0.1, y1 - 0.25), (R(y1) + 0.1, y1), (R(y1) - 0.22, y1), (R(y1) - 0.22, y1 - 1.5)], seg, st(0.95, 1.0, 0.5))
        if s < 2:
            for y in (10.6, 12.15, 15.05, 16.55, 18.05, 19.55, 21.1, 22.65, 24.0, 25.45, 27.0, 27.8, 28.6, 29.5):
                k = 0.14 if y == 10.6 else 0.05
                dreh(n, "Gusseisen", m, [(R(y), y - k * 1.1), (R(y) + k * 0.8 + 0.01, y - k), (R(y) + k * 0.8 + 0.01, y + k), (R(y), y + k * 1.1)], seg)
        if s == 0:                                                     # Stahltreppe zur Tür neben dem Schornstein
            t, a, b = -0.55, 104.7, 105.75
            Z = lambda x, y, w: P3(x, y, w)  # noqa: E731
            for w in (t - 0.45, t + 0.1):
                n.stab("Fensterweiss", Z(a - 2.75, EBEN + 0.1, w - 0.55), Z(a, 6.7, w - 0.55), kasten_profil(0.05, 0.22), UP)
                gelaender(n, "Fensterweiss", [Z(a - 2.75, EBEN + 0.2, w - 0.55), Z(a, 6.75, w - 0.55)], 1.0, 1.4, 0, holme=(1.0, 0.5))
            for i in range(14):
                f = (i + 0.5) / 14
                n.quader("Fensterweiss", Z(a - 2.75 + 2.75 * f, EBEN + 0.15 + (6.62 - EBEN) * f, t - 0.73), (0.24, 0.04, 0.55), v(U[0], 0, U[1]), UP, st(0.4, 0.0))
            n.quader("Fensterweiss", Z((a + b) / 2, 6.7, t - 0.35), (b - a + 0.1, 0.1, 1.3), v(U[0], 0, U[1]), UP, st(0.4, 0.0))
            gelaender(n, "Fensterweiss", [Z(a, 6.75, t - 1.0), Z(b, 6.75, t - 1.0), Z(b, 6.75, t + 0.3)], 1.0, 1.0, 0, holme=(1.0, 0.5))
            for x in (a + 0.1, b - 0.1):
                n.stab("Fensterweiss", Z(x, 6.65, t - 0.95), Z(x, 4.9, 0.0), kasten_profil(0.06, 0.06), UP)

    def elbseite(self):
        """Gliederung der langen fensterlosen Anbauwand an der Elbe. Lage und Zahl der Tore sind nicht belegt, gewählt ist die Teilung der Hallenachsen"""
        if self.s == 2:
            return
        n, w = self.n, 31.0
        R, l = zwischen(P(L - 0.6, w), P(0.1, w))
        hoch = 7.35 - 0.05 * (w - B)
        self.q("Beton", R, l / 2, 3.15, -0.05, l, 1.1, 0.05, st(0.7, 0.0))                 # gespritzter Sockel
        for g in ACHSEN[::3]:
            self.q(PUTZ, R, L - 0.6 - g + 2.8, (3.7 + hoch) / 2, -0.1, 0.55, hoch - 3.8, 0.1, st(0.45, 0.0))
        for g, b, h in ((11.26, 3.6, 3.1), (33.05, 4.2, 3.2), (57.95, 3.6, 3.1), (77.9, 1.2, 2.2)):
            x = L - 0.6 - g
            mat = "Eisengrau" if b > 2 else "Holzrot"
            self.q(mat, R, x, EBEN + h / 2, -0.06, b, h, 0.06, st(0.5, 0.0))
            self.q("Beton", R, x, EBEN + h + 0.12, -0.1, b + 0.5, 0.24, 0.1, st(0.6, 0.0))
            for k in range(int(b / 0.3) if self.s == 0 else 0):         # Sicken der Torblätter
                self.q(mat, R, x - b / 2 + 0.3 * (k + 0.5), EBEN + h / 2, -0.085, 0.05, h - 0.1, 0.03, st(0.5, 0.0))
            if b > 2:
                self.q("Rinne", R, x, EBEN + h - 0.02, -0.2, b * 1.7, 0.09, 0.12)           # Laufschiene
        for x in np.linspace(1.2, l - 1.2, 8):
            n.rohr("Rinne", [R.p(x, hoch - 0.05, -0.14), R.p(x, EBEN, -0.14)], 0.055, 6 if self.s == 0 else 4, enden=False)
        rs = np.random.default_rng(7)
        for _ in range(14 if self.s == 0 else 0):                       # ausgebesserte Putzflecken
            x, y, a, b = rs.uniform(3, l - 3), rs.uniform(4.6, hoch - 0.7), rs.uniform(0.3, 0.9), rs.uniform(0.2, 0.45)
            e = np.sort(rs.uniform(0, 2 * np.pi, 9))
            n.vieleck(PUTZ, [R.p(x + a * np.cos(k), y + b * np.sin(k), -0.008) for k in e], st(0.5 + 0.2 * rs.random(), 0.0), None, R.a) if max(np.diff(e)) < 2.6 and e[0] + 2 * np.pi - e[-1] < 2.6 else None

    def slip(self):
        """Querslip: Betonstreifen mit zwei Schienen, Wagen mit waagerechter Oberkante, Winden. Annahmen ohne Beleg: Spurweite (SPUR), Breite der Streifen, Bauart von Wagen und Winden"""
        n, s = self.n, self.s
        la, qu = v(U[0], 0, U[1]), v(Q[0], 0, Q[1])
        for nr, m in enumerate(BAHNEN):
            for (w0, y0), (w1, y1) in zip(HANG[:-1], HANG[1:]):
                l, b = float(np.hypot(w1 - w0, y1 - y0)), 1.5
                ecken = [P3(m - b, y0 + 0.08, w0), P3(m + b, y0 + 0.08, w0), P3(m + b, y1 + 0.08, w1), P3(m - b, y1 + 0.08, w1)]
                n.vieleck("Slipbeton", ecken, st(0.55 if y0 > -3 else 0.8, 0.0), [(-b, w0), (b, w0), (b, w0 + l), (-b, w0 + l)], UP)
                if s < 2:
                    for a in (-1, 1):
                        f = [P3(m + a * b, y0 + 0.08, w0), P3(m + a * b, y1 + 0.08, w1), P3(m + a * b, y1 - 0.4, w1), P3(m + a * b, y0 - 0.4, w0)]
                        n.vieleck("Slipbeton", f, st(0.75, 0.0), None, la * a)
                        n.stab("Rosteisen", P3(m + a * SPUR / 2, y0 + 0.13, w0), P3(m + a * SPUR / 2, y1 + 0.13, w1), kasten_profil(0.07, 0.10), UP, enden=False)
            # Wagen: oben waagerecht, damit das Schiff gerade steht, unten auf Rollen
            w0, w1 = WAGEN[0] + 0.5 * np.sin(nr * 2.3), WAGEN[1] + 0.5 * np.sin(nr * 2.3)
            oben = hang(w0) + 0.62
            n.quader("Rosteisen", P3(m, oben - 0.16, (w0 + w1) / 2), (0.62, 0.32, w1 - w0), la, UP, st(0.6, 0.0))
            n.quader("Holzdunkel", P3(m, oben + 0.06, (w0 + w1) / 2), (0.40, 0.12, w1 - w0 - 0.3), la, UP, st(0.6, 0.0), ohne=("-y",))
            for a in (-1, 1) if s < 2 else ():
                n.stab("Rosteisen", P3(m + a * SPUR / 2, hang(w0) + 0.42, w0), P3(m + a * SPUR / 2, hang(w1) + 0.42, w1), kasten_profil(0.14, 0.22), UP)
                for w in np.linspace(w0 + 0.4, w1 - 0.4, 6 if s == 0 else 3):
                    y = hang(w) + 0.42
                    n.stab("Rosteisen", P3(m + a * SPUR / 2, y, w), P3(m + a * 0.26, oben - 0.1, w), kasten_profil(0.12, 0.12), qu, enden=False)
                    if s == 0:
                        n.rohr("Gusseisen", [P3(m + a * 0.66, y - 0.10, w), P3(m + a * 0.80, y - 0.10, w)], 0.15, 8)
            y = hang(w1)                                               # grüner Kopf zur Elbe
            n.quader("Werftgruen", P3(m, oben - 0.12, w1 + 0.09), (1.30, 0.94, 0.18), la, UP, st())
            # Winde auf einem Betonklotz
            w, y = HANG[0][0] - 0.8, HANG[0][1]
            n.quader("Slipbeton", P3(m, y + 0.12, w), (1.9, 0.66, 1.5), la, UP, st(0.6, 0.0), ohne=("-y",))
            if s < 2:
                n.rohr("Gusseisen", [P3(m - 0.55, y + 0.86, w), P3(m + 0.55, y + 0.86, w)], 0.24, 10 if s == 0 else 6)
                for a in (-1, 1):
                    n.quader("Werftgruen", P3(m + a * 0.62, y + 0.80, w), (0.10, 0.72, 0.80), la, UP, st(), ohne=("-y",))
                n.quader("Werftgruen", P3(m + 0.88, y + 0.66, w), (0.40, 0.42, 0.55), la, UP, st(), ohne=("-y",))
            if s == 0:                                                 # Zugseil
                n.stab("Rosteisen", P3(m, y + 0.72, w + 0.2), P3(m, hang(w0) + 0.45, w0), kasten_profil(0.025, 0.025), UP, enden=False)

    def alles(self):
        self.halle()
        self.slip()
        self.kesselhaus()
        self.kasten(PUTZ, 0.1, L - 0.6, B, 31.0, UNTEN, 7.35, -0.05, seiten="RHE")        # flacher Anbau an der Elbseite
        self.elbseite()
        self.kasten(PUTZ, -12.13, 0.0, 5.46, 13.15, UNTEN, 6.85, 0.085, seiten="VE")       # Vorbau im Nordwesten mit flachem First
        self.kasten(PUTZ, -12.13, 0.0, 13.15, 20.8, UNTEN, 7.5, -0.085, seiten="HE")
        return self.n


def kollision():
    n, f = Netz(), (1, 1, 1, 1)
    for s0, s1, w0, w1, h in ((0, L, 0, B, 10.5), (L, 108.1, 0, 15.3, 9.3), (L, 92.6, 15.3, 26.0, 9.05), (108.1, 118.38, 0.55, 9.82, 7.8), (0.1, L - 0.6, B, 31.0, 7.2), (-12.13, 0, 5.46, 20.8, 7.2)):
        umlauf(n, "Kollision", [P(s0, w0), P(s1, w0), P(s1, w1), P(s0, w1)], [(0.0, UNTEN), (0.0, h)], f, deckel="Kollision")
    umlauf(n, "Kollision", [P(0, W0), P(L, W0), P(L, B - W0), P(0, B - W0)], [(0.0, 10.5), (-3.7, 15.0)], f, deckel="Kollision")
    for m in BAHNEN:                                                   # Slipwagen und Winden
        umlauf(n, "Kollision", [P(m - 0.7, WAGEN[0]), P(m + 0.7, WAGEN[0]), P(m + 0.7, WAGEN[1]), P(m - 0.7, WAGEN[1])], [(0.0, -4.0), (0.0, hang(WAGEN[0]) + 0.7)], f, deckel="Kollision")
        umlauf(n, "Kollision", [P(m - 1.0, 96.4), P(m + 1.0, 96.4), P(m + 1.0, 98.0), P(m - 1.0, 98.0)], [(0.0, 1.0), (0.0, 2.5)], f, deckel="Kollision")
    m = P(101.6, 1.0)
    umlauf(n, "Kollision", [m + U * a + Q * k for a, k in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5))], [(0.0, UNTEN), (0.0, 10.1), (-0.3, 10.2), (-0.5, 30.3)], f, deckel="Kollision")
    return n


if __name__ == "__main__":
    k = {"we_" + n: Werft(i).alles() for i, n in enumerate(("nah", "mittel", "fern"))}
    k["we_kollision"] = kollision()
    schreibe(ZIEL, k)
