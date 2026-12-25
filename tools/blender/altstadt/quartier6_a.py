"""Chiapponisches Haus, Frauenstraße 9 und die cremeweiße Neubaufront zur Galeriestraße.

Grundriss LoD2, Achsen und Höhen aus entzerrten Schrägfotos beider Straßenseiten, Dächer nach dem Oberflächenmodell, Dachaufbauten nach dem Luftbild.
"""
from vilib import *
from vilib import _r

OX, OZ, OY = 650.0, -60.0, 0.0
INFO = {"file": "quartier6_a.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 26.0, "boden": .06,
        "notes": "Chiapponisches Haus, Frauenstraße 9 und Westfront: Grundriss LoD2, Gliederung aus entzerrten Schrägfotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}
E_ = ortsnetz(OX, OZ)
WS, RO, RG, CR, FE = 'PutzKur', 'PutzRosaHell', 'PutzRosaGrau', 'PutzKur', 'PutzSand'
FH = 'RahmenGrau'
S15, S21, S36 = 15.0, 21.3, 10.0
FS = Wand([E_(SW), E_(punkt(SW, KS, S15))])                        # Chiapponisches Haus
F9 = Wand([E_(punkt(SW, KS, S15)), E_(punkt(SW, KS, S21))])
FC = Wand([E_(punkt(IW, SW, S36)), E_(SW)])                        # Westfront, s ab Hausgrenze zum rosa Haus
ECK = Wand([E_(punkt(IW, SW, S36)), E_(SW), E_(punkt(SW, KS, S15))])
TS, TC, T9 = 13.7, 9.0, 15.2
PV = Profil((-.32, 20.15), (2.10, 25.55))
PH_ = Profil((-.20, 19.6), (1.90, 25.55))
P9 = Profil((-.40, 17.30), (1.50, 21.70), (5.60, 25.30), (9.30, 25.10), (13.6, 21.9), (T9, 17.6))
X8 = [1.07, 2.85, 4.70, 6.60, 8.45, 10.30, 12.00, 13.75]


def rolle(g, w, s, y, br=.95, mat=WS):
    """Schriftrolle aus Stuck unter dem Fenster"""
    if lmlib.FLACH:
        return
    flaeche(g, w, s - br / 2, s + br / 2, y - .13, y + .13, 0, .035, KP, 'flrtb', mat)
    for q in (-1, 1):
        g.scheibe(w, s + q * br / 2, y, [(.10, 0), (.10, .055), (.05, .065), (0, .05)], 8, mat, **KP)


def chiapponi(g):
    w = FS
    og = ((5.55, 7.65), (9.60, 11.75), (13.45, 15.40), (16.95, 18.60))
    ops = []
    for i, s in enumerate(X8):
        for f, (y0, y1) in enumerate(og):
            if i == 3 and f < 2:
                continue
            ops.append(fenster(g, w, s, .95, y0 if not (i == 3 and f == 2) else 13.0, y1, 0, 'glatt', FH, 3, WS, .20, spal=2, reihen=(2, 2) if f < 3 else (1, 2), quer=.60, tief=.17))
        if i in (0, 6):
            verdachung(g, w, s, .95, 7.86, 'giebel', 'ta_kart_muschel', .92, 1.02, .28, 0, WS, .30, .7)
            verdachung(g, w, s, .95, 11.96, 'seg', 'ta_kart_muschel', .96, 1.02, .28, 0, WS, .30, .7)
            zier(g, w, 'ta_kart_muschel', s, 15.44, 16.06, .02, 1.15, WS)
            for y in (5.05, 9.10, 12.98):
                rolle(g, w, s, y)
        elif i != 3:
            for y0, y1 in ((8.15, 9.15), (12.20, 12.98)):
                spiegelrahmen(g, w, s, 1.20, y0, y1, WS)
            spiegelrahmen(g, w, s, 1.20, 4.78, 5.22, WS)
    zier(g, w, 'ta_kart_muschel', X8[3], 15.44, 16.06, .02, 1.1, WS)
    lochwand(g, w, 0, w.L, 4.30, 19.6, ops, mat=RO, **KW)
    lad = [bogenladen(g, w, s, 2.70, 3.70, .62, FH, n=3, yk=2.55, rahmen=WS, tuer=t) for s, t in ((2.20, None), (6.60, 1), (11.10, None))]
    lad.append(bogenladen(g, w, 13.95, 1.20, 3.20, .22, FH, n=1, yk=2.40, rahmen=WS, tuer=0))
    lochwand(g, w, 0, w.L, -.8, 4.32, lad, mat=RO, **KW)
    sockel(g, w, 0, w.L, lad)
    gurt(g, w, 0, w.L, 4.65, 0, WS, .35, .13)
    gurt(g, w, 0, w.L, 16.60, 0, WS, .42, .16)
    flaeche(g, w, 0, .22, 4.65, 19.2, 0, .02, KP, 'fr', WS)
    s = X8[3]
    erkerplatte(g, w, s, 2.62, .90, 4.10, 5.02, .42, WS)
    zugleiste(g, 'Zink', Wand([w.xz(s - 1.31, 0), w.xz(s - 1.31, .9), w.xz(s + 1.31, .9), w.xz(s + 1.31, 0)]), 0, 2.62 + 1.8, 0, [(.42, 4.94), (.44, 4.97), (0, 5.05)], False, **N0)
    erkerkasten(g, w, s, 2.55, .90, [
        dict(u=4.98, o=9.10, f0=5.55, f1=7.62, br=1.52, art='drei', ges=(.40, .30), kap=8.02, fries=('ta_kart_muschel', 8.10, 8.72, 1.3)),
        dict(u=9.10, o=12.85, f0=9.80, f1=11.72, br=1.52, art='drei', ges=(.40, .30), kap=12.02, fries=('ta_muschel', 12.10, 12.44, .8), feld=(9.24, 9.60, 1.5))], RO, WS, FH, .40, True)
    for q in (-1, 1):
        figur(g, 'ta_ranke', erkerwand(w, s, 2.55, .90), .92 + 1.275 + q * .62, 8.18, .02, .42, WS)
    dockenbruest(g, w, s, 2.35, .92, 12.86, .84, WS, 7)
    traufe(g, ECK, FC.L, ECK.L, 20.12, 0, WS, 1.0, .42)
    for i in range(1, 8):
        giebelgaube(g, w, X8[i], .02, 20.84, .92, 1.24, 1.7, WS, FH, 'Zink', .20, .34, 2)


def westfront(g):
    """Neubau: glatter Putz, versetzte Fenster mit beigen Feldern, Loggien, Stichbogenläden"""
    w = FC
    z = lambda s: s - S36
    og = ((5.35, 7.75), (9.50, 11.85), (13.50, 15.55), (16.85, 18.90))
    ops = []
    for y0, y1 in og:
        for a, e, feld in ((11.05, 12.40, 1), (18.35, 19.65, 1), (21.55, 22.15, 0), (23.65, 24.95, 1), (26.35, 26.95, 0), (28.65, 29.90, 1), (35.20, 36.40, 1)):
            a, e = z(a), z(e)
            o = Op((a + e) / 2, e - a, y0, y1)
            g.raum = 3
            g.fenster(w, o, .26, frame=None, mat=CR, cols=2 if e - a > 1 else 1, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
            g.raum = 0
            ops.append(o)
            if feld:
                for p, q, u, v in ((a - .85, a, y0 - .10, y1 + .12), (e, e + .14, y0 - .10, y1 + .12), (a, e, y0 - .10, y0), (a, e, y1, y1 + .12)):
                    flaeche(g, w, p, q, u, v, 0, .012, KP, 'flrtb', FE)
            if not lmlib.GROB:                                     # Absturzstangen vor dem bodentiefen Fenster
                for y in (.28, .56, .84):
                    g.box(w, a, e, y0 + y, y0 + y + .03, -.10, -.07, FH, faces='ftb', **N0)
        for a, e in ((14.75, 17.0), (31.2, 33.2)):
            a, e = z(a), z(e)
            o = Op((a + e) / 2, e - a, y0 + .12, y1 + .02)
            g.raum = 3
            g.fenster(w, o, 1.45, frame=None, mat=CR, cols=3, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=FH, sill=False, **KP)
            g.raum = 0
            ops.append(o)
            for p, q, u, v in ((a - .13, e + .13, y0, y0 + .12), (a - .13, e + .13, y1 + .02, y1 + .14), (a - .13, a, y0 + .12, y1 + .02), (e, e + .13, y0 + .12, y1 + .02)):
                flaeche(g, w, p, q, u, v, 0, .02, KP, 'flrtb', FE)
            g.rect(w, a, e, y0 + .14, y0 + .98, -.12, 'GlasBrust', **N0)
            g.box(w, a, e, y0 + .98, y0 + 1.03, -.15, -.09, FH, faces='ftb', **N0)
    lochwand(g, w, 0, w.L, 4.0, 19.5, ops, mat=CR, **KW)
    lad = [bogenladen(g, w, z(s), 2.90, 3.55, .48, FH, n=3, yk=2.62, rahmen=CR, rb=0, tuer=t, ys=.46) for s, t in ((12.0, None), (15.6, 1), (19.3, None), (23.8, 1), (28.85, None), (32.4, 1), (35.9, None))]
    lochwand(g, w, 0, w.L, -.8, 4.02, lad, mat=CR, **KW)
    sockel(g, w, 0, w.L, lad, y=.86, rand=0)
    gurt(g, w, 0, w.L, 4.12, 0, CR, .10, .05)
    traufe(g, ECK, 0, FC.L, 20.02, 0, CR, .62, .34)
    for s in (21.35, 27.18):
        rohr(g, w, z(s), .5, 19.4, .10, .05)
    for s in (12.1, 15.5, 18.6, 22.0, 25.1, 28.3, 31.6, 34.5):
        kastengaube(g, w, z(s), 1.36, 1.78, 20.42, PV, 'Zink', FH, .30, .22)
    for s in (12.6, 15.8, 18.8, 24.7, 27.8, 30.8):
        kastengaube(g, w, z(s), 1.36, 1.70, 22.92, PV, 'Zink', FH, .22, .22)


def dach_sw(g):
    dachzug(g, ECK, PV, 'BiberGrau')
    v, u = Wand([ECK.xz(0), ECK.xz(FC.L)]), Wand([ECK.xz(FC.L), ECK.xz(ECK.L)])
    i = [innen(FC, 0, TC), None, innen(FS, FS.L, TS)]
    i[1] = treff(v, TC, u, TS)
    R = Wand([i[2], i[1], i[0]])                                   # Rückseite, von Osten nach Norden
    dachzug(g, R, PH_, 'BiberGrau')
    a, b = Wand([R.p[0], R.p[1]]), Wand([R.p[1], R.p[2]])
    ring = [innen(v, 0, 2.1), treff(v, 2.1, u, 2.1), innen(u, u.L, 2.1), innen(a, 0, 1.9), treff(a, 1.9, b, 1.9), innen(b, b.L, 1.9)]
    deck(g, 'Dachbahn', ring, 25.52, age=.3, ash=0)
    g.sweep('Zink', ring[:3], [(.06, 25.48), (.07, 25.62), (-.14, 25.64), (-.14, 25.5)], caps=True, **N0)
    g.sweep('Zink', ring[3:], [(.06, 25.48), (.07, 25.62), (-.14, 25.64), (-.14, 25.5)], caps=True, **N0)
    for q, x in ((a, a.L), (b, b.L)):
        n = int(x / 2.7)
        X = [x * (k + .5) / n for k in range(n)]
        ops = []
        for y0, y1 in ((1.3, 3.2), (5.4, 7.5), (9.5, 11.6), (13.4, 15.3), (16.8, 18.5)):
            for s in X:
                o = Op(s, 1.15, y0, y1)
                g.raum = 3
                g.fenster(q, o, .16, frame=None, mat=WS, cols=2, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=HW, **KP)
                g.raum = 0
                ops.append(o)
        lochwand(g, q, 0, x, .1, 19.7, ops, mat=WS, **KW)
        zugleiste(g, 'Zink', q, 0, x, 0, [(0, 19.42), (.18, 19.46), (.24, 19.58), (.22, 19.66), (0, 19.68)], True, **N0)
        for s in X[1:-1]:
            kastengaube(g, q, s, 1.20, 1.60, 20.3, PH_, 'Zink', FH, .25, .2)
    # Treppenhauskern im Hofwinkel und Technik auf dem Flachdach
    P = [E_(p) for p in ((647.6, -60.2), (651.0, -60.5), (650.6, -64.4), (647.3, -64.1))]
    block(g, P, .1, 25.5, WS, 'Dachbahn', .15)
    block(g, [E_(p) for p in ((643.9, -55.6), (647.4, -55.8), (647.2, -59.0), (643.6, -58.8))], 25.4, 26.5, 'Zink', 'Zink', .08)
    # freie Giebelseite über dem rosa Haus und über Nr. 9
    seitenwand(g, FC, 0, PV, WS, -1, 18.0, 2.1)
    g.poly(WS, [_r(FC, 0, y, -t) for t, y in ((2.1, 18.0), (2.1, 25.62), (TC - 1.9, 25.62), (TC, 19.6), (TC, 18.0))], n=(-FC.t[0][0], 0, -FC.t[0][1]), **KW)
    seitenwand(g, FS, FS.L, PV, WS, 1, 17.0, 2.1)
    g.poly(WS, [_r(FS, FS.L, y, -t) for t, y in ((2.1, 17.0), (2.1, 25.62), (TS - 1.9, 25.62), (TS, 19.6), (TS, 17.0))], n=(FS.t[0][0], 0, FS.t[0][1]), **KW)
    kasten(g, [FC.xz(0), E_(SW), FS.xz(FS.L), i[2], i[1], i[0]], -.4, 22.0)


def haus9(g):
    w = F9
    X = [1.05, 2.95, 4.80]
    ops = []
    for i, s in enumerate(X):
        for y0, y1 in ((5.80, 7.90), (9.80, 11.80), (13.60, 15.20)):
            ops.append(fenster(g, w, s, .95, y0, y1, 0, 'glatt', HW, 3, WS, .19, spal=2, reihen=(2, 2), quer=.60, tief=.17))
        if i == 1:
            verdachung(g, w, s, .95, 8.10, 'giebel', 'ta_kart_muschel', .90, 1.02, .28, 0, WS, .30, .7)
            verdachung(g, w, s, .95, 12.0, 'seg', 'ta_kart_muschel', .94, 1.02, .28, 0, WS, .30, .7)
            zier(g, w, 'ta_kart_muschel', s, 15.30, 15.92, .02, 1.1, WS)
        else:
            for y0, y1 in ((8.42, 9.20), (12.34, 13.12)):
                spiegelrahmen(g, w, s, 1.10, y0, y1, WS)
    lochwand(g, w, 0, w.L, 4.30, 16.8, ops, mat=RG, **KW)
    lad = [bogenladen(g, w, s, 1.28, 3.50, .24, FH, n=2, yk=2.55, rahmen=WS, tuer=t) for s, t in zip(X, (None, 0, None))]
    lochwand(g, w, 0, w.L, -.8, 4.32, lad, mat=RG, **KW)
    sockel(g, w, 0, w.L, lad)
    gurt(g, w, 0, w.L, 4.62, 0, WS, .32, .12)
    traufe(g, w, 0, w.L, 17.28, 0, WS, .76, .40)
    rohr(g, w, .14, .5, 16.6, .10, .05)
    dach(g, w, .02, w.L - .02, P9, 'BiberNeu')
    for s in X:
        bogengaube(g, w, s, .02, 17.86, .92, 1.75, 1.9, .20, .16, WS, HW, 'Zink', False, .22, 0, 2)
    for s in (2.0, 3.9):
        bogengaube(g, w, s, -2.05, 21.55, .82, 1.50, 1.9, .20, .16, WS, HW, 'Zink', False, .22, 0, 2)
    kamin(g, w, 5.7, 7.2, 25.0, 27.1, .5, .36, WS)
    hofwand(g, [innen(w, w.L, T9 - .1), innen(w, 0, T9 - .1)], .1, 17.8, [(1.3, 3.2), (5.6, 7.6), (9.6, 11.6), (13.5, 15.1)], WS, 2.6, 1.05)
    kasten(g, [w.xz(0), w.xz(w.L), innen(w, w.L, T9), innen(w, 0, T9)], -.4, 20.0)


def bau():
    g = Geo()
    chiapponi(g)
    westfront(g)
    dach_sw(g)
    haus9(g)
    return g


def strahler():
    return []
