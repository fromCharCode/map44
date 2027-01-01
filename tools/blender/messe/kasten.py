"""Baukasten für das Messegelände und die Bauten des ehemaligen Schlachthofs: Wände mit Öffnungen, Ziegeldächer mit Schopf und Gauben, Hallenkörper.

Netze und Fenster kommen aus tools/blender/stadtteile (lib.py, bau.py), hier stehen nur die Formen, die sich auf dem Gelände wiederholen. Alle Maße in
Metern, Höhen über Spielnull. Das Gelände ist um 5,56 Grad gegen die Kartenachsen gedreht: Gebaut wird im geraden Hallenraster (s nach Osten, t nach
Süden), die Drehung setzt das Spiel (scripts/messe.gd).

Zwei Stufen: 0 nah mit Laibungen, Rahmen und Sprossen, 1 fern mit flachen Scheiben auf der Wand. Dazu ein einfacher Körper für die Kollision.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../stadtteile"))
from bau import UP, bogen, dreh, eck, fenster, leibung, oval, st, wand, zwischen  # noqa: E402,F401
from lib import Netz, kasten_profil, schreibe, v  # noqa: E402,F401

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/messe")
BODEN = -2.05          # Hofhöhe rund um die Hallen (DOM1), Wände reichen etwas tiefer
FUSS = -2.6
PUTZ, SOCKEL, ZIEGEL, RAHMEN, GLAS = "MessePutz", "MesseSockel", "MesseZiegel", "MesseGruen", "GlasHaus"
P0 = st(0.30, 0.0)

# Glatte Bauteile laufen in einen einzigen Werkstoff (shaders/messe_tafel.gdshader): Farbe linear und Bauart, Bedeutung der Zahlen im Shader
TAFEL = {
    "MesseGruen": (0.022, 0.085, 0.055, 0), "MesseRand": (0.62, 0.59, 0.53, 0), "MesseTor": (0.070, 0.105, 0.125, 4), "MesseFuge": (0.030, 0.034, 0.038, 0),
    "MesseFirst": (0.285, 0.098, 0.054, 0), "MesseRinne": (0.072, 0.066, 0.062, 0), "MesseKante": (0.520, 0.530, 0.530, 0), "MesseProfil": (0.105, 0.120, 0.125, 0),
    "MesseWindfang": (0.055, 0.075, 0.080, 0), "MesseZiffer": (0.330, 0.105, 0.070, 0), "MesseGold": (0.640, 0.430, 0.140, 0), "MesseLicht": (0.470, 0.510, 0.520, 6),
    "MesseUntersicht": (0.330, 0.335, 0.325, 5), "MesseDach": (0.400, 0.400, 0.385, 1), "MesseGrau": (0.225, 0.235, 0.245, 1), "MesseRotdach": (0.270, 0.085, 0.060, 1),
    "MessePlatte": (0.045, 0.050, 0.056, 2), "MesseRot": (0.215, 0.036, 0.028, 2), "MesseHell": (0.560, 0.550, 0.520, 4), "MesseBlech": (0.360, 0.380, 0.390, 3),
    "MesseBeton": (0.300, 0.285, 0.255, 0), "MesseDunkel": (0.040, 0.042, 0.045, 0), "MesseHolz": (0.075, 0.045, 0.028, 0), "MesseMembran": (0.620, 0.600, 0.545, 1),
    "MesseSitzG": (0.270, 0.330, 0.270, 7), "MesseSitzB": (0.050, 0.170, 0.270, 7), "MesseGlatt": (0.430, 0.430, 0.420, 0),
    "MesseMisch": (0.330, 0.340, 0.305, 0), "MesseBank": (0.060, 0.075, 0.068, 0), "MesseRelief": (0.058, 0.048, 0.041, 0), "MesseFigur": (0.120, 0.100, 0.084, 0),
    "MesseWeiss": (0.640, 0.630, 0.600, 0), "MesseMosaik": (0.135, 0.100, 0.062, 0),
    "MesseStahl": (0.460, 0.470, 0.480, 0), "MesseSitz": (0.140, 0.165, 0.190, 0), "MesseBlau": (0.030, 0.090, 0.200, 0), "MesseKupfer": (0.120, 0.180, 0.145, 0),
    "MesseBlaugrau": (0.200, 0.245, 0.330, 2), "MesseAlu": (0.300, 0.315, 0.330, 2), "MesseKranz": (0.520, 0.530, 0.535, 3), "MesseSolar": (0.016, 0.022, 0.042, 5), "MesseBahn": (0.175, 0.038, 0.030, 8), "MesseBahn2": (0.145, 0.032, 0.026, 8),
}


# Ziegeldächer nehmen den Werkstoff der Kartenhäuser (shaders/roof.gdshader): Ton in sRGB, alpha = (Deckung + 0,5) / 16, Deckung 0 = Biberschwanz.
# Ton aus den Fotos von 2019 gegen den Putz im selben Bild (Dach 140, 88, 66 bei Putz um 205)
DACHTON = {"MesseZiegel": (0.577, 0.359, 0.262, 0.5 / 16), "MesseAltziegel": (0.405, 0.300, 0.255, 0.5 / 16)}


class Haus:
    """Sammelt je Abschnitt die Netze beider Stufen und den Kollisionskörper"""

    def __init__(self):
        self.teile = {}

    def netz(self, abschnitt, stufe):
        return self.teile.setdefault(abschnitt, {}).setdefault(["nah", "fern", "kollision"][stufe], Netz())

    def bauen(self, abschnitt, fn, *a, **k):
        for stufe in (0, 1):
            fn(self.netz(abschnitt, stufe), stufe, *a, **k)

    def klotz(self, abschnitt, s0, t0, s1, t1, y1, y0=FUSS):
        self.netz(abschnitt, 2).quader("Kollision", ((s0 + s1) / 2, (y0 + y1) / 2, (t0 + t1) / 2), (s1 - s0, y1 - y0, t1 - t0), ohne=("-y",))

    def schreiben(self, datei):
        os.makedirs(ZIEL, exist_ok=True)
        for l in self.teile.values():
            for n in l.values():
                _sammeln(n)
        schreibe(os.path.join(ZIEL, datei), {"%s_%s" % (a, st_): n for a, l in self.teile.items() for st_, n in l.items()})


def _sammeln(n):
    """Legt die glatten Werkstoffe zu "MesseTafel" zusammen, die Farbe steht danach im Eckpunkt (sRGB, alpha = Bauart/15)"""
    alt, n.teile = n.teile, {}
    for mat, l in alt.items():
        f = TAFEL.get(mat)
        for P, N, U, C in l:
            if mat in DACHTON:
                n._rein("MesseZiegel", P, N, U, np.repeat(np.array([DACHTON[mat]]), len(P), 0))
            elif f is None:
                n._rein(mat, P, N, U, C)
            else:
                n._rein("MesseTafel", P, N, U, np.repeat(np.array([[max(x, 0.0) ** (1 / 2.2) for x in f[:3]] + [f[3] / 15.0]]), len(P), 0))


def seite(rand, s0, t0, s1, t1):
    """Wandrahmen einer Rechteckseite (N, O, S, W), von außen gesehen links nach rechts, samt Länge"""
    p, q = {"S": ((s0, t1), (s1, t1)), "O": ((s1, t1), (s1, t0)), "N": ((s1, t0), (s0, t0)), "W": ((s0, t0), (s0, t1))}[rand]
    return zwischen(p, q)


def reihe(L, zahl, breit, rand=1.5):
    """Mitten gleich verteilter Achsen"""
    if zahl == 1:
        return [L / 2]
    return [rand + breit / 2 + (L - 2 * rand - breit) * i / (zahl - 1) for i in range(zahl)]


def oeffnung(n, stufe, R, o, tiefe=0.22, rahmen=RAHMEN, senk=(1 / 3, 2 / 3), teilung=0.5, raum=4, putz=PUTZ, br=0.06, dick=(), licht=None, bank=True):
    """Sprossenfenster in einer Öffnung. teilung: Abstand der waagerechten Sprossen, 0 = keine"""
    x0, x1, yb, yt = o["oben"][0][0], o["oben"][-1][0], o["yb"], max(y for _, y in o["oben"])
    k = max(1, int(round((yt - yb) / teilung))) if teilung else 1
    waag = [yb + (yt - yb) * i / k for i in range(1, k)]
    li = licht if licht is not None else (abs(np.sin(x0 * 12.9 + yb * 78.2 + R.o[0] * 3.1 + R.o[2] * 1.7)) * 43758.5) % 1.0
    if stufe == 0:
        leibung(n, putz, R, o, tiefe, st(0.25, 0.0, 0.85))
        fenster(n, R, o, tiefe, rahmen, GLAS, senk, waag, br, 0.03, 0, li, raum)
        if bank:
            n.quader("MesseBank", R.p((x0 + x1) / 2, yb - 0.025, -0.04), (x1 - x0 + 0.12, 0.05, 0.16), R.u, UP, (1, 0, 0.3, 1), ohne=("-z",))
    else:
        fenster(n, R, o, -0.02, rahmen, GLAS, senk, waag, br, 0.03, 2, li, raum)


def tor(n, stufe, R, x0, x1, yb, yt, mat="MesseTor", felder=4, tief=0.18, glas=False, putz=PUTZ, vor=0.02):
    """Falttor aus Blechtafeln, wahlweise mit Glasausschnitten. Die Wand muss dort eine Öffnung haben, sonst
    stufe 1 rufen: dann sitzt das Tor um vor vor der Wand"""
    t = tief if stufe == 0 else -vor
    if stufe == 0:
        leibung(n, putz, R, eck(x0, x1, yb, yt), tief, st(0.3, 0.0, 0.8), sohle=False)
    n.vieleck(mat, [R.p(x0, yb, t), R.p(x1, yb, t), R.p(x1, yt, t), R.p(x0, yt, t)], P0, [(x0, yb), (x1, yb), (x1, yt), (x0, yt)], R.a)
    if stufe == 0:
        for i in range(1, felder):
            x = x0 + (x1 - x0) * i / felder
            n.vieleck("MesseFuge", [R.p(x - 0.02, yb, t - 0.01), R.p(x + 0.02, yb, t - 0.01), R.p(x + 0.02, yt, t - 0.01), R.p(x - 0.02, yt, t - 0.01)], (1, 0, 0.3, 1), None, R.a)
        if glas:
            for i in range(felder):
                a, b = x0 + (x1 - x0) * (i + 0.25) / felder, x0 + (x1 - x0) * (i + 0.75) / felder
                n.vieleck(GLAS, [R.p(a, yb + 1.25, t - 0.012), R.p(b, yb + 1.25, t - 0.012), R.p(b, yb + 1.95, t - 0.012), R.p(a, yb + 1.95, t - 0.012)], (1, 4 / 16, 0.3 + 0.1 * i, 0.4), [(a, -0.7), (b, -0.7), (b, 0), (a, 0)], R.a)


def _spuren(n, R, x0, L, ys, y1, loecher, oben):
    """Ablaufspuren auf Putz: Flächen wenige Millimeter vor der Wand, am Rand mit denselben Werten wie die Wand und deshalb ohne sichtbare Kante.
    Das Muster rechnet der Werkstoff aus der Weltlage, nur das Alter im Eckpunkt ändert sich"""
    kasten = [(o["oben"][0][0], o["oben"][-1][0], o["yb"], max(y for _, y in o["oben"])) for o in loecher]
    alt = lambda a: list(st(a, 0.0))                          # noqa: E731

    def streifen(ya, yb, aa, ab, t):
        """Waagerechter Streifen, an Öffnungen unterbrochen"""
        x = x0
        for a, b in sorted((k[0] - 0.02, k[1] + 0.02) for k in kasten if k[2] < yb and k[3] > ya) + [(L, L)]:
            if a - x > 0.1:
                n.vieleck(PUTZ, [R.p(x, ya, t), R.p(a, ya, t), R.p(a, yb, t), R.p(x, yb, t)], [alt(aa), alt(aa), alt(ab), alt(ab)], None, R.a)
            x = max(x, b)

    eben = len(oben) == 2
    if y1 - ys > 2.0:
        if eben:
            streifen(y1 - 1.0, y1 - 0.02, 0.30, 0.66, -0.005)
        streifen(ys + 0.01, ys + 0.75, 0.68, 0.30, -0.005)
    for xa, xb, yb, _ in kasten:
        if yb < ys + 0.35 or xb - xa > 4.5:
            continue
        unten = max([ys + 0.02, yb - 1.15] + [k[3] + 0.03 for k in kasten if k[0] < xb + 0.1 and k[1] > xa - 0.1 and k[3] < yb - 0.05])
        if yb - 0.05 - unten < 0.15:
            continue
        xs = [xa - 0.12, xa + 0.05, (xa + xb) / 2, xb - 0.05, xb + 0.12]
        for (a, aa), (b, ab) in zip(list(zip(xs, (0.30, 0.78, 0.60, 0.78, 0.30)))[:-1], list(zip(xs, (0.30, 0.78, 0.60, 0.78, 0.30)))[1:]):
            n.vieleck(PUTZ, [R.p(a, unten, -0.008), R.p(b, unten, -0.008), R.p(b, yb - 0.05, -0.008), R.p(a, yb - 0.05, -0.008)], [alt(0.30), alt(0.30), alt(ab), alt(aa)], None, R.a)


def mauer(n, stufe, R, L, y1, loecher=(), oben=None, mat=PUTZ, sockel=1.2, sockelmat=SOCKEL, x0=0.0, blind=()):
    """Putzwand mit vorspringendem Steinsockel. oben: Linienzug der Oberkante, sonst waagerecht y1. In der Fernstufe bleibt die Wand geschlossen"""
    oben = oben or [(x0, y1), (L, y1)]
    ys = BODEN + sockel
    lo = list(loecher) if stufe == 0 else []
    wand(n, mat, R, [(x0, FUSS), (L, FUSS)], oben, lo + list(blind if stufe == 0 else ()), P0)
    if stufe == 0 and mat == PUTZ:
        _spuren(n, R, x0, L, ys if sockel > 0 else BODEN, y1, list(loecher) + list(blind), oben)
    if sockel <= 0:
        return
    # Sockel vor der Wand, an Türen und Toren unterbrochen
    aus = sorted((o["oben"][0][0], o["oben"][-1][0]) for o in loecher if o["yb"] < ys - 0.05)
    x = x0
    for a, b in aus + [(L, L)]:
        if a - x > 0.05:
            vor = 0.06
            n.vieleck(sockelmat, [R.p(x, FUSS, -vor), R.p(a, FUSS, -vor), R.p(a, ys, -vor), R.p(x, ys, -vor)], st(0.45, 1.0), [(x, FUSS), (a, FUSS), (a, ys), (x, ys)], R.a)
            n.vieleck(sockelmat, [R.p(x, ys, -vor), R.p(a, ys, -vor), R.p(a, ys, 0), R.p(x, ys, 0)], st(0.5, 0.0), None, UP)
            if stufe == 0:
                for e, w in ((x, -1), (a, 1)):
                    q = [R.p(e, FUSS, 0), R.p(e, FUSS, -vor), R.p(e, ys, -vor), R.p(e, ys, 0)]
                    n.vieleck(sockelmat, q if w < 0 else q[::-1], st(0.5, 0.0), None, R.u * w)
        x = b


class Dach:
    """Satteldach über einem Rechteck. laengs: 's' oder 't' (Richtung des Firsts). enden: je Ende None (Giebel), ('walm', Tiefe) oder ('schopf', Höhe der
    Schopftraufe, Tiefe). ye: Höhe der Dachfläche über der Wandflucht, ue: Überstand an der Traufe"""

    def __init__(self, s0, t0, s1, t1, ye, yf, laengs="s", enden=(None, None), ue=0.5, ug=0.14, mat=ZIEGEL):
        self.q = laengs == "t"
        self.u0, self.u1, self.v0, self.v1 = (t0, t1, -s1, -s0) if self.q else (s0, s1, t0, t1)
        self.ye, self.yf, self.enden, self.ue, self.ug, self.mat = ye, yf, enden, ue, ug, mat
        self.vm, self.h = (self.v0 + self.v1) / 2, (self.v1 - self.v0) / 2
        self.k = (yf - ye) / self.h

    def P(self, u, w, y):
        return v(-w, y, u) if self.q else v(u, y, w)

    def D(self, a, b, c):
        """Richtung (längs, hoch, quer) im Raum"""
        return v(-c, b, a) if self.q else v(a, b, c)

    def auf(self, u, w, plus=0.0):
        """Punkt auf der Dachfläche"""
        return self.P(u, w, self.yf - self.k * abs(w - self.vm) + plus)

    def bauen(self, n, stufe, rinne=True):
        yt, k = self.ye - self.k * self.ue, self.k
        e = []
        for i, (u, a) in enumerate(((self.u0, -1), (self.u1, 1))):
            d = self.enden[i]
            if d is None:
                e.append((u + a * self.ug, u + a * self.ug, self.yf, 0.0))
            elif d[0] == "walm":
                e.append((u + a * self.ue, u - a * d[1], yt, self.h + self.ue))
            else:
                e.append((u + a * self.ug, u - a * d[2], d[1], (self.yf - d[1]) / k))
        (a0, r0, y0, w0), (a1, r1, y1, w1) = e
        m = np.hypot(1.0, k)
        for sg in (1, -1):
            l = [(a0, self.h + self.ue, yt), (a1, self.h + self.ue, yt)]
            if self.enden[1] is not None and self.enden[1][0] == "schopf":
                l.append((a1, w1, y1))
            l += [(r1, 0.0, self.yf), (r0, 0.0, self.yf)]
            if self.enden[0] is not None and self.enden[0][0] == "schopf":
                l.append((a0, w0, y0))
            q, uv = [self.P(u, self.vm + sg * w, y) for u, w, y in l], [(u, -w * m) for u, w, _ in l]
            if sg < 0:
                q, uv = q[::-1], uv[::-1]
            n.vieleck(self.mat, q, st(0.35, 1.0), uv, None, True)
        for (a, r, y, w), sg in (((a0, r0, y0, w0), -1), ((a1, r1, y1, w1), 1)):
            if w > 0.0:
                q = [self.P(a, self.vm - w, y), self.P(a, self.vm + w, y), self.P(r, self.vm, self.yf)]
                f = np.hypot(abs(r - a), self.yf - y)
                n.vieleck(self.mat, q if sg < 0 else [q[1], q[0], q[2]], st(0.35, 1.0), [(-w, -f), (w, -f), (0, 0)], None, True)
        if stufe == 0:
            # Firstziegel, Grate und Rinnen
            n.rohr("MesseFirst", [self.P(r0, self.vm, self.yf - 0.03), self.P(r1, self.vm, self.yf - 0.03)], 0.13, 6, farbe=st(0.3, 0.0))
            for a, r, y, w in e:
                if w > 0.0:
                    for sg in (1, -1):
                        n.rohr("MesseFirst", [self.P(a, self.vm + sg * w, y), self.P(r, self.vm, self.yf - 0.03)], 0.11, 5, farbe=st(0.3, 0.0))
            # Ortgang: Ziegelkante an Giebel und Schopf
            for a, r, y, w in e:
                if r == a or y > yt + 0.01:
                    for sg in (1, -1):
                        n.stab("MesseFirst", self.P(a, self.vm + sg * (self.h + self.ue), yt + 0.01), self.P(a, self.vm + sg * w, y + 0.01), kasten_profil(0.16, 0.14), UP, farbe=st(0.3, 0.0))
        if rinne:
            for sg in (1, -1):
                for u in (self.u0 + 0.28, self.u1 - 0.28) if stufe == 0 and self.ue > 0.1 else ():
                    n.stab("MesseRinne", self.P(u, self.vm + sg * (self.h + self.ue), yt - 0.05), self.P(u, self.vm + sg * (self.h + 0.10), yt - 0.55), kasten_profil(0.10, 0.10), enden=False)
                    n.stab("MesseRinne", self.P(u, self.vm + sg * (self.h + 0.10), yt - 0.50), self.P(u, self.vm + sg * (self.h + 0.10), FUSS), kasten_profil(0.10, 0.10), self.D(1, 0, 0), enden=False)
                w = self.vm + sg * (self.h + self.ue + 0.05)
                n.stab("MesseRinne", self.P(a0, w, yt), self.P(a1, w, yt), kasten_profil(0.13, 0.12), enden=stufe == 0)
                if stufe == 0:
                    # Traufkasten: helle Untersicht zwischen Wand und Rinne
                    q = [self.P(a0, self.vm + sg * self.h, yt - 0.02), self.P(a1, self.vm + sg * self.h, yt - 0.02), self.P(a1, w, yt - 0.02), self.P(a0, w, yt - 0.02)]
                    n.vieleck("MesseRand", q if sg > 0 else q[::-1], (0.7, 0.0, 0.3, 1.0), None, -UP)

    def giebelwand(self, n, stufe, ende, loecher=(), sockel=1.2, mat=PUTZ, absatz=True):
        """Giebelwand unter dem Dach, bei einem Schopf oben gerade. absatz: Ziegelkappen auf den Schultern an der Traufe"""
        a, b = (self.v0, self.v1) if ende == 0 else (self.v1, self.v0)
        u = self.u0 if ende == 0 else self.u1
        pa, pb = self.P(u, a, 0), self.P(u, b, 0)
        R, L = zwischen((pa[0], pa[2]), (pb[0], pb[2]))
        d = self.enden[ende]
        if d is not None and d[0] == "walm":
            oben = None
        elif d is None:
            oben = [(0, self.ye), (L / 2, self.yf - 0.02), (L, self.ye)]
        else:
            w = (self.yf - d[1]) / self.k
            oben = [(0, self.ye), (L / 2 - w, d[1]), (L / 2 + w, d[1]), (L, self.ye)]
        mauer(n, stufe, R, L, self.ye, loecher, oben, mat, sockel)
        if absatz and d is not None and d[0] == "schopf":
            for x, sg in ((0.0, 1), (L, -1)):
                # Schulter: Wandstück mit kleiner Ziegelschräge vor der Giebelschräge
                m = x + sg * 0.42
                n.quader(mat, R.p(m, self.ye - 0.16, -0.02), (0.96, 0.60, 0.36), R.u, UP, P0, ohne=("-y",))
                q = [R.p(m - 0.62, self.ye + 0.10, -0.44), R.p(m + 0.62, self.ye + 0.10, -0.44), R.p(m + 0.42, self.ye + 0.55, 0.12), R.p(m - 0.42, self.ye + 0.55, 0.12)]
                n.vieleck(self.mat, q, st(0.35, 1.0), None, None, True)
                for f in (((-0.62, 0.10, -0.44), (-0.42, 0.55, 0.12), (-0.62, 0.10, 0.30)), ((0.62, 0.10, -0.44), (0.62, 0.10, 0.30), (0.42, 0.55, 0.12))):
                    n.vieleck(self.mat, [R.p(m + x_, self.ye + y_, t_) for x_, y_, t_ in f], st(0.35, 1.0), None, None, True)
        return R, L

    def fledermaus(self, n, stufe, u, sg, w, breit=3.4, hoch=0.75):
        """Fledermausgaube auf der Dachseite sg (+1 Süden/Westen, -1 gegenüber), w: Abstand der Stirn vom First"""
        m = 10 if stufe == 0 else 6
        xs = np.linspace(-breit / 2, breit / 2, m + 1)
        h = hoch * np.cos(np.pi * xs / breit) ** 2
        vorn = [self.auf(u + x, self.vm + sg * w, y + 0.02) for x, y in zip(xs, h)]
        hint = [self.P(u + x, self.vm + sg * max(w - (y + 0.02) / self.k, 0.05), self.yf - self.k * w + y + 0.02) for x, y in zip(xs, h)]
        for i in range(m):
            q = [vorn[i], vorn[i + 1], hint[i + 1], hint[i]]
            n.vieleck(self.mat, q if sg > 0 else q[::-1], st(0.35, 1.0), None, None, True)
        a = self.D(0, 0, sg)
        grund = [self.auf(u + x, self.vm + sg * w, -0.05) for x in xs]
        rand = [vorn[i] + a * 0.02 for i in range(m + 1)]
        q = [grund[0] + a * 0.02, grund[-1] + a * 0.02] + rand[::-1]
        n.vieleck("MesseRand", q if sg > 0 else q[::-1], (1, 0, 0.3, 1), None, a)
        i0, i1 = m // 4, m - m // 4
        q = [grund[i0] + a * 0.05 + UP * 0.12, grund[i1] + a * 0.05 + UP * 0.12] + [vorn[i] + a * 0.05 - UP * 0.12 for i in range(i1, i0 - 1, -1)]
        n.vieleck(GLAS, q if sg > 0 else q[::-1], (1, 5 / 16, (u * 0.37) % 1.0, 0.2), None, a)

    def zwerchgiebel(self, n, stufe, u, sg, breit, hoch, wandhoch=0.0, loecher=None):
        """Giebeldreieck in der Wandflucht mit eigenem kleinen Satteldach. wandhoch: gerades Wandstück über der Traufe"""
        y0, y1, b = self.ye + wandhoch, self.ye + wandhoch + hoch, breit / 2
        w = self.vm + sg * self.h
        pa, pb = self.P(u - sg * b, w, 0), self.P(u + sg * b, w, 0)
        if self.q:
            pa, pb = self.P(u - sg * b, w, 0), self.P(u + sg * b, w, 0)
        R, L = zwischen((pa[0], pa[2]), (pb[0], pb[2]))
        unten = self.ye - 0.6
        wand(n, PUTZ, R, [(0, unten), (L, unten)], [(0, y0), (L / 2, y1), (L, y0)], loecher or [] if stufe == 0 else [], P0)
        tief = lambda y: max(self.h - (self.yf - y) / self.k, 0.0)      # noqa: E731  Weg nach hinten bis zur Dachfläche
        for q_ in (-1, 1):
            e = 0.25
            yk = y0 - e * hoch / b
            q = [self.P(u + q_ * (b + e), w + sg * 0.18, yk), self.P(u, w + sg * 0.18, y1), self.P(u, w - sg * tief(y1), y1), self.P(u + q_ * (b + e), w - sg * tief(yk), yk)]
            n.vieleck(self.mat, q if q_ * sg > 0 else q[::-1], st(0.35, 1.0), None, None, True)
        return R, L


def flachdach(n, stufe, s0, t0, s1, t1, y, mat="MesseDach", attika=0.0, kante="MesseKante"):
    """Dachfläche mit umlaufender Blechkante. attika: Überhöhung des Rands über der Fläche"""
    n.vieleck(mat, [v(s0, y, t1), v(s1, y, t1), v(s1, y, t0), v(s0, y, t0)], st(0.3, 0.0), None, UP)
    if kante:
        for a, b in (((s0, t1), (s1, t1)), ((s1, t1), (s1, t0)), ((s1, t0), (s0, t0)), ((s0, t0), (s0, t1))):
            n.stab(kante, v(a[0], y + attika / 2, a[1]), v(b[0], y + attika / 2, b[1]), kasten_profil(0.22, attika + 0.16), enden=False)


def oberlichter(n, stufe, punkte, y, breit=1.6, lang=3.2, hoch=0.55):
    for s, t in punkte:
        n.quader("MesseRand", (s, y + hoch / 2, t), (lang, hoch, breit), farbe=(1, 0, 0.3, 1), ohne=("-y", "+y"))
        n.vieleck("MesseLicht", [v(s - lang / 2, y + hoch, t + breit / 2), v(s + lang / 2, y + hoch, t + breit / 2), v(s + lang / 2, y + hoch, t - breit / 2), v(s - lang / 2, y + hoch, t - breit / 2)], (1, 0, 0.3, 1), None, UP)


def tafelwand(n, stufe, R, x0, x1, y0, y1, mat, t=0.0):
    """Glatte Blech- oder Plattenwand, die Fugen rechnet der Werkstoff aus den UV in Metern"""
    n.vieleck(mat, [R.p(x0, y0, t), R.p(x1, y0, t), R.p(x1, y1, t), R.p(x0, y1, t)], st(0.25, 1.0), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], R.a)


def glaswand(n, stufe, R, x0, x1, y0, y1, feld=1.5, riegel=(), rahmen="MesseProfil", raum=4, tief=0.10):
    """Pfosten-Riegel-Fassade: je Achsmaß eine Scheibe, Profile davor. riegel: Höhen der waagerechten Profile. raum: Raumart des Glaswerkstoffs,
    4 = Halle mit Leuchtenreihen (3 wäre ein Saal mit roten Vorhängen). Der Raum dahinter ist 3,4 m hoch, höhere Wände bekommen mehrere Geschosse"""
    m = max(1, int(round((x1 - x0) / feld)))
    xs = np.linspace(x0, x1, m + 1)
    xm, hb = (x0 + x1) / 2, min((x1 - x0) / 2, 7.9)
    g = max(1, int(np.ceil((y1 - y0) / 3.4 - 0.25)))
    for i in range(0, m, 8):
        a, b = xs[i], xs[min(i + 8, m)]
        c = (a + b) / 2
        for k in range(g):
            u, o = y0 + (y1 - y0) * k / g, y0 + (y1 - y0) * (k + 1) / g
            los = abs(np.sin(i * 12.9 + k * 41.3 + R.o[0] * 3.1 + R.o[2] * 1.7) * 43758.5) % 1.0
            n.vieleck(GLAS, [R.p(a, u, tief), R.p(b, u, tief), R.p(b, o, tief), R.p(a, o, tief)], (0.97, raum / 16, los, hb / 8), [(a - c, u - o), (b - c, u - o), (b - c, 0), (a - c, 0)], R.a)
    dick = 0.06 if stufe == 0 else 0.075
    for x in xs[:: 1 if stufe == 0 else 2]:
        n.stab(rahmen, R.p(x, y0, tief - 0.05), R.p(x, y1, tief - 0.05), kasten_profil(dick, 0.12), R.a, enden=False)
    for y in list(riegel) + [y0 + 0.04, y1 - 0.04]:
        n.stab(rahmen, R.p(x0, y, tief - 0.04), R.p(x1, y, tief - 0.04), kasten_profil(0.10, dick), UP, enden=False)
    return xm


def rundstuetze(n, stufe, s, t, y0, y1, r=0.22, mat="MesseBeton"):
    dreh(n, mat, (s, t), [(r, y0), (r, y1)], 14 if stufe == 0 else 7, st(0.25, 0.0))
