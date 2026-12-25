"""Eigene Modelle für die Neubauten Grumbacher Straße 22 bis 25 und Burgkstraße 10 (alle nach 2018 gebaut). Aufruf über haeuser.py.

Belegt durch die Orthophotos der Landeshauptstadt Dresden 2021 und 2025/26 (nur angesehen, Fronten mit der Bildneigung entzerrt): Umriss des
Baukörpers, Wand- und Dachfarbe, Lage und Zahl der Gauben, Balkone und Fensterachsen der Südfronten. Höhen aus dem DOM1, Geschosshöhe daraus.
ANNAHME ist alles, was von oben nicht zu sehen ist: Fenster der übrigen Seiten, Tiefe der Loggien, Hauseingänge, Fensterteilung.

Hauskoordinaten: x läuft auf der Südfront nach Osten, y von ihr nach Norden ins Haus, Höhen ab dem Hausfuß (ref der Karte).
"""
import math

import numpy as np
from shapely.geometry import Polygon

from haus import UP, Haus, Rahmen, eck, flaeche, kiste, leibung, scheibe, st, tuer, v, wand

F = st(0.12, 0.0)


class Neubau(Haus):
    rahmenstoff = "Fensterweiss"

    def koerper(self, sw, so, tief, hoch):
        """Rechteckiger Baukörper: Südwest- und Südostecke in Spielkoordinaten, Tiefe nach Norden, Oberkante"""
        a, b = np.asarray(sw, float), np.asarray(so, float)
        self.u = (b - a) / math.dist(a, b)
        self.n = np.array([self.u[1], -self.u[0]])
        self.L, self.D, self.a0, self.traufe = math.dist(a, b), tief, a, hoch
        self.umriss = Polygon([self.ort_(x, y) for x, y in ((0, 0), (self.L, 0), (self.L, tief), (0, tief))])
        self.R = {"S": self.rahmen((0, 0), (self.L, 0)), "O": self.rahmen((self.L, 0), (self.L, tief)), "N": self.rahmen((self.L, tief), (0, tief)), "W": self.rahmen((0, tief), (0, 0))}

    def ort_(self, x, y):
        return tuple(self.a0 + self.u * x + self.n * y)

    def rahmen(self, p, q):
        a, b = np.asarray(self.ort_(*p)), np.asarray(self.ort_(*q))
        return Rahmen(self.lokal(a), b - a)

    def q3(self, x, y, h):
        p = self.lokal(self.ort_(x, y))
        return v(p[0], h, p[1])

    def mauer(self, s, p, q, stoff, oben, fenster=(), unten=None, tueren=()):
        """Wand von p nach q (Hauskoordinaten, von außen links nach rechts). fenster: (Mitte, Breite, Unterkante, Oberkante, Teilung)"""
        n, R, L = self.netze[s], self.rahmen(p, q), math.dist(p, q)
        fuss = self.grund(self.ort_(*p), self.ort_(*q)) - 0.5 if unten is None else unten
        lo = [eck(x - b / 2, x + b / 2, y0, y1) for x, b, y0, y1, _ in fenster]
        to = [eck(x - b / 2, x + b / 2, y0, y1) for x, b, y0, y1 in tueren]
        wand(n, stoff, R, [(0, fuss), (L, fuss)], [(0, oben), (L, oben)], lo + to, F)
        for o, (x, b, y0, y1, art) in zip(lo, fenster):
            if s < 2:
                leibung(n, stoff, R, o, 0.16, F)
                if y0 > fuss + 1.2 and art != "tuer":
                    kiste(n, "Attika", R, x - b / 2 - 0.04, x + b / 2 + 0.04, y0 - 0.04, y0, -0.05, 0.0, F)
            scheibe(n, R, o, s, self.rahmenstoff, (x, y0, p[0], p[1]), "einfach" if b < 1.05 else "zwei", 0, 0.16 if s < 2 else -0.004)
        for o in to:
            if s < 2:
                leibung(n, stoff, R, o, 0.3, F, sohle=False)
            tuer(n, R, o, s, "Ladengrau", 0.3 if s < 2 else -0.004)

    def quader(self, s, stoff, x0, x1, y0, y1, h0, h1):
        """Geschlossener Quader in Hauskoordinaten"""
        c = self.q3((x0 + x1) / 2, (y0 + y1) / 2, (h0 + h1) / 2)
        self.netze[s].quader(stoff, c, (x1 - x0, h1 - h0, y1 - y0), self.R["S"].u, UP, F)

    def dachflaeche(self, s, stoff, x0, x1, y0, y1, h, loch=()):
        """Waagerechte Fläche mit rechteckigen Ausschnitten"""
        xs = sorted({x0, x1, *[w for l in loch for w in l[:2]]})
        ys = sorted({y0, y1, *[w for l in loch for w in l[2:4]]})
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                if any(l[0] < (a + b) / 2 < l[1] and l[2] < (c + d) / 2 < l[3] for l in loch):
                    continue
                q = [self.q3(*w, h) for w in ((a, c), (b, c), (b, d), (a, d))]
                flaeche(self.netze[s], stoff, q, F, UP)
                if s == 0:
                    flaeche(self.kollision, "Putz", q, st(), UP)

    def attika(self, s, stoff, h0, h1, dick=0.35, vor=0.0, rand=0.0):
        a, b, c, d = rand - vor, self.L - rand + vor, rand - vor, self.D - rand + vor
        for w in ((a, b, c, c + dick), (a, b, d - dick, d), (a, a + dick, c + dick, d - dick), (b - dick, b, c + dick, d - dick)):
            self.quader(s, stoff, *w, h0, h1)

    def balkone(self, s, x0, x1, y0, y1, hoehen, stoff, seiten="S", hoch=0.98, platte="Attika"):
        """Platten in den genannten Höhen, geschlossene Brüstung an den genannten Seiten"""
        for h in hoehen:
            self.quader(s, platte, x0, x1, y0, y1, h - 0.2, h)
            for w in seiten:
                b = {"S": (x0, x1, y0, y0 + 0.07), "N": (x0, x1, y1 - 0.07, y1), "W": (x0, x0 + 0.07, y0, y1), "O": (x1 - 0.07, x1, y0, y1)}[w]
                self.quader(s, stoff, *b, h, h + hoch)

    def bauen(self):
        for s in range(3):
            self.a["bau"](self, s)
        ring = [np.asarray(self.lokal(p)) for p in list(self.umriss.exterior.coords)[:4]]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            self.kollision.vieleck("Putz", [v(p[0], -2.5, p[1]), v(q[0], -2.5, q[1]), v(q[0], self.traufe, q[1]), v(p[0], self.traufe, p[1])], doppelt=True)
        return {"haus_nah": self.netze[0], "haus_mittel": self.netze[1], "haus_fern": self.netze[2], "haus_kollision": self.kollision}


def raster(L, b, y0, zahl, hoch, geschosse, br=0.85, fh=1.5, ohne=()):
    """Gleichmäßige Fensterachsen: [(Mitte, Breite, Unterkante, Oberkante, Teilung)]"""
    return [(L * (i + 0.5) / zahl, b, y0 + g * hoch + br, y0 + g * hoch + br + fh, "zwei") for i in range(zahl) for g in geschosse if (i, g) not in ohne]


def flachbau(h, sw, so, tief, T):
    """Grumbacher Straße 22 und 24: fünf Geschosse, weiß, Kiesdach. Südfront mit drei Achsen, rechts Loggia unter dem Dach, links Balkone vor der Westwand"""
    h.koerper(sw, so, tief, T)
    G, y0, W, xl, tl = 2.86, 0.45, "Putzweiss", 9.75, 2.4
    hoehen = [y0 + G * g for g in range(1, 5)]

    def bau(h, s):
        L, D, o = h.L, h.D, T - 0.5
        h.mauer(s, (0, 0), (xl, 0), W, o, [(x, 1.35, y0 + G * g + 0.85, y0 + G * g + 2.3, "zwei") for x in (2.35, 5.1, 7.85) for g in range(5)])
        h.mauer(s, (xl, 0), (xl, tl), W, o)
        h.mauer(s, (xl, tl), (L, tl), W, o, [((L - xl) / 2, 2.2, y0 + G * g + 0.05, y0 + G * g + 2.3, "tuer") for g in range(5)])
        h.mauer(s, (L, tl), (L, D), W, o, raster(D - tl, 1.35, y0, 5, G, range(5), ohne=((2, 0),)), tueren=[((D - tl) / 2, 1.15, y0, y0 + 2.2)])
        h.mauer(s, (L, D), (0, D), W, o, raster(L, 1.35, y0, 4, G, range(5)))
        west = [q for q in raster(D, 1.35, y0, 6, G, range(5)) if q[0] < D - 4.4] + [(D - 2.0, 2.2, y0 + G * g + 0.05, y0 + G * g + 2.3, "tuer") for g in range(5)]
        h.mauer(s, (0, D), (0, 0), W, o, west)
        h.balkone(s, xl, L, 0.0, tl, hoehen, "Bretterhell", "SO")
        h.quader(s, "Putzweiss", L - 0.24, L, 0.0, 0.24, h.grund(sw, so) - 0.5, o)
        h.balkone(s, -2.0, 0.0, 0.1, 3.9, hoehen, "Bretterhell", "SWN")
        h.dachflaeche(s, "Attika", 0.0, L, 0.0, D, o - 0.02)
        flaeche(h.netze[s], W, [h.q3(*w, o) for w in ((xl, 0), (L, 0), (L, tl), (xl, tl))], F, -UP)
        h.attika(s, "Attika", o - 0.22, o, 0.3, 0.22)
        h.attika(s, "Attika", o, T, 0.42)
        h.dachflaeche(s, "Kiesbraun", 0.42, L - 0.42, 0.42, D - 0.42, T - 0.2)
        x, y = L * 0.57, D * 0.47
        h.quader(s, "Attika", x - 1.45, x + 1.45, y - 1.5, y + 1.5, T - 0.25, T + 0.85)
        h.quader(s, "Attika", x - 2.4, x - 1.1, y + 1.6, y + 2.9, T - 0.25, T + 0.35)
    return dict(bau=bau)


def gruendach(h, sw, so, tief, T):
    """Grumbacher Straße 23 und 25: vier weiße Geschosse, darüber ein ringsum steiles Dachgeschoss in Hellgrün mit Flachdach. Gartenseite mit Loggien beiderseits der Mitte"""
    h.koerper(sw, so, tief, T)
    G, y0, W, K, tl, innen, hoch = 2.86, 0.45, "Putzweiss", "Blechgruen", 1.9, 1.8, 2.9
    L, D = h.L, tief
    wange, xa, xb = 0.55, 4.65, L - 4.65
    neig = hoch / innen
    # Gauben: Seite -> Mitten längs der Seite (von außen links nach rechts), Breite. Im Bild gezählt und gemessen
    gauben = {"W": ([4.2, 8.5, 11.5, 14.4], 2.1), "O": ([D - 14.5, D - 11.4, D - 8.3, D - 4.0], 2.1), "N": ([L - 9.8, L - 6.6, L - 3.4], 1.8), "S": ([3.1, L - 3.4], 1.8)}
    x0, x1 = L / 2 - 1.8, L / 2 + 1.8             # Dachterrasse über der Mitte der Gartenseite

    def bau(h, s):
        n = h.netze[s]
        h.mauer(s, (xa, 0), (xb, 0), W, T, [((xb - xa) / 2, 1.2, y0 + G * g + 0.85, y0 + G * g + 2.3, "zwei") for g in range(4)])
        for a, b in ((wange, xa), (xb, L - wange)):
            h.mauer(s, (a, 0), (a, tl), W, T)
            h.mauer(s, (a, tl), (b, tl), W, T, [((b - a) / 2, 2.4, y0 + G * g + 0.05, y0 + G * g + 2.3, "tuer") for g in range(4)])
            h.mauer(s, (b, tl), (b, 0), W, T)
            h.balkone(s, a, b, 0.04, tl, [y0 + G * g for g in range(1, 4)], "Bruestungsgrau", "S")
            flaeche(n, W, [h.q3(*w, T - 0.03) for w in ((a, 0), (b, 0), (b, tl), (a, tl))], F, -UP)
        h.mauer(s, (0, 0), (wange, 0), W, T)
        h.mauer(s, (L - wange, 0), (L, 0), W, T)
        for seite, p, q in (("O", (L, 0), (L, D)), ("W", (0, D), (0, 0))):
            h.mauer(s, p, q, W, T, [(x, 1.35, y0 + G * g + 0.85, y0 + G * g + 2.3, "zwei") for x in gauben[seite][0] for g in range(4)])
        mitte = gauben["N"][0][1]
        h.mauer(s, (L, D), (0, D), W, T, [(x, 1.35, y0 + G * g + 0.85, y0 + G * g + 2.3, "zwei") for x in (1.5, *gauben["N"][0]) for g in range(4) if (x, g) != (mitte, 0)], tueren=[(mitte, 1.15, y0, y0 + 2.2)])
        # Steile Dachflächen, im Süden mit dem Einschnitt der Dachterrasse
        for seite in "SONW":
            R, B = h.R[seite], L if seite in "SN" else D
            m = R.a * neig + UP
            hang = lambda x, y, R=R: R.p(x, T + y, y / neig)
            if seite != "S":
                P = [hang(0, 0), hang(B, 0), hang(B - innen, hoch), hang(innen, hoch)]
                flaeche(n, K, P, F, m)
                if s == 0:
                    flaeche(h.kollision, "Putz", P, st(), m)
            else:
                u, o = 0.78, 2.35
                for P in ([(0, 0), (x0, 0), (x0, hoch), (innen, hoch)], [(x1, 0), (B, 0), (B - innen, hoch), (x1, hoch)], [(x0, 0), (x1, 0), (x1, u), (x0, u)], [(x0, o), (x1, o), (x1, hoch), (x0, hoch)]):
                    flaeche(n, K, [hang(*w) for w in P], F, m)
                tu, to = u / neig, o / neig
                hinten = innen + 0.5
                flaeche(n, "Dachbahn", [h.q3(*w, T + 0.05) for w in ((x0, tu - 0.3), (x1, tu - 0.3), (x1, hinten), (x0, hinten))], F, UP)
                flaeche(n, K, [R.p(x0, T + 0.05, tu - 0.3), R.p(x1, T + 0.05, tu - 0.3), R.p(x1, T + u, tu), R.p(x0, T + u, tu)], F, -R.a)
                for x, vz in ((x0, 1), (x1, -1)):
                    flaeche(n, "Attika", [R.p(x, T + 0.05, tu - 0.3), R.p(x, T + 0.05, hinten), R.p(x, T + o, hinten), R.p(x, T + o, to), R.p(x, T + u, tu)], F, R.u * vz)
                flaeche(n, "Attika", [R.p(x0, T + o, to), R.p(x1, T + o, to), R.p(x1, T + o, hinten), R.p(x0, T + o, hinten)], F, -UP)
                h.mauer(s, (x0, hinten), (x1, hinten), W, T + o, [(1.8, 2.6, T + 0.1, T + 2.2, "tuer")], unten=T + 0.05)
            for x in gauben[seite][0]:
                b, t0, oben = gauben[seite][1], 0.35, 2.2
                yu, r = t0 * neig, b / 2
                f = eck(x - r + 0.22, x + r - 0.22, T + 0.85, T + 2.02)
                wand(n, "Attika", R, [(x - r, T + yu), (x + r, T + yu)], [(x - r, T + oben), (x + r, T + oben)], [f], F, t0)
                if s < 2:
                    leibung(n, "Attika", R, f, 0.12, F, t0)
                scheibe(n, R, f, s, "Fensterweiss", (x, T, b), "zwei", 0, t0 + (0.12 if s < 2 else -0.004))
                for vz in (-1, 1):
                    flaeche(n, K, [R.p(x + vz * r, T + yu, t0), R.p(x + vz * r, T + oben, oben / neig), R.p(x + vz * r, T + oben, t0)], F, R.u * vz)
                kiste(n, "Blechgrau", R, x - r - 0.08, x + r + 0.08, T + oben, T + oben + 0.13, t0 - 0.15, (oben + 0.13) / neig, F)
        if s < 2:
            h.attika(s, "Blechgrau", T - 0.12, T + 0.04, 0.12, 0.1)
        h.attika(s, "Attika", T + hoch - 0.2, T + hoch + 0.25, 0.42, 0.0, innen)
        h.dachflaeche(s, "Kiesbraun", innen + 0.4, L - innen - 0.4, innen + 0.4, D - innen - 0.4, T + hoch)
        x, y = L * 0.56, D * 0.50
        h.quader(s, "Blechgrau", x - 1.4, x + 1.4, y - 1.5, y + 1.5, T + hoch - 0.05, T + hoch + 1.0)
        h.quader(s, "Attika", x - 2.2, x - 0.9, y + 1.7, y + 3.4, T + hoch - 0.05, T + hoch + 0.4)
    return dict(bau=bau)


def neu22(h):
    """Grumbacher Straße 22 (Neubau nach 2021). Orthophoto 2025/26: weiße Wände, Brüstungen in Holzton, Kiesdach"""
    return flachbau(h, (-2367.2, 332.8), (-2353.3, 329.4), 17.6, 15.25)


def neu24(h):
    """Grumbacher Straße 24 (Neubau nach 2021), Bauart wie Nr. 22"""
    return flachbau(h, (-2390.9, 339.2), (-2377.0, 335.8), 17.2, 14.9)


def neu23(h):
    """Grumbacher Straße 23 (im Bau 2021). Orthophoto 2025/26: weiße Wände, grünes Steildach, elf Gauben und eine Dachterrasse"""
    return gruendach(h, (-2358.7, 371.0), (-2344.7, 367.8), 17.8, 12.35)


def neu25(h):
    """Grumbacher Straße 25 (im Bau 2021), Bauart wie Nr. 23"""
    return gruendach(h, (-2381.3, 375.4), (-2367.3, 372.0), 17.2, 11.95)


def burgk10(h):
    """Burgkstraße 10 (Neubau nach 2021). Orthophoto 2025/26: grauer Körper, weißes Feld auf der Südfront, links davon Loggien, rotbraunes Substratdach mit zwei Dachterrassen, Balkone nach Osten"""
    T = 15.25
    h.koerper((-2259.8, 503.4), (-2245.9, 500.3), 20.3, T)
    G, y0, W, xf, tl, oben = 2.92, 0.35, "Putzgrau", 4.55, 1.8, 12.05
    L, D = h.L, h.D

    def bau(h, s):
        o = T - 0.45
        fen = lambda xs, gs, b=1.3: [(x, b, y0 + G * g + 0.85, y0 + G * g + 2.35, "zwei") for x in xs for g in gs]
        h.mauer(s, (0, 0), (1.05, 0), W, oben)
        h.mauer(s, (1.05, 0), (1.05, tl), W, oben)
        h.mauer(s, (1.05, tl), (xf, tl), W, oben, [((xf - 1.05) / 2, 2.2, y0 + G * g + 0.05, y0 + G * g + 2.35, "tuer") for g in range(4)])
        h.mauer(s, (xf, tl), (xf, 0), "Putzweiss", oben)
        h.balkone(s, 1.05, xf, 0.04, tl, [y0 + G * g for g in range(1, 4)], "Attika", "S")
        flaeche(h.netze[s], W, [h.q3(*w, oben) for w in ((1.05, 0), (xf, 0), (xf, tl), (1.05, tl))], F, -UP)
        h.mauer(s, (xf, 0), (L, 0), "Putzweiss", oben, fen((1.6, 4.0, 7.2), range(4)))
        h.mauer(s, (0, 0), (L, 0), W, o, fen((1.7, 3.2), (4,), 1.0) + fen((6.1,), (4,)), unten=oben)
        h.mauer(s, (L, 0), (L, D), W, o, [q for q in raster(D, 1.3, y0, 7, G, range(5)) if not any(abs(q[0] - m) < 2.4 for m in (7.6, 13.9))] + [(m, 2.2, y0 + G * g + 0.05, y0 + G * g + 2.35, "tuer") for m in (7.6, 13.9) for g in range(5)])
        h.mauer(s, (L, D), (0, D), W, o, raster(L, 1.3, y0, 4, G, range(5)))
        h.mauer(s, (0, D), (0, 0), W, o, raster(D, 1.3, y0, 7, G, range(5), ohne=((3, 0),)), tueren=[(D / 2, 1.2, y0 - 0.1, y0 + 2.2)])
        for m in (7.6, 13.9):
            h.balkone(s, L, L + 1.6, m - 1.65, m + 1.65, [y0 + G * g for g in range(1, 5)], "Attika", "SON")
        loch = ((L - 4.6, L - 0.6, 0.6, 2.4), (L - 4.6, L - 0.6, D - 2.3, D - 0.6))
        h.dachflaeche(s, "Substrat", 0.35, L - 0.35, 0.35, D - 0.35, T - 0.2, loch)
        h.attika(s, "Attikagrau", o, T, 0.35)
        yb = y0 + 4 * G + 0.05
        for a, b, c, d in loch:                   # Dachterrassen: Boden und vier Wände, zum Rand hin als Brüstung
            h.dachflaeche(s, "Dachbahn", a, b, c, d, yb)
            for p, q in (((b, c), (a, c)), ((a, c), (a, d)), ((a, d), (b, d)), ((b, d), (b, c))):
                h.mauer(s, p, q, W, T - 0.2, unten=yb)
            for w in ((a - 0.25, a, c, d), (a - 0.25, b, d, d + 0.25) if c < D / 2 else (a - 0.25, b, c - 0.25, c)):
                h.quader(s, "Attikagrau", *w, T - 0.22, T)
        for x, y in ((L * 0.45, D * 0.80), (L * 0.40, D * 0.55), (L * 0.66, D * 0.55), (L * 0.42, D * 0.22)):
            h.quader(s, "Attika", x - 0.75, x + 0.75, y - 0.75, y + 0.75, T - 0.25, T + 0.35)
    return dict(bau=bau)


NEUBAUTEN = {"neu22": ("DESNATosm1131049036", neu22), "neu23": ("DESNATosm1131049039", neu23), "neu24": ("DESNATosm1131049037", neu24), "neu25": ("DESNATosm1131049038", neu25), "burgk10": ("DESNATosm1187523857", burgk10)}
