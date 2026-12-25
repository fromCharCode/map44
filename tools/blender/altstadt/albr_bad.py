"""Schloss Albrechtsberg, Terrasse am Hang: halbrunde Kolonnade des Römischen Bades, Becken, zwei Treppen und Seitentempel.

Lage nach Luftbild und Befliegung (Brüstungsring Halbmesser 10,7 m, Boden 15,7 m, obere Ebene 24,3 m), Gliederung nach Drohnenfoto und
Nahaufnahmen. Der östliche Tempel ist samt Giebel erneuert, dem westlichen fehlt der Giebel noch.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from albrlib import *
from albrlib import _an_ as _an
from albr_terrasse import flaeche, stufe
from albr_nord import rand, efeu

INFO = {"file": "albr_bad.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 14.0, "zelle": 24.0, "boden": -19.4,
        "notes": "Schloss Albrechtsberg, Römisches Bad mit Kolonnade und Seitentempeln: Lage nach Luftbild und Befliegung, Gliederung nach Fotos."}
ANSICHTEN = {
    'foto316': _an((14, 8, 142), (-1, -17, 70), 40, (150, 45)), 'foto60': _an((29.5, -17.7, 83), (38.5, -16.0, 70), 62, (215, 45)), 'foto52': _an((49.5, -17.7, 84.5), (36, -15.6, 70), 66, (140, 40)), 'foto53': _an((-49.0, -17.7, 80.5), (-38, -15.8, 70), 70, (215, 40)),
    'ring': _an((-5.5, -17.6, 88), (3, -15.2, 62), 74, (215, 45)), 'dach': _an((-22, 2.0, 44), (4, -13.6, 74), 60, (200, 45)),
}
CX, CZ, R_ = -.40, 71.3, 10.7                                       # Kolonnade: Mitte und Halbmesser der Säulenflucht
RW, RD = 13.45, 14.9                                                # Rückwand, Außenrand des Dachwegs
YO, YT, YB, YP = -11.70, -19.40, -20.30, -17.55                     # obere Ebene, Hauptterrasse, Beckenboden, Boden der Kolonnade
YG, YA = -13.05, -11.95                                             # Unter- und Oberkante des Gebälks
ZF_, ZH = 72.6, 69.1                                                # Front und Rückwand der Seitentreppen
UA, UP_, UL0, UL1, UE = 16.9, 19.6, 27.0, 29.6, 37.0                # Eckbau, oberes Podest, Zwischenpodest, Treppenfuß
YZ, YS = -15.40, -19.10                                             # Zwischenpodest, Boden der Tempel
TC, TA = 41.4, 3.95                                                 # Tempel: Mitte und halbe Breite
YK, YV = -13.55, -12.45                                             # Tempelgebälk


def sued(q, u0, u1, z):
    """nach Süden gerichtete Wand zwischen den Achsabständen u0 < u1 auf der Seite q, dazu die Umrechnung u -> s"""
    a, b = CX + q * u0, CX + q * u1
    return (Wand([(a, z), (b, z)]), lambda u: u - u0) if q > 0 else (Wand([(b, z), (a, z)]), lambda u: u1 - u)


def kreis(r, n, a0=-math.pi / 2, a1=math.pi / 2):
    return [(CX + r * math.sin(a), CZ - r * math.cos(a)) for a in np.linspace(a0, a1, n)]


def kolonnade(g):
    n = 15
    fein = 31 if lmlib.GROB else 46
    P = [(CX - R_, ZF_)] + kreis(R_, fein) + [(CX + R_, ZF_)]
    w = Wand(P, glatt=True)
    # Unterbau unter den Säulen: dunkles Quaderwerk, zwei flache Stufen davor
    g.panel(w, 0, w.L, YB - .5, YP - .14, [], mat='Bruch', age=.85, ash=1.0)
    g.sweep(ST, P, [(0, YP - .18), (.05, YP - .16), (.10, YP - .10), (.10, YP - .01), (.07, YP), (-.75, YP + .003)], smooth=False, caps=True, **k(.7))
    g.sweep(ST, P, [(.52, YB - .1), (.52, YB + .15), (.26, YB + .152), (.26, YB + .30), (0, YB + .302)], smooth=False, caps=True, **k(.85))
    # Säulen
    A = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    for i, a in enumerate(A):
        q = Wand([(CX + R_ * math.sin(a) - math.cos(a), CZ - R_ * math.cos(a) - math.sin(a)), (CX + R_ * math.sin(a) + math.cos(a), CZ - R_ * math.cos(a) + math.sin(a))])
        dorisch(g, q, 1.0, -.36, .235, YP, YG, alt=.34, segs=14)
    # Gebälk: Architrav, Fries, ausladendes Gesims; innen glatt
    g.sweep(ST, P, [(-.66, YG), (-.06, YG), (-.06, YG + .20), (-.03, YG + .21), (-.03, YG + .40), (.02, YG + .43), (.02, YG + .47), (-.05, YG + .49), (-.05, YG + .72), (.02, YG + .76), (.05, YG + .84), (.20, YG + .88), (.24, YG + .90), (.24, YG + 1.02), (.29, YG + 1.08), (.29, YG + 1.12), (-.60, YO)], smooth=False, caps=True, **k(.45))
    B = kreis(R_ + .66, fein)
    C = kreis(RW, fein)
    for i in range(fein - 1):
        g.poly(ST, [(B[i][0], YG, B[i][1]), (B[i + 1][0], YG, B[i + 1][1]), (B[i + 1][0], YG + .35, B[i + 1][1]), (B[i][0], YG + .35, B[i][1])], n=nach(B[i], B[i + 1], 1), **k(.4))
        g.poly('PutzCreme', [(B[i][0], YG + .35, B[i][1]), (B[i + 1][0], YG + .35, B[i + 1][1]), (C[i + 1][0], YG + .35, C[i + 1][1]), (C[i][0], YG + .35, C[i][1])], n=(0, -1, 0), **k(.4))
        A_ = kreis(R_ + .7, fein)
        g.poly('Platten', [(A_[i][0], YP, A_[i][1]), (A_[i + 1][0], YP, A_[i + 1][1]), (C[i + 1][0], YP, C[i + 1][1]), (C[i][0], YP, C[i][1])], n=(0, 1, 0), **k(.7))
    # Rückwand mit Wandpfeilern
    r = Wand(C, glatt=True)
    g.panel(r, 0, r.L, YP - .1, YG + .40, [], mat='PutzLingner', age=.55, ash=0)
    g.sweep(ST, C, [(0, YP), (.06, YP), (.06, YP + .30), (.03, YP + .34), (0, YP + .36)], smooth=False, **k(.6))
    for i in range(n + 1):
        s = min(max(r.L * i / n, .24), r.L - .24)
        g.box(r, s - .20, s + .20, YP, YG + .35, 0, .10, faces='flr', **k(.42))
        g.box(r, s - .25, s + .25, YG + .12, YG + .35, 0, .16, faces='flrb', **k(.5))
    # Stirnseiten des Umgangs am Übergang zu den Eckbauten
    for q in (-1, 1):
        a, b = sorted((CX + q * (R_ + .1), CX + q * RW))
        v = Wand([(b, CZ), (a, CZ)])
        g.rect(v, 0, v.L, YP - .1, YG + .40, 0, 'PutzLingner', **k(.5))
        x = CX + q * (R_ + .02)                                    # Wand des Eckbaus neben der ersten Säule
        v = Wand([(x, CZ - .05), (x, ZF_ - .40)]) if q > 0 else Wand([(x, ZF_ - .40), (x, CZ - .05)])
        g.rect(v, 0, v.L, YP - .1, YG + .40, 0, 'PutzLingner', **k(.5))
    # Dachweg und Brüstung
    D, E = kreis(R_ + .30, fein), kreis(RD, fein)
    for i in range(fein - 1):
        g.poly('Platten', [(D[i][0], YO + .02, D[i][1]), (D[i + 1][0], YO + .02, D[i + 1][1]), (E[i + 1][0], YO + .02, E[i + 1][1]), (E[i][0], YO + .02, E[i][1])], n=(0, 1, 0), **k(.75))
    for a, b in zip(E, E[1:]):                                     # Kante zum Hang, der hier stellenweise tiefer liegt
        g.poly(ST, [(a[0], YO + .02, a[1]), (b[0], YO + .02, b[1]), (b[0], YO - .6, b[1]), (a[0], YO - .6, a[1])], n=((a[0] - CX) / RD, 0, (a[1] - CZ) / RD), **k(.8))
    K = [(CX - R_ + .02, ZF_ - .42)] + kreis(R_ - .02, n + 1) + [(CX + R_ - .02, ZF_ - .42)]
    for a, b in zip(K, K[1:]):
        v = Wand([a, b])
        kassettenbruestung(g, v, 0, v.L, YO, YO + .98, 1, alt=.68)


def nach(a, b, s):
    """waagerechte Normale quer zur Strecke a-b"""
    t = np.array(b) - a
    t /= np.linalg.norm(t)
    return (float(-t[1] * s * -1), 0, float(t[0] * s * -1))


def eckbau(g, q):
    """Eckbau zwischen Kolonnade und Treppe: Halbsäulen, gelbe Wand mit Bogennische"""
    w, f = sued(q, R_, UA, ZF_)
    m, d = w.L / 2, -.45
    o = Op(m, 1.40, YT + .55, YT + 3.1, 'arch')
    g.panel(w, 0, w.L, YT - .6, YG, [o], d=d, mat='PutzLingner', age=.55, ash=0)
    g.nische(w, o, .62, d=d, mat='PutzCreme', **k(.45))
    bogenring_(g, w, o, .20, d, .45)
    g.box(w, o.a - .25, o.b + .25, o.y0 - .16, o.y0, d, d + .16, **k(.6))
    g.sweep(ST, [(0, 0), (w.L, 0)], [(d + .10, YT - .5), (d + .10, YT + .36), (d + .05, YT + .42), (d, YT + .44)], w=w, caps=True, smooth=False, **k(.7))
    for s in (.42, 1.75, w.L - 1.75, w.L - .42):
        dorisch(g, w, s, -.40, .30, YT - .02, YG, alt=.40, segs=16)
    for a, b in ((0, .11), (w.L - .11, w.L)):                       # schmale Eckpfeiler neben der zurückgesetzten Wand
        g.box(w, a, b, YT - .6, YG, d - .02, 0, faces='flr', **k(.5, 1.0))
    g.sweep(ST, [(0, 0), (w.L, 0)], [(-.66, YG), (0, YG), (0, YG + .20), (.03, YG + .21), (.03, YG + .40), (.08, YG + .43), (.08, YG + .47), (0, YG + .49), (0, YG + .72), (.08, YG + .76), (.11, YG + .84), (.26, YG + .88), (.30, YG + .90), (.30, YG + 1.02), (.35, YG + 1.08), (.35, YG + 1.12), (-.60, YO)], w=w, smooth=False, caps=True, **k(.48))
    kassettenbruestung(g, w, 0, w.L, YO, YO + .98, 3, alt=.68)
    a, b = sorted((CX + q * (R_ + .3), CX + q * UA))
    flaeche(g, [(a, CZ), (b, CZ), (b, ZF_ - .4), (a, ZF_ - .4)], YO + .02, 'Platten', .75)
    flaeche(g, [(a, ZH - .3), (b, ZH - .3), (b, CZ), (a, CZ)], YO + .02, 'Platten', .75)


def treppe(g, q):
    """zweiläufige Treppe von der oberen Ebene zum Tempel, außen Quaderwange mit Rundfenstern und Kellertür"""
    X = lambda u: CX + q * u
    zi = ZF_ - .38
    treppenlauf(g, X(UE), X(UL1), ZH, zi, YS, YZ, 24)
    treppenlauf(g, X(UL0), X(UP_), ZH, zi, YZ, YO, 24)
    for a, b, y in ((UL0, UL1, YZ), (UA, UP_, YO)):
        x0, x1 = sorted((X(a), X(b)))
        flaeche(g, [(x0, ZH), (x1, ZH), (x1, zi), (x0, zi)], y - .004, 'Platten', .75)
    # Wange außen
    w, f = sued(q, UA, UE, ZF_)
    ops = [rundloch(g, w, f(u), YT + 2.0) for u in (18.8, 21.8, 27.4)]
    tuer_ = Op(f(24.7), .95, YT + .05, YT + 2.05)
    g.box(w, tuer_.a, tuer_.b, tuer_.y0, tuer_.y1, -.24, -.20, 'TuerDunkel', faces='f', **k(0))
    g.sweep(ST, tuer_.contour(w.ds), [(.12, 0), (.12, .04), (0, .05), (0, -.24)], w=w, plane='v', closed=False, **k(.5))
    s0, s1 = sorted((f(UA), f(UL1)))
    g.panel(w, s0, s1, YT - .6, YZ - .06, ops + [tuer_], mat=ST, age=.55, ash=1.0)
    pt = lambda u, y: raum(w, f(u), y, 0)
    nn = (float(w.n[0][0]), 0, float(w.n[0][1]))
    g.poly(ST, [pt(UA, YZ - .06), pt(UL1, YZ - .06), pt(UL1, YZ + .08), pt(UL0, YZ + .08), pt(UP_, YO + .08), pt(UA, YO + .08)], n=nn, **k(.55, 1.0))
    g.poly(ST, [pt(UL1, YT - .6), pt(UE, YT - .6), pt(UE, YS + .08), pt(UL1, YZ + .08)], n=nn, **k(.55, 1.0))
    # Innenseite der Wange über den Stufen
    v = Wand([w.xz(w.L, -.38), w.xz(0, -.38)])
    knick = [(UA, YO), (UP_, YO), (UL0, YZ), (UL1, YZ), (UE, YS)]
    pk = sorted([(f(u), y + .06) for u, y in knick])
    felder = [(UA + .02, UP_, 1), (UP_, UL0, 3), (UL0, UL1, 1), (UL1, UE - .02, 3)]
    for a, b, n in felder:
        sa, sb = sorted((f(a), f(b)))
        schraege(g, w, pk, lambda t: kassettenbruestung(t, w, sa, sb, -.02, .98, n, alt=.62, tief=.38, rosette=True))
    for (a, ya), (b, yb) in zip(knick, knick[1:]):
        c = [raum(w, f(a), ya - .5, -.38), raum(w, f(b), yb - .5, -.38), raum(w, f(b), yb + .1, -.38), raum(w, f(a), ya + .1, -.38)]
        g.poly(ST, c, n=tuple(-x for x in nn), **k(.7, 1.0))
    # Abschluss am Treppenfuß
    e = Wand([(X(UE), ZF_ - .38), (X(UE), ZF_)]) if q < 0 else Wand([(X(UE), ZF_), (X(UE), ZF_ - .38)])
    g.rect(e, 0, e.L, YT - .6, YS + .1, 0, ST, **k(.6))
    # Rückwand über der Treppe bis zur oberen Ebene, darauf Brüstung
    h, fh = sued(q, UA, TC - TA + .1, ZH)
    g.panel(h, 0, h.L, YT - .6, YO - .28, [], mat=ST, age=.5, ash=1.0)
    s0, s1 = sorted((fh(UP_ - .1), fh(TC - TA + .1)))
    g.sweep(ST, [(0, 0), (h.L, 0)], [(0, YO - .30), (.05, YO - .28), (.05, YO - .18), (.14, YO - .13), (.16, YO - .02), (.13, YO + .01), (-.45, YO + .02)], w=h, smooth=False, caps=True, **k(.6))
    kassettenbruestung(g, h, s0, s1, YO + .01, YO + .98, 7, alt=.62, rosette=True)
    a, b = sorted((X(UA - 2.6), X(TC + TA + .45)))                  # Plattenweg der oberen Ebene
    flaeche(g, [(a, ZH - 2.3), (b, ZH - 2.3), (b, ZH - .40), (a, ZH - .40)], YO + .024, 'Platten', .75)


def tempel(g, q):
    """Seitentempel mit vier korinthischen Säulen vor bemalter Wand"""
    X = lambda u: CX + q * u
    neu = q > 0
    w, f = sued(q, TC - TA, TC + TA, ZF_)
    s0, m = 0.0, w.L / 2
    zc = ZF_ - .42
    # Boden mit zwei Stufen
    x0, x1 = sorted((X(UE - .02), X(TC + TA + .25)))
    flaeche(g, [(x0, ZH - .05), (x1, ZH - .05), (x1, ZF_ + .28), (x0, ZF_ + .28)], YS, 'Platten', .7)
    for i, a in enumerate((.28, .64)):
        P = [(x0 - .3 * i, ZF_), (x0 - .3 * i, ZF_ + a), (x1 + .3 * i, ZF_ + a), (x1 + .3 * i, ZH)]
        stufe(g, P, YS - .15 * (i + 1) - (.3 if i else 0), YS - .15 * i, .75)
    for c in (-3.30, -1.15, 1.15, 3.30):
        korinthisch(g, w, m + c, -.42, .31, YS, YK, alt=.40, n=18)
    # bemalte Rückwand
    r, fr = sued(q, TC - TA, TC + TA, ZH + .02)
    feld = 'PutzCreme' if neu else 'PutzLingner'
    g.panel(r, 0, r.L, YS - .4, YK + .3, [], mat=feld, age=.25 if neu else .85, ash=0)
    for c in (-3.62, -1.22, 1.22, 3.62):
        g.box(r, m + c - .24, m + c + .24, YS, YK, 0, .16, faces='flr', **k(.4))
        g.box(r, m + c - .30, m + c + .30, YS, YS + .28, 0, .22, faces='flrt', **k(.5))
        g.sweep(ST, [(m + c - .24, 0), (m + c - .24, .16), (m + c + .24, .16), (m + c + .24, 0)], [(0, YK - .34), (.05, YK - .32), (.05, YK - .24), (.02, YK - .22), (.02, YK - .12), (.09, YK - .06), (.09, YK)], w=r, smooth=False, **k(.45))
    for c, b in ((-2.42, 1.92), (0, 1.96), (2.42, 1.92)):
        if neu:                                                     # erneuert: rote Bildfelder und Streifen
            g.box(r, m + c - .52, m + c + .52, YS + 3.35, YS + 4.45, 0, .012, 'PutzRotFeld', faces='flrtb', **k(.2))
            rahmenfeld(g, r, m + c, YS + 3.9, 1.22, 1.28, 0, alt=.3)
            g.box(r, m + c - b / 2, m + c + b / 2, YS + 2.86, YS + 2.98, 0, .05, faces='flrtb', **k(.3))
            for i in range(4):
                g.box(r, m + c - b / 2 + .06, m + c + b / 2 - .06, YS + .62 + i * .56, YS + .74 + i * .56, 0, .012, 'PutzRotFeld', faces='flrtb', **k(.2))
        else:
            rahmenfeld(g, r, m + c, YS + 3.9, b - .30, 1.5, 0, alt=.7)
            rahmenfeld(g, r, m + c, YS + 1.75, b - .30, 2.2, 0, alt=.7)
    # Eckpfeiler der Seitenwand am Hang und Kassettendecke
    a = f(TC + TA)
    side = Wand([(X(TC + TA), ZH - 3.2), (X(TC + TA), ZH + .05)]) if q < 0 else Wand([(X(TC + TA), ZH + .05), (X(TC + TA), ZH - 3.2)])
    g.rect(side, 0, side.L, YT - 1.5, YO - .3, 0, ST, **k(.65, 1.0))
    vorn, fv = sued(q, TC + TA - .55, TC + TA, ZH + .05)
    g.rect(vorn, 0, vorn.L, YT - 1.5, YO - .3, 0, ST, **k(.65, 1.0))
    zd = YK + .28
    e0, e1 = sorted((X(TC - TA + .05), X(TC + TA - .05)))
    D = [(e0, ZH), (e1, ZH), (e1, zc), (e0, zc)]
    g.poly('PutzCreme', [(x, zd, z) for x, z in D], n=(0, -1, 0), **k(.4))
    if not lmlib.FLACH:
        for c in (-3.30, -1.15, 1.15, 3.30):
            b = Wand([(w.xz(m + c, 0)[0] + .14, ZH), (w.xz(m + c, 0)[0] + .14, zc)][::-1])
            e = Wand([(w.xz(m + c, 0)[0] - .14, ZH), (w.xz(m + c, 0)[0] - .14, zc)])
            for v in (b, e):
                g.rect(v, 0, v.L, YK + .02, zd, 0, ST, **k(.42))
            x = w.xz(m + c, 0)[0]
            g.poly(ST, [(x - .14, YK + .02, ZH), (x + .14, YK + .02, ZH), (x + .14, YK + .02, zc), (x - .14, YK + .02, zc)], n=(0, -1, 0), **k(.42))
    # Gebälk: Unterseite, Innenseite, außen Architrav und Giebel oder flaches Dach
    for z0, z1 in ((zc - .30, zc + .30),):
        g.poly(ST, [(e0, YK, z0), (e1, YK, z0), (e1, YK, z1), (e0, YK, z1)], n=(0, -1, 0), **k(.45))
        v = Wand([(e1, z0), (e0, z0)])
        g.rect(v, 0, v.L, YK, zd + .02, 0, ST, **k(.45))
    if neu:
        dreiecksgiebel(g, w, m, 3.66, YK, YV - YK + 1.80, aus=.36, d=-.10, tief=3.9, alt=.42, geb=YV - YK, akro=.8, schmuck=True)
    else:
        bahn = [(m - 3.66, -3.6), (m - 3.66, -.10), (m + 3.66, -.10), (m + 3.66, -3.6)]
        e, y, ge = YV, YK, YV - YK
        g.sweep(ST, bahn, [(0, y), (0, y + ge * .18), (.02, y + ge * .185), (.02, y + ge * .37), (.06, y + ge * .42), (0, y + ge * .45), (0, e - .22), (.03, e - .20), (.03, e - .09), (.10, e - .08), (.34, e - .05), (.36, e + .04), (.42, e + .10), (.42, e + .13), (-.3, e + .16)], w=w, smooth=False, **k(.6))
        P = [w.xz(m - 3.7, -3.6), w.xz(m - 3.7, -.1), w.xz(m + 3.7, -.1), w.xz(m + 3.7, -3.6)]
        flaeche(g, P, e + .15, 'ZinkDach', .9)
        # hohe Futtermauer westlich des Tempels, fällt mit dem Hang, zum Tempel hin von Efeu überwachsen
        a, b, c = TC + TA - .1, 52.5, 60.2
        m_, fm = sued(q, a, c, ZH - .55)
        ho = lambda s_: float(np.interp(c - s_, (a, b, c), (YO + .10, YO + .10, -16.6)))
        nn = (float(m_.n[0][0]), 0, float(m_.n[0][1]))
        P = [raum(m_, fm(u), y, 0) for u, y in ((c, YT - 1.0), (a, YT - 1.0), (a, YO + .10), (b, YO + .10), (c, -16.6))]
        g.poly(ST, P, n=nn, **k(.8, 1.0))
        g.poly(ST, [tuple(np.array(p) - np.array(nn) * .44) for p in P], n=(-nn[0], 0, -nn[2]), **k(.85, 1.0))       # Bergseite: Der Hang liegt dort tiefer als die Krone
        pk = sorted([(fm(a), YO + .10), (fm(b), YO + .10), (fm(c), -16.6)])
        schraege(g, m_, pk, lambda t: [t.box(m_, i[0], j[0], -.04, .16, -.50, .07, faces='flrtb', **k(.85)) for i, j in zip(pk, pk[1:])])
        efeu(g, m_, fm(50.6), fm(a) - .05, lambda s_: YT - .1, lambda s_: YO + .30, np.random.default_rng(53), 60)
    # Quaderwange neben dem Tempel, tritt aus der Böschung
    if not neu:
        return
    u0, u1 = TC + TA, TC + TA + 3.6
    n_, fn_ = sued(q, u0, u1, ZF_ - .1)
    g.box(n_, 0, n_.L, YT - 1.0, YT + 1.0, -.45, 0, faces='flrt', **k(.6, 1.0))
    r_ = Wand([n_.xz(n_.L, -.45), n_.xz(0, -.45)])
    g.rect(r_, 0, r_.L, YT - 1.0, YT + 1.0, 0, ST, **k(.6, 1.0))


BECKEN_BAD = 8.6, 82.4                                              # Halbmesser und Mitte des südlichen Bogens


def becken(g):
    """vertieftes Bad: Plattenboden, Bordmauer in Höhe der Terrasse"""
    r, zc = BECKEN_BAD
    zk = 84.5
    a = math.acos((zk - zc) / r)
    B = [(CX + r * math.sin(t), zc + r * math.cos(t)) for t in np.linspace(-a, a, 15 if lmlib.GROB else 31)]
    P = [(CX - 10.95, ZF_ + .02), (CX - 10.95, zk)] + B + [(CX + 10.95, zk), (CX + 10.95, ZF_ + .02)]
    F = kreis(R_ + .1, 31)
    ring = P + F[::-1]
    flaeche(g, ring, YB, 'Platten', .95)
    # Bord: Innenwand, Deckplatte, Außenkante
    v = 1 if offen(P, 1.0)[0][0] < P[0][0] else -1
    A, W_ = offen(P, .55 * v), offen(P, 1.95 * v)
    for i in range(len(P) - 1):
        p, q = np.array(P[i]), np.array(P[i + 1])
        t = (q - p) / np.linalg.norm(q - p)
        n = np.array([-t[1], t[0]])
        n = n if n @ (np.array(A[i]) - p) > 0 else -n
        y = YT + .30
        flaeche(g, [A[i], A[i + 1], W_[i + 1], W_[i]], YT + .02, 'Kies', .7)                 # Weg um das Bad, darunter springt das Gelände
        g.poly(ST, [(p[0], YB - .3, p[1]), (q[0], YB - .3, q[1]), (q[0], y, q[1]), (p[0], y, p[1])], n=(-n[0], 0, -n[1]), **k(.8, 1.0))
        g.poly(ST, [(p[0], y, p[1]), (q[0], y, q[1]), (A[i + 1][0], y, A[i + 1][1]), (A[i][0], y, A[i][1])], n=(0, 1, 0), **k(.72))
        g.poly(ST, [(A[i][0], y, A[i][1]), (A[i + 1][0], y, A[i + 1][1]), (A[i + 1][0], YT - .4, A[i + 1][1]), (A[i][0], YT - .4, A[i][1])], n=(n[0], 0, n[1]), **k(.8, 1.0))


def kollision(g):
    R = lambda x0, x1, z0, z1: ecke_z([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    fl = lambda P, *y: g.col.extend([tuple(map(float, (P[i][0], y[i], P[i][1]))) for i in (0, 1, 2, 0, 2, 3)])
    m = 12
    for r0, r1, y0, y1 in ((R_ - .0, RW, YB - .4, YP), (R_ + .05, R_ + .45, YO - .1, YO + .98), (RW, RW + .4, YP, YO), (R_ + .05, RD, YG + .4, YO + .02)):
        A, B = kreis(r0, m + 1), kreis(r1, m + 1)
        for i in range(m):
            g.kol(ecke_z([A[i], A[i + 1], B[i + 1], B[i]]), y0, y1)
    for a in np.linspace(-math.pi / 2, math.pi / 2, 16):
        x, z = CX + (R_ + .36) * math.sin(a), CZ - (R_ + .36) * math.cos(a)
        g.kol(R(x - .22, x + .22, z - .22, z + .22), YP, YG)
    for q in (-1, 1):
        X = lambda u: CX + q * u
        xx = lambda a, b: sorted((X(a), X(b)))
        g.kol(R(*xx(R_, UA), ZF_ - 1.6, ZF_ - .45), YT - .6, YO + .02)
        g.kol(R(*xx(R_, UA), ZF_ - .45, ZF_), YG, YO + .98)
        zi = ZF_ - .38
        for a, b, ya, yb in ((UA, UP_, YO, YO), (UP_, UL0, YO, YZ), (UL0, UL1, YZ, YZ), (UL1, UE, YZ, YS)):
            fl([(X(a), ZH), (X(b), ZH), (X(b), zi), (X(a), zi)], ya, yb, yb, ya)
            for z in (ZF_, zi):
                fl([(X(a), z), (X(b), z), (X(b), z), (X(a), z)], YT - .6, YT - .6, yb + 1.0, ya + 1.0)
            fl([(X(a), zi), (X(b), zi), (X(b), ZF_), (X(a), ZF_)], ya + 1.0, yb + 1.0, yb + 1.0, ya + 1.0)
        g.kol(R(*xx(UP_, TC + TA), ZH - .4, ZH), YT - .6, YO + .98)
        fl([(X(UE), ZH), (X(TC + TA + .2), ZH), (X(TC + TA + .2), ZF_ + .3), (X(UE), ZF_ + .3)], YS, YS, YS, YS)
        fl([(X(TC - TA - .3), ZF_ + .3), (X(TC + TA + .2), ZF_ + .3), (X(TC + TA + .2), ZF_ + 1.0), (X(TC - TA - .3), ZF_ + 1.0)], YS, YS, YT, YT)
        for c in (-3.30, -1.15, 1.15, 3.30):
            g.kol(R(X(TC + c) - .34, X(TC + c) + .34, ZF_ - .76, ZF_ - .08), YS, YK)
        g.kol(R(*xx(TC - TA, TC + TA), ZH, ZF_), YK, YV)
        if q > 0:
            g.kol(R(*xx(TC + TA, TC + TA + 3.6), ZF_ - .55, ZF_ - .1), YT - 1, YT + 1.0)
        else:
            g.kol(R(*xx(TC + TA, 60.2), ZH - 1.05, ZH - .55), YT - 1, YO + .2)
        g.kol(R(*sorted((CX + q * 10.95, CX + q * 11.5)), ZF_, 85.0), YB - .3, YT + .3)
    r, zc = BECKEN_BAD
    a = math.acos((84.5 - zc) / r)
    A, B = [[(CX + v * math.sin(t), zc + v * math.cos(t)) for t in np.linspace(-a, a, 11)] for v in (r, r + .55)]
    for i in range(10):
        g.kol(ecke_z([A[i], A[i + 1], B[i + 1], B[i]]), YB - .3, YT + .3)
    fl([(CX - 10.9, 60.5), (CX + 10.9, 60.5), (CX + 10.9, 91.1), (CX - 10.9, 91.1)], YB, YB, YB, YB)


def bau():
    g = Geo()
    kolonnade(g)
    becken(g)
    for q in (-1, 1):
        eckbau(g, q)
        treppe(g, q)
        tempel(g, q)
    kollision(g)
    return g


def strahler():
    return []
