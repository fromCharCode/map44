"""Lingnerschloss, Terrassen zur Elbe: Schlossterrasse mit Mitteltreppe, Gartenmauer, Altan mit drei Bögen, doppelläufige Treppe,
untere Terrasse über dem Weinberg.

Lage der Mauern und Treppen nach der Karte (0,2 m), Höhen aus der Befliegung, Gliederung nach Fotos vom Elbweg und dem Luftbild 2024.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import schirm, tisch
from lingnerlib import *
from lingnerlib import _wand

INFO = {"file": "lingner_terrasse.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 12.0, "zelle": 24.0, "boden": .1,
        "notes": "Lingnerschloss, Terrassen und Treppen: Lage nach Karte und Luftbild, Höhen aus der Befliegung."}
_an = lambda e, z, f, su=(205, 40): ((e[0] + OX, e[1] + OY, e[2] + OZ), (z[0] + OX, z[1] + OY, z[2] + OZ), f, su)
ANSICHTEN = {
    'foto104': _an((0, -14, 90), (0, -2.5, 18), 34), 'foto117': _an((0, 22, 62), (0, -2.5, 10), 46), 'altan': _an((-9, -4.4, 31), (1, -3.6, 18), 62), 'treppe': _an((20, 3, 30), (10, -3.2, 17), 50),
    'garten': _an((-14, .6, 14), (2, -.6, 7), 66), 'seite': _an((-14.5, 1.7, 8.5), (-8, .9, 2), 60), 'unten': _an((9.5, -4.5, 22), (-2, -4.8, 19), 66), 'ost': _an((44, 6, 34), (24, -1.0, 8), 52), 'west': _an((-48, 3, 32), (-22, -2.6, 18), 52),
}
GA, UT, UP, FU = -1.0, -6.15, -7.35, -8.6                           # Garten, untere Terrasse, Weinbergweg davor, Unterkante der Mauern
ZR, ZM, ZT = 16.5, 18.9, 19.6                                       # Rückwand der Treppen, Gartenmauer, Front des Altans
XT, XP_, XQ, XU = 17.2, 12.5, 11.0, 7.5                             # Treppenanfang, Podest, unterer Lauf, Treppenfuß
XA = 6.25
YP = GA - 16 * .19
MA = 'Bruch'


def deckplatte(g, P, y, d0=-.62, aus=.07, h=.14, alt=.70, zu=False, caps=True):
    g.sweep(ST, P, [(0, y - h - .02), (aus, y - h), (aus, y - .02), (aus - .02, y), (d0, y + .004)], closed=zu, caps=caps and not zu, smooth=False, **k(alt))


def mauer(g, P, y0, y1, mat=MA, alt=.55, ash=1.0, d0=-.62, platte=True, **kw):
    for a, b in zip(P, P[1:]):
        w = Wand([a, b])
        g.panel(w, 0, w.L, y0, y1 - .12, [], mat=mat, age=alt, ash=ash)
    if platte:
        deckplatte(g, P, y1, d0, **kw)


def docken(g, w, s0, s1, y, h=1.02, posten=(), dick=.26, d=-.16, alt=.62):
    """Balustrade aus flachen Brettdocken zwischen dunklen Pfosten"""
    P = sorted(posten)
    for s in P:
        g.pfosten(w, s, .46, y, h + .05, dep=.42, d=d, **k(alt + .25))
    for a, b in zip(P, P[1:]):
        a, b = a + .23, b - .23
        for y0, y1, t in ((y, y + .16, dick), (y + h - .17, y + h, dick + .06)):
            g.box(w, a, b, y0, y1, d - t / 2, d + t / 2, faces='ftb', **k(alt + .1))
            r = Wand([w.xz(b, d - t / 2), w.xz(a, d - t / 2)])
            g.rect(r, 0, r.L, y0, y1, 0, ST, **k(alt + .1))
        if lmlib.FLACH:                                                 # aus der Ferne halb so dichtes Band
            g.rect(w, a, b, y + .16, y + h - .17, d, ST, **k(.75))
            continue
        n = max(2, int(round((b - a) / (.33 if not lmlib.GROB else .66))))
        for i in range(n):
            c = a + (b - a) * (i + .5) / n
            m = .10 if not lmlib.GROB else .2
            g.box(w, c - m, c + m, y + .16, y + h - .17, d - .06, d + .06, faces='flr', **k(alt - .22 + .1 * (i % 3)))
            r = Wand([w.xz(c + m, d - .06), w.xz(c - m, d - .06)])
            g.rect(r, 0, r.L, y + .16, y + h - .17, 0, ST, **k(alt - .1))


def stabgitter(g, w, s0, s1, y, posten=4.6, h=1.0, d=-.22):
    """Eisengitter zwischen verwitterten Steinpfosten auf der Gartenmauer"""
    n = max(1, int(round((s1 - s0) / posten)))
    P = [s0 + .28 + (s1 - s0 - .56) * i / n for i in range(n + 1)]
    for s in P:
        g.pfosten(w, s, .54, y, 1.10, dep=.46, d=d, **k(.88))
    if lmlib.FLACH:
        return
    for a, b in zip(P, P[1:]):
        a, b = a + .27, b - .27
        for yy, r in ((y + .10, .016), (y + h, .020), (y + h - .14, .011)):
            g.tube('Eisen', [raum(w, a, yy, d), raum(w, b, yy, d)], r, 4, **k(0))
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            m = int((b - a) / .135)
            for i in range(1, m):
                s = a + (b - a) * i / m
                g.tube('Eisen', [raum(w, s, y + .10, d), raum(w, s, y + h, d)], .0085, 3, **k(0))
            g.grp = vor


def schlossterrasse(g):
    """Platten vor dem Haus, Futtermauern, Mitteltreppe und die beiden Treppen zum Gartensaal"""
    X, Z, C, ZC_ = 17.25, 9.3, 6.2, 11.2
    ZV = -2.51
    P = [(-X, ZV), (-X, Z), (-C - .45, Z)]
    Q = [(C + .45, Z), (X, Z), (X, 1.02)]
    for T in (P, Q):
        mauer(g, T, -1.7, 0.0, mat=ST, alt=.48, d0=-.55)
    # Wangenblöcke neben der Mitteltreppe
    for q in (-1, 1):
        a, b = sorted((q * C, q * (C + .92)))
        w = Wand([(a, ZC_), (b, ZC_)])
        g.box(w, 0, w.L, -1.7, .02, -(ZC_ - Z) - .3, 0, faces='flrt', **k(.70))
        g.sweep(ST, [(0, -(ZC_ - Z)), (0, 0), (w.L, 0), (w.L, -(ZC_ - Z))], [(0, -.14), (.05, -.12), (.05, .02), (-.35, .025)], w=w, smooth=False, **k(.78))
    w = Wand([(-C, Z), (C, Z)])
    n, t = 6, .37
    for i in range(1, n + 1):
        y = 0 - i * .17
        g.box(w, 0, w.L, -1.6, y + .17, t * (i - 1) - (.5 if i == 1 else 0), t * (i - 1) + .0, faces='f', **k(.62))
        g.rect(w, 0, w.L, 0, 0, 0, ST) if False else None
        g.poly(ST, [raum(w, 0, y, t * (i - 1)), raum(w, w.L, y, t * (i - 1)), raum(w, w.L, y, t * i), raum(w, 0, y, t * i)], n=(0, 1, 0), **k(.55)) if i < n else None
    # Plattenbelag: Umriss ohne Haus
    R = [(-X, ZV), (-X, Z), (X, Z), (X, ZV), (12.75, ZV), (12.75, -.05), (-12.75, -.05), (-12.75, ZV)]
    R = R if flaeche2(R) < 0 else R[::-1]
    g.poly('Gehweg', [(x, .0, z) for x, z in R], n=(0, 1, 0), age=.62, ash=1.0)
    for q in (-1, 1):                                                   # Treppen zu den Seitentüren
        W = lambda a, b: _wand(q, a, b)
        x0, x1 = 7.95, 11.10
        w = W((x0, 3.6), (x1, 3.6))
        for i in range(7):
            y = 1.10 - i * 1.10 / 7
            g.box(w, 0, w.L, -.3, y, .33 * (i - 1) if i else -.4, .33 * i, faces='ft', **k(.72))
        L = [(6.05, 0.95), (6.05, 3.62), (x1, 3.62), (x1, .95)]
        L = [(q * a, b) for a, b in L]
        g.poly('Gehweg', [(a, 1.10, b) for a, b in L], n=(0, 1, 0), age=.7, ash=1.0)
        # Wange außen mit Pfosten, Block neben dem Gartensaal
        def block(xa, xb, za, zb, y1, alt=.86):
            w = W((xa, zb), (xb, zb))
            g.box(w, 0, w.L, -.4, y1 - .12, -(zb - za), 0, faces='flr', **k(alt))
            r = Wand([w.xz(w.L, -(zb - za)), w.xz(0, -(zb - za))])
            g.rect(r, 0, r.L, -.4, y1 - .12, 0, ST, **k(alt))
            g.sweep(ST, [(0, -(zb - za)), (0, 0), (w.L, 0), (w.L, -(zb - za))], [(0, y1 - .14), (.05, y1 - .12), (.05, y1 - .02), (.03, y1), (-(xb - xa) / 2, y1 + .005)], w=w, closed=True, smooth=False, **k(alt - .05))
        block(x1, x1 + .42, 1.0, 3.72, 1.72)
        block(x1 - .02, x1 + .62, 3.70, 5.05, 1.30)
        block(6.30, x0, 3.62, 4.95, 1.42)
        s = Wand([(q * x1, .95), (q * x1, 3.6)]) if q < 0 else Wand([(q * x1, 3.6), (q * x1, .95)])
        if not lmlib.GROB:                                              # Geländer am Podest über dem Block
            for y in (1.55, 1.98):
                g.tube('Eisen', [(q * 6.4, y, 3.75), (q * 7.85, y, 3.75)], .016, 5, **k(0))
            for i in range(9):
                x = q * (6.4 + 1.45 * i / 8)
                g.tube('Eisen', [(x, 1.12, 3.75), (x, 1.98, 3.75)], .010, 4, **k(0))


def ostplatz(g):
    """erhöhter Platz vor der Glasfront des Ostflügels mit Treppe in der Mitte, davor zwei Beete"""
    ZV, Z, y = -2.51, 1.02, .05
    x0, x1, a, b = 17.25, 34.3, 24.75, 27.65
    for p, q in ((x0, a), (b, x1)):
        mauer(g, [(p, Z), (q, Z)], -1.7, y, mat=ST, alt=.42, d0=-.5)
    e = Wand([(x1, Z), (x1, ZV - .4)])
    g.panel(e, 0, e.L, -1.7, y - .1, [], mat=ST, age=.45, ash=1.0)
    deckplatte(g, [(x1, Z), (x1, ZV - .4)], y, -.5)
    R = [(x0 - .1, ZV - .4), (x1, ZV - .4), (x1, Z), (x0 - .1, Z)]
    g.poly('Platten', [(x, y + .001, z) for x, z in R], n=(0, 1, 0), **k(.5, 1.0))
    w = Wand([(a, Z), (b, Z)])
    for i in range(6):
        g.box(w, 0, w.L, -1.6, y - .175 * i, .33 * (i - 1) if i else -.4, .33 * i, faces='ft', **k(.55))
    for s in (-.36, w.L):
        g.box(w, s, s + .36, -1.6, y + .02, -.4, .45, faces='flrt', **k(.5))
        g.sweep(ST, [(s, 0), (s + .36, 0)], [(1.75, -1.6), (1.75, GA + .22), (.45, y + .02)], w=w, caps=True, smooth=False, **k(.5))
    for p, q in ((x0 + .5, a - .6), (b + .6, x1 - .4)):                 # Rasenbeete mit Buchsblöcken
        w = Wand([(p, 4.3), (q, 4.3)])
        g.box(w, 0, w.L, GA - .4, GA + .10, -.10, 0, faces='ft', **k(.6))
        for s in (0, w.L - .10):
            g.box(w, s, s + .10, GA - .4, GA + .10, -3.2, -.10, faces='flrt', **k(.6))
        g.poly('Rasen', [(p + .1, GA + .07, 1.1), (q - .1, GA + .07, 1.1), (q - .1, GA + .07, 4.2), (p + .1, GA + .07, 4.2)], n=(0, 1, 0), **k(0))
        if not lmlib.FLACH:
            for s in (.75, w.L - .75):
                buchs(g, *w.xz(s, -.6), GA + .05)


def buchs(g, x, z, y, a=.36, h=.62):
    g.box(Wand([(x - a, z + a), (x + a, z + a)]), 0, 2 * a, y, y + h, -2 * a, 0, 'Laub', faces='flrt', **k(0))
    g.rect(Wand([(x + a, z - a), (x - a, z - a)]), 0, 2 * a, y, y + h, 0, 'Laub', **k(0))


def gartenmauer(g):
    """hohe Mauer über dem Weinberg, in den Treppenläufen abfallend, mit roten Kellertüren"""
    kies = lambda P: g.poly('Kies', [(x, GA + .02, z) for x, z in (P if flaeche2(P) < 0 else P[::-1])], n=(0, 1, 0), **k(.4))
    for q in (-1, 1):
        X = 54.6
        w = _wand(q, (XT + .5, ZM), (X, ZM))
        g.panel(w, 0, w.L, FU, GA - .12, [], mat=MA, age=.50 if q > 0 else .62, ash=1.0)
        # Streifen alten Putzes über dem Bruchstein
        deckplatte(g, [w.xz(0), w.xz(w.L)], GA + .02, -.75, h=.18)
        s0, s1 = (0, w.L)
        stabgitter(g, w, s0, s1, GA + .02)
        e = _wand(q, (X, ZM), (X, ZM - 3.0))
        g.panel(e, 0, e.L, FU, GA - .12, [], mat=MA, age=.6, ash=1.0)
        deckplatte(g, [e.xz(0), e.xz(e.L)], GA + .02, -.75, h=.18)
        kies([(q * (XT + .3), ZM - .7), (q * X, ZM - .7), (q * X, ZM - 2.6), (q * (XT + .3), ZM - 2.6)])
        kies([(q * (XA + .1), ZR - .55), (q * (XT + .4), ZR - .55), (q * (XT + .4), ZR - 3.2), (q * (XA + .1), ZR - 3.2)])
        kies([(q * (XT - .02), ZR - .56), (q * (XT + 1.2), ZR - .56), (q * (XT + 1.2), ZM - .6), (q * (XT - .02), ZM - .6)])
        treppenlauf(g, q)


def treppenlauf(g, q):
    """zweiläufige Treppe zwischen Rückwand und Wangenmauer"""
    br = ZM - .42 - ZR
    lauf = lambda x: (GA - (XT - x) / (XT - XP_) * (GA - YP)) if x >= XP_ else YP if x >= XQ else (YP - (XQ - x) / (XQ - XU) * (YP - UT)) if x >= XU else UT
    # Stufen: 16 bis zum Podest, 11 bis zur unteren Terrasse; Vorderkante zeigt zur Mitte
    def stufen(xa, xb, ya, n):
        t, h = (xa - xb) / (n - 1), .19
        for i in range(n):
            x = xa - t * i
            y = ya - h * (i + 1)
            f = Wand([(q * x, ZR), (q * x, ZM - .42)]) if q > 0 else Wand([(q * x, ZM - .42), (q * x, ZR)])
            f = f if f.n[0][0] * q < 0 else Wand([tuple(f.p[1]), tuple(f.p[0])])
            g.rect(f, 0, f.L, y, y + h, 0, ST, **k(.66))
            if i < n - 1:
                g.poly(ST, [(q * x, y, ZR), (q * (x - t), y, ZR), (q * (x - t), y, ZM - .42), (q * x, y, ZM - .42)], n=(0, 1, 0), **k(.55))
    stufen(XT, XP_, GA, 16)
    g.poly('Gehweg', [(q * XP_, YP, ZR), (q * XQ, YP, ZR), (q * XQ, YP, ZM - .42), (q * XP_, YP, ZM - .42)], n=(0, 1, 0), age=.6, ash=1.0)
    stufen(XQ, XU, YP, 11)
    # Rückwand aus hellen Quadern, oben Brettdocken zwischen Pfosten
    w = _wand(q, (XA, ZR), (XT + .5, ZR))
    g.panel(w, 0, w.L, UT - .5, GA - .16, [], mat=ST, **k(.34, 1.0))
    deckplatte(g, [w.xz(0), w.xz(w.L)], GA + .04, -.60, h=.2, alt=.85)
    L = w.L
    po = [.25 + (L - .5) * i / 3 for i in range(4)]
    po = po if q > 0 else [L - s for s in po[::-1]]
    docken(g, w, 0, L, GA + .04, posten=po)
    # Wangenmauer: Oberkante folgt dem Lauf 0,55 m über den Stufen
    f = _wand(q, (XU - .1, ZM), (XT + .5, ZM))
    S = (lambda x: x - XU + .1) if q > 0 else (lambda x: f.L - (x - XU + .1))
    K = [(XU - .1, UT + .42), (XU + .25, UT + .42 + .1), (XQ, YP + .42), (XP_, YP + .42), (XT, GA + .02), (XT + .5, GA + .02)]
    xd = 15.0
    tuer_ = (xd - .5, xd + .5, UT + .02, UT + 1.98)
    st = sorted({p[0] for p in K} | {xd - .5, xd + .5})
    ko = lambda x: float(np.interp(x, [p[0] for p in K], [p[1] for p in K]))
    for a, b in zip(st, st[1:]):
        unten = tuer_[3] if a >= tuer_[0] - 1e-6 and b <= tuer_[1] + 1e-6 else FU
        V = [raum(f, S(a), unten), raum(f, S(b), unten), raum(f, S(b), ko(b) - .12), raum(f, S(a), ko(a) - .12)]
        g.uvs, alt = g.uvs, g.uvs
        g.poly(MA, V, n=(0, 0, 1), age=.55, ash=1.0)
        # Innenseite über den Stufen
        V = [(p[0], p[1], ZM - .42) for p in V]
        V = [(V[0][0], ko(a) - .75, ZM - .42), (V[1][0], ko(b) - .75, ZM - .42), V[2], V[3]]
        g.poly(ST, V, n=(0, 0, -1), **k(.6))
        # Abdeckung
        for z0, z1, m in ((ZM + .06, ZM - .48, 1),):
            A = [(q * a, ko(a), z0), (q * b, ko(b), z0), (q * b, ko(b), z1), (q * a, ko(a), z1)]
            g.dach(ST, A, **k(.62))
        g.poly(ST, [(q * a, ko(a) - .14, ZM + .06), (q * b, ko(b) - .14, ZM + .06), (q * b, ko(b), ZM + .06), (q * a, ko(a), ZM + .06)], n=(0, 0, 1), **k(.62))
        g.poly(ST, [(q * a, ko(a) - .14, ZM + .06), (q * b, ko(b) - .14, ZM + .06), (q * b, ko(b) - .13, ZM - .01), (q * a, ko(a) - .13, ZM - .01)], n=(0, -1, 0), **k(.7))
        g.poly(ST, [(q * a, ko(a) - .14, ZM - .48), (q * b, ko(b) - .14, ZM - .48), (q * b, ko(b), ZM - .48), (q * a, ko(a), ZM - .48)], n=(0, 0, -1), **k(.7))
    s = Wand([(q * (XU - .1), ZM - .42), (q * (XU - .1), ZM)]) if q < 0 else Wand([(q * (XU - .1), ZM), (q * (XU - .1), ZM - .42)])
    s = s if s.n[0][0] * q < 0 else Wand([tuple(s.p[1]), tuple(s.p[0])])
    g.rect(s, 0, s.L, UT - .3, ko(XU), 0, ST, **k(.65))
    # rote Kellertür
    a, b = sorted((S(tuer_[0]), S(tuer_[1])))
    o = Op((a + b) / 2, b - a, tuer_[2] - .02, tuer_[3])
    g.fenster(f, o, .32, frame=[(.14, 0), (.14, .035), (0, .035)], glas=None, age=.5, ash=0)
    g.rect(f, a, b, tuer_[2] - .02, tuer_[3], -.30 if not lmlib.FLACH else .02, 'PutzRotFeld', **k(.3))
    if not lmlib.GROB:
        for i in range(1, 7):
            x = a + (b - a) * i / 7
            g.box(f, x - .008, x + .008, tuer_[2], tuer_[3], -.30, -.285, 'TuerDunkel', faces='flr', **k(.4))
    g.panel(f, a, b, FU, tuer_[2] - .02, [], mat=MA, age=.6, ash=1.0)
    # Handlauf aus Rundstahl auf der Wange
    if not lmlib.FLACH:
        P = [(XT + .1, GA), (XP_, YP), (XQ, YP), (XU, UT)]
        H = [(q * x, y + 1.05 + (.35 if i == 0 else .30), ZM - .2) for i, (x, y) in enumerate(P)]
        g.tube('Eisen', H, .020, 6, **k(0))
        g.tube('Eisen', [(x, y - .42, z) for x, y, z in H], .011, 4, **k(0))
        X = np.linspace(XU + .1, XT, 9 if lmlib.GROB else 11)
        for x in X:
            y = float(np.interp(x, [p[0] for p in P[::-1]], [p[1] for p in P[::-1]]))
            g.tube('Eisen', [(q * x, ko(x), ZM - .2), (q * x, y + 1.36, ZM - .2)], .015, 5, **k(0))


def altan(g):
    """Vorbau mit drei Bögen in dunkler Rustika, darüber Balkon mit Brettdocken"""
    w = Wand([(-XA, ZT), (XA, ZT)])
    ops = [Op(XA + x, 2.30, UT, -3.35, 'arch') for x in (-4.02, 0, 4.02)]
    yo = GA - .42
    g.panel(w, 0, w.L, FU, yo, [Op(o.c, o.w, UT, o.y1, 'arch') for o in ops], mat=NU, **k(.70, 1.0))
    for o in ops:
        g.fenster(w, o, .62, frame=None, glas=None, age=.75, ash=0)
        r = o.w / 2
        n = 9
        for i in range(n):                                              # Keilsteine der Rustika, abwechselnd lang
            a0, a1 = math.pi * i / n + .012, math.pi * (i + 1) / n - .012
            t = .62 if i % 2 == 0 else .48
            if i == n // 2:
                t = .74
            q = lambda ra, a, d: raum(w, o.c + ra * math.cos(a), o.y1 + ra * math.sin(a), d)
            if lmlib.FLACH:
                continue
            f = .055
            g.poly(ST, [q(r, a0, f), q(r + t, a0, f), q(r + t, a1, f), q(r, a1, f)], n=(0, 0, 1), **k(.62 + .08 * (i % 3)))
            g.poly(ST, [q(r + t, a0, 0), q(r + t, a1, 0), q(r + t, a1, f), q(r + t, a0, f)], n=(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0), **k(.6))
            g.poly(ST, [q(r, a0, 0), q(r, a1, 0), q(r, a1, f), q(r, a0, f)], n=(-math.cos((a0 + a1) / 2), -math.sin((a0 + a1) / 2), 0), **k(.8))
            for a, v in ((a0, 1), (a1, -1)):
                g.poly(ST, [q(r, a, 0), q(r + t, a, 0), q(r + t, a, f), q(r, a, f)], n=(v * math.sin(a), -v * math.cos(a), 0), **k(.8))
    for q in (-1, 1):
        s = _wand(q, (XA, ZT), (XA, ZR - .3))
        g.panel(s, 0, s.L, FU, yo, [], mat=NU, **k(.68, 1.0))
    U = [(-XA, ZR - .3), (-XA, ZT), (XA, ZT), (XA, ZR - .3)]
    g.sweep(ST, U, [(0, yo - .02), (.05, yo), (.05, yo + .12), (.12, yo + .16), (.12, yo + .28), (.16, yo + .34), (.16, GA), (-.62, GA + .006)], smooth=False, **k(.86))
    R = [(-XA, ZR - .7), (-XA, ZT), (XA, ZT), (XA, ZR - .7)]
    g.poly('Gehweg', [(x, GA + .012, z) for x, z in R[::-1]], n=(0, 1, 0), age=.7, ash=1.0)
    g.poly('Kies', [(-XA - .2, GA + .02, ZR - .65), (XA + .2, GA + .02, ZR - .65), (XA + .2, GA + .02, ZR - 3.2), (-XA - .2, GA + .02, ZR - 3.2)], n=(0, 1, 0), **k(.4))
    docken(g, w, 0, w.L, GA + .01, posten=[.25, w.L / 2 - 2.03, w.L / 2 + 2.03, w.L - .25], alt=.72)
    for q in (-1, 1):
        s = _wand(q, (XA, ZT - .45), (XA, ZR - .0))
        docken(g, s, 0, s.L, GA + .01, posten=[-.02, s.L] if q > 0 else [0, s.L + .02], alt=.72)
    # Raum hinter den Bögen: geputzte Rückwand mit Türen, Tonnendecke dunkel
    b = Wand([(-XA + .5, ZR - .02), (XA - .5, ZR - .02)])
    t = [Op(b.L / 2 + x, 1.15, UT, -4.05) for x in (-4.02, 0, 4.02)]
    for o in t:
        g.fenster(b, o, .2, cols=2, rows=3, rahmen=.09, glas='GlasHaus', holz='SprosseWeiss', age=.4, ash=0)
    g.panel(b, 0, b.L, UT, GA - .3, t, mat='PutzCreme', **k(.5))
    for q in (-1, 1):
        s = _wand(-q, (XA - .55, ZT - .6), (XA - .55, ZR)) if False else (Wand([(q * (XA - .55), ZR), (q * (XA - .55), ZT - .6)]) if q > 0 else Wand([(q * (XA - .55), ZT - .6), (q * (XA - .55), ZR)]))
        s = s if s.n[0][0] * q < 0 else Wand([tuple(s.p[1]), tuple(s.p[0])])
        g.rect(s, 0, s.L, UT, GA - .3, 0, 'PutzCreme', **k(.6))
    r = Wand([(XA - .5, ZT - .62), (-XA + .5, ZT - .62)])
    g.panel(r, 0, r.L, UT, GA - .3, [Op(r.L / 2 - (o.c - XA), o.w, o.y0, o.y1, 'arch') for o in ops], mat='PutzCreme', **k(.6))
    g.poly('PutzCreme', [(-XA + .5, GA - .75, ZR), (XA - .5, GA - .75, ZR), (XA - .5, GA - .75, ZT - .6), (-XA + .5, GA - .75, ZT - .6)], n=(0, -1, 0), **k(.75))


def untere(g):
    """untere Terrasse mit zehn Steinpfosten, davor zwei Stufenläufe und der Weinbergweg"""
    X1, X2, Z1, Z2, Z3 = 8.75, 10.95, 20.75, 22.9, 24.75
    R = [(-X1, ZR - .1), (X1, ZR - .1), (X1, Z2), (-X1, Z2)]
    g.poly('Gehweg', [(x, UT, z) for x, z in R[::-1]], n=(0, 1, 0), age=.66, ash=1.0)
    w = Wand([(-X1, Z2), (X1, Z2)])
    g.panel(w, 0, w.L, UP - .4, UT - .12, [], mat=ST, **k(.45, 1.0))
    deckplatte(g, [w.xz(0), w.xz(w.L)], UT + .01, -.45, alt=.6)
    n = 10
    for i in range(n):
        s = .25 + (w.L - .5) * i / (n - 1)
        g.pfosten(w, s, .32, UT, 1.02, dep=.32, d=-.22, **k(.28))
    if not lmlib.GROB:
        for y in (.45, .86):
            g.tube('Eisen', [raum(w, .3, UT + y, -.22), raum(w, w.L - .3, UT + y, -.22)], .014, 5, **k(0))
    # Podest vor der Gartenmauer seitlich der Treppen und Stufen hinunter
    for q in (-1, 1):
        a = [(q * X1, ZM - .05), (q * X2, ZM - .05), (q * X2, Z1), (q * X1, Z1)]
        g.poly('Gehweg', [(x, UT, z) for x, z in a], n=(0, 1, 0), age=.66, ash=1.0)
        f = _wand(q, (X1, Z1), (X2, Z1))
        for i in range(8):
            y = UT - .15 * i
            g.box(f, 0, f.L, UP - .4, y, .29 * (i - 1) if i else -.2, .29 * i, faces='ft', **k(.62))
        s = _wand(q, (X2, Z2), (X2, ZM))
        g.panel(s, 0, s.L, FU, UT - .12, [], mat=ST, **k(.5, 1.0))
        deckplatte(g, [s.xz(0), s.xz(s.L)], UT + .01, -.35, alt=.6)
        x = q * (X2 - .35)                                              # Innenseite und Stirn der Mauer neben den Stufen
        i_ = Wand([(x, Z1), (x, Z2)] if q > 0 else [(x, Z2), (x, Z1)])
        g.rect(i_, 0, i_.L, UP - .4, UT, 0, ST, **k(.55))
        g.rect(Wand([(min(x, q * X2), Z2), (max(x, q * X2), Z2)]), 0, .35, UP - .4, UT, 0, ST, **k(.55))
        h = Wand([(q * X1, Z2), (q * X1, Z1)]) if q > 0 else Wand([(q * X1, Z1), (q * X1, Z2)])
        g.rect(h, 0, h.L, UP - .4, UT, 0, ST, **k(.55))
    g.poly('Gehweg', [(-X2, UP, Z2 - .1), (-X2, UP, Z3), (X2, UP, Z3), (X2, UP, Z2 - .1)], n=(0, 1, 0), age=.7, ash=1.0)
    P = [(-X2, Z2 - .1), (-X2, Z3), (-1.15, Z3)], [(1.15, Z3), (X2, Z3), (X2, Z2 - .1)]
    for T in P:
        mauer(g, T, UP - 2.2, UP + .02, mat=MA, alt=.62, d0=-.4)
    v = Wand([(-1.15, Z3), (1.15, Z3)])
    g.rect(v, 0, v.L, UP - .6, UP, -.02, ST, **k(.6))


def moebel(g):
    """Sonnenschirme und Tische des Biergartens und der unteren Terrasse"""
    rng = np.random.default_rng(23)
    vor, g.grp = g.grp, 'nah' if lmlib.GROB else 'main'
    for x in (-7.2, -3.6, 0.0, 3.6, 7.2):
        schirm(g, x, 21.0, UT, 1.55, mat='SchirmHell')
    for i in range(9):
        schirm(g, 19.8 + 3.05 * i, 16.75, GA, 1.5, mat='SchirmHell')
    for x in (19.2, 22.4, 29.6, 32.6):
        schirm(g, x, -.55, .05, 1.35, mat='SchirmHell')
    for x, z in ((-27.0, 15.0), (-36.0, 15.0), (-41.0, 15.0), (-46.0, 15.0), (-26.0, 9.4), (-31.0, 9.4), (-36.0, 9.4)):
        schirm(g, x, z, GA - .02, 1.9, mat='SchirmGrau')
    g.grp = 'nah'
    if not lmlib.GROB:
        for x in (-7.2, -3.6, 0.0, 3.6, 7.2):
            tisch(g, x + .75, 20.6, UT, rng)
        for i in range(9):
            tisch(g, 19.8 + 3.05 * i + .75, 16.3, GA, rng)
        for x in (19.2, 22.4, 29.6, 32.6):
            tisch(g, x + .7, -.7, .05, rng)
        for x, z in ((-27.0, 15.0), (-36.0, 15.0), (-41.0, 15.0), (-46.0, 15.0), (-26.0, 9.4), (-31.0, 9.4), (-36.0, 9.4)):
            tisch(g, x + .8, z + .2, GA - .02, rng)
            tisch(g, x - .8, z - .5, GA - .02, rng)
    g.grp = vor


def kollision(g):
    def P(q, X):
        X = [(q * x, z) for x, z in X]
        return X if flaeche2(X) < 0 else X[::-1]
    from lingner_fluegel import rampe
    rc = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
    g.boden(P(1, rc(-17.25, 17.25, -2.51, 9.3)), 0.0)
    for q in (-1, 1):
        g.kol(P(q, rc(17.0, 17.25, 1.0 if q > 0 else -2.4, 9.3)), -1.7, 0.0)
        g.kol(P(q, rc(6.6, 17.25, 9.05, 9.3)), -1.7, 0.0)
        g.kol(P(q, rc(6.2, 7.12, 9.3, 11.2)), -1.7, 0.02)
        rampe(g, [(7.95 * q, 1.1, 3.6), (11.1 * q, 1.1, 3.6), (11.1 * q, 0, 5.6), (7.95 * q, 0, 5.6)])
        g.boden(P(q, rc(6.05, 11.1, .95, 3.62)), 1.1)
        g.kol(P(q, rc(11.1, 11.52, 1.0, 3.72)), 0, 1.72)
        g.kol(P(q, rc(11.08, 11.72, 3.7, 5.05)), 0, 1.3)
        g.kol(P(q, rc(6.3, 7.95, 3.62, 4.95)), 0, 1.42)
        g.kol(P(q, rc(17.7, 54.6, 18.2, 18.9)), FU, GA + 1.05)
        g.kol(P(q, rc(6.25, 17.7, 16.1, 16.5)), UT - .5, GA + 1.05)
        g.kol(P(q, rc(6.0, 6.25, 16.5, 19.6)), FU, GA + 1.05)
        g.boden(P(q, rc(17.1, 17.9, 15.9, 18.5)), GA + .02)
        z0, z1 = 16.5, 18.48
        rampe(g, [(q * 17.2, GA, z0), (q * 12.5, YP, z0), (q * 12.5, YP, z1), (q * 17.2, GA, z1)])
        g.boden(P(q, rc(11.0, 12.5, z0, z1)), YP)
        rampe(g, [(q * 11.0, YP, z0), (q * 7.5, UT, z0), (q * 7.5, UT, z1), (q * 11.0, YP, z1)])
        for a, b, y0, y1 in ((7.4, 11.0, UT, YP), (11.0, 12.5, YP, YP), (12.5, 17.2, YP, GA)):
            V = [(q * a, y0 + 1.2, 18.7), (q * b, y1 + 1.2, 18.7), (q * b, FU, 18.7), (q * a, FU, 18.7)]
            g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]
        g.boden(P(q, rc(8.75, 10.95, 18.85, 20.75)), UT)
        rampe(g, [(q * 8.75, UT, 20.75), (q * 10.95, UT, 20.75), (q * 10.95, UP, 22.8), (q * 8.75, UP, 22.8)])
        for x in (4.02,):
            g.kol(P(q, rc(1.15, 2.87, 18.98, 19.6)), UT, GA)
        g.kol(P(q, rc(5.17, 6.25, 18.98, 19.6)), UT, GA)
    rampe(g, [(-6.2, 0, 9.3), (6.2, 0, 9.3), (6.2, GA, 11.5), (-6.2, GA, 11.5)])
    g.boden(P(1, rc(17.15, 34.3, -2.9, 1.02)), .05)
    for a, b in ((17.25, 24.75), (27.65, 34.3)):
        g.kol(P(1, rc(a, b, .8, 1.02)), -1.7, .05)
    rampe(g, [(24.75, .05, 1.02), (27.65, .05, 1.02), (27.65, GA, 2.9), (24.75, GA, 2.9)])
    g.boden(P(1, rc(-6.25, 6.25, 15.8, 19.6)), GA + .01)
    g.kol(P(1, rc(-6.25, 6.25, 19.35, 19.6)), GA - .4, GA + 1.05)
    g.boden(P(1, rc(-8.75, 8.75, 16.4, 22.9)), UT)
    g.kol(P(1, rc(-8.75, 8.75, 22.55, 22.8)), UP, UT + 1.0)
    g.boden(P(1, rc(-10.95, 10.95, 22.8, 24.75)), UP)


def bau():
    g = Geo()
    schlossterrasse(g)
    ostplatz(g)
    gartenmauer(g)
    altan(g)
    untere(g)
    moebel(g)
    kollision(g)
    return g


def strahler():
    """warmes Licht in den drei Bögen und unter der Gartenmauer"""
    return [((x, -2.6, 18.0), 26) for x in (-4.02, 0, 4.02)]
