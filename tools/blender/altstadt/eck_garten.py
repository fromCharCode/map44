"""Garten von Schloss Eckberg auf der Elbseite: Rasen mit Rundbecken und Fontäne, Buchsbeete, Stützmauer mit Steinpfosten und
Eisengitter, Treppe zum unteren Weg, Aussichtsrund mit Bronzefigur. Lage aus Luftbild und amtlicher Karte, Höhen aus der Befliegung.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from ecklib import *
from ecklib import _an_ as _an, seiten
from albr_nord import efeu, buchs
from albr_terrasse import flaeche
from doerfchenlib import blumen
from terrassenlib import schirm, tisch

INFO = {"file": "eck_garten.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 20.0, "zelle": 26.0, "boden": -4.8,
        "notes": "Schloss Eckberg, Garten: Lage nach Luftbild und Karte, Höhen aus der Befliegung, Bepflanzung sinngemäß."}
ANSICHTEN = {
    'foto134': _an((-38.4, 1.7, 19.9), (-18, 3, -2), 60, (215, 38)), 'mauer': _an((-10, 1.8, 19.6), (-40, -1.5, 19.5), 60, (215, 38)), 'luft': _an((-8, 34, 70), (-6, 0, 8), 50, (215, 40)),
    'rund': _an((12, 1.7, 15), (23, .8, 19), 55, (215, 38)), 'treppe': _an((-34, -1.8, 24.5), (-20, -1.5, 20), 55, (215, 38)), 'becken': _an((-34, 1.7, 12), (-28, .3, 6), 55, (215, 38)),
}
YK, YR = .0, .045                                                   # Kiesweg, Rasen
UW, UO = -4.10, -3.0                                                # unterer Weg am Westende und am Ostende
BM = (-28.2, 6.0)                                                   # Mitte des Rundbeckens
FM = (22.5, 18.3)                                                   # Bronzefigur

# Oberkante der Stützmauer: Westteil, Treppenkopf, Ostteil, Aussichtsrund
WEST = [(-76.8, 16.80), (-16.6, 18.40)]
wz = lambda x: 16.80 + (x + 76.8) * 1.6 / 60.2                      # Mauerflucht West
OST = [(-16.5, 21.05), (-14.9, 21.10), (16.7, 21.10), (19.2, 22.70), (22.2, 22.90), (24.0, 22.30), (25.2, 21.40), (26.3, 20.20), (27.1, 17.90), (25.85, -.10)]


def unten(x, z=None):
    """Höhe des Wegs unter der Mauer"""
    return float(np.interp(x, [-80, -16, 20, 28], [UW, UW, UO, UO + .2]))


def bogengitter(g, a, b, y0, y1):
    """graues Eisengitter mit paarweise gekreuzten Bögen zwischen zwei Holmen"""
    L = math.dist(a, b)
    w = Wand([a, b])
    mat = 'Zink'
    for yy, r in ((y0 + .10, .016), (y1 - .17, .016), (y1, .024)):
        schacht(g, w, 0, L, yy - r, yy + r, -.02, .02, mat, **k(0))
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    n = max(2, int(round(L / .23)))
    for i in range(n):
        s, t = L * i / n, L * (i + 1) / n
        for u, v in ((s, t), (t, s)):
            m = (u + v) / 2
            g.tube(mat, [raum(w, u + (v - u) * (.12 + .76 * (.5 - .5 * math.cos(math.pi * q))), y0 + .11 + (y1 - .18 - y0 - .11) * q, .006 * (1 if u < v else -1)) for q in (0, .25, .5, .75, 1)], .008, 4, **k(0))
    g.grp = vor


def pfostenreihe(g, P, dreh, y=.26):
    """Steinpfosten mit Gitterfeldern dazwischen, auf der Mauerkrone"""
    for x, z in P:
        steinpfosten(g, x, z, y - .02, y + 1.42, .36, dreh, .55)
    if not lmlib.FLACH:
        for (x0, z0), (x1, z1) in zip(P, P[1:]):
            L = math.dist((x0, z0), (x1, z1))
            t = ((x1 - x0) / L * .2, (z1 - z0) / L * .2)
            bogengitter(g, (x0 + t[0], z0 + t[1]), (x1 - t[0], z1 - t[1]), y, y + 1.0)


def stuetzmauer(g, rng):
    for P, enden in ((WEST, (0, 0)), (OST, (1, 1))):
        for w in seiten(P):
            n = max(1, int(math.ceil(w.L / 4)))
            for i in range(n):                                      # Fuß folgt dem unteren Weg, an der Ostseite dem nur einen Meter tieferen Gelände
                s0, s1 = w.L * i / n, w.L * (i + 1) / n
                fuss = min(unten(w.xz(s0)[0]), unten(w.xz(s1)[0])) - .6
                if P is OST and w.xz(s0)[0] > 26.0 and w.xz(s1)[1] < 14:
                    fuss = -1.9
                g.rect(w, s0, s1, fuss, .13, 0, 'Bruch', **k(.55, 1.0))
        # Krone aus Sandsteinplatten, 26 cm über dem Weg, innen als niedriger Bord
        g.sweep(GW, P, [(-.42, YK - .3), (-.42, .24), (-.40, .26), (.06, .26), (.08, .24), (.08, .14), (0, .12)][::-1], caps=True, smooth=False, **k(.6))
    # Innenseite des Bords
    # Stirnen am Treppenkopf
    for a, b in (((-16.6, 18.40), (-16.6, 17.98)),):
        g.rect(Wand([a, b]), 0, math.dist(a, b), -4.7, .13, 0, 'Bruch', **k(.6, 1.0))
    # Pfosten nach dem Luftbild; der geschweifte Kopf schaut zur Elbe
    pw = [(x, wz(x) - .20) for x in np.linspace(-76.6, -17.0, 19)]
    pfostenreihe(g, pw, 0)
    pfostenreihe(g, [(x, 20.90) for x in (-14.6, -12.9, -9.8, -6.3, -3.0, .4, 3.7, 6.9, 10.2, 13.4, 16.6)], 0)
    r = [(16.6, 20.90), (19.25, 22.49), (22.15, 22.69), (23.9, 22.11), (25.05, 21.25), (26.12, 20.08), (26.88, 17.88), (26.45, 11.9), (26.02, 5.9), (25.66, .15)]
    for i, (x, z) in enumerate(r[1:], 1):
        a, b = r[i - 1], r[min(i + 1, len(r) - 1)]
        dreh = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        steinpfosten(g, x, z, .24, 1.68, .36, dreh, .55)
    if not lmlib.FLACH:
        for a, b in zip(r, r[1:]):
            L = math.dist(a, b)
            t = ((b[0] - a[0]) / L * .2, (b[1] - a[1]) / L * .2)
            bogengitter(g, (a[0] + t[0], a[1] + t[1]), (b[0] - t[0], b[1] - t[1]), .26, 1.26)
        # Bewuchs an der Mauer: Bahnen verschiedener Höhe, dazwischen bleibt Stein frei
        for P in (WEST, OST[1:3]):
            for w in seiten(P):
                s = .6
                while s < w.L - 1.5:
                    l = min(w.L - .1, s + rng.uniform(2.2, 5.5))
                    ob, ph = rng.uniform(-.5, .1), rng.uniform(0, 6)
                    fu = unten(w.xz(s)[0]) + rng.choice([.0, .0, 1.4])
                    efeu(g, w, s, l, fu, lambda q: ob + .28 * math.sin(q * 1.7 + ph) + .15 * math.sin(q * 4.1), rng, 26)
                    s = l + rng.uniform(.3, 2.2)


def treppe(g):
    """zweiundzwanzig Stufen vom Garten nach Westen hinunter, außen mit steigender Wange"""
    n, x0, x1, z0, z1 = 25, -16.7, -24.6, 18.42, 20.75
    dx = (x1 - x0) / n
    h = (UW - YK) / (n + 1)
    for i in range(n):
        y, a, b = YK + h * (i + 1), x0 + dx * i, x0 + dx * (i + 1)
        g.poly('Platten', [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], n=(0, 1, 0), **k(.6))
        w = Wand([(a, z0), (a, z1)])
        g.rect(w, 0, w.L, y, y - h, 0, 'Platten', **k(.75))
    w = Wand([(x1, z0), (x1, z1)])
    g.rect(w, 0, w.L, UW - .5, UW - h, 0, 'Platten', **k(.75))
    # Außenwange: Mauerkörper mit Deckplatte entlang der Steigung
    u, v = Wand([(-24.8, 21.05), (-16.5, 21.05)]), Wand([(-16.5, 20.75), (-24.8, 20.75)])
    f = lambda x: YK + .30 + (UW - YK) * np.clip((x0 - x) / (x0 - x1), 0, 1)
    for w in (u, v):
        s = np.linspace(0, w.L, 9)
        x = np.array([w.xz(q)[0] for q in s])
        g.between(w, s, np.full(9, UW - .6), f(x), 0, 'Bruch', **k(.6, 1.0))
    X = np.linspace(-24.8, -16.5, 9)
    for a, b in zip(X, X[1:]):
        D = [(a, f(a) + .10, 21.11), (b, f(b) + .10, 21.11), (b, f(b) + .10, 20.69), (a, f(a) + .10, 20.69)]
        g.dach(GW, D, **k(.6))
        for z, q in ((21.11, 1), (20.69, -1)):
            g.poly(GW, [(a, f(a) - .02, z), (b, f(b) - .02, z), (b, f(b) + .10, z), (a, f(a) + .10, z)], n=(0, 0, q), **k(.65))
    g.rect(Wand([(-24.8, 20.75), (-24.8, 21.05)]), 0, .30, UW - .6, f(-24.8) + .1, 0, 'Bruch', **k(.6, 1.0))
    # Handlauf
    if not lmlib.GROB:
        g.tube('Eisen', [(x, f(x) + 1.0, 20.9) for x in (-24.6, -20.6, -16.7)], .022, 6, **N0)
        for x in np.linspace(-24.6, -16.7, 6):
            g.tube('Eisen', [(x, f(x), 20.9), (x, f(x) + 1.0, 20.9)], .016, 5, **N0)
    m = 8
    for i in range(m):                                              # Kollision als Rampe
        a, b = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m
        ya, yb = YK + (UW - YK) * i / m, YK + (UW - YK) * (i + 1) / m
        g.col += [(a, ya, z0), (b, yb, z0), (b, yb, z1), (a, ya, z0), (b, yb, z1), (a, ya, z1)]
    g.kol(ecke_z([(-24.8, 20.75), (-16.5, 20.75), (-16.5, 21.05), (-24.8, 21.05)]), UW - .6, .6)


def becken(g):
    """Rundbecken mit flachem Sandsteinrand und einfachem Strahl"""
    x, z = BM
    g.lathe(GW, BM, [(2.62, YK - .2), (2.62, .10), (2.58, .13), (2.22, .13), (2.18, .10), (2.18, -.60)], 40, **k(.75))
    g.lathe('Bruch', BM, [(2.2, -.52), (0, -.50)], 40, **k(.95))
    R = [(x + 2.19 * math.cos(a), z + 2.19 * math.sin(a)) for a in np.linspace(0, math.tau, 33)[:-1]]
    flaeche(g, R, -.03, 'Wasser', 0)
    if not lmlib.FLACH:
        g.lathe('Eisen', BM, [(.05, -.5), (.05, .06), (.02, .08), (.02, .14)], 8, **N0)
        g.tube('Gischt', [(x + .02 * math.sin(3 * t), -.03 + 2.0 * t, z + .02 * math.cos(5 * t)) for t in (0, .3, .6, .85, 1)], [.022, .026, .034, .045, .02], 6, **N0)
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            rng = np.random.default_rng(3)
            for _ in range(46):                                     # herabfallende Tropfen und Kranz am Fuß
                a, q = rng.uniform(0, math.tau), rng.uniform(0, 1)
                r = .04 + .24 * q ** .6
                y = -.03 + 1.95 * (1 - q * q)
                p = (x + r * math.cos(a), y, z + r * math.sin(a))
                g.tube('Gischt', [p, (p[0] + .01 * math.cos(a), y - .10, p[2] + .01 * math.sin(a))], .011, 4, **N0)
            g.grp = vor


def beet(g, P, rng, farben, innen=True, kreuz=False):
    """Buchsbeet: Erde, Einfassung, Reihen von Sommerblumen"""
    flaeche(g, P, YK + .06, 'Erde', .8)
    if lmlib.FLACH:
        return
    buchs(g, P + P[:1], rng, .30, .34, YK)
    if not innen:
        return
    X, Z = [p[0] for p in P], [p[1] for p in P]
    n = max(1, int((max(Z) - min(Z) - .5) / .36))
    for i in range(n):
        z = min(Z) + .36 + (max(Z) - min(Z) - .72) * (i + .5) / n
        s = []                                                      # Reihe auf das Vieleck zuschneiden
        for a, b in zip(P, P[1:] + P[:1]):
            if (a[1] - z) * (b[1] - z) < 0:
                s.append(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]))
        if len(s) == 2 and abs(s[1] - s[0]) > .9:
            blumen(g, (min(s) + .32, z), (max(s) - .32, z), YK + .04, rng, .17, .24, farben, .55)


def garten(g, rng):
    # Kiesdecke bis an die Mauer; unter dem Haus endet sie verdeckt
    K = [(-76.8, 16.6), (-76.8, 11.0), (-60.0, 10.9), (-45.0, 11.7), (-38.9, 12.4), (-38.2, -3.0), (-36.2, -8.0), (-21.2, -8.0), (-21.2, -2.0), (21.4, -2.0), (21.4, .2), (25.7, .1), (26.95, 17.9), (26.15, 20.1), (25.1, 21.25),
         (23.9, 22.1), (22.2, 22.7), (19.3, 22.5), (16.75, 20.9), (-16.55, 20.9), (-16.55, 18.2)]
    flaeche(g, K, YK, 'Kies', .55)
    # Rasen um das Becken, mit Ausschnitt
    A = [(-38.7, 12.6), (-38.4, 6.0), (-36.0, -2.0), (-32.0, -1.9), (-26.8, .1), (-23.4, 2.4), (-20.7, 5.2), (-20.0, 9.5), (-20.6, 13.4), (-23.0, 14.3)]
    ring = [(BM[0] + 2.56 * math.cos(a), BM[1] + 2.56 * math.sin(a)) for a in np.linspace(0, math.tau, 29)[:-1]]
    P = mit_loechern(A, [ring])
    g.poly('Rasen', [(x, YR, z) for x, z in P], n=(0, 1, 0), **N0)
    # Rasenstreifen und Blumenband vor der Mauer
    S = [(-76.8, 13.2), (-60.0, 13.0), (-45.0, 13.9), (-36.0, 15.7), (-26.0, 16.5), (-26.0, wz(-26.0) - .45), (-76.8, 16.35)]
    flaeche(g, S, YR, 'Rasen', 0)
    for Q in (A, S):
        g.sweep('Eisen', Q if flaeche2(Q) < 0 else Q[::-1], [(0, YK - .05), (.008, YK - .05), (.008, YR + .012), (-.004, YR + .012)], closed=True, smooth=False, **N0)
    beet(g, [(-25.4, 16.8), (-17.4, 17.0), (-17.4, 17.95), (-25.4, 17.7)], rng, ('BluetenRosa', 'BluetenRot'))
    # Beete vor dem Haus: Dreieck am Kaffeeplatz, zwei Rasenbeete, Zierbeete in zweiter Reihe, Rundbeet
    beet(g, [(-15.2, 12.6), (-12.0, 12.8), (-14.4, 15.4)], rng, ('BluetenRot', 'BluetenRosa'))
    for a, b in ((-12.2, -7.8), (-5.0, .2)):
        Q = [(a, 11.6), (b, 11.6), (b, 13.0), (a, 13.0)]
        flaeche(g, Q, YR, 'Rasen', 0)
        if not lmlib.FLACH:
            buchs(g, Q + Q[:1], rng, .26, .28, YK)
    for a, b in ((-10.6, -5.8), (-4.0, 1.8)):
        beet(g, [(a, 15.0), (b, 15.0), (b, 18.0), (a, 18.0)], rng, ('BluetenRot', 'Gischt'))
        if not lmlib.FLACH:                                         # Buchskreuz
            c, d = (a + b) / 2, 16.5
            buchs(g, [(a + .3, d), (b - .3, d)], rng, .24, .30, YK)
            buchs(g, [(c, 15.3), (c, 17.7)], rng, .24, .30, YK)
    ro = [(5.2 + 1.5 * math.cos(a), 17.0 + 1.5 * math.sin(a)) for a in np.linspace(0, math.tau, 17)[:-1]]
    beet(g, ro, rng, ('BluetenRosa', 'Gischt'))
    # schmales Band hinter der Ostmauer
    for a, b in ((-14.2, -3.4), (-2.6, 8.8), (9.6, 16.0)):
        beet(g, [(a, 19.55), (b, 19.55), (b, 20.45), (a, 20.45)], rng, ('BluetenRot', 'Gischt'))
    # unterer Weg mit Buchsbeeten zum Weinhang
    X = np.concatenate([np.linspace(-76.8, -24.0, 13), np.linspace(-24.0, 27.0, 14)[1:]])
    zi = lambda x: 20.8 if x > -25 else wz(x)                       # innere Kante, 30 cm unter der Mauer
    za = lambda x: float(np.interp(x, [-76.8, -40, -28, -16, 27], [22.5, 22.6, 24.2, 25.5, 25.8]))
    for a, b in zip(X, X[1:]):
        ya, yb = unten(a) + .03, unten(b) + .03
        u, v = zi(min(a, b - .01)) - .3, zi(b - .01) - .3
        g.dach('Kies', [(a, ya, za(a)), (b, yb, za(b)), (b, yb, v), (a, ya, u)], **k(.5))
        g.poly('Erde', [(a, ya - .6, za(a)), (b, yb - .6, za(b)), (b, yb, za(b)), (a, ya, za(a))], n=(0, 0, 1), **k(.8))
        g.col += [(a, ya, u), (b, yb, v), (b, yb, za(b)), (a, ya, u), (b, yb, za(b)), (a, ya, za(a))]
    if not lmlib.FLACH:
        for x in (-72.0, -66.0, -60.0, -54.0, -48.0, -42.0, -36.0, -14.0, -8.6, -3.2, 2.2, 7.6, 13.0):
            y, zb = unten(x + 2), min(za(x), za(x + 3.9)) - 1.32
            for z in (zb, zb + 1.1):
                buchs(g, [(x, z), (x + 3.9, z)], rng, .24, .30, y)
            for u in (x, x + 3.9):
                buchs(g, [(u, zb), (u, zb + 1.1)], rng, .24, .30, y)
            for z in (zb + .35, zb + .73):
                blumen(g, (x + .3, z), (x + 3.6, z), y + .02, rng, .16, .22, ('BluetenRot', 'BluetenRosa'), .5)


def bronze(g):
    """Bronzefigur auf abgetrepptem Sockel im Aussichtsrund"""
    x, z = FM
    w = Wand([(x - .55, z + .55), (x + .55, z + .55)])
    for b, y0, y1 in ((.95, -.1, .16), (.72, .16, .34), (.42, .34, 1.12), (.50, 1.12, 1.24)):
        v = Wand([(x - b, z + b), (x + b, z + b)])
        schacht(g, v, 0, 2 * b, y0, y1, -2 * b, 0, GW, **k(.6))
    v = Wand([(x - .5, z + .5), (x + .5, z + .5)])
    wangen(g, v, 0, 1.0, 1.12, 1.24, -1.0, 0, GW, 'b', **k(.7))
    g.fig('eck_bronze', x, 1.24, z, math.pi, 1.85, 'Patina')
    g.kol(ecke_z([(x - .72, z - .72), (x + .72, z - .72), (x + .72, z + .72), (x - .72, z + .72)]), -.1, 1.3)


def moebel(g, rng):
    """Kaffeeplatz vor Laube und Westturm: Tische unter zusammengelegten hellen Schirmen, zwei Bänke im Aussichtsrund"""
    if lmlib.FLACH:
        return
    vor, g.grp = g.grp, 'nah' if lmlib.GROB else 'main'
    for x, z in ((-18.9, 4.2), (-14.6, 4.6), (-16.8, 8.4), (-12.9, 10.4)):
        schirm(g, x, z, YK, 1.6, True, 'SchirmHell')
    g.grp = 'nah'
    if not lmlib.GROB:
        for x, z in ((-19.6, 5.6), (-17.6, 3.4), (-16.0, 5.9), (-13.4, 3.4), (-18.2, 7.4), (-15.2, 8.0), (-14.0, 6.6), (-12.6, 8.8), (-15.6, 10.2)):
            tisch(g, x, z, YK, rng)
        for (x, z), dr in (((19.4, 20.9), 20), ((25.3, 14.0), 94)):
            t = math.radians(dr)
            e, n = np.array([math.cos(t), -math.sin(t)]), np.array([-math.sin(t), -math.cos(t)])
            c = np.array([x, z])
            w = Wand([tuple(c - e * .8 + n * .25), tuple(c + e * .8 + n * .25)]) if (Wand([tuple(c - e * .8), tuple(c + e * .8)]).n[0] @ n) > 0 else Wand([tuple(c + e * .8 + n * .25), tuple(c - e * .8 + n * .25)])
            for i in range(4):
                g.box(w, 0, 1.6, .42, .455, -.46 + .115 * i, -.37 + .115 * i, 'Rahmen', **N0)
            for i in range(3):
                g.box(w, 0, 1.6, .56 + .12 * i, .65 + .12 * i, -.52, -.49, 'Rahmen', **N0)
                schacht(g, w, 0, 1.6, .56 + .12 * i, .65 + .12 * i, -.52, -.49, 'Rahmen', **N0)
            for s in (.14, 1.42):
                schacht(g, w, s, s + .05, 0, .42, -.46, .0, 'Eisen', **N0)
                schacht(g, w, s, s + .05, .3, .9, -.55, -.52, 'Eisen', **N0)
    g.grp = vor


def kollision(g):
    g.boden(ecke_z([(-76.8, 16.6), (-76.8, 11.0), (-45.0, 11.7), (-38.9, 12.4), (-36.2, -8.0), (-21.2, -8.0), (-21.2, -2.0), (25.7, -.1), (26.95, 17.9), (24.0, 22.1), (19.3, 22.5), (16.75, 20.9), (-16.55, 20.9), (-16.55, 18.2)]), YK)
    for P in (WEST, OST):
        for (a, b), (c, d) in zip(P, P[1:]):
            L = math.dist((a, b), (c, d))
            n = ((d - b) / L * .36, -(c - a) / L * .36)
            g.kol(ecke_z([(a, b), (c, d), (c + n[0], d + n[1]), (a + n[0], b + n[1])]), UW - .6, 1.4)
    x, z = BM
    g.kol(ecke_z([(x + 2.6 * math.cos(a), z + 2.6 * math.sin(a)) for a in np.linspace(0, math.tau, 13)[:-1]]), -.4, .13)


def bau():
    g = Geo()
    rng = np.random.default_rng(83)
    garten(g, rng)
    becken(g)
    stuetzmauer(g, rng)
    treppe(g)
    bronze(g)
    moebel(g, rng)
    kollision(g)
    return g


def strahler():
    return [((FM[0], .5, FM[1] + 2.2), 30)]
