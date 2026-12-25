"""Blockhaus, Dach: Hauptgesims, vier Dachflächen mit 16 großen und 12 kleinen Gauben, zwei Zwerchhäuser, zwölf Schornsteinköpfe, Lichthof"""
from blockhauslib import *

INFO = info('blockhaus_dach.glb', 'Hauptgesims, Biberschwanzdach, Gauben, Schornsteine und Lichthofdach des Blockhauses')


def eck(i, y):
    """vier Ecken der Dachlinie im Abstand i von der Flucht: SW, SO, NO, NW"""
    a, b = HU - i, HV - i
    return [(-a, y, b), (a, y, b), (a, y, -b), (-a, y, -b)]


def gesims(g):
    P = []
    for i in (2, 1, 0, 3):
        w, h = SEITE[i], HALB[i] + E
        P += [w.xz(s, d) for s, d in ((-h, E), (-4.62, E), (-4.62, M), (4.62, M), (4.62, E))]
    g.sweep('Stone', P, KRONE, closed=True, age=.42, ash=0)
    if lmlib.GROB:
        return
    for i in (0, 1, 2, 3):                                   # Blechabdeckung des vorgezogenen Mittelteils
        w = SEITE[i]
        p = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
        flaeche(g, KU, [p(-5.0, .35, 12.80), p(5.0, .35, 12.80), p(5.0, -.35, 12.99), p(-5.0, -.35, 12.99)], age=.4, ash=0)


def dach(g):
    ST = DACH if not lmlib.FLACH else [DACH[0], DACH[2], DACH[3]]
    for (a, ya), (b, yb) in zip(ST, ST[1:]):
        A, B = eck(a, ya), eck(b, yb)
        for i in range(4):
            j = (i + 1) % 4
            dachteil(g, [A[i], A[j], B[j], B[i]], .30, ZIEGEL)
            first(g, A[i], B[i], .11, ZIEGEL)
    F = eck(FI, FIRST)
    for i in range(4):
        first(g, F[i], F[(i + 1) % 4], .12, ZIEGEL)
    if not lmlib.GROB:
        q = [(x, z) for x, _, z in eck(.32, 0)]              # Rinne liegt auf der untersten Ziegelreihe
        g.sweep(KU, q, [(-.06, 13.06), (.06, 13.02), (.13, 13.06), (.15, 13.16), (.13, 13.17), (.11, 13.08), (-.02, 13.07), (-.10, 13.16)], closed=True, age=.35, ash=0)
        y = 13.33 + .10 * .75
        for i in range(4):
            a, b = eck(.86, y)[i], eck(.86, y)[(i + 1) % 4]
            schneefang(g, tuple(np.array(a) + (np.array(b) - a) * .035), tuple(np.array(b) + (np.array(a) - b) * .035), .24)
    # Blechband am First, dahinter der tiefer liegende Lichthof
    A, B = eck(FI + .05, FIRST), eck(9.5, FIRST - .04)
    for i in range(4):
        j = (i + 1) % 4
        flaeche(g, 'ZinkDach', [A[i], A[j], B[j], B[i]], age=.35, ash=0)
        k = [B[i], B[j], (B[j][0], 16.8, B[j][2]), (B[i][0], 16.8, B[i][2])]
        n = np.array([[0, 0, -1], [-1, 0, 0], [0, 0, 1], [1, 0, 0]][i], float)
        g.poly('BlechDunkel', k, n=n, age=.5, ash=0)
    C = eck(9.5, 16.8)
    flaeche(g, 'BlechDunkel', C, age=.6, ash=0)
    a, b = 5.2, 3.45
    r = [(-a, b + .9), (a, b + .9), (a, -b + .9), (-a, -b + .9)]
    g.sweep('BlechDunkel', r, [(0, 16.8), (0, 17.55), (.08, 17.57), (.08, 17.72), (-.05, 17.74)], closed=True, age=.3, ash=0)
    g.raum = 1
    flaeche(g, 'Milchglas', [(x, 17.73, z) for x, z in r], age=.1, ash=0)
    g.raum = 0


def zwerchhaus(g, w):
    """steinernes Dachhaus über der Mitte der Rampen- und Westseite: Unterbau, Schallfenster, geschweifte Anläufer, Kugel"""
    d, alt = -.42, .28
    K = dict(age=alt, ash=0)
    g.box(w, -3.42, 3.42, 12.8, 13.82, -1.6, d + .06, faces='flr', age=alt + .12, ash=1)
    g.sweep('Stone', [(-3.42, -1.6), (-3.42, d + .06), (3.42, d + .06), (3.42, -1.6)], [(0, 13.74), (.05, 13.78), (.07, 13.88), (-.5, 13.92)], w=w, age=alt + .2, ash=0)
    o = Op(0, 1.32, 14.02, 15.42, 'seg', .18, n=8)
    kurve = [(-2.32, 13.96), (-2.30, 14.22), (-2.05, 14.36), (-1.70, 14.46), (-1.36, 14.70), (-1.16, 15.02), (-1.06, 15.40), (-.98, 15.52)]
    li = glatt_(kurve, 4)
    P = li + [(-.975, 15.84), (0, 16.36), (.975, 15.84)] + [(-s, y) for s, y in li[::-1]]
    stirnwand(g, w, P, 13.88, o, d, .30, alt, ash=0)
    if not lmlib.GROB:
        for q in (-1, 1):
            Q = [(q * s, y) for s, y in li[1:-1]]
            g.sweep('Stone', Q if q < 0 else Q[::-1], [(.03, -.30), (.03, .07), (-.05, .08), (-.09, .04), (-.10, 0)], w=w, plane='v', base=d, caps=True, age=alt + .15, ash=0)
    pr = [(0, -.34), (0, .20), (-.05, .20), (-.10, .13), (-.14, .11), (-.16, .02), (-.18, 0)]
    e = 1.20
    T = [(-e, 15.84), (0, 16.48), (e, 15.84)]
    g.sweep('Stone', T, pr, w=w, plane='v', base=d, caps=True, age=alt + .1, ash=0)
    r0, g.raum = g.raum, 2
    g.fenster(w, o, .22, d=d, frame=[(.12, 0), (.12, .05), (.02, .05), (0, .03)], cols=1, rows=1, rahmen=.07, glas='BlechDunkel', holz='BlechDunkel', age=alt, ash=0)
    g.raum = r0
    if not lmlib.GROB:
        for y in np.arange(14.14, 15.55, .105):              # Lamellen
            h = o.half(y) - .06
            z = lambda s, e_, y_: (w.xz(s, e_)[0], y_, w.xz(s, e_)[1])
            flaeche(g, 'BlechDunkel', [z(-h, d - .08, y - .05), z(h, d - .08, y - .05), z(h, d - .19, y + .04), z(-h, d - .19, y + .04)], age=.5, ash=0)
            flaeche(g, 'BlechDunkel', [z(-h, d - .08, y - .062), z(h, d - .08, y - .062), z(h, d - .19, y + .028), z(-h, d - .19, y + .028)], unten=True, age=.5, ash=0)
        g.box(w, -.05, .05, 14.06, 15.58, d - .2, d - .06, 'BlechDunkel', faces='flr', **N0)
        g.box(w, -.6, .6, 14.86, 14.94, d - .2, d - .06, 'BlechDunkel', faces='ftb', **N0)
    q = lambda a, e_, y: (w.xz(a, e_)[0], y, w.xz(a, e_)[1])
    ti = lambda y: -dach_d(y) - .06
    for v in (-1, 1):
        t = w.t[0] * v
        g.poly(KU, [q(v * .95, d - .2, 13.6), q(v * .95, d - .2, 15.80), q(v * .95, ti(15.8), 15.80), q(v * .95, ti(13.7), 13.7)], n=(float(t[0]), 0, float(t[1])), age=.35, ash=0)
        F = [q(v * e, d + .20, 15.86), q(0, d + .20, 16.50), q(0, ti(16.5), 16.50), q(v * e, ti(15.86), 15.86)]
        flaeche(g, ZIEGEL, F if v < 0 else [F[1], F[0], F[3], F[2]], age=.30, ash=1)
        g.poly(KU, [q(v * e, d + .1, 15.82), q(v * e, ti(15.82), 15.82), q(v * .95, ti(15.80), 15.80), q(v * .95, d + .1, 15.80)], n=(0, -1, 0), age=.5, ash=0)
    first(g, q(0, d + .18, 16.50), q(0, ti(16.5), 16.50), .08, ZIEGEL, .02)
    x, z = w.xz(0, d + .02)
    pfahl(g, w, 0, d + .02, .14, .14, 16.36, 16.62, alt + .2)
    g.lathe('Stone', (x, z), [(.06, 16.60), (.12, 16.64), (.07, 16.70), (.13, 16.76), (.19, 16.86), (.20, 16.95), (.15, 17.08), (.07, 17.16), (0, 17.19)], 8 if lmlib.GROB else 14, age=alt + .3, ash=0)


def bau():
    g = Geo()
    gesims(g)
    dach(g)
    for i, w in enumerate(SEITE):
        for s in (-A2, -A1, A1, A2):
            gaube(g, w, s, -1.24, 1.52, Op(s, 1.06, 13.81, 15.13, 'seg', .13, n=6), 15.28, 15.86)
        for s in (-A1, 0, A1):
            gaube(g, w, s, -4.88, 1.00, Op(s, .52, 17.27, 18.05, 'seg', .08, n=4), 18.11, 18.49, alt=.22, ueb=.15)
        for s in (-6.94, 0, 6.94):
            kamin(g, w, s)
    zwerchhaus(g, SEITE[1])
    zwerchhaus(g, SEITE[3])
    r = lambda i: [(x, z) for x, _, z in eck(i, 0)]
    g.band(r(.05), 12.8, r(FI), FIRST)
    g.boden(r(FI), FIRST)
    return g


ANSICHTEN = {'luft': ansicht((-34, 34, 38), (0, 14, 0)), 'markt': ansicht((-10, 1.6, -52), (0, 15, -12)), 'gaube': ansicht((-10, 17, -22), (-9, 15.5, -14), 50)}
