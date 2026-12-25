"""Hausmannsturm des Residenzschlosses, 100 m: quadratischer Unterbau, Achteckschaft, Wehrgang auf Konsolen, Obergeschoss,
welsche Haube mit Okuli, offene Laterne, Zwiebel und Spitze (Wolf Caspar von Klengel 1676, wiederaufgebaut 1991).

Höhen und Halbmesser aus drei gelösten Fotostandpunkten (Taschenberg, Schlossplatz, Hofkirche) und der Befliegung vom November 2024. Front (Nordseite) -z.
Die großen Uhren sitzen an den vier Schrägseiten; unter dem Turm liegt zum Hof hin die Loggia (schloss_hof.py).
"""
import math
import numpy as np
import lmlib
from lmlib import *

INFO = {"file": "hausmannsturm.glb", "x": 481.45, "z": -279.62, "yaw": -7.0, "teilhoehe": 38.0, "zelle": 60.0,
        "notes": "Hausmannsturm nach Fotos und LoD2: Achteckschaft mit Uhr, Wehrgang, Haube mit Okuli, Laterne, Zwiebel, Spitze 100 m."}
T8 = math.tan(math.radians(22.5))


def ring(rf):
    """Achteck mit Flächenabstand rf, Umlauf wie bei allen Grundrissen (von +z über +x nach -z)"""
    R = rf / math.cos(math.radians(22.5))
    return [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in (112.5 - 45 * k for k in range(8))]


def seiten(rf):
    P = ring(rf)
    return [Wand([P[i], P[(i + 1) % 8]]) for i in range(8)]


def ecken(g, w, h, b, y0, y1, d, mat='Bossen', winkel=90.0, **k):
    """Eckquader an beiden Enden einer Seite. Lang und kurz wechseln, und zwar an den zwei Seiten einer Ecke gegenläufig;
    die Steine reichen um die eigene Dicke über die Kante, damit sie sich dort treffen und kein Spalt offen bleibt"""
    n = int((y1 - y0) / .92)
    e = d * math.tan(math.radians(winkel) / 2)
    c = .03
    for i in range(n):
        ya, yb = y0 + i * (y1 - y0) / n + .012, y0 + (i + 1) * (y1 - y0) / n - .012
        for ende in (0, 1):
            q = b if (i + ende) % 2 else b * .62
            pth = [(-e, d), (q - c, d), (q, d - c), (q, 0)]
            if ende:
                pth = [(w.L - s, t) for s, t in reversed(pth)]
            g.sweep(mat, pth, [(-c, ya), (0, ya + c), (0, yb - c), (-c, yb)], w=w, smooth=False, uvy=True, **k)
            for y, ny in ((ya, -1), (yb, 1)):
                S, D = np.meshgrid([pth[0][0], pth[-1][0]], [0, d - c], indexing='ij')
                N = np.zeros(S.shape + (3,))
                N[..., 1] = ny
                V, N = w.map(S, np.full(S.shape, y), D, N)
                g.grid(mat, V, N, np.stack([S, D], -1), **k)


def zifferblatt(g, w, c, y, R, d):
    """gemaltes Zifferblatt mit vergoldetem Ring und Zeigern; d = Abstand des Grunds von der Wand"""
    th = np.linspace(0, 2 * math.pi, 49)[:-1]
    S = np.concatenate([[c], c + R * np.cos(th)])
    Y = np.concatenate([[y], y + R * np.sin(th)])
    V, N = w.map(S, Y, np.full(49, d + .10), np.repeat([[0, 0, 1.0]], 49, 0))
    g.add('Uhr', V, N, np.stack([(S - c) / R * .5 + .5, .5 - (Y - y) / R * .5], 1), [(0, 1 + k, 1 + (k + 1) % 48) for k in range(48)], age=0, ash=0)
    g.scheibe(w, c, y, [(R + .16, d), (R + .16, d + .14), (R + .05, d + .20), (R - .04, d + .16), (R - .04, d + .10)], 48, 'Gold', age=0, ash=0)
    for ang, L, b in ((math.radians(90 - 305), R * .58, .07), (math.radians(90 - 60), R * .86, .05)):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(c - ca * .3 - sa * b, y - sa * .3 + ca * b), (c + ca * L, y + sa * L), (c - ca * .3 + sa * b, y - sa * .3 - ca * b)]
        g.sweep('Gold', pts, [(0, d + .12), (0, d + .17)], w=w, plane='v', closed=True, age=0, ash=0)
        V, N = w.map(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), np.full(3, d + .17), np.repeat([[0, 0, 1.0]], 3, 0))
        g.add('Gold', V, N, np.zeros((3, 2)), [(0, 1, 2)], age=0, ash=0)
    g.scheibe(w, c, y, [(.12, d + .17), (.10, d + .22), (0, d + .24)], 10, 'Gold', age=0, ash=0)


def hoehe(y):
    """Höhe aus der Fernaufnahme, an die Befliegung angeglichen (0,7 % ab dem Umgang)"""
    return y + .007 * max(0.0, y - 40.1)


def kranz(g, w, c, ya, ra, yi, ri, prof, n=40, welle=0.0, wellen=8, mat='Stone', **k):
    """ovaler Ring vom äußeren Umriss ra = (halbe Breite, halbe Höhe) um ya zum inneren ri um yi; prof [(t, d)] mit t = 1 außen, 0 innen.
    welle: Muschelrand, dessen Rippen nach innen auslaufen"""
    if lmlib.GROB:
        n = 16 if not lmlib.FLACH else 8
        prof = [prof[0], prof[1], prof[-2], prof[-1]] if len(prof) > 4 else prof
    th = np.linspace(0, 2 * math.pi, n + 1)
    wl = welle * np.cos(wellen * th)

    def P(t, d):
        a = ri[0] + (ra[0] - ri[0]) * t + wl * t ** 2
        b = ri[1] + (ra[1] - ri[1]) * t + wl * t ** 2
        return np.stack([c + a * np.cos(th), yi + (ya - yi) * t + b * np.sin(th), np.full(n + 1, d) + (.6 * wl * t * (1 - t) if welle else 0)], -1)
    for (t0, d0), (t1, d1) in zip(prof[:-1], prof[1:]):
        A, B = P(t0, d0), P(t1, d1)
        T = np.roll(A[:-1], -1, 0) - np.roll(A[:-1], 1, 0)
        T = np.vstack([T, T[:1]])
        N = np.cross(B - A, T)
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
        N = np.repeat(N[:, None], 2, 1)
        Q = np.stack([A, B], 1)
        V, N = w.map(Q[..., 0], Q[..., 1], Q[..., 2], N)
        g.grid(mat, V, N, Q[..., :2], **k)


class Schraeg:
    """Wand, deren Fläche um neig je Meter Höhe zurückweicht (Muscheln auf der Haubenschräge)"""

    def __init__(self, w, ym, neig):
        self.w, self.ym, self.neig = w, ym, neig

    def __getattr__(self, name):
        return getattr(self.w, name)

    def map(self, S, Y, D, N):
        return self.w.map(S, Y, np.asarray(D, float) - self.neig * (np.asarray(Y, float) - self.ym), N)


def schichten(y0, y1, h=.56, tief=.05):
    """Querschnitt der Bossenquader übereinander, jede Schicht ringsum gefast"""
    n = max(1, int(round((y1 - y0) / h)))
    q = []
    for j in range(n):
        u, o = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
        q += [(-tief, u), (-tief, u + .015), (-.012, u + .04), (0, u + .07), (0, o - .07), (-.012, o - .04), (-tief, o - .015), (-tief, o)]
    return q


def bogenquader(g, w, op, y1, e, d, n=13, **k):
    """Keilsteine über dem Blendbogen, die bis an die Turmkanten und das Friesband strahlen"""
    r0, L = op.w / 2, w.L

    def aussen(a):
        dx, dy = -math.cos(a), math.sin(a)
        t = [(y1 - op.y1) / dy if dy > 1e-6 else 1e9, ((L + e - op.c) / dx if dx > 0 else (-e - op.c) / dx) if abs(dx) > 1e-6 else 1e9]
        return op.c + dx * min(t), op.y1 + dy * min(t)
    ecke = math.atan2(y1 - op.y1, op.c + e)
    for i in range(n):
        a0, a1 = math.pi * i / n + .008, math.pi * (i + 1) / n - .008
        P = [(op.c - r0 * math.cos(a0), op.y1 + r0 * math.sin(a0)), aussen(a0)]
        P += [aussen(x) for x in (ecke, math.pi - ecke) if a0 + .02 < x < a1 - .02]
        P += [aussen(a1), (op.c - r0 * math.cos(a1), op.y1 + r0 * math.sin(a1))]
        P = np.array(P)
        m = P.mean(0)
        g.sweep('Bossen', [tuple(p) for p in P], [(0, -.02), (0, d - .05), (-.05, d)], w=w, plane='v', closed=True, smooth=False, **k)
        I = m + (P - m) * (1 - .05 / np.maximum(.2, np.linalg.norm(P - m, axis=1)))[:, None] * .985
        V, N = w.map(I[:, 0], I[:, 1], np.full(len(I), d - .002), np.repeat([[0, 0, 1.0]], len(I), 0))
        g.add('Bossen', V, N, I, [(0, j, j + 1) for j in range(1, len(I) - 1)], **k)


def bau():
    g = Geo()
    g.vorhang = False
    r = np.random.default_rng(1676)
    # ----- quadratischer Unterbau (größtenteils zwischen den Schlossflügeln); nach Süden springt er unter der Loggia zurück
    H, rs = 8.65, 7.35                         # halbe Breite des Unterbaus, Flächenabstand des Achteckschafts
    HS = 5.5
    q = [(-H, HS), (H, HS), (H, -rs), (-H, -rs)]
    for i in range(4):
        w = Wand([q[i], q[(i + 1) % 4]])
        c = w.L / 2
        ops = []
        if i == 2:                            # Nordseite: Fenster über dem Grünen Tor und im Volutengiebel, neben den Trophäen bleibt die Wand geschlossen
            for y0, y1, xs, b in ((13.5, 16.0, (-3.4, 0, 3.4), 1.3),):
                for s in xs:
                    ops.append(Op(c + s, b, y0, y1))
            ops.append(Op(c, 1.25, 19.4, 21.2, 'arch'))
            g.age = .35
            for o in ops:
                g.fenster(w, o, .5, frame=[(.22, 0), (.22, .08), (0, .05)], cols=2, rows=3, bar=.06)
        g.age, g.ash = .42, 1.0
        tor = [Op(c, 3.06, -1.5, 3.1, 'arch')] if i in (0, 2) else []           # Durchgang vom Grünen Tor in den Großen Schlosshof, Laibung im Hofmodell
        for y0, y1 in ((-1.5, 7.0), (7.0, 12.0), (12.0, 18.0), (18.0, 22.4)):
            g.panel(w, 0, w.L, y0, y1, [o for o in tor + ops if y0 <= o.y0 < y1])
        if i == 2:
            g.age = .55
            ecken(g, w, 0, 1.3, .5, 22.2, .06, ash=0)
    tb = rs * T8
    # Südseite über der Loggia: Mauer mit schrägen Schultern bis an die Kanten des Achtecks; Nordseite: geschweifte Schultern mit Eckpfeilern
    ws, wn = Wand([(-H, rs), (H, rs)]), Wand([(H, -rs), (-H, -rs)])
    c = H
    g.age, g.ash = .30, 1.0
    for s, y in ((np.array([0, H - tb]), np.array([21.9, 24.7])), (np.array([H + tb, 2 * H]), np.array([24.7, 21.9]))):
        g.between(ws, s, np.full(2, 19.6), y, 0, 'Stone')
    u = np.linspace(0, 1, 9)
    kurve = 22.4 + 4.1 * (.25 * u + .75 * u ** 2.4)
    g.age = .5
    for s, y in ((H - 7.1 + (7.1 - tb) * u, kurve), (H + tb + (7.1 - tb) * u, kurve[::-1])):
        g.between(wn, s, np.full(9, 22.3), y, 0, 'Stone')
        g.between(Wand([(-H, -rs + .55), (H, -rs + .55)]), s, np.full(9, 22.3), y, 0, 'Stone')
    for sg in (-1, 1):
        K = dict(age=.72, ash=0.0)
        P = [(c + sg * (tb + (7.1 - tb) * float(1 - v)), float(y)) for v, y in zip(u, kurve)]
        g.sweep('Stone', P if sg < 0 else P[::-1], [(-.05, -.6), (.22, -.6), (.26, -.5), (.26, .10), (.18, .16), (-.05, .16)], w=wn, plane='v', caps=True, **K)
        for x, y, R in ((c + sg * (tb + .25), 26.45, .42), (c + sg * 6.75, 22.75, .40)):
            g.scheibe(wn, x, y, [(R, -.5), (R, .24), (R * .72, .26), (R * .60, .16), (R * .30, .24), (0, .30)], 16, 'Stone', **K)
        g.box(wn, c + sg * 7.7 - .58, c + sg * 7.7 + .58, 21.9, 23.35, -.95, .16, 'Stone', faces='flrt', c=.03, **K)
        g.box(wn, c + sg * 7.7 - .70, c + sg * 7.7 + .70, 23.35, 23.62, -1.05, .28, 'Stone', faces='flrtb', c=.03, **K)
        x, z = wn.xz(c + sg * 7.7, -.40)
        g.lathe('Stone', (x, z), [(.26, 23.6), (.18, 23.75), (.20, 23.85)] + [(.42 * math.sin(a_), 24.22 - .42 * math.cos(a_)) for a_ in np.linspace(.5, math.pi, 9)], 14, **K)
    # Blechschrägen über den vier Ecken
    for sx in (1, -1):
        for sz in (1, -1):
            hoch = 24.7 if sz > 0 else 25.6
            e, A, C = (sx * H, 21.9, sz * rs), (sx * rs, hoch, sz * tb), (sx * tb, hoch, sz * rs)
            g.dach('RoofMetal', [e, A, C], age=.5)
    # ----- Achteckschaft
    P = ring(rs)
    hell = {0: .22, 1: .30, 2: .70, 3: .55, 4: .20, 5: .26, 6: .58, 7: .62}     # ausgebesserte Seiten hell, übrige schwarz verwittert
    for i, w in enumerate(seiten(rs)):
        c = w.L / 2
        g.age, g.ash = .45, 0.0
        # gerade Seiten tragen Fenster (0 Süd, 2 Ost, 4 Nord, 6 West), die Schrägseiten je eine große Uhr
        ops = {0: [Op(c - .50, .76, 23.0, 25.4), Op(c + .50, .76, 23.0, 25.4), Op(c - .50, .76, 31.3, 33.5), Op(c + .50, .76, 31.3, 33.5)],
               4: [Op(c - .58, .85, 25.0, 27.0), Op(c + .58, .85, 25.0, 27.0), Op(c, 1.05, 32.0, 33.6, 'arch')],
               2: [Op(c - .50, .76, 32.0, 33.6), Op(c + .50, .76, 32.0, 33.6), Op(c, 1.0, 27.0, 28.9)],
               6: [Op(c - .50, .76, 32.0, 33.6), Op(c + .50, .76, 32.0, 33.6)]}.get(i, [])
        for o in ops:
            g.fenster(w, o, .45, frame=[(.12, 0), (.12, .08), (.05, .10), (0, .04)] if o.w < 1 else [(.2, 0), (.2, .10), (.05, .10), (0, .04)], cols=2, rows=4 if o.y1 - o.y0 > 1.8 else 3, bar=.05)
        for o in ops[::2] if i != 4 else ops[:1]:
            if o.w < 1:
                # gemeinsame Verdachung über dem Paar
                g.box(w, c - 1.12, c + 1.12, o.y1 + .16, o.y1 + .34, 0, .20, 'Stone', faces='flrtb', age=.6)
                g.box(w, c - 1.10, c + 1.10, o.y0 - .22, o.y0 - .08, 0, .18, 'Stone', faces='flrtb', age=.6)
        if i == 4:
            haube(g, w, c, 27.42, 2.5, 'drei', .62, .20, .34, age=.6)
            g.poly('Stone', [w.map(np.array([s_]), np.array([y]), np.array([.12]), np.array([[0, 0, 1.0]]))[0][0] for s_, y in ((c - 1.1, 27.44), (c + 1.1, 27.44), (c, 28.0))], n=(w.n[0][0], 0, w.n[0][1]), age=.5, ash=0)
        g.age, g.ash = hell[i], 1.0
        g.panel(w, 0, w.L, {0: 19.6, 4: 22.3}.get(i, 21.0), 29.5, [o for o in ops if o.y0 < 29])
        g.panel(w, 0, w.L, 29.5, 37.7, [o for o in ops if o.y0 >= 29])
        g.age = max(.5, hell[i])
        ecken(g, w, 0, .95, 24.8 if i in (0, 1, 7) else 25.8, 37.3, .05, winkel=45.0, ash=0)
        if i == 0:
            # helle Tafel mit der Hofuhr
            g.box(w, c - 1.72, c + 1.72, 26.75, 30.25, 0, .10, 'FrameWhite', faces='flrtb', c=.03, age=.1, ash=0)
            zifferblatt(g, w, c, 28.5, 1.48, .10)
        elif i % 2:
            zifferblatt(g, w, c, 35.85, 1.50, .0)
    # ----- Umgang auf Kragsteinen: Band, darüber zwei Lagen Blöcke, an den Ecken breite Volutenkonsolen
    P = ring(rs)
    g.age, g.ash = .85, 0.0
    g.sweep('Stone', P, [(0, 37.72), (.08, 37.76), (.16, 37.86), (.16, 38.52), (.05, 38.6), (.05, 39.56)], closed=True)
    for x, z in ring(rs + .06):
        g.lathe('Stone', (x, z), [(.21 * math.sin(a), 37.36 - .21 * math.cos(a)) for a in np.linspace(0, math.pi, 7)], 9, age=.95)
    for w in seiten(rs):
        for f in (.27, .5, .73):
            g.age = .80
            g.box(w, w.L * f - .24, w.L * f + .24, 39.08, 39.56, 0, .90, c=.04)
            konsole(g, w, w.L * f, 38.62, 39.08, .40, .62)
        for f in (.155, .385, .615, .845):
            g.age = .90
            g.box(w, w.L * f - .19, w.L * f + .19, 38.62, 39.0, 0, .40, c=.04)

    def quer(p, b):
        """kurze Wand quer über eine Turmkante"""
        n = np.array(p) / math.hypot(*p)
        t = np.array([n[1], -n[0]])
        return Wand([tuple(np.array(p) - t * b), tuple(np.array(p) + t * b)])
    for p in P:
        konsole(g, quer(p, .42), .42, 38.45, 39.56, .84, 1.02, age=.82)
    g.age = .82
    g.sweep('Stone', P, [(-.05, 39.56), (.92, 39.56), (.92, 39.72), (.98, 39.78), (1.07, 39.88), (1.07, 40.10), (1.01, 40.18), (-1.5, 40.22)], closed=True)
    # dunkle Eckpfosten, dazwischen vergoldete Gitterfelder aus Ringen und Ranken unter einem schlichten Handlauf
    for p in ring(8.12):
        q = quer(p, .30)
        g.box(q, 0, q.L, 40.15, 41.28, -.28, .28, c=.03, age=.92, ash=0)
        g.box(q, -.07, q.L + .07, 41.28, 41.46, -.35, .35, c=.05, age=.80, ash=0)
    K = dict(age=0, ash=0)
    for w in seiten(8.26):
        a, b = .40, w.L - .40
        if lmlib.FLACH:
            # Weitstufe: Zwei geschlossene Bänder mit derselben Menge Gold halten den Goldton, an dem man den Turm aus der Ferne erkennt
            for y0, y1 in ((40.36, 40.62), (40.94, 41.22)):
                g.rect(w, a, b, y0, y1, 0, 'Gold', **K)
            continue
        for y, h in ((40.30, .06), (41.18, .06)):
            g.box(w, a, b, y, y + h, -.03, .03, 'Gold', **K)
        g.box(w, a, b, 41.38, 41.43, -.03, .03, 'CopperDark', age=.6, ash=0)
        n = 9
        old = g.grp
        for grp in ('nah', 'fern'):
            g.grp = grp
            for i in range(n):
                s = a + (b - a) * (i + .5) / n
                f = (b - a) / n / 2
                if grp == 'nah':
                    g.box(w, s - f - .018, s - f + .018, 40.36, 41.18, -.018, .018, 'Gold', faces='flr', **K)
                    g.box(w, s - .014, s + .014, 40.36, 41.18, -.014, .014, 'Gold', faces='flr', **K)
                    g.box(w, s - f, s + f, 40.755, 40.785, -.014, .014, 'Gold', faces='ftb', **K)
                    g.scheibe(w, s, 40.77, [(.15, .02), (.095, .02)], 10, 'Gold', **K)
                    g.scheibe(w, s, 40.77, [(.095, -.02), (.15, -.02)], 10, 'Gold', **K)
                    for sx in (-1, 1):
                        for sy in (-1, 1):
                            g.scheibe(w, s + sx * f * .55, 40.77 + sy * .235, [(.135, .015), (.09, .015)], 8, 'Gold', **K)
                            g.scheibe(w, s + sx * f * .55, 40.77 + sy * .235, [(.045, .015), (0, .02)], 6, 'Gold', **K)
                    g.scheibe(w, s, 40.77, [(.05, .02), (0, .04)], 6, 'Gold', **K)
                else:
                    for sx in (-1, 1):
                        g.box(w, s + sx * f * .5 - .085, s + sx * f * .5 + .085, 40.36, 41.18, -.01, .01, 'Gold', faces='f', **K)
        g.grp = old
    # ----- Obergeschoss: Bossenquader mit hellen Fugen, auf jeder Seite ein flacher Blendbogen mit Fenster und Rundfenster
    ro = 6.60
    y0, yk, yb = 40.2, 47.96, 50.45
    d = .12
    e = d * T8
    b = (ro * 2 * T8 - 2.96) / 2
    for i, w in enumerate(seiten(ro)):
        c = w.L / 2
        dunkel = {0: .50, 1: .62, 2: .55, 3: .58, 4: .72, 5: .80, 6: .74, 7: .60}[i]
        neu = i in (0, 2)                       # im Wiederaufbau erneuerte helle Fenstergewände
        N = Op(c, 2.96, y0, yk, 'arch')
        g.age, g.ash = .12, 0.0
        g.fenster(w, N, .24, glas=None)
        g.panel(w, 0, w.L, y0, yb + .1, [N])
        g.age, g.ash = dunkel, 1.0
        o1 = Op(c, 1.22, 43.02, 45.28)
        o2 = Op(c, 1.10, 47.02, 48.12, 'oval', n=20)
        g.panel(w, N.a - .02, N.b + .02, y0, 46.0, [o1], -.24)
        g.panel(w, N.a - .02, N.b + .02, 46.0, N.top + .02, [o2], -.24)
        g.fenster(w, o1, .30, d=-.24, frame=[(.44, 0), (.44, .10), (.10, .10), (.08, .06), (0, .06)] if neu else [(.15, 0), (.15, .06), (.03, .06), (0, .03)], cols=2, rows=3, bar=.055, rahmen=.10, holz='Wood', age=.04 if neu else .22)
        if neu:
            g.box(w, c - 1.05, c + 1.05, 42.55, 43.02, -.24, -.12, c=.02, age=.04, ash=0)
        g.fenster(w, o2, .52, d=-.24, frame=[(.02, 0), (0, 0)], cols=2, rows=2, bar=.05, rahmen=.07, holz='Wood', age=.3)
        kranz(g, w, c, 47.60, (1.04, 1.31), 47.57, (.55, .55), [(1, -.24), (1, -.04), (.90, .03), (.55, .04), (.22, .0), (0, -.10), (0, -.40)], age=.06 if i in (0, 1, 3, 7) else .20, ash=0)
        if not lmlib.GROB:
            for sg in (-1, 1):
                g.scheibe(w, c + sg * .30, 48.50, [(.24, -.04), (.24, .12), (.17, .13), (.14, .08), (.08, .14), (0, .17)], 12, ash=0, age=.30)
                g.scheibe(w, c + sg * .24, 46.58, [(.17, -.04), (.16, .10), (0, .16)], 9, ash=0, age=.35)
            g.scheibe(w, c, 46.62, [(.20, -.04), (.18, .14), (0, .22)], 10, ash=0, age=.30, sq=(1, 1.3))
            g.scheibe(w, c, 48.68, [(.18, -.04), (.16, .12), (0, .18)], 9, ash=0, age=.40)
        # Eckquader und strahlende Keilsteine
        g.age = dunkel + .06
        for p in ([(-e, d), (b - .04, d), (b, d - .04), (b, 0)], [(w.L - b, 0), (w.L - b, d - .04), (w.L - b + .04, d), (w.L + e, d)]):
            g.sweep('Bossen', p, schichten(y0 + .45, yk), w=w, smooth=False, uvy=True)
        bogenquader(g, w, N, yb, e, d)
        x, z = w.xz(c, d - .02)
        g.fig('maske', x, 49.40, z, w.yaw(c), 1.10)
    P = ring(ro)
    g.age, g.ash = .70, 0.0
    g.sweep('Stone', P, [(.26, y0), (.26, y0 + .30), (.18, y0 + .40), (.12, y0 + .45)], closed=True)
    # Friesband, Zahnfries und weit ausladendes Traufgesims
    g.sweep('Stone', P, [(.12, yb), (.12, 50.92), (.19, 50.97), (.22, 51.05), (.15, 51.12), (.17, 51.24), (.24, 51.26), (.24, 51.44), (.44, 51.50), (.72, 51.56), (.86, 51.62), (.86, 51.70), (1.02, 51.74), (1.20, 51.82), (1.30, 51.92), (1.32, 52.10), (1.40, 52.14)], closed=True)
    if not lmlib.GROB:
        for w in seiten(ro + .24):
            for q in range(17):
                s = w.L * (q + .5) / 17
                g.box(w, s - .10, s + .10, 51.27, 51.43, 0, .13, faces='flrb', age=.55)
    # ----- welsche Haube
    rh = 7.0
    hp = [(1.0, 52.14), (1.03, 52.22), (.86, 52.42), (.74, 52.8), (.66, 53.4), (.57, 54.0), (.41, 54.65), (.24, 55.3), (.08, 56.0), (-.10, 56.75), (-.32, 57.5), (-.56, 58.13), (-.88, 58.8), (-1.31, 59.5), (-1.95, 60.1), (-2.72, 60.57), (-3.32, 60.85)]
    hp = [(o, hoehe(y)) for o, y in hp]
    P = ring(rh)
    g.age = .45
    g.sweep('CopperDark', P, hp, closed=True)
    k8 = 1 / math.cos(math.radians(22.5))
    for x, z in P:
        # Gratrippen
        l = math.hypot(x, z)
        g.tube('CopperDark', [(x * (1 + a * k8 / l), y, z * (1 + a * k8 / l)) for a, y in hp[1:]], .07, 5)
    for w in seiten(7.33):
        # Muschel aus hellem Sandstein: gewellter Rand, tiefe Kehle, das Fenster sitzt unter der Mitte
        c, ym, yf = w.L / 2, hoehe(54.86), hoehe(54.72)
        w = Schraeg(w, ym, .23)
        kranz(g, w, c, ym, (1.36, 1.27), yf, (.72, .62), [(1, -.35), (1, .34), (.94, .41), (.80, .38), (.55, .24), (.25, .13), (.08, .10), (0, .12), (0, .03)], n=48, welle=.055, wellen=11, age=.10, ash=0)
        g.scheibe(w, c, yf, [(.74, .05), (0, .05)], 18, 'Glass', sq=(1, .87), age=0, ash=0)
        if not lmlib.GROB:
            for s, q in ((-.24, .012), (0, .035), (.24, .012)):
                g.box(w, c + s - q, c + s + q, yf - .60, yf + .60, .05, .10, 'Wood', faces='flr', age=0, ash=0)
            for v, q in ((-.06, .035), (.24, .012)):
                g.box(w, c - .70, c + .70, yf + v - q, yf + v + q, .05, .10, 'Wood', faces='ftb', age=0, ash=0)
            for s, q in ((-.26, .17), (0, .22), (.26, .17)):
                g.scheibe(w, c + s, yf - .74, [(q, .02), (q * .9, .28), (0, .36)], 9, ash=0, age=.35)
    # ----- offene Laterne: Sockel mit Feldern, Arkaden, goldene Kugeln tragen das Dach
    rl = 3.35
    P = ring(rl)
    g.age = .5
    g.sweep('CopperDark', P, [(o, hoehe(y)) for o, y in [(.42, 60.5), (.40, 60.95), (.28, 61.15), (.08, 61.28), (.08, 62.42), (.14, 62.47), (.26, 62.56), (.34, 62.66), (.34, 62.88), (.22, 62.95), (0, 62.98)]], closed=True)
    yu, yo = hoehe(62.96), hoehe(67.62)
    for i, w in enumerate(seiten(rl)):
        c = w.L / 2
        o = Op(c, 1.41, hoehe(63.30), hoehe(65.85), 'arch')
        g.fenster(w, o, .45, frame=[(.15, 0), (.15, .07), (.04, .07), (0, .03)], glas=None, mat='CopperDark')
        g.panel(w, 0, w.L, yu, yo, [o], mat='CopperDark')
        wi = Wand([w.xz(w.L - .2, -.45), w.xz(.2, -.45)])
        g.panel(wi, 0, wi.L, yu, yo, [Op(wi.L / 2, o.w, o.y0, o.y1, 'arch')], mat='CopperDark')
        for s in (.20, w.L - .20):
            g.box(w, s - .17, s + .17, yu, hoehe(66.95), 0, .11, 'CopperDark', faces='flrtb', c=.02)
            g.box(w, s - .19, s + .19, hoehe(66.95), hoehe(67.10), 0, .15, 'CopperDark', faces='flrtb', c=.03)
            g.box(w, s - .23, s + .23, hoehe(67.10), hoehe(67.38), 0, .21, 'CopperDark', faces='flrtb', c=.06)
            g.box(w, s - .26, s + .26, hoehe(67.38), hoehe(67.50), 0, .25, 'CopperDark', faces='flrtb', c=.02)
        for sg in (-1, 1):
            g.box(w, c + sg * .82 - .13, c + sg * .82 + .13, o.y1 - .13, o.y1 + .02, 0, .12, 'CopperDark', faces='flrtb', c=.02)
        g.scheibe(w, c, hoehe(66.95), [(.20, 0), (.19, .14), (.12, .20), (0, .22)], 9, 'CopperDark', sq=(1, 1.4))
        # Sockelfeld, auf den vier Hauptseiten mit kleinem Rundfenster
        q = w.L * .5 - .30
        g.sweep('CopperDark', [(c - q, hoehe(61.45)), (c - q, hoehe(62.28)), (c + q, hoehe(62.28)), (c + q, hoehe(61.45))], [(.05, .08), (.04, .13), (-.03, .13), (-.05, .08)], w=w, plane='v', closed=True)
        if i % 2 == 0:
            g.scheibe(w, c, hoehe(61.87), [(.34, .08), (.33, .15), (.25, .15), (.24, .10)], 8, 'CopperDark')
            g.scheibe(w, c, hoehe(61.87), [(.25, .10), (0, .10)], 8, 'Glass', age=0)
        # vergoldete Brüstungsgitter
        y0_, y1_ = o.y0 + .12, o.y0 + 1.16
        for y in (y0_, y1_ - .06):
            g.box(w, o.a, o.b, y, y + .06, -.20, -.14, 'Gold', **K)
        if lmlib.GROB:
            g.box(w, o.a + .1, o.b - .1, y0_ + .2, y1_ - .3, -.18, -.16, 'Gold', faces='f', **K)
            continue
        for n in range(4):
            s = o.a + o.w * (n + .5) / 4
            g.box(w, s - .012, s + .012, y0_, y1_, -.18, -.155, 'Gold', faces='flr', **K)
            for v in (.30, .74):
                g.scheibe(w, s, y0_ + v, [(.155, -.15), (.105, -.15)], 9, 'Gold', **K)
                g.scheibe(w, s, y0_ + v, [(.05, -.15), (0, -.13)], 6, 'Gold', **K)
        g.box(w, o.a, o.b, y0_ + .505, y0_ + .535, -.18, -.155, 'Gold', faces='ftb', **K)
    g.poly('CopperDark', [(x, yu + .02, z) for x, z in P], n=(0, 1, 0))
    g.poly('CopperDark', [(x, yo - .02, z) for x, z in P], n=(0, -1, 0))
    g.sweep('CopperDark', P, [(0, yo - .1), (.08, yo), (.08, yo + .14), (.17, yo + .19), (.17, yo + .30), (-.55, yo + .33), (-.55, hoehe(68.72))], closed=True, age=.75)
    for x, z in ring(rl + .06):
        g.lathe('Gold', (x, z), [(.42 * math.sin(a), hoehe(68.30) - .42 * math.cos(a)) for a in np.linspace(0, math.pi, 10)], 14, age=0, ash=0)
    # ausladendes Dach, das sich zum Hals der Zwiebel einzieht
    zp = [(-.6, 68.68), (.28, 68.70), (.30, 68.88), (.42, 68.93), (.44, 69.12), (.56, 69.20), (.60, 69.36), (.67, 69.44), (.67, 69.64), (.58, 69.74), (.14, 70.30), (-.29, 70.98), (-.75, 71.42), (-1.12, 71.85), (-1.42, 72.38), (-1.62, 72.88)]
    zp = [(o, hoehe(y)) for o, y in zp]
    g.sweep('CopperDark', P, zp, closed=True)
    for x, z in P:
        l = math.hypot(x, z)
        g.tube('CopperDark', [(x * (1 + a * k8 / l), y, z * (1 + a * k8 / l)) for a, y in zp[9:]], .05, 5)
    # durchbrochene Zwiebel mit Kartuschenfenstern
    rz = 2.0
    P = ring(rz)
    bp = [(-.27, 72.84), (-.10, 73.08), (.10, 73.42), (.32, 73.95), (.50, 74.55), (.62, 75.15), (.65, 75.6), (.58, 76.05), (.40, 76.42), (.10, 76.80), (-.22, 77.12), (-.50, 77.45), (-.78, 77.88), (-.96, 78.29), (-1.10, 78.75)]
    bp = [(o, hoehe(y)) for o, y in bp]
    g.sweep('CopperDark', P, bp, closed=True)
    for w in seiten(2.62):
        c, y = w.L / 2, hoehe(74.72)
        kranz(g, w, c, y, (.90, 1.16), y, (.54, .66), [(1, -.75), (1, .20), (.75, .27), (.40, .17), (.15, .20), (0, .12), (0, -.40)], n=28, welle=.05, wellen=6, mat='CopperDark', age=.55, ash=0)
        g.scheibe(w, c, y, [(.56, -.02), (0, -.02)], 14, 'CopperDark', sq=(1, 1.22), age=1.0, ash=0)
        if not lmlib.GROB:
            for sx in (-1, 1):
                g.scheibe(w, c + sx * .34, y + 1.14, [(.23, -.3), (.23, .30), (.16, .32), (.12, .24), (.07, .32), (0, .34)], 10, 'CopperDark', age=.5)
                g.scheibe(w, c + sx * .26, y - 1.12, [(.17, -.4), (.17, .28), (.11, .30), (0, .33)], 9, 'CopperDark', age=.5)
    for x, z in P:
        l = math.hypot(x, z)
        g.tube('CopperDark', [(x * (1 + a * k8 / l), y, z * (1 + a * k8 / l)) for a, y in bp[1:]], .05, 5)
    # Nadel, Kugel, Wetterfahne mit Banner und Pfeil
    g.lathe('CopperDark', (0, 0), [(q * 1.05, hoehe(y)) for q, y in ((1.03, 78.29), (.78, 79.25), (.72, 80.1), (.68, 81.16), (.55, 84.9), (.385, 89.2), (.247, 92.97), (.12, 95.3))], 8, a0=22.5, a1=382.5)
    kug = lambda y, R: g.lathe('Gold', (0, 0), [(R * math.sin(a), y - R * math.cos(a)) for a in np.linspace(0, math.pi, 10)], 14, **K)
    kug(hoehe(95.76), .47)
    yv = hoehe(98.50)
    g.lathe('Gold', (0, 0), [(.10, hoehe(96.1)), (.07, hoehe(97.0)), (.17, hoehe(97.2)), (.10, hoehe(97.4)), (.08, hoehe(97.6)), (.24, hoehe(97.85)), (.12, hoehe(98.0)), (.10, hoehe(98.9)), (.28, hoehe(99.1)), (.16, hoehe(99.35)), (.05, hoehe(99.55)), (.035, hoehe(102.58)), (0, hoehe(102.6))], 9, **K)
    for a in range(4):
        q = math.radians(45 * a)
        g.tube('Gold', [(-.75 * math.cos(q), hoehe(97.3), -.75 * math.sin(q)), (.75 * math.cos(q), hoehe(97.3), .75 * math.sin(q))], .018, 4, **K)
    for dz, sg in ((.02, 1), (-.02, -1)):
        g.poly('Gold', [(.08, yv - .42, dz), (2.15, yv - .30, dz), (1.75, yv + .0, dz), (2.15, yv + .30, dz), (.08, yv + .36, dz)], n=(0, 0, sg), **K)
        g.poly('Gold', [(-.08, yv - .16, dz), (-1.55, yv - .10, dz), (-1.55, yv + .06, dz), (-.08, yv + .20, dz)], n=(0, 0, sg), **K)
        g.poly('Gold', [(-1.5, yv - .17, dz), (-2.25, yv - .02, dz), (-1.5, yv + .13, dz)], n=(0, 0, sg), **K)
    # Kollision mit offenem Durchgang; nach Süden erst über der Loggia in voller Tiefe
    for a, b in ((-H, -1.5), (1.5, H)):
        g.kol([(a, HS), (b, HS), (b, -rs), (a, -rs)], -2, 24)
    g.kol([(-1.5, HS), (1.5, HS), (1.5, -rs), (-1.5, -rs)], 4.2, 24)
    g.kol(ring(rs + .2), 20.4, 40.2)
    g.kol(ring(6.7), 40.2, 53)
    return g


def strahler():
    L = []
    for a in range(0, 360, 45):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        L += [((c * 19, 24.5, s * 19), 5200.0), ((c * 7.9, 41.0, s * 7.9), 330.0), ((c * 8.7, 53.2, s * 8.7), 420.0), ((c * 1.6, 63.4, s * 1.6), 40.0), ((c * 5.2, 61.4, s * 5.2), 160.0), ((c * 5.0, 71.2, s * 5.0), 60.0)]
    return L
