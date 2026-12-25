"""Sächsisches Ständehaus am Schlossplatz, Paul Wallot 1901 bis 1907.

Grundriss nach dem LoD2-Modell, Achsen und Gesimshöhen aus entzerrten Fotos der vier Fronten. Höhen zählen ab BASE_HEIGHT des
Spiels, das Modell steht also ohne Höhenversatz. Das Gelände fällt vom Terrassenniveau (5,8 m) an der Nordseite bis auf -2,2 m in
der Brühlschen Gasse, deshalb reichen alle Wände bis UNTEN.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *

OX, OZ = 640.0, -280.0
INFO = {"glied": .12, "file": "staendehaus.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 21.8, "zelle": 28.0, "boden": -.6,
        "notes": "Sächsisches Ständehaus: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos."}

UNTEN = -3.4
SO = 1.0                                     # Oberkante Sockel
G0, G1, G2, G3 = 11.78, 12.62, 12.95, 13.52  # unteres und oberes Gurtgesims
FR, KU, KO = 17.55, 19.05, 20.75             # Verdachungsgesims, Unter- und Oberkante Hauptgesims
AT = 21.92                                   # Oberkante Attika
FI = 29.75                                   # First und Flachdach

lok = lambda P: [(x - OX, z - OZ) for x, z in P]
A, B, C, D = lok([(593.4, -284.2), (662.3, -236.4), (687.1, -304.6), (611.1, -322.3)])
KX, KZ, KR = 506.015 - OX, -331.84 - OZ, 183.12
WB, WC = math.atan2(B[1] - KZ, B[0] - KX), math.atan2(C[1] - KZ, C[0] - KX)
LO = KR * abs(WC - WB)                       # Länge der gewölbten Ostfront


def ost(s, d=0.0):
    a = WB + (WC - WB) * s / LO
    return (KX + (KR + d) * math.cos(a), KZ + (KR + d) * math.sin(a))


SA, SC, SD = Wand([A, B]), Wand([C, D]), Wand([D, A])
VS, VR, VW, VT, VO = 2.4, 2.8, 1.3, 7.2, -.8     # Vorsprünge: Südmitte, Südrisalite, Westrisalit, Turmblock, Rücksprung Ostbogen
S1, S2, S3, S4 = 21.75, 29.0, 49.6, 56.85        # Teilung der Südfront
O1, O2 = 16.0, LO - 16.0                         # Eckrisalite der Ostfront
N1, N2, N3, N4, N5 = 10.6, 44.6, 47.6, 57.6, 61.3   # Nordostbau, Bogenfenster, Turmfeld, Turmblock, Feld westlich des Turms
W1, W2 = 12.42, 29.58                            # Westrisalit
VN = .35

# Ecke C mit vorgezogenem Nordostbau
_a, _b = np.array(ost(O2)), np.array(C)
_t, _n = (_b - _a) / np.linalg.norm(_b - _a), SC.n[0]
C2 = tuple(_b + _t * VN / (_t @ _n))


def waende():
    """alle Wandstücke im Umlauf Süd, Ost, Nord, West"""
    s, c, d = SA.xz, SC.xz, SD.xz
    L = [("S1", [A, s(S1)]), ("j", [s(S1), s(S1, VR)]), ("R1", [s(S1, VR), s(S2, VR)]), ("j", [s(S2, VR), s(S2, VS)]),
         ("SM", [s(S2, VS), s(S3, VS)]), ("j", [s(S3, VS), s(S3, VR)]), ("R2", [s(S3, VR), s(S4, VR)]), ("j", [s(S4, VR), s(S4)]), ("S2", [s(S4), B]),
         ("O1", [B, ost(O1)]), ("jo", [ost(O1), ost(O1, VO)]), ("OB", [ost(O1 + (O2 - O1) * i / 28, VO) for i in range(29)]), ("jo", [ost(O2, VO), ost(O2)]), ("O2", [ost(O2), C2]),
         ("N1", [C2, c(N1, VN)]), ("jn", [c(N1, VN), c(N1)]), ("N2", [c(N1), c(N2)]), ("jn", [c(N2), c(N2, VN)]), ("N3", [c(N2, VN), c(N3, VN)]),
         ("T3", [c(N3, VN), c(N3, VT)]), ("T1", [c(N3, VT), c(N4, VT)]), ("T2", [c(N4, VT), c(N4, VN)]), ("N5", [c(N4, VN), c(N5, VN)]), ("jn", [c(N5, VN), c(N5)]), ("N4", [c(N5), D]),
         ("W1", [D, d(W1)]), ("jw", [d(W1), d(W1, VW)]), ("WR", [d(W1, VW), d(W2, VW)]), ("jw", [d(W2, VW), d(W2)]), ("W2", [d(W2), A])]
    return [(n, Wand(p, glatt=(n == "OB"), ds=1.5)) for n, p in L]


GURT = [[(0, G0), (.07, G0 + .03), (.07, G0 + .14), (.16, G0 + .22), (.20, G0 + .34), (.30, G0 + .44), (.32, G0 + .62), (.26, G0 + .70), (.04, G1), (0, G1)],
        [(0, G2), (.08, G2 + .02), (.10, G2 + .12), (.22, G2 + .20), (.36, G2 + .26), (.36, G2 + .42), (.31, G2 + .50), (0, G3 + .02)]]
HAUPT = [(0, KU), (.09, KU + .03), (.09, KU + .13), (.05, KU + .16), (.05, KU + .74), (.52, KU + .76), (.55, KU + .80), (.55, KU + 1.08), (.60, KU + 1.13),
         (.66, KU + 1.18), (.74, KU + 1.40), (.82, KU + 1.48), (.82, KU + 1.62), (.78, KU + 1.66), (0, KO + .03)]
ATTIKA = [(-.02, KO), (.08, KO + .02), (.08, KO + .20), (.02, KO + .25), (0, KO + .27), (0, AT - .33), (.05, AT - .30), (.13, AT - .20), (.16, AT - .10), (.16, AT - .03), (.12, AT), (-.55, AT + .04), (-.55, AT - .4)]


class Haus:
    def __init__(self):
        g = self.g = Geo()
        g.age = .55
        self.W = waende()
        self.attikafenster = []
        self.w = {n: w for n, w in self.W if n not in ("j", "jo", "jn", "jw")}

    def felder(self, w, ops, y0, y1, schnitt=(), alt=.55, mat='Stone', ash=1.0, d=0.0):
        """Wand in Geschossbändern, jede Öffnung in ihrem Band"""
        ys = [y0] + [y for y in schnitt if y0 < y < y1] + [y1]
        for a, b in zip(ys, ys[1:]):
            self.g.panel(w, 0, w.L, a, b, [o for o in ops if a < (o.y0 + o.y1) / 2 < b], d=d, mat=mat, age=alt, ash=ash)

    # ---------- Regelachse der Flügel
    def achse(self, w, s, giebel, eg=True, mitte=True, alt=.52, kel=True):
        """drei Geschosse: vergittertes Erdgeschoss, schlichtes 1. Obergeschoss, 2. Obergeschoss mit Verdachung"""
        g, ops = self.g, []
        if eg:
            ops.append(fen(g, w, s, 1.5, 2.5, 5.05, frame=[(.20, 0), (.20, .05), (.03, .05), (0, .02)], gitter=True, alt=alt))
            schlussstein(g, w, s, 5.08, 5.75, .62, .40, .24, alt + .15)
            g.fig('kartusche', *self.punkt(w, s, 5.30, .16), w.yaw(s), .50)
        if kel:
            ops.append(fen(g, w, s, 1.1, -.35, .25, frame=None, dep=.45, d=.16, cols=1, rows=1, gitter=True, bank=False, alt=.7))
        if mitte:
            ops.append(fen(g, w, s, 1.45, 8.22, 10.68, frame=[(.20, 0), (.20, .05), (.03, .05), (0, .02)], alt=alt))
            schlussstein(g, w, s, 10.7, 11.35, .56, .36, .17, alt + .1)
        ops.append(fen(g, w, s, 1.57, G3 + .02, 16.5, frame=FT, ohren=True, bank=False, alt=alt - .08))
        for q in (-1, 1):
            g.box(w, s + q * 1.42 - .20, s + q * 1.42 + .20, G3, FR - .02, 0, .10, age=alt - .05, ash=0)
            konsole(g, w, s + q * 1.42, 16.75, FR, .26, .30, age=alt)
        g.box(w, s - 1.0, s + 1.0, 16.92, FR - .02, 0, .06, age=alt - .1, ash=0)
        y = FR + .36
        if giebel == 'drei':
            haube(g, w, s, y, 3.3, 'drei', .82, .24, .52, age=alt + .28)
            giebelfeld(g, w, s, y, 3.1, .78, .10, alt)
        else:
            haube(g, w, s, y - .02, 3.1, 'gerade', 0, .14, .46, age=alt + .28)
            g.fig('kartusche', *self.punkt(w, s, y - .15, .10), w.yaw(s), 1.35)
            for q in (-1, 1):
                g.scheibe(w, s + q * .98, y + .34, [(.34, .02), (.34, .20), (.24, .26), (.14, .18), (0, .28)], 12, sq=(1.15, .85), age=alt + .3, ash=0)
        return ops

    def punkt(self, w, s, y, d):
        x, z = w.xz(s, d)
        return x, y, z

    def verdachung(self, w, s0, s1, alt=.62):
        """durchlaufendes Gesims in Höhe der Fensterverdachungen"""
        self.g.sweep('Stone', w.teil(s0, s1), [(0, FR - .06), (.06, FR - .04), (.06, FR + .06), (.16, FR + .16), (.24, FR + .22), (.24, FR + .32), (0, FR + .38)], age=alt, ash=0)

    def fries(self, w, s0, s1, kopf=(), alt=.66):
        """Kragsteine unter dem Hauptgesims, dazwischen kleine Köpfe"""
        x = s0
        for k in list(kopf) + [None]:
            e = k - .30 if k is not None else s1
            if e - x > .4:
                konsolfries(self.g, w, x, e, KU + .18, KU + .74, .46, alt=alt)
            if k is not None:
                self.g.fig('maske', *self.punkt(w, k, KU + .08, .05), w.yaw(k), .60)
                x = k + .30
        self.verdachung(w, s0, s1)

    def attika_feld(self, w, S, alt=.8):
        """Postamente der Attika über den Achsen, dazwischen Rankenfelder"""
        g = self.g
        P = []
        for s in S:
            g.box(w, s - .42, s + .42, KO + .02, AT - .28, 0, .12, age=alt + .05, ash=0)
            P.append(s)
        for a, b in zip(P, P[1:]):
            if b - a > 1.6:
                ranke(g, w, a + .5, b - .5, KO + .30, AT - .36, 0.0, alt)

    # ---------- Westfront
    def west(self):
        g = self.g
        a, b = self.w["W1"], self.w["W2"]
        m = SD.L / 2
        S = [m - 18.25, m - 14.35, m - 10.45]
        oa = [o for i, s in enumerate(S) for o in self.achse(a, s, 'drei' if i != 1 else 'kart', kel=False)]
        S2_ = [m + 10.45 - W2, m + 14.35 - W2, m + 18.25 - W2]
        ob = [o for i, s in enumerate(S2_) for o in self.achse(b, s, 'drei' if i != 1 else 'kart', kel=(i == 1))]
        for w, ops, sp in ((a, oa, S), (b, ob, S2_)):
            self.felder(w, ops, SO - .02, G0 + .1, (6.6,), .56)
            self.felder(w, ops, G0 + .1, KU + .1, (), .50)
            self.felder(w, [o for o in ops if o.y1 < 1], UNTEN, SO, (), .78, d=.16)
            self.fries(w, .05, w.L - .05, [(p + q) / 2 for p, q in zip(sp, sp[1:])])
            self.attika_feld(w, [.55] + [(p + q) / 2 for p, q in zip(sp, sp[1:])] + [w.L - .5])
        self.westrisalit()
        # Ecksäulen auf der Attika, die nördliche ist erneuert und hell
        for w, s, alt in ((a, .45, .12), (b, b.L - .45, .92)):
            self.ecksaeule(w, s, alt)
        for s in (3.9, 6.7, 9.4):
            x, z = SD.xz(s, 6.0)
            g.lathe('Zink', (x, z), [(.075, -.6), (.07, 3), (.045, 9.4), (.09, 9.42), (.09, 9.52), (0, 9.58)], 10, **N0)
        for w, s in ((a, a.L - .22), (b, .22)):
            rohr(g, w, s, SO, KU - .2)

    def ecksaeule(self, w, s, alt):
        g = self.g
        x, z = w.xz(s, -.35)
        q = lambda h: [(x - h, z + h), (x + h, z + h), (x + h, z - h), (x - h, z - h)]
        yaw = w.yaw(s)
        c, n = math.cos(yaw), math.sin(yaw)
        dreh = lambda P: [(x + (px - x) * c + (pz - z) * n, z - (px - x) * n + (pz - z) * c) for px, pz in P]
        g.sweep('Stone', dreh(q(.52)), [(-.30, AT + .002), (.10, AT + .002), (.10, AT + .16), (0, AT + .22), (0, AT + .95), (.07, AT + 1.0), (.10, AT + 1.10), (-.5, AT + 1.14)], closed=True, age=alt, ash=0)
        g.lathe('Stone', (x, z), [(.47, AT + 1.1), (.47, AT + 1.2), (.38, AT + 1.3), (.42, AT + 1.38), (.34, AT + 1.46), (.33, AT + 1.9), (.36, AT + 1.95), (.36, AT + 2.03), (.32, AT + 2.08),
                                  (.27, AT + 3.7), (.32, AT + 3.74), (.32, AT + 3.80), (.27, AT + 3.84), (.36, AT + 4.0)], 18, age=alt, ash=0)
        for k in range(4):
            a = yaw + math.pi / 4 + k * math.pi / 2
            wx = Wand([(x + math.cos(a) * .30 - math.sin(a), z - math.sin(a) * .30 - math.cos(a)), (x + math.cos(a) * .30 + math.sin(a), z - math.sin(a) * .30 + math.cos(a))])
            g.scheibe(wx, 1.0, AT + 3.95, [(.13, -.12), (.13, .10), (.07, .13), (0, .10)], 10, age=alt, ash=0)
        g.sweep('Stone', dreh(q(.36)), [(0, AT + 4.0), (.10, AT + 4.05), (.10, AT + 4.18), (-.36, AT + 4.22)], closed=True, age=alt, ash=0)
        g.fig('vase', x, AT + 4.18, z, yaw, .85)

    def westrisalit(self):
        """Säulenportal mit großem Bogen, dreiteiliges Mittelfenster, geschweifter Giebel mit Landeswappen"""
        g, w = self.g, self.w["WR"]
        m, alt = w.L / 2, .42
        E = [m - 7.45, m - 4.4, m + 4.4, m + 7.45]
        ops = []
        # schmale Fenster zwischen den Säulen
        for s in (m - 5.93, m + 5.93):
            ops.append(fen(g, w, s, 1.12, 2.65, 5.15, frame=[(.20, 0), (.20, .07), (.03, .07), (0, .02)], gitter=True, alt=alt))
            schlussstein(g, w, s, 5.2, 6.3, .60, .42, .28, alt + .1)
            for q in (-1, 1):
                g.box(w, s + q * .50 - .14, s + q * .50 + .14, 5.36, 6.25, 0, .10, age=alt, ash=0)
            for q in (-1, 1):
                konsole(g, w, s + q * .52, 2.05, 2.45, .16, .20, age=alt + .1)
            g.box(w, s - .85, s + .85, 9.0, 10.55, 0, .06, age=alt - .08, ash=0)
            ops.append(fen(g, w, s, 1.25, 14.0, 17.1, frame=FA, alt=alt))
        # Kämpfergesims läuft über das ganze Erdgeschoss
        KP = [(0, 8.18), (.07, 8.2), (.07, 8.34), (.14, 8.42), (.22, 8.48), (.22, 8.62), (0, 8.68)]
        o = Op(m, 5.0, .15, 8.68, 'arch', n=26)
        for a, b in ((0, E[0] - .5), (E[0] + .5, E[1] - .5), (E[1] + .5, o.a - .02), (o.b + .02, E[2] - .5), (E[2] + .5, E[3] - .5), (E[3] + .5, w.L)):
            if b - a > .1:
                g.sweep('Stone', [(a, 0), (b, 0)], KP, w=w, caps=True, age=alt + .15, ash=0)
        # Portalbogen mit Archivolte und tiefer Laibung
        ko = [p for p in o.contour() if p[1] >= 8.66]
        g.sweep('Stone', ko, [(.92, 0), (.92, .16), (.80, .20), (.72, .11), (.40, .11), (.36, .17), (.10, .17), (.05, .10), (0, .10), (0, 0)], w=w, plane='v', caps=True, age=alt + .02, ash=0)
        T = 1.7
        g.sweep('Stone', o.contour(), [(0, 0), (0, -T)], w=w, plane='v', age=alt - .1, ash=1.0)
        ops.append(o)
        self.felder(w, ops, SO - .02, 13.4, (), alt) if False else None
        lo, hi = [q for q in ops if q.y1 < 8], [q for q in ops if q.y0 > 13]
        # Erdgeschosszone bis zum Gurt: der große Bogen reicht durch beide Bänder, deshalb ein gemeinsames Feld
        g.panel(w, 0, w.L, SO - .02, 13.6, lo + [o], age=alt, ash=1.0)
        g.panel(w, 0, w.L, 13.6, KU + .1, hi + [self.mittelfenster(w, m, alt)], age=alt - .02, ash=1.0)
        for a, b in ((0, o.a), (o.b, w.L)):
            g.rect(w, a, b, UNTEN, SO, .16, age=.75, ash=1.0)
            g.box(w, a, b, SO - .06, SO + .05, 0, .22, age=.8, ash=0)
        self.portal(w, m, T, alt)
        # Kolossalsäulen auf Postamenten
        for s in E:
            q = .92
            g.sweep('Stone', [(s - q, -.4), (s - q, 1.18), (s + q, 1.18), (s + q, -.4)], [(.06, UNTEN), (.06, .10), (0, .16), (0, SO - .16), (.07, SO - .10), (.07, SO + .02), (-.3, SO + .05)], w=w, age=.68, ash=0)
            g.box(w, s - q, s + q, SO, SO + .04, -.3, 1.15, faces='t', age=.7, ash=0)
            dorisch(g, w, s, .42, .60, SO + .03, 10.72, alt=.50)
            g.pilaster(w, s, 1.16, .12, SO, 10.72, hb=.4, hc=.6, cap=False, age=alt, ash=1.0)
        # Gebälk über den Säulenpaaren mit Triglyphen, darüber Altan für die Standbilder
        for a, b in ((E[0], E[1]), (E[2], E[3])):
            a, b = a - .82, b + .82
            v = 1.08
            pth = [(a, 0), (a, v), (b, v), (b, 0)]
            g.sweep('Stone', pth, [(-.4, 10.70), (0, 10.70), (0, 10.98), (.05, 11.0), (.05, 11.36), (.10, 11.40), (.10, 11.50), (.01, 11.54), (.01, 12.44), (.06, 12.48), (.10, 12.58), (.42, 12.64), (.46, 12.68), (.46, 12.88),
                                          (.52, 12.94), (.60, 13.08), (.60, 13.18), (.55, 13.22), (-.5, 13.30)], w=w, age=.70, ash=0)
            triglyphen(g, w, a + .02, b - .02, 11.56, 12.44, v + .01, 5, .58)
            g.sweep('Stone', pth, [(-.12, 13.22), (-.12, 13.95), (-.06, 13.99), (-.06, 14.08), (-1.2, 14.10)], w=w, age=.74, ash=0)
            g.box(w, a + .1, b - .1, 14.0, 14.09, 0, v - .08, faces='t', age=.8, ash=0)
        # Gurt schwingt als flacher Bogen über den Portalbogen
        xs = np.linspace(-3.5, 3.5, 25)
        yy = 12.62 + .62 * np.cos(np.clip(xs / 3.0, -1, 1) * math.pi / 2) ** 1.2
        g.sweep('Stone', [(m + x, y) for x, y in zip(xs, yy)], [(.62, 0), (.62, .62), (.50, .62), (.44, .50), (.30, .44), (.26, .20), (.08, .14), (0, .10), (0, 0)], w=w, plane='v', age=.72, ash=0)
        g.fig('maske', *self.punkt(w, m, 11.35, .10), w.yaw(m), 1.15)
        for q in (-1, 1):
            girlande(g, w, m + q * .55, m + q * 1.75, 12.25, .34, .12, .11, alt)
        for s, f in zip(E, ('heil_h', 'heil_d', 'heil_c', 'heil_g')):
            g.pfosten(w, s, .95, 14.08, .42, .9, d=.42, age=.8)
            g.fig(f, *self.punkt(w, s, 14.5, .42), w.yaw(s), 2.95)
            g.pilaster(w, s, 1.12, .26, 14.1, KU + .72, hb=.36, hc=.80, age=.45, ash=1.0)
        # Gebälkzone des Risalits mit glattem Fries
        g.sweep('Stone', w.teil(0, w.L), [(0, KU - .02), (.30, KU + .70), (.30, KU + .78), (0, KU + .8)], age=.7, ash=0)
        self.westgiebel(w, m)

    def mittelfenster(self, w, m, alt):
        """dreiteiliges Fenster des Sitzungssaals mit steinernen Pfosten"""
        g = self.g
        o = Op(m, 3.75, 14.0, 17.75)
        g.raum = 1
        g.fenster(w, o, .55, frame=[(.42, 0), (.42, .16), (.34, .20), (.26, .20), (.22, .12), (.08, .12), (.04, .05), (0, .05)], cols=1, rows=1, glas='GlasHaus', holz=None, age=alt, ash=0)
        g.raum = 0
        zz = -.53
        for q in (-1, 1):
            g.box(w, m + q * .98 - .15, m + q * .98 + .15, 14.0, 17.75, zz, .02, c=.04, faces='flr', age=alt, ash=0)
        for a, b in ((o.a, m - 1.13), (m - .83, m + .83), (m + 1.13, o.b)):
            g.sweep('Rahmen', [(a, 14.0), (a, 17.75), (b, 17.75), (b, 14.0)], [(0, .06), (-.09, .06), (-.09, 0)], w=w, plane='v', base=zz, **N0)
            g.box(w, a, b, 15.75, 15.92, zz, zz + .11, 'Rahmen', faces='ftb', **N0)
            g.box(w, a, b, 14.0, 14.12, zz, zz + .06, 'Rahmen', faces='ft', **N0)
            if b - a > 1.2:
                g.box(w, (a + b) / 2 - .05, (a + b) / 2 + .05, 14.0, 17.75, zz, zz + .07, 'Rahmen', faces='flr', **N0)
        for q in (-1, 1):
            g.box(w, m + q * 2.42 - .14, m + q * 2.42 + .14, 17.2, 18.2, 0, .14, age=alt, ash=0)
            konsole(g, w, m + q * 2.38, 17.55, 18.3, .28, .36, age=alt + .1)
        haube(g, w, m, 18.32, 5.4, 'gerade', 0, .22, .56, age=.68)
        g.fig('kartusche', *self.punkt(w, m, 17.95, .20), w.yaw(m), 1.75)
        for q in (-1, 1):
            g.scheibe(w, m + q * 1.1, 18.85, [(.40, .02), (.40, .24), (.28, .30), (.16, .2), (0, .32)], 12, sq=(1.2, .8), age=.6, ash=0)
        return o

    def portal(self, w, m, T, alt):
        """Rückwand der Bogennische: Tür mit Dreiecksgiebel, darüber das Lünettenfenster"""
        g = self.g
        K = dict(age=alt - .1, ash=0)
        wi = Wand([w.xz(m - 2.52, -T), w.xz(m + 2.52, -T)])
        c = 2.52
        t = Op(c, 2.5, .75, 5.35)
        g.sweep('Stone', t.contour(), [(.30, 0), (.30, .10), (.20, .14), (.12, .06), (.04, .06), (0, .02), (0, -.35)], w=wi, plane='v', caps=True, **K)
        tuer(g, wi, c, 2.5, .75, 5.35, -.33)
        lu = Op(c, 4.3, 7.95, 8.75, 'arch', n=24)
        g.fenster(wi, lu, .30, frame=[(.16, 0), (.16, .07), (.05, .07), (0, .02)], cols=6, rows=3, bar=.06, glas='GlasHaus', holz='Rahmen', **K)
        # zwei Bänder, weil Tür und Lünette übereinander liegen
        g.panel(wi, 0, wi.L, .1, 6.8, [t], age=alt - .1, ash=1.0)
        g.panel(wi, 0, wi.L, 6.8, 8.7, [Op(c, 4.3, 7.95, 8.7)], age=alt - .1, ash=1.0)
        s = lu.ss()
        r = np.sqrt(np.maximum(0, 2.52 ** 2 - (s - c) ** 2))
        g.between(wi, s, np.maximum(lu.hi(s), 8.7), 8.7 + r, 0, age=alt - .1, ash=0)
        for q in (-1, 1):
            # beiderseits der Lünette bis an den Bogenrand
            s = c + q * np.linspace(2.15, 2.52, 6)[::q]
            g.between(wi, s, np.full(6, 8.69), 8.7 + np.sqrt(np.maximum(0, 2.52 ** 2 - (s - c) ** 2)), 0, age=alt - .1, ash=0)
        for q in (-1, 1):
            g.pilaster(wi, c + q * 1.95, .52, .30, .75, 5.6, hb=.3, hc=.45, full=False, **K)
            g.box(wi, c + q * 1.95 - .36, c + q * 1.95 + .36, .1, .75, 0, .42, **K)
        g.sweep('Stone', [(c - 2.3, 0), (c - 2.3, .36), (c + 2.3, .36), (c + 2.3, 0)], profil_gebaelk(5.6, 6.42, .32)[:-1] + [(-.3, 6.44)], w=wi, age=alt + .1, ash=0)
        haube(g, wi, c, 6.44, 4.95, 'drei', 1.05, .24, .74, age=alt + .18)
        giebelfeld(g, wi, c, 6.42, 4.8, 1.0, .40, alt)
        g.scheibe(wi, c, 6.78, [(.24, .40), (.22, .52), (.1, .48), (0, .56)], 12, sq=(1.3, .8), **K)
        # Stufen, vorn um die Nische herumgeführt
        for i in range(4):
            y = .15 + .2 * i
            g.box(w, m - 2.5, m + 2.5, UNTEN if i == 0 else y - .2, y, -T, [1.65, 1.25, .85, -.75][i], age=.72, ash=0, faces='flrt')
        # Schrifttafeln neben dem Portal
        for q in (-1, 1):
            g.box(w, m + q * 3.28 - .26, m + q * 3.28 + .26, 1.9, 2.75, 0, .05, 'Bronze', age=.4, ash=0)

    def westgiebel(self, w, m):
        g, alt = self.g, .80
        y0 = AT + .02
        # Postamente mit liegenden Gruppen
        for q in (-1, 1):
            a, b = sorted((m + q * 4.05, m + q * 8.5))
            g.sweep('Stone', [(a, -1.6), (a, .18), (b, .18), (b, -1.6)], [(0, KO), (0, AT + .10), (.10, AT + .16), (.16, AT + .34), (.16, AT + .44), (-.6, AT + .48)], w=w, age=alt, ash=0)
            g.box(w, a, b, AT + .40, AT + .46, -1.6, .1, faces='tlr', age=.9, ash=0)
            yw = w.yaw(m)
            y = AT + .45
            for s, d, n, sc, dr in ((6.55, -.55, 'mars' if q > 0 else 'demeter', 2.85, 0), (4.85, -.35, 'putto_a' if q > 0 else 'putto_b', 1.85, .4)):
                g.fig(n, *self.punkt(w, m + q * s, y - .03, d), yw + q * dr, sc)
        # Giebelkörper
        h, ty = 3.95, 27.15
        wf = Wand([w.xz(m - h, -.10), w.xz(m + h, -.10)])
        t = 2.3
        for y, e in ((y0, 0),):
            g.panel(wf, 0, wf.L, KO, ty + .1, [], age=.62, ash=1.0)
        for a, b in (((0, -t), (0, 0)), ((wf.L, 0), (wf.L, -t))):
            ws = Wand([wf.xz(*a), wf.xz(*b)])
            g.panel(ws, 0, ws.L, KO, ty + .1, [], age=.8, ash=1.0)
        # geschweifte Anläufe seitlich
        for q in (-1, 1):
            u = np.linspace(0, 1, 12)
            pts = [(q * (h + 1.05 * (1 - v) ** 2.6), AT + .4 + 3.0 * v) for v in u]
            V, N = w.map(np.array([[m + p[0]] * 2 for p in pts]), np.array([[p[1]] * 2 for p in pts]), np.tile([-.15, -1.5], (12, 1)),
                         np.repeat(np.array([[q * .7, .7, 0]] * 12)[:, None], 2, 1))
            g.grid('Stone', V, N, np.stack([np.tile([0, 1.35], (12, 1)), np.array([[p[1]] * 2 for p in pts])], -1), age=.88, ash=0)
            for d, nz in ((-.15, 1), (-1.5, -1)):
                S = np.array([[m + q * h, m + p[0]] for p in pts])
                V, N = w.map(S, np.array([[p[1]] * 2 for p in pts]), np.full((12, 2), d), np.tile([0, 0, nz], (12, 2, 1)).astype(float))
                g.grid('Stone', V, N, np.stack([S, np.array([[p[1]] * 2 for p in pts])], -1), age=.8, ash=0)
            g.scheibe(w, m + q * (h + .72), AT + .85, [(.42, -.6), (.42, -.02), (.30, .06), (.18, -.04), (0, .08)], 14, age=.88, ash=0)
        # Pilaster mit Rustikabändern
        for s in (.75, 2.05, wf.L - 2.05, wf.L - .75):
            g.pilaster(wf, s, .86, .20, AT + .3, ty - .35, hb=.36, hc=.55, full=False, age=.68, ash=0)
            for y in np.arange(AT + 1.1, ty - 1.4, .92):
                g.box(wf, s - .48, s + .48, y, y + .46, 0, .28, c=.03, age=.72, ash=0)
        kr = [(.75, 1.05, .24), (2.05, 1.05, .24), (wf.L - 2.05, 1.05, .24), (wf.L - .75, 1.05, .24)]
        k1 = kropf(wf, kr)
        seite = lambda P: [wf.xz(0, -t)] + P + [wf.xz(wf.L, -t)]
        g.sweep('Stone', seite(k1), [(0, ty - .4), (.06, ty - .38), (.06, ty - .16), (.14, ty - .08), (.14, ty), (.04, ty + .02), (.04, ty + .28), (.30, ty + .34), (.42, ty + .40), (.42, ty + .54), (.52, ty + .66), (.52, ty + .74), (-.3, ty + .78)], age=.9, ash=0)
        # Landeswappen im Mittelfeld
        yw = w.yaw(m)
        g.fig('landeswappen', *self.punkt(wf, wf.L / 2, AT + .45, .10), yw, 5.9)
        # Segmentgiebel, in der Mitte unterbrochen
        yb, R, hw = ty + .74, 0, 4.75
        ris = 2.05
        r = (hw * hw + ris * ris) / (2 * ris)
        f = lambda x: yb + ris - r + np.sqrt(np.maximum(0, r * r - x * x))
        PR = [(.46, -.10), (.46, .62), (.36, .62), (.30, .48), (.18, .42), (.14, .18), (.02, .10), (0, 0), (0, -.10)]
        for a, b in ((-hw, -1.75), (1.75, hw)):
            xs = np.linspace(a, b, 12)
            g.sweep('Stone', [(wf.L / 2 + x, float(f(x))) for x in xs], PR, w=wf, plane='v', caps=True, age=.92, ash=0)
        xs = np.linspace(-hw + .1, hw - .1, 25)
        g.between(wf, wf.L / 2 + xs, np.full(25, yb - .05), f(xs) + .42, .04, age=.75, ash=0)           # bis unter das Tonnendach
        # Tonnendach dahinter, bindet in das Hauptdach ein
        xs = np.linspace(-hw - .15, hw + .15, 23)
        S_, D_ = np.meshgrid(wf.L / 2 + xs, [.1, -3.0, -6.2, -9.4], indexing='ij')
        yy = np.maximum(f(xs) + .44, yb)
        nn = np.stack([xs / r, np.sqrt(1 - (xs / r) ** 2), np.zeros_like(xs)], 1)
        V, N = wf.map(S_, np.repeat(yy[:, None], 4, 1), D_, np.repeat(nn[:, None], 4, 1))
        g.grid('RoofMetal', V, N, np.stack([D_, S_], -1), age=.55, ash=0)
        for x, q in ((wf.L / 2 - hw - .08, 0), (wf.L / 2 + hw + .08, 1)):
            for d0, d1, u0 in ((-9.4, -t, AT - .2), (-t, .04, yb - .03)):          # vorn nur oberhalb des Giebelgesimses
                ws = Wand([wf.xz(x, d0), wf.xz(x, d1)]) if q == 0 else Wand([wf.xz(x, d1), wf.xz(x, d0)])
                g.rect(ws, 0, ws.L, u0, yb + .37, 0, 'RoofMetal', age=.6, ash=0)
            wq = Wand([wf.xz(x, -t), wf.xz(0, -t)]) if q == 0 else Wand([wf.xz(wf.L, -t), wf.xz(x, -t)])
            g.rect(wq, 0, wq.L, AT - .2, yb, 0, 'RoofMetal', age=.6, ash=0)             # Stirn neben dem schmaleren Giebelkörper
            # der Bogen steht seitlich 88 cm über den Giebelkörper hinaus: Untersicht
            g.poly('RoofMetal', [(wf.xz(s, d)[0], yb - .03, wf.xz(s, d)[1]) for s, d in ((x, -t), (x, .04), (x + (.6 if q == 0 else -.6), .04), (x + (.6 if q == 0 else -.6), -t))], n=(0, -1, 0), age=.7, ash=0)
        wr = Wand([wf.xz(wf.L / 2 + hw + .1, -9.35), wf.xz(wf.L / 2 - hw - .1, -9.35)])
        xs = np.linspace(-hw, hw, 15)
        g.between(wr, wr.L / 2 + xs, np.full(15, AT), f(xs) + .42, 0, 'RoofMetal', age=.6, ash=0)
        # Aufsatz: Nische mit Figurengruppe unter einer Muschel
        c, b = wf.L / 2, 1.78
        yo = 32.0
        ya = yb + .55
        for q in (-1, 1):
            g.sweep('Stone', [(c + q * 1.4 - .42, -1.3), (c + q * 1.4 - .42, .42), (c + q * 1.4 + .42, .42), (c + q * 1.4 + .42, -1.3)],
                    [(.10, yb - .3), (.10, ya + .1), (0, ya + .2), (0, yo - .4), (.06, yo - .36), (.10, yo - .2), (.26, yo - .1), (.26, yo + .06), (-.4, yo + .1)], w=wf, closed=True, age=.92, ash=0)
            konsole(g, wf, c + q * 1.4, ya + .5, yo - .5, .5, .34, d=0) if False else None
            g.fig('atlant_l' if q < 0 else 'atlant_r', *self.punkt(wf, c + q * .72, ya + .12, .22), yw - q * .35, 2.3)
        schacht(g, wf, c - 1.4, c + 1.4, yb - .3, yo + .1, -1.3, -.35, age=.92, ash=0)
        g.box(wf, c - 1.5, c + 1.5, yb - .3, ya + .15, -.4, .55, age=.92, ash=0)
        g.fig('juengling', *self.punkt(wf, c, ya + .12, .45), yw, 2.45)
        a = np.linspace(0, math.pi, 13)
        for i, k in enumerate(a):       # Muschelrippen
            g.tube('Stone', [self.punkt(wf, c - math.cos(k) * q * 1.75, yo + math.sin(k) * q * 1.35, .30 - .55 * q * q) for q in np.linspace(.05, 1, 6)], [.10, .11, .13, .15, .17, .15], 6, age=.85, ash=0)
        th = np.linspace(0, math.pi, 17)
        g.sweep('Stone', [(c - math.cos(k) * 1.8, yo + math.sin(k) * 1.4) for k in th], [(.12, -1.3), (.12, -.1), (0, 0), (-.2, -.1), (-.2, -.5)], w=wf, plane='v', age=.92, ash=0)
        g.between(wf, c - np.cos(th) * 1.75, np.full(17, yo), yo + np.sin(th) * 1.38, -.42, age=.9, ash=0)
        g.between(wf, c - np.cos(th) * 1.8, np.full(17, yo), yo + np.sin(th) * 1.4, -1.28, age=.9, ash=0)
        wh = Wand([wf.xz(c + 2.0, -1.3), wf.xz(c - 2.0, -1.3)])            # Rückseite der Muschel, vom Hauptdach her sichtbar
        g.between(wh, 2.0 - np.cos(th) * 1.92, np.full(17, yo), yo + np.sin(th) * 1.52, 0, age=.9, ash=0)
        g.lathe('Stone', wf.xz(c, -.4), [(.34, yo + 1.4), (.30, yo + 1.6), (.14, yo + 1.7), (.10, yo + 1.85), (.20, yo + 1.95), (0, yo + 2.2)], 10, age=.95, ash=0)
        for k in range(5):
            a = math.pi / 2 + (k - 2) * .62
            g.tube('Stone', [self.punkt(wf, c + math.cos(a) * q, yo + 2.0 + math.sin(a) * q, -.4) for q in (.05, .3, .5)], [.09, .07, .02], 5, age=.95, ash=0)

    # ---------- Südfront an der Augustusstraße
    def sued(self):
        g = self.g
        a, b = self.w["S1"], self.w["S2"]
        Sa = [2.9 + 3.85 * i for i in range(5)]
        oa = [o for i, s in enumerate(Sa) for o in self.achse(a, s, 'drei' if i % 2 == 0 else 'kart', kel=(i % 2 == 1))]
        Sb = [2.45 + 3.7 * i for i in range(5)]
        ob = [o for i, s in enumerate(Sb) for o in self.achse(b, s, 'drei' if i % 2 == 0 else 'gerade', kel=False)]
        # Südostecke: vorgezogenes, fast fensterloses Eckfeld mit Bogenportal
        e0 = 21.5
        for (w, ops, sp, ende) in ((a, oa, Sa, a.L), (b, ob, Sb, e0)):
            we = Wand([w.xz(0), w.xz(ende)])
            self.felder(we, ops, SO - .02, G0 + .1, (6.6,), .56)
            self.felder(we, ops, G0 + .1, KU + .1, (), .48)
            self.felder(we, [o for o in ops if o.y1 < 1], UNTEN, SO, (), .8, d=.16)
            self.fries(we, .05, ende - .05, [(p + q) / 2 for p, q in zip(sp, sp[1:])])
            self.attika_feld(we, [.5] + [(p + q) / 2 for p, q in zip(sp, sp[1:])] + [ende - .5])
        we = Wand([b.xz(e0), b.xz(b.L)])
        s = 24.0 - e0
        t = Op(s, 1.55, -.55, 4.05, 'arch')
        g.sweep('Stone', t.contour(), [(.34, 0), (.34, .10), (.26, .14), (.18, .07), (.05, .07), (0, .02), (0, -.6)], w=we, plane='v', caps=True, age=.5, ash=0)
        wt = Wand([we.xz(t.a, -.58), we.xz(t.b, -.58)])
        tuer(g, wt, t.w / 2, t.w, -.55, 2.75, .02)
        g.box(wt, 0, t.w, 2.75, 2.95, 0, .16, age=.5, ash=0)
        ss = t.ss()
        g.between(we, ss, np.full_like(ss, 2.95), t.hi(ss), -.56, 'GlasHaus', **N0)
        gitter_(g, we, Op(s, 1.5, 2.98, 4.05, 'arch'), -.45, .11)
        for i in range(4):
            g.box(we, s - 1.15 - .28 * (3 - i), s + 1.15 + .28 * (3 - i), UNTEN if i == 0 else -1.4 + .2 * i, -1.15 + .2 * i, -.6, .30 + .32 * (3 - i), age=.7, ash=0)
        f1 = fen(g, we, s, 1.35, 8.45, 11.1, frame=[(.20, 0), (.20, .05), (.03, .05), (0, .02)], alt=.45)
        schlussstein(g, we, s, 11.12, 11.7, .56, .36, .2, .5)
        f2 = fen(g, we, s, 1.4, G3 + .05, 17.0, frame=FT, ohren=True, bank=False, alt=.42)
        haube(g, we, s, 17.95, 2.7, 'gerade', 0, .22, .5, age=.75)
        for q in (-1, 1):
            konsole(g, we, s + q * 1.0, 17.2, 17.95, .24, .32, age=.5)
        g.panel(we, 0, we.L, SO - .02, 7.0, [t], age=.60, ash=1.0)
        g.panel(we, 0, we.L, 7.0, G0 + .1, [f1], age=.56, ash=1.0)
        g.panel(we, 0, we.L, G0 + .1, KU + .1, [f2], age=.46, ash=1.0)
        for x0, x1 in ((0, t.a - .34), (t.b + .34, we.L)):
            g.rect(we, x0, x1, UNTEN, SO, .16, age=.8, ash=1.0)
        self.attika_feld(we, [])
        rohr(g, a, a.L - .25, SO, KU - .2)
        rohr(g, b, .25, SO - 1.6, KU - .2)
        for n in ("R1", "R2"):
            self.suedrisalit(self.w[n])
        self.suedmitte()

    def bossenfenster(self, w, s, br, y0, y1, breit, alt=.45):
        """Fenster in einem Rahmen aus geschichteten Quadern mit fünfteiligem Keilsteinsturz"""
        g = self.g
        o = fen(g, w, s, br, y0, y1, frame=None, bank=False, alt=alt - .1)
        b0, b1 = br / 2 + .10, breit / 2
        for q in (-1, 1):
            rustika(g, w, s + q * (b0 + b1) / 2, b1 - b0, y0 - .42, y1 + .02, .13, tief=.05, mat='Stone', h=.42, age=alt)
        # Sturz: Keilsteine, der mittlere ragt vor
        for i, (u0, u1, v0, v1, h, d) in enumerate(((-1.0, -.62, -1.0, -.78, .62, .13), (-.62, -.22, -.74, -.26, .84, .15), (-.20, .20, -.26, .26, 1.12, .24), (.22, .62, .26, .74, .84, .15), (.62, 1.0, .78, 1.0, .62, .13))):
            k = b1
            p = [(s + u0 * k, y1 + .03), (s + v0 * k, y1 + h), (s + v1 * k, y1 + h), (s + u1 * k, y1 + .03)]
            p = [(p[0][0] + .012, p[0][1]), (p[1][0] + .012, p[1][1]), (p[2][0] - .012, p[2][1]), (p[3][0] - .012, p[3][1])]
            g.sweep('Stone', p, [(0, 0), (0, d - .04), (-.04, d)], w=w, plane='v', closed=True, age=alt, ash=0)
            c = np.array(p).mean(0)
            q_ = c + (np.array(p) - c) * np.array([1 - .08 / max(.2, abs(p[2][0] - p[1][0])), 1 - .08 / h])
            V, N = w.map(q_[:, 0], q_[:, 1], np.full(4, d), np.repeat([[0, 0, 1.0]], 4, 0))
            g.add('Stone', V, N, q_, [(0, 1, 2), (0, 2, 3)], age=alt, ash=0)
        g.box(w, s - b1 + .12, s + b1 - .12, y0 - .26, y0, 0, .30, age=.85, ash=0)
        return o

    def suedrisalit(self, w):
        """Eckrisalit mit Rustikakanten, Bossenädikula im zweiten Obergeschoss und Aussichtstürmchen"""
        g, m = self.g, w.L / 2
        ops = [self.bossenfenster(w, m, 1.75, 1.9, 4.75, 3.3, .5), self.bossenfenster(w, m, 1.75, 8.22, 10.65, 3.3, .5)]
        for q in (-1, 1):
            rustika(g, w, m + q * (m - .55), 1.1, SO, G0, .14, tief=.06, mat='Stone', h=QUADER, age=.62)
            konsole(g, w, m + q * 1.35, 10.95, G0, .42, .34, age=.6)
        o3 = fen(g, w, m, 1.7, 13.75, 16.6, frame=None, bank=False, alt=.4)
        g.box(w, m - 1.6, m + 1.6, G3, 13.75, 0, .42, age=.85, ash=0)
        # rohe Pfeiler, Sturz und Keilsteine der Ädikula
        for q in (-1, 1):
            for y0, y1, b0, b1, d in ((14.6, 16.0, .98, 2.05, .62), (16.02, 17.5, 1.02, 1.95, .50), (13.76, 14.58, 1.05, 1.8, .34)):
                a, b = sorted((m + q * b0, m + q * b1))
                g.box(w, a, b, y0, y1, 0, d, 'Bossen', c=.05, age=.5, ash=1.0)
        g.box(w, m - 2.0, m + 2.0, 17.52, 18.25, 0, .55, 'Bossen', c=.05, age=.55, ash=1.0)
        haube(g, w, m, 18.27, 5.0, 'seg', 1.15, .34, .95, age=.85)
        xs = np.linspace(-2.4, 2.4, 15)
        r = (2.5 ** 2 + 1.15 ** 2) / 2.3
        g.between(w, m + xs, np.full(15, 18.25), 18.27 + 1.15 - r + np.sqrt(r * r - xs * xs), .2, age=.6, ash=0)
        for x, b, h, d in ((-1.0, .85, 1.75, .95), (0, .98, 2.3, 1.12), (1.0, .85, 1.75, .95)):
            g.box(w, m + x - b / 2, m + x + b / 2, 18.27, 18.27 + h, 0, d, 'Bossen', c=.05, age=.72, ash=1.0)
        g.panel(w, 0, w.L, SO - .02, 6.7, [ops[0]], age=.55, ash=1.0)
        g.panel(w, 0, w.L, 6.7, G0 + .1, [ops[1]], age=.55, ash=1.0)
        g.panel(w, 0, w.L, G0 + .1, KU + .1, [o3], age=.48, ash=1.0)
        g.rect(w, 0, w.L, UNTEN, SO, .16, age=.8, ash=1.0)
        # Türmchen
        t0, t1, tief = AT - .1, 25.45, 6.4
        P = [w.xz(.45, -.35), w.xz(w.L - .45, -.35), w.xz(w.L - .45, -tief), w.xz(.45, -tief)]
        for i in range(4):
            v = Wand([P[i], P[(i + 1) % 4]])
            c = v.L / 2
            ops = []
            if i == 0:
                for x in (-1.55, 0, 1.55):
                    ops.append(fen(g, v, c + x, .98, 22.55, 24.9, frame=None, dep=.7, cols=1, rows=1, alt=.7, bank=False))
            elif i != 2:
                ops.append(fen(g, v, 1.6, .98, 22.55, 24.9, frame=None, dep=.5, cols=1, rows=1, alt=.7, bank=False))
            g.panel(v, 0, v.L, t0, t1 + .1, ops, age=.74, ash=1.0, mat='Stone')
            konsolfries(g, v, .5, v.L - .5, 25.0, 25.55, .46, .5, .2, alt=.8)
            for q in (.32, v.L - .32):
                konsole(g, v, q, 24.35, 25.55, .42, .52, age=.8)
        g.sweep('Stone', P, [(0, t0), (.12, t0 + .05), (.12, t0 + .4), (0, t0 + .5)], closed=True, age=.85, ash=0)
        g.sweep('Stone', P, [(0, t1), (.10, t1 + .03), (.10, t1 + .12), (.62, t1 + .16), (.62, t1 + .42), (.72, t1 + .55), (.80, t1 + .60), (.80, t1 + .74), (.5, t1 + .80)], closed=True, age=.88, ash=0)
        E = gehrung(P, .84)
        y0, y1 = t1 + .74, t1 + 2.35
        q = 3.0
        c0, c1 = np.array([(E[0][k] + E[3][k]) / 2 for k in (0, 1)]), np.array([(E[1][k] + E[2][k]) / 2 for k in (0, 1)])
        mm = (np.array(E[0]) + np.array(E[2])) / 2
        ax = np.array(E[3]) - np.array(E[0])
        r0, r1 = mm - ax * .06, mm + ax * .06
        F = lambda p, y: (float(p[0]), y, float(p[1]))
        g.dach('RoofMetal', [F(E[0], y0), F(E[1], y0), F(r0, y1)], age=.5, ash=0)
        g.dach('RoofMetal', [F(E[1], y0), F(E[2], y0), F(r1, y1), F(r0, y1)], age=.5, ash=0)
        g.dach('RoofMetal', [F(E[2], y0), F(E[3], y0), F(r1, y1)], age=.5, ash=0)
        g.dach('RoofMetal', [F(E[3], y0), F(E[0], y0), F(r0, y1), F(r1, y1)], age=.5, ash=0)

    def suedmitte(self):
        """Mittelbau: Atlantenportal mit Balkon, vier Lisenen auf großen Konsolen, Dreiecksgiebel"""
        g, w = self.g, self.w["SM"]
        m, alt = w.L / 2, .46
        ops1, ops2, ops3 = [], [], []
        for s in (m - 8.6, m - 5.1, m + 5.1, m + 8.6):
            ops1.append(self.bossenfenster(w, s, 1.75, 1.9, 4.75, 3.25, alt))
            ops2.append(self.bossenfenster(w, s, 1.75, 8.22, 10.65, 3.25, alt))
        # Balkontür
        bt = fen(g, w, m, 2.1, 7.95, 11.0, frame=[(.34, 0), (.34, .12), (.26, .16), (.18, .08), (.05, .08), (0, .03)], bank=False, alt=.3)
        ops2.append(bt)
        for s, br in ((m - 8.75, 1.25), (m - 4.9, 2.05), (m, 2.05), (m + 4.9, 2.05), (m + 8.75, 1.25)):
            ops3.append(fen(g, w, s, br, G3 + .3, 16.65, frame=FT, ohren=True, alt=.44))
            if br > 2:
                for x, b, h, d in ((-1.05, .92, .95, .20), (0, 1.12, 1.35, .34), (1.05, .92, .95, .20)):
                    g.box(w, s + x - b / 2, s + x + b / 2, 17.35, 17.35 + h, 0, d, 'Bossen', c=.05, age=.36, ash=1.0)
            else:
                g.sweep('Stone', [(s - .85, 17.4), (s - .85, 19.4), (s + .85, 19.4), (s + .85, 17.4)], [(.10, 0), (.10, .07), (0, .05), (-.05, .02)], w=w, plane='v', closed=True, age=.45, ash=0)
        for s in (m - 7.0, m - 2.45, m + 2.45, m + 7.0):
            g.box(w, s - .62, s + .62, G3, KU - .8, 0, .14, c=.02, age=.42, ash=1.0)
            # Volutenkonsole mit Fratze, trägt das Gebälk
            konsole(g, w, s, 17.0, KU + .74, .92, .66, age=.72)
            for q in (-1, 1):
                g.scheibe(w, s + q * .30, KU + .35, [(.30, .3), (.30, .74), (.2, .80), (.1, .70), (0, .82)], 12, age=.74, ash=0)
            g.fig('maske', *self.punkt(w, s, 17.35, .22), w.yaw(s), .82)
        konsolfries(g, w, .3, w.L - .3, KU + .18, KU + .74, .46, .66, alt=.6)
        # Portal
        o = Op(m, 3.2, -1.25, 3.15, 'arch', n=22)
        g.sweep('Stone', o.contour(), [(.50, 0), (.50, .34), (.40, .40), (.28, .30), (.08, .30), (0, .2), (0, -.75)], w=w, plane='v', caps=True, age=.30, ash=0)
        wt = Wand([w.xz(o.a, -.72), w.xz(o.b, -.72)])
        hb = o.w / 2
        tuer(g, wt, hb, o.w, -1.2, 2.55, .02)
        xs = np.linspace(-hb, hb, 15)
        g.sweep('Tuer', [(hb + x, 2.5 + .55 * math.cos(x / hb * math.pi / 2)) for x in xs], [(.18, 0), (.18, .16), (.05, .2), (0, .12), (0, 0)], w=wt, plane='v', **N0)
        g.between(wt, hb + xs, np.full(15, 2.4), 2.5 + .55 * np.cos(xs / hb * math.pi / 2), .03, 'Tuer', **N0)
        # das Glas reicht 4 cm in die Leibung: Beide Bögen sind verschieden geteilt, bündig blieben Schlitze zwischen den Sehnen
        xg = np.linspace(-hb - .04, hb + .04, 25)
        g.between(wt, hb + xg, 2.6 + .55 * np.cos(np.clip(xg / hb, -1, 1) * math.pi / 2), 3.15 + np.sqrt(np.maximum(0, (hb + .04) ** 2 - xg * xg)), .0, 'GlasHaus', **N0)
        for x in np.linspace(-1.2, 1.2, 7):
            g.box(wt, hb + x - .03, hb + x + .03, 2.7, 3.15 + math.sqrt(hb * hb - x * x), 0, .06, 'Tuer', faces='flr', **N0)
        for y in (3.5, 4.0, 4.45):
            h = math.sqrt(hb * hb - (y - 3.15) ** 2)
            g.box(wt, hb - h, hb + h, y - .025, y + .025, 0, .06, 'Tuer', faces='ftb', **N0)
        for q in (-1, 1):
            c = m + q * 2.62
            g.box(w, c - .68, c + .68, UNTEN, 2.05, 0, 1.0, c=.04, age=.42, ash=1.0)
            g.box(w, c - .74, c + .74, 2.0, 2.2, 0, 1.08, age=.45, ash=0)
            g.box(w, c - .60, c + .60, 2.2, 6.55, 0, .22, age=.28, ash=0)
            g.fig('atlant_l' if q < 0 else 'atlant_r', *self.punkt(w, c, 2.18, .62), w.yaw(c), 3.95)
            g.box(w, c - .62, c + .62, 6.05, 6.60, 0, 1.12, c=.03, age=.35, ash=0)
            konsole(g, w, c, 5.5, 6.1, .8, .5, age=.3)
        g.panel(w, 0, w.L, SO - .02, 6.7, ops1 + [o], age=.46, ash=1.0)
        g.panel(w, 0, w.L, 6.7, G0 + .1, ops2, age=.46, ash=1.0)
        g.panel(w, 0, w.L, G0 + .1, KU + .1, ops3, age=.42, ash=1.0)
        for a, b in ((0, o.a), (o.b, w.L)):
            g.rect(w, a, b, UNTEN, SO, .16, age=.8, ash=1.0)
        for i in range(2):
            g.box(w, m - 1.9, m + 1.9, UNTEN, -1.0 - .16 * i, -.8, .75 + .36 * i, age=.7, ash=0, faces='flrt')
        g.fig('loewe', *self.punkt(w, m, 5.05, .30), w.yaw(m), 1.25)
        for q in (-1, 1):
            girlande(g, w, m + q * .55, m + q * 1.85, 6.15, .42, .22, .16, .3)
        # Balkon auf Gebälk
        b = 4.15
        g.sweep('Stone', [(m - b, 0), (m - b, 1.35), (m + b, 1.35), (m + b, 0)], [(-1.0, 6.52), (0, 6.52), (.02, 6.75), (.10, 6.82), (.10, 6.95), (.18, 7.05), (.36, 7.15), (.46, 7.32), (.46, 7.52), (.40, 7.58), (-1.2, 7.66)], w=w, age=.80, ash=0)
        g.box(w, m - b - .4, m + b + .4, 7.55, 7.66, 0, 1.7, faces='t', age=.85, ash=0)
        for q in (-1, 1):
            g.pfosten(w, m + q * 3.0, 1.35, 7.62, 1.15, .75, d=1.2, age=.8)
            x, z = w.xz(m + q * 3.0, 1.2)
            g.lathe('Stone', (x, z), [(.16, 8.76), (.10, 8.84), (.20, 8.95), (.24, 9.08), (.20, 9.22), (.08, 9.30), (0, 9.33)], 14, age=.85, ash=0)
        self.schmiedegitter(w, m - 2.32, m + 2.32, 7.66, 8.78, 1.35)
        for q in (-1, 1):
            self.schmiedegitter(Wand([w.xz(m + q * 3.0, 1.35), w.xz(m + q * 3.0, 0)] if q > 0 else [w.xz(m - 3.0, 0), w.xz(m - 3.0, 1.35)]), .02, .85 if q > 0 else 1.3, 7.66, 8.72, 0)
        # Bekrönung der Balkontür: Segmentgiebel mit Frauenkopf und Putten
        for q in (-1, 1):
            g.box(w, m + q * 1.78 - .22, m + q * 1.78 + .22, 7.7, 11.0, 0, .24, c=.02, age=.30, ash=0)
            konsole(g, w, m + q * 1.78, 11.0, 12.55, .46, .52, age=.34)
        haube(g, w, m, 12.60, 4.9, 'seg', .98, .34, .85, age=.86)
        xs = np.linspace(-1.7, 1.7, 13)
        r = (2.45 ** 2 + .98 ** 2) / 1.96
        g.between(w, m + xs, np.full(13, 11.3), 12.6 + .98 - r + np.sqrt(r * r - xs * xs), .12, age=.3, ash=0)
        g.fig('maske', *self.punkt(w, m, 11.55, .16), w.yaw(m), 1.55)
        for q in (-1, 1):
            g.fig('putto_a' if q < 0 else 'putto_b', *self.punkt(w, m + q * 1.02, 11.45, .34), w.yaw(m) - q * .6, 1.45)
            g.scheibe(w, m + q * .6, 11.45, [(.30, .1), (.28, .3), (.12, .22), (0, .34)], 10, age=.3, ash=0)
        # Giebel über dem Hauptgesims
        h, bw = 4.25, 17.9
        haube(g, w, m, KO + .06, bw, 'drei', h, .46, 1.02, age=.90)
        giebelfeld(g, w, m, KO + .02, bw - .4, h, .16, .62)
        yw = w.yaw(m)
        g.fig('sitz_l', *self.punkt(w, m - .1, KO + .25, .45), yw, 2.65)
        g.fig('panther_a', *self.punkt(w, m - 1.55, KO + .22, .42), yw + 1.35, 1.55)
        g.fig('putto_b', *self.punkt(w, m + 1.35, KO + .22, .42), yw - .5, 1.5)
        g.fig('greif', *self.punkt(w, m + 2.3, KO + .22, .40), yw - 1.3, 1.05)
        for x in (-4.3, 4.3):
            ranke(g, w, m + x - 1.5, m + x + 1.5, KO + .3, KO + 1.2, .16, .7)
        # Satteldach hinter dem Giebel
        y0, y1 = KO + .10, KO + h + .42
        L_ = lambda s, y, d: self.punkt(w, s, y, d)
        for q in (-1, 1):
            g.dach('RoofMetal', [L_(m + q * (bw / 2 + .55), y0 + .1, .95), L_(m, y1 + .06, .95), L_(m, y1 + .06, -7.0), L_(m + q * (bw / 2 + .55), y0 + .1, -7.0)], age=.5, ash=0)

    def schmiedegitter(self, w, s0, s1, y0, y1, d):
        """Balkongitter: Stäbe, Voluten und Mittelrosette"""
        g = self.g
        for y, h in ((y0 + .08, .02), (y1 - .02, .03), (y1 - .30, .014)):
            g.box(w, s0, s1, y - h, y + h, d - h, d + h, 'Eisen', **N0)
        vor = g.grp
        g.grp = 'nah'
        n = max(4, int((s1 - s0) / .13))
        for i in range(n + 1):
            x = s0 + (s1 - s0) * i / n
            g.box(w, x - .009, x + .009, y0 + .08, y1 - .3, d - .009, d + .009, 'Eisen', faces='flr', **N0)
        k = max(1, int((s1 - s0) / .5))
        for i in range(k):
            c = s0 + (s1 - s0) * (i + .5) / k
            for q in (-1, 1):
                a = np.linspace(0, 1.6 * math.pi, 12)
                r = .11 * (1 - .10 * a)
                g.tube('Eisen', [self.punkt(w, c + q * (.12 - r[j] * math.cos(a[j])), y1 - .16 + r[j] * math.sin(a[j]) * .9, d) for j in range(12)], .010, 4, **N0)
        g.grp = vor

    # ---------- Ostfront an der Brühlschen Gasse
    def ostseite(self):
        g = self.g
        for n in ("O1", "O2"):
            w = self.w[n]
            u = (lambda s: s) if n == "O1" else (lambda s: w.L - s)
            iv = lambda a, b: sorted((u(a), u(b)))
            c = u(10.85)
            KF = [(.30, 0), (.30, .10), (.22, .14), (.14, .06), (.04, .06), (0, .02)]
            ops = [fen(g, w, c, 1.75, 1.0, 3.35, frame=KF, gitter=True, alt=.62), fen(g, w, c, 1.75, 5.75, 8.8, frame=KF, ohren=True, alt=.55), fen(g, w, c, 1.75, 11.4, 14.4, frame=KF, ohren=True, alt=.5),
                   fen(g, w, c, 1.45, 17.75, 18.75, frame=KF[1:], rows=1, alt=.5), fen(g, w, c, 1.3, -.55, .25, frame=None, d=.16, cols=1, rows=1, gitter=True, bank=False, alt=.8)]
            for y in (3.9, 9.4, 15.0):          # Brüstungsfelder zwischen den gerahmten Fenstern
                g.box(w, c - 1.35, c + 1.35, y, y + .22, 0, .30, age=.8, ash=0)
                for q in (-1, 1):
                    konsole(g, w, c + q * 1.12, y - .45, y, .22, .26, age=.65)
            for q in (-1, 1):
                a, b = c + q * 1.55, c + q * 1.55
                g.box(w, a - .16, b + .16, .4, 15.0, 0, .08, age=.5, ash=0)
                g.fig('kartusche', *self.punkt(w, c + q * 1.35, 17.6, .05), w.yaw(c), 1.25)
            for a, b in ((6.7, 8.75), (12.95, 15.95)):
                a, b = iv(a, b)
                g.box(w, a, b, SO - .02, 16.1, 0, .30, c=.03, age=.52, ash=1.0)
                g.box(w, a, b, UNTEN, SO, 0, .46, age=.8, ash=1.0)
                g.box(w, a + .12, b - .12, 17.0, KU + .02, 0, .26, c=.03, age=.5, ash=1.0)
            a, b = iv(6.7, 15.95)
            g.sweep('Stone', kropf(w, [(sum(iv(6.7, 8.75)) / 2, 2.05, .30), (sum(iv(12.95, 15.95)) / 2, 3.0, .30)], a, b),
                    [(0, 16.05), (.05, 16.08), (.05, 16.45), (.12, 16.5), (.16, 16.62), (.34, 16.70), (.38, 16.74), (.38, 16.92), (.30, 17.0), (-.02, 17.06)], age=.8, ash=0)
            self.felder(w, ops, SO - .02, KU + .1, (4.6, 10.2, 16.1), .52)
            self.felder(w, [o for o in ops if o.y1 < .9], UNTEN, SO, (), .8, d=.16)
            self.fries2(w, *iv(.05, 15.95))
            rohr(g, w, u(16.0 - .2), -1.6, KU - .2, d=.42)
        # gewölbter Teil: vierzehn Achsen, vier Geschosse und Mezzanin
        w = self.w["OB"]
        n = 14
        S = [w.L * (i + .5) / n for i in range(n)]
        ops = []
        KF = [(.16, 0), (.16, .04), (.03, .04), (0, .02)]
        for i, s in enumerate(S):
            ops += [fen(g, w, s, 1.25, -.25, 1.6, frame=None, alt=.68, gitter=True), fen(g, w, s, 1.25, 3.5, 6.1, frame=None, alt=.62), fen(g, w, s, 1.25, 7.8, 10.35, frame=KF, alt=.52),
                    fen(g, w, s, 1.35, G3 + .02, 16.55, frame=KF, bank=False, alt=.44), fen(g, w, s, 1.2, 17.25, 18.75, frame=KF, bank=False, rows=1, alt=.44)]
            if i % 2 == 0:
                ops.append(fen(g, w, s, .8, -1.45, -1.0, frame=None, d=.10, cols=1, rows=1, bank=False, alt=.8))
        for i in range(n + 1):
            s = min(max(w.L * i / n, .34), w.L - .34)
            g.pilaster(w, s, .62, .22, G3, KU + .12, hb=.30, hc=.34, cap=False, age=.42, ash=1.0)
            g.box(w, s - .38, s + .38, KU - .32, KU + .12, 0, .30, age=.6, ash=0)
        for s in S:
            g.box(w, s - .8, s + .8, 16.75, 17.1, 0, .10, age=.5, ash=0)
        self.felder(w, ops, -.9, KU + .2, (2.6, 7.0, G0 + .1, 17.0), .56)
        self.felder(w, [o for o in ops if o.y1 < -.9], UNTEN, -.9, (), .85, d=.10)
        g.sweep('Stone', w.teil(0, w.L), [(.10, -.95), (.10, -.9), (0, -.8)], age=.85, ash=0)
        for P in GURT:
            g.sweep('Stone', w.teil(0, w.L), P, age=.82, ash=0)
        self.fries2(w, 0, w.L)

    def fries2(self, w, s0, s1):
        """glatter Fries mit Zahnschnitt an der Ostseite"""
        self.g.sweep('Stone', w.teil(s0, s1), [(0, KU + .1), (.18, KU + .14), (.18, KU + .5), (.34, KU + .62), (.34, KU + .74), (0, KU + .76)], age=.72, ash=0)

    # ---------- Nordfront zur Brühlschen Terrasse
    def nord(self):
        g = self.g
        # Nordostbau
        w = self.w["N1"]
        c = 6.75
        ops = [fen(g, w, c, 1.6, 8.05, 10.6, frame=[(.2, 0), (.2, .05), (.03, .05), (0, .02)], alt=.55), fen(g, w, c, 1.6, G3 + .02, 16.5, frame=FT, ohren=True, bank=False, alt=.5)]
        schlussstein(g, w, c, 10.62, 11.3, .56, .36, .2, .6)
        haube(g, w, c, FR + .36, 3.3, 'drei', .82, .24, .52, age=.8)
        giebelfeld(g, w, c, FR + .36, 3.1, .78, .10, .5)
        for q in (-1, 1):
            konsole(g, w, c + q * 1.35, 16.75, FR + .3, .26, .34, age=.55)
        g.box(w, c - 1.7, c + 1.7, FR + .05, FR + .36, 0, .26, age=.7, ash=0)
        self.felder(w, ops, UNTEN, KU + .1, (G0 + .1,), .6)
        self.fries2(w, .05, w.L - .05)
        self.nordostgiebel(w, c)
        rohr(g, self.w["N2"], .2, 5.0, KU - .2)
        # acht Bogenfenster zwischen Dreiviertelsäulen
        w = self.w["N2"]
        t = 4.109
        S = [13.43 + t * i - N1 for i in range(8)]
        ops = []
        for s in S:
            ops.append(fen(g, w, s, 1.85, 8.0, 10.6, frame=[(.22, 0), (.22, .06), (.03, .06), (0, .02)], alt=.6))
            schlussstein(g, w, s, 10.62, 11.45, .66, .42, .28, .75)
            g.raum = 1
            ops.append(fen(g, w, s, 1.98, G3 + .05, 16.95, 'arch', frame=[(.40, 0), (.40, .12), (.32, .16), (.22, .08), (.06, .08), (0, .03)], cols=2, rows=3, alt=.42, bank=False, dep=.55))
            g.raum = 0
            for q in (-1, 1):
                g.sweep('Stone', [(s + q * 1.45 - .42, 0), (s + q * 1.45 + .42, 0)], [(0, 16.7), (.06, 16.73), (.06, 16.86), (.16, 16.94), (.16, 17.06), (0, 17.1)], w=w, caps=True, age=.6, ash=0)
            o = Op(s, 1.35, KO + .30, AT - .34)
            g.raum = 2
            g.fenster(w, o, .3, glas='GlasHaus', cols=2, rows=1, holz='Rahmen', bar=.03, age=.8, ash=0)
            g.raum = 0
            self.attikafenster.append(o)
        for s in [S[0] - t / 2] + [s + t / 2 for s in S]:
            s = min(max(.42, s), w.L - .42)
            g.pfosten(w, s, .86, G3 - .02, .5, .62, d=.12, age=.8)
            wangen(g, w, s - .48, s + .48, G3 - .02, G3, -.05, .48, faces='b', age=.8, ash=0)          # steht vorn über dem Gurt
            g.column((s, .16), .30, G3 + .46, KU + .72, w=w, hb=.26, hc=.72, segs=16, full=True, trommel=1.2, age=.68, ash=1.0)
            g.box(w, s - .46, s + .46, KU + .70, KU + .82, 0, .60, age=.8, ash=0)
            g.box(w, s - .40, s + .40, KO + .02, AT - .28, 0, .14, age=.85, ash=0)
        for a, b in zip([S[0] - t / 2] + [s + t / 2 for s in S], [s + t / 2 for s in S]):
            konsolfries(g, w, max(a, .4) + .45, b - .45, KU + .18, KU + .74, .46, .6, alt=.6)
        self.felder(w, ops, UNTEN, KU + .1, (G0 + .1,), .58)
        # schmales Feld neben dem Turm
        w3 = self.w["N3"]
        o = [fen(g, w3, 1.6, 1.05, G3 + .05, 16.4, frame=FA, bank=False, alt=.5), fen(g, w3, 1.6, .95, 8.1, 10.5, frame=FA, alt=.55)]
        self.felder(w3, o, UNTEN, KU + .1, (G0 + .1,), .5)
        self.fries2(w3, .02, w3.L)
        self.trophaee(w3, 1.35)
        w5 = self.w["N5"]
        o = [fen(g, w5, 58.74 - N4, .95, G3 + .05, 16.3, frame=FA, bank=False, alt=.55), fen(g, w5, 60.75 - N4 - .05, .7, 8.1, 10.4, frame=[(.12, 0), (.12, .05), (0, .02)], alt=.6)] 
        self.felder(w5, o[:1], UNTEN, KU + .1, (G0 + .1,), .52)
        self.fries2(w5, .02, w5.L)
        self.trophaee(w5, 60.4 - N4)
        # Flügel westlich des Turms
        w = self.w["N4"]
        S = [62.55 - N5, 66.25 - N5, 70.05 - N5, 74.0 - N5]
        ops = []
        for i, s in enumerate(S):
            ops += self.achse(w, s, 'drei' if i % 2 == 0 else 'kart', eg=True, kel=False)
        self.felder(w, ops, SO - .02, G0 + .1, (6.6,), .6)
        self.felder(w, ops, G0 + .1, KU + .1, (), .54)
        g.rect(w, 0, w.L, UNTEN, SO, .16, age=.8, ash=1.0)
        k = [(p + q) / 2 for p, q in zip(S, S[1:])]
        self.fries(w, .05, w.L - .05, k)
        self.attika_feld(w, k + [w.L - .5])

    def nordostgiebel(self, w, c):
        """Pavillon über dem Nordostbau: drei Fenster, geschweifter Aufsatz mit Wappen"""
        g = self.g
        h, t = 3.1, 4.9
        P = [w.xz(c - h, -.3), w.xz(c + h, -.3), w.xz(c + h, -t), w.xz(c - h, -t)]
        y1 = 26.3
        for i in range(4):
            v = Wand([P[i], P[(i + 1) % 4]])
            m = v.L / 2
            ops = []
            if i == 0:
                for x, b in ((-1.75, .72), (0, 1.15), (1.75, .72)):
                    ops.append(fen(g, v, m + x, b, 22.5, 25.1, frame=[(.12, 0), (.12, .05), (.02, .05), (0, .02)], dep=.4, cols=1 if b < 1 else 2, rows=2, alt=.7, bank=False))
                for x in (-2.7, -.98, .98, 2.7):
                    g.pilaster(v, m + x, .42, .12, AT + .1, y1, hb=.2, hc=.3, full=False, age=.75, ash=0)
            elif i in (1, 3):
                ops.append(fen(g, v, m, .8, 22.5, 25.1, frame=None, dep=.35, cols=1, rows=2, alt=.7, bank=False))
            g.panel(v, 0, v.L, AT - .1, y1 + .1, ops, age=.76, ash=1.0)
        g.sweep('Stone', P, [(0, y1), (.08, y1 + .04), (.08, y1 + .18), (.34, y1 + .26), (.52, y1 + .34), (.52, y1 + .50), (.62, y1 + .62), (.62, y1 + .70), (-.2, y1 + .76)], closed=True, age=.92, ash=0)
        y = y1 + .72
        wf = Wand([w.xz(c - 2.55, -.35), w.xz(c + 2.55, -.35)])
        m = wf.L / 2
        # Umriss des Aufsatzes: unten breit, eingezogen, oben Segmentbogen mit Ohren
        u = [(-2.5, 0), (-2.5, .5), (-2.05, .7), (-1.75, 1.3), (-1.7, 2.0), (-2.0, 2.15), (-2.0, 2.5), (-1.5, 2.55), (-1.05, 3.05), (-.4, 3.35), (0, 3.42)]
        u = u + [(-a, b) for a, b in reversed(u[:-1])]
        Q = [(m + a, y + b) for a, b in u]
        for d, nz in ((0, 1), (-.8, -1)):
            tri = ear_clip(Q)
            V, N = wf.map(np.array([q[0] for q in Q]), np.array([q[1] for q in Q]), np.full(len(Q), d), np.repeat([[0, 0, float(nz)]], len(Q), 0))
            g.add('Stone', V, N, np.array(Q), tri, age=.85, ash=0)
        g.sweep('Stone', Q, [(.0, -.8), (.10, -.8), (.10, .14), (0, .18), (-.12, .10), (-.12, 0)], w=wf, plane='v', age=.93, ash=0)
        yw = w.yaw(c)
        g.fig('wappen', *self.punkt(wf, m, y + .35, .10), yw, 2.25)
        for q in (-1, 1):
            g.fig('putto_a' if q > 0 else 'putto_b', *self.punkt(wf, m + q * 1.55, y - .02, .12), yw - q * .5, 1.55)
            g.scheibe(wf, m + q * 2.1, y + .45, [(.42, -.4), (.42, .12), (.3, .18), (.15, .1), (0, .2)], 12, age=.9, ash=0)
        g.lathe('Stone', wf.xz(m, -.4), [(.3, y + 3.4), (.24, y + 3.6), (.1, y + 3.7), (.2, y + 3.9), (0, y + 4.1)], 10, age=.95, ash=0)
        # Walmdach des Pavillons
        E = gehrung(P, .6)
        a, b = np.array(E[0]), np.array(E[1])
        a2, b2 = np.array(E[3]), np.array(E[2])
        y0, y2 = y1 + .72, y1 + 2.3
        F = lambda p, yy: (float(p[0]), yy, float(p[1]))
        r0, r1 = (a + b) / 2 * .82 + (a2 + b2) / 2 * .18, (a + b) / 2 * .4 + (a2 + b2) / 2 * .6
        for R in ([F(a, y0), F(b, y0), F(r0, y2)], [F(b, y0), F(b2, y0), F(r1, y2), F(r0, y2)], [F(b2, y0), F(a2, y0), F(r1, y2)], [F(a2, y0), F(a, y0), F(r0, y2), F(r1, y2)]):
            g.dach('RoofMetal', R, age=.5, ash=0)

    # ---------- Turm
    def turm(self):
        g = self.g
        T = self.w["T1"]
        m = T.L / 2
        # Unterbau: Portal zur Terrasse, darüber großes Fenster mit Segmentgiebel und Wappen
        t = Op(m, 2.0, 6.55, 10.35)
        g.sweep('Stone', t.contour(), [(.36, 0), (.36, .14), (.27, .18), (.20, .10), (.05, .10), (0, .03), (0, -.5)], w=T, plane='v', caps=True, age=.5, ash=0)
        tuer(g, T, m, 2.0, 6.55, 10.35, -.48)
        for q in (-1, 1):
            g.pilaster(T, m + q * 1.75, .66, .10, 6.55, 10.6, hb=.32, hc=.55, cap=False, age=.55, ash=0)
            g.column((m + q * 1.75, .22), .27, 6.55, 10.6, w=T, hb=.28, hc=.58, segs=18, full=False, trommel=1.1, age=.6, ash=1.0)
            g.box(T, m + q * 1.75 - .42, m + q * 1.75 + .42, 4.6, 6.55, 0, .48, age=.7, ash=0)
        g.sweep('Stone', kropf(T, [(m - 1.75, .8, .34), (m + 1.75, .8, .34)], m - 2.4, m + 2.4), profil_gebaelk(10.6, 11.42, .36)[:-1] + [(-.02, 11.45)], age=.8, ash=0)
        for q in (-1, 1):
            haube(g, T, m + q * 1.6, 11.44, 1.6, 'gerade', 0, .2, .5, age=.85)
            x, z = T.xz(m + q * 1.85, .30)
            g.lathe('Stone', (x, z), [(.30, G3 - .1), (.30, G3 + .1), (.20, G3 + .2), (.42, G3 + .5), (.48, G3 + .75), (.40, G3 + 1.02), (.16, G3 + 1.18), (0, G3 + 1.22)], 16, age=.9, ash=0)
        g.fig('kartusche', *self.punkt(T, m, 10.95, .15), T.yaw(m), 1.1)
        for i in range(5):      # Freitreppe vom Terrassenpflaster zur Tür
            g.box(T, m - 1.35 - .32 * i, m + 1.35 + .32 * i, 4.6, 6.52 - .15 * i, 0, .55 + .33 * i, age=.62, ash=0, faces='flrt')
        o2 = fen(g, T, m, 1.95, G3 + .3, 17.0, frame=FT, ohren=True, alt=.45)
        for q in (-1, 1):
            g.box(T, m + q * 1.62 - .2, m + q * 1.62 + .2, 15.0, 17.2, 0, .16, age=.45, ash=0)
            konsole(g, T, m + q * 1.62, 16.6, 17.75, .40, .46, age=.6)
        haube(g, T, m, 17.78, 4.3, 'seg', .95, .32, .72, age=.88)
        r = (2.15 ** 2 + .95 ** 2) / 1.9
        xs = np.linspace(-2.1, 2.1, 13)
        g.between(T, m + xs, np.full(13, 17.6), 17.78 + .95 - r + np.sqrt(r * r - xs * xs), .12, age=.55, ash=0)
        g.fig('wappen', *self.punkt(T, m, 17.55, .45), T.yaw(m), 1.75)
        self.felder(T, [t, o2], UNTEN, KU + .1, (G0 + .1,), .5)
        for n in ("T3", "T2"):
            w = self.w[n]
            ops = [fen(g, w, w.L * .60, 1.0, G3 + .4, 16.2, frame=FA, alt=.5)] if n == "T2" else []
            self.felder(w, ops, UNTEN, KU + .1, (G0 + .1,), .48)
            self.fries2(w, .02, w.L)
        self.fries2(T, .02, T.L)
        # eingeschossiger Anbau westlich des Turmblocks
        V = [SC.xz(N4, 4.6), SC.xz(N4 + 2.6, 4.6), SC.xz(N4 + 2.6, VN)]
        for i in range(2):
            w = Wand(V[i:i + 2])
            c = w.L / 2
            if i == 0:              # zur Terrasse: zwei schmale Fenster übereinander, das untere beginnt über dem Pflaster
                ops = [fen(g, w, c, .95, 7.95, 10.5, frame=FA, alt=.6), fen(g, w, c, .95, 6.05, 7.35, frame=FA, rows=1, alt=.6)]
                self.felder(w, ops, UNTEN, G0 + .1, (7.6,), .6)
            else:                   # zum Schlossplatz: Eingang B mit Oberlicht unter einem Gebälkstück auf Konsolen
                t, ol = Op(c, 1.5, .62, 3.2), Op(c, 1.5, 3.55, 4.85)
                ops = [fen(g, w, c, 1.3, 8.05, 10.55, frame=FA, alt=.62), t, ol]
                self.felder(w, ops, UNTEN, G0 + .1, (3.4, 6.6), .64)
                g.sweep('Stone', t.contour(), [(0, 0), (0, -.55)], w=w, plane='v', age=.6, ash=0)
                tuer(g, w, c, 1.5, .62, 3.2, -.52)
                g.raum = 2
                g.fenster(w, ol, .4, frame=None, glas='GlasHaus', cols=2, rows=1, bar=.05, holz='Rahmen', age=.6, ash=0)
                g.raum = 0
                g.box(w, c - .95, c + .95, 3.22, 3.52, 0, .14, age=.7, ash=0)
                for q in (-1, 1):
                    g.box(w, c + q * .92 - .16, c + q * .92 + .16, .62, 5.1, 0, .12, age=.6, ash=0)
                    konsole(g, w, c + q * .92, 4.75, 5.25, .26, .30, age=.75)
                g.sweep('Stone', [(c - 1.2, 0), (c - 1.2, .22), (c + 1.2, .22), (c + 1.2, 0)], profil_gebaelk(5.25, 5.62, .22)[:-1] + [(-.24, 5.64)], w=w, age=.85, ash=0)
                g.fig('kartusche', *self.punkt(w, c, 5.6, .10), w.yaw(c), .75)
                for k in range(6):  # Stufen zum Platz hinunter
                    g.box(w, c - 1.35, c + 1.35, UNTEN, .60 - .16 * k, -.5, .75 + .34 * k, age=.66, ash=0, faces='flrt')
            g.rect(w, 0, w.L, G0, G3, 0, age=.6, ash=1.0)
        for P in GURT:
            g.sweep('Stone', V, P, age=.85, ash=0)
        q = [V[0], V[1], V[2], SC.xz(N4, 0)]
        g.poly('RoofMetal', [(x, G3, z) for x, z in q], n=(0, 1, 0), age=.6, ash=0)

        # Schaft
        S0, D0 = (N3 + N4) / 2, 2.35
        quad = lambda h: [SC.xz(S0 - h, D0 + h), SC.xz(S0 + h, D0 + h), SC.xz(S0 + h, D0 - h), SC.xz(S0 - h, D0 - h)]
        K = dict(closed=True, ash=0)
        g.poly('RoofMetal', [(x, AT - .05, z) for x, z in (SC.xz(N3 + .3, .1), SC.xz(N3 + .3, VT - .3), SC.xz(N4 - .3, VT - .3), SC.xz(N4 - .3, .1))], n=(0, 1, 0), age=.6, ash=0)
        a1 = 3.32
        g.sweep('Stone', quad(a1), [(.95, AT - .8), (.95, AT + .35), (.85, AT + .45), (.70, AT + .5), (.70, 23.25), (.78, 23.3), (.78, 23.42), (-.6, 23.46)], age=.86, **K)

        def geschoss(h, ti, y0, y1, br, yo0, yo1, art, sr, ss, sd, y_s0, gk0, gk1, aus, alt):
            """ein offenes Turmgeschoss: vier gleiche Seiten mit Öffnung und je zwei Ecksäulen; h halbe Breite, ti Wandstärke"""
            Q = quad(h)
            pth = []
            for i in range(4):
                w = Wand([Q[i], Q[(i + 1) % 4]])
                c = w.L / 2
                o = Op(c, br, yo0, yo1, art, n=20 if art == 'arch' else None)
                if art == 'arch':
                    g.sweep('Stone', o.contour(), [(0, 0), (0, -ti)], w=w, plane='v', age=alt - .1, ash=1.0)
                    ko = [p for p in o.contour() if p[1] >= yo1 - .01]
                    g.sweep('Stone', ko, [(.42, 0), (.42, .12), (.34, .16), (.24, .08), (.06, .08), (0, .02), (0, 0)], w=w, plane='v', caps=True, age=alt - .05, ash=0)
                    for q in (-1, 1):
                        x = c + q * (br / 2 + .32)
                        g.sweep('Stone', [(x - .34, 0), (x + .34, 0)], [(0, yo1 - .42), (.07, yo1 - .40), (.07, yo1 - .22), (.16, yo1 - .12), (.16, yo1), (0, yo1 + .04)], w=w, caps=True, age=alt + .1, ash=0)
                    schlussstein(g, w, c, yo1 + br / 2 - .05, yo1 + br / 2 + .62, .55, .38, .28, alt)
                else:
                    g.sweep('Stone', o.contour(), [(.26, 0), (.26, .10), (.18, .13), (.12, .05), (0, .05), (0, -ti)], w=w, plane='v', caps=True, age=alt - .1, ash=0)
                    schlussstein(g, w, c, yo1 + .05, yo1 + .78, .62, .42, .30, alt)
                    for q in (-1, 1):
                        g.box(w, c + q * (br / 2 + .34) - .12, c + q * (br / 2 + .34) + .12, yo1 - .5, yo1 + .3, 0, .11, age=alt, ash=0)
                g.panel(w, 0, w.L, y0, y1, [o], age=alt, ash=1.0)
                # Innenseite und Boden der Öffnung
                wi = Wand([w.xz(w.L - ti, -ti), w.xz(ti, -ti)])
                g.panel(wi, 0, wi.L, yo0 - .05, y1, [Op(wi.L / 2, br - .01, yo0, yo1, art, n=o.n)], age=.35, ash=1.0)
                q0 = [w.xz(o.a, 0), w.xz(o.b, 0), w.xz(o.b, -ti), w.xz(o.a, -ti)]
                g.poly('Stone', [(x, yo0, z) for x, z in q0], n=(0, 1, 0), age=.8, ash=0)
                vor = []
                for q in (-1, 1):
                    s = c + q * ss
                    g.pilaster(w, s, sr * 2.2, .10, y_s0, gk0, hb=sr, hc=sr * 1.6, cap=False, age=alt, ash=1.0)
                    g.box(w, s - sr * 1.5, s + sr * 1.5, y0 - .02, y_s0, 0, sd + sr * 1.5, age=alt + .2, ash=0)
                    g.column((s, sd), sr, y_s0, gk0, w=w, hb=sr * .9, hc=sr * 2.1, segs=18, full=True, trommel=1.1, age=alt, ash=1.0)
                    vor.append((s, sr * 2.9, sd + sr * .95))
                pth += kropf(w, vor)
            g.sweep('Stone', _sauber(pth), profil_gebaelk(gk0, gk1, aus)[:-1] + [(-.5, gk1 + .05)], closed=True, age=alt + .22, ash=0)
            for y, n in ((yo0 - .02, 1), (y1 - .02, -1)):
                g.poly('Stone', [(x, y, z) for x, z in quad(h - ti + .02)], n=(0, n, 0), age=.6, ash=0)
            g.poly('RoofMetal', [(x, gk1 + .03, z) for x, z in quad(h + .1)], n=(0, 1, 0), age=.7, ash=0)

        geschoss(a1, .85, 23.4, 32.2, 3.4, 23.65, 28.3, 'arch', .42, 2.66, .22, 23.85, 30.95, 33.05, .74, .60)
        # Brüstungsgeschoss mit Schrifttafeln, an den Ecken Putten
        a2 = 2.95
        g.sweep('Stone', quad(a2), [(.28, 33.0), (.28, 33.4), (.16, 33.5), (.05, 33.55), (.05, 34.95), (.12, 35.02), (.20, 35.15), (.20, 35.32), (-.6, 35.38)], age=.78, **K)
        for i in range(4):
            Q = quad(a2 + .05)
            w = Wand([Q[i], Q[(i + 1) % 4]])
            g.sweep('Stone', [(w.L / 2 - 1.5, 33.75), (w.L / 2 - 1.5, 34.75), (w.L / 2 + 1.5, 34.75), (w.L / 2 + 1.5, 33.75)], [(.10, 0), (.10, .06), (0, .04), (-.06, 0)], w=w, plane='v', closed=True, age=.7, ash=0)
            Q = quad(a1)
            w = Wand([Q[i], Q[(i + 1) % 4]])
            for j, q in enumerate((-1, 1)):
                s = w.L / 2 + q * 2.66
                g.box(w, s - .42, s + .42, 33.0, 33.6, -.45, .52, c=.03, age=.9, ash=0)
                g.fig('putto_a' if (i + j) % 2 else 'putto_b', *self.punkt(w, s, 33.58, .05), w.yaw(s) - q * .35, 1.85)
        geschoss(2.80, .7, 35.3, 41.7, 2.4, 35.85, 39.8, 'rect', .33, 2.24, .18, 35.6, 40.65, 42.6, .70, .68)
        # Tambour mit Ochsenaugen, Voluten in den Diagonalen
        cx, cz = SC.xz(S0, D0)
        R, y0 = 3.15, 42.6
        g.lathe('Stone', (cx, cz), [(R + .35, y0), (R + .35, y0 + .45), (R + .14, y0 + .6), (R, y0 + .66), (R, y0 + 3.15), (R + .08, y0 + 3.2), (R + .08, y0 + 3.38), (R + .30, y0 + 3.55), (R + .46, y0 + 3.68), (R + .46, y0 + 3.90),
                                    (R + .28, y0 + 3.98), (R + .28, y0 + 4.35), (R + .1, y0 + 4.45)], 48, age=.88, ash=1.0)
        yb = SC.yaw(S0)
        for k in range(8):
            a = math.pi / 4 * k
            nx, nz = -math.sin(yb + a), -math.cos(yb + a)       # nach außen
            w = Wand([(cx + nx * R + nz * 2, cz + nz * R - nx * 2), (cx + nx * R - nz * 2, cz + nz * R + nx * 2)])
            if w.n[0] @ np.array([nx, nz]) < 0:
                w = Wand([tuple(w.p[1]), tuple(w.p[0])])
            yw = w.yaw(2)
            if k % 2 == 0:
                # Ochsenauge mit Rahmen, darüber Muschelbekrönung
                g.scheibe(w, 2, y0 + 2.2, [(.92, -.14), (.92, .16), (.80, .24), (.64, .20), (.54, .06), (.52, -.10)], 24, age=.85, ash=0)
                g.scheibe(w, 2, y0 + 2.2, [(.52, -.06), (0, -.059)], 24, 'GlasHaus', **N0)
                for q in (-1, 1):
                    g.box(w, 2 + q * 1.28 - .22, 2 + q * 1.28 + .22, y0 + .6, y0 + 3.2, -.35, .06, age=.85, ash=0)
                g.fig('kartusche', *self.punkt(w, 2, y0 + 3.5, .18), yw, 1.25)
            else:
                # Strebe über Eck: breite Volute auf Postament, trägt eine Vase
                g.box(w, 2 - .62, 2 + .62, y0, y0 + .95, -.3, 1.12, c=.04, age=.92, ash=0)
                g.sweep('Stone', [(2 - .42, 0), (2 + .42, 0)], [(0, y0 + .95), (1.02, y0 + .95), (1.10, y0 + 1.3), (.95, y0 + 1.75), (.60, y0 + 2.1), (.44, y0 + 2.7), (.60, y0 + 3.2), (.82, y0 + 3.45), (.82, y0 + 3.7), (0, y0 + 3.75)], w=w, caps=True, age=.92, ash=0)
                g.scheibe(w, 2, y0 + 1.32, [(.36, .9), (.36, 1.14), (.24, 1.2), (.1, 1.12), (0, 1.22)], 12, age=.92, ash=0)
                g.fig('vase', *self.punkt(w, 2, y0 + 3.72, .36), yw, 1.15)
        # Kuppel: dunkles Blech in waagerechten Bahnen, jede überlappt die untere
        R, y0, hh = 3.38, y0 + 4.4, 4.75
        n = 11
        rad = lambda t: R * math.sqrt(max(0, 1 - t ** 2.05))
        prof = []
        for i in range(n):
            t0, t1 = i / n * .955, (i + 1) / n * .955
            prof += [(rad(t0) + .035, y0 + hh * t0), (rad((t0 + t1) / 2) + .022, y0 + hh * (t0 + t1) / 2), (rad(t1) + .006, y0 + hh * t1)]
        g.lathe('Kuppel', (cx, cz), prof, 48, age=.6, ash=0)
        for k in range(16):         # senkrechte Falze
            a = math.pi / 8 * k - yb
            g.tube('Kuppel', [(cx + math.cos(a) * (rad(t) + .02), y0 + hh * t, cz + math.sin(a) * (rad(t) + .02)) for t in np.linspace(0, .94, 12)], .035, 4, age=.7, ash=0)
        yk = y0 + hh * .955
        Q = lambda h: [SC.xz(S0 - h, D0 + h), SC.xz(S0 + h, D0 + h), SC.xz(S0 + h, D0 - h), SC.xz(S0 - h, D0 - h)]
        g.sweep('Kuppel', Q(.70), [(.45, yk - .75), (.42, yk - .2), (.12, yk + .05), (.02, yk + .10), (.02, yk + .75), (.10, yk + .82), (.24, yk + .95), (.24, yk + 1.06), (-.7, yk + 1.10)], closed=True, age=.7, ash=0)
        g.fig('saxonia', cx, yk + 1.08, cz, SD.yaw(20), 2.6, 'Gold')

    def trophaee(self, w, s):
        """Siegeszeichen auf hohem Postament beiderseits des Turms"""
        g = self.g
        q = .98
        g.sweep('Stone', [(s - q, -1.3), (s - q, .16), (s + q, .16), (s + q, -1.3)], [(.10, KO), (.10, AT + .02), (0, AT + .12), (0, 23.35), (.06, 23.4), (.16, 23.55), (.16, 23.72), (-.8, 23.78)], w=w, age=.85, ash=0)
        g.fig('trophaee', *self.punkt(w, s, 23.74, -.50), w.yaw(s), 3.2)

    # ---------- umlaufende Gesimse und Dach
    def umlauf(self):
        g = self.g
        alle = [tuple(q) for _, w in self.W for q in w.p]
        pth = _sauber(alle)
        g.sweep('Stone', pth, HAUPT, closed=True, age=.86, ash=0)
        g.sweep('Stone', pth, ATTIKA[:5], closed=True, age=.80, ash=0)
        g.sweep('Stone', pth, ATTIKA[5:], closed=True, age=.80, ash=0)
        for n, w in self.W:
            g.panel(w, 0, w.L, KO + .27, AT - .33, self.attikafenster if n == 'N2' else [], age=.78, ash=0)
        # Gurte: ohne Ostfront und ohne Westrisalit, dort laufen eigene Gliederungen
        def kette(a, b):
            out, an = [], False
            for i, (n, w) in enumerate(self.W):
                if i == a:
                    an = True
                if an:
                    out += [tuple(q) for q in w.p]
                if i == b:
                    break
            return _sauber(out, False)
        nm = [n for n, _ in self.W]
        iN, iW, iS = nm.index("N1"), nm.index("WR"), nm.index("S1")
        for P in GURT:
            o1, o2 = self.w["O1"], self.w["O2"]
            g.sweep('Stone', _sauber(o2.teil(o2.L - 6.7, o2.L) + kette(iN, iW - 1), False), P, age=.80, ash=0)
            g.sweep('Stone', _sauber(kette(iW + 1, len(nm) - 1) + kette(0, nm.index("S2")) + o1.teil(0, 6.7), False), P, age=.80, ash=0)
        # schmale Rücksprünge schließen
        for i, (n, w) in enumerate(self.W):
            if n[0] == 'j':
                g.panel(w, 0, w.L, UNTEN, KU + .1, [], age=.6, ash=1.0)
        # Sockel: vortretende Flächen an den Außenecken auf Gehrung schließen, Rücksprünge ebenso tief
        ST = {n: .16 for n in ("S1", "R1", "SM", "R2", "S2", "O1", "O2", "N4", "W1", "W2", "WR")}
        n_ = len(self.W)
        tief = [ST.get(n, .16 if n[0] == 'j' and n != 'jo' and ST.get(self.W[i - 1][0], 0) and ST.get(self.W[(i + 1) % n_][0], 0) else 0.0) for i, (n, w) in enumerate(self.W)]
        for i, (n, w) in enumerate(self.W):
            if not tief[i]:
                continue
            if n[0] == 'j':
                g.rect(w, 0, w.L, UNTEN, SO, tief[i], age=.8, ash=1.0)
            for ende in (0, 1):
                j = (i + (1 if ende else -1)) % n_
                v = self.W[j][1]
                p = np.array(w.xz(w.L if ende else 0, tief[i]))
                q = np.array(v.xz(0 if ende else v.L, tief[j]))
                tw, tv = w.t[-1 if ende else 0], v.t[0 if ende else -1]
                M = np.array([tw, -tv]).T
                if abs(np.linalg.det(M)) < .05:
                    e = 0.0
                else:
                    e = float(np.linalg.solve(M, q - p)[0]) * (1 if ende else -1)
                if e > .004:            # Außenecke: Streifen bis zur Gehrungslinie, oben abgedeckt
                    r_ = tuple(p + tw * e * (1 if ende else -1))
                    wx = Wand([tuple(p), r_] if ende else [r_, tuple(p)])
                    g.rect(wx, 0, wx.L, UNTEN, SO, 0, age=.8, ash=1.0)
                if not tief[j]:         # freies Ende zum Nachbarn ohne Sockel
                    a_ = w.xz(w.L if ende else 0, 0)
                    wx = Wand([tuple(p), a_] if ende else [a_, tuple(p)])
                    g.rect(wx, 0, wx.L, UNTEN, SO, 0, age=.8, ash=1.0)
        prof = [(.16, SO - .10), (.20, SO - .08), (.20, SO + .02), (0, SO + .12)]
        W_ = self.w
        m = W_["SM"].L / 2
        i1, i2 = nm.index("SM"), nm.index("S2")
        for z in (kette(nm.index("W2"), n_ - 1) + kette(0, i1 - 1) + W_["SM"].teil(0, m - 2.1),
                  W_["SM"].teil(m + 2.1, W_["SM"].L) + kette(i1 + 1, i2 - 1) + W_["S2"].teil(0, 22.9),
                  W_["S2"].teil(25.15, W_["S2"].L) + W_["O1"].teil(0, W_["O1"].L),
                  W_["O2"].teil(0, W_["O2"].L), kette(nm.index("N4"), nm.index("W1"))):
            g.sweep('Stone', _sauber(z, False), prof, age=.8, ash=0)

    def dach(self):
        g = self.g
        e, y0 = -.5, AT + .02
        K = dict(age=.45, ash=0)
        F = lambda p, y: (p[0], y, p[1])
        sw, se, ne, nw = lok([(602.0, -285.6), (660.0, -245.8), (679.0, -298.9), (614.9, -314.7)])
        # Der gewölbte Teil liegt 80 cm hinter den Eckrisaliten, die Traufe springt dort mit zurück
        sz = [0.0] + list(np.linspace(O1, O2, 13)) + [LO]
        n = len(sz) - 1
        ri_s = np.array(sz) / LO
        u = ri_s
        a0 = [math.atan2(p[1] - KZ, p[0] - KX) for p in (se, ne)]
        ri = [(KX + 176.15 * math.cos(a0[0] + (a0[1] - a0[0]) * t), KZ + 176.15 * math.sin(a0[0] + (a0[1] - a0[0]) * t)) for t in u]
        # Traufecken auf Gehrung
        def ecke(w0, w1):
            p, q = np.array(w0.xz(0, e)), np.array(w1.xz(0, e))
            M = np.array([w0.t[0], -w1.t[0]]).T
            k = np.linalg.solve(M, q - p)
            return tuple(p + w0.t[0] * k[0])
        cA = ecke(SA, SD)
        cD = ecke(SC, SD)
        z0 = Wand([ost(0), ost(2.0)])
        z1 = Wand([ost(LO - 2.0), ost(LO)])
        cB, cC = ecke(SA, z0), ecke(SC, z1)
        g.dach('RoofMetal', [F(cA, y0), F(cB, y0), F(se, FI), F(sw, FI)], **K)
        g.dach('RoofMetal', [F(cC, y0), F(cD, y0), F(nw, FI), F(ne, FI)], **K)
        g.dach('RoofMetal', [F(cD, y0), F(cA, y0), F(sw, FI), F(nw, FI)], **K)
        for i in range(n):
            eck = i in (0, n - 1)
            ab = [ost(sz[i + j], e if eck else e + VO) for j in (0, 1)]
            if i == 0:
                ab[0] = cB
            if i == n - 1:
                ab[1] = cC
            P = np.array([F(ab[0], y0), F(ab[1], y0), F(ri[i + 1], FI), F(ri[i], FI)], float)
            nr = np.cross(P[1] - P[0], P[3] - P[0])
            auf = nr[1] > 0
            nr = nr / np.linalg.norm(nr) * (1 if auf else -1)
            s0, s1 = sz[i], sz[i + 1]
            g.add('RoofMetal', P, np.repeat([nr], 4, 0), [(s0, 0), (s1, 0), (s1, 10.4), (s0, 10.4)], [(0, 1, 2), (0, 2, 3)] if auf else [(0, 2, 1), (0, 3, 2)], **K)
        for i, q in ((1, 1), (n - 1, -1)):              # Stirn zwischen dem vorderen und dem zurückliegenden Dachteil
            t_ = np.array(ost(sz[i] + q, 0)) - np.array(ost(sz[i], 0))
            g.poly('RoofMetal', [F(ost(sz[i], e), y0), F(ost(sz[i], e + VO), y0), F(ri[i], FI)], n=(t_[0], 0, t_[1]), **K)
        # Grate und Firstkante mit Blechwulst
        first = [sw] + ri + [nw]
        for a, b in ((cA, sw), (cB, se), (cC, ne), (cD, nw)):
            g.tube('RoofMetal', [F(a, y0), F(b, FI)], .10, 6, age=.6, ash=0)
        ring = [sw] + ri + [nw]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            g.tube('RoofMetal', [F(a, FI + .02), F(b, FI + .02)], .13, 6, age=.6, ash=0)
        # Lichthöfe nach LoD2
        H = [lok(h) for h in ([(674.0, -295.8), (661.2, -299.5), (659.3, -291.9), (672.5, -288.9)], [(658.7, -250.2), (662.2, -259.0), (648.4, -267.4), (644.3, -261.5)],
                              [(644.8, -268.4), (647.9, -272.2), (655.3, -289.8), (656.4, -293.9), (632.1, -299.7), (624.6, -282.8)], [(616.7, -310.9), (614.3, -304.9), (628.3, -298.5), (630.9, -307.7)],
                              [(606.1, -287.0), (617.7, -278.7), (622.7, -286.6), (609.0, -292.7)])]
        I = lok([(644.4, -272.0), (646.1, -274.4), (653.1, -290.3), (652.8, -292.4), (633.8, -297.5), (627.5, -283.8)])
        deck(g, 'Blechdeck', ring, FI, H, age=.45, ash=0)
        r4 = [(3.0, 5.2), (8.3, 10.7), (13.8, 16.4), (18.4, 20.6), (23.6, 25.6)]
        for i, h in enumerate(H):
            if i == 2:
                for k in range(6):
                    q = (k + 1) % 6
                    g.dach('RoofMetal', [F(h[k], FI), F(h[q], FI), F(I[q], 24.98), F(I[k], 24.98)], age=.5, ash=0)
                hof(g, I, 1.0, 24.98, r4[:4])
            else:
                hof(g, h, 1.0, FI, r4)
        # Aufkantung der Höfe
        for h in H:
            R = h if flaeche2(h) > 0 else h[::-1]
            g.sweep('RoofMetal', R, [(0, FI), (0, FI + .32), (-.2, FI + .36), (-.2, FI)], closed=True, age=.5, ash=0)
        # sieben gläserne Oberlichter über dem Plenarsaal
        p0, p1 = np.array(lok([(655.2, -266.6)])[0]), np.array(lok([(663.8, -286.4)])[0])
        t = (p1 - p0) / np.linalg.norm(p1 - p0)
        nq = np.array([-t[1], t[0]])
        L = np.linalg.norm(p1 - p0)
        for i in range(7):
            a, b = p0 + t * (L * i / 7 + .12), p0 + t * (L * (i + 1) / 7 - .12)
            c = (a + b) / 2
            h = 2.5
            E = [a - nq * h, b - nq * h, b + nq * h, a + nq * h]
            X = [c - nq * (h - .9), c + nq * (h - .9)]
            G = lambda p, y: (float(p[0]), y, float(p[1]))
            y, yo = FI + .30, FI + 1.25
            for R in ([E[0], E[1], X[0]], [E[1], E[2], X[1], X[0]], [E[2], E[3], X[1]], [E[3], E[0], X[0], X[1]]):
                k = len([1 for r in R if any(r is x for x in E)])
                g.dach('GlasDach', [G(p, y if j < 2 else yo) for j, p in enumerate(R)], **N0)
            Q = [tuple(map(float, p)) for p in E]
            g.sweep('Blechdeck', Q if flaeche2(Q) < 0 else Q[::-1], [(0, FI), (.06, FI), (.06, FI + .32), (-.05, FI + .34)], closed=True, age=.4, ash=0)
            g.tube('Blechdeck', [G(X[0], yo + .02), G(X[1], yo + .02)], .05, 5, age=.4, ash=0)
            for q in E:
                r = X[0] if np.linalg.norm(q - X[0]) < np.linalg.norm(q - X[1]) else X[1]
                g.tube('Blechdeck', [G(q, y + .02), G(r, yo + .02)], .045, 5, age=.4, ash=0)
        # Lüfterhauben auf dem First, Schornsteine und Aufbauten
        for s in (16.5, 28.5, 40.0, 66.0, 72.0):
            x, z = SC.xz(s, -8.3)
            g.lathe('RoofMetal', (x, z), [(.24, FI - .1), (.24, FI + .55), (.44, FI + .6), (.40, FI + .85), (.15, FI + 1.05), (0, FI + 1.1)], 10, age=.7, ash=0)
        for x, z, b, t_, h in ((608.6, -299.5, 1.6, 1.0, 1.7), (640.2, -262.8, 1.5, .9, 1.6), (668.5, -284.6, 1.2, 1.2, 1.3), (636.0, -303.3, 2.2, 1.4, 1.5), (622.8, -291.4 + 14, 1.6, .9, 1.5)):
            x, z = x - OX, z - OZ
            R = [(x - b / 2, z + t_ / 2), (x + b / 2, z + t_ / 2), (x + b / 2, z - t_ / 2), (x - b / 2, z - t_ / 2)]
            g.sweep('Putz', R, [(0, FI), (0, FI + h), (.07, FI + h + .04), (.07, FI + h + .16), (-.3, FI + h + .2)], closed=True, age=.6, ash=0)
            g.poly('Eisen', [(p[0], FI + h + .18, p[1]) for p in R], n=(0, 1, 0), **N0)
        # Dreiecksgiebel über den Eckrisaliten der Ostfront
        for c in (10.85, LO - 10.85):
            w = Wand([ost(c - 3, -.35), ost(c + 3, -.35)])
            h = 2.6
            m = w.L / 2
            giebelfeld(g, w, m, AT, 6.0, h, 0, .7)
            haube(g, w, m, AT + .02, 6.1, 'drei', h, .22, .22, age=.85)
            for q in (-1, 1):
                g.dach('RoofMetal', [self.punkt(w, m + q * 3.15, AT + .05, .2), self.punkt(w, m, AT + h + .26, .2), self.punkt(w, m, AT + h + .26, -3.4), self.punkt(w, m + q * 3.15, AT + .05, -3.4)], **K)

    def deckel(self):
        """Abdeckung zwischen Attika und Dachfuß an den Vorsprüngen"""
        g = self.g
        y = AT - .02
        P = lambda q: [(x, y, z) for x, z in q]
        s, d = SA.xz, SD.xz
        for q in ([s(S1 + .1, -1.2), s(S1 + .1, VR - .1), s(S4 - .1, VR - .1), s(S4 - .1, -1.2)], [d(W1 + .1, -1.2), d(W1 + .1, VW - .1), d(W2 - .1, VW - .1), d(W2 - .1, -1.2)]):
            g.poly('RoofMetal', P(q), n=(0, 1, 0), age=.6, ash=0)

    def bauen(self):
        self.west()
        self.sued()
        self.ostseite()
        self.nord()
        self.turm()
        self.umlauf()
        self.dach()
        self.deckel()
        g = self.g
        ring = [tuple(q) for n, w in self.W for q in w.p]
        g.kol(_sauber(ring), UNTEN, AT + 1.5)
        w = self.w["WR"]
        for s in (w.L / 2 - 7.45, w.L / 2 - 4.4, w.L / 2 + 4.4, w.L / 2 + 7.45):
            g.kol([w.xz(s - .9, 0), w.xz(s - .9, 1.15), w.xz(s + .9, 1.15), w.xz(s + .9, 0)], UNTEN, 14)
        q = SC.xz
        g.kol([q(49.2, 5.8), q(56.0, 5.8), q(56.0, -1.0), q(49.2, -1.0)], AT, 50)
        return g


def _sauber(P, zu=True):
    out = [tuple(P[0])]
    for p in P[1:]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > .004:
            out.append(tuple(p))
    if zu and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) < .004:
        out.pop()
    return out


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(5.2, 0), (20.75, 1.1), (29.75, 1.0), (36.0, .5), (46.0, 0)]


@gehoben(HOEHEN)
def bau():
    return Haus().bauen()


@gehoben(HOEHEN)
def strahler():
    """Anstrahlung nach Nachtfotos: hell und warm die Terrassenseite samt Turmsockel, schwächer die Front zum Schlossplatz.
    Auf dem Gurtgesims der Terrassenseite steht eine zweite Reihe Strahler vor den Bogenfenstern"""
    L = []
    hin = lambda w, s, d, y, p: L.append(((w.xz(s, d)[0], y, w.xz(s, d)[1]), p))
    for s in np.arange(2.0, 46.0, 4.4):
        hin(SC, s, 3.2, 5.6, 900.0)
    for s in np.arange(9.0, 46.0, 3.1):
        hin(SC, s, .55, G3 + .2, 22.0)
    hin(SC, 52.6, 11.0, 5.7, 2600.0)
    for s in (62.0, 71.0):
        hin(SC, s, 6.0, 5.7, 1100.0)
    for s in (3, 9, 15, 21, 27, 33, 39):
        hin(SD, s, 9.0, .3, 1700.0)
    for s in (14, 28):
        hin(SD, s, 3.2, 14.4, 260.0)
    for s, d, p in ((47.9, 2.35, 250.0), (57.3, 2.35, 250.0), (52.6, 7.0, 700.0)):
        hin(SC, s, d, 22.6, p)
    return L
