"""Jägerhof, Hofseite: Langbau mit Zwillingsfenstern, altem Holztor und Portalbogen, dazu der mittlere und der nördliche Treppenturm"""
from jaegerhoflib import *

INFO = info('jaegerhof_ost.glb', 'Hofseite des Jägerhofs mit Mittelturm, Nordturm, geschnitztem Holztor und Portalbogen')
OBEN = (4.95, 6.35)                                          # Fenster des Obergeschosses
G = dict(gitter=(4, 6))


def wandstueck(g, s0, s1, einzel, paare, unten=(), offen=()):
    fen, pf = [(Loch((a + b) / 2, b - a, *OBEN), {}) for a, b in einzel], []
    for p in paare:
        L, m = zwilling(*p, *OBEN)
        fen += [(o, {}) for o in L]
        pf.append(m)
    wand1(g, OST, s0, s1, FUSS, TR + .1, fen + [(Loch(c, b, u, o), dict(G, **k)) for c, b, u, o, k in unten], doppel=pf, alt=.30, offen=offen)


def brett(g, P, mat='HolzGrau', dick=.03, age=.4):
    """Brett aus vier Ecken der Oberseite (unten links, unten rechts, oben rechts, oben links)"""
    P = np.array(P, float)
    n = np.cross(P[1] - P[0], P[3] - P[0])
    n = n / np.linalg.norm(n)
    n = n if n[1] > 0 else -n
    Q = P - n * dick
    g.poly(mat, P, n=n, age=age, ash=0)
    g.poly(mat, Q[::-1], n=-n, age=.8, ash=0)
    for i in (0, 1, 3):
        j = (i + 1) % 4
        m = (P[i] + P[j]) / 2 - P.mean(0)
        g.poly(mat, [Q[i], Q[j], P[j], P[i]], n=m / np.linalg.norm(m), age=.6, ash=0)


def vordach(g, w, s0, s1, yo, yu, aus, seed):
    """Pultdach aus zwei Reihen schmaler Bretter auf Knaggen"""
    r = np.random.default_rng(seed)
    p = lambda s, f, h=0.0: w.p3(s, .02 + (aus - .02) * f, yo + (yu - yo) * f + h)
    if lmlib.GROB:
        brett(g, [p(s0, 1), p(s1, 1), p(s1, 0), p(s0, 0)])
        return
    n = int((s1 - s0) / .125)
    for f0, f1, h in ((0, .56, .035), (.50, 1, 0)):
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n + .004, s0 + (s1 - s0) * (i + 1) / n - .004
            e = f1 + float(r.uniform(-.03, .03))
            brett(g, [p(a, e, h), p(b, e, h), p(b, f0, h), p(a, f0, h)], dick=.024, age=float(r.uniform(.15, .75)))
    for s in (s0 + .10, (s0 + s1) / 2, s1 - .10):             # Sparren mit Knagge
        q = [p(s, 0, -.03), p(s, .94, -.03), p(s, .94, -.12), p(s, 0, -.12)]
        for v in (-1, 1):
            m = w.t[0] * v
            Q = np.array(q) + np.array([m[0], 0, m[1]]) * .04
            g.poly('TuerDunkel', Q, n=(float(m[0]), 0, float(m[1])), age=.4, ash=0)
        U = np.array([w.t[0][0], 0, w.t[0][1]]) * .04
        g.poly('TuerDunkel', [np.array(q[3]) - U, np.array(q[3]) + U, np.array(q[2]) + U, np.array(q[2]) - U], n=(0, -1, 0), age=.5, ash=0)
    w2 = w
    g.box(w2, s0 + .04, s1 - .04, yo - .20, yo - .06, 0, .10, 'TuerDunkel', faces='flrtb', age=.4, ash=0)
    f = .90
    d = .02 + (aus - .02) * f
    y = yo + (yu - yo) * f
    g.box(w2, s0 + .04, s1 - .04, y - .13, y - .03, d - .05, d + .05, 'TuerDunkel', faces='flrtb', age=.4, ash=0)


def holztor(g, w):
    """zweiteiliges altes Tor: oben Strahlenfächer im Viertelbogen, unten Bretter mit kleiner Rosette"""
    o = Op(29.30, 2.06, .12, 3.69)
    d, M = -.10, 'TuerDunkel'
    g.sweep(KELLE, o.contour(), [(0, 0), (0, d - .02)], w=w, plane='v', age=.3, ash=0)
    if lmlib.GROB:
        g.rect(w, o.a, o.b, o.y0, o.y1, d, M, age=.4, ash=0)
        return o
    r = np.random.default_rng(5)
    n = 12
    for i in range(n):                                       # senkrechte Bretter mit offenen Fugen
        a, b = o.a + o.w * i / n + .003, o.a + o.w * (i + 1) / n - .003
        g.box(w, a, b, o.y0, o.y1, d - .02, d + float(r.uniform(0, .008)), M, faces='flr', age=float(r.uniform(.05, .7)), ash=0)
    B = lambda a, b, u, v, t, al=.3: g.box(w, a, b, u, v, d, d + t, M, faces='flrtb', c=.01, age=al, ash=0)
    B(o.a, o.b, 1.62, 1.90, .075)
    B(o.a, o.b, 3.56, 3.69, .07)
    B(o.a, o.b, .12, .30, .06)
    for a in (o.a, o.b - .13):
        B(a, a + .13, .30, 3.56, .055)
    cx, cy, R = o.a + .10, 1.98, 1.78                         # Fächer: Mittelpunkt links unten
    k = dict(age=.15, ash=0)
    bo = [(cx + R * math.cos(t), cy + R * .86 * math.sin(t)) for t in np.linspace(math.pi / 2, .02, 15)]
    g.sweep(M, bo, [(.045, 0), (.045, .05), (.02, .07), (-.02, .07), (-.045, .05), (-.045, 0)], w=w, plane='v', base=d, caps=True, **k)
    for t in np.radians([14, 31, 48, 66, 82]):
        e = (cx + (R - .05) * math.cos(t), cy + (R - .05) * .86 * math.sin(t))
        stab(g, w, (cx + .14 * math.cos(t), cy + .14 * math.sin(t)), e, .042, .05, d, M, **k)
    for t0, t1 in ((14, 31), (31, 48), (48, 66), (66, 82)):  # kleine Bögen zwischen den Strahlen
        t = np.radians(np.linspace(t0, t1, 7))
        q = .74 + .13 * np.sin(np.linspace(0, math.pi, 7))
        g.sweep(M, [(cx + R * a * math.cos(b), cy + R * .86 * a * math.sin(b)) for a, b in zip(q, t)][::-1], [(.018, 0), (.018, .04), (-.018, .04), (-.018, 0)], w=w, plane='v', base=d, caps=True, **k)
    for cx2, cy2, a0, a1, L in ((o.b - .16, 3.52, 185, 265, .34), (o.c - .05, 1.58, 200, 340, .42)):
        for t in np.radians(np.linspace(a0, a1, 7)):
            stab(g, w, (cx2, cy2), (cx2 + L * math.cos(t), cy2 + L * math.sin(t)), .030, .035, d, M, **k)
    g.box(w, o.b - .30, o.b - .22, 1.35, 1.52, d, d + .05, 'Eisen', **N0)
    return o


def portalbogen(g, w):
    """geborgener hölzerner Portalbogen, der als Rahmen um ein vergittertes Fenster an der Wand steht"""
    a, b, y1, d = 20.70, 24.04, 3.15, .11
    o = Op(22.35, 2.50, FUSS, 1.63, 'arch')
    M = 'TuerDunkel'
    g.panel(w, a, b, FUSS, y1, [o], d=d, mat=M, age=.35, ash=0)
    wangen(g, w, a, b, FUSS, y1, 0, d, M, faces='lrt', age=.4, ash=0)
    g.sweep(M, o.contour(), [(0, d), (0, 0)], w=w, plane='v', age=.5, ash=0)
    wand1(g, w, a + .1, b - .1, FUSS, 2.95, [(Loch(22.27, .95, .95, 2.50), dict(gitter=(5, 7)))], 'PutzWeiss', .45, d=.012)      # heller Putz im Bogen
    if lmlib.GROB:
        return
    k = dict(age=.12, ash=0)
    for e, t in ((.16, .05), (.05, .035)):                    # gekehlte Bogenleisten
        c = [(o.c + (1.25 + e) * p[0], 1.63 + (1.25 + e) * p[1]) for p in [(-math.cos(q), math.sin(q)) for q in np.linspace(0, math.pi, 25)]]
        g.sweep(M, [(c[0][0], .2)] + c + [(c[-1][0], .2)], [(.035, 0), (.035, t * .6), (.012, t), (-.012, t), (-.035, t * .6), (-.035, 0)], w=w, plane='v', base=d, caps=True, **k)
    for q in (-1, 1):                                         # Zwickel: Brettfugen und Strahlen, außen geschnitzte Pfosten
        x = o.c + q * 1.02
        for t in np.radians([38, 52, 66]):
            e = (o.c + q * 1.44 * math.cos(t), 1.63 + 1.44 * math.sin(t))
            l = min((1.44 - abs(e[0] - o.c)) / max(.2, math.cos(t)), (3.02 - e[1]) / math.sin(t))
            if l > .1:
                stab(g, w, e, (e[0] + q * l * math.cos(t), e[1] + l * math.sin(t)), .03, .03, d, M, **k)
        s = a + .13 if q < 0 else b - .13
        g.box(w, s - .13, s + .13, .10, 3.02, d, d + .06, M, faces='flrtb', c=.02, age=.4, ash=0)
        for y in np.arange(.45, 2.9, .42):                    # gedrehte Glieder
            g.lathe(M, (s, d + .05), [(.07, y), (.12, y + .05), (.135, y + .13), (.12, y + .21), (.075, y + .27), (.10, y + .30), (.075, y + .33)], 10, w=w, age=.3, ash=0)
    g.box(w, a - .02, b + .02, 3.02, 3.18, 0, d + .10, M, faces='flrtb', c=.015, age=.3, ash=0)


def langbau(g):
    w = OST
    tor = Op(29.30, 2.06, .12, 3.69)
    wandstueck(g, 11.30, 31.62, [(14.2, 15.0), (30.21, 30.96)], [(17.26, 18.05, 18.5, 19.3), (21.65, 22.42, 22.92, 23.70), (26.80, 27.60, 28.07, 28.86)],
               [(17.52, .74, 1.10, 2.33, {}), (13.4, .74, 1.10, 2.33, {}), (26.82, .73, 1.10, 2.33, {}), (30.95, .57, 1.10, 2.33, {})], offen=[tor, Loch(22.27, .97, .94, 2.51)])
    holztor(g, w)
    portalbogen(g, w)
    vordach(g, w, 20.42, 24.30, 3.72, 3.27, .78, 3)
    vordach(g, w, 27.62, 30.35, 4.29, 3.87, .60, 4)
    wandstueck(g, 36.40, 60.30, [(40.75, 41.45), (51.70, 52.50)], [(46.35, 47.15, 47.60, 48.39), (56.32, 57.08, 57.63, 58.46)],
               [(39.6, .74, 1.10, 2.33, {}), (43.7, .74, 1.10, 2.33, {}), (50.6, .74, 1.10, 2.33, {}), (54.6, .74, 1.10, 2.33, {})])
    wand1(g, w, 64.60, -N0Z, FUSS, TR + .1, [(Loch(67.0, .80, *OBEN), {})])
    wand1(g, w, 0, 6.5, 3.8, TR + .1, [], OCKER, .30)
    for s0, s1 in ((.0, 6.5), (11.35, 31.6), (36.4, 60.25), (64.65, -N0Z + .25)):
        traufe(g, w, s0, s1)
    for s in (20.33, 31.38, 49.55, 59.95):
        fallrohr(g, w, s, 7.76)
    eckquader(g, w, -N0Z, NORD, -E0, .15, TR, 41)


def mittelturm(g):
    T = T_M
    a, b = T.w[1].ort(7.15, -32.04), T.w[1].ort(7.74, -32.63)
    c = (a + b) / 2
    turm(g, T, {0: [(Loch(4.845 - T.x, .85, (4.15, 3.87), (5.53, 5.25)), dict(gitter=(6, 9), r=.14))],
                1: [rund(g, T.w[1], T.w[1].ort(7.42, -32.31), 9.70, .205, .34), (Loch(c, b - a, (7.44, 7.22), (8.83, 8.57)), dict(r=.12)),
                    (Loch(c, b - a, (3.25, 3.00), (4.64, 4.41)), dict(gitter=(6, 9), r=.12))],
                2: [(Loch(T.z + 34.085, .77, 8.70, 10.05), dict(r=.13)), (Loch(T.z + 34.085, .60, 1.15, 2.30), dict(r=.13, gitter=(4, 6)))]}, 11)


def nordturm(g):
    T = T_N
    a, b = T.w[1].ort(7.18, -60.51), T.w[1].ort(7.75, -61.08)
    c = (a + b) / 2
    turm(g, T, {0: [(Loch(5.865 - T.x, .83, 11.20, 12.50), dict(r=.16))],
                1: [rund(g, T.w[1], T.w[1].ort(7.44, -60.77), 9.77, .235, .40), (Loch(c, b - a, (5.97, 6.26), (7.35, 7.61)), dict(r=.12)),
                    (Loch(c, b - a, (1.95, 2.22), (3.35, 3.60)), dict(r=.12, gitter=(6, 9)))],
                2: [(Loch(T.z + 62.64, .68, 11.20, 12.55), dict(r=.12)), (Loch(T.z + 62.64, .68, 8.50, 9.90), dict(r=.12))]}, 23)
    w = Flucht((E0, T.z + T.h), (T.x + T.u, T.z + T.h), E0)  # zugesetzter Rundbogen am Fuß, steigt aus der Ecke zum Langbau auf
    r, x, y = .80, 4.93, 5.27
    t = np.linspace(math.radians(168), 0, 15)
    P = [(x + r * math.cos(q), y + r * math.sin(q)) for q in t] + [(x + r, .2)]
    g.sweep(WEISS, P, [(.08, 0), (.08, .02), (.065, .03), (-.065, .03), (-.08, .02), (-.08, 0)], w=w, plane='v', age=.2, ash=0)


def anbau(g):
    """flacher Bau in der Nordostecke, im Orthofoto grau gedeckt"""
    x1, z0, z1, h = 9.03, -63.26, N0Z, 3.30
    S_, O_, N_ = Flucht((7.0, z0), (x1, z0), 7.0), Flucht((x1, z0), (x1, z1), -z0), Flucht((x1, z1), (E0, z1), -x1)
    wand1(g, S_, 7.0, x1, FUSS, h, [], 'PutzCreme', .3)
    wand1(g, O_, -z0, -z1, FUSS, h, [(Loch(65.0, .9, 1.1, 2.3), dict(r=.0)), (Loch(67.4, .9, 1.1, 2.3), dict(r=.0))], 'PutzCreme', .3)
    wand1(g, N_, -x1, -E0, FUSS, h, [], 'PutzCreme', .35)
    P = [(7.0, z0), (x1, z0), (x1, z1), (E0, z1)]
    g.sweep('ZinkDach', P, [(.0, h - .02), (.10, h - .02), (.12, h), (.12, h + .16), (.09, h + .18), (-.10, h + .16)], age=.3, ash=0)
    g.poly('BlechDunkel', [(x, h + .15, z) for x, z in [(E0, z0 - 1.6), (7.0, z0), (x1, z0), (x1, z1), (E0, z1)]], n=(0, 1, 0), age=.4, ash=0)


def bau():
    g = Geo()
    langbau(g)
    mittelturm(g)
    nordturm(g)
    anbau(g)
    return g


ANSICHTEN = {'hof': ansicht((16.5, 1.7, -19.0), (5.0, 6.5, -36.0), 55), 'tor': ansicht((9.5, 1.7, -24.5), (4.1, 2.2, -27.5), 60), 'haube': ansicht((16, 12, -26), (5.6, 14, -34), 45)}
