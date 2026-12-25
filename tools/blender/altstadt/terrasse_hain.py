"""Westliche Brühlsche Terrasse: Wasserbecken mit Rasenrand, gerahmte Baumscheiben der Kastenlinden, Steinbänke, Agapanthuskübel.

Beckenform nach OSM, Blockmaße der Linden aus Fotos vom Schlossplatz (Kronenband 18 m breit, vier Reihen). Die Bäume selbst setzt
altstadt.gd als Instanzen (LINDEN), die Rasterwerte stehen dort und werden hier gelesen.
"""
import math
import re
import numpy as np
from lmlib import *
from stadtlib import *
from terrassenlib import *

OX, OZ = 662.0, -336.0
INFO = {"file": "terrasse_hain.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 30.0, "boden": 4.0,
        "notes": "Brühlsche Terrasse West: Becken, Baumscheiben, Bänke, Kübel."}
hier = lambda P: [(x - OX, z - OZ) for x, z in P]
BECKEN = [(663.71, -339.26), (665.4, -340.27), (672.56, -338.6), (673.77, -337.65), (671.77, -327.03), (669.88, -327.48), (668.89, -329.38), (665.1, -330.33), (663.34, -329.04), (661.49, -329.48)]
ANSICHTEN = {
    'becken': ((659.5, 7.4, -325.5), (668, 5.6, -336), 62, (240, 42)), 'hain': ((676, 7.4, -322), (652, 7.2, -332), 62, (230, 40)),
    'oben': ((690, 22, -318), (655, 5, -335), 60, (230, 45)),
}


def linden():
    """Standorte aus altstadt.gd: Ursprung, Richtung, Spalten je Block, Reihen"""
    t = open(gelaende.GD).read()
    z = {k: [float(v) for v in re.findall(r'-?\d+\.?\d*', re.search(r'"%s": \[(.*?)\]' % k, t[t.index('const LINDEN'):]).group(1))] for k in ('ursprung', 'laengs', 'quer', 'winkel')}
    a = math.radians(z['winkel'][0])
    e, f = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    o = np.array(z['ursprung'])
    return [tuple(o + e * u + f * v) for u in z['laengs'] for v in z['quer']], a


def becken(g, rng):
    R = hier(BECKEN)
    R = R if flaeche2(R) < 0 else R[::-1]
    y = min(niveau(x) for x, _ in BECKEN)
    # Beckenrand: zwei Stufen, gerundeter Wulst, innen senkrecht
    g.sweep('Stone', R, [(.62, y - .15), (.62, y + .13), (.58, y + .17), (.38, y + .18), (.36, y + .20), (.36, y + .32), (.42, y + .36), (.44, y + .42), (.40, y + .48), (.30, y + .51), (.02, y + .51), (-.04, y + .47), (-.05, y + .30), (-.05, y - .1)], closed=True, age=.80, ash=0)
    g.poly('Kuebel', [(x, y + .05, z) for x, z in gehrung(R, -.04)], n=(0, 1, 0), **N0)
    A, B = gehrung(R, .6), gehrung(R, 1.65)           # Rasenstreifen nach dem Luftbild gut einen Meter breit
    n = len(R)
    for i in range(n):
        j = (i + 1) % n
        yy = lambda p: niveau(p[0] + OX) + .035
        g.poly('Rasen', [(A[i][0], yy(A[i]), A[i][1]), (A[j][0], yy(A[j]), A[j][1]), (B[j][0], yy(B[j]), B[j][1]), (B[i][0], yy(B[i]), B[i][1])], n=(0, 1, 0), **N0)
    g.sweep('Granit', B, [(.10, y - .3), (.10, y + .13), (.09, y + .14), (0, y + .14), (-.01, y + .12), (-.01, y - .3)], closed=True, **N0)
    # Halme
    vor = g.grp
    g.grp = 'nah'
    P = []
    for i in range(n):
        j = (i + 1) % n
        q = [np.array(p) for p in (A[i], A[j], B[j], B[i])]
        m = int(.5 * (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) * 1.05 * 240)
        u, v = rng.random(m)[:, None], rng.random(m)[:, None]
        P.append((q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v)
    P = np.concatenate(P)
    m = len(P)
    a, h, b = rng.uniform(0, math.tau, m), rng.uniform(.045, .095, m), rng.uniform(.006, .011, m)
    y0 = np.array([niveau(x + OX) for x in P[:, 0]]) + .03
    nei = rng.normal(0, .025, (m, 2))
    V = np.empty((m, 3, 3))
    for k, s in ((0, -1), (1, 1)):
        V[:, k] = np.stack([P[:, 0] + s * b * np.cos(a), y0, P[:, 1] + s * b * np.sin(a)], 1)
    V[:, 2] = np.stack([P[:, 0] + nei[:, 0], y0 + h, P[:, 1] + nei[:, 1]], 1)
    g.add('Rasen', V.reshape(-1, 3), np.tile([0, 1.0, 0], (3 * m, 1)), np.zeros((3 * m, 2)), np.arange(3 * m).reshape(-1, 3), **N0)
    g.grp = vor
    # niedriger Rohrbügelzaun um den Rasen
    C = gehrung(R, 1.55)
    for i in range(n):
        p, q = np.array(C[i]), np.array(C[(i + 1) % n])
        L = np.linalg.norm(q - p)
        k = max(1, int(round(L / 1.6)))
        g.tube('Eisen', [(p[0], y + .40, p[1]), (q[0], y + .40, q[1])], .016, 5, **N0)
        for s in range(k):
            c = p + (q - p) * s / k
            g.tube('Eisen', [(c[0], y, c[1]), (c[0], y + .40, c[1])], .014, 5, **N0)
    g.kol(gehrung(R, .55), y - .5, y + .45)
    # Kübel an den Langseiten des Beckens
    for i in range(n):
        p, q = np.array(C[i]), np.array(C[(i + 1) % n])
        L = np.linalg.norm(q - p)
        if L < 7:
            continue
        for s in (.12, .30, .70, .88):
            c = p + (q - p) * s
            nn = np.array([-(q - p)[1], (q - p)[0]]) / L
            c = c - nn * .48
            agapanthus(g, *c, niveau(c[0] + OX) + .02, rng)


def agapanthus(g, x, z, y, rng, r=.30, h=.46):
    """Schmucklilie im Terrakottakübel"""
    g.lathe('Ton', (x, z), [(r * .72, y), (r * .96, y + h * .82), (r * 1.10, y + h * .83), (r * 1.12, y + h), (r * .96, y + h), (r * .92, y + h * .9)], 16, **N0)
    g.lathe('Erde', (x, z), [(r * .94, y + h * .92), (0, y + h * .95)], 12, **N0)
    vor = g.grp
    for grp, n in (('nah', 64), ('fern', 22)):
        g.grp = grp
        for i in range(n):
            a = math.tau * i / n * 2.618 + rng.uniform(-.2, .2)
            c, s = math.cos(a), math.sin(a)
            el = rng.uniform(.15, 1.15)
            d = np.array([c * math.cos(el), math.sin(el) + .3, s * math.cos(el)])
            d /= np.linalg.norm(d)
            aus = np.array([-c * d[1], math.hypot(d[0], d[2]), -s * d[1]])
            g.leaf((x + c * .06, y + h * .92, z + s * .06), aus, d, rng.uniform(.50, .74), .045 if grp == 'nah' else .10, .34, 'Agave', nu=2, nv=6, lobes=False, **N0)
    g.grp = vor


def steinbank(g, x, z, y, a):
    """Sandsteinbank auf geschweiften Füßen"""
    c, s = math.cos(a), math.sin(a)
    q = lambda u, v: (x + c * u - s * v, z + s * u + c * v)
    k = dict(age=.7, ash=0)
    for e in (-.55, .55):
        R = [q(e - .13, -.17), q(e + .13, -.17), q(e + .13, .17), q(e - .13, .17)]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep('Stone', R, [(.05, y - .1), (.05, y + .05), (0, y + .09), (-.01, y + .22), (.05, y + .34), (.07, y + .38)], closed=True, **k)
    R = [q(-.85, -.24), q(.85, -.24), q(.85, .24), q(-.85, .24)]
    R = R if flaeche2(R) < 0 else R[::-1]
    g.sweep('Stone', R, [(-.05, y + .37), (0, y + .39), (.02, y + .42), (.02, y + .47), (0, y + .49)], closed=True, **k)
    g.poly('Stone', [(a_, y + .49, b_) for a_, b_ in R], n=(0, 1, 0), **k)
    g.poly('Stone', [(a_, y + .372, b_) for a_, b_ in gehrung(R, -.045)], n=(0, -1, 0), **k)      # Untersicht, vom Schlossplatz aus zu sehen
    g.kol(R, y, y + .48)


def baumscheiben(g):
    L, a = linden()
    c, s = math.cos(a), math.sin(a)
    for x, z in hier(L):
        y = niveau(x + OX)
        q = lambda u, v: (x + c * u - s * v, z + s * u + c * v)
        R = [q(-.62, -.62), q(.62, -.62), q(.62, .62), q(-.62, .62)]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep('Granit', R, [(.09, y - .2), (.09, y + .055), (.08, y + .065), (.01, y + .065), (0, y + .055), (0, y - .1)], closed=True, **N0)
        g.poly('Erde', [(p, y + .035, r) for p, r in gehrung(R, -.005)], n=(0, 1, 0), **N0)
        # Stamm als Hindernis
        K = [q(-.17, -.17), q(.17, -.17), q(.17, .17), q(-.17, .17)]
        g.kol(K, y - .2, y + 2.2)
    return a


def bau():
    g = Geo()
    rng = np.random.default_rng(8)
    becken(g, rng)
    a = baumscheiben(g)
    e, f, o = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]), np.array([630.87, -340.25])
    for u, v, q in ((14.0, 7.8, 0), (22.0, 7.8, 0), (30.5, 7.8, 0), (13.0, -14.0, 0), (21.4, -14.0, 0), (49.5, -14.0, 0), (45.2, 7.9, 0), (52.5, 7.9, 0)):
        x, z = o + e * u + f * v
        steinbank(g, x - OX, z - OZ, niveau(x), a + q)
    return g
