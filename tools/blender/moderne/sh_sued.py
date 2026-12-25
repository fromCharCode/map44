"""Südbau mit den Dachterrassen, Gang hinter der alten Halle und das verglaste Eingangsfoyer am Freiberger Platz (2016).

Das Foyer ist ein langer, 6,55 m hoher Riegel mit durchgehendem Fensterband, Pfosten alle 3,0 m, Schiebetür bei v 48 bis 54. Der Südbau hat zwei
Geschosse, beiderseits liegen ummauerte Dachterrassen, in der Mitte ein runder Lichthof. Grundriss und Höhen nach Kataster und
Oberflächenmodell. Geschätzt: Fenster der Hofseite, Terrassenbelag, Empfangstresen und Möbel, die Drehkreuze im Foyer.
"""
from shlib import *

MITTE = (38.0, 60.0)
INFO = info('sh_sued.glb', MITTE, zelle=34.0, teilhoehe=99.0, notes='Südbau und Eingangsfoyer der Schwimmhalle, nach Fotos und Höhenmodell eigen modelliert, Innenräume angenommen')
F0, F1, FV0, FV1 = 55.87, 64.08, 28.85, 106.5               # Foyer
FK = 6.55
SO, SR = 10.72, 10.40                                       # Attika und Dachfläche des Südbaus
SV0, SV1, S1 = 45.35, 63.55, 55.9
MA, MB = 8.0, 43.4                                          # hoher Teil zwischen den Terrassen
PF = [34.17] + [36.2 + 3.0 * i for i in range(16)]          # Pfosten der Platzseite
TUER = (48.2, 54.2)
RUND = (28.7, 55.0, 2.0)                                    # Lichthof


def foyer(g):
    o = Wand([(F1, FV1), (F1, FV0)])                        # Platzseite, von außen links ist Süden
    X = lambda v: FV1 - v
    p = [X(v) for v in PF[::-1]]
    tief = X(83.3)                                          # südlich davon steht die Sprunghalle davor
    wand_loch(g, o, TIEF, FK, [(p[0], p[-1], 1.52, 4.86)], s0=tief)
    if lmlib.GROB:
        band(g, o, p, 1.52, 4.86)
    else:
        links = [q for q in p if q <= X(TUER[1]) + .1]
        rechts = [q for q in p if q >= X(TUER[0]) - .1]
        band(g, o, links, 1.52, 4.86)
        band(g, o, rechts, 1.52, 4.86)
        eingang(g, o, X(TUER[1]), X(TUER[0]))
        for a, b in ((links[0], links[-1]), (rechts[0], rechts[-1])):
            liegend(g, o, a, b, -.14, .05, 1.52, SCHWARZ)
            g.box(o, a, b, 1.47, 1.52, 0, .05, SCHWARZ, faces='fb', **N0)
    n = Wand([(F1, FV0), (O1, FV0)])
    wand_loch(g, n, TIEF, FK, [(1.06, 2.36, 1.54, 3.74)])
    g.rect(n, 1.06, 2.36, 1.54, 3.74, -.16 if not lmlib.GROB else .02, 'ShTuer', **N0)
    if not lmlib.GROB:
        for a in (1.10, 1.70):
            g.box(n, a, a + .56, 1.58, 3.70, -.16, -.13, 'ShTuer', faces='flrtb', **N0)
        g.box(n, 1.74, 1.77, 2.5, 2.64, -.13, -.06, 'ShStahl', **N0)
        quader(g, 'ShBeton', O1 + .02, 63.2, FV0 - 1.4, FV0, .6, 1.52, weite=9.0)
        for i in range(3):                                  # Stufen neben der roten Wand
            quader(g, 'ShStufe', O1 + .02, 63.2, FV0 - 1.4 - .30 * (i + 1), FV0 - 1.4 - .30 * i, .6, 1.52 - .15 * (i + 1), weite=9.0)
    w = Wand([(F0, 66.6), (F0, FV1)])                       # Rückseite zum Hof
    fw = [(1.2 + 3.0 * i, 3.6 + 3.0 * i, 2.2, 4.86) for i in range(12)]
    wand_loch(g, w, TIEF, FK - .25, fw)
    for a, b, u, h in fw:
        band(g, w, [a, (a + b) / 2, b], u, h, raum=1)
    s = Wand([(F0, FV1), (F1 - .55, FV1)])
    g.rect(s, 0, s.L, TIEF, FK - .25, 0, PUTZ, **P)
    # Dach
    k = dict(age=.2, ash=0)
    for a, b in (((F1, FV1), (F1, FV0)), ((F1, FV0), (O1, FV0))):
        g.box(Wand([a, b]), 0, math.dist(a, b), FK - .09, FK, -.42, .045, KAPPE, faces='ftblr', **k)
    g.box(w, 0, w.L, FK - .34, FK - .25, -.30, .045, KAPPE, faces='ftb', **k)
    for q in ((O1, F1 - .4, FV0 + .4, 42.0), (F0, F1 - .4, 42.0, FV1)):
        flaeche(g, 'ShKies', *q, 6.32, True, 9.0, age=.35, ash=0)
    if lmlib.GROB:
        return
    i_ = Wand([(F1 - .42, FV0 + .4), (F1 - .42, FV1)])
    g.rect(i_, 0, i_.L, 6.32, FK - .05, 0, PUTZ, **P)
    i_ = Wand([(O1, FV0 + .42), (F1 - .4, FV0 + .42)])
    g.rect(i_, 0, i_.L, 6.32, FK - .05, 0, PUTZ, **P)


def eingang(g, o, a, b):
    """Schiebetür mit Windfang in schwarzem Rahmen"""
    ri = himmel(o)
    m = (a + b) / 2
    u, h, k = 1.50, 4.86, 3.98
    for s0, s1 in ((a, m), (m, b)):
        g.scheibe_klar(o, s0 + .03, s1 - .03, k + .1, h - .05, -.14, ri)
    for s0, s1, d in ((a, a + 1.45, -.14), (a + 1.38, m, -.21), (m, b - 1.38, -.21), (b - 1.45, b, -.14)):
        g.scheibe_klar(o, s0 + .06, s1 - .02, u + .06, k - .02, d, ri)
        for x0, x1 in ((s0, s0 + .06), (s1 - .05, s1 + .01)):
            g.box(o, x0, x1, u, k, d - .04, d + .04, SCHWARZ, faces='flr', **N0)
        for y0, y1 in ((u, u + .07), (k - .05, k + .02)):
            g.box(o, s0, s1, y0, y1, d - .04, d + .04, SCHWARZ, faces='ftb', **N0)
        g.grp = 'nah'                                       # Sicherheitsmarkierung aus kleinen hellen Punkten in zwei Reihen
        for y in (2.35, 3.05):
            for i in range(int((s1 - s0 - .2) / .11)):
                x = s0 + .12 + i * .11
                g.rect(o, x, x + .05, y, y + .05, d + .006, 'ShWeiss', **N0)
        g.grp = 'main'
    for x in (a, m, b):
        g.box(o, max(a, x - .06), min(b, x + .06), k, h, -.27, .035, SCHWARZ, faces='flr', **N0)
    for y0, y1 in ((k, k + .12), (h - .08, h)):
        g.box(o, a, b, y0, y1, -.27, .035, SCHWARZ, faces='ftb', **N0)
    for x0, x1 in ((a - .05, a + .05), (b - .05, b + .05)):
        g.box(o, x0, x1, u, k, -.27, .035, SCHWARZ, faces='flr', **N0)
    liegend(g, o, a, b, -.35, .10, u - .005, 'ShStahl')
    # Tür des Windfangs zwei Meter dahinter
    v0, v1 = FV1 - b, FV1 - a
    iw = Wand([(F1 - 2.6, v1), (F1 - 2.6, v0)])
    for i in range(4):
        x0, x1 = iw.L * i / 4, iw.L * (i + 1) / 4
        g.scheibe_klar(iw, x0 + .04, x1 - .04, u + .05, 3.9, 0, ri)
        g.box(iw, x0, x0 + .06, u, 4.0, -.04, .04, SCHWARZ, faces='flr', **N0)
    g.box(iw, 0, iw.L, 3.9, 4.95, -.06, .06, 'ShIWand', faces='fb', **N0)
    flaeche(g, 'ShMatte', F1 - 2.5, F1 - .3, v0 + .1, v1 - .1, u + .012, True, 9.0)


def suedbau(g):
    s = Wand([(W0, SV1), (S1, SV1)])
    X = lambda x: x - W0
    unten = [(X(2.0 + 3.0 * i), X(4.4 + 3.0 * i), 2.35, 4.45) for i in range(3)] + [(X(12.0), X(39.0), 1.75, 4.70)] + [(X(42.0 + 3.0 * i), X(44.4 + 3.0 * i), 2.35, 4.45) for i in range(3)]
    oben = [(X(12.0), X(39.0), 7.35, 9.55)]
    tor = (X(51.6), X(53.6), 1.45, 4.10)
    wand_loch(g, s, TIEF, SO, unten + oben + [tor])
    for a, b, u, h in unten + oben:
        n = 2 if b - a < 5 else 9
        band(g, s, rasten(a, b, (b - a) / n), u, h, raum=1 if u < 5 else 0)
        if not lmlib.GROB:
            g.box(s, a - .03, b + .03, u - .05, u, -.14, .05, KAPPE, faces='ftblr', **N0)
    g.rect(s, *tor, -.14 if not lmlib.GROB else .02, 'ShTuer', **N0)
    o = Wand([(S1, SV1), (S1, SV0)])
    g.rect(o, 0, o.L, TIEF, SO, 0, PUTZ, **P)
    n = Wand([(S1, SV0), (W0, SV0)])
    g.rect(n, 0, n.L, 6.3, SO, 0, PUTZ, **P)
    w = Wand([(W0, SV0), (W0, SV1)])
    g.rect(w, 0, w.L, 6.3, SO, 0, PUTZ, **P)
    kappe(g, eck(W0, S1, SV0, SV1), SO - .09, .34)
    # Terrassen: Holzbelag auf 6,38, Wände innen verputzt
    T = [[(W0 + .3, SV0 + .3), (MA, SV0 + .3), (MA, 51.6), (12.2, 51.6), (12.2, SV1 - .3), (W0 + .3, SV1 - .3)], [(MB, SV0 + .3), (S1 - .3, SV0 + .3), (S1 - .3, SV1 - .3), (MB, SV1 - .3)]]
    if lmlib.GROB:
        for q in ((MA, MB, SV0, SV1), (W0, MA, SV0, SV1), (MB, S1, SV0, SV1)):
            flaeche(g, 'ShKies', *q, SR if q[0] == MA else 6.38, True, 99.0, age=.35, ash=0)
        return
    for Q in T:
        platte(g, 'ShDeck', Q, 0, 6.38, weite=3.0)
        R = Q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) > 0 else Q[::-1]
        for a, b in zip(R, R[1:] + R[:1]):                  # von innen gesehen
            i = Wand([a, b])
            innen_f = abs(a[0] - b[0]) < .1 and abs(a[0] - (12.2 if Q is T[0] else MB)) < .1
            if innen_f:
                wand_loch(g, i, 6.38, SO - .05, [(.8, i.L - .8, 6.45, 9.3)])
                band(g, i, rasten(.8, i.L - .8, 2.2), 6.45, 9.3, raum=0)
            else:
                g.rect(i, 0, i.L, 6.38, SO - .05, 0, PUTZ, **P)
    # Trennwand der Westterrasse, Saunahaus auf der Ostterrasse
    quader(g, PUTZ, W0 + .3, 5.6, 51.3, 51.6, 6.38, SO - .1, weite=3.0)
    quader(g, 'ShHolz', 51.4, S1 - .32, 51.0, 59.4, 6.38, 9.45, weite=3.0)
    quader(g, PUTZ, 50.0, S1 - .31, 59.4, SV1 - .31, 6.38, SR, weite=3.0)
    wh = Wand([(51.4, 51.0), (51.4, 59.4)])
    for a, b in ((1.0, 2.0), (4.6, 7.4)):
        g.scheibe_raum(wh, a, b, 6.45, 8.6, .02, 0)
        for q in ((a - .06, a), (b, b + .06)):
            g.box(wh, *q, 6.4, 8.66, 0, .05, SCHWARZ, faces='flrt', **N0)
    for x, v in ((1.6, 47.4), (3.8, 47.4), (2.0, 55.0), (2.0, 57.2), (6.4, 60.6), (8.6, 60.6), (45.4, 48.0), (47.6, 48.0), (45.6, 56.0), (45.6, 58.2)):
        quader(g, 'ShHolz', x, x + .65, v, v + 1.9, 6.66, 6.74, weite=9.0)     # Ruheliegen
        quader(g, 'ShStahl', x + .1, x + .55, v + .2, v + 1.7, 6.38, 6.66, oben=False, weite=9.0)
    # Dachfläche des hohen Teils mit rundem Lichthof
    x, v, ra = RUND
    n = 28
    kr = [(x + ra * math.cos(2 * math.pi * i / n), v + ra * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for q in ((MA, x - 2.4, SV0 + .3, 51.6), (12.2, x - 2.4, 51.6, SV1 - .3), (x + 2.4, MB, SV0 + .3, SV1 - .3), (x - 2.4, x + 2.4, SV0 + .3, v - 2.4), (x - 2.4, x + 2.4, v + 2.4, SV1 - .3)):
        flaeche(g, 'ShKies', *q, SR, True, 6.0, age=.35, ash=0)
    f = lambda i: (x + 2.4 * max(-1, min(1, 1.42 * math.cos(2 * math.pi * i / n))), v + 2.4 * max(-1, min(1, 1.42 * math.sin(2 * math.pi * i / n))))
    for i in range(n):
        a, b = kr[i], kr[(i + 1) % n]
        c, d = f(i), f(i + 1)
        g.poly('ShKies', [(a[0], SR, a[1]), (b[0], SR, b[1]), (d[0], SR, d[1]), (c[0], SR, c[1])], n=(0, 1, 0), age=.35, ash=0)
        i_ = Wand([a, b])                                   # Innenwand des Lichthofs: Glas zwischen Putzbändern
        g.rect(i_, 0, i_.L, 9.4, SR + .30, 0, PUTZ, **P)
        g.scheibe_raum(i_, .02, i_.L - .02, 6.5, 9.4, 0, 0)
        g.rect(i_, 0, i_.L, 6.3, 6.5, 0, SCHWARZ, **N0)
        g.box(i_, -.02, .02, 6.5, 9.4, -.03, .03, SCHWARZ, faces='flr', **N0)
        o_ = Wand([(b[0] + (b[0] - x) * .1, b[1] + (b[1] - v) * .1), (a[0] + (a[0] - x) * .1, a[1] + (a[1] - v) * .1)])
        g.rect(o_, 0, o_.L, SR, SR + .30, 0, KAPPE, **N0)
        g.poly(KAPPE, [(a[0], SR + .30, a[1]), (b[0], SR + .30, b[1]), (o_.xz(0, 0)[0], SR + .30, o_.xz(0, 0)[1]), (o_.xz(o_.L, 0)[0], SR + .30, o_.xz(o_.L, 0)[1])], n=(0, 1, 0), **N0)
    platte(g, 'ShDeck', kr, 0, 6.32, weite=9.0)
    # Lichtkuppeln und Lüfter
    for a, b in ((16.0, 49.0), (20.5, 49.0), (36.0, 49.0), (16.0, 59.0), (36.0, 59.0), (39.5, 54.0)):
        quader(g, 'ShLichtkuppel', a, a + 1.1, b, b + 1.1, SR, SR + .40, weite=9.0)
    for a, b in ((18.4, 54.2), (33.4, 51.4), (39.4, 48.4)):
        g.lathe('ShStahl', (a, b), [(.12, SR), (.12, SR + .6), (.22, SR + .62), (.22, SR + .72)], 10)


def gang(g):
    """niedriger Streifen zwischen Hängedach und Südbau, in der Mitte ein verglaster Übergang"""
    flaeche(g, 'ShKies', W0, 63.0, 40.0, SV0, 6.34, True, 9.0, age=.35, ash=0)
    if lmlib.GROB:
        return
    w = Wand([(W0, 40.5), (W0, SV0)])
    g.rect(w, 0, w.L, 6.0, 6.55, 0, PUTZ, **P)
    a, b = 24.2, 31.0
    quader(g, PUTZ, a, b, 40.3, SV0 + .02, 9.4, 9.92, weite=9.0)
    for x, s in ((a, -1), (b, 1)):
        i = Wand([(x, 40.3), (x, SV0)]) if s < 0 else Wand([(x, SV0), (x, 40.3)])
        band(g, i, rasten(0, i.L, 1.3), 6.38, 9.4, d=-.05, raum=0)


def innen(g):
    if lmlib.FLACH:
        return
    y, yd = 1.50, 4.92
    boden_(g, 'ShIBoden', O1 + .02, F1 - .25, FV0 + .3, 42.6, y, 3.2)
    boden_(g, 'ShIBoden', 40.0, F1 - .25, 42.6, 66.4, y, 3.2)
    boden_(g, 'ShIBoden', F0 + .3, F1 - .25, 66.4, 83.2, y, 3.2)
    boden_(g, 'ShIBoden', 40.0, O1 + .02, 36.0, 42.6, y, 3.2)
    decke(g, 'ShIDecke', O1 + .02, F1 - .25, FV0 + .3, 42.6, yd, 3.2)
    decke(g, 'ShIDecke', 40.0, F1 - .25, 42.6, 66.4, yd, 3.2)
    decke(g, 'ShIDecke', F0 + .3, F1 - .25, 66.4, 83.2, yd, 3.2)
    decke(g, 'ShIDecke', 40.0, O1 + .02, 36.0, 42.6, yd, 3.2)
    innenwand(g, F0 + .3, F1 - .25, 66.4, 83.2, y, yd, 'ShIWand', 'WS', 3.2)
    innenwand(g, 40.0, F1 - .25, 36.0, 66.4, y, yd, 'ShIWand', 'W', 3.2)
    innenwand(g, 40.0, F0 + .3, 36.0, 66.4, y, yd, 'ShIWand', 'S', 3.2)
    innenwand(g, 40.0, O0, 36.0, 66.4, y, yd, 'ShIGruen', 'N', 3.2)
    if lmlib.GROB:
        return
    lichtleisten(g, O1 + .1, F1 - .3, FV0 + .6, 42.4, yd, 'x', 1.1, .06, 1.3, 1.45)
    lichtleisten(g, 44.0, F1 - .3, 42.6, 66.0, yd, 'x', 1.4, .06, 2.6, 1.45)
    lichtleisten(g, F0 + .4, F1 - .3, 66.6, 83.0, yd, 'x', 1.4, .06, 2.6, 1.45)
    for x, v in [(62.7, 32.0), (62.7, 37.5)] + [(a, b) for a in (46.0, 53.0, 60.0) for b in (45.0, 51.0, 57.0, 63.0)] + [(60.0, 69.5), (60.0, 75.5), (60.0, 81.0)]:
        lampe(x, yd - .5, v, 62)
    for v in (45.2, 51.2, 57.2, 63.2):                      # Stützen hinter dem Glas und im Raum
        for x in (F1 - 1.1, 57.0, 49.5):
            g.lathe('ShIBeton', (x, v), [(.16, y), (.16, yd)], 16)
    # Empfang: heller Tresen mit Holzfront, davor Drehsperren
    quader(g, 'ShIHolz', 55.9, 57.0, 55.0, 61.6, y, y + 1.05, weite=2.0)
    quader(g, 'ShIWand', 55.8, 57.1, 54.9, 61.7, y + 1.05, y + 1.11, unten=True, weite=2.0)
    for v in (56.2, 58.2, 60.2):
        quader(g, 'ShIDunkel', 56.2, 56.24, v, v + .55, y + 1.22, y + 1.58, weite=9.0)
        quader(g, 'ShIDunkel', 56.18, 56.30, v + .22, v + .33, y + 1.11, y + 1.24, weite=9.0)
    for v in (48.4, 49.7, 51.0, 52.3):
        quader(g, 'ShEdel', 54.0, 55.3, v, v + .16, y, y + .98, weite=9.0)
        for a in (0, 2.1, 4.2):
            stange(g, (54.65, y + .82, v + .16), (54.65 + .42 * math.cos(a), y + .82 - .15 * math.cos(a), v + .55), .017, 'ShEdel', 6)
    # Sitzbänke am Fenster, Schließfächer an der Rückwand des südlichen Teils
    for v in (43.2, 57.4, 60.8, 68.0, 71.4, 74.8, 78.2):
        quader(g, 'ShIHolz', F1 - 2.3, F1 - 1.75, v, v + 2.3, y + .40, y + .47, unten=True, weite=9.0)
        for q in (.15, 2.05):
            quader(g, 'ShIDunkel', F1 - 2.2, F1 - 1.85, v + q, v + q + .06, y, y + .40, weite=9.0)
    sw = Wand([(F0 + .32, 82.6), (F0 + .32, 67.0)])
    for i in range(22):
        a = .1 + i * .70
        if a + .66 < sw.L:
            for j in range(3):
                g.box(sw, a, a + .66, y + .1 + j * .66, y + .74 + j * .66, 0, .42, 'ShIBlau' if (i + j) % 3 else 'ShIWand', faces='flrt', **N0)
    for q in ((58.4, 62.6), (59.6, 40.6)):                  # Pflanzkübel
        g.lathe('ShIWand', q, [(.24, y), (.30, y + .55), (.26, y + .55), (.25, y + .48)], 14)


def schriftzug(g):
    if lmlib.GROB:
        return
    o = Wand([(F1, FV1), (F1, FV0)])
    X = lambda v: FV1 - v
    h = .165
    g.grp = 'nah'
    for y, a, b, t in ((3.17, 32.57, 29.87, 'SCHWIMMSPORTKOMPLEX'), (2.90, 32.57, 30.64, 'FREIBERGER PLATZ')):
        schrift(g, o, (X(a) + X(b)) / 2, y, h, t, .025, 'ShSchrift', dick=.14, spat=.20)
    g.grp = 'main'
    quader(g, 'ShStahl', F1, F1 + .10, 51.0, 51.3, 5.28, 5.40, unten=True, weite=9.0)      # Außenleuchte über dem Eingang


def strahler():
    if not LAMPEN:
        bau()
    return lampen_ort(LAMPEN, MITTE)


def bau():
    LAMPEN.clear()
    g = Geo()
    g.grp = 'main'
    foyer(g)
    suedbau(g)
    gang(g)
    innen(g)
    schriftzug(g)
    g.kol(eck(W0, S1, 40.4, SV1), TIEF, 6.4)
    g.kol(eck(MA, MB, SV0, SV1), 6.0, 10.6)
    g.kol(eck(O1, F1, FV0, 40.4), TIEF, 6.4)
    g.kol(eck(S1, F1, 40.4, FV1), TIEF, 6.4)
    return an_ort(g, MITTE)
