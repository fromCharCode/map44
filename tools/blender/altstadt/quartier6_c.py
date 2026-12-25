"""Neumarkt 14 und 15: das lange gelbe Haus mit zwölf Achsen und das Eckhaus am Jüdenhof mit Mansarddach.

Grundriss LoD2, Achsen und Höhen aus der Frontalaufnahme der ganzen Platzfront und der Nordseite, Dächer nach dem Oberflächenmodell.
"""
from vilib import *
from vilib import _r

OX, OZ, OY = 674.0, -86.0, 0.0
INFO = {"file": "quartier6_c.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Neumarkt 14 und 15: Grundriss LoD2, Achsen und Höhen aus entzerrten Frontalfotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
WS, GA, GB_, KA_ = 'PutzKur', 'PutzGelb', 'PutzCreme', 'RahmenGrau'
W14, W15, WN = Wand([E_(N17), E_(N46)]), Wand([E_(N46), E_(NO)]), Wand([E_(NO), E_(K)])
E15 = Wand([E_(N46), E_(NO), E_(K)])
T14, T15, TN = 11.1, 12.4, 12.6                                    # Haustiefen
S0 = 16.8
X14 = [s - S0 for s in (17.95, 20.45, 22.65, 24.8, 27.45, 29.6, 31.75, 34.65, 36.85, 39.1, 41.9, 44.2)]
X15 = [s - 46.5 for s in (48.4, 51.2, 53.95, 56.65, 59.35)]
XN = [2.45, 4.62, 6.78, 8.92, 11.05, 13.18, 15.05]
L14 = [(a - S0, b - S0) for a, b in ((17.25, 18.65), (19.65, 21.0), (21.65, 23.45), (24.05, 25.6), (26.65, 28.2), (28.75, 30.6), (31.2, 32.8), (33.9, 35.45), (36.05, 37.95), (38.5, 40.1), (41.1, 43.0), (43.75, 45.85))]
L15 = [(a - 46.5, b - 46.5) for a, b in ((46.98, 49.25), (50.2, 52.4), (53.0, 54.9), (55.5, 57.7), (58.55, 60.9))]
LN = [(.50, 2.60), (3.05, 5.0), (5.42, 7.40), (7.85, 9.80), (10.20, 12.15), (12.55, 14.48), (14.88, 16.30)]
P14 = Profil((-.42, 17.30), (5.30, 21.60), (7.40, 19.90), (T14, 19.75))
PU, PO = Profil((-.50, 18.72), (1.05, 21.85)), Profil((1.12, 22.10), (4.70, 25.35))
PZ = Profil((-.50, 18.72), (1.05, 22.0), (4.70, 25.35))


def ladenzone(g, w, L, tueren, bogen):
    """weiße Pfeiler mit Spiegeln, dunkle Schaufenster, darüber Gebälk und ein Gesims, das über einzelnen Läden aufschwingt"""
    ops = []
    for i, (a, e) in enumerate(L):
        s, b = (a + e) / 2, e - a
        y0 = .43 if i in tueren else .80
        o = Op(s, b, -.5, 3.80)
        g.fenster(w, o, .46, frame=None, mat=WS, glas=None, sill=False, **KP)
        g.raum = 4
        g.fenster(w, Op(s, b, y0, 3.02), .40, frame=None, mat=KA_, cols=3 if b > 1.7 else 2, rows=1, bar=.055, rahmen=.07, glas='GlasHaus', holz=KA_, sill=False, **N0)
        g.raum = 0
        # Kämpfer, Oberlichtband mit Blechfeld und Brüstung im selben dunklen Ton
        g.box(w, a, e, 2.98, 3.12, -.46, -.30, KA_, faces='ftb', **N0)
        g.rect(w, a, e, 3.10, 3.82, -.38, KA_, **N0)
        flaeche(g, w, a + .12, e - .12, 3.22, 3.70, -.38, -.355, N0, 'flrtb', KA_)
        if i in tueren:
            for q in (-.46, .46):
                g.box(w, s + q - .04, s + q + .04, .43, 3.0, -.42, -.30, KA_, faces='flr', **N0)
            g.box(w, s - .46, s + .46, 2.24, 2.32, -.42, -.30, KA_, faces='ftb', **N0)
            g.box(w, a, e, -.5, .43, -.46, .02, 'SteinHell', faces='ft', **N0)
        else:
            g.rect(w, a, e, -.5, .82, -.34, KA_, **N0)
            flaeche(g, w, a + .10, e - .10, .50, .75, -.34, -.315, N0, 'flrtb', KA_)
        ops.append(o)
    lochwand(g, w, 0, w.L, -.8, 4.75, ops, mat=WS, **KW)
    Z = [0] + [v for p in L for v in p] + [w.L]
    for a, e in zip(Z[::2], Z[1::2]):
        zugleiste(g, 'SteinHell', w, a, e, 0, [(0, -.8), (.09, -.8), (.09, .74), (.06, .81), (0, .83)], True, **KT)
        if e - a > .34:
            flaeche(g, w, a + .02, e - .02, .82, 3.62, 0, .05, KP, 'flrt', WS)
            for y0, y1 in ((.98, 2.24), (2.38, 3.46)):
                rahmenfeld(g, w, (a + e) / 2, e - a - .20, y0, y1, .05, WS, WS, .035)
    zugleiste(g, WS, w, 0, w.L, 0, [(0, 3.78), (.06, 3.80), (.07, 3.90), (.12, 3.94), (.12, 4.0), (.02, 4.04)], True, **KG)
    P, H, b = [(0, 4.98)], .36, 1.72
    for s in bogen:
        P += [(s + b * x, 4.98 + H * (.5 + .5 * math.cos(math.pi * x))) for x in np.linspace(-1, 1, 5 if lmlib.FLACH else 13)]
    P.append((w.L, 4.98))
    gesimszug(g, w, P, .26, 1.25, 0, WS)
    for s in bogen:
        S = np.linspace(s - b, s + b, 13)
        g.between(w, S, np.full(13, 4.70), 4.90 + H * (.5 + .5 * np.cos(math.pi * (S - s) / b)), .015, WS, **KP)


def fenster_(g, w, X, og, mat, rahm=WS, felder=()):
    """glatte Fensterachsen mit hellen Rahmen, auf Wunsch Spiegel unter den Sohlbänken"""
    ops = []
    for s in X:
        for y0, y1 in og:
            ops.append(fenster(g, w, s, 1.0, y0, y1, 0, 'glatt', HW, 3, rahm, .19, spal=2, reihen=(2, 2) if y1 - y0 > 1.5 else (1, 2), quer=.60, tief=.20))
        for y0, y1 in felder:
            flaeche(g, w, s - .66, s + .66, y0, y1, 0, .018, KP, 'flrtb', rahm)
    return ops


def haus14(g):
    w = W14
    ops = fenster_(g, w, X14, ((5.32, 6.98), (8.48, 10.12), (11.68, 13.32), (15.0, 16.38)), GA)
    lochwand(g, w, 0, w.L, 4.70, 17.0, ops, mat=GA, **KW)
    ladenzone(g, w, L14, (0, 5, 7, 10), [X14[2], X14[5], X14[8]])
    for i, art in ((4, 'gerade'), (5, 'giebel'), (6, 'gerade')):
        verdachung(g, w, X14[i], 1.0, 7.02, art, None, .52 if art == 'gerade' else .78, .92, .22, 0, WS, .26 if art == 'giebel' else 0, .5)
    gurt(g, w, 0, w.L, 14.65, 0, WS, .28, .14)
    traufe(g, w, 0, w.L, 17.30, 0, WS, .70, .40)
    for s in (26.22 - S0, 33.2 - S0):
        rohr(g, w, s, .5, 16.9, .10, .05)
    lisene(g, w, 40.5 - S0 - .16, 40.5 - S0 + .16, 5.0, 14.4, 0, GA, .035)
    dach(g, w, 0, w.L - .3, P14, 'BiberNeu')
    for s in X14:
        kastengaube(g, w, s, .88, 1.32, 18.18, P14, 'BlechDunkel', 'RahmenGrau', .20, .20)
    for s in (21.5 - S0, 42.4 - S0):
        kamin(g, w, s, 5.9, 20.4, 23.1, .55, .34, 'PutzGrau')
    brandwand(g, w, .13, P14, .26, .26, WS, 'Zink', 2.0)
    if not lmlib.GROB:
        for k in (0, .12):
            g.sweep('EisenHell', [(0, 0), (w.L - .4, 0)], [(-.10, 17.72 + k), (-.085, 17.72 + k), (-.085, 17.74 + k), (-.10, 17.74 + k)], w=w, caps=False, **N0)
    hofwand(g, [innen(w, w.L, T14), innen(w, 0, T14)], .2, 19.85, [(1.4, 3.2), (5.3, 7.0), (8.5, 10.1), (11.7, 13.3), (15.0, 16.5)], WS, 2.6, 1.05)
    kasten(g, [E_(N17), E_(N46), innen(w, w.L, T14), innen(w, 0, T14)], -.4, 18.5)


def haus15(g):
    og = ((5.80, 7.72), (9.20, 11.12), (12.62, 14.50), (16.25, 17.62))
    felder = ((8.62, 9.0), (11.78, 12.38), (15.55, 15.95))
    for w, X, L, t, m in ((W15, X15, L15, (2,), 2), (WN, XN, LN, (3, 5), 3)):
        lochwand(g, w, 0, w.L, 4.70, 18.2, fenster_(g, w, X, og, GB_, felder=felder), mat=GB_, **KW)
        ladenzone(g, w, L, t, [X[m]])
        for i in (m - 1, m, m + 1):
            art = 'giebel' if i == m else 'gerade'
            verdachung(g, w, X[i], 1.0, 7.76, art, None, .46 if art == 'gerade' else .72, .92, .22, 0, WS, .26 if art == 'giebel' else 0, .5)
            verdachung(g, w, X[i], 1.0, 11.16, 'gerade', None, .46, .92, .22, 0, WS, 0, .5)
    for w, a, e in ((W15, 0, .55), (W15, W15.L - .72, W15.L), (WN, 0, .72), (WN, WN.L - .55, WN.L)):
        eckquader(g, w, a, e, 5.02, 14.92, .36, WS, vor=.04)
        flaeche(g, w, a, e, 15.24, 17.9, 0, .04, KP, 'flr', WS)
    gurt(g, E15, 0, E15.L, 15.24, 0, WS, .26, .14)
    traufe(g, E15, 0, E15.L, 18.72, 0, WS, .82, .46)
    rohr(g, W15, .12, .5, 18.2, .12, .05)
    rohr(g, WN, WN.L - .12, .5, 18.2, .12, .05)
    # Mansarddach mit Walm zum niedrigeren Haus 14
    h = innen(W15, 0, T15)
    U = Wand([h, E_(N46), E_(NO), E_(K)])
    dachzug(g, U, PU, 'BiberNeu')
    V = [Wand([U.xz(a), U.xz(b)]) for a, b in zip(U.c, U.c[1:])]
    band = [innen(V[0], 0, 1.0), treff(V[0], 1.0, V[1], 1.0), treff(V[1], 1.0, V[2], 1.0), innen(V[2], V[2].L, 1.0)]
    g.sweep(WS, band, [(-.03, 21.76), (.05, 21.80), (.06, 21.92), (.14, 22.0), (.15, 22.08), (0, 22.12)], caps=True, **KG)
    g.sweep('Zink', band, [(.17, 22.04), (.17, 22.10), (-.12, 22.18)], caps=False, **N0)
    dachzug(g, U, PO, 'BiberNeu')
    r = [innen(V[0], 0, 4.7), treff(V[0], 4.7, V[1], 4.7), treff(V[1], 4.7, V[2], 4.7), innen(V[2], V[2].L, 4.7)]
    q = innen(WN, WN.L, TN)
    deck(g, 'Dachbahn', r + [q, h], 25.32, age=.4, ash=0)
    g.sweep('Zink', r, [(.05, 25.30), (.06, 25.42), (-.10, 25.44)], caps=False, **N0)
    for w, X, Y in ((W15, X15, (4.0, 6.75, 9.45)), (WN, XN, (6.2, 9.3, 12.45))):
        for s in X:
            bogengaube(g, w, s, .02, 19.28, .86, 1.72, 1.9, .20, .10, WS, HW, 'Zink', False, .10, .30, 2)
        for s in Y:
            bogengaube(g, w, s, -1.62, 22.40, .82, 1.55, 1.8, .20, .20, WS, HW, 'Zink', False, .30, 0, 2)
    for w, s, t in ((WN, 8.1, 5.6), (W15, 3.6, 7.0), (W15, 8.2, 6.4)):
        kamin(g, w, s, t, 25.2, 27.4, .55, .36, 'PutzCreme')
    brandwand(g, WN, WN.L - .13, PZ, .22, .24, WS, 'Zink', 8.0)
    # Rückwände, die über die Nachbarn ragen
    for a, b, y0 in ((h, q, .2),):
        hofwand(g, [b, a], y0, 25.35, [(1.4, 3.2), (5.8, 7.5), (9.2, 10.9), (12.6, 14.2), (16.2, 17.7), (20.4, 22.0)], WS, 2.6, 1.05)
    v = Wand([h, E_(N46)])
    g.rect(v, 0, v.L, 17.0, 18.9, 0, WS, **KW)
    g.poly(WS, [_r(V[0], 0, y, -t) for t, y in ((0, 17.0), (0, 18.9), (1.05, 21.9), (4.7, 25.3), (4.7, 17.0))], n=(-V[0].t[0][0], 0, -V[0].t[0][1]), **KW)
    kasten(g, [E_(N46), E_(NO), E_(K), q, h], -.4, 21.5)


def bau():
    g = Geo()
    haus14(g)
    haus15(g)
    return g


def strahler():
    return []
