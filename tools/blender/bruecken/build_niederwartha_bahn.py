"""Eisenbahnbrücke Niederwartha (Strecke Berlin-Dresden): drei Felder zu 64 m mit je einem Stahltrog pro Gleis auf den
Sandsteinpfeilern der alten Brücke, beidseits Vorlandbrücken aus Betonbalken, Geh- und Radweg auf der Ostseite.

Quellen: docs/bruecken.md. Achsen der Pfeiler und Querschnitt aus DOM1, Träger, Pfeilerköpfe und Mast aus der Rückrechnung
zweier Fotos (Kamera gemeinsam mit dem Pylon der Straßenbrücke bestimmt), Breiten aus DOP20.
s läuft vom Cossebauder Ende (-207) nach Radebeul (159), t nach Osten, Schienenoberkante y = 0.

Aufruf: blender -b -P build_niederwartha_bahn.py -- <ausgabe.glb> [--schnell]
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
from kit import Kit, Line, V, unit, boxsec, C_SIDE, C_PIER, C_SOFFIT, C_KAPPE, S_WELD, S_RIVET, S_RAIL

OUT = kit.args()[0] if kit.args() else "niederwartha_bahn.glb"
ORIGIN = (-8673.5, -5280.6)
AXIS = (-0.2453, -0.9694)
SA, SE = -207.0, 159.0
WLS, WLN = -204.5, 151.8                                   # Widerlager
M1, M2 = -109.65, 81.5                                     # Endpfeiler der Strombrücke
RIVER = (M1, -45.9, 18.0, M2)                             # Achsen der großen Pfeiler, 63,7 m
SOUTH = (-181.3, -157.3, -133.3)
NORTH = (105.6, 128.4)
YB = -0.175                                                # Schotter
TW, TE = -7.70, 8.35                                       # Außenkanten der Strombrücke
BOX = ((-4.95, -1.15), (1.10, 4.90))                       # Bodenbleche der beiden Tröge
YU = -2.05                                                 # Unterkante
YP = 1.08                                                  # Dienststege in Höhe der Trogwände
YW = 0.33                                                  # Geh- und Radweg
TERR = Line([(-207, -5), (-197, -8.2), (-160, -9.0), (-109, -9.0), (-90, -9.6), (-72, -12.3), (-46, -12.6), (18, -12.8), (70, -12.6), (82, -11.6), (106, -10.4), (128, -10.5), (150, -8.6), (159, -4)])

k = Kit(60.0)
kol = Kit(100000.0)
up = V(0, 0, 1)


def strip(mat, st, t0, y0, t1, y1, n, kind=S_WELD, u0=0.0, **kw):
    """ebener Längsstreifen zwischen (t0, y0) und (t1, y1)"""
    w = math.hypot(t1 - t0, y1 - y0)
    n = unit(V(*n))
    for a, b in zip(st[:-1], st[1:]):
        k.quad(mat, V(a, t0, y0), V(b, t0, y0), V(b, t1, y1), V(a, t1, y1), n, [(a, u0), (b, u0), (b, u0 + w), (a, u0 + w)], kind=kind, width=w, **kw)


def profile(mat, st, q, kind=S_WELD, **kw):
    """Längsprofil mit geschlossenem Querschnitt q = [(t, y), ...]"""
    st = st[:-1:2] + [st[-1]]                              # Zwischenpunkte für Verdeckung und Kachelung
    k.sweep(mat, [[V(s, t, y) for t, y in q] for s in st], kind, u=list(st), **kw)


# ------------------------------------------------------------------------------------------------ Strombrücke
def steel():
    L = bk.stations(M1 + 0.75, M2 - 0.75, 6.393, RIVER)
    for i, (a, b) in enumerate(BOX):
        sg = -1 if i == 0 else 1
        wo, wi = (a, b) if sg < 0 else (b, a)              # äußerer, innerer Steg
        for t, o in ((wo, sg), (wi, -sg)):                 # Stege stehen 12 cm innerhalb der Bodenblechkante
            f = t - o * 0.12
            strip("stahl", L, f, YU + 0.03, f, YP - 0.03, (0, o, 0), top=YP)
            profile("stahl", L, [(t + o * 0.02, YU), (t - o * 0.30, YU), (t - o * 0.30, YU + 0.035), (t + o * 0.02, YU + 0.035)])
        strip("stahl", L, a + 0.28, YU + 0.02, b - 0.28, YU + 0.02, (0, 0, -1), kind=S_WELD)
        # Längsstöße der Bodenbleche als flache Laschen, Innenseite der Trogwände über dem Schotter
        for t in (a + (b - a) * 0.36, a + (b - a) * 0.66):
            profile("stahl", L, [(t - 0.02, YU + 0.012), (t + 0.02, YU + 0.012), (t + 0.02, YU + 0.03), (t - 0.02, YU + 0.03)])
        for t, o in ((a + 0.14, 1), (b - 0.14, -1)):       # 2 cm innerhalb der Stege
            strip("stahl", L, t, YB - 0.1, t, YP - 0.02, (0, o, 0), top=YP)
            strip("rost", L, t + o * 0.01, YB - 0.05, t + o * 0.01, YB + 0.10, (0, o, 0), kind=0)
    # Schotterbett
    for a, b in BOX:
        strip("schotter", L, a + 0.10, YB, b - 0.10, YB, (0, 0, 1), kind=C_KAPPE)
    # Dienststege: West außen, Mitte (mit Lichtspalt), Ost innen; Riffelblech auf den Trogwänden
    for a, b in ((TW + 0.12, BOX[0][0] + 0.12), (BOX[0][1] - 0.12, 0.05), (0.13, BOX[1][0] + 0.12), (BOX[1][1] - 0.12, 6.05)):
        strip("steg", L, a, YP, b, YP, (0, 0, 1))
        strip("stahl", L, a, YP - 0.02, b, YP - 0.02, (0, 0, -1), kind=0)
    # Geh- und Radweg auf Kragarmen, darunter Trapezrippen
    strip("wegbelag", L, 6.05, YW, TE - 0.14, YW, (0, 0, 1), kind=C_KAPPE)
    strip("stahl", L, 4.80, YW - 0.03, TE - 0.02, YW - 0.03, (0, 0, -1), kind=0)
    strip("stahl", L, 6.05, YW, 6.05, YP - 0.02, (0, 1, 0), top=YP)
    for t in (5.35, 5.85, 6.85, 7.35, 7.85):
        profile("stahl", L, [(t - 0.13, YW - 0.03), (t - 0.07, YW - 0.21), (t + 0.07, YW - 0.21), (t + 0.13, YW - 0.03)])
    for t in (-5.5, -6.05, -6.95):
        profile("stahl", L, [(t - 0.11, YP - 0.02), (t - 0.06, YP - 0.18), (t + 0.06, YP - 0.18), (t + 0.11, YP - 0.02)])
    # Gesimsbleche
    profile("stahl_gesims", L, [(TE - 0.03, YW - 0.56), (TE, YW - 0.56), (TE, YW + 0.02), (TE - 0.14, YW + 0.02), (TE - 0.14, YW), (TE - 0.03, YW - 0.01)])
    profile("stahl_gesims", L, [(TW + 0.03, YP - 0.50), (TW, YP - 0.50), (TW, YP + 0.02), (TW + 0.14, YP + 0.02), (TW + 0.14, YP), (TW + 0.03, YP - 0.01)])
    # Längsträger unter den Kragarmen
    for t, y1, y0 in ((6.34, YW - 0.21, -0.78), (-6.45, YP - 0.18, 0.02)):
        profile("stahl", L, [(t - 0.11, y0), (t + 0.11, y0), (t + 0.11, y0 + 0.02), (t + 0.008, y0 + 0.02), (t + 0.008, y1), (t - 0.008, y1), (t - 0.008, y0 + 0.02), (t - 0.11, y0 + 0.02)])
    # Kragarme alle 6,4 m
    for s in L[1:-1]:
        for th in (0,):
            q = [V(s, 4.78, YW - 0.04), V(s, TE - 0.03, YW - 0.04), V(s, TE - 0.03, YW - 0.50), V(s, 6.34, -0.76), V(s, 4.78, -1.02)]
            k.plate("stahl", q, V(1, 0, 0), 0.016, S_WELD)
            q = [V(s, -4.83, YP - 0.03), V(s, TW + 0.03, YP - 0.03), V(s, TW + 0.03, YP - 0.44), V(s, -6.45, 0.04), V(s, -4.83, -0.18)]
            k.plate("stahl", q, V(1, 0, 0), 0.016, S_WELD)
        for p0, p1 in ((V(s, 4.78, -1.02), V(s, 6.34, -0.77)), (V(s, 6.34, -0.77), V(s, TE - 0.03, YW - 0.51)), (V(s, -4.83, -0.18), V(s, -6.45, 0.03)), (V(s, -6.45, 0.03), V(s, TW + 0.03, YP - 0.45))):
            k.beam("stahl", p0, p1, 0.18, 0.02, side=V(1, 0, 0), kind=S_WELD)
        for i, (a, b) in enumerate(BOX):                   # Beulsteifen außen
            t, o = (a + 0.12, -1) if i == 0 else (b - 0.12, 1)
            k.plate("stahl", [V(s, t, YP - 0.1), V(s, t + o * 0.11, YP - 0.1), V(s, t + o * 0.11, YU + 0.04), V(s, t, YU + 0.04)], V(1, 0, 0), 0.014, S_WELD, edges=False)
    # Spalt zwischen den Trögen: Querriegel alle 2,13 m, Laufrost, Kabelrohr
    a, b = BOX[0][1] - 0.10, BOX[1][0] + 0.10
    for i in range(len(L) - 1):
        for j in range(3):
            s = L[i] + (L[i + 1] - L[i]) * (j + 0.5) / 3
            k.beam("stahl", V(s, a, YU + 0.42), V(s, b, YU + 0.42), 0.16, 0.20, lip=0.06, tf=0.014, kind=S_WELD)
            k.beam("stahl", V(s, a, YP - 0.10), V(s, b, YP - 0.10), 0.08, 0.14, kind=S_WELD)
    k.quad("gitter", V(L[0], a, YU + 0.54), V(L[-1], a, YU + 0.54), V(L[-1], -0.10, YU + 0.54), V(L[0], -0.10, YU + 0.54), up)
    for t, r in ((-0.55, 0.05), (0.55, 0.075)):
        k.tube("rohr", [V(s, t, YU + 0.25) for s in L], r, 8)
    # Querschotte an den Enden
    for s, e in ((L[0], -1), (L[-1], 1)):
        for a, b in BOX:
            k.quad("stahl", V(s, a + 0.12, YU), V(s, b - 0.12, YU), V(s, b - 0.12, YP - 0.03), V(s, a + 0.12, YP - 0.03), V(e, 0, 0), kind=S_WELD)


# ------------------------------------------------------------------------------------------------ Vorlandbrücken
def concrete(sa, sb, piers, tw, te):
    """Betonbalken mit Ortbetonplatte; Gesims aus dunklem Waschbeton"""
    L = bk.stations(sa, sb, 6.0, piers)
    strip("schotter", L, -5.45, YB, 5.55, YB, (0, 0, 1), kind=C_KAPPE)
    for t, o in ((-5.45, 1), (5.55, -1)):                  # Schotterbalken
        strip("beton_alt", L, t, YB - 0.1, t, 0.12, (0, o, 0), kind=C_SIDE, top=0.12)
    for a, b in ((tw + 0.28, -5.45), (5.55, te - 0.28)):
        strip("gehweg_alt", L, a, 0.12 if a < 0 else YW - 0.06, b, 0.12 if a < 0 else YW - 0.06, (0, 0, 1), kind=C_KAPPE)
    strip("beton_alt", L, 5.55, 0.12, 5.55, YW - 0.06, (0, -1, 0), kind=C_SIDE)
    for t, o, y in ((tw, -1, 0.14), (te, 1, YW - 0.04)):
        i = t - o * 0.28
        profile("waschbeton", L, [(i, y), (t - o * 0.02, y), (t, y - 0.02), (t, y - 0.55), (t - o * 0.02, y - 0.57), (i, y - 0.57)], kind=C_SIDE)
        strip("beton_alt", L, t - o * 0.25, -0.50, t - o * 0.25, y - 0.55, (0, o, 0), kind=C_SIDE)     # Plattenrand unter dem Gesims
    strip("beton_alt", L, tw + 0.25, -0.50, te - 0.25, -0.50, (0, 0, -1), kind=C_SOFFIT)
    n = 6
    T = np.linspace(tw + 1.35, te - 1.35, n)
    for a, b in zip([sa, *piers], [*piers, sb]):
        a, b = a + 0.12, b - 0.12
        for t in T:
            k.sweep("beton_alt", [[V(s, t + g * w, y) for g, w, y in ((-1, .30, -.5), (-1, .30, -.62), (-1, .14, -.74), (-1, .14, -1.28), (-1, .27, -1.40), (-1, .27, -1.62), (1, .27, -1.62), (1, .27, -1.40), (1, .14, -1.28), (1, .14, -.74), (1, .30, -.62), (1, .30, -.5))]
                                for s in (a, b)], C_SIDE, u=[a, b], top=-0.5)
        for s in (a + 0.3, b - 0.3):                       # Endquerträger
            k.box("beton_alt", V(s, (T[0] + T[-1]) / 2, -0.98), V(0.2, 0, 0), V(0, (T[-1] - T[0]) / 2, 0), V(0, 0, 0.48), C_SIDE)
    for s in piers:                                        # Fuge im Gesims
        for t, o in ((tw, -1), (te, 1)):
            k.box("gummi", V(s, t + o * 0.001, -0.15), V(0.012, 0, 0), V(0, 0.003, 0), V(0, 0, 0.27))


# ------------------------------------------------------------------------------------------------ Pfeiler
def outline(s, hw, a, b, seg=9):
    """Grundriss mit halbrunden Köpfen: halbe Dicke hw, Köpfe bei t = a und b; dazu die Bogenlänge"""
    q = [(s - hw, a + hw), (s - hw, b - hw)]
    q = []
    for i in range(seg + 1):
        w = math.pi * (1 - i / seg)
        q.append((s + hw * math.cos(w), b - hw + hw * math.sin(w)))
    for i in range(seg + 1):
        w = -math.pi * i / seg
        q.append((s + hw * math.cos(w), a + hw + hw * math.sin(w)))
    q.append(q[0])
    q = np.array(q)
    n = np.zeros_like(q)
    for i, (x, t) in enumerate(q):
        c = b - hw if t >= b - hw - 1e-9 else a + hw
        n[i] = ((x - s) / hw, (t - c) / hw)
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    return q, n, u


def shell(mat, s, hw, a, b, y0, y1, batter=0.0, kind=0, stone=True, top=None, base=None, wet=0.0, coll=True):
    """Mantel eines Pfeilers. Naturstein: Breite 0, sonst hält der Mauerwerksschader die Fläche für eine Brüstung"""
    d = batter * (y1 - y0)
    Q0, N, U = outline(s, hw + d, a - d, b + d)
    Q1, _, _ = outline(s, hw, a, b)
    for i in range(len(U) - 1):
        n = [V(N[i][0], N[i][1], batter), V(N[i + 1][0], N[i + 1][1], batter)]
        if U[i + 1] - U[i] > 3.0:
            n = [unit(n[0] + n[1])] * 2
        n = [unit(v) for v in n]
        P = [V(*Q0[i], y0), V(*Q0[i + 1], y0), V(*Q1[i + 1], y1), V(*Q1[i], y1)]
        k.quad(mat, *P, [n[0], n[1], n[1], n[0]], [(U[i], y0), (U[i + 1], y0), (U[i + 1], y1), (U[i], y1)], kind=kind, width=0.0 if stone else y1 - y0, top=top, base=base, wet=wet)
        if coll:
            kol.quad("kollision", *P, uv=[(0, 0)] * 4)


def lid(mat, s, hw, a, b, y, kind=C_KAPPE, inner=None, coll=True):
    """waagerechte Deckfläche; mit inner nur der Ring bis zum schmaleren Aufsatz"""
    Q, _, _ = outline(s, hw, a, b)
    if inner is None:
        c = V(s, (a + b) / 2, y)
        for i in range(len(Q) - 1):
            P = [c, V(*Q[i], y), V(*Q[i + 1], y)]
            k.tri(mat, P, up, [(p[0], p[1]) for p in P], kind=kind, width=2.0)
            if coll:
                kol.tri("kollision", P, up, [(0, 0)] * 3)
    else:
        R, _, _ = outline(s, *inner)
        for i in range(len(Q) - 1):
            P = [V(*Q[i], y), V(*Q[i + 1], y), V(*R[i + 1], y), V(*R[i], y)]
            k.quad(mat, *P, up, [(p[0], p[1]) for p in P], kind=kind, width=0.0)


def pier(s, a, b, hw, ys, yc, river=False, box=True, wall=0):
    """Sandsteinschaft bis ys, Betonkopf bis yc; Sockelvorsprung, Auflagerbank mit Sockeln"""
    yg = TERR(s)
    yp = max(yg + 1.3, -8.7) if river else yg + 0.7
    wet = 1.0 if s in RIVER[1:3] else 0.0
    bw = -12.4 if wet else yg                              # Bezug für Algenrand bzw. Spritzwasser
    shell("sandstein", s, hw + 0.18, a - 0.18, b + 0.18, min(yg - 1.5, -10.5), yp, 0.02, top=yp + 4, base=bw, wet=wet)
    lid("sandstein", s, hw + 0.18, a - 0.18, b + 0.18, yp, kind=6, inner=(hw + 0.12, a - 0.12, b + 0.12))
    shell("sandstein", s, hw, a, b, yp, ys, 0.03, top=ys, base=bw, wet=wet)
    shell("beton_kopf", s, hw + 0.03, a - 0.03, b + 0.03, ys, yc, kind=C_SIDE, stone=False, top=yc, base=ys)
    lid("beton_kopf", s, hw + 0.03, a - 0.03, b + 0.03, yc)
    if river:
        # auskragende Auflagerplatte beidseits, nachträglich verbreitert
        for e in (-1, 1):
            q = [V(s + e * (hw + 0.02), t, y) for t, y in ((a + 2.4, yc), (b - 2.0, yc), (b - 2.0, yc - 0.36), (a + 2.4, yc - 0.36))]
            k.sweep("beton_kopf", [[v for v in q], [v + V(e * 0.26, 0, 0) for v in q]], C_SIDE, caps=(False, True), top=yc)
        for t in np.arange(a + 3.0, b - 2.5, 1.75):        # Tropfspuren sammeln sich an den Fugen der Platte
            for e in (-1, 1):
                k.box("gummi", V(s + e * (hw + 0.281), t, yc - 0.18), V(0.002, 0, 0), V(0, 0.008, 0), V(0, 0, 0.17))
    if box:                                                # Aufsatz am Ostkopf trägt den Oberleitungsmast
        yx = -2.03
        q = [(s - hw, b - 3.55), (s - hw, b - hw)]
        Q, N, U = outline(s, hw, a, b)
        q = [(s + hw, b - 3.55), (s - hw, b - 3.55)] + [tuple(v) for v in Q[:10]]
        k.sweep("beton_kopf", [[V(x, t, y) for x, t in q] for y in (yc, yx)], C_SIDE, top=yx, caps=(False, True))
        kol.sweep("kollision", [[V(x, t, y) for x, t in q] for y in (yc, yx)])
    if wall:                                               # Kammerwand am Übergang zur Vorlandbrücke
        q = [(-6.6, yc), (7.8, yc), (7.8, -0.30), (-6.6, -0.30)]
        k.sweep("beton_kopf", [[V(s + x, t, y) for t, y in q] for x in (wall * 0.35, wall * 1.0)], C_SIDE, caps=(True, True), top=-0.3)
        kol.sweep("kollision", [[V(s + x, t, y) for t, y in q] for x in (wall * 0.35, wall * 1.0)])


def bearings(s, yc, sides):
    for e in sides:
        for a, b in BOX:
            for t in (a + 0.55, b - 0.55):
                k.box("beton_kopf", V(s + e * 1.05, t, (yc + YU - 0.24) / 2), V(0.52, 0, 0), V(0, 0.60, 0), V(0, 0, (YU - 0.24 - yc) / 2), C_SIDE, caps=(True, True), top=YU - 0.24)
                k.box("altstahl", V(s + e * 1.05, t, YU - 0.20), V(0.34, 0, 0), V(0, 0.30, 0), V(0, 0, 0.04), S_WELD)
                k.box("edelstahl", V(s + e * 1.05, t, YU - 0.11), V(0.26, 0, 0), V(0, 0.24, 0), V(0, 0, 0.05), S_WELD)
                k.box("altstahl", V(s + e * 1.05, t, YU - 0.03), V(0.34, 0, 0), V(0, 0.30, 0), V(0, 0, 0.03), S_WELD)


def cap_rail(s, yc, a, b, hw):
    """Wartungsgeländer aus Rohr auf dem Pfeilerkopf"""
    for e in (-1, 1):
        x = s + e * (hw + 0.18)
        for y in (0.52, 1.0):
            k.tube("gelaenderrohr", [V(x, a, yc + y), V(x, b, yc + y)], 0.021, 6)
        for t in np.linspace(a, b, 6):
            k.tube("gelaenderrohr", [V(x, t, yc), V(x, t, yc + 1.0)], 0.024, 6)
    for y in (0.52, 1.0):
        k.tube("gelaenderrohr", [V(s - hw - 0.18, a, yc + y), V(s - 1.0, a - 1.7, yc + y), V(s + 1.0, a - 1.7, yc + y), V(s + hw + 0.18, a, yc + y)], 0.021, 6)
    for x in (-1.0, 1.0):
        k.tube("gelaenderrohr", [V(s + x, a - 1.7, yc), V(s + x, a - 1.7, yc + 1.0)], 0.024, 6)


def substructure():
    ys, yc = -4.65, -3.20
    for s in RIVER:
        w = -1 if s == M1 else (1 if s == M2 else 0)
        pier(s, PW, PE, 2.3, ys, yc, True, True, w)
        bearings(s, yc, (1,) if s == M1 else ((-1,) if s == M2 else (-1, 1)))
        cap_rail(s, yc, -6.6, 5.4, 2.3)
        for e in (-1, 1):                                  # Pegel und Trittleiter am Ostkopf
            k.tube("gelaenderrohr", [V(s + e * 0.22, PE + 0.12, -9.5), V(s + e * 0.22, PE + 0.12, yc + 1.1), V(s + e * 0.22, PE - 0.3, yc + 1.2)], 0.022, 6)
        for y in np.arange(-9.3, yc + 1.0, 0.30):
            k.tube("gelaenderrohr", [V(s - 0.22, PE + 0.12, y), V(s + 0.22, PE + 0.12, y)], 0.012, 5, caps=(False, False))
    for s in NORTH:
        pier(s, -9.4, 12.0, 1.75, -3.35, -2.0, False, False)
    for s in SOUTH:
        pier(s, -9.6, 11.2, 1.75, -3.35, -2.0, False, False)
    for s in NORTH + SOUTH:
        tw, te = (-7.05, 9.2) if s > 0 else (-9.3, 11.2)
        for t in np.linspace(tw + 1.35, te - 1.35, 6):
            for e in (-1, 1):
                k.box("gummi", V(s + e * 0.45, t, -1.81), V(0.2, 0, 0), V(0, 0.22, 0), V(0, 0, 0.19))
    # Widerlager: Sandstein mit Betonbank, Flügel längs der Rampe
    for s0, e, tw, te, se in ((WLS, 1, -9.3, 11.2, SA), (WLN, -1, -7.05, 9.2, SE)):
        x = s0 + e * 0.9
        yg = min(TERR(s0 + e * 4), TERR(s0)) - 2.5
        q = [V(x, tw + 0.3, yg), V(x, te - 0.3, yg), V(x, te - 0.3, -3.0), V(x, tw + 0.3, -3.0)]
        k.quad("sandstein", *q, V(e, 0, 0), [(v[1], v[2]) for v in q], kind=0, width=0.0, top=-3.0, base=yg + 2.5)
        q = [V(x + e * 0.03, tw + 0.3, -3.0), V(x + e * 0.03, te - 0.3, -3.0), V(x + e * 0.03, te - 0.3, -1.65), V(x + e * 0.03, tw + 0.3, -1.65)]
        k.quad("beton_kopf", *q, V(e, 0, 0), [(v[1], v[2]) for v in q], kind=C_SIDE, top=-1.65)
        kol.quad("kollision", V(x, tw + 0.3, yg), V(x, te - 0.3, yg), V(x, te - 0.3, -1.65), V(x, tw + 0.3, -1.65), uv=[(0, 0)] * 4)
        k.quad("beton_kopf", V(x, tw + 0.3, -1.65), V(x, te - 0.3, -1.65), V(s0 - e * 0.1, te - 0.3, -1.65), V(s0 - e * 0.1, tw + 0.3, -1.65), up, kind=C_KAPPE)
        k.quad("beton_kopf", V(s0 - e * 0.1, tw + 0.3, -1.65), V(s0 - e * 0.1, te - 0.3, -1.65), V(s0 - e * 0.1, te - 0.3, -0.5), V(s0 - e * 0.1, tw + 0.3, -0.5), V(e, 0, 0), kind=C_SIDE)
        for t, o in ((tw + 0.3, -1), (te - 0.3, 1)):
            q = [V(x, t, yg), V(se, t, yg), V(se, t, -0.45), V(x, t, -1.65), ]
            q = [V(x, t, yg), V(se, t, yg), V(se, t, -0.45), V(s0 - e * 0.1, t, -0.45), V(s0 - e * 0.1, t, -1.65), V(x, t, -1.65)]
            for tr in kit._ears(q, V(0, o, 0)):
                k.tri("sandstein", tr, V(0, o, 0), [(v[0], v[2]) for v in tr], kind=0, width=0.0, top=-0.45, base=yg + 2.5)
                kol.tri("kollision", tr, V(0, o, 0), [(0, 0)] * 3)
            strip("beton_alt", [min(s0, se), max(s0, se)], t, -0.46, t + o * 0.05, -0.46, (0, 0, -1), kind=C_SOFFIT)
        # Deck über dem Widerlager
        st = [min(se, s0), max(se, s0)]
        strip("schotter", st, -5.45, YB, 5.55, YB, (0, 0, 1), kind=C_KAPPE)
        for a, b, y in ((tw + 0.28, -5.45, 0.12), (5.55, te - 0.28, YW - 0.06)):
            strip("gehweg_alt", st, a, y, b, y, (0, 0, 1), kind=C_KAPPE)
        for t, o in ((-5.45, 1), (5.55, -1)):
            strip("beton_alt", st, t, YB - 0.1, t, 0.12 if o > 0 else YW - 0.06, (0, o, 0), kind=C_SIDE)
        for t, o, y in ((tw, -1, 0.14), (te, 1, YW - 0.04)):
            i = t - o * 0.28
            profile("waschbeton", st, [(i, y), (t - o * 0.02, y), (t, y - 0.02), (t, y - 0.55), (t - o * 0.02, y - 0.57), (i, y - 0.57)], kind=C_SIDE)
    # Bemalung: ein einzelner Schriftzug auf der Stromseite des rechten Uferpfeilers (Foto September 2025), alle übrigen Pfeiler sauber
    bm.setzen(k, bm.stirn(M2, -1, 1.1, lambda y: 2.3 + 0.03 * (-4.65 - y), -8.6, 3.0), (-6.4, 6.4, 0.02, 3.5), (("SA", -.1, .92, (1.12, .95), 0),), ort="Pfeiler M2")


def anschluesse():
    """Rampen von den Gehwegen der Vorlandbrücken auf den Boden: Der Weg liegt 20 bis 45 cm über dem Bahndamm. Neigung höchstens 8 %"""
    pfad = os.path.join(kit.DATA, "tiles", "402_5660", "terrain.f32")
    boden = kit.Boden("402_5660", ORIGIN, AXIS) if os.path.exists(pfad) else lambda s, t: YB
    for s0, e, felder in ((SA, -1, ((-9.02, -5.45, 0.12), (5.55, 10.92, YW - 0.06))), (SE, 1, ((-6.77, -5.45, 0.12), (5.55, 8.92, YW - 0.06)))):
        for a, b, y in felder:
            T = np.linspace(a, b, max(2, math.ceil((b - a) / 0.9)) + 1)
            hub = max(abs(y - boden(s0 + e * 4, t)) for t in T)
            ln = min(max(1.5 * hub / 0.08, 2.0), 9.0)      # der Bogen ist in der Mitte 1,5-mal so steil wie im Mittel
            N = math.ceil(ln)
            S = [s0 + e * ln * i / N for i in range(N + 1)]
            weg = getattr(boden, "weg", lambda s, t, y, rest: y)
            Y = [[weg(S[i], t, y + (boden(S[-1], t) - 0.015 - y) * kit.smoothstep(0, 1, i / N), ln * (N - i) / N) for t in T] for i in range(N + 1)]
            P = lambda i, j: V(S[i], T[j], Y[i][j])
            for i in range(N):
                for j in range(len(T) - 1):
                    q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                    k.quad("gehweg_alt", *q, up, [(v[0], v[1]) for v in q], kind=C_KAPPE)
                    kol.quad("kollision", *q, uv=[(0, 0)] * 4)
                for j, o in ((0, -1), (len(T) - 1, 1)):
                    q = [P(i, j), P(i + 1, j)]
                    u = [V(v[0], v[1], min(boden(v[0], v[1] + o * 0.3), v[2]) - 0.35) for v in q]
                    k.quad("beton_alt", u[0], u[1], q[1], q[0], V(0, o, 0), kind=C_SIDE)
            for j in range(len(T) - 1):                    # Auslauf: flacher Keil bis unter den Boden statt einer Stufe
                f = lambda t: V(S[-1] + e * 0.4, t, boden(S[-1] + e * 0.4, t) - 0.02)
                q = [P(N, j), f(T[j]), f(T[j + 1]), P(N, j + 1)]
                k.quad("gehweg_alt", *q, up, [(v[0], v[1]) for v in q], kind=C_KAPPE)
                kol.quad("kollision", *q, uv=[(0, 0)] * 4)


# ------------------------------------------------------------------------------------------------ Ausrüstung
def lattice_mast(s, t, y0, y1):
    """Oberleitungsmast aus zwei U-Profilen mit Bindeblechen, nach oben verjüngt"""
    w = lambda y: 0.30 - 0.15 * (y - y0) / (y1 - y0)
    for g in (-1, 1):
        secs = []
        for y in (y0, y1):
            c = V(s + g * w(y), t, y)
            secs.append([c + V(-g * a, b, 0) for a, b in ((0, -.07), (0, .07), (.055, .07), (.055, .06), (.008, .06), (.008, -.06), (.055, -.06), (.055, -.07))])
        k.sweep("mast_ol", secs, S_RIVET, caps=(False, True))
    n = 30
    for i in range(n):
        y = y0 + 0.35 + (y1 - y0 - 0.5) * i / (n - 1)
        for o in (-1, 1):
            k.box("mast_ol", V(s, t + o * 0.066, y), V(w(y), 0, 0), V(0, 0.005, 0), V(0, 0, 0.045), 0)
    k.box("mast_ol", V(s, t, y0 + 0.02), V(0.45, 0, 0), V(0, 0.28, 0), V(0, 0, 0.02), 0)


def insulator(p0, p1):
    d = unit(p1 - p0)
    L = float(np.linalg.norm(p1 - p0))
    k.tube("isolator", [p0, p1], 0.018, 6)
    for i in range(5):
        c = p0 + d * L * (i + 0.7) / 5.4
        k.tube("isolator", [c - d * 0.012, c + d * 0.012], 0.055, 8)


TRACK = lambda s: ((float(np.interp(s, (-205, -178, -19, 20, 75, 156), (-3.1, -2.9, -3.5, -3.4, -3.2, -3.3))), 1), (float(np.interp(s, (-205, -179, -137, -19, 20, 74, 156), (3.3, 2.8, 3.1, 2.8, 2.9, 3.1, 3.4))), -1))
MASTS = (-199.0, -157.3) + RIVER + (128.4, 155.0)
PW, PE = -9.45, 11.0                                       # Köpfe der Strompfeiler
TM = (-6.55, 9.15)                                         # Mastreihen West und Ost auf den Strompfeilern


def mast_at(s, sg):
    """Querlage und Fußhöhe: auf den Strompfeilern vor dem Überbau, sonst am bzw. auf dem Gesims"""
    if s in RIVER:
        return TM[sg > 0], (-2.03 if sg > 0 else -3.20)
    if sg < 0:
        return -6.6, -0.05
    return te_at(s) + 0.45, (-0.6 if s in (MASTS[0], MASTS[-1]) else -2.0)


def catenary():
    """zwei Mastreihen, jede trägt das Kettenwerk ihres Gleises"""
    yt, y = 11.6, 6.6
    for i, s in enumerate(MASTS):
        for (tt, _), sg in zip(TRACK(s), (-1, 1)):
            t, y0 = mast_at(s, sg)
            if s not in RIVER and sg > 0:                  # Konsole am Gesims bzw. auf dem Pfeilerkopf
                k.box("beton_alt", V(s, t - 0.05, y0 - 0.2), V(0.5, 0, 0), V(0, 0.42, 0), V(0, 0, 0.25), C_SIDE)
            lattice_mast(s, t, y0, yt)
            e = tt - sg * 1.3                              # Spitze des Auslegers hinter der Gleisachse
            # in der Fernfassung entfällt der Isolator, das Rohr reicht dann bis an den Mast
            k.tube("ausleger", [V(s, t - sg * (0.08 if k.grob else 0.7), y + 0.03), V(s, e, y)], 0.038, 8)
            insulator(V(s, t - sg * 0.08, y + 0.04), V(s, t - sg * 0.7, y + 0.03))
            k.tube("ausleger", [V(s, t - sg * 0.6, 5.0), V(s, tt + sg * 0.5, y - 0.05)], 0.028, 8)
            insulator(V(s, t - sg * 0.08, 4.85), V(s, t - sg * 0.6, 5.0))
            k.tube("ausleger", [V(s, t - sg * 0.08, 8.7), V(s, tt, y + 0.06)], 0.010, 5)
            z = (0.22 if i % 2 else -0.22)
            k.tube("ausleger", [V(s, tt, y), V(s, tt, y + 0.62)], 0.022, 6)
            k.tube("ausleger", [V(s, tt + sg * 1.05, y), V(s, tt + sg * 1.05, 5.80), V(s, tt + z, 5.56)], 0.016, 6)
            k.tube("isolator", [V(s, t, yt), V(s, t, yt + 0.5)], 0.06, 8)
    for a, b, i in zip(MASTS[:-1], MASTS[1:], range(99)):
        n = max(int((b - a) / 7), 4)
        S = np.linspace(a, b, n + 1)
        sag = ((b - a) / 64.0) ** 2 * 0.95
        for j in (0, 1):
            y = lambda s: 7.22 - sag * 4 * ((s - a) / (b - a)) * (1 - (s - a) / (b - a))
            za, zb = (0.22, -0.22) if i % 2 else (-0.22, 0.22)
            c = lambda s: TRACK(s)[j][0]
            k.tube("draht", [V(s, c(s), y(s)) for s in S], 0.008, 4, caps=(False, False))
            k.tube("draht", [V(s, c(s) + za + (zb - za) * (s - a) / (b - a), 5.50) for s in S[::max(n // 3, 1)]] + ([V(b, c(b) + zb, 5.50)] if n % max(n // 3, 1) else []), 0.008, 4, caps=(False, False))
            for s in S[1:-1]:
                k.tube("draht", [V(s, c(s), y(s)), V(s, c(s) + za + (zb - za) * (s - a) / (b - a), 5.50)], 0.004, 3, caps=(False, False))
            ta, tb = [mast_at(s, (-1, 1)[j])[0] for s in (a, b)]
            k.tube("draht", [V(a + (b - a) * f, ta + (tb - ta) * f, yt + 0.5 - sag * 1.6 * 4 * f * (1 - f)) for f in np.linspace(0, 1, 9)], 0.008, 4, caps=(False, False))


def te_at(s):
    return TE if M1 <= s <= M2 else (9.2 if s > 0 else 11.2)


def signs():
    """Schifffahrtszeichen am Ostgesims (Talfahrt) und am Westgesims: Rauten für die Durchfahrt, Radarreflektor am Ausleger"""
    def diamond(s, o, y, h, kind):
        t = (TE + 0.10) if o > 0 else (TW - 0.10)
        c = V(s, t, y)
        P = [c + V(h, 0, 0), c + V(0, 0, h * 1.25), c + V(-h, 0, 0), c + V(0, 0, -h * 1.25)]
        n = V(0, o, 0)
        if kind == "gelb":
            k.plate("schild_gelb", P, n, 0.012, 0)
        else:
            k.plate("schild_rot", [P[1], P[0], P[3]] if o * kind > 0 else [P[1], P[2], P[3]], n, 0.012, 0)
            k.plate("schild_weiss", [P[1], P[2], P[3]] if o * kind > 0 else [P[1], P[0], P[3]], n, 0.012, 0)
        for x in (-0.25, 0.25):
            k.box("schildhalter", c + V(x, -o * 0.05, 0), V(0.02, 0, 0), V(0, 0.03, 0), V(0, 0, h * 0.85))
    for o in (1, -1):
        y = 0.62 if o > 0 else 1.35
        diamond(60.0, o, y, 0.62, -1)
        diamond(40.5, o, y, 0.62, 1)
        for s in (49.4, 51.0):
            diamond(s, o, y, 0.58, "gelb")
        diamond(-4.0, o, y, 0.62, -1)
        diamond(-24.0, o, y, 0.62, 1)
    for s in RIVER[2:]:                                   # Ausleger mit Radarreflektor
        y, x = -3.05, s + 0.9
        k.tube("ausleger_hell", [V(x, PE + 0.12, -3.4), V(x, PE + 0.12, -1.35)], 0.05, 8)
        k.tube("ausleger_hell", [V(x, PE - 0.05, y), V(x, 22.3, y + 0.10)], 0.062, 8)
        for f in (15.5, 20.0):
            k.tube("draht", [V(x, PE + 0.12, -1.42), V(x, f, y + 0.08)], 0.008, 4)
        c = V(x, 22.3, y + 0.45)
        for n, x in ((V(1, 0, 0), V(0, 0.30, 0)), (V(0, 1, 0), V(0.30, 0, 0))):
            k.plate("schild_gelb", [c - x - V(0, 0, .3), c + x - V(0, 0, .3), c + V(0, 0, .38)], n, 0.01, 0)


def lamp35():
    """Mastleuchte am Radweg: 3,6 m, Rundrohr mit kleinem Ausleger und Leuchtenkopf; Fußpunkt im Ursprung, Kopf nach +x"""
    r = Kit(1000.0)
    r.tube("mast", [V(0, 0, 0), V(0, 0, 3.55), V(0, 0.12, 3.68), V(0, 0.45, 3.72)], 0.038, 8)
    r.box("mast", V(0, 0, 0.01), V(0.10, 0, 0), V(0, 0.10, 0), V(0, 0, 0.01))
    r.box("leuchte", V(0, 0.68, 3.73), V(0.10, 0, 0), V(0, 0.27, 0), V(0, 0, 0.05))
    r.quad("leuchte_licht", V(-0.07, 0.47, 3.678), V(0.07, 0.47, 3.678), V(0.07, 0.90, 3.678), V(-0.07, 0.90, 3.678), V(0, 0, -1))
    return r


LAMPS = [round(float(s), 2) for s in np.arange(M1 + 18, M2 + 60, 25.6)]


def collider():
    q = lambda *v: kol.quad("kollision", *v, uv=[(0, 0)] * 4)
    for a, b, tw, te, u in ((SA, M1, -9.3, 11.2, -1.62), (M1, M2, TW, TE, YU), (M2, SE, -7.05, 9.2, -1.62)):
        riv = u == YU
        for x0, x1 in zip(np.linspace(a, b, 5)[:-1], np.linspace(a, b, 5)[1:]):
            q(V(x0, tw, YB), V(x1, tw, YB), V(x1, 5.6, YB), V(x0, 5.6, YB))
            q(V(x0, 5.6, YW if riv else YW - .06), V(x1, 5.6, YW if riv else YW - .06), V(x1, te, YW if riv else YW - .06), V(x0, te, YW if riv else YW - .06))
            for t, y0, y1 in ((tw, -0.4, (YP if riv else 0.14) + 1.1), (te, -0.3, YW + 1.2)):
                q(V(x0, t, y0), V(x1, t, y0), V(x1, t, y1), V(x0, t, y1))
            if riv:
                for t0, t1 in ((TW, -4.95), (-1.25, 1.2), (4.8, 6.05)):
                    q(V(x0, t0, YP), V(x1, t0, YP), V(x1, t1, YP), V(x0, t1, YP))
                for t in (-4.85, -1.25, 1.2, 4.8, 6.05):
                    q(V(x0, t, YB), V(x1, t, YB), V(x1, t, YP), V(x0, t, YP))
                for t in (-4.95, 4.9):
                    q(V(x0, t, YU), V(x1, t, YU), V(x1, t, 0), V(x0, t, 0))
            wd = 4.95 if riv else 7.0
            q(V(x0, -wd, u), V(x1, -wd, u), V(x1, wd, u), V(x0, wd, u))


def reihen():
    P = []
    for a, b, tw, te, yw, ye in ((SA, M1, -9.3, 11.2, 0.14, YW - 0.04), (M1, M2, TW, TE, YP + 0.02, YW + 0.02), (M2, SE, -7.05, 9.2, 0.14, YW - 0.04)):
        n = int(round((b - a) / 2.0))
        d = (b - a) / n
        for i in range(n):
            for sg, t, y in ((-1, tw, yw), (1, te, ye)):
                P.append([sg, round(a + i * d, 3), abs(t), y, round(a + (i + 1) * d, 3), abs(t), y])
    return [(bk.bar_railing(2.0, 1.12, 0.125), P, 2.0)]


MATS = {"stahl": ("#4a4240", 0.6, 0.0), "stahl_gesims": ("#5b5856", 0.6, 0.0), "steg": ("#a9aaa6", 0.7, 0.0), "wegbelag": ("#a6a39a", 0.9, 0.0), "schotter": ("#7c6a5e", 1.0, 0.0), "rost": ("#4b3a30", 0.9, 0.0),
        "beton_alt": ("#8f8a7e", 0.9, 0.0), "beton_kopf": ("#b7b8aa", 0.9, 0.0), "waschbeton": ("#77716a", 0.95, 0.0), "gehweg_alt": ("#9b958a", 0.9, 0.0), "sandstein": ("#a08058", 0.95, 0.0),
        "altstahl": ("#6a5a50", 0.7, 0.2), "edelstahl": ("#8d9092", 0.4, 0.7), "gummi": ("#151515", 0.9, 0.0), "gitter": ("#5a5a58", 0.7, 0.3), "rohr": ("#5c5e5e", 0.5, 0.3), **bm.MATS,
        "gelaenderrohr": ("#7d8280", 0.5, 0.4), "gelaender": ("#5f6a62", 0.5, 0.2), "handlauf": ("#5f6a62", 0.5, 0.2), "mast_ol": ("#a06a5c", 0.7, 0.1), "ausleger": ("#9da2a4", 0.5, 0.5), "ausleger_hell": ("#c3c5c3", 0.5, 0.3), "isolator": ("#5a3226", 0.3, 0.0),
        "draht": ("#4a4038", 0.6, 0.5), "schild_gelb": ("#f0b400", 0.5, 0.0), "schild_rot": ("#b8202a", 0.5, 0.0), "schild_weiss": ("#e6e6e2", 0.5, 0.0), "schildhalter": ("#8d9092", 0.5, 0.5),
        "mast": ("#8d9290", 0.5, 0.4), "leuchte": ("#6a6e70", 0.5, 0.3), "leuchte_licht": ("#fff2d8", 0.4, 0.0), "kollision": ("#ff00ff", 1.0, 0.0)}


def parts():
    steel()
    concrete(WLS, M1 - 0.4, SOUTH, -9.3, 11.2)
    concrete(M2 + 0.4, WLN, NORTH, -7.05, 9.2)
    substructure()
    anschluesse()
    catenary()
    signs()


def main():
    kit.reset()
    parts()
    collider()
    fast = "--schnell" in kit.args()
    k.gruenden("402_5660", ORIGIN, AXIS, ("beton_alt", "waschbeton"))
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    if not fast:
        k.bake_ao(late=bm.LAGEN, skip=("draht", "ausleger", "isolator", "mast_ol"))
    k.build(MATS)
    k.fern(__file__, MATS, late=bm.LAGEN, skip=("draht", "ausleger", "isolator", "mast_ol"))
    (f, plz, _), = reihen()
    if not fast:
        f.bake_ao(rays=16, reach=0.4)
    f.build(MATS, "FELD_")
    lp = lamp35()
    lp.build(MATS, "LEUCHTE_")
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    print("Geländerfeld", f.tris(), "x", len(plz), "Leuchten", len(LAMPS))
    heads = [[s, 5.90, YP if M1 < s < M2 else YW - 0.06, 0] for s in LAMPS]
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": plz,
               "einzeln": {"LEUCHTE": heads}, "licht": {"LEUCHTE": [0.68, 3.66, 1, 1.35, -0.75, 4.0]}}, open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
