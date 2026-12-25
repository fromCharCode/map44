"""Bosesches Haus, Schössergasse 16 Ecke Sporergasse 7: weißes Barockhaus mit Prunkerker, Wappenportal und geschweiftem Ostgiebel.

Umriss LoD2, Achsen der Sporergasse aus zwei eingemessenen Aufnahmen, Höhen und Erker aus einer Frontalaufnahme, Schössergasse aus einer
Schrägaufnahme, Dach nach dem Oberflächenmodell. Hofseiten nach einem Blick vom Kanzleihaus.
"""
from lolib import *
from lolib import _r
from johanneum import volutenkonsole

OX, OZ, OY = 588.0, -150.0, 0.0
INFO = {"file": "bose_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Bosesches Haus: Umriss LoD2, Achsen aus eingemessenen Fotos, Dach nach dem Oberflächenmodell, Hofseiten vereinfacht."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
QS, QW = Wand([E_(A), E_(BN)]), Wand([E_(G0), E_(A)])
LS_, LW_ = QS.L, QW.L
m_ = lambda s: LW_ - s                                             # Straßenmeter ab der Hausecke nach Norden
OGS = ((4.67, 6.65), (8.67, 10.65))
YT, YF = 11.70, 18.40
PS, PW = Profil((-.5, YT), (5.5, YF)), Profil((-.5, YT), (4.1, YF))
PSR = Profil((5.5, YF), (8.3, 15.45))
GO, KU = 'Gold', 'PutzKur'
SE, BE, TE = 4.30, 1.11, .75                                       # Erker: Achse, halbe Breite, Tiefe


def lage(w, p):
    """Weglänge des Punkts p auf der Wand"""
    return float((np.array(p) - np.array(w.xz(0, 0))) @ np.array(w.t[0]))


def grat(t):
    """Eckgrat zur Südseite, t = Tiefe auf der Südseite"""
    return lage(QS, treff(QS, t, QW, PW.t(PS.y(t))))


def gratw(t):
    return lage(QW, treff(QS, PS.t(PW.y(t)), QW, t))


def sued(g):
    ops = []
    for j, (u, o) in enumerate(OGS):
        for s in (2.10, 6.57, 15.85, 18.30, 20.35) + (() if j == 0 else (9.65, 13.20)):
            ops += gewaende(g, QS, s, 1.0, u, o)
        if j == 0:
            for s in (9.90, 13.36):
                ops += gewaende(g, QS, s, .98, u, o, doppel=1.15)
    loch = Op(SE, 1.9, 4.2, 11.2)                                  # Wand hinter dem Erker entfällt
    lochwand(g, QS, 0, LS_, 2.95, 11.6, ops + [loch], mat=WS, **KW)
    eg = [laden(g, QS, 1.95, 1.05, .18, 2.42), laden(g, QS, 4.30, 1.05, -.05, 2.42, tuer=True), laden(g, QS, 6.57, 1.05, .18, 2.42), laden(g, QS, 9.6, 1.9, 0.0, 2.55, tuer=True, teile=2),
          laden(g, QS, 13.1, 1.9, .22, 2.55, teile=2), laden(g, QS, 15.9, 1.1, .02, 2.45, tuer=True), laden(g, QS, 19.3, 2.2, .08, 2.55, tuer=True, teile=2)]
    lochwand(g, QS, 0, LS_, -.9, 2.97, eg, mat=WS, **KW)
    sockel(g, QS, 0, LS_, eg, y=.10, aus=.04, mat='SteinHell', rand=.20)


def portal(g, s):
    """Sandsteinportal: kannelierte Pilaster auf Sockeln, Blattkonsolen, Rosetten und Segmentgiebel mit den Wappen Bose und Gustedt"""
    w, y0 = QW, -.16
    o = Op(s, 1.36, -.6, 2.52)
    g.fenster(w, o, .34, frame=[(.12, 0), (.12, .10), (.04, .10), (0, .05), (0, -.02)], mat=RA, glas=None, sill=False, **KP)
    M = 'PutzGewand'                                               # Türblätter hellgelb gestrichen
    g.rect(w, o.a, o.b, y0, o.y1, -.28, M, **KT)
    for q in (-1, 1):
        x = s + q * .34
        for a, b in ((.08, .46), (.58, 1.28), (1.38, 1.66)):
            spiegelrahmen(g, w, x, .46, y0 + a, y0 + b, M, .03, -.28)
        g.scheibe(w, x, 2.17, [(.27, -.28), (.27, -.24), (.22, -.22), (.18, -.24), (.17, -.26)], 20, M, **KT)
        g.scheibe(w, x, 2.17, [(.17, -.262), (0, -.262)], 20, 'GlasHaus', **N0)
        for i in range(0 if lmlib.FLACH else 5):                   # Rankengitter
            a = i * 1.257 + .3
            g.tube('Eisen', [_r(w, x + r * math.cos(a + r * 7), 2.17 + r * math.sin(a + r * 7), -.245) for r in (.02, .06, .11, .165)], .008, 4, **N0)
    zugleiste(g, M, w, o.a, o.b, -.28, [(0, 1.68), (.05, 1.70), (.07, 1.80), (0, 1.83)], True, **KT)
    g.box(w, s - .03, s + .03, y0, 2.50, -.28, -.235, M, faces='flr', **KT)
    g.tube('Messing', [_r(w, s + .10, .95, -.20), _r(w, s + .10, 1.25, -.20)], .015, 5, **N0)
    g.box(w, o.a - .1, o.b + .1, -.8, y0, -.36, .10, 'Granit', faces='flrt', **N0)
    for q in (-1, 1):
        x = s + q * 1.0
        g.box(w, x - .27, x + .27, -.6, .10, 0, .28, 'SteinHell', faces='flrt', **KG)
        P = [(x - .22, 0), (x - .22, .16), (x + .22, .16), (x + .22, 0)]
        g.sweep(RA, P, [(.05, .10), (.05, .18), (.02, .22), (0, .28), (0, 2.92), (.03, 2.94)], w=w, caps=False, **KG)
        for i in range(0 if lmlib.GROB else 5):
            u = x - .16 + i * .08
            g.box(w, u - .022, u + .022, .34, 2.18, .16, .18, RA, faces='flrtb', **KP)
        volutenkonsole(g, w, x, 2.46, 2.93, .36, .30, .16, RA, KP)
        zier(g, w, 'ta_feston_t', x, 2.05, 2.52, .19, .26, KU)
        zugleiste(g, RA, w, x - .32, x + .32, 0, [(0, 2.93), (.30, 2.94), (.33, 2.98), (.36, 3.03), (0, 3.05)], True, **KG)
        g.box(w, x - .26, x + .26, 3.04, 3.36, 0, .22, RA, faces='flrt', **KG)
        for i in range(5):                                         # Rosette
            a = i * 1.2566 + math.pi / 2
            ballen(g, w, x + .075 * math.cos(a), 3.20 + .075 * math.sin(a), .062, .22, KU, n=8)
        ballen(g, w, x, 3.20, .045, .25, KU, n=8)
        zugleiste(g, RA, w, x - .30, x + .30, 0, [(0, 3.36), (.24, 3.37), (.27, 3.42), (.34, 3.48), (.42, 3.52), (.42, 3.60), (0, 3.62)], True, **KG)
    zugleiste(g, RA, w, s - .75, s + .75, 0, [(0, 2.93), (.07, 2.94), (.09, 3.03), (0, 3.05)], True, **KG)
    # Segmentgiebel
    R = (1.72 ** 2 + .82 ** 2) / (2 * .82)
    a1 = math.asin(1.72 / R)
    S = [a1 * (i / 9 - 1) for i in range(19)]
    bog = [(s + R * math.sin(a), 3.62 - R * math.cos(a1) + R * math.cos(a)) for a in S]
    g.sweep(RA, bog, [(0, 0), (0, .46), (-.05, .46), (-.09, .38), (-.17, .34), (-.20, .20), (-.28, .16), (-.32, .05), (-.36, 0)], w=w, plane='v', caps=True, **KG)
    g.sweep('Zink', bog, [(0, 0), (.02, 0), (.02, .48), (0, .48)], w=w, plane='v', caps=True, **N0)
    for a, b in zip(bog, bog[1:]):                                 # Giebelfeld
        g.poly(RA, [_r(w, a[0], 3.40, .05), _r(w, b[0], 3.40, .05), _r(w, b[0], max(b[1] - .3, 3.41), .05), _r(w, a[0], max(a[1] - .3, 3.41), .05)], n=vorn_(w, s), **KG)
    flaeche(g, w, s - .74, s + .74, 3.04, 3.42, 0, .05, KG, 'f', RA)
    # Wappenmantel, zwei ovale Schilde, Grafenkrone
    mt = [(-.50, 3.92), (-.56, 3.80), (-.50, 3.55), (-.44, 3.28), (-.22, 3.13), (0, 3.09), (.22, 3.13), (.44, 3.28), (.50, 3.55), (.56, 3.80), (.50, 3.92), (0, 3.98)]
    for d, k in ((.16, 1.0), (.20, .86)):
        g.poly('PutzRot', [_r(w, s + x * k, 3.54 + (y - 3.54) * k, d) for x, y in mt], n=vorn_(w, s), **KT)
        g.sweep('PutzRot', [(s + x * k, 3.54 + (y - 3.54) * k) for x, y in mt], [(0, d), (0, .04)], w=w, plane='v', closed=True, **KT)
    if not lmlib.FLACH:
        g.sweep(GO, [(s + x * 1.01, y) for x, y in mt[:11]], [(.02, .15), (.02, .19), (-.02, .19), (-.02, .15)], w=w, plane='v', caps=True, **KT)
    ballen(g, w, s - .20, 3.50, .27, .19, 'SprosseWeiss', (.72, 1.0), 14)
    ballen(g, w, s + .20, 3.50, .27, .19, GO, (.72, 1.0), 14)
    g.poly('Eisen', [_r(w, s + x, y, .345) for x, y in ((-.27, 3.60), (-.17, 3.68), (-.13, 3.40), (-.21, 3.30))], n=vorn_(w, s), **N0)
    for i in range(0 if lmlib.FLACH else 3):
        g.tube('Eisen', [_r(w, s + .11 + i * .08, 3.40, .345), _r(w, s + .11 + i * .08, 3.62 - abs(i - 1) * .03, .345)], .012, 4, **N0)
    g.sweep(GO, [(s - .30, .16), (s - .27, .30), (s + .27, .30), (s + .30, .16)], [(0, 3.86), (.03, 3.87), (.02, 3.90), (.05, 4.02), (.07, 4.03), (0, 4.05)], w=w, caps=True, **KT)
    for i in range(9):
        x = -.32 + i * .08
        ballen(g, w, s + x, 4.09 - .9 * x * x + .02, .042, .28, GO, n=7)
    return o


def west(g):
    ops = []
    for u, o in OGS:
        for s in (2.20, 4.80, 8.25, 11.0, 13.70, 16.35):
            ops += gewaende(g, QW, m_(s), 1.06, u, o)
    lochwand(g, QW, 0, LW_, 2.95, 11.6, ops, mat=WS, **KW)
    eg = [laden(g, QW, m_(1.90), 1.02, .15, 2.45), laden(g, QW, m_(4.65), 1.02, .15, 2.45), laden(g, QW, m_(8.05), 1.02, .15, 2.45), portal(g, m_(11.0)),
          laden(g, QW, m_(13.55), .82, .15, 2.40), laden(g, QW, m_(16.40), .92, -.28, 2.40, tuer=True)]
    lochwand(g, QW, 0, LW_, -1.0, 2.97, eg, mat=WS, **KW)
    sockel(g, QW, 0, LW_, eg, y=.05, aus=.04, mat='SteinHell', rand=.20)


def erker(g):
    """zweigeschossiger Erker mit vergoldetem Stuck: Girlanden, Rankenfriese, Tuchgehänge"""
    a, e = SE - BE, SE + BE
    P = [QS.xz(a, 0), QS.xz(a, TE), QS.xz(e, TE), QS.xz(e, 0)]
    z = Wand(P)
    V, L_, R_ = Wand([P[1], P[2]]), Wand([P[0], P[1]]), Wand([P[2], P[3]])
    H = ((4.69, 6.55, 6.75), (8.83, 10.70, 10.90))
    for w in (V, L_, R_):
        ops = []
        for u, k, o in H:
            if w is V:
                ops.append(fenster(g, w, BE, 1.48, u, o, 0, 'ohne', HB, 3, RA, bogen=.20, spal=4, reihen=(2, 2), quer=.50, tief=.14))
            else:
                ops.append(fenster(g, w, TE / 2 + .02, .40, u, o, 0, 'ohne', HB, 3, RA, bogen=.12, spal=1, reihen=(2, 2), quer=.50, tief=.12))
        lochwand(g, w, 0, w.L, 3.6, 11.6, ops, mat=RA, **KW)
        for j, (u, k, o) in enumerate(H):
            s, b = (BE, 1.30) if w is V else (TE / 2, .46)
            spiegelrahmen(g, w, s, b, u - .92 if j == 0 else u - .90, u - .24, RA, .04, 0)
            zugleiste(g, RA, w, 0, w.L, 0, [(0, u - .06), (.05, u - .05), (.06, u - .01), (0, u + .01)], False, **KP)
        if w is V:
            for x in (.20, w.L - .20):                             # flache Eckvorlagen mit Fußprofil
                for u, o in ((3.72, 6.92), (7.76, 11.08)):
                    flaeche(g, w, x - .19, x + .19, u, o, 0, .035, KP, 'flrt', RA)
                    flaeche(g, w, x - .21, x + .21, u + .26, u + .36, 0, .065, KP, 'flrtb', RA)
    for u, o in ((6.90, 7.00), (11.04, 11.13)):
        zugleiste(g, RA, z, 0, z.L, 0, [(0, u), (.04, u + .01), (.07, u + .07), (.07, o), (0, o + .02)], False, **KP)
    zugleiste(g, RA, z, 0, z.L, 0, [(0, 7.28), (.04, 7.30), (.06, 7.40), (.13, 7.46), (.22, 7.52), (.24, 7.60), (.27, 7.68), (0, 7.74)], False, **KG)
    zugleiste(g, 'Zink', z, 0, z.L, 0, [(.28, 7.67), (.28, 7.695), (0, 7.75)], False, **N0)
    # Fußgesims und nach unten zulaufende Konsole
    zugleiste(g, RA, z, 0, z.L, 0, [(-.68, 2.96), (-.66, 3.08), (-.42, 3.14), (-.30, 3.22), (-.20, 3.40), (-.05, 3.52), (.03, 3.54), (.05, 3.60), (.08, 3.66), (0, 3.72)], False, **KG)
    # Stuck
    for y, n in ((7.14, 'ta_ranke'), (11.32, 'ta_ranke')):
        for q in (-1, 1):
            zier(g, V, n, BE + q * .46, y - .11, y + .11, .01, .86, KU)
        ballen(g, V, BE, y, .10, .02, GO, (1.5, .9), 9)
        for q in (-1, 1):
            ballen(g, V, BE + q * .17, y - .03, .05, .02, GO, (1.7, .8), 7)
    for u, k, o in H:
        zier(g, V, 'ta_muschel', BE, o - .06, o + .22, .05, .40, KU)
        for q in (-1, 1):
            festons(g, V, BE + q * .56 - .40, BE + q * .56 + .40, o + .17, .20, .05, KU, 1)
            x = BE + q * .91
            for i in range(9 if not lmlib.GROB else 2):            # herabhängendes Fruchtgebinde
                t = i / 8 if not lmlib.GROB else i * .5
                r = .055 + .05 * math.sin(math.pi * min(1, t * 1.15 + .05))
                ballen(g, V, x + (.025 if i % 2 else -.025), o + .02 - 1.12 * t, r, .035, KU, (1.0, 1.35), 7)
            ballen(g, V, x, o + .10, .075, .05, GO, (1.35, .8), 7)
            ballen(g, V, x - q * .16, o + .17, .045, .05, GO, (1.6, .8), 7)
        for w in (L_, R_):
            for i in range(0 if lmlib.GROB else 7):
                ballen(g, w, TE / 2 + .25 * (1 if w is L_ else -1), o + .02 - 1.0 * i / 6, .06, .01, KU, (.9, 1.35), 6)
    festons(g, V, BE - .50, BE + .50, 8.46, .34, .045, KU, 1)
    for q in (-1, 1):
        for i in range(4):
            ballen(g, V, BE + q * (.50 - .04 * (i % 2)), 8.46 - .10 * i, .045, .045, GO, (.8, 1.4), 7)
    for i in range(0 if lmlib.FLACH else 14):                      # goldenes Monogramm im unteren Feld
        u, v = i / 14 * math.tau, (i + 1) / 14 * math.tau
        g.tube(GO, [_r(V, BE + .26 * math.sin(2 * c), 4.10 + .20 * math.sin(3 * c + .6), .075) for c in (u, (u + v) / 2, v)], .016, 4, **KT)
    for q in (-1, 1):
        zier(g, V, 'ta_ranke', BE + q * .44, 3.88, 4.32, .04, .40, KU)


def gesims(g):
    """Kranzgesims, das um den Erker läuft, mit Rinne"""
    a, e = SE - BE, SE + BE
    pr = [(0, 11.06), (.05, 11.08), (.06, 11.18), (.12, 11.22), (.14, 11.32), (.28, 11.42), (.42, 11.50), (.44, 11.60), (0, 11.64)]
    P = [QW.xz(0, 0), QW.xz(LW_, 0), QS.xz(a, 0), QS.xz(a, TE), QS.xz(e, TE), QS.xz(e, 0), QS.xz(LS_, 0)]
    z = Wand(P)
    zugleiste(g, RA, z, 0, z.L, 0, pr, True, **KG)
    zugleiste(g, 'Zink', z, 0, z.L, 0, [(.42, 11.60), (.52, 11.58), (.58, 11.64), (.59, 11.73), (.56, 11.73), (.51, 11.65), (.42, 11.66)], True, **N0)
    f = lambda s, d, y: _r(QS, s, y, d)                            # Blechhaube über dem Erker
    c, y1 = .50, 13.0
    t1 = PS.t(y1)
    poly(g, 'Zink', [f(a - c, TE + c, 11.68), f(e + c, TE + c, 11.68), f(e - .1, -t1, y1), f(a + .1, -t1, y1)], **N0)
    for q, x0, x1 in ((-1, a - c, a + .1), (1, e + c, e - .1)):
        poly(g, 'Zink', [f(x0, TE + c, 11.68), f(x1, -t1, y1), f(x0, -PS.t(11.72), 11.70)], **N0)


def dach_(g):
    D_ = 'BiberNeu'
    dach(g, QS, 0, LS_, PS, D_, links=grat)
    dach(g, QW, 0, LW_, PW, D_, rechts=gratw)
    p = treff(QS, 5.5, QW, 4.1)
    first(g, _r(QS, grat(-.45), 11.78, .45), (p[0], YF + .02, p[1]), D_)
    # Hofseite: steile Ziegelfläche bis zum Fensterband, darunter Blechdach
    kw = lambda t: 4.1 + (YF - PSR.y(t)) / 1.5
    dach(g, QS, 0, LS_, PSR, D_, links=lambda t: lage(QS, treff(QS, t, QW, kw(t))))
    r1 = 4.1 + (YF - 15.45) / 1.5
    PWR, PWN = Profil((4.1, YF), (r1, 15.45)), Profil((4.1, YF), (8.55, 11.75))
    ks = lambda t: 5.5 + (YF - PWR.y(t)) * 2.8 / (YF - 15.45)
    dach(g, QW, 2.6, LW_, PWR, D_, rechts=lambda t: lage(QW, treff(QS, ks(t), QW, t)))
    dach(g, QW, 0, 2.6, PWN, D_)
    n, m = (lambda s, t: innen(QS, s, t)), (lambda s, t: innen(QW, s, t))
    e0 = treff(QS, 11.2, QW, 8.2)
    deck(g, 'Zink', [n(LS_, 8.25), n(LS_, 11.35), e0, treff(QS, 8.25, QW, r1 - .05)], 15.30, age=.3, ash=0)
    deck(g, 'Zink', [m(2.6, r1 - .05), treff(QS, 8.25, QW, r1 - .05), e0, m(2.6, 8.35)], 15.28, age=.3, ash=0)
    v = Wand([m(2.6, 8.35), m(2.6, r1)])
    g.poly('Zink', [_r(v, 0, 12.0, 0), _r(v, 0, 15.3, 0), _r(v, v.L, 15.45, 0)], n=(-QW.t[0][0], 0, -QW.t[0][1]), **N0)
    # Fensterbänder und Hofwände
    for w, t, a, e in ((QS, 11.2, lage(QS, e0), LS_ - .3), (QW, 8.2, 2.6, lage(QW, e0))):
        b = Wand([innen(w, e, t), innen(w, a, t)])
        k = max(2, int(b.L / 1.35))
        f = b.L / k
        ops = [fenster(g, b, f * (i + .5), .92, 13.35, 14.85, 0, 'glatt', HB, 3, RA, .12, spal=2, reihen=(1, 1), quer=.7) for i in range(k)]
        lochwand(g, b, 0, b.L, 12.6, 15.24, ops, mat=RA, **KW)
        zugleiste(g, 'Zink', b, 0, b.L, 0, [(.02, 15.16), (.24, 15.18), (.26, 15.30), (0, 15.32)], True, **N0)
    h0 = treff(QS, 11.95, QW, 8.75)
    for w, t, T, a, e in ((QS, 11.2, 11.95, lage(QS, h0), LS_), (QW, 8.2, 8.75, 0, lage(QW, h0))):
        poly(g, D_, [_r(w, a, 13.0, -t + .02), _r(w, e, 13.0, -t + .02), _r(w, e, 12.0, -T - .25), _r(w, a, 12.0, -T - .25)], age=.1, ash=0)
        b = Wand([innen(w, e, T), innen(w, a, T)])
        k = max(2, int(b.L / 2.3))
        ops = []
        for i in range(k):
            for u, o in ((.95, 2.45),) + OGS:
                ops += gewaende(g, b, b.L * (i + .5) / k, 1.0, u, o)
        lochwand(g, b, 0, b.L, -.6, 12.05, ops, mat=WS, **KW)
        traufe(g, b, 0, b.L, 12.0, 0, RA, .36, .22)
    # Gauben und Schornsteine
    for i in range(7):
        schleppgaube(g, QS, 5.3 + 2.37 * i, -.55, 12.72, .78, 1.10, PS)
    for s in (5.65, 9.0, 11.8, 14.5, 17.0):
        schleppgaube(g, QW, m_(s), -.35, 12.78, .78, 1.10, PW)
    rundkamin(g, QS, 7.2, 6.2, 16.8, 20.35)
    rundkamin(g, QS, 15.75, 6.2, 16.8, 20.35)
    rundkamin(g, QW, m_(12.4), 4.9, 16.6, 20.0)


def giebel(g):
    """Ostgiebel mit geschweifter Straßenseite und Zapfen, Nordgiebel mit aufgemalten Fenstern"""
    n = lambda t, y, s=LS_, k=0: _r(QS, s, y, -t)
    K = [(0, 11.66), (.45, 11.95), (1.05, 12.62), (1.65, 13.35), (2.20, 14.18), (2.80, 15.15), (3.37, 16.15), (3.95, 17.20), (4.45, 18.05), (4.75, 18.42), (5.75, 18.42), (8.6, 15.55), (11.9, 12.25)]
    v = Wand([QS.xz(LS_, 0), QS.xz(LS_, -11.9)])
    N_ = (QS.t[0][0], 0, QS.t[0][1])
    for q, s in ((1, LS_), (-1, LS_ - .30)):
        for (t0, y0), (t1, y1) in zip(K, K[1:]):
            u = 11.0 if q > 0 else 11.5
            P = [(t0, u), (t0, y0), (t1, y1), (t1, u)]
            g.poly(WS, [n(t, y, s) for t, y in P], n=(N_[0] * q, 0, N_[2] * q), **KW)
    for (t0, y0), (t1, y1) in zip(K, K[1:]):                       # Blechabdeckung
        g.poly('Zink', [n(t0, y0 + .04, LS_ + .05), n(t1, y1 + .04, LS_ + .05), n(t1, y1 + .04, LS_ - .36), n(t0, y0 + .04, LS_ - .36)], n=(0, 1, 0), **N0)
        g.poly('Zink', [n(t0, y0 - .05, LS_ + .05), n(t1, y1 - .05, LS_ + .05), n(t1, y1 + .04, LS_ + .05), n(t0, y0 + .04, LS_ + .05)], n=N_, **N0)
    for t in (4.75, 5.80):
        g.scheibe(v, t, 15.30, [(.30, .0), (.30, .03), (.23, .03), (.21, -.10)], 18, RA, **KP)
        g.scheibe(v, t, 15.30, [(.22, .012), (0, .012)], 18, 'GlasHaus', **N0)
    c = QS.xz(LS_ - .15, -5.25)
    R = [(c[0] + x, c[1] + z) for x, z in ((-.27, -.27), (.27, -.27), (.27, .27), (-.27, .27))]
    R = R if flaeche2(R) < 0 else R[::-1]
    g.sweep(WS, R, [(.10, 18.38), (.10, 18.52), (0, 18.56), (0, 19.02), (.08, 19.06), (.10, 19.16), (-.10, 19.22)], closed=True, **KT)
    g.lathe(RA, c, [(.26, 19.18), (.14, 19.24), (.10, 19.30), (.20, 19.40), (.27, 19.55), (.26, 19.72), (.18, 19.88), (.07, 19.98), (0, 20.0)], 12, **KT)
    # Nordgiebel über der Durchfahrt zum Hof
    w = Wand([E_(G1), E_(G0)])
    L = w.L
    lad = 'PutzSand'
    X = (2.1, 4.1, 6.1)
    ops = []
    for x in X:
        for u, o in OGS:
            q = Op(L - x, .98, u, o)
            g.fenster(w, q, .05, frame=None, mat=RA, glas=None, sill=False, **KP)
            g.rect(w, q.a, q.b, u, o, -.045, lad, **KP)
            for b in ((q.a, q.a + .07), (q.b - .07, q.b), (q.c - .04, q.c + .04)):
                g.box(w, b[0], b[1], u, o, -.045, -.02, 'PutzGreige', faces='flr', **N0)
            for y in (u, u + (o - u) * .28, u + (o - u) * .56, u + (o - u) * .78, o - .06):
                g.box(w, q.a, q.b, y, y + .055, -.045, -.022, 'PutzGreige', faces='ftb', **N0)
            ops.append(q)
    lochwand(g, w, 0, L, -1.0, 11.72, ops, mat=WS, **KW)
    f = L - 4.1
    d_ = vorn_(w, 1)
    for a, b, y0, y1 in ((0, f, 11.72, YF), (f, L, YF, 11.72)):
        for i in range(4):
            s0, s1 = a + (b - a) * i / 4, a + (b - a) * (i + 1) / 4
            h = lambda s: y0 + (y1 - y0) * (s - a) / (b - a)
            g.poly(WS, [_r(w, s0, 11.70, 0), _r(w, s1, 11.70, 0), _r(w, s1, h(s1), 0), _r(w, s0, h(s0), 0)], n=d_, **KW)
        g.sweep('Zink', [(a, y0 + .02), (b, y1 + .02)], [(.05, -.30), (.09, -.30), (.09, .05), (0, .05)], w=w, plane='v', caps=True, **N0)


def bau():
    g = Geo()
    sued(g)
    west(g)
    erker(g)
    gesims(g)
    dach_(g)
    giebel(g)
    rohr(g, QS, .55, -.1, 11.4, .09, .05)
    rohr(g, QS, LS_ - .22, -.1, 11.4, .09, .05)
    rohr(g, QW, .30, -.3, 11.4, .09, .05)
    kasten(g, [E_(A), E_(BN), innen(QS, LS_, 11.9), treff(QS, 11.9, QW, 8.7), E_(G1), E_(G0)], -.8, 11.7)
    return g


def strahler():
    return []
