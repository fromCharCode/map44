"""Bergstation der Schwebebahn: Halle über dem Steinweg, Maschinenhaus, Aussichtsturm mit Aufzug, Caféterrasse mit Freitreppe.

Aufruf: python sb_berg.py [ausgabeordner]. Grundrisse aus LoD2, Dachhöhen aus DOM1, Fenster und Gesimse nach Fotos von 2011 bis 2023.
"""
import os
import sys

import numpy as np

import sb_strecke as sb
import sb_tal as tal
from bau import Rahmen, UP, bogen, eck, fenster, gelaender, hallendach, leibung, leuchten, st, stirnblende, umlauf, wand, zwischen
from lib import GITTER, Netz, eins, kasten_profil, schreibe, v
from sb_strecke import AB, D, lage
from sb_tal import bahnsteig, laengsmauer, so, streifen, uhr, winkel

ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "../../../godot/assets/models/loschwitz")
W = lambda x, z: (x - 6104.17, z + 279.06)          # noqa: E731
TURM = [W(6295.7, -345.8), W(6294.4, -344.0), W(6297.6, -333.0), W(6299.7, -332.1), W(6306.5, -334.1), W(6307.8, -335.9), W(6304.6, -347.0), W(6302.5, -347.8)]
ZWISCHEN = [W(6295.1, -344.9), W(6289.5, -343.5), W(6292.9, -331.6), W(6297.6, -333.0), W(6294.4, -344.0)]
ANBAU = [W(6293.43, -346.2), W(6290.8, -345.41), W(6290.29, -343.68), W(6295.05, -344.95)]
CAFE = [W(6307.8, -335.9), W(6306.5, -334.1), W(6299.7, -332.1), W(6297.6, -333.0), W(6292.9, -331.6), W(6295.3, -323.5), W(6310.2, -327.9)]
PLATT, BRUEST, ECKT = 105.90, 107.05, 108.65
STEG = 91.15                       # Absatz der Freitreppe und Zugang zum Aufzug
HALT = D["halt_berg"]


def putz(x, y):
    return (1.0, 0.0, float(0.26 + 0.22 * np.clip((88.8 - y) / 1.6, 0, 1) + 0.12 * np.clip((y - 104.0) / 1.2, 0, 1)), 1.0)


def fenstergruppe(n, R, x0, x1, zahl, y0, y1, pfosten, stufe, waag, licht):
    """Fensterband mit Sandsteingewände: liefert die Öffnungen für die Wand und zeichnet Pfosten, Rahmen und Scheiben"""
    if stufe == 2:
        n.vieleck("GlasHaus", [R.p(x0, y0, -0.02), R.p(x1, y0, -0.02), R.p(x1, y1, -0.02), R.p(x0, y1, -0.02)], (1, 0, licht, 1), None, R.a)
        for i in range(1, zahl):
            x = x0 + (x1 - x0) * i / zahl
            n.quader("Werkstein", R.p(x, (y0 + y1) / 2, -0.03), (pfosten, y1 - y0, 0.05), R.u, UP, st(0.3, 0.0), ohne=("-z",))
        return None
    o = eck(x0, x1, y0, y1)
    T = 0.30
    leibung(n, "Werkstein", R, o, T, st(0.3, 0.0, 0.85))
    b = (x1 - x0 + pfosten) / zahl
    for i in range(zahl):
        a = x0 + i * b
        f = eck(a, a + b - pfosten, y0, y1)
        fenster(n, R, f, T - 0.02, "Braunholz", "GlasHaus", (0.5,), waag, br=0.05, spr=0.03, stufe=stufe, licht=(licht * 7.3 + i * 0.37) % 1.0)
        if i:
            n.quader("Werkstein", R.p(a - pfosten / 2, (y0 + y1) / 2, T / 2 - 0.02), (pfosten, y1 - y0, T), R.u, UP, st(0.3, 0.0), ohne=("+y", "-y", "-z"))
            if stufe == 0 and pfosten < 0.35:
                n.quader("Werkstein", R.p(a - pfosten / 2, y1 - 0.16, T / 2 - 0.04), (pfosten + 0.12, 0.22, T + 0.02), R.u, UP, st(0.35, 0.0))
    # Gewände: umlaufendes Band, Sohlbank steht weiter vor
    g = 0.20
    for xa, xb, ya, yb, vor in ((x0 - g, x1 + g, y1, y1 + g, 0.035), (x0 - g, x0, y0, y1, 0.035), (x1, x1 + g, y0, y1, 0.035), (x0 - g - 0.04, x1 + g + 0.04, y0 - 0.20, y0, 0.09)):
        n.quader("Werkstein", R.p((xa + xb) / 2, (ya + yb) / 2, 0.02 - vor / 2), (xb - xa, yb - ya, vor + 0.04), R.u, UP, st(0.35, 0.0), ohne=("-z",))
    return o


def turm(n, stufe):
    m = len(TURM)
    for i in range(m):
        R, L = zwischen(TURM[i], TURM[(i + 1) % m])
        l = []
        ob = [101.9, 104.35]
        un = [93.7, 99.35]
        w1, w2 = (102.6, 103.3, 103.95), (94.6, 95.5, 96.4, 97.3, 98.2)
        if i == 5:            # Straßenseite nach Osten
            l = [fenstergruppe(n, R, 1.95, 8.75, 6, *ob, 0.30, stufe, w1, 0.15), fenstergruppe(n, R, 2.75, 7.95, 4, *un, 0.42, stufe, w2, 0.4)]
        elif i in (3, 7):     # Süden zur Terrasse; Norden gleich angenommen
            l = [fenstergruppe(n, R, L / 2 - 2.0, L / 2 + 2.0, 4, *ob, 0.30, stufe, w1, 0.55 + 0.1 * i), fenstergruppe(n, R, L / 2 - 1.5, L / 2 + 1.5, 3, *un, 0.42, stufe, w2, 0.3)]
        elif i == 1:          # Elbseite über dem Hallendach
            l = [fenstergruppe(n, R, L / 2 - 2.8, L / 2 + 2.8, 5, *ob, 0.30, stufe, w1, 0.8)]
        wand(n, "PutzHell", R, [(0, 84.0), (L, 84.0)], [(0, 105.0), (L, 105.0)], [o for o in l if o], putz)
    umlauf(n, "Quader", TURM, [(0.10, 83.5), (0.10, 88.25), (0.0, 88.35)], st(0.55))
    if stufe < 2:
        umlauf(n, "Werkstein", TURM, [(0.0, 91.30), (0.07, 91.34), (0.07, 91.48), (0.0, 91.54)], st(0.45, 0.0))
        umlauf(n, "PutzHell", TURM, [(0.0, 104.92), (0.06, 104.96), (0.06, 105.06), (0.12, 105.10), (0.24, 105.30), (0.44, 105.50), (0.52, 105.54), (0.56, 105.60)], st(0.3, 0.0))
        umlauf(n, "Werkstein", TURM, [(0.56, 105.60), (0.60, 105.62), (0.60, 105.82), (0.0, 105.98)], st(0.55, 0.0))
    else:
        umlauf(n, "PutzHell", TURM, [(0.0, 104.95), (0.58, 105.6), (0.58, 105.82), (0.0, 105.98)], st(0.4, 0.0))
    umlauf(n, "PutzHell", TURM, [(0.0, 105.9), (0.0, BRUEST)], st(0.35, 0.0))
    umlauf(n, "Ziegel", TURM, [(0.0, BRUEST), (0.08, BRUEST), (0.08, BRUEST + 0.06), (-0.16, BRUEST + 0.14), (-0.42, BRUEST + 0.06), (-0.42, BRUEST), (-0.36, BRUEST)] if stufe < 2 else [(0.04, BRUEST), (0.04, BRUEST + 0.1), (-0.38, BRUEST + 0.1)], st(0.4, 0.0))
    innen = np.array([np.array(p) for p in TURM])
    mitte = innen.mean(0)
    if stufe < 2:
        umlauf(n, "PutzHell", TURM, [(-0.36, BRUEST), (-0.36, PLATT)], st(0.4, 0.0))
    n.vieleck("Granit", [v(p[0] + (mitte[0] - p[0]) * 0.02, PLATT, p[1] + (mitte[1] - p[1]) * 0.02) for p in innen], st(0.45, 1.0), None, UP)
    # vier Ecktürmchen über den abgeschrägten Ecken
    for i in (0, 2, 4, 6):
        a, b = np.array(TURM[i]), np.array(TURM[i + 1])
        vor, nach = np.array(TURM[i - 1]), np.array(TURM[(i + 2) % m])
        ea, eb = (vor - a) / np.hypot(*(vor - a)), (nach - b) / np.hypot(*(nach - b))
        # Seiten entlang der Fassaden je 0,95 m, innen rechtwinklig geschlossen
        pa, pb = a + ea * 0.95, b + eb * 0.95
        ring = [pa, a, b, pb, pa + (pb - b) * 1.0 + (b - a) * 0.0 + eb * 0.6 + ea * -0.0]
        ring = [pa, a, b, pb, (pa + pb) / 2 + ((pa + pb) / 2 - (a + b) / 2) * 0.9]
        umlauf(n, "PutzHell", ring, [(0.0, 105.95), (0.0, ECKT)], st(0.3, 0.0))
        umlauf(n, "Werkstein", ring, [(0.0, ECKT), (0.09, ECKT), (0.09, ECKT + 0.10), (0.0, ECKT + 0.16)], st(0.6, 0.0), deckel=True)
    if stufe < 2:
        # flacher Ausstieg mit Glasdach
        R, L = zwischen(TURM[5], TURM[6])
        n.quader("Zink", R.p(L * 0.52, PLATT + 0.85, 4.6), (3.2, 1.7, 2.2), R.u, UP, st(0.35, 0.0), ohne=("-y",))
        n.quader("GlasHaus", R.p(L * 0.52, PLATT + 0.95, 4.6), (2.9, 1.2, 2.24), R.u, UP, (1, 0, 0.2, 1), ohne=("-y",))
        q = R.p(L - 1.2, 0, 1.0)
        n.rohr("Zink", [q + UP * ECKT, q + UP * (ECKT + 4.6)], 0.035, 5)
    aufzug(n, stufe)


def aufzug(n, stufe):
    R, L = zwischen(TURM[5], TURM[6])
    x0, x1 = 0.35, 2.15
    if stufe == 2:
        n.quader("Eisengrau", R.p(1.25, 99.8, -1.0), (1.7, 20.0, 0.25), R.u, UP, st(0.4, 0.0))
        return
    H = [(-0.11, -0.10), (0.11, -0.10), (0.11, 0.10), (-0.11, 0.10)]
    for x in (x0, x1):
        n.stab("Eisengrau", R.p(x, 88.0, -0.95), R.p(x, 109.65, -0.95), H, R.a)
        for y in np.arange(92.5, 105.0, 2.9):
            n.stab("Eisengrau", R.p(x, y, -0.90), R.p(x, y, 0.05), kasten_profil(0.12, 0.16), UP)
        n.stab("Eisengrau", R.p(x, 109.5, -0.95), R.p(x, 109.5, -2.1), kasten_profil(0.10, 0.14), UP)
    n.stab("Eisengrau", R.p(x0, 109.5, -2.1), R.p(x1, 109.5, -2.1), kasten_profil(0.10, 0.14), UP)
    n.stab("Eisengrau", R.p(x0, 109.5, -0.95), R.p(x1, 109.5, -0.95), kasten_profil(0.10, 0.14), UP)
    # Umwehrung der unteren Haltestelle mit Glas, darin die Kabine
    y0, y1 = STEG + 0.08, 94.1
    for a, b in (((x0 - 0.45, -0.1), (x0 - 0.45, -2.55)), ((x0 - 0.45, -2.55), (x1 + 0.45, -2.55)), ((x1 + 0.45, -2.55), (x1 + 0.45, -0.1))):
        A, B = R.p(a[0], 0, a[1]), R.p(b[0], 0, b[1])
        for y in (y0 + 0.05, (y0 + y1) / 2 + 0.3, y1):
            n.stab("Eisengrau", A + UP * y, B + UP * y, kasten_profil(0.09, 0.07), UP)
        for i in range(4):
            c = A + (B - A) * i / 3
            n.stab("Eisengrau", c + UP * y0, c + UP * y1, kasten_profil(0.06, 0.06), R.a, enden=False)
        n.vieleck("GlasKlar", [A + UP * y0, B + UP * y0, B + UP * y1, A + UP * y1], (1, 0, 0.5, 1), None, None, True)
    n.quader("Kabine", R.p((x0 + x1) / 2, STEG + 1.3, -1.75), (1.45, 2.35, 1.25), R.u, UP, st(0.2, 0.0))
    n.quader("Eisengrau", R.p((x0 + x1) / 2, STEG + 1.15, -2.39), (0.95, 2.0, 0.03), R.u, UP, st(0.3, 0.0))
    # Steg vor dem Aufzug
    n.quader("StahlHalle", R.p(3.0, STEG, -1.9), (7.6, 0.16, 3.0), R.u, UP, (1, 0, 0.3, 1))
    for x in (0.0, 3.3, 6.6):
        n.stab("StahlHalle", R.p(x, 86.6, -3.2), R.p(x, STEG - 0.05, -3.2), kasten_profil(0.14, 0.14), R.a)
    gelaender(n, "StahlHalle", [R.p(-0.3, STEG + 0.08, -3.35), R.p(6.75, STEG + 0.08, -3.35), R.p(6.75, STEG + 0.08, -0.1)], 1.0, 1.4, 0.13, stufe)


def cafe(n, stufe):
    Y = 93.10
    for i in (4, 5, 6):
        R, L = zwischen(CAFE[i], CAFE[(i + 1) % 7])
        fs = []
        if i == 4:
            fs = [eck(1.2, 2.3, 87.5, 89.9), eck(3.1, 4.2, 87.5, 89.9), eck(5.6, 7.4, 86.5, 89.2)]
        elif i == 5:
            fs = [eck(x, x + 1.15, 88.1, 90.4) for x in (1.2, 3.0, 4.8, 7.2, 9.0)]
        for j, o in enumerate(fs):
            if stufe < 2:
                leibung(n, "Werkstein", R, o, 0.25)
                fenster(n, R, o, 0.23, "Braunholz", "GlasHaus", (0.5,), (o["yb"] + 1.6,), stufe=stufe, licht=(j * 0.37 + i * 0.21) % 1.0)
                n.quader("Werkstein", R.p((o["oben"][0][0] + o["oben"][1][0]) / 2, o["yb"] - 0.08, -0.02), (1.45, 0.14, 0.16), R.u, UP, st(0.45, 0.0), ohne=("-z",))
            else:
                x0, x1 = o["oben"][0][0], o["oben"][1][0]
                n.vieleck("GlasHaus", [R.p(x0, o["yb"], -0.02), R.p(x1, o["yb"], -0.02), R.p(x1, o["oben"][0][1], -0.02), R.p(x0, o["oben"][0][1], -0.02)], (1, 0, 0.4, 1), None, R.a)
        wand(n, "PutzHell", R, [(0, 84.0), (L, 84.0)], [(0, Y - 0.5), (L, Y - 0.5)], fs if stufe < 2 else [], lambda x, y: (1.0, 0.0, 0.42, 1.0))
    ring = CAFE[4:] + CAFE[:1]
    umlauf(n, "Quader", ring, [(0.07, 83.5), (0.07, 87.0), (0.0, 87.1)], st(0.6), offen=True)
    umlauf(n, "Beton", ring, [(0.0, Y - 0.55), (0.45, Y - 0.35), (0.45, Y - 0.02)], (0.9, 0, 0.5, 1), offen=True)
    R5, L5 = zwischen(CAFE[5], CAFE[6])
    A = [np.array(p) for p in CAFE]
    aus = lambda i, d: A[i] + d          # noqa: E731
    d4 = np.array([-(A[5] - A[4])[1], (A[5] - A[4])[0]]) / np.hypot(*(A[5] - A[4])) * 0.45
    d5 = np.array([-(A[6] - A[5])[1], (A[6] - A[5])[0]]) / np.hypot(*(A[6] - A[5])) * 0.45
    d6 = np.array([-(A[0] - A[6])[1], (A[0] - A[6])[0]]) / np.hypot(*(A[0] - A[6])) * 0.45
    boden = [aus(0, d6), A[1], A[2], A[3], aus(4, d4), aus(5, d4 + d5), aus(6, d5 + d6)]
    n.vieleck("Granit", [v(p[0], Y, p[1]) for p in boden], st(0.45, 1.0), None, UP)
    g = lambda i, d: v(aus(i, d)[0], Y, aus(i, d)[1])          # noqa: E731
    # Geländer der Terrasse mit Sandsteinpfeilern
    if stufe < 2:
        r6, l6 = zwischen(aus(6, d5 + d6), aus(0, d6))
        kante = [g(4, d4), g(5, d4 + d5), g(6, d5 + d6), r6.p(1.95, Y)]
        gelaender(n, "StahlHalle", kante, 1.0, 1.8, 0.13, stufe)
        gelaender(n, "StahlHalle", [r6.p(3.55, Y), r6.p(l6 - 0.2, Y)], 1.0, 1.8, 0.13, stufe)
        for i in (4, 5):
            p, q = (kante[0], kante[1]) if i == 4 else (kante[1], kante[2])
            for k in range(0, 4):
                c = p + (q - p) * k / 3
                n.quader("Werkstein", c + UP * 0.45, (0.42, 0.95, 0.42), eins(q - p), UP, st(0.5, 0.0), ohne=("-y",))
    treppen(n, zwischen(CAFE[6], CAFE[0]), Y, stufe)


def treppe(n, a, b, breite, quer, stufe, mat="StahlHalle"):
    """Stahltreppe von a (unten) nach b (oben): Wangen, Stufen, Geländer beidseits"""
    a, b, quer = np.asarray(a, float), np.asarray(b, float), eins(quer)
    for s in (-1, 1):
        o = quer * s * breite / 2
        n.stab(mat, a + o - UP * 0.05, b + o - UP * 0.05, kasten_profil(0.06, 0.28), UP)
        if stufe < 2:
            gelaender(n, mat, [a + o + UP * 0.08, b + o + UP * 0.08], 0.98, 1.4, 0.14, stufe)
    m = max(2, int(round((b[1] - a[1]) / 0.17))) if stufe < 2 else 3
    d = (b - a) * v(1, 0, 1)
    for i in range(m):
        c = a + d * (i + 0.5) / m + UP * ((b[1] - a[1]) * (i + 1) / m - 0.03)
        n.quader("Eisengrau" if mat != "Eisengrau" else mat, c, (breite - 0.06, 0.05, np.linalg.norm(d) / m + 0.03), quer, UP, st(0.45, 0.0))


def treppen(n, RL, Y, stufe):
    R, L = RL
    # Grundriss nach OSM: unterer Lauf außen nach Norden, Absatz vor dem Aufzug, oberer Lauf innen zurück zur Terrasse
    treppe(n, R.p(1.45, 88.60, -1.72), R.p(6.55, STEG + 0.08, -1.72), 1.05, R.a, stufe)
    n.quader("StahlHalle", R.p(7.55, STEG, -1.35), (2.1, 0.16, 2.6), R.u, UP, (1, 0, 0.3, 1))
    treppe(n, R.p(6.55, STEG + 0.08, -0.60), R.p(3.40, Y, -0.60), 1.05, R.a, stufe)
    n.quader("StahlHalle", R.p(2.75, Y - 0.09, -0.75), (1.4, 0.16, 0.8), R.u, UP, (1, 0, 0.3, 1))
    for x, y in ((3.0, Y - 0.15), (6.7, STEG - 0.05)):
        n.stab("StahlHalle", R.p(x, 86.5, -1.16), R.p(x, y, -1.16), kasten_profil(0.14, 0.14), R.a)
    # graue Treppe von der Terrasse auf das Dach des Maschinenhauses
    S, l = zwischen(TURM[2], TURM[3])
    a, b = zwischen(CAFE[4], CAFE[3])[0], None
    treppe(n, S.p(3.6, Y, -1.1), S.p(-3.6, 98.30, -1.1), 1.2, S.a, stufe, "Eisengrau")


def maschinenhaus(n, stufe):
    for i in range(len(ZWISCHEN)):
        R, L = zwischen(ZWISCHEN[i], ZWISCHEN[(i + 1) % len(ZWISCHEN)])
        fs = []
        if i == 1:            # Wand zur Halle: Tür und Fenster des Maschinenraums
            fs = [eck(2.6, 4.0, 91.0, 93.2), eck(8.5, 9.9, 91.0, 93.2), eck(5.2, 7.2, 94.2, 95.8)]
        wand(n, "PutzHell", R, [(0, 84.0), (L, 84.0)], [(0, 98.3), (L, 98.3)], fs if stufe < 2 else [], (1.0, 0.0, 0.45, 1.0))
        if stufe < 2:
            for j, o in enumerate(fs):
                leibung(n, "Werkstein", R, o, 0.2)
                x0, x1, y0, y1 = o["oben"][0][0], o["oben"][1][0], o["yb"], o["oben"][0][1]
                n.vieleck("GlasHaus" if j == 2 else "Tuer", [R.p(x0, y0, 0.18), R.p(x1, y0, 0.18), R.p(x1, y1, 0.18), R.p(x0, y1, 0.18)], (1, 0, 0.6, 1), None, R.a)
    umlauf(n, "PutzHell", ANBAU, [(0.0, 84.0), (0.0, 92.5)], (1.0, 0.0, 0.45, 1.0))
    umlauf(n, "Zink", ANBAU, [(0.0, 92.5), (0.1, 92.5), (0.1, 92.65)], st(0.5, 0.0), deckel=True)
    n.vieleck("Zink", [v(p[0], 98.32, p[1]) for p in ZWISCHEN], st(0.5, 0.0), None, UP)
    umlauf(n, "Zink", ZWISCHEN, [(0.0, 98.1), (0.12, 98.14), (0.12, 98.36), (0.0, 98.40)], st(0.5, 0.0))
    if stufe < 2:
        p = [v(q[0], 98.36, q[1]) for q in ZWISCHEN[:3]]
        gelaender(n, "StahlHalle", p[1:], 1.0, 2.0, 0.14, stufe)


Q0, Q1 = -5.75, 7.65


def trog(t):
    return so(t) - 5.15


def halle(n, stufe):
    merk = sb.STAHL
    sb.STAHL = "StahlHalle"
    T0, T1 = 177.6, 197.4
    bl = tal.stufen(HALT)
    a, y = bl[0][0], bl[0][2]
    unten = [(a - 1.7 * i, a - 1.7 * (i - 1), y - 0.62 * i) for i in (3, 2, 1)]
    b, yo = bl[-1][1], bl[-1][2]
    bl = unten + bl + [(b, b + 1.7, yo + 0.55), (b + 1.7, T1, yo + 0.95)]
    if stufe < 2:
        bahnsteig(n, bl, stufe, lambda t: trog(t) - 0.6)
    else:
        streifen(n, "Granit", [bl[0][0], bl[-1][1]], -1.6, 1.6, lambda t: float(np.interp(t, [c[0] for c in bl], [c[2] for c in bl])), st(0.45, 0.0))
        n.quader("Werkstein", winkel(bl[0][0], 0, bl[0][2] - 1.2), (3.2, 2.2, 0.3), lage(bl[0][0])[2], UP, st(0.5))
    # Fahrgruben, Seitenmauern bis ins Gelände, Stirnmauer am Steinweg mit Blendbögen
    ts = list(np.linspace(T0 + 0.3, T1, 8 if stufe < 2 else 2))
    streifen(n, "Beton", ts, Q0 + 0.3, -1.55, trog, (0.8, 0, 0.55, 1))
    streifen(n, "Beton", ts, 1.55, Q1 - 0.3, trog, (0.8, 0, 0.55, 1))
    mt = np.linspace(T0 + 0.05, T1, 8 if stufe < 2 else 4)
    krone = lambda t: trog(t) + 0.95          # noqa: E731
    fuss_g = lambda t: 77.5 + max(0.0, min(1.0, (t - 178) / 8)) * 6.5          # noqa: E731
    for q in (Q0 + 0.15, Q1 - 0.15):
        laengsmauer(n, "Quader", mt, q, 0.55, fuss_g, krone, st(0.55), "Werkstein" if stufe < 2 else None)
    pl, pr = winkel(T0, Q0 - 0.12, 0), winkel(T0, Q1 + 0.12, 0)
    R, L = zwischen((pr[0], pr[2]), (pl[0], pl[2]))
    if R.a @ lage(T0)[1] > 0:
        R, L = zwischen((pl[0], pl[2]), (pr[0], pr[2]))
    yk = trog(T0) + 0.10
    nischen = [bogen(x, 1.75, yk - 1.75, 76.5, None, 8 if stufe == 0 else 4) for x in np.linspace(1.6, L - 1.6, 5)]
    wand(n, "Quader", R, [(0, 76.5), (L, 76.5)], [(0, yk), (L, yk)], nischen if stufe < 2 else [], lambda x, y: st(0.5 + 0.2 * np.clip((79.5 - y) / 2, 0, 1)))
    if stufe < 2:
        for o in nischen:
            leibung(n, "Werkstein", R, o, 0.45, sohle=False)
        n.vieleck("Bruchstein", [R.p(0, 76.5, 0.45), R.p(L, 76.5, 0.45), R.p(L, yk - 0.4, 0.45), R.p(0, yk - 0.4, 0.45)], st(0.6, 1.0, 0.75), None, R.a)
    n.quader("Werkstein", R.p(L / 2, yk + 0.07, 0.18), (L + 0.2, 0.16, 0.62), R.u, UP, st(0.6, 0.0))
    stuetz = [178.2, 181.6, 185.5, 189.4, 193.3, 197.0]
    p, al, rad = hallendach(n, lage, T0 + 0.1, T1, Q0, Q1, 92.02, 0.392, 2.05, stufe, "StahlHalle", "Wellblech", "Wellblech", stuetz if stufe < 2 else stuetz[::2], stuetz, lambda t, q: krone(t) + 0.08)
    stirnblende(n, p, al, T0 + 0.1, "Blende", lage, stufe, -1)
    leuchten(n, p, lage, (179.9, 183.5, 187.4, 191.3, 195.1), stufe)
    # Seitenwände der Halle: unten Blechtafeln, darüber Pfosten und Riegel
    if stufe < 2:
        for q in (Q0 + 0.15, Q1 - 0.15):
            for a, b in zip(stuetz[:-1], stuetz[1:]):
                m = (a + b) / 2
                f = [winkel(a, q, krone(a) + 0.08), winkel(b, q, krone(b) + 0.08)]
                n.stab("StahlHalle", f[0] + UP * 0.55, f[1] + UP * 0.55, kasten_profil(0.035, 0.98), UP)
                for h in (1.08, 2.6):
                    n.stab("StahlHalle", f[0] + UP * h, f[1] + UP * h, kasten_profil(0.06, 0.05), UP, enden=False)
                for i in (1, 2):
                    c = f[0] + (f[1] - f[0]) * i / 3
                    o = p(a + (b - a) * i / 3, -al if q < 0 else al, -0.2)
                    n.stab("StahlHalle", c, v(c[0], o[1], c[2]), kasten_profil(0.05, 0.05), lage(m)[1], GITTER, enden=False)
    port = [179.4, 186.4, 193.6]
    sb.traeger(n, 178.5, 196.6, stufe, port)
    for i, t in enumerate(port):
        y = [c[2] for c in bl if c[0] <= t < c[1]] or [trog(t)]
        j = sb.Joch(n, t, stufe)
        sb.portal(j, y[0] - j.p[1])
        if i == 1 and stufe < 2:
            f = lage(t)[1]
            c = winkel(t, 0, so(t) - 1.0)
            n.rohr("Eisen", [c - f * 0.20, c + f * 0.20], 0.36, 18 if stufe == 0 else 8)
            for s in (-1, 1):
                uhr(n, c + f * s * 0.205, f * s, 0.33, stufe)
    for s in (-1, 1):
        n.quader("StahlHalle", sb.bahn(196.4, s * AB, 0.12), (0.5, 0.5, 0.35), lage(196.4)[2], UP, (1, 0, 0.3, 1))
    if stufe < 2:
        sb.leitschiene(n, T0 + 0.6, 194.6, stufe, False, True, lambda t: trog(t) + 0.2)
        # Geländer nur vor der Treppenbahn und an den Rändern, die Wagen fahren über die Mauerkrone hinweg
        for q0, q1 in ((Q0 + 0.2, -4.2), (-1.4, 1.4), (4.2, Q1 - 0.2)):
            gelaender(n, "StahlHalle", [winkel(T0 + 0.2, q, yk + 0.15) for q in (q0, q1)], 1.0, 1.6, 0, stufe, (1.0, 0.55))
    sb.STAHL = merk


def main():
    k = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        m = Netz()
        turm(m, stufe)
        maschinenhaus(m, stufe)
        cafe(m, stufe)
        halle(m, stufe)
        k["berg_" + nm] = m
    m = Netz()
    turm(m, 2)
    maschinenhaus(m, 2)
    cafe(m, 2)
    halle(m, 2)
    k["berg_kollision"] = m
    k.update({"uhr_%d_33" % i: u for i, u in enumerate(tal.UHREN)})
    schreibe(os.path.join(ZIEL, "sb_berg.glb"), k)


if __name__ == "__main__":
    main()
