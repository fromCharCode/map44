"""Katholische Hofkirche (Kathedrale Ss. Trinitatis), Gaetano Chiaveri 1739 bis 1755.

Grundriss, Querschnitt und Turmaufriss nach den gemeinfreien Aufmaßen (Stoeckhardt, abgedruckt in "Die Bauten von Dresden" 1878 und
Gurlitt 1903), Lage und Drehung nach dem LoD2-Modell. Front (Turm) zeigt nach -z, y = 0 ist das Pflaster am Schloßplatz.
"""
import math
import numpy as np
from lmlib import *
from lmlib import _clean

INFO = {"file": "hofkirche.glb", "x": 503.80, "z": -332.60, "yaw": -65.3,
        "notes": "Hofkirche nach Aufmaß Stoeckhardt: Basilika mit durchbrochenem Turm (86 m), Heiligenfiguren auf den Balustraden. Front -z."}

# Höhen
SOCKEL, PIL1, GES0, GES1, ATT = 2.1, 14.15, 14.15, 17.1, 19.85      # Kapitelle nach dem Fotostandpunkt am Theaterplatz
NAVE0, NPIL0, NPIL1, NGES1, NATT = 24.0, 26.0, 34.7, 37.0, 39.4
VP = .34                       # Vorsprung der Pilaster

FASCHE = [(.30, 0), (.30, .10), (.20, .13), (.17, .09), (.03, .09), (0, .05)]
HEILIGE = ['heil_a', 'heil_b', 'heil_c', 'heil_d', 'heil_e', 'heil_f', 'heil_g', 'heil_h']


class Bau:
    def __init__(self):
        self.g = Geo()
        self.g.vorhang = False
        self.r = np.random.default_rng(1751)
        self.k = 0

    def heiliger(self, w, s, d, y, h=3.45, name=None):
        x, z = w.xz(s, d)
        nm = name or HEILIGE[(self.k * 5 + self.k // 8) % 8]
        self.k += 1
        self.g.fig(nm, x, y, z, w.yaw(s) + self.r.uniform(-.25, .25), h * self.r.uniform(.96, 1.03))

    # ----- Fensterarten im Untergeschoss
    def bogenfenster(self, w, s, br=2.0, blind=False):
        g = self.g
        o = Op(s, br, 3.9, 7.1, 'arch')
        g.age = .30
        g.fenster(w, o, .55, frame=FASCHE, cols=4, rows=7, bar=.045, glas='Glass')
        self.fensterschmuck(w, s, br, 3.9, 8.1)
        return o

    def fensterschmuck(self, w, s, br, y0, yt):
        g = self.g
        g.age = .55
        haube(g, w, s, yt + .55, br + 1.5, 'seg', .50, .30, .46)
        for sg in (-1, 1):
            konsole(g, w, s + sg * (br / 2 + .52), yt - .35, yt + .60, .30, .34)
            g.box(w, s + sg * (br / 2 + .52) - .15, s + sg * (br / 2 + .52) + .15, y0 + .1, yt - .35, 0, .10, faces='flr')
        # Kartusche im Bogenfeld
        g.scheibe(w, s, yt + .42, [(.34, .02), (.32, .16), (.22, .17), (.16, .12), (0, .24)], 12, sq=(1.25, .9))
        # Sohlbank mit Brüstungsfeld
        g.sweep('Stone', [(s - br / 2 - .45, 0), (s - br / 2 - .45, .20), (s + br / 2 + .45, .20), (s + br / 2 + .45, 0)],
                [(-.02, y0 - .30), (.03, y0 - .24), (.10, y0 - .16), (.12, y0 - .04), (.08, y0), (-.25, y0 + .02)], w=w)
        g.box(w, s - br / 2 - .2, s + br / 2 + .2, SOCKEL + .45, y0 - .34, 0, .07, faces='flrtb')

    def okulus(self, w, s, y=11.65, br=1.35, h=1.05, glas='Glass'):
        g = self.g
        o = Op(s, br, y - h / 2, y + h / 2, 'oval')
        g.age = .40
        g.fenster(w, o, .5, frame=[(.30, 0), (.30, .12), (.20, .17), (.10, .10), (0, .08)], cols=3, rows=3, bar=.05, glas=glas)
        g.age = .6
        haube(g, w, s, y + h / 2 + .30, br + 1.1, 'schweif', .32, .20, .34)
        for sg in (-1, 1):
            g.scheibe(w, s + sg * (br / 2 + .42), y + .30, [(.17, 0), (.17, .20), (.10, .16), (.05, .22), (0, .22)], 8)
        g.scheibe(w, s, y - h / 2 - .36, [(.24, 0), (.20, .16), (0, .20)], 8, sq=(1.5, .7))
        return o

    def nische1(self, w, s, br=1.9):
        g = self.g
        o = Op(s, br, 3.9, 7.0, 'arch')
        g.age = .22
        g.nische(w, o, .85, ash=0)
        g.sweep('Stone', o.contour(), [(.26, 0), (.26, .10), (.16, .12), (.12, .08), (0, .06), (0, -.02)], w=w, plane='v', ash=0)
        self.fensterschmuck(w, s, br, 3.9, 7.95)
        self.heiliger(w, s, -.18, 3.9, 3.2, HEILIGE[self.k % 8])
        return o

    def rechteckfenster(self, w, s):
        """Seitenschiffjoch: hohes Rechteckfenster mit Stichbogenverdachung, darüber Mezzaninfenster"""
        g = self.g
        g.age = .28
        o1 = Op(s, 1.55, 4.0, 7.75)
        g.fenster(w, o1, .5, frame=FASCHE, cols=3, rows=7, bar=.045)
        self.fensterschmuck(w, s, 1.55, 4.0, 7.95)
        g.age = .28
        o2 = Op(s, 1.45, 10.05, 12.55)
        g.fenster(w, o2, .45, frame=[(.26, 0), (.26, .10), (.17, .12), (.13, .07), (0, .05)], cols=3, rows=4, bar=.045)
        g.age = .5
        g.sweep('Stone', [(s - 1.1, 0), (s - 1.1, .12), (s + 1.1, .12), (s + 1.1, 0)], [(-.02, 9.62), (.07, 9.70), (.07, 9.8), (-.2, 9.82)], w=w)
        return o1, o2

    # ----- Untergeschoss je Wandstück
    def unten(self, w, pil, bays, saeulen=(), attika='bal', fig=True):
        """pil [(s, Breite)], bays [(s, art)], saeulen [(s, r)]; liefert Verkröpfungen für die umlaufenden Gesimse"""
        g = self.g
        lo, hi = [], []
        for s, art in bays:
            if art == 'bogen':
                lo.append(self.bogenfenster(w, s)); hi.append(self.okulus(w, s))
            elif art == 'bogen_s':
                lo.append(self.bogenfenster(w, s, 1.7)); hi.append(self.okulus(w, s, br=1.15, h=1.0))
            elif art == 'nische':
                lo.append(self.nische1(w, s)); hi.append(self.okulus(w, s, br=1.7, h=1.15))
            elif art == 'recht':
                a, b = self.rechteckfenster(w, s); lo.append(a); hi.append(b)
            elif art == 'treppe':
                g.age = .3
                o = Op(s, 1.3, .0, 2.3, 'arch')
                g.fenster(w, o, .5, d=.14, glas='Wood', holz=None, frame=[(.2, 0), (.2, .08), (0, .06)])
                a, b = self.rechteckfenster(w, s); lo.append(a); hi.append(b)
        ym = 9.45
        g.age, g.ash = .30, 1.0
        g.panel(w, 0, w.L, SOCKEL - .1, ym, lo)
        g.panel(w, 0, w.L, ym, PIL1 + .1, hi)
        vor = []
        for s, wd in pil:
            g.age, g.ash = .52, 1.0
            # Rücklage hinter dem Pilaster (gestufte Wandvorlage)
            g.box(w, s - wd / 2 - .42, s + wd / 2 + .42, SOCKEL, PIL1, 0, .13, faces='flr')
            g.age = .62
            g.pilaster(w, s, wd, VP, SOCKEL, PIL1, hb=.75, hc=1.38)
            vor += [(s, wd + .10, VP)]
        for s, r in saeulen:
            g.age, g.ash = .9, 1.0
            g.column((s, .42), r, SOCKEL, PIL1, w=w, hb=.75, hc=1.38, a0=0, a1=360)
            g.age = .6
            g.box(w, s - r - .3, s + r + .3, SOCKEL, PIL1, 0, .16, faces='flr')
            vor += [(s, 2 * r + .2, .42 + r)]
        return vor

    def umlauf(self, stuecke, ybase=0.0):
        """Sockel, Gebälk und Attika über alle Wandstücke in einem Zug: stuecke = [(Wand, Verkröpfungen, attika, figuren)]"""
        g = self.g
        pth, pso = [], []
        for w, vor, *_ in stuecke:
            pth += kropf(w, vor)
            pso += kropf(w, [(s, b + .25, p + .12) for s, b, p in vor])
        g.age, g.ash = .62, 0.0
        g.sweep('Stone', pth, profil_gebaelk(GES0, GES1, 1.05), closed=True)
        for w, vor, *_ in stuecke:
            g.untersicht(w, vor, GES0 + .01)
            g.untersicht(w, vor, GES1 + .05, oben=True)          # die Attika springt hinter die Freisäulen zurück
        g.age, g.ash = .66, 1.0
        g.sweep('Stone', pso, [(.10, -2.5), (.10, 1.62), ], closed=True)
        g.ash = 0
        g.sweep('Stone', pso, [(.10, 1.62), (.16, 1.68), (.20, 1.86), (.16, 1.98), (.02, 2.08), (-.45, SOCKEL + .02)], closed=True)
        # Attikasockel
        g.age, g.ash = .70, 0.0
        q = []
        for w, vor, *_ in stuecke:
            q += kropf(w, [(s, b, min(p, .4)) for s, b, p in vor], d=-.25)
        g.sweep('Stone', q, [(.06, GES1), (.06, GES1 + .45), (.12, GES1 + .50), (.12, GES1 + .62), (-.7, GES1 + .64)], closed=True)
        y0 = GES1 + .62
        for w, vor, att, fg in stuecke:
            vs = sorted(vor)
            x = 0.0
            for s, b, p in vs + [(w.L + .5, 1.0, 0)]:
                a = min(w.L, s - b / 2)
                g.age = .72
                if a - x > .8:
                    if att == 'bal':
                        n = max(1, int(round((a - x) / 5.0)))
                        for i in range(n):
                            u0, u1 = x + (a - x) * i / n, x + (a - x) * (i + 1) / n
                            if i:
                                g.pfosten(w, u0, .55, y0, ATT - y0, .5, d=-.25)
                            g.balustrade(w, u0 + (.27 if i else 0), u1 - (.27 if i < n - 1 else 0), y0, ATT - y0, .40, d=-.25, step=.44, r=.13)
                    else:
                        g.ash = 1.0
                        g.rect(w, x, a, y0, ATT - .25, -.10)
                        r_ = Wand(w.teil(x, a, -.5)[::-1], w.glatt, w.ds)  # Rückseite, vom Dach und von oben zu sehen
                        g.rect(r_, 0, r_.L, y0, ATT - .25, 0)
                        g.ash = 0.0
                        g.box(w, x + .5, a - .5, y0 + .35, ATT - .6, -.10, -.04, faces='flrtb')
                        g.sweep('Stone', w.teil(x, a, -.10), [(0, ATT - .30), (.08, ATT - .24), (.12, ATT - .12), (.10, ATT), (-.7, ATT + .02)])
                if s < w.L + .3:
                    pd = min(p, .4)
                    g.pfosten(w, s, min(b, 1.7), y0, ATT - y0, .85, d=-.25 + pd * .6)
                    if fg:
                        self.heiliger(w, s, -.25 + pd * .6, ATT)
                x = min(w.L, s + b / 2)

    # ----- Turm
    def turm(self):
        g = self.g
        cz = -40.9
        # 2. Geschoss: Ellipse mit zehn Dreiviertelsäulen, großer Schallarkade nach vorn, Figurennischen
        y0, y1, yg = ATT - .1, 30.2, 32.6
        w = Wand(bogen(0, cz, 7.2, 360, 0, 72, 5.1), glatt=True, ds=.5)
        col = [(3.85, -5.3), (7.3, -1.8), (8.55, .1), (7.36, 1.7), (4.0, 5.2)]
        ss = sorted(s_bei(w, sx * x, cz + z) for x, z in col for sx in (-1, 1))
        g.age, g.ash = .75, 1.0
        pf = kropf(w, [(s, 1.75, 1.25) for s in ss])
        g.sweep('Stone', pf, [(.25, GES1 + .1), (.25, y0 - .35), (.35, y0 - .28), (.35, y0 - .06), (.10, y0), (-1.0, y0 + .02)], closed=True)
        ops = []
        for x, z, br, art in [(0, -5.15, 3.1, 'arkade'), (0, 5.15, 3.1, 'arkade'), (6.1, -3.2, 1.7, 'nische'), (-6.1, -3.2, 1.7, 'nische')]:
            s = s_bei(w, x, cz + z)
            if art == 'arkade':
                o = Op(s, br, y0 + 1.1, 26.4, 'arch')
                g.age = .45
                g.fenster(w, o, 1.1, frame=[(.42, 0), (.42, .16), (.30, .20), (.24, .10), (.04, .10), (0, .05)], glas=None)
                g.box(w, s - 2.3, s - 1.6, 26.0, 26.4, 0, .28, faces='flrtb', ash=0)
                g.box(w, s + 1.6, s + 2.3, 26.0, 26.4, 0, .28, faces='flrtb', ash=0)
                g.box(w, s - br / 2, s + br / 2, y0 + 1.1, y0 + 1.25, -.3, .2, faces='ftb', ash=0)
                g.balustrade(w, s - br / 2, s + br / 2, y0 + 1.2, 1.0, .3, d=-.5, step=.34)
                # Glocke und Stuhl hinter der Arkade
                bx, bz = w.xz(s, -2.6)
                g.age = 1.0
                g.lathe('Bronze', (bx, bz), [(1.0, 23.2), (.96, 23.35), (.72, 23.9), (.58, 24.5), (.50, 24.9), (.28, 25.15), (0, 25.2)], 18, age=0)
                g.box(w, s - 1.9, s + 1.9, 25.2, 25.5, -2.8, -2.4, 'Wood')
            else:
                o = Op(s, br, 21.9, 25.1, 'arch')
                g.age = .35
                g.nische(w, o, .75, ash=0)
                g.sweep('Stone', o.contour(), [(.24, 0), (.24, .10), (.1, .10), (0, .05), (0, -.02)], w=w, plane='v', ash=0)
                g.age = .6
                haube(g, w, s, 26.35, 2.7, 'seg', .35, .24, .34)
                g.box(w, s - 1.05, s + 1.05, 21.3, 21.9, 0, .22, faces='flrtb', ash=0)
                self.heiliger(w, s, -.12, 21.9, 3.1)
            ops.append(o)
        g.age, g.ash = .42, 1.0
        g.panel(w, 0, w.L, y0, y1 + .1, ops)
        for s in ss:
            g.age, g.ash = .92, 1.0
            g.column((s, .72), .56, y0, y1, w=w, hb=.6, hc=1.35)
            g.age = .6
            g.box(w, s - .82, s + .82, y0, y1, 0, .14, faces='flr')
        g.age, g.ash = .78, 0.0
        g.sweep('Stone', kropf(w, [(s, 1.3, 1.28) for s in ss]), profil_gebaelk(y1, yg, .85), closed=True)
        g.untersicht(w, [(s, 1.3, 1.28) for s in ss], y1 + .01)
        # Deckplatte bis unter das zurückgesetzte Postament der 3. Zone
        g.untersicht(w, [(s, 1.3, 1.28) for s in ss], yg + .05, oben=True)
        g.poly('Stone', [(x, yg + .045, z) for x, z in w.teil(0, w.L, .1)[:-1]], n=(0, 1, 0), age=.9, ash=0)
        # dunkler Kern, man sieht ihn durch die offenen Bögen
        g.sweep('Stone', [(x * .72, cz + (z - cz) * .72) for x, z in bogen(0, cz, 7.2, 360, 0, 40, 5.1)], [(0, y0), (0, y1)], closed=True, age=1, ash=0)
        # 3. Zone: Postament mit Voluten und Balustrade
        y2 = 36.0
        w3 = Wand(bogen(0, cz, 5.75, 360, 0, 64, 3.75), glatt=True, ds=.5)
        c3 = [(3.4, 4.3), (6.45, 1.5)]
        s3 = sorted(s_bei(w3, sx * x, cz + sz * z) for x, z in c3 for sx in (-1, 1) for sz in (-1, 1))
        g.age, g.ash = .85, 1.0
        g.sweep('Stone', kropf(w3, [(s, 1.5, 1.5) for s in s3]), [(.55, yg), (.45, yg + .4), (.15, yg + .6), (.12, y2 - .55), (.24, y2 - .42), (.24, y2 - .10), (.0, y2), (-4, y2 + .02)], closed=True)
        for i, s in enumerate(ss):
            # liegende Voluten mit Sitzfiguren auf den Säulenachsen
            x, z = w.xz(s, .35)
            if i % 2 == 0:
                g.fig('sitz_l' if i % 4 else 'sitz_r', x, yg + .75, z, w.yaw(s), 2.6)
            g.age = .9
            g.box(w, s - .55, s + .55, yg, yg + .8, -.9, .75, ash=0)
            wq, zq = w.xz(s, .5)
        for sz in (0, w3.L / 2):
            for m in (0, 1):
                pass
        for (x, z) in ((0, -1), (0, 1)):
            s = s_bei(w3, x, cz + z * 3.75)
            g.balustrade(w3, s - 1.6, s + 1.6, y2 - .05, 1.15, .3, d=.05, step=.36)
        # 3. Geschoss, durchbrochen: Pfeiler hinter Freisäulen
        y3, y3g = 44.8, 48.2
        self.freigeschoss(w3, s3, cz, y2, y3, y3g, .47, .98, 2.9, .80, .95)
        # Attika mit Figuren und Inschriftsockel
        y4 = 50.5
        w4 = Wand(bogen(0, cz, 5.2, 360, 0, 56, 3.4), glatt=True, ds=.5)
        g.age, g.ash = .9, 1.0
        g.sweep('Stone', kropf(w4, [(s_bei(w4, *w3.xz(s)), 1.35, 1.35) for s in s3]), [(.25, y3g), (.10, y3g + .4), (.10, y4 - .4), (.2, y4 - .3), (.2, y4 - .05), (-3.5, y4)], closed=True)
        for s in s3:
            x, z = w3.xz(s, .75)
            nm = HEILIGE[self.k % 8]; self.k += 1
            g.fig(nm, x, y4 - .05, z, w3.yaw(s), 2.35)
        y5 = 54.6
        # Weite nach dem Oberflächenmodell (9,2 x 7,3 m über den Säulen) und nach Fotos: vier Pfeilergruppen, dazwischen der offene Blick in den Himmel
        w5 = Wand(bogen(0, cz, 3.75, 360, 0, 56, 2.75), glatt=True, ds=.4)
        c5 = [(2.3, 3.1), (4.05, 1.5)]
        s5 = sorted(s_bei(w5, sx * x, cz + sz * z) for x, z in c5 for sx in (-1, 1) for sz in (-1, 1))
        g.sweep('Stone', kropf(w5, [(s, .95, 1.08) for s in s5]), [(.55, y4 - .1), (.45, y4 + .5), (.25, y4 + 1.1), (.14, y4 + 1.4), (.12, y5 - .5), (.26, y5 - .4), (.26, y5 - .1), (0, y5), (-2, y5 + .02)], closed=True)
        # 4. Geschoss
        y6, y7 = 61.4, 63.4
        self.freigeschoss(w5, s5, cz, y5, y6, y7, .32, .72, 2.7, .50, .60)
        # Deckplatte über dem Gebälk
        g.poly('Stone', [(x, y7 + .02, z) for x, z in w5.teil(0, w5.L, .5)[:-1]], n=(0, 1, 0), age=.95, ash=0)
        # geschweifte Steinhaube mit vier Okuli: hohl ansteigender Fuß, Okulusgeschoss mit verkröpftem Gesims, eingezogener Hals
        g.age, g.ash = .92, 0.0
        w6 = Wand(bogen(0, cz, 2.95, 360, 0, 40, 2.3), glatt=True, ds=.4)
        g.sweep('Stone', kropf(w6, []), [(1.35, y7), (1.25, y7 + .75), (.75, y7 + 1.15), (.35, y7 + 1.7), (.08, y7 + 2.3), (.0, y7 + 3.6), (.06, y7 + 4.05), (.30, y7 + 4.2), (.40, y7 + 4.42), (.22, y7 + 4.55),
                                             (-.35, y7 + 4.95), (-.85, y7 + 5.3), (-1.05, y7 + 5.6), (-2.0, y7 + 5.7)], closed=True)
        for ang in (0, 90, 180, 270):
            x = 2.95 * math.sin(math.radians(ang)); z = -2.3 * math.cos(math.radians(ang))
            s = s_bei(w6, x, cz + z)
            g.scheibe(w6, s, y7 + 3.3, [(1.08, -.3), (1.08, .16), (.98, .30), (.80, .32), (.70, .20), (.63, .12), (.63, -.25)], 20)
            g.scheibe(w6, s, y7 + 3.3, [(.64, -.05), (0, -.05)], 14, 'Glass', age=0)
            haube(g, w6, s, y7 + 4.35, 2.9, 'schweif', .62, .34, .45)
            for sg in (-1, 1):
                g.scheibe(w6, s + sg * 1.35, y7 + 2.75, [(.34, 0), (.34, .30), (.20, .34), (.10, .28), (0, .36)], 10)
        # je Pfeilergruppe ein Postament mit kupferner Flammenvase
        for x, z in ((sx * 3.30, cz + sz * 2.40) for sx in (-1, 1) for sz in (-1, 1)):
            g.age = .9
            g.lathe('Stone', (x, z), [(.78, y7), (.78, y7 + .35), (.58, y7 + .55), (.50, y7 + 1.7), (.62, y7 + 1.85), (.80, y7 + 2.1), (.80, y7 + 2.3), (.3, y7 + 2.45)], 4, a0=45, a1=405)
            v = [(.28, 2.4), (.18, 2.62), (.24, 2.75), (.50, 3.05), (.60, 3.45), (.52, 3.80), (.28, 4.05), (.20, 4.25), (.34, 4.40), (.36, 4.50), (.18, 4.60), (.30, 4.85), (.34, 5.1), (.20, 5.45), (.10, 5.75), (0, 5.95)]
            g.lathe('CopperGreen', (x, z), [(r, y7 + y) for r, y in v], 12)
        # Zwiebelhaube aus Kupfer mit acht Rippen, vergoldete Kugel und Kreuz. Umriss aus einem Foto mit gelöster Kamera
        yz = y7 + 5.2
        pr = [(1.78, 0), (1.84, .30), (1.64, .50), (1.64, 1.25), (1.98, 1.40), (1.92, 1.60), (2.22, 1.78), (2.55, 2.25), (2.76, 2.95), (2.70, 3.70), (2.34, 4.60), (1.82, 5.35), (1.32, 6.0), (.93, 6.6), (.68, 7.3), (.57, 8.0),
              (.55, 9.7), (.72, 9.95), (.92, 10.3), (.92, 10.55), (.62, 10.85), (.48, 11.05), (.33, 11.7), (.24, 12.4)]
        g.lathe('CopperGreen', (0, cz), [(r, yz + y) for r, y in pr], 32)
        for i in range(8):
            a = math.radians(22.5 + 45 * i)
            g.tube('CopperGreen', [((r + .03) * math.cos(a), yz + y, cz + (r + .03) * math.sin(a)) for r, y in pr[5:17]], .11, 6)
        yk = yz + 13.0
        g.lathe('Gold', (0, cz), [(0, yk - .62), (.3, yk - .54), (.54, yk - .3), (.62, yk), (.54, yk + .3), (.3, yk + .54), (0, yk + .62)], 16)
        g.tube('Gold', [(0, yk + .5, cz), (0, yk + 3.0, cz)], .07, 6)
        g.tube('Gold', [(-.75, yk + 2.05, cz), (.75, yk + 2.05, cz)], .07, 6)

    def freigeschoss(self, w, ss, cz, y0, y1, yg, r, dsaeule, bmitte, dpf, aus):
        """offenes Turmgeschoss: vor jedem Pfeiler eine Freisäule, dazwischen Rundbögen ins Freie"""
        g = self.g
        n = len(ss)
        ops, pf = [], []
        for i in range(n):
            a, b = ss[i], ss[(i + 1) % n] + (w.L if i == n - 1 else 0)
            m, L = (a + b) / 2, b - a
            br = min(bmitte, L - 2 * r - .55)
            if br < .8:
                continue
            ops.append((m % w.L, br))
        g.age, g.ash = .82, 1.0
        oo = []
        for m, br in ops:
            o = Op(m, br, y0 + .02, y1 - br / 2 - .35, 'arch')
            oo.append(o)
        split = [o for o in oo if o.a >= 0 and o.b <= w.L]
        rest = [o for o in oo if o not in split]
        for o in split:
            g.fenster(w, o, dpf, frame=[(.20, 0), (.20, .09), (.05, .09), (0, .03)], glas=None, ash=0)
        g.panel(w, 0, w.L, y0, y1 + .1, split)
        # Innenseite
        wi = Wand([(x * (1 - dpf / 6.0) if False else x, z) for x, z in [w.xz(s, -dpf) for s in np.linspace(w.L, 0, 72)]], glatt=True, ds=.5)
        oi = []
        for o in split:
            x, z = w.xz(o.c, -dpf)
            sc = s_bei(wi, x, z)
            k = wi.L / w.L
            oi.append(Op(sc, o.w * .97, o.y0, o.y1, 'arch'))
        g.panel(wi, 0, wi.L, y0, y1 + .1, [o for o in oi if o.a > 0 and o.b < wi.L])
        # Gewölbe
        g.poly('Stone', [(x, y1 - .1, z) for x, z in w.teil(0, w.L, -dpf * .5)[:-1]], n=(0, -1, 0), age=.9, ash=0)
        for s in ss:
            g.age, g.ash = .95, 1.0
            g.column((s, dsaeule), r, y0, y1, w=w, hb=r * 1.1, hc=r * 2.5)
            g.age = .8
            g.box(w, s - r * 1.25, s + r * 1.25, y0, y1, -.1, .16, faces='flr')
        g.age, g.ash = .85, 0.0
        g.sweep('Stone', kropf(w, [(s, 2 * r + .22, dsaeule + r) for s in ss]), profil_gebaelk(y1, yg, aus), closed=True)

    # ----- Langhaus
    def langhaus(self, zp, zf):
        g = self.g
        X, Z0, Z1 = 10.25, 18.6, -18.0
        ecke = [(0, 27.3), (4.0, 27.3), (9.0, 22.6), (X, 20.4)]
        eckv = [(X, -19.8), (9.0, -22.0), (4.0, -26.7), (0, -26.7)]
        rechts = [[(-4.0, 27.3), (4.0, 27.3)], [(4.0, 27.3), (9.6, 21.6)], [(9.6, 21.6), (X, 19.4)], [(X, 19.4), (X, -18.8)], [(X, -18.8), (9.6, -21.0)], [(9.6, -21.0), (4.0, -26.7)], [(4.0, -26.7), (-4.0, -26.7)]]
        alle = rechts + [spiegel(p) for p in rechts[1:6][::-1]]
        st = []
        for j, p in enumerate(alle):
            w = Wand(p)
            pil, bays = [], []
            if w.L > 30:
                f = (lambda z: 19.4 - z) if p[0][0] > 0 else (lambda z: z + 18.8)
                pil = [(f(z), 1.35) for z in zp]
                bays = [f(z) for z in zf]
            elif w.L > 7:
                pil = [(.85, 1.2), (w.L - .85, 1.2)]
                bays = [w.L / 2]
            elif w.L > 1.5:
                pil = [(w.L / 2, 1.2)]
            lo, hi = [], []
            for s in bays:
                # dreiteiliges Fenster: Rundbogen zwischen schmalen Rechtecken
                g.age = .32
                o = Op(s, 2.25, NPIL0 + .05, 29.15, 'arch')
                g.fenster(w, o, .5, frame=[(.24, 0), (.24, .10), (.14, .12), (.10, .07), (0, .05)], cols=4, rows=6, bar=.045)
                lo.append(o)
                for sg in (-1, 1):
                    q = Op(s + sg * 1.88, .56, NPIL0 + .05, 28.7)
                    g.fenster(w, q, .4, frame=[(.12, 0), (.12, .07), (0, .05)], cols=1, rows=5, bar=.04)
                    lo.append(q)
                    g.age = .5
                    g.box(w, *sorted((s + sg * 1.14, s + sg * 2.36)), 28.92, 29.2, 0, .24, faces='flrtb', ash=0)
                    # Säulchen zwischen Mittel- und Seitenlicht
                    g.column((s + sg * 1.42, .04), .13, NPIL0 + .05, 28.92, w=w, hb=.14, hc=.26, segs=8)
                haube(g, w, s, 30.75, 3.45, 'seg', .56, .28, .48)
                g.scheibe(w, s, 30.95, [(.30, .02), (.28, .15), (.12, .12), (0, .20)], 10, sq=(1.4, .8))
                hi.append(self.okulus(w, s, 33.55, 1.95, 2.0))
            g.age, g.ash = .36, 1.0
            g.panel(w, 0, w.L, NPIL0 - .1, 31.75, lo)
            g.panel(w, 0, w.L, 31.75, NPIL1 + .1, hi)
            vor = []
            for s, wd in pil:
                g.age, g.ash = .5, 1.0
                g.box(w, s - wd / 2 - .38, s + wd / 2 + .38, NPIL0, NPIL1, 0, .12, faces='flr')
                g.age = .62
                g.pilaster(w, s, wd, .30, NPIL0, NPIL1, hb=.55, hc=1.15)
                vor.append((s, wd + .1, .30))
            st.append((w, vor))
        pth, pso = [], []
        for w, vor in st:
            pth += kropf(w, vor)
            pso += kropf(w, [(s, b + .15, p + .08) for s, b, p in vor])
        g.age, g.ash = .7, 0.0
        g.sweep('Stone', pth, profil_gebaelk(NPIL1, NGES1, .85), closed=True)
        g.ash = 1.0
        g.sweep('Stone', pso, [(.95, NAVE0 - .8), (.75, NAVE0 + .3), (.38, NAVE0 + .9), (.12, NAVE0 + 1.25), (.08, NPIL0 - .25), (.16, NPIL0 - .15), (.12, NPIL0), (-.4, NPIL0 + .02)], closed=True)
        g.ash = 0
        q = []
        for w, vor in st:
            q += kropf(w, [(s, b, p) for s, b, p in vor], d=-.25)
        g.sweep('Stone', q, [(.05, NGES1), (.05, NGES1 + .4), (.10, NGES1 + .45), (.10, NGES1 + .55), (-.6, NGES1 + .57)], closed=True)
        y0 = NGES1 + .55
        for k_, (w, vor) in enumerate(st):
            x = 0.0
            for s, b, p in sorted(vor) + [(w.L + .5, 1.0, 0)]:
                a = min(w.L, s - b / 2)
                g.age = .75
                if a - x > .8:
                    g.balustrade(w, x, a, y0, NATT - y0, .36, d=-.25, step=.42, r=.12)
                elif a - x > .05:
                    g.box(w, x, a, y0, NATT, -.42, -.08, ash=0)
                    r_ = Wand([w.xz(a, -.42), w.xz(x, -.42)])
                    g.rect(r_, 0, r_.L, y0, NATT, 0, ash=0)
                if s < w.L + .3:
                    g.pfosten(w, s, b, y0, NATT - y0, .75, d=-.10)
                    # je Ecke eine Figur: an den kurzen Schrägen steht sie dort, die Fläche danach bekommt keine zweite daneben
                    if w.L > 30 or w.L < 6 or (s < w.L / 2 and st[k_ - 1][0].L > 6):
                        self.heiliger(w, s, -.10, NATT, 3.1)
                x = min(w.L, s + b / 2)
        # Dach: Walm mit Stehfalzblech
        yr, yt = NGES1 + .5, 43.0
        ring = [(X - .7, 19.4), (X - .7, -18.8), (8.9, -20.6), (3.7, -25.9), (-3.7, -25.9), (-8.9, -20.6), (-X + .7, -18.8), (-X + .7, 19.4), (-8.9, 21.2), (-3.7, 26.5), (3.7, 26.5), (8.9, 21.2)]
        fa, fb = (0, yt, 17.5), (0, yt, -17.0)
        R = [(x, yr, z) for x, z in ring]
        P = lambda *q: g.dach('RoofMetal', q, age=.5, ash=0)
        P(R[0], R[1], fb, fa); P(R[6], R[7], fa, fb)
        for i in range(1, 6):
            P(R[i], R[i + 1], fb)
        for i in range(7, 12):
            P(R[i], R[(i + 1) % 12], fa)

    # ----- Portal, Treppe, Dächer
    def portal(self, w, s):
        g = self.g
        o = Op(s, 2.9, 1.95, 8.3)
        g.age = .22
        g.fenster(w, o, .8, frame=[(.62, 0), (.62, .20), (.50, .26), (.42, .16), (.30, .16), (.26, .22), (.08, .22), (0, .12)], glas=None)
        z = -.72
        for sg in (-1, 1):
            a = s + sg * .72
            g.box(w, a - .70, a + .70, 1.95, 6.3, z, z + .10, 'Wood', age=0)
            for y0, y1 in ((2.35, 3.6), (3.85, 5.95)):
                g.box(w, a - .48, a + .48, y0, y1, z + .10, z + .16, 'Wood', age=0, c=.05)
                g.box(w, a - .34, a + .34, y0 + .15, y1 - .15, z + .16, z + .19, 'Wood', age=0, c=.03)
        g.box(w, s - 1.45, s + 1.45, 6.3, 6.6, z - .05, z + .25, 'Wood', age=0)
        g.rect(w, s - 1.45, s + 1.45, 6.6, 8.3, z, 'Glass', age=0)
        for i in range(-4, 5):
            a = i * .33
            g.box(w, s + a - .03, s + a + .03, 6.6, 8.3, z, z + .06, 'Frame', age=0)
        g.scheibe(w, s, 7.4, [(.62, z + .02), (.60, z + .16), (.42, z + .12), (.2, z + .22), (0, z + .22)], 14, 'Frame', age=0)
        g.age = .45
        g.sweep('Stone', [(s - 2.5, 0), (s - 2.5, .35), (s + 2.5, .35), (s + 2.5, 0)], [(-.02, 9.0), (.06, 9.1), (.08, 9.6), (.20, 9.7), (.42, 9.78), (.50, 10.0), (.50, 10.12), (-.4, 10.2)], w=w)
        for sg in (-1, 1):
            konsole(g, w, s + sg * 2.15, 7.9, 9.05, .42, .5)
        # geschweifter Aufsatz
        t = np.linspace(-1, 1, 21)
        pth = [(s + q * 1.75, 10.2 + 2.6 * (min(1, max(0, (1 - abs(q)) / .42)) ** 2 * (3 - 2 * min(1, max(0, (1 - abs(q)) / .42))) * .82 + .18 * math.cos(q * math.pi / 2))) for q in t]
        g.sweep('Stone', pth, [(.34, 0), (.34, .42), (.22, .44), (.16, .28), (0, .20), (0, 0)], w=w, plane='v', caps=True)
        g.age = .2
        ss = np.array([p[0] for p in pth])
        g.between(w, ss, np.full(len(ss), 10.15), np.array([p[1] for p in pth]) + .02, .12)

    def treppe(self):
        g = self.g
        g.age, g.ash = .55, 0.0
        n = 11
        for i in range(n):
            f = i / (n - 1)
            a, b, y1 = 9.4 - 4.2 * f, 7.0 - 3.6 * f, (i + 1) * 1.95 / n
            pts = bogen(0, -45.7, a, 0, -180, 30, b)
            y0 = y1 - 1.95 / n - (2.0 if i == 0 else 0)
            g.sweep('Stone', pts, [(0, y0), (0, y1 - .03), (.03, y1 - .02), (.03, y1), (-.6, y1)])
        g.poly('Stone', [(x, 1.95, z) for x, z in bogen(0, -45.7, 5.0, 0, -180, 30, 3.3)], n=(0, 1, 0))

    def daecher(self, ring):
        """Pultdach der Seitenschiffe: von der Attika hinauf zum Langhaus, Blech mit Stehfalzen"""
        g = self.g
        g.age, g.ash = .5, 0.0
        inn = [(10.4, 19.4), (10.4, -18.8), (9.7, -21.1), (4.1, -26.8), (-4.1, -26.8), (-9.7, -21.1), (-10.4, -18.8), (-10.4, 19.4), (-9.7, 21.7), (-4.1, 27.4), (4.1, 27.4), (9.7, 21.7)]
        ya, yb = GES1 + .55, NAVE0 + .35
        # Außenring in Winkeln abtasten und mit dem Innenring verbinden
        R = [np.array(p) for p in ring]
        def strahl(P, a, c):
            d = np.array([math.cos(a), math.sin(a)])
            best = 0
            for i in range(len(P)):
                p, q = np.array(P[i]) - c, np.array(P[(i + 1) % len(P)]) - c
                e = q - p
                det = d[0] * (-e[1]) + d[1] * e[0]
                if abs(det) < 1e-9:
                    continue
                t = (p[0] * (-e[1]) + p[1] * e[0]) / det
                u = (d[0] * p[1] - d[1] * p[0]) / det
                if t > 0 and -1e-9 <= u <= 1 + 1e-9:
                    best = max(best, t)
            return c + d * best
        # drei Abschnitte: gerade Seiten senkrecht, Enden strahlenförmig
        rows = []
        for a in np.linspace(math.radians(-90), math.radians(90), 37):
            c = np.array([0.0, 18.0 if a > 0 else -17.5])
            rows.append((strahl(ring, a, c), strahl(inn, a, c)))
        rows = [r for r in rows]
        for i in range(len(rows) - 1):
            (o0, i0), (o1, i1) = rows[i], rows[i + 1]
            for sx in (1, -1):
                g.dach('RoofMetal', [(sx * o0[0], ya, o0[1]), (sx * o1[0], ya, o1[1]), (sx * i1[0], yb, i1[1]), (sx * i0[0], yb, i0[1])])

    def anschwung(self):
        """Geschweifte Strebewände zwischen Turm und Attika der Kapellen"""
        g = self.g
        for sx in (-1, 1):
            a, b = (8.2 * sx, -40.2), (15.6 * sx, -40.6)
            w = Wand([a, b] if sx < 0 else [b, a])
            t = np.linspace(0, 1, 15)
            ys = ATT - .3 + 8.6 * (1 - np.sin(np.arccos(1 - t))) if False else ATT - .3 + 8.6 * (1 - np.sqrt(1 - (1 - t) ** 2))
            s = t * w.L if sx < 0 else w.L - t * w.L
            o = np.argsort(s)
            s, ys = s[o], ys[o]
            for d in (.45,):
                g.age, g.ash = .55, 1.0
                g.between(w, s, np.full(len(s), GES1), ys, d)
            wb = Wand([w.xz(w.L, -.45), w.xz(0, -.45)])
            g.between(wb, (w.L - s)[::-1], np.full(len(s), GES1), ys[::-1], 0)
            g.age, g.ash = .8, 0.0
            g.sweep('Stone', list(zip(s, ys)), [(-.02, -.40), (-.02, -.55), (.12, -.60), (.22, -.52), (.22, .52), (.12, .60), (-.02, .55), (-.02, .40)], w=w, plane='v')

    def bau(self):
        g = self.g
        zp = [14.7, 7.5, .3, -6.9, -14.1]
        zf = [18.0 - .1, 11.1, 3.9, -3.3, -10.5, -17.4]
        st = []

        def stueck(pts, pil, bays, glatt=False, saeulen=(), att='bal', fig=True, mirror=True):
            """rechte Hälfte und Spiegelbild; Lauflängen zählen von der Apsis zum Turm"""
            w = Wand(pts, glatt)
            a = (w, self.unten(w, pil, bays, saeulen), att, fig)
            if not mirror:
                return a, None
            m = Wand(spiegel(pts), glatt)
            f = lambda q: [(m.L - e[0],) + tuple(e[1:]) for e in q]
            return a, (m, self.unten(m, f(pil), f(bays), f(saeulen)), att, fig)
        R = []
        # Sakristei (Ellipse), nach außen gewölbt
        ap = weich([(-6.3, 43.6), (-5.0, 44.8), (-2.8, 46.1), (0, 46.55), (2.8, 46.1), (5.0, 44.8), (6.3, 43.6)], 5)
        wa = Wand(ap, True)
        sp = [s_bei(wa, x, z) for x, z in ((-6.0, 43.9), (-2.75, 46.1), (2.75, 46.1), (6.0, 43.9))]
        apsis = (wa, self.unten(wa, [(sp[0], 1.0), (sp[1], 1.1), (sp[2], 1.1), (sp[3], 1.0)], [(wa.L / 2, 'bogen'), ((sp[0] + sp[1]) / 2, 'bogen_s'), ((sp[2] + sp[3]) / 2, 'bogen_s')]), 'bal', True)
        # konkaver Übergang zur Eckkapelle
        c1 = weich([(6.3, 43.6), (8.0, 41.9), (10.2, 40.75), (12.3, 40.35), (14.9, 41.1)], 5)
        w = Wand(c1, True)
        R.append(stueck(c1, [(s_bei(w, 8.3, 41.7), 1.5)], [(s_bei(w, 12.1, 40.3), 'bogen')], True))
        R.append(stueck([(14.9, 41.1), (16.5, 41.9)], [(.95, 1.35)], []))
        dg = [(16.5, 41.9), (24.4, 34.3)]
        L = math.hypot(7.9, 7.6)
        R.append(stueck(dg, [(1.05, 1.45), (L - 1.05, 1.45)], [(L / 2, 'nische')]))
        R.append(stueck([(24.4, 34.3), (24.2, 27.2)], [(1.15, 1.45), (6.55, .9)], [(4.0, 'bogen_s')]))
        R.append(stueck([(24.2, 27.2), (26.6, 27.2)], [(1.55, 1.3)], [], fig=False))
        R.append(stueck([(26.6, 27.2), (26.6, 19.6)], [(1.05, 1.5), (6.55, 1.5)], [(3.8, 'treppe')]))
        R.append(stueck([(26.6, 19.6), (26.2, 19.6)], [], []))
        R.append(stueck([(26.2, 19.6), (26.2, -19.0)], [(19.6 - z, 1.6) for z in zp], [(19.6 - z, 'recht') for z in zf]))
        R.append(stueck([(26.2, -19.0), (26.6, -19.0)], [], []))
        R.append(stueck([(26.6, -19.0), (26.6, -26.6)], [(1.05, 1.5), (6.55, 1.5)], [(3.8, 'treppe')]))
        R.append(stueck([(26.6, -26.6), (24.2, -26.6)], [(.85, 1.3)], [], fig=False))
        R.append(stueck([(24.2, -26.6), (24.4, -33.7)], [(.55, .9), (5.95, 1.45)], [(3.1, 'bogen_s')]))
        R.append(stueck([(24.4, -33.7), (16.5, -41.3)], [(1.05, 1.45), (L - 1.05, 1.45)], [(L / 2, 'nische')]))
        # Ecke zur Front mit Dreiviertelsäule
        R.append(stueck([(16.5, -41.3), (14.5, -40.6)], [], [], saeulen=[(1.05, .74)]))
        c2 = weich([(14.5, -40.6), (13.0, -40.05), (11.6, -39.9), (10.2, -40.0), (8.35, -40.6)], 5)
        w = Wand(c2, True)
        R.append(stueck(c2, [], [(s_bei(w, 11.6, -39.9), 'bogen')], True, att='voll'))
        # Turmfront
        tf = Wand(bogen(0, -40.6, 8.35, 0, -180, 48, 5.8), True, .5)
        sc = [s_bei(tf, x, z) for x, z in ((8.2, -41.6), (7.1, -43.5), (3.75, -45.8), (-3.75, -45.8), (-7.1, -43.5), (-8.2, -41.6))]
        sn = [(sc[1] + sc[2]) / 2, (sc[3] + sc[4]) / 2]
        g.age = .3
        nn, hh = [], []
        for s in sn:
            nn.append(self.nische1(tf, s, 1.75))
            g.age = .35
            hh.append(None)
            g.box(tf, s - .75, s + .75, 9.7, 12.7, 0, .10, faces='flrtb', ash=0)
            g.scheibe(tf, s, 11.2, [(1.0, .10), (.95, .26), (.70, .22), (.60, .30), (.25, .24), (0, .34)], 16, sq=(.62, 1.15), ash=0)
        self.portal(tf, tf.L / 2)
        po = Op(tf.L / 2, 2.9, 1.95, 8.3)
        g.age, g.ash = .30, 1.0
        g.panel(tf, 0, tf.L, SOCKEL - .15, 9.45, nn + [po])
        g.panel(tf, 0, tf.L, 9.45, PIL1 + .1, [])
        vor = self.unten_saeulen(tf, sc, .78)
        self.portal_attika(tf)
        front = (tf, vor, 'voll', False)
        rechts = [a for a, b in R]
        links = [b for a, b in R][::-1]
        umlauf = [apsis] + rechts + [front] + links
        self.umlauf(umlauf)
        self.anschwung()
        ring = []
        for w, *_ in umlauf:
            ring += w.teil(0, w.L, -.9)
        self.daecher([p for p in ring])
        self.langhaus(zp, zf)
        self.turm()
        self.treppe()
        # Kollision: Umriss, Turm, Langhaus
        aus = []
        for w, *_ in umlauf:
            aus += w.teil(0, w.L, .3)
        g.kol(_clean(aus, True), -2.0, ATT)
        g.kol([(10.5, 20), (10.5, -20), (4, -27), (-4, -27), (-10.5, -20), (-10.5, 20), (-4, 27), (4, 27)], ATT, NATT)
        g.kol(bogen(0, -40.9, 8.3, 0, 330, 11, 5.9), ATT, 48)
        return g

    def unten_saeulen(self, w, ss, r):
        g = self.g
        vor = []
        for s in ss:
            g.age, g.ash = .92, 1.0
            g.column((s, .45), r, SOCKEL, PIL1, w=w, hb=.75, hc=1.38)
            g.age = .55
            g.box(w, s - r - .28, s + r + .28, SOCKEL, PIL1, 0, .16, faces='flr')
            vor.append((s, 2 * r + .1, .45 + r))
        # Portalachse bleibt am Sockel offen: Treppe davor
        return vor

    def portal_attika(self, w):
        """Wappenkartusche und liegende Allegorien auf den Giebelschenkeln über dem Portal"""
        g = self.g
        s = w.L / 2
        g.age = .25
        g.scheibe(w, s, 20.3, [(2.3, .0), (2.25, .35), (1.95, .45), (1.75, .30), (1.5, .26), (1.2, .40), (0, .48)], 24, sq=(.82, 1.12), ash=0)
        for sx, y, r in ((-1.55, 21.7, .55), (1.55, 21.7, .55), (-1.35, 18.7, .45), (1.35, 18.7, .45), (-1.85, 20.3, .32), (1.85, 20.3, .32)):
            g.scheibe(w, s + sx, y, [(r, .1), (r, .62), (r * .72, .62), (r * .62, .46), (r * .35, .62), (0, .72)], 12, ash=0)
        for sx in (-.5, .5):
            for y in (19.6, 20.9):
                g.box(w, s + sx - .42, s + sx + .42, y - .52, y + .52, .40, .56, faces='flrtb', c=.06, ash=0)
                g.scheibe(w, s + sx, y, [(.30, .56), (.22, .70), (0, .74)], 7, ash=0)
        g.scheibe(w, s, 20.3, [(.42, .5), (.40, .78), (.25, .80), (0, .86)], 12, sq=(.8, 1.1), ash=0)
        g.age = .85
        g.lathe('Stone', w.xz(s, .35), [(0, 22.5), (.75, 22.5), (.95, 22.7), (.80, 22.95), (.95, 23.3), (.55, 23.75), (.15, 23.95), (.18, 24.2), (0, 24.35)], 12, ash=0)
        for sg in (-1, 1):
            a = s + sg * 4.0
            t = np.linspace(0, 1, 9)
            pth = [(a + sg * (-1.6 + 3.0 * q), GES1 + .3 + 2.4 * (1 - q) ** 1.6) for q in t]
            if sg < 0:
                pth = pth[::-1]
            g.age = .75
            g.sweep('Stone', pth, [(.45, -.2), (.45, 1.25), (.30, 1.30), (.2, 1.05), (0, .95), (0, -.2)], w=w, plane='v', caps=True, ash=0)
            x, z = w.xz(a - sg * .4, .75)
            g.fig('sitz_l' if sg < 0 else 'sitz_r', x, GES1 + 1.75, z, w.yaw(a) + sg * .5, 2.9)


def strahler():
    """Scheinwerfer am Boden, auf dem Seitenschiffdach (Langhaus) und auf den Turmgesimsen"""
    um = [(6, 46), (16, 42), (25, 34), (27, 27), (27, -27), (25, -34), (16, -42), (8, -44), (0, -47)]
    L = strahlerring(um + [(-x, z) for x, z in um[-2::-1]], 12.0, 10.0, .5, 9000.0, 3.0)
    for z in range(-15, 24, 8):
        for sx in (-1, 1):
            L.append(((sx * 19.0, 20.4, z), 1300.0))
    for a in range(0, 360, 60):
        x, z = math.sin(math.radians(a)), math.cos(math.radians(a))
        L += [((x * 10.8, 33.4, -40.9 + z * 8.6), 520.0), ((x * 5.2, 37.0, -40.9 + z * 3.0), 60.0), ((x * 7.6, 50.9, -40.9 + z * 5.6), 330.0)]
    return L


def bau():
    b = Bau()
    g = b.bau()
    return g
