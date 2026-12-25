"""Schloss Albrechtsberg: Schlossterrasse zur Elbe mit Stufen, Säulen und Brunnenschale, Osttreppe mit Podest, Bogenbrücke und Aufgang.

Lage nach amtlichem Luftbild, Höhen aus der Befliegung (1 m), Gliederung nach Fotos.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import schirm, tisch, kuebelbaum
from albrlib import *
from albrlib import _an_ as _an
from albr_haus import ER

INFO = {"file": "albr_terrasse.glb", "x": OX, "z": OZ, "y": OY, "yaw": -GRAD, "teilhoehe": 12.0, "zelle": 24.0, "boden": .1,
        "notes": "Schloss Albrechtsberg, Schlossterrasse und Osttreppe: Lage nach Luftbild, Höhen aus der Befliegung."}
ANSICHTEN = {
    'foto38': _an((-27.4, 1.6, 27.4), (-4, 2.5, 12), 66, (215, 38)), 'bogen': _an((4, 1.7, 19), (25, 3.4, 11), 40, (215, 42)), 'ost': _an((56, 6.4, 6), (36, 6.0, 0), 56, (110, 38)),
    'suedost': _an((44, 13, 26), (30, 4, 6), 56, (160, 45)), 'nordost': _an((44, 7, -28), (32, 3, -9), 56, (35, 40)), 'luft': _an((8, 46, 58), (6, 0, 12), 56, (200, 48)), 'pergola': _an((-14, 2.6, 25.5), (-29, 1.6, 16), 50, (150, 40)), 'west': _an((-27.2, 1.0, -7), (-27.6, 1.2, 12), 56, (200, 45)), 'schale': _an((3.4, 1.45, 29.4), (-.6, 1.9, 14), 62, (215, 45)),
    'treppe': _an((23.4, 1.7, 11.6), (31, 3.4, 11.4), 70, (215, 50)),
}
PO = .40                                                            # Podest vor der Elbseite
OP = 6.25                                                           # Podest vor der Ostseite
ZM_ = 10.35                                                         # Futtermauer zwischen Podest und Aufgang
PODEST = [(-25.6, 8.6), (-25.6, 12.55), (-9.35, 12.55), (-3.85, 18.05), (3.85, 18.05), (9.35, 12.55), (21.6, 12.55), (21.6, 9.0)]
ZK = 28.2                                                           # Hangkante
WX, WI = -28.85, -25.62                                             # erhöhter Weg an der Westseite
PC, PR = (-28.85, 17.65), 3.45                                      # Pergola: Mittelpunkt und Halbmesser
SAEULEN = ((-3.75, 16.0), (3.75, 16.0), (-7.15, 12.0), (7.15, 12.0))


def hb(x, z):
    """Höhe des Terrassenbelags: bis zu den Schirmen eben, dann leichtes Gefälle zur Elbe"""
    return float(np.interp(z, (13.0, 20.0, ZK), (-.02, -.02, -.32)))


def aussen(P, d):
    """offener Linienzug, um d nach außen versetzt (Wand links nach rechts)"""
    return gehrung(P, d) if d else P


def flaeche(g, P, y, mat='Platten', alt=.6):
    P = P if flaeche2(P) < 0 else P[::-1]
    g.poly(mat, [(x, y, z) for x, z in P], n=(0, 1, 0), **k(alt))


def stufe(g, P, y0, y1, alt=.68):
    """eine Stufe mit gerundeter Kante entlang des offenen Linienzugs"""
    h = y1 - y0
    g.sweep(ST, P, [(-.05, y0 - .06), (-.05, y1 - .07), (0, y1 - .055), (.015, y1 - .03), (0, y1 - .006), (-.02, y1), (-.42, y1 + .002)], smooth=False, caps=True, **k(alt, .8))


def elbseite(g):
    """Podest mit zwei Stufen, Stufen vor den Fenstertüren des Erkers, vier kannelierte Säulen mit Vasen"""
    flaeche(g, PODEST, PO)
    stufe(g, PODEST[1:], .20, PO)
    stufe(g, aussen(PODEST, .42)[1:], -.05, .20)
    x0, x1 = 21.58, XA_ - .02                                       # Schwelle und Stufe vor der Bogentür am Aufgang
    flaeche(g, [(x0, 8.4), (x1, 8.4), (x1, 9.55), (x0, 9.55)], PO - .002)
    stufe(g, [(x0, 9.55), (x1, 9.55)], .20, PO)
    flaeche(g, [(x0, 9.5), (x1, 9.5), (x1, 9.93), (x0, 9.93)], .20)
    stufe(g, [(x0, 9.93), (x1, 9.93)], -.05, .20)
    stufe(g, [(WI, 24.3), (WI, 12.55)], -.12, PO, .75)              # Kante des erhöhten Wegs über dem Rasen
    for i in (1, 2, 3):
        w = Wand([ER[i], ER[i + 1]])
        c = w.L / 2
        for j in range(4):
            t, b = 1.50 - .36 * j, 1.75 - .16 * j
            y = PO + .195 * j
            g.box(w, c - b, c + b, y - (.05 if j == 0 else 0), y + .195, -.1, t, faces='flrt', **k(.66))
    for x, z in SAEULEN:
        saeule(g, x, z, PO)


def saeule(g, x, z, y):
    """niedrige kannelierte Säule, darauf eine Henkelvase auf quadratischer Platte"""
    r = .30
    g.lathe(ST, (x, z), [(.42, y), (.42, y + .10), (.44, y + .13), (.42, y + .20), (.35, y + .24), (.35, y + .28), (.38, y + .32), (.33, y + .37)], 16, **k(.6))
    kanneluren(g, (x, z), r, r * .86, y + .37, 3.28, 18, alt=.45)
    g.lathe(ST, (x, z), [(.27, 3.26), (.28, 3.34), (.27, 3.38), (.28, 3.46), (.36, 3.56), (.38, 3.60)], 16, **k(.5))
    w = Wand([(x - .40, z + .40), (x + .40, z + .40)])
    g.box(w, 0, .80, 3.60, 3.72, -.80, 0, **k(.6))
    g.rect(Wand([(x + .40, z - .40), (x - .40, z - .40)]), 0, .8, 3.60, 3.72, 0, ST, **k(.6))
    y = 3.72
    g.lathe(ST, (x, z), [(.20, y), (.20, y + .07), (.10, y + .12), (.09, y + .18), (.20, y + .24), (.31, y + .34), (.33, y + .42), (.30, y + .52), (.24, y + .58), (.25, y + .66), (.33, y + .74), (.35, y + .80), (.30, y + .80), (.22, y + .70), (0, y + .66)], 18, **k(.5))
    if lmlib.GROB:
        return
    vor = nah(g)
    for e in (-1, 1):
        g.tube(ST, [(x + e * a, y + b, z) for a, b in ((.30, .40), (.39, .44), (.42, .55), (.38, .68), (.32, .72))], .028, 5, **k(.5))
    for i in range(14):
        a = i * math.pi / 7
        g.tube(ST, [(x + q * math.sin(a), y + b, z + q * math.cos(a)) for q, b in ((.19, .235), (.305, .335), (.33, .41))], [.012, .028, .016], 4, **k(.55))
    g.grp = vor


def brunnen(g, x, z, o=0.0):
    """Granitschale auf Balusterfuß, darunter ein zweistufiger Sandsteinblock (Foto 58)"""
    for h, y0, y1 in ((.80, -.10, .46), (.66, .46, .80)):
        R = [(x - h, z + h), (x + h, z + h), (x + h, z - h), (x - h, z - h)]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep(ST, R, [(0, o + y0), (0, o + y1 - .05), (-.05, o + y1), (-h, o + y1 + .001)], closed=True, smooth=False, **k(.75, .8))
    P = [(.48, .80), (.49, .88), (.44, .93), (.42, .95), (.36, 1.02), (.24, 1.12), (.185, 1.26), (.165, 1.42), (.18, 1.52), (.21, 1.56), (.21, 1.60), (.36, 1.63), (.78, 1.70), (1.10, 1.82), (1.17, 1.92), (1.19, 1.98),
         (1.30, 2.03), (1.31, 2.10), (1.20, 2.12), (1.10, 2.04), (.60, 1.92), (0, 1.88)]
    g.lathe('GranitHell', (x, z), [(r, o + y) for r, y in P], 28, **k(.35))


def schraeg(g, P, dy=0.0, mat='Kies', alt=.5):
    """Belagfläche auf dem Gefälle, am Knick bei z = 20 geteilt"""
    for z0, z1 in ((-99, 20.0), (20.0, 99)):
        R = schnitt_z(P, z0, z1)
        if len(R) > 2:
            R = R if flaeche2(R) < 0 else R[::-1]
            g.poly(mat, [(x, hb(x, z) + dy, z) for x, z in R], n=(0, 1, 0), **k(alt))


def schnitt_z(P, z0, z1):
    """Vieleck auf den Streifen z0..z1 beschneiden"""
    for grenze, v in ((z0, 1), (z1, -1)):
        N = []
        for a, b in zip(P, P[1:] + P[:1]):
            u, w = (a[1] - grenze) * v, (b[1] - grenze) * v
            if u >= 0:
                N.append(a)
            if u * w < 0:
                f = u / (u - w)
                N.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        P = N
    return P


RASEN = ([(-25.0, 13.5), (-11.9, 13.5), (-11.9, 24.6), (-25.0, 24.6)], [(11.8, 13.5), (19.9, 13.5), (19.9, 24.6), (11.8, 24.6)])


def terrasse(g):
    """Sandweg und Plattenbänder, zwei Rasenfelder, Hangkante mit niedriger Mauer; Tische und geschlossene Schirme"""
    A = aussen(PODEST, .40)
    # Mittelfeld und die Streifen um die Rasenfelder, ohne dass zwei Flächen übereinander liegen
    M = [(-11.4, 12.9)] + [A[2], A[3], A[4], A[5]] + [(11.3, 12.9), (11.3, ZK), (-11.4, ZK)]
    schraeg(g, M)
    band = .5
    for R, x0, x1 in ((RASEN[0], WI, -11.4), (RASEN[1], 11.3, 25.0)):
        a, b, z0, z1 = R[0][0], R[1][0], R[0][1], R[2][1]
        schraeg(g, [(a, z0), (b, z0), (b, z1), (a, z1)], .05, 'Rasen', .4)
        rand = [(x0, 12.9), (x1, 12.9), (x1, z0), (x0, z0)], [(x0, z0), (a, z0), (a, z1), (x0, z1)], [(b, z0), (x1, z0), (x1, z1), (b, z1)]
        for q in rand:
            schraeg(g, q, 0, 'Platten', .75)
        schraeg(g, [(x0, z1), (x1, z1), (x1, z1 + band), (x0, z1 + band)], 0, 'Platten', .75)
        schraeg(g, [(x0, z1 + band), (x1, z1 + band), (x1, ZK), (x0, ZK)], 0, 'Kies' if x0 > 0 else 'Platten', .6)
        U = [(a - .06, z0 - .06), (b + .06, z0 - .06), (b + .06, z1 + .06), (a - .06, z1 + .06)]
        U = U if flaeche2(U) < 0 else U[::-1]
        for p, q in zip(U, U[1:] + U[:1]):
            w = Wand([p, q])
            y0, y1 = hb(*p), hb(*q)
            m = [0, w.L] if (p[1] - 20) * (q[1] - 20) > 0 else [0, w.L * (20 - p[1]) / (q[1] - p[1]), w.L]
            for u, v in zip(m, m[1:]):
                ya, yb = hb(*w.xz(u, 0)), hb(*w.xz(v, 0))
                f = lambda s_, d, y: (w.xz(s_, d)[0], y, w.xz(s_, d)[1])
                g.poly(ST, [f(u, .06, ya - .05), f(v, .06, yb - .05), f(v, .06, yb + .055), f(u, .06, ya + .055)], n=(w.n[0][0], 0, w.n[0][1]), **k(.7, 1.0))
                g.poly(ST, [f(u, .06, ya + .055), f(v, .06, yb + .055), f(v, -.06, yb + .06), f(u, -.06, ya + .06)], n=(0, 1, 0), **k(.7))
    schraeg(g, [(21.6, 9.4), (25.0, 9.4), (25.0, 12.9), (22.0, 12.9), (22.0, 12.55)], 0, 'Platten', .75)
    # niedrige Mauer an der Hangkante, davor in der Mitte ein Rohrgeländer
    for a, b, h in ((WX, -6.6, .22), (-6.6, 6.6, -.10), (6.6, 25.0, .22)):
        w = Wand([(a, ZK + .45), (b, ZK + .45)])
        g.box(w, 0, w.L, -1.6, h, -.45, 0, faces='flrt', **k(.72))
        r = Wand([(b, ZK), (a, ZK)])
        g.rect(r, 0, r.L, -.45, h, 0, ST, **k(.7, 1.0))
        g.box(w, -.03, w.L + .03, h, h + .10, -.50, .05, faces='flrtb', **k(.78))
        r = Wand([(b + .03, ZK - .05), (a - .03, ZK - .05)])
        g.rect(r, 0, r.L, h, h + .10, 0, ST, **k(.78))
    X = np.linspace(-6.4, 6.4, 7)
    for x in X:
        g.tube('Eisen', [(x, -.02, ZK + .22), (x, .82, ZK + .22)], .028, 6, **k(0))
    for y in (.27, .55, .82):
        g.tube('Eisen', [(X[0], y, ZK + .22), (X[-1], y, ZK + .22)], .024, 6, **k(0))
    brunnen(g, 0.0, 23.7, hb(0, 23.7))
    if lmlib.FLACH:
        return
    rng = np.random.default_rng(38)
    q = Geo()
    q.grp = g.grp
    for x, z in ((-8.6, 19.0), (8.6, 18.6), (-6.4, 25.2), (6.6, 25.0)):
        schirm(q, x, z, hb(x, z), 1.9, True, 'Schirm')
    for x, z in ((-9.8, 20.6), (-7.2, 20.2), (-9.4, 16.8), (9.7, 20.0), (7.2, 20.4), (9.4, 16.6), (-7.8, 23.0), (-4.6, 24.0), (4.9, 24.0), (7.8, 23.0), (-4.4, 20.4), (4.5, 20.3)):
        tisch(q, x, z, hb(x, z), rng)
    umfaerben(q, 'Rahmen', 'Eisen')                                 # Gartenmöbel aus schwarzem Eisen
    for x, z in ((-2.6, 17.3), (2.6, 17.3), (-23.6, 11.6), (-18.4, 11.6), (-13.2, 11.6), (12.6, 11.6), (18.2, 11.6)):
        kuebelbaum(q, x, z, PO, rng, 1.9 if abs(x) > 5 else 1.15, .62 if abs(x) > 5 else .36)
    for s_, v in q.ch.items():
        g.ch.setdefault(s_, []).extend(v)
    g.inst += q.inst


def westweg(g):
    """erhöhter Weg an der Westseite mit Stufen von der Vorfahrt und zur Terrasse, daran die halbrunde Pergola"""
    zn, zs, n = 4.6, 24.3, 9
    B = [(PC[0] - PR * math.sin(a), PC[1] - PR * math.cos(a)) for a in np.linspace(0, math.pi, 15)]
    flaeche(g, [(WX, zn), (WI, zn), (WI, zs), (WX, zs)], PO - .002, 'Platten', .8)
    flaeche(g, [(WX, PC[1] - PR)] + B[1:-1] + [(WX, PC[1] + PR)], PO - .002, 'Platten', .8)
    for i in range(n):                                              # von der Vorfahrt herauf
        z, y1 = zn - .34 * i, PO - .155 * i
        stufe(g, [(WI, z), (WX, z)], y1 - .155, y1, .8)
    for i in range(3):                                              # drei Stufen zur Terrasse hinab
        z, y1 = zs + .40 * i, PO - .172 * i
        a = WI + .30 * i
        stufe(g, [(WX, z), (a, z), (a, z - 1.2)] if i else [(WX, z), (a, z)], y1 - .172, y1, .8)
    # Stützmauer nach Westen, im Bogen um die Pergola
    P = [(WX, zs + 1.4), (WX, PC[1] + PR)] + B[::-1][1:-1] + [(WX, PC[1] - PR), (WX, 1.6)]
    P = P[::-1]
    w = Wand(P, glatt=True)
    g.panel(w, 0, w.L, -3.0, PO + .30, [], mat='Bruch', age=.7, ash=1.0)
    g.sweep(ST, P, [(0, PO + .26), (.06, PO + .28), (.06, PO + .40), (.03, PO + .44), (-.40, PO + .44), (-.42, PO + .28), (-.34, PO + .26), (-.34, PO - .05)], smooth=False, caps=True, **k(.8))
    # sieben Pfeiler, darauf ein Balken aus zwei Lagen und kräftige Querhölzer, deren Köpfe innen und außen überstehen
    O = PO + .44
    pf = [math.pi * i / 6 for i in range(7)]
    p = lambda a, r: (PC[0] - r * math.sin(a), PC[1] - r * math.cos(a))
    for a in pf:
        for r in (PR - .20,):
            c = p(a, r)
            u, v = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
            for h, y0, y1 in ((.25, PO - .02, O + .06), (.20, O + .06, 3.62), (.26, 3.62, 3.80)):
                R = [(c[0] + u[0] * e * h + v[0] * f * h, c[1] + u[1] * e * h + v[1] * f * h) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                R = R if flaeche2(R) < 0 else R[::-1]
                g.sweep(ST, R, [(0, y0), (0, y1), (-h, y1 + .001)], closed=True, smooth=False, **k(.85, .7))
    bogen = np.linspace(-.05, math.pi + .05, 19)
    for r0, r1, y0, y1 in ((PR - .06, PR - .34, 3.80, 4.08),):
        A = [p(a, r0) for a in bogen]
        C = [p(a, r1) for a in bogen][::-1]
        R = A + C
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep('Rahmen', R, [(0, y0), (0, y1)], closed=True, smooth=False, **k(.9))
        for y, s_ in ((y1, 1), (y0, -1)):
            for i in range(len(bogen) - 1):
                T = [A[i], A[i + 1], C[::-1][i + 1], C[::-1][i]]
                g.poly('Rahmen', [(x, y, z) for x, z in T], n=(0, s_, 0), **k(.9))
    m = 19 if not lmlib.GROB else 10
    for a in np.linspace(.02, math.pi - .02, m):
        q, e = p(a, PR + .42), p(a, .75)
        d = (math.cos(a) * .055, -math.sin(a) * .055)
        for (u0, v0), (u1, v1) in (((-1, 4.08), (-1, 4.28)), ((-1, 4.28), (1, 4.28)), ((1, 4.28), (1, 4.08)), ((1, 4.08), (-1, 4.08))):
            nn = np.cross([d[0] * (u1 - u0), v1 - v0, d[1] * (u1 - u0)], [e[0] - q[0], 0, e[1] - q[1]])
            mi = np.array([d[0] * (u0 + u1) / 2, (v0 + v1) / 2 - 4.18, d[1] * (u0 + u1) / 2])
            nn = nn if np.dot(nn, mi) > 0 else -nn
            g.poly('Rahmen', [(q[0] + d[0] * u0, v0, q[1] + d[1] * u0), (q[0] + d[0] * u1, v1, q[1] + d[1] * u1), (e[0] + d[0] * u1, v1, e[1] + d[1] * u1), (e[0] + d[0] * u0, v0, e[1] + d[1] * u0)], n=tuple(nn / np.linalg.norm(nn)), **k(.9))
        for c, s_ in ((q, 1), (e, -1)):
            g.poly('Rahmen', [(c[0] + d[0] * u, v, c[1] + d[1] * u) for u, v in ((-1, 4.08), (1, 4.08), (1, 4.28), (-1, 4.28))], n=(-math.sin(a) * s_, 0, -math.cos(a) * s_), **k(.9))
    # innerer Ringbalken trägt die freien Enden, zwei Pfeiler an der Wegkante
    for z in (PC[1] - .72, PC[1] + .72):
        R = [(WX - .75 - .18, z - .18), (WX - .75 + .18, z - .18), (WX - .75 + .18, z + .18), (WX - .75 - .18, z + .18)]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep(ST, R, [(0, PO - .02), (0, 4.08), (-.18, 4.081)], closed=True, smooth=False, **k(.85, .7))


# ---------------------------------------------------------------- Ostseite
XA_, XB_ = 25.0, 25.9                                               # Bogenmauer am Fuß des Aufgangs
ZB = 13.55


def lauf(x):
    """Höhe des Aufgangs an der Südmauer über x"""
    return float(np.interp(x, (25.9, 30.2, 32.3, 38.6), (.0, 2.40, 2.40, 4.80)))


def ostpodest(g):
    P = [(25.5, 7.5), (38.45, 7.5), (38.45, -7.5), (25.5, -7.5)]
    flaeche(g, P, OP)
    for i in range(8):                                              # Treppe zum Garten
        y1, x = OP - .194 * i, 38.45 + .42 * i
        w = Wand([(x + .42, 7.5), (x + .42, -7.5)])
        stufe(g, [(x, 7.5), (x, -7.5)] if i == 0 else [(x, 7.5), (x, -7.5)], y1 - .194, y1)
        flaeche(g, [(x - .42 if i else x - .05, 7.5), (x, 7.5), (x, -7.5), (x - .42 if i else x - .05, -7.5)], y1 - .003)
    for q in (-1, 1):
        # Seitenstreifen, zwei Stufen höher, mit Brüstung aus Pfeilern und Kassetten
        S_ = [(25.5, q * 7.5), (37.2, q * 7.5)]
        for i in range(2):
            z = 7.5 + .36 * i
            R = [(37.2, q * z), (25.5, q * z)] if q > 0 else [(25.5, q * z), (37.2, q * z)]
            stufe(g, R, OP + .16 * i, OP + .16 * (i + 1))
        flaeche(g, [(25.5, q * 7.8), (37.2, q * 7.8), (37.2, q * 9.7), (25.5, q * 9.7)], OP + .32)
        w = Wand([(25.55, ZM_), (37.3, ZM_)]) if q > 0 else Wand([(37.3, -ZM_ + .3), (25.55, -ZM_ + .3)])
        if q < 0:                                                  # Stirn neben dem Eckbau, die Podestwand steht einen Meter vor ihm
            v = Wand([(25.55, -ZM_ + .3), (25.55, -ZM_ + 1.45)])
            g.rect(v, 0, v.L, -.8, OP + .33, 0, 'Bossen', **k(.6, 1.0))
        s0, s1 = (1.0 if q > 0 else 0, w.L)
        bruestung(g, w, 0, w.L, OP + .10, 7.36, 5)
        # östlicher Wangenblock neben der Treppe
        a, b, z0, z1 = 37.2, 40.9, 7.5, ZM_ + .05 if q > 0 else ZM_ - .25
        R = [(a, q * z1), (b, q * z1), (b, q * z0), (a, q * z0)]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep(ST, R, [(.08, 3.6), (.08, 5.0), (0, 5.06), (0, 6.90), (.06, 6.94), (.09, 7.06), (.09, 7.12), (-.3, 7.16)], closed=True, smooth=False, **k(.6, 1.0))
        flaeche(g, R, 7.155, ST, .6)
        if not lmlib.FLACH:
            for w2, br in ((Wand([(b, q * z1), (b, q * z0)][::q]), 1.7), (Wand([(a, q * z1), (b, q * z1)][::q]), 2.6)):
                rahmenfeld(g, w2, w2.L / 2, 6.0, br, 1.2, 0, alt=.55)


def bruestung(g, w, s0, s1, y0, y1, n, gitter=False, alt=.55):
    """steinerne Brüstung: Pfeiler, dazwischen Kassetten oder Rautengitter"""
    h = y1 - y0
    T = np.linspace(s0, s1, n + 1)
    g.box(w, s0, s1, y0, y0 + .20, -.36, 0, faces='flrt', **k(alt + .1))
    g.box(w, s0 - .04, s1 + .04, y1 - .16, y1, -.42, .06, faces='flrtb', **k(alt + .15))
    r = Wand([w.xz(s1, -.36), w.xz(s0, -.36)])
    g.rect(r, 0, r.L, y0, y0 + .20, 0, ST, **k(alt + .1))
    r2 = Wand([w.xz(s1 + .04, -.42), w.xz(s0 - .04, -.42)])
    g.rect(r2, 0, r2.L, y1 - .16, y1, 0, ST, **k(alt + .15))
    for t in T:
        a, b = max(s0, t - .23), min(s1, t + .23)
        g.box(w, a, b, y0 + .2, y1 - .16, -.36, 0, faces='flr', **k(alt))
        g.rect(r, r.L - (b - s0), r.L - (a - s0), y0 + .2, y1 - .16, 0, ST, **k(alt))
    for a, b in zip(T, T[1:]):
        a, b = a + .23, b - .23
        if not gitter or lmlib.GROB:
            for q in (w, r):
                u, v = (a, b) if q is w else (r.L - (b - s0), r.L - (a - s0))
                g.rect(q, u, v, y0 + .2, y1 - .16, -.08, ST, **k(alt))
                if not lmlib.FLACH:
                    rahmenfeld(g, q, (u + v) / 2, (y0 + y1) / 2 + .02, v - u - .22, h - .56, -.08, alt=alt)
            continue
        vor = nah(g)
        m = max(2, int(round((b - a) / .20)))
        H = h - .36
        for q in (-1, 1):
            for i in range(-3, m + 3):
                u0 = a + (b - a) * i / m
                L = H
                p, e = u0, u0 + L
                c, d = max(p, a), min(e, b)
                if d - c < .03:
                    continue
                f = lambda u: y0 + .2 + (u - p if q > 0 else H - (u - p))
                g.tube(ST, [raum(w, c, f(c), -.18), raum(w, d, f(d), -.18)], .026, 4, **k(alt))
        g.grp = vor


def aufgang(g):
    """Bogenbrücke am Eckbau und der Treppenlauf hinter ihr zwischen zwei Mauern"""
    # Futtermauer des Podests nach Süden
    w = Wand([(25.55, ZM_), (37.3, ZM_)])
    schlitze = [] if lmlib.FLACH else [Op(s, .16, 4.55, 5.30) for s in np.arange(1.6, 11.4, 1.35)]
    for o in schlitze:
        g.box(w, o.a, o.b, o.y0, o.y1, -.35, -.34, 'TuerDunkel', faces='f', **k(0))
        g.sweep(ST, o.contour(w.ds), [(0, 0), (0, -.35)], w=w, plane='v', closed=False, **k(.6))
    g.panel(w, 0, w.L, -.6, OP + .10, schlitze, mat=ST, age=.6, ash=1.0)
    g.sweep(ST, [(0, 0), (w.L, 0)], [(0, OP - .22), (.05, OP - .20), (.05, OP - .10), (.12, OP - .06), (.12, OP + .06), (0, OP + .10)], w=w, caps=True, smooth=False, **k(.65))
    # Bogenmauer quer davor, trägt einen Austritt mit Gitterbrüstung
    v, h = Wand([(XA_, 9.45), (XA_, ZB)]), Wand([(XB_, ZB), (XB_, 9.45)])
    for q in (v, h):
        c = 2.13 if q is v else q.L - 2.13
        o = Op(c, 2.70, -.3 if q is h else -.05, 3.40, 'arch')
        g.panel(q, 0, q.L, -.3, OP - .28, [o], mat=NU if q is v else ST, age=.5, ash=1.0)
        if q is v:
            keilsteine(g, q, o, breit=.50, d=.03, n=11, schluss=.14, mat=ST, **k(.5))
            g.sweep(ST, o.contour(q.ds), [(0, 0), (0, -(XB_ - XA_))], w=q, plane='v', closed=False, **k(.55))
            for a, b in ((0, o.a), (o.b, q.L)):
                g.sweep(ST, [(a, 0), (b, 0)], [(0, 3.18), (.05, 3.21), (.05, 3.34), (.10, 3.38), (.10, 3.44), (0, 3.47)], w=q, caps=True, smooth=False, **k(.55))
        g.sweep(ST, [(0, 0), (q.L, 0)], [(0, OP - .30), (.05, OP - .28), (.05, OP - .16), (.16, OP - .12), (.18, OP - .02), (.24, OP + .02), (.24, OP + .08), (0, OP + .12)], w=q, caps=True, smooth=False, **k(.55))
        bruestung(g, q, 0 if q is v else .0, q.L, OP + .10, 7.30, 2, gitter=True, alt=.5)
    e = Wand([(XA_, ZB), (XB_, ZB)])
    g.rect(e, 0, e.L, -.6, OP + .10, 0, ST, **k(.55, 1.0))
    bruestung(g, Wand([(XA_, ZB), (XB_, ZB)]), 0, XB_ - XA_, OP + .10, 7.30, 1, alt=.5)
    flaeche(g, [(XA_, 9.45), (XB_, 9.45), (XB_, ZB), (XA_, ZB)], OP + .11)
    # Treppe: zwei Läufe mit Zwischenpodest, südlich eine niedrige Wange
    z0, z1 = ZM_, 12.65
    for x0, x1, y0, y1, n in ((25.9, 30.2, 0, 2.40, 15), (32.3, 38.6, 2.40, 4.80, 15)):
        t, r = (x1 - x0) / n, (y1 - y0) / n
        for i in range(n):
            x, y = x0 + t * i, y0 + r * (i + 1)
            ww = Wand([(x, z0), (x, z1)])
            g.box(ww, 0, ww.L, y - r - .02, y, -t - .02, 0, faces='ft', **k(.7))
    flaeche(g, [(30.2, z0), (32.32, z0), (32.32, z1), (30.2, z1)], 2.40)
    X = [25.9, 30.2, 32.3, 38.6]
    s = Wand([(X[0], z1 + .30), (X[-1], z1 + .30)])
    for a, b in zip(X, X[1:]):
        ya, yb = lauf(a) + .38, lauf(b) + .38
        for zz, n in ((z1 + .30, 1), (z1, -1)):
            g.poly(ST, [(a, -.6 if zz > z1 else lauf(a) - .4, zz), (b, -.6 if zz > z1 else lauf(b) - .4, zz), (b, yb, zz), (a, ya, zz)][::n], n=(0, 0, n), **k(.65, 1.0))
        g.dach(ST, [(a, ya, z1 - .05), (b, yb, z1 - .05), (b, yb, z1 + .35), (a, ya, z1 + .35)], **k(.72))


def nordmauer(g):
    """Nordseite des Podests: gequaderte Mauer mit kleinen Fenstern in zwei Reihen"""
    w = Wand([(37.3, -ZM_ + .3), (25.55, -ZM_ + .3)])
    ops = []
    for x in (28.2, 31.0, 33.8):
        ops.append(fe(g, w, 37.3 - x, .72, 2.9, 4.0, cols=2, rows=1, dep=.22, frame=[(.10, 0), (.10, .03), (0, .03)], alt=.6))
        if x < 33:
            ops.append(fe(g, w, 37.3 - x, .72, -.1, .95, cols=2, rows=1, dep=.22, frame=[(.10, 0), (.10, .03), (0, .03)], alt=.65))
    lochwand(g, w, 0, w.L, -1.4, OP + .10, ops, mat=NU, age=.62, ash=1.0)
    g.sweep(ST, [(0, 0), (w.L, 0)], [(0, OP - .30), (.05, OP - .28), (.05, OP - .14), (.14, OP - .10), (.16, OP + .04), (0, OP + .10)], w=w, caps=True, smooth=False, **k(.68))


def kollision(g):
    f = lambda P: P if flaeche2(P) < 0 else P[::-1]
    R = lambda x0, x1, z0, z1: f([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    fl = lambda P, *y: g.col.extend([tuple(map(float, (P[i][0], y[i], P[i][1]))) for i in (0, 1, 2, 0, 2, 3)])
    A = aussen(PODEST, .42)
    fl([PODEST[0], PODEST[1], PODEST[6], PODEST[7]], PO, PO, PO, PO)
    fl([(WX - PR, 4.6), (WI, 4.6), (WI, 24.3), (WX - PR, 24.3)], PO, PO, PO, PO)
    fl([(WX, 1.5), (WI, 1.5), (WI, 4.6), (WX, 4.6)], -1.0, -1.0, PO, PO)
    fl([(WX, 24.3), (WI, 24.3), (WI, 25.5), (WX, 25.5)], PO, PO, -.15, -.15)
    for a in range(7):
        c = (PC[0] - (PR - .2) * math.sin(a * math.pi / 6), PC[1] - (PR - .2) * math.cos(a * math.pi / 6))
        g.kol(R(c[0] - .24, c[0] + .24, c[1] - .24, c[1] + .24), PO, 4.0)
    fl([PODEST[2], PODEST[3], PODEST[4], PODEST[5]], PO, PO, PO, PO)
    fl([(21.6, 8.4), (XA_, 8.4), (XA_, 9.5), (21.6, 9.5)], PO, PO, PO, PO)
    fl([(21.6, 9.5), (XA_, 9.5), (XA_, 10.0), (21.6, 10.0)], PO, PO, -.02, -.02)
    for i in range(1, 6):                                           # Stufen als Rampe
        fl([PODEST[i], A[i], A[i + 1], PODEST[i + 1]], PO, -.02, -.02, PO)
    for i in (1, 2, 3):
        w = Wand([ER[i], ER[i + 1]])
        c = w.L / 2
        fl([w.xz(c - 1.5, 0), w.xz(c - 1.75, 1.6), w.xz(c + 1.75, 1.6), w.xz(c + 1.5, 0)], 1.18, PO, PO, 1.18)
    for x, z in SAEULEN:
        g.kol(R(x - .34, x + .34, z - .34, z + .34), PO, 4.4)
    g.kol(R(-.8, .8, 22.9, 24.5), -.4, 1.9)
    for a, b, h in ((WX, -6.6, .32), (-6.6, 6.6, .82), (6.6, 25.0, .32)):
        g.kol(R(a, b, ZK, ZK + .45), -1.5, h)
    fl([(25.5, 7.5), (38.45, 7.5), (38.45, -7.5), (25.5, -7.5)], OP, OP, OP, OP)
    fl([(38.45, 7.5), (41.4, 7.5), (41.4, -7.5), (38.45, -7.5)], OP, 4.7, 4.7, OP)
    for q in (-1, 1):
        fl([(25.5, q * 7.9), (37.2, q * 7.9), (37.2, q * 10.0), (25.5, q * 10.0)], *[OP + .32] * 4)
        fl([(25.5, q * 7.1), (37.2, q * 7.1), (37.2, q * 7.9), (25.5, q * 7.9)], OP, OP, OP + .32, OP + .32)
        g.kol(R(37.2, 40.9, *sorted((q * 7.5, q * (ZM_ + .05 if q > 0 else ZM_ - .25)))), 3.6, 7.16)
        z = ZM_ if q > 0 else -ZM_ + .3
        g.kol(R(25.55 if q < 0 else 25.9, 37.3, *sorted((z, z - q * .36))), -1.0, 7.36)
    for z0, z1 in ((9.45, 10.23), (12.93, ZB)):
        g.kol(R(XA_, XB_, z0, z1), -.5, 7.3)
    g.kol(R(XA_, XB_, 10.2, 12.95), 4.85, 7.3)
    X = [25.9, 30.2, 32.3, 38.6]
    for a, b in zip(X, X[1:]):
        fl([(a, ZM_), (b, ZM_), (b, 12.65), (a, 12.65)], lauf(a), lauf(b), lauf(b), lauf(a))
        fl([(a, 12.65), (b, 12.65), (b, 12.95), (a, 12.95)], lauf(a) + .38, lauf(b) + .38, lauf(b) + .38, lauf(a) + .38)


def bau():
    g = Geo()
    elbseite(g)
    terrasse(g)
    westweg(g)
    ostpodest(g)
    aufgang(g)
    nordmauer(g)
    kollision(g)
    return g
