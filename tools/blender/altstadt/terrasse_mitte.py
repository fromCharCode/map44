"""Terrassenmauer von der Münzgasse bis zur Jungfernbastei, Durchfahrt Münzgasse mit nördlichem Portalbau und südlicher
Doppeltreppe (Datumsstein 1873).

Lage nach OSM; Bogen und Treppenläufe aus zwei nahezu frontalen Fotos über die 15,7 m breite Südfront vermessen. Der Portalbau
im Norden hat Eckpfeiler mit Medaillons, sein Gurt liegt 0,75 m höher als der der anschließenden Mauern.

Hilfskoordinaten der Münzgasse: u längs der Front (positiv nach Osten), v nach Süden, Ursprung Mitte Südfront.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *

OX, OZ = 836.0, -310.0
INFO = {"file": "terrasse_mitte.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 30.0, "boden": -3.0, "flut": .75,
        "notes": "Brühlsche Terrasse Mitte: Futtermauer, Portal und Doppeltreppe Münzgasse."}
hier = lambda P: [(x - OX, z - OZ) for x, z in P]
C = np.array([780.94 - OX, -299.33 - OZ])
UU, VV = np.array([.9912, .1324]), np.array([-.1324, .9912])
uv = lambda u, v: tuple(C + UU * u + VV * v)
YT = 4.72                                    # Terrasse
YL, YP, YG = YT - 17 * .1605, YT - 17 * .1605 - 18 * .161, -2.36          # Außenpodest, unteres Podest, Gasse
K1, TR = 1.95, .32                           # Mittelpodest bis hierher, Auftritt des oberen Laufs
UL = K1 + 17 * TR                            # Beginn des Außenpodests
BO, Y1, STICH = 10.2, .15, 2.75              # Südbogen: Weite, Kämpfer, Stich
kr = lambda x, z: niveau(x + OX) + .12
bel = lambda x, z: gelaende.belag(x + OX, z + OZ)
ANSICHTEN = {
    'front': ((778.5, -.8, -276), (781.0, 1.2, -299), 62, (200, 45)), 'nah': ((784, -.7, -285), (778, 1.6, -300), 72, (215, 45)),
    'west': ((779, -.7, -288), (770, 1, -297), 70, (170, 45)), 'oben': ((786, 9.5, -290), (778, 2, -301), 70, (200, 50)),
    'nord': ((774, -2.4, -352), (783, 1.0, -319), 58, (315, 40)), 'ost': ((880, -2.0, -345), (850, 0, -309), 65, (315, 40)),
    'fluss': ((800, 3, -420), (800, 0, -315), 60, (315, 40)), 'innen': ((781, -1.2, -293), (784, .2, -318), 62, (200, 45)),
    'terrasse': ((775, 6.4, -311), (781, 5, -300), 70, (200, 45)),
}


def stein_balken(g, a, b, br, ho, alt=.6, mat='Stone'):
    """Werksteinbalken zwischen zwei Raumpunkten (Mitte Oberkante), senkrecht abgeschnitten"""
    a, b = np.array(a, float), np.array(b, float)
    t = b - a
    L = np.linalg.norm(t)
    h = np.array([-t[2], 0, t[0]])
    h = h / (np.linalg.norm(h) + 1e-9) * br / 2
    u = np.array([0, ho, 0])
    ob = np.cross(h, t) if np.cross(h, t)[1] > 0 else np.cross(t, h)
    ob = ob / np.linalg.norm(ob)
    hn = h / np.linalg.norm(h)
    for p, q, n, w in ((-h, h, ob, br), (h, h - u, hn, ho), (-h - u, -h, -hn, ho), (h - u, -h - u, -ob, br)):
        m = max(1, int(L / 1.2))
        f = np.linspace(0, 1, m + 1)[:, None]
        V = np.stack([a + p + t * f, a + q + t * f], 1)
        g.grid(mat, V, np.broadcast_to(n, V.shape).copy(), np.stack([np.stack([f[:, 0] * L, np.full(m + 1, k)], 1) for k in (0, w)], 1), age=alt, ash=0)
    for c, s in ((a, -1), (b, 1)):
        n = np.array([t[0], 0, t[2]]) / math.hypot(t[0], t[2]) * s
        g.poly(mat, [c - h, c + h, c + h - u, c - h - u], n=n, age=alt, ash=0)


def pfeilerchen(g, u, v, y, ho=1.12, br=.42, alt=.55, licht=False):
    """Steinpfosten der Treppengeländer: Fußplatte, Schaft, vorkragende Deckplatte"""
    c = uv(u, v)
    h = br / 2
    q = [tuple(np.array(c) + UU * a + VV * b) for a, b in ((-h, h), (h, h), (h, -h), (-h, -h))]
    q = q if flaeche2(q) < 0 else q[::-1]
    g.sweep('Stone', q, [(.03, y - .30), (.03, y + .10), (0, y + .13), (0, y + ho - .20), (.03, y + ho - .18), (.07, y + ho - .12), (.07, y + ho - .02), (.05, y + ho), (-h * .97, y + ho + .02)], closed=True, age=alt, ash=0)
    g.kol(q, y - .3, y + ho)


def eisen(g, a, b):
    """Geländerfeld zwischen zwei Steinpfosten, a und b = (u, v, y Fuß)"""
    p, q = [(*uv(x[0], x[1]), x[2]) for x in (a, b)]
    p, q = np.array((p[0], p[2], p[1])), np.array((q[0], q[2], q[1]))
    t = (q - p) / np.linalg.norm(q - p)
    feld(g, p + t * .22, q - t * .22, .96)


def spiegelung(e):
    """Seite e = -1 (West, Original) oder +1 (Ost): Punkte und Linienzüge, Umlaufsinn wird mitgedreht"""
    q = lambda u, v: uv(-e * u, v)
    zug = lambda P: [q(*p) for p in (P if e < 0 else P[::-1])]
    return q, zug


def front(g):
    """Südfront: Quaderwand mit Korbbogen, oben dem Treppenlauf folgend"""
    w = Wand([uv(-7.88, 0), uv(7.88, 0)])
    o = Op(7.88, BO, YG, Y1, 'arch', n=20)
    o.rise, o.top = STICH, Y1 + STICH
    h = BO / 2
    oben = lambda u: YT - .28 - max(0, min(abs(u), UL) - K1) * .1605 / TR
    unten = lambda u: Y1 + STICH * math.sqrt(max(0, 1 - (u / h) ** 2)) if abs(u) < h else YG - .6
    # oberhalb des Kämpfers in schmalen Streifen, unten Pfeiler mit Sockel
    for a, b, n in ((-7.88, -h, 4), (-h, h, 40), (h, 7.88, 4)):
        U = -h * np.cos(np.linspace(0, math.pi, n + 1)) if n == 40 else np.linspace(a, b, n + 1)
        m = 5
        V = np.empty((n + 1, m + 1, 3)); T = np.empty((n + 1, m + 1, 2))
        for i, u in enumerate(U):
            y0, y1 = (unten(u) if n == 40 else Y1 - .02), oben(u)
            for j in range(m + 1):
                y = y0 + (y1 - y0) * j / m
                x, z = uv(u, 0)
                V[i, j], T[i, j] = (x, y, z), (u, y)
        g.grid('Stone', V, np.broadcast_to(np.array([VV[0], 0, VV[1]]), V.shape).copy(), T, age=.66, ash=1.0)
    for a, b in ((0, 7.88 - h), (7.88 + h, 15.76)):
        g.box(w, a, b, YG - .6, Y1 - .14, -.8, .10, faces='flr', c=.02, age=.80, ash=1.0)
        g.box(w, a, b, YG - .6, YG + .48, .05, .20, faces='flrt', c=.04, age=.88, ash=0)
        g.sweep('Stone', [(a, 0), (b, 0)], [(.10, Y1 - .16), (.16, Y1 - .14), (.24, Y1 - .05), (.24, Y1 + .02), (.10, Y1 + .12), (0, Y1 + .18)], w=w, caps=True, age=.85, ash=0)
    bogenring(g, w, o, .78, .07, n=27, schluss=.05, tief=.8, alt=(.5, .85))
    g.box(w, 7.88 - .62, 7.88 + .62, Y1 + STICH + .02, Y1 + STICH + .72, .05, .16, faces='flrtb', c=.02, age=.35, ash=0)       # Datumsstein
    # Kanzel: flache Bucht vor dem Mittelpodest auf einer Kehle, die in die Wand ausläuft
    R = [(1.95, .02, 3.70), (2.0, .16, 3.86), (2.05, .42, 4.10), (2.1, .62, 4.30), (2.1, .66, 4.36), (2.16, .80, 4.42), (2.16, .80, YT - .03), (2.13, .77, YT)]
    th = np.linspace(-1, 1, 17)
    ko = np.array([[(*uv(a * f, s * (1 - f * f) + .01), y) for a, s, y in R] for f in th])
    V = ko[:, :, [0, 2, 1]]
    dv, du = np.gradient(V, axis=1), np.gradient(V, axis=0)
    N = np.cross(du, dv)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    if (N[8, 5] @ np.array([VV[0], 0, VV[1]])) < 0:
        N = -N
    g.grid('Stone', V, N, np.stack([np.broadcast_to(th[:, None] * 2, V.shape[:2]), V[:, :, 1]], -1), age=.75, ash=0)
    for u in (-.55, .55):
        g.box(w, 7.88 + u - .16, 7.88 + u + .16, 3.55, 4.15, 0, .34, faces='flrb', c=.04, age=.8, ash=0)
    bucht = lambda s: [uv(2.13 * f, s + .77 * (1 - f * f)) for f in th]
    g.poly('Platten', [(x, YT + .01, z) for x, z in bucht(0) + [uv(K1, -2.46), uv(-K1, -2.46)]], n=(0, 1, 0), age=.5, ash=1.0)
    for u, v in ((-2.05, -.02), (0, .62), (2.05, -.02)):
        pfeilerchen(g, u, v, YT, 1.18)
    P = [(2.0 * f, .70 * (1 - f * f) - .05, YT) for f in np.linspace(-1, 1, 7)]
    for a, b in zip(P, P[1:]):
        p, q = [np.array((uv(*x[:2])[0], x[2], uv(*x[:2])[1])) for x in (a, b)]
        feld(g, p, q, .96)
    a, b, c, d = uv(-2.1, .7), uv(2.1, .7), uv(2.1, -2.5), uv(-2.1, -2.5)
    g.col += quad(*[(p[0], YT, p[1]) for p in (a, b, c, d)])
    x = [uv(2.1 * f, .7 * (1 - f * f)) for f in np.linspace(-1, 1, 5)]
    for p, q in zip(x, x[1:]):
        g.col += quad((p[0], YT, p[1]), (q[0], YT, q[1]), (q[0], YT + 1.1, q[1]), (p[0], YT + 1.1, p[1]))
    for a, b in ((-7.88, -h), (h, 7.88)):
        p, q = uv(a, 0), uv(b, 0)
        g.col += quad((p[0], YG - 1, p[1]), (q[0], YG - 1, q[1]), (q[0], 2.9, q[1]), (p[0], 2.9, p[1]))
    return o


def lauf(g, e):
    """eine Treppenhälfte: oberer Lauf an der Front, Außenpodest, Seitenlauf, unteres Podest, ausschwingende Antrittsstufen"""
    rng = np.random.default_rng(11 + e)
    q, zug = spiegelung(e)
    t = UU * -e                                            # steigt zur Mitte
    for i in range(17):
        blockstufe(g, np.array(q(-UL + TR * i, 0)), t, VV, -2.46, -.30, YL + .1605 * (i + 1), .1605, TR if i < 16 else .5, rng, alt=.62, laenge=2.2)
    ts, a0 = 5.2 / 18, 5.05
    for i in range(18):
        blockstufe(g, np.array(q(-9.2, a0 - ts * i)), -VV, UU, -1.32, 1.02, YP + .161 * (i + 1), .161, ts if i < 17 else .5, rng, alt=.62, laenge=2.4)
    boden = lambda P, y: g.poly('Platten', [(x, y, z) for x, z in (P if flaeche2(P) < 0 else P[::-1])], n=(0, 1, 0), age=.6, ash=1.0)
    boden([q(-10.5, -2.46), q(-UL, -2.46), q(-UL, 0), q(-10.5, 0)], YL)
    boden([q(-10.6, 4.9), q(-7.5, 4.9), q(-7.5, 8.0), q(-10.6, 8.0)], YP)
    # Wangen: Front (Schräge), Innenseite des Seitenlaufs
    yo = lambda u: YL + max(0, UL + u) * .1605 / TR + .10
    F = [-7.66, -4.7, -2.05]
    for a, b in ((-UL - .1, -K1), ):
        pa, pb = q(a, -.10), q(b, -.10)
        stein_balken(g, (pa[0], yo(a), pa[1]), (pb[0], yo(b), pb[1]), .50, .32)
    pa, pb = q(-8.0, -.10), q(-UL, -.10)
    stein_balken(g, (pa[0], YL + .10, pa[1]), (pb[0], YL + .10, pb[1]), .50, .32)
    for u in F[:2]:
        pfeilerchen(g, -e * u, -.10, yo(u))
    for a, b in zip(F, F[1:]):
        eisen(g, (-e * a, -.10, yo(a) + .01), (-e * b, -.10, yo(b) + .01))
    ys = lambda v: YL - max(0, min(v, 4.95) + .1) * .161 / ts + .10
    w = Wand(zug([(-7.88, 5.2), (-7.88, 0)]))
    n = 10
    V, T = np.empty((n + 1, 5, 3)), np.empty((n + 1, 5, 2))
    for i in range(n + 1):
        v = 5.2 * (1 - i / n) if e < 0 else 5.2 * i / n
        x, z = q(-7.88, v)
        for j in range(5):
            y = YG - .6 + (ys(v) - .30 - YG + .6) * j / 4
            V[i, j], T[i, j] = (x, y, z), (v, y)
    nn = np.array([w.n[0][0], 0, w.n[0][1]])
    g.grid('Stone', V, np.broadcast_to(nn, V.shape).copy(), T, age=.78, ash=1.0)
    pa, pb = q(-8.05, 0), q(-8.05, 4.95)
    stein_balken(g, (pa[0], ys(0), pa[1]), (pb[0], ys(4.95), pb[1]), .46, .32)
    S = [-.10, 2.45, 5.0]
    for v in S[1:]:
        pfeilerchen(g, e * 8.05, v, ys(v), 1.12 if v < 4 else 1.05)
    for a, b in zip(S, S[1:]):
        eisen(g, (e * 8.05, a, ys(a) + .01), (e * 8.05, b, ys(b) + .01))
    rohr(g, w, w.L - .35 if e < 0 else .35, YG, YL - .35, d=.09, r=.05)
    # niedrige Brüstungsblöcke beiderseits des Antritts
    for P in ([(-6.65, 4.75), (-8.2, 4.75), (-8.2, 5.25), (-6.65, 5.25)], [(-7.5, 7.75), (-10.9, 7.75), (-10.9, 8.25), (-7.5, 8.25)]):
        R = [q(*p) for p in P]
        R = R if flaeche2(R) < 0 else R[::-1]
        for a, b in zip(R, R[1:] + R[:1]):
            g.panel(Wand([a, b]), 0, math.dist(a, b), YG - .6, YP + .42, [], age=.8, ash=1.0)
        g.sweep('Stone', R, [(0, YP + .42), (.06, YP + .44), (.06, YP + .58), (.04, YP + .60)], closed=True, age=.7, ash=0)
        g.poly('Stone', [(x, YP + .60, z) for x, z in gehrung(R, .04)], n=(0, 1, 0), age=.65, ash=0)
        g.kol(R, YG - .6, YP + .6)
    pfeilerchen(g, e * 10.35, 8.0, YP + .55, 1.15, .52)
    x, z = q(-10.35, 8.0)
    kandelaber(g, x, z, YP + 1.70, 2.5)
    # Antritt: oben zwischen den Blöcken, unten nach beiden Seiten ausschwingend
    N = 9
    ri = (YP - YG) / N
    for k in range(N):
        y = YP - ri * k
        f = -7.55 + .33 * k
        v0, v1 = 5.25 - .33 * max(0, k - 2), 7.75 + .33 * k
        r = .25 + .16 * k
        W = np.linspace(0, math.pi / 2, 7)
        P = [(-7.9, v1)] + [(f - r + r * math.sin(a), v1 - r + r * math.cos(a)) for a in W] + [(f - r + r * math.cos(a), v0 + r - r * math.sin(a)) for a in W] + [(-7.9 if k < 3 else -6.9, v0)]
        Q = zug(P)
        ag = .60 + .08 * rng.random()
        g.sweep('Stone', Q, [(0, y - ri - (.3 if k == N - 1 else .02)), (0, y - .016), (-.016, y)], age=ag, ash=0)
        ob = gehrung_auf(Q, -.016)
        g.poly('Stone', [(x, y, z) for x, z in ob], n=(0, 1, 0), age=ag - .08, ash=0)
    # Kollision der Läufe als Rampen, Wangen als Wände
    def rampe(P, Y):
        g.col.extend(quad(*[(p[0], y, p[1]) for p, y in zip(P, Y)]))
    rampe([q(-UL, -2.5), q(-UL, 0), q(-K1, 0), q(-K1, -2.5)], (YL, YL, YT, YT))
    rampe([q(-10.6, -2.5), q(-UL, -2.5), q(-UL, .2), q(-10.6, .2)], (YL,) * 4)
    rampe([q(-10.6, 0), q(-7.9, 0), q(-7.9, a0), q(-10.6, a0)], (YL, YL, YP, YP))
    rampe([q(-10.6, a0), q(-7.4, a0), q(-7.4, 8.0), q(-10.6, 8.0)], (YP,) * 4)
    rampe([q(-7.5, 5.0), q(-7.5, 8.0), q(-4.7, 9.6), q(-4.7, 3.4)], (YP, YP, YG, YG))
    for a, b, ya, yb in (((-UL, 0), (-K1, 0), YL, YT), ((-8.0, 0), (-UL, 0), YL, YL), ((-8.0, 0), (-8.0, 5), YL, YP)):
        p, r_ = q(*a), q(*b)
        g.col += quad((p[0], YG - 1, p[1]), (r_[0], YG - 1, r_[1]), (r_[0], yb + 1.1, r_[1]), (p[0], ya + 1.1, p[1]))


def gehrung_auf(P, d):
    """offener Linienzug um d nach außen (negativ: nach innen) versetzt"""
    return [tuple(np.array(p) + m * d) for p, m in zip(P[:-1], [s[3] for s in schnitte(P, 1e9)])] + [tuple(np.array(P[-1]) + schnitte(P, 1e9)[-1][4] * d)]


def kandelaber(g, x, z, y, ho=3.6):
    """Dresdner Laterne: gusseiserner Mast mit Kapitell, Bügel und sechsseitigem Glaskorb"""
    g.lathe('Eisen', (x, z), [(.13, y), (.13, y + .08), (.075, y + .16), (.085, y + .42), (.05, y + .50), (.036, y + ho * .62), (.075, y + ho * .64), (.075, y + ho * .66), (.03, y + ho * .69), (.03, y + ho * .74)], 10, **N0)
    a = y + ho * .74
    for i in range(3):
        w = math.radians(120 * i + 30)
        c, s = math.cos(w), math.sin(w)
        g.tube('Eisen', [(x + c * r, a + h, z + s * r) for r, h in ((.02, -.12), (.14, -.02), (.17, .10), (.11, .20))], .010, 4, **N0)
    g.lathe('Milchglas', (x, z), [(.115, a + .20), (.205, a + .66)], 6, **N0)
    for i in range(6):
        w = math.radians(60 * i)
        stab(g, (x + .118 * math.cos(w), a + .19, z + .118 * math.sin(w)), (x + .21 * math.cos(w), a + .67, z + .21 * math.sin(w)), .010)
    g.lathe('Eisen', (x, z), [(.02, a + .16), (.13, a + .18), (.13, a + .21), (.11, a + .21)], 6, **N0)
    g.lathe('Eisen', (x, z), [(.20, a + .66), (.235, a + .68), (.225, a + .72), (.10, a + .88), (.085, a + .96), (.10, a + .98), (.03, a + 1.04), (.035, a + 1.10), (0, a + 1.18)], 6, **N0)


def rueckwand(g):
    """Südmauer der Terrasse hinter den Treppenläufen, massive Brüstung, westlich zwei Blendbögen"""
    kb = lambda x, z: niveau(x + OX) + .95
    fu = lambda x, z: YG - .3
    W = hier([(761.25, -302.94), (764.0, -303.89), (764.57, -304.37)])
    O = [uv(-16.6, -2.80), uv(-K1 - .10, -2.46)]
    futtermauer(g, W + O[1:], kb, None, 0, fu, alt=(.42, .8, .7), kante=.42, tiefe=.4, sims=.10, teile='s', kol=False)
    futtermauer(g, W, kb, None, 0, fu, alt=(.42, .8, .7), kante=.42, tiefe=.4, sims=.10, teile='w', kol=False)
    w = Wand([W[-1], O[1]])
    ops = []
    for u in (1.9, 5.2):
        o = Op(u, 2.5, 1.7, 2.95, 'arch', n=12)               # über dem Freisitz der Sekundogenitur
        o.rise, o.top = 1.0, 3.95
        ops.append(o)
        bogenring(g, w, o, .42, .04, n=13, schluss=.05, tief=.35, alt=(.35, .6))
        g.rect(w, o.a - .1, o.b + .1, 1.6, 4.1, -.35, age=.5, ash=1.0)
    # über der Durchfahrt beginnt die Mauer erst auf dem Gewölbe
    frei, yo = w.L - 5.5 + K1 + .10, 2.95
    g.panel(w, 0, frei, YG - .6, YT + .95 - .36, ops, age=.42, ash=1.0)
    g.panel(w, frei, w.L, yo, YT + .95 - .36, [], age=.42, ash=1.0)
    Q = [uv(K1 + .10, -2.46), hier([(791.26, -300.2)])[0]]
    futtermauer(g, Q, kb, None, 0, fu, alt=(.42, .8, .7), kante=.42, tiefe=.4, sims=.10, teile='s', kol=False)
    wq = Wand(Q)
    g.panel(wq, 0, 5.4 - K1, yo, YT + .95 - .36, [], age=.42, ash=1.0)
    g.panel(wq, 5.4 - K1, wq.L, YG - .6, YT + .95 - .36, [], age=.42, ash=1.0)
    # Innenseite der Brüstung zur Terrasse und Leibungen des Treppenaustritts
    for P in (W + O[1:], Q):
        I = [tuple(np.array(p) - n * .42) for p, n in zip(P, [s[3] for s in schnitte(P, 1e9)] + [schnitte(P, 1e9)[-1][4]])][::-1]
        wi = Wand(I)
        g.rect(wi, 0, wi.L, YT - .25, YT + .95, age=.5, ash=1.0)
        g.kol(P + I, YT - .3, YT + .95)
    for a, b in ((uv(-K1 - .10, -2.46), uv(-K1 - .10, -2.88)), (uv(K1 + .10, -2.88), uv(K1 + .10, -2.46))):
        w2 = Wand([a, b])
        g.rect(w2, 0, w2.L, YL, YT + .95, age=.55, ash=0)
    # Plattenstreifen dahinter deckt die Stufe des Höhenrasters
    loft(g, 'Platten', W + O[1:] + Q, lambda s, x, z: [(-.02, YT), (-3.0, YT + .015), (-3.0, YT - .40)], 3.0, age=.55, ash=1.0)
    platte(g, hier([(759.4, -302.3), (761.6, -302.9), (761.6, -306.2), (759.4, -305.8)]), YT + .012)
    platte(g, hier([(790.9, -303.4), (793.3, -303.1), (792.4, -295.6), (790.3, -295.9)]), YT + .012)
    # Außenmauer des westlichen Seitenlaufs mit Handlauf, zwei Ansichten
    A, B = uv(-10.60, 6.4), uv(-10.46, -2.7)
    h = YT - 2.15
    n_ = np.array([-(B[1] - A[1]), B[0] - A[0]]) / math.dist(A, B)
    A2, B2 = tuple(np.array(A) - n_ * -.42), tuple(np.array(B) - n_ * -.42)
    R = [A, B, B2, A2]
    R = R if flaeche2(R) < 0 else R[::-1]
    for a, b in zip(R, R[1:] + R[:1]):
        g.panel(Wand([a, b]), 0, math.dist(a, b), YG - .6, h - .14, [], age=.66, ash=1.0)
    g.sweep('Stone', R, [(0, h - .14), (.06, h - .12), (.06, h - .02), (.04, h)], closed=True, age=.7, ash=0)
    g.poly('Stone', [(x, h, z) for x, z in gehrung(R, .04)], n=(0, 1, 0), age=.6, ash=0)
    g.kol(R, YG - 1, h)
    H = [(-10.28, -.1, YL + .9), (-10.33, 5.0, YP + .95)]
    a, b = [np.array((uv(u, v)[0], y, uv(u, v)[1])) for u, v, y in H]
    stab(g, a, b, .022, 6)
    for f in np.linspace(.05, .95, 5):
        p = a + (b - a) * f
        d = np.array([-UU[0], 0, -UU[1]]) * .16
        stab(g, p, p + d - np.array([0, .05, 0]), .010)
    # Ostseite: Wange gegen die Kunstakademie
    P = [uv(10.55, -2.4), uv(10.55, 8.0)][::-1]
    w = Wand([P[1], P[0]])
    g.rect(w, 0, w.L, YG - .6, YL + 1.0, age=.75, ash=1.0)
    g.sweep('Stone', [P[1], P[0]], [(0, YL + 1.0), (.05, YL + 1.02), (.05, YL + 1.12), (-.35, YL + 1.14)], age=.7, ash=0)


def nord(g):
    """Portalbau zum Terrassenufer und die Mauern beiderseits"""
    P0, P1 = hier([(791.23, -318.39), (776.34, -320.5)])
    L = math.dist(P0, P1)
    c = float((np.array(uv(.05, -20.4)) - np.array(P0)) @ (np.array(P1) - np.array(P0)) / L)
    o, w = portal(g, P0, P1, c, 9.1, .5, 2.85, -4.6, kr, ring=.62, pfeiler=.45, kante=4.2, boesch=.07, belag=bel)
    for m in (1.15, w.L - 1.15):
        g.box(w, m - 1.1, m + 1.1, -5.4, .34, 0, .52, faces='flr', c=.03, age=.8, ash=1.0)
        g.box(w, m - 1.0, m + 1.0, .60, 4.50, 0, .30, faces='flr', c=.03, age=.6, ash=1.0)
        g.sweep('Stone', [(m - 1.1, 0), (m + 1.1, 0)], [(.52, .33), (.60, .38), (.66, .48), (.60, .60), (.30, .68)], w=w, caps=True, age=.8, ash=0)
        # Medaillon in quadratischem Rahmen
        g.box(w, m - .58, m + .58, 2.05, 3.21, .28, .36, faces='flrtb', c=.02, age=.42, ash=0)
        g.scheibe(w, m, 2.63, [(.50, .36), (.50, .42), (.44, .44), (.40, .40), (.30, .385), (.18, .43), (0, .46)], segs=20, age=.8, ash=0)
        g.sweep('Stone', [(m - 1.0, 0), (m + 1.0, 0)], [(.30, 4.46), (.36, 4.50), (.52, 4.60), (.54, 4.80), (.30, 4.86)], w=w, caps=True, age=.75, ash=0)
        # Postament über dem Geländer
        g.box(w, m - .95, m + .95, 4.80, 5.72, -.45, .28, faces='flrb', c=.03, age=.55, ash=0)
        a, b, c_, d = [w.xz(m + s, q) for s, q in ((-.95, .28), (.95, .28), (.95, -.45), (-.95, -.45))]
        R = [a, b, c_, d]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep('Stone', R, [(0, 5.62), (.07, 5.66), (.07, 5.76), (.05, 5.78)], closed=True, age=.6, ash=0)
        g.poly('Stone', [(x, 5.78, z) for x, z in gehrung(R, .05)], n=(0, 1, 0), age=.55, ash=0)
        hi = Wand([d, c_]) if (np.array(w.n[0]) @ Wand([d, c_]).n[0]) < 0 else Wand([c_, d])
        g.rect(hi, 0, hi.L, 4.6, 5.70, age=.55, ash=0)
        g.kol(R, 4.5, 5.78)
    gelaender(g, [w.xz(2.15, -.1), w.xz(w.L - 2.15, -.1)], kr)
    gu = lambda x, z: -.25
    fu = lambda x, z: min(-4.2, gelaende.hoehe(x + OX, z + OZ - 7))
    OST = hier([(922.04, -298.96), (861.03, -307.16), (848.73, -309.56), (840.01, -310.9), (839.61, -311.54), (822.07, -314.06), (821.67, -313.63), (812.99, -314.88), (791.75, -317.34), (791.23, -318.39)])       # endet genau an der Ecke des Portalbaus
    futtermauer(g, OST, kr, gu, boesch=.07, fuss=fu, belag=bel)
    gelaender(g, OST[:-1], kr, d=-.10)
    futtermauer(g, hier([(776.34, -320.5), (775.48, -319.62)]), kr, gu, boesch=.07, fuss=fu, kante=1.0, belag=bel)
    for i, (vor, p, nach) in enumerate((((791.75, -317.34), (791.23, -318.39), (776.34, -320.5)), ((791.23, -318.39), (776.34, -320.5), (775.48, -319.62)),
                                        ((776.34, -320.5), (775.48, -319.62), (743.78, -324.35)), ((928.11, -311.5), (922.04, -298.96), (861.03, -307.16)))):
        fugenkern(g, *hier([vor, p, nach]), -6.0, 4.4)
    platte(g, hier([(774.6, -319.9), (777.4, -319.9), (777.4, -316.4), (774.6, -316.4)]), auflage([P0, P1, *hier([(775.48, -319.62)])], kr, 3.4, bel))
    # Dienstpforten im Unterbau
    wo = Wand(OST)
    for x0 in (806.0, 868.0):
        s = min(np.linspace(1, wo.L - 1, 400), key=lambda q: abs(wo.xz(q)[0] + OX - x0))
        x, z = wo.xz(s)
        y = fu(x, z) + .05
        for a, b in ((-.72, -.5), (.5, .72)):
            g.box(wo, s + a, s + b, y - .3, y + 2.25, 0, .52, age=.6, ash=0)
        g.box(wo, s - .8, s + .8, y + 2.05, y + 2.35, 0, .55, age=.65, ash=0)
        tuer(g, wo, s, 1.0, y, y + 2.05, .40, fluegel=1, reihen=2)
    return o, c


def normaluhr(g, x, z, y):
    """dreiseitige Standuhr am Ausgang der Münzgasse"""
    for r, a, b in ((.33, 0, .16), (.29, .16, .24), (.24, .24, .85), (.28, .85, .95), (.19, .95, 1.25)):
        g.lathe('Eisen', (x, z), [(r, y + a), (r, y + b), (0, y + b)], 8, **N0)
    g.lathe('Eisen', (x, z), [(.17, y + 1.25), (.10, y + 1.45), (.085, y + 2.45), (.15, y + 2.60), (.16, y + 2.68), (.07, y + 2.76), (.07, y + 2.90)], 12, **N0)
    m = y + 3.22
    for i in range(3):
        a = math.radians(120 * i + 90 + 7.6)
        t = np.array([-math.sin(a), math.cos(a)])
        n = np.array([math.cos(a), math.sin(a)])
        c = np.array([x, z]) + n * .20
        w = Wand([tuple(c + t * .5), tuple(c - t * .5)])
        if w.n[0] @ n < 0:
            w = Wand([tuple(c - t * .5), tuple(c + t * .5)])
        g.scheibe(w, .5, m, [(.36, -.14), (.36, .06), (.32, .08), (.30, .05)], segs=24, mat='Eisen', **N0)
        g.scheibe(w, .5, m, [(.30, .05), (0, .051)], segs=24, mat='Milchglas', **N0)
        for k in range(12):
            b = math.radians(30 * k)
            p, q = [w.map(np.array([.5 + r * math.sin(b)]), np.array([m + r * math.cos(b)]), np.array([.056]))[0] for r in (.235, .285)]
            stab(g, p, q, .007 if k % 3 else .011)
        for r, b, d in ((.16, 62, .013), (.25, 15, .009)):
            b = math.radians(b)
            p, q = [w.map(np.array([.5 + s * math.sin(b)]), np.array([m + s * math.cos(b)]), np.array([.062]))[0] for s in (-.04, r)]
            stab(g, p, q, d)
    g.lathe('Eisen', (x, z), [(.20, m + .34), (.24, m + .40), (.10, m + .50), (.12, m + .60), (.05, m + .72), (.055, m + .80), (0, m + .90)], 10, **N0)
    g.kol([(x - .3, z - .3), (x + .3, z - .3), (x + .3, z + .3), (x - .3, z + .3)][::-1], y, y + 3)


def mosaik(g, u0=0.0, v0=-12.77):
    """Sternmosaik aus Kleinpflaster am Kopf der Münzgassentreppe: achtstrahliger Stern in gerahmtem Feld auf hellem Grund.

    Die Lagen liegen je 6 mm übereinander, damit sie aus der Entfernung nicht flimmern."""
    def feld(P, lage, mat):
        P = [uv(u0 + a, v0 + b) for a, b in P]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.poly(mat, [(x, YT + .014 + .006 * lage, z) for x, z in P], n=(0, 1, 0), age=.45, ash=1.0)
    rect = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)]
    feld(rect(2.6, 3.1), 0, 'MosaikHell')
    if lmlib.FLACH:
        return
    def rahmen(a, b, br, lage, mat):
        for q in (-1, 1):
            feld([(-a, q * b), (a, q * b), (a, q * (b - br)), (-a, q * (b - br))], lage, mat)
            feld([(q * a, -b + br), (q * a, b - br), (q * (a - br), b - br), (q * (a - br), -b + br)], lage, mat)
    rahmen(1.95, 2.35, .24, 1, 'MosaikDunkel')
    rahmen(1.59, 1.99, .10, 1, 'MosaikRot')
    rahmen(1.49, 1.89, .10, 1, 'MosaikDunkel')
    for q in (-1, 1):                                              # Querbänder vor den beiden Endfeldern
        feld([(-1.39, q * 1.43), (1.39, q * 1.43), (1.39, q * 1.34), (-1.39, q * 1.34)], 1, 'MosaikRot')
        feld([(-1.39, q * 1.34), (1.39, q * 1.34), (1.39, q * 1.25), (-1.39, q * 1.25)], 1, 'MosaikDunkel')
    pol = lambda r, w: (r * math.cos(math.radians(w)), r * math.sin(math.radians(w)))
    for i in range(4):
        feld([pol(.40, 45 + 90 * i - 42), pol(1.28, 45 + 90 * i), pol(.40, 45 + 90 * i + 42), (0, 0)], 1, 'MosaikRot')
    for i in range(4):
        feld([pol(.46, 90 * i - 34), pol(1.24, 90 * i), pol(.46, 90 * i + 34), (0, 0)], 2, 'MosaikDunkel')
    kreis = lambda r: [pol(r, 360 * i / 20) for i in range(20)]
    for n, (r, m) in enumerate(((.46, 'MosaikDunkel'), (.235, 'MosaikRot'), (.165, 'MosaikHell'))):
        feld(kreis(r), 3 + n, m)


def strahler():
    """keine Anstrahlung, nur die Lichtkegel der Wandlaternen in der Durchfahrt"""
    return list(LAMPEN)


def bau():
    g = Geo()
    on, c = nord(g)
    os_ = front(g)
    # Tonne: innen durchgehend 10 m weit, Kämpfer fällt nach Süden mit der Gasse
    t = Op(0, 9.9, -4, .3, 'arch', n=20)
    t.rise, t.top = 2.72, 3.02
    A, B = uv(.05, -19.9), uv(0, -.5)
    tonne(g, A, B, t, -4.4, YG)
    gasse(g, uv(.05, -20.5), uv(0, .2), [(-.09, -4.75), (-.05, -4.42), (0, -4.38), (.45, -3.35), (1, YG - .03), (1.06, YG + .03), (1.10, YG - .35)], 9.9, fahr=5.6)
    for e in (-1, 1):
        lauf(g, e)
        for v in (-19.2, -10.0):
            a, b = uv(e * 4.95, v - 1), uv(e * 4.95, v + 1)
            w = Wand([b, a]) if Wand([b, a]).n[0] @ (UU * -e) > 0 else Wand([a, b])
            from terrasse_west import wandlaterne
            wandlaterne(g, w, 1.0, -.25)
    rueckwand(g)
    mosaik(g)
    x, z = uv(3.6, 14.8)
    normaluhr(g, x, z, gelaende.hoehe(x + OX, z + OZ) - .03)
    # Deckel über dem Gang und Seitenwände (Kollision)
    q = [uv(-7.3, -20.6), uv(7.3, -20.6), uv(7.3, -2.4), uv(-7.3, -2.4)]
    g.col += quad(*[(p[0], YT, p[1]) for p in q])
    for e in (-1, 1):
        p, r = uv(e * 4.95, -20), uv(e * 4.95, 0)
        g.col += quad((p[0], -5.4, p[1]), (r[0], -5.4, r[1]), (r[0], 3, r[1]), (p[0], 3, p[1]))
    return g
