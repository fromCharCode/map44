"""Hafenbrücke an der Einfahrt zum Alberthafen (1894, "Kleines Blaues Wunder"): zwei Überbauten nebeneinander, hellblau die
frühere Straßenbrücke (heute Elberadweg), dunkelblau die Eisenbahnbrücke. Rautenfachwerk mit 24 Feldern zu 3,2 m, die
Endpfosten folgen der schrägen Kaimauer, darum stehen die Hauptträger um 5 bzw. 3 Felder gegeneinander versetzt.

Quellen: docs/bruecken.md. Lage, Achsabstand und Obergurthöhe aus DOM1, Feldweite, Gurtverlauf und Höhen aus der
Rückrechnung zweier Fotos (Ansicht von der Elbseite, Blick durch die Fachwerkröhre), Felderzahl ausgezählt.
s läuft vom Flügelweg (West) zum Hafenweg (Ost), t nach Süden zur Hafenseite.

Aufruf: blender -b -P build_hafenbruecke.py -- <ausgabe.glb> [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Kit, V, unit, C_SIDE, C_SOFFIT, C_KAPPE, S_WELD, S_RIVET, S_RAIL

OUT = kit.args()[0] if kit.args() else "hafenbruecke.glb"
ORIGIN = (-2173.0, -1600.5)
AXIS = (0.91355, -0.40674)
FW, NF = 3.2, 24                                            # Feldweite, Felder
SKEW = 1.86                                                # Längsversatz je Meter Querabstand (Flucht der Kaimauer)
YD = -0.60                                                 # Geh- und Radweg
YG = -1.25                                                 # Gelände an den Enden
YR = -1.42                                                 # Unterkante der Schwellen
YUB, YUT = -1.72, -1.09                                    # Untergurt
SW = 0.25                                                   # halber Stegabstand der Gurte und Pfosten
KNOTEN = 4                                                 # Knotenblech: Nietfeld (Bauart 4 des Stahlshaders)
# Oberkante des Obergurts am Pfosten und an den ersten Knoten, lotrechte Steghöhe dort
TOP = {0: 2.37, 1: 5.10, 2: 6.75, 3: 7.64}
DEP = {0: 0.78, 1: 0.71, 2: 0.64, 3: 0.615}


class Span:
    def __init__(self, name, mat, tn, ts, sn, ss):
        self.name, self.mat, self.tn, self.ts, self.sn, self.ss = name, mat, tn, ts, sn, ss
        self.tc = (tn + ts) / 2


ROAD = Span("weg", "niet_hell", -10.70, -2.10, -57.3, -41.3)
RAIL = Span("bahn", "niet_blau", 3.05, 7.85, -31.7, -22.1)

k = Kit(60.0)
kol = Kit(1000.0)
up = V(0, 0, 1)


def ytop(i):
    return TOP.get(min(i, NF - i), 7.90)


def ydep(i):
    return DEP.get(min(i, NF - i), 0.60)


def yline(x, tab):
    """Höhe über der Feldkoordinate x (in Feldern), zwischen den Knoten geradlinig"""
    x = min(max(x, 0.0), NF)
    i = min(int(x), NF - 1)
    return tab(i) + (tab(i + 1) - tab(i)) * (x - i)


# ------------------------------------------------------------------------------------------------ Stabformen
def flat(mat, p0, p1, w, n, th=0.012, kind=S_WELD, edges=True):
    """Flachstahl von p0 nach p1, Breite w, Normale n"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax = unit(p1 - p0)
    n = unit(np.asarray(n, float) - ax * np.dot(n, ax))
    v = np.cross(n, ax) * w / 2
    h = n * th / 2
    k.sweep(mat, [[p - v - h, p + v - h, p + v + h, p - v + h] for p in (p0, p1)], kinds=[kind, S_WELD, kind, S_WELD], caps=(edges, edges))


def angle(mat, p0, p1, w, h, n, side=1, th=0.012, kind=S_RIVET):
    """Winkel: Schenkel w mit Außennormale n, abstehender Schenkel h an der Kante side"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax = unit(p1 - p0)
    n = unit(np.asarray(n, float) - ax * np.dot(n, ax))
    v = np.cross(n, ax) * side
    q = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (w / 2 - th, h), (w / 2 - th, th), (-w / 2, th)]
    k.sweep(mat, [[p + v * a + n * b for a, b in q] for p in (p0, p1)], kinds=[kind, S_WELD, S_WELD, S_WELD, kind, S_WELD], caps=(False, False))


def zigzag(mat, p0, p1, half, axis, pitch, w=0.055, n=None, skip=()):
    """Vergitterung aus Flachstahl zwischen zwei Stäben im Abstand 2 * half in Richtung axis"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0)
    m = max(int(round(L / pitch)), 1)
    a = unit(axis) * half
    n = np.cross(p1 - p0, axis) if n is None else n
    for i in range(m):
        q0, q1 = p0 + (p1 - p0) * i / m, p0 + (p1 - p0) * (i + 1) / m
        if any(abs((i + 0.5) / m - x) < 0.5 / m + 0.02 for x in skip):
            continue
        e = 1 if i % 2 else -1
        flat(mat, q0 - a * e, q1 + a * e, w, n, 0.01, edges=False)


# ------------------------------------------------------------------------------------------------ Hauptträger
def cross_y(i0, y0, i1, y1, j0, z0, j1, z1):
    """Kreuzung zweier Diagonalen in Feldkoordinaten"""
    a, b = (y1 - y0) / (i1 - i0), (z1 - z0) / (j1 - j0)
    x = (z0 - y0 + a * i0 - b * j0) / (a - b)
    return x, y0 + a * (x - i0)


def truss(sp, t0, s0, inner):
    """inner: Richtung (+1/-1) zur Brückenmitte"""
    M = sp.mat
    X = lambda i: s0 + FW * i
    # Obergurt: zwei Stege mit Fußwinkeln, breites Deckblech, unten vergittert
    st = [(-0.09, 2.11, 0.78)] + [(i, ytop(i), ydep(i)) for i in (1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21, 22, 23)] + [(NF + 0.09, 2.11, 0.78)]
    for o in (-1, 1):
        w = t0 + o * SW
        k.sweep(M, [[V(X(i), w - o * .007, y - .02), V(X(i), w - o * .007, y - h), V(X(i), w + o * .075, y - h), V(X(i), w + o * .075, y - h + .012),
                     V(X(i), w + o * .007, y - h + .012), V(X(i), w + o * .007, y - .02)] for i, y, h in st],
                kinds=[S_RIVET, S_WELD, S_WELD, S_WELD, S_RIVET, S_WELD], top=[y for _, y, _ in st])
    k.sweep(M, [[V(X(i), t0 - .34, y - .02), V(X(i), t0 + .34, y - .02), V(X(i), t0 + .34, y), V(X(i), t0 - .34, y)] for i, y, h in st],
            kinds=[S_WELD, S_WELD, S_RIVET, S_WELD])
    for (i, y, h), (j, z, g) in zip(st[1:-2], st[2:-1]):
        zigzag(M, V(X(i), t0, y - h + .02), V(X(j), t0, z - g + .02), SW - .02, V(0, 1, 0), 0.62)
    # Untergurt: Kasten mit überstehendem Fußblech, oben offen und vergittert
    sb = [V(X(i), 0, 0)[0] for i in (0.13, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, NF - 0.13)]
    for o in (-1, 1):
        w = t0 + o * SW
        k.sweep(M, [[V(s, w - o * .007, YUB), V(s, w + o * .007, YUB), V(s, w + o * .007, YUT - .012), V(s, w + o * .08, YUT - .012), V(s, w + o * .08, YUT), V(s, w - o * .007, YUT)] for s in sb],
                kinds=[S_WELD, S_RIVET, S_WELD, S_WELD, S_WELD, S_RIVET], top=YUT)
    k.sweep(M, [[V(s, t0 - .33, YUB - .02), V(s, t0 + .33, YUB - .02), V(s, t0 + .33, YUB), V(s, t0 - .33, YUB)] for s in sb], kinds=[S_RIVET, S_WELD, S_RIVET, S_WELD])
    zigzag(M, V(X(0.2), t0, YUT - .02), V(X(NF - 0.2), t0, YUT - .02), SW, V(0, 1, 0), 0.66)
    for i in range(1, NF):                                 # Steifen an den Knoten
        for o in (-1, 1):
            k.box(M, V(X(i), t0 + o * (SW + .035), (YUB + YUT) / 2), V(0, 0, 0.29), V(0.05, 0, 0), V(0, 0.028, 0), S_WELD, caps=(False, False))
    # Endpfosten: genietete Stegbleche, Eckbleche oben und unten, dazwischen Vergitterung
    for e, i0 in ((1, 0), (-1, NF)):
        x = lambda a: X(i0) + e * a
        cu = lambda a: yline(a / FW, ytop) - 0.77             # Unterkante Obergurt am Ende
        for o in (-1, 1):
            t = t0 + o * (SW + .014)
            n = V(0, 1, 0)
            k.plate(M, [V(x(-.29), t, YUB), V(x(.42), t, YUB), V(x(.42), t, cu(.42) + .05), V(x(-.29), t, 1.40)], n, .014, KNOTEN, top=2.0, base=YUB)
            k.plate(M, [V(x(.42), t, 1.05), V(x(.55), t, 1.18), V(x(.72), t, 1.24), V(x(1.45), t, 1.70), V(x(1.70), t, cu(1.70) + .05), V(x(.42), t, cu(.42) + .05)], n, .014, KNOTEN, top=2.5)
            k.plate(M, [V(x(.42), t, YUT - .1), V(x(1.30), t, YUT - .1), V(x(1.30), t, -.42), V(x(.86), t, -.34), V(x(.62), t, -.24), V(x(.47), t, .02), V(x(.42), t, .10)], n, .014, KNOTEN, base=YUB)
            for a, d in ((-.29, 1), (.42, -1)):            # Eckwinkel der Pfostenkanten
                k.box(M, V(x(a + d * .035), t - o * .045, -.15), V(0, 0, 1.5), V(.035, 0, 0), V(0, .035, 0), S_RIVET, caps=(False, False))
        for a in (-.28, .41):
            zigzag(M, V(x(a), t0, YUB + .1), V(x(a), t0, 1.25 if a < 0 else .95), SW - .01, V(0, 1, 0), .42, .065)
        k.box(M, V(x(.06), t0, YUB - .05), V(.40, 0, 0), V(0, .36, 0), V(0, 0, .03), S_WELD)
        k.box("lager", V(x(.06), t0, YUB - .16), V(.26, 0, 0), V(0, .30, 0), V(0, 0, .08), S_WELD)
        for o in (-1, 1):
            k.box("lager", V(x(.06), t0 + o * .33, YUB - .15), V(.20, 0, 0), V(0, .03, 0), V(0, 0, .11), S_WELD)
    # Diagonalen. Zum Auflager steigend: Winkelpaare außen auf den Stegen, vergittert. Fallend: breite Flachstähle innen.
    foot = -1.50
    O, I = [], []                                          # (Fußknoten, Höhe, Kopfknoten, Höhe)
    for i in range(1, NF):
        for d in (2, -2):
            j = i + d
            if not 1 <= j <= NF - 1:
                continue
            outer = (d > 0) == (i < NF / 2) and i != NF // 2
            (O if outer else I).append((j, foot, i, ytop(i) - (0.05 if outer else 0.25)))
    for m in (lambda i: i, lambda i: NF - i):
        O += [(m(1), foot, m(.2), 1.95), (m(2), foot, m(.22), 1.98)]
        I += [(m(.14), -1.0, m(1), ytop(1) - .35), (m(.24), -.95, m(2), ytop(2) - .35)]
    for j, y0, i, y1 in O:
        a, b = V(X(j), t0, y0), V(X(i), t0, y1)
        for o in (-1, 1):
            q = V(0, o * (SW + .008), 0)
            angle(M, a + q, b + q, .15, .085, V(0, o, 0), side=o * (1 if i > j else -1))
        f = lambda y: (y - y0) / (y1 - y0)
        ya, yb = YUT + .25, y1 - (.85 if y1 > 2.5 else .9)
        if yb - ya > .8:
            zigzag(M, a + (b - a) * f(ya), a + (b - a) * f(yb), SW + .01, V(0, 1, 0), .66)
    for j, y0, i, y1 in I:
        for o in (-1, 1):
            q = V(0, o * (SW - .016), 0)
            flat(M, V(X(j), t0, y0) + q, V(X(i), t0, y1) + q, .29, V(0, 1, 0), .014, S_RIVET, edges=False)
            flat(M, V(X(j), t0, y0) + q - V(0, o * .045, 0), V(X(i), t0, y1) + q - V(0, o * .045, 0), .012, V(0, 1, 0), .075, edges=False)
    # Längsriegel durch die Kreuzungen, Knotenbleche an der mittleren Reihe
    up_ = {(j, i): (y0, y1) for j, y0, i, y1 in O + I}
    mid, low = [], []
    for c in range(2, NF - 1):
        a, b = up_[(c - 1, c + 1)] if (c - 1, c + 1) in up_ else (foot, ytop(c + 1)), up_[(c + 1, c - 1)] if (c + 1, c - 1) in up_ else (foot, ytop(c - 1))
        x, y = cross_y(c - 1, a[0], c + 1, a[1], c + 1, b[0], c - 1, b[1])
        mid.append((x, y - .12))
    for c in range(1, NF - 2):                             # untere Reihe in Feldmitte: Fuß c -> Kopf c+2, Fuß c+1 -> Kopf c-1
        if c - 1 < 1 or c + 2 > NF - 1:
            continue
        x, y = cross_y(c, foot, c + 2, ytop(c + 2), c + 1, foot, c - 1, ytop(c - 1))
        low.append((x, y - .12))
    mid = [(.78, 1.12)] + mid + [(NF - .78, 1.12)]
    low = [(1.33, .13)] + low + [(NF - 1.33, .13)]
    for L in (mid, low):
        for (x0, a), (x1, b) in zip(L[:-1], L[1:]):
            for o in (-1, 1):
                q = V(0, o * (SW + .024), 0)
                angle(M, V(X(x0), t0, a) + q, V(X(x1), t0, b) + q, .13, .075, V(0, o, 0), side=-o)
            zigzag(M, V(X(x0), t0, a), V(X(x1), t0, b), SW, V(0, 1, 0), 0.8, .05)
    for x, y in mid[1:-1]:
        t = t0 + inner * (SW + .042)
        c = V(X(x), t, y + .06)
        k.plate(M, [c + V(a * .30, 0, b * .26) for a, b in ((-1, -.45), (-.45, -1), (.45, -1), (1, -.45), (1, .45), (.45, 1), (-.45, 1), (-1, .45))], V(0, 1, 0), .014, KNOTEN)


# ------------------------------------------------------------------------------------------------ Verbände
def skew_t(sp, i, s):
    """t, bei dem die Schräge durch die Knoten i beider Träger die Stelle s erreicht"""
    return sp.tn + (s - (sp.sn + FW * i)) / (sp.ss - sp.sn) * (sp.ts - sp.tn)


def bracing(sp):
    M = sp.mat
    off = int(round((sp.ss - sp.sn) / FW))
    hw = (sp.ts - sp.tn) / 2 - .30
    YM, YS = 3.05, 5.36                                    # mittlere Kreuzung, Querriegel an der oberen Kreuzung
    c = lambda s, y: V(s, sp.tc, y)
    for h2 in range(1, 2 * (NF + off), 2):                 # halbzahlige Knoten des Nordträgers
        n = h2 / 2
        m = n - off
        s = sp.sn + FW * n
        fn, fs = 3 < n < NF - 3, 3 < m < NF - 3
        if not fn and not fs:
            continue
        ends = []
        for ok, sg in ((fn, -1), (fs, 1)):
            if ok:
                g = V(s, sp.tc + sg * hw, YS)
                ends.append(g)
                a = -sg
                k.plate(M, [g + V(0, a * -.04, -.42), g + V(0, a * .30, -.30), g + V(0, a * .85, -.02), g + V(0, a * .85, .30), g + V(0, a * .30, .52), g + V(0, a * -.04, .60)], V(1, 0, 0), .014, KNOTEN)
            else:                                          # Riegel endet am letzten Schrägriegel
                i = 4 if (n < 12) else NF - 4
                t = skew_t(sp, i, s)
                ends.append(V(s, t, YS + 1.2))
        a, b = ends
        full = fn and fs
        if not full:
            for dy in (.05, .28):
                angle(M, a + V(0, 0, dy), b + V(0, 0, dy), .10, .07, V(1, 0, 0), kind=S_WELD)
            continue
        for dy, sd in ((-.02, 1), (.24, -1)):
            for e in (-1, 1):
                angle(M, a + V(e * .012, 0, dy), b + V(e * .012, 0, dy), .10, .08, V(e, 0, 0), side=sd * e)
        for f in np.linspace(.12, .88, 7):
            k.box(M, a + (b - a) * f + V(0, 0, .11), V(0, 0, .16), V(0, .05, 0), V(.006, 0, 0), S_WELD, caps=(False, False))
        q = c(s, YS)
        k.plate(M, [q + V(0, x, y) for x, y in ((-.5, -.10), (-.22, -.30), (.22, -.30), (.5, -.10), (.5, .36), (.22, .55), (-.22, .55), (-.5, .36))], V(1, 0, 0), .016, KNOTEN)
        for e in (-1, 1):
            r = []
            for sg in (-1, 1):
                # Giebelstreben von der mittleren Kreuzung zur Riegelmitte, Kreuz weiter zum Obergurt
                p0 = V(s + e * FW / 2, sp.tc + sg * hw, YM + .1)
                p1 = V(s + e * .06, sp.tc + sg * .16, YS - .12)
                angle(M, p0, p1, .11, .09, V(e * .75, 0, -.65), side=1)
                top = V(s + e * FW / 2, sp.tc + sg * (hw + .02), 7.24)
                angle(M, V(s + e * .06, sp.tc + sg * .16, YS + .38), top, .09, .075, V(e, 0, -.3), side=1)
                mq = (p0 + p1) / 2
                r.append(mq)
                angle(M, V(s, sp.tc + sg * hw, YS - .22), mq, .09, .07, V(e, 0, -.3), side=1, kind=S_WELD)
            for dy in (0, .1):
                angle(M, r[0] + V(0, 0, dy), r[1] + V(0, 0, dy), .08, .06, V(1, 0, 0), side=1 if dy else -1, kind=S_WELD)
    # Schräge Portalriegel an den Knoten 1 bis 4: Fachwerk mit Zickzack, in der Schräge der Kaimauer
    for e in (0, 1):
        R = []
        for i in range(1, 5):
            j = i if e == 0 else NF - i
            y = ytop(j) - (.42 if i < 4 else .50)
            a, b = V(sp.sn + FW * j, sp.tn, y), V(sp.ss + FW * j, sp.ts, y)
            ax = unit(b - a)
            a, b = a + ax * SW * 2.2, b - ax * SW * 2.2
            n = unit(np.cross(ax, up))
            R.append((a, b))
            for dy, sd in ((0, 1), (-.72, -1)):
                for o in (-1, 1):
                    angle(M, a + V(0, 0, dy) + n * o * .035, b + V(0, 0, dy) + n * o * .035, .10, .085, n * o, side=sd * o)
            L = np.linalg.norm(b - a)
            mm = int(round(L / .68))
            for u in range(mm):
                p, q = a + (b - a) * u / mm, a + (b - a) * (u + 1) / mm
                z = (0, -.72) if u % 2 else (-.72, 0)
                flat(M, p + V(0, 0, z[0]), q + V(0, 0, z[1]), .075, n, .016, S_WELD, edges=False)
                if u % 3 == 1:
                    k.box(M, p + V(0, 0, -.36), V(0, 0, .40), ax * .06, n * .05, S_WELD, caps=(False, False))
            for p, o in ((a, 1), (b, -1)):
                k.plate(M, [p + ax * o * x + V(0, 0, z) for x, z in ((-.12, .16), (.50, .06), (.95, .06), (.95, -.06), (.55, -.62), (1.0, -.68), (1.0, -.78), (.45, -.80), (-.12, -1.02))], n, .014, KNOTEN)
        # Verband in der Ebene des Obergurts zwischen den Schrägriegeln
        for (a, b), (g, h) in zip(R[:-1], R[1:]):
            P = [(a + (b - a) * f, g + (h - g) * f) for f in (.02, 1 / 3, 2 / 3, .98)]
            for p, q in P[1:3]:
                angle(M, p, q, .09, .07, up, kind=S_WELD)
            for u in range(3):
                angle(M, P[u][0], P[u + 1][1], .08, .06, up, kind=S_WELD)


# ------------------------------------------------------------------------------------------------ Fahrbahnen
def ends(sp, t, d=0.0):
    """Anfang und Ende der Fahrbahn auf der Linie t"""
    a = sp.sn + (t - sp.tn) * SKEW
    return a - .75 + d, a + FW * NF + .75 - d


def band(sp, mat, t0, y0, t1, y1, n, kind=0, step=4.8, d=0.0, u0=0.0, **kw):
    """Längsstreifen zwischen den schrägen Enden"""
    a0, b0 = ends(sp, t0, d)
    a1, b1 = ends(sp, t1, d)
    m = max(int(round((min(b0, b1) - max(a0, a1)) / step)), 1)
    S0 = [a0, *np.linspace(max(a0, a1), min(b0, b1), m + 1), b0]
    S1 = [a1, *np.linspace(max(a0, a1), min(b0, b1), m + 1), b1]
    w = math.hypot(t1 - t0, y1 - y0)
    for i in range(len(S0) - 1):
        if max(S0[i + 1] - S0[i], S1[i + 1] - S1[i]) < 1e-3:
            continue
        P = [V(S0[i], t0, y0), V(S0[i + 1], t0, y0), V(S1[i + 1], t1, y1), V(S1[i], t1, y1)]
        uv = [(S0[i], u0), (S0[i + 1], u0), (S1[i + 1], u0 + w), (S1[i], u0 + w)]
        for q in ((0, 1, 2), (0, 2, 3)):
            if np.linalg.norm(np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]])) > 1e-6:
                k.tri(mat, [P[j] for j in q], unit(V(*n)), [uv[j] for j in q], kind=kind, width=w, **kw)


def ibeam(mat, p0, p1, h, b, tw=.012, tf=.016):
    """I-Träger, Oberkante auf der Linie p0-p1"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    sd = unit(np.cross(p1 - p0, up))
    q = [(-b, 0), (b, 0), (b, -tf), (tw, -tf), (tw, -h + tf), (b, -h + tf), (b, -h), (-b, -h), (-b, -h + tf), (-tw, -h + tf), (-tw, -tf), (-b, -tf)]
    k.sweep(mat, [[p + sd * a + up * y for a, y in q] for p in (p0, p1)], kinds=[S_WELD, S_WELD, S_WELD, S_RIVET, S_WELD, S_WELD, S_RIVET, S_WELD, S_WELD, S_RIVET, S_WELD, S_WELD], caps=(False, False))


def crossgirders(sp, ytop_, h):
    """Querträger rechtwinklig zwischen den Untergurtknoten, an den Enden auf den schrägen Abschlussträger"""
    off = int(round((sp.ss - sp.sn) / FW))
    for n in range(0, NF + off + 1):
        s = sp.sn + FW * n
        a = sp.tn + SW if n <= NF else skew_t(sp, NF, s)
        b = sp.ts - SW if n >= off else skew_t(sp, 0, s)
        if b - a > .6:
            ibeam(sp.mat, V(s, a, ytop_), V(s, b, ytop_), h, .11)
    for i in (0, NF):
        a, b = V(sp.sn + FW * i, sp.tn, ytop_), V(sp.ss + FW * i, sp.ts, ytop_)
        ibeam(sp.mat, a + unit(b - a) * .6, b - unit(b - a) * .6, h, .11)


def windbracing(sp, y):
    """unterer Windverband aus gekreuzten Flachstählen"""
    off = int(round((sp.ss - sp.sn) / FW))
    for n in range(off, NF - 1, 2):
        s = sp.sn + FW * n
        for z, (a, b) in enumerate(((sp.tn, sp.ts), (sp.ts, sp.tn))):
            flat(sp.mat, V(s, a, y - z * .02), V(s + 2 * FW, b, y - z * .02), .11, up, .012, S_RIVET, edges=False)


WT0, WT1 = -8.85, -3.95                                    # Kanten des Belags
GN, GS_ = -8.78, -4.02                                     # Geländerachsen


def roadway():
    sp = ROAD
    band(sp, "belag", WT0, YD, WT1, YD, (0, 0, 1), C_KAPPE)
    band(sp, sp.mat, sp.tn + SW, YD - .03, sp.ts - SW, YD - .03 - .001, (0, 0, -1), S_RIVET)
    for t, o in ((WT0, -1), (WT1, 1)):
        band(sp, sp.mat, t, YD - .12, t, YD, (0, o, 0), S_WELD)
    # Randbereich: tiefer liegende Rinne aus Stahlblech, Kabelkanal mit Abdeckung, Fußwinkel des alten Gitters
    for e, tw in ((-1, sp.tn + SW), (1, sp.ts - SW)):
        a = WT0 if e < 0 else WT1
        c0, c1 = a + e * .62, a + e * .96
        band(sp, sp.mat, a, YD - .12, tw, YD - .12, (0, 0, 1), S_RIVET)
        band(sp, "kanal", c0, YD + .02, c1, YD + .02, (0, 0, 1), C_KAPPE)
        for t, o in ((c0, -e), (c1, e)):
            band(sp, "kanal", t, YD - .12, t, YD + .02, (0, o, 0), C_SIDE)
        g = tw - e * .16
        for t, o in ((g - .012, -1), (g + .012, 1)):
            band(sp, sp.mat, t, YD - .12, t, YD + .06, (0, o, 0), S_RIVET)
        band(sp, sp.mat, g - .06, YD + .06, g + .06, YD + .06, (0, 0, 1), S_WELD)
    # Fugen der Belagtafeln alle 2,4 m
    a, b = ends(sp, sp.tc)
    for s in np.arange(sp.sn + 1.2, sp.ss + FW * NF, 2.4):
        t0 = max(WT0 + .1, sp.tn + (s - sp.sn - FW * NF - .5) / SKEW)
        t1 = min(WT1 - .1, sp.tn + (s - sp.sn + .5) / SKEW)
        if t1 - t0 > .5:
            k.box("fugenstahl", V(s, (t0 + t1) / 2, YD + .002), V(0, (t1 - t0) / 2, 0), V(.012, 0, 0), V(0, 0, .003), S_RAIL)
    crossgirders(sp, YD - .30, .62)
    for t in np.linspace(sp.tn + 1.1, sp.ts - 1.1, 6):     # Längsträger
        a, b = ends(sp, t, .9)
        ibeam(sp.mat, V(a, t, YD - .04), V(b, t, YD - .04), .26, .07, .008, .010)
    windbracing(sp, YUB + .06)
    # gelbe Tafel für die Schifffahrt an der Elbseite: Durchfahrt in Brückenmitte
    c = V(35.12 - 57.3, sp.tn - .42, .53)
    r = .64
    P = [c + V(-r, 0, 0), c + V(0, 0, -r), c + V(r, 0, 0), c + V(0, 0, r)]
    k.plate("schild_gelb", P, V(0, 1, 0), .008, 0)
    for z in (-.3, .3):
        k.box("lager", c + V(0, .05, z), V(.30, 0, 0), V(0, .03, 0), V(0, 0, .02), S_RAIL)


def railway():
    sp = RAIL
    crossgirders(sp, YR - .30, .48)
    windbracing(sp, YR - .80)
    for t in (4.95, 6.60):                                 # Schwellenträger unter den Schienen
        a, b = ends(sp, t, .8)
        ibeam(sp.mat, V(a, t, YR), V(b, t, YR), .32, .13)
    for t in (4.95, 6.60):
        for i in np.arange(sp.sn + (t - sp.tn) * SKEW + 1.6, sp.sn + (t - sp.tn) * SKEW + FW * NF - 1, 1.6):
            for o in (-1, 1):
                k.quad(sp.mat, V(i, t + o * .012, YR - .02), V(i, t + o * .12, YR - .02), V(i, t + o * .12, YR - .30), V(i, t + o * .012, YR - .30), V(1, 0, 0), kind=S_WELD)
    # Dienstwege neben dem Gleis aus Riffelblech auf Konsolen
    for a, b in ((sp.tn + .55, 4.40), (7.15, sp.ts - .55)):
        band(sp, "riffelblech", a, YR + .10, b, YR + .10, (0, 0, 1), C_KAPPE)
        band(sp, sp.mat, a, YR + .08, b, YR + .08, (0, 0, -1), S_WELD)
        for t, o in ((a, -1), (b, 1)):
            band(sp, sp.mat, t, YR - .02, t, YR + .12, (0, o, 0), S_WELD)


# ------------------------------------------------------------------------------------------------ Kaimauern
def quay():
    """Widerlager in der Flucht der Kaimauer: Bruchstein mit Lagerbank vor der Kammerwand, seitlich in voller Höhe"""
    d = unit(V(SKEW, 1, 0))
    for e, s0 in ((1, ROAD.sn), (-1, ROAD.sn + FW * NF)):
        n = V(1, -SKEW, 0) / math.hypot(1, SKEW) * e         # zur Wasserseite
        P = lambda t, o, y: V(s0 + (t - ROAD.tn) * SKEW, t, 0) + n * o + V(0, 0, y)
        face = 1.15
        # Abschnitte: t von, t bis, Höhe der Mauerkrone, Lagerbank ja/nein, Höhe der Kammerwand
        for a, b, y, bank, yb in ((-13.6, -11.7, -.95, False, 0), (-11.7, -1.1, YUB - .25, True, YD - .14), (-1.1, 2.1, -1.05, False, 0), (2.1, 8.8, YUB - .25, True, YG - .22), (8.8, 11.6, -1.25, False, 0)):
            L = np.linspace(a, b, max(int((b - a) / 1.6), 1) + 1)
            back = -.55 if bank else -2.2
            for t0, t1 in zip(L[:-1], L[1:]):
                u0, u1 = t0 * math.hypot(1, SKEW), t1 * math.hypot(1, SKEW)
                for y0, y1 in ((-10.4, -6.0), (-6.0, y)):
                    k.quad("kaimauer", P(t0, face + (-6 - y0) * .04 if y0 < -6 else face, y0), P(t1, face + (-6 - y0) * .04 if y0 < -6 else face, y0), P(t1, face, y1), P(t0, face, y1), n,
                           [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], kind=0, width=0.0, top=y, base=-9.8)
                k.quad("abdeckung", P(t0, face, y), P(t1, face, y), P(t1, back, y), P(t0, back, y), up, [(u0, 0), (u1, 0), (u1, face - back), (u0, face - back)], kind=C_KAPPE)
                if bank:
                    k.quad("kaimauer", P(t0, back, y), P(t1, back, y), P(t1, back, yb), P(t0, back, yb), n, [(u0, y), (u1, y), (u1, yb), (u0, yb)], kind=0, width=0.0, top=yb, base=y)
                    k.quad("abdeckung", P(t0, back, yb), P(t1, back, yb), P(t1, back - .9, yb), P(t0, back - .9, yb), up, [(u0, 0), (u1, 0), (u1, .9), (u0, .9)], kind=C_KAPPE)
            for t, o in ((a, -1), (b, 1)):                   # Stirnseiten der Sprünge
                k.quad("kaimauer", P(t, face, y), P(t, -2.2, y), P(t, -2.2, -10.4), P(t, face, -10.4), V(0, o, 0), [(0, y), (3.3, y), (3.3, -10.4), (0, -10.4)], kind=0, width=0.0, top=y, base=-9.8)
            if not bank:                                     # Deckplatten mit Überstand
                for t0, t1 in zip(L[:-1], L[1:]):
                    q0, q1 = P(t0, face + .06, y), P(t1, face + .06, y)
                    k.box("abdeckung", (q0 + q1) / 2 + n * -.32 + V(0, 0, .02), (q1 - q0) / 2 * .996, n * .34, V(0, 0, .13), C_KAPPE)


def ramps():
    """Rampen des Elberadwegs vom Gelände auf die Höhe der Brücke, seitlich Einfassung aus Betonborden"""
    out = []
    pfad = os.path.join(kit.DATA, "tiles", "408_5656", "terrain.f32")
    boden = kit.Boden("408_5656", ORIGIN, AXIS) if os.path.exists(pfad) else lambda s, t: YG
    for e in (-1, 1):
        ln = 15.0
        N = 20
        A = lambda t: ends(ROAD, t)[0 if e < 0 else 1] - e * .35
        T = [WT0 - .55] + [float(t) for t in np.linspace(WT0 - .30, WT1 + .30, math.ceil((WT1 - WT0 + .6) / .5) + 1)] + [WT1 + .55]
        weg = getattr(boden, "weg", lambda s, t, y, rest: y)
        # Das Gelände liegt an den Enden zwischen YG und 30 cm darüber: Jede Längslinie läuft auf die Höhe, die sie dort antrifft
        fuss = {t: boden(A(t) + e * ln, t) for t in T}
        Y = {(i, t): weg(A(t) + e * ln * i / N, t, YD + (fuss[t] - .015 - YD) * kit.smoothstep(0, 1, i / N), ln * (N - i) / N) for i in range(N + 1) for t in T}
        for i in range(N):
            f0, f1 = i / N, (i + 1) / N
            g = lambda t, f, dy: V(A(t) + e * f * ln, t, Y[round(f * N), t] + dy)
            for j, (a, b) in enumerate(zip(T[:-1], T[1:])):
                m, dy = ("bord_beton", .03) if j in (0, len(T) - 2) else ("asphalt", 0)
                q = [g(a, f0, dy), g(a, f1, dy), g(b, f1, dy), g(b, f0, dy)]
                k.quad(m, *q, up, [(x[0], x[1]) for x in q], kind=C_KAPPE)
                out.append(q)
                if i == N - 1:                             # Auslauf: flacher Keil bis unter den Boden statt einer Stufe
                    z = [V(x[0] + e * .4, x[1], boden(x[0] + e * .4, x[1]) - .02) for x in (q[1], q[2])]
                    z = [q[1], z[0], z[1], q[2]]
                    k.quad(m, *z, up, [(x[0], x[1]) for x in z], kind=C_KAPPE)
                    out.append(z)
            for t, o in ((T[0], -1), (T[-1], 1)):
                q = [g(t, f0, .03), g(t, f1, .03), V(A(t) + e * f1 * ln, t, -1.9), V(A(t) + e * f0 * ln, t, -1.9)]
                k.quad("bord_beton", *q, V(0, o, 0), kind=C_SIDE)
            for t, o in ((T[1], 1), (T[-2], -1)):
                q = [g(t, f0, .03), g(t, f1, .03), g(t, f1, 0), g(t, f0, 0)]
                k.quad("bord_beton", *q, V(0, o, 0), kind=C_SIDE)
    return out


# ------------------------------------------------------------------------------------------------ Geländer
def mesh_railing(L=2.4, H=1.30):
    """Geländer des Radwegs: Doppelpfosten aus Flachstahl, breiter Handlauf, Rahmen mit Wellengitter"""
    r = Kit(1000.0)
    m = "gelaenderrahmen"
    for e in (-1, 1):
        r.box(m, V(e * .045, .0, H / 2), V(0, 0, H / 2), V(.008, 0, 0), V(0, .045, 0), S_RAIL)
    r.box(m, V(0, 0, .010), V(.10, 0, 0), V(0, .085, 0), V(0, 0, .010), S_RAIL)
    for a in (-1, 1):
        for b in (-1, 1):
            r.tube(m, [V(a * .075, b * .062, .02), V(a * .075, b * .062, .042)], .010, 6)
    r.box(m, V(L / 2, .012, H), V(L / 2, 0, 0), V(0, .062, 0), V(0, 0, .022), S_RAIL, caps=(False, False))
    a, b, y0, y1 = .10, L - .10, .12, H - .13
    for y in (y0, y1):
        r.box(m, V(L / 2, .0, y), V((b - a) / 2, 0, 0), V(0, .020, 0), V(0, 0, .025), S_RAIL)
    for x in (a, b):
        r.box(m, V(x, .0, (y0 + y1) / 2), V(0, 0, (y1 - y0) / 2 + .025), V(.025, 0, 0), V(0, .020, 0), S_RAIL)
        for y in (.32, H - .32):
            r.box(m, V(x - .04 if x == a else x + .04, 0, y), V(.03, 0, 0), V(0, .012, 0), V(0, 0, .012), S_RAIL)
    f = m + "_fern"
    r.box(f, V(0, 0, H / 2), V(0, 0, H / 2), V(.053, 0, 0), V(0, .045, 0), S_RAIL, caps=(False, False))
    r.box(f, V(L / 2, .012, H), V(L / 2, 0, 0), V(0, .062, 0), V(0, 0, .022), S_RAIL, caps=(False, False))
    for y in (y0, y1):
        r.doppel(f, a, b, -.020, .020, y - .025, y + .025)
    for x in (a, b):
        r.doppel(f, x - .025, x + .025, -.020, .020, y0, y1)
    q = [V(a, .0, y0), V(b, .0, y0), V(b, .0, y1), V(a, .0, y1)]
    r.quad("wellengitter", *q, V(0, 1, 0), [(0, 0), (b - a, 0), (b - a, y1 - y0), (0, y1 - y0)])
    return r


def lattice(L=3.2, H=.98):
    """altes Gitter am Hauptträger: gekreuzte Flachstähle zwischen zwei Winkeln, Pfosten in Feldmitte"""
    r = Kit(1000.0)
    m = "gitterstab"
    for y in (.03, H - .03):
        r.box(m, V(L / 2, 0, y), V(L / 2, 0, 0), V(0, .022, 0), V(0, 0, .028), S_RAIL, caps=(False, False))
    n = 16
    d = L / n
    w = .012
    rise = 3 * d
    for sg in (-1, 1):
        for i in range(-3, n):
            x0, x1 = i * d, i * d + rise
            y0, y1 = .05, H - .05
            a, b = max(x0, 0), min(x1, L)
            if b - a < .02:
                continue
            f = lambda x: (x - x0) / rise
            ya, yb = y0 + (y1 - y0) * f(a), y0 + (y1 - y0) * f(b)
            if sg < 0:
                a, b = L - a, L - b
            t = sg * .007
            c0, c1 = V(a, t, ya), V(b, t, yb)
            v = unit(np.cross(c1 - c0, V(0, 1, 0))) * w
            for o in (-1, 1):
                r.quad(m, c0 - v, c1 - v, c1 + v, c0 + v, V(0, o, 0), kind=S_RAIL)
    r.box(m, V(0, 0, H / 2 - .08), V(0, 0, H / 2 + .08), V(.03, 0, 0), V(0, .02, 0), S_RAIL)
    return r


def reihen():
    A, B = [], []
    for sg, t in ((-1, GN), (1, GS_)):
        a, b = ends(ROAD, t)
        n = int(round((b - a + 4.0) / 2.4))
        d = (b - a + 4.0) / n
        for i in range(n):
            s = a - 2.0 + i * d
            A.append([sg, round(s, 3), sg * t, YD, round(s + d, 3), sg * t, YD])
    for sg, t, s0 in ((-1, ROAD.tn + SW + .16, ROAD.sn), (1, ROAD.ts - SW - .16, ROAD.ss)):
        for i in range(NF):
            if i in (0, NF - 1):
                continue
            s = s0 + FW * i
            B.append([sg, round(s, 3), round(sg * t, 3), YD + .06, round(s + FW, 3), round(sg * t, 3), YD + .06])
    return [(mesh_railing(), A, 2.4), (lattice(), B, FW)]


# ------------------------------------------------------------------------------------------------ Kollision
def collider(ramp):
    q = lambda *v: kol.quad("kollision", *v, uv=[(0, 0)] * 4)
    for sp, t0, t1, y in ((ROAD, ROAD.tn, ROAD.ts, YD), (RAIL, RAIL.tn, RAIL.ts, YR + .17)):
        a0, b0 = ends(sp, t0)
        a1, b1 = ends(sp, t1)
        q(V(a0, t0, y), V(b0, t0, y), V(b1, t1, y), V(a1, t1, y))
        q(V(a0, t0, YUB), V(b0, t0, YUB), V(b1, t1, YUB), V(a1, t1, YUB))
        for t in (t0 - SW, t0 + SW, t1 - SW, t1 + SW):
            a, b = ends(sp, t0 if t < sp.tc else t1, .45)
            q(V(a, t, YUB), V(b, t, YUB), V(b, t, 1.8), V(a, t, 1.8))
        for i in (0, NF):                                  # Pfosten
            for t, s in ((t0, sp.sn), (t1, sp.ss)):
                for x in (-.3, .42):
                    q(V(s + FW * i + (x if i == 0 else -x), t - SW, YUB), V(s + FW * i + (x if i == 0 else -x), t + SW, YUB), V(s + FW * i + (x if i == 0 else -x), t + SW, 2.0), V(s + FW * i + (x if i == 0 else -x), t - SW, 2.0))
    for t in (GN, GS_):
        a, b = ends(ROAD, t)
        q(V(a - 2, t, YD), V(b + 2, t, YD), V(b + 2, t, YD + 1.3), V(a - 2, t, YD + 1.3))
    for p in ramp:
        q(*p)


MATS = {"niet_hell": ("#9dc3cf", 0.5, 0.0), "niet_blau": ("#2b4a80", 0.5, 0.0), "lager": ("#4b5052", 0.6, 0.3), "belag": ("#57534f", 0.95, 0.0), "asphalt": ("#4a4948", 0.95, 0.0), "kanal": ("#9aa0a2", 0.6, 0.2),
        "fugenstahl": ("#a9a8a2", 0.5, 0.5), "riffelblech": ("#6f7476", 0.5, 0.5), "kaimauer": ("#5b5148", 0.95, 0.0), "abdeckung": ("#8d857a", 0.9, 0.0), "bord_beton": ("#a9a395", 0.9, 0.0), "schild_gelb": ("#f0c000", 0.5, 0.0),
        "gelaenderrahmen": ("#3b3a38", 0.5, 0.2), "wellengitter": ("#4a4a48", 0.5, 0.3), "gitterstab": ("#9dc3cf", 0.5, 0.0), "kollision": ("#ff00ff", 1.0, 0.0)}
RAMP = []


def parts():
    for sp in (ROAD, RAIL):
        truss(sp, sp.tn, sp.sn, 1)
        truss(sp, sp.ts, sp.ss, -1)
        bracing(sp)
    roadway()
    railway()
    quay()
    RAMP.extend(ramps())


def main():
    kit.reset()
    parts()
    collider(RAMP)
    fast = "--schnell" in kit.args()
    k.gruenden("408_5656", ORIGIN, AXIS, ("kaimauer",))
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    if not fast:
        k.bake_ao(rays=20, reach=4.0)
    k.build(MATS)
    k.fern(__file__, MATS, reach=4.0)
    (f, plz, _), (g, plg, lg) = reihen()
    for r, pre in ((f, "FELD_"), (g, "GITTER_")):
        if not fast:
            r.bake_ao(rays=12, reach=0.3, skip=("wellengitter",))
        r.build(MATS, pre)
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    print("Geländer", f.tris(), "x", len(plz), "Gitter", g.tris(), "x", len(plg))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": plz, "reihen": {"GITTER": {"len": lg, "platz": plg}}},
              open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
