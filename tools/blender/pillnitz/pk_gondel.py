"""Rote Tritonengondel (um 1790) unter ihrem Schutzdach zwischen den Heckengärten: acht Säulen, geschweiftes Blechdach, darunter der Kahn mit Kajüte.
Rahmen: x läuft längs, Lage und Dachform aus Karte und DOM1 (Boden 2,9, Traufe 6,7, First 9,4), Einzelheiten nach zwei Fotos.
Angenommen: genaue Länge des Kahns (13,2 m), Gestalt der beiden Tritonen nur in groben Formen"""
from pillib import *

INFO = info('pk_gondel.glb', 'Tritonengondel im Schlosspark Pillnitz', x=9684.7, z=4667.2, yaw=47.9, boden=2.9, flut=.2)
L, B, YB = 8.50, 3.15, 3.02                                      # halbe Länge und Breite an der Traufe, Plattenboden
SL, SB, KA = 7.55, 2.25, 5.72                                    # Säulenachsen, Oberkante der Kapitelle
CREME, ROT, HOLZ = 'PiLadenCreme', 'PiRotLack', 'PiRahmenHell'


def dach(g):
    R = [(-L, B), (L, B), (L, -B), (-L, -B)]
    prof = [(0, 6.70), (.45, 6.84), (1.0, 7.08), (1.6, 7.46), (2.15, 8.02), (2.62, 8.72), (2.95, 9.22), (B, 9.42)]
    if lmlib.GROB:
        prof = prof[::3] + prof[-1:] if lmlib.FLACH else prof[::2] + prof[-1:]
    e = 2.05 / B                                                 # an den Schmalseiten steiler
    P = [[np.array([sx * (L - d * e), y, sz * (B - d)]) for d, y in prof] for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for i in range(4):
        haut(g, P[i], P[(i + 1) % 4], 'PiKupferDunkel', .35, u0=19.0 * i)
        if not lmlib.GROB:
            g.tube('PiKupferDunkel', [tuple(q + [0, .015, 0]) for q in P[i]], .045, 5, age=.5, ash=0)
    g.tube('PiKupferDunkel', [tuple(P[0][-1]), tuple(P[1][-1])], .07, 6, age=.5, ash=0)
    g.sweep('PiBlech', R, [(-.02, 6.60), (.04, 6.60), (.07, 6.70), (0, 6.73)], closed=True, **N0)
    # Hohlkehle, Gebälk, Untersicht
    aus = B - SB - .22
    kehle_ = [(-aus * math.cos(t), 6.02 + .56 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 4 if lmlib.GROB else 8)]
    g.sweep(CREME, R, [(-aus - .36, KA), (-aus, KA), (-aus, 6.0)] + kehle_ + [(-.02, 6.62)], closed=True, age=.25, ash=0)
    i = [(x / abs(x) * (L - aus - .36), KA + .04, z / abs(z) * (B - aus - .36)) for x, z in R]
    g.poly('PiZinkGrau', i, n=(0, -1, 0), **N0)


def saeulen(g):
    for i in range(4):
        x = -SL + 2 * SL * i / 3
        for z in (-SB, SB):
            r = .205
            g.lathe(CREME, (x, z), [(r, YB), (r, YB + 1.0), (r * .93, YB + 1.9), (r * .84, KA - .24), (r * .84, KA - .20), (r * 1.18, KA - .12)], 8 if lmlib.GROB else 16, age=.25, ash=0)
            q = Wand([(x - .29, z), (x + .29, z)])
            g.box(q, 0, .58, KA - .12, KA, -.29, .29, CREME, faces='flrtb', age=.25, ash=0)
            g.kol([(x - .2, z - .2), (x - .2, z + .2), (x + .2, z + .2), (x + .2, z - .2)], YB, 5)


def rumpf(g):
    """Kahn: Spanten als Linienzüge zwischen Kiel und Bordkante, hinten breiter, an beiden Enden hochgezogen"""
    n = 9 if lmlib.GROB else 25
    T = np.linspace(-1, 1, n)
    X = T * 6.6
    halb = 1.12 * (1 - np.abs(T) ** 3.2) ** .75 + .02
    bord = YB + 1.18 + .34 * np.abs(T) ** 2.2
    kiel = YB + .24 + .52 * np.abs(T) ** 4
    q = lambda f, u: (np.stack([X, kiel + (bord - kiel) * u, halb * f], 1))
    lagen = [q(.10, 0), q(.62, .10), q(.86, .40), q(.96, .72), q(1.0, 1.0)]
    m = dict(age=.25, ash=0)
    for s in (-1, 1):
        for (a, b), mat in zip(zip(lagen[:-1], lagen[1:]), ('BlechDunkel', 'BlechDunkel', ROT, ROT)):
            A, C = a * [1, 1, s], b * [1, 1, s]
            nn = np.cross(np.gradient(A, axis=0), C - A)
            nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=1, keepdims=True))
            nn = np.where(nn[:, 2:] * s < 0, -nn, nn)
            g.grid(mat, np.stack([A, C], 1), np.stack([nn, nn], 1), np.stack([A[:, :2], C[:, :2]], 1), **N0)
        # weiße Bordleiste
        k = lagen[-1] * [1, 1, s]
        g.tube(HOLZ, [tuple(v + [0, -.05, .02 * s]) for v in k], .075, 4 if lmlib.GROB else 6, **N0)
    d = [tuple(v - [0, .10, 0]) for v in lagen[-1]] + [tuple(v * [1, 1, -1] - [0, .10, 0]) for v in lagen[-1][::-1]]
    g.poly('PiZinkGrau', d, n=(0, 1, 0), **N0)
    if lmlib.GROB:
        return
    for x in (-5.2, -3.1, -1.0, 1.1, 3.2, 5.3):                  # Lagerhölzer
        w = Wand([(x - .16, .55), (x + .16, .55)])
        g.box(w, 0, .32, YB, YB + .30, -1.1, 0, 'PiStamm', faces='flrtb', **N0)
    for s in (-1, 1):                                            # Fruchtgehänge mit goldenen Schleifen unter der Kajüte
        P = lambda x: np.array([x, 0, 0]) + [0, np.interp(x, X, bord) - .22, s * (np.interp(x, X, halb) + .03)]
        for i in range(5):
            x = -4.35 + .92 * i
            g.scheibe(Wand([tuple(P(x - .2 * s)[[0, 2]]), tuple(P(x + .2 * s)[[0, 2]])]), .2, P(x)[1], [(.13, 0), (.08, .05), (0, .06)], 8, 'Gold', sq=(1.5, .7), **N0)
            if i < 4:
                g.tube('PiBlatt', [tuple(P(x + .92 * t) - [0, .30 * math.sin(math.pi * t), 0]) for t in np.linspace(0, 1, 7)], .045, 5, **N0)


def kajuete(g):
    """rote Kajüte mit Bogengiebeln an den Enden und in der Mitte der Langseiten"""
    x0, x1, b, y0, y1 = -4.55, -.75, .92, YB + 1.10, YB + 2.42
    m = dict(age=.2, ash=0)
    F = [(x0, b), (x1, b), (x1, -b), (x0, -b)]
    for i in range(4):
        w = Wand([F[i], F[(i + 1) % 4]])
        lang = i % 2 == 0
        c = w.L / 2
        ops = [Op(c + q * 1.06, .56, y0 + .14, y1 - .10) for q in (-1, 0, 1)] if lang else [Op(c, 1.12, y0 + .10, y1 - .14, 'arch', .50)]
        for o in ops:
            g.fenster(w, o, .06, frame=[(.05, 0), (.05, .02), (0, .02)], mat=HOLZ, glas='GlasHaus', holz=HOLZ, cols=2 if lang else 4, rows=2, bar=.022, rahmen=.05, sill=False, **m)
        g.panel(w, 0, w.L, y0, y1, ops, 0, ROT, **m)
        if not lang:                                             # Stirnwand mit rundem Giebel
            t = np.linspace(0, math.pi, 5 if lmlib.GROB else 13)
            o = ops[0]
            s = np.linspace(o.a, o.b, len(t))
            hoch = lambda s: y1 + .62 * np.sqrt(np.maximum(0, 1 - ((s - c) / .80) ** 2))
            innen = np.maximum(y1, o.hi(s))
            g.between(w, s, innen, hoch(s), 0, ROT, **m)
            g.sweep(HOLZ, [(c - .80 * math.cos(q), y1 + .62 * math.sin(q)) for q in t], [(.06, 0), (.06, .10), (-.04, .10), (-.04, 0)], w=w, plane='v', **N0)
        if not lmlib.GROB:
            for s in ([.16, 1.37, 2.43, 3.64] if lang else [.18, w.L - .18]):
                g.sweep(HOLZ, [(s - .10, y0 + .16), (s - .10, y1 - .12), (s + .10, y1 - .12), (s + .10, y0 + .16)], [(.012, 0), (.012, .012), (-.012, .012), (-.012, 0)], w=w, plane='v', closed=True, **N0)
                g.box(w, s - .035, s + .035, y0 + .45, y1 - .22, 0, .03, 'Gold', faces='flrtb', **N0)
        if lang:                                                 # Wappengiebel über dem mittleren Fenster
            g.scheibe(w, c, y1 + .10, [(.44, 0), (.44, .10), (.36, .12), (.34, .05), (0, .05)], 8 if lmlib.GROB else 18, HOLZ, **N0)
            g.scheibe(w, c, y1 + .12, [(.17, .05), (.15, .12), (0, .14)], 8, 'Gold', sq=(1, 1.3), **N0)
    g.sweep(HOLZ, F, [(0, y1 - .06), (.05, y1 - .03), (.10, y1 + .03), (.10, y1 + .07), (0, y1 + .08)], closed=True, **N0)
    # gewölbtes Dach
    t = np.linspace(0, math.pi, 5 if lmlib.GROB else 11)
    A = [np.array([x0 + .02, y1 + .06 + .58 * math.sin(q) ** .8, b * math.cos(q)]) for q in t]
    haut(g, A, [p + [x1 - x0 - .04, 0, 0] for p in A], ROT, .3)
    if not lmlib.GROB:
        for x in (x0 + .10, x1 - .10):
            g.lathe(HOLZ, (x, 0), [(.10, y1 + .62), (.05, y1 + .72), (.17, y1 + .86), (.15, y1 + 1.0), (.07, y1 + 1.06), (.10, y1 + 1.10), (0, y1 + 1.18)], 9, **N0)
        g.lathe('Gold', ((x0 + x1) / 2, 0), [(.12, y1 + .62), (.14, y1 + .74), (.05, y1 + .84), (0, y1 + .90)], 8, **N0)


def triton(g):
    """Galionsfigur am Bug: Triton mit erhobenem Muschelhorn, der Fischschwanz läuft am Steven aus; am Heck ein geschwungener Schwanz"""
    x, y = 6.55, YB + 1.45
    g.tube(HOLZ, [(x - .55, y - .30, 0), (x - .12, y - .42, 0), (x + .10, y - .10, 0), (x + .12, y + .25, 0)], .17, 5 if lmlib.GROB else 9, **N0)
    g.lathe(HOLZ, (x + .10, 0), [(.16, y + .15), (.19, y + .42), (.22, y + .68), (.17, y + .84), (.07, y + .92)], 6 if lmlib.GROB else 10, sq=(1, 1.35), **N0)
    g.lathe(HOLZ, (x + .13, 0), [(0, y + .88), (.10, y + .94), (.125, y + 1.04), (.09, y + 1.15), (0, y + 1.19)], 6 if lmlib.GROB else 9, **N0)
    if not lmlib.GROB:
        for s in (-1, 1):
            g.tube(HOLZ, [(x + .10, y + .76, s * .26), (x + .34, y + .80, s * .34), (x + .42, y + 1.08, s * .14)], .055, 6, **N0)
        g.tube('Gold', [(x + .24, y + 1.08, 0), (x + .46, y + 1.16, 0), (x + .66, y + 1.32, 0)], .10, 7, **N0)
    g.tube(HOLZ, [(x - .05, y - .40, 0), (x + .12, y - .95, 0), (x - .10, YB + .22, 0)], .07, 5, **N0)
    x = -6.55
    g.tube(HOLZ, [(x + .25, YB + .95, 0), (x - .10, YB + 1.45, 0), (x - .22, YB + 2.05, 0), (x - .02, YB + 2.55, 0), (x + .22, YB + 2.62, 0)], .13, 5 if lmlib.GROB else 8, **N0)
    if not lmlib.GROB:
        for u in (-5.4, -4.9):                                   # Ruderstützen
            g.tube(ROT, [(u, YB + 1.2, 0), (u + .02, YB + (2.3 if u < -5 else 1.9), 0)], .03, 5, **N0)


def bau():
    g = Geo()
    g.raum = MUSEUM
    a, b = SL + .55, SB + .55
    P = [(-a, b), (a, b), (a, -b), (-a, -b)]
    g.sweep('PiStein', P, [(.0, 2.5), (.0, YB - .02), (-.02, YB)], closed=True, smooth=False, age=.6, ash=0)
    g.poly('PiPlattenRot', [(x, YB, z) for x, z in P], n=(0, 1, 0), age=.5, ash=0)
    saeulen(g)
    dach(g)
    rumpf(g)
    if not lmlib.FLACH:
        kajuete(g)
        triton(g)
    if not lmlib.GROB:                                           # Absperrkette
        c, d = a - .10, b - .10
        U = [(-c, d), (-c / 3, d), (c / 3, d), (c, d), (c, 0), (c, -d), (c / 3, -d), (-c / 3, -d), (-c, -d), (-c, 0)]
        for (x, z), (u, v) in zip(U, U[1:] + U[:1]):
            g.tube('BlechDunkel', [(x, YB, z), (x, YB + .82, z)], .018, 4, **N0)
            g.tube('BlechDunkel', [(x + (u - x) * t, YB + .78 - .9 * t * (1 - t), z + (v - z) * t) for t in np.linspace(0, 1, 7)], .012, 3, **N0)
    g.kol([(-6.6, -.6), (-6.6, .6), (6.6, .6), (6.6, -.6)], YB, 5)
    g.kol(P, 2.4, YB)
    return entdoppeln(g)


def strahler():
    return [((x, 3.3, 0), 25) for x in (-5, 5)]
