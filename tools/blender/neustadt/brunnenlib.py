"""Die beiden Brunnen am Albertplatz, Robert Diez 1887 bis 1894: gemeinsamer Aufbau, Wasser und Seeblüten; Gruppen in figuren_ab.py.

Örtliches Kreuz ungedreht (x Ost, -z Nord), Ursprung Brunnenmitte in Höhe des Platzes. Alle Halbmesser und Höhen aus dem
Fotorundgang (acht Aufnahmen je Brunnen, Kameras gemeinsam ausgeglichen), auf etwa 10 cm genau.

Belegt: Granitbecken 9,55 m mit Wulstrand auf einer Stufe, gelbliches Mittelbecken 3,59 m mit grauem Sockel, Trommel aus gelben
Quadern, Bronzeplatte mit gekehltem Rand, glockenförmiger Hals mit Ringen, flache Schale 2,30 m mit gerahmten Feldern, Muschelkranz
(Stilles Wasser) und Seepocken (Stürmische Wogen) am Schalenfuß, Strahlen vom Beckenrand nach innen, Wasserschleier vom Schalenrand.
Angenommen: 32 Randstrahlen und 15 Felder (aus den Abständen im Bild gezählt), Verteilung der Zierbüschel unter dem Schalenrand.
"""
import numpy as np
import math
from lmlib import *
import lmlib

BR, GE, GR = 'BronzeDiez', 'GranitGelb', 'GranitGrau'
k = lambda a, f=0: dict(age=a, ash=f)
N0 = dict(age=0, ash=0)
W_AUSSEN, W_MITTE, W_SCHALE = .28, .40, 4.115              # Wasserspiegel
FELDER, STRAHLEN = 15, 32
KOERPER = [(.585, 3.33), (.75, 3.385), (.95, 3.45), (1.15, 3.53), (1.30, 3.61), (1.40, 3.69), (1.455, 3.76), (1.47, 3.80)]


def info(datei, x, z, y, notiz):
    return {"file": datei, "x": x, "z": z, "yaw": 0.0, "y": y, "teilhoehe": 60.0, "zelle": 60.0, "boden": 0.0, "flut": .75, "glied": .06, "grobfig": 900, "notes": notiz}


def kreis(r, n=48):
    return [(r * math.sin(2 * math.pi * i / n), -r * math.cos(2 * math.pi * i / n)) for i in range(n)]


def becken(g):
    # Trittstufe rund um das Becken, helle Granitplatten
    g.lathe(GR, (0, 0), [(11.05, -.35), (11.05, .125), (11.035, .14), (9.40, .14)], 72, **k(.30, 1))
    # Außenbecken: schlichte Wand, darüber ein breiter Wulst
    g.lathe(GR, (0, 0), [(9.40, .10), (9.40, .255), (9.425, .27), (9.425, .285), (9.50, .315), (9.55, .37), (9.55, .43), (9.51, .475), (9.43, .50), (9.20, .50),
                         (9.12, .475), (9.08, .43), (9.08, .37), (9.12, .32), (9.12, .0)], 72, **k(.34, 1))
    # Mittelbecken: grauer Sockel, darüber gelblicher Granit mit überhängendem Wulst
    g.lathe(GR, (0, 0), [(3.47, -.15), (3.47, .10), (3.43, .115)], 48, **k(.45, 1))
    g.lathe(GE, (0, 0), [(3.43, .10), (3.43, .235), (3.47, .25), (3.55, .285), (3.59, .34), (3.59, .40), (3.55, .455), (3.47, .48), (3.33, .48), (3.24, .455), (3.20, .41), (3.20, .30)], 48, **k(.40, 1))
    # Trommel mit Anlauf
    g.lathe(GE, (0, 0), [(2.06, .30), (1.95, .37), (1.89, .46), (1.87, .54), (1.87, .75)], 40, **k(.42, 1))
    # Bronzeplatte
    g.lathe(BR, (0, 0), [(1.90, .735), (1.90, .795), (1.925, .81), (1.98, .855), (1.985, .885), (1.965, .905), (1.90, .935), (1.70, .945), (.5, .95)], 48, **k(.70))


def schaft(g):
    g.lathe(BR, (0, 0), [(.60, 1.30), (.60, 2.42), (.635, 2.435), (.652, 2.465), (.635, 2.495), (.610, 2.51), (.615, 2.56), (.640, 2.60), (.625, 2.66), (.60, 2.72), (.545, 2.82), (.50, 2.92), (.472, 3.02),
                         (.470, 3.05), (.485, 3.058), (.485, 3.076), (.467, 3.084), (.467, 3.10), (.485, 3.108), (.485, 3.126), (.467, 3.134), (.467, 3.19), (.495, 3.25), (.585, 3.33)], 32, **k(.66))


def schale(g):
    g.lathe(BR, (0, 0), KOERPER, 45, **k(.72))
    g.lathe(BR, (0, 0), [(1.47, 3.80), (1.50, 3.812), (1.503, 3.840), (1.475, 3.862), (1.90, 3.925), (2.15, 3.975), (2.265, 4.025), (2.30, 4.065), (2.298, 4.105), (2.26, 4.125), (2.20, 4.105)], 64, **k(.62))
    g.lathe(BR, (0, 0), [(2.20, 4.105), (2.10, 4.05)], 48, **k(.5))
    if lmlib.GROB:
        return
    # gerahmte Felder des Schalenkörpers: ein Stab folgt dem Umriss, oben mit runden Ecken
    r = np.array(KOERPER)
    y = lambda q: float(np.interp(q, r[:, 0], r[:, 1]))
    for i in range(FELDER):
        for rand, st in ((.035, .009), (.085, .006)):
            P, b = [], math.pi / FELDER
            for u, q in ((-1, .93), (-1, 1.12), (-1, 1.26), (-.93, 1.33), (-.72, 1.375), (-.3, 1.395), (.3, 1.395), (.72, 1.375), (.93, 1.33), (1, 1.26), (1, 1.12), (1, .93)):
                q -= rand * .7 * (1 if q > 1.2 else 0)
                a = 2 * b * i + u * (b - rand / q)
                P.append((q * math.sin(a), y(q) - .003, -q * math.cos(a)))
            g.tube(BR, P, st, 3, **k(.60))


def muscheln(g, n=10):
    """Stilles Wasser: große gerippte Muschelblätter mit welligem Rand umfassen den Schalenfuß"""
    if lmlib.GROB:
        return
    nu, nv = 13, 6
    for i in range(n):
        gross = 1.0 if i % 2 == 0 else .80
        b = math.pi / n * 1.12 * (1 if gross == 1 else .86)
        V = np.zeros((nu, nv, 3))
        for a in range(nu):
            u = a / (nu - 1) * 2 - 1
            for j in range(nv):
                t = j / (nv - 1)
                e = math.sqrt(max(0, 1 - .55 * u * u))
                q = .490 + (.46 * e * gross) * t
                w = u * b * (.45 + .55 * t ** .6)
                rippe = .010 * math.cos(u * 6 * math.pi) * t
                yy = 3.235 + .115 * t + .13 * t * t * e - .020 + rippe - .035 * t ** 4 * (1 + .5 * math.cos(u * 9))
                an = 2 * math.pi * i / n + w
                V[a, j] = (q * math.sin(an), yy - (.012 if gross == 1 else 0), -q * math.cos(an))
        du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1)
        N = np.cross(dv, du)
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
        if N[:, :, 1].mean() > 0:
            N = -N
        UV = np.stack(np.meshgrid(np.linspace(0, .5, nu), np.linspace(0, .4, nv), indexing='ij'), -1)
        g.grid(BR, V, N, UV, **k(.62))
        g.tube(BR, [tuple(V[a, -1]) for a in range(nu)], .013, 3, **k(.45))


def seepocken(g):
    """Stürmische Wogen: krauser Kranz aus Tang und Seepocken am Schalenfuß, als Relief mit unruhigem Rand"""
    if lmlib.GROB:
        return
    nu, nv = 121, 7
    rng = np.random.default_rng(5)
    ph = rng.uniform(0, 6.28, 9)
    V = np.zeros((nu, nv, 3))
    r = np.array(KOERPER)
    for a in range(nu):
        w = 2 * math.pi * a / (nu - 1)
        aus = .30 + .06 * math.sin(11 * w + ph[0]) + .05 * math.sin(23 * w + ph[1]) + .03 * math.sin(37 * w + ph[2])
        for j in range(nv):
            t = j / (nv - 1)
            q = .500 + aus * t
            h = .052 * math.sin(math.pi * min(1, t * 1.05)) * (1 + .9 * math.sin(17 * w + 5 * t + ph[3]) * math.sin(29 * w - 9 * t + ph[4])) + .012 * math.sin(53 * w + 11 * t + ph[5])
            yk = float(np.interp(q, np.r_[.46, r[:, 0]], np.r_[3.20, r[:, 1]]))
            V[a, j] = (q * math.sin(w), yk - max(.0, h) * (1 - t ** 6) + (.004 if j == nv - 1 else 0), -q * math.cos(w))
    du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1)
    du[0] = du[-1] = V[1] - V[-2]
    N = np.cross(dv, du)
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
    N = np.where(N[:, :, 1:2] > 0, -N, N)
    UV = np.stack(np.meshgrid(np.linspace(0, 4, nu), np.linspace(0, .4, nv), indexing='ij'), -1)
    g.grid(BR, V, N, UV, **k(.62))


def mantel(g, P, n=16, von=0.0):
    """fallendes Wasser als Drehkörper: P Halbmesser und Höhen von oben nach unten, v zählt den Weg ab der oberen Kante,
    von schiebt ihn vor (dünner Regen statt geschlossenem Schleier)"""
    A = np.radians(np.linspace(0, 360, n + 1))
    P = np.asarray(P, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    V = np.array([[(q * math.sin(a), y, -q * math.cos(a)) for q, y in P] for a in A])
    N = np.array([[(math.sin(a), 0, -math.cos(a)) for _ in P] for a in A])
    g.grid('Schleier', V, N, np.array([[(a * float(P[:, 0].max()), l + von) for l in L] for a in A]), **N0)


def wasser(g):
    n = 48 if not lmlib.GROB else 24
    ring = lambda r, y: [(x, y, z) for x, z in kreis(r, n)]
    g.poly('Becken', ring(9.14, W_AUSSEN), n=(0, 1, 0), **N0)
    g.poly('Becken', ring(3.24, W_MITTE), n=(0, 1, 0), **N0)
    g.poly('Becken', ring(2.21, W_SCHALE), n=(0, 1, 0), **N0)
    # Schleier vom Schalenrand: v läuft vom Rand nach unten, der Shader zieht daraus Fäden und Tropfen
    # Das Wasser verlässt den Rand mit Schwung und fällt in einer Wurfparabel, unten ist der Schleier gut 40 cm weiter (Nachtfoto)
    mantel(g, [(2.305, 4.10), (2.335, 4.04), (2.40, 3.85), (2.49, 3.35), (2.58, 2.55), (2.67, 1.50), (2.74, .40)], n)
    # Mittelstrahl über der Schale: steigender Kern und zerfallender Mantel
    g.lathe('Strahl', (0, 0), [(.022, 4.10), (.035, 4.6), (.06, 5.1), (.085, 5.45), (.05, 5.72)], 8, **N0)
    mantel(g, [(.05, 5.70), (.12, 5.60), (.19, 5.30), (.27, 4.75), (.34, 4.12)], 14)
    # Randstrahlen in flachem Bogen über den Beckenrand der Mitte, sie werden zum Ende breiter
    m = 19 if not lmlib.GROB else 7
    for i in range(STRAHLEN):
        a = 2 * math.pi * (i + .5) / STRAHLEN
        h, r1 = .92 + .05 * math.sin(i * 2.4), 2.75 + .12 * math.sin(i * 1.7)
        T = np.linspace(0, 1, m)
        R = 8.98 + (r1 - 8.98) * T
        Y = .36 + (.40 - .36) * T + 4 * h * T * (1 - T)
        g.tube('Strahl', [(r * math.sin(a), y, -r * math.cos(a)) for r, y in zip(R, Y)], list((.022 if lmlib.GROB else .011) + .055 * T ** 1.3), 5 if not lmlib.GROB else 3, **N0)


def kollision(g):
    """Ränder als Ringe ohne Deckel, sonst liefe man auf dem Wasser in Randhöhe"""
    for ra, ri, ob, bo in ((9.55, 9.10, .50, -.12), (3.59, 3.22, .48, .05)):
        a, i = kreis(ra, 32), kreis(ri, 32)
        g.band(a, -.4, a, ob)
        g.band(i, bo, i, ob)
        g.band(a, ob, i, ob)
    s, t = kreis(11.05, 32), kreis(9.5, 32)
    g.band(s, -.4, s, .14)
    g.band(s, .14, t, .14)
    g.boden(kreis(9.12, 32), -.12)
    for r, a, b in ((1.98, -.1, .94), (1.25, .94, 2.2), (.60, 2.2, 3.4), (2.30, 3.8, 4.12)):
        g.kol(kreis(r, 16), a, b)


def bauen(gruppen, rand, fuss):
    g = Geo()
    becken(g)
    schaft(g)
    schale(g)
    fuss(g)
    for nm in gruppen:
        g.fig(nm, 0, 0, 0, 0, 1.0, BR)
    for i in range(10):
        g.fig(rand, 0, 0, 0, 36.0 * i + 9, 1.0, BR)
    wasser(g)
    kollision(g)
    return g


def strahler():
    """Unterwasserstrahler in Kränzen zwischen den Becken und am Fuß der Trommel"""
    L = [((x, .45, z), 700.0) for x, z in kreis(5.3, 10)]
    return L + [((x, .55, z), 160.0) for x, z in kreis(2.7, 8)]


def ansichten(ox, oy, oz):
    w = lambda x, y, z: (ox + x, oy + y, oz + z)
    return {'platz': (w(14, 1.7, 10), w(0, 2.3, 0), 45, (215, 40)), 'nah': (w(8, 1.7, 5), w(0, 2.2, 0), 45, (215, 40)), 'unten': (w(3, 1.6, 4), w(0, 3.6, 0), 60, (215, 40)), 'luft': (w(12, 14, 12), w(0, 1, 0), 45, (215, 40))}
