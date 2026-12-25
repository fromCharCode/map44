"""Pfunds Molkerei, Bautzner Straße 79 (1891 bis 1892), nur außen: Klinker-Sandstein-Fassade in fünf Feldern, zwei Risalite mit Attika, Mansarddach.

    python pfunds_molkerei.py

Grundriss: LoD2 (© GeoSN, dl-de/by-2-0). Gesims 18,6 m, Attika 21,2 m und First 24,1 m: Oberflächenmodell DOM1 2024 (© GeoSN, dl-de/by-2-0).
Teilung und Öffnungen: aus freien Fotos von 2007 bis 2021 ausgemessen (Wikimedia Commons), auf rund 0,2 m genau.
Nicht belegt und schlicht gehalten: Hofseite und Durchfahrt.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import UP, Rahmen, bogen, eck, fenster, fernscheibe, gelaender, leibung, st, umlauf, wand, zwischen  # noqa: E402
from lib import Netz, kasten_profil, schreibe, v  # noqa: E402
from zier import blatt, bossenbogen, kartusche, quaderung, ranke, text  # noqa: E402

NULL = np.array([2090.0, -1450.0])
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/stadtteile/pfunds_molkerei.glb")
A0, A1 = np.array([-5.08, 4.35]), np.array([22.69, -2.49])          # Straßenfront, West nach Ost
HINTEN = [(22.69, -2.49), (19.24, -15.74), (10.0, -13.46), (9.32, -16.17), (5.12, -15.11), (5.81, -12.42), (-2.89, -10.3), (-2.41, -8.36), (-8.07, -6.96), (-5.08, 4.35)]
UNTEN, GURT, GES, ATT = 1.0, 11.2, 18.6, 21.2
AB, BC, CD, DE = 5.55, 10.8, 17.8, 23.05
RIS = 0.14                                                          # Vorsprung der Risalite


def seg(xm, w, yk, yb, stich, n=8):
    return bogen(xm, w, yk, yb, hoch=stich, n=n)


class Haus:
    def __init__(self, stufe):
        self.n, self.s, self.z = Netz(), stufe, 0
        self.R, self.L = zwischen(A0, A1)

    def q(self, mat, x, y, t, b, h, d, f=st(0.4, 0.0), R=None, ohne=()):
        """Quader vor der Wand: Mitte x, Mitte y, t = Tiefe der Vorderseite (negativ: davor), Maße b, h, d"""
        R = R or self.R
        self.n.quader(mat, R.p(x, y, t + d / 2), (b, h, d), R.u, UP, f, ohne=ohne)

    def fen(self, R, o, t, tiefe=0.16, laib="Sandstein", senk=(0.5,), kampf=0.68, br=0.07, raum=0, rm=None, rb=None, ro=None):
        self.z += 1
        licht = (self.z * 37 % 101) / 101.0
        yt = max(y for _, y in o["oben"])
        if self.s < 2:
            leibung(self.n, laib, R, o, tiefe, st(0.4, 0.0, 0.75), t=t)
        fenster(self.n, R, o, t + (tiefe - 0.02 if self.s < 2 else -0.02), "Fensterweiss", "GlasHaus", senk, [o["yb"] + (yt - o["yb"]) * kampf] if kampf else (), br=br, spr=0.045, stufe=self.s, licht=licht, raum=raum, rm=rm, rb=rb, ro=ro)

    def gewaende(self, x, b, y0, y1, t, bank=True):
        """Sandsteinrahmen um ein Fenster"""
        if self.s == 2:
            return
        for s in (-1, 1):
            self.q("Sandstein", x + s * (b / 2 + 0.1), (y0 + y1) / 2, t - 0.07, 0.2, y1 - y0, 0.07, ohne=("-z",))
        self.q("Sandstein", x, y1 + 0.11, t - 0.08, b + 0.4, 0.22, 0.08, ohne=("-z",))
        if bank:
            self.q("Sandstein", x, y0 - 0.09, t - 0.12, b + 0.5, 0.18, 0.12, st(0.5, 0.0), ohne=("-z",))

    def giebel(self, x, b, y, t):
        """Dreieckgiebel auf Konsolen über einem Fenster"""
        n, R = self.n, self.R
        if self.s == 2:
            return
        w = b / 2 + 0.42
        self.q("Sandstein", x, y + 0.05, t - 0.3, 2 * w, 0.12, 0.3, st(0.5, 0.0), ohne=("-z",))
        v3 = [(x - w, y + 0.11), (x + w, y + 0.11), (x, y + 0.62)]
        n.vieleck("Sandstein", [R.p(a, h, t - 0.12) for a, h in v3], st(0.45, 0.0), None, R.a)
        for a, c in ((v3[0], v3[2]), (v3[2], v3[1])):
            n.stab("Sandstein", R.p(a[0], a[1], t - 0.15), R.p(c[0], c[1], t - 0.15), kasten_profil(0.3, 0.1), UP, farbe=st(0.5, 0.0))
        for s in (-1, 1):
            self.q("Sandstein", x + s * (b / 2 + 0.16), y - 0.14, t - 0.2, 0.16, 0.3, 0.2, ohne=("-z",))

    def verdachung(self, x, b, y, t, konsolen):
        if self.s == 2:
            return
        for h, d, a in ((0.12, 0.2, 0.0), (0.1, 0.34, 0.11), (0.06, 0.4, 0.19)):
            self.q("Sandstein", x, y + a + h / 2, t - d, b + d, h, d, st(0.5, 0.0), ohne=("-z",))
        for k in konsolen:
            self.q("Sandstein", x + k, y - 0.17, t - 0.2, 0.17, 0.34, 0.2, ohne=("-z",))

    # ---- Felder der Straßenseite ----
    def feld(self, x0, x1, t, mat, loecher, y0=GURT, y1=17.6, f=st(0.35, 1.0)):
        wand(self.n, mat, self.R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], loecher if self.s < 2 else [], f, t=t)

    def klinkerfeld(self, x0, x1, achsen, b, giebel):
        """Zwei Obergeschosse in Klinker mit Sandsteinrahmen, darüber der Fries mit Entlastungsbögen"""
        o2 = [eck(a - b / 2, a + b / 2, 15.3, 17.2) for a in achsen]
        o1 = [eck(a - b / 2, a + b / 2, 11.6, 13.65) for a in achsen]
        self.feld(x0, x1, 0.0, "Klinkerlachs", o1 + o2, y1=17.72)
        self.feld(x0, x1, -0.03, "Sandstein", [], 17.6, GES - 0.3, st(0.35, 0.0))
        for o in o1 + o2:
            self.fen(self.R, o, 0.0)
        for i, a in enumerate(achsen):
            self.gewaende(a, b, 15.3, 17.2, 0.0)
            self.gewaende(a, b, 11.6, 13.65, 0.0, bank=False)
            if i in giebel:
                self.giebel(a, b, 14.0, 0.0)
            else:
                self.verdachung(a, b + 0.3, 13.87, 0.0, ())
            self.entlastung(a, b, 0.0)
        if self.s < 2:                                                 # Sohlbankgesims des oberen Geschosses
            self.q("Sandstein", (x0 + x1) / 2, 15.12, -0.06, x1 - x0, 0.14, 0.06, ohne=("-z",))

    def entlastung(self, x, b, t):
        """Flacher Bogen aus Klinkern mit Schlussstein im Fries über dem Fenster"""
        if self.s == 2:
            return
        r, m = 1.25 * b, 17.52 - 1.02 * b
        w = np.linspace(-0.56, 0.56, 9)
        for a, c in zip(w[:-1], w[1:]):
            self.n.vieleck("Klinkerbogen", [self.R.p(x + np.sin(k) * q, m + np.cos(k) * q, t - 0.045) for k, q in ((a, r), (c, r), (c, r + 0.3), (a, r + 0.3))], st(0.4, 0.0), None, self.R.a)
        self.q("Sandstein", x, m + r + 0.17, t - 0.13, 0.2, 0.44, 0.13, ohne=("-z",))

    def risalit(self, x0, x1, tor):
        """Sandsteinrisalit: unten Tor oder Schaufenster, darüber der große Bogen mit dreiteiligem Fenster, zwei Obergeschosse, Attika"""
        n, R, t, m = self.n, self.R, -RIS, (x0 + x1) / 2
        ax = (m - 1.0, m + 1.0)
        b = 1.05
        o = [eck(a - b / 2, a + b / 2, y0, y1) for a in ax for y0, y1 in ((11.6, 13.65), (15.3, 17.2))]
        nah = self.s == 0
        grund, gf = ("Sandstein", st(0.55, 0.0, 0.6)) if nah else ("Quaderstein", st(0.4, 1.0))      # nah liegt die Quaderung als Netz davor
        self.feld(x0, x1, t, grund, o, y1=GES - 0.3, f=gf)
        if nah:
            for a, c in ((x0, m - 1.9), (m + 1.9, x1)):
                quaderung(n, "Sandstein", R, a, c, GURT + 0.05, GES - 0.42, t, schicht=0.47, lang=1.2, vor=0.055)
            for y0, y1 in ((13.97, 14.1), (17.52, GES - 0.42)):
                self.q("Sandstein", m, (y0 + y1) / 2, t - 0.03, 3.8, y1 - y0, 0.03, ohne=("-z",))
        for q in o:
            self.fen(R, q, t)
        if self.s < 2:
            for y0, y1 in ((11.45, 13.95), (15.0, 17.5)):              # glatte Rücklage um die Fensterpaare
                self.feld(m - 1.85, m + 1.85, t - 0.03, "Sandstein", [eck(a - b / 2, a + b / 2, *h) for a in ax for h in ((11.6, 13.65), (15.3, 17.2)) if y0 < h[0] < y1], y0, y1, st(0.35, 0.0))
            for a in ax:
                self.gewaende(a, b, 11.6, 13.65, t - 0.03, bank=False)
                self.gewaende(a, b, 15.3, 17.2, t - 0.03, bank=False)
                self.entlastung(a, b, t - 0.03)
            self.verdachung(m, 3.7, 14.15, t - 0.03, (-1.72, -0.2, 0.2, 1.72))
            self.q("Sandstein", m, 14.92, t - 0.1, 3.8, 0.16, 0.1, st(0.5, 0.0), ohne=("-z",))
        for x in (x0, x1):                                             # Wangen des Vorsprungs
            n.vieleck("Quaderstein", [R.p(x, UNTEN, 0), R.p(x, UNTEN, t), R.p(x, GES, t), R.p(x, GES, 0)][::1 if x == x0 else -1], st(0.4, 1.0))
        # Ladenzone: Bogen über beide Geschosse
        r, ym = 1.6, 8.25
        g = bogen(m, 2 * r, ym, 6.3, n=14 if self.s == 0 else 8)
        u = seg(m, 2.95, 4.9, UNTEN if tor else 2.95, 0.72, 10 if self.s == 0 else 5)
        wand(n, grund, R, [(x0, UNTEN), (x1, UNTEN)], [(x0, GURT - 0.9), (x1, GURT - 0.9)], [g, u] if self.s < 2 else [], gf, t=t)
        if nah:
            mitte = eck(m - 1.78, m + 1.78, UNTEN, 6.26)
            quaderung(n, "Sandstein", R, x0, x1, 1.95, GURT - 0.9, t, [dict(g, yb=6.0), mitte], schicht=0.46, lang=0.9, vor=0.07, fase=0.04, rand=0.0)
            for a, c in ((x0, m - 1.62), (m + 1.62, x1)):              # Sockel der Pfeiler
                self.q("Sandstein", (a + c) / 2, (UNTEN + 1.9) / 2, t - 0.12, c - a, 1.9 - UNTEN, 0.12, st(0.6, 0.0), ohne=("-z", "-y"))
                self.q("Sandstein", (a + c) / 2, 1.92, t - 0.09, c - a, 0.1, 0.09, st(0.5, 0.0), ohne=("-z",))
        if self.s == 2:
            fernscheibe(n, R, [(m + r, 6.9)] + g["oben"][::-1] + [(m - r, 6.9)], t - 0.02, "Fensterweiss", "GlasHaus", 0.45, (1, 0, 0.4, 1))
            return self.dunkel(m, 2.9, 2.1, 5.4, t - 0.02)
        leibung(n, "Sandstein", R, g, 0.42, st(0.45, 0.0, 0.7), t=t)
        self.bogenrahmen(m, r, ym, t)
        hell = "Fensterweiss"
        ti = t + 0.42
        kl = [bogen(m - 1.05, 0.84, 8.1, 7.1, n=8), bogen(m, 1.12, 8.95, 7.1, n=8), bogen(m + 1.05, 0.84, 8.1, 7.1, n=8)]
        oben = [(x, y) for x, y in g["oben"]]
        wand(n, hell, R, [(m - r, 6.3), (m + r, 6.3)], oben, kl, st(0.2, 0.0), t=ti)
        for q in kl:
            self.fen(R, q, ti, 0.1, hell, (), 0.45, 0.05, raum=2, rm=m, rb=2.4, ro=9.45)
        for k in range(3):                                             # Brüstungsfelder unter dem dreiteiligen Fenster
            self.q(hell, m + (k - 1) * 1.02, 6.72, ti - 0.05, 0.86, 0.56, 0.05, st(0.5, 0.0), ohne=("-z",))
        self.q("Sandstein", m, 6.17, t - 0.1, 3.3, 0.2, 0.5, st(0.5, 0.0))
        for k in range(17 if self.s == 0 else 0):                      # Zahnschnitt am Kämpferbalken
            self.q("Sandstein", m - 1.52 + k * 0.19, 6.02, t - 0.07, 0.1, 0.1, 0.07, ohne=("-z",))
        if nah:
            kartusche(n, "Sandstein", R, m, 5.68, t - 0.02, 0.62, 0.78, st(0.35, 0.0))
        else:
            self.q("Sandstein", m, 5.78, t - 0.2, 0.34, 0.5, 0.2, st(0.3, 0.0), ohne=("-z",))
        for s in (-1, 1):                                              # Blattwerk in den Zwickeln
            if nah:
                ranke(n, "Sandstein", R, m + s * 1.86, 9.80, t - 0.075, 0.33, -s, np.pi / 2 - s * 0.5, 1.15)
                ranke(n, "Sandstein", R, m + s * 1.02, 10.10, t - 0.075, 0.20, s, np.pi / 2 + s * 1.2, 1.1)
                for w, l, b in ((-0.75, 0.40, 0.24), (-0.3, 0.52, 0.28), (0.2, 0.56, 0.28), (0.75, 0.40, 0.24), (2.7, 0.5, 0.26), (3.3, 0.56, 0.28), (3.9, 0.4, 0.22)):
                    blatt(n, "Sandstein", R, m + s * 1.42, 9.94, t - 0.08, (w if s > 0 else np.pi - w), l, b, 0.08)
            self.q("Sandstein", m + s * 2.2, 3.05, t - 0.1, 0.8, 0.24, 0.1, st(0.5, 0.0), ohne=("-z",))       # Kämpfer der Pfeiler
        if tor:
            leibung(n, "Sandstein", R, u, 0.5, st(0.45, 0.0, 0.6), t=t, sohle=False)
            self.durchfahrt(u, t + 0.5)
            text_oben = "Café"
        else:
            self.schaufenster(u, t, 0.35, (0.5,), m)
            text_oben = "Restaurant"
            self.keller((m,), t)
        text(n, "Gusseisen", R, text_oben, m, 10.42, 0.46, t - 0.13, 0.07, 0.03, 0.02, breit=3.7, rand=nah)

    def bogenrahmen(self, m, r, ym, t):
        """Bogenquader mit Schlussstein"""
        w = np.linspace(0, np.pi, 12)
        if self.s == 0:
            bossenbogen(self.n, "Sandstein", self.R, m, ym, r, 0.5, t, 0.085, 13)
        for a, c in zip(w[:-1], w[1:]) if self.s else ():
            self.n.vieleck("Sandstein", [self.R.p(m + np.cos(k) * q, ym + np.sin(k) * q, t - 0.05) for k, q in ((a, r), (a, r + 0.42), (c, r + 0.42), (c, r))][::-1], st(0.35 + 0.1 * (int(a * 4) % 2), 0.0), None, self.R.a)
        self.q("Sandstein", m, ym + r + 0.24, t - 0.14, 0.5, 0.62, 0.14, st(0.3, 0.0), ohne=("-z",))

    def dunkel(self, x, b, y0, y1, t):
        fernscheibe(self.n, self.R, [(x - b / 2, y0), (x + b / 2, y0), (x + b / 2, y1), (x - b / 2, y1)], t, "Fensterweiss", "GlasHaus", 0.35, (1, 0, 0.9, 1))

    def durchfahrt(self, o, t):
        """Gewölbter Gang zum Hof, 6 m tief, hinten geschlossen"""
        n, R = self.n, self.R
        l = [(o["oben"][0][0], UNTEN)] + list(o["oben"]) + [(o["oben"][-1][0], UNTEN)]
        for (x0, y0), (x1, y1) in zip(l[:-1], l[1:]):
            n.vieleck("Putz", [R.p(x0, y0, t + 6), R.p(x1, y1, t + 6), R.p(x1, y1, t), R.p(x0, y0, t)], st(0.5, 0.0, 0.45))
        n.vieleck("Holzdunkel", [R.p(x, y, t + 6) for x, y in l[::-1]], st(0.5, 0.0, 0.35), None, R.a)
        n.vieleck("Stufe", [R.p(l[0][0], 2.12, t - 0.6), R.p(l[-1][0], 2.12, t - 0.6), R.p(l[-1][0], 2.12, t + 6), R.p(l[0][0], 2.12, t + 6)], st(0.6, 0.0, 0.5), None, UP)

    def schaufenster(self, o, t, tiefe, senk, m):
        self.fen(self.R, o, t, tiefe, "Sandstein", senk, 0.8, 0.09, raum=1, rm=m, rb=2.5, ro=5.75)

    def keller(self, achsen, t):
        """Kellerfenster mit Holzlamellen im Sockel"""
        for x in achsen if self.s == 0 else ():
            self.q("Fensterweiss", x, 1.98, t - 0.015, 0.92, 0.46, 0.03, st(0.5, 0.0), ohne=("-z",))
            for k in range(4):
                self.q("Reklameweiss", x, 1.82 + 0.105 * k, t - 0.035, 0.8, 0.07, 0.03, st(0.5, 0.0), ohne=("-z",))

    def schild(self, x, y, t):
        """Ovales Aushängeschild an schmiedeeisernem Arm, ohne Aufschrift"""
        n, R = self.n, self.R
        Q = Rahmen(R.p(x, 0, t), R.a)                                  # Ebene senkrecht zur Wand, x zählt von der Wand weg
        n.rohr("Gusseisen", [Q.p(0.0, y), Q.p(1.02, y)], 0.02, 6)
        self.q("Gusseisen", x, y - 0.25, t - 0.04, 0.09, 1.0, 0.04)
        if self.s == 0:
            for xm, ym, r, vz, w0 in ((0.30, y - 0.26, 0.24, 1, 0.4), (0.70, y - 0.17, 0.15, -1, 2.6), (0.30, y + 0.20, 0.17, -1, 5.6), (0.66, y + 0.14, 0.12, 1, 3.6)):
                n.zug("Gusseisen", [Q.p(xm + r * (1 - 0.13 * a) * np.cos(w0 + vz * a), ym + r * (1 - 0.13 * a) * np.sin(w0 + vz * a)) for a in np.linspace(0, 5.6, 15)], kasten_profil(0.022, 0.03), Q.a)
        w = np.linspace(0, 2 * np.pi, 21 if self.s == 0 else 11)[:-1]
        for r, d, mat in ((1.0, 0.025, "Gusseisen"), (0.86, 0.032, "Schildcreme"), (0.70, 0.036, "Gusseisen"), (0.66, 0.040, "Schildcreme")):
            for vz in (1, -1):
                n.vieleck(mat, [Q.p(0.72 + 0.25 * r * np.cos(a), y - 0.62 + 0.42 * r * np.sin(a), vz * d) for a in w][::-vz], st(0.4, 0.0), None, -Q.a * vz)

    def ladenfeld(self, x0, x1, teile, tueren):
        """Ladenfront über zwei Geschosse zwischen den Pfeilern: gusseiserne Säulen, weiße Brüstung, oben Fensterband. teile: Lage der Säulen"""
        n, R, a, b = self.n, self.R, x0 + 0.72, x1 - 0.72
        if x1 - x0 > 6.5:
            a, b = x0 + 0.12, x1 - 0.12
        o = eck(a, b, UNTEN, 9.8)
        nah = self.s == 0
        wand(n, "Sandstein" if nah else "Quaderstein", R, [(x0, UNTEN), (x1, UNTEN)], [(x0, GURT - 0.9), (x1, GURT - 0.9)], [o] if self.s < 2 else [], st(0.55, 0.0, 0.6) if nah else st(0.45, 1.0))
        for c, d in ((x0, a), (b, x1)) if nah and a - x0 > 0.3 else ():
            quaderung(n, "Sandstein", R, c, d, 1.95, GURT - 0.9, 0.0, schicht=0.46, lang=1.2, vor=0.06, fase=0.04)
            self.q("Sandstein", (c + d) / 2, (UNTEN + 1.9) / 2, -0.1, d - c, 1.9 - UNTEN, 0.1, st(0.6, 0.0), ohne=("-z", "-y"))
        rm, rb = (a + b) / 2, (b - a) / 2 + 0.4
        if self.s == 2:
            self.dunkel((a + b) / 2, b - a, 2.9, 5.8, -0.02)
            return self.dunkel((a + b) / 2, b - a, 7.1, 9.7, -0.02)
        ti = 0.3
        leibung(n, "Sandstein", R, o, ti, st(0.45, 0.0, 0.7), sohle=False)
        w, hell = b - a, "Fensterweiss"
        s = [a] + [a + w * k for k in teile] + [b]
        ein = [eck(p + 0.12, q - 0.12, 7.1, 9.7) for p, q in zip(s[:-1], s[1:])]
        lad = []
        for i, (p, q) in enumerate(zip(s[:-1], s[1:])):
            lad.append(eck(p + 0.12, q - 0.12, 2.15 if i in tueren else 2.95, 5.75))
        wand(n, hell, R, [(a, 5.95), (b, 5.95)], [(a, 9.8), (b, 9.8)], ein, st(0.2, 0.0), t=ti)
        wand(n, hell, R, [(a, 2.9), (b, 2.9)], [(a, 5.95), (b, 5.95)], [l if l["yb"] > 2.5 else dict(l, yb=2.9) for l in lad], st(0.2, 0.0), t=ti)
        wand(n, "Sandstein", R, [(a, UNTEN), (b, UNTEN)], [(a, 2.9), (b, 2.9)], [dict(l, oben=[(x, 2.9) for x, _ in l["oben"]]) for l in lad if l["yb"] < 2.5], st(0.5, 0.0), t=ti - 0.06)
        for q in ein:
            m = q["oben"][1][0] - q["oben"][0][0]
            self.fen(R, q, ti, 0.08, hell, [k / (2 if m < 1.6 else 3) for k in range(1, 2 if m < 1.6 else 3)], 0.7, 0.06, raum=2, rm=rm, rb=rb)
        for i, q in enumerate(lad):
            m = q["oben"][1][0] - q["oben"][0][0]
            if i in tueren:
                xm = (q["oben"][0][0] + q["oben"][1][0]) / 2
                self.q(hell, xm, 2.75, ti, m, 1.2, 0.08, st(0.4, 0.0), ohne=("-z",))
                self.q(hell, xm, 2.75, ti - 0.03, m * 0.62, 0.8, 0.03, st(0.6, 0.0), ohne=("-z",))
                xa, xb = q["oben"][0][0], q["oben"][1][0]
                leibung(n, hell, R, eck(xa, xb, 2.15, 5.75), 0.1, st(0.4, 0.0, 0.8), t=ti - 0.03, sohle=False)
                if nah:                                                # Ladentür: rundbogige Scheibe mit Schlussstein, darüber Oberlicht
                    wand(n, hell, R, [(xa, 3.3), (xb, 3.3)], [(xa, 5.75), (xb, 5.75)], [bogen(xm, m * 0.66, 4.3, 3.5), eck(xa + 0.08, xb - 0.08, 5.02, 5.68)], st(0.25, 0.0), t=ti + 0.04)
                    self.fen(R, bogen(xm, m * 0.66, 4.3, 3.5), ti + 0.04, 0.06, hell, (), 0, 0.03, raum=1, rm=rm, rb=rb, ro=5.75)
                    self.fen(R, eck(xa + 0.08, xb - 0.08, 5.02, 5.68), ti + 0.04, 0.06, hell, (), 0, 0.03, raum=1, rm=rm, rb=rb, ro=5.75)
                    bossenbogen(n, hell, R, xm, 4.3, m * 0.33, 0.07, ti + 0.04, 0.03, 9, f=st(0.4, 0.0))
                    self.q(hell, xm, 4.9, ti - 0.04, m, 0.08, 0.08, st(0.5, 0.0), ohne=("-z",))
                    self.q("Gusseisen", xm - m * 0.4, 3.32, ti - 0.02, 0.03, 0.14, 0.06, ohne=("-z",))
                else:
                    self.fen(R, eck(xa, xb, 3.35, 5.75), ti, 0.08, hell, (), 0.66, 0.1, raum=1, rm=rm, rb=rb, ro=5.75)
            else:
                self.fen(R, q, ti, 0.1, hell, [k / 3 for k in (1, 2)] if m > 2.5 else (0.5,) if m > 1.8 else (), 0.78, 0.07, raum=1, rm=rm, rb=rb)
                self.keller([(q["oben"][0][0] * (1 - e) + q["oben"][1][0] * e) for e in ((0.2, 0.8) if m > 2.2 else (0.5,))], ti - 0.06)
        k = max(4, int(w / 0.46))
        for i in range(k if self.s == 0 else 0):                       # Kassetten der Brüstung
            self.q(hell, a + w * (i + 0.5) / k, 6.55, ti - 0.04, w / k - 0.12, 0.66, 0.04, st(0.6, 0.0), ohne=("-z",))
        self.q("Gusseisen", (a + b) / 2, 5.98, ti - 0.16, w, 0.16, 0.16, ohne=("-z",))
        self.q("Gusseisen", (a + b) / 2, 7.02, ti - 0.1, w, 0.08, 0.1, ohne=("-z",))
        for x in s[1:-1]:                                              # Säulen
            for y0, y1, r in ((2.1, 5.9, 0.075), (6.05, 9.75, 0.065)):
                n.rohr("Gusseisen", [R.p(x, y0, ti - 0.12), R.p(x, y1, ti - 0.12)], r, 8 if self.s == 0 else 5, enden=False)
                for y, d in ((y0 + 0.2, 0.24), (y1 - 0.12, 0.26), (y1 - 0.5, 0.2)):
                    self.q("Gusseisen", x, y, ti - 0.12 - d / 2, d, 0.14, d)
        self.q(hell, (a + b) / 2, 10.02, -0.16, w + 0.3, 0.46, 0.2, st(0.3, 0.0), ohne=("-z",))
        for i in range(int((w + 0.2) / 0.085) if nah else 0):          # Kanneluren des Gebälks
            self.q(hell, a - 0.08 + 0.085 * (i + 0.5), 10.02, -0.178, 0.045, 0.34, 0.018, st(0.35, 0.0), ohne=("-z",))
        for y, d in ((9.78, 0.2), (10.28, 0.24)):
            self.q(hell, (a + b) / 2, y, -d, w + 0.36, 0.07, d, st(0.5, 0.0), ohne=("-z",))

    def volant(self, x0, x1, y, t, hoch=0.24):
        """Herabhängender Stoffstreifen mit Bogenkante"""
        n, R = self.n, self.R
        k = max(1, int(round((x1 - x0) / 0.26))) if self.s == 0 else 1
        for i in range(k):
            a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
            u = [(a + (b - a) * e, y - hoch * (0.72 + 0.28 * np.sin(np.pi * e))) for e in np.linspace(0, 1, 6 if k > 1 else 2)]
            q = [R.p(c, d, t) for c, d in u + [(b, y), (a, y)]]
            n.vieleck("Markise", q, st(0.35, 0.0), None, R.a)
            n.vieleck("Markise", q[::-1], st(0.35, 0.0), None, -R.a)

    def markise(self, x0, x1, weit=1.55):
        n, R = self.n, self.R
        o, u = (6.05, 0.05), (6.05 - weit * 0.58, -weit)
        for d in (1, -1):
            n.vieleck("Markise", [R.p(x0, u[0], u[1]), R.p(x1, u[0], u[1]), R.p(x1, o[0], o[1]), R.p(x0, o[0], o[1])][::d], st(0.3, 0.0))
        self.volant(x0, x1, u[0], u[1])
        if self.s == 0:
            n.rohr("Rinne", [R.p(x0, u[0], u[1] + 0.02), R.p(x1, u[0], u[1] + 0.02)], 0.022, 6)
            for x in (x0 + 0.12, x1 - 0.12) if weit > 1 else ():       # Gelenkarme
                n.rohr("Rinne", [R.p(x, 5.3, 0.0), R.p(x, 5.2, -0.8), R.p(x, u[0] - 0.02, u[1] + 0.04)], 0.018, 5)

    # ---- Gesimse, Dach ----
    def gesimse(self):
        n, P = self.n, lambda x, t: self.R.p(x, 0, t)[[0, 2]]
        t = -RIS
        l = [P(0, 0), P(AB, 0), P(AB, t), P(BC, t), P(BC, 0), P(CD, 0), P(CD, t), P(DE, t), P(DE, 0), P(self.L, 0)]
        umlauf(n, "Sandstein", l, [(0.0, GURT - 0.9), (0.06, GURT - 0.88), (0.06, GURT - 0.3), (0.16, GURT - 0.24), (0.34, GURT - 0.12), (0.34, GURT - 0.02), (0.0, GURT + 0.04)], st(0.4, 0.0), offen=True)
        umlauf(n, "Sandstein", l, [(0.0, GES - 0.42), (0.1, GES - 0.38), (0.16, GES - 0.24), (0.56, GES - 0.14), (0.6, GES)], st(0.45, 0.0), offen=True)
        umlauf(n, "Rinne", l, [(0.6, GES - 0.02), (0.7, GES + 0.02), (0.7, GES + 0.16), (0.3, GES + 0.18)], st(0.5, 0.0), offen=True)
        for i in range(int(self.L / 0.62) if self.s == 0 else 0):      # Konsolen unter der Traufe
            x = 0.31 + i * 0.62
            r = AB < x < BC or CD < x < DE
            self.q("Sandstein", x, GES - 0.34, -(RIS if r else 0) - 0.42, 0.16, 0.24, 0.42, ohne=("-z",))
        for x in (0.08, AB - 0.12, BC + 0.12, CD - 0.12, DE + 0.12, self.L - 0.08) if self.s < 2 else ():
            n.rohr("Rinne", [self.R.p(x, 2.1, -0.12), self.R.p(x, GES - 0.4, -0.12)], 0.055, 6, enden=False)

    def dach(self):
        """Mansarddach: steile Schieferfläche bis 21,5 m, flacher Oberteil zum First, hinten ebenso"""
        n, R, L = self.n, self.R, self.L
        prof = [(-0.3, GES + 0.16), (1.25, 21.5), (1.45, 21.62), (6.7, 24.1), (11.6, 21.7), (12.4, 18.4)]
        for (t0, y0), (t1, y1) in zip(prof[:-1], prof[1:]):
            n.vieleck("Schiefer", [R.p(0, y0, t0), R.p(L, y0, t0), R.p(L, y1, t1), R.p(0, y1, t1)], st(0.4, 1.0))
        for x, d in ((0, 1), (L, -1)):                                 # Brandwände
            n.vieleck("Putz", [R.p(x, y, t) for t, y in [(-0.3, 15.0)] + prof + [(12.4, 15.0)]][::d], st(0.5, 0.0))
        for xm, k, w in ((1.62, 1, 1.35), (4.3, 1, 1.35), (12.5, 2, 2.35), (16.1, 2, 2.35), (L - 4.3, 1, 1.35), (L - 1.62, 1, 1.35)):
            self.gaube(xm, w, k)
        for a, b in ((AB, BC), (CD, DE)):
            self.attika(a, b)
        for x in (3.0, 14.3, L - 3.0):                                 # Schornsteine: Lage aus dem DOM1 nicht ablesbar, übliche Stellung am First
            if self.s < 2 and x == 14.3:
                n.quader("Klinkerlachs", R.p(x, 24.2, 7.4), (0.9, 1.6, 0.6), R.u, UP, st(0.6, 1.0), ohne=("-y",))

    def gaube(self, xm, w, k):
        n, R, t, y0, y1 = self.n, self.R, -0.02, GES + 0.2, 20.95
        x0, x1 = xm - w / 2, xm + w / 2
        b = 0.86 if k == 1 else 0.82
        o = [eck(c - b / 2, c + b / 2, 19.15, 20.6) for c in ([xm] if k == 1 else [xm - 0.52, xm + 0.52])]
        wand(n, "Sandstein", R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], o if self.s < 2 else [], st(0.4, 0.0), t=t)
        for q in o:
            self.fen(R, q, t, 0.1)
        for x, d in ((x0, 1), (x1, -1)):
            n.vieleck("Schiefer", [R.p(x, y0, 1.4), R.p(x, y0, t), R.p(x, y1, t), R.p(x, y1, 1.4)][::d], st(0.45, 1.0))
        self.q("Sandstein", xm, y1 + 0.06, t - 0.2, w + 0.36, 0.14, 0.2, st(0.5, 0.0), ohne=("-z",))
        n.vieleck("Blech", [R.p(x0 - 0.18, y1 + 0.13, t - 0.22), R.p(x1 + 0.18, y1 + 0.13, t - 0.22), R.p(x1 + 0.18, y1 + 0.5, 1.4), R.p(x0 - 0.18, y1 + 0.5, 1.4)], st(0.45, 0.0))

    def attika(self, x0, x1):
        """Attikageschoss über dem Risalit mit begehbarer Terrasse, dahinter der Austritt"""
        n, R, t, m = self.n, self.R, -0.02, (x0 + x1) / 2
        a, b, y0 = x0 + 0.2, x1 - 0.2, GES + 0.1
        o = [eck(c - 0.5, c + 0.5, 19.35, 20.65) for c in (m - 1.0, m + 1.0)]
        wand(n, "Sandstein", R, [(a, y0), (b, y0)], [(a, ATT - 0.2), (b, ATT - 0.2)], o if self.s < 2 else [], st(0.4, 0.0), t=t)
        for q in o:
            self.fen(R, q, t, 0.14)
        for x, d in ((a, 1), (b, -1)):
            n.vieleck("Sandstein", [R.p(x, y0, 2.4), R.p(x, y0, t), R.p(x, ATT - 0.2, t), R.p(x, ATT - 0.2, 2.4)][::d], st(0.45, 0.0))
        for q, d in ((-0.1, 0.1), (0.0, 0.2), (0.1, 0.12)):
            self.q("Sandstein", m, ATT - 0.1 + q, t - d, b - a + 2 * d, 0.1, d + 0.1, st(0.5, 0.0))
        n.vieleck("Blech", [R.p(a - 0.1, ATT + 0.02, t - 0.15), R.p(b + 0.1, ATT + 0.02, t - 0.15), R.p(b + 0.1, ATT + 0.02, 2.5), R.p(a - 0.1, ATT + 0.02, 2.5)], st(0.5, 0.0), None, UP)
        if self.s < 2:
            for x in (a + 0.36, b - 0.36):                             # reich verzierte Eckstreifen, als gestufte Felder angedeutet
                self.q("Sandstein", x, 20.0, t - 0.1, 0.5, 1.75, 0.1, st(0.4, 0.0), ohne=("-z",))
                for k in range(4 if self.s == 0 else 0):              # Rankenfüllung
                    vz = 1 if k % 2 else -1
                    ranke(n, "Sandstein", R, x + vz * 0.02, 19.33 + k * 0.42, t - 0.09, 0.19, vz, -np.pi / 2, 1.1)
                    for w in (0.5, 2.6):
                        blatt(n, "Sandstein", R, x, 19.52 + k * 0.42, t - 0.10, w, 0.2, 0.12, 0.05)
            for x in (m - 0.36, m + 0.36, m - 1.64, m + 1.64):
                self.q("Sandstein", x, 20.0, t - 0.06, 0.16, 1.5, 0.06, ohne=("-z",))
            gelaender(n, "Rinne", [R.p(a, ATT, 2.3), R.p(a, ATT, 0.2), R.p(b, ATT, 0.2), R.p(b, ATT, 2.3)], 1.05, 1.7, 0.13, self.s, r=0.018)
        # Austritt: flacher Aufbau zwischen Terrasse und Dachfläche, Oberkante 23,1 m nach dem DOM1
        self.n.quader("Schiefer", R.p(m, 22.2, 3.6), (b - a - 0.6, 1.8, 2.6), R.u, UP, st(0.5, 1.0), ohne=("-y", "-z"))
        if self.s < 2:
            o = eck(m - 1.1, m + 1.1, 21.3, 22.85)
            self.fen(R, o, 2.28, 0.02, "Schiefer", (0.33, 0.67), 0)

    # ---- Hof- und Seitenwände: schlicht verputzt ----
    def hof(self):
        ring = [np.array(p) for p in HINTEN]
        for i, (p, q) in enumerate(zip(ring[:-1], ring[1:])):
            R, l = zwischen(p, q)
            innen = i in (0, len(ring) - 2)                            # Brandwände zu den Nachbarn
            hoch = 18.4 if i not in (2, 3, 4) else 16.6
            k = 0 if innen or l < 2.5 else int(l // 2.4)
            o = [eck(l * (j + 0.5) / k - 0.5, l * (j + 0.5) / k + 0.5, y, y + 1.8) for j in range(k) for y in (3.4, 7.6, 11.6, 15.0) if y + 2 < hoch]
            wand(self.n, "Putz", R, [(0, UNTEN), (l, UNTEN)], [(0, hoch), (l, hoch)], o if self.s < 2 else [], st(0.45, 0.0))
            for w in o:
                self.fen(R, w, 0.0, 0.14, "Putz")
        for r, y in ((((10.0, -13.46), (9.32, -16.17), (5.12, -15.11), (5.81, -12.42)), 16.6),):
            self.n.vieleck("Blech", [v(x, y, z) for x, z in r], st(0.5, 0.0), None, UP)
        R, l = zwischen(np.array([10.0, -13.46]), np.array([5.81, -12.42]))   # Hauswand über dem niedrigeren Treppenhaus
        wand(self.n, "Putz", R, [(0, 16.5), (l, 16.5)], [(0, 18.4), (l, 18.4)], [], st(0.45, 0.0))
        t = [HINTEN[-1]] + [HINTEN[i] for i in (0, 1, 2, 5, 6, 7, 8)]
        self.n.vieleck("Blech", [v(x, 18.4, z) for x, z in t], st(0.6, 0.0), None, UP)

    def alles(self):
        A = (1.62, 4.3)
        self.klinkerfeld(0, AB, A, 1.15, (0, 1))
        self.klinkerfeld(BC, CD, (11.65, 13.45, 15.15, 16.95), 1.0, (1, 2))
        self.klinkerfeld(DE, self.L, tuple(self.L - a for a in A[::-1]), 1.15, (0, 1))
        self.risalit(AB, BC, True)
        self.risalit(CD, DE, False)
        self.ladenfeld(0, AB, (0.40, 0.64), (1,))
        self.ladenfeld(BC, CD, (0.16, 0.36, 0.64, 0.84), (0, 4))
        self.ladenfeld(DE, self.L, (0.36, 0.60), (1,))
        if self.s < 2:
            self.markise(0.7, AB + 0.1)
            self.markise(BC + 0.15, CD - 0.15, 0.42)
            for x, d in ((BC - 0.42, RIS), (DE - 0.42, RIS)):
                self.schild(x, 5.55, -d - 0.07)
            text(self.n, "Gusseisen", self.R, "Molkerei", (BC + CD) / 2, 10.42, 0.46, -0.13, 0.07, 0.03, 0.02, breit=4.2, rand=self.s == 0)
        self.gesimse()
        self.dach()
        self.hof()
        return self.n


def kollision():
    n, f = Netz(), (1, 1, 1, 1)
    r = [v(x, 0, z) for x, z in HINTEN]
    for p, q in zip(r[:-1], r[1:]):
        n.vieleck("Kollision", [p + UP * UNTEN, q + UP * UNTEN, q + UP * 18.4, p + UP * 18.4], f)
    a, b = r[-1], r[0]
    n.vieleck("Kollision", [a + UP * UNTEN, b + UP * UNTEN, b + UP * 21, a + UP * 21], f)
    R, L = zwischen(A0, A1)
    for (t0, y0), (t1, y1) in (((0, 21), (6.7, 24.1)), ((6.7, 24.1), (12.4, 18.4))):
        n.vieleck("Kollision", [R.p(0, y0, t0), R.p(L, y0, t0), R.p(L, y1, t1), R.p(0, y1, t1)], f)
    return n


if __name__ == "__main__":
    k = {"pf_" + n: Haus(i).alles() for i, n in enumerate(("nah", "mittel", "fern"))}
    k["pf_kollision"] = kollision()
    schreibe(ZIEL, k)
