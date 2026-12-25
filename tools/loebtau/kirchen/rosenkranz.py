"""Kapelle Rosenkranzkönigin (Kesselsdorfer Straße 90a): dreigeschossiges Hinterhaus mit geknicktem Ziegeldach und sechs flachen Gauben.

Rahmen: x entlang des Firsts nach Osten, z nach Süden, y über 24,2 (Hof). Grundriss aus dem Stadtmodell. Das Stadtmodell setzt die Traufe zu hoch an,
maßgeblich ist DOM1: Traufe 9,7, Knick 13,0, First 14,25, Gaubendächer 12,75.
Aus den städtischen Luftbildern 2003 bis 2021, in denen die Wände schräg zu sehen sind: sechs Achsen von 2,0 m Breite im Abstand von 2,89 m auf Nord-
und Südseite, untere und mittlere Fensterreihe nach Höhe, zwei schmale Fenster je Geschoss im Treppenhaus, fensterloser Ostgiebel, fensterlose
Westwand, Lage und Größe der Gauben, Dachfenster, Schornstein, Vordach am Treppenhaus.
Annahme: Höhe der dritten Fensterreihe (die Traufe verdeckt sie zur Hälfte), Teilung der Fenster, Fenster in den Gaubenfronten, Tür unter dem Vordach.
"""
from putzbau import *

INFO = {"file": "rosenkranz.glb", "x": -3059.04, "z": 784.90, "y": 24.2, "yaw": 8.297, "teilhoehe": 40.0, "zelle": 40.0, "boden": -.5, "glied": .08,
        "notes": "Kapelle Rosenkranzkönigin: cremefarbener Putzbau, geknicktes Satteldach mit Walm im Westen, sechs flache Gauben"}
XW, XO, Z, XT, ZT, UK = -11.31, 11.31, 5.53, -7.86, 6.55, -1.3
TR, KD, KN, FI = 10.0, 2.97, 12.97, 14.25                     # Dach über der Wandflucht, Knick (Abstand und Höhe), First
E_ = .31                                                      # Dachüberstand
ACHSEN = [8.76 - 2.89 * i for i in range(6)]
REIHEN = [(.75, 2.25), (3.70, 5.80), (7.55, 9.15)]
GAUBEN = [(-6.30, 3.45, 3), (.20, 4.10, 4), (8.10, 3.40, 3)]
PU = 'PutzCremeRk'
K = dict(ash=1, age=.35)


def dachhoehe(d):
    """Höhe der Dachfläche im Abstand d von der Wandflucht"""
    return TR + d if d < KD else KN + (d - KD) * .5


def laengswand(g, q, umriss=False):
    """q = 1 Südseite, -1 Nordseite; umriss: Fenster nur als dunkle Flächen"""
    a, b = (XT, XO) if q > 0 else (XW, XO)
    w = Wand([(a, Z), (b, Z)] if q > 0 else [(b, -Z), (a, -Z)])
    s = (lambda x: x - a) if q > 0 else (lambda x: b - x)
    ops = []
    if umriss:
        for x in ACHSEN:
            for y0, y1 in REIHEN:
                g.rect(w, s(x) - 1, s(x) + 1, y0, y1, .03, GL, ash=0, age=.3)
        g.rect(w, 0, w.L, UK, TR - .1, 0, PU, **K)
        return
    if not lmlib.FLACH:
        for x in ACHSEN:
            for y0, y1 in REIHEN:
                ops.append(fenster(g, w, s(x), y0, y1, 2.0, PU, cols=3, rows=2 if y1 - y0 > 1.8 else 1, dep=.14, bar=.06, rahmen=.07))
        if q < 0:
            for x in (-8.41, -9.60):                          # Treppenhaus
                for y0 in (1.60, 4.10, 7.65):
                    ops.append(fenster(g, w, s(x), y0, y0 + .95, .56, PU, cols=1, rows=1, dep=.12))
    g.panel(w, 0, w.L, UK, TR - .1, ops, 0, PU, **K)
    if not lmlib.FLACH:
        rinne(g, w.xz(0 if q > 0 else -.1, E_), w.xz(w.L + .1 if q > 0 else w.L + E_, E_), TR - E_ + .01)
        for x in ((XT + .16, 10.15) if q > 0 else (-7.74, 10.10)):
            fallrohr(g, w, s(x), TR - E_, UK + 1.2, .09, E_ + .07)


def waende(g, umriss=False):
    laengswand(g, 1, umriss)
    laengswand(g, -1, umriss)
    o = Wand([(XO, Z), (XO, -Z)])                             # Ostgiebel, geschlossen
    giebelwand(g, o, [(0, TR), (KD, KN), (Z, FI), (2 * Z - KD, KN), (2 * Z, TR)], UK, (), 0, PU, **K)
    v = Wand([(XW, -Z), (XW, ZT)])
    g.rect(v, 0, v.L, UK, TR - .1, 0, PU, **K)
    t = Wand([(XT, ZT), (XT, Z)])
    g.rect(t, 0, t.L, UK, TR - .1, 0, PU, **K)
    m = (XT - XW) / 2                                         # Treppenhaus: Südgiebel mit Tür unter dem Vordach
    w = Wand([(XW, ZT), (XT, ZT)])
    ops = []
    if not (lmlib.GROB or umriss):
        o = Op(1.56, 1.35, 0, 2.30)
        ops = [o]
        g.sweep(PU, o.contour(), [(0, 0), (0, -.22)], w=w, plane='v', ash=0, age=.5)
        g.rect(w, o.a, o.b, 0, 2.30, -.18, 'TuerGrauHell', ash=0, age=.4)
        g.box(w, o.c - .02, o.c + .02, .02, 2.28, -.18, -.16, 'EisenGrau', faces='flr', ash=0, age=.4)
        g.box(w, o.c + .07, o.c + .10, .95, 1.25, -.17, -.12, 'EisenGrau', faces='flrtb', ash=0, age=.4)
        g.box(w, o.a - .2, o.b + .2, UK, 0, -.22, .35, 'Beton', faces='flrt', ash=0, age=.5)
    giebelwand(g, w, [(0, TR), (m, TR + m), (w.L, TR)], UK, ops, 0, PU, **K)
    g.box(w, .47, 2.65, 3.10, 3.30, 0, 1.02, 'BlechGaube', faces='flrtb', ash=0, age=.4)


def dachflaechen(g, voll=True):
    ZG = 'ZiegelLoebtau'
    r, xo = E_, XO + .12
    ye, xk, zk, xf = TR - r, XW + KD, Z - KD, XW + KD + (FI - KN) * 2
    m = (XT - XW) / 2
    xm, ym, zm, zs = XW + m, TR + m, Z - m, ZT + .12
    F_ = [[(XT + r, ye, Z + r), (xo, ye, Z + r), (xo, KN, zk), (xk, KN, zk), (xm, ym, zm)],                         # Süden unten
          [(xk, KN, zk), (xo, KN, zk), (xo, FI, 0), (xf, FI, 0)],
          [(xo, ye, -Z - r), (XW - r, ye, -Z - r), (xk, KN, -zk), (xo, KN, -zk)],                                  # Norden
          [(xo, KN, -zk), (xk, KN, -zk), (xf, FI, 0), (xo, FI, 0)],
          [(XW - r, ye, -Z - r), (XW - r, ye, zs), (xm, ym, zs), (xm, ym, zm), (xk, KN, zk), (xk, KN, -zk)],        # Westen mit Treppenhaus
          [(xk, KN, -zk), (xk, KN, zk), (xf, FI, 0)],
          [(xm, ym, zm), (xm, ym, zs), (XT + r, ye, zs), (XT + r, ye, Z + r)]]                                     # Ostseite des Treppenhauses
    for P in F_:
        g.dach(ZG, P, ash=1, age=.35)
    if not voll:
        return
    k = dict(ash=0, age=.45)
    # Untersicht an Traufen und Ortgängen
    U = [[(XT, Z), (xo, Z), (xo, Z + r), (XT, Z + r)], [(XW - r, -Z - r), (xo, -Z - r), (xo, -Z), (XW - r, -Z)], [(XW - r, -Z), (XW, -Z), (XW, zs), (XW - r, zs)], [(XT, Z), (XT + r, Z), (XT + r, zs), (XT, zs)]]
    for P in U:
        g.poly(PU, [(x, ye - .10, z) for x, z in P], n=(0, -1, 0), ash=0, age=.6)
    for a, b in (((XT + r, Z + r), (xo, Z + r)), ((xo, -Z - r), (XW - r, -Z - r)), ((XW - r, -Z - r), (XW - r, zs)), ((XT + r, zs), (XT + r, Z + r))):
        w = Wand([a, b])
        g.rect(w, 0, w.L, ye - .10, ye + .02, 0, 'KappeHell', **k)
    for P, n in (([(xo, ye, Z + r), (xo, KN, zk), (xo, FI, 0), (xo, KN, -zk), (xo, ye, -Z - r)], (1, 0, 0)), ([(XW - r, ye, zs), (xm, ym, zs), (XT + r, ye, zs)], (0, 0, 1))):
        for a, b in zip(P, P[1:]):                            # Stirn und Untersicht am Ortgang
            g.poly('KappeHell', [a, b, (b[0], b[1] - .16, b[2]), (a[0], a[1] - .16, a[2])], n=n, **k)
            v = (-.14, 0, 0) if n[0] else (0, 0, -.14)
            g.poly(PU, [(a[0], a[1] - .16, a[2]), (b[0], b[1] - .16, b[2]), (b[0] + v[0], b[1] - .16, b[2] + v[2]), (a[0] + v[0], a[1] - .16, a[2] + v[2])], n=(0, -1, 0), **k)
    if lmlib.GROB:
        return
    g.tube(ZG, [(xf, FI + .02, 0), (xo, FI + .02, 0)], .10, 6, **k)
    for L in ([(XW - r, ye, -Z - r), (xk, KN, -zk), (xf, FI, 0)], [(xm, ym, zm), (xk, KN, zk), (xf, FI, 0)], [(xm, ym, zs), (xm, ym, zm)]):
        g.tube(ZG, L, .085, 5, **k)


def gauben(g, umriss=False):
    BL = 'BlechGaube'
    for q in (1, -1):
        d0 = .50
        w = Wand([(XW, q * (Z - d0)), (XO, q * (Z - d0))] if q > 0 else [(XO, -Z + d0), (XW, -Z + d0)])
        for x, br, n in GAUBEN:
            s = x - XW if q > 0 else XO - x
            if lmlib.FLACH or umriss:
                a, b = s - br / 2, s + br / 2
                g.box(w, a, b, 10.4, 12.72, -2.5, 0, BL, faces='flrt', ash=0, age=.35)
                continue
            flachgaube(g, w, s, 10.55, 12.62, br, 2.6, n, putz=BL, fb=.92, fh=1.25, dach=BL, ueber=.10)


def dachfenster(g, x, z, n, t):
    """liegendes Dachfenster; n = Dachnormale, t = Richtung den Hang hinauf (beide Einheitsvektoren)"""
    n, t = np.array(n, float), np.array(t, float)
    q = np.cross(t, n)
    c = np.array([x, 0, z])
    d = Z - abs(z) if n[2] else x - XW
    c[1] = dachhoehe(d)
    for a, b, h, mat in ((.44, .54, .07, 'BlechDunkel'), (.36, .46, .085, 'GlasHaus')):
        P = [c + q * i * a + t * j * b + n * h for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g.poly(mat, [tuple(p) for p in P], n=tuple(n), ash=0, age=.3)
        if mat == 'BlechDunkel':
            for i in range(4):
                A, B = P[i], P[(i + 1) % 4]
                m = (A + B) / 2 - c - n * h
                g.poly(mat, [tuple(A), tuple(B), tuple(B - n * h), tuple(A - n * h)], n=tuple(m / np.linalg.norm(m)), ash=0, age=.4)


def bau():
    g = Geo()
    waende(g)
    dachflaechen(g)
    gauben(g)
    r = math.sqrt(.5)
    if not lmlib.GROB:
        for q in (1, -1):
            for x in (-2.55, 4.80):
                dachfenster(g, x, q * (Z - 1.75), (0, r, q * r), (0, r, -q * r))
        dachfenster(g, XW + 1.8, .4, (-r, r, 0), (r, r, 0))
        g.kol([(XW, Z), (XO, Z), (XO, -Z), (XW, -Z)], UK, TR)
        g.kol([(XW, ZT), (XT, ZT), (XT, Z), (XW, Z)], UK, TR)
    schlot(g)
    return g


def schlot(g, umriss=False):
    c = (-7.98, -.60)
    for w in seiten(quadrat(*c, .50)):
        g.rect(w, 0, w.L, 12.6, 14.95, 0, 'PutzGrauHell', ash=0, age=.5)
    if lmlib.FLACH or umriss:
        return
    g.sweep('KappeHell', quadrat(*c, .50), [(0, 14.92), (.08, 14.94), (.08, 15.04), (-.25, 15.06), (-.25, 14.80)], closed=True, ash=0, age=.5)
    g.poly('Dunkel', [(x, 14.82, z) for x, z in quadrat(*c, .27)], n=(0, 1, 0), ash=0, age=.5)


def umriss():
    g = Geo()
    waende(g, True)
    dachflaechen(g, False)
    gauben(g, True)
    schlot(g, True)
    return g
