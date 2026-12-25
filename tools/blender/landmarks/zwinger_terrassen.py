"""Vorbauten des Zwingers im Hof: Terrassen der Eckpavillons mit zweiarmigen Freitreppen, Podest und Stufen vor dem Wallpavillon,
Wandbrunnen der Langgalerien. Wird von zwinger.py aufgerufen.

Lage der Brüstungen, Treppen und Brunnenbecken nach den Kartendaten (Mauern, Stufen, Wasserflächen), Terrassenhöhe 3,2 m nach dem
Höhenmodell am Mathematisch-Physikalischen Salon, Aufriss nach Augenschein von Fotos des heutigen Zustands.
"""
import math

import numpy as np

import lmlib
from lmlib import *

TT = 3.2                    # Terrasse der Eckpavillons, zugleich Fenstersims der Galerien
PODEST = .75                # fünf Stufen vor dem Wallpavillon
R0, R1 = 3.65, 7.7          # Trommel und äußere Wange der Bogentreppe
UNTEN = math.radians(75)    # hier beginnt der Lauf, darüber bleibt die Öffnung zum Hof


def zug(g, mat, P, prof, **k):
    """geschlossenes Profil [(quer, hoch)] entlang einer räumlichen Linie, für steigende Handläufe und Wangen"""
    P = np.array(P, float)
    t = np.gradient(P[:, [0, 2]], axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    q = np.array(prof, float)
    fl = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, np.roll(q, -1, 0)))
    if fl < 0:
        q = q[::-1]
    for a, b in zip(q, np.roll(q, -1, 0)):
        e = b - a
        l = np.hypot(*e)
        if l < 1e-6:
            continue
        V = np.stack([np.stack([P[:, 0] + n[:, 0] * c[0], P[:, 1] + c[1], P[:, 2] + n[:, 1] * c[0]], 1) for c in (a, b)], 1)
        N = np.stack([n[:, 0] * e[1] / l, np.full(len(P), -e[0] / l), n[:, 1] * e[1] / l], 1)
        g.grid(mat, V, np.repeat(N[:, None], 2, 1), np.stack([np.stack([L, np.full(len(P), h)], 1) for h in (0, l)], 1), **k)


def steigbruestung(g, P, h=1.0, step=.36, age=.55):
    """Balustrade entlang einer steigenden Linie"""
    K = dict(age=age, ash=0)
    zug(g, 'Stone', P, [(-.19, 0), (.19, 0), (.19, .13), (.15, .16), (-.15, .16), (-.19, .13)], **K)
    zug(g, 'Stone', P, [(-.16, h - .17), (.16, h - .17), (.22, h - .10), (.22, h - .03), (.18, h), (-.18, h), (-.22, h - .03), (-.22, h - .10)], **K)
    P = np.array(P, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, [0, 2]], axis=0).T))])
    n = max(1, int(L[-1] / step))
    g0 = g.grp
    for i in range(n):
        s = L[-1] * (i + .5) / n
        x, y, z = (float(np.interp(s, L, P[:, j])) for j in range(3))
        g.grp = 'nah'
        g.baluster(x, z, y + .15, h - .30, .095, 7, age=age, ash=0)
        g.grp = 'fern'
        g.lathe('Stone', (x, z), [(.07, y + .15), (.08, y + h * .4), (.05, y + h - .17)], 4, age=age, ash=0)
    g.grp = g0


def wand_kol(g, P, y0, y1, dick=.3):
    """dünne Kollisionswand entlang eines Zugs, Höhen je Punkt möglich"""
    n = len(P)
    y0 = [y0] * n if np.isscalar(y0) else y0
    y1 = [y1] * n if np.isscalar(y1) else y1
    for i in range(n - 1):
        a, b = P[i], P[i + 1]
        q = [(a[0], y0[i], a[1]), (b[0], y0[i + 1], b[1]), (b[0], y1[i + 1], b[1]), (a[0], y1[i], a[1])]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3], q[0], q[2], q[1], q[0], q[3], q[2]]


def feldwand(g, w, felder, y1=TT, pfeiler=()):
    """Terrassenmauer: Sockel, gerahmte Felder zwischen Lisenen, Deckgesims"""
    g.age, g.ash = .58, 1.0
    g.panel(w, 0, w.L, -.3, y1 - .1, [])
    vor = [(s, .74, .12) for s in pfeiler]
    g.sweep('Stone', kropf(w, [(s, b + .1, p + .05) for s, b, p in vor]), [(.14, -.4), (.14, .46), (.19, .52), (.20, .66), (.12, .74), (-.1, .76)], age=.66, ash=0)
    g.sweep('Stone', kropf(w, vor), [(0, y1 - .42), (.05, y1 - .38), (.08, y1 - .26), (.17, y1 - .17), (.20, y1 - .04), (.17, y1), (-.4, y1 + .005)], age=.7, ash=0)
    for s in pfeiler:
        g.box(w, max(0, s - .37), min(w.L, s + .37), .74, y1 - .42, 0, .12, 'Stone', faces='flr', c=.02, age=.55, ash=0)
    for s0, s1 in felder:
        if s1 - s0 < 1.0:
            continue
        # eingezogene Ecken wie an den Originalfeldern
        e, u, o = .22, 1.0, y1 - .66
        pth = [(s0 + e, u), (s1 - e, u), (s1 - e, u + e), (s1, u + e), (s1, o - e), (s1 - e, o - e), (s1 - e, o), (s0 + e, o), (s0 + e, o - e), (s0, o - e), (s0, u + e), (s0 + e, u + e)]
        g.sweep('Stone', pth[::-1], [(0, 0), (0, .045), (-.05, .05), (-.09, .01), (-.09, 0)], w=w, plane='v', closed=True, age=.6, ash=0)


def pavillonterrasse(g, c, e, a0, a1, tiefe, offen, laternen=True, seed=0):
    """Terrasse vor einem Eckpavillon.
    c Mittelpunkt der Trommel auf der Vorderkante, e Laufrichtung der Kante (links von ihr liegt der Hof), a0 und a1 Enden der Kante,
    offen: Enden, die frei stehen und eine Seitenwand brauchen"""
    c, e = np.array(c, float), np.array(e, float)
    e = e / np.linalg.norm(e)
    v = np.array([-e[1], e[0]])
    p = lambda a, b: tuple(c + e * a + v * b)
    rnd = np.random.default_rng(seed)
    bogen_ = lambda r, t0, t1, n: [p(-r * math.cos(t), r * math.sin(t)) for t in np.linspace(t0, t1, n)]
    # ----- Boden
    g.poly('Stone', [(x, TT + .005, z) for x, z in (p(a0, 0), p(a1, 0), p(a1, -tiefe), p(a0, -tiefe))], n=(0, 1, 0), age=.5, ash=1)
    g.poly('Stone', [(x, TT + .005, z) for x, z in bogen_(R0, 0, math.pi, 25)], n=(0, 1, 0), age=.5, ash=1)
    # ----- Trommel zwischen den Läufen
    w = Wand(bogen_(R0, 0, math.pi, 33), True, .5)
    st = [w.L * q for q in (.0, .25, .5, .75, 1)]
    feldwand(g, w, [(a + .62, b - .62) for a, b in zip(st[1:-2], st[2:-1])], pfeiler=st[1:-1])
    for i, s in enumerate(st):
        s = min(w.L - .3, max(.3, s))
        g.pfosten(w, s, .6, TT, 1.0, .46, d=-.12, age=.6)
        x, z = w.xz(s, -.12)
        if i in (0, 4):
            g.fig('vase', x, TT + 1.0, z, 0, 1.15)
        if i < 4:
            g.balustrade(w, s + .32, min(w.L - .3, st[i + 1]) - .32, TT, 1.0, .34, d=-.12, step=.34, age=.6)
    g.kol(bogen_(R0, 0, math.pi, 13)[::-1], -1, TT)
    wand_kol(g, bogen_(R0 - .1, 0, math.pi, 13), TT, TT + .95)
    # ----- gerade Mauern beiderseits
    for s0, s1 in ((a0, -R1), (R1, a1)):
        if s1 - s0 < .8:
            continue
        w = Wand([p(s0, 0), p(s1, 0)])
        n = max(1, round(w.L / 3.25))
        st = [w.L * i / n for i in range(n + 1)]
        feldwand(g, w, [(a + .62, b - .62) for a, b in zip(st[:-1], st[1:])], pfeiler=st[1:-1] + [q for q in (.37, w.L - .37)])
        for i, s in enumerate(st):
            s = min(w.L - .32, max(.32, s))
            g.pfosten(w, s, .62, TT, 1.0, .5, d=-.12, age=.6)
            x, z = w.xz(s, -.12)
            innen = (i == n) if s0 == a0 else (i == 0)
            if innen and laternen:
                laterne(g, x, TT + 1.0, z)
            elif (i == 0 and 0 in offen and s0 == a0) or (i == n and 1 in offen and s1 == a1):
                g.fig('nymphe_c' if seed % 2 else 'nymphe_a', x, TT + 1.0, z, w.yaw(s), 1.75)
            else:
                g.fig('vase' if i % 2 else ('putto_a' if rnd.random() < .5 else 'putto_b'), x, TT + 1.0, z, w.yaw(s), 1.3 if i % 2 else 1.55)
            if i < n:
                g.balustrade(w, s + .33, min(w.L - .32, st[i + 1]) - .33, TT, 1.0, .34, d=-.12, step=.34, age=.6)
        # Tür zum Keller in einem Feld
        if w.L > 9:
            s = w.L * (1.5 if s0 != a0 else n - 1.5) / n
            g.box(w, s - .62, s + .62, 0, 2.35, .0, .10, 'Stone', faces='flrt', c=.02, age=.35, ash=0)
            g.box(w, s - .44, s + .44, .04, 2.12, .09, .115, 'Eisen', faces='f', age=0, ash=0)
        g.kol([p(s0, 0), p(s1, 0), p(s1, -tiefe), p(s0, -tiefe)][::-1], -1, TT)
        wand_kol(g, [p(s0, -.1), p(s1, -.1)], TT, TT + .95)
    g.kol([p(-R1, 0), p(R1, 0), p(R1, -tiefe), p(-R1, -tiefe)][::-1], -1, TT)
    for k in offen:
        a = a1 if k else a0
        w = Wand([p(a, 0), p(a, -tiefe)] if k else [p(a, -tiefe), p(a, 0)])
        feldwand(g, w, [(.9, w.L - .5)], pfeiler=[w.L - .37 if not k else .37])
        g.balustrade(w, .33 if k else 0, w.L if k else w.L - .33, TT, 1.0, .34, d=-.12, step=.34, age=.6)
        wand_kol(g, [w.xz(0, -.1), w.xz(w.L, -.1)], TT, TT + .95)
    # ----- Bogentreppen: vom Hof in der Mitte nach beiden Seiten hinauf
    n = 21
    dy = TT / n
    for q in (-1, 1):
        th = lambda i: UNTEN * (1 - i / n)
        pt = lambda r, t: p(q * r * math.cos(t), r * math.sin(t))
        for i in range(n):
            t0, t1, y = th(i), th(i + 1), dy * (i + 1)
            A, B, C, D = pt(R0 - .02, t0), pt(R1 - .3, t0), pt(R1 - .3, t1), pt(R0 - .02, t1)
            g.poly('Stone', [(A[0], y, A[1]), (B[0], y, B[1]), (C[0], y, C[1]), (D[0], y, D[1])], n=(0, 1, 0), age=.5, ash=0)
            m = np.array(A) + np.array(B) - np.array(C) - np.array(D)
            m /= np.linalg.norm(m)
            g.poly('Stone', [(A[0], y - dy, A[1]), (B[0], y - dy, B[1]), (B[0], y, B[1]), (A[0], y, A[1])], n=(m[0], 0, m[1]), age=.64, ash=0)
            if i % 3 == 0:
                u, ya, yb = th(min(n, i + 3)), dy * i, dy * min(n, i + 3)
                C, D = pt(R1 - .3, u), pt(R0 - .02, u)
                Q = [(A[0], ya, A[1]), (B[0], ya, B[1]), (C[0], yb, C[1]), (D[0], yb, D[1])]
                g.col += [Q[0], Q[1], Q[2], Q[0], Q[2], Q[3], Q[0], Q[2], Q[1], Q[0], Q[3], Q[2]]
        # drei vorgelegte Rundstufen am Antritt sind im Lauf enthalten; die äußere Wange steigt mit
        T = np.linspace(UNTEN + .03, 0, 26)
        yw = np.clip((UNTEN - T) / UNTEN, 0, 1) * TT
        lin = [pt(R1 - .15, t) for t in T]
        for r, s in ((R1, 1), (R1 - .3, -1)):
            pts = np.array([pt(r, t) for t in T])
            V = np.stack([np.column_stack([pts[:, 0], np.full(26, -.3), pts[:, 1]]), np.column_stack([pts[:, 0], yw + .22, pts[:, 1]])], 1)
            nn = (pts - c) / r * s
            N = np.repeat(np.column_stack([nn[:, 0], np.zeros(26), nn[:, 1]])[:, None], 2, 1)
            L = np.arange(26) * r * UNTEN / 25
            g.grid('Stone', V, N, np.stack([np.column_stack([L, np.full(26, -.3)]), np.column_stack([L, yw + .22])], 1), age=.6, ash=1.0 if s > 0 else 0)
        P = [(x, y + .12, z) for (x, z), y in zip(lin, yw)]
        zug(g, 'Stone', P, [(-.24, 0), (.24, 0), (.27, .06), (.24, .14), (-.24, .14), (-.27, .06)], age=.68, ash=0)
        steigbruestung(g, [(x, y + .13, z) for x, y, z in P[2:-1]], .95)
        ws = Wand([pt(R1 + .15, UNTEN + .02), pt(R1 - .45, UNTEN + .02)])
        x, z = pt(R1 - .15, UNTEN + .02)
        wa = Wand([(x - .3, z), (x + .3, z)])
        g.pfosten(wa, .3, .62, 0, 1.45, .62, age=.62)
        g.lathe('Stone', (x, z), [(.27, 1.45), (.30, 1.62), (.22, 1.86), (0, 1.94)], 10, age=.6, ash=0)
        wand_kol(g, lin[::5] + [lin[-1]], -1, [float(y) + 1.1 for y in yw[::5]] + [TT + 1.1])


def kerzen(g, x, y, z, r, k):
    """vier elektrische Kerzen in der Laterne"""
    for i in range(4):
        a = i * math.pi / 2 + .6
        c = (x + r * math.cos(a), z + r * math.sin(a))
        g.lathe('Kerzenschaft', c, [(.018 * k, y), (.018 * k, y + .16 * k)], 6, age=0, ash=0)
        g.lathe('Kerze', c, [(.012 * k, y + .16 * k), (.026 * k, y + .20 * k), (.022 * k, y + .25 * k), (0, y + .30 * k)], 7, age=0, ash=0)


def laterne(g, x, y, z):
    """Kandelaber aus grün patinierter Bronze auf der Brüstung"""
    g.lathe('CopperGreen', (x, z), [(.17, y), (.17, y + .06), (.09, y + .12), (.07, y + .30), (.11, y + .40), (.06, y + .52), (.12, y + .62), (.20, y + .68), (.21, y + .72)], 8, age=.4, ash=0)
    g.lathe('LaternenGlas', (x, z), [(.16, y + .73), (.22, y + 1.12)], 6, age=0, ash=0)
    kerzen(g, x, y + .72, z, .07, .8)
    g.lathe('CopperGreen', (x, z), [(.27, y + 1.11), (.27, y + 1.15), (.16, y + 1.30), (.07, y + 1.36), (.09, y + 1.44), (.03, y + 1.52), (0, y + 1.60)], 6, age=.4, ash=0)


def prachtlaterne(g, x, y, z, dreh=0.0):
    """große Bronzelaterne auf den Postamenten der Hofbecken: Balusterfuß, sechs schräge Scheiben, Blattkranz, Kuppel mit Zapfen; Höhe 1,72"""
    K = dict(age=.4, ash=0)
    B = 'CopperGreen'
    g.lathe(B, (x, z), [(.23, y), (.23, y + .05), (.20, y + .07), (.13, y + .11), (.08, y + .19), (.065, y + .27), (.10, y + .33), (.115, y + .38), (.08, y + .43), (.10, y + .46), (.17, y + .52), (.19, y + .56), (.14, y + .57)], 16, **K)
    # Glas und Scheibenrahmen: unten schmal, oben weit
    a0 = math.degrees(dreh)
    g.lathe('LaternenGlas', (x, z), [(.150, y + .57), (.275, y + 1.12)], 6, a0=a0, a1=a0 + 360, age=0, ash=0)
    kerzen(g, x, y + .57, z, .085, 1.0)
    for i in range(6):
        a = dreh + i * math.pi / 3
        c, s = math.cos(a), -math.sin(a)
        for r0, y0, r1, y1, q in ((.158, .55, .285, 1.13, .017),):
            g.tube(B, [(x + r0 * c, y + y0, z + r0 * s), (x + r1 * c, y + y1, z + r1 * s)], q, 5, **K)
        # Akanthus an den oberen Ecken und am Kelch
        g.tube(B, [(x + .27 * c, y + 1.10, z + .27 * s), (x + .33 * c, y + 1.17, z + .33 * s), (x + .345 * c, y + 1.26, z + .345 * s), (x + .31 * c, y + 1.29, z + .31 * s)], [.030, .042, .034, .016], 6, **K)
        b = a + math.pi / 6
        c, s = math.cos(b), -math.sin(b)
        g.tube(B, [(x + .12 * c, y + .44, z + .12 * s), (x + .19 * c, y + .52, z + .19 * s), (x + .215 * c, y + .62, z + .215 * s), (x + .20 * c, y + .67, z + .20 * s)], [.030, .045, .032, .012], 6, **K)
        g.tube(B, [(x + .245 * c, y + 1.13, z + .245 * s), (x + .27 * c, y + 1.20, z + .27 * s), (x + .26 * c, y + 1.27, z + .26 * s)], [.05, .06, .02], 6, **K)
    for r, h in ((.158, .56), (.283, 1.135)):
        P = [(x + r * math.cos(dreh + i * math.pi / 3), y + h, z - r * math.sin(dreh + i * math.pi / 3)) for i in range(7)]
        for p, q in zip(P, P[1:]):
            g.tube(B, [p, q], .018, 5, **K)
    g.lathe(B, (x, z), [(.29, y + 1.13), (.29, y + 1.16), (.20, y + 1.18), (.215, y + 1.24), (.20, y + 1.31), (.15, y + 1.38), (.085, y + 1.42), (.085, y + 1.44), (.11, y + 1.455), (.06, y + 1.48)], 16, **K)
    g.lathe(B, (x, z), [(.05, y + 1.48), (.085, y + 1.54), (.080, y + 1.61), (.045, y + 1.68), (0, y + 1.72)], 9, **K)


def wandbrunnen(g, w, s, gross=False, rnd=None):
    """Wandbrunnen der Langgalerie: Muschelschalen übereinander auf Delphinen, bekrönt von Putten; gross: Grottenpyramide"""
    K = dict(w=w, ash=0)
    if gross:
        for i in range(7):
            y0, y1 = .1 + .55 * i, .75 + .55 * i
            r = 1.45 - .16 * i
            g.lathe('Bossen', (s + .08 * (-1) ** i, .05), [(r * .82, y0), (r, y0 + .18), (r * .92, y0 + .42), (r * .70, y1)], 13, 0, 180, sq=(1, .74), age=.75, **K)
        for i in range(3):
            y, r = .95 + 1.0 * i, 1.15 - .22 * i
            for q in (-1, 1):
                muschel(g, w, s + q * r * .62, .62 - .1 * i, y, .46 - .05 * i)
        for q in (-1, 1):
            x, z = w.xz(s + q * .72, .75)
            g.fig('putto_a' if q > 0 else 'putto_b', x, 2.15, z, w.yaw(s) + q * .4, .95)
        x, z = w.xz(s, .42)
        g.fig('putto_b', x, 3.95, z, w.yaw(s), 1.35)
        return
    g.box(w, s - .62, s + .62, -.2, 3.1, .10, .30, 'Stone', faces='flrt', c=.04, age=.6, ash=0)
    g.lathe('Bossen', (s, .22), [(.55, -.1), (.62, .25), (.40, .70), (.34, .95)], 9, 0, 180, age=.8, **K)
    muschel(g, w, s, .30, 1.18, .92)
    x, z = w.xz(s, .28)
    g.fig('maske', x, 1.42, z, w.yaw(s), .75)
    muschel(g, w, s, .28, 2.35, .62)
    g.fig('kartusche', x, 2.45, z, w.yaw(s), .85)
    x, z = w.xz(s, .30)
    g.lathe('Stone', (s, .28), [(.42, 3.1), (.46, 3.2), (.40, 3.3), (0, 3.32)], 9, age=.6, **K)
    g.fig('putto_a' if int(s * 3) % 2 else 'putto_b', x, 3.3, z, w.yaw(s), 1.35)


def muschel(g, w, s, d, y, r):
    """halbrunde Muschelschale an der Wand, Rand gewellt"""
    if lmlib.FLACH and r < 1.5:
        return
    a = np.linspace(0, math.pi, 9 if lmlib.GROB else 25)
    b = np.linspace(0, 1, 3 if lmlib.GROB else 5)
    A, B = np.meshgrid(a, b, indexing='ij')
    we = 1 + .055 * np.cos(A * 14) * B
    rr = r * (.22 + .78 * B ** .8) * we
    V, N = w.map(s - rr * np.cos(A), y - r * .42 * (1 - B ** 1.6), d + rr * np.sin(A), np.stack([-np.cos(A) * .7, np.full(A.shape, -.6), np.sin(A) * .7], -1))
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    g.grid('Stone', V, N, np.stack([A * r, B * r], -1), age=.6, ash=0)
    V2 = V + np.array([0, .035, 0])
    g.grid('Stone', V2, -N, np.stack([A * r, B * r], -1), age=.7, ash=0)
    # Rand
    g.grid('Stone', np.stack([V[:, -1], V2[:, -1]], 1), np.repeat(np.stack([N[:, -1, 0], 0 * a, N[:, -1, 2]], 1)[:, None], 2, 1), np.stack([np.stack([a * r, 0 * a], 1), np.stack([a * r, 0 * a + .04], 1)], 1), age=.5, ash=0)


def wandbecken(g, umriss, y=0.0):
    """flaches Becken vor den Wandbrunnen, dunkler Rand mit Ausbuchtungen"""
    ps = list(umriss)
    if Wand(ps + ps[:1]).L and sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ps, ps[1:] + ps[:1])) > 0:
        ps = ps[::-1]
    g.sweep('Stone', ps, [(.02, y - .1), (.05, y + .10), (.06, y + .30), (.0, y + .38), (-.26, y + .38), (-.32, y + .30), (-.30, y)], closed=True, age=.78, ash=0)
    g.poly('Beckenwasser', [(x, y + .24, z) for x, z in ps], n=(0, 1, 0), age=0, ash=0)
    g.kol(ps, -1, y + .36)
