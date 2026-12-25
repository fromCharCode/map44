"""Schloss Eckberg, Hauptbau: Speisezimmerblock mit Laube, Salon, Ostbau mit Erker, Treppenachteck und Eingangshalle.
Maße und Quellen siehe ecklib.py; Türme in eck_turm.py, Nordflügel mit Wintergarten in eck_nord.py.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from ecklib import *
from ecklib import _an_ as _an, seiten

INFO = {"file": "eck_haus.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 20.0, "zelle": 24.0, "boden": -.6,
        "notes": "Schloss Eckberg, Hauptbau: Grundriss LoD2, Höhen aus drei Fotos mit gelösten Kameras."}
ANSICHTEN = {
    'foto211': _an((-20.5, 23.6, 76.9), (-1, 8, 5), 46), 'foto134': _an((-38.4, 1.7, 19.9), (-8, 8, 0), 66), 'foto209': _an((14, 1.2, -45), (2, 6.5, -8), 40, (30, 35)), 'halle': _an((7, 1.8, -19), (6, 3.6, -8), 62, (30, 35)),
    'laube': _an((-20, 1.7, 9), (-9, 4, 4), 60, (215, 38)), 'veranda': _an((3, 3.5, 25), (6, 4, 9), 50), 'ost': _an((36, 5, 8), (18, 7, -1), 50, (120, 40)), 'dach': _an((-8, 40, 30), (4, 10, 0), 50),
    'erker': _an((-7, 5, 23), (-3.5, 6, 10.8), 46), 'halleinnen': _an((8.7, 1.8, -8.6), (3, 2.6, -7), 80, (30, 30)),
}

A0, A1, AN, AS = -7.25, .50, -4.30, 9.60                            # Speisezimmerblock
SW, SO_, SN, SS = .50, 10.65, -5.50, 8.35                           # Salon und Vorzimmer
BO, BN = 19.10, -5.50                                               # Ostbau
KN = [(10.65, 8.75), (13.50, 12.00)]                                # Schräge zum großen Turm
OK_C, OK_A = (-1.70, -7.30), 4.05                                   # Treppenachteck
TN = (13.15, -7.35)                                                 # runder Turm (eck_turm)
HX0, HX1, HZ = 1.90, 11.30, -9.10                                   # Eingangshalle
LX, LZ0, LZ1 = -10.25, .30, 9.00                                    # Laube
G9, GSA, G0, G1, GO_, GD = 15.43, 11.57, 15.52, 13.68, 13.35, 10.72  # Oberkanten der Kranzgesimse


def okt(c, a):
    e = a * math.tan(math.pi / 8)
    return [(c[0] + x, c[1] + z) for x, z in ((-e, a), (e, a), (a, e), (a, -e), (e, -a), (-e, -a), (-a, -e), (-a, e))]


def speisezimmer(g):
    P = [(A0, AN), (A0, AS), (A1, AS), (A1, AN)]
    W, S_, O_, N_ = seiten(P + P[:1])
    z = lambda v: v - AN
    ow, os_ = [], []
    for c in (1.65, 4.38, 7.12):
        ow.append(gruppe(g, W, z(c), 1.46, 11.22, 13.36, 2, stufen=(12.42,), rand=.14, oben=.12))
        verdachung(g, W, z(c) - .92, z(c) + .92, 13.78)
        ow.append(gruppe(g, W, z(c), 1.46, 7.10, 8.95, 2, stufen=(8.10,), rand=.14, oben=.12))
        verdachung(g, W, z(c) - .92, z(c) + .92, 9.42)
    s = Op(z(-.9), .30, 7.9, 9.3)
    licht(g, W, s, .25, 0)
    ow.append(s)
    # Fenstertüren zur Laube
    for c in (1.68, 4.36, 7.02):
        t = Tudor(z(c), 1.42, 1.42, 4.10, .56)
        g.fenster(W, t, .30, d=0, frame=[(.12 if lmlib.FLACH else .16, 0), (.12 if lmlib.FLACH else .16, .03), (.08, .05), (0, .01)], mat=GW, cols=2, rows=4, holz=HO, glas='GlasHaus', rahmen=.08, age=.35, ash=0)
        ow.append(t)
    x = lambda v: v - A0
    f2 = gruppe(g, S_, x(-3.50), 1.34, 11.0, 13.18, 2, stufen=(12.25,), rand=.15, oben=.13)
    verdachung(g, S_, x(-3.50) - .90, x(-3.50) + .90, 13.60)
    wandzug(g, P, 1.0, G9 - .2, {0: ow, 1: [f2]}, True)
    for i, (w, ops) in enumerate(((W, ow), (S_, []), (O_, []), (N_, []))):
        sockel(g, w, 0, w.L, -.6, 1.06, ops)
    sockelkante(g, P, 1.06, geschlossen=True)
    # Gurt rings, am Erker und an der Laube unterbrochen
    gurt(g, [(A0, AS), (-5.5, AS)], GS)
    gurt(g, [(-1.6, AS), (A1, AS)], GS)
    erker(g)
    # Dach: flaches Walmdach hinter der Brüstung
    bruestung(g, P, G9, .80, 1.62, True, teile=(5, 3, 5, 3))
    walm(g, [(A0 + .28, AN + .28), (A0 + .28, AS - .28), (A1 - .28, AS - .28), (A1 - .28, AN + .28)], G9 + .05, 16.92)
    fallrohr(g, W, z(9.45), .2, 14.9)
    g.kol(ecke_z(P), -.6, G9 + .8)


def walm(g, R, y0, y1, mat=KU):
    """Walmdach über einem Rechteck (Ecken NW, SW, SO, NO); First längs der längeren Seite"""
    (x0, z0), _, (x1, z1), _ = R
    bx, bz = x1 - x0, z1 - z0
    h = min(bx, bz) / 2
    a, b = ((x0 + h, (z0 + z1) / 2), (x1 - h, (z0 + z1) / 2)) if bx > bz else (((x0 + x1) / 2, z0 + h), ((x0 + x1) / 2, z1 - h))
    A_, B_ = (a[0], y1, a[1]), (b[0], y1, b[1])
    e = [(x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)]
    if bx > bz:
        F = [[e[0], e[1], A_], [e[1], e[2], B_, A_], [e[2], e[3], B_], [e[3], e[0], A_, B_]]
    else:
        F = [[e[3], e[0], A_], [e[0], e[1], B_, A_], [e[1], e[2], B_], [e[2], e[3], A_, B_]]
    for f in F:
        g.dach(mat, f, **k(.3))


def erker(g):
    """zweigeschossiger Kastenerker der Elbseite mit dreibahnigen Fenstern und Altan"""
    P = [(-5.5, AS), (-5.5, 10.80), (-1.6, 10.80), (-1.6, AS)]
    L_, F, R_ = seiten(P)
    s = F.L / 2
    # Erdgeschoss: über den Bahnen eine Reihe blinder Felder
    q0 = gruppe(g, F, s, 2.32, 2.20, 4.72, 3, stufen=(3.86,), rand=.20, oben=.92)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for i in range(3):
            c = s + (i - 1) * .82
            for q in (-1, 1):
                o = Klee(c + q * .17, .30, 4.90, 5.28, .15)
                g.sweep(GW, o.contour(), [(.025, .03), (.02, .055), (0, .035)], w=F, plane='v', **k(.5))
            for y in (2.6, 3.9, 5.2):
                if i != 1:
                    schild(g, F, s + (i - 1) * 1.27, y, .11, .13, .03)
        g.grp = vor
    q1 = gruppe(g, F, s, 2.24, 7.22, 9.40, 3, stufen=(8.62,), rand=.20, oben=.17, bank=False)
    kel = Op(s + .15, .74, .02, .74)
    g.fenster(F, kel, .25, d=.10, frame=None, mat=GW, glas='Kuebel', holz=None, age=.5, ash=0)
    wandzug(g, P, 1.0, 9.9, {1: [q0, q1]})
    for w in (L_, F, R_):
        sockel(g, w, 0, w.L, -.6, 1.06, [kel] if w is F else [])
    sockelkante(g, P, 1.06)
    gurt(g, P, 6.20)
    gurt(g, P, 7.08)
    for i in range(3):
        c = s + (i - 1) * .82
        if not lmlib.FLACH:
            g.sweep(GW, [(c - .22, 6.36), (c - .22, 6.76), (c + .22, 6.76), (c + .22, 6.36)], [(.05, 0), (.05, .03), (.01, .03), (0, .005)], w=F, plane='v', closed=True, **k(.4))
        schild(g, F, c, 6.56, .24, .28, 0)
    altan(g, P, 10.22, .86, (1, 2, 1))
    g.poly('Zink', [(-5.4, 10.24, AS), (-5.4, 10.24, 10.7), (-1.7, 10.24, 10.7), (-1.7, 10.24, AS)], n=(0, 1, 0), **k(.4))
    g.kol(ecke_z(P), -.6, 11.05)


def altan(g, P, y, hb, teile, art='wechsel', dick=.24, unten=.30, alt=.45):
    """geschlossene Brüstung ohne Zinnen über einem Gesims (Erker, Laube, Eingangshalle)"""
    g.sweep(GW, P, [(0, y - unten), (.04, y - unten + .01), (.09, y - .18), (.17, y - .12), (.20, y - .08), (.20, y - .035)], caps=True, smooth=False, **k(alt))
    g.sweep(KU, P, [(.20, y - .04), (.21, y - .035), (.21, y - .005), (-dick, y + .012)], smooth=False, **k(.25))
    for w, m in zip(seiten(P), teile):
        L = w.L
        pf = .20
        for i in range(m + 1):
            s = min(max(L * i / m, pf / 2), L - pf / 2)
            g.box(w, s - pf / 2, s + pf / 2, y, y + hb, -dick, .0, GW, faces='flrt', **k(alt))
            if not lmlib.GROB:
                r = Wand([w.xz(s + pf / 2, -dick), w.xz(s - pf / 2, -dick)])
                g.rect(r, 0, pf, y, y + hb, 0, GW, **k(alt))
        for i in range(m):
            a, b = L * i / m + (pf if i == 0 else pf / 2), L * (i + 1) / m - (pf if i == m - 1 else pf / 2)
            if b - a > .12:
                feld(g, w, a, b, y, y + hb - .06, -dick, .0, art, i, alt, .12)
    g.sweep(GW, P, [(-.0, y + hb - .10), (.05, y + hb - .06), (.06, y + hb), (-dick - .05, y + hb + .01), (-dick - .05, y + hb - .08), (-dick, y + hb - .10)], caps=True, smooth=False, **k(alt + .12))


def laube(g):
    """offene Gartenhalle vor dem Speisezimmer: drei Tudorbögen nach Westen, einer nach Süden, breite Freitreppe"""
    P = [(LX, -1.75), (LX, LZ1), (A0, LZ1)]
    W, S_ = seiten(P)
    z = lambda v: v + 1.75
    x = lambda v: v - LX
    F0 = 1.42
    bw = [Tudor(z((a + b) / 2), b - a, F0, 4.22, 1.10) for a, b in ((.84, 3.06), (3.54, 5.89), (6.24, 8.57))]
    bs = [Tudor(x((-9.81 - 7.49) / 2), 2.32, F0, 4.12, 1.12)]
    for w, B, a in ((W, bw, z(.30)), (S_, bs, 0)):
        for o in B:
            g.fenster(w, o, .44, d=0, frame=[(.13, 0), (.13, .04), (.08, .055), (.045, .02), (0, .0)], mat=GW, glas=None, holz=None, sill=False, age=.38, ash=0)
        g.panel(w, a, w.L, F0, 5.92, B, mat=GW, **k(.36))
        r = Wand([w.xz(w.L - (.0 if w is S_ else .44), -.44), w.xz(a + (.44 if w is S_ else 0), -.44)])
        rb = [Tudor(r.L + a + (.44 if w is S_ else 0) - o.c - (0 if w is S_ else 0), o.w, F0, o.y1, o.rise) for o in B]
        g.panel(r, 0, r.L, F0, 5.70, rb, mat=GW, **k(.3))
    # geschlossenes Stück am Zwischenbau, Sockel
    g.rect(W, 0, z(.30), .9, 5.92, 0, MW, **k(.5, 1.0))
    for w in (W, S_):
        g.rect(w, 0, w.L, -.6, F0 - .10, .06, MW, **k(.62, 1.0))
    g.sweep(GW, P, [(.06, F0 - .16), (.10, F0 - .13), (.10, F0), (-.5, F0 + .004)], caps=True, smooth=False, **k(.5))
    g.poly('Platten', [(LX + .02, F0, -1.7), (LX + .02, F0, LZ1 - .02), (A0, F0, LZ1 - .02), (A0, F0, -1.7)], n=(0, 1, 0), **k(.4, 1.0))
    g.poly('PutzCreme', [(LX + .4, 5.69, -1.7), (LX + .4, 5.69, LZ1 - .4), (A0, 5.69, LZ1 - .4), (A0, 5.69, -1.7)], n=(0, -1, 0), **k(.3))
    if not lmlib.GROB:                                              # Gratrippen der drei Joche
        vor, g.grp = g.grp, 'nah'
        for a, b in ((.6, 3.30), (3.30, 6.06), (6.06, 8.7)):
            for p, q in (((LX + .44, a), (A0, b)), ((LX + .44, b), (A0, a))):
                t = np.linspace(0, 1, 9)
                g.tube(GW, [(p[0] + (q[0] - p[0]) * v, 4.55 + 1.10 * math.sin(v * math.pi) ** .7, p[1] + (q[1] - p[1]) * v) for v in t], .055, 5, **k(.35))
        g.grp = vor
    altan(g, P, 6.22, .84, (4, 1), 'pass')
    gelaender(g, [(LX + .1, -1.6), (LX + .1, LZ1 - .1), (A0 - .1, LZ1 - .1)], 7.0, .28, zickzack=False)
    g.poly('Dachbahn', [(LX + .2, 6.24, -1.75), (LX + .2, 6.24, LZ1 - .2), (A0, 6.24, LZ1 - .2), (A0, 6.24, -1.75)], n=(0, 1, 0), **k(.5))
    # Freitreppe: acht Stufen, am Nordende schräg angeschnitten
    n = 8
    for i in range(n):
        y1 = F0 - .02 - (F0 - .02) * i / n
        a, b = LX - .08 - .36 * i, LX - .08 - .36 * (i + 1)
        q = Wand([(b, -.55 + .30 * i), (b, 8.62)])
        g.box(q, 0, q.L, y1 - F0 / n - .01, y1, -.36, .02, 'Platten', faces='flrt', **k(.55))
        if i == n - 1 or lmlib.GROB:
            pass
        g.col += [(a, y1, q.p[0][1]), (b, y1, q.p[0][1]), (b, y1, 8.62), (a, y1, q.p[0][1]), (b, y1, 8.62), (a, y1, 8.62)]
    v = [(LX - .1, 8.62), (LX - 2.95, 8.62), (LX - 2.95, 8.98), (LX - .1, 8.98)]                   # südliche Wange mit Handlauf
    t = Wand([v[1][:1] + (8.98,), (LX - .05, 8.98)])
    for w, y in ((t, 0), (Wand([(LX - .05, 8.62), (LX - 2.95, 8.62)]), 1)):
        s = np.array([0, w.L])
        hi = np.array([.12, F0 + .02]) if y == 0 else np.array([F0 + .02, .12])
        g.between(w, s, np.full(2, -.4), hi, 0, GW, **k(.55))
    g.poly(GW, [(LX - 2.95, .12, 8.98), (LX - .05, F0 + .02, 8.98), (LX - .05, F0 + .02, 8.62), (LX - 2.95, .12, 8.62)], n=(-.4, .9, 0), **k(.6))
    g.rect(Wand([(LX - 2.95, 8.62), (LX - 2.95, 8.98)]), 0, .36, -.4, .12, 0, GW, **k(.55))
    if not lmlib.FLACH:
        for h in (.45, .9):
            g.tube('Eisen', [(LX - 2.9, .14 + h, 8.8), (LX - .1, F0 + h, 8.8)], .02, 5, **k(0))
        for i in range(6):
            u = i / 5
            g.tube('Eisen', [(LX - 2.9 + 2.8 * u, .1 + 1.3 * u, 8.8), (LX - 2.9 + 2.8 * u, .1 + 1.3 * u + .92, 8.8)], .016, 4, **k(0))
    # Kollision: Boden, Pfeiler, Dachterrasse
    g.boden(ecke_z([(LX - .1, -1.75), (LX - .1, LZ1), (A0, LZ1), (A0, -1.75)]), F0)
    for a, b in ((-1.75, .84), (3.06, 3.54), (5.89, 6.24), (8.57, LZ1)):
        g.kol(ecke_z([(LX, a), (LX + .44, a), (LX + .44, b), (LX, b)]), -.6, 5.7)
    g.kol(ecke_z([(-7.49, LZ1 - .44), (A0, LZ1 - .44), (A0, LZ1), (-7.49, LZ1)]), -.6, 5.7)
    g.kol(ecke_z([(LX, -1.75), (LX, LZ1), (A0, LZ1), (A0, -1.75)]), 5.7, 6.24)
    g.kol(ecke_z([(LX, LZ1 - .1), (LX, LZ1 - .02), (-9.8, LZ1 - .02), (-9.8, LZ1 - .1)]), -.6, 5.7)


def zwischenbau(g):
    """Verbindungsbau zwischen Laube und Westturm: vier Bahnen über zwei Reihen, Tür zum Garten"""
    P = [(-12.5, -11.0), (-12.5, -1.75), (A0, -1.75)]
    W, S_ = seiten(P)
    x = lambda v: v + 12.5
    o = gruppe(g, S_, x(-10.18), 2.60, 6.72, 9.86, 4, stufen=(), rand=.12, oben=.12, rise=.30, bank=False)
    if not lmlib.FLACH:                                             # Zwischenfeld mit Blendbögen
        g.box(S_, x(-10.18) - 1.30, x(-10.18) + 1.30, 8.02, 8.86, -.26, -.02, GW, faces='ftb', **k(.35))
        if not lmlib.GROB:
            for i in range(4):
                c = x(-10.18) + (i - 1.5) * .68
                for q in (-1, 1):
                    p = Klee(c + q * .13, .22, 8.14, 8.62, .11)
                    g.sweep(GW, p.contour(), [(.02, -.02), (.015, .01), (0, -.01)], w=S_, plane='v', **k(.5))
    t = Op(x(-11.35), .92, .80, 2.60)
    g.fenster(S_, t, .22, d=0, frame=[(.12, 0), (.12, .03), (0, .02)], mat=GW, glas=None, holz=None, age=.4, ash=0)
    tuer(g, S_, t.c, t.w, t.y0, t.y1, -.20, 1, 3, 'TuerHolz')
    ob = gruppe(g, S_, x(-11.35), .92, 2.82, 4.10, 3, rand=.10, oben=.08, pfosten=.08, bank=False)
    hof_ = gruppe(g, W, 11.0 - 6.6, 2.10, 7.05, 9.0, 3, rand=.14, oben=.12, mitte=.25)
    wandzug(g, P, -.6, GD - .2, {0: [hof_], 1: [o, t, ob]}, alt=.5)
    gurt(g, [(-12.5, -1.75), (LX, -1.75)], GS)
    bruestung(g, P, GD, .95, 1.70, teile=(4, 2), enden=(True, False))
    fallrohr(g, S_, x(-10.55), 7.1, 10.3)
    # Dach zwischen Hof und Speisezimmer
    for q in ([(-12.25, 10.85, -11), (-12.25, 10.85, -2.0), (-9.0, 12.6, -2.0), (-9.0, 12.6, -11)], [(-9.0, 12.6, -11), (-9.0, 12.6, -2.0), (A0, 12.6, -2.0), (A0, 12.6, -4.3), (-5.6, 12.6, -4.3), (-5.6, 12.6, -11)]):
        g.dach(KU, q, **k(.35))
    n = Wand([(-5.6, -11.0), (-12.5, -11.0)])
    g.rect(n, 0, n.L, 9.2, GD + .05, 0, MW, **k(.5, 1.0))
    g.between(n, np.array([0, 3.4, n.L - .25]), np.full(3, GD), np.array([12.6, 12.6, 10.85]), 0, MW, **k(.5, 1.0))
    for a, b in (((-5.6, -4.3), (-5.6, -11.0)), ((A0, -4.3), (-5.6, -4.3))):      # Rückseite unter dem flachen Dachteil
        v = Wand([a, b])
        g.rect(v, 0, v.L, 8.6, 12.6, 0, MW, **k(.5, 1.0))
    v = Wand([(-9.0, -2.0), (A0, -2.0)])
    g.rect(v, 0, v.L, GD, 12.6, 0, 'Zink', **k(.4))
    v = Wand([(-12.25, -2.0), (-9.0, -2.0)])
    g.between(v, np.array([0, v.L]), np.full(2, GD), np.array([10.85, 12.6]), 0, 'Zink', **k(.4))
    g.kol(ecke_z([(-12.5, -11), (-12.5, -1.75), (A0, -1.75), (A0, -4.3), (-5.6, -4.3), (-5.6, -11)]), -.6, 11.6)


def salon(g):
    """Elbseite des Salons: drei Fenstertüren unter gemeinsamer Verdachung, darüber die Reihe der neun Bögen"""
    w = Wand([(SW, SS), (SO_, SS)])
    x = lambda v: v - SW
    ops = []
    for c, y0 in ((2.62, 2.36), (5.06, 1.58), (7.52, 2.36)):
        ops.append(gruppe(g, w, x(c), 1.44, y0, 5.12, 2, stufen=() if y0 < 2 else (4.18,), holzriegel=(4.18,) if y0 < 2 else (), rand=.24, oben=.36, bank=y0 > 2, holz='TuerHolz' if y0 < 2 else HO, rise=.42))
    verdachung(g, w, x(1.55), x(8.95), 5.80, 0, .24)
    if not lmlib.GROB:                                              # Fischblasen in den Bogenfeldern
        vor, g.grp = g.grp, 'nah'
        for c in (2.62, 5.06, 7.52):
            for q in (-1, 1):
                g.sweep(GW, blase(x(c) + q * .42, 5.14, .30, 90 - q * 60, q), [(.02, .03), (.015, .05), (0, .035)], w=w, plane='v', closed=True, **k(.5))
            schild(g, w, x(c), 5.22, .16, .2, .03)
        g.grp = vor
    fe_ = []
    for a, b, blind in ((1.52, 3.80, 0), (3.92, 6.25, 1), (6.37, 8.72, 0)):
        fe_.append(gruppe(g, w, x((a + b) / 2), b - a, 7.24, 9.60, 3, stufen=() if blind else (8.36,), rand=.06, oben=.12, dep=.10 if blind else .30, glas=GW if blind else 'GlasHaus', holz=None if blind else HO, bank=False, rise=.42))
    lochwand(g, w, 0, w.L, 1.0, GSA - .2, ops + fe_, mat=MW, **k(.45, 1.0))
    g.rect(w, 0, w.L, -.6, 1.0, .05, MW, **k(.6, 1.0))
    gurt(g, [(SW, SS), (SO_, SS)], 7.16)
    bruestung(g, [(SW, SS), (SO_, SS)], GSA, .76, 1.62, teile=(4,), enden=(False, False))
    fallrohr(g, w, w.L - .22, 1.6, 10.9)
    # Nordseite des Vorzimmers über der Eingangshalle
    n = Wand([(HX1 + .6, SN), (2.35, SN)])
    xn = lambda v: HX1 + .6 - v
    on = []
    for c in (9.30, 6.42, 3.55):
        on.append(gruppe(g, n, xn(c), 1.40, 7.0, 9.05, 2, stufen=(8.22,), rand=.14, oben=.12))
        verdachung(g, n, xn(c) - .92, xn(c) + .92, 9.52, .46)
    for c, y0 in ((9.25, 2.35), (6.25, 2.35), (3.45, 2.35)):
        on.append(gruppe(g, n, xn(c), 1.36, y0, 5.0, 2, stufen=(4.05,), rand=.10, oben=.10))
    # Schaukasten unter dem mittleren Fenster
    if not lmlib.FLACH:
        g.box(n, xn(6.25) - .72, xn(6.25) + .72, .62, 1.95, 0, .12, 'Eisen', faces='flrtb', **k(0))
        g.rect(n, xn(6.25) - .62, xn(6.25) + .62, .74, 1.83, .125, 'Milchglas', **k(0))
    lochwand(g, n, 0, n.L, 0, GSA - .2, on, mat=MW, **k(.4, 1.0))
    bruestung(g, [(HX1 + .6, SN), (2.35, SN)], GSA, .80, 1.66, teile=(3,), enden=(False, False))
    # Satteldach mit Kupferdeckung und Ausstieg
    zf = 1.4
    for z0, z1 in ((SS - .26, zf), (SN + .26, zf)):
        g.dach(KU, [(SW, GSA + .3, z0), (SO_, GSA + .3, z0), (SO_, 13.85, z1), (SW, 13.85, z1)], **k(.3))
    if not lmlib.FLACH:
        d = Wand([(6.9, 4.2), (8.1, 4.2)])
        g.box(d, 0, 1.2, 12.7, 13.28, -1.0, 0, 'Zink', faces='flrt', **k(.4))
    g.kol(ecke_z([(SW, SN), (SW, SS), (SO_, SS), (SO_, SN)]), -.6, 12.6)


def ostbau(g):
    """Bibliothek und Gesellschaftszimmer: der nördliche Teil höher, nach Osten ein Polygonerker und ein großes Doppelfenster"""
    # südlicher Teil mit der Schräge
    P1 = [(SO_, 1.10), KN[0], KN[1], (14.4, 11.4)]
    W, K_, _ = seiten(P1)
    t = gruppe(g, K_, 2.02, 1.22, 1.58, 4.05, 2, holzriegel=(3.30,), rand=.17, oben=.18, bank=False, holz='TuerHolz', rise=.24)
    f1 = gruppe(g, K_, 2.02, 1.72, 7.10, 9.22, 2, holzriegel=(8.35,), rand=.20, oben=.22, rise=.40)
    verdachung(g, K_, .82, 3.22, 9.72, 0, .22)
    f2 = gruppe(g, K_, 2.02, 1.30, 11.0, 12.22, 3, rand=.22, oben=.22, bank=False)
    g.rect(W, 0, W.L, -.6, G1 - .2, 0, MW, **k(.5, 1.0))            # ganz herunter: Die Salonwand endet kurz vor der Schräge
    lochwand(g, K_, 0, K_.L, -.6, G1 - .2, [t, f1, f2], mat=MW, **k(.45, 1.0))
    schild(g, K_, 2.02, 5.6, .42, .5, 0)
    gurt(g, KN, 7.02)
    bruestung(g, [(SO_, 1.10), KN[0], KN[1]], G1, .86, 1.72, teile=(4, 2), enden=(False, True))
    O1 = [(16.6, 8.75), (17.0, 8.45), (18.5, 8.20), (18.5, 1.10), (18.5, .4)]
    ws = seiten(O1)
    w = ws[2]                                                       # s läuft von z = 8,2 nach Norden
    z = lambda v: 8.20 - v
    gr = [gruppe(g, w, z(5.55), 1.36, 7.12, 9.30, 2, holzriegel=(8.42,), rand=.17, oben=.30, bank=False, rise=.40), gruppe(g, w, z(3.65), 1.36, 7.12, 9.30, 2, holzriegel=(8.42,), rand=.17, oben=.30, bank=False, rise=.40)]
    verdachung(g, w, z(5.55) - .98, z(3.65) + .98, 9.90, 0, .26)
    for c in (5.55, 3.65):
        ops = [Op(z(c) + q * .33, .42, 6.40, 6.86) for q in (-1, 1)]
        if not lmlib.GROB:
            for o in ops:
                g.sweep(GW, [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)], [(.05, 0), (.05, .03), (0, .03), (0, .005)], w=w, plane='v', closed=True, **k(.45))
    gurt(g, [w.xz(z(5.55) - 1.0), w.xz(z(3.65) + 1.0)], 6.26)
    mz = []
    for c in (6.05, 4.15):
        mz.append(gruppe(g, w, z(c), .92, 10.95, 12.15, 2, rand=.06, oben=.08, pfosten=.22, bank=False))
    eg = [gruppe(g, w, z(c), 1.24, 2.25, 4.60, 2, holzriegel=(3.7,), rand=.15, oben=.14) for c in (6.35, 3.05)]
    for q in ws:
        lochwand(g, q, 0, q.L, -.6, G1 - .2, gr + mz + eg if q is w else [], mat=MW, **k(.5, 1.0))
    gurt(g, O1[1:], 7.02)
    bruestung(g, O1[1:4], G1, .86, 1.72, teile=(1, 4), enden=(False, False))
    g.dach(KU, [(SO_ + .2, G1 + .1, 1.1), (SO_ + .2, G1 + .1, 8.65), (13.5, G1 + .1, 11.7), (16.4, G1 + .1, 8.95), (14.6, 15.0, 5.0), (14.6, 15.0, 1.1)], **k(.3))
    g.dach(KU, [(18.3, G1 + .1, 1.1), (18.3, G1 + .1, 8.05), (16.4, G1 + .1, 8.95), (14.6, 15.0, 5.0), (14.6, 15.0, 1.1)], **k(.3))
    # nördlicher Teil
    P0 = [(SO_, BN), (SO_, 1.10), (18.5, 1.10), (BO, .70), (BO, BN)]
    ww, ws_, wk, wo, wn = seiten(P0 + P0[:1])
    zo = lambda v: .70 - v
    oo = [gruppe(g, wo, zo(-2.4), 1.98, 11.35, 13.35, 3, stufen=(12.5,), rand=.15, oben=.13), gruppe(g, wo, zo(-2.4), 1.30, 7.05, 9.30, 2, holzriegel=(8.4,), rand=.16, oben=.14, bank=False)]
    verdachung(g, wo, zo(-2.4) - 1.22, zo(-2.4) + 1.22, 13.85)
    verdachung(g, wo, zo(-2.4) - .90, zo(-2.4) + .90, 9.75)
    xn = lambda v: BO - v
    onn = [gruppe(g, wn, xn(17.1), 1.20, 11.35, 13.35, 2, stufen=(12.5,), rand=.15, oben=.13), gruppe(g, wn, xn(17.1), 1.20, 7.05, 9.15, 2, stufen=(8.3,), rand=.15, oben=.13), gruppe(g, wn, xn(17.1), 1.20, 2.35, 4.85, 2, stufen=(4.0,), rand=.15, oben=.13)]
    verdachung(g, wn, xn(17.1) - .83, xn(17.1) + .83, 13.80)
    verdachung(g, wn, xn(17.1) - .83, xn(17.1) + .83, 9.62)
    for q, y0, O in ((ww, 11.0, []), (ws_, 13.0, []), (wk, -.6, []), (wo, -.6, oo), (wn, -.6, onn)):
        lochwand(g, q, 0, q.L, y0, G0 - .2, O, mat=MW, **k(.48, 1.0))
    gurt(g, [(18.5, 1.1), (BO, .70), (BO, BN), (TN[0] + 1.4, BN)], 7.02)
    bruestung(g, P0, G0, .92, 1.70, True, teile=(3, 3, 0, 3, 3))
    g.poly(KU, [(SO_ + .2, G0 + .08, BN + .2), (SO_ + .2, G0 + .08, .9), (18.9, G0 + .08, .9), (18.9, G0 + .08, BN + .2)], n=(0, 1, 0), **k(.35))
    walm(g, [(SO_ + .26, BN + .26), (SO_ + .26, .84), (18.84, .84), (18.84, BN + .26)], G0 + .08, 17.0)
    fallrohr(g, w, w.L - .25, .3, 12.9)
    # Polygonerker im Osten
    E_ = [(BO, .05), (20.2, .05), (21.65, -1.35), (21.65, -3.45), (20.2, -4.85), (BO, -4.85)]
    for i, q in enumerate(seiten(E_)):
        O = [gruppe(g, q, q.L / 2, 1.30 if i == 2 else 1.02, 2.30, 4.90, 2, stufen=(4.0,), rand=.15, oben=.13)] if q.L > 1.5 else []
        g.panel(q, 0, q.L, -.6, 5.75, O, mat=MW, **k(.45, 1.0))
    altan(g, E_, 5.98, .88, (1, 1, 1, 1, 1), 'blume')
    g.poly('Dachbahn', [(x_, 6.0, z_) for x_, z_ in E_], n=(0, 1, 0), **k(.5))
    for P, a in (([KN[0], KN[1]], .10), (O1[1:4], .10), ([(18.5, 1.1), (BO, .70)] + E_[:1], .10), (E_, .10), ([(BO, -4.85), (BO, BN), (TN[0] + 1.4, BN)], .10)):
        for q in seiten(P):
            sockel(g, q, 0, q.L, -.6, 1.06)
        sockelkante(g, P, 1.06)
    g.kol(ecke_z([(SO_, BN), (SO_, 8.75), (13.5, 12.0), (17.0, 8.45), (18.5, 8.2), (18.5, 1.1), (BO, .7), (BO, BN)]), -.6, 14.6)
    g.kol(ecke_z(E_), -.6, 6.85)


def achteck_(g):
    """Treppenachteck über der Halle"""
    P = okt(OK_C, OK_A)
    ops = {}
    ws = seiten(P + P[:1])
    def spitz(w, s, br, y0, y1):
        o = Tudor(s, br, y0, y1 - br * .34, br * .34)
        g.fenster(w, o, .28, d=.03, frame=[(.15, 0), (.15, .02), (.05, .03), (0, .005)], mat=GW, cols=2, rows=3, bar=.05, holz=HO, glas='GlasHaus', age=.36, ash=0)
        return o
    for i in range(8):
        w = ws[i]
        s = w.L / 2
        L = []
        if i in (2, 3, 4, 5):                                       # O, NO, N, NW: zwei schlichte Bahnen unter dem Gesims
            q = Op(s, 1.18, 11.12, 12.66)
            q.flach = True
            for e in (-1, 1):
                licht(g, w, Op(s + e * .23, .36, 11.30, 12.46), .28, .02)
            if not lmlib.FLACH:
                g.panel(w, q.a, q.b, q.y0, q.y1, [Op(s + e * .23, .36, 11.30, 12.46) for e in (-1, 1)], d=.02, mat=GW, **k(.36))
                g.sweep(GW, [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(0, -.02), (0, .02)], w=w, plane='v', closed=True, **k(.36))
            L.append(q)
        if i == 3:
            L += [spitz(w, s, 1.12, 7.0, 9.22), spitz(w, s, 1.22, 2.35, 4.72)]
            verdachung(g, w, s - .82, s + .82, 9.62, .5)
        if i == 2:
            L.append(spitz(w, s, .95, 7.0, 9.22))
            verdachung(g, w, s - .70, s + .70, 9.62, .5)
        ops[i] = L
    # Wände: im Süden und Westen erst über den Nachbardächern
    for i, w in enumerate(ws):
        y0 = {0: 12.0, 1: 11.0, 2: 0, 3: -.6, 4: -.6, 5: 9.0, 6: 10.5, 7: 11.0}[i]
        lochwand(g, w, 0, w.L, y0, GO_ - .2, ops[i], mat=MW, **k(.42, 1.0))
    n = P[3:6]
    for q in seiten(n):
        sockel(g, q, 0, q.L, -.6, .95)
    sockelkante(g, n, .95)
    gurt(g, [(2.35, -8.2)] + n, GN + .15)
    # Vierpass mit Blattwerk an der Nordseite
    w = ws[4]
    if not lmlib.GROB:
        s = w.L / 2 + .3
        g.sweep(GW, [(s - .42, 3.55), (s - .42, 4.39), (s + .42, 4.39), (s + .42, 3.55)], [(.05, 0), (.05, .04), (0, .04), (0, .01)], w=w, plane='v', closed=True, **k(.5))
        g.sweep(GW, vierpass(s, 3.97, .36)[::-1], [(.03, .01), (.02, .05), (0, .02)], w=w, plane='v', closed=True, **k(.55))
        for i in range(4):
            a = math.radians(45 + 90 * i)
            g.scheibe(w, s + .17 * math.cos(a), 3.97 + .17 * math.sin(a), [(.12, .01), (.08, .06), (0, .07)], 7, GW, **k(.55))
    bruestung(g, P, GO_, .92, 1.62, True, teile=[1, 1, 1, 1, 1, 1, 1, 1])
    m = (OK_C[0], 14.75, OK_C[1])
    R = okt(OK_C, OK_A - .26)
    for a, b in zip(R, R[1:] + R[:1]):
        g.dach(KU, [(a[0], GO_ + .35, a[1]), (b[0], GO_ + .35, b[1]), m], **k(.3))
    for a, b in zip(R, R[1:] + R[:1]):
        q = Wand([a, b])
        g.rect(q, 0, q.L, GO_, GO_ + .36, 0, 'Zink', **k(.4))
    g.kol(ecke_z(P), -.6, 14.2)


def halle(g):
    """Eingangshalle im Norden: drei Bögen mit hängendem Maßwerk, dahinter die Treppe zum Achteck"""
    w = Wand([(HX1, HZ), (HX0, HZ)])
    x = lambda v: HX1 - v
    B = [Op(x((a + b) / 2), b - a, .2, 4.10, 'kiel', 1.36, 18) for a, b in ((8.02, 10.41), (5.19, 7.52), (2.35, 4.65))]
    for o in B:
        o.hi = (lambda s, o=o: o.y1 + o.rise * (.88 * np.sqrt(np.maximum(0, 1 - np.minimum(1, np.abs(np.asarray(s, float) - o.c) / (o.w / 2)) ** 2)) + .12 * (1 - np.minimum(1, np.abs(np.asarray(s, float) - o.c) / (o.w / 2)))))
        g.fenster(w, o, .46, d=0, frame=[(.15, 0), (.15, .05), (.10, .07), (.05, .02), (0, 0)], mat=GW, glas=None, holz=None, sill=False, age=.4, ash=0)
    g.panel(w, 0, w.L, -.4, 5.78, B, mat=GW, **k(.36))              # bis hinter das Gesims, das erst bei 5,76 beginnt
    r = Wand([(HX0, HZ + .46), (HX1, HZ + .46)])
    rb = [Op(r.L - o.c, o.w, .2, 4.10, 'kiel', 1.36, 18) for o in B]
    for a, b in zip(rb, B):
        a.hi = (lambda s, L=r.L, b=b: b.hi(L - np.asarray(s, float)))
    g.panel(r, 0, r.L, .2, 5.62, rb, mat=GW, **k(.34))
    for i, o in enumerate(B):
        masswerk(g, w, o, voll=i != 1)
        if not lmlib.GROB:                                          # Dienste an den Pfeilern, Wappen in den Zwickeln
            for q in (-1, 1):
                s = o.c + q * (o.w / 2 + .10)
                g.tube(GW, [raum(w, s, y, .05) for y in (.2, 4.12)], .035, 6, **k(.4))
                g.scheibe(w, s, 4.16, [(.07, .02), (.06, .10), (0, .11)], 7, GW, **k(.5))
    for s in (x(10.86), x(7.77), x(4.92), x(2.1)):
        schild(g, w, s, 5.32, .26, .32, 0)
    if not lmlib.FLACH:
        for s in (x(10.86), x(7.77), x(4.92), x(2.1)):
            g.box(w, s - .26, s + .26, -.3, .62, 0, .06, GW, faces='flrt', **k(.5))
    ost = Wand([(HX1, SN), (HX1, HZ)])
    g.rect(ost, 0, ost.L, -.4, 6.12, 0, GW, **k(.4))
    g.rect(Wand([(HX0, HZ), (HX0, HZ + .46)]), 0, .46, -.4, 6.12, 0, GW, **k(.4))
    P = [(HX1, HZ), (HX0, HZ)]
    altan(g, P, 6.10, .82, (3,), 'wechsel', unten=.34)
    gelaender(g, [(HX1, HZ + .12), (HX0 + .3, HZ + .12)], 6.95, .25, zickzack=False)
    g.poly('Dachbahn', [(HX0, 6.12, HZ), (HX1, 6.12, HZ), (HX1, 6.12, SN), (HX0, 6.12, SN)], n=(0, 1, 0), **k(.5))
    g.poly('PutzCreme', [(HX0, 5.60, HZ + .4), (HX1, 5.60, HZ + .4), (HX1, 5.60, SN), (HX0, 5.60, SN)], n=(0, -1, 0), **k(.3))
    g.poly('Platten', [(HX0, .20, HZ - .02), (HX1, .20, HZ - .02), (HX1, .20, SN), (HX0, .20, SN)], n=(0, 1, 0), **k(.4, 1.0))
    # Innenwand am runden Turm
    i_ = Wand([(HX1, HZ + .46), (HX1, SN)])
    g.rect(i_, 0, i_.L, .2, 5.6, .02, GW, **k(.35))
    # Treppe zum Achteck: acht Stufen im letzten Joch, Brüstung mit Spitzbögen
    n, x0, x1 = 8, 5.00, 2.36
    for i in range(n):
        y1 = .2 + 1.35 * (i + 1) / n
        a = x0 - (x0 - x1) * .72 * i / n
        q = Wand([(a, SN), (a, HZ + .62)])                          # Stirn blickt nach Osten
        q = Wand([(a, HZ + .62), (a, SN)]) if q.n[0][0] < 0 else q
        g.box(q, 0, q.L, y1 - 1.35 / n - .01, y1, -.34 if i < n - 1 else -(a - x1), .02, 'Platten', faces='ft', **k(.5))
        e = a - .33 if i < n - 1 else x1
        g.col += [(a, y1, HZ + .5), (e, y1, HZ + .5), (e, y1, SN), (a, y1, HZ + .5), (e, y1, SN), (a, y1, SN)]
    v = Wand([(x0, HZ + .62), (x1, HZ + .62)])
    f = lambda s: .2 + 1.35 * np.minimum(1, np.asarray(s, float) / ((x0 - x1) * .72))
    ss = np.array([0, (x0 - x1) * .72, v.L])
    g.between(v, ss, np.full(3, .2), f(ss) + .12, 0, GW, **k(.4))
    if not lmlib.FLACH:
        g.sweep(GW, [(s, float(f(s)) + .98) for s in ss], [(.06, -.12), (.06, .06), (-.06, .06), (-.06, -.12)], w=v, plane='v', caps=True, smooth=False, **k(.4))
        if not lmlib.GROB:
            for i in range(11):
                s = v.L * (i + .5) / 11
                g.box(v, s - .04, s + .04, float(f(s)) + .12, float(f(s)) + .93, -.09, .0, GW, faces='flr', **k(.4))
    t = Wand([(2.35, -5.62), (2.35, -8.98)])
    tt = Tudor(1.68, 1.5, 1.55, 3.9, .5)
    if not lmlib.FLACH:
        g.fenster(t, tt, .05, d=.10, frame=[(.14, -.1), (.14, .02), (0, .02)], mat=GW, glas='GlasHaus', cols=2, rows=3, holz='TuerHolz', rahmen=.12, age=.4, ash=0)
    if not lmlib.GROB:                                              # Laterne im Mitteljoch
        g.tube('Eisen', [(6.35, 5.6, -7.4), (6.35, 4.55, -7.4)], .012, 4, **k(0))
        g.lathe('Milchglas', (6.35, -7.4), [(.10, 4.1), (.15, 4.45)], 6, **k(0))
        g.lathe('Eisen', (6.35, -7.4), [(.18, 4.45), (.05, 4.60)], 6, **k(0))
    g.boden(ecke_z([(HX0, HZ - .1), (HX1, HZ - .1), (HX1, SN), (HX0, SN)]), .20)
    for a, b in ((HX0, 2.35), (4.65, 5.19), (7.52, 8.02), (10.41, HX1)):
        g.kol(ecke_z([(a, HZ), (b, HZ), (b, HZ + .46), (a, HZ + .46)]), -.4, 5.6)
    g.kol(ecke_z([(HX0, HZ), (HX1, HZ), (HX1, SN), (HX0, SN)]), 5.6, 6.12)
    g.kol(ecke_z([(x1, HZ + .55), (x0, HZ + .55), (x0, HZ + .65), (x1, HZ + .65)]), .2, 1.9)


def masswerk(g, w, o, voll=True):
    """hängendes Maßwerk im Bogen: über dem Kämpfer ein Vierpass zwischen Fischblasen, unten drei Bögen mit Hängezapfen;
    im mittleren Durchgang bleibt nur der Rand mit den seitlichen Blasen"""
    if lmlib.GROB:
        if voll and not lmlib.FLACH:
            s = o.ss()
            g.between(w, s, np.full(len(s), 4.25), np.maximum(o.hi(s), 4.25), -.22, GW, **k(.4))
        return
    h = o.w / 2 - .01
    c = o.c
    S = np.linspace(-1, 1, 25)
    oben = [(c + h * u, float(o.hi(c + h * u)) + .02) for u in S]
    if voll:
        def unten_(u):
            q = (u + 1) * 1.5
            f = q - math.floor(min(q, 2.999))
            return 4.06 + .34 * math.sin(math.pi * f) ** .55
        ub = [(c + h * u, unten_(u)) for u in np.linspace(1, -1, 31)]
        L = [vierpass(c, 5.06, .27)]
        for q in (-1, 1):
            L += [vierpass(c + q * .335, 4.61, .13, 45), blase(c + q * .635, 4.85, .35, 90 + q * 70, q), [(c + q * a, b) for a, b in ((.80, 4.45), (.93, 4.40), (1.02, 4.52), (.93, 4.72), (.84, 4.66))]]
        L.append([(c - .09, 4.52), (c, 4.46), (c + .09, 4.52), (c, 4.70)])
    else:
        inn = lambda u: 4.02 + 1.12 * (.80 * math.sqrt(max(0, 1 - u * u)) + .20 * (1 - abs(u))) - .10 * abs(math.sin(u * math.pi * 2.5)) ** .7
        ub = [(c + (h - .10) * u, inn(u)) for u in np.linspace(1, -1, 31)]
        L = [[(c + h * r * math.sin(math.radians(a)) * 1.0, 4.10 + 1.30 * r * math.cos(math.radians(a))) for r, a in ((.955, b - 11), (.965, b), (.955, b + 11), (.90, b + 13), (.875, b), (.90, b - 13))] for b in (-62, -30, 30, 62)]
    platte(g, w, oben + ub, L, -.32, -.14, alt=.42)
    if voll:                                                        # Hängezapfen
        for u in (-1 / 3, 1 / 3):
            x_, z_ = w.xz(c + h * u, -.23)
            g.lathe(GW, (x_, z_), [(0, 3.80), (.05, 3.86), (.035, 3.92), (.07, 4.0), (.05, 4.10)], 7, **k(.45))


def veranda(g):
    """Terrasse vor dem Salon mit Eisengeländer, gebogene Stufen und die kleine Terrasse am großen Turm"""
    F0 = 1.55
    P = [(.50, 9.62), (-.20, 9.62), (-.20, 11.50), (1.70, 13.0), (9.10, 13.0), (9.95, 12.05), (9.45, 11.45)]
    ws = seiten(P)
    kf = [Op(c + 9.10 - 9.10 - 1.70 + 0, .74, .02, .80) for c in (2.58, 4.95, 7.28)]
    for i, w in enumerate(ws):
        O = kf if i == 3 else []
        g.panel(w, 0, w.L, -.6, F0 - .10, O, mat=GW, **k(.42, 0))
        for o in O:
            g.fenster(w, o, .22, d=0, frame=[(.08, 0), (.08, .03), (0, .01)], mat=GW, glas='Kuebel', holz=None, age=.45, ash=0)
            if not lmlib.GROB:
                gitter_(g, w, o, -.06, .10)
    g.sweep(GW, P, [(0, F0 - .10), (.05, F0 - .07), (.08, F0 + .10), (.06, F0 + .16), (-.22, F0 + .17), (-.22, F0)], caps=True, smooth=False, **k(.45))
    g.sweep(GW, P, [(.10, -.6), (.10, .02), (0, .10)], smooth=False, **k(.55))
    # Belag bis zur Tür in der Schräge
    B = [(.50, SS), (.50, 9.62), (-.20, 9.62), (-.20, 11.50), (1.70, 13.0), (9.10, 13.0), (9.95, 12.05), (11.0, 13.0), (12.9, 11.32), KN[0], (SO_, SS)]
    g.poly('Platten', [(a, F0, b) for a, b in B], n=(0, 1, 0), **k(.45, 1.0))
    g.boden(ecke_z(B), F0)
    gelaender(g, [(-.10, 9.75), (-.10, 11.44), (1.75, 12.90), (9.04, 12.90), (9.78, 12.08)], F0 + .16, .86)
    # Stufen: Kreisbögen um den Türpodest, unten auslaufend
    c, n = (11.45, 11.75), 8
    T0 = [(12.02, 14.62), (13.35, 16.05), (15.2, 16.55), (16.45, 15.55)]
    for i in range(n):
        y1 = F0 - F0 * (i + 1) / (n + 1)
        r = 1.42 + .36 * (i + 1)
        a0, a1 = 168 + min(0, -i * 1.0), 62
        ri = bogen(c[0], c[1], r, a0, a1, 6 if lmlib.GROB else 14)
        h = F0 / (n + 1)
        g.sweep('Platten', ri[::-1] if False else ri, [(0, y1 - h - .01), (0, y1 - .015), (-.015, y1), (-.40, y1)], smooth=True, **k(.6))
        ra = bogen(c[0], c[1], r - .37, a0, a1, 6)
        rb = bogen(c[0], c[1], r, a0, a1, 6)
        for (p, q), (u, v) in zip(zip(rb, rb[1:]), zip(ra, ra[1:])):
            g.col += [(p[0], y1, p[1]), (q[0], y1, q[1]), (v[0], y1, v[1]), (p[0], y1, p[1]), (v[0], y1, v[1]), (u[0], y1, u[1])]
    # Podest zwischen Tür und oberster Stufe
    ri = bogen(c[0], c[1], 1.42, 168, 62, 10)
    g.poly('Platten', [(c[0], F0 - .003, c[1])] + [(a, F0 - .003, b) for a, b in ri], n=(0, 1, 0), **k(.5))
    g.sweep('Platten', ri, [(0, F0 - .2), (0, F0 - .003)], smooth=True, **k(.6))
    g.boden(ecke_z([c] + ri), F0 - .003)
    # kleine Terrasse
    Q = [(12.05, 12.55), (12.25, 14.75), (13.35, 16.10), (15.0, 16.60), (16.40, 15.40)]
    for w in seiten(Q):
        g.rect(w, 0, w.L, -.6, F0 - .10, 0, GW, **k(.45))
    g.sweep(GW, Q, [(0, F0 - .10), (.05, F0 - .07), (.08, F0 + .02), (.06, F0 + .08), (-.22, F0 + .09), (-.22, F0)], caps=True, smooth=False, **k(.45))
    D = Q + [(13.30, 12.30)]
    g.poly('Platten', [(a, F0, b) for a, b in D], n=(0, 1, 0), **k(.45, 1.0))
    gelaender(g, [(12.16, 12.75), (12.36, 14.70), (13.42, 15.99), (14.98, 16.46), (16.2, 15.42)], F0 + .08, .90)
    g.kol(ecke_z(D), -.6, F0)
    g.kol(ecke_z([(-.20, 9.62), (-.20, 11.5), (1.7, 13.0), (9.1, 13.0), (9.95, 12.05), (9.45, 11.45), (9.45, 8.35), (.5, 8.35)]), -.6, F0)


def bau():
    g = Geo()
    speisezimmer(g)
    laube(g)
    zwischenbau(g)
    salon(g)
    ostbau(g)
    achteck_(g)
    halle(g)
    veranda(g)
    return g


def strahler():
    """warmes Licht an den Gartenseiten und an der Auffahrt (Nachtfoto der Nordseite: kräftig gelb von unten)"""
    return [((x, .3, z), w) for x, z, w in ((-3.5, 16.0, 60), (5.5, 17.5, 60), (-17.0, 5.5, 50), (24.0, 4.5, 45), (25.0, -3.5, 45), (6.5, -14.0, 60), (0.5, -16.0, 50))]
