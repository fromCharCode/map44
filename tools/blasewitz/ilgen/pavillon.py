"""Holzpavillon der Villa Ilgen an der Prellerstraße: baut pavillon.glb mit drei Stufen und Kollision.

Achsen: x längs der Prellerstraße nach Nordosten, y über dem Boden des Pavillons, z zum Garten. Der Bau ist auf allen vier Seiten gleich: Eckstützen,
je Seite zwei Stützenpaare, Gebälk mit Zahnschnitt, Zwerchgiebel mit gezacktem Rundbogen und Hängezapfen, darüber Tambour und geschweifte Zinkhaube.
Vorlage: Pavillon Loschwitzer Straße 37 Prellerstraße Blasewitz.JPG (Brücke-Osteuropa, CC0), Lage nach DOP 2009 und 2015."""
import math
import os
import sys

from bauteile import *  # noqa: F401,F403

ROT, INNEN, BLEI, NAHT = "Glatt#5c2226", "Glatt#2f1716", "Glatt#808c92", "Glatt#66727a"
LAUF = (0.642, -0.767)
A = 1.90                                                    # Achse der Eckstützen
XP = (0.61, 0.875)                                          # Achsen der Stützenpaare
YB, YG, YR = 1.86, 2.30, 3.25                               # Unterkante Gebälk, Rinne, First der Zwerchdächer
AUS = A + 0.22                                              # Dachkante
TA, YT = 1.15, 2.95                                         # halbe Breite und Fuß des Tambours
STEIL = (YR - 2.28) / 1.30
BREITER = 1.10                                              # Grundriss gegenüber den Maßen im Quelltext, am Foto abgeglichen
F0 = st(0.4, 0.0)


def stuetze(n, x, z, y1, s, b=0.0575):
    """Vierkantstütze mit gebrochenen Kanten zwischen Fuß und Kopf"""
    Q = lambda r, y, f=0.0: [v(x + a, y, z + c) for a, c in ((-r + f, r), (r - f, r), (r, r - f), (r, -r + f), (r - f, -r), (-r + f, -r), (-r, -r + f), (-r, r - f))]          # noqa: E731
    if s:
        P = [[v(x + a * b, y, z + c * b) for a, c in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for y in (0, y1)]
        for i in range(4):
            j = (i + 1) % 4
            n.vieleck(ROT, [P[0][i], P[0][j], P[1][j], P[1][i]], F0)
        return
    f = 0.020
    n.quader(ROT, (x, 0.09, z), (2 * b + 0.056, 0.18, 2 * b + 0.056), farbe=F0, ohne=("-y",))
    L = [Q(b + 0.028, 0.18, 0.001), Q(b, 0.215, 0.001), Q(b, 0.30, 0.001), Q(b, 0.32, f), Q(b, y1 - 0.34, f), Q(b, y1 - 0.32, 0.001), Q(b, y1, 0.001)]
    for p, q in zip(L[:-1], L[1:]):
        for i in range(8):
            j = (i + 1) % 8
            if np.linalg.norm(q[i] - q[j]) + np.linalg.norm(p[i] - p[j]) > 0.01:
                n.vieleck(ROT, [p[i], p[j], q[j], q[i]], F0)
    for k in (0.30, y1 - 0.40):                             # Kerben über dem Fuß und unter dem Kopf
        n.quader(INNEN, (x, k - 0.03, z), (2 * b + 0.003, 0.014, 2 * b + 0.003), farbe=F0)


def beidseits(n, P, innen=INNEN, stoff=BLEI):
    """Dachfläche aus Zink, darunter die Schalung"""
    P = [np.asarray(p, float) for p in P]
    n.vieleck(stoff, P, F0)
    n.vieleck(innen, P[::-1], st(0.4, 0.0, 0.55))


def seite(s):
    """eine der vier Seiten, Ansicht von +z"""
    n = Netz()
    R = Rahmen((0, A), (1, 0))
    b = 0.0575
    stuetze(n, A, A, YB, s)
    for x in XP:
        for sg in (-1, 1):
            stuetze(n, sg * x, A, YB, s)
    # Gebälk, in der Mitte nur der Riegel unter dem Bogen
    for x0, x1 in ((-A - b, -0.80), (0.80, A - b)):
        block(n, ROT, R, x0, x1, YB, YB + 0.17, b, F0, b)
        n.vieleck(ROT, [R.p(x0, YB, b), R.p(x1, YB, b), R.p(x1, YB, -b), R.p(x0, YB, -b)], F0)
        n.vieleck(ROT, [R.p(x1, YB, b), R.p(x0, YB, b), R.p(x0, YB + 0.40, b), R.p(x1, YB + 0.40, b)], st(0.4, 0.0, 0.7))
        block(n, ROT, R, x0 - (0.02 if x0 < 0 else 0), x1 + (0.02 if x0 > 0 else 0), YB + 0.17, YB + 0.26, b + 0.020, F0)
        if s == 0:
            zahnschnitt(n, ROT, R.p(x0 - 0.05, YB + 0.26, -b - 0.02), R.p(x1, YB + 0.26, -b - 0.02), R.a, 0.052, 0.050, 0.045, 0.060, F0)
        block(n, ROT, R, x0 - (0.02 if x0 < 0 else 0), x1, YB + 0.26, YB + 0.32, b + 0.024, F0)
        block(n, ROT, R, x0 - (0.10 if x0 < 0 else 0), x1 + (0.10 if x0 > 0 else 0), YB + 0.32, YB + 0.36, b + 0.10, F0)
        g0, g1 = (-AUS, -0.98) if x0 < 0 else (0.98, AUS)
        block(n, BLEI, R, g0, g1, YB + 0.36, YG, AUS - A, F0)
    block(n, ROT, R, -0.80, 0.80, YB + 0.02, YB + 0.13, b, F0, b)
    n.vieleck(ROT, [R.p(0.80, YB + 0.02, b), R.p(-0.80, YB + 0.02, b), R.p(-0.80, YB + 0.13, b), R.p(0.80, YB + 0.13, b)], F0)
    # Zwerchgiebel: Bogenfeld mit gezacktem Rand
    yk, r = YB + 0.13, 0.605
    k = (45, 10, 6)[s]
    w = np.linspace(0, math.pi, k + 1)
    ri = [r - (0.026 if s == 0 and i % 3 else 0) for i in range(k + 1)]
    dachlinie = lambda x: 2.28 + STEIL * (1.30 - abs(x)) - 0.05          # noqa: E731
    I = [(q * math.cos(a), yk + q * math.sin(a)) for q, a in zip(ri, w)]
    aussen = []
    for a in w:                                             # Strahl vom Bogenmittelpunkt bis zur Dachlinie oder zum Stützenpaar
        c, z_ = math.cos(a), math.sin(a)
        t = [(dachlinie(0) - yk) / (z_ + STEIL * abs(c))]
        if abs(c) > 1e-6:
            t.append(0.93 / abs(c))
        aussen.append((min(t) * c, yk + min(t) * z_))
    for t0, dreh in ((-0.03, 1), (0.03, -1)):
        for i in range(k):
            q = [R.p(*I[i], t0), R.p(*aussen[i], t0), R.p(*aussen[i + 1], t0), R.p(*I[i + 1], t0)]
            n.vieleck(ROT if dreh > 0 else INNEN, q if dreh > 0 else q[::-1], F0, None, R.a * dreh)
    for i in range(k):
        n.vieleck(ROT, [R.p(*I[i], -0.055), R.p(*I[i + 1], -0.055), R.p(*I[i + 1], 0.03), R.p(*I[i], 0.03)], F0)
    ob = [((r + 0.125) * math.cos(a), yk + (r + 0.125) * math.sin(a)) for a in w]
    for i in range(k):                                      # Bogenband
        n.vieleck(ROT, [R.p(*I[i], -0.055), R.p(*ob[i], -0.055), R.p(*ob[i + 1], -0.055), R.p(*I[i + 1], -0.055)], F0, None, R.a)
        if s == 0:
            n.vieleck(ROT, [R.p(*ob[i + 1], -0.055), R.p(*ob[i], -0.055), R.p(*ob[i], -0.03), R.p(*ob[i + 1], -0.03)], F0)
    if s == 0:                                              # gerahmte Zwickel
        for sg in (-1, 1):
            Z = [(sg * 0.785, yk + 0.10), (sg * 0.785, dachlinie(0.785) - 0.15), (sg * 0.36, dachlinie(0.36) - 0.15)] + [(sg * 0.775 * math.cos(a), yk + 0.775 * math.sin(a)) for a in np.linspace(1.10, 0.30, 5)]
            rundstab(n, ROT, [R.p(*q, -0.032) for q in Z + Z[:1]], 0.013, 4, F0, kappen=False)
        for sg in (-1, 1):                                  # Konsolköpfe über den Stützenpaaren
            for y0, y1, vor, br in ((YB - 0.02, YB + 0.17, 0.085, 0.060), (YB + 0.17, YB + 0.22, 0.110, 0.072), (YB + 0.22, YB + 0.42, 0.140, 0.064), (YB + 0.42, YB + 0.47, 0.165, 0.078), (YB + 0.47, YB + 0.58, 0.135, 0.060)):
                block(n, ROT, R, sg * XP[1] - br, sg * XP[1] + br, y0, y1, vor, F0, 0.0, 0.010)
    # Ortgang: Brett, Untersicht, Blechkante
    va = -0.30
    for sg in (-1, 1):
        P = lambda x, dy, t, sg=sg: R.p(sg * x, 2.28 + STEIL * (1.30 - x) + dy, t)          # noqa: E731
        dre = (lambda q: q) if sg > 0 else (lambda q: q[::-1])
        n.vieleck(ROT, dre([P(1.33, -0.19, va), P(1.33, -0.02, va), P(0, -0.02, va), P(0, -0.19, va)]), F0, None, R.a)
        n.vieleck(ROT, dre([P(1.33, -0.19, va + 0.04), P(1.33, -0.19, va), P(0, -0.19, va), P(0, -0.19, va + 0.04)]), F0)
        n.vieleck(ROT, dre([P(1.33, -0.02, va + 0.04), P(1.33, -0.19, va + 0.04), P(0, -0.19, va + 0.04), P(0, -0.02, va + 0.04)]), F0, None, -R.a)
        n.vieleck(ROT, dre([P(1.33, -0.19, va + 0.04), P(1.33, -0.19, va), P(1.33, 0.0, va), P(1.33, 0.0, va + 0.04)][::-1]), F0)
        if s == 0:
            for q in np.arange(0.06, 1.30, 0.105):          # gezackte Unterkante des Bretts
                a = P(q, -0.185, va + 0.02)
                n.quader(ROT, a, (0.055, 0.045, 0.036), E(P(1, 0, 0) - P(0, 0, 0)), farbe=F0, ohne=("+y",))
        # Dachfläche des Zwerchgiebels bis zur Kehle, vorn mit Überstand
        zi = [(1.33, A - va + 0.02)] + [(xk(y), zk(y)) for y in ((YG, YG + 0.10, YG + 0.32, YT) if s < 2 else (YG, YT))] + [(0, TA - 0.05)]
        hier = lambda x, z: v(sg * x, 2.28 + STEIL * (1.30 - x) + 0.005, z)          # noqa: E731
        Q = [(0, A - va + 0.02)] + zi
        for i in range(1, len(Q) - 1):                      # Fächer vom First aus
            q = [hier(*Q[0]), hier(*Q[i]), hier(*Q[i + 1])]
            if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-5:
                beidseits(n, q if sg > 0 else q[::-1])
        if s == 0:
            for f in (0.36, 0.72, 1.08):                    # Falze
                za = A - va + 0.02
                yf = 2.28 + STEIL * (1.30 - f)
                ze = max(TA, zk(yf)) if yf < YT else TA
                n.quader(NAHT, (sg * f, yf + 0.014, (za + ze) / 2), (0.016, 0.022, za - ze), farbe=F0, ohne=("-y",))
    n.quader(NAHT, (0, YR + 0.018, (A - va + TA) / 2), (0.05, 0.030, A - va - TA), farbe=F0)
    if s == 0:                                              # Hängezapfen
        for y0, y1, vor, br in ((2.60, 2.66, 0.06, 0.045), (2.66, 2.80, 0.12, 0.062), (2.80, 2.83, 0.15, 0.082), (2.83, 2.92, 0.11, 0.040), (2.92, 2.96, 0.15, 0.078), (2.96, 3.02, 0.12, 0.060), (3.02, 3.13, 0.32, 0.070)):
            block(n, ROT, R, -br, br, y0, y1, vor, F0, 0.0, 0.010)
    # Geschweifte Eckdächer: von der Rinne zum Tambour, zwischen Grat und Kehle
    Y = np.linspace(0, 1, 6 if s == 0 else 3 if s == 1 else 2)
    for sg in (-1, 1):
        for f, g in zip(Y[:-1], Y[1:]):
            ya, yb = YG + (YT - YG) * f, YG + (YT - YG) * g
            za, zb = zk(ya), zk(yb)
            q = [v(sg * min(xk(ya), za), ya, za), v(sg * za, ya, za), v(sg * zb, yb, zb), v(sg * min(xk(yb), zb), yb, zb)]
            beidseits(n, q if sg > 0 else q[::-1])
    if s < 2:
        rundstab(n, NAHT, [v(zk(YG + (YT - YG) * f), YG + (YT - YG) * f + 0.012, zk(YG + (YT - YG) * f)) for f in Y], 0.026, 6 if s == 0 else 4, F0)
    # Tambour mit gerahmten Feldern
    T = Rahmen((0, TA), (1, 0))
    block(n, ROT, T, -TA, TA, YT - 0.30, YT + 0.42, 0, F0, ohne="uolr")
    n.vieleck(INNEN, [T.p(TA, YT - 0.3, 0.04), T.p(-TA, YT - 0.3, 0.04), T.p(-TA, YT + 0.42, 0.04), T.p(TA, YT + 0.42, 0.04)], st(0.4, 0.0, 0.5))
    if s == 0:
        rundstab(n, BLEI, [T.p(-TA - 0.05, YT + 0.03, -0.05), T.p(TA + 0.05, YT + 0.03, -0.05)], 0.036, 7, F0)
        for x in (-0.86, 0.86):
            for x0, x1, y0, y1 in ((x - 0.17, x + 0.17, YT + 0.10, YT + 0.13), (x - 0.17, x + 0.17, YT + 0.33, YT + 0.36), (x - 0.17, x - 0.14, YT + 0.13, YT + 0.33), (x + 0.14, x + 0.17, YT + 0.13, YT + 0.33)):
                block(n, ROT, T, x0, x1, y0, y1, 0.018, F0)
        for x in (-TA + 0.02, -0.60, 0.60, TA - 0.02):      # geschweifte Knaggen unter dem Gesims
            G = [(0.0, 0.10), (0.018, 0.10), (0.03, 0.22), (0.075, 0.32), (0.16, 0.40)]
            for (a, y), (c, z_) in zip(G[:-1], G[1:]):
                n.vieleck(ROT, [T.p(x - 0.03, YT + y, -a), T.p(x + 0.03, YT + y, -a), T.p(x + 0.03, YT + z_, -c), T.p(x - 0.03, YT + z_, -c)], F0)
                for sg in (-1, 1):
                    q = [T.p(x + sg * 0.03, YT + y, 0), T.p(x + sg * 0.03, YT + y, -a), T.p(x + sg * 0.03, YT + z_, -c), T.p(x + sg * 0.03, YT + z_, 0)]
                    if a > 0:
                        n.vieleck(ROT, q[::-1] if sg > 0 else q, F0)
    return n


def zk(y):
    """Abstand der geschweiften Eckdachfläche von der Mitte in der Höhe y"""
    f = min(max((y - YG) / (YT - YG), 0), 1)
    return AUS + 0.02 - (AUS + 0.02 - TA) * (1 - (1 - f) ** 1.7)


def xk(y):
    """halbe Breite des Zwerchdachs in der Höhe y"""
    return 1.30 - (y - 2.28) / STEIL


def haube(n, s):
    """Gesims des Tambours, geschweifte Haube, Sockel und Urne mit Blattschopf"""
    q = lambda a: [(-a, a), (a, a), (a, -a), (-a, -a)]          # noqa: E731
    y = YT + 0.40
    ges = [(0.0, y), (0.03, y + 0.02), (0.05, y + 0.05), (0.20, y + 0.09), (0.21, y + 0.17), (0.25, y + 0.18), (0.30, y + 0.24), (0.31, y + 0.27)]
    ring(n, ROT, q(TA), ges if s == 0 else [ges[0], ges[3], ges[-1]], F0)
    h = y + 0.27
    n.vieleck(INNEN, [v(-TA, y, -TA), v(TA, y, -TA), v(TA, y, TA), v(-TA, y, TA)], st(0.4, 0.0, 0.5), None, -UP)          # Decke im Tambour
    bl = [(0.31 + 0.03, h - 0.005), (0.34, h + 0.015), (0.10, h + 0.09), (-0.01, h + 0.16), (-0.045, h + 0.34), (-0.12, h + 0.52), (-0.24, h + 0.67), (-0.40, h + 0.77), (-0.56, h + 0.82), (-0.80, h + 0.84)]
    ring(n, BLEI, q(TA), bl if s == 0 else [bl[i] for i in ((1, 2, 3, 5, 7, 9) if s == 1 else (1, 3, 6, 9))], F0, knick=50)
    if s < 2:
        for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            G = [v(sx * (TA + a), yy + 0.01, sz * (TA + a)) for a, yy in bl[3:9]]
            rundstab(n, NAHT, G if s == 0 else G[::2], 0.026, 6 if s == 0 else 4, F0)
    if s == 0:
        for i in range(4):
            c, z_ = (1, 0, -1, 0)[i], (0, 1, 0, -1)[i]
            for x in (-0.36, 0.36):
                for (a, ya), (b, yb) in zip(bl[3:8], bl[4:9]):
                    p, o = v(z_ * (TA + a) + c * x, ya + 0.006, c * (TA + a) - z_ * x), v(z_ * (TA + b) + c * x, yb + 0.006, c * (TA + b) - z_ * x)
                    rundstab(n, NAHT, [p, o], 0.009, 4, F0, kappen=False)
    o = h + 0.83
    so = [(0.44, o), (0.44, o + 0.05), (0.38, o + 0.08), (0.38, o + 0.15), (0.46, o + 0.19), (0.46, o + 0.225), (0.17, o + 0.36), (0.13, o + 0.38), (0.13, o + 0.52), (0.17, o + 0.55), (0.17, o + 0.58), (0.05, o + 0.63)]
    ring(n, BLEI, q(1e-6), so if s == 0 else [so[i] for i in (0, 5, 6, 10, 11)], F0)
    u = o + 0.62
    ur = [(0.06, 0), (0.045, 0.05), (0.09, 0.11), (0.17, 0.17), (0.205, 0.25), (0.19, 0.30), (0.16, 0.32), (0.20, 0.35), (0.20, 0.375), (0.0, 0.40)]
    drehk(n, BLEI, (0, u, 0), ur if s == 0 else [ur[i] for i in (0, 3, 5, 8, 9)] if s == 1 else [ur[0], ur[4], ur[9]], (18, 9, 5)[s], farbe=F0)
    k = (12, 6, 3)[s]
    for i in range(k):                                      # lange schmale Blätter
        w = TAU * i / k + 0.2
        d, e = v(math.cos(w), 0, math.sin(w)), v(-math.sin(w), 0, math.cos(w))
        l = 0.30 if i % 2 else 0.24
        G = [(0.03, 0.38, 0.018), (0.12, 0.50 if i % 2 else 0.56, 0.030), (l, 0.52 if i % 2 else 0.68, 0.003)]
        for (a, y0, b), (c, y1, f) in zip(G[:-1], G[1:]):
            P = [d * a - e * b + UP * (u + y0), d * a + e * b + UP * (u + y0), d * c + e * f + UP * (u + y1), d * c - e * f + UP * (u + y1)]
            n.vieleck(NAHT, P, F0)
            n.vieleck(NAHT, P[::-1], F0)


def unterbau(n, s):
    """Podest: zur Straße helle Platten mit senkrechten Nuten, sonst Bruchstein, darauf die Abdeckplatte, zum Garten eine Treppe"""
    a, t = AUS + 0.02, 2.25
    hell, nut, decke = "Stein#cfc6b0", "Altstein#5d5546", "Altstein#8b8069"
    for i in range(4):
        R = Rahmen(*(((0, a), (1, 0)), ((a, 0), (0, -1)), ((0, -a), (-1, 0)), ((-a, 0), (0, 1)))[i])
        ab = [(-a, a, "Sockel#b09a72")] if i < 2 else [(-a, a, hell)] if i == 2 else [(-a, -a + 0.42, hell), (-a + 0.42, a, "Sockel#b09a72")]
        for x0, x1, stoff in ab:
            n.vieleck(stoff, [R.p(x0, -t), R.p(x1, -t), R.p(x1, -0.11), R.p(x0, -0.11)], st(0.45, 1.0 if stoff != hell else 0.0), np.array([(x0, 0), (x1, 0), (x1, t - 0.11), (x0, t - 0.11)]) * (2.6 if stoff != hell else 1), R.a)
        if i == 2 and s == 0:
            for x in np.arange(-a + 0.36, a - 0.1, 0.36):
                n.vieleck(nut, [R.p(x - 0.008, -t, -0.002), R.p(x + 0.008, -t, -0.002), R.p(x + 0.008, -0.17, -0.002), R.p(x - 0.008, -0.17, -0.002)], F0, None, R.a)
    ring(n, decke, [(-a, a), (a, a), (a, -a), (-a, -a)], [(0.0, -0.13), (0.07, -0.11), (0.08, -0.02), (0.06, 0.0)] if s < 2 else [(0, -0.12), (0.07, 0)], st(0.6, 0.0))
    b = a + 0.06
    n.vieleck(decke, [v(-b, 0, b), v(b, 0, b), v(b, 0, -b), v(-b, 0, -b)], st(0.6, 0.0), None, UP)
    if s < 2:
        for i in range(8):
            n.quader("Altstein#7d735f", (0, -0.17 * (i + 1) - 0.4, a + 0.15 + 0.30 * i), (1.30, 0.80, 0.31), farbe=st(0.6, 0.0), ohne=("-y",))


def pavillon(s):
    n = Netz()
    q = seite(s)
    for i in range(4):
        w = i * math.pi / 2
        n.fuege(q, np.array([[math.cos(w), 0, math.sin(w)], [0, 1, 0], [-math.sin(w), 0, math.cos(w)]]))
    haube(n, s)
    unterbau(n, s)
    if s < 2:
        for x, z in ((-1.02, A + 0.13), (1.02, -A - 0.13)):  # Fallrohre
            n.rohr(BLEI, [v(x, YG - 0.05, z), v(x, YB + 0.20, z), v(x + 0.05, YB - 0.02, z - 0.02 * np.sign(z)), v(x + 0.05, 0.0, z - 0.02 * np.sign(z))], 0.038, 8 if s == 0 else 5, farbe=F0)
    return n


def kollision():
    n = Netz()
    f = (1, 0, 0, 1)
    a = AUS + 0.08
    n.quader("Kollision", (0, -1.15, 0), (2 * a, 2.3, 2 * a), farbe=f)
    n.vieleck("Kollision", [v(-0.65, -1.45, a + 2.45), v(0.65, -1.45, a + 2.45), v(0.65, 0, a), v(-0.65, 0, a)], f)
    for i in range(4):
        c, s = (1, 0, -1, 0)[i], (0, 1, 0, -1)[i]
        for x, b in ((A, 0.075), (-0.74, 0.20), (0.74, 0.20)):
            m = v(c * x + s * A, 0.93, -s * x + c * A)
            n.quader("Kollision", m, (0.15 if s else 2 * b, 1.9, 2 * b if s else 0.15), farbe=f)
    n.quader("Kollision", (0, 2.75, 0), (2 * AUS, 1.0, 2 * AUS), farbe=f)
    n.quader("Kollision", (0, 3.8, 0), (2 * TA, 1.1, 2 * TA), farbe=f)
    return n


def welt(n):
    b = np.array([BREITER, 1, BREITER])
    for l in n.teile.values():
        for i, (P, N, U_, C) in enumerate(l):
            l[i] = (P * b, E(N / b), U_, C)
    u = v(LAUF[0], 0, LAUF[1])
    u = u / np.linalg.norm(u)
    o = Netz()
    o.fuege(n, np.c_[u, UP, np.cross(u, UP)])
    return o


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WURZEL, "godot", "assets", "models", "blasewitz", "ilgen")
    kn = {}
    for s, nm in enumerate(("nah", "mittel", "fern")):
        n = pavillon(s)
        verdeckung(n, (24, 20, 16)[s], 1.6)
        kn["pavillon_" + nm] = welt(n)
    kn["pavillon_kollision"] = welt(kollision())
    schreibe(os.path.join(ziel, "pavillon.glb"), kn)


if __name__ == "__main__":
    main()
