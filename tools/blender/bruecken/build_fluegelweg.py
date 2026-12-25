"""Flügelwegbrücke Dresden (2001 bis 2004): zwei Stahlverbund-Überbauten mit je einem gevouteten Stahltrog.

Maße und Quellen: docs/bruecken.md. Pfeilerachsen aus DOP20 (Fugen, Stangen am Überbau), Querschnitt und Vouten aus drei
Fotos vermessen (Kamerarückrechnung). Die Fahrbahn folgt dem Deck des Spiels, Bauteile hängen relativ zu ihr.

Aufruf: blender -b -P build_fluegelweg.py -- <ausgabe.glb> [--schnell]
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
from kit import Kit, Line, V, unit, smoothstep, smoothed, C_SIDE, C_SOFFIT, C_KAPPE, S_WELD, S_RIVET, S_RAIL

OUT = kit.args()[0] if kit.args() else "fluegelweg.glb"
TILE, IDS = "408_5656", ["DESNATPU10000hyN"]
ORIGIN = (-2801.3, -1582.2)
AXIS = (-0.1166, -0.9932)

# ------------------------------------------------------------------------------------------------ Lage
SA, SE = -134.0, 171.0                 # Bereich mit Kappen und Geländer (Schleppplatten eingeschlossen)
WLS, WLN = -124.5, 160.5               # Widerlager Süd (Cotta) und Nord (Kaditz): 65 + 115 + 65 + 40 m
PS = (-57.5, 57.5)                     # Strompfeiler
P3 = 122.5                             # Pfeiler im Vorland
G = Line([(-143.6, 4.33), (-125, 4.75), (-110, 5.025), (-105, 5.11), (-71, 5.64), (-57, 5.80), (-35, 5.80), (10, 5.75), (50, 5.705), (62, 5.67), (90, 5.155), (110, 4.77),
          (130, 4.385), (150, 3.995), (160, 3.755), (171, 3.44), (179.2, 3.17)])
GS = smoothed(G, 12.0)
KL = Line([(-134, -12.33), (-125, -12.32), (-110, -12.27), (-70, -12.14), (-30, -12.10), (10, -12.07), (50, -12.03), (90, -11.99), (130, -11.96), (171, -11.92)])
KR = Line([(-134, 10.69), (-125, 10.70), (-70, 10.77), (-30, 10.82), (10, 10.87), (50, 10.92), (90, 10.97), (130, 11.02), (171, 11.07)])
ML = Line([(-134, -1.83), (-125, -1.82), (-70, -1.64), (-30, -1.60), (10, -1.57), (50, -1.53), (90, -1.49), (130, -1.45), (171, -1.42)])
MR = Line([(-134, 0.19), (-125, 0.20), (-70, 0.27), (-30, 0.32), (10, 0.37), (50, 0.42), (90, 0.47), (130, 0.52), (171, 0.57)])
UP = 0.15
TM = -0.90                             # Längsfuge zwischen den Überbauten
TC = (-8.25, 6.70)                     # Achsen der Tröge
WT, WB = 8.7, 5.4                      # Trog oben und unten


def edge(sg, s):
    """Außenkante der Kappe (31,0 m Gesamtbreite), an den Enden auf die Rampe geführt"""
    f = min(smoothstep(SA, -126.5, s), smoothstep(SE, 163.0, s))
    return -(14.0 + 2.4 * f) if sg < 0 else 13.9 + 0.7 * f


def height(s):
    """Unterkante Trog unter Fahrbahn: 5,1 m über den Strompfeilern, 4,1 m in Strommitte, 3,5 m im Vorland"""
    a = abs(s)
    if a <= 57.5:
        return 4.12 + 0.98 * (a / 57.5) ** 1.9
    if s > 0:
        return 3.47 + 1.63 * max((P3 - s) / 65.0, 0) ** 1.6 if s < P3 else 3.47 - 0.25 * (s - P3) / 38.0
    return 3.25 + 1.85 * max((s + 124.5) / 67.0, 0) ** 1.6


SL = 0.80                              # Unterkante Platte am Trog
wb = lambda s: WB
ytop = lambda s: GS(s) - SL
ybot = lambda s: GS(s) - height(s)

k = Kit(60.0)
kol = Kit(100000.0)
ST = bk.stations(SA, SE, 5.0, (WLS, WLN, *PS, P3))
SB = bk.stations(WLS - 0.6, WLN + 0.6, 4.0, (*PS, P3))
TERR = {WLS: -5.7, WLN: -5.3, PS[0]: -9.5, PS[1]: -8.6, P3: -6.7}


# Mastleuchten hinter dem Bord (DOP20 und Fotos): s, t, Fußhöhe, Drehung (0 = Ausleger nach Osten)
LAMPEN = [[s, round(KL(s) - 0.45, 2) if sg < 0 else round(KR(s) + 0.45, 2), round(G(s) + UP, 3), 0 if sg < 0 else 180]
          for s in (-108, -77.7, -47.3, -17.5, 18.3, 48.4, 78, 108, 138, 167) for sg in (-1, 1)]


def deck():
    bk.road(k, ST, G, KL, ML, parts=2)
    bk.road(k, ST, G, MR, KR, parts=2)
    bk.kerb(k, ST, G, KL, -1)
    bk.kerb(k, ST, G, KR, 1)
    # Mittelstreifen: Betonkappe zwischen zwei Borden
    bk.kerb(k, ST, G, ML, 1)
    bk.kerb(k, ST, G, MR, -1)
    for a, b in zip(ST[:-1], ST[1:]):
        k.quad("mittelkappe", V(a, ML(a) + 0.18, G(a) + UP), V(b, ML(b) + 0.18, G(b) + UP), V(b, MR(b) - 0.18, G(b) + UP), V(a, MR(a) - 0.18, G(a) + UP),
               V(0, 0, 1), [(a, 0), (b, 0), (b, 1.6), (a, 1.6)])
    prof = [(-0.46, 0.15), (-0.40, 0.18), (-0.03, 0.17), (0.0, 0.14), (0.0, -0.62), (-0.03, -0.65), (-0.28, -0.65), (-0.33, -0.46)]
    S2 = bk.stations(SA, SE, 2.5)
    for sg, K in ((-1, KL), (1, KR)):
        E = lambda s, sg=sg: edge(sg, s)
        bk.walk(k, ST, G, GS, K, E, sg)
        bk.gesims(k, S2, GS, E, sg, prof)
        # Kragplatte: am Gesims 32 cm, am Trog 72 cm dick
        t = TC[0 if sg < 0 else 1] + sg * WT / 2
        bk.soffit(k, SB, lambda s: (edge(sg, s) - sg * 0.31, GS(s) - 0.47), lambda s, t=t: (t, GS(s) - SL))
        # innere Kragplatte bis zur Längsfuge
        t = TC[0 if sg < 0 else 1] - sg * WT / 2
        bk.soffit(k, SB, lambda s, t=t: (t, GS(s) - SL), lambda s: (TM + sg * 0.05, GS(s) - 0.45))
        k.sweep("beton", [[V(s, TM + sg * 0.05, GS(s) - 0.45), V(s, TM + sg * 0.05, GS(s) - 0.1)] for s in SB], C_SIDE, closed=False, u=SB, flip=sg)
        # Unterseite im Trog (nur durch die Lüftungsöffnungen zu ahnen) entfällt
    # Längsfuge zwischen den Überbauten: oben geschlossen, sonst sieht man von unten durch die Mittelkappe
    bk.soffit(k, SB, lambda s: (TM - 0.06, GS(s) - 0.12), lambda s: (TM + 0.06, GS(s) - 0.12))
    # Entwässerungsleitung unter der Längsfuge mit Schellen
    k.tube("rohr", [V(s, TM + 0.12, GS(s) - 0.78) for s in bk.stations(WLS + 1, WLN - 1, 12.0)], 0.10, 10)
    for s in np.arange(WLS + 3, WLN - 2, 4.0):
        k.box("edelstahl", V(s, TM + 0.12, GS(s) - 0.60), V(0.02, 0, 0), V(0, 0.115, 0), V(0, 0, 0.16), S_RAIL)
    for s in (WLS - 0.4, WLN + 0.6):
        for a, b in ((KL(s), ML(s)), (MR(s), KR(s))):
            bk.joint(k, s, G(s), a, b, 0.20, 5)
        for a, b in ((edge(-1, s) + 0.42, KL(s) - 0.02), (ML(s), MR(s)), (KR(s) + 0.02, edge(1, s) - 0.42)):
            k.box("edelstahl", V(s, (a + b) / 2, G(s) + UP + 0.008), V(0, (b - a) / 2, 0), V(0.24, 0, 0), V(0, 0, 0.008), S_RAIL)
    for s in np.arange(-112, 156, 19.0):
        bk.drain(k, s, KL(s), G(s), -1)
        bk.drain(k, s, KR(s), G(s), 1)


def steel():
    for tc in TC:
        bk.trough(k, SB, tc, WT, wb, ytop, ybot)
        for s in PS:
            bk.pier_stiffener(k, s, tc, WT, wb(s), ytop(s), ybot(s), half=0.95, out=0.45, beam=0.85)
        for s, h in ((P3, 0.30), (WLS + 0.3, 0.25), (WLN - 0.3, 0.25)):
            bk.pier_stiffener(k, s, tc, WT, wb(s), ytop(s), ybot(s), half=0.3, out=0.16, beam=h)
        # Einstiegsklappen im Bodenblech
        for s in (WLS + 9.0, WLN - 9.0):
            y = ybot(s) - 0.055
            k.box("stahl_hell", V(s, tc + 0.6, y), V(1.7, 0, 0), V(0, 0.32, 0), V(0, 0, 0.018), S_WELD)
            for e in (-1.2, 0, 1.2):
                k.box("stahl", V(s + e, tc + 0.96, y - 0.01), V(0.09, 0, 0), V(0, 0.05, 0), V(0, 0, 0.02))


def piers():
    for s in PS:
        yt = G(s) - 6.58                                  # Oberkante Kopfplatte
        yb = TERR[s] + (0.9 if s < 0 else 0.45)           # Oberkante Fundament
        bk.slab_pier(k, s, -1.0, 12.55, 11.15, yb, yt - 0.58, 2.7, panel=10.5, cap=(0.45, 0.58), ch=0.55, d0=3.4)
        # Fundamentbalken, davor Steinschüttung aus dem Gelände
        bk.cap_plate(k, s, -1.0, 15.4, TERR[s] - 1.6, yb, 5.2, 0.5, "beton_rot")
        for tc in TC:
            for e in (-1, 1):
                bk.bearing(k, s, tc + e * 2.45, yt, ybot(s) - 0.85, 0.46)
        kol.box("kollision", V(s, -1.0, (yb + yt) / 2), V(1.5, 0, 0), V(0, 12.2, 0), V(0, 0, (yt - yb) / 2))
        kol.box("kollision", V(s, -1.0, (TERR[s] - 1.6 + yb) / 2), V(2.6, 0, 0), V(0, 15.4, 0), V(0, 0, (yb - TERR[s] + 1.6) / 2))
    yt = ybot(P3) - 0.72
    bk.slab_pier(k, P3, -1.0, 9.9, 9.9, TERR[P3] - 1.0, yt, 2.6, panel=9.4, ch=0.12, base=TERR[P3])
    for tc in TC:
        for e in (-1, 1):
            bk.bearing(k, P3, tc + e * 2.5, yt, ybot(P3) - 0.30, 0.36, 0.4)
    kol.box("kollision", V(P3, -1.0, (TERR[P3] - 1 + yt) / 2), V(1.3, 0, 0), V(0, 9.9, 0), V(0, 0, (yt - TERR[P3] + 1) / 2))


# Bemalung je (Pfeiler, Seite): Motiv, u und v der Mitte, Maßstab, Neigung. Nach Fotos: Stromseite des Nordpfeilers, Pfeiler P3 und
# Widerlager Kaditz von der Elbe (September 2025), Widerlager Cotta (Juni 2022). Die übrigen Seiten zeigt kein Foto: dort nur
# einzelne Stücke am Südpfeiler (Stromseite), sonst sauber.
PAINT = {
    (PS[1], -1): (("S8", -5.2, 4.25, (1.08, 1.06), .4), ("S9", 4.9, 4.22, (1.28, 1.02), -.5), ("S5", -7.1, 1.30, .98, 0), ("B6", -1.9, 1.05, 1.02, 1.5),
                  ("B3", 2.25, 1.1, .76, -2), ("W5", 5.35, 1.35, .80, 5), ("B1", 8.3, .98, .88, 0), ("K9", 1.6, 2.35, 1.2, 0), ("K6", -3.4, 2.4, 1.6, 4)),
    (P3, -1): (("S0", -1.6, 3.65, (1.32, 1.10), 0), ("W3", -7.3, .95, 1.0, 0), ("B5", -3.4, 1.05, .92, -2), ("B6", 1.6, .95, .86, 1), ("W1", 6.0, 1.05, 1.05, 4), ("K4", 8.4, 1.9, 1.3, -5), ("K2", -5.4, 2.2, 1.0, 6)),
    (PS[0], 1): (("S6", -5.6, 1.05, 1.02, 0), ("P2", 1.4, .95, 1.2, 0), ("K8", 1.6, 1.0, 1.6, -4), ("W4", 7.2, 1.0, 1.05, 3)),
}
PAINT_S = (("S8", -4.6, 4.2, (1.12, 1.10), 0), ("B5", -10.6, 1.0, .72, 5), ("P1", -3.6, 1.05, (1.7, 1.0), 0), ("W2", -5.3, 1.1, 1.15, 0), ("W3", -1.6, 1.1, 1.0, -2), ("K7", 4.8, 1.5, 1.8, 3))
PAINT_N = (("K2", -2.4, 1.15, 2.2, 0), ("K9", 1.6, 1.1, 2.4, -3), ("W2", 6.2, .95, .95, 0))


def abutments():
    for s0, e in ((WLS, 1), (WLN, -1)):                  # e: Blickrichtung der Stirnwand
        yg = TERR[s0]
        ys = ybot(s0 + e * 0.3) - 0.62                    # Auflagerbank
        yb = yg - 1.2
        tl, tr = edge(-1, s0) + 0.9, edge(1, s0) - 0.9
        tilt = 0.09                                       # Anzug der Stirnwand
        X = lambda y: s0 + e * (1.0 + (ys - y) * tilt)
        n = unit(V(e, 0, tilt))
        ps = np.linspace(tl + 1.5, tr - 1.5, 5)
        for a, b in zip(ps[:-1], ps[1:]):
            q = [V(X(yb), a, yb), V(X(yb), b, yb), V(X(ys), b, ys), V(X(ys), a, ys)]
            k.quad("beton_nut", *q, n, [(v[1], v[2] - yb) for v in q], kind=C_SIDE, top=ys, base=yg)
        for a, b in ((tl, tl + 1.5), (tr - 1.5, tr)):
            q = [V(X(yb), a, yb), V(X(yb), b, yb), V(X(ys), b, ys), V(X(ys), a, ys)]
            k.quad("beton_brett", *q, n, [(v[2] - yb, v[1]) for v in q], kind=C_SIDE, top=ys, base=yg)
        # Auflagerbank, Gitter vor der Kammerwand
        k.quad("beton", V(X(ys), tl, ys), V(X(ys), tr, ys), V(s0 - e * 1.4, tr, ys), V(s0 - e * 1.4, tl, ys), V(0, 0, 1), kind=C_KAPPE)
        k.quad("beton", V(s0 - e * 1.4, tl, ys), V(s0 - e * 1.4, tr, ys), V(s0 - e * 1.4, tr, GS(s0) - 0.3), V(s0 - e * 1.4, tl, GS(s0) - 0.3), V(e, 0, 0), kind=C_SIDE)
        xg = s0 + e * 0.62
        yo = lambda t: GS(xg) - 0.62
        cuts = [tl]
        for tc in TC:
            cuts += [tc - WT / 2 - 0.1, tc + WT / 2 + 0.1]
        cuts.append(tr)
        for i in range(0, len(cuts), 2):                  # zwischen den Trögen
            a, b = cuts[i], cuts[i + 1]
            k.quad("gitter", V(xg, a, ys), V(xg, b, ys), V(xg, b, yo(b)), V(xg, a, yo(a)), V(e, 0, 0), [(a, ys), (b, ys), (b, yo(b)), (a, yo(a))])
            for t in np.linspace(a, b, max(int((b - a) / 0.8), 1) + 1):
                k.box("edelstahl", V(xg + e * 0.02, t, (ys + yo(t)) / 2), V(0.02, 0, 0), V(0, 0.02, 0), V(0, 0, (yo(t) - ys) / 2), S_RAIL)
        for tc in TC:                                     # unter den Trögen
            a, b = tc - wb(s0) / 2 - 0.6, tc + wb(s0) / 2 + 0.6
            yu = ybot(s0) - 0.06
            k.quad("gitter", V(xg, a, ys), V(xg, b, ys), V(xg, b, yu), V(xg, a, yu), V(e, 0, 0), [(a, ys), (b, ys), (b, yu), (a, yu)])
            for h in (-1, 1):
                bk.bearing(k, s0 + e * 0.3, tc + h * 2.5, ys, ybot(s0) - 0.25, 0.32, 0.35)
                # Zwickel neben dem schrägen Steg
                t0, t1 = tc + h * (wb(s0) / 2 + 0.06), tc + h * (WT / 2 + 0.1)
                P = [V(xg, t0, yu), V(xg, t1, yu), V(xg, t1, yo(t1))]
                k.tri("gitter", P, V(e, 0, 0), [(p[1], p[2]) for p in P])
        # Flügelwände: hinter der Stirnwand bis zum Deckende
        s1 = SA if e > 0 else SE
        for sg, t in ((-1, tl), (1, tr)):
            st = np.linspace(s0 - e * 0.0, s1, 5)
            q = [V(X(yb), t, yb), V(s0, t, yb), V(s0, t, GS(s0) - 0.47), V(X(ys), t, ys + 0.6), V(X(ys), t, ys)]
            k.poly("beton", q, V(0, sg, 0), V(1, 0, 0), V(0, 0, 1), kind=C_SIDE, top=GS(s0) - 0.4, base=yg)
            for a, b in zip(st[:-1], st[1:]):
                q = [V(a, t, yb), V(b, t, yb), V(b, edge(sg, b) - sg * 0.31, GS(b) - 0.47), V(a, edge(sg, a) - sg * 0.31, GS(a) - 0.47)]
                k.quad("beton_nut", *q, unit(V(0, sg * (GS(a) - yb), -0.6)), [(v[0], v[2]) for v in q], kind=C_SIDE, top=GS(a) - 0.4, base=yg)
        # Endscheibe: unter Fahrbahn und Gehweg, sonst steht sie als Wand quer über der Straße
        T = [edge(-1, s1), KL(s1), ML(s1), MR(s1), KR(s1), edge(1, s1)]
        for i, (a, b) in enumerate(zip(T[:-1], T[1:])):
            h = min(G(s1), GS(s1)) + (-0.05 if i in (1, 3) else UP - 0.05)
            k.quad("beton", V(s1, a, GS(s1) - 2.5), V(s1, b, GS(s1) - 2.5), V(s1, b, h), V(s1, a, h), V(-e, 0, 0), kind=C_SIDE)
        kol.quad("kollision", V(X(yb), tl, yb), V(X(yb), tr, yb), V(X(ys), tr, ys), V(X(ys), tl, ys), uv=[(0, 0)] * 4)
        kol.quad("kollision", V(s0 - e, tl, ys), V(s0 - e, tr, ys), V(s0 - e, tr, GS(s0)), V(s0 - e, tl, GS(s0)), uv=[(0, 0)] * 4)
        for t in (tl, tr):
            kol.quad("kollision", V(X(yb), t, yb), V(s1, t, yb), V(s1, t, GS(s1)), V(X(yb), t, GS(s0) - 1.0), uv=[(0, 0)] * 4)


def old_bearing():
    """Rollenlager der Kaditzer Brücke (1930), als Denkmal vor dem südlichen Widerlager aufgestellt"""
    c = V(WLS + 4.6, 10.4, TERR[WLS])
    X, T, Y = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
    k.box("beton_hell", c + Y * 0.05, X * 0.95, T * 0.75, Y * 0.35, C_SIDE)
    y = 0.40
    k.box("altstahl", c + Y * (y + 0.05), X * 0.80, T * 0.55, Y * 0.05, S_RIVET)
    for i in (-1, 0, 1):
        k.tube("altstahl", [c + Y * (y + 0.24) + X * i * 0.30 - T * 0.58, c + Y * (y + 0.24) + X * i * 0.30 + T * 0.58], 0.135, 14)
    k.box("altstahl", c + Y * (y + 0.42), X * 0.74, T * 0.50, Y * 0.05, S_RIVET)
    secs = [[c + Y * (y + h) + X * a * w + T * b * d for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, w, d in ((0.47, 0.72, 0.48), (0.66, 0.30, 0.40), (0.76, 0.26, 0.38))]
    k.sweep("altstahl", secs, S_RIVET)
    k.box("altstahl", c + Y * (y + 0.84), X * 0.42, T * 0.52, Y * 0.05, S_RIVET)
    for b in (-0.36, -0.12, 0.12, 0.36):                 # Stiel aus genieteten Blechen
        q = [c + Y * (y + 0.89) + T * b + X * 0.40, c + Y * (y + 0.89) + T * b - X * 0.40, c + Y * (y + 1.35) + T * b - X * 0.38, c + Y * (y + 2.0) + T * b - X * 0.16,
             c + Y * (y + 2.25) + T * b + X * 0.10, c + Y * (y + 2.25) + T * b + X * 0.40]
        k.plate("altstahl", q, T, 0.025, S_RIVET)
    for a, h in ((-0.12, 1.95), (0.16, 2.2)):
        k.box("altstahl", c + Y * (y + 0.89 + (h - 0.89) / 2) + X * a, X * 0.012, T * 0.40, Y * (h - 0.89) / 2, S_RIVET)
    kol.box("kollision", c + Y * 1.3, X * 0.8, T * 0.6, Y * 1.3)


def extras():
    # weiße Stangen am Überbau: Kennzeichnung der Durchfahrt
    for s in PS:
        for sg in (-1, 1):
            t = edge(sg, s) + sg * 0.12
            bk.pole(k, s, t, G(s) - 1.35, G(s) + 15.5, 0.085)
            for h in (-0.45, 0.05):
                k.box("edelstahl", V(s, t - sg * 0.08, G(s) + h), V(0.12, 0, 0), V(0, 0.09, 0), V(0, 0, 0.03), S_RAIL)
    # Bemalung: obere Reihe blasse große Buchstaben, unten bunte Einzelstücke (Fotos September 2025)
    for (s, e), L in PAINT.items():
        yo, yu = (ybot(P3) - 0.72, TERR[P3]) if s == P3 else (G(s) - 7.16, TERR[s] + (0.9 if s < 0 else 0.45))
        fuss = yu - 1.0 if s == P3 else yu                 # Nullpunkt der Nuten
        x_of = (lambda y: 1.3) if s == P3 else (lambda y: 1.7 - 0.35 * (y - yu) / (yo - yu))
        b = 9.35 if s == P3 else 10.45                     # nur im genuteten Feld
        bm.setzen(k, bm.stirn(s, e, -1.0, x_of, yu, 3.0, lambda t, y: (t, y - fuss)), (-b, b, 0.03, yo - yu - 0.05), L, ort="Pfeiler %.0f Seite %d" % (s, e))
    for s0, e, L in ((WLS, 1, PAINT_S), (WLN, -1, PAINT_N)):
        ys, yg = ybot(s0 + e * 0.3) - 0.62, TERR[s0]
        tm = (edge(-1, s0) + edge(1, s0)) / 2
        bm.setzen(k, bm.stirn(s0, e, tm, lambda y: 1.0 + (ys - y) * 0.09, yg, 3.0, lambda t, y: (t, y - yg + 1.2)), (-13.0, 13.0, 0.03, ys - yg - 0.05), L, ort="Widerlager %.0f" % s0)
    for s, t, y, r in LAMPEN:
        kol.box("kollision", V(s, t, y + 2.0), V(0.09, 0, 0), V(0, 0.09, 0), V(0, 0, 2.0))


def collider():
    q = lambda *p: kol.quad("kollision", *p, uv=[(0, 0)] * 4)
    for a, b in zip(ST[:-1], ST[1:]):
        q(V(a, KL(a), G(a)), V(b, KL(b), G(b)), V(b, KR(b), G(b)), V(a, KR(a), G(a)))
        q(V(a, ML(a), G(a) + UP), V(b, ML(b), G(b) + UP), V(b, MR(b), G(b) + UP), V(a, MR(a), G(a) + UP))
        for sg, M in ((-1, ML), (1, MR)):
            q(V(a, M(a), G(a)), V(b, M(b), G(b)), V(b, M(b) - sg * 0.05, G(b) + UP), V(a, M(a) - sg * 0.05, G(a) + UP))
            q(V(a, (ML(a) + MR(a)) / 2 + sg * 0.38, G(a) + UP), V(b, (ML(b) + MR(b)) / 2 + sg * 0.38, G(b) + UP), V(b, (ML(b) + MR(b)) / 2 + sg * 0.38, G(b) + 0.95), V(a, (ML(a) + MR(a)) / 2 + sg * 0.38, G(a) + 0.95))
        for sg, K in ((-1, KL), (1, KR)):
            wa, wb_ = edge(sg, a) - sg * 0.1, edge(sg, b) - sg * 0.1
            q(V(a, K(a), G(a)), V(b, K(b), G(b)), V(b, K(b) + sg * 0.05, G(b) + UP), V(a, K(a) + sg * 0.05, G(a) + UP))
            q(V(a, K(a), G(a) + UP), V(b, K(b), G(b) + UP), V(b, wb_, GS(b) + UP), V(a, wa, GS(a) + UP))
            q(V(a, wa, GS(a) - 0.6), V(b, wb_, GS(b) - 0.6), V(b, wb_, GS(b) + 1.35), V(a, wa, GS(a) + 1.35))
    for a, b in zip(SB[:-1], SB[1:]):
        q(V(a, edge(-1, a), GS(a) - 0.7), V(b, edge(-1, b), GS(b) - 0.7), V(b, edge(1, b), GS(b) - 0.7), V(a, edge(1, a), GS(a) - 0.7))
        for tc in TC:
            for sg in (-1, 1):
                q(V(a, tc + sg * WT / 2, ytop(a)), V(b, tc + sg * WT / 2, ytop(b)), V(b, tc + sg * wb(b) / 2, ybot(b)), V(a, tc + sg * wb(a) / 2, ybot(a)))
            q(V(a, tc - wb(a) / 2, ybot(a)), V(b, tc - wb(b) / 2, ybot(b)), V(b, tc + wb(b) / 2, ybot(b)), V(a, tc + wb(a) / 2, ybot(a)))


MATS = {"stahl": ("#2c3b52", 0.45, 0), "stahl_hell": ("#3f5068", 0.45, 0), "beton": ("#a39d90", 0.9, 0), "beton_hell": ("#b3ada0", 0.9, 0), "beton_nut": ("#aaa497", 0.9, 0),
        "beton_brett": ("#978d7e", 0.9, 0), "beton_rot": ("#a08a78", 0.9, 0), "gesims": ("#a79f8f", 0.9, 0), "gehweg": ("#b9ab99", 0.9, 0), "gehweg_alt": ("#b9ab99", 0.9, 0),
        "mittelkappe": ("#a08f7c", 0.9, 0), "bord": ("#9d9184", 0.8, 0), "asphalt": ("#6a6a6c", 0.9, 0), "schotter": ("#777777", 0.9, 0), "edelstahl": ("#8d9092", 0.4, 0.7),
        "gummi": ("#151515", 0.9, 0), "rost": ("#3a3b3c", 0.6, 0.3), "rohr": ("#c9cbca", 0.4, 0.3), "gitter": ("#4c4a47", 0.7, 0.2), "altstahl": ("#33506d", 0.5, 0),
        "stange": ("#e8e8e4", 0.4, 0), **bm.MATS, "gelaender": ("#3c444b", 0.45, 0.2), "handlauf": ("#444c53", 0.4, 0.2), "planke": ("#9da2a4", 0.45, 0.6),
        "mast": ("#4a4f54", 0.5, 0.3), "leuchte": ("#5b6064", 0.5, 0.3), "leuchte_licht": ("#f0ece0", 0.3, 0),
        "gelaender_fern": ("#3c444b", 0.5, 0), "kollision": ("#ff00ff", 1, 0)}


def parts():
    deck()
    steel()
    piers()
    abutments()
    old_bearing()
    extras()


def reihen():
    """Wiederholteile: (Netz, Plätze, Feldlänge)"""
    return [(bk.bar_railing(2.1, 1.2), bk.places(2.1, SA, SE, edge, lambda s: GS(s) + 0.17), 2.1),
            (bk.guard_rail(2.0), bk.places(2.0, SA + 0.5, SE - 0.5, lambda sg, s: (ML(s) + MR(s)) / 2, lambda s: G(s) + UP, sides=(1,)), 2.0)]


def main():
    kit.reset()
    parts()
    collider()
    r = bk.rest(k, TILE, IDS, ORIGIN, AXIS, ((-200, SA), (SE, 300)))
    for t in r:
        kol.tri("kollision", t, unit(np.cross(t[1] - t[0], t[2] - t[0])), [(0, 0)] * 3)
    fast = "--schnell" in kit.args()
    k.gruenden(TILE, ORIGIN, AXIS, ("beton",))
    print("Dreiecke", k.tris(), "Kollision", kol.tris(), "Reste", len(r))
    if not fast:
        k.bake_ao(late=bm.LAGEN, skip=("gitter",))
    k.build(MATS)
    k.fern(__file__, MATS, lambda g: bk.rest(g["k"], TILE, IDS, ORIGIN, AXIS, ((-200, SA), (SE, 300))), late=bm.LAGEN, skip=("gitter",))
    (rl, feld, _), (pl, planke, _) = reihen()
    ml = bk.mast_lamp()
    if not fast:
        rl.bake_ao(rays=16, reach=0.4, skip=("gelaender_fern",))
        pl.bake_ao(rays=16, reach=0.4)
        ml.bake_ao(rays=16, reach=0.4, skip=("leuchte_licht",))
    rl.build(MATS, "FELD_")
    pl.build(MATS, "PLANKE_")
    ml.build(MATS, "LEUCHTE_")
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    print("Geländerfeld", rl.tris(), "x", len(feld), "Planke", pl.tris(), "x", len(planke))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": feld,
               "reihen": {"PLANKE": {"len": 2.0, "platz": planke}},
               "einzeln": {"LEUCHTE": LAMPEN}, "licht": {"LEUCHTE": [0.65, 9.35, 0]}}, open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
