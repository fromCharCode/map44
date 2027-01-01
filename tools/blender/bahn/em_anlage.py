"""Eisenbahnmuseum im ehemaligen Bahnbetriebswerk Dresden-Altstadt: Ringlokschuppen mit acht Ständen, Grube der Drehscheibe, Hof, Kohlekran.

Ursprung in der Mitte der Drehscheibe, x nach Osten, z nach Süden, y wie in der Karte. Grundriss, Achsen der Stände und Schornstein nach
der Karte und dem Luftbild; Höhen und Gliederung nach Fotos. Winkel zählen von Osten nach Süden, vom Hof aus gesehen steht Stand 1 links.
"""
from bahnlib import *
import bahnlib
import hbflib

INFO = {'file': 'em_anlage.glb', 'teilhoehe': 99.0, 'zelle': 40.0, 'boden': 7.6, 'ao_weite': 5.0, 'x': -1321.6, 'z': 1229.5, 'yaw': 0.0, 'notes': 'Ringlokschuppen und Drehscheibengrube Eisenbahnmuseum'}
HOF, SOK = 8.10, 8.12
TV = [43.2, 53.0, 62.0, 71.1, 80.1, 89.0, 98.0, 107.0, 116.2]     # Pfeiler an der Torseite
TH = [44.6, 53.3, 61.5, 71.4, 80.4, 88.5, 98.4, 107.4, 116.9]     # Pfeiler an der Rückwand
AX = [48.8, 57.2, 66.6, 75.1, 83.8, 93.4, 102.0, 111.6]           # Achsen der Stände
RV, RH, RL0, RL1 = 28.3, 58.3, 36.0, 46.5                         # Torseite, Rückwand, Aufsatz
RG = 11.62
OFFEN = {3, 4, 5, 6, 7}                                           # Stände mit offenen Toren (ab 0)
FIRST = 16.75
K = dict(age=.55, ash=.5)


def p2(r, w):
    a = math.radians(w)
    return r * math.cos(a), r * math.sin(a)


def tw(i, r):
    """Winkel der Pfeilerreihe i im Abstand r"""
    return TV[i] + (TH[i] - TV[i]) * (r - RV) / (RH - RV)


def dachhoehe(r):
    if r < RL0:
        return FIRST - .35 + .55 * (r - RV) / (RL0 - RV)
    if r <= RL1:
        return 19.15 - .06 * (r - RL0)
    return 17.45 - 1.95 * (r - RL1) / (RH - RL1)


def richtung(P, vorbild):
    f = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return P if (f > 0) == vorbild else P[::-1]


KOL = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip([(0, 1), (1, 1), (1, 0), (0, 0)], [(1, 1), (1, 0), (0, 0), (0, 1)])) > 0


def kol(g, P, y0, y1):
    g.kol(richtung(list(P), KOL), y0, y1)


def boden(g, P, y):
    g.boden(richtung(list(P), not KOL), y)


def flach(g, mat, P, y, oben=True):
    g.poly(mat, [(x, y, z) for x, z in P], n=(0, 1 if oben else -1, 0), **N0)


def balken(g, mat, w, r0, r1, b, y0, y1, yb=None, enden=True):
    """Quader längs einer Achse unter dem Winkel w, b = halbe Breite; yb: Höhe von Unter- und Oberkante am äußeren Ende"""
    a = math.radians(w)
    u, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    if lmlib.GROB and max(r1 - r0, y1 - y0) < lmlib.GROB * 1.5:
        return
    q0, q1 = yb or (y0, y1)
    P = lambda r, s, y: (float(u[0] * r + t[0] * s), y, float(u[1] * r + t[1] * s))
    g.poly(mat, [P(r0, -b, y1), P(r1, -b, q1), P(r1, b, q1), P(r0, b, y1)], n=(0, 1, 0), **N0)
    g.poly(mat, [P(r0, -b, y0), P(r1, -b, q0), P(r1, b, q0), P(r0, b, y0)], n=(0, -1, 0), **N0)
    for s in (-1, 1):
        g.poly(mat, [P(r0, s * b, y0), P(r1, s * b, q0), P(r1, s * b, q1), P(r0, s * b, y1)], n=(t[0] * s, 0, t[1] * s), **N0)
    if enden:
        for r, s, l, h in ((r0, -1, y0, y1), (r1, 1, q0, q1)):
            g.poly(mat, [P(r, -b, l), P(r, b, l), P(r, b, h), P(r, -b, h)], n=(u[0] * s, 0, u[1] * s), **N0)


def ring(g, mat, r0, r1, w0, w1, y0, y1=None, oben=True, n=None, kol_=False):
    """ebener oder geneigter Kreisring"""
    y1 = y0 if y1 is None else y1
    n = n or max(2, int((w1 - w0) / (5 if not lmlib.GROB else 12)))
    A = np.radians(np.linspace(w0, w1, n + 1))
    R = np.linspace(r0, r1, max(2, int((r1 - r0) / (5 if not lmlib.GROB else 15)) + 1))
    Y = y0 + (y1 - y0) * (R - r0) / (r1 - r0)
    V = np.array([[(r * math.cos(a), y, r * math.sin(a)) for r, y in zip(R, Y)] for a in A])
    s = 1 if oben else -1
    nn = np.array([[(-(y1 - y0) * math.cos(a), r1 - r0, -(y1 - y0) * math.sin(a)) for _ in R] for a in A]) * s
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    g.grid(mat, V, nn, V[..., [0, 2]], **N0)
    if kol_:
        for a, b in zip(A, A[1:]):
            q = [(r0 * math.cos(a), y0, r0 * math.sin(a)), (r1 * math.cos(a), y1, r1 * math.sin(a)), (r1 * math.cos(b), y1, r1 * math.sin(b)), (r0 * math.cos(b), y0, r0 * math.sin(b))]
            g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def dach(g):
    for i in range(8):
        def feld(mat, r0, r1, y0, y1, oben):
            P = [(*p2(r0, tw(i, r0)), y0), (*p2(r1, tw(i, r1)), y1), (*p2(r1, tw(i + 1, r1)), y1), (*p2(r0, tw(i + 1, r0)), y0)]
            g.poly(mat, [(x, y, z) for x, z, y in P], n=(0, 1 if oben else -1, 0), **N0)
        for r0, r1 in ((RV - .25, RL0), (RL0 - .5, RL1 + .5), (RL1, RH + .35)):
            a, b = dachhoehe(max(r0 + .51, RV)), dachhoehe(min(r1 - .51, RH))
            feld('EmPappe', r0, r1, a, b, True)
            feld('EmDecke', r0, r1, a - .22, b - .22, False)
        # Aufsatz: vorn und hinten ein Fensterband
        for r, s, y0, y1 in ((RL0, 1, dachhoehe(RL0 - .01), 19.0), (RL1, -1, dachhoehe(RL1 + .01), 18.4)):
            A, B = p2(r, tw(i, r)), p2(r, tw(i + 1, r))
            for k in (1, -1):
                w = Wand([A, B]) if s * k > 0 else Wand([B, A])
                aus = k > 0
                if s > 0 and aus:
                    g.rect(w, 0, w.L, y0, y1, 0, 'EmPappe', **N0)
                else:
                    o = [Op(w.L / 2, w.L - .9, y0 + .35, y1 - .3)]
                    g.panel(w, 0, w.L, y0 - .25, y1, o, mat='EmPappe' if aus else 'EmKalk', **N0)
                    if aus or s > 0:
                        g.fenster(w, o[0], .08, glas='EmGlas', cols=6, rows=2, holz='EmStahl', mat='EmStahl', age=0, frame=[(.06, 0), (.06, .02), (0, .02), (0, 0)])
        # heller Kranz über der Torseite
        A, B = p2(RL0 - .53, tw(i, RL0)), p2(RL0 - .53, tw(i + 1, RL0))
        g.box(Wand([A, B]), 0, math.dist(A, B), 18.85, 19.2, 0, .06, 'EmKranz', **N0)
        w = AX[i]
        if not lmlib.FLACH:                                     # Rauchabzüge über den Ständen
            x, z = p2(33.4, w)
            a = math.radians(w)
            u, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            U = [(-1.5, -.65), (1.5, -.65), (1.5, .65), (-1.5, .65)]
            O = [(-.4, -.4), (.4, -.4), (.4, .4), (-.4, .4)]
            f = lambda q, y: (float(x + u[0] * q[0] + t[0] * q[1]), y, float(z + u[1] * q[0] + t[1] * q[1]))
            for j in range(4):
                k = (j + 1) % 4
                m = (u * (U[j][0] + U[k][0]) + t * (U[j][1] + U[k][1]))
                for s in (1, -1):
                    g.poly('EmBlech', [f(U[j], 13.35), f(U[k], 13.35), f(O[k], 15.2), f(O[j], 15.2)], n=(m[0] * s, .6 * s, m[1] * s), **N0)
            g.lathe('EmBlech', (x, z), [(.36, 15.1), (.36, 17.9), (.50, 17.95), (.50, 18.05), (0, 18.3)], 12, **N0)
            x, z = p2(40.5, w)                                  # Lüfter auf dem Aufsatz
            klotz(g, 'EmBlech', x - .35, x + .35, 18.8, 19.75, z - .35, z + .35)


def tragwerk(g):
    if lmlib.FLACH:
        return
    for i in range(9):
        for r in (RL0, RL1):
            if i in (0, 8):
                continue
            w = tw(i, r)
            if i == 3 and r == RL1:                             # hier steht der Schornstein
                r += 0
            balken(g, 'EmBeton', w, r - .25, r + .25, .22, HOF, dachhoehe(r + (.01 if r == RL1 else -.01)) - .2)
            x, z = p2(r, w)
            c = [p2(r - .25, w - .4), p2(r + .25, w - .4), p2(r + .25, w + .4), p2(r - .25, w + .4)]
            kol(g, c, HOF, 16)
        for r0, r1 in ((RV + .2, RL0), (RL0, RL1), (RL1, RH - .2)):
            a, b = dachhoehe(r0 + .01) - .2, dachhoehe(r1 - .01) - .2
            balken(g, 'EmBeton', (tw(i, r0) + tw(i, r1)) / 2, r0, r1, .17, a - .62, a, (b - .62, b), enden=False)
    if lmlib.GROB:
        return
    for i in range(8):                                          # Nebenträger und Lampen
        for r in (31.5, 41.2, 51.0, 54.6):
            A, B = p2(r, tw(i, r)), p2(r, tw(i + 1, r))
            y = dachhoehe(r) - .22
            w = Wand([A, B])
            g.box(w, 0, w.L, y - .28, y, -.08, .08, 'EmBeton', faces='fb', **N0)
            g.rect(Wand([B, A]), 0, w.L, y - .28, y, .08, 'EmBeton', **N0)
        for r in (34.0, 43.5, 52.5):
            x, z = p2(r, tw(i, r) + 1.2 * 28 / r if i else TV[0] + 2.4)
            y = min(13.6, dachhoehe(r) - 1.4)
            g.tube('EmStahl', [(x, y + .2, z), (x, dachhoehe(r) - .2, z)], .012, 4, **N0)
            g.lathe('EmStahl', (x, z), [(.27, y - .02), (.24, y + .06), (.08, y + .16), (.05, y + .3), (0, y + .3)], 12, **N0)
            g.lathe('EmLampe', (x, z), [(0, y - .06), (.07, y - .04), (.09, y + .02), (.06, y + .08)], 10, **N0)


def torseite(g):
    for i in range(8):
        A, B = p2(RV, TV[i]), p2(RV, TV[i + 1])
        w = Wand([A, B])
        L = w.L
        tor = Op(L / 2, L - .56, HOF, 13.15)
        fen = Op(L / 2, L - .62, 13.75, 15.55)
        for y0, y1, o, m in ((HOF - .4, 13.45, [tor], 'EmZiegel'), (13.45, 15.85, [fen], 'EmZiegel'), (15.85, FIRST - .1, [], 'EmZiegel')):
            g.panel(w, 0, L, y0, y1, o, mat=m, **N0)
        g.fenster(w, tor, .36, glas=None, mat='EmStahl', age=0, frame=[(.09, 0), (.09, .05), (0, .05), (0, 0)])
        g.fenster(w, fen, .12, glas='EmGlasHell', cols=5, rows=3, holz='EmStahl', mat='EmZiegel', age=0)
        g.box(w, 0, L, 13.18, 13.42, 0, .05, 'EmBeton', **N0)
        g.box(w, 0, L, FIRST - .38, FIRST - .08, 0, .22, 'EmKranz', **N0)
        for s in (0, L):                                        # helle Pfeiler zwischen den Fenstern, unten Stahlstützen
            g.box(w, max(0, s - .2), min(L, s + .2), 13.42, FIRST - .4, 0, .07, 'EmKranz', **N0)
            g.box(w, max(0, s - .24), min(L, s + .24), HOF - .3, 13.2, 0, .06, 'EmStahl', **N0)
        q = Wand([p2(RV + .38, tw(i + 1, RV)), p2(RV + .38, tw(i, RV))])
        for y0, y1, o in ((HOF - .1, 13.45, Op(q.L / 2, L - .56, HOF, 13.15)), (13.45, 16.3, Op(q.L / 2, L - .62, 13.75, 15.55))):
            g.panel(q, 0, q.L, y0, y1, [o], mat='EmKalk', **N0)
        for a, b in ((TV[i], TV[i] + .62), (TV[i + 1] - .62, TV[i + 1])):
            kol(g, [p2(RV - .06, a), p2(RV + .4, a), p2(RV + .4, b), p2(RV - .06, b)], HOF - .5, 14)
        torfluegel(g, w, i)
        if not lmlib.GROB:                                      # Standnummer
            g.box(w, L / 2 - .22, L / 2 + .22, 13.20, 13.62, .05, .08, 'EmNummer', **N0)


def torfluegel(g, w, i):
    L = w.L
    offen = i in OFFEN
    b = (L - .60) / 2
    for s, q in ((.30, 1), (L - .30, -1)):
        if offen:
            P = w.xz(np.array([s, s + q * .10]), np.array([.05, .05 + b])) if False else None
            a, c = np.array(w.xz(s, .06), float).ravel(), np.array(w.xz(s - q * .16, .06 + b), float).ravel()
        else:
            a, c = np.array(w.xz(s, -.10), float).ravel(), np.array(w.xz(s + q * b, -.10), float).ravel()
        fl = [Wand([tuple(a), tuple(c)]), Wand([tuple(c), tuple(a)])]
        for f in fl:
            g.box(f, 0, f.L, HOF + .06, 13.08, -.03, .03, 'EmTor', faces='flrt', **N0)
            if lmlib.GROB:
                continue
            for y in (HOF + .06, HOF + 1.7, HOF + 3.35, 12.94):
                g.box(f, 0, f.L, y, y + .14, .03, .07, 'EmTor', **N0)
            for x in (0, f.L - .12):
                g.box(f, x, x + .12, HOF + .06, 13.08, .03, .07, 'EmTor', faces='flr', **N0)
        n = np.array([-(c - a)[1], (c - a)[0]]) / np.linalg.norm(c - a) * .08
        kol(g, [tuple(a + n), tuple(c + n), tuple(c - n), tuple(a - n)], HOF, 13)


def aussen(g):
    """Rückwand und die beiden Stirnwände, außen Ziegel, innen gekalkt"""
    def wand(A, B, ops, y_oben, tueren=(), innen=True):
        w = Wand([A, B])
        n = 10
        yo = lambda s: np.array([y_oben(t / w.L) for t in np.atleast_1d(s)])
        unten = min(y_oben(0), y_oben(1)) - .05
        fen = [o for o in ops if o not in tueren]
        ys = 11.0 if fen and tueren else None
        for k in (1, -1):
            v = w if k > 0 else Wand([w.xz(w.L, -.38), w.xz(0, -.38)])
            sp = lambda o: o if k > 0 else Op(w.L - o.c, o.w, o.y0, o.top)
            m = 'EmZiegel' if k > 0 else 'EmKalk'
            g.panel(v, 0, w.L, HOF - .5, unten, [sp(o) for o in ops], mat=m, **N0)
            s = np.linspace(0, w.L, n + 1)
            Y = yo(s if k > 0 else w.L - s)
            if (Y > unten + .02).any():
                g.between(v, s, np.full(n + 1, unten), np.maximum(Y, unten), 0, m, **N0)
            for o in ops:
                if o in tueren:
                    g.fenster(v, sp(o), .19, glas=None, mat=m, age=0)
                else:
                    g.fenster(v, sp(o), .19, glas='EmGlas' if k > 0 else None, cols=5, rows=6, holz='EmStahl' if k > 0 else None, mat=m, age=0)
        return w
    for i in range(8):
        A, B = p2(RH, TH[i + 1]), p2(RH, TH[i])
        L = math.dist(A, B)
        c = L * (TH[i + 1] - AX[i]) / (TH[i + 1] - TH[i])
        if i in (0, 6):
            ops = [Op(c, 3.9, HOF, 13.0)]
            t = ops
        elif i == 7:
            ops = [Op(L * .30, 1.60, HOF, 10.35), Op(L * .68, 2.7, 9.9, 13.4)]
            t = ops[:1]
        else:
            ops, t = [Op(L * f, 2.7, 9.9, 13.4) for f in (.27, .73)], []
        w = wand(A, B, ops, lambda f: 15.55, t)
        g.box(w, 0, L, 15.25, 15.6, 0, .12, 'EmKranz', faces='ftb', **N0)
        for s in (0, L):
            g.box(w, max(0, s - .3), min(L, s + .3), HOF - .5, 15.2, 0, .14, 'EmZiegel', faces='flrt', **N0)
        s0 = 0.0
        D = [p2(RH, TH[i + 1]), p2(RH - .4, TH[i + 1]), p2(RH - .4, TH[i]), p2(RH, TH[i])]
        Q = lambda s, d: tuple(np.array(w.xz(s, d), float).ravel())
        grenzen = [0.0] + [x for o in t if i == 7 for x in (o.a, o.b)] + [L]
        for a, b in zip(grenzen[::2], grenzen[1::2]):
            kol(g, [Q(a, 0), Q(b, 0), Q(b, -.4), Q(a, -.4)], HOF - .5, 15)
        if i in (0, 6):                                         # Tore der beiden durchgehenden Gleise, geschlossen
            for q in (1, -1):
                f = w if q > 0 else Wand([w.p[1], w.p[0]])
                o = ops[0]
                a, b = (o.a, o.b) if q > 0 else (L - o.b, L - o.a)
                d = -.16 if q > 0 else .22
                g.rect(f, a, b, HOF, 13.0, d, 'EmTor', **N0)
                for x in np.linspace(a, b, 5):
                    g.box(f, max(a, x - .06), min(b, x + .06), HOF, 13.0, d, d + .05, 'EmTor', faces='flr', **N0)
                for y in (HOF, HOF + 1.6, HOF + 3.2, 12.86):
                    g.box(f, a, b, y, y + .14, d, d + .05, 'EmTor', faces='ftb', **N0)
    prof = lambda r: dachhoehe(min(max(r, RV), RH)) + .12
    ost = wand(p2(RH, TH[0]), p2(RV, TV[0]), [Op(x, 2.2, 10.0, 13.0) for x in (4.5, 11.5, 18.5, 25.0)], lambda f: prof(RH + (RV - RH) * f))
    west = wand(p2(RV, TV[8]), p2(RH, TH[8]), [Op(x, 2.2, 10.0, 13.0) for x in (5.0, 11.5, 18.5, 25.5)], lambda f: prof(RV + (RH - RV) * f))
    for w in (ost, west):
        Q = lambda s, d: tuple(np.array(w.xz(s, d), float).ravel())
        kol(g, [Q(0, 0), Q(w.L, 0), Q(w.L, -.4), Q(0, -.4)], HOF - .5, 15)
        g.box(w, 0, w.L, HOF - .5, HOF + .35, 0, .06, 'EmBeton', faces='flrt', **N0)
    # freistehend gemauerter Schornstein hinter dem Aufsatz
    x, z = 16.4, 47.0
    klotz(g, 'EmZiegel', x - 1.15, x + 1.15, HOF, 19.3, z - 1.15, z + 1.15)
    kol(g, [(x - 1.15, z + 1.15), (x + 1.15, z + 1.15), (x + 1.15, z - 1.15), (x - 1.15, z - 1.15)], HOF, 16)
    g.lathe('EmZiegel', (x, z), [(1.0, 19.3), (.98, 19.9), (.72, 28.6), (.86, 28.7), (.86, 29.2), (.74, 29.3), (.74, 29.7), (.5, 29.7), (.5, 28.5)], 20 if not lmlib.GROB else 8, **N0)
    for y in (21.5, 23.5, 25.5, 27.5):
        r = .98 - .26 * (y - 19.9) / 8.7 + .012
        g.lathe('EmStahl', (x, z), [(r, y), (r + .015, y), (r + .015, y + .1), (r, y + .1)], 20, **N0)


def boeden(g):
    for i in range(8):
        P = [p2(RV - .3, tw(i, RV)), p2(RH - .1, TH[i]), p2(RH - .1, TH[i + 1]), p2(RV - .3, tw(i + 1, RV))]
        ring(g, 'EmBoden', RV - .3, RH, (TV[i] + TH[i]) / 2 - .7, (TV[i + 1] + TH[i + 1]) / 2 + .7 if i == 7 else (TV[i + 1] + TH[i + 1]) / 2 - .7, HOF, n=2)
        boden(g, P, HOF)
        gleis(g, AX[i], RG, RH - 2.6, i)
    x = [p2(RH - .5, TH[7] + 5.1), p2(RH + 1.2, TH[7] + 5.1), p2(RH + 1.2, TH[7] + 7.6), p2(RH - .5, TH[7] + 7.6)]
    flach(g, 'EmBeton', x, HOF - .01)
    boden(g, x, HOF - .01)
    # Hof: Schlacke zwischen den Gleisen, rund um die Grube ein Betonkranz
    ring(g, 'EmSchotter', 14.2, RV - .3, 37.5, 122.5, HOF - .04, kol_=True)
    ring(g, 'EmSchotter', 14.2, 34, 34.5, 37.5, HOF - .28, n=1)
    ring(g, 'EmBeton', RG, 14.2, 37.5, 122.5, HOF - .01, HOF - .04, kol_=True)
    ring(g, 'EmBeton', RG, 13.4, 122.5, 397.5, HOF - .01, HOF - .02, kol_=True)
    ring(g, 'EmBeton', 13.4, 14.6, 122.5, 397.5, HOF - .02, HOF - .38, kol_=True)


def gleis(g, w, r0, r1, i):
    for s in (-1, 1):
        a = math.radians(w)
        t = np.array([-math.sin(a), math.cos(a)]) * s * .7525
        for q0, q1, m, y0, y1 in ((-.036, .036, 'EmSchiene', HOF - .06, SOK), (-.10, -.036, 'EmNut', HOF, HOF + .004), (.036, .10, 'EmNut', HOF, HOF + .004)):
            u = np.array([math.cos(a), math.sin(a)])
            T = np.array([-math.sin(a), math.cos(a)])
            c = s * .7525
            A = [u * r0 + T * (c + q0), u * r1 + T * (c + q0), u * r1 + T * (c + q1), u * r0 + T * (c + q1)]
            flach(g, m, [tuple(x) for x in A], y1)
            if m == 'EmSchiene' and not lmlib.GROB:
                for x, y, n in ((A[0], A[1], -1), (A[3], A[2], 1)):
                    g.poly(m, [(x[0], y0, x[1]), (y[0], y0, y[1]), (y[0], y1, y[1]), (x[0], y1, x[1])], n=(T[0] * n, 0, T[1] * n), **N0)
    if lmlib.FLACH:
        return
    for r in np.arange(14.6, RV - .6, .66):                       # Schwellen im Hof
        balken(g, 'EmBohle', w, r - .13, r + .13, 1.28, HOF - .1, HOF - .018, enden=False)
    balken(g, 'EmBohle', w, RV - .2, r1, .66, HOF - .1, HOF + .012)       # Bohlen über der Arbeitsgrube
    balken(g, 'EmBohle', w, r1 + .1, r1 + .45, 1.25, HOF, HOF + .55)       # Prellbohle
    for s in (-1, 1):
        a = math.radians(w)
        x, z = p2(r1 + .02, w)
        t = np.array([-math.sin(a), math.cos(a)]) * s * .875
        c = [np.array([x, z]) + t + np.array([math.cos(a), math.sin(a)]) * d + np.array([-math.sin(a), math.cos(a)]) * e for d, e in ((-.06, -.2), (.1, -.2), (.1, .2), (-.06, .2))]
        g.poly('EmBohle', [(q[0], HOF + .95, q[1]) for q in c], n=(0, 1, 0), **N0)
    kol(g, [p2(r1 + .1, w - 1.2), p2(r1 + .45, w - 1.2), p2(r1 + .45, w + 1.2), p2(r1 + .1, w + 1.2)], HOF, HOF + .55)


def grube(g):
    s = 72 if not lmlib.GROB else 20
    A = np.radians(np.linspace(0, 360, s + 1))
    def mantel(mat, r, y0, y1, innen):
        V = np.array([[(r * math.cos(a), y, r * math.sin(a)) for y in (y0, y1)] for a in A])
        n = np.array([[(-math.cos(a) * innen, 0, -math.sin(a) * innen)] * 2 for a in A])
        U = np.array([[(r * a, y) for y in (y0, y1)] for a in A])
        g.grid(mat, V, n, U, **N0)
    mantel('EmQuader', RG, 6.75, HOF - .02, 1)
    ring(g, 'EmBeton', .9, 10.4, 0, 360, 6.86, 6.74, n=s)
    ring(g, 'EmBeton', 10.4, RG, 0, 360, 6.92, n=s)
    mantel('EmBeton', 10.4, 6.70, 6.92, 1)
    g.lathe('EmQuader', (0, 0), [(.95, 6.8), (.95, 7.05), (.7, 7.12), (0, 7.12)], 20, **N0)
    if not lmlib.GROB:
        for r in (10.86, 10.93):
            mantel('EmSchiene', r, 6.92, 7.05, 1 if r < 10.9 else -1)
        ring(g, 'EmSchiene', 10.86, 10.93, 0, 360, 7.05, n=s)
    for a, b in zip(A[::3], A[3::3]):
        P = [(r * math.cos(t), y, r * math.sin(t)) for r, t, y in ((RG, a, 6.92), (RG, b, 6.92), (RG, b, HOF), (RG, a, HOF))]
        g.col += [P[0], P[1], P[2], P[0], P[2], P[3], P[0], P[2], P[1], P[0], P[3], P[2]]
        boden(g, [(0, 0), (RG * math.cos(a), RG * math.sin(a)), (RG * math.cos(b), RG * math.sin(b))], 6.9)


def kran(g):
    """Kohlekran: Säule mit Gitterausleger auf Ziegelsockel, daneben der Kohlenbansen aus Altschwellen"""
    x, z, y = 38.5, 17.5, 7.95
    klotz(g, 'EmZiegel', x - 1.25, x + 1.25, y - .4, y + 3.2, z - 1.25, z + 1.25)
    klotz(g, 'EmBeton', x - 1.4, x + 1.4, y + 3.2, y + 3.4, z - 1.4, z + 1.4)
    kol(g, [(x - 1.25, z + 1.25), (x + 1.25, z + 1.25), (x + 1.25, z - 1.25), (x - 1.25, z - 1.25)], y - .5, y + 3.4)
    b = y + 3.4
    m = 'EmBlau'
    E = [(-.55, -.55), (.55, -.55), (.55, .55), (-.55, .55)]
    H = 5.4
    def gitter(P, Q, n, r=.05, d=.028):
        """vier Gurte von P nach Q (je vier Ecken) mit Zickzackstreben"""
        for a, c in zip(P, Q):
            g.tube(m, [tuple(a), tuple(c)], r, 5, **N0)
        if lmlib.GROB:
            return
        for j in range(4):
            k = (j + 1) % 4
            for i in range(n):
                f0, f1 = i / n, (i + 1) / n
                A, B = P[j] + (Q[j] - P[j]) * f0, P[k] + (Q[k] - P[k]) * f1
                g.tube(m, [tuple(A), tuple(B)] if i % 2 else [tuple(P[k] + (Q[k] - P[k]) * f0), tuple(P[j] + (Q[j] - P[j]) * f1)], d, 4, **N0)
    P = [np.array([x + a, b, z + c]) for a, c in E]
    Q = [np.array([x + a * .7, b + H, z + c * .7]) for a, c in E]
    gitter(P, Q, 6)
    klotz(g, m, x - .9, x + .9, b, b + .25, z - .9, z + .9)
    # Ausleger nach Westen über das Freigleis
    t = np.array([-.93, 0, -.36]) / math.hypot(.93, .36)
    s = np.array([-t[2], 0, t[0]])
    F, Sp = np.array([x, b + 1.6, z]), np.array([x, b + 6.6, z]) + t * 8.4
    P = [F + s * a + np.array([0, c, 0]) + t * .5 for a, c in ((-.45, 0), (.45, 0), (.45, .6), (-.45, .6))]
    Q = [Sp + s * a + np.array([0, c, 0]) for a, c in ((-.12, 0), (.12, 0), (.12, .2), (-.12, .2))]
    gitter(P, Q, 11, .042, .022)
    for q in (-.1, .1):
        g.tube('EmStahl', [tuple(Sp + s * q), (x, b + H, z)], .018, 4, **N0)
        g.tube('EmStahl', [tuple(Sp + s * q), tuple(Sp + s * q - np.array([0, 5.2, 0]))], .014, 4, **N0)
    G = Sp - np.array([0, 5.2, 0])
    for q in (-1, 1):                                           # Greifer
        g.poly('EmStahl', [tuple(G + s * .45), tuple(G - s * .45), tuple(G - s * .45 + t * q * .7 - np.array([0, .75, 0])), tuple(G + s * .45 + t * q * .7 - np.array([0, .75, 0]))], n=tuple(t * q + np.array([0, .4, 0])), **N0)
        g.poly('EmStahl', [tuple(G + s * .45 + t * q * .7 - np.array([0, .75, 0])), tuple(G - s * .45 + t * q * .7 - np.array([0, .75, 0])), tuple(G - s * .45 - np.array([0, 1.15, 0])), tuple(G + s * .45 - np.array([0, 1.15, 0]))], n=tuple(t * q - np.array([0, .6, 0])), **N0)
    # Maschinenhaus und Gegengewicht
    c = F - t * 1.5
    klotz(g, m, c[0] - .95, c[0] + .95, b + .9, b + 2.9, c[2] - .8, c[2] + .8)
    klotz(g, 'EmPappe', c[0] - 1.05, c[0] + 1.05, b + 2.9, b + 3.0, c[2] - .9, c[2] + .9)
    klotz(g, 'EmGlasHell', c[0] - .96, c[0] + .96, b + 1.9, b + 2.6, c[2] - .5, c[2] + .5)
    # Bansen
    x0, x1, z0, z1 = 40.6, 47.2, 16.5, 24.5
    for a, c_, d, e in ((x0, x1, z0 - .2, z0), (x0, x1, z1, z1 + .2), (x1, x1 + .2, z0 - .2, z1 + .2)):
        klotz(g, 'EmBohle', a, c_, y - .3, y + 1.5, d, e)
        kol(g, [(a, e), (c_, e), (c_, d), (a, d)], y - .3, y + 1.6)
    import loklib
    loklib.kohle(g, x0 - .3, x1, (z1 - z0) / 2, 0, 0) if False else None
    h = Geo()
    loklib.kohle(h, x0 - .4, x1 + .05, (z1 - z0) / 2, y - .1, 1.75, 23)
    for (gr, mat), L in h.ch.items():
        for V, N_, U, C, T in L:
            V = V.copy()
            V[:, 2] += (z0 + z1) / 2
            g.ch.setdefault((gr, mat), []).append((V, N_, U, C, T))
    kol(g, [(x0 + .3, z1), (x1, z1), (x1, z0), (x0 + .3, z0)], y - .3, y + 1.3)


def werkstatt(g):
    """Kulisse im Schuppen: Werkbänke, Schränke, Radsatz, Ölkannen und Bänke für Besucher"""
    if lmlib.FLACH:
        return
    def ort(r, w):
        a = math.radians(w)
        u, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        return lambda p, q: tuple(np.array(p2(r, w)) + u * p + t * q)
    def quad(f, mat, p0, p1, q0, q1, y0, y1, hart=False):
        E_ = [f(p0, q0), f(p1, q0), f(p1, q1), f(p0, q1)]
        m = np.mean(E_, 0)
        flach(g, mat, E_, y1)
        if y0 > HOF + .05:
            flach(g, mat, E_, y0, False)
        for j in range(4):
            a, b = E_[j], E_[(j + 1) % 4]
            n = (np.array(a) + b) / 2 - m
            g.poly(mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], n=(n[0], 0, n[1]), **N0)
        if hart:
            kol(g, E_, y0, y1)
    for w in (62.0, 80.4, 89.0):                                # Werkbänke an der Rückwand
        f = ort(56.9, w)
        quad(f, 'EmBohle', -.4, .4, -1.3, 1.3, HOF + .80, HOF + .88)
        quad(f, 'EmBlech', -.32, .36, -1.2, -.5, HOF, HOF + .80)
        quad(f, 'EmBlech', -.32, .36, .5, 1.2, HOF, HOF + .80)
        quad(f, 'EmStahl', -.10, .12, -.75, -.60, HOF + .88, HOF + 1.12)
        quad(f, 'EmStahl', -.22, -.02, -.80, -.55, HOF + 1.02, HOF + 1.12)
        for q in (.1, .32, .5, .9):
            quad(f, 'EmRot' if q in (.32, .9) else 'EmBlech', .05, .20, q, q + .14, HOF + .88, HOF + 1.05 + q * .1)
        kol(g, [f(-.4, -1.3), f(.4, -1.3), f(.4, 1.3), f(-.4, 1.3)], HOF, HOF + .9)
    for w, r in ((44.9, 40), (44.9, 41.1), (115.2, 47), (115.2, 48.1)):
        quad(ort(r, w), 'EmBlech', -.5, .5, -.25, .25, HOF, HOF + 1.95, True)
    for w, r in ((71.2, 40.6), (89.2, 40.8), (98.2, 40.8), (107.1, 40.8)):     # Bänke zwischen den Säulen
        f = ort(r, w)
        quad(f, 'EmBohle', -.9, .9, -.2, .2, HOF + .43, HOF + .48)
        for p in (-.7, .7):
            quad(f, 'EmStahl', p - .04, p + .04, -.18, .18, HOF, HOF + .43)
        kol(g, [f(-.9, -.2), f(.9, -.2), f(.9, .2), f(-.9, .2)], HOF, HOF + .5)
    h = Geo()                                                    # Treibradsatz als Schaustück auf Stand 2
    for q in (1, -1):
        rad(h, 0, .80, .9525, q, speichen=17, nabe=.16, gegen=70 if q > 0 else 160)
    h.tube('LokStahl', [(0, .9525, -.95), (0, .9525, .95)], .11, 12, **N0)
    a = math.radians(AX[1])
    for r in (34.0, 37.2):
        for (gr, mat), L in h.ch.items():
            for V, N_, U, C, T in L:
                R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
                p = p2(r, AX[1])
                g.ch.setdefault((gr, mat), []).append((V @ R.T + np.array([p[0], SOK, p[1]]), N_ @ R.T, U, C, T))
        f = ort(r, AX[1])
        kol(g, [f(-.95, -.95), f(.95, -.95), f(.95, .95), f(-.95, .95)], HOF, HOF + 2)


def bau():
    g = Geo()
    dach(g)
    tragwerk(g)
    torseite(g)
    aussen(g)
    boeden(g)
    grube(g)
    kran(g)
    werkstatt(g)
    # Tafel mit dem Namen über der Torseite, die Schrift setzt eisenbahnmuseum.gd
    m = 80.0
    a = math.radians(m)
    u, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    A, B = u * 34.95 - t * 5.4, u * 34.95 + t * 5.4
    w = Wand([tuple(A), tuple(B)])
    g.box(w, 0, w.L, 17.55, 18.85, 0, .08, 'EmKranz', **N0)
    g.rect(Wand([tuple(B), tuple(A)]), 0, w.L, 17.55, 18.85, 0, 'EmPappe', **N0)
    return bahnlib.aussen(g, im_schuppen)


def im_schuppen(P):
    """Punkte innerhalb der Mauern und unter dem Dach"""
    U = np.array([p2(RV, w) for w in TV] + [p2(RH, w) for w in TH[::-1]], float)
    x, z = P[:, 0], P[:, 2]
    i = np.zeros(len(P), bool)
    for (xa, za), (xb, zb) in zip(U, np.roll(U, -1, 0)):
        i ^= ((za > z) != (zb > z)) & (x < (xb - xa) * (z - za) / (zb - za + 1e-12) + xa)
    dach_ = np.array([dachhoehe(min(max(r, RV), RH)) for r in np.hypot(x, z)])
    return i & (P[:, 1] < dach_ + .1)


def strahler():
    L = [((*[p2(r, w)[0]], 13.2, p2(r, w)[1]), 420.0) for w in AX for r in (34.0, 43.5, 52.5)]
    L += [((p2(26.0, w)[0], 14.5, p2(26.0, w)[1]), 500.0) for w in (48, 66, 84, 102, 114)]
    return [((float(p[0]), p[1], float(p[2])), e) for p, e in L]
