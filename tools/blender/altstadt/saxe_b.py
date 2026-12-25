"""Quartier IV an der Landhausstraße: Neumarkt 8 mit Eckfigur, das weiße Haus über der Garageneinfahrt und das rote Haus Landhausstraße 4.

Grundriss LoD2, Hausgrenzen, Achsen und Höhen aus entzerrten Frontalfotos, Dächer und die geschwungene Brandwand nach dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r
import saxe_a as sa

OX, OZ, OY = 799.0, -28.0, 0.0
INFO = {"file": "saxe_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .12,
        "notes": "Neumarkt 8 und Landhausstraße 2 bis 4: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Dächer nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


def aus(p):
    """Punkt aus dem Nachbarmodul saxe_a in dieses Modul"""
    return (p[0] + sa.OX - OX, p[1] + sa.OZ - OZ)


f_ = lambda w, s, t: tuple(float(v) for v in w.xz(s, -t))
TA, FL, SA, WS = 'PutzTaube', 'PutzFlieder', 'PutzSand', 'PutzWeiss'
ECK, NO, MITTE, ROT0 = E_(789.1, -47.2), E_(778.0, -39.8), E_(803.3, -32.2), E_(815.9, -21.0)
k_ = 7.55 / math.dist(ROT0, E_(809.3, -26.6))
WR = tuple(ROT0[i] + (E_(809.3, -26.6)[i] - ROT0[i]) * k_ for i in (0, 1))
A8, G8, WW, RR = Wand([ECK, NO]), Wand([MITTE, ECK]), Wand([WR, MITTE]), Wand([ROT0, WR])
E8 = Wand([MITTE, ECK, NO])
P8 = Profil((-.42, 16.30), (.95, 20.5), (5.2, 24.6))
PW = Profil((-.16, 18.52), (.80, 22.2), (4.9, 27.7))
PR = Profil((-.42, 18.50), (.85, 22.2), (4.9, 27.7))
OG8 = [(5.55, 7.42), (9.32, 11.22), (13.02, 14.62)]
WEG_ = lambda s: .12
BAND = 15.2                                                        # bis hier läuft das Attikageschoss an der Landhausstraße
HNO, HSO = Wand([aus(sa.HN), aus(sa.HO)]), Wand([aus(sa.HO), aus(sa.HS)])                               # Hofseite unter dem weißen Haus
BOGEN = [MITTE, E_(799.4, -30.4), E_(796.2, -27.7), E_(793.2, -25.2)]


def spiegelfeld(g, w, s, y0, y1, d=0.0, b=1.46):
    """heller Rahmen mit eingezogenen Ecken um ein graues Feld"""
    spiegel(g, w, s, b, y0, y1, d, 'PutzGreige', .13, .022)
    if not lmlib.FLACH:
        spiegel(g, w, s, b - .14, y0 + .07, y1 - .07, d + .022, TA, .13, .006)


def graufront(g, w, X, L, ris=None):
    """graue Lagen, helle Spiegel zwischen den Geschossen, Fenster in Sandsteinrahmen"""
    tief = lambda s: .07 if ris and ris[0] < s < ris[1] else 0.0
    ops = []
    for s in X:
        d = tief(s)
        for y0, y1 in OG8:
            ops.append(fenster(g, w, s, 1.10, y0, y1, d, 'glatt', 'SprosseHell', 3, SA, .19, spal=4, reihen=(2, 2)))
        flaeche(g, w, s - .72, s + .72, 4.98, 5.26, d, d + .02, KP, 'flrt', FL)
        if d == 0:
            for y0, y1 in ((7.76, 9.0), (11.55, 12.70)):
                spiegelfeld(g, w, s, y0, y1)
        else:                                                      # Mittelachse: gerade Verdachungen mit Rosettenfries
            for y in (7.62, 11.42):
                flaeche(g, w, s - 1.12, s + 1.12, y, y + .36, d, d + .05, KP, 'flrb', SA)
                g.sweep(SA, [(s - 1.52, d), (s + 1.52, d)], [(0, y + .34), (.08, y + .36), (.12, y + .46), (.24, y + .50), (.26, y + .60), (0, y + .64)], w=w, caps=True, **KG)
                vor, g.grp = g.grp, 'nah'
                for q in (-.88, -.44, 0, .44, .88):
                    g.scheibe(w, s + q, y + .18, [(.10, d + .05), (.10, d + .075), (.06, d + .08), (.045, d + .06), (0, d + .085)], 10, SA, **KP)
                g.grp = vor
                flaeche(g, w, s - .74, s + .74, y + .80, y + 1.30, d, d + .015, KP, 'flrtb', FL)
    G = [(0, L, 0.0)] if not ris else [(0, ris[0], 0.0), (ris[0], ris[1], .07), (ris[1], L, 0.0)]
    for a, e, d in G:
        wandzug(g, w, a, e, 4.65, 15.6, [o for o in ops if a < o.c < e], d=d, mat=TA, **KW)
    if ris:
        wangen(g, w, ris[0], ris[1], 4.65, 15.6, 0, .07, FL, 'lr', **KW)
        for a, e in ((ris[0], ris[0] + .52), (ris[1] - .52, ris[1])):
            lisene(g, w, a, e, 4.9, 15.0, .07, FL, .04)
    vor, g.grp = g.grp, 'nah'                                      # kleine Rosetten über den obersten Fenstern
    for s in list(X) + ([ris[0] + .26, ris[1] - .26] if ris else []):
        d = tief(s)
        g.scheibe(w, s, 15.22, [(.13, d), (.13, d + .04), (.08, d + .045), (.05, d + .02), (0, d + .05)], 12, SA, **KP)
    g.grp = vor


def ladenzone(g, w, L, liste, zw):
    """bodentiefe Fenstertüren zwischen hellen Vorlagen mit zwei Spiegeln"""
    erdgeschoss(g, w, L, liste, 4.88, FL, 0, SA, 'SteinHell', 'SprosseHell', sh=.42, weg=WEG_)
    for s, b in zw:
        flaeche(g, w, s - b / 2, s + b / 2, .45, 3.42, 0, .05, KP, 'flrt', SA)
        for y0, y1 in ((.62, 2.05), (2.25, 3.25)):
            spiegel(g, w, s, b - .12, y0, y1, .05, FL, .06 if b > .4 else 0, .018)


def haus8(g):
    """Neumarkt 8: Platzseite mit Mittelrisalit und Zwerchgaube, Seite zur Landhausstraße mit Attikageschoss"""
    w, L, ris = A8, A8.L, (5.12, 8.52)
    X = [1.92, 4.18, 6.82, 9.42, 11.70]
    graufront(g, w, X, L, ris)
    for a, e in ((.02, .50), (L - .50, L - .02)):
        lisene(g, w, a, e, 4.9, 15.0, 0, FL, .045)
    ladenzone(g, w, L, [('g', 1.95, 1.22, 3.30), ('g', 4.2, 1.18, 3.30), ('g', 6.82, 1.66, 3.36), ('g', 9.5, 1.15, 3.30), ('g', 11.75, 1.15, 3.30)], [(3.08, .46), (5.42, .46), (8.18, .46), (10.62, .46)])
    for s in (1.95, 4.2, 9.5, 11.75):
        flachmarkise(g, w, s, 1.30, 3.36, .62, .86, 'BannerRot')
    v, K = G8, G8.L
    XS = [1.42 + 2.225 * i for i in range(9)]
    graufront(g, v, XS, K)
    lisene(g, v, K - .50, K - .02, 4.9, 15.0, 0, FL, .045)
    ladenzone(g, v, K, [('g', s, 1.18, 3.30) for s in XS], [((a + b) / 2, .42) for a, b in zip(XS, XS[1:])])
    for q in range(1, 9, 2):
        flachmarkise(g, v, XS[q] + 1.1, 3.4, 3.46, .95, .45, 'SchirmHell')
    gurt(g, E8, 0, E8.L, 4.88, 0, SA, .46, .24)
    for w_, s in ((A8, .30), (A8, ris[0] + .26), (A8, ris[1] - .26), (A8, L - .30), (G8, K - .30)):
        g.box(w_, s - .33, s + .33, 4.70, 5.16, .0, .30, SA, faces='flrt', **KG)
    traufe(g, E8, 0, E8.L, 16.30, 0, SA, .92, .46)
    dachstuhl8(g, XS)
    # Zwerchgaube mit großem Bogenfenster, daneben je zwei Gauben übereinander
    bogengaube(g, w, 6.95, .10 - P8.t(16.75), 16.42, 2.02, 3.02, 3.4, .46, .62, SA, 'SprosseHell', 'Zink', True, .55, 0, 3)
    for s in (3.42, 10.62):
        bogengaube(g, w, s, .06 - P8.t(16.9), 16.62, .80, 1.28, 2.0, .20, .14, SA, 'SprosseHell', 'Zink', True, .22, 0, 2)
        bogengaube(g, w, s, .06 - P8.t(18.9), 18.66, .74, 1.12, 1.6, .16, .12, SA, 'SprosseHell', 'Zink', False, .16, 0, 2)
    for s in (XS[7] + .4, XS[8] + .1):
        bogengaube(g, v, s, .06 - P8.t(16.9), 16.62, .80, 1.28, 2.0, .20, .14, SA, 'SprosseHell', 'Zink', True, .22, 0, 2)
    # Figur auf der Konsole an der Hausecke
    c = np.array(ECK)
    r = np.array([A8.n[0][0] + G8.n[0][0], A8.n[0][1] + G8.n[0][1]])
    r /= np.linalg.norm(r)
    u = Wand([tuple(c + .12 * r + .6 * np.array([-r[1], r[0]]) * -1), tuple(c + .12 * r + .6 * np.array([-r[1], r[0]]))])
    if u.n[0] @ r < 0:
        u = Wand([u.xz(u.L), u.xz(0)])
    g.lathe(SA, tuple(c + .20 * r), [(.03, 4.55), (.10, 4.62), (.16, 4.80), (.26, 5.02), (.30, 5.10), (.40, 5.16), (.42, 5.26), (.36, 5.30), (0, 5.31)], 14, **KG)
    figur(g, 'heil_b', u, u.L / 2, 5.29, .14, 1.95, SA)
    rohr(g, A8, L - .16, .5, 15.6, .10, .05)
    rohr(g, G8, .16, .5, 15.6, .10, .05)
    kamin(g, A8, 10.2, 6.4, 24.4, 25.9, .42, .34, 'PutzCreme')


def dachstuhl8(g, XS):
    """Mansarde um die Ecke, an der Landhausstraße zwei zurückgestaffelte Fensterbänder"""
    v, K = G8, G8.L
    G = Wand([G8.xz(BAND), ECK, NO])
    dachzug(g, G, P8)
    dach(g, A8, A8.L - .02, A8.L, P8, links=lambda t: A8.L - .02, rechts=lambda t: A8.L + .046 * max(0, t))   # Zwickel an der schrägen Grenze
    # Attikageschoss: Wand, Ziegelstreifen, zweites Band, darüber das Dach
    ops = [fenster(g, v, s, .82, 16.62, 17.82, -.16, 'glatt', 'SprosseHell', 3, SA, .10, spal=2, reihen=(2, 1), quer=.6) for s in XS[:7]]
    lochwand(g, v, 0, BAND, 16.15, 18.22, ops, d=-.16, mat=TA, **KW)
    dachflaeche(g, _r(v, 0, 18.12, .10), _r(v, BAND, 18.12, .10), _r(v, 0, 18.80, -.86), _r(v, BAND, 18.80, -.86), 'Biber', 1)
    g.box(v, 0, BAND, 18.02, 18.13, -.16, .12, 'Zink', faces='fb', **N0)
    o2 = []
    for m in (2.55, 6.85, 11.15):
        for q in (-1.12, 0, 1.12):
            o2.append(Op(m + q, .74, 18.98, 19.88))
            g.raum = 3
            g.fenster(v, o2[-1], .10, d=-.80, frame=None, mat=TA, cols=2, rows=1, bar=.035, rahmen=.045, glas='GlasHaus', holz='SprosseHell', **KP)
            g.raum = 0
    lochwand(g, v, 0, BAND, 18.6, 20.18, o2, d=-.80, mat=TA, **KW)
    PB = Profil((.45, 20.12), (.80, 20.42), (5.2, 24.6))
    dach(g, v, 0, BAND, PB, 'Biber', links=lambda t: -.075 * t)
    g.sweep('Zink', [(0, -.8), (BAND, -.8)], [(.30, 20.02), (.42, 20.03), (.46, 20.14), (.34, 20.16)], w=v, caps=True, **N0)
    n = (v.t[0][0], 0, v.t[0][1])                                  # Stirnseite der Bänder über der Mansarde
    for s, q in ((BAND, 1), ):
        m = tuple(x * q for x in n)
        g.poly(TA, [_r(v, s, 16.2, -.16), _r(v, s, 18.2, -.16), _r(v, s, 18.75, -.80), _r(v, s, 20.2, -.80), _r(v, s, 20.4, -.95), _r(v, s, 16.2, -.95)], n=m, **KW)


def weisshaus(g):
    """Neubau über der Garageneinfahrt: vier schmale Achsen, dunkles Dach mit gestapelten Glaskästen"""
    w, L = WW, WW.L
    X = [1.82, 3.55, 5.78, 7.50]
    ops = []
    for s in X:
        for f, (y0, y1) in enumerate(((4.15, 6.08), (6.24, 8.42), (9.12, 11.32), (12.30, 14.42), (15.30, 17.48))):
            ops.append(ku.stock(g, w, s, 1.0, y0, y1, 0, tief=.16, fas=0, vorn=.05, spal=2, reihen=0, quer=None, raum=3, bank=False, rahmen=.06, holz='RahmenGrau', mat=SA, kp=KP))
        for y0, y1 in ((4.15, 8.42), (9.12, 11.32), (12.30, 14.42), (15.30, 17.48)):
            for q in (-1, 1):
                flaeche(g, w, *sorted((s + q * .5, s + q * .62)), y0 - .12, y1 + .12, 0, .03, KP, 'flrtb', SA)
            for a, e in ((y0 - .12, y0), (y1, y1 + .12)):
                flaeche(g, w, s - .5, s + .5, a, e, 0, .03, KP, 'ftb', SA)
        flaeche(g, w, s - .5, s + .5, 6.08, 6.24, -.10, -.02, KP, 'ftb', 'RahmenGrau')
        for y in (12.30, 15.30):
            gelaender(g, w, s, 1.0, y, .95)
        austritt(g, w, s, 9.10)
    lochwand(g, w, 0, L, 4.05, 18.3, ops, mat=WS, **KW)
    # Einfahrt: dunkle Durchfahrt mit Mittelpfeiler, darüber die Blende
    o = Op(4.62, 8.5, -.3, 2.72)
    g.fenster(w, o, 5.2, frame=None, mat='PutzGrau', glas=None, **N0)
    v = Wand([w.xz(o.a, -5.2), w.xz(o.b, -5.2)])
    g.rect(v, 0, v.L, -.3, 2.8, 0, 'BlechDunkel', **N0)
    vor, g.grp = g.grp, 'nah'
    for i in range(11):
        g.box(v, .1, v.L - .1, .1 + i * .25, .32 + i * .25, 0, .04, 'BlechDunkel', faces='ftb', **N0)
    g.grp = vor
    g.poly('Granit', [_r(w, o.a, .11, .02), _r(w, o.b, .11, .02), _r(w, o.b, .11, -5.2), _r(w, o.a, .11, -5.2)], n=(0, 1, 0), **N0)
    for d in (-.9, -4.2):
        p = w.xz(4.62, d)
        g.lathe('PutzHell', tuple(float(x) for x in p), [(.20, .05), (.20, 2.72)], 14, **N0)
    lochwand(g, w, 0, L, -.6, 2.95, [o], mat='PutzHell', **KW)
    flaeche(g, w, 0, L, 2.95, 4.05, 0, .06, KP, 'flrtb', 'PutzHell')
    for y in (2.90, 3.98):
        g.sweep(SA, [(0, 0), (L, 0)], [(0, y - .05), (.12, y - .04), (.13, y + .06), (0, y + .09)], w=w, caps=True, **KG)
    vor, g.grp = g.grp, 'nah'
    g.box(w, o.a + .3, o.b - .3, 2.38, 2.50, -.55, -.43, 'BannerRot', faces='flrtb', **N0)   # Höhenbegrenzung
    g.grp = vor
    g.sweep(SA, [(0, 0), (L, 0)], [(0, 18.05), (.05, 18.08), (.06, 18.30), (.16, 18.36), (.18, 18.50), (0, 18.56)], w=w, caps=True, **KG)
    dach(g, w, 0, L, PW, 'BiberBlau')
    for s in X:
        kastengaube(g, w, s, .98, 1.72, 19.15, PW, SA, 'RahmenGrau', .30, .10)
        kastengaube(g, w, s, .98, 1.95, 21.55, PW, SA, 'RahmenGrau', .42, .10)
        d = .42 - PW.t(21.55)
        g.box(w, s - .55, s + .55, 22.35, 22.39, d, d + .05, 'RahmenGrau', faces='flrtb', **N0)
        g.box(w, s - .55, s + .55, 21.70, 21.73, d, d + .05, 'RahmenGrau', faces='flrtb', **N0)
    rohr(g, w, L - .14, .5, 17.9, .10, .05)


def austritt(g, w, s, y):
    """schmaler Kastenbalkon vor dem Fenster"""
    a, e, t = s - .62, s + .62, .34
    g.box(w, a, e, y - .08, y, 0, t, 'RahmenGrau', faces='flrtb', **N0)
    vor, g.grp = g.grp, 'nah'
    for y1 in (y + .35, y + .68, y + 1.0):
        g.box(w, a, e, y1 - .02, y1 + .02, t - .04, t, 'RahmenGrau', faces='flrtb', **N0)
        for x in (a, e - .04):
            g.box(w, x, x + .04, y1 - .02, y1 + .02, 0, t - .04, 'RahmenGrau', faces='lrtb', **N0)
    for x in (a, e - .04):
        g.box(w, x, x + .04, y, y + 1.0, t - .04, t, 'RahmenGrau', faces='flr', **N0)
    g.grp = vor


def rocaille(g, w, s, y, h, b, mat=WS):
    """offene Bekrönung aus gegenläufigen C-Schwüngen mit Muschel, wie an den Fenstern des roten Hauses"""
    def schwung(P, r):
        P = np.array(P, float)                                     # weicher Zug durch die Stützpunkte, an den Enden dünner
        T, n = np.arange(len(P)), 7 if lmlib.GROB else 19
        u = np.linspace(0, len(P) - 1, n)
        Q = np.stack([np.interp(u, T, P[:, 0]), np.interp(u, T, P[:, 1])], 1)
        for _ in range(3):
            Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        g.tube(mat, [_r(w, s + float(a), y + float(c), .035) for a, c in Q], list(r * (.55 + .45 * np.sin(np.linspace(.15, math.pi - .15, n)))), 4 if lmlib.GROB else 6, **KP)
    if lmlib.FLACH:
        flaeche(g, w, s - b * .3, s + b * .3, y, y + h * .7, 0, .05, KP, 'flrt', mat)
        return
    e = b / 2
    if h < .5:                                                     # flache Form über dem Stichbogen
        for q in (-1, 1):
            schwung([(q * e, .02), (q * e * .92, h * .42), (q * e * .62, h * .30), (q * e * .34, h * .52), (q * .06, h * .92)], .040)
        zier(g, w, 'ta_muschel', s, y + h * .45, y + h * 1.05, .02, .40, mat)
        return
    for q in (-1, 1):
        schwung([(q * e * .74, .30 * h), (q * e * .92, .34 * h), (q * e, .16 * h), (q * e * .84, .02), (q * e * .62, .10 * h), (q * e * .60, .34 * h), (q * e * .74, .52 * h), (q * e * .62, .70 * h), (q * e * .46, .64 * h)], .048)
        schwung([(q * e * .56, .06), (q * e * .30, .16 * h), (q * e * .26, .44 * h), (q * e * .42, .66 * h), (q * e * .32, .92 * h), (q * e * .10, .98 * h), (q * .06, .80 * h)], .045)
        schwung([(q * .03, .10 * h), (q * e * .16, .30 * h), (q * e * .10, .55 * h)], .034)
        zier(g, w, 'ta_muschel', s + q * e * .80, y + .02, y + .17, .02, .30, mat)
    zier(g, w, 'ta_muschel', s, y + h * .62, y + h * 1.10, .03, .52, mat)
    flaeche(g, w, s - e * .52, s + e * .52, y - .02, y + .07, 0, .05, KP, 'flrt', mat)


def rothaus(g):
    """rotes Haus mit drei Achsen, weiße Fensterrahmen unter geschnitzt wirkenden Rocaillen"""
    w, L = RR, RR.L
    X = [1.52, 3.78, 6.08]
    ops = []
    for i, s in enumerate(X):
        for f, (y0, y1) in enumerate(((5.92, 7.82), (9.62, 11.52), (13.08, 14.82), (16.28, 17.42))):
            ops.append(fenster(g, w, s, 1.02, y0, y1, 0, 'glatt', 'SprosseHell', 3, WS, .19, .20 if f == 3 else 0, vorn=.05, spal=4, reihen=(3, 2) if f < 2 else (2, 2)))
            flaeche(g, w, s - .74, s + .74, y0 - .27, y0 - .19, 0, .10, KP, 'flrtb', WS)
            rocaille(g, w, s, y1 + .19, (.98, 1.04, .82, .34)[f] * (1.08 if i == 1 and f < 3 else 1), 1.36 if f < 3 else 1.24)
    lochwand(g, w, 0, L, 4.7, 18.0, ops, mat='PutzRot', **KW)
    erdgeschoss(g, w, L, [('g', 1.35, 1.18, 3.32), ('g', 3.98, 1.12, 3.42), ('g', 6.12, 1.12, 3.32)], 5.0, 'PutzRot', 0, WS, 'SteinHell', 'TuerDunkel', sh=.85, weg=WEG_)
    gurt(g, w, 0, L, 5.02, 0, 'PutzRot', .26, .15)
    traufe(g, w, 0, L, 18.50, 0, 'PutzHell', .58, .40)
    dach(g, w, 0, L, PR)
    for s in X:
        spitzgaube(g, w, s, .08 - PR.t(19.3), 19.25, .74, 1.30, 2.0, WS, 'SprosseHell')
        spitzgaube(g, w, s, .06 - PR.t(22.7), 22.65, .70, 1.15, 2.0, WS, 'SprosseHell')
    brandwand(g, w, L, PR, h=.12, b=.20, mat='Zink', oben='Zink', unten=.25)
    rohr(g, w, .14, .5, 17.9, .10, .05)


def daecher(g):
    """Plattformen, geschwungene Brandwand zwischen Neumarkt 8 und weißem Haus, Seite über dem Nachbarn Landhausstraße 6, Hofdach"""
    t = 4.9
    so, e5 = E_(793.0, -4.0), E_(803.0, -11.42)
    ho = treff(HNO, sa.TI, HSO, sa.TI)
    hn = f_(HNO, 2.4, sa.TI)
    B = Wand([so, ROT0])                                           # Grundstücksgrenze zum British Hotel
    n = (B.n[0][0], 0, B.n[0][1])
    s5 = float((np.array(e5) - np.array(so)) @ B.t[0])
    for Q in ([(s5 - 9.8, 23.0), (B.L - t, 23.0), (B.L - t, 27.7), (s5 - 9.8, 27.7)], [(B.L - t, 17.0), (B.L - .85, 17.0), (B.L - .85, 22.2), (B.L - t, 27.7)], [(B.L - .85, 17.0), (B.L, 17.0), (B.L, 18.4), (B.L - .85, 22.2)]):
        g.poly('PutzCreme', [_r(B, s, y, .01) for s, y in Q], n=n, **KW)
    brandwand(g, RR, .10, PR, h=.16, b=.22, mat='Zink', oben='Zink', unten=.3)
    g.sweep('Zink', [(s5 - 9.8, 0), (B.L - t, 0)], [(.05, 27.55), (.05, 27.95), (-.28, 27.95), (-.28, 27.68)], w=B, caps=True, smooth=False, **N0)
    r5 = f_(B, B.L - t, 0)
    ring = [r5, treff(RR, t, WW, t), f_(WW, WW.L, t)] + BOGEN[2:] + [hn, ho, e5]
    deck(g, 'Dachbahn', ring, 27.68, age=.4, ash=0)
    # Brandwand über Neumarkt 8: erst am Dachrand entlang, dann im Bogen zum Lichthof
    brandwand(g, WW, WW.L + .10, PW, h=.20, b=.26, mat='PutzCreme', oben='Zink', unten=3.9)
    K = [f_(WW, WW.L + .10, t - .1), BOGEN[2], BOGEN[3], hn]
    Y = [(27.7, 24.0)] * 4
    for (a, b), ((o0, u0), (o1, u1)) in zip(zip(K, K[1:]), zip(Y, Y[1:])):
        q = Wand([b, a])                                           # von Neumarkt 8 aus gesehen
        m = q if q.n[0] @ (np.array(ECK) - np.array(a)) > 0 else Wand([a, b])
        yl = (o1, u1, o0, u0) if m is q else (o0, u0, o1, u1)
        g.poly('PutzCreme', [_r(m, 0, yl[1], 0), _r(m, m.L, yl[3], 0), _r(m, m.L, yl[2], 0), _r(m, 0, yl[0], 0)], n=(m.n[0][0], 0, m.n[0][1]), **KW)
        g.poly('Zink', [_r(m, 0, yl[0] + .22, .06), _r(m, m.L, yl[2] + .22, .06), _r(m, m.L, yl[2] + .22, -.24), _r(m, 0, yl[0] + .22, -.24)], n=(0, 1, 0), **N0)
        for d, z in ((.06, 1), (-.24, -1)):
            g.poly('Zink', [_r(m, 0, yl[0] - .06, d), _r(m, m.L, yl[2] - .06, d), _r(m, m.L, yl[2] + .22, d), _r(m, 0, yl[0] + .22, d)], n=(m.n[0][0] * z, 0, m.n[0][1] * z), **N0)
    # Plattform von Neumarkt 8 bis an den Lichthof
    p = np.array(NO)
    q = -np.array(sa.N.n[0])                                       # die Grenze steht senkrecht auf der Hotelfront, 2,5 Grad schräg zu dieser
    hw = aus(sa.f_(sa.HOF[2], sa.GRENZE, 0))
    k = float((np.array(hw) - p) @ q)
    R8 = [tuple(p + q * 5.2), treff(A8, 5.2, G8, 5.2), f_(G8, .3, 5.2)] + BOGEN[2:] + [f_(HNO, 2.4, 0), aus(sa.HN), tuple(p + q * k)]
    deck(g, 'Dachbahn', R8, 24.58, age=.4, ash=0)
    for a, b in ((hw, aus(sa.HN)), (aus(sa.HN), f_(HNO, 2.4, 0))):  # Hofwände des niedrigeren Hauses
        hofwand(g, [a, b], 9.2, 24.6, [], 'PutzTasch', 9)
    x = Wand([f_(HNO, 2.4, 0), f_(HNO, 2.4, sa.TI + .3)])
    g.poly('PutzCreme', [_r(HNO, 2.4, y, -d) for d, y in ((-.18, 18.3), (sa.PI.T[1], 22.4), (sa.TI, 27.7), (sa.TI + .4, 27.7), (sa.TI + .4, 18.3))], n=(-HNO.t[0][0], 0, -HNO.t[0][1]), **KW)
    # Hofseite des weißen Hauses
    a, b = HNO.xz(2.4), HNO.xz(HNO.L)
    w = Wand([a, b])
    hofwand(g, [a, b], 9.2, 18.25, [(9.95, 11.6), (12.85, 14.6), (15.75, 17.4)], 'PutzTasch', 2.6, 1.1)
    g.sweep(SA, [(0, 0), (w.L, 0)], [(0, 18.05), (.12, 18.10), (.16, 18.34), (0, 18.42)], w=w, caps=False, **KG)
    dach(g, w, 0, w.L, sa.PI, rechts=lambda t: schnitt_s(w, HSO, t))
    for s in (1.6, 4.9):
        kastengaube(g, w, s, 1.15, 1.55, 19.0, sa.PI, 'BlechDunkel', 'RahmenGrau', .12, .10)
    # Technik
    c, h = E_(800.4, -17.6), RR.t[0]
    v = np.array([h[1], -h[0]])
    block(g, [tuple(np.array(c) + h * a_ + v * b_) for a_, b_ in ((-2.0, -1.5), (2.0, -1.5), (2.0, 1.5), (-2.0, 1.5))], 27.6, 30.2, 'BlechWeiss', 'BlechWeiss', .04)
    for x_, z_, a_, u, o in ((805.5, -20.2, .55, 27.6, 28.6), (795.6, -21.6, .5, 27.6, 28.4), (786.0, -33.6, .7, 24.5, 25.6), (791.0, -31.0, .55, 24.5, 25.4), (788.5, -35.6, .5, 24.5, 25.3)):
        c = E_(x_, z_)
        block(g, [(c[0] - a_, c[1] - a_), (c[0] + a_, c[1] - a_), (c[0] + a_, c[1] + a_), (c[0] - a_, c[1] + a_)], u, o, 'BlechWeiss', 'BlechWeiss', .02)


def bau():
    g = Geo()
    haus8(g)
    weisshaus(g)
    rothaus(g)
    daecher(g)
    f = lambda w, s, d: tuple(float(v) for v in w.xz(s, -d))
    kasten(g, [ROT0, WR, f(WW, .36, 0), f(WW, .36, 5.2), f(WW, 8.88, 5.2), f(WW, 8.88, 0), MITTE, ECK, NO, aus(sa.HN), aus(sa.HO), E_(803.0, -11.42)], -.4, 20)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
