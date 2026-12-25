"""Waldschlößchenbrücke Dresden (2007 bis 2013): Stabbogen über die Elbe, V-Stützen in den Vorländern.

Maße und Quellen: docs/bruecken.md. Lage und Höhen aus GeoSN-DOM1 und DOP20 (dl-de/by-2-0), Bauteile aus 39 Fotos
vermessen (Kamerarückrechnung). Die Fahrbahn folgt der Gradiente des Spiels (LoD2-Deck), deshalb liegt der Bogen
0,55 m tiefer als in Wirklichkeit, am Fuß noch 0,10 m; alle Maße gegenüber der Fahrbahn stimmen.

Aufruf: blender -b -P build_waldschloesschen.py -- <ausgabe.glb>
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bemalung as bm
import kit
from kit import Kit, Line, V, unit, smoothstep, smoothed, C_SIDE, C_PIER, C_SOFFIT, C_KAPPE, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "waldschloesschen.glb"

# ------------------------------------------------------------------------------------------------ Lage
# Ursprung = Bogenscheitel auf der Brückenachse, Achse zeigt nach Norden (Neustadt)
ORIGIN = (3290.6535, -1439.0717)
AXIS = (-0.0425594, -0.99909394)

SA, SE = -353.5, 311.0                 # Ende des Spieldecks (Altstadt, Neustadt)
WLS, WLN = -345.6, 287.0               # Vorderkante der Widerlager
G = Line([(-354, 5.12), (-353, 5.14), (-334, 5.57), (-119, 8.49), (-67, 8.63), (-62, 8.63), (66, 8.02), (220, 5.53), (226, 5.39), (312, 3.158)])
GS = smoothed(G, 18.0)                 # ausgerundete Gradiente für Gesims, Träger und Geländer
KL = Line([(-354, -6.9), (-347, -6.63), (-50, -6.35), (100, -6.21), (262, -6.1), (280, -6.6), (290, -8.2), (311, -8.65)])
KR = Line([(-354, 7.4), (-347, 7.33), (-50, 7.52), (100, 7.62), (262, 7.75), (280, 8.1), (290, 9.63), (311, 9.74)])
UP = 0.15                              # Gehweg über Fahrbahn
FUGE = 0.30                            # Breite der Dehnfugen
FUGEN = (-347.0, 288.0)                # ihre Mitte, über der Vorderkante der Widerlager (DOP20)

# Bogen: über dem Deck Kreis (DOM1: R = 131,9 m, Mitte auf 5 cm genau), darunter läuft das Bein steiler und fast gerade
# zum Fuß. Beine und Querschnitt aus dem Ausgleich über vier Seitenfotos, Breiten aus Orthofoto und Untersicht.
R, YA = 131.9, 19.77                   # wirkliche Höhen
TA = 8.75                              # Bogenachse quer, beide Ebenen stehen senkrecht
AXF = 71.5                             # Ende des Beins am Rücken
FL = 0.175                             # je Seite: Überstand des Rückens gegen die Unterseite, bezogen auf die Kastenhöhe (0,35 m bei 2 m)
HB = Line([(0, 1.40), (20, 1.54), (35, 1.82), (45, 2.02), (54, 2.02), (62, 1.91), (72, 1.80)])      # Höhe quer zur Achse
WB = Line([(0, 1.50), (20, 1.60), (30, 1.80), (40, 2.02), (54.7, 2.08), (62.7, 2.55), (72, 3.10)])  # Breite am Rücken


def drop(s):
    """Das Spieldeck liegt tiefer als das wirkliche: der Bogen folgt ihm mit 0,55 m, am Fuß sind es nur 0,10 m"""
    return 0.55 - 0.45 * min(max((abs(s) - 54) / 18, 0), 1)


def arch_real(a):
    kreis = lambda x: YA - R + math.sqrt(R * R - x * x)
    bein = lambda x: 3.64 - 0.576 * (x - 62) - 0.0016 * (x - 62) ** 2
    if a <= 52:
        return kreis(a)
    if a >= 56:
        return bein(a)
    f, L = (a - 52) / 4, 4
    m0, m1 = -52 / math.sqrt(R * R - 52 * 52), -0.576 + 0.0032 * 6
    return ((1 + 2 * f) * (1 - f) ** 2 * kreis(52) + f * (1 - f) ** 2 * L * m0 + f * f * (3 - 2 * f) * bein(56) - f * f * (1 - f) * L * m1)


def arch_top(s):
    return arch_real(abs(s)) - drop(s)


def arch_h(s):
    return HB(abs(s))


def arch_w(s):
    """mittlere Breite; der Kasten ist ein Trapez, am Rücken breiter als an der Unterseite"""
    return WB(abs(s)) - FL * arch_h(s)


def arch_tan(s):
    q = (arch_top(s + 0.25) - arch_top(s - 0.25)) / 0.5
    return unit(V(1, 0, q))


def arch_c(s):
    """Achspunkt, Querlage, Normale"""
    d = arch_tan(s)
    n = V(-d[2], 0, d[0])
    return V(s, 0, arch_top(s)) - n * arch_h(s) / 2, TA, n


def trapez(c, sd, up, wt, wb, h, lip, tf):
    """Kasten mit geneigten Stegen: wt Breite oben, wb unten, die Gurtbleche stehen um lip über"""
    a, b, g = wt / 2, wb / 2, h / 2
    m = lambda y: b + (a - b) * (y + g) / h - lip
    q = [(-b, -g), (b, -g), (b, -g + tf), (m(-g + tf), -g + tf), (m(g - tf), g - tf), (a, g - tf), (a, g), (-a, g), (-a, g - tf),
         (-m(g - tf), g - tf), (-m(-g + tf), -g + tf), (-b, -g + tf)]
    return [c + sd * x + up * y for x, y in q]


def width(s):
    """halbe Deckbreite: 24,9 m im Vorland, 28,6 m am Bogen"""
    return 12.5 + 1.8 * (1 - smoothstep(86, 128, abs(s)))


def depth(s):
    """Unterkante Trog unter Fahrbahn: im Stromfeld flacher (Flyer der Stadt: 2,21 m im Stromfeld, 3,11 m am Bogenfuß)"""
    if abs(s) < 56:
        return 2.30 + 0.42 * smoothstep(8, 56, abs(s))
    if s < 0:
        return 2.72 - 0.75 * smoothstep(160, 345, -s)
    return 2.72 - 0.55 * smoothstep(170, 288, s)


# Querträger: im Bogenfeld alle 10 m unter den Hängern, im Vorland rund 11,5 m; an jedem V-Kopf einer
VS = [  # Achse, Kopfabstand, Stiel waagerecht am Kopf, Breite am Kopf, Breite am Fuß (Ausgleich über fünf Fotos)
    (-153.8, 13.0, 3.9, 3.1, 1.92), (-221.0, 10.7, 3.2, 2.95, 1.86), (-277.8, 7.6, 2.5, 2.75, 1.8), (-321.5, 5.3, 2.0, 2.6, 1.75),
    (145.5, 13.0, 3.9, 3.1, 1.92), (206.0, 10.7, 3.2, 2.95, 1.86), (255.5, 7.5, 2.5, 2.75, 1.8)]
VT = 4.95                              # Achsabstand der Stiele von der Brückenmitte


def spread(a, b, n):
    return [a + (b - a) * i / n for i in range(1, n)]


def ribs():
    """Querträger: am Neustädter Ufer zwei, am Altstädter drei Felder mehr zwischen Landstrebe und V-Stütze"""
    r = [-45, -35, -25, -15, -5, 5, 15, 25, 35, 45]
    r += [-66.0, -77.5, -90.5, -102.0, -115.0, -128.0, 66.0, 78.5, 90.5, 105.0, 119.0]
    for v in VS:
        r += [v[0] - v[1], v[0], v[0] + v[1]]
    r += spread(-166.8, -210.3, 4) + spread(-231.7, -270.2, 4) + spread(-285.4, -316.2, 4) + spread(-326.8, WLS, 3)
    r += spread(158.5, 195.3, 3) + spread(216.7, 248.0, 3) + spread(263.0, WLN, 3)
    return sorted(r)


RIBS = ribs()
STEP = {-1: (51.5, 54.0), 1: (52.7, 54.9)}  # Podest und Antritt der Treppen (Altstadt, Neustadt)
STAIR = (51.6, 65.6)                   # Treppenöffnung im Gehweg (DOP: 51 bis 62,8 Süd, 53 bis 67,5 Nord)
LANE = (7.86, 9.72)                    # Streifen des Bogens im Gehweg

k = Kit(60.0)
glb_extra = {}


# ------------------------------------------------------------------------------------------------ Deck
def stations():
    st = set(np.round(np.arange(SA, SE + 0.1, 15.0 if kit.GROB[0] else 5.0), 2)) | {SA, SE, WLS, WLN, 289.4, -350.7}
    for sg in (-1, 1):
        st |= {sg * STAIR[0], sg * STAIR[1], sg * 48.6}
    out = []
    for s in sorted(st):
        if not out or s - out[-1] > 0.4:
            out.append(float(s))
    rand = [round(c + e * FUGE / 2, 3) for c in FUGEN for e in (-1, 1)]
    return sorted([s for s in out if all(abs(s - r) > 0.4 for r in rand)] + rand)


ST = stations()


def deck():
    """Fahrbahn, Bordstein, Gehweg, Gesims, Plattenunterseite"""
    for a, b in zip(ST[:-1], ST[1:]):
        ya, yb = G(a), G(b)
        # Fahrbahn: genau auf der Höhe des Spieldecks, damit Markierungen und Fahrzeuge aufliegen. In den Dehnfugen liegt Stahl
        fuge = any(abs((a + b) / 2 - c) < 0.01 for c in FUGEN)
        tl = [KL(a), -3.3, 0.3, 4.0, KR(a)]
        tr = [KL(b), -3.3, 0.3, 4.0, KR(b)]
        for i in range(0 if fuge else 4):
            k.quad("asphalt", V(a, tl[i], ya), V(b, tr[i], yb), V(b, tr[i + 1], yb), V(a, tl[i + 1], ya), V(0, 0, 1),
                   [(a, tl[i]), (b, tr[i]), (b, tr[i + 1]), (a, tl[i + 1])])
        for sg in (-1, 1):
            K = KL if sg < 0 else KR
            ka, kb = K(a), K(b)
            wa, wb = sg * (width(a) - 0.42), sg * (width(b) - 0.42)
            # Bordstein: Ansicht, Fase, 16 cm Kopf (rötlicher Granit), dann Gehwegbeton
            oa, ob = GS(a) + UP, GS(b) + UP
            ia, ib = ya + UP, yb + UP
            f = 0.02 * sg
            k.quad("bord", V(a, ka, ya - 0.05), V(b, kb, yb - 0.05), V(b, kb, ib - 0.02), V(a, ka, ia - 0.02), V(0, -sg, 0),
                   [(a, 0), (b, 0), (b, 0.18), (a, 0.18)])
            k.quad("bord", V(a, ka, ia - 0.02), V(b, kb, ib - 0.02), V(b, kb + f, ib), V(a, ka + f, ia), unit(V(0, -sg, 1)),
                   [(a, 0.18), (b, 0.18), (b, 0.21), (a, 0.21)])
            k.quad("bord", V(a, ka + f, ia), V(b, kb + f, ib), V(b, kb + 9 * f, ib), V(a, ka + 9 * f, ia), V(0, 0, 1),
                   [(a, 0.21), (b, 0.21), (b, 0.37), (a, 0.37)])

            def yy(s, t, inner, outer, kk, ww):
                q = (abs(t) - abs(kk)) / max(abs(ww) - abs(kk), 0.1)
                return inner + (outer - inner) * min(max(q, 0), 1)

            def strip(t0a, t0b, t1a, t1b):
                P = [V(a, t0a, yy(a, t0a, ia, oa, ka, wa)), V(b, t0b, yy(b, t0b, ib, ob, kb, wb)),
                     V(b, t1b, yy(b, t1b, ib, ob, kb, wb)), V(a, t1a, yy(a, t1a, ia, oa, ka, wa))]
                # UV2: Abstand von Handlauf und Bord, dafür liest der Gehwegshader u = längs, v = Abstand vom Geländer
                k.quad("gehweg", *P, V(0, 0, 1), [(p[0], abs(wa if i in (0, 3) else wb) + 0.42 - abs(p[1])) for i, p in enumerate(P)],
                       top=None)
            m = (abs(a) + abs(b)) / 2
            hole = m < STAIR[1]
            if fuge:
                continue
            if hole:
                strip(ka + 9 * f, kb + 9 * f, sg * LANE[0], sg * LANE[0])
                strip(sg * LANE[1], sg * LANE[1], wa, wb)
            else:
                strip(ka + 9 * f, kb + 9 * f, wa, wb)
            # Laibung der Öffnung
            if hole:
                for t, nn in ((LANE[0], 1), (LANE[1], -1)):
                    ta = sg * t
                    k.quad("beton", V(a, ta, oa), V(b, ta, ob), V(b, ta, ob - 0.45), V(a, ta, oa - 0.45), V(0, sg * nn, 0), kind=C_SIDE)
        # Unterseite der Fahrbahnplatte zwischen den Trögen und der Kragplatten
        if WLS <= a and b <= WLN + 0.01:
            za, zb = GS(a) - 0.32, GS(b) - 0.32
            # reicht bis in die Tröge: an den flacheren Enden stehen deren Stege weiter auseinander
            k.quad("beton", V(a, -3.1, za), V(b, -3.1, zb), V(b, 3.1, zb), V(a, 3.1, za), V(0, 0, -1),
                   [(a, 0), (b, 0), (b, 6.2), (a, 6.2)], kind=C_SOFFIT)
            for sg in (-1, 1):
                t0 = LANE[1] if (abs(a) + abs(b)) / 2 < STAIR[1] else 7.2
                if t0 > 8:
                    k.quad("beton", V(a, sg * 7.2, za), V(b, sg * 7.2, zb), V(b, sg * LANE[0], zb), V(a, sg * LANE[0], za), V(0, 0, -1),
                           [(a, 0), (b, 0), (b, 0.56), (a, 0.56)], kind=C_SOFFIT)
                wa, wb = width(a) - 0.6, width(b) - 0.6
                k.quad("beton", V(a, sg * t0, za), V(b, sg * t0, zb), V(b, sg * wb, zb + 0.1), V(a, sg * wa, za + 0.1), V(0, 0, -1),
                       [(a, 0), (b, 0), (b, wb - t0), (a, wa - t0)], kind=C_SOFFIT)
    # Gesims: zwei Bänder, das obere steht 4 cm vor
    st = list(np.arange(SA, SE, 2.5)) + [SE]
    prof = [(-0.46, 0.15), (-0.40, 0.19), (-0.03, 0.17), (0.0, 0.14), (0.0, -0.06), (-0.045, -0.075), (-0.045, -0.10),
            (-0.03, -0.12), (-0.03, -0.57), (-0.08, -0.62), (-0.40, -0.62), (-0.62, -0.32)]
    if k.grob:      # Unterkante waagerecht: Schräg gemittelt fängt sie bei tiefer Sonne Streiflicht und flimmert
        prof[8:10] = [(-0.03, -0.62)]
    for sg in (-1, 1):
        secs = [[V(s, sg * (width(s) + a), GS(s) + h) for a, h in prof] for s in st]
        # Fugen alle 5 m entstehen im Shader aus u; u = Station, damit sie mit den Pfosten fluchten
        k.sweep("gesims", secs, C_SIDE, closed=False, u=list(st), flip=sg, top=[GS(s) + 0.17 for s in st],
                kinds=[C_KAPPE] * 3 + [C_SIDE] * (len(prof) - 6) + [C_SOFFIT] * 2)
    # Dehnfugen: zwei Stahlprofile, dazwischen das Dichtband, bündig im Belag; im Gehweg ein Schleppblech. Am Ende des Spieldecks
    # stößt nur Belag an Belag
    for s0 in (c - FUGE / 2 for c in FUGEN):
        def riegel(mat, d0, d1, t0, t1, h0, h1, kind):
            P = lambda d, t, h: V(s0 + d, t(s0 + d), (G if mat != "riffel" else GS)(s0 + d) + h)
            m = [P(d0, t0, h0), P(d1, t0, h0), P(d1, t1, h1), P(d0, t1, h1)]
            k.sweep(mat, [[m[0], m[1], m[1] - V(0, 0, 0.12), m[0] - V(0, 0, 0.12)], [m[3], m[2], m[2] - V(0, 0, 0.12), m[3] - V(0, 0, 0.12)]], kind, caps=(True, True))
        riegel("dehnfuge", 0.0, 0.10, KL, KR, 0.0, 0.0, S_RAIL)
        riegel("dehnband", 0.10, 0.20, KL, KR, -0.012, -0.012, 0)
        riegel("dehnfuge", 0.20, FUGE, KL, KR, 0.0, 0.0, S_RAIL)
        for sg, K in ((-1, KL), (1, KR)):
            riegel("riffel", 0.0, FUGE, lambda s: K(s) + sg * 0.18, lambda s: sg * (width(s) - 0.42), G(s0) - GS(s0) + UP, UP, S_RAIL)


# ------------------------------------------------------------------------------------------------ Stahlüberbau
def trough():
    st = [s for s in np.arange(WLS, WLN, 4.0)] + [WLN + 0.4]
    st[0] = WLS - 0.4
    for sg in (-1, 1):
        def sec(s):
            y, d = GS(s), depth(s)
            return y, d
        inner, outer, bot = [], [], []
        for s in st:
            y, d = sec(s)
            f = (d - 0.32) / 2.4
            inner.append([V(s, sg * (3.45 - 0.62 * f), y - 0.32), V(s, sg * 3.45, y - d)])
            outer.append([V(s, sg * (6.55 + 1.05 * f), y - 0.32), V(s, sg * 6.55, y - d)])
            bot.append([V(s, sg * 3.40, y - d), V(s, sg * 3.40, y - d - 0.035), V(s, sg * 6.60, y - d - 0.035), V(s, sg * 6.60, y - d)])
        tp = [GS(s) - 0.32 for s in st]
        k.sweep("stahl", inner, S_WELD, closed=False, u=st, flip=-sg, top=tp)
        k.sweep("stahl", outer, S_WELD, closed=False, u=st, flip=sg, top=tp)
        k.sweep("stahl", bot, S_WELD, closed=False, u=st, flip=-sg)
        # Randlängsträger und Mittelrippe der Kragplatte
        edge = []
        for s in st:
            y, w = GS(s), width(s) - 0.72
            q = [(0.012, -0.24), (0.012, -0.61), (0.15, -0.61), (0.15, -0.64), (-0.15, -0.64), (-0.15, -0.61), (-0.012, -0.61), (-0.012, -0.24)]
            edge.append([V(s, sg * (w + a), y + h) for a, h in q])
        k.sweep("stahl", edge, S_WELD, closed=False, u=st, flip=sg, top=[GS(s) - 0.24 for s in st])
        mid = []
        for s in st:
            y = GS(s)
            c = 0.5 * (width(s) - 0.72 + (LANE[1] if abs(s) < 70 else 8.0)) + 0.15
            q = [(0.01, -0.27), (0.01, -0.80), (0.11, -0.80), (0.11, -0.825), (-0.11, -0.825), (-0.11, -0.80), (-0.01, -0.80), (-0.01, -0.27)]
            mid.append([V(s, sg * (c + a), y + h) for a, h in q])
        k.sweep("stahl", mid, S_WELD, closed=False, u=st, flip=sg, top=[GS(s) - 0.27 for s in st])


def cross_girder(s):
    """Querträger. Im Bogenfeld ragt er 0,55 m unter die Tröge (Foto unten_gross), im Vorland endet er bündig
    an der Trogunterkante (Foto DSC09119). Die Kragarme knicken 1,4 m neben dem Trog ab."""
    y, d, w = GS(s), depth(s), width(s) - 0.74
    main = abs(s) < 50
    u0 = d + (0.55 if main else 0.035)  # Unterkante im Mittelteil
    hk = u0 - 0.93                      # Unterkante am Knick
    ha = 0.60                           # Unterkante am Gesims
    z0 = 0.33
    P = lambda t, h: V(s, t, y - h)
    n = V(1, 0, 0)
    th = 0.024
    f = (d - 0.32) / 2.4
    web = lambda h: 3.45 - 0.62 * f * max(d - h, 0) / max(d - 0.32, 0.1)     # Innensteg des Trogs
    # Mittelteil: zwei Fenster zwischen geneigten Steifen, darunter das volle Blech
    a, f0, f1 = 0.05, 0.50, d - (0.10 if main else 0.40)
    st = lambda h: 1.91 - 0.48 * (h - z0) / (u0 - z0)                         # Steifen laufen nach unten zusammen
    for q in ([P(-web(z0), z0), P(web(z0), z0), P(web(f0), f0), P(-web(f0), f0)],
              [P(-web(f1), f1), P(web(f1), f1), P(3.45, d), P(3.45, u0), P(-3.45, u0), P(-3.45, d)],
              [P(-a, f0), P(a, f0), P(a, f1), P(-a, f1)], [P(-web(f0), f0), P(-st(f0), f0), P(-st(f1), f1), P(-web(f1), f1)],
              [P(web(f0), f0), P(st(f0), f0), P(st(f1), f1), P(web(f1), f1)]):
        k.plate("stahl", q, n, th, S_WELD, edges=False, top=y - z0)
    fl = 0.20
    for sg in (-1, 1):
        k.beam("stahl", P(sg * st(z0), z0), P(sg * st(u0), u0), 0.012, 2 * fl - 0.06, side=V(0, 1, 0))
    k.box("stahl", P(0, (f0 + u0) / 2), V(0, 0, (u0 - f0) / 2), V(fl - 0.03, 0, 0), V(0, 0.010, 0), S_WELD)
    for h in (f0, f1):
        k.box("stahl", P(0, h), V(0, st(h), 0), V(0.11, 0, 0), V(0, 0, 0.010), S_WELD)
    sec = lambda t, h, z=0.03: [P(t, h) + V(e, 0, -q) for e, q in ((-fl, 0), (fl, 0), (fl, z), (-fl, z))]
    for sg in (-1, 1):
        # Kragarm mit Knick, Steife am Knick und am Trogrand
        k.plate("stahl", [P(sg * 6.55, d), P(sg * (6.55 + 1.05 * f), z0), P(sg * w, 0.26), P(sg * w, ha), P(sg * 7.98, hk), P(sg * 6.57, u0)],
                n, th, S_WELD, edges=False, top=y - z0)
        k.box("stahl", P(sg * 7.98, (hk + z0) / 2), V(0, 0, (hk - z0) / 2), V(fl - 0.04, 0, 0), V(0, 0.010, 0), S_WELD)
        k.sweep("stahl", [sec(sg * w, ha), sec(sg * 7.98, hk), sec(sg * 6.57, u0)], S_WELD, caps=(True, True))
        if main:
            # Blech unter dem Trog mit den kurzen Trapezsteifen neben den Trogstegen
            k.plate("stahl", [P(sg * 3.45, d), P(sg * 6.57, d), P(sg * 6.57, u0), P(sg * 3.45, u0)], n, th, S_WELD, edges=False)
            for t, dt in ((3.46, 0.0), (3.76, 0.10), (6.12, -0.10), (6.55, 0.0)):
                for e in (-1, 1):
                    k.plate("stahl", [P(sg * (t + dt), d + 0.035), P(sg * t, u0), P(sg * t, u0) + V(e * 0.19, 0, 0),
                                      P(sg * t, u0 - 0.10) + V(e * 0.19, 0, 0), P(sg * (t + dt), d + 0.035) + V(e * 0.07, 0, 0)],
                            V(0, 1, 0), 0.016)
        # Entwässerungsstutzen im Bodenblech
        for t in (4.1, 5.0, 5.9):
            k.tube("edelstahl", [P(sg * t, d + 0.03) + V(0.95, 0, 0), P(sg * t, d + 0.075) + V(0.95, 0, 0)], 0.045, 8)
    t1 = 6.57 if main else 3.42
    k.sweep("stahl", [sec(-t1, u0), sec(t1, u0)], S_WELD, caps=(True, True))


def gratings():
    """Gitterroste zwischen den Hängern: der Streifen neben dem Bogen ist offen"""
    for sg in (-1, 1):
        st = [-48.6] + list(range(-45, 46, 5)) + [48.6]
        for a, b in zip(st[:-1], st[1:]):
            ya, yb = G(a) + UP - 0.02, G(b) + UP - 0.02
            t0, t1 = sg * LANE[0], sg * LANE[1]
            k.quad("rost", V(a, t0, ya), V(b, t0, yb), V(b, t1, yb), V(a, t1, ya), V(0, 0, 1), [(a, 0), (b, 0), (b, 1.86), (a, 1.86)])
            k.quad("rost", V(a, t0, ya - 0.04), V(b, t0, yb - 0.04), V(b, t1, yb - 0.04), V(a, t1, ya - 0.04), V(0, 0, -1),
                   [(a, 0), (b, 0), (b, 1.86), (a, 1.86)])
        for s in (-48.6, 48.6):
            k.box("stahl", V(s, sg * (LANE[0] + LANE[1]) / 2, G(s) + UP - 0.16), V(0, 0.93, 0), V(0.02, 0, 0), V(0, 0, 0.15))


# ------------------------------------------------------------------------------------------------ Bogen und Hänger
def arches():
    st = list(np.linspace(-AXF, AXF, 87))
    u = [0.0]
    for a, b in zip(st[:-1], st[1:]):
        u.append(u[-1] + math.hypot(b - a, arch_top(b) - arch_top(a)))
    u = [x - u[-1] / 2 for x in u]
    for sg in (-1, 1):
        secs, top = [], []
        for s in st:
            p, tc, n = arch_c(s)
            w, h = arch_w(s), arch_h(s)
            secs.append(trapez(V(p[0], sg * tc, p[2]), V(0, 1, 0), n, w + FL * h, w - FL * h, h, 0.045, 0.045))
            top.append(p[2] + h / 2)
        k.sweep("stahl_hell", secs, S_WELD, u=u, top=top, caps=(True, True))
        # Fußplatte und Kalottenlager
        for e in (-1, 1):
            p, tc, n = arch_c(e * AXF)
            d = arch_tan(e * AXF) * e
            c = V(p[0], sg * tc, p[2])
            sd = V(0, 1, 0)
            w, h = arch_w(AXF), arch_h(AXF)
            k.sweep("stahl_hell", [trapez(c + d * x, sd, n, w + FL * h + 0.14, w - FL * h + 0.14, h + 0.14, 0.0, 0.05) for x in (0.0, 0.10)], S_WELD, caps=(True, True))
            k.box("edelstahl", c + d * 0.17, d * 0.07, sd * 0.62, n * 0.62, S_RAIL)
            k.box("edelstahl", c + d * 0.27, d * 0.03, sd * 0.78, n * 0.78, S_RAIL)
            BEAR.append((sg, e, c + d * 0.30, d, n))


BEAR = []


def hangers():
    """Acht Hänger je Bogen, quer gestellte Bleche in A-Form: oben 1,3 m voll, dann zwei Stäbe, unten zu einer geschlossenen Fußplatte
    verbreitert (Bogen_pano: Schlitz beginnt 1,27 bis 1,35 m unter dem Bogen, Fuß mindestens 1,23 m breit, Kopf mindestens 0,43 m)"""
    nx, th = V(1, 0, 0), 0.10
    for s in (-35, -25, -15, -5, 5, 15, 25, 35):
        for sg in (-1, 1):
            p, tc, n = arch_c(s)
            yt = arch_top(s) - arch_h(s) / n[2] + 0.10          # 10 cm im Bogenkasten
            yw = GS(s) + UP                                     # Oberkante Gehweg
            H = yt - yw
            c0, c1 = sg * (tc + 0.02), sg * 8.80
            w = lambda y: 0.27 + 0.37 * (yt - y) / H             # halbe Breite außen
            q = lambda x, y: V(s, c0 + (c1 - c0) * (yt - y) / H + x, y)
            leg = 0.18
            ya = yt - min(1.32, 0.28 * H)                       # Scheitel des Schlitzes
            r = w(ya) - leg
            r = w(ya - r) - leg
            yc, yf, yg, yb = ya - r, yw + 1.10, yw + 0.36, yw - 0.45
            k.plate("stahl", [q(-w(yt), yt), q(w(yt), yt), q(w(ya), ya), q(-w(ya), ya)], nx, th, immer=True)
            k.plate("stahl", [q(-w(yg), yg), q(w(yg), yg), q(w(yb), yb), q(-w(yb), yb)], nx, th, immer=True)
            for e in (-1, 1):
                if k.grob:
                    k.plate("stahl", [q(0, ya), q(e * w(ya), ya), q(e * w(yg), yg), q(e * 0.17, yg), q(e * (w(yf) - leg), yf), q(e * r, yc)], nx, th, immer=True)
                    continue
                bogen = [q(e * r * math.cos(f), yc + r * math.sin(f)) for f in np.linspace(0, math.pi / 2, 7)]
                k.plate("stahl", [q(e * w(ya), ya), q(e * w(yc), yc)] + bogen, nx, th)
                k.plate("stahl", [q(e * w(yc), yc), q(e * w(yf), yf), q(e * (w(yf) - leg), yf), q(e * r, yc)], nx, th)
                # Stab läuft unten breiter werdend in die Fußplatte, die Ecke ist ausgerundet
                i0, i1 = w(yf) - leg, 0.20
                innen = [(i1 - 0.07, yg), (i1 - 0.02, yg + 0.02), (i1, yg + 0.07), (i1 + (i0 - i1) * 0.45, yg + 0.36), (i0, yf)]
                k.plate("stahl", [q(e * w(yf), yf), q(e * w(yg), yg), q(0, yg)] + [q(e * x, y) for x, y in innen], nx, th)
            # Verguss um den Fuß im Gehweg, Schweißflansch am Bogen
            k.box("gummi", V(s, c1, yw + 0.004), V(0.075, 0, 0), V(0, w(yw) + 0.03, 0), V(0, 0, 0.006))
            k.box("stahl", V(s, c0, yt - 0.115), V(0.10, 0, 0), V(0, 0.31, 0), V(0, 0, 0.018))
            HAENGER.append((s, sg, yt, yb, yw))


HAENGER = []


def gantries():
    """zwei Signalbrücken mit Fahrstreifensignalen (s = -33,3 und +33,3, 14,55 m Spielhöhe, aus drei Fotos)"""
    for s in (-33.3, 33.3):
        y = 14.55 - drop(s)
        p, tc, _ = arch_c(s)
        t = tc - arch_w(s) / 2 + 0.12
        k.tube("signalmast", [V(s, -t, y - 0.45), V(s, -t + 0.35, y - 0.1), V(s, -t + 0.75, y), V(s, t - 0.75, y), V(s, t - 0.35, y - 0.1), V(s, t, y - 0.45)], 0.085, 10)
        # je Richtung zwei Fahrstreifensignale, dazwischen die Geschwindigkeitsanzeige; Blick nur zum eigenen Verkehr
        for tt, name in ((-4.86, "pfeil_gruen"), (-3.24, "tempo_50"), (-1.62, "pfeil_gruen"), (1.62, "pfeil_gruen"), (3.24, "tempo_50"), (4.86, "pfeil_gruen")):
            q = 1 if tt < 0 else -1                # nach Süden fährt man auf der Westseite, das Signal zeigt nach Norden
            c = V(s + q * 0.20, tt, y - 0.02)
            k.box("signal", c, V(0.10, 0, 0), V(0, 0.50, 0), V(0, 0, 0.50), caps=(True, True))
            for h in (-0.3, 0.3):
                k.box("signalmast", V(s + q * 0.05, tt + h, y), V(0.10, 0, 0), V(0, 0.03, 0), V(0, 0, 0.12), S_RAIL)
            z = V(s + q * 0.305, tt, y - 0.02)
            w = -q                                 # Schrift von vorn lesbar
            k.quad(name, z + V(0, w * 0.44, -0.44), z + V(0, -w * 0.44, -0.44), z + V(0, -w * 0.44, 0.44), z + V(0, w * 0.44, 0.44), V(q, 0, 0),
                   [(0, 1), (1, 1), (1, 0), (0, 0)])
            for h in (-0.5, 0.5):
                k.box("signal", z + V(q * 0.08, h, 0), V(0.09, 0, 0), V(0, 0.006, 0), V(0, 0, 0.5))
            k.box("signal", z + V(q * 0.12, 0, 0.5), V(0.13, 0, 0), V(0, 0.5, 0), V(0, 0, 0.006))


# ------------------------------------------------------------------------------------------------ Pfeiler am Ufer
YG = -4.60                              # Pflasterfläche an den Bogenfüßen (Gelände im Spiel)


def frames():
    for e in (-1, 1):
        s = e * 55.0
        y, d = GS(s), depth(s)
        # Rahmenquerträger unter den Trögen
        p, tc, _ = arch_c(s)
        c = V(s, 0, y - d - 0.42)
        k.beam("stahl", c + V(0, -8.3, 0), c + V(0, 8.3, 0), 1.25, 1.05, side=V(1, 0, 0), lip=0.04)
        # unterer Riegel und zwei Diagonalen
        sl = 67.6
        p, tl, _ = arch_c(e * sl)
        yl = p[2] + 0.25
        a = tl - arch_w(sl) / 2 + 0.20
        k.beam("stahl", V(e * sl, -a, yl), V(e * sl, a, yl), 0.95, 0.95, side=V(1, 0, 0), lip=0.04)
        for sg in (-1, 1):
            k.beam("stahl", V(e * 55.6, sg * 0.75, y - d - 0.75), V(e * (sl - 0.6), sg * (a + 0.1), yl + 0.35), 0.62, 0.62, side=V(1, 0, 0), lip=0.03)


def land_struts():
    """Landstreben vom Bogenfuß zum Trog, Trapezkasten wie der Bogen (Achse und Höhe aus fünf Fotos)"""
    for e in (-1, 1):
        for sg in (-1, 1):
            s1 = 90.5
            y1 = GS(e * s1) - depth(e * s1)
            p0 = V(e * 75.9, sg * VT, -2.70)
            p1 = V(e * (s1 + 1.0), sg * VT, y1 + 0.55)
            d = unit(p0 - p1)
            n = unit(np.cross(d, V(0, 1, 0)))
            n = n if n[2] > 0 else -n
            secs = []
            for i in range(4):
                f = i / 3
                w, h = 1.95 + 1.10 * f, 1.36 + 0.10 * f
                secs.append(trapez(p0 + (p1 - p0) * f, V(0, 1, 0), n, w + 0.22, w - 0.22, h, 0.045, 0.04))
            k.sweep("stahl", secs, S_WELD, caps=(True, False), top=None, base=YG)
            k.sweep("stahl", [trapez(p0 + d * x, V(0, 1, 0), n, 2.29, 1.85, 1.50, 0.0, 0.05) for x in (0.0, 0.10)], S_WELD, caps=(True, True))
            k.box("edelstahl", p0 + d * 0.16, d * 0.06, V(0, 0.50, 0), n * 0.50, S_RAIL)
            k.box("edelstahl", p0 + d * 0.25, d * 0.03, V(0, 0.64, 0), n * 0.64, S_RAIL)
            STRUT.append((e, sg, p0 + d * 0.28, d, n))


STRUT = []
STIEL = [0]                                                # laufende Nummer der Stiele für die Bemalung


def block(c, d, n, w, h, t0, t1, foot, schmal=False):
    """Betonsockel: Lagerfläche senkrecht zur Stützenachse, von dort Schrägen bis zum Pflaster.
    c Mitte der Lagerfläche, d Richtung in den Sockel, w/h halbe Lagerfläche (quer, längs), foot = (s0, s1) Aufstandsfläche längs.
    schmal: Stirnfläche unten so breit wie oben"""
    top = [c - V(0, w, 0) - n * h, c + V(0, w, 0) - n * h, c + V(0, w, 0) + n * h, c - V(0, w, 0) + n * h]
    s_top = [p[0] for p in top]
    y0 = YG - 0.4
    lo = (top[0][0] < top[2][0])
    f0, f1 = foot
    b = f1 if lo else f0
    vorn = lambda t: top[0] - n * (top[0][2] - y0) / n[2] + V(0, t - top[0][1], 0)       # Lagerfläche in ihrer Ebene verlängert
    bot = [vorn(c[1] - w if schmal else t0), vorn(c[1] + w if schmal else t1), V(b, t1, y0), V(b, t0, y0)]
    k.poly("beton_sockel", top, -d if (-d)[2] > 0 else d, V(0, 1, 0), n, kind=C_PIER, base=YG)
    for i in range(4):
        j = (i + 1) % 4
        q = [top[i], top[j], bot[j], bot[i]]
        nn = unit(np.cross(q[2] - q[0], q[3] - q[1]))
        m = sum(q) / 4 - (sum(top) + sum(bot)) / 8
        nn = nn if nn @ m > 0 else -nn
        ax = unit(np.cross(nn, V(0, 0, 1)))
        ay = np.cross(ax, nn)
        ay = ay if ay[2] > 0 else -ay
        k.poly("beton_sockel", q, nn, ax, ay, kind=C_SIDE, base=YG, top=max(p[2] for p in top) + 0.3)


# Bemalung der Sockel: auf den dreieckigen Wangen, nach dem Foto des Bogenfußes ein grüner Zug und ein blasses Silberstück an
# einem Fuß, an zwei weiteren ein Kürzel oder eine überrollte Stelle, der vierte sauber. (Seite, Ufer) -> (Fläche, Motive)
PAINT_WANGE = {(1, 1): ((0, (("KG", 0, .05, 1.2, 4),)), (1, (("S9", 0, -.10, .30, 0),))), (-1, 1): ((1, (("P4", .05, -.10, .80, 0), ("K6", 0, -.05, .9, 3))),),
               (1, -1): ((0, (("K2", .1, 0, 1.0, -5),)),)}


def feet():
    for sg, e, c, d, n in BEAR:
        # Block unter dem Bogenbein
        t = c[1]
        block(c, d, n, 1.75, 1.55, t - 2.0 - (0.1 if sg < 0 else 0), t + 2.0 + (0.1 if sg > 0 else 0),
              tuple(sorted((e * 69.9, e * 76.8))))
        # dreieckige Wange nach außen
        o = sg
        a, b = V(e * 69.9, t + o * 2.0, YG - 0.4), V(e * 77.0, t + o * 2.0, YG - 0.4)
        ap = V(e * 74.0, t + o * 1.9, -1.90)
        tip = V(e * 73.9, t + o * 5.0, YG - 0.4)
        for z, tri in enumerate(((a, tip, ap), (tip, b, ap))):
            nn = unit(np.cross(tri[1] - tri[0], tri[2] - tri[0]))
            nn = nn if nn[2] > 0 else -nn
            ax = unit(np.cross(nn, V(0, 0, 1)))
            k.poly("beton_sockel", tri, nn, ax, np.cross(ax, nn) * (1 if np.cross(ax, nn)[2] > 0 else -1), kind=C_SIDE, base=YG)
            for wo, L in PAINT_WANGE.get((sg, e), ()):
                if wo == z:
                    punkt, feld = bm.eben(tri, nn)
                    v = (YG + 0.08 - sum(tri)[2] / 3) / math.hypot(nn[0], nn[1])      # Pflasterlinie auf der schrägen Fläche
                    bm.setzen(k, punkt, bm.ueber(feld, v), L, ort="Wange %d %d %d" % (sg, e, z))
    for e, sg, c, d, n in STRUT:
        block(c, d, n, 1.60, 1.15, sg * 5.0 - 2.1, sg * 5.0 + 2.1, tuple(sorted((e * 71.0, e * 79.8))), schmal=True)
    # gefaltete Rippe zwischen den Sockeln, in der Mitte am tiefsten
    for e in (-1, 1):
        for sg in (-1, 1):
            hi = V(e * 75.6, sg * 3.42, -2.35)
            lo = V(e * 75.6, 0, -3.75)
            r0, r1 = V(e * 71.2, sg * 3.42, YG - 0.4), V(e * 71.0, 0, YG - 0.4)
            # landseitig steht die Rippe so steil wie die Lagerblöcke und in einer Flucht mit ihnen (Fuss_pano)
            l0, l1 = V(e * 76.95, sg * 3.42, YG - 0.4), V(e * 77.3, 0, YG - 0.4)
            hub_r, hub_l = V(e * 73.0, sg * 1.7, -3.5), V(e * 76.45, sg * 1.7, -3.5)
            for h, a, b in ((hub_r, r0, r1), (hub_l, l0, l1)):
                for tri in ((hi, lo, h), (lo, b, h), (b, a, h), (a, hi, h)):
                    nn = unit(np.cross(tri[1] - tri[0], tri[2] - tri[0]))
                    nn = nn if nn[2] > 0 else -nn
                    ax = unit(np.cross(nn, V(0, 0, 1)) + V(0, 1e-6, 0))
                    ay = np.cross(nn, ax)
                    k.poly("beton_sockel", tri, nn, ax, ay if ay[2] > 0 else -ay, kind=C_SIDE, base=YG)
                if not k.grob:                               # dunkle Fuge zwischen Rippe und Lagerblock
                    nn = unit(np.cross(hi - a, h - a))
                    nn = nn if nn[2] > 0 else -nn
                    q = [p + nn * 0.004 for p in (a, hi, hi + (h - hi) * 0.024, a + (h - a) * 0.024)]
                    k.quad("gummi", *q, nn)


def terrace():
    """gepflasterte Uferterrasse vor den Bogenfüßen, geböscht zum Wasser"""
    for e in (-1, 1):
        s0, s1, s2 = e * 57.6, e * 62.8, e * 87.0
        yt, yb = YG + 0.10, -8.3
        w0, w1, w2 = 20.4, 18.0, 16.4
        nt = 8
        for i in range(nt):
            a, b = -1 + 2 * i / nt, -1 + 2 * (i + 1) / nt
            q = [V(s0, w0 * a, yb), V(s0, w0 * b, yb), V(s1, w1 * b, yt), V(s1, w1 * a, yt)]
            nn = unit(np.cross(q[2] - q[0], q[3] - q[1]))
            nn = nn if nn[2] > 0 else -nn
            k.quad("pflaster", *q, nn, [(w0 * a, 0), (w0 * b, 0), (w1 * b, 7.4), (w1 * a, 7.4)])
            q = [V(s1, w1 * a, yt), V(s1, w1 * b, yt), V(s2, w2 * b, YG + 0.06), V(s2, w2 * a, YG + 0.06)]
            k.quad("pflaster", *q, V(0, 0, 1), [(w1 * a, 0), (w1 * b, 0), (w2 * b, 24), (w2 * a, 24)])
            # Abschluss zur Wiese
            q = [V(s2, w2 * a, YG + 0.06), V(s2, w2 * b, YG + 0.06), V(s2 + e * 2.2, w2 * b, YG - 1.3), V(s2 + e * 2.2, w2 * a, YG - 1.3)]
            k.quad("pflaster", *q, unit(V(e * 1.36, 0, 2.2)), [(w2 * a, 24), (w2 * b, 24), (w2 * b, 26.6), (w2 * a, 26.6)])
        for sg in (-1, 1):
            q = [V(s1, sg * w1, yt), V(s2, sg * w2, YG + 0.06), V(s2, sg * (w2 + 2.4), YG - 1.6), V(s0, sg * w0, yb)]
            nn = unit(np.cross(q[2] - q[0], q[3] - q[1]))
            nn = nn if nn[2] > 0 else -nn
            k.quad("pflaster", *q, nn, [(100, 0), (124, 0), (124, 2.9), (95, 6.4)])        # u ab 100: liegt nicht unter dem Deck
            # Ecke zwischen Böschung und Abschluss
            q = [V(s2, sg * w2, YG + 0.06), V(s2 + e * 2.2, sg * w2, YG - 1.3), V(s2, sg * (w2 + 2.4), YG - 1.6)]
            nn = unit(np.cross(q[1] - q[0], q[2] - q[0]))
            k.tri("pflaster", q, nn if nn[2] > 0 else -nn, [(100, 0), (102.6, 0), (100, 2.9)])
    # Das Höhenraster hat landseitig des südlichen Bogenfußes eine bis 8 m tiefe Grube (Messfehler unter dem Deck):
    # Kiesfläche auf der Höhe des Geländes ringsum, die Ränder tauchen ein
    for q in ground_patch():
        k.quad("schotter", *q, up_n(q), [(p[0], p[1]) for p in q])


def up_n(q):
    n = unit(np.cross(q[2] - q[0], q[3] - q[1]))
    return n if n[2] > 0 else -n


def ground_patch():
    """Vierecke der Fläche über der Grube bei s -103 bis -86"""
    S = [-107.0, -105.0, -101.0, -98.0, -95.0, -92.0, -89.4, -87.0]
    H = [-4.95, -4.60, -4.68, -4.85, -5.0, -5.12, -5.26, -5.34]
    T = [-15.0, -13.2, -9.0, -4.5, 0.0, 4.5, 9.0, 13.2, 15.0]
    f = lambda i, j: V(S[i], T[j], H[i] - (0.45 if j in (0, len(T) - 1) else 0.0) + 0.03 * math.sin(S[i] * 1.7 + T[j] * 0.9))
    return [[f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)] for i in range(len(S) - 1) for j in range(len(T) - 1)]


# ------------------------------------------------------------------------------------------------ Treppen
def stairs():
    """vier Treppen: Stahllauf parallel über dem Bogenbein, unten Betonlauf zwischen Wangen"""
    for e in (-1, 1):
        sa, sb = STEP[e]                           # Podest beginnt am Bogenrücken, Antritt dort, wo der Lauf 1,1 m darüber liegt
        s0 = e * sb
        y0 = G(s0) + UP
        sm = 71.0                                  # Wechsel Stahl auf Beton
        slope = (y0 - arch_top(sm) - 1.10) / (sm - sb)
        rise = 0.17
        ys = lambda s: y0 - (abs(s) - sb) * slope
        for sg in (-1, 1):
            tc = lambda s: sg * (TA + 0.02)
            w = 0.90
            # Podest oben
            k.box("stahl", V(e * (sa + sb) / 2, tc(sb), y0 - 0.02), V((sb - sa) / 2, 0, 0), V(0, w, 0), V(0, 0, 0.02), S_RAIL)
            # Wangenträger als Kasten
            a, b = V(s0, tc(sb), ys(sb) - 0.48), V(e * sm, tc(sm), ys(sm) - 0.48)
            k.beam("stahl_hell", a, b, 2 * w - 0.06, 0.50, side=V(0, 1, 0), lip=0.03, n=3, caps=(True, True))
            for q in (-1, 1):
                k.beam("stahl_hell", a + V(0, q * w, 0.12), b + V(0, q * w, 0.12), 0.04, 0.74, side=V(0, 1, 0), n=1, caps=(True, True))
            # kurze Böcke zwischen Bogenrücken und Treppenlauf
            for s in (57.0, 61.0, 65.5, 70.0):
                lo, hi = arch_top(s) - 0.02, ys(s) - 0.74
                for q in (-0.62, 0.62):
                    k.box("stahl", V(e * s, tc(s) + q, (lo + hi) / 2), V(0, 0, (hi - lo) / 2 + 0.03), V(0.10, 0, 0), V(0, 0.012, 0), S_WELD)
            # Stufen Stahl
            run = rise / slope
            n = int((sm - sb) / run)
            if k.grob:                                     # aus der Ferne eine geschlossene Rampe
                a, b = sb, sb + n * run
                k.quad("riffel", V(e * a, tc(a) - w, y0 - rise), V(e * a, tc(a) + w, y0 - rise), V(e * b, tc(b) + w, y0 - n * rise), V(e * b, tc(b) - w, y0 - n * rise), unit(V(e * rise, 0, run)))
            for i in range(0 if k.grob else n):
                s = sb + (i + 0.5) * run
                k.box("riffel", V(e * s, tc(s), y0 - (i + 1) * rise), V(run / 2 + 0.02, 0, 0), V(0, w - 0.02, 0), V(0, 0, 0.018), S_RAIL)
            # Betonlauf
            yb = ys(sm)
            m = int(math.ceil((yb - (YG + 0.06)) / rise))
            t = tc(sm)
            for i in range(m):
                s = sm + i * run
                yy = yb - i * rise
                k.quad("beton_hell", V(e * s, t - w, yy), V(e * s, t + w, yy), V(e * (s + run), t + w, yy), V(e * (s + run), t - w, yy), V(0, 0, 1), kind=C_KAPPE)
                k.quad("beton_hell", V(e * (s + run), t - w, yy), V(e * (s + run), t + w, yy), V(e * (s + run), t + w, yy - rise), V(e * (s + run), t - w, yy - rise),
                       V(e, 0, 0), kind=C_SIDE, base=YG)
            se = sm + m * run
            for q in (-1, 1):
                # die Wange liegt hinter dem Bogenlager auf dem Sockel, nicht im Bein
                pts = [V(e * 73.4, 0, YG - 0.4), V(e * (se + 0.9), 0, YG - 0.4), V(e * (se + 0.5), 0, YG + 0.22), V(e * (sm - 0.1), 0, yb + 0.55),
                       V(e * (sm - 0.1), 0, yb - 0.62), V(e * 72.5, 0, yb - 1.45)]
                k.plate("beton_hell", [p + V(0, t + q * (w + 0.14), 0) for p in pts], V(0, 1, 0), 0.28, kind=C_SIDE, base=YG)
            # Handläufe beidseits, innen Füllstäbe wie das Brückengeländer
            for q in (-1, 1):
                pp = [V(e * s, tc(min(s, sm)) + q * (w - 0.03), ys(s)) for s in (sb, 59, 65, sm)]
                low = [V(e * se, t + q * (w - 0.03), YG + 0.1), V(e * (se + 0.35), t + q * (w - 0.03), YG + 0.06)]
                k.tube("edelstahl", [p + V(0, 0, 1.0) for p in pp] + [low[0] + V(0, 0, 1.0), low[1] + V(0, 0, 0.95), low[1]], 0.024, 8)
                for h in (0.18, 0.36, 0.54, 0.72):
                    k.tube("edelstahl", [p + V(0, 0, h + 0.05) for p in pp], 0.008, 5, caps=(False, False))
                for s in np.arange(sb + 0.2, sm, 1.6):
                    b0 = V(e * s, tc(s) + q * (w - 0.03), ys(s) - 0.05)
                    k.box("edelstahl", b0 + V(0, 0, 0.52), V(0, 0, 0.52), V(0.025, 0, 0), V(0, 0.006, 0), S_RAIL)
                for s in (sm + 0.6, (sm + se) / 2, se - 0.2):
                    b0 = V(e * s, t + q * (w - 0.03), ys(s))
                    k.tube("edelstahl", [b0 + V(0, 0, -0.1), b0 + V(0, 0, 1.0)], 0.02, 8)
        # Geländer um die Öffnung im Gehweg: Längsseiten außen und Landseite
        for sg in (-1, 1):
            yb = lambda s: G(e * s) + UP
            for t, ss in ((LANE[1] + 0.05, (54.9, STAIR[1])), (LANE[0] - 0.05, (52.2, STAIR[1]))):
                posts = list(np.linspace(ss[0], ss[1], 6))
                k.tube("edelstahl", [V(e * s, sg * t, yb(s) + 1.2) for s in posts], 0.026, 8)
                for h in np.linspace(0.14, 1.05, 8):
                    k.tube("edelstahl", [V(e * s, sg * t, yb(s) + h) for s in (ss[0], ss[1])], 0.007, 5, caps=(False, False))
                for s in posts:
                    k.box("edelstahl", V(e * s, sg * t, yb(s) + 0.6), V(0, 0, 0.6), V(0.03, 0, 0), V(0, 0.007, 0), S_RAIL)
            s = STAIR[1]
            a, b = V(e * s, sg * (LANE[0] - 0.05), yb(s)), V(e * s, sg * (LANE[1] + 0.05), yb(s))
            k.tube("edelstahl", [a + V(0, 0, 1.2), b + V(0, 0, 1.2)], 0.026, 8)
            for h in np.linspace(0.14, 1.05, 8):
                k.tube("edelstahl", [a + V(0, 0, h), b + V(0, 0, h)], 0.007, 5, caps=(False, False))
            # taktiles Feld am Antritt
            k.box("noppen", V(e * 54.2, sg * (LANE[1] + 0.75), yb(54.2) + 0.004), V(1.6, 0, 0), V(0, 0.62, 0), V(0, 0, 0.006), C_KAPPE)


# ------------------------------------------------------------------------------------------------ V-Stützen
TERR = Line([(-325, -0.1), (-321.5, 0.35), (-316, 0.95), (-277.8, 0.35), (-221, -1.80), (-153.8, -2.50), (145.5, -4.36), (206, -3.31), (255.5, -2.88)])


def v_support(c, half, hw, w, wf):
    """V-Stütze: Hohlkästen, quer zur Brücke vom Fuß zum Kopf breiter werdend, waagerechtes Blech in der Gabel,
    Stahlklotz auf dem Betonsockel (Maße aus dem Abendfoto vom Neustädter Ufer)"""
    yg = TERR(c)
    yb = yg + 0.85
    bl = 0.45 + hw * 0.16                  # halbe Fußlänge
    fl, yk = bl - 0.48, yb + 0.25 + hw * 0.18     # halbe Länge und Höhe des Gabelblechs
    top = GS(c) - depth(c)
    ww = lambda y: wf + (w - wf) * (y - yb) / (top - yb)
    for sg in (-1, 1):
        t = sg * VT

        def q(e):
            """Außen- und Innenkante des Stiels am Kopf auf Höhe der Trogunterkante, 0,4 m in den Trog verlängert"""
            sh = c + e * half
            y = GS(sh) - depth(sh)
            bo, nn = V(c + e * bl, 0, yb), V(c + e * fl, 0, yk)
            po, pi = V(sh + e * hw / 2, 0, y), V(sh - e * hw / 2, 0, y)
            return bo, nn, po + unit(po - bo) * 0.4, pi + unit(pi - nn) * 0.4
        L, Rr = q(-1), q(1)
        out = [p + V(0, t, 0) for p in (L[0], Rr[0], Rr[2], Rr[3], Rr[1], L[1], L[3], L[2])]
        # Stegbleche 5 cm hinter den Gurten, nach oben auseinanderlaufend
        for e in (-1, 1):
            nn = unit(V(0, e, -(w - wf) / 2 / (top - yb)))
            for tri in kit._ears(out, V(0, 1, 0)):
                k.poly("stahl", [p + V(0, e * (ww(p[2]) / 2 - 0.05), 0) for p in tri], nn, V(0, 0, 1), V(1, 0, 0), kind=S_WELD, width=2.0, top=top, base=yg)

        def strip(a, b, nn):
            """Gurtblech zwischen zwei Punkten der Stegkontur"""
            a, b = a + V(0, t, 0) - nn * 0.02, b + V(0, t, 0) - nn * 0.02
            wa, wb = V(0, ww(a[2]) / 2, 0), V(0, ww(b[2]) / 2, 0)
            k.plate("stahl", [a - wa, a + wa, b + wb, b - wb], nn, 0.04, S_WELD, top=top, base=yg)
        for e, Q in ((-1, L), (1, Rr)):
            bo, ni, po, pi = Q
            do, di = unit(po - bo), unit(pi - ni)
            no = unit(np.cross(do, V(0, 1, 0)))
            no = no if no[0] * e > 0 else -no
            nq = unit(np.cross(di, V(0, 1, 0)))
            nq = nq if nq[0] * e < 0 else -nq
            strip(bo, po, no)
            strip(ni, pi, nq)
            # Bemalung am Stielfuß: einzelne Kürzel an wenigen Stielen
            tag = STIEL[0]
            STIEL[0] += 1
            T = V(0, t, 0)
            for zahl, p, d, nn in ((5, bo, do, no), (7, ni, di, nq)):
                if tag % zahl == 2:
                    a, b = p + T + d * 0.05, p + T + d * 2.4
                    wa, wb = V(0, ww(a[2]) / 2 - 0.03, 0), V(0, ww(b[2]) / 2 - 0.03, 0)
                    punkt, feld = bm.eben([a - wa, a + wa, b + wb, b - wb], nn)
                    bm.setzen(k, punkt, feld, ((("K1", "P4", "K5", "K9", "K8", "K2", "K6")[(tag // zahl * (zahl - 4) + zahl) % 7], 0, .1, .8, tag % 11 - 5),), ort="Stiel")
        strip(L[1], Rr[1], V(0, 0, 1))
        # Stahlklotz, Vergussfuge, Kegelstumpf aus Beton
        k.box("stahl_hell", V(c, t, yb - 0.125), V(bl + 0.02, 0, 0), V(0, wf / 2 + 0.02, 0), V(0, 0, 0.125))
        k.box("beton", V(c, t, yb - 0.27), V(bl + 0.10, 0, 0), V(0, wf / 2 + 0.10, 0), V(0, 0, 0.03))
        a, b = bl + 0.34, wf / 2 + 0.34
        A, B = a + 1.45, b + 1.30
        s0 = [V(c + x * A, t + z * B, yg - 0.75) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s1 = [V(c + x * a, t + z * b, yb - 0.33) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s2 = [p + V(0, 0, 0.04) for p in s1]
        for lo, hi in ((s0, s1), (s1, s2)):
            for i in range(4):
                j = (i + 1) % 4
                u = np.linalg.norm(lo[j] - lo[i])
                k.quad("beton_sockel", lo[i], lo[j], hi[j], hi[i], _out([lo[i], lo[j], hi[j], hi[i]], V(c, t, yg)),
                       [(0, 0), (u, 0), (u * 0.8, 1.2), (u * 0.2, 1.2)], kind=C_SIDE, base=yg, top=yb)
        k.quad("beton_sockel", s2[0], s2[1], s2[2], s2[3], V(0, 0, 1), kind=C_KAPPE)


def _out(q, c):
    n = unit(np.cross(q[2] - q[0], q[3] - q[1]))
    m = sum(q) / 4 - c
    m[2] = max(m[2], 0) * 0.2
    return n if n @ m > 0 else -n


# ------------------------------------------------------------------------------------------------ Widerlager
def abutments():
    for s0, s1, yt in ((WLS, SA, -1.6), (WLN, SE, -3.4)):
        e = 1 if s1 < s0 else -1               # Blickrichtung der Stirnwand
        y0 = lambda s: GS(s) - 0.40
        # Stirnwand
        w = width(s0) - 0.25
        n = 6
        for i in range(n):
            a, b = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n
            k.quad("beton", V(s0, a, yt), V(s0, b, yt), V(s0, b, y0(s0)), V(s0, a, y0(s0)), V(e, 0, 0),
                   [(a, 0), (b, 0), (b, y0(s0) - yt), (a, y0(s0) - yt)], kind=C_SIDE, base=yt + 0.4, top=y0(s0) + 0.6)
        # Flügelwände
        for sg in (-1, 1):
            st = np.linspace(s0, s1, 6)
            for a, b in zip(st[:-1], st[1:]):
                wa, wb = sg * (width(a) - 0.25), sg * (width(b) - 0.25)
                k.quad("beton", V(a, wa, yt), V(b, wb, yt), V(b, wb, y0(b)), V(a, wa, y0(a)), V(0, sg, 0),
                       [(a, 0), (b, 0), (b, y0(b) - yt), (a, y0(a) - yt)], kind=C_SIDE, base=yt + 0.4, top=y0(a) + 0.6)
            # Endscheibe am Deckende
        w = width(s1) - 0.02
        for a, b, ya, yb in ((-w, KL(s1), GS(s1) + 0.10, G(s1) + 0.10), (KL(s1), KR(s1), G(s1) - 0.05, G(s1) - 0.05), (KR(s1), w, G(s1) + 0.10, GS(s1) + 0.10)):
            k.quad("beton", V(s1, a, yt), V(s1, b, yt), V(s1, b, yb), V(s1, a, ya), V(-e, 0, 0), kind=C_SIDE)


# ------------------------------------------------------------------------------------------------ Geländer
RAIL_L = 2.5


def pfosten(r, foot, head, nq, o, ex, ey):
    """Geländerpfosten an der Stelle o; ex, ey: Richtungssinn längs und nach innen"""
    m = lambda p: o + V(p[0] * ex, p[1] * ey, p[2])
    # zwei Flachstähle mit Zwischenblechen
    for ds in (-0.028, 0.028):
        a, b = foot + V(ds, 0, 0), head + V(ds, 0, 0)
        r.plate("gelaender", [m(p) for p in (a - nq * 0.055, b - nq * 0.03, b + nq * 0.03, a + nq * 0.055)], V(1, 0, 0), 0.012, S_RAIL)
    # Fußkonsole auf dem Gesims
    for ds in (-0.05, 0.05):
        q = [V(ds, 0.12, 0.03), V(ds, 0.46, 0.03), V(ds, 0.46, 0.09), V(ds, 0.31, 0.27), V(ds, 0.20, 0.30)]
        r.plate("gelaender", [m(p) for p in q], V(1, 0, 0), 0.012, S_RAIL)
    r.box("gelaender", m(V(0, 0.33, 0.028)), V(0, 0.17, 0), V(0.10, 0, 0), V(0, 0, 0.010), S_RAIL)
    for e in (-1, 1):
        r.tube("gelaender", [m(V(e * 0.075, 0.42, 0.035)), m(V(e * 0.075, 0.42, 0.065))], 0.013, 6)


def rail_ends():
    """Abschluss des Geländers an den Deckenden: Die Felder tragen den Pfosten nur am Anfang, dem letzten Feld jeder Seite fehlt
    er. Dazu eine Kappe auf dem offenen Handlaufprofil"""
    if k.grob:
        return
    foot, head = V(0, 0.09, -0.22), V(0, 0.39, 1.16)
    ax = unit(head - foot)
    for sg in (-1, 1):
        for s, e in ((SA, 1), (SE, -1)):
            o = V(s, sg * width(s), GS(s) + 0.17)
            if sg == e:
                pfosten(k, foot, head, V(0, ax[2], -ax[1]), o + V(e * 0.06, 0, 0), 1, -sg)
            prof = [(-0.12, 0.0), (-0.105, 0.03), (0.0, 0.042), (0.10, 0.032), (0.13, 0.008), (0.125, -0.045), (0.03, -0.055), (-0.10, -0.022)]
            k.plate("handlauf", [o + V(-e * 0.004, -sg * (head[1] + 0.01 + a), head[2] + 0.03 + b) for a, b in prof], V(1, 0, 0), 0.012, S_RAIL)


def railing():
    """Ein Feld als eigenes Netz (MultiMesh im Spiel): Pfosten am Feldanfang, neun Flachstäbe, Handlauf mit
    Lichtleiste. Lage: x quer nach innen (zum Gehweg), Länge entlang +s, Ursprung Außenkante Gesims auf Gehweghöhe."""
    r = Kit(1000.0)
    H = 1.16
    lean = 0.30                          # Pfosten neigen sich nach innen
    foot = V(0, 0.09, -0.22)             # unten vor dem Gesims
    head = V(0, 0.09 + lean, H)
    ax = unit(head - foot)
    nq = V(0, ax[2], -ax[1])             # quer zum Pfosten nach innen
    pfosten(r, foot, head, nq, V(0, 0, 0), 1, 1)
    # neun liegende Flachstäbe außen auf dem Pfosten
    for i in range(9):
        f = 0.13 + i * 0.094
        p = foot + (head - foot) * f - nq * 0.062
        tilt = unit(V(0, 1, 0.18))
        up = V(0, -tilt[2], tilt[1])
        r.sweep("gelaender", [[p + V(x, 0, 0) + tilt * a + up * b for a, b in ((-0.025, -0.005), (0.025, -0.005), (0.025, 0.005), (-0.025, 0.005))]
                              for x in (0.0, RAIL_L)], S_RAIL, caps=(False, False))
        for ds in (-0.035, 0.035):
            r.plate("gelaender", [p + V(ds, -0.025, -0.004), p + V(ds, 0.05, -0.004), p + V(ds, 0.045, 0.045)], V(1, 0, 0), 0.006, S_RAIL)
    # Handlauf: gekantetes Edelstahlprofil 0,24 m breit, innen unten die Lichtleiste
    c = head + V(0, 0.01, 0.03)
    prof = [(-0.12, 0.0), (-0.105, 0.03), (0.0, 0.042), (0.10, 0.032), (0.13, 0.008), (0.125, -0.012), (0.09, -0.028), (0.03, -0.030), (-0.10, -0.022)]
    kinds = [S_RAIL] * 9
    secs = [[c + V(x, a, b) for a, b in prof] for x in (0.0, RAIL_L)]
    r.sweep("handlauf", secs, S_RAIL, caps=(False, False), kinds=kinds)
    a, b = c + V(0.03, 0.092, -0.0285), c + V(0.03, 0.052, -0.052)
    r.box("handlauf_fern", c + V(RAIL_L / 2, 0.0, 0.006), V(RAIL_L / 2, 0, 0), V(0, 0.125, 0), V(0, 0, 0.034), S_RAIL, caps=(False, False))
    L = V(RAIL_L - 0.06, 0, 0)
    r.quad("lichtband", a, a + L, b + L, b, unit(V(0, 0.5, -0.86)))
    r.box("handlauf", c + V(RAIL_L / 2, 0.044, -0.041), V(RAIL_L / 2, 0, 0), V(0, 0.005, 0), V(0, 0, 0.012), S_RAIL)
    # Stoß des Handlaufs
    r.box("gelaender", c + V(0, 0.0, 0.0415), V(0.004, 0, 0), V(0, 0.10, 0), V(0, 0, 0.002), S_RAIL)
    # ferne Fläche: Stabdeckung rechnet der Shader aus v
    p0, p1 = foot + (head - foot) * 0.09 - nq * 0.06, foot + (head - foot) * 0.93 - nq * 0.06
    r.quad("gelaender_fern", p0, p0 + V(RAIL_L, 0, 0), p1 + V(RAIL_L, 0, 0), p1, unit(V(0, -1, 0.2)), [(0, 0), (RAIL_L, 0), (RAIL_L, 1), (0, 1)])
    return r


def rail_places():
    """Feldanfänge beidseits: Punkt und Endpunkt (s, t, y)"""
    out = []
    n = int(round((SE - SA) / RAIL_L))
    dl = (SE - SA) / n
    for sg in (-1, 1):
        for i in range(n):
            a, b = SA + i * dl, SA + (i + 1) * dl
            out.append([sg] + [round(q, 4) for q in (a, width(a), GS(a) + 0.17, b, width(b), GS(b) + 0.17)])
    return out


# ------------------------------------------------------------------------------------------------ Kollision
def collider():
    c = Kit(100000.0)
    st = ST
    def q(*p):
        c.quad("kollision", *p, uv=[(0, 0)] * 4)
    for a, b in zip(st[:-1], st[1:]):
        ya, yb = G(a), G(b)
        q(V(a, KL(a), ya), V(b, KL(b), yb), V(b, KR(b), yb), V(a, KR(a), ya))
        for sg, K in ((-1, KL), (1, KR)):
            ka, kb = K(a), K(b)
            wa, wb = sg * (width(a) - 0.1), sg * (width(b) - 0.1)
            q(V(a, ka, ya), V(b, kb, yb), V(b, kb + sg * 0.05, yb + UP), V(a, ka + sg * 0.05, ya + UP))
            m = (abs(a) + abs(b)) / 2
            if STAIR[0] < m < STAIR[1]:
                q(V(a, ka, ya + UP), V(b, kb, yb + UP), V(b, sg * LANE[0], yb + UP), V(a, sg * LANE[0], ya + UP))
                q(V(a, sg * LANE[1], ya + UP), V(b, sg * LANE[1], yb + UP), V(b, wb, GS(b) + UP), V(a, wa, GS(a) + UP))
            else:
                q(V(a, ka, ya + UP), V(b, kb, yb + UP), V(b, wb, GS(b) + UP), V(a, wa, GS(a) + UP))
            q(V(a, wa, GS(a) - 0.5), V(b, wb, GS(b) - 0.5), V(b, wb, GS(b) + 1.4), V(a, wa, GS(a) + 1.4))
            if WLS - 1 < a and b < WLN + 1:
                q(V(a, sg * 6.7, GS(a) - depth(a)), V(b, sg * 6.7, GS(b) - depth(b)), V(b, wb, GS(b) - 0.7), V(a, wa, GS(a) - 0.7))
        if WLS - 1 < a and b < WLN + 1:
            q(V(a, -6.7, GS(a) - depth(a)), V(b, -6.7, GS(b) - depth(b)), V(b, 6.7, GS(b) - depth(b)), V(a, 6.7, GS(a) - depth(a)))
    # Bogen
    s_ = np.linspace(-AXF, AXF, 25)
    for sg in (-1, 1):
        secs = []
        for s in s_:
            p, tc, n = arch_c(s)
            p = V(p[0], sg * tc, p[2])
            secs.append([p + V(0, i * (arch_w(s) + j * FL * arch_h(s)) / 2, 0) + n * j * arch_h(s) / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        c.sweep("kollision", secs)
        for e in (-1, 1):
            # Treppenlauf als Rampe
            sa, sb = STEP[e]
            y0 = G(e * sb) + UP
            t = sg * (TA + 0.02)
            y1 = YG + 0.1
            s1 = sb + (y0 - y1) * (71.0 - sb) / (y0 - arch_top(71.0) - 1.10)
            q(V(e * sa, t - 0.9, y0), V(e * sb, t - 0.9, y0), V(e * sb, t + 0.9, y0), V(e * sa, t + 0.9, y0))
            q(V(e * sb, t - 0.9, y0), V(e * s1, t - 0.9, y1), V(e * s1, t + 0.9, y1), V(e * sb, t + 0.9, y0))
            c.beam("kollision", V(e * 75.9, sg * VT, -2.70), V(e * 91.0, sg * VT, GS(e * 90.5) - depth(90.5) + 0.3), 1.95, 1.4, 3.05, 1.5, side=V(0, 1, 0))
            c.box("kollision", V(e * 74.6, sg * 7.3, -3.9), V(3.4, 0, 0), V(0, 4.4, 0), V(0, 0, 0.9))
    for v, half, hw, w, wf in VS:
        yg = TERR(v)
        for sg in (-1, 1):
            for e in (-1, 1):
                sh = v + e * half
                c.beam("kollision", V(v + e * 0.5, sg * VT, yg - 0.2), V(sh, sg * VT, GS(sh) - depth(sh) + 0.2), wf, hw * 0.55, w, hw * 0.55, side=V(0, 1, 0))
            c.box("kollision", V(v, sg * VT, yg + 0.1), V(1.9, 0, 0), V(0, 1.8, 0), V(0, 0, 0.6))
    for s0, s1, yt in ((WLS, SA, -1.6), (WLN, SE, -3.4)):
        w = width(s0) - 0.25
        q(V(s0, -w, yt), V(s0, w, yt), V(s0, w, GS(s0)), V(s0, -w, GS(s0)))
        for sg in (-1, 1):
            q(V(s0, sg * w, yt), V(s1, sg * w, yt), V(s1, sg * w, GS(s1)), V(s0, sg * w, GS(s0)))
    for e in (-1, 1):
        q(V(e * 57.6, -20.4, -8.3), V(e * 57.6, 20.4, -8.3), V(e * 62.8, 18.0, YG + 0.1), V(e * 62.8, -18.0, YG + 0.1))
        q(V(e * 62.8, -18.0, YG + 0.1), V(e * 62.8, 18.0, YG + 0.1), V(e * 87, 16.4, YG + 0.06), V(e * 87, -16.4, YG + 0.06))
        q(V(e * 87, -16.4, YG + 0.06), V(e * 87, 16.4, YG + 0.06), V(e * 89.2, 16.4, YG - 1.3), V(e * 89.2, -16.4, YG - 1.3))
        for sg in (-1, 1):
            q(V(e * 62.8, sg * 18.0, YG + 0.1), V(e * 87, sg * 16.4, YG + 0.06), V(e * 87, sg * 18.8, YG - 1.6), V(e * 57.6, sg * 20.4, -8.3))
    for p in ground_patch():
        q(*p)
    return c


MATS = {"stahl": ("#8f8f8b", 0.5, 0), "stahl_hell": ("#b9b7b0", 0.5, 0), "beton": ("#8b8780", 0.9, 0), "beton_hell": ("#a8a296", 0.9, 0), "beton_sockel": ("#8f8676", 0.9, 0),
        "gesims": ("#b4b0a6", 0.9, 0), "gehweg": ("#b5aca0", 0.9, 0), "bord": ("#a3897b", 0.8, 0), "asphalt": ("#55565a", 0.9, 0),
        "edelstahl": ("#9a9da0", 0.35, 0.8), "gelaender": ("#8f9396", 0.45, 0.5), "handlauf": ("#a5a8ab", 0.35, 0.7), "gummi": ("#151515", 0.9, 0),
        "rost": ("#3a3b3c", 0.6, 0.3), "signal": ("#17191b", 0.6, 0), "signalmast": ("#6d7276", 0.5, 0.2), "pflaster": ("#a5977d", 0.95, 0), "schotter": ("#8a7d69", 0.95, 0),
        "riffel": ("#8a8d90", 0.5, 0.5), "noppen": ("#a86f60", 0.9, 0), "lichtband": ("#fff2d8", 0.4, 0), "pfeil_gruen": ("#20c060", 0.4, 0),
        "dehnfuge": ("#7a7974", 0.5, 0.5), "dehnband": ("#1b1b1b", 0.9, 0), "tempo_50": ("#d02020", 0.4, 0), **bm.MATS, "gelaender_fern": ("#8f9396", 0.5, 0), "kollision": ("#ff00ff", 1, 0)}


def reihen():
    return [(railing(), rail_places(), RAIL_L)]


def parts():
    deck()
    trough()
    for s in RIBS:
        cross_girder(s)
    gratings()
    arches()
    hangers()
    gantries()
    frames()
    land_struts()
    feet()
    terrace()
    stairs()
    for v in VS:
        v_support(*v)
    abutments()
    rail_ends()


def main():
    kit.reset()
    parts()
    k.gruenden("414_5656", ORIGIN, AXIS, ("beton", "beton_sockel"))
    print("Dreiecke", k.tris())
    if "--schnell" not in kit.args():
        k.split(("beton_sockel", "beton_hell"), 0.8, lambda c: 66 < abs(c[0]) < 82 and c[2] < 0.5)
        k.bake_ao(skip=("lichtband", "pfeil_gruen", "tempo_50"), late=bm.LAGEN, lift=0.14)
    k.build(MATS)
    k.fern(__file__, MATS, skip=("lichtband", "pfeil_gruen", "tempo_50"), late=bm.LAGEN, lift=0.14)
    rl = railing()
    if "--schnell" not in kit.args():
        rl.bake_ao(rays=20, reach=0.5, skip=("gelaender_fern",))
    places = rail_places()
    print("Geländerfeld", rl.tris(), "x", len(places))
    robs = rl.build(MATS, "FELD_")
    col = collider()
    print("Kollision", col.tris())
    col.build(MATS, "KOL_")
    kit.export(OUT)
    yaw = math.degrees(math.atan2(-AXIS[0], -AXIS[1]))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": yaw, "feld": places},
              open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
