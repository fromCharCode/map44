"""BallsportARENA Dresden (Weißeritzstraße): Hülle und Handballhalle zum Betreten.
Aufruf: python ballsport.py <ausgabeordner>

Achsenkreuz wie in eishalle.py, im Spiel um 30,08 Grad gedreht bei (-320, -1016). Maße aus dem veröffentlichten Querschnitt und Text in Stadionwelt Inside 3/2017
(±0,00 = 111,80 m NHN), Fassade nach Fotos auf Wikimedia Commons, Dachaufbauten nach dem Luftbild. Angenommen: Lage von Treppe, Türen und Tresen im Foyer,
Nordfassade (keine Aufnahme gefunden).
"""
import json
import sys

import numpy as np

from eishalle import gelaender, fenster
from netz import Netz, eins, festkoerper, schreibe

A = -0.97                    # ±0,00 des Bauwerks
F = -0.72                    # Hallenboden: 25 cm höher als gebaut, sonst stieße das Gelände der Karte durch
S0, S1, T0, T1 = -26.0, 47.3, -40.8, 13.8
FM = (4.45, -13.5)           # Mitte des Spielfelds
HW, HO, HN, HS = -19.4, 28.3, -35.5, 8.5          # Innenraum auf Hallenhöhe
G = F + 4.985                # Umgang
ACHSEN = [-19.77, -14.37, -8.22, -2.07, 4.08, 10.23, 16.38, 22.53, 28.68, 33.83]
SILBER, WEISS, BETON = (0.72, 0.73, 0.745), (0.80, 0.80, 0.79), (0.58, 0.57, 0.545)
DUNKEL, STAHL, ERLE = (0.13, 0.13, 0.14), (0.66, 0.67, 0.68), (0.71, 0.53, 0.35)
SCHWARZ = (0.20, 0.20, 0.215)


def dachhoehe(s):
    return A + 14.0 + 3.2 * (s + 20.6) / 64.2


GLATT = (0.56, 0.55, 0.52)      # Stützen und Treppen: Beton ohne Schaltafelfugen (Schwelle in sport_innen.gdshader)
LAMPEN = np.array([(s, F + 10.4, FM[1] + k * 4.4) for s in ACHSEN[1:8] for k in range(-4, 5)])


def licht(P, N, zone):
    if zone == 2:            # Foyer
        return 0.46 - 0.14 * (N[:, 1] < -0.5)
    E = np.zeros(len(P))
    for q in LAMPEN:
        v = q - P
        r2 = (v * v).sum(1) + 0.4
        r = np.sqrt(r2)
        E += np.clip((v * N).sum(1) / r, 0, 1) * np.clip(v[:, 1] / r, 0, 1) ** 0.8 / r2
    E = E * 1.55 + 0.15 + 0.06 * (N[:, 1] < -0.3)
    rand = np.maximum(np.maximum(HW - P[:, 0], P[:, 0] - HO), np.maximum(HN - P[:, 2], P[:, 2] - HS))
    # Umgang hinter den Rängen: eigene Deckenleuchten, sonst stünden dunkler Boden und Sichtbeton dort fast schwarz
    oben = np.clip(rand / 1.5, 0, 1) * np.clip((P[:, 1] - G + 0.3) / 0.2, 0, 1) * np.clip((G + 5.0 - P[:, 1]) / 2.0, 0, 1)
    return E * (1 - 0.35 * np.clip(rand / 4, 0, 1)) + 0.20 * oben


def innen():
    n, g, sitze = Netz(licht), Netz(), []
    g.mat = "Klar"
    # Glasboden mit Leuchtlinien (Shader), rundum dunkler Randstreifen
    fl = 22.0
    q = np.linspace(-fl, fl, 12)
    n.viele([[(FM[0] + a, F, FM[1] + d), (FM[0] + b, F, FM[1] + d), (FM[0] + b, F, FM[1] + c), (FM[0] + a, F, FM[1] + c)] for a, b in zip(q, q[1:]) for c, d in zip(q, q[1:])], (0.10, 0.27, 0.50), 2,
            uv=[[(a, d), (b, d), (b, c), (a, c)] for a, b in zip(q, q[1:]) for c, d in zip(q, q[1:])], koll=True)
    for a, b, c, d in ((HW, HN, FM[0] - fl, HS), (FM[0] + fl, HN, HO, HS)):
        n.viele([[(a, F, d), (c, F, d), (c, F, b), (a, F, b)]], DUNKEL, 9, koll=True, teil=4.0)
    # Wände auf Hallenhöhe: Prallwand aus Holz, darüber Beton
    tuer = [(-9.6, -7.0), (15.9, 18.5)]          # offene Türen vom Foyer, zwischen Feld und Tribüne
    for o, u, l, loch in (((HW, HS), (0, -1), HS - HN, []), ((HO, HN), (0, 1), HS - HN, []), ((HW, HN), (1, 0), HO - HW, []), ((HO, HS), (-1, 0), HO - HW, [(HO - b, HO - a, F, F + 2.5) for a, b in tuer])):
        n.lochwand(o, u, l, F, F + 2.75, loch, ERLE, 8, teil=3.0, koll=True)
        n.lochwand(o, u, l, F + 2.75, G - 0.35, [], BETON, 3, teil=3.0, koll=True)
        n.lochwand(o, u, l, G - 0.35, G + 0.12, [], (0.30, 0.30, 0.31), 0, teil=4.0)
    # Handballtore, Fangnetze dahinter
    for e in (-1, 1):
        tor(n, g, FM[1] + e * 20.0, e)
        z = FM[1] + e * 21.75
        g.viele([[(FM[0] - 10, F, z), (FM[0] + 10, F, z), (FM[0] + 10, F + 7.5, z), (FM[0] - 10, F + 7.5, z)]], (0.75, 0.75, 0.74), 1, licht=0.7)
        # Randseile und Aufhängung am Dach
        for y in (F + 0.03, F + 7.5):
            n.rohr([(FM[0] - 10, y, z)], [(FM[0] + 10, y, z)], 0.012, (0.62, 0.62, 0.61), 15, n=5)
        for s in (-10, -5, 0, 5, 10):
            n.rohr([(FM[0] + s, F + (0.0 if abs(s) == 10 else 7.5), z)], [(FM[0] + s, dachhoehe(FM[0] + s) - 0.4, z)], 0.008, (0.62, 0.62, 0.61), 15, n=5)
    # Ausziehbare Tribünen West und Ost: 12 Reihen, 39 m lang, vier Aufgänge
    for vz, wand in ((-1, HW), (1, HO)):
        tribuene(n, vz, wand)
    # Umgang: Boden ringsum, Untersicht über dem Foyer kommt dort
    innenmass = (HW, HN, HO, HS)
    umgang = (0.24, 0.245, 0.26)
    loch = (24.0, 11.3, 32.2, 13.3)          # Treppe aus dem Foyer
    for a, b, c, d in ((HW - 1.9, T0 + 0.5, HO, HN), (HW, HS, loch[0], T1 - 0.5), (loch[0], HS, loch[2], loch[1]), (loch[2], HS, 35.6, T1 - 0.5), (HW - 1.9, HN, HW, T1 - 0.5), (HO, T0 + 0.5, 35.6, -33.0), (HO, 6.0, 35.6, HS), (-24.6, T0 + 0.5, HW - 1.9, -33.0), (-24.6, 6.0, HW - 1.9, T1 - 0.5)):
        n.viele([[(a, G, d), (c, G, d), (c, G, b), (a, G, b)]], umgang, 9, koll=True, teil=4.0)
    # Glasgeländer mit Edelstahlhandlauf am Rand der Halle
    ecken = [(HW, HN), (HO, HN), (HO, HS), (HW, HS), (HW, HN)]
    aufg = [t for t in AUFGANG]
    for (a, b), (c, d) in zip(ecken, ecken[1:]):
        L = np.hypot(c - a, d - b)
        u = np.array([c - a, d - b]) / L
        frei = [(abs(t - b) - 0.6, abs(t - b) + 0.6) for t in aufg] if a == c else []
        xs = [0.0] + sorted(v for f in frei for v in f) + [L]
        for x0, x1 in zip(xs[::2], xs[1::2]):
            k = max(1, int(round((x1 - x0) / 1.6)))
            for i in range(k):
                p, r = np.array([a, b]) + u * (x0 + (x1 - x0) * i / k + 0.03), np.array([a, b]) + u * (x0 + (x1 - x0) * (i + 1) / k - 0.03)
                g.viele([[(p[0], G + 0.05, p[1]), (r[0], G + 0.05, r[1]), (r[0], G + 1.0, r[1]), (p[0], G + 1.0, p[1])]], (0.9, 0.95, 0.96), 0, licht=0.6)
            p, r = np.array([a, b]) + u * x0, np.array([a, b]) + u * x1
            n.rohr([(p[0], G + 1.04, p[1])], [(r[0], G + 1.04, r[1])], 0.024, STAHL, 15, n=6)
            n.fest.append(np.array([(p[0], G, p[1]), (r[0], G, r[1]), (r[0], G + 1.0, r[1]), (p[0], G, p[1]), (r[0], G + 1.0, r[1]), (p[0], G + 1.0, p[1])]))
    # Oberrang Ost: neun Reihen auf 9,1 m
    th, tt = (9.1 - 4.985) / 9, (35.6 - 29.6) / 9
    t0, t1 = -33.0, 6.0
    n.viele([[(HO, G, t1), (29.6, G, t1), (29.6, G, t0), (HO, G, t0)]], umgang, 9, koll=True, teil=4.0)
    for i in range(9):
        x, y = 29.6 + tt * i, G + th * (i + 1)
        n.lochwand((x, t0), (0, 1), t1 - t0, y - th, y, [(t - t0 - 0.6, t - t0 + 0.6, 0, 99) for t in AUFGANG], (0.50, 0.49, 0.47), 3, koll=True, teil=4.0)
        ab = [t0] + [v for t in AUFGANG for v in (t - 0.6, t + 0.6)] + [t1]
        for a, b in zip(ab[::2], ab[1::2]):
            n.viele([[(x, y, b), (x + tt, y, b), (x + tt, y, a), (x, y, a)]], BETON, 3, koll=True, teil=4.0)
            k = int((b - a) / 0.5)
            for j in range(k):
                sitze.append((x + tt * 0.62, y, a + (j + 0.5) * (b - a) / k, float(np.pi / 2), 1, "O", 1))
        for t in AUFGANG:
            n.kasten((x, y - th, t - 0.6), (x + tt / 2, y - th / 2, t + 0.6), GLATT, 3, "yXzZ", koll=True)
            n.kasten((x + tt / 2, y - th, t - 0.6), (x + tt, y, t + 0.6), GLATT, 3, "yXzZ", koll=True)
    yo = G + 9 * th
    for z, vz in ((t0, 1), (t1, -1)):          # Seitenwangen
        w = [(29.6, G, z), (35.6, G, z), (35.6, yo + 1.0, z), (29.6, G + 1.0, z)]
        n.viele([w, w[::-1]], BETON, 3, koll=True, teil=3.0)
    # VIP-Ebene: verglaste Front hinter der letzten Reihe
    for a in np.arange(t0, t1 - 0.1, 3.25):
        n.viele([[(35.62, yo, a), (35.62, yo, a + 3.25), (35.62, yo + 2.9, a + 3.25), (35.62, yo + 2.9, a)]], (0.75, 0.66, 0.50), 12, licht=0.5, uv=[[0, 0], [3.25, 0], [3.25, 2.95], [0, 2.95]], koll=True)
        n.kasten((35.5, yo, a - 0.05), (35.62, yo + 2.9, a + 0.05), DUNKEL, 15, "yYX")
    n.lochwand((35.6, T0 + 0.5), (0, 1), T1 - T0 - 1, G, yo + 7.2, [(t0 - T0 - 0.5, t1 - T0 - 0.5, G, yo + 2.9)], (0.30, 0.30, 0.31), 10, teil=4.0, koll=True)
    # Oberrang West: drei Stufen in der Rundung, Kameraplattform
    for i in range(3):
        x, y = HW - 1.9 - 0.85 * i, G + 0.40 * (i + 1)
        n.lochwand((x, t1), (0, -1), t1 - t0, y - 0.4, y, [], (0.50, 0.49, 0.47), 3, koll=True, teil=4.0)
        n.viele([[(x - 0.85, y, t1), (x, y, t1), (x, y, t0), (x - 0.85, y, t0)]], BETON, 3, koll=True, teil=4.0)
        for z, vz in ((t0, -1), (t1, 1)):
            q = [(x - 0.85, G, z), (x, G, z), (x, y, z), (x - 0.85, y, z)]
            n.viele([q if vz > 0 else q[::-1]], BETON, 3, koll=True)
        k = int((t1 - t0) / 0.5)
        for j in range(k):
            z = t0 + (j + 0.5) * (t1 - t0) / k
            if abs(z - FM[1]) > 4.4 and min(abs(z - t) for t in AUFGANG) > 0.7:
                sitze.append((x - 0.5, y, z, float(-np.pi / 2), 1, "W", 1))
    n.kasten((-23.8, F + 7.45, FM[1] - 4), (-20.4, F + 7.6, FM[1] + 4), DUNKEL, 15, "")
    gelaender(n, [(-20.45, F + 7.6, FM[1] - 4), (-20.45, F + 7.6, FM[1] + 4)], 1.0, koll=False)
    for z in (-3.6, 3.6):
        n.kasten((-20.7, G, FM[1] + z - 0.1), (-20.5, F + 7.45, FM[1] + z + 0.1), DUNKEL, 15, "yY")
    huellen_innenseite(n)
    decke(n)
    foyer(n, g, tuer, loch)
    # Anzeigen an Nord- und Südwand über dem Umgang, Leuchtband am Spielfeldrand, Bänke, Kampfgericht
    for z, vz in ((HN - 0.30, 1), (HS + 0.30, -1)):
        a, b = FM[0] - vz * 2.9, FM[0] + vz * 2.9
        n.viele([[(a, F + 7.0, z), (b, F + 7.0, z), (b, F + 10.2, z), (a, F + 10.2, z)]], (0.05, 0.05, 0.06), 7, uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
        n.kasten((FM[0] - 3.0, F + 6.9, z - vz * 0.02), (FM[0] + 3.0, F + 10.3, z - vz * 0.18), DUNKEL, 15, "")
    x = FM[0] + 11.6
    n.lochwand((x, FM[1] - 20), (0, 1), 40.0, F + 0.04, F + 0.94, [], (0.05, 0.22, 0.62), 11, koll=True)
    n.kasten((x + 0.005, F, FM[1] - 20), (x + 0.14, F + 0.98, FM[1] + 20), DUNKEL, 15, "y", koll=True)
    for a, b in ((-11.5, -3.0), (3.0, 11.5)):
        n.kasten((FM[0] - 12.6, F + 0.42, FM[1] + a), (FM[0] - 12.2, F + 0.47, FM[1] + b), ERLE, 8, "", koll=True)
        for z in np.linspace(a + 0.4, b - 0.4, 5):
            n.kasten((FM[0] - 12.55, F, FM[1] + z - 0.03), (FM[0] - 12.25, F + 0.42, FM[1] + z + 0.03), STAHL, 15, "yY")
    n.kasten((FM[0] - 12.6, F, FM[1] - 1.8), (FM[0] - 11.9, F + 0.74, FM[1] + 1.8), (0.30, 0.31, 0.33), 14, "y", koll=True)
    return n, g, sitze


AUFGANG = [-27.5, -18.2, -8.8, 0.5]


def tribuene(n, vz, wand):
    t0, t1, th, tt = -33.0, 6.0, 0.385, 0.74
    ab = [t0] + [v for t in AUFGANG for v in (t - 0.6, t + 0.6)] + [t1]
    for i in range(12):
        x, y = wand - vz * (8.9 - tt * i), F + th * (i + 1)          # Vorderkante
        o, u = ((x, t0), (0, 1)) if vz > 0 else ((x, t1), (0, -1))
        loch = [((t - t0 if vz > 0 else t1 - t) - 0.6, (t - t0 if vz > 0 else t1 - t) + 0.6, -9, 99) for t in AUFGANG]
        n.lochwand(o, u, t1 - t0, y - th, y, loch, ERLE, 8, koll=True, teil=4.0)
        for a, b in zip(ab[::2], ab[1::2]):
            q = [(x, y, b), (x + vz * tt, y, b), (x + vz * tt, y, a), (x, y, a)]
            n.viele([q if vz > 0 else q[::-1]], (0.23, 0.23, 0.24), 9, koll=True, teil=4.0, ao=[1, 0.75, 0.75, 1] if vz > 0 else [1, 0.75, 0.75, 1])
            # Klappbank: Sitzbrett mit Blende
            n.kasten((x + vz * 0.22, y + 0.40, a + 0.04), (x + vz * 0.60, y + 0.45, b - 0.04), ERLE, 8, "")
            n.kasten((x + vz * 0.27, y, a + 0.10), (x + vz * 0.31, y + 0.40, b - 0.10), (0.60, 0.44, 0.29), 8, "yY")
        for t in AUFGANG:
            seite = "yxzZ" if vz < 0 else "yXzZ"
            n.kasten((x, y - th, t - 0.6), (x + vz * tt / 2, y - th / 2, t + 0.6), (0.23, 0.23, 0.24), 9, seite, koll=True)
            n.kasten((x + vz * tt / 2, y - th, t - 0.6), (x + vz * tt, y, t + 0.6), (0.23, 0.23, 0.24), 9, seite, koll=True)
            for d, h in ((0.0, y - th / 2), (tt / 2, y)):
                n.kasten((x + vz * d - 0.01 * vz, h - 0.02, t - 0.58), (x + vz * (d + 0.05), h + 0.006, t + 0.58), (0.80, 0.81, 0.82), 15, "y")
    # Rückseitiger Auftritt zum Umgang, Seitenverkleidung
    for z, r in ((t0, -1), (t1, 1)):
        for i in range(12):
            x, y = wand - vz * (8.9 - tt * i), F + th * (i + 1)
            q = [(x, F, z), (x + vz * tt, F, z), (x + vz * tt, y, z), (x, y, z)]
            n.viele([q if (vz > 0) == (r > 0) else q[::-1]], ERLE, 8, koll=True)
        gelaender(n, [(wand - vz * 8.8, F + th, z - r * 0.06), (wand - vz * 0.1, G, z - r * 0.06)], 1.0, pfosten=1.5)
    n.viele([[(wand - vz * 0.03, F + 12 * th, t0), (wand - vz * 0.03, F + 12 * th, t1), (wand - vz * 0.03, G, t1), (wand - vz * 0.03, G, t0)][::1 if vz > 0 else -1]], ERLE, 8, koll=True)


def tor(n, g, t, e):
    """Handballtor 3 x 2 m, Pfosten 8 cm rot-weiß"""
    c = FM[0]
    b = 1.5 + 0.04
    for vz in (-1, 1):
        for i in range(10):
            n.kasten((c + vz * b - 0.04, F + 0.208 * i, t - 0.04), (c + vz * b + 0.04, F + 0.208 * (i + 1), t + 0.04), (0.74, 0.08, 0.07) if i % 2 else (0.88, 0.88, 0.87), 14, "yY")
    for i in range(15):
        n.kasten((c - b - 0.04 + (2 * b + 0.08) / 15 * i, F + 2.0, t - 0.04), (c - b - 0.04 + (2 * b + 0.08) / 15 * (i + 1), F + 2.08, t + 0.04), (0.88, 0.88, 0.87) if i % 2 else (0.74, 0.08, 0.07), 14, "xX")
    o, u = 0.8, 1.05
    p = [(c - b, F + 2.04, t), (c + b, F + 2.04, t), (c + b, F + 2.0, t + e * o), (c - b, F + 2.0, t + e * o), (c + b, F + 0.03, t + e * u), (c - b, F + 0.03, t + e * u), (c - b, F + 0.03, t), (c + b, F + 0.03, t)]
    g.viele([[p[0], p[1], p[2], p[3]], [p[3], p[2], p[4], p[5]], [p[0], p[3], p[5], p[6]], [p[1], p[2], p[4], p[7]]], (0.90, 0.90, 0.88), 2, licht=0.9)
    n.rohr([p[0], p[1], p[3], p[2], p[6], p[7], p[5], p[3]], [p[3], p[2], p[5], p[4], p[5], p[4], p[4], p[2]], 0.02, STAHL, 15, n=5)
    for q in ([p[5], p[4], p[2], p[3]], [p[6], p[5], p[3], p[0]], [p[4], p[7], p[1], p[2]]):
        n.fest.append(np.array([q[0], q[1], q[2], q[0], q[2], q[3]]))


def profil_west(r, k=14):
    """Halbkreis der Westseite von unten nach oben"""
    w = np.linspace(-np.pi / 2, np.pi / 2, k + 1)
    return np.c_[-20.6 - r * np.cos(w), A + 8.6 + r * np.sin(w)]


def huellen_innenseite(n):
    """Gewölbte Westwand, Nord- und Südwand von innen, Stützen am Umgang"""
    p = profil_west(5.0)
    z0, z1 = T0 + 0.5, T1 - 0.5
    p = p[p[:, 1] > G + 1.1]
    p = np.vstack([[p[0][0], G], p])
    zs = np.linspace(z0, z1, 12)
    Q = [[(a[0], a[1], c), (b[0], b[1], c), (b[0], b[1], d), (a[0], a[1], d)] for a, b in zip(p, p[1:]) for c, d in zip(zs, zs[1:])]
    n.viele([q if np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1]))[0] > 0 or (q[0][1] > 10 and np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1]))[1] < 0) else q[::-1] for q in Q], (0.32, 0.32, 0.33), 10, koll=True)
    for z, vz in ((z0, 1), (z1, -1)):
        xs = np.linspace(-26.2, 35.6, 14)
        for a, b in zip(xs, xs[1:]):
            y = min(dachhoehe(a), dachhoehe(b)) - 0.4
            u = [(a, G, z), (b, G, z), (b, G + 4.2, z), (a, G + 4.2, z)]
            o = [(a, G + 4.2, z), (b, G + 4.2, z), (b, dachhoehe(b) - 0.4, z), (a, dachhoehe(a) - 0.4, z)]
            n.viele([u if vz > 0 else u[::-1]], BETON, 3, koll=True, teil=3.5)
            n.viele([o if vz > 0 else o[::-1]], (0.62, 0.62, 0.61), 10, koll=True, teil=3.5)
    for s in ACHSEN[:9]:
        for z in (HN - 0.75, HS + 0.75):
            n.rohr([(s, G, z)], [(s, dachhoehe(s) - 3.6, z)], 0.26, BETON, 3, n=12, teil=3.0)
            n.kasten((s - 0.22, F, z - 0.22), (s + 0.22, G, z + 0.22), GLATT, 3, "yY", koll=True)
            n.fest.append(np.array([(s - 0.2, G, z), (s + 0.2, G, z), (s + 0.2, G + 2.5, z), (s, G, z - 0.2), (s, G, z + 0.2), (s, G + 2.5, z + 0.2)]))


def decke(n):
    """Schwarzes Lochtrapezblech, Stahlfachwerke quer über das Feld, heller Mittelträger, Traversen mit Strahlern"""
    z0, z1 = T0 + 0.5, T1 - 0.5
    xs, zs = np.linspace(-20.6, 35.6, 10), np.linspace(z0, z1, 10)
    y = lambda s: dachhoehe(s) - 0.4
    n.viele([[(a, y(a), c), (b, y(b), c), (b, y(b), d), (a, y(a), d)] for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:])], SCHWARZ, 4, licht=0.26, koll=True)
    m = 14
    z = np.linspace(HN - 0.75, HS + 0.75, m + 1)
    l = 0.30
    for s in ACHSEN:
        o, u = y(s) - 0.15, y(s) - 3.35
        n.balken([(s, o, z0)], [(s, o, z1)], 0.28, 0.24, SCHWARZ, 15, licht=l)
        n.balken([(s, u, z[0])], [(s, u, z[-1])], 0.26, 0.24, SCHWARZ, 15, licht=l)
        p = [(s, o if i % 2 == 0 else u, z[i]) for i in range(m)]
        q = [(s, u if i % 2 == 0 else o, z[i + 1]) for i in range(m)]
        n.balken(p, q, 0.14, 0.14, SCHWARZ, 15, licht=l)
        n.balken([(s, u, z[i]) for i in range(0, m + 1, 2)], [(s, o, z[i]) for i in range(0, m + 1, 2)], 0.10, 0.10, SCHWARZ, 15, licht=l)
    for a in np.linspace(z0 + 3, z1 - 3, 13):
        n.balken([(-20.4, y(-20.4) - 0.12, a)], [(35.4, y(35.4) - 0.12, a)], 0.12, 0.22, SCHWARZ, 15, licht=0.24)
    s = 4.08
    n.kasten((s - 0.35, y(s) - 4.05, z0 + 2), (s + 0.35, y(s) - 3.5, z1 - 2), (0.80, 0.79, 0.76), 13, "", licht=0.62)
    # Lüftungsrohre und Lautsprecher
    for a in (-11.3, 19.4):
        n.rohr([(a, y(a) - 1.5, z0 + 1)], [(a, y(a) - 1.5, z1 - 1)], 0.42, (0.24, 0.24, 0.255), 15, n=12, licht=0.32)
    for a in (-6.5, 15.0):
        for z_ in (-26.0, -13.5, -1.0):
            n.kasten((a - 0.3, F + 9.1, z_ - 0.3), (a + 0.3, F + 10.1, z_ + 0.3), DUNKEL, 14, "", licht=0.5)
            n.balken([(a, F + 10.1, z_)], [(a, y(a) - 3.4, z_)], 0.03, 0.03, DUNKEL, 15)
    for s, h, t in LAMPEN:
        n.kasten((s - 0.70, h, t - 0.17), (s + 0.70, h + 0.12, t + 0.17), DUNKEL, 15, "y", licht=0.4)
        n.viele([[(s - 0.68, h - 0.01, t - 0.15), (s + 0.68, h - 0.01, t - 0.15), (s + 0.68, h - 0.01, t + 0.15), (s - 0.68, h - 0.01, t + 0.15)]], (1.0, 0.985, 0.96), 6, licht=2.4)
        n.balken([(s, h + 0.12, t)], [(s, y(s) - 3.4, t)], 0.03, 0.03, DUNKEL, 15)


EIN = (10.0, 22.0)           # Glasfront des Haupteingangs
TOR = [(12.4, 14.0), (18.0, 19.6)]


def foyer(n, g, tuer, loch):
    n.zone = 2
    s0, s1, t0, t1, de = -18.8, 40.0, HS + 0.3, T1 - 0.6, G - 0.35
    boden, putz, tuerkis = (0.30, 0.295, 0.29), (0.76, 0.76, 0.75), (0.42, 0.68, 0.74)
    n.viele([[(s0, F, t1), (s1, F, t1), (s1, F, t0), (s0, F, t0)]] + [[(a, F, t0), (b, F, t0), (b, F, HS), (a, F, HS)] for a, b in tuer], boden, 9, koll=True, teil=3.0)
    for a, b, c, d in ((s0, t0, s1, loch[1]), (s0, loch[1], loch[0], t1), (loch[2], loch[1], s1, t1), (loch[0], loch[3], loch[2], t1 + 0.01)):
        if d > b:
            n.viele([[(a, de, b), (c, de, b), (c, de, d), (a, de, d)]], (0.80, 0.80, 0.79), 10, koll=True, teil=3.0)
    n.wand((s0, t1), (0, -1), t1 - t0, F, de, [], putz, 13, koll=True, teil=3.0)
    n.wand((s1, t0), (0, 1), t1 - t0, F, de, [], tuerkis, 13, koll=True, teil=3.0)
    n.wand((s0, t0), (1, 0), s1 - s0, F, de, [(a - s0, b - s0, F, F + 2.5) for a, b in tuer], putz, 13, koll=True, teil=3.0)
    n.wand((s1, t1), (-1, 0), s1 - s0, F, de, [(s1 - EIN[1], s1 - EIN[0], F, F + 3.1)], putz, 13, koll=True, teil=3.0)
    for a, b in tuer:          # Leibung und offene Flügel
        for s, vz in ((a, 1), (b, -1)):
            q = [(s, F, HS), (s, F, t0), (s, F + 2.5, t0), (s, F + 2.5, HS)]
            n.viele([q[::-1] if vz > 0 else q], (0.35, 0.36, 0.38), 0, koll=True)
            n.kasten((s - vz * 0.04, F + 0.02, t0 + 0.02), (s - vz * 1.25, F + 2.45, t0 + 0.07), ERLE, 8, "", koll=False)
        n.viele([[(a, F + 2.5, HS), (b, F + 2.5, HS), (b, F + 2.5, t0), (a, F + 2.5, t0)]], (0.35, 0.36, 0.38), 0)
    # Treppe nach Osten hinauf
    k = 28
    for i in range(k):
        a, b = loch[0] + (loch[2] - loch[0]) * i / k, loch[0] + (loch[2] - loch[0]) * (i + 1) / k
        y = F + (G - F) * (i + 1) / k
        n.kasten((a, max(F, y - 0.9), loch[1] + 0.08), (b, y, loch[3] - 0.1), GLATT, 3, "X", koll=True)
    for z in (loch[1] + 0.08, loch[3] - 0.1):
        gelaender(n, [(loch[0], F + 0.1, z), (loch[2], G, z)], 0.95, koll=z < 12)
    n.zone = 0
    gelaender(n, [(loch[2] - 0.6, G, loch[1]), (loch[0], G, loch[1]), (loch[0], G, loch[3])], 1.0)
    n.lochwand((loch[0], loch[1]), (1, 0), loch[2] - loch[0], de, G, [], BETON, 3)
    n.lochwand((loch[0], loch[3]), (0, -1), loch[3] - loch[1], de, G, [], BETON, 3)
    n.zone = 2
    # weißer Tresen mit abgerundeter Kante, Rückwand türkis mit Regalen
    n.kasten((-4.0, F, t0 + 0.9), (6.0, F + 1.08, t0 + 1.5), (0.82, 0.82, 0.81), 14, "y", koll=True)
    n.kasten((-4.15, F + 1.08, t0 + 0.8), (6.15, F + 1.14, t0 + 1.62), (0.84, 0.84, 0.83), 14, "")
    n.wand((-4.0, t0 + 0.02), (1, 0), 10.0, F, de, [], tuerkis, 13, teil=3.0)
    for h in (1.35, 1.75, 2.15):
        n.kasten((-3.4, F + h, t0 + 0.02), (5.4, F + h + 0.04, t0 + 0.28), (0.84, 0.84, 0.83), 14, "")
    for s in np.arange(-16.0, 39.0, 4.0):
        if loch[0] - 1 < s < loch[2] + 1:
            continue
        w = np.linspace(0, 2 * np.pi, 13)
        m = (s, 11.0)
        p = [(m[0] + 0.45 * np.cos(x), m[1] + 0.45 * np.sin(x)) for x in w[:-1]]
        n.prisma(p, de - 0.12, de - 0.01, (1.0, 0.95, 0.86), 6, oben=False, unten=True, licht=0.8)
    # Glasfront von innen
    glasfront(n, t1, False)
    n.zone = 0


def glasfront(n, z, aussen):
    """Haupteingang: Pfosten-Riegel-Front mit zwei offenen Doppeltüren"""
    h = F + 3.1
    glas = 10
    ab = [EIN[0]] + [v for t in TOR for v in t] + [EIN[1]]
    if aussen:
        for a, b in zip(ab[::2], ab[1::2]):
            n.viele([[(a, F, z), (b, F, z), (b, h, z), (a, h, z)]], (0.05, 0.06, 0.065), glas, koll=True)
        for a, b in TOR:
            n.viele([[(a, F + 2.35, z), (b, F + 2.35, z), (b, h, z), (a, h, z)]], (0.05, 0.06, 0.065), glas)
            for s, vz in ((a, 1), (b, -1)):
                n.kasten((s - 0.02, F + 0.02, z - 0.80), (s + 0.02, F + 2.3, z - 0.02), (0.05, 0.06, 0.065), glas, "y", koll=True)
        for s in list(np.arange(EIN[0], EIN[1] + 0.1, 1.5)) + [v for t in TOR for v in t]:
            if any(a + 0.05 < s < b - 0.05 for a, b in TOR):
                continue
            n.kasten((s - 0.03, F, z - 0.10), (s + 0.03, h, z + 0.05), (0.09, 0.09, 0.10), 0, "yY")
        n.kasten((EIN[0], F + 2.32, z - 0.10), (EIN[1], F + 2.39, z + 0.05), (0.09, 0.09, 0.10), 0, "")
    else:
        for a, b in zip(ab[::2], ab[1::2]):
            n.viele([[(b, F, z - 0.02), (a, F, z - 0.02), (a, h, z - 0.02), (b, h, z - 0.02)]], (0.20, 0.24, 0.27), 14, licht=0.35)
        for a, b in TOR:
            n.viele([[(b, F + 2.35, z - 0.02), (a, F + 2.35, z - 0.02), (a, h, z - 0.02), (b, h, z - 0.02)]], (0.20, 0.24, 0.27), 14, licht=0.35)


# --- Hülle -------------------------------------------------------------------------------------------------------------------------
def umriss(k_w=14, k_o=8):
    """Querschnitt der Haut von der Unterkante West über das Dach bis zum Fuß im Osten"""
    w = profil_west(5.4, k_w)
    a0 = np.arctan2(17.2 - 13.5, 0.0)
    fuss = np.array([42.6, A - 0.6])
    mo = np.array([43.6, A + 13.5])
    # Tangente vom Fuß an den Kreis (Radius 3,7)
    d = fuss - mo
    L, r = np.linalg.norm(d), 3.7
    b = np.arctan2(d[1], d[0]) + np.arccos(r / L)
    b = b - 2 * np.pi if b > np.pi / 2 else b
    o = np.linspace(np.pi / 2, b, k_o + 1)
    ost = np.c_[mo[0] + r * np.cos(o), mo[1] + r * np.sin(o)]
    return w, ost, fuss


def huelle(fein):
    n = Netz()
    n.mat = "Huelle"
    k = Netz()
    k.mat = "Klar"
    w, ost, fuss = umriss(14 if fein else 7, 8 if fein else 4)
    # Haut: Westrundung, Dach, Ostrundung, geneigte Ostwand
    def bahn(p, farbe, art, glatt=True, **kw):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        nn = np.array([[-(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])[1], (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])[0]] for i in range(len(p))])
        nn = eins(nn)
        Q, U, G_ = [], [], []
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            Q.append([(a[0], a[1], T1), (b[0], b[1], T1), (b[0], b[1], T0), (a[0], a[1], T0)])
            U.append([(T1, l[i]), (T1, l[i + 1]), (T0, l[i + 1]), (T0, l[i])])
            G_.append([(*nn[i], 0), (*nn[i + 1], 0), (*nn[i + 1], 0), (*nn[i], 0)])
        G_ = np.array(G_)
        f = np.cross(np.subtract(Q[0][2], Q[0][0]), np.subtract(Q[0][3], Q[0][1]))
        if f @ G_[0].mean(0) < 0:
            Q, U, G_ = [q[::-1] for q in Q], [u[::-1] for u in U], G_[:, ::-1]
        n.viele(Q, farbe, art, uv=U, glatt=G_ if glatt else None, koll=True, **kw)
    bahn(w, SILBER, 6)
    bahn(np.array([w[-1], [11.5, dachhoehe(11.5)], [43.6, A + 17.2]]), (0.74, 0.75, 0.76), 1, glatt=False)
    bahn(ost, SILBER, 6)
    # Ostwand mit zwei Fensterbändern und schrägen Öffnungen im Erdgeschoss
    ob, un = ost[-1], fuss
    def ow(y):
        return un[0] + (ob[0] - un[0]) * (y - un[1]) / (ob[1] - un[1])
    streifen = [(9.35, 10.95, [(-9.0, -5.8), (-13.5, 6.0 - 40)]), (5.55, 7.05, [(-9.5, 6.5), (-36.0, -12.5)]), (0.35, 2.65, [(-1.5, 9.5), (-34.0, -4.5)])]
    fen = {9.35: [(8.0, 11.0), (-34.0, 4.0)], 5.55: [(7.0, 11.0), (-34.0, 3.0)], 0.35: [(6.5, 10.5), (-8.0, 4.0), (-34.0, -11.0)]}
    ys = [un[1]] + sorted(v for a, b, _ in streifen for v in (A + a, A + b)) + [ob[1]]
    for y0, y1 in zip(ys, ys[1:]):
        band = next((f for a, f in fen.items() if abs(A + a - y0) < 0.01), [])
        z = [T0] + sorted(v for f in band for v in f) + [T1]
        for i, (a, b) in enumerate(zip(z, z[1:])):
            q = [(ow(y0), y0, b), (ow(y0), y0, a), (ow(y1), y1, a), (ow(y1), y1, b)]
            if band and i % 2 == 1:
                fensterschraeg(n, a, b, y0, y1, ow)
            else:
                n.viele([q], SILBER, 4, uv=[(-b, y0), (-a, y0), (-a, y1), (-b, y1)], koll=True)
    # Süd- und Nordwand: Tafeln mit Öffnungen, oben und seitlich vom Querschnitt begrenzt
    giebel(n, T1, 1, w, ost, fuss)
    giebel(n, T0, -1, w, ost, fuss)
    # Untersicht der Westrundung und Erdgeschoss darunter
    n.viele([[(-20.6, A + 3.2, T0), (EIN[0], A + 3.2, T0 + 0.0), (EIN[0], A + 3.2, T0 + 1.0), (-20.6, A + 3.2, T0 + 1.0)], [(-20.6, A + 3.2, T1 - 1.0), (EIN[0], A + 3.2, T1 - 1.0), (EIN[0], A + 3.2, T1), (-20.6, A + 3.2, T1)],
             [(-20.6, A + 3.2, T0), (-19.4, A + 3.2, T0), (-19.4, A + 3.2, T1), (-20.6, A + 3.2, T1)]], (0.62, 0.63, 0.64), 0)
    eg = (0.36, 0.37, 0.38)
    n.lochwand((-19.4, T1 - 1.0), (1, 0), EIN[0] + 19.4, A - 1.0, A + 3.2, [], eg, 5, koll=True)
    n.lochwand((-19.4, T0), (0, 1), T1 - T0 - 1.0, A - 1.5, A + 3.2, [], eg, 5, koll=True)
    n.lochwand((EIN[0], T0 + 1.0), (-1, 0), EIN[0] + 19.4, A - 1.5, A + 3.2, [], eg, 5, koll=True)
    n.viele([[(EIN[0], A - 1.5, T0 + 1.0), (EIN[0], A - 1.5, T0), (EIN[0], A + 3.2, T0), (EIN[0], A + 3.2, T0 + 1.0)][::-1]], SILBER, 4)
    for a, b in ((-15.0, -12.0), (-9.0, -4.5), (2.0, 6.5)):
        n.viele([[(a, A + 0.2, T1 - 0.98), (b, A + 0.2, T1 - 0.98), (b, A + 2.6, T1 - 0.98), (a, A + 2.6, T1 - 0.98)]], (0.05, 0.06, 0.065), 10)
    # Eingangsfront 0,6 m tief, Vordach, Vorplatz auf Türhöhe
    z = T1 - 0.6
    glasfront(n, z, True)
    h = F + 3.1
    n.viele([[(EIN[0], h, z), (EIN[1], h, z), (EIN[1], h, T1), (EIN[0], h, T1)]], WEISS, 11, licht=0.8)
    n.viele([[(EIN[1], F - 1, z), (EIN[1], F - 1, T1), (EIN[1], h, T1), (EIN[1], h, z)]], SILBER, 4, koll=True)
    n.viele([[(EIN[0], F - 1, T1), (EIN[0], F - 1, z), (EIN[0], h, z), (EIN[0], h, T1)][::1]], SILBER, 4, koll=True)
    n.kasten((7.5, A + 3.35, T1 - 0.1), (27.0, A + 3.65, T1 + 2.6), (0.78, 0.78, 0.77), 0, "z", koll=True)
    n.viele([[(7.6, A + 3.34, T1), (26.9, A + 3.34, T1), (26.9, A + 3.34, T1 + 2.5), (7.6, A + 3.34, T1 + 2.5)]], WEISS, 11, licht=0.9)
    pl = (0.60, 0.59, 0.565)
    v = [(8.0, T1 - 0.66), (27.0, T1 - 0.66), (27.0, T1 + 3.4), (8.0, T1 + 3.4)]
    n.viele([[(v[3][0], F, v[3][1]), (v[2][0], F, v[2][1]), (v[1][0], F, v[1][1]), (v[0][0], F, v[0][1])],
             [(6.0, A - 0.12, T1 + 6.6), (29.0, A - 0.12, T1 + 6.6), (27.0, F, T1 + 3.4), (8.0, F, T1 + 3.4)],
             [(27.0, F, T1 + 3.4), (29.0, A - 0.12, T1 + 6.6), (29.0, A - 0.12, T1), (27.0, F, T1)],
             [(6.0, A - 0.12, T1), (6.0, A - 0.12, T1 + 6.6), (8.0, F, T1 + 3.4), (8.0, F, T1)]], pl, 8, koll=True)
    # Dachaufbauten nach dem Luftbild
    dh = dachhoehe
    for i in range(8):
        s, t = -13.0 + 13.5 * (i % 4), (-30.0 if i < 4 else 3.0)
        if fein:
            n.rohr([(s, dh(s) - 0.2, t)], [(s, dh(s) + 0.75, t)], 0.55, (0.72, 0.73, 0.74), 0, n=10, deckel=True)
        else:
            n.kasten((s - 0.5, dh(s) - 0.2, t - 0.5), (s + 0.5, dh(s) + 0.75, t + 0.5), (0.72, 0.73, 0.74), 0, "y")
    for s in (-7.0, 6.0, 19.0):
        for t in (-21.0, -6.0):
            n.kasten((s - 0.9, dh(s) - 0.2, t - 0.9), (s + 0.9, dh(s) + 0.45, t + 0.9), (0.82, 0.84, 0.86), 7, "y")
    for t0, t1 in ((-33.0, -22.0), (-7.0, 5.0)):
        n.kasten((33.0, dh(33) - 0.2, t0), (40.0, dh(40) + 1.0, t1), (0.55, 0.56, 0.57), 12, "y")
    if fein:
        n.rohr([(43.6, A + 17.1, T1 - 1.0), (-20.6, A + 13.9, T1 - 1.0)], [(43.6, A + 20.2, T1 - 1.0), (-20.6, A + 16.4, T1 - 1.0)], 0.02, STAHL, 0, n=4)
    return n, k


def zu(q, r):
    """Eckenfolge so, dass die Vorderseite nach r zeigt"""
    p = np.array(q, float)
    return q if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), r) > 0 else q[::-1]


def fensterschraeg(n, a, b, y0, y1, ow):
    m = max(1, int(round((b - a) / 1.55)))
    Q, V, C = [], [], []
    rng = np.random.default_rng(int(abs(a) * 10 + y0 * 7) % 1000)
    w = (b - a) / m
    h = np.hypot(y1 - y0, ow(y1) - ow(y0))
    z = 0.5
    for i in range(m):
        t1, t0 = b - i * w, b - (i + 1) * w
        d = 0.10
        Q.append([(ow(y0) - d, y0, t1), (ow(y0) - d, y0, t0), (ow(y1) - d, y1, t0), (ow(y1) - d, y1, t1)])
        r = i % 3
        x = (r - 1.5) * w
        V.append([(x, -h), (x + w, -h), (x + w, 0), (x, 0)])
        if r == 0:
            z = rng.uniform()
        C.append((0.7, (2 if y0 < A + 2 else 0) / 16, z, min(1.5 * w / 8, 1)))
        n.balken([(ow(y0) - 0.05, y0, t1)], [(ow(y1) - 0.05, y1, t1)], 0.07, 0.10, (0.16, 0.165, 0.175), 0)
    for y, s in ((y0, 1), (y1, -1)):          # Leibung oben und unten
        q = [(ow(y), y, b), (ow(y), y, a), (ow(y) - 0.12, y, a), (ow(y) - 0.12, y, b)]
        n.viele([q if s > 0 else q[::-1]], SILBER, 0)
    for t, r in ((a, 1), (b, -1)):            # und an den Seiten
        n.viele([zu([(ow(y0), y0, t), (ow(y1), y1, t), (ow(y1) - 0.12, y1, t), (ow(y0) - 0.12, y0, t)], (0, 0, r))], SILBER, 0)
    n.roh("Fenster", Q, C, V)


def giebel(n, z, vz, w, ost, fuss):
    """Süd- (vz 1) und Nordwand (vz -1): in senkrechte Streifen zerlegt, damit Rundungen und Öffnungen aufgehen"""
    unten_ab = EIN[0]          # westlich davon beginnt die Haut erst bei +3,2
    un = lambda s: A + 3.2 if s < unten_ab else (F + 3.1 if vz > 0 and s < EIN[1] else A - 0.6)
    spitze = int(ost[:, 0].argmax())
    ob_s, ob_y = np.r_[w[len(w) // 2:][:, 0], ost[:spitze + 1, 0]], np.r_[w[len(w) // 2:][:, 1], ost[:spitze + 1, 1]]
    ub = ost[spitze:][::-1]          # Unterseite der Ostrundung vom Ansatz der geneigten Wand bis zum größten s
    i = np.argsort(ob_s, kind="stable")
    oben = lambda s: float(np.interp(s, ob_s[i], ob_y[i]))
    wu = w[:len(w) // 2 + 1][::-1]
    west_unten = lambda s: float(np.interp(s, wu[:, 0], wu[:, 1]))
    ot = ost[-1]

    def ost_unten(s):
        if s <= fuss[0]:
            return -99
        return fuss[1] + (ot[1] - fuss[1]) * (s - fuss[0]) / (ot[0] - fuss[0]) if s <= ot[0] else float(np.interp(s, ub[:, 0], ub[:, 1]))
    fenst = [(-12.0, 19.0, 5.3, 8.2, "grau"), (24.5, 40.0, 5.6, 6.95, "glas"), (26.5, 42.0, 9.55, 10.95, "glas"), (36.5, 41.0, 13.3, 14.3, "gitter"), (9.5, 14.5, 9.0, 9.9, "gitter")]
    if vz < 0:
        fenst = [(24.5, 40.0, 5.6, 6.95, "glas"), (26.5, 42.0, 9.55, 10.95, "glas")]
    s = sorted({*np.round(w[:, 0], 4), *np.round(ost[:, 0], 4), fuss[0], unten_ab, EIN[1], *(v for f in fenst for v in f[:2]), 0.0})
    Q = []
    for a, b in zip(s, s[1:]):
        if b - a < 1e-3:
            continue
        m = (a + b) / 2
        def u(x):
            y = un(m)
            if x < -20.6:
                y = west_unten(x)
            return max(y, ost_unten(x)) if m > fuss[0] else y
        y = [(u(a), u(b))]
        for f in sorted((f for f in fenst if f[0] <= m <= f[1]), key=lambda f: f[2]):
            y += [(A + f[2],) * 2, (A + f[3],) * 2]
        y.append((oben(a), oben(b)))
        for c, d in zip(y[::2], y[1::2]):
            q = [(a, c[0], z), (b, c[1], z), (b, d[1], z), (a, d[0], z)]
            Q.append(q if vz > 0 else q[::-1])
    n.viele(Q, SILBER, 4, koll=True)
    for a, b, c, d, art in fenst:
        zi, c1, d1 = z - vz * 0.14, A + c, A + d              # Leibungen, sonst stünde um jede Öffnung ein Spalt offen
        n.viele([zu([(a, y, z), (b, y, z), (b, y, zi), (a, y, zi)], (0, r, 0)) for y, r in ((c1, 1), (d1, -1))]
                + [zu([(x, c1, z), (x, d1, z), (x, d1, zi), (x, c1, zi)], (r, 0, 0)) for x, r in ((a, 1), (b, -1))], SILBER, 0)
        o, u = ((a, z - vz * 0.12), (1, 0)) if vz > 0 else ((b, z - vz * 0.12), (-1, 0))
        if art == "glas":
            fenster(n, o, u, b - a, A + c, A + d, 1.55, 0 / 16)
        else:
            m = int(round((b - a) / 1.24))
            n.lochwand(o, u, b - a, A + c, A + d, [], (0.27, 0.285, 0.30) if art == "grau" else (0.60, 0.61, 0.62), 0 if art == "grau" else 12)
            if art == "grau":
                x = np.linspace(a, b, m + 1)
                n.balken([(v, A + c, z - vz * 0.10) for v in x], [(v, A + d, z - vz * 0.10) for v in x], 0.05, 0.05, (0.20, 0.21, 0.22), 0)
        for y, vy in ((A + c, 1), (A + d, -1)):
            q = [(a, y, z), (b, y, z), (b, y, z - vz * 0.12), (a, y, z - vz * 0.12)]
            n.viele([q if (vy > 0) == (vz > 0) else q[::-1]], SILBER, 0)


if __name__ == "__main__":
    aus = sys.argv[1]
    i, g, sitze = innen()
    h, hk = huelle(True)
    f, _ = huelle(False)
    fest = Netz()
    fest.fest = i.fest + g.fest + h.fest
    i.dazu(g)
    h.dazu(hk)
    schreibe(aus + "/ballsport.glb", {"innen": i, "nah": h, "fern": f, "kollision": festkoerper(fest)})
    P = np.array([s[:3] for s in sitze]) + [0, 0.5, 0]
    l = licht(P, np.tile([0.0, 1, 0], (len(P), 1)), 0)
    json.dump({"sitze": [[round(v, 3) for v in s[:4]] + [s[4], "OSWNE".index(s[5]), s[6], round(float(x), 3)] for s, x in zip(sitze, l)]}, open(aus + "/ballsport_sitze.json", "w"), separators=(",", ":"))
    print("Sitze", len(sitze), "Kollision", sum(len(p) for p in fest.fest) // 3)
