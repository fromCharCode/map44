"""Talstation der Schwebebahn: Empfangshaus an der Pillnitzer Landstraße mit Vorhalle und Staffelgiebel, Bahnsteighalle dahinter.

Aufruf: python sb_tal.py [ausgabeordner]. Fassadenmaße aus einem frontalen Foto von 2013 (10,5 m Breite aus LoD2 = 527 px), Dach und Halle aus DOM1.
"""
import os
import sys

import numpy as np

import sb_strecke as sb
from bau import (Rahmen, UP, bogen, dreh, eck, fenster, gelaender, hallendach, leibung, leuchten, schrift, st, stirnblende, umlauf, wand, zwischen)
from lib import SCHWEISS, Netz, eins, kasten_profil, schreibe, v
from sb_strecke import AB, D, lage

ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "../../../godot/assets/models/loschwitz")
O = v(6044.8 - 6104.17, 0, -235.9 + 279.06)
F = Rahmen(O, (0.76194, 0.64765))
BR, TI = 5.25, 6.66               # halbe Breite, Tiefe
GEH, TRAUF, FIRST = 3.40, 12.66, 17.25
HALT, NEIG = D["halt_tal"], 0.33
GR = lambda x, t: (F.p(x, 0, t)[0], F.p(x, 0, t)[2])          # noqa: E731
ECK = [GR(-BR, 0), GR(BR, 0), GR(BR, TI), GR(-BR, TI)]


def alt(x, y):
    """Verwitterung: Sockel und Flügelmauern dunkler, der Staffelgiebel zu den Rändern hin fast schwarz"""
    a = 0.34 + 0.34 * np.clip((4.6 - y) / 1.4, 0, 1) + 0.14 * np.clip((abs(x) - 5.6) / 3, 0, 1)
    if y > 12.4 and abs(x) < 2.2:
        a = max(a, 0.62 + 0.3 * np.clip((y - 12.4) / 2.0, 0, 1) - 0.25 * np.clip(1 - abs(x) / 0.9, 0, 1))
    return (1.0, 1.0, float(min(a, 0.95)), 1.0)


def kranz(n, R, o, breite, vor, stufe, mat="Werkstein"):
    """Bogensteine: etwas vorstehender Ring um den oberen Teil einer Öffnung"""
    l = o["oben"]
    m = v(sum(p[0] for p in l) / len(l), 0, 0)[0]
    yk = l[0][1]
    r = (l[-1][0] - l[0][0]) / 2
    for i in range(len(l) - 1):
        q = []
        for x, y in (l[i], l[i + 1]):
            d = np.array([x - m, y - yk]) / r
            q.append(((x, y), (x + d[0] * breite, y + d[1] * breite)))
        (a, A), (b, B) = q
        F0 = st(0.30, 0.0)
        n.vieleck(mat, [R.p(*A, -vor), R.p(*a, -vor), R.p(*b, -vor), R.p(*B, -vor)], F0, None, R.a)
        if stufe == 0:
            n.vieleck(mat, [R.p(*A, 0), R.p(*A, -vor), R.p(*B, -vor), R.p(*B, 0)], F0)


def kugel(n, x, z, y, r, stufe):
    dreh(n, "Kruste", (x, z), [(r * 0.55, y), (r * 0.7, y + r * 0.25), (r, y + r * 0.9), (r * 0.85, y + r * 1.45), (r * 0.4, y + r * 1.75), (0.0, y + r * 2.2)], 10 if stufe == 0 else 6, st(0.75, 0.0))


def haus(n, stufe):
    B = 10 if stufe == 0 else 6 if stufe == 1 else 4
    # Vorhalle: drei Bögen auf zwei Säulen
    k = 5.69
    vor = {"oben": [], "yb": GEH - 0.9}
    for xm, w in ((-2.72, 2.04), (0.0, 1.98), (2.72, 2.04)):
        vor["oben"] += bogen(xm, w, k, 0, None, B)["oben"]
    fen = [bogen(x, 1.28, 10.61, 8.78, None, B) for x in (-2.60, 0.0, 2.60)]
    gf = eck(-0.18, 0.18, 12.80, 13.42)
    stf = [(-BR, TRAUF), (-1.85, TRAUF), (-1.80, 13.0), (-1.62, 13.25), (-1.60, 13.55), (-1.20, 13.5501), (-1.1999, 14.5), (-0.80, 14.5001), (-0.7999, 15.3), (-0.36, 15.3001), (-0.3599, 16.1)]
    oben = stf + [(-x, y) for x, y in reversed(stf)]
    if stufe == 2:
        wand(n, "Quader", F, [(-BR, 2.4), (BR, 2.4)], oben, [vor], alt)
        n.vieleck("Putz", [F.p(x, y, 0.5) for x, y in ((-3.8, 2.4), (3.8, 2.4), (3.8, 6.8), (-3.8, 6.8))], st(0.6, 0, 0.3), None, F.a)
        for o in fen:
            n.vieleck("GlasGardine", [F.p(x, y, -0.02) for x, y in [(o["oben"][-1][0], o["yb"])] + o["oben"][::-1] + [(o["oben"][0][0], o["yb"])]], (1, 0, 0.5, 1), None, F.a)
    else:
        wand(n, "Quader", F, [(-BR, 2.4), (BR, 2.4)], oben, [vor, gf] + fen, alt)
        leibung(n, "Werkstein", F, vor, 0.55, st(0.45, 0.0, 0.75), sohle=False)
        for (xm, w) in ((-2.72, 2.04), (0.0, 1.98), (2.72, 2.04)):
            kranz(n, F, bogen(xm, w, k, 0, None, B), 0.30, 0.02, stufe)
        for i, o in enumerate(fen):
            leibung(n, "Werkstein", F, o, 0.26)
            fenster(n, F, o, 0.24, "Rotholz", "GlasGardine", (0.33, 0.67), (9.40, 10.0, 10.61), br=0.09, spr=0.05, stufe=stufe, licht=0.3 + 0.25 * i)
            kranz(n, F, o, 0.26, 0.015, stufe)
            n.quader("Werkstein", F.p(o["oben"][0][0] + 0.64, 8.66, -0.03), (1.62, 0.24, 0.20), F.u, UP, st(0.45, 0.0))
        leibung(n, "Werkstein", F, gf, 0.2)
        n.vieleck("GlasHaus", [F.p(x, y, 0.18) for x, y in ((-0.18, 12.8), (0.18, 12.8), (0.18, 13.42), (-0.18, 13.42))], (1, 0, 0.1, 1), None, F.a)
        # Innenraum der Vorhalle
        t0, t1, w = 0.55, 2.45, 3.92
        P = lambda x, y, t: F.p(x, y, t)          # noqa: E731
        n.vieleck("Granit", [P(-w, GEH + 0.05, -0.1), P(w, GEH + 0.05, -0.1), P(w, GEH + 0.05, t1), P(-w, GEH + 0.05, t1)], st(0.5, 1.0, 0.8), None, UP)
        n.vieleck("Putz", [P(-w, 2.6, t1), P(w, 2.6, t1), P(w, 6.95, t1), P(-w, 6.95, t1)], st(0.35, 0.0, 0.62), None, F.a)
        n.vieleck("Putz", [P(-w, 6.95, t1), P(w, 6.95, t1), P(w, 6.95, t0), P(-w, 6.95, t0)], st(0.4, 0.0, 0.5), None, -UP)
        n.vieleck("Putz", [P(-w, 2.6, t0), P(-w, 2.6, t1), P(-w, 6.95, t1), P(-w, 6.95, t0)], st(0.35, 0.0, 0.55), None, F.u)
        n.vieleck("Putz", [P(w, 2.6, t1), P(w, 2.6, t0), P(w, 6.95, t0), P(w, 6.95, t1)], st(0.35, 0.0, 0.55), None, -F.u)
        wand(n, "Putz", Rahmen(P(0, 0, t0), F.u * -1), [(-w, 2.6), (w, 2.6)], [(-w, 6.95), (w, 6.95)], [{"oben": [(-x, y) for x, y in reversed(vor["oben"])], "yb": 2.6}], st(0.35, 0.0, 0.5))
        n.quader("Tuer", P(0, GEH + 1.12, t1 - 0.04), (1.0, 2.15, 0.07), F.u, UP, st(0.3, 0.0, 0.8))
        # Treppen zum Bahnsteig: aus den äußeren Bögen seitlich hinauf in den dunklen Gang, davor der offene Gitterflügel
        for s in (-1, 1):
            for i in range(5):
                x = 2.25 + 0.34 * i
                n.quader("Granit", P(s * (x + w) / 2, GEH + 0.05 + 0.17 * i + 0.085, (t0 + t1) / 2 + 0.1), (w - x, 0.17, t1 - t0 - 0.2), F.u, UP, st(0.5, 0.0, 0.75))
            q = [P(s * (w - 0.02), y, t) for y, t in ((GEH + 0.9, t0 + 0.2), (GEH + 0.9, t1), (6.35, t1), (6.35, t0 + 0.2))]
            n.vieleck("Dunkel", q if s < 0 else q[::-1], st(0.3, 0.0, 0.5), None, F.u * -s)
            n.quader("Eisen", P(s * 3.55, GEH + 1.75, t1 - 0.10), (0.62, 1.9, 0.05), F.u, UP, st(0.3, 0.0, 0.7))
            n.rohr("Eisen", [P(s * 2.2, GEH + 1.0, t1 - 0.12), P(s * 3.9, GEH + 1.85, t1 - 0.12)], 0.02, 5)
        # Uhr am Ausleger über dem mittleren Bogen
        n.zug("Eisen", [F.p(0, 7.85, 0), F.p(0, 7.85, -0.55), F.p(0, 8.0, -0.62)], kasten_profil(0.10, 0.10), F.u)
        c = F.p(0, 8.40, -0.66)
        n.rohr("Eisen", [c - F.u * 0.17, c + F.u * 0.17], 0.42, 20 if stufe == 0 else 10)
        for s in (-1, 1):
            uhr(n, c + F.u * s * 0.175, F.u * s, 0.38, stufe)
        # Laterne am geschmiedeten Ausleger vor dem Giebel
        if stufe == 0:
            n.zug("Eisen", [F.p(0, 12.2, 0), F.p(0, 12.45, -0.5), F.p(0, 12.62, -1.1), F.p(0, 12.55, -1.45)], kasten_profil(0.05, 0.05), F.u)
            n.zug("Eisen", [F.p(0, 11.6, 0), F.p(0, 11.95, -0.35), F.p(0, 12.42, -0.55)], kasten_profil(0.04, 0.04), F.u)
        c = F.p(0, 0, -1.45)
        dreh(n, "Eisen", (c[0], c[2]), [(0.17, 12.28), (0.12, 12.40), (0.03, 12.55)], 8, st(0.6, 0.0))
        dreh(n, "Strassenlampe", (c[0], c[2]), [(0.0, 12.06), (0.11, 12.12), (0.13, 12.22), (0.12, 12.28)], 8, st(0.2, 0.0))
    for s in (-1, 1):
        # Säulen
        x, z = GR(s * 1.36, 0.30)
        if stufe < 2:
            n.quader("Werkstein", F.p(s * 1.36, (GEH - 0.5 + 4.15) / 2, 0.30), (0.72, 4.15 - GEH + 0.5, 0.72), F.u, UP, st(0.62, 0.0))
            dreh(n, "Werkstein", (x, z), [(0.33, 4.15), (0.33, 4.22), (0.25, 4.32), (0.235, 5.30), (0.26, 5.36), (0.30, 5.50)], 16 if stufe == 0 else 8, st(0.4, 0.0))
            n.quader("Werkstein", F.p(s * 1.36, 5.60, 0.28), (0.70, 0.20, 0.62), F.u, UP, st(0.45, 0.0))
        else:
            n.quader("Werkstein", F.p(s * 1.36, 4.2, 0.30), (0.52, 3.0, 0.52), F.u, UP, st(0.45, 0.0))
    # Seiten und Rückseite
    for i, (a, b) in enumerate(((ECK[1], ECK[2]), (ECK[2], ECK[3]), (ECK[3], ECK[0]))):
        R, L = zwischen(a, b)
        fs = [bogen(L * (0.42 if i == 0 else 0.58), 1.05, 10.61, 8.9, None, B)] if i != 1 else [eck(x - 0.5, x + 0.5, 9.1, 10.9) for x in (2.2, 5.2, 8.3)]
        wand(n, "Quader", R, [(0, 2.4), (L, 2.4)], [(0, TRAUF), (L, TRAUF)], fs if stufe < 2 else [], lambda x, y: alt(0, y))
        for j, o in enumerate(fs):
            if stufe < 2:
                leibung(n, "Werkstein", R, o, 0.26)
                fenster(n, R, o, 0.24, "Rotholz", "GlasGardine", (0.33, 0.67), (9.5, 10.1, 10.61) if i != 1 else (9.9,), br=0.09, spr=0.05, stufe=stufe, licht=0.2 + 0.2 * j)
            else:
                n.vieleck("GlasGardine", [R.p(x, y, -0.02) for x, y in [(o["oben"][-1][0], o["yb"])] + o["oben"][::-1] + [(o["oben"][0][0], o["yb"])]], (1, 0, 0.3, 1), None, R.a)
    # Traufgesims mit Zahnschnitt, unterbrochen vom Giebel
    lauf = [GR(1.86, 0), ECK[1], ECK[2], ECK[3], ECK[0], GR(-1.86, 0)]
    umlauf(n, "Werkstein", lauf, [(0.0, 12.10), (0.05, 12.12), (0.05, 12.34), (0.22, 12.46), (0.26, 12.62), (0.26, 12.72), (0.0, 12.74)] if stufe < 2 else [(0.0, 12.2), (0.24, 12.6), (0.0, 12.74)], st(0.72, 0.0), offen=True)
    if stufe == 0:
        for a, b in zip(lauf[:-1], lauf[1:]):
            R, L = zwischen(a, b)
            m = int(L / 0.34)
            for i in range(m):
                n.quader("Werkstein", R.p((i + 0.5) * L / m, 12.27, -0.10), (0.17, 0.19, 0.12), R.u, UP, st(0.6, 0.0), ohne=("-z",))
    if stufe < 2:
        umlauf(n, "Zink", lauf, [(0.24, 12.72), (0.36, 12.74), (0.38, 12.86), (0.30, 12.86)], st(0.4, 0.0), offen=True)
    # Walmdach
    e = [GR(-BR - 0.3, -0.3), GR(BR + 0.3, -0.3), GR(BR + 0.3, TI + 0.3), GR(-BR - 0.3, TI + 0.3)]
    E = [v(x, TRAUF + 0.12, z) for x, z in e]
    fl, fr = F.p(-1.66, FIRST, TI / 2), F.p(1.66, FIRST, TI / 2)
    hk = (FIRST - E[0][1]) / (TI / 2 + 0.3) * 0.78          # Dachhöhe hinter dem Giebel
    vorn = [E[0], F.p(-1.84, E[0][1], -0.3), F.p(-1.84, E[0][1] + hk, 0.48), F.p(1.84, E[0][1] + hk, 0.48), F.p(1.84, E[0][1], -0.3), E[1], fr, fl]
    for p in (vorn, (E[1], E[2], fr), (E[2], E[3], fl, fr), (E[3], E[0], fl)):
        p = [np.asarray(x) for x in p]
        u = eins(p[1] - p[0])
        nn = eins(np.cross(p[1] - p[0], p[-1] - p[0]))
        h = np.cross(nn, u)
        n.vieleck("Ziegel", p, st(0.40), [((x - p[0]) @ u, (x - p[0]) @ h) for x in p], nn)
    if stufe < 2:
        for a, b in ((fl, fr), (E[0], fl), (E[3], fl), (E[1], fr), (E[2], fr)):
            n.rohr("Ziegel", [a + UP * 0.02, b + UP * 0.02], 0.11, 6, farbe=st(0.45))
        for x in (fl, fr):
            dreh(n, "Zink", (x[0], x[2]), [(0.16, FIRST), (0.05, FIRST + 0.35), (0.06, FIRST + 0.45), (0.0, FIRST + 0.62)], 8, st(0.5, 0.0))
    # Satteldach hinter dem Giebel
    m0, m1 = F.p(0, 15.1, 0.4), F.p(0, 15.1, 1.9)
    for s in (-1, 1):
        a, b = F.p(s * 1.75, 12.9, 0.4), F.p(s * 1.75, 12.9, 0.1)
        q = [a, m0, m1] if s < 0 else [m0, a, m1]
        nn = eins(np.cross(q[1] - q[0], q[2] - q[0]))
        n.vieleck("Ziegel", q if nn[1] > 0 else q[::-1], st(0.45))
    # Staffelgiebel: Körper hinter der Wandfläche und dunkle Abdeckplatten
    for w, y0, y1 in ((1.62, 12.6, 13.55), (1.20, 13.55, 14.5), (0.80, 14.5, 15.3), (0.36, 15.3, 16.1)):
        n.quader("Quader", F.p(0, (y0 + y1) / 2, 0.24), (2 * w, y1 - y0, 0.48), F.u, UP, st(0.7), ohne=("+z", "-y"))
    for s in (-1, 1):
        if stufe < 2:
            for x, y, w in ((1.42, 13.62, 0.56), (1.01, 14.57, 0.52), (0.60, 15.37, 0.58)):
                n.quader("Kruste", F.p(s * x, y, 0.22), (w, 0.15, 0.66), F.u, UP, st(0.8, 0.0))
    n.quader("Kruste", F.p(0, 16.16, 0.24), (0.86, 0.16, 0.66), F.u, UP, st(0.8, 0.0))
    n.quader("Werkstein", F.p(0, 15.55, 0.20), (0.56, 1.1, 0.56), F.u, UP, st(0.65, 0.0))
    x, z = GR(0, 0.24)
    kugel(n, x, z, 16.24, 0.30, stufe)
    if stufe == 0:
        # Wetterfahne mit Stern
        c = F.p(0, 0, 0.24)
        n.rohr("Eisen", [c + UP * 16.8, c + UP * 18.0], 0.02, 5)
        for w in np.arange(0, np.pi, np.pi / 4):
            d = F.u * np.cos(w) + UP * np.sin(w)
            n.rohr("Eisen", [c + UP * 17.95 - d * 0.16, c + UP * 17.95 + d * 0.16], 0.010, 4)
        for s in (-1, 1):
            n.zug("Eisen", [c + UP * (17.25 + 0.16 * np.sin(a)) + F.u * s * (0.17 - 0.16 * np.cos(a)) for a in np.linspace(0, 4.6, 9)], kasten_profil(0.02, 0.02), F.a, farbe=st(0.6, 0.0))
    for s in (-1, 1):
        # Eckpfeiler mit Kragstein und Kugel
        x, z = GR(s * (BR - 0.22), 0.22)
        g = 0.40
        ring = [GR(s * (BR - 0.22) - g, 0.22 - g), GR(s * (BR - 0.22) + g, 0.22 - g), GR(s * (BR - 0.22) + g, 0.22 + g), GR(s * (BR - 0.22) - g, 0.22 + g)]
        umlauf(n, "Werkstein", ring, [(-0.16, 11.05), (0.02, 11.36), (0.10, 11.40), (0.10, 11.52), (0.0, 11.58), (0.0, 12.98), (0.07, 13.04), (0.07, 13.14), (-0.06, 13.20)] if stufe < 2 else [(-0.1, 11.2), (0.05, 11.5), (0.0, 13.2)],
               lambda s: st([0.75, 0.75, 0.75, 0.7, 0.4, 0.6, 0.8, 0.8, 0.8][min(s, 8)], 0.0), deckel=True)
        kugel(n, x, z, 13.18, 0.30, stufe)


UHREN = []


def uhr(n, c, a, r, stufe):
    """Zifferblatt mit Stundenstrichen; die Zeiger stellt das Spiel (bergbahnen.gd)"""
    q = eins(np.cross(UP, a))
    k = 24 if stufe == 0 else 10
    if stufe == 0:
        UHREN.append((None, c + a * 0.012, float(np.arctan2(a[0], a[2]))))
    n.vieleck("Zifferblatt", [c + (q * np.cos(w) + UP * np.sin(w)) * r for w in np.arange(k) * 2 * np.pi / k], (1, 0, 0.2, 1), None, a)
    if stufe == 0:
        for i in range(12):
            w = i * np.pi / 6
            d = q * np.cos(w) + UP * np.sin(w)
            n.stab("Schwarz", c + d * r * (0.70 if i % 3 == 0 else 0.78) + a * 0.004, c + d * r * 0.92 + a * 0.004, kasten_profil(0.045 if i % 3 == 0 else 0.022, 0.004), a, enden=False)


def fluegel(n, stufe):
    """Mauern links und rechts des Hauses mit der Schrift, dahinter die Terrasse"""
    for x0, x1 in ((-9.95, -BR), (BR, 10.15)):
        o = [eck((x0 + x1) / 2 + (1.18 if x0 < 0 else -1.18) - 0.13, (x0 + x1) / 2 + (1.18 if x0 < 0 else -1.18) + 0.13, 6.2, 6.95)]
        wand(n, "Quader", F, [(x0, 1.8), (x1, 1.8)], [(x0, 7.50), (x1, 7.50)], o if stufe < 2 else [], alt)
        if stufe < 2:
            leibung(n, "Werkstein", F, o[0], 0.35)
            q = o[0]["oben"]
            n.vieleck("Dunkel", [F.p(q[0][0], 6.2, 0.33), F.p(q[1][0], 6.2, 0.33), F.p(q[1][0], 6.95, 0.33), F.p(q[0][0], 6.95, 0.33)], st(0.5, 0.0), None, F.a)
        r = [GR(x0, 0), GR(x1, 0)]
        umlauf(n, "Werkstein", r, [(0.0, 7.40), (0.12, 7.48), (0.12, 7.58), (0.0, 7.68)], st(0.75, 0.0), offen=True)
        wand(n, "Werkstein", F, [(x0, 7.68), (x1, 7.68)], [(x0, 8.44), (x1, 8.44)], (), st(0.30, 0.0))
        n.quader("Werkstein", F.p((x0 + x1) / 2, 8.52, 0.20), (x1 - x0 + 0.1, 0.16, 0.60), F.u, UP, st(0.8, 0.0))
        wand(n, "Quader", Rahmen(F.p(0, 0, 0.42), F.u * -1), [(-x1, 6.8), (-x0, 6.8)], [(-x1, 8.44), (-x0, 8.44)], (), st(0.4))
        if stufe < 2:
            schrift(n, "Gold", F, "SCHWEBEBAHN", x0 + 0.28, x1 - 0.28, 7.80, 8.34, dick=0.095 if stufe == 0 else 0.10)
        if stufe < 2:
            # Glasdach über dem Treppenaufgang hinter der Mauer
            a, b = (x0 + 0.9, x1 - 0.1) if x0 < 0 else (x0 + 0.1, x1 - 0.9)
            q = [F.p(a, 8.55, 0.75), F.p(b, 8.55, 0.75), F.p(b, 9.35, 2.6), F.p(a, 9.35, 2.6)]
            nn = eins(np.cross(q[1] - q[0], q[3] - q[0]))
            n.vieleck("GlasFern", q if nn[1] > 0 else q[::-1], (1, 0, 0.4, 1), None, nn if nn[1] > 0 else -nn)
            n.vieleck("PutzHell", [x - UP * 0.04 for x in (q[::-1] if nn[1] > 0 else q)], st(0.3, 0.0, 0.7), None, -nn if nn[1] > 0 else nn)
            for i in range(6):
                n.stab("Kabine", q[0] + (q[1] - q[0]) * i / 5, q[3] + (q[2] - q[3]) * i / 5, kasten_profil(0.05, 0.07), UP, enden=stufe == 0)
            for i, j in ((0, 1), (3, 2)):
                n.stab("Kabine", q[i], q[j], kasten_profil(0.07, 0.09), UP)
            for x in (q[2], q[3]):
                n.stab("Kabine", v(x[0], 7.5, x[2]), x, kasten_profil(0.07, 0.07), F.u, enden=False)
            # glatter Sockel zu beiden Seiten der Bögen
            a, b = (x0, -3.95) if x0 < 0 else (3.95, x1)
            n.quader("WerksteinAlt", F.p((a + b) / 2, (GEH + 0.60 + 1.8) / 2, 0.0), (b - a + 0.05, GEH - 1.2, 0.12), F.u, UP, st(0.45, 0.0), ohne=("-y", "+z") if np.cross(F.u, UP) @ F.a < 0 else ("-y", "-z"))
        # Stirn der Mauer und Terrassenplatte
        s = -1 if x0 < 0 else 1
        x = x0 if x0 < 0 else x1
        R, L = zwischen(GR(x, 3.4), GR(x, 0)) if s < 0 else zwischen(GR(x, 0), GR(x, 3.4))
        wand(n, "Quader", R, [(0, 1.8), (L, 1.8)], [(0, 8.44), (L, 8.44)] if s > 0 else [(0, 8.44), (L, 8.44)], (), lambda x, y: alt(7, y))
        n.quader("Granit", F.p((x0 + x1) / 2, 7.50, 1.95), (x1 - x0, 0.16, 3.1), F.u, UP, st(0.5, 1.0))


def pfeiler(n, stufe):
    """Mauerpfeiler mit Schaukasten am rechten Ende, dort setzt die Stützmauer der Karte an"""
    x, t, h = 10.45, -1.12, 6.30
    n.quader("Quader", F.p(x, (h + 1.8) / 2, t), (1.24, h - 1.8, 2.36), F.u, UP, st(0.72), ohne=("-y",))
    n.quader("Werkstein", F.p(x, h + 0.09, t), (1.42, 0.18, 2.54), F.u, UP, st(0.8, 0.0))
    if stufe < 2:
        n.quader("Eisengrau", F.p(x, GEH + 1.62, t - 1.20), (0.92, 1.42, 0.08), F.u, UP, st(0.3, 0.0))
        n.quader("PutzHell", F.p(x, GEH + 1.74, t - 1.225), (0.80, 1.06, 0.05), F.u, UP, st(0.2, 0.0))
        n.quader("Kassengelb", F.p(x, GEH + 1.08, t - 1.225), (0.80, 0.22, 0.05), F.u, UP, st(0.2, 0.0))


# --- Halle ------------------------------------------------------------------------------------------------------------

def so(t):
    return float(lage(t)[0][1])


def stufen(HALT=HALT):
    """Bahnsteighöhen vor den sechs Fenstergruppen des haltenden Wagens: [(t0, t1, Höhe)]"""
    from sb_wagen import GRUPPEN, LANG, boden
    s = (so(HALT + 2.35) - so(HALT - 2.35)) / 4.7
    u, r = -LANG / 2, []
    for w in GRUPPEN:
        r.append((HALT + u, HALT + u + w, so(HALT) + boden(u + w) + 0.05 + (s - NEIG) * (u + w / 2) - 0.10))
        u += w
    return r


def winkel(t, q, y):
    p, f, n = lage(t)
    return v(p[0], y, p[2]) + n * q


def streifen(n, mat, ts, q0, q1, y, farbe, dicke=0.0):
    """Schräge Platte längs der Bahn"""
    for a, b in zip(ts[:-1], ts[1:]):
        q = [winkel(a, q0, y(a)), winkel(a, q1, y(a)), winkel(b, q1, y(b)), winkel(b, q0, y(b))]
        nn = eins(np.cross(q[1] - q[0], q[2] - q[0]))
        n.vieleck(mat, q if nn[1] > 0 else q[::-1], farbe, [(a, q0), (a, q1), (b, q1), (b, q0)] if nn[1] > 0 else [(b, q0), (b, q1), (a, q1), (a, q0)])


def laengsmauer(n, mat, ts, q, dick, y0, y1, farbe, platte=None):
    """Mauer längs der Bahn mit getreppter Krone"""
    for a, b in zip(ts[:-1], ts[1:]):
        m = (a + b) / 2
        p, f, nn = lage(m)
        yo, yu = y1(m), y0(m)
        n.quader(mat, winkel(m, q, (yo + yu) / 2), (dick, yo - yu, b - a + 0.01), nn, UP, farbe, ohne=("-y",))
        if platte:
            n.quader(platte, winkel(m, q, yo + 0.05), (dick + 0.12, 0.10, b - a + 0.03), nn, UP, st(0.55, 0.0))


def bahnsteig(n, bl, stufe, unten, breite=1.62):
    for i, (a, b, y) in enumerate(bl):
        m = (a + b) / 2
        p, f, nn = lage(m)
        yu = unten(m)
        n.quader("Werkstein", winkel(m, 0, (y - 0.13 + yu) / 2), (2 * breite - 0.06, y - 0.13 - yu, b - a), nn, UP, st(0.5, 1.0), ohne=("-y", "+y"))
        n.quader("Granit", winkel(m, 0, y - 0.065), (2 * breite, 0.13, b - a + 0.04), nn, UP, st(0.45, 0.0))
        if i and stufe < 2:
            d = y - bl[i - 1][2]
            k = max(1, int(round(d / 0.155)))
            for j in range(1, k):
                h = d * (k - j) / k
                n.quader("Granit", winkel(a - 0.15 - 0.30 * (j - 1), 0, bl[i - 1][2] + h / 2), (2.1, h, 0.30), nn, UP, st(0.5, 0.0), ohne=("-y",))
    if stufe == 0:
        for i, (a, b, y) in enumerate(bl):
            for s in (-1, 1):
                q = s * (breite - 0.07)
                l = [winkel(a + 0.15, q, y), winkel(a + 0.15, q, y + 0.92), winkel(a + 0.25, q, y + 1.0), winkel(a + 0.78, q, y + 1.0), winkel(a + 0.88, q, y + 0.92), winkel(a + 0.88, q, y)]
                n.rohr("StahlHalle", l, 0.022, 6)


Q0, Q1 = -5.4, 6.0
TL = [-68.6, -64.0, -60.0, -56.0, -52.0, -48.0, -44.0, -40.0]
LINKS, RECHTS = [8.1, 9.1, 10.1, 10.9, 11.7, 13.0, 14.1, 14.7], [7.8, 7.9, 8.6, 9.6, 10.5, 12.1, 13.3, 14.0]


def trog(t):
    return max(so(t) - 5.15, 7.56)


def halle(n, stufe):
    alt_stahl = sb.STAHL
    sb.STAHL = "StahlHalle"
    bl = stufen()
    t0, y0 = bl[0][0], bl[0][2]
    bl = [(t0 - 3.0, t0 - 1.5, y0 - 0.90), (t0 - 1.5, t0, y0 - 0.45)] + bl + [(bl[-1][1], bl[-1][1] + 1.6, bl[-1][2] + 0.30), (bl[-1][1] + 1.6, -41.0, bl[-1][2] + 0.75)]
    port = [-58.6, -53.0, -47.3, -41.6]
    if stufe < 2:
        bahnsteig(n, bl, stufe, lambda t: trog(t) - 0.6)
    else:
        streifen(n, "Granit", [bl[0][0], bl[-1][1]], -1.6, 1.6, lambda t: float(np.interp(t, [b[0] for b in bl], [b[2] for b in bl])), st(0.45, 0.0))
    ts = list(np.arange(-58.0, -40.4, 2.9 if stufe < 2 else 8.8))
    for s in (-1, 1):
        streifen(n, "Beton", [-58.0, ts[-1], -40.4], *sorted((s * 1.55, s * 4.62)), trog, (0.8, 0, 0.55, 1))
    # ebener Vorplatz am unteren Ende
    streifen(n, "Granit", [-68.6, -58.0], -4.7, 5.9, lambda t: 7.56, st(0.5, 1.0))
    # Seitenmauern mit Stützen darauf
    mt = np.linspace(-60.6, -40.4, 8 if stufe < 2 else 4)
    wl = lambda t: float(np.interp(t, TL, LINKS))          # noqa: E731
    wr = lambda t: float(np.interp(t, TL, RECHTS))          # noqa: E731
    for q, w in ((-4.95, wl), (5.0, wr)):
        laengsmauer(n, "Quader", mt if q > 0 else np.linspace(-68.6, -40.4, 11 if stufe < 2 else 5), q, 0.5, lambda t: trog(t) - 0.8, w, st(0.5), "Werkstein" if stufe < 2 else None)
    fuss = lambda t, q: (wl(t) if q < 0 else wr(t)) if t > -60.6 or q < 0 else 7.5          # noqa: E731
    st_t = [-66.8, -63.0, -58.6, -54.4, -50.2, -46.0, -41.9]
    p, al, R = hallendach(n, lage, -68.8, -41.5, Q0, Q1, 14.12, 0.262, 1.40, stufe, "StahlHalle", "Wellblech", "Wellblech", st_t if stufe < 2 else st_t[::3], st_t, fuss)
    stirnblende(n, p, al, -41.5, "Blende", lage, stufe)
    leuchten(n, p, lage, (-64.9, -60.8, -56.5, -52.3, -48.1, -43.9), stufe)
    # Straßenseitig schließt ein Streifen aus senkrechtem Wellblech den Bogen ab
    A = np.linspace(-al, al, 17 if stufe == 0 else 9 if stufe == 1 else 5)
    for a, b in zip(A[:-1], A[1:]):
        q = [p(-68.84, a, 0.06), p(-68.84, b, 0.06), p(-68.84, b, 0.06) - UP * 0.95, p(-68.84, a, 0.06) - UP * 0.95]
        uv = [(a * R, 0.95), (b * R, 0.95), (b * R, 0.0), (a * R, 0.0)]
        n.vieleck("Wellblech", q[::-1], st(0.2, 0.0), uv[::-1], -lage(-68.8)[1])
        n.vieleck("Wellblech", [x + lage(-68.8)[1] * 0.03 for x in q], st(0.5, 0.0, 0.7), uv, lage(-68.8)[1])
    sb.traeger(n, -61.5, -41.0, stufe, port)
    for i, t in enumerate(port):
        y = float(np.interp(t, [b[0] for b in bl], [b[2] for b in bl]))
        y = [b[2] for b in bl if b[0] <= t < b[1]] or [y]
        j = sb.Joch(n, t, stufe)
        sb.portal(j, y[0] - j.p[1])
        if i == 1 and stufe < 2:
            c = winkel(t, 0, so(t) - 0.95)
            f = lage(t)[1]
            n.rohr("Eisen", [c - f * 0.20, c + f * 0.20], 0.36, 18 if stufe == 0 else 8)
            for s in (-1, 1):
                uhr(n, c + f * s * 0.205, f * s, 0.33, stufe)
    # Puffer an den Trägerenden
    for s in (-1, 1):
        n.quader("StahlHalle", sb.bahn(-61.3, s * AB, 0.12), (0.5, 0.5, 0.35), lage(-61.3)[2], UP, (1, 0, 0.3, 1))
    if stufe < 2:
        l = [winkel(t, -4.95, wl(t) + 0.10) for t in np.linspace(-68.4, -41.0, 7)]
        gelaender(n, "StahlHalle", l, 1.05, 2.2, 0.16, stufe)
        l = [winkel(t, 5.0, wr(t) + 0.10) for t in np.linspace(-60.0, -41.0, 5)]
        gelaender(n, "StahlHalle", l, 0.95, 2.2, 0, stufe, (1.0, 0.55))
        sb.leitschiene(n, -57.6, -41.0, stufe, False, False, lambda t: trog(t) + 0.2)
    sb.STAHL = alt_stahl


def kollision(n):
    haus_ring = ECK
    umlauf(n, "Quader", haus_ring, [(0.0, 2.4), (0.0, 13.0)], deckel=True)
    fluegel(n, 2)
    pfeiler(n, 2)
    halle(n, 2)


def main():
    k = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        m = Netz()
        haus(m, stufe)
        fluegel(m, stufe)
        pfeiler(m, stufe)
        halle(m, stufe)
        k["tal_" + nm] = m
    m = Netz()
    kollision(m)
    k["tal_kollision"] = m
    k.update({"uhr_%d_%d" % (i, round((0.38 if i < 2 else 0.33) * 100)): u for i, u in enumerate(UHREN)})
    schreibe(os.path.join(ZIEL, "sb_tal.glb"), k)


if __name__ == "__main__":
    main()
