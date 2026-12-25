"""Straßenbrücke Niederwartha (S 84, 2006 bis 2008): Schrägseilbrücke mit A-Pylon am rechten Ufer.

Quellen: docs/bruecken.md. Pylon und Seile aus DOM1 und Rückrechnung zweier Fotos, Verankerungen und Kappen aus DOP20, Querschnitte aus Fotos.
s läuft als Bogenlänge vom Cossebauder Ende (-217) nach Radebeul (349); bis s = -45 liegt die Achse im Bogen. Das Deck wird
gerade gebaut und am Schluss auf Achse und Querneigung des Spieldecks gebogen, Pylon und Seile stehen für sich.

Aufruf: blender -b -P build_niederwartha_strasse.py -- <ausgabe.glb> [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import balken as bk
from kit import Kit, Line, V, unit, smoothstep, smoothed, boxsec, C_SIDE, C_PIER, C_SOFFIT, C_KAPPE, S_WELD, S_RIVET, S_RAIL

OUT = kit.args()[0] if kit.args() else "niederwartha_strasse.glb"
ORIGIN = (-8659.7049, -5114.6464)
AXIS = (-0.24485821, -0.9695589)
SA, SE = -217.0, 349.0
WLS, WLN = -210.1, 329.0                                   # Widerlager
PY = 246.4                                                 # Pylonachse; Hauptfeld 192 m, Seitenfeld 82,5 m
PIERS = (54.4, 30.9, 7.9, -15.1, -37.1, -61.8, -92.7, -123.6, -154.5, -185.4)
S1, S2 = 54.4, 238.5                                       # Stahlverbund dazwischen, sonst Spannbeton
# Fahrbahnachse und Höhe des Spieldecks (Bogenlänge; s, t)
CURVE = np.array([(-219.2, -214.4, -38.6), (-210.1, -205.5, -36.6), (-200.95, -196.45, -34.4), (-191.84, -187.54, -32.52), (-182.66, -178.65, -30.25), (-173.47, -169.76, -27.91),
                  (-164.23, -160.88, -25.36), (-154.97, -152.01, -22.67), (-145.64, -143.15, -19.77), (-136.32, -134.29, -16.86), (-127.0, -125.44, -13.96), (-117.68, -116.58, -11.06),
                  (-108.43, -107.7, -8.49), (-99.29, -98.8, -6.39), (-90.14, -89.9, -4.3), (-81.11, -80.95, -3.01), (-72.07, -72.01, -1.74), (-63.06, -63.04, -0.98),
                  (-54.06, -54.05, -0.43), (-45.06, -45.06, -0.1), (-36.05, -36.05, 0.0), (0, 0, 0), (360, 360, 0)])
G = Line([(-219.2, 0.105), (-194.9, 0.29), (-170.4, 0.57), (-145.6, 0.875), (-120.8, 1.195), (-96.2, 1.44), (-72.1, 1.6), (-48.1, 1.65), (-24, 1.62), (0, 1.58), (24, 1.54), (48.1, 1.5),
          (72.1, 1.465), (96.1, 1.4), (120.2, 1.32), (144.2, 1.225), (168.2, 1.12), (192.3, 0.99), (216.3, 0.86), (240.3, 0.73), (264.4, 0.58), (288.4, 0.42), (312.4, 0.26), (336.5, 0.07), (348.5, -0.02)])
GS = smoothed(G, 10.0)
CF = 0.0373                                                # Querneigung nach Westen
WW, WE = -6.75, 6.65                                       # Außenkanten
KW = lambda s: -3.66 - 0.35 * smoothstep(-203, -216, s)
KE = lambda s: 3.68 + 0.35 * smoothstep(-203, -216, s)
UP = 0.15
TG = 5.75                                                  # Achse der Randträger
TERR = Line([(-217, -5.4), (-185, -5.5), (-154, -6.2), (-123, -7.7), (-92, -9.6), (-62, -7.2), (-37, -8.1), (-15, -8.9), (8, -8.8), (31, -9.0), (54, -9.1), (80, -10.8), (246, -11.3), (290, -10.4), (325, -7.6), (349, 0)])
# Seile: Fußpunkt (unteres Ende der Ankerbüchse) und Kopfhöhe
AM = (227.9, 208.6, 189.3, 170.0, 150.7, 131.4, 112.1, 92.8, 73.5)
AN = (264.5, 276.5, 288.3, 300.3, 312.0, 320.0, 326.8, 329.3, 331.8)
HK = (39.7, 44.1, 47.6, 50.5, 53.5, 56.3, 59.0, 61.0, 63.0)

k = Kit(60.0)                                              # Deck und Unterbau, wird gebogen
p = Kit(60.0)                                              # Pylon, Seile
kol = Kit(100000.0)
kop = Kit(100000.0)
ST = bk.stations(SA, SE, 5.0, (WLS, WLN, PY, S1, S2, *PIERS))


def _spline(x, col):
    """kubisch durch die Achspunkte (Catmull-Rom über ungleiche Abstände)"""
    X, Y = CURVE[:, 0], CURVE[:, col]
    m = np.gradient(Y, X)
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
    h = X[i + 1] - X[i]
    t = (x - X[i]) / h
    return (2 * t**3 - 3 * t**2 + 1) * Y[i] + (t**3 - 2 * t**2 + t) * h * m[i] + (3 * t**2 - 2 * t**3) * Y[i + 1] + (t**3 - t**2) * h * m[i + 1]


def warp(P):
    P = np.asarray(P, float)
    s, t = P[:, 0], P[:, 1]
    e = 0.05
    c = np.stack([_spline(s, 1), _spline(s, 2)], 1)
    d = np.stack([_spline(s + e, 1), _spline(s + e, 2)], 1) - np.stack([_spline(s - e, 1), _spline(s - e, 2)], 1)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    # Querneigung nur für das Deck, nach unten auslaufend, damit Pfeiler lotrecht bleiben
    f = np.clip((P[:, 2] - GSv(s) + 4.5) / 1.5, 0, 1)
    return np.stack([c[:, 0] - d[:, 1] * t, c[:, 1] + d[:, 0] * t, P[:, 2] + CF * t * f], 1)


_gx = np.arange(-230, 361, 1.0)
_gy = np.array([GS(v) for v in _gx])
GSv = lambda s: np.interp(s, _gx, _gy)


def deck():
    bk.road(k, ST, G, KW, KE, parts=4)
    prof = [(-0.42, 0.15), (-0.38, 0.17), (-0.03, 0.165), (0.0, 0.135), (0.0, -0.38), (-0.03, -0.41), (-0.26, -0.41), (-0.30, -0.24)]
    S2_ = bk.stations(SA, SE, 2.5)
    for sg, K, W in ((-1, KW, WW), (1, KE, WE)):
        bk.kerb(k, ST, G, K, sg, UP, mat="bord_beton", head=0.0)
        bk.walk(k, ST, G, GS, K, lambda s: W, sg, UP, mat="mittelkappe", head=0.02, inset=0.40)
        bk.gesims(k, S2_, GS, lambda s: W, sg, prof)
    for s in (WLS - 0.4, WLN + 0.4):
        bk.joint(k, s, G(s), KW(s), KE(s), 0.22, 6)
        for a, b in ((WW + 0.4, KW(s) - 0.02), (KE(s) + 0.02, WE - 0.4)):
            k.box("edelstahl", V(s, (a + b) / 2, G(s) + UP + 0.008), V(0, (b - a) / 2, 0), V(0.26, 0, 0), V(0, 0, 0.008), S_RAIL)
    for s in np.arange(-190, 340, 18.0):
        bk.drain(k, s, KW(s), G(s), -1)
    # Fahrbahnplatte von unten
    SB = bk.stations(WLS - 1, WLN + 1, 5.0, (S1, S2, PY))
    for a, b in ((WW + 0.29, -TG), (-TG, 0.0), (0.0, TG), (TG, WE - 0.29)):
        bk.soffit(k, SB, lambda s, a=a: (a, GS(s) - 0.33), lambda s, b=b: (b, GS(s) - 0.33), mat="beton_brett")


def steel_span():
    """Hauptfeld: zwei geschweißte Randträger, Querträger alle 4,83 m, Besichtigungsschienen, Entwässerung"""
    L = bk.stations(S1 + 0.9, S2, 4.825)
    for sg in (-1, 1):
        o, i = sg * (TG + 0.18), sg * (TG - 0.55)
        # Steg außen weiß, Untergurt nach innen ausladend
        out = [[V(s, o, GS(s) - 0.33), V(s, o, GS(s) - 1.98)] for s in L]
        k.sweep("stahl_hell", out, S_WELD, closed=False, u=L, flip=sg, top=[GS(s) - 0.33 for s in L])
        inn = [[V(s, o - sg * 0.03, GS(s) - 1.98), V(s, o - sg * 0.03, GS(s) - 0.33)] for s in L]
        k.sweep("stahl", inn, S_WELD, closed=False, u=L, flip=sg)
        fl = [boxsec(V(s, (o + i) / 2 + sg * 0.05, GS(s) - 2.0), V(0, 1, 0), V(0, 0, 1), abs(o - i) + 0.10, 0.06) for s in L]
        k.sweep("stahl", fl, S_WELD, u=L)
        k.sweep("stahl", [boxsec(V(s, sg * 3.15, GS(s) - 1.42), V(0, 1, 0), V(0, 0, 1), 0.16, 0.22, 0.066, 0.014) for s in L], S_WELD, u=L)
    q = np.arange(S1 + 5.7, S2 - 1.0, 4.825)
    for j, s in enumerate(q):
        y = GS(s) - 0.33
        k.beam("stahl", V(s, -TG - 0.1, y - 0.48), V(s, TG + 0.1, y - 0.48), 0.34, 0.95, lip=0.16, tf=0.03, n=2, kind=S_WELD)
        for sg in (-1, 1):                                 # Knotenblech unter dem Querträger, Quersteife am Steg
            t = sg * (TG + 0.12)
            k.plate("stahl", [V(s, t, y), V(s, t, y - 1.62), V(s, t - sg * 0.45, y - 1.62), V(s, t - sg * 0.62, y - 0.95), V(s, t - sg * 0.62, y)], V(1, 0, 0), 0.02, S_WELD)
        if j % 8 == 4:                                     # Windverband
            for a, b in ((-4.6, -1.6), (-1.6, 1.4), (1.4, 4.4)):
                k.tube("stahl", [V(s, a, y - 1.0), V(s, (a + b) / 2, y - 1.55), V(s, b, y - 1.0)], 0.05, 6)
            k.tube("stahl", [V(s, -4.8, y - 1.55), V(s, 4.8, y - 1.55)], 0.07, 8)
    k.tube("rohr", [V(s, -2.0, GS(s) - 1.15) for s in bk.stations(WLS + 2, WLN - 1, 12.0)], 0.10, 10)
    for s in np.arange(WLS + 8, WLN - 4, 18.0):
        k.tube("rohr", [V(s, -2.0, GS(s) - 1.10), V(s, -2.6, GS(s) - 0.7), V(s, -2.6, GS(s) - 0.34)], 0.06, 8, caps=(False, False))
    # Endquerträger auf dem Strompfeiler
    s = S1 + 0.45
    k.box("stahl", V(s, 0, GS(s) - 1.18), V(0.45, 0, 0), V(0, TG + 0.18, 0), V(0, 0, 0.84), S_WELD)


def concrete_side():
    """Seitenfeld und Pylonbereich: Randbalken aus Beton in Brettschalung, enge Querträger"""
    L = bk.stations(S2, WLN + 0.8, 5.0, (PY,))
    for sg in (-1, 1):
        o, i = sg * (TG + 0.18), sg * (TG - 1.15)
        k.sweep("beton_brett", [[V(s, o, GS(s) - 0.33), V(s, o, GS(s) - 2.0), V(s, i, GS(s) - 2.0), V(s, i + sg * 0.12, GS(s) - 0.33)] for s in L], C_SIDE, closed=False, u=L, flip=sg,
                top=[GS(s) - 0.33 for s in L], kinds=[C_SIDE, C_SOFFIT, C_SIDE])
        for s, e in ((S2, -1), (WLN + 0.8, 1)):
            q = [V(s, o, GS(s) - 0.33), V(s, o, GS(s) - 2.0), V(s, i, GS(s) - 2.0), V(s, i, GS(s) - 0.33)]
            k.poly("beton_brett", q, V(e, 0, 0), V(0, 1, 0), V(0, 0, 1), kind=C_SIDE)
    for s in np.arange(S2 + 0.4, WLN + 0.5, 2.95):
        w = 0.9 if abs(s - PY) < 1.5 else 0.38
        k.box("beton_brett", V(s, 0, GS(s) - 0.98), V(w / 2, 0, 0), V(0, TG - 1.1, 0), V(0, 0, 0.65), C_SIDE)


def approach():
    """südliche Vorlandbrücken: zweistegiger Plattenbalken"""
    L = bk.stations(WLS - 0.6, S1 - 0.1, 5.0, PIERS)
    for tc in (-3.25, 3.25):
        k.sweep("beton_brett", [[V(s, tc - 1.35, GS(s) - 0.33), V(s, tc - 1.0, GS(s) - 1.75), V(s, tc + 1.0, GS(s) - 1.75), V(s, tc + 1.35, GS(s) - 0.33)] for s in L], C_SIDE,
                closed=False, u=L, flip=-1, top=[GS(s) - 0.33 for s in L], kinds=[C_SIDE, C_SOFFIT, C_SIDE])
    for s in PIERS[1:]:
        k.box("beton_brett", V(s, 0, GS(s) - 0.98), V(0.5, 0, 0), V(0, 2.2, 0), V(0, 0, 0.65), C_SIDE)
    for s in PIERS:
        wide = s == S1
        yt = GS(s) - (2.38 if wide else 2.12)
        yb = TERR(s) - 1.0
        d = 1.9 if wide else 1.3
        a1, a0 = 5.7 if wide else 4.7, 3.9 if wide else 3.1
        yk = yt - 2.6                                      # ab hier nach oben ausladend
        for y0, y1, b0, b1 in ((yb, yk, a0, a0), (yk, yt, a0, a1)):
            secs = [[V(s + i * d / 2 - i * (0.18 if j else 0), g * (b - (0 if j else 0.18)), y) for i, g, j in ((-1, -1, 0), (-1, -1, 1), (1, -1, 1), (1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0))]
                    for y, b in ((y0, b0), (y1, b1))]
            k.sweep("beton", secs, C_SIDE, caps=(False, y1 == yt), top=yt, base=TERR(s))
        for e in (-1, 1):                                  # senkrechte Nuten in der Ansicht
            for t in (-1.2, 1.2):
                k.box("gummi", V(s + e * (d / 2 + 0.001), t, (yb + yt) / 2), V(0.003, 0, 0), V(0, 0.03, 0), V(0, 0, (yt - yb) / 2 - 0.4))
        for tc in ((-TG + 0.2, TG - 0.2) if wide else (-3.25, 3.25)):
            y1 = GS(s) - (2.03 if wide else 1.75)
            bk.bearing(k, s + (0.45 if wide else 0), tc, yt, y1, 0.34, 0.35)
            if wide:
                bk.bearing(k, s - 0.5, tc * 0.62, yt, GS(s) - 1.75, 0.28, 0.6)
        kol.box("kollision", V(s, 0, (yb + yt) / 2), V(d / 2, 0, 0), V(0, a0 + 0.4, 0), V(0, 0, (yt - yb) / 2))


def abutments():
    for s0, e in ((WLS, 1), (WLN, -1)):
        yg = TERR(s0 + e * 3)
        full = e < 0
        ys = GS(s0) - (2.42 if full else 2.12)
        yb = yg - 1.5
        x = s0 + e * 0.9
        q = [V(x, WW + 0.6, yb), V(x, WE - 0.6, yb), V(x, WE - 0.6, ys), V(x, WW + 0.6, ys)]
        k.quad("beton", *q, V(e, 0, 0), [(v[1], v[2]) for v in q], kind=C_SIDE, top=ys, base=yg)
        k.quad("beton", V(x, WW + 0.6, ys), V(x, WE - 0.6, ys), V(s0 - e * 0.9, WE - 0.6, ys), V(s0 - e * 0.9, WW + 0.6, ys), V(0, 0, 1), kind=C_KAPPE)
        q = [V(s0 - e * 0.9, WW + 0.6, ys), V(s0 - e * 0.9, WE - 0.6, ys), V(s0 - e * 0.9, WE - 0.6, GS(s0) - 0.3), V(s0 - e * 0.9, WW + 0.6, GS(s0) - 0.3)]
        k.quad("beton", *q, V(e, 0, 0), kind=C_SIDE)
        for tc in ((-TG + 0.4, TG - 0.4) if full else (-3.25, 3.25)):
            bk.bearing(k, s0 + e * 0.1, tc, ys, GS(s0) - (2.0 if full else 1.75), 0.32, 0.35)
        s1 = SA if e > 0 else SE
        for sg, t in ((-1, WW + 0.6), (1, WE - 0.6)):
            q = [V(x, t, yb), V(s0 - e * 0.9, t, yb), V(s0 - e * 0.9, t, GS(s0) - 0.33), V(x, t, ys + 0.5)]
            k.poly("beton", q, V(0, sg, 0), V(1, 0, 0), V(0, 0, 1), kind=C_SIDE, top=ys, base=yg)
            L = np.linspace(s0 - e * 0.9, s1, 4)
            for a, b in zip(L[:-1], L[1:]):
                q = [V(a, t, yb), V(b, t, yb), V(b, t, GS(b) - 0.33), V(a, t, GS(a) - 0.33)]
                k.quad("beton", *q, V(0, sg, 0), [(v[0], v[2]) for v in q], kind=C_SIDE, top=GS(a) - 0.33, base=yg)
                kol.quad("kollision", *q, uv=[(0, 0)] * 4)
                w = WW if sg < 0 else WE
                q = [V(a, t, GS(a) - 0.33), V(b, t, GS(b) - 0.33), V(b, w - sg * 0.28, GS(b) - 0.33), V(a, w - sg * 0.28, GS(a) - 0.33)]
                k.quad("beton", *q, V(0, 0, -1), kind=C_SOFFIT)
        kol.quad("kollision", V(x, WW + 0.6, yb), V(x, WE - 0.6, yb), V(x, WE - 0.6, ys), V(x, WW + 0.6, ys), uv=[(0, 0)] * 4)


# ------------------------------------------------------------------------------------------------ Pylon
OUTER = ((65.8, 1.70), (39.0, 1.86), (35.6, 2.90), (-2.95, 10.80), (-13.0, 7.80))       # Höhe, Außenkante |t|
LEG = ((34.7, 2.60), (24.0, 2.15), (8.0, 2.15), (-2.95, 2.45), (-13.0, 2.60))           # Höhe, Stielbreite quer
DS = lambda y: 2.10 + 0.55 * np.clip((40.0 - y) / 52.0, 0, 1)                                          # halbe Tiefe längs


def pylon():
    ot = lambda y: float(np.interp(-y, [-a for a, _ in OUTER], [b for _, b in OUTER]))
    lw = lambda y: float(np.interp(-y, [-a for a, _ in LEG], [b for _, b in LEG]))
    ch = 0.05
    ct, cs = 0.40, 0.90                                    # Schrägflächen der Außenkanten: quer, längs
    top = 65.8

    def ring(sg, y, inn):
        """Stielquerschnitt mit gefasten Kanten"""
        o, i, d = sg * ot(y), inn, DS(y)
        return [V(PY - d + ch, i, y), V(PY - d, i + sg * ch, y), V(PY - d, o - sg * ct, y), V(PY - d + cs, o, y), V(PY + d - cs, o, y), V(PY + d, o - sg * ct, y), V(PY + d, i + sg * ch, y), V(PY + d - ch, i, y)]
    # Stiele, Betonierabschnitte zu 4 m als umlaufende Fugen; der Knick liegt mitten im Riegel
    for sg in (-1, 1):
        ys = [-13.0, -8.7, -4.36, -2.95, -1.8] + list(np.arange(2.2, 34.0, 4.0)) + [34.7]
        inn = lambda y: sg * max(ot(y) - lw(y), 0.35)
        secs = [ring(sg, y, inn(y)) for y in ys]
        p.sweep("beton_pylon", secs, C_SIDE, u=[y + 13 for y in ys], caps=(True, True), top=None, base=TERR(PY))
        for y in ys[2:3] + ys[4:-1]:
            q = ring(sg, y, inn(y))
            c = sum(q) / 8
            g = [v + (v - c) * 0.0016 for v in q]
            p.sweep("fuge", [[v + V(0, 0, h) for v in g] for h in (-0.012, 0.012)], C_SIDE, caps=(False, False))
        kop.sweep("kollision", [ring(sg, y, inn(y)) for y in (-13.0, -2.95, 34.7)])
    # Verschneidung und Kopf: Betonwangen mit Stahlkammer dazwischen
    ys = [34.7, 35.6, 39.0]
    body = lambda y, d=0.0: [V(PY + e * (DS(y) - d) - e * (cs if j else 0), g * (ot(y) - (0 if j else ct)), y)
                             for e, g, j in ((-1, -1, 0), (-1, -1, 1), (1, -1, 1), (1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0))]
    p.sweep("beton_pylon", [body(y) for y in ys], C_SIDE, u=[y + 13 for y in ys], caps=(True, True))
    hw = 0.92                                              # halbe Breite der Kammer
    for sg in (-1, 1):
        o = lambda y: sg * ot(y)
        ys = list(np.arange(39.0, 63.5, 4.0)) + [65.0]
        secs = [[V(PY - DS(y), sg * hw, y), V(PY - DS(y), o(y) - sg * ct, y), V(PY - DS(y) + cs, o(y), y), V(PY + DS(y) - cs, o(y), y), V(PY + DS(y), o(y) - sg * ct, y), V(PY + DS(y), sg * hw, y)] for y in ys]
        p.sweep("beton_pylon", secs, C_SIDE, u=[y + 13 for y in ys], caps=(True, True), top=top)
        for y in ys[1:-1]:
            q = [v + V(0, sg * 0.004, 0) + V(0.004 if v[0] > PY else -0.004, 0, 0) for v in secs[ys.index(y)]]
            p.sweep("fuge", [[v + V(0, 0, h) for v in q] for h in (-0.012, 0.012)], C_SIDE, closed=False, flip=sg)
    p.box("beton_pylon", V(PY, 0, 65.4), V(DS(65), 0, 0), V(0, 1.70, 0), V(0, 0, 0.4), C_SIDE, top=top)
    p.box("stahl_hell", V(PY, 0, 52.0), V(DS(50) - 0.38, 0, 0), V(0, hw, 0), V(0, 0, 13.0), S_WELD)
    for e in (-1, 1):                                      # Mittelsteg und Ankerbüchsen
        p.box("stahl_hell", V(PY + e * (DS(50) - 0.25), 0, 52.0), V(0.13, 0, 0), V(0, 0.05, 0), V(0, 0, 12.9), S_WELD)
        for y in (62.0, 51.9):
            for g in (-1, 1):
                p.box("gummi", V(PY + e * (DS(50) - 0.375), g * 0.45, y), V(0.02, 0, 0), V(0, 0.22, 0), V(0, 0, 0.22))
    # Querriegel mit Lagern
    p.box("beton_pylon", V(PY, 0, -3.08), V(1.75, 0, 0), V(0, 8.6, 0), V(0, 0, 1.28), C_SIDE, top=-1.8)
    kop.box("kollision", V(PY, 0, -3.08), V(1.75, 0, 0), V(0, 8.6, 0), V(0, 0, 1.28))
    for t in (-TG + 0.4, TG - 0.4):
        bk.bearing(p, PY, t, -1.8, GS(PY) - 2.0 + CF * t, 0.36, 0.35)
    # Köcherfundament, vom Steinwurf überdeckt
    p.box("beton_rot", V(PY, 0, -12.6), V(4.2, 0, 0), V(0, 13.0, 0), V(0, 0, 1.0), C_SIDE, top=-11.6, base=-13)
    p.tube("gummi", [V(PY, 0, 65.8), V(PY, 0, 67.6)], 0.02, 6)


def cables():
    for A, e in ((AM, -1), (AN, 1)):
        for s, h in zip(A, HK):
            for sg in (-1, 1):
                ye = GS(s) + CF * sg * 7.1
                a = V(s, sg * 7.22, ye - 1.05)
                b = V(PY + e * (DS(h) - 0.30), sg * 0.45, h)
                d = unit(b - a)
                L = float(np.linalg.norm(b - a))
                # Ankerbüchse am Deck: Kappe unten, Kasten, Schutzrohr
                p.tube("stahl_hell", [a - d * 0.10, a + d * 0.28], 0.16, 12)
                p.tube("stahl_hell", [a + d * 0.28, a + d * 0.55], 0.235, 14)
                p.tube("stahl_hell", [a + d * 1.0, a + d * 2.9], 0.165, 12)
                p.tube("stahl_hell", [a + d * 2.9, a + d * 4.3], 0.12, 12)
                p.tube("gummi", [a + d * 4.25, a + d * 4.45], 0.105, 10)
                # Konsole: Kastenblech am Randträger, schräg zugeschnitten
                c = a + d * 0.85
                u = unit(np.cross(d, V(0, sg, 0)))
                w = 0.42
                n = V(0, sg, 0)
                sec = [c + d * i * 0.42 + u * j * w for i, j in ((-1, -.72), (-.72, -1), (.72, -1), (1, -.72), (1, .72), (.72, 1), (-.72, 1), (-1, .72))]
                web = lambda v, f: c + (v - c) * V(f, 0, f) + V(0, sg * (TG + 0.18) - c[1], 0)
                p.sweep("stahl_hell", [[v + n * 0.30 for v in sec], [v - n * 0.25 for v in sec], [web(v, 1.25) for v in sec]], S_WELD)
                y0 = GS(s) + CF * sg * TG
                p.box("stahl_hell", V(c[0], sg * (TG + 0.195), y0 - 1.17), V(0.95, 0, 0), V(0, 0.018, 0), V(0, 0, 0.80), S_WELD)
                # Seil mit Klemme des Schwingungsdämpfers
                p.tube("seil", [a if p.grob else a + d * 4.3, a + d * (L * 0.5), b if p.grob else b - d * 0.6], 0.075 if L < 120 else 0.085, 8, caps=(False, False), immer=True)
                p.tube("stahl_hell", [b - d * 1.15, b], 0.14, 12)
                p.tube("gummi", [b - d * 1.35, b - d * 1.15], 0.12, 10)
                p.tube("seilklemme", [a + d * 6.4, a + d * 6.62], 0.115, 10)


def collider():
    q = lambda *v: kol.quad("kollision", *v, uv=[(0, 0)] * 4)
    for a, b in zip(ST[:-1], ST[1:]):
        q(V(a, KW(a), G(a)), V(b, KW(b), G(b)), V(b, KE(b), G(b)), V(a, KE(a), G(a)))
        q(V(a, WW, GS(a) - 0.35), V(b, WW, GS(b) - 0.35), V(b, WE, GS(b) - 0.35), V(a, WE, GS(a) - 0.35))
        for sg, K, W in ((-1, KW, WW), (1, KE, WE)):
            q(V(a, K(a), G(a)), V(b, K(b), G(b)), V(b, K(b) + sg * 0.05, G(b) + UP), V(a, K(a) + sg * 0.05, G(a) + UP))
            q(V(a, K(a), G(a) + UP), V(b, K(b), G(b) + UP), V(b, W, GS(b) + UP), V(a, W, GS(a) + UP))
            r = lambda s: K(s) + sg * 0.42                 # Schutzplanke
            q(V(a, r(a), G(a) + UP), V(b, r(b), G(b) + UP), V(b, r(b), G(b) + 1.05), V(a, r(a), G(a) + 1.05))
            w = W - sg * 0.22
            q(V(a, w, GS(a) - 0.4), V(b, w, GS(b) - 0.4), V(b, w, GS(b) + 2.15), V(a, w, GS(a) + 2.15))
            o = sg * (TG + 0.18)
            if a >= S1 - 0.1:
                q(V(a, o, GS(a) - 0.35), V(b, o, GS(b) - 0.35), V(b, o, GS(b) - 2.0), V(a, o, GS(a) - 2.0))
        z = 2.0 if a >= S1 - 0.1 else 1.75
        q(V(a, -TG, GS(a) - z), V(b, -TG, GS(b) - z), V(b, TG, GS(b) - z), V(a, TG, GS(a) - z))


def endpfosten():
    """letzter Pfosten der Schutzwand an den beiden Enden, an denen die Felder nur ihre Scheibe mitbringen, dazu Kappen auf dem Holm"""
    for sg in (-1, 1):
        w = WW if sg < 0 else WE
        for s, ohne in ((SA + 1.0, sg > 0), (SE - 1.0, sg < 0)):
            y, t = GS(s) + 0.165, w - sg * 0.22
            if ohne:
                k.sweep("wandpfosten", [[V(s + a, t + b, y + h) for a, b in ((-.05, -.05), (.05, -.05), (.05, -.042), (.004, -.042), (.004, .042), (.05, .042), (.05, .05), (-.05, .05), (-.05, .042), (-.004, .042), (-.004, -.042), (-.05, -.042))]
                                         for h in (0.0, 2.04)], S_RAIL, caps=(False, True))
                k.box("wandpfosten", V(s, t, y + 0.012), V(0.10, 0, 0), V(0, 0.13, 0), V(0, 0, 0.012), S_RAIL)
                k.box("wandpfosten", V(s, t - sg * 0.085, y + 1.05), V(0.012, 0, 0), V(0, 0.04, 0), V(0, 0, 0.03), S_RAIL)
            k.tube("holm", [V(s - 0.03, t - sg * 0.13, y + 1.05), V(s + 0.03, t - sg * 0.13, y + 1.05)], 0.037, 8)


def reihen():
    glas = bk.places(2.0, SA + 1.0, SE - 1.0, lambda sg, s: WW if sg < 0 else WE, lambda s: GS(s) + 0.165)
    rail = bk.places(2.0, SA + 1.0, SE - 1.0, lambda sg, s: (KW(s) - 0.42) if sg < 0 else (KE(s) + 0.42), lambda s: G(s) + UP)
    return [(bk.glass_wall(2.0), bk.bend_places(glas, warp), 2.0), (bk.super_rail(2.0), bk.bend_places(rail, warp), 2.0)]


MATS = {"stahl": ("#a9aaa6", 0.5, 0), "stahl_hell": ("#d6d8d6", 0.45, 0), "beton": ("#b3ada0", 0.9, 0), "beton_brett": ("#a59d90", 0.9, 0), "beton_pylon": ("#beb7aa", 0.9, 0), "beton_hell": ("#bdb7a9", 0.9, 0),
        "beton_rot": ("#a08a78", 0.9, 0), "gesims": ("#b9b1a4", 0.9, 0), "mittelkappe": ("#b5ab9a", 0.9, 0), "bord_beton": ("#b5ab9a", 0.9, 0), "asphalt": ("#66686a", 0.9, 0), "edelstahl": ("#8d9092", 0.4, 0.7),
        "gummi": ("#151515", 0.9, 0), "fuge": ("#6b665d", 0.9, 0), "rost": ("#3a3b3c", 0.6, 0.3), "rohr": ("#5c5e5e", 0.4, 0.3), "seil": ("#a83a40", 0.5, 0),
        "seilklemme": ("#c7c9c7", 0.4, 0.4), "planke": ("#a9aeb0", 0.45, 0.6), "wandpfosten": ("#8f979b", 0.45, 0.3), "glas": ("#9fc0c8", 0.1, 0), "holm": ("#b0383c", 0.5, 0), "kollision": ("#ff00ff", 1, 0)}


def parts():
    deck()
    steel_span()
    concrete_side()
    approach()
    abutments()
    endpfosten()
    bk.bend(k, warp)
    pylon()
    cables()


def merge():
    for q, v in p.b.items():
        t = k.b.setdefault(q, {"p": [], "n": [], "uv": [], "uv2": [], "c": []})
        for n in t:
            t[n].extend(v[n])


def main():
    kit.reset()
    parts()
    collider()
    bk.bend(kol, warp)
    fast = "--schnell" in kit.args()
    merge()
    k.gruenden("402_5660", ORIGIN, AXIS, ("beton",))
    print("Dreiecke", k.tris(), "Kollision", kol.tris() + kop.tris())
    if not fast:
        k.bake_ao(skip=("seil",))
    k.build(MATS)
    k.fern(__file__, MATS, lambda g: g["merge"](), skip=("seil",))
    (gl, glas, _), (sr, rail, _) = reihen()
    if not fast:
        sr.bake_ao(rays=16, reach=0.4)
        gl.bake_ao(rays=16, reach=0.4, skip=("glas",))
    gl.build(MATS, "GLAS_")
    sr.build(MATS, "PLANKE_")
    kol.build(MATS, "KOL_")
    kop.build(MATS, "KOL_P")
    kit.export(OUT)
    print("Glaswand", gl.tris(), "x", len(glas), "Planke", sr.tris(), "x", len(rail))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": [],
               "reihen": {"GLAS": {"len": 2.0, "platz": glas}, "PLANKE": {"len": 2.0, "platz": rail}}}, open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
