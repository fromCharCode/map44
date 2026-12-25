"""Sitzstufen am Königsufer vor der Elbfront des Finanzministeriums: flacher Bogen aus 15 Reihen, vier Treppenläufe, unten ein Podest.

Belegt: Mittelpunkt, Halbmesser und Höhen aus dem Geländemodell (Kreis auf 5 cm genau eingepasst), Reihen, Treppen und Podest aus dem Luftbild.
Angenommen: Steinkante mit Kiesbelag je Reihe, Zwischenstufen der Treppen. Weggelassen: die braunen Leisten am Fuß der äußeren Felder, deren Art
das Luftbild nicht erkennen lässt, sowie Leinwand und Zuschauerbau der Filmnächte, die nur im Sommer stehen.
"""
from brunnenlib import k
import math
import numpy as np
from lmlib import *
import lmlib

X, Z = 1010.0, -606.0
CX, CZ = 1006.0 - X, -505.0 - Z                            # Mittelpunkt der Bögen
N, R0, TIEF, HOCH, H0 = 15, 97.55, 1.12, .345, -3.61       # Reihen, vorderste Kante, Auftritt, Steigung, Höhe der ersten Reihe
PODEST = (95.40, -3.80)
LAEUFE = (((974.5, -597.0), (972.8, -614.0)), ((995.5, -602.0), (993.5, -618.5)), ((1028.0, -600.8), (1030.2, -617.5)), ((1047.8, -594.5), (1051.0, -609.8)))
HALB = 1.1
KA, KI, TR = 'NstBrunnen', 'Kies', 'NstGranitHell'
INFO = {"file": 'koenigsufer_stufen.glb', "x": X, "z": Z, "yaw": 0.0, "y": 0.0, "teilhoehe": 60.0, "zelle": 60.0, "boden": -3.9, "flut": .75, "glied": .06, "grobfig": 900,
        "notes": 'Sitzstufen am Königsufer. Lage und Höhen aus Geländemodell und Luftbild.'}
ANSICHTEN = {'ufer': ((990, -2.6, -560), (1010, -1, -606), 50, (215, 40)), 'oben': ((960, 9, -640), (1010, -2, -603), 55, (215, 40)), 'nah': ((1020, -2.4, -590), (1006, -1.6, -606), 60, (215, 40))}


def ort(r, w):
    return CX + r * math.sin(w), CZ - r * math.cos(w)


def winkel(i, r):
    """Winkel der Achse des Treppenlaufs i beim Halbmesser r"""
    P = [(math.hypot(x - X - CX, z - Z - CZ), math.atan2(x - X - CX, CZ - z + Z)) for x, z in LAEUFE[i]]
    (r0, a0), (r1, a1) = P
    return a0 + (a1 - a0) * (r - r0) / (r1 - r0)


def bogen(r, a, b, n):
    return [ort(r, w) for w in np.linspace(a, b, n)]


def grenzen(r):
    return winkel(0, r) - HALB / r, winkel(3, r) + HALB / r


def reihen(g):
    n = 13 if lmlib.GROB else 34
    for i in range(N):
        r, h = R0 + TIEF * i, H0 + HOCH * i
        P = bogen(r, *grenzen(r), n)
        al = .30 + .10 * math.sin(i * 2.7)
        g.sweep(KA, P, [(0, h - HOCH - .10), (0, h - .02), (-.02, h), (-.42, h)], caps=not lmlib.GROB, **k(al, 1))
        g.sweep(KI, P, [(-.42, h - .012), (-TIEF - .01, h - .012)], **k(.35 + .08 * math.sin(i * 1.3), 1))
    r, h = PODEST
    P = bogen(r, *grenzen(R0), n)
    g.sweep(TR, P, [(0, -4.75), (0, h - .02), (-.02, h), (r - R0 - .02, h)], caps=not lmlib.GROB, **k(.30, 1))


def treppen(g):
    if lmlib.FLACH:
        return
    for j in range(4):
        for i in range(N):
            for t in (0, 1):
                r, h = R0 + TIEF * (i + t / 2), H0 + HOCH * (i + t / 2) + .012
                w = winkel(j, r)
                P = bogen(r, w - HALB / r, w + HALB / r, 3)
                g.sweep(TR, P, [(.012, h - HOCH / 2 - .02), (.012, h - .012), (0, h), (-TIEF / 2 - .01, h)], caps=not lmlib.GROB, **k(.22, 1))


def kollision(g):
    ring = lambda r0, r1, a, b, n: bogen(r0, a, b, n) + bogen(r1, a, b, n)[::-1]
    for i in range(N):
        r, h = R0 + TIEF * i, H0 + HOCH * i
        q = ring(r, r + TIEF, *grenzen(r), 14)
        g.band(q, h - HOCH - .1, q, h)
        g.boden(q, h)
    q = ring(PODEST[0], R0, *grenzen(R0), 14)
    g.band(q, -4.75, q, PODEST[1])
    g.boden(q, PODEST[1])
    r0, r1 = R0 - .35, R0 + TIEF * (N - 1)
    for j in range(4):                                     # Treppenläufe als Schräge über den Stufenkanten
        a = [ort(r0, winkel(j, r0) + s * HALB / r0) for s in (-1, 1)]
        b = [ort(r1, winkel(j, r1) + s * HALB / r1) for s in (-1, 1)]
        y0, y1 = PODEST[1], H0 + HOCH * (N - 1)
        q = [(a[0][0], y0, a[0][1]), (a[1][0], y0, a[1][1]), (b[1][0], y1, b[1][1]), (b[0][0], y1, b[0][1])]
        g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def strahler():
    return []


def bau():
    g = Geo()
    reihen(g)
    treppen(g)
    kollision(g)
    return g
