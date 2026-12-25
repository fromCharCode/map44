"""Schloss Eckberg, Nordflügel mit Wintergarten, bewachsenes Eckzimmer am Westturm und Gartenterrasse. Maße und Quellen siehe ecklib.py;
die Nordseite des Flügels steht im Gehölz und ist auf keinem Foto zu sehen, ihre Achsen folgen der Südseite.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from ecklib import *
from ecklib import _an_ as _an, seiten
from eck_haus import walm
from albr_nord import efeu, buchs
from terrassenlib import schirm, tisch

INFO = {"file": "eck_nord.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 20.0, "zelle": 24.0, "boden": -.6,
        "notes": "Schloss Eckberg, Nordflügel: Grundriss LoD2, Höhen aus dem gelösten Luftbild, Nordseite sinngemäß."}
ANSICHTEN = {
    'foto134': _an((-38.4, 1.7, 19.9), (-18, 5, -4), 60, (215, 38)), 'winter': _an((-30, 3.0, 4), (-27, 4, -9), 62, (215, 38)), 'eckzimmer': _an((-27, 1.8, 3), (-18, 3.5, -5), 60, (215, 38)),
    'nord': _an((-20, 8, -40), (-19, 5, -18), 60, (30, 35)), 'ost': _an((8, 3, -28), (-4, 6, -15), 50, (60, 35)), 'dach': _an((-30, 32, 12), (-20, 9, -12), 48),
}

XW, XO, ZN, ZW, ZS = -35.90, -2.90, -18.50, -8.80, -11.0            # Außenflächen; ZW Wintergarten, ZS zurückgesetzter Teil östlich davon
XE = -20.80                                                         # Rücksprung der Südseite
GFL, GZ = 9.33, 6.10                                                # Kranzgesimse: Flügel, Eckzimmer
TB, TZ = .55, -5.20                                                 # Terrasse: Belag, Vorderkante


def fluegel(g):
    P = [(XO, -11.2), (XO, ZN), (XW, ZN), (XW, ZW), (XE, ZW), (XE, ZS), (-12.5, ZS)]
    ws = seiten(P)
    ops = {i: [] for i in range(6)}
    # Ostgiebel an der Auffahrt
    o = lambda z: -11.2 - z
    ops[0] += [gruppe(g, ws[0], o(-15.8), 1.50, 6.62, 8.72, 3, stufen=(7.9,), rand=.14, oben=.12), gruppe(g, ws[0], o(-13.0), .62, 6.92, 8.62, 1, rand=.14, oben=.12),
               gruppe(g, ws[0], o(-15.8), 1.40, 2.15, 4.45, 2, stufen=(3.65,), rand=.14, oben=.12), gruppe(g, ws[0], o(-13.0), .62, 2.15, 4.45, 1, rand=.14, oben=.12)]
    # Nordseite: Zimmerfenster in gleichen Achsen
    n = lambda x: XO - x
    for i, x in enumerate((-5.4, -9.6, -13.8, -18.0, -22.2, -26.4, -30.6, -34.0)):
        ops[1].append(gruppe(g, ws[1], n(x), 1.36, 6.62, 8.70, 2, stufen=(7.9,), rand=.14, oben=.12))
        if i != 2:
            ops[1].append(gruppe(g, ws[1], n(x), 1.30, 2.15, 4.45, 2, stufen=(3.65,), rand=.14, oben=.12))
    t = Tudor(n(-13.8), 1.20, .15, 2.60, .36)                        # Wirtschaftseingang
    if lmlib.FLACH:
        t.flach = True
        g.rect(ws[1], t.a, t.b, t.y0, 2.8, .04, 'TuerHolz', **k(0))
    else:
        g.fenster(ws[1], t, .24, d=0, frame=[(.18, 0), (.18, .03), (.06, .05), (0, .0)], mat=GW, glas='TuerHolz', holz=None, sill=False, age=.42, ash=0)
    ops[1].append(t)
    for z in (-15.9, -11.6):
        ops[2] += [gruppe(g, ws[2], z - ZN, 1.36, 6.62, 8.70, 2, stufen=(7.9,), rand=.14, oben=.12), gruppe(g, ws[2], z - ZN, 1.30, 2.15, 4.45, 2, stufen=(3.65,), rand=.14, oben=.12)]
    # Südseite: Obergeschoss
    x = lambda v: v - XW
    for a, b, m in ((-33.97, -31.47, 3), (-29.19, -27.64, 2), (-23.62, -21.76, 2)):
        ops[3].append(gruppe(g, ws[3], x((a + b) / 2), b - a, 6.60, 8.72, m, stufen=(7.92,), rand=.13, oben=.12))
    # Wintergarten: fünf Gruppen mit überhöhter Mitte zwischen schlanken Pfeilern
    for a, b in ((-35.0, -32.7), (-32.38, -29.96), (-29.69, -27.14), (-26.76, -24.14), (-23.74, -21.16)):
        q = gruppe(g, ws[3], x((a + b) / 2), b - a - .10, 1.62, 4.34, 3, stufen=(3.52,), rand=.10, oben=.20, breiten=(1, 1.22, 1), mitte=.36, holz='SprosseWeiss')
        ops[3].append(q)
        if not lmlib.GROB:                                          # Blendbogen über der Gruppe
            w = ws[3]
            c, h = (q.a + q.b) / 2, (q.b - q.a) / 2
            g.sweep(GW, [(c - h, 3.5), (c - h * .98, 4.25), (c - h * .72, 4.72), (c - h * .32, 4.98), (c, 5.12), (c + h * .32, 4.98), (c + h * .72, 4.72), (c + h * .98, 4.25), (c + h, 3.5)], [(.05, .02), (.04, .08), (-.01, .08), (-.03, .03)], w=w, plane='v', caps=True, **k(.45))
    # zurückgesetzter Teil: über dem Dach des Eckzimmers Fenster und Austritt
    y = lambda v: v - XE
    ops[5].append(gruppe(g, ws[5], y(-16.45), 1.70, 6.74, 8.70, 3, stufen=(7.95,), rand=.13, oben=.12))
    tt = Op(y(-19.80), 1.12, 6.32, 8.55)
    g.fenster(ws[5], tt, .22, d=0, frame=[(.13, 0), (.13, .03), (0, .02)], mat=GW, glas=None, holz=None, sill=False, age=.4, ash=0)
    tuer(g, ws[5], tt.c, tt.w, tt.y0, tt.y1, -.20, 2, 3, 'TuerHolz')
    ops[5].append(tt)
    for i, w in enumerate(ws):
        lochwand(g, w, 0, w.L, 6.0 if i in (4, 5) else -.6, GFL - .2, ops[i], mat=MW, **k(.5 if i in (1, 2) else .44, 1.0))
        if i < 4:
            sockel(g, w, 0, w.L, -.6, 1.06, [t] if i == 1 else [])
    sockelkante(g, P[:3] + [P[3]], 1.06)
    gurt(g, [(XO, -11.3)] + P[1:5], GN)
    bruestung(g, P, GFL, .95, 1.72, teile=(3, 12, 4, 6, 1, 3), enden=(True, False))
    fallrohr(g, ws[0], .55, .3, 8.9)
    fallrohr(g, ws[3], x(-30.35), 5.9, 8.9)
    fallrohr(g, ws[3], x(-21.35), 5.9, 8.9)
    # Kupferdach: Walm über dem Flügel, der Rücksprung an der Südseite mit eigener Traufe
    y0, y1, zf = GFL + .10, 11.45, -13.9
    a, b = (XW + 4.4, y1, zf), (XO - 4.4, y1, zf)
    e = .26
    g.dach(KU, [(XW + e, y0, ZN + e), (XW + e, y0, ZW - e), a], **k(.3))
    g.dach(KU, [(XO - e, y0, ZN + e), (XO - e, y0, -11.2), b], **k(.3))
    g.dach(KU, [(XW + e, y0, ZN + e), (XO - e, y0, ZN + e), b, a], **k(.3))
    m = (XE - e, y1, zf)
    g.dach(KU, [(XW + e, y0, ZW - e), (XE - e, y0, ZW - e), m, a], **k(.3))
    g.dach(KU, [(XE - e, y0, ZW - e), (XE - e, y0, ZS - e), m], **k(.3))
    g.dach(KU, [(XE - e, y0, ZS - e), (XO - e, y0, ZS - e), b, m], **k(.3))
    if not lmlib.GROB:
        for x_, z_ in ((-31.0, -15.4), (-24.0, -15.8), (-15.0, -15.6), (-9.5, -15.4)):          # Schornsteinköpfe
            w = Wand([(x_ - .45, z_ + .3), (x_ + .45, z_ + .3)])
            g.box(w, 0, .9, 10.2, 12.55, -.6, 0, MW, faces='flrt', **k(.6, 1.0))
            g.rect(Wand([(x_ + .45, z_ - .3), (x_ - .45, z_ - .3)]), 0, .9, 10.2, 12.55, 0, MW, **k(.6, 1.0))
            R = [(x_ - .45, z_ - .3), (x_ + .45, z_ - .3), (x_ + .45, z_ + .3), (x_ - .45, z_ + .3)]
            g.sweep(GW, R if flaeche2(R) < 0 else R[::-1], [(0, 12.40), (.07, 12.46), (.07, 12.58), (-.3, 12.60)], closed=True, smooth=False, **k(.6))
    g.kol(ecke_z([(XW, ZN), (XW, ZW), (XE, ZW), (XE, ZS), (XO, ZS), (XO, ZN)]), -.6, 10.4)


def eckzimmer(g, rng):
    """niedriger Eckbau zwischen Wintergarten und Westturm, bis unter das Gesims von Wein und Glyzinien überwachsen"""
    P = [(-21.05, ZW), (-21.0, -5.62), (-18.80, -3.30), (-15.95, -2.72)]
    W, S_, O_ = seiten(P)
    t = Tudor(-6.98 - ZW, 1.16, .60, 3.95, .50)
    f = Tudor(S_.L * .46, 1.18, 1.60, 4.20, .44)
    for w, o, h in ((W, t, 'TuerHolz'), (S_, f, HO)):
        if lmlib.FLACH:
            o.flach = True
            g.rect(w, o.a - .15, o.b + .15, o.y0 - .1, o.y1 + o.rise + .1, .03, GW, **k(.35))
            g.rect(w, o.a, o.b, o.y0, o.y1 + .2, .06, 'GlasHaus', age=0, ash=0)
            continue
        g.fenster(w, o, .34, d=0, frame=[(.20, 0), (.20, .04), (.08, .06), (0, .0)], mat=GW, cols=2, rows=3, bar=.05, holz=h, glas='GlasHaus', rahmen=.09, age=.36, ash=0, sill=w is S_)
    wandzug(g, P, -.6, GZ - .2, {0: [t], 1: [f]}, alt=.5)
    bruestung(g, P, GZ, .85, 1.50, teile=(1, 2, 1), enden=(True, False), art='pass')
    D = P + [(-12.5, -2.6), (-12.5, ZS), (XE, ZS), (XE, ZW)]
    g.poly(KU, [(a, GZ + .06, b) for a, b in D], n=(0, 1, 0), **k(.35))
    # Bewuchs: Flächen neben und über den Öffnungen, Rankkante ungleichmäßig
    ob = lambda s, a=0.0: GZ - .55 + .30 * math.sin(s * 2.1 + a) + .18 * math.sin(s * 5.3 + a)
    for w, o, a in ((W, t, .4), (S_, f, 1.7)):
        l, r = o.a - .28, o.b + .28
        if l > .25:
            efeu(g, w, .02, l, -.1, lambda s: ob(s, a), rng, 46)
        efeu(g, w, r, w.L - .02, -.1, lambda s: ob(s, a), rng, 46)
        efeu(g, w, l, r, o.y1 + o.rise + .24, lambda s: ob(s, a), rng, 46)
    efeu(g, O_, .02, O_.L, -.1, lambda s: ob(s, 3.0), rng, 46)
    g.kol(ecke_z(P + [(-12.5, -2.72), (-12.5, ZS), (XE, ZS)]), -.6, GZ + .8)


def ranken(g, rng):
    """Ranken am Westturm bis zum Gurt und als Band über dem Wintergarten"""
    from eck_haus import okt
    from eck_turm import WT, WA
    P = okt(WT, WA)
    for i, h in ((7, 4.4), (0, 6.3), (1, 6.6)):
        a, b = P[i], P[(i + 1) % 8]
        w = Wand([a, b])
        if i == 0:                                                  # Schlitzfenster in der Mitte bleibt frei
            efeu(g, w, .02, w.L / 2 - .30, 0, lambda s: h - .5 * math.sin(s * 3), rng, 42)
            efeu(g, w, w.L / 2 + .30, w.L - .02, 0, lambda s: h - .7 * math.sin(s * 2), rng, 42)
        else:
            efeu(g, w, .02, w.L - .02, 0, lambda s: h - .5 * math.sin(s * 3 + i), rng, 42)
    w = Wand([(XW, ZW), (XE, ZW)])
    efeu(g, w, .4, w.L - .1, lambda s: 5.20 + .10 * math.sin(s * 2.6), lambda s: 5.72 + .10 * math.sin(s * 1.9), rng, 40)


def terrasse(g, rng):
    """Terrasse vor dem Wintergarten: niedrige Mauer, breite Stufen, Tische unter hellen Schirmen"""
    F = [(XW - .1, ZW), (XW - .1, TZ), (-29.1, TZ), (-29.1, TZ - .02), (-26.9, TZ - .02), (-26.9, TZ), (-21.3, TZ), (-20.95, ZW + 3.1)]
    B = [(XW - .1, ZW), (XW - .1, TZ), (-21.3, TZ), (-20.98, -5.9), (-21.05, ZW)]
    g.poly('Platten', [(a, TB, b) for a, b in B], n=(0, 1, 0), **k(.45, 1.0))
    for P in ([(XW - .1, ZW), (XW - .1, TZ), (-29.1, TZ)], [(-26.9, TZ), (-21.3, TZ), (-20.98, -5.7)]):
        for w in seiten(P):
            g.rect(w, 0, w.L, -.6, TB - .06, 0, 'Bruch', **k(.6, 1.0))
        g.sweep(GW, P, [(0, TB - .10), (.05, TB - .08), (.06, TB + .02), (-.34, TB + .03), (-.34, TB - .02)], caps=True, smooth=False, **k(.6))
    n = 3
    for i in range(n):
        y1 = TB * (n - i) / (n + 1) + .0
        z1 = TZ + .34 * i
        w = Wand([(-29.1, z1 + .34), (-26.9, z1 + .34)])
        g.box(w, 0, w.L, -.3, y1, -.36, .02, 'Platten', faces='flrt', **k(.55))
        g.col += [(-29.1, y1, z1), (-26.9, y1, z1), (-26.9, y1, z1 + .34), (-29.1, y1, z1), (-26.9, y1, z1 + .34), (-29.1, y1, z1 + .34)]
    w = Wand([(-29.1, TZ), (-26.9, TZ)])
    g.rect(w, 0, w.L, -.3, TB, 0, 'Platten', **k(.55))
    if not lmlib.FLACH:
        for a, b in ((-35.6, -29.5), (-26.5, -21.7)):
            buchs(g, [(a, TZ + .32), (b, TZ + .32)], rng, .36, .42, .0)
        vor, g.grp = g.grp, 'nah' if lmlib.GROB else 'main'
        for x in (-34.0, -31.2, -25.2, -22.9):
            schirm(g, x, -7.0, TB, 1.45, mat='SchirmHell')
        g.grp = 'nah'
        if not lmlib.GROB:
            for x in (-34.0, -31.2, -25.2, -22.9):
                tisch(g, x + .7, -6.6, TB, rng)
        g.grp = vor
    g.boden(ecke_z(B), TB)
    g.kol(ecke_z([(XW - .1, ZW), (XW - .1, TZ), (-29.1, TZ), (-29.1, ZW)]), -.6, TB)
    g.kol(ecke_z([(-26.9, ZW), (-26.9, TZ), (-21.3, TZ), (-21.05, ZW)]), -.6, TB)


def bau():
    g = Geo()
    rng = np.random.default_rng(71)
    fluegel(g)
    eckzimmer(g, rng)
    ranken(g, rng)
    terrasse(g, rng)
    return g


def strahler():
    return [((x, .7, z), w) for x, z, w in ((-34.0, -5.6, 28), (-30.6, -5.6, 28), (-25.4, -5.6, 28), (-22.6, -5.6, 28), (-19.6, .5, 24), (-7.0, -24.0, 40))]
