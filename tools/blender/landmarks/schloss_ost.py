"""Residenzschloss, Ost- und Südteil: Front zur Schloßstraße mit Kastenerkern und Torbau, Südostflügel, Front am Taschenberg mit
Haupteingang, zwei runde Ecktürme, Übergang zum Taschenbergpalais.

Der Ostflügel fehlt in den amtlichen Gebäudedaten; Lage, Traufen, Firste und Giebel folgen der Befliegung vom November 2024.
"""
import math

import numpy as np

from schloss_teile import *

INFO = {"file": "schloss_ost.glb", **LAGE, "teilhoehe": 16.0, "zelle": 34.0,
        "notes": "Residenzschloss: Ostflügel an der Schloßstraße, Torbau, Taschenbergfront, runde Ecktürme."}
T = TRAUFE - TIEF_O                          # Traufe
TOR_V, TOR_B, TOR_H = 20.0, 3.4, 2.9        # Durchfahrt zum Kleinen Schlosshof: Lage, Breite, Kämpferhöhe


def erker(g, w, s, b=2.9, t=1.35, karyatiden=True, age=.45):
    """zweigeschossiger Kastenerker auf Konsolen: Kreuzfenster zwischen Karyatiden, Relieffries, Aufsatz mit Wappen"""
    K = dict(age=age, ash=0.0)
    a, e = s - b / 2, s + b / 2
    # Konsolfuß
    g.sweep('Stone', [(a + .35, 0), (a + .35, t - .35), (e - .35, t - .35), (e - .35, 0)],
            [(-.6, 5.4), (-.35, 5.5), (-.30, 5.8), (-.05, 6.1), (0, 6.35), (.22, 6.55), (.35, 6.8), (.35, 7.0)], w=w, **K)
    relief(g, w, a + .4, e - .4, 5.85, 6.5, 'bruest', 3, d=t - .30, age=age)
    # Untersicht geschlossen
    g.poly('Stone', [raum(w, a, 7.0, 0), raum(w, e, 7.0, 0), raum(w, e, 7.0, t), raum(w, a, 7.0, t)], n=(0, -1, 0), **K)
    seiten_ = [Wand([w.xz(a, 0), w.xz(a, t)]), Wand([w.xz(a, t), w.xz(e, t)]), Wand([w.xz(e, t), w.xz(e, 0)])]
    for k, (y0, y1, ya, yb) in enumerate(((7.0, 12.0, 8.15, 11.2), (12.0, 17.1, 13.25, 16.75))):
        for i, q in enumerate(seiten_):
            if i == 1:
                m = q.L / 2
                ops = [Op(m - .42, .68, ya, yb, 'rect' if k == 0 else 'arch'), Op(m + .42, .68, ya, yb, 'rect' if k == 0 else 'arch')]
                if k:
                    ops = [Op(o.c, o.w, o.y0, o.y1 - .35, 'arch') for o in ops]
            else:
                ops = [Op(q.L / 2, .52, ya, yb)]
            for o in ops:
                g.fenster(q, o, .18, frame=[(.09, 0), (.09, .05), (0, .02)], cols=2 if i == 1 else 1, rows=4, bar=.035, rahmen=.05, holz='FrameBraun', **K)
            g.panel(q, 0, q.L, y0, y1, ops, 0, 'Stone', **K)
            relief(g, q, .10, q.L - .10, y0 + (.05 if k == 0 else .12), y0 + (1.0 if k == 0 else 1.1), 'bruest', (2, 1)[k] if i == 1 else 4, d=.03, age=age)
        for q, x in ((seiten_[1], .22), (seiten_[1], b - .22)):
            if karyatiden and k == 0:
                g.box(q, x - .20, x + .20, y0 + 1.05, y0 + 1.5, 0, .26, 'Stone', faces='flrt', **K)
                xx, zz = q.xz(x, .17)
                g.fig('heil_c' if x < 1 else 'heil_h', xx, y0 + 1.5, zz, q.yaw(x), 2.75)
            else:
                g.pilaster(q, x, .32, .10, y0 + (1.0 if k == 0 else 1.15), y1 - .1, full=False, age=age)
        g.sweep('Stone', [(a, 0), (a, t), (e, t), (e, 0)], [(0, y1 - .14), (.10, y1 - .08), (.22, y1), (.22, y1 + .08), (0, y1 + .14)], w=w, **K)
    g.sweep('Stone', [(a, 0), (a, t), (e, t), (e, 0)], [(0, 17.0), (.06, 17.1), (.06, 17.4), (.24, 17.55), (.34, 17.75), (.34, 17.85), (-.6, 17.95)], w=w, **K)
    g.poly('CopperDark', [raum(w, a, 17.93, 0), raum(w, e, 17.93, 0), raum(w, e, 17.93, t), raum(w, a, 17.93, t)], n=(0, 1, 0), age=.5, ash=0)
    # Aufsatz
    kur = [(s - b * .42, 17.88), (s + b * .42, 17.88), (s + b * .40, 18.2), (s + b * .24, 18.4), (s + b * .20, 19.0), (s, 19.4), (s - b * .20, 19.0), (s - b * .24, 18.4), (s - b * .40, 18.2)]
    brett(g, w, kur, t - .22, t - .02, 'Stone', **K)
    relief(g, w, s - .62, s + .62, 17.95, 19.2, 'kart', 0, d=t + .01, age=age)
    obelisk(g, *raum(w, s, 19.32, t - .12), .9, .10, 0, 'Stone', age=age)


def rundturm(g, c, r=4.4, tuer=None, age=.42):
    """runder Eckturm: Bossenerdgeschoss, zwei Altane, zurückgesetzter Aufsatz mit Rundbogenfenstern, dunkle Kuppel, grüne Laterne"""
    N = 8
    ring = kreis(c, r, 48, 90)
    w = Wand(ring, glatt=True)
    L = w.L
    K = dict(age=age, ash=0.0)
    rr = ring[:-1]
    g.sweep('Stone', rr, SOCKEL, closed=True, age=age + .18, ash=0)
    ops = []
    for i in range(N):
        s = L * (i + .5) / N
        if tuer == i:
            o = Op(s, 1.5, -1.0, 2.3, 'arch')
            g.fenster(w, o, .5, frame=[(.30, 0), (.30, .14), (.18, .20), (.05, .12), (0, .05)], glas=None, **K)
            q = o.ss(w.ds)
            g.between(w, q, o.lo(q), o.hi(q), -.4, 'Wood', age=0, ash=0)
            relief(g, w, s - .9, s + .9, 3.6, 5.3, 'kart', 1, d=.10, age=age)
        else:
            o = Op(s, 1.3, 2.4, 4.4, 'arch')
            g.fenster(w, o, .45, frame=[(.12, 0), (.12, .05), (0, .02)], cols=2, rows=4, bar=.045, holz='FrameBraun', **K)
            gitter(g, w, o, d=.0)
            keilsteine(g, w, o, .55, .06, 9, .10, age=age)
        ops.append(o)
    g.panel(w, 0, L, .3 if tuer is not None else 1.2, 6.4, [Op(o.c, o.w, max(o.y0, .3), o.y1, o.kind) for o in ops], .02, 'Bossen', ash=1.0, age=age + .06)
    rundaltan(g, c, r, 6.4, .78, 'bruest', age + .30)
    for k, (y0, y1, ya, yb) in enumerate(((6.9, 12.4, 8.25, 11.35), (12.4, 17.6, 13.4, 16.4))):
        ops = []
        for i in range(N):
            s = L * (i + .5) / N
            o = Op(s, 1.15, ya, yb)
            fenster_stein(g, w, o, age=age, dep=.36)
            ohren(g, w, o.a - .28, o.b + .28, ya, yb, age=age)
            ops.append(o)
            if i % 2 == k:
                aufsatz(g, w, s, yb + .25, 1.5, 'g', age=age + .1)
            relief(g, w, s - .55, s + .55, y0 + .16, y0 + .82, 'bruest', (i + k * 2) % 5, d=.02, age=age + .06)
            # Wandvorlagen zwischen den Fenstern, unten mit Trophäen
            m = L * i / N
            for t in (-.42, .42):
                g.box(w, m + t - .16, m + t + .16, y0 + .1, y1 - .2, 0, .12, 'Stone', faces='flr', age=age + .1, ash=0)
            relief(g, w, m - .24, m + .24, y0 + .6, y1 - .7, 'hoch', (i * 2 + k) % 6, d=.03, age=age + .12)
        g.panel(w, 0, L, y0, y1, ops, 0, 'Stone', ash=1.0, age=age)
        g.sweep('Stone', rr, [(0, y1 - .22), (.10, y1 - .14), (.18, y1 - .02), (.18, y1 + .06), (0, y1 + .12)], closed=True, **K)
    relief(g, w, 0, L, 17.72, 18.4, 'ranke', 0, d=.03, age=age + .1)
    rundaltan(g, c, r, 18.6, .85, None, age + .1)
    g.rect(w, 0, L, 17.6, 18.7, 0, 'Stone', ash=1, age=age)
    # Aufsatz
    ro = 3.85
    w = Wand(kreis(c, ro, 40), glatt=True)
    L = w.L
    r2 = kreis(c, ro, 40)[:-1]
    o1, o2 = [], []
    for i in range(N):
        s = L * (i + .5) / N
        o = Op(s, .9, 20.4, 21.4, 'arch')
        g.fenster(w, o, .3, frame=[(.20, 0), (.20, .06), (.05, .09), (0, .03)], cols=2, rows=2, bar=.04, rahmen=.05, holz='FrameBraun', **K)
        o1.append(o)
        o = Op(s, 1.15, 23.7, 26.1, 'arch')
        g.fenster(w, o, .35, frame=[(.26, 0), (.26, .08), (.16, .13), (.05, .09), (0, .04)], cols=2, rows=5, bar=.04, rahmen=.06, holz='FrameBraun', **K)
        keilsteine(g, w, o, .42, .08, 5, .12, 'Stone', age=age + .05)
        o2.append(o)
        g.box(w, s - .7, s + .7, 23.42, 23.66, 0, .30, 'Stone', faces='flrtb', **K)
        for t in np.linspace(-.5, .5, 5):
            x, z = w.xz(s + t, .16)
            g.baluster(x, z, 23.66, .75, .06, 6, age=age)
        g.box(w, s - .68, s + .68, 24.4, 24.54, .04, .28, 'Stone', faces='flrtb', **K)
        m = L * i / N
        g.box(w, m - .30, m + .30, 23.1, 27.0, 0, .16, 'Stone', faces='flr', c=.03, age=age + .12, ash=0)
    g.panel(w, 0, L, 19.0, 22.4, o1, 0, 'Stone', ash=1.0, age=age + .06)
    g.panel(w, 0, L, 22.4, 27.4, o2, 0, 'Stone', ash=1.0, age=age + .12)
    g.sweep('Stone', r2, [(0, 22.2), (.10, 22.3), (.24, 22.5), (.24, 22.65), (.02, 22.8), (.02, 23.1)], closed=True, age=age + .2, ash=0)
    g.sweep('Stone', r2, [(0, 27.0), (.10, 27.1), (.10, 27.35), (.24, 27.5), (.50, 27.65), (.50, 27.85), (.58, 28.0), (.62, 28.2), (.62, 28.3), (-.2, 28.4)], closed=True, age=age + .3, ash=0)
    zahnschnitt(g, w, 0, L, 27.35, .16, .18, .14, .1, .4, age=age + .2)
    # Kuppel mit vier Lukarnen
    kp = [(ro + .50, 28.32), (ro + .36, 28.5), (ro + .20, 28.8)] + [((ro + .18) * math.cos(a) ** .80, 29.0 + 4.95 * math.sin(a)) for a in np.linspace(.03, 1.30, 13)] + [(.95, 34.0)]
    g.lathe('Kuppelblech', c, kp, 32, age=.55, ash=0)
    for i in range(4):
        a = math.radians(90 * i + 45)
        ca, sa = math.cos(a), math.sin(a)
        P, Q = (c[0] + (ro + .1) * ca + .8 * sa, c[1] + (ro + .1) * sa - .8 * ca), (c[0] + (ro + .1) * ca - .8 * sa, c[1] + (ro + .1) * sa + .8 * ca)
        q = Wand([P, Q])
        if q.n[0] @ np.array([ca, sa]) < 0:
            q = Wand([Q, P])
        o = Op(.8, .72, 29.1, 30.0, 'arch')
        g.fenster(q, o, .15, frame=[(.16, 0), (.16, .08), (.04, .1), (0, .03)], cols=2, rows=2, bar=.04, rahmen=.05, holz='FrameBraun', age=age + .3)
        g.panel(q, .1, 1.5, 28.4, 30.6, [o], 0, 'Stone', age=age + .3)
        flanken(g, q, .1, 1.5, 28.4, 30.6, -1.6, 0, 'Stone', age=age + .3)
        haube(g, q, .8, 30.6, 1.9, 'seg', .42, .20, .30, age=age + .3)
        brett(g, q, [(-.1, 30.58), (1.7, 30.58), (1.3, 30.85), (.8, 31.02), (.3, 30.85)], -1.5, 0, 'Stone', age=age + .3)
        for t in (-.05, 1.65):
            g.scheibe(q, t, 28.9, [(.28, -.1), (.28, .1), (.18, .12), (.12, .04), (0, .14)], 9, age=age + .3, ash=0)
        obelisk(g, *raum(q, .8, 31.0, -.1), .8, .08, 0, age=age + .3)
    # Laterne in hellem Grünspan
    R8 = ring8(c, 1.0)
    G = dict(age=.24, ash=0.0)
    M = 'CopperGreen'
    g.sweep(M, R8, [(.22, 33.75), (.30, 34.0), (.30, 34.2), (.05, 34.3), (.05, 34.8), (.12, 34.86), (.12, 34.94), (-.8, 34.98)], closed=True, **G)
    for i in range(8):
        q = Wand([R8[i], R8[(i + 1) % 8]])
        o = Op(q.L / 2, q.L - .28, 34.9, 36.3, 'arch')
        g.fenster(q, o, .16, frame=[(.05, 0), (.05, .05), (0, .04)], glas=None, mat=M, **G)
        g.panel(q, 0, q.L, 34.9, 37.0, [o], 0, M, **G)
        wi = Wand([q.xz(q.L - .07, -.16), q.xz(.07, -.16)])
        g.panel(wi, 0, wi.L, 34.9, 37.0, [Op(wi.L / 2, o.w, o.y0, o.y1, 'arch')], 0, M, **G)
    g.sweep(M, R8, [(0, 36.9), (.10, 36.95), (.34, 37.05), (.38, 37.2), (.22, 37.4), (.10, 37.8), (-.12, 38.3), (-.45, 38.7), (-.70, 39.0)], closed=True, **G)
    spitze(g, c, 38.9, 5.0, M, yaw=.4)
    g.kol(ring8(c, r + .1), -2, 19.1)
    g.kol(ring8(c, ro + .1), 19.1, 33)


def rundaltan(g, c, r, y, aus, brust, age):
    """umlaufender Altan am Rundturm: Konsolen, Platte, Reliefbrüstung oder Balustrade mit Kugeln"""
    K = dict(age=age, ash=0.0)
    w = Wand(kreis(c, r, 48), glatt=True)
    rr = kreis(c, r, 48)[:-1]
    n = 16
    for i in range(n):
        konsole(g, w, w.L * (i + .5) / n, y - .85, y + .06, .42, aus * .84, age=age)
    g.sweep('Stone', rr, [(0, y + .04), (aus * .9, y + .06), (aus * .9, y + .18), (aus, y + .28), (aus + .06, y + .40), (aus + .06, y + .48), (-.8, y + .52)], closed=True, **K)
    q = Wand(kreis(c, r + aus - .22, 48), glatt=True)
    rq = kreis(c, r + aus - .22, 48)[:-1]
    m = 16
    for i in range(m):
        s0, s1 = q.L * i / m, q.L * (i + 1) / m
        x, z = q.xz(s0, 0)
        g.sweep('Stone', vierkant(x, z, .20, math.atan2(x - c[0], z - c[1])), [(.03, y + .46), (.03, y + .64), (0, y + .68), (0, y + 1.42), (.05, y + 1.50), (.05, y + 1.62), (-.1, y + 1.66)], closed=True, smooth=False, **K)
        if brust:
            relief(g, q, s0 + .2, s1 - .2, y + .58, y + 1.36, brust, i % 5, d=.085, age=age)
        else:
            g.balustrade(q, s0 + .2, s1 - .2, y + .48, 1.08, .28, 0, .32, r=.085, age=age)
            if i % 2 == 0:
                kugel(g, x, y + 1.62, z, .20, age=age)
    if brust:
        g.sweep('Stone', rq, [(.08, y + .5), (.08, y + 1.42), (.14, y + 1.46), (.14, y + 1.58), (-.14, y + 1.60), (-.14, y + 1.44), (-.08, y + 1.4), (-.08, y + .5)], closed=True, **K)


def haupteingang(g, w, s):
    """Eingang am Taschenberg: gequaderter Bogen, zwei gebauchte Säulen, Löwenmaske, verkröpftes Gebälk mit Kugeln, Laternen"""
    K = dict(age=.36, ash=0.0)
    o = Op(s, 2.5, -1.0, 2.35, 'arch')
    keilsteine(g, w, o, 1.05, .16, 11, .14, 'Bossen', d0=.10, age=.38)
    g.fenster(w, o, 2.2, d=.24, frame=[(.05, 0), (0, 0)], glas=None, sill=False, **K)
    q = o.ss()
    g.between(w, q, o.lo(q), np.minimum(o.hi(q), 2.35), -1.95, 'Wood', age=0, ash=0)
    g.between(w, q, np.full_like(q, 2.35), o.hi(q), -1.95, 'Glass', age=0, ash=0)
    x, z = w.xz(s, .42)
    g.fig('maske', x, 3.55, z, w.yaw(s), 1.0)
    for t in (-2.15, 2.15):
        for y in np.arange(.85, 3.7, .74):
            g.lathe('Bossen', (s + t, .78), [(.44, y), (.50, y + .05), (.50, y + .64), (.44, y + .70), (.42, y + .74)], 16, w=w, **K)
        g.lathe('Stone', (s + t, .78), [(.60, .45), (.62, .60), (.54, .75), (.48, .86)], 16, w=w, **K)
        g.lathe('Stone', (s + t, .78), [(.42, 3.78), (.46, 3.86), (.46, 3.96), (.60, 4.1), (.60, 4.22)], 16, w=w, **K)
        g.box(w, s + t - .68, s + t + .68, -1.4, .46, 0, 1.44, 'Stone', faces='flrt', c=.05, **K)
        # Laterne am Wandarm
        g.tube('Eisen', [raum(w, s + t, 2.3, 1.25), raum(w, s + t, 2.5, 1.5), raum(w, s + t, 2.9, 1.55)], .03, 5, age=0, ash=0)
        P = raum(w, s + t, 2.9, 1.55)
        g.lathe('FrameWhite', (P[0], P[2]), [(.10, 2.9), (.19, 3.4)], 6, age=0, ash=0)
        g.lathe('Eisen', (P[0], P[2]), [(.21, 3.4), (.22, 3.44), (.08, 3.62), (.03, 3.7), (.0, 3.8)], 6, age=0, ash=0)
    g.sweep('Stone', kropf(w, [(s - 2.15, 1.3, 1.36), (s + 2.15, 1.3, 1.36), (s, 3.0, 1.2)], s - 3.0, s + 3.0), [(0, 4.2), (.02, 4.45), (.0, 4.5), (0, 4.62), (.12, 4.68), (.28, 4.86), (.28, 4.98), (-1.3, 5.1)], **K)
    for t in (-2.15, 2.15):
        kugel(g, *raum(w, s + t, 5.02, .85), .36, age=.55)


def torbau(g, w, s, b=10.4, t=2.7):
    """vortretender Torbau an der Schloßstraße: Bossenecken, Portal mit Rustikasäulen, Löwen und Wappengruppe, Balustrade"""
    a, e = s - b / 2, s + b / 2
    f = Wand([w.xz(a, t), w.xz(e, t)])
    li, re = Wand([w.xz(a, 0), w.xz(a, t)]), Wand([w.xz(e, t), w.xz(e, 0)])
    K = dict(age=.74, ash=0.0)
    m = b / 2
    o = Op(m, TOR_B, -1.0, TOR_H, 'arch')
    fe = [Op(m - 3.9, .95, 2.3, 4.2), Op(m + 3.9, .95, 2.3, 4.2)]
    of = [Op(m - 3.9, 1.05, 7.4, 9.9), Op(m, 1.5, 7.4, 10.1), Op(m + 3.9, 1.05, 7.4, 9.9)]
    for q in fe + of:
        fenster_stein(g, f, q, age=.6)
        if q in fe:
            gitter(g, f, q, d=-.05)
    g.fenster(f, o, 3.4, frame=[(.10, 0), (.10, .10), (0, .06)], glas=None, sill=False, age=.5)
    # Der Gang verbindet beide Bögen und läuft deshalb leicht schräg. Rechtwinklig zur Straße ragte er 2,5 m in den Kleinen Hof
    hof = Wand([(23.5, 17.0), (22.9, 35.5)])
    oi = Op(float(np.interp(TOR_V, [17.0, 35.5], [0, hof.L])), TOR_B, -1.0, TOR_H, 'arch')
    A, B = [np.array([(*(lambda q: (q[0], y, q[1]))(q_.xz(s_, d_)),) for s_, y in c]) for q_, c, d_ in ((f, o.contour(), -3.4), (hof, oi.contour()[::-1], -.45))]
    tt = np.linspace(0, 1, 9)
    V = A[:, None] * (1 - tt)[None, :, None] + B[:, None] * tt[None, :, None]
    mitte = V.mean(0, keepdims=True)
    mitte[..., 1] = 1.6
    lang = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))])
    N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
    N *= np.where((N * (mitte - V)).sum(2, keepdims=True) < 0, -1, 1)
    g.grid('Stone', V, N, np.stack([np.repeat((tt * np.linalg.norm(A[0] - B[0]))[None], len(A), 0), np.repeat(lang[:, None], 9, 1)], -1), age=.45, ash=0)
    keilsteine(g, f, o, .75, .16, 13, .20, 'Bossen', age=.66)
    g.panel(f, 0, b, -1.4, 6.3, [Op(o.c, o.w, -1.4, o.y1, 'arch')] + fe, 0, 'Stone', ash=1, age=.62)
    g.panel(f, 0, b, 6.3, 11.3, of, 0, 'Stone', ash=1, age=.58)
    for q in (li, re):
        oo = [Op(q.L / 2, .7, 2.3, 4.2), Op(q.L / 2, .7, 7.4, 9.9)]
        for p in oo:
            fenster_stein(g, q, p, age=.6, cols=1)
        g.panel(q, 0, q.L, -1.4, 6.3, oo[:1], 0, 'Stone', ash=1, age=.62)
        g.panel(q, 0, q.L, 6.3, 11.3, oo[1:], 0, 'Stone', ash=1, age=.58)
    for q, x in ((f, .55), (f, b - .55), (li, q.L - .4), (re, .4)):
        rustika(g, q, x, 1.1 if q is f else .8, 0, 11.0, .14, .06, age=.76)
    # Rustikasäulen
    for x in (m - 2.95, m - 2.2, m + 2.2, m + 2.95):
        for y in np.arange(.9, 4.0, .76):
            g.lathe('Bossen', (x, .62), [(.31, y), (.36, y), (.42, y + .04), (.42, y + .42), (.36, y + .46), (.31, y + .48), (.31, y + .76)], 14, w=f, age=.74, ash=0)
        g.box(f, x - .44, x + .44, -1.4, .9, 0, 1.08, 'Stone', faces='flrt', **K)
        g.lathe('Stone', (x, .62), [(.31, 4.2), (.40, 4.32), (.44, 4.45)], 14, w=f, **K)
    g.sweep('Stone', kropf(f, [(m - 2.57, 1.75, 1.05), (m + 2.57, 1.75, 1.05), (m, 3.38, .6)], m - 3.7, m + 3.7), [(0, 4.45), (.04, 4.62), (0, 4.66), (0, 5.05), (.16, 5.15), (.34, 5.32), (.34, 5.44), (-1.0, 5.5)], **K)
    for t2, nm in ((-2.6, 'greif'), (2.6, 'greif')):
        x, z = f.xz(m + t2, .6)
        g.fig(nm, x, 5.45, z, f.yaw(m) + (.9 if t2 < 0 else -.9), 1.9)
    for t2, nm in ((-1.35, 'held'), (1.35, 'heil_g')):
        x, z = f.xz(m + t2, .55)
        g.fig(nm, x, 5.45, z, f.yaw(m), 2.2)
    relief(g, f, m - .9, m + .9, 3.95, 5.4, 'kart', 0, d=.78, age=.7)
    ring = [(0, t), (b, t)]
    alle = [w.xz(a, 0), w.xz(a, t), w.xz(e, t), w.xz(e, 0)]
    g.sweep('Stone', alle, [(0, 10.7), (.06, 10.75), (.06, 10.92), (.12, 11.0), (.30, 11.12), (.42, 11.28), (.42, 11.4), (-.6, 11.46)], **K)
    g.sweep('Stone', alle, [(0, 6.2), (.10, 6.26), (.10, 6.42), (0, 6.5)], **K)
    g.poly('Stone', [(x, 11.42, z) for x, z in alle], n=(0, 1, 0), **K)
    for q in (li, f, re):
        n = max(1, round(q.L / 2.6))
        for i in range(n):
            g.balustrade(q, q.L * i / n + .26, q.L * (i + 1) / n - .26, 11.42, 1.05, .32, -.20, .34, age=.72)
        for i in range(n + 1):
            if q is f or 0 < i < n:
                g.pfosten(q, min(max(q.L * i / n, .22), q.L - .22), .5, 11.42, 1.05, .46, -.20, age=.72)
                kugel(g, *raum(q, min(max(q.L * i / n, .22), q.L - .22), 12.46, -.2), .24, age=.75)
    x0 = m - TOR_B / 2
    for p, q in ((0, x0), (m + TOR_B / 2, b)):
        g.kol([f.xz(p, 0), f.xz(q, 0), f.xz(q, -t), f.xz(p, -t)], -2, 11.4)


def bau():
    g = Geo()
    g.vorhang = True
    g.age = .4
    paar = lambda *m: [(q + e, 1.05, .85, 2.95) for q in m for e in (-.72, .72)]
    bog = lambda *m: [(q + e, .8, .80, 2.15, 'arch') for q in m for e in (-.62, .62)]
    steil = (FIRST_O - T) / 8.05
    # ===== Schloßstraße, Hauptflügel (s läuft von Süden nach Norden)
    f1 = Wand([(39.2, 5.4), (47.7, -37.6)])
    L = f1.L
    front(g, f1, 0, L, [(2.35, 'e'), (5.7, 'p', 'd'), (9.0, 'e'), (12.4, 'e', 'd'), (15.8, 'e'), (19.2, 'e', 'd'), (22.6, 'e'), (26.0, 'p'), (30.2, 'e', 'd'), (34.7, 'p'), (38.0, 'e')], putz='SchlossRosa', eck=[(0, 1), (31.45, 1), (L, -1)], tief=TIEF_O)
    erker(g, f1, 40.7, 2.8)
    for s, br, al in ((5.7, 11.0, .5), (38.3, 10.8, .58)):
        giebel(g, f1, s, T + .15, [(br, 4.1, paar(-2.3, 2.3)), (6.8, 3.6, bog(0)), (3.8, 2.9, [(0, .9, .85, 1.7, 'oval')])], feld='SchlossRosa', age=al, dachfuss=2.8, dach=9, steig=.62)
    for s in (13.0, 17.4, 22.9, 28.8):
        zwerchhaus(g, f1, s, 20.1, steil, b=2.0, h=2.3, age=.5, traufe=T)
    for s in (15.2, 20.1, 25.8, 31.2):
        luke(g, f1, s, 24.6, steil, 1.0, 1.0, traufe=T)
    # ===== Abschnitt am Torbau: glatte Wand mit kleinen Rundbogenfenstern dicht unter dem Hauptgesims
    f2 = Wand([(36.0, 27.0), (39.2, 5.4)])
    st = f2.L * (27.0 - TOR_V) / 21.6
    front(g, f2, 0, f2.L, [(1.75, 'e'), (st - 3.2, 'e'), (st, 'e'), (st + 3.2, 'e'), (st + 6.4, 'e'), (st + 9.6, 'e'), (st + 12.6, 'e')], putz='SchlossWeiss', tuer=[(st - 5.0, st + 5.0, TOR_H + TOR_B / 2 + .25)], og=(OG[0], (14.3, 16.3)), rows=(4, 3), tief=TIEF_O)
    torbau(g, f2, st)
    for s in (9.4, 14.6, 18.4):
        zwerchhaus(g, f2, s, 20.1, (29.4 - T) / 6.9, b=1.8, h=2.2, age=.4, traufe=T)
    # ===== Südostflügel bis zum Eckturm
    f3 = Wand([(36.72, 62.2), (36.0, 27.0)])
    front(g, f3, 0, f3.L, [(4.6, 'e'), (8.2, 'e'), (14.25, 'p', 'd'), (18.2, 'e'), (21.6, 'e'), (25.6, 'p', 'd'), (29.8, 'e'), (33.15, 'e')], putz='SchlossRosa', eg='bogen', eck=[(12.0, -1), (f3.L, -1)], tief=TIEF_O)
    erker(g, f3, 6.4, 2.8)
    giebel(g, f3, 7.4, T + .15, [(9.0, 4.2, paar(-1.7, 1.7)), (5.4, 3.9, bog(0)), (3.0, 3.1, [(0, .8, .9, 1.7, 'oval')])], feld='SchlossRosa', age=.36, dachfuss=2.8, dach=7)
    # der große weiße Giebel sitzt über dem Knick der Straßenfront, seine Ebene liegt quer über der Ecke
    fg = Wand([(36.1, 32.2), (37.0, 20.2)])
    giebel(g, fg, 6.1, T + .15, [(12.2, 4.2, paar(-3.6, 0, 3.6)), (7.8, 3.8, [(q, .85, .85, 2.3, 'arch') for q in (-1.6, 0, 1.6)]), (4.6, 3.0, [(0, 1.0, .9, 1.9, 'oval')])], feld='SchlossWeiss', age=.22, dach=7, d=-.30)
    for s in (14.6, 18.4, 23.6, 27.4):
        zwerchhaus(g, f3, s, 20.1, (FIRST_SO - T) / 6.9, b=2.0, h=2.3, age=.36, traufe=T)
    # ===== Taschenberg, Südfront (s läuft nach Osten); beide Enden verschwinden in den Rundtürmen
    D4 = 1.1
    f4 = Wand([(-17.29, 62.06), (31.4, 68.18)])
    m = 24.2 + D4
    front(g, f4, 0, f4.L, [(s + D4,) + a for s, *a in [(2.8, 'e'), (6.1, 'p', 'd'), (9.4, 'e'), (13.4, 'e'), (17.0, 'e'), (20.6, 'e'), (24.2, 'p', 'd'), (27.8, 'e'), (31.2, 'e'), (34.6, 'e'), (38.0, 'e'), (41.3, 'p', 'd'), (44.6, 'e')] for a in (tuple(a),)],
          putz='SchlossRosa', eg='bogen', tuer=[(m - 1.25, m + 1.25)], eck=[(11.4 + D4, -1), (36.0 + D4, 1)], tief=TIEF_O)
    haupteingang(g, f4, m)
    steil = (FIRST_S - T) / 8.4
    for s in (6.2, 41.1):
        giebel(g, f4, s + D4, T + .15, [(9.4, 3.9, paar(-1.9, 1.9)), (5.8, 3.3, bog(0)), (3.2, 2.5, [])], feld='SchlossRosa', age=.36, dachfuss=2.8, dach=7)
    zwerchhaus(g, f4, 23.2 + D4, 20.1, steil, b=2.8, h=3.3, age=.40, traufe=T)
    for s in (15.7, 19.2, 27.0, 30.6):
        zwerchhaus(g, f4, s + D4, 20.1, steil, b=2.0, h=2.3, age=.42, traufe=T)
    for s in (13.8, 17.4, 28.8, 33.0):
        luke(g, f4, s + D4, 24.6, steil, 1.0, 1.0, traufe=T)
    # ===== Westseite zum Bärengarten
    # beginnt an der Südwand des Bärengartenflügels, die 1,6 m hinter dem amtlichen Umriss steht (schloss_west)
    f5 = Wand([(-19.74, 28.7), (-20.72, 54.9)])
    front(g, f5, 0, f5.L, [(4.0, 'e'), (7.75, 'p'), (12.25, 'p'), (16.0, 'e'), (19.8, 'p', 'd'), (23.2, 'e')], putz='SchlossRosa', eck=[(0, 1)], tief=TIEF_O)
    giebel(g, f5, 19.8, T + .15, [(9.0, 3.7, paar(-1.9, 1.9)), (5.4, 3.1, bog(0)), (3.0, 2.3, [])], feld='SchlossRosa', age=.5, dachfuss=2.8, dach=5)
    for s in (7.4, 13.4):
        zwerchhaus(g, f5, s, 20.1, (27.6 - T) / 5.7, b=1.8, h=2.2, age=.5, traufe=T)
    # ===== Ecktürme
    rundturm(g, (32.85, 64.0), tuer=0)
    rundturm(g, (-17.5, 57.65), age=.55)
    # ===== Übergang zum Taschenbergpalais
    # das Ende steckt in der Palaiswand (taschen.glb): sie steht 0,15 bis 0,34 m hinter dem Punkt (-20,0 / 71,4)
    uebergang_stein(g, (-18.4, 62.0), (-20.09, 71.9))
    # ===== Dächer
    satteldach(g, (40.6, -44.0), (30.2, 8.5), 8.05, (T, TRAUFE_HOF), FIRST_O)
    satteldach(g, (30.9, 5.0), (29.4, 27.5), 6.9, T, 29.4)
    satteldach(g, (29.4, 27.0), (29.5, 41.0), 6.9, T, FIRST_SO)
    satteldach(g, (28.3, 41.0), (28.7, 61.5), (8.1, 7.3), T, 30.2)
    satteldach(g, (-12.6, 54.0), (30.4, 59.5), (7.2, 8.4), T, FIRST_S)
    # Bärengartenflügel: nach Westen geneigt, dahinter flach bis an den Kleinen Schlosshof
    satteldach(g, (-14.1, 23.4), (-14.8, 56.0), 5.7, T, 27.6, links=False)
    # Flachdach und Brandwand beginnen erst hinter dem First des Südflügels, weiter nördlich ständen sie quer im Kleinen Hof
    g.poly('RoofMetal', [(-14.4, 27.55, 40.2), (-6.5, 27.35, 40.2), (-6.5, 27.35, 53.0), (-14.75, 27.55, 53.0)], n=(0, 1, 0), age=.4, ash=0)
    g.poly('SchlossPutz', [(-6.5, 14.0, 40.2), (-6.5, 14.0, 53.0), (-6.5, 27.36, 53.0), (-6.5, 27.36, 40.2)], n=(1, 0, 0), age=.4, ash=0)
    # Schornsteine nach der Befliegung: u, v, Oberkante, halbe Länge, Bögen, längs zu v
    for x, z, y, a, n, laengs in ((39.0, -40.0, 32.2, .7, 1, 1), (36.9, -28.9, 32.2, .7, 1, 1), (35.5, -22.5, 32.2, .7, 1, 1), (34.4, -15.4, 32.2, .7, 1, 1), (32.8, -8.8, 32.2, .7, 1, 1),
                                  (27.8, 42.8, 31.6, .9, 2, 1), (28.8, 50.4, 31.8, .9, 2, 1), (4.7, 40.4, 30.4, .8, 1, 0), (12.0, 40.4, 30.6, .8, 1, 0), (18.9, 40.7, 30.6, .8, 1, 0), (-1.7, 50.2, 28.4, .8, 1, 1),
                                  (-15.2, 35.6, 30.2, .8, 1, 1), (-15.3, 43.4, 29.2, .8, 1, 1), (-6.2, 54.3, 31.5, .8, 1, 0)):
        schornstein(g, x, z, y - 5.2, y, a, .46, math.pi / 2 * laengs, mat='SchlossRosa', boegen=n)
    # ===== Kollision mit freier Durchfahrt
    a, b = TOR_V - TOR_B / 2, TOR_V + TOR_B / 2
    au = lambda v: 39.2 - (v - 5.4) * 3.2 / 21.6
    g.kol([(22.9, 5.5), (39.3, 5.4), (47.8, -37.6), (31.3, -37.2)], -2, 19)
    g.kol([(22.9, 5.5), (23.5, a), (au(a) + .1, a), (39.3, 5.4)], -2, 19)
    g.kol([(23.4, b), (22.9, 35.5), (22.9, 52.0), (30.0, 68.1), (36.8, 61.0), (36.1, 27.0), (au(b) + .1, b)], -2, 19)
    g.kol([(-14.6, 62.5), (30.0, 68.1), (22.9, 35.5), (-8.5, 35.0), (-8.5, 17.0), (-15.0, 17.0), (-15.2, 28.7), (-19.85, 28.7), (-20.8, 54.4)], -2, 19)
    return g


def uebergang_stein(g, a, b, breit=3.1):
    """gemauerter Übergang zum Taschenbergpalais: Korbbogen, drei Fenster je Seite, flaches Kupferdach"""
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])
    h = breit / 2
    K = dict(age=.5, ash=0.0)
    L = float(np.linalg.norm(b - a))
    x = np.linspace(0, L, 15)
    ub = 5.0 + 1.9 * np.sqrt(np.maximum(0, 1 - ((x - L / 2) / (L / 2 + .01)) ** 2))
    for p, q in ((a + n * h, b + n * h), (b - n * h, a - n * h)):
        w = Wand([tuple(p), tuple(q)])
        ops = [Op(L * (i + .5) / 3, 1.2, 8.1, 10.3) for i in range(3)]
        for o in ops:
            fenster_stein(g, w, o, age=.45)
        g.between(w, x, ub, np.full(15, 7.3), 0, 'Stone', age=.5, ash=1)
        g.panel(w, 0, L, 7.3, 11.4, ops, 0, 'Stone', age=.45, ash=1)
        g.sweep('Stone', [(float(u), float(v)) for u, v in zip(x, ub)], [(.35, 0), (.35, .08), (0, .08), (0, 0)], w=w, plane='v', caps=True, **K)
        zug(g, w, 0, L, [(0, 7.2), (.12, 7.28), (.16, 7.42), (0, 7.5)], age=.6)
        zug(g, w, 0, L, [(0, 11.1), (.1, 11.2), (.1, 11.35), (.35, 11.5), (.4, 11.7), (-.2, 11.8)], age=.6)
    P = lambda s, d, y: (a[0] + t[0] * s + n[0] * d, y, a[1] + t[1] * s + n[1] * d)
    for s, q in ((0, -1), (L, 1)):                          # Stirnseiten: Der Gang endet stumpf an den Nachbarbauten
        g.poly('Stone', [P(s, -h, 5.0), P(s, h, 5.0), P(s, h, 11.75), P(s, 0, 12.5), P(s, -h, 11.75)], n=(t[0] * q, 0, t[1] * q), **K)
    V = np.array([[P(s, -h, y), P(s, h, y)] for s, y in zip(x, ub)])
    N = np.zeros(V.shape)
    N[..., 1] = -1
    g.grid('Stone', V, N, np.stack([np.repeat(x[:, None], 2, 1), np.repeat([[0, breit]], 15, 0)], -1), **K)
    for sg in (-1, 1):
        g.dach('CopperDark', [P(0, sg * (h + .2), 11.75), P(L, sg * (h + .2), 11.75), P(L, 0, 12.5), P(0, 0, 12.5)], age=.5, ash=0)


def strahler():
    L = []
    for v in np.arange(-34, 60, 9.0):
        u = 47.5 - (v + 37) * .19 if v < 27 else 36.4
        L += [((float(u) + 9.5, .4, float(v)), 6000.0), ((float(u) + 2.6, .4, float(v) + 4), 500.0)]
    for u in np.arange(-12, 38, 9.0):
        L += [((float(u), .4, 78.0), 7500.0), ((float(u) + 4, .4, 71.5), 600.0)]
    for v in (34, 44, 54):
        L += [((-31.0, .4, float(v)), 6000.0)]
    for c in ((32.85, 64.0), (-17.5, 57.65)):
        for a in range(0, 360, 60):
            L.append(((c[0] + 4.9 * math.cos(math.radians(a)), 20.4, c[1] + 4.9 * math.sin(math.radians(a))), 230.0))
    return L
