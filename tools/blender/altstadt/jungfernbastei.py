"""Jungfernbastei: die geböschten Festungsmauern unter dem Brühlschen Garten von der Kunstakademie bis zum Hofgärtnerhaus,
Moritzmonument an der Nordostecke, Bärenzwinger mit Gittertoren und Poterne, obere Gartenmauer.

Verlauf aus der Karte (Oberkante), Höhen aus dem Laserscan, Gliederung aus Fotos von der Carolabrücke und aus dem Zwinger.
"""
import contextlib
import math
import numpy as np
from lmlib import *
from stadtlib import *
from terrassenlib import *

OX, OZ = 1040.0, -250.0
INFO = {"file": "jungfernbastei.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 8.0, "zelle": 34.0, "boden": -4.2,
        "notes": "Jungfernbastei mit Bärenzwinger und Moritzmonument; Lage OSM, Höhen Laserscan, Gliederung aus Fotos."}
ANSICHTEN = {
    'nordost': ((1150, 6, -352), (1085, 0, -290), 46, (330, 40)), 'moritz': ((1112.5, -1.5, -311.5), (1103, .6, -301.5), 52, (330, 40)), 'moritz_n': ((1100, -2.4, -317), (1103, .3, -302), 46, (330, 40)),
    'nord': ((985, -2.4, -335), (1010, 1, -308), 60, (300, 40)), 'west': ((900, -2.4, -322), (950, 0, -311), 60, (300, 40)), 'zwinger': ((1080, -1.2, -178), (1058, -.2, -190), 64, (30, 50)),
    'tore': ((1068, -1.4, -188), (1071, 0, -171), 70, (30, 50)), 'oben': ((1080, 6.4, -300), (1040, 5.6, -303), 60, (330, 45)), 'luft': ((1170, 55, -350), (1050, 0, -250), 42, (330, 45)),
}
q_ = lambda L: [(x - OX, z - OZ) for x, z in L]
A = q_([(1105.3, -138.2), (1083.0, -160.1), (1076.4, -166.6), (1070.6, -172.2), (1052.5, -189.98)])
B = q_([(1052.5, -189.98), (1068.5, -196.6), (1082.5, -202.3), (1095.7, -253.7), (1106.1, -295.1), (1105.75, -297.6), (1104.95, -300.0), (1103.55, -302.1), (1101.4, -303.8), (1098.7, -304.8), (1000.0, -309.6), (960.63, -311.43)])
D = q_([(960.63, -311.43), (959.52, -312.42), (925.78, -314.69), (925.11, -314.37), (924.89, -313.76), (924.95, -312.96), (928.11, -311.5), (922.04, -298.96)])
GARTEN = q_([(1066.6, -293.4), (1066.6, -304.0), (1036.2, -304.0), (1036.2, -300.6)])
KR = 4.72
BO = .115
bel = lambda x, z: gelaende.belag(x + OX, z + OZ)
stufe_ = lambda x, z: float(np.interp(-x, [-1078.6 + OX, -1072.6 + OX], [3.30, KR]))



def fuss_b(x, z):
    """Bodenhöhe vor der Mauer: Uferstraße, Ostwiese, Zwinger (Laserscan)"""
    if x < 1098 - OX and z < -290 - OZ:
        return -4.25
    return float(np.interp(-(z + OZ), [196, 199, 202.3, 253.7, 295.1, 304], [-3.1, -2.9, -2.5, -2.85, -3.65, -4.2]))


fuss_a = lambda x, z: float(np.interp(x + OX, [1064, 1072, 1078, 1084, 1092, 1099, 1105.3], [-3.15, -3.15, -2.4, -1.75, -1.1, .3, .9]))


@contextlib.contextmanager
def geneigt(g, n, oben, b):
    """alles, was darin entsteht, folgt der Mauerböschung: je Meter unter der Oberkante um b nach außen"""
    alt = type(g).add
    n = np.array(n, float)

    def add(self, mat, V, N, UV, F, **k):
        V = np.array(V, float).reshape(-1, 3).copy()
        d = b * np.maximum(0, oben - V[:, 1])
        V[:, 0] += n[0] * d
        V[:, 2] += n[1] * d
        return alt(self, mat, V, N, UV, F, **k)
    type(g).add = add
    try:
        yield
    finally:
        type(g).add = alt


def mauern(g):
    # Flussseite und Ostseite: durchgehend geböscht, ohne Gurt, vom Elbnebel geschwärzt
    nord, ost = [9, 10], [1, 2, 3, 4, 5, 6, 7, 8]
    futtermauer(g, B, lambda x, z: KR, None, BO, fuss_b, (.92, .92, .90), nur=nord, tiefe=1.2, belag=bel)
    futtermauer(g, B, lambda x, z: KR, None, BO, fuss_b, (.80, .80, .90), nur=ost, tiefe=1.2, belag=bel)
    # gegen die Kunstakademie springt die Mauer vor und trägt einen Rundstab
    futtermauer(g, D, lambda x, z: KR, lambda x, z: 3.05, BO, lambda x, z: -4.6, (.90, .93, .95), tiefe=1.2, belag=bel)
    fugenkern(g, B[-2], B[-1], D[1], -6.0, KR - .4)
    fugenkern(g, A[-2], A[-1], B[1], -1.0, KR - .4)
    # Zwickel, an denen zwei Plattenstreifen stumpf aneinanderstoßen
    ort = lambda P: [(x - OX, z - OZ) for x, z in P]
    platte(g, ort([(919.4, -299.5), (922.3, -299.3), (924.9, -298.6), (924.3, -295.3), (920.0, -295.5)]), auflage(B + D, lambda x, z: KR, 2.9, bel), tief=1.3)
    platte(g, ort([(957.6, -311.0), (961.8, -311.0), (961.8, -307.9), (957.6, -307.9)]), auflage(B, lambda x, z: KR, 2.9, bel))
    platte(g, ort([(1049.8, -193.2), (1054.2, -192.6), (1053.2, -190.35), (1052.45, -189.9), (1051.6, -189.0), (1049.8, -187.2)]), auflage(B, lambda x, z: KR, 2.9, bel))
    # Zwingerwand unter dem Hofgärtnerhaus
    futtermauer(g, A, stufe_, lambda x, z: stufe_(x, z) - 3.15, .06, fuss_a, (.66, .84, .90), kante=2.2, tiefe=1.2, belag=bel, frei=True)
    for P, kr in ((A, stufe_), (B, lambda x, z: KR), (D, lambda x, z: KR)):
        gelaender(g, P, lambda x, z: kr(x, z) + .005, -.42, 2.0, 1.05, schmuck=False)
    for i, a in ((0, .30), (1, .86), (2, .86)):
        futtermauer(g, GARTEN, lambda x, z: 7.05, None, .03, lambda x, z: 4.7, (a, a, .85), kante=1.6, tiefe=.5, sims=.14, nur=[i], belag=bel, frei=True)
    gelaender(g, GARTEN, lambda x, z: 7.055, -.30, 2.0, .95, schmuck=False)
    # Tür in der helleren Ostwange der Gartenmauer
    w = Wand([GARTEN[0], GARTEN[1]])
    g.box(w, 4.3, 5.9, 4.7, 6.75, 0, .10, 'Stone', c=.02, age=.35, ash=0)
    g.box(w, 4.48, 5.72, 4.72, 6.58, .02, .13, 'Blechdeck', c=.01, **N0)


def poterne(g):
    """kurze Bogenöffnung in der Nordwand des Zwingers mit Holztor in der Tiefe"""
    a, b = np.array(B[0]), np.array(B[1])
    w = Wand([tuple(a), tuple(b)])
    f = -3.1
    o = Op(5.6, 2.55, f - .4, -1.75, 'arch', n=18)
    o.rise, o.top = 1.15, -1.75 + 1.15
    tz = np.array(w.xz(1.0)) - np.array(w.xz(0))
    with geneigt(g, (-tz[1], tz[0]), KR, BO):
        g.panel(w, 0, w.L, f - 1.2, KR - .36, [o], age=.86, ash=1.0)
        bogenring(g, w, o, .42, .07, 13, .06, alt=(.78, .9), tief=1.1)
        g.rect(w, o.a - .1, o.b + .1, f - .4, o.top + .1, -1.1, 'TuerHolz', **N0)
        for s in (o.a + .08, o.c - .02, o.b - .12):
            g.box(w, s, s + .06, f, o.top, -1.1, -1.05, 'Eisen', **N0)
        for y in (f + .5, f + 1.9):
            g.box(w, o.a, o.b, y, y + .07, -1.1, -1.06, 'Eisen', **N0)
        g.box(w, 8.3, 9.1, -1.9, -1.1, .0, .08, 'Zink', c=.01, **N0)        # Schaukasten
        g.box(w, 8.36, 9.04, -1.84, -1.16, .08, .085, 'Milchglas', **N0)
        for s in (10.2, 12.6):                                             # Steinbank
            g.box(w, s, s + .25, f - .2, f + .42, .0, .42, c=.02, age=.9, ash=0)
        g.box(w, 9.9, 13.2, f + .42, f + .56, .0, .55, c=.03, age=.88, ash=0)
    loft(g, 'Stone', [tuple(a), tuple(b)], lambda s, x, z: [(q, KR + h) for q, h in ((0, -.36), (.05, -.35), (.05, -.28), (.18, -.20), (.24, -.18), (.24, -.03), (.21, 0))], age=.9, ash=0)
    loft(g, 'Platten', [tuple(a), tuple(b)], lambda s, x, z: [(.21, KR), (-.45, KR), (-2.9, KR + .015)], age=.55, ash=1.0)
    p, q, m0, m1 = w.xz(0, .1), w.xz(w.L, .1), w.xz(w.L, -2.9), w.xz(0, -2.9)
    g.col += quad((p[0], f - 1, p[1]), (q[0], f - 1, q[1]), (q[0], KR + 1, q[1]), (p[0], KR + 1, p[1]))
    g.col += quad((p[0], KR, p[1]), (q[0], KR, q[1]), (m0[0], KR, m0[1]), (m1[0], KR, m1[1]))


def gittertore(g):
    """Rundstahlgitter vor den gewölbten Kammern unter dem Hofgärtnerhaus"""
    w = Wand([A[-2], A[-1]])
    v = Wand([A[-3], A[-2]])
    for u, s, b, h in ((w, w.L - 9.0, 3.3, 3.5), (w, w.L - 17.2, 3.2, 3.4), (v, v.L - 2.6, 2.9, 3.3)):
        f = -3.1
        an = .06 * 4.2 + .06
        # dunkle Bogennische, vom Gitter verdeckt
        X = np.array([(s + b * .46 * math.cos(t), f + h * .52 + b * .46 * .85 * math.sin(t)) for t in np.linspace(0, math.pi, 15)] + [(s - b * .46, f - .1), (s + b * .46, f - .1)])
        V, N = u.map(X[:, 0], X[:, 1], .05 + .06 * np.maximum(0, 1.4 - X[:, 1]) + .03, np.repeat([[0, 0, 1.0]], len(X), 0))
        g.add('TuerDunkel', V, N, X, [(0, i, i + 1) for i in range(1, len(X) - 1)], age=1, ash=0)
        d = an + .12
        for a0, a1, y0, y1 in ((-b / 2, -b / 2 + .07, 0, h), (b / 2 - .07, b / 2, 0, h), (-.035, .035, 0, h), (-b / 2, b / 2, h - .07, h), (-b / 2, b / 2, .04, .11), (-b / 2, b / 2, h * .5, h * .5 + .06)):
            g.box(u, s + a0, s + a1, f + y0, f + y1, d, d + .07, 'Eisen', faces='flrtb', **N0)
        for q in (-1, 1):                                                  # Halter in der Mauer
            for y in (.4, h - .3):
                g.box(u, s + q * (b / 2 - .04) - .03, s + q * (b / 2 - .04) + .03, f + y, f + y + .06, 0, d, 'Eisen', faces='lrtb', **N0)
        vor, g.grp = g.grp, 'nah'
        for i in range(1, int(b / .155)):
            p, q = u.xz(s - b / 2 + i * .155, d + .035), None
            stab(g, (p[0], f + .05, p[1]), (p[0], f + h - .03, p[1]), .009)
        p, q = u.xz(s - b / 2, d + .03), u.xz(s + b / 2, d + .03)
        for i in range(1, int(h / .155)):
            stab(g, (p[0], f + i * .155, p[1]), (q[0], f + i * .155, q[1]), .009)
        g.grp = vor
        for q in (-1, 1):                                                  # Strahler über dem Tor
            x = s + q * (b / 2 - .3)
            g.box(u, x - .10, x + .10, f + h + .35, f + h + .43, .12, .42, 'Zink', c=.01, **N0)


# ---------------------------------------------------------------- Moritzmonument
def kragen(g, w, h, d, prof, alt, mat='Stone', zu=True, unter=False):
    """Gesims um drei Seiten eines Vorbaus mit halber Breite h und Tiefe d; prof = [(Ausladung, Höhe)]"""
    m = w.L / 2
    g.sweep(mat, [(m - h, -.8), (m - h, d), (m + h, d), (m + h, -.8)], prof, w=w, age=alt, ash=0)
    if unter:                                                 # Balken über den freien Säulen: Untersicht
        o, y = prof[0]
        g.poly(mat, [(p[0], y, p[1]) for p in (w.xz(m - h - o, -.8), w.xz(m - h - o, d + o), w.xz(m + h + o, d + o), w.xz(m + h + o, -.8))], n=(0, -1, 0), age=alt, ash=0)
    if zu:
        o, y = prof[-1]
        P = [w.xz(m - h - o, -.8), w.xz(m - h - o, d + o), w.xz(m + h + o, d + o), w.xz(m + h + o, -.8)]
        g.poly(mat, [(p[0], y, p[1]) for p in P], n=(0, 1, 0), age=alt, ash=0)


def moritz(g):
    c, n = np.array([1103.3 - OX, -301.7 - OZ]), np.array([.735, -.678])
    t = np.array([n[1], -n[0]])
    w = Wand([tuple(c - t * 2), tuple(c + t * 2)])
    m = 2.0
    k = lambda a: dict(age=a, ash=0)
    # geböschter Pfeiler
    F = lambda y: (1.34 - .055 * (y + 4.4), 1.62 - .115 * (y + 4.4))
    Y = [-4.9, -3.9, -3.0, -2.1, -1.25]
    for y0, y1 in zip(Y, Y[1:]):
        (b0, d0), (b1, d1) = F(y0), F(y1)
        for a, b, c_, e in (((-b0, d0), (b0, d0), (b1, d1), (-b1, d1)), ((-b0, -.8), (-b0, d0), (-b1, d1), (-b1, -.8)), ((b0, d0), (b0, -.8), (b1, -.8), (b1, d1))):
            q = [w.xz(m + p[0], p[1]) for p in (a, b, c_, e)]
            g.poly('Stone', [(q[0][0], y0, q[0][1]), (q[1][0], y0, q[1][1]), (q[2][0], y1, q[2][1]), (q[3][0], y1, q[3][1])], age=.55 + .25 * (y0 < -3.5), ash=1.0)
    g.box(w, m - .28, m + .28, -4.4, -1.3, .8, 1.74, faces='flr', c=.03, **k(.12))        # helle Mittellisene
    kragen(g, w, 1.04, 1.16, [(0, -1.3), (.05, -1.27), (.08, -1.18), (.20, -1.08), (.26, -1.02), (.26, -.92), (.20, -.86), (.12, -.80), (.10, -.74)], .30, zu=False)
    for s in (-.95, .95):
        konsole(g, w, m + s, -1.0, -.42, .30, 1.42, **k(.25))
    g.sweep('Stone', [(m - 1.12, -.8), (m - 1.12, 1.18), (m + 1.12, 1.18), (m + 1.12, -.8)], [(0, -.76), (0, .30)], w=w, **k(.14))
    R = [(m - .72, -.60), (m + .72, -.60), (m + .72, .16), (m - .72, .16)]
    g.sweep('Stone', R if flaeche2(R) < 0 else R[::-1], [(-.08, 1.18), (-.08, 1.22), (-.03, 1.24), (0, 1.19)], w=w, plane='v', closed=True, **k(.4))
    kragen(g, w, 1.12, 1.18, [(0, .28), (.05, .30), (.10, .36), (.16, .40), (.16, .48), (.05, .52)], .28)
    # Reliefnische zwischen zwei Säulen
    g.rect(w, m - 1.2, m + 1.2, .5, 3.5, .62, 'Stone', **k(.22))
    for q in (-1, 1):
        g.box(w, m + q * 1.08 - .14, m + q * 1.08 + .14, .52, 3.42, -.8, 1.0, faces='flr', c=.01, **k(.16))
        x, z = w.xz(m + q * 1.06, 1.14)
        g.lathe('Stone', (x, z), [(.17, .52), (.17, .60), (.135, .64), (.15, .69), (.12, .73), (.115, 1.5), (.13, 1.54), (.115, 1.58), (.10, 3.02), (.12, 3.04), (.10, 3.08), (.16, 3.22), (.18, 3.30), (.18, 3.36)], 14, **k(.12))
    yw = w.yaw(m)
    for name, s, y, d, dr, h in (('held', -.40, .54, .96, .75, 2.05), ('held', .42, .54, .96, -.75, 2.05), ('heil_c', -.80, .56, .82, .5, 1.72), ('heil_f', .84, .56, .80, -.5, 1.72), ('bueste', .05, 2.62, .74, 0, .66), ('engel', -.52, 2.58, .70, .2, .62), ('wappen', .62, 2.70, .66, 0, .50)):
        x, z = w.xz(m + s, d)
        g.fig(name, x, y, z, yw + dr, h, 'Stone')
    kragen(g, w, 1.16, 1.18, [(0, 3.36), (.03, 3.38), (.03, 3.48), (.05, 3.49), (.05, 3.60), (.02, 3.61), (.02, 3.92), (.07, 3.94), (.10, 4.0), (.22, 4.05), (.24, 4.16), (.28, 4.20), (.28, 4.26)], .22, unter=True)
    for i in range(7):                                                     # Triglyphen und Scheiben im Fries
        s = m - 1.05 + .35 * i
        g.box(w, s - .07, s + .07, 3.62, 3.92, 1.2, 1.23, c=.01, **k(.35))
        if i < 6:
            g.scheibe(w, s + .175, 3.77, [(.075, 1.20), (.07, 1.225), (.03, 1.215), (0, 1.235)], 10, **k(.3))
    kragen(g, w, 1.10, 1.10, [(0, 4.2), (0, 4.42), (-.05, 4.46), (-.4, 4.6)], .5)
    # Schrifttafeln auf den anschließenden Mauern
    for P, sp in ((((1107.05, -296.2), (1105.75, -299.75)), 1), (((1101.55, -304.95), (1098.1, -305.65)), -1)):
        v = Wand(q_(P))
        L = v.L
        a, b = (.35, L + 1.0) if sp > 0 else (-1.0, L - .35)
        g.box(v, a, b, -.55, 2.15, -1.2, .22, 'Stone', faces='flrtb', c=.03, **k(.20))
        g.box(v, a + .28, b - .28, .0, 1.70, .22, .24, 'Stone', c=.01, **k(.06))
        T = [(a + .22, -.06), (b - .22, -.06), (b - .22, 1.76), (a + .22, 1.76)]
        g.sweep('Stone', T if flaeche2(T) < 0 else T[::-1], [(-.10, .22), (-.10, .27), (-.05, .29), (0, .24), (0, .22)], w=v, plane='v', closed=True, **k(.32))
        for y0, pr in ((2.12, [(0, 0), (.05, .03), (.12, .10), (.14, .18), (.02, .22)]), (-.75, [(-.04, 0), (.02, .03), (.10, .10), (.12, .18), (0, .22)])):
            g.sweep('Stone', [(a, -1.0), (a, .22), (b, .22), (b, -1.0)], [(o, y0 + y) for o, y in pr], w=v, **k(.38))
        for s in (a + .35, b - .35):
            konsole(g, v, s, -1.45, -.74, .30, .34, **k(.4))
        # geschweifter Aufsatz zum Mittelbau
        e, i = (a + .1, b) if sp > 0 else (b - .1, a)
        th = np.linspace(0, math.pi / 2, 9)
        K = [(e + (i - e) * (1 - math.cos(x)) * .98, 2.36 + 1.55 * (1 - math.sin(x)) * 0 + 1.55 * (1 - math.cos(x)) ** 1.6) for x in th]
        R = [(e, 2.32)] + K + [(i, 2.32)]
        R = R if flaeche2(R) < 0 else R[::-1]
        V, N = v.map(np.array([p[0] for p in R]), np.array([p[1] for p in R]), np.full(len(R), .16), np.repeat([[0, 0, 1.0]], len(R), 0))
        g.poly('Stone', [tuple(p) for p in V], n=tuple(N[0]), **k(.30))
        g.sweep('Stone', R, [(-.08, .16), (-.08, .22), (0, .22), (0, -1.0)], w=v, plane='v', closed=True, **k(.42))
        g.scheibe(v, e + (.22 if sp > 0 else -.22), 2.62, [(.26, .10), (.26, .26), (.18, .29), (.16, .24), (.09, .24), (.07, .30), (0, .31)], 18, **k(.35))
    g.kol([w.xz(m - 1.3, -.5), w.xz(m - 1.3, 1.7), w.xz(m + 1.3, 1.7), w.xz(m + 1.3, -.5)], -5, 4.4)


def bau():
    g = Geo()
    mauern(g)
    poterne(g)
    gittertore(g)
    moritz(g)
    return g


def strahler():
    return []
