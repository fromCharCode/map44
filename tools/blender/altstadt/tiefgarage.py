"""Tiefgaragenzufahrt zwischen Salzgasse und Albertinum: dunkler Granitrahmen von 61 m Länge, überdachte Rampe, zwei gläserne Eingänge.

Rahmenlinie, Dächer und Höhen aus dem Oberflächenmodell, Gliederung aus Fotos. W läuft auf der Rahmenachse von Süden nach Norden, d zeigt zum
Albertinum, die Rampe liegt auf der Seite der Salzgasse (d < 0). Der Boden fällt von 0,87 im Süden auf 0,12 im Norden.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from akademielib import schrift

OX, OZ, OY = 957.5, -129.0, 0.0
INFO = {"file": "tiefgarage.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 20.0, "zelle": 24.0, "boden": .9,
        "notes": "Tiefgaragenzufahrt an der Salzgasse: Granitrahmen, Rampe, Glaseingänge; Lage und Höhen aus dem Oberflächenmodell, Gliederung aus Fotos."}
ANSICHTEN = {}
W = Wand([(978.0 - OX, -106.6 - OZ), (937.0 - OX, -152.0 - OZ)])
L = W.L
GR = 'GranitDunkel'
ST = 'Eisen'
boden = lambda s: .87 - .0122 * s
rampe = lambda s: min(.874, .874 - .150 * (s + .35))
R0, R1 = -6.55, -.62                                               # lichte Breite der Rampe
SE = 24.6                                                          # Rolltor am Ende der Rampe


def r3(s, y, d):
    x, z = W.xz(s, d)
    return (x, y, z)


def klotz(g, s0, s1, y0, y1, d0, d1, mat=GR, unten=False, **k):
    k = k or dict(age=.25, ash=0)
    schacht(g, W, s0, s1, y0, y1, d0, d1, mat, **k)
    if unten:
        g.poly(mat, [r3(s0, y0, d0), r3(s1, y0, d0), r3(s1, y0, d1), r3(s0, y0, d1)], n=(0, -1, 0), **k)


def rahmen(g):
    klotz(g, 0, L, 5.20, 6.20, -.42, .42, unten=True)
    for a, b in ((0, 1.15), (6.95, 8.65), (34.0, 35.1), (50.0, 51.3), (L - 1.3, L)):
        klotz(g, a, b, boden(b) - .8, 5.22, -.42, .42)
    klotz(g, 8.60, 21.9, boden(22) - .8, 5.22, -.42, .10)          # Rückwand des südlichen Eingangs
    vor, g.grp = g.grp, 'nah'                                      # Ankerdorne der Platten
    for a, b in ((0, 1.15), (6.95, 8.65), (50.0, 51.3), (L - 1.3, L)):
        for y in np.arange(1.2, 5.1, 1.0):
            for s in (a + .15, b - .15):
                g.scheibe(W, s, y, [(.022, .42), (.022, .428), (0, .43)], 8, 'Edelstahl', **N0)
    g.grp = vor


def eingang(g, a, b, d1, yt, y0, y1=None):
    """Glaskörper am Rahmen: Stirn aus grün hinterlegtem Glas, Längsseite mit Tür und klaren Scheiben"""
    y1 = yt if y1 is None else y1
    d0 = .40
    yu = min(boden(a), boden(b)) - .5
    yo = lambda s: yt + (y1 - yt) * (s - a) / (b - a)
    # südliche Stirn, vier liegende Tafeln
    n = 4
    for i in range(n):
        u, v = y0 + (yt - y0) * i / n + .02, y0 + (yt - y0) * (i + 1) / n - .02
        q = Wand([W.xz(a, d0), W.xz(a, d1)]) if False else Wand([W.xz(a, d1), W.xz(a, d0)])
        q = q if q.n[0] @ (W.t[0] * -1) > 0 else Wand([W.xz(a, d0), W.xz(a, d1)])
        flaeche_(g, q, 0, q.L, u, v, 0, .03, 'GlasGruen')
    flaeche_(g, q, 0, q.L, yu, y0 + .02, 0, .02, GR)
    flaeche_(g, q, 0, q.L, y0, yt, -.02, 0, ST)
    haus_p(g, q, q.L * .42, yt - 1.18)
    # nördliche Stirn
    z = Wand([W.xz(b, d0), W.xz(b, d1)])
    z = z if z.n[0] @ W.t[0] > 0 else Wand([W.xz(b, d1), W.xz(b, d0)])
    o = Op(z.L / 2, z.L - .16, y0 + .08, y1 - .22)
    g.raum = 4
    g.fenster(z, o, .06, frame=None, mat=ST, cols=2, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=ST, **N0)
    g.panel(z, 0, z.L, yu, y1, [o], 0, ST, **N0)
    # Längsseite: erste Tafel grün, dann die Tür, danach Scheiben im Rahmen
    e = Wand([W.xz(a, d1), W.xz(b, d1)])
    e = e if e.n[0] @ W.n[0] > 0 else Wand([W.xz(b, d1), W.xz(a, d1)])
    m = lambda s: s - a
    for i in range(n):
        u, v = y0 + (yt - y0) * i / n + .02, y0 + (yt - y0) * (i + 1) / n - .02
        flaeche_(g, e, m(a), m(a) + 1.6, u, min(v, yo(a + 1.6) - .02), 0, .03, 'GlasGruen')
    haus_p(g, e, .8, yt - 1.18)
    ops, k = [], max(3, int((b - a - 1.8) / 1.65))
    st = (b - a - 1.8) / k
    for i in range(k):
        s = m(a) + 1.7 + st * (i + .5)
        tuer = i == 1
        o = Op(s, st - .10, boden(a + s) + .04 if tuer else y0 + .08, min(yo(a + s - st / 2), yo(a + s + st / 2)) - .24)
        g.fenster(e, o, .06, frame=None, mat=ST, cols=2 if tuer else 1, rows=2 if tuer else 1, bar=.05, rahmen=.05, glas='GlasHaus', holz=ST, **N0)
        ops.append(o)
        if tuer:
            for x in (-.12, .12):
                g.tube('Edelstahl', [_p(e, s + x, y, .05) for y in (boden(a + s) + .75, boden(a + s) + 1.65)], .016, 6, **N0)
    g.raum = 0
    unterteilt(g, e, 0, e.L, yu, yo, a, ops)
    # Dach mit schmaler Blechkante
    P = [(a - .06, d0 - .3), (a - .06, d1 + .06), (b + .06, d1 + .06), (b + .06, d0 - .3)]
    g.poly('BlechDunkel', [r3(s, yo(min(max(s, a), b)) + .10, d) for s, d in P], n=(0, 1, 0), **N0)
    for (s0, da), (s1, db) in zip(P, P[1:]):
        n_ = np.array([db - da, 0.0, 0.0])
        ya, yb = yo(min(max(s0, a), b)), yo(min(max(s1, a), b))
        t = np.array(W.t[0]) * np.sign(s0 + s1 - a - b) if abs(s1 - s0) < .01 else np.array(W.n[0])
        g.poly('BlechDunkel', [r3(s0, ya - .10, da), r3(s1, yb - .10, db), r3(s1, yb + .10, db), r3(s0, ya + .10, da)], n=(t[0], 0, t[1]), **N0)
    g.poly('PutzHell', [r3(s, yo(min(max(s, a), b)) - .10, d) for s, d in P], n=(0, -1, 0), **N0)
    g.col += [r3(*q) for q in ((a, yu, d1), (b, yu, d1), (b, yt, d1), (a, yu, d1), (b, yt, d1), (a, yt, d1), (a, yu, d0), (a, yu, d1), (a, yt, d1), (a, yu, d0), (a, yt, d1), (a, yt, d0),
                               (b, yu, d1), (b, yu, d0), (b, yt, d0), (b, yu, d1), (b, yt, d0), (b, yt, d1))]


def _p(w, s, y, d):
    x, z = w.xz(s, d)
    return (x, y, z)


def flaeche_(g, w, s0, s1, y0, y1, d0, d1, mat):
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces='flrtb', **N0)


def unterteilt(g, w, s0, s1, yu, yo, a, ops):
    """Rahmenfläche um die Scheiben; die Oberkante folgt dem geneigten Dach"""
    K = [s0] + [e for o in sorted(ops, key=lambda o: o.c) for e in (o.a, o.b)] + [s1]
    n = (w.n[0][0], 0, w.n[0][1])
    q = lambda u, v, y0, ya, yb: g.poly(ST, [_p(w, u, y0, 0), _p(w, v, y0, 0), _p(w, v, yb, 0), _p(w, u, ya, 0)], n=n, **N0)
    for u, v in zip(K[::2], K[1::2]):
        q(u, v, yu, yo(a + u), yo(a + v))
    for o in ops:
        q(o.a, o.b, yu, o.y0, o.y0)
        q(o.a, o.b, o.y1, yo(a + o.a), yo(a + o.b))


def haus_p(g, w, s, y):
    """Parkhauszeichen: P unter einem Dachwinkel"""
    b = 'FlaggeWeiss'
    d0, d1 = .03, .042
    flaeche_(g, w, s - .19, s - .10, y, y + .60, d0, d1, b)
    R = [(s - .10 + .20 * math.sin(t) * 1.15, y + .42 + .18 * math.cos(t)) for t in np.linspace(0, math.pi, 12)]
    I = [(s - .10 + .115 * math.sin(t) * 1.15, y + .42 + .095 * math.cos(t)) for t in np.linspace(0, math.pi, 12)]
    n = (w.n[0][0], 0, w.n[0][1])
    for (p, q), (u, v) in zip(zip(R, R[1:]), zip(I, I[1:])):
        g.poly(b, [_p(w, x, h, d1) for x, h in (p, q, v, u)], n=n, **N0)
    for k in (-1, 1):
        g.poly(b, [_p(w, s - .02 + k * x, h, d1) for x, h in ((0, y + .88), (.40, y + .70), (.40, y + .61), (0, y + .79))], n=n, **N0)


def rampenbau(g):
    """Fahrbahn, Seitenwände, Rolltor; das Gelände ist hier ausgeschnitten"""
    S = np.linspace(-.35, SE + .3, 12)
    for a, b in zip(S, S[1:]):
        g.poly('Fahrbahn', [r3(a, rampe(a), R0), r3(b, rampe(b), R0), r3(b, rampe(b), R1), r3(a, rampe(a), R1)], n=(0, 1, 0), age=.3, ash=0)
    yt = lambda s: boden(s) + .42
    for d0, d1, dz in ((R0 - .25, R0, 1), (R1, R1 + .20, -1)):     # niedrige helle Wände, innen bis zur Fahrbahn
        n = np.array(W.n[0])
        for a, b in zip(S, S[1:]):
            i, o = (d1, d0) if dz > 0 else (d0, d1)
            g.poly('PutzHell', [r3(a, rampe(a) - .1, i), r3(b, rampe(b) - .1, i), r3(b, yt(b), i), r3(a, yt(a), i)], n=(n[0] * dz, 0, n[1] * dz), age=.2, ash=0)
            g.poly('PutzHell', [r3(a, boden(a) - 1.0, o), r3(b, boden(b) - 1.0, o), r3(b, yt(b), o), r3(a, yt(a), o)], n=(-n[0] * dz, 0, -n[1] * dz), age=.2, ash=0)
            g.poly('SteinHell', [r3(a, yt(a), d0), r3(b, yt(b), d0), r3(b, yt(b), d1), r3(a, yt(a), d1)], n=(0, 1, 0), age=.2, ash=0)
        s = float(S[0])
        t = -np.array(W.t[0])
        g.poly('PutzHell', [r3(s, -.4, d0), r3(s, -.4, d1), r3(s, yt(s), d1), r3(s, yt(s), d0)], n=(t[0], 0, t[1]), age=.2, ash=0)
    # Handlauf auf der Seite der Gasse
    vor, g.grp = g.grp, 'nah'
    d = R0 - .12
    for h in (.35, .62):
        g.tube('Edelstahl', [r3(s, yt(s) + h, d) for s in S], .02, 6, **N0)
    for s in np.arange(float(S[0]) + .1, SE, 1.8):
        g.tube('Edelstahl', [r3(s, yt(s) - .02, d), r3(s, yt(s) + .62, d)], .016, 6, **N0)
    g.grp = vor
    # Rolltor unter dem zweiten Dach
    q = Wand([W.xz(SE, R0), W.xz(SE, R1)])
    q = q if q.n[0] @ (W.t[0] * -1) > 0 else Wand([W.xz(SE, R1), W.xz(SE, R0)])
    y0, y1 = rampe(SE), rampe(SE) + 2.35
    for i in range(12):
        u = y0 + (y1 - y0) * i / 12
        flaeche_(g, q, .35, q.L - .35, u + .01, u + (y1 - y0) / 12, -.12, -.09 - .012 * (i % 2), 'BlechDunkel')
    flaeche_(g, q, .35, q.L - .35, y0, y1, -.14, -.125, ST)
    for a, b, u, v in ((0, .35, y0 - .2, y1), (q.L - .35, q.L, y0 - .2, y1), (0, q.L, y1, boden(SE) + .45)):
        flaeche_(g, q, a, b, u, v, -.3, 0, 'PutzHell')
    klotz(g, SE, SE + .5, -.6, boden(SE) + .47, R0 - .25, R1 + .2, 'PutzHell')
    # Durchfahrtshöhe und Verbotszeichen am Sturzbalken
    klotz(g, 9.0, 9.18, 2.25, 2.62, R0 + .3, R1 - .3, 'BlechWeiss', unten=True, age=0, ash=0)
    v = Wand([W.xz(8.99, R0), W.xz(8.99, R1)])
    v = v if v.n[0] @ (W.t[0] * -1) > 0 else Wand([W.xz(8.99, R1), W.xz(8.99, R0)])
    for s in (v.L * .3, v.L * .7):
        g.scheibe(v, s, 2.43, [(.27, 0), (.27, .02), (.24, .025), (0, .026)], 20, 'TafelRot', **N0)
        flaeche_(g, v, s - .17, s + .17, 2.39, 2.47, .02, .034, 'FlaggeWeiss')
    for d in (R0 + .4, R1 - .4):
        g.tube(ST, [r3(9.09, 2.6, d), r3(9.09, 4.2, d)], .03, 6, **N0)
    K = []
    for a, b in ((-1.9, -.35), (-.35, SE + .3)):
        K += [r3(a, rampe(a), R0), r3(b, rampe(b), R0), r3(b, rampe(b), R1), r3(a, rampe(a), R0), r3(b, rampe(b), R1), r3(a, rampe(a), R1)]
    for d in (R0 - .12, R1 + .1):
        a, b = -.3, SE
        K += [r3(a, -3.5, d), r3(b, -3.5, d), r3(b, 1.7, d), r3(a, -3.5, d), r3(b, 1.7, d), r3(a, 1.7, d)]
    for d0, d1 in ((R0 - 1.6, R0 - .12), (R1 + .1, .9)):               # begehbarer Rand: das Kollisionsraster ist unter der Rampe abgesenkt
        a, b = -1.5, SE + 1.5
        K += [r3(a, boden(a), d0), r3(b, boden(b), d0), r3(b, boden(b), d1), r3(a, boden(a), d0), r3(b, boden(b), d1), r3(a, boden(a), d1)]
    K += [r3(SE, -3.5, R0), r3(SE, -3.5, R1), r3(SE, 1.4, R1), r3(SE, -3.5, R0), r3(SE, 1.4, R1), r3(SE, 1.4, R0)]
    g.col += K


def daecher(g):
    """zwei geneigte Glasdächer auf Stahlrahmen über der Rampe"""
    for a, b, ya, yb in ((-.95, 13.9, 4.78, 3.98), (14.1, 25.8, 2.92, 3.70)):
        y = lambda s: ya + (yb - ya) * (s - a) / (b - a)
        da, db = R0 - .30, -.46
        n = max(3, round((b - a) / 2.45))
        X = np.linspace(a, b, n + 1)
        for u, v in zip(X, X[1:]):
            for e, f in ((da, (da + db) / 2), ((da + db) / 2, db)):
                g.poly('GlasMatt', [r3(u + .02, y(u) + .02, e + .02), r3(v - .02, y(v) + .02, e + .02), r3(v - .02, y(v) + .02, f - .02), r3(u + .02, y(u) + .02, f - .02)], n=(0, 1, 0), **N0)
                g.poly('GlasMatt', [r3(u + .02, y(u) + .005, e + .02), r3(v - .02, y(v) + .005, e + .02), r3(v - .02, y(v) + .005, f - .02), r3(u + .02, y(u) + .005, f - .02)], n=(0, -1, 0), **N0)
        def traeger(p, q, h, br):                                  # Kastenprofil zwischen zwei Punkten (s, d)
            (s0, d0), (s1, d1) = p, q
            t = np.array([s1 - s0, d1 - d0]) / math.hypot(s1 - s0, d1 - d0) * br / 2
            m = (-t[1], t[0])
            A = [(s0 + m[0], d0 + m[1]), (s1 + m[0], d1 + m[1]), (s1 - m[0], d1 - m[1]), (s0 - m[0], d0 - m[1])]
            for (p0, p1), k in zip(zip(A, A[1:] + A[:1]), range(4)):
                c = ((p0[0] + p1[0]) / 2 - (s0 + s1) / 2, (p0[1] + p1[1]) / 2 - (d0 + d1) / 2)
                nn = np.array(W.t[0]) * c[0] + np.array(W.n[0]) * c[1]
                nn = nn / np.linalg.norm(nn)
                g.poly(ST, [r3(p0[0], y(p0[0]) - h, p0[1]), r3(p1[0], y(p1[0]) - h, p1[1]), r3(p1[0], y(p1[0]), p1[1]), r3(p0[0], y(p0[0]), p0[1])], n=(nn[0], 0, nn[1]), **N0)
            g.poly(ST, [r3(p0, y(p0) - h, p1) for p0, p1 in A], n=(0, -1, 0), **N0)
        for u in X:
            u = min(max(u, a + .06), b - .06)
            traeger((u, da), (u, db), .26, .10)
        for d in (da + .06, (da + db) / 2, db - .06):
            traeger((a, d), (b, d), .20, .10)
        for u in X[::2] if n > 4 else X:                           # Stützen auf der Seite der Gasse
            u = min(max(u, a + .3), b - .3)
            klotz(g, u - .07, u + .07, boden(u) + .3, y(u) - .15, R0 - .19, R0 - .05, ST, age=0, ash=0)
            klotz(g, u - .07, u + .07, boden(u) + .3, y(u) - .15, R1 + .03, R1 + .17, ST, age=0, ash=0)
    # Einfahrtsschild quer vor dem ersten Dach
    q = Wand([W.xz(-1.0, R0 - .2), W.xz(-1.0, R1 + .1)])
    q = q if q.n[0] @ (W.t[0] * -1) > 0 else Wand([W.xz(-1.0, R1 + .1), W.xz(-1.0, R0 - .2)])
    flaeche_(g, q, .2, q.L - .2, 3.45, 4.32, .0, .10, 'TafelBlau')
    schacht(g, q, .2, q.L - .2, 3.45, 4.32, -.02, .0, 'BlechDunkel', **N0)
    schrift(g, q, q.L * .47, 3.70, .40, 'EINFAHRT', .102, 'FlaggeWeiss', dick=.16, alt=0)
    vor, g.grp = g.grp, 'main'
    haus_p(g, um_(q, .07), 1.0, 3.50)
    g.grp = vor


def um_(w, d):
    return Wand([w.xz(0, d), w.xz(w.L, d)])


def beiwerk(g):
    """Lichtstelen, Betonbänke und die Tafel mit dem Stadtplan auf der Seite des Albertinums"""
    for s in (12.0, 24.0, 36.0, 48.0, 60.0):
        y = boden(s) - .02
        klotz(g, s - .10, s + .10, y - .4, y + 3.6, 4.30, 4.50, 'Edelstahl', age=0, ash=0)
        klotz(g, s - .10, s + .10, y + 3.6, y + 5.35, 4.30, 4.50, 'Milchglas', age=0, ash=0)
        klotz(g, s - .11, s + .11, y + 5.35, y + 5.40, 4.29, 4.51, 'Edelstahl', age=0, ash=0)
        ring = [W.xz(s + i * .1, 4.4 + j * .1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g.kol(ring if flaeche2(ring) < 0 else ring[::-1], y - .4, y + 5.4)
    for s in (17.5, 20.3, 23.1):
        y = boden(s) - .03
        klotz(g, s, s + 1.9, y + .10, y + .47, 5.6, 6.15, 'BetonHell', unten=True, age=.35, ash=0)
        klotz(g, s + .15, s + 1.75, y - .3, y + .12, 5.68, 6.07, 'BetonHell', age=.6, ash=0)
        ring = [W.xz(*q) for q in ((s, 5.6), (s + 1.9, 5.6), (s + 1.9, 6.15), (s, 6.15))]
        g.kol(ring if flaeche2(ring) < 0 else ring[::-1], y - .3, y + .47)
    y = boden(3) - .02
    klotz(g, 2.6, 2.72, y - .3, y + 1.95, 1.7, 2.2, 'BlechDunkel', age=0, ash=0)
    klotz(g, 2.585, 2.735, y + 1.05, y + 1.72, 1.76, 2.14, 'FlaggeWeiss', age=0, ash=0)


def kollision(g):
    for a, b in ((0, 1.15), (6.95, 21.9), (34.0, 35.1), (50.0, 51.3), (L - 1.3, L)):
        ring = [W.xz(*q) for q in ((a, -.42), (b, -.42), (b, .42), (a, .42))]
        g.kol(ring if flaeche2(ring) < 0 else ring[::-1], -1.5, 6.2)


def bau():
    g = Geo()
    rahmen(g)
    eingang(g, 8.65, 21.9, 3.32, 4.85, boden(8.65) + .0)
    eingang(g, 51.3, 59.7, 3.30, 4.75, boden(51.3) + .0, 3.75)
    rampenbau(g)
    daecher(g)
    beiwerk(g)
    kollision(g)
    return g


def strahler():
    return []


def loch():
    """Umriss des Geländeausschnitts für GELAENDE["loecher"]"""
    return [[round(x + OX, 2), round(z + OZ, 2)] for x, z in (W.xz(*q) for q in ((-.35, R0 - .12), (SE + .25, R0 - .12), (SE + .25, R1 + .1), (-.35, R1 + .1)))]
