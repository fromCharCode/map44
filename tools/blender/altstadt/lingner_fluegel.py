"""Lingnerschloss, Seitenflügel: zwei Säulengänge mit achteckigen Pavillons.

Der Westflügel ist offen (hinten Pfeiler über einer Brüstungswand mit roten Feldern), der Ostflügel verglast und nach Norden um
einen Anbau erweitert. Beide liegen spiegelbildlich, deshalb wird alles für x > 0 beschrieben und mit q = 1 oder -1 gesetzt.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from lingnerlib import *
from lingnerlib import _wand
from johanneum import volutenkonsole

INFO = {"file": "lingner_fluegel.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 12.0, "zelle": 26.0, "boden": .2,
        "notes": "Lingnerschloss, Säulengänge und Pavillons: Grundriss LoD2, Höhen aus der Befliegung."}
_an = lambda e, z, f, su=(205, 40): ((e[0] + OX, e[1] + OY, e[2] + OZ), (z[0] + OX, z[1] + OY, z[2] + OZ), f, su)
ANSICHTEN = {
    'foto95': _an((51, .7, 19), (31, 3.6, -4), 62, (170, 38)), 'foto96': _an((-37, .8, 14), (-24, 2.6, -4), 62, (215, 40)), 'foto99': _an((-36.2, .75, 5.5), (-39.6, 3.6, -3), 60, (200, 28)),
    'foto120': _an((56, .8, -8), (40, 3.4, -5), 62, (100, 40)), 'foto115': _an((9, .9, -29), (27, 2.4, -9), 62, (60, 35)), 'west': _an((0, 9, 40), (-27, 3, -4), 40), 'ost': _an((0, 9, 40), (27, 3, -4), 40),
    'gang': _an((-15.6, 1.75, -4.7), (-33, 2.2, -4.9), 66, (215, 35)), 'dach': _an((30, 26, 22), (30, 4, -6), 50), 'dachw': _an((-30, 26, 22), (-30, 4, -6), 50), 'nord': _an((-26, 5, -30), (-28, 3, -5), 55, (20, 40)),
}

PX, PZ, PA, PE = 38.8, -4.85, 3.6, 2.05                             # Pavillon: Mitte, Inkreis, halbe Länge der Hauptseiten
F0, FG, YK, YH = .05, -1.75, 4.75, 5.85                             # Fußboden, Unterkante der Sockel, Säulenoberkante, Oberkante Gebälk
ZV, ZH, ZA, ZB_ = -2.85, -6.75, -9.40, -11.60                       # Vorder- und Rückflucht, Anbau, Anbau Mitte
XP, XE, N = 14.55, 34.95, 8                                         # erster und letzter Pilaster, Achsen
AX = [XP + (XE - XP) * i / N for i in range(N + 1)]
AUS = .34
kr = lambda y: [(0, y), (0, y + .40), (.03, y + .41), (.03, y + .60), (.06, y + .64), (0, y + .66), (0, YH - .36), (.03, YH - .34), (.03, YH - .25), (.10, YH - .24), (.12, YH - .20), (AUS - .02, YH - .17), (AUS - .02, YH - .07), (AUS + .02, YH - .03), (AUS + .02, YH), (0, YH + .02)]


def poly_(g, mat, P, q, hoch=1, **kk):
    g.poly(mat, [(q * x, y, z) for x, y, z in P], n=(0, hoch, 0), **kk)


def eierstab(g, w, s0, s1, d):
    zahnreihe(g, w, s0, s1, YH - .335, YH - .25, d + .02, d + .095, .11)


def gebaelkzug(g, q, P, alt=.38):
    """Gebälk entlang eines Zugs (für q = 1 von links nach rechts gesehen beschrieben)"""
    P = P if q > 0 else [(-x, z) for x, z in P[::-1]]
    g.sweep(ST, P, kr(YK), smooth=False, caps=True, **k(alt))
    for a, b in zip(P, P[1:]):
        w = Wand([a, b])
        eierstab(g, w, 0, w.L, 0)


def pfeiler(g, w, s, br, d0, d1, y0, y1, fuss=True, alt=.38, seiten='flr', kopf=True):
    g.box(w, s - br / 2, s + br / 2, y0, y1, d0, d1, faces=seiten, **k(alt))
    zug = [(s - br / 2, d0), (s - br / 2, d1), (s + br / 2, d1), (s + br / 2, d0)]
    if d0 < -.5:                                                        # frei stehend: auch die Rückseite ist aus dem Gang zu sehen
        r = Wand([w.xz(s + br / 2, d0), w.xz(s - br / 2, d0)])
        g.rect(r, 0, br, y0, y1, 0, ST, **k(alt))
    if fuss:
        g.sweep(ST, zug, [(.07, y0), (.07, y0 + .13), (.03, y0 + .17), (.05, y0 + .24), (0, y0 + .30)], w=w, smooth=False, **k(alt + .2))
    if kopf:
        g.sweep(ST, zug, [(0, y1 - .30), (.02, y1 - .29), (.02, y1 - .24), (0, y1 - .23), (0, y1 - .15), (.05, y1 - .09), (.07, y1 - .08), (.07, y1)], w=w, smooth=False, **k(alt + .12))


# ---------- Säulengang
def gang(g, q):
    offen = q < 0
    wv = _wand(q, (12.80, ZV), (XE + .25, ZV))                         # Vorderflucht, Normale zur Elbe
    S = lambda x: (x - 12.80) if q > 0 else wv.L - (x - 12.80)
    lr = lambda a, b: tuple(sorted((S(a), S(b))))
    # Quaderstreifen am Haus, Pilaster an beiden Enden, sieben freie Säulen
    a, b = lr(12.80, XP - .30)
    g.rect(wv, a, b, F0, YK, 0, NU, **k(.45, 1.0))
    r = Wand([wv.xz(b, -.54), wv.xz(a, -.54)])                         # Innenseite des Quaderstreifens
    g.rect(r, 0, r.L, F0, YK, 0, NU, **k(.45, 1.0))
    pfeiler(g, wv, S(XP), .60, -.62, .06, F0, YK, seiten='flr')
    pfeiler(g, wv, S(XE), .46, -.62, .06, F0, YK, seiten='flr')
    for x in AX[1:-1]:
        wandsaeule(g, wv, S(x), -.27, .27, F0, YK)
    gebaelkzug(g, q, [(12.80, ZV), (XE + .26, ZV)])
    # Rückseite des Gebälks und Untersicht
    wi = _wand(-q, (XE + .26, ZV - .54), (12.80, ZV - .54)) if False else _wand(q, (XE + .26, ZV - .54), (12.80, ZV - .54))
    g.rect(wi, 0, wi.L, YK, YH - .30, 0, ST, **k(.4))
    poly_(g, ST, [(12.8, YK, ZV), (XE + .26, YK, ZV), (XE + .26, YK, ZV - .54), (12.8, YK, ZV - .54)], q, -1, **k(.45))
    # Sockelmauer zur Elbe mit Deckplatte
    x0, x1 = (AX[4] + .10, AX[5] - .10) if offen else (99, 99)         # im Westen unterbricht die Freitreppe den Sockel
    for a, b in ([(12.8, x0), (x1, XE + .26)] if offen else [(12.8, XE + .26)]):
        a, b = lr(a, b)
        g.panel(wv, a, b, FG, F0 - .16, [], d=.34, mat=ST, **k(.62, 1.0))
        g.sweep(ST, [(a, .34), (b, .34)], [(0, F0 - .18), (.05, F0 - .15), (.05, F0), (-.60, F0 + .004)], w=wv, caps=True, smooth=False, **k(.66))
    if offen:
        treppe(g, q, x0, x1, ZV + .34, 1, 6)
    # Fußboden
    hi = ZH if offen else ZV - 1.0
    poly_(g, 'Platten', [(12.8, F0 + .002, ZV), (XE + .3, F0 + .002, ZV), (XE + .3, F0 + .002, hi), (12.8, F0 + .002, hi)], q, 1, **k(.45, 1.0))
    if offen:
        rueck_offen(g, q)
        decke(g, q)
    else:
        glaswand(g, q)
        anbau(g, q)
        poly_(g, ST, [(12.8, YK + .01, ZV - .50), (XE + .26, YK + .01, ZV - .50), (XE + .26, YK + .01, ZV - 1.06), (12.8, YK + .01, ZV - 1.06)], q, -1, **k(.45))      # Decke zwischen Gebälk und Glaswand
    dach_(g, q, offen)


def rueck_offen(g, q):
    """Rückseite des Westflügels: Pfeiler über einer Brüstungswand, zum Gang und nach außen mit roten Feldern"""
    zi = ZH + .45
    wi = _wand(q, (12.80, zi), (XE + .25, zi))                          # Innenseite, blickt zur Elbe
    wa = _wand(q, (XE + .25, ZH), (12.80, ZH))                          # Außenseite nach Norden
    H = 2.05
    for w, inn in ((wi, True), (wa, False)):
        S = (lambda x, w=w: x - 12.80 if (q > 0) == inn else w.L - (x - 12.80)) if inn else (lambda x, w=w: w.L - (x - 12.80) if q > 0 else x - 12.80)
        y0 = F0 if inn else FG
        g.rect(w, 0, w.L, y0, H - .14, 0 if inn else -.06, 'PutzCreme', **k(.38))
        g.sweep(ST, [(0, 0), (w.L, 0)], [(-.03 if not inn else 0, H - .16), (.05, H - .13), (.05, H), (-.24, H + .01)], w=w, caps=True, smooth=False, **k(.5))
        if not inn:
            g.sweep(ST, [(0, 0), (w.L, 0)], [(.05, FG), (.05, F0 - .1), (0, F0 - .04), (-.06, F0)], w=w, caps=True, smooth=False, **k(.65))
        for x in AX:
            pfeiler(g, w, S(x), .50, -.24, .05, F0, YK, alt=.4)
        for a, b in zip(AX, AX[1:]):
            for f in (.28, .72):
                x = S(a + (b - a) * f)
                y0_, y1_ = .42, 1.72
                if not lmlib.FLACH:
                    P = [(x - .30, y0_), (x - .30, y1_), (x + .30, y1_), (x + .30, y0_)]
                    e = 0 if inn else -.06
                    g.sweep(ST, P, [(.05, e + .001), (.05, e + .02), (0, e + .02), (0, e + .004)], w=w, plane='v', closed=True, **k(.4))
                g.rect(w, x - .30, x + .30, y0_, y1_, (0 if inn else -.06) + (.03 if lmlib.FLACH else .005), 'PutzRotFeld', **k(.35))
    gebaelkzug(g, q, [(XE + .26, ZH), (12.80, ZH)])
    wj = _wand(q, (12.80, ZH + .5), (XE + .26, ZH + .5))
    g.rect(wj, 0, wj.L, YK, YH - .30, 0, ST, **k(.4))
    poly_(g, ST, [(12.8, YK, ZH), (XE + .26, YK, ZH), (XE + .26, YK, ZH + .5), (12.8, YK, ZH + .5)], q, -1, **k(.45))


def decke(g, q):
    """Balkendecke mit Kassetten, in jeder zweiten Achse eine Laterne"""
    y = YH - .32
    poly_(g, 'PutzCreme', [(12.8, y, ZV - .5), (XE + .3, y, ZV - .5), (XE + .3, y, ZH + .45), (12.8, y, ZH + .45)], q, -1, **k(.35))
    if lmlib.GROB:
        return
    for x in AX:
        w = _wand(q, (x - .14, ZV - .54), (x + .14, ZV - .54))
        g.box(w, 0, .28, y - .30, y, ZH - ZV + 1.04, 0, faces='lrb', **k(.4))
    vor, g.grp = g.grp, 'nah'
    for i, (a, b) in enumerate(zip(AX, AX[1:])):
        x = q * (a + b) / 2
        for z in (-4.1, -5.5):
            w = Wand([(x - 1.0, z + .06), (x + 1.0, z + .06)])
            g.box(w, 0, 2.0, y - .16, y, -.12, 0, faces='flrb', **k(.4))
            r = Wand([(x + 1.0, z - .06), (x - 1.0, z - .06)])
            g.rect(r, 0, 2.0, y - .16, y, 0, ST, **k(.4))
        if i % 2 == 1:
            g.tube('Eisen', [(x, y, -4.8), (x, y - .55, -4.8)], .008, 4, **k(0))
            g.lathe('Eisen', (x, -4.8), [(.03, y - .52), (.13, y - .60), (.13, y - .63)], 6, **k(0))
            g.lathe('Milchglas', (x, -4.8), [(.11, y - .63), (.10, y - 1.0)], 6, **k(0))
            g.lathe('Eisen', (x, -4.8), [(.115, y - 1.0), (.115, y - 1.03), (0, y - 1.04)], 6, **k(0))
    g.grp = vor


def glaswand(g, q):
    """Glasfront des Ostflügels hinter den Säulen: dunkelgraue Metallrahmen, je Achse zwei Flügel"""
    z = ZV - .95
    w = _wand(q, (12.80, z), (XE + .3, z))
    g.rect(w, 0, w.L, F0, YK + .02, 0, 'GlasHaus', age=0, ash=0)
    g.rect(w, 0, w.L, YK - .02, YH - .3, .01, ST, **k(.4))
    poly_(g, 'PutzCreme', [(12.8, YK + .03, z), (XE + .3, YK + .03, z), (XE + .3, YK + .03, ZV - .5), (12.8, YK + .03, ZV - .5)], q, -1, **k(.3))
    if lmlib.FLACH:
        return
    RM = 'RahmenGrau'
    for y in (F0, 3.55, YK - .10):
        g.box(w, 0, w.L, y, y + .09, 0, .07, RM, faces='ftb', **k(0))
    for i, x in enumerate(AX):
        s = x - 12.8 if q > 0 else w.L - (x - 12.8)
        g.box(w, max(0, s - .10), min(w.L, s + .10), F0, YK, 0, .10, RM, faces='flr', **k(0))
        if i < N and not lmlib.GROB:
            for f in (.36, .64) if i % 2 else (.5,):
                c = s + q * f * (AX[1] - AX[0])
                g.box(w, c - .035, c + .035, F0, YK, 0, .07, RM, faces='flr', **k(0))


def anbau(g, q):
    """Nordseite des Ostflügels: Pilaster über einem Kellersockel, dazwischen Brüstungsfelder und Fensterbänder, drei Achsen vorgezogen"""
    XA, XB = 21.4, 28.5
    P = [(XE + .85, ZH - .70), (XE + .85, ZA), (XB, ZA), (XB, ZB_), (XA, ZB_), (XA, ZA), (12.80, ZA)]
    P = P if q > 0 else [(-x, z) for x, z in P[::-1]]
    BR_ = 2.25                                                          # Oberkante der Brüstung
    for a, b in zip(P, P[1:]):
        w = Wand([a, b])
        L = w.L
        haus_ = 0.0
        if abs(a[0] - b[0]) < .01 and abs(a[0]) > 35:                   # kurze Stirnwand bis an den Pavillon
            st = []
        elif L < 3:                                                     # Flanken des Vorsprungs: ein schmales Fenster
            st = [.22, L - .22]
        elif L < 7.05 and min(abs(a[0]), abs(b[0])) > 28:               # zwischen Vorsprung und Pavillon zwei Achsen
            st = [.25, L / 2 - .1, L - .7]
        elif L < 7.2:
            st = [.25, .25 + (L - .5) / 3, .25 + (L - .5) * 2 / 3, L - .25]
        else:                                                           # am Haus drei Achsen und ein Quaderstreifen
            haus_ = 1.5
            st = [.25 + (L - .5 - haus_) * i / 3 for i in range(4)]
        ops, br, kel = [], [], []
        for s, t in zip(st, st[1:]):
            m, b_ = (s + t) / 2, t - s - .52
            if b_ > .3:
                ops.append(Op(m, b_, BR_, YK - .02))
                br.append((m, b_))
                if L > 3:
                    kel.append(Op(m, .85, -1.0, -.45))
        for o in ops:
            g.fenster(w, o, .22, d=0, frame=None, cols=1, rows=1, rahmen=.11, glas='GlasHaus', holz='RahmenGrau', age=.35, ash=0)
            if o.w > 1.2 and not lmlib.FLACH:
                for v in (-1, 1):
                    c = o.c + v * (o.w / 2 - .28)
                    g.box(w, c - .04, c + .04, BR_, YK, -.20, -.14, 'RahmenGrau', faces='flr', **k(0))
        q0 = L - haus_ if haus_ else L
        g.panel(w, 0, q0, F0, YK, ops, mat=ST, **k(.34))
        if haus_:
            g.panel(w, q0, L, F0, YK, [], mat=NU, **k(.42, 1.0))
        g.panel(w, -.08, L + .08, FG - .2, F0 - .12, [o for o in kel], d=.12, mat=ST, **k(.5, 1.0))
        g.box(w, -.08, L + .08, FG - .2, F0 - .12, -.05, .12, ST, faces='lr', **k(.5, 1.0))
        for o in kel:
            g.fenster(w, o, .25, d=.12, frame=None, glas='Kuebel', holz=None, age=.5, ash=0)
            if not lmlib.GROB:
                vor, g.grp = g.grp, 'nah'
                for i in range(-3, 4):
                    c = o.c + i * .14
                    g.tube('Eisen', [raum(w, max(o.a, c - .24), max(-1.0, -.725 - .24), .10), raum(w, min(o.b, c + .24), -.725 + .24, .10)], .008, 3, **k(0))
                    g.tube('Eisen', [raum(w, max(o.a, c - .24), -.725 + .24, .10), raum(w, min(o.b, c + .24), max(-1.0, -.725 - .24), .10)], .008, 3, **k(0))
                g.grp = vor
        for s in st:
            pfeiler(g, w, s, .46, 0, .07, F0, YK, alt=.36)
        for m, b_ in br:
            g.sweep(ST, [(m - b_ / 2, 0), (m + b_ / 2, 0)], [(0, BR_ - .10), (.05, BR_ - .07), (.05, BR_), (-.05, BR_ + .01)], w=w, caps=True, smooth=False, **k(.42))
            n = 2 if b_ > 1.2 else 1
            for i in range(n):
                rahmenfeld(g, w, m - b_ / 2 + b_ * (i + .5) / n, 1.22, b_ / n * .74, 1.35, 0, alt=.42)
    g.sweep(ST, P, [(.12, F0 - .14), (.17, F0 - .11), (.17, F0 - .02), (0, F0 + .02)], smooth=False, caps=True, **k(.7))
    g.sweep(ST, P, kr(YK), smooth=False, caps=True, **k(.36))
    for a, b in zip(P, P[1:]):
        w = Wand([a, b])
        eierstab(g, w, 0, w.L, 0)


def dach_(g, q, offen):
    """flach geneigtes Zinkdach mit Rinne und Schneefang"""
    e = AUS
    yt, yf = YH + .03, 6.48
    zf = -4.80 if offen else -5.6
    zh = ZH - e if offen else ZA - e
    yh = yt
    x0, x1 = 12.80, PX - 1.9
    g.dach('ZinkDach', [(q * x0, yt, ZV + e), (q * x1, yt, ZV + e), (q * x1, yf, zf), (q * x0, yf, zf)], **k(.38))
    if not offen:
        x1 = XE + .85 + e
        g.poly('ZinkDach', [(q * x1, yh - .05, zh), (q * x1, yh, zh), (q * x1, yf, zf), (q * x1, yh - .05, zf)], n=(q, 0, 0), **k(.4))      # Stirn der Dachfläche neben dem Pavillon
    g.dach('ZinkDach', [(q * x0, yh, zh), (q * x1, yh, zh), (q * x1, yf, zf), (q * x0, yf, zf)], **k(.38))
    if not offen:                                                       # Vorsprung: Pultdach in gleicher Neigung
        a, b = 21.4 - e, 28.5 + e
        z1 = ZB_ - e
        g.dach('ZinkDach', [(q * a, yt, z1), (q * b, yt, z1), (q * b, yt + .20, ZA + .9), (q * a, yt + .20, ZA + .9)], **k(.38))
        for x in (a, b):
            w = Wand([(q * x, ZA + .9), (q * x, z1)]) if (q * x > q * 25) == True and q > 0 else Wand([(q * x, z1), (q * x, ZA + .9)])
            for ww in (w, Wand([tuple(w.p[1]), tuple(w.p[0])])):
                g.poly('ZinkDach', [(q * x, yt - .02, z1), (q * x, yt - .02, ZA + .9), (q * x, yt + .20, ZA + .9)], n=(ww.n[0][0], 0, ww.n[0][1]), **k(.4))
    if not lmlib.GROB:
        for z in (ZV + e - .55,):
            y = yt + (yf - yt) * (ZV + e - z) / (ZV + e - zf)
            g.tube('Edelstahl', [(q * x0, y + .10, z), (q * (XE), y + .10, z)], .016, 5, **k(0))
            n = 24
            for i in range(n):
                x = x0 + .4 + (XE - x0 - .8) * i / (n - 1)
                g.tube('Edelstahl', [(q * x, y - .02, z), (q * x, y + .12, z)], .010, 4, **k(0))


def treppe(g, q, x0, x1, z0, r, n, y1=F0, y0=-1.02, wangen_=True, ausl=.33):
    """Freitreppe von der Flucht z0 nach außen (r = 1 zur Elbe, -1 nach Norden)"""
    h = (y1 - y0) / n
    a, b = ((x0, z0), (x1, z0)) if r > 0 else ((x1, z0), (x0, z0))
    w = _wand(q, a, b)
    for i in range(n):
        g.box(w, 0, w.L, y0 - .4, y1 - h * i, ausl * (i - 1) if i else -.62, ausl * i, faces='ft', **k(.60))
    T = ausl * (n - 1) + .30
    for s0, s1 in ((-.44, 0), (w.L, w.L + .44)):
        for ww, s, rechts in ((w, s0, False), (w, s1, True)):
            V = [raum(w, s, y0 - .4, 0), raum(w, s, y0 - .4, T), raum(w, s, y0 + .42, T), raum(w, s, y1 + .10, .30), raum(w, s, y1 + .10, 0)]
            t = w.t[0] * (1 if rechts else -1)
            g.poly(ST, V, n=(t[0], 0, t[1]), **k(.55))
        g.sweep(ST, [(s0, 0), (s1, 0)], [(T, y0 - .4), (T, y0 + .30), (T + .05, y0 + .32), (T + .05, y0 + .42), (.32, y1 + .12), (0, y1 + .12)], w=w, caps=True, smooth=False, **k(.55))


# ---------- Pavillon
def umriss(a=PA, e=PE):
    """Achteck mit langen Hauptseiten; Lauf mit Außenseite zur Normalen, erste Seite zur Elbe"""
    return [(-e, a), (e, a), (a, e), (a, -e), (e, -a), (-e, -a), (-a, -e), (-a, e)]


def pavillon(g, q):
    cx = q * PX
    offen = q < 0
    P = [(cx + x, PZ + z) for x, z in umriss()]
    yb = -.78 if offen else F0                                          # der Westpavillon liegt zu ebener Erde
    R, K_ = 1.25, 2.65
    for i, w in enumerate(seiten(P)):
        n = w.n[0]
        haupt = w.L > 3
        innen = haupt and n[0] * q < -.9                                # Übergang zum Säulengang
        aussen = haupt and n[0] * q > .9
        if haupt:
            o = Op(w.L / 2, 2 * R, F0 if (innen or not offen) else yb, K_, 'arch')
            if offen or innen:
                g.fenster(w, o, .45, frame=None, glas=None, age=.42, ash=0)
            else:
                g.fenster(w, o, .45, frame=None, cols=3, rows=1, rahmen=.08, bar=.07, glas='GlasHaus', holz='RahmenGrau', age=.4, ash=0)
                if not lmlib.FLACH:
                    g.box(w, o.a, o.b, K_ + .02, K_ + .14, -.43, -.34, 'RahmenGrau', faces='ftb', **k(0))
            g.panel(w, 0, w.L, F0 - .02, YK, [Op(o.c, o.w, o.y0 if o.y0 > F0 - .02 else F0 - .1, o.y1, 'arch')], mat=ST, **k(.36))
            if not innen:
                bogenring_(g, w, o, br=.32, schluss=False)
                volutenkonsole(g, w, o.c, o.top - .02, YK - .02, .28, .26, d=.05, mat=ST, k=k(.5))
                if not lmlib.GROB:
                    for e in (-1, 1):
                        g.scheibe(w, o.c + e * 1.36, YK - .52, [(.21, 0), (.21, .04), (.17, .07), (.12, .035), (.07, .07), (0, .09)], 14, **k(.5))
                for s in (.24, w.L - .24):
                    pfeiler(g, w, s, .48, 0, .07, F0, YK)
                portikus(g, w, q, offen, aussen)
        else:
            g.rect(w, 0, w.L, F0, YK, 0, ST, **k(.36))
            for y0, y1 in ((.42, 2.42), (2.86, 4.22)):
                b = 1.34 if not lmlib.FLACH else 1.5
                c = w.L / 2
                Q = [(c - b / 2, y0), (c - b / 2, y1), (c + b / 2, y1), (c + b / 2, y0)]
                if not lmlib.FLACH:
                    g.sweep(ST, Q, [(.14, 0), (.14, .05), (.10, .07), (.05, .03), (0, .03), (0, .006)], w=w, plane='v', closed=True, **k(.42))
                g.rect(w, c - b / 2, c + b / 2, y0, y1, .008 if not lmlib.FLACH else .03, 'PutzLingner', **k(.45))
        # Sockel
        ops = [Op(w.L / 2, 2 * R, yb - .1, F0 + .3)] if offen and haupt and not innen else []
        if not innen:
            fr = [0] + [v for o in ops for v in (o.a, o.b)] + [w.L]
            for a, b in zip(fr[::2], fr[1::2]):
                g.rect(w, a, b, FG, F0 - .14, .12, ST, **k(.68, 1.0))
                for s, r in ((a, 'r'), (b, 'l')):
                    if 0 < s < w.L:
                        wangen(g, w, s, s + .001, FG, F0, -.45, .12, ST, 'l' if r == 'r' else 'r', **k(.6))
                g.sweep(ST, [(a, 0), (b, 0)], [(.12, F0 - .14), (.17, F0 - .11), (.17, F0 - .03), (0, F0 + .01)], w=w, smooth=False, caps=True, **k(.75))
    # Gebälk über den Schrägseiten und Flanken, Portiken haben ihr eigenes
    g.sweep(ST, P, kr(YK), closed=True, smooth=False, **k(.36))
    for w in seiten(P):
        if w.L < 3:
            eierstab(g, w, 0, w.L, 0)
    innenraum(g, q, cx, offen, yb)
    kuppel(g, q, cx)


def portikus(g, w, q, offen, aussen):
    """zwei kannelierte Säulen auf Sockelblöcken vor dem Bogen, Gebälk und Giebel mit Palmetten"""
    D = 1.35
    c = w.L / 2
    for v in (-1, 1):
        s = c + v * 1.95
        g.box(w, s - .46, s + .46, FG, F0 - .14, .0, D + .46, faces='flr', **k(.62))
        g.sweep(ST, [(s - .46, 0), (s - .46, D + .46), (s + .46, D + .46), (s + .46, 0)], [(.05, FG), (.05, FG + .85), (0, FG + .90)], w=w, smooth=False, **k(.72))
        g.sweep(ST, [(s - .46, 0), (s - .46, D + .46), (s + .46, D + .46), (s + .46, 0)], [(0, F0 - .16), (.05, F0 - .13), (.05, F0 - .02), (-.3, F0)], w=w, smooth=False, **k(.75))
        g.box(w, s - .46, s + .46, F0 - .02, F0, 0, D + .46, faces='t', **k(.7))
        wandsaeule(g, w, s, D, .30, F0, YK, n=22)
    B_ = 2 * 1.95 + .52
    giebel(g, w, c, B_, YK, aus=AUS, h=.92, d=D + .26, tief=0.0, alt=.36, akro=1.45, hoch=YH - YK - .87)
    # Untersicht und Rückseite des Architravs
    a, b = c - B_ / 2, c + B_ / 2
    poly = lambda s0, s1, d0, d1, y, h: g.poly(ST, [raum(w, s0, y, d0), raum(w, s1, y, d0), raum(w, s1, y, d1), raum(w, s0, y, d1)], n=(0, h, 0), **k(.4))
    poly(a, b, 0, D + .26, YK + .30, -1)
    for s0, s1, d0, d1 in ((a, b, D - .26, D + .26), (a, a + .52, 0, D - .26), (b - .52, b, 0, D - .26)):
        poly(s0, s1, d0, d1, YK, -1)
    r = Wand([w.xz(b - .52, D - .26), w.xz(a + .52, D - .26)])
    g.rect(r, 0, r.L, YK, YK + .31, 0, ST, **k(.4))
    for s, t in ((a + .52, 1), (b - .52, -1)):
        u = Wand([w.xz(s, D - .26), w.xz(s, 0)]) if t > 0 else Wand([w.xz(s, 0), w.xz(s, D - .26)])
        g.rect(u, 0, u.L, YK, YK + .31, 0, ST, **k(.4))
    # Boden zwischen den Sockelblöcken oder Freitreppe
    nz = w.n[0][1]
    if not offen:
        g.box(w, c - 1.49, c + 1.49, FG, F0, 0, D + .46 if not aussen else .16, faces='ft', **k(.6))
        if not aussen:
            y0 = -1.0
            for i in range(1, 6):
                g.box(w, c - 1.49, c + 1.49, y0 - .5, F0 - .175 * i, D + .46 + .34 * (i - 1), D + .46 + .34 * i, faces='ft', **k(.6))
            T = D + .46 + .34 * 5 + .2
            for v in (-1, 1):
                s0, s1 = sorted((c + v * 1.49, c + v * 1.93))
                for s, m in ((s0, -1), (s1, 1)):
                    t = w.t[0] * m
                    g.poly(ST, [raum(w, s, FG, D + .3), raum(w, s, FG, T), raum(w, s, y0 + .42, T), raum(w, s, F0 + .12, D + .75), raum(w, s, F0 + .12, D + .3)], n=(t[0], 0, t[1]), **k(.5))
                g.sweep(ST, [(s0, 0), (s1, 0)], [(T, FG), (T, y0 + .28), (T + .05, y0 + .31), (T + .05, y0 + .42), (D + .78, F0 + .14), (D + .3, F0 + .14)], w=w, caps=True, smooth=False, **k(.55))
                if not lmlib.GROB:
                    s = (s0 + s1) / 2
                    g.tube('EisenHell', [raum(w, s, F0 + .1, D + .5), raum(w, s, F0 + 1.0, D + .5), raum(w, s, y0 + 1.25, T - .1), raum(w, s, y0 + .35, T - .1)], .022, 6, **k(0))


def innenraum(g, q, cx, offen, yb):
    """Innenseite der Wände mit Bogenöffnungen, Boden, flache Kuppeldecke"""
    I = [(cx + x, PZ + z) for x, z in umriss(PA - .45, PE - .19)]
    for w0 in seiten(I):
        w = Wand([tuple(w0.p[1]), tuple(w0.p[0])])
        o = []
        if w.L > 3:
            inn = w.n[0][0] * q > .9                                     # Öffnung zum Säulengang
            o = [Op(w.L / 2, 2.5, F0 if (inn or not offen) else yb - .1, 2.65, 'arch')]
        g.panel(w, 0, w.L, yb, 5.0, [Op(p.c, p.w, p.y0 if p.y0 > yb + .1 else yb - .1, p.y1, 'arch') for p in o], mat='PutzCreme', **k(.45))
        if not o and not lmlib.GROB:
            g.rect(w, w.L / 2 - .55, w.L / 2 + .55, yb + .5, 3.0, .012, 'PutzLingner', **k(.3))
    E = [(cx + x, PZ + z) for x, z in umriss(PA - .02, PE)]
    g.poly('Platten', [(x, yb + .003, z) for x, z in E], n=(0, 1, 0), **k(.5, 1.0))
    ring = [(cx + x, PZ + z) for x, z in umriss(1.0, .5)]
    for (a, b), (c, d) in zip(zip(I, I[1:] + I[:1]), zip(ring, ring[1:] + ring[:1])):
        V = [(a[0], 5.0, a[1]), (b[0], 5.0, b[1]), (d[0], 6.6, d[1]), (c[0], 6.6, c[1])]
        m = np.array([cx - (a[0] + b[0]) / 2, -2.0, PZ - (a[1] + b[1]) / 2])
        g.poly('PutzCreme', V, n=tuple(m / np.linalg.norm(m)), **k(.55))
    g.poly('PutzCreme', [(x, 6.6, z) for x, z in ring], n=(0, -1, 0), **k(.6))
    if offen:                                                           # Stufen vom Säulengang hinunter
        w = _wand(q, (PX - PA + .02, PZ - 1.25), (PX - PA + .02, PZ + 1.25))
        w = w if w.n[0][0] * q > 0 else Wand([tuple(w.p[1]), tuple(w.p[0])])
        for i in range(5):
            g.box(w, 0, w.L, yb - .1, F0 - .19 * i, .45 + .30 * (i - 1) if i else -.05, .45 + .30 * i, faces='ftlr', **k(.6))


def kuppel(g, q, cx):
    """zurückgesetzte Attika, Zinkzeltdach mit Palmettenring und steilerer Spitze"""
    A = [(cx + x, PZ + z) for x, z in umriss(PA - .18, PE - .08)]
    YT = 7.22
    g.poly('ZinkDach', [(cx + x, YH + .03, PZ + z) for x, z in umriss(PA + .3, PE + .12)], n=(0, 1, 0), **k(.4))
    g.sweep(ST, A, [(.06, YH), (.06, YH + .18), (0, YH + .22), (0, YT - .24), (.05, YT - .20), (.07, YT - .10), (.16, YT - .06), (.16, YT), (0, YT + .01)], closed=True, smooth=False, **k(.42))
    E = gehrung(A, .20)
    r = 1.42
    Y1, Y2 = 8.55, 9.25
    Q = okt(cx, PZ, r)
    # Eckpunkte von Dachfuß und Ring laufen gleich um
    for (a, b), (c, d) in zip(zip(E, E[1:] + E[:1]), zip(Q, Q[1:] + Q[:1])):
        g.dach('ZinkDach', [(a[0], YT, a[1]), (b[0], YT, b[1]), (d[0], Y1, d[1]), (c[0], Y1, c[1])], **k(.35))
        g.dach('ZinkDach', [(c[0], Y1 + .06, c[1]), (d[0], Y1 + .06, d[1]), (cx, Y2, PZ)], **k(.35))
        g.tube('ZinkDach', [(a[0], YT + .03, a[1]), (c[0], Y1 + .03, c[1])], .035, 4, **k(.3))
    for w in seiten(E):
        g.box(w, 0, w.L, YT - .10, YT + .015, -.08, .0, 'ZinkDach', faces='ftb', **k(.4))
    for w in seiten(okt(cx, PZ, r + .04)):
        g.box(w, -.02, w.L + .02, Y1 - .06, Y1 + .10, -.12, .02, 'Patina', faces='ftb', **k(.5))
        if lmlib.GROB:
            g.box(w, 0, w.L, Y1 + .10, Y1 + .22, -.08, 0, 'Patina', faces='ft', **k(.5))
        else:
            for i in range(5):
                g.fig('li_palmette', *raum(w, w.L * (i + .5) / 5, Y1 + .08, -.03), w.yaw(w.L / 2), .23, 'Patina')
    g.lathe('Patina', (cx, PZ), [(.24, Y2 - .16), (.26, Y2 + .02), (.10, Y2 + .10), (.07, Y2 + .30), (.15, Y2 + .42), (.05, Y2 + .54), (.045, Y2 + .80), (.09, Y2 + .88), (.03, Y2 + .96), (.02, Y2 + 1.25), (0, Y2 + 1.35)], 8, **k(.5))


def kollision(g):
    def P(q, X):
        X = [(q * x, z) for x, z in X]
        return X if flaeche2(X) < 0 else X[::-1]
    for q in (-1, 1):
        zh = ZH if q < 0 else ZA
        g.boden(P(q, [(12.8, ZV + .3), (XE + .3, ZV + .3), (XE + .3, zh), (12.8, zh)]), F0)
        g.kol(P(q, [(12.8, ZV + .3), (XE + .3, ZV + .3), (XE + .3, zh), (12.8, zh)]), YK, 6.3)
        for x in [XP] + AX[1:-1] + [XE]:
            g.kol(P(q, [(x - .27, ZV), (x + .27, ZV), (x + .27, ZV - .54), (x - .27, ZV - .54)]), F0, YK)
        U = [(PX + x, PZ + z) for x, z in umriss()]
        g.kol(P(q, U), YK, 8.2)
        for a, b in zip(U, U[1:] + U[:1]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            n = (t[1] * .45, -t[0] * .45)
            for s0, s1 in (((0, L),) if L < 3 else ((0, L / 2 - 1.25), (L / 2 + 1.25, L))):
                p, r = (a[0] + t[0] * s0, a[1] + t[1] * s0), (a[0] + t[0] * s1, a[1] + t[1] * s1)
                g.kol(P(q, [p, r, (r[0] + n[0], r[1] + n[1]), (p[0] + n[0], p[1] + n[1])]), FG, YK)
        for sx, sz in ((0, 1), (0, -1), (1, 0)):
            for v in (-1, 1):
                c = (PX + sx * (PA + 1.35) + (v * 1.95 if not sx else 0), PZ + sz * (PA + 1.35) + (v * 1.95 if sx else 0))
                g.kol(P(q, [(c[0] - .45, c[1] - .45), (c[0] + .45, c[1] - .45), (c[0] + .45, c[1] + .45), (c[0] - .45, c[1] + .45)]), FG, YK)
    w = P(-1, [(12.8, ZH), (XE + .3, ZH), (XE + .3, ZH + .45), (12.8, ZH + .45)])
    g.kol(w, FG, 2.05)
    # Glasfront und Anbau im Osten, Freitreppen als Rampen
    g.kol(P(1, [(12.8, ZV - .95), (XE + .3, ZV - .95), (XE + .3, ZA), (28.5, ZA), (28.5, ZB_), (21.4, ZB_), (21.4, ZA), (12.8, ZA)]), FG, YK)
    x0, x1 = AX[4], AX[5]
    rampe(g, [(-x1, F0, ZV + .3), (-x0, F0, ZV + .3), (-x0, -1.0, ZV + 2.3), (-x1, -1.0, ZV + 2.3)])
    for sz in (1, -1):
        z0, z1 = PZ + sz * PA, PZ + sz * (PA + 1.81)
        z2 = PZ + sz * (PA + 3.6)
        rampe(g, [(PX - 1.5, F0, z0), (PX + 1.5, F0, z0), (PX + 1.5, F0, z1), (PX - 1.5, F0, z1)])
        rampe(g, [(PX - 1.5, F0, z1), (PX + 1.5, F0, z1), (PX + 1.5, -1.0, z2), (PX - 1.5, -1.0, z2)])


def rampe(g, V):
    """befahrbare schräge Fläche, nach oben gewandt"""
    a, b, c, d = (tuple(map(float, p)) for p in V)
    n = np.cross(np.subtract(b, a), np.subtract(c, a))
    g.col += [a, b, c, a, c, d] if n[1] > 0 else [a, c, b, a, d, c]


def bau():
    g = Geo()
    for q in (-1, 1):
        gang(g, q)
        pavillon(g, q)
    kollision(g)
    return g


def strahler():
    """Laternen im offenen Westflügel, Licht hinter der Glasfront und in den Pavillons"""
    L = [((-(AX[i] + AX[i + 1]) / 2, 4.2, -4.8), 22) for i in (1, 3, 5, 7)]
    return L + [((-PX, 4.3, PZ), 30), ((PX, 4.3, PZ), 45)]
