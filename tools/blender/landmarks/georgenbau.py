"""Georgenbau des Residenzschlosses: Schlossplatzfront mit Georgentor, Kriegerfiguren, Reiterrelief und Stufengiebel, Stadtseite zur
Schloßstraße, befahrbare Durchfahrt mit zwei Seitengängen, Rundoriels, Turmlaterne, Jagdtorflügel zum Stallhof.

Maße: Frontbreiten und Traufhöhe aus den LoD2-Teilen, Gliederung aus entzerrten Fotos (31,4 Bildpunkte je Meter, 2014 bis 2023).
Zustand nach der Instandsetzung: heller, teils neuer Sandstein, dunkle Gesimse und Bildwerke.
"""
import math

import numpy as np

import lmlib
import schloss_figuren  # noqa: F401  (trägt Reiter, Krieger, Hermen und Löwen ein)
from figuren import V3
from schloss_teile import *

INFO = {"file": "georgenbau.glb", **LAGE, "teilhoehe": 16.0, "zelle": 34.0,
        "notes": "Georgenbau: Georgentor mit Kriegerfiguren, Reiterrelief Herzog Georgs, Rundoriels, Stadtseite, Durchfahrt, Jagdtorflügel."}
TR = 25.6                                                   # Traufe
A, B = (53.28, -70.92), (76.82, -63.68)                     # Schlossplatzfront, West- und Ostende
SA, SB = (47.8, -39.0), (61.1, -35.0)                       # Stadtseite
KR = [(.20, 0), (.20, .05), (.14, .09), (.05, .07), (.03, .03), (0, .02)]


def bogenrelief(g, w, o, r0, r1, d, art='ranke', x=0.0, mat='Relief', wulst=.0, **k):
    """Reliefband auf einem Rundbogen: r0/r1 Halbmesser, Bild läuft am Bogen entlang"""
    y, h = RE[art]
    n = 28
    th = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
    R = np.array([r0, (r0 + r1) / 2, r1])
    T, RR = np.meshgrid(th, R, indexing='ij')
    f = o.rise / (o.w / 2)
    N = np.zeros(T.shape + (3,))
    N[..., 2] = 1
    D = d + wulst * np.array([0, 1, 0])[None].repeat(n + 1, 0)
    V, N = w.map(o.c + RR * np.sin(T), o.y1 + RR * np.cos(T) * f, D, N)
    b = math.pi * (r0 + r1) / 2 * h / (r1 - r0)
    U = (x + (T / math.pi + .5) * b) / RE_B
    Vv = (y + (h - (RR - r0) / (r1 - r0) * h * .98 - .01) * RE_PX) / 2048
    k.setdefault('ash', 0.0)
    g.grid(mat, V, N, np.stack([U, Vv], -1), **k)


def kreuzfenster(g, w, s, b, y0, y1, kaempfer, n=2, pf=.30, age=.35, d=0.0, relief_pf=False, holz='FrameBraun', **k):
    """Kreuzstockfenster: n Bahnen, steinerner Pfosten und Kämpfer; gibt die Öffnungen zurück"""
    aus = []
    ges = n * b + (n - 1) * pf
    for i in range(n):
        c = s - ges / 2 + b / 2 + i * (b + pf)
        for u, o_, r in ((y0, kaempfer - .10, 3), (kaempfer + .10, y1, 2)):
            o = Op(c, b, u, o_)
            # Laibung ab der Wandfläche: beginnt sie weiter hinten, scheint durch den Spalt am Gewände der Himmel
            g.fenster(w, o, .38, d=d, cols=2 if b < 1.4 else 3, rows=r, bar=.04, rahmen=.065, holz=holz, sill=u == y0, age=age)
        # Kämpfer; die Wand bekommt eine durchgehende Öffnung (g.panel kennt keine übereinanderliegenden)
        g.box(w, c - b / 2, c + b / 2, kaempfer - .10, kaempfer + .10, d - .12, d, 'Stone', faces='ftb', age=age, ash=0)
        aus.append(Op(c, b, y0, y1))
        if relief_pf and i:
            relief(g, w, c - b / 2 - pf + .03, c - b / 2 - .03, y0 + .1, y1 - .05, 'hoch', (i + int(s)) % 6, d=d + .03, age=age + .2)
    a, e = s - ges / 2, s + ges / 2
    g.sweep('Stone', [(a - .04, y0), (a - .04, y1 + .04), (e + .04, y1 + .04), (e + .04, y0)], [(.20, 0), (.20, .05), (.14, .10), (.04, .08), (0, .0)], w=w, plane='v', base=d, caps=True, age=age, ash=0)
    g.box(w, a - .30, e + .30, y0 - .18, y0, d, d + .20, 'Stone', faces='flrtb', age=age + .25, ash=0)
    return aus


def kandelaber(g, w, s, d, y0, y1, r, age=.30):
    """Prunksäule der Mittelachse: Trommel mit Relief, Schaftring, Blattkapitell"""
    K = dict(age=age, ash=0.0)
    h = y1 - y0
    g.lathe('Stone', (s, d), [(r * 1.5, y0), (r * 1.5, y0 + .10), (r * 1.25, y0 + .16), (r * 1.38, y0 + .24), (r * 1.18, y0 + .30), (r * 1.18, y0 + h * .30), (r * 1.42, y0 + h * .32), (r * 1.42, y0 + h * .35), (r * 1.05, y0 + h * .37)], 18, w=w, **K)
    x, z = w.xz(s, d)
    wr = Wand(kreis((x, z), r * 1.20, 16), glatt=True)
    relief(g, wr, 0, wr.L, y0 + .32, y0 + h * .29, 'putten', s % 5, d=.01, age=age + .1)
    g.column((s, d), r, y0 + h * .37, y1, w=w, hb=.02, hc=r * 2.6, segs=18, age=age, ash=0)


def balkonkoerper(g, w, ring, y, h, felder, pfeiler, tief=.30, art='ranke', age=.78, kugeln=(), baluster=False):
    """Balkonplatte mit Unterzug und Brüstung; ring = (s, d)-Linie, felder = [(Segment, s0, s1)] in Lauflänge der Linie"""
    K = dict(age=age, ash=0.0)
    g.sweep('Stone', ring, [(-1.6, y - .42), (-.30, y - .42), (-.26, y - .30), (-.10, y - .22), (-.02, y - .10), (.06, y - .04), (.06, y + .06), (-.02, y + .12), (-tief - .4, y + .12)], w=w, **K)
    P = [w.xz(s, d - tief / 2) for s, d in ring]
    q = Wand(P)
    for a, b in felder:
        if baluster:
            g.balustrade(q, a, b, y + .10, h - .10, tief, 0, .30, r=.085, age=age)
            continue
        g.box(q, a, b, y + .10, y + h - .16, -tief / 2, tief / 2, 'Stone', faces='f', **K)
        r = Wand(P[::-1])
        g.rect(r, r.L - b, r.L - a, y + .10, y + h, tief / 2, 'Stone', **K)
        relief(g, q, a + .06, b - .06, y + .20, y + h - .20, art, x=a * 1.3, d=tief / 2 + .015, age=age + .05)
        g.sweep('Stone', [(a, tief / 2), (b, tief / 2)], [(0, y + h - .18), (.05, y + h - .15), (.08, y + h - .06), (.05, y + h), (-tief - .05, y + h)], w=q, **K)
    for s in pfeiler:
        g.pfosten(q, min(max(s, .26), q.L - .26), .52, y + .08, h - .04, tief + .10, 0, age=age)
    for s in kugeln:
        x, z = q.xz(min(max(s, .26), q.L - .26), 0)
        g.fig('vase', x, y + h + .02, z, 0, .95)
    return q


def konsolschale(g, c, r):
    """Fuß der Rundoriels: geschlossene Schale, darauf drei Reihen länglicher Diamantquader mit schmalen Stegen, die mittlere
    um ein halbes Feld versetzt; darüber ein Kranz aus Akanthusblättern (Foto vom Schlossplatz)"""
    K = dict(age=.40, ash=0.0)
    yo, H, R0 = 11.0, 1.66, r - .24
    w0 = lambda th: R0 * math.cos(th) ** .92                    # Halbmesser und Höhe der Schale über dem Winkel
    ho = lambda th: yo - H * math.sin(th)

    def punkt(th, ph, h):
        n = V3(math.cos(th) * math.cos(ph), -math.sin(th), math.cos(th) * math.sin(ph))
        return V3(c[0] + w0(th) * math.cos(ph), ho(th), c[1] + w0(th) * math.sin(ph)) + n * h

    th = np.linspace(0, math.pi / 2, 9 if lmlib.GROB else 17)
    g.lathe('Stone', c, [(max(w0(q), 1e-3), ho(q)) for q in th][::-1], 16 if lmlib.GROB else 40, **K)
    if lmlib.FLACH:
        return
    grad = math.radians
    for k, (t0, t1, n, tief) in enumerate(((2.5, 29, 8, .15), (32, 56, 8, .15), (59, 80, 8, .11))):
        t0, t1 = grad(t0), grad(t1)
        for i in range(n):
            m = 2 * math.pi * (i + (.5 if k % 2 else 0)) / n
            half = math.pi / n * (.80 if k < 2 else .84)
            # Rand steht 5 cm über der Schale, der Grat läuft in der Mitte der Länge nach
            u = np.linspace(-1, 1, 7)
            tm = (t0 + t1) / 2
            rand = .05
            oben = [punkt(t0, m + half * q, rand) for q in u]
            unten = [punkt(t1, m + half * q, rand) for q in u]
            grate = [punkt(tm, m + half * float(np.clip(q, -.52, .52)), tief) for q in u]
            innen = V3(c[0], ho(tm), c[1])

            def flaeche(P):
                P = [p for j, p in enumerate(P) if np.linalg.norm(p - P[j - 1]) > 1e-6]
                if len(P) < 3:
                    return
                q = np.cross(P[1] - P[0], P[2] - P[0])
                l = np.linalg.norm(q)
                if l < 1e-9:
                    return
                q = q / l
                g.poly('Stone', P, n=q if q @ (sum(P) / len(P) - innen) > 0 else -q, **K)

            for j in range(6):
                flaeche([oben[j], oben[j + 1], grate[j + 1], grate[j]])
                flaeche([unten[j], unten[j + 1], grate[j + 1], grate[j]])
                for P, q in ((oben, t0), (unten, t1)):          # Seiten bis unter die Schale, damit nichts lose steht
                    flaeche([P[j], P[j + 1], punkt(q, m + half * u[j + 1], -.04), punkt(q, m + half * u[j], -.04)])
            for q in (-1, 1):
                e = 0 if q < 0 else -1
                flaeche([oben[e], unten[e], grate[e]])
                flaeche([oben[e], unten[e], punkt(t1, m + half * q, -.04), punkt(t0, m + half * q, -.04)])
            # Steg zwischen den Quadern
            if k < 2:
                s = m + math.pi / n
                b = math.pi / n * .10
                P = [punkt(t0, s - b, .055), punkt(t0, s + b, .055), punkt(t1, s + b, .055), punkt(t1, s - b, .055)]
                flaeche(P)
                for a_, b_, q in ((P[0], P[3], -b), (P[1], P[2], b)):
                    flaeche([a_, b_, punkt(t1, s + q, -.04), punkt(t0, s + q, -.04)])
    for i in range(30):
        a = 2 * math.pi * i / 30
        o = (math.cos(a), 0, math.sin(a))
        g.leaf((c[0] + (r - .30) * o[0], 11.02, c[1] + (r - .30) * o[2]), o, (0, 1, 0), .27, .29, .10, 'Stone', 5, 5, True, age=.62, ash=0)


def rundoriel(g, c, r=1.68):
    """Rundoriel der Schlossplatzfront auf diamantiertem Konsolfuß, zwei Fenstergeschosse, Puttenfries, Kupferkuppel"""
    P = kreis(c, r, 40)
    w = Wand(P, glatt=True)
    L, ri = w.L, P[:-1]
    K = dict(age=.42, ash=0.0)
    konsolschale(g, c, r)
    g.sweep('Stone', ri, [(-.36, 11.0), (-.30, 11.2), (-.16, 11.3), (-.16, 11.5), (-.02, 11.62), (.06, 11.75), (.06, 11.85), (0, 11.9)], closed=True, **K)
    g.sweep('Stone', ri, [(0, 13.10), (.08, 13.18), (.10, 13.30), (.24, 13.42), (.24, 13.52), (0, 13.60)], closed=True, age=.66, ash=0)
    g.rect(w, 0, L, 11.85, 13.15, 0, 'Stone', ash=0, age=.45)
    for i in range(10):
        m = L * (i + .5) / 10
        relief(g, w, m - .42, m + .42, 11.98, 13.04, 'kart', i % 5, d=.03, age=.55)
    for k, (y0, y1, ya, yb, ka) in enumerate(((13.55, 17.5, 13.95, 16.95, 15.85), (19.3, 23.0, 19.65, 22.35, 21.35))):
        ops = []
        for i in range(6):
            s = L * (i + .5) / 6
            for u, o_ in ((ya, ka - .08), (ka + .08, yb)):
                o = Op(s, .92, u, o_)
                g.fenster(w, o, .26, cols=2, rows=3 if u == ya else 1, bar=.035, rahmen=.055, holz='FrameBraun', sill=u == ya, age=.35)
            o = Op(s, .92, ya, yb)
            g.sweep('Stone', o.contour(), [(.12, 0), (.12, .05), (.05, .07), (0, .02), (0, 0)], w=w, plane='v', caps=True, age=.35, ash=0)
            g.box(w, o.a, o.b, ka - .08, ka + .08, -.10, .03, 'Stone', faces='ftb', age=.35, ash=0)
            ops.append(o)
            m = L * i / 6
            if k:
                relief(g, w, m - .26, m + .26, y0 + .25, y1 - .35, 'hoch', i % 6, d=.03, age=.62)
            else:
                g.box(w, m - .24, m + .24, y0 + .1, y1 - .1, 0, .08, 'Stone', faces='flr', age=.4, ash=0)
        g.panel(w, 0, L, y0, y1, ops, 0, 'Stone', ash=.6, age=.36)
    g.sweep('Stone', ri, [(0, 17.35), (.06, 17.42), (.06, 17.55), (.20, 17.68), (.20, 17.78), (0, 17.86)], closed=True, age=.62, ash=0)
    relief(g, w, 0, L, 17.86, 18.95, 'putten', 0, d=.03, age=.5)
    g.sweep('Stone', ri, [(0, 18.90), (.10, 18.96), (.12, 19.08), (.30, 19.2), (.30, 19.32), (0, 19.42)], closed=True, age=.74, ash=0)
    # glattes Band mit Ochsenaugen, Pfeifenfries, Kranzgesims
    ops = []
    for i in range(6):
        o = Op(L * (i + .5) / 6, .52, 23.45, 23.97, 'oval')
        g.fenster(w, o, .18, frame=[(.16, 0), (.16, .07), (.08, .10), (0, .03)], cols=1, rows=1, holz='FrameBraun', rahmen=.04, age=.5)
        ops.append(o)
    g.panel(w, 0, L, 23.0, 24.4, ops, 0, 'Stone', ash=.6, age=.42)
    g.sweep('Stone', ri, [(0, 22.90), (.10, 22.96), (.12, 23.06), (.02, 23.12)], closed=True, age=.6, ash=0)
    g.sweep('Stone', ri, [(0, 24.35), (.10, 24.42), (.10, 24.55), (.03, 24.6), (.03, 25.35), (.14, 25.42), (.14, 25.52), (.32, 25.66), (.36, 25.82), (.36, 25.9), (-.2, 25.96)], closed=True, age=.66, ash=0)
    n = 26
    for i in range(n):
        g.scheibe(w, L * (i + .5) / n, 24.98, [(.13, .03), (.10, .09), (0, .10)], 8, 'Stone', sq=(.75, 2.3), age=.7, ash=0)
    G = dict(age=.12, ash=0.0)
    kp = [(r + .28, 25.9), (r + .22, 26.05)] + [((r + .14) * math.cos(a) ** .85, 26.1 + 1.35 * math.sin(a)) for a in np.linspace(.03, 1.12, 9)]
    g.lathe('CopperGreen', c, kp, 28, **G)
    g.lathe('CopperDark', c, [(.92, 27.28), (1.0, 27.36), (1.0, 27.46), (.74, 27.6), (.62, 27.9), (.66, 28.05), (.86, 28.15), (.88, 28.25), (.80, 28.3)], 20, age=.6, ash=0)
    g.lathe('CopperGreen', c, [(.86, 28.28), (.60, 28.5), (.34, 28.8), (.16, 29.3), (.10, 29.7), (.20, 29.85), (.20, 29.98), (.08, 30.1), (.05, 30.9)], 14, **G)
    g.lathe('Gold', c, [(.10 * math.sin(a), 31.0 - .10 * math.cos(a)) for a in np.linspace(0, math.pi, 7)], 8, age=0, ash=0)
    g.poly('Gold', [(c[0] - .30, 31.25, c[1]), (c[0] + .34, 31.25, c[1]), (c[0] + .34, 31.48, c[1]), (c[0] - .2, 31.42, c[1])], n=(0, 0, 1), age=0, ash=0)
    g.poly('Gold', [(c[0] - .30, 31.25, c[1]), (c[0] + .34, 31.25, c[1]), (c[0] + .34, 31.48, c[1]), (c[0] - .2, 31.42, c[1])], n=(0, 0, -1), age=0, ash=0)
    g.tube('Gold', [(c[0], 31.05, c[1]), (c[0], 31.6, c[1])], .02, 5, age=0, ash=0)


def giebelwelle(g, w, x0, x1, y0, h, d0, d1, age=.86):
    """aufrechte Doppelvolute der großen Stufengiebel: S-Schwung mit eingerolltem Kopf und Fuß, Laubwerk im Feld"""
    sg = 1 if x1 > x0 else -1
    b = abs(x1 - x0)
    K = dict(age=age, ash=0.0)
    ro, ru = min(b * .33, h * .20), min(b * .25, h * .15)
    # Außenkante: Bauch unter dem Kopf, Einzug in der Mitte, weit ausschwingender Fuß
    t = np.linspace(0, 1, 18)
    ky = y0 + ru * 1.1 + (h - ro - ru * 1.1) * t
    kx = np.interp(t, [0, .10, .25, .42, .60, .80, 1], [b - ru * .3, b * .86, b * .62, b * .47, b * .44, b * .56, ro * 2.05])
    pts = [(x0, y0), (x0 + sg * (b - ru * .3), y0)] + [(x0 + sg * float(a), float(q)) for a, q in zip(kx, ky)] + [(x0, y0 + h - ro * .5)]
    brett(g, w, pts, d0, d1, **K)
    # Randwulst betont den Schwung
    g.tube('Stone', [raum(w, x0 + sg * float(a), float(q), d1 + .02) for a, q in zip(kx, ky)], .07, 5, **K)
    for cx, cy, r in ((x0 + sg * ro * 1.05, y0 + h - ro, ro), (x0 + sg * (b - ru), y0 + ru, ru)):
        g.scheibe(w, cx, cy, [(r, d0), (r, d1 + .14), (r * .78, d1 + .14), (r * .66, d1 + .05), (r * .45, d1 + .05), (r * .40, d1 + .16), (0, d1 + .20)], 14, **K)
    relief(g, w, min(x0 + sg * .06, x0 + sg * b * .42), max(x0 + sg * .06, x0 + sg * b * .42), y0 + .12, y0 + h - 2 * ro - .02, 'hoch', int(h * 7) % 6, d=d1 + .02, age=age)


def tonne(g, P, Q, t, e0, e1, m0, m1, n=22, mat='Stone', age=.46, offen=None, gurt=True):
    """Gang mit Gewölbe von P nach Q: m = (lichte Weite, Kämpferhöhe, Stich); e = seitlicher Versatz in Richtung t;
    offen = Bereich (f0, f1), in dem die Wand auf der Seite +t bis zum Kämpfer fehlt, weil dort ein Quergang abzweigt"""
    P, Q, t = np.array(P), np.array(Q), np.array(t)
    ach = Q - P
    L = float(np.linalg.norm(ach))
    k = max(2, int(L / 1.6))

    def prof(f, enger=0.0):
        b, y, r = [(1 - f) * a + f * c for a, c in zip(m0, m1)]
        b -= enger * 2
        r -= enger
        th = np.linspace(-math.pi / 2, math.pi / 2, n + 1)
        x = np.concatenate([[-b / 2], b / 2 * np.sin(th), [b / 2]])
        yy = np.concatenate([[-1.5], y + r * np.cos(th), [-1.5]])
        nx = np.concatenate([[1], -np.sin(th) / b, [-1]])
        ny = np.concatenate([[0], -np.cos(th) / max(r, .1) / 2, [0]])
        l = np.hypot(nx, ny)
        return x, yy, nx / l, ny / l

    def ort(f, x, yy):
        c = P + ach * f + t * ((1 - f) * e0 + f * e1)
        return np.stack([c[0] + t[0] * x, yy, c[1] + t[1] * x], -1)
    fs = np.linspace(0, 1, k + 1)
    if offen:
        fs = np.sort(np.concatenate([fs[(fs < offen[0] - .01) | (fs > offen[1] + .01)], offen]))
    V, N, U = [], [], []
    for f in fs:
        x, yy, nx, ny = prof(f)
        V.append(ort(f, x, yy))
        N.append(np.stack([t[0] * nx, ny, t[1] * nx], -1))
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(yy)))])
        U.append(np.stack([np.full(len(x), f * L), s], -1))
    V, N, U = np.array(V), np.array(N), np.array(U)
    if offen:
        i = int(np.argmin(abs(fs - offen[0])))
        g.grid(mat, V[:, :-1], N[:, :-1], U[:, :-1], age=age, ash=1.0)
        for a, b in ((0, i), (i + 1, len(fs) - 1)):
            g.grid(mat, V[a:b + 1, -2:], N[a:b + 1, -2:], U[a:b + 1, -2:], age=age, ash=1.0)
    else:
        g.grid(mat, V, N, U, age=age, ash=1.0)
    if not gurt:
        return
    # Gurtbögen
    m = max(2, int(L / 6.0))
    for i in range(m + 1):
        f0 = min(max((i / m) - .30 / L, 0), 1 - .6 / L)
        f1 = f0 + .6 / L
        V, N, U = [], [], []
        for f in (f0, f1):
            x, yy, nx, ny = prof(f, .22)
            V.append(ort(f, x, yy))
            N.append(np.stack([t[0] * nx, ny, t[1] * nx], -1))
            U.append(np.stack([np.full(len(x), f * L), yy], -1))
        g.grid(mat, np.array(V), np.array(N), np.array(U), age=age - .1, ash=0)
        for j, f in enumerate((f0, f1)):
            a, b_ = prof(f), prof(f, .22)
            q = np.stack([ort(f, a[0], a[1]), ort(f, b_[0], b_[1])], 1)
            na = -ach / L if j == 0 else ach / L
            NN = np.broadcast_to(np.array([na[0], 0, na[1]]), q.shape)
            g.grid(mat, q, NN, q[..., :2] * 1.0, age=age - .05, ash=0)


TOR_K = 1.80                                                 # Kämpferhöhe der Nebendurchgänge zum Stallhof


def fassade(g, w, s0, s1, achsen, stock, age=.38, mat='Stone', eck=(), sockel=True, traufe=TR, tor=None, gesims=True):
    """ruhige Quader- oder Putzwand der Nebenseiten; stock = (y0, y1, Fenster unten, Fenster oben, 'g' Verdachung, 'v' vergittert, '');
    tor = (s, Breite) eines rundbogigen Durchgangs im Erdgeschoss"""
    for y0, y1, ya, yb, art in stock:
        ops = []
        if tor and y0 < 0:
            o = Op(tor[0], tor[1], y0, TOR_K, 'arch', n=14)
            g.sweep('Stone', o.contour(), [(.28, 0), (.28, .07), (.20, .12), (.04, .10), (0, .04), (0, -.3)], w=w, plane='v', age=age, ash=0)
            ops.append(o)
        for s, typ in achsen:
            if tor and y0 < 0 and abs(s - tor[0]) < tor[1] / 2 + 1.2:
                continue
            for o in fensterpaar(g, w, s, typ, 1.1, ya, yb, .34):
                fenster_stein(g, w, o, rows=4 if yb - ya > 2 else 2, age=age, rahmen=KR)
                if art == 'v':
                    gitter(g, w, o, d=.0)
                ops.append(o)
            b = 2.9 if typ == 'p' else 1.5
            if art == 'g':
                haube(g, w, s, yb + .32, b + .3, 'gerade', 0, .20, .30, age=age + .3)
            elif art == 'd':
                haube(g, w, s, yb + .34, b + .5, 'drei', .62, .20, .32, age=age + .3)
                haube(g, w, s, yb + .34, b + .5, 'gerade', 0, .14, .30, age=age + .3)
        g.panel(w, s0, s1, y0, y1, ops, 0, mat, ash=1.0 if mat == 'Stone' else 0, age=age)
    if sockel:
        for a, b in ((s0, s1),) if not tor else ((s0, tor[0] - tor[1] / 2 - .28), (tor[0] + tor[1] / 2 + .28, s1)):
            if b > a:
                zug(g, w, a, b, SOCKEL, age=age + .3)
    if not gesims:
        return
    zug(g, w, s0, s1, [(0, traufe - 1.3), (.06, traufe - 1.25), (.06, traufe - 1.1), (.12, traufe - .8), (.30, traufe - .6), (.52, traufe - .42), (.56, traufe - .2), (.56, traufe - .1), (-.2, traufe)], age=age + .32)
    for s, d in eck:
        eckquader(g, w, s, .5, traufe - 1.4, d, age=age + .1)


GESIMSE = ((6.0, .20), (13.35, .16), (18.9, .30))            # durchlaufende Gurte am ganzen Georgenbau


def gurte(g, w, s0, s1, age=.62, ab=0):
    for y, a in GESIMSE[ab:]:
        zug(g, w, s0, s1, [(0, y - .28), (.05, y - .22), (.05, y - .06), (a * .8, y + .06), (a, y + .16), (a, y + .26), (0, y + .36)], age=age)


# ---------- Schlossplatz
def nordfront(g):
    w = Wand([B, A])
    L, c = w.L, w.L / 2
    dn = dict(age=.86, ash=0.0)
    he = dict(age=.32, ash=0.0)
    # ----- Erdgeschoss mit drei Durchgängen
    ha = Op(c, 6.3, -1.4, 1.60, 'arch', n=26)
    se = [Op(c + q * 7.3, 2.46, -1.4, 2.72, 'arch', n=16) for q in (-1, 1)]
    g.panel(w, 0, L, -1.4, 6.0, [ha] + se, 0, 'Stone', ash=1, age=.33)
    for o in se:
        g.fenster(w, o, .9, frame=[(.62, 0), (.62, .10), (.56, .16), (.10, .16), (.04, .10), (0, .02)], glas=None, sill=False, **he)
        bogenrelief(g, w, o, o.w / 2 + .10, o.w / 2 + .56, .165, x=o.c, age=.5)
        for q in (o.a - .33, o.b + .33):
            g.box(w, q - .36, q + .36, -1.4, 1.25, 0, .42, 'Stone', faces='flrt', c=.03, age=.75, ash=0)
            g.box(w, q - .30, q + .30, 1.25, 2.45, 0, .22, 'Stone', faces='flr', **he)
            relief(g, w, q - .20, q + .20, 1.35, 2.35, 'hoch', int(q) % 6, d=.23, age=.5)
            g.sweep('Stone', [(q - .30, 0), (q - .30, .22), (q + .30, .22), (q + .30, 0)], [(0, 2.40), (.04, 2.46), (.10, 2.58), (.14, 2.66), (.14, 2.74), (0, 2.78)], w=w, age=.55, ash=0)
        x, z = w.xz(o.c, .30)
        g.fig('maske', x, o.top + .02, z, w.yaw(o.c), .72)
    # Hauptbogen: glatte Kehle, Kerbenkranz, Schlussstein mit behelmter Büste
    g.fenster(w, ha, .9, frame=[(1.02, 0), (1.02, .12), (.96, .18), (.74, .18), (.70, .06), (.52, .04), (.30, .20), (.10, .24), (0, .06)], glas=None, sill=False, **he)
    r = ha.w / 2 + .85
    for i in range(46):
        a = math.pi * (i + .5) / 46
        g.scheibe(w, c - r * math.cos(a), 1.60 + r * math.sin(a), [(.085, .18), (.06, .26), (0, .27)], 6, age=.45, ash=0)
    relief(g, w, c - 1.35, c + 1.35, 4.55, 6.2, 'kart', 4, d=.34, age=.40)
    g.box(w, c - 1.0, c + 1.0, 4.95, 6.0, 0, .33, 'Stone', faces='flrtb', **he)
    x, z = w.xz(c, .62)
    g.fig('bueste', x, 4.70, z, w.yaw(c), 1.35)
    # Sockelbänke, Krieger auf hohen Blöcken
    x0 = 0.0
    for a, b in sorted((o.a - .7, o.b + .7) if o is not ha else (ha.a - .0, ha.b + .0) for o in [ha] + se):
        if a - x0 > .1:
            zug(g, w, x0, a, SOCKEL, age=.78)
        x0 = b
    zug(g, w, x0, L, SOCKEL, age=.78)
    for q, nm in ((-1, 'recke_l'), (1, 'recke_r')):
        s = c + q * 4.05
        g.box(w, s - .80, s + .80, -1.4, .95, 0, 1.42, 'Stone', faces='flrt', c=.05, age=.80, ash=0)
        g.sweep('Stone', [(s - .80, 0), (s - .80, 1.42), (s + .80, 1.42), (s + .80, 0)], [(0, .85), (.05, .90), (.08, 1.02), (.04, 1.12), (-.06, 1.18), (-.3, 1.2)], w=w, age=.8, ash=0)
        g.poly('Stone', [raum(w, s - .7, 1.19, 0), raum(w, s + .7, 1.19, 0), raum(w, s + .7, 1.19, 1.3), raum(w, s - .7, 1.19, 1.3)], n=(0, 1, 0), age=.8, ash=0)
        g.box(w, s - .55, s + .55, 1.2, 5.9, 0, .42, 'Stone', faces='flr', age=.5, ash=0)
        x, z = w.xz(s, .82)
        g.fig(nm, x, 1.18, z, w.yaw(s), 4.45)
        # Balkonkonsole, die auf Nacken und Helm des Kriegers liegt
        g.sweep('Stone', [(s - .46, 0), (s - .46, 1.02), (s + .46, 1.02), (s + .46, 0)], [(-.5, 5.58), (0, 5.60), (0, 5.74), (.05, 5.78), (.09, 5.86), (.18, 5.94), (.20, 6.02), (-.9, 6.04)], w=w, smooth=False, age=.62, ash=0)
    # Fries mit Konsolköpfen unter dem Balkon
    zug(g, w, .3, L - .3, [(0, 5.05), (.06, 5.10), (.10, 5.22), (.04, 5.28)], age=.45)
    relief(g, w, .4, c - 5.2, 5.30, 5.86, 'ranke', 0, d=.05, age=.45)
    relief(g, w, c + 5.2, L - .4, 5.30, 5.86, 'ranke', 3, d=.05, age=.45)
    for q in (.8, c - 9.0, c - 5.6, c + 5.6, c + 9.0, L - .8):
        konsole(g, w, q, 4.75, 5.98, .55, .85, age=.5)
        relief(g, w, q - .24, q + .24, 4.2, 5.0, 'kart', 4, d=.08, age=.5)
    # Balkon
    t = 1.25
    ring = [(.55, 0), (.55, t), (c - 4.9, t), (c - 4.9, t + .42), (c - 3.2, t + .42), (c - 3.2, t + .12), (c + 3.2, t + .12), (c + 3.2, t + .42), (c + 4.9, t + .42), (c + 4.9, t), (L - .55, t), (L - .55, 0)]
    l = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ring[:-1], ring[1:])])])
    # (die Brüstungslinie liegt etwas innen, ihre Länge weicht nur um Zentimeter ab)
    f = lambda i, a, b: (l[i] + a, l[i + 1] - b)
    M = (l[5] + l[6]) / 2
    felder = [f(0, .2, .3)] + [(l[1] + .3 + (l[2] - l[1] - .5) * i / 3 + .14, l[1] + .3 + (l[2] - l[1] - .5) * (i + 1) / 3 - .14) for i in range(3)] + [f(3, .42, .42)] + [(l[5] + .1, M - 1.55), (M - 1.05, M + 1.05), (M + 1.55, l[6] - .1)] + [f(7, .42, .42)] + \
             [(l[9] + .2 + (l[10] - l[9] - .5) * i / 3 + .14, l[9] + .2 + (l[10] - l[9] - .5) * (i + 1) / 3 - .14) for i in range(3)] + [f(10, .3, .2)]
    pf = [l[1]] + [l[1] + .3 + (l[2] - l[1] - .5) * i / 3 for i in (1, 2)] + [l[3] + .15, l[4] - .15, M - 1.3, M + 1.3, l[7] + .15, l[8] - .15] + [l[9] + .2 + (l[10] - l[9] - .5) * i / 3 for i in (1, 2)] + [l[10]]
    q = balkonkoerper(g, w, ring, 6.35, 1.18, felder, pf, kugeln=(l[1], l[10]))
    tafel(g, q, M - 1.0, M + 1.0, 6.68, 7.22, 7, d=.19)
    # ----- erstes Obergeschoss, Bandzone, zweites Obergeschoss
    o1, o2 = [], []
    for q in (-7.23, 7.23):
        o1 += kreuzfenster(g, w, c + q, 1.15, 6.5, 11.25, 10.08, age=.30)
        o2 += kreuzfenster(g, w, c + q, 1.15, 13.62, 16.66, 15.70, age=.34)
        haube(g, w, c + q, 11.62, 3.7, 'gerade', 0, .20, .30, age=.5)
        for i in (-1, 1):
            relief(g, w, c + q + i * .72 - .5, c + q + i * .72 + .5, 11.95, 13.1, 'kart', (0, 3)[i > 0], d=.05, age=.62)
            relief(g, w, c + q + i * 1.62 - .18, c + q + i * 1.62 + .18, 12.0, 13.05, 'hoch', 2, d=.05, age=.5)
        relief(g, w, c + q - .2, c + q + .2, 12.0, 13.05, 'hoch', 4, d=.05, age=.5)
        haube(g, w, c + q, 16.95, 3.5, 'gerade', 0, .22, .36, age=.6)
        relief(g, w, c + q - 1.6, c + q + 1.6, 17.2, 17.75, 'ranke', 1, d=.20, age=.75)
        x, z = w.xz(c + q, .16)
        g.fig('kartusche', x, 17.15, z, w.yaw(c + q), 1.25)
        for i in (-1, 1):
            g.scheibe(w, c + q + i * 1.35, 17.4, [(.24, 0), (.24, .22), (.15, .24), (.10, .14), (0, .22)], 10, age=.8, ash=0)
    # hinter der Mittelarchitektur bleibt die Wand offen, sonst verdeckt sie deren Fenster
    o1.append(Op(c, 8.1, 6.3, 13.3))
    o2.append(Op(c, 8.1, 13.4, 17.5))
    g.panel(w, 0, L, 6.0, 13.35, o1, 0, 'Stone', ash=1, age=.26)
    g.panel(w, 0, L, 13.35, 18.9, o2, 0, 'Stone', ash=1, age=.28)
    for a, b in ((0, c - 4.3), (c + 4.3, L)):
        gurte(g, w, a, b, .55)
    zug(g, w, 0, c - 4.3, [(0, 11.72), (.05, 11.76), (.10, 11.86), (0, 11.92)], age=.5)
    zug(g, w, c + 4.3, L, [(0, 11.72), (.05, 11.76), (.10, 11.86), (0, 11.92)], age=.5)
    mittelbau(g, w, c)
    zug(g, w, c - 4.3, c + 4.3, [(0, 18.62), (.05, 18.68), (.05, 18.84), (.24, 18.96), (.30, 19.06), (.30, 19.16), (0, 19.26)], age=.55)
    # ----- drittes Obergeschoss: dreiteilige Fenster zwischen Ornamentpfeilern
    o3 = []
    for q in (-7.13, 7.13):
        for i in (-1, 0, 1):
            o3 += kreuzfenster(g, w, c + q + i * 1.79, .90 if i else 1.24, 19.71, 22.36, 21.40, n=1, age=.34)
        for i in (-1.5, -.5, .5) if q < 0 else (-.5, .5, 1.5):      # zur Mitte hin fehlt der äußere Ornamentpfeiler
            m = c + q + i * (1.79 if abs(i) > 1 else 1.90)
            relief(g, w, m - .20, m + .20, 19.76, 22.36, 'hoch', int(i + 3) % 6, d=.13, age=.62)
        haube(g, w, c + q, 22.52, 6.3, 'gerade', 0, .24, .34, age=.66)
    g.panel(w, 0, L, 18.9, TR - .2, o3, 0, 'Stone', ash=1, age=.36)
    for q in (-7.2, 7.2):
        x, z = w.xz(c + q, .06)
        g.fig('maske', x, 23.25, z, w.yaw(c + q), .75)
    vor = [(c, 5.4, .30)]
    zug(g, w, 0, L, [(0, 23.3), (.05, 23.34), (.05, 23.46), (0, 23.5)], age=.5)
    zug(g, w, 0, L, [(0, 24.0), (.08, 24.06), (.08, 24.2), (.30, 24.34), (.42, 24.48), (.42, 24.60), (0, 24.7)], vor=vor, age=.74)
    zug(g, w, 0, L, [(0, 25.05), (.10, 25.12), (.24, 25.24), (.26, 25.40), (-.9, 25.46)], vor=vor, age=.80)
    stufengiebel(g, w, c)
    for q, cc in ((0, (76.15, -63.55)), (1, (53.75, -70.45))):
        rundoriel(g, cc)
    return w


def mittelbau(g, w, c):
    """dreiachsige Prunkarchitektur der Mitte: Kandelabersäulen, Relieffries, Hermen, überdachter Aufsatz"""
    K = dict(age=.36, ash=0.0)
    d = .34
    a, b = c - 4.25, c + 4.25
    f = Wand([w.xz(a, d), w.xz(b, d)])
    m = 4.25
    achs = ((m - 2.58, 1.12), (m, 1.78), (m + 2.58, 1.12))
    u, o = [], []
    for s, bb in achs:
        u += kreuzfenster(g, f, s, bb, 6.5, 11.36, 10.23, n=1, age=.30)
    for i, (s, bb) in enumerate(achs):
        if i == 1:
            q = Op(s, bb, 16.22, 16.90, 'seg', rise=.46, n=14)
            g.box(f, s - bb / 2, s + bb / 2, 15.99, 16.22, -.12, .05, 'Stone', faces='ftb', age=.32, ash=0)
            g.fenster(f, Op(s, bb, 13.7, 15.99), .38, cols=3, rows=3, bar=.04, rahmen=.065, holz='FrameBraun', age=.32)
            g.fenster(f, q, .38, cols=4, rows=2, bar=.04, rahmen=.065, holz='FrameBraun', age=.32)
            g.sweep('Stone', Op(s, bb, 13.7, 16.90, 'seg', rise=.46, n=14).contour(), [(.30, 0), (.30, .10), (.24, .14), (.08, .12), (.02, .04), (0, 0)], w=f, plane='v', caps=True, **K)
            o += [Op(s, bb, 13.7, 16.90, 'seg', rise=.46, n=14)]
        else:
            o += kreuzfenster(g, f, s, bb, 13.7, 16.80, 15.84, n=1, age=.32)
    g.panel(f, 0, f.L, 6.0, 11.75, u, 0, 'Stone', ash=.3, age=.30)
    g.panel(f, 0, f.L, 11.75, 13.5, (), 0, 'Stone', ash=0, age=.36)
    g.panel(f, 0, f.L, 13.5, 17.6, o, 0, 'Stone', ash=.3, age=.32)
    for s in (a, b):
        q = Wand([w.xz(s, 0), w.xz(s, d)] if s == a else [w.xz(s, d), w.xz(s, 0)])
        g.rect(q, 0, q.L, 6.0, 17.6, 0, 'Stone', ash=0, age=.4)
    sae = (m - 3.75, m - 1.43, m + 1.43, m + 3.75)
    vor = [(s, .95, .52) for s in sae]
    for s in sae:
        g.box(f, s - .42, s + .42, 6.3, 7.55, 0, .86, 'Stone', faces='flrt', age=.55, ash=0)
        kandelaber(g, f, s, .44, 7.55, 11.55, .27, .30)
    zug(g, f, 0, f.L, [(0, 11.50), (.05, 11.55), (.05, 11.68), (.18, 11.82), (.22, 11.94), (.0, 12.0)], vor=vor, age=.46)
    zug(g, f, 0, f.L, [(0, 11.98), (0, 13.12), (.06, 13.18), (.10, 13.28), (.24, 13.38), (.26, 13.52), (0, 13.6)], vor=vor, age=.52)
    for i, s in enumerate((m - 2.58, m, m + 2.58)):
        bb = .72 if i != 1 else .92
        relief(g, f, s - bb, s + bb, 12.12, 13.08, 'putten', i * 2.3, d=.03, age=.42)
    for s in sae:
        relief(g, f, s - .30, s + .30, 12.12, 13.08, 'kart', 4, d=.54, age=.5)
    # zweites Geschoss: außen Reliefpfeiler, innen Hermen
    for i, s in enumerate(sae):
        g.box(f, s - .36, s + .36, 13.55, 14.0, 0, .62, 'Stone', faces='flrt', **K)
        if i in (0, 3):
            g.box(f, s - .30, s + .30, 14.0, 16.55, 0, .46, 'Stone', faces='flr', age=.55, ash=0)
            relief(g, f, s - .27, s + .27, 14.05, 16.47, 'hoch', i, d=.475, age=.66)
            g.capital(f, s, 16.50, .62, .60, .46, 'Stone', age=.66)
        else:
            # kannelierter Block, darauf die Herme mit eigenem Kapitell, darüber das Pfeilerstück unter dem Gesims
            g.sweep('Stone', [(s - .25, 0), (s - .25, .44), (s + .25, .44), (s + .25, 0)], [(.05, 14.0), (.05, 14.05), (0, 14.09), (-.02, 14.20), (.01, 14.33), (.05, 14.38), (.05, 14.42), (-.3, 14.43)], w=f, age=.62, ash=0)
            for j in range(6):
                u = s - .19 + .076 * j
                g.box(f, u - .024, u + .024, 14.10, 14.34, .40, .462, 'Stone', faces='flrtb', c=.012, age=.5, ash=0)
            g.box(f, s - .24, s + .24, 14.42, 16.74, 0, .12, 'Stone', faces='flr', **K)
            x, z = f.xz(s, .30)
            g.fig('hermine_a' if i == 1 else 'hermine_b', x, 14.42, z, f.yaw(s), 2.32)
            g.box(f, s - .30, s + .30, 16.72, 17.12, 0, .46, 'Stone', faces='flrb', **K)
    zug(g, f, 0, m - 1.9, [(0, 17.10), (.05, 17.14), (.05, 17.24), (.20, 17.33), (.36, 17.39), (.40, 17.50), (-.5, 17.58)], vor=[(sae[0], .95, .52)], age=.78)
    zug(g, f, m + 1.9, f.L, [(0, 17.10), (.05, 17.14), (.05, 17.24), (.20, 17.33), (.36, 17.39), (.40, 17.50), (-.5, 17.58)], vor=[(sae[3], .95, .52)], age=.78)
    for s in (sae[0], sae[3]):
        x, z = f.xz(s, .36)
        g.fig('vase', x, 17.56, z, 0, .74)
    for s, nm in ((m - 2.55, 'sitz_r'), (m + 2.55, 'sitz_l')):
        x, z = f.xz(s, .10)
        g.fig(nm, x, 17.54, z, f.yaw(s), 1.36)
        # geschweiftes Bleidach hinter den Sitzfiguren
        q = 1 if s > m else -1
        pr = [(m + q * a_, h_) for a_, h_ in ((1.55, 18.98), (2.62, 18.96), (2.78, 18.70), (2.95, 18.38), (3.16, 18.10), (3.42, 17.86), (3.70, 17.68), (3.95, 17.58))]
        V = np.array([[raum(f, x_, y_, dd) for dd in (-.34, .20)] for x_, y_ in pr])
        N = np.zeros(V.shape)
        N[..., 1] = 1
        g.grid('RoofMetal', V, N, np.zeros(V.shape[:2] + (2,)), age=.4, ash=0)
        xs, ys = (np.array(v_) for v_ in zip(*sorted(pr)))
        g.between(f, xs, np.full(len(xs), 17.52), ys, .20, 'RoofMetal', age=.45, ash=0)
    # Aufsatz mit Kranz-Medaillon, Rustikapfeilern und Bleidach
    e = Wand([f.xz(m - 1.62, .46), f.xz(m + 1.62, .46)])
    for s in (0, e.L):
        q = Wand([e.xz(s, -.85), e.xz(s, 0)] if s == 0 else [e.xz(s, 0), e.xz(s, -.85)])
        g.rect(q, 0, q.L, 17.5, 19.05, 0, 'Stone', ash=0, age=.5)
    g.panel(e, 0, e.L, 17.58, 19.05, (), 0, 'Stone', ash=0, age=.42)
    g.poly('Stone', [raum(e, 0, 17.58, 0), raum(e, e.L, 17.58, 0), raum(e, e.L, 17.58, -.46), raum(e, 0, 17.58, -.46)], n=(0, -1, 0), age=.5, ash=0)
    for s in (.36, e.L - .36):
        for i in range(4):
            y = 17.66 + i * .31
            t = [raum(e, s - .30, y, .06), raum(e, s + .30, y, .06), raum(e, s + .30, y + .28, .06), raum(e, s - .30, y + .28, .06)]
            sp = raum(e, s, y + .14, .19)
            for j in range(4):
                A_, B_ = np.array(t[j]), np.array(t[(j + 1) % 4])
                n = np.cross(B_ - A_, np.array(sp) - A_)
                nn = np.array([e.n[0][0], 0, e.n[0][1]])
                n = n if n @ nn > 0 else -n
                g.poly('Stone', [t[j], t[(j + 1) % 4], sp], n=n / np.linalg.norm(n), age=.42, ash=0)
    x, z = e.xz(e.L / 2, .05)
    g.scheibe(e, e.L / 2, 18.20, [(.48, 0), (.48, .15), (.40, .20), (.32, .13), (.27, .05), (0, .09)], 22, age=.35, ash=0)
    relief(g, e, .70, e.L - .70, 17.66, 18.80, 'kart', 0, d=.02, age=.5)
    rr = [(0, -.8), (0, 0), (e.L, 0), (e.L, -.8)]
    g.sweep('Stone', rr, [(0, 18.88), (.05, 18.92), (.08, 19.04), (.18, 19.12), (.32, 19.18), (.35, 19.28), (.35, 19.36), (-.6, 19.42)], w=e, age=.8, ash=0)
    lo = [(-.30, -.8), (-.30, .30), (e.L + .30, .30), (e.L + .30, -.8)]
    pr = [(0, 19.38), (-.10, 19.50), (-.40, 19.82), (-.64, 20.38), (-.78, 20.95), (-.84, 21.32)]
    g.sweep('RoofMetal', lo, pr, w=e, age=.35, ash=0)
    g.poly('RoofMetal', [raum(e, .54, 21.31, -.8), raum(e, e.L - .54, 21.31, -.8), raum(e, e.L - .54, 21.31, -.54), raum(e, .54, 21.31, -.54)], n=(0, 1, 0), age=.35, ash=0)
    for i in range(1, 9):
        s = e.L * i / 9
        rohr = [raum(e, a_ + (e.L - 2 * a_) * i / 9, h_, d_) for a_, h_, d_ in ((-.30, 19.42, .28), (.10, 19.85, -.09), (.34, 20.40, -.33), (.48, 20.96, -.47), (.54, 21.32, -.54))]
        g.tube('RoofMetal', rohr, .025, 4, age=.4, ash=0)
    for s in (.60, e.L - .60):
        x, z = e.xz(s, -.62)
        g.lathe('Gold', (x, z), [(.05, 21.3), (.05, 21.62), (.13, 21.72), (.15, 21.85), (.06, 21.97), (.03, 22.17), (.0, 22.4)], 8, age=0, ash=0)


def stufengiebel(g, w, c):
    """vierstufiger Giebel mit dem Reiterrelief"""
    d0 = -.62
    y = 25.42
    stufen = ((7.2, 29.0), (5.0, 32.1), (3.2, 35.4), (1.95, 37.8))
    for i, (h, yo) in enumerate(stufen):
        a, e = c - h, c + h
        ag = (.38, .46, .56, .62)[i]
        ops = []
        if i == 0:
            for q in (-4.7, 4.7):
                o = Op(c + q, .72, 25.95, 27.55)
                g.fenster(w, o, .3, frame=KR, cols=2, rows=3, bar=.035, rahmen=.05, holz='FrameBraun', age=.45)
                ops.append(o)
                g.box(w, o.a - .3, o.b + .3, o.y1 + .22, o.y1 + .36, 0, .16, 'Stone', faces='flrtb', age=.6, ash=0)
            ops.append(Op(c, 3.7, 25.5, 28.0, 'seg', rise=.95, n=20))
        if i == 2:
            o = Op(c, .92, 33.18, 34.10, 'oval')
            g.fenster(w, o, .3, frame=[(.18, 0), (.18, .14), (.08, .16), (0, .04)], cols=2, rows=2, bar=.04, rahmen=.05, holz='FrameBraun', age=.6)
            ops.append(o)
        g.panel(w, a, e, y, yo, ops, 0, 'Stone', ash=1, age=ag)
        if i == 2:
            for k in range(12):
                t = 2 * math.pi * k / 12
                g.scheibe(w, c + .82 * math.cos(t), 33.64 + .82 * math.sin(t), [(.24, 0), (.24, .12), (.12, .20), (0, .22)], 8, age=.84, ash=0)
        # Eckvorlagen
        br = .62 - .08 * i
        for q in (a + br / 2, e - br / 2):
            g.box(w, q - br / 2, q + br / 2, y, yo, 0, .14, 'Stone', faces='flr', c=.02, age=ag + .15, ash=0)
            g.box(w, q - br / 2 - .04, q + br / 2 + .04, y, y + .32, 0, .20, 'Stone', faces='flrt', age=ag + .2, ash=0)
        flanken(g, w, a, e, y, yo, d0, 0, age=ag + .15)
        wi = Wand([w.xz(e, d0), w.xz(a, d0)])
        # unten für die Nische des Reiters ausgespart, sonst steht die Rückwand quer in ihr
        g.panel(wi, 0, wi.L, y, yo, [Op(e - c, 3.8, y + .02, 28.0, 'seg', rise=.95)] if i == 0 else [], 0, 'Stone', ash=1, age=.6)
        # Gesims: über der ersten Stufe durchlaufend, darüber nur an den Seiten mit Konsolköpfen
        pr = [(0, yo - .62), (.05, yo - .56), (.05, yo - .42), (.02, yo - .38), (.02, yo - .16), (.14, yo - .06), (.30, yo + .06), (.34, yo + .20), (.34, yo + .28), (-.4, yo + .34)]
        nh = stufen[i + 1][0] if i < 3 else 0
        if i in (0, 3):
            teile = [(a - .02, c - 2.35), (c + 2.35, e + .02)] if i == 0 else [(a, e)]
        else:
            teile = [(a, a + (2.3, 1.9)[i - 1]), (e - (2.3, 1.9)[i - 1], e)]
        for p, q in teile:
            li, re = p < c - h + .1, q > c + h - .1
            rg = ([(p, d0)] if li else [(p, 0)]) + ([(p, .02)] if li else []) + [(q, .02)] + ([(q, d0)] if re else [(q, 0)])
            g.sweep('Stone', rg, pr, w=w, caps=True, age=.86, ash=0)
            if i in (1, 2):
                m = q - .35 if li else p + .35
                x, z = w.xz(m, .05)
                g.fig('maske', x, yo - 1.1, z, w.yaw(m), .55)
        g.poly('Stone', [raum(w, a, yo + .32, d0), raum(w, e, yo + .32, d0), raum(w, e, yo + .32, .2), raum(w, a, yo + .32, .2)], n=(0, 1, 0), age=.86, ash=0) if i in (0, 3) else [
            g.poly('Stone', [raum(w, p, yo + .32, d0), raum(w, q, yo + .32, d0), raum(w, q, yo + .32, .2), raum(w, p, yo + .32, .2)], n=(0, 1, 0), age=.86, ash=0) for p, q in teile]
        # Voluten auf der Stufe
        yb = yo + .33
        if i < 3:
            no = stufen[i + 1][1]
            for q in (-1, 1):
                x1 = c + q * (h - (.62 if i == 0 else .05))
                giebelwelle(g, w, c + q * nh, x1, yb, min(2.7, (no - yb) * .92), d0 * .8, -.06)
        if i == 0:
            for q, nm in ((-1, 'krieger_l'), (1, 'krieger_r')):
                x, z = w.xz(c + q * (h - .42), -.12)
                g.fig(nm, x, yb, z, w.yaw(c), 2.65)
                xx, zz = w.xz(c + q * (h - .42 + .62), .17)
                g.tube('CopperGreen', [(xx, yb, zz), (xx, yb + 3.5, zz)], .025, 5, age=.1, ash=0)
                k = Wand([w.xz(c + q * (h + .20) - .3, .17), w.xz(c + q * (h + .20) + .3, .17)])
                brett(g, k, [(.27, yb + 2.75), (.33, yb + 2.75), (.52, yb + 3.0), (.36, yb + 3.2), (.30, yb + 3.8), (.24, yb + 3.2), (.14, yb + 3.05)], -.015, .015, 'CopperGreen', age=.1)
        y = yo
    # Wellen am Fuß neben der untersten Stufe
    for q in (-1, 1):
        giebelwelle(g, w, c + q * 7.2, c + q * 9.5, 25.44, 2.7, d0 * .8, -.06)
    # Krone: Postament mit Volutenlaub und Figur
    x, z = w.xz(c, -.25)
    yk = 38.12
    x_, z_ = w.xz(c, .06)
    g.fig('maske', x_, 36.55, z_, w.yaw(c), 1.0)
    g.sweep('Stone', vierkant(x, z, .46, 0), [(.08, yk), (.08, yk + .25), (0, yk + .32), (0, yk + 1.75), (.10, yk + 1.85), (.16, yk + 2.0), (.16, yk + 2.1), (-.3, yk + 2.14)], closed=True, smooth=False, age=.88, ash=0)
    for q in (-1, 1):
        giebelwelle(g, w, c + q * .42, c + q * 1.8, yk, 1.75, d0 * .8, -.08)
    g.fig('heil_b', x, yk + 2.12, z, w.yaw(c), 2.0)
    reiter(g, w, c)


def reiter(g, w, c):
    """Reiterrelief Herzog Georgs in der Stichbogennische zwischen Säulen, darunter Kartusche mit G und Fächermaske"""
    K = dict(age=.36, ash=0.0)
    yb = 25.5
    o = Op(c, 3.7, yb, 28.0, 'seg', rise=.95, n=20)
    t = 1.15
    g.sweep('Stone', o.contour(), [(.30, 0), (.30, .16), (.22, .24), (.06, .22), (0, .10), (0, -t)], w=w, plane='v', caps=True, **K)
    s = o.ss()
    g.between(w, s, o.lo(s), o.hi(s), -t, 'Stone', ash=0, age=.40)
    g.poly('Stone', [raum(w, o.a, yb, -t), raum(w, o.b, yb, -t), raum(w, o.b, yb, .95), raum(w, o.a, yb, .95)], n=(0, 1, 0), age=.6, ash=0)
    # Blick des Pferdes nach links, die linke Seite zum Platz
    yw = w.yaw(c)
    x, z = w.xz(c + .05, .02)
    g.fig('georg', x, yb, z, yw + math.pi / 2, .80)
    # Konsolfuß und Postament
    p = 2.32
    g.sweep('Stone', [(c - p - .42, 0), (c - p - .42, .95), (c + p + .42, .95), (c + p + .42, 0)], [(-.5, 24.36), (-.2, 24.40), (-.06, 24.52), (.02, 24.62), (.02, 24.74), (-.06, 24.8), (-.06, 25.22), (.0, 25.28), (.10, 25.40), (.10, 25.5), (-1.0, 25.52)], w=w, age=.62, ash=0)
    g.poly('Stone', [raum(w, c - p - .3, 24.37, 0), raum(w, c + p + .3, 24.37, 0), raum(w, c + p + .3, 24.37, .5), raum(w, c - p - .3, 24.37, .5)], n=(0, -1, 0), age=.7, ash=0)
    for q in (-p, p):
        konsole(g, w, c + q, 23.05, 24.42, .62, .82, age=.5)
        relief(g, w, c + q - .32, c + q + .32, 22.75, 23.75, 'kart', 4, d=.12, age=.5)
        g.box(w, c + q - .44, c + q + .44, 25.5, 25.56, 0, 1.0, 'Stone', faces='flrt', age=.6, ash=0)
        kandelaber(g, w, c + q, .52, 25.55, 28.0, .23, .42)
        g.sweep('Stone', [(c + q - .40, 0), (c + q - .40, .88), (c + q + .40, .88), (c + q + .40, 0)], [(0, 28.0), (0, 28.55), (.06, 28.62), (.12, 28.76), (.26, 28.9), (.28, 29.06), (-.42, 29.12)], w=w, age=.70, ash=0)
        x, z = w.xz(c + q, .46)
        obelisk(g, x, 29.1, z, 1.25, .17, 0, age=.86)
    # Rahmen über der Nische
    ar = Wand([w.xz(c - 1.95, .30), w.xz(c + 1.95, .30)])
    q = Op(1.95, 3.7, 27.0, 28.0, 'seg', rise=.95, n=20)
    g.panel(ar, 0, ar.L, 28.0, 30.0, [Op(1.95, 3.7, 27.9, 28.0, 'seg', rise=.95, n=20)], 0, 'Stone', ash=0, age=.36)
    for s_ in (0, ar.L):
        k = Wand([ar.xz(s_, -.3), ar.xz(s_, 0)] if s_ == 0 else [ar.xz(s_, 0), ar.xz(s_, -.3)])
        g.rect(k, 0, k.L, 28.0, 30.0, 0, 'Stone', ash=0, age=.5)
    tafel(g, ar, ar.L / 2 - 1.3, ar.L / 2 + 1.3, 29.24, 29.72, 8, d=.03)
    g.sweep('Stone', [(-.1, -.3), (-.1, 0), (ar.L + .1, 0), (ar.L + .1, -.3)], [(0, 29.85), (.06, 29.9), (.10, 30.02), (.26, 30.14), (.28, 30.28), (-.3, 30.34)], w=ar, age=.82, ash=0)
    x, z = w.xz(c, .42)
    g.fig('loewenwappen', x, 30.36, z, yw, 1.95)
    # Kartusche mit G
    x, z = w.xz(c, .90)
    g.fig('kartusche', x, 24.12, z, yw, 1.45)
    tafel(g, w, c - .24, c + .24, 24.56, 25.0, 9, d=1.22)
    # Maske mit Fächer
    brett(g, w, [(c - 1.75, 24.36), (c - 1.55, 23.7), (c - .9, 23.3), (c, 23.15), (c + .9, 23.3), (c + 1.55, 23.7), (c + 1.75, 24.36)], 0, .16, age=.42)
    for i in range(15):
        a = math.radians(-70 + 10 * i)
        g.tube('Stone', [raum(w, c + .5 * math.sin(a), 23.6, .24), raum(w, c + 1.7 * math.sin(a), 24.30, .34)], .055, 5, age=.42, ash=0)
    x, z = w.xz(c, .22)
    g.fig('maske', x, 22.35, z, yw, 1.35)
    for q in (-1, 1):
        relief(g, w, min(c + q * .6, c + q * 1.9), max(c + q * .6, c + q * 1.9), 22.75, 23.5, 'ranke', 2, d=.10, age=.45)


# ---------- Stadtseite
def eckerker(g, c, dreh, age=.24):
    """vieleckiger Erker in den Ecken der Stadtseite"""
    R = 1.25
    P = [(c[0] + R * math.cos(a), c[1] + R * math.sin(a)) for a in [math.radians(dreh + 157.5 - 45 * i) for i in range(8)]]
    ww = [Wand([P[i], P[(i + 1) % 8]]) for i in range(8)]
    K = dict(age=age + .1, ash=0.0)
    g.sweep('Stone', P, [(-1.1, 3.7), (-.95, 3.85), (-.80, 4.4), (-.45, 4.8), (-.20, 5.25), (.06, 5.45), (.10, 5.6), (0, 5.7)], closed=True, age=age + .2, ash=0)
    for y0, y1, ya, yb, ka in ((5.7, 11.0, 7.0, 10.0, 9.0), (11.0, 16.6, 12.3, 15.5, 14.5)):
        for w in ww:
            ops = []
            for u, o_ in ((ya, ka - .07), (ka + .07, yb)):
                o = Op(w.L / 2, w.L - .34, u, o_)
                g.fenster(w, o, .16, cols=2 if w.L > 1 else 1, rows=3 if u == ya else 1, bar=.03, rahmen=.05, holz='FrameBraun', sill=u == ya, age=age)
            o = Op(w.L / 2, w.L - .34, ya, yb)
            g.box(w, o.a, o.b, ka - .07, ka + .07, -.08, .02, 'Stone', faces='ftb', age=age, ash=0)
            ops.append(o)
            g.panel(w, 0, w.L, y0, y1, ops, 0, 'Stone', ash=0, age=age)
            relief(g, w, .10, w.L - .10, y0 + .15, ya - .22, 'kart', (int(y0) + ww.index(w)) % 5, d=.03, age=age + .15)
        g.sweep('Stone', P, [(0, y1 - .2), (.06, y1 - .14), (.14, y1), (.14, y1 + .1), (0, y1 + .16)], closed=True, **K)
    for w in ww:
        g.panel(w, 0, w.L, 16.6, 18.8, (), 0, 'Stone', ash=0, age=age)
        relief(g, w, .1, w.L - .1, 16.95, 18.2, 'kart', ww.index(w) % 5, d=.03, age=age + .15)
    g.sweep('Stone', P, [(0, 18.5), (.08, 18.6), (.10, 18.8), (.28, 18.95), (.36, 19.15), (-.2, 19.25)], closed=True, **K)
    g.sweep('RoofMetal', P, [(.34, 19.2), (.05, 19.6), (-.25, 20.4), (-.7, 20.95), (-1.1, 21.1)], closed=True, age=.35, ash=0)


def suedfront(g):
    w = Wand([SA, SB])
    L, c = w.L, w.L / 2
    al = .20
    K = dict(age=al, ash=0.0)
    ha = Op(c, 5.7, -1.4, 2.55, 'arch', rise=1.95, n=24)
    ha.rise, ha.top = 1.95, 4.5
    se = [Op(c + q * 5.42, 1.9, -1.4, 2.5, 'arch', n=14) for q in (-1, 1)]
    g.panel(w, 0, L, -1.4, 5.6, [ha] + se, 0, 'Stone', ash=1, age=.42)
    for o in [ha] + se:
        g.fenster(w, o, .7, frame=[(.50, 0), (.50, .10), (.42, .16), (.10, .16), (0, .05)], glas=None, sill=False, age=.5, ash=0)
        if o is not ha:
            bogenrelief(g, w, o, o.w / 2 + .08, o.w / 2 + .42, .165, x=o.c, age=.55)
    x, z = w.xz(c, .34)
    g.fig('bueste', x, 4.25, z, w.yaw(c), 1.15)
    x0 = 0
    for o in sorted([ha] + se, key=lambda o: o.a):
        if o.a - .1 - x0 > .1:
            zug(g, w, x0, o.a - .1, SOCKEL, age=.74)
        x0 = o.b + .1
    zug(g, w, x0, L, SOCKEL, age=.74)
    for q in (-3.55, 3.55):
        for y in (.0,):
            g.box(w, c + q - .34, c + q + .34, 1.2, 4.6, 0, .34, 'Stone', faces='flr', age=.5, ash=0)
            relief(g, w, c + q - .25, c + q + .25, 1.4, 4.4, 'hoch', 6 if q < 0 else 7, d=.35, age=.55)
            konsole(g, w, c + q, 4.6, 5.55, .62, .95, age=.6)
    for q in (-6.3, 6.3):
        konsole(g, w, c + q, 4.6, 5.55, .5, .95, age=.6)
    t = 1.1
    ring = [(.35, 0), (.35, t), (L - .35, t), (L - .35, 0)]
    m = t + (L - .7) / 2
    q = balkonkoerper(g, w, ring, 5.9, 1.12, [(m - 3.9, m - 2.45), (m - 2.1, m - .65), (m - .35, m + .35), (m + .65, m + 2.1), (m + 2.45, m + 3.9)], (m - 4.1, m - 2.27, m - .5, m + .5, m + 2.27, m + 4.1), kugeln=(m - 4.1, m + 4.1), baluster=True, age=.66)
    for a, b in ((t + .3, m - 4.4), (m + 4.4, q.L - t - .3)):
        g.box(q, a, b, 5.95, 7.0, -.15, .15, 'Stone', faces='flrtb', age=.66, ash=0)
        relief(g, q, a + .1, b - .1, 6.1, 6.88, 'putten', a, d=.165, age=.7)
    # Fensterreihen: fünf Achsen, oben drei Paare
    A5 = [c + 2.27 * i for i in range(-2, 3)]
    o1, o2, o3 = [], [], []
    for i, s in enumerate(A5):
        o1 += kreuzfenster(g, w, s, 1.28, 6.1, 9.95, 8.95, n=1, age=al)
        o2 += kreuzfenster(g, w, s, 1.28, 12.25, 15.55, 14.55, n=1, age=al)
        if i in (1, 2, 3):
            haube(g, w, s, 15.95, 2.1, 'gerade', 0, .20, .28, age=.35)
        if i != 2:
            haube(g, w, s, 10.35, 2.1, 'gerade', 0, .16, .22, age=.35)
    # Mittelfenster mit Hermen und Kartuschenaufsatz
    for q in (-.92, .92):
        brett(g, w, [(c + q - .14, 7.0), (c + q + .14, 7.0), (c + q + .22, 8.6), (c + q - .22, 8.6)], 0, .26, **K)
        x, z = w.xz(c + q, .22)
        g.fig('heil_c' if q < 0 else 'heil_h', x, 8.05, z, w.yaw(c), 1.95)
        g.box(w, c + q - .28, c + q + .28, 9.95, 10.35, 0, .34, 'Stone', faces='flrtb', **K)
    haube(g, w, c, 10.4, 2.7, 'seg', .72, .22, .42, age=.35)
    haube(g, w, c, 10.3, 2.7, 'gerade', 0, .16, .42, age=.35)
    relief(g, w, c - .72, c + .72, 10.42, 11.6, 'kart', 0, d=.12, age=.35)
    for s in (c - 3.45, c, c + 3.45):
        for k in (-1, 1):
            o3 += kreuzfenster(g, w, s + k * .66, .92, 18.9, 21.35, 20.5, n=1, age=al)
        haube(g, w, s, 21.75, 3.4, 'drei', .82, .20, .34, age=.40)
        haube(g, w, s, 21.75, 3.4, 'gerade', 0, .14, .32, age=.40)
    g.panel(w, 0, L, 5.6, 11.7, o1, 0, 'Stone', ash=1, age=al)
    g.panel(w, 0, L, 11.7, 17.9, o2, 0, 'Stone', ash=1, age=al)
    g.panel(w, 0, L, 17.9, 23.7, o3, 0, 'Stone', ash=1, age=al)
    zug(g, w, 0, L, [(0, 11.45), (.05, 11.5), (.08, 11.62), (0, 11.7)], age=.32)
    zug(g, w, 0, L, [(0, 16.85), (.05, 16.9), (.05, 17.0), (0, 17.04)], age=.3)
    zug(g, w, 0, L, [(0, 17.9), (.08, 17.98), (.08, 18.14), (.26, 18.3), (.36, 18.44), (.36, 18.58), (0, 18.7)], age=.42)
    zug(g, w, 0, L, [(0, 23.45), (.06, 23.5), (.06, 23.7), (.03, 23.75), (.03, 24.2), (.16, 24.3), (.40, 24.46), (.46, 24.64), (.46, 24.74), (-.6, 24.84)], age=.55)
    g.rect(w, 0, L, 23.7, 24.0, 0, 'Stone', ash=0, age=.4)
    for q in (-3.6, 3.6):
        x, z = w.xz(c + q, .06)
        g.fig('maske', x, 23.35, z, w.yaw(c), .85)
    # Giebel: dunkler Altbestand
    giebel(g, w, c, 24.82, [(7.9, 4.9, [(-1.95, 1.25, 1.2, 2.35, 'arch'), (0, 1.25, 1.2, 2.35, 'arch'), (1.95, 1.25, 1.2, 2.35, 'arch')]), (4.5, 4.0, [(0, 1.0, 1.5, 2.5, 'oval')])],
           feld='Stone', age=.84, dach=9.5, spitze=('krieger_l', 2.9), schulter='obelisk', first=34.6)
    for q in (-1.95, 0, 1.95):
        g.balustrade(w, c + q - .72, c + q + .72, 24.85, .95, .22, .12, .24, r=.07, age=.8)
    n = w.n[0]
    eckerker(g, (SA[0] + .55 * n[0] + .35, SA[1] + .55 * n[1] + .1), 0)
    eckerker(g, (SB[0] + .55 * n[0] - .25, SB[1] + .55 * n[1] - .1), 0)
    return w


# ---------- Jagdtorflügel
HOFTOR = (77.25, -46.9)                                      # Mündung des Jagdtordurchgangs in den Stallhof


def jagdtor(g):
    w = Wand([(87.2, -54.7), (75.2, -60.8)])
    L = w.L
    ag = .46
    s = 6.6
    fe = [Op(s - 3.3, .60, 1.9, 3.3), Op(s + 3.1, .60, 1.9, 3.3)]
    for o in fe:
        fenster_stein(g, w, o, rows=3, age=.5, rahmen=KR)
        gitter(g, w, o, d=.03)
    to = Op(s, 2.35, -1.0, 3.3, 'arch', n=16)
    g.fenster(w, to, .75, frame=[(.10, 0), (.10, .10), (0, .04)], glas=None, age=.5)
    # Torflügel stehen tagsüber offen an der Wand des Durchgangs zum Stallhof
    P, Q = w.xz(s, -.7), HOFTOR
    for i in (-1, 1):
        for y in (-1.0, .25, 1.5):
            a, b = np.array(w.xz(s + i * 1.10, -.85)), np.array(w.xz(s + i * 1.10, -2.0))
            f = Wand([tuple(b), tuple(a)] if i > 0 else [tuple(a), tuple(b)])
            g.box(f, 0, f.L, y, y + 1.2, -.05, .05, 'Wood', faces='flrtb', c=.04, age=0, ash=0)
    t = np.array(w.xz(1, 0)) - np.array(w.xz(0, 0))
    tonne(g, P, Q, -t, 0, 0, (2.35, 3.3, 1.17), (2.35, TOR_K + .6, 1.17), n=14, age=.5, gurt=False)
    keilsteine(g, w, to, .85, .14, 9, .22, age=.45)
    g.panel(w, 0, L, -1.4, 7.45, fe + [Op(to.c, to.w, -1.4, to.y1, 'arch', n=16)], 0, 'Bossen', ash=1, age=.40)
    for a, b in ((0, s - 2.6), (s + 2.6, L)):
        zug(g, w, a, b, SOCKEL, age=.7)
    # Portal: Bossensäulen, Gebälk, Trophäen im Bogenzwickel
    for t in (-1.95, 1.95):
        g.box(w, s + t - .66, s + t + .66, -1.4, .35, 0, 1.45, 'Stone', faces='flrt', c=.04, age=.75, ash=0)
        for i, y in enumerate(np.arange(.45, 5.3, .60)):
            r = .50 if i % 2 == 0 else .45
            g.lathe('Bossen', (s + t, .78), [(r - .04, y), (r, y + .05), (r, y + .54), (r - .04, y + .59)], 18, w=w, age=.38, ash=0)
        g.lathe('Stone', (s + t, .78), [(.45, 5.25), (.48, 5.35), (.62, 5.55), (.64, 5.7)], 18, w=w, age=.45, ash=0)
        relief(g, w, s + t * .62 - .42, s + t * .62 + .42, 4.4, 5.6, 'hoch', 6 if t < 0 else 7, d=.05, age=.6)
    x, z = w.xz(s, .32)
    g.fig('adler', x, 4.35, z, w.yaw(s), 1.3)
    g.sweep('Stone', [(s - 2.65, 0), (s - 2.65, 1.42), (s + 2.65, 1.42), (s + 2.65, 0)], [(-1.4, 5.7), (0, 5.7), (.04, 5.95), (0, 6.0), (0, 6.75), (.10, 6.85), (.30, 7.05), (.36, 7.25), (.36, 7.38), (-1.5, 7.46)], w=w, age=.44, ash=0)
    # Wappenlöwen, Krieger, Inschrifttafel im Rollwerkrahmen
    for t, nm in ((-2.1, 'krieger_l'), (2.1, 'krieger_r')):
        g.box(w, s + t - .45, s + t + .45, 7.42, 8.4, .1, 1.1, 'Stone', faces='flrt', age=.85, ash=0)
        x, z = w.xz(s + t, .62)
        g.fig(nm, x, 8.4, z, w.yaw(s), 2.2)
    x, z = w.xz(s, .75)
    g.fig('loewen', x, 7.5, z, w.yaw(s), 3.0)
    g.sweep('Stone', [(s - 1.9, 11.05), (s - 1.9, 13.5), (s + 1.9, 13.5), (s + 1.9, 11.05)], [(.34, 0), (.34, .16), (.20, .24), (.04, .18), (0, .06)], w=w, plane='v', closed=True, age=.86, ash=0)
    bild(g, w, s - 1.9, s + 1.9, 11.05, 13.5, 'SchlossSchrift', TAFEL[0] / 4096, (TAFEL[0] + TAFEL[2]) / 4096, TAFEL[1] / 1024, (TAFEL[1] + TAFEL[3]) / 1024, .07, age=.3)
    for i in range(9):
        for y in (10.88, 13.68):
            g.scheibe(w, s - 2.0 + 4.0 * i / 8, y, [(.22, .04), (.20, .20), (.10, .26), (0, .22)], 7, age=.88, ash=0)
        if i < 5:
            for t in (-2.12, 2.12):
                g.scheibe(w, s + t, 11.1 + 2.4 * i / 4, [(.22, .04), (.20, .20), (.10, .26), (0, .22)], 7, age=.88, ash=0)
    # Obergeschosse
    A1 = [(1.95, 'e'), (11.3, 'e')]
    ops = []
    for t, typ in A1:
        o = Op(t, 1.15, 7.95, 10.5)
        fenster_stein(g, w, o, age=.4)
        ops.append(o)
        aufsatz(g, w, t, 10.85, 1.9, 'k', age=.75)
    for t, ya, yb in ((2.0, 14.0, 16.35), (s + .3, 15.05, 16.55), (11.3, 14.0, 16.35)):
        o = Op(t, 1.15, ya, yb)
        fenster_stein(g, w, o, age=.4, rows=4 if yb - ya > 2 else 2)
        haube(g, w, t, yb + .36, 2.0, 'gerade', 0, .20, .34, age=.66)
        ops.append(o)
    g.panel(w, 0, L, 7.45, 13.9, [o for o in ops if o.y0 < 13], 0, 'Stone', ash=1, age=.42)
    g.panel(w, 0, L, 13.9, 18.7, [o for o in ops if o.y0 > 13], 0, 'Stone', ash=1, age=.42)
    zug(g, w, 0, L, [(0, 7.4), (.06, 7.46), (.10, 7.6), (0, 7.68)], age=.6)
    zug(g, w, 0, L, [(0, 18.3), (.08, 18.4), (.08, 18.6), (.28, 18.76), (.36, 18.92), (.36, 19.02), (0, 19.12)], age=.76)
    ops = []
    for t in (4.4, 9.4):
        for o in fensterpaar(g, w, t, 'p', 1.05, 19.6, 21.8, .34):
            fenster_stein(g, w, o, age=.45, rows=3)
            ops.append(o)
        haube(g, w, t, 22.15, 3.5, 'drei', .72, .20, .34, age=.70)
        haube(g, w, t, 22.15, 3.5, 'gerade', 0, .14, .32, age=.70)
    g.panel(w, 0, L, 18.7, 24.0, ops, 0, 'Stone', ash=1, age=.50)
    zug(g, w, 0, L, [(0, 23.4), (.06, 23.46), (.06, 23.7), (.24, 23.9), (.42, 24.1), (.46, 24.28), (-.4, 24.4)], age=.8)
    giebel(g, w, 6.6, 24.36, [(5.6, 3.7, [(-1.05, .95, .75, 2.4), (1.05, .95, .75, 2.4)]), (3.1, 2.4, [(0, .75, .8, 1.55, 'oval')])], feld='Stone', age=.72, dach=8.5, first=31.4, schulter='obelisk', dachbreite=8.4)
    for q in (-1, 1):
        giebelwelle(g, w, 6.6 + q * 2.8, 6.6 + q * 5.3, 24.4, 2.9, -.5, -.06, age=.8)
    return w


def turmlaterne(g):
    """Dachreiter über dem Walmdach, ganz in Kupfer: Schaft mit Stehfalzen, Umgang mit Docken, geschlossenes Achteck, Kranz aus Kielbogengiebeln,
    geschweifter Hals, niedrige offene Laterne, Zwiebelhaube. Höhen aus zwei Aufnahmen und der Befliegung, die Seiten folgen der Nordfront"""
    c, dr = (62.3, -58.85), 16.9
    G = dict(age=.30, ash=0.0)
    D = dict(age=.55, ash=0.0)
    M = 'CopperGreen'
    ring = lambda r: ring8(c, r, dr)
    seiten = lambda r: [Wand([p, q]) for p, q in zip(ring(r), ring(r)[1:] + ring(r)[:1])]
    # Schaft, unten zum Dach ausgestellt, mit dem Gesims des Umgangs
    pr = [(.45, 38.6), (.22, 40.3), (.06, 42.0), (0, 42.8)]
    g.sweep(M, ring(2.34), pr + [(0, 43.05), (.06, 43.10), (.06, 43.20), (.16, 43.28), (.30, 43.46), (.34, 43.50), (.34, 43.60), (.58, 43.66), (.64, 43.80), (.64, 43.98), (.58, 44.04), (-1.6, 44.06)], closed=True, **G)
    if not lmlib.GROB:
        for k in range(8):
            for f in (0, .34, .66):
                P = []
                for o, y in pr:
                    R = ring(2.34 + o)
                    a, b = np.array(R[k]), np.array(R[(k + 1) % 8])
                    P.append((a[0] + (b[0] - a[0]) * f, y, a[1] + (b[1] - a[1]) * f))
                g.tube(M, P, .022, 4, **G)
    # Umgang
    for q in seiten(2.80):
        g.balustrade(q, .16, q.L - .16, 44.05, 1.05, .20, step=.25, mat=M, r=.062, eck=6, **G)
        g.lathe(M, q.xz(0, 0), [(.17, 44.05), (.17, 44.20), (.13, 44.24), (.13, 45.0), (.18, 45.06), (.18, 45.16), (.06, 45.22), (.07, 45.28), (.14, 45.40), (.13, 45.52), (.06, 45.62), (0, 45.68)], 8, **G)
    # Achteck: abwechselnd Fenster, geschlossene Felder und Türchen mit Rundloch, an den Ecken Säulchen
    r = 1.74
    g.sweep(M, ring(r), [(.10, 44.05), (.10, 44.42), (.02, 44.50)], closed=True, **G)
    for i, w in enumerate(seiten(r)):
        m = w.L / 2
        ops = []
        if i % 4 == 2:
            ops = [Op(m, .56, 45.15, 46.85)]
            g.fenster(w, ops[0], .14, frame=[(.11, 0), (.11, .05), (.02, .05), (0, .02)], glas='CopperDark', holz=None, mat=M, **G)
            for k in range(8):
                y = 45.15 + 1.7 * (k + .5) / 8
                g.box(w, m - .28, m + .28, y - .03, y + .03, -.12, -.05, M, faces='ftb', **D)
        elif i % 4 == 0:
            ops = [Op(m, .50, 44.55, 45.62), Op(m, .34, 46.33, 46.67, 'oval')]
            g.fenster(w, ops[0], .10, frame=[(.09, 0), (.09, .05), (0, .02)], glas='CopperDark', holz=None, mat=M, **G)
            g.fenster(w, ops[1], .16, frame=[(.09, 0), (.09, .05), (.03, .06), (0, .02)], glas='CopperDark', holz=None, mat=M, **G)
        else:
            g.sweep(M, [(m - .42, 44.75), (m - .42, 47.15), (m + .42, 47.15), (m + .42, 44.75)], [(.04, 0), (.03, .03), (-.03, .03), (-.04, 0)], w=w, plane='v', closed=True, **G)
        g.panel(w, 0, w.L, 44.3, 47.6, ops, 0, M, **G)
        x, z = w.xz(0, .05)
        g.lathe(M, (x, z), [(.17, 44.5), (.17, 44.75), (.12, 44.85), (.105, 46.0), (.095, 46.95), (.12, 47.0), (.10, 47.08), (.17, 47.35), (.17, 47.5)], 8, **G)
        # Fries: Zierfeld auf jeder Seite, an den Ecken Konsolen
        g.sweep(M, [(m - .48, 48.08), (m - .48, 48.48), (m + .48, 48.48), (m + .48, 48.08)], [(.05, .06), (.04, .10), (-.02, .10), (-.04, .06)], w=w, plane='v', closed=True, **G)
        for u in (-.27, 0, .27):
            g.scheibe(w, m + u, 48.28, [(.13, .06), (.12, .11), (.06, .13), (0, .15)], 9, M, **G)
        x, z = w.xz(0, .06)
        g.lathe(M, (x, z), [(.09, 47.92), (.17, 48.02), (.16, 48.16), (.11, 48.32), (.19, 48.56), (.20, 48.68)], 8, **G)
    g.sweep(M, ring(r), [(0, 47.45), (.08, 47.50), (.10, 47.62), (.26, 47.72), (.30, 47.80), (.30, 47.90), (.10, 47.96), (.06, 48.0), (.06, 48.55), (.14, 48.60), (.26, 48.72), (.28, 48.86), (.12, 48.92), (-.3, 48.95)], closed=True, **G)
    # geschweifter Hals, oben ein Wulst als Boden der Laterne
    hals = [(-.10, 48.9), (-.08, 49.2), (-.16, 49.7), (-.36, 50.2), (-.58, 50.7), (-.76, 51.2), (-.87, 51.7), (-.92, 52.05)]
    g.sweep(M, ring(r), hals + [(-.80, 52.10), (-.78, 52.20), (-.92, 52.26), (-1.3, 52.28)], closed=True, **G)
    # Kielbogengiebel mit Kugelspitzen
    U = [(.70, 0), (.735, .22), (.69, .48), (.52, .78), (.30, 1.0), (.13, 1.20), (.05, 1.40), (.0, 1.58)]
    for w in seiten(1.86):
        m = w.L / 2
        P = [(m - u, 48.92 + v) for u, v in U] + [(m + u, 48.92 + v) for u, v in U[-2::-1]]
        brett(g, w, P, -.55, .0, M, **G)
        g.sweep(M, P, [(.02, -.10), (.03, .10), (-.03, .14), (-.08, .10), (-.10, .0)], w=w, plane='v', **G)
        if not lmlib.GROB:
            g.scheibe(w, m, 49.42, [(.24, .0), (.23, .07), (.16, .05), (.12, .10), (0, .12)], 12, M, **D)
            for sg in (-1, 1):
                g.tube(M, [w.xz(m + sg * u, .04)[:1] + (48.92 + v,) + w.xz(m + sg * u, .04)[1:] for u, v in ((.10, .85), (.30, .72), (.46, .50), (.48, .28), (.36, .18), (.30, .28))], .035, 5, **D)
        x, z = w.xz(m, -.02)
        g.lathe(M, (x, z), [(.05, 50.42), (.03, 50.60), (.05, 50.66), (.095, 50.76), (.085, 50.88), (.03, 50.95), (0, 50.98)], 7, **G)
    if not lmlib.GROB:
        for k in range(8):
            g.tube(M, [ring(r + o)[k][:1] + (y,) + ring(r + o)[k][1:] for o, y in hals[2:]], .025, 4, **G)
    # niedrige offene Laterne
    g.lathe('CopperDark', c, [(.42, 52.25), (.42, 52.95)], 8, age=.6, ash=0)
    for p in ring(.72):
        g.lathe(M, p, [(.09, 52.25), (.09, 52.32), (.055, 52.36), (.05, 52.74), (.09, 52.80), (.09, 52.90)], 7, **G)
    # Haube, vergoldete Tülle, Knauf und Stange
    g.sweep(M, ring(.80), [(-.6, 52.84), (-.10, 52.86), (.04, 52.90), (.10, 52.98), (.12, 53.08), (.06, 53.14), (.08, 53.30), (.07, 53.55), (0, 53.80), (-.14, 54.05), (-.34, 54.28), (-.54, 54.45), (-.66, 54.65), (-.71, 54.95)], closed=True, age=.12, ash=0)
    g.lathe('Gold', c, [(.13, 54.70), (.10, 54.95), (.07, 55.25), (.045, 55.55)], 10, age=0, ash=0)
    g.lathe('CopperDark', c, [(.045, 55.50), (.13, 55.58), (.16, 55.68), (.10, 55.78), (.17, 55.92), (.12, 56.06), (.04, 56.12), (.025, 56.3), (.02, 58.75)], 9, age=.3, ash=0)
    g.lathe('Gold', c, [(.02, 58.66), (.12, 58.80), (.15, 58.92), (.10, 59.04), (.02, 59.12), (.02, 59.30), (0, 59.32)], 9, age=0, ash=0)


STALLTOR = (72.68, -42.9)                                    # Mündung des Quergangs in den Stallhof


def durchgaenge(g, wn, ws):
    """Mittelfahrbahn und zwei Seitengänge zwischen beiden Fronten"""
    cn, cs = wn.L / 2, ws.L / 2
    P, Q = wn.xz(cn, -.9), ws.xz(cs, -.7)
    t = np.array([.957, .291])
    t = t / np.linalg.norm(t)
    # Die Gewölbe greifen 4 cm in die Laibungen der Bögen und sind 1 cm weiter: stumpf gestoßen blieben zwischen den verschieden geteilten Bögen Ritzen
    p, q = wn.xz(cn, -.86), ws.xz(cs, -.66)
    tonne(g, p, q, t, 0, 0, (6.32, 1.6, 3.16), (5.72, 2.55, 1.96), age=.44)
    for e in (-1, 1):
        tonne(g, p, q, t, e * 7.3, e * 5.42, (2.48, 2.72, 1.24), (1.92, 2.5, .96), n=14, age=.44, offen=(.585, .685) if e > 0 else None)
    # Quergang vom östlichen Seitengang in den Stallhof
    m = np.array(P) * (1 - .635) + np.array(Q) * .635 + t * (7.3 * .365 + 5.42 * .635 + 1.05)
    n = np.array(STALLTOR) - m
    n = np.array([-n[1], n[0]]) / np.linalg.norm(n)
    tonne(g, m, STALLTOR, n, 0, 0, (2.7, TOR_K, 1.2), (2.6, TOR_K, 1.3), n=14, age=.5, gurt=False)
    for f in (.2, .5, .8):
        x, z = np.array(P) + (np.array(Q) - np.array(P)) * f
        g.tube('Eisen', [(x, 4.75, z), (x, 4.15, z)], .02, 5, age=0, ash=0)
        g.lathe('FrameWhite', (x, z), [(.05, 3.62), (.17, 3.7), (.20, 4.05), (.10, 4.12)], 8, age=0, ash=0)
        g.lathe('Eisen', (x, z), [(.23, 4.04), (.20, 4.12), (.06, 4.22), (0, 4.24)], 8, age=0, ash=0)
    # Kollision: vier Pfeilerreihen, darüber der ganze Bau
    P, Q = np.array(wn.xz(cn, 0)), np.array(ws.xz(cs, 0))
    rand = lambda f, lo, hi: P * (1 - f) + Q * f + t * ((1 - f) * lo + f * hi)
    W, O = np.array([51.0, -61.4]), np.array([73.6, -54.4])
    for a, b in (((3.15, 2.85), (6.07, 4.47)), ((-6.07, -4.47), (-3.15, -2.85)), ((-12.0, -6.9), (-8.53, -6.37))):
        q = [rand(1, 0, a[1]), rand(1, 0, b[1]), rand(0, b[0], 0), rand(0, a[0], 0)]
        g.kol([tuple(p) for p in q], -2, 5.2)
    for f0, f1 in ((0, .585), (.685, 1)):
        a, b = [lambda f, k=k: P * (1 - f) + Q * f + t * (k[0] * (1 - f) + k[1] * f) for k in ((8.53, 6.37), (12.0, 6.9))]
        g.kol([tuple(a(f1)), tuple(b(f1)), tuple(b(f0)), tuple(a(f0))], -2, 5.2)


def bau():
    g = Geo()
    g.vorhang = True
    g.age, g.ash = .4, 0.0
    wn = nordfront(g)
    ws = suedfront(g)
    jagdtor(g)
    durchgaenge(g, wn, ws)
    # ----- Nebenseiten
    ST = [(-1.4, 6.0, 1.9, 3.8, 'v'), (6.0, 13.35, 7.9, 10.9, 'g'), (13.35, 18.9, 13.9, 16.4, 'g'), (18.9, 24.6, 19.6, 22.0, '')]
    w = Wand([A, (48.0, -52.05)])
    fassade(g, w, 0, w.L, [(4.6, 'e'), (8.4, 'p'), (12.6, 'p'), (16.6, 'p')], ST, age=.44, eck=[(w.L, -1)])
    gurte(g, w, 0, w.L, .66)
    # dunkler Giebel zum Theaterplatz, sein Dach läuft gegen den Walm der Halle
    giebel(g, w, 8.0, TR - .06, [(7.2, 3.3, [(-1.65, 1.1, .75, 2.65), (1.65, 1.1, .75, 2.65)]), (4.2, 2.7, [(0, .95, .55, 1.95, 'arch')]), (2.5, .9, [])],
           feld='Stone', age=.92, dach=5.2, first=33.2, schulter='obelisk', fluegel=9.6, dachbreite=8.6)
    w = Wand([(48.0, -52.05), (45.3, -41.6), (45.7, -39.6), SA])
    g.panel(w, 0, w.L, 10.0, 24.6, [], 0, 'Stone', ash=1, age=.5)
    g.panel(w, 0, 2.6, -1.4, 10.0, [], 0, 'Stone', ash=1, age=.5)
    zug(g, w, 0, w.L, [(0, 24.0), (.06, 24.1), (.24, 24.4), (.4, 24.7), (.42, 24.9), (-.3, 25.0)], age=.7)
    # Flügel an der Ostseite der Schloßstraße
    SO = [(-1.4, 5.6, 1.7, 3.7, 'v'), (5.6, 11.7, 7.1, 9.95, 'g'), (11.7, 17.9, 12.4, 15.4, 'd'), (17.9, 23.0, 18.75, 20.95, 'g')]
    w = Wand([(62.2, -38.6), (59.0, -27.9)])
    fassade(g, w, 3.2, w.L, [(5.6, 'e'), (8.7, 'e')], SO, age=.28, eck=[(w.L, -1)], traufe=24.2)
    w = Wand([(59.0, -27.9), (69.0, -25.0)])
    fassade(g, w, 0, w.L, [(2.2, 'e'), (5.2, 'e'), (8.2, 'e')], SO, age=.30, eck=[(0, 1)], traufe=24.2)
    fassade(g, Wand([(69.0, -25.0), (72.2, -35.7)]), 0, 11.1, [(3.0, 'e'), (7.6, 'e')], SO, age=.36, traufe=24.2)
    fassade(g, Wand([(70.6, -34.4), (73.1, -44.4)]), 0, 10.3, [(3.0, 'p'), (7.2, 'p')], ST, age=.42, tor=(8.75, 2.6))
    giebel(g, Wand([(70.6, -34.4), (73.1, -44.4)]), 8.0, TR - .06, [(4.3, 3.0, [(-.95, .9, .6, 2.3), (.95, .9, .6, 2.3)]), (2.5, 1.7, [(0, .7, .5, 1.2, 'oval')])],
           feld='Stone', age=.62, dach=5.5, first=31.2, schulter='obelisk', dachbreite=5.4)
    w = Wand([(73.1, -44.4), (74.4, -48.0)])
    fassade(g, w, 0, w.L, [], ST, age=.44)
    # Jagdtorflügel: Hofseite und Ostseite
    w = Wand([(71.4, -48.7), (82.5, -45.2)])
    fassade(g, w, 2.0, w.L, [(3.6, 'e'), (6.2, 'e'), (9.0, 'e')], ST, age=.44, traufe=25.0, tor=(6.14, 2.35))
    w = Wand([(82.5, -45.2), (87.2, -54.7)])
    # ab s = 4,4 stößt bis 17,6 m Höhe der Lange Gang an, dort hat die Wand keine Fenster
    fassade(g, w, 0, w.L, [(2.6, 'e')], ST[:3], age=.46, gesims=False)
    fassade(g, w, 0, w.L, [(2.6, 'e'), (5.4, 'e'), (8.2, 'e')], ST[3:], age=.46, sockel=False, eck=[(0, 1), (w.L, -1)], traufe=24.6)
    # ----- Dächer
    # Vermessen an der Befliegung: Die Halle trägt einen steilen Walm, der erst im Schaft der Laterne endet, südlich davon
    # liegt ein flaches Blechdach (34,8 m), von dem die Ziegelflächen nach Westen, Süden und Osten abfallen
    zi = lambda *q: g.dach('Biber', q, age=.43, ash=1)
    n1, n2, n3, n4 = (60.6, 42.2, -61.7), (63.6, 42.2, -60.8), (63.4, 42.2, -58.9), (59.6, 42.2, -58.9)      # im Schaft der Laterne
    m1, m2, m3, m4, m5 = (53.9, 34.75, -54.3), (65.4, 34.75, -54.3), (67.9, 34.75, -49.3), (65.62, 34.75, -40.01), (53.9, 34.75, -43.54)
    j1, j2, j3, j4, j5 = (68.6, 33.25, -58.0), (71.8, 33.25, -56.3), (71.2, 33.25, -51.5), (69.0, 33.25, -50.2), (67.0, 33.25, -55.6)
    # Fuß der steilen Flächen, davor läuft ein flacher Aufschiebling auf das Gesims
    f1, f2, f3, f4, f5 = (54.0, 26.0, -70.0), (76.0, 26.0, -62.8), (75.0, 25.8, -60.2), (49.2, 26.0, -53.0), (48.4, 26.0, -40.2)
    f6, f7, f8 = (66.9, 26.0, -34.15), (69.8, 26.0, -34.4), (72.3, 26.0, -44.6)
    for q in ((f1, f2, n2), (f1, n2, n1), (f1, n1, n4), (f1, n4, f4), (n4, m1, f4), (n4, n3, m2, m1), (n2, f2, f3), (n2, f3, j1), (n2, j1, n3), (n3, j1, j5), (n3, j5, m2),
              (m2, j5, j4, m3), (m1, m5, f5, f4), (m5, m4, f6, f5), (m4, m3, f8, f7), (m3, j4, f8), (j4, j3, f8), (j3, (74.2, 25.4, -47.9), f8), (j2, (74.2, 25.4, -47.9), j3)):
        zi(*q)
    o1, o2, o3, o4 = (53.25, TR - .1, -71.0), (76.95, TR - .1, -63.7), (76.0, 25.4, -60.4), (47.6, 24.95, -52.2)
    o5, o6, o7, o8, o9 = (45.3, 24.95, -41.3), (47.6, 24.75, -39.2), (66.9, 24.75, -33.4), (70.7, TR - .1, -34.4), (73.2, TR - .1, -44.5)
    for q in ((o1, o2, f2, f1), (o2, o3, f3, f2), (o1, f1, f4, o4), (o4, f4, f5, o5), (o5, f5, o6), (o6, f5, f6, o7), (o8, o9, f8, f7), (o9, (74.5, 25.4, -48.1), (74.2, 25.4, -47.9), f8)):
        zi(*q)
    # kleiner Walmrücken vom Laternenfuß auf das Flachdach
    q1, q2, q3, q4 = (62.6, 41.6, -56.6), (60.0, 35.1, -54.6), (64.4, 34.8, -52.6), (65.7, 35.1, -54.6)
    zi(q1, q2, q3)
    zi(q1, q3, q4)
    for q in ((m1, m2, m3, m4, m5), (j1, j2, j3, j4, j5)):
        g.poly('RoofMetal', [(x, y + .02, z) for x, y, z in q], n=(0, 1, 0), age=.4, ash=0)
    # Firstziegel an den Kanten zum Blechdach und an den Graten
    for a, b in ((m1, m5), (m5, m4), (m4, m3), (m1, m2), (n4, m1), (m5, f5), (n1, f1), (n2, f2), (j2, j3), (q1, q3)):
        g.tube('Biber', [a, b], .14, 6, age=.4, ash=0)
    # Aufbauten auf dem Blechdach
    for a, b, tief, h in (((58.0, -52.6), (56.2, -53.1), 1.6, .85), ((62.6, -47.4), (59.4, -48.3), 2.4, 1.15), ((64.6, -44.0), (63.2, -44.4), 1.2, .6)):
        k = Wand([a, b])
        g.box(k, 0, k.L, 34.7, 34.75 + h, -tief, 0, 'CopperDark', faces='flrt', age=.4, ash=0)
        kr = Wand([k.xz(k.L, -tief), k.xz(0, -tief)])
        g.rect(kr, 0, kr.L, 34.7, 34.75 + h, 0, 'CopperDark', age=.4, ash=0)
    satteldach(g, (69.5, -57.42), (84.9, -49.9), 5.0, 24.6, 33.3, enden=(False, True), ueber=.3)
    satteldach(g, (67.6, -41.0), (64.0, -26.5), 5.2, 24.1, 32.1, enden=(False, True), ueber=.3)
    # Traufbleche: Die Wände laufen nicht gleich mit den Firsten, zwischen Dachfuß und Gesims bliebe sonst ein offener Keil
    for y, P in ((24.60, [(71.4, -48.7), (82.4, -45.4), (86.8, -54.5), (77.0, -60.0)]), (24.10, [(59.0, -27.9), (69.0, -25.0), (72.2, -35.7), (70.4, -45.2), (62.2, -38.6)])):
        g.poly('RoofMetal', [(x, y, z) for x, z in P], n=(0, 1, 0), age=.5, ash=0)
    zwerchdach(g, wn, wn.L / 2, 17.2, TR - .2, 39.1, -.4, -6.4)
    schornstein(g, 52.6, -45.4, 30, 36.2, .9, .5, mat='Stone', boegen=2)
    schornstein(g, 78.0, -52.0, 28, 35.4, .8, .5, math.pi / 2, mat='SchlossRosa')
    turmlaterne(g)
    # ----- Kollision der Flügel und Obergeschosse
    g.kol([(48.0, -52.1), SA, SB, (62.2, -38.6), (70.4, -45.2), B, A], 5.3, 26)
    g.kol([(48.0, -52.0), (45.3, -41.6), SA, (50.2, -45.0), (50.6, -56.0)], -2, 5.3)
    # unten bleiben die beiden Durchgänge zum Stallhof offen
    g.kol([(59.0, -27.9), (69.0, -25.0), (72.2, -35.7), (72.75, -41.6), (62.3, -44.9), (62.2, -38.6)], -2, 2.9)
    g.kol([(63.5, -47.6), (73.0, -44.3), (74.4, -48.0), (71.4, -48.7)], -2, 2.9)
    g.kol([(59.0, -27.9), (69.0, -25.0), (72.2, -35.7), (73.1, -44.4), (71.4, -48.7), (62.2, -38.6)], 2.9, 26)
    g.kol([(71.4, -48.7), (76.0, -47.3), (80.2, -58.2), (76.8, -60.6)], -2, 3.3)
    g.kol([(78.5, -46.5), (82.5, -45.2), (87.2, -54.7), (82.5, -57.1)], -2, 3.3)
    g.kol([(71.4, -48.7), (82.5, -45.2), (87.2, -54.7), (76.8, -60.6)], 3.3, 25)
    return g


def strahler():
    L = []
    w, s = Wand([B, A]), Wand([SA, SB])
    for i in range(5):
        x, z = w.xz(w.L * (i + .5) / 5, 13.0)
        L.append(((x, .4, z), 11000.0))
        x, z = w.xz(w.L * (i + .5) / 5, 2.6)
        L.append(((x, 7.8 if 0 < i < 4 else .4, z), 380.0))
    for d in (-4, 0, 4):
        x, z = w.xz(w.L / 2 + d, 1.6)
        L.append(((x, 22.0, z), 260.0))
    for i in range(3):
        x, z = s.xz(s.L * (i + .5) / 3, 11.0)
        L.append(((x, .4, z), 7000.0))
        x, z = s.xz(s.L * (i + .5) / 3, 1.8)
        L.append(((x, 7.3, z), 200.0))
    P, Q = np.array(w.xz(w.L / 2, -1)), np.array(s.xz(s.L / 2, -1))
    for f in np.linspace(.08, .92, 6):
        x, z = P * (1 - f) + Q * f
        L.append(((x, 3.5, z), 170.0))
        for e in (-1, 1):
            k = e * (7.3 * (1 - f) + 5.42 * f)
            L.append(((x + .957 * k, 3.0, z + .291 * k), 50.0))
    j = Wand([(87.2, -54.7), (75.2, -60.8)])
    for i in range(3):
        x, z = j.xz(j.L * (i + .5) / 3, 10.0)
        L.append(((x, .4, z), 6000.0))
    q = Wand([A, (48.0, -52.05)])
    for i in range(3):
        x, z = q.xz(q.L * (i + .5) / 3, 9.0)
        L.append(((x, .4, z), 5000.0))
    for a in range(0, 360, 90):
        L.append(((62.3 + 2.6 * math.cos(math.radians(a)), 44.5, -58.85 + 2.6 * math.sin(math.radians(a))), 90.0))
    return L
