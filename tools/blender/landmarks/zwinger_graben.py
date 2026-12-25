"""Zwingergraben vor der Langgalerie: geböschte Quadermauer mit Absatz unter den Fenstern, Podest vor dem Kronentor, Holzbrücke
auf zwei Bockpfeilern, Steinfuß der Uferböschung gegenüber.

Raster wie zwinger.py (+x zum Graben, Höhe 0 = -2,2 m). Lage von Mauerfuß und Brücke aus dem Luftbild und der Wasserfläche,
Höhen aus Fotos: Der Absatz liegt gut 2,4 m über dem Hof, gleich unter den Fensterbrüstungen, vor dem Tor springt er auf
Brückenhöhe herunter. Wasserspiegel -6,03 m. In den Kartendaten fehlt die Brücke, das Gelände fällt dort als Hang zum Wasser.

Nördlich der Galerie zeigt das Höhenmodell eine Terrasse auf 3,1 m und dahinter die Mauer auf gut 0,3 m, das deckt sich mit dem
Foto von der Brücke. Dort stehen auch Eisengeländer und Ecklaterne. Die Brücke ist im Foto nur etwa 7 cm überhöht.
Geschätzt bleibt die Teilung der Eisenstäbe.
"""
import math

import numpy as np

import lmlib
from lmlib import *
from zwinger_terrassen import prachtlaterne, wand_kol, zug

INFO = {"file": "zwinger_graben.glb", "x": 280.0, "z": -240.0, "yaw": -150.4, "teilhoehe": 99.0, "zelle": 48.0, "boden": -3.84,
        "notes": "Zwingergraben: Quadermauer, Absatz und Kronentorbrücke nach Luftbild und Fotos, Holzbau auf zwei Bockpfeilern. "
                 "Terrasse und Mauer nördlich der Galerie nach dem Höhenmodell. GESCHÄTZT: Teilung der Eisenstäbe."}
WASSER, GRUND = -3.83, -4.2
ABSATZ, PODEST_Y = 2.45, .012
TERRASSE, NORDMAUER, ENDE = 3.10, .35, 134.4          # Terrasse nördlich der Galerie bis ENDE, dahinter die niedrige Mauer
LAGE = .46                                             # Schichthöhe wie das Fugenraster des Steinshaders
TOR = (41.0, 55.4)                                     # Breite des Podests vor dem Kronentor
GAL = 71.0                                             # Außenflucht der Langgalerie
XA, XW, XE = 74.55, 103.2, 106.2                       # Brücke: Beginn am Podest, Auflager am Ufer, Ende des Pflasters
PFEILER = (83.4, 91.9)
fuss = lambda z: 69.48 + (170.3 - z) * 8.6 / 185.6     # Mauerfuß an der Wasserkante
nord = lambda x: 50.2
sued = lambda x: 46.2 - (x - XA) * 1.0 / (XE - XA)     # zum Ufer hin etwas breiter


def deck(x):
    """Oberkante der Bohlen: vom Podest zur 0,8 m höheren Uferpromenade, leicht gewölbt"""
    t = (x - XA) / (XE - XA)
    return PODEST_Y + .83 * t + .28 * t * (1 - t)


def mauerprofil(oben, kappe=.55):
    """heller Fuß über dem Wasser, jede Quaderlage springt 3 cm zurück, oben eine Deckplatte"""
    P = [(.26, GRUND), (.26, WASSER + .13), (.21, WASSER + .17), (.05, WASSER + .17)]
    k0, k1 = int(math.floor((WASSER + .17) / LAGE)) + 1, int(math.floor((oben - .16) / LAGE))
    d = .05
    for k in range(k0, k1 + 1):
        P += [(d, k * LAGE - .02), (d - .03, k * LAGE)]
        d -= .03
    return P + [(d, oben - .16), (d + .06, oben - .15), (d + .06, oben - .03), (d + .03, oben), (d - kappe, oben)], d


def mauer(g, pfad, oben, hinten=False, **k):
    P, d = mauerprofil(oben)
    g.sweep('Stone', pfad, P, smooth=False, uvy=True, age=.66, ash=1, **k)
    # Physik: glatte Schräge vom Fuß bis zur Deckplatte
    w = [np.array(p, float) for p in pfad]
    for a, b in zip(w, w[1:]):
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array([-t[1], t[0]])
        A, B, C, D = a + n * .2, b + n * .2, b + n * (d + .05), a + n * (d + .05)
        q = [(A[0], GRUND, A[1]), (B[0], GRUND, B[1]), (C[0], oben, C[1]), (D[0], oben, D[1])]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
        if hinten:                                          # Erdseite unter der Deckplatte, am Ende der Mauer liegt sie frei
            r = Wand([tuple(b + n * (d - .55)), tuple(a + n * (d - .55))])
            g.rect(r, 0, r.L, oben - 1.6, oben, 0, 'Stone', age=.7, ash=1)


def umlauf(ps):
    f = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ps, ps[1:] + ps[:1]))
    return ps if f < 0 else ps[::-1]


def platte(g, ps, y, mat='Platten', ko=None, **k):
    g.poly(mat, [(x, y, z) for x, z in umlauf(ps)], n=(0, 1, 0), **k)
    g.boden(umlauf(ps), y if ko is None else ko)


def pfahl(g, x, z, a, b, y0, y1, mat='Balken', **k):
    """stehendes Holz mit rechteckigem Querschnitt a (längs) mal b (quer)"""
    r = umlauf([(x - a / 2, z - b / 2), (x + a / 2, z - b / 2), (x + a / 2, z + b / 2), (x - a / 2, z + b / 2)])
    g.sweep(mat, r, [(0, y0), (0, y1)], closed=True, smooth=False, ash=0, **k)
    g.poly(mat, [(px, y1, pz) for px, pz in r], n=(0, 1, 0), ash=0, **k)


def holz(g, P, b, h, mat='Balken', **k):
    """liegendes oder schräges Holz: Oberkante folgt P, Breite b, Höhe h"""
    zug(g, mat, P, [(-b / 2, -h), (b / 2, -h), (b / 2, 0), (-b / 2, 0)], ash=0, **k)


def bruecke(g):
    rng = np.random.default_rng(1728)
    X = np.linspace(XA, XW, 15)
    K = dict(age=.5)
    linie = lambda f, dy, xs=X: [(float(x), deck(x) + dy, f(x)) for x in xs]
    # Bohlen quer, jede in eigenem Farbton und leicht verschieden hoch; darunter liegt eine dunkle Lage, damit die Fugen dunkel bleiben
    n = int((XW - XA) / .206)
    for i in range(n):
        a, b = XA + (XW - XA) * i / n, XA + (XW - XA) * (i + 1) / n - .012
        dy = float(rng.uniform(-.004, .004))
        g.poly('Bohlen', [(x, deck(x) + dy, z) for x, z in umlauf([(a, sued(a) + .02), (b, sued(b) + .02), (b, nord(b) - .02), (a, nord(a) - .02)])], n=(0, 1, 0), age=float(rng.uniform(.15, .75)), ash=0)
    mitte = lambda x: (nord(x) + sued(x)) / 2
    zug(g, 'Balken', linie(mitte, -.03), [(-1.95, -.05), (1.95, -.05), (1.95, 0), (-1.95, 0)], age=.8, ash=0)
    for x0, x1 in zip(X, X[1:]):
        q = [(x0, deck(x0), sued(x0)), (x1, deck(x1), sued(x1)), (x1, deck(x1), nord(x1)), (x0, deck(x0), nord(x0))]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3], q[0], q[2], q[1], q[0], q[3], q[2]]
    # fünf Längsträger, außen eine hohe Blende
    f = [lambda x, r=r: sued(x) + .30 + (nord(x) - sued(x) - .60) * r for r in (0, .25, .5, .75, 1)]
    for q in f:
        holz(g, linie(q, -.08), .26, .36, **K)
    for q, e in ((sued, -.03), (nord, .03)):
        # zwei Bohlen übereinander, sie verdecken die Trägerköpfe
        holz(g, linie(lambda x: q(x) + e, .03), .12, .40, age=.42)
        holz(g, linie(lambda x: q(x) + e * .8, -.38), .11, .34, age=.5)
    tief = lambda x: deck(x) - .44
    # Bockpfeiler: Steinsockel, zwei Reihen Pfosten mit Holm und Riegel, Streben zu den Trägern
    for px in PFEILER:
        zs, zn = sued(px) - .15, nord(px) + .15
        r = umlauf([(px - 1.05, zs), (px + 1.05, zs), (px + 1.05, zn), (px - 1.05, zn)])
        g.sweep('Stone', r, [(.12, GRUND), (.12, WASSER + .16), (.04, WASSER + .22), (0, WASSER + .46), (-.05, WASSER + .50)], closed=True, smooth=False, uvy=True, age=.6, ash=1)
        g.poly('Stone', [(x, WASSER + .50, z) for x, z in r], n=(0, 1, 0), age=.7, ash=0)
        g.kol(r, GRUND, tief(px))
        for e in (-1, 1):
            x = px + e * .60
            holz(g, [(x, tief(x), sued(x) + .02), (x, tief(x), nord(x) - .02)], .28, .28, **K)
            holz(g, [(x, -1.55, sued(x) + .10), (x, -1.55, nord(x) - .10)], .10, .20, **K)
            for q in f:
                pfahl(g, x, q(x), .26, .26, WASSER + .48, tief(x) - .27, **K)
                x2 = px + e * 2.45
                holz(g, [(x + e * .10, -1.72, q(x)), (x2, tief(x2) + .02, q(x2))], .20, .26, **K)
        for q in f[::2]:
            holz(g, [(px - .60, -1.50, q(px)), (px + .60, -1.50, q(px))], .12, .20, **K)
        # nachträgliche Stahlstützen in den beiden Außenreihen
        for q, e in ((sued, 1), (nord, -1)):
            z = q(px) + e * .12
            for x in (px - .28, px + .28):
                pfahl(g, x, z, .16, .16, WASSER + .48, tief(x) - .02, 'Stahl', age=0)
            for y in (-1.62, WASSER + .74):
                holz(g, [(px - .60, y, z), (px + .60, y, z)], .10, .16, 'Stahl', age=0)
    # Streben aus der Mauer am Tor und vom Bock am Ufer
    for q in f:
        x = 77.35
        holz(g, [(fuss(48.2) - .22, -1.75, q(75.1)), (x, tief(x) + .02, q(x))], .20, .26, **K)
        x = 98.6
        pfahl(g, 100.9, q(100.9), .26, .26, -2.9, tief(100.9), **K)
        holz(g, [(100.8, -1.45, q(100.8)), (x, tief(x) + .02, q(x))], .20, .26, **K)
    holz(g, [(100.9, tief(100.9) + .02, sued(100.9)), (100.9, tief(100.9) + .02, nord(100.9))], .28, .28, **K)
    # Geländer: Pfosten auf ausladenden Querhölzern, außen schräg abgestützt, Handlauf, ein Riegel und die Schwelle
    m = 14
    for q, e in ((sued, -1), (nord, 1)):
        g_ = lambda x: q(x) + e * .10
        for i in range(m + 1):
            x = XA + .12 + (XW - .2 - XA) * i / m
            pfahl(g, x, g_(x), .12, .14, deck(x) - .42, deck(x) + 1.02, **K)
            holz(g, [(x, deck(x) - .42, q(x) - e * .8), (x, deck(x) - .42, q(x) + e * .62)], .16, .16, **K)
            holz(g, [(x, deck(x) - .44, q(x) + e * .56), (x, deck(x) + .66, q(x) + e * .15)], .10, .12, **K)
        holz(g, linie(g_, 1.10), .17, .09, **K)
        holz(g, linie(g_, .62), .07, .12, **K)
        holz(g, linie(g_, .15), .10, .13, **K)
        xs = np.linspace(XA, XE, 12)
        wand_kol(g, [(float(x), g_(x)) for x in xs], [deck(x) - .3 for x in xs], [deck(x) + 1.1 for x in xs])


def eisengitter(g, P, y, h=1.02):
    """schmiedeeisernes Geländer: Pfosten, zwei Gurte, dünne Stäbe"""
    k = dict(age=0, ash=0)
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float)
        L = float(np.linalg.norm(b - a))
        n = max(1, int(round(L / 2.1)))
        for i in range(n + 1):
            x, z = a + (b - a) * i / n
            g.tube('Eisen', [(x, y - .02, z), (x, y + h + .05, z)], .022, 4, **k)
        for yy in (h, .12):
            g.tube('Eisen', [(a[0], y + yy, a[1]), (b[0], y + yy, b[1])], .017, 4, **k)
        if lmlib.GROB:
            continue
        m = int(L / .135)
        for i in range(m):
            x, z = a + (b - a) * (i + .5) / m
            g.tube('Eisen', [(x, y + .12, z), (x, y + h, z)], .008, 3, **k)
    wand_kol(g, P, y - .2, y + h)


def torgitter(g):
    """zwei graue Gitterflügel vor der Durchfahrt, tagsüber zur Brücke hin aufgeschlagen"""
    k = dict(age=0)
    y0, y1, xa, xb = PODEST_Y + .07, PODEST_Y + 2.48, 73.06, 74.50
    for z in (46.55, 49.85):
        for x in (xa, xb):
            pfahl(g, x, z, .06, .05, y0 - .06, y1 + .02, 'Stahl', **k)
        for y in (y0, y0 + 1.15, y1):
            holz(g, [(xa, y + .025, z), (xb, y + .025, z)], .04, .05, 'Stahl', **k)
        if not lmlib.GROB:
            for x in np.linspace(xa, xb, 14)[1:-1]:
                g.tube('Stahl', [(x, y0, z), (x, y1, z)], .011, 4, ash=0, **k)
        wand_kol(g, [(xa, z), (xb, z)], y0 - .1, y1, .06)


def widerlager(g):
    """gemauertes Auflager am Ufer mit Brüstungen, das Pflaster läuft auf den Weg aus"""
    s, n = sued(XW) - .62, nord(XW) + .62
    y0 = -2.9
    for a, b in ((s, sued(XW)), (nord(XW), n)):
        r = umlauf([(XW - .1, a), (XE, a), (XE, b), (XW - .1, b)])
        ob = deck(XW) + .92
        g.sweep('Stone', r, [(.03, y0), (.03, ob - .17), (.08, ob - .15), (.08, ob - .03), (.05, ob)], closed=True, smooth=False, uvy=True, age=.6, ash=1)
        g.poly('Stone', [(x, ob, z) for x, z in r], n=(0, 1, 0), age=.7, ash=0)
        g.kol(r, y0, ob)
    w = Wand([(XW - .05, n), (XW - .05, s)])
    w = w if w.xz(1, 1)[0] < w.xz(1, 0)[0] else Wand([w.xz(w.L), w.xz(0)])
    g.panel(w, 0, w.L, y0, deck(XW) - .02, [], 0, 'Stone', age=.7, ash=1)
    for a, b in ((XW, (XW + XE) / 2), ((XW + XE) / 2, XE)):
        q = umlauf([(a, sued(XW)), (b, sued(XW)), (b, nord(XW)), (a, nord(XW))])
        V = [(x, deck(x), z) for x, z in q]
        g.poly('Platten', V, n=(0, 1, 0), age=.45, ash=1)
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3], V[0], V[2], V[1], V[0], V[3], V[2]]


def bau():
    g = Geo()
    P = lambda z, d=0.0: (fuss(z) + d, z)
    # Mauerfuß jeweils von Norden nach Süden: Außenseite zum Wasser. Hinter der Terrasse wird die Mauer niedrig
    # Die Enden an den Höhensprüngen sind sichtbar und deshalb geschlossen
    mauer(g, [P(172.0), P(ENDE - .1)], NORDMAUER, hinten=True, caps=True)
    mauer(g, [(63.6, ENDE), P(ENDE), P(114.6)], TERRASSE, caps=True)
    mauer(g, [P(114.6), P(TOR[1]), (GAL, TOR[1])], ABSATZ, caps=True)
    mauer(g, [P(TOR[1] + .3), P(TOR[0] - .3)], PODEST_Y)
    mauer(g, [(GAL, TOR[0]), P(TOR[0]), P(-16.0), (GAL, -16.3)], ABSATZ)
    # Absatz unter den Fenstern und Podest vor dem Tor
    kante = -.62
    # Der Absatz reicht 60 cm in die Galerie hinein: Zwischen ihren Pilastern liegt die Wand zurück, dort bliebe sonst ein Spalt
    innen = GAL - .6
    platte(g, [(innen, TOR[1] + .45), P(TOR[1] + .45, kante), P(114.6, kante), (innen, 114.6)], ABSATZ - .008, age=.6, ash=1)
    # Terrasse: die Platten reichen bis über den Rand des Geländeaushubs, dort schließt der Boden der Karte in gleicher Höhe an
    platte(g, [P(114.6, -3.6), P(114.6, kante), P(ENDE - .5, kante), P(ENDE - .5, -3.6)], TERRASSE - .008, age=.6, ash=1)
    eisengitter(g, [P(114.9, -.36), P(ENDE - .95, -.36)], TERRASSE)
    eisengitter(g, [(fuss(ENDE) - .95, ENDE - .38), (64.2, ENDE - .38)], TERRASSE)
    # Rasen hinter der niedrigen Mauer: deckt denselben Aushub und steigt zum Wall hin an
    for a, b, ya, yb in ((-.70, -2.15, NORDMAUER - .02, NORDMAUER + .02), (-2.15, -3.4, NORDMAUER + .02, .92)):
        q = [(*P(172.0, b), yb), (*P(172.0, a), ya), (*P(ENDE + .2, a), ya), (*P(ENDE + .2, b), yb)]
        V = [(x, y, z) for x, z, y in q]
        g.poly('Rasengrund', V, n=(0, 1, 0), age=.4, ash=0)
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3], V[0], V[2], V[1], V[0], V[3], V[2]]
    platte(g, [(innen, TOR[0] - .45), P(TOR[0] - .45, kante), P(-15.6, kante), (innen, -15.6)], ABSATZ - .008, age=.6, ash=1)
    platte(g, [(71.9, TOR[0] - .4), P(TOR[0] - .4, -.35), P(TOR[1] + .4, -.35), (71.9, TOR[1] + .4)], PODEST_Y - .004, ko=PODEST_Y, age=.5, ash=1)
    # Physik des Plattenbodens in der Durchfahrt, vom Podest bis zum Hof, dort läuft er auf 30 cm Länge auf den Splitt aus.
    # Das Gelände liegt vier Zentimeter tiefer, ohne diese Fläche stände man im Boden
    B = .018
    g.boden(umlauf([(63.25, 46.3), (72.0, 46.3), (72.0, 50.1), (63.25, 50.1)]), B)
    V = [(63.25, B, 46.3), (63.25, B, 50.1), (62.95, -.02, 50.1), (62.95, -.02, 46.3)]
    g.col += [V[0], V[1], V[2], V[0], V[2], V[3], V[0], V[2], V[1], V[0], V[3], V[2]]
    # Wasserspeier unter der Deckplatte
    for z in np.concatenate([np.arange(60.2, 126, 9.42), np.arange(-11.5, 40, 9.42)]):
        x = fuss(z) - .36
        r = [(x + .02, z - .13), (x + .72, z - .10), (x + .72, z + .10), (x + .02, z + .13)]
        g.sweep('Stone', umlauf(r), [(-.03, 1.98), (0, 2.02), (0, 2.16), (-.03, 2.20)], closed=True, age=.75, ash=0)
        g.poly('Stone', [(a, 2.20, b) for a, b in umlauf(r)], n=(0, 1, 0), age=.8, ash=0)
        g.poly('Stone', [(a, 1.98, b) for a, b in umlauf(r)], n=(0, -1, 0), age=.8, ash=0)
    # Laternen auf den Ecken des Absatzes über dem Tor und auf der Nordecke der Terrasse
    for z, ABS in ((TOR[0] - .75, ABSATZ), (TOR[1] + .75, ABSATZ), (ENDE - .55, TERRASSE)):
        x = fuss(z) - (1.0 if ABS == ABSATZ else .55)
        r = umlauf([(x - .27, z - .27), (x + .27, z - .27), (x + .27, z + .27), (x - .27, z + .27)])
        g.sweep('Stone', r, [(.05, ABS - .02), (.05, ABS + .10), (0, ABS + .14), (0, ABS + .52), (.05, ABS + .56), (.05, ABS + .64), (-.27, ABS + .66)], closed=True, age=.5, ash=0)
        prachtlaterne(g, x, ABS + .66, z, 0.0)
        g.kol(r, ABS - .1, ABS + 1.6)
    # Geländer an den freien Podestkanten neben der Brücke
    for a, b in ((TOR[0] + .1, sued(XA) - .1), (nord(XA) + .1, TOR[1] - .1)):
        L = [(fuss(z) - .55, z) for z in np.linspace(a, b, 4)]
        for x, z in L:
            pfahl(g, x, z, .12, .12, PODEST_Y - .05, PODEST_Y + 1.02, age=.5)
        for y, br, h in ((1.10, .17, .09), (.62, .07, .12)):
            holz(g, [(x, PODEST_Y + y, z) for x, z in L], br, h, age=.5)
        wand_kol(g, L, PODEST_Y - .2, PODEST_Y + 1.1)
    torgitter(g)
    bruecke(g)
    widerlager(g)
    # Südende des Grabens: niedrige Ufermauer, dahinter steigt die Wiese an
    g.sweep('Stone', [(78.2, -14.85), (100.7, -14.35)], [(.16, GRUND), (.16, WASSER + .15), (.04, WASSER + .18), (0, -2.62), (.05, -2.60), (.05, -2.46), (-.60, -2.42), (-.62, -3.2)], smooth=False, uvy=True, age=.7, ash=1)
    # Steinfuß der Böschung gegenüber
    ufer = [(100.9, -5.9), (98.5, 29.5), (98.9, 49.4), (95.7, 215.2)]
    prof = [(.12, GRUND), (.08, WASSER + .22), (.02, WASSER + .27), (-.72, WASSER + .60), (-.80, WASSER + .2)]
    g.sweep('Stone', [ufer[0], ufer[1], ufer[2], (97.0, 148.0)], prof, smooth=False, age=.55, ash=0)
    return g
