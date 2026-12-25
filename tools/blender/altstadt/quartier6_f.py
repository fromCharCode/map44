"""Rosmaringasse: grauer Neubau mit Rautendach und Loggien, rosa Haus mit schräger Traufe, dazu Höfe und Zwischenbauten im Blockinneren.

Grundriss LoD2, Achsen und Höhen aus entzerrten Schrägfotos von Nord, West und Süd, Dächer und Hofbauten nach Oberflächenmodell und Luftbild.
"""
from vilib import *
from vilib import _r

OX, OZ, OY = 645.0, -85.0, 0.0
INFO = {"file": "quartier6_f.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Rosmaringasse und Blockinneres: Grundriss LoD2, Gliederung aus entzerrten Schrägfotos, Dächer und Hofbauten nach Oberflächenmodell und Luftbild."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
GR, RS, ST, WS, FH, DA = 'PutzFlieder', 'PutzRosa', 'GranitDunkel', 'PutzWeiss', 'RahmenGrau', 'BiberBraun'
WN, WW_, WSU = Wand([E_(R2), E_(NW)]), Wand([E_(NW), E_(XW)]), Wand([E_(XW), E_(IW)])
RO = Wand([E_(IW), E_(punkt(IW, SW, 10.0))])
ECK = Wand([E_(R2), E_(NW), E_(XW), E_(IW)])
OG = ((5.0, 7.55), (8.55, 10.95), (11.8, 14.25), (15.15, 17.60))
PN_ = Profil((-.16, 18.72), (3.75, 24.85))
SK = 7.6                                                           # Westseite: Beginn der Dachterrasse an der Südwestecke


def stabgitter(g, w, s, br, y0, h, d, seed, mat='Eisen'):
    """französischer Balkon aus unregelmäßig geneigten Stäben zwischen zwei Holmen"""
    for y in (y0 + .05, y0 + h):
        g.box(w, s - br / 2, s + br / 2, y - .018, y + .018, d - .018, d + .018, mat, faces='flrtb', **N0)
    if lmlib.FLACH:
        return
    r = np.random.default_rng(seed)
    n = int(br / .105)
    vor, g.grp = g.grp, g.grp if lmlib.GROB else 'nah'
    for i in range(n + 1):
        x = s - br / 2 + br * i / n
        a, e = np.clip(x + r.uniform(-.09, .09, 2), s - br / 2 + .01, s + br / 2 - .01)
        g.tube(mat, [_r(w, float(a), y0 + .05, d), _r(w, float(e), y0 + h, d)], .009, 4, **N0)
    g.grp = vor


def achse(g, w, s, br, y0, y1, seed, mat, rahm=None, cols=2):
    """bodentiefes Fenster mit Gitter davor"""
    o = Op(s, br, y0, y1)
    g.raum = 3
    g.fenster(w, o, .24, frame=None, mat=mat, cols=cols, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
    g.raum = 0
    stabgitter(g, w, s, br + .10, y0, .98, .06, seed)
    if rahm:
        for a, e, u, v in ((s - br / 2 - .12, s - br / 2, y0, y1 + .12), (s + br / 2, s + br / 2 + .12, y0, y1 + .12), (s - br / 2, s + br / 2, y1, y1 + .12)):
            flaeche(g, w, a, e, u, v, 0, .015, KP, 'flrtb', rahm)
    return o


def loggia(g, w, s, br, y0, y1, seed, mat):
    o = Op(s, br, y0, y1)
    g.raum = 3
    g.fenster(w, o, 1.35, frame=None, mat=mat, cols=3, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
    g.raum = 0
    stabgitter(g, w, s, br - .02, y0 + .02, 1.0, -.10, seed)
    return o


def laeden(g, w, L, mat, y1=3.70, tueren=(), ys=.30):
    """rechteckige Schaufenster im dunklen Steinsockel"""
    ops = []
    for i, (a, e) in enumerate(L):
        s, b = (a + e) / 2, e - a
        n = max(1, round(b / 1.05))
        g.raum = 4
        for k in range(n):
            u = ys if i in tueren and k == n // 2 else ys + .16
            g.fenster(w, Op(a + b * (k + .5) / n, b / n, u, y1), .42, frame=None, mat=FH, cols=1, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=FH, sill=False, **N0)
        g.raum = 0
        o = Op(s, b, -.4, y1)
        g.fenster(w, o, .46, frame=None, mat=mat, glas=None, sill=False, **KP)
        g.rect(w, a, e, .06, ys + .18, -.40, FH, **N0)
        g.box(w, a, e, -.5, ys, -.46, .02, 'GranitDunkel', faces='ft', **N0)
        ops.append(o)
    return ops


def neubau(g):
    """dunkles Steinerdgeschoss, vier Putzgeschosse, Dach in braunroten Rauten"""
    XN = [1.55, 3.20, 4.95, 6.65, 8.40, 10.15]
    XW_ = [2.10, 3.95, 5.80, 7.65, 9.50, 11.40]
    XS = [1.75, 3.55, 5.35, 7.10, 8.90, 10.65, 12.45]
    for w, X, k, lg, yt in ((WN, XN, 100, (1,), 18.4), (WW_, XW_, 200, (4, 5), 18.4), (WSU, XS, 300, (), 18.4)):
        ops = []
        for f, (y0, y1) in enumerate(OG):
            for i, s in enumerate(X):
                if i in lg:
                    ops.append(loggia(g, w, s, 1.45, y0, y1, k + 10 * f + i, GR))
                else:
                    ops.append(achse(g, w, s, .75 if w is WN and i == 3 else 1.0, y0, y1, k + 10 * f + i, GR, cols=1 if w is WN and i == 3 else 2))
        lochwand(g, w, 0, w.L, 4.70, yt, ops, mat=GR, **KW)
        L = {100: ((1.1, 3.9), (4.5, 7.4), (8.05, 11.0)), 200: ((1.0, 3.9), (4.6, 7.5), (8.4, 11.9)), 300: ((1.0, 4.2), (4.9, 7.8), (9.0, 11.4), (12.1, 13.6))}[k]
        lad = laeden(g, w, L, ST, tueren=(1,), ys={100: .30, 200: .40, 300: .54}[k])
        lochwand(g, w, 0, w.L, -.8, 4.70, lad, mat=ST, **KW)
    zugleiste(g, ST, ECK, 0, ECK.L, 0, [(0, 4.62), (.05, 4.63), (.05, 4.74), (0, 4.76)], True, **KG)
    c = [float(v) for v in ECK.c]
    # Traufe Nord und West, Südwestecke mit aufgehender Wand und Dachterrasse
    zugleiste(g, GR, ECK, 0, c[1] + SK, 0, [(0, 18.36), (.10, 18.40), (.12, 18.56), (0, 18.60)], True, **KG)
    zugleiste(g, 'Zink', ECK, 0, c[1] + SK, 0, [(.13, 18.50), (.22, 18.54), (.27, 18.64), (.25, 18.74), (.18, 18.70), (.14, 18.62), (0, 18.62)], True, **N0)
    sa = Wand([E_(punkt(NW, XW, SK)), E_(XW), E_(IW)])
    w = Wand([sa.xz(0), sa.xz(sa.c[1])])
    ops = [achse(g, w, s - SK, 1.0, 19.0, 20.85, 400 + i, GR) for i, s in enumerate(XW_[4:])]
    lochwand(g, w, 0, w.L, 18.4, 22.1, ops, mat=GR, **KW)
    ops = [achse(g, WSU, s, 1.0, 19.0, 20.85, 410 + i, GR) for i, s in enumerate(XS)]
    lochwand(g, WSU, 0, 8.0, 18.4, 22.1, [o for o in ops if o.c < 8], mat=GR, **KW)
    lochwand(g, WSU, 8.0, WSU.L, 18.4, 24.4, [o for o in ops if o.c > 8], mat=GR, **KW)
    gurt(g, sa, 0, sa.L, 18.46, 0, GR, .12, .05)
    zugleiste(g, 'Zink', sa, 0, float(sa.c[1]) + 8.0, 0, [(.05, 22.04), (.06, 22.14), (-.28, 22.16), (-.28, 21.4)], True, **N0)
    zugleiste(g, 'Zink', WSU, 8.0, WSU.L, 0, [(.05, 24.34), (.06, 24.44), (-.28, 24.46), (-.28, 24.3)], True, **N0)
    T = lambda s, t: innen(WSU, s, t)
    a0, a1 = innen(WW_, SK, 0), innen(WW_, SK, 7.4)
    deck(g, 'Dachbahn', [E_(XW), T(8.0, 0), a1, a0], 21.4, age=.3, ash=0)
    # Wände der Terrasse: gegen das hohe Flachdach und gegen das Rautendach
    q = Wand([T(8.0, 0), a1])
    r = Wand([a1, a0])
    for v, n in ((q, 2), (r, 2)):
        ops = [achse(g, v, v.L * (i + .5) / n, 1.5, 21.5, 23.6, 420 + i, WS) for i in range(n)] if v is q else []
        lochwand(g, v, 0, v.L, 21.2, 24.45, ops, mat=WS, **KW)
    zugleiste(g, 'Zink', q, 0, q.L, 0, [(.05, 24.34), (.06, 24.46), (-.25, 24.48), (-.25, 24.3)], True, **N0)
    # Dach
    vn, vw = WN, WW_
    dach(g, vn, 0, vn.L, PN_, DA, rechts=lambda t: schnitt_s(vn, vw, t))
    dach(g, vw, 0, SK, PN_, DA, links=lambda t: schnitt_s(vw, vn, t))
    first(g, _r(vn, schnitt_s(vn, vw, -.16), 18.78, .16), _r(vn, schnitt_s(vn, vw, 3.75), 24.90, -3.75), DA)
    g.poly(DA, [_r(vw, SK, y, -t) for t, y in ((0, 18.4), (0, 18.95), (3.75, 24.85), (3.75, 18.4))], n=(vw.t[0][0], 0, vw.t[0][1]), **KW)
    o0, o1, o2 = innen(vn, 0, 3.75), treff(vn, 3.75, vw, 3.75), innen(vw, SK, 3.75)
    deck(g, 'Dachbahn', [o0, o1, o2, a1, T(8.0, 0), E_(IW), E_((638.9, -90.0))], 24.32, age=.3, ash=0)
    g.sweep('Zink', [o0, o1, o2], [(.08, 24.78), (.10, 24.92), (-.12, 24.94), (-.12, 24.3)], caps=True, **N0)
    for s in (4.95, 6.65, 8.40, 10.15):
        kastengaube(g, vn, s, .86, 1.55, 19.20, PN_, 'BlechBraun', FH, .12, .12)
    for s in (2.10, 3.95, 5.80):
        kastengaube(g, vw, s, .86, 1.55, 19.20, PN_, 'BlechBraun', FH, .12, .12)
    rohr(g, WSU, 8.2, .5, 18.2, .10, .05)
    rohr(g, WN, .12, .5, 18.0, .10, .05)
    kasten(g, [E_(R2), E_(NW), E_(XW), E_(IW)], -.4, 21.4)


def rosa(g):
    """rosa Haus: bodentiefe Fenster, Traufe steigt nach Norden an"""
    w = RO
    X = [1.20, 3.06, 4.95, 6.80, 8.65]
    ops = [achse(g, w, s, 1.15, y0, y1, 500 + 10 * f + i, RS, WS) for f, (y0, y1) in enumerate(((5.0, 7.4), (8.4, 10.7), (11.6, 13.9), (15.0, 17.2))) for i, s in enumerate(X)]
    lochwand(g, w, 0, w.L, 4.60, 18.60, ops, mat=RS, **KW)
    top = [achse(g, w, s, 1.15, 18.95, 21.0, 560 + i, RS, WS) for i, s in enumerate(X[:3])]
    yt = lambda s: 24.3 if s <= 2 else 24.3 - (s - 2) * 5.7 / 8
    lochwand(g, w, 0, 5.75, 18.60, 21.16, top, mat=RS, **KW)
    N = (w.n[0][0], 0, w.n[0][1])
    g.poly(RS, [_r(w, s, y, 0) for s, y in ((0, 21.16), (2.0, 21.16), (2.0, 24.3), (0, 24.3))], n=N, **KW)
    g.poly(RS, [_r(w, s, y, 0) for s, y in ((2.0, 21.16), (5.75, 21.16), (5.75, yt(5.75)), (2.0, 24.3))], n=N, **KW)
    g.poly(RS, [_r(w, s, y, 0) for s, y in ((5.75, 18.60), (w.L, 18.60), (5.75, yt(5.75)))], n=N, **KW)
    gurt(g, w, 0, w.L, 18.50, 0, WS, .20, .07)
    g.sweep('Zink', [(-.02, 24.3), (2.0, 24.3), (w.L, 18.62)], [(-.04, 0), (-.04, .10), (.10, .16), (.14, .10), (.14, 0)], w=w, plane='v', caps=True, **N0)
    lad = laeden(g, w, ((.55, 3.55), (4.05, 6.40), (6.95, 9.60)), RS, 3.75, (1,), .46)
    lochwand(g, w, 0, w.L, -.8, 4.62, lad, mat=RS, **KW)
    sockel(g, w, 0, w.L, lad, y=.80, rand=0)
    gurt(g, w, 0, w.L, 4.62, 0, WS, .16, .06)
    # schräge Dachfläche als Dreieck, dahinter das Flachdach des Westflügels
    A, B, C = _r(w, w.L, 18.66, 0), _r(w, 2.0, 24.34, 0), _r(w, w.L, 24.34, -2.05)
    poly(g, 'BiberGrau', [A, B, C])
    F = [innen(w, 0, 0), innen(w, 2.0, 0), innen(w, w.L, 2.05), innen(w, w.L, 5.6), E_((645.0, -84.6)), E_((644.2, -93.2)), E_((638.9, -90.0))]
    deck(g, 'Dachbahn', F, 24.32, age=.3, ash=0)
    # Nordwand des Westflügels über dem Regimentshaus, Hofseite mit zurückgestuftem Obergeschoss
    h = Wand([innen(w, w.L, 5.6), E_((645.0, -84.6)), E_((644.2, -93.2)), E_((638.9, -90.0))])
    for i in range(3):
        v = Wand([h.xz(h.c[i]), h.xz(h.c[i + 1])])
        ops = [achse(g, v, v.L * (k + .5) / 3, 1.3, 19.4, 21.6, 600 + 10 * i + k, WS) for k in range(3)] if i < 2 else []
        lochwand(g, v, 0, v.L, 17.0, 24.6, ops, mat=WS, **KW)
    zugleiste(g, 'Zink', h, 0, h.L, 0, [(.05, 24.5), (.06, 24.64), (-.22, 24.66), (-.22, 24.32)], True, **N0)
    P = [innen(w, w.L, 5.6), innen(w, w.L, 8.6), E_((648.4, -85.4)), E_((645.0, -84.6))]
    deck(g, 'Dachbahn', P, 18.55, age=.3, ash=0)
    hofwand(g, [P[1], P[2]], .1, 18.95, [(1.3, 3.2), (5.0, 7.0), (8.4, 10.4), (11.6, 13.6), (15.0, 16.9)], WS, 2.7, 1.2)
    zugleiste(g, 'Zink', Wand([P[1], P[2]]), 0, math.dist(P[1], P[2]), 0, [(.05, 18.86), (.06, 18.97), (-.2, 18.98), (-.2, 18.55)], True, **N0)
    kasten(g, [w.xz(0), w.xz(w.L), P[1], P[2]], -.4, 21.0)


def hoefe(g):
    """Zwischenbauten im Blockinneren, von der Frauenkirche aus zu sehen"""
    for ecken, y, wand, dach_ in (
            (((656.8, -86.9), (663.6, -87.6), (664.6, -76.7), (656.9, -76.4)), 12.2, WS, 'Dachbahn'),
            (((656.9, -76.4), (659.3, -76.4), (661.7, -63.4), (659.2, -62.6), (658.9, -72.4), (656.9, -72.6)), 12.2, WS, 'Dachbahn'),
            (((648.4, -79.0), (656.8, -78.8), (656.8, -72.8), (649.0, -72.6)), 8.2, WS, 'Dachbahn'),
            (((649.2, -72.6), (651.9, -72.4), (652.2, -65.4), (649.6, -65.2)), 7.8, WS, 'Zink'),
            (((669.5, -78.6), (674.4, -79.0), (676.0, -74.6), (669.8, -74.2)), 11.1, WS, 'Dachbahn'),
            (((655.6, -92.6), (659.5, -92.2), (659.6, -87.3), (655.9, -86.9)), 19.3, WS, 'Dachbahn'),
            (((659.5, -94.0), (668.5, -91.6), (666.2, -88.4), (659.6, -88.5)), 24.1, WS, 'Dachbahn')):
        block(g, [E_(p) for p in ecken], .1, y, wand, dach_, .22)
        kasten(g, [E_(p) for p in ecken], -.4, y)
    # Querflügel hinter dem Dinglingerhaus mit Lichtschacht und begrünter Terrasse
    P = [E_(p) for p in ((659.4, -76.3), (669.6, -76.6), (671.0, -63.6), (661.8, -63.2))]
    P = P if flaeche2(P) < 0 else P[::-1]
    for i in range(4):
        v = Wand([P[i], P[(i + 1) % 4]])
        ops = []
        n = max(2, int(v.L / 2.6))
        for y0, y1 in ((12.9, 14.9), (16.2, 18.0)):
            ops += [achse(g, v, v.L * (k + .5) / n, 1.2, y0, y1, 700 + 20 * i + k, WS) for k in range(n)]
        lochwand(g, v, 0, v.L, .1, 19.9, ops, mat=WS, **KW)
    L = [E_(p) for p in ((666.0, -72.4), (668.1, -72.2), (668.5, -65.4), (666.4, -65.2))]
    deck(g, 'Dachbahn', P, 19.5, [L], age=.3, ash=0)
    L = L if flaeche2(L) < 0 else L[::-1]
    g.sweep('Zink', P, [(.05, 19.8), (.06, 19.93), (-.2, 19.94), (-.2, 19.5)], closed=True, **N0)
    r = L[::-1]
    for i in range(4):
        v = Wand([r[i], r[(i + 1) % 4]])
        g.rect(v, 0, v.L, .4, 19.6, 0, WS, **KW)
    g.poly('Dachbahn', [(x, .5, z) for x, z in L], n=(0, 1, 0), **N0)
    g.sweep('Zink', L, [(-.02, 19.5), (.16, 19.5), (.16, 19.72), (-.02, 19.72)], closed=True, **N0)
    kasten(g, P, -.4, 19.5)


def bau():
    g = Geo()
    neubau(g)
    rosa(g)
    hoefe(g)
    return g


def strahler():
    return []
