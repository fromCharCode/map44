"""Gewandhaus an der Ringstraße (1768 bis 1770, nach 1945 als Hotel ausgebaut).

Hellgelbe Putzfronten mit ockerfarbenen Fensterfeldern, Lisenen und weißen Gewänden: Ringfront mit 15 Achsen in fünf Dreiergruppen
und Dreiecksgiebel, Nordfront 9, Südfront 8 Achsen, im Westen ein schlichter Zwischentrakt mit acht Achsen und vier
Fensterreihen. An der Nordwestecke steht der Dinglingerbrunnen. Grundriss aus LoD2, First als umlaufender Ring aus dem
Luftbild, Achsen und Höhen aus acht Fotos; Hofseiten und Glasdach nur nach dem Luftbild.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from landhauslib import verdachung, bogendach, fang, CR, HF, KP, KG, KW, KT, N0
import kurlaender as ku
from kurlaender import _r, flaeche
from kanzleihaus import patch, first
from rathauslib import rohr, stufen, laibung, gaube
from taschenlib import wandlaterne_klein
from akademielib import schrift

OX, OZ, OY = 810.0, 224.0, 0.0
INFO = {"file": "gewandhaus.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": .9,
        "titel": "Gewandhaus"}
P_ = lambda x, z: (x - OX, z - OZ)
W_ = lambda *P: Wand([P_(*q) for q in P])
A, B, D, E, G = (807.73, 194.38), (836.31, 206.85), (807.09, 251.62), (783.30, 235.22), (803.47, 204.17)
RING = [P_(*q) for q in (D, B, A, G, E)]
R_, N_, WA, WG, S_ = W_(D, B), W_(B, A), W_(A, G), W_(G, E), W_(E, D)
FI = dict(D=P_(806.1, 244.1), B=P_(828.4, 209.4), A=P_(811.0, 201.45), E=P_(790.2, 233.5), G=P_(805.9, 209.3))            # First
HOF = [P_(*q) for q in ((810.68, 208.56), (818.78, 213.49), (806.51, 232.38), (798.56, 227.21))]                      # NW, NO, SO, SW
HELL, OCKER, NUT = 'PutzGewand', 'PutzGewandFeld', 'PutzGewandNut'
Y0, YS, YG, YGO, YT = .30, 2.56, 6.20, 6.52, 16.10                  # Wandfuß, Sockelband, Gurt, Traufgesims
F1, F2, FE = (7.55, 9.88), (12.25, 14.55), (2.72, 5.10)             # Fenster der Obergeschosse und des Erdgeschosses
YN, YHI, YFI = 20.05, 17.90, 23.80                                  # Dachknick, Hoftraufe, First
BR, FB = 1.18, 1.14                                                 # Glasbreite, halbe Breite der Ockerfelder
PROF = ([.46, .10, -.62, -1.12], [16.78, 17.18, 18.60, YN])         # Mansarde: Abstand vor der Wand, Höhe


def ed(y):
    """Abstand der Dachfläche vor der Wand in Höhe y"""
    return float(np.interp(y, PROF[1] + [YFI], PROF[0] + [-5.2]))


# ---------------------------------------------------------------- Fenster
def fenster_(g, w, s, yy, d, br=BR, kind='rect', rise=None, fas=.17, raum=5, reihen=(3, 2), quer=.60, spal=4, tief=.20):
    y0, y1 = yy
    return ku.stock(g, w, s, br, y0, y1, d, kind, rise, tief=tief, fas=fas, vorn=.055, spal=spal, reihen=reihen, quer=y0 + (y1 - y0) * quer, raum=raum, rahmen=.06, holz=HF, mat=CR, kp=KP)


def krone(g, w, s, art, d):
    """Verdachung des ersten Obergeschosses über einem weißen Fries"""
    y = F1[1] + .16
    flaeche(g, w, s - BR / 2 - .15, s + BR / 2 + .15, y, y + .36, d, d + .045, KP, 'flrtb', CR)
    b = BR / 2 + .34
    if art == 'gerade':
        verdachung(g, w, s, 2 * b, y + .32, y + .58, .30, d)
    elif art == 'segment':
        S = np.linspace(s - b + .06, s + b - .06, 9)
        g.between(w, S, np.full(9, y + .34), y + .42 + .40 * (1 - ((S - s) / b) ** 2), d + .05, CR, **KP)
        bogendach(g, w, s, b - .10, y + .56, y + .98, .28, d, enden=.12)
    else:
        S = np.array([s - b + .05, s, s + b - .05])
        g.between(w, S, np.full(3, y + .34), np.array([y + .40, y + .76, y + .40]), d + .05, CR, **KP)
        P = [(s - b - .02, y + .50), (s, y + .92), (s + b + .02, y + .50)]
        g.sweep(CR, P, [(0, d), (0, d + .28), (-.05, d + .28), (-.08, d + .24), (-.14, d + .23), (-.17, d + .10), (-.22, d + .06), (-.24, d)], w=w, plane='v', caps=True, smooth=False, **KG)
        g.sweep('RohrBraun', P, [(0, d), (.022, d), (.022, d + .30), (0, d + .30)], w=w, plane='v', caps=True, smooth=False, **N0)


def rahmen(g, w, s, d):
    """weißer Rahmen im Ockerfeld zwischen den Obergeschossen"""
    a, b, u, o = s - .74, s + .74, 10.52, 11.72
    if lmlib.FLACH:
        for q in ((a, b, u, u + .11), (a, b, o - .11, o), (a, a + .11, u, o), (b - .11, b, u, o)):
            g.rect(w, *q, d + .01, CR, **KP)
        return
    g.sweep(CR, [(a, u), (a, o), (b, o), (b, u)], [(0, d), (0, d + .035), (-.11, d + .035), (-.11, d)], w=w, plane='v', closed=True, **KP)


def wappengitter(g, w, s, d):
    """Fenstergitter mit Korb am Fuß und vergoldetem Stadtschild"""
    if lmlib.FLACH:
        return
    vor, g.grp = g.grp, 'nah'
    a, y0, y1 = .70, FE[0] + .04, FE[1]
    hoch = lambda q: y1 - .52 + .46 * math.sqrt(max(0, 1 - (q / .80) ** 2))
    for i in range(9):
        q = -a + 2 * a * i / 8
        g.tube('Eisen', [_r(w, s + q, y0, d - .02), _r(w, s + q, y0 + .55, d - .02), _r(w, s + q, hoch(q) - .06, d - .02)], .011, 4, **N0)
        if i % 2 == 0:
            g.tube('Eisen', [_r(w, s + q, y0 + .05, d + .02), _r(w, s + q, y0 + .10, d + .14), _r(w, s + q, y0 + .42, d + .17), _r(w, s + q, y0 + .60, d + .02)], .011, 4, **N0)
    for y, e in ((y0 + .06, -.02), (y0 + .62, -.02), (y0 + 1.72, -.02), (y0 + .40, .16)):
        g.tube('Eisen', [_r(w, s - a - .03, y, d + e), _r(w, s + a + .03, y, d + e)], .013, 4, **N0)
    T = [(-.17, .24), (.17, .24), (.17, -.06), (.12, -.17), (0, -.25), (-.12, -.17), (-.17, -.06)]
    y = y0 + 1.42
    for m, k, e, t in (('Gold', 1.0, .0, .03), ('Eisen', .0, .0, .0)):
        if k:
            Q = [(s + u * k, y + v * k) for u, v in T]
            g.sweep(m, Q, [(0, d + e), (0, d + e + t), (-.02, d + e + t)], w=w, plane='v', closed=True, smooth=False, **N0)
            P = [_r(w, u, v, d + e + t) for u, v in Q]
            g.poly(m, P, n=(w.n[0][0], 0, w.n[0][1]), **N0)
            g.poly(m, P[::-1], n=(-w.n[0][0], 0, -w.n[0][1]), **N0)
    for u in (.045, .12):                                           # Pfähle, links der Löwe als dunkle Marke
        g.rect(w, s + u - .015, s + u + .015, y - .12, y + .20, d + .032, 'Eisen', **N0)
    for u0, v0, u1, v1 in ((-.10, -.12, -.06, .05), (-.08, .04, -.05, .19), (-.13, .06, -.08, .09), (-.13, .13, -.08, .16), (-.06, -.14, -.03, .0)):
        g.rect(w, s + u0, s + u1, y + v0, y + v1, d + .032, 'Eisen', **N0)
    g.grp = vor


def tuer_(g, w, s, d, ys):
    """Haustür im Korbbogen: breites weißes Gewände, zweiflügelige geschnitzte Holztür, Stufen, Laternen"""
    o = Op(s, 1.50, ys + .30, 4.42, 'seg', .40)
    laibung(g, w, o, .42, d=d, mat=CR, age=.25, ash=0)
    S = o.ss()
    R = [(o.a - .34, Y0), (o.a - .34, 4.44)] + [(s + q * 1.09, 4.44 + .40 * (1 - (q / 1.09 * 1.09) ** 2) + .34) for q in np.linspace(-.92, .92, 9)] + [(o.b + .34, 4.44), (o.b + .34, Y0)]
    R[1:2] = [(o.a - .34, 4.52)]
    R[-2:-1] = [(o.b + .34, 4.52)]
    X = np.unique(np.concatenate([S, [o.a - .34, o.b + .34], [p[0] for p in R[2:-2]]]))
    ob = np.interp(X, [p[0] for p in R[1:-1]], [p[1] for p in R[1:-1]])
    for a, b in zip(X, X[1:]):
        m = (a + b) / 2
        drin = o.a < m < o.b
        lo = (lambda q: float(o.hi(min(max(q, o.a), o.b)))) if drin else (lambda q: Y0)
        g.poly(CR, [_r(w, a, lo(a), d + .07), _r(w, a, float(np.interp(a, X, ob)), d + .07), _r(w, b, float(np.interp(b, X, ob)), d + .07), _r(w, b, lo(b), d + .07)], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    g.sweep(CR, R, [(0, d), (0, d + .07)], w=w, plane='v', smooth=False, **KP)
    g.sweep(CR, [(o.a, ys + .3), (o.a, o.y1)] + [(float(q), float(o.hi(q))) for q in S[1:-1]] + [(o.b, o.y1), (o.b, ys + .3)], [(0, d + .07), (0, d - .02)], w=w, plane='v', smooth=False, **KP)
    tuer(g, w, s, 1.50, ys + .30, 4.30, d - .40, 2, 3, 'TuerHolz')
    g.between(w, S, np.full(len(S), 4.28), o.hi(S), d - .40, 'TuerHolz', **N0)
    stufen(g, w, s - .95, s + .95, d + .34, ys + .30, 2, .32, .15, mat='Granit')
    wangen(g, w, s - .95, s + .95, ys + .25, ys + .30, d - .1, d + .34, 'Granit', 't', **N0)
    if not lmlib.FLACH:
        for q in (-1.38, 1.38):
            wandlaterne_klein(g, w, s + q, 4.0)
    return Op(s, 1.50 + .60, Y0, 4.44, 'seg', .40)


def portal(g, w, s, d):
    """Haupteingang: weißes Gewände mit geschweiftem Giebel, der durch das Gurtgesims stößt, darin das vergoldete Stadtwappen"""
    o = Op(s, 2.20, Y0, 4.30, 'seg', .52)
    laibung(g, w, o, 1.6, d=d, mat=CR, age=.3, ash=0)
    e = d + .16
    u = [(-1.52, 5.95), (-1.44, 6.02), (-1.30, 6.08), (-1.16, 6.22), (-1.06, 6.44)]
    P = u + [(q, 6.44 + .46 * (1 - (q / 1.06) ** 2)) for q in np.linspace(-.90, .90, 9)] + [(-a, b) for a, b in u[::-1]]
    X = np.unique(np.concatenate([o.ss() - s, [p[0] for p in P]]))
    ob = np.interp(X, [p[0] for p in P], [p[1] for p in P])
    for a, b, ya, yb in zip(X, X[1:], ob, ob[1:]):
        drin = o.a < s + (a + b) / 2 < o.b
        lo = (lambda q: float(o.hi(min(max(s + q, o.a), o.b)))) if drin else (lambda q: Y0)
        g.poly(CR, [_r(w, s + a, lo(a), e), _r(w, s + a, ya, e), _r(w, s + b, yb, e), _r(w, s + b, lo(b), e)], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    wangen(g, w, s - 1.52, s + 1.52, Y0, 5.96, d - .2, e, CR, 'lr', **KP)
    g.sweep(CR, [(s + a, b) for a, b in P], [(.10, d - .2), (.10, e + .26), (.05, e + .27), (.02, e + .21), (-.05, e + .19), (-.08, e + .09), (-.16, e + .06), (-.18, e)], w=w, plane='v', caps=True, **KG)
    g.sweep('RohrBraun', [(s + a, b) for a, b in P], [(.10, d), (.122, d), (.122, e + .28), (.10, e + .28)], w=w, plane='v', caps=True, **N0)
    S = o.ss()
    g.sweep(CR, [(o.a, Y0), (o.a, o.y1)] + [(float(q), float(o.hi(q))) for q in S[1:-1]] + [(o.b, o.y1), (o.b, Y0)], [(0, d - .1), (0, e + .02), (.05, e + .05), (.16, e + .05), (.22, e)], w=w, plane='v', smooth=False, **KP)
    x, z = w.xz(s, e)
    g.fig('gw_wappen', x, 5.12, z, w.yaw(s), .92, 'Gold')
    # verglaster Windfang
    g.raum = 1
    g.rect(w, o.a, o.b, 1.30, 3.75, d - 1.5, 'GlasHaus', **N0)
    g.raum = 0
    g.between(w, S, np.full(len(S), 3.75), o.hi(S), d - 1.5, HF, **N0)
    for q in (-1.08, -.55, 0, .55, 1.08):
        g.box(w, s + q - .03, s + q + .03, 1.30, 3.78, d - 1.5, d - 1.44, HF, faces='flr', **N0)
    g.rect(w, o.a, o.b, Y0, 1.32, d - 1.5, HF, **N0)
    g.poly('Granit', [_r(w, o.a, 1.42, d - 1.5), _r(w, o.b, 1.42, d - 1.5), _r(w, o.b, 1.42, e + .02), _r(w, o.a, 1.42, e + .02)], n=(0, 1, 0), **N0)
    g.rect(w, o.a, o.b, Y0, 1.42, e + .02, 'Granit', **N0)
    if not lmlib.FLACH:
        x, z = w.xz(s, d - .7)
        g.lathe('Milchglas', (x, z), [(0, 3.85), (.16, 3.92), (.18, 4.1), (.06, 4.25)], 10, **N0)
    return Op(s, 2.20 + .50, Y0, 4.40, 'seg', .52)


# ---------------------------------------------------------------- Fronten
def gruppe(g, w, a, b, X, d, kronen, eg, ende=(False, False), feld=False):
    """Wandstück mit einer Achsengruppe. eg(s) -> Öffnung; kronen je Achse, None = weißer Rahmen im Feld"""
    ops0 = []
    for i, s in enumerate(X):
        o = eg(i, s, d)
        if o is not None:
            ops0.append(o)
    lochwand(g, w, a, b, YS, YG + .05, ops0, d=d, mat=NUT, age=.14, ash=1.0)
    tief = [o for o in ops0 if o.y0 < YS]
    # Hausecken: vorgezogene Flächen laufen um ihre eigene Tiefe weiter, sonst bleibt an der Kante ein Schlitz
    ea, eb = float(ende[0]), float(ende[1])
    # Die Öffnung endet hier am Sockelband: Eine höhere würde panel bis zu ihrem Scheitel mit Wand verschließen
    lochwand(g, w, a - .03 * ea, b + .03 * eb, Y0, YS, [Op(o.c, o.w, Y0, YS) for o in tief], d=d + .03, mat=NUT, age=.40, ash=0)
    z = [a] + [v for o in tief for v in (o.a, o.b)] + [b]
    for u, v in zip(z[::2], z[1::2]):
        g.sweep(CR, [(u, d), (v, d)], [(0, YS - .10), (.035, YS - .10), (.05, YS - .06), (.10, YS - .02), (.105, YS + .05), (0, YS + .10)], w=w, caps=True, **KP)
    e = d + .06
    felder = [Op(s, 2 * FB, F1[0] - .10, 15.06) for s in X]
    lochwand(g, w, a - e * ea, b + e * eb, YG, YT + .3, felder, d=e, mat=HELL, **KW)
    for i, (s, f) in enumerate(zip(X, felder)):
        ops = [fenster_(g, w, s, F1, d, raum=5 if (i * 7 + int(a)) % 5 else 1), fenster_(g, w, s, F2, d, raum=5 if (i * 3 + int(a)) % 4 else 1)]
        lochwand(g, w, f.a, f.b, f.y0, f.y1, ops, d=d, mat=OCKER, **KW)
        g.fenster(w, f, .06, d=e, frame=None, glas=None, mat=HELL, **KW)
        if kronen[i]:
            krone(g, w, s, kronen[i], d)
        else:
            rahmen(g, w, s, d)
    # Lisenenfüße auf dem Gurtgesims
    K = [a] + [v for f in felder for v in (f.a, f.b)] + [b]
    for i, (u, v) in enumerate(zip(K[::2], K[1::2])):
        u, v = (u + .02 if i else u + (0 if ende[0] else .06)), (v - .02 if i < len(X) else v - (0 if ende[1] else .06))
        flaeche(g, w, u, v, YGO - .02, YGO + .36, e, e + .055, KP, 'flrt', CR)


def egfenster(gitter=True):
    def f(g, w, s, d, i=0):
        o = fenster_(g, w, s, FE, d, 1.45, 'seg', .50, .20, raum=4, reihen=(3, 2), quer=.62)
        if gitter:
            wappengitter(g, w, s, d)
        return o
    return f


def prachtfront(g, w, gruppen):
    n = len(gruppen)
    for k, (a, b, X, d, kr, eg) in enumerate(gruppen):
        gruppe(g, w, a, b, X, d, kr, eg, (k == 0, k == n - 1))
        for j, q in ((k - 1, a), (k + 1, b)):                       # Stirnen der vortretenden Gruppen
            if 0 <= j < n and gruppen[j][3] < d - .01:
                dn = gruppen[j][3]
                for y0, y1, e in ((Y0, YS, .03), (YS, YG, .0), (YG, YT + .3, .06)):      # nur so tief wie die Wand in dieser Höhe, sonst steht ein Blech vor der Ecke
                    wangen(g, w, a, b, y0, y1, dn - .02, d + e, HELL if y0 == YG else NUT, 'l' if q == a else 'r', **KW)


ECK, MIT, KEIN = ('gerade', 'segment', 'gerade'), ('dreieck', 'segment', 'dreieck'), (None,) * 3


def fronten(g):
    vg, og = egfenster(), egfenster(False)
    # Ringstraße
    X = [[2.53 + 10.44 * k + 3.31 * i for i in range(3)] for k in range(5)]
    Q = [0, 11.06, 21.50, 31.94, 42.38, R_.L]
    egs = {0: lambda i, s, d: tuer_(g, R_, s, d, 1.20) if i == 1 else vg(g, R_, s, d), 1: lambda i, s, d: og(g, R_, s, d), 2: lambda i, s, d: portal(g, R_, s, d) if i == 1 else vg(g, R_, s, d)}
    prachtfront(g, R_, [(Q[k], Q[k + 1], X[k], (0, -.14, .06, -.14, 0)[k], (ECK, KEIN, MIT, KEIN, ECK)[k], egs[(0, 1, 2, 1, 0)[k]]) for k in range(5)])
    if not lmlib.FLACH:
        schrift(g, R_, X[3][1], 5.52, .40, 'GEWANDHAUS', -.13, 'Eisen', spat=.45)
    # Nordfront
    X = [[2.29 + 10.09 * k + 3.22 * i for i in range(3)] for k in range(3)]
    Q = [0, 10.555, 20.645, N_.L]
    nt = lambda i, s, d: tuer_(g, N_, s, d, 1.05) if i == 1 else vg(g, N_, s, d)
    prachtfront(g, N_, [(Q[k], Q[k + 1], X[k], (0, -.14, 0)[k], (ECK, KEIN, ECK)[k], (lambda i, s, d: vg(g, N_, s, d), lambda i, s, d: og(g, N_, s, d), nt)[k]) for k in range(3)])
    # Südfront
    X = [(1.90, 5.30, 8.70), (12.15, 15.50, 18.85), (23.05, 26.50)]
    Q = [0, 10.42, 20.90, S_.L]
    st = lambda i, s, d: tuer_(g, S_, s, d, 1.20) if i == 1 else vg(g, S_, s, d)
    prachtfront(g, S_, [(Q[k], Q[k + 1], X[k], (0, .12, 0)[k], (KEIN, ('segment', 'dreieck', 'segment'), KEIN)[k], (lambda i, s, d: og(g, S_, s, d), st, lambda i, s, d: og(g, S_, s, d))[k]) for k in range(3)])
    # Westseite: Brunnenecke, Zwischentrakt, Südecke
    prachtfront(g, WA, [(0, WA.L, (2.15, 5.34, 8.53), 0, ECK, lambda i, s, d: brunnenfenster(g, WA, s, d) if i == 1 else None)])
    zwischentrakt(g, WG, 0, 25.50)
    prachtfront(g, WG, [(25.50, WG.L, (27.60, 30.95, 34.30), .02, ECK, lambda i, s, d: og(g, WG, s, d))])


def zwischentrakt(g, w, a, b):
    """schlichte Hoffassade zur Gewandhausstraße"""
    X = [1.45 + 3.10 * i for i in range(8)]
    d, ops0, ops = -.10, [], []
    for i, s in enumerate(X):
        if i == 7:
            o = fenster_(g, w, s, (1.32, FE[1]), d, 1.45, 'seg', .50, .20, raum=3, reihen=(3, 2), quer=.74)
        else:
            o = fenster_(g, w, s, (2.10, FE[1]), d, 1.62, 'seg', .56, .20, raum=3, reihen=(3, 2), quer=.62)
        ops0.append(o)
        for j, y in enumerate((8.75, 11.70, 14.60)):
            ops.append(fenster_(g, w, s, (y - .88, y + .88), d, 1.16, fas=.11, raum=5 if (i * 5 + j * 3) % 7 else 1, reihen=(3, 2), quer=.60))
    lochwand(g, w, a, b, Y0, YG + .05, ops0, d=d, mat=HELL, **KW)
    lochwand(g, w, a, b, YG, YT + .3, ops, d=d, mat=HELL, **KW)
    g.box(w, a - .3, a, Y0, YT + .3, d - .05, .02, HELL, faces='r', **KW)     # Ecke zum Brunnenflügel: Dessen Wand endet vor der Rücklage
    for q in (.0, 25.42):
        rohr(g, w, q, 1.2, 16.2, d + .13, .06, 'RohrBraun')


# ---------------------------------------------------------------- Dinglingerbrunnen
def brunnenfenster(g, w, s, d):
    """vergittertes Fenster im Steingewände, davor Hermen, Gebälk mit Muschel und das Becken"""
    ST = dict(age=.45, ash=0)
    o = Op(s, 2.30, 2.48, 4.52, 'seg', .30)
    laibung(g, w, o, .30, d=d + .10, mat='Stone', **ST)
    g.raum = 4
    S = o.ss()
    g.between(w, S, o.lo(S), o.hi(S), d - .20, 'GlasHaus', **N0)
    g.raum = 0
    for q in (-.575, .0, .575):
        g.box(w, s + q - .035, s + q + .035, 2.48, 4.80, d - .20, d - .14, HF, faces='flr', **N0)
    g.box(w, o.a, o.b, 3.52, 3.60, d - .20, d - .14, HF, faces='ftb', **N0)
    if not lmlib.FLACH:                                             # geflochtenes Gitter vor dem Fenster
        for i in range(17):
            q = -1.12 + 2.24 * i / 16
            g.tube('EisenHell', [_r(w, s + q, 2.48, d + .03), _r(w, s + q, float(o.hi(s + q)), d + .03)], .011, 4, **N0)
        for i in range(15):
            y = 2.56 + i * .146
            h = 1.15 if y < 4.52 else math.sqrt(max(.05, 1 - (y - 4.52) / .30)) * 1.10
            g.tube('EisenHell', [_r(w, s - h, y, d + .04), _r(w, s + h, y, d + .04)], .011, 4, **N0)
    # Gewände aus Sandstein, bis zum Boden
    a, b = s - 1.60, s + 1.60
    lochwand(g, w, a, b, Y0, 5.22, [o], d=d + .10, mat='Stone', **ST)
    wangen(g, w, a, b, Y0, 5.22, d - .02, d + .10, 'Stone', 'lr', **ST)
    for q in (-1, 1):                                               # Postamente der Hermen
        x = s + q * 1.38
        g.box(w, x - .25, x + .25, Y0, 2.40, d + .10, d + .34, 'Stone', faces='flr', age=.55, ash=0)
        g.box(w, x - .28, x + .28, 2.40, 2.48, d + .10, d + .37, 'Stone', faces='flrtb', age=.50, ash=0)
        X, Z = w.xz(x, d + .08)
        g.fig('gw_herme' if q < 0 else 'gw_herme_r', X, 2.48, Z, w.yaw(x), .935, 'Stone')
    # Gebälk mit verkröpfter Mitte und Tuchgehängen
    K = [(a - .02, d + .08), (a - .02, d + .36), (a + .52, d + .36), (a + .52, d + .20), (s - .42, d + .20), (s - .42, d + .34), (s + .42, d + .34), (s + .42, d + .20), (b - .52, d + .20), (b - .52, d + .36), (b + .02, d + .36), (b + .02, d + .08)]
    g.sweep('Stone', K, [(-.30, 5.20), (0, 5.20), (.02, 5.26), (.09, 5.32), (.17, 5.37), (.18, 5.44), (.14, 5.48), (-.40, 5.50)], w=w, smooth=False, age=.70, ash=0)
    g.rect(w, a, b, 5.10, 5.30, d + .17, 'Stone', **ST)
    for q in (-1, 1):
        for j, t in ((0, .24), (1, .19), (2, .14)):
            P = [(s + q * (.36 + .70 * u), 5.16 - .05 * j - t * 4 * u * (1 - u) * (1.1 - .3 * u)) for u in np.linspace(0, 1, 7)]
            g.tube('Stone', [_r(w, u, v, d + .17) for u, v in P], .055, 6, **ST)
    g.box(w, a + .06, b - .06, 5.46, 5.52, d - .02, d + .30, 'Stone', faces='flrt', age=.6, ash=0)
    X, Z = w.xz(s, d + .10)
    g.fig('gw_muschel', X, 5.49, Z, w.yaw(s), .92, 'Stone')
    X, Z = w.xz(s, d + .26)
    g.fig('gw_faun', X, 4.66, Z, w.yaw(s), 1.0, 'Stone')
    x, z = w.xz(s, d + .56)
    g.lathe('Gold', (x, z), [(.17 * math.cos(t), 5.98 + .17 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)], 14, **N0)
    for i, (q, h, t) in enumerate(((0, .30, .66), (-.05, .24, .64), (.05, .25, .64), (-.022, .28, .67), (.026, .27, .67))):                                 # vergoldeter Wasserstrahl
        g.tube('Gold', [_r(w, s + q * .5, 4.88, d + t - .06), _r(w, s + q, 4.80, d + t), _r(w, s + q * 1.2, 4.88 - h, d + t + .02)], [.030, .028, .012], 6, **N0)
    becken(g, w, s, d)
    return Op(s, 3.10, Y0, 4.90, 'rect')


def halbrund(w, s, d, a, b, n=25):
    return [(s - a * math.cos(t), d + b * math.sin(t)) for t in np.linspace(0, math.pi, n)]


def becken(g, w, s, d):
    y0 = 1.10
    KB = dict(age=.62, ash=0)
    d += .10
    H = halbrund(w, s, d, 1.13, .98)
    g.sweep('Stone', H, [(-.25, y0 + .10), (-.20, y0 + .18), (-.06, y0 + .42), (0, y0 + .66), (-.015, y0 + .84), (.03, y0 + .88), (.07, y0 + .93), (.07, y0 + .99), (.03, y0 + 1.03), (-.10, y0 + 1.03), (-.14, y0 + .97), (-.16, y0 + .80)], w=w, **KB)
    if not lmlib.FLACH:                                             # Pfeifen am Bauch
        for i in range(1, 24):
            t = math.pi * i / 24
            q = lambda e, y: _r(w, s - (1.13 + e) * math.cos(t), y, d + (.98 + e) * math.sin(t))
            g.tube('Stone', [q(-.10, y0 + .36), q(-.03, y0 + .54), q(-.018, y0 + .74), q(-.03, y0 + .83)], .040, 5, **KB)
    I = halbrund(w, s, d, .98, .84, 17)
    P = [w.xz(*p) for p in I]
    g.poly('Wasser', [(x, y0 + .90, z) for x, z in P], n=(0, 1, 0), **N0)
    # Standplatte mit kleiner Auffangschale
    F = halbrund(w, s, d, 1.36, 1.16)
    g.sweep('Stone', F, [(0, Y0), (0, y0 + .20), (-.04, y0 + .24), (-.55, y0 + .25)], w=w, age=.7, ash=0)
    g.poly('Stone', [_r(w, p, y0 + .245, e) for p, e in halbrund(w, s, d, 1.02, .82, 17)], n=(0, 1, 0), age=.7, ash=0)
    V = halbrund(w, s, d + 1.02, .46, .46, 15)
    g.sweep('Stone', V, [(0, Y0), (0, y0 + .15), (.03, y0 + .22), (.0, y0 + .28), (-.07, y0 + .28), (-.10, y0 + .22)], w=w, age=.75, ash=0)
    g.poly('Wasser', [_r(w, p, y0 + .25, e) for p, e in halbrund(w, s, d + 1.02, .39, .39, 11)], n=(0, 1, 0), **N0)
    x, z = w.xz(s, d)
    g.fig('gw_becken', x, y0 + .22, z, w.yaw(s), 1.0, 'Stone')
    # Brunnenstock auf dem hinteren Beckenrand
    g.box(w, s - 1.13, s + 1.13, y0 + .80, y0 + 1.04, d - .1, d + .12, 'Stone', faces='flrt', age=.6, ash=0)
    x, z = w.xz(s, d + .02)
    g.fig('gw_schale', x, y0 + 1.02, z, w.yaw(s), .98, 'Stone')


# ---------------------------------------------------------------- Gesimse, Giebel
def gesimse(g):
    g.sweep(CR, RING, [(-.25, 16.02), (0, 16.02), (.05, 16.05), (.09, 16.16), (.16, 16.24), (.30, 16.30), (.32, 16.42), (.36, 16.46), (.42, 16.58), (.50, 16.66), (.51, 16.74), (-.25, 16.80)], closed=True, **KG)
    g.sweep(CR, RING, [(-.25, YG - .02), (.02, YG), (.05, YG + .05), (.12, YG + .10), (.17, YG + .12), (.18, YG + .20), (.21, YG + .23), (.21, YG + .28), (-.25, YGO)], closed=True, **KG)
    g.sweep('RohrBraun', RING, [(-.02, YGO - .035), (.22, YG + .285), (.225, YG + .30), (-.02, YGO + .004)], closed=True, **N0)
    for w, S in ((R_, (11.22, 42.22)), (N_, (10.70, 20.50)), (S_, (10.26, 21.06))):
        for s in S:
            rohr(g, w, s, 1.25, 16.2, .02, .06, 'RohrBraun')


def giebel(g):
    """Dreiecksgiebel über den drei mittleren Achsen der Ringfront mit Okulus; dahinter ein kleines Blechdach bis in die Mansarde"""
    w, s, b, y0, y1, d = R_, 26.72, 6.05, 16.66, 19.45, .12
    v = lambda x: y0 + (y1 - y0) * (1 - abs(x - s) / b)
    o = Op(s, .92, y0 + .62, y0 + 1.86, 'rect')
    ov = [(s + .46 * math.sin(t), y0 + 1.24 + .62 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    N = (w.n[0][0], 0, w.n[0][1])
    P3 = mit_loechern([(s - b, y0), (s, y1), (s + b, y0)], [ov])
    g.poly(CR, [_r(w, p, q, d) for p, q in P3], n=N, **KP)
    g.raum = 2
    g.poly('GlasHaus', [_r(w, p, q, d - .16) for p, q in ov], n=N, **N0)
    g.raum = 0
    g.sweep(CR, ov, [(0, d - .16), (0, d + .05), (.10, d + .06), (.16, d + .02), (.16, d)], w=w, plane='v', closed=True, **KP)
    for u, q in (((s - .46, y0 + 1.24), (s + .46, y0 + 1.24)), ((s, y0 + .62), (s, y0 + 1.86))):
        g.tube(HF, [_r(w, *u, d - .14), _r(w, *q, d - .14)], .025, 5, **N0)
    for m in (-1, 1):                                               # Ockerfelder mit eingezogener Ecke am Okulus
        F = [(s + m * 4.35, y0 + .34), (s + m * 1.05, y0 + .34), (s + m * .95, y0 + .60), (s + m * .74, y0 + .84), (s + m * .84, y0 + 1.40), (s + m * .70, y0 + 1.86), (s + m * .52, y0 + 2.12)]
        P = [_r(w, p, q, d + .012) for p, q in F]
        g.poly(OCKER, P, n=N, **KW)
    # Gesims: waagerecht und an den Schrägen
    g.sweep(CR, [(s - b - .12, .0), (s - b - .12, d), (s + b + .12, d), (s + b + .12, .0)], [(0, 16.02), (.05, 16.05), (.12, 16.18), (.32, 16.30), (.34, 16.44), (.50, 16.62), (.51, 16.72), (0, 16.82)], w=w, smooth=False, caps=True, **KG)
    S = [(s - b - .62, y0 - .12), (s, y1 + .24), (s + b + .62, y0 - .12)]
    g.sweep(CR, S, [(0, d - .1), (0, d + .50), (-.06, d + .50), (-.12, d + .42), (-.20, d + .34), (-.24, d + .16), (-.32, d + .10), (-.34, d - .1)], w=w, plane='v', smooth=False, caps=True, **KG)
    # Dachflächen aus grünlichem Blech
    f = lambda x: y1 + .26 - (y1 - y0 + .36) * abs(x - s) / (b + .62)
    for m in (-1, 1):
        a, t = s + m * (b + .62), s
        Q = [_r(w, a, f(a), d + .52), _r(w, t, f(t), d + .52), _r(w, t, f(t), ed(f(t)) - .25), _r(w, a, f(a), min(d, ed(max(16.8, f(a))) - .1))]
        n = np.cross(np.array(Q[1]) - Q[0], np.array(Q[3]) - Q[0])
        g.poly('BlechGruen', Q, n=n / np.linalg.norm(n) * np.sign(n[1]), age=.4, ash=0)


# ---------------------------------------------------------------- Dach
def dachgaube(g, w, s, y0, art='rund', br=.86, h=1.42):
    """Mansardgaube mit Stichbogenfenster, weißer Stirn und Blechdach. art: rund = Bogen, ohr = geschweift mit Schultern, klein = Oberdach"""
    d = ed(y0 - .05) + (.03 if art != 'klein' else .06)
    b = br / 2 + (.24 if art != 'klein' else .15)
    yb = y0 + .16
    o = Op(s, br, yb, yb + h - .14, 'seg', .14)
    g.raum = 2
    g.fenster(w, o, .10, d=d, frame=[(.08, 0), (.08, .03), (.02, .03), (0, .02)], mat=CR, cols=2, rows=1, bar=.04, rahmen=.05, glas='GlasHaus', holz=HF, **KP)
    g.raum = 0
    if art != 'klein':
        ku.verglast(g, w, o, d - .08, 4, [yb + h * .30], yb + h * .60, .025, HF)
    n = 7 if lmlib.GROB else 13
    S = np.linspace(s - b, s + b, n)
    q = (S - s) / b
    if art == 'ohr':
        H = yb + h + .10 + .26 * np.exp(-(q / .62) ** 4 * 1.6)
    else:
        H = yb + h + (.20 if art == 'rund' else .14) - (.20 if art == 'rund' else .12) * q ** 2
    ku._stirn(g, w, s, d, o, (S, H), y0 - .14, KP, CR)
    flaeche(g, w, s - b - .02, s + b + .02, y0 - .02, y0 + .07, d, d + .06, KG, 'flrtb', CR)
    yo = float(H[0])
    for m in (-1, 1):
        x = s + m * b
        Y = np.linspace(y0 - .14, yo, 5)
        for u, v in zip(Y, Y[1:]):
            g.poly('PutzKur', [_r(w, x, u, d), _r(w, x, v, d), _r(w, x, v, ed(v) - .12), _r(w, x, u, min(d - .01, ed(u) - .12))], n=(w.t[0][0] * m, 0, w.t[0][1] * m), age=.35, ash=0)
        if art == 'ohr' and not lmlib.FLACH:                        # ausgestellter Fuß
            flaeche(g, w, x - .02 if m > 0 else x - .13, x + .13 if m > 0 else x + .02, y0 - .14, y0 + .36, d - .14, d + .02, KP, 'flrt', CR)
    top = float(H.max()) + .1
    ku._haube(g, w, s, d, S, H, d - ed(top) + .25, .09, 'BlechGruen', CR)


def dach(g):
    P = RING
    n = len(P)
    Z = [gehrung(P, e) for e in PROF[0]]
    for i in range(n):
        j = (i + 1) % n
        for (U, y), (V, z) in zip(zip(Z, PROF[1]), zip(Z[1:], PROF[1][1:])):
            patch(g, (U[i][0], y, U[i][1]), (U[j][0], y, U[j][1]), (V[i][0], z, V[i][1]), (V[j][0], z, V[j][1]), m=1 if z - y < 1 else 3, alt=.52)
    K = gehrung(P, PROF[0][-1] + .16)
    F = [FI[k] for k in 'DBAGE']
    for i in range(n):                                              # Oberdach mit kleinem Überstand am Knick
        j = (i + 1) % n
        patch(g, (K[i][0], YN - .02, K[i][1]), (K[j][0], YN - .02, K[j][1]), (F[i][0], YFI, F[i][1]), (F[j][0], YFI, F[j][1]), m=5, alt=.56)
    g.sweep('BlechGruen', Z[-1], [(-.10, YN - .20), (.02, YN - .16), (.10, YN - .12), (.18, YN - .06), (.18, YN + .0), (-.05, YN + .02)], closed=True, age=.45, ash=0)
    g.sweep('RohrBraun', P, [(.44, 16.74), (.56, 16.72), (.62, 16.77), (.64, 16.87), (.61, 16.87), (.56, 16.79), (.46, 16.82)], closed=True, **N0)
    H = lambda p, y: (p[0], y + .02, p[1])
    for i in (0, 1, 2, 4):
        for (U, y), (V, z) in zip(zip(Z, PROF[1]), zip(Z[1:], PROF[1][1:])):
            first(g, H(U[i], y), H(V[i], z))
        first(g, H(K[i], YN), H(F[i], YFI))
    for a, b in ('DB', 'BA', 'AE', 'ED'):
        first(g, H(FI[a], YFI), H(FI[b], YFI))
    # Innenseite zum Hof: vier Flächen, im Westen ohne Knick
    N, O, S, W = HOF
    for (p, q), (u, v) in (((N, O), (FI['A'], FI['B'])), ((O, S), (FI['B'], FI['D'])), ((S, W), (FI['D'], FI['E'])), ((W, N), (FI['E'], FI['A']))):
        patch(g, (p[0], YHI, p[1]), (q[0], YHI, q[1]), (u[0], YFI, u[1]), (v[0], YFI, v[1]), m=4, alt=.30)
    # Gauben: untere Reihe je Achse, obere jede zweite Achse
    X = [2.53 + 10.44 * k + 3.31 * i for k in range(5) for i in range(3)]
    for i, s in enumerate(X):
        if i != 7:
            dachgaube(g, R_, s, 17.55 if i not in (6, 8) else 17.75, 'ohr' if i < 3 or i > 11 else 'rund')
    for s in (4.35, X[3], X[5], X[7], X[9], X[11], R_.L - 4.40):
        dachgaube(g, R_, s, 21.05, 'klein', .56, .92)
    X = [2.29 + 10.09 * k + 3.22 * i for k in range(3) for i in range(3)]
    for i, s in enumerate(X):
        dachgaube(g, N_, s, 17.55, 'rund' if 2 < i < 6 else 'ohr')
    for i in (1, 3, 5, 7):
        dachgaube(g, N_, X[i], 21.05, 'klein', .56, .92)
    for i, s in enumerate((1.90, 5.30, 8.70, 12.15, 15.50, 18.85, 23.05, 26.50)):
        dachgaube(g, S_, s, 17.55, 'ohr' if 2 < i < 6 else 'rund')
    for s in (5.2, 8.70, 12.15, 15.50, 18.85, 23.05):
        dachgaube(g, S_, s, 21.05, 'klein', .56, .92)
    for s in (2.15, 5.34, 8.53):
        dachgaube(g, WA, s, 17.55, 'ohr')
    for i in range(8):
        s = 1.45 + 3.10 * i
        dachgaube(g, WG, s, 17.55, 'rund')
        if i:
            dachgaube(g, WG, s, 21.05, 'klein', .56, .92)
    for s in (27.60, 30.95, 34.30):
        dachgaube(g, WG, s, 17.55, 'ohr')
    dachgaube(g, WG, 28.6, 21.05, 'klein', .56, .92)
    # Schornsteine auf den Firsten der kurzen Flügel, dunkel verkleidet
    for a, b, t in (('A', 'B', .10), ('A', 'B', .84), ('E', 'D', .10), ('E', 'D', .86)):
        kamin_(g, FI[a], FI[b], t)


def kamin_(g, a, b, t):
    a, b = np.array(a), np.array(b)
    u = (b - a) / np.linalg.norm(b - a)
    v = np.array([-u[1], u[0]])
    c = a + (b - a) * t
    P = [tuple(c + u * i * 1.08 + v * j * .82) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    P = P if flaeche2(P) < 0 else P[::-1]
    g.sweep('BlechDunkel', P, [(0, 21.9), (0, 25.10), (.06, 25.14), (.08, 25.26), (.02, 25.32), (.02, 25.42), (-.5, 25.46)], closed=True, **N0)
    g.poly('BlechDunkel', [(x, 25.45, z) for x, z in gehrung(P, -.45)], n=(0, 1, 0), **N0)


# ---------------------------------------------------------------- Hof
def hof_(g):
    """Glasdach über dem Hof in Höhe der Traufe, südlich davon ein flaches Dach (Befliegung: 16,1 m)"""
    N, O, S, W = [np.array(p) for p in HOF]
    q = .765
    So, Sw = O + (S - O) * q, N + (W - N) * q
    seiten = ((S, O, 'O'), (O, N, 'N'), (N, W, 'W'), (W, S, 'S'))
    for a, b, k in seiten:
        w = Wand([tuple(b), tuple(a)])                              # Blick aus dem Hof auf die Wand
        g.sweep('RohrBraun', [w.xz(0), w.xz(w.L)], [(.0, YHI - .16), (.12, YHI - .14), (.16, YHI - .02), (.12, YHI - .03), (.0, YHI - .06)], caps=True, **N0)
        g.rect(w, 0, w.L, 15.2, YHI + .02, 0, HELL, **KW)
    v = Wand([tuple(So), tuple(Sw)])
    v = v if v.n[0] @ (S - O) > 0 else Wand([tuple(Sw), tuple(So)])
    g.rect(v, 0, v.L, 15.6, 16.25, 0, 'Edelstahl', **N0)
    P = [tuple(p) for p in (So, S, W, Sw)]
    g.poly('Blechdeck', [(x, 15.66, z) for x, z in P], n=(0, 1, 0), age=.5, ash=0)
    # Glasdach mit Walmen
    m0, m1 = (N + O) / 2, (So + Sw) / 2
    l = (m1 - m0) / np.linalg.norm(m1 - m0)
    f0, f1 = m0 + l * 4.4, m1 - l * 4.4
    H = lambda p, y: (float(p[0]), y, float(p[1]))
    for R in ([H(O, 16.2), H(So, 16.2), H(f1, 18.0), H(f0, 18.0)], [H(Sw, 16.2), H(N, 16.2), H(f0, 18.0), H(f1, 18.0)], [H(N, 16.2), H(O, 16.2), H(f0, 18.0)], [H(So, 16.2), H(Sw, 16.2), H(f1, 18.0)]):
        k = np.cross(np.array(R[1]) - R[0], np.array(R[2]) - R[0])
        g.poly('GlasDach', R, n=k / np.linalg.norm(k) * np.sign(k[1]), **N0)
        if not lmlib.GROB:                                          # Sprossen in Richtung des Gefälles
            a, b, c, e = [np.array(p) for p in (R if len(R) == 4 else R + [R[2]])]
            t = max(3, int(np.linalg.norm(b - a) / 1.15))
            for i in range(t + 1):
                g.tube('Edelstahl', [a + (b - a) * i / t + (0, .03, 0), e + (c - e) * i / t + (0, .03, 0)], .030, 4, **N0)
            for i in (1, 2):
                g.tube('Edelstahl', [a + (e - a) * i / 3 + (0, .02, 0), b + (c - b) * i / 3 + (0, .02, 0)], .022, 4, **N0)
    g.tube('Edelstahl', [H(f0, 18.04), H(f1, 18.04)], .06, 5, **N0)
    # Gauben zum Hof: drei breite im Süden, drei kleinere im Osten
    w = Wand([tuple(W), tuple(S)])
    w = w if w.n[0] @ (N - W) > 0 else Wand([tuple(S), tuple(W)])
    for t in (.2, .5, .8):
        hofgaube(g, w, w.L * t, 2.0, 1.45, -3.2, 10.2)
    w = Wand([tuple(O), tuple(S)])
    w = w if w.n[0] @ (N - O) > 0 else Wand([tuple(S), tuple(O)])
    for t in (.22, .50, .78):
        hofgaube(g, w, w.L * t, 1.4, 1.15, -1.6, 5.9)


def hofgaube(g, w, s, br, h, d, tief):
    neig = (YFI - YHI) / tief
    y0 = YHI - d * neig + .30
    gaube(g, w, s, d, y0, br, h, neig, YHI, 'flach', 'BlechDunkel', holz='Rahmen', cols=2, rows=1, raum=2, dach='BlechDunkel', rand=.14, vor=.10, stirn='BlechDunkel', alt=.4)


def kollision(g):
    g.kol(RING, -.5, 16.5)
    K = [WA.xz(*p) for p in halbrund(WA, 5.34, .10, 1.36, 1.20, 9)]
    g.kol(K if flaeche2(K) < 0 else K[::-1], .2, 2.1)
    for w, s in ((R_, 5.84), (R_, 47.60), (N_, 25.69), (S_, 15.50)):
        K = [w.xz(*p) for p in ((s - .95, 0), (s + .95, 0), (s + .95, .66), (s - .95, .66))]
        g.kol(K if flaeche2(K) < 0 else K[::-1], .2, 1.35)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(1.3, 0), (16.1, .45), (23.8, .6)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    fronten(g)
    gesimse(g)
    giebel(g)
    dach(g)
    hof_(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts leuchten nur die Laternen am Portal, sonst fällt Straßenlicht auf die Fronten"""
    out = []
    for o in (-1.9, 1.9):
        x, z = R_.xz(26.72 + o, 1.2)
        out.append(((x, 3.4, z), 60))
    return out
