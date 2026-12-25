"""Freitreppe vom Schlossplatz zur Brühlschen Terrasse mit den Vier Tageszeiten und dem Westkopf der Terrasse.

Lage der vier Sockel und Mauerzüge nach OSM, Stufenzahl (8 bis zum Podest, 33 darüber) und Sockelmaße aus Fotos mit gelöster
Kamera (Passpunkte: Fensterachsen des Ständehauses). Das Höhenraster taugt hier nicht, es verschleift Treppe und Baumkronen.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from terrassenlib import *

OX, OZ = 636.0, -340.0
INFO = {"file": "freitreppe.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 26.0, "boden": -.5,
        "notes": "Freitreppe, Vier Tageszeiten und Westkopf der Brühlschen Terrasse: OSM-Lage, Maße aus Fotos."}

L_ = lambda x, z: (x - OX, z - OZ)
NACHT, ABEND, MITTAG, MORGEN = L_(612.95, -337.21), L_(616.22, -351.09), L_(629.16, -332.97), L_(632.64, -347.51)
M0 = (np.array(NACHT) + np.array(ABEND)) / 2
M1 = (np.array(MITTAG) + np.array(MORGEN)) / 2
T = (M1 - M0) / np.linalg.norm(M1 - M0)
N_ = np.array([-T[1], T[0]])                      # quer, positiv nach Süden zum Ständehaus
Y0, Y1 = -.42, 5.25
RISE = (Y1 - Y0) / 41
TREAD = .5
S0, SP = -4.45, .25                                # erste Setzstufe, erste Setzstufe über dem Podest
YP = Y0 + 8 * RISE
HB, WA = 6.35, 6.95                                # halbe Laufbreite, Außenkante der Wangen


def pt(s, q):
    return tuple(M0 + T * s + N_ * q)


def treppe(g):
    rng = np.random.default_rng(5)
    # untere Stufen laufen um die Sockel herum und runden sich seitlich aus
    for i in range(8):
        s, Q, R = S0 + TREAD * i, 10.25 - .47 * i, max(.02, 3.5 - .5 * i)
        w = np.linspace(0, math.pi / 2, 9)
        U = [(1.35, -WA + .1), (1.35, -Q)] + [(s + R - R * math.sin(a), -Q + R - R * math.cos(a)) for a in w]
        U = U + [(a, -b) for a, b in reversed(U)]
        P = [pt(*u) for u in U]
        y = Y0 + RISE * (i + 1)
        g.sweep('Stone', P, [(0, y - RISE - (.35 if i == 0 else .02)), (0, y - .016), (-.016, y)], age=.70 + .08 * rng.random(), ash=0)
        g.poly('Stone', [(x, y, z) for x, z in gehrung_offen(P, -.016)], n=(0, 1, 0), age=.58 + .1 * rng.random(), ash=0)
        # Stoßfugen der Blöcke als schmale dunkle Kerben
        for q in np.arange(-Q + R + .8, Q - R - .4, 1.9) + rng.uniform(-.3, .3):
            a, b = pt(s - .002, q), pt(s - .002, q + .007)
            n = -T
            g.add('Stone', [(a[0], y - RISE, a[1]), (b[0], y - RISE, b[1]), (b[0], y - .01, b[1]), (a[0], y - .01, a[1])], [(n[0], 0, n[1])] * 4, [[0, 0]] * 4, [(0, 1, 2), (0, 2, 3)], age=1.0, ash=0)
    for i in range(33):
        blockstufe(g, np.array(pt(SP + TREAD * i, 0)), T, N_, -HB, HB, YP + RISE * (i + 1), RISE, TREAD if i < 32 else 1.3, rng)


def gehrung_offen(P, d):
    P = np.array(P)
    out = []
    for i in range(len(P)):
        t0 = P[i] - P[i - 1] if i else P[1] - P[0]
        t1 = P[i + 1] - P[i] if i < len(P) - 1 else t0
        t0, t1 = t0 / np.linalg.norm(t0), t1 / np.linalg.norm(t1)
        n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]])
        out.append(tuple(P[i] + (n0 + n1) / max(.3, 1 + n0 @ n1) * d))
    return out


def wangen(g):
    """Treppenwangen aus Quadern, oben in Blöcken zu je drei Stufen abgetreppt, darauf das Geländer"""
    n = 11
    for q in (-1, 1):
        vorn = None
        for k in range(n):
            a, b = SP + 1.5 * k, SP + 1.5 * (k + 1)
            if k == n - 1:
                b = 15.75
            y = YP + 3 * RISE * (k + 1) + .05
            # Außenseite: Wand so gerichtet, dass sie von der Treppe weg schaut
            w = Wand([pt(b, q * WA), pt(a, q * WA)] if q < 0 else [pt(a, q * WA), pt(b, q * WA)])
            tuer_hier = q > 0 and k == 8
            ops = [Op(w.L / 2, .95, -.35, 1.45, 'arch')] if tuer_hier else []
            g.panel(w, 0, w.L, -1.5, 2.6 if tuer_hier else y - .16, ops, age=.80, ash=1.0)
            if tuer_hier:
                g.rect(w, 0, w.L, 2.6, y - .16, age=.80, ash=1.0)
                o = ops[0]
                g.sweep('Stone', o.contour(), [(.20, 0), (.20, .05), (0, .05), (0, -.35)], w=w, plane='v', age=.6, ash=0)
                g.panel(w, o.a, o.b, o.y0, o.top, [], d=-.33, mat='Tuer', **N0)
                for x in (o.c - .16, o.c + .16):
                    g.box(w, x - .015, x + .015, o.y0, o.top - .1, -.33, -.31, 'Tuer', faces='flr', **N0)
            # Deckblock, steht außen als Leiste vor
            i0, i1 = sorted((q * HB, q * (WA + .06)))
            R = [pt(a, i0), pt(a, i1), pt(b, i1), pt(b, i0)]
            R = R if flaeche2(R) < 0 else R[::-1]
            alt = .62 + .25 * ((k * 7 + (q > 0) * 3) % 5) / 5
            g.sweep('Stone', R, [(0, y - .16), (0, y - .02), (-.02, y)], closed=True, age=alt, ash=0)
            g.poly('Stone', [(x, y - .16, z) for x, z in R], n=(0, -1, 0), age=alt, ash=0)              # Untersicht der vorstehenden Leiste
            g.poly('Stone', [(x, y, z) for x, z in gehrung(R, -.02)], n=(0, 1, 0), age=alt, ash=0)
            ri = Wand([pt(a, q * HB), pt(b, q * HB)] if q < 0 else [pt(b, q * HB), pt(a, q * HB)])
            g.rect(ri, 0, ri.L, YP - .1, y - .16, age=.7, ash=0)
            # Stirn des Blocks über dem nächsttieferen, schaut treppab
            v = Wand([pt(a, q * HB), pt(a, q * WA)])
            v = v if v.n[0] @ -T > 0 else Wand([pt(a, q * WA), pt(a, q * HB)])
            g.rect(v, 0, v.L, YP - .1 if k == 0 else y - 3 * RISE - .02, y - .16, age=.8, ash=0)
            # Geländerfeld: Holm folgt der Steigung, unten steht es auf dem Block
            m = q * (HB + .26)
            h = lambda s: YP + RISE + (s - SP) / TREAD * RISE + .98
            pa, pb = pt(a, m), pt(b, m)
            feld(g, (pa[0], h(a) - 1.02, pa[1]), (pb[0], h(b) - 1.02, pb[1]), 1.02, False, unten=((pa[0], y, pa[1]), (pb[0], y, pb[1])))
            pfosten_eisen(g, (pa[0], y, pa[1]), h(a) - y + .02)
            if k == n - 1:
                pfosten_eisen(g, (pb[0], y, pb[1]), h(b) - y + .02)
        # Kollision: Rampe seitlich begrenzt
        for d in (HB, WA):
            a, b = pt(SP, q * d), pt(15.75, q * d)
            g.col += quad((a[0], -1.5, a[1]), (b[0], -1.5, b[1]), (b[0], Y1 + .9, b[1]), (a[0], YP + .9, a[1]))
    a, b, c, d = pt(S0, -10), pt(S0, 10), pt(-.95, 8), pt(-.95, -8)
    g.col += quad((a[0], Y0, a[1]), (b[0], Y0, b[1]), (c[0], YP, c[1]), (d[0], YP, d[1]))
    a, b, c, d = pt(-.95, -WA), pt(-.95, WA), pt(SP, WA), pt(SP, -WA)
    g.col += quad((a[0], YP, a[1]), (b[0], YP, b[1]), (c[0], YP, c[1]), (d[0], YP, d[1]))
    a, b, c, d = pt(SP, -HB), pt(SP, HB), pt(16.25, HB), pt(16.25, -HB)
    g.col += quad((a[0], YP, a[1]), (b[0], YP, b[1]), (c[0], Y1, c[1]), (d[0], Y1, d[1]))
    a, b, c, d = pt(16.25, -HB), pt(16.25, HB), pt(18.4, HB), pt(18.4, -HB)
    g.col += quad((a[0], Y1, a[1]), (b[0], Y1, b[1]), (c[0], Y1, c[1]), (d[0], Y1, d[1]))


def sockel(g):
    yb = math.atan2(T[0], T[1])                          # Blick treppab
    for nm, p, unten in (('abend', ABEND, 1), ('nacht', NACHT, 1), ('morgen', MORGEN, 0), ('mittag', MITTAG, 0)):
        y0, y1 = (YP - .02, YP + 1.72) if unten else (Y1 - .02, Y1 + 1.72)
        postament(g, p, yb, y0, y1, 1.72, alt=.93, sockel=1.3 if unten else .4)
        g.fig(nm, p[0], y1, p[1], yb, 2.05 if unten else 2.25, 'Bronze')
    # Eckpfeiler unter den oberen Sockeln, schließt Wange und Westmauer zusammen
    for q in (-1, 1):
        R = [pt(15.7, q * 5.6), pt(15.7, q * 8.5), pt(18.6, q * 8.5), pt(18.6, q * 5.6)]
        R = R if flaeche2(R) < 0 else R[::-1]
        for a, b in zip(R, R[1:] + R[:1]):                # je Seite eine Wand, sonst werden die Kanten rund schattiert
            w = Wand([a, b])
            g.panel(w, 0, w.L, -1.5, Y1 - .20, [], age=.80, ash=1.0)
        g.sweep('Stone', R, [(0, Y1 - .20), (.09, Y1 - .17), (.10, Y1 - .02), (.08, Y1 + .02)], closed=True, age=.85, ash=0)
        g.poly('Stone', [(x, Y1 + .02, z) for x, z in gehrung(R, .08)], n=(0, 1, 0), age=.7, ash=0)
        g.kol(R, -1.5, Y1)


def kopf(g):
    """Westkopf: Mauern beiderseits der oberen Sockel und Nordmauer bis zum Ausschank"""
    kr = lambda x, z: niveau(x + OX) + .12
    gt = lambda x, z: 1.35
    bel = lambda x, z: gelaende.belag(x + OX, z + OZ)
    hier = lambda P: [L_(*p) for p in P]
    NORD = hier([(665.35, -348.21), (634.78, -355.93), (632.64 + .25, -347.51 - 1.0)])
    fu = lambda x, z: min(-.7, gelaende.hoehe(x + OX - .3, z + OZ - 5.0))      # Rohraster: an der Ecke stehen Baumkronen
    # Nordseite hell ausgewaschen, Westseite schwarz verkrustet
    futtermauer(g, NORD, kr, gt, boesch=.07, fuss=fu, alt=(.36, .80, .80), nur=(0,), belag=bel)
    futtermauer(g, NORD, kr, gt, boesch=.07, fuss=fu, alt=(.96, .97, .95), nur=(1,), belag=bel)
    fugenkern(g, *hier([(685.14, -343.22), (665.35, -348.21), (634.78, -355.93)]), -5.0, 5.1)      # Fuge zum Ausschank
    # Eckpostament im Geländer
    e = np.array(NORD[1])
    a, b = (np.array(NORD[0]) - e), (np.array(NORD[2]) - e)
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    R = [tuple(e + a * p + b * q) for p, q in ((-.10, -.10), (.85, -.10), (.85, .85), (-.10, .85))]
    R = R if flaeche2(R) < 0 else R[::-1]
    y = kr(*e)
    g.sweep('Stone', R, [(.05, y - .02), (.05, y + .16), (0, y + .20), (0, y + .86), (.05, y + .90), (.08, y + .98), (.08, y + 1.08), (.05, y + 1.10)], closed=True, age=.95, ash=0)
    g.poly('Stone', [(x, y + 1.10, z) for x, z in gehrung(R, .05)], n=(0, 1, 0), age=.8, ash=0)
    g.kol(R, y - .1, y + 1.1)
    w1, w2 = Wand(NORD[:2]), Wand(NORD[1:])
    gelaender(g, NORD[:2], kr, d=-.10, s1=w1.L - .90)
    gelaender(g, NORD[1:], kr, d=-.10, s0=.90)
    SUED = hier([(629.16, -332.97 + 1.0), (629.01, -324.96), (632.75, -324.60)])      # läuft gegen den Turm des Ständehauses
    futtermauer(g, SUED, kr, None, boesch=0, fuss=lambda x, z: -.3, alt=(.86, .9, .9), belag=bel)
    gelaender(g, SUED, kr, d=-.10)
    # Zwickel zwischen oberem Sockel, Plattenstreifen und Turm des Ständehauses
    platte(g, hier([(629.7, -333.5), (632.8, -333.1), (632.6, -331.4), (629.7, -331.4)]), auflage(SUED, kr, 2.9, bel))
    platte(g, hier([(632.2, -327.45), (634.4, -327.2), (634.4, -324.4), (632.2, -324.4)]), auflage(SUED, kr, 2.9, bel))
    # gefangene Gasse zwischen Terrasse und Ständehaus: Südmauer des Kopfs
    GASSE = hier([(641.63, -322.44), (643.24, -325.3), (644.73, -326.02), (646.72, -326.23), (648.15, -326.15), (672.0, -320.0)])
    futtermauer(g, GASSE, kr, None, boesch=.03, fuss=lambda x, z: gelaende.hoehe(x + OX + 1.0, z + OZ + 4.0), alt=(.78, .8, .88), belag=bel)
    steinbalustrade(g, GASSE, kr, enden=(True, False))


def bau():
    g = Geo()
    treppe(g)
    wangen(g)
    sockel(g)
    kopf(g)
    return g
