"""Dresdner Mühle (Hafenmühle), Alberthafen: Getreidesilo mit Turm, Mühlengebäude, Verladehalle mit Torhaus, gelbe Mehlsilos.

    python dresdner_muehle.py

Grundrisse: LoD2 (© GeoSN, dl-de/by-2-0). Höhen von Traufen, Firsten, Terrassen und Anbauten: Oberflächenmodell DOM1 2024
(© GeoSN, dl-de/by-2-0). Fenster, Lisenen, Lichtbänder, Gauben: aus vier freien Fotos (zwei von 2006, eines von 2013, eines ohne Jahr) mit nachgerechneter Kamera,
Turm auf rund 0,2 m, Mühle auf rund 0,3 m genau. Nicht belegt und nach der Teilung der sichtbaren Achsen fortgesetzt: westliches Ende der
Nordwand, östliches Drittel der Südwand hinter den gelben Silos, Nordseite des Turms unterhalb der Terrasse, Rückseiten der Anbauten.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import UP, bogen, dreh, eck, fenster, gelaender, leibung, st, umlauf, wand, zwischen  # noqa: E402
from lib import Netz, kasten_profil, schreibe, v  # noqa: E402
from zier import ORT, text  # noqa: E402

NULL = np.array([-1265.0, -1375.0])
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/stadtteile/dresdner_muehle.glb")
A = lambda x, z: np.array([x, z]) - NULL  # noqa: E731
TNW, TNO, TSO, TSW = A(-1320.38, -1395.73), A(-1301.06, -1394.37), A(-1302.13, -1379.44), A(-1321.42, -1380.92)
SSW, SSO, SNO = A(-1323.89, -1342.33), A(-1305.43, -1341.15), A(-1302.69, -1379.49)
MNO, MNW, MSW, MSO = A(-1215.71, -1388.44), A(-1291.28, -1393.6), A(-1292.71, -1373.15), A(-1217.12, -1367.86)
W1, W2, W3 = A(-1292.46, -1367.13), A(-1283.12, -1366.47), A(-1282.72, -1372.25)              # Westflügel
O1, O2, O3 = A(-1227.37, -1362.56), A(-1218.06, -1361.92), A(-1226.96, -1368.55)              # Ostflügel
PUTZ, ZIEGEL, UNTEN = "Putzweiss", "Biberschwanz", -5.2
FASE = 1.7                                                             # abgeschrägte Außenecken der Flügel, aus zwei Fotos und DOM1 (1,2 bis 2,1 m)


def fasen(p, a, b, q):
    """Eckpunkte eines Flügels mit Stirn a bis b und Seiten nach p und q, Ecken um FASE abgeschrägt"""
    d = lambda x, y: (y - x) / np.hypot(*(y - x)) * FASE  # noqa: E731
    return [a + d(a, p), a + d(a, b), b + d(b, a), b + d(b, q)]


WF, OF = fasen(MSW, W1, W2, W3), fasen(O3, O1, O2, MSO)
UMRISS = [MNO, MNW, MSW] + WF + [W3, O3] + OF + [MSO]
REIHEN = [(22.6, 25.3), (18.1, 20.7), (13.5, 16.1), (9.0, 11.6), (5.2, 7.5)]                 # Fensterreihen der Mühle
TREPPE = [(21.15, 23.2), (16.6, 18.65), (12.0, 14.05), (7.45, 9.5)]     # Treppenhaus im Westflügel: Stirnfenster um ein halbes Geschoss versetzt
TREPPE_O = [(24.0, 24.9), (19.9, 21.9), (15.2, 17.2), (10.6, 12.6), (6.0, 8.0)]                  # Ostflügel, oben ein niedriges Fenster


def ring(punkte, d):
    """Offener Linienzug um d nach innen versetzt (Zählung wie umlauf)"""
    P = [np.asarray(p, float) for p in punkte]
    a = [np.array([-(q - p)[1], (q - p)[0]]) / np.hypot(*(q - p)) for p, q in zip(P[:-1], P[1:])]
    g = [a[0]] + [(x + y) / (1 + x @ y) for x, y in zip(a[:-1], a[1:])] + [a[-1]]
    return [p - k * d for p, k in zip(P, g)]


class Muehle:
    def __init__(self, stufe):
        self.n, self.s, self.z = Netz(), stufe, 0

    # ---- Kleinteile ----
    def q(self, mat, R, x, y, t, b, h, d, f=st(0.4, 0.0), ohne=("-z",)):
        self.n.quader(mat, R.p(x, y, t + d / 2), (b, h, d), R.u, UP, f, ohne=ohne)

    def fen(self, R, o, t=0.0, tiefe=0.18, senk=(0.5,), waag=None, bank=True, licht=None):
        self.z += 1
        y0, y1 = o["yb"], max(y for _, y in o["oben"])
        waag = [y0 + (y1 - y0) * k for k in (0.25, 0.5, 0.75)] if waag is None else waag
        if self.s == 0:
            leibung(self.n, PUTZ, R, o, tiefe, st(0.4, 0.0, 0.75), t=t)
            if bank:
                a, b = o["oben"][0][0], o["oben"][-1][0]
                self.q(PUTZ, R, (a + b) / 2, y0 - 0.06, t - 0.07, b - a + 0.16, 0.12, 0.07)
        if self.s == 1:
            waag = [(y0 + y1) / 2]
        fenster(self.n, R, o, t + (tiefe if self.s == 0 else -0.03), "Eisengrau", "GlasHaus", senk, waag, br=0.05, spr=0.05, stufe=self.s, licht=(self.z * 37 % 101) / 101.0 if licht is None else licht, raum=4, rb=5.0)

    def feldwand(self, R, x0, x1, y0, y1, felder, tief=0.22):
        """Wand mit vertieften Feldern. felder: [(xa, xb, ya, yb, Fenster, Lisenen im Feld)]"""
        n = self.n
        if self.s == 2:
            wand(n, PUTZ, R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], (), st(0.35, 0.0))
            for f in felder:
                for o in f[4]:
                    self.fen(R, o)
            return
        loch = [eck(f[0], f[1], f[2], f[3]) for f in felder]
        wand(n, PUTZ, R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], loch, st(0.35, 0.0))
        for f, o in zip(felder, loch):
            leibung(n, PUTZ, R, o, tief, st(0.5, 0.0, 0.8))
            wand(n, PUTZ, R, [(f[0], f[2]), (f[1], f[2])], [(f[0], f[3]), (f[1], f[3])], f[4] if self.s == 0 else (), lambda x, y, g=f: st(0.40 + 0.22 * max(0.0, (y - g[2]) / (g[3] - g[2]) - 0.3), 0.0), t=tief)
            for o in f[4]:
                saal = int(f[0] // 15) * 5 + int(o["yb"] // 4)          # zwei Felder eines Geschosses gehören zu einem Saal
                self.fen(R, o, t=tief, licht=((saal * 41 + int(abs(R.o[0]))) % 101) / 101.0)
            for a, b in f[5]:
                self.q(PUTZ, R, (a + b) / 2, (f[2] + f[3]) / 2, 0.09, b - a, f[3] - f[2] - 0.02, tief - 0.09, st(0.35, 0.0), ohne=("-z", "-y", "y"))

    def gelaender(self, l, y, hoch=1.35):
        if self.s < 2:
            gelaender(self.n, "Eisengrau", [v(p[0], y, p[1]) for p in l], hoch, 2.4, 0.25, self.s, holme=(1.0, 0.55), r=0.025)

    def bruestung(self, l, y, hoch=1.35, ecken=True):
        """Brüstung der Turmterrassen: Putzpfeiler an den Ecken und in Seitenmitte, dazwischen Flachstahlgitter"""
        n = self.n
        if self.s == 2:
            return
        for a, b in zip(l, l[1:] + l[:1]):
            L = np.hypot(*(b - a))
            u = (b - a) / L
            for x in ([0.0] if ecken else []) + [L / 2]:
                c = a + u * x
                n.quader(PUTZ, v(c[0], y + hoch * 0.52, c[1]), (0.75, hoch * 1.04, 0.5 if x else 0.75), v(u[0], 0, u[1]), UP, st(0.35, 0.0), ohne=("-y",))
            for x0, x1 in ((0.5, L / 2 - 0.38), (L / 2 + 0.38, L - 0.5)):
                P = lambda x, h: v((a + u * x)[0], y + h, (a + u * x)[1])  # noqa: E731
                n.stab("Eisengrau", P(x0, hoch - 0.04), P(x1, hoch - 0.04), kasten_profil(0.09, 0.07), UP, enden=False)
                n.stab("Eisengrau", P(x0, 0.14), P(x1, 0.14), kasten_profil(0.05, 0.05), UP, enden=False)
                m = max(2, int(round((x1 - x0) / (0.21 if self.s == 0 else 0.65))))
                for i in range(1, m):
                    x = x0 + (x1 - x0) * i / m
                    n.stab("Eisengrau", P(x, 0.14), P(x, hoch - 0.06), kasten_profil(0.055, 0.02), v(-u[1], 0, u[0]), enden=False)

    def fallrohr(self, R, x, y0, y1, t=-0.09):
        if self.s < 2:
            self.n.rohr("Rinne", [R.p(x, y1, t), R.p(x, y0, t)], 0.07, 6 if self.s == 0 else 4, enden=False)

    def kugel(self, p, y, b=0.42):
        self.n.quader(PUTZ, v(p[0], y + 0.8, p[1]), (b * 2, 1.6, b * 2), (1, 0, 0), UP, st(0.4, 0.0), ohne=("-y",))
        if self.s < 2:
            r = b * 1.05
            dreh(self.n, "Sandstein", p, [(r * np.sin(w), y + 1.6 + r * (1 - np.cos(w))) for w in np.linspace(0.25, np.pi, 6)], 8)

    def trapezgaube(self, R, xm, bu, bo, y0, y1, t0, t1, zahl, fb, fh, front=PUTZ):
        """Gaube mit schrägen Wangen: Front bei t0 von y0 bis y1, Rückkante auf der Dachfläche bei t1"""
        n, e = self.n, 0.12
        p = lambda x, y, t: R.p(xm + x, y, t)  # noqa: E731
        a, b, c, d = p(-bu / 2, y0, t0), p(bu / 2, y0, t0), p(bo / 2, y1, t0), p(-bo / 2, y1, t0)
        n.vieleck(front, [a, b, c, d], st(0.35, 0.0), None, R.a)
        cr, dr = p(bo / 2, y1 + 0.05, t1), p(-bo / 2, y1 + 0.05, t1)
        cv, dv = p(bo / 2 + 0.08, y1 + 0.05, t0 - e), p(-bo / 2 - 0.08, y1 + 0.05, t0 - e)
        av, bv = p(-bu / 2 - 0.1, y0, t0 - e), p(bu / 2 + 0.1, y0, t0 - e)
        n.vieleck(ZIEGEL, [dv, cv, cr, dr], st(0.4, 1.0), [(0, 0), (bo, 0), (bo, t1 - t0), (0, t1 - t0)])
        n.vieleck(ZIEGEL, [cv, bv, cr], st(0.4, 1.0), doppelt=True)
        n.vieleck(ZIEGEL, [av, dv, dr], st(0.4, 1.0), doppelt=True)
        for i in range(zahl):
            x = (i - (zahl - 1) / 2) * fb * 1.55
            ym = (y0 + y1) / 2
            self.z += 1
            fenster(n, R, eck(xm + x - fb / 2, xm + x + fb / 2, ym - fh / 2, ym + fh / 2), t0 - 0.03, "Eisengrau", "GlasHaus", (0.5,), (ym,), br=0.05, spr=0.04, stufe=self.s, licht=(self.z * 37 % 101) / 101.0)

    # ---- Silo ----
    def silo(self):
        n, s = self.n, self.s
        # Lange Wände: vier Felder zwischen Lisenen, Teilung 8,45 m, Schmalseite mit einem breiten Feld
        for p, q, spiegel in ((TSW, SSW, False), (SSO, SNO, True)):
            R, L = zwischen(p, q)
            lage = lambda a, b: (L - b, L - a) if spiegel else (a, b)  # noqa: E731
            felder = [(*lage(3.1 + 8.43 * i, 6.5 + 8.43 * i), 5.6, 29.3, [], []) for i in range(4)]
            if s < 2:
                self.feldwand(R, 0, L, UNTEN, 30.3, felder, 0.7)
                for i in range(5):
                    a, b = lage(*((7.8 + 8.43 * i, 10.1 + 8.43 * i) if i < 4 else (0.2, 1.8)))
                    if 0 <= a and b <= L:
                        self.q(PUTZ, R, (a + b) / 2, 17.3, -0.14, b - a, 24.0, 0.14, st(0.3, 0.0))
                for f in felder:                                      # abgestufter Sturz über den Feldern
                    self.q(PUTZ, R, (f[0] + f[1]) / 2, 28.95, 0.3, f[1] - f[0], 0.7, 0.4, st(0.35, 0.0))
                a, b = lage(37.3, L)
                self.q(PUTZ, R, (a + b) / 2, 17.3, -0.14, b - a, 24.0, 0.14, st(0.3, 0.0))
            else:
                self.feldwand(R, 0, L, UNTEN, 30.3, [])
            for i in range(8):                                        # Rundbogenfenster im Erdgeschoss
                x = 3.1 + 4.7 * i
                o = bogen(L - x if spiegel else x, 1.55, 2.2, 0.2, n=8 if s == 0 else 5)
                self.z += 1
                fenster(n, R, o, -0.03, "Eisengrau", "GlasHaus", (0.5,), (1.2, 2.2), stufe=s, licht=(self.z * 37 % 101) / 101.0)
        R, L = zwischen(SSW, SSO)
        self.feldwand(R, 0, L, UNTEN, 30.3, [(2.5, 5.9, 5.6, 29.3, [], []), (7.3, 11.2, 5.6, 28.6, [], []), (12.6, 16.0, 5.6, 29.3, [], [])], 0.5)
        l = [TSW, SSW, SSO, SNO]
        umlauf(n, PUTZ, l, [(0.0, 3.55), (0.3, 3.7), (0.35, 4.1), (0.85, 4.25)], st(0.5, 0.0), offen=True)
        umlauf(n, "Schiefer", l, [(0.95, 4.2), (0.95, 4.34), (0.0, 5.45)], st(0.5, 1.0), offen=True)
        umlauf(n, PUTZ, l, [(0.0, 29.6), (0.2, 29.75), (0.25, 30.0), (0.6, 30.15)], st(0.4, 0.0), offen=True)
        umlauf(n, "Rinne", l, [(0.6, 30.13), (0.72, 30.2), (0.72, 30.36), (0.4, 30.4)], st(0.5, 0.0), offen=True)
        umlauf(n, ZIEGEL, l, [(0.6, 30.3), (-0.6, 31.35), (-3.55, 34.35)], st(0.4, 1.0), offen=True)
        for d, y0, y1, ya, yb in ((3.5, 34.1, 36.5, 35.35, 36.2), (5.0, 37.75, 39.8, 38.5, 39.35)):
            g = ring(l, d)
            for i, (p, q) in enumerate(zip(g[:-1], g[1:])):
                R, L = zwischen(p, q)
                xs = [L / 2 + k * 2.1 for k in (-1, 0, 1)] if i == 1 else [(4.75 + 8.43 * k + e) if i == 0 else L - (4.75 + 8.43 * k + e) for k in range(4) for e in (-1.15, 1.15)]
                xs = [x for x in xs if 0.8 < x < L - 0.8]
                o = [eck(x - (0.55 if i == 1 else 0.75), x + (0.55 if i == 1 else 0.75), ya, yb) for x in xs]
                wand(n, PUTZ, R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], o if s == 0 else (), st(0.3, 0.0))
                for f in o:
                    self.fen(R, f, tiefe=0.12, senk=(1 / 3, 2 / 3), waag=((ya + yb) / 2,), bank=False, licht=0.8)
        for a, y, e, z in ((2.85, 36.25, 5.05, 38.05), (4.35, 39.55, 9.18, 44.1)):
            umlauf(n, "Rinne", l, [(-a - 0.6, y - 0.02), (-a, y), (-a, y + 0.14)], st(0.5, 0.0), offen=True)
            umlauf(n, ZIEGEL, l, [(-a, y + 0.1), (-e, z)], st(0.4, 1.0), offen=True)
        k = lambda y: 4.35 + (y - 39.65) / 0.921  # noqa: E731
        for p, q, spiegel in ((TSW, SSW, False), (SSO, SNO, True)):  # vier Gauben je Längsseite im obersten Dach
            R, L = zwischen(p, q)
            for i in range(4):
                x = 4.75 + 8.43 * i
                self.trapezgaube(R, L - x if spiegel else x, 5.4, 3.6, 40.55, 41.75, k(40.55), k(41.75), 4, 0.5, 0.62)
        if s < 2:                                                     # liegende Fenster im mittleren Dach, zwei auf der Schmalseite unten
            for p, q, spiegel in ((TSW, SSW, False),):                # im Foto von 2006 auf der Westseite, die Ostseite hat im Turmfoto keine
                R, L = zwischen(p, q)
                for i in range(4):
                    for e in (-1.55, 0.0, 1.55):
                        x = 4.75 + 8.43 * i + e
                        x = L - x if spiegel else x
                        f = [R.p(x + a, 36.35 + (t - 2.85) * 0.818 + 0.1, t) for a, t in ((-0.7, 3.2), (0.7, 3.2), (0.7, 4.7), (-0.7, 4.7))]
                        n.vieleck("GlasHaus", f, (1, 0, 0.9, 1))
                        for a, b in zip(f, f[1:] + f[:1]):
                            n.stab("Rinne", a, b, kasten_profil(0.12, 0.1), UP, enden=False)
            R, L = zwischen(SSW, SSO)
            for x in (6.6, 9.1):
                p = [R.p(x + a, 30.3 + (t + 0.6) * 1.0 + 0.12, t) for a, t in ((-0.8, 0.9), (0.8, 0.9), (0.8, 2.9), (-0.8, 2.9))]
                n.vieleck("GlasHaus", p, (1, 0, 0.9, 1))
                for a, b in zip(p, p[1:] + p[:1]):
                    n.stab("Eisengrau", a, b, kasten_profil(0.1, 0.1), UP, enden=False)

    # ---- Turm ----
    def turm(self):
        n, s = self.n, self.s
        T = [TNO, TNW, TSW, TSO]
        seite = lambda d1, d2: [T[0] + self.ex * -d1 + self.ez * d2, T[1] + self.ex * d1 + self.ez * d2, T[2] + self.ex * d1 - self.ez * d2, T[3] - self.ex * d1 - self.ez * d2]  # noqa: E731
        self.ex, self.ez = (TNO - TNW) / np.hypot(*(TNO - TNW)), (TSW - TNW) / np.hypot(*(TSW - TNW))
        waende = [("N", TNO, TNW), ("W", TNW, TSW), ("S", TSW, TSO), ("O", TSO, TNO)]
        for k, p, q in waende:
            R, L = zwischen(p, q)
            o = []
            if k == "O":
                o = [eck(12.7, 13.6, y - 1.85, y) for y in 43.4 - 3.85 * np.arange(9)] + [eck(7.0, 8.1, y - 1.7, y) for y in (42.7, 37.5, 32.5)]
            elif k == "W":
                o = [eck(7.05, 8.1, y - 1.9, y) for y in (42.6, 37.5, 32.5)] + [eck(x, x + 0.95, 6.0, 7.5) for x in (2.0, 6.7, 11.0)]
            elif k == "N":
                o = [eck(x, x + 0.8, y - 1.7, y) for y in 42.7 - 4.7 * np.arange(8) for x in (8.0, 9.3, 10.6)]
            wand(n, PUTZ, R, [(0, UNTEN), (L, UNTEN)], [(0, 45.0), (L, 45.0)], o if s == 0 else (), st(0.4, 0.0))
            for f in o:
                self.fen(R, f, bank=False)
            if k == "O":
                self.fallrohr(R, 4.7, 4.5, 45.0)
            if s < 2 and k in "WN":
                self.q(PUTZ, R, L * 0.31, 20.0, -0.12, 0.7, 48.0, 0.12)
        umlauf(n, PUTZ, T, [(0.0, 44.9), (0.1, 44.96), (0.4, 45.1), (0.5, 45.14), (0.5, 45.42), (0.0, 45.5), (-3.2, 45.5)], st(0.4, 0.0))
        g = seite(0.05, 0.05)
        for p in g:
            self.kugel(p, 45.45)
        self.bruestung(seite(0.05, 0.05), 45.45, ecken=False)
        # Obergeschoss mit hohen Rundbogennischen
        G = seite(1.8, 1.26)
        for (k, _, _), p, q in zip(waende, G, G[1:] + G[:1]):
            R, L = zwischen(p, q)
            xs = [L / 2 + (i - 1.5) * 2.93 for i in range(4)] if k in "NS" else [L / 2 + (i - 1) * 3.02 for i in range(3)]
            o = [bogen(x, 1.3, 51.45, 45.5, n=8 if s == 0 else 5) for x in xs]
            f = [f for x in xs for f in (eck(x - 0.52, x + 0.52, 45.75, 48.0), eck(x - 0.52, x + 0.52, 49.85, 51.4))]
            wand(n, PUTZ, R, [(0, 45.45), (L, 45.45)], [(0, 53.4), (L, 53.4)], o if s < 2 else (), st(0.3, 0.0))
            if s < 2:
                for i, a in enumerate(o):
                    leibung(n, PUTZ, R, a, 0.28, st(0.4, 0.0, 0.8))
                    wand(n, PUTZ, R, [(xs[i] - 0.65, 45.5), (xs[i] + 0.65, 45.5)], a["oben"], f[2 * i:2 * i + 2] if s == 0 else (), st(0.4, 0.0), t=0.28)
            for a in f:
                self.fen(R, a, t=0.28 if s < 2 else 0.0, tiefe=0.12, bank=False)
            if k == "O":
                self.fallrohr(R, L * 0.41, 45.5, 53.4)
        umlauf(n, PUTZ, G, [(0.0, 53.35), (0.08, 53.4), (0.3, 53.52), (0.38, 53.56), (0.38, 53.82), (0.0, 53.88), (-1.6, 53.88)], st(0.4, 0.0))
        self.bruestung(seite(1.85, 1.3), 53.85, 1.25)
        D = seite(2.8, 2.4)
        for (k, _, _), p, q in zip(waende, D, D[1:] + D[:1]):
            R, L = zwischen(p, q)
            o = [eck(L / 2 + d - 0.55, L / 2 + d + 0.55, 54.5, 56.2) for d in ((-3.7, 0, 3.7) if k in "NS" else (-1.55, 1.55))]
            wand(n, PUTZ, R, [(0, 53.8), (L, 53.8)], [(0, 57.5), (L, 57.5)], o if s == 0 else (), st(0.3, 0.0))
            for f in o:
                self.fen(R, f, tiefe=0.12, bank=False)
            if k == "O":
                self.fallrohr(R, L * 0.56, 53.9, 57.4)
        # Haube steigt fast senkrecht an, Überstand und Wölbung am Foto des Turms abgelesen
        prof = [(0.28, 57.55), (0.2, 57.95), (0.02, 58.6), (-0.27, 59.25), (-0.9, 60.7), (-1.85, 62.3), (-3.0, 63.8), (-4.3, 64.8)]
        umlauf(n, PUTZ, D, [(0.0, 57.2), (0.14, 57.3), (0.18, 57.42)], st(0.4, 0.0))
        umlauf(n, "Rinne", D, [(0.0, 57.42), (0.28, 57.43), (0.34, 57.58), (0.24, 57.6)], st(0.5, 0.0))
        umlauf(n, ZIEGEL, D, prof if s < 2 else [prof[0], prof[4], prof[-1]], st(0.4, 1.0), deckel=ZIEGEL)
        R, L = zwischen(D[2], D[3])
        self.trapezgaube(R, L / 2, 6.6, 3.8, 57.75, 59.4, -0.4, 0.5, 3, 0.8, 0.8)
        R, L = zwischen(D[0], D[1])
        self.trapezgaube(R, L / 2, 6.6, 3.8, 57.75, 59.4, -0.4, 0.5, 3, 0.8, 0.8)

    # ---- Mühle ----
    def gruppen(self, von, zahl, teilung, je, breite, abstand, reihen=REIHEN, oben=25.85):
        """Fensterfelder: je Feld so viele Achsen wie je, in fünf Geschossen, schmale Lisenen dazwischen"""
        r = []
        for i in range(zahl):
            a = von + teilung * i
            xs = [a + abstand * k for k in range(je)]
            o = [eck(x, x + breite, y0, y1) for x in xs for y0, y1 in reihen]
            z = [(x + breite + (abstand - breite) * 0.22, x + abstand - (abstand - breite) * 0.22) for x in xs[:-1]]
            r.append((a - 0.42, xs[-1] + breite + 0.42, 4.5, oben, o, z))
        return r

    def muehle(self):
        n, s = self.n, self.s
        for p, q, x0, x1, f in ((MNO, MNW, 0, None, self.gruppen(1.72, 10, 7.33, 3, 0.86, 1.53)),
                                (W3, O3, 0, None, self.gruppen(1.72, 7, 7.33, 3, 0.86, 1.53)),
                                (MSO, MNO, 0, None, self.gruppen(2.9, 3, 5.87, 2, 0.88, 1.62)),
                                (MNW, MSW, 0, None, self.gruppen(3.0, 2, 11.6, 2, 0.88, 1.62)),
                                (MSW, WF[0], 0, None, []), (WF[0], WF[1], 0, None, []), (WF[2], WF[3], 0, None, []),
                                (WF[1], WF[2], 0, None, self.gruppen(2.1, 1, 1, 2, 0.8, 1.5, TREPPE, 25.2)), (WF[3], W3, 0, None, self.gruppen(0.75, 1, 1, 2, 0.8, 1.45, oben=25.5)),
                                (O3, OF[0], 0, None, self.gruppen(1.0, 1, 1, 2, 0.8, 1.45, oben=25.5)), (OF[0], OF[1], 0, None, []), (OF[2], OF[3], 0, None, []),
                                (OF[1], OF[2], 0, None, self.gruppen(1.83, 1, 1, 2, 0.8, 1.5, TREPPE_O, 25.2)), (OF[3], MSO, 0, None, self.gruppen(1.1, 1, 1, 2, 0.8, 1.45, oben=25.5))):
            R, L = zwischen(p, q)
            self.feldwand(R, x0, L if x1 is None else x1, UNTEN, 26.4, [g for g in f if g[1] < L - 0.2])
        l = UMRISS
        umlauf(n, PUTZ, l, [(0.0, 25.95), (0.12, 26.05), (0.16, 26.25), (0.42, 26.42)], st(0.4, 0.0))
        umlauf(n, "Rinne", l, [(0.42, 26.4), (0.55, 26.46), (0.55, 26.62), (0.3, 26.66)], st(0.5, 0.0))
        M = [MNO, MNW, MSW, MSO]
        mans = [(0.46, 26.55), (0.12, 27.0), (-0.45, 28.35), (-1.5, 30.95)]
        umlauf(n, ZIEGEL, M, mans if s < 2 else [mans[0], mans[3]], st(0.4, 1.0))
        umlauf(n, "Rinne", M, [(-1.45, 30.85), (-1.05, 30.88), (-1.05, 31.02)], st(0.5, 0.0))
        umlauf(n, ZIEGEL, M, [(-1.08, 30.98), (-10.2, 38.42)], st(0.4, 1.0), deckel=ZIEGEL)
        # gewölbte Dächer der beiden Flügel, in das Hauptdach verlängert
        gew = [(0.46, 26.55), (0.3, 27.0), (-0.05, 27.8), (-0.6, 28.6), (-1.3, 29.3), (-2.2, 29.9), (-3.3, 30.38), (-4.4, 30.6)]
        gew = gew if s < 2 else [gew[0], gew[4], gew[-1]]
        w = (MNW - MSW) / np.hypot(*(MNW - MSW))
        for a, b in ((W1, W2), (O1, O2)):
            u = (b - a) / np.hypot(*(b - a))
            E = []
            for aus, y in gew:                                          # Ring je Höhe: die Fläche über der Schräge läuft nach oben schmal zu
                d = -aus
                c = FASE - 0.586 * d if d < 0 else FASE * (1 - d / 5.2)
                E.append([v(p[0], y, p[1]) for p in (a + u * d + w * 11.5, a + u * d + w * (d + c), a + u * (d + c) + w * d, b - u * (d + c) + w * d, b - u * d + w * (d + c), b - u * d + w * 11.5)])
            mitte = np.mean([E[0][1], E[0][4]], 0)
            fl = lambda i, k: np.cross(E[i][k + 1] - E[i][k], E[i + 1][k] - E[i][k])  # noqa: E731
            N = [[None] * 5 for _ in E]
            for i in range(len(E)):                                     # weiche Normalen in der Wölbung, Kanten an den Graten
                for k in range(5):
                    m = sum(fl(j, k) / np.linalg.norm(fl(j, k)) for j in (i - 1, i) if 0 <= j < len(E) - 1)
                    m = m if m @ (E[i][k] + E[i][k + 1] - 2 * mitte + UP) > 0 else -m
                    N[i][k] = m / np.linalg.norm(m)
            lauf = np.r_[0, np.cumsum([np.hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(gew[:-1], gew[1:])])]
            for i in range(len(E) - 1):
                for k in range(5):
                    q = [E[i][k], E[i][k + 1], E[i + 1][k + 1], E[i + 1][k]]
                    b0, b1 = np.linalg.norm(q[1] - q[0]) / 2, np.linalg.norm(q[2] - q[3]) / 2
                    uv, nn = [(-b0, lauf[i]), (b0, lauf[i]), (b1, lauf[i + 1]), (-b1, lauf[i + 1])], [N[i][k], N[i][k], N[i + 1][k], N[i + 1][k]]
                    if np.cross(q[1] - q[0], q[3] - q[0]) @ N[i][k] < 0:
                        q, uv, nn = q[::-1], uv[::-1], nn[::-1]
                    n.vieleck(ZIEGEL, q, st(0.4, 1.0), uv, nn)
            o = E[-1]
            n.vieleck(ZIEGEL, o if sum(np.cross(p, q)[1] for p, q in zip(o, o[1:] + o[:1])) > 0 else o[::-1], st(0.4, 1.0))
        RN, LN = zwischen(MNO, MNW)
        RS, LS = zwischen(MSW, MSO)
        for i in range(10):
            self.trapezgaube(RN, 3.7 + 7.33 * i, 5.4, 3.0, 28.35, 30.25, 0.42, 1.22, 2, 0.95, 1.3)
        for i in range(7):
            x = 10.0 + 3.7 + 7.33 * i
            self.trapezgaube(RS, x, 5.4, 3.0, 28.35, 30.25, 0.42, 1.22, 2, 0.95, 1.3)
            self.trapezgaube(RS, x + 0.6, 4.9, 3.3, 34.85, 35.95, 1.08 + 3.87 / 0.816, 1.08 + 4.97 / 0.816, 2, 0.9, 0.7)
        if s < 2:
            for a, b, xm, g in ((W1, W2, None, 1.0), (O1, O2, None, 1.0), (W2, W3, 3.3, 0.6)):   # Fledermausgauben auf der Stirn, eine kleine an der Seite
                R, L = zwischen(a, b)
                xm = L / 2 if xm is None else xm
                w = np.linspace(0, np.pi, 9)
                rund = lambda r, t: [R.p(xm + g * r * np.cos(k), 28.35 + g * r * 0.8 * np.sin(k), t) for k in w]  # noqa: E731
                n.vieleck(PUTZ, rund(1.15, 0.55), st(0.3, 0.0), None, R.a)
                n.vieleck("GlasHaus", rund(0.72, 0.5), (1, 0, 0.4, 1), None, R.a)
                for p, q, p2, q2 in zip(rund(1.2, 0.5)[:-1], rund(1.2, 0.5)[1:], rund(1.2, 2.2)[:-1], rund(1.2, 2.2)[1:]):
                    n.vieleck(ZIEGEL, [p, p2, q2, q], st(0.4, 1.0), doppelt=True)
        # Zwerchhaus mit Rundgiebel auf der Ostseite
        R, L = zwischen(MSO, MNO)
        xm, b, w = L / 2 - 0.3, 4.2, np.linspace(np.pi, 0, 17 if s < 2 else 7)
        kurve = [(xm + b * np.cos(k), 32.2 + 3.05 * np.sin(k)) for k in w]
        o = [eck(xm - 1.55, xm - 0.45, 28.4, 31.05), eck(xm + 0.45, xm + 1.55, 28.4, 31.05)]
        wand(n, PUTZ, R, [(xm - b, 26.6), (xm + b, 26.6)], kurve, o if s == 0 else (), st(0.3, 0.0), t=0.05)
        for f in o:
            self.fen(R, f, t=0.05)
        k = [(xm - b, 26.6)] + kurve + [(xm + b, 26.6)]
        hinten = lambda y: min(max(1.5, 1.08 + (y - 30.98) / 0.816), 7.0) + 0.4  # noqa: E731
        for (xa, ya), (xb, yb) in zip(k[:-1], k[1:]):
            wange = abs(xa - xb) < 1e-6
            n.vieleck(PUTZ if wange else "Turmblech", [R.p(xa, ya, 0.05 if wange else -0.25), R.p(xb, yb, 0.05 if wange else -0.25), R.p(xb, yb, hinten(yb)), R.p(xa, ya, hinten(ya))], st(0.4, 0.0), doppelt=True)
        if s < 2:
            n.zug(PUTZ, [R.p(x, y - 0.14, -0.1) for x, y in kurve], kasten_profil(0.3, 0.26), R.a, farbe=st(0.4, 0.0))
            self.q(PUTZ, R, xm, 32.15, -0.12, 2 * b, 0.24, 0.17)
        # vier Entlüfter am First, der westliche mit Haube
        f0, f1 = (MNW + MSW) / 2, (MNO + MSO) / 2
        for x, h in ((-1273.0, 42.6), (-1260.0, 41.6), (-1249.0, 41.6), (-1235.2, 41.6)):
            c = f0 + (f1 - f0) * ((x + 1292.0) / 75.6)
            n.quader("Beton", v(c[0], (36.5 + h) / 2, c[1]), (1.9, h - 36.5, 1.9), v(self.ex[0], 0, self.ex[1]), UP, st(0.4, 0.0), ohne=("-y",))
            if s < 2:
                n.quader("Turmblech", v(c[0], h + 0.08, c[1]), (2.15, 0.16, 2.15), v(self.ex[0], 0, self.ex[1]), UP, st(0.5, 0.0))
            if h > 42 and s < 2:
                dreh(n, "Turmblech", c, [(1.5, h + 0.1), (0.7, h + 0.7), (0.0, h + 1.0)], 6)

    def bruecke(self):
        """Verbindungsbrücke vom Turm zur Mühle: unten viertelkreisförmig ausgerundet"""
        n = self.n
        R, L = zwischen(TSO, TNO)
        r = lambda x, y, t: R.p(x, y, -t)  # noqa: E731
        p, q = R.p(0, 0)[[0, 2]], (MSW + (MNW - MSW) * 0.4)
        t1 = float((q - p) @ np.array([R.a[0], R.a[2]])) + 0.2
        w = np.linspace(0, np.pi / 2, 9 if self.s < 2 else 4)
        unten = [(t1 * 0.72 * (1 - np.cos(a)), 20.6 + 3.7 * np.sin(a)) for a in w] + [(t1, 24.3)]
        x0, x1 = 2.6, 7.6
        for x, vz in ((x0, 1), (x1, -1)):
            for (a, ya), (b, yb) in zip(unten[:-1], unten[1:]):
                f = [r(x, ya, a), r(x, yb, b), r(x, 26.9, b), r(x, 26.9, a)]
                n.vieleck(PUTZ, f if vz > 0 else f[::-1], st(0.4, 0.0))
                i = x + 0.3 * vz
                f = [r(i, 25.1, a), r(i, 25.1, b), r(i, 26.9, b), r(i, 26.9, a)]
                n.vieleck(PUTZ, f[::-1] if vz > 0 else f, st(0.5, 0.0))
                f = [r(x, 26.9, a), r(x, 26.9, b), r(i, 26.9, b), r(i, 26.9, a)]
                n.vieleck(PUTZ, f if vz > 0 else f[::-1], st(0.5, 0.0))
        for (a, ya), (b, yb) in zip(unten[:-1], unten[1:]):
            n.vieleck(PUTZ, [r(x0, ya, a), r(x1, ya, a), r(x1, yb, b), r(x0, yb, b)], st(0.5, 0.0, 0.7))
        n.vieleck("Beton", [r(x0, 25.1, 0), r(x0, 25.1, t1), r(x1, 25.1, t1), r(x1, 25.1, 0)], st(0.5, 0.0), None, UP)

    # ---- Anbauten ----
    def kasten(self, mat, l, y0, y1, dach="Beton", rand=0.0, f=st(0.4, 0.0)):
        umlauf(self.n, mat, l, [(0.0, y0), (0.0, y1)], f)
        umlauf(self.n, "Rinne" if rand else dach, l, [(0.0, y1 - 0.3), (rand, y1 - 0.3), (rand, y1), (0.0, y1 + 0.02)] if rand else [(0.0, y1 - 0.01), (0.0, y1)], st(0.5, 0.0), deckel=dach)

    def anbauten(self):
        n, s = self.n, self.s
        ex, ez = self.ex, self.ez
        self.kasten(PUTZ, [A(-1261.12, -1400.2), A(-1290.69, -1402.21), MNW, A(-1261.71, -1391.58)], UNTEN, 1.05)
        self.kasten(PUTZ, [A(-1300.86, -1402.9), A(-1319.78, -1404.44), A(-1320.38, -1395.73), A(-1301.46, -1394.39)], UNTEN, 2.45)
        self.kasten(PUTZ, [A(-1292.6, -1387.6), A(-1301.6, -1388.0), A(-1302.3, -1376.4), A(-1293.4, -1375.8)], UNTEN, 4.1)
        # Verladehalle: Rampe unter weitem Flachdach, Dachhöhe 3,1 m
        H = [A(-1183.24, -1408.2), A(-1316.14, -1417.33), A(-1317.06, -1404.0), A(-1184.14, -1394.97)]
        K = [H[0] + ez * 3.6, H[1] + ez * 3.6, H[2], H[3]]
        for p, q in zip(K, K[1:] + K[:1]):
            R, L = zwischen(p, q)
            ost = L < 20 and (p + q)[0] / 2 > A(-1200, 0)[0]            # Stirn zur Waltherstraße: vier Achsen zwischen Lisenen, die dritte eine Tür
            m = int(L / 5.4) if L > 20 else 4 if ost else 0
            o = [eck(x - 0.6, x + 0.6, -1.4 if ost and i == 2 else -0.1, 1.5) for i, x in enumerate((np.arange(m) + 0.5) * L / m)] if m else []
            wand(n, "PutzHell", R, [(0, UNTEN), (L, UNTEN)], [(0, 2.6), (L, 2.6)], o if s == 0 else (), st(0.5, 0.0))
            for f in o:
                self.fen(R, f, waag=(0.7,), bank=False)
            if ost:
                self.q("PutzHell", R, L / 2, 2.48, -0.12, L + 0.1, 1.04, 0.12)
                for i in range(5 if s < 2 else 0):
                    self.q("PutzHell", R, min(max(L * i / 4, 0.16), L - 0.16), (UNTEN + 1.96) / 2, -0.07, 0.32, 1.96 - UNTEN, 0.07, ohne=("-z", "-y", "y"))
        umlauf(n, "PutzHell", H, [(-4.2, 2.3), (0.0, 2.3), (0.0, 3.05)], st(0.5, 0.0))
        umlauf(n, "Rinne", H, [(0.0, 3.0), (0.08, 3.0), (0.08, 3.12), (-0.3, 3.12)], st(0.5, 0.0), deckel="Beton")
        # Torhaus auf der Halle: Zeltdach, je Seite zwei Fenster
        m = A(-1205.6, -1407.0)
        e = lambda a, b: [m + ex * a - ez * b, m - ex * a - ez * b, m - ex * a + ez * b, m + ex * a + ez * b]  # noqa: E731
        T = e(3.95, 3.45)
        for p, q in zip(T, T[1:] + T[:1]):
            R, L = zwischen(p, q)
            o = [eck(L / 2 + x - 0.6, L / 2 + x + 0.6, 4.85, 6.9) for x in ((-1.25, 1.25) if L < 7.4 else (-1.7, 1.7))]
            wand(n, PUTZ, R, [(0, 3.05), (L, 3.05)], [(0, 8.9), (L, 8.9)], o if s == 0 else (), st(0.4, 0.0))
            for f in o:
                self.fen(R, f, senk=(1 / 3, 2 / 3))
        umlauf(n, "Rinne", T, [(0.0, 8.7), (0.62, 8.8), (0.66, 8.98), (0.5, 9.0)], st(0.5, 0.0))
        umlauf(n, ZIEGEL, T, [(0.62, 8.95), (0.1, 9.35), (-3.4, 13.9)], st(0.4, 1.0), deckel=ZIEGEL)
        # Nordanbau mit grauem Blechkasten
        G = [A(-1223.97, -1397.7), A(-1245.19, -1399.15), A(-1245.77, -1390.49), A(-1224.57, -1389.04)]
        self.kasten(PUTZ, G, UNTEN, 4.35)
        c = A(-1234.2, -1394.3)
        self.kasten("PutzHell", [c + ex * a + ez * b for a, b in ((5.8, -3.6), (-5.8, -3.6), (-5.8, 4.2), (5.8, 4.2))], 4.3, 14.7, "Beton")
        # Blechkästen südlich des Silos mit Stahlstützen
        F = [A(-1299.38, -1340.78), A(-1319.65, -1342.03), A(-1320.17, -1333.99), A(-1299.91, -1332.72)]
        self.kasten("Trapezblech", F, -2.6, 13.35, "Blech")
        if s < 2:
            for p, q in zip(F, F[1:] + F[:1]):
                R, L = zwischen(p, q)
                k = max(1, int(round(L / 4.1)))
                for i in range(k + 1):
                    self.q("Eisengrau", R, L * i / k, 5.6, -0.3, 0.26, 16.6, 0.3)
                for y in (4.2, 7.3, 10.4):
                    self.q("Eisengrau", R, L / 2, y, -0.12, L, 0.16, 0.12)

    def mehlsilos(self):
        """Gelbe Mehlsilos auf Stahlgestell, davor das Schild"""
        n, s = self.n, self.s
        E = [A(-1224.84, -1352.45), A(-1243.0, -1353.78), A(-1244.08, -1338.82), A(-1225.91, -1337.52)]
        R, L = zwischen(E[2], E[3])
        seg = 16 if s == 0 else 10 if s == 1 else 6
        for i in range(5):
            for j in range(4):
                if s == 2 and 0 < i < 4 and 0 < j < 3:
                    continue
                c = R.p(L / 2 + (i - 2) * 3.52, 0, 2.0 + j * 3.6)[[0, 2]]
                rand = i in (0, 4) or j in (0, 3)
                if s == 0 and rand:                                    # Blechschüsse mit Rundnähten, oben und unten stärker verschmutzt
                    alt = 0.30 + 0.16 * ((i * 7 + j * 3) % 5) / 4
                    dreh(n, "Siloblech", c, [(0.9, 12.3), (1.62, 13.6)], seg, st(0.75, 0.0))
                    y = np.linspace(13.6, 27.2, 8)
                    for k, (a, b) in enumerate(zip(y[:-1], y[1:])):
                        dreh(n, "Siloblech", c, [(1.62, a), (1.62, b - 0.05), (1.645, b - 0.04), (1.645, b)], seg, st(alt + (0.24 if k == 6 else 0.14 if k == 0 else 0.05 * (k % 2)), 0.0))
                    dreh(n, "Siloblech", c, [(1.645, 27.2), (1.2, 27.65), (0.45, 27.75)], seg, st(0.8, 0.0))
                else:
                    dreh(n, "Siloblech", c, [(1.62, 12.8), (1.62, 27.2), (0.45, 27.75)] if s < 2 else [(1.62, 12.8), (1.62, 27.6), (0.0, 27.7)], seg if rand else 8, st(0.42, 0.0))
                if s == 0:
                    p = [v(c[0], y, c[1]) for y in (27.7, 28.75)]
                    n.rohr("Eisengrau", p, 0.16, 6, enden=False)
        if s < 2:                                                     # Förderleitungen über den Silos: je Reihe ein Strang, gesammelt zur Mühle
            for j in range(4):
                n.rohr("Eisengrau", [R.p(L / 2 - 7.3, 28.8, 2.0 + j * 3.6), R.p(L / 2 + 7.3, 28.8, 2.0 + j * 3.6), R.p(L / 2 + 7.7, 28.8, 2.4 + j * 3.6)], 0.13, 6 if s == 0 else 4)
            for d in (0.0, 0.4):
                n.rohr("Eisengrau", [R.p(L / 2 + 7.7 + d, 28.8 + d, 1.6), R.p(L / 2 + 7.7 + d, 28.8 + d, 24.5), R.p(L / 2 + 7.7 + d, 26.0 + d, 29.6)], 0.13, 6 if s == 0 else 4)
            for t0 in (0.35, 3.8, 7.4, 11.0, 14.6):                    # Laufsteg quer über die Silos
                n.stab("Eisengrau", R.p(0.1, 27.62, t0), R.p(L - 0.1, 27.62, t0), kasten_profil(0.16, 0.22), UP)
            self.q("Eisengrau", R, L / 2, 27.8, 8.4, L - 0.2, 0.06, 1.1, ohne=())
        umlauf(n, "Trapezblech", E, [(0.0, -3.0), (0.0, 1.5)], st(0.5, 0.0))
        umlauf(n, "Eisengrau", E, [(0.0, 11.9), (0.05, 11.9), (0.05, 13.5), (-0.6, 13.5)], st(0.4, 0.0))
        for p, q in zip(E, E[1:] + E[:1]):
            Q, M = zwischen(p, q)
            n.vieleck("Lichtplatte", [Q.p(0, 1.5, 0.1), Q.p(M, 1.5, 0.1), Q.p(M, 11.9, 0.1), Q.p(0, 11.9, 0.1)], st(0.4, 0.0))
            if s < 2:
                k = int(round(M / 3.6))
                for i in range(k + 1):
                    self.q("Eisengrau", Q, M * i / k, 6.7, -0.08, 0.2, 10.4, 0.18)
                for y in (4.9, 8.4):
                    self.q("Eisengrau", Q, M / 2, y, -0.06, M, 0.14, 0.12)
        self.q("Reklameweiss", R, L / 2, 12.7, -0.14, L + 0.6, 1.66, 0.14)
        if s < 2:
            text(n, "Eisengrau", R, "MÜHLE", L / 2, 12.32, 0.82, -0.15, 0.02, 0.0, 0.06, os.path.join(ORT, "../../../godot/assets/fonts/NotoSans-CondensedSemiBold.ttf"), rand=False)
            self.gelaender([p for p in E] + [E[0]], 27.6, 2.0)

    def alles(self):
        self.turm()
        self.silo()
        self.muehle()
        self.bruecke()
        self.anbauten()
        self.mehlsilos()
        return self.n


def kollision():
    n, f = Netz(), (1, 1, 1, 1)
    M = UMRISS
    for l, h in ((M, 26.6), ([TNO, TNW, TSW, TSO], 45.4), ([SNO, TSW, SSW, SSO], 30.4),
                 ([A(-1183.24, -1408.2), A(-1316.14, -1417.33), A(-1317.06, -1404.0), A(-1184.14, -1394.97)], 3.1),
                 ([A(-1261.12, -1400.2), A(-1290.69, -1402.21), MNW, A(-1261.71, -1391.58)], 1.05),
                 ([A(-1300.86, -1402.9), A(-1319.78, -1404.44), A(-1320.38, -1395.73), A(-1301.46, -1394.39)], 2.45),
                 ([A(-1223.97, -1397.7), A(-1245.19, -1399.15), A(-1245.77, -1390.49), A(-1224.57, -1389.04)], 14.7),
                 ([A(-1299.38, -1340.78), A(-1319.65, -1342.03), A(-1320.17, -1333.99), A(-1299.91, -1332.72)], 13.35),
                 ([A(-1224.84, -1352.45), A(-1243.0, -1353.78), A(-1244.08, -1338.82), A(-1225.91, -1337.52)], 27.7),
                 ([A(-1292.6, -1387.6), A(-1301.6, -1388.0), A(-1302.3, -1376.4), A(-1293.4, -1375.8)], 4.1)):
        umlauf(n, "Kollision", l, [(0.0, UNTEN), (0.0, h)], f, deckel="Kollision" if l is not M else None)
    m = [MNO, MNW, MSW, MSO]
    umlauf(n, "Kollision", m, [(0.0, 26.6), (-1.5, 30.95), (-10.2, 38.4)], f, deckel="Kollision")
    umlauf(n, "Kollision", [TSW, SSW, SSO, SNO], [(0.0, 30.4), (-9.18, 44.1)], f, offen=True)
    umlauf(n, "Kollision", [TNO, TNW, TSW, TSO], [(-2.4, 45.4), (-2.4, 57.5), (-7.2, 64.8)], f, deckel="Kollision")
    return n


if __name__ == "__main__":
    k = {"mu_" + n: Muehle(i).alles() for i, n in enumerate(("nah", "mittel", "fern"))}
    k["mu_kollision"] = kollision()
    schreibe(ZIEL, k)
