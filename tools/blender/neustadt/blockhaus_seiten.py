"""Blockhaus, die drei übrigen Seiten: Brückenrampe, Elbseite mit glattem Giebelfeld und Trophäe, Westnordwest; dazu das Kellergeschoss am Hang"""
from blockhauslib import *

INFO = info('blockhaus_seiten.glb', 'Rampen-, Elb- und Westseite des Blockhauses, Kellergeschoss zur Elbe mit drei Öffnungen')
KE, KD = -.27, .30                                           # Oberkante und Flucht des Kellergeschosses


def keller(g):
    """glattes Kellermauerwerk aus kleinen hellen Quadern unter einem Blechstreifen; auf der Elbseite Tür und zwei Fenster"""
    w2, w3 = SEITE[2], SEITE[3]
    e2, e3 = HU + KD, HV + KD
    u = g.uvs
    g.uvs = 1.55
    # Elbseite
    ops = [Op(0, 1.66, -3.22, -1.37, 'rect'), Op(-A1, 1.72, -2.45, -1.37, 'rect'), Op(A1, 1.72, -2.45, -1.37, 'rect')]
    a, b = -e2, HU - .2
    x = a
    for o in sorted(ops, key=lambda o: o.c):
        m = o.b + 1.0
        lochwand(g, w2, x, m, UNTEN, KE, [o], d=KD, mat='SteinHell', age=.34, ash=1)
        x = m
    g.panel(w2, x, b, UNTEN, KE, [], d=KD, mat='SteinHell', age=.34, ash=1)
    g.panel(w3, -HV + .3, e3, UNTEN, KE, [], d=KD, mat='SteinHell', age=.40, ash=1)
    wangen(g, w2, b - .01, b, UNTEN, KE, -1.0, KD, 'SteinHell', faces='r', age=.4, ash=0)
    wangen(g, w3, -HV + .3, -HV + .31, UNTEN, KE, -1.0, KD, 'SteinHell', faces='l', age=.4, ash=0)
    g.uvs = u
    q = lambda w, s, d: w.xz(s, d)
    P = [q(w3, -HV + .3, KD), q(w3, e3, KD), q(w2, b, KD)]
    g.sweep('Stone', P, [(-.02, KE - .20), (.03, KE - .17), (.05, KE - .06), (.05, KE)], age=.5, ash=0)
    g.sweep(KU, P, [(.09, KE - .03), (.09, KE + .02), (-.34, KE + .14)], age=.3, ash=0)
    for o in ops:
        g.raum = 2
        g.fenster(w2, o, .30, d=KD, frame=None, cols=2, rows=2 if o.c else 1, bar=.05, rahmen=.07, glas='GlasHaus', holz='BlechDunkel', age=.3, ash=0)
        g.raum = 0
        if o.c and not lmlib.GROB:
            gitter_(g, w2, o, KD - .10, .16)
        elif not lmlib.GROB:
            g.box(w2, o.c - .05, o.c + .05, o.y0, o.y1, KD - .28, KD - .18, 'BlechDunkel', faces='flr', **N0)


def rampentuer(g):
    """niedrige Stahltür im Sockel der mittleren Achse zur Brückenrampe"""
    w, N = SEITE[1], R - NT[1]
    g.box(w, -.62, .62, -1.6, .98, N, N + .16, faces='flrt', age=.2, ash=0)
    g.box(w, -.50, .50, -1.6, .88, N + .15, N + .17, 'TuerDunkel', faces='flrt', **N0)
    if not lmlib.GROB:
        g.box(w, -.50, .50, -.12, -.08, N + .165, N + .175, 'Eisen', faces='ftb', **N0)
        g.box(w, .34, .38, -.35, -.10, N + .17, N + .22, 'EisenHell', faces='flrtb', **N0)


def physik(g):
    m = SEITE[0]
    li = [p for i in (2, 1) for p in [SEITE[i].xz(s, d + .06) for s, d in plan(i)]]
    vo = [m.xz(s, d + .06) for s, d in plan(0) if s < -HALLE]
    hi = [m.xz(s, d + .06) for s, d in plan(0) if s > HALLE]
    ein = [m.xz(-HALLE, W + .06), m.xz(-HALLE, -5.0), m.xz(HALLE, -5.0), m.xz(HALLE, W + .06)]
    re = [SEITE[3].xz(s, d + .06) for s, d in plan(3)]
    R_ = li + vo + ein + hi + re
    Q = [R_[0]]
    for p in R_[1:]:
        if math.hypot(p[0] - Q[-1][0], p[1] - Q[-1][1]) > .02:
            Q.append(p)
    if math.hypot(Q[0][0] - Q[-1][0], Q[0][1] - Q[-1][1]) < .02:
        Q.pop()
    g.kol(Q, UNTEN, 12.8)
    g.kol([(-HU - KD, HV - .4), (HU - .2, HV - .4), (HU - .2, HV + KD), (-HU - KD, HV + KD)], UNTEN, KE)
    g.kol([(-HU - KD, -HV + .3), (-HU + .4, -HV + .3), (-HU + .4, HV + KD), (-HU - KD, HV + KD)], UNTEN, KE)


def bau():
    g = Geo()
    for i in (1, 2, 3):
        alt = ALT_[i]
        al = zufall(20 + i, alt, .16, (.0, .30, .27, .27)[i], (.0, .08, .26, .24)[i])
        pilaster_(g, i, al)
        fries_(g, i, alt)
        sockel_(g, i, alt + .10)
        for k, c in enumerate(ACHSEN):
            feld_(g, i, c, al, 'bh_waffen_%s' % ('cabca', 'bcabc', 'acbac')[i - 1][k])
        rohre(g, i, -1.4 if i == 1 else KE + .1)
    keller(g)
    rampentuer(g)
    w = SEITE[2]
    giebel(g, 2, ALT_[2])
    x, z = w.xz(0, .02)
    pfahl(g, w, 0, 0, .55, .27, 14.3, 14.72, .6)
    g.fig('bh_trophaee', x, 14.62, z, w.yaw(0), 1.0, mat='Patina')
    physik(g)
    return g


def strahler():
    w, L = SEITE[2], []
    for s in (-9.13, -2.9, 2.9, 9.13):
        L.append(((w.xz(s, 2.4)[0], -2.6, w.xz(s, 2.4)[1]), 520.0))
    for i in (1, 3):
        for s in (-9.13, 0, 9.13):
            L.append(((SEITE[i].xz(s, 1.8)[0], -.7, SEITE[i].xz(s, 1.8)[1]), 150.0))
    return L


ANSICHTEN = {'garten': ansicht((-6, -1.4, 48), (0, 8, 16)), 'west': ansicht((-46, 0, 6), (-16, 7, 0)), 'rampe': ansicht((30, .6, -26), (16, 7, -2)), 'nah': ansicht((-2, -1.4, 26), (3, 6, 16))}
