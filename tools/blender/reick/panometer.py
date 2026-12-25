"""Gasbehälter II der Gasanstalt Dresden-Reick, heute Panometer: Sandsteinrund von 1878 mit 36 Achsen und flachem Kuppeldach.

Mitte, Halbmesser, Traufe und Dachlinie aus DOM1, Achsteilung und Höhen aus einem eingemessenen Panoramafoto. Nullpunkt: Mitte, Höhen absolut.
"""
import os

import numpy as np

from rund import AUSSEN, ZIEL, Netz, biege, feld, leiste, st, teile, v
from bau import bogen, dreh, eck, fenster, leibung, wand
from lib import schreibe

R0 = 26.2
ACHSE = np.radians(10) * R0               # 4,57 m
W0 = np.radians(121.2)                    # Achse mit Zwillingsfenster über der Tür
DACH = [(27.25, 27.00), (26.0, 27.55), (24.5, 28.10), (22.5, 28.80), (21.5, 29.30), (19.5, 30.75), (17.5, 32.05), (15.5, 33.10), (13.5, 33.90), (11.5, 34.50), (9.5, 35.00), (7.5, 35.45), (4.5, 35.95)]
STEIN = "SandsteinReick"


def alt(x, y):
    return st(float(np.interp(y, [6, 9, 12, 20, 25, 27], [0.65, 0.40, 0.25, 0.25, 0.40, 0.65])))


def achse(stufe, zwilling, tuer, rohr):
    """Eine Achse, x = 0 in der Mitte"""
    n = Netz()
    h, br = ACHSE / 2, 1.80
    xs = teile(-h, h, [1.15, 1.6, 2.4][stufe], (-br, br))
    k = 8 if stufe == 0 else 5
    # Sockel, vorn vor den Pfeilern
    loch = [bogen(0, 1.6, 9.2, 5.0, 0.45, 8)] if tuer else []
    feld(n, STEIN, AUSSEN, xs, 5.0, 10.15, loch, alt, t=-0.30)
    if tuer:
        leibung(n, STEIN, AUSSEN, loch[0], 0.35, st(0.5, 0.0, 0.8), t=-0.30)
        o = loch[0]
        n.vieleck("Eisengrau", [AUSSEN.p(x, y, 0.05) for x, y in [(-.8, 5.0), (.8, 5.0)] + o["oben"][::-1]], (1, 0, 0.5, 1))
    leiste(n, STEIN, xs, [(0.28, 10.05), (0.42, 10.20), (0.42, 10.38), (0.0, 10.55)], st(0.65, 0.0))
    # Erdgeschoss: ein Rundbogenfenster
    unten = bogen(0, 1.1, 13.55, 10.9, None, k)
    feld(n, STEIN, AUSSEN, xs, 10.5, 15.5, [unten], alt)
    # Obergeschoss: Blendbogen zwischen den Pfeilern
    nische = bogen(0, 2 * br, 21.0, 15.95, 1.80, 12 if stufe == 0 else 8)
    feld(n, STEIN, AUSSEN, xs, 15.5, 26.35, [nische], alt)
    tief = 0.28 if stufe < 2 else 0.0
    if stufe < 2:
        leibung(n, STEIN, AUSSEN, nische, tief, st(0.45, 0.0, 0.8))
    if zwilling:
        oben = [bogen(s * 0.50, 0.74, 20.72, 18.4, None, k) for s in (-1, 1)] + [eck(s * 0.50 - .37, s * 0.50 + .37, 16.6, 17.6) for s in (-1, 1)]
    else:
        oben = [bogen(0, 0.88, 20.75, 18.4, None, k), eck(-0.44, 0.44, 16.65, 17.6)]
    grund = [x for x in xs if -br - 1e-4 <= x <= br + 1e-4]
    wand(n, STEIN, AUSSEN, [(x, 15.95) for x in grund], nische["oben"], oben, alt, tief)
    for o, t in [(unten, 0.0)] + [(o, tief) for o in oben]:
        if stufe < 2:
            leibung(n, STEIN, AUSSEN, o, 0.26, st(0.45, 0.0, 0.8), t=t)
        hoch = o["oben"][len(o["oben"]) // 2][1] - o["yb"]
        waag = (12.75,) if o is unten else ((o["yb"] + 0.45 * hoch, o["yb"] + 0.75 * hoch) if hoch > 1.5 else ())
        fenster(n, AUSSEN, o, t + (0.26 if stufe < 2 else 0.0), "Eisen", "GlasHaus" if stufe < 2 else "GlasFern", (0.5,) if stufe < 2 and o is not unten else (), waag if stufe < 2 else (), 0.05, 0.04, stufe, 0.0)
    if stufe == 0:
        # Einfassungen: Sohlbänke, Bogenrahmen aus Werkstein
        for o in [unten] + oben:
            t = 0.0 if o is unten else tief
            x0, x1 = o["oben"][0][0], o["oben"][-1][0]
            n.quader(STEIN, AUSSEN.p((x0 + x1) / 2, o["yb"] - 0.09, t - 0.05), (x1 - x0 + 0.24, 0.18, 0.16), farbe=st(0.55, 0.0), ohne=("-z",))
    if stufe < 2:
        # Bogensteine, abwechselnd hell und rötlich, mit Schlussstein
        m = 13 if stufe == 0 else 7
        w = np.linspace(np.pi, 0, m + 1)
        p = lambda a, r, t: AUSSEN.p((br + r) * np.cos(a), 21.0 + (1.80 + r) * np.sin(a), t)          # noqa: E731
        for i in range(m):
            a, b = w[i], w[i + 1]
            mat, f = ("KlinkerLachs", st(0.5, 0.0)) if i % 2 else (STEIN, st(0.35, 0.0))
            n.vieleck(mat, [p(a, 0, -.05), p(b, 0, -.05), p(b, .46, -.05), p(a, .46, -.05)], f, None, v(0, 0, 1))
            if stufe == 0:
                n.vieleck(mat, [p(a, .46, -.05), p(b, .46, -.05), p(b, .46, 0), p(a, .46, 0)], f)
                n.vieleck(mat, [p(b, 0, -.05), p(a, 0, -.05), p(a, 0, 0), p(b, 0, 0)], f)
        n.quader(STEIN, AUSSEN.p(0, 23.18, -0.12), (0.42, 0.95, 0.24), farbe=st(0.6, 0.0), ohne=("-z",))
        # Gurt unter dem Obergeschoss, zwischen den Pfeilern
        leiste(n, STEIN, grund, [(-tief, 15.62), (0.10, 15.72), (0.10, 15.95), (-tief, 16.05)], st(0.7, 0.0), True)
    # halbe Pfeiler an beiden Seiten
    for s in (-1, 1):
        l, r = sorted((s * br, s * h))
        px = teile(l, r, 0.8)
        for y0, y1, a in ((10.55, 20.55, 0.16),):
            feld(n, STEIN, AUSSEN, px, y0, y1, (), alt, t=-a)
            if stufe < 2:
                n.vieleck(STEIN, [v(s * br, y0, a), v(s * br, y0, 0), v(s * br, y1, 0), v(s * br, y1, a)][::s], st(0.5, 0.0, 0.85), None, v(-s, 0, 0))
        leiste(n, STEIN, [l - (0.10 if s > 0 else 0), r + (0.10 if s < 0 else 0)], [(0.0, 20.45), (0.26, 20.62), (0.26, 20.90), (0.0, 21.02)], st(0.7, 0.0), stufe < 2)
    # Konsolfries, Rundscheibe, Hauptgesims
    if stufe < 2:
        leiste(n, STEIN, xs, [(0.0, 23.78), (0.10, 23.84), (0.10, 23.98), (0.0, 24.02)], st(0.6, 0.0))
        for i in range(6):
            x = (i - 2.5) * ACHSE / 6
            n.quader(STEIN, AUSSEN.p(x, 24.25, -0.11), (0.36, 0.46, 0.22), farbe=st(0.5, 0.0), ohne=("-z", "+y"))
        leiste(n, STEIN, xs, [(0.0, 24.46), (0.26, 24.48), (0.30, 24.68), (0.0, 24.80)], st(0.65, 0.0))
        seg = 14 if stufe == 0 else 8
        a = np.arange(seg) * 2 * np.pi / seg
        for ra, t in ((0.40, 0.03), (0.28, 0.07)):
            n.vieleck(STEIN, [AUSSEN.p(ra * np.cos(q), 25.35 + ra * np.sin(q), -t) for q in a], st(0.55 if ra > .3 else 0.2, 0.0), None, v(0, 0, 1))
        leiste(n, STEIN, xs, [(0.0, 25.92), (0.16, 26.00), (0.16, 26.14), (0.34, 26.28), (0.34, 26.40), (0.0, 26.42)], st(0.7, 0.0))
        for i in range(2 if stufe == 0 else 1):          # Streben unter der Rinne
            n.quader("Eisen", AUSSEN.p((i - .5) * ACHSE / 2 if stufe == 0 else 0, 26.66, -0.55), (0.07, 0.46, 0.80), farbe=(1, 0, 0.5, 1), ohne=("-z",))
    if rohr and stufe < 2:
        n.rohr("Zink", [v(h, 26.95, 0.95), v(h, 26.45, 0.48), v(h, 24.9, 0.40), v(h, 10.7, 0.32), v(h, 10.3, 0.52), v(h, 6.5, 0.42)], 0.075, 6 if stufe == 0 else 4, enden=False)
    return n


def dach(n, stufe):
    seg = [108, 72, 36][stufe]
    m = (0.0, 0.0)
    dreh(n, "Dunkel", m, [(26.2, 26.35), (26.2, 26.85), (27.15, 26.86)], seg, (1, 0, 0.5, 1))          # Luftschlitz unter der Traufe
    dreh(n, "Zink", m, [(27.15, 26.82), (27.27, 26.82), (27.27, 27.02)], seg, (1, 0, 0.5, 1))
    dreh(n, "DachReick", m, DACH if stufe < 2 else DACH[::2], seg, st(0.55, 0.0))
    if stufe == 0:          # Stehfalze zwischen den 36 Dachfeldern
        for k in range(36):
            w = W0 + np.radians(10 * k + 5)
            n.zug("DachReick", [v(r * np.cos(w), y + 0.02, r * np.sin(w)) for r, y in DACH[1:]], [(-0.03, -0.03), (0.03, -0.03), (0.03, 0.04), (-0.03, 0.04)], enden=False, farbe=st(0.5, 0.0))
    s = 12
    dreh(n, "Dunkel", m, [(4.45, 35.85), (4.45, 36.10), (3.30, 38.05)], s, (1, 0, 0.5, 1), False)          # Laterne mit dunklen, schrägen Lamellen
    dreh(n, "DachReick", m, [(3.30, 38.02), (3.50, 38.05), (3.50, 38.22), (0.0, 39.10)], s, st(0.5, 0.0), False)
    if stufe < 2:
        for k in range(12):
            w = 2 * np.pi * k / 12
            n.stab("Zink", v(4.47 * np.cos(w), 36.0, 4.47 * np.sin(w)), v(3.34 * np.cos(w), 38.05, 3.34 * np.sin(w)), [(-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05)], enden=False, farbe=(1, 0, 0.5, 1))
        n.rohr("Eisen", [v(0, 39.0, 0), v(0, 44.2, 0)], 0.05, 5 if stufe == 0 else 3)


def stufe_(s):
    n = Netz()
    for k in range(36):          # nach rechts fällt der Winkel: die Fallrohre sitzen bei 126,2 Grad und dann alle 30 Grad
        w = W0 - np.radians(10 * k)
        n.fuege(biege(achse(s, k % 2 == 0, k == 0, k % 3 == 2), R0, w))
    dach(n, s)
    return n


def kollision():
    n = Netz()
    dreh(n, "Kollision", (0.0, 0.0), [(26.5, 3.0), (26.5, 10.4), (26.25, 10.5), (26.25, 26.4), (27.25, 27.0)] + DACH[1::2] + [(4.4, 36.0), (3.4, 38.1), (0.0, 39.1)], 48, (1, 0, 0.5, 1))
    return n


if __name__ == "__main__":
    schreibe(os.path.join(ZIEL, "panometer.glb"), {"panometer_nah": stufe_(0), "panometer_mittel": stufe_(1), "panometer_fern": stufe_(2), "panometer_kollision": kollision()})
