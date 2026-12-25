"""Regimentshaus am Jüdenhof: elfachsiger Barockbau mit zwei Balkonportalen, Zwerchhaus mit Stuckgiebel und Belvedere auf dem First.

Grundriss LoD2, Achsen und Höhen aus der Frontalaufnahme der Nordseite, Dach nach dem Oberflächenmodell, Stuck und Balkone nach Detailfotos.
"""
from vilib import *
from vilib import _r
from johanneum import volutenkonsole

OX, OZ, OY = 647.0, -95.0, 0.0
INFO = {"file": "quartier6_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Regimentshaus, Jüdenhof: Grundriss LoD2, Achsen und Höhen aus entzerrten Frontalfotos, Dach nach dem Oberflächenmodell."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
PH, PN_, HO = 'PutzHell', 'PutzHellNut', 'TuerHolz'
W = Wand([E_(K), E_(R)])
T, TT = 13.0, 15.4                                                 # Rückwand des Dachgeschosses, Rückwand des Hauses
PR = Profil((-.45, 17.92), (2.20, 19.35), (7.90, 25.42), (9.40, 23.60), (T, 22.0))
A, B = 3.85, 13.75                                                 # Mitten der Balkonachsen
FELD = ((2.02, 5.68), (11.92, 15.58))                              # vortretende Felder
VOR = .10
PAAR = [(A - .65, A + .65), (6.75, 7.98), (9.62, 10.85), (B - .65, B + .65)]
RAND = (.95, W.L - .95)
YB = 4.95


def tiefe(s):
    return VOR if any(a < s < e for a, e in FELD) else 0.0


def fen(g, s, br, y0, y1, reihen=(2, 2)):
    return fenster(g, W, s, br, y0, y1, tiefe(s), 'ohne', HO, 3, PH, spal=2, reihen=reihen, quer=.60, tief=.17)


def obergeschosse(g):
    ops = []
    for f, (y0, y1) in enumerate(((5.85, 8.0), (10.20, 12.20), (14.45, 16.05))):
        for i, p in enumerate(PAAR):
            unten = YB + .04 if f == 0 and i in (0, 3) else y0
            for s in p:
                ops.append(fen(g, s, .90, unten, y1, (3, 2) if unten < 5.5 else (2, 2)))
        for s in RAND:
            ops.append(fen(g, s, .74, y0, y1))
    grenzen = [0, FELD[0][0], FELD[0][1], FELD[1][0], FELD[1][1], W.L]
    for a, e in zip(grenzen, grenzen[1:]):
        d = tiefe((a + e) / 2)
        lochwand(g, W, a, e, 4.55, 17.2, [o for o in ops if a < o.c < e], d=d, mat=PH if d else PN_, **KW)
    for a, e in FELD:
        wangen(g, W, a, e, 4.55, 17.2, 0, VOR, PH, 'lr', **KW)
    # Sohlbänke und schmale Rahmenleisten über den Fensterpaaren
    for i, p in enumerate(PAAR):
        d, m = tiefe(p[0]), sum(p) / 2
        for f, y in enumerate((5.85, 10.20, 14.45)):
            if f or i in (1, 2):
                g.sweep(PH, [(m - 1.28, d), (m + 1.28, d)], [(0, y - .16), (.05, y - .14), (.10, y - .06), (.10, y), (0, y + .02)], w=W, caps=True, **KG)
        verdachung(g, W, m, 2.2, 16.10, 'gerade', None, .42, 1.42, .20, d, PH, 0, .5)
        if d:
            verdachung(g, W, m, 2.2, 8.02, 'seg', 'ta_kart_muschel', 1.36, 1.50, .32, d, PH, .34, .8)
            verdachung(g, W, m, 2.2, 12.24, 'giebel', 'ta_kart_muschel', 1.30, 1.50, .30, d, PH, .30, .8)
            for q in (-1, 1):
                for y in (8.34, 12.56):
                    figur(g, 'ta_ranke', W, m + q * .72, y + .10, d + .02, .52, PH)
    for s in RAND:
        for y in (5.85, 10.20, 14.45):
            g.sweep(PH, [(s - .50, 0), (s + .50, 0)], [(0, y - .14), (.05, y - .12), (.08, y - .05), (.08, y), (0, y + .02)], w=W, caps=True, **KG)
    # Gurte zwischen den Feldern
    for a, e in ((0, FELD[0][0]), (FELD[0][1], FELD[1][0]), (FELD[1][1], W.L)):
        for y, h, aus in ((9.20, .22, .11), (13.42, .20, .11), (13.02, .10, .05)):
            zugleiste(g, PH, W, a, e, 0, [(0, y - h), (aus * .5, y - h + .02), (aus * .6, y - .10), (aus, y - .06), (aus, y - .01), (0, y + .02)], True, **KG)


def docke(g, s, d, y0, h):
    """gedrehter Baluster"""
    x, z = W.xz(s, d)
    P = [(.060, 0), (.060, .05), (.034, .07), (.040, .13), (.066, .24), (.062, .32), (.034, .50), (.030, .62), (.044, .66), (.044, .70), (.060, .72), (.060, .78)]
    P = [(r, y0 + y * h / .78) for r, y in P]
    if lmlib.GROB:
        P = [P[0], P[4], P[6], P[-1]]
    g.lathe(PH, (x, z), P, 5 if lmlib.GROB else 8, **KP)


def balkon_(g, m):
    """geschweifter Balkon auf vier Wandpfeilern mit Baluster-Brüstung"""
    b = 1.98
    L = [(m - b, 0), (m - b, .62), (m - b + .55, .66), (m - .70, .92), (m, 1.02), (m + .70, .92), (m + b - .55, .66), (m + b, .62), (m + b, 0)]
    P = [W.xz(s, d) for s, d in L]
    PW = Wand(P)
    g.poly('SteinHell', [(x, YB, z) for x, z in P], n=(0, 1, 0), **KP)
    g.poly(PH, [(x, YB - .30, z) for x, z in P], n=(0, -1, 0), **KG)
    zugleiste(g, PH, PW, 0, PW.L, 0, [(-.04, YB - .30), (.02, YB - .28), (.03, YB - .18), (.10, YB - .12), (.10, YB - .02), (0, YB)], False, **KG)
    h = .98
    for y0, y1, e in ((YB, YB + .13, .02), (YB + h - .13, YB + h, .04)):
        zugleiste(g, PH, PW, .02, PW.L - .02, -.10, [(-.09, y0), (.07 + e, y0), (.07 + e, y1), (-.09, y1), (-.09, y0)], False, **KP)
    S = np.linspace(0, PW.L, 33)
    eck = [0.08, .62, PW.L - .62, PW.L - .08]
    for x in eck:                                                  # Postamente
        c, z = PW.xz(x, -.11)
        g.lathe(PH, (c, z), [(.15, YB), (.15, YB + h + .02), (0, YB + h + .03)], 4, **KP)
    n = 11 if not lmlib.FLACH else 0
    for i in range(n):
        x = .62 + (PW.L - 1.24) * (i + .8) / (n + .6)
        c = PW.xz(x, -.11)
        q = (np.array(c) - W.p[0]) @ W.t[0]
        d = (np.array(c) - W.p[0]) @ W.n[0]
        docke(g, float(q), float(d), YB + .12, .74)
    if lmlib.FLACH:
        zugleiste(g, PH, PW, 0, PW.L, -.10, [(0, YB), (0, YB + h)], False, **KP)
    for q in (-1, 1):                                              # Wandpfeiler, unten geschweift, oben Voluten
        for x, br in ((m + q * 1.55, .52),):
            g.sweep(PH, [(x - br / 2, VOR), (x + br / 2, VOR)], [(0, -.6), (.40, -.6), (.40, .34), (.44, .42), (.42, .60), (.26, .92), (.22, 1.15), (.22, 3.40), (.26, 3.46), (.26, 3.56), (.20, 3.60), (0, 3.62)], w=W, caps=True, **KP)
            volutenkonsole(g, W, x, 3.58, YB - .30, br - .06, .58, VOR, PH, KP)
    volutenkonsole(g, W, m, 3.78, YB - .30, .44, .80, VOR, PH, KP)
    figur(g, 'ta_muschel', W, m, 4.18, VOR + .52, .42, PH)


def erdzone(g):
    ops = []
    for s, br, y1, st, art in ((.90, 1.02, 3.20, 0, 'g'), (A, 2.32, 3.80, .55, 'h'), (7.55, 2.10, 3.80, .42, 'b'), (10.25, 2.10, 3.80, .42, 'b'), (B, 2.32, 3.80, .55, 'b'), (W.L - 1.35, .98, 3.20, 0, 'g')):
        d = tiefe(s)
        o = Op(s, br, -.4, y1 - st, 'seg' if st else 'rect', st or None)
        ys = .44 if s < 9 else .36
        g.fenster(W, o, .34, d=d, frame=None, mat=PH, glas=None, sill=False, **KP)
        S = np.linspace(o.a, o.b, 9 if st else 2)
        # flacher Rahmen um die Öffnung
        g.sweep(PH, [(o.a, -.4)] + [(float(x), float(y)) for x, y in zip(S, o.hi(S))] + [(o.b, -.4)], [(.17, d), (.17, d + .045), (.02, d + .045), (0, d + .02), (0, d - .02)], w=W, plane='v', caps=False, **KG)
        g.box(W, o.a, o.b, -.5, ys, d - .40, d + .04, 'SteinHell', faces='ft', **N0)
        yk = 2.62 if st else 2.40
        if art == 'h':                                             # geschnitztes Portal mit geschlossenem Bogenfeld
            tuer(g, W, s, br - .02, ys, yk, d - .30, 2, 3, HO)
            g.between(W, S, np.full(9, yk), o.hi(S), d - .28, HO, age=.2, ash=0)
            g.sweep(HO, [(o.a, d - .28), (o.b, d - .28)], [(0, yk - .06), (.08, yk - .04), (.10, yk + .06), (0, yk + .08)], w=W, caps=True, **N0)
            figur(g, 'ta_kart_muschel', W, s, yk + .12, d - .27, .62, HO)
            for q in (-1, 1):
                figur(g, 'ta_ranke', W, s + q * .72, yk + .18, d - .27, .52, HO)
        else:
            g.raum = 4
            n = 3 if br > 2 else 2 if br > 1.2 else 1
            g.fenster(W, Op(s, br - .02, .86, yk), .30, d=d, frame=None, mat=HO, cols=2 * n, rows=3, bar=.035, rahmen=.07, glas='GlasHaus', holz=HO, sill=False, **N0)
            g.fenster(W, Op(s, br - .02, yk + .08, y1 - st, o.kind, o.rise), .30, d=d, frame=None, mat=HO, cols=2 * n, rows=1, bar=.035, rahmen=.07, glas='GlasHaus', holz=HO, sill=False, **N0)
            g.raum = 0
            g.box(W, o.a, o.b, yk - .02, yk + .10, d - .34, d - .22, HO, faces='ftb', **N0)
            g.rect(W, o.a, o.b, .06, .90, d - .28, HO, **N0)
            for i in range(2 * n):
                x = o.a + br * (i + .5) / (2 * n)
                flaeche(g, W, x - br / (4 * n) + .06, x + br / (4 * n) - .06, ys + .08, .80, d - .28, d - .255, N0, 'flrtb', HO)
        ops.append(o)
    gr = [0, FELD[0][0], FELD[0][1], FELD[1][0], FELD[1][1], W.L]
    for a, e in zip(gr, gr[1:]):
        d = tiefe((a + e) / 2)
        lochwand(g, W, a, e, -.8, 4.60, [o for o in ops if a < o.c < e], d=d, mat=PH if d else PN_, **KW)
    for a, e in FELD:
        wangen(g, W, a, e, -.8, 4.60, 0, VOR, PH, 'lr', **KW)
    Z = [0] + [v for o in sorted(ops, key=lambda o: o.c) for v in (o.a - .17, o.b + .17)] + [W.L]
    for a, e in zip(Z[::2], Z[1::2]):
        if e - a > .05:
            d = tiefe((a + e) / 2)
            zugleiste(g, 'SteinHell', W, a, e, d, [(0, -.8), (.07, -.8), (.07, .72), (.04, .79), (0, .81)], True, **KT)
    for a, e in ((0, FELD[0][0]), (FELD[0][1], FELD[1][0]), (FELD[1][1], W.L)):
        gurt(g, W, a, e, 4.80, 0, PH, .24, .14)
    for m in (A, B):
        balkon_(g, m)


def zwerchhaus(g):
    """Dachgeschoss in der Mitte mit vier Fenstern, Dreiecksgiebel, ovalem Fenster und Stuckranken"""
    a, e, d = 5.68, 11.98, .04
    m = (a + e) / 2
    ops = [fenster(g, W, s, .90, 18.72, 20.34, d, 'ohne', HO, 3, PH, spal=2, reihen=(2, 2), quer=.6, tief=.16) for p in PAAR[1:3] for s in p]
    lochwand(g, W, a, e, 17.4, 20.70, ops, d=d, mat=PN_, **KW)
    for i in (0, 1):
        p = PAAR[1 + i]
        c = sum(p) / 2
        g.sweep(PH, [(c - 1.24, d), (c + 1.24, d)], [(0, 18.58), (.05, 18.60), (.09, 18.68), (.09, 18.72), (0, 18.74)], w=W, caps=True, **KG)
    tb = 5.6
    for q, x in ((-1, a), (1, e)):
        g.poly(PH, [_r(W, x, 17.4, d), _r(W, x, 20.75, d), _r(W, x, 20.75, -PR.t(20.75)), _r(W, x, 17.4, .4)], n=(W.t[0][0] * q, 0, W.t[0][1] * q), **KW)
    fuss, spitze, b = 20.98, 24.42, (e - a) / 2 + .36
    # Giebelfeld mit ovalem Fenster
    o = Op(m, 1.02, 21.55, 22.33, 'oval', n=9)
    g.raum = 3
    g.fenster(W, o, .16, d=d, frame=[(.12, 0), (.12, .06), (.03, .07), (0, .03)], mat=PH, cols=2, rows=1, bar=.03, rahmen=.04, glas='GlasHaus', holz=HO, sill=False, **KP)
    g.raum = 0
    X = np.array([a, m - .51, m + .51, e])
    yo = lambda x: fuss - .02 + (spitze - fuss - .10) * (1 - abs(x - m) / b)
    N = (W.n[0][0], 0, W.n[0][1])
    S = np.linspace(o.a, o.b, 9)
    g.between(W, S, o.hi(S), np.array([yo(x) for x in S]), d, PH, **KP)
    g.between(W, S, np.full(9, 20.68), o.lo(S), d, PH, **KP)
    for u, v in ((a, o.a), (o.b, e)):
        g.poly(PH, [_r(W, u, 20.68, d), _r(W, v, 20.68, d), _r(W, v, yo(v), d), _r(W, u, yo(u), d)], n=N, **KP)
    for q in (-1, 1):
        figur(g, 'ta_ranke', W, m + q * 1.22, 21.42, d + .02, .90, PH)
        figur(g, 'jo_ranke', W, m + q * .80, 22.02, d + .02, .62, PH)
    figur(g, 'ta_kart_muschel', W, m, 22.44, d + .02, .62, PH)
    zugleiste(g, PH, W, a - .02, e + .02, d, [(0, 20.62), (.06, 20.64), (.08, 20.74), (.24, 20.80), (.28, 20.92), (0, 20.96)], True, **KG)
    zugleiste(g, 'Zink', W, a - .02, e + .02, d, [(.30, 20.90), (.30, 20.94), (0, 20.99)], True, **N0)
    gesimszug(g, W, [(m - b, fuss), (m, spitze), (m + b, fuss)], .32, .9, d, PH)
    # Der Giebel steht als Schauwand vor einem flach geneigten Blechdach
    h = d - .34
    N_ = tuple(-v for v in N)
    P = [(m - b, fuss - .04), (m, spitze - .04), (m + b, fuss - .04)]
    g.poly(PH, [_r(W, x, y, h) for x, y in P][::-1] + [_r(W, x, 20.6, h) for x in (m - b, m + b)], n=N_, **KW)
    for u, v in zip(P, P[1:]):
        poly(g, 'Zink', [_r(W, u[0], u[1] + .06, d + .30), _r(W, v[0], v[1] + .06, d + .30), _r(W, v[0], v[1] + .06, h - .04), _r(W, u[0], u[1] + .06, h - .04)], age=.1, ash=0)
    for q, x in ((-1, a), (1, e)):
        yf, yr = 20.86, 22.22
        poly(g, 'Zink', [_r(W, x + q * .12, yf, h), _r(W, m, yr, h), _r(W, m, yr, -PR.t(yr) - .15), _r(W, x + q * .12, yf, -PR.t(yf) - .15)], age=.1, ash=0)
        g.poly(PH, [_r(W, x + q * .12, yf, h), _r(W, x + q * .12, yf - .16, h), _r(W, x + q * .12, yf - .16, -PR.t(yf)), _r(W, x + q * .12, yf, -PR.t(yf))], n=(W.t[0][0] * q, 0, W.t[0][1] * q), **KG)


def flachgaube(g, s0, s1, X, y0, y1, br=.88):
    """breite Gaube mit flachem Blechdach, Fenster zu zweit oder einzeln"""
    d = -PR.t(y0) + .14
    ops = []
    for s in X:
        ops.append(fenster(g, W, s, br, y0 + .22, y1 - .30, d, 'ohne', HO, 3, PH, spal=2, reihen=(2, 2), quer=.6, tief=.13))
    g.panel(W, s0, s1, y0 - .30, y1 - .06, ops, d, PH, **KP)
    tb = PR.t(y1) + .1
    for q, x in ((-1, s0), (1, s1)):
        g.poly(PH, [_r(W, x, y0 - .30, d), _r(W, x, y1, d), _r(W, x, y1, -tb), _r(W, x, y0 - .30, -tb)], n=(W.t[0][0] * q, 0, W.t[0][1] * q), **KW)
    L = Wand([W.xz(s0, -tb), W.xz(s0, d), W.xz(s1, d), W.xz(s1, -tb)])
    zugleiste(g, PH, L, 0, L.L, 0, [(0, y1 - .16), (.05, y1 - .14), (.12, y1 - .06), (.12, y1), (0, y1 + .02)], False, **KG)
    zugleiste(g, 'Zink', L, 0, L.L, 0, [(.14, y1 - .03), (.14, y1 + .03), (0, y1 + .05)], False, **N0)
    g.poly('Zink', [_r(W, s0, y1 + .05, d), _r(W, s1, y1 + .05, d), _r(W, s1, y1 + .12, -tb), _r(W, s0, y1 + .12, -tb)], n=(0, 1, 0), **N0)


def belvedere(g):
    """Aussichtsaufbau auf dem First: Rundbogenfenster, flaches Zeltdach mit zwei Zapfen"""
    P = [W.xz(6.92, -9.9), W.xz(6.92, -5.9), W.xz(12.18, -5.9), W.xz(12.18, -9.9)]
    for i in range(4):
        v = Wand([P[i], P[(i + 1) % 4]])
        n = 3 if v.L > 4.5 else 2
        ops = []
        g.raum = 3
        for j in range(n):
            o = Op(v.L * (j + .5) / n, .78, 26.40, 27.58, 'arch')
            g.fenster(v, o, .15, frame=[(.10, 0), (.10, .035), (.02, .035), (0, .015)], mat=PH, cols=2, rows=3, bar=.03, rahmen=.05, glas='GlasHaus', holz=HO, sill=False, **KP)
            ops.append(o)
        g.raum = 0
        lochwand(g, v, 0, v.L, 18.0 if i == 3 else 20.5, 28.55, ops, mat=PH, **KW)
        for j in range(n + 1):
            x = min(max(v.L * j / n, .16), v.L - .16)
            flaeche(g, v, x - .15, x + .15, 26.0, 28.30, 0, .04, KP, 'flr', PH)
    ring = P if flaeche2(P) < 0 else P[::-1]
    g.sweep(PH, ring, [(0, 25.72), (.08, 25.76), (.10, 25.92), (0, 25.98)], closed=True, **KG)
    g.sweep(PH, ring, [(0, 28.26), (.06, 28.30), (.08, 28.48), (.30, 28.62), (.40, 28.72), (.42, 28.90), (0, 28.94)], closed=True, **KG)
    g.sweep('Zink', ring, [(.44, 28.84), (.50, 28.86), (.50, 28.96), (.40, 28.97)], closed=True, **N0)
    q = [np.array(p) for p in gehrung(ring, .46)]
    a, b = np.array(W.xz(8.6, -7.9)), np.array(W.xz(10.5, -7.9))
    for i in range(4):
        u, v = q[i], q[(i + 1) % 4]
        m = (u + v) / 2
        if abs((v - u) @ W.t[0]) > 4:
            c, e = (a, b) if np.linalg.norm(u - a) < np.linalg.norm(u - b) else (b, a)
            Q = [(u[0], 28.95, u[1]), (v[0], 28.95, v[1]), (e[0], 29.95, e[1]), (c[0], 29.95, c[1])]
        else:
            c = a if np.linalg.norm(m - a) < np.linalg.norm(m - b) else b
            Q = [(u[0], 28.95, u[1]), (v[0], 28.95, v[1]), (c[0], 29.95, c[1])]
        poly(g, 'BlechDunkel', Q, age=.2, ash=0)
    for c in (a, b):
        g.lathe('Zink', (float(c[0]), float(c[1])), [(.16, 29.86), (.10, 30.0), (.07, 30.08), (.15, 30.22), (.15, 30.32), (.06, 30.44), (.05, 30.52), (.09, 30.62), (0, 30.84)], 8, **N0)


def dach_(g):
    traufe(g, W, 0, W.L, 17.90, 0, PH, .98, .44)
    dach(g, W, .1, W.L - .1, PR, 'BiberNeu')
    for x in (.12, W.L - .12):
        brandwand(g, W, x, PR, .22, .24, PH, 'Zink', 6.0)
    flachgaube(g, .82, 2.32, (1.57,), 18.42, 20.66)
    flachgaube(g, 2.62, 5.48, (3.40, 4.68), 18.42, 20.66)
    flachgaube(g, 12.40, 15.44, (13.26, 14.56), 18.42, 20.66)
    flachgaube(g, 15.72, 17.32, (16.52,), 18.42, 20.66)
    flachgaube(g, 2.60, 5.20, (3.32, 4.50), 21.35, 23.30, .80)
    flachgaube(g, 12.70, 15.30, (13.42, 14.60), 21.35, 23.30, .80)
    for s in (4.4, 6.0, 13.6, 15.3):
        kamin(g, W, s, 7.6, 24.6, 27.6, .48, .36, PH)
    # Rückseite: Dachgeschosswand, davor Terrasse auf dem dritten Obergeschoss
    s1 = 12.0
    hofwand(g, [innen(W, s1, T), innen(W, 0, T)], 19.6, 22.05, [(19.9, 21.7)], PH, 2.6, 1.2)
    g.rect(Wand([innen(W, W.L, T), innen(W, s1, T)]), 0, W.L - s1, .2, 22.05, 0, PH, **KW)
    hofwand(g, [innen(W, s1, TT), innen(W, 0, TT)], .2, 19.9, [(1.4, 3.2), (5.8, 7.6), (10.2, 11.9), (14.4, 16.0)], PH, 2.6, 1.05)
    for s, q in ((0, -1), (s1, 1)):
        g.poly(PH, [_r(W, s, y, -x) for x, y in ((T, .2), (T, 19.9), (TT, 19.9), (TT, .2))], n=(W.t[0][0] * q, 0, W.t[0][1] * q), **KW)
    deck(g, 'Dachbahn', [innen(W, 0, T), innen(W, s1, T), innen(W, s1, TT), innen(W, 0, TT)], 19.72, age=.4, ash=0)
    zugleiste(g, 'Zink', Wand([innen(W, s1, T), innen(W, s1, TT), innen(W, 0, TT), innen(W, 0, T)]), 0, s1 + 2 * (TT - T), 0, [(.05, 19.84), (.06, 19.94), (-.16, 19.95), (-.16, 19.74)], True, **N0)
    # Westwand vor der zurückspringenden Flucht des Nachbarn
    v = Wand([E_(R), E_(R2)])
    g.rect(v, 0, v.L, -.8, 18.2, 0, PH, **KW)


def bau():
    g = Geo()
    erdzone(g)
    obergeschosse(g)
    zwerchhaus(g)
    belvedere(g)
    dach_(g)
    for s in (.10, W.L - .12):
        rohr(g, W, s, .5, 17.3, .11, .05)
    kasten(g, [E_(K), E_(R), innen(W, W.L, T), innen(W, 0, T)], -.4, 18.5)
    kasten(g, [innen(W, 0, T), innen(W, 12.0, T), innen(W, 12.0, TT), innen(W, 0, TT)], -.4, 19.7)
    for m in (A, B):
        kasten(g, [W.xz(m - 1.98, 0), W.xz(m - 1.98, .8), W.xz(m + 1.98, .8), W.xz(m + 1.98, 0)], YB - .3, YB + .98)
    return g


def strahler():
    return []
