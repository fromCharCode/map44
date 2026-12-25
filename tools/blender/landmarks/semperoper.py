"""Semperoper, Gottfried und Manfred Semper 1871 bis 1878, Wiederaufbau bis 1985.

Aufriss, Grundriss und Schnitt nach "Die Bauten von Dresden" 1878 (gemeinfrei), Lage und heutige Umrisse nach dem LoD2-Modell.
Bühnenhaus nach dem historischen Aufriss: Traufe 32 m, First 38 m (das LoD2-Modell liegt dort rund fünf Meter zu hoch).
Front mit Exedra zeigt nach -z, y = 0 ist das Pflaster am Theaterplatz.
"""
import math
import numpy as np
import lmlib
import figuren_fein  # noqa: F401  (trägt die Dichter ein)
from lmlib import *
from lmlib import _clean

INFO = {"file": "semperoper.glb", "x": 359.89, "z": -437.81, "yaw": -148.5, "teilhoehe": 17.6,
        "schnitt": ("semperoper_haus.glb", lambda p: p[:, 2] > 5.0),            # Flügel und Bühnenhaus als eigene Datei, zusammen wären es über 30 MB
        "notes": "Semperoper nach Aufriss 1878: Bogenfront mit Exedra und Pantherquadriga, Unterfahrten, Zuschauerhaus, Bühnenhaus mit Giebeln. Front -z."}

ZC, R = 3.54, 30.64            # Kreis der Bogenfront
ZD, RD = 3.08, 23.68           # Kreis des Zuschauerhauses
G0, G1 = 7.36, 9.0             # Gurtgesims über dem Erdgeschoss
S0, S1 = 10.12, 14.9           # Säulen des Obergeschosses
K0, K1, ATT = 14.9, 16.35, 17.45
BAY = [12.35 + 8.2 * i for i in range(5)]
FASCHE = [(.24, 0), (.24, .09), (.15, .11), (.12, .06), (.02, .06), (0, .03)]
HEILIGE = ['heil_a', 'heil_c', 'heil_d', 'heil_g', 'heil_h', 'heil_f']


def palmette(g, w, s, d, y, h, mat='Stone'):
    """Stirnpalmette auf Mauerkronen: sieben Blätter fächerförmig über einem Wulst"""
    g.box(w, s - .24 * h, s + .24 * h, y, y + .14 * h, d - .12 * h, d + .12 * h, mat, ash=0)
    for i in range(7):
        a = math.radians(-78 + 26 * i)
        l = h * (.84 - .10 * abs(i - 3))
        P = [(w.xz(s + math.sin(a) * l * t, d + .05 * h * math.sin(math.pi * t)), y + .16 * h + math.cos(a) * l * t) for t in (.05, .45, .80, 1.0)]
        g.tube(mat, [(q[0], v, q[1]) for q, v in P], [.045 * h, .085 * h, .095 * h, .03 * h], 5, ash=0)


class Bau:
    def __init__(self):
        self.g = Geo()
        self.g.vorhang = False
        self.r = np.random.default_rng(1878)
        self.k = self.d = 0

    def dichter(self):
        """Nischenfiguren von Ernst Hähnel der Reihe nach"""
        self.d += 1
        return ('shakespeare', 'sophokles', 'moliere', 'euripides')[(self.d - 1) % 4]

    def figur(self, w, s, d, y, h=2.3, nm=None, mat=None):
        x, z = w.xz(s, d)
        self.k += 1
        self.g.fig(nm or HEILIGE[self.k * 5 % 6], x, y, z, w.yaw(s) + self.r.uniform(-.2, .2), h, mat)

    # ----- Erdgeschoss: Bossenquader, Rundbogenportale mit Keilsteinen
    def eg_portal(self, w, s, br=2.15, tuer=True):
        g = self.g
        o = Op(s, br, .55, 5.25, 'arch')
        g.age = .55
        g.fenster(w, o, .75, glas=None, mat='Stone')
        keilsteine(g, w, o, .72, .16, 11)
        z, b = -.72, br / 2
        # Tür mit zwei Flügeln, Kämpfer, Lünette mit Rautengitter
        g.rect(w, o.a, o.b, .55, 3.45, z, 'Wood', age=0)
        for sg in (-1, 1):
            for y0, y1 in ((.85, 1.75), (1.95, 3.2)):
                a = s + sg * b * .5
                g.box(w, a - b * .36, a + b * .36, y0, y1, z, z + .05, 'Wood', c=.03, age=0)
            g.scheibe(w, s + sg * b * .5, 2.55, [(b * .22, z + .05), (b * .2, z + .10), (0, z + .11)], 10, 'Wood', age=0)
        g.box(w, s - .04, s + .04, .55, 3.45, z, z + .08, 'Wood', faces='flr', age=0)
        g.sweep('Stone', [(o.a, z), (o.b, z)], [(.02, 3.4), (.10, 3.5), (.10, 3.95), (.18, 4.05), (.18, 4.2), (-.05, 4.24)], w=w, ash=0)
        q = Op(s, br, 4.2, 5.25, 'arch')
        ss = q.ss(w.ds)
        g.between(w, ss, q.lo(ss), q.hi(ss), z + .02, 'Glass', age=0)
        for i in range(1, 7):
            x = q.a + br * i / 7
            g.box(w, x - .02, x + .02, 4.2, float(q.hi(x)), z + .02, z + .06, 'Frame', faces='flr', age=0)
        for i in range(1, 5):
            y = 4.2 + 2.0 * i / 5
            hw = q.half(y)
            if hw > .1:
                g.box(w, s - hw, s + hw, y - .02, y + .02, z + .02, z + .06, 'Frame', faces='ftb', age=0)
        return o

    def eg_fenster(self, w, s, br=1.5):
        """Bogenfenster im Bossengeschoss der hinteren Flügel"""
        g = self.g
        o = Op(s, br, 2.4, 5.2, 'arch')
        g.age = .55
        g.fenster(w, o, .6, cols=2, rows=5, bar=.05, holz='FrameWhite')
        keilsteine(g, w, o, .6, .15, 9)
        g.sweep('Stone', [(s - br / 2 - .3, 0), (s - br / 2 - .3, .14), (s + br / 2 + .3, .14), (s + br / 2 + .3, 0)], [(-.02, 2.02), (.08, 2.10), (.10, 2.34), (-.3, 2.40)], w=w, ash=0)
        return o

    def eg_nische(self, w, s, sitz):
        """Muschelnische mit Sitzfigur auf Konsole"""
        g = self.g
        o = Op(s, 1.65, 3.0, 5.3, 'arch')
        g.age = .30
        g.nische(w, o, .8, ash=0)
        keilsteine(g, w, o, .66, .16, 9)
        g.age = .4
        g.lathe('Stone', (s, .0), [(.10, 1.5), (.28, 1.7), (.34, 1.95), (.55, 2.35), (.82, 2.62), (.95, 2.72), (.95, 2.95), (.2, 3.02)], 16, 0, 180, w=w, ash=0)
        x, z = w.xz(s, .12)
        g.fig(sitz, x, 3.0, z, w.yaw(s), 2.5)
        return o

    # ----- Obergeschoss
    def og_fenster(self, w, s, br=2.15, y0=9.3, licht='GlassLit'):
        """Foyerfenster: Rundbogen mit Archivolte auf Kämpfern, Balustrade davor"""
        g = self.g
        o = Op(s, br, y0, 13.05, 'arch')
        g.age = .30
        g.fenster(w, o, .62, frame=[(.30, 0), (.30, .10), (.20, .13), (.17, .08), (.04, .08), (0, .04)], cols=2, rows=1, bar=.09, rahmen=.13, glas=licht)
        zz = -.60
        g.box(w, o.a, o.b, 12.95, 13.12, zz, zz + .10, 'Frame', faces='ftb', age=0)
        for sg in (-1, 1):
            g.box(w, s + sg * br * .25 - .025, s + sg * br * .25 + .025, 12.9, float(o.hi(s + br * .25)), zz, zz + .06, 'Frame', faces='flr', age=0)
            g.sweep('Stone', [(s + sg * (br / 2 + .17) - .17, 0), (s + sg * (br / 2 + .17) - .17, .10), (s + sg * (br / 2 + .17) + .17, .10), (s + sg * (br / 2 + .17) + .17, 0)],
                    [(-.10, 12.72), (-.01, 12.72), (.05, 12.80), (.05, 12.98), (-.1, 13.0)], w=w, ash=0)
        # Schlussstein und Zwickelornament
        g.sweep('Stone', [(s - .17, 0), (s - .17, .24), (s + .17, .24), (s + .17, 0)], [(-.16, 13.95), (-.04, 13.95), (.0, 14.2), (.05, 14.7), (.05, 14.85)], w=w, ash=0)
        for sg in (-1, 1):
            for q, y, r in ((.92, 14.35, .20), (1.24, 14.1, .15), (1.12, 14.58, .13)):
                g.scheibe(w, s + sg * q * br / 2.15, y, [(r, 0), (r * .85, .09), (r * .4, .06), (0, .11)], 7, ash=0)
        return o

    def og_nische(self, w, s):
        g = self.g
        o = Op(s, 1.25, 11.2, 13.2, 'arch')
        g.age = .30
        g.nische(w, o, .6, ash=0)
        g.sweep('Stone', o.contour(), [(.24, 0), (.24, .10), (.14, .12), (.10, .06), (0, .05), (0, -.02)], w=w, plane='v', ash=0)
        g.age = .4
        g.lathe('Stone', (s, 0), [(.06, 9.95), (.2, 10.1), (.28, 10.5), (.55, 10.85), (.70, 10.95), (.70, 11.15), (.1, 11.2)], 14, 0, 180, w=w, ash=0)
        self.figur(w, s, .05, 11.2, 2.15)
        return o

    def feston(self, w, s0, s1, y=14.45):
        """Fruchtgehänge unter dem Gebälk"""
        g = self.g
        n = max(1, int(round((s1 - s0) / 1.1)))
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            t = np.linspace(0, 1, 7)
            S = a + (b - a) * t
            Y = y + .16 - .30 * np.sin(t * math.pi)
            V = w.map(S, Y, np.full(7, .06))
            g.tube('Stone', V, [.05, .075, .10, .115, .10, .075, .05], 5, ash=0)
            g.scheibe(w, a, y + .2, [(.13, 0), (.11, .10), (0, .13)], 7, ash=0)

    def doppelsaeule(self, w, s, frei=.24, r=.31, ab=.56, voll=True, kap=True):
        """gekuppelte Dreiviertelsäulen auf gemeinsamem Postament; liefert die Verkröpfung"""
        g = self.g
        g.age, g.ash = .5, 0.0
        b = 2 * ab + 2 * r + .34
        d = frei + r + .14
        g.sweep('Stone', [(s - b / 2, 0), (s - b / 2, d), (s + b / 2, d), (s + b / 2, 0)], [(.06, G1), (.06, G1 + .16), (.0, G1 + .22), (0, S0 - .20), (.05, S0 - .14), (.07, S0 - .04), (.03, S0), (-.6, S0 + .01)], w=w)
        for sg in (-1, 1):
            g.age, g.ash = .24, 1.0
            g.column((s + sg * ab, frei), r, S0, S1, w=w, hb=.30, hc=.74, segs=16, full=voll, cap=kap, trommel=1.6)
        g.age, g.ash = .45, 1.0
        g.box(w, s - ab - r - .1, s + ab + r + .1, S0, S1, 0, .09, faces='flr')
        return (s, 2 * ab + 2 * r + .12, frei + r - .02)

    def eg_pilaster(self, w, s, ab=.50, wd=.62):
        g = self.g
        g.age = .60
        for sg in (-1, 1):
            rustika(g, w, s + sg * ab, wd, 1.84, G0 - .32, .26)
            g.sweep('Stone', [(s + sg * ab - wd / 2, 0), (s + sg * ab - wd / 2, .26), (s + sg * ab + wd / 2, .26), (s + sg * ab + wd / 2, 0)], [(-.26, G0 - .33), (.0, G0 - .33), (.05, G0 - .28), (.05, G0 - .20), (.09, G0 - .12), (.09, G0 + .02)], w=w, ash=0)
            g.sweep('Stone', [(s + sg * ab - wd / 2, 0), (s + sg * ab - wd / 2, .26), (s + sg * ab + wd / 2, .26), (s + sg * ab + wd / 2, 0)], [(.10, 1.38), (.10, 1.58), (.05, 1.66), (.06, 1.74), (.0, 1.84)], w=w, ash=0)
        return (s, 2 * ab + wd + .06, .26)

    def waende(self, w, eg, og, luecke=None):
        g = self.g
        g.age, g.ash = .56, 1.0
        g.panel(w, 0, w.L, -.6, G0 + .1, [o for o in eg if o], mat='Bossen')
        g.age = .38
        for a, b in ((0, w.L),) if luecke is None else ((0, luecke[0]), (luecke[1], w.L)):
            g.panel(w, a, b, G1 - .1, K0 + .1, [o for o in og if o and a < o.c < b])

    # ----- umlaufende Gliederung
    def umlauf(self, st):
        g = self.g
        a, b, c = [], [], []
        for w, ve, vo, *_ in st:
            a += kropf(w, ve)
            b += kropf(w, vo)
            c += kropf(w, [(s, wd + .2, p + .1) for s, wd, p in ve])
        g.age, g.ash = .55, 0.0
        g.sweep('Stone', c, [(.06, -1.2), (.06, 1.18), (.12, 1.24), (.12, 1.34), (-.15, 1.40)], closed=True)
        # Gurtgesims und Stylobat
        h = G1 - G0
        g.sweep('Stone', a, [(-.35, G0), (.0, G0), (.05, G0), (.05, G0 + .16), (.09, G0 + .18), (.09, G0 + .36), (.16, G0 + .42), (.02, G0 + .44), (.02, G0 + .92), (.10, G0 + .98), (.16, G0 + 1.06), (.52, G0 + 1.10), (.52, G0 + 1.28),
                             (.58, G0 + 1.32), (.66, G0 + 1.44), (.66, G0 + 1.50), (.55, G1), (-.4, G1 + .03)], closed=True)
        g.age = .60
        g.sweep('Stone', b, profil_gebaelk(K0, K1, .80), closed=True)
        for w, ve, vo, *_ in st:
            g.untersicht(w, vo, K0 + .01, age=.5)
            g.untersicht(w, vo, K1 + .05, oben=True, age=.6)
        # Attikabalustrade
        q = []
        for w, ve, vo, *_ in st:
            q += kropf(w, [(s, wd, min(p, .5)) for s, wd, p in vo], d=-.22)
        g.age = .68
        g.sweep('Stone', q, [(.05, K1), (.05, K1 + .16), (.0, K1 + .2), (-1.5, K1 + .23)], closed=True)
        y0 = K1 + .18
        for w, ve, vo, art, fg in st:
            if art == 'ohne':
                continue
            x = 0.0
            for s, wd, p in sorted(vo) + [(w.L + .5, 1.0, 0)]:
                e = min(w.L, s - wd / 2)
                if e - x > .9:
                    n = max(1, int(round((e - x) / 3.4)))
                    for i in range(n):
                        u0, u1 = x + (e - x) * i / n, x + (e - x) * (i + 1) / n
                        if i:
                            g.pfosten(w, u0, .5, y0, ATT - y0, .46, d=-.22)
                        g.balustrade(w, u0 + (.25 if i else 0), u1 - (.25 if i < n - 1 else 0), y0, ATT - y0, .34, d=-.22, step=.36, r=.10)
                elif e - x > .04:
                    g.box(w, x, e, y0, ATT, -.40, -.04, ash=0)
                    r_ = Wand([w.xz(e, -.40), w.xz(x, -.40)])
                    g.rect(r_, 0, r_.L, y0, ATT, 0, ash=0)
                if s < w.L + .3:
                    pd = min(p, .5)
                    pa, pb = max(0, s - wd / 2), min(w.L, s + wd / 2)
                    g.pfosten(w, (pa + pb) / 2, pb - pa, y0, ATT - y0, .60, d=-.22 + pd * .7)
                    if fg:
                        for sg in ((-.56, .56) if fg == 2 else (0,)):
                            self.figur(w, s + sg, -.22 + pd * .7, ATT, 2.35)
                x = min(w.L, s + wd / 2)

    # ----- Exedra mit Pantherquadriga
    def exedra(self):
        g = self.g
        # Das Obergeschoss steht einen Meter hinter dem Erdgeschoss (zwei Aufnahmen und Höhen der Befliegung), dazwischen liegt der Balkon
        bx, zf, zu = 5.1, -31.1, -30.1
        w = Wand([(bx, zf), (-bx, zf)])
        # längere Hilfswände für Säulen und Gebälk, die über die Ecken hinausgreifen: s = 6 ist die Mitte
        lang = lambda z: Wand([(6.0, z), (-6.0, z)])
        we, wo = lang(zf), lang(zu)
        M = bx
        wr, wl = Wand([(bx, -25.0), (bx, zf)]), Wand([(-bx, zf), (-bx, -25.0)])
        # Erdgeschoss: tonnengewölbte Vorhalle
        o = Op(M, 4.0, .55, 4.95, 'arch', n=20)
        g.age = .22
        g.fenster(w, o, 4.3, frame=[(.42, 0), (.42, .14), (.30, .18), (.26, .10), (.05, .10), (0, .04)], glas=None)
        g.age, g.ash = .34, 1.0
        g.panel(w, 0, w.L, -.6, G0 + .1, [o])
        for q in (wr, wl):
            g.rect(q, 0, q.L, -.6, G0 + .1)
        # Kassetten im Gewölbe als Gurte
        for d in (-.9, -1.9, -2.9, -3.9):
            g.sweep('Stone', o.contour(), [(0, d - .16), (-.10, d - .12), (-.10, d + .12), (0, d + .16)][::-1], w=w, plane='v', ash=0, age=.25)
        z = -4.28
        g.rect(w, M - 2.0, M + 2.0, .55, 7.0, z, age=.25)
        g.box(w, M - 1.15, M + 1.15, .55, 3.9, z, z + .06, 'Wood', age=0)
        for sg in (-1, 1):
            for y0, y1 in ((.85, 1.9), (2.1, 3.65)):
                g.box(w, M + sg * .56 - .42, M + sg * .56 + .42, y0, y1, z + .06, z + .12, 'Wood', c=.04, age=0)
        g.sweep('Stone', [(M - 1.15, .55), (M - 1.15, 3.9), (M + 1.15, 3.9), (M + 1.15, .55)], [(.32, z), (.32, z + .14), (.18, z + .2), (.1, z + .1), (0, z + .1), (0, z)], w=w, plane='v', ash=0, age=.2)
        g.sweep('Stone', [(M - 1.7, 4.45), (M, 5.15), (M + 1.7, 4.45)], [(.22, z), (.22, z + .4), (.12, z + .36), (.06, z + .2), (0, z + .14), (0, z)], w=w, plane='v', caps=True, ash=0, age=.25)
        g.box(w, M - 1.7, M + 1.7, 4.25, 4.45, z, z + .32, ash=0, age=.25)
        keil = [(-.22, 6.75), (-.30, 7.35), (.30, 7.35), (.22, 6.75)]
        g.sweep('Stone', [(M + a, y) for a, y in keil], [(0, 0), (0, .42), (-.04, .46)], w=w, plane='v', closed=True, ash=0)
        V, N = w.map(np.array([M - .19, M - .263, M + .263, M + .19]), np.array([6.79, 7.31, 7.31, 6.79]), np.full(4, .458), np.repeat([[0, 0, 1.0]], 4, 0))
        g.poly('Stone', V, n=N[0], ash=0)
        g.scheibe(w, M, 7.08, [(.2, .44), (.18, .54), (0, .58)], 9, ash=0)
        SF = 2.45
        for sg in (-1, 1):
            # zwei Säulen vor der Front, eine dritte zurückgesetzt an der Ecke, alle auf hohen Postamenten
            for c, d in ((2.52, .92), (4.18, .92), (5.30, .35)):
                s0 = 6 + sg * c
                g.age, g.ash = .30, 1.0
                g.column((s0, d), .32, SF, G0, w=we, hb=.28, hc=.64, segs=18, trommel=1.7)
                g.age = .5
                g.sweep('Stone', [(s0 - .42, -.6), (s0 - .42, d + .42), (s0 + .42, d + .42), (s0 + .42, -.6)], [(.06, -.6), (.06, .5), (0, .58), (0, SF - .26), (.05, SF - .19), (.07, SF - .09), (.04, SF), (-.5, SF + .01)], w=we, ash=0)
                if c < 5:
                    g.age = .4
                    g.pilaster(w, M + sg * c, .58, .12, SF, G0, hb=.28, hc=.64, full=False, ash=0)
            # Postament mit Sitzfigur (Goethe links, Schiller rechts vom Betrachter)
            c = M + sg * 3.35
            g.age = .45
            g.sweep('Stone', [(c - .74, 1.0), (c - .74, 2.75), (c + .74, 2.75), (c + .74, 1.0)], [(.12, -.6), (.12, .35), (.02, .48), (0, .5), (0, 1.75), (.08, 1.86), (.10, 2.02), (.02, 2.10), (-.74, 2.11)], w=w, ash=0)
            g.box(w, c - .52, c + .52, .7, 1.6, 2.75, 2.80, c=.03, ash=0)
            x, zz = w.xz(c, 1.95)
            g.fig('goethe' if sg < 0 else 'schiller', x, 2.1, zz, w.yaw(c), 2.85)
        # Eckpfeiler aus Bossenquadern tragen an den Flanken das Gebälk der Ecksäule
        for q, s0 in ((wr, wr.L - .62), (wl, .62)):
            g.age, g.ash = .5, 1.0
            rustika(g, q, s0, 1.24, -.6, G0 + .1, .50)

        def rechts(P):
            return [(-x, z) for x, z in P[::-1]]
        # Grundriss des Gebälks je Seite, von der Flanke über die Ecke zur Mitte
        eg = [(bx, -24.6), (bx, zf + 1.22), (5.68, zf + 1.22), (5.68, zf - .72), (4.60, zf - .72), (4.60, zf - 1.30), (2.14, zf - 1.30), (2.14, zf)]
        full = eg + rechts(eg)
        g.age, g.ash = .42, 0.0
        unten = eg[2:] + [(2.14, zf + 1.22)]
        for P in (unten, rechts(unten)):
            g.poly('Stone', [(x, G0 + .01, z) for x, z in P], n=(0, -1, 0), age=.5)
        g.sweep('Stone', full, [(-.10, G0), (.0, G0), (.05, G0), (.05, G0 + .16), (.09, G0 + .18), (.09, G0 + .36), (.16, G0 + .42), (.02, G0 + .44), (.02, G0 + .92), (.08, G0 + .98), (.13, G0 + 1.06), (.36, G0 + 1.10), (.36, G0 + 1.28),
                                (.41, G0 + 1.32), (.46, G0 + 1.44), (.46, G0 + 1.50), (.38, G1), (-.05, G1 + .02)])
        # Balkon: über den Säulenpaaren springt die Balustrade vor, in der Mitte steht sie auf der Wandflucht zurück
        g.poly('Stone', [(x, G1 + .02, z) for x, z in [(bx, zu)] + eg[1:] + rechts(eg[1:]) + [(-bx, zu)]], n=(0, 1, 0), age=.6)
        yb = G1 + .02
        g.balustrade(we, 6 - 2.10, 6 + 2.10, yb, 1.05, .32, d=-.02, step=.34)
        for sg in (-1, 1):
            u0, u1 = sorted((6 + sg * 2.82, 6 + sg * 4.16))
            g.balustrade(we, u0, u1, yb, 1.05, .32, d=1.04, step=.34)
            g.pfosten(we, 6 + sg * 2.54, .56, yb, 1.08, .46, d=1.04)
            g.pfosten(we, 6 + sg * 4.38, .44, yb, 1.08, .46, d=1.04)
            g.pfosten(we, 6 + sg * 2.32, .44, yb, 1.08, .46, d=-.02)
            for x, a, b in ((2.54, zf - .82, zf - .20), (4.42, zf - .82, zf + .2)):
                q = Wand([(sg * x, b), (sg * x, a)]) if sg * (1 if x > 3 else -1) > 0 else Wand([(sg * x, a), (sg * x, b)])
                g.balustrade(q, 0, q.L, yb, 1.05, .32, step=.34)
        # Obergeschoss: große Nische, seitlich je zwei Säulen vor Bossenpfeilern
        rn, sp = 3.02, 16.45
        w, wr, wl, zf = Wand([(bx, zu), (-bx, zu)]), Wand([(bx, -25.0), (bx, zu)]), Wand([(-bx, zu), (-bx, -25.0)]), zu
        on = Op(M, 2 * rn, G1 + .02, sp, 'arch', n=28)
        g.age = .16
        g.nische(w, on, 3.9, segs=28, kalotte='Mosaik', ash=0)
        g.age, g.ash = .45, 1.0
        for u0, u1 in ((0, M - rn), (M + rn, 2 * bx)):
            g.rect(w, u0, u1, G1, K0 + .1, 0, 'Bossen')
        for q in (wr, wl):
            g.rect(q, 0, q.L, G1, K0 + .1, 0, 'Bossen')
        for sg in (-1, 1):
            g.age = .5
            rustika(g, w, M + sg * 4.16, 1.50, G1, K0 + .1, .34)
            # drei Säulen: die mittlere steht frei vor dem Bossenpfeiler, die beiden anderen zurück an Nische und Ecke
            for c, d in ((2.98, .38), (4.15, 1.36), (5.20, .35)):
                s0 = 6 + sg * c
                g.age, g.ash = .15, 1.0
                g.column((s0, d), .30, S0, S1, w=wo, hb=.32, hc=.76, segs=18, cap=False, trommel=1.6)       # Kapitelle: semper_exedra.py
                g.age = .3
                g.sweep('Stone', [(s0 - .43, -.4), (s0 - .43, d + .43), (s0 + .43, d + .43), (s0 + .43, -.4)], [(.05, G1), (.05, G1 + .16), (0, G1 + .22), (0, S0 - .2), (.05, S0 - .12), (.03, S0), (-.5, S0 + .01)], w=wo, ash=0)
        for q, s0 in ((wr, wr.L - .55), (wl, .55)):
            g.age, g.ash = .5, 1.0
            rustika(g, q, s0, 1.10, G1, K0 + .1, .40)
        pr = profil_gebaelk(K0, K1, .50, sicht=.10)
        g.age, g.ash = .35, 0.0
        # Gebälk: läuft über der Ecksäule herum, springt über der mittleren vor und biegt innen in die Nische ein
        og = [(bx, -24.6), (bx, zu + 1.10), (5.54, zu + 1.10), (5.54, zu - .69), (4.50, zu - .69), (4.50, zu - 1.69), (3.80, zu - 1.69), (3.80, zu - .69), (2.52, zu - .69), (2.52, zu + 1.62)]
        for P in (og, rechts(og)):
            g.sweep('Stone', P, pr)
            R = P[2:] if P is og else P[:-2]
            for y, n in ((K0 + .01, -1), (K1 + .03, 1)):
                g.poly('Stone', [(x, y, z) for x, z in R], n=(0, n, 0), age=.5 if n < 0 else .8)
        # Nische innen nach Fotos: grüner Marmor mit gelben Feldern und roten Rundscheiben in weißen Rahmen, darüber ein goldenes Band
        # (Girlanden in semper_exedra.py). Winkel az in Grad ab der Mitte, + rechts vom Betrachter
        th = np.linspace(0, math.pi, 41)
        wn = Wand([(rn * math.cos(t), zf + 3.9 * math.sin(t)) for t in th], glatt=True, ds=.35)
        sz = lambda az: wn.L * (az + 90) / 180
        g.age = .15
        g.sweep('Stone', wn.teil(0, wn.L), [(p * .62, y) for p, y in profil_gebaelk(K0, K1, .62)[:-1]] + [(0, K1)], w=None, age=.2)
        g.sweep('Stone', wn.teil(0, wn.L), [(.02, 14.36), (.07, 14.40), (.10, 14.46), (.05, 14.52), (.02, 14.56), (.02, K0)], age=.15, ash=0)
        g.sweep('Stone', wn.teil(0, wn.L), [(.14, G1), (.14, G1 + .85), (.18, G1 + .92), (.02, G1 + .98), (.02, G1 + 1.05)], age=.2)
        g.rect(wn, 0, wn.L, G1 + 1.0, 13.62, .02, 'TafelGruen', age=0)
        g.rect(wn, 0, wn.L, 13.58, 14.40, .015, 'Gold', age=0)
        g.sweep('Stone', wn.teil(0, wn.L), [(.02, 13.53), (.05, 13.55), (.05, 13.59), (.02, 13.61)], age=.1, ash=0)
        g.sweep('TafelGrau', wn.teil(0, wn.L), [(.025, 12.16), (.035, 12.17), (.035, 12.40), (.025, 12.41)], age=0)
        for sg in (-1, 1):
            for a0, a1, y0, y1, m in ((35.2, 67.6, G1 + 1.15, 12.02, 'TafelGelb'), (28.2, 31.2, G1 + 1.15, 12.02, 'TafelGelb'), (71.6, 84, G1 + 1.15, 12.02, 'TafelGelb'),
                                      (35.2, 67.6, 12.53, 13.49, 'TafelHell'), (71.6, 84, 12.53, 13.49, 'TafelHell')):
                u0, u1 = sorted((sz(sg * a0), sz(sg * a1)))
                g.rect(wn, u0, u1, y0, y1, .035, m, age=0)
                g.sweep('Porzellan', [(u0, y0), (u0, y1), (u1, y1), (u1, y0)], [(.055, .02), (.055, .05), (0, .05), (0, .03)], w=wn, plane='v', closed=True, ash=0, age=0)
            g.scheibe(wn, sz(sg * 51.4), 13.01, [(.475, .03), (.475, .055), (.43, .055)], 28, 'Porzellan', ash=0, age=0)
            g.scheibe(wn, sz(sg * 51.4), 13.01, [(.43, .05), (0, .05)], 28, 'TafelRot', ash=0, age=0)
        # Prunktür: flache Ädikula vor der gekrümmten Wand, gebrochener Segmentgiebel mit Kartusche (semper_exedra.py)
        zt = zf + 3.50
        wt = Wand([(1.75, zt), (-1.75, zt)])
        c = 1.75
        g.age, g.ash = .12, 0.0
        for sg in (-1, 1):
            u0, u1 = sorted((c + sg * .93, c + sg * 1.30))
            g.box(wt, u0, u1, G1, 12.62, -.45, .06, ash=0)
            u0, u1 = sorted((c + sg * 1.02, c + sg * 1.27))
            g.box(wt, u0, u1, 12.62, 13.06, -.1, .24, c=.03, ash=0)                   # Kapitellkonsolen
            for i in range(4):
                g.box(wt, u0 + .03 + .052 * i, u0 + .065 + .052 * i, 12.70, 12.98, .24, .27, faces='flrtb', ash=0)
        g.box(wt, c - 1.30, c + 1.30, 12.07, 13.10, -.45, .05, ash=0)
        g.sweep('Stone', [(c - .93, G1), (c - .93, 12.07), (c + .93, 12.07), (c + .93, G1)], [(.30, .05), (.30, .13), (.24, .15), (.19, .11), (.13, .10), (.11, .07), (.02, .06), (0, .03), (0, -.30)], w=wt, plane='v', ash=0)
        for i in range(17):
            g.scheibe(wt, c - .96 + .12 * i, 12.80 - .035 * math.sin(math.pi * i / 16), [(.062, .05), (.05, .10), (.02, .12), (0, .125)], 7, ash=0, sq=(1, 1.25))
        ge = [(c - 1.36, -.40), (c - 1.36, .14), (c + 1.36, .14), (c + 1.36, -.40)]
        g.sweep('Stone', ge, [(.0, 13.06), (.04, 13.10), (.08, 13.13), (.10, 13.17), (.30, 13.21), (.31, 13.30), (.36, 13.36), (-.5, 13.38)], w=wt, ash=0)
        for sg in (-1, 1):
            t = np.linspace(0, 1, 10)
            p = [(c + sg * (1.70 - 1.10 * q), 12.22 + math.sqrt(2.03 ** 2 - (1.70 - 1.10 * q) ** 2)) for q in t]
            g.sweep('Stone', p if sg < 0 else p[::-1], [(.10, .0), (.10, .48), (.04, .50), (.0, .40), (-.05, .38), (-.08, .30), (-.08, .0)], w=wt, plane='v', caps=True, ash=0)
            k = p + [(c + sg * .60, 13.36), (c + sg * 1.70, 13.36)]
            g.poly('Stone', [(lambda q: (q[0], y, q[1]))(wt.xz(u, .10)) for u, y in k], n=(0, 0, -1), ash=0)
        # Türflügel aus dunklem Holz mit vergitterten Scheiben
        g.box(wt, c - .93, c + .93, G1, 12.07, -.34, -.28, 'FrameBraun', faces='f', age=0)
        for u0, u1, y0, y1 in ((c - .74, c + .74, 11.05, 11.90), (c - .80, c - .06, G1 + .75, 10.85), (c + .06, c + .80, G1 + .75, 10.85)):
            g.rect(wt, u0, u1, y0, y1, -.26, 'Glass', age=0)
            g.sweep('FrameBraun', [(u0, y0), (u0, y1), (u1, y1), (u1, y0)], [(.07, -.28), (.06, -.235), (.02, -.225), (0, -.26)], w=wt, plane='v', closed=True, ash=0, age=0)
            for i in range(1, int((u1 - u0) / .13)):
                g.box(wt, u0 + .13 * i - .006, u0 + .13 * i + .006, y0, y1, -.26, -.245, 'Eisen', faces='f', age=0)
            for i in range(1, int((y1 - y0) / .13)):
                g.box(wt, u0, u1, y0 + .13 * i - .006, y0 + .13 * i + .006, -.26, -.245, 'Eisen', faces='f', age=0)
        # Bogenzone und Attika
        y1, y2 = 20.1, 21.05
        # der Bogen ist enger als die Nische dahinter, die Wölbung verschwindet hinter seiner Leibung
        ra, sa = 2.72, 16.25
        ob = Op(M, 2 * ra, sa, sa, 'arch', n=28)
        g.age, g.ash = .35, 1.0
        g.panel(w, 0, 2 * bx, sa, y1 + .1, [ob])
        g.age = .16
        g.sweep('Stone', ob.contour()[1:-1], [(.46, 0), (.46, .12), (.38, .16), (.33, .09), (.22, .09), (.18, .12), (.05, .12), (0, .05), (0, -.42)], w=w, plane='v', ash=0)
        for q in (Wand([(bx, -24.6), (bx, zf)]), Wand([(-bx, zf), (-bx, -24.6)]), Wand([(-bx, -24.6), (bx, -24.6)])):
            g.age, g.ash = .45, 1.0
            g.rect(q, 0, q.L, K1 - .1, y1 + .1)
        for sg in (-1, 1):
            # die Sphingen der Zwickel stehen in semper_exedra.py. Bossenpfeiler über den Säulenpaaren, davor eine Muse, eine zweite an der Flanke
            u0, u1 = sorted((M + sg * 3.46, M + sg * 4.96))
            rustika(g, w, (u0 + u1) / 2, u1 - u0, K1 - .02, 19.50, .24, age=.5)
            # Musen über der vorderen Säule und über der Ecksäule
            for u, dd, yf, br, i in ((6 + sg * 4.15, 1.33, 17.80, .40, 0), (6 + sg * 5.20, .34, 17.60, .36, 1)):
                x, zz = wo.xz(u, dd)
                g.sweep('Stone', [(u - br, dd - br), (u - br, dd + br), (u + br, dd + br), (u + br, dd - br)],
                        [(.05, K1), (.05, K1 + .26), (.0, K1 + .33), (.0, yf - .28), (.05, yf - .20), (.08, yf - .11), (.08, yf - .02), (-br, yf)], w=wo, closed=True, ash=0, age=.5)
                g.fig(HEILIGE[(2 * i + (sg > 0)) % 6], x, yf, zz, wo.yaw(u) + sg * (.15 if i == 0 else .45), 2.05, 'Bronze')
        # Gesimsband auf Höhe des Bogenscheitels, um die Pfeiler verkröpft, in der Mitte vom Schlussstein getragen
        band = kropf(w, [(M - 4.21, 1.50, .24), (M, .74, .40), (M + 4.21, 1.50, .24)])
        g.sweep('Stone', [(bx, -24.6)] + band + [(-bx, -24.6)], [(.0, 19.48), (.05, 19.51), (.07, 19.58), (.12, 19.61), (.12, 19.69), (.03, 19.73), (.0, 19.75), (-.45, 19.76)], ash=0, age=.4)
        # Schlussstein als Volutenkonsole mit Akanthusblatt
        g.age = .2
        konsole(g, w, M, 18.70, 19.50, .52, .42)
        for sg in (-1, 1):
            g.sweep('Stone', [(M + sg * .27, 18.78), (M + sg * .31, 19.44)][::sg], [(.03, 0), (.03, .16), (-.03, .18), (-.06, .12)], w=w, plane='v', caps=True, ash=0)
        if not lmlib.GROB:
            p = w.xz(M, .30)
            g.leaf((p[0], 18.80, p[1]), np.array([0, 0, -1.0]), np.array([0, 1.0, 0]), .52, .44, .15, ash=0)
        g.age = .55
        rk = [(bx, -24.6)] + kropf(w, [(M - 4.0, 2.2, .35), (M + 4.0, 2.2, .35)]) + [(-bx, -24.6)]
        g.sweep('Stone', _clean(rk, True), profil_gebaelk(y1, y2, .52), closed=True, ash=0)
        g.poly('Stone', [(bx, y2 + .05, -24.6), (bx, y2 + .05, zf - .30), (-bx, y2 + .05, zf - .30), (-bx, y2 + .05, -24.6)], n=(0, 1, 0), age=.8, ash=0)
        wk = Wand([(bx, zf - .35), (-bx, zf - .35)])
        for i in range(27):
            u = (i + .5) * w.L / 27
            konsole(g, wk if abs(u - M) > 2.9 else w, u, y1 + .42, y1 + .72, .17, .34, age=.4)
        for q in (Wand([(bx, -24.6), (bx, zf)]), Wand([(-bx, zf), (-bx, -24.6)])):
            for i in range(14):
                konsole(g, q, (i + .5) * q.L / 14, y1 + .42, y1 + .72, .17, .34, age=.4)
        # Brüstung und Postamente stehen hinter dem Gesims zurück (aus zwei Aufnahmen: von unten verschwindet ihr Fuß)
        wf = Wand([(bx, zf + .55), (-bx, zf + .55)])
        g.age = .6
        g.box(wf, .3, 2 * bx - .3, y2 - .05, y2 + .21, -.17, .22, faces='fbt', ash=0)
        for u0, u1 in ((1.3, 3.0), (3.4, 6.8), (7.2, 8.9)):
            g.balustrade(wf, u0, u1, y2 + .20, 1.0, .32, step=.33)
        for u in (3.2, 7.0):
            g.pfosten(wf, u, .5, y2 + .20, 1.02, .42)
        for q in (Wand([(bx - .25, -24.8), (bx - .25, zf + .9)]), Wand([(-bx + .25, zf + .9), (-bx + .25, -24.8)])):
            g.balustrade(q, 0, q.L, y2, 1.20, .32, step=.33)
        for sg in (-1, 1):
            u = M + sg * 4.2
            g.pfosten(wf, u, .95, y2, 1.4, .95)
            x, zz = wf.xz(u, 0)
            g.sweep('Stone', [(x + .475, zz - .475), (x + .475, zz + .475), (x - .475, zz + .475), (x - .475, zz - .475)][::-1], [(0, y2 + 1.25), (.08, y2 + 1.30), (.18, y2 + 1.40), (.18, y2 + 1.52), (.05, y2 + 1.65), (-.4, y2 + 1.65)], closed=True, ash=0)
        # Quadriga, Tambour und Pinienzapfen: semper_exedra.py

    # ----- Zuschauerhaus
    def trommel(self):
        g = self.g
        th = 55.0
        P = bogen(0, ZD, RD, 90 - 90 - (90 - th), -180 + (90 - th), 60)
        w = Wand(P, True)
        re = Wand([(P[0][0], 12.2), P[0]])
        li = Wand([P[-1], (P[-1][0], 12.2)])
        y0, y1, yk, yt = 17.0, 21.05, 23.65, 24.85      # Traufe und First nach dem Oberflächenmodell
        st = []
        bog = lambda t: w.L / 2 - RD * math.radians(t)
        pil = [bog(4.0 + 8.0 * i) for i in range(-7, 7)]
        fen = [bog(8.0 * i) for i in range(-6, 7)]
        for q, pi, fe in ((re, [1.0, 5.9, 10.8, 15.7, 20.6], [3.45, 8.35, 13.25, 18.15]), (w, pil, fen), (li, [re.L - s for s in (1.0, 5.9, 10.8, 15.7, 20.6)], [re.L - s for s in (3.45, 8.35, 13.25, 18.15)])):
            up, dn = [], []
            for s in fe:
                o = Op(s, 1.35, 21.75, 23.3)
                g.age = .25
                g.fenster(q, o, .35, frame=[(.18, 0), (.18, .07), (0, .05)], glas='FrameBraun', holz=None)
                for i in range(1, 9):
                    y = o.y0 + (o.y1 - o.y0) * i / 9
                    g.sweep('FrameBraun', [(o.a, -.33), (o.b, -.33)], [(0, y - .02), (.10, y - .06), (.0, y + .05)], w=q, age=0, ash=0)
                up.append(o)
                o = Op(s, 1.15, 19.7, 20.15)
                g.fenster(q, o, .3, glas='FrameBraun', holz=None)
                g.box(q, s - .07, s + .07, o.y0, o.y1, -.25, -.04, faces='flr', ash=0)          # Steinpfosten in der Mitte
                dn.append(o)
            g.age, g.ash = .20, 1.0
            g.panel(q, 0, q.L, y0, y1, dn)
            g.panel(q, 0, q.L, y1, yk + .1, up)
            for s in pi:
                g.age, g.ash = .24, 1.0
                g.box(q, s - .36, s + .36, y0, yk, 0, .24, faces='flr', c=.02)
                g.sweep('Stone', [(s - .36, 0), (s - .36, .24), (s + .36, .24), (s + .36, 0)], [(0, yk - .3), (.05, yk - .24), (.05, yk - .16), (.09, yk - .06), (.09, yk + .02)], w=q, ash=0)
            st.append((q, [(s, .74, .24) for s in pi]))
        g.age, g.ash = .30, 0.0
        for a, b in (((.0, y1 - .16), (.10, y1 + .10)), ((0, 19.2), (.08, 19.38)), ((0, 20.42), (.08, 20.58))):
            for q, v in st:
                g.sweep('Stone', kropf(q, [(s, wd, p) for s, wd, p in v]), [(-.02, a[1]), (b[0], a[1] + .05), (b[0], b[1] - .03), (-.05, b[1])])
        pf = []
        for q, v in st:
            pf += kropf(q, v)
        g.age = .45
        # Konsolfries und Kranzgesims
        g.sweep('Stone', pf, [(0, yk), (.06, yk), (.06, yk + .18), (.12, yk + .22), (.12, yk + .34), (.03, yk + .36), (.03, yk + .62), (.16, yk + .70), (.62, yk + .76), (.62, yk + .94), (.70, yk + 1.0), (.78, yk + 1.12), (.78, yt - .04), (-.4, yt + .02)])
        for q, v in st:
            n = int(q.L / .62)
            for i in range(n):
                konsole(g, q, (i + .5) * q.L / n, yk + .36, yk + .72, .20, .46, age=.35)
        # Rückwand zwischen Zuschauerhaus und Bühnenhaus bis unter das Dach
        for a, b in ((P[-1][0], -15.5), (15.5, P[0][0])):
            g.rect(Wand([(a, 12.15), (b, 12.15)]), 0, abs(b - a), y0, yt, age=.35, ash=1.0)
            f = lambda x: yt + (28.55 - yt) * (1 - abs(x) / (P[0][0] + .55))
            g.poly('Stone', [(a, yt - .1, 12.15), (b, yt - .1, 12.15), (b, f(b), 12.15), (a, f(a), 12.15)], n=(0, 0, 1), age=.35, ash=1.0)
        # Palmetten auf Postamenten über jedem Pilaster
        for q, v in st:
            for s, wd, p in v:
                if q is w and abs(s - w.L / 2) < RD * math.radians(6):
                    continue                                        # hinter der Quadriga stehen keine
                g.age = .55
                g.box(q, s - .28, s + .28, yt - .02, yt + .52, -.35, .25, ash=0)
                palmette(g, q, s, -.05, yt + .52, .95)
        # Kupferdach: vorn kegelförmig, hinten Satteldach mit flachem First
        yr, ze = yt + .02, -4.6
        fi = (0, 28.55, ze)
        E = [w.xz(s, .55) for s in np.linspace(0, w.L, 37)]
        E[0], E[-1] = (P[0][0] + .55, P[0][1]), (P[-1][0] - .55, P[-1][1])
        K = dict(age=.32, ash=0)
        for i in range(36):
            a, b = E[i], E[i + 1]
            u = i * RD * math.radians(110) / 36
            du = RD * math.radians(110) / 36
            P3 = np.array([(a[0], yr, a[1]), (b[0], yr, b[1]), fi])
            nr = np.cross(P3[1] - P3[0], P3[2] - P3[0])
            nr = nr / np.linalg.norm(nr) * (1 if nr[1] > 0 else -1)
            L = np.linalg.norm(P3[2] - (P3[0] + P3[1]) / 2)
            g.add('RoofCopper', P3, np.repeat(nr[None], 3, 0), [(u, 0), (u + du, 0), (u + du / 2, L)], [(0, 1, 2)], **K)
        for sx in (1, -1):
            a, b = (sx * (P[0][0] + .55), yr, P[0][1]), (sx * (P[0][0] + .55), yr, 12.1)
            g.dach('RoofCopper', [a, b, (0, 28.55, 12.1), fi], **K)
        g.kol([(P[0][0], 12)] + [(x, z) for x, z in P[::6]] + [(-P[0][0], 12)], ATT - 1, yt)

    # ----- Bühnenhaus
    def buehne(self):
        g = self.g
        X, Z0, Z1 = 15.95, 12.0, 40.2
        yb, yt, yf = 17.0, 33.15, 38.63                     # Traufe und First nach dem Oberflächenmodell
        wv, wh = Wand([(X, Z0), (-X, Z0)]), Wand([(-X, Z1), (X, Z1)])
        wr, wl = Wand([(X, Z1), (X, Z0)]), Wand([(-X, Z0), (-X, Z1)])
        for w, front in ((wh, 1), (wr, 0), (wv, 1), (wl, 0)):
            n = 7
            L = w.L
            br, ab = (2.35, 3.55) if front else (1.75, 3.3)
            ops = []
            for i in range(n):
                s = L / 2 + (i - 3) * ab
                o = Op(s, br, 28.9, 31.25)
                g.age = .22
                g.fenster(w, o, .5, frame=[(.0, .0), (.0, -.02)], glas='Wood', holz=None)
                for k in range(1, 13):
                    y = o.y0 + (o.y1 - o.y0) * k / 13
                    g.sweep('Wood', [(o.a, -.48), (o.b, -.48)], [(0, y - .02), (.11, y - .07), (0, y + .05)], w=w, age=0, ash=0)
                g.box(w, s - .05, s + .05, o.y0, o.y1, -.48, -.34, 'Wood', faces='flr', age=0)
                ops.append(o)
                if i < n - 1:
                    g.age, g.ash = .2, 1.0
                    g.box(w, s + ab / 2 - .42, s + ab / 2 + .42, 28.9, 31.25, 0, .12, faces='flr')
            g.age, g.ash = .14, 1.0
            g.panel(w, 0, L, yb, 28.55, [])
            g.panel(w, 0, L, 28.55, 31.85, ops)
            g.rect(w, 0, L, 31.85, yt)
            for s in (1.1, L - 1.1):
                g.age = .22
                rustika(g, w, s, 2.2, yb, yt - 1.3, .30, .045)
        ring = [wh, wr, wv, wl]
        kr = lambda b, p: sum((kropf(w, [(1.05, b, p), (w.L - 1.05, b, p)]) for w in ring), [])
        g.age, g.ash = .35, 0.0
        g.sweep('Stone', kr(2.26, .28), [(0, 28.35), (.06, 28.41), (.14, 28.53), (.14, 28.71), (-.1, 28.77)], closed=True)
        g.sweep('Stone', kr(2.26, .28), [(0, 31.4), (.05, 31.45), (.05, 31.7), (.12, 31.77), (.12, 31.91), (-.05, 31.95)], closed=True)
        ge = [(0, yt - 1.05), (.06, yt - 1.05), (.06, yt - .85), (.12, yt - .8), (.12, yt - .68), (.03, yt - .66), (.03, yt - .42), (.2, yt - .34), (.7, yt - .28), (.7, yt - .1), (.86, yt + .06), (.86, yt + .12), (-.3, yt + .16)]
        g.age = .5
        g.sweep('Stone', kr(2.26, .28), ge, closed=True)
        # Giebel vorn und hinten
        m = (yf - yt) / (X + .6)
        for w in (wv, wh):
            L = w.L
            s = np.array([.0, L / 2, L])
            g.age, g.ash = .10, 1.0
            g.between(w, s, np.full(3, yt + .1), np.array([yt + .6, yf - .1, yt + .6]), .04)
            g.age = .5
            g.sweep('Stone', [(-.9, yt + .02), (L / 2, yf), (L + .9, yt + .02)], [(.05, -.5), (.42, -.5), (.42, .92), (.30, .98), (.22, .84), (.08, .74), (.06, .36), (-.12, .28), (-.2, .10), (-.42, .08), (-.42, .02)], w=w, plane='v', ash=0, caps=True)
        # Dach
        for sx in (1, -1):
            g.dach('RoofCopper', [(sx * (X + .8), yt + .18, Z0 - .6), (sx * (X + .8), yt + .18, Z1 + .6), (0, yf + .34, Z1 + .6), (0, yf + .34, Z0 - .6)], age=.35, ash=0)
            # Unterseite des Dachüberstands
            g.poly('Stone', [(sx * (X + .8), yt + .10, Z0 - .6), (sx * (X + .8), yt + .10, Z1 + .6), (0, yf + .26, Z1 + .6), (0, yf + .26, Z0 - .6)], n=(sx * (yf - yt), -(X + .8), 0), age=.5, ash=0)
            g.poly('RoofCopper', [(sx * (X + .8), y, z) for y, z in ((yt + .06, Z0 - .6), (yt + .06, Z1 + .6), (yt + .19, Z1 + .6), (yt + .19, Z0 - .6))], n=(sx, 0, 0), age=.4, ash=0)
        # Akroterien: Lyra auf den Giebeln, Greifen an den Ecken
        for z, ry in ((Z0 - .1, 0), (Z1 + .1, math.pi)):
            g.age = .6
            w = Wand([(1, z), (-1, z)]) if ry == 0 else Wand([(-1, z), (1, z)])
            g.box(w, .1, 1.9, yf - .1, yf + .95, -.8, .5, ash=0)
            g.rect(Wand([w.xz(w.L), w.xz(0)]), .1, 1.9, yf - .1, yf + .95, .8, ash=0)
            self.lyra(w, 1.0, yf + .95)
            for sx in (1, -1):
                q = Wand([(sx * (X - .55) + 1, z), (sx * (X - .55) - 1, z)]) if ry == 0 else Wand([(sx * (X - .55) - 1, z), (sx * (X - .55) + 1, z)])
                g.age = .6
                g.box(q, .1, 1.9, yt + .1, yt + 1.45, -.9, .5, ash=0)
                g.rect(Wand([q.xz(q.L), q.xz(0)]), .1, 1.9, yt + .1, yt + 1.45, .9, ash=0)
                g.fig('greif', sx * (X - .55), yt + 1.45, z + (.2 if ry == 0 else -.2), -sx * math.pi / 2, 1.9, 'Bronze')
        g.kol([(X, Z1), (X, Z0), (-X, Z0), (-X, Z1)], ATT - 1, yt)

    def lyra(self, w, s, y):
        g = self.g
        K = dict(ash=0, age=.35)
        r = Wand([w.xz(w.L), w.xz(0)])                     # Gegenseite, die Lyra steht frei
        g.box(w, s - .55, s + .55, y, y + .22, -.3, .3, 'Bronze', **K)
        g.rect(r, w.L - s - .55, w.L - s + .55, y, y + .22, .3, 'Bronze', **K)
        g.rect(r, w.L - s - .62, w.L - s + .62, y + 2.02, y + 2.14, .07, 'Bronze', **K)
        g.scheibe(r, w.L - s, y + 2.5, [(.2, -.05), (.18, .1), (0, .16)], 10, 'Bronze', **K)
        for sg in (-1, 1):
            t = np.linspace(0, 1, 12)
            pts = [(s + sg * (.30 + .42 * math.sin(q * math.pi * .95) + .16 * q * q - .10 * math.sin(q * 6)), y + .25 + 2.1 * q) for q in t]
            V = w.map(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), np.zeros(12))
            g.tube('Bronze', V, list(.13 - .06 * t), 7, **K)
            for u, t in ((w, s), (r, w.L - s)):
                g.scheibe(u, t + sg * .60, y + 2.42, [(.17, -.08), (.17, .08), (.08, .10), (0, .12)], 9, 'Bronze', **K)
        g.box(w, s - .62, s + .62, y + 2.02, y + 2.14, -.07, .07, 'Bronze', **K)
        for q in (-.18, -.06, .06, .18):
            V = w.map(np.array([s + q, s + q]), np.array([y + .4, y + 2.05]), np.zeros(2))
            g.tube('Bronze', V, .018, 4, **K)
        for i in range(9):
            a = math.radians(20 + 140 * i / 8)
            V = w.map(np.array([s, s + .62 * math.cos(a)]), np.array([y + 2.45, y + 2.45 + .85 * math.sin(a)]), np.zeros(2))
            g.tube('Bronze', V, [.05, .015], 5, **K)
        g.scheibe(w, s, y + 2.5, [(.2, -.05), (.18, .1), (0, .16)], 10, 'Bronze', **K)

    # ----- Unterfahrten
    def unterfahrt(self, sx):
        g = self.g
        a, b, z0, z1 = 35.2, 41.9, 12.4, -13.2
        P = [(a, z0), (b, z0), (b, z1), (a, z1)]
        if sx < 0:
            P = [(-x, z) for x, z in P[::-1]]
        st = []
        for i in range(3):
            w = Wand([P[i], P[i + 1]])
            lang = w.L > 10
            ach = [w.L / 2 + (k - 1) * 7.6 for k in range(3)] if lang else [w.L / 2]
            br = 3.3 if lang else 3.1
            ops = [Op(s, br, .02, 4.85, 'arch', n=18) for s in ach]
            for o in ops:
                g.age = .5
                g.fenster(w, o, 1.0, glas=None)
                keilsteine(g, w, o, .72, .16, 13)
            ve = []
            g.age, g.ash = .58, 1.0
            g.panel(w, 0, w.L, -.6, G0 + .1, ops, mat='Bossen')
            wi = Wand([w.xz(w.L, -1.0), w.xz(0, -1.0)])
            g.age = .4
            g.panel(wi, 0, wi.L, -.6, G0, [Op(wi.L - o.c, o.w, o.y0, o.y1, 'arch', n=18) for o in ops])
            pi = ([(ach[0] + ach[1]) / 2, (ach[1] + ach[2]) / 2] if lang else [])
            for s in pi:
                ve.append(self.eg_pilaster(w, s, .62, .66))
            for s in (.75, w.L - .75):
                g.age = .6
                rustika(g, w, s, 1.3, 1.38, G0, .28)
                ve.append((s, 1.34, .28))
            st.append((w, ve))
        ka, kb = [], []
        for w, ve in st:
            ka += kropf(w, ve)
            kb += kropf(w, [(s, d + .2, p + .1) for s, d, p in ve])
        g.age, g.ash = .56, 0.0
        g.sweep('Stone', ka, [(-.35, G0), (.0, G0), (.05, G0), (.05, G0 + .16), (.09, G0 + .18), (.09, G0 + .36), (.16, G0 + .42), (.02, G0 + .44), (.02, G0 + .92), (.10, G0 + .98), (.16, G0 + 1.06), (.52, G0 + 1.10), (.52, G0 + 1.28),
                              (.58, G0 + 1.32), (.66, G0 + 1.44), (.66, G0 + 1.50), (.55, G1), (-1.1, G1 + .03)])
        # Sockel nur vor den Pfeilern (Durchfahrten bleiben offen)
        for w, ve in st:
            lang = w.L > 10
            fr = [w.L / 2 + (k - 1) * 7.6 for k in range(3)] if lang else [w.L / 2]
            h = 1.65 if lang else 1.55
            x = 0.0
            for s in fr + [None]:
                e = w.L if s is None else s - h
                if e - x > .1:
                    p = kropf(w, [(q, d + .2, r + .1) for q, d, r in ve if x < q < e], x, e)
                    A, B = w.xz(x, -.2), w.xz(e, -.2)
                    g.sweep('Stone', [A] + p + [B], [(.06, -1.0), (.06, 1.18), (.12, 1.24), (.12, 1.34), (-.15, 1.40)], ash=0)
                x = w.L if s is None else s + h
        ex = [(sx * a, z0), (sx * b, z0), (sx * b, z1), (sx * a, z1)]
        g.poly('Stone', [(x, G1 + .02, z) for x, z in ex], n=(0, 1, 0), age=.75, ash=0)
        g.poly('Plaster', [(x, G0 - .1, z) for x, z in ex], n=(0, -1, 0), age=.3, ash=0)
        g.poly('Stone', [(x, .03, z) for x, z in ex], n=(0, 1, 0), age=.5, ash=1)
        g.age = .66
        for w, ve in st:
            lang = w.L > 10
            n = 5 if lang else 1
            for i in range(n):
                u0, u1 = w.L * i / n, w.L * (i + 1) / n
                g.balustrade(w, u0 + .35, u1 - .35, G1 + .02, 1.05, .34, d=-.05, step=.36, r=.10)
            for i in range(n + 1):
                g.pfosten(w, min(w.L - .3, max(.3, w.L * i / n)), .62, G1 + .02, 1.08, .5, d=-.05)
        g.kol(ex, 5.2, G1)
        for i in range(3):
            w = st[i][0]
            fr = [w.L / 2 + (k - 1) * 7.6 for k in range(3)] if w.L > 10 else [w.L / 2]
            x = 0.0
            for s in fr + [w.L + 1.6]:
                e = min(w.L, s - 1.6)
                g.kol([w.xz(x, -1), w.xz(e, -1), w.xz(e, .3), w.xz(x, .3)], -2, 5.2)
                x = s + 1.6

    # ----- Dächer über Foyer und Flügeln
    def daecher(self):
        g = self.g
        # Neigung nach dem Oberflächenmodell: von 19,05 m am Bühnenhaus auf 16,6 m hinter der Brüstung, vorn flacher
        y = lambda x: 19.05 - .1304 * (x - 15.8)
        lo = y(34.4)
        n = 28
        A = [((R - .9) * math.cos(t), ZC + (R - .9) * math.sin(t)) for t in np.radians(np.linspace(-39.6, -140.4, n + 1))]
        B = [((RD - .2) * math.cos(t), ZD + (RD - .2) * math.sin(t)) for t in np.radians(np.linspace(-35, -145, n + 1))]
        hb = [17.9 + (y(B[0][0]) - 17.9) * min(1, abs(q[0]) / B[0][0]) for q in B]
        K = dict(age=.45, ash=0)
        for i in range(n):
            g.dach('RoofBrown', [(A[i][0], lo, A[i][1]), (A[i + 1][0], lo, A[i + 1][1]), (B[i + 1][0], hb[i + 1], B[i + 1][1]), (B[i][0], hb[i], B[i][1])], **K)
        for sx in (1, -1):
            q = lambda *p: g.dach(p[0], [(sx * x, h, z) for x, h, z in p[1:]], **K)
            a, b = (abs(A[0][0]), lo, A[0][1]), (abs(B[0][0]), hb[0], B[0][1])
            q('RoofBrown', b, a, (31.6, lo, -15.2))
            q('RoofBrown', b, (31.6, lo, -15.2), (34.4, lo, -12.4))
            q('RoofBrown', b, (34.4, lo, -12.4), (34.4, lo, 11.6), (b[0], hb[0], 11.6))
            u = y(31.9)
            q('RoofCopper', (b[0], hb[0], 11.6), (34.4, lo, 11.6), (31.9, u, 13.0))
            q('RoofCopper', (15.8, 19.05, 11.6), (b[0], hb[0], 11.6), (31.9, u, 13.0), (31.9, u, 38.0), (15.8, 19.05, 38.0))
            q('RoofCopper', (15.8, 19.05, 38.0), (31.9, u, 38.0), (31.9, u, 47.2))
            q('RoofCopper', (15.8, 19.05, 38.0), (31.9, u, 47.2), (15.6, u, 47.2))

    def anbau(self):
        """Hinterbühne: überhöhter Block hinter dem Bühnenhaus"""
        g = self.g
        X, Z0, Z1 = 15.7, 40.0, 56.3
        y0, y1 = K1, 22.45
        R4 = [Wand([(-X, Z1), (X, Z1)]), Wand([(X, Z1), (X, Z0)]), Wand([(-X, Z0), (-X, Z1)])]
        pf = []
        for w in (R4[2], R4[0], R4[1]):
            n = max(1, int(round(w.L / 4.45)))
            ops, vo = [], []
            for i in range(n):
                s = (i + .5) * w.L / n
                o = Op(s, 1.5, 18.2, 20.9)
                g.age = .3
                g.fenster(w, o, .4, frame=FASCHE, cols=2, rows=4, bar=.05, holz='FrameWhite')
                ops.append(o)
            for i in range(n + 1):
                s = min(w.L - .45, max(.45, i * w.L / n))
                g.age, g.ash = .3, 1.0
                g.box(w, s - .35, s + .35, y0, y1, 0, .2, faces='flr')
                vo.append((s, .74, .2))
            g.age, g.ash = .28, 1.0
            g.panel(w, 0, w.L, y0, y1 + .1, ops)
            pf += kropf(w, vo)
        g.age = .5
        g.sweep('Stone', pf, profil_gebaelk(21.45, y1 + .2, .7), ash=0)
        # nach hinten und zu den Seiten geneigt
        ob, un = 24.1, y1 + .2
        g.dach('RoofCopper', [(-11, ob, Z0), (11, ob, Z0), (X, un, Z1), (-X, un, Z1)], age=.4, ash=0)
        for sx in (1, -1):
            g.dach('RoofCopper', [(sx * 11, ob, Z0), (sx * X, un, Z0), (sx * X, un, Z1)], age=.4, ash=0)
        g.kol([(X, Z1), (X, Z0), (-X, Z0), (-X, Z1)], ATT - 1, y1)

    # ----- alles zusammen
    def bau(self):
        g = self.g

        def stueck(pts, fn):
            """rechte Hälfte und Spiegelbild; fn(w, f) baut ein Wandstück, f rechnet Lauflängen um"""
            w, m = Wand(pts), Wand(spiegel(pts))
            return fn(w, lambda s: s), fn(m, lambda s: m.L - s)

        def fluegel(n, art='recht', fig=0):
            """Wand mit n Achsen: Bossengeschoss mit Bogenfenstern, darüber Bogenfenster zwischen Pilastern und Mezzanin"""
            def fn(w, f):
                eg, og, ve, vo = [], [], [], []
                for i in range(n):
                    s = (i + .5) * w.L / n
                    eg.append(self.eg_fenster(w, s))
                    o = Op(s, 1.45, 10.1, 11.95, 'arch')
                    g.age = .3
                    g.fenster(w, o, .5, frame=FASCHE, cols=2, rows=4, bar=.05, holz='FrameWhite')
                    og.append(o)
                    # Mezzanin im Sgraffitoband
                    g.box(w, s - 1.35, s + 1.35, 13.0, 14.75, 0, .04, 'Sgraffito', age=0, ash=0)
                    g.box(w, s - .45, s + .45, 13.3, 14.4, .02, .05, 'Glass', age=0)
                    g.sweep('Stone', [(s - .45, 13.3), (s - .45, 14.4), (s + .45, 14.4), (s + .45, 13.3)], [(.14, 0), (.14, .13), (0, .10), (0, .02)], w=w, plane='v', closed=True, ash=0)
                    g.box(w, s - .02, s + .02, 13.3, 14.4, .05, .08, 'FrameWhite', faces='flr', age=0)
                for i in range(n + 1):
                    s = min(w.L - .5, max(.5, i * w.L / n))
                    g.age = .58
                    rustika(g, w, s, .8, 1.38, G0, .22)
                    ve.append((s, .84, .22))
                    g.age = .4
                    g.sweep('Stone', [(s - .42, 0), (s - .42, .30), (s + .42, .30), (s + .42, 0)], [(.04, G1), (.04, G1 + .16), (0, G1 + .22), (0, S0 - .8), (.04, S0 - .7), (-.1, S0 - .66)], w=w, ash=0)
                    g.age, g.ash = .36, 1.0
                    g.pilaster(w, s, .62, .20, S0 - .7, S1, hb=.3, hc=.66)
                    vo.append((s, .7, .20))
                self.waende(w, eg, og)
                return w, ve, vo, 'bal', fig
            return fn

        def kurz(w, f):
            """kurze Rücksprünge"""
            self.waende(w, [], [])
            return w, [], [], 'bal', 0

        def seite(w, f):
            """Seitenrisalit über der Unterfahrt: drei Bogenfenster, gekuppelte Säulen mit Figuren"""
            eg, og, ve, vo = [], [], [], []
            for k in range(3):
                s = w.L / 2 + (k - 1) * 6.5
                eg.append(self.eg_portal(w, s, 2.15))
                og.append(self.og_fenster(w, s, 2.3))
                g.age = .5
                g.balustrade(w, s - 1.1, s + 1.1, G1 + .02, 1.02, .28, d=.12, step=.34)
            for k in range(4):
                s = w.L / 2 + (k - 1.5) * 6.5
                vo.append(self.doppelsaeule(w, s, .62, .36, .66))
            for s in (.62, w.L - .62):
                g.age = .5
                rustika(g, w, s, 1.2, G1 + .2, K0 - .1, .22)
                vo.append((s, 1.24, .22))
            self.waende(w, eg, og)
            return w, ve, vo, 'bal', 2

        def stirn(w, f):
            """Flügelstirn neben der Bogenfront: Nischen mit Figuren zwischen Pilastern, Bossenecken"""
            eg = [self.eg_nische(w, w.L / 2, self.dichter())]
            og = [self.og_nische(w, w.L / 2)]
            ve, vo = [], []
            for s, b in ((f(.85), 1.55), (f(w.L - .72), 1.25)):
                g.age = .6
                rustika(g, w, s, b, 1.38, G0, .30)
                ve.append((s, b + .04, .30))
                g.age = .5
                rustika(g, w, s, b - .1, G1 + .2, K0 - .1, .26)
                vo.append((s, b - .06, .26))
            for s in (w.L / 2 - 1.95, w.L / 2 + 1.95):
                ve.append(self.eg_pilaster(w, s, .40, .5))
                g.age, g.ash = .4, 1.0
                for sg in (-1, 1):
                    g.pilaster(w, s + sg * .38, .46, .16, S0 - .3, S1, hb=.28, hc=.6)
                vo.append((s, 1.3, .16))
            self.feston(w, w.L / 2 - 1.1, w.L / 2 + 1.1)
            self.waende(w, eg, og)
            return w, ve, vo, 'bal', 0

        re, li = [], []
        for pts, fn in (([(15.7, 56.3), (15.7, 47.6)], fluegel(2)), ([(15.7, 47.6), (32.4, 47.6)], fluegel(4)), ([(32.4, 47.6), (32.4, 12.4)], fluegel(8)),
                        ([(32.4, 12.4), (35.2, 12.4)], kurz), ([(35.2, 12.4), (35.2, -13.2)], seite), ([(35.2, -13.2), (32.4, -13.2)], kurz),
                        ([(32.4, -13.2), (32.4, -16.0)], kurz), ([(32.4, -16.0), (23.6, -16.0)], stirn)):
            a, b = stueck(pts, fn)
            re.append(a); li.append(b)
        hinten = fluegel(7)(Wand([(-15.7, 56.3), (15.7, 56.3)]), None)
        # Bogenfront
        w = Wand(bogen(0, ZC, R, -39.6, -140.4, 72), True, .5)
        m = w.L / 2
        bs = lambda t: m - R * math.radians(t)
        eg, og, ve, vo = [], [], [], []
        for t in BAY:
            for sg in (1, -1):
                s = bs(sg * t)
                eg.append(self.eg_portal(w, s))
                og.append(self.og_fenster(w, s))
                g.age = .45
                g.balustrade(w, s - 1.12, s + 1.12, G1 + .02, 1.02, .28, d=.16, step=.33)
        for i in range(5):
            t = BAY[0] - 4.1 + 8.2 * (i + 1)
            for sg in (1, -1):
                s = bs(sg * min(t, 48.6))
                ve.append(self.eg_pilaster(w, s))
                vo.append(self.doppelsaeule(w, s, kap=False))         # Kapitelle: semper_exedra.py
        # hinter der Exedra ist die Wand offen, Gebälk und Balustrade weichen zurück, sonst ragten sie in deren Nische
        self.waende(w, eg, og, luecke=(m - 3.2, m + 3.2))
        front = (w, ve, vo + [(m, 10.0, -2.0)], 'bal', 0)
        self.umlauf([hinten] + re + [front] + li[::-1])
        for sx in (1, -1):
            self.unterfahrt(sx)
            # Eckfiguren auf den Flügelstirnen
            for dx in (0, 1.0):
                g.fig(HEILIGE[int(dx * 2) + (sx > 0)], sx * (31.75 - dx), ATT, -15.7 + dx * .1, sx * -.3 + dx * .4, 2.4)
        # Freitreppe vor den Portalen
        g.age, g.ash = .5, 0.0
        for i in range(4):
            d, y = 2.9 - .42 * i, .14 * (i + 1)
            for u0, u1 in ((bs(48.0), bs(10.2)), (bs(-10.2), bs(-48.0))):
                p = [w.xz(u0, 0)] + w.teil(u0, u1, d) + [w.xz(u1, 0)]
                g.sweep('Stone', p, [(0, y - .14 - (.8 if i == 0 else 0)), (0, y - .02), (-.02, y), (-3.0 if i == 3 else -.6, y)])
        we = Wand([(2.1, -31.1), (-2.1, -31.1)])
        for i in range(4):
            y = .14 * (i + 1)
            g.box(we, .3, we.L - .3, y - .14 - (.8 if i == 0 else 0), y, -.2, 2.9 - .42 * i, faces='flrt')
        self.exedra()
        self.trommel()
        self.buehne()
        self.anbau()
        self.daecher()
        um = []
        for q in [hinten] + re + [front] + li[::-1]:
            um += q[0].teil(0, q[0].L, .25)[::4 if q[0].glatt else 1] + [q[0].xz(q[0].L, .25)]
        g.kol(_clean(um, True), -2.0, ATT)
        g.kol([(5.6, -26), (5.6, -32.35), (-5.6, -32.35), (-5.6, -26)], G0, G1)
        g.kol([(5.4, -26), (5.4, -30.9), (-5.4, -30.9), (-5.4, -26)], G1, 21.0)
        for sx in (1, -1):
            g.kol([(sx * 5.7, -26), (sx * 5.7, -32.0), (sx * 4.6, -32.0), (sx * 4.6, -33.9), (sx * 2.1, -33.9), (sx * 2.1, -26)], -2, G0)
        return g


def strahler():
    um = [(15.7, 56.3), (32.4, 47.6), (42, 12.4), (42, -13.2), (32.4, -16), (22, -19.5), (12, -25.5), (5.5, -33), (-5.5, -33), (-12, -25.5), (-22, -19.5), (-32.4, -16), (-42, -13.2), (-42, 12.4), (-32.4, 47.6), (-15.7, 56.3)]
    L = strahlerring(um, 13.0, 10.0, .5, 9000.0, 3.2)
    # Dachstrahler für Zuschauerhaus und Bühnenhaus: schwach, nachts bleiben die oberen Geschosse deutlich dunkler als die Bogenfront
    for t in range(-52, 53, 13):
        a = math.radians(-90 + t)
        L.append(((27.2 * math.cos(a), 17.9, ZD + 27.2 * math.sin(a)), 380.0))
    for z in (-6, 2, 10):
        L += [((sx * 25.0, 18.6, z), 380.0) for sx in (1, -1)]
    for z in (16, 23, 30, 37):
        L += [((sx * 23.0, 18.6, z), 750.0) for sx in (1, -1)]
    for x in (-11, 0, 11):
        L.append(((x, 27.6 - abs(x) * .18, 5.5), 380.0))
    # Nische der Exedra und Quadriga
    L += [((0, 9.8, -32.6), 170.0), ((0, 2.2, -29.5), 120.0)]
    # Die Quadriga ist einzeln angestrahlt: zwei Scheinwerfer von vorn, zwei schwächere von den Seiten. Bronze ist dunkel, deshalb kräftig
    L += [((sx * 2.6, 24.6, -33.2), 900.0) for sx in (1, -1)] + [((sx * 4.2, 23.6, -27.4), 420.0) for sx in (1, -1)]
    for sx in (1, -1):
        for z in (-8, 0, 8):
            L.append(((sx * 38.5, 9.8, z), 420.0))
            L.append(((sx * 38.5, 4.5, z), 60.0))
    return L


def bau():
    return Bau().bau()
