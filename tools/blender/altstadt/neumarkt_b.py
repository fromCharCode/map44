"""An der Frauenkirche 1 bis 3: Ostseite des Quartiers I mit der Ecke zur Töpferstraße.

Heller Putzbau mit dunklen Steinrahmen, Passagenhaus aus Naturstein mit gestaffeltem Aufbau, weißer Eckbau mit drei zurückgesetzten
Glasgeschossen. Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Staffelung aus dem Oberflächenmodell.
"""
from barocklib import *
from barocklib import _r

OX, OZ, OY = 755.0, -174.0, 0.0
INFO = {"file": "neumarkt_b.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .5,
        "notes": "An der Frauenkirche 1 bis 3: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos, Staffelgeschosse nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


S2, O16, C = E_(745.2, -145.5), E_(750.9, -160.4), E_(762.6, -189.9)
N12 = E_(750.9, -193.8)
_W = Wand([S2, O16, C])
OP = lambda s: _W.xz(s)
H1, HP, H3, HN = Wand([OP(10.2), O16, OP(26.2)]), Wand([OP(26.2), OP(35.0)]), Wand([OP(35.0), C]), Wand([C, N12])
ECK = Wand([OP(35.0), C, N12])
P1 = Profil((-.30, 20.62), (1.05, 23.1), (5.0, 25.4), (9.0, 21.4))
BO = lambda w: lambda s: float(np.interp(w.xz(s)[1] + OZ, (-193.8, -190, -178, -169, -155), (.07, .25, .57, .62, .61)))
STEIN = 'Muschelgrau'


def rahmen(g, w, s, br, y0, y1, b=.16, d=.05, mat=STEIN, ohr=0.0, k=KP):
    """vortretender Steinrahmen um eine Öffnung, ohr = seitlicher Überstand des Sturzes"""
    for q in (-1, 1):
        flaeche(g, w, *sorted((s + q * br / 2, s + q * (br / 2 + b))), y0 - b, y1, 0, d, k, 'flrtb', mat)
    flaeche(g, w, s - br / 2 - b - ohr, s + br / 2 + b + ohr, y1, y1 + b, 0, d + (.02 if ohr else 0), k, 'flrtb', mat)
    flaeche(g, w, s - br / 2, s + br / 2, y0 - b, y0, 0, d, k, 'ftb', mat)


def haus1(g):
    """Nr. 1: sechs Achsen mit dunklen Steinrahmen und durchlaufenden Leisten, geschrägte Kastengauben"""
    w, L = H1, H1.L
    X = [s - 10.2 for s in (12.85, 15.10, 17.38, 19.65, 21.92, 24.20)]
    W, b = 'PutzSand', BO(w)
    og = [(5.35, 8.10), (9.85, 11.90), (13.75, 15.82), (17.45, 19.20)]
    ops = []
    for f, (y0, y1) in enumerate(og):
        br = 1.0 if f == 0 else .95
        for s in X:
            o = Op(s, br, y0, y1)
            g.raum = 3
            g.fenster(w, o, .20, frame=None, mat=STEIN, cols=2, rows=2 if f else 3, bar=.045, rahmen=.06, glas='GlasHaus', holz='RahmenGrau', **KP)
            g.raum = 0
            rahmen(g, w, s, br, y0, y1, .16, .05, STEIN, .10)
            for q in (-1, 1):                                      # Leistenstücke neben dem Fenster
                a = s + q * (br / 2 + .16)
                flaeche(g, w, *sorted((a, a + q * .42)), y1 - .42, y1 - .32, 0, .05, KP, 'flrtb', STEIN)
            ops.append(o)
        flaeche(g, w, X[0] - 1.1, X[-1] + 1.1, y0 - .24, y0 - .16, 0, .035, KP, 'flrtb', STEIN)
    wandzug(g, w, 0, L, 4.75, 20.1, ops, mat=W, **KW)
    # Erdgeschoss: Durchgang zum Treppenhaus, drei Läden unter Markisen, Seitentür
    G = [ladenglas(g, w, 2.85, 1.42, b(2.85) + .04, 4.05, .55, 2, 1, 'TuerDunkel', W)]
    G += [ladenglas(g, w, s, 1.66, b(s) + .06, 3.95, .28, 3, 1, 'TuerDunkel', W) for s in (5.62, 8.80, 12.02)]
    G += [ladenglas(g, w, 14.25, 1.08, b(14.25) + .05, 4.05, .30, 1, 2, 'TuerDunkel', W)]
    for o in G:
        rahmen(g, w, o.c, o.w, b(o.c) - .3, o.y1, .13, .04)
    wandzug(g, w, 0, L, -.4, 4.75, G, mat=W, **KW)
    for s in (5.62, 8.80, 12.02):
        flachmarkise(g, w, s, 1.95, 4.12, 1.0, .72)
    zugleiste(g, STEIN, w, 0, L, 0, [(0, 19.98), (.06, 20.0), (.07, 20.24), (.20, 20.30), (.22, 20.56), (.30, 20.60), (0, 20.64)], **KG)
    zugleiste(g, 'Zink', w, 0, L, 0, [(.28, 20.58), (.36, 20.59), (.42, 20.64), (.43, 20.73), (.39, 20.73), (.34, 20.65), (.26, 20.67)], **N0)
    dachzug(g, w, P1, 'BiberBraun')
    for s in X:
        kastengaube(g, w, s - .1, .92, 1.35, 21.25, P1, mat='BlechWeiss', holz='RahmenGrau', vor=.10, rand=.13)
    for s in (3.2, 5.3, 7.3, 9.4, 11.5):
        kastengaube(g, w, s, .92, 1.25, 23.35, P1, mat='BlechWeiss', holz='RahmenGrau', vor=.10, rand=.13)
    brandwand(g, w, L, P1, mat='Zink', oben='Zink', unten=.6)
    rohr(g, w, L - .12, .9, 19.9, .10, .055)


HINTEN = [(7.2, 26.0), (8.9, 21.5), (10.0, 18.7)]                 # Rückseite des Passagenhauses: Tiefe und Höhe der Stufen


def passage(g):
    """Passagenhaus: Natursteinscheibe mit drei Fensterbahnen in Nischen, hohes gläsernes Portal, gestaffelter Steinaufbau"""
    w, L = HP, HP.L
    T, b = 'Travertin', BO(w)
    X = (2.35, 4.38, 6.32)
    ops = []
    for y0, y1, u, o in ((9.15, 11.90, 9.45, 11.62), (12.55, 15.40, 12.88, 15.05), (16.00, 18.90, 16.40, 18.40)):
        for s in X:
            q = Op(s, 1.12, y0, y1)
            g.fenster(w, q, .32, frame=None, mat=T, glas=None, **KP)
            r = Op(s, .80, u, o)
            g.raum = 3
            g.fenster(w, r, .16, d=-.32, frame=None, mat='TuerDunkel', cols=2, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz='TuerDunkel', **N0)
            g.raum = 0
            g.panel(w, s - .56, s + .56, y0, y1, [r], -.32, T, **KW)
            vor, g.grp = g.grp, 'nah'
            for k in range(8):
                x = s - .38 + .76 * k / 7
                g.box(w, x - .008, x + .008, u + .05, u + .82, -.31, -.29, 'TuerDunkel', faces='flr', **N0)
            g.grp = vor
            g.box(w, s - .42, s + .42, u + .80, u + .85, -.32, -.27, 'TuerDunkel', faces='flrtb', **N0)
            ops.append(q)
    p = Op(4.40, 4.95, b(4.4) - .3, 8.42)
    g.fenster(w, p, 1.30, frame=None, mat=T, glas=None, **KP)
    lochwand(g, w, 0, L, -.4, 20.9, ops + [p], mat=T, **KW)
    v = Wand([w.xz(4.40 - 2.475, -1.30), w.xz(4.40 + 2.475, -1.30)])
    y = b(4.4)
    o1, o2 = ladenglas(g, v, 2.475, 4.7, y + .05, 4.15, .10, 5, 1, 'TuerDunkel', T), ladenglas(g, v, 2.475, 4.7, 6.05, 8.30, .10, 4, 1, 'TuerDunkel', T)
    lochwand(g, v, 0, v.L, y - .3, 8.45, [o1, o2], mat='TuerDunkel', **N0)
    g.box(w, p.a, p.b, 4.35, 4.98, -1.3, .02, 'TuerDunkel', faces='ftb', **N0)
    g.box(w, p.a, p.b, 5.02, 5.14, -1.3, -.05, 'BetonHell', faces='ftb', **N0)
    brust(g, w, 4.40, 4.9, 5.10, .95)
    g.poly('Granit', [_r(w, p.a, y + .02, 0), _r(w, p.b, y + .02, 0), _r(w, p.b, y + .02, -1.3), _r(w, p.a, y + .02, -1.3)], n=(0, 1, 0), **N0)
    # gestaffelter Aufbau, jede Stufe rückt nach hinten und nach Süden ein
    for i, (t, s0, y0, y1) in enumerate(((0, 0, 20.9, 20.9), (1.0, .55, 20.9, 22.65), (2.0, .85, 22.65, 24.35), (3.0, 1.15, 24.35, 26.0))):
        if i:
            g.box(w, s0, L, y0 - .02, y1, -HINTEN[0][0], -t, T, faces='flr', **KW)
        z = -(i + 1.0) if i < 3 else -HINTEN[0][0]
        g.poly('Travertin' if i < 3 else 'Dachbahn', [_r(w, s0, y1, -t), _r(w, L, y1, -t), _r(w, L, y1, z - .02), _r(w, s0, y1, z - .02)], n=(0, 1, 0), **KG)
        if i:
            n = (.55, .85, 1.15)[i - 1] - (0, .55, .85)[i - 1]
            g.poly('Dachbahn', [_r(w, s0 - n, y0 + .001, -t), _r(w, s0, y0 + .001, -t), _r(w, s0, y0 + .001, -HINTEN[0][0]), _r(w, s0 - n, y0 + .001, -HINTEN[0][0])], n=(0, 1, 0), **KG)
    for s, q in ((0, -1), (L, 1)):
        T_ = w.t[0]
        g.poly(T, [_r(w, s, 9, 0), _r(w, s, 20.9, 0), _r(w, s, 20.9, -8.9), _r(w, s, 18.7, -8.9), _r(w, s, 18.7, -10.0), _r(w, s, 9, -10.0)], n=(T_[0] * q, 0, T_[1] * q), **KW)
    # Rückseite in drei Stufen
    f = lambda s, t: tuple(float(v_) for v_ in w.xz(s, -t))
    for (t0, y0), (t1, y1) in zip(HINTEN, HINTEN[1:] + [(None, 8.9)]):
        a = 1.15 if t0 == HINTEN[0][0] else 0
        hofwand(g, [f(L, t0), f(a, t0)], y1, y0, [(y1 + 1.0, y1 + 2.9)] if y0 - y1 > 3.4 and y1 > 9 else [(9.9, 12.0), (13.3, 15.4)] if y1 < 9 else [], T)
        if t1:
            deck(g, 'Dachbahn', [f(0, t0), f(L, t0), f(L, t1), f(0, t1)], y1, age=.4, ash=0)


def haus3(g):
    """Nr. 3: weißer Eckbau über Natursteinsockel, darüber drei gestaffelte Glasgeschosse mit dunklen Dachplatten"""
    W, F = 'PutzWeiss', 'BetonHell'
    for w, X, eg, sockel in ((H3, [s - 35.0 for s in (37.25, 39.18, 41.12, 43.00, 44.88)], 'Quarzit', 4.62), (HN, (1.75, 3.85, 5.95, 8.05, 10.15), 'SteinEck', 4.55)):
        L, b = w.L, BO(w)
        ops = []
        for y0, y1 in ((9.60, 11.55), (12.95, 14.98), (16.35, 18.35)):
            for s in X:
                o = Op(s, .86, y0, y1)
                g.raum = 3
                g.fenster(w, o, .20, frame=None, mat=F, cols=2, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz='RahmenGrau', **KP)
                g.raum = 0
                rahmen(g, w, s, .86, y0, y1, .19, .035, F)
                ops.append(o)
        for s in X:                                                # Fensterband des ersten Obergeschosses
            u = 5.80 if w is H3 else 5.05
            o = Op(s, 1.14, u, 8.25)
            g.raum = 4
            g.fenster(w, o, .24, frame=None, mat='Travertin', cols=2 if w is HN else 1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz='TuerDunkel', **KP)
            g.raum = 0
            ops.append(o)
        if w is H3:
            for p, q in zip(X, X[1:]):
                flaeche(g, w, p + .57, q - .57, 5.80, 8.25, 0, .02, KP, 'flrtb', 'Travertin')
        lochwand(g, w, 0, L, sockel, 19.75, ops, mat=W, **KW)
        G = [ladenglas(g, w, s, 1.20 if w is H3 else 1.45, b(s) + (.05 if i == 2 else .34), 4.08, .24, 2 if i == 2 else 1, 1, 'TuerDunkel', eg) for i, s in enumerate(X)]
        lochwand(g, w, 0, L, -.9, sockel, G, mat=eg, **KW)
        flaeche(g, w, 0, L, sockel - .06, sockel, 0, .02, N0, 'ftb', 'RahmenGrau')
    for s in (3.85, 8.05):
        flachmarkise(g, HN, s, 3.4, 4.30, 1.1, .62, 'SchirmGrau')
    zugleiste(g, 'BlechDunkel', ECK, 0, ECK.L, 0, [(0, 19.70), (.07, 19.71), (.07, 19.88), (-.35, 19.90)], **N0)
    # Glasgeschosse
    V = [H3, HN]
    ecke = lambda t: H3.xz(schnitt_s(H3, HN, t), -t)
    st = [(1.05, 19.86, 21.90), (2.15, 22.16, 24.05), (3.25, 24.30, 25.75)]
    for i, (t, u, o) in enumerate(st):
        c = ecke(t)
        for w, a, e in ((H3, H3.xz(0, -t), c), (HN, c, HN.xz(HN.L, -t))):
            v = Wand([a, e])
            q = Op(v.L / 2, v.L - .12, u + .04, o - .02)
            g.raum = 4
            g.fenster(v, q, .07, frame=None, mat='TuerDunkel', cols=max(4, round(v.L / 1.12)), rows=1, bar=.045, rahmen=.06, glas='GlasHaus', holz='TuerDunkel', **N0)
            g.raum = 0
            g.panel(v, 0, v.L, u, o, [q], 0, 'TuerDunkel', **N0)
        # Dachplatte mit Überstand, darunter die Terrasse
        t1 = t - .38
        P = [H3.xz(0, -t1), ecke(t1), HN.xz(HN.L, -t1)]
        g.sweep('BlechBraun', P, [(-.38, o), (0, o), (0, o + .24), (-.05, o + .26)], caps=True, smooth=False, **N0)
        for y, a in ((o + .255, t1 + .04), (u - .005, (0, st[0][0] - .38, st[1][0] - .38)[i])):
            b_ = t + 1.2 if y > o else t + .1
            for w, l, r in ((H3, lambda z: 0.0, lambda z: schnitt_s(H3, HN, z)), (HN, lambda z: schnitt_s(HN, H3, z), lambda z: HN.L)):
                g.poly('Dachbahn', [_r(w, l(a), y, -a), _r(w, r(a), y, -a), _r(w, r(b_), y, -b_), _r(w, l(b_), y, -b_)], n=(0, 1, 0), age=.35, ash=0)
    t = st[-1][0] + .75
    f = lambda w, s, d: tuple(float(v) for v in w.xz(s, -d))
    X = treff(HN, 8.9, H3, 6.3)                                    # der Flügel an der Töpferstraße reicht tiefer als der zur Frauenkirche
    deck(g, 'Dachbahn', [f(H3, 0, t), tuple(float(v) for v in ecke(t)), f(HN, HN.L, t), f(HN, HN.L, 8.9), X, f(H3, 0, 6.3)], 26.0, age=.35, ash=0)
    R3 = [(9.9, 12.0), (13.3, 15.4), (16.7, 18.8), (20.4, 22.4)]
    Y = treff(HN, 8.9, H3, 9.9)
    hofwand(g, [f(HN, HN.L, 8.9), X], 8.9, 26.0, R3, mat=W, step=2.4, br=1.1)
    hofwand(g, [Y, f(H3, 0, 9.9)], 8.9, 20.2, R3[:3], mat=W, step=2.0, br=1.0)
    a, b_, c, d = f(H3, 0, 6.3), X, Y, f(H3, 0, 9.9)               # schräg abfallende Blechfläche über dem Hof
    n = np.array([-H3.n[0][0] * 5.8, 3.6, -H3.n[0][1] * 5.8]) / math.hypot(5.8, 3.6)
    g.poly('ZinkDach', [(a[0], 26.0, a[1]), (b_[0], 26.0, b_[1]), (c[0], 20.2, c[1]), (d[0], 20.2, d[1])], n=tuple(n), age=.35, ash=0)
    # Seitenwand zum niedrigeren Nachbarn an der Töpferstraße
    q = HN.t[0]
    for i, (t, u, o) in enumerate(st):
        g.poly('TuerDunkel', [_r(HN, HN.L, u - .1, -t), _r(HN, HN.L, o + .2, -t), _r(HN, HN.L, o + .2, -8.9), _r(HN, HN.L, u - .1, -8.9)], n=(q[0], 0, q[1]), **N0)
    for x, z, a, h in ((753.8, -188.0, 1.5, 1.4), (757.4, -184.2, 1.0, 1.1)):
        p = E_(x, z)
        schacht(g, Wand([(p[0] - a, p[1] - a * .6), (p[0] + a, p[1] - a * .6)]), 0, 2 * a, 25.98, 26 + h, 0, 1.2 * a, 'BlechWeiss', **N0)


def bau():
    g = Geo()
    haus1(g)
    passage(g)
    haus3(g)
    kasten(g, [OP(10.2), O16, OP(28.2), OP(28.2 + .01), HP.xz(1.95, -1.3), HP.xz(6.85, -1.3), OP(33.05), C, N12, HN.xz(HN.L, -8.9), H3.xz(0, -8.9), H1.xz(0, -8.9)], -.5, 23)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
