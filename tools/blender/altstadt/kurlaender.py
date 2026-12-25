"""Kurländer Palais, Hauptbau mit Nord- und Ostflügel: Festsaalfront zum Tzschirnerplatz mit Balkon, Giebelrelief und goldenen Gittern.

Grundriss LoD2, Achsen und Höhen aus fünf gemeinsam gelösten Fotos. Südflügel und Hof stehen in kurlaender_hof.py.

Eigenes Koordinatensystem: u läuft an der Hauptfront von Norden nach Süden, v von der Front nach Osten in die Tiefe (Meter ab der Nordwestecke).
s läuft je Seite von links nach rechts, von außen gesehen; d nach außen; y Meter über der Spielnull. An der Hauptfront zählt o von der Mitte aus.
"""
import copy
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from akademielib import schrift
from johanneum import volutenkonsole
from kanzleihaus import patch, first
from coselpalais import docken

OX, OZ, OY = 1036.0, -74.0, 0.0
INFO = {"file": "kurlaender.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": .9,
        "notes": "Kurländer Palais, Hauptbau: Grundriss LoD2, Achsen und Höhen aus fünf gemeinsam gelösten Fotos."}
T_, M_ = np.array([-.4238, .9058]), np.array([.9058, .4238])


def E_(u, v):
    p = np.array([1031.44 - OX, -94.0 - OZ]) + u * T_ + v * M_
    return (float(p[0]), float(p[1]))


def _r(w, s, y, d):
    x, z = w.xz(s, d)
    return (x, y, z)


def h_(u, v, y):
    x, z = E_(u, v)
    return (x, y, z)


W0, W1, N1, NW0, NS, E0, E1 = E_(0, 0), E_(26.1, 0), E_(0, 7.06), E_(-12.37, 6.92), E_(-12.32, 27.24), E_(-11.44, 28.16), E_(26.04, 28.27)
F_, HN = Wand([W0, W1]), Wand([N1, W0])                            # Hauptfront, Nordseite des Hauptbaus
NW, NN, EK, OF = Wand([NW0, N1]), Wand([NS, NW0]), Wand([E0, NS]), Wand([E1, E0])
FM = F_.L / 2
PK, SPR = 'PutzKur', 'SprosseHell'
KW, KP, KG, KT = dict(age=.16, ash=0), dict(age=.20, ash=0), dict(age=.32, ash=0), dict(age=.46, ash=0)      # Wand, Gewände, Gesimse, Sockel
FUSS, SO = .2, 2.20
RIS, RT = 4.40, .45                                                # halbe Breite und Tiefe des Mittelrisalits
AX = (-10.94, -8.26, -5.57, -2.69, 0.0, 2.69, 5.57, 8.26, 10.94)
ANSICHTEN = {
    'front': ((1003, 1.7 + 1, -91.5), (1025.9, 9.6, -82.2), 62, (260, 42)), 'foto30': ((988, 3, -98), (1022, 9.2, -78), 58, (250, 40)), 'foto6': ((1028, 2.8, -118), (1036, 9.5, -88), 66, (290, 38)),
    'portal': ((1012, 2.6, -88), (1025.5, 5.6, -82.2), 46, (250, 45)), 'giebel': ((1009, 13, -89.5), (1025.9, 14.6, -82.2), 40, (250, 45)), 'fenster': ((1018, 8, -96), (1029, 9.2, -89.6), 66, (255, 40)),
    'eg': ((1021, 2.6, -95), (1028.5, 3.6, -88), 66, (255, 40)), 'nord': ((1048, 2.6, -122), (1050, 9.4, -98), 60, (330, 38)), 'ost': ((1088, 4, -92), (1055, 9, -77), 58, (110, 40)),
    'luft': ((996, 44, -118), (1040, 10, -78), 50, (240, 42)), 'luft_o': ((1086, 46, -100), (1040, 10, -72), 50, (120, 42)), 'balkon': ((1018, 5.6, -84), (1024.6, 6.0, -81), 62, (250, 45)),
}


# ---------------------------------------------------------------- Fenster
def flaeche(g, w, s0, s1, y0, y1, d0, d1, k=KW, faces='flrtb', mat=PK):
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces=faces, **k)


def verglast(g, w, o, d, spal=4, reihen=(), quer=None, dick=.030, holz=SPR):
    """Sprossen vor der Scheibe: spal Scheiben je Öffnungsbreite, reihen = Höhen der feinen Sprossen, quer = Kämpferholz; der Mittelpfosten steht schon"""
    z = d
    if quer:
        g.box(w, o.c - o.half(quer), o.c + o.half(quer), quer - .045, quer + .045, z, z + .070, holz, faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    for i in range(1, spal):
        if i * 2 == spal:
            continue
        x = o.a + o.w * i / spal
        g.box(w, x - .013, x + .013, o.y0, float(o.hi(x)), z, z + dick, holz, faces='flr', **N0)
    for y in reihen:
        b = o.half(y)
        g.box(w, o.c - b, o.c + b, y - .013, y + .013, z, z + dick, holz, faces='ftb', **N0)
    g.grp = vor


def stock(g, w, s, br, y0, y1, d, kind='rect', rise=None, tief=.20, fas=.12, vorn=.040, spal=4, reihen=6, quer=None, raum=0, bank=True, rahmen=.055, holz=SPR, mat=PK, kp=KP):
    """Putzgerahmtes Fenster mit zwei Flügeln; y1 = Scheitel. reihen = Zahl der Scheiben übereinander oder (unter, über) dem Kämpferholz"""
    g.raum = raum
    o = Op(s, br, y0, y1 - (rise or 0), kind, rise)
    fr = [(fas, 0), (fas, vorn), (.025, vorn), (0, vorn - .015)] if fas else None
    g.fenster(w, o, tief, d=d, frame=fr, mat=mat, cols=2, rows=1, bar=.045, rahmen=rahmen, glas='GlasHaus', holz=holz, **kp)
    g.raum = 0
    Y = []
    if quer:
        a, b = reihen
        Y = [y0 + (quer - y0) * i / a for i in range(1, a)] + [quer + (y1 - quer) * i / b for i in range(1, b)]
    else:
        Y = [y0 + (y1 - y0) * i / reihen for i in range(1, reihen)]
    verglast(g, w, o, d - tief + .02, spal, Y, quer, holz=holz)
    if bank:
        g.box(w, o.a - .02, o.b + .02, y0 - .045, y0 + .008, d - .12, d + .085, 'Zink', faces='flrtb', **N0)
    return o


def keller(g, w, s, br, y0, y1, d):
    """Kellerfenster im Sockel mit Gitter"""
    o = Op(s, br, y0, y1)
    g.raum = 2
    g.fenster(w, o, .22, d=d, frame=None, mat=PK, cols=1, rows=1, bar=.02, rahmen=.03, glas='GlasHaus', holz='Eisen', **KT)
    g.raum = 0
    gitter_(g, w, o, d - .10, .11)
    return o


# ---------------------------------------------------------------- Wandrelief
def nuten(g, w, s0, s1, y0, y1, n, d, ecke=(0, 0), dick=.042, fuge=.042):
    """Putzquader als liegende Bänder mit echten Lagerfugen; ecke = 1, wo das Band um eine Hausecke greift"""
    if s1 - s0 < .05:
        return
    vor, g.grp = g.grp, 'nah'
    h = (y1 - y0) / n
    for i in range(n):
        y = y0 + h * i
        g.box(w, s0 - dick * ecke[0], s1 + dick * ecke[1], y + fuge, y + h, d, d + dick, PK, faces='flrtb', **KW)
    g.grp = vor


def streifen(L, breite, X):
    """Wandpfeiler zwischen den Fensterfeldern: X = Achsen, breite = halbe Feldbreite"""
    X = sorted(X)
    E = [0.0] + [e for x in X for e in (x - breite, x + breite)] + [L]
    return [(a, b) for a, b in zip(E[::2], E[1::2]) if b - a > .04]


def ab(o, y):
    """dieselbe Öffnung, erst ab der Höhe y gezählt: Türen reichen durch Sockel und Wandfläche"""
    q = copy.copy(o)
    q.y0 = max(o.y0, y)
    return q


def sockel(g, w, s0, s1, ops, d, y1=SO, vor=.06):
    """glatter Putzsockel mit Kellerfenstern; vor Türen setzt er aus"""
    tr = sorted([o for o in ops if o.top > y1], key=lambda o: o.a)
    E = [s0] + [e for o in tr for e in (o.a - .02, o.b + .02)] + [s1]
    for i, (a, b) in enumerate(zip(E[::2], E[1::2])):
        g.panel(w, a, b, FUSS, y1, [o for o in ops if a < o.c < b and o.top <= y1], d + vor, PK, **KT)
        wangen(g, w, a, b, y1 - .01, y1, d, d + vor, PK, faces='t', **KT)
        wangen(g, w, a, b, FUSS, y1, d - .05, d + vor, PK, faces=('l' if i else '') + ('r' if b < s1 else ''), **KT)


GURT = [(0, 6.33), (.045, 6.37), (.06, 6.43), (.13, 6.46), (.15, 6.54), (.16, 6.585), (0, 6.63)]
ARCH = [(0, 13.35), (.035, 13.35), (.035, 13.47), (.065, 13.48), (.065, 13.58), (.11, 13.62), (.12, 13.68), (0, 13.71)]
KRANZ = [(0, 14.40), (.05, 14.44), (.09, 14.52), (.16, 14.56), (.30, 14.585), (.33, 14.62), (.46, 14.635), (.48, 14.74), (.54, 14.79), (.59, 14.86), (.60, 14.92), (.0, 14.97)]
TRAUF = [(0, 14.42), (.05, 14.46), (.10, 14.56), (.20, 14.62), (.23, 14.72), (.36, 14.77), (.44, 14.86), (.46, 14.96), (.0, 15.02)]      # Flügel


# ---------------------------------------------------------------- Festsaalgeschoss
def goldgitter(g, w, s, br, d, ranke):
    """Brüstungsgitter der Fenstertüren: gerade Stäbe mit Bögen und Ovalen, an den Bogenfenstern Akanthusranken"""
    y0, y1 = 6.66, 7.50
    vor, g.grp = g.grp, 'nah'
    p = lambda x, y, e=0: _r(w, s + x, y, d + e)
    b = br / 2 - .01
    t = lambda P, r=.013, n=5: g.tube('Gold', [p(*q) for q in P], r, n, **N0)
    for y, r in ((y0 + .02, .016), (y0 + .13, .012), (y1, .020)):
        t([(-b, y), (b, y)], r)
    for q in (-1, 1):
        t([(q * b, y0), (q * b, y1)], .017)
    m = max(4, int(round(br / .13)))
    for i in range(m):                                             # Kreisreihe am Fuß
        c = -b + 2 * b * (i + .5) / m
        t([(c + .045 * math.cos(a), y0 + .075 + .045 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)], .008, 4)
    if not ranke:
        n = 4
        f = 2 * b / n
        for i in range(n):
            c = -b + f * (i + .5)
            r = f * .33
            W = np.linspace(math.pi, 0, 7)
            t([(c - r, y0 + .13)] + [(c + r * math.cos(a), y1 - .06 - r + r * math.sin(a)) for a in W] + [(c + r, y0 + .13)], .013)
            t([(c + .036 * math.cos(a), y0 + .40 + .10 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)], .010, 4)
            t([(c, y0 + .50), (c, y1 - .06)], .010, 4)
            t([(c, y0 + .13), (c, y0 + .30)], .010, 4)
            if i:
                t([(-b + f * i, y0 + .13), (-b + f * i, y1)], .013)
    else:
        for q in (-1, 1):
            for cx, cy, r, a0, dr in ((.24, .46, .20, 2.6, -1), (.60, .40, .17, -.4, 1), (.42, .60, .09, 3.4, 1), (.74, .60, .08, 1.0, -1), (.09, .62, .08, -1.0, 1)):
                cx = cx * b / .85
                A = np.linspace(0, 8.2, 19)
                t([(q * (cx + r * (1 - .105 * a) * math.cos(a0 + dr * a)), y0 + cy + r * (1 - .105 * a) * math.sin(a0 + dr * a)) for a in A], .013)
                for a in (.6, 1.7, 2.8, 4.0):                       # Blätter am Außenrand der Ranke
                    e = r * (1 - .105 * a)
                    x, y = q * (cx + e * math.cos(a0 + dr * a)), y0 + cy + e * math.sin(a0 + dr * a)
                    nx, ny = q * math.cos(a0 + dr * a), math.sin(a0 + dr * a)
                    if abs(x + nx * .05) < b and y0 + .14 < y + ny * .05 < y1:
                        g.tube('Gold', [p(x, y), p(x + nx * .035 - ny * .02 * dr, y + ny * .035, .015), p(x + nx * .06, y + ny * .06, .01)], [.012, .018, .004], 4, **N0)
                x, z = w.xz(s + q * cx, d)
                g.lathe('Gold', (x, z), [(0, y0 + cy - .035), (.034, y0 + cy), (0, y0 + cy + .035)], 6, **N0)
            t([(q * .02, y0 + .13), (q * .10, y0 + .26), (q * .30, y0 + .20), (q * .60, y0 + .20), (q * b, y0 + .30)], .012)
        t([(0, y0 + .13), (0, y1)], .013)
        for y, r in ((y0 + .42, .05), (y0 + .30, .035), (y0 + .56, .035)):
            x, z = w.xz(s, d)
            g.lathe('Gold', (x, z), [(0, y - r), (r * .8, y - r * .5), (r, y), (r * .7, y + r * .6), (0, y + r)], 7, **N0)
    g.grp = vor


def feldrahmen(g, w, s0, s1, y0, y1, d, br=.045, vor=.022):
    """feines Profil um ein Putzfeld"""
    alt, g.grp = g.grp, 'nah'
    g.sweep(PK, [(s0, y0), (s0, y1), (s1, y1), (s1, y0)], [(0, d), (0, d + vor), (-br, d + vor), (-br, d)], w=w, plane='v', closed=True, **KP)
    g.grp = alt


def saal_eck(g, w, s, d, gross=False, bild=None, gitter=True):
    """Fenstertür im Rechteck: Rahmen mit Ohren, Friesfeld, gerade Verdachung und Tafel; gross = im Mittelrisalit mit Konsolen und Trophäe"""
    y0, y1, br = 6.62, 10.58, 1.10
    o = stock(g, w, s, br, y0, y1, d, tief=.24, fas=0, spal=4, reihen=6, raum=1, bank=False)
    a, f = br / 2, .20
    P = [(s - a - f, y0), (s - a - f, y1 - .32), (s - a - f - .06, y1 - .32), (s - a - f - .06, y1 + .36), (s + a + f + .06, y1 + .36), (s + a + f + .06, y1 - .32), (s + a + f, y1 - .32), (s + a + f, y0)]
    # Rahmen aus drei Leisten, am Sturz mit seitlichen Ohren
    for q in (-1, 1):
        for e0, e1, v in ((0, .10, .045), (.10, f, .070)):
            x0, x1 = sorted((s + q * (a + e0), s + q * (a + e1)))
            flaeche(g, w, x0, x1, y0, y1 + .10 if e0 == 0 else y1 + .30, d, d + v, KP, 'flr')
        x0, x1 = sorted((s + q * (a + f), s + q * (a + f + .065)))
        flaeche(g, w, x0, x1, y1 - .34, y1 + .30, d, d + .070, KP, 'flrtb')
    flaeche(g, w, s - a - .10, s + a + .10, y1, y1 + .12, d, d + .045, KP, 'fb')
    flaeche(g, w, s - a - f - .065, s + a + f + .065, y1 + .12, y1 + .32, d, d + .070, KP, 'fb')
    g.sweep(PK, [(s - a - f - .065, d), (s + a + f + .065, d)], [(.070, y1 + .30), (.095, y1 + .33), (.10, y1 + .37), (0, y1 + .39)], w=w, caps=True, **KP)
    yk = 11.40
    if gross:
        for q in (-1, 1):
            volutenkonsole(g, w, s + q * .70, 10.92, yk + .02, .19, .20, d, PK, KP)
        feldrahmen(g, w, s - .52, s + .52, 11.00, 11.34, d)
        V = [(.10, yk), (.16, yk + .04), (.20, yk + .10), (.33, yk + .13), (.35, yk + .22), (.39, yk + .29), (0, yk + .35)]
        b = .98
    else:
        flaeche(g, w, s - .66, s + .66, 11.02, 11.36, d, d + .020, KP, 'flrtb')
        V = [(.03, yk), (.08, yk + .04), (.11, yk + .10), (.20, yk + .13), (.21, yk + .21), (.24, yk + .27), (0, yk + .32)]
        b = .98 - .04
    g.sweep(PK, [(s - b + .25, d), (s + b - .25, d)] if gross else [(s - b + .12, d), (s + b - .12, d)], V, w=w, caps=True, **KG)
    g.box(w, s - b + (.05 if gross else 0), s + b - (.05 if gross else 0), yk + .13, V[-1][1], 0 + d, d + V[3][0], PK, faces='flrb', **KG)
    # Tafel darüber
    flaeche(g, w, s - .67, s + .67, 11.95, 12.90, d, d + .035, KP)
    feldrahmen(g, w, s - .67, s + .67, 11.95, 12.90, d + .035)
    if bild:
        x, z = w.xz(s, d + .03)
        g.fig(bild, x, 12.42, z, w.yaw(s), 1.0, PK)
    if gitter:
        goldgitter(g, w, s, br, d + .03, False)
    return o


def saal_bogen(g, w, s, d, bild=None, gitter=True, tafel=True, y0=6.62):
    """Rundbogenfenster mit Fächer, Archivolte und kurzen Kämpferstücken"""
    yk, br, r = 10.72, 1.70, .85
    g.raum = 1
    o = Op(s, br, y0, yk, 'arch', n=20)
    g.fenster(w, o, .24, d=d, frame=[(.20, 0), (.20, .075), (.13, .075), (.10, .050), (.02, .050), (0, .035)], mat=PK, cols=2, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=SPR, **KP)
    g.raum = 0
    z = d - .22
    g.box(w, o.a, o.b, yk - .075, yk + .055, z, z + .085, SPR, faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    n = 4 if y0 < 7 else 3
    for q in (-1, 1):
        g.box(w, s + q * br / 4 - .013, s + q * br / 4 + .013, y0, yk, z, z + .03, SPR, faces='flr', **N0)
    for i in range(1, n + 1):
        y = y0 + (yk - y0) * i / (n + 1)
        g.box(w, o.a, o.b, y - .013, y + .013, z, z + .03, SPR, faces='ftb', **N0)
    ri = .44
    g.sweep(SPR, [(s + ri * math.cos(a), yk + ri * math.sin(a)) for a in np.linspace(math.pi, 0, 13)], [(.013, z), (.013, z + .032), (-.013, z + .032), (-.013, z)], w=w, plane='v', **N0)
    for a in (.52, 1.05, math.pi - 1.05, math.pi - .52):
        g.tube(SPR, [_r(w, s + e * math.cos(a), yk + e * math.sin(a), z + .018) for e in (.10, r - .05)], .014, 4, **N0)
    x, zz = w.xz(s, z + .03)
    g.scheibe(w, s, yk + .07, [(.085, z), (.085, z + .035), (0, z + .045)], 10, SPR, **N0)
    g.grp = vor
    # Archivolte: konzentrischer Bogen, der waagerecht ausläuft
    A = np.linspace(math.radians(152), math.radians(28), 17)
    P = [(s + 1.05 * math.cos(a), yk + 1.05 * math.sin(a)) for a in A]
    P = [(P[0][0] - .16, P[0][1])] + P + [(P[-1][0] + .16, P[-1][1])]
    g.sweep(PK, P, [(.17, d), (.17, d + .11), (.13, d + .13), (.08, d + .075), (.03, d + .06), (0, d + .02), (0, d)], w=w, plane='v', caps=True, **KG)
    if tafel:
        # Tafel über dem Bogen, unten kreisförmig ausgeschnitten
        S = np.linspace(s - .87, s + .87, 13)
        ya = np.array([yk + math.sqrt(max(.01, 1.44 ** 2 - (x - s) ** 2)) for x in S])
        for a, b, ha, hb in zip(S, S[1:], ya, ya[1:]):
            g.poly(PK, [_r(w, x, y, d + .032) for x, y in ((a, ha), (a, 13.0), (b, 13.0), (b, hb))], n=(w.n[0][0], 0, w.n[0][1]), **KP)
        ring = [(s - .87, float(ya[0])), (s - .87, 13.0), (s + .87, 13.0)] + [(float(x), float(y)) for x, y in zip(S[::-1], ya[::-1])][:-1]
        g.sweep(PK, ring, [(0, d), (0, d + .050), (-.035, d + .050), (-.035, d + .032)], w=w, plane='v', closed=True, **KP)
    if bild:
        x, z = w.xz(s, d + .05)
        g.fig(bild, x, 11.98, z, w.yaw(s), .93, PK)
    if gitter:
        goldgitter(g, w, s, br, d + .03, True)
    return o


def saalwand(g, w, felder, ops, s0, s1, d, ecke=(0, 0)):
    """Wand des Festsaalgeschosses: vertiefte Fensterfelder, dazwischen Lisenen und ein Sockelstreifen. felder = [(Achse, halbe Breite)]"""
    lochwand(g, w, s0, s1, 6.59, 13.36, ops, d=d, mat=PK, **KW)
    E = [s0 - .05 * ecke[0]] + [e for s, b in sorted(felder) for e in (s - b, s + b)] + [s1 + .05 * ecke[1]]
    for a, b in zip(E[::2], E[1::2]):
        if b - a > .03:
            flaeche(g, w, a, b, 7.50, 13.12, d, d + .05, KW, 'flr')
            flaeche(g, w, a, b, 6.60, 7.50, d, d + .085, KW, 'flrt')
    flaeche(g, w, E[0], E[-1], 13.12, 13.36, d, d + .05, KW, 'flrb')
    g.rect(w, s0, s1, 13.70, 14.42, d, PK, **KW)


# ---------------------------------------------------------------- Erdgeschoss der Hauptfront
def eg_fenster(g, w, s, d):
    o = stock(g, w, s, 1.18, 2.51, 5.15, d, 'seg', .29, tief=.22, fas=.17, vorn=.045, spal=4, reihen=(3, 3), quer=3.86, raum=4)
    g.sweep(PK, [(s - .59 - .17, 2.40), (s - .59 - .17, 4.86)], [(.035, d), (.035, d + .025), (0, d + .025)], w=w, plane='v', **KP)
    g.sweep(PK, [(s + .59 + .17, 4.86), (s + .59 + .17, 2.40)], [(.035, d), (.035, d + .025), (0, d + .025)], w=w, plane='v', **KP)
    return o


def fuellung(g, w, P, d, mat):
    """erhabene Türfüllung mit umlaufendem Profil; P im Uhrzeigersinn von unten links"""
    g.sweep(mat, P, [(0, d), (0, d + .045), (-.05, d + .020), (-.09, d + .020), (-.15, d + .050)], w=w, plane='v', closed=True, **N0)
    c = np.mean(P, axis=0)
    Q = []
    for i, p in enumerate(P):                                      # innere Platte: Kanten um 0,15 eingerückt
        a, b, e = np.array(P[i - 1]), np.array(p), np.array(P[(i + 1) % len(P)])
        t0, t1 = (b - a) / np.linalg.norm(b - a), (e - b) / np.linalg.norm(e - b)
        n0, n1 = np.array([t0[1], -t0[0]]), np.array([t1[1], -t1[0]])
        m = (n0 + n1) / max(.3, 1 + n0 @ n1)
        if m @ (c - b) < 0:
            m = -m
        Q.append(b + m * .15)
    g.poly(mat, [_r(w, x, y, d + .050) for x, y in Q], n=(w.n[0][0], 0, w.n[0][1]), **N0)


def hauptportal(g, w, s, d):
    """zweiflügelige Kassettentür im Stichbogen, darüber die Faunsmaske in der Muschel"""
    y0, yk, r, br = 1.27, 5.0, .40, 2.0
    o = Op(s, br, y0, yk, 'seg', r)
    g.fenster(w, o, .38, d=d, frame=[(.17, 0), (.17, .055), (.12, .075), (.03, .050), (0, .02)], mat=PK, glas=None, holz=None, **KP)
    z, m = d - .36, 'TuerHolz'
    ss = o.ss(.2)
    g.between(w, ss, np.full(len(ss), y0), o.hi(ss), z, m, **N0)
    g.box(w, s - .05, s + .05, y0, o.top - .01, z, z + .085, m, faces='flr', **N0)
    for q in (-1, 1):
        a, b = sorted((s + q * .13, s + q * .92))
        for u, v in ((y0 + .10, 2.12), (2.24, 3.02), (3.14, 4.02)):
            fuellung(g, w, [(a, u), (a, v), (b, v), (b, u)], z, m)
        X = np.linspace(a, b, 6)
        fuellung(g, w, [(a, 4.14)] + [(float(x), float(o.hi(x)) - .11) for x in X] + [(b, 4.14)], z, m)
        for y, e in ((2.18, .06), (3.08, .06)):
            g.scheibe(w, s + q * .20, y, [(.035, z), (.035, z + .05), (0, z + .06)], 8, 'Messing', **N0)
    g.scheibe(w, s + .20, 2.62, [(.06, z + .02), (.05, z + .06), (.02, z + .10), (0, z + .11)], 9, 'Messing', **N0)
    g.scheibe(w, s - .20, 2.62, [(.06, z + .02), (.05, z + .06), (.02, z + .10), (0, z + .11)], 9, 'Messing', **N0)
    x, zz = w.xz(s, d + .03)
    g.fig('ku_faun', x, 5.42, zz, w.yaw(s), .90, PK)
    for i, (t, y) in enumerate(((.62, 1.12), (.32, 1.27))):         # zwei Granitstufen
        g.box(w, s - 1.12 - .10 * (1 - i), s + 1.12 + .10 * (1 - i), FUSS, y, d - .40, d + t, 'Granit', faces='flrt', **N0)
    return o


def banner(g, w, s, d, text):
    """dunkelrotes Stoffbanner zwischen zwei Stangen, Schrift von unten nach oben zu lesen"""
    y0, y1, b = 2.56, 4.42, .215
    e = d + .16
    for y in (y0, y1):
        g.box(w, s - b - .03, s + b + .03, y - .018, y + .018, e - .018, e + .018, 'Eisen', faces='flrtb', **N0)
        for q in (-1, 1):
            g.box(w, s + q * b - .012, s + q * b + .012, y - .012, y + .012, d, e, 'Eisen', faces='lrtb', **N0)
    g.box(w, s - b, s + b, y0, y1, e - .006, e + .006, 'BannerRot', faces='flr', **N0)
    r = Wand([w.xz(s + b, e - .006), w.xz(s - b, e - .006)])
    g.rect(r, 0, 2 * b, y0, y1, 0, 'BannerRot', **N0)
    # Buchstaben entlang der Höhe: eigene Wandlinie, danach um 90 Grad gedreht
    from akademielib import ABC
    h, x = .175, y0 + .16
    vor, g.grp = g.grp, 'nah'
    for c in text:
        br, zuege = ABC[c]
        for zg in zuege:
            Q = np.array(zg, float) * h
            for a, q in zip(Q, Q[1:]):
                t = (q - a) / max(1e-9, np.linalg.norm(q - a))
                nn = np.array([-t[1], t[0]]) * .013
                a_, q_ = a - t * .010, q + t * .010
                E = [a_ - nn, a_ + nn, q_ + nn, q_ - nn]
                g.poly('SprosseHell', [_r(w, s + h / 2 - p[1], x + p[0], e + .010) for p in E], n=(w.n[0][0], 0, w.n[0][1]), **N0)
        x += (br + .22) * h
    g.grp = vor


def balkon(g):
    w, d = F_, RT
    a, t = 4.29, 1.50
    # Platte mit profiliertem Rand
    R = [(FM - a - .03, d), (FM - a - .03, d + t), (FM + a + .03, d + t), (FM + a + .03, d)]
    g.sweep(PK, R, [(-.10, 6.30), (-.04, 6.33), (.0, 6.39), (.08, 6.43), (.10, 6.50), (.14, 6.53), (.15, 6.60), (-.05, 6.64)], w=w, caps=True, **KG)
    W = [w.xz(*p) for p in R]
    g.poly('Granit', [(x, 6.63, z) for x, z in W], n=(0, 1, 0), **N0)
    g.poly(PK, [(x, 6.31, z) for x, z in W], n=(0, -1, 0), age=.38, ash=0)
    y, h, dk = 6.63, .90, .16
    e = d + t - .02
    kb = KG
    for o in (-a + .19, -1.37, 1.37, a - .19):
        P = [w.xz(FM + o - .19, e - .26), w.xz(FM + o + .19, e - .26), w.xz(FM + o + .19, e + .02), w.xz(FM + o - .19, e + .02)]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep(PK, P, [(.045, y), (.045, y + .14), (.0, y + .17), (.0, y + h - .15), (.03, y + h - .12), (.075, y + h - .06), (.075, y + h), (.04, y + h + .03), (-.12, y + h + .035)], closed=True, **kb)
    for u, v in ((-a + .38, -1.56), (1.56, a - .38)):
        docken(g, w, FM + u, FM + v, y, e, h, dk, True, PK, kb)
    # Mittelfeld geschlossen, vorn eine gerahmte Tafel
    u, v = FM - 1.18, FM + 1.18
    flaeche(g, w, u, v, y, y + .15, e - dk - .04, e + .04, kb, 'ft')
    flaeche(g, w, u, v, y + .15, y + h - .15, e - dk, e, kb, 'f')
    feldrahmen(g, w, u + .06, v - .06, y + .21, y + h - .20, e, .04, .02)
    r = Wand([w.xz(v, e - dk), w.xz(u, e - dk)])
    g.rect(r, 0, v - u, y, y + h - .15, 0, PK, **kb)
    g.sweep(PK, [(u, e), (v, e)], [(-dk - .04, y + h - .17), (.05, y + h - .17), (.09, y + h - .12), (.09, y + h - .05), (.04, y + h), (-dk - .04, y + h), (-dk - .09, y + h - .05), (-dk - .09, y + h - .12), (-dk - .04, y + h - .17)], w=w, **kb)
    for q in (-1, 1):                                              # Seiten
        s = FM + q * (a - .02)
        L = Wand([w.xz(s, d), w.xz(s, e - .26)]) if q < 0 else Wand([w.xz(s, e - .26), w.xz(s, d)])
        docken(g, L, 0, L.L, y, 0, h, dk, True, PK, kb)
    # Konsolen mit Helmen
    for i, o in enumerate((-4.02, -1.37, 1.37, 4.02)):
        s = FM + o
        volutenkonsole(g, w, s, 4.62, 6.32, .46, 1.18, d, PK, KG)
        g.box(w, s - .29, s + .29, 6.18, 6.33, d, d + 1.24, PK, faces='flrb', **KG)
        x, z = w.xz(s, d + .60)
        g.fig('ku_helm_a' if i in (0, 3) else 'ku_helm_b', x, 5.66, z, w.yaw(s), .92, PK)
        x, z = w.xz(s, d + .40)
        g.leaf((x, 4.98, z), (w.n[0][0], 0, w.n[0][1]), (0, 1, 0), .36, .30, .16, PK, nu=3, nv=5, **KG)


def hauptfront(g):
    w = F_
    D = lambda o: RT if abs(o) < RIS else 0.0
    eg, og, unten = {}, {}, {}
    for o in AX:
        s, d = FM + o, D(o)
        if o == 0:
            eg[o] = hauptportal(g, w, s, d)
            og[o] = saal_bogen(g, w, s, d, 'ku_troph_m', gitter=False)
        elif abs(o) == 8.26:
            eg[o] = eg_fenster(g, w, s, d)
            og[o] = saal_bogen(g, w, s, d)
        else:
            eg[o] = eg_fenster(g, w, s, d)
            og[o] = saal_eck(g, w, s, d, d > 0, {-2.69: 'ku_troph_l', 2.69: 'ku_troph_r'}.get(o), d == 0)
    kf = [keller(g, w, FM + q * 8.26, 1.24, 1.24, 1.92, .06) for q in (-1, 1)]
    for a, b, d, X in ((-FM, -RIS, 0, AX[:3]), (-RIS, RIS, RT, AX[3:6]), (RIS, FM, 0, AX[6:])):
        O = [ab(eg[o], SO - .02) for o in X]
        g.panel(w, FM + a, FM + b, SO - .02, 6.36, O, d, PK, **KW)
        sockel(g, w, FM + a, FM + b, [k for k in kf if FM + a < k.c < FM + b] + ([eg[0.0]] if d else []), d)
        saalwand(g, w, [(FM + o, 1.07 if o in (0.0, 8.26, -8.26) else 1.0) for o in X], [og[o] for o in X], FM + a, FM + b, d, (a == -FM or d > 0, d > 0))
        for u, v in streifen(FM + b, .90, [FM + o for o in X]):
            u = max(u, FM + a)
            if v > u + .05:
                nuten(g, w, u, v, 2.26, 5.75, 9, d, (u <= FM + a + .01 and (a == -FM or d > 0), v >= FM + b - .01 and d > 0))
        nuten(g, w, FM + a, FM + b, 5.75, 6.02, 1, d, (a == -FM or d > 0, d > 0)) if not d else [nuten(g, w, FM + u, FM + v, 5.75, 6.02, 1, d, e) for u, v, e in ((-RIS, -.90, (1, 0)), (.90, RIS, (0, 1)))]
        for o in X:                                                # Sohle unter den Fenstern steht mit dem Sockel vor
            if o:
                flaeche(g, w, FM + o - .90, FM + o + .90, SO, 2.42, d, d + .042, KT, 'flrt')
    for q in (-1, 1):
        for y0, y1, m in ((FUSS, SO, .06), (SO, 14.42, 0)):
            wangen(g, w, FM - RIS - m, FM + RIS + m, y0, y1, 0, RT + m, PK, faces='l' if q < 0 else 'r', **KW)
    for o, t in ((-4.02, 'BAR . BISTRO'), (-1.37, 'FESTSAAL'), (1.37, 'WEINKELLER'), (4.02, 'RESTAURANT')):
        banner(g, w, FM + o, RT + .042, t)
    schrift(g, w, FM, 13.87, .34, 'KURLÄNDER  PALAIS', RT + .02, 'Gold', .12, .30)


def hauptnord(g):
    """Nordseite des Hauptbaus: eine Bogen- und eine Rechteckachse, darunter Tür und Fenster"""
    w, sb, se = HN, 1.56, 5.10
    b, e = saal_bogen(g, w, sb, 0), saal_eck(g, w, se, 0)
    f = eg_fenster(g, w, se, 0)
    y0, yk = 1.25, 4.80
    t = Op(sb, 1.40, y0, yk, 'seg', .28)
    g.fenster(w, t, .30, frame=[(.17, 0), (.17, .045), (.03, .045), (0, .02)], mat=PK, glas=None, holz=None, **KP)
    z = -.28
    tuer(g, w, sb, 1.40, y0, 3.66, z, 1, 4, 'TuerHolz')
    g.raum = 2
    o = Op(sb, 1.40, 3.78, yk, 'seg', .28)
    ss = o.ss(.2)
    g.between(w, ss, o.lo(ss), o.hi(ss), z + .02, 'GlasHaus', **N0)
    g.raum = 0
    g.box(w, t.a, t.b, 3.64, 3.80, z, z + .10, 'TuerHolz', faces='ftb', **N0)
    for x in (sb - .35, sb, sb + .35):
        g.box(w, x - .02, x + .02, 3.78, float(o.hi(x)), z + .02, z + .06, 'TuerHolz', faces='flr', **N0)
    g.box(w, o.a, o.b, 4.36, 4.40, z + .02, z + .06, 'TuerHolz', faces='ftb', **N0)
    k = keller(g, w, se, 1.24, 1.24, 1.92, .06)
    g.panel(w, 0, w.L, SO - .02, 6.36, [ab(t, SO - .02), f], 0, PK, **KW)
    sockel(g, w, 0, w.L, [t, k], 0)
    g.box(w, sb - .86, sb + .86, FUSS, y0, -.3, .26, 'Granit', faces='flrt', **N0)
    for a, c in ((0, sb - .90), (sb + .90, se - .90), (se + .90, w.L)):
        nuten(g, w, a, c, 2.26, 5.75, 9, 0, (0, c == w.L))
    nuten(g, w, 0, w.L, 5.75, 6.02, 1, 0, (0, 1))
    flaeche(g, w, se - .90, se + .90, SO, 2.42, 0, .042, KT, 'flrt')
    saalwand(g, w, [(sb, 1.07), (se, 1.0)], [b, e], 0, w.L, 0, (0, 1))
    for y, h in ((3.05, .16), (2.78, .18)):                         # Schilder neben der Tür
        g.box(w, sb + .98, sb + 1.36, y, y + h, .042, .058, 'TafelBlau', faces='flrtb', **N0)


# ---------------------------------------------------------------- Flügel
def fluegelwand(g, w, achsen, eg, og1, og2, d=0.0, ecke=(0, 0), tueren=(), kell=(), feld=.86, ohne=(), gurt=True, nn=(2.26, 5.98, 9), bogen=(), so=SO, reihen=(3, 2)):
    """dreigeschossige Flügelfront. eg, og1, og2 = (y0, y1, Breite, Art, Stich, Kämpfer); tueren = [(s, Öffnung)] ersetzt das Erdgeschossfenster"""
    unten, oben = [o for _, o in tueren], []
    ts = [s for s, _ in tueren]
    for s in achsen:
        if s not in ts:
            y0, y1, br, k, r, q = eg
            unten.append(stock(g, w, s, br, y0, y1, d, k, r, tief=.20, fas=.11, spal=4, reihen=(2, 2), quer=q, raum=0))
        if s in bogen:
            oben.append(saal_bogen(g, w, s, d, None, False, False))
            continue
        for y0, y1, br, k, r, q in (og1, og2):
            oben.append(stock(g, w, s, br, y0, y1, d, k, r, tief=.20, fas=.11, spal=4, reihen=reihen if y1 - y0 > 2 else (2, 1), quer=q, raum=0))
    ks = [keller(g, w, s, 1.05, y, y + .50, d + .06) for s, y in kell]
    L = w.L
    g.panel(w, 0, L, so - .02, 6.40, [ab(o, so - .02) for o in unten], d, PK, **KW)
    sockel(g, w, 0, L, ks + [o for _, o in tueren], d, so)
    lochwand(g, w, 0, L, 6.55, 14.46, oben, d=d, mat=PK, **KW)
    X = list(achsen)
    for a, b in streifen(L, eg[2] / 2 + .115, X):
        nuten(g, w, a, b, nn[0], nn[1], nn[2], d, (a == 0 and ecke[0], b == L and ecke[1]))
    # über und unter den Fenstern laufen die Bänder durch
    for s in X:
        br = eg[2] / 2 + .115
        h = (nn[1] - nn[0]) / nn[2]
        oy = [o.top for _, o in tueren if _ == s]
        top = (oy[0] if oy else eg[1]) + .13
        i = int(math.ceil((top - nn[0]) / h))
        if nn[1] - (nn[0] + i * h) > .1:
            nuten(g, w, s - br, s + br, nn[0] + i * h, nn[1], nn[2] - i, d)
        if not oy:
            j = int((eg[0] - .13 - nn[0]) / h)
            if j > 0:
                nuten(g, w, s - br, s + br, nn[0], nn[0] + j * h, j, d)
    # Putzfelder der Obergeschosse: schmale Lisenen zwischen den Achsen
    E = [-.028 * bool(ecke[0])] + [e for s in sorted(X) for e in (s - feld, s + feld)] + [L + .028 * bool(ecke[1])]
    for a, b in zip(E[::2], E[1::2]):
        if b - a > .06:
            flaeche(g, w, a, b, 6.60, 14.44, d, d + .028, KW, 'flr')
    vor, g.grp = g.grp, 'nah'
    for s in X:
        if s in bogen:
            continue
        for y0, y1 in ((og1[1] + .42, og2[0] - .34),):              # Spiegel zwischen den Geschossen
            flaeche(g, w, s - br_(og1), s + br_(og1), y0, y1, d, d + .022, KW)
    g.grp = vor
    return unten


def br_(q):
    return q[2] / 2 + .115


EG_N, OG1_N, OG2_N = (3.55, 5.28, 1.10, 'rect', None, 4.62), (7.70, 10.40, 1.10, 'rect', None, 9.30), (12.50, 14.10, 1.10, 'rect', None, 13.35)


def tuer_n(g, w, s, br, y0, yt, y1, d=0.0, kind='rect', rise=None):
    """Haustür mit abgesetztem Oberfenster; Rückgabe: gemeinsame Wandöffnung"""
    o = Op(s, br, y0, y1 - (rise or 0), kind, rise)
    g.fenster(w, o, .26, d=d, frame=[(.12, 0), (.12, .04), (.02, .04), (0, .02)], mat=PK, glas=None, holz=None, **KP)
    z = d - .24
    tuer(g, w, s, br, y0, yt - .08, z, 1, 3, 'TuerHolz')
    g.raum = 2
    t = Op(s, br, yt + .06, y1 - (rise or 0), kind, rise)
    ss = t.ss(.2)
    g.between(w, ss, t.lo(ss), t.hi(ss), z + .02, 'GlasHaus', **N0)
    g.raum = 0
    g.box(w, o.a, o.b, yt - .10, yt + .08, z, d - .02, PK, faces='ftb', **KP)
    for x in (s - br / 4, s, s + br / 4):
        g.box(w, x - .016, x + .016, yt + .06, float(t.hi(x)), z + .02, z + .06, SPR, faces='flr', **N0)
    ym = (yt + y1) / 2
    g.box(w, o.a, o.b, ym - .015, ym + .015, z + .02, z + .06, SPR, faces='ftb', **N0)
    g.box(w, s - br / 2 - .14, s + br / 2 + .14, FUSS, y0, d - .26, d + .20, 'Granit', faces='flrt', **N0)
    return o


def fluegel(g):
    # Westseite des Nordflügels: Tür in der dritten Achse
    A = (1.60, 3.79, 5.89, 8.02, 10.95)
    t = tuer_n(g, NW, 5.89, 1.10, 1.32, 3.60, 5.28)
    fluegelwand(g, NW, A, EG_N, OG1_N, OG2_N, ecke=(1, 0), tueren=[(5.89, t)], kell=((1.60, 1.34), (8.02, 1.36)))
    schrift(g, NW, .62, 3.55, .30, '3', .05, 'Eisen', .15)
    for s, y in ((6.85, 3.05), (6.85, 2.80), (6.85, 2.55), (5.00, 2.95)):
        g.box(NW, s - .19, s + .19, y, y + .17, .042, .058, 'TafelBlau', faces='flrtb', **N0)
    # Nordseite, Eckschräge
    A = [2.16 + 4.0 * k for k in range(5)]
    fluegelwand(g, NN, A, EG_N, OG1_N, OG2_N, ecke=(1, 1), kell=((A[0], 1.52), (A[1], 1.36), (A[4], 1.28)), feld=.95)
    for y0, y1, d in ((FUSS, SO, .06), (SO - .02, 6.40, 0), (6.55, 14.46, 0)):
        g.rect(EK, 0, EK.L, y0, y1, d, PK, **(KT if d else KW))
    nuten(g, EK, 0, EK.L, 2.26, 5.98, 9, 0, (1, 1))
    flaeche(g, EK, .16, EK.L - .16, 6.95, 14.1, 0, .024, KW)
    # Ostseite: s zählt hier von Süden, die Achsen stehen in den Fotos von Norden
    L = OF.L
    A = [L - a for a in (1.77, 5.49, 8.98, 11.96, 15.3, 18.53, 21.86, 24.51, 27.05, 29.8, 32.38, 34.87)]
    fluegelwand(g, OF, A, EG_N, OG1_N, OG2_N, ecke=(0, 1), bogen=(A[10],))
    for s in (L - 10.45, L - 28.45):
        rohr(g, OF, s, 1.6, 14.35, .12, .055, 'Zink')
    rohr(g, NW, 9.81, 1.0, 14.3, .11, .055, 'Zink')
    rohr(g, NN, NN.L - .45, 1.0, 14.3, .11, .055, 'Zink')
    # Lichtschacht mit Geländer vor der Westhälfte der Nordseite
    w = NN
    a, b, t = 11.4, 18.9, 1.35
    g.sweep('Granit', [(a, .06), (a, t), (b, t), (b, .06)], [(-.16, 0), (-.16, 1.36), (0, 1.36), (0, 0)][::-1], w=w, caps=True, **N0)
    vor, g.grp = g.grp, 'nah'
    q = t - .08
    for y in (1.52, 2.26):
        g.tube('Eisen', [_r(w, a + .08, y, .06), _r(w, a + .08, y, q), _r(w, b - .08, y, q), _r(w, b - .08, y, .06)], .018, 5, **N0)
    for s in np.arange(a + .08, b, .125):
        g.box(w, s - .008, s + .008, 1.36, 2.26, q - .008, q + .008, 'Eisen', faces='flr', **N0)
    for s in (a + .08, b - .08):
        for e in np.arange(.18, q, .125):
            g.box(w, s - .008, s + .008, 1.36, 2.26, e - .008, e + .008, 'Eisen', faces='flr', **N0)
    g.grp = vor


# ---------------------------------------------------------------- Gesimse und Giebel
def gesimse(g):
    X = [N1, W0, F_.xz(FM - RIS, 0), F_.xz(FM - RIS, RT), F_.xz(FM + RIS, RT), F_.xz(FM + RIS, 0), W1]
    for p in (GURT, ARCH, KRANZ):
        g.sweep(PK, X, p, **KG)
    Y = [E1, E0, NS, NW0, N1]
    for p in (GURT, TRAUF):
        g.sweep(PK, Y, p, caps=True, **KG)
    # weißes Blechband über dem Kranzgesims, darüber die dunkle Rinne; hinter dem Giebel setzt beides aus
    for Q in ([N1, W0, F_.xz(FM - 4.3, 0)], [F_.xz(FM + 4.3, 0), W1]):
        g.sweep(PK, Q, [(.26, 14.90), (.26, 15.12), (.33, 15.14), (.33, 15.19)], **KP)
        g.sweep('RohrBraun', Q, [(.30, 15.13), (.40, 15.13), (.47, 15.19), (.48, 15.29), (.45, 15.29), (.42, 15.22), (.28, 15.20)], **N0)
    g.sweep('RohrBraun', [E1, E0, NS, NW0, N1], [(.36, 14.98), (.46, 14.98), (.53, 15.04), (.54, 15.14), (.51, 15.14), (.48, 15.07), (.34, 15.05)], **N0)


def giebel(g):
    w, d = F_, RT
    b, yb, yt = 4.52, 14.94, 16.94
    f = (yt - yb) / b
    P = [(FM - b, yb), (FM, yt), (FM + b, yb)]
    g.sweep(PK, P, [(.36, d - .25), (.36, d + .60), (.30, d + .58), (.24, d + .50), (.19, d + .47), (.17, d + .32), (.11, d + .28), (.06, d + .12), (0, d + .08), (0, d - .05)], w=w, plane='v', caps=True, **KG)
    g.poly(PK, [_r(w, FM - b, yb - .02, d - .06), _r(w, FM, yt, d - .06), _r(w, FM + b, yb - .02, d - .06)], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    x, z = w.xz(FM, d - .05)
    g.fig('ku_giebel', x, yb + .005, z, w.yaw(FM), .98, PK)
    k = .37 * math.hypot(1, f)
    ko = lambda s: yt + k - abs(s - FM) * f
    for q in (-1, 1):                                              # Blechdach bis in die Ziegelfläche
        e = FM + q * (b + .32)
        P = [_r(w, e, ko(e), d + .63), _r(w, FM, ko(FM), d + .63), _r(w, FM, ko(FM), -3.2), _r(w, e, ko(e), -.6)]
        g.dach('ZinkDach', P if q < 0 else P[::-1], age=.35, ash=0)
        a, c = np.array(_r(w, e, ko(e) - .03, d + .62)), np.array(_r(w, FM, ko(FM) - .03, d + .62))
        g.tube('Zink', [a, c], .022, 5, **N0)


# ---------------------------------------------------------------- Dach
def hoehe(d):
    """Dachhöhe im Abstand d hinter der Wand: unten flacher (Aufschiebling), dann 41 Grad"""
    return float(np.interp(d, [-.40, .70, 5.50, 6.325], [15.18, 15.92, 20.12, 20.84]))


def dachseite(g, eb, a0, a1, stufen, alt=.30):
    """Dachfläche vom Traufabstand stufen[0] bis stufen[-1]. eb(a, d) -> (u, v), a0(d) und a1(d) begrenzen sie seitlich"""
    for c, d in zip(stufen, stufen[1:]):
        P = [h_(*eb(f(q), q), hoehe(q)) for q in (c, d) for f in (a0, a1)]
        patch(g, *P, m=2 if d - c < 1.7 else 4, alt=alt)


VF, VO = 0.0, 28.2                                                 # Trauflinien West und Ost
UN, US, UH, UR = -12.35, 26.5, 9.1, .3                             # Nord, Süd (Garten), kleiner Hof Süd und Nord
VN, VA, VB = 6.95, 12.6, 19.75                                     # Nordflügel West, kleiner Hof West und Ost
B0 = (-.40, .70, 5.5)


def dach(g):
    m3 = (VO - VB) / 2                                              # halbe Breite des Ostflügels
    we, nn, oo, ss = (lambda a, d: (a, VF + d)), (lambda a, d: (0 + d, a)), (lambda a, d: (a, VO - d)), (lambda a, d: (US - d, a))
    dachseite(g, we, lambda d: d, lambda d: US - d, B0)
    dachseite(g, nn, lambda d: d, lambda d: VA - d, B0)
    dachseite(g, ss, lambda d: d, lambda d: VO - d, B0)
    dachseite(g, lambda a, d: (a, VA - d), lambda d: d, lambda d: UH + d, B0)
    dachseite(g, lambda a, d: (UH + d, a), lambda d: VA - d, lambda d: VB + d, B0[:2] + (m3,))
    dachseite(g, lambda a, d: (UH + d, a), lambda d: VA - d, lambda d: VO - d, (m3, 5.5))
    dachseite(g, lambda a, d: (a, VB + d), lambda d: UR - d, lambda d: UH + d, B0[:2] + (m3,))
    # Ostseite in einem Zug, über dem Ostflügelfirst nur noch die beiden hohen Teile; die Eckschräge hat eine eigene kleine Fläche
    e1 = 1.655
    dachseite(g, oo, lambda d: -11.38 + .414 * d, lambda d: US - d, (-.40, .70, e1))
    dachseite(g, oo, lambda d: UN + d, lambda d: US - d, (e1, m3))
    dachseite(g, oo, lambda d: UN + d, lambda d: UR - d, (m3, 5.5, 6.325))
    dachseite(g, oo, lambda d: UH + d, lambda d: US - d, (m3, 5.5))
    dachseite(g, lambda a, d: (UN + d, a), lambda d: VN + d, lambda d: 27.23 - .414 * d, (-.40, .70, e1))
    dachseite(g, lambda a, d: (UN + d, a), lambda d: VN + d, lambda d: VO - d, (e1, 5.5, 6.325))
    for c, d in ((-.40, .70), (.70, e1)):
        q = lambda e: (h_(UN + e, 27.23 - .414 * e, hoehe(e)), h_(-11.38 + .414 * e, VO - e, hoehe(e)))
        patch(g, *q(c), *q(d), n=1, m=2, alt=.3)
    dachseite(g, lambda a, d: (a, VN + d), lambda d: UN + d, lambda d: UR - d, B0 + (6.325,))
    dachseite(g, lambda a, d: (UR - d, a), lambda d: VN + d, lambda d: VB + d, B0[:2] + (m3,))
    dachseite(g, lambda a, d: (UR - d, a), lambda d: VN + d, lambda d: VO - d, (m3, 5.5, 6.325))
    # flaches Deck zwischen den Firsten
    y = hoehe(5.5)
    for P in ([(5.5, 5.5), (5.5, VA - 5.5), (UH + 5.5, VA - 5.5), (UH + 5.5, 5.5)], [(UH + 5.5, 5.5), (UH + 5.5, VO - 5.5), (US - 5.5, VO - 5.5), (US - 5.5, 5.5)]):
        g.poly('Blechdeck', [h_(u, v, y - .02) for u, v in P], n=(0, 1, 0), age=.5, ash=1)
    # Grate, Firste
    f = lambda a, b: first(g, h_(*a), h_(*b))
    p = lambda u, v, d: (u, v, hoehe(d) + .02)
    y = .70
    for ec, ri, dm in (((0, 0), (1, 1), 5.5), ((US, 0), (-1, 1), 5.5), ((US, VO), (-1, -1), 5.5), ((UN, VN), (1, 1), 6.325), ((UN, VO), (1, -1), 6.325)):
        k = lambda d: p(ec[0] + ri[0] * d, ec[1] + ri[1] * d, d)
        S = [-.36, .70, dm] if ec != (UN, VO) else [e1, dm]
        for a, b in zip(S, S[1:]):
            f(k(a), k(b))
    for q in (lambda d: p(UN + d, 27.23 - .414 * d, d), lambda d: p(-11.38 + .414 * d, VO - d, d)):
        f(q(-.36), q(.70))
        f(q(.70), q(e1))
    f(p(5.5, 5.5, 5.5), p(US - 5.5, 5.5, 5.5))
    f(p(UN + 6.325, VN + 6.325, 6.325), p(UN + 6.325, VO - 6.325, 6.325))
    f(p(UR - m3, VO - m3, m3), p(UH + m3, VO - m3, m3))
    f(p(5.5, 5.5, 5.5), p(5.5, VA - 5.5, 5.5))
    f(p(US - 5.5, 5.5, 5.5), p(US - 5.5, VO - 5.5, 5.5))
    # Schornsteine: zwei auf dem Hauptfirst, drei auf dem Nordflügel
    for u, v, y in ((5.6, 5.5, 20.12), (20.5, 5.5, 20.12), (UN + 6.325, 11.6 + 1.6, 20.84), (UN + 6.325, 16.8, 20.84), (UN + 6.325, 21.9, 20.84)):
        schornstein(g, u, v, y - .75, y + 1.55)
    # Gauben
    for o in (-8.26, -2.69, 2.69, 8.26):
        ochsenauge(g, F_, FM + o, .30, 15.30)
    for s in (NN.L - v + 6.92 for v in (10.9, 14.9, 18.9, 22.9)):
        segmentgaube(g, NN, s, .02, 15.42)
    segmentgaube(g, NW, 4.85, .02, 15.42)
    for u in (-6.4, -2.6, 5.3, 8.8, 12.2, 15.0):
        segmentgaube(g, OF, OF.L - (u + 11.44), .02, 15.42)


def schornstein(g, u, v, y0, y1, a=.52, b=.42):
    P = [E_(u + i * a, v + j * b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    P = P if flaeche2(P) < 0 else P[::-1]
    g.sweep(PK, P, [(.06, y0), (.06, y0 + .85), (0, y0 + .92), (0, y1 - .34), (.05, y1 - .30), (.08, y1 - .20), (.17, y1 - .15), (.19, y1 - .04)], closed=True, **KT)
    g.sweep('Zink', P, [(.20, y1 - .05), (.21, y1 - .01), (-.10, y1 + .04)], closed=True, **N0)
    g.poly('Zink', [(x, y1 + .035, z) for x, z in P], n=(0, 1, 0), **N0)


def _stirn(g, w, s, d, o, umriss, y0, k=KP, mat=PK):
    """Gaubenstirn: Fläche zwischen Öffnung und Umriss umriss(x) -> y; y0 = Fuß"""
    S = np.unique(np.round(np.concatenate([umriss[0], o.ss(.4 if lmlib.GROB else .1), [o.a, o.b]]), 5))
    top = lambda x: float(np.interp(x, umriss[0], umriss[1]))
    n = (w.n[0][0], 0, w.n[0][1])
    for a, b in zip(S, S[1:]):
        c = (a + b) / 2
        if o.a < c < o.b:
            h = lambda x: float(o.hi(min(max(x, o.a + 1e-4), o.b - 1e-4)))
            l = lambda x: float(o.lo(min(max(x, o.a + 1e-4), o.b - 1e-4)))
            g.poly(mat, [_r(w, x, y, d) for x, y in ((a, h(a)), (a, top(a)), (b, top(b)), (b, h(b)))], n=n, **k)
            g.poly(mat, [_r(w, x, y, d) for x, y in ((a, y0), (a, l(a)), (b, l(b)), (b, y0))], n=n, **k)
        else:
            g.poly(mat, [_r(w, x, y, d) for x, y in ((a, y0), (a, top(a)), (b, top(b)), (b, y0))], n=n, **k)


def _haube(g, w, s, d, S, H, tief, ueber=.12, mat='ZinkDach', stirn=PK, kg=KG):
    """gebogenes Gaubendach mit Gesims an der Stirn; reicht um tief in die Dachfläche"""
    S, H = np.array(S), np.array(H)
    n = len(S)
    V, N = np.empty((n, 3, 3)), np.empty((n, 3, 3))
    dh = np.gradient(H, S)
    q = s + (S - s) * (1 + ueber / max(.2, S[-1] - s))
    for i in range(n):
        k = np.array([w.t[0][0], 0, w.t[0][1]]) * -dh[i] + np.array([0, 1.0, 0])
        for j, e in enumerate((d + .17, d - .5, d - tief)):
            V[i, j], N[i, j] = _r(w, float(q[i]), float(H[i]) + .10, e), k / np.linalg.norm(k)
    g.grid(mat, V, N, np.stack([np.repeat(S[:, None], 3, 1), np.repeat([[0, .66, tief]], n, 0)], -1), age=.35, ash=0)
    for i in (0, -1):                                              # Untersicht des Überstands: Das Blech liegt über der Wange, von unten sähe man sonst dessen Rückseite
        e = 1 if i else -1
        g.poly(stirn, [_r(w, float(a), float(b), t) for a, b, t in ((q[i], H[i] + .095, d + .1), (q[i], H[i] + .095, d - tief), (S[i], H[i] - .01, d - tief), (S[i], H[i] - .01, d + .1))],
               n=(w.t[0][0] * e * .6, -.8, w.t[0][1] * e * .6), **kg)
    g.sweep(stirn, [(float(a), float(b)) for a, b in zip(q, H)], [(.105, d - .05), (.105, d + .17), (.075, d + .175), (.05, d + .13), (.02, d + .08), (0, d + .05), (0, d)], w=w, plane='v', caps=True, **kg)


def segmentgaube(g, w, s, d, y0, br=.82, h=1.15, prof=((-.4, .7, 5.5), (15.18, 15.92, 20.12))):
    """Gaube mit Stichbogenfenster; die Wangen schwingen am Fuß aus"""
    b, yb = br / 2 + .20, y0 + .20
    o = Op(s, br, yb, yb + h - .12, 'seg', .12)
    g.raum = 0
    g.fenster(w, o, .12, d=d, frame=[(.07, 0), (.07, .03), (0, .02)], mat=PK, cols=2, rows=1, bar=.035, rahmen=.045, glas='GlasHaus', holz=SPR, **KP)
    verglast(g, w, o, d - .10, 4, [yb + h * .32], yb + h * .62, .025)
    S = np.linspace(s - b, s + b, 9)
    H = yb + h + .20 - .20 * ((S - s) / b) ** 2
    _stirn(g, w, s, d, o, (S, H), y0 - .3)
    # ausschwingender Fuß und Wange
    yo = float(H[0])
    F = [(b + .34, y0 - .15), (b + .20, y0 + .12), (b + .08, y0 + .42), (b + .02, y0 + .75), (b, yo)]
    tf = lambda y: -max(0.0, float(np.interp(y, prof[1], prof[0])))
    n = (w.n[0][0], 0, w.n[0][1])
    for q in (-1, 1):
        for (a, ya), (c, yc) in zip(F, F[1:]):
            g.poly(PK, [_r(w, s + q * x, y, d) for x, y in ((b - .001, ya), (a, ya), (c, yc), (b - .001, yc))], n=n, **KP)
            m = np.array([w.t[0][0] * q, .3, w.t[0][1] * q])
            g.poly(PK, [_r(w, s + q * a, ya, d), _r(w, s + q * c, yc, d), _r(w, s + q * c, yc, min(d, tf(yc) - .1)), _r(w, s + q * a, ya, min(d, tf(ya) - .1))], n=tuple(m / np.linalg.norm(m)), **KP)
    # Das Blech liegt über der Wange 16 cm höher als deren Oberkante. Ohne diesen Streifen sieht man darunter ins Innere.
    for q in (-1, 1):
        t = min(d, tf(yo) - .1)
        g.poly(PK, [_r(w, s + q * b, yo - .01, d), _r(w, s + q * b, yo + .15, d), _r(w, s + q * b, yo + .15, t), _r(w, s + q * b, yo - .01, t)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KP)
    _haube(g, w, s, d, S, H, 2.3 + .4)


def ochsenauge(g, w, s, d, y0, holz=SPR):
    """Rundfenstergaube: Kreis mit vier Speichen und innerem Ring, Verdachung mit Ohren"""
    d = -d
    r, ym, b = .37, y0 + .78, .62
    o = Op(s, 2 * r, ym - r, ym + r, 'oval', n=20)
    g.raum = 2
    g.fenster(w, o, .13, d=d, frame=[(.14, 0), (.14, .05), (.10, .07), (.03, .04), (0, .02)], mat=PK, cols=1, rows=1, bar=.03, rahmen=.045, glas='GlasHaus', holz=holz, **KP)
    g.raum = 0
    vor, g.grp = g.grp, 'nah'
    z = d - .11
    I = Op(s, .30, ym - .15, ym + .15, 'oval', n=12)
    g.sweep(holz, I.contour(), [(.012, z), (.012, z + .03), (-.012, z + .03), (-.012, z)], w=w, plane='v', closed=True, **N0)
    for a in range(4):
        c, e = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
        g.tube(holz, [_r(w, s + q * c, ym + q * e, z + .015) for q in (.15, r)], .013, 4, **N0)
    g.grp = vor
    # Umriss: gerade Schultern, darüber Halbkreis
    rb = .58
    A = np.linspace(math.pi, 0, 15)
    S = np.concatenate([[s - b, s - rb - .001], s + rb * np.cos(A)[1:-1], [s + rb + .001, s + b]])
    H = np.concatenate([[ym + .12] * 2, ym + .12 + rb * np.sin(A)[1:-1], [ym + .12] * 2])
    _stirn(g, w, s, d, o, (S, H), y0 - .25)
    flaeche(g, w, s - b - .05, s + b + .05, y0 - .05, y0 + .08, d, d + .06, KG)
    for q in (-1, 1):
        x = s + q * b
        P = [(d, y0 - .3), (d, ym + .12), (d - 1.3, ym + .12), (d - .5, y0 - .3)]
        g.poly(PK, [_r(w, x, y, e) for e, y in P], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KP)
        g.box(w, min(x, x + q * .16), max(x, x + q * .16), ym + .02, ym + .20, d - .10, d + .10, PK, faces='flrtb', **KG)      # Ohren
    A = np.linspace(math.pi, 0, 13)
    _haube(g, w, s, d, s + (rb + .02) * np.cos(A), ym + .14 + (rb + .02) * np.sin(A), 1.75, .06)
    for q in (-1, 1):
        g.dach('ZinkDach', [_r(w, s + q * a, ym + .20, e) for a, e in ((rb - .05, d + .1), (b + .16, d + .1), (b + .16, d - 1.4), (rb - .05, d - 1.4))][::-q], **N0)


def kollision(g):
    g.kol([W0, W1, E_(26.6, 28.2), E0, NS, NW0, N1], -.5, 15.0)
    g.kol([E_(3, 3), E_(23, 3), E_(23, 25), E_(-3, 25), E_(-3, 22), E_(3, 9)], 14.9, 19.2)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(17.0, 0), (20.2, .3)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    hauptfront(g)
    balkon(g)
    hauptnord(g)
    fluegel(g)
    gesimse(g)
    giebel(g)
    dach(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts leuchtet nur das Portal unter dem Balkon, die Front bekommt schwaches Streulicht"""
    out = []
    for o, d, y, watt in ((-1.0, 1.35, 6.2, 90), (1.0, 1.35, 6.2, 90), (-6.9, 3.6, 1.2, 150), (6.9, 3.6, 1.2, 150)):
        x, z = F_.xz(FM + o, RT + d)
        out.append(((x, y, z), watt))
    return out
