"""Sporergasse 9 (hellgelbes Barockhaus mit Walmdach) und der Neubau mit der geneigten Front zwischen ihm und dem Boseschen Haus.

Umriss LoD2, Achsen und Höhen aus drei eingemessenen Aufnahmen, Dächer nach dem Oberflächenmodell. Die Ladenfront des Neubaus ist sinngemäß,
die Tiefgaragenrampe hinter dem Gittertor bleibt weg, das Tor ist geschlossen dargestellt.
"""
from lolib import *
from lolib import _r

OX, OZ, OY = 613.0, -148.0, 0.0
INFO = {"file": "bose_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Sporergasse 9 und Neubau: Umriss LoD2, Achsen aus eingemessenen Fotos, Dächer nach dem Oberflächenmodell, Hofseiten vereinfacht."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
NB = Wand([E_(BN), E_(D)])
H4 = L6                                                            # Hofecke des gelben Hauses, dahinter beginnt der Löwenhof
QS, QO, QN, QH = Wand([E_(D), E_(E)]), Wand([E_(E), E_(F)]), Wand([E_(F), E_(H4)]), Wand([E_(H4), E_(D)])
GE, FE, RG = 'PutzGewand', 'PutzGelb', 'PutzKur'
YT, YF, TF = 12.30, 20.15, 6.2
PO, PS = Profil((-.5, YT), (TF, YF)), Profil((-.5, YT), (4.7, YF))
OGY = ((4.65, 6.45), (8.40, 10.20))
T0, T1, Y0, Y1 = 0.0, 1.55, 4.20, 10.95                            # geneigte Front: Tiefe und Höhe unten und oben
neig = lambda y: T0 + (T1 - T0) * (y - Y0) / (Y1 - Y0)
SR = 8.40                                                          # ab hier steht die Neubaufront senkrecht


# ---------------------------------------------------------------- Neubau
def kasten_fenster(g, w, a, e, u, o, t, tief=.30, glas=True, flach=False):
    """vorstehender Fensterkasten: Stirnrahmen t hinter der Straßenflucht, Wangen laufen in die geneigte Wand"""
    r = .24
    f = Op((a + e) / 2, e - a - 2 * r, u + r, o - r)
    lochwand(g, w, a, e, u, o, [f], d=-t, mat=RA, **KP)
    g.raum = 3
    if glas:
        g.fenster(w, f, tief, d=-t, frame=None, mat=RA, cols=1, rows=1, bar=.05, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', sill=False, **KP)
        g.box(w, f.c + .32, f.c + .39, f.y0, f.y1, -t - tief - .02, -t - tief + .05, 'RahmenGrau', faces='flr', **N0)
    else:                                                          # Loggia
        g.fenster(w, f, 1.7, d=-t, frame=None, mat=RA, cols=2, rows=1, bar=.06, rahmen=.08, glas='GlasHaus', holz='RahmenGrau', sill=False, **KP)
        g.rect(w, f.a, f.b, f.y0 + .05, f.y0 + .75, -t - .12, 'GlasMatt', **N0)
    g.raum = 0
    if flach:
        return
    ti = lambda y: max(neig(y), t)
    for q, x in ((-1, a), (1, e)):
        g.poly(RA, [_r(w, x, u, -t), _r(w, x, o, -t), _r(w, x, o, -ti(o)), _r(w, x, u, -ti(u))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    g.poly(RA, [_r(w, a, o, -t), _r(w, e, o, -t), _r(w, e, o, -ti(o)), _r(w, a, o, -ti(o))], n=(0, 1, 0), **KW)


def neubau(g):
    w, L = NB, NB.L
    fe = [(1.18, 4.06, 4.42, 6.66), (4.72, 7.67, 4.42, 6.66), (.95, 4.12, 8.24, 10.54), (4.69, 7.63, 8.24, 10.54)]
    # geneigte Fläche mit Aussparungen, durch Fugen in Tafeln geteilt
    X = sorted({0, SR} | {x for f in fe for x in f[:2]})
    Y = sorted({Y0, Y1} | {y for f in fe for y in f[2:]})
    n = np.array([w.n[0][0] * (Y1 - Y0), T1 - T0, w.n[0][1] * (Y1 - Y0)])
    n = tuple(float(v) for v in n / np.linalg.norm(n))
    for a, b in zip(X, X[1:]):
        for u, o in zip(Y, Y[1:]):
            m, k = (a + b) / 2, (u + o) / 2
            if not any(f[0] < m < f[1] and f[2] < k < f[3] for f in fe):
                g.poly(WS, [_r(w, a, u, -neig(u)), _r(w, b, u, -neig(u)), _r(w, b, o, -neig(o)), _r(w, a, o, -neig(o))], n=n, **KW)
    if not lmlib.GROB:                                             # Plattenfugen
        for y in (4.95, 5.70, 7.05, 7.62, 8.02, 9.40, 10.74):
            for a, b in ((0, .95), (4.12, 4.69), (7.67, SR)) if not 6.66 < y < 8.24 else ((0, SR),):
                g.poly('RahmenGrau', [_r(w, a, y, -neig(y) + .006), _r(w, b, y, -neig(y) + .006), _r(w, b, y + .018, -neig(y + .018) + .006), _r(w, a, y + .018, -neig(y + .018) + .006)], n=n, **N0)
        for x, y, z in ((2.6, 6.68, 7.05), (6.1, 6.68, 7.05), (1.7, 7.05, 7.62), (5.2, 7.05, 7.62), (3.4, 7.62, 8.02), (7.0, 7.62, 8.02)):
            g.poly('RahmenGrau', [_r(w, x, y, -neig(y) + .006), _r(w, x + .018, y, -neig(y) + .006), _r(w, x + .018, z, -neig(z) + .006), _r(w, x, z, -neig(z) + .006)], n=n, **N0)
    for a, e, u, o in fe:
        kasten_fenster(g, w, a, e, u, o, neig(u) - .03)
    # rechter Teil senkrecht, mit Loggia
    a, e = 8.50, 11.10
    lochwand(g, w, SR, L, Y0, 10.55, [Op((a + e) / 2, e - a, 4.42, 6.66), Op((a + e) / 2, e - a, 8.24, 10.54)], mat=WS, **KW)
    kasten_fenster(g, w, a, e, 4.42, 6.66, -.05, flach=True)
    kasten_fenster(g, w, a, e, 8.24, 10.54, -.05, glas=False, flach=True)
    v = vorn_(w, L / 2)
    g.poly(WS, [_r(w, e, 10.55, 0), _r(w, L, 10.55, 0), _r(w, L, 12.0, 0)], n=v, **KW)
    g.poly(WS, [_r(w, SR, Y0, 0), _r(w, SR, 10.55, 0), _r(w, SR, 10.55, -neig(10.55))], n=(-w.t[0][0], 0, -w.t[0][1]), **KW)
    # obere Schräge, Dachrand, Geländer, Flachdach
    yb, tb = 12.45, 3.0
    poly(g, 'Zink', [_r(w, 0, Y1, -T1), _r(w, SR, Y1, -T1), _r(w, SR, yb, -tb), _r(w, 0, yb, -tb)], age=.25, ash=0)
    poly(g, 'Zink', [_r(w, SR, 10.55, 0), _r(w, e, 10.55, 0), _r(w, e, yb, -tb), _r(w, SR, yb, -tb)], age=.25, ash=0)
    poly(g, 'Zink', [_r(w, e, 10.55, 0), _r(w, L, 12.0, 0), _r(w, L, yb, -tb), _r(w, e, yb, -tb)], age=.25, ash=0)
    zugleiste(g, 'Zink', w, 0, SR, 0, [(-T1 + .01, Y1 - .06), (-T1 + .07, Y1 - .05), (-T1 + .05, Y1 + .06), (-T1 - .08, Y1 + .12)], True, **N0)
    i = lambda s, t: innen(w, s, t)
    b = Wand([i(L, tb), i(0, tb)])
    g.rect(b, 0, b.L, 11.9, yb, 0, 'Zink', **N0)
    deck(g, 'Dachbahn', [i(0, tb), i(L, tb), i(L, 11.7), i(0, 11.7)], 12.0, age=.4, ash=0)
    for y in (12.95, 13.35):
        g.box(w, .3, L - .8, y, y + .035, -2.55, -2.52, 'EisenHell', faces='ftb', **N0)
    for k in range(8):
        s = .3 + (L - 1.1) * k / 7
        g.box(w, s - .02, s + .02, 12.1, 13.36, -2.56, -2.51, 'EisenHell', faces='flr', **N0)
    hofwand(g, [i(L, 11.7), i(0, 11.7)], -.5, 12.25, ((.9, 2.5), (4.6, 6.6), (8.4, 10.4)), WS, 2.4, 1.2)
    # Ladengeschoss
    eg = [laden(g, w, 2.62, 2.9, .10, 3.05, teile=2), laden(g, w, 6.2, 2.95, .0, 3.05, tuer=True, teile=3), laden(g, w, 9.8, 2.6, .10, 3.05, teile=2)]
    lochwand(g, w, 0, L, -.9, Y0, eg, mat=WS, **KW)
    zugleiste(g, RA, w, 0, L, 0, [(0, Y0 - .10), (.03, Y0 - .09), (.03, Y0 - .02), (0, Y0)], True, **KP)
    kasten(g, [i(0, 0), i(L, 0), i(L, 11.7), i(0, 11.7)], -.6, 10.9)


# ---------------------------------------------------------------- Sporergasse 9
def bogen(g, w, s, br, y0, tuer):
    o = bogenfeld(g, w, s, br, y0, 2.62 - br * .40, br * .40, 0, RG, 'RahmenGrau', tuer, .24, .30)
    return o


def feld(g, w, a, e, u, o):
    """vertieftes Putzfeld in kräftigerem Gelb mit heller Kante"""
    flaeche(g, w, a, e, u, o, 0, .004, KP, 'f', GE)
    b = .035
    for x0, x1, y0, y1 in ((a - b, a, u - b, o + b), (e, e + b, u - b, o + b), (a, e, o, o + b), (a, e, u - b, u)):
        flaeche(g, w, x0, x1, y0, y1, 0, .008, KP, 'f', FE)


def hausfront(g, w, gruppen, streifen, eg):
    ops = []
    for s, n in gruppen:
        for u, o in OGY:
            if n == 2:
                ops += gewaende(g, w, s, .88, u, o, 0, 'SprosseHell', (3, 2), RG, .20, 1.37)
            else:
                for i in (-1, 0, 1):
                    ops += gewaende(g, w, s + i * 1.30, .88, u, o, 0, 'SprosseHell', (3, 2), RG, .20)
            b = .88 / 2 + (n - 1) * (1.37 if n == 2 else 1.30) / 2 + .20
            g.sweep(RG, [(s - b - .06, 0), (s + b + .06, 0)], [(0, u - .34), (.04, u - .32), (.06, u - .24), (.15, u - .20), (.17, u - .13), (0, u - .10)], w=w, caps=True, **KP)
            g.sweep('Zink', [(s - b - .06, 0), (s + b + .06, 0)], [(.18, u - .14), (.18, u - .115), (0, u - .09)], w=w, caps=True, **N0)
            g.sweep(RG, [(s - b, 0), (s + b, 0)], [(0, o + .18), (.05, o + .19), (.08, o + .25), (.08, o + .29), (0, o + .31)], w=w, caps=True, **KP)
        feld(g, w, s - b, s + b, 6.98, 7.88)
        feld(g, w, s - b, s + b, 10.72, 11.32)
    for a, e in streifen:
        feld(g, w, a, e, 4.75, 11.25)
    lochwand(g, w, 0, w.L, 2.98, 12.0, ops, mat=GE, **KW)
    lochwand(g, w, 0, w.L, -.7, 3.0, eg, mat=GE, **KW)
    for y0, y1 in ((3.34, 3.44), (3.88, 4.02)):
        zugleiste(g, RG, w, 0, w.L, 0, [(0, y0), (.03, y0 + .01), (.05, y1 - .02), (0, y1)], True, **KP)
    putzquader(g, w, eg, 0, w.L, .55, 3.30, .46, GE)
    sockel(g, w, 0, w.L, eg, y=.55, aus=.05, mat='SteinHell', rand=.24)
    traufe(g, w, 0, w.L, 12.12, 0, RG, .74, .40)


def gelb(g):
    eg = [bogen(g, QS, 3.35, 2.0, .24, True), bogen(g, QS, 8.05, 2.1, .26, True)]
    hausfront(g, QS, ((3.35, 2), (8.10, 2)), ((.62, .92), (5.52, 5.84), (10.55, 11.0)), eg)
    ef = [Op(s, .80, .85, 2.35) for s in (13.2, 16.2)]
    for q in ef:
        gewaende(g, QO, q.c, .80, .85, 2.35, 0, 'SprosseHell', (2, 1), RG, .18)
    eg = [bogen(g, QO, 4.15, 1.75, .32, True), bogen(g, QO, 8.5, 1.6, .32, True)] + ef
    hausfront(g, QO, ((4.05, 2), (8.45, 2), (14.0, 3)), ((.96, 1.40), (6.10, 6.45), (10.75, 11.15), (17.0, 17.4)), eg)
    # Hofseiten
    hofwand(g, [E_(H4), innen(QH, QH.L, 0)], -.6, 12.0, ((.9, 2.4),) + OGY, GE, 2.6, 1.0)
    traufe(g, QH, 0, QH.L, 12.12, 0, RG, .5, .40)
    # Walm zur Sporergasse, Satteldach nach Norden in den Löwenhof übergehend
    M = 'BiberNeu'
    lg = lambda w, p: float((np.array(p) - np.array(w.xz(0, 0))) @ np.array(w.t[0]))
    to = lambda t: PO.t(PS.y(t))
    dach(g, QS, 0, QS.L, PS, M, links=lambda t: lg(QS, treff(QS, t, QH, to(t))), rechts=lambda t: lg(QS, treff(QS, t, QO, to(t))))
    ts = lambda t: PS.t(PO.y(t))
    dach(g, QO, 0, QO.L, PO, M, links=lambda t: lg(QO, treff(QO, t, QS, ts(t))), rechts=lambda t: lg(QO, treff(QO, t, QN, 0)))
    dach(g, QH, 0, QH.L, PO, M, links=lambda t: lg(QH, treff(QH, t, QN, 0)), rechts=lambda t: lg(QH, treff(QH, t, QS, ts(t))))
    for w in (QO, QH):
        a, b = treff(QS, -.48, w, -.48), treff(QS, 4.7, w, TF)
        first(g, (a[0], YT + .04, a[1]), (b[0], YF + .03, b[1]), M)
    p = lg(QN, treff(QO, TF, QN, 0))
    g.poly(GE, [_r(QN, 0, 11, 0), _r(QN, 0, YT + .5, 0), _r(QN, p, YF - .05, 0), _r(QN, QN.L, YT + .5, 0), _r(QN, QN.L, 11, 0)], n=vorn_(QN, 1), **KW)
    for s in (4.95, 8.25):
        spitzgaube(g, QS, s, -.32, 12.95, .86, 1.62, 2.2, RG, 'SprosseHell', False, M)
    for i in range(7):
        spitzgaube(g, QO, 4.0 + 2.26 * i, -.32, 12.85, .82, 1.58, 2.4, RG, 'SprosseHell', False, M)
    for s in (8.9, 12.9, 16.9):
        rundkamin(g, QO, s, 6.2, 18.6, 21.95, .72, .5)
    rohr(g, QS, .08, .1, 11.5, .09, .055)
    rohr(g, QS, 12.72, .1, 11.5, .09, .055)
    rohr(g, QO, 18.75, .2, 11.5, .09, .055)
    kasten(g, [E_(D), E_(E), E_(F), E_(H4)], -.5, 12.1)


def tor(g):
    """Gittertor der Tiefgaragenzufahrt zwischen Haus und Johanneum mit zwei Löwenköpfen"""
    a, b = E_((625.62, -140.75)), E_((632.05, -142.35))
    w = Wand([a, b])
    M = 'BlechDunkel'
    y0, y1 = .34, 2.74
    F_ = [(.06, 1.52), (1.66, 4.02), (4.06, 6.44)]
    for s in (0, 1.59, w.L - .06):
        g.box(w, s - .07, s + .07, -.1, y1 + .06, -.07, .07, M, **N0)
    v = Wand([b, a])
    for a_, e in F_:
        e = min(e, w.L - .14)
        for x, s0, s1 in ((w, a_, e), (v, w.L - e, w.L - a_)):
            for u, o in ((y0, y0 + .10), (y0 + .42, y0 + .50), (y1 - .42, y1 - .34), (y1 - .08, y1)):
                g.box(x, s0, s1, u, o, -.02, .03, M, faces='ftb', **N0)
            for u in (s0, s1 - .06):
                g.box(x, u, u + .06, y0, y1, -.02, .03, M, faces='flr', **N0)
            g.rect(x, s0, s1, y0 + .50, y1 - .42, 0, M, **N0)       # Blechfüllung zwischen den Stäben
        if not lmlib.GROB:
            n = int((e - a_) / .16)
            for i in range(1, n):
                s = a_ + (e - a_) * i / n
                for u, o in ((y0 + .5, y1 - .42), (y0 + .1, y0 + .42), (y1 - .34, y1 - .08)):
                    g.box(w, s - .011, s + .011, u, o, -.012, .022, M, faces='flr', **N0)
    for s in (.79, 2.84):
        g.scheibe(w, s, 1.62, [(.27, 0), (.27, .05), (.235, .06), (.225, .03), (0, .03)], 18, M, **N0)
        figur(g, 'ta_maske_a', w, s, 1.40, .03, .62, M, w.yaw(s))
    kasten(g, [w.xz(0, .05), w.xz(w.L, .05), w.xz(w.L, -.05), w.xz(0, -.05)], 0, 2.6)


def bau():
    g = Geo()
    neubau(g)
    gelb(g)
    tor(g)
    return g


def strahler():
    return []
