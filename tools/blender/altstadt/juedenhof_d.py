"""Hotelneubau zwischen Schössergasse, Rosmaringasse, Jüdenhof und Sporergasse: glatte Putzfassade mit französischen Fenstern, Kastengauben und Loggien.

Grundriss LoD2, Achsen und Höhen der West- und Südseite aus angepassten Aufnahmen, Dächer nach dem Oberflächenmodell. Sporergasse und Hof ohne Foto.
"""
from jhlib import *
from jhlib import _r

OX, OZ, OY = 594.0, -108.0, 0.0
INFO = {"file": "juedenhof_d.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Neubau am Jüdenhof: Grundriss LoD2, West- und Südseite aus angepassten Aufnahmen, Dächer nach dem Oberflächenmodell, Sporergasse und Hof sinngemäß."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
FW, FS, FK, FO, FN = Wand([E_(WG), E_(W2)]), Wand([E_(W2), E_(S1)]), Wand([E_(S1), E_(S2)]), Wand([E_(S2), E_(E0)]), Wand([E_(N10), E_(N30)])
HE, GR, DA, HO, GO = 'PutzHell', 'PutzGrau', 'Schiefer', 'RahmenGrau', 'Messing'
OGS = ((4.19, 6.85), (7.51, 10.08), (10.81, 13.45), (14.15, 16.38))
FUG = (6.90, 10.13, 13.64)
XW = [1.39 + 2.345 * k for k in range(7)]
XS = [3.06, 5.17, 7.35] + [11.73 + 1.97 * k for k in range(11)]
XK = [.97, 3.50, 9.40]
PW, PS = Profil((-.02, 17.42), (6.80, 26.10)), Profil((-.02, 17.42), (6.20, 25.34))
YT = 17.40


def fugen(g, w, s0, s1):
    """schmale Schattenfugen zwischen den Geschossen, Attikablech"""
    for y in FUG:
        zugleiste(g, HO, w, s0, s1, 0, [(0, y - .035), (.045, y - .03), (.045, y + .01), (0, y + .02)], True, **N0)
    zugleiste(g, HO, w, s0, s1, 0, [(.03, YT - .03), (.05, YT - .02), (.05, YT + .06), (-.12, YT + .07)], True, **N0)
    zugleiste(g, GR, w, s0, s1, 0, [(0, 3.94), (.06, 3.96), (.06, 4.08), (0, 4.10)], True, **KP)


def blechgaube(g, w, s, b, y0, y1, t, pr, tief=.20, hoehe=None):
    """bündige Kastengaube: weiße Wangen und Stirn, dünner grauer Deckel, bodentiefes Fenster"""
    a, e, d = s - b / 2, s + b / 2, -t
    o = offen(g, w, s, b - .46, y0 + .06, y1 - .16, d, HE, HO, tief)
    g.panel(w, a, e, y0 - .1, y1, [o], d, HE, **KP)
    tu, to = max(t, pr.t(max(y0 - .1, pr.Y[0]))) + .2, pr.t(y1) + .15
    for q, x in ((-1, a), (1, e)):
        g.poly(HE, [_r(w, x, y0 - .1, d), _r(w, x, y1, d), _r(w, x, y1, -to), _r(w, x, y0 - .1, -tu)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    c = .06
    g.poly(HO, [_r(w, a - c, y1 + .08, d + c), _r(w, e + c, y1 + .08, d + c), _r(w, e + c, y1 + .10, -to), _r(w, a - c, y1 + .10, -to)], n=(0, 1, 0), **N0)
    g.sweep(HO, [(a - c, -to), (a - c, d + c), (e + c, d + c), (e + c, -to)], [(-.06, y1 - .005), (0, y1), (0, y1 + .08)], w=w, caps=False, **N0)


def schlitz(g, w, a, e, y0, y1, mat, tief=.35, n=2, glas=True, tuer=False):
    """Öffnung im Erdgeschoss: verglast oder mit Messingblech ausgekleidet"""
    o = Op((a + e) / 2, e - a, y0 if not tuer else -.4, y1)
    g.fenster(w, o, tief + .03, frame=None, mat=mat, glas=None, sill=False, **KP)
    u = y0 + (.02 if tuer else 0)
    if glas:
        g.raum = 4
        for i in range(n):
            f = (e - a) / n
            g.fenster(w, Op(a + f * (i + .5), f, u, y1), tief, frame=None, mat=HO, cols=1, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=HO, sill=False, **N0)
        g.raum = 0
    else:
        g.rect(w, a, e, y0, y1, -tief, mat, **N0)
    if tuer:
        g.box(w, a, e, -.5, y0, -tief - .03, .02, 'Granit', faces='ft', **N0)
    return o


def west(g):
    w = FW
    ops = [offen(g, w, s, 1.0, u, o, 0, HE, HO) for s in XW for u, o in OGS]
    lochwand(g, w, 0, w.L, 4.02, YT, ops, mat=HE, **KW)
    fugen(g, w, 0, w.L)
    # Durchgang zum Hof, Schaufenster zwischen Messingblechen, Eingang nahe der Ecke
    eg = [schlitz(g, w, .45, 3.30, .22, 3.17, GR, 3.0, 3, True, True), schlitz(g, w, 4.05, 6.95, 1.08, 2.76, GR, .30, 2), schlitz(g, w, 7.4, 9.6, 1.08, 2.76, GR, .30, 2),
          schlitz(g, w, 10.5, 11.5, .40, 3.20, GO, .22, 1, False, True), schlitz(g, w, 11.6, 16.15, .42, 3.20, GR, .60, 4, True, True)]
    lochwand(g, w, 0, w.L, -.8, 4.04, eg, mat=GR, **KW)
    for s in XW:
        blechgaube(g, w, s, 1.30, YT + .02, 19.75, 0, PW)
    for k in range(4):
        blechgaube(g, w, 2.54 + 2.345 * k, 1.30, 20.55, 22.82, 2.45, PW)


def sued(g):
    w = FS
    ops = [offen(g, w, s, 1.04, u, o, 0, HE, HO) for s in XS for u, o in OGS]
    for u, o in OGS:                                               # Blindfeld zwischen dritter und vierter Achse
        q = Op(9.62, 1.10, u + .02, o)
        g.fenster(w, q, .05, frame=None, mat=HE, glas=None, sill=False, **KP)
        g.rect(w, q.a, q.b, q.y0, q.y1, -.045, HE, **KP)
        ops.append(q)
    lochwand(g, w, 0, w.L, 4.02, YT, ops, mat=HE, **KW)
    fugen(g, w, 0, w.L)
    eg = [schlitz(g, w, 1.55, 4.25, .60, 3.12, GR, .90, 2, True, True), schlitz(g, w, 4.85, 5.80, .60, 3.12, GO, .10, 1, False), schlitz(g, w, 5.86, 8.05, .60, 3.12, GR, .30, 2, True, True),
          schlitz(g, w, 8.12, 9.50, .60, 3.12, GO, .10, 1, False), schlitz(g, w, 18.35, 20.35, .60, 3.12, GR, .55, 2, True, True), schlitz(g, w, 20.45, 21.55, .60, 3.12, GO, .10, 1, False)]
    for a in (21.62, 24.72, 27.82):
        eg += [schlitz(g, w, a, a + 1.95, .72, 3.12, GR, .22, 1), schlitz(g, w, a + 2.02, a + 3.02, .60, 3.12, GO, .10, 1, False)]
    eg.append(schlitz(g, w, 33.2, 34.2, .60, 2.85, GO, .16, 1, False, True))
    lochwand(g, w, 0, w.L, -.8, 4.04, eg, mat=GR, **KW)
    zugleiste(g, GO, w, 18.2, 31.0, 0, [(0, 3.12), (.03, 3.13), (.03, 3.36), (0, 3.37)], True, **N0)
    zugleiste(g, GO, w, 1.4, 9.6, 0, [(0, 3.12), (.03, 3.13), (.03, 3.36), (0, 3.37)], True, **N0)
    for i, s in enumerate(XS):
        if i:
            blechgaube(g, w, s, 1.30, YT + .02, 19.75, 0, PS)
        if i > 2:
            blechgaube(g, w, s, 1.30, 20.55, 22.82, 2.45, PS)


def ecke(g):
    """abgeknickter Südostteil: Achsen bis in das bündige Dachgeschoss, Loggien zum Jüdenhof"""
    w = FK
    ops = [offen(g, w, s, 1.25, u, o, 0, HE, HO) for s in XK for u, o in OGS] + [offen(g, w, s, 1.5, 17.62, 19.75, 0, HE, HO, .3) for s in (1.4, 4.0, 8.9)]
    lochwand(g, w, 0, w.L, 4.02, 20.24, ops, mat=HE, **KW)
    fugen(g, w, 0, w.L)
    eg = [schlitz(g, w, .7, 6.1, .55, 3.05, GR, .45, 4, True, True), schlitz(g, w, 7.0, 10.6, .50, 3.05, GR, .45, 3, True, True)]
    lochwand(g, w, 0, w.L, -.8, 4.04, eg, mat=GR, **KW)
    v = FO
    lo = []
    for (u, o), (a, e) in zip(OGS + ((17.62, 19.75),), ((.55, 4.35), (.45, 3.20), (1.15, 4.65), (.55, 3.60), (.80, 4.20))):
        q = Op((a + e) / 2, e - a, u, min(o, u + 2.35))
        g.fenster(v, q, 1.7, frame=None, mat=HE, glas=None, sill=False, **KP)
        g.raum = 3
        n = 3
        for i in range(n):
            f = (e - a) / n
            g.fenster(v, Op(a + f * (i + .5), f, u + .03, q.y1), 1.62, frame=None, mat=HO, cols=1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=HO, sill=False, **N0)
        g.raum = 0
        deck(g, 'SteinPlatte', [v.xz(a, 0), v.xz(e, 0), v.xz(e, -1.66), v.xz(a, -1.66)], u + .02, age=.3, ash=0)
        g.rect(v, a + .02, e - .02, u + .08, u + 1.05, -.04, 'GlasMatt', **N0)
        g.box(v, a, e, u + 1.05, u + 1.09, -.07, -.02, HO, faces='ftb', **N0)
        lo.append(q)
    lochwand(g, v, 0, v.L, 4.02, 20.24, lo, mat=HE, **KW)
    fugen(g, v, 0, v.L)
    eg = [schlitz(g, v, .7, 4.5, .28, 3.05, GR, .45, 3, True, True)]
    lochwand(g, v, 0, v.L, -.8, 4.04, eg, mat=GR, **KW)
    # flaches Dach mit Glasgeländer, dahinter das zurückgesetzte Satteldach
    P = [E_(S1), E_(S2), E_(E0)]
    d = Wand(P)
    zugleiste(g, HO, d, 0, d.L, 0, [(.03, 20.18), (.05, 20.19), (.05, 20.30), (-.30, 20.32), (-.30, 20.10)], True, **N0)
    for a, b in zip(P, P[1:]):
        s = Wand([a, b])
        g.rect(s, .15, s.L - .15, 20.32, 21.30, -.10, 'GlasBrust', **N0)
        g.box(s, .15, s.L - .15, 21.28, 21.33, -.13, -.07, HO, faces='ftb', **N0)
    deck(g, 'Dachbahn', [E_(S1), E_(S2), E_(E0), innen(FO, FO.L, 14.0), innen(FK, 0, 6.8)], 20.22, age=.4, ash=0)
    q = Wand([innen(FK, 0, 6.8), E_(S1)])
    g.rect(q, 0, q.L, 17.3, 20.24, 0, HE, **KW)
    x = Wand([E_(E0), innen(FO, FO.L, 2.0)])
    P = [innen(FK, .3, 3.6), innen(FK, 7.9, 3.6), innen(FO, FO.L - .02, 4.2)]
    for i in range(2):
        s = Wand([P[i], P[i + 1]])
        n = max(1, int(s.L / 2.4))
        o = [offen(g, s, s.L * (k + .5) / n, 1.5, 20.40, 22.50, 0, HE, HO, .2, 2, 0) for k in range(n)]
        lochwand(g, s, 0, s.L, 20.2, 23.45, o, mat=HE, **KW)
        zugleiste(g, HO, s, 0, s.L, 0, [(.03, 23.36), (.06, 23.38), (.06, 23.50), (-.30, 23.52), (-.30, 23.3)], True, **N0)
    s = Wand([innen(FS, FS.L - .3, 9.6), P[0]])
    g.rect(s, 0, s.L, 17.3, 23.45, 0, HE, **KW)
    deck(g, 'Dachbahn', [P[0], P[1], P[2], innen(FO, FO.L, 14.0), innen(FS, FS.L - .3, 13.6)], 23.42, age=.4, ash=0)


def dach_(g):
    hw, hs = (lambda t: schnitt_s(FW, FS, t)), (lambda t: schnitt_s(FS, FW, t))
    dach(g, FW, 0, FW.L, PW, DA, rechts=hw)
    dach(g, FS, 0, FS.L, PS, DA, links=hs)
    dach(g, FS, 0, 0, Profil((6.20, 25.34), (6.80, 26.10)), DA, links=hs, rechts=lambda t: hs(6.8) + 6.8 - t)
    first(g, _r(FW, hw(0), 17.46, 0), _r(FW, hw(6.8), 26.12, -6.8), DA)
    # Rückseiten: Westflügel fällt zum Hof, Südflügel mit flachem Technikgeschoss
    RW, RS = Profil((6.80, 26.10), (13.9, 17.35)), Profil((6.20, 25.34), (8.6, 23.2))
    dach(g, FW, 0, FW.L, RW, DA, rechts=lambda t: hw(6.8))
    n = lambda s, t: innen(FS, s, t)
    g_ = 14.0
    dach(g, FS, hs(6.2), FS.L, RS, DA)
    sm = 27.0                                                      # dahinter ist das Dach ein Geschoss niedriger
    deck(g, 'Dachbahn', [n(hs(6.8), 8.5), n(sm, 8.5), n(sm, 12.2), n(hs(6.8), 12.2)], 23.15, age=.4, ash=0)
    hofwand(g, [n(sm, 12.2), n(hs(6.8), 12.2)], 17.25, 23.2, ((17.6, 19.6), (20.5, 22.4)), HE, 2.3, 1.2)
    deck(g, 'Dachbahn', [n(sm - .1, 8.5), n(FS.L + .4, 8.5), n(FS.L + .4, 15.0), n(sm - .1, 15.0)], 20.25, age=.4, ash=0)
    hofwand(g, [n(FS.L, 8.6), n(sm, 8.6)], 20.2, 23.22, ((20.6, 22.5),), HE, 2.3, 1.2)
    v = Wand([n(sm, 8.6), n(sm, 12.2)])
    g.rect(v, 0, v.L, 20.2, 23.2, 0, HE, **KW)
    v = Wand([n(sm, 15.0), n(sm, 12.2)])
    g.rect(v, 0, v.L, 17.2, 20.3, 0, HE, **KW)
    hofwand(g, [n(FS.L + .4, 15.0), n(sm, 15.0)], 4.4, 20.4, ((5.6, 7.4), (8.8, 10.6), (12.0, 13.8), (15.2, 17.0), (18.0, 19.6)), HE, 2.3, 1.1)
    hofwand(g, [n(sm, 15.4), n(12.0, 15.4)], 4.4, 17.5, ((5.6, 7.4), (8.8, 10.6), (12.0, 13.8), (15.0, 16.7)), HE, 2.3, 1.1)
    hofwand(g, [innen(FW, 6.2, 13.9), innen(FW, -.4, 13.9)], 4.4, 17.4, ((5.6, 7.4), (8.8, 10.6), (12.0, 13.8), (15.0, 16.7)), HE, 2.2, 1.1)
    v = Wand([n(hs(6.8), 12.2), n(hs(6.8), 6.8)])
    g.rect(v, 0, v.L, 17.2, 23.2, 0, HE, **KW)
    deck(g, 'Dachbahn', [n(12.0, 12.1), n(sm, 12.1), n(sm, 15.4), n(12.0, 15.4)], 17.3, age=.4, ash=0)
    seitenwand(g, FS, FS.L, PS, HE, 1, 17.0)
    seitenwand(g, FW, 0, PW, HE, -1, 17.0)


def sporergasse(g):
    """Neubau an der Sporergasse: helle Putzfront mit gerahmten französischen Fenstern und Kastengauben"""
    w = FN
    X = [1.35 + 2.16 * k for k in range(9)]
    H = ((4.75, 7.05), (8.05, 10.45), (11.30, 13.55), (14.15, 16.0))
    ops = []
    for s in X:
        for u, o in H:
            q = offen(g, w, s, 1.06, u, o, 0, WE, 'FensterBraun', .20, 2, 0)
            ops.append(q)
            band(g, w, q.a, q.b, u, o, .15, WE, .035)
            for i in range(5):
                g.box(w, q.a, q.b, u + .12 + i * .20, u + .15 + i * .20, -.05, -.02, 'Eisen', faces='ftb', **N0)
    lochwand(g, w, 0, w.L, 3.9, 17.0, ops, mat='PutzCreme', **KW)
    traufe(g, w, 0, w.L, 17.02, 0, WE, .42, .26)
    zugleiste(g, 'SteinHell', w, 0, w.L, 0, [(0, 3.72), (.06, 3.74), (.10, 3.86), (.10, 3.98), (0, 4.02)], True, **KG)
    eg = [schlitz(g, w, s - .62, s + .62, -.05 if k in (2, 6) else .42, 3.02, 'SteinHell', .26, 1, True, k in (2, 6)) for k, s in enumerate(X)]
    lochwand(g, w, 0, w.L, -1.0, 3.92, eg, mat='SteinHell', **KW)
    pr = Profil((-.24, 17.04), (4.90, 23.30))
    dach(g, w, 0, w.L, pr, 'BiberNeu')
    for s in X:
        blechgaube(g, w, s, 1.34, 17.22, 19.55, -.02, pr)
    rs = Profil((4.90, 23.30), (10.2, 17.0))
    dach(g, w, 0, w.L + 4.0, rs, 'BiberNeu')
    for s in (4.6, 10.6, 16.4):
        kamin(g, w, s, 4.9, 22.3, 24.9, .55, .42, HE)
    seitenwand(g, w, 0, Profil((-.24, 17.04), (4.90, 23.30), (10.2, 17.0)), HE, -1, 14.0)


def band(g, w, a, e, u, o, b, mat, d=.03):
    for r in ((a - b, a, u - b, o + b), (e, e + b, u - b, o + b), (a, e, o, o + b), (a, e, u - b, u - .05)):
        flaeche(g, w, *r, 0, d, KP, 'flrtb', mat)


def hof(g):
    """überdachter Hof mit Glaspyramide, dahinter der dreigeschossige Hofbau"""
    R = [E_(p) for p in ((588.6, -118.6), (604.8, -118.6), (604.6, -108.4), (589.6, -110.6))]
    deck(g, 'Dachbahn', [E_(p) for p in ((585.6, -121.0), (606.4, -121.0), (606.4, -104.0), (585.6, -109.0))], 4.70, age=.4, ash=0)
    P = [E_(p) for p in ((592.6, -116.4), (601.0, -116.4), (601.0, -111.6), (592.6, -111.6))]
    c, d = E_((595.0, -114.0)), E_((598.6, -114.0))
    f3 = lambda p, y: (p[0], y, p[1])
    for a, b in zip(P, P[1:] + P[:1]):
        g.rect(Wand([a, b]) if flaeche2(P) < 0 else Wand([b, a]), 0, math.dist(a, b), 4.68, 5.05, 0, HO, **N0)
    for q in ([P[0], P[1], d, c], [P[1], P[2], d], [P[2], P[3], c, d], [P[3], P[0], c]):
        Y = [5.05, 5.05] + [6.5] * (len(q) - 2)
        poly(g, 'GlasDach', [f3(p, y) for p, y in zip(q, Y)], age=0, ash=0)
        m = 6
        for i in range(m + 1):                                     # Sprossen
            a = np.array(f3(q[0], 5.07)) + (np.array(f3(q[1], 5.07)) - np.array(f3(q[0], 5.07))) * i / m
            z0, z1 = np.array(f3(q[-1], 6.52)), np.array(f3(q[2], 6.52))
            if not lmlib.FLACH:
                g.tube(HO, [tuple(a), tuple(z0 + (z1 - z0) * i / m)], .03, 4, **N0)
    # Hofbau im Norden
    a, b, c_, d_ = [E_(p) for p in ((587.6, -127.4), (605.0, -124.8), (604.8, -118.4), (587.6, -118.4))]
    deck(g, 'Dachbahn', [a, b, c_, d_], 13.25, age=.4, ash=0)
    hofwand(g, [d_, c_], 4.4, 13.5, ((5.4, 7.4), (8.6, 10.6)), HE, 2.4, 1.2)
    n = lambda s, t: innen(FN, s, t)
    hofwand(g, [n(FN.L, 10.2), n(0, 10.2)], 13.0, 17.1, ((13.8, 15.8),), HE, 2.4, 1.1)
    # niedriger Anschluss hinter dem Dinglingerhaus
    A = [E_(p) for p in ((604.6, -124.6), (611.6, -124.6), (611.4, -117.8), (604.6, -117.8))]
    deck(g, 'Dachbahn', A, 15.4, age=.4, ash=0)
    hofwand(g, [A[0], A[3]], 4.4, 15.6, ((5.6, 7.4), (8.8, 10.6), (12.0, 13.8)), HE, 2.4, 1.1)
    kasten(g, R, -.4, 4.7)
    kasten(g, [a, b, c_, d_], -.4, 13.2)


def bau():
    g = Geo()
    west(g)
    sued(g)
    ecke(g)
    dach_(g)
    sporergasse(g)
    hof(g)
    n = lambda w, s, t: innen(w, s, t)
    kasten(g, [E_(WG), E_(W2), E_(S1), n(FS, FS.L, 13.5), n(FS, 13.8, 13.5), n(FW, 0, 13.8)], -.4, 19.0)
    kasten(g, [E_(S1), E_(S2), E_(E0), n(FO, FO.L, 13.0), n(FS, FS.L, 13.5)], -.4, 20.2)
    kasten(g, [E_(N10), E_(N30), n(FN, FN.L, 10.0), n(FN, 0, 10.0)], -.6, 19.0)
    return g


def strahler():
    return []
