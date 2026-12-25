"""Molenbrücke Pieschen (2010, EIBS): Schrägseilbrücke für Fuß- und Radweg über die Einfahrt des Pieschener Hafens, mit
Podest auf dem Molenkopf und anschließender Rampe.

Quellen: docs/bruecken.md. Achse, Podest, Seilfußpunkte, Mastfüße und Pfeilergrundriss aus DOP20, Weghöhen aus DOM1, Mast, Riegel,
Seilköpfe und Querschnitt aus der gemeinsamen Rückrechnung zweier Fotos (Blick vom Leipziger Ufer, Ansicht von der Hafenseite).
s läuft vom Widerlager an der Leipziger Straße nach Süden zur Mole, s = 0 ist die Mastachse, t nach Westen zur Elbe.

Aufruf: blender -b -P build_molenbruecke.py -- <ausgabe.glb> [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bemalung as bm
import kit
from kit import Kit, V, unit, C_SIDE, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "molenbruecke.glb"
ORIGIN = (-806.124, -2932.753)
AXIS = (0.42808, 0.90374)
up = V(0, 0, 1)
B, KI, KT = 1.85, 1.58, 0.40            # halbe Breite, Innenkante und Oberkante der Wange
YS, YB, BB = -0.44, -0.86, 0.95         # Unterkante der Seitenfläche, Untersicht, halbe Breite der Untersicht
PC, PT, PR = 62.35, 0.20, 3.45           # Podest: Mitte (s, t), Halbmesser
S0 = -24.2                              # Vorderkante Widerlager, Beginn des Stahlüberbaus
E2 = (0.96063, -0.27782)                # Richtung der Rampe
RL = 61.35                              # Länge der Rampe
RS = [12.80 + 9.70 * i for i in range(5)]  # Rampenstützen ab Podestmitte: erstes Feld länger, dann gleich (vier Fotos)
FL = 1.87                               # Pfostenabstand des Geländers
CAB = [(-24.6, 25.0), (-14.3, 24.0), (16.7, 22.4), (26.7, 23.4), (36.8, 24.5), (46.8, 25.6)]
LED = 1.0

k = Kit(60.0)
kol = Kit(1000.0)


def deck(s):
    return 9.60122e-8 * s ** 3 - 4.7624e-4 * s ** 2 + 0.0241969 * s - 0.396857


_r = kit.smoothed(kit.Line([(-4, -.60), (2, -.80), (10, -1.11), (18, -1.50), (26, -1.92), (34, -2.42), (42, -2.95), (50, -3.45), (58, -3.92), (61.35, -4.12), (75, -4.75)]), 3.0)


def rpos(r, t=0.0):
    """Punkt der Rampe: r ab Podestmitte, t quer (Westen +)"""
    return V(PC + r * E2[0] - t * E2[1], PT + r * E2[1] + t * E2[0], _r(r))


def dpos(s, t=0.0):
    return V(s, t, deck(s))


# --------------------------------------------------------------------------------------------------- Überbau
def girder(pos, S):
    """Hohlkasten mit Wangen: weiße Seitenflächen, schräge Untersicht; der Belag liegt zwischen den Wangen"""
    sec = [(KI, .0), (KI, KT - .02), (KI + .02, KT), (B - .02, KT - .015), (B, KT - .035), (B, YS + .02), (B - .02, YS), (BB, YB), (-BB, YB), (-B + .02, YS), (-B, YS + .02), (-B, KT - .035), (-B + .02, KT - .015),
           (-KI - .02, KT), (-KI, KT - .02), (-KI, .0)]
    P = [[pos(s, t) + up * y for t, y in sec] for s in S]
    k.sweep("stahl_weiss", P, S_WELD, closed=False, top=[p[2][2] for p in P])
    # Belag mit leichter Dachneigung, an den Wangen hochgezogen
    for a, b in zip(S[:-1], S[1:]):
        for t0, t1, y0, y1 in ((-KI, 0, 0, .025), (0, KI, .025, 0)):
            q = [pos(a, t0) + up * y0, pos(b, t0) + up * y0, pos(b, t1) + up * y1, pos(a, t1) + up * y1]
            k.quad("belag_sand", *q, up, [(a, B - t0), (b, B - t0), (b, B - t1), (a, B - t1)], width=3.3)
    # Querstöße der Schüsse alle 12 m als schmale Schweißraupe, Tropfnase an der Unterkante
    L = S[-1] - S[0]
    for i in range(1, int(L // 12)):
        s = S[0] + 12.0 * i
        for sg in (-1, 1):
            k.box("stahl_weiss", pos(s, sg * (B + .001)) + up * (KT + YS) / 2, V(.006, 0, 0), V(0, .002, 0), V(0, 0, (KT - YS) / 2 - .02), S_WELD)
    # Entwässerung: Rohrstutzen neben der Wange
    for i in range(int(L // 9)):
        s = S[0] + 4.0 + 9.0 * i
        for sg in (-1, 1):
            c = pos(s, sg * (KI - .11))
            k.box("rost", c + up * .012, V(.11, 0, 0), V(0, .055, 0), up * .006, S_RAIL)


def podest():
    y0 = -.72
    a0 = math.asin(B / PR)
    ar = math.atan2(E2[1], E2[0])
    aw, ae = math.asin((B - PT) / PR), math.asin((B + PT) / PR)
    yp = lambda p, q: y0 - .034 * (p - PC) + .010 * q
    pt = lambda r, f, dy=0.0: V(PC + r * math.cos(f), PT + r * math.sin(f), yp(PC + r * math.cos(f), r * math.sin(f)) + dy)
    # Belag: Scheibe, Übergänge zum Überbau und zur Rampe sind Teil der Scheibe
    n = 72
    ri = [0, 1.1, 2.2, KI + 1.5]
    for i in range(n):
        f0, f1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for r0, r1 in zip(ri[:-1], ri[1:]):
            q = [pt(r0, f0), pt(r1, f0), pt(r1, f1), pt(r0, f1)]
            uv = [(p[0], B - p[1]) for p in q]
            k.quad("belag_sand", *q, up, uv, width=3.3)
    # Restflächen zwischen Scheibe und Überbau
    for pos, r, sg in ((dpos, PC - 3.6, 1), (rpos, 3.6, -1)):
        far = [pos(r, t) for t in (-KI, 0, KI)]
        c = V(PC, PT, 0)
        for a, b in ((0, 1), (1, 2)):
            g = [far[a], far[b]]
            m = [pt(KI + 1.45, math.atan2(q[1] - c[1], q[0] - c[0]), .003) for q in g]
            q = [g[0], g[1], m[1], m[0]]
            k.quad("belag_sand", *q, up, [(p[0], B - p[1]) for p in q], width=3.3)
    # Wangen als Kreisbögen
    for f0, f1 in ((ar + a0, math.pi - aw), (math.pi + ae, 2 * math.pi + ar - a0)):
        m = 22
        P = []
        for i in range(m + 1):
            f = f0 + (f1 - f0) * i / m
            P.append([pt(r, f, y) for r, y in ((PR - .28, 0), (PR - .28, KT - .02), (PR - .26, KT), (PR - .02, KT - .015), (PR, KT - .035), (PR, YS + .02), (PR - .02, YS), (PR - .30, YS))])
        k.sweep("stahl_weiss", P, S_WELD, closed=False, flip=-1.0, top=[p[2][2] for p in P], caps=(False, False))
    # Teller und Trichter aus dunklem Stahl, darunter die Stütze
    m = 40
    prof = [(PR - .06, YS + .01), (PR - .10, -.86), (PR - .22, -.92), (.52, -1.82), (.40, -1.86)]
    for i in range(m):
        f0, f1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
        for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
            q = [pt(r0, f0, z0), pt(r0, f1, z0), pt(r1, f1, z1), pt(r1, f0, z1)]
            nz = unit(V((z0 - z1), 0, -(r0 - r1)) if abs(r0 - r1) > 1e-6 else V(1, 0, 0))
            nn = [unit(V(nz[0] * math.cos(f), nz[0] * math.sin(f), nz[2])) for f in (f0, f1, f1, f0)]
            k.quad("stahl", *q, nn, [(f0 * r0, 0), (f1 * r0, 0), (f1 * r1, 1), (f0 * r1, 1)], kind=S_WELD, width=1.5)
    # Rippen unter dem Trichter
    for i in range(12):
        f = 2 * math.pi * (i + .5) / 12
        d = V(math.cos(f), math.sin(f), 0)
        k.plate("stahl", [pt(3.18, f, -.93), pt(.55, f, -1.815), pt(.55, f, -1.98), pt(3.12, f, -.99)], V(-d[1], d[0], 0), .016, S_WELD)
    post(V(PC, PT, y0 - 1.84), .36, -7.2)
    return pt, ar, a0


def post(c, r, yb):
    k.tube("stahl", [c, V(c[0], c[1], yb)], r, 20, S_WELD, caps=(False, False), top=c[2], base=yb + 1.6)
    k.tube("stahl", [c + up * .02, c - up * .035], r + .10, 20, S_WELD)


def ramp_posts():
    for r in RS:
        p = rpos(r)
        c = p + up * (YB - .06)
        post(c, .275, -7.4)
        # Lagerplatten und Querschott
        a, b = V(E2[0], E2[1], 0), V(-E2[1], E2[0], 0)
        k.box("stahl", p + up * (YB - .03), a * .30, b * .62, up * .03, S_WELD)


# ------------------------------------------------------------------------------------------------------ Mast
MF, MK, MT = math.radians(134.8), math.radians(87.5), math.radians(87.5)     # gemeinsamer Ausgleich über vier Fotos
FOOT, KINK, TOPY = -3.20, 19.75, 30.40
CF, CT = V(-.91, -.09, 0), V(-1.00, -.09, 0)
LR = .3555


def leg_pt(sg, y):
    f = CF + V(math.cos(MF), math.sin(MF), 0) * 4.32 * sg
    q = CT + V(math.cos(MK), math.sin(MK), 0) * .86 * sg
    p = f + (q - f) * (y - FOOT) / (KINK - FOOT) if y < KINK else q
    return V(p[0], p[1], y)


def mast():
    for sg in (-1, 1):
        ys = [FOOT + .05, 2.0, 8.0, 14.0, KINK - .45, KINK - .15, KINK + .15, KINK + .45, 25.0, TOPY - 1.0]
        pts = [leg_pt(sg, y) for y in ys]
        pts[5] = pts[5] * .75 + leg_pt(sg, KINK) * .25 - up * .0
        k.tube("mast_dunkel", pts, LR, 28, S_WELD, caps=(False, False), top=TOPY)
        # Kopf schräg abgeschnitten, die beiden Schnittflächen zeigen gegengleich nach Süden und Norden
        c = leg_pt(sg, TOPY)
        n = unit(V(.77 * sg, .12 * sg, .64))
        ring = []
        for i in range(28):
            f = 2 * math.pi * i / 28
            d = V(math.cos(f), math.sin(f), 0)
            ring.append((d, c + d * LR - up * float(d @ n) * LR / n[2]))
        for i in range(28):
            (d0, p0), (d1, p1) = ring[i], ring[(i + 1) % 28]
            b0, b1 = V(c[0], c[1], TOPY - 1.0) + d0 * LR, V(c[0], c[1], TOPY - 1.0) + d1 * LR
            u0, u1 = LR * 2 * math.pi * i / 28, LR * 2 * math.pi * (i + 1) / 28
            k.quad("mast_dunkel", b0, b1, p1, p0, [d0, d1, d1, d0], [(u0, 0), (u1, 0), (u1, 1), (u0, 1)], kind=S_WELD, width=2.2)
        k.poly("mast_dunkel", [p for _, p in ring], n, unit(V(-n[1], n[0], 0)), unit(np.cross(n, V(-n[1], n[0], 0))), kind=S_WELD, width=.7)
        # Fußplatte mit Steifen und Ankermuttern
        f = leg_pt(sg, FOOT)
        k.tube("mast_dunkel", [f, f + up * .06], .52, 28, S_WELD)
        ax = unit(leg_pt(sg, FOOT + 1) - f)
        for i in range(14):
            w = 2 * math.pi * i / 14
            d = V(math.cos(w), math.sin(w), 0)
            o = f + up * .06
            k.plate("mast_dunkel", [o + d * .50, o + d * .50 + up * .10, o + d * (LR + .02) + ax * .50, o + d * (LR - .05) + ax * .50, o + d * (LR - .05)], V(-d[1], d[0], 0), .02, S_WELD)
            e = V(math.cos(w + .224), math.sin(w + .224), 0)
            k.tube("mast_dunkel", [o + e * .445, o + e * .445 + up * .07], .026, 6)
        # Seilfahnen auf beiden Seiten
        for side, ya, yb in ((1, 21.9, 26.0), (-1, 23.3, 25.5)):
            p0, p1 = leg_pt(sg, ya), leg_pt(sg, yb)
            x = V(side, 0, 0)
            k.plate("mast_dunkel", [p0 + x * (LR - .06), p0 + x * (LR + .04) + up * .05, p0 + x * (LR + .20) + up * .30, p1 + x * (LR + .20) - up * .30, p1 + x * (LR + .04) - up * .05, p1 + x * (LR - .06)], V(0, 1, 0), .035, S_WELD)
    # Riegel: hoher Kasten im Seilbereich, darunter ein kurzer
    a, b = leg_pt(-1, 24), leg_pt(1, 24)
    d = unit(V(b[0] - a[0], b[1] - a[1], 0))
    q = V(-d[1], d[0], 0)
    half = np.linalg.norm((b - a)[:2]) / 2 - LR * .72
    for y0, y1, th in ((22.05, 25.90, .25), (19.42, 20.42, .25)):
        m = V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
        c = .12
        sec = [(-th, y0 + c), (-th + .035, y0 + .035), (-th + c, y0), (th - c, y0), (th - .035, y0 + .035), (th, y0 + c), (th, y1 - .03), (th - .03, y1), (-th + .03, y1), (-th, y1 - .03)]
        k.sweep("mast_dunkel", [[m + d * e * half + q * x + up * y for x, y in sec] for e in (-1, 1)], S_WELD, caps=(False, False), top=TOPY)
    m = V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 25.9)
    k.tube("mast_dunkel", [m, m + up * .10, m + up * .20], .10, 12)
    # Mannlochdeckel am großen Riegel
    for e in (-1, 1):
        k.tube("mast_dunkel", [m - up * 1.2 + q * e * .25, m - up * 1.2 + q * e * .27], .22, 18)


def cables():
    for s, y in CAB:
        for sg in (-1, 1):
            side = 1 if s > 0 else -1
            back = s < -20
            p = leg_pt(sg, y) + V(side * (LR + .14), 0, 0)
            t = sg * 2.20
            e = V(s, t, deck(s) - (1.05 if back else .15))
            d = unit(p - e)
            r = .026 if back else .020
            m = "seil_grau"
            if k.grob:                               # Hülsen und Gabelköpfe entfallen, das Seil reicht dafür bis an die Anschlüsse
                k.tube(m, [e, p], r, 8, caps=(False, False), immer=True)
            else:
                k.tube(m, [e + d * 1.0, e + (p - e) * .33, e + (p - e) * .66, p - d * .42], r, 8, caps=(False, False))
            # Vergusshülsen und Gabelköpfe
            k.tube("mast_dunkel", [e + d * .10, e + d * .62, e + d * .80, e + d * 1.12], .050, 12)
            k.tube("mast_dunkel", [e + d * .30, e + d * .50], .064, 12)
            k.tube("mast_dunkel", [e - d * .44, e - d * .22], .075, 6)
            k.tube("mast_dunkel", [e - d * .54, e - d * .44], .042, 10)
            k.tube("mast_dunkel", [p - d * .50, p - d * .16], .042, 10)
            for w in (-1, 1):
                k.box("mast_dunkel", p - d * .07, d * .13, V(0, .012, 0) * w + V(0, 0, 0), np.cross(d, V(0, 1, 0)) * .05, S_WELD) if w > 0 else None
            k.tube("mast_dunkel", [p - V(0, .05, 0), p + V(0, .05, 0)], .028, 10)
            # Querrohr am Überbau bzw. am Widerlager
            rr = .17 if back else .145
            a, b = V(s, sg * (B - .10), e[2]), V(s, sg * 2.50, e[2])
            k.tube("stahl_weiss", [a, b], rr, 22, S_WELD)
            k.tube("stahl_weiss", [V(s, sg * B, e[2]), V(s, sg * (B + .03), e[2])], rr + .035, 22, S_WELD)


# ------------------------------------------------------------------------------------------- Pfeiler, Widerlager
def hull(c, ang, L, W, y, n=5, cr=.45):
    """Grundriss mit gerundeten Ecken"""
    a, b = V(math.cos(ang), math.sin(ang), 0), V(-math.sin(ang), math.cos(ang), 0)
    q = []
    for sx, sy, f0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n):
            f = math.radians(f0 + 90 * i / (n - 1))
            q.append(c + a * (sx * (L - cr) + cr * math.cos(f)) + b * (sy * (W - cr) + cr * math.sin(f)) + up * y)
    return q


def linse(c, ang, L, W, y, n=8):
    """Grundriss des Mastpfeilers: bauchige Längsseiten, runde Köpfe"""
    a, b = V(math.cos(ang), math.sin(ang), 0), V(-math.sin(ang), math.cos(ang), 0)
    r = W * .66
    m = L - r
    w = lambda x: r + (W - r) * (1 - (x / m) ** 2)
    q = [(m * (1 - 2 * i / n), 1) for i in range(n)]
    P = [(x, w(x)) for x, _ in q] + [(-m - r * math.sin(math.pi * i / 6), r * math.cos(math.pi * i / 6)) for i in range(6)]
    P += [(-x, -z) for x, z in P]
    return [c + a * x + b * z + up * y for x, z in P]


PF = [(-10.6, 8.08, 2.37), (-7.0, 6.93, 1.99), (-3.45, 5.82, 1.65), (-3.26, 5.78, 1.63), (-3.20, 5.71, 1.56)]     # Mastpfeiler: Höhe, halbe Länge, halbe Breite


def pier():
    c = V(CF[0], CF[1], 0)
    lv = PF
    Q = [linse(c, MF, L, W, y) for y, L, W in lv]
    m = len(Q[0])
    u = [0.0]
    for i in range(m):
        u.append(u[-1] + float(np.linalg.norm(Q[1][(i + 1) % m] - Q[1][i])))
    for a in range(len(lv) - 1):
        for i in range(m):
            j = (i + 1) % m
            q = [Q[a][i], Q[a][j], Q[a + 1][j], Q[a + 1][i]]
            nn = []
            for p, z in ((i, a), (j, a), (j, a), (i, a)):
                e = Q[z][(p + 1) % m] - Q[z][p - 1]
                v = unit(np.cross(e, up))
                nn.append(unit(v if v @ (Q[z][p] - c - up * Q[z][p][2]) > 0 else -v))
            k.quad("beton_nut" if a < 2 else "beton_hell", *q, nn, [(u[i], q[0][2]), (u[i + 1], q[0][2]), (u[i + 1], q[2][2]), (u[i], q[2][2])], kind=C_SIDE, width=3.0, top=-3.2, base=-8.6)
    k.poly("beton_hell", Q[-1], up, V(1, 0, 0), V(0, 1, 0), kind=C_SIDE, width=2.0)
    # Bemalung auf beiden Längsseiten
    a, b = V(math.cos(MF), math.sin(MF), 0), V(-math.sin(MF), math.cos(MF), 0)
    for sg, L in ((1, (("S7", -.7, 1.25, .92, 0), ("K7", 3.2, 1.3, 1.2, 4))), (-1, (("B6", .4, 1.15, .95, 1.5), ("K5", -3.1, 1.3, 1.4, 0)))):
        h = lambda x, y: np.interp(y, [-7.0, -3.45], [PF[1][2], PF[2][2]]) * (1 - .34 * (x / np.interp(y, [-7.0, -3.45], [PF[1][1] - .66 * PF[1][2], PF[2][1] - .66 * PF[2][2]])) ** 2)
        bm.setzen(k, lambda x, v: (c + a * x * sg + b * sg * h(x, v - 6.8) + up * (v - 6.8), b * sg, (x, v)), (-4.4, 4.4, .05, 2.75), L, teil=.8, ort="Mastpfeiler %d" % sg)


YP = -1.44
SP = -28.2                              # hier beginnen die Wangen; davor liegt die gepflasterte Öffnung der Ufermauer
# Vorderkante der Öffnung in der Flucht der Ufermauer (DOP20: dunkle Linie zwischen den Mauerenden), Höhen am Gehweg davor
VA, VB = V(-36.5, 4.9, -1.55), V(-27.7, -2.15, -1.49)
BOGEN = [V(-34.2, 4.75, -1.52), V(-32.2, 4.35, -1.50), V(-30.6, 3.70, -1.48), V(-29.2, 2.95, -1.47), V(-28.1, 2.25, -1.46)]
PLATTE = [VA] + BOGEN + [V(SP, KI, deck(SP)), V(SP, -KI, deck(SP)), VB]


def ufermauer():
    """Linien der Ufermauer beidseits der Öffnung (DOP20, Geländekante), Höhe = Gehweg 60 cm vor der Mauer. Beide laufen nach Osten"""
    g = kit.Boden("410_5658", ORIGIN, AXIS)

    def linie(a, b, n):
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.linalg.norm(b - a)
        P = [a + (b - a) * i / n for i in range(n + 1)]
        y = np.array([g(*(p + np.array([d[1], -d[0]]) * .6)) for p in P])
        y = np.convolve(np.pad(y, 1, "edge"), [.25, .5, .25], "valid")
        return [V(p[0], p[1], h) for p, h in zip(P, y)]
    west = linie((-45.8, 12.4), VA[:2], 8)[:-1] + [VA] + BOGEN
    ost = linie((-26.77, -3.51), (7.13, -22.2), 24)
    ost[0][2] = YP
    return west, ost


def platte_y(s, t):
    for a, b, c in kit._ears(PLATTE, up):
        M = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        u, v = np.linalg.solve(M, [s - a[0], t - a[1]])
        if min(u, v) > -1e-3 and u + v < 1.001:
            return a[2] + (b[2] - a[2]) * u + (c[2] - a[2]) * v
    return deck(max(s, SP))


def abutment():
    # Öffnung in der Ufermauer, bündig mit dem Gehweg
    for q in kit._ears(PLATTE, up):
        k.poly("vorplatz", q, up, V(1, 0, 0), V(0, 1, 0), kind=C_SIDE, width=3.0)
    S = [SP, -27.3, -26.3]
    for a, b in zip(S[:-1], S[1:]):
        q = [V(a, -KI, deck(a)), V(b, -KI, deck(b)), V(b, KI, deck(b)), V(a, KI, deck(a))]
        k.quad("vorplatz", *q, up, [(p[0], p[1]) for p in q], kind=C_SIDE, width=3.0)
    # Rinne an der Vorderkante
    d = unit(VB - VA)
    n = V(-d[1], d[0], 0)
    for i in range(16):
        a, b = (VA + (VB - VA) * (.02 + .90 * x / 16) for x in (i, i + 1))
        q = [a + n * .04, b + n * .04, b + n * .15, a + n * .15]
        k.quad("rost", *[V(p[0], p[1], platte_y(p[0], p[1]) + .003) for p in q], up, [(0, 0), (1, 0), (1, .1), (0, .1)], kind=S_RAIL)
    # Ufermauer mit Gesims: am Bogen bis zum Wasser frei, daneben steht sie in der Böschung
    for S, tief in zip(ufermauer(), (7.4, 0)):
        n = []
        for i in range(len(S)):
            e = unit((S[min(i + 1, len(S) - 1)] - S[max(i - 1, 0)]) * V(1, 1, 0))
            n.append(V(-e[1], e[0], 0))
        k.sweep("gesims", [[p + m * x + up * y for x, y in ((-.26, -.3), (-.26, .10), (-.24, .12), (.06, .11), (.08, .09), (.08, -.30), (.0, -.32))] for p, m in zip(S, n)], C_SIDE, closed=False,
                flip=1.0, top=[p[2] + .12 for p in S])
        for p, m, e in ((S[0], n[0], S[0] - S[1]), (S[-1], n[-1], S[-1] - S[-2])):
            k.quad("gesims", p - m * .26 - up * .3, p + m * .08 - up * .3, p + m * .08 + up * .10, p - m * .26 + up * .10, unit(e * V(1, 1, 0)), kind=C_SIDE, top=p[2] + .12)
        for i in range(len(S) - 1):
            frei = tief and S[i][0] > VA[0] - .1
            a, b = (-tief if frei else S[j][2] - 1.8 for j in (i, i + 1))
            k.quad("beton_hell", V(*S[i][:2], a), V(*S[i + 1][:2], b), S[i + 1] - up * .3, S[i] - up * .3, n[i], kind=C_SIDE, top=S[i][2], base=min(a, b) + 1.5)
    # Widerlager: Kammer mit Wangen, Vorderfläche unter dem Überbau
    y = lambda s: deck(s)
    for sg in (-1, 1):
        S = [-28.2, -26.2, S0]
        k.sweep("beton_hell", [[V(s, sg * t, y(s) + z if z > -1 else z) for t, z in ((KI, -.6), (KI, KT - .02), (KI + .02, KT), (B + .08, KT - .01), (B + .10, KT - .03), (B + .10, -7.6))] for s in S], C_SIDE, closed=False,
                flip=-1.0 if sg < 0 else 1.0, top=[y(s) + KT for s in S])
        # Stirnflächen
        k.quad("beton_hell", V(S0, sg * BB, -7.6), V(S0, sg * (B + .10), -7.6), V(S0, sg * (B + .10), y(S0) + KT - .03), V(S0, sg * BB, y(S0) + KT - .03), V(1, 0, 0), kind=C_SIDE, top=y(S0) + KT, base=-6.5)
        k.quad("beton_hell", V(-28.2, sg * KI, -4), V(-28.2, sg * (B + .10), -4), V(-28.2, sg * (B + .10), y(-28.2) + KT - .02), V(-28.2, sg * KI, y(-28.2) + KT - .02), V(-1, 0, 0), kind=C_SIDE, top=-1.0)
    k.quad("beton_hell", V(S0, -BB, -7.6), V(S0, BB, -7.6), V(S0, BB, y(S0) + YB - .04), V(S0, -BB, y(S0) + YB - .04), V(1, 0, 0), kind=C_SIDE, top=y(S0) + YB, base=-6.5)
    k.quad("beton_hell", V(S0, -B, y(S0) + YB - .04), V(S0, B, y(S0) + YB - .04), V(S0 + .5, B, y(S0) + YB - .06), V(S0 + .5, -B, y(S0) + YB - .06), up, kind=C_SIDE)
    for a, b in ((-26.3, S0 - .12),):
        q = [V(a, -KI, y(a)), V(b, -KI, y(b)), V(b, KI, y(b)), V(a, KI, y(a))]
        k.quad("belag_sand", *q, up, [(p[0], B - p[1]) for p in q], width=3.3)
    # Übergangskonstruktion
    for e in (-.09, .0):
        k.box("fugenstahl", V(S0 + e, 0, y(S0) + .022), V(.035, 0, 0), V(0, KI, 0), up * .012, S_RAIL)
    k.box("gummi", V(S0 - .045, 0, y(S0) + .012), V(.02, 0, 0), V(0, KI, 0), up * .008, S_RAIL)
    # Pfeilerköpfe am Zugang
    for c, r in ((V(-29.35, 2.15, 0), 25), (V(-27.15, -2.70, 0), 22)):
        f = math.radians(r)
        a, b = V(math.cos(f), math.sin(f), 0), V(-math.sin(f), math.cos(f), 0)
        k.box("beton_hell", c + up * (YP - .4), a * .70, b * .62, up * 1.50, C_SIDE, top=YP + 1.1, base=YP)
        k.box("stahl", c + up * (YP + 1.115), a * .66, b * .58, up * .015, S_WELD)
    # Rampenende: Widerlager auf der Mole und Anschluss an den Weg
    R = [RL - .1, 63.0, 65.0, 67.5]
    kt = lambda r: KT * (1 - .72 * kit.smoothstep(RL, 66.5, r))
    for sg in (-1, 1):
        k.sweep("beton_hell", [[V(*(rpos(r, sg * t)[:2]), rpos(r)[2] + z if z > -2 else rpos(r)[2] - 2.6) for t, z in ((KI, -.5), (KI, kt(r)), (B + .06, kt(r) - .01), (B + .08, kt(r) - .03), (B + .08, -9))] for r in R], C_SIDE, closed=False,
                flip=-1.0 if sg < 0 else 1.0, top=[rpos(r)[2] + .4 for r in R])
        # Stirn der Wange am Wegende
        e = 67.5
        k.quad("beton_hell", *[rpos(e, sg * t) + up * z for t, z in ((KI, -.6), (B + .08, -.6), (B + .08, kt(e) - .03), (KI, kt(e)))], V(E2[0], E2[1], 0), kind=C_SIDE, top=rpos(e)[2] + .4)
    q = [rpos(RL - .1, -B - .08), rpos(RL - .1, B + .08)]
    k.quad("beton_hell", q[0] - up * 3.0, q[1] - up * 3.0, q[1] + up * (YB - .03), q[0] + up * (YB - .03), V(-E2[0], -E2[1], 0), kind=C_SIDE, top=q[0][2], base=q[0][2] - 2.0)
    for a, b in zip(R[:-1], R[1:]):
        q = [rpos(a, -KI), rpos(b, -KI), rpos(b, KI), rpos(a, KI)]
        k.quad("asphalt", *q, up, [(0, 0), (1, 0), (1, 1), (0, 1)])
    k.box("fugenstahl", rpos(RL) + up * .02, V(E2[0], E2[1], 0) * .05, V(-E2[1], E2[0], 0) * KI, up * .012, S_RAIL)


def ufer_gelaender():
    """Füllstabgeländer auf der Ufermauer (Eisenglimmer, grüngrau): breiter flacher Holm, Pfosten aus Flachstahl"""
    west, ost = ufermauer()
    for P in (west[:-1] + [V(-28.55, 2.62, BOGEN[-1][2])], [ost[0] + (ost[1] - ost[0]) * .15] + ost[1:]):
        P = [p + up * .11 for p in P]
        f = np.array([0] + list(np.cumsum([np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:])])))
        at = lambda u: V(*[np.interp(u, f, [p[i] for p in P]) for i in range(3)])
        L, m = f[-1], "gelaender_db"
        quer = lambda u: unit(np.cross(at(min(u + .05, L)) - at(max(u - .05, 0)), up))
        us = np.linspace(0, L, int(L / .5) + 1)
        k.sweep(m, [[at(u) + quer(u) * x + up * y for x, y in ((-.045, 1.03), (.045, 1.03), (.045, 1.05), (-.045, 1.05))] for u in us], S_RAIL)
        for y in (.86, .10):
            k.tube(m, [at(u) + up * y for u in us], .018, 6)
        # Stäbe; aus der Ferne vier zu einem zusammengefasst, damit die Durchsicht gleich bleibt
        w, r = (.48, .028) if k.grob else (.12, .007)
        for i in range(int(L / w)):
            p = at(w / 2 + i * w)
            k.tube(m, [p + up * .10, p + up * .86], r, 5, caps=(False, False), immer=True)
        for u in np.linspace(.05, L - .05, max(int(round(L / 1.9)), 1) + 1):
            p, q = at(u), quer(u)
            k.box(m, p + up * .51, up * .52, q * .03, np.cross(up, q) * .008, S_RAIL)
            k.box(m, p + up * .008, np.cross(up, q) * .08, q * .06, up * .008, S_RAIL)


def endpfosten():
    """An einem Ende jeder Seite bringt das letzte Feld keinen eigenen Pfosten mit; dazu Kappen auf den offenen Handläufen"""
    tm = (KI + B) / 2 + .02
    for o, d in ((dpos(-27.6, tm), V(1, 0, 0)), (rpos(67.0, -tm), V(E2[0], E2[1], 0))):
        r = Kit(1000.0)
        pfosten(r)
        x = V(-d[1], d[0], 0)
        for (m, _), v in r.b.items():
            if m.endswith("_fern"):
                continue
            z = k._bucket(m, o[0])
            z["p"].extend(o + up * KT + d * p[0] + x * p[1] + up * p[2] for p in v["p"])
            z["n"].extend(d * p[0] + x * p[1] + up * p[2] for p in v["n"])
            for q in ("uv", "uv2", "c"):
                z[q].extend(v[q])
    for sg in (-1, 1):
        for o, d in ((dpos(-27.6, sg * tm), V(1, 0, 0)), (rpos(67.0, sg * tm), V(E2[0], E2[1], 0))):
            k.tube("handlauf", [o + up * (KT + .86) - d * .02, o + up * (KT + .86) + d * .02], .0372, 14)


# -------------------------------------------------------------------------------------------------- Geländer
def pfosten(r):
    for e in (-1, 1):
        r.plate("gelaenderrahmen", [V(-.062, e * .022, .0), V(.062, e * .022, .0), V(.036, e * .022, .755), V(-.036, e * .022, .755)], V(0, 1, 0), .010, S_RAIL)
        for x, y in ((-.035, .05), (.035, .05), (-.03, .11), (.03, .11), (0, .66), (0, .72)):
            r.tube("handlauf", [V(x, e * .027, y), V(x, e * .036, y)], .009, 6)
    r.box("gelaenderrahmen", V(0, 0, .005), V(.075, 0, 0), V(0, .045, 0), V(0, 0, .005), S_RAIL)
    r.box("gelaenderrahmen_fern", V(0, 0, .40), V(0, 0, .40), V(.048, 0, 0), V(0, .027, 0), S_RAIL, caps=(False, False))
    r.box("handlauf", V(0, 0, .76), V(.022, 0, 0), V(0, .006, 0), V(0, 0, .075), S_RAIL)


def railing(L=FL):
    """Doppellaschen aus Flachstahl, Handlauf und zwei Seilrohre aus Edelstahl, dazwischen Seilnetz. Höhe 0 = Oberkante Wange"""
    r = Kit(1000.0)
    H = .86
    pfosten(r)
    r.tube("handlauf", [V(0, 0, H), V(L * .5, 0, H), V(L, 0, H)], .0365, 14, caps=(False, False))
    r.tube("handlauf", [V(.02, 0, H), V(.028, 0, H)], .0375, 14)
    for y in (.71, .135):
        r.tube("handlauf", [V(0, 0, y), V(L, 0, y)], .0135, 8, caps=(False, False))
    for y, w in ((H, .038), (.71, .015), (.135, .015)):
        r.tube("handlauf_fern", [V(0, 0, y), V(L, 0, y)], w, 4, caps=(False, False))
    q = [V(.0, 0, .135), V(L, 0, .135), V(L, 0, .71), V(.0, 0, .71)]
    r.quad("seilnetz", *q, V(0, 1, 0), [(0, 0), (L, 0), (L, .575), (0, .575)])
    return r


def led(L=FL):
    r = Kit(1000.0)
    r.box("lichtband", V(L / 2, .012, .86 - .037), V(L / 2 - .05, 0, 0), V(0, .010, 0), V(0, 0, .003), S_RAIL)
    return r


def reihen():
    tm = (KI + B) / 2 + .02
    A, W = [], []

    def run(pos, a, b, sg):
        n = max(int(round((b - a) / FL)), 1)
        P = [pos(a + (b - a) * i / n, sg * tm) for i in range(n + 1)]
        add(P, sg)

    def add(P, sg):
        for p, q in zip(P[:-1], P[1:]):
            e = [sg, round(p[0], 3), round(sg * p[1], 3), round(p[2] + KT, 3), round(q[0], 3), round(sg * q[1], 3), round(q[2] + KT, 3)]
            A.append(e)
            if sg > 0:
                W.append(e)
    dp = lambda s, t: dpos(s, t)
    ar, a0 = math.atan2(E2[1], E2[0]), math.asin(B / PR)
    rr = PR - .13
    pt = lambda f: V(PC + rr * math.cos(f), PT + rr * math.sin(f), -.72 - .034 * rr * math.cos(f) + .010 * rr * math.sin(f))
    for sg in (-1, 1):
        x = math.sqrt(rr * rr - tm * tm)
        run(dp, -27.6, PC - math.sqrt(rr * rr - (tm - sg * PT) ** 2), sg)
        c0 = math.pi - math.asin((tm - PT) / rr)
        c1 = ar + math.asin(tm / rr)
        if sg < 0:
            c0, c1 = -math.pi + math.asin((tm + PT) / rr), ar - math.asin(tm / rr)
        n = 6
        add([pt(c0 + (c1 - c0) * i / n) for i in range(n + 1)], sg)
        run(rpos, x, RL, sg)
        run(rpos, RL, 67.0, sg)
    return [(railing(), A, FL), (led(), W, FL)]


# ------------------------------------------------------------------------------------------------ Kollision
def collider():
    q = lambda *v: kol.quad("kollision", *v, uv=[(0, 0)] * 4)
    S = [SP, -26.2] + list(np.linspace(-24, PC, 24))
    R = [0.0] + list(np.linspace(6, 67.5, 16))
    for pos, X in ((dpos, S), (rpos, R)):
        for a, b in zip(X[:-1], X[1:]):
            q(pos(a, -B), pos(b, -B), pos(b, B), pos(a, B))
            q(pos(a, -B) + up * YB, pos(b, -B) + up * YB, pos(b, B) + up * YB, pos(a, B) + up * YB)
            for sg in (-1, 1):
                if pos is dpos and b > PC - 1 or pos is rpos and a < 1:
                    continue
                q(pos(a, sg * 1.72) + up * YB, pos(b, sg * 1.72) + up * YB, pos(b, sg * 1.72) + up * 1.26, pos(a, sg * 1.72) + up * 1.26)
    ar, a0 = math.atan2(E2[1], E2[0]), math.asin(B / PR)
    pt = lambda r, f, y=0: V(PC + r * math.cos(f), PT + r * math.sin(f), -.72 - .034 * r * math.cos(f) + .010 * r * math.sin(f) + y)
    for i in range(24):
        f0, f1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
        q(pt(0, f0), pt(PR, f0), pt(PR, f1), pt(0, f1))
    for f0, f1 in ((ar + a0, math.pi - math.asin((B - PT) / PR)), (math.pi + math.asin((B + PT) / PR), 2 * math.pi + ar - a0)):
        for i in range(8):
            a, b = f0 + (f1 - f0) * i / 8, f0 + (f1 - f0) * (i + 1) / 8
            q(pt(PR - .14, a, YB), pt(PR - .14, b, YB), pt(PR - .14, b, 1.26), pt(PR - .14, a, 1.26))
    # Öffnung und Ufermauer
    for e in kit._ears(PLATTE, up):
        q(e[0], e[1], e[2], e[2])
    for S in ufermauer():
        for a, b in zip(S[:-1], S[1:]):
            u = 7.4 if a[0] > VA[0] - .1 and a[1] > 0 else 0
            q(V(*a[:2], -u or a[2] - 1.8), V(*b[:2], -u or b[2] - 1.8), b + up * 1.2, a + up * 1.2)
    for c in (V(-29.35, 2.15, 0), V(-27.15, -2.70, 0)):
        for f in range(4):
            a, b = math.radians(25 + 45 + 90 * f), math.radians(25 + 135 + 90 * f)
            q(c + V(math.cos(a), math.sin(a), 0) * .92 + up * (YP - .3), c + V(math.cos(b), math.sin(b), 0) * .92 + up * (YP - .3), c + V(math.cos(b), math.sin(b), 0) * .92 + up * (YP + 1.12), c + V(math.cos(a), math.sin(a), 0) * .92 + up * (YP + 1.12))
    # Widerlager, Pfeiler, Stützen, Mastbeine
    q(V(S0, -B, -7.6), V(S0, B, -7.6), V(S0, B, -2.2), V(S0, -B, -2.2))
    for sg in (-1, 1):
        q(V(-28.2, sg * (B + .1), -7.6), V(S0, sg * (B + .1), -7.6), V(S0, sg * (B + .1), -.9), V(-28.2, sg * (B + .1), -1.0))
    c = V(CF[0], CF[1], 0)
    lo, hi = hull(c, MF, PF[0][1], PF[0][2], -10.6, 2), hull(c, MF, PF[-1][1], PF[-1][2], -3.2, 2)
    for i in range(8):
        j = (i + 1) % 8
        q(lo[i], lo[j], hi[j], hi[i])
        q(hi[i], hi[j], c - up * 3.2, c - up * 3.2)

    def col(a, b, r):
        for i in range(6):
            d0, d1 = (V(math.cos(math.pi * z / 3), math.sin(math.pi * z / 3), 0) * r for z in (i, i + 1))
            q(a + d0, a + d1, b + d1, b + d0)
    for sg in (-1, 1):
        col(leg_pt(sg, FOOT), leg_pt(sg, KINK), LR)
    col(V(PC, PT, -7), V(PC, PT, -1.5), .4)
    for r in RS:
        p = rpos(r)
        col(V(p[0], p[1], -7.4), p + up * YB, .3)


MATS = {"stahl_weiss": ("#d9d7cf", .5, 0), "stahl": ("#3d4144", .5, .2), "mast_dunkel": ("#666a6b", .5, .2), "belag_sand": ("#b89f7c", .95, 0), "seil_grau": ("#4a4d4f", .5, .3), "beton_hell": ("#bdb7a9", .9, 0), "beton_nut": ("#bdb5a4", .9, 0),
        "gesims": ("#c6c1b5", .9, 0), "vorplatz": ("#8d8982", .9, 0), "fugenstahl": ("#a9a8a2", .5, .5), "gummi": ("#151515", .9, 0), "rost": ("#3a3b3c", .6, .3), "asphalt": ("#4a4948", .95, 0), **bm.MATS,
        "gelaenderrahmen": ("#3c3f41", .5, .3), "gelaender_db": ("#6a7672", .5, .3), "handlauf": ("#b4b7b8", .35, .8), "seilnetz": ("#a5a7a8", .5, .6), "lichtband": ("#ffe0b0", .4, 0), "kollision": ("#ff00ff", 1, 0)}


def parts():
    girder(dpos, [S0 + .02] + list(np.linspace(-23, PC - 2.80, 58)))
    podest()
    girder(rpos, [2.80] + list(np.linspace(4.0, RL - .05, 40)))
    ramp_posts()
    mast()
    cables()
    pier()
    abutment()
    ufer_gelaender()
    endpfosten()


def main():
    kit.reset()
    parts()
    collider()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    if not fast:
        k.bake_ao(rays=24, reach=4.0, late=bm.LAGEN, skip=("seil_grau",))
    k.build(MATS)
    k.fern(__file__, MATS, reach=4.0, late=bm.LAGEN, skip=("seil_grau",))
    (f, plz, _), (g, plg, lg) = reihen()
    for r, pre in ((f, "FELD_"), (g, "LED_")):
        if not fast:
            r.bake_ao(rays=12, reach=.3, skip=("seilnetz", "lichtband"))
        r.build(MATS, pre)
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    print("Geländer", f.tris(), "x", len(plz))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": plz, "reihen": {"LED": {"len": lg, "platz": plg}}},
              open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
