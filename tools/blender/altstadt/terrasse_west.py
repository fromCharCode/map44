"""Terrassenmauer zwischen Westkopf und Münzgasse mit der Durchfahrt Brühlsche Gasse und dem Ausschank am Terrassenufer.

Mauerlinie nach OSM (die Enden beider Mauerzüge legen die lichte Weite der Durchfahrt fest), Bogenhöhen aus Fotos über das
Verhältnis zur Weite: Kämpfer 4,75 m und Scheitel 7,25 m über der Fahrbahn, Tonne elliptisch und auf ganzer Länge gleich breit.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from terrassenlib import *

OX, OZ = 712.0, -334.0
INFO = {"file": "terrasse_west.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 30.0, "boden": -3.0, "flut": .75,
        "notes": "Brühlsche Terrasse West: Futtermauer, Durchfahrt Brühlsche Gasse, Ausschank."}
hier = lambda P: [(x - OX, z - OZ) for x, z in P]
kr = lambda x, z: niveau(x + OX) + .12
bel = lambda x, z: gelaende.belag(x + OX, z + OZ)
Y1, STICH, WEITE = 1.15, 2.5, 9.3
A, B = hier([(699.1, -345.22), (693.62, -311.22)])         # Achse der Durchfahrt, Nord- und Südportal
PROFIL = [(-.062, -4.10), (-.038, -3.83), (0, -3.80), (.10, -3.60), (.33, -3.02), (.555, -2.63), (.78, -2.36), (1, -2.17), (1.035, -2.15), (1.058, -2.45)]
ANSICHTEN = {
    'ufer': ((716, -1.5, -372), (702, 1.5, -345), 58, (300, 40)), 'fluss': ((735, 4, -420), (705, 1, -340), 48, (300, 40)),
    'tunnel': ((701.5, -1.9, -352), (696, -.5, -320), 62, (330, 25)), 'sued': ((688, -.5, -294), (693.6, 1.5, -311), 60, (200, 45)),
    'oben': ((725, 9, -316), (695, 4, -345), 70, (230, 45)), 'schank': ((672, -1.2, -364), (678, 1.5, -349), 60, (320, 40)), 'bastion': ((752, -2.5, -352), (735, 1, -336), 60, (310, 40)),
}


def mauer(g):
    OST = hier([(775.48, -319.62), (743.78, -324.35), (741.56, -328.61), (740.85, -330.65), (740.83, -333.26), (739.73, -335.77), (737.66, -337.42),
                (735.59, -338.34), (733.3, -338.64), (731.0, -338.2), (706.6, -344.03)])
    w = Wand(OST)
    fu = lambda x, z: min(gelaende.hoehe(x + OX + dx, z + OZ + dz) for dx, dz in ((0, -5.5), (3, -6), (2, -7.5)))
    futtermauer(g, OST[:2], kr, lambda x, z: -.25, boesch=.07, fuss=fu, belag=bel)       # Gurt springt an der Bastion
    P0, P1 = hier([(706.6, -344.03), (686.13, -347.28)])
    futtermauer(g, OST[1:] + [P1], kr, lambda x, z: Y1, boesch=.07, fuss=fu, nur=range(len(OST) - 2), belag=bel)      # Gehrung zum Portal
    gelaender(g, OST, kr, d=-.10)
    # die beiden Plattenstreifen stoßen an der Bastion stumpf aneinander: Zwickel schließen
    p, q0, q1 = np.array(OST[1]), Wand(OST[:2]), Wand(OST[1:3])
    n0, n1 = -np.array(q0.n[0]) * 2.9, -np.array(q1.n[0]) * 2.9
    k = 1 / (1 + float(n0 @ n1) / 2.9 ** 2)
    platte(g, [tuple(p), tuple(p + n0), tuple(p + (n0 + n1) * k), tuple(p + n1)], auflage(OST, kr, 2.9, bel))
    o, wp = portal(g, P0, P1, Wand([P0, P1]).L * (706.6 - 699.1) / (706.6 - 686.13), WEITE, Y1, STICH, -3.75, kr, boesch=.07, nachbar=(OST[-2], None), belag=bel)
    gelaender(g, [P0, P1], kr, d=-.10)
    fugenkern(g, OST[-2], P0, P1, -5.0, 5.3)
    fugenkern(g, P0, P1, hier([(665.35, -348.21)])[0], -5.0, 5.3)
    # Rücksprung zum Ausschank und Mauer dahinter, nur der Streifen über dessen Dach ist zu sehen
    futtermauer(g, hier([(686.13, -347.28), (685.14, -343.22), (665.35, -348.21)]), kr, None, 0, lambda x, z: 3.0, teile='ws', belag=bel)
    # Dienstpforte im geböschten Unterbau
    s = w.L - 13.0
    x, z = w.xz(s)
    y = fu(x, z)
    for a, b in ((-.72, -.5), (.5, .72)):
        g.box(w, s + a, s + b, y - .3, y + 2.25, 0, .52, age=.6, ash=0)
    g.box(w, s - .8, s + .8, y + 2.05, y + 2.35, 0, .55, age=.65, ash=0)
    tuer(g, w, s, 1.0, y, y + 2.05, .40, fluegel=1, reihen=2)
    # Durchfahrt
    tonne(g, A, B, o, -3.6, -2.2)
    gasse(g, A, B, PROFIL, WEITE)
    # Südportal zur Brühlschen Gasse
    Q0, Q1 = hier([(688.23, -312.22), (698.95, -310.24)])
    ws = Wand([Q0, Q1])
    d = np.array(B) - np.array(Q0)
    os_, _ = portal(g, Q0, Q1, float(d @ ws.t[0]), WEITE, Y1, STICH, -2.3, kr, pfeiler=.7, belag=bel)
    gelaender(g, [Q0, Q1], kr, d=-.10)
    r = Wand([Q1, tuple(np.array(Q1) - np.array(ws.n[0]) * 3.0)])       # Ostwange: Neben dem Portal sah man sonst hinter das Gewölbe
    yb = niveau(Q1[0] + OX) + .01
    g.rect(r, 0, r.L, -2.9, yb, 0, 'Stone', age=.84, ash=1.0)
    g.poly('Platten', [(*(lambda e: (e[0], yb, e[1]))(r.xz(s, d)),) for s, d in ((0, 0), (r.L, 0), (r.L, -.8), (0, -.8))], n=(0, 1, 0), age=.7, ash=1.0)
    WEST = hier([(672.0, -320.0), (679.27, -318.13), (680.55, -317.14), (680.85, -315.68), (680.57, -313.96), (688.23, -312.22)])
    futtermauer(g, WEST, kr, None, .03, lambda x, z: min(-2.3, gelaende.hoehe(x + OX, z + OZ + 6)), alt=(.78, .8, .88))
    steinbalustrade(g, WEST, kr)
    fugenkern(g, WEST[-2], Q0, Q1, -5.0, 4.3)
    # Deckel über dem Gang: hier trägt sonst nichts, weil das Kollisionsraster unten durchläuft
    a, b = np.array(A), np.array(B)
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]]) * (WEITE / 2 + 2.2)
    q = [a - n, a + n, b + n, b - n]
    g.col += quad(*[(p[0], niveau(p[0] + OX), p[1]) for p in q])
    for e in (-1, 1):
        m = np.array([-t[1], t[0]]) * e * WEITE / 2
        p, r_ = a + m, b + m
        g.col += quad((p[0], -4.5, p[1]), (r_[0], -4.5, r_[1]), (r_[0], 3.0, r_[1]), (p[0], 3.0, p[1]))
    # Wandlaternen kurz hinter dem Nordportal
    for e in (-1, 1):
        w2 = Wand([tuple(a - n / np.linalg.norm(n) * WEITE / 2), tuple(b - n / np.linalg.norm(n) * WEITE / 2)] if e < 0 else [tuple(b + n / np.linalg.norm(n) * WEITE / 2), tuple(a + n / np.linalg.norm(n) * WEITE / 2)])
        wandlaterne(g, w2, 1.2 if e < 0 else w2.L - 1.2, -.35)


def wandlaterne(g, w, s, y):
    p = [w.xz(s, d) for d in (0, .35, .7)]
    LAMPEN.append(((p[2][0], y + .2, p[2][1]), 100.0))
    g.tube('Eisen', [(p[0][0], y - .35, p[0][1]), (p[1][0], y - .12, p[1][1]), (p[2][0], y - .02, p[2][1])], .02, 6, **N0)
    g.tube('Eisen', [(p[0][0], y, p[0][1]), (p[2][0], y, p[2][1])], .02, 6, **N0)
    x, z = p[2]
    g.lathe('Milchglas', (x, z), [(.11, y + .02), (.17, y + .42)], 6, **N0)
    g.lathe('Eisen', (x, z), [(.05, y - .06), (.12, y), (.12, y + .03), (.105, y + .03)], 6, **N0)
    g.lathe('Eisen', (x, z), [(.19, y + .42), (.20, y + .45), (.06, y + .60), (.05, y + .68), (0, y + .72)], 6, **N0)


def ausschank(g):
    """zweigeschossiger Bau vor der Mauer: unten Quader mit Türen, oben gelber Putz, auf dem Dach die Terrasse mit Schirmen"""
    a, b, c, d = hier([(685.98, -347.23), (666.13, -352.15), (665.35, -348.16), (685.1, -343.26)])
    F, W = Wand([a, b]), Wand([b, c])
    O = Wand([d, a])
    U, M, K = -4.2, .95, 5.05
    boden = lambda w, s: gelaende.hoehe(w.xz(s, 2.0)[0] + OX, w.xz(s, 2.0)[1] + OZ)
    S = [F.L * q for q in (.075, .215, .36, .50, .64, .785, .925)]
    unten, oben = [], []
    alt = .34
    for i, s in enumerate(S):
        y = boden(F, s)
        oben.append(fen(g, F, s, .95, 1.95, 3.85, frame=[(.14, 0), (.14, .04), (.02, .04), (0, .02)], dep=.28, cols=2, rows=2, alt=.3, holz='Rahmen'))
        g.raum = 4
        if i % 2:
            br = 1.5 if i == 3 else 1.1
            t = Op(s, br, y + .02, y + 2.45)
            unten.append(t)
            g.sweep('Stone', t.contour(), [(.18, 0), (.18, .06), (0, .06), (0, -.32)], w=F, plane='v', age=alt, ash=0)
            tuer(g, F, s, br, y + .02, y + 2.0, -.30, fluegel=2 if i == 3 else 1)
            ol = Op(s, br, y + 2.05, y + 2.45)
            g.fenster(F, ol, .30, glas='GlasHaus', cols=2, rows=1, bar=.04, holz='Rahmen', age=alt, ash=0)
        else:
            unten.append(fen(g, F, s, 1.0, y + .95, y + 2.6, frame=[(.16, 0), (.16, .05), (0, .05)], dep=.30, alt=alt))
        g.raum = 0
    g.panel(F, 0, F.L, U, M, unten, age=alt, ash=1.0)
    g.panel(F, 0, F.L, M, K, oben, mat='PutzGelb', age=.25, ash=0)
    m = W.L / 2
    yw = boden(W, m)
    g.raum = 4
    o1 = [fen(g, W, m, 1.2, yw + 1.0, yw + 2.7, frame=[(.16, 0), (.16, .05), (0, .05)], dep=.30, alt=alt)]
    g.raum = 0
    o2 = [fen(g, W, m, 1.15, 1.75, 4.0, frame=[(.14, 0), (.14, .04), (.02, .04), (0, .02)], dep=.28, alt=.3)]
    g.panel(W, 0, W.L, U, M, o1, age=alt, ash=1.0)
    g.panel(W, 0, W.L, M, K, o2, mat='PutzGelb', age=.25, ash=0)
    g.rect(O, 0, O.L, 1.0, K, mat='PutzGelb', age=.3, ash=0)
    zug = [c, b, a, d][::-1]
    g.sweep('Stone', zug, [(0, M - .12), (.06, M - .10), (.09, M), (.06, M + .08), (0, M + .10)], age=.4, ash=0)
    k0 = K
    g.sweep('Stone', zug, [(0, k0 - .02), (.05, k0), (.05, k0 + .12), (.16, k0 + .22), (.30, k0 + .28), (.30, k0 + .40), (.34, k0 + .46), (.34, k0 + .52), (-.35, k0 + .54)], age=.38, ash=0)
    # Schriftband unter dem Gesims
    g.box(F, F.L / 2 - 3.4, F.L / 2 + 3.4, 4.35, 4.85, 0, .03, 'Stone', age=.15, ash=0)
    y = kr(675 - OX, 0) + .02
    g.poly('Platten', [(p[0], y, p[1]) for p in gehrung([a, b, c, d], -.05)], n=(0, 1, 0), age=.5, ash=1.0)
    g.sweep('PutzGelb', zug, [(-.02, k0 + .52), (-.02, y), (-.20, y)], age=.3, ash=0)
    gelaender(g, zug, lambda x, z: y, d=-.12, schmuck=False)
    g.kol([a, b, c, d], U, y)
    rng = np.random.default_rng(3)
    t, n = F.t[0], F.n[0]
    for i in range(6):
        s = 1.9 + i * (F.L - 3.8) / 5
        x, z = F.xz(s, -1.95)
        schirm(g, x, z, y, 1.55, zu=(i == 4))
        for e in (-.75, .75):
            tisch(g, *F.xz(s + e, -1.95 + rng.uniform(-.4, .4)), y, rng)
    for s in (.25, F.L - .25):
        rohr(g, F, s, boden(F, s), K - .1, d=.10)


def strahler():
    """keine Anstrahlung, nur die Lichtkegel der Wandlaternen in der Durchfahrt"""
    return list(LAMPEN)


def bau():
    g = Geo()
    mauer(g)
    ausschank(g)
    return g
