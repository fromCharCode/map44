"""Schloss Albrechtsberg, Futtermauern über der Elbe: Mittelbastion mit Portikus und Nischenbrunnen, Terrassenmauern mit Rundöffnungen,
Treppen zur unteren Terrasse und zum Uferweg, Austritt über der Ufermauer.

Lage nach Luftbild und Befliegung (Bastion 16,5 m, untere Terrasse 10,2 m, Mauerfuß 5,4 m, Austritt 2,1 m), Gliederung nach Fotos.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import steinbalustrade
from albrlib import *
from albrlib import _an_ as _an
from albr_terrasse import flaeche

INFO = {"file": "albr_hang.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 13.0, "zelle": 28.0, "boden": -34.0,
        "notes": "Schloss Albrechtsberg, Terrassenmauern zur Elbe: Lage nach Luftbild und Befliegung, Gliederung nach Fotos."}
ANSICHTEN = {
    'foto319': _an((-1, -34.5, 142), (-1, -25.5, 100), 40, (190, 45)), 'foto56': _an((-1.5, -31.0, 113.5), (-.4, -24.6, 99), 58, (240, 40)), 'foto7': _an((-22, -36, 119), (-3, -24, 99), 40, (215, 35)), 'foto9': _an((4.6, -17.2, 99.6), (44, -22.4, 82.5), 48, (190, 40)),
    'foto249': _an((6, -30, 190), (6, -22, 90), 34, (215, 42)), 'foto51': _an((-46, -24.0, 91.5), (-22, -23.5, 91), 74, (215, 40)), 'luft': _an((40, 12, 150), (8, -24, 92), 56, (190, 48)),
}
CX = -.35
YT, YU, YF = -19.40, -25.80, -30.60                                 # Hauptterrasse, untere Terrasse, Mauerfuß
BB = -31.6                                                          # Unterkante der Mauern im Hang
ZT, ZL, ZU, ZA = 86.5, 88.9, 93.3, 95.6                             # obere Mauer, Wange der Treppe, untere Mauer, äußere Mauer
U0, U1 = 19.05, 57.0                                                # Bastion, Ende der Terrassen
BA = [(19.05, 93.1), (12.55, 93.0), (10.85, 94.6), (8.95, 96.0), (7.15, 97.0), (5.55, 97.75)]
PX_, PV, PR_, PS = 5.55, 101.15, 98.6, 100.62                       # Portikus: halbe Breite, Front, Rückwand, Säulenachse
YB_, YE, YD = -27.50, -21.10, -19.55                                # Portikusboden, Gebälk, Dachterrasse
R3 = 13.0


def sued(q, u0, u1, z, z1=None):
    """nach Süden gerichtete Wand zwischen den Achsabständen u0 < u1 auf der Seite q, dazu u -> s"""
    a, b = (CX + q * u0, z), (CX + q * u1, z if z1 is None else z1)
    w = Wand([a, b]) if q > 0 else Wand([b, a])
    return (w, lambda u: (u - u0) * w.L / (u1 - u0)) if q > 0 else (w, lambda u: (u1 - u) * w.L / (u1 - u0))


def krone(g, w, y, alt=.66, d=0.0):
    """Mauerabschluss unter der Brüstung"""
    g.sweep(ST, [(0, 0), (w.L, 0)], [(d, y - .42), (d + .05, y - .40), (d + .05, y - .30), (d + .12, y - .24), (d + .22, y - .18), (d + .24, y - .16), (d + .24, y - .05), (d + .20, y), (d - .50, y + .01)], w=w, smooth=False, caps=True, **k(alt))


def bastion(g):
    """geböschte Mittelbastion mit Rundöffnungen, Gesims und Kassettenbrüstung"""
    O = [(CX + u, z) for u, z in BA]
    links = [(CX - U0, ZT - .3)] + [(CX - u, z) for u, z in BA]
    rechts = O[::-1] + [(CX + U0, ZT - .3)]
    y1 = YT - .20
    for q, P in ((-1, links), (1, rechts)):
        ende = (CX + q * 4.75, 98.12)                               # verlängert bis in den Eckpfeiler der Säulenhalle, der Fuß tritt weiter vor
        M = P + [ende] if q < 0 else [ende] + P
        n = len(M) - 1

        def stueck(t, w, i):
            L = w.L
            ss = [L * f for f in ((.25, .5, .75) if L > 5 else (.5,) if L > 1.6 else ())]
            ops = [rundloch(t, w, s, YT - 2.55, .36) for s in ss]
            t.panel(w, 0, L, BB, y1, ops, mat=ST, age=.72, ash=1.0)
            if not lmlib.FLACH:
                t.sweep(ST, [(0, 0), (L, 0)], [(0, YT - 1.62), (.05, YT - 1.58), (.07, YT - 1.52), (.05, YT - 1.46), (0, YT - 1.42)], w=w, smooth=False, **k(.7))
        geboescht(g, M, BB, y1, 1.35, stueck)
        g.sweep(ST, P, [(0, YT - .42), (.05, YT - .40), (.05, YT - .30), (.12, YT - .24), (.22, YT - .18), (.24, YT - .16), (.24, YT - .05), (.20, YT), (-.50, YT + .01)], smooth=False, caps=True, **k(.78))
        for a, b in zip(P, P[1:]):
            w = Wand([a, b])
            kassettenbruestung(g, w, 0, w.L, YT + .01, YT + 1.02, max(1, int(round(w.L / 2.2))), alt=.74, rosette=False)
        A, B = offen(P, -.38), offen(P, -2.1)                       # Plattenweg hinter der Brüstung, darunter springt das Gelände
        for i in range(len(P) - 1):
            flaeche(g, [A[i], A[i + 1], B[i + 1], B[i]], YT + .02, 'Platten', .8)


def portikus(g):
    """Tempelfront mit vier korinthischen Säulen, dahinter drei rote Nischen; Muschelbrunnen und halbrundes Becken davor"""
    x0, x1 = CX - PX_, CX + PX_
    # Unterbau
    P = [(x0 - .15, 96.6), (x0 - .15, PV + .15), (x1 + .15, PV + .15), (x1 + .15, 96.6)]
    g.sweep(ST, P, [(.10, BB - 1.0), (.10, YB_ - 1.35), (0, YB_ - 1.28), (0, YB_ - .24), (.05, YB_ - .20), (.10, YB_ - .16), (.12, YB_ - .04), (.10, YB_), (-1.0, YB_ + .003)], smooth=False, caps=True, **k(.70, 1.0))
    flaeche(g, [(x0 + .3, 97.0), (x1 - .3, 97.0), (x1 - .3, PV - .3), (x0 + .3, PV - .3)], YB_ + .002, 'Platten', .75)
    w = Wand([(x0, PS), (x1, PS)])
    m = w.L / 2
    for c in (-4.88, -2.06, 2.06, 4.88):
        korinthisch(g, w, m + c, 0, .35, YB_, YE, alt=.72 if abs(c) > 3 else .50, n=20)
    # Rückwand mit Nischen
    r = Wand([(x0 + .3, PR_), (x1 - .3, PR_)])
    c0 = r.L / 2
    mitte = Op(c0, 2.50, YB_ + .30, YB_ + 3.75, 'arch')
    seite = [Op(c0 + q * 3.42, 1.40, YB_ + .30, YB_ + 2.35, 'arch') for q in (-1, 1)]
    g.panel(r, 0, r.L, YB_ - .1, YE + .4, [mitte] + seite, mat='PutzCreme', age=.35, ash=0)
    for o, h in ((mitte, .34), (seite[0], .24), (seite[1], .24)):
        g.nische(r, o, o.w * .46, mat='PutzRotFeld', segs=14, **k(.25))
        bogenring_(g, r, o, .22 if o is mitte else .16, 0, .35)
        # helles Kämpferband durch die Nische und Sockelblock darin
        R = o.w / 2
        A = np.linspace(0, math.pi, 7 if lmlib.GROB else 13)
        for i in range(len(A) - 1):
            p = [(o.c - (R - e) * math.cos(a), -(o.w * .46 - e) * math.sin(a)) for a in (A[i], A[i + 1]) for e in (0.0, .07)]
            y0, y1 = o.y1 - h, o.y1 + .02
            a_, a2, b_, b2 = p[0], p[1], p[2], p[3]
            nn = np.array([math.cos((A[i] + A[i + 1]) / 2), 0, math.sin((A[i] + A[i + 1]) / 2)])
            g.poly('PutzCreme', [raum(r, *f) for f in ((a2[0], y0, a2[1]), (b2[0], y0, b2[1]), (b2[0], y1, b2[1]), (a2[0], y1, a2[1]))], n=tuple(nn), **k(.35))
            g.poly('PutzCreme', [raum(r, *f) for f in ((a_[0], y1, a_[1]), (b_[0], y1, b_[1]), (b2[0], y1, b2[1]), (a2[0], y1, a2[1]))], n=(0, 1, 0), **k(.4))
            g.poly('PutzCreme', [raum(r, *f) for f in ((a_[0], y0, a_[1]), (b_[0], y0, b_[1]), (b2[0], y0, b2[1]), (a2[0], y0, a2[1]))], n=(0, -1, 0), **k(.4))
        g.sweep(ST, [(o.c - R * .84, -.34), (o.c - R * .84, .12), (o.c + R * .84, .12), (o.c + R * .84, -.34)], [(.03, YB_), (.03, YB_ + .12), (0, YB_ + .16), (0, YB_ + .52), (.05, YB_ + .56), (.05, YB_ + .66), (-.40, YB_ + .67)], w=r, smooth=False, **k(.5))
        if not lmlib.FLACH:                                          # Maske als Schlussstein
            x, z = r.xz(o.c, .03)
            g.fig('loewe', x, o.y1 + R - (.10 if o is mitte else .07), z, r.yaw(o.c), .52 if o is mitte else .36)
    for c in (-4.88, -2.06, 2.06, 4.88):                             # Wandpfeiler hinter den Säulen
        s = c0 + c
        s = min(max(s, .34), r.L - .34)
        g.box(r, s - .33, s + .33, YB_, YE, 0, .20, faces='flr', **k(.42))
        g.sweep(ST, [(s - .33, 0), (s - .33, .20), (s + .33, .20), (s + .33, 0)], [(.06, YB_), (.06, YB_ + .22), (.02, YB_ + .30), (0, YB_ + .34)], w=r, smooth=False, **k(.55))
        g.sweep(ST, [(s - .33, 0), (s - .33, .20), (s + .33, .20), (s + .33, 0)], [(0, YE - .60), (.05, YE - .57), (.05, YE - .50), (.02, YE - .46), (.04, YE - .20), (.12, YE - .08), (.12, YE)], w=r, smooth=False, **k(.5))
    for q in (-1, 1):
        s = c0 + q * 3.42
        g.box(r, s - .46, s + .46, YB_ + 4.35, YB_ + 5.05, 0, .012, 'PutzRotFeld', faces='flrtb', **k(.3))
        rahmenfeld(g, r, s, YB_ + 4.70, 1.02, .82, 0, alt=.35)
        if not lmlib.GROB:                                          # Muschel mit Girlanden im roten Feld
            vor = nah(g)
            g.scheibe(r, s, YB_ + 4.72, [(.20, .01), (.18, .07), (.10, .04), (.05, .09), (0, .10)], 11, 'PutzCreme', **k(.3))
            for v in (-1, 1):
                t = np.linspace(0, 1, 9)
                g.tube('PutzCreme', [raum(r, s + v * (.18 + .24 * a), YB_ + 4.80 - .22 * math.sin(a * math.pi * .8), .05) for a in t], .035, 5, **k(.3))
            g.grp = vor
        g.box(r, s - .95, s + .95, YB_ + 3.62, YB_ + 3.74, 0, .06, faces='ftb', **k(.4))
    # Seitliche Eckpfeiler zwischen Bastion und Säulenhalle
    for q in (-1, 1):
        x = CX + q * (PX_ - .32)
        a = Wand([(x - .32, 99.55), (x + .32, 99.55)])
        g.rect(a, 0, .64, YB_ - .1, YE, 0, ST, **k(.5, 1.0))
        for sgn in (-1, 1):
            v = Wand([(x + .32, 99.55), (x + .32, 97.0)]) if sgn > 0 else Wand([(x - .32, 97.0), (x - .32, 99.55)])
            g.rect(v, 0, v.L, YB_ - .1, YE, 0, ST, **k(.55, 1.0))
        R = [(x - .32, 97.0), (x - .32, 99.55), (x + .32, 99.55), (x + .32, 97.0)]
        g.sweep(ST, R, [(0, YE - .60), (.05, YE - .57), (.05, YE - .50), (.02, YE - .46), (.04, YE - .20), (.12, YE - .08), (.12, YE)], smooth=False, **k(.5))
        g.sweep(ST, R, [(.06, YB_), (.06, YB_ + .22), (.02, YB_ + .30), (0, YB_ + .34)], smooth=False, **k(.55))
    # Decke und Gebälk
    g.poly('PutzCreme', [(x0 + .1, YE + .32, 97.2), (x1 - .1, YE + .32, 97.2), (x1 - .1, YE + .32, PS), (x0 + .1, YE + .32, PS)], n=(0, -1, 0), **k(.4))
    g.poly(ST, [(x0, YE, PS - .36), (x1, YE, PS - .36), (x1, YE, PS + .36), (x0, YE, PS + .36)], n=(0, -1, 0), **k(.45))
    v = Wand([(x1, PS - .36), (x0, PS - .36)])
    g.rect(v, 0, v.L, YE, YE + .34, 0, ST, **k(.45))
    B = [(x0, 96.4), (x0, PS + .36), (x1, PS + .36), (x1, 96.4)]
    g.sweep(ST, B, [(-.7, YE), (0, YE), (0, YE + .20), (.03, YE + .21), (.03, YE + .42), (.09, YE + .46), (.09, YE + .50), (.01, YE + .52), (.01, YE + .84), (.06, YE + .87), (.06, YE + 1.02), (.13, YE + 1.06), (.44, YE + 1.12), (.46, YE + 1.24), (.52, YE + 1.32), (.52, YE + 1.36), (-.1, YD), (-.7, YD + .01)], smooth=False, caps=True, **k(.55))
    kragsteine(g, B, YE + .88, YE + 1.08, .06, .40, step=.42, br=.17)
    flaeche(g, [(x0 + .3, 97.0), (x1 - .3, 97.0), (x1 - .3, PS - .1), (x0 + .3, PS - .1)], YD + .005, 'Platten', .8)
    steinbalustrade(g, [(x0, 97.5), (x0, PS + .36), (x1, PS + .36), (x1, 97.5)], lambda x, z: YD + .01, d=-.24, feld_=3.75, h=1.02, alt=.72)
    muschel(g, CX, YB_, PV + .12)
    # Becken: halbrunde Mauer, in der Mitte abgesenkter Überlauf, unten der Ablass
    zb, rb = PV - 1.6, 4.5
    a0 = math.acos((PV + .1 - zb) / rb)
    K = [(CX + rb * math.sin(t), zb + rb * math.cos(t)) for t in np.linspace(-a0, a0, 9 if lmlib.GROB else 23)]
    kw = Wand(K, glatt=True)
    yk, m = YB_ - 1.75, kw.L / 2
    ab = Op(m, .42, YB_ - 3.75, YB_ - 3.40)
    aus = Op(m, 2.90, yk - .55, yk + .3)
    ops = [] if lmlib.FLACH else [ab, aus]
    g.panel(kw, 0, kw.L, -34.0, yk - .03, ops, mat='Bruch', age=.85, ash=1.0)
    prof = lambda y: [(0, y - .23), (.06, y - .21), (.06, y - .03), (.02, y), (-.38, y), (-.40, y - .55)]
    I = [(CX + (rb - .4) * math.sin(t), zb + (rb - .4) * math.cos(t)) for t in np.linspace(-a0, a0, 23)]
    if lmlib.FLACH:
        g.sweep(ST, K, prof(yk), smooth=False, caps=True, **k(.85))
    else:
        g.box(kw, ab.a, ab.b, ab.y0, ab.y1, -.5, -.45, 'TuerDunkel', faces='f', **k(0))
        g.sweep(ST, ab.contour(kw.ds), [(0, 0), (0, -.45)], w=kw, plane='v', closed=False, **k(.8, 1.0))
        for u0, u1, y in ((0, aus.a, yk), (aus.b, kw.L, yk)):
            g.sweep(ST, [(u, 0) for u in np.linspace(u0, u1, 9)], prof(y), w=kw, smooth=False, caps=True, **k(.85))
        g.sweep(ST, [(u, 0) for u in np.linspace(aus.a - .02, aus.b + .02, 9)], [(-.05, aus.y0 - .02), (.10, aus.y0 + .02), (.10, aus.y0 + .24), (.06, aus.y0 + .27), (-.36, aus.y0 + .27), (-.40, aus.y0 - .3)], w=kw, smooth=False, caps=True, **k(.7))
        for u, f in ((aus.a, 'r'), (aus.b, 'l')):                    # Wangen des Einschnitts
            v = Wand([kw.xz(u, 0), kw.xz(u, -.40)]) if f == 'r' else Wand([kw.xz(u, -.40), kw.xz(u, 0)])
            v = v if (np.array(v.n[0]) @ (np.array(kw.xz(m, 0)) - np.array(kw.xz(u, 0)))) > 0 else Wand([v.xz(v.L, 0), v.xz(0, 0)])
            g.rect(v, 0, v.L, aus.y0, yk, 0, ST, **k(.8, 1.0))
    iw = Wand(I[::-1], glatt=True)
    g.panel(iw, 0, iw.L, YB_ - 2.6, yk - .54 if not lmlib.FLACH else yk - .5, [], mat='Bruch', age=.9, ash=1.0)
    flaeche(g, I, YB_ - 2.5, 'Erde', .9)


def netz(g, V, mat=ST, aussen=None, **kw):
    """Punktgitter mit errechneten Normalen; aussen = Punkt im Inneren, von dem die Normalen wegzeigen"""
    N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    N *= np.where(((V - np.array(aussen)) * N).sum(-1, keepdims=True) < 0, -1, 1)
    U = np.concatenate([np.zeros((1, V.shape[1])), np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=-1), 0)])
    W = np.concatenate([np.zeros((V.shape[0], 1)), np.cumsum(np.linalg.norm(np.diff(V, axis=1), axis=-1), 1)], 1)
    g.grid(mat, V, N, np.stack([U, W], -1), **kw)


def muschel(g, x, y, z, r=1.40, tief=.78, n=13):
    """halbrunde Brunnenschale: gebuckelter Kelch auf einem Knauf, Gesimsring, Muschelrand mit runden Lappen"""
    fein = 1 if lmlib.FLACH else 2 if lmlib.GROB else 6
    A = np.linspace(-math.pi / 2, math.pi / 2, n * fein + 1)
    welle = np.abs(np.sin((A + math.pi / 2) * n)) if fein > 1 else np.full(len(A), .6)
    T = np.linspace(0, 1, 3 if lmlib.GROB else 8)
    R_, A_ = .15 + (r - .27) * np.sin(T * math.pi / 2), A[:, None]
    b = R_[None] * (1 + .07 * (welle[:, None] ** .6 - .6) * np.sin(np.clip(T * 1.1, 0, 1) * math.pi / 2)[None])
    V = np.stack([x + b * np.sin(A_), np.broadcast_to(y - .80 + .56 * (1 - np.cos(T * math.pi / 2))[None], b.shape), z + b * np.cos(A_) * tief], -1)
    netz(g, V, aussen=(x, y + .3, z), **k(.72))
    P = [(x + (r - .06) * math.sin(a), z + (r - .06) * math.cos(a) * tief) for a in A[::max(1, fein // 2)]]
    g.sweep(ST, P, [(-.10, y - .25), (.0, y - .24), (.02, y - .20), (.02, y - .13), (.08, y - .09), (.08, y + .01), (.04, y + .04), (-.12, y + .045)], smooth=False, caps=True, **k(.75))
    if lmlib.FLACH:
        return
    H = np.array([.03, .11, .20]) if fein > 2 else np.array([.03, .18])
    for q, d in ((1, 0.0), (-1, -.07)):                             # Muschelrand außen und innen
        h = H[None] + (H / H[-1])[None] * (.10 * welle[:, None] ** .7 - .03)
        b = (r - .03 + d) * (1 + .03 * (welle[:, None] - .5) * (H / H[-1])[None]) + np.zeros_like(h)
        V = np.stack([x + b * np.sin(A_), y + h, z + b * np.cos(A_) * tief], -1)
        netz(g, V, aussen=(x, y, z) if q > 0 else (x, y, z + 9), **k(.55))
    flaeche(g, [(x + (r - .06) * math.sin(a), z + (r - .06) * math.cos(a) * tief) for a in A[::fein]], y + .06, 'Bruch', .9)
    g.lathe(ST, (x, z), [(.0, y - 1.12), (.09, y - 1.08), (.13, y - 1.0), (.10, y - .93), (.21, y - .90), (.24, y - .82), (.17, y - .76), (.12, y - .74)], 12, **k(.8))
    if not lmlib.GROB:                                              # Speirohr aus dem Sockelblock der Mittelnische
        vor = nah(g)
        g.tube('Eisen', [(x, y + .40, z - 2.6), (x, y + .42, z - 1.75), (x, y + .30, z - 1.45)], .075, 9, **k(0))
        g.grp = vor


def terrassenmauern(g, q):
    """obere und untere Futtermauer einer Seite mit den beiden langen Treppen"""
    X = lambda u: CX + q * u
    # obere Mauer: Rundöffnungen alle drei Meter, vor ihr ab u = 38 die Treppe
    w, f = sued(q, U0 - .6, U1, ZT)
    ut, uk, um0, um1 = 53.2, 38.4, 46.6, 45.2                      # Kopf, Fuß und Zwischenpodest der Treppe
    hy = lambda u: float(np.interp(u, (uk, um1, um0, ut), (YU, (YU + YT) / 2, (YU + YT) / 2, YT)))
    ops = []
    for i in range(11):
        u = 22.4 + 3.0 * i
        if u < 51 and hy(u) + 1.5 < YT - 2.4:
            ops.append(rundloch(g, w, f(u), YT - 2.30, .34))
    g.panel(w, 0, w.L, YU - .7, YT - .18, ops, mat=ST, age=.62, ash=1.0)
    krone(g, w, YT)
    s0, s1 = sorted((f(U0 - .1), f(ut)))
    kassettenbruestung(g, w, s0, s1, YT + .01, YT + .98, 15, alt=.66, rosette=True)
    a, b = sorted((X(U0 - 1.9), X(U1 - .3)))
    flaeche(g, [(a, ZT - 3.0), (b, ZT - 3.0), (b, ZT - .38), (a, ZT - .38)], YT + .02, 'Platten', .8)
    zi = ZL - .40
    treppenlauf(g, X(uk), X(um1), ZT, zi, YU, (YU + YT) / 2, 20)
    treppenlauf(g, X(um0), X(ut), ZT, zi, (YU + YT) / 2, YT, 20)
    band = sorted([(f(u), y) for u, y in ((uk, YU), (um1, (YU + YT) / 2), (um0, (YU + YT) / 2), (ut, YT))])
    schraege(g, w, band, lambda t: [t.box(w, a, b, -.05, .34, 0, .30, faces='flrt', **k(.72)) for a, b in zip([v[0] for v in band], [v[0] for v in band][1:])])
    c = f(uk)
    g.box(w, c - .34, c + .34, YU - .1, YU + .62, 0, .42, **k(.7))
    a, b = sorted((X(um1), X(um0)))
    flaeche(g, [(a, ZT), (b, ZT), (b, zi), (a, zi)], (YU + YT) / 2 - .004, 'Platten', .8)
    a, b = sorted((X(ut), X(U1)))
    flaeche(g, [(a, ZT - .6), (b, ZT - .6), (b, zi), (a, zi)], YT + .012, 'Platten', .8)
    # Wange vor der Treppe mit zwei Kellerfenstern, am Ende Eckbau mit Bogennische
    v, h = sued(q, uk, U1, ZL)
    ym = (YU + YT) / 2
    nn = (float(v.n[0][0]), 0, float(v.n[0][1]))
    pt = lambda u, y, d=0.0: raum(v, h(u), y, d)
    ue = 53.4
    fenster_ = [Op(h(u), .95, YU + .55, YU + 2.25) for u in (48.0, 50.9)]
    for o in fenster_:
        g.sweep(ST, o.contour(v.ds) + [], [(.14, 0), (.14, .05), (0, .06), (0, -.30)], w=v, plane='v', closed=False, **k(.55))
        g.box(v, o.a, o.b, o.y0, o.y1, -.30, -.26, 'TuerDunkel', faces='f', **k(0))
        g.box(v, o.a - .18, o.b + .18, o.y0 - .14, o.y0, -.30, .09, **k(.6))
    s0, s1 = sorted((h(um1), h(ue)))
    g.panel(v, s0, s1, YU - .7, ym + .08, fenster_, mat=ST, age=.6, ash=1.0)
    g.poly(ST, [pt(um0, ym + .08), pt(ue, ym + .08), pt(ue, YT + .08), pt(ut, YT + .08)], n=nn, **k(.6, 1.0))
    g.poly(ST, [pt(uk, YU - .7), pt(um1, YU - .7), pt(um1, ym + .08), pt(uk, YU + .08)], n=nn, **k(.6, 1.0))
    kn = [(uk, YU), (um1, ym), (um0, ym), (ut, YT), (U1, YT)]
    pk = sorted([(h(u), y + .06) for u, y in kn])
    for a, b, n in ((uk + .02, um1, 3), (um1, um0, 1), (um0, ut, 3)):
        sa, sb = sorted((h(a), h(b)))
        schraege(g, v, pk, lambda t: kassettenbruestung(t, v, sa, sb, -.02, .96, n, alt=.68, tief=.38))
    for (a, ya), (b, yb) in zip(kn, kn[1:]):
        g.poly(ST, [pt(a, ya - .45, -.38), pt(b, yb - .45, -.38), pt(b, yb + .1, -.38), pt(a, ya + .1, -.38)], n=tuple(-x for x in nn), **k(.72, 1.0))
    e = Wand([(X(uk), ZL - .38), (X(uk), ZL)]) if q > 0 else Wand([(X(uk), ZL), (X(uk), ZL - .38)])
    g.rect(e, 0, e.L, YU - .7, YU + .1, 0, ST, **k(.65))
    s0, s1 = sorted((h(ue), h(U1)))
    m = (s0 + s1) / 2
    o = Op(m, 1.55, YU + .25, YU + 3.3, 'arch')
    g.panel(v, s0, s1, YU - .7, YT - .18, [o], d=.10, mat=ST, age=.55, ash=1.0)
    g.nische(v, o, .5, d=.10, mat='PutzCreme', **k(.5))
    bogenring_(g, v, o, .20, .10, .5)
    for a, b in ((s0, s0 + .45), (s1 - .45, s1)):
        g.box(v, a, b, YU - .5, YT - .40, .10, .20, faces='flr', **k(.55, 1.0))
    g.sweep(ST, [(s0, -.6), (s0, .10), (s1, .10), (s1, -.6)], [(0, YT - .42), (.12, YT - .40), (.12, YT - .30), (.20, YT - .24), (.30, YT - .18), (.32, YT - .05), (.28, YT), (-.5, YT + .01)], w=v, smooth=False, caps=True, **k(.66))
    for s, dreh in ((s0, 0), (s1, 1)):                               # Rücksprung des Eckbaus
        t = Wand([v.xz(s, -.02), v.xz(s, .10)]) if not dreh else Wand([v.xz(s, .10), v.xz(s, -.02)])
        g.rect(t, 0, t.L, YU - .7, YT - .3, 0, ST, **k(.6))
    kassettenbruestung(g, v, s0, s1, YT + .01, YT + .98, 1, alt=.66, rosette=True)
    # Außenseite am Ende der Terrassen
    aw = Wand([(X(U1), ZL + .10), (X(U1), 80.5)]) if q > 0 else Wand([(X(U1), 80.5), (X(U1), ZL + .10)])
    g.panel(aw, 0, aw.L, YU - 2.0, YT - .18, [], mat=ST, age=.7, ash=1.0)
    krone(g, aw, YT)
    kassettenbruestung(g, aw, 0, aw.L, YT + .01, YT + .98, 3, alt=.7)
    # untere Terrasse: Mauer mit niedriger Brüstung und Rohrgeländer, davor die Treppe zum Hangweg
    ub, uf = 37.0, 23.8
    uw, fu = sued(q, U0 + .3, ub + 1.4, ZU)
    g.panel(uw, 0, uw.L, BB, YU - .1, [], mat=ST, age=.78, ash=1.0)
    ow, fo = sued(q, ub + 1.4, U1, ZA)
    g.panel(ow, 0, ow.L, BB, YU - .1, [], mat=ST, age=.78, ash=1.0)
    for m_, a, b in ((uw, 0, uw.L), (ow, 0, ow.L)):
        g.sweep(ST, [(a, 0), (b, 0)], [(0, YU - .12), (.06, YU - .10), (.06, YU + .02), (0, YU + .06), (0, YU + .42), (.06, YU + .45), (.06, YU + .55), (.03, YU + .57), (-.38, YU + .57), (-.41, YU + .45), (-.35, YU + .43), (-.35, YU - .2)], w=m_, smooth=False, caps=True, **k(.76))
        if not lmlib.FLACH:
            n = max(2, int((b - a) / 2.2))
            for i in range(n + 1):
                x, z = m_.xz(a + .2 + (b - a - .4) * i / n, -.18)
                g.tube('Eisen', [(x, YU + .55, z), (x, YU + 1.02, z)], .018, 5, **k(0))
            g.tube('Eisen', [raum(m_, a + .1, YU + 1.02, -.18), raum(m_, b - .1, YU + 1.02, -.18)], .024, 6, **k(0))
    qe = Wand([(X(ub + 1.4), ZU), (X(ub + 1.4), ZA)])
    qe = qe if (qe.n[0][0] * -q) > 0 else Wand([(X(ub + 1.4), ZA), (X(ub + 1.4), ZU)])
    g.panel(qe, 0, qe.L, BB, YU + .0, [], mat=ST, age=.78, ash=1.0)
    # Plattenweg innen an der Brüstung und Querweg zur Treppe
    for a, b, z0, z1 in ((U0 + .5, 36.7, ZU - 2.1, ZU - .33), (38.5, U1 - .2, ZA - 2.1, ZA - .33), (36.7, 38.5, ZT + .1, ZU + 0.0)):
        c, d = sorted((X(a), X(b)))
        flaeche(g, [(c, z0), (d, z0), (d, z1), (c, z1)], YU + .03, 'Platten', .8)
    up, uq, yp = 29.5, 30.9, (YF + .1 + YU + .03) / 2                 # Podest in halber Höhe
    treppenlauf(g, X(uf), X(up), ZU, ZA - .35, YF + .1, yp, 14, alt=.85)
    treppenlauf(g, X(uq), X(ub), ZU, ZA - .35, yp, YU + .03, 14, alt=.85)
    a, b = sorted((X(up), X(uq)))
    flaeche(g, [(a, ZU), (b, ZU), (b, ZA - .35), (a, ZA - .35)], yp - .004, 'Platten', .85)
    wv, fw = sued(q, uf, ub + 1.4, ZA)
    p2 = lambda u, y, d=0.0: raum(wv, fw(u), y, d)
    n2 = (float(wv.n[0][0]), 0, float(wv.n[0][1]))
    g.poly(ST, [p2(uf, BB), p2(ub + 1.4, BB), p2(ub + 1.4, YU + .45), p2(ub, YU + .45), p2(uq, yp + .45), p2(up, yp + .45), p2(uf, YF + .55)], n=n2, **k(.8, 1.0))
    g.poly(ST, [p2(uf, YF - .5, -.35), p2(ub + 1.4, YU - .6, -.35), p2(ub + 1.4, YU + .45, -.35), p2(ub, YU + .45, -.35), p2(uq, yp + .45, -.35), p2(up, yp + .45, -.35), p2(uf, YF + .55, -.35)], n=tuple(-x for x in n2), **k(.8, 1.0))
    pk = sorted([(fw(uf), YF + .55), (fw(up), yp + .45), (fw(uq), yp + .45), (fw(ub), YU + .45), (fw(ub + 1.4), YU + .45)])
    schraege(g, wv, pk, lambda t: [t.box(wv, a, b, -.02, .12, -.40, .05, faces='flrtb', **k(.8)) for a, b in zip([v[0] for v in pk], [v[0] for v in pk][1:])])
    if not lmlib.FLACH:                                             # Rohrgeländer auf der Wange
        for (a, ya), (b, yb) in zip(pk, pk[1:]):
            g.tube('Eisen', [raum(wv, a, ya + .62, -.18), raum(wv, b, yb + .62, -.18)], .022, 5, **k(0))
            for i in range(max(1, int(abs(b - a) / 2.2))):
                f_ = (i + .5) / max(1, int(abs(b - a) / 2.2))
                c, y = a + (b - a) * f_, ya + (yb - ya) * f_
                g.tube('Eisen', [raum(wv, c, y + .10, -.18), raum(wv, c, y + .62, -.18)], .018, 5, **k(0))
    if q > 0:                                                       # zwei rote Bänke auf der unteren Terrasse
        for u in (31.0, 34.6):
            v = Wand([(X(u - .95), 91.55), (X(u + .95), 91.55)])
            g.box(v, 0, 1.9, YU + .42, YU + .47, -.40, 0, 'TuerRot', **k(0))
            for a in (.25, 1.65):
                g.box(v, a - .07, a + .07, YU, YU + .42, -.36, -.04, **k(.7))
    e = Wand([(X(uf), ZA - .35), (X(uf), ZA)]) if q > 0 else Wand([(X(uf), ZA), (X(uf), ZA - .35)])
    e = e if e.n[0][0] * q < 0 else Wand([e.xz(e.L, 0), e.xz(0, 0)])
    g.rect(e, 0, e.L, BB, YF + .6, 0, ST, **k(.8))


def austritt(g):
    """kleiner Platz über der Ufermauer: sieben Steinpfosten mit Rohrgeländer, Mauerkrone fällt nach beiden Seiten"""
    zf = lambda x: 116.0 + .117 * x
    X0, X1, r = -10.3, 9.8, 3.4
    y0, y1, yk = -40.8, -33.90, -35.15
    p = lambda x, d=0.0: (x, zf(x) + .10 + d)
    w = Wand([p(X0 - r), p(X1 + r)])
    s = lambda x: (x - X0 + r) * w.L / (X1 - X0 + 2 * r)
    nn = (float(w.n[0][0]), 0, float(w.n[0][1]))
    f = lambda x, y, d=0.0: raum(w, s(x), y, d)
    g.poly(ST, [f(X0 - r, y0), f(X1 + r, y0), f(X1 + r, yk), f(X1, y1), f(X0, y1), f(X0 - r, yk)], n=nn, **k(.85, 1.0))
    g.poly(ST, [f(X0 - r, y0, -.42), f(X1 + r, y0, -.42), f(X1 + r, yk, -.42), f(X1, y1, -.42), f(X0, y1, -.42), f(X0 - r, yk, -.42)], n=(-nn[0], 0, -nn[2]), **k(.85, 1.0))
    pk = [(s(X0 - r), yk), (s(X0), y1), (s(X1), y1), (s(X1 + r), yk)]
    S_ = [q[0] for q in pk]
    schraege(g, w, pk, lambda t: [t.sweep(ST, [(a, 0), (b, 0)], [(0, -.06), (.08, -.03), (.10, .10), (.06, .16), (-.46, .17), (-.50, .10), (-.42, -.04), (-.42, -.7)], w=w, smooth=False, caps=True, **k(.9)) for a, b in zip(S_, S_[1:])])
    hinten = Wand([(X0, 113.0 + .111 * X0), (X1, 113.0 + .111 * X1)])
    for v, T, d0, yf, h, br, alt in ((w, [s(x) for x in np.linspace(X0 + .35, X1 - .35, 8)], -.42, y1 + .16, 1.0, .26, .92), (hinten, np.linspace(.35, hinten.L - .35, 8), -.40, y1 + .01, .92, .22, .45)):
        for c in T:
            g.sweep(ST, [(c - br, d0), (c - br, .06), (c + br, .06), (c + br, d0)], [(.03, yf), (.03, yf + .14), (0, yf + .18), (0, yf + h - .16), (.05, yf + h - .14), (.06, yf + h - .03), (.02, yf + h), (-br - .01, yf + h + .02)], w=v, closed=True, smooth=False, **k(alt))
        for a, b in zip(T, T[1:]):
            for y in (.26, .56, .82):
                g.tube('Eisen', [raum(v, a + br - .02, yf + y, d0 / 2 + .02), raum(v, b - br + .02, yf + y, d0 / 2 + .02)], .024, 5, **k(0))
    c, d = (X0, zf(X0) - .3), (X1, zf(X1) - .3)
    flaeche(g, [c, d, (X1, 112.65 + .111 * X1), (X0, 112.65 + .111 * X0)], y1 + .02, 'Kies', .7)


def kollision(g):
    R = lambda x0, x1, z0, z1: ecke_z([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    fl = lambda P, *y: g.col.extend([tuple(map(float, (P[i][0], y[i], P[i][1]))) for i in (0, 1, 2, 0, 2, 3)])
    O = [(CX + u, z) for u, z in BA]
    for P in ([(CX - U0, ZT - .3)] + [(CX - u, z) for u, z in BA], O[::-1] + [(CX + U0, ZT - .3)]):
        U = offen(P, 1.3)
        I = offen(P, -.40)
        for i in range(len(P) - 1):
            fl([P[i], P[i + 1], U[i + 1], U[i]], YT, YT, BB, BB)
            g.kol(ecke_z([P[i], P[i + 1], I[i + 1], I[i]]), YT - .4, YT + 1.02)
    x0, x1 = CX - PX_, CX + PX_
    g.kol(R(x0 - .15, x1 + .15, 96.6, PV + .15), BB - 1, YB_)
    g.kol(R(x0, x1, 97.0, PR_), YB_, YD)
    g.kol(R(x0, x1, PR_, PS + .36), YE, YD + .005)
    for a, b, c, d in ((x0, x1, PS - .1, PS + .36), (x0, x0 + .45, 97.5, PS), (x1 - .45, x1, 97.5, PS)):
        g.kol(R(a, b, c, d), YD, YD + 1.03)
    for c in (-4.88, -2.06, 2.06, 4.88):
        g.kol(R(CX + c - .38, CX + c + .38, PS - .38, PS + .38), YB_, YE)
    zb, rb = PV - 1.6, 4.5
    a0 = math.acos((PV + .1 - zb) / rb)
    g.kol(ecke_z([(CX + rb * math.sin(t), zb + rb * math.cos(t)) for t in np.linspace(-a0, a0, 9)]), -34.0, YB_ - 1.75)
    for q in (-1, 1):
        X = lambda u: CX + q * u
        xx = lambda a, b: sorted((X(a), X(b)))
        g.kol(R(*xx(U0 - .6, 53.2), ZT - .45, ZT), YU - .7, YT + .98)
        ym = (YU + YT) / 2
        zi = ZL - .4
        for a, b, ya, yb in ((38.4, 45.2, YU, ym), (45.2, 46.6, ym, ym), (46.6, 53.2, ym, YT), (53.2, U1, YT, YT)):
            fl([(X(a), ZT - .5), (X(b), ZT - .5), (X(b), zi), (X(a), zi)], ya, yb, yb, ya)
            for z in (zi, ZL):
                fl([(X(a), z), (X(b), z), (X(b), z), (X(a), z)], YU - .7, YU - .7, yb + .98, ya + .98)
            fl([(X(a), zi), (X(b), zi), (X(b), ZL), (X(a), ZL)], ya + .98, yb + .98, yb + .98, ya + .98)
        g.kol(R(*xx(U1 - .4, U1), 80.5, ZL + .1), YU - 2, YT + .98)
        g.kol(R(*xx(U0 + .3, 36.9), ZU - .35, ZU), BB, YU + .57)
        g.kol(R(*xx(38.4, U1), ZA - .35, ZA), BB, YU + .57)
        yp = (YF + .1 + YU + .03) / 2
        for a, b, ya, yb in ((23.8, 29.5, YF + .1, yp), (29.5, 30.9, yp, yp), (30.9, 37.0, yp, YU + .03)):
            fl([(X(a), ZU), (X(b), ZU), (X(b), ZA - .35), (X(a), ZA - .35)], ya, yb, yb, ya)
        fl([(X(23.8), ZA), (X(38.4), ZA), (X(38.4), ZA), (X(23.8), ZA)], BB, BB, YU + .5, YF + .6)
    zf = lambda x: 116.1 + .117 * x
    X0, X1 = -10.3, 9.8
    g.kol(ecke_z([(X0, zf(X0)), (X1, zf(X1)), (X1, zf(X1) - .46), (X0, zf(X0) - .46)]), -40.8, -32.8)
    fl([(X0, zf(X0) - .4), (X1, zf(X1) - .4), (X1, 112.65 + .111 * X1), (X0, 112.65 + .111 * X0)], *[-33.88] * 4)


def bau():
    g = Geo()
    bastion(g)
    portikus(g)
    for q in (-1, 1):
        terrassenmauern(g, q)
    austritt(g)
    kollision(g)
    return g
