"""Autobahnbrücke der A 4 in Dresden (Neubau 1996 bis 1998, 496 m): zwei Überbauten mit je zwei Stahlkästen, Durchlaufträger
mit Vouten am Hauptfeld 130 m, Pfeilerscheiben mit rötlichem Naturstein, am Westende vier Rundstützen schräg zur Bahn.

Quellen: docs/bruecken.md. Querschnitt oben aus DOM1, Pfeilerlagen, Kästen und Vouten aus der gemeinsamen Rückrechnung von
sechs Fotos, Fugen und Schiefe des Westendes aus DOP20. s läuft von Kaditz (-302) nach Kemnitz (252), t nach Norden.

Aufruf: blender -b -P build_autobahn_a4.py -- <ausgabe.glb> [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bemalung as bm
import kit
import balken as bk
from kit import Kit, Line, V, unit, smoothed, C_SIDE, C_SOFFIT, C_KAPPE, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "autobahn_a4.glb"
TILE, IDS = "406_5658", ["DESNATPU10000zuB"]
ORIGIN = (-4071.579, -2594.742)
AXIS = (-0.956375, 0.292142)

# ------------------------------------------------------------------------------------------------ Lage
SA = -302.3                                                # Ostende auf dem Damm
EW = {-1: 238.0, 1: 250.0}                                 # Westende je Fahrbahn, der Damm schließt schräg an
WLO = -277.3                                               # Widerlager Kaditz
P0, P1, P2, P3, P4 = -222.3, -149.5, -19.6, 53.5, 121.5    # 55 + 73 + 130 + 73 + 68 m
SK = 0.645                                                 # Schiefe von Stützenreihe und Westwiderlager (m je m Breite)
P5 = 178.1                                                 # + 56,6 m
WLW = 219.0                                                # + 40,4 m, bis zur Fuge
GL = Line([(-302.3, 5.975), (-270, 6.27), (-240, 6.59), (-210, 6.91), (-180, 7.245), (-150, 7.605), (-120, 7.985), (-90, 8.355), (-60, 8.73), (-30, 9.11), (0, 9.505), (30, 9.925),
           (60, 10.355), (90, 10.81), (120, 11.28), (150, 11.765), (180, 12.265), (210, 12.77), (240, 13.30), (252, 13.52)])
GR = Line([(-302.3, 5.985), (-270, 6.28), (-240, 6.60), (-210, 6.945), (-180, 7.315), (-150, 7.69), (-120, 8.065), (-90, 8.435), (-60, 8.81), (-30, 9.185), (0, 9.555), (30, 9.94),
           (60, 10.365), (90, 10.82), (120, 11.29), (150, 11.78), (180, 12.28), (210, 12.785), (240, 13.31), (252, 13.53)])
GM = lambda s: (GL(s) + GR(s)) / 2
GS = smoothed(GM, 12.0)
RS = Line([(-303, -7.7), (-118, -7.6), (-10, -7.5), (80, -7.4), (211, -7.0), (252, -6.9)])     # Achsen der Fahrbahnen im Straßennetz
RN = Line([(-303, 7.5), (-211, 7.7), (39, 8.2), (109, 8.4), (222, 8.6), (252, 8.7)])
ML = lambda s: RS(s) + 6.72                                # Mittelkappen beginnen neben der Randlinie
MR = lambda s: RN(s) - 6.72
MC = lambda s: (ML(s) + MR(s)) / 2                         # offene Längsfuge zwischen den Überbauten
KT, WT, WE = 16.35, 18.5, 21.6                             # Bord, Glaswand, Außenkante
UM, US, UW = 0.08, 0.10, 0.02                              # Höhe Mittelkappe, Seitenkappe, Gehweg
BOX = ((3.60, 7.30), (13.90, 17.60))                       # Stege der Kästen
SLAB = 0.55                                                # Unterkante Platte am Steg
TERR = {WLO: -5.3, P0: -6.9, P1: -9.9, P2: -9.2, P3: -7.0, P4: -2.0}


def height(s):
    """Unterkante der Kästen unter Fahrbahn: 6,4 m am Hauptfeld, 3,9 m in Strommitte, 4,1 m in den Seitenfeldern"""
    m, h = (P1 + P2) / 2, (P2 - P1) / 2
    a = abs(s - m)
    if a <= h:
        return 3.90 + 2.50 * (a / h) ** 2
    return 4.08 + 2.32 * max(1 - (a - h) / 73.0, 0) ** 2


ybot = lambda s: GS(s) - height(s)
ytop = lambda s: GS(s) - SLAB
west = lambda t: WLW + SK * t                              # Widerlager Kemnitz an der Stelle t
k = Kit(60.0)
kol = Kit(100000.0)
up = V(0, 0, 1)
ST = {sg: bk.stations(SA, EW[sg], 5.0, (WLO, P0, P1, P2, P3, P4)) for sg in (-1, 1)}
SF = {sg: bk.stations(SA, EW[sg], 2.5) for sg in (-1, 1)}
G = {-1: GL, 1: GR}


def flat(mat, st, a, ya, b, yb, kind=C_KAPPE, u0=0.0):
    """waagerechter Streifen zwischen t = a(s) und b(s)"""
    for p, q in zip(st[:-1], st[1:]):
        w = abs(b(p) - a(p))
        k.quad(mat, V(p, a(p), ya(p)), V(q, a(q), ya(q)), V(q, b(q), yb(q)), V(p, b(p), yb(p)), up, [(p, u0), (q, u0), (q, u0 + w), (p, u0 + w)], kind=kind)


def deck():
    for sg in (-1, 1):
        st, g = ST[sg], G[sg]
        K, M = (lambda s, sg=sg: sg * KT), (ML if sg < 0 else MR)
        bk.road(k, st, g, K if sg < 0 else M, M if sg < 0 else K, parts=3)
        # Mittelkappe mit Bord zur Fahrbahn, innen die offene Fuge
        bk.kerb(k, st, g, M, -sg, up=UM, mat="bord_beton", head=0.0)
        flat("mittelkappe", st, lambda s: M(s) - sg * 0.02, lambda s: g(s) + UM, lambda s: MC(s) + sg * 0.10, lambda s: g(s) + UM)
        k.sweep("beton", [[V(s, MC(s) + sg * 0.10, g(s) + UM), V(s, MC(s) + sg * 0.10, GS(s) - 0.36)] for s in st], C_SIDE, closed=False, u=st, flip=1 if sg < 0 else -1)
        k.sweep("edelstahl", [[V(s, MC(s) + sg * 0.115, GS(s) - 0.36), V(s, MC(s) + sg * 0.115, GS(s) - 0.52), V(s, MC(s) + sg * 0.19, GS(s) - 0.52), V(s, MC(s) + sg * 0.19, GS(s) - 0.36)] for s in st],
                S_RAIL, closed=False, u=st, flip=-sg)
        # Seitenkappe bis zum Sockel der Glaswand, dahinter der Gehweg
        bk.kerb(k, st, g, K, sg, up=US, mat="bord_beton", head=0.16)
        flat("beton_hell", st, lambda s: sg * (KT + 0.18), lambda s: g(s) + US, lambda s: sg * (WT - 0.20), lambda s: GS(s) + US)
        P = [(WT - 0.20, US), (WT - 0.20, 0.37), (WT - 0.18, 0.39), (WT + 0.18, 0.39), (WT + 0.20, 0.37), (WT + 0.20, UW)]
        kinds = [C_SIDE, C_KAPPE, C_KAPPE, C_KAPPE, C_SIDE]
        k.sweep("sockel", [[V(s, sg * a, GS(s) + h) for a, h in P] for s in st], C_SIDE, closed=False, u=st, flip=sg, kinds=kinds, top=[GS(s) + 0.39 for s in st])
        for p, q in zip(st[:-1], st[1:]):
            c = [V(p, sg * (WT + 0.20), GS(p) + UW), V(q, sg * (WT + 0.20), GS(q) + UW), V(q, sg * (WE - 0.40), GS(q) + UW), V(p, sg * (WE - 0.40), GS(p) + UW)]
            k.quad("gehweg", *c, up, [(v[0], WE - abs(v[1])) for v in c])
        prof = [(-0.40, UW), (-0.36, UW + 0.04), (-0.03, UW + 0.03), (0.0, UW), (0.0, -0.36), (-0.03, -0.39), (-0.26, -0.39), (-0.30, -0.27)]
        bk.gesims(k, SF[sg], GS, lambda s: sg * WE, sg, prof, top=UW + 0.04)
        # Plattenunterseite: Kragarm, Feld zwischen den Kästen, inneres Feld bis zur Fuge
        c = lambda t, h: (lambda s: (sg * t, GS(s) - h))
        (i0, i1), (o0, o1) = BOX
        for a, b in ((c(WE - 0.29, 0.28), c(o1, SLAB)), (c(o0, SLAB), c(o0 - 1.0, 0.37)), (c(o0 - 1.0, 0.37), c(i1 + 1.0, 0.37)), (c(i1 + 1.0, 0.37), c(i1, SLAB)),
                     (c(i0, SLAB), c(i0 - 1.0, 0.37)), (c(i0 - 1.0, 0.37), lambda s: (MC(s) + sg * 0.10, GS(s) - 0.36))):
            bk.soffit(k, st, a, b)
        # Übergangskonstruktionen: Osten rechtwinklig, Westen schräg in Stücken
        lam(WLO - 1.2, 0.0, sg)
        lam(WLW + 0.9, SK, sg)
        for s in np.arange(-268, (205 if sg < 0 else 222), 20.0):
            bk.drain(k, s, sg * KT, g(s), sg)
    # Randlinien und Leitlinien, wo das Straßennetz schon wieder Gelände annimmt, das Deck aber noch liegt
    for sg, R, a in ((-1, RS, 211.3), (1, RN, 222.5)):
        g, b = G[sg], EW[sg] - 0.5
        for off, w, on in ((-6.775, 0.30, 0), (4.775, 0.30, 0), (-2.875, 0.15, 1), (0.875, 0.15, 1)):
            x = a
            while x < b:
                y = min(x + (6.0 if on else 5.0), b)
                q = [V(x, R(x) + sg * (off - w / 2), g(x) + 0.012), V(y, R(y) + sg * (off - w / 2), g(y) + 0.012), V(y, R(y) + sg * (off + w / 2), g(y) + 0.012), V(x, R(x) + sg * (off + w / 2), g(x) + 0.012)]
                k.quad("markierung", *q, up, [(v[0], v[1]) for v in q])
                x += 18.0 if on else 5.0


def lam(s0, sk, sg):
    """Lamellenfuge quer über Fahrbahn und Kappen, auch schräg"""
    g = G[sg]
    M = ML if sg < 0 else MR
    m = M(s0)
    for a, b, h in ((m, sg * KT, 0.0), (sg * (KT + 0.02), sg * (WT - 0.21), US), (sg * (WT + 0.21), sg * (WE - 0.42), UW), (MC(s0) + sg * 0.12, m - sg * 0.02, UM)):
        a, b = min(a, b), max(a, b)
        P = lambda t, d: V(s0 + sk * t + d, t, g(s0 + sk * t) + h)
        n = unit(V(sk, 1, 0))
        l = (P(b, 0) - P(a, 0)) / 2
        c = (P(b, 0) + P(a, 0)) / 2
        o = unit(V(1, -sk, 0))
        if h == 0.0:
            for d in np.linspace(-0.26, 0.26, 7):
                k.box("edelstahl", c + o * d + up * 0.003, l, o * 0.018, up * 0.012, S_RAIL)
            k.box("gummi", c - up * 0.003, l, o * 0.26, up * 0.010)
        else:
            k.box("edelstahl", c + up * 0.008, l, o * 0.30, up * 0.008, S_RAIL)


def spans():
    return ((WLO, P0, 4), (P0, P1, 6), (P1, P2, 10), (P2, P3, 6), (P3, P4, 5))


def steel():
    for sg in (-1, 1):
        for a, b in BOX:
            tc = sg * (a + b) / 2
            e = west(tc) + 0.5
            st = bk.stations(WLO - 0.7, e, 4.0, (P0, P1, P2, P3, P4))
            w = b - a
            bk.trough(k, st, tc, w, lambda s: w, ytop, ybot)
            for s in (WLO - 0.7, e):                       # Endquerscheibe
                q = [V(s, tc - w / 2, ybot(s)), V(s, tc + w / 2, ybot(s)), V(s, tc + w / 2, ytop(s)), V(s, tc - w / 2, ytop(s))]
                k.quad("stahl", *q, V(-1 if s < 0 else 1, 0, 0), kind=S_WELD)
            for s in (WLO + 6.2, P0 + 5.5, P3 - 5.5, P4 + 5.5, west(tc) - 6.5):     # Lüftungsgitter im Bodenblech
                y = ybot(s) - 0.048
                q = [V(s - 0.40, tc - 0.27, y), V(s + 0.40, tc - 0.27, y), V(s + 0.40, tc + 0.27, y), V(s - 0.40, tc + 0.27, y)]
                k.quad("rost", *q, -up, [(v[0], v[1]) for v in q])
        t0, t1 = BOX[0][1], BOX[1][0]
        for a, b, n in spans():                            # Querverbände zwischen den Kästen, rund 12,5 m Abstand
            for i in range(1, n):
                brace(a + (b - a) * i / n, sg, t0, t1)
        for f in np.linspace(0, 1, 6)[1:-1]:
            brace(P4 + 56.6 * f + SK * 0.5 * sg * 10.6 * f, sg, t0, t1)
        for f in (0.33, 0.66):
            brace(P5 + SK * sg * 10.6 + 40.4 * f, sg, t0, t1)
        for s in (WLO + 0.4, P0, P1, P2, P3, P4):          # Auflagerquerträger
            y0, y1 = ybot(s) + 0.35, ytop(s) - 0.35
            tc = sg * (t0 + t1) / 2
            h = (t1 - t0) / 2
            k.box("stahl", V(s, tc, (y0 + y1) / 2), V(0, h, 0), V(0.012, 0, 0), V(0, 0, (y1 - y0) / 2), S_WELD)
            for y in (y0, y1):
                k.box("stahl", V(s, tc, y), V(0, h, 0), V(0.22, 0, 0), V(0, 0, 0.018), S_WELD)
            for t in np.linspace(-h, h, 5)[1:-1]:
                k.box("stahl", V(s, tc + t, (y0 + y1) / 2), V(0, 0, (y1 - y0) / 2), V(0.18, 0, 0), V(0, 0.010, 0), S_WELD)


def brace(s, sg, t0, t1):
    """Rohr quer zwischen zwei Kästen mit Muffen, darüber zwei Streben zur Platte"""
    y = GS(s) - (SLAB + 0.52 * (height(s) - SLAB))
    tm = (t0 + t1) / 2
    k.tube("stahl", [V(s, sg * t0, y), V(s, sg * t1, y)], 0.095, 12, caps=(False, False))
    for a, b in ((t0, t0 + 0.30), (t1 - 0.30, t1)):
        k.tube("stahl", [V(s, sg * a, y), V(s, sg * b, y)], 0.150, 14)
    for a, b in ((t0 + 0.02, tm - 0.45), (t1 - 0.02, tm + 0.45)):
        k.tube("stahl", [V(s, sg * a, GS(s) - 0.98), V(s, sg * b, y + 0.10)], 0.055, 8)
        k.box("stahl", V(s, sg * (a + (0.10 if a < tm else -0.10)), GS(s) - 0.99), V(0, 0.12, 0), V(0.012, 0, 0), V(0, 0, 0.14), S_WELD)
    k.box("stahl", V(s, sg * tm, y + 0.10), V(0, 0.62, 0), V(0.012, 0, 0), V(0, 0, 0.09), S_WELD)


# ------------------------------------------------------------------------------------------------ Pfeiler
HW, HL, HE = 1.55, 21.60, 3.8                              # halbe Dicke, halbe Länge, Länge der gerundeten Köpfe


FELD = (-8.2, 11.8)                                         # ausgemauertes Mittelfeld der drei Pfeiler am Strom und im Vorland Kemnitz


def outline(s, hw, hl, he, seg=10):
    q, n = [], []
    for g in (1, -1):
        for i in range(seg + 1):
            w = g * math.pi * (1 - i / seg) if g > 0 else -math.pi * i / seg
            c, d = math.cos(w), math.sin(w)
            q.append((s + hw * c, g * (hl - he) + he * d))
            n.append(unit(V(c / hw, d / he, 0)))
    q.append(q[0])
    n.append(n[0])
    q = np.array(q)
    return q, n, np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]


def shell(mat, s, o, y0, y1, batter, stone, top, base, wet=0.0):
    d = batter * (y1 - y0)
    Q0, N, U = outline(s, HW + o + d, HL + o + d, HE)
    Q1, _, _ = outline(s, HW + o, HL + o, HE)
    L = Q0.shape[0] - 1
    for i in range(L):
        n = [unit(N[i] + up * batter), unit(N[i + 1] + up * batter)]
        # lange Seiten teilen, damit Verdeckung und Schmutz nicht über 35 m verlaufen
        m = 6 if U[i + 1] - U[i] > 5 else 1
        for j in range(m):
            f, g = j / m, (j + 1) / m
            a0, a1 = Q0[i] + (Q0[i + 1] - Q0[i]) * f, Q0[i] + (Q0[i + 1] - Q0[i]) * g
            b0, b1 = Q1[i] + (Q1[i + 1] - Q1[i]) * f, Q1[i] + (Q1[i + 1] - Q1[i]) * g
            u0, u1 = U[i] + (U[i + 1] - U[i]) * f, U[i] + (U[i + 1] - U[i]) * g
            k.quad(mat, V(*a0, y0), V(*a1, y0), V(*b1, y1), V(*b0, y1), [n[0], n[1], n[1], n[0]] if m == 1 else [n[0]] * 4, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)],
                   kind=0 if stone else C_SIDE, width=0.0 if stone else y1 - y0, top=top, base=base, wet=wet)
        kol.quad("kollision", V(*Q0[i], y0), V(*Q0[i + 1], y0), V(*Q1[i + 1], y1), V(*Q1[i], y1), uv=[(0, 0)] * 4)


def ring(mat, s, o, y, kind, inner=None):
    Q, _, _ = outline(s, HW + o, HL + o, HE)
    R = outline(s, HW + inner, HL + inner, HE)[0] if inner is not None else None
    for i in range(len(Q) - 1):
        if R is None:
            P = [V(s, 0, y), V(*Q[i], y), V(*Q[i + 1], y)]
            k.tri(mat, P, up, [(p[0], p[1]) for p in P], kind=kind, width=2.0)
            kol.tri("kollision", P, up, [(0, 0)] * 3)
        else:
            P = [V(*Q[i], y), V(*Q[i + 1], y), V(*R[i + 1], y), V(*R[i], y)]
            k.quad(mat, *P, up, [(p[0], p[1]) for p in P], kind=kind, width=0.0)


def wall(s, yg, ys, feld):
    """Pfeilerschaft in einem Zug, in Höhe und Länge geteilt, damit Verdeckung und Schmutz nicht über 35 m verlaufen.
    feld: Oberkante des ausgemauerten Mittelfelds, None ohne"""
    Q, N, U = outline(s, HW, HL, HE)
    rows = [yg - 1.8, yg - 0.1, yg + 0.8, yg + 2.6, ys - 1.0, ys]
    if feld is not None:
        rows = sorted(rows + [feld])
    rows = [y for q, y in enumerate(rows) if q == 0 or y - rows[q - 1] > 0.05]
    for i in range(len(Q) - 1):
        cut = [0.0, 1.0]
        if U[i + 1] - U[i] > 5:
            a, b = Q[i][1], Q[i + 1][1]
            cut = sorted({0.0, 1.0} | {(v - a) / (b - a) for v in (-13.0, FELD[0], -3.0, 3.0, 7.5, FELD[1])})
        for f, g in zip(cut[:-1], cut[1:]):
            A, B = Q[i] + (Q[i + 1] - Q[i]) * f, Q[i] + (Q[i + 1] - Q[i]) * g
            u0, u1 = U[i] + (U[i + 1] - U[i]) * f, U[i] + (U[i + 1] - U[i]) * g
            n = [N[i], N[i + 1]] if len(cut) == 2 else [unit(V(math.copysign(1, Q[i][0] - s), 0, 0))] * 2
            for y0, y1 in zip(rows[:-1], rows[1:]):
                innen = feld is not None and len(cut) > 2 and FELD[0] < (A[1] + B[1]) / 2 < FELD[1] and y1 <= feld + 0.01
                k.quad("sandstein_rot", V(*A, y0), V(*B, y0), V(*B, y1), V(*A, y1), [n[0], n[1], n[1], n[0]], [(u0, y0), (u1, y0), (u1, y1), (u0, y1)],
                       kind=9 if innen else 0, width=0.0, top=ys, base=yg)
        kol.quad("kollision", V(*Q[i], rows[0]), V(*Q[i + 1], rows[0]), V(*Q[i + 1], ys), V(*Q[i], ys), uv=[(0, 0)] * 4)
    return lambda e: (lambda t, y: (U[10] + (HL - HE) - t, y) if e > 0 else (U[21] + (HL - HE) + t, y))


# Bemalung je (Pfeiler, Seite): Motiv, u und v der Mitte (u von vorn nach rechts, v über Gelände), Maßstab, Neigung. Nach Fotos
# angeordnet: (1, 1) Kaditzer Strompfeiler zwei Reihen (September 2025, März 2026), (2, 1) ein Stück über der Reihe (März 2026),
# (3, 1) Reihe aus einzelnen Stücken, eines darüber (Mai 2025), (1, -1) und (2, -1) vom Schiff (September 2025). (0, ±1),
# (3, -1) und (4, -1) aus Übersichtsfotos nur in der Menge belegt, (4, 1) ohne Beleg und sauber.
PAINT = {
    (1, 1): (("S3", -11.4, 4.12, (1.40, .93), 1.0), ("S2", .9, 4.05, (1.22, 1.0), -.8), ("S1", -12.9, 1.36, (.96, .93), 0), ("S4", -4.3, 1.33, (1.12, 1.08), .6),
             ("B4", 2.0, .95, .62, 3), ("S8", 9.4, 1.30, (1.0, 1.03), -.5), ("K2", 15.5, 1.75, 1.6, 4), ("K7", 15.6, .48, .95, -3), ("P2", 7.6, 3.2, 1.1, 0), ("K5", -16.2, 5.9, 1.5, 0)),
    (1, -1): (("S6", -13.9, 1.08, 1.0, -1), ("B1", -8.6, 1.22, 1.08, 2), ("S7", -2.4, 1.18, .98, 0), ("P1", 3.4, 1.05, 1.0, 0), ("B2", 3.7, 1.05, .74, -4),
              ("S9", 9.6, 1.35, 1.02, .5), ("W2", 15.4, 1.0, .95, 5), ("K4", -5.6, 2.7, 1.5, 6), ("K1", 13.0, 2.9, 1.3, -4)),
    (2, 1): (("S2", -13.2, 1.16, (.92, .86), 0), ("S6", -6.1, 1.02, .98, 1.5), ("S5", -2.0, 3.55, (.86, .80), -1), ("S8", 2.4, 1.18, .92, 0), ("P5", 10.2, .95, 1.15, 0),
             ("K8", 10.5, 1.0, 1.5, -5), ("W4", 14.6, 1.0, .85, 3), ("K9", -.6, 2.35, 1.1, 2)),
    (2, -1): (("P3", -13.6, 1.12, 1.0, 0), ("K5", -14.4, 1.25, 1.6, 0), ("S4", -6.9, 1.16, .86, -.8), ("B3", 1.2, 1.15, .92, 2), ("K3", 5.4, 1.3, 1.6, 5), ("S9", 11.2, 1.18, (.95, .88), 0)),
    (3, 1): (("P4", -15.6, 1.0, 1.1, 0), ("K2", -16.3, 1.35, 1.0, 5), ("K6", -14.4, .95, 1.5, -4), ("S6", -10.8, .92, .80, 0), ("B2", -8.7, 3.0, 1.06, 2.5), ("S4", -4.1, 1.12, .90, -.5),
             ("W1", 1.9, 1.35, 1.15, 6), ("S9", 7.3, 1.12, (.96, .84), 0), ("S7", 14.2, .98, .84, 1.5), ("K7", 11.2, 2.45, 1.4, -2)),
    (3, -1): (("S5", -13.1, 1.28, .94, 0), ("K1", -8.4, 1.1, 1.5, 4), ("P2", -2.6, .95, 1.25, 0), ("B6", 2.7, 1.08, .98, -2), ("S6", 11.4, 1.08, 1.05, 1), ("K0", 7.0, 1.6, 1.3, -6)),
    (0, 1): (("S1", -12.0, 1.27, .90, .4), ("K5", -5.6, 1.35, 1.8, 0), ("W5", -1.2, 1.05, 1.1, -5), ("P1", 6.4, 1.15, 1.05, 0), ("S9", 12.6, 1.18, .90, 0)),
    (0, -1): (("S7", -8.6, 1.16, 1.0, -1), ("W2", -2.4, 1.05, 1.1, 4), ("K4", 1.6, 1.4, 1.6, 0), ("S6", 7.0, 1.03, 1.0, 0), ("K9", 12.6, 1.2, 1.5, 3)),
    (4, -1): (("B5", -9.4, 1.12, .95, 2), ("P5", -3.2, .95, 1.1, 0), ("K2", -2.8, 1.05, 1.1, -3), ("W3", 3.6, 1.10, 1.05, 0)),
}
# Widerlager: links ein kleines gelbes, dann drei große Silberstücke (Foto 2019), West nur vereinzelt
PAINT_WL = {1: (("W1", -14.4, 1.05, .85, 4), ("S3", -7.6, 1.36, .94, 0), ("S5", .4, 1.32, .98, -.8), ("S2", 9.4, 1.24, (.98, .95), .4), ("K7", 15.6, 1.2, 1.4, 5)),
            -1: (("S7", -10.8, 1.15, .95, 1), ("P1", -4.0, 1.1, 1.0, 0), ("K8", -4.4, 1.2, 1.5, -4), ("B4", 4.6, 1.05, .9, 2), ("K6", 9.8, 1.1, 1.8, 0))}
# Glaswand je Seite: Motiv, s der Mitte, Höhe über der Unterkante, Maßstab, Neigung; vor allem über Pfeilern und nahe den Enden erreichbar
PAINT_GLAS = {-1: (("S6", -254, .70, .68, 0), ("K7", -247, .75, 1.7, 0), ("W2", -224, .71, .84, 1), ("S7", -152, .70, .62, 0), ("K0", -146, .8, 1.5, 0), ("W4", -20, .72, .90, 0), ("S4", 56, .68, .58, 0), ("K2", 63, .75, 1.4, 0), ("W3", 122, .74, .80, -2)),
              1: (("S9", -262, .70, .56, 0), ("W5", -255, .72, .85, 0), ("K5", -220, .72, 1.5, 0), ("S5", -149, .70, .54, 0), ("B6", -141, .70, .72, 0), ("K1", 52, .7, 1.8, 0), ("S6", 60, .70, .68, 0))}


def piers():
    for i, s in enumerate((P0, P1, P2, P3, P4)):
        yg = TERR[s]
        yt = ybot(s) - 0.69                                # Oberkante Pfeilerkopf
        ys = yt - 1.02
        stone = wall(s, yg, ys, {1: -3.43, 2: -1.65, 3: -0.95}.get(i))
        shell("beton_kopf", s, 0.05, ys, yt, 0.0, False, yt, ys)
        ring("beton_kopf", s, 0.05, yt, C_KAPPE)
        for sg in (-1, 1):
            for a, b in BOX:
                bk.bearing(k, s, sg * (a + b) / 2, yt, ybot(s) - 0.04, 0.44)
        for e in (-1, 1):
            bm.setzen(k, bm.stirn(s, e, 0.0, lambda y: HW, yg, 3.0, stone(e)), (-17.55, 17.55, 0.02, ys - yg - 0.05), PAINT.get((i, e), ()), "graffiti_stein", ort="Pfeiler %d Seite %d" % (i, e))
    for sg in (-1, 1):                                     # Rundstützen zwischen Bahn und Meißner Landstraße
        for a, b in BOX:
            t = sg * (a + b) / 2
            s = P5 + SK * t
            yt = ybot(s) - 0.52
            yg = {-1: 1.4, 1: -1.9}[sg] if abs(t) > 10 else 1.7
            k.tube("beton", [V(s, t, y) for y in np.linspace(-4.2, yt, 6)], 0.85, 28, C_SIDE, caps=(False, True), top=yt, base=yg)
            bk.bearing(k, s, t, yt, ybot(s) - 0.04, 0.40, 0.35)
            kol.tube("kollision", [V(s, t, -4.2), V(s, t, yt)], 0.85, 12)


# ------------------------------------------------------------------------------------------------ Widerlager
def abutment(s0, sk, e, bf, be, yg, T=20.9):
    """Naturstein-Widerlager: geneigte Stirn mit Auflagerbank, in der Mitte und außen bis zur Platte hochgezogen.
    e: Blickrichtung der Stirn, bf/be: Anzug vorn und an den Enden"""
    L = lambda t: s0 + sk * t
    ys = lambda t: GS(L(t)) - 4.08 - 0.62                  # Auflagerbank
    yo = lambda t: GS(L(t)) - 0.37                         # Unterkante Platte
    yb = yg - 2.0
    n = unit(V(e, -e * sk, bf * math.hypot(1, sk)))
    X = lambda t, y: V(L(t) + e * (1.1 + (ys(t) - y) * bf), t, y)
    Te = lambda y: T + be * (6.0 - y) if s0 < 0 else T + be * (13.0 - y)
    cuts = [-1.0, -17.95, -3.25, 3.25, 17.95, 1.0]
    face = lambda i, y: math.copysign(Te(y), cuts[i]) if abs(cuts[i]) == 1.0 else cuts[i]
    back = -1.5
    for i in range(5):
        block = i % 2 == 0
        m = 1 if i in (0, 4) else (2 if i == 2 else 4)
        for j in range(m):
            tt = lambda f, y: face(i, y) + (face(i + 1, y) - face(i, y)) * f
            f, g = j / m, (j + 1) / m
            ya, yc = ys(tt(f, 2.0)), ys(tt(g, 2.0))
            q = [X(tt(f, yb), yb), X(tt(g, yb), yb), X(tt(g, yc), yc), X(tt(f, ya), ya)]
            k.quad("sandstein_rot", *q, n, [(-e * v[1] * math.hypot(1, sk), v[2]) for v in q], kind=0, width=0.0, top=ya, base=yg)
            kol.quad("kollision", *q, uv=[(0, 0)] * 4)
            if block:
                yq, yr = yo(tt(f, ya)), yo(tt(g, yc))
                q = [q[3], q[2], X(tt(g, yr), yr), X(tt(f, yq), yq)]
                k.quad("sandstein_rot", *q, n, [(-e * v[1] * math.hypot(1, sk), v[2]) for v in q], kind=0, width=0.0, top=yq, base=yg)
                kol.quad("kollision", *q, uv=[(0, 0)] * 4)
        if not block:                                      # Bank, Betonbalken, Kammerwand
            a, b = cuts[i], cuts[i + 1]
            A = lambda t, o, y: V(L(t) + e * o, t, y)
            q = [A(a, 1.1, ys(a)), A(b, 1.1, ys(b)), A(b, back, ys(b)), A(a, back, ys(a))]
            k.quad("beton", *q, up, [(v[1], v[0]) for v in q], kind=C_KAPPE)
            secs = [[A(t, 1.24, ys(t) + 0.02), A(t, 1.24, ys(t) - 0.56), A(t, 0.6, ys(t) - 0.56), A(t, 0.6, ys(t) + 0.02)] for t in (a + 0.02, (a + b) / 2, b - 0.02)]
            k.sweep("beton_kopf", secs, C_SIDE, caps=(True, True), top=ys((a + b) / 2) + 0.02)
            q = [A(a, back, ys(a)), A(b, back, ys(b)), A(b, back, yo(b)), A(a, back, yo(a))]
            k.quad("beton", *q, unit(V(e, -e * sk, 0)), [(v[1], v[2]) for v in q], kind=C_SIDE)
            for t, g in ((a, 1), (b, -1)):                 # Wangen der hochgezogenen Blöcke
                q = [A(t, 1.1, ys(t)), A(t, back, ys(t)), A(t, back, yo(t)), X(t, yo(t))]
                k.quad("sandstein_rot", *q, V(0, g, 0), [(v[0], v[2]) for v in q], kind=0, width=0.0, top=yo(t), base=yg)
    for sg in (-1, 1):
        for a, b in BOX:
            t = sg * (a + b) / 2
            s = L(t) + e * 0.35
            bk.bearing(k, s, t, ys(t), ybot(s) - 0.04, 0.36, 0.35)
        # Flügelwand bis zum Damm, Fuge zum Gesims
        s1 = SA if e > 0 else EW[sg]
        n2 = unit(V(0, sg, be))
        W = lambda s, y: V(s, sg * Te(y), y)
        t = sg * T
        b0 = L(t) + e * back
        yq = yo(t)
        q = [X(sg * Te(yb), yb), W(b0, yb), W(b0, GS(b0) - 0.37), X(sg * Te(yq), yq)]
        k.quad("sandstein_rot", *q, n2, [(v[0], v[2]) for v in q], kind=0, width=0.0, top=yq, base=yg)
        kol.quad("kollision", *q, uv=[(0, 0)] * 4)
        d = np.linspace(b0, s1, 6)
        for a, b in zip(d[:-1], d[1:]):
            q = [W(a, yb), W(b, yb), W(b, GS(b) - 0.37), W(a, GS(a) - 0.37)]
            k.quad("sandstein_rot", *q, n2, [(v[0], v[2]) for v in q], kind=0, width=0.0, top=GS(a) - 0.37, base=yg)
            kol.quad("kollision", *q, uv=[(0, 0)] * 4)
    hy = math.hypot(1, sk)
    bm.setzen(k, lambda u, v: (X(-e * u / hy, yg + v), n, (u, yg + v)), (-17.0, 17.0, 0.02, 5.0), PAINT_WL[e], "graffiti_stein", ort="Widerlager %d" % e)


# ------------------------------------------------------------------------------------------------ Wiederholteile
LF = 2.222                                                 # Pfostenabstand Geländer und Glaswand


def bar_fence(L=LF, H=1.30, foot=0.14):
    """Geländer mit neun waagerechten Lamellen, Pfosten außen am Gesims verschraubt, roter Handlauf"""
    r = Kit(1000.0)
    m = "gelaender"
    r.box(m, V(0, foot, H / 2 - 0.02), V(0, 0.032, 0), V(0.010, 0, 0), V(0, 0, H / 2 - 0.02), S_RAIL)
    r.box(m, V(0, -0.022, -0.13), V(0, 0.018, 0), V(0.045, 0, 0), V(0, 0, 0.17), S_RAIL)
    r.box(m, V(0, foot / 2 - 0.01, 0.045), V(0, foot / 2 + 0.03, 0), V(0.010, 0, 0), V(0, 0, 0.04), S_RAIL)
    for y in (-0.05, -0.22):
        r.tube(m, [V(0, -0.035, y), V(0, -0.058, y)], 0.014, 6)
    for i in range(9):
        y = 0.15 + i * 0.118
        r.box(m, V(L / 2, foot, y), V(L / 2, 0, 0), V(0, 0.020, 0.006), V(0, -0.002, 0.006), S_RAIL, caps=(False, False))
    r.tube("holm", [V(0, foot, H), V(L, foot, H)], 0.032, 10, caps=(False, False))
    r.tube("holm_fern", [V(0, foot, H), V(L, foot, H)], 0.034, 4, caps=(False, False))
    r.quad("gelaender_fern", V(0, foot, 0.13), V(L, foot, 0.13), V(L, foot, H - 0.18), V(0, foot, H - 0.18), V(0, -1, 0), [(0, 0), (L, 0), (L, 1), (0, 1)])
    return r


def screen(L=LF, H=3.22):
    """Glaswand auf dem Sockel: Pfosten mit Deckblech, zwei Scheiben mit Drahteinlage übereinander, Fangseile"""
    r = Kit(1000.0)
    m = "wandpfosten"
    r.box(m, V(0, 0, H / 2), V(0, 0, H / 2), V(0.030, 0, 0), V(0, 0.055, 0), S_RAIL)
    for sg in (-1, 1):
        for a, b in ((0.0, 1.62), (1.64, H - 0.06)):
            r.box(m, V(0, sg * 0.062, (a + b) / 2), V(0, 0, (b - a) / 2), V(0.075, 0, 0), V(0, 0.006, 0), S_RAIL)
        for y in (0.20, 0.72, 1.20, 1.90, 2.45, H - 0.28):
            r.tube(m, [V(0, sg * 0.068, y), V(0, sg * 0.082, y)], 0.020, 8)
        r.box(m, V(0, sg * 0.10, -0.004), V(0.13, 0, 0), V(0, 0.05, 0), V(0, 0, 0.012), S_RAIL)
    for y, h in ((0.05, 0.025), (H - 0.02, 0.028)):
        r.box(m, V(L / 2, 0, y), V(L / 2 - 0.03, 0, 0), V(0, 0.022, 0), V(0, 0, h), S_RAIL, caps=(False, False))
    r.box("gummi", V(L / 2, 0, 1.63), V(L / 2 - 0.03, 0, 0), V(0, 0.012, 0), V(0, 0, 0.012), S_RAIL, caps=(False, False))
    q = [(0.03, 0.07), (L - 0.03, 0.07), (L - 0.03, H - 0.04), (0.03, H - 0.04)]
    r.quad("glas_draht", *[V(x, 0, y) for x, y in q], V(0, -1, 0), q)
    for x0, g in ((0.24, 1), (L - 0.24, -1)):              # Fangseil der oberen Scheibe
        r.tube(m, [V(x0, -0.03, H - 0.26), V(x0, 0.03, H - 0.26)], 0.026, 10)
        P = [V(x0 - g * (0.17 * f + 0.05 * math.sin(math.pi * f) * -1.0), -0.034, H - 0.30 - 0.34 * math.sin(math.pi * 0.72 * f)) for f in np.linspace(0, 1, 7)]
        r.tube(m, P, 0.005, 4, caps=(False, False))
    f = m + "_mittel"
    r.box(f, V(0, 0, H / 2), V(0, 0, H / 2), V(0.030, 0, 0), V(0, 0.055, 0), S_RAIL, caps=(False, True))
    for sg in (-1, 1):
        for a, b in ((0.0, 1.62), (1.64, H - 0.06)):
            for d in (0.056, 0.068):
                r.quad(f, V(-0.075, sg * d, a), V(0.075, sg * d, a), V(0.075, sg * d, b), V(-0.075, sg * d, b), V(0, sg if d > 0.06 else -sg, 0), kind=S_RAIL)
        r.quad(f, *[V(a * 0.13, sg * 0.10 + b * 0.05, 0.008) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], V(0, 0, 1), kind=S_RAIL)
    for y, h in ((0.05, 0.025), (H - 0.02, 0.028)):
        r.box(f, V(L / 2, 0, y), V(L / 2 - 0.03, 0, 0), V(0, 0.022, 0), V(0, 0, h), S_RAIL, caps=(False, False))
    f = m + "_fern"
    r.box(f, V(0, 0, H / 2), V(0, 0, H / 2), V(0.075, 0, 0), V(0, 0.068, 0), S_RAIL, caps=(False, True))
    for y, h in ((0.05, 0.025), (H - 0.02, 0.028)):
        r.doppel(f, 0.075, L - 0.075, -0.022, 0.022, y - h, y + h)
    return r


def reihen():
    fe = lambda sg, a, b, w, y, l: bk.places(l, a, b, w, y, sides=(sg,))
    edge = lambda sg, s: sg * WE
    wall = lambda sg, s: sg * WT
    feld = fe(-1, SA + 0.3, EW[-1], edge, lambda s: GS(s) + UW + 0.03, LF) + fe(1, SA + 0.3, EW[1], edge, lambda s: GS(s) + UW + 0.03, LF)
    wand = fe(-1, SA + 0.3, EW[-1], wall, lambda s: GS(s) + 0.39, LF) + fe(1, SA + 0.3, EW[1], wall, lambda s: GS(s) + 0.39, LF)
    pl = []
    for sg, b in ((-1, 211.0), (1, 222.0)):                # außen vor der Glaswand
        pl += fe(sg, -283.0, b, lambda g, s: g * (KT + 0.62), lambda s: GS(s) + US, 2.0)
    mitte = []                                             # Mittelstreifen: Holme zu den Fahrbahnen gewandt
    for sg, M, b in ((-1, ML, 211.0), (1, MR, 222.0)):
        n = int((b + 283.0) / 2.0)
        for i in range(n):
            p, q = -283.0 + 2.0 * i, -283.0 + 2.0 * (i + 1)
            x = lambda s: M(s) - sg * 0.34
            r = [round(float(v), 4) for v in (p, sg * x(p), G[sg](p) + UM, q, sg * x(q), G[sg](q) + UM)]
            mitte.append([sg] + r)
    return [(bar_fence(), feld, LF), (screen(), wand, LF), (bk.super_rail(2.0, 0.90), pl, 2.0), (turned(bk.super_rail(2.0, 0.85)), mitte, 2.0)]


def turned(r):
    """Netz um die Hochachse gedreht: Holm zeigt nach außen"""
    for b in r.b.values():
        P, N = np.array(b["p"], float), np.array(b["n"], float)
        b["p"] = list(np.stack([2.0 - P[:, 0], -P[:, 1], P[:, 2]], 1))
        b["n"] = list(np.stack([-N[:, 0], -N[:, 1], N[:, 2]], 1))
    return r


def extras():
    # Schriftzüge auf den Scheiben, vor allem über Pfeilern und nahe den Enden erreichbar
    for sg, L in PAINT_GLAS.items():                       # u nach rechts gelesen: außen im Osten nach Norden, im Westen nach Süden
        bm.setzen(k, lambda u, v: (V(sg * u, sg * (WT + 0.063), GS(sg * u) + 0.51 + v), V(0, sg, 0), (u, v)), (-300.0, 300.0, 0.0, 1.42),
                  [(m, sg * s, v, ms, w) for m, s, v, ms, w in L], ort="Glaswand %d" % sg)


def collider():
    q = lambda *p: kol.quad("kollision", *p, uv=[(0, 0)] * 4)
    for sg in (-1, 1):
        g, M = G[sg], ML if sg < 0 else MR
        for a, b in zip(ST[sg][:-1], ST[sg][1:]):
            q(V(a, sg * KT, g(a)), V(b, sg * KT, g(b)), V(b, M(b), g(b)), V(a, M(a), g(a)))
            x = lambda s: M(s) - sg * 0.24                 # Leitplanke Mitte
            q(V(a, M(a), g(a) + UM), V(b, M(b), g(b) + UM), V(b, MC(b), g(b) + UM), V(a, MC(a), g(a) + UM))
            q(V(a, x(a), g(a)), V(b, x(b), g(b)), V(b, x(b), g(b) + 0.95), V(a, x(a), g(a) + 0.95))
            p = sg * (KT + 0.52)
            q(V(a, sg * KT, g(a)), V(b, sg * KT, g(b)), V(b, sg * KT + sg * 0.05, g(b) + US), V(a, sg * KT + sg * 0.05, g(a) + US))
            q(V(a, sg * KT, g(a) + US), V(b, sg * KT, g(b) + US), V(b, sg * WT, GS(b) + US), V(a, sg * WT, GS(a) + US))
            q(V(a, p, g(a)), V(b, p, g(b)), V(b, p, g(b) + 1.0), V(a, p, g(a) + 1.0))
            for w, h in ((WT, 3.6), (WE - 0.14, 1.35)):
                q(V(a, sg * w, GS(a) - 0.3), V(b, sg * w, GS(b) - 0.3), V(b, sg * w, GS(b) + h), V(a, sg * w, GS(a) + h))
            q(V(a, sg * WT, GS(a) + UW), V(b, sg * WT, GS(b) + UW), V(b, sg * WE, GS(b) + UW), V(a, sg * WE, GS(a) + UW))
            q(V(a, MC(a), GS(a) - 0.4), V(b, MC(b), GS(b) - 0.4), V(b, sg * WE, GS(b) - 0.4), V(a, sg * WE, GS(a) - 0.4))
        for x, y in BOX:
            tc = sg * (x + y) / 2
            sb = bk.stations(WLO, west(tc), 12.0, (P1, P2))
            for a, b in zip(sb[:-1], sb[1:]):
                q(V(a, sg * x, ybot(a)), V(b, sg * x, ybot(b)), V(b, sg * y, ybot(b)), V(a, sg * y, ybot(a)))
                for t in (x, y):
                    q(V(a, sg * t, ybot(a)), V(b, sg * t, ybot(b)), V(b, sg * t, ytop(b)), V(a, sg * t, ytop(a)))


MATS = {"stahl": ("#a9c9b4", 0.45, 0), "beton": ("#a39d90", 0.9, 0), "beton_hell": ("#b3ada0", 0.9, 0), "beton_brett": ("#8d8375", 0.9, 0), "beton_kopf": ("#b7b4a4", 0.9, 0),
        "sandstein_rot": ("#8d6458", 0.9, 0), "gesims": ("#9f988a", 0.9, 0), "sockel": ("#8b7866", 0.9, 0), "gehweg": ("#a8a196", 0.9, 0), "mittelkappe": ("#a39c90", 0.9, 0),
        "bord_beton": ("#a49d92", 0.8, 0), "asphalt": ("#6a6a6c", 0.9, 0), "markierung": ("#e4e4de", 0.7, 0), "edelstahl": ("#8d9092", 0.4, 0.7), "gummi": ("#151515", 0.9, 0),
        "rost": ("#3a3b3c", 0.6, 0.3), **bm.MATS, "gelaender": ("#6c7072", 0.45, 0.2), "holm": ("#9c2f35", 0.4, 0), "planke": ("#9da2a4", 0.45, 0.6),
        "wandpfosten": ("#a5a5a2", 0.5, 0.3), "glas_draht": ("#9fb6bb", 0.1, 0), "gelaender_fern": ("#6c7072", 0.5, 0), "kollision": ("#ff00ff", 1, 0)}


def parts():
    deck()
    steel()
    piers()
    abutment(WLO, 0.0, 1, 0.55, 0.20, TERR[WLO])
    abutment(WLW, SK, -1, 0.05, 0.03, 2.6)
    extras()


def main():
    kit.reset()
    parts()
    collider()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    if not fast:
        k.bake_ao(skip=("markierung",), late=bm.LAGEN)
    k.build(MATS)
    k.fern(__file__, MATS, skip=("markierung",), late=bm.LAGEN)
    R = reihen()
    for (r, plz, _), nm in zip(R, ("FELD_", "WAND_", "PLANKE_", "MITTE_")):
        if not fast:
            r.bake_ao(rays=16, reach=0.4, skip=("gelaender_fern", "glas_draht"))
        r.build(MATS, nm)
        print(nm, r.tris(), "x", len(plz))
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": R[0][1],
               "reihen": {"WAND": {"len": LF, "platz": R[1][1]}, "PLANKE": {"len": 2.0, "platz": R[2][1]}, "MITTE": {"len": 2.0, "platz": R[3][1]}},
               "einzeln": {}, "licht": {}}, open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
