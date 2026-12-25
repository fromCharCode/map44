"""Neues Rathaus, Ostflügel mit Goldener Pforte zum Rathausplatz (1905 bis 1910 von Karl Roth, nach 1945 von Emil Leibold neu gefasst).

Zwölf Achsen zu 4,50 m. a läuft an der Front von Süden nach Norden, d nach außen, y Meter über der Spielnull.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from akademielib import schrift
from rathauslib import *
from rathauslib import _r
from rathaushof import osthof, osthof_kollision

INFO = {"file": "rathaus_ost.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 45.0, "zelle": 24.0, "boden": 1.5,
        "notes": "Neues Rathaus, Ostflügel: Grundriss LoD2, Achsen und Höhen aus Fotos."}
O = W_((767.7, 324.4), (795.9, 275.8))
SG, NG = W_((750.0, 314.1), (767.7, 324.4)), W_((795.9, 275.8), (777.5, 265.6))       # Süd- und Nordseite
AX = [3.345 + 4.5 * i for i in range(12)]
Y0, YB, BR = 2.20, 4.87, 3.16                                                          # Podest, Bogenmitte, Bogenbreite
TIEF, HINTEN = 1.25, 4.05                                                              # Pfeilertiefe, Rückwand der Arkade
YT, YF = 24.0, 37.96                                                                   # Traufe, First
NEIG = (YF - YT) / 10.95
KO = dict(age=.34, ash=1.0)
SH = 'SteinHell'
ANSICHTEN = {
    'front': ((845, 3.4, 325), (782, 12, 300), 52, (110, 40)), 'pforte': ((806, 3.1, 312.5), (782, 5.2, 299), 62, (120, 42)), 'tor': ((789.5, 3.7, 304.0), (781, 4.6, 299.5), 62, (120, 42)),
    'felder': ((800, 9, 312), (784, 14, 303), 56, (130, 42)), 'ecke_s': ((782, 3, 346), (768, 10, 322), 66, (170, 42)), 'arkade': ((770.2, 3.8, 317.6), (787.5, 4.6, 286.5), 74, (120, 38)),
    'luft': ((846, 56, 330), (778, 16, 296), 44, (130, 42)), 'hof': ((752, 14, 262), (764, 12, 296), 66, (230, 42)), 'ecke_n': ((822, 3, 262), (795, 11, 277), 62, (70, 42)), 'schild': ((788, 5.6, 305), (781, 7.5, 300.5), 50, (130, 45)),
}


def pf(i):
    """Mitte des Pfeilers rechts von Achse i (von 0)"""
    return AX[i] + 2.25


# ---------------------------------------------------------------- Erdgeschoss
def arkade(g):
    ops = [Op(s, BR, Y0, YB, 'arch') for s in AX]
    for o in ops:
        laibung(g, O, o, TIEF, age=.42)
        archivolte(g, O, o, ra=.38, vor=.035, alt=.30)
    # erstes Obergeschoss: Kastenfenster in der Mitte, seitlich schmale Schlitze
    for i, s in enumerate(AX):
        raum = (0, 0, 1, 1, 0, 0)[i % 6]
        erker(g, O, s, 2.02, 1.56, 8.08, 10.63, 8.30, 10.38, 0, .30, cols=1, dep=.26, raum=raum, haube_=.09)
        ops.append(Op(s, 1.80, 8.2, 10.5))
        for q in (-1, 1):
            c = s + q * 1.37
            ops.append(rf(g, O, c, .67, 8.45, 10.45, ra=0, dep=.30, cols=1, rows=1, alt=.35, bank=0, raum=raum))
            g.box(O, c - .335, c + .335, 8.40, 8.46, 0, .055, 'KupferGruen', age=.4, ash=0)
    lochwand(g, O, 0, O.L, Y0 - .9, 10.92, ops, age=.34, ash=1.0)
    # Granitstreifen und Kämpfer laufen um die Pfeiler in die Laibung
    kanten = [0.0] + [e for s in AX for e in (s - BR / 2, s + BR / 2)] + [O.L]
    for j in range(0, len(kanten), 2):
        a, b = kanten[j], kanten[j + 1]
        li, re = j > 0, j + 2 < len(kanten)
        pfeilerband(g, O, a, b, TIEF, [(.045, Y0 - .9), (.045, Y0 + .20), (.035, Y0 + .22), (0, Y0 + .22)], 'Granit', li, re, **N0)
        pfeilerband(g, O, a, b, TIEF, [(0, 4.73), (.04, 4.73), (.05, 4.76), (.05, 4.90), (.075, 4.93), (.075, 5.04), (0, 5.07)], 'Stone', li, re, **KM)
    # Schlusssteine nur über der Pforte
    for i in (4, 5, 6, 7):
        schlussstein(g, O, AX[i], 6.42, 7.13, .98, .60, .16, alt=.75 if i in (4, 6) else .22, mat='Stone' if i != 7 else 'SteinOcker')
        schlussstein(g, O, AX[i], 6.42, 7.13, .66, .42, .22, alt=.75 if i in (4, 6) else .22, mat='Stone' if i != 7 else 'SteinOcker')
    voll(g, O, AX[4], 6.80, .115, .215, 'Milchglas', 14, .02)
    # Wappensteine der Partnerstädte unter Blechabdeckungen
    for k in range(7):
        s = pf(3 + k)
        x, z = O.xz(s, 0)
        g.fig('rh_schild%d' % (k + 1), x, 7.525, z, O.yaw(s), 1.0, 'Stone')
        for q in (-1, 1):
            g.dach('BlechDunkel', [_r(O, s, 8.115, .34), _r(O, s + q * .83, 8.085, .34), _r(O, s + q * .83, 8.15, 0), _r(O, s, 8.21, 0)][::q], age=.3, ash=0)
        g.box(O, s - .83, s + .83, 8.05, 8.10, 0, .34, 'BlechDunkel', faces='flrb', **KW)


def laubengang(g):
    """offene Bögen links und rechts der Pforte: Kreuzgewölbe, Rückwand, Endbögen, Laternen"""
    for a, b, grp in ((0.0, pf(3), (0, 1, 2, 3)), (pf(7), O.L, (8, 9, 10, 11))):
        for i in grp:
            kreuzgewoelbe(g, O, AX[i], 4.5, -TIEF, -HINTEN, 4.95, 1.62)
        w = V_(O, a, b, -HINTEN)
        ops = []
        for i in grp:
            s = AX[i] - a
            if i in (1, 10):
                o = Op(s, 1.7, Y0, 3.9, 'arch')
                g.fenster(w, o, .35, frame=[(.28, 0), (.28, .06), (.05, .06), (0, .02)], glas='GlasHaus', cols=2, rows=3, holz='Rahmen', bar=.05, age=.4, ash=0)
                ops.append(o)
            else:
                ops.append(rf(g, w, s, 1.15, 3.1, 4.9, ra=.16, vor=.04, cols=2, rows=2, holz='Rahmen', alt=.4, raum=2))
        lochwand(g, w, 0, w.L, Y0 - .1, 6.7, ops, age=.40, ash=1.0)
        # Innenseiten der Pfeiler und Wand über den Bögen
        v = Wand([O.xz(b, -TIEF), O.xz(a, -TIEF)])
        lochwand(g, v, 0, v.L, Y0 - .1, 6.7, [Op(b - AX[i], BR, Y0 - .1, YB, 'arch') for i in grp], age=.42, ash=1.0)
        for i in grp:
            for q in (-1, 1):                                                       # Vorlagen und Gurtbögen zwischen den Jochen
                s = AX[i] + q * 2.25
                if a + .3 < s < b - .3 and q > 0:
                    r = (HINTEN - TIEF) / 2
                    P = [(s - .22, 0), (s + .22, 0)]
                    th = np.linspace(0, math.pi, 13)
                    for e, yy in ((-TIEF - .10, 0), (-HINTEN + .10, 0)):
                        g.box(O, s - .24, s + .24, Y0, 4.95, *((e - .0, -TIEF) if e > -2 else (-HINTEN, e)), 'Stone', faces='flr', **KM)
                    m = (-TIEF - HINTEN) / 2
                    A = [(_r(O, s - .24, 4.95 + 1.62 * math.sin(t), m + (r - .10) * math.cos(t)), _r(O, s + .24, 4.95 + 1.62 * math.sin(t), m + (r - .10) * math.cos(t))) for t in th]
                    N = [[(-O.n[0][0] * math.cos(t), -math.sin(t), -O.n[0][1] * math.cos(t))] * 2 for t in th]
                    g.grid('Stone', np.array(A), np.array(N), np.stack(np.meshgrid(th * r, [0, .48], indexing='ij'), -1), **KM)
            # Hängelaterne im Joch
            laterne(g, AX[i], -(TIEF + HINTEN) / 2, 5.0, 'Eisen')
    # Endbögen in der Süd- und Nordseite
    for w, s in ((SG, SG.L - (TIEF + HINTEN) / 2), (NG, (TIEF + HINTEN) / 2)):
        o = Op(s, HINTEN - TIEF - .30, Y0, 4.95, 'arch')
        laibung(g, w, o, 1.1, age=.42)
        archivolte(g, w, o, ra=.36, vor=.035, alt=.32)
        w.bogen_ = o
    # Fußboden
    for a, b in ((0.0, pf(3)), (pf(7), O.L)):
        g.poly('Platten', [_r(O, a, Y0 + .005, 0), _r(O, b, Y0 + .005, 0), _r(O, b, Y0 + .005, -HINTEN), _r(O, a, Y0 + .005, -HINTEN)], n=(0, 1, 0), age=.35, ash=1.0)


def laterne(g, s, d, y, mat='Gold', h=.62, haengt=1.1):
    """sechseckige Laterne an einer Stange"""
    x, z = O.xz(s, d)
    g.lathe(mat, (x, z), [(0, y - .16), (.05, y - .13), (.03, y - .05), (.145, y), (.155, y + .03), (.13, y + .035)], 6, **N0)
    g.lathe('Milchglas', (x, z), [(.115, y + .03), (.165, y + h - .10)], 6, **N0)
    g.lathe(mat, (x, z), [(.20, y + h - .12), (.21, y + h - .08), (.10, y + h + .04), (.045, y + h + .10), (.02, y + h + .13)], 6, **N0)
    for i in range(6):
        a = math.pi / 3 * i
        c, e = math.cos(a), math.sin(a)
        g.tube(mat, [(x + .12 * c, y + .03, z + .12 * e), (x + .172 * c, y + h - .10, z + .172 * e)], .011, 4, **N0)
    g.tube(mat, [(x, y + h + .1, z), (x, y + h + haengt, z)], .014, 4, **N0)


# ---------------------------------------------------------------- Goldene Pforte
def tor(g, s):
    d, r = -.95, BR / 2
    yr = 4.55
    o = Op(s, BR, Y0, YB, 'arch')
    F = dict(age=0, ash=0)
    im = lambda x, y: abs(x - s) < r - .16 and (y < YB or math.hypot(x - s, y - YB) < r - .16)
    # Bogenfeld: Rahmen auf dem Umriss, Schneckengitter
    g.sweep('Gold', [(s - r, yr)] + [(s - r * math.cos(t), YB + r * math.sin(t)) for t in np.linspace(0, math.pi, 21)] + [(s + r, yr)], [(0, d + .035), (-.06, d + .035), (-.06, d - .03), (0, d - .03)], w=O, plane='v', **F)
    spiralfeld(g, O, s - r + .06, s + r - .06, yr + .12, YB + r - .04, d, im)
    g.box(O, s - r, s + r, yr - .05, yr + .10, d - .05, d + .06, 'Gold', faces='flrtb', **F)
    g.box(O, s - r, s + r, yr + .10, yr + .125, d - .06, d + .085, 'Gold', faces='flrtb', **F)
    # Flügel und schmale Seitenfelder: s-Grenzen
    X = [s - r + .03, s - r + .39, s, s + r - .39, s + r - .03]
    unten, oben = 3.32, 4.13
    for a, b in zip(X[:-1], X[1:]):
        for x0, x1 in ((a, a + .055), (b - .055, b)):
            g.box(O, x0, x1, Y0 + .03, yr - .05, d - .025, d + .03, 'Gold', faces='flr', **F)
        for y0, y1 in ((Y0 + .03, Y0 + .11), (unten - .035, unten + .035), (oben - .03, oben + .03), (yr - .12, yr - .05)):
            g.box(O, a + .05, b - .05, y0, y1, d - .02, d + .025, 'Gold', faces='ftb', **F)
        spiralfeld(g, O, a + .055, b - .055, Y0 + .11, unten - .035, d)
        spiralfeld(g, O, a + .055, b - .055, oben + .03, yr - .12, d, raster=.185)
        n = max(2, int(round((b - a) / .135)))
        for i in range(1, n):
            x = a + (b - a) * i / n
            x0, z0 = O.xz(x, d)
            g.tube('Gold', [(x0, unten, z0), (x0, oben, z0)], .013, 5, **F)
        vor, g.grp = g.grp, 'nah'
        for i in range(1, n):                                                       # Bunde an den Stäben
            x = a + (b - a) * i / n
            for y in (unten + .12, (unten + oben) / 2, oben - .12):
                g.lathe('Gold', O.xz(x, d), [(.013, y - .03), (.026, y), (.013, y + .03)], 6, **F)
        g.grp = vor
    g.box(O, s - .035, s + .035, Y0 + .03, yr - .05, d - .03, d + .05, 'Gold', faces='flr', **F)
    for q in (-.12, .12):
        g.scheibe(O, s + q, 3.34, [(.055, d + .03), (.05, d + .05), (0, d + .055)], 10, 'Messing', **N0)
        g.tube('Messing', [_r(O, s + q, 3.34, d + .05), _r(O, s + q, 3.34, d + .10), _r(O, s + q * 1.9, 3.34, d + .10)], .012, 5, **N0)
    laterne(g, s, d + .30, 5.18, 'Gold', .66, .32)
    x, z = O.xz(s, d + .30)
    g.tube('Gold', [(x, 6.16, z), _r(O, s, 6.16, d)], .016, 5, **F)


def halle(g):
    """Eingangshalle hinter der Pforte"""
    a, b, t = pf(3) + .02, pf(7) - .02, -9.6
    w = V_(O, a, b, t)
    ops = []
    for i in (4, 5, 6, 7):
        s = AX[i] - a
        o = Op(s, 2.2, Y0, 4.4, 'arch')
        g.fenster(w, o, .30, frame=[(.26, 0), (.26, .07), (.05, .07), (0, .02)], glas='GlasHaus', cols=2, rows=3, holz='Messing', bar=.05, mat=SH, age=.2, ash=0)
        ops.append(o)
    lochwand(g, w, 0, w.L, Y0, 7.2, ops, mat='PutzCreme', age=.25, ash=0)
    v = Wand([O.xz(b, -TIEF), O.xz(a, -TIEF)])
    lochwand(g, v, 0, v.L, Y0, 7.2, [Op(b - AX[i], BR, Y0, YB, 'arch') for i in (4, 5, 6, 7)], mat='PutzCreme', age=.25, ash=0)
    for p, q in ((O.xz(a, t), O.xz(a, 0)), (O.xz(b, 0), O.xz(b, t))):                # Querwände, von innen und zur Arkade hin sichtbar
        g.rect(Wand([q, p]), 0, 9.6, Y0, 7.2, 0, 'PutzCreme', age=.25, ash=0)
        g.rect(Wand([p, q]), 0, 9.6, Y0, 7.2, .02, 'Stone', age=.40, ash=1.0)
    g.poly('PutzCreme', [_r(O, a, 6.75, 0), _r(O, b, 6.75, 0), _r(O, b, 6.75, t), _r(O, a, 6.75, t)], n=(0, -1, 0), age=.15, ash=0)
    g.poly('Platten', [_r(O, a, Y0 + .005, 0), _r(O, b, Y0 + .005, 0), _r(O, b, Y0 + .005, t), _r(O, a, Y0 + .005, t)], n=(0, 1, 0), age=.25, ash=1.0)
    for i in (4, 5, 6):
        for d in (-4.0, -7.2):
            x, z = O.xz(pf(i), d)
            g.lathe('Granit', (x, z), [(.42, Y0), (.42, Y0 + .16), (.33, Y0 + .22), (.30, Y0 + 2), (.28, 5.9), (.36, 6.0), (.46, 6.25), (.46, 6.5)], 16, **N0)
            g.box(O, pf(i) - .5, pf(i) + .5, 6.5, 6.76, d - .5, d + .5, SH, faces='flr', **KW)
    for i in (4, 5, 6, 7):
        for d in (-2.6, -5.6, -8.4):
            x, z = O.xz(AX[i], d)
            g.lathe('Milchglas', (x, z), [(0, 5.95), (.20, 6.0), (.24, 6.12), (.10, 6.22)], 12, **N0)
            g.tube('Messing', [(x, 6.2, z), (x, 6.75, z)], .016, 4, **N0)


# ---------------------------------------------------------------- Vorplatz
S0, S1, DW, YM = 14.4, 41.8, 4.75, 1.40                                                 # Freitreppe von S0 bis S1, Podestmauer bei DW
RAMPE = (5.0, -7.5, 1.70)                                                              # Rampe steigt nach Süden auf Podesthöhe


def _ebene(g, a0, a1, d0, d1, y=Y0, mat='Platten', y2=None):
    """waagerechte oder längs geneigte Fläche im Raster der Front; y gilt bei a0, y2 bei a1"""
    y2 = y if y2 is None else y2
    g.dach(mat, [_r(O, a0, y, d0), _r(O, a0, y, d1), _r(O, a1, y2, d1), _r(O, a1, y2, d0)], age=.40, ash=1.0)


def gelaender(g, P, h=.66, y=.12, stab=.115, mat='Eisen'):
    """dunkles Stabgeländer auf der Mauerkrone: P = [(a, d, Höhe)]"""
    for (a0, d0, y0), (a1, d1, y1) in zip(P[:-1], P[1:]):
        L = math.hypot(a1 - a0, d1 - d0)
        for e, r in ((y + .06, .013), (y + h, .022)):
            g.tube(mat, [_r(O, a0, y0 + e, d0), _r(O, a1, y1 + e, d1)], r, 5, **N0)
        n = max(1, int(L / 1.9))
        for i in range(n + 1):
            u = i / n
            p = (a0 + (a1 - a0) * u, y0 + (y1 - y0) * u, d0 + (d1 - d0) * u)
            g.tube(mat, [_r(O, p[0], p[1] + y - .02, p[2]), _r(O, p[0], p[1] + y + h, p[2])], .020, 5, **N0)
        vor, g.grp = g.grp, 'nah'
        m = int(L / stab)
        for i in range(m):
            u = (i + .5) / m
            p = (a0 + (a1 - a0) * u, y0 + (y1 - y0) * u, d0 + (d1 - d0) * u)
            g.tube(mat, [_r(O, p[0], p[1] + y + .06, p[2]), _r(O, p[0], p[1] + y + h, p[2])], .0075, 4, **N0)
        g.grp = vor


def mauer(g, P, y0, dick=.38, ueber=.12, mat=SH):
    """niedrige Mauer mit Deckplatte: P = [(a, d, Oberkante des Belags)], Außenseite links in Laufrichtung der Wand"""
    for (a0, d0, h0), (a1, d1, h1) in zip(P[:-1], P[1:]):
        w = Wand([O.xz(a0, d0), O.xz(a1, d1)])
        n = (float(w.n[0][0]), 0, float(w.n[0][1]))
        f = lambda s, y, d: _r(w, s, y, d)
        L = w.L
        for d, q in ((0, 1), (-dick, -1)):
            g.poly(mat, [f(0, y0, d), f(L, y0, d), f(L, h1 + ueber - .10, d), f(0, h0 + ueber - .10, d)][::q], n=(n[0] * q, 0, n[2] * q), age=.48, ash=1.0)
        e = .035
        K = lambda s, h, z, d: f(s, h + ueber + z, d)
        for P4, m in (((K(0, h0, -.10, e), K(L, h1, -.10, e), K(L, h1, 0, e), K(0, h0, 0, e)), n), ((K(0, h0, 0, e), K(L, h1, 0, e), K(L, h1, 0, -dick - e), K(0, h0, 0, -dick - e)), (0, 1, 0)),
                      ((K(L, h1, -.10, -dick - e), K(0, h0, -.10, -dick - e), K(0, h0, 0, -dick - e), K(L, h1, 0, -dick - e)), (-n[0], 0, -n[2]))):
            g.poly(mat, P4, n=m, age=.55, ash=0)
        for s, h, q in ((0, h0, -1), (L, h1, 1)):
            t = (float(w.t[0][0]) * q, 0, float(w.t[0][1]) * q)
            g.poly(mat, [f(s, y0, 0), f(s, y0, -dick), K(s, h, 0, -dick), K(s, h, 0, 0)][::q], n=t, age=.5, ash=1.0)


PIT, TIEFB, PN = -1.45, -1.80, 63.40                                                    # Kellertreppe: Ostrand, Sohle, oberer Rand


def ratskeller(g, a1):
    """Nordende: Stufen vom Podest zur Straße, Bacchus auf dem Esel, daneben die Kellertreppe zum Ratskeller unter dem Endbogen"""
    ys = 1.50                                                                          # Straße am Kopf der Kellertreppe
    stufen(g, Wand([O.xz(a1, DW - .38), O.xz(a1, .55)]), 0, DW - .93, 0, Y0, 5, .36, .16)
    # Wand unter dem Podest zur Kellertreppe und zur Straße
    v = Wand([O.xz(a1, PIT), O.xz(O.L, PIT)])
    g.rect(v, 0, v.L, TIEFB - .1, Y0 - .16, 0, 'Stone', age=.5, ash=1.0)
    g.sweep('Granit', [v.xz(0), v.xz(v.L)], [(0, Y0 - .17), (.04, Y0 - .16), (.05, Y0 - .02), (.03, Y0 + .02), (-.30, Y0 + .025)], caps=True, **N0)
    v = Wand([O.xz(a1, .55), O.xz(a1, PIT)])
    g.rect(v, 0, v.L, 1.0, Y0 + .01, 0, 'Stone', age=.55, ash=1.0)
    # Bacchus: Bodenplatte, Block und schmalere Platte aus dunklem Sandstein
    m = (a1 + 1.42, -.35)
    R = lambda la, lb: [O.xz(m[0] + i * la, m[1] + j * lb) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q = lambda P: P if flaeche2(P) < 0 else P[::-1]
    for la, lb, y0, y1, f in ((1.62, 1.10, 1.0, 1.80, .03), (1.36, .92, 1.78, 2.74, .015), (1.22, .78, 2.72, 3.06, .02)):
        P = q(R(la, lb))
        g.sweep('Stone', P, [(0, y0), (0, y1 - f), (-f, y1), (-.35, y1 + .002)], closed=True, age=.92, ash=0)
        g.poly('Stone', [(x, y1, z) for x, z in gehrung(P, -.30)], n=(0, 1, 0), age=.92, ash=0)
    x, z = O.xz(*m)
    g.fig('rh_bacchus', x, 3.05, z, math.atan2(-O.t[0][0], -O.t[0][1]), 1.0, 'KupferGruen')
    # Treppe in den Keller
    n = 19
    h, tr = (ys - TIEFB) / n, .285
    for i in range(n):
        y, a = ys - h * i, PN - tr * i
        w = Wand([O.xz(a, -4.50), O.xz(a, PIT)])
        w = w if w.n[0] @ O.t[0] < 0 else Wand([O.xz(a, PIT), O.xz(a, -4.50)])          # Blick zum Haus: Setzstufen zeigen nach Süden
        g.box(w, 0, w.L, y - h, y, -tr if i else -.9, 0, 'Granit', faces='ft', **N0)
    ae = PN - tr * (n - 1)
    g.poly('Granit', [_r(O, ae, TIEFB, PIT), _r(O, O.L, TIEFB, PIT), _r(O, O.L, TIEFB, -4.50), _r(O, ae, TIEFB, -4.50)], n=(0, 1, 0), **N0)
    g.box(O, O.L + .5, O.L + 1.5, TIEFB, TIEFB + .02, -3.55, -1.75, 'FlaggeSchwarz', faces='flrtb', **N0)
    _ebene(g, PN, PN + 1.7, -4.50, PIT, ys, 'Gehweg', 1.53)
    # Wange zwischen Podestende und Straße
    v = Wand([O.xz(PN + .1, PIT), O.xz(a1, PIT)])
    g.rect(v, 0, v.L, TIEFB - .1, 1.80, 0, 'Stone', age=.7, ash=1.0)
    # Tor im Unterbau der Schmalseite
    s, b, yk = -PIT + 1.20, 1.95, -.10
    o = Op(s, b, TIEFB, yk, 'arch', n=18)
    laibung(g, NG, o, .55, age=.5)
    archivolte(g, NG, o, ra=.30, vor=.03, alt=.45)
    lochwand(g, NG, -PIT - .05, 4.66, TIEFB - .1, 1.02, [o], age=.5, ash=1.0)
    S = o.ss()
    g.between(NG, S, np.full(len(S), TIEFB), np.minimum(o.hi(S), yk + .12), -.55, 'TuerBlau', **N0)
    g.between(NG, S, np.full(len(S), yk + .12), np.maximum(o.hi(S), yk + .12), -.55, 'GlasHaus', **N0)
    for i in range(12):                                                                # aufgesetzte Bretter
        x = o.a + .06 + (b - .12) * (i + .5) / 12
        g.box(NG, x - .066, x + .066, TIEFB + .05, yk + .06, -.55, -.532 if abs(i - 5.5) > .6 else -.525, 'TuerBlau', faces='flrt', **N0)
    g.box(NG, o.a, o.b, yk + .04, yk + .16, -.55, -.47, 'TuerBlau', faces='ftb', **N0)
    for i in range(1, 7):
        x = o.a + b * i / 7
        g.box(NG, x - .018, x + .018, yk + .16, float(o.hi(x)), -.55, -.50, 'TuerBlau', faces='flr', **N0)
    g.tube('Edelstahl', [NG_(s + .10, -.70, -.50), NG_(s + .10, -.45, -.50)], .016, 6, **N0)
    x, z = NG.xz(s, .02)
    g.fig('rh_kartusche', x, 1.52, z, NG.yaw(s), .98, 'Stone')
    # Geländer: im Endbogen, am Podestrand über der Kellertreppe, Handlauf neben dem Esel
    e = (TIEF + HINTEN) / 2
    k = (HINTEN - TIEF - .30) / 2
    gelaender(g, [(O.L - .12, -e - k, Y0), (O.L - .12, -e + k, Y0)], .98, 0)
    gelaender(g, [(O.L + .05, PIT + .14, Y0), (a1 - .15, PIT + .14, Y0)], .98, .02)
    H = [(PN + .05, 1.80 + .0, 0), (PN + .05, 1.80 + .82, 0), (PN - .5, 1.80 + .84, 0), (O.L + 2.0, TIEFB + .95, 0), (O.L + 1.7, TIEFB + .95, 0)]
    g.tube('Eisen', [_r(O, a, y, PIT - .10) for a, y, _ in H[1:]], .022, 6, **N0)
    g.tube('Eisen', [_r(O, PN + .05, 1.4, PIT - .10), _r(O, PN + .05, 1.80 + .82, PIT - .10)], .022, 6, **N0)
    g.tube('Eisen', [_r(O, PN, ys + .85, -4.42), _r(O, O.L + 2.0, TIEFB + .95, -4.42)], .022, 6, **N0)
    rohr(g, NG, -PIT - .22, Y0 + .3, 20.0, .13, .06, 'RohrBraun')


def NG_(s, y, d):
    return _r(NG, s, y, d)


def ratskeller_kollision(g, a1):
    g.boden([O.xz(*q) for q in ((O.L, PIT), (PN - 5.13, PIT), (PN - 5.13, -4.5), (O.L, -4.5))], TIEFB)
    P = [_r(O, *q) for q in ((PN + .1, 1.52, PIT), (PN - 5.13, TIEFB, PIT), (PN - 5.13, TIEFB, -4.5), (PN + .1, 1.52, -4.5))]
    g.col.extend([P[i] for i in (0, 1, 2, 0, 2, 3)])
    g.kol([O.xz(*q) for q in ((O.L, PIT + .1), (a1, PIT + .1), (a1, PIT), (O.L, PIT))], TIEFB, Y0 + .98)
    g.kol([O.xz(*q) for q in ((a1, .75), (a1 + 3.04, .75), (a1 + 3.04, PIT), (a1, PIT))], TIEFB, 3.06)
    g.kol([O.xz(*q) for q in ((O.L, PIT), (O.L, -4.6), (O.L - .5, -4.6), (O.L - .5, PIT))], TIEFB, 1.9)
    P = [_r(O, *q) for q in ((a1, Y0, DW), (a1, Y0, .55), (a1 + 1.8, 1.40, .55), (a1 + 1.8, 1.40, DW))]
    g.col.extend([P[i] for i in (0, 1, 2, 0, 2, 3)])


def vorplatz(g):
    """Podest vor der Arkade: in der Mitte Stufen, seitlich helle Mauern mit Stabgeländer, am Südende eine Rampe"""
    N1_, S1_ = O.L + 5.0, -6.0                                                         # Enden des Podests
    d = 4.25
    _ebene(g, 0, O.L, 0, d)
    _ebene(g, S1_, 0, -4.1, d)
    _ebene(g, O.L, N1_, PIT, d)
    for a, b in ((S1_, S0), (S1, N1_)):
        _ebene(g, a, b, d, DW)
    L1, L2 = pf(3), pf(7)
    for s0, s1 in ((S0, L1 - .68), (L1 + .68, L2 - .68), (L2 + .68, S1)):
        stufen(g, O, s0, s1, d, Y0, 4)
    # Wangenblöcke an den Enden der Treppe
    for a, b in ((S0 - .95, S0), (S1, S1 + .95)):
        g.sweep(SH, [(a, d - .1), (a, 5.55), (b, 5.55), (b, d - .1)], [(0, YM - .2), (0, Y0 + .10), (.035, Y0 + .10), (.035, Y0 + .20)], w=O, age=.5, ash=0)
        g.box(O, a - .035, b + .035, Y0 + .19, Y0 + .20, d - .1, 5.585, SH, faces='t', age=.5, ash=0)
    mauer(g, [(S1_, DW, Y0), (S0 - .95, DW, Y0)], YM - .3)
    mauer(g, [(S1 + .95, DW, Y0), (N1_, DW, Y0)], YM - .4)
    gelaender(g, [(S1_ + .1, DW - .19, Y0), (S0 - 1.0, DW - .19, Y0)])
    gelaender(g, [(S1 + 1.0, DW - .19, Y0), (N1_ - .10, DW - .19, Y0)])
    ratskeller(g, N1_)
    # Südende: Stufen zum Hof des Ratskellers
    v = Wand([O.xz(S1_, -4.1), O.xz(S1_, 2.6)])
    stufen(g, v, 0, v.L, 0, Y0, 3, .34, .16)
    # Rampe mit Wendepodest
    a0, a1, y0 = RAMPE
    _ebene(g, a0, a1, DW + .02, 6.75, y0, 'Granit', Y0)
    _ebene(g, -10.0, a1, 2.6, 6.75, Y0, 'Granit')
    _ebene(g, a1, S1_, 2.6, DW + .02, Y0, 'Granit')
    mauer(g, [(-10.0, 6.85, Y0), (a1, 6.85, Y0), (a0, 6.85, y0)], YM - .3, .22, .06, 'Granit')
    mauer(g, [(-10.0, 2.5, Y0), (-10.0, 6.85, Y0)], YM - .3, .22, .06, 'Granit')
    mauer(g, [(S1_, 2.5, Y0), (-10.0, 2.5, Y0)], YM - .3, .22, .06, 'Granit')
    for h, r in ((.90, .022), (.65, .016)):
        g.tube('Edelstahl', [_r(O, a0 - .1, y0 + h, 6.74), _r(O, a1, Y0 + h, 6.74), _r(O, -9.89, Y0 + h, 6.74), _r(O, -9.89, Y0 + h, 2.61), _r(O, S1_ - .1, Y0 + h, 2.61)], r, 6, **N0)
        g.tube('Edelstahl', [_r(O, a0 - .1, y0 + h, DW + .10), _r(O, a1 + .2, Y0 + h, DW + .10)], r, 6, **N0)
    for u in np.linspace(0, 1, 8):
        y = y0 + (Y0 - y0) * u
        for z in (6.74, DW + .10):
            g.tube('Edelstahl', [_r(O, a0 - .1 + (a1 - a0 + .2) * u, y, z), _r(O, a0 - .1 + (a1 - a0 + .2) * u, y + .90, z)], .018, 5, **N0)
    for a, z in ((-9.89, 6.74), (-9.89, 4.7), (-9.89, 2.61), (-8.0, 2.61), (S1_ - .1, 2.61), (-8.7, 6.74)):
        g.tube('Edelstahl', [_r(O, a, Y0, z), _r(O, a, Y0 + .90, z)], .018, 5, **N0)
    for k, s in enumerate((L1, L2)):
        q = -1 if k == 0 else 1
        y = 2.72
        P = [(s - .68, 3.45), (s - .68, 5.35), (s + .68, 5.35), (s + .68, 3.45)]
        g.sweep('Granit', P, [(0, 1.2), (0, y - .03), (-.03, y)], w=O, closed=False, **N0)
        g.box(O, s - .65, s + .65, y - .02, y, 3.45, 5.32, 'Granit', faces='t', **N0)
        wangen(g, O, s - .68, s + .68, Y0, y, 3.45, 3.46, 'Granit', '', **N0)
        g.rect(Wand([O.xz(s + .68, 3.45), O.xz(s - .68, 3.45)]), 0, 1.36, Y0 - .1, y, 0, 'Granit', **N0)
        # Bronzeplinthe, Löwe und Schild
        g.box(O, s - .56, s + .56, y, y + .09, 3.62, 5.14, 'KupferGruen', c=.03, age=.6, ash=0)
        x, z = O.xz(s, 4.36)
        g.fig('rh_loewe' if k == 0 else 'rh_loewe_r', x, y + .07, z, O.yaw(s), .93, 'KupferGruen')
        x, z = O.xz(s + q * .55, 4.80)
        g.fig('rh_schildoval', x, y - .02, z, O.yaw(s) + (-.22 if k == 0 else .22), .96, 'Bronze')
        # Handläufe beidseits der Sockel
        for e in (-1, 1):
            u = s + e * .92
            H = [_r(O, u, Y0 + .02, 3.95), _r(O, u, Y0 + .90, 3.95), _r(O, u, Y0 + .92, 4.10), _r(O, u, 1.62 + .92, 5.55), _r(O, u, 1.62 + .86, 5.68), _r(O, u, 1.62 + .60, 5.68)]
            g.tube('Eisen', H, .024, 6, **N0)
            g.tube('Eisen', [_r(O, u, 1.6, 5.45), _r(O, u, 1.62 + .95, 5.45)], .020, 6, **N0)
    # Messingtafel am Pfeiler neben dem dritten Tor
    g.box(O, pf(5) - .28, pf(5) + .28, 3.55, 4.05, 0, .035, 'Messing', **N0)
    g.box(O, pf(3) - .22, pf(3) + .22, 3.45, 3.80, 0, .03, SH, **KW)


# ---------------------------------------------------------------- vergoldete Brüstungsgitter
def motiv(g, s, y, d, k):
    """ausgesägte Bilder: s, y Mitte des Feldes, 1,36 breit und 0,62 hoch"""
    P = lambda *q: platte(g, O, [(s + a, y + b) for a, b in q], d)
    R = lambda a, b, r0, r1: ringe(g, O, s + a, y + b, r0, r1, d)
    S = lambda a, b, r: voll(g, O, s + a, y + b, r, d)
    def L(a0, b0, a1, b1, br=.02):
        l = math.hypot(a1 - a0, b1 - b0)
        u, v = -(b1 - b0) / l * br / 2, (a1 - a0) / l * br / 2
        P((a0 + u, b0 + v), (a1 + u, b1 + v), (a1 - u, b1 - v), (a0 - u, b0 - v))
    def rad(a, b, r, n=8, z=True):
        R(a, b, r * .72, r)
        S(a, b, r * .22)
        for i in range(n):
            t = 2 * math.pi * i / n
            L(a, b, a + r * .75 * math.cos(t), b + r * .75 * math.sin(t), r * .10)
            if z:
                c, e = math.cos(t + .2), math.sin(t + .2)
                P(*[(a + c * r * f - e * r * h, b + e * r * f + c * r * h) for f, h in ((.98, -.12), (1.16, -.08), (1.16, .08), (.98, .12))])
    if k == 0:                                                                       # Strom: Spule, Plus und Minus, Blitz, Glühlampe mit Strahlen
        for i in range(9):
            L(-.62, .22 - .042 * i, -.36, .22 - .042 * i, .024)
        P((-.53, .27), (-.45, .27), (-.45, -.20), (-.53, -.20))
        P((-.66, -.18), (-.30, -.18), (-.30, -.29), (-.66, -.29))
        for b, z in ((.13, 1), (-.17, 0)):
            R(-.24, b, .062, .088)
            L(-.285, b, -.195, b, .022)
            if z:
                L(-.24, b - .045, -.24, b + .045, .022)
        P((-.08, .30), (.03, .30), (-.05, .04), (.02, .06), (-.13, -.30), (-.09, -.04), (-.16, -.05))
        P((-.02, .02), (.02, .24), (-.03, -.01))
        S(.20, .0, .145)
        P((.16, .28), (.24, .28), (.235, -.29), (.165, -.29))
        for i in range(11):
            t = -1.05 + 2.1 * i / 10
            L(.20 + .16 * math.cos(t), .16 * math.sin(t), .20 + min(.47, .30 / (abs(math.sin(t)) + 1e-6)) * math.cos(t), min(.47, .30 / (abs(math.sin(t)) + 1e-6)) * math.sin(t), .030 if i % 2 else .018)
    elif k == 1:                                                                     # Verkehr: Flügelrad, Räder, Funkturm, Erdkugel mit Flugzeug
        for q in (-1, 1):
            for i in range(5):
                L(-.42 + q * .03, .13, -.42 + q * (.26 - .012 * i), .25 - .062 * i, .036)
        rad(-.42, .10, .075, 6, False)
        rad(-.55, -.19, .115, 6)
        rad(-.26, -.19, .115, 10, False)
        for q in (-1, 1):
            L(-.03, .29, -.03 + q * .09, -.29, .018)
        for i, b in enumerate((-.22, -.08, .04, .15)):
            h = .078 - i * .018
            L(-.03 - h, b, -.03 + h, b, .016)
        R(.38, .0, .245, .275)
        for t in (-.13, 0, .13):
            L(.38 - math.sqrt(.26 ** 2 - t * t), t, .38 + math.sqrt(.26 ** 2 - t * t), t, .012)
        R(.38, .0, .10, .114)
        P((.20, .03), (.36, .05), (.44, .20), (.48, .20), (.45, .05), (.58, .04), (.62, .09), (.64, .09), (.62, -.01), (.45, .0), (.48, -.14), (.44, -.14), (.36, .0), (.20, .0))
    elif k == 2:                                                                     # Bau: Greifer, Sonne, Häuser unter der Stadtkrone
        P((-.58, .22), (-.24, .22), (-.28, .02), (-.36, -.03), (-.46, -.03), (-.54, .02))
        L(-.41, .22, -.41, .31, .03)
        for i in range(9):
            t = math.pi * (i + .5) / 9
            L(-.41 + .10 * math.cos(t), -.28 + .10 * math.sin(t), -.41 + .24 * math.cos(t), -.28 + .22 * math.sin(t), .020)
        P(*[(-.41 + .09 * math.cos(t), -.28 + .09 * math.sin(t)) for t in np.linspace(0, math.pi, 9)])
        for q in (-1, 1):
            L(-.09 + q * .045, .30, -.09 + q * .045, -.29, .014)
        for i in range(8):
            q = 1 if i % 2 else -1
            L(-.09 - q * .045, -.28 + .072 * i, -.09 + q * .045, -.208 + .072 * i, .012)
        for a0, a1, b0, b1 in ((.06, .30, -.29, .05), (.34, .62, -.29, .16)):
            for i in range(4):
                L(a0 + (a1 - a0) * i / 3, b0, a0 + (a1 - a0) * i / 3, b1, .040)
            for i in range(4):
                L(a0, b0 + (b1 - b0) * i / 3, a1, b0 + (b1 - b0) * i / 3, .040)
        P((.12, .10), (.32, .10), (.36, .24), (.28, .17), (.22, .27), (.16, .17), (.08, .24))
    elif k == 3:                                                                     # Kunst: Maske, Bücher, Palette, Farbtopf
        P((-.60, .27), (-.30, .27), (-.31, .05), (-.38, -.05), (-.45, -.08), (-.52, -.05), (-.59, .05))
        P((-.24, .28), (-.13, .28), (-.15, .10), (-.21, .06))
        for i in range(4):
            L(-.62 + .02 * i, -.14 - .045 * i, -.20 + .02 * i, -.14 - .045 * i, .034)
        S(.16, .06, .215)
        P((.10, -.13), (.24, -.13), (.18, -.29))
        L(-.06, -.28, .36, .28, .022)
        L(.02, .29, .14, -.29, .018)
        R(.50, -.17, .070, .115)
        P((.40, .27), (.62, .27), (.60, .02), (.42, .02))
    elif k == 4:                                                                     # Heilkunst: Auge, Schlangenstab, Blüte, Mikroskop
        for q in (-1, 1):
            flachband(g, O, [(s - .62 + .32 * t, y + .10 + q * .10 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], .024, d, dick=.02)
        S(-.46, .10, .055)
        for i in range(5):
            a = math.pi * (.2 + .15 * i)
            L(-.46 + .13 * math.cos(a), .10 + .12 * math.sin(a), -.46 + .20 * math.cos(a), .10 + .19 * math.sin(a), .014)
        L(-.10, -.29, -.10, .28, .026)
        flachband(g, O, [(s - .10 + .085 * math.sin(t * 9.5) * (1 - .35 * t), y - .26 + .50 * t) for t in np.linspace(0, 1, 26)], .030, d + .02, dick=.02)
        for i in range(7):
            a = 2 * math.pi * i / 7
            S(-.46 + .085 * math.cos(a), -.17 + .085 * math.sin(a), .042)
        S(-.46, -.17, .045)
        P((.18, -.29), (.62, -.29), (.62, -.24), (.48, -.22), (.56, -.05), (.50, .12), (.44, .10), (.48, -.04), (.40, -.22), (.18, -.24))
        P((.24, .24), (.32, .29), (.48, .02), (.40, -.03))
        P((.26, -.05), (.46, -.05), (.46, -.09), (.26, -.09))
    elif k == 5:                                                                     # Kette aus Sechsecken
        for i in range(4):
            a = -.51 + .34 * i
            H = [(s + a + .17 * math.cos(t), y + .26 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)]
            for p, q in zip(H[:-1], H[1:]):
                flachband(g, O, [p, q], .028, d, dick=.02)
            H = [(s + a + .10 * math.cos(t), y + .15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)]
            for p, q in zip(H[:-1], H[1:]):
                flachband(g, O, [p, q], .020, d, dick=.02)
            S(a, 0, .036)
            for t in (.29, -.29):
                L(a, t * .55, a, t, .020)
    else:                                                                            # Industrie: große Zahnräder
        rad(-.36, .02, .235, 8)
        rad(.02, -.10, .165, 6)
        rad(.38, .04, .225, 10)
        for a in (-.62, .62):
            L(a, -.28, a, .28, .03)


def bruestung(g, s, k):
    y0, y1, d = 11.33, 12.18, .10
    for x in (-.75, .75):
        g.box(O, s + x - .016, s + x + .016, y0, y1, d, d + .035, 'Gold', faces='flrtb', **N0)
        for y in (y0 + .16, y1 - .20):
            g.box(O, s + x - .05, s + x + .05, y - .025, y + .025, -.02, d + .045, 'Gold', faces='flrtb', **N0)
    for y, h in ((y0, .03), (y0 + .08, .018), (y1 - .11, .018)):
        g.box(O, s - .75, s + .75, y, y + h, d, d + .03, 'Gold', faces='ftb', **N0)
    g.box(O, s - .80, s + .80, y1, y1 + .045, d - .02, d + .065, 'Gold', faces='flrtb', **N0)
    for x in (-.70, .70):
        g.box(O, s + x - .010, s + x + .010, y0 + .08, y1 - .10, d, d + .025, 'Gold', faces='flr', **N0)
    vor, g.grp = g.grp, 'nah'
    motiv(g, s, (y0 + y1) / 2 - .01, d + .005, k)
    g.grp = 'fern'
    for x in np.linspace(-.6, .6, 5):
        g.rect(O, s + x - .09, s + x + .09, y0 + .12, y1 - .14, d + .015, 'Gold', **N0)
    g.grp = vor


# ---------------------------------------------------------------- zweites und drittes Obergeschoss
def felder(g):
    ya, yb = 11.16, 19.10
    ZB = -.36
    for i, s in enumerate(AX):
        raum = 1 if 2 <= i <= 9 else 0                                               # Fest- und Plenarsaal nehmen die Mitte ein
        o = [Op(s, 3.16, 14.62, 19.0)]
        g.raum = raum
        g.fenster(O, o[0], .10, d=ZB, frame=None, cols=4, rows=1, bar=.075, rahmen=.07, glas='GlasHaus', holz=WB, sill=False, age=.4, ash=0)
        z = ZB - .08
        g.box(O, s - 1.58, s + 1.58, 16.72, 16.80, z, z + .055, WB, faces='ftb', **N0)
        for q in (-1, 1):                                                            # Öffnungsflügel mit breiterem Rahmen
            for y0, y1 in ((14.69, 16.72), (16.80, 18.93)):
                c = s + q * 1.18
                g.sweep(WB, [(c - .35, y0 + .02), (c - .35, y1 - .02), (c + .35, y1 - .02), (c + .35, y0 + .02)], [(0, z + .05), (-.055, z + .05), (-.055, z)], w=O, plane='v', closed=True, **N0)
        g.box(O, s - 1.62, s + 1.62, 14.56, 14.62, ZB, ZB + .09, 'KupferGruen', age=.35, ash=0)
        for q in (-1, 1):
            c = s + q * 1.335
            f = Op(c, .47, ya + .10, 14.32)
            g.fenster(O, f, .10, d=ZB, frame=None, cols=1, rows=1, rahmen=.05, glas='GlasHaus', holz=WB, sill=False, age=.4, ash=0)
            g.box(O, c - .235, c + .235, 12.08, 12.14, z, z + .05, WB, faces='ftb', **N0)
            o.append(f)
        o.append(Op(s, 1.95, ya + .02, 14.3))
        lochwand(g, O, s - 1.64, s + 1.64, ya, yb, o, d=ZB, age=.45, ash=1.0)
        erker(g, O, s, 2.10, 1.50, ya + .04, 14.36, ya + .10, 14.02, ZB, .06, cols=2, raum=raum, haube_=.16, alt=.32)
        bruestung(g, s, (6, 4, 1, 2, 3, 5, 1, 0, 4, 5, 2, 6)[i])
    # Pfeiler mit gestuften Kanten
    for i in range(11):
        s = pf(i)
        zug(g, O, [(s - .62, ZB), (s - .62, -.22), (s - .53, -.22), (s - .53, -.10), (s - .44, -.10), (s - .44, 0), (s + .44, 0), (s + .44, -.10), (s + .53, -.10), (s + .53, -.22), (s + .62, -.22), (s + .62, ZB)], ya, yb, age=.42, ash=1.0)
    for s0, s1, li in ((0.0, AX[0] - 1.63, False), (AX[11] + 1.63, O.L, True)):
        P = [(s0, 0), (s1 - .18, 0), (s1 - .18, -.10), (s1 - .09, -.10), (s1 - .09, -.22), (s1, -.22), (s1, ZB)]
        if li:
            P = [(s0, ZB), (s0, -.22), (s0 + .09, -.22), (s0 + .09, -.10), (s0 + .18, -.10), (s0 + .18, 0), (s1, 0)]
        zug(g, O, P, ya, yb, age=.40, ash=1.0)
    # Sturz über den Feldern
    wangen(g, O, AX[0] - 1.64, AX[11] + 1.64, yb, yb + .1, ZB, 0, 'Stone', 'b', **KM)
    g.rect(O, 0, O.L, yb, 20.34, 0, 'Stone', **KO)


UM = [P_(764.0, 322.25), P_(767.7, 324.4), P_(795.9, 275.8), P_(791.9, 273.58)]          # Süden, Front, Norden


def gesimse(g):
    g.sweep('Stone', UM, [(0, 10.90), (.05, 10.90), (.065, 10.94), (.065, 11.00), (.12, 11.05), (.19, 11.08), (.20, 11.10), (.20, 11.17)], age=.48, ash=0)
    g.sweep('KupferGruen', UM, [(.20, 11.17), (.215, 11.17), (.215, 11.195), (0, 11.23), (-.36, 11.24)], age=.35, ash=0)
    g.sweep('Stone', UM, [(0, 20.30), (.04, 20.30), (.05, 20.36), (.10, 20.40), (.10, 20.50), (.30, 20.62), (.50, 20.66), (.52, 20.70), (.52, 20.84), (.55, 20.88)], age=.55, ash=0)
    g.sweep('KupferGruen', UM, [(.55, 20.88), (.57, 20.87), (.57, 20.91), (0, 21.02), (-.80, 21.04)], age=.35, ash=0)
    # Dachgesims mit Rinne
    g.sweep('Stone', UM, [(0, 23.62), (.03, 23.62), (.05, 23.68), (.12, 23.72), (.40, 23.82), (.44, 23.84), (.44, 23.93)], age=.50, ash=0)
    rinne(g, [tuple(np.array(p)) for p in gehrung_offen(UM, .44)], 24.02)


def gehrung_offen(P, d):
    """offenen Linienzug um d nach außen versetzen"""
    Q = [np.array(p, float) for p in P]
    out = []
    for i in range(len(Q)):
        t0 = Q[i] - Q[i - 1] if i else Q[1] - Q[0]
        t1 = Q[i + 1] - Q[i] if i < len(Q) - 1 else t0
        t0, t1 = t0 / np.linalg.norm(t0), t1 / np.linalg.norm(t1)
        n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]])
        out.append(tuple(Q[i] + (n0 + n1) / (1 + n0 @ n1) * d))
    return out


# ---------------------------------------------------------------- Attika: Fensterband hinter Pfeilern
def attika(g):
    def reihe(w, s0, n, t, voll0, voll1):
        """n Öffnungen der Teilung t ab s0; davor und danach volle Wand"""
        y0, y1, zb = 21.02, 23.36, -.80
        g.raum = 0
        for i in range(n + 1):
            s = s0 + t * i
            a, b = s - .21, s + .21
            if i == 0:
                a = voll0
            if i == n:
                b = voll1
            P = [(a, zb), (a, 0), (b, 0), (b, zb)] if 0 < i < n else ([(a, 0), (b, 0), (b, zb)] if i == 0 else [(a, zb), (a, 0), (b, 0)])
            zug(g, w, P, y0, y1, age=.32, ash=0 if 0 < i < n else 1.0)
        for i in range(n):
            s = s0 + t * (i + .5)
            o = Op(s, t - .42 - .02, y0 + .12, y1)
            g.fenster(w, o, .06, d=zb, frame=None, cols=1, rows=1, rahmen=.065, glas='GlasHaus', holz=WB, sill=False, age=.3, ash=0)
            g.rect(w, o.a, o.b, y0, y0 + .12, zb, 'Stone', **KM)
            for y in (.12, .22, .32, .43):                                           # niedriges Stabgeländer zwischen den Pfeilern
                x0, x1 = _r(w, o.a, y0 + y, -.28), _r(w, o.b, y0 + y, -.28)
                g.tube('SprosseHell', [x0, x1], .012 if y < .4 else .018, 4, **N0)
        wangen(g, w, s0, s0 + t * n, y1, y1 + .1, zb, 0, 'Stone', 'b', **KM)
        g.rect(w, voll0, voll1, y1, 23.64, 0, 'Stone', **KW)
    reihe(O, 1.095, 36, 1.5, 0, O.L)
    reihe(SG, SG.L - 1.1 - 2 * 1.42, 2, 1.42, SG.L - 4.6, SG.L)
    reihe(NG, 1.1, 2, 1.42, 0, 4.6)


def seiten_(g):
    """schmale freie Stücke der Süd- und Nordseite bis zu den Nachbarflügeln"""
    for w, s0, s1 in ((SG, 0, SG.L), (NG, 0, NG.L)):
        o = w.bogen_
        lochwand(g, w, s0, s1, Y0 - 1.2, 20.34, [o], age=.36, ash=1.0)
        frei, rest = ((SG.L - 4.6, SG.L), (0, SG.L - 4.6)) if w is SG else ((0, 4.6), (4.6, NG.L))
        g.rect(w, *frei, 20.34, 21.05, 0, 'Stone', **KO)
        g.rect(w, *rest, 20.34, 24.0, 0, 'Stone', **KO)
        for x0, x1 in ((o.a - .7, o.a), (o.b, o.b + .55)):
            P = [(x0, 0), (x1, 0), (x1, -1.1)] if x1 <= o.a + 1e-6 else [(x0, -1.1), (x0, 0), (x1, 0)]
            g.sweep('Stone', P, [(0, 4.78), (.045, 4.79), (.05, 4.92), (.07, 4.95), (.07, 5.02), (0, 5.05)], w=w, caps=True, **KM)
            g.sweep('Granit', P, [(.045, 1.0), (.045, Y0 + .20), (0, Y0 + .22)], w=w, caps=True, **N0)


# ---------------------------------------------------------------- Dach
def Q_(a, b, y):
    return _r(O, a, y, b)


def dach(g):
    e = .60
    T0, T1, T2, T3 = Q_(-e, e, YT), Q_(O.L + e, e, YT), Q_(O.L + e, -20.6, YT), Q_(-e, -20.6, YT)
    F0, F1 = Q_(8.35, -10.4, YF), Q_(45.92, -10.4, YF)
    haut(g, T0, T1, F1, F0, m=9)
    haut(g, T1, T2, F1, m=9)
    haut(g, T2, T3, F0, F1, m=9)
    haut(g, T3, T0, F0, m=9)
    first(g, F0, F1)
    for a, b in ((T0, F0), (T1, F1), (T2, F1), (T3, F0)):
        first(g, a, b)
    # Schneefang und Gauben
    f = lambda y: e - (y - YT) / NEIG
    fang(g, Q_(.8, f(24.75), 24.75), Q_(O.L - .8, f(24.75), 24.75))
    ye = YT + e * NEIG
    for i in range(1, 11):
        y = 25.55
        gaube(g, O, AX[i], f(y - .3) + .04, y, .62, 1.12, NEIG, ye, 'rund', 'Stone', cols=1, rows=1, raum=2, dach='BlechDunkel', rand=.17, alt=.35)
    for w, L_ in ((SG, SG.L), (NG, NG.L)):                                           # je zwei Gauben in den Walmen
        for q in ((L_ - 6.2,) if w is SG else (6.2,)):
            ns = (YF - YT) / (8.35 + e if w is SG else O.L - 45.92 + e)
            gaube(g, w, q, e - (25.25 - YT) / ns + .04, 25.55, .62, 1.12, ns, YT + e * ns, 'rund', 'Stone', cols=1, rows=1, raum=2, dach='BlechDunkel', rand=.17, alt=.35)
    for a, b, h in ((13.6, -12.4, 39.3), (31.0, -12.2, 39.1), (41.0, -9.6, 39.2)):
        x, z = O.xz(a, b)
        kamin(g, x + OX, z + OZ, 34.5, h, .55, .38, -60)
    for a in (10.0, 27.0, 44.5):
        blitz(g, Q_(a, -10.4, YF + .1))
    # Flachdach des hinteren Teils mit Blechrand
    P = [Q_(.05, -19.6, 25.04), Q_(54.4, -19.6, 25.04), Q_(54.4, -26.7, 25.04), Q_(.05, -26.7, 25.04)]
    g.poly('Blechdeck', P, n=(0, 1, 0), age=.4, ash=0)
    R = [O.xz(54.4, -19.6), O.xz(54.4, -26.7), O.xz(.05, -26.7), O.xz(.05, -19.6)]
    g.sweep('BlechDunkel', R, [(0, 24.86), (.07, 24.86), (.07, 25.12), (-.18, 25.12), (-.18, 25.04)], **N0)
    # Technikaufbau am Südende, überragt vom Hof aus das Glasgeschoss
    Q = [O.xz(*q) for q in ((9.4, -20.0), (9.4, -26.0), (3.2, -26.0), (3.2, -20.0))]
    g.sweep('BlechDunkel', Q, [(0, 25.0), (0, 27.75), (.08, 27.77), (.08, 27.95), (-.15, 27.95)], closed=True, age=.45, ash=0)
    g.poly('Blechdeck', [(x, 27.92, z) for x, z in Q], n=(0, 1, 0), age=.4, ash=0)
    for a, b in ((15.5, -23.6), (30.0, -23.2), (46.5, -23.8)):                        # Oberlichter
        g.box(O, a - 1.3, a + 1.3, 25.0, 25.45, b - .8, b + .8, 'BlechDunkel', faces='flr', **N0)
        g.box(O, a - 1.22, a + 1.22, 25.45, 25.50, b - .72, b + .72, 'GlasDach', faces='flrt', **N0)


def kollision(g):
    L, R = O.xz(0, 0), O.xz(O.L, 0)
    # Pfeiler der Arkade einzeln, damit man hindurchgehen kann
    kanten = [0.0] + [e for s in AX for e in (s - BR / 2, s + BR / 2)] + [O.L]
    for j in range(0, len(kanten), 2):
        a, b = kanten[j], kanten[j + 1]
        g.kol([O.xz(a, 0), O.xz(b, 0), O.xz(b, -TIEF), O.xz(a, -TIEF)], 1.0, 6.6)
    a, b = pf(3), pf(7)
    g.kol([O.xz(0, -HINTEN), O.xz(O.L, -HINTEN), O.xz(O.L, -26.7), O.xz(0, -26.7)], .5, 24.0)
    g.kol([O.xz(a, -.9), O.xz(b, -.9), O.xz(b, -HINTEN), O.xz(a, -HINTEN)], .5, 7.0)
    g.kol([L, R, O.xz(O.L, -HINTEN), O.xz(0, -HINTEN)], 6.6, 24.0)
    g.boden([O.xz(*q) for q in ((-6, DW), (S0, DW), (S0, 4.25), (S1, 4.25), (S1, DW), (O.L + 5, DW), (O.L + 5, PIT), (O.L, PIT), (O.L, -HINTEN), (0, -HINTEN), (-6, -HINTEN))], Y0)
    schraege = lambda *P: g.col.extend([_r(O, a, y, d) for a, d, y in (P[0], P[1], P[2], P[0], P[2], P[3])])
    schraege((S0, 5.7, 1.58), (S1, 5.7, 1.58), (S1, 4.25, Y0), (S0, 4.25, Y0))                      # Stufen als Schräge
    schraege((-7.0, -4.1, 1.70), (-7.0, 2.6, 1.70), (-6.0, 2.6, Y0), (-6.0, -4.1, Y0))
    schraege((RAMPE[0], DW, RAMPE[2]), (RAMPE[0], 6.75, RAMPE[2]), (RAMPE[1], 6.75, Y0), (RAMPE[1], DW, Y0))
    g.boden([O.xz(*q) for q in ((-10, 2.6), (-10, 6.75), (RAMPE[1], 6.75), (RAMPE[1], DW), (-6, DW), (-6, 2.6))], Y0)
    for a, b, c, e in ((-6.0, S0 - .95, DW - .38, DW), (S1 + .95, O.L + 5, DW - .38, DW)):
        g.kol([O.xz(a, e), O.xz(b, e), O.xz(b, c), O.xz(a, c)], 1.0, Y0 + .80)
    for s in (pf(3), pf(7)):
        g.kol([O.xz(s - .68, 5.35), O.xz(s + .68, 5.35), O.xz(s + .68, 3.45), O.xz(s - .68, 3.45)], 1.0, 4.6)


@gehoben(HOEHEN)
def bau():
    g = Geo()
    arkade(g)
    laubengang(g)
    for i in (4, 5, 6, 7):
        tor(g, AX[i])
    halle(g)
    vorplatz(g)
    felder(g)
    gesimse(g)
    attika(g)
    seiten_(g)
    dach(g)
    osthof(g, O)
    osthof_kollision(g, O)
    ratskeller_kollision(g, O.L + 5.0)
    kollision(g)
    umfaerben(g, 'Biber', 'BiberNeu')               # die Dächer sind neu gedeckt und leuchten orangerot
    return g


@gehoben(HOEHEN)
def strahler():
    """Ostfront kräftig warm von unten, Pforte und Halle hell, Attika mit eigenem Lichtband"""
    out = []
    for i in range(12):
        x, z = O.xz(AX[i], -(TIEF + HINTEN) / 2 if i not in (4, 5, 6, 7) else -2.4)
        out.append(((x, 4.7, z), 170))
    for i in range(0, 11, 2):
        x, z = O.xz(pf(i), 1.3)
        out.append(((x, 11.7, z), 120))
    for i in range(4):
        x, z = O.xz(7 + 14 * i, 1.0)
        out.append(((x, 21.5, z), 90))
    return out
