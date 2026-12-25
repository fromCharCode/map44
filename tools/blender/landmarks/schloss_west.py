"""Residenzschloss, West- und Nordflügel: Fronten zur Sophienstraße und Chiaverigasse mit Renaissancegiebeln, beide achteckigen
Ecktürme, Bärengartenflügel, Grünes Tor und Übergang zur Hofkirche.

Achsen, Geschosse und Giebel aus eingemessenen Fotos (Sophienstraße, Schlossplatz, Taschenberg), Traufen und Firste aus der Befliegung.
"""
import math

import numpy as np

from schloss_teile import *

INFO = {"file": "schloss_west.glb", **LAGE, "teilhoehe": 16.0, "zelle": 34.0,
        "notes": "Residenzschloss: West- und Nordflügel, Ecktürme, Bärengartenflügel, Grünes Tor, Übergang zur Hofkirche."}
STEIL = (FIRST - TRAUFE) / 11.05
STEIL_N = (FIRST_N - TRAUFE) / 7.1


def eckturm(g, c, r=3.2, hoch=0.0):
    """achteckiger Eckturm: Quaderschaft, zwei Altane, niedriges und hohes Obergeschoss, Attika mit Rundfenstern, geschweifte Haube,
    offene Laterne. hoch: Der nordwestliche Turm ragt über dem oberen Altan etwas weiter auf"""
    P = ring8(c, r)
    ww = [Wand([P[i], P[(i + 1) % 8]]) for i in range(8)]
    L = ww[0].L
    # Schaft bis zum oberen Altan
    g.age, g.ash = .62, 0.0
    g.sweep('Stone', P, SOCKEL, closed=True)
    for i, w in enumerate(ww):
        ops = []
        voll = i % 2 == 0
        for k, (ya, yb) in enumerate(((2.8, 4.6), (8.42, 11.75), (13.4, 16.4))):
            o = Op(L / 2, 1.12, ya, yb, 'arch' if k == 0 else 'rect')
            g.fenster(w, o, .4, frame=RAHMEN, cols=2, rows=4, bar=.04, rahmen=.07, holz='FrameBraun', age=.62)
            if k == 0:
                gitter(g, w, o, d=-.06)
            elif voll:
                aufsatz(g, w, L / 2, yb + .25, 1.9, 'd' if k == 2 else 'g', age=.8)
            ops.append(o)
        g.panel(w, 0, L, 1.2, 6.4, ops[:1], 0, 'Stone', ash=1.0, age=.66)
        g.panel(w, 0, L, 6.4, 12.6, ops[1:2], 0, 'Stone', ash=1.0, age=.55)
        g.panel(w, 0, L, 12.6, 19.0, ops[2:], 0, 'Stone', ash=1.0, age=.60)
        if not voll:
            relief(g, w, L / 2 - .6, L / 2 + .6, 12.25, 13.15, 'kart', i // 2, d=.05, age=.75)
    # unterer Altan auf Konsolen, Brüstung mit durchbrochenem Rollwerk
    altan(g, ww, P, 6.42, .85, 'bruest', .74)
    altan(g, ww, P, 18.72, 1.05, None, .82)
    # Obergeschosse, etwas zurückgesetzt
    ro = r - .40
    Q = ring8(c, ro)
    z = lambda y: y + hoch if y > 22 else y
    prof = lambda q: [(a, z(y)) for a, y in q]
    for i, w in enumerate(Wand([Q[j], Q[(j + 1) % 8]]) for j in range(8)):
        l = w.L
        voll = i % 2 == 0
        g.age = .74
        ops = []
        if voll:
            o = Op(l / 2, .95, 20.75 + hoch / 2, 21.65 + hoch / 2)
            g.fenster(w, o, .35, frame=[(.20, 0), (.20, .06), (.06, .09), (0, .03)], cols=2, rows=2, bar=.04, rahmen=.06, holz='FrameBraun')
            ops = [o]
        g.panel(w, 0, l, 19.1, z(23.3), ops, 0, 'Stone', ash=1.0)
        if voll:
            o = Op(l / 2, 1.08, z(23.8), z(26.35), 'arch')
            g.fenster(w, o, .4, frame=[(.26, 0), (.26, .08), (.18, .14), (.06, .10), (0, .04)], cols=2, rows=5, bar=.04, rahmen=.07, holz='FrameBraun')
            keilsteine(g, w, o, .32, .10, 7, .16, 'Stone', age=.7)
            g.panel(w, 0, l, z(23.3), z(28.4), [o], 0, 'Stone', ash=1.0)
        else:
            g.rect(w, 0, l, z(23.3), z(28.4), 0, 'Stone', ash=1.0)
            relief(g, w, l / 2 - .56, l / 2 + .56, z(23.75), z(27.0), 'hoch', 6 + i // 4, d=.06, age=.8)
        for s in (.14, l - .14):
            g.box(w, s - .13, s + .13, z(23.35), z(28.2), 0, .12, 'Stone', faces='flr', age=.7, ash=0)
            g.box(w, s - .17, s + .17, z(27.75), z(28.2), 0, .2, 'Stone', faces='flrtb', age=.75, ash=0)
        relief(g, w, .28, l - .28, z(27.2), z(28.05), 'bruest', i % 5, d=.03, age=.72)
    g.age = .78
    g.sweep('Stone', Q, prof([(0, 22.85), (.10, 22.92), (.12, 23.05), (.34, 23.18), (.40, 23.30), (.40, 23.38), (.05, 23.46), (0, 23.5)]), closed=True)
    g.sweep('Stone', Q, prof([(0, 28.05), (.08, 28.10), (.08, 28.24), (.22, 28.32), (.50, 28.40), (.50, 28.56), (.58, 28.66), (.62, 28.80), (.62, 28.88), (-.1, 29.0)]), closed=True)
    # Attika mit Rundfenstern
    g.sweep('Stone', Q, prof([(.12, 28.9), (.12, 29.95), (.22, 30.04), (.28, 30.16), (.28, 30.24), (-.2, 30.34)]), closed=True)
    for i, w in enumerate(Wand([Q[j], Q[(j + 1) % 8]]) for j in range(8)):
        if i % 2 == 0:
            l = w.L
            o = Op(l / 2, .78, z(29.42), z(30.20), 'oval')
            g.fenster(w, o, .3, d=.25, frame=[(.20, 0), (.20, .08), (.12, .16), (0, .06)], cols=2, rows=1, bar=.04, rahmen=.05, holz='FrameBraun', age=.8)
            g.panel(w, l / 2 - .74, l / 2 + .74, z(28.95), z(30.72), [o], .25, 'Stone', age=.8)
            flanken(g, w, l / 2 - .74, l / 2 + .74, z(28.95), z(30.72), -.8, .25, 'Stone', True, age=.8)
            haube(g, w, l / 2, z(30.72), 1.8, 'seg', .40, .20, .46, age=.8)
            brett(g, w, [(l / 2 - .84, z(30.70)), (l / 2 + .84, z(30.70)), (l / 2 + .45, z(31.0)), (l / 2, z(31.14)), (l / 2 - .45, z(31.0))], -.4, .25, 'Stone', age=.8)
        else:
            x, zz = w.xz(w.L / 2, .20)
            kugel(g, x, z(30.24), zz, .24, 'Stone', age=.8)
    # geschweifte Haube, Kupfer dunkel mit grünen Ablaufspuren
    hp = prof([(.24, 30.28), (.14, 30.6), (.05, 31.1), (0, 31.7), (-.14, 32.4), (-.48, 33.1), (-1.05, 33.8), (-1.42, 34.35), (-1.56, 34.75), (-1.60, 35.05)])
    g.sweep('CopperGreen', Q, hp, closed=True, age=.80)
    k = 1 / math.cos(math.radians(22.5))
    for (x, zz) in Q:
        dx, dz = x - c[0], zz - c[1]
        l = math.hypot(dx, dz)
        g.tube('CopperGreen', [(c[0] + dx * (1 + a * k / l), y, c[1] + dz * (1 + a * k / l)) for a, y in hp[1:9]], .06, 5, age=.72, ash=0)
    # offene Laterne
    R8 = ring8(c, .98)
    g.sweep('CopperGreen', R8, prof([(.14, 34.85), (.23, 35.0), (.23, 35.14), (.05, 35.24), (.05, 35.5), (.09, 35.55), (.09, 35.62), (-.8, 35.65)]), closed=True, age=.5)
    for i in range(8):
        w = Wand([R8[i], R8[(i + 1) % 8]])
        o = Op(w.L / 2, w.L - .26, z(35.6), z(36.85), 'arch')
        g.fenster(w, o, .18, frame=[(.05, 0), (.05, .05), (0, .05)], glas=None, mat='CopperGreen', age=.5)
        g.panel(w, 0, w.L, z(35.6), z(37.5), [o], 0, 'CopperGreen', age=.5)
        wi = Wand([w.xz(w.L - .08, -.18), w.xz(.08, -.18)])
        g.panel(wi, 0, wi.L, z(35.6), z(37.5), [Op(wi.L / 2, o.w, o.y0, o.y1, 'arch')], 0, 'CopperGreen', age=.5)
    g.sweep('CopperGreen', R8, prof([(0, 37.35), (.08, 37.4), (.24, 37.5), (.28, 37.64), (.16, 37.8), (.02, 38.2), (-.08, 38.6), (-.34, 39.0), (-.62, 39.35), (-.76, 39.6)]), closed=True, age=.5)
    spitze(g, c, z(39.5), 5.6, 'CopperGreen', yaw=.4)
    g.kol(ring8(c, r + .15), -2, 19.3)
    g.kol(ring8(c, ro + .15), 19.3, 35)


def altan(g, ww, P, y, aus, brust, age):
    """umlaufender Balkon auf Konsolen mit Reliefbrüstung (brust) oder Balustrade"""
    g.age = age
    n = len(ww)
    for w in ww:
        m = 3 if w.L > 2.2 else 2
        for i in range(m):
            konsole(g, w, w.L * (i + .5) / m, y - .75, y + .12, .34, aus * .86, age=age)
    g.sweep('Stone', P, [(0, y - .9), (.08, y - .85), (.08, y - .72), (0, y - .68)], closed=True)
    g.sweep('Stone', P, [(0, y + .10), (aus * .9, y + .12), (aus * .9, y + .24), (aus, y + .32), (aus + .06, y + .44), (aus + .06, y + .52), (-.4, y + .56)], closed=True)
    # Brüstung als eigener Ring
    for i, w in enumerate(ww):
        t = math.tan(math.pi / n)
        a = aus - .22
        s0, s1 = -a * t, w.L + a * t
        q = Wand([w.xz(s0, a), w.xz(s1, a)])
        if brust:
            for sg, d in ((1, .11), (-1, -.11)):
                if sg > 0:
                    relief(g, q, .18, q.L - .18, y + .62, y + 1.38, brust, i % 5, d=d - .03)
                    g.rect(q, 0, q.L, y + .5, y + 1.45, d - .05, 'Stone')
                else:
                    r = Wand([q.xz(q.L, d), q.xz(0, d)])
                    g.rect(r, 0, r.L, y + .5, y + 1.45, 0, 'Stone')
            g.box(q, 0, q.L, y + 1.40, y + 1.58, -.18, .18, 'Stone', faces='fblrt')
            wi = Wand([q.xz(q.L, -.18), q.xz(0, -.18)])
            g.rect(wi, 0, wi.L, y + 1.40, y + 1.58, 0, 'Stone')
        else:
            g.balustrade(q, .16, q.L - .16, y + .55, 1.05, .30, 0, .34, r=.09)
        x, z = q.xz(0, 0)
        g.sweep('Stone', vierkant(x, z, .19, math.atan2(-(x - P[i][0]), (z - P[i][1]))), [(.03, y + .5), (.03, y + .68), (0, y + .72), (0, y + 1.42), (.05, y + 1.48), (.05, y + 1.64), (-.1, y + 1.70)], closed=True, smooth=False)


def gruenes_tor(g, w, s):
    """Grünes Tor: vier Bossensäulen, verkröpftes Gebälk, Attika mit Trophäen, darüber ein Fenster mit Rollwerk"""
    K = dict(age=.66, ash=0.0)
    o = Op(s, 3.0, -1.0, 3.1, 'arch')
    for q in (-3.2, -2.25, 2.25, 3.2):
        for y in np.arange(1.1, 4.5, .92):
            g.lathe('Bossen', (s + q, .62), [(.40, y), (.46, y + .04), (.46, y + .44), (.40, y + .48), (.34, y + .50), (.34, y + .90)], 14, w=w, **K)
        g.lathe('Stone', (s + q, .62), [(.52, .75), (.52, .92), (.44, 1.0), (.42, 1.12)], 14, w=w, **K)
        g.lathe('Stone', (s + q, .62), [(.34, 4.6), (.44, 4.72), (.44, 4.82)], 14, w=w, **K)
        g.box(w, s + q - .5, s + q + .5, -1.4, .78, 0, 1.14, 'Stone', faces='flrt', **K)
        g.box(w, s + q - .46, s + q + .46, 4.8, 4.98, 0, 1.08, 'Stone', faces='flrtb', **K)
    vor = [(s - 2.72, 2.1, 1.12), (s + 2.72, 2.1, 1.12)]
    g.sweep('Stone', kropf(w, vor + [(s, 3.3, .75)], s - 4.0, s + 4.0), [(0, 4.95), (.04, 5.2), (.10, 5.25), (.10, 5.32), (0, 5.36), (0, 5.72), (.12, 5.80), (.30, 5.90), (.42, 6.08), (.42, 6.18), (-.6, 6.30)], **K)
    g.sweep('Stone', kropf(w, vor + [(s, 3.3, .75)], s - 3.8, s + 3.8), [(0, 6.2), (.06, 6.24), (.06, 6.42), (0, 6.46), (0, 7.25), (.08, 7.32), (.08, 7.48), (-.5, 7.52)], **K)
    for q in (-2.72, 2.72):
        relief(g, w, s + q - .8, s + q + .8, 6.5, 7.22, 'bruest', 4, d=1.14, age=.7)
        x, z = w.xz(s + q, .62)
        g.fig('held', x, 7.5, z, w.yaw(s), 2.5)
        relief(g, w, s + q - 1.1, s + q + 1.1, 7.6, 11.0, 'hoch', 6, d=.12, age=.7)
    keilsteine(g, w, o, .62, .30, 11, .22, d0=.10, age=.6)
    g.box(w, s - 2.1, s - 1.5, -1.4, 3.1, 0, .32, 'Bossen', faces='flr', age=.6, ash=1)
    g.box(w, s + 1.5, s + 2.1, -1.4, 3.1, 0, .32, 'Bossen', faces='flr', age=.6, ash=1)
    relief(g, w, s - .85, s + .85, 3.9, 5.6, 'kart', 0, d=.90, age=.6)
    # Fenster über dem Tor mit geschweiftem Giebel
    f = Op(s, 1.35, 8.0, 10.9)
    fenster_stein(g, w, f, rows=5)
    aufsatz(g, w, s, 11.2, 2.2, 'k')
    return o, f


def uebergang(g, a, b, breit=3.1):
    """gedeckter Übergang zur Hofkirche: gewölbter Kupfergang mit Bogenfenstern und Wappen.
    Fußband 9,4, Kranzgesims 12,3 und Brüstung 13,4 m, am Anschluss im Foto gemessen"""
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])
    h = breit / 2
    K = dict(age=.72, ash=0.0)
    M = 'CopperDark'
    for sg in (1, -1):
        p, q = (a + n * h, b + n * h) if sg > 0 else (b - n * h, a - n * h)
        w = Wand([tuple(p), tuple(q)])
        L = w.L
        m = 5
        ops = [Op(L * (i + .5) / m, 1.1, 10.3, 11.25, 'arch') for i in range(m)]
        for i, o in enumerate(ops):
            g.fenster(w, o, .2, frame=[(.14, 0), (.14, .08), (.05, .10), (0, .02)], cols=3, rows=3, bar=.035, rahmen=.06, holz='FrameWhite', mat=M, age=.6)
            relief(g, w, o.c - .62, o.c + .62, 9.62, 10.12, 'bruest', (i * 2 + 1) % 5, d=.05, mat='ReliefKupfer', age=.5)
        # Untersicht als flacher Bogen, seitlich als Zwickel sichtbar
        x = np.linspace(0, L, 15)
        ub = 7.5 + 1.5 * np.sqrt(np.maximum(0, 1 - ((x - L / 2) / (L / 2 + .01)) ** 2))
        g.between(w, x, ub, np.full(15, 9.45), 0, M, **K)
        g.sweep(M, [(float(u), float(v)) for u, v in zip(x, ub)], [(.22, 0), (.22, .10), (.05, .12), (0, .05), (0, -.05)], w=w, plane='v', caps=True, **K)
        g.panel(w, 0, L, 9.45, 12.35, ops, 0, M, **K)
        for i in range(m + 1):
            s = L * i / m
            g.box(w, s - .16, s + .16, 9.45, 12.35, 0, .14, M, faces='flr', c=.03, **K)
        g.sweep(M, [(0, 0), (L, 0)], [(0, 9.3), (.12, 9.35), (.16, 9.5), (0, 9.56)], w=w, **K)
        g.sweep(M, [(0, 0), (L, 0)], [(0, 12.05), (.08, 12.1), (.10, 12.25), (.34, 12.35), (.38, 12.52), (-.3, 12.62)], w=w, **K)
        relief(g, w, 0, L, 12.63, 13.24, 'ranke', 0, d=.05, mat='ReliefKupfer', age=.4)
        r = Wand([w.xz(L, -.12), w.xz(0, -.12)])
        g.rect(r, 0, L, 12.58, 13.24, 0, M, **K)
        g.box(w, 0, L, 13.22, 13.36, -.15, .12, M, faces='fbtlr', **K)
        g.box(w, 0, L, 12.40, 13.22, -.12, 0, M, faces='lr', **K)
        relief(g, w, L / 2 - 1.2, L / 2 + 1.2, 12.4, 14.4, 'kart', 0, d=.20, mat='ReliefKupfer', age=.3)
        brett(g, w, [(L / 2 - .9, 12.6), (L / 2 + .9, 12.6), (L / 2 + .7, 13.9), (L / 2, 14.4), (L / 2 - .7, 13.9)], 0, .18, M, **K)
        for s in (.4, L - .4):
            kugel(g, *raum(w, s, 13.34, -.02), .2, M, age=.5)
    P = lambda s, d, y: (a[0] + t[0] * s + n[0] * d, y, a[1] + t[1] * s + n[1] * d)
    L = float(np.linalg.norm(b - a))
    x = np.linspace(0, L, 15)
    ub = 7.5 + 1.5 * np.sqrt(np.maximum(0, 1 - ((x - L / 2) / (L / 2 + .01)) ** 2))
    V = np.array([[P(s, -h, y), P(s, h, y)] for s, y in zip(x, ub)])
    N = np.zeros(V.shape)
    N[..., 1] = -1
    g.grid(M, V, N, np.stack([np.repeat(x[:, None], 2, 1), np.repeat([[0, breit]], 15, 0)], -1), **K)
    g.dach(M, [P(0, -h, 12.62), P(L, -h, 12.62), P(L, 0, 12.98), P(0, 0, 12.98)], **K)
    g.dach(M, [P(0, h, 12.62), P(L, h, 12.62), P(L, 0, 12.98), P(0, 0, 12.98)], **K)
    # Stirnseiten: Der Gang endet stumpf an den Nachbarbauten, ohne Abschluss sieht man in den hohlen Kasten
    for s, q in ((0, -1), (L, 1)):
        g.poly(M, [P(s, -h, 7.5), P(s, h, 7.5), P(s, h, 12.62), P(s, 0, 12.98), P(s, -h, 12.62)], n=(t[0] * q, 0, t[1] * q), **K)


def bau():
    g = Geo()
    g.vorhang = True
    # ===== Westflügel, Front zur Sophienstraße (s läuft nach Süden)
    w = Wand([(-61.2, -49.9), (-61.2, 17.5)])
    S = lambda v: v + 49.9
    M = -16.65                                              # Mittelachse
    ach = [(-45.3, 'p'), (-40.6, 'p'), (-34.8, 'p'), (-29.0, 'p'), (-22.7, 'p', 'd', 'k'), (M, 'p', '', 'k'), (-10.6, 'p', 'd', 'k'),
           (-4.7, 'p'), (1.85, 'p'), (8.3, 'p', 'd', 'k'), (13.3, 'e', '', 'k')]
    front(g, w, 1.2, w.L - 1.2, [(S(a[0]),) + a[1:] for a in ach], tuer=[(S(M - 2.0), S(M + 2.0), 6.3)])
    # Altan über drei Achsen auf Trägerhermen, in der Mitte vorgewölbt, davor das große Bogenfenster
    m = S(M)
    H = 9.1                                                 # halbe Länge
    o = Op(m, 2.4, 2.6, 4.35, 'arch')
    g.fenster(w, o, .5, d=.10, frame=[(.24, 0), (.24, .08), (.08, .12), (0, .04)], cols=3, rows=3, bar=.05, holz='FrameBraun', age=.6)
    gitter(g, w, o, d=.02)
    g.panel(w, m - 2.0, m + 2.0, 1.2, 6.32, [o], .10, 'Stone', ash=1, age=.55)
    zug(g, w, m - 2.0, m + 2.0, SOCKEL, age=.62)
    for q in (-8.85, -3.45, -2.35, 2.35, 3.45, 8.85):
        # Trägerhermen: die verschränkten außen, die stützenden innen (Fotos von 2021 und 2023, von fern gesehen)
        x, z = w.xz(m + q, .60)
        g.fig('herme_b' if abs(q) > 3 else 'herme_a', x, 1.95, z, w.yaw(m), 4.25 / 5.0)
        g.box(w, m + q - .50, m + q + .50, -1.4, 1.95, .1, 1.12, 'Stone', faces='flrt', age=.7, ash=0)
        g.box(w, m + q - .46, m + q + .46, 6.18, 6.40, .1, 1.14, 'Stone', faces='flrb', age=.75, ash=0)
    bogen = [(m + 2.4 * math.sin(a), 1.25 + .65 * math.cos(a)) for a in np.linspace(-1.45, 1.45, 11)]
    ko = [(m - H, .1), (m - H, 1.25), (m - 2.4, 1.25)] + bogen + [(m + 2.4, 1.25), (m + H, 1.25), (m + H, .1)]
    g.sweep('Stone', ko, [(-.3, 6.34), (0, 6.42), (.08, 6.50), (.14, 6.58), (.14, 6.66), (-1.8, 6.70)], w=w, age=.78, ash=0)
    # Untersicht der Platte, Rechteck und Bogenstück getrennt, weil der Umriss einspringt
    for P in ([(m - H, .1), (m + H, .1), (m + H, 1.25), (m - H, 1.25)], [(m - 2.4, 1.2)] + bogen + [(m + 2.4, 1.2)]):
        g.poly('Stone', [raum(w, s_, 6.35, d_) for s_, d_ in P], n=(0, -1, 0), age=.7, ash=0)
    br = Wand([w.xz(*p) for p in ko])
    n = max(1, int(br.L / 1.7))
    g.sweep('Stone', ko, [(0, 6.64), (0, 7.84)], w=w, age=.74, ash=0)          # Wand hinter den Reliefs, sonst steht die Brüstung zwischen ihnen offen
    for i in range(n):
        relief(g, br, br.L * i / n + .05, br.L * (i + 1) / n - .05, 6.76, 7.78, 'bruest', (0, 4, 1, 4)[i % 4], d=.02, age=.72)
    g.sweep('Stone', ko, [(-.16, 7.80), (.05, 7.82), (.07, 7.94), (.02, 8.02), (-.18, 8.02), (-.18, 6.68)], w=w, age=.78, ash=0)
    # Wappenlöwen auf den Balkonenden
    for q, nm in ((-H + .5, 'schildloewe_l'), (H - .5, 'schildloewe_r')):
        x, z = w.xz(m + q, .62)
        g.box(w, m + q - .48, m + q + .48, 6.66, 8.08, .1, 1.24, 'Stone', faces='flrt', age=.78, ash=0)
        g.fig(nm, x, 8.08, z, w.yaw(m), 1.95)
    # Balkontür der Mittelachse: drei Säulen, Gebälk, Dreiecksgiebel mit Kartusche
    for q in (-2.28, 0, 2.28):
        g.column((m + q, .34), .17, 8.05, 11.40, w=w, mat='Stone', hc=.34, full=False, age=.6)
        g.box(w, m + q - .26, m + q + .26, 6.68, 8.05, 0, .62, 'Stone', faces='flrt', age=.7, ash=0)
    g.sweep('Stone', [(m - 2.55, 0), (m - 2.55, .56), (m + 2.55, .56), (m + 2.55, 0)], [(-.5, 11.40), (0, 11.40), (.04, 11.62), (0, 11.66), (0, 11.95), (.12, 12.02), (.24, 12.12), (.24, 12.20), (-.6, 12.24)], w=w, age=.66, ash=0)
    haube(g, w, m, 12.16, 5.5, 'drei', 1.25, .22, .80, age=.72)
    brett(g, w, [(m - 2.6, 12.18), (m + 2.6, 12.18), (m, 13.36)], 0, .52, hinten=False, age=.6)
    relief(g, w, m - .68, m + .68, 12.42, 13.95, 'kart', 0, d=.84, age=.76)
    brett(g, w, [(m - .52, 12.46), (m + .52, 12.46), (m + .60, 13.1), (m + .34, 13.72), (m, 13.94), (m - .34, 13.72), (m - .60, 13.1)], .5, .83, age=.76)
    # Giebel
    y0 = TRAUFE + .15
    paar = lambda *m_: [(q + e, 1.1, .29, 2.30) for q in m_ for e in (-.825, .825)]
    giebel(g, w, m, y0, [(16.5, 3.49, paar(-5.95, 0, 6.1)), (12.7, 2.26, [(q, .67, .06, 1.10, 'arch') for q in (-3.42, -2.09, 2.07, 3.28)]),
                         (6.5, 2.5, [(-1.18, .87, .48, 1.38), (1.18, .87, .48, 1.38)])], dach=12, band=(.87, .50), steig=.50, dachfuss=3.3, pfeiler=[(-8.25, -7.35), (7.35, 8.25)])
    giebel(g, w, S(10.6), y0, [(11.9, 3.49, [(q, 1.1, .29, 2.30) for q in (-3.17, -1.46, 1.70, 3.40)]), (8.6, 2.8, [(q, .67, .11, 1.12, 'arch') for q in (-2.5, -1.3, 1.55, 2.7)]),
                               (5.2, 2.3, [(0, .95, .27, 1.22, 'oval')])], dach=12, band=(.84, .30), steig=.52, dachfuss=3.3, pfeiler=[(-5.95, -5.2), (5.2, 5.95)])
    giebel(g, w, S(-42.8), y0, [(9.9, 4.85, [(q, 1.1, 1.20, 3.58) for q in (-3.3, -1.6, 1.45, 3.1)]), (5.65, 4.0, [(-.66, .72, .15, 1.20, 'arch'), (.66, .72, .15, 1.20, 'arch')]),
                                (4.2, 1.98, [(0, .9, .35, 1.25, 'oval')])], dach=12, band=(.70,), steig=.52, age=.86, drei=(1.6, .4), dachfuss=3.6, pfeiler=[(-4.95, -4.2), (4.2, 4.95)])
    for v in (-35.5, -29.6, -5.3, .3):
        zwerchhaus(g, w, S(v), 20.5, STEIL)
    for v in (-29.6, .3):
        zwerchhaus(g, w, S(v), 25.6, STEIL, b=1.25, h=1.35, paar=False)
    for v, y in ((-37.4, 25.2), (-26.4, 26.6), (-3.0, 25.8), (3.2, 26.8)):
        luke(g, w, S(v), y, STEIL)
    # ===== Nordfront zur Chiaverigasse, westlich und östlich des Hausmannsturms (s läuft nach Westen)
    # Der amtliche Umriss liegt hier 0,7 m zu weit südlich (Befliegung: Dachkanten, First und Ecktürme stimmen untereinander überein)
    w1 = Wand([(-13.2, -51.0), (-61.2, -50.6)])
    a1 = [(-16.6, 'p'), (-23.4, 'p'), (-30.2, 'p'), (-36.4, 'p'), (-41.8, 'p'), (-47.1, 'p'), (-53.9, 'p')]
    front(g, w1, 0, w1.L - 1.2, [(-13.2 - a[0],) + a[1:] for a in a1], tuer=[])
    w2 = Wand([(47.6, -51.9), (3.4, -51.2)])
    a2 = [(45.2, 'e'), (40.4, 'p'), (33.6, 'p'), (26.8, 'p'), (20.0, 'p'), (13.1, 'p'), (6.3, 'p')]
    front(g, w2, 0, w2.L, [(47.6 - a[0],) + a[1:] for a in a2])
    # Giebel auf breitem Sockel, der über dem Hauptgesims durchläuft
    st = [(15.2, 1.15, []), (10.3, 4.0, [(q, 1.2, .95, 2.83) for q in (-3.45, -1.62, 1.62, 3.45)]), (7.0, 3.2, [(-1.35, 1.05, .30, 1.47, 'arch'), (1.35, 1.05, .30, 1.47, 'arch')]), (3.5, 1.95, [(0, .85, .50, 1.35, 'oval')])]
    for ww, s in ((w1, -13.2 + 50.4), (w1, -13.2 + 26.8), (w2, 47.6 - 36.6), (w2, 47.6 - 16.0)):
        giebel(g, ww, s, y0, st, dach=8 if ww is w2 or s < 20 else 12, age=.70, feld=('Stone', 'SchlossPutz'), band=(0, .34), steig=.52, dachbreite=9.7, drei=(.6, .3))
    FW = FIRST_N - .4                                       # westlich des Turms sitzt der First tiefer und näher an der Gasse
    for ww, u0, us, st_ in ((w1, -13.2, (-15.9, -37.6), (FW - TRAUFE) / 7.1), (w2, 47.6, (28.2, 6.1), (FIRST_N - TRAUFE) / 7.8)):
        for u in us:
            zwerchhaus(g, ww, u0 - u, 20.6, st_, b=1.9, h=2.2)
        for u in us:
            luke(g, ww, u0 - u - (.9 if u < -20 else -1.2), 25.6, st_)
    # ===== Südseite des Westflügels und Bärengartenflügel: über dem Hauptgesims liegt noch ein Dachgeschoss
    og = ((8.06, 10.7), (12.85, 15.95))
    ys = TRAUFE_S + .24
    # Südwand 0,7 m, Bärengartenflügel 1,6 m hinter dem amtlichen Umriss (Befliegung)
    w3 = Wand([(-61.2, 16.8), (-41.3, 16.8)])
    front(g, w3, 1.2, w3.L, [(3.85, 'e'), (9.1, 'e'), (12.35, 'e'), (15.55, 'e'), (18.6, 'e')], og=og)
    dachgeschoss(g, w3, 1.2, w3.L, [3.6, (9.25, 10.9), (16.6, 18.2)], [(4.8, 7.6), (12.6, 15.4)])
    giebel(g, w3, 10.2, ys, [(8.05, 4.0, [(q, .64, .42, 1.95, 'arch') for q in (-2.05, -.98, .98, 2.05)]), (5.0, 2.7, [(0, .95, .75, 1.70, 'oval')])], dach=7, age=.45, steig=.52, fluegel=10.9, drei=(2.0, .42))
    w4 = Wand([(-41.3, 16.8), (-41.3, 28.6)])
    front(g, w4, 0, w4.L, [(1.85, 'e'), (4.9, 'e'), (7.85, 'e')], eck=[(w4.L, -1)], og=og)
    dachgeschoss(g, w4, 0, w4.L, [(5.6, 7.6)], [(1.0, 3.4), (9.8, w4.L)], age=.86)
    giebel(g, w4, 6.5, ys, [(6.2, 3.7, [(-.55, .62, .50, 1.75, 'arch'), (.55, .62, .50, 1.75, 'arch')]), (3.7, 2.35, [])], dach=9, age=.88, steig=.52, fluegel=9.6, drei=(2.0, .4))
    w5 = Wand([(-41.3, 28.6), (-19.75, 28.75)])
    front(g, w5, 0, w5.L, [(3.8, 'p'), (8.4, 'e'), (11.8, 'e'), (14.9, 'e'), (17.9, 'e')], eck=[(0, 1)], tuer=(), og=og)
    dachgeschoss(g, w5, 0, w5.L, [(2.8, 4.6), 8.85, (14.0, 15.6), 20.2], [(0, .9), (6.9, 7.6), (10.9, 12.6), (16.9, 18.9)], age=.84)
    giebel(g, w5, 4.0, ys, [(4.4, 3.4, [(0, .75, .50, 1.75, 'arch')]), (3.0, 1.9, [])], dach=6, age=.86, steig=.52, fluegel=6.7, drei=(1.7, .4))
    giebel(g, w5, 14.8, ys, [(6.3, 3.55, [(-.62, .70, .50, 1.80, 'arch'), (.62, .70, .50, 1.80, 'arch')]), (3.9, 2.05, [])], dach=6, age=.80, steig=.52, fluegel=8.8, drei=(1.7, .4))
    aussenecke(g, w4, w5, dach=True)
    # Rückwand des Dachgeschosses über dem Dach des Ostflügels, das hier tiefer ansetzt
    g.rect(Wand([(-19.8, 28.62), (-15.2, 28.65)]), 0, 4.6, 18.6, TRAUFE_S + .12, 0, 'SchlossPutz', age=.6)
    # ===== Dächer
    # Dachenden am Hausmannsturm gemauert; zum Hof hin enden sie vor der Loggia, die unter den Turm greift
    # Westlich des Turms sitzt der First 0,7 m näher an der Gasse und 0,4 m tiefer als östlich (Befliegung)
    for u, m, nach, v, fi in ((-12.0, -44.22, 1, -44.22, FW), (2.8, -44.55, -1, -43.85, FIRST_N)):
        g.poly('SchlossPutz', [(u, 19.0, m - 7.0), (u, 19.0, -38.3), (u, 21.9, -38.3), (u, fi - .05, v), (u, TRAUFE + .36, m - 6.6), (u, TRAUFE + .03, m - 7.1)], n=(nach, 0, 0), age=.6, ash=0)
    for (a, b), (c, d), hb, fi in (((-14.45, -44.2), (-11.95, -44.22), 7.1, FW), ((2.75, -43.8), (5.7, -43.83), 7.8, FIRST_N)):
        satteldach(g, (a, b), (c, d), hb, (TRAUFE, TRAUFE_HOF), fi, rechts=False)
        g.dach('Biber', [(a, fi, b), (c, fi, d), (c, 21.75, -38.25), (a, 21.75, -38.25)], age=.45)
    # Nord- und Südflügel laufen mit ihrem First bis an die Sophienstraße durch (Luftbild), der Westflügel stößt von innen dagegen
    satteldach(g, (-50.15, -43.2), (-50.15, 10.4), 11.05, (TRAUFE_HOF, TRAUFE), FIRST)
    satteldach(g, (-60.7, -43.8), (-14.45, -44.2), (7.1, 7.84), (TRAUFE, TRAUFE_HOF), FW)
    satteldach(g, (-60.7, 10.4), (-38.6, 10.4), (5.9, 6.4), (TRAUFE_HOF, TRAUFE_S), FIRST - .1)
    brandwand(g, -60.68, -50.9, -35.95, 13.0, FW - .05, -1, mitte=-43.8)
    brandwand(g, -60.68, 4.5, 16.8, 13.0, FIRST - .15, -1, traufe=(TRAUFE, TRAUFE_S), mitte=10.4)
    brandwand(g, -38.62, 4.5, 16.8, 24.0, FIRST - .15, 1, traufe=(TRAUFE_HOF, TRAUFE_S), mitte=10.4)
    # Zwischen Südflügel und Bärengartenflügel steigt das Dach von der Westwand bis an das Glasdach
    g.dach('Biber', [(-41.7, TRAUFE_S + .05, 14.4), (-35.6, 28.9, 14.4), (-35.6, 28.9, 22.6), (-41.7, TRAUFE_S + .05, 22.6)], age=.45)
    g.poly('RoofMetal', [(-38.6, 27.8, 10.2), (-35.4, 27.8, 10.2), (-35.4, 27.8, 16.2), (-38.6, 26.0, 16.2)], n=(0, 1, 0), age=.4, ash=0)
    satteldach(g, (5.7, -43.83), (51.6, -44.33), (7.8, 7.1), (TRAUFE, TRAUFE_HOF), FIRST_N)
    satteldach(g, (-41.3, 22.2), (-15.2, 22.4), (6.95, 6.35), TRAUFE_S, 28.4, enden=(True, False), ueber=.15)
    # Glasdach über dem Lichthof zwischen Südflügel und Bärengartenflügel
    K = dict(age=0, ash=0)
    g.poly('SchlossGlasdach', [(-35.4, 28.9, 12.6), (-15.4, 28.9, 12.6), (-15.4, 28.9, 22.4), (-35.4, 28.9, 22.4)], n=(0, 1, 0), **K)
    for i in range(21):
        g.box(Wand([(-35.4 + i, 12.6), (-35.4 + i, 22.4)]), 0, 9.8, 28.9, 29.0, -.03, .03, 'Eisen', faces='flrt', **K)
    for i in range(8):
        g.box(Wand([(-35.4, 12.6 + i * 1.4), (-15.4, 12.6 + i * 1.4)]), 0, 20, 28.88, 28.98, -.03, .03, 'Eisen', faces='flrt', **K)
    g.sweep('RoofMetal', [(-35.4, 22.4), (-15.4, 22.4), (-15.4, 12.6), (-35.4, 12.6)], [(.4, 27.9), (.4, 29.0), (0, 29.0)], closed=True, age=.5, ash=0)
    # Anschluss an den Georgenbau: Das Dach liegt dort flacher über einem niedrigen Aufsatz, davor springt ein schmaler Risalit
    # mit eigenem Giebel in die Gasse vor (Luftbild und Befliegung)
    g.dach('Biber', [(41.4, FIRST_N - .02, -44.25), (51.6, FIRST_N - .02, -44.33), (51.6, 24.75, -51.65), (41.4, 24.75, -51.55)], age=.45, ash=1)
    wr = Wand([(48.4, -51.45), (41.4, -51.35)])
    g.panel(wr, 0, wr.L, 19.2, 24.5, [], 0, 'SchlossPutz', age=.5, ash=0)
    zug(g, wr, 0, wr.L, [(0, 24.05), (.08, 24.12), (.10, 24.3), (.26, 24.5), (.28, 24.66), (-.2, 24.72)], age=.7)
    g.poly('SchlossPutz', [(41.4, 19.2, -51.35), (41.4, 24.75, -51.35), (41.4, FIRST_N - .02, -44.25), (41.4, 19.2, -44.25)], n=(-1, 0, 0), age=.5, ash=0)
    ro_, rn, rw = Wand([(48.35, -51.1), (48.35, -54.35)]), Wand([(48.35, -54.35), (43.65, -54.28)]), Wand([(43.65, -54.28), (43.65, -51.1)])
    for w_, ax in ((ro_, []), (rn, [(2.35, 'e')]), (rw, [(1.6, 'e')])):
        front(g, w_, 0, w_.L, ax, b=1.2)
        dachgeschoss(g, w_, 0, w_.L, [a[0] for a in ax], [], y1=24.4, age=.6)
    aussenecke(g, ro_, rn)
    aussenecke(g, rn, rw)
    giebel(g, rn, 2.35, 24.45, [(3.5, 2.1, [(0, .7, .55, 1.35, 'oval')])], dach=5.6, first=27.8, age=.5, dachbreite=4.9, steig=.6, drei=(1.0, .3))
    g.kol([(48.35, -51.1), (48.35, -54.35), (43.65, -54.28), (43.65, -51.1)], -2, 24)
    # Schornsteine sitzen auf den Firsten (Lage und Höhe aus der Befliegung): u, v, Oberkante, halbe Länge, Bögen, längs zu v
    for x, z, y, a, n, laengs in ((-51.7, -38.4, 33.5, 1.3, 2, 0), (-51.25, -28.4, 33.6, 1.7, 3, 1), (-50.8, -20.9, 33.4, .9, 1, 1), (-50.9, -13.8, 33.4, .9, 1, 1), (-51.2, -5.6, 33.6, 1.7, 3, 1),
                                  (-50.9, 3.9, 33.6, 1.3, 2, 0), (-56.3, -43.3, 33.7, .8, 1, 1), (-56.1, 10.2, 33.5, .8, 1, 1), (-32.2, -44.4, 32.5, .9, 1, 0), (-23.0, -44.6, 32.5, 1.2, 1, 0), (-15.2, -43.7, 32.8, 1.5, 1, 0),
                                  (9.0, -45.3, 32.9, .9, 2, 0), (22.8, -45.1, 32.9, 1.1, 3, 0), (30.2, -44.7, 32.9, .9, 2, 0), (46.5, -45.3, 33.6, .9, 2, 0), (-33.3, 22.2, 30.6, .7, 1, 0), (-24.2, 22.1, 30.7, .7, 1, 0)):
        schornstein(g, x, z, y - 4.6, y, a, .46 if x > 0 else .58, math.pi / 2 * laengs, boegen=n, tonne=x < 0)
    # der Ostteil des Nordflügels trägt auf dem First ein schmales Bleiband
    for a, b in (((5.7, -43.83), (51.6, -44.33)),):
        g.sweep('CopperDark', [(a[0], a[1]), (b[0], b[1])], [(.46, FIRST_N - .30), (.44, FIRST_N + .16), (0, FIRST_N + .24), (-.44, FIRST_N + .16), (-.46, FIRST_N - .30)], age=.5, ash=0)
    # ===== Ecktürme
    eckturm(g, (-61.8, 17.9))
    eckturm(g, (-61.4, -50.4), hoch=.8)
    # ===== Grünes Tor vor dem Hausmannsturm, Übergang zur Hofkirche
    # Turmachse bei -4,6, seine Nordwand bei -51,75: Das Tor steckt fünf Zentimeter darin, weil der Turm um knapp ein Grad anders steht
    wt = Wand([(4.05, -51.70), (-13.25, -51.70)])
    gruenes_tor(g, wt, 8.65)
    uebergang(g, (12.8, -51.0), (4.4, -65.8))
    # Kollision
    g.kol([(-61.3, 16.9), (-41.3, 16.9), (-41.3, 28.7), (-15.2, 28.9), (-15.2, 22.0), (-39.0, 22.0), (-39.1, -36.2), (-13.2, -36.6), (-13.2, -51.1), (-61.3, -50.7)], -2, 19.5)
    g.kol([(3.4, -37.0), (47.8, -37.6), (47.6, -52.0), (3.4, -51.3)], -2, 19.5)
    for q in (-2.72, 2.72):
        g.kol([wt.xz(8.3 + q - 1.1, 0), wt.xz(8.3 + q - 1.1, 1.2), wt.xz(8.3 + q + 1.1, 1.2), wt.xz(8.3 + q + 1.1, 0)], -2, 7.5)
    return g


def strahler():
    L = []
    for v in np.arange(-46, 16, 9.0):
        L += [((-72.0, .4, float(v)), 9000.0), ((-64.2, .4, float(v) + 4), 700.0)]
    for u in np.arange(-56, 46, 9.0):
        if not -14 < u < 5:
            L += [((float(u), .4, -59.0), 6500.0), ((float(u) + 4, .4, -53.4), 600.0)]
    for u in np.arange(-56, -16, 8.0):
        L += [((float(u), .4, 40.0), 8000.0)]
    for c in ((-61.8, 17.9), (-61.4, -50.4)):
        for a in range(0, 360, 60):
            L.append(((c[0] + 5.2 * math.cos(math.radians(a)), 20.9, c[1] + 5.2 * math.sin(math.radians(a))), 260.0))
    L += [((-4.9, .4, -57.0), 1500.0)]
    return L
