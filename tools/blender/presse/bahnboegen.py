"""Bahnbögengalerie: Stützmauer der Eisenbahn an der Könneritzstraße (Bögen 1 bis 41), Bahnhof Dresden Mitte und die glatte Mauer bis zum
World Trade Center.

Die Mauerflucht stammt aus dem Oberflächenmodell DOM1 (Kante über 1,1 km ausgeglichen), Bogenteilung aus den Standorten freier Fotos: Die Bögen stehen
je Abschnitt gleichmäßig, südlich des Bahnhofs alle 12 m, nördlich davon alle 14 m. Bogenmaße aus entzerrten Fotos: gut 10 m breit, Scheitel je Abschnitt
3,4 bis 3,9 m hoch. Zwischen Bogen 6 und 7 liegt ein gleich großer Durchgang, Bogen 5, 6 und 32 sind tief, Bogen 31 ist der Personentunnel. Südlich von Bogen 1
und nördlich der Magdeburger Straße hat die Mauer keine Bögen (Straßenbilder vom November 2025).
Aufruf ohne Blender, vorher fotos.py und tunnel.py:
  python bahnboegen.py  ->  godot/assets/models/presse/bahnboegen.glb und bahnboegen.json (Boden vor der Mauer, für bahnboegen.gd)

Lage: s läuft die Mauer entlang nach Norden (von der Straße gesehen nach rechts), t quer dazu, positiv hinter die Mauer zu den Gleisen.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np

WURZEL = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WURZEL / "tools/blender/stadtteile"))
from bau import UP, gelaender, leibung, schrift, st, wand, zwischen  # noqa: E402
from lib import Netz, eins, kasten_profil, schreibe, v  # noqa: E402

from fotos import DATEN, G, plaetze  # noqa: E402

z = random.Random(41)
ZIEL = WURZEL / "godot/assets/models/presse"
PLATZ = plaetze()
LACK = (0.085, 0.095, 0.092, 1.0)

# Ausgeglichene Flucht je Abschnitt: Ausgang, Richtung, Abweichung quer dazu als Polynom in s
FLUCHT = {
    "S0": ((-697.0, -157.0), (0.38544459, -0.92273098), (-3.65052249e-4, 4.79591258e-3, 1.27411083)),
    "I": ((-653.1, -258.8), (0.42808634, -0.90373784), (3.26214552e-6, 1.88098981e-3, -0.52606993)),
    "II": ((-616.1, -335.1), (0.48100599, -0.87671731), (-5.38852384e-4, 2.59915609e-2, 2.25517508e-2)),
    "III": ((-552.4, -441.5), (0.62706424, -0.77896754), (-1.89570858e-6, -3.64663808e-4, 7.36906313e-2, -2.25230087)),
    "B": ((-463.0, -553.0), (0.66129513, -0.75012582), (4.87887890e-7, -6.13411871e-5, 8.97126104e-3, -2.31163418)),
    "IV": ((-391.1, -633.7), (0.65816648, -0.75287242), (4.65933091e-7, -8.18444026e-5, 5.28694337e-3, -0.16531517)),
    "V": ((-280.6, -760.3), (0.65635397, -0.75445309), (-2.85898989e-7, 4.18759832e-5, -2.23219611e-3, -0.87746195)),
    "N": ((-194.0, -862.0), (0.64487094, -0.76429148), (-2.97448100e-5, -1.12390323e-2, -1.77812865)),
}
I_ENDE, II_ANFANG = 67.1, -5.96                                           # dazwischen liegt der Durchgang "Q"
SUED = [(-733.0, 78.0), (-734.0, 60.0), (-734.3, 40.0), (-733.3, 20.0), (-732.4, 0.0), (-730.2, -20.0), (-727.4, -40.0), (-723.7, -60.0), (-720.3, -80.0), (-717.3, -100.0),
        (-711.8, -120.0), (-705.2, -140.0), (-698.17, -157.49)]


def laengen(l):
    s = [0.0]
    for a, b in zip(l, l[1:]):
        s.append(s[-1] + float(np.hypot(b[0] - a[0], b[1] - a[1])))
    return s


SL = laengen(SUED)
SA = SL[-1]
ZUG = {"A": (SUED, SL)}                                                   # Abschnitte, deren Flucht ein Linienzug ist


def F(k, s, t=0.0):
    """Lage im Spiel zu s und t"""
    if k in ZUG:
        punkte, sl = ZUG[k]
        i = min(max(int(np.searchsorted(sl, s)) - 1, 0), len(sl) - 2)
        a, b = np.array(punkte[i]), np.array(punkte[i + 1])
        u = (b - a) / (sl[i + 1] - sl[i])
        return a + u * (s - sl[i]) + np.array([u[1], -u[0]]) * t
    p, u, c = FLUCHT[k]
    u = np.array(u)
    n = np.array([u[1], -u[0]])
    q = lambda x: np.array(p) + u * x + n * np.polyval(c, x)                  # noqa: E731
    if k == "S0" and s > 85.6:                                             # Übergang auf die Flucht des ersten Abschnitts
        a, b = q(85.6), F("I", -6.1)
        return a + (b - a) * (s - 85.6) / (104.6 - 85.6) + n * t
    return q(s) + n * t


_a, _b = F("I", I_ENDE), F("II", II_ANFANG)
Q_LANG = float(np.hypot(*(_b - _a)))
FLUCHT["Q"] = (tuple(_a), tuple((_b - _a) / Q_LANG), (0.0,))

# Westseite des Bahnhofs Mitte, von Norden nach Süden (die Gleise liegen wieder hinter der Mauer). Kante aus dem Geländemodell, Gliederung nach Fotos:
# "WN" Bruchstein mit Bossenpfeilern und dem Portal des Personentunnels, "WB" Blendfelder wie auf der Ostseite, aber weiß verputzt, dazwischen der Turm
WEST_N = [F("IV", s, t) for s, t in ((137.5, 41.3), (122.0, 43.3), (110.0, 44.3), (97.8, 44.8), (82.0, 45.7), (66.0, 46.5), (50.0, 47.1), (20.0, 47.4))] + [F("B", 100.1, 47.6)]
ZUG["WN"] = (WEST_N, laengen(WEST_N))
ZUG["WB"] = ([F("B", 100.1, 47.6), F("B", 48.0, 47.7), F("B", -3.6, 47.8)], laengen([F("B", 100.1, 47.6), F("B", 48.0, 47.7), F("B", -3.6, 47.8)]))
LN, LB = ZUG["WN"][1][-1], ZUG["WB"][1][-1]
PORTAL = ZUG["WN"][1][3]                                                  # gegenüber von Bogen 31

# Am Südende läuft die Böschung vom World Trade Center vor der Mauer aus, dort liegt der Mauerfuß höher.
# Abschnitt: von, bis, erste Bogenmitte, Teilung, Zahl, Kranz, Boden [(s, y)], Gleis [(s, y)] (Höhe der Krone hinter der Mauer), Grenze der Absenkung,
# Breite des Streifens vor der Mauer, der auf Straßenhöhe gelegt wird
TEILE = {
    "A": (0.0, SA, 6.05, (SA - 0.0) / 20, 20, "platte", [(0, 2.7), (9, 2.55), (18, 1.75), (28, 1.2)] + [(SL[i], y) for i, y in zip(range(2, 13), (1.15, 1.05, .8, .65, .45, .3, .0, -.1, -.3, -.42, -.5))],
          [(SL[i], y) for i, y in zip(range(13), (6.5, 6.4, 6.2, 5.9, 5.6, 5.3, 5.0, 4.75, 4.6, 4.5, 4.5, 4.5, 4.5))], 2.2, 2.0),
    "S0": (0.0, 104.6, 5.81, 11.62, 9, "platte", [(0, -.52), (21, -.78), (43, -.9), (64, -1.0), (86, -1.1), (105, -1.17)], [(0, 4.49), (105, 4.5)], 2.3, 3.0),
    "I": (-6.1, I_ENDE, 0.0, 12.2, 6, "platte", [(-6, -1.17), (15, -1.24), (46, -1.31), (72, -1.4)], [(0, 4.5), (72, 4.5)], 2.3, 3.0),
    "Q": (0.0, Q_LANG, Q_LANG / 2, Q_LANG, 1, "platte", [(0, -1.39), (12, -1.41)], [(0, 4.5), (12, 4.5)], 2.3, 3.0),
    "II": (II_ANFANG, 79.5, 0.0, 11.92, 7, "platte", [(-10, -1.4), (18, -1.5), (36, -1.58), (54, -1.63), (80, -1.7)], [(0, 4.5), (80, 4.49)], 2.15, 3.0),
    "III": (-5.6, 112.4, 0.0, 12.0, 10, "platte", [(-6, -1.72), (54, -1.77), (81, -1.79), (112, -1.7)], [(0, 4.49), (36, 4.46), (72, 4.31), (112, 4.05)], 2.8, 2.5),
    "B": (-3.6, 100.1, 0.4, 7.977, 13, "stein", [(-4, -1.72), (25, -1.69), (50, -1.64), (76, -1.57), (101, -1.67)], [(0, 4.1), (25, 4.3), (50, 4.44), (101, 4.5)], 2.8, 4.0),
    "IV": (-6.98, 132.9, 0.0, 13.97, 10, "stein", [(-7, -1.68), (31, -1.67), (63, -1.63), (94, -1.73), (133, -1.7)], [(0, 4.5), (42, 4.48), (84, 4.38), (133, 4.0)], 1.98, 6.5),
    "V": (-6.0, 105.4, 0.0, 14.13, 8, "platte", [(-6, -1.7), (25, -1.78), (74, -1.78), (106, -1.68)], [(-6, 3.9), (33, 4.17), (66, 4.1), (106, 3.87)], 3.0, 2.5),
    "WN": (0.0, LN, PORTAL - 28.0, 14.0, 10, "stein", [(0, -2.25), (PORTAL, -2.42), (LN, -2.0)], [(0, 3.95), (PORTAL, 4.25), (PORTAL + 48, 4.46), (LN, 4.5)], 1.5, 8.0),
    "WB": (0.0, LB, LB / 26, LB / 13, 13, "stein", [(0, -2.0), (40, -1.85), (LB, -1.69)], [(0, 4.5), (LB, 4.5)], 1.5, 8.0),
    "N": (-5.0, 83.7, 1.0, 12.6, 7, "stein", [(-5, -1.45), (0, -1.38), (21, -.97), (42, -.5), (63, .05), (84, .5)], [(-5, 3.8), (28, 4.16), (56, 4.37), (84, 4.46)], 3.8, 2.5),
}
# Offene Enden an den Brücken: So weit (m) liegt auch der Boden neben der Wange auf Straßenhöhe, sonst quillt der Damm davor heraus
OFFEN = {"WN": (7, 0), "WB": (0, 7), "II": (0, 7), "III": (7, 7), "B": (7, 0), "IV": (0, 7), "V": (7, 7), "N": (7, 0)}
NUMMER = {"I": 1, "II": 7, "III": 14, "IV": 24, "V": 34}
GLATT = ("A", "S0", "N")                                                  # Mauer ohne Bögen
# Scheitel- und Kämpferhöhe im Verhältnis zur Bogenbreite, Mittel der entzerrten Fotos je Abschnitt
FORM = {"I": (0.352, 0.135), "Q": (0.365, 0.135), "II": (0.391, 0.170), "III": (0.378, 0.158), "IV": (0.346, 0.126), "V": (0.340, 0.121)}
FORM_NR = {6: (0.381, 0.124), 23: (0.351, 0.132)}
TIEF = {5: 2.4, 6: 2.4, 32: 4.7}
WESTEN = ("WN", "WB")
# Bahnhofsfelder von Süden: Breite, Scheitel, Kämpfer (im Verhältnis), Brüstung über dem Gehweg. Vier Felder reichen bis fast auf den Boden
FELD_B = {i: (5.25, 0.843, 0.654, 1.0) for i in range(13)}
FELD_B.update({0: (6.5, 0.790, 0.657, 0.10), 1: (5.25, 0.947, 0.772, 0.46), 2: (5.25, 1.018, 0.830, 0.09), 5: (5.25, 1.030, 0.820, 0.03)})
OBEN = 4.55
Q_TIEF = 29.6
Q_OBEN = 4.44                                                            # Schotter über dem Durchgang: 6 bis 9 cm unter der Oberkante der Schwellen
# Mastkanzeln: vorgezogene Platte auf Konsolen mit Gittermast, etwa alle 50 m (Lage nach den Fotos, südlich von Bogen 1 fortgesetzt)
KANZEL = [("A", SA - 98.0), ("A", SA - 49.0), ("S0", 1.6), ("S0", 49.0), ("S0", 97.6), ("I", 42.7), ("II", 17.88), ("II", 65.56), ("III", 42.0), ("III", 90.0), ("WN", PORTAL - 7.0), ("WN", PORTAL + 42.0)]
TAFELN = (43.0, 54.5)                                                     # zwei Werbetafeln in S0, im Spiel leer
ZIFFER = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
STRICH = {"a": ((0, 1), (1, 1)), "b": ((1, 1), (1, .5)), "c": ((1, .5), (1, 0)), "d": ((0, 0), (1, 0)), "e": ((0, 0), (0, .5)), "f": ((0, .5), (0, 1)), "g": ((0, .5), (1, .5))}


def wert(l, s):
    return float(np.interp(s, [a for a, _ in l], [b for _, b in l]))


def P(k, s, y, t=0.0):
    a = F(k, s, t)
    return v(a[0], y, a[1])


def oben(k, s):
    return wert(TEILE[k][7], s) + 0.12 if k == "A" else OBEN


def segment(xm, w, yk, h, yb, n):
    """Kreissegmentbogen: Breite w, Kämpfer yk, Stich h"""
    r = (w * w / 4 + h * h) / (2 * h)
    a = np.arcsin(w / 2 / r)
    if h > w / 2:
        a = np.pi - a
    return {"oben": [(xm + r * np.sin(q), yk + h - r + r * np.cos(q)) for q in np.linspace(-a, a, n + 1)], "yb": yb, "m": (xm, yk + h - r), "r": r, "a": a}


# Fugenstärke in den tiefen Gewölben: Nur die nächsten Laternen werfen Schatten, die übrigen scheinen durch die Mauer und ließen
# bei vollem Relief nachts die schrägen Fugenkanten an der Decke als helle Linien leuchten
GEWOELBE = 0.4


class Schatten(Netz):
    """Nimmt die groben Bauteile als reine Schattenwerfer auf, die Wand weiter hinten als sichtbar. Die Laternen stehen keine 2 m vor der Mauer, ihr Licht
    streift so flach, dass sich Wand und Bilder sonst selbst mit Schuppenmustern überziehen"""
    def fertig(self):
        n = Netz()
        for mat, l in self.teile.items():
            if mat != "BahnPflaster":
                for p, q, u, f in l:
                    n._rein("k", p, q, u, f)
        return n


def schattenfeld(n, R, L, u, o, loch, tief):
    """Mauerfeld als Schattenwerfer. loch: Bogen, tief: Abstand der Rückwand bei begehbaren Bögen, 0 = Bild gleich hinter der Flucht, inf = hinten offen"""
    f = (1, 0, 0, 1)
    def doppelt(*q):
        n.vieleck("k", [R.p(*e) for e in q], f, doppelt=True)
    if loch is None or not tief:
        doppelt((0, u[0][1], 0.45), (L, u[1][1], 0.45), (L, o[1][1], 0.45), (0, o[0][1], 0.45))
    if loch is None:
        return
    x0, x1, yk = loch["oben"][0][0], loch["oben"][-1][0], loch["oben"][0][1]
    if tief:
        weit = segment((x0 + x1) / 2, x1 - x0 + 0.24, yk, loch["m"][1] + loch["r"] - yk + 0.12, loch["yb"] - 0.3, len(loch["oben"]) - 1)
        wand(n, "k", R, u, o, [weit], f, 0.45)
        gegen = zwischen(R.p(L, 0, 0)[[0, 2]], R.p(0, 0, 0)[[0, 2]])[0]
        wand(n, "k", gegen, [(0, u[1][1]), (L, u[0][1])], [(0, o[1][1]), (L, o[0][1])], [weit], f, -0.45)
        hinten = min(tief, Q_TIEF)
        leibung(n, "k", R, weit, hinten - 0.1, f, 0.1, sohle=False)
        for x in (weit["oben"][0][0], weit["oben"][-1][0]):                # auch von außen dicht: Zwischen Gewölbe und Gelände fiele sonst Sonne herein
            doppelt((x, weit["yb"], 0.1), (x, weit["yb"], hinten), (x, 4.1, hinten), (x, 4.1, 0.1))
        if tief > 20:
            doppelt((-3.6, Q_OBEN - 0.1, 0.4), (L + 3.6, Q_OBEN - 0.1, 0.4), (L + 3.6, Q_OBEN - 0.1, hinten), (-3.6, Q_OBEN - 0.1, hinten))
        else:
            doppelt((x0, loch["yb"] - 0.3, tief + 0.25), (x1, loch["yb"] - 0.3, tief + 0.25), (x1, loch["m"][1] + loch["r"] + 0.1, tief + 0.25), (x0, loch["m"][1] + loch["r"] + 0.1, tief + 0.25))
        return
    mx, my = loch["m"]                                                     # Ring um das Bild: wirft den Schatten der Bogenkante
    for (ax, ay), (bx, by) in zip(loch["oben"], loch["oben"][1:]):
        k = 1 + 0.35 / loch["r"]
        doppelt((ax, ay, 0.09), (bx, by, 0.09), (mx + (bx - mx) * k, my + (by - my) * k, 0.09), (mx + (ax - mx) * k, my + (ay - my) * k, 0.09))
    for a, b in ((x0 - 0.35, x0), (x1, x1 + 0.35)):
        doppelt((a, loch["yb"], 0.09), (b, loch["yb"], 0.09), (b, yk, 0.09), (a, yk, 0.09))


def strang(n, mat, k, ss, profil, farbe):
    """Profil [(t, y über der Bezugslinie)] entlang der Mauer, y0 = Funktion von s. Umlauf: von unten außen nach oben hinten"""
    lauf = 0.0
    for a, b in zip(ss, ss[1:]):
        l = float(np.hypot(*(F(k, b) - F(k, a))))
        w = 0.0
        for (t0, y0), (t1, y1) in zip(profil, profil[1:]):
            d = float(np.hypot(t1 - t0, y1 - y0))
            q = [P(k, a, oben(k, a) + y0, t0), P(k, b, oben(k, b) + y0, t0), P(k, b, oben(k, b) + y1, t1), P(k, a, oben(k, a) + y1, t1)]
            n.vieleck(mat, q, farbe, [(lauf, w), (lauf + l, w), (lauf + l, w + d), (lauf, w + d)])
            w += d
        lauf += l


def bildfeld(n, R, o, tiefe, name, x0, x1, y0, y1):
    """Bild im Bogen, UV auf das Feld im Atlas. Knapp innerhalb des Umrisses, damit am Rand kein Mauerwerk des Fotos steht"""
    atlas, px, py, pw, ph = PLATZ[name]
    e = 0.008
    uv = lambda x, y: ((px + pw * (e + (1 - 2 * e) * (x - x0) / (x1 - x0))) / G, (py + ph * (1 - e - (1 - 2 * e) * (y - y0) / (y1 - y0))) / G)          # noqa: E731
    l = [(o["oben"][0][0], o["yb"]), (o["oben"][-1][0], o["yb"])] + list(o["oben"])[::-1]
    m = ((x0 + x1) / 2, y0 + (y1 - y0) * 0.45)
    for a, b in zip(l, l[1:] + l[:1]):
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1e-6:
            continue
        q = [m, a, b]
        n.vieleck("GalerieSued" if atlas == "sued" else "GalerieNord", [R.p(x, y, tiefe) for x, y in q], [(1.0, 1, 1, 1)] + [(0.84 if y > y0 + 0.4 else 0.9, 1, 1, 1) for _, y in q[1:]], [uv(x, y) for x, y in q], R.a)


def weiss(n, R, text, x0, x1, y0, y1, t, dick, vor):
    """Weiße Schrift auf einem Schild. bau.schrift setzt die Eckpunktfarbe für Stahl, der Lack braucht hier Weiß"""
    c = Netz()
    schrift(c, "PresseWeiss", R, text, x0, x1, y0, y1, t, dick, vor)
    for mat, l in c.teile.items():
        for p, q, r, f in l:
            n._rein(mat, p, q, r, np.ones_like(f))


def zahl(n, R, xm, y, text, h, t):
    w = h * 0.55
    for i, c in enumerate(text):
        x = xm + (i - (len(text) - 1) / 2) * w * 1.5 - w / 2
        for q in ZIFFER[c]:
            (a, b), (e, g) = STRICH[q]
            n.zug("PresseLack", [R.p(x + a * w, y + b * h, t), R.p(x + e * w, y + g * h, t)], kasten_profil(0.035, 0.012), R.a, farbe=(0.03, 0.03, 0.03, 1))


def masse(k, L, nr=0):
    """Breite, Scheitel und Kämpfer eines Bogens in Metern"""
    if k == "WN":
        return 4.8, 3.3, 2.35
    w = min(10.15, L - 1.9)
    h, kae = FORM_NR.get(nr, FORM[k])
    return w, h * w, kae * w


def achse(k, s):
    a, b = F(k, s - 0.5), F(k, s + 0.5)
    return v(b[0] - a[0], 0, b[1] - a[1])


def pfeiler(n, k, s, nah, breit=1.35, vor=0.55, ymax=None, sockel=True, mat="BahnStein"):
    """Lisene zwischen zwei Bögen"""
    yb = wert(TEILE[k][6], s)
    ux = achse(k, s)
    top = oben(k, s) - 0.05 if ymax is None else ymax
    f = st(z.uniform(0.3, 0.6), 1.0, 0.95)
    n.quader(mat, P(k, s, (yb - 0.6 + top) / 2, -vor / 2), (breit, top - yb + 0.6, vor), ux, UP, f, ("-y", "+y", "-z"))
    if nah and sockel:
        n.quader("BahnStein", P(k, s, yb - 0.05, -(vor + 0.1) / 2), (breit + 0.2, 1.1, vor + 0.1), ux, UP, st(0.7, 1.0, 0.8), ("-y", "-z"))


def nordpfeiler(n, k, s, nah):
    """Breiter Pfeiler nördlich des Bahnhofs. In Abschnitt IV mit vorstehenden Quaderlagen, verkröpftem Gesims und Postament"""
    pfeiler(n, k, s, nah, 2.4, 0.8)
    ux = achse(k, s)
    if k == "V":
        return
    o = oben(k, s)
    n.quader("BahnStein", P(k, s, o - 0.22, -0.59), (2.9, 0.44, 1.18), ux, UP, st(0.45, 0.0), ("-z",))
    n.quader("BahnBeton", P(k, s, o + 0.42, -0.36), (2.5, 0.84, 0.95), ux, UP, st(0.4, 0.0), ("-y",))
    n.quader("BahnBeton", P(k, s, o + 0.91, -0.36), (2.75, 0.16, 1.2), ux, UP, st(0.3, 0.0))
    if not nah:
        return
    y = wert(TEILE[k][6], s) + 0.95
    while y + 0.5 < o - 0.6:
        n.quader("BahnStein", P(k, s, y, -0.44), (2.52, 0.44, 0.88), ux, UP, st(z.uniform(0.55, 0.75), 0.0, 0.85), ("-z",))
        y += 0.9


def eckpfeiler(n, k, s, nah, hoch=1.35):
    """Pfeiler mit Deckplatte am Ende eines Abschnitts neben einer Brücke"""
    yb, o = wert(TEILE[k][6], s), oben(k, s)
    ux = achse(k, s)
    n.quader("BahnStein", P(k, s, (yb - 0.6 + o + hoch) / 2, -0.1), (2.3, o + hoch - yb + 0.6, 2.0), ux, UP, st(0.45, 1.0, 0.95), ("-y",))
    n.quader("BahnStein", P(k, s, o + hoch + 0.14, -0.1), (2.8, 0.28, 2.5), ux, UP, st(0.3, 0.0))
    if nah:
        n.quader("BahnStein", P(k, s, o + hoch + 0.36, -0.1), (2.2, 0.18, 1.9), ux, UP, st(0.3, 0.0), ("-y",))
        n.quader("BahnStein", P(k, s, yb + 0.1, -0.1), (2.6, 1.4, 2.3), ux, UP, st(0.7, 1.0, 0.8), ("-y",))


def kanzel(n, k, s, nah):
    """Vorgezogene Platte mit schrägen Konsolen, Geländer und Gittermast der Fahrleitung"""
    ux, o = achse(k, s), oben(k, s)
    u = eins(ux)
    hell = st(0.3, 0.0)
    n.quader("BahnBeton", P(k, s, o - 0.17, -1.72), (4.4, 0.34, 1.2), ux, UP, hell)
    for d in (-1.25, 1.25):                                               # Konsolen: unten an der Mauer, oben unter der Plattenkante
        for e, vz in ((-0.2, -1), (0.2, 1)):
            q = [P(k, s + d + e, o - 1.55, -0.3), P(k, s + d + e, o - 0.34, -2.2), P(k, s + d + e, o - 0.34, -0.3)]
            n.vieleck("BahnBeton", q if vz < 0 else q[::-1], hell)
        a, b = s + d - 0.2, s + d + 0.2
        n.vieleck("BahnBeton", [P(k, a, o - 1.55, -0.3), P(k, b, o - 1.55, -0.3), P(k, b, o - 0.34, -2.2), P(k, a, o - 0.34, -2.2)], st(0.6, 0.0, 0.7))
    m = P(k, s, o, -1.35)
    linie = [P(k, s - 2.1, o, -1.15), P(k, s - 2.1, o, -2.22), P(k, s + 2.1, o, -2.22), P(k, s + 2.1, o, -1.15)]
    if nah:
        c = Netz()
        gelaender(c, "PresseLack", linie, 1.0, 2.1, 0.17, 0, (1.0,), 0.018)
        for mat, l in c.teile.items():
            for p, q, r, f in l:
                n._rein(mat, p, q, r, np.repeat(np.array(LACK)[None], len(p), 0))
    else:
        for h in (0.12, 1.0):
            n.zug("PresseLack", [p + UP * h for p in linie], kasten_profil(0.05, 0.05), farbe=LACK, enden=False)
    stahl = (0.10, 0.115, 0.105, 1.0)
    w = np.cross(u, UP)
    hoch = 9.6
    eck = lambda i, h: m + UP * h + (u * (1, 1, -1, -1)[i % 4] + w * (1, -1, -1, 1)[i % 4]) * (0.34 - 0.20 * h / hoch)          # noqa: E731
    dick = 0.07 if nah else 0.10
    for i in range(4):
        n.zug("PresseLack", [eck(i, 0.0), eck(i, hoch)], kasten_profil(dick, dick), u, farbe=stahl)
    stufen = np.linspace(0.0, hoch, 15 if nah else 6)
    for a, (h0, h1) in enumerate(zip(stufen, stufen[1:])):
        for i in range(4):
            n.zug("PresseLack", [eck(i + a % 2, h0), eck(i + 1 - a % 2, h1)], kasten_profil(0.04, 0.02) if nah else kasten_profil(0.06, 0.04), farbe=stahl, enden=False)


def keilsteine(n, R, loch, nr, m=25, hoch=0.58):
    """Schmale, lange Keilsteine um den Bogen, in der Mitte die aufgemalte Nummer. Bogen 31 trägt keine"""
    mx, my = loch["m"]
    for i in range(m):
        q0, q1 = (-loch["a"] + 2 * loch["a"] * (i + e) / m for e in (0.03, 0.97))
        schluss = i == m // 2
        r0, r1, vor = loch["r"] - 0.03, loch["r"] + hoch + z.uniform(-0.06, 0.1), 0.05 if schluss else z.uniform(0.02, 0.05)
        e = [(mx + r * np.sin(q), my + r * np.cos(q)) for r, q in ((r0, q0), (r0, q1), (r1, q1), (r1, q0))]
        n.vieleck("BahnStein", [R.p(*c, -vor) for c in e], st(z.uniform(0.25, 0.7), 0.0, 0.97), None, R.a)
        for c, d in zip(e, e[1:] + e[:1]):
            n.vieleck("BahnStein", [R.p(*c, 0.0), R.p(*d, 0.0), R.p(*d, -vor), R.p(*c, -vor)], st(0.7, 0.0, 0.75))
    if nr:
        zahl(n, R, mx, my + loch["r"] + 0.2, nr, 0.20, -0.056)


def boden_bis(n, R, x0, x1, y, t0, t1, ao=0.6):
    n.vieleck("BahnPflaster", [R.p(x0, y, t0), R.p(x1, y, t0), R.p(x1, y, t1), R.p(x0, y, t1)], (ao, 1, 0.55, 1), [(x0, t0), (x1, t0), (x1, t1), (x0, t1)], UP)


def fahrradbuegel(n, R, xm, y):
    for x in (-3.4, -2.5, 0.0, 0.9, 1.8, 3.6):
        q = [R.p(xm + x, y + h, t) for h, t in ((0.0, 0.9), (0.72, 0.9), (0.84, 1.02), (0.84, 1.58), (0.72, 1.7), (0.0, 1.7))]
        n.zug("PresseAlu", q, kasten_profil(0.045, 0.045), R.u, farbe=(0.9, 0.9, 0.9, 1))


def trichter(n, R, loch, xm, y, w, nah):
    """Bogen 31: weiß gestrichener Trichter vor dem Personentunnel. Dahinter liegt der Bahndamm, der Blick in den Tunnel ist ab 5 m ein Bild"""
    weiss_ = lambda a: (a, a, a * 0.98, 1.0)                               # noqa: E731
    t1, t2 = 2.3, 5.0
    m = len(loch["oben"]) - 1
    innen = segment(xm, 8.3, y + 1.35, 1.75, loch["yb"], m)
    tunnel = segment(xm, 4.3, y + 1.95, 0.55, loch["yb"], 8)
    vorn = [(loch["oben"][0][0], loch["yb"])] + loch["oben"] + [(loch["oben"][-1][0], loch["yb"])]
    hint = [(innen["oben"][0][0], innen["yb"])] + innen["oben"] + [(innen["oben"][-1][0], innen["yb"])]
    for (a, b), (c, d) in zip(zip(vorn, vorn[1:]), zip(hint, hint[1:])):
        stein_ = min(a[1], b[1]) > y + 2.75
        # Nach hinten und oben im Schatten, vorn am Boden fällt noch Tageslicht auf den Anstrich
        hell = lambda y_, hinten: weiss_((0.46 if hinten else 0.92) * (1.0 - 0.30 * min(max(y_ - y - 1.0, 0.0) / 2.0, 1.0)))           # noqa: E731
        n.vieleck("BahnStein" if stein_ else "PresseWeiss", [R.p(*c, t1), R.p(*d, t1), R.p(*b, 0.0), R.p(*a, 0.0)],
                  st(0.45, GEWOELBE, 0.6) if stein_ else [hell(c[1], True), hell(d[1], True), hell(b[1], False), hell(a[1], False)])
    x0, x1 = innen["oben"][0][0], innen["oben"][-1][0]
    wand(n, "PresseWeiss", R, [(x0, innen["yb"]), (x1, innen["yb"])], innen["oben"], [tunnel], lambda x, h: weiss_(0.52 - 0.10 * min(max(h - y - 1.0, 0.0), 1.5)), t1)
    leibung(n, "PresseWeiss", R, tunnel, t2 - t1, weiss_(0.36), t1, sohle=False)
    if nah:                                                                # Plattenfugen und dunkler Sockelanschluss wie auf dem Foto
        t0, t3 = tunnel["oben"][0][0], tunnel["oben"][-1][0]
        fuge = (0.16, 0.16, 0.155, 1)
        for h in (0.02, 0.92, 1.78):
            for a, b in ((x0, t0), (t3, x1)):
                n.quader("PresseWeiss", R.p((a + b) / 2, y + 0.03 + h, t1 - 0.003), (b - a, 0.05 if h < 0.1 else 0.014, 0.006), R.u, UP, fuge, ("-z",))
            for v0, h0 in ((vorn[0], hint[0]), (vorn[-1], hint[-1])):
                e = 0.05 if h < 0.1 else 0.014
                rein = 0.004 if v0 is vorn[0] else -0.004
                n.vieleck("PresseWeiss", [R.p(v0[0] + rein, y + 0.03 + h - e / 2, 0.02), R.p(h0[0] + rein, y + 0.03 + h - e / 2, t1), R.p(h0[0] + rein, y + 0.03 + h + e / 2, t1), R.p(v0[0] + rein, y + 0.03 + h + e / 2, 0.02)], fuge, doppelt=True)
    l = [(tunnel["oben"][0][0], tunnel["yb"]), (tunnel["oben"][-1][0], tunnel["yb"])] + tunnel["oben"][::-1]
    a, b = l[0][0], l[1][0]
    n.vieleck("BahnTunnel", [R.p(*q, t2) for q in l], (1, 1, 1, 1), [((x - a) / (b - a), 1 - (h - tunnel["yb"]) / 2.5) for x, h in l], R.a)
    boden_bis(n, R, xm - w / 2, xm + w / 2, y + 0.03, 0.7, t1, 0.7)
    boden_bis(n, R, a, b, y + 0.03, t1, t2, 0.5)
    n.quader("PresseNeon", R.p(xm, loch["m"][1] + loch["r"] - 0.22, 1.05), (0.14, 0.07, 1.9), R.u, UP)
    n.quader("PresseLack", R.p(xm, loch["m"][1] + loch["r"] + 0.45, -0.12), (0.12, 0.95, 0.10), R.u, UP, (0.03, 0.07, 0.24, 1))
    if nah:
        n.quader("PresseLack", R.p(xm, y + 2.25, t1 + 0.4), (1.5, 0.28, 0.14), R.u, UP, (0.012, 0.045, 0.21, 1))


def bahnhofsfeld(n, R, L, u, o, farbe, i, y, nah):
    """Zugesetztes Fenster mit Korbbogen: glatter Rahmen, Konsole am Scheitel, Tafeln in den Zwickeln, Brüstung auf Sockelprofil"""
    w, h, kae, br = FELD_B[3] if i is None else FELD_B[i]                  # None: Blendfeld der Westseite, weiß verputzt ohne Wandbild
    xm = L / 2
    loch = segment(xm, w, y + br + kae * w, (h - kae) * w, y + br, 14 if nah else 8)
    if isinstance(n, Schatten):
        schattenfeld(n, R, L, u, o, loch, 0)
        n.quader("BahnStein", R.p(xm, 4.05, -0.2), (0.9, 0.3, 0.4), R.u, UP)
        return
    wand(n, "BahnStein", R, u, o, [loch], farbe)
    tiefe = 0.20 if nah else 0.02
    if nah:
        leibung(n, "BahnStein", R, loch, tiefe, st(0.5, 0.0, 0.8))
    if i is None:
        n.vieleck("BahnPutz", [R.p(*q, tiefe) for q in [(xm - w / 2, loch["yb"]), (xm + w / 2, loch["yb"])] + loch["oben"][::-1]], st(0.45, 0.0, 0.92))
    else:
        bildfeld(n, R, loch, tiefe, "m%d" % i, xm - w / 2, xm + w / 2, loch["yb"], loch["yb"] + h * w)
    top = y + br + h * w
    dunkel = st(0.75, 0.0, 0.8)
    n.quader("BahnStein", R.p(xm, (top + 4.16) / 2 - 0.02, -0.20), (0.72, 4.16 - top + 0.16, 0.40), R.u, UP, st(0.55, 0.0, 0.9), ("-z",))
    if i == 9:                                                             # Schaltkasten vor dem Feld, steht dort wirklich und ist auch im Foto
        n.quader("PresseWeiss", R.p(xm + 1.73, y + 0.79, -0.62), (1.12, 1.52, 0.36), R.u, UP, (0.52, 0.54, 0.51, 1), ("-y",))
        n.quader("PresseDunkel", R.p(xm + 1.73, y + 0.04, -0.62), (1.06, 0.1, 0.32), R.u, UP, (2, 2, 2, 1), ("-y",))
    if not nah:
        return
    n.quader("BahnStein", R.p(xm, top - 0.02, -0.14), (0.52, 0.30, 0.28), R.u, UP, st(0.3, 0.0), ("-z",))
    n.quader("BahnStein", R.p(xm, 4.05, -0.26), (0.9, 0.14, 0.52), R.u, UP, st(0.5, 0.0), ("-z",))
    breit = L - 1.5
    if br > 0.3:
        n.quader("BahnStein", R.p(xm, y + br - 0.10, -0.10), (breit, 0.20, 0.20), R.u, UP, dunkel, ("-z",))
        n.quader("BahnStein", R.p(xm, y + br * 0.5 - 0.15, -0.07), (breit, br * 0.5, 0.14), R.u, UP, dunkel, ("-z", "-y"))
    for vz in (-1, 1):
        x = xm + vz * 2.42
        if w > 6:
            continue
        for bx, by, vor, f in ((1.24, 0.44, 0.05, 0.45), (1.0, 0.24, 0.08, 0.65)):
            n.quader("BahnStein", R.p(x, 3.86, -vor / 2), (bx, by, vor), R.u, UP, st(f, 0.0), ("-z",))
        for a in (0, 1):                                                   # Rahmensteine seitlich, leicht vorstehend
            n.quader("BahnStein", R.p(xm + vz * (w / 2 + 0.15), y + br + 0.55 + a * 1.5, -0.03), (0.28, 0.75, 0.06), R.u, UP, st(0.35 + 0.3 * a, 0.0), ("-z",))


def feld(n, k, a, b, nah, mitte=None, nr=0):
    """Mauerfeld von a bis b mit Bogen in der Mitte"""
    R, L = zwischen(F(k, a), F(k, b))
    ya, yb = wert(TEILE[k][6], a), wert(TEILE[k][6], b)
    y = (ya + yb) / 2
    to = min(oben(k, a), oben(k, b)) - 0.05
    farbe = lambda x, h: (0.72 if h > to - 0.7 else (0.78 if h < y + 0.3 else 1.0), 1.0, 0.7 if h < y + 0.4 else 0.45, 1.0)          # noqa: E731
    u, o = [(0, ya - 0.6), (L, yb - 0.6)], [(0, oben(k, a)), (L, oben(k, b))]
    if mitte is None:
        if isinstance(n, Schatten):
            schattenfeld(n, R, L, u, o, None, 0)
            return
        wand(n, "BahnQuader" if k in GLATT else "BahnBruch" if k == "WN" else "BahnStein", R, u, o, [], farbe)
        return
    xm = (mitte - a) / (b - a) * L
    if k in ("B", "WB"):
        bahnhofsfeld(n, R, L, u, o, farbe, nr if k == "B" else None, y, nah)
        return
    w, hoch, kae = masse(k, L, nr)
    loch = segment(xm, w, y + 0.03 + kae, hoch - kae, y + 0.03, 20 if nah else 12)
    if isinstance(n, Schatten):
        schattenfeld(n, R, L, u, o, loch, np.inf if k == "Q" else 5.0 if nr == 31 or k == "WN" else TIEF.get(nr, 0))
        return
    if k == "WN":
        portal(n, R, L, u, o, farbe, loch, xm, y, w, hoch, nah)
        return
    wand(n, "BahnStein", R, u, o, [loch], farbe)
    x0, x1 = xm - w / 2, xm + w / 2
    if nah:
        keilsteine(n, R, loch, str(nr) if nr and nr != 31 else "")
    if k == "Q":                                                           # Durchgang unter den Gleisen, hinten offen
        for t0, t1, ao in ((0, 2, 0.75), (2, 6, 0.5), (6, 24, 0.32), (24, 27.6, 0.45), (27.6, Q_TIEF, 0.7)):
            leibung(n, "BahnStein" if t0 < 2 else "BahnRuss", R, loch, t1 - t0, st(0.5, GEWOELBE, ao), t0, sohle=False)
            boden_bis(n, R, x0, x1, y + 0.04, max(t0, 0.7), t1, ao)
        H, M = zwischen(F(k, b + 3.6, Q_TIEF), F(k, a - 3.6, Q_TIEF))
        wand(n, "BahnStein", H, [(0, y - 0.8), (M, y - 0.8)], [(0, 4.7), (M, 4.7)], [segment(M / 2, w, y + 0.03 + kae, hoch - kae, y + 0.03, 12)], st(0.5, 1.0))
        n.vieleck("BahnSchotter", [P(k, a - 3.6, Q_OBEN, 0.4), P(k, b + 3.6, Q_OBEN, 0.4), P(k, b + 3.6, Q_OBEN, Q_TIEF + 0.1), P(k, a - 3.6, Q_OBEN, Q_TIEF + 0.1)], (0.9, 0, 0.55, 1), None, UP)
        return
    if nr == 31:
        trichter(n, R, loch, xm, y, w, nah)
        return
    tief = TIEF.get(nr, 0.25 if nah else 0.03)
    if nr in TIEF:
        for t0, t1, ao in ((0, tief * 0.4, 0.75), (tief * 0.4, tief, 0.55)):
            leibung(n, "BahnStein", R, loch, t1 - t0, st(0.5, GEWOELBE, ao), t0, sohle=False)
        boden_bis(n, R, x0, x1, y + 0.03, 0.7, tief, 0.6)
        if nr == 32 and nah:
            fahrradbuegel(n, R, xm, y + 0.03)
    elif nah:
        leibung(n, "BahnStein", R, loch, tief, st(0.45, 0.0, 0.8), sohle=False)
    bildfeld(n, R, loch, tief, str(nr), x0, x1, loch["yb"], loch["yb"] + hoch)


def portal(n, R, L, u, o, farbe, loch, xm, y, w, hoch, nah):
    """Westausgang des Personentunnels: neuer Sandstein mit Schlussstein in der alten Bruchsteinmauer. Der Blick in den Tunnel ist ab 5 m ein Bild"""
    wand(n, "BahnBruch", R, u, o, [loch], farbe)
    x0, x1 = xm - w / 2, xm + w / 2
    a, b, top = x0 - 0.78, x1 + 0.78, y + 4.55
    wand(n, "BahnQuader", R, [(a, y - 0.4), (b, y - 0.4)], [(a, top), (b, top)], [loch], st(0.15, 1.0, 0.95), -0.12)
    n.quader("BahnQuader", R.p(xm, top + 0.02, -0.06), (b - a + 0.16, 0.22, 0.34), R.u, UP, st(0.3, 0.0), ("-z",))
    for x in (a, b):                                                       # Wangen des vorstehenden Rahmens
        n.quader("BahnQuader", R.p(x, (y - 0.4 + top) / 2, -0.055), (0.02, top - y + 0.4, 0.13), R.u, UP, st(0.3, 0.0), ("-z", "-y"))
    if nah:
        n.quader("BahnQuader", R.p(xm, y + hoch + 0.36, -0.2), (0.52, 0.78, 0.2), R.u, UP, st(0.2, 0.0), ("-z",))
        n.quader("PresseNeon", R.p(xm, y + hoch - 0.12, 2.6), (0.14, 0.06, 1.5), R.u, UP)
    leibung(n, "BahnQuader", R, loch, 1.3, st(0.25, GEWOELBE, 0.75), -0.12, sohle=False)
    for t0, t1, g in ((1.18, 3.0, 0.42), (3.0, 5.0, 0.30)):
        leibung(n, "PresseWeiss", R, loch, t1 - t0, (g, g, g * 0.96, 1.0), t0, sohle=False)
    l = [(x0, loch["yb"]), (x1, loch["yb"])] + loch["oben"][::-1]
    n.vieleck("BahnTunnel", [R.p(*q, 5.0) for q in l], (1, 1, 1, 1), [((x - x0) / w, 1 - (h - loch["yb"]) / hoch) for x, h in l], R.a)
    boden_bis(n, R, x0, x1, y + 0.03, 0.7, 5.0, 0.6)


def turm(nah):
    """Turm an der Nordwestecke des Bahnhofsgeschosses, rund 25 m hoch. Maße aus einem Foto von der Seminarstraße, Maßstab ist die Teilung der Blendfelder"""
    n = Netz()
    ux = achse("WB", 0.5)
    m = P("WB", -1.6, 0.0, 0.5)
    y = wert(TEILE["WB"][6], 0.0)
    kasten = lambda mat, lo, hi, g, f, ohne=(): n.quader(mat, m + UP * (lo + hi) / 2, (g, hi - lo, g), ux, UP, f, ohne)          # noqa: E731
    dunkel, sims = st(0.75, 0.0, 0.9), st(0.7, 0.0, 0.85)
    kasten("BahnBosse", y - 0.6, 4.25, 4.1, dunkel, ("-y", "+y"))
    kasten("BahnStein", 4.1, 4.55, 5.0, sims)                              # Umgang auf Höhe der Gleise
    kasten("BahnBosse", 4.55, 12.6, 3.7, dunkel, ("-y", "+y"))
    kasten("BahnStein", 12.6, 12.95, 4.25, sims)
    kasten("BahnBosse", 12.95, 16.3, 3.45, dunkel, ("-y", "+y"))
    kasten("BahnStein", 16.3, 16.6, 3.95, sims)
    kasten("BahnBosse", 16.6, 19.7, 3.1, dunkel, ("-y", "+y"))
    kasten("BahnStein", 19.7, 20.1, 3.8, sims)
    e = eins(ux)
    w = np.cross(e, UP)
    if nah:
        for h in np.arange(y + 0.9, 12.0, 0.9):                            # vorstehende Ecklagen
            if 3.7 < h < 5.0:
                continue
            g = 4.1 if h < 4.0 else 3.7
            for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                n.quader("BahnBosse", m + UP * h + (e * i + w * j) * (g / 2 - 0.42), (0.98, 0.46, 0.98), ux, UP, st(z.uniform(0.5, 0.95), 0.0, 0.95))
        for d, q in ((e, w), (-e, w), (w, e), (-w, e)):                    # Wappentafel auf jeder Seite
            n.quader("BahnStein", m + UP * 14.6 + d * 1.74, (1.3, 1.9, 0.12), np.cross(UP, d), UP, st(0.2, 0.0), ("-z",))
            n.quader("BahnStein", m + UP * 14.6 + d * 1.80, (0.9, 1.3, 0.14), np.cross(UP, d), UP, st(0.55, 0.0), ("-z",))
        c = Netz()
        linie = [m + UP * 4.55 + (e * i + w * j) * 2.42 for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))]
        gelaender(c, "PresseLack", linie, 1.0, 2.4, 0.17, 0, (1.0,), 0.018)
        for mat, l in c.teile.items():
            for p, q, r, f in l:
                n._rein(mat, p, q, r, np.repeat(np.array(LACK)[None], len(p), 0))
    k = [(e * i + w * j) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    haube = ((20.1, 1.62), (20.7, 1.52), (21.4, 1.28), (22.0, 0.92), (22.4, 0.52), (22.9, 0.46))
    for (h0, r0), (h1, r1) in zip(haube, haube[1:]):
        for p, q in zip(k, k[1:] + k[:1]):
            n.vieleck("PresseKupfer", [m + p * r0 + UP * h0, m + q * r0 + UP * h0, m + q * r1 + UP * h1, m + p * r1 + UP * h1], st(0.5, 0.0))
    n.vieleck("PresseKupfer", [m + p * 0.46 + UP * 22.9 for p in k], st(0.5, 0.0), None, UP)
    return n


# Betonwand zwischen Könneritzstraße und Parkplatz südlich der Jahnstraße: Lage aus der Karte, Ausführung angenommen (kein Foto)
HOF = [[(-562.9, -143.4), (-663.9, -110.3)], [(-665.8, -109.7), (-675.3, -106.9), (-677.4, -135.4), (-675.4, -149.9), (-660.0, -187.3), (-643.0, -224.2)]]
HOF_Y = [[(0, 0.0), (40, 0.26), (75, 0.4), (106.3, 0.0)], [(0, -0.12), (9.9, -0.22), (38.5, -0.45), (53, -0.6), (70, -0.68), (93, -0.74), (134, -0.88)]]
HOF_H = 1.9


def hofwand(nah, koll=False):
    """Fertigteile von 3 m mit Pfosten und Abdeckplatte, der Kopf folgt dem Gelände in Stufen"""
    n = Netz()
    for l, hh in zip(HOF, HOF_Y):
        s = 0.0
        for p, q in zip(l, l[1:]):
            R, L = zwischen(p, q)
            m = max(1, round(L / 3.0))
            for i in range(m):
                a, b = L * i / m, L * (i + 1) / m
                y = wert(hh, s + (a + b) / 2)
                top = y + HOF_H
                f = (1, 0, 0, 1) if koll else st(z.uniform(0.35, 0.75), 0.0, 0.95)
                n.quader("k" if koll else "BahnBeton", R.p((a + b) / 2, (y - 0.5 + top) / 2, 0), (b - a, top - y + 0.5, 0.18), R.u, UP, f, ("-y",))
                if koll:
                    continue
                n.quader("BahnBeton", R.p((a + b) / 2, top + 0.035, 0), (b - a, 0.07, 0.30), R.u, UP, st(0.35, 0.0))
                if nah:
                    n.quader("BahnBeton", R.p(a, (y - 0.4 + top) / 2, 0), (0.22, top - y + 0.4, 0.26), R.u, UP, st(z.uniform(0.4, 0.7), 0.0, 0.85), ("-y",))
                    for vz in (-1, 1):                                     # Spritzwasserrand
                        n.quader("BahnBeton", R.p((a + b) / 2, y + 0.06, vz * 0.10), (b - a, 0.36, 0.03), R.u, UP, st(0.95, 0.0, 0.6), ("-y",))
            s += L
    return n


def bossenpfeiler(n, k, s, nah):
    """Pilaster des Bahnhofsgeschosses aus dunklen Bossenquadern"""
    yb = wert(TEILE[k][6], s)
    ux = achse(k, s)
    n.quader("BahnBosse", P(k, s, (yb - 0.6 + 4.0) / 2, -0.14), (1.45, 4.6 - yb, 0.28), ux, UP, st(0.6, 0.0, 0.8), ("-y", "+y", "-z"))
    n.quader("BahnStein", P(k, s, 3.98, -0.24), (1.7, 0.22, 0.48), ux, UP, st(0.6, 0.0), ("-z",))
    if not nah:
        return
    n.quader("BahnStein", P(k, s, yb + 0.28, -0.24), (1.7, 0.95, 0.48), ux, UP, st(0.8, 0.0, 0.8), ("-z", "-y"))
    y, j = yb + 0.80, 0
    while y + 0.55 < 3.9:
        n.quader("BahnBosse", P(k, s, y + 0.27, -0.21), (1.55, 0.47, 0.42), ux, UP, st(z.uniform(0.2, 0.8), 0.0, 0.95), ("-z",))
        y += 0.56
        j += 1


def ueber(k, p, q):
    """So viel weiter reicht der Randweg über den tiefen Bögen zu den Gleisen"""
    m = (p + q) / 2
    return 3.6 if k == "IV" and 90.0 < m < 120.0 else 3.6 if k == "WN" and abs(m - PORTAL) < 8.0 else 1.2 if k == "I" and m > 42.0 else 0.0


def teilung(k):
    a, b, m0, d, m = TEILE[k][:5]
    return [m0 + d * i for i in range(m)], [max(a, m0 - d / 2)] + [m0 + d * (i + 0.5) for i in range(m - 1)] + [min(b, m0 + d * (m - 0.5))]


def abschnitt(k, nah, von=0, bis=99, n=None):
    """Felder von bis bis eines Abschnitts, beide Enden mit Wange, wenn dort keine Mauer anschließt"""
    n = Netz() if n is None else n
    a, b, _, _, m, kranz = TEILE[k][:6]
    mitten, grenzen = teilung(k)
    bis = min(bis, m)
    for i in range(von, bis):
        feld(n, k, grenzen[i], grenzen[i + 1], nah, None if k in GLATT or k == "WN" and abs(mitten[i] - PORTAL) > 1 else mitten[i], NUMMER[k] + i if k in NUMMER else (i if k == "B" else 0))
    sa, sb = grenzen[von], grenzen[bis]
    if von == 0 and a < sa - 0.05:
        feld(n, k, a, sa, nah)
        sa = a
    if bis == m and b > sb + 0.05:
        feld(n, k, sb, b, nah)
        sb = b
    stellen = [min(max(grenzen[i], a + 0.7), b - 0.7) for i in range(von, bis + 1) if (i > von or i == 0) and k != "Q"]
    kanzeln = [s for q, s in KANZEL if q == k and sa <= s < sb]
    for s in stellen:
        if k == "B" or k in WESTEN:
            bossenpfeiler(n, k, s, nah)
            if k in WESTEN:                                                # Postament aus neuem Sandstein im Geländer
                n.quader("BahnQuader", P(k, s, OBEN + 0.56, 0.12), (1.45, 1.12, 0.55), achse(k, s), UP, st(0.15, 0.0), ("-y",))
                n.quader("BahnQuader", P(k, s, OBEN + 1.17, 0.12), (1.7, 0.14, 0.78), achse(k, s), UP, st(0.3, 0.0))
        elif k in ("IV", "V"):
            nordpfeiler(n, k, s, nah)
        elif k not in GLATT:
            pfeiler(n, k, s, nah)
    for s in kanzeln:
        if k in GLATT:
            pfeiler(n, k, s, nah, 3.6, 0.35, None, False, "BahnQuader")
        kanzel(n, k, s, nah)
    if k == "S0":
        for s in TAFELN:
            if sa <= s < sb:
                y = wert(TEILE[k][6], s)
                n.quader("PresseLack", P(k, s, y + 2.45, -0.09), (2.5, 3.5, 0.18), achse(k, s), UP, (0.03, 0.03, 0.03, 1), ("-z",))
                n.quader("PressePutzgrau", P(k, s, y + 2.45, -0.19), (2.3, 3.3, 0.02), achse(k, s), UP, st(0.4, 0.0), ("-z",))
    for q, e in (("IV", b - 1.15), ("V", a + 1.15), ("N", a + 1.15), ("WN", a + 1.15), ("WB", b - 1.15)):
        if q == k and sa <= e < sb:
            eckpfeiler(n, k, e, nah)
    ss = sorted({sa, sb, *[g for g in grenzen if sa < g < sb], *([q for q in ZUG[k][1] if sa < q < sb] if k in ZUG else [])})
    hell, stein_ = st(0.25, 0.0), st(0.4, 0.0)
    if kranz == "platte":                                                  # auskragende Betonplatte mit schräger Untersicht
        strang(n, "BahnBeton", k, ss, [(0.0, -0.62), (-0.42, -0.62), (-1.22, -0.27), (-1.22, 0.0), (0.45, 0.0), (0.45, -0.7)] if nah else [(0.0, -0.5), (-1.22, -0.27), (-1.22, 0.0), (0.45, 0.0), (0.45, -0.7)], hell)
        rand, fuss = -1.12, 0.0
        for s in stellen if k not in GLATT else [g for g in np.arange(6.0, b, 12.0) if sa <= g < sb]:             # Betonpfosten im Geländer über jedem Pfeiler
            if all(abs(s - q) > 2.6 for q in kanzeln):
                n.quader("BahnBeton", P(k, s, oben(k, s) + 0.54, -1.04), (1.0, 1.08, 0.30), achse(k, s), UP, st(0.35, 0.0), ("-y",))
    else:                                                                  # Steingesims mit niedriger Brüstung
        h = 0.95 if k == "B" else 0.10 if k in WESTEN else 0.42
        strang(n, "BahnStein", k, ss, [(0.0, -0.45), (-0.2, -0.38), (-0.38, -0.12), (-0.38, 0.0), (-0.02, 0.05), (-0.02, h)] if nah else [(0.0, -0.45), (-0.38, -0.12), (-0.38, 0.0), (-0.02, 0.05), (-0.02, h)], stein_)
        strang(n, "BahnBeton", k, ss, [(-0.02, h), (-0.08, h), (-0.08, h + 0.12), (0.42, h + 0.12), (0.42, h), (0.40, h), (0.40, -0.7)], hell)
        rand, fuss = 0.17, h + 0.12
    linie = [P(k, s, oben(k, s) + fuss, rand) for s in ss]
    if nah and k != "B":
        c = Netz()
        gelaender(c, "PresseLack", linie, 1.0 if fuss < 0.1 else 0.85 if k in WESTEN else 0.62, 2.4, 0.17, 0, (1.0,), 0.018)
        for mat, l in c.teile.items():                                     # Lack trägt die Farbe im Eckpunkt
            for p, q, r, f in l:
                n._rein(mat, p, q, r, np.repeat(np.array(LACK)[None], len(p), 0))
    elif not nah and k != "B":
        for h in (0.12, 1.0 if fuss < 0.1 else 0.85 if k in WESTEN else 0.62):
            n.zug("PresseLack", [p + UP * h for p in linie], kasten_profil(0.05, 0.05), farbe=LACK, enden=False)
    # Randweg und Schotter bis unter das erste Gleis: Das Geländeraster fällt erst dahinter ab, über den tiefen Bögen 31 und 32 später
    g = TEILE[k][7]
    for p, q in zip(ss, ss[1:]):
        weit = ueber(k, p, q)
        for (t0, d0), (t1, d1) in (((0.40, 0.02), (5.6 + weit, 0.02)), ((5.6 + weit, 0.02), (7.2 + weit, -0.35))):
            n.vieleck("BahnSchotter", [P(k, p, wert(g, p) + d0, t0), P(k, q, wert(g, q) + d0, t0), P(k, q, wert(g, q) + d1, t1), P(k, p, wert(g, p) + d1, t1)], (0.9, 0, 0.55, 1), None, None if d0 != d1 else UP)
    vorn = {"A": 0.9, "IV": 2.4, "B": 2.2, "WN": 0.7, "WB": 0.9}.get(k, 1.5)                      # Pflasterstreifen am Mauerfuß
    for p, q in zip(ss, ss[1:]):
        y0, y1 = wert(TEILE[k][6], p) + 0.03, wert(TEILE[k][6], q) + 0.03
        n.vieleck("BahnPflaster", [P(k, p, y0, -vorn), P(k, q, y1, -vorn), P(k, q, y1, 0.75), P(k, p, y0, 0.75)], (0.85, 1, 0.55, 1), [(p, -vorn), (q, -vorn), (q, 0.75), (p, 0.75)], UP)
        n.vieleck("BahnPflaster", [P(k, p, y0 - 0.25, -vorn), P(k, q, y1 - 0.25, -vorn), P(k, q, y1, -vorn), P(k, p, y0, -vorn)], (0.7, 0, 0.6, 1))
    for s, vz in (((sa, -1),) if von == 0 and k in ("A", "III", "B", "V", "N", "WN") else ()) + (((sb, 1),) if bis == m and k in ("II", "III", "IV", "V", "N", "WB") else ()):
        y0, y1 = wert(TEILE[k][6], s) - 0.6, oben(k, s) - 0.02              # Wange am offenen Ende
        q = [P(k, s, y0, 0.0), P(k, s, y0, 7.0), P(k, s, y1, 7.0), P(k, s, y1, 0.0)]
        n.vieleck("BahnStein", q if vz > 0 else q[::-1], st(0.6), [(0, y0), (7, y0), (7, y1), (0, y1)] if vz > 0 else [(0, y1), (7, y1), (7, y0), (0, y0)])
    return n


# --- Bahnhof Dresden Mitte -------------------------------------------------------------------------------------------------------------------
# Zwei Inselbahnsteige. Kanten nach den Gleisachsen der Karte (Achse + 1,65 m), Dachlage und Dachform (außen 9,9, Mitte 9,3) aus DOM1
STEIG = (((6.1, 15.55), (5.1, 14.55)), ((23.4, 32.0), (22.45, 30.4)))
STEIG_Y = 5.26


def steig(i, lauf, q):
    """Lage auf Bahnsteig i: lauf in Metern ab Südende (s = 14 im Bahnhofsabschnitt), q von 0 (Kante zur Straße) bis 1"""
    s = 14.0 + lauf
    (a, b), (c, d) = STEIG[i]
    pb, pi = F("B", min(s, 92.0), a + (b - a) * q), F("IV", max(s - 108.0, 2.0), c + (d - c) * q)
    if s <= 92.0:
        return pb
    if s >= 110.0:
        return pi
    return pb + (pi - pb) * (s - 92.0) / 18.0


def SP3(i, l, q, y):
    a = steig(i, l, q)
    return v(a[0], y, a[1])


def bahnhof(nah):
    n = Netz()
    ls = [0, 13, 26, 39, 52, 65, 78, 96, 110, 124, 138, 152, 166]
    dach = (14.0, 104.0)
    breit = lambda i, l: float(np.linalg.norm(SP3(i, l, 1, 0) - SP3(i, l, 0, 0)))      # noqa: E731   Platten laufen mit der Bahnsteigkante
    licht = lambda l: 1.0 if dach[0] - 2 < l < dach[1] else 0.0             # noqa: E731   nachts hell, bei Regen trocken unter dem Dach
    for i in (0, 1):
        for a, b in zip(ls, ls[1:]):
            la, lb = licht(a), licht(b)
            n.vieleck("BahnSteig", [SP3(i, a, 0, STEIG_Y), SP3(i, b, 0, STEIG_Y), SP3(i, b, 1, STEIG_Y), SP3(i, a, 1, STEIG_Y)],
                      [(0.24, 1, 0, la), (0.24, 1, 0, lb), (0.24, 1, 0, lb), (0.24, 1, 0, la)], [(a, 0), (b, 0), (b, breit(i, b)), (a, breit(i, a))], UP)
            for q, vz in ((0, 1), (1, -1)):
                e = [SP3(i, a, q, 4.0), SP3(i, b, q, 4.0), SP3(i, b, q, STEIG_Y), SP3(i, a, q, STEIG_Y)]
                n.vieleck("BahnBeton", e if vz > 0 else e[::-1], (0.6, 0, 0.6, 1))
                for x0, x1, f in ((0.05, 0.057, 0), (0.085, 0.096, 1)):           # Leitstreifen
                    w = [x0, x1] if q == 0 else [1 - x1, 1 - x0]
                    n.vieleck("BahnSteig", [SP3(i, a, w[0], STEIG_Y + 0.012), SP3(i, b, w[0], STEIG_Y + 0.012), SP3(i, b, w[1], STEIG_Y + 0.012), SP3(i, a, w[1], STEIG_Y + 0.012)],
                              [(0.58, 0, 0, la), (0.58, 0, 0, lb), (0.58, 0, 0, lb), (0.58, 0, 0, la)], None, UP)
        for l, vz in ((0, -1), (166, 1)):
            e = [SP3(i, l, 0, 4.0), SP3(i, l, 1, 4.0), SP3(i, l, 1, STEIG_Y), SP3(i, l, 0, STEIG_Y)]
            n.vieleck("BahnBeton", e if vz > 0 else e[::-1], (0.6, 0, 0.6, 1))
        # Schmetterlingsdach: zwei leichte Flügel, Rinne in der Mitte
        dl = np.linspace(*dach, 11)
        prof = [(-0.02, 9.92), (0.5, 9.32), (1.02, 9.92)]
        for a, b in zip(dl, dl[1:]):
            for (q0, y0), (q1, y1) in zip(prof, prof[1:]):
                e = [SP3(i, a, q0, y0), SP3(i, b, q0, y0), SP3(i, b, q1, y1), SP3(i, a, q1, y1)]
                n.vieleck("PresseAlu", e, (0.85, 0.85, 0.85, 1))
                n.vieleck("BahnSteig", [p - UP * 0.10 for p in e[::-1]], (0.36, 0, 0, 1))
            for q, z in ((0.26, 1), (0.74, -1)):                           # Leuchtenbänder unter beiden Flügeln
                yb = 9.32 + 0.6 * abs(q - 0.5) / 0.52 - 0.125
                n.vieleck("BahnSteig", [SP3(i, a + 0.6, q - 0.008, yb), SP3(i, a + 0.6, q + 0.008, yb), SP3(i, b - 0.6, q + 0.008, yb), SP3(i, b - 0.6, q - 0.008, yb)], (0.5, 0, 1, 1), None, -UP, doppelt=True)
            for q, vz in ((-0.02, 1), (1.02, -1)):
                e = [SP3(i, a, q, 9.76), SP3(i, b, q, 9.76), SP3(i, b, q, 9.95), SP3(i, a, q, 9.95)]
                n.vieleck("PresseLack", e if vz > 0 else e[::-1], (0.05, 0.08, 0.10, 1), doppelt=True)
        for l, vz in ((dach[0], -1), (dach[1], 1)):
            for (q0, y0), (q1, y1) in zip(prof, prof[1:]):
                e = [SP3(i, l, q0, y0 - 0.16), SP3(i, l, q1, y1 - 0.16), SP3(i, l, q1, y1 + 0.03), SP3(i, l, q0, y0 + 0.03)]
                n.vieleck("PresseLack", e, (0.05, 0.08, 0.10, 1), doppelt=True)
        dunkel = (0.035, 0.045, 0.05, 1)
        for l in np.arange(dach[0] + 4, dach[1], 9.1):                      # Stützen mit zwei Auslegern
            n.zug("PresseLack", [SP3(i, l, 0.5, STEIG_Y), SP3(i, l, 0.5, 9.2)], kasten_profil(0.24, 0.24), v(1, 0, 0), farbe=dunkel, enden=False)
            for q, y in ((0.06, 9.72), (0.94, 9.72)):
                n.zug("PresseLack", [SP3(i, l, 0.5, 8.85), SP3(i, l, q, y)], kasten_profil(0.10, 0.18), farbe=dunkel, enden=False)
        for l in (24.0, 58.0, 92.0):                                       # Stationsschilder quer und Treppenabgänge
            R, L = zwischen(steig(i, l, 0.34), steig(i, l, 0.66))
            for vz in (0, 1):
                Q = R if vz == 0 else zwischen(steig(i, l, 0.66), steig(i, l, 0.34))[0]
                if vz == 0:
                    n.quader("PresseLack", Q.p(L / 2, 8.15, 0.0), (L, 0.5, 0.10), Q.u, UP, (0.012, 0.045, 0.21, 1))
                if nah:
                    weiss(n, Q, "DRESDEN", L / 2 - 1.3, L / 2 + 0.22, 8.03, 8.28, -0.055, 0.03, 0.01)
                    weiss(n, Q, "MITTE", L / 2 + 0.38, L / 2 + 1.32, 8.03, 8.28, -0.055, 0.03, 0.01)
        for l in (36.0, 74.0):
            a, b = steig(i, l, 0.36), steig(i, l + 7.5, 0.36)
            c, d = steig(i, l, 0.64), steig(i, l + 7.5, 0.64)
            for p, q in ((a, b), (d, c), (b, d)):                          # Brüstung aus Glas in dunklem Rahmen
                R, L = zwischen(p, q)
                n.quader("PresseLack", R.p(L / 2, STEIG_Y + 1.02, 0), (L, 0.07, 0.07), R.u, UP, dunkel)
                n.quader("PresseLack", R.p(L / 2, STEIG_Y + 0.30, 0), (L, 0.60, 0.05), R.u, UP, (0.06, 0.10, 0.11, 1))
            n.vieleck("PresseDunkel", [v(p[0], STEIG_Y + 0.02, p[1]) for p in (a, b, d, c)], (1, 1, 1, 1), None, UP)
        for l in (20.0, 50.0, 66.0, 96.0):                                 # Bänke
            for h, t, dy in ((0.45, 0.5, 0.06), (0.8, 0.06, 0.4)):
                R, L = zwischen(steig(i, l, 0.5), steig(i, l + 2.4, 0.5))
                n.quader("PresseLack", R.p(L / 2, STEIG_Y + h, 0.0), (L, dy, t), R.u, UP, (0.03, 0.06, 0.14, 1))
            for x in (0.35, L - 0.35):
                n.quader("PresseLack", R.p(x, STEIG_Y + 0.40, 0.0), (0.06, 0.80, 0.06), R.u, UP, dunkel, ("-y",))
    # Breiter Bossenpfeiler am Nordende des Bahnhofsgeschosses mit Postament. Der Turm steht an der Westseite (turm)
    a, b = F("B", 100.4), F("B", 101.4)
    ux = v(b[0] - a[0], 0, b[1] - a[1])
    m = P("B", 101.3, 0, 0.75)
    n.quader("BahnBosse", m + UP * 0.95, (2.6, 6.5, 2.6), ux, UP, st(0.7, 0.0, 0.85), ("-y", "+y"))
    for lo, hi, g in ((4.15, 4.55, 3.1), (4.55, 5.75, 2.3), (5.75, 5.93, 2.65)):
        n.quader("BahnStein", m + UP * (lo + hi) / 2, (g, hi - lo, g), ux, UP, st(0.5, 0.0), ("-y",) if g < 2.5 else ())
    return n


def kollision():
    """Mauerflucht, Randweg, Pfeiler und die begehbaren Bögen"""
    n = Netz()
    f = (1, 0, 0, 1)
    for k in TEILE:
        a, b = TEILE[k][:2]
        _, g = teilung(k)
        ss = sorted({a, b, *[x for x in g if a < x < b]})
        y = lambda s: wert(TEILE[k][6], s)                                 # noqa: E731
        o = lambda s: wert(TEILE[k][7], s)                                 # noqa: E731
        for p, q in zip(ss, ss[1:]):
            nr = NUMMER[k] + round((p - g[0]) / TEILE[k][3]) if k in NUMMER and p >= g[0] - 0.1 and q <= g[-1] + 0.1 else 0
            tief = 5.0 if k == "WN" and p < PORTAL < q else {31: 5.0}.get(nr, TIEF.get(nr, 0.0))
            if k == "Q" or tief:                                           # offen: Wandstücke links und rechts, Seiten und Rückwand des Bogens
                R, L = zwischen(F(k, p), F(k, q))
                w, hoch, _ = masse(k, L, nr)
                x0, x1, u, t = L / 2 - w / 2, L / 2 + w / 2, y(p) - 0.8, tief or Q_TIEF
                seiten = [((0, 0), (x0, 0)), ((x1, 0), (L, 0))]
                if nr == 31:
                    c0, c1, e0, e1 = L / 2 - 4.15, L / 2 + 4.15, L / 2 - 2.15, L / 2 + 2.15
                    seiten += [((x0, 0), (c0, 2.3)), ((c0, 2.3), (e0, 2.3)), ((e0, 2.3), (e0, t)), ((e1, t), (e1, 2.3)), ((e1, 2.3), (c1, 2.3)), ((c1, 2.3), (x1, 0))]
                else:
                    seiten += [((x0, 0), (x0, t)), ((x1, t), (x1, 0))]
                if tief:
                    m = 2.15 if nr == 31 else w / 2
                    seiten.append(((L / 2 - m, t), (L / 2 + m, t)))
                for (xa, ta), (xb, tb) in seiten:
                    n.vieleck("k", [R.p(xa, u, ta), R.p(xb, u, tb), R.p(xb, OBEN, tb), R.p(xa, OBEN, ta)], f)
                n.vieleck("k", [R.p(0, u + 0.8 + hoch, 0), R.p(L, u + 0.8 + hoch, 0), R.p(L, OBEN + 1.0, 0), R.p(0, OBEN + 1.0, 0)], f)
            else:
                n.vieleck("k", [P(k, p, y(p) - 0.8, 0.0), P(k, q, y(q) - 0.8, 0.0), P(k, q, oben(k, q) + 1.0, 0.0), P(k, p, oben(k, p) + 1.0, 0.0)], f)
            hinten = 7.2 + ueber(k, p, q)
            n.vieleck("k", [P(k, p, o(p) + 0.02, 0.0), P(k, q, o(q) + 0.02, 0.0), P(k, q, o(q) + 0.02, hinten), P(k, p, o(p) + 0.02, hinten)], f)
        for s in g if k not in GLATT and k != "Q" else ():
            s = min(max(s, a + 0.7), b - 0.7)
            breit, vor = {"B": (1.55, 0.45), "WN": (1.55, 0.45), "WB": (1.55, 0.45), "IV": (2.5, 0.9), "V": (2.5, 0.9)}.get(k, (1.5, 0.62))
            n.quader("k", P(k, s, 1.0, -vor / 2), (breit, 6.0, vor), achse(k, s), UP, f, ("-y", "-z"))
        for s in (() if k in ("I", "Q") else (b,)) + (() if k in ("Q", "II") else (a,)):
            n.vieleck("k", [P(k, s, -2.4, 0.0), P(k, s, -2.4, 7.0), P(k, s, oben(k, s), 7.0), P(k, s, oben(k, s), 0.0)], f)
    n.vieleck("k", [P("Q", -3.6, Q_OBEN, 0.0), P("Q", Q_LANG + 3.6, Q_OBEN, 0.0), P("Q", Q_LANG + 3.6, Q_OBEN, Q_TIEF), P("Q", -3.6, Q_OBEN, Q_TIEF)], f)
    ls = [0, 13, 26, 39, 52, 65, 78, 96, 110, 124, 138, 152, 166]
    for i in (0, 1):
        for p, q in zip(ls, ls[1:]):
            n.vieleck("k", [SP3(i, p, 0, STEIG_Y), SP3(i, q, 0, STEIG_Y), SP3(i, q, 1, STEIG_Y), SP3(i, p, 1, STEIG_Y)], f, None, UP)
            for w in (0, 1):
                n.vieleck("k", [SP3(i, p, w, 4.0), SP3(i, q, w, 4.0), SP3(i, q, w, STEIG_Y), SP3(i, p, w, STEIG_Y)], f)
        for l in np.arange(18.0, 104.0, 9.1):
            n.quader("k", SP3(i, l, 0.5, 7.2), (0.3, 4.0, 0.3), (1, 0, 0), UP, f)
    n.quader("k", P("B", 101.3, 2.0, 0.75), (2.7, 8.0, 2.7), achse("B", 101.0), UP, f)
    n.quader("k", P("WB", -1.6, 10.0, 0.5), (4.1, 25.0, 4.1), achse("WB", 0.5), UP, f)
    for mat, l in hofwand(False, True).teile.items():
        for e in l:
            n._rein(mat, *e)
    return n


if __name__ == "__main__":
    k = {}
    bau = [("sued_a", "A", 0, 7), ("sued_b", "A", 7, 14), ("sued_c", "A", 14, 20), ("sued_d", "S0", 0, 9), ("teil1", "I", 0, 6), ("durchgang", "Q", 0, 1), ("teil2", "II", 0, 7), ("teil3a", "III", 0, 5),
           ("teil3b", "III", 5, 10), ("mitte", "B", 0, 13), ("teil4a", "IV", 0, 5), ("teil4b", "IV", 5, 10), ("teil5", "V", 0, 8), ("nord", "N", 0, 7),
           ("west_a", "WN", 0, 5), ("west_b", "WN", 5, 10), ("west_c", "WB", 0, 13)]
    for name, t, a, b in bau:
        for stufe in ("nah", "fern"):
            z.seed(name)
            k["%s_%s" % (name, stufe)] = abschnitt(t, stufe == "nah", a, b)
        k[name + "_schatten"] = abschnitt(t, False, a, b, Schatten()).fertig()
    for stufe in ("nah", "fern"):
        k["steige_%s" % stufe] = bahnhof(stufe == "nah")
        k["turm_%s" % stufe] = turm(stufe == "nah")
        z.seed("hof")
        k["hofwand_%s" % stufe] = hofwand(stufe == "nah")
    k["teil1_kollision"] = kollision()
    schreibe(str(ZIEL / "bahnboegen.glb"), k)
    # Boden: je Abschnitt Stützpunkte [x, z, Boden, Krone] alle 4 m, dazu Grenze der Absenkung und Breite davor
    boden = []
    for t, w in TEILE.items():
        m = int(np.ceil((w[1] - w[0]) / 4.0))
        boden.append({"name": t, "auf": OFFEN.get(t, (0, 0)), "grenze": w[8], "vor": w[9], "punkte": [[round(float(c), 3) for c in (*F(t, s), wert(w[6], s), wert(w[7], s))] for s in np.linspace(w[0], w[1] + (0.8 if t == "B" else 0.0), m + 1)]})
    # Mulden: So tief liegt der Boden in den begehbaren Bögen (Umriss und Höhe), der Randweg des Modells deckt sie oben ab. Das sichtbare Gelände mittelt
    # über benachbarte Stützstellen, erst 2,2 m neben der Wand ragt keine Spitze mehr durch
    ecke = lambda t, s0, s1, t1, y: {"y": round(y, 3), "p": [[round(float(c), 3) for c in F(t, s, q)] for s, q in ((s0, -0.6), (s1, -0.6), (s1, t1), (s0, t1))]}          # noqa: E731
    mulden = [ecke("Q", Q_LANG / 2 - 7.3, Q_LANG / 2 + 7.3, Q_TIEF + 2.2, -1.41)]
    for nr, t, tief in ((5, "I", 4.6), (6, "I", 4.6), (31, "IV", 7.2), (32, "IV", 6.9)):
        m = TEILE[t][2] + TEILE[t][3] * (nr - NUMMER[t])
        mulden.append(ecke(t, m - 7.3, m + 7.3, tief, wert(TEILE[t][6], m) - 0.02))
    mulden.append(ecke("WN", PORTAL - 4.7, PORTAL + 4.7, 7.2, wert(TEILE["WN"][6], PORTAL) - 0.02))
    # Grün: [x, y, z, Größe]. Efeustreifen vor Bogen 1, Strauch rechts vor Bogen 14, Bewuchs auf der Krone nördlich der Magdeburger Straße
    gruen = []
    for s in np.arange(-5.0, 5.1, 0.42):
        gruen.append((*P("I", s, wert(TEILE["I"][6], s) - 0.06, -z.uniform(0.2, 0.65)), z.uniform(0.10, 0.16)))
    for s, t, g in ((4.7, -0.5, 0.38), (5.3, -0.85, 0.46), (4.4, -0.4, 0.26)):
        gruen.append((*P("III", s, wert(TEILE["III"][6], s) - 0.06, t), g))
    for s in np.arange(1.0, 82.0, 1.5):
        if z.random() < 0.75:
            gruen.append((*P("N", s, wert(TEILE["N"][7], s), z.uniform(0.6, 1.5)), z.uniform(0.35, 0.7)))
    for s in np.arange(4.0, LN - 6.0, 2.1):                                # Gebüsch vor der Bruchsteinmauer, am Portal frei
        if abs(s - PORTAL) > 5.5 and z.random() < 0.72:
            gruen.append((*P("WN", s, wert(TEILE["WN"][6], s) - 0.08, -z.uniform(0.9, 3.6)), z.uniform(0.45, 1.15)))
    gruen = [[round(float(c), 2) for c in g] for g in gruen]
    # Regen fällt nicht unter die Gleise und die Bahnsteigdächer: [Mitte x, y, z, Gier, Breite, Höhe, Länge]
    trocken = []
    for t, s, t0, t1, b, y, h in (("Q", Q_LANG / 2, 0.3, Q_TIEF, 10.0, -1.4, 4.0), ("IV", TEILE["IV"][2] + 7 * TEILE["IV"][3], 0.3, 5.0, 10.0, -1.7, 3.6), ("IV", TEILE["IV"][2] + 8 * TEILE["IV"][3], 0.3, 4.7, 10.0, -1.7, 3.6), ("WN", PORTAL, 0.3, 5.0, 4.8, -2.4, 3.3)):
        m, u = P(t, s, y + h / 2, (t0 + t1) / 2), achse(t, s)
        trocken.append((*m, np.degrees(np.arctan2(-u[2], u[0])), b, h, t1 - t0))
    for i in (0, 1):
        a, b = SP3(i, 14.0, 0.5, 0), SP3(i, 104.0, 0.5, 0)
        d = b - a
        trocken.append((*((a + b) / 2 + UP * (STEIG_Y + 2.1)), np.degrees(np.arctan2(d[0], d[2])), float(np.linalg.norm(SP3(i, 59, 1, 0) - SP3(i, 59, 0, 0))), 4.2, float(np.linalg.norm(d))))
    trocken = [[round(float(c), 2) for c in g] for g in trocken]
    steige = [[[round(float(c), 3) for c in steig(i, l, q)] for l, q in [(x, 0.03) for x in (0.6, 78, 96, 165.4)] + [(x, 0.97) for x in (165.4, 96, 78, 0.6)]] for i in (0, 1)]
    json.dump({"mauer": boden, "mulden": mulden, "steige": steige, "gruen": gruen, "trocken": trocken, "hof": [l[0] for l in HOF], "kanzeln": [[round(float(c), 2) for c in F(t, s)] for t, s in KANZEL]}, open(ZIEL / "bahnboegen.json", "w"), separators=(",", ":"))
