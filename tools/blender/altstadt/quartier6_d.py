"""Neumarkt 13 Ecke Frauenstraße: cremeweißes klassizistisches Eckhaus mit Gussbalkonen, Karyatiden und zurückgesetztem Attikageschoss, dazu die graue Durchfahrt.

Grundriss LoD2, beide Fronten aus entzerrten Schrägfotos mit gemeinsamer Kamera, Höhen am Oberflächenmodell festgemacht, Dach nach dem Oberflächenmodell.
"""
from vilib import *
from vilib import _r
from johanneum import volutenkonsole

OX, OZ, OY = 687.0, -56.0, 0.0
INFO = {"file": "quartier6_d.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Neumarkt 13: Grundriss LoD2, Gliederung aus entzerrten Schrägfotos, Dach und Höhen nach dem Oberflächenmodell."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
WS = 'PutzKur'
NW_, FW = Wand([E_(SO), E_(N14)]), Wand([E_(F35), E_(SO)])
EW = Wand([E_(F35), E_(SO), E_(N14)])
HINT = [E_((679.1, -59.3)), E_((678.7, -59.2))]                   # Rückwand
XN = [7.1 + 2.55 * i for i in range(-2, 3)]
XF = [FW.L - 1.75 - 2.4 * i for i in range(6, -1, -1)]
PN = [7.1 + 2.55 * (i - .5) for i in range(-2, 4)]                 # Pfeiler am Neumarkt
PF = [FW.L - 1.75 - 2.4 * (i - .5) for i in range(7, -1, -1)]
YB1, YB2 = 5.96, 10.63                                             # Balkonböden


def fassade(g, w, X, balkone):
    """drei Obergeschosse zwischen Doppellisenen"""
    ops = []
    for s in X:
        for y0, y1, r in ((YB1, 9.30, (3, 2)), (YB2, 13.80, (3, 2)), (16.12, 17.80, (2, 2))):
            ops.append(fenster(g, w, s, 1.15, y0, y1, 0, 'glatt', HW, 3, WS, .24, spal=2, reihen=r, quer=.66, tief=.24))
        flaeche(g, w, s - .92, s + .92, 9.54, 9.66, 0, .09, KG, 'flrtb', WS)
        verdachung(g, w, s, 1.15, 14.02, 'gerade', None, .74, 1.02, .30, 0, WS, 0, .8)
        verdachung(g, w, s, 1.15, 17.96, 'gerade', None, .50, .98, .22, 0, WS, 0, .6)
        # Relieffeld über dem zweiten Obergeschoss: Rauten aus Blattwerk
        for a, e, y0, y1 in ((s - .72, s + .72, 15.14, 15.21), (s - .72, s + .72, 15.79, 15.86), (s - .72, s - .65, 15.21, 15.79), (s + .65, s + .72, 15.21, 15.79)):
            flaeche(g, w, a, e, y0, y1, 0, .035, KP, 'flrtb', WS)
        if not lmlib.FLACH:
            for q in (-1, 1):
                figur(g, 'ta_ranke', w, s + q * .32, 15.32, .01, .37, WS)
            vor, g.grp = g.grp, 'nah'
            for q in (-1, 1):
                g.tube(WS, [_r(w, s - .62, 15.50 - q * .27, .015), _r(w, s, 15.50 + q * .27, .015), _r(w, s + .62, 15.50 - q * .27, .015)], .026, 4, **KP)
            g.grp = vor
        if balkone:
            balkon(g, w, s, 2.24, .80, YB2, 1.02, WS)
            for q in (-.78, .78):
                volutenkonsole(g, w, s + q, 9.28, 10.44, .24, .66, 0, WS, KP)
            zier(g, w, 'ta_ranke', s, 9.78, 10.32, .02, 1.10, WS)
        else:
            for y in (YB1, YB2):
                gussgitter(g, w, s - .60, s + .60, y + .04, .98, .07, teil=.60)
            zier(g, w, 'ta_ranke', s, 9.80, 10.34, .02, 1.20, WS)
            flaeche(g, w, s - .86, s + .86, 10.42, YB2, 0, .12, KG, 'flrtb', WS)
    lochwand(g, w, 0, w.L, 5.2, 19.55, ops, mat=WS, **KW)
    # Doppellisenen zwischen den Achsen, je Geschoss mit Fuß und Kopfleiste
    M = [(a + b) / 2 for a, b in zip(X, X[1:])]
    for m in M:
        for q in (-.24, .24):
            for y0, y1 in ((6.0, 11.42), (11.84, 15.86), (16.10, 18.56)):
                flaeche(g, w, m + q - .15, m + q + .15, y0, y1, 0, .05, KP, 'flrt', WS)
                flaeche(g, w, m + q - .10, m + q + .10, y0 + .14, y1 - .14, .05, .062, KP, 'flrtb', WS)
    for y, h, a in ((11.80, .20, .13), (16.05, .16, .13)):
        gurt(g, w, 0, w.L, y, 0, WS, h, a)


def erdzone(g, w, X, P, br, tueren, figuren):
    """Läden zwischen Pfeilern mit Kapitellen, darüber Rosettenband und Zwischengeschoss"""
    ops = []
    for i, s in enumerate(X):
        y0 = .48 if i in tueren else .98
        o = Op(s, br, y0 - .4 if i in tueren else y0, 3.50)
        g.raum = 4
        g.fenster(w, Op(s, br, y0, 3.50), .42, frame=None, mat=WS, cols=3, rows=1, bar=.05, rahmen=.07, glas='GlasHaus', holz='RahmenGrau', sill=False, **KP)
        ops.append(o)
        g.fenster(w, Op(s, br - .06, 4.40, 5.06), .30, frame=None, mat=WS, cols=3, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz='RahmenGrau', sill=False, **KP)
        g.raum = 0
        ops.append(Op(s, br - .06, 4.40, 5.06))
        if i in tueren:
            g.box(w, s - .52, s - .44, .48, 3.5, -.42, -.30, 'RahmenGrau', faces='flr', **N0)
            g.box(w, s + .44, s + .52, .48, 3.5, -.42, -.30, 'RahmenGrau', faces='flr', **N0)
            g.box(w, s - .5, s + .5, 2.36, 2.44, -.42, -.30, 'RahmenGrau', faces='ftb', **N0)
            g.box(w, o.a, o.b, -.5, .48, -.44, .03, 'SteinHell', faces='ft', **N0)
        # Band mit quadratischen Feldern und Rosetten
        flaeche(g, w, s - br / 2, s + br / 2, 3.82, 4.28, 0, .05, KP, 'flrtb', WS)
        if not lmlib.FLACH:
            n = max(4, int(br / .27))
            for k in range(n):
                x = s - br / 2 + br * (k + .5) / n
                rahmenfeld(g, w, x, br / n - .03, 3.86, 4.24, .05, WS, WS, .022)
                vor, g.grp = g.grp, 'nah'
                g.scheibe(w, x, 4.05, [(.080, .05), (.080, .075), (.058, .08), (.045, .06), (.028, .09), (0, .095)], 8, WS, **KP)
                g.grp = vor
    lochwand(g, w, 0, w.L, -.8, 5.25, ops, mat=WS, **KW)
    zu = sorted([(X[i] - br / 2, X[i] + br / 2) for i in tueren])
    frei = [0] + [v for a, e in zu for v in (a, e)] + [w.L]
    for a, e in zip(frei[::2], frei[1::2]):
        zugleiste(g, 'SteinEck', w, a, e, 0, [(0, -.8), (.10, -.8), (.10, .74), (.07, .80), (.05, .92), (0, .96)], True, **KT)
    for x in P:
        b = .27
        zugleiste(g, 'SteinEck', w, x - b - .07, x + b + .07, 0, [(0, -.8), (.24, -.8), (.24, .78), (.20, .84), (.17, .95), (0, .97)], True, **KT)
        flaeche(g, w, x - b, x + b, .95, 3.06, 0, .13, KP, 'flr', WS)
        rahmenfeld(g, w, x, 2 * b - .10, 1.12, 2.92, .13, WS, WS, .035)
        kapitell(g, w, x, 3.04, 3.56, 2 * b, 0, .13)
        flaeche(g, w, x - b, x + b, 3.56, 5.24, 0, .06, KP, 'flr', WS)
    zugleiste(g, WS, w, 0, w.L, 0, [(0, 3.54), (.07, 3.56), (.08, 3.68), (.12, 3.72), (.12, 3.78), (.02, 3.82)], True, **KG)
    zugleiste(g, WS, w, 0, w.L, 0, [(0, 4.26), (.09, 4.28), (.12, 4.33), (.12, 4.37), (0, 4.39)], True, **KG)
    zugleiste(g, WS, w, 0, w.L, 0, [(0, 5.10), (.08, 5.12), (.10, 5.20), (.04, 5.24), (0, 5.26)], True, **KG)
    if figuren:
        for i, x in enumerate(P):
            figur(g, 'vi_kary_a' if i % 2 == 0 else 'vi_kary_b', w, x, 3.57, .20, 1.47, WS)


def neumarkt(g):
    w = NW_
    fassade(g, w, XN, True)
    erdzone(g, w, XN, PN, 1.86, (2,), True)
    m = (PN[0] + PN[-1]) / 2
    balkon(g, w, m, 13.7, .95, YB1, 1.02, WS, dick=.20)
    for a, e in zip(PN, PN[1:]):
        for f in (0, 1 / 3, 2 / 3):
            volutenkonsole(g, w, a + (e - a) * f, 5.02, 5.76, .22, .74, 0, WS, KP)
    volutenkonsole(g, w, PN[-1], 5.02, 5.76, .22, .74, 0, WS, KP)
    for s in XN:
        zier(g, w, 'ta_ranke', s, 5.32, 5.70, .02, .62, WS)


def frauenstrasse(g):
    w = FW
    fassade(g, w, XF, False)
    erdzone(g, w, XF, PF, 1.70, (), False)
    gurt(g, w, 0, w.L - .02, YB1, 0, WS, .26, .24)
    for s in XF:
        figur(g, 'jo_ranke_breit', w, s, 5.30, .02, .40, WS)


def attika(g):
    """Austritt auf dem Hauptgesims, zurückgesetztes Geschoss, Walmdach mit Gauben und Dachpavillon"""
    zugleiste(g, WS, EW, 0, EW.L, 0, [(0, 18.56), (.05, 18.58), (.07, 18.68), (0, 18.70)], True, **KG)
    for w in (FW, NW_):
        festons(g, w, .9 if w is NW_ else .3, w.L - (.3 if w is NW_ else .9), 19.12, .34, .01)
        kleinkonsolen(g, w, .12, w.L - .12, 19.20, 19.50, .40, .62)
    zugleiste(g, WS, EW, 0, EW.L, 0, [(0, 19.16), (.06, 19.18), (.06, 19.22), (0, 19.24)], True, **KG)
    zugleiste(g, WS, EW, 0, EW.L, 0, [(0, 19.48), (.44, 19.50), (.46, 19.54), (.50, 19.56), (.50, 19.72), (.56, 19.78), (.58, 19.88), (0, 19.92)], True, **KG)
    zugleiste(g, 'Zink', EW, 0, EW.L, 0, [(.60, 19.84), (.60, 19.90), (0, 19.95), (-1.6, 19.96)], True, **N0)
    # Geländer aus Gusseisen zwischen kleinen Pfosten
    for w, a, e, n in ((NW_, -.25, NW_.L - .1, 5), (FW, .1, FW.L + .25, 7)):
        P = np.linspace(a, e, n + 1)
        for p, q in zip(P, P[1:]):
            gussgitter(g, w, float(p) + .14, float(q) - .14, 19.98, .78, .22, teil=.62)
        for i, p in enumerate(P):
            if w is FW and i == n:
                continue
            g.sweep(WS, [(p - .14, .08), (p - .14, .36), (p + .14, .36), (p + .14, .08)], [(0, 19.94), (0, 20.78), (.04, 20.80), (.04, 20.88), (-.06, 20.92)], w=w, closed=True, smooth=False, **KP)
            g.poly(WS, [_r(w, p + x, 20.92, .22 + z) for x, z in ((-.09, -.09), (.09, -.09), (.09, .09), (-.09, .09))], n=(0, 1, 0), **KP)
    # Attikageschoss
    t, tF, sN = 1.35, .95, 13.1
    A, B, C = innen(FW, 0, tF), treff(FW, tF, NW_, t), innen(NW_, sN, t)
    D = innen(NW_, sN, 11.6)
    aF, aN, aS = Wand([A, B]), Wand([B, C]), Wand([C, D])
    XA = [(1.75, 1.1), (6.0, 1.05), (7.15, 1.05), (8.3, 1.05), (10.95, 1.1)]
    for w, X in ((aN, XA), (aF, [(aF.L - 1.5 - 2.4 * i, 1.1) for i in range(6)]), (aS, [(2.4, 1.1), (5.2, 1.1)])):
        ops = [fenster(g, w, s, b, 20.02, 21.62, 0, 'glatt', HW, 3, WS, .12, spal=2, reihen=(1, 1), quer=.8, tief=.18) for s, b in X]
        lochwand(g, w, 0, w.L, 19.85, 22.35, ops, mat=WS, **KW)
        if w is not aS:
            Z = [0] + [s for s, _ in X] + [w.L]
            for a, e in zip(Z, Z[1:]):
                if e - a > 1.6:
                    lisene(g, w, (a + e) / 2 - .16, (a + e) / 2 + .16, 20.0, 21.8, 0, WS, .04)
    aw = Wand([A, B, C, D])
    zugleiste(g, WS, aw, 0, aw.L, 0, [(0, 21.92), (.05, 21.94), (.06, 22.10), (.10, 22.14), (.34, 22.24), (.42, 22.30), (.46, 22.44), (0, 22.48)], True, **KG)
    zugleiste(g, 'Zink', aw, 0, aw.L, 0, [(.44, 22.42), (.52, 22.42), (.58, 22.48), (.59, 22.56), (.55, 22.56), (.50, 22.49), (.40, 22.52)], True, **N0)
    # Walm: von der Traufe 22,5 auf 25,3
    pr = Profil((-.50, 22.46), (1.95, 25.30))
    V = [Wand([aw.xz(a), aw.xz(b)]) for a, b in zip(aw.c, aw.c[1:])]
    for i, v in enumerate(V):
        dach(g, v, 0, v.L, pr, 'BiberNeu', links=(lambda t, v=v, u=V[i - 1]: schnitt_s(v, u, t)) if i else None, rechts=(lambda t, v=v, u=V[(i + 1) % 3]: schnitt_s(v, u, t)) if i < 2 else None)
    for v, u in ((V[0], V[1]), (V[1], V[2])):
        first(g, _r(v, schnitt_s(v, u, -.5), 22.50, .5), _r(v, schnitt_s(v, u, 1.95), 25.34, -1.95), 'BiberNeu')
    I = [innen(V[0], 0, 1.95), treff(V[0], 1.95, V[1], 1.95), treff(V[1], 1.95, V[2], 1.95), innen(V[2], V[2].L, 1.95)]
    ring = I + [E_((678.9, -59.6))]
    deck(g, 'Dachbahn', ring, 25.26, age=.4, ash=0)
    oben = Wand(I)
    zugleiste(g, 'Zink', oben, 0, oben.L, 0, [(.10, 25.18), (.12, 25.40), (-.10, 25.42), (-.10, 25.24)], True, **N0)
    for j, s in enumerate((oben.c[1] + .2, oben.c[1] + 3.1, oben.c[1] + 6.0, oben.c[2] - .3)):      # weiße Pfosten und Handlauf am Dachrand
        g.box(oben, s - .16, s + .16, 25.3, 25.95, -.34, -.02, WS, faces='flrt', **KP)
        g.rect(Wand([oben.xz(s + .16, -.34), oben.xz(s - .16, -.34)]), 0, .32, 25.3, 25.95, 0, WS, **KP)
    if not lmlib.FLACH:
        for y in (25.62, 25.86):
            g.sweep('EisenHell', [tuple(p) for p in I], [(-.14, y), (-.12, y + .012), (-.14, y + .024), (-.16, y + .012), (-.14, y)], caps=False, **N0)
    for s in XN[1:4]:
        kastengaube(g, V[1], s - 1.35, .52, .62, 23.35, pr, 'BlechDunkel', 'RahmenGrau', .10, .12)
    for s in (V[0].L - 4.2, V[0].L - 9.0):
        kastengaube(g, V[0], s, .52, .62, 23.35, pr, 'BlechDunkel', 'RahmenGrau', .10, .12)
    kastengaube(g, V[2], 3.0, .52, .62, 23.35, pr, 'BlechDunkel', 'RahmenGrau', .10, .12)
    # Dachpavillon
    P = [E_(p) for p in ((675.7, -52.0), (682.1, -52.5), (682.6, -58.7), (676.2, -58.4))]
    P = P if flaeche2(P) < 0 else P[::-1]
    pw = Wand(P + [P[0]])
    for a, b in zip(pw.c, pw.c[1:]):
        v = Wand([pw.xz(a), pw.xz(b)])
        n = max(2, int(v.L / 1.3))
        g.raum = 3
        o = [Op(v.L * (i + .5) / n, v.L / n - .16, 25.55, 27.9) for i in range(n)]
        for q in o:
            g.fenster(v, q, .10, frame=None, mat='BlechDunkel', cols=1, rows=1, bar=.04, rahmen=.05, glas='GlasHaus', holz='RahmenGrau', **N0)
        g.raum = 0
        g.panel(v, 0, v.L, 25.2, 28.15, o, 0, 'BlechDunkel', **N0)
    g.sweep('BlechDunkel', P, [(0, 28.1), (.35, 28.12), (.35, 28.22), (-1.6, 28.95)], closed=True, **N0)
    g.poly('BlechDunkel', [(x, 28.95, z) for x, z in gehrung(P, -1.6)], n=(0, 1, 0), **N0)


def rueck(g):
    """Wand über dem Nachbarhaus Frauenstraße 5 und Rückseiten"""
    A, H0, H1, N = innen(FW, 0, 0), HINT[1], HINT[0], innen(NW_, NW_.L, 0)
    w = Wand([N, H1])                                              # Nordseite über der Durchfahrt
    ops = [fenster(g, w, s, 1.05, y, y + 1.65, 0, 'glatt', HW, 3, WS, .16, spal=2, reihen=(2, 2), quer=.66, tief=.2) for s in (2.0, 4.6) for y in (16.12,)]
    lochwand(g, w, 0, w.L, 0, 19.9, ops, mat=WS, **KW)
    q = Wand([H0, A])
    g.rect(q, 0, q.L, 15.0, 25.25, 0, WS, **KW)
    tF_ = .95
    g.sweep('Zink', [(q.L - tF_ + .5, 22.5), (q.L - tF_ - 1.95, 25.3), (.1, 25.3)], [(.12, .10), (.12, -.16), (0, -.16), (0, .10)], w=q, plane='v', caps=True, **N0)


def durchfahrt(g):
    """schmaler grauer Zwischenbau mit offener Einfahrt, 0,55 m hinter der Flucht; darüber Verglasung"""
    tief = .55
    a, e = E_(N14), E_(N17)
    v = Wand([a, e])
    w = Wand([v.xz(0, -tief), v.xz(v.L, -tief)])
    m = 1.15
    G = 'PutzTaube'
    ops = [fenster(g, w, m, .98, y0, y1, 0, 'glatt', HW, 3, WS, .20, spal=2, reihen=(2, 2), quer=.62, tief=.2) for y0, y1 in ((6.95, 9.30), (11.25, 13.45))]
    ops += [fenster(g, w, s, .86, 16.12, 17.55, 0, 'glatt', HW, 3, G, .10, spal=2, reihen=(2, 2), quer=.62, tief=.2) for s in (.70, 1.85)]
    for y in (6.72, 11.02):
        g.sweep(WS, [(m - .80, 0), (m + .80, 0)], [(0, y - .10), (.10, y - .06), (.12, y + .02), (0, y + .04)], w=w, caps=True, **KG)
    tor = Op(w.L / 2, w.L - .5, -.5, 4.75)
    lochwand(g, w, 0, w.L, -.8, 15.75, [tor] + ops[:2], mat=G, **KW)
    lochwand(g, w, 0, w.L, 15.75, 18.4, ops[2:], mat=WS, **KW)
    gurt(g, w, 0, w.L, 15.95, 0, WS, .22, .14)
    traufe(g, w, 0, w.L, 18.75, 0, WS, .50, .30)
    # Einfahrt: Seitenwände, Decke, Gittertor in der Tiefe
    for x, n in ((.25, 1), (w.L - .25, -1)):
        P = [_r(w, x, y, d) for y, d in ((-.5, 0), (4.75, 0), (4.75, -10), (-.5, -10))]
        g.poly(G, P if n > 0 else P[::-1], n=(w.t[0][0] * n, 0, w.t[0][1] * n), **KW)
    g.poly(G, [_r(w, x, 4.75, d) for x, d in ((.25, 0), (w.L - .25, 0), (w.L - .25, -10), (.25, -10))], n=(0, -1, 0), **KW)
    g.poly('Granit', [_r(w, x, .46, d) for x, d in ((.25, .1), (w.L - .25, .1), (w.L - .25, -10), (.25, -10))], n=(0, 1, 0), **N0)
    r = Wand([w.xz(.25, -6), w.xz(w.L - .25, -6)])
    g.rect(r, 0, r.L, .4, 4.75, -.05, 'RahmenGrau', **N0)
    for i in range(int(r.L / .14)):
        x = .07 + .14 * i
        g.box(r, x - .02, x + .02, .5, 3.0, -.05, .02, 'Eisen', faces='flr', **N0)
    # Glasdach zwischen den Häusern
    g.poly('GlasDach', [_r(w, 0, 18.9, .2), _r(w, w.L, 18.9, .2), _r(w, w.L, 22.4, -4.2), _r(w, 0, 22.4, -4.2)], n=(w.n[0][0] * .6, .8, w.n[0][1] * .6), **N0)
    for x in np.linspace(.04, w.L - .04, 5):
        g.tube('Zink', [_r(w, float(x), 18.95, .2), _r(w, float(x), 22.45, -4.2)], .035, 4, **N0)
    P = [w.xz(0, -4.2), w.xz(w.L, -4.2), w.xz(w.L, -11.0), w.xz(0, -11.0)]
    block(g, P, 18.4, 23.4, G, 'Dachbahn', .12)
    zugleiste(g, 'Zink', w, 0, w.L, 0, [(.30, 18.72), (.36, 18.80), (.30, 18.90), (0, 18.92)], True, **N0)


def bau():
    g = Geo()
    neumarkt(g)
    frauenstrasse(g)
    eckquader(g, NW_, 0, .86, 5.98, 18.52, .335, WS)               # Eckquader beidseits der Ecke und am Ende der Neumarktseite
    eckquader(g, FW, FW.L - .86, FW.L, 5.98, 18.52, .335, WS)
    eckquader(g, NW_, NW_.L - .62, NW_.L, 5.98, 18.52, .335, WS)
    eckquader(g, FW, 0, .46, 5.98, 18.52, .335, WS)
    for w, a, e in ((NW_, 0, .40), (FW, FW.L - .50, FW.L)):
        eckquader(g, w, a, e, .98, 5.0, .335, WS, vor=.03)
    attika(g)
    rueck(g)
    durchfahrt(g)
    rohr(g, NW_, NW_.L - .12, .9, 19.4, .12, .055)
    rohr(g, FW, .12, .9, 19.4, .12, .055)
    kasten(g, [E_(F35), E_(SO), E_(N14), HINT[0], HINT[1]], -.4, 19.9)
    t = Wand([E_(N14), E_(N17)])
    kasten(g, [t.xz(0, -.6), t.xz(t.L, -.6), t.xz(t.L, -11), t.xz(0, -11)], 4.8, 21)
    kasten(g, [t.xz(0, -6), t.xz(t.L, -6), t.xz(t.L, -11), t.xz(0, -11)], -.4, 5)
    return g


def strahler():
    return []
