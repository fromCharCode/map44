"""Töpferstraße 2 bis 10 und der überbaute Hof mit dem Glasdach der Passage: Nordseite des Quartiers I.

Grundriss LoD2, Hausgrenzen aus Oberflächenmodell und Luftbild, Achsen aus zurückgerechneten Fotos. Die Hofseiten sind schlicht
ausgeführt, von ihnen gibt es nur Schrägansichten von der Frauenkirche.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 716.0, -190.0, 0.0
INFO = {"file": "neumarkt_d.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .1,
        "notes": "Töpferstraße und Hof des Quartiers I: Grundriss LoD2, Achsen aus Fotos, Hausgrenzen und Dächer nach Oberflächenmodell und Luftbild."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


FR = Wand([E_(*p) for p in ((762.6, -189.9), (750.9, -193.8), (726.1, -201.6), (684.5, -213.7))])
N = lambda s, d=0.0: tuple(float(v) for v in FR.xz(s, d))          # Meter ab der Nordostecke, d negativ = nach innen
GR = (12.33, 22.2, 30.2, 48.5, 57.5, 65.2, FR.L)
HA, HB_, HC, HD, HE = (Wand([N(a), N(b)]) for a, b in zip(GR[:5], GR[1:6]))
NW, SW, SO = E_(684.5, -213.7), E_(681.7, -199.5), E_(684.5, -198.6)
TN, TW, TS = Wand([N(65.2), NW]), Wand([NW, SW]), Wand([SW, SO])
TE = Wand([N(65.2), NW, SW, SO])
SE = N(65.2, -13.1)
PA = Profil((-.30, 21.75), (2.0, 24.2), (5.0, 26.8), (7.0, 25.2), (10.8, 21.2))
PB = Profil((-.30, 19.10), (1.6, 20.5), (5.2, 23.3), (10.9, 18.4))
PC = Profil((-.25, 21.05), (1.2, 22.4), (6.5, 27.3), (10.9, 24.9))
PD = Profil((-.05, 15.55), (2.3, 22.6), (3.6, 22.95), (6.3, 25.6), (10.9, 24.4))
PE = Profil((-.20, 21.45), (1.1, 22.7), (2.6, 22.85), (5.6, 26.2), (10.9, 27.2))
PT = Profil((-.35, 20.12), (1.0, 23.0))
BO = lambda w: lambda s: float(np.interp(w.xz(s)[0] + OX, (681.7, 684.5, 693, 726, 751, 762), (-.50, -.52, -.44, -.13, .07, .25)))
PL, RA = 'PlattenGrau', 'Muschelgrau'


def rahmen(g, w, s, br, y0, y1, b=.16, d=.04, mat=RA):
    for q in (-1, 1):
        flaeche(g, w, *sorted((s + q * br / 2, s + q * (br / 2 + b))), y0 - b, y1 + b, 0, d, KP, 'flrtb', mat)
    for a, e in ((y0 - b, y0), (y1, y1 + b)):
        flaeche(g, w, s - br / 2, s + br / 2, a, e, 0, d, KP, 'ftb', mat)


def fugen(g, w, ops, y0, y1, h, mat, d=0.0):
    """Sockel aus liegenden Platten mit offenen Fugen"""
    putzquader(g, w, ops, .01, w.L - .01, y0, y1, h, mat, d, .022, .018)


def achsen(g, w, liste, mat, holz='TuerDunkel'):
    """Fenster ohne Wandfläche, für Fronten mit durchgehenden Glasteilen; bodentiefe erhalten ein Stabgeländer"""
    ops = []
    for s, br, y0, y1, a in liste:
        ops.append(fenster(g, w, s, br, y0, y1, 0, 'ohne', holz, 3, mat, .07, spal=2, reihen=(1, 1), quer=.74))
        if a == 'b':
            gelaender(g, w, s, br, y0, .95)
    return ops


def haus_a(g):
    """graues Haus: sechs Achsen, fünf Geschosse, Naturstein im Erdgeschoss"""
    w, L, b = HA, HA.L, BO(HA)
    X = [L * (i + .5) / 6 for i in range(6)]
    W = 'PutzHell'
    neubauwand(g, w, L, [(s, .98, y0, y1, 'b' if f == 0 else 'f') for s in X for f, (y0, y1) in enumerate(((5.40, 7.90), (8.95, 11.15), (12.25, 14.45), (15.55, 17.75), (18.75, 20.55)))], 4.75, 21.3, W, None, 'TuerDunkel')
    G = [ladenglas(g, w, s, 2.35, b(s) + (.05 if i == 1 else .28), 3.95, .30, 3, 1, 'TuerDunkel', 'SteinEck') for i, s in enumerate((1.75, 4.95, 8.15))]
    lochwand(g, w, 0, L, -.8, 4.75, G, mat='SteinEck', **KW)
    for s in (1.75, 8.15):
        flachmarkise(g, w, s, 2.5, 4.15, 1.0, .5, 'SchirmHell')
    flaeche(g, w, 0, L, 4.70, 4.86, 0, .05, KP, 'ftb', 'BetonHell')
    g.sweep('BetonHell', [(0, 0), (L, 0)], [(0, 21.2), (.06, 21.22), (.07, 21.50), (.24, 21.56), (.26, 21.72), (0, 21.8)], w=w, caps=True, **KP)
    g.sweep('Zink', [(0, 0), (L, 0)], [(.24, 21.70), (.32, 21.71), (.38, 21.76), (.39, 21.85), (.35, 21.85), (.30, 21.78), (.22, 21.79)], w=w, caps=True, **N0)
    dach(g, w, 0, L, PA)
    for s in X[::2] + X[5:]:
        kastengaube(g, w, s, .95, 1.35, 22.35, PA, mat='Zink', vor=.05, rand=.12)
    brandwand(g, w, 0, PA, mat='PutzHell', oben='Zink', unten=1.0)
    brandwand(g, w, L, PA, mat='PutzHell', oben='Zink', unten=4.0)
    kamin(g, w, 2.6, 5.4, 26.5, 28.0)
    kamin(g, w, 7.4, 5.4, 26.5, 28.0)
    rohr(g, w, .14, .5, 21.2, .10, .055)


def haus_b(g):
    """niedrigeres Haus mit gläsernem Erker über drei Geschosse und Austritt darüber"""
    w, L, b = HB_, HB_.L, BO(HB_)
    W = 'PutzSand'
    X = (.95, 5.05, 6.22, 7.38)
    G = [(5.35, 7.85), (8.90, 11.15), (12.20, 14.45), (15.50, 17.75)]
    m, br, t = 3.0, 2.15, 1.05
    T = Op(m, 1.7, 15.45, 17.85)                                   # Austritt über dem Erker
    g.raum = 3
    g.fenster(w, T, .16, frame=None, mat=W, cols=2, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz='TuerDunkel', **KP)
    g.raum = 0
    ops = achsen(g, w, [(s, .82, y0, y1, 'f') for s in X for y0, y1 in G], W)
    lochwand(g, w, 0, L, 4.65, 18.75, ops + [T], mat=W, **KW)
    # Erker aus Glas mit dunklen Pfosten
    v = Wand([w.xz(m - br / 2, 0), w.xz(m - br / 2, t), w.xz(m + br / 2, t), w.xz(m + br / 2, 0)])
    for (a, e), n in zip(zip(v.c, v.c[1:]), (1, 2, 1)):
        q = [Op((a + e) / 2, e - a - .06, u, o) for u, o in ((5.0, 8.15), (8.35, 11.55), (11.75, 14.95))]
        for o in q:
            g.raum = 4
            g.fenster(v, o, .05, frame=None, mat='TuerDunkel', cols=n, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz='TuerDunkel', **N0)
            g.raum = 0
        lochwand(g, v, a, e, 4.80, 15.15, q, mat='TuerDunkel', **N0)
    P = [w.xz(m - br / 2 - .05, 0), w.xz(m - br / 2 - .05, t + .05), w.xz(m + br / 2 + .05, t + .05), w.xz(m + br / 2 + .05, 0)]
    for y, h in ((4.62, .20), (15.13, .20)):
        g.sweep('BlechDunkel', P, [(-.1, y), (0, y), (0, y + h), (-.1, y + h)], caps=True, smooth=False, **N0)
        for z, n in ((y, -1), (y + h, 1)):
            g.poly('BlechDunkel', [(p[0], z, p[1]) for p in P], n=(0, n, 0), **N0)
    vor, g.grp = g.grp, 'nah'
    for p, q in zip(P, P[1:]):
        k = max(2, int(math.dist(p, q) / .12))
        for i in range(k + 1):
            x, z = p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k
            g.tube('BlechDunkel', [(x, 15.3, z), (x, 16.35, z)], .010, 4, **N0)
    g.grp = vor
    g.tube('BlechDunkel', [(x, 16.36, z) for x, z in P], .025, 6, **N0)
    E = [ladenglas(g, w, s, br_, b(s) + (.05 if br_ < 1.5 else .28), 3.75, .30, 3 if br_ > 2 else 1, 1, 'TuerDunkel', RA) for s, br_ in ((1.75, 2.5), (4.05, 1.15), (6.30, 2.6))]
    lochwand(g, w, 0, L, -.8, 4.65, E, mat=RA, **KW)
    g.sweep('PutzSand', [(0, 0), (L, 0)], [(0, 18.55), (.06, 18.57), (.07, 18.85), (.24, 18.91), (.26, 19.07), (0, 19.15)], w=w, caps=True, **KP)
    g.sweep('Zink', [(0, 0), (L, 0)], [(.24, 19.05), (.32, 19.06), (.38, 19.11), (.39, 19.20), (.35, 19.20), (.30, 19.13), (.22, 19.14)], w=w, caps=True, **N0)
    dach(g, w, 0, L, PB)
    for s in (.95, 3.0, 5.05, 7.0):
        kastengaube(g, w, s, .95, 1.10, 19.65, PB, mat='Zink', vor=.05, rand=.12)
    rohr(g, w, .14, .5, 18.5, .10, .055)


def haus_c(g):
    """ockerfarbenes Haus: drei schmale und vier breite Achsen, dazwischen ein Glasstreifen, grüne Glastafeln im ersten Obergeschoss"""
    w, L, b = HC, HC.L, BO(HC)
    W = 'PutzOckerHell'
    XS, XB, m = [s - 30.2 for s in (32.3, 34.3, 36.3)], [s - 30.2 for s in (41.05, 43.0, 44.95, 46.9)], 38.9 - 30.2
    og = [(5.35, 8.45), (9.60, 12.25), (13.15, 15.80), (16.75, 19.45)]
    ops = achsen(g, w, [(s, 1.18, y0, y1, 'b') for s in XB for y0, y1 in og[1:]] + [(s, .88, y0, y1, 'b') for s in XS for y0, y1 in og[1:]], W)
    for s, br, mt in [(s, 1.18, 'GlasTafel') for s in XB] + [(s, .88, 'GlasHaus') for s in XS]:
        o = Op(s, br, *og[0])
        g.raum = 0 if mt == 'GlasTafel' else 4
        g.fenster(w, o, .10, frame=None, mat=W, cols=1, rows=1, bar=.05, rahmen=.05, glas=mt, holz='TuerDunkel', **KP)
        g.raum = 0
        ops.append(o)
    o = Op(m, .56, 5.2, 20.3)                                      # durchgehender Glasstreifen
    g.raum = 3
    g.fenster(w, o, .16, frame=None, mat=W, cols=1, rows=10, bar=.06, rahmen=.05, glas='GlasHaus', holz='TuerDunkel', **KP)
    g.raum = 0
    lochwand(g, w, 0, m - .6, 4.95, 20.6, [q for q in ops if q.c < m - .6], mat=W, **KW)
    lochwand(g, w, m + .6, L, 4.95, 20.6, [q for q in ops if q.c > m + .6], mat=W, **KW)
    g.panel(w, m - .6, m + .6, 4.95, 20.6, [o], 0, W, **KW)
    # Erdgeschoss: hoher dunkler Passageneingang links, drei Schaufenster mit Markisen rechts
    E = [ladenglas(g, w, s, 1.55, b(s) + (.05 if i == 1 else .25), 3.95, .28, 2, 1, 'SprosseHell', W) for i, s in enumerate((11.35, 13.75, 16.15))]
    p = Op(4.0, 5.6, b(4.0) - .3, 4.45)
    g.fenster(w, p, 2.2, frame=None, mat=RA, glas=None, **KP)
    v = Wand([w.xz(p.a, -2.2), w.xz(p.b, -2.2)])
    q = ladenglas(g, v, v.L / 2, v.L - .3, b(4.0) + .05, 4.1, .08, 6, 1, 'TuerDunkel', RA)
    lochwand(g, v, 0, v.L, b(4.0) - .4, 4.6, [q], mat='TuerDunkel', **N0)
    g.poly('Granit', [_r(w, p.a, b(4.0) - .02, .02), _r(w, p.b, b(4.0) - .02, .02), _r(w, p.b, b(4.0) - .02, -2.25), _r(w, p.a, b(4.0) - .02, -2.25)], n=(0, 1, 0), **N0)
    lochwand(g, w, 0, L, -.8, 4.95, E + [p], mat=W, **KW)
    rahmen(g, w, p.c, p.w, 0, p.y1, .16, .05, 'BlechDunkel')
    for s in (11.35, 13.75, 16.15):
        flachmarkise(g, w, s, 1.6, 4.05, .55, .35, 'SchirmHell')
    zugleiste(g, 'BlechDunkel', w, 0, L, 0, [(0, 20.55), (.10, 20.57), (.12, 20.80), (.24, 20.84), (.25, 21.05), (0, 21.10)], **N0)
    dach(g, w, 0, L, PC, 'BiberBlau')
    for s in XS + [7.7] + XB:
        kastengaube(g, w, s, .92, 1.55, 21.55, PC, mat='Zink', vor=.12, rand=.12)
    for s in [(p_ + q_) / 2 for p_, q_ in zip(XS + XB, (XS + XB)[1:])]:
        kastengaube(g, w, s, .92, 1.30, 24.0, PC, mat='Zink', vor=.05, rand=.12)
    brandwand(g, w, 0, PC, mat=W, oben='Zink', unten=4.0)
    brandwand(g, w, L, PC, mat=PL, oben='Zink', unten=6.0)
    rohr(g, w, L - .12, .3, 20.5, .10, .05)


def haus_d(g):
    """graue Plattenfassade mit fünf schmalen Doppelfenstern, darüber drei Reihen versetzter Glasgauben"""
    w, L, b = HD, HD.L, BO(HD)
    X = [s - 48.5 for s in (50.05, 51.62, 53.20, 54.78, 56.35)]
    og = [(5.55, 7.95), (8.95, 11.35), (12.35, 14.75)]
    neubauwand(g, w, L, [(s, .80, y0, y1, 'f') for s in X for y0, y1 in og], 4.95, 15.6, PL, None, 'RahmenGrau')
    platten(g, w, X, .80, og, 4.95, 15.45)
    g.sweep('BlechDunkel', [(0, 0), (L, 0)], [(0, 15.38), (.05, 15.40), (.06, 15.58), (0, 15.62), (-.12, 15.66)], w=w, caps=True, smooth=False, **N0)
    laden(g, w, 4.72, 5.95, 4.25, 4.95, ((3.05, 2.0), (5.05, 1.55), (6.75, 1.5)))
    dach(g, w, 0, L, PD, 'BiberBlau')
    for s in X:
        glasgaube(g, w, s, 1.12, 2.45, 15.80, PD)
    for s in [X[0] - .75] + [(p + q) / 2 for p, q in zip(X, X[1:])] + [X[-1] + .75]:
        glasgaube(g, w, min(max(s, .75), L - .75), 1.12, 2.35, 18.55, PD)
    for s in X:
        glasgaube(g, w, s, 1.12, 1.85, 21.2, PD)
    brandwand(g, w, L, PD, mat=PL, oben='Zink', unten=1.0)
    uhr(g, w, .22)


def platten(g, w, X, br, og, yu, yo):
    """Fugen der Fassadenplatten: eine Leiste je Geschossdecke und senkrechte Stöße neben den Fenstern"""
    vor, g.grp = g.grp, 'nah'
    for (a, b_), (c, d) in zip([(0, yu)] + list(og), list(og) + [(yo, 0)]):
        y = (b_ + c) / 2
        flaeche(g, w, 0, w.L, y - .012, y + .012, 0, .006, N0, 'f', RA)
    for s in X:
        for y0, y1 in og:
            for q in (-1, 1):
                x = s + q * (br / 2 + .18)
                flaeche(g, w, x - .010, x + .010, y0 - .5, y1 + .5, 0, .006, N0, 'f', RA)
    g.grp = vor


def laden(g, w, m, br, yl, yg, scheiben):
    """Erdgeschoss mit dunklem Steinrahmen um die Schaufenster, daneben Platten mit waagerechten Fugen"""
    b = BO(w)
    O = [ladenglas(g, w, s, k, b(s) + (.05 if i == 1 else .30), 3.45, .30, 1 if k < 1.7 else 2, 1, 'TuerDunkel', RA) for i, (s, k) in enumerate(scheiben)]
    lochwand(g, w, m - br / 2, m + br / 2, -1.2, yl, O, d=.05, mat=RA, **KW)
    wangen(g, w, m - br / 2, m + br / 2, -1.2, yl, 0, .05, RA, 'lr', **KP)
    flaeche(g, w, m - br / 2, m + br / 2, yl - .01, yl, 0, .05, KP, 't', RA)
    k = Op(m, br, -1.2, yl)
    g.panel(w, 0, w.L, -1.2, yg, [k], 0, PL, **KW)
    fugen(g, w, [k], -.9, yl, .36, PL)
    fugen(g, w, [], yl + .02, yg, .36, PL)
    for s, k in scheiben:
        flachmarkise(g, w, s, k + .1, 3.55, .45, .30, 'SchirmGrau')


def glasgaube(g, w, s, br, h, yb, pr):
    kastengaube(g, w, s, br, h, yb, pr, mat='BlechWeiss', holz='RahmenGrau', vor=.12, rand=.09)


def uhr(g, w, s):
    """zweiseitige Uhr am Ausleger, quer zur Straße"""
    y, r = 4.15, .38
    g.tube('BlechDunkel', [_r(w, s, y, 0), _r(w, s, y, .22)], .03, 6, **N0)
    c = np.array(_r(w, s, y, .22 + r))
    T, F = np.array([w.t[0][0], 0, w.t[0][1]]), np.array([w.n[0][0], 0, w.n[0][1]])
    n = 10 if lmlib.GROB else 24
    K = [c + r * (F * math.cos(2 * math.pi * i / n) + np.array([0, math.sin(2 * math.pi * i / n), 0])) for i in range(n)]
    for p, q in zip(K, K[1:] + K[:1]):
        m = (p + q) / 2 - c
        g.poly('BlechDunkel', [tuple(p - T * .09), tuple(q - T * .09), tuple(q + T * .09), tuple(p + T * .09)], n=tuple(m / np.linalg.norm(m)), **N0)
    for z in (-1, 1):
        g.poly('PutzWeiss', [tuple(c + (p - c) * .93 + T * z * .092) for p in K], n=tuple(T * z), **N0)
        g.poly('BlechDunkel', [tuple(p + T * z * .09) for p in K], n=tuple(T * z), **N0)
        for a, l, b in ((math.radians(60), .20, .022), (math.radians(-60), .29, .015)):
            d = F * math.sin(a) + np.array([0, math.cos(a), 0])
            e = np.cross(d, T)
            g.poly('BlechDunkel', [tuple(c + T * z * .096 + v) for v in (-e * b, -e * b + d * l, e * b + d * l, e * b)], n=tuple(T * z), **N0)


def haus_e(g):
    """zweites Plattenhaus: fünf schmale Achsen mit bodentiefen Fenstern bis unter die Traufe"""
    w, L, b = HE, HE.L, BO(HE)
    X = [s - 57.5 for s in (58.72, 60.22, 61.72, 63.18, 64.55)]
    og = [(5.55, 7.95), (8.95, 11.40), (12.25, 14.65), (15.45, 17.75), (18.50, 20.45)]
    neubauwand(g, w, L, [(s, .82, y0, y1, 'b') for s in X for y0, y1 in og], 4.95, 21.1, PL, None, 'RahmenGrau')
    platten(g, w, X, .82, og, 4.95, 21.1)
    laden(g, w, 3.75, 5.0, 4.25, 4.95, ((2.20, 1.35), (3.72, 1.30), (5.28, 1.40)))
    g.sweep('BlechDunkel', [(0, 0), (L, 0)], [(0, 21.0), (.10, 21.02), (.12, 21.26), (.22, 21.30), (.23, 21.48), (0, 21.52)], w=w, caps=True, **N0)
    dach(g, w, 0, L, PE, 'BiberBlau')
    for s in X[::2] + X[1::2]:
        glasgaube(g, w, s, .95, 1.25, 22.05, PE)
    brandwand(g, w, 0, PE, mat=PL, oben='Zink', unten=4.5)
    brandwand(g, w, L, PE, mat=PL, oben='Zink', unten=4.5)


def eckbau(g):
    """Töpferstraße 2: graue Plattenfassade mit breiten Achsen an drei Seiten und Mansarddach mit hohen Kastengauben"""
    og = [(4.95, 7.85), (8.90, 11.70), (12.50, 15.35), (16.05, 18.90)]
    A = ((TN, [s - 65.2 for s in (68.55, 71.2, 73.9, 76.55, 79.2)]), (TW, [2.0, 4.55, 7.25, 10.05, 12.5]), (TS, [1.47]))
    for w, X in A:
        L, b = w.L, BO(w)
        ops = []
        for f, (y0, y1) in enumerate(og):
            for i, s in enumerate(X):
                balkon = w is TW and f == 0 and i == 2
                o = Op(s, 1.18, y0 if not balkon else 5.02, y1)
                g.raum = 3
                g.fenster(w, o, .24, frame=None, mat=PL, cols=2, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz='RahmenGrau', **KP)
                g.raum = 0
                rahmen(g, w, s, 1.18, o.y0, y1, .20, .035, 'BetonHell')
                if f and not balkon:
                    gelaender(g, w, s, 1.18, y0, .95)
                ops.append(o)
        lochwand(g, w, 0, L, 4.45, 19.7, ops, mat=PL, **KW)
        for s in X:
            kastengaube(g, w, s, 1.12, 2.15, 20.28, PT, mat='BlechWeiss', holz='RahmenGrau', vor=.05, rand=.18)
        # Erdgeschoss
        if w is TW:
            S_ = ((3.30, 3.9, 3), (7.25, 1.95, 1), (11.35, 3.9, 3))
        elif w is TN:
            S_ = ((3.35, 2.0, 1), (7.35, 4.2, 3), (12.65, 4.2, 3))
        else:
            S_ = ((1.47, 1.7, 1),)
        E = []
        for s, br, n in S_:
            o = ladenglas(g, w, s, br, b(s) + (.05 if n == 1 or w is TW and s > 9 else .30), 3.05, .32, n, 1, 'TuerDunkel', RA)
            for q in (-1, 1):
                flaeche(g, w, *sorted((s + q * br / 2, s + q * (br / 2 + .20))), b(s) - .4, 3.05, 0, .05, KP, 'flr', RA)
            flaeche(g, w, s - br / 2 - .20, s + br / 2 + .20, 3.05, 3.27, 0, .05, KP, 'flrtb', RA)
            E.append(o)
        lochwand(g, w, 0, L, -1.3, 4.45, E, mat=PL, **KW)
        fugen(g, w, [Op(o.c, o.w + .42, o.y0, o.y1) for o in E], -.9, 3.27, .52, PL)
        fugen(g, w, [], 3.29, 4.10, .40, PL)
    for y in (4.28, 8.25, 11.98, 15.62):                           # umlaufende Blechleisten auf den Geschossdecken
        zugleiste(g, RA, TE, 0, TE.L, 0, [(0, y - .03), (.045, y - .025), (.045, y + .025), (0, y + .04)], **KP)
    zugleiste(g, 'BetonHell', TE, 0, TE.L, 0, [(0, 19.60), (.08, 19.62), (.10, 19.84), (.24, 19.88), (.27, 20.06), (.33, 20.10), (.33, 20.18), (0, 20.24)], **KP)
    # Balkon über der Tür der Westseite mit ornamentaler Blechbrüstung
    m, br = 7.25, 3.7
    P = [TW.xz(m - br / 2, 0), TW.xz(m - br / 2, .85), TW.xz(m + br / 2, .85), TW.xz(m + br / 2, 0)]
    g.sweep('BetonHell', P, [(-.30, 3.62), (-.10, 3.64), (-.06, 3.84), (0, 3.88), (0, 4.10), (-.05, 4.12)], caps=True, smooth=False, **KP)
    for y, n in ((4.12, 1), (3.62, -1)):
        g.poly('BetonHell', [(p[0], y, p[1]) for p in P], n=(0, n, 0), **KP)
    Q = [TW.xz(m - br / 2 + .06, 0), TW.xz(m - br / 2 + .06, .79), TW.xz(m + br / 2 - .06, .79), TW.xz(m + br / 2 - .06, 0)]
    for u, o in ((4.17, 4.24), (5.04, 5.12)):
        g.sweep('BlechDunkel', Q, [(-.02, u), (.02, u), (.02, o), (-.02, o)], caps=True, smooth=False, **N0)
    v = Wand(Q)
    n = 6 if lmlib.GROB else 15
    vor, g.grp = g.grp, 'nah'
    for i in range(n):                                             # Spiralen in der Brüstung
        s = v.L * (i + .5) / n
        q = 1 if i % 2 else -1
        R_ = [v.xz(s + q * (.05 + .13 * k / 14) * math.cos(k * .62), 0) + (4.64 + (.05 + .24 * k / 14) * math.sin(k * .62),) for k in range(15)]
        g.tube('BlechDunkel', [(x, y, z) for x, z, y in R_], .013, 4, **N0)
    for i in range(n + 1):
        x, z = v.xz(min(v.L - .001, v.L * i / n), 0)
        g.tube('BlechDunkel', [(x, 4.2, z), (x, 5.06, z)], .011, 4, **N0)
    g.grp = vor
    flachmarkise(g, TW, 3.30, 4.1, 3.20, 1.05, .85, 'BlechDunkel')
    for s in (6.0, 8.7, 11.4, 14.1):
        flachmarkise(g, TN, s, 2.1, 3.15, .50, .32, 'SchirmHell')
    dachzug(g, TE, PT, 'BiberBraun')
    # flach geneigtes Oberdach
    t, h = 1.0, 24.30
    e = lambda a, b_, t: tuple(float(v_) for v_ in a.xz(schnitt_s(a, b_, t), -t))
    A_ = [tuple(float(v_) for v_ in TN.xz(0, -t)), e(TN, TW, t), e(TW, TS, t), tuple(float(v_) for v_ in TS.xz(TS.L, -t))]
    w = Wand([SO, SE])                                             # Südseite über dem niedrigen Glasbau, dort fällt das Dach bis 20,2 m ab
    R0, R1 = (tuple(float(v_) for v_ in w.xz(s, -3.6)) for s in (0, w.L))
    B_ = [tuple(float(v_) for v_ in TN.xz(0, -5.0)), e(TN, TW, 5.0), tuple(float(v_) for v_ in TW.xz(TW.L - 4.8, -5.0)), R0]
    for i in range(3):
        a, b_, c, d = (*A_[i], 23.0), (*A_[i + 1], 23.0), (*B_[i + 1], h), (*B_[i], h)
        for T_ in ((a, b_, c), (a, c, d)):
            T3 = np.array([(x, y, z) for x, z, y in T_])
            n_ = np.cross(T3[1] - T3[0], T3[2] - T3[0])
            n_ = n_ * np.sign(n_[1]) / np.linalg.norm(n_)
            g.poly('BiberBraun', [tuple(q) for q in T3], n=tuple(n_), age=.34, ash=1.0)
    for a, b_ in ((A_[1], B_[1]), (A_[2], B_[2])):
        first(g, (a[0], 23.02, a[1]), (b_[0], h + .02, b_[1]), 'BiberBraun')
    deck(g, 'Dachbahn', B_ + [N(65.2, -9.45)], h, age=.4, ash=0)
    PS = Profil((-.02, 20.2), (3.6, h))
    g.rect(w, 0, w.L, 8.9, 20.2, 0, 'PutzHell', **KW)
    k = float(w.t[0] @ np.array(FR.n[-1])) / float(w.n[0] @ np.array(FR.n[-1]))   # Ostrand folgt der Hausgrenze
    dach(g, w, 0, w.L, PS, 'BiberBraun', rechts=lambda t: w.L - max(t, 0.0) * k)
    for s in (3.2, 6.1, 9.0):
        kastengaube(g, w, s, 1.05, 1.45, 20.75, PS, mat='BlechWeiss', holz='RahmenGrau', vor=.05, rand=.13)
    g.poly('Zink', [_r(TS, TS.L, 19.9, 0), _r(TS, TS.L, 23.0, -1.0), (R0[0], h, R0[1])], n=(TS.t[0][0], 0, TS.t[0][1]), **N0)
    a = N(70.0, -9.5)
    trakt(g, [(a[0] - 2.4, a[1] + 2.2), (a[0] + 2.4, a[1] + 2.2), (a[0] + 2.4, a[1] - 2.2), (a[0] - 2.4, a[1] - 2.2)], h - .02, h + .9, wand='BlechWeiss', dach='GlasDach')
    rohr(g, TW, TW.L - .18, .2, 19.5, .10, .055)


def trakt(g, P, y0, y1, seiten=(), reihen=(), wand='PutzWeiss', dach='Dachbahn', step=2.6):
    """Baukörper im Blockinneren. P umläuft ihn so, dass die Wandnormalen nach außen zeigen; seiten = Kanten mit Fenstern"""
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        if math.dist(a, b) < .05:
            continue
        if i in seiten:
            hofwand(g, [a, b], y0, y1, reihen, wand, step)
        else:
            w = Wand([a, b])
            g.rect(w, 0, w.L, y0, y1, 0, wand, **KW)
    deck(g, dach, P, y1, age=.4, ash=0)


def hofseite(g, w, pr, y0=8.9, reihen=None, mat='PutzWeiss', s0=0.0, s1=None):
    """Rückwand unter der hinteren Dachkante eines Hauses"""
    t, y = pr.P[-1]
    s1 = w.L if s1 is None else s1
    a, b = (tuple(float(v) for v in w.xz(s, -t)) for s in (s1, s0))
    hofwand(g, [a, b], y0, y, reihen or [(9.9, 12.0), (13.3, 15.4), (16.6, 18.6)], mat)


def hof(g):
    """Hof auf dem Ladengeschoss: Flachdach, Glasdach der Passage und die Bauteile im Blockinneren"""
    f = lambda w, s, t: tuple(float(v) for v in w.xz(s, -t))
    for w, p in ((HA, PA), (HB_, PB)):
        hofseite(g, w, p)
    # die drei westlichen Häuser haben hinten einen niedrigeren Anbau mit Dachterrasse
    for w, p, y, m in ((HC, PC, 21.6, 'PutzSand'), (HD, PD, 18.4, 'PutzWeiss'), (HE, PE, 21.6, 'PutzHell')):
        t0, t1 = p.P[-1][0], 13.1
        hofwand(g, [f(w, w.L, t0), f(w, 0, t0)], y, p.P[-1][1], [(y + .15, y + 2.35)], m, step=2.5, br=1.5)
        deck(g, 'Dachbahn', [f(w, 0, t0), f(w, w.L, t0), f(w, w.L, t1), f(w, 0, t1)], y, age=.4, ash=0)
        hofwand(g, [f(w, w.L, t1), f(w, 0, t1)], 8.9, y, [(9.9, 12.0), (13.3, 15.4)] + ([(16.6, 18.7)] if y > 20 else []), m)
        for s, q in ((0, -1), (w.L, 1)):
            g.poly(m, [_r(w, s, 8.9, -t0 + .1), _r(w, s, y, -t0 + .1), _r(w, s, y, -t1), _r(w, s, 8.9, -t1)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    ring = [E_(*p) for p in ((694.4, -196.7), (696.0, -192.0), (703.0, -177.0), (737.9, -177.0), (737.9, -160.0), (744.8, -160.0), (751.4, -176.0), (753.0, -183.9))] + [N(12.4, -8.6), N(12.4, -10.3), N(30.2, -10.6), N(30.4, -12.8), N(65.2, -12.8), SE]
    deck(g, 'Dachbahn', ring, 8.9, age=.4, ash=0)
    # Baukörper zwischen Hotel und Ostseite
    R3 = [(9.9, 12.0), (13.3, 15.4), (16.7, 18.8), (20.2, 22.2)]
    P = lambda *q: [E_(*p) for p in q]
    trakt(g, P((721.75, -167.0), (738.3, -167.0), (738.3, -178.7), (723.6, -178.7), (723.1, -174.8)), 8.8, 25.5, (2,), R3)
    trakt(g, P((734.5, -153.9), (739.1, -153.9), (739.1, -167.0), (732.6, -167.0), (732.6, -161.0), (731.0, -161.0), (731.0, -157.0), (734.9, -156.5)), 8.8, 25.9, (1,), R3)
    trakt(g, P((721.0, -161.9), (725.3, -161.4), (725.3, -167.0), (721.7, -167.0)), 19.0, 24.2)
    trakt(g, P((738.3, -168.0), (744.6, -168.0), (747.6, -175.0), (738.3, -175.0)), 8.8, 21.8, (0, 2), R3[:3])
    trakt(g, P((739.1, -153.6), (742.3, -153.6), (745.0, -160.4), (739.1, -160.4)), 8.8, 22.6, (2,), R3)
    deck(g, 'Dachbahn', P((720.9, -161.0), (735.6, -159.0), (735.6, -167.2), (721.8, -167.2)), 19.2, age=.4, ash=0)
    # Rückwand des Hauses An der Frauenkirche 1
    o = Wand(P((745.2, -145.5), (750.9, -160.4), (762.6, -189.9)))
    hofwand(g, [f(o, 26.2, 9.0), f(o, 16.2, 9.0)], 8.8, 21.4, R3[:3])
    g.poly('PutzWeiss', [_r(o, 26.2, 8.8, 0), _r(o, 26.2, 21.4, 0), _r(o, 26.2, 21.4, -9.0), _r(o, 26.2, 8.8, -9.0)], n=(float(o.t[1][0]), 0, float(o.t[1][1])), **KW)
    # Glasdach der Passage: flach geneigtes Stahlraster auf niedrigem Rand
    A, B = (N(26, -13.0), N(56, -13.4)), (N(26, -17.6), N(56, -20.4))
    n, m = (8, 2) if lmlib.GROB else (20, 5)
    f = lambda u, v: tuple((A[0][i] * (1 - u) + A[1][i] * u) * (1 - v) + (B[0][i] * (1 - u) + B[1][i] * u) * v for i in (0, 1))
    y = lambda v: 10.35 - .75 * v
    K = [f(0, 0), f(1, 0), f(1, 1), f(0, 1)]
    Y = [y(0), y(0), y(1), y(1)]
    mi = np.mean(K, axis=0)
    for (a, ya), (b, yb) in zip(zip(K, Y), list(zip(K[1:] + K[:1], Y[1:] + Y[:1]))):
        t = np.array([b[0] - a[0], b[1] - a[1]])
        nn = np.array([-t[1], t[0]]) / np.linalg.norm(t)
        nn = nn if nn @ (np.array(a) - mi) > 0 else -nn
        g.poly('BlechDunkel', [(a[0], 8.88, a[1]), (b[0], 8.88, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])], n=(nn[0], 0, nn[1]), **N0)
    g.poly('GlasDach', [(p[0], h, p[1]) for p, h in zip(K, Y)], n=(0, .99, .12), **N0)
    if not lmlib.FLACH:
        for i in range(n + 1):
            a, b = f(i / n, 0), f(i / n, 1)
            g.tube('BlechDunkel', [(a[0], y(0) + .04, a[1]), (b[0], y(1) + .04, b[1])], .045, 4, **N0)
        for j in range(m + 1):
            a, b = f(0, j / m), f(1, j / m)
            g.tube('BlechDunkel', [(a[0], y(j / m) + .04, a[1]), (b[0], y(j / m) + .04, b[1])], .045, 4, **N0)


def bau():
    g = Geo()
    haus_a(g)
    haus_b(g)
    haus_c(g)
    haus_d(g)
    haus_e(g)
    eckbau(g)
    hof(g)
    p = lambda s, t: tuple(float(v) for v in HC.xz(s, t))
    kasten(g, [N(12.33), N(30.2), p(1.2, 0), p(1.22, -2.2), p(6.78, -2.2), p(6.8, 0), N(48.5), NW, SW, SO, SE, N(65.2, -13.0), N(30.2, -13.0), N(30.2, -10.8), N(12.4, -10.7)], -1.2, 21)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
