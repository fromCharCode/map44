"""Residenzschloss, Kleiner Schlosshof: verputzte Hofwände mit Volutengiebeln, runder Treppenturm, Rautennetz mit Folienkissen als Dach.

Eigenes Modell, weil der Hof von der Straße aus nicht zu sehen ist und so als Ganzes wegfallen kann.
"""
import math

import numpy as np

from schloss_ost import T, TOR_B, TOR_H, TOR_V
from schloss_teile import *

INFO = {"file": "schloss_kleinhof.glb", **LAGE, "teilhoehe": 22.0, "zelle": 60.0,
        "notes": "Residenzschloss: Kleiner Schlosshof mit Membrandach."}


def membran(g):
    """Rautennetz aus Stahl mit luftgefüllten Folienkissen über dem Kleinen Schlosshof (2009)"""
    A, B, C, D = np.array([-13.9, 12.1]), np.array([30.0, 11.8]), np.array([28.4, 39.9]), np.array([-14.2, 39.2])
    P = lambda a, b: (A * (1 - a) + B * a) * (1 - b) + (D * (1 - a) + C * a) * b
    hoch = lambda a, b: 28.2 + 7.2 * (1 - abs(2 * a - 1) ** 2.6) ** .8 * (1 - abs(2 * b - 1) ** 2.6) ** .8
    K = dict(age=0, ash=0)
    na, nb = 15, 10             # Rauten in Länge und Breite
    pt = lambda i, j: (i / na, j / nb)
    alt = g.grp
    g.grp = 'glas'
    # versetzte Gitterpunkte: Ecken bei ganzen und halben Schritten
    for i in range(na * 2 + 1):
        for j in range(nb * 2 + 1):
            if (i + j) % 2 == 0:
                continue
            m = (i / 2, j / 2)
            ecken = [(m[0] - .5, m[1]), (m[0], m[1] - .5), (m[0] + .5, m[1]), (m[0], m[1] + .5)]
            n = 1 if lmlib.FLACH else 2 if lmlib.GROB else 4        # Wölbung der Kissen ist aus der Ferne nicht zu sehen
            V = np.zeros((n + 1, n + 1, 3))
            UV = np.zeros((n + 1, n + 1, 2))
            for p in range(n + 1):
                for q in range(n + 1):
                    s, t = p / n, q / n
                    e = [(1 - s) * (1 - t), s * (1 - t), s * t, (1 - s) * t]
                    a = sum(w * c[0] for w, c in zip(e, ecken)) / na
                    b = sum(w * c[1] for w, c in zip(e, ecken)) / nb
                    a, b = min(1, max(0, a)), min(1, max(0, b))
                    x, z = P(a, b)
                    V[p, q] = (x, hoch(a, b) + .55 * 16 * s * (1 - s) * t * (1 - t), z)
                    UV[p, q] = (s, t)
            gu, gv = np.gradient(V, axis=0), np.gradient(V, axis=1)
            N = np.cross(gv, gu)
            l = np.linalg.norm(N, axis=-1, keepdims=True)
            N = np.where(l > 1e-6, N / np.maximum(l, 1e-6), [0, 1, 0])
            N = np.where(N[..., 1:2] < 0, -N, N)
            g.grid('Membran', V, N, UV, **K)
    g.grp = alt
    for sg in (1, -1):
        for k in range(-nb, na + nb + 1):
            pts = []
            for t in np.linspace(0, 1, 41):
                b = t
                a = (k + sg * (t * nb) + (0 if sg > 0 else 0)) / na
                if -1e-9 <= a <= 1 + 1e-9:
                    x, z = P(a, b)
                    pts.append((x, hoch(min(1, max(0, a)), b) - .06, z))
            if len(pts) > 2:
                g.tube('Stahl', pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else []), .075, 4, **K)
    ring = [tuple(q) for q in (D, C, B, A)]
    g.sweep('RoofMetal', ring, [(.0, 27.2), (.35, 27.2), (.35, 28.0), (.0, 28.3), (-.35, 28.3), (-.35, 27.2)], closed=True, age=.4, ash=0)
    g.sweep('RoofMetal', ring, [(.95, 26.5), (.3, 27.7)], closed=True, age=.4, ash=0)


def hofwand_klein(g, w, achsen, giebel_=(), tore=(), luecke=()):
    """schlichte weiße Putzwand des Kleinen Schlosshofs"""
    K = dict(age=.25, ash=0.0)
    ops0 = [Op(s, b, -1.0, h, art) for s, b, h, art in tore]
    for o in ops0:
        g.fenster(w, o, .45, frame=[(.26, 0), (.26, .06), (.16, .10), (.04, .06), (0, .02)], glas=None, **K)
    for s, b, h, art in tore:
        if b < 3:
            q = np.array([s - b / 2, s + b / 2])
            g.between(w, q, np.full(2, -1.0), np.full(2, h), -.4, 'Glass', age=0, ash=0)
    ops = list(ops0)
    for s, typ in achsen:
        if any(abs(s - o.c) < o.w / 2 + 1.2 for o in ops0):
            continue
        for o in fensterpaar(g, w, s, typ, 1.05, 2.9, 5.0):
            fenster_stein(g, w, o, rows=3, age=.3)
            ops.append(o)
    g.panel(w, 0, w.L, -1.4, 6.5, [Op(o.c, o.w, max(o.y0, -1.4) if o.y0 > 0 else -1.4, o.y1, o.kind) for o in ops], 0, 'SchlossWeiss', age=.25)
    for y0, y1, ya, yb in ((6.5, 12.2, 8.05, 10.9), (12.2, 18.1, 13.2, 16.1)):
        ops = []
        for s, typ in achsen:
            for o in fensterpaar(g, w, s, typ, 1.05, ya, yb):
                fenster_stein(g, w, o, rows=4, age=.3)
                ops.append(o)
            if y0 < 7:
                g.box(w, s - 1.0, s + 1.0, yb + .28, yb + .42, 0, .18, 'Stone', faces='flrtb', **K)
        g.panel(w, 0, w.L, y0, y1, ops, 0, 'SchlossWeiss', age=.25)
    zug(g, w, 0, w.L, [(0, 18.0), (.08, 18.08), (.08, 18.25), (.24, 18.4), (.48, 18.6), (.52, 18.8), (-.2, 19.0)], age=.4)
    for s, b in giebel_:
        giebel(g, w, s, T, [(b, 3.6, [(-.62, .95, .8, 2.7), (.62, .95, .8, 2.7)]), (b * .56, 3.0, [(0, .9, .9, 1.8, 'oval')])], feld='SchlossWeiss', age=.35, dach=4.5, schulter='kugel', drei=(1.0, .3))


def bau():
    g = Geo()
    g.vorhang = True
    g.age = .3
    # ===== Kleiner Schlosshof
    kw = Wand([(-8.5, 35.0), (-8.5, 17.2)])
    kn = Wand([(-8.5, 17.2), (23.5, 17.0)])
    ko = Wand([(23.5, 17.0), (22.9, 35.5)])
    ks = Wand([(22.9, 35.5), (-8.5, 35.0)])
    hofwand_klein(g, kw, [(3.0, 'p'), (7.4, 'e'), (11.0, 'e'), (14.6, 'p')], [(5.4, 7.6)])
    hofwand_klein(g, kn, [(5.6, 'p'), (10.0, 'e'), (13.4, 'e'), (16.8, 'p'), (21.0, 'e'), (24.4, 'e'), (28.4, 'p')], [(9.0, 8.0), (24.4, 8.0)], tore=[(13.4, 2.4, 3.2, 'rect')])
    to = float(np.interp(TOR_V, [17.0, 35.5], [0, ko.L]))
    hofwand_klein(g, ko, [(7.6, 'p'), (11.8, 'e'), (15.6, 'p')], [(11.8, 7.6)], tore=[(to, TOR_B, TOR_H, 'arch')])
    hofwand_klein(g, ks, [(3.4, 'p'), (7.8, 'e'), (11.4, 'e'), (15.6, 'p'), (19.8, 'e'), (23.4, 'e'), (27.8, 'p')], [(15.6, 9.0)], tore=[(7.8, 1.9, 3.3, 'rect'), (11.4, 1.9, 3.3, 'rect'), (19.8, 1.9, 3.3, 'rect'), (23.4, 1.9, 3.3, 'rect')])
    # runder Treppenturm und Erker im Hof
    c = (-6.6, 19.0)
    q = Wand(kreis(c, 2.5, 28), glatt=True)
    ops = [Op(q.L * .06 + i * .5, .7, 2.2 + i * 3.2, 3.7 + i * 3.2) for i in range(6)]
    for o in ops:
        fenster_stein(g, q, o, rows=3, age=.3, dep=.25)
    g.panel(q, 0, q.L, -1.4, 11.2, ops[:3], 0, 'SchlossWeiss', age=.25)
    g.panel(q, 0, q.L, 11.2, 23.0, ops[3:], 0, 'SchlossWeiss', age=.25)
    g.sweep('Stone', kreis(c, 2.5, 28)[:-1], [(0, 22.6), (.1, 22.7), (.1, 22.9), (.36, 23.1), (.40, 23.3), (-.1, 23.4)], closed=True, age=.4, ash=0)
    g.lathe('Haubenblech', c, [(2.85, 23.32), (2.6, 23.6)] + [(2.55 * math.cos(a) ** .82, 23.7 + 2.5 * math.sin(a)) for a in np.linspace(.03, 1.35, 9)] + [(.3, 26.4), (.12, 26.9), (.0, 28.0)], 28, age=.5, ash=0)
    satteldach(g, (-14.3, 40.13), (23.4, 40.6), 5.3, (T, 19.4), 28.6)
    g.poly('RoofMetal', [(-9.0, 19.4, 45.2), (23.0, 19.4, 45.4), (23.0, 19.4, 52.4), (-9.0, 19.4, 48.6)], n=(0, 1, 0), age=.4, ash=0)
    # Nordseite: Ziegelschräge von der Traufe hinter den Giebeln bis an den Blechkragen des Netzes (Fotos aus dem Hof)
    satteldach(g, (-14.0, 12.0), (30.0, 11.75), 5.15, T, 27.9, links=False)
    # Westflügel nach Norden bis an den Südflügel: nur die Hofseite trägt Ziegel, zum Lichthof steht eine Brandwand
    satteldach(g, (-14.2, 12.0), (-14.27, 35.3), 5.7, T, 28.4, rechts=False)
    w = Wand([(-14.3, 11.6), (-14.35, 35.3)])
    g.rect(w, 0, w.L, 18.0, 28.4, 0, 'SchlossRosa', age=.5)
    membran(g)
    return g


def strahler():
    L = []
    for u, v in ((-2, 22), (8, 26), (18, 22), (-2, 31), (18, 31)):
        L += [((float(u), .4, float(v)), 1500.0)]
    return L
