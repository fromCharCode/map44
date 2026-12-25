"""Jüdenhof 7 bis 10: rosa Barockfassade mit bekrönten Mittelachsen und graues Doppelhaus mit der Durchfahrt zum Hof.

Grundriss LoD2, Achsen und Höhen aus einer Frontalaufnahme, Dächer nach dem Oberflächenmodell. Hofseite ohne Foto.
"""
from jhlib import *
from jhlib import _r

OX, OZ, OY = 612.0, -107.0, 0.0
INFO = {"file": "juedenhof_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Jüdenhof 7 bis 10: Grundriss LoD2, Fassaden aus Frontalaufnahme, Dächer nach dem Oberflächenmodell, Hofseite sinngemäß."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
FO = Wand([E_(E0), E_(B)])
L, K = FO.L, 12.0                                                  # K = Hausgrenze rosa | grau
RO, RH, HO = 'PutzRosa', 'PutzRosaHell', 'FensterBraun'
GR, HE, HG = 'PutzFlieder', 'PutzHell', 'RahmenGrau'
XR = (1.16, 2.76, 4.31, 5.92, 7.50, 9.16, 10.78)
XG = (13.09, 14.57, 16.07, 18.18, 19.67, 21.17)
HR = ((4.87, 6.36), (8.13, 9.62), (11.36, 12.80), (14.20, 15.52))
HGR = ((4.82, 6.20), (8.10, 9.54), (11.25, 12.73), (14.50, 15.69))
PR, PG = Profil((-.30, 16.94), (5.60, 24.90)), Profil((-.30, 17.0), (5.60, 24.20))


def rosa(g):
    w = FO
    ops = []
    for i, s in enumerate(XR):
        for j, (u, o) in enumerate(HR):
            ops.append(fenster(g, w, s, .79, u, o, 0, 'glatt', HO, 3, WE, .17, spal=2, reihen=(2, 1), quer=.60, tief=.15))
            if i in (2, 3, 4):
                sohlbank(g, w, s, .79, u - .17, 0, WE, .40)
                if j < 3:
                    verdachung(g, w, s, .79, o + .12, 'giebel' if j == 2 else 'kiel', 'ta_kart' if j != 1 else 'ta_kart_muschel', 1.16 if j < 2 else 1.02, .74, .20, 0, WE)
            else:
                yo = HR[j - 1][1] + .25 if j else 3.96
                spiegel(g, w, s, 1.20, yo, u - .27, 0, WE, .10 if j else 0)
                if u - .27 - yo > .5:
                    spiegel(g, w, s, .98, yo + .11, u - .38, .025, RH, .10, .006)
                else:
                    flaeche(g, w, s - .49, s + .49, yo + .10, u - .37, .025, .031, KP, 'f', RH)
        flaeche(g, w, s - .60, s + .60, 15.68, 15.98, 0, .035, KP, 'flrt', WE)
    lochwand(g, w, 0, K, 3.5, 16.3, ops, mat=RO, **KW)
    for a, e in ((.02, .50), (K - .52, K - .04)):
        lisene(g, w, a, e, 3.92, 16.0, 0, RO, .045)
        zier(g, w, 'ta_feston_t', (a + e) / 2, 15.40, 15.92, .045, .62, WE)
        zier(g, w, 'jo_gehaenge', (a + e) / 2, 14.55, 15.42, .045, .42, WE)
    zugleiste(g, WE, w, 0, K, 0, [(0, 15.96), (.05, 15.98), (.06, 16.08), (0, 16.10)], True, **KP)
    traufe(g, w, 0, K, 16.92, 0, WE, .72, .44)
    gurt(g, w, 0, K, 3.90, 0, WE, .34, .18)
    eg = [bogenfeld(g, w, s, 1.58, .13, 1.98, .76, 0, 'SteinHell', HO, i in (0, 3), .17, ym=1.98) for i, s in enumerate((1.75, 4.60, 7.33, 10.23))]
    lochwand(g, w, 0, K, -.8, 3.52, eg, mat=RO, **KW)
    sockel(g, w, 0, K, eg, y=.62, aus=.04, rand=.17)
    # Dach mit zwei durchlaufenden Fensterbändern
    dach(g, w, 0, K, PR, 'Biber')
    bandgaube(g, w, 5.95, 11, .68, 1.08, 17.74, PR, WE, HO, .36, .235, 'Zink', 2, .17, .14)
    bandgaube(g, w, 6.0, 9, .64, .80, 20.92, PR, WE, HO, .36, .26, 'Zink', 2, .20, .12)
    for s in (4.6, 9.7):
        kamin(g, w, s, 5.6, 23.2, 26.2, .55, .42, HE)


def grau(g):
    w = FO
    ops = []
    for s in XG:
        for u, o in HGR:
            ops.append(fenster(g, w, s, .88, u, o, 0, 'glatt', HG, 3, HE, .20, spal=2, reihen=(2, 1), quer=.60, tief=.17))
            for q in (-1, 1):                                      # zweite Stufe des Rahmens
                flaeche(g, w, *sorted((s + q * .53, s + q * .64)), u - .20, o + .20, .035, .06, KP, 'flrtb', HE)
            for y0, y1 in ((u - .20, u - .09), (o + .09, o + .20)):
                flaeche(g, w, s - .53, s + .53, y0, y1, .035, .06, KP, 'ftb', HE)
    lochwand(g, w, K, L, 3.5, 16.5, ops, mat=GR, **KW)
    for a, e in ((12.05, 12.48), (16.90, 17.35), (22.02, 22.48)):
        eckquader(g, w, a, e, 3.88, 16.32, .44, HE, 0, .045)
    traufe(g, w, K, L, 17.0, 0, HE, .68, .44)
    gurt(g, w, K, L, 3.86, 0, HE, .32, .18)
    # Erdgeschoss: Durchfahrt, Schaufenster und Eingang unter Korbbögen, dazwischen gerahmte Pfeiler
    o = Op(13.63, 1.93, -.4, 2.28, 'seg', .55)
    g.fenster(w, o, 4.6, frame=None, mat=HE, glas=None, sill=False, **KP)
    v = Wand([w.xz(o.a, -4.6), w.xz(o.b, -4.6)])
    g.raum = 4
    for x in (.48, 1.45):
        g.fenster(v, Op(x, .93, .14, 2.18), .05, frame=None, mat=HG, cols=1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=HG, sill=False, **N0)
    g.raum = 0
    g.rect(v, 0, v.L, 2.18, 2.9, -.02, HG, **N0)
    g.rect(v, 0, v.L, -.4, .2, -.02, HG, **N0)
    g.box(v, .93, 1.0, .1, 2.2, -.06, .04, HG, faces='flr', **N0)
    g.box(w, o.a, o.b, -.5, .13, -.3, .02, 'Granit', faces='f', **N0)
    deck(g, 'Granit', [w.xz(o.a, .02), w.xz(o.b, .02), w.xz(o.b, -4.7), w.xz(o.a, -4.7)], .13, age=.4, ash=0)
    eg = [o, bogenfeld(g, w, 16.10, 1.18, .12, 2.38, .37, 0, HE, HO, False, 0, ym=2.12), bogenfeld(g, w, 18.55, 1.97, .13, 2.28, .55, 0, HE, HO, True, 0, ym=2.12), bogenfeld(g, w, 21.10, 1.33, .14, 2.36, .40, 0, HE, HO, False, 0, ym=2.12)]
    lochwand(g, w, K, L, -.8, 3.55, eg, mat=HE, **KW)
    sockel(g, w, K, L, eg, y=.52, aus=.05, mat='PutzHell', rand=0)
    for s, b in ((12.33, .46), (15.05, .60), (17.13, .56), (19.98, .56), (22.12, .44)):
        P = [(s - b / 2, 0), (s - b / 2, .06), (s + b / 2, .06), (s + b / 2, 0)]
        g.sweep(HE, P, [(0, .50), (0, 2.96), (.05, 3.0), (.07, 3.10), (0, 3.14), (0, 3.50)], w=w, caps=False, **KP)
        spiegelrahmen(g, w, s, b - .14, .80, 2.70, HE, .05, .06)
    # Dach: links drei Giebelgauben, rechts ein Fensterband
    dach(g, w, K, L, PG, 'Biber')
    for s in (13.08, 14.55, 16.02):
        spitzgaube(g, w, s, -.02, 17.62, .74, 1.42, 1.6, HE, HG, False, 'Biber')
    for s in (13.85, 15.35):
        spitzgaube(g, w, s, -2.72, 20.75, .60, .92, 1.5, HE, HG, False, 'Biber')
    bandgaube(g, w, 19.65, 5, .66, 1.10, 17.72, PG, HE, HG, .36, .13, 'Zink', 1, .18, .14)
    bandgaube(g, w, 19.95, 2, .50, .72, 20.90, PG, HE, HG, .36, .14, 'Zink', 1, .16, .12)
    for s in (12.95, 21.7):
        kamin(g, w, s, 5.6, 22.6, 25.7, .50, .40, HE)


def hinten(g):
    n = lambda s, t: innen(FO, s, t)
    brandwand(g, FO, .15, PR, .28, .30, HE, 'Biber')
    brandwand(g, FO, K, PR, .28, .36, HE, 'Biber', 1.2)
    brandwand(g, FO, L - .16, PG, .28, .32, HE, 'Biber')
    seitenwand(g, FO, L, PG, HE, 1, 14.0)
    seitenwand(g, FO, 0, PR, HE, -1, 14.0)
    # Rückseiten: flache Dächer, zum Hof gestuft; je Abschnitt (s0, s1, Kante des oberen Dachs, Höhe dort, Tiefe des unteren Dachs)
    f3 = lambda p, y: (p[0], y, p[1])
    Z = ((0, 4.6, 14.3, 23.3, None), (4.6, K, 9.8, 23.1, 14.3), (K, L, 12.6, 22.4, 13.5))
    first_ = lambda s: 24.9 if s < K else 24.2
    for a, e, t1, y1, t2 in Z:
        y0 = first_(a)
        poly(g, 'Dachbahn', [f3(n(a, 5.6), y0 - .9), f3(n(e, 5.6), y0 - .9), f3(n(e, t1), y1), f3(n(a, t1), y1)], age=.4, ash=0)
        v = Wand([n(e, 5.6), n(a, 5.6)])
        g.rect(v, 0, v.L, y0 - 1.0, y0 + .02, 0, 'Zink', **N0)
        if t2:
            deck(g, 'Dachbahn', [n(a, t1 - .1), n(e, t1 - .1), n(e, t2), n(a, t2)], 20.35, age=.4, ash=0)
            hofwand(g, [n(e, t1), n(a, t1)], 20.3, y1 + .02, ((20.75, 22.05),), HE, 2.4, 1.0)
        hofwand(g, [n(e, t2 or t1), n(a, t2 or t1)], 4.4, 20.5 if t2 else y1 + .02, ((5.6, 7.4), (8.8, 10.6), (12.0, 13.8), (15.2, 17.0), (18.0, 19.6)) + (() if t2 else ((21.0, 22.4),)), HE, 2.3, 1.1)
    for s, q, P in ((L, 1, ((5.6, 14.0), (5.6, 23.3), (12.6, 22.4), (12.6, 20.4), (13.5, 20.4), (13.5, 4.4), (8.0, 4.4))), (0, -1, ((5.6, 14.0), (5.6, 24.0), (14.3, 23.3), (14.3, 14.0))),
                    (4.6, 1, ((9.8, 20.3), (9.8, 23.35), (14.3, 23.3), (14.3, 20.3))), (K, -1, ((9.7, 20.3), (9.7, 23.0), (12.6, 22.4), (12.6, 20.3))), (K, 1, ((13.5, 4.4), (13.5, 20.35), (14.3, 20.35), (14.3, 4.4)))):
        for (t0, a0), (u0, b0) in zip(P, P[1:]):                   # Seitenflächen in senkrechte Streifen zerlegt, damit jede Fläche konvex bleibt
            if u0 > t0:
                f = min(y for _, y in P) if s != L or t0 < 8 else 4.4
                g.poly(HE, [_r(FO, s, y, -t) for t, y in ((t0, f), (t0, a0), (u0, b0), (u0, f))], n=(FO.t[0][0] * q, 0, FO.t[0][1] * q), **KW)
    kasten(g, [n(0, 0), n(K, 0), n(L, 0), n(L, 13.4), n(0, 13.4)], -.4, 20.3)


def bau():
    g = Geo()
    rosa(g)
    grau(g)
    hinten(g)
    for s in (.06, K + .02, L - .06):
        rohr(g, FO, s, .4, 16.2, .10, .05)
    return g


def strahler():
    return []
