"""Lingnerschloss, Haupthaus: zwei Geschosse mit Mittelrisalit und Eckerkern zur Elbe, Balkonvorbau, Eingangsloggia, zwei Achtecktürme.

Stand nach der Sanierung (2023/24): Der verglaste Aufbau auf dem Balkon ist abgetragen, dahinter liegen wieder vier Pilaster und drei
Fenstertüren. Maße siehe lingnerlib.py.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from lingnerlib import *
from akademielib import modillons

INFO = {"file": "lingner.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 20.0, "zelle": 26.0, "boden": .2,
        "notes": "Lingnerschloss, Haupthaus: Grundriss LoD2, Höhen aus Befliegung und entzerrten Fotos der Elbseite."}
_an = lambda e, z, f, su=(205, 40): ((e[0] + OX, e[1] + OY, e[2] + OZ), (z[0] + OX, z[1] + OY, z[2] + OZ), f, su)
ANSICHTEN = {
    'elbe': _an((0, -6, 90), (0, 9.5, 0), 30), 'foto84': _an((13, 1.4, 17), (0, 8.4, 0), 68, (200, 38)), 'foto20': _an((-17, 1.6, 12), (0, 7.8, 0), 70, (150, 42)),
    'erker': _an((9.2, 9, 13), (9.2, 9.6, 1), 58), 'mitte': _an((0, 9.5, 14), (0, 11.5, 1), 62), 'west': _an((-30, 7, 6), (-11, 10.0, -9), 56, (285, 42)), 'turm': _an((-16, 17, -35), (-9.4, 19.5, -21.8), 50, (330, 40)),
    'nord': _an((-3, 1.6, -44), (0, 9, -21), 62, (20, 38)), 'nordost': _an((24, 2, -40), (6, 11, -21), 56, (40, 40)), 'luft': _an((-24, 42, 34), (0, 9, -10), 50, (200, 45)), 'dach': _an((0, 40, -46), (0, 16, -12), 48, (20, 50)),
    'loggia': _an((-3.2, 1.7, -29), (1.5, 3.6, -20.6), 66, (20, 35)),
}

WU, WO = okt(-TX, TZ, TA), okt(TX, TZ, TA)
zt = TZ + TA - (XR - TX - TA * W2)                                 # Seitenwand trifft die schräge Turmseite
FRONT = [(-B, 0), (-BA, 0), (-BA, ZB), (-BI, ZB), (-BI, 0), (-M, 0), (-M, ZB), (M, ZB), (M, 0), (BI, 0), (BI, ZB), (BA, ZB), (BA, 0), (B, 0)]
OSTL = [(B, 0), (B, ZC), (XR, ZC), (XR, zt), WO[2], WO[3], WO[4], WO[5], WO[6], (TX - TA, ZN)]
NORD = [(TX - TA, ZN), (-TX + TA, ZN)]
WESTL = [(-x, z) for x, z in OSTL[::-1]]
UMR = FRONT + OSTL[1:] + NORD[1:] + WESTL[1:-1]                     # Außenwände beider Geschosse
OBEN = [(-B, 0), (-M, 0), (-M, ZB), (M, ZB), (M, 0), (B, 0)] + UMR[len(FRONT):]      # über den Erkern
QX = (-3.9, 0.0, 3.9)


def achsen(w):
    """Art der Wand aus Lage und Richtung"""
    (x0, z0), (x1, z1) = w.p[0], w.p[-1]
    n = w.n[0]
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    if mz < -18.2 and abs(mx) > 5.7:
        return ('tdiag' if abs(abs(n[0]) - abs(n[1])) < .1 else 'tgerade') if w.L > 2.2 else 'tstueck'
    if abs(n[0]) > .9:
        return ('erkerseite' if abs(mx) > 7 else 'glatt') if w.L < 1.2 else 'ecke' if w.L < 9.7 and abs(mx) > 12 else 'rueck' if w.L > 5 else 'glatt'
    if mz < -19:
        return 'nord'
    if mz > .5:
        return 'mitte' if abs(mx) < 1 else 'erker'
    return 'glatt'


def oval(g, w, s, y):
    """Medaillon der schrägen Turmseiten: rotes Feld im Rahmen, Rosetten an den Enden, Konsole darunter"""
    o = Op(s, 1.20, y - .43, y + .43, 'oval')
    g.sweep(ST, o.contour(), [(.16, 0), (.16, .07), (.10, .10), (.06, .05), (0, .05), (0, -.10)], w=w, plane='v', closed=True, **k(.45))
    q = o.ss()
    g.between(w, q, o.lo(q), o.hi(q), -.10 if not lmlib.FLACH else .03, 'PutzRotFeld', **k(.4))
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for e in (-1, 1):
            g.scheibe(w, s + e * .86, y, [(.13, 0), (.12, .06), (.05, .04), (0, .08)], 10, **k(.6))
        g.scheibe(w, s, y + .68, [(.12, 0), (.10, .08), (0, .10)], 8, sq=(1.5, .8), **k(.6))
        g.grp = vor
    g.sweep(ST, [(s - .20, 0), (s + .20, 0)], [(0, y - .98), (.08, y - .94), (.10, y - .80), (.18, y - .66), (.18, y - .60), (0, y - .60)], w=w, caps=True, **k(.55))
    return o


def keller(g, w, s, br, y0, y1):
    """Kellerfenster im Sockel mit geschmiedetem Gitter"""
    o = Op(s, br, y0, y1)
    g.fenster(w, o, .28, frame=None, cols=1, rows=1, glas='GlasHaus', holz=RG, age=.7, ash=0)
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        n = max(3, int(round(br / .16)))
        for i in range(1, n):
            g.box(w, o.a + br * i / n - .009, o.a + br * i / n + .009, y0, y1, -.10, -.08, 'Eisen', faces='flr', **k(0))
        for i in range(1, 4):
            y = y0 + (y1 - y0) * i / 4
            g.box(w, o.a, o.b, y - .012, y + .012, -.105, -.078, 'Eisen', faces='ftb', **k(0))
        g.grp = vor
    return o


def klein(g, w, s, y=13.20, br=.42, h=.62):
    return fe(g, w, s, br, y, y + h, cols=1, rows=1, dep=.18, frame=[(.09, 0), (.09, .03), (0, .03)], bank=False)


def haus(g):
    """Wandflächen mit Fenstern"""
    for w in seiten(UMR):
        a = achsen(w)
        L = w.L
        eg, og = [], []
        if a == 'erker':
            eg = [fe(g, w, L / 2, 1.75, 3.28, 6.15, dep=.30, cols=3, rows=3, kasten=.24, frame=[(.27, 0), (.27, .07), (.20, .10), (.16, .06), (.03, .06), (0, .02)])]
            g.box(w, L / 2 - 1.2, L / 2 + 1.2, 6.42, 6.55, 0, .16, **k(.55))
        elif a == 'mitte':
            og = [fe(g, w, L / 2 + x, 1.15, GO + .06, 11.55, dep=.30, cols=2, rows=4, bank=False, laden={0: 1.15, 1: 3.6}.get(i, 0), kasten=.22, frame=[(.20, 0), (.20, .06), (.15, .085), (.03, .05), (0, .02)]) for i, x in enumerate(QX)]
            og += [ochse(g, w, L / 2 + x) for x in QX]
        elif a == 'ecke':
            og = [adikula(g, w, L / 2)] + [klein(g, w, L / 2 + q * .62, 13.74, .30, .48) for q in (-1, 1)]
        elif a == 'rueck':
            X = [L * f for f in (.17, .50, .83)]
            eg = [fe(g, w, s, 1.15, 3.30, 5.95, rows=3, dep=.26, laden=.6 if i == 1 else 0) for i, s in enumerate(X)]
            og = [fe(g, w, s, 1.15, 8.95, 11.60, dep=.26, laden=1.9 if (i + (w.p[0][0] > 0)) % 3 == 1 else 0) for i, s in enumerate(X)] + [klein(g, w, s) for s in X]
            eg += [keller(g, w, s, .98, -.35 + .0 * i, 1.10) for i, s in enumerate(X)]
            for s in X:
                verdachung(g, w, s, 1.15, 11.60)
        elif a == 'nord':
            X = [L / 2 + x for x in (-3.55, 0, 3.55)]
            eg = [fe(g, w, X[1], 1.75, .46, 4.30, dep=.35, cols=2, rows=3, bank=False, frame=[(.34, 0), (.34, .07), (.27, .11), (.20, .07), (.04, .07), (0, .03)])]
            eg += [fe(g, w, s, 1.15, 2.75, 4.65, cols=2, rows=3) for s in (X[0], X[2])] + [keller(g, w, s, .95, .72, 1.45) for s in (X[0], X[2])]
            g.sweep(ST, [(X[1] - 1.34, 0), (X[1] + 1.34, 0)], [(0, 4.66), (.10, 4.68), (.10, 4.90), (.16, 4.96), (.30, 5.0), (.30, 5.10), (.34, 5.16), (0, 5.20)], w=w, caps=True, smooth=False, **k(.5))
            for q in (-1, 1):
                volutenkonsole(g, w, X[1] + q * 1.22, 4.28, 4.98, .16, .26, mat=ST, k=k(.5))
            og = [fe(g, w, s, 1.15, GO + .06, 11.55, dep=.26, rows=4, bank=False) for s in X] + [klein(g, w, s) for s in X]
            for s in X:
                verdachung(g, w, s, 1.15, 11.55)
        elif a == 'tgerade':
            eg = [fe(g, w, L / 2, 1.15, 3.30, 5.95, rows=3, kasten=.2), keller(g, w, L / 2, .98, .62, 1.72)]
            og = [fe(g, w, L / 2, 1.20, 8.95, 11.65), klein(g, w, L / 2)]
            verdachung(g, w, L / 2, 1.20, 11.65)
        elif a == 'tdiag':
            og = [oval(g, w, L / 2, 11.0), klein(g, w, L / 2)]
        # Sockel aus großen, dunklen Quadern, Bandquaderung, glatte Quader
        u = [o for o in eg if o.y0 < SO]
        if a != 'mitte':
            g.panel(w, 0, L, -1.7, SO - .22, [Op(o.c, o.w, o.y0, min(o.y1, SO - .22)) for o in u], mat=ST, age=.80, ash=1.0)
            u = [o for o in u if o.y1 > SO - .22]
            fr = [0] + [q for o in u for q in (o.a, o.b)] + [L]
            for p, q in zip(fr[::2], fr[1::2]):
                g.sweep(ST, [(p - (.03 if p == 0 else 0), 0), (q + (.03 if q == L else 0), 0)], [(0, SO - .22), (.07, SO - .20), (.07, SO - .08), (0, SO)], w=w, smooth=False, caps=True, **k(.75))
            if u:
                g.panel(w, 0, L, SO - .22, SO, [Op(o.c, o.w, SO - .3, SO) for o in u], mat=ST, age=.75, ash=0)
            g.panel(w, 0, L, SO, GU, [Op(o.c, o.w, max(o.y0, SO - .1), o.y1) for o in eg if o.y1 > SO], mat=NU, age=.46, ash=1.0)
        if a in ('erker', 'erkerseite'):
            continue                                                  # Obergeschoss des Erkers ist die Ädikula
        if a == 'mitte':
            lochwand(g, w, 0, L, GO - .3, 12.95, og[:3], mat='PutzCreme', age=.30, ash=0)
            lochwand(g, w, 0, L, 12.95, HA, og[3:], mat=ST, age=.52, ash=1.0)
        else:
            lochwand(g, w, 0, L, GO - .1, HA, og, mat=ST, age=.45, ash=1.0)
        if a not in ('mitte', 'nord'):
            g.sweep(ST, [(0, 0), (L, 0)], [(0, BR - .20), (.05, BR - .17), (.05, BR - .10), (.13, BR - .05), (.13, BR), (0, BR + .02)], w=w, smooth=False, **k(.55))
    # Wandstücke hinter den Erkern und über ihnen (Rücklage bei z = 0)
    for q in (-1, 1):
        x0, x1 = sorted((q * BI, q * BA))
        w = Wand([(x0, 0), (x1, 0)])
        g.rect(w, 0, w.L, 12.4, HA, 0, ST, **k(.45, 1.0))


def ochse(g, w, s):
    o = Op(s, .64, 13.33, 13.97, 'oval')
    g.fenster(w, o, .30, frame=[(.12, 0), (.12, .05), (.07, .07), (0, .03)], cols=1, rows=1, glas='GlasHaus', holz=RG, age=.55, ash=0)
    return o


def adikula(g, w, s):
    """Prunkfenster der Eckblöcke: Balkonsockel auf Konsolen, zwei freie Säulen, Dreiecksgiebel, dahinter ein Bogenfenster"""
    ost = w.n[0][0] > 0
    o = Op(s, 1.15, BR + .16, 11.05, 'arch')
    if ost:
        g.fenster(w, o, .30, frame=None, cols=2, rows=4, glas='GlasHaus', holz=RG, age=.4, ash=0)
    else:                                                             # Westseite: Blindfenster mit rotem Putz
        g.fenster(w, o, .22, frame=None, glas=None, age=.4, ash=0)
        q = o.ss()
        g.between(w, q, o.lo(q), o.hi(q), -.20 if not lmlib.FLACH else .03, 'PutzRotFeld', **k(.35))
    bogenring_(g, w, o, br=.20, schluss=False)
    a, v = 1.42, .72
    g.box(w, s - a, s + a, BR - .72, BR - .10, 0, v, faces='flrtb', **k(.42))
    g.sweep(ST, [(s - a, 0), (s - a, v), (s + a, v), (s + a, 0)], [(0, BR - .72), (.04, BR - .70), (.04, BR - .62), (0, BR - .58)], w=w, smooth=False, **k(.55))
    g.sweep(ST, [(s - a, 0), (s - a, v), (s + a, v), (s + a, 0)], [(0, BR - .14), (.05, BR - .10), (.07, BR - .02), (.05, BR), (-v, BR + .01)], w=w, smooth=False, **k(.55))
    rahmenfeld(g, w, s, BR - .36, 1.55, .30, v)
    if not lmlib.GROB:
        g.scheibe(w, s, BR - .36, [(.10, v), (.09, v + .05), (0, v + .06)], 10, **k(.6))
    for q in (-1, 1):
        volutenkonsole(g, w, s + q * (a - .20), GO - .62, BR - .70, .26, .60, mat=ST, k=k(.5))
        c = (s + q * 1.12, v - .22)
        g.column(c, .165, BR, 12.05, w=w, hb=.20, hc=.42, segs=14, trommel=6.0, **k(.45))
        g.pilaster(w, s + q * 1.12, .30, .05, BR, 12.05, hb=.20, hc=.40, **k(.42))
    giebel(g, w, s, 2.62, 12.05, aus=.28, h=.52, d=v - .03, tief=0.0)
    return o


def erker_oben(g):
    """Obergeschoss der Eckerker: Doppelfenster zwischen Pilastern mit eingestellter Säule, Reliefbrüstung, Dreiecksgiebel"""
    for q in (-1, 1):
        x0, x1 = sorted((q * BI, q * BA))
        w = Wand([(x0, ZB), (x1, ZB)])
        L = w.L
        zierbruestung(g, w, 0, L, GO - .02, BR, [.31, L / 2, L - .31], 1, dick=.6, pb=.56)
        for v in (Wand([(x1, ZB - .55), (x1, 0)]), Wand([(x0, 0), (x0, ZB - .55)])):      # Flanken zwischen Brüstung und Hauswand
            g.rect(v, 0, v.L, GO - .05, BR, 0, ST, **k(.42))
        yo = 11.97
        ops = []
        for s in (.46 + .655, L - .46 - .655):
            ops.append(fe(g, w, s, 1.27, BR + .02, yo, dep=.14, d=-.26, cols=2, rows=3, frame=None, bank=False, laden=(yo - BR - .05) if q < 0 else 0, kasten=.24))
        g.panel(w, .46, L - .46, BR, yo, ops, d=-.26, mat=ST, **k(.45))
        for s in (.23, L - .23):
            g.pilaster(w, s, .46, .06, BR, yo, hb=.16, hc=.30, cap=False, **k(.42))
            g.sweep(ST, [(s - .23, 0), (s - .23, .06), (s + .23, .06), (s + .23, 0)], [(0, yo - .30), (.02, yo - .28), (.02, yo - .24), (0, yo - .22), (0, yo - .14), (.05, yo - .08), (.05, yo)], w=w, smooth=False, **k(.5))
            i = 1 if s < 1 else -1                                     # Laibung zum Fenster
            kante = s + i * .23
            wangen(g, w, min(kante, kante), kante + .001, BR, yo, -.27, .0, ST, 'r' if i > 0 else 'l', **k(.45))
        g.column((L / 2, -.10), .19, BR, yo, w=w, hb=.16, hc=.44, segs=14, trommel=5.0, **k(.6))
        # geschlossene Seiten zwischen Fensterwand und Hauswand, in der Quaderung der Rücklage
        for a, b in (((x0, 0), (x0, ZB)), ((x1, ZB), (x1, 0))):
            s_ = Wand([a, b])
            g.rect(s_, 0, s_.L, BR - .1, yo + .1, 0, ST, **k(.42, 1.0))
        wangen(g, w, .0, L, yo - .001, yo, -.30, 0, ST, 'b', **k(.5))
        giebel(g, w, L / 2, L, yo, aus=.36, h=.62, d=.02, tief=ZB)


def pilasterfront(g):
    w = Wand([(-M, ZB), (M, ZB)])
    for x in (-5.83, -1.95, 1.95, 5.83):
        g.pilaster(w, M + x, .54, .17, GO - .05, HA, hb=.34, hc=.84, **k(.55))
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            for i in range(6):                                          # Pfeifen im Schaft
                s = M + x + (i - 2.5) * .074
                g.box(w, s - .016, s + .016, GO + .55, HA - .95, .17, .186, faces='flr', **k(.45))
            g.grp = vor
    for x in QX:
        verdachung(g, w, M + x, 1.15, 11.55)
        g.sweep(ST, [(M + x - 1.5, 0), (M + x + 1.5, 0)], [(0, 12.90), (.04, 12.92), (.04, 13.0), (0, 13.02)], w=w, smooth=False, **k(.5))


def gebaelk(g):
    """dreifach gestufter Architrav, glatter Fries, Zahnschnitt, Kragsteine und Hängeplatte um den ganzen Bau"""
    g.sweep(ST, OBEN, [(0, HA), (.03, HA + .005), (.03, HA + .15), (.055, HA + .155), (.055, HA + .31), (.08, HA + .315), (.08, HA + .44), (.13, HA + .50), (.0, HA + .53), (0, HA + .96), (.05, HA + 1.0), (.05, HA + 1.13), (.16, HA + 1.15), (.18, HA + 1.20), (.18, HA + 1.52),
                       (.80, HA + 1.55), (.80, HA + 1.69), (.84, HA + 1.74), (.90, HG - .02), (.90, HG), (0, HG + .05)], closed=True, smooth=False, **k(.52))
    for w in seiten(OBEN):
        zahnreihe(g, w, 0, w.L, HA + 1.01, HA + 1.12, .05, .145, .14)
    modillons(g, OBEN + OBEN[:1], HA + 1.27, HA + 1.55, .17, .70, step=.60, br=.21, alt=.6, rand=.30)


def attika(g):
    """Sockel und Balustrade über dem Hauptgesims mit Maskenvasen"""
    # Züge zwischen den Türmen: Elbseite mit beiden Flanken und Nordseite
    e = -.02
    zug = [(-XR + e, zt - .02), (-XR + e, ZC + e), (-B - e * 0, ZC + e), (-B, 0), (-M, 0), (-M, ZB), (M, ZB), (M, 0), (B, 0), (B, ZC), (XR, ZC), (XR, zt - .02)]
    nz = [(TX - TA - .02, ZN), (-TX + TA + .02, ZN)]
    prof = [(0, HG), (0, AT - .12), (.04, AT - .09), (.04, AT), (-.54, AT), (-.54, HG - .3)]
    for P in (zug, nz):
        g.sweep(ST, P, prof, smooth=False, caps=True, **k(.60))
        for w in (Wand([p, q]) for p, q in zip(P, P[1:])):
            L = w.L
            if L < 1.2:
                continue
            a = achsen(w)
            n = {'mitte': 3, 'ecke': 3, 'rueck': 3, 'nord': 3}.get(a, 2)
            po = [.31 + (L - .62) * i / n for i in range(n + 1)]
            for i, s in enumerate(po):
                g.pfosten(w, s, .58, AT, HL - AT + .02, dep=.50, d=-.27, **k(.62))
            for p, q in zip(po, po[1:]):
                g.balustrade(w, p + .29, q - .29, AT, h=HL - AT, dep=.34, d=-.27, step=.30, r=.10, **k(.45))
            if a == 'mitte':
                V = po
            elif a == 'nord':
                V = po[1:3]
            elif a == 'glatt' and w.n[0][1] > .5:
                V = [po[0]] if w.p[0][0] < -10 else [po[-1]]
            elif a == 'ecke':
                V = [po[0]] if w.n[0][0] < 0 else [po[-1]]
            else:
                V = []
            for s in V:
                x, z = w.xz(s, -.27)
                vase(g, x, z, HL + .015, w.yaw(s))


def turm(g, cx):
    """Obergeschoss des Achteckturms: Balustrade auf dem Hauptgesims, acht Bogenfenster, Gebälk, Palmettenkranz, Zeltdach mit Fahnenmast"""
    q = 1 if cx > 0 else -1
    R, U = okt(cx, TZ, TO), okt(cx, TZ, TA)
    Y0, YK, YP, YT = 17.20, 20.45, 21.95, 23.70
    rO = .655
    g.poly('Blechdeck', [(x, HG + .06, z) for x, z in U], n=(0, 1, 0), **k(.4))
    g.sweep(ST, R, [(.10, HG), (.10, Y0 - .20), (.05, Y0 - .14), (.12, Y0 - .10), (.12, Y0), (0, Y0 + .02)], closed=True, smooth=False, **k(.55))
    for i, w in enumerate(seiten(R)):
        o = Op(w.L / 2, 2 * rO, Y0, YK, 'arch')
        n = w.n[0]
        zu = (i, q) in ((0, 1), (1, -1))                                # zwei Seiten zum Dach sind mit Rollläden geschlossen
        g.fenster(w, o, .30, cols=2, rows=1, bar=.05, rahmen=.08, glas='GlasHaus', holz=RG, age=.42, ash=0)
        if not lmlib.FLACH:
            g.box(w, o.a, o.b, YK - .10, YK + .06, -.28, -.18, RG, faces='ftb', **k(0))
            if zu:
                g.box(w, o.a, o.b, Y0, YK, -.27, -.20, LG, faces='f', **k(0))
                for j in range(40):
                    g.box(w, o.a, o.b, Y0 + .081 * j, Y0 + .081 * j + .02, -.20, -.19, LG, faces='fb', **k(0))
            else:
                y = Y0 + (YK - Y0) * .60
                g.box(w, o.a, o.b, y - .05, y + .05, -.28, -.19, RG, faces='ftb', **k(0))
                if not lmlib.GROB:
                    vor, g.grp = g.grp, 'nah'
                    for e in (-1, 1):                                  # Bleistege mit roten Eckgläsern
                        for x in (.12, .52):
                            s = o.c + e * x
                            g.box(w, s - .009, s + .009, Y0 + .08, YK - .1, -.28, -.262, 'Eisen', faces='flr', **k(0))
                            for yy in (Y0 + .16, y - .12, y + .12, YK - .18):
                                g.box(w, s + e * .015 - .045, s + e * .015 + .045, yy - .045, yy + .045, -.275, -.268, 'TafelRot', faces='f', **k(0))
                        for yy in (Y0 + .21, y - .17, y + .17, YK - .23):
                            g.box(w, o.c + min(e * .05, e * .58), o.c + max(e * .05, e * .58), yy - .008, yy + .008, -.28, -.262, 'Eisen', faces='ftb', **k(0))
                    # rote Raute im Bogenfeld
                    P = [raum(w, o.c + a, YK + .30 + b, -.265) for a, b in ((-.14, 0), (0, -.14), (.14, 0), (0, .14))]
                    g.poly('TafelRot', P, n=(n[0], 0, n[1]), **k(0))
                    g.grp = vor
        g.panel(w, 0, w.L, Y0, YP, [o], mat=ST, **k(.45))
        bogenring_(g, w, o, br=.24)
        # Rahmenleisten an den Kanten und unter dem Gebälk, Rosetten in den Zwickeln
        for a, b in ((0, .24), (w.L - .24, w.L)):
            g.box(w, a, b, Y0, YP, 0, .07, faces='flr', **k(.52))
        g.box(w, .24, w.L - .24, YP - .10, YP, 0, .07, faces='fb', **k(.52))
        if not lmlib.GROB:
            for e in (-1, 1):
                g.scheibe(w, o.c + e * .80, YP - .36, [(.13, 0), (.13, .04), (.10, .06), (.07, .03), (.04, .06), (0, .07)], 12, **k(.6))
    g.sweep(ST, R, [(.07, YP), (.07, YP + .14), (.10, YP + .145), (.10, YP + .28), (.13, YP + .285), (.13, YP + .42), (.18, YP + .50), (.07, YP + .54), (.07, YP + 1.02), (.12, YP + 1.06), (.12, YP + 1.21), (.26, YP + 1.24), (.30, YP + 1.30),
                    (.55, YP + 1.33), (.55, YP + 1.46), (.60, YP + 1.52), (.66, YT - .04), (.66, YT), (.30, YT + .03)], closed=True, smooth=False, **k(.55))
    G = okt(cx, TZ, TO + .60)
    for w, wi in zip(seiten(G), seiten(R)):
        zahnreihe(g, wi, -.05, wi.L + .05, YP + 1.07, YP + 1.20, .12, .24, .14)
        # stehende Palmetten aus schwarz verwittertem Stein: große an den Ecken, sieben kleine je Seite
        n = 7
        if lmlib.GROB:
            for a in range(n):
                s = w.L * (a + 1) / (n + 1)
                g.box(w, s - .10, s + .10, YT, YT + .30, -.10, -.02, 'Patina', faces='flrt', **k(.6))
        else:
            for a in range(n):
                s = w.L * (a + 1) / (n + 1)
                g.fig('li_palmette', *raum(w, s, YT - .02, -.08), w.yaw(s), .33, 'Patina')
        x, z = w.xz(0, -.10)
        g.fig('li_palmette', x, YT - .02, z, math.atan2(cx - x, TZ - z), .56, 'Patina')
    # Zeltdach
    SP = 25.35
    for p, r in zip(G, G[1:] + G[:1]):
        g.dach('ZinkDach', [(p[0], YT + .02, p[1]), (r[0], YT + .02, r[1]), (cx, SP, TZ)], **k(.4))
        g.tube('ZinkDach', [(p[0], YT + .06, p[1]), (cx, SP + .04, TZ)], .035, 4, **k(.3))
    g.lathe('MastWeiss', (cx, TZ), [(.30, SP - .28), (.30, SP - .08), (.16, SP), (.12, SP + .5), (.08, SP + .62)], 10, **k(0))
    # weiß gestrichene Krone aus durchbrochenen Ranken auf den Graten
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        dx, dz = math.cos(a), math.sin(a)
        L = lambda t, h: (cx + dx * t, h, TZ + dz * t)
        dachh = lambda t: SP - (SP - YT) * t / ((TO + .6) / math.cos(math.pi / 8))
        if lmlib.FLACH:
            g.tube('MastWeiss', [L(.95, dachh(.95) + .08), L(.55, SP + .30), L(.12, SP + .62)], .10, 4, **k(0))
            continue
        P = [L(.98 - .86 * t, dachh(.98) + .06 + (SP + .60 - dachh(.98)) * (t + .22 * math.sin(math.pi * t)) + .05 * math.sin(t * 19)) for t in np.linspace(0, 1, 13)]
        g.tube('MastWeiss', P, .034, 5, **k(0))
        for t0, r in ((.78, .13), (.50, .16), (.26, .14)):
            y0 = dachh(t0) + r + .05
            g.tube('MastWeiss', [L(t0 + r * (1 - .6 * v) * math.cos(7.5 * v), y0 + r * (1 - .6 * v) * math.sin(7.5 * v)) for v in np.linspace(0, 1, 13)], .026, 5, **k(0))
    MO = 30.4
    g.tube('MastWeiss', [(cx, SP + .4, TZ), (cx, MO, TZ)], [.055, .035], 8, **k(0))
    g.lathe('Gold', (cx, TZ), [(.0, MO - .02), (.07, MO + .06), (.075, MO + .14), (0, MO + .26)], 8, **k(0))
    fahne(g, cx, TZ, MO - 1.75, MO - .15, q)
    # Balustrade auf dem Hauptgesims vor den freien Seiten
    frei = [i for i in range(8) if i not in ((0, 1, 7) if q < 0 else (0, 7, 1))]
    frei = [i for i, w in enumerate(seiten(U)) if w.n[0][1] < -.5 or w.n[0][0] * q > .9]
    for i, w in enumerate(seiten(U)):
        if i not in frei:
            continue
        g.box(w, -.02, w.L + .02, HG, HG + .42, -.46, -.04, faces='ft', **k(.58))
        r = Wand([w.xz(w.L, -.46), w.xz(0, -.46)])
        g.rect(r, 0, r.L, HG, HG + .42, 0, ST, **k(.5))
        for s in (.36, w.L - .36):
            g.pfosten(w, s, .40, HG + .42, HL - HG - .42, dep=.42, d=-.25, **k(.6))
            x, z = w.xz(s, -.25)
            urne(g, x, z, HL + .02)
        g.balustrade(w, .56, w.L - .56, HG + .42, h=HL - HG - .42, dep=.32, d=-.25, step=.27, r=.09, **k(.45))
        # Eckstück
        x, z = w.xz(0, -.25)
        if (i - 1) % 8 in frei:
            g.lathe(ST, (x, z), [(.17, HG), (.17, HL)], 8, **k(.6))


def fahne(g, x, z, y0, y1, q):
    """weiße Hausfahne mit rotem Streifen, vom Westwind nach Osten geweht"""
    a = .35 + .2 * q
    d = np.array([math.cos(a), math.sin(a)])
    for mat, u0, u1 in (('FlaggeWeiss', .33, 1.0), ('BannerRot', .12, .33), ('FlaggeWeiss', 0, .12)):
        U, H = np.linspace(.05, 2.5, 13), np.linspace(y0 + (y1 - y0) * u0, y0 + (y1 - y0) * u1, 4)
        V = np.array([[(x + d[0] * u - d[1] * .16 * math.sin(3.4 * u + .8 * y + q) * u ** .7, y - .13 * u, z + d[1] * u + d[0] * .16 * math.sin(3.4 * u + .8 * y + q) * u ** .7) for y in H] for u in U])
        N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
        uv = np.stack(np.meshgrid(U, H, indexing='ij'), -1)
        g.grid(mat, V, N, uv, **k(0))
        g.grid(mat, V[::-1], -N[::-1], uv[::-1], **k(0))


def vorbau(g):
    """verglaster Gartensaal vor dem Mittelrisalit, darüber der Balkon mit Reliefbrüstung"""
    Z = 4.35
    P = [(-M, ZB), (-M, Z), (M, Z), (M, ZB)]
    YS, YF, YA = 1.92, 6.36, 6.55                                      # Sohlbank, Fensterkopf, Unterkante Architrav
    wf = Wand(P[1:3])
    pf = [.36, 4.14, 2 * M - 4.14, 2 * M - .36]
    g.sweep(ST, P, [(.16, -1.2), (.16, .16), (.12, .20), (.10, .30), (0, .32)], smooth=False, **k(.72))
    for w in (Wand(P[0:2]), wf, Wand(P[2:4])):
        fr = w is wf
        A = pf if fr else ([.16, w.L - .36] if w.p[0][0] < 0 else [.36, w.L - .16])
        br = [.72] * 4 if fr else ([.32, .72] if w.p[0][0] < 0 else [.72, .32])
        for s, b in zip(A, br):
            g.box(w, s - b / 2, s + b / 2, .30, YA, -.40, 0, faces='flr', **k(.42))
            g.sweep(ST, [(s - b / 2, -.40), (s - b / 2, 0), (s + b / 2, 0), (s + b / 2, -.40)], [(.07, .30), (.07, .42), (.03, .50), (.05, .56), (0, .62)], w=w, smooth=False, **k(.6))
            g.sweep(ST, [(s - b / 2, -.40), (s - b / 2, 0), (s + b / 2, 0), (s + b / 2, -.40)], [(0, YA - .42), (.025, YA - .40), (.025, YA - .36), (0, YA - .34), (0, YA - .18), (.05, YA - .10), (.07, YA - .08), (.07, YA)], w=w, smooth=False, **k(.55))
        for (s0, b0), (s1, b1) in zip(zip(A, br), list(zip(A, br))[1:]):
            a, b = s0 + b0 / 2, s1 - b1 / 2
            tuer_ = not fr                                             # an beiden Seiten führt eine Glastür auf die Freitreppe
            y0 = 1.12 if tuer_ else YS
            o = Op((a + b) / 2, b - a, y0, YF)
            g.fenster(w, o, .10, d=-.22, frame=None, cols=4 if fr else 2, rows=5, bar=.04, rahmen=.09, glas='GlasHaus', holz=RG, age=.4, ash=0)
            g.box(w, a, b, YF - .30, YF, -.30, -.10, RG, faces='fb', **k(0))
            if not lmlib.FLACH and fr:
                t = {0: .30, 1: 1.45, 2: .22}[len([q for q in A if q < a]) - 1]
                g.box(w, a + .03, b - .03, YF - .30 - t, YF - .30, -.17, -.15, 'Screen', faces='fb', **k(0))
            g.rect(w, a, b, YF, YA, -.22, ST, **k(.45))
            wangen(g, w, a, b, YF, YF + .001, -.32, -.22, ST, 'b', **k(.45))
            if not lmlib.FLACH:
                yk = y0 + (YF - y0) * .745
                g.box(w, a, b, yk - .06, yk + .06, -.30, -.20, RG, faces='ftb', **k(0))
                g.box(w, (a + b) / 2 - .065, (a + b) / 2 + .065, y0, YF, -.30, -.20, RG, faces='flr', **k(0))
            g.panel(w, a, b, .30, y0, [], d=-.14, mat=ST, **k(.38))
            if fr:
                g.box(w, a, b, y0 - .10, y0, -.30, -.04, faces='ftb', **k(.55))
                for i in range(3):
                    rahmenfeld(g, w, a + (b - a) * (i + .5) / 3, 1.06, (b - a) / 3 * .82, 1.18, -.14, alt=.42)
            else:
                g.box(w, a, b, y0 - .12, y0, -.30, .06, faces='ft', **k(.6))
    # Gebälk mit Rosettenfries; auf gleicher Höhe wie das Gurtgesims
    pr = [(-.40, YA), (0, YA), (0, YA + .16), (.03, YA + .165), (.03, YA + .20), (0, YA + .205), (0, GU + .24), (.05, GU + .25)] + [(a, y) for a, y in GURT if y > GU + .37]
    pr[-1] = (-.30, GO)
    g.sweep(ST, P, pr, smooth=False, **k(.45))
    for w in (Wand(P[0:2]), wf, Wand(P[2:4])):
        rosettenfries(g, w, .10, w.L - .10, YA + .43, 0)
        zahnreihe(g, w, 0, w.L, GU + .25, GU + .37, .04, .135)
    innen = Wand([(M - .40, ZB), (M - .40, Z - .40), (-M + .40, Z - .40), (-M + .40, ZB)])
    g.poly('PutzWeiss', [(-M + .3, YA + .02, ZB), (M - .3, YA + .02, ZB), (M - .3, YA + .02, Z - .3), (-M + .3, YA + .02, Z - .3)], n=(0, -1, 0), **k(.3))
    g.poly('Blechdeck', [(-M, GO, ZB), (-M, GO, Z), (M, GO, Z), (M, GO, ZB)], n=(0, 1, 0), **k(.4))
    # Brüstung
    zierbruestung(g, wf, 0, wf.L, GO, 8.76, pf, 3, pb=.58)
    for w in (Wand(P[0:2]), Wand(P[2:4])):
        zierbruestung(g, w, 0, w.L, GO, 8.76, [.20, w.L - .36] if w.p[0][0] < 0 else [.36, w.L - .20], 3, pb=.45)


def loggia(g):
    """Eingangshalle zwischen den Türmen: zwei ionische Säulen, Eckpfeiler, Kassettendecke, Balkon mit Reliefbrüstung"""
    x, Z = TX - TA, -23.75
    w = Wand([(x, Z), (-x, Z)])
    YB, YA = .46, 5.92
    # Boden und Stufen
    g.poly('Platten', [(-x, YB, ZN), (x, YB, ZN), (x, YB, Z - .55), (-x, YB, Z - .55)], n=(0, 1, 0), **k(.4, 1.0))
    for i in range(3):                                                # drei Stufen, seitlich von Kübelwangen gefasst
        g.box(w, 1.0, w.L - 1.0, -.3, YB - .153 * i, .55 + .36 * (i - 1) if i else .2, .55 + .36 * i, faces='ft', **k(.62))
    for a, b in ((-.02, 1.0), (w.L - 1.0, w.L + .02)):
        g.box(w, a, b, -.3, YB + .02, 0, 1.36, faces='flrt', **k(.68))
    for s in (.42, w.L - .42):
        g.box(w, s - .42, s + .42, YB, YA, -.84, 0, faces='flr', **k(.42))
        hw = Wand([w.xz(s + .42, -.84), w.xz(s - .42, -.84)])
        g.rect(hw, 0, hw.L, YB, YA, 0, ST, **k(.42))
        q = [(s - .42, -.84), (s - .42, 0), (s + .42, 0), (s + .42, -.84)]
        g.sweep(ST, q, [(.07, YB), (.07, YB + .14), (.03, YB + .22), (.05, YB + .28), (0, YB + .34)], w=w, closed=True, smooth=False, **k(.55))
        g.sweep(ST, q, [(0, YA - .46), (.03, YA - .44), (.03, YA - .39), (0, YA - .37), (0, YA - .18), (.06, YA - .10), (.08, YA)], w=w, closed=True, smooth=False, **k(.5))
    for q in (-1, 1):
        ionisch_k(g, w, w.L / 2 + q * 1.85, -.42, .38, YB, YA)
    pr = [(0, YA), (0, GU + .12), (.03, GU + .14), (.03, GU + .24), (.05, GU + .25)] + [(a, y) for a, y in GURT if y > GU + .37]
    g.sweep(ST, [(-.15, 0), (w.L + .15, 0)], pr, w=w, smooth=False, caps=True, **k(.45))
    rosettenfries(g, w, .2, w.L - .2, (YA + GU + .12) / 2, 0, teilung=.84, r=.12)
    zahnreihe(g, w, 0, w.L, GU + .25, GU + .37, .04, .135)
    wi = Wand([(-x, Z + .84), (x, Z + .84)])
    g.rect(wi, 0, wi.L, YA, YA + .5, 0, ST, **k(.4))
    g.poly(ST, [(-x, YA, Z), (x, YA, Z), (x, YA, Z + .84), (-x, YA, Z + .84)], n=(0, -1, 0), **k(.4))
    g.poly('PutzWeiss', [(-x, YA + .48, Z + .8), (x, YA + .48, Z + .8), (x, YA + .48, ZN), (-x, YA + .48, ZN)], n=(0, -1, 0), **k(.3))
    if not lmlib.GROB:
        for i in range(1, 6):
            xx = -x + 2 * x * i / 6
            g.box(Wand([(xx + .5, Z + .85), (xx - .5, Z + .85)]), .38, .62, YA + .26, YA + .48, -(abs(ZN - Z) - .86), 0, faces='lrb', **k(.35))
    g.poly('Blechdeck', [(-x, GO, ZN), (x, GO, ZN), (x, GO, Z), (-x, GO, Z)], n=(0, 1, 0), **k(.4))
    zierbruestung(g, w, 0, w.L, GO, 8.76, [.42, w.L / 2 - 1.85, w.L / 2 + 1.85, w.L - .42], 3)


def dach(g):
    """Umgang mit Holzbohlen hinter der Attika, eingesenktes Zinkdach mit Technikkasten, Geländer"""
    A = [(-B + .5, -.5), (B - .5, -.5), (B - .5, ZC + .5), (XR - .5, ZC + .5), (XR - .5, zt - .5), (TX - 1.2, TZ + TO - .1), (TX - TO + .1, TZ + 1.2), (TX - TA, ZN + .5)]
    A = A + [(-a, z) for a, z in A[::-1]]
    I = [(-7.8, -4.5), (7.8, -4.5), (7.8, -16.5), (-7.8, -16.5)]
    y = 16.86
    A = A if flaeche2(A) < 0 else A[::-1]
    deck(g, 'BohlenGrau', A, y, [I], **k(.45, 0))
    g.poly('BohlenGrau', [(-M + .5, y, -.52), (M - .5, y, -.52), (M - .5, y, ZB - .5), (-M + .5, y, ZB - .5)], n=(0, 1, 0), **k(.45))
    K = [(-2.9, -8.6), (4.1, -8.6), (4.1, -11.6), (-2.9, -11.6)]
    for (a, b), (c, d) in zip(zip(I, I[1:] + I[:1]), zip(K, K[1:] + K[:1])):
        g.dach('ZinkDach', [(a[0], 15.75, a[1]), (b[0], 15.75, b[1]), (d[0], 15.15, d[1]), (c[0], 15.15, c[1])], **k(.4))
        r = Wand([b, a]) if Wand([b, a]).n[0] @ (np.array([0, -10.5]) - np.array(a)) > 0 else Wand([a, b])
        g.rect(r, 0, r.L, 15.0, y, 0, 'ZinkDach', **k(.45))
        gelaender_(g, r, y)
    P = K if flaeche2(K) < 0 else K[::-1]
    g.sweep('ZinkDach', P, [(0, 14.8), (0, 16.35), (.08, 16.36), (.08, 16.45)], closed=True, smooth=False, **k(.4))
    g.poly('EisenHell', [(a, 16.45, b) for a, b in gehrung(P, .08)], n=(0, 1, 0), **k(.4))


def gelaender_(g, w, y, h=1.02):
    n = max(1, int(round(w.L / 1.6)))
    for i in range(n + 1):
        s = w.L * i / n
        if lmlib.FLACH and i % 3:
            continue
        g.box(w, s - .025, s + .025, y, y + h, -.09, -.04, 'EisenHell', faces='flr', **k(0))
        r = Wand([w.xz(s + .025, -.09), w.xz(s - .025, -.09)])
        g.rect(r, 0, r.L, y, y + h, 0, 'EisenHell', **k(0))
    g.tube('Edelstahl', [raum(w, 0, y + h, -.065), raum(w, w.L, y + h, -.065)], .024, 6, **k(0))
    if not lmlib.GROB:
        for j in range(5):
            g.tube('EisenHell', [raum(w, 0, y + .14 + .16 * j, -.065), raum(w, w.L, y + .14 + .16 * j, -.065)], .006, 3, **k(0))


def kollision(g):
    P = UMR if flaeche2(UMR) < 0 else UMR[::-1]
    g.kol(P, -1.7, 16.86)
    v = [(-M, ZB), (M, ZB), (M, 4.35), (-M, 4.35)]
    g.kol(v if flaeche2(v) < 0 else v[::-1], -.6, 8.76)
    for cx in (-TX, TX):
        g.kol(okt(cx, TZ, TO), 16.2, 25.0)
    x = TX - TA
    for a in (-x + .42, -1.85, 1.85, x - .42):
        g.kol(okt(a, -23.3, .42), 0, 5.7)
    b = [(-x, ZN), (x, ZN), (x, -24.3), (-x, -24.3)]
    g.boden(b, .46)
    o = [(-x, ZN), (x, ZN), (x, -23.75), (-x, -23.75)]
    g.kol(o if flaeche2(o) < 0 else o[::-1], 5.62, 8.76)


def bau():
    g = Geo()
    haus(g)
    # Gurtgesims in zwei Zügen: vor Gartensaal und Eingangshalle läuft deren eigenes Gebälk durch
    i0, i1 = FRONT.index((M, ZB)), FRONT.index((-M, ZB))
    rechts = FRONT[i0:] + OSTL[1:]
    links = WESTL + FRONT[1:i1 + 1]
    for P in (rechts, links):
        gurtgesims(g, P)
    erker_oben(g)
    pilasterfront(g)
    gebaelk(g)
    attika(g)
    for cx in (-TX, TX):
        turm(g, cx)
    vorbau(g)
    loggia(g)
    dach(g)
    kollision(g)
    return g


def strahler():
    """Anstrahlung: warmes Licht vom Boden vor der Elbfront, in den Türmen und in der Eingangshalle"""
    L = [((x, .3, 9.0), 60) for x in (-9.2, -3, 3, 9.2)]
    L += [((cx, 20.4, TZ), 45) for cx in (-TX, TX)]
    return L + [((0, 4.8, -22.2), 35)]
