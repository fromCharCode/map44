"""Blockhaus, Hauptfront zum Neustädter Markt: drei offene Bögen mit Freitreppen, dahinter die Vorhalle mit den Türen, Wappengiebel"""
from akademielib import ABC, schrift
from blockhauslib import *

INFO = info('blockhaus_markt.glb', 'Marktfront des Blockhauses mit begehbarer Vorhalle; Kunstaktion von 2024 weggelassen')
w = SEITE[0]
TOREN = (-A1, 0.0, A1)
BO = 1.52                                                    # halbe Breite der offenen Bögen
VI, VR, DE, FL, PO = -2.05, -5.0, 7.75, .05, .49             # Innenseite der Front, Rückwand, Decke, Boden, Podest vor den Türen


def vorhalle(g):
    r, bk = w.gegen(VI), w.vor(VR)
    # Innenseite der Pfeilerwand: unten Sandstein, über dem Kämpfer weißer Putz
    g.panel(r, -HALLE, HALLE, FL, KA, [Op(-c, 2 * BO, FL, KA, 'rect') for c in TOREN], age=.14, ash=1)
    g.panel(r, -HALLE, HALLE, KA, DE, [Op(-c, 2 * BO, KA, KA, 'arch', n=20) for c in TOREN], mat='PutzWeiss', age=.05, ash=0)
    x = [-HALLE] + [q for c in TOREN for q in (-c - BO, -c + BO)][::-1] + [HALLE]
    x = sorted(x)
    for a, b in zip(x[::2], x[1::2]):
        P = [(a, 0), (b, 0)]
        if a > -HALLE:
            P = [(a, -.5)] + P
        if b < HALLE:
            P = P + [(b, -.5)]
        g.sweep('Stone', P, KAEMPFER, w=r, age=.2, ash=0)
        g.sweep('Stone', P, [(.07, FL), (.07, .85), (.10, .90), (.10, .96), (.02, 1.0), (0, 1.02)], w=r, age=.25, ash=0)
    for c in TOREN:
        g.sweep('Stone', bogen(-c, BO), [(.30, 0), (.30, .05), (.02, .05), (0, .03), (0, 0)], w=r, plane='v', age=.12, ash=0)
        P = [(c - BO, SO - .02)] + bogen(c, BO) + [(c + BO, SO - .02)]
        g.sweep('Stone', P, [(0, 0), (0, VI - flucht(c))], w=w, plane='v', base=flucht(c), age=.14, ash=1)
    # Stirnseiten und Decke
    wangen(g, w, -HALLE - .3, -HALLE, FL, DE, VR, VI, 'PutzWeiss', faces='r', age=.05, ash=0)
    wangen(g, w, HALLE, HALLE + .3, FL, DE, VR, VI, 'PutzWeiss', faces='l', age=.05, ash=0)
    wangen(g, w, -HALLE, HALLE, DE, DE + .2, VR, VI, 'PutzWeiss', faces='b', age=.05, ash=0)
    wangen(g, w, -HALLE, HALLE, FL - .1, FL, VR, VI - .0, 'GranitGrau', faces='t', age=.25, ash=1)
    # Rückwand mit Türen, Podesten und Lampen
    ops = [Op(c, 1.66, PO, 3.62, 'seg', .36, n=8) for c in TOREN]
    g.panel(bk, -HALLE, HALLE, FL, KA, ops, age=.18, ash=1)
    g.rect(bk, -HALLE, HALLE, KA, DE, 0, 'PutzWeiss', age=.05, ash=0)
    g.sweep('Stone', [(-HALLE, 0), (HALLE, 0)], KAEMPFER, w=bk, age=.2, ash=0)
    for o in ops:
        c = o.c
        g.sweep('Stone', o.contour(), [(.24, 0), (.24, .05), (.20, .07), (.06, .06), (0, .04), (0, -.34)], w=bk, plane='v', age=.12, ash=0)
        if lmlib.FLACH:
            g.rect(bk, o.a, o.b, PO, 3.6, .02, 'NstTuerBraun', **N0)
        else:
            tuer(g, bk, c, 1.66, PO, 3.02, -.30, 2, 3, 'NstTuerBraun')
            g.box(bk, o.a, o.b, 3.02, 3.14, -.30, -.18, 'NstTuerBraun', faces='ftb', **N0)
            q = Op(c, 1.66, 3.14, 3.62, 'seg', .36, n=8)
            s = q.ss()
            u, g.raum = g.raum, 1
            g.between(bk, s, q.lo(s), q.hi(s), -.30, 'GlasHaus', age=0, ash=0)
            g.raum = u
            for e in np.linspace(o.a, o.b, 7)[1:-1]:
                t = .05 if abs(e - c) < .01 else .02
                g.box(bk, e - t, e + t, 3.14, float(q.hi(e)), -.30, -.24, 'NstTuerBraun', faces='flr', **N0)
            g.box(bk, o.a, o.b, 3.44, 3.48, -.30, -.25, 'NstTuerBraun', faces='ftb', **N0)
        block(g, bk, c - 1.5, c + 1.5, FL - .05, PO, 0, .75, .3, faces='flrt')
        for k in range(1, 3):
            y = PO - (PO - FL) * k / 3
            g.sweep('Stone', [(c - 1.5, .7), (c - 1.5, .75 + .32 * k), (c + 1.5, .75 + .32 * k), (c + 1.5, .7)], [(-.02, FL - .05), (-.02, y - .05), (.02, y - .04), (.02, y - .01), (0, y), (-.34, y)], w=bk, age=.3, ash=0)
        p = lambda s, d, y: (bk.xz(s, d)[0], y, bk.xz(s, d)[1])
        for q in (-1, 1):
            griff(g, [p(c + q * 1.42, .12, PO), p(c + q * 1.42, .12, PO + .92), p(c + q * 1.42, .62, PO + .92), p(c + q * 1.42, 1.45, FL + .92), p(c + q * 1.42, 1.45, FL)])
        if not lmlib.GROB:
            for dd in (1.1, 2.0):
                g.lathe('Eisen', bk.xz(c, dd), [(0, DE - .22), (.055, DE - .22), (.055, DE)], 10, age=0, ash=0)
    if not lmlib.GROB:                                       # Schaukasten und Gedenktafel mit unlesbarer Zeilenstruktur
        g.box(bk, 2.05, 2.75, 1.55, 2.45, 0, .07, 'NstTuerBraun', c=.01, **N0)
        g.rect(bk, 2.12, 2.68, 1.62, 2.38, .075, 'Milchglas', **N0)
        t = Front(w.xz(HALLE, VR), w.xz(HALLE, VI))
        g.box(t, -.75, .75, 1.75, 2.80, 0, .03, 'SteinHell', faces='flrtb', c=.004, age=.1, ash=0)
        vor, g.grp = g.grp, 'nah'
        al = np.random.default_rng(3)
        for k in range(12):
            b = al.uniform(.25, .60)
            y = 2.70 - k * .074
            for u, v in zip(np.linspace(-b, b, 9)[:-1], np.linspace(-b, b, 9)[1:]):
                g.box(t, u + .01, v - .02, y - .035, y, .029, .031, 'Stone', faces='f', age=.9, ash=0)
        g.grp = vor


def treppen(g):
    """fünf Stufen vom Pflaster in jeden Bogen"""
    b = BO - .10
    for c in TOREN:
        f = flucht(c)
        for k in range(5):
            y, d = FL - .14 * k, f - 1.15 + .31 * k
            g.sweep('Stone', [(c - b, d), (c + b, d)], [(-.03, y - (.2 if k < 4 else .9)), (-.03, y - .06), (.02, y - .05), (.02, y - .01), (0, y), (-.35 if k else -.6, y)], w=w, age=.22 + .05 * (k % 3), ash=0)
        p = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
        for q in (-1, 1):
            s = c + q * (b - .10)
            griff(g, [p(s, f - 1.55, FL), p(s, f - 1.55, FL + .92), p(s, f - 1.12, FL + .92), p(s, f + .10, FL + .36), p(s, f + .10, -.6)])
        x = [w.xz(c - b, 0)[0], w.xz(c + b, 0)[0]]
        zo, zu = w.xz(c, f - 1.2)[1], w.xz(c, f + .12)[1]
        rampe(g, min(x), max(x), zo, FL, zu, FL - .72)


def beschriftung(g):
    ABC.setdefault('v', (.44, [[(0, .66), (.22, 0), (.44, .66)]]))
    ABC.setdefault('z', (.40, [[(0, .66), (.40, .66), (0, 0), (.40, 0)]]))
    N = W - NT[0]
    for y, t, L in ((.50, 'Archiv der Avantgarden', 2.42), (.27, 'Egidio Marzona', 1.50)):
        b = sum(ABC[c][0] + .24 for c in t) - .24
        h = L / b
        schrift(g, w, -A2 - 1.18 + L / 2, y, h, t, N + .10, 'Eisen', dick=.17)


def physik(g):
    q = lambda s, d: w.xz(s, d)
    for a, b in ((-HALLE, -A1 - BO), (-A1 + BO, -BO), (BO, A1 - BO), (A1 + BO, HALLE)):
        g.kol([q(a, .05), q(b, .05), q(b, VI), q(a, VI)], -3.0, DE)
    g.boden([q(-HALLE, -1.4), q(HALLE, -1.4), q(HALLE, VR), q(-HALLE, VR)], FL)
    for c in TOREN:
        g.boden([q(c - 1.5, VR + .75), q(c + 1.5, VR + .75), q(c + 1.5, VR), q(c - 1.5, VR)], PO)
        x = sorted((q(c - 1.5, 0)[0], q(c + 1.5, 0)[0]))
        rampe(g, x[0], x[1], q(c, VR + .74)[1], PO, q(c, VR + 1.68)[1], FL)


def bau():
    g = Geo()
    alt = ALT_[0]
    al = zufall(11, alt, .12, .34, .07)
    pilaster_(g, 0, al)
    fries_(g, 0, alt)
    sockel_(g, 0, alt + .06, TOREN, 1.35, BO)
    for k, c in enumerate(ACHSEN):
        feld_(g, 0, c, al, 'bh_waffen_%s' % 'abcab'[k], c in TOREN)
    rohre(g, 0, -1.0)
    vorhalle(g)
    treppen(g)
    if not lmlib.GROB:
        beschriftung(g)
    giebel(g, 0, alt, vasen=True)
    x, z = w.xz(0, R + .05)
    g.fig('bh_wappen', x, 12.76, z, w.yaw(0), 1.06)
    for q in (-1, 1):
        x, z = w.xz(q * 2.98, -.02)
        g.fig('bh_vase', x, 13.62, z, w.yaw(0), 1.0, mat='Patina')
    x, z = w.xz(0, .0)
    pfahl(g, w, 0, 0, .36, .27, 14.55, 15.02, alt + .3)
    g.fig('bh_ruestung', x, 15.0, z, w.yaw(0), 1.0, mat='Patina')
    physik(g)
    return g


def strahler():
    L = [((w.xz(c, d)[0], DE - .35, w.xz(c, d)[1]), 45.0) for c in TOREN for d in (-3.0, -3.9)]
    return L + [((w.xz(s, 1.5)[0], -.45, w.xz(s, 1.5)[1]), 150.0) for s in (-9.13, -2.9, 2.9, 9.13)]


ANSICHTEN = {'platz': ansicht((-14, 1.6, -44), (0, 8, -16)), 'halle': ansicht((-5, 1.7, -14.6), (4, 2.6, -12)), 'bogen': ansicht((-9, 1.5, -24), (-6.4, 4, -16))}
