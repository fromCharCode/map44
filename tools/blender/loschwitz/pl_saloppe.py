"""Wasserwerk Saloppe an der Elbe: zwei hohe Türme im Westen, Mittelturm, zwei Hallen mit Bogennischen und Lichtband.

Aufruf: python pl_saloppe.py. Grundriss aus LoD2, Höhen aus DOM1 (die LoD2-Höhe des Mittelturms ist 5,5 m zu groß), Fassaden nach Fotos.
u läuft an der Elbfront von West nach Ost, w zeigt zum Fluss (Gebäude bei w < 0).
"""
import os

import numpy as np

from bau import UP, bogen, dreh, gelaender, leibung, st, wand
from haus import Ort, ZIEL, baluster, dachflaeche, eckquader, f, fassade, gaube, helm, prisma, schreibe
from lib import Netz, kasten_profil

NULL = (4095.0, -1530.0)
O = Ort((4052.8, -1530.4), (4137.4, -1507.0), NULL)
OK, RT, SA, SN, SD = "KlinkerOcker", "Klinker", "Quader", "SandsteinNeu", "WerksteinAlt"
E, Q = O.p(1, 0, 0) - O.p(0, 0, 0), O.p(0, 1, 0) - O.p(0, 0, 0)
FU, SO, HA, BA, TR = -5.0, 1.05, 8.75, 11.15, 14.45          # Fundament, Sockelkrone, Hallengesims, Lichtbandkrone, Turmgesims
EV, TS = 18.85, 28.8          # Turmtraufe, Turmfirst
G1, G2 = (6.8, 43.9), (49.6, 87.7)
W1 = [8.95 + 4.1 * i for i in range(9)]
W2 = [54.6] + [59.0 + 4.55 * i for i in range(6)]


def hinter(R, t):
    return type(R)(R.p(0, 0, t), R.u)


def nische(n, R, X, stein, feld, stufe, i):
    """Bogennische mit Ziegelfeld, hohem Fenster in verzahnter Steinrahmung und Austritt"""
    b, yk, stich = 3.05, 6.75, 0.85
    if stufe == 2:
        n.vieleck(feld, [R.p(x, y, -0.03) for x, y in ((X - b / 2, SO + 0.25), (X + b / 2, SO + 0.25), (X + b / 2, yk + 0.3), (X, yk + stich), (X - b / 2, yk + 0.3))], st(0.35), None, R.a)
        n.vieleck("GlasHaus", [R.p(x, y, -0.05) for x, y in ((X - 0.95, SO + 0.4), (X + 0.95, SO + 0.4), (X + 0.95, 6.3), (X - 0.95, 6.3))], (1, 0, 0.5, 1), None, R.a)
        n.quader("Zink", R.p(X, 1.75, -0.5), (2.7, 1.1, 1.0), R.u, UP, st(0.4, 0.0), ohne=("-z",))
        return None
    o = bogen(X, b, yk, SO + 0.25, stich, 8 if stufe == 0 else 4)
    H = hinter(R, 0.42)
    leibung(n, stein, R, o, 0.42, st(0.45, 0.0, 0.8))
    fassade(n, feld, H, [(X - b / 2, SO + 0.25), (X + b / 2, SO + 0.25)], [(x, y) for x, y in o["oben"]], [f(X, SO + 0.30, 1.85, 5.0, "stich", gewaende=stein, rahmen="StahlDunkel", glas="GlasHaus", senk=(0.25, 0.5, 0.75) if stufe == 0 else (0.5,), quer=0.55, breit=0.24, tiefe=0.16)], stufe, st(0.35, 1.0), i)
    if stufe == 0:
        for s in (-1, 1):
            for j in range(6):
                if j % 2 == 0:
                    n.quader(stein, H.p(X + s * 1.27, SO + 0.75 + j * 0.80, -0.01), (0.34, 0.42, 0.07), R.u, UP, st(0.45, 0.0), ohne=("-z",))
    # Austritt aus Stahl mit geschlossener Brüstung
    n.quader("StahlDunkel", R.p(X, SO + 0.18, -0.52), (2.75, 0.14, 1.1), R.u, UP, st(0.5, 0.0))
    for a, c in (((X - 1.36, -1.05), (X + 1.36, -1.05)), ((X - 1.36, 0.0), (X - 1.36, -1.05)), ((X + 1.36, -1.05), (X + 1.36, 0.0))):
        p, q = R.p(a[0], SO + 0.25, a[1]), R.p(c[0], SO + 0.25, c[1])
        n.stab("StahlDunkel", p + UP * 1.05, q + UP * 1.05, kasten_profil(0.06, 0.05), UP)
        n.vieleck("Lochblech", [p + UP * 0.05, q + UP * 0.05, q + UP * 0.98, p + UP * 0.98], st(0.4, 0.0), None, None, True)
    return o


def halle(n, stufe, u0, u1, xs, neu):
    """Halle zur Elbe: Sockel, Nischenwand, Lichtband, dahinter flaches Satteldach"""
    R, L = O.wand((u0, 0), (u1, 0))
    X = [x - u0 for x in xs]
    teile = []          # [von, bis, Stein, Feld]
    if neu:
        teile = [(0.0, 4.1, OK, OK), (4.1, X[0] + 2.2, SA, OK), (X[0] + 2.2, X[-1] + 2.27, SN, RT), (X[-1] + 2.27, L, RT, RT)]
    else:
        teile = [(0.0, L, SA, OK)]
    for a, b, stein, feld in teile:
        o = [nische(n, R, x, stein, feld, stufe, int(x)) for x in X if a < x < b]
        if o:
            wand(n, stein, R, [(a, SO), (b, SO)], [(a, HA), (b, HA)], [q for q in o if q], st(0.45, 1.0))
        else:
            kl = [f((a + b) / 2 - (0.4 if a else -0.0), y, 0.85, 1.15, "stich", gewaende=SA if a < 1 else SN, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.0, breit=0.18) for y in (2.0, 5.3)]
            fassade(n, stein, R, [(a, SO), (b, SO)], [(a, HA), (b, HA)], kl, stufe, st(0.35, 1.0), 3)
            if a > 1 and stufe < 2:
                eckquader(n, R, L, -1, SO, HA, stufe, SN, 0.9, 0.55)
    # Sockel aus großen Quadern mit Anlauf
    n.vieleck(SA, [R.p(0, FU, -0.42), R.p(L, FU, -0.42), R.p(L, SO, -0.06), R.p(0, SO, -0.06)], st(0.5), None, None)
    if neu:          # Stirn des Sockels neben dem Ostgiebel
        n.vieleck(SA, [R.p(L, FU, -0.42), R.p(L, FU, 0.1), R.p(L, SO, 0.1), R.p(L, SO, -0.06)], st(0.5), None, R.u)
    if stufe < 2:
        n.quader(SA, R.p(L / 2, SO + 0.02, -0.10), (L, 0.26, 0.40), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        for y, d in ((HA - 0.15, 0.30), (HA + 0.12, 0.46)):
            n.quader(SN if neu else SA, R.p(L / 2, y, -d / 2 + 0.05), (L, 0.24, d), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        if stufe == 0:
            for i in range(int(L / 0.62)):
                n.quader(SN if neu else SA, R.p(0.31 + i * 0.62, HA - 0.36, -0.08), (0.24, 0.18, 0.18), R.u, UP, st(0.5, 0.0), ohne=("-z", "+y"))
    # Lichtband
    n.vieleck("Zink", [R.p(0, HA + 0.24, -0.3), R.p(L, HA + 0.24, -0.3), R.p(L, HA + 0.27, 0.55), R.p(0, HA + 0.27, 0.55)], st(0.4, 0.0), None, UP)
    B = hinter(R, 0.5)
    y0, y1 = HA + 0.25, BA - 0.25
    n.vieleck("GlasLicht", [B.p(0, y0, 0), B.p(L, y0, 0), B.p(L, y1, 0), B.p(0, y1, 0)], (1, 0, 0.75, 1), None, R.a)
    if stufe < 2:
        m = int(L / (1.05 if stufe == 0 else 4.2))
        for i in range(m + 1):
            n.stab("Grau", B.p(L * i / m, y0, -0.04), B.p(L * i / m, y1, -0.04), kasten_profil(0.09, 0.08), R.a, enden=False)
        for y in (y0 + 0.08, (y0 + y1) / 2 + 0.25, y1 - 0.05):
            n.stab("Grau", B.p(0, y, -0.04), B.p(L, y, -0.04), kasten_profil(0.10, 0.08), R.a)
    n.quader("Zink", B.p(L / 2, BA - 0.12, -0.20), (L, 0.26, 0.60), R.u, UP, st(0.4, 0.0), ohne=("-z",))
    # Dach: flache Streifen, dazwischen Satteldach
    pr = [(-0.4, BA), (-7.0, 11.3), (-13.6, 13.55), (-19.6, 11.35), (-23.2, 11.3), (-23.2, 9.1), (-25.8, 8.4)]
    for i, ((a, y), (b, z)) in enumerate(zip(pr[:-1], pr[1:])):
        mat = ("Dachbahn", "Schiefer", "Schiefer", "Dachbahn", "ZinkDach", "Schiefer")[i]
        q = [O.p(u0, a, y), O.p(u1, a, y), O.p(u1, b, z), O.p(u0, b, z)]
        n.vieleck(mat, q, st(0.4, 1.0))
    # Rückseite zum Hof
    R, L = O.wand((u1, -25.8), (u0, -25.8))
    fe = [f(x, 3.1, 1.4, 3.4, "stich", gewaende=SA, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.6, breit=0.2) for x in np.arange(2.6, L - 1.5, 4.1)]
    fassade(n, OK, R, [(0, 0.4), (L, 0.4)], [(0, 8.4), (L, 8.4)], fe, stufe, st(0.45, 1.0), 5)


def ostgiebel(n, stufe):
    """Ostwand der Halle mit Schultergiebel und Balkonen"""
    R, L = O.wand((G2[1], 0), (G2[1], -25.8))
    oben = [(0, HA + 0.2), (0.5, HA + 1.6), (1.4, BA + 0.55), (7.0, BA + 0.75), (13.0, 14.35), (14.2, 14.35), (19.6, 11.9), (23.3, 11.8), (23.35, 9.3), (L, 8.7)]
    fe = [f(x, y, 1.1, 1.9, "stich", gewaende=SN, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.6, breit=0.2) for x in (5.0, 9.5, 14.0, 18.5) for y in (2.7, 6.3)] + [f(11.8, 10.2, 1.3, 2.1, "bogen", gewaende=SN, rahmen="Gruen", glas="GlasHaus", quer=0.5, breit=0.2)]
    fassade(n, RT, R, [(0, FU), (L, FU)], oben, fe, stufe, st(0.4, 1.0), 2)
    n.vieleck(RT, [R.p(x, y, 0.5) for x, y in oben + [(L, 8.0), (0, 8.0)]], st(0.4), None, -R.a)
    n.zug(SN, [R.p(x, y, 0.2) for x, y in oben], kasten_profil(0.18, 0.72), R.a, farbe=st(0.5, 0.0))
    if stufe < 2:
        eckquader(n, R, 0, 1, SO, HA, stufe, SN, 0.9, 0.55)
        for y in (2.6, 6.2):
            n.quader("StahlDunkel", R.p(5.0, y - 0.1, -0.75), (3.4, 0.14, 1.5), R.u, UP, st(0.5, 0.0))
            gelaender(n, "StahlDunkel", [R.p(3.35, y, 0), R.p(3.35, y, -1.45), R.p(6.65, y, -1.45), R.p(6.65, y, 0)], 1.05, 1.2, 0.12, stufe, (1.0,), 0.022)


def turm(n, stufe, w0, w1, alt):
    """Hoher Turm: Quadersockel, Ziegelschaft mit Bogenfenster und Rundfenster, heller Aufsatz, steiles Schieferdach"""
    u0, u1 = 0.0, 6.75
    for i, (R, L) in enumerate(O.waende(u0, u1, w0, w1)):          # 0 Elbe, 1 Ost, 2 Hang, 3 West
        zier = SD if (i == 3 or i == 2) else SA
        n.vieleck(SA if i == 0 else SD, [R.p(-0.42, FU, -0.42), R.p(L + 0.42, FU, -0.42), R.p(L + 0.08, SO, -0.08), R.p(-0.08, SO, -0.08)], st(0.55), None, None)
        x = L / 2
        o = f(x, 2.3, 1.25, 4.2, "bogen", gewaende=zier, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.55, breit=0.30, tiefe=0.24)
        fassade(n, OK, R, [(0, SO), (L, SO)], [(0, TR), (L, TR)], [o] if i != 1 else [], stufe, st(0.35 if i in (0, 1) else 0.6, 1.0), i)
        n.quader(zier, R.p(x, SO, -0.10), (L + 0.3, 0.34, 0.36), R.u, UP, st(0.55, 0.0), ohne=("-z",))
        if i != 1:          # Rundfenster in verziertem Rahmen
            a = np.linspace(0, 2 * np.pi, 13 if stufe == 0 else 9)[:-1]
            y = 11.0
            n.vieleck("Gruen" if stufe < 2 else zier, [R.p(x + 0.62 * np.cos(t), y + 0.62 * np.sin(t), -0.04) for t in a], st(0.4, 0.0), None, R.a)
            if stufe < 2:
                n.vieleck("GlasHaus", [R.p(x + 0.48 * np.cos(t), y + 0.48 * np.sin(t), -0.06) for t in a], (1, 0, 0.8, 1), None, R.a)
                k = [R.p(x + 0.78 * np.cos(t), y + 0.78 * np.sin(t), -0.05) for t in a]
                n.zug(zier, k + k[:2], kasten_profil(0.30, 0.16), R.a, farbe=st(0.55, 0.0), enden=False)
                for dx, dy in ((0, 0.98), (0, -0.98), (0.98, 0), (-0.98, 0)):
                    n.quader(zier, R.p(x + dx, y + dy, -0.08), (0.40, 0.40, 0.22), R.u, UP, st(0.55, 0.0), ohne=("-z",))
        for s, e in ((0, 1), (L, -1)):
            eckquader(n, R, s, e, SO + 0.17, TR - 0.8, stufe, zier, 0.95, 0.60)
        # Konsolgesims
        for y, h, d in ((TR - 0.72, 0.22, 0.18), (TR - 0.12, 0.34, 0.46)):
            n.quader(SD, R.p(x, y, -d / 2 + 0.02), (L + 2 * d, h, d), R.u, UP, st(0.65, 0.0), ohne=("-z",))
        if stufe == 0:
            for j in range(9):
                n.quader(SD, R.p(L * (j + 0.5) / 9, TR - 0.44, -0.16), (0.26, 0.34, 0.32), R.u, UP, st(0.65, 0.0), ohne=("-z", "+y"))
        # heller Aufsatz mit Zwillingsfenstern
        fassade(n, SN, R, [(0, TR), (L, TR)], [(0, EV), (L, EV)], [f(x + s * 0.92, TR + 0.95, 1.15, 2.15, "bogen", gewaende=SN, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.55, breit=0.14) for s in (-1, 1)], stufe, st(0.25, 1.0), i + 2)
        for y, d in ((TR + 0.16, 0.16), (EV - 0.12, 0.26)):
            n.quader(SN, R.p(x, y, -d / 2 + 0.02), (L + 2 * d, 0.26, d), R.u, UP, st(0.3, 0.0), ohne=("-z",))
    # Ecklisenen und Obelisken
    for u in (u0 + 0.12, u1 - 0.12):
        for w in (w0 + 0.12, w1 - 0.12):
            n.quader(SN, O.p(u, w, (TR + EV) / 2 + 0.2), (0.72, EV - TR + 0.4, 0.72), E, UP, st(0.3), ohne=("-y",))
            p = O.p(u, w, EV + 0.4)
            c = [np.array([p[0], p[2]]) + a * E[[0, 2]] * 0.42 + b * Q[[0, 2]] * 0.42 for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
            helm(n, SN, c, (p[0], p[2]), [(1.0, EV + 0.4), (1.0, EV + 0.62), (0.72, EV + 0.66), (0.12, EV + 3.3), (0.0, EV + 3.35)], st(0.35, 0.0))
    # Steildach mit kurzem First, Kugelspitzen, Gauben
    m, t = (w0 + w1) / 2, 0.22
    a = [(u0 - t, w1 + t), (u1 + t, w1 + t), (u1 + t, w0 - t), (u0 - t, w0 - t)]
    k = [(u0 + 0.75, w1 - 0.72), (u1 - 0.75, w1 - 0.72), (u1 - 0.75, w0 + 0.72), (u0 + 0.75, w0 + 0.72)]
    f0, f1 = (u0 + u1) / 2 - 0.75, (u0 + u1) / 2 + 0.75
    y0, yk = EV + 0.02, EV + 1.75
    for i in range(4):
        j = (i + 1) % 4
        dachflaeche(n, "Schiefer", [O.p(*a[i], y0), O.p(*a[j], y0), O.p(*k[j], yk), O.p(*k[i], yk)], dick=0.06, rand="Zink")
    e = 0.14
    dachflaeche(n, "Schiefer", [O.p(*k[0], yk), O.p(*k[1], yk), O.p(f1, m + e, TS), O.p(f0, m + e, TS)], dick=0.06, rand="Zink")
    dachflaeche(n, "Schiefer", [O.p(*k[2], yk), O.p(*k[3], yk), O.p(f0, m - e, TS), O.p(f1, m - e, TS)], dick=0.06, rand="Zink")
    dachflaeche(n, "Schiefer", [O.p(*k[1], yk), O.p(*k[2], yk), O.p(f1, m - e, TS), O.p(f1, m + e, TS)], dick=0.06, rand="Zink")
    dachflaeche(n, "Schiefer", [O.p(*k[3], yk), O.p(*k[0], yk), O.p(f0, m + e, TS), O.p(f0, m - e, TS)], dick=0.06, rand="Zink")
    n.quader("Zink", O.p((f0 + f1) / 2, m, TS + 0.03), (f1 - f0 + 0.1, 0.10, 0.34), E, UP, st(0.4, 0.0))
    for u in (f0 + 0.1, f1 - 0.1):
        p = O.p(u, m, 0)
        dreh(n, "Zink", (p[0], p[2]), [(0.07, TS), (0.05, TS + 1.0), (0.05, TS + 1.02), (0.24, TS + 1.18), (0.24, TS + 1.40), (0.0, TS + 1.55)], 8 if stufe == 0 else 4, st(0.4, 0.0))
    if stufe < 2:
        steil = (TS - yk) / (k[0][1] - m - e)
        steilu = (TS - yk) / (f0 - k[3][0])
        y = 22.8
        hw = lambda u, w: yk + steil * (k[0][1] - abs(w - m) - m)          # noqa: E731
        hu = lambda u, w: yk + steilu * (abs(k[0][0] - (u0 + u1) / 2) - abs(u - (u0 + u1) / 2))          # noqa: E731
        ow, ou = k[0][1] - m - (y - yk) / steil + 0.15, abs(k[0][0] - (u0 + u1) / 2) - (y - yk) / steilu + 0.15
        for u, w, r, h in (((u0 + u1) / 2, m + ow, (0, 1), hw), ((u0 + u1) / 2, m - ow, (0, -1), hw), ((u0 + u1) / 2 + ou, m, (1, 0), hu), ((u0 + u1) / 2 - ou, m, (-1, 0), hu)):
            gaube(n, O, u, w, r, y, 0.95, 1.35, h, stufe, "Schiefer", 0.0)


def westbau(n, stufe):
    """Trakt zwischen den Türmen mit hohen Dreierfenstern, Bogenfenstern und doppelläufiger Freitreppe"""
    a, b = -21.2, -5.7
    R, L = O.wand((0.35, a), (0.35, b))
    n.vieleck(SD, [R.p(0, FU, -0.2), R.p(L, FU, -0.2), R.p(L, SO, -0.08), R.p(0, SO, -0.08)], st(0.6), None, None)
    xs = [L * (i + 0.5) / 3 for i in range(3)]
    unten = [f(x, SO + 0.25, 3.0, 5.6, "recht", gewaende=SD, rahmen="StahlDunkel", glas="GlasHaus", senk=(), quer=0.62, breit=0.34, tiefe=0.45) for x in xs]
    oben = [f(x, 8.7, 3.4, 3.5, "bogen", gewaende=SD, rahmen="StahlDunkel", glas="GlasHaus", senk=(), quer=0.0, breit=0.40, tiefe=0.40) for x in xs]
    fassade(n, OK, R, [(0, SO), (L, SO)], [(0, TR), (L, TR)], unten + oben, stufe, st(0.6, 1.0), 2)
    for y, h, d in ((SO, 0.3, 0.3), (7.9, 0.45, 0.35), (TR - 0.5, 0.3, 0.25), (TR - 0.1, 0.3, 0.5)):
        n.quader(SD, R.p(L / 2, y, -d / 2 + 0.02), (L, h, d), R.u, UP, st(0.65, 0.0), ohne=("-z",))
    if stufe < 2:
        for x in xs:
            for s in (-0.5, 0.5):          # Steinpfosten der Dreierfenster
                n.quader(SD, R.p(x + s, SO + 3.05, 0.18), (0.30, 5.6, 0.34), R.u, UP, st(0.6, 0.0), ohne=("+y", "-y", "-z"))
                n.quader(SD, R.p(x + s, 10.2, 0.16), (0.26, 3.05, 0.30), R.u, UP, st(0.6, 0.0), ohne=("+y", "-y", "-z"))
        for x in [0.35] + [(xs[i] + xs[i + 1]) / 2 for i in range(2)] + [L - 0.35]:
            for y0, y1 in ((SO + 0.15, 7.7), (8.15, TR - 0.65)):
                n.quader(SD, R.p(x, (y0 + y1) / 2, -0.12), (0.75, y1 - y0, 0.30), R.u, UP, st(0.6), ohne=("-z", "+y", "-y"))
    n.vieleck("Dachbahn", [O.p(0.35, a, TR + 0.02), O.p(0.35, b, TR + 0.02), O.p(6.75, b, TR + 0.02), O.p(6.75, a, TR + 0.02)], st(0.4, 0.0), None, UP)
    R2, L2 = O.wand((6.75, b), (6.75, a))
    fassade(n, OK, R2, [(0, 8.0), (L2, 8.0)], [(0, TR), (L2, TR)], [], stufe, st(0.5))
    if stufe < 2:
        gelaender(n, "StahlDunkel", [R.p(0.2, TR + 0.04, 0.1), R.p(L - 0.2, TR + 0.04, 0.1)], 0.9, 1.9, 0.0, stufe, (1.0, 0.5))
    # Freitreppe: Podest vor der Tür, an beiden Enden Läufe hinab zur Mitte
    m = (a + b) / 2
    n.quader(SD, O.p(-1.25, m, (FU + SO) / 2), (3.2, SO - FU, L - 0.4), E, UP, st(0.6), ohne=("-y",))
    unt = -2.35
    for s in (-1, 1):
        w0, w1 = m + s * 1.6, m + s * 5.4          # Fuß und Kopf des Laufs
        n.quader(SA, O.p(-4.2, m + s * 6.5, (FU + SO) / 2), (2.7, SO - FU, 2.2), E, UP, st(0.55), ohne=("-y",))
        k = 18 if stufe == 0 else 9 if stufe == 1 else 5
        for i in range(k):
            z0, z1 = w0 + (w1 - w0) * i / k, w0 + (w1 - w0) * (i + 1) / k
            y = unt + (SO - unt) * (i + 1) / k
            n.quader("Granit", O.p(-4.0, (z0 + z1) / 2, (y - 5.0) / 2 - 0.0), (2.2, y + 5.0, abs(z1 - z0)), E, UP, st(0.5, 0.0), ohne=("-y",))
        # Wange mit Steinbrüstung
        for u in (-5.3,):
            q = [(w0, unt - 0.2), (w1, SO - 0.0), (w1, SO + 0.95), (w0, unt + 0.85)]
            R3, _ = O.wand((u, a), (u, b))
            pts = [(w - a, y) for w, y in q]
            pts = pts if s > 0 else pts[::-1]
            prisma(n, SA, R3, pts, -0.12, 0.28, st(0.55), True)
            fuss = [(w0 - a, FU), (w1 - a, FU), (w1 - a, SO), (w0 - a, unt)]
            prisma(n, SA, R3, fuss if s > 0 else fuss[::-1], -0.06, 0.2, st(0.55), True)
        baluster(n, [O.p(-5.35, m + s * 5.5, SO), O.p(-5.35, m + s * 7.5, SO), O.p(-2.9, m + s * 7.5, SO)], stufe, SA, 0.95, 0.36)
    baluster(n, [O.p(-2.75, m - 5.0, SO), O.p(-2.75, m + 5.0, SO)], stufe, SD, 0.95, 0.36)


def mittelturm(n, stufe):
    u0, u1, w0, w1 = 43.9, 49.6, -6.2, 0.45
    tr = 14.9
    for i, (R, L) in enumerate(O.waende(u0, u1, w0, w1)):
        x = L / 2
        if i == 0:
            n.vieleck(SA, [R.p(-0.3, FU, -0.7), R.p(L + 0.3, FU, -0.7), R.p(L + 0.05, SO, -0.1), R.p(-0.05, SO, -0.1)], st(0.5), None, None)
            for s in (0.35, L - 0.35):          # Strebepfeiler
                prisma(n, SA, O.wand((u0 + s, w1), (u0 + s, w1 - 1.0))[0], [(-1.15, FU), (0.0, FU), (0.0, SO), (-0.35, SO)], -0.42, 0.42, st(0.5), True)
        kl = [f(x, y, 0.95, 1.5, "stich", gewaende=SA, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.0, breit=0.2) for y in (1.9, 5.2)] if i == 0 else []
        ob = [f(x + s * 0.92, 10.6, 1.35, 2.5, "bogen", gewaende=SA, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.5, breit=0.22) for s in (-1, 1)] if i != 2 else []
        fassade(n, OK, R, [(0, SO if i == 0 else FU if i != 2 else 8.0), (L, SO if i == 0 else FU if i != 2 else 8.0)], [(0, tr), (L, tr)], kl + ob, stufe, st(0.45, 1.0), i + 1)
        for s, e in ((0, 1), (L, -1)):
            eckquader(n, R, s, e, SO if i == 0 else 8.5, tr - 0.5, stufe, SA, 0.95, 0.6)
        n.quader(SA, R.p(x, tr - 0.15, -0.16), (L + 0.7, 0.34, 0.36), R.u, UP, st(0.55, 0.0), ohne=("-z",))
        if i == 0:
            n.quader(SA, R.p(x, SO, -0.12), (L + 0.2, 0.3, 0.36), R.u, UP, st(0.5, 0.0), ohne=("-z",))
            n.quader(SA, R.p(x, 9.95, -0.55), (4.3, 0.28, 1.15), R.u, UP, st(0.55, 0.0), ohne=("-z",))          # Steinbalkon auf Konsolen
            baluster(n, [R.p(0.75, 10.1, 0.0), R.p(0.75, 10.1, -0.98), R.p(L - 0.75, 10.1, -0.98), R.p(L - 0.75, 10.1, 0.0)], stufe, SA, 0.9, 0.34)
            if stufe < 2:
                for s in (-1.6, -0.55, 0.55, 1.6):
                    n.quader(SA, R.p(x + s, 9.45, -0.35), (0.34, 0.75, 0.70), R.u, UP, st(0.6, 0.0), ohne=("-z",))
                for y in (1.7, 5.0):
                    n.quader("Lochblech", R.p(x, y + 0.45, -0.5), (1.7, 1.0, 0.95), R.u, UP, st(0.4, 0.0), ohne=("-z", "+y"))
    t, m, k = 0.55, ((u0 + u1) / 2, (w0 + w1) / 2), [(u0, w1), (u1, w1), (u1, w0), (u0, w0)]
    aus = [(u0 - t, w1 + t), (u1 + t, w1 + t), (u1 + t, w0 - t), (u0 - t, w0 - t)]
    inn = [(m[0] + (a - m[0]) * 0.80, m[1] + (b - m[1]) * 0.80) for a, b in k]
    for i in range(4):
        j = (i + 1) % 4
        dachflaeche(n, "Schiefer", [O.p(*aus[i], tr), O.p(*aus[j], tr), O.p(*inn[j], tr + 1.05), O.p(*inn[i], tr + 1.05)], dick=0.08, rand="Zink")
        dachflaeche(n, "Schiefer", [O.p(*inn[i], tr + 1.05), O.p(*inn[j], tr + 1.05), O.p(*m, 22.3)], dick=0.06, rand="Zink")
    p = O.p(*m, 0)
    dreh(n, "Zink", (p[0], p[2]), [(0.22, 21.9), (0.10, 22.5), (0.20, 22.7), (0.05, 22.95), (0.03, 24.1), (0.0, 24.15)], 8 if stufe == 0 else 4, st(0.4, 0.0))
    if stufe < 2:
        for u, w, r in ((m[0], m[1] + 2.35, (0, 1)), (m[0] + 2.02, m[1], (1, 0)), (m[0] - 2.02, m[1], (-1, 0))):
            gaube(n, O, u, w, r, 17.0, 0.9, 1.1, lambda a, b: 22.3 - 6.35 * max(abs(a - m[0]) / 2.28, abs(b - m[1]) / 2.66), stufe, "Schiefer", 0.5)
    # Quertrakt hinter dem Mittelturm
    a, b, c, d, y = 43.95, 49.55, -26.2, -6.2, 14.45
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):
        if i == 0:
            continue
        fe = [f(x, 9.2, 1.3, 2.8, "bogen", gewaende=SA, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0.5, breit=0.2) for x in ((1.6, 4.0) if L < 8 else ())]
        fassade(n, OK, R, [(0, 0.4 if i == 2 else 8.0), (L, 0.4 if i == 2 else 8.0)], [(0, y), (L, y)], fe, stufe, st(0.45, 1.0), i)
        n.quader(SA, R.p(L / 2, y - 0.1, -0.12), (L + 0.4, 0.34, 0.32), R.u, UP, st(0.55, 0.0), ohne=("-z",))
    n.vieleck("Dachbahn", [O.p(a, c, y), O.p(a, d, y), O.p(b, d, y), O.p(b, c, y)], st(0.4, 0.0), None, UP)


def nebenbauten(n, stufe):
    for a, b, c, d, y in ((18.55, 30.5, -30.0, -25.8, 7.95), (62.0, 69.15, -28.3, -25.8, 7.95)):
        for i, (R, L) in enumerate(O.waende(a, b, c, d)):
            if i:
                fassade(n, OK, R, [(0, 0.6), (L, 0.6)], [(0, y), (L, y)], [f(x, 2.8, 1.0, 1.7, "stich", gewaende=SA, rahmen="Gruen", glas="GlasHaus", senk=(0.5,), quer=0, breit=0.16) for x in np.arange(1.6, L - 1, 2.6)], stufe, st(0.45), i)
        n.vieleck("Dachbahn", [O.p(a, c, y), O.p(a, d, y), O.p(b, d, y), O.p(b, c, y)], st(0.4, 0.0), None, UP)


def main():
    kn = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        n = Netz()
        halle(n, stufe, *G1, W1, False)
        halle(n, stufe, *G2, W2, True)
        ostgiebel(n, stufe)
        turm(n, stufe, -5.75, 0.0, False)
        turm(n, stufe, -27.4, -21.2, True)
        westbau(n, stufe)
        mittelturm(n, stufe)
        nebenbauten(n, stufe)
        kn["saloppe_" + nm] = n
    n = Netz()
    for a, b, c, d, y0, y1 in ((0, 87.7, -25.8, 0.05, FU, 11.4), (0, 6.75, -27.4, 0.0, FU, 14.5), (0, 6.75, -5.75, 0.0, 14, 20), (0, 6.75, -27.4, -21.2, 14, 20), (43.9, 49.6, -26.2, 0.45, FU, 14.5), (18.55, 30.5, -30, -25.8, FU, 8), (62, 69.15, -28.3, -25.8, FU, 8), (-2.85, 0.35, -21.0, -5.9, FU, SO), (-5.4, -2.7, -21.0, -18.8, FU, SO + 0.9), (-5.4, -2.7, -8.0, -5.9, FU, SO + 0.9)):
        n.quader("Kollision", O.p((a + b) / 2, (c + d) / 2, (y0 + y1) / 2), (b - a, y1 - y0, d - c), E, UP, ohne=("-y",))
    m = -13.45
    for s in (-1, 1):          # Treppenläufe als Rampen
        R, _ = O.wand((-5.2, -21.2), (-5.2, -5.7))
        q = [(m + s * 1.6 + 21.2, FU), (m + s * 5.45 + 21.2, FU), (m + s * 5.45 + 21.2, SO), (m + s * 1.6 + 21.2, -2.3)]
        prisma(n, "Kollision", R, q if s > 0 else q[::-1], 0.0, 2.4, st(0.4), True)
    kn["saloppe_kollision"] = n
    schreibe(os.path.join(ZIEL, "pl_saloppe.glb"), kn)


if __name__ == "__main__":
    main()
