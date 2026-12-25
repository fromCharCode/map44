"""Eckhaus am Körnerplatz: Klinkerbau mit Sandstein, Mittelrisalit mit Loggien, Uhrgiebel und zwei Seitengiebeln vor dem Schiefermansarddach.

Aufruf: python pl_koerner.py. Grundriss aus LoD2, Traufe, Dachknick, First und Giebelhöhen aus DOM1, Fassaden nach Foto.
Drei Rahmen: C Eckfront von Süd nach Nord, N Nordfront ab der Ecke, S Südfront bis zur Ecke; w zeigt jeweils zur Straße.
"""
import os

import numpy as np

from bau import UP, dreh, gelaender, schrift, st, zwischen
from haus import Ort, ZIEL, dachflaeche, f, fassade, gaube, obelisk, prisma, schreibe, verdachung
from lib import Netz, kasten_profil

NULL = (5920.0, -291.0)
ECKEN = [(5927.6, -284.8), (5928.2, -294.3), (5910.6, -304.9), (5905.8, -297.2), (5914.9, -291.5), (5914.7, -289.7), (5910.4, -288.2), (5916.1, -280.6)]
C, N, S = Ort(ECKEN[0], ECKEN[1], NULL), Ort(ECKEN[1], ECKEN[2], NULL), Ort(ECKEN[7], ECKEN[0], NULL)
RING = [np.array(e) - np.array(NULL) for e in ECKEN]
LC, LN, LS = (float(np.hypot(*(RING[j] - RING[i]))) for i, j in ((0, 1), (1, 2), (7, 0)))
K, W, Q = "KlinkerLachs", "Werkstein", "Quader"
FU, EG, OG, TR, KN, FI = 3.0, 9.25, 13.05, 17.05, 20.40, 22.0          # Fundament, Gurt, Geschossdecke, Traufe, Dachknick, First
RI = (2.3, 6.2, 1.65)          # Mittelrisalit: von, bis, Vorsprung


def fen(x, yb, w=1.05, h=2.0, **k):
    return f(x, yb, w, h, **dict(dict(gewaende=W, rahmen="Braunrot", senk=(0.5,), quer=0.70, breit=0.17), **k))


def laden(x, w=1.75, h=3.3, **k):
    return f(x, 5.05, w, h, "bogen", **dict(dict(gewaende=W, rahmen="Braunrot", glas="GlasGast", senk=(0.5,), quer=0.62, breit=0.24, tiefe=0.30), **k))


def gurt(n, R, x0, x1, y, h, vor, mat=W):
    n.quader(mat, R.p((x0 + x1) / 2, y, -vor / 2 + 0.05), (x1 - x0, h, vor + 0.10), R.u, UP, st(0.55, 0.0), ohne=("-z",))


def wandfeld(n, R, L, eg, og, stufe, i, ueber=0.12):
    """Erdgeschoss aus Sandstein, zwei Klinkergeschosse, Gurt und Traufgesims"""
    fassade(n, Q, R, [(0, FU), (L, FU)], [(0, EG), (L, EG)], eg, stufe, st(0.5), i)
    fassade(n, K, R, [(0, EG), (L, EG)], [(0, TR), (L, TR)], og, stufe, st(0.35, 1.0), i + 3)
    gurt(n, R, -ueber, L + ueber, EG, 0.26, 0.16)
    gurt(n, R, -ueber, L + ueber, TR - 0.42, 0.16, 0.10)
    gurt(n, R, -ueber, L + ueber, TR - 0.10, 0.30, 0.34)
    if stufe < 2:
        gurt(n, R, -ueber * 0.5, L + ueber * 0.5, 5.0, 0.22, 0.08, Q)


def seitengiebel(n, O, m, stufe, i):
    """Dreiecksgiebel über der Traufe mit Zwillingsfenster, Rundfenster und Aufsätzen"""
    h, dick = 2.55, 0.38
    R, L = O.wand((m - h, 0.0), (m + h, 0.0))
    oben = [(0, 17.75), (0.35, 17.85), (h - 0.18, 21.5), (h + 0.18, 21.5), (L - 0.35, 17.85), (L, 17.75)]
    fassade(n, K, R, [(0, TR), (L, TR)], oben, [fen(h - 0.42, 17.55, 0.62, 1.5, quer=0, senk=(), breit=0.13), fen(h + 0.42, 17.55, 0.62, 1.5, quer=0, senk=(), breit=0.13)], stufe, st(0.35, 1.0), i)
    n.vieleck(K, [R.p(x, y, dick) for x, y in ([(0, TR)] + oben + [(L, TR)])], st(0.5), None, -R.a)
    n.zug(W, [R.p(x, y, dick / 2) for x, y in oben], kasten_profil(0.15, dick + 0.18), R.a, farbe=st(0.6, 0.0))
    rund(n, R, h, 20.1, 0.25, stufe)
    for s in (-1, 1):
        dachflaeche(n, "Schiefer", [O.p(m, -0.3, 21.2), O.p(m, -4.0, 21.2), O.p(m + s * 2.45, -4.0, 17.2), O.p(m + s * 2.45, -0.3, 17.2)], 0.08, "Bretter", "Zink")
        if stufe < 2:
            obelisk(n, R.p(h + s * (h - 0.2), 17.8, dick / 2), 1.15, stufe, W, 0.22)
    n.quader(W, R.p(h, 21.75, dick / 2), (0.46, 0.55, 0.46), R.u, UP, st(0.6, 0.0), ohne=("-y",))
    obelisk(n, R.p(h, 22.0, dick / 2), 1.15, stufe, W, 0.27)


def rund(n, R, x, y, r, stufe):
    """Rundfenster mit Steinring"""
    k = np.linspace(0, 2 * np.pi, {0: 13, 1: 9, 2: 7}[stufe])[:-1]
    n.vieleck("GlasHaus", [R.p(x + r * np.cos(t), y + r * np.sin(t), -0.02) for t in k], (1, 0, 0.4, 1), None, R.a)
    if stufe < 2:
        l = [R.p(x + (r + 0.05) * np.cos(t), y + (r + 0.05) * np.sin(t), -0.02) for t in k]
        n.zug(W, l + l[:2], kasten_profil(0.13, 0.08), R.a, enden=False, farbe=st(0.5, 0.0))


def uhrgiebel(n, stufe):
    """Hauptgiebel der Eckfront: Schultern mit Pyramiden, geschweifte Schrägen, Ädikula mit Rundabschluss"""
    m, h, dick = 4.25, 3.1, 0.42
    R, L = C.wand((m - h, 0.12), (m + h, 0.12))
    l = [(0, 19.0), (0.72, 19.0), (0.80, 19.35), (1.25, 19.80), (1.75, 20.45), (2.15, 21.10), (2.35, 21.45)]
    if stufe == 2:
        l = [l[0], l[1], l[4], l[6]]
    oben = l + [(L - x, y) for x, y in l[::-1]]
    fe = [fen(h + x, 17.55, 0.62, 1.35, quer=0, senk=(), breit=0.10) for x in (-0.82, 0.0, 0.82)]
    fassade(n, K, R, [(0, TR), (L, TR)], oben, fe, stufe, st(0.35, 1.0), 4)
    n.vieleck(K, [R.p(x, y, dick) for x, y in ([(0, TR)] + oben + [(L, TR)])], st(0.5), None, -R.a)
    n.zug(W, [R.p(x, y, dick / 2) for x, y in oben], kasten_profil(0.16, dick + 0.18), R.a, farbe=st(0.6, 0.0))
    for s in (-1, 1):
        n.vieleck(K, ([R.p(h + s * h, TR, 0), R.p(h + s * h, TR, 1.6), R.p(h + s * h, 19.0, 1.6), R.p(h + s * h, 19.0, 0)])[::s], st(0.4, 1.0), None, R.u * s)
        dachflaeche(n, "Schiefer", [C.p(m, -0.2, 21.2), C.p(m, -4.0, 21.2), C.p(m + s * 2.4, -4.0, 18.9), C.p(m + s * 2.4, -0.2, 18.9)], 0.08, "Bretter", "Zink")
        dachflaeche(n, "Schiefer", [C.p(m + s * 2.4, -0.2, 18.9), C.p(m + s * 2.4, -2.0, 18.9), C.p(m + s * 3.12, -2.0, 18.8), C.p(m + s * 3.12, -0.2, 18.8)], 0.08, "Bretter", "Zink")
        obelisk(n, R.p(h + s * (h - 0.35), 19.1, dick / 2), 1.25, stufe, W, 0.27)
        if stufe < 2:
            w = np.linspace(0, 1.5 * np.pi, 8 if stufe == 0 else 5)
            n.zug(W, [R.p(h + s * (h - 0.98 - 0.17 * np.cos(t) * (1 - t / 9)), 19.38 + 0.17 * np.sin(t) * (1 - t / 9), -0.03) for t in w], kasten_profil(0.09, 0.12), R.a, farbe=st(0.6, 0.0))
            obelisk(n, R.p(h + s * 0.86, 21.5, dick / 2), 0.95, stufe, W, 0.17)
        if stufe == 0:
            for x, y, b in ((0.95, 19.35, 0.42), (1.30, 19.70, 0.34), (1.62, 20.10, 0.40), (1.92, 20.55, 0.32), (2.14, 20.95, 0.34)):          # Verzahnung
                n.quader(W, R.p(h + s * (h - x - b / 2), y - 0.12, -0.01), (b, 0.24, 0.04), R.u, UP, st(0.45, 0.0), ohne=("-z",))
    rund(n, R, h, 20.55, 0.30, stufe)
    verdachung(n, R, h, 19.02, 2.7, "dreieck", stufe, W, 0.26)
    # Uhrkartusche vor dem Drillingsfenster
    a = np.linspace(0, 2 * np.pi, 15 if stufe == 0 else 9)[:-1]
    if stufe < 2:
        prisma(n, W, R, [(h + 0.58 * np.cos(t) * (1 + 0.12 * np.cos(4 * t)), 17.95 + 0.55 * np.sin(t) * (1 + 0.12 * np.cos(4 * t))) for t in a], -0.42, -0.18, st(0.6, 0.0), True)
        n.vieleck("Fensterweiss", [R.p(h + 0.30 * np.cos(t), 17.98 + 0.30 * np.sin(t), -0.435) for t in a], st(0.4, 0.0), None, R.a)
        n.stab("Schwarz", R.p(h, 17.98, -0.45), R.p(h, 18.22, -0.45), kasten_profil(0.03, 0.015), R.a)
        n.stab("Schwarz", R.p(h, 17.98, -0.45), R.p(h + 0.14, 17.90, -0.45), kasten_profil(0.035, 0.015), R.a)
        for s in (-1, 1):
            w = np.linspace(0, 1.4 * np.pi, 7 if stufe == 0 else 4)
            n.zug(W, [R.p(h + s * (0.88 - 0.26 * np.cos(t) * (1 - t / 8)), 17.50 + 0.26 * np.sin(t) * (1 - t / 8), -0.28) for t in w], kasten_profil(0.14, 0.18), R.a, farbe=st(0.6, 0.0))
    # Ädikula
    y0, y1 = 21.5, 22.85
    n.quader(W, R.p(h, (y0 + y1) / 2, dick / 2), (1.10, y1 - y0, dick), R.u, UP, st(0.55, 0.0), ohne=("-y",))
    n.quader(W, R.p(h, y1 + 0.07, dick / 2), (1.44, 0.16, dick + 0.26), R.u, UP, st(0.6, 0.0))
    b = np.linspace(0, np.pi, 11 if stufe == 0 else 7 if stufe == 1 else 5)
    prisma(n, W, R, [(h + 0.62 * np.cos(t), y1 + 0.15 + 0.50 * np.sin(t)) for t in b], -0.06, dick + 0.06, st(0.6, 0.0), True)
    if stufe < 2:
        for x, y, bb, hh in ((-0.36, 22.17, 0.09, 1.05), (0.36, 22.17, 0.09, 1.05), (0, 21.70, 0.8, 0.09), (0, 22.66, 0.8, 0.09), (0, 22.1, 0.26, 0.62)):
            n.quader(W, R.p(h + x, y, -0.03), (bb, hh, 0.07), R.u, UP, st(0.4, 0.0), ohne=("-z",))
    dreh(n, W, tuple(R.p(h, 0, dick / 2)[[0, 2]]), [(0.16, 23.45), (0.08, 23.62), (0.17, 23.82), (0.06, 24.0), (0.0, 24.35)], 6 if stufe == 0 else 4, st(0.6, 0.0))


def eckfront(n, stufe):
    a, b, v = RI
    R, L = C.wand((0, 0), (LC, 0))
    bl = [f(x, 9.75, 0.95, 5.9, gewaende=None, rahmen=K, glas=K, senk=(), quer=0, tiefe=0.09) for x in (1.0, 8.1)] if stufe < 2 else []
    wandfeld(n, R, L, [], bl, stufe, 0, 0.18)
    for x in (1.05, 8.05):
        if stufe == 0:          # Rosetten im Erdgeschoss
            k = np.linspace(0, 2 * np.pi, 13)[:-1]
            for r, d in ((0.33, 0.09), (0.17, 0.07)):
                l = [R.p(x + r * np.cos(t), 7.75 + r * np.sin(t), -0.01) for t in k]
                n.zug(W, l + l[:2], kasten_profil(d, 0.07), R.a, enden=False, farbe=st(0.6, 0.0))
    # Risalit mit Portal und zwei Loggien
    for p, q in (((a, 0), (a, v)), ((b, v), (b, 0))):
        R, L = C.wand(p, q)
        wandfeld(n, R, L, [], [], stufe, 1, 0.05)
    R, L = C.wand((a, v), (b, v))
    m = L / 2
    log = dict(gewaende=W, rahmen="Braunrot", glas="GlasGast", senk=(0.33, 0.66), quer=0.72, tiefe=1.45, breit=0.12)
    wandfeld(n, R, L, [laden(m, 2.1, 3.55, senk=(0.25, 0.75), quer=0.66, tiefe=0.45)], [f(m, 9.55, 2.25, 2.70, **log), f(m, 12.85, 2.25, 2.75, "stich", **log)], stufe, 2, 0.18)
    n.quader("Granit", C.p((a + b) / 2, v + 0.35, 4.75), (2.9, 0.34, 0.9), R.u, UP, st(0.5, 0.0), ohne=("-y",))
    # Balkon über dem Portal
    n.quader(W, R.p(m, EG + 0.12, -0.42), (3.3, 0.20, 0.95), R.u, UP, st(0.55, 0.0))
    n.quader(W, R.p(m, 12.55, -0.05), (2.7, 0.50, 0.22), R.u, UP, st(0.45, 0.0), ohne=("-z",))
    platte = [R.p(0, TR + 0.05, 0), R.p(L, TR + 0.05, 0), R.p(L, TR + 0.05, v), R.p(0, TR + 0.05, v)]
    n.vieleck("Zink", platte, st(0.4, 0.0), None, UP)
    if stufe < 2:
        l = [R.p(m - 1.55, EG + 0.2, -0.02), R.p(m - 1.55, EG + 0.2, -0.80), R.p(m + 1.55, EG + 0.2, -0.80), R.p(m + 1.55, EG + 0.2, -0.02)]
        gelaender(n, "Fensterweiss", l, 0.95, 0.8, 0.11, stufe, (1.0, 0.55), 0.022)
        gelaender(n, "StahlDunkel", [R.p(m - 1.1, 12.80, 0.1), R.p(m + 1.1, 12.80, 0.1)], 0.95, 1.1, 0.11, stufe, (1.0, 0.5), 0.02)
        n.quader("Laub", R.p(m, EG + 1.12, -0.80), (2.8, 0.26, 0.24), R.u, UP, st(0.4, 0.0))
        for x in (m - 1.3, m + 1.3):          # Konsolen
            prisma(n, W, R, [(x - 0.17, 8.15), (x + 0.17, 8.15), (x + 0.17, EG), (x - 0.17, EG)], -0.22, 0.0, st(0.6, 0.0))
            n.quader(W, R.p(x, EG - 0.22, -0.32), (0.34, 0.44, 0.5), R.u, UP, st(0.6, 0.0), ohne=("-z", "+y"))
            n.quader(W, R.p(x - np.sign(x - m) * -0.02, 15.30, -0.06), (0.46, 0.75, 0.18), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        n.quader(W, R.p(m, 15.95, -0.08), (0.52, 0.65, 0.24), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        n.quader(W, R.p(m, 8.72, -0.10), (0.50, 0.62, 0.26), R.u, UP, st(0.6, 0.0), ohne=("-z",))
        if stufe == 0:
            schrift(n, "Kassengelb", R, "KAFFEE", m - 0.72, m + 0.72, 7.50, 7.86, 0.36, 0.055, 0.03)


def seiten(n, stufe):
    """Nord- und Südfront mit Läden, Fenstern, Erker, Gauben"""
    dach = lambda u, w: TR + (0.3 - w) * (KN - TR) / 1.8          # noqa: E731
    for O, L0, m, oben, unten, gau, i in ((N, LN, 2.55, [5.95, 8.4, 10.95, 13.35, 17.9], [2.4, 8.1, 13.3, 17.7], [5.95, 8.4, 10.95, 13.35, 17.9], 1), (S, LS, LS - 2.55, [1.5, 4.0, 6.0], [1.6, 4.6, LS - 2.4], [1.5, 4.0, 6.0], 5)):
        R, L = O.wand((0, 0), (L0, 0))
        fe = [fen(x, y) for x in oben for y in (9.95, 13.45)] + [fen(m + s, y, 0.72, 2.0, senk=(), breit=0.14) for s in (-0.46, 0.46) for y in (9.95, 13.45)]
        wandfeld(n, R, L, [laden(x) for x in unten], fe, stufe, i)
        verdachung(n, R, m, 12.18, 2.2, "dreieck", stufe, W, 0.22)
        if stufe < 2:
            for x in unten:
                n.quader(W, R.p(x, 8.72, -0.08), (0.36, 0.62, 0.22), R.u, UP, st(0.6, 0.0), ohne=("-z",))
            n.rohr("Zink", [R.p(m + (2.72 if O is N else -2.72), 4.6, -0.10), R.p(m + (2.72 if O is N else -2.72), TR - 0.2, -0.10)], 0.055, 6 if stufe == 0 else 4, enden=False)
        seitengiebel(n, O, m, stufe, i)
        for x in gau:
            gaube(n, O, x, -0.25, (0, 1), 17.45, 1.35, 1.75, dach, stufe, W, 0.0)
    # Erker der Nordfront
    a, b, v = 10.35, 13.95, 0.75
    R, L = N.wand((a, v), (b, v))
    fassade(n, W, R, [(0, EG), (L, EG)], [(0, 12.75), (L, 12.75)], [fen(x, 10.05, 0.95, 2.1, gewaende=None) for x in (0.65, 1.8, 2.95)], stufe, st(0.45, 0.0), 2)
    for p, q in (((a, 0), (a, v)), ((b, v), (b, 0))):
        R2, L2 = N.wand(p, q)
        fassade(n, W, R2, [(0, EG), (L2, EG)], [(0, 12.75), (L2, 12.75)], [], stufe, st(0.45, 0.0))
    n.quader(W, N.p((a + b) / 2, v / 2, EG - 0.14), (b - a + 0.2, 0.34, v + 0.2), R.u, UP, st(0.55, 0.0))
    n.quader(W, N.p((a + b) / 2, v / 2, 12.85), (b - a + 0.3, 0.22, v + 0.3), R.u, UP, st(0.55, 0.0))
    if stufe < 2:
        gelaender(n, "StahlDunkel", [N.p(a, 0.05, 12.95), N.p(a, v, 12.95), N.p(b, v, 12.95), N.p(b, 0.05, 12.95)], 0.95, 0.9, 0.12, stufe, (1.0, 0.5), 0.02)
        for x in (a + 0.3, (a + b) / 2, b - 0.3):
            n.quader(W, N.p(x, v * 0.35, EG - 0.55), (0.28, 0.55, v * 0.7), R.u, UP, st(0.6, 0.0), ohne=("+y",))
        # Hängeschild an der Ecke
        x, y0, y1 = 0.75, 9.55, 14.1
        n.quader("Schwarz", N.p(x, 0.42, (y0 + y1) / 2), (0.16, y1 - y0, 0.52), R.u, UP, st(0.4, 0.0))
        if stufe == 0:
            for p, q in (((x - 0.085, 0.16), (x - 0.085, 0.68)), ((x + 0.085, 0.68), (x + 0.085, 0.16))):
                R2, L2 = N.wand(p, q)
                for j, z in enumerate("KAFFEE"):
                    schrift(n, "Kassengelb", R2, z, 0.10, 0.42, y1 - 0.62 - 0.72 * j, y1 - 0.17 - 0.72 * j, 0.0, 0.055, 0.025)


def schnitt(p, d, q, e):
    """Schnittpunkt der Geraden p + s d und q + t e"""
    s, _ = np.linalg.solve(np.array([d, -np.asarray(e)]).T, np.asarray(q) - p)
    return np.asarray(p) + s * np.asarray(d)


def dach(n, stufe):
    """Mansarddach über den drei Straßenfronten, flache Rückseite zum Hof, Brandwände"""
    def linie(d):
        g = [(O.xz(0, -d), O.d) for O in (S, C, N)]
        return [schnitt(*g[0], RING[7], RING[6] - RING[7]), schnitt(*g[0], *g[1]), schnitt(*g[1], *g[2]), schnitt(*g[2], RING[2], RING[3] - RING[2])]

    r = lambda p, y: np.array([p[0], y, p[1]])          # noqa: E731
    stufen = [(-0.3, TR), (1.5, KN), (6.0, FI)]
    for (d0, y0), (d1, y1) in zip(stufen[:-1], stufen[1:]):
        a, b = linie(d0), linie(d1)
        for i in range(3):
            dachflaeche(n, "Schiefer", [r(a[i], y0), r(a[i + 1], y0), r(b[i + 1], y1), r(b[i], y1)], 0.10, "Bretter", "Zink")
        if stufe < 2:
            n.zug("Zink", [r(p, y0 + 0.02) for p in a], kasten_profil(0.14, 0.12) if y0 == TR else kasten_profil(0.12, 0.10), UP)
            for i in (1, 2):
                n.stab("Zink", r(a[i], y0 + 0.03), r(b[i], y1 + 0.03), kasten_profil(0.14, 0.06), UP, enden=False)
    s6, a6, b6, n6 = linie(6.0)
    yh = 20.0
    p2, p3, p4, p5 = (r(RING[i], yh) for i in (3, 4, 5, 6))
    s6, a6, b6, n6 = (r(p, FI) for p in (s6, a6, b6, n6))
    for q in ((n6, b6, p3), (n6, p3, p2), (b6, a6, p4), (b6, p4, p3), (a6, s6, p5), (a6, p5, p4)):
        dachflaeche(n, "Dachbahn", list(q), 0.10, "Bretter", "Zink")
    for i in (3, 4, 5):          # Hofseite
        R, L = zwischen(RING[i], RING[i + 1])
        xs = np.arange(1.6, L - 1.0, 2.7)
        fassade(n, "Putz", R, [(0, FU), (L, FU)], [(0, yh), (L, yh)], [f(x, y, 1.1, 1.8, gewaende=None) for x in xs for y in (6.0, 9.95, 13.45, 17.1)], stufe, st(0.5, 0.0), i)
    l15 = linie(1.5)
    for i, a, b, c in ((2, l15[3], n6, 3), (6, l15[0], s6, 7)):          # Brandwände
        R, L = zwischen(RING[i], RING[i + 1])
        x = lambda q: float((np.asarray(q)[[0, -1]] - RING[i]) @ (RING[i + 1] - RING[i]) / L)          # noqa: E731
        o = [(0.0, TR if i == 2 else yh), (x(a), KN), (x(b), FI), (L, yh if i == 2 else TR)]
        o = sorted(o)
        fassade(n, "Putz", R, [(0, FU), (L, FU)], o, [], stufe, st(0.5, 0.0))
    for O, u, w, h in ((N, 9.7, -5.6, 23.3), (N, 16.0, -6.3, 23.2), (S, 3.0, -5.9, 23.2)):
        n.quader("Klinker", O.p(u, w, (20.9 + h) / 2), (1.5, h - 20.9, 0.55), O.p(1, 0, 0) - O.p(0, 0, 0), UP, st(0.6, 1.0), ohne=("-y",))


def main():
    kn = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        n = Netz()
        for t in (eckfront, seiten, uhrgiebel, dach):
            t(n, stufe)
        kn["koerner_" + nm] = n
    n = Netz()
    a, b, v = RI
    um = [C.xz(0, 0), C.xz(a, 0), C.xz(a, v), C.xz(b, v), C.xz(b, 0)] + RING[1:]
    for p, q in zip(um, um[1:] + um[:1]):
        R, L = zwischen(p, q)
        n.vieleck("Kollision", [R.p(0, FU, 0), R.p(L, FU, 0), R.p(L, TR, 0), R.p(0, TR, 0)], st(), None, R.a)
    for q in ((0, 1, 2), (0, 2, 7), (2, 3, 4), (2, 4, 5), (2, 5, 7), (5, 6, 7)):          # Deckel in Traufhöhe
        d = [np.array([RING[i][0], TR, RING[i][1]]) for i in q]
        n.vieleck("Kollision", d if np.cross(d[1] - d[0], d[2] - d[0])[1] > 0 else d[::-1], st(), None, UP)
    kn["koerner_kollision"] = n
    schreibe(os.path.join(ZIEL, "pl_koerner.glb"), kn)


if __name__ == "__main__":
    main()
