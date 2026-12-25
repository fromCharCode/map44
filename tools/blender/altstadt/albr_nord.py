"""Schloss Albrechtsberg, Gartenseite: Vorfahrt, Freitreppe zwischen zwei Terrassen, Parterre mit Rundbecken, Bogenmauer mit
Löwenbrunnen, Wasserbecken und Auffahrten zwischen Stufenmauern.

Grundriss nach amtlichem Luftbild 2024 (auf 0,3 m), Höhen aus der Befliegung (1 m), Gliederung nach Fotos.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import steinbalustrade
from albrlib import *
from albrlib import _an_ as _an
from albr_terrasse import flaeche, stufe
from albr_tuerme import kandelaber_

INFO = {"file": "albr_nord.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 9.0, "zelle": 24.0, "boden": -7.2,
        "notes": "Schloss Albrechtsberg, Terrassen und Wasserbecken im Norden: Lage nach Luftbild, Höhen aus der Befliegung."}
ANSICHTEN = {
    'foto263': _an((-.3, -4.6, -84.0), (-.3, 4.0, -9), 58, (330, 38)), 'foto327': _an((-.3, -4.6, -104), (-.3, 1.0, -9), 40, (330, 45)), 'foto42': _an((10.5, -4.6, -104), (2.0, -2.0, -50), 62, (320, 42)),
    'foto26': _an((-20.0, .4, -43), (-4, 1.6, -20), 62, (310, 40)), 'foto27': _an((-17.0, -1.6, -59), (-8, .6, -38), 62, (310, 40)), 'luft': _an((-34, 26, -108), (0, -3, -48), 50, (320, 48)), 'brunnen': _an((2.4, -5.0, -69), (-.3, -4.6, -59), 50, (330, 40)),
}
AX = -.30                                                           # Gartenachse
XW, XO = AX - 13.5, AX + 13.5                                       # Stufenmauern an den Auffahrten
RA = 20.3                                                           # Außenkante der Auffahrten ab Achse
VO, OT, PA, RI, WO, WU = -.28, -.20, -2.85, -2.80, -3.68, -6.28     # Vorfahrt, obere Terrassen, Parterre, Beckenring, Wasser oben und unten
GU_ = -5.70                                                         # unterer Rasen
TU, TO = -31.45, -25.35                                             # Freitreppe: Fuß und Kopf
TW, TE = -5.0, 5.1                                                  # Innenkanten der Terrassen an der Treppe
ZP = -54.0                                                          # Nordkante des Parterres
BC, BR_ = (AX, -52.25), 7.85                                        # Bogenmauer
BX = math.sqrt(BR_ ** 2 - (ZP - BC[1]) ** 2)
EC, ER_ = (AX, -81.4), 13.5                                         # Bordmauer vor dem Rasen
RZ = (-94, -92, -88, -84, -80, -76, -72, -70, -68, -66, -64, -62, -60, -58, -56, -54, -50, -46, -44, -42, -40, -38, -36, -34, -32, -30, -28, -26, -24, -22, -18)
RY = (-6.15, -6.12, -6.02, -5.97, -5.86, -5.60, -5.20, -4.95, -4.75, -4.55, -4.35, -4.13, -3.90, -3.68, -3.50, -3.30, -3.10, -2.80, -2.60, -2.40, -2.20, -2.0, -1.80, -1.60, -1.40, -1.17, -.95, -.80, -.65, -.48, -.33)


def rampe(z):
    return float(np.interp(z, RZ, RY))


def bogen(R, c, a0, a1, n):
    """Kreisbogen, Winkel 0 = Norden, positiv nach Osten"""
    return [(c[0] + R * math.sin(a), c[1] - R * math.cos(a)) for a in np.linspace(a0, a1, n)]


def efeu(g, w, s0, s1, y0, y1, rng, dichte=70):
    """Efeu: geschlossene grüne Fläche dicht vor der Mauer, darauf einzelne Blätter; y0, y1 = Zahl oder y(s)"""
    f0 = y0 if callable(y0) else (lambda s: y0)
    f1 = y1 if callable(y1) else (lambda s: y1)
    n = max(1, int((s1 - s0) / .55))
    S = np.linspace(s0, s1, n + 1)
    m = 5
    G = np.array([[[*w.xz(s, .05 + .05 * math.sin(s * 5.1 + j * 2.3) * math.sin(s * 1.7 + j)), f0(s) + (f1(s) - f0(s) + (.05 * math.sin(s * 9) if j == m else 0)) * j / m] for j in range(m + 1)] for s in S])
    for i in range(n):
        nn = w.at(np.array([(S[i] + S[i + 1]) / 2]))[1][0]
        for j in range(m):
            a, b, c, d = (G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1])
            g.poly('Laub', [(q[0], q[2], q[1]) for q in (a, b, c, d)], n=(float(nn[0]), 0, float(nn[1])), **N0)
    if lmlib.GROB:
        return
    vor = nah(g)
    A = np.mean([f1(s) - f0(s) for s in S]) * (s1 - s0)
    N = int(A * dichte)
    s = rng.uniform(s0, s1, N)
    t = rng.uniform(0, 1, N) ** .9
    lo, hi = np.array([f0(q) for q in s]), np.array([f1(q) for q in s])
    y = lo + (hi - lo + .06) * t
    d, gr, a = rng.uniform(.08, .20, N), rng.uniform(.09, .15, N), rng.uniform(-.8, .8, N)
    V, NN = [], []
    for u, v in ((0, .5), (-.5, .08), (0, -.55), (.5, .08)):
        du, dv = u * np.cos(a) - v * np.sin(a), u * np.sin(a) + v * np.cos(a)
        VV, nn = w.map(s + du * gr, y + dv * gr, d + (.04 if v < -.3 else -.02 if v > .3 else 0), np.repeat([[0, .35, .94]], N, 0))
        V.append(VV)
        NN.append(nn)
    V, NN = np.stack(V, 1).reshape(-1, 3), np.stack(NN, 1).reshape(-1, 3)
    i = np.arange(N) * 4
    g.add('Laub', V, NN, np.zeros((4 * N, 2)), np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)]), **N0)
    g.grp = vor


def buchs(g, P, rng, b=.34, h=.36, y=GU_):
    """niedrige Buchsbaumzeile entlang eines Linienzugs, Krone gerundet"""
    P = [np.array(p, float) for p in P]
    for a, e in zip(P, P[1:]):
        L = np.linalg.norm(e - a)
        if L < .05:
            continue
        n = 1 if lmlib.GROB else max(1, int(L / .32))
        t = (e - a) / L
        q = np.array([-t[1], t[0]])
        prof = [(-b / 2, -.05), (-b / 2 - .02, h * .7), (-b * .3, h), (b * .3, h), (b / 2 + .02, h * .7), (b / 2, -.05)]
        R = []
        for i in range(n + 1):
            c = a + t * L * i / n
            j = 0 if lmlib.GROB else rng.uniform(-.025, .025)
            R.append([(c[0] + q[0] * (u + j), y + v + (j if v > 0 else 0), c[1] + q[1] * (u + j)) for u, v in prof])
        for r0, r1 in zip(R, R[1:]):
            for j in range(5):
                u = (np.array(prof[j]) + prof[j + 1]) / 2
                nn = np.array([q[0] * u[0] * 3, max(.05, u[1] - h * .5) * 3, q[1] * u[0] * 3])
                g.poly('Laub', [r0[j], r1[j], r1[j + 1], r0[j + 1]], n=tuple(nn / np.linalg.norm(nn)), **N0)
        for r, s_ in ((R[0], -1), (R[-1], 1)):
            g.poly('Laub', r, n=(t[0] * s_, 0, t[1] * s_), **N0)
    if lmlib.GROB:
        return
    vor = nah(g)
    for a, e in zip(P, P[1:]):
        L = np.linalg.norm(e - a)
        t = (e - a) / max(L, 1e-6)
        q = np.array([-t[1], t[0]])
        for _ in range(int(L * 34)):
            u, v = rng.uniform(-b * .55, b * .55), rng.uniform(0, L)
            c = a + t * v + q * u
            yy = y + (h + rng.uniform(-.01, .05) if abs(u) < b * .42 else rng.uniform(.05, h))
            r, w_ = rng.uniform(.03, .055), rng.uniform(0, math.tau)
            nn = np.array([rng.uniform(-.5, .5) + q[0] * u * 3, 1.0, rng.uniform(-.5, .5) + q[1] * u * 3])
            nn /= np.linalg.norm(nn)
            e1 = np.cross(nn, [math.cos(w_), 0, math.sin(w_)])
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(nn, e1)
            o = np.array([c[0], yy, c[1]])
            g.poly('Laub', [tuple(o + e1 * r), tuple(o + e2 * r * .7), tuple(o - e1 * r), tuple(o - e2 * r * .7)], n=tuple(nn), **N0)
    g.grp = vor


def schale(g, x, z, y, rng, r=.40, h=.42):
    """flache Tonschale mit Agave auf einem Postament"""
    g.lathe('Ton', (x, z), [(r * .45, y), (r * .48, y + h * .12), (r * .40, y + h * .20), (r * .66, y + h * .45), (r * .95, y + h * .78), (r * 1.06, y + h * .84), (r * 1.08, y + h), (r * .92, y + h), (r * .88, y + h * .9), (0, y + h * .86)], 18, **N0)
    if lmlib.FLACH:
        return
    vor = g.grp
    for grp, n in (('nah', 30), ('fern', 12)):
        g.grp = grp
        for i in range(n):
            a, el = math.tau * i / n * 2.618 + rng.uniform(-.2, .2), rng.uniform(.2, 1.2)
            c, s = math.cos(a), math.sin(a)
            d = np.array([c * math.cos(el), math.sin(el) + .25, s * math.cos(el)])
            d /= np.linalg.norm(d)
            aus = np.array([-c * d[1], math.hypot(d[0], d[2]), -s * d[1]])
            g.leaf((x + c * .05, y + h * .88, z + s * .05), aus, d, rng.uniform(.34, .52), .03 if grp == 'nah' else .07, .34, 'Agave', nu=2, nv=5, lobes=False, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Bauteile
def freitreppe(g):
    """siebzehn Stufen zwischen den Terrassenwangen, unten ein Kiesplatz"""
    n = 17
    t, r = (TO - TU) / n, (VO - .08 - PA) / n
    for i in range(n):
        z, y1 = TO - t * i, VO - .08 - r * i
        w = Wand([(TE + .02, z), (TW - .02, z)])
        m = 1 if lmlib.GROB else 5
        for j in range(m):
            a, b = w.L * j / m, w.L * (j + 1) / m
            g.sweep(ST, [(a, 0), (b, 0)], [(-.02, y1 - r - .01), (-.02, y1 - .06), (.015, y1 - .045), (.02, y1 - .02), (.005, y1), (-t - .03, y1 + .002)], w=w, smooth=False, **k(.62 + .06 * ((i * 7 + j * 3) % 4), .8))
    flaeche(g, [(TW, TU), (TE, TU), (TE, -37.0), (TW, -37.0)], PA + .015, 'Kies', .5)


def terrassen(g, rng):
    """zwei bepflanzte Terrassen links und rechts der Freitreppe mit umlaufender Balustrade"""
    for q in (-1, 1):
        i, a = (TW, XW) if q < 0 else (TE, XO)
        P = [(i, TO + .1), (i, TU), (a, TU), (a, TO + .9)] if q < 0 else [(a, TO + .9), (a, TU), (i, TU), (i, TO + .1)]
        w = Wand(P)
        g.panel(w, 0, w.L, PA - .5, OT - .16, [], mat=ST, age=.75, ash=1.0)
        g.sweep(ST, P, [(0, OT - .20), (.04, OT - .18), (.04, OT - .13), (.10, OT - .09), (.10, OT + .02), (-.60, OT + .03), (-.60, OT - .3)], smooth=False, caps=True, **k(.75))
        steinbalustrade(g, P, lambda x, z: OT + .02, d=-.26, feld_=2.25, h=.98, alt=.62)
        s = w.c[1] if q < 0 else w.c[1]
        lang = Wand(P[1:3])
        efeu(g, lang, .1, lang.L - .1, PA - .1, OT - .25, rng)
        for x, z in ((a - q * .26, TU + .26), (i + q * .26, TU + .26)):
            kandelaber_(g, x, z, OT + 1.05 - .66)
        for t in (1, 2, 3):
            x = i + (a - i) * t / 4
            schale(g, x, TU + .26, OT + 1.05, rng)
        # Pflanzung: niedrige Hecke hinter der Balustrade, Erde darunter
        flaeche(g, [(i, TO - .1), (a, TO - .1), (a, TU), (i, TU)], OT, 'Rasen', .4)
        # Pflanzstreifen vor der Mauer
        x0, x1 = sorted((i + q * .1, a - q * .4))
        for j, z in enumerate((TU - .55, TU - 1.25)):
            buchs(g, [(x0, z), (x1, z)], rng, .8, 1.15 - .45 * j, PA)


def rand(g, P, hoch, tief, breit=.42, alt=.7, fall=1.2, zu=True, mat=ST):
    """Beckenrand: Deckplatte mit gefaster Kante, Innenwand; P umläuft das Wasser, Außenseite = zum Rasen"""
    n = len(P)
    A = gehrung(P, breit)
    h = [np.array(p) for p in P]
    for i in range(n if zu else n - 1):
        a, b, c, d = P[i], P[(i + 1) % n], A[(i + 1) % n], A[i]
        g.poly(mat, [(a[0], hoch, a[1]), (b[0], hoch, b[1]), (c[0], hoch, c[1]), (d[0], hoch, d[1])], n=(0, 1, 0), **k(alt))
        t = np.array(b) - a
        L = np.linalg.norm(t)
        t /= L
        o = np.array(d) - a
        m = np.array([-t[1], t[0]])
        m = m if np.dot(m, o) > 0 else -m                         # nach außen
        g.poly(mat, [(c[0], hoch, c[1]), (d[0], hoch, d[1]), (d[0], hoch - .85, d[1]), (c[0], hoch - .85, c[1])], n=(m[0], 0, m[1]), **k(alt))
        g.poly(mat, [(a[0], hoch, a[1]), (b[0], hoch, b[1]), (b[0], hoch - fall, b[1]), (a[0], hoch - fall, a[1])], n=(-m[0], 0, -m[1]), **k(alt + .15, .8))


def parterre(g, rng):
    """Rundbecken mit Plattenring und Springstrahl, Bogenmauer mit Quadern, Löwenkopf, Balustrade"""
    ring = bogen(5.05, (AX, -51.2), 0, 2 * math.pi, 41)[:-1]
    ring = ring if flaeche2(ring) < 0 else ring[::-1]
    rand(g, ring, RI + .12, WO, .38, .7, 1.4)
    A = bogen(5.43, (AX, -51.2), 0, 2 * math.pi, 41)
    B = bogen(7.15, (AX, -51.2), 0, 2 * math.pi, 41)
    for i in range(40):
        g.poly('Platten', [(A[i][0], RI, A[i][1]), (A[i + 1][0], RI, A[i + 1][1]), (B[i + 1][0], RI, B[i + 1][1]), (B[i][0], RI, B[i][1])], n=(0, 1, 0), **k(.6))
    # Plattenzwickel zwischen Ring und Bogenmauer
    a1 = math.asin(BX / BR_)
    C = bogen(BR_ - .5, BC, -a1, a1, 21)
    for i in range(20):
        p, q = C[i], C[i + 1]
        f = lambda u: (u[0], max(u[1], -51.2 - math.sqrt(max(0, 7.12 ** 2 - (u[0] - AX) ** 2))))
        g.poly('Platten', [(p[0], RI - .004, p[1]), (q[0], RI - .004, q[1]), (f(q)[0], RI - .004, f(q)[1] + .02), (f(p)[0], RI - .004, f(p)[1] + .02)], n=(0, 1, 0), **k(.65))
    if not lmlib.FLACH:                                             # Springstrahl
        for i in range(9):
            a = i * 2.4
            g.tube('Gischt', [(AX + .02 * math.cos(a), WO, -51.2 + .02 * math.sin(a)), (AX + .05 * math.cos(a), WO + .9, -51.2 + .05 * math.sin(a)), (AX + .16 * math.cos(a), WO + 1.25 + .05 * (i % 3), -51.2 + .16 * math.sin(a)), (AX + .30 * math.cos(a), WO + .55, -51.2 + .30 * math.sin(a))], [.018, .022, .02, .008], 4, **N0)
        g.lathe('Eisen', (AX, -51.2), [(.09, WO - .5), (.09, WO + .06), (.03, WO + .08), (.03, WO + .14), (0, WO + .14)], 8, **N0)
    # Nordmauer: gerade Stücke mit Efeu, dazwischen der Quaderbogen
    bo = bogen(BR_, BC, a1, -a1, 25)
    P = [(XO, ZP)] + bo + [(XW, ZP)]
    w = Wand(P, glatt=False)
    sa, se = w.c[1], w.c[-2]
    for s0, s1 in ((0, sa), (se, w.L)):
        g.panel(w, s0, s1, GU_ - .8, PA - .20, [], mat=ST, age=.75, ash=1.0)
        u = Wand([w.xz(s0, 0), w.xz(s1, 0)])
        efeu(g, u, 0, u.L, GU_ - .1, PA - .25, rng)
    bw = Wand(bo, glatt=True)
    # Quaderschichten mit offenen Lagerfugen, unten leicht geböscht
    Y = np.linspace(WU - .7, PA - .36, 9)
    boe = lambda y: .02 + .10 * (PA - .36 - y) / 3.8
    prof = [(boe(Y[0]), Y[0])]
    for y0, y1 in zip(Y, Y[1:]):
        prof += [(boe(y0) - .015, y0 + .004), (boe(y0), y0 + .022), (boe(y1), y1 - .018), (boe(y1) - .015, y1 - .004)] if not lmlib.GROB else [(boe(y1), y1)]
    g.sweep(ST, bo, prof, smooth=False, **k(.5, .35))
    if not lmlib.GROB:                                              # Stoßfugen als schmale dunkle Kerben
        for i, (y0, y1) in enumerate(zip(Y, Y[1:])):
            m = 13
            for j in range(m):
                s = bw.L * (j + (.5 if i % 2 else .02) + .16 * math.sin(i * 5 + j * 3)) / m
                if .1 < s < bw.L - .1:
                    g.box(bw, s - .007, s + .007, y0 + .02, y1 - .02, boe(y0) - .02, boe(y0) + .002, ST, faces='f', **k(1.0))
    g.sweep(ST, P, [(0, PA - .38), (.05, PA - .36), (.05, PA - .28), (.12, PA - .23), (.17, PA - .14), (.22, PA - .12), (.22, PA - .02), (.18, PA + .01), (-.62, PA + .02), (-.62, PA - .3)], smooth=False, caps=True, **k(.72))
    for q in (-1, 1):                                               # Kiesstreifen hinter der Brüstung, darunter springt das Gelände
        a, b = sorted((AX + q * (BX - .9), AX + q * 13.2))
        flaeche(g, [(a, ZP + .60), (b, ZP + .60), (b, ZP + 2.3), (a, ZP + 2.3)], PA + .018, 'Kies', .7)
    y = lambda x, z: PA + .01
    for Q in ([P[0], P[1]], [P[-2], P[-1]]):
        steinbalustrade(g, Q, y, d=-.26, feld_=2.9, h=1.0, alt=.62, enden=(True, True))
    S = np.linspace(0, bw.L, 10)
    for i, s in enumerate(S):
        x, z = bw.xz(s, -.26)
        if 0 < i < 9:
            g.pfosten(bw, s, .46, PA + .01, 1.05, .46, -.26, age=.62)
        schale(g, x, z, PA + 1.06, rng)
    for a, b in zip(S, S[1:]):
        g.balustrade(bw, a + .22, b - .22, PA + .01, 1.0, .32, -.26, .32, r=.105, age=.62)
    for q in (-1, 1):
        kandelaber_(g, AX + q * 13.24, ZP + .26, PA + 1.06 - .66)
        kandelaber_(g, AX + q * (BX + .30), ZP + .26, PA + 1.06 - .66)
        for t in (.5,):
            schale(g, AX + q * (BX + (13.5 - BX) * t), ZP + .26, PA + 1.06, rng)
    # Löwenkopf in runder Scheibe, Wasserstrahl, bemooste Schale am Fuß
    sm = bw.L / 2
    yl = GU_ + 1.45
    d = boe(yl)
    x, z = bw.xz(sm, 0)
    for r0, r1, a, b in ((.72, .72, -.02, .10), (.72, .66, .10, .15), (.66, .57, .15, .15), (.57, .53, .15, .07), (.53, 0, .07, .06)):
        n = 24
        for i in range(n):
            u, v = i * math.tau / n, (i + 1) * math.tau / n
            Q = [(x + r0 * math.sin(u), yl + r0 * math.cos(u), z - d - a), (x + r0 * math.sin(v), yl + r0 * math.cos(v), z - d - a), (x + r1 * math.sin(v), yl + r1 * math.cos(v), z - d - b), (x + r1 * math.sin(u), yl + r1 * math.cos(u), z - d - b)]
            m = (u + v) / 2
            hh = np.array([math.sin(m) * (b - a), math.cos(m) * (b - a), -(r0 - r1)]) if r0 != r1 or a != b else np.array([0, 0, -1.])
            if r0 == r1:
                hh = np.array([math.sin(m), math.cos(m), 0])
            g.poly(ST, Q if r1 > 0 else Q[:3], n=tuple(hh / np.linalg.norm(hh)), **k(.9))
    g.fig('loewe', x, yl - .42, z - d - .05, 0, 1.15)
    if not lmlib.FLACH:
        g.tube('Gischt', [(x, yl - .10, z - d - .32), (x, yl - .25, z - d - .52), (x, yl - .65, z - d - .66), (x, WU, z - d - .72)], [.018, .022, .026, .034], 6, **N0)
    g.lathe(ST, (x, z - .55), [(.35, WU - .4), (.62, WU + .10), (.80, WU + .28), (.84, WU + .34), (.74, WU + .34), (.55, WU + .22), (0, WU + .18)], 18, **k(1.0))


def stufenmauer(g, x, q, z0, z1, innen, rng, ranke=True, breit=.46):
    """Mauer neben der Auffahrt, deren Deckplatten treppenförmig abfallen. q = Seite der Auffahrt (+1 östlich der Mauer),
    innen(z) = Boden auf der Gartenseite; z0 oben (Süden), z1 unten (Norden)"""
    n = int(round((z0 - z1) / 1.33))
    t = (z0 - z1) / n
    for i in range(n):
        a, b = z0 - t * i, z0 - t * (i + 1)
        y = max(rampe(a) + .07, innen(a) + .12)
        for xx, s in ((x + breit / 2 - .06, 1), (x - breit / 2 + .06, -1)):
            tief = (innen(b) if s != q else rampe(b)) - .5
            w = Wand([(xx, a), (xx, b)]) if s > 0 else Wand([(xx, b), (xx, a)])
            g.rect(w, 0, w.L, tief, y - .15, 0, ST, **k(.78, 1.0))
        w = Wand([(x + breit / 2 - .06, b), (x - breit / 2 + .06, b)])
        g.rect(w, 0, w.L, min(innen(b), rampe(b)) - .5, y - .15, 0, ST, **k(.8))
        w = Wand([(x + breit / 2, b - .05), (x - breit / 2, b - .05)])
        L = t + .05
        g.box(w, 0, breit, y - .16, y, -L, 0, faces='flrtb', **k(.72 + .05 * (i % 3), .7))
        v = Wand([(x - breit / 2, a), (x + breit / 2, a)])
        g.rect(v, 0, breit, y - .16, y, 0, ST, **k(.8))
    if ranke:
        # die Gartenseite ist unterhalb des Bogens ganz berankt
        o = lambda z: max(rampe(z0 - t * int((z0 - z) / t + 1e-6)) + .07, innen(z) + .12) - .18
        xx = x - q * (breit / 2 - .06)
        w = Wand([(xx, z0), (xx, z1)]) if q < 0 else Wand([(xx, z1), (xx, z0)])
        zz = (lambda s: z0 - s) if q < 0 else (lambda s: z1 + s)
        s_ = lambda z: (z0 - z) if q < 0 else (z - z1)
        a, b = sorted((s_(ZP - .1), s_(z1 + 6.0)))
        efeu(g, w, a, b, lambda s: innen(zz(s)) - .05, lambda s: max(innen(zz(s)) + .1, o(zz(s))), rng)


def garten(g, rng):
    """unteres Wasserbecken mit Apsis, Buchsornamente, Bordmauer mit Laternen"""
    bx, z0, z1, r = 8.15, -78.6, -81.3, 5.15
    a1 = math.asin((bx - .02) / (BR_ + .1)) if bx < BR_ else 0
    P = [(AX + bx, ZP - .9), (AX + bx, z0), (AX + r, z0), (AX + r, z1)] + bogen(r, (AX, z1), math.pi / 2, -math.pi / 2, 21)[1:-1] + [(AX - r, z1), (AX - r, z0), (AX - bx, z0), (AX - bx, ZP - .9)]
    P = P[::-1]
    if gehrung(P, .42)[0][0] > P[0][0]:
        P = P[::-1]
    rand(g, P, GU_ + .06, WU, .42, .8, 1.6, zu=False)
    # Schultern neben dem Bogen
    # Buchs in geschwungenen Mustern
    def spiegel(L):
        for q in (-1, 1):
            for M in L:
                buchs(g, [(AX + q * x, z) for x, z in M], rng)
    for zc in (-61.0, -67.5, -74.0):
        spiegel([[(9.4, zc - 1.9), (12.3, zc - 1.9), (12.3, zc + 1.9), (9.4, zc + 1.9), (9.4, zc + .8), (10.3, zc + .5)], [(9.4, zc - 1.9), (9.4, zc - .8), (10.3, zc - .5)], [(10.85 + .55 * math.cos(a), zc + .55 * math.sin(a)) for a in np.linspace(0, math.tau, 13)]])
    spiegel([[(7.0 + 1.5 * math.cos(a), -84.3 + 1.7 * math.sin(a)) for a in np.linspace(-2.6, 2.6, 13)], [(6.6 + .6 * math.cos(a), -84.3 + .7 * math.sin(a)) for a in np.linspace(0, math.tau, 11)], [(4.4 + 1.6 * math.cos(a), -89.4 + .8 * math.sin(a)) for a in np.linspace(0, math.tau, 15)]])
    if not lmlib.FLACH:                                             # Sommerblumen in den vorderen Beeten
        vor = nah(g)
        for q in (-1, 1):
            for i in range(90):
                a, u = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0, 1))
                x, z = AX + q * (4.4 + 1.2 * u * math.cos(a)), -89.4 + .5 * u * math.sin(a)
                h = rng.uniform(.16, .28)
                m = 'BluetenRot' if (i * 7) % 5 < 3 else 'Gischt'
                rr = rng.uniform(.035, .06)
                for b in (0, math.pi / 2):
                    e = np.array([math.cos(b + a), 0, math.sin(b + a)]) * rr
                    o = np.array([x, GU_ + h, z])
                    g.poly(m, [tuple(o - e), tuple(o + [0, rr, 0]), tuple(o + e), tuple(o - [0, rr * .6, 0])], n=(0, 1, 0), **N0)
        g.grp = vor
    # Bordmauer
    B = bogen(ER_, EC, math.pi / 2, -math.pi / 2, 41)
    B = [(XO, -80.2)] + B + [(XW, -80.2)]
    w = Wand(B, glatt=True)
    g.panel(w, 0, w.L, -7.2, GU_ + .02, [], mat=ST, age=.75, ash=.8)
    m = 1 if lmlib.GROB else 2
    g.sweep(ST, B, [(0, GU_ - .02), (.05, GU_), (.06, GU_ + .10), (.03, GU_ + .15), (-.05, GU_ + .17), (-.42, GU_ + .17), (-.46, GU_ + .13), (-.46, GU_ - .3)], smooth=False, caps=True, **k(.72, .8))
    for a in (math.pi / 2, .515, -.515, -math.pi / 2):
        x, z = EC[0] + (ER_ - .20) * math.sin(a), EC[1] - (ER_ - .20) * math.cos(a)
        c, s = math.cos(a), math.sin(a)
        for h, y0, y1 in ((.50, -7.0, -6.02), (.44, -6.02, GU_ + .36), (.52, GU_ + .36, GU_ + .50)):
            R = [(x + (u * c + v * s) * h, z + (u * s - v * c) * h) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            R = R if flaeche2(R) < 0 else R[::-1]
            g.sweep(ST, R, [(-.03, y0), (0, y0 + .02), (0, y1 - .02), (-.02, y1), (-h, y1 + .001)], closed=True, smooth=False, **k(.7))
        mast(g, x, z, GU_ + .50)


def mast(g, x, z, y):
    """hoher Kandelaber der Auffahrt: kannelierter Schaft, Blattkelch, vierseitige Laterne mit Krone (Foto 42)"""
    g.lathe('Eisen', (x, z), [(.24, y), (.24, y + .07), (.17, y + .11), (.19, y + .20), (.15, y + .30), (.105, y + .40), (.12, y + .62), (.13, y + .70), (.085, y + .78), (.075, y + .9), (.055, y + 2.55), (.09, y + 2.62), (.055, y + 2.68), (.05, y + 2.9), (.10, y + 3.0), (.04, y + 3.08)], 12, **N0)
    r = lambda R, yy: [(x + R * math.cos(a), yy, z + R * math.sin(a)) for a in np.arange(4) * math.pi / 2 + math.pi / 4]
    u, o, p = r(.13, y + 3.10), r(.23, y + 3.62), r(.07, y + 3.90)
    for i in range(4):
        j = (i + 1) % 4
        m = np.array([u[i][0] + u[j][0] - 2 * x, 0, u[i][2] + u[j][2] - 2 * z])
        m = tuple(m / np.linalg.norm(m))
        g.poly('Milchglas', [u[i], u[j], o[j], o[i]], n=m, **k(0))
        g.poly('Eisen', [o[i], o[j], p[j], p[i]], n=(m[0], .8, m[2]), **k(0))
        g.tube('Eisen', [u[i], o[i]], .014, 4, **k(0))
        g.tube('Eisen', [o[i], o[j]], .018, 4, **k(0))
        g.tube('Eisen', [u[i], u[j]], .014, 4, **k(0))
    g.lathe('Eisen', (x, z), [(.08, y + 3.86), (.045, y + 3.94), (.06, y + 4.02), (.03, y + 4.08), (0, y + 4.18)], 8, **k(0))


def pflaster(g):
    """Kopfsteinpflaster der Vorfahrt und der beiden Auffahrten"""
    y0 = VO + .02
    X0, X1 = AX - RA, AX + RA
    flaeche(g, [(X0, -13.75), (X1, -13.75), (X1, -20.0), (X0, -20.0)], VO + .02, 'Pflaster', .6)
    # Mitte bis an die Treppe, seitlich fällt die Fläche in die Auffahrten
    flaeche(g, [(TW, -20.0), (TE, -20.0), (TE, TO), (TW, TO)], VO + .02, 'Pflaster', .6)
    for q in (-1, 1):
        i, m, a = (TW, XW, X0) if q < 0 else (TE, XO, X1)
        Q = [(i, VO + .02, -20.0), (m, VO + .02, -20.0), (m, OT + .0, TO + .1), (i, OT + .0, TO + .1)]
        g.poly('Pflaster', Q, n=(0, 1, 0), **k(.6))
        Z = [-20.0, -22, -24, -26, -28, -30, -34, -38, -42, -46, -50, -54, -58, -62, -66, -70, -72, -76, -80.4]
        yy = lambda z: VO + .02 if z >= -20 else rampe(z) + .02
        for z0, z1 in zip(Z, Z[1:]):
            g.poly('Pflaster', [(m, yy(z0), z0), (a, yy(z0), z0), (a, yy(z1), z1), (m, yy(z1), z1)], n=(0, 1, 0), **k(.6))
            for x, e in ((m, -q), (a, q)):                         # Randstein, der Hang fällt neben der Auffahrt ab
                g.poly(ST, [(x, yy(z0), z0), (x, yy(z1), z1), (x, yy(z1) - .7, z1), (x, yy(z0) - .7, z0)], n=(e, 0, 0), **k(.8))
        g.poly(ST, [(a, y0, -13.75), (a, y0, -20.0), (a, y0 - .8, -20.0), (a, y0 - .8, -13.75)], n=(q, 0, 0), **k(.8))
    # Kante zum tieferen Streifen am Haus
    for a, b in ((X1, 5.35), (-5.35, X0)):
        w = Wand([(b, -13.75), (a, -13.75)])
        g.rect(w, 0, w.L, -1.3, VO - .06, 0, ST, **k(.7, .8))
        g.box(w, 0, w.L, VO - .08, VO + .06, -.32, .03, faces='flrtb', **k(.72))
        r = Wand([(a, -14.07), (b, -14.07)])
        g.rect(r, 0, r.L, VO - .08, VO + .06, 0, ST, **k(.72))


def kollision(g):
    f = lambda P: P if flaeche2(P) < 0 else P[::-1]
    R = lambda x0, x1, z0, z1: f([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    fl = lambda P, *y: g.col.extend([tuple(map(float, (P[i][0], y[i], P[i][1]))) for i in (0, 1, 2, 0, 2, 3)])
    fl([(TW, TO), (TE, TO), (TE, TU - .3), (TW, TU - .3)], VO, VO, PA, PA)
    X0, X1 = AX - RA, AX + RA
    fl([(X0, -13.75), (X1, -13.75), (X1, -20), (X0, -20)], *[VO + .02] * 4)
    fl([(TW, -20), (TE, -20), (TE, TO), (TW, TO)], *[VO + .02] * 4)
    for q in (-1, 1):
        i, m, a = (TW, XW, X0) if q < 0 else (TE, XO, X1)
        fl([(i, -20), (m, -20), (m, TU), (i, TU)], VO + .02, VO + .02, OT, OT)
        Z = [-20.0, -26, -34, -42, -46, -54, -62, -70, -76, -80.4]
        yy = lambda z: VO + .02 if z >= -20 else rampe(z) + .02
        for z0, z1 in zip(Z, Z[1:]):
            fl([(m, z0), (a, z0), (a, z1), (m, z1)], yy(z0), yy(z0), yy(z1), yy(z1))
            for x in (m, a):
                g.kol(R(x - .23, x + .23, z1, z0), yy(z1) - 3.0, yy((z0 + z1) / 2) + .16)
        for x0, x1, z0, z1 in ((min(i, m), max(i, m), TU, TU + .55), (m - .28 if q < 0 else m - .28, m + .28, TU, TO + .9), (i - .28, i + .28, TU, TO + .1)):
            g.kol(R(x0, x1, z0, z1), PA - .5, OT + 1.0)
        g.kol(R(*sorted((AX + q * BX, AX + q * 13.5)), ZP, ZP + .55), GU_ - .8, PA + 1.0)
    a1 = math.asin(BX / BR_)
    A, B = bogen(BR_, BC, -a1, a1, 13), bogen(BR_ - .55, BC, -a1, a1, 13)
    for i in range(12):
        g.kol(f([A[i], A[i + 1], B[i + 1], B[i]]), WU - .7, PA + 1.0)
    A, B = bogen(ER_, EC, -math.pi / 2, math.pi / 2, 17), bogen(ER_ - .45, EC, -math.pi / 2, math.pi / 2, 17)
    for i in range(16):
        g.kol(f([A[i], A[i + 1], B[i + 1], B[i]]), -7.2, GU_ + .17)


def bau():
    g = Geo()
    rng = np.random.default_rng(263)
    pflaster(g)
    freitreppe(g)
    terrassen(g, rng)
    parterre(g, rng)
    garten(g, rng)
    inn = lambda z: PA if z > ZP else GU_
    stufenmauer(g, XO, 1, TU, -80.3, inn, rng)
    stufenmauer(g, XW, -1, TU, -80.3, inn, rng)
    for q in (-1, 1):                                               # niedrige Stufenmauer am äußeren Rand
        stufenmauer(g, AX + q * RA, -q, -30.0, -68.0, lambda z: rampe(z) - .5, rng, ranke=False, breit=.40)
    kollision(g)
    return g


def strahler():
    L = [(AX + q * 13.24, PA + 4.6, ZP + .26) for q in (-1, 1)] + [(AX + q * (BX + .3), PA + 4.6, ZP + .26) for q in (-1, 1)]
    L += [(x, OT + 4.6, TU + .26) for x in (XW + .26, TW - .26, TE + .26, XO - .26)]
    L += [(EC[0] + (ER_ - .2) * math.sin(a), GU_ + 4.1, EC[1] - (ER_ - .2) * math.cos(a)) for a in (math.pi / 2, .515, -.515, -math.pi / 2)]
    return [(p, 22) for p in L]
