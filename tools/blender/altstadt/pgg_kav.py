"""Kavaliershaus im Großen Garten (1694), viermal gesetzt; Nr. 6 mit blinder Mittelachse baut pgg_kav_b.

Fünf der acht Häuser stehen noch: gleicher quadratischer Putzbau mit gequaderten Lisenen, Dreiecksgiebel zur Hauptallee und geschweiftem
Schieferdach mit Absatz und Steinvase. Maße aus dem Frontfoto von Nr. 12, Dachprofil aus dem Oberflächenmodell.
"""
from pgglib import *
from pgglib import _r

PK = 'PutzKavalier'
OX, OZ, OY = 2415.86, 1612.35, 1.42                                # Hauptallee 12; die Giebelseite blickt bei Drehung 0 nach -V zur Hauptallee
INFO = {"file": "pgg_kav.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 16.0, "zelle": 14.0, "boden": .06,
        "notes": "Kavaliershaus im Großen Garten: Front eingemessen, Rückseite sinngemäß mit Tür, Dachprofil aus dem Oberflächenmodell."}
ANSICHTEN = {}
HB, PV, SV = 4.56, .12, .05                                        # halbe Breite der Putzfläche, Vorsprung der Lisene und ihrer Rücklage
SO, SR, GE, GT = .58, .405, 5.98, 6.40                             # Sockeloberkante, Nutraster, Gesims unten und oben
DP = [(5.16, 6.36), (4.72, 6.88), (4.26, 7.60), (3.80, 8.46), (3.36, 9.33)]      # geschweifte untere Dachfläche: halbe Breite, Höhe
KN_, FI = [(3.47, 9.35), (3.31, 9.74), (3.36, 9.75)], 11.02        # Schieferabsatz und First
AXEN = (1.83 - .10, HB, 2 * HB - 1.73)


def H(u, v):
    return (u * EU[0] + v * EV[0], u * EU[1] + v * EV[1])


def dreh(P, i):
    """Grundrisspunkte um i Viertel gedreht, Umlaufsinn bleibt"""
    for _ in range(i % 4):
        P = [(-v, u) for u, v in P]
    return P


def ecke(i, h=HB, f=PV, s=SV):
    a, b = 1.02, .81
    P = [(-(h - a), -h), (-(h - a), -h - s), (-(h - b), -h - s), (-(h - b), -h - f), (-(h - .13), -h - f), (-(h - .13), -h - s), (-h - s, -h - s)]
    P += [(q, p) for p, q in P[-2::-1]]
    return dreh(P, i)


def mittel(i, m, h=HB, f=PV, s=SV):
    """Lisene zwischen zwei Fensterachsen, m = Abstand der Mitte von der Wandmitte"""
    P = [(m - .525, -h), (m - .525, -h - s), (m - .29, -h - s), (m - .29, -h - f), (m + .29, -h - f), (m + .29, -h - s), (m + .525, -h - s), (m + .525, -h)]
    return dreh(P[::-1], i)


def wand(i):
    return Wand([H(*p) for p in dreh([(HB, -HB), (-HB, -HB)], i)])


def lisene(g, P, zu=True):
    Q = [H(*p) for p in P]
    n = int(round((GE - .28 - SO) / SR))
    if lmlib.GROB:
        g.sweep(PK, Q, [(0, SO - .02), (0, GE - .26)], **KW)
    else:
        for j in range(n):
            u, o = SO + SR * j, SO + SR * (j + 1)
            g.sweep(PK, Q, [(-.020, u), (0, u + .016), (0, o - .016), (-.020, o)], smooth=False, **KW)
    y = SO + SR * n
    g.sweep(PK, Q, [(-.02, y), (0, y + .01), (0, y + .10), (.03, y + .12), (.03, y + .16), (.05, y + .20), (.08, y + .25), (.08, GE + .02)], **KP)


def hausfenster(g, w, s, y0, y1, reihen):
    o = Op(s, 1.20, y0, y1)
    g.raum = 3
    g.fenster(w, o, .17, frame=None, mat=PK, glas='GlasHaus', cols=4, rows=reihen, bar=.036, rahmen=.075, holz='SprosseWeiss', sill=False, **KP)
    g.raum = 0
    if not lmlib.GROB:
        g.box(w, s - .06, s + .06, y0 + .03, y1 - .03, -.12, -.085, 'SprosseWeiss', faces='flr', **N0)
        if reihen == 4:
            m = (y0 + y1) / 2 + .03
            g.box(w, o.a + .03, o.b - .03, m - .055, m + .055, -.12, -.070, 'SprosseWeiss', faces='ftb', **N0)
    g.box(w, o.a, o.b, y0, y0 + .07, -.16, -.06, 'SprosseWeiss', faces='ft', **N0)
    g.box(w, o.a - .05, o.b + .05, y0 - .075, y0 + .004, -.16, .055, PK, faces='flrtb', c=.01, **KG)
    return o


def spiegel(g, w, s):
    """Putzspiegel unter dem oberen Fenster mit eingezogenen Ecken"""
    if lmlib.GROB:
        return
    a, b, u, o, k = s - .62, s + .62, 3.66, 4.20, .10
    P = [(a + k, u), (b - k, u), (b - k, u + k), (b, u + k), (b, o - k), (b - k, o - k), (b - k, o), (a + k, o), (a + k, o - k), (a, o - k), (a, u + k), (a + k, u + k)]
    g.sweep(PK, P, [(.0, 0), (-.012, .018), (-.035, .018), (-.047, 0)], w=w, plane='v', closed=True, **KG)


def seite(g, i, blind=False):
    """i: 0 Giebelseite zur Allee, 1 und 3 Traufseiten, 2 Rückseite mit Tür"""
    w = wand(i)
    F = ((1.02, HB - 1.905), (HB - .855, HB + .855), (HB + 1.905, 2 * HB - 1.02))     # Putzfelder zwischen den Lisenen
    for j, s in enumerate(AXEN):
        ops, tuer_ = [], j == 1 and i == 2
        a, b = F[j]
        if j == 1 and blind:
            wandstreifen(g, w, a, b, .72, 5.60, [], 0, .12, **KW)
            g.rect(w, a, b, .45, .72, 0, 'Stone', **KW)
            continue
        ops.append(hausfenster(g, w, s, 4.42, 5.42, 2))
        if tuer_:
            o = Op(s, 1.20, .52, 3.39)
            g.fenster(w, o, .20, frame=None, mat=PK, glas=None, sill=False, **KP)
            tuer(g, w, s, 1.20, .54, 2.72, -.18, 2, 3, 'TuerDunkel')
            g.rect(w, o.a, o.b, 2.80, 3.40, -.18, 'GlasMatt', **N0)
            g.box(w, o.a, o.b, 2.70, 2.82, -.20, -.10, 'SprosseWeiss', faces='ftb', **N0)
            for x in (s - .30, s, s + .30):
                g.box(w, x - .02, x + .02, 2.82, 3.39, -.18, -.14, 'SprosseWeiss', faces='flr', **N0)
            for t, (d, y) in enumerate(((.92, .18), (.60, .36), (.28, .54))):
                g.box(w, s - 1.0, s + 1.0, -.4, y, -.02, d + .30, 'PlattenGrau', faces='flrt', c=.012, **KG)
            ops.append(o)
        else:
            ops.append(hausfenster(g, w, s, 1.27, 3.39, 4))
        spiegel(g, w, s)
        # schmale Randstreifen, damit die gebackene Verschattung in den Winkeln der Lisenen bleibt
        wandstreifen(g, w, a, b, .45 if tuer_ else .72, 5.60, ops, 0, .12, **KW)
        if not tuer_:
            g.rect(w, a, b, .45, .72, 0, 'Stone', **KW)
    # Putzband unter dem Gesims
    for a, b in F:
        g.sweep(PK, [(a, 0), (b, 0)], [(0, 5.58), (0, 5.62), (.03, 5.65), (.03, GE + .02)], w=w, **KP)


def giebel(g):
    """Dreiecksgiebel der Alleeseite mit schrägem Gesims und Putzspiegel, dahinter kleines Satteldach"""
    w = Wand([H(5.10, -HB - PV), H(-5.10, -HB - PV)])
    m, y0, h = 5.10, GT + .06, 1.66
    k = h / m
    t = np.linspace(.35, 2 * m - .35, 3 if lmlib.FLACH else 25)
    hi = y0 - .06 + k * (m - np.abs(t - m))
    lo = np.full(len(t), GT + .02)
    for u, o in ((0, .12), (.12, .5), (.5, .88), (.88, 1)):       # in Streifen: an den drei Ecken allein wäre das ganze Feld verschattet
        g.between(w, t, lo + (hi - lo) * u, lo + (hi - lo) * o, -.02, PK, **KP)
    L = [(.05, y0), (m, y0 + h), (10.15, y0)]
    g.sweep(PK, L, [(.16, -.7), (.16, .43), (.13, .44), (.11, .39), (.03, .33), (.0, .24), (-.10, .23), (-.10, .10), (-.17, .06), (-.19, -.02)], w=w, plane='v', caps=True, fest=True, **KG)
    q = [(m - 2.75, y0 + .16), (m, y0 + .16 + 2.75 * k), (m + 2.75, y0 + .16)]
    if not lmlib.GROB:
        g.sweep(PK, q, [(0, -.03), (0, .0), (-.02, .018), (-.05, .018), (-.07, -.03)], w=w, plane='v', closed=True, **KG)
    # Schieferstreifen auf dem waagerechten Gesims
    a, b = _r(w, .14, GT + .01, .44), _r(w, 10.06, GT + .01, .44)
    g.dach('Schiefer', [a, b, _r(w, 9.9, GT + .12, -.04), _r(w, .3, GT + .12, -.04)], age=.5, ash=0)
    t = 1.85
    for s0, s1 in ((.03, m), (m, 10.17)):
        ya, yb = (y0 + .145, y0 + h + .18) if s0 < 1 else (y0 + h + .18, y0 + .145)
        dachflaeche(g, _r(w, s0, ya, .48), _r(w, s1, yb, .48), _r(w, s0, ya, -t), _r(w, s1, yb, -t), 'Schiefer', 2, .4)


def dach(g):
    R = lambda e: dreh([(-e, -e), (e, -e)], 0) + [(e, e), (-e, e), (-e, -e)]
    for (a, ya), (b, yb) in zip(DP, DP[1:]):
        dachband(g, H, R(a), R(b), ya, yb, 'Schiefer', .4)
    K = [DP[-1]] + KN_
    if not lmlib.FLACH:
        g.sweep('Schiefer', [H(*p) for p in R(0.01)[3::-1]], [(e - .01, y) for e, y in K], closed=True, smooth=False, age=.7, ash=0)
    else:
        dachband(g, H, R(DP[-1][0]), R(KN_[-1][0]), DP[-1][1], KN_[-1][1], 'Schiefer', .6)
    e = KN_[-1][0]
    for a, b in zip(R(e), R(e)[1:]):
        g.dach('Schiefer', [(H(*a)[0], KN_[-1][1], H(*a)[1]), (H(*b)[0], KN_[-1][1], H(*b)[1]), (0, FI, 0)], age=.35, ash=1.0)
    for q in dreh([(1, 1)], 0), dreh([(1, 1)], 1), dreh([(1, 1)], 2), dreh([(1, 1)], 3):
        u, v = q[0]
        gratleiste(g, H, *[(u * a, v * a, y + .01) for a, y in DP], mat='Schiefer', r=.035)
        gratleiste(g, H, (u * e, v * e, KN_[-1][1] + .01), (0, 0, FI + .01), mat='Schiefer', r=.035)
    # Rinne an den drei Seiten ohne Giebel
    g.sweep('BlechDunkel', [H(*p) for p in [(-HB - .1, -HB - .4), (-HB - .1, HB + .1), (HB + .1, HB + .1), (HB + .1, -HB - .4)]], [(.42, 6.30), (.50, 6.28), (.56, 6.32), (.57, 6.38), (.50, 6.37)], caps=True, **N0)
    # Steinvase auf der Spitze, Schornstein im hinteren Dach
    g.lathe('BlechDunkel', (0, 0), [(.42, FI - .20), (.30, FI + .03), (.16, FI + .06)], 8, **N0)
    g.box(Wand([H(.21, -.21), H(-.21, -.21)]), 0, .42, FI - .05, FI + .16, -.42, 0, 'SteinRuss', faces='flrt', c=.015, **N0)
    b = Wand([H(-.21, .21), H(.21, .21)])
    g.rect(b, 0, .42, FI - .05, FI + .16, 0, 'SteinRuss', **N0)
    vase(g, FI + .15)
    C = lambda k, l: [H(1.05 - k, 1.35 + l), H(1.05 + k, 1.35 + l), H(1.05 + k, 1.35 - l), H(1.05 - k, 1.35 - l)]
    g.sweep('Schiefer', C(.32, .56), [(0, 10.0), (0, 11.06)], closed=True, smooth=False, **KP)
    g.sweep('BlechDunkel', C(.32, .56), [(-.30, 11.05), (.09, 11.06), (.09, 11.13), (-.32, 11.15)], closed=True, smooth=False, **N0)
    if not lmlib.GROB:                                             # Fallrohr an der Rückseite
        g.tube('BlechDunkel', [(H(HB - .5, HB + .50)[0], 6.30, H(HB - .5, HB + .50)[1]), (H(HB - .5, HB + .42)[0], 6.08, H(HB - .5, HB + .42)[1]), (H(HB - .5, HB + .20)[0], 5.80, H(HB - .5, HB + .20)[1]), (H(HB - .5, HB + .20)[0], -.1, H(HB - .5, HB + .20)[1])], .045, 6, **N0)


def vase(g, y):
    """bauchige Steinvase mit Henkeln und Blattstrauß"""
    n = 8 if lmlib.GROB else 18
    g.lathe('SteinRuss', (0, 0), [(.17, y), (.17, y + .04), (.09, y + .08), (.065, y + .13), (.08, y + .16), (.17, y + .24), (.215, y + .34), (.20, y + .43), (.12, y + .51), (.11, y + .55), (.18, y + .60), (.18, y + .63), (0, y + .64)], n, **N0)
    r = np.random.default_rng(6)
    for i in range(4 if lmlib.GROB else 11):                       # Laub als dicht sitzende Ballen
        t, e = i * 2.4, .15 * math.sqrt(1 - (i % 5) / 6)
        b, u = .075 + .03 * r.random(), y + .64 + .055 * (i % 5)
        g.lathe('SteinRuss', (e * math.cos(t), e * math.sin(t)), [(0, u - b), (b * .75, u - b * .6), (b, u), (b * .7, u + b * .65), (0, u + b)], 4 if lmlib.GROB else 7, **N0)
    if not lmlib.GROB:
        for q in (-1, 1):
            g.tube('SteinRuss', [H(q * .19, 0)[:1] + (y + .30,) + H(q * .19, 0)[1:], H(q * .29, 0)[:1] + (y + .40,) + H(q * .29, 0)[1:], H(q * .24, 0)[:1] + (y + .53,) + H(q * .24, 0)[1:], H(q * .13, 0)[:1] + (y + .57,) + H(q * .13, 0)[1:]], .026, 5, **N0)


def haus(blind=False):
    g = Geo()
    g.st = PK
    for i in range(4):
        seite(g, i, blind and i == 1)
        lisene(g, ecke(i))
        for m in (-1.38, 1.38):
            lisene(g, mittel(i, m))
    # geböschter Steinsockel folgt den Lisenen
    P, k = [], (HB + .075, PV - .075, .02)                         # am Sockel sind die Vorsprünge flacher als an der Wand
    for i in (3, 2, 1, 0):
        P += ecke(i + 1, *k) + mittel(i, 1.38, *k) + mittel(i, -1.38, *k)
    if lmlib.GROB:
        P = [(-HB - .1, HB + .1), (HB + .1, HB + .1), (HB + .1, -HB - .1), (-HB - .1, -HB - .1)]
    g.sweep('SteinPalaisUnten', [H(*p) for p in P], [(.17, -.7), (.17, .03), (.05, SO - .04), (.03, SO), (-.10, SO + .01)], closed=True, **KG)
    Q = [H(*p) for p in [(-HB, HB), (HB, HB), (HB, -HB), (-HB, -HB)]]
    g.sweep(PK, Q, [(.0, GE - .02), (.215, GE - .005), (.215, GE + .07), (.25, GE + .12), (.27, GE + .14), (.27, GE + .20), (.44, GE + .22), (.45, GE + .32), (.52, GE + .36), (.54, GE + .41), (0, GT + .02)], closed=True, **KG)
    giebel(g)
    dach(g)
    e = HB + .15
    K = [H(*p) for p in [(-e, -e), (e, -e), (e, e), (-e, e)]]
    g.kol(K if flaeche2(K) < 0 else K[::-1], -.7, GT)
    K = [H(*p) for p in [(-3.6, -3.6), (3.6, -3.6), (3.6, 3.6), (-3.6, 3.6)]]
    g.kol(K if flaeche2(K) < 0 else K[::-1], GT, 9.6)
    return g


def bau():
    return haus()


def strahler():
    return []
