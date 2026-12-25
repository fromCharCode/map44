"""Löbtauer Brücke in Dresden (B 173): Hochstraße aus Spannbeton-Hohlkästen über Weißeritz, Wernerstraße und Ebertplatz.

Vier Modelle: "nord" mit den beiden getrennten Rampenbrücken bis zur Fuge bei s = 257,3 und den Stützwänden dahinter bis zur
Kachelgrenze (z = 200), "rampe" mit dem Rest der Stützwände bis zu den Rampenfüßen, "sued" mit dem gemeinsamen Überbau bis zum
Widerlager am Bahngelände und "suedrampe" mit den Stützwänden dahinter bis auf Geländehöhe. s läuft als Bogenlänge auf der Achse der westlichen Fahrbahn nach Süden, t > 0
liegt im Westen. Die östliche Rampe hat ihre eigene Achse. Alles wird gerade gebaut und am Schluss auf die Achse gebogen.
Fahrbahnhöhen und Achsen stammen aus der Kartendatei, Deckränder und Fugen aus dem Luftbild, Pfeiler aus Fotos mit
zurückgerechneter Kamera. Belege und Annahmen in docs/bruecken_stadt.md.

Aufruf: blender -b -P build_loebtauer.py -- <ausgabe.glb> nord|rampe|sued|suedrampe [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abschnitte
import bemalung as bm
import kit
import balken as bk
from kit import Kit, Line, V, unit, C_SIDE, C_SOFFIT, C_KAPPE, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "loebtauer_nord.glb"
TEIL = next((a for a in kit.args() if a in ("nord", "rampe", "sued", "suedrampe")), "nord")
NORD = TEIL in ("nord", "rampe")                            # beide Teile der Nordrampen
AXIS = (0.0, 1.0)                                          # Blick nach Süden, +t nach Westen
ORIGIN = {"nord": (-1745.0, 400.0), "rampe": (-1775.0, 170.0), "sued": (-1760.0, 700.0), "suedrampe": (-1660.0, 945.0)}[TEIL]
up = V(0, 0, 1)

# Wege 4074427 (nach Süden) und 4076592 (hier ebenfalls nach Süden gelesen) der Kartendatei: x, z, Höhe
WEST = [[-1786.06, 243.16, 8.16], [-1783.05, 258.88, 9.08], [-1780.17, 277.38, 10.19], [-1776.98, 298.45, 11.45], [-1774.39, 311.91, 12.22], [-1772.43, 321.08, 12.7], [-1768.14, 340.46, 13.6],
        [-1763.42, 361.77, 14.4], [-1758.7, 383.09, 15.06], [-1756.55, 392.78, 15.28], [-1755.26, 398.59, 15.35], [-1754.83, 400.53, 15.36], [-1754.4, 402.47, 15.4], [-1753.98, 404.4, 15.28],
        [-1752.26, 412.15, 15.3], [-1747.86, 432.61, 15.38], [-1743.46, 451.45, 15.47], [-1739.62, 469.96, 15.56], [-1737.37, 483.36, 15.64], [-1735.86, 495.83, 15.72], [-1734.67, 510.0, 15.85],
        [-1734.11, 521.93, 15.95], [-1734.57, 535.12, 16.14], [-1735.48, 544.84, 16.29], [-1736.83, 554.05, 16.45], [-1739.62, 569.84, 16.68], [-1743.0, 583.78, 16.87], [-1746.66, 595.51, 17.06],
        [-1750.89, 607.31, 17.27], [-1757.1, 621.24, 17.54], [-1764.01, 635.92, 17.83], [-1768.18, 645.62, 18.03], [-1772.84, 659.12, 18.28], [-1776.76, 673.89, 18.47], [-1779.37, 687.38, 18.61],
        [-1780.71, 698.08, 18.66], [-1781.62, 710.11, 18.7], [-1781.89, 720.26, 18.71], [-1781.44, 731.77, 18.71], [-1780.29, 742.74, 18.7], [-1779.9, 746.4, 18.66], [-1777.32, 763.51, 18.47],
        [-1773.99, 774.95, 18.31], [-1771.77, 782.57, 18.16], [-1766.69, 796.62, 17.89], [-1762.42, 807.23, 17.71], [-1755.91, 821.23, 17.56], [-1751.34, 830.17, 17.46], [-1744.36, 843.51, 17.21],
        [-1735.05, 859.42, 16.91], [-1730.86, 865.95, 16.77], [-1725.62, 874.12, 16.54], [-1720.16, 882.09, 16.37], [-1715.79, 888.46, 16.28], [-1704.92, 902.43, 16.07], [-1694.07, 915.38, 15.9], [-1692.86, 916.82, 15.86],
        [-1679.98, 931.01, 15.21], [-1666.06, 945.0, 14.48], [-1657.29, 953.0, 14.07], [-1651.44, 958.33, 13.85], [-1642.76, 965.47, 13.64], [-1634.07, 972.6, 13.57]]     # Südrampe, Weg 4074430
OST = [[-1740.26, 244.0, 10.95], [-1739.82, 252.9, 11.24], [-1739.64, 267.15, 11.78], [-1739.76, 268.98, 11.82], [-1740.32, 278.12, 12.18], [-1740.44, 279.95, 12.22], [-1741.86, 292.56, 12.67], [-1743.78, 304.2, 13.08],
       [-1746.18, 317.01, 13.46], [-1747.45, 325.8, 13.69], [-1748.55, 336.33, 14.0], [-1749.17, 345.55, 14.22], [-1749.43, 356.3, 14.46], [-1749.31, 363.85, 14.61], [-1748.77, 372.56, 14.8], [-1747.66, 383.67, 15.02],
       [-1745.79, 395.56, 15.25], [-1745.44, 397.32, 15.29], [-1745.09, 399.08, 15.3], [-1744.74, 400.83, 15.27], [-1744.38, 402.59, 15.27], [-1742.63, 411.38, 15.3], [-1738.05, 432.23, 15.39], [-1734.15, 449.5, 15.47],
       [-1730.49, 466.87, 15.55], [-1727.62, 483.82, 15.65], [-1726.28, 495.09, 15.72], [-1725.73, 507.47, 15.82]]
# Davor die Wege 1258071480 und 1258071477 zwischen den Stützwänden, von Norden her. Sie bekommen negative Stationen
WEST_VOR = [[-1799.71, 181.94, 6.09], [-1796.7, 195.31, 6.22], [-1795.65, 200.0, 6.31], [-1794.56, 204.86, 6.41], [-1792.41, 214.42, 6.7], [-1790.26, 223.97, 7.12]]
OST_VOR = [[-1762.13, 136.97, 5.86], [-1760.39, 144.74, 5.95], [-1758.64, 152.51, 6.1], [-1756.9, 160.28, 6.34], [-1755.59, 166.11, 6.58], [-1752.97, 177.76, 7.21], [-1747.97, 200.0, 8.61],
           [-1746.42, 206.9, 9.05], [-1743.37, 220.5, 9.86], [-1741.73, 229.46, 10.34], [-1740.99, 236.73, 10.7], [-1740.81, 238.55, 10.78]]
# Östliche Fahrbahn auf der Achse der westlichen: s, t, Höhe (Weg 4076592 südlich der Fuge)
OST_SUED = [(246.8, -9.62, 15.65), (257.8, -9.61, 15.72), (270.2, -9.12, 15.82), (283.0, -8.19, 15.95), (297.2, -7.73, 16.15), (306.7, -7.69, 16.32), (316.2, -7.66, 16.48), (332.1, -7.73, 16.71), (347.3, -7.74, 16.92),
            (358.8, -7.58, 17.10), (372.3, -7.58, 17.35), (386.4, -7.74, 17.60), (402.6, -7.55, 17.89), (412.3, -7.66, 18.09), (428.8, -7.52, 18.33), (444.2, -7.56, 18.52), (458.4, -7.56, 18.62), (469.8, -7.53, 18.67),
            (480.6, -7.61, 18.71), (492.1, -7.60, 18.71), (502.7, -7.45, 18.71), (511.7, -7.43, 18.70), (517.4, -7.35, 18.65), (537.1, -7.46, 18.44), (554.5, -7.56, 18.17), (569.5, -7.50, 17.90), (579.8, -7.66, 17.74),
            (593.7, -7.65, 17.61), (604.6, -7.57, 17.51), (618.3, -7.55, 17.30), (636.7, -7.64, 17.01), (646.1, -7.65, 16.86), (655.3, -7.59, 16.65), (664.8, -7.62, 16.45), (672.3, -7.61, 16.35), (690.3, -7.51, 16.13), (709.6, -7.53, 15.90),
            (729.9, -7.68, 15.27), (745.5, -7.72, 14.76), (761.7, -7.56, 14.23), (773.3, -7.71, 13.91), (782.5, -7.48, 13.73), (790.7, -7.53, 13.64)]

KAM = 2.4                                                  # von der Fuge bis zur Vorderkante des Widerlagers (Foto der Auffahrt Ost: 2,1 bis 2,7 m)
FUGE, FUGE_O = 257.3, 253.3                                # Fuge zwischen den Rampen und dem gemeinsamen Überbau (Luftbild)
FUGE2, WLS = 579.3, 709.6 - KAM                            # zweite Fuge, südliches Widerlager (letzte Fuge bei 709,6, Luftbild)
WLW, WLO = 79.8 + KAM, .65 + KAM                           # nördliche Widerlager der beiden Rampen, Fugen aus dem Luftbild (2018, 2021, 2026)
ENDE = 712.0                                               # hier liegt das Gelände der Karte auf Fahrbahnhöhe
ENDE_S = 790.35                                            # Fuß der Südrampen, dort enden die Kappen im Luftbild und die Wege der Karte liegen auf Geländehöhe
WAND_BIS = ENDE_S - 2.6                                    # hier beginnt der abgesenkte Kopf der Trennwand
GLAS_BIS = 706.0                                           # im Süden endet die Lärmschutzwand vor dem Widerlager, danach Geländer (Luftbild 2018)
PF_W, PF_O = (123.5, 160.0, 210.0), (38.0, 102.0, 153.0, 207.0)
SCHLANK = (38.0, 102.0)                                    # Pfeiler am Wasser: schmal, mit runder Nase zum Oberwasser
# Sockel des Pfeilers O 38 im Ostufer, aus zwei Fotos zurückgerechnet: Ursprung (s, t) am Fuß der Wangen, a läuft
# am Ufer nach Süden, b in die Böschung hinein
SO, SA, SB = (34.45, .82), (.987, -.16), (-.16, -.987)
S_A, S_NIS, S_VOR, S_Y, W_B, W_Y = (-.1, 6.95), (1.75, 5.32), -2.73, 1.15, 2.8, 3.75   # Länge, Nische, Vorderkante, Oberkante, Tiefe und Höhe der Wangen
PF_S = (294.5, 331.4, 393.6, 437.7, 511.5, 549.4, 609.3, 639.4, 669.6)
UP = 0.15                                                  # Kappe über Fahrbahn
KH, DK, AUF = 2.80, 0.88, 3.10                             # unter Fahrbahn: Kastenboden, Wurzel der Kragplatte, Pfeileroberkante
AUF_F = 3.65                                               # Auflagerbank des Fugenpfeilers bei 257 (Foto vom 22.3.2008)
RAND = 3.3                                                 # halbe Fahrbahnbreite zwischen den Borden
KAPPE_BIS = 300.0                                          # bis hier Mittelkappe mit Planken, danach Betonwand auf der Fahrbahn (Übergang angenommen)
# Masten stehen sich paarweise gegenüber. Auf den Rampen (negative Stationen) Laternen der Kartendatei, die mit den Luftbildern von 2018,
# 2021 und 2026 übereinstimmen; zwei weitere der Karte bei z 184 und 188 gibt es dort in keinem Jahr. Nord und südlich von 563 Laternen der Kartendatei, dazwischen aus drei Fotos zurückgerechnet (±3 m)
LAMPEN_W = (-40.9, -.8, 39.7, 73.5, 107.2, 140.9, 174.3, 214.2, 254.2)
LAMPEN_O = (-81.5, -39.0, 4.3, 37.0, 70.3, 103.2, 135.9, 169.2, 209.2, 249.9)
LAMPEN_S = (296.8, 337.2, 381.7, 420.0, 459.4, 517.4, 562.8, 607.4, 651.1, 695.8)
LAMPEN_SR = (739.0, 783.8)                                 # Südrampen: Luftbild 2025, deckungsgleich mit der Karte
MAST = 7.9                                                 # aus vier Fotos 7,3 bis 8,8 m über der Fahrbahn


class Achse:
    """Straßenzug als glatte Kurve durch die Kartenpunkte; Höhen bleiben geradlinig zwischen den Punkten wie die Markierung des Spiels"""

    def __init__(self, pts, vor):
        """vor: Punkte vor dem Beginn der Brücke, Station 0 bleibt der erste Punkt von pts"""
        P = np.array(vor + pts, float)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
        self.s -= self.s[len(vor)]
        self.L = float(self.s[-1])
        self.p = np.stack([P[:, 1] - ORIGIN[1], -(P[:, 0] - ORIGIN[0])], 1)      # Lage im Modell (s, t)
        self.y = Line([(a, b) for a, b in zip(self.s, P[:, 2])])
        self.m = np.gradient(self.p, self.s, axis=0)

    def ort(self, x):
        x = np.atleast_1d(np.asarray(x, float))
        S, Y, M = self.s, self.p, self.m
        i = np.clip(np.searchsorted(S, x) - 1, 0, len(S) - 2)
        h = (S[i + 1] - S[i])[:, None]
        c = np.clip(x, S[0], self.L)
        t = (c - S[i])[:, None] / h
        q = (2 * t**3 - 3 * t**2 + 1) * Y[i] + (t**3 - 2 * t**2 + t) * h * M[i] + (3 * t**2 - 2 * t**3) * Y[i + 1] + (t**3 - t**2) * h * M[i + 1]
        return q + (x - c)[:, None] * np.where((x < S[0])[:, None], M[0], M[-1])

    def richtung(self, x):
        d = self.ort(np.asarray(x, float) + .05) - self.ort(np.asarray(x, float) - .05)
        return d / np.linalg.norm(d, axis=1, keepdims=True)

    def biegen(self, P):
        P = np.asarray(P, float)
        c, d = self.ort(P[:, 0]), self.richtung(P[:, 0])
        return np.stack([c[:, 0] - d[:, 1] * P[:, 1], c[:, 1] + d[:, 0] * P[:, 1], P[:, 2]], 1)

    def drehung(self, s, sg):
        """Drehung eines Einzelteils am Rand sg, dessen Ausleger zur Fahrbahn zeigt"""
        d = self.richtung(s)[0]
        f = math.degrees(math.atan2(d[1], d[0]))
        return round((180.0 - f) if sg > 0 else -f, 2)


AW, AO = Achse(WEST, WEST_VOR), Achse(OST, OST_VOR)
# "sued" wurde gebaut, als die Achse 20 m hinter der letzten Fuge endete. Mit derselben Richtung an diesem Punkt schließt die Südrampe
# ohne Spalt an (sonst 5 cm am östlichen Rand)
_i = len(WEST_VOR) + next(i for i, p in enumerate(WEST) if p[1] == 931.01)
AW.m[_i] = (AW.p[_i] - AW.p[_i - 1]) / (AW.s[_i] - AW.s[_i - 1])
ENDE_W, ENDE_O = AW.s[0] + .3, AO.s[0] + .3                # Rampenfüße: Dort beginnen im Luftbild Kappen und Geländer, die Straße liegt auf Geländehöhe
TEIL_W, TEIL_O = float(AW.s[2]), float(AO.s[6])            # Kachelgrenze z = 200, dort teilt auch die Karte die Wege
TO = Line([(a, b) for a, b, _ in OST_SUED])                # Lage und Höhe der Ostfahrbahn südlich der Fuge
GO = Line([(a, c) for a, _, c in OST_SUED])
k = Kit(60.0)                                              # Westachse, nimmt am Schluss auch die Ostrampe auf
ko = Kit(60.0)                                             # Ostrampe
kol, kolo = Kit(100000.0), Kit(100000.0)


class Bau:
    """Überbau mit einer oder zwei Fahrbahnen: Ränder L und R, Fahrbahnen [(Mitte, Höhe)], Kasten (Mitte, halbe Breite unten, oben)"""

    def __init__(self, kk, kl, achse, L, R, bahnen, kasten, knoten=()):
        self.k, self.kl, self.achse, self.L, self.R, self.b, self.kasten, self.knoten = kk, kl, achse, L, R, bahnen, kasten, tuple(knoten)

    def g(self, sg, s):
        return self.b[0 if sg < 0 else -1][1](s)

    def rand(self, sg, s):
        return self.L(s) if sg < 0 else self.R(s)

    def gm(self, s):
        return (self.g(-1, s) + self.g(1, s)) / 2

    def qk(self, *p):
        self.kl.quad("kollision", *p, uv=[(0, 0)] * 4)

    # ---------------------------------------------------------------------------------------- Fahrbahn und Kappen
    def deck(self, a, b):
        kk = self.k
        st = bk.stations(a, b, 5.0, tuple(self.achse.s) + self.knoten)
        zwei = len(self.b) == 2
        mk = [x for x in st if x <= KAPPE_BIS + .01] if zwei else st       # Stationen mit Bord am inneren Rand
        for i, (m, G) in enumerate(self.b):
            l, r = (lambda s, m=m: m(s) - RAND), (lambda s, m=m: m(s) + RAND)
            mitte = lambda s: (self.b[0][0](s) + self.b[-1][0](s)) / 2
            for teil in ((mk, [x for x in st if x >= KAPPE_BIS - .01]) if zwei else (st,)):
                if len(teil) > 1:                          # ohne Mittelkappe laufen beide Fahrbahnen bis unter die Betonwand
                    innen = zwei and teil is not mk
                    bk.road(kk, teil, G, mitte if innen and i == 1 else l, mitte if innen and i == 0 else r, parts=2)
            for sg, K in ((-1, l), (1, r)):
                t = mk if zwei and sg == 1 - 2 * i else st
                if len(t) > 1:
                    bk.kerb(kk, t, G, K, sg, UP, mat="bord_beton", head=0.0)
            for s in np.arange(a + 9.0, b - 5.0, 24.0):
                sg = 2 * i - 1 if zwei else 1              # Abläufe am äußeren Bord
                bk.drain(kk, s, r(s) if sg > 0 else l(s), G(s), sg)
            for s0, s1 in zip(st[:-1], st[1:]):
                self.qk(V(s0, l(s0), G(s0)), V(s1, l(s1), G(s1)), V(s1, r(s1), G(s1)), V(s0, r(s0), G(s0)))
        for sg in (-1, 1):
            m, G = self.b[0 if sg < 0 else -1]
            K, W = (lambda s: m(s) + sg * RAND), (lambda s: self.rand(sg, s))
            bk.walk(kk, st, G, G, K, W, sg, UP, mat="mittelkappe", head=0.02, inset=0.42)
            bk.gesims(kk, st, G, W, sg, [(-.42, UP), (-.38, .165), (-.03, .175), (0, .145)])
            for a_, b_ in zip(st[:-1], st[1:]):            # Ansicht senkrecht geschalt: u läuft nach oben
                q = [V(x, W(x), G(x) + y) for x, y in ((a_, -.42), (b_, -.42), (b_, .145), (a_, .145))]
                kk.quad("rippen", *q, V(0, sg, 0), [(p[2] - G(p[0]), p[0]) for p in q], kind=C_SIDE, top=(G(a_) + G(b_)) / 2 + .145)
            bk.gesims(kk, st, G, W, sg, [(0, -.42), (-.04, -.45), (-.30, -.45), (-.30, -.36)])
            for s0, s1 in zip(st[:-1], st[1:]):
                p, q, w = (s0, G(s0)), (s1, G(s1)), sg * .10
                self.qk(V(p[0], K(s0), p[1]), V(q[0], K(s1), q[1]), V(q[0], K(s1) + sg * .04, q[1] + UP), V(p[0], K(s0) + sg * .04, p[1] + UP))
                self.qk(V(p[0], K(s0), p[1] + UP), V(q[0], K(s1), q[1] + UP), V(q[0], W(s1), q[1] + UP), V(p[0], W(s0), p[1] + UP))
                if not (NORD and self.innen(sg, s0)):       # die geschlossene Längsfuge zwischen den Rampen bleibt überfahrbar
                    self.qk(V(p[0], W(s0) - w, p[1] - .45), V(q[0], W(s1) - w, q[1] - .45), V(q[0], W(s1) - w, q[1] + 1.2), V(p[0], W(s0) - w, p[1] + 1.2))
                r = lambda s: K(s) + sg * .38               # Schutzplanke
                self.qk(V(p[0], r(s0), p[1] + UP), V(q[0], r(s1), q[1] + UP), V(q[0], r(s1), q[1] + .90), V(p[0], r(s0), p[1] + .90))
        if zwei:
            (m0, G0), (m1, G1) = self.b
            for s0, s1 in zip(st[:-1], st[1:]):
                up_ = UP if s1 <= KAPPE_BIS + .01 else 0.0
                q = [V(s0, m0(s0) + RAND + .02, G0(s0) + up_), V(s1, m0(s1) + RAND + .02, G0(s1) + up_), V(s1, m1(s1) - RAND - .02, G1(s1) + up_), V(s0, m1(s0) - RAND - .02, G1(s0) + up_)]
                self.qk(*q)
                if up_:
                    kk.quad("mittelkappe", *q, up, [(p[0], p[1] - q[0][1]) for p in q], kind=C_KAPPE)
                    if s1 >= KAPPE_BIS - .01:              # Kopf der Kappe
                        kk.quad("bord_beton", q[1] - up * .2, q[2] - up * .2, q[2], q[1], V(1, 0, 0), kind=C_SIDE)
                    for g, m, G in ((1, m0, G0), (-1, m1, G1)):
                        p = [V(x, m(x) + g * (RAND + .38), G(x) + h) for x, h in ((s0, UP), (s1, UP), (s1, .90), (s0, .90))]
                        self.qk(*p)
                else:
                    c = [(q[0] + q[3]) / 2, (q[1] + q[2]) / 2]
                    for g in (-1, 1):
                        self.qk(c[0] + V(0, g * .26, 0), c[1] + V(0, g * .26, 0), c[1] + V(0, g * .1, .81), c[0] + V(0, g * .1, .81))

    def innen(self, sg, s):
        """liegt dieser Rand an der Längsfuge zur Nachbarbrücke?"""
        return sg < 0 and s > 163 if self.achse is AW else sg > 0 and s > 154

    # ---------------------------------------------------------------------------------------- Hohlkasten
    def quer(self, s):
        """Querschnitt der Unterseite von links nach rechts: Kragplatte, Steg, Boden, Steg, Kragplatte"""
        c, bu, bo = self.kasten[0](s), self.kasten[1], self.kasten[2]
        y = self.gm(s)
        l, r, gl, gr = self.L(s) + .30, self.R(s) - .30, self.g(-1, s), self.g(1, s)
        return [(l, gl - .38), ((l + c - bo) / 2, (gl + y) / 2 - .56), (c - bo, y - DK), (c - bu, y - KH), (c + bu, y - KH), (c + bo, y - DK), ((r + c + bo) / 2, (gr + y) / 2 - .56), (r, gr - .38)]

    def koerper(self, a, b, pfeiler=()):
        kk = self.k
        st = bk.stations(a, b, 5.0, tuple(pfeiler))
        Q = {s: self.quer(s) for s in st}
        for i in (0, 1, 5, 6):
            bk.soffit(kk, st, lambda s: Q[s][i], lambda s: Q[s][i + 1])
        kk.sweep("beton_brett", [[V(s, *p) for p in Q[s][2:6]] for s in st], C_SIDE, closed=False, u=st, flip=-1, top=[self.gm(s) - DK for s in st], kinds=[C_SIDE, C_SOFFIT, C_SIDE])
        for s, e in ((a, -1), (b, 1)):                     # Stirnseiten in den Fugen
            q = self.quer(s)
            kk.poly("beton_brett", [V(s, *p) for p in q[2:6]], V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=q[2][1])
            for i, j, w in ((0, 2, -1), (7, 5, 1)):
                # unter der Fahrbahn endet die Platte im Belag, nur unter der Kappe reicht sie höher (sonst steht sie als Schwelle in der Spur)
                y, t = self.g(w, s) - .05, self.b[0 if w < 0 else -1][0](s) + w * (RAND + .02)
                kk.poly("beton_brett", [V(s, *q[i]), V(s, *q[j]), V(s, q[j][0], y), V(s, q[i][0], y)], V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=y)
                if (t - q[i][0]) * w < 0:
                    kk.poly("beton_brett", [V(s, q[i][0], y), V(s, t, y), V(s, t, y + .15), V(s, q[i][0], y + .15)], V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=y + .15)
            y = self.gm(s)
            kk.poly("beton_brett", [V(s, *q[2]), V(s, *q[5]), V(s, q[5][0], y - .05), V(s, q[2][0], y - .05)], V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=y)
        if not kk.grob:                                    # Koppelfugen der Bauabschnitte, rund ein Fünftel hinter jedem Pfeiler
            P = sorted(pfeiler)
            for p, n in zip(P, P[1:] + [b]):
                s = p + .2 * (n - p)
                q = self.quer(s)
                for i in range(7):
                    (t0, y0), (t1, y1) = q[i], q[i + 1]
                    n_ = unit(V(0, y1 - y0, -(t1 - t0)))
                    n_ = n_ if n_[2] < 0 else -n_
                    e = [V(s + d, t, y) + n_ * .004 for d, t, y in ((-.012, t0, y0), (.012, t0, y0), (.012, t1, y1), (-.012, t1, y1))]
                    kk.quad("fuge", *e, n_, kind=C_SOFFIT)
        for s0, s1 in zip(st[:-1], st[1:]):
            p, q = Q[s0], Q[s1]
            for i, j in ((0, 2), (2, 3), (3, 4), (4, 5), (5, 7)):
                self.qk(V(s0, *p[i]), V(s1, *q[i]), V(s1, *q[j]), V(s0, *p[j]))

    # ---------------------------------------------------------------------------------------- Pfeiler
    def scheibe(self, s, tc, w, d, y1, boden, nut=(True, True), lager=True, bank=None):
        """Pfeilerscheibe quer zur Fahrt, mit Sandstein verblendet. In der Mitte beider Ansichten läuft eine Nut mit dem Fallrohr,
        oben verbreitert sie sich zur Aussparung unter dem Kasten."""
        kk = self.k
        y0, h, m = boden - 1.0, w / 2, "verblender"
        kw = dict(kind=C_SIDE, width=0.0, top=y1, base=boden)
        NB, NT, AB, AH = .21, .14, .46, .40                # Nut: halbe Breite, Tiefe; Aussparung: halbe Breite, Höhe
        schmal = w < 2.5
        for e, on in ((-1, nut[0]), (1, nut[1])):
            x, n = s + e * d / 2, V(e, 0, 0)
            f = lambda t0, t1, z0, z1, mat=m, dx=0.0: kk.quad(mat, *[V(x - e * dx, tc + t, z) for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1))], n, [(t0, z0), (t1, z0), (t1, z1), (t0, z1)], **kw)
            if schmal or not on or kk.grob:
                f(-h, h, y0, y1)
                continue
            ya = y1 - AH
            for g in (-1, 1):
                a, b, c = sorted((g * AB, g * h)), sorted((g * NB, g * AB)), g * NB
                f(*a, y0, y1)
                f(*b, y0, ya)
                kk.quad(m, V(x, tc + c, y0), V(x - e * NT, tc + c, y0), V(x - e * NT, tc + c, ya), V(x, tc + c, ya), V(0, -g, 0), [(0, y0), (NT, y0), (NT, ya), (0, ya)], **kw)
                kk.quad("beton", V(x, tc + g * AB, ya), V(x - e * .5, tc + g * AB, ya), V(x - e * .5, tc + g * AB, y1), V(x, tc + g * AB, y1), V(0, -g, 0), kind=C_SIDE, top=y1)
            f(-NB, NB, y0, ya, "beton", NT)
            f(-AB, AB, ya, y1, "dunkel", .5)
            q = [V(x, tc - AB, ya), V(x, tc + AB, ya), V(x - e * .5, tc + AB, ya), V(x - e * .5, tc - AB, ya)]
            kk.quad("beton", *q, up, kind=C_KAPPE)
            # Fallrohr: unten Edelstahlblech bündig in der Nut, darüber das Rohr bis zum Topf in der Aussparung
            z = y0 + (ya - y0) * .62
            kk.box("edelstahl", V(x - e * .055, tc, (y0 + z) / 2), V(0, 0, (z - y0) / 2), V(0, .185, 0), V(.045, 0, 0), S_RAIL)
            kk.tube("rohr", [V(x - e * .07, tc, z - .05), V(x - e * .07, tc, ya + .05)], .06, 10)
            kk.tube("rohr", [V(x - e * .07, tc, ya + .02), V(x - e * .07, tc, ya + .30)], .13, 12)
        for g in (-1, 1):
            q = [V(s - d / 2, tc + g * h, y0), V(s + d / 2, tc + g * h, y0), V(s + d / 2, tc + g * h, y1), V(s - d / 2, tc + g * h, y1)]
            kk.quad(m, *q, V(0, g, 0), [(h + p[0] - s, p[2]) for p in q], **kw)
        q = [V(s + a * d / 2, tc + g * h, y1) for a, g in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        kk.quad("beton", *q, up, [(p[0], p[1]) for p in q], kind=C_KAPPE)
        if lager:
            yk = self.gm(s) - KH
            for t in ((0.0,) if schmal else (-h * .62, h * .62)):
                bk.bearing(kk, s, tc + t, y1, yk, .27, .45)
        self.kl.box("kollision", V(s, tc, (y0 + y1) / 2), V(d / 2, 0, 0), V(0, h, 0), up * (y1 - y0) / 2)

    def wasserpfeiler(self, s, tc, y1, boden, h=.62, l=1.06, a=2.08):
        """Pfeiler im Fluss: hinten gerade, zum Oberwasser halbe Ellipse. h halbe Breite, l gerade Länge, a Länge der Nase"""
        kk, y0, m = self.k, boden - 1.0, "verblender"
        s0 = s - 1.8
        P, N = [(s0, tc + h)], [(0, 1)]
        for w in np.linspace(math.pi / 2, -math.pi / 2, 9 if kk.grob else 25):
            P.append((s0 + l + a * math.cos(w), tc + h * math.sin(w)))
            n = np.array([math.cos(w) / a, math.sin(w) / h])
            N.append(tuple(n / np.linalg.norm(n)))
        P.append((s0, tc - h))
        N.append((0, -1))
        u = 0.0
        for i in range(len(P) - 1):
            p, q = P[i], P[i + 1]
            v = u + math.hypot(q[0] - p[0], q[1] - p[1])
            n = [V(*N[i], 0), V(*N[i + 1], 0)]
            kk.quad(m, V(*p, y0), V(*q, y0), V(*q, y1), V(*p, y1), [n[0], n[1], n[1], n[0]], [(u, y0), (v, y0), (v, y1), (u, y1)], kind=C_SIDE, width=0.0, top=y1, base=boden)
            u = v
        q = [V(s0, tc - h, y0), V(s0, tc + h, y0), V(s0, tc + h, y1), V(s0, tc - h, y1)]
        kk.quad(m, *q, V(-1, 0, 0), [(p[1], p[2]) for p in q], kind=C_SIDE, width=0.0, top=y1, base=boden)
        kk.poly("beton", [V(*p, y1) for p in P], up, V(1, 0, 0), V(0, 1, 0), kind=C_KAPPE)
        bk.bearing(kk, s, tc, y1, self.gm(s) - KH, .27, .45)
        L = l + a * .9
        self.kl.box("kollision", V(s0 + L / 2, tc, (y0 + y1) / 2), V(L / 2, 0, 0), V(0, h, 0), up * (y1 - y0) / 2)

    def ufersockel(self):
        """Betonsockel an der Wasserkante mit schrägen Wangen und offener Nische um den Pfeiler. Das Gelände ist dort abgegraben
        (tools/brueckenenden.py, "abgraben")"""
        A, B = V(*SA, 0), V(*SB, 0)
        p = lambda a, b, y: V(SO[0], SO[1], 0) + A * a + B * b + up * y
        a0, a1 = S_A
        n0, n1 = S_NIS
        y0 = -1.5
        kw = dict(kind=C_SIDE, top=S_Y, base=-.35)

        def f(q, n, mat="beton", **k2):
            self.k.quad(mat, *q, n, **(k2 or kw))
            self.kl.quad("kollision", *q, n)
        f([p(a0, S_VOR, y0), p(a1, S_VOR, y0), p(a1, S_VOR, S_Y), p(a0, S_VOR, S_Y)], -B)
        for a, n in ((a0, -A), (a1, A)):
            f([p(a, S_VOR, y0), p(a, .4, y0), p(a, .4, S_Y), p(a, S_VOR, S_Y)], n)
        f([p(a0, S_VOR, S_Y), p(a1, S_VOR, S_Y), p(a1, 0, S_Y), p(a0, 0, S_Y)], up, kind=C_KAPPE)
        f([p(n0, 0, S_Y), p(n1, 0, S_Y), p(n1, W_B, S_Y), p(n0, W_B, S_Y)], up, kind=C_KAPPE)
        f([p(n0, W_B, S_Y), p(n1, W_B, S_Y), p(n1, W_B, W_Y), p(n0, W_B, W_Y)], -B, kind=C_SIDE, top=W_Y, base=S_Y)
        steil = (W_Y - S_Y) / W_B
        n = unit(up - B * steil)
        for u, v, innen, sg in ((a0, n0, n0, 1), (n1, a1, n1, -1)):
            f([p(u, 0, S_Y), p(v, 0, S_Y), p(v, W_B, W_Y), p(u, W_B, W_Y)], n, kind=C_KAPPE)
            for g in (self.k, self.kl):                       # Wangenseite zur Nische
                g.poly("beton" if g is self.k else "kollision", [p(innen, 0, S_Y), p(innen, W_B, S_Y), p(innen, W_B, W_Y)], A * sg, B, up, kind=C_SIDE, top=W_Y, base=S_Y)
            aus = u if sg > 0 else v
            f([p(aus, 0, S_Y - .7), p(aus, W_B, W_Y - .7), p(aus, W_B, W_Y), p(aus, 0, S_Y)], A * -sg, kind=C_SIDE, top=W_Y, base=S_Y)
        # Abdeckung hinter Nische und Wangen: Betonstreifen, darüber Mauerwerk bis über den Rand des Einschnitts
        q = lambda b: S_Y + b * steil
        for b0, b1, mat in ((W_B, W_B + .45, "beton"), (W_B + .45, W_B + 2.1, "verblender")):
            f([p(a0, b0, q(b0)), p(a1, b0, q(b0)), p(a1, b1, q(b1)), p(a0, b1, q(b1))], n, mat, kind=C_KAPPE)
        c = W_B + 2.1
        f([p(a0, c, q(c) - 1.5), p(a1, c, q(c) - 1.5), p(a1, c, q(c)), p(a0, c, q(c))], B, kind=C_SIDE, top=q(c), base=q(c) - 1.5)
        for a, m in ((a0, -A), (a1, A)):
            f([p(a, W_B, W_Y - .7), p(a, c, q(c) - .7), p(a, c, q(c)), p(a, W_B, W_Y)], m, kind=C_SIDE, top=q(c), base=W_Y - .7)

    def fugenpfeiler(self, s, tc, w, l, boden, auf=AUF, tuer=0, ecken=False):
        """Zwei Scheiben hintereinander mit niedrigerer Füllwand, darauf die Enden beider Überbauten. ecken: An der Südseite stehen
        neben dem Kasten zwei Eckpfeiler bis dicht unter die Kragplatte"""
        kk = self.k
        d = 1.75
        y1 = self.gm(s) - auf
        if ecken:
            for g in (-1, 1):
                y2, b = self.gm(s) - 1.02, 1.15
                c = V(s + (l - d) / 2, tc + g * (w / 2 - b), (y1 + y2) / 2)
                for n, u, h in ((V(1, 0, 0), V(0, 1, 0), (d / 2, b)), (V(-1, 0, 0), V(0, 1, 0), (d / 2, b)), (V(0, 1, 0), V(1, 0, 0), (b, d / 2)), (V(0, -1, 0), V(1, 0, 0), (b, d / 2))):
                    q = [c + n * h[0] + u * i * h[1] + up * j * (y2 - y1) / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    kk.quad("verblender", *q, n, [(float(p @ u), p[2]) for p in q], kind=C_SIDE, width=0.0, top=y2, base=boden)
                q = [c + V(i * d / 2, j * b, (y2 - y1) / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                kk.quad("beton", *q, up, kind=C_KAPPE)
                self.kl.box("kollision", c, V(d / 2, 0, 0), V(0, b, 0), up * (y2 - y1) / 2)
        for e in (-1, 1):
            self.scheibe(s + e * (l - d) / 2, tc, w, d, y1, boden, nut=(e < 0, e > 0), lager=False)
        x, yf, y0 = l / 2 - d, y1 - .95, boden - 1.0
        for g in (-1, 1):
            t = tc + g * (w / 2 - .40)
            q = [V(s - x, t, y0), V(s + x, t, y0), V(s + x, t, yf), V(s - x, t, yf)]
            kk.quad("verblender", *q, V(0, g, 0), [(p[0], p[2]) for p in q], kind=C_SIDE, width=0.0, top=yf, base=boden)
            self.qk(*q)
        kk.quad("beton", V(s - x, tc - w / 2 + .4, yf), V(s + x, tc - w / 2 + .4, yf), V(s + x, tc + w / 2 - .4, yf), V(s - x, tc + w / 2 - .4, yf), up, kind=C_KAPPE)
        if tuer:
            t = tc + tuer * (w / 2 - .38)
            kk.box("tuer_grau", V(s, t, boden + 1.05), V(.48, 0, 0), V(0, .02, 0), up * 1.02, S_WELD)
            kk.box("lager", V(s, t, boden + 1.08), V(.55, 0, 0), V(0, .008, 0), up * 1.12, S_WELD)

    # ---------------------------------------------------------------------------------------- Widerlager und Rampe
    def tw(self, sg, x):
        """Ansichtsfläche der Stützwand, 34 cm hinter dem Gesims"""
        return self.rand(sg, x) - sg * .34

    def yk(self, sg, x):
        return self.g(sg, x) - .44

    def stuetzwand(self, a, b, boden, fugen, seiten=(-1, 1)):
        """Verkleidete Stützwände unter den Kappen von a bis b, mit senkrechten Fugen zwischen den Wandblöcken"""
        kk, tw, yk = self.k, self.tw, self.yk
        for sg in seiten:
            st = bk.stations(a, b, 2.5)
            for x0, x1 in zip(st[:-1], st[1:]):
                q = [V(x0, tw(sg, x0), boden(x0) - 2.0), V(x1, tw(sg, x1), boden(x1) - 2.0), V(x1, tw(sg, x1), yk(sg, x1)), V(x0, tw(sg, x0), yk(sg, x0))]
                kk.quad("verblender", *q, V(0, sg, 0), [(p[0], p[2]) for p in q], kind=C_SIDE, width=0.0, top=(q[2][2] + q[3][2]) / 2, base=boden((x0 + x1) / 2))
                self.qk(*q)
            if not kk.grob:
                for x in fugen:
                    q = [V(x + d, tw(sg, x) + sg * .004, z) for d, z in ((-.011, boden(x) - 2.0), (.011, boden(x) - 2.0), (.011, yk(sg, x)), (-.011, yk(sg, x)))]
                    kk.quad("dunkel", *q, V(0, sg, 0), kind=C_SIDE)

    def rampenfuss(self, s, e=1, planken=(-1, 1)):
        """Anfang der Rampe: Köpfe der beiden Kappen, freie Enden von Glaswand und Geländer, abgesenkte Schutzplanken. e zeigt zur Brücke"""
        kk = self.k
        for sg in (-1, 1):
            m, G = self.b[0 if sg < 0 else -1]
            g, k0, w0 = G(s), m(s) + sg * RAND, self.rand(sg, s)
            q = [V(s, k0, g - .45), V(s, w0, g - .45), V(s, w0, g + .145), V(s, k0 + sg * .02, g + UP)]
            kk.quad("bord_beton", *q, V(-e, 0, 0), [(p[1], p[2] - g) for p in q], kind=C_SIDE, top=g + UP)
            self.qk(*q)
            if sg in planken:
                self.planke_ab(s, e, sg)

    def planke_ab(self, s, e, sg):
        """Schutzplanke, die ab s in Richtung e auf der Länge ABSENK aus dem Beton kommt"""
        kk = self.k
        m, G = self.b[0 if sg < 0 else -1]
        t = lambda x: m(x) + sg * (RAND + .38)
        tief = lambda x: .62 * (1 - min(max((e * (x - s) - .4) / (ABSENK - .4), 0), 1))      # das Ende steckt im Beton
        y = lambda x: G(x) + UP + .01 - tief(x)
        w = [(-.155, .0), (-.135, .018), (-.10, .075), (-.055, .082), (-.02, .018), (.02, .018), (.055, .082), (.10, .075), (.135, .018), (.155, .0)]
        st = sorted(s + e * (.4 + (ABSENK - .4) * i / 4) for i in range(5))
        for back in (0, 1):
            secs = [[V(x, t(x) - sg * (.10 - back * .004 + b), y(x) + .595 + a) for a, b in w] for x in st]
            kk.sweep("planke", secs, S_RAIL, closed=False, u=st, flip=(1 if back else -1) * -sg)
        if not kk.grob:
            for x in (s + e * 1.9, s + e * 3.3):
                h = .69 - tief(x)
                kk.box("planke", V(x, t(x) + sg * .055, G(x) + UP + .01 + h / 2), up * h / 2, V(.05, 0, 0), V(0, .045, 0), S_RAIL)
                kk.box("planke", V(x, t(x) - sg * .045, G(x) + UP + .01 + h - .11), V(.05, 0, 0), V(0, .055, 0), up * .035, S_RAIL)

    # ---------------------------------------------------------------------------------------- Bemalung
    def farbflaechen(self, sg, a, b, boden, dichte, saat):
        """Übermalte Stellen auf der unteren Wandhälfte: wechselnde Töne und Größen, ohne Motive und Schrift. dichte(s) = Anteil"""
        g, x, i = np.random.default_rng(saat), a, 0
        while x < b - 1.0:
            l, h, f, u, dreh, n = g.uniform(1.4, 4.4), g.uniform(.8, 2.2), g.random(), g.uniform(.04, .45), g.uniform(-.8, .8), int(g.integers(12))
            l = min(l, b - x)
            oben = min(self.yk(sg, x), self.yk(sg, x + l)) - .25
            unten = max(boden(x), boden(x + l)) + u
            h = min(h, oben - unten)
            if f < dichte(x + l / 2) and h > .45 and l > .9:
                t = self.tw(sg, x)
                p, q = (x + l, x) if sg < 0 else (x, x + l)              # von vorn gesehen nach rechts
                r = .12
                ecken = [V(p - sg * r, t, unten - r), V(q + sg * r, t, unten - r), V(q + sg * r, t, unten + h + r), V(p - sg * r, t, unten + h + r)]
                bm.setzen(self.k, *bm.eben(ecken, V(0, sg, 0)), [("%s%d" % ("FG"[i % 2], n), 0, 0, (l / FARBE[0], h / FARBE[1]), dreh)], mat="farbflaeche", ort="Rampe der Löbtauer Brücke")
                i += 1
            x += l * g.uniform(.62, 1.05)
        return i

    def widerlager(self, s, e, ende, boden):
        """Kammer am Brückenende: e zeigt zur Öffnung. Dahinter Stützwände unter der Kappe bis zur Station ende"""
        kk, m = self.k, "verblender"
        self.stuetzwand(min(s, ende), max(s, ende), boden, np.arange(s - e * 9.6, ende, -e * 9.6))
        tw, yk, y0 = self.tw, self.yk, (lambda x: boden(x) - 2.0)
        P, T = 1.0, KAM                                    # Eckpfeiler, Tiefe der Auflagerbank
        gm = self.gm(s)
        yb = gm - AUF
        g0 = boden(s)
        for sg in (-1, 1):
            t0, t1 = tw(sg, s), tw(sg, s) - sg * P
            q = [V(s, t0, y0(s)), V(s, t1, y0(s)), V(s, t1, yk(sg, s)), V(s, t0, yk(sg, s))]
            kk.quad(m, *q, V(e, 0, 0), [(p[1], p[2]) for p in q], kind=C_SIDE, width=0.0, top=yk(sg, s), base=g0)
            q = [V(s, t1, yb), V(s - e * T, t1, yb), V(s - e * T, t1, yk(sg, s)), V(s, t1, yk(sg, s))]
            kk.quad("beton", *q, V(0, -sg, 0), kind=C_SIDE, top=yk(sg, s))
            self.qk(*q)
        a, b = tw(-1, s) + P, tw(1, s) - P
        q = [V(s, a, y0(s)), V(s, b, y0(s)), V(s, b, yb), V(s, a, yb)]
        kk.quad(m, *q, V(e, 0, 0), [(p[1], p[2]) for p in q], kind=C_SIDE, width=0.0, top=yb, base=g0)
        q = [V(s, a, yb), V(s, b, yb), V(s - e * T, b, yb), V(s - e * T, a, yb)]
        kk.quad("beton", *q, up, [(p[0], p[1]) for p in q], kind=C_KAPPE)
        q = [V(s - e * T, a, yb), V(s - e * T, b, yb), V(s - e * T, b, gm - .1), V(s - e * T, a, gm - .1)]
        kk.quad("beton", *q, V(e, 0, 0), kind=C_SIDE, top=gm)
        self.qk(V(s, a - P, y0(s)), V(s, b + P, y0(s)), V(s, b + P, yb), V(s, a - P, yb))
        c, bu = self.kasten[0](s), self.kasten[1]
        for t in (-bu * .62, bu * .62):
            bk.bearing(kk, s - e * KAM / 2, c + t, yb, gm - KH, .27, .45)

    def uebergang(self, s):
        for m, G in self.b:
            bk.joint(self.k, s, G(s), m(s) - RAND + .02, m(s) + RAND - .02, .20, 5)
        for sg in (-1, 1):
            m, G = self.b[0 if sg < 0 else -1]
            a, b = sorted((m(s) + sg * (RAND + .03), self.rand(sg, s) - sg * .02))
            self.k.box("edelstahl", V(s, (a + b) / 2, G(s) + UP + .024), V(0, (b - a) / 2, 0), V(.24, 0, 0), up * .006, S_RAIL)


# ------------------------------------------------------------------------------------------------ Wiederholteile
def glaswand(L=2.0, H=2.45, foot=.16, S=.46):
    """Lärmschutzwand: helle Pfosten aus Walzprofil alle 2 m, unten ein weißes Blech, darüber klare Scheiben (Fotos)"""
    r = Kit(1000.0)
    m = "wandpfosten_hell"
    prof = [(-.05, -.07), (.05, -.07), (.05, -.06), (.004, -.06), (.004, .06), (.05, .06), (.05, .07), (-.05, .07), (-.05, .06), (-.004, .06), (-.004, -.06), (-.05, -.06)]
    r.sweep(m, [[V(a, foot + b, y) for a, b in prof] for y in (0.0, H)], S_RAIL, caps=(False, True))
    r.box(m, V(0, foot, .012), V(.10, 0, 0), V(0, .14, 0), V(0, 0, .012), S_RAIL)
    for e in (-1, 1):
        for g in (-1, 1):
            r.tube(m, [V(e * .075, foot + g * .11, .024), V(e * .075, foot + g * .11, .05)], .012, 6)
    r.box("sockelblech", V(L / 2, foot, .03 + S / 2), V(L / 2 - .008, 0, 0), V(0, .025, 0), V(0, 0, S / 2), S_RAIL, caps=(False, False))
    for y in (S + .05, H - .02):
        r.box(m, V(L / 2, foot, y), V(L / 2 - .05, 0, 0), V(0, .015, 0), V(0, 0, .015), S_RAIL, caps=(False, False))
    z0, z1 = S + .06, H - .03
    r.quad("glas", V(.05, foot, z0), V(L - .05, foot, z0), V(L - .05, foot, z1), V(.05, foot, z1), V(0, -1, 0), [(.05, .12), (L - .05, .12), (L - .05, z1 - z0 + .12), (.05, z1 - z0 + .12)])      # der Schmutzrand des Shaders sitzt bei v = 0,12, hier also am Fuß der Scheibe
    f = m + "_fern"
    r.box(f, V(0, foot, H / 2), V(0, 0, H / 2), V(.05, 0, 0), V(0, .07, 0), S_RAIL, caps=(False, True))
    r.doppel("sockelblech_fern", 0, L, foot - .025, foot + .025, .03, .03 + S)
    return r


def planke(L=2.0, H=.75):
    """einfache Schutzplanke: W-Holm, Abstandhalter, Vierkantpfosten auf verschraubter Fußplatte. Fahrbahn bei +x"""
    r = Kit(1000.0)
    m = "planke"
    w = [(-.155, .0), (-.135, .018), (-.10, .075), (-.055, .082), (-.02, .018), (.02, .018), (.055, .082), (.10, .075), (.135, .018), (.155, .0)]
    for back in (0, 1):
        r.sweep(m, [[V(x, .10 - back * .004 + b, H - .155 + a) for a, b in w] for x in (0.0, L)], S_RAIL, closed=False, u=[0.0, L], flip=1 if back else -1)
    r.box(m, V(L / 2, .045, H - .13), V(.05, 0, 0), V(0, .055, 0), V(0, 0, .006), S_RAIL)
    r.box(m, V(L / 2, .045, H - .21), V(.05, 0, 0), V(0, .055, 0), V(0, 0, .006), S_RAIL)
    r.box(m, V(L / 2, -.055, (H - .06) / 2), V(0, 0, (H - .06) / 2), V(.05, 0, 0), V(0, .045, 0), S_RAIL)
    r.box(m, V(L / 2, -.055, .010), V(.15, 0, 0), V(0, .13, 0), V(0, 0, .010), S_RAIL)
    for e in (-1, 1):
        for g in (-1, 1):
            r.tube(m, [V(L / 2 + e * .115, -.055 + g * .095, .02), V(L / 2 + e * .115, -.055 + g * .095, .05)], .012, 6)
    f = m + "_fern"
    r.profil(f, L, [(.10, H - .31), (.10, H), (.18, H - .055), (.18, H - .255), (.10, H - .31)])
    r.box(f, V(L / 2, -.055, (H - .06) / 2), V(0, 0, (H - .06) / 2), V(.05, 0, 0), V(0, .045, 0), S_RAIL, caps=(False, False))
    return r


def betonwand(L=3.0, H=.81):
    """Trennung der Richtungsfahrbahnen: Fertigteile mit Step-Profil, unten in der Mitte ein Wasserdurchlass (Fotos, Länge ±0,5 m)"""
    r = Kit(1000.0)
    prof = [(-.30, .015), (-.30, .08), (-.17, .30), (-.10, H - .02), (-.08, H), (.08, H), (.10, H - .02), (.17, .30), (.30, .08), (.30, .015)]
    secs = [[V(x, a, b) for a, b in prof] for x in (.012, L - .012)]
    r.sweep("wandblock", secs, C_SIDE, caps=(True, True), top=[H, H], base=[0.0, 0.0])
    for g in (-1, 1):
        q = [V(L / 2 - .15, g * .302, 0), V(L / 2 + .15, g * .302, 0), V(L / 2 + .11, g * .302, .07), V(L / 2 - .11, g * .302, .07)]
        r.quad("dunkel", *q, V(0, g, 0), kind=C_SIDE)
    r.sweep("wandblock_fern", [[V(x, a, b) for a, b in (prof[0], prof[1], prof[2], prof[4], prof[5], prof[7], prof[8], prof[9])] for x in (0.0, L)], C_SIDE, caps=(False, False), top=[H, H], base=[0.0, 0.0])
    return r


def gelaender(L=2.0, H=1.05, n=16):
    """helles Stabgeländer an den Innenseiten der Rampen"""
    r = Kit(1000.0)
    m, f = "gelaender", .16
    r.box(m, V(L / 2, f, H), V(L / 2, 0, 0), V(0, .04, 0), V(0, 0, .02), S_RAIL, caps=(False, False))
    r.box(m, V(L / 2, f, .13), V(L / 2, 0, 0), V(0, .02, 0), V(0, 0, .012), S_RAIL, caps=(False, False))
    r.box(m, V(0, f, H / 2), V(0, 0, H / 2), V(.025, 0, 0), V(0, .03, 0), S_RAIL)
    r.box(m, V(0, f, .008), V(.07, 0, 0), V(0, .08, 0), V(0, 0, .008), S_RAIL)
    for i in range(1, n):
        r.box(m, V(i * L / n, f, (H + .12) / 2), V(0, 0, (H - .15) / 2), V(.006, 0, 0), V(0, .014, 0), S_RAIL, caps=(False, False))
    r.quad(m + "_fern", V(0, f, .10), V(L, f, .10), V(L, f, H + .02), V(0, f, H + .02), V(0, -1, 0), [(0, .10), (L, .10), (L, H + .02), (0, H + .02)])
    return r


# ------------------------------------------------------------------------------------------------ Aufbau
null = lambda s: 0.0
ABSENK = 4.0                                               # auf dieser Länge kommen die Schutzplanken am Rampenfuß aus dem Beton (im Luftbild 3 bis 5 m)
GLAS_VOR = 4.8                                             # so weit steht die Glaswand der Westrampe über den Rampenfuß hinaus (Luftbild 2018 bis 2026)
# Bogen der Farbflächen (make_farbflaechen.py): vier mal drei Felder, Größe eines Felds in Metern
FARBE = ((512 - 28) / 160, (341 - 28) / 160)
for _i in range(12):
    _x, _y = (_i % 4) * 512 + 14, (_i // 4) * 341 + 14
    bm.MOTIVE["F%d" % _i] = bm.MOTIVE["G%d" % _i] = [_x / 2048, _y / 1024, (_x + 484) / 2048, (_y + 313) / 1024, *FARBE]
bm.LAGE.update(F=0, G=1)                                   # Nachbarn in zwei Lagen, sie dürfen sich überdecken
FARBLAGEN = ("farbflaeche", "farbflaeche_1")
OFFEN = Line([(140, 4.95), (158, 5.20)])                   # Westrand der Ostrampe: am Ende bis an die Längsfuge
if NORD:
    BW = Bau(k, kol, AW, lambda s: -4.35, lambda s: 5.20, [(null, AW.y)], (lambda s: .43, 2.05, 2.80))
    BO = Bau(ko, kolo, AO, lambda s: -4.45, OFFEN, [(null, AO.y)], (lambda s: .22, 2.05, 2.80))
else:
    RW = Line([(250, 5.20), (330, 5.50), (720, 5.50), (750, 5.20), (791, 5.10)])
    BS = Bau(k, kol, AW, lambda s: TO(s) - 4.35, RW, [(TO, GO), (null, AW.y)], (lambda s: (TO(s) - 4.35 + RW(s)) / 2, 3.05, 3.75), knoten=[a for a, _, _ in OST_SUED] + [KAPPE_BIS])

# Gelände der Kartendatei am Fuß der Pfeiler und Wände
BODEN_W = Line([(-62, 6.15), (-44, 6.3), (0, 6.4), (60, 6.5), (82, 6.7), (123.5, 6.6), (160, 6.6), (210, 6.3)])
BODEN_O = Line([(-110, 5.8), (0, 5.9), (20, 5.9), (30, 5.4), (38, S_Y), (60, .5), (102, .4), (153, 1.4), (207, 2.0)])
BODEN_S = {294.5: 5.8, 331.4: 6.2, 393.6: 6.4, 437.7: 6.0, 511.5: 5.8, 549.4: 8.2, 609.3: 7.9, 639.4: 8.1, 669.6: 8.9}


def nord():
    for B, a, wl, pf, f, boden in ((BW, TEIL_W, WLW, PF_W, FUGE, BODEN_W), (BO, TEIL_O, WLO, PF_O, FUGE_O, BODEN_O)):
        B.deck(a, f - .04)
        B.koerper(wl - KAM + .04, f - .06, pf)
        B.widerlager(wl, 1, a, boden)
        B.uebergang(wl - KAM)
        for s in pf:
            c = B.kasten[0](s)
            if B is BO and s in SCHLANK:
                B.wasserpfeiler(s, c, B.gm(s) - AUF, boden(s))
            else:
                B.scheibe(s, c, 3.80, 1.95, B.gm(s) - AUF, boden(s))
    BO.ufersockel()
    bemalung(TEIL_W, WLW - .3, TEIL_O, WLO - .3)


def rampe():
    """Stützwände zwischen Kachelgrenze und Rampenfuß"""
    for B, a, b, wl, boden in ((BW, ENDE_W, TEIL_W, WLW, BODEN_W), (BO, ENDE_O, TEIL_O, WLO, BODEN_O)):
        B.deck(a, b)
        B.stuetzwand(a, b, boden, [x for x in np.arange(wl - 9.6, a, -9.6) if x < b])
        B.rampenfuss(a)
    # Fundament und freies Ende der Glaswand vor der Westrampe
    for p, q in zip(GLASLINIE[:-1], GLASLINIE[1:]):
        y = AW.y(p[0]) + UP
        n = unit(V(q[1] - p[1], p[0] - q[0], 0))
        c, d = V((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, y - .25) + n * .18, V((q[0] - p[0]) / 2, (q[1] - p[1]) / 2, 0)
        k.box("bord_beton", c, d, n * .22, up * .25, C_SIDE)
        BW.qk(V(*p, y - .4), V(*q, y - .4), V(*q, y + 1.2), V(*p, y + 1.2))
    s, t = GLASLINIE[0]
    k.box("wandpfosten_hell", V(s, t - .16, AW.y(s) + UP + 1.235), up * 1.235, V(.05, 0, 0), V(0, .07, 0), S_RAIL)
    s, t = ENDE_O, BO.rand(1, ENDE_O)
    ko.box("gelaender", V(s, t - .16, AO.y(s) + UP + .53), up * .53, V(.025, 0, 0), V(0, .03, 0), S_RAIL)
    bemalung(ENDE_W + 1, TEIL_W, ENDE_O + 1, TEIL_O)


GLASLINIE = [(ENDE_W - GLAS_VOR, 5.75), (ENDE_W - GLAS_VOR / 2, 5.35), (ENDE_W, 5.20)]


def bemalung(a_w, b_w, a_o, b_o):
    """Fotos von 2020: zum Fluss hin dicht an dicht vom Widerlager nach Norden, auf den Rückseiten nur vereinzelt"""
    fluss_w, fluss_o = Line([(-20, .25), (15, .75), (50, .95)]), Line([(-70, .2), (-40, .7), (-15, .95)])
    for B, a, b, boden, fluss, seite, saat in ((BW, a_w, b_w, BODEN_W, fluss_w, -1, 5), (BO, a_o, b_o, BODEN_O, fluss_o, 1, 9)):
        B.farbflaechen(seite, a, b, boden, fluss, saat + int(TEIL == "rampe"))
        B.farbflaechen(-seite, a, b, boden, lambda s: .22, saat + 20 + int(TEIL == "rampe"))


def sued():
    BS.deck(FUGE + .04, FUGE2 - .04)
    BS.deck(FUGE2 + .04, ENDE)
    BS.koerper(FUGE + .06, FUGE2 - .06, [p for p in PF_S if p < FUGE2])
    BS.koerper(FUGE2 + .06, WLS + KAM - .04, [p for p in PF_S if p > FUGE2])
    c = BS.kasten[0]
    for s in PF_S:
        BS.scheibe(s, c(s), 6.10, 1.80, BS.gm(s) - AUF, BODEN_S[s])
    BS.fugenpfeiler(FUGE, -4.5, 12.8, 5.6, 4.6, auf=AUF_F, ecken=True)
    BS.fugenpfeiler(FUGE2, c(FUGE2), 10.2, 6.0, 8.0, tuer=1)
    for f in (FUGE, FUGE2):
        BS.uebergang(f)
        # Kollision über die Fuge: Zwischen den Decks blieben 8 cm offen, vor der Ostrampe wegen des Winkels bis 40 cm, Radstrahlen fielen
        # hindurch. Die Platte setzt die Neigung des südlichen Decks fort
        for m, G in BS.b:
            a, b = f - (.45 if f == FUGE else .10), f + .10
            n = (G(b + 2.0) - G(b)) / 2.0
            BS.qk(V(a, m(b) - RAND, G(b) + n * (a - b)), V(b, m(b) - RAND, G(b)), V(b, m(b) + RAND, G(b)), V(a, m(b) + RAND, G(b) + n * (a - b)))
        # Endquerträger mit abgeschrägten Ecken; an der ersten Fuge enden im Norden die beiden Rampenkästen
        y = BS.gm(f)
        for e in (-1, 1):
            m = [(c(f), 4.75)] if e > 0 or f == FUGE2 else [(.43, 2.95), (TO(f) + .22, 2.95)]
            for t, h in m:
                x = f + e * .72
                q = [V(x, t - h, y - .80), V(x, t + h, y - .80), V(x, t + h, y - KH + .7), V(x, t + h - .7, y - KH), V(x, t - h + .7, y - KH), V(x, t - h, y - KH + .7)]
                k.plate("beton_brett", q, V(1, 0, 0), 1.25, C_SIDE, top=y - .8)
                for g in (-1, 1):
                    bk.bearing(k, f + e * 1.6, min(max(t + g * h * .55, -10.2), 1.2) if f == FUGE else t + g * h * .62, y - (AUF_F if f == FUGE else AUF), y - KH, .30, .45)
    BS.widerlager(WLS, -1, ENDE, lambda s: 10.4)
    BS.uebergang(WLS + KAM)
    # Leuchten unter dem Kragarm am Ebertplatz (Foto von 2015)
    for s in (498.0, 516.0, 534.0):
        q = BS.quer(s)
        k.box("leuchte", V(s, q[6][0], q[6][1] - .07), V(.75, 0, 0), V(0, .09, 0), up * .05, S_RAIL)


# Südrampen: Gelände neben den Wänden, aus dem Höhenraster 9 bis 12 m neben den Straßenmitten
BODEN_SW = Line([(709, 10.75), (736, 11.85), (760.7, 12.86), (782, 13.33), (791, 13.37)])
BODEN_SO = Line([(709.6, 10.05), (733, 10.86), (754, 11.40), (774, 11.85), (791, 12.40)])


def suedrampe():
    """Stützwände zwischen dem südlichen Widerlager und dem Gelände vor der Nossener Brücke"""
    BS.deck(ENDE, ENDE_S)
    for sg, boden in ((1, BODEN_SW), (-1, BODEN_SO)):
        BS.stuetzwand(ENDE, ENDE_S, boden, np.arange(WLS + 9.6, ENDE_S - 2, 9.6), (sg,))
        # Ende der Wand unter dem Kopf der Kappe
        m, G = BS.b[0 if sg < 0 else 1]
        a, b, y = m(ENDE_S) + sg * RAND, BS.tw(sg, ENDE_S), G(ENDE_S) - .44
        q = [V(ENDE_S, a, y - 1.6), V(ENDE_S, b, y - 1.6), V(ENDE_S, b, y), V(ENDE_S, a, y)]
        k.quad("verblender", *q, V(1, 0, 0), [(p[1], p[2]) for p in q], kind=C_SIDE, width=0.0, top=y, base=boden(ENDE_S))
        t = BS.rand(sg, ENDE_S) - sg * .16
        k.box("gelaender", V(ENDE_S, t, G(ENDE_S) + UP + .53), up * .53, V(.025, 0, 0), V(0, .03, 0), S_RAIL)
    # Im Osten zeigen die Luftbilder von 2021 und 2025 auf der Kappe keine Schutzplanke, sie endet hier gleich hinter der Brücke
    BS.rampenfuss(ENDE_S, -1, (1,))
    BS.planke_ab(ENDE + ABSENK, -1, -1)
    # Kopf der Trennwand, auf 2,5 m abgesenkt. In Wirklichkeit läuft sie bis zur Nossener Brücke weiter (Luftbild 2025)
    secs = []
    for s, f in ((WAND_BIS, 1.0), (ENDE_S - .1, .32)):
        prof = [(-.30, .015), (-.30, .08), (-.17, .30), (-.10, .79), (-.08, .81), (.08, .81), (.10, .79), (.17, .30), (.30, .08), (.30, .015)]
        secs.append([V(s, TO(s) / 2 + x, min(GO(s), AW.y(s)) + (y if y < .09 else .08 + (y - .08) * f)) for x, y in prof])
    k.sweep("wandblock", secs, C_SIDE, caps=(False, True), top=[p[4][2] for p in secs], base=[p[0][2] for p in secs])


def reihen():
    """Plätze der Glaswände, Planken und Geländer, schon gebogen"""
    glas, plk, dop, feld = [], [], [], []

    def dazu(ziel, B, a, b, sg, t, G):
        L = bk.places(2.0, a, b, lambda _, s: t(s), lambda s: G(s) + UP + .01, sides=(sg,))
        ziel += bk.bend_places(L, B.achse.biegen)

    if NORD:
        bahnen = ((BW, TEIL_W, FUGE, 1, 163.0), (BO, TEIL_O, FUGE_O, -1, 154.0)) if TEIL == "nord" else ((BW, ENDE_W, TEIL_W, 1, TEIL_W), (BO, ENDE_O, TEIL_O, -1, TEIL_O))
        for B, a, f, aussen, offen in bahnen:
            G = B.b[0][1]
            dazu(glas, B, a, f, aussen, lambda s: B.rand(aussen, s), G)
            dazu(feld, B, a, offen, -aussen, lambda s: B.rand(-aussen, s), G)
            for sg in (-1, 1):
                dazu(plk, B, a if TEIL == "nord" else a + ABSENK, f, sg, lambda s: sg * (RAND + .38), G)
        if TEIL == "rampe":
            glas += bk.bend_places([[1, p[0], p[1], AW.y(p[0]) + UP + .01, q[0], q[1], AW.y(q[0]) + UP + .01] for p, q in zip(GLASLINIE[:-1], GLASLINIE[1:])], AW.biegen)
    elif TEIL == "suedrampe":
        for sg in (-1, 1):
            dazu(feld, BS, ENDE, ENDE_S, sg, lambda s: BS.rand(sg, s), BS.b[0 if sg < 0 else 1][1])
        dazu(plk, BS, ENDE, ENDE_S - ABSENK, 1, lambda s: RAND + .38, AW.y)
        # Die Fahrbahnen liegen bis 17 cm verschieden hoch, die Trennwand steht auf der tieferen
        L = bk.places(3.0, ENDE + .3, WAND_BIS, lambda _, s: TO(s) / 2, lambda s: min(GO(s), AW.y(s)), sides=(1,))
        dop += bk.bend_places(L, AW.biegen)
    else:
        for sg in (-1, 1):
            m, G = BS.b[0 if sg < 0 else 1]
            dazu(glas, BS, FUGE, GLAS_BIS, sg, lambda s: BS.rand(sg, s), G)
            dazu(feld, BS, GLAS_BIS, ENDE, sg, lambda s: BS.rand(sg, s), G)
            dazu(plk, BS, FUGE, ENDE, sg, lambda s: m(s) + sg * (RAND + .38), G)
        for sg, m, G in ((1, TO, GO), (-1, null, AW.y)):       # beide Seiten der Mittelkappe
            dazu(plk, BS, FUGE, KAPPE_BIS - .4, sg, lambda s: m(s) + sg * (RAND + .38), G)
        L = bk.places(3.0, KAPPE_BIS + .3, ENDE, lambda _, s: TO(s) / 2, lambda s: (GO(s) + AW.y(s)) / 2, sides=(1,))
        dop += bk.bend_places(L, AW.biegen)
    return glas, plk, dop, feld


def lampen():
    out = []
    STAND = LAMPEN_SR if TEIL == "suedrampe" else LAMPEN_S
    L = [(BW, 1, s, 4.3) for s in LAMPEN_W] + [(BO, -1, s, -4.02) for s in LAMPEN_O] if NORD else [(BS, 1, s, 4.30) for s in STAND] + [(BS, -1, s, TO(s) - 4.02) for s in STAND]
    for B, sg, s, t in L:
        if NORD and (s >= (TEIL_W if B is BW else TEIL_O)) != (TEIL == "nord"):
            continue
        p = B.achse.biegen([[s, t, B.g(sg, s) + UP]])[0]
        out.append([round(float(p[0]), 3), round(float(p[1]), 3), round(float(p[2]), 3), B.achse.drehung(s, sg)])
    return out


MATS = {"beton": ("#a8a196", .9, 0), "beton_hell": ("#b3ada0", .9, 0), "beton_brett": ("#968d7f", .9, 0), "verblender": ("#b0a48c", .9, 0), "rippen": ("#8f877a", .95, 0), "gesims": ("#a39b8e", .9, 0),
        "mittelkappe": ("#a59b8c", .9, 0), "bord_beton": ("#ada498", .9, 0), "asphalt": ("#5a5a5c", .9, 0), "rost": ("#3a3b3c", .6, .3), "gummi": ("#151515", .9, 0), "fuge": ("#6b665d", .9, 0), "dunkel": ("#1c1b19", .95, 0),
        "edelstahl": ("#9a9da0", .4, .7), "rohr": ("#5c5e5e", .4, .3), "stahl": ("#5a6063", .5, .3), "lager": ("#3f4446", .6, .3), "tuer_grau": ("#8f9698", .5, .2), "wandpfosten_hell": ("#c3c7c6", .45, .3),
        "wandpfosten_hell_fern": ("#c3c7c6", .45, .3), "sockelblech": ("#d3d6d4", .5, 0), "sockelblech_fern": ("#d3d6d4", .5, 0), "glas": ("#b9cbd0", .1, 0), "wandblock": ("#a39c8e", .9, 0), "wandblock_fern": ("#a39c8e", .9, 0), "planke": ("#9da2a4", .45, .6), "planke_fern": ("#9da2a4", .45, .6),
        "gelaender": ("#c9cccb", .5, .3), "gelaender_fern": ("#c9cccb", .5, .3), "mast": ("#4a4f54", .5, .3), "leuchte": ("#5b6064", .5, .3), "leuchte_licht": ("#f0ece0", .3, 0), **{n: ("#a09a8c", .7, 0) for n in FARBLAGEN}, "kollision": ("#ff00ff", 1, 0)}


def parts():
    {"nord": nord, "rampe": rampe, "sued": sued, "suedrampe": suedrampe}[TEIL]()


def zusammen(g=None):
    """Teile auf die Achsen biegen und die Ostrampe in dasselbe Modell übernehmen"""
    g = g or globals()
    for n, achse in (("k", g["AW"]), ("ko", g["AO"])):
        if not g[n].b:
            continue
        x = [p[0] for b in g[n].b.values() for p in b["p"]]
        # auf den Abschnittsgrenzen teilen, solange die Abschnitte noch gerade liegen; die ausgedünnte Fernfassung zusätzlich im Bogen
        abschnitte.schneide(g[n], abschnitte.marken(achse.biegen, min(x), max(x)) if g[n].grob else ())
        bk.bend(g[n], achse.biegen)
    if g["ko"].b:
        for q, v in g["ko"].b.items():
            t = g["k"].b.setdefault(q, {n: [] for n in v})
            for n in t:
                t[n].extend(v[n])


def main():
    kit.reset()
    parts()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris() + ko.tris(), "Kollision", kol.tris() + kolo.tris())
    zusammen()
    bk.bend(kol, AW.biegen)
    if kolo.b:
        bk.bend(kolo, AO.biegen)
    ao = dict(late=FARBLAGEN, skip=("dunkel", "fuge"))
    if not fast:
        k.split(("verblender", "beton_brett"), 5.0)
        k.bake_ao(rays=20, reach=6.0, **ao)
    k.build(MATS)
    if not fast:
        k.fern(__file__, MATS, zusammen, reach=6.0, **ao)
    glas, plk, dop, feld = reihen()
    w, p, d, r, l = glaswand(), planke(), betonwand(), gelaender(), bk.mast_lamp(MAST, .25)
    if not fast:
        w.bake_ao(rays=12, reach=.3, skip=("glas", "wandpfosten_hell_fern", "sockelblech_fern"))
        p.bake_ao(rays=12, reach=.3)
        r.bake_ao(rays=12, reach=.3, skip=("gelaender_fern",))
        l.bake_ao(rays=12, reach=.4, skip=("leuchte_licht",))
    w.build(MATS, "GLAS_")
    p.build(MATS, "PLANKE_")
    l.build(MATS, "LEUCHTE_")
    meta = {"GLAS": {"len": 2.0, "platz": glas}, "PLANKE": {"len": 2.0, "platz": plk}}
    if dop:
        if not fast:
            d.bake_ao(rays=12, reach=.3, skip=("dunkel",))
        d.build(MATS, "WAND_")
        meta["WAND"] = {"len": 3.0, "platz": dop}
    if feld:
        r.build(MATS, "FELD_")
    kol.build(MATS, "KOL_")
    if kolo.b:
        kolo.build(MATS, "KOL_O")
    kit.export(OUT)
    L = lampen()
    print("Glaswand", w.tris(), "x", len(glas), "Planke", p.tris(), "x", len(plk), "Mitte", d.tris(), "x", len(dop), "Geländer", r.tris(), "x", len(feld), "Leuchten", l.tris(), "x", len(L))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": feld, "reihen": meta,
               "einzeln": {"LEUCHTE": L}, "licht": {"LEUCHTE": [.55, MAST - .1, 0, 2.6, 0.0, 12.0]}},
              open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
