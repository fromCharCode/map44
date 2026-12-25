"""Ballwerfer von Richard Daniel Fabricius (1907) auf der Wiese vor dem Deutschen Hygiene-Museum.

Standort und Gesamthöhe aus dem Oberflächenmodell, Verhältnisse von Figur, Bronzeplatte und Granitsockel aus zwei Frontalfotos.
"""
import math
from hyglib import *

OX, OZ, OY = 1207.95, 748.2, 0.05
INFO = {"file": "ballwerfer.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 6.0, "zelle": 8.0, "boden": .0,
        "notes": "Ballwerfer (R. D. Fabricius, 1907), Bronze auf Granitsockel. Maße aus Fotos und Oberflächenmodell, Figur mit Lendentuch ergänzt."}
ANSICHTEN = {}
H = netz(OX, OZ)
UM = 86.95                                                         # Achsmaß in den Gebäudeachsen des Museums


def stufe(g, b, y0, y1, mat, fase=.02, **k):
    R = [H(UM + a * b / 2, c * b / 2) for a, c in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    R = R if flaeche2(R) < 0 else R[::-1]
    g.sweep(mat, R, [(0, y0), (0, y1 - fase), (-fase, y1)], closed=True, smooth=False, **k)
    g.poly(mat, [(x, y1, z) for x, z in [H(UM + a * (b / 2 - fase), c * (b / 2 - fase)) for a, c in ((-1, -1), (-1, 1), (1, 1), (1, -1))]], n=(0, 1, 0), **k)
    return R


def bau():
    g = Geo()
    R = stufe(g, 2.64, -.45, .15, 'GranitHell', **KG)
    g.kol(R, -.45, .15)
    B = stufe(g, 2.10, .13, 1.27, 'GranitHell', **KG)
    stufe(g, 1.90, 1.25, 1.61, 'GranitHell', **KG)
    stufe(g, 1.69, 1.60, 1.81, 'Bronze', .03, **KG)
    g.kol(B, .1, 1.8)
    if not lmlib.GROB:                                             # Stoßfugen: der Block besteht aus zwei Steinen, die Lage darüber aus drei
        for a in (-1, 1):
            for v, y0, y1, h in ((0.0, .15, 1.25, 1.05), (-.66, 1.28, 1.59, .95), (.66, 1.28, 1.59, .95)):
                P = [H(UM + a * (h + .002), v - .004), H(UM + a * (h + .002), v + .004)]
                n = H(UM + a, 0)[0] - H(UM, 0)[0], H(UM + a, 0)[1] - H(UM, 0)[1]
                g.poly('GranitDunkel', [(*P[0][:1], y0, P[0][1]), (P[1][0], y0, P[1][1]), (P[1][0], y1, P[1][1]), (P[0][0], y1, P[0][1])], n=(n[0], 0, n[1]), **N0)
    x, z = H(UM, 0)
    g.fig('hy_ballwerfer', x, 1.80, z, -math.radians(90 + 33.195), 3.75, 'Bronze')
    return g


def strahler():
    return []
