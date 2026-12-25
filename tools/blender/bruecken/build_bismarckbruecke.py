"""Bismarckbrücke (Chausseehausbrücke) über die Weißeritz in Löbtau, 1837: drei Segmentbögen aus Sandstein, stromauf runde
Pfeilervorlagen mit gestuften Hauben und Zyklopenmauerwerk in den Zwickeln, stromab keilförmige Vorlagen und Quader.
Gusseiserne Pfosten mit Rankenfeldern zwischen Postamenten, am südlichen Scheitelpostament das Bismarck-Medaillon.

Quellen: docs/bruecken.md. Fahrbahn, Borde und Gehwege bleiben aus den Kartendaten; Maße aus der gemeinsamen Rückrechnung zweier
Fotos (Rest 1 bis 5 Bildpunkte), Endpunkte aus DOP20.
s läuft vom Ebertplatz nach Osten zur Freiberger Straße, t nach Süden (stromauf).

Aufruf: blender -b -P build_bismarckbruecke.py -- <ausgabe.glb> [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Kit, V, unit, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "bismarckbruecke.glb"
ORIGIN = (-1801.5, 742.3)
AXIS = (.9124, .4094)
up = V(0, 0, 1)
QUADER, RING, LEIBUNG, WERK, SCHAFT = 0, 1, 2, 4, 5   # Bauarten in bridge_stone.gdshader

TS, TN = 7.60, -6.60                    # Ansichtsflächen stromauf (Süd) und stromab (Nord)
XW, XE = -17.95, 19.85                    # Enden der Ansichten
BED = 2.4                               # Gründung: mindestens 0,8 m unter der tiefsten Stelle der Sohle (3,29)
SPRING = 6.27
ARCHES = [(-12.75, 5.50, 9.12), (.95, 6.77, 9.17), (14.2, 5.50, 8.87)]     # Mitte, Halbmesser, Scheitel der Laibung
PIERS = [(-6.27, 1.665), (8.02, 1.515)] # Mitte und halbe Dicke unter den Kämpfern
POSTS = {"L": -17.0, "A": -6.07, "C": .95, "B": 8.0, "E": 19.1}
NORD = {"A": .55, "C": .55, "B": .6}   # Postamente stromab stehen versetzt (DOM1 und zwei Fotos)
BAY = 1.1

k = Kit(60.0)
kol = Kit(1000.0)


def top(s, sg):
    """Oberkante des Gesimses: Gehweg der Kartendatei"""
    return 10.43 - .0053 * (s + 17) if sg > 0 else 10.55 - .0046 * (s + 17)


def post(p, sg):
    return POSTS[p] + (NORD.get(p, 0) if sg < 0 else 0)


def face(sg):
    return TS if sg > 0 else TN


def half(a):
    return math.sqrt(a[1] ** 2 - (SPRING - (a[2] - a[1])) ** 2)


def intrados(s, grow=0.0):
    """Höhe des Bogenrückens (Laibung plus grow) an der Stelle s, None außerhalb"""
    for c, R, y in ARCHES:
        r = R + grow
        if abs(s - c) < math.sqrt(max(r * r - (SPRING - (y - R)) ** 2, 0)):
            return y - R + math.sqrt(r * r - (s - c) ** 2)
    return None


# ----------------------------------------------------------------------------------------------- Bögen und Wände
def barrels():
    n = 30
    for c, R, y in ARCHES:
        cy, h = y - R, half((c, R, y))
        a0 = math.asin(h / R)
        A = [-a0 + 2 * a0 * i / n for i in range(n + 1)]
        P = [(c + R * math.sin(a), cy + R * math.cos(a)) for a in A]
        N = [V(-math.sin(a), 0, -math.cos(a)) for a in A]
        T = [TN, -3.0, .5, 4.0, TS]
        for i in range(n):
            for t0, t1 in zip(T[:-1], T[1:]):
                q = [V(P[i][0], t0, P[i][1]), V(P[i][0], t1, P[i][1]), V(P[i + 1][0], t1, P[i + 1][1]), V(P[i + 1][0], t0, P[i + 1][1])]
                v0, v1 = R * A[i], R * A[i + 1]
                k.quad("elbstein", *q, [N[i], N[i], N[i + 1], N[i + 1]], [(t0, v0), (t1, v0), (t1, v1), (t0, v1)], kind=LEIBUNG, width=0.0, top=9.6, base=4.2, wet=1.0)
        # senkrechte Pfeilerseiten und Widerlager unter den Kämpfern, unten mit Sockelabsatz
        for e in (-1, 1):
            x = c + e * h
            for t0, t1 in zip(T[:-1], T[1:]):
                n1 = V(-e, 0, 0)
                for (x0, z0), (x1, z1), nn in (((x - e * .28, BED), (x - e * .28, 4.95), n1), ((x - e * .28, 4.95), (x, 5.25), unit(n1 + up)), ((x, 5.25), (x, SPRING), n1)):
                    k.quad("elbstein", V(x0, t0, z0), V(x0, t1, z0), V(x1, t1, z1), V(x1, t0, z1), nn, [(t0, z0), (t1, z0), (t1, z1), (t0, z1)], kind=QUADER, width=0.0, top=9.6, base=4.2, wet=1.0)
            # Stirn des Sockelabsatzes in der Ansichtsfläche
            for sg in (-1, 1):
                t = face(sg)
                x0 = x - e * .28
                kw = dict(kind=QUADER, width=0.0, top=9.6, base=4.2, wet=1.0)
                k.quad("elbstein", V(x, t, BED), V(x0, t, BED), V(x0, t, 4.95), V(x, t, 4.95), V(0, sg, 0), [(x, BED), (x0, BED), (x0, 4.95), (x, 4.95)], **kw)
                x2 = c + e * math.sqrt((R + .3) ** 2 - (SPRING - y + R) ** 2)          # hier setzt die Zwickelwand an
                k.quad("elbstein", V(x2, t, BED), V(x, t, BED), V(x, t, SPRING), V(x2, t, SPRING), V(0, sg, 0), [(x2, BED), (x, BED), (x, SPRING), (x2, SPRING)], **kw)
                k.tri("elbstein", [V(x, t, 4.95), V(x0, t, 4.95), V(x, t, 5.25)], [V(0, sg, 0)] * 3, [(x, 4.95), (x0, 4.95), (x, 5.25)], **kw)


def spandrels():
    X = sorted(set([XW, XE] + [round(XW + i * (XE - XW) / 76, 4) for i in range(77)] + [round(c + e * math.sqrt((R + .3) ** 2 - (SPRING - y + R) ** 2), 4) for c, R, y in ARCHES for e in (-1, 1)]))
    for sg in (-1, 1):
        t = face(sg)
        mat = "zyklopen" if sg > 0 else "elbstein"
        for a, b in zip(X[:-1], X[1:]):
            m = (a + b) / 2
            y0 = [intrados(min(max(x, m - (b - a) * .499), m + (b - a) * .499), .3) if intrados(m, .3) is not None else None for x in (a, b)]
            y0 = [SPRING if q is None else q for q in y0] if intrados(m, .3) is not None else [BED, BED]
            y1 = [top(x, sg) - .20 for x in (a, b)]
            k.quad(mat, V(a, t, y0[0]), V(b, t, y0[1]), V(b, t, y1[1]), V(a, t, y1[0]), V(0, sg, 0), [(a, y0[0]), (b, y0[1]), (b, y1[1]), (a, y1[0])], kind=QUADER, width=0.0, top=y1[0], base=4.2, wet=1.0)
        # Zwickel unter der letzten Lagerfuge jedes Bogens
        for c, R, y in ARCHES:
            h, cy = half((c, R, y)), y - R
            h3 = math.sqrt((R + .32) ** 2 - (SPRING - cy) ** 2)
            for e in (-1, 1):
                P = [(c + e * h, SPRING - .03), (c + e * h3, SPRING - .03), (c + e * h * (R + .32) / R, cy + (SPRING - cy) * (R + .32) / R + .04), (c + e * h, SPRING + .05)]
                k.quad("elbstein", *[V(x, t - sg * .012, z) for x, z in P], V(0, sg, 0), P, kind=QUADER, width=0.0, top=10.2, base=4.2, wet=1.0)
        # Stirnseiten der Widerlager
        for x, e in ((XW, -1), (XE, 1)):
            k.quad("elbstein", V(x, t, 8.0), V(x, t - sg * .8, 8.0), V(x, t - sg * .8, top(x, sg) - .2), V(x, t, top(x, sg) - .2), V(e, 0, 0), [(0, 8), (.8, 8), (.8, 10.2), (0, 10.2)], kind=QUADER, width=0.0, top=10.2, base=8)


def stone(mat, c, ax, ay, az, i, out, ch=.03, topy=None):
    """Werkstein: Quader mit gefaster Vorderkante; ax längs, az hoch, ay zeigt nach außen; i gibt ihm einen eigenen Farbton"""
    F = [c + ay + sx * ax * (1 - ch / np.linalg.norm(ax)) + sz * az * (1 - ch / np.linalg.norm(az)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    G = [c + ay - unit(ay) * ch + sx * ax + sz * az for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    H = [c - ay + sx * ax + sz * az for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lx, lz, ld = np.linalg.norm(ax), np.linalg.norm(az), 2 * np.linalg.norm(ay) - ch
    u0 = 1.35 * i + .67
    uv = [(u0 - lx, -lz), (u0 + lx, -lz), (u0 + lx, lz), (u0 - lx, lz)]
    kw = dict(kind=WERK, width=0.0, top=topy if topy is not None else float((c + az)[2]) + .3, base=4.2, wet=1.0)
    n = unit(ay)
    k.quad(mat, *F, n, uv, **kw)
    N = [unit(-az), unit(ax), unit(az), unit(-ax)]
    for q in range(4):
        w = (q + 1) % 4
        k.quad(mat, G[q], G[w], F[w], F[q], unit(n + N[q]), [uv[q], uv[w], uv[w], uv[q]], **kw)
        # Seiten in wahrer Tiefe abgewickelt: oben und unten in v, links und rechts um die Mitte des Steins, sonst liefe eine Stoßfuge des Stoffs über die Ecke
        if q % 2 == 0:
            tief = -ld if q == 0 else ld
            su = [(uv[q][0], uv[q][1] + tief), (uv[w][0], uv[w][1] + tief), uv[w], uv[q]]
        else:
            e = ld / 2 if q == 1 else -ld / 2
            su = [(u0 + e, uv[q][1]), (u0 + e, uv[w][1]), (u0 - e, uv[w][1]), (u0 - e, uv[q][1])]
        k.quad(mat, H[q], H[w], G[w], G[q], N[q], su, **kw)


def rings():
    """stromauf einzeln vortretende, bossierte Bogensteine, stromab ein glatter Bogenring"""
    i = 0
    for ci, (c, R, y) in enumerate(ARCHES):
        cy, h = y - R, half((c, R, y))
        a0 = math.asin(h / R)
        n = int(round(2 * a0 * R / .40)) | 1
        for j in range(n):
            a = -a0 + 2 * a0 * (j + .5) / n
            d = .43 + (.09 if j % 2 else 0) + .03 * math.sin(j * 7.3)
            rad, tan = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a))
            m = V(c, TS, cy) + rad * (R + d / 2 - .002)
            i += 1
            stone("elbstein", m, tan * (a0 * R / n - .008), V(0, .075 + .012 * math.sin(j * 3.1), 0), rad * d / 2, i, 1, .035)
        # Rückwand hinter den Fugen
        for w, dd, t, mat in ((1, .44, TS + .012, "elbstein"), (-1, .46, TN - .05, "elbstein")):
            N = 30
            for j in range(N):
                a, b = (-a0 + 2 * a0 * z / N for z in (j, j + 1))
                p = lambda f, r, tt: V(c + r * math.sin(f), tt, cy + r * math.cos(f))
                k.quad(mat, p(a, R, t), p(b, R, t), p(b, R + dd, t), p(a, R + dd, t), V(0, w, 0), [(R * a, 0), (R * b, 0), (R * b, dd), (R * a, dd)], kind=RING, width=dd, top=9.6, base=4.2, wet=1.0)
                if w < 0:
                    ra, rb = V(math.sin(a), 0, math.cos(a)), V(math.sin(b), 0, math.cos(b))
                    k.quad(mat, p(a, R + dd, t), p(b, R + dd, t), p(b, R + dd, TN), p(a, R + dd, TN), [ra, rb, rb, ra], [(R * a, 0), (R * b, 0), (R * b, .05), (R * a, .05)], kind=WERK, width=0.0, top=9.6, base=4.2)
                k.quad(mat, p(a, R, t), p(b, R, t), p(b, R, face(w)), p(a, R, face(w)), [-V(math.sin(z), 0, math.cos(z)) for z in (a, b, b, a)], [(R * a, 0), (R * b, 0), (R * b, .05), (R * a, .05)], kind=WERK, width=0.0, top=9.6, base=4.2)
        # Schlusssteine
        if ci != 1:
            stone("elbstein", V(c, TS + .06, y + .24), V(.32, 0, 0), V(0, .11, 0), V(0, 0, .26), 300 + ci, 1)
            stone("elbstein", V(c, TS + .06, y + .62), V(.72, 0, 0), V(0, .13, 0), V(0, 0, .13), 310 + ci, 1)
            stone("elbstein", V(c, TS + .06, y + .80), V(.52, 0, 0), V(0, .09, 0), V(0, 0, .06), 312 + ci, 1)
        stone("elbstein", V(c, TN - .06, y + .30), V(.24, 0, 0), V(0, -.13, 0), V(0, 0, .34), 320 + ci, -1)
        stone("elbstein", V(c, TN - .06, y + .69), V(.30, 0, 0), V(0, -.17, 0), V(0, 0, .06), 330 + ci, -1)


# --------------------------------------------------------------------------------------------------- Vorlagen
def revolve(mat, c, prof, a0, a1, n, kinds):
    """Drehkörper um die Senkrechte durch c; prof: (Halbmesser, Höhe), kinds je Abschnitt"""
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    L = 0.0
    for j in range(len(prof) - 1):
        (r0, y0), (r1, y1) = prof[j], prof[j + 1]
        dl = math.hypot(r1 - r0, y1 - y0)
        nr, ny = (y1 - y0) / dl, -(r1 - r0) / dl
        for i in range(n):
            q, N = [], []
            for a, r, y in ((A[i], r0, y0), (A[i + 1], r0, y0), (A[i + 1], r1, y1), (A[i], r1, y1)):
                q.append(V(c[0] + r * math.cos(a), c[1] + r * math.sin(a), y))
                N.append(unit(V(nr * math.cos(a), nr * math.sin(a), ny)))
            rm = 1.62
            k.quad(mat, *q, N, [(rm * A[i], y0 if kinds[j] == SCHAFT else L), (rm * A[i + 1], y0 if kinds[j] == SCHAFT else L), (rm * A[i + 1], y1 if kinds[j] == SCHAFT else L + dl), (rm * A[i], y1 if kinds[j] == SCHAFT else L + dl)],
                   kind=kinds[j], width=0.0, top=prof[-1][1], base=4.3, wet=1.0)
        L += dl


def cutwaters():
    for i, (c, _) in enumerate(PIERS):
        s = POSTS["AB"[i]]
        z = V(s, TS + .35, 0)
        prof = [(2.02, BED), (2.02, 4.72), (1.94, 4.80), (1.94, 5.00), (1.68, 5.27), (1.62, 5.33), (1.62, 6.42), (1.68, 6.47), (1.80, 6.55), (1.84, 6.60), (1.84, 6.74), (1.80, 6.78), (1.38, 7.08), (1.30, 7.10), (1.30, 7.20), (1.26, 7.23), (.98, 7.42),
                (.95, 7.44), (.95, 7.53), (.90, 7.56), (.66, 7.80), (.52, 8.02), (.44, 8.28), (.40, 8.50)]
        kinds = [SCHAFT, WERK, WERK, WERK, WERK, SCHAFT] + [WERK] * 17
        revolve("elbstein", z, prof[:7], -.22, math.pi + .22, 32, kinds[:6])
        revolve("elbstein", z, prof[6:], -.22, math.pi + .22, 32, kinds[6:])
        # Lisene mit Wappenschild und Schriftblock
        t = TS
        stone("elbstein", V(s, t + .30, 8.72), V(.46, 0, 0), V(0, .30, 0), V(0, 0, .30), 400 + i, 1)
        R = [(-.40, 8.94), (.40, 8.94), (.40, 8.42), (.34, 8.16), (.20, 7.94), (0, 7.76), (-.20, 7.94), (-.34, 8.16), (-.40, 8.42)]
        P = [V(s + x, t + .60, y) for x, y in R]
        k.poly("elbstein", P, V(0, 1, 0), V(1, 0, 0), up, kind=WERK, width=0.0, top=9.0, base=4.3)
        for a in range(len(P)):
            p, q = P[a], P[(a + 1) % len(P)]
            n = unit(np.cross(q - p, V(0, 1, 0)))
            n = n if n @ (p - V(s, t + .6, 8.5)) > 0 else -n
            k.quad("elbstein", p - V(0, .5, 0), q - V(0, .5, 0), q, p, n, kind=WERK, width=0.0, top=9.0, base=4.3)
        stone("elbstein_dunkel", V(s, t + .30, 9.24), V(.65, 0, 0), V(0, .36, 0), V(0, 0, .24), 410 + i, 1)
        stone("elbstein_dunkel", V(s, t + .32, 9.53), V(.71, 0, 0), V(0, .40, 0), V(0, 0, .055), 420 + i, 1)
        for x in (-.30, 0, .30):
            stone("elbstein_dunkel", V(s + x, t + .66, 9.26), V(.11, 0, 0), V(0, .035, 0), V(0, 0, .13), 430 + i, 1, .012)
        stone("elbstein", V(s, t + .20, 9.86), V(.55, 0, 0), V(0, .22, 0), V(0, 0, .28), 440 + i, 1)
        # stromab: Keil mit Pyramidenhaube
        w, d0, d1 = 1.58, .75, 2.35
        O = lambda g: [(-w - g, 0), (-w - g, d0), (0, d1 + g * 1.4), (w + g, d0), (w + g, 0)]
        lev = [(.26, BED), (.26, 5.00), (0, 5.26), (0, 6.80), (.08, 6.86), (.08, 7.00)]
        for (g0, y0), (g1, y1) in zip(lev[:-1], lev[1:]):
            A, B = O(g0), O(g1)
            u = 0.0
            for j in range(4):
                p = [V(c + A[j][0], TN - A[j][1], y0), V(c + A[j + 1][0], TN - A[j + 1][1], y0), V(c + B[j + 1][0], TN - B[j + 1][1], y1), V(c + B[j][0], TN - B[j][1], y1)]
                L = float(np.linalg.norm(p[1] - p[0]))
                n = np.cross(p[1] - p[0], p[3] - p[0])
                n = unit(n if n @ ((p[0] + p[1]) / 2 - V(c, TN - .6, (y0 + y1) / 2)) > 0 else -n)
                kd = QUADER if y1 - y0 > .5 else WERK
                k.quad("elbstein", *p, n, [(u, y0), (u + L, y0), (u + L, y1), (u, y1)], kind=kd, width=0.0, top=7.0, base=4.2, wet=1.0)
                u += L
        P = [V(c + x, TN - y, 7.0) for x, y in O(.08)]
        S = V(c, TN, 8.62)
        for j in range(4):
            n = np.cross(P[j + 1] - P[j], S - P[j])
            n = unit(n if n[2] > 0 else -n)
            b = unit(P[j + 1] - P[j])
            k.poly("elbstein_dunkel", [P[j], P[j + 1], S], n, b, np.cross(n, b), kind=WERK, width=0.0, top=8.7, base=6.5)


# ----------------------------------------------------------------------------------------------------- Gesims
def cornice():
    for sg in (-1, 1):
        t = face(sg)
        prof = [(-.30, .0), (-.30, .02), (.20, .025), (.235, .01), (.24, -.02), (.24, -.10), (.20, -.13), (.10, -.19), (.0, -.21)]
        R = [XW + (XE - XW) * i / 28 for i in range(29)]
        k.sweep("elbstein_gesims", [[V(s, t + sg * x, top(s, sg) + y) for x, y in (prof if sg > 0 else prof[::-1])] for s in R], WERK, closed=False, flip=1.0, u=R, top=[top(s, sg) + .03 for s in R])
        n = int((XE - XW) / 1.05)
        for i in range(n + 1):
            s = XW + .3 + (XE - XW - .6) * i / n
            if any(abs(s - POSTS[p]) < q for p, q in (("A", .85), ("B", .85), ("C", 1.1))) and sg > 0:
                continue
            stone("elbstein", V(s, t + sg * .07, top(s, sg) - .30), V(.10, 0, 0), V(0, sg * .11, 0), V(0, 0, .095), 500 + i, sg, .02)
        # Verkröpfungen unter den Postamenten
        for p, w in (("A", .74), ("B", .74), ("C", 1.10)):
            if sg < 0:
                w = .72
            s = post(p, sg)
            stone("elbstein_gesims", V(s, t + sg * .20, top(s, sg) - .055), V(w, 0, 0), V(0, sg * .24, 0), V(0, 0, .085), 540, sg, .02)
            stone("elbstein", V(s, t + sg * .14, top(s, sg) - .19), V(w - .08, 0, 0), V(0, sg * .20, 0), V(0, 0, .05), 550, sg, .02)
    # Scheitel stromauf: breite Vorlage zwischen Bogen und Gesims
    s, y = POSTS["C"], ARCHES[1][2]
    a, b = y + .10, top(s, 1) - .24
    stone("elbstein", V(s, TS + .06, (a + b) / 2), V(.82, 0, 0), V(0, .13, 0), V(0, 0, (b - a) / 2), 600, 1)
    for e in (-1, 1):
        stone("elbstein", V(s + e * .62, TS + .10, (a + b) / 2 + .02), V(.17, 0, 0), V(0, .16, 0), V(0, 0, (b - a) / 2 - .02), 602 + e, 1)
    stone("elbstein", V(s, TS + .08, y + .28), V(.33, 0, 0), V(0, .20, 0), V(0, 0, .34), 606, 1)


# ------------------------------------------------------------------------------------------------ Postamente
def pedestal(s, sg, w, end=False):
    t = face(sg) - sg * .06
    y = top(s, sg) + .02
    d = .31
    kw = [("elbstein_dunkel", .0, .26, w + .05, d + .05), ("elbstein", .26, 1.06, w, d), ("elbstein_dunkel", 1.06, 1.13, w + .03, d + .03), ("elbstein_dunkel", 1.13, 1.28, w + .09, d + .09)]
    for i, (m, a, b, x, z) in enumerate(kw):
        # rundum gefast: zwei Schalen, je eine nach außen und zur Straße
        for e in (-1, 1):
            stone(m, V(s, t + e * z / 2, y + (a + b) / 2), V(x, 0, 0), V(0, e * z / 2, 0), V(0, 0, (b - a) / 2), 700 + int(s * 3) + i, e, .018)
    if end:
        return y + 1.28
    # vertiefter Spiegel: aufgesetzter Rahmen
    for e in (-1, 1):
        for cx, cy, hx, hy in ((0, .97, w - .10, .035), (0, .35, w - .10, .035), (-(w - .12), .66, .035, .30), (w - .12, .66, .035, .30)):
            stone("elbstein", V(s + cx, t + e * (d + .012), y + cy), V(hx, 0, 0), V(0, e * .016, 0), V(0, 0, hy), 720 + int(s * 3), e, .008)
    return y + 1.28


def gable(s, sg, w, y):
    """flache Giebelverdachung mit Aufsatz"""
    t = face(sg) - sg * .06
    P = [(-w - .06, 0), (w + .06, 0), (w + .06, .05), (.17, .20), (-.17, .20), (-w - .06, .05)]
    A = [[V(s + x, t + e * .37, y + z) for x, z in P] for e in (-1, 1)]
    for e, Q in zip((-1, 1), A):
        k.poly("elbstein_dunkel", Q, V(0, e, 0), V(1, 0, 0), up, kind=WERK, width=0.0, top=y + .2, base=y - 1.3)
    for i in range(6):
        a, b = i, (i + 1) % 6
        n = V(P[b][1] - P[a][1], 0, -(P[b][0] - P[a][0]))
        k.quad("elbstein_dunkel", A[0][a], A[0][b], A[1][b], A[1][a], unit(n), [(P[a][0], 0), (P[b][0], 0), (P[b][0], .7), (P[a][0], .7)], kind=WERK, width=0.0, top=y + .2, base=y - 1.3)
    for e in (-1, 1):
        stone("elbstein_dunkel", V(s, t + e * .12, y + .25), V(.13, 0, 0), V(0, e * .12, 0), V(0, 0, .06), 760, e, .015)


HEAD = [(1740, 178), (1660, 200), (1610, 260), (1590, 340), (1610, 420), (1650, 490), (1640, 560), (1560, 610), (1520, 700), (1560, 760), (1700, 808), (1800, 815), (1910, 770), (1990, 690), (1960, 650), (1890, 600), (1880, 560), (1900, 540), (1925, 500), (1915, 470), (1945, 455),
        (1955, 430), (1925, 420), (1955, 400), (1950, 385), (1925, 345), (1935, 310), (1915, 270), (1880, 220), (1810, 185)]
COLLAR = [(1650, 497), (1880, 556), (1888, 632), (1636, 562)]


def medallion(c, r, n):
    """Bronzemedaillon: Rahmenwulst und flaches Kopfrelief nach rechts; c Mitte, n Blickrichtung zum Betrachter"""
    right = unit(np.cross(up, n))
    f = r * .82 / 352
    H = np.array([((x - 1762) * f, (482 - y) * f) for x, y in HEAD])
    C = np.array([((x - 1762) * f, (482 - y) * f) for x, y in COLLAR])

    def dist(P, x, y):
        a, b = P, np.roll(P, -1, 0)
        d = b - a
        g = np.clip(((x - a[:, 0]) * d[:, 0] + (y - a[:, 1]) * d[:, 1]) / (d ** 2).sum(1), 0, 1)
        q = np.hypot(a[:, 0] + d[:, 0] * g - x, a[:, 1] + d[:, 1] * g - y).min()
        ins = (((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) + a[:, 0])).sum() % 2
        return q if ins else -q

    def h(x, y):
        q = math.hypot(x, y)
        z = 0.0
        d = dist(H, x, y)
        if d > 0:
            z = .016 * (1 - math.exp(-d / .012))
            z += .003 * math.sin((x * 1.2 + y * .5) * 420) * (1 if x < -.02 * r / .21 and y > .1 * r else 0) * min(d / .01, 1)
        if dist(C, x, y) > 0:
            z += .004
        for (ex, ey, er, ea) in ((1770, 415, 42, .005), (1925, 372, 18, -.004), (1850, 470, 60, .003)):
            z += ea * math.exp(-(((x - (ex - 1762) * f) ** 2 + (y - (482 - ey) * f) ** 2) / (er * f) ** 2))
        if q > r * .82:
            z = .010 + .012 * math.sin(min((q - r * .82) / (r * .18), 1) * math.pi)
        return z
    m, na = 34, 64
    ring = [r * math.sqrt(i / m) if i < m * .55 else r * (.7416 + .2584 * (i - m * .55) / (m * .45)) for i in range(m + 1)]
    G = [[None] * na for _ in ring]
    for i, q in enumerate(ring):
        for a in range(na):
            x, y = q * math.cos(2 * math.pi * a / na), q * math.sin(2 * math.pi * a / na)
            e = .0015
            z = h(x, y)
            nn = unit(n - right * (h(x + e, y) - z) / e * .8 - up * (h(x, y + e) - z) / e * .8)
            G[i][a] = (c + right * x + up * y + n * z, nn, (x, y))
    for i in range(m):
        for a in range(na):
            b = (a + 1) % na
            q = [G[i][a], G[i + 1][a], G[i + 1][b], G[i][b]]
            if i == 0:
                k.tri("bronze", [q[0][0], q[1][0], q[2][0]], [q[0][1], q[1][1], q[2][1]], [q[0][2], q[1][2], q[2][2]], kind=S_RAIL, width=.4)
            else:
                k.quad("bronze", *[z[0] for z in q], [z[1] for z in q], [z[2] for z in q], kind=S_RAIL, width=.4)
    for a in range(na):
        b = (a + 1) % na
        p, q = G[m][a][0], G[m][b][0]
        k.quad("bronze", p - n * .03, q - n * .03, q, p, [unit(p - c), unit(q - c), unit(q - c), unit(p - c)], kind=S_RAIL, width=.05)


def crown(sg):
    """Scheitelpostament stromauf mit rundem Aufsatz und Voluten"""
    s = POSTS["C"]
    t = face(sg) - sg * .06
    y = pedestal(s, sg, .98)
    # Mittelvorlage mit Kehle zur Straße und zum Fluss
    for e in (-1, 1):
        for a, b, x, z, m in ((.0, .30, .52, .43, "elbstein_dunkel"), (.30, .86, .49, .38, "elbstein"), (.86, .96, .53, .46, "elbstein_dunkel"), (.96, 1.12, .46, .41, "elbstein_dunkel"), (1.12, 1.28, .52, .44, "elbstein_dunkel")):
            stone(m, V(s, t + e * z / 2, y - 1.28 + (a + b) / 2), V(x, 0, 0), V(0, e * z / 2, 0), V(0, 0, (b - a) / 2), 780, e, .018)
    A = [(-.98, 0), (.98, 0), (.98, .14), (.88, .11), (.76, .13), (.36, .36), (.35, .44)]
    n = 14
    A += [(.30 * math.cos(math.pi * i / n) if 0 < i < n else (.30 if i == 0 else -.30), .42 + .24 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    A += [(-.35, .44), (-.36, .36), (-.76, .13), (-.88, .11), (-.98, .14)]
    Q = [[V(s + x, t + e * .20, y + z) for x, z in A] for e in (-1, 1)]
    for e, q in zip((-1, 1), Q):
        for w in kit._ears(q, V(0, e, 0)):
            k.poly("elbstein", w, V(0, e, 0), V(1, 0, 0), up, kind=WERK, width=0.0, top=y + .4, base=y - 1.3)
    for i in range(len(A)):
        a, b = A[i], A[(i + 1) % len(A)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-6:
            continue
        j = (i + 1) % len(A)
        k.quad("elbstein_dunkel", Q[0][i], Q[0][j], Q[1][j], Q[1][i], V((b[1] - a[1]) / L, 0, -(b[0] - a[0]) / L), [(0, 0), (L, 0), (L, .4), (0, .4)], kind=WERK, width=0.0, top=y + .5, base=y - 1.3)
    for e in (-1, 1):
        for w in (-1, 1):       # vertiefte Dreiecke der Voluten: aufgesetzte Leisten
            P = [V(s + w * .74, t + e * .205, y + .055), V(s + w * .40, t + e * .205, y + .055), V(s + w * .40, t + e * .205, y + .27)]
            for a, b in zip(P, P[1:] + P[:1]):
                k.tube("elbstein_dunkel", [a, b], .015, 6, WERK)
    medallion(V(s, t - sg * .212, y + .37), .215, V(0, -sg, 0))


def pedestals():
    for sg in (-1, 1):
        for p in "AB":
            gable(post(p, sg), sg, .62, pedestal(post(p, sg), sg, .62))
        if sg > 0:
            crown(sg)
        else:
            gable(post("C", sg), sg, .62, pedestal(post("C", sg), sg, .62))
        for p in "LE":
            pedestal(POSTS[p], sg, .42, True)


# -------------------------------------------------------------------------------------------------- Geländer
def spiral(c, r0, a0, turns, sgn, n=11):
    """Volute: von außen nach innen eingerollt"""
    o = []
    for i in range(n + 1):
        f = i / n
        r = r0 * (1 - .72 * f)
        a = a0 + sgn * turns * 2 * math.pi * f
        o.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return o


def railing(L=BAY):
    """Pfosten aus Gusseisen mit Kugel, dazwischen geschmiedete Ranken in zwei Halbfeldern"""
    r = Kit(1000.0)
    m = "gelaender"
    # Pfosten
    for a, b, w in ((.0, .025, .10), (.025, .06, .075), (.06, .30, .048), (.30, .34, .058), (.34, .62, .036), (.62, .66, .048), (.66, 1.02, .036), (1.02, 1.06, .046), (1.06, 1.22, .042), (1.22, 1.27, .056)):
        s = [[V(w * math.cos(math.pi / 8 + q * math.pi / 4), w * math.sin(math.pi / 8 + q * math.pi / 4), z) for q in range(8)] for z in (a, b)]
        r.sweep(m, s, S_RAIL, caps=(False, True))
    ball = [(.0, 1.27), (.026, 1.275), (.026, 1.29), (.042, 1.31), (.048, 1.335), (.042, 1.36), (.026, 1.378), (.0, 1.385)]
    for (r0, y0), (r1, y1) in zip(ball[:-1], ball[1:]):
        for q in range(10):
            a, b = 2 * math.pi * q / 10, 2 * math.pi * (q + 1) / 10
            P = [V(R * math.cos(z), R * math.sin(z), y) for z, R, y in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))]
            n = [unit(p - V(0, 0, 1.33)) for p in P]
            if r0 < 1e-6:
                r.tri(m, [P[0], P[2], P[3]], [n[0], n[2], n[3]], [(0, 0)] * 3, kind=S_RAIL)
            elif r1 < 1e-6:
                r.tri(m, [P[0], P[1], P[2]], [n[0], n[1], n[2]], [(0, 0)] * 3, kind=S_RAIL)
            else:
                r.quad(m, *P, n, kind=S_RAIL)
    # Holme
    for y, h, d in ((1.20, .012, .020), (1.05, .009, .014), (.37, .009, .014), (.18, .011, .016)):
        r.box(m, V(L / 2, 0, y), V(L / 2, 0, 0), V(0, d, 0), V(0, 0, h), S_RAIL)

    def flat(p, w=.0075):
        r.tube(m, [V(x, 0, y) for x, y in p], w, 5, S_RAIL)

    # Mittelstab bis über den Holm, mit Knauf
    r.tube(m, [V(L / 2, 0, .12), V(L / 2, 0, 1.26)], .010, 6, S_RAIL)
    for y, w in ((.17, .020), (.62, .018), (1.265, .024)):
        r.tube(m, [V(L / 2, 0, y - .02), V(L / 2, 0, y), V(L / 2, 0, y + .02)], w, 6, S_RAIL)
    for h in (0, 1):
        x0 = L / 2 * h + (.036 if h == 0 else .01)
        x1 = L / 2 * (h + 1) - (.01 if h == 0 else .036)
        c, w = (x0 + x1) / 2, (x1 - x0) / 2
        # großer Bogen mit eingerollten Enden
        arc = [(c + w * math.cos(a), .84 + .20 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
        flat(spiral((x1 - .060, .815), .060, .35, 1.25, -1)[::-1] + arc + spiral((x0 + .060, .815), .060, math.pi - .35, 1.25, 1))
        # Leier: zwei gespiegelte Ranken, oben nach außen, unten nach außen eingerollt
        for e in (-1, 1):
            up_ = spiral((c + e * .075, .665), .055, math.pi / 2 + e * (math.pi / 2), 1.2, -e)
            lo = spiral((c + e * .095, .450), .048, -math.pi / 2 - e * .9, 1.2, e)
            mid = [(c + e * .020, .60), (c + e * .050, .53), (c + e * .085, .485)]
            flat(up_[::-1] + mid[:2] + lo)
        # Mittelstab des Halbfelds mit Rosette und Spitze
        r.tube(m, [V(c, 0, .30), V(c, 0, 1.12)], .007, 5, S_RAIL)
        for y, q in ((1.135, .017), (.88, .020), (.29, .015)):
            r.tube(m, [V(c, 0, y - .022), V(c, 0, y), V(c, 0, y + .022)], q, 6, S_RAIL)
        for a in range(5):
            f = 2 * math.pi * a / 5 + .3
            r.box(m, V(c + .022 * math.cos(f), 0, .88 + .022 * math.sin(f)), V(.016 * math.cos(f), 0, .016 * math.sin(f)), V(0, .010, 0), V(-.009 * math.sin(f), 0, .009 * math.cos(f)), S_RAIL)
    r.quad("gelaender_fern", V(0, 0, .18), V(L, 0, .18), V(L, 0, 1.20), V(0, 0, 1.20), V(0, 1, 0), [(0, .18), (L, .18), (L, 1.20), (0, 1.20)])
    return r


# ------------------------------------------------------------------------------------------- Nachbarbrücke
# Straßenbrücke von 2015 unmittelbar stromab: Betonplatte mit gerillter Kappe, helles Füllstabgeländer, zwei Wandpfeiler
# mit Natursteinfuß und Betonkopf
NB = {1: (-10.31, [(-22.7, 9.65), (-20.79, 9.73), (-14.47, 9.89), (28.9, 9.12)]), -1: (-22.38, [(-22.7, 9.67), (-20.72, 9.74), (-14.55, 9.90), (28.7, 9.11)])}


def ny(s, sg):
    T = NB[sg][1]
    return float(np.interp(s, [q[0] for q in T], [q[1] for q in T])) + .15


def neighbour():
    a, b = -17.0, 20.0
    R = [a + (b - a) * i / 14 for i in range(15)]
    for sg in (-1, 1):
        t = NB[sg][0]
        sec = [(-.32, .0), (-.32, .03), (-.02, .035), (.02, .01), (.02, -.72), (.0, -.74), (-.26, -.74), (-.28, -.70)]
        P = [[V(s, t + sg * x, ny(s, sg) + y) for x, y in sec] for s in R]
        for j in range(len(sec) - 1):
            k.sweep("kappe_rille" if j == 3 else "kappe", [[q[j], q[j + 1]] for q in P], 3, closed=False, flip=sg, u=R, top=[q[3][2] for q in P])
    # Untersicht: Platte mit abgeschrägten Rändern
    X = [(-22.10, -.70), (-20.9, -1.15), (-11.8, -1.15), (-10.59, -.70)]
    for i in range(14):
        for (t0, y0), (t1, y1) in zip(X[:-1], X[1:]):
            f = lambda s, t, y: V(s, t, ny(s, -1) + (ny(s, 1) - ny(s, -1)) * (t + 22.38) / 12.07 + y)
            n = V(0, y1 - y0, -(t1 - t0))
            k.quad("beton_alt", f(R[i], t0, y0), f(R[i + 1], t0, y0), f(R[i + 1], t1, y1), f(R[i], t1, y1), unit(n), [(R[i], t0), (R[i + 1], t0), (R[i + 1], t1), (R[i], t1)], kind=3, width=2.0, top=11.0, base=4.3)
    for c in (-6.2, 7.7):
        for z0, z1, w, g, m, kd in ((BED, 6.9, .62, .0, "bruchstein_grau", QUADER), (6.9, 8.55, .62, .0, "beton_hell", 1)):
            O = [(c - w, -10.9), (c, -9.9 + g), (c + w, -10.9), (c + w, -21.8), (c, -22.8 - g), (c - w, -21.8)]
            top_ = [min(z1, 8.55)] * 6
            if z1 > 8:
                top_ = [8.6, 7.9, 8.6, 8.6, 7.9, 8.6]       # Kopf fällt zur Nase ab
            u = 0.0
            for j in range(6):
                p, q = O[j], O[(j + 1) % 6]
                L = math.hypot(q[0] - p[0], q[1] - p[1])
                n = V(q[1] - p[1], -(q[0] - p[0]), 0) / L
                n = n if n @ V((p[0] + q[0]) / 2 - c, (p[1] + q[1]) / 2 + 16.35, 0) > 0 else -n
                k.quad(m, V(*p, z0), V(*q, z0), V(*q, top_[(j + 1) % 6]), V(*p, top_[j]), n, [(u, z0), (u + L, z0), (u + L, top_[(j + 1) % 6]), (u, top_[j])], kind=kd, width=0.0 if kd == QUADER else 1.6, top=8.6, base=4.2, wet=1.0)
                u += L
            for tri in ((0, 1, 2), (3, 4, 5)):
                P = [V(*O[j], top_[j]) for j in tri]
                n = unit(np.cross(P[1] - P[0], P[2] - P[0]))
                k.poly(m, P, n if n[2] > 0 else -n, V(1, 0, 0), V(0, 1, 0), kind=1, width=1.0, top=8.7, base=4.2)
    # Widerlagerwände, dazwischen und daneben die Ufermauer mit Abdeckplatten
    for x, e in ((-15.6, 1), (18.6, -1)):
        k.quad("bruchstein_grau", V(x, -22.38, BED), V(x, -10.31, BED), V(x, -10.31, 9.2), V(x, -22.38, 9.2), V(e, 0, 0), [(0, BED), (12, BED), (12, 9.2), (0, 9.2)], kind=QUADER, width=0.0, top=9.2, base=4.2, wet=1.0)
    for P, y, dep in WALLS:
        for p, q in zip(P[:-1], P[1:]):
            d = V(q[0] - p[0], q[1] - p[1], 0)
            L = float(np.linalg.norm(d))
            n = V(-d[1], d[0], 0) / L
            n = n if n[0] * (1 if p[0] < 0 else -1) > 0 else -n
            a_, b_ = V(*p, 0), V(*q, 0)
            k.quad("bruchstein_grau", a_ + up * BED, b_ + up * BED, b_ + up * (y - .16), a_ + up * (y - .16), n, [(0, BED), (L, BED), (L, y - .16), (0, y - .16)], kind=QUADER, width=0.0, top=y, base=4.2, wet=1.0)
            c = (a_ + b_) / 2 - n * (dep / 2 - .05) + up * (y - .08)
            k.box("beton_hell", c, d / 2, n * (dep / 2 + .05), up * .08, 1)


# Ufermauern: Grundriss, Oberkante, Tiefe der Abdeckung
WALLS = [([(-15.8, -6.6), (-15.6, -10.31)], 10.02, 3.6), ([(18.7, -6.6), (18.6, -10.31)], 9.55, 2.4), ([(-15.6, -22.38), (-14.4, -24.3)], 9.75, 1.6), ([(18.87, 7.6), (19.1, 9.4)], 9.95, .9)]


def white_rail(L=2.0):
    r = Kit(1000.0)
    m = "gelaender_weiss"
    r.box(m, V(L / 2, 0, 1.08), V(L / 2, 0, 0), V(0, .04, 0), V(0, 0, .025), S_RAIL)
    for y in (.93, .13):
        r.box(m, V(L / 2, 0, y), V(L / 2, 0, 0), V(0, .02, 0), V(0, 0, .015), S_RAIL)
    r.box(m, V(0, 0, .53), V(.03, 0, 0), V(0, .03, 0), V(0, 0, .53), S_RAIL)
    r.box(m, V(0, 0, .01), V(.09, 0, 0), V(0, .07, 0), V(0, 0, .01), S_RAIL)
    for i in range(1, 15):
        r.box(m, V(L * i / 15, 0, .53), V(.006, 0, 0), V(0, .020, 0), V(0, 0, .39), S_RAIL)
    return r


def runs():
    """Geländerstrecken je Seite zwischen den Postamenten"""
    o = []
    for sg in (-1, 1):
        w = {"A": .62, "B": .62, "C": .98 if sg > 0 else .62, "L": .42, "E": .42}
        for a, b in zip("LACB", "ACBE"):
            o.append((sg, post(a, sg) + w[a] + .03, post(b, sg) - w[b] - .03))
    return o


def reihen():
    o = []
    for sg, a, b in runs():
        n = max(int(round((b - a) / BAY)), 1)
        t = abs(face(sg)) - .06
        for i in range(n):
            s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            o.append([sg, round(s0, 3), round(t, 3), round(top(s0, sg) + .02, 3), round(s1, 3), round(t, 3), round(top(s1, sg) + .02, 3)])
        # Abschlusspfosten am rechten Ende
        p = V(b, sg * t, top(b, sg) + .02)
        k.box("gelaender", p + up * .62, V(.022, 0, 0), V(0, .022, 0), up * .62, S_RAIL)
    w = []
    for sg in (-1, 1):
        t = abs(NB[sg][0]) - sg * -.16 if sg > 0 else abs(NB[sg][0]) - .16
        n = 18
        for i in range(n):
            s0, s1 = -16.9 + 36.8 * i / n, -16.9 + 36.8 * (i + 1) / n
            w.append([-1, round(s0, 3), round(t, 3), round(ny(s0, sg) + .03, 3), round(s1, 3), round(t, 3), round(ny(s1, sg) + .03, 3)])
    return [(railing(), o, BAY), (white_rail(), w, 2.0)]


# ------------------------------------------------------------------------------------------------ Kollision
def collider():
    q = lambda *v: kol.quad("kollision", *v, uv=[(0, 0)] * 4)
    for c, R, y in ARCHES:
        h = half((c, R, y))
        a0 = math.asin(h / R)
        P = [(c - h, BED)] + [(c + R * math.sin(a), y - R + R * math.cos(a)) for a in np.linspace(-a0, a0, 9)] + [(c + h, BED)]
        for a, b in zip(P[:-1], P[1:]):
            q(V(a[0], TN, a[1]), V(b[0], TN, b[1]), V(b[0], TS, b[1]), V(a[0], TS, a[1]))
    X = np.linspace(XW, XE, 39)
    for sg in (-1, 1):
        t = face(sg)
        for a, b in zip(X[:-1], X[1:]):
            y0 = [intrados(x) if intrados((a + b) / 2) is not None else BED for x in (a, b)]
            y0 = [SPRING if z is None else z for z in y0]
            q(V(a, t, y0[0]), V(b, t, y0[1]), V(b, t, top(b, sg)), V(a, t, top(a, sg)))
        for a, b in ((XW, 1.0), (1.0, XE)):
            for d in (.03, .30):
                q(V(a, t - sg * d, top(a, sg)), V(b, t - sg * d, top(b, sg)), V(b, t - sg * d, top(b, sg) + 1.25), V(a, t - sg * d, top(a, sg) + 1.25))
    for sg in (-1, 1):
        t = NB[sg][0] - sg * .15
        q(V(-17, t, ny(-17, sg) - .75), V(20, t, ny(20, sg) - .75), V(20, t, ny(20, sg) + 1.1), V(-17, t, ny(-17, sg) + 1.1))
    for P, y, _ in WALLS + [([(-15.6, -22.38), (-15.6, -10.31)], 9.2, 0), ([(18.6, -22.38), (18.6, -10.31)], 9.2, 0)]:
        for (a, b), (c, d) in zip(P[:-1], P[1:]):
            q(V(a, b, BED), V(c, d, BED), V(c, d, y), V(a, b, y))
    q(V(-17, -22.3, 8.8), V(20, -22.3, 8.2), V(20, -10.4, 8.2), V(-17, -10.4, 8.8))
    for c in (-6.2, 7.7):
        O = [(c - .62, -10.9), (c, -9.9), (c + .62, -10.9), (c + .62, -21.8), (c, -22.8), (c - .62, -21.8)]
        for j in range(6):
            a, b = V(*O[j], 0), V(*O[(j + 1) % 6], 0)
            q(a + up * BED, b + up * BED, b + up * 8.4, a + up * 8.4)
    for i, (c, _) in enumerate(PIERS):
        s = POSTS["AB"[i]]
        A = [V(s + 1.75 * math.cos(z), TS + .35 + 1.75 * math.sin(z), 0) for z in np.linspace(-.2, math.pi + .2, 9)]
        for a, b in zip(A[:-1], A[1:]):
            q(a + up * BED, b + up * BED, b + up * 6.8, a + up * 6.8)
            kol.tri("kollision", [a + up * 6.8, b + up * 6.8, V(s, TS, 8.4)], [up] * 3, [(0, 0)] * 3)
        B = [V(c - 1.6, TN, 0), V(c - 1.6, TN - .75, 0), V(c, TN - 2.4, 0), V(c + 1.6, TN - .75, 0), V(c + 1.6, TN, 0)]
        for a, b in zip(B[:-1], B[1:]):
            q(a + up * BED, b + up * BED, b + up * 7, a + up * 7)
            kol.tri("kollision", [a + up * 7, b + up * 7, V(c, TN, 8.6)], [up] * 3, [(0, 0)] * 3)


MATS = {"elbstein": ("#b79a72", .95, 0), "elbstein_dunkel": ("#4d453c", .95, 0), "elbstein_gesims": ("#6e6354", .95, 0), "zyklopen": ("#c0a279", .95, 0), "gelaender": ("#33383c", .5, .4), "gelaender_fern": ("#4a4f53", .6, .2),
        "kappe": ("#a8a294", .95, 0), "kappe_rille": ("#b5b0a2", .95, 0), "beton_alt": ("#968f82", .9, 0), "beton_hell": ("#bdb7a9", .9, 0), "bruchstein_grau": ("#8f8370", .95, 0), "gelaender_weiss": ("#cfd2d3", .4, .2),
        "bronze": ("#3c3f42", .45, .8), "kollision": ("#ff00ff", 1, 0)}


def parts():
    barrels()
    spandrels()
    rings()
    cutwaters()
    cornice()
    pedestals()
    neighbour()


def main():
    kit.reset()
    parts()
    (f, F, _), (h, H, _) = reihen()
    collider()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    if not fast:
        k.bake_ao(rays=32, reach=4.0)
    k.build(MATS)
    if not fast:
        f.bake_ao(rays=14, reach=.25, skip=("gelaender_fern",))
    f.build(MATS, "FELD_")
    print("Feld", f.tris(), "x", len(F))
    if not fast:
        h.bake_ao(rays=14, reach=.25)
    h.build(MATS, "HELL_")
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": F, "reihen": {"HELL": {"len": 2.0, "platz": H}}}, open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
