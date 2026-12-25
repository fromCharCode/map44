"""Löwenhof, Schössergasse 18: weißer Flügel mit Volutengiebel, Nordseite zum Stallhof, Loggienfront zum Garten.

Umriss LoD2, Nordfront aus einer Frontalaufnahme, Westfront und Gartenseite aus Schrägaufnahmen, Dach nach dem Oberflächenmodell.
"""
from lolib import *
from lolib import _r

OX, OZ, OY = 597.0, -188.0, 0.0
INFO = {"file": "loewen_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Löwenhof Nordflügel: Umriss LoD2, Fronten aus Fotos, Dach nach dem Oberflächenmodell, Loggienfront sinngemäß fortgesetzt."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
QN, QW, QS = Wand([E_(LN), E_(LW)]), Wand([E_(LW), E_(LS)]), Wand([E_(LS), E_(L1)])
HO, M = 'FensterBraun', 'BiberBraun'
YT, YF, TF = YL, 18.35, 4.3
SM = lauf(NN, K0)                                                  # östlich davon läuft das Dach flach in den Hof aus


def kranz(g, w, s0, s1, ende=True):
    zugleiste(g, RA, w, s0, s1, 0, [(0, 12.06), (.05, 12.08), (.06, 12.22), (.11, 12.26), (.13, 12.36), (.26, 12.46), (.40, 12.54), (.43, 12.66), (.43, 12.74), (0, 12.78)], ende, **KG)


def fronten(g):
    ops = []
    for u, o in ((7.43, 8.95), (10.49, 11.76)):
        for s in (2.40, 7.02, 9.25, 18.40, 20.70):
            ops += gewaende(g, QN, s, 1.03, u, o, 0, HO, (2, 2))
        ops += gewaende(g, QN, 14.52, 1.03, u, o, 0, HO, (2, 2), doppel=1.36)
    lochwand(g, QN, 0, QN.L, -.9, 12.7, ops, mat=WS, **KW)
    ops = []
    for u, o in ((3.95, 5.62), (7.35, 8.95), (10.49, 11.76)):
        for s in (2.0, 4.15, 6.25):
            ops += gewaende(g, QW, s, .90, u, o, 0, HO, (2, 2))
        ops += gewaende(g, QS, 1.85, .96, u, o, 0, HO, (2, 2))
    for w, X in ((QW, (2.0, 6.25)), (QS, (1.85,))):
        for s in X:                                                # Rollläden im Erdgeschoss geschlossen
            q = Op(s, .92, .50, 2.05)
            g.fenster(w, q, .10, frame=None, mat=RA, glas=None, sill=False, **KP)
            for i in range(1 if lmlib.GROB else 14):
                h = 1.55 / (1 if lmlib.GROB else 14)
                g.poly('PutzKur', [_r(w, q.a, .5 + h * i, -.075), _r(w, q.b, .5 + h * i, -.075), _r(w, q.b, .5 + h * (i + 1), -.09), _r(w, q.a, .5 + h * (i + 1), -.09)], n=vorn_(w, s), **KT)
            for x0, x1, u, o in ((q.a - .19, q.a, .31, 2.24), (q.b, q.b + .19, .31, 2.24), (q.a, q.b, 2.05, 2.24), (q.a, q.b, .31, .50)):
                flaeche(g, w, x0, x1, u, o, 0, .03, KP, 'flrtb', RA)
            g.box(w, q.a - .08, q.b + .08, .47, .52, -.05, .10, 'Zink', faces='flrtb', **N0)
            ops.append(q)
    # Haustür mit Rundbogen, vier Stufen und Handläufen
    s, y0 = 4.15, .12
    o = Op(s, 1.06, y0 - .7, 1.72, 'arch', .53)
    g.fenster(QW, o, .30, frame=None, mat=RA, glas=None, sill=False, **KP)
    S = np.linspace(o.a, o.b, 13)
    B = [(o.a, y0)] + [(float(x), float(y)) for x, y in zip(S, o.hi(S))] + [(o.b, y0)]
    g.poly('TuerHolz', [_r(QW, x, y, -.24) for x, y in B], n=vorn_(QW, s), **KP)
    if not lmlib.GROB:
        for q in (-1, 1):
            for u, v in ((.18, .62), (.78, 1.42), (1.52, 1.86)):
                spiegelrahmen(g, QW, s + q * .26, .36, y0 + u, y0 + v, 'TuerHolz', .035, -.24)
        g.box(QW, s - .02, s + .02, y0, 2.22, -.24, -.21, 'TuerHolz', faces='flr', **KP)
        g.tube('Messing', [_r(QW, s + .07, 1.05, -.18), _r(QW, s + .07, 1.25, -.18)], .014, 5, **N0)
    g.sweep(RA, B, [(.24, 0), (.24, .06), (.03, .06), (0, .03), (0, -.04)], w=QW, plane='v', caps=False, **KG)
    for q in (-1, 1):
        g.box(QW, *sorted((s + q * .51, s + q * .83)), 1.64, 1.78, 0, .10, RA, faces='flrtb', **KG)
        g.box(QW, *sorted((s + q * .51, s + q * .83)), -.8, .34, 0, .10, RA, faces='flrt', **KG)
    g.poly(RA, [_r(QW, s + x, y, .11) for x, y in ((-.09, 2.20), (.09, 2.20), (.14, 2.58), (-.14, 2.58))], n=vorn_(QW, s), **KG)
    for i in range(4):
        a, d = .95 + .22 * i, .36 + .30 * i
        g.box(QW, s - a, s + a, -1.0, y0 - .16 * i, 0, d, 'SteinHell', faces='flrt', **KG)
    for q in (-1, 1):
        g.tube('Eisen', [_r(QW, s + q * 1.0, .95, .02), _r(QW, s + q * 1.0, .95, .12), _r(QW, s + q * 1.45, .28, .85), _r(QW, s + q * 1.45, .20, .85)], .018, 5, **N0)
    lochwand(g, QW, 0, QW.L, -1.1, 12.7, [x for x in ops if x.c != 1.85] + [o], mat=WS, **KW)
    lochwand(g, QS, 0, QS.L, -1.1, 12.7, [x for x in ops if x.c == 1.85], mat=WS, **KW)
    e = Wand([E_(LW), E_(LS), E_(L1)])
    zugleiste(g, RA, e, 0, e.L, 0, [(0, 2.94), (.03, 2.95), (.05, 3.03), (0, 3.06)], True, **KP)
    zugleiste(g, 'SteinHell', e, 0, e.L, 0, [(.05, -1.0), (.05, .12), (0, .17)], True, **KG)
    e = Wand([E_(LN), E_(LW), E_(LS), E_(L1)])
    kranz(g, e, 0, e.L)
    # Rinnen an den Traufen, Ziegelstreifen auf dem Kranzgesims der Giebelseite
    for w in (QN, QS):
        zugleiste(g, 'Zink', w, 0 if w is QN else -.35, w.L + (.35 if w is QN else 0), 0, [(.40, 12.74), (.50, 12.72), (.56, 12.78), (.57, 12.87), (.54, 12.87), (.49, 12.79), (.40, 12.80)], True, **N0)
    poly(g, M, [_r(QW, -.45, 12.76, .47), _r(QW, QW.L + .45, 12.76, .47), _r(QW, QW.L + .45, 13.0, 0), _r(QW, -.45, 13.0, 0)], age=.1, ash=0)
    rohr(g, QN, .12, 5.0, 12.4, .09, .055)
    rohr(g, QW, .16, -.6, 12.4, .09, .055)
    rohr(g, QS, 3.45, -.5, 12.4, .09, .055)


def giebel(g):
    """Volutengiebel: Attika, Mittelteil mit zwei Fenstern, seitliche Voluten, Dreiecksgiebel; .45 m dick"""
    w, c = QW, QW.L / 2
    v = vorn_(w, c)
    r = (-v[0], 0, -v[2])
    D_ = .45
    def wand(P, d=0.0):
        g.poly(WS, [_r(w, s, y, d) for s, y in P], n=v, **KW)
    def rueck(P):
        g.poly(WS, [_r(w, s, y, -D_) for s, y in P], n=r, **KW)
    # Attika mit Gesims
    lochwand(g, w, .5, w.L - .5, 12.9, 13.62, [], mat=WS, **KW)
    ring = lambda a, e: [(a, -D_), (a, 0), (e, 0), (e, -D_)]
    g.sweep(RA, ring(.5, w.L - .5), [(0, 13.38), (.04, 13.40), (.05, 13.50), (.14, 13.56), (.20, 13.64), (.22, 13.74), (.22, 13.80), (0, 13.84)], w=w, caps=False, **KG)
    for q, x in ((-1, .5), (1, w.L - .5)):
        g.poly(WS, [_r(w, x, 12.7, 0), _r(w, x, 13.6, 0), _r(w, x, 13.6, -D_ - .9), _r(w, x, 12.7, -D_ - .9)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    deck(g, RA, [w.xz(.5, 0), w.xz(w.L - .5, 0), w.xz(w.L - .5, -D_ - .5), w.xz(.5, -D_ - .5)], 13.82, age=.4, ash=0)
    rueck([(.5, 12.7), (.5, 13.8), (w.L - .5, 13.8), (w.L - .5, 12.7)])
    # Mittelteil
    a, e = c - 2.12, c + 2.12
    ops = []
    for q in (-1, 1):
        ops += gewaende(g, w, c + q * .95, .74, 14.02, 15.30, 0, HO, (2, 2), fas=.17)
    lochwand(g, w, a, e, 13.82, 16.75, ops, mat=WS, **KW)
    rueck([(a, 13.8), (a, 16.75), (e, 16.75), (e, 13.8)])
    for q, x in ((-1, a), (1, e)):
        g.poly(WS, [_r(w, x, 13.8, 0), _r(w, x, 16.75, 0), _r(w, x, 16.75, -D_), _r(w, x, 13.8, -D_)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    g.sweep(RA, ring(a, e), [(0, 15.82), (.03, 15.84), (.04, 15.92), (.12, 15.98), (.16, 16.05), (.16, 16.10), (0, 16.14)], w=w, caps=False, **KG)
    g.sweep(RA, ring(a, e), [(0, 16.42), (.04, 16.44), (.06, 16.54), (.20, 16.62), (.34, 16.70), (.38, 16.80), (.38, 16.86), (0, 16.90)], w=w, caps=False, **KG)
    # Giebeldreieck
    b, yo = 2.50, 18.85
    wand([(c - b, 16.86), (c + b, 16.86), (c, yo - .1)], .02)
    rueck([(c - b, 16.8), (c + b, 16.8), (c, yo - .1)])
    g.sweep(RA, [(c - b - .02, 16.88), (c, yo), (c + b + .02, 16.88)], [(0, 0), (0, .38), (-.07, .38), (-.11, .30), (-.20, .24), (-.24, .10), (-.32, .06), (-.35, .02)], w=w, plane='v', caps=True, **KG)
    for q in (-1, 1):                                              # Blechdach des Giebels, läuft in das Ziegeldach
        poly(g, 'Zink', [_r(w, c + q * (b + .05), 16.92, .40), _r(w, c, yo + .03, .40), _r(w, c, yo + .03, -1.5), _r(w, c + q * (b + .05), 16.92, -.6)], **N0)
    # Voluten: untere und obere Schnecke, dazwischen die eingezogene Flanke
    for q in (-1, 1):
        x = lambda u: c + q * u
        K = [(2.12, 15.72), (2.34, 15.66), (2.44, 15.45), (2.46, 15.10), (2.52, 14.72), (2.68, 14.40), (2.90, 14.18), (3.12, 14.08), (3.12, 13.84), (2.12, 13.84)]
        g.poly(RA, [_r(w, x(u), y, -.06) for u, y in K], n=v, **KP)
        g.poly(RA, [_r(w, x(u), y, -.40) for u, y in K], n=r, **KP)
        for (u0, h0), (u1, h1) in zip(K[:7], K[1:8]):
            n = np.array([h0 - h1, u1 - u0])
            n = n / np.linalg.norm(n)
            g.poly('Zink', [_r(w, x(u0), h0, -.04), _r(w, x(u1), h1, -.04), _r(w, x(u1), h1, -.42), _r(w, x(u0), h0, -.42)], n=(w.t[0][0] * q * float(n[0]), float(n[1]), w.t[0][1] * q * float(n[0])), **N0)
        for u, y, R in ((3.36, 14.20, .37), (2.36, 15.62, .26)):
            g.scheibe(w, x(u), y, [(R, -.46), (R, .02), (R * .86, .04), (R * .80, -.02), (R * .52, -.02), (R * .46, .03), (R * .20, .03), (0, .05)], 9 if lmlib.GROB else 22, RA, **KT)
            g.poly(RA, [_r(w, x(u) + R * math.cos(i * .5236), y + R * math.sin(i * .5236), -.46) for i in range(12)], n=r, **KT)


def dach_(g):
    fuss, kopf = lauf(NN, GF), lauf(NN, R0)
    dach(g, QN, .0, QN.L - .4, PN, M, links=lambda t: fuss + (kopf - fuss) * (t + .5) / (TF + .5))
    # Gartenseite: im Westen bis zur Traufe, nach Osten verschwindet die Ziegelfläche unter dem flachen Hofdach
    b, tk = QN.L - .4, tiefe(NN, K0)
    R = Profil((TF, YF), (TF + (YF - YT) / SN, YT))
    dach(g, QN, SM, b, R, M)
    poly(g, M, [_r(QN, 4.0, YF, -TF), _r(QN, SM, YF, -TF), _r(QN, SM, K0[2], -tk)], age=.1, ash=0)
    first(g, _r(QN, kopf, YF + .02, -TF), _r(QN, b, YF + .02, -TF), M)
    a = _r(QN, fuss, YT + .04, .5)
    first(g, a, _r(QN, kopf, YF + .02, -TF), M)
    v = Wand([innen(QN, SM, R.T[-1]), innen(QN, SM, tk)])
    g.poly(WS, [_r(v, 0, YT - .1, 0), _r(v, 0, YT, 0), _r(v, v.L, K0[2], 0), _r(v, v.L, YT - .1, 0)], n=vorn_(v, 1), **KW)
    for s in (7.02, 9.25, 12.65, 14.85, 18.15, 20.40):
        schleppgaube(g, QN, s, -.42, 13.62, .74, 1.02, PN, .40, RA, HO, M)


def bau():
    g = Geo()
    fronten(g)
    giebel(g)
    dach_(g)
    kasten(g, [E_(LN), E_(LW), E_(LS), E_(L1), E_(L2), E_(L3), innen(QN, 2.0, 11.0)], -.9, 12.8)
    return g


def strahler():
    return []
