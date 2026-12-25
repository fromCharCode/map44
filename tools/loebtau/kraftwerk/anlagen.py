"""Anlagen auf dem Hof: Öltank mit Wendeltreppe, Elektrodenheizkessel (2017/2018), geschlossene Rohrbrücke zum Hauptbau.

Lage und Höhen aus Laserscan und OSM, Tank nach dem Foto von der Nossener Brücke, Kesselhaus nach dem Foto von der Fabrikstraße.
"""
import kwlib
from kwlib import *

MITTE = (-1410.0, 780.0)
INFO = dict(file='anlagen.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=8.0, ao_weite=6.0, zelle=60.0, teilhoehe=400.0, notes='Tank, Elektrodenheizkessel und Rohrbrücke am Heizkraftwerk Nossener Brücke')
kwlib.ORT[:] = MITTE
BRUECKE = ((-1488.4, 853.2), (-1448.8, 870.8))


def tank(g):
    c = punkt((-1364.64, 707.66))
    r, y0, y1, ys = 13.3, 7.5, 24.30, 26.65
    n = 20 if lmlib.FLACH else 36 if lmlib.GROB else 80
    g.lathe('KTank', c, [(r, y) for y in np.linspace(y0, y1, 2 if lmlib.GROB else 8)], n, **N0)
    R = (r * r + (ys - y1) ** 2) / (2 * (ys - y1))                    # flache Kugelkappe
    T = np.linspace(math.asin(r / R), 0.002, 3 if lmlib.FLACH else 5 if lmlib.GROB else 10)
    g.lathe('KTankD', c, [(R * math.sin(t), ys - R + R * math.cos(t)) for t in T], n, **N0)
    if lmlib.GROB:
        return
    g.lathe('KStahlW', c, [(r + .02, y1 - .12), (r + .14, y1 - .10), (r + .14, y1 + .02), (r - .05, y1 + .03)], n, **N0)
    for y in (y1 + .55, y1 + 1.08):
        ringrohr(g, 'KStahlW', c, r - .06, y, .022, 64)
    for k in range(36):
        a = 2 * math.pi * k / 36
        x, z = c[0] + (r - .06) * math.cos(a), c[1] + (r - .06) * math.sin(a)
        stab(g, (x, y1, z), (x, y1 + 1.1, z), .022, 'KStahlW', 4)
    # Wendeltreppe an der Außenwand, vom Boden bis zum Rand über 120 Grad
    V, Q = np.array([-.158, .987]), np.array([.987, .158])
    ort = lambda w, q: np.array(c) + (V * math.cos(math.radians(w)) + Q * math.sin(math.radians(w))) * q
    m = 84
    A, Y = np.linspace(-78, 42, m + 1), np.linspace(7.9, y1 + .05, m + 1)
    for q in (r + .06, r + .94):                                      # Wangen und Handläufe
        for h, d in ((0.0, .07), (1.0, .022)) if q > r + .5 else ((0.0, .07),):
            g.tube('KStahlW', [(ort(a, q)[0], y + h, ort(a, q)[1]) for a, y in zip(A[::2], Y[::2])], d, 5, **N0)
    for i in range(0, m, 4):
        p = ort(A[i], r + .94)
        stab(g, (p[0], Y[i], p[1]), (p[0], Y[i] + 1.0, p[1]), .020, 'KStahlW', 4)
    vor, g.grp = g.grp, 'nah'
    for i in range(m):
        a, b, e, f = ort(A[i], r + .08), ort(A[i], r + .92), ort(A[i + 1] + .3, r + .92), ort(A[i + 1] + .3, r + .08)
        y = Y[i] + .05
        g.poly('KRost', [(p[0], y, p[1]) for p in (a, b, e, f)], n=(0, 1, 0), **N0)
        g.poly('KRost', [(p[0], y - .03, p[1]) for p in (a, b, e, f)], n=(0, -1, 0), **N0)
    g.grp = vor
    for w, y in ((52.0, y1), (-48.0, y1 - .5)):                       # Fallrohr und Peilrohr
        a = ort(w, r + .12)
        stab(g, (a[0], 7.6, a[1]), (a[0], y, a[1]), .09, 'KDunkel', 8)
    for w, y in ((-17.0, 20.2), (-55.0, 17.5), (36.0, 18.0)):
        a = ort(w, r + .06)
        stab(g, (a[0], y - .5, a[1]), (a[0], y + .5, a[1]), .10, 'KDunkel', 6)


def kessel(g):
    P1, P2, P3, P4 = (-1449.46, 853.53), (-1435.07, 859.26), (-1439.02, 869.15), (-1453.41, 863.43)
    a = np.array([P2[0] - P1[0], P2[1] - P1[1]])
    a /= np.hypot(*a)
    q = np.array([-a[1], a[0]])
    m = (np.array(P1) + np.array(P3)) / 2
    # Unterbau aus Beton mit Brüstung, darauf das Kesselhaus aus Trapezblech
    kasten(g, tuple(m), a, 15.5, 10.65, 7.2, 11.45, 'KBeton', deckel=True)
    for s, d, l, b in ((0, 5.22, 15.5, .2), (0, -5.22, 15.5, .2), (-7.65, 0, .2, 10.6)):
        kasten(g, tuple(m + a * s + q * d), a, l, b, 11.45, 12.45, 'KBeton')
    h = m + a * 1.9
    kasten(g, tuple(h), a, 11.4, 9.7, 11.45, 19.55, 'KTrapez', 'KDach')
    kasten(g, tuple(h), a, 11.5, 9.8, 19.45, 19.75, 'KDunkel', 'KDach')
    kasten(g, (-1445.4, 851.8), a, 4.4, 6.0, 7.2, 12.45, 'KBeton', 'KDach')
    c = punkt((-1436.6, 853.4))
    n = 12 if lmlib.FLACH else 18 if lmlib.GROB else 48
    g.lathe('KTrapezH', c, [(2.55, y) for y in np.linspace(7.2, 30.6, 2 if lmlib.GROB else 9)], n, **N0)
    g.lathe('KDunkel', c, [(2.60, 30.55), (2.60, 31.0), (2.35, 31.45)], n, **N0)
    g.lathe('KStahl', c, [(2.35, 31.45), (1.7, 31.9), (.9, 32.1), (.02, 32.15)], n, **N0)
    for s, d in ((-3.6, -4.6), (7.4, -4.6), (7.4, 4.6), (1.9, 4.6)):
        fangstange(g, tuple(m + a * s + q * d), 19.6, 22.6)
    fangstange(g, (-1436.6, 853.4), 32.1, 35.0)
    if lmlib.GROB:
        return
    # Stahltreppe mit Podest vor der Westwand
    p = lambda s, d: punkt(tuple(m + a * s + q * d))
    lauf = [((-6.9, 4.2), 11.5, (-6.9, -.4), 15.2), ((-5.4, -.4), 15.2, (-5.4, 4.2), 18.9)]
    for (s0, d0), ya, (s1, d1), yb in lauf:
        for e in (-.48, .48):
            u, v = p(s0 + e, d0), p(s1 + e, d1)
            stab(g, (u[0], ya, u[1]), (v[0], yb, v[1]), .07, 'KStahl', 5)
            stab(g, (u[0], ya + 1.0, u[1]), (v[0], yb + 1.0, v[1]), .022, 'KStahl', 5)
            for i in range(5):
                x, z, y = u[0] + (v[0] - u[0]) * i / 4, u[1] + (v[1] - u[1]) * i / 4, ya + (yb - ya) * i / 4
                stab(g, (x, y, z), (x, y + 1.0, z), .02, 'KStahl', 4)
        k = int(round((yb - ya) / .19))
        for i in range(k):
            t = (i + .5) / k
            d, y = d0 + (d1 - d0) * t, ya + (yb - ya) * (i + 1) / k
            E = [p(s0 - .46, d - .14), p(s0 + .46, d - .14), p(s0 + .46, d + .14), p(s0 - .46, d + .14)]
            g.poly('KRost', [(x, y, z) for x, z in E], n=(0, 1, 0), **N0)
            g.poly('KRost', [(x, y - .03, z) for x, z in E], n=(0, -1, 0), **N0)
    for s0, s1, d0, d1, y in ((-7.4, -4.0, -1.6, -.4, 15.2), (-5.9, -3.9, 4.2, 5.0, 18.9)):
        E = [p(s0, d0), p(s1, d0), p(s1, d1), p(s0, d1)]
        g.poly('KRost', [(x, y, z) for x, z in E], n=(0, 1, 0), **N0)
        g.poly('KRost', [(x, y - .05, z) for x, z in E], n=(0, -1, 0), **N0)
        for x, z in E:
            stab(g, (x, 11.4, z), (x, y + 1.05, z), .06, 'KStahl', 5)
        for i in range(4):
            u, v = E[i], E[(i + 1) % 4]
            if i != 2:
                for hh in (.55, 1.05):
                    stab(g, (u[0], y + hh, u[1]), (v[0], y + hh, v[1]), .022, 'KStahl', 4)


def rohrbruecke(g):
    """geschlossene Fernwärmebrücke über die Fabrikstraße, frei gespannt, am Ostende ein Kasten bis zum Boden"""
    a, b = np.array(BRUECKE[0]), np.array(BRUECKE[1])
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    q = np.array([-t[1], t[0]])
    u, o, h = 14.9, 18.35, 1.95                                       # Unterkante, Oberkante, halbe Breite
    kasten(g, tuple((a + b) / 2), t, L, 2 * h - .16, u, o, 'KPlatteH', 'KPlatteH')
    E = [punkt(tuple(p)) for p in (a - q * h, a + q * h, b + q * h, b - q * h)]
    if not lmlib.FLACH:
        g.poly('KBlechG', [(x, u, z) for x, z in E], n=(0, -1, 0), **N0)
    P = lambda s, d: punkt(tuple(a + t * s + q * d))
    # Endkasten, in dem die Rohre zum Boden gehen
    kasten(g, tuple(b - t * 2.3), t, 4.6, 2 * h - .16, 7.4, u, 'KPlatteH', deckel=False)
    for s in (L - 4.6, L):
        for d in (-h, h):
            x, z = P(s, d)
            stab(g, (x, 7.4, z), (x, u, z), .11, 'KStahlB2', 4)
    n = 12
    for i in range(n + 1):
        s = L * i / n
        for d in (-h, h):
            x, z = P(s, d)
            stab(g, (x, u, z), (x, o, z), .10, 'KStahlB2', 4)
            if i < n and not lmlib.FLACH:                             # Streben fallen vom Auflager zur Feldmitte
                x1, z1 = P(L * (i + 1) / n, d)
                stab(g, (x, o - .1, z) if i < n // 2 else (x, u + .1, z), (x1, u + .1, z1) if i < n // 2 else (x1, o - .1, z1), .055, 'KStahlB2', 4)
        if not lmlib.GROB:                                            # Querträger unter dem Boden
            (x0, z0), (x1, z1) = P(s, -h), P(s, h)
            stab(g, (x0, u - .08, z0), (x1, u - .08, z1), .07, 'KStahlB2', 4)
    for d in (-h, h):
        for y in (u, o):
            (x0, z0), (x1, z1) = P(0, d), P(L, d)
            stab(g, (x0, y, z0), (x1, y, z1), .13, 'KStahlB2', 4)


def bau():
    g = Geo()
    tank(g)
    kessel(g)
    rohrbruecke(g)
    if not lmlib.GROB:
        c = punkt((-1364.64, 707.66))
        g.kol([(c[0] + 13.3 * math.cos(w), c[1] + 13.3 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 25)[:-1]], 7.0, 24.3)
        g.kol([punkt(p) for p in ((-1449.46, 853.53), (-1447.43, 848.44), (-1443.28, 850.09), (-1441.2, 856.8), (-1435.07, 859.26), (-1439.02, 869.15), (-1453.41, 863.43))], 7.0, 19.5)
        c = punkt((-1436.6, 853.4))
        g.kol([(c[0] + 2.6 * math.cos(w), c[1] + 2.6 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 9)[:-1]], 7.0, 32.0)
    return g
