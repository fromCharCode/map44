"""Dresdner Zwinger, Matthäus Daniel Pöppelmann 1709 bis 1728: Bogengalerien, Langgalerie, vier Eckpavillons, Wall- und
Glockenspielpavillon, Kronentor.

Aufrisse nach Pöppelmanns eigenem Stichwerk von 1729 (gemeinfrei), Grundriss nach dem LoD2-Modell. y = 0 ist die Hofebene,
die Terrasse auf den Galerien liegt bei 8,75 m und damit genau auf Höhe der Wallkrone. +x zeigt zum Zwingergraben (Kronentor).
"""
import math
import numpy as np
from lmlib import *
from lmlib import _clean
import figuren_fein  # noqa: F401  (Hermen und Nymphen)
import zwinger_kronentor
import zwinger_pavillons
from grotte import muschelnische, ringpfeiler, ringsaeule  # noqa: F401
from zwinger_terrassen import PODEST, TT, muschel, pavillonterrasse, wandbecken, wandbrunnen

# Umriss der geschweiften Giebel (halbe Breite 1, Höhe 1): Volutenfuß, eingezogene Flanke, Schulter, Bogen
GIEBEL = [(1, 0), (.95, .11), (.84, .22), (.74, .36), (.70, .54), (.64, .63), (.54, .67), (.46, .74), (.34, .87), (.18, .965), (0, 1)]
GIEBEL = [(-a, b) for a, b in GIEBEL] + [(a, b) for a, b in GIEBEL[-2::-1]]

INFO = {"file": "zwinger.glb", "x": 280.0, "z": -240.0, "yaw": -150.4, "teilhoehe": 99.0, "zelle": 26.0,
        "notes": "Zwinger: Kronentor. Pavillons und Galerien in zwinger_*.glb."}

E0, E1, TER = 7.35, 8.75, 8.75      # Gebälk der Galerie, Oberkante des Hauptgesimses
# Maße aus der Befliegung und einem durchgerechneten Hoffoto: Der Belag der Dachterrasse liegt höher als das Gesims, davor steht der Sockel der Balustrade
BODEN = 9.22
BAL = 10.10
SOCKEL = 2.95                       # Oberkante des Sockelgesimses, darauf stehen Pilaster und Brüstungsdocken
FUSS, KAEMPFER = 3.76, 6.02         # Fensterfuß über der Brüstung, Beginn des Bogens
FASCHE = [(.26, 0), (.26, .10), (.17, .13), (.13, .07), (.03, .07), (0, .04)]


class Zwinger:
    def __init__(self):
        self.g = Geo()
        self.g.vorhang = True
        self.r = np.random.default_rng(1711)
        self.k = 0

    # ----- Galerie: Achse mit Bogenfenster zwischen Pilastern
    def fenster(self, w, s, b, offen=False, fuss=FUSS):
        g = self.g
        o = Op(s, b, .02 if offen else fuss, KAEMPFER, 'arch')
        K = o.y1
        g.age = .26
        if offen:
            g.fenster(w, o, .9, frame=FASCHE, glas=None)
        else:
            g.fenster(w, o, .5, frame=FASCHE, cols=4, rows=6, bar=.04, holz='FrameGruen')
            # schwerer Kämpfer und Mittelpfosten der großen Fenster
            g.box(w, o.a, o.b, K - .10, K + .05, -.49, -.36, 'FrameGruen', faces='ftb', age=0)
            g.box(w, s - .055, s + .055, fuss + .04, K, -.49, -.38, 'FrameGruen', faces='flr', age=0)
        for sg in (-1, 1):
            a = s + sg * (b / 2 + .14)
            g.box(w, a - .17, a + .17, K - .18, K + .02, 0, .15, faces='flrtb', ash=0)
        # Schlussstein mit Maske und Tuchgehänge
        g.age = .42
        g.scheibe(w, s, K + b / 2 + .06, [(.27, .02), (.26, .16), (.18, .30), (.08, .34), (0, .36)], 10, sq=(.8, 1.15), ash=0)
        for sg in (-1, 1):
            t = np.linspace(0, 1, 6)
            V = w.map(s + sg * (.2 + (b / 2 + .1) * t), K + b / 2 + .24 - .30 * np.sin(t * math.pi) - .05 * t, np.full(6, .08))
            g.tube('Stone', V, [.05, .085, .10, .09, .07, .05], 5, ash=0)
        return o

    def muschelgiebel(self, w):
        """Stichbogengiebel mit Muschel und zwei Urnen über der Tür zum Nymphenbad"""
        g, s = self.g, w.L / 2
        t = np.linspace(-1, 1, 15)
        kon = [(s + 1.15 * a, TER + .10 + .75 * math.sqrt(max(0, 1 - (a * .92) ** 2))) for a in t]
        g.sweep('Stone', kon, [(.16, -.1), (.16, .62), (.10, .66), (.02, .52), (-.04, .30), (-.04, -.1)], w=w, plane='v', caps=True, age=.8, ash=0)
        a, r = np.meshgrid(np.linspace(0, math.pi, 41), np.linspace(.05, 1, 7), indexing='ij')
        d = .10 + .34 * r ** 2 - .05 * np.abs(np.sin(a * 6)) * r
        V, N = w.map(s - 1.02 * r * np.cos(a), TER + .10 + .74 * r * np.sin(a), d, np.stack([0 * a, 0 * a, 1 + 0 * a], -1))
        g.grid('Stone', V, N, np.stack([a, r], -1), age=.5, ash=0)
        for q in (-1, 1):
            g.pfosten(w, s + q * 1.6, .60, TER, .62, .60, d=.28, age=.7)
            x, z = w.xz(s + q * 1.6, .28)
            g.fig('vase', x, TER + .62, z, w.yaw(s), 1.0)

    def gehaenge(self, w, s, y, b):
        """Tuchgehänge beiderseits eines Schlusssteins"""
        for sg in (-1, 1):
            t = np.linspace(0, 1, 6)
            V = w.map(s + sg * (.16 + b * t), y - .24 * np.sin(t * math.pi) - .04 * t, np.full(6, .07))
            self.g.tube('Stone', V, [.04, .07, .085, .075, .06, .04], 5, ash=0, age=.45)

    def docken(self, w, s0, s1, y0, h):
        """Blendbalustrade in der Fensterbrüstung, nur aus der Nähe als Körper"""
        g = self.g
        old, g.grp = g.grp, 'nah'
        n = max(2, round((s1 - s0) / .30))
        for i in range(n):
            s = s0 + (s1 - s0) * (i + .5) / n
            (x, z), (u, v) = w.xz(s, .03), w.xz(s, 1.03)
            r = math.degrees(math.atan2(v - z, u - x))        # die hintere Hälfte steckt in der Wand und entfällt
            g.baluster(x, z, y0, h, .085, 4, a0=r - 108, a1=r + 108, age=.5, ash=0)
        g.grp = old

    def sockel(self, w, i, s, p, art):
        """Schmuck des hohen Sockels unter einem Fenster"""
        g = self.g
        if art in ('lang', 'graben'):
            self.docken(w, s - p / 2 + .48, s + p / 2 - .48, SOCKEL + .01, .62)
        if art == 'lang':
            # Fünf Brunnen über den vermessenen Beckenbuchten, gezählt vom Kronentor her; an den Enden Masken über Muscheln
            k = i if abs(w.xz(0)[1] - 48.2) < 10 else round(w.L / p) - 1 - i
            if k in (0, 12):
                g.sweep('Stone', [(s - .30, 0), (s - .30, .34), (s + .30, .34), (s + .30, 0)], [(-.16, .82), (-.04, 1.1), (.0, 1.5), (.04, 1.9), (.12, 2.36), (.14, 2.60), (-.2, 2.64)], w=w, ash=0, age=.5)
                x, z = w.xz(s, .30)
                g.fig('kartusche', x, 1.35, z, w.yaw(s), .9)
                muschel(g, w, s, .16, 1.12, .56)
            elif 2 <= k <= 10 and k % 2 == 0:
                wandbrunnen(g, w, s, gross=k == 6)
            else:
                # Tuffsteinfeld mit abgerundetem Rahmen
                a, u, o = p / 2 - .62, .98, 2.44
                pth = [(s - a, u + .2), (s - a + .2, u), (s + a - .2, u), (s + a, u + .2), (s + a, o - .2), (s + a - .2, o), (s - a + .2, o), (s - a, o - .2)]
                g.sweep('Stone', pth[::-1], [(.10, .08), (.10, .17), (.03, .19), (0, .10)], w=w, plane='v', closed=True, ash=0, age=.5)
                g.box(w, s - a + .06, s + a - .06, u + .06, o - .06, .08, .15, 'Bossen', faces='f', ash=1, age=.72)
        elif art == 'bogen':
            # Konsole mit Maske und Muschel, daraus floss früher Wasser
            g.sweep('Stone', [(s - .30, 0), (s - .30, .34), (s + .30, .34), (s + .30, 0)], [(-.16, .82), (-.04, 1.1), (.0, 1.5), (.04, 1.9), (.12, 2.36), (.14, 2.60), (-.2, 2.64)], w=w, ash=0, age=.5)
            x, z = w.xz(s, .30)
            g.fig('maske' if i % 2 else 'kartusche', x, 1.35, z, w.yaw(s), .82)
            muschel(g, w, s, .16, 1.12, .52)
        elif art == 'stadt':
            o = Op(s, 1.05, 1.1, 1.85, 'seg', .14)
            g.sweep('Stone', o.contour(), [(.18, .10), (.18, .20), (.06, .22), (0, .11)], w=w, plane='v', closed=False, ash=0, age=.5)
            g.box(w, s - .52, s + .52, 1.1, 1.93, .06, .108, 'Eisen', faces='f', ash=0, age=0)

    def pilaster(self, w, s, wd=.66, p=.20, y0=SOCKEL - .02, y1=E0, gehaenge=True):
        g = self.g
        g.age, g.ash = .42, 0.0
        g.pilaster(w, s, wd, p, y0, y1, hb=.32, hc=.82, full=False)
        if gehaenge:
            for i, (y, r) in enumerate(((y1 - 1.02, .13), (y1 - 1.26, .15), (y1 - 1.52, .12), (y1 - 1.74, .08))):
                g.scheibe(w, s, y, [(r, p), (r * .8, p + .08), (0, p + .10)], 6, ash=0)

    def lisene(self, w, s, i, n):
        """flache Wandvorlage der geschlossenen Stadtseite über dem Quadersockel"""
        g = self.g
        g.box(w, s - .36, s + .36, SOCKEL - .05, E0, 0, .20, 'Stone', faces='flr', c=.02, age=.42, ash=1.0)
        g.sweep('Stone', [(s - .36, 0), (s - .36, .20), (s + .36, .20), (s + .36, 0)], [(0, E0 - .62), (.05, E0 - .58), (.05, E0 - .48), (0, E0 - .46)], w=w, age=.5, ash=0)

    def stadtseite(self, w, n):
        """geschlossene Außenwand am Glockenspielpavillon: Quadersockel, darüber große gerahmte Felder ohne Fenster"""
        g = self.g
        # Quaderlagen von 0,42 m mit versetzten Stoßfugen
        for k in range(5):
            y0 = .84 + .355 * k - .02
            m = max(4, int(w.L / 1.15))
            for i in range(m + 1):
                a, b = max(0, (i - .5 * (k % 2)) * w.L / m), min(w.L, (i + 1 - .5 * (k % 2)) * w.L / m)
                if b - a > .2:
                    g.box(w, a + .012, b - .012, y0 + .012, y0 + .345, .0, .17, 'Stone', faces='flrtb', c=.018, age=.55 + .12 * ((i * 7 + k * 3) % 5) / 4, ash=0)
        for i in range(n):
            a, b = i * w.L / n + .62, (i + 1) * w.L / n - .62
            for y0, y1 in ((3.35, E0 - .85),):
                e = .28
                R = [(a, y0 + e), (a, y1 - e), (a + e, y1 - e), (a + e, y1), (b - e, y1), (b - e, y1 - e), (b, y1 - e), (b, y0 + e), (b - e, y0 + e), (b - e, y0), (a + e, y0), (a + e, y0 + e)]
                g.sweep('Stone', R, [(.10, 0), (.10, .07), (.05, .10), (-.02, .05), (-.04, 0)], w=w, plane='v', closed=True, age=.5, ash=0)

    def galerie(self, pts, arten):
        """geschlossener Grundriss aus Wänden: pts = [(Punkte, glatt)], arten = [(Achsen oder 0, 'bogen' | 'lang' | 'stadt' | 'ter' | 'graben' | 'wall' | 'zu')]
        bogen, lang, stadt: Hofseiten mit verschiedenem Sockelschmuck; ter: Terrasse davor"""
        g = self.g
        st = []
        for (p, glatt), (n, art) in zip(pts, arten):
            w = Wand(p, glatt, .6)
            vor, ops = [], []
            if n:
                b = min(2.2, w.L / n - .97)
                for i in range(n):
                    if art not in ('wall', 'feld'):
                        ops.append(self.fenster(w, (i + .5) * w.L / n, b, fuss=FUSS if art in ('lang', 'graben') else TT + .06))
                for i in range(n + 1):
                    s = min(w.L - .36, max(.36, i * w.L / n))
                    if art == 'nymph':
                        # Rückseite zum Nymphenbad: Tropfsteinpfeiler, in der Mitte freie Ringsäulen
                        if i in (n // 2, n // 2 + 1):
                            ringsaeule(g, w, s, .34, .25, SOCKEL - .02, E0, hc=.60, ph=i)
                        else:
                            ringpfeiler(g, w, s, .62, .17, SOCKEL - .02, E0, hc=.60, ph=i)
                    elif art == 'feld':
                        self.lisene(w, s, i, n)
                    elif art != 'wall':
                        self.pilaster(w, s)
                    vor.append((s, .76, .62 if art == 'nymph' and i in (n // 2, n // 2 + 1) else .20))
            # Seiten zum Wall und zu den Pavillons bleiben glatt, dort steht Erde oder der Nachbarbau davor
            g.age, g.ash = .34, 1.0
            g.panel(w, 0, w.L, -.3, E0 + .1, ops)
            if art == 'feld':
                self.stadtseite(w, n)
            for i in range(n if ops else 0):
                self.sockel(w, i, (i + .5) * w.L / n, w.L / n, art)
            st.append((w, vor, art))
        so, ge, bk = [], [], []
        for w, vor, art in st:
            so += kropf(w, [(s, b + .12, p + .08) for s, b, p in vor])
            ge += kropf(w, vor)
        g.age, g.ash = .58, 0.0
        tief = -5.0
        g.sweep('Stone', so, [(.14, tief), (.14, .55), (.19, .62), (.20, .76), (.10, .84), (.10, SOCKEL - .32), (.15, SOCKEL - .26), (.21, SOCKEL - .12), (.20, SOCKEL - .03), (-.1, SOCKEL)], closed=True, ash=1.0)
        # Sohlbank: an den Langgalerien über einer Brüstung aus Docken, an den Bogengalerien und Pavillonterrassen gleich über dem Sockel
        for w, vor, art in st:
            y = FUSS if art in ('lang', 'graben') else TT
            g.sweep('Stone', kropf(w, [(s, b + .12, p + .08) for s, b, p in vor]), [(-.1, y - .17), (.05, y - .15), (.10, y - .08), (.08, y), (-.45, y + .02)], ash=0)
        g.age = .56
        g.sweep('Stone', ge, profil_gebaelk(E0, E1, .72), closed=True)
        # Terrassenbelag
        ring = _clean(sum((w.teil(0, w.L) for w, *_ in st), []), True, 1e-2)
        g.poly('Stone', [(x, BODEN, z) for x, z in ring], n=(0, 1, 0), age=.62, ash=1.0)
        for w, vor, art in st:
            if art == 'nymph':
                self.muschelgiebel(w)
            if art in ('zu', 'nymph'):
                # Seiten ohne Brüstung: Stirn des Terrassenbelags über dem Gesims
                g.rect(w, 0, w.L, TER - .15, BODEN, .01, 'Stone', age=.7, ash=1)
                continue
            g.age = .62
            g.ash = 0.0
            n = len(vor) - 1
            # Brüstungen fast schwarz wie am Kronentor; an den Bögen neben dem Wallpavillon sind sie heller geblieben
            bm = 'Stone' if art in ('bogen', 'wall') else 'SteinDunkel'
            for i, (s, b, p) in enumerate(vor):
                g.box(w, s - .35, s + .35, TER, BODEN + .04, -.30, .32, bm, faces='flrt', age=.95, ash=0)
                g.pfosten(w, s, .62, BODEN, BAL - BODEN, .56, d=.02, mat=bm, age=.95)
                if i < n:
                    a, b = s + .31, vor[i + 1][0] - .31
                    g.box(w, a, b, TER, BODEN + .02, -.24, .22, bm, faces='ft', age=.95, ash=0)
                    g.balustrade(w, a, b, BODEN, BAL - BODEN, .34, d=.02, step=.30, mat=bm, r=.10, eck=6, age=.95)
                x, z = w.xz(s, .02)
                self.k += 1
                if self.k % 2 or art == 'feld':
                    if art == 'feld' and i % 3:
                        continue
                    g.fig('vase', x, BAL, z, 0, 1.15 + .1 * self.r.random())
                else:
                    g.fig('putto_a' if self.k % 4 else 'putto_b', x, BAL, z, w.yaw(s) + self.r.uniform(-.5, .5), 1.45)
        g.kol(sum((w.teil(0, w.L, .25)[::3 if w.glatt else 1] + [w.xz(w.L, .25)] for w, *_ in st), []), -4.0, BODEN)
        return st

    # ----- Eckpavillons: Obergeschoss über der Terrasse, gewölbtes Dach
    def eckpavillon(self, P0, P1, tiefe, dach, first=20.1):
        """P0 nach P1 ist die Hoffront (links davon liegt der Hof)"""
        g = self.g
        P0, P1 = np.array(P0, float), np.array(P1, float)
        e = (P1 - P0) / np.linalg.norm(P1 - P0)
        v = np.array([-e[1], e[0]])
        q = [tuple(p) for p in (P0, P1, P1 - v * tiefe, P0 - v * tiefe)]
        ys = BODEN - .07                     # Fuß des Obergeschosses auf der Terrasse
        y0, y1, y2 = TER, 14.20, 15.30
        vor_ges = []
        for i in range(4):
            w = Wand([q[i], q[(i + 1) % 4]])
            n = 9 if w.L > 20 else 3
            ops, vor = [], []
            for k in range(n):
                s = .55 + (k + .5) * (w.L - 1.1) / n
                o = Op(s, 1.95, 10.12, 12.57, 'arch')
                g.age = .24
                g.fenster(w, o, .42, frame=[(.2, 0), (.2, .09), (.12, .11), (.03, .06), (0, .04)], cols=4, rows=5, bar=.04, holz='FrameGruen')
                g.box(w, o.a, o.b, 12.49, 12.63, -.40, -.30, 'FrameGruen', faces='ftb', age=0)
                g.scheibe(w, s, 13.70, [(.22, .02), (.2, .14), (.1, .24), (0, .26)], 9, sq=(.85, 1.1), ash=0, age=.4)
                self.gehaenge(w, s, 13.76, .95)
                self.docken(w, s - .92, s + .92, ys + .20, .58)
                ops.append(o)
            for k in range(n + 1):
                s = .34 if k == 0 else w.L - .34 if k == n else .55 + k * (w.L - 1.1) / n
                g.age, g.ash = .38, 0.0
                if k in (0, n):
                    # an den Ecken tritt neben den Pilaster ein schmaler zweiter zurück
                    g.pilaster(w, s + (.42 if k == 0 else -.42), .42, .08, ys + .95, y1, hb=.26, hc=.66, full=False)
                g.pilaster(w, s, .56, .18, ys + .95, y1, hb=.26, hc=.66, full=False)
                for y, r in ((y1 - .84, .11), (y1 - 1.04, .12), (y1 - 1.26, .09)):
                    g.scheibe(w, s, y, [(r, .18), (r * .8, .25), (0, .27)], 6, ash=0)
                vor.append((s, .64, .18))
            g.age, g.ash = .30, 1.0
            g.panel(w, 0, w.L, y0, y1 + .1, ops)
            vor_ges.append((w, vor, n))
        g.age, g.ash = .5, 0.0
        ge = sum((kropf(w, v_) for w, v_, n in vor_ges), [])
        so = sum((kropf(w, [(s, b + .1, p + .06) for s, b, p in v_]) for w, v_, n in vor_ges), [])
        g.sweep('Stone', so, [(.08, y0), (.08, ys + .14), (.02, ys + .20), (-.1, ys + .21)], closed=True)
        g.sweep('Stone', so, [(-.1, ys + .78), (.03, ys + .80), (.10, ys + .88), (.08, ys + .96), (-.3, ys + .98)], closed=True)
        g.sweep('Stone', ge, profil_gebaelk(y1, y2, .66), closed=True)
        # Attika: Vasen auf hohen Sockeln zwischen Putten im Wechsel mit Einzelfiguren, in der Mitte die gekrönte Kartusche
        for w, v_, n in vor_ges:
            for k, (s, b, p) in enumerate(v_):
                g.age = .55
                mitte = n == 9 and k in (4, 5)
                if k % 2 == 0 and not mitte and 0 < k < n:
                    g.pfosten(w, s, .95, y2, 1.0, .62, d=-.05)
                    x, z = w.xz(s, -.05)
                    g.fig('vase', x, y2 + 1.0, z, w.yaw(s), 1.75)
                    for sg in (-1, 1):
                        x, z = w.xz(s + sg * .82, -.02)
                        g.pfosten(w, s + sg * .82, .5, y2, .42, .5, d=-.02)
                        g.fig('putto_a' if sg > 0 else 'putto_b', x, y2 + .42, z, w.yaw(s) + sg * .3, 1.3)
                else:
                    g.pfosten(w, s, .55, y2, .55, .5, d=-.05)
                    x, z = w.xz(s, -.05)
                    self.k += 1
                    if k == 0:
                        g.fig('nymphe_b' if self.k % 2 else 'nymphe_c', x, y2 + .55, z, w.yaw(s), 1.95)
                    elif k < n:
                        g.fig('putto_a' if self.k % 2 else 'putto_b', x, y2 + .55, z, w.yaw(s), 1.35)
            s = w.L / 2
            pth = [(s + a * 1.75, y2 + .1 + 2.1 * f) for a, f in GIEBEL]
            g.age = .4
            g.sweep('Stone', pth, [(.22, -.35), (.22, .3), (.1, .34), (0, .2), (0, 0)], w=w, plane='v', caps=False)
            ss = np.array([a[0] for a in pth])
            g.between(w, ss, np.full(len(ss), y2 - .02), np.array([a[1] for a in pth]) + .02, .06)
            x, z = w.xz(s, .06)
            g.fig('wappen', x, y2 + .15, z, w.yaw(s), 2.1)
        # Dach: unten stark gewölbt, darüber flaches Walmdach, auf den Firstenden Laternen mit Bekrönung
        def rg(d, y):
            f = lambda a, b: tuple(P0 + e * a - v * b)
            l = np.linalg.norm(P1 - P0)
            return [(x, y, z) for x, z in (f(d, d), f(l - d, d), f(l - d, tiefe - d), f(d, tiefe - d))]
        kante = first - 1.65
        pr = [(.05, y2 + .02), (.06, y2 + .38), (.18, 16.25), (.48, 16.9), (.98, 17.45), (1.6, 17.85), (2.2, kante - .30), (2.12, kante - .15), (2.25, kante)]
        g.sweep(dach, q, [(-a, y) for a, y in pr], closed=True, age=.35)
        l, hz = np.linalg.norm(P1 - P0), tiefe / 2
        a, b = P0 + e * 4.3 - v * hz, P1 - e * 4.3 - v * hz         # die Laternen stehen nahe an den Schmalseiten, die Walme sind steil
        a, b = (a[0], first, a[1]), (b[0], first, b[1])
        R4 = rg(2.25, kante)
        K = dict(age=.3, ash=0)
        g.dach(dach, [R4[0], R4[1], b, a], **K); g.dach(dach, [R4[1], R4[2], b], **K); g.dach(dach, [R4[2], R4[3], a, b], **K); g.dach(dach, [R4[3], R4[0], a], **K)
        gold = dach == 'RoofBrown'
        h = lambda y: first - .45 + (y - 20.0) * .87
        for p in (a, b):
            g.lathe(dach if not gold else 'CopperDark', (p[0], p[2]), [(.62, h(20.0)), (.60, h(20.9)), (.70, h(21.0)), (.3, h(21.15))], 8, age=.5, ash=0)
            if gold:
                self.krone(p[0], p[2], h(21.9), .38)
                g.lathe('Gold', (p[0], p[2]), [(.18, h(21.1)), (.14, h(21.3)), (.34, h(21.6)), (.38, h(21.8)), (.30, h(21.95))], 12, age=0, ash=0)
            else:
                g.lathe('CopperGreen', (p[0], p[2]), [(.22, h(21.1)), (.16, h(21.3)), (.40, h(21.6)), (.44, h(21.9)), (.28, h(22.2)), (.16, h(22.35)), (.34, h(22.6)), (.2, h(22.9)), (.06, h(23.1)), (0, h(23.3))], 10, age=.3, ash=0)
        g.kol(q, TER, 18.0)

    def portal(self, w, s):
        """Säulenportal auf der Terrasse mit gesprengtem Giebel, Wappen und lagernden Figuren"""
        g = self.g
        for sg in (-1, 1):
            g.age, g.ash = .4, 0.0
            g.box(w, s + sg * 1.5 - .42, s + sg * 1.5 + .42, TT, TT + .55, 0, .98, c=.03, ash=0, faces='flrt')
            g.column((s + sg * 1.5, .56), .27, TT + .55, 6.75, w=w, hb=.24, hc=.62, segs=14, trommel=1.2)
            g.pilaster(w, s + sg * 1.5, .6, .16, TT + .55, 6.75, hb=.24, hc=.62, full=False)
            pr = profil_gebaelk(6.75, 7.75, .34)
            a, b = s + sg * 1.5 - .40, s + sg * 1.5 + .40
            g.sweep('Stone', [w.xz(a, 0), w.xz(a, .86), w.xz(b, .86), w.xz(b, 0)], pr, ash=0)
            # Giebelschenkel steigen zur Mitte hin an und rollen sich ein
            t = np.linspace(0, 1, 9)
            pth = [(s + sg * (2.25 - 1.45 * q), 7.80 + 1.0 * math.sin(q * math.pi / 2)) for q in t]
            g.sweep('Stone', pth if sg < 0 else pth[::-1], [(.10, -.1), (.10, 1.0), (.0, 1.05), (-.12, .92), (-.18, -.1)], w=w, plane='v', caps=True, age=.45, ash=0)
            g.scheibe(w, s + sg * .78, 8.72, [(.26, 0), (.26, 1.0), (.16, 1.02), (.12, .9), (0, 1.06)], 10, ash=0, age=.45)
            x, z = w.xz(s + sg * 1.45, .75)
            g.fig('putto_a' if sg > 0 else 'putto_b', x, 8.45, z, w.yaw(s) + sg * .4, 1.25)
        x, z = w.xz(s, .15)
        g.fig('wappen', x, 7.35, z, w.yaw(s), 1.75)

    # ----- Wallpavillon und Glockenspielpavillon
    def krone(self, x, z, y, r):
        """vergoldete Königskrone: Reif, acht Bügel, Reichsapfel"""
        g = self.g
        K = dict(age=0, ash=0)
        g.lathe('Gold', (x, z), [(r * .8, y), (r * .92, y + .04 * r), (r * .84, y + .2 * r), (r * .95, y + .36 * r), (r * .9, y + .42 * r), (r * .8, y + .42 * r)], 16, **K)
        for i in range(8):
            a = math.pi * i / 4
            t = np.linspace(0, 1, 8)
            g.tube('Gold', [(x + math.cos(a) * r * (.9 + .42 * math.sin(q * 2.4)) * (1 - q ** 2.6), y + r * (.4 + 1.05 * q ** .8 - .12 * q ** 6), z + math.sin(a) * r * (.9 + .42 * math.sin(q * 2.4)) * (1 - q ** 2.6)) for q in t], r * .075, 5, **K)
            b = a + math.pi / 8
            g.lathe('Gold', (x + math.cos(b) * r * .95, z + math.sin(b) * r * .95), [(0, y + .38 * r), (r * .11, y + .46 * r), (r * .13, y + .56 * r), (0, y + .72 * r)], 6, **K)
        yk = y + 1.32 * r
        g.lathe('Gold', (x, z), [(0, yk), (r * .16, yk + .06 * r), (r * .22, yk + .2 * r), (r * .16, yk + .36 * r), (0, yk + .42 * r)], 10, **K)
        g.tube('Gold', [(x, yk + .4 * r, z), (x, yk + .8 * r, z)], r * .05, 5, **K)
        g.tube('Gold', [(x - r * .14, yk + .62 * r, z), (x + r * .14, yk + .62 * r, z)], r * .05, 5, **K)

    # ----- sechs Teilmodelle, sonst sprengte die Datei jedes Maß
    def bau(self, teil):
        B = lambda *p: (weich(p, 6), True)
        L = lambda *p: (list(p), False)
        zug = lambda *p: [L(a, b) for a, b in zip(p[:-1], p[1:])]
        Z0, Z1 = 48.2 - 6.8, 48.2 + 6.8          # Anschluss der Langgalerie an das Kronentor (Fensterachsen im Frontfoto)
        if teil == 'porzellan':
            # Bogengalerie am Glockenspielpavillon, Porzellanpavillon, Langgalerie bis zum Kronentor
            self.galerie([B((14.0, -50.2), (18.9, -48.0), (21.6, -45.8), (24.6, -42.4), (27.3, -37.0)),
                          *zug((27.3, -37.0), (27.5, -4.0), (64.2, -4.5), (64.2, Z0), (71.0, Z0), (71.1, -16.0), (64.5, -16.0), (64.5, -37.6), (35.5, -37.4)),
                          B((35.5, -37.4), (34.0, -42.4), (31.4, -47.2), (27.3, -51.6), (22.5, -55.0), (18.0, -57.2), (13.9, -58.1)), L((13.9, -58.1), (14.0, -50.2))],
                         [(5, 'stadt'), (10, 'stadt'), (11, 'ter'), (15, 'lang'), (0, 'zu'), (19, 'graben'), (2, 'graben'), (6, 'graben'), (8, 'graben'), (9, 'feld'), (0, 'zu')])
            self.eckpavillon((34.7, -4.1), (64.1, -4.5), 11.0, 'RoofBrown')
            self.portal(Wand([(34.7, -4.1), (64.1, -4.5)]), 14.7)
            pavillonterrasse(self.g, *TERRASSEN[0], seed=1)
            wandbecken(self.g, BECKEN[0])
        elif teil == 'salon':
            # Langgalerie ab Kronentor, Mathematisch-Physikalischer Salon, Bogengalerie am Wallpavillon
            self.galerie([*zug((64.2, Z1), (64.2, 100.8), (29.0, 102.0), (29.9, 134.3)), B((29.9, 134.3), (27.9, 139.1), (25.3, 142.7), (21.6, 146.1), (17.4, 148.5)), L((17.4, 148.5), (20.2, 157.7)),
                          B((20.2, 157.7), (25.2, 155.3), (29.0, 152.3), (32.5, 148.6), (35.5, 144.4), (37.7, 140.1), (39.3, 135.2)), *zug((39.3, 135.2), (39.2, 115.2), (71.2, 114.6), (71.0, Z1), (64.2, Z1))],
                         [(15, 'lang'), (11, 'ter'), (10, 'bogen'), (5, 'bogen'), (0, 'zu'), (9, 'wall'), (5, 'wall'), (8, 'graben'), (19, 'graben'), (0, 'zu')])
            self.eckpavillon((64.2, 100.8), (34.9, 101.8), 11.0, 'RoofBrown')
            self.portal(Wand([(64.2, 100.8), (34.9, 101.8)]), 14.6)
            pavillonterrasse(self.g, *TERRASSEN[1], seed=2)
            wandbecken(self.g, BECKEN[1])
        elif teil == 'franz':
            # Bogengalerie, Französischer Pavillon, Anschluss an die Gemäldegalerie
            self.galerie([B((-3.8, 149.1), (-6.7, 147.8), (-10.9, 144.7), (-14.1, 140.4), (-16.4, 135.6)),
                          *zug((-16.4, 135.6), (-17.5, 103.8), (-52.9, 104.97), (-62.9, 105.3), (-62.6, 116.2), (-49.65, 115.93), (-26.78, 115.17), (-25.75, 136.0)),
                          B((-25.75, 136.0), (-24.7, 140.5), (-22.0, 145.8), (-17.6, 151.2), (-11.8, 155.6), (-6.7, 158.3)), L((-6.7, 158.3), (-3.8, 149.1))],
                         [(5, 'bogen'), (10, 'bogen'), (11, 'ter'), (0, 'zu'), (0, 'zu'), (0, 'zu'), (7, 'nymph'), (0, 'zu'), (9, 'wall'), (0, 'zu')])
            self.eckpavillon((-23.4, 104.0), (-52.8, 104.97), 11.4, 'RoofCopper', 19.75)
            self.portal(Wand([(-23.4, 104.0), (-52.8, 104.97)]), 14.7)
            pavillonterrasse(self.g, *TERRASSEN[2], seed=3)
        elif teil == 'deutsch':
            # Deutscher Pavillon, Bogengalerie am Glockenspielpavillon
            self.galerie([*zug((-63.2, -.2), (-57.1, -.37), (-20.7, -1.4), (-21.4, -35.5)), B((-21.4, -35.5), (-19.6, -40.1), (-16.8, -44.1), (-13.0, -47.3), (-8.5, -49.6)), L((-8.5, -49.6), (-8.7, -57.7)),
                          B((-8.7, -57.7), (-12.9, -56.5), (-16.9, -54.5), (-23.1, -48.9), (-27.2, -42.4), (-29.4, -35.4)), *zug((-29.4, -35.4), (-55.6, -34.2), (-57.0, -11.2), (-63.6, -10.9), (-63.2, -.2))],
                         [(0, 'zu'), (11, 'ter'), (10, 'stadt'), (5, 'stadt'), (0, 'zu'), (9, 'feld'), (7, 'graben'), (6, 'graben'), (0, 'zu'), (0, 'zu')])
            self.eckpavillon((-57.0, -.37), (-27.6, -1.2), 11.0, 'RoofCopper', 20.0)
            self.portal(Wand([(-57.0, -.37), (-27.6, -1.2)]), 14.7)
            pavillonterrasse(self.g, *TERRASSEN[3], seed=4)
        elif teil == 'pavillons':
            zwinger_pavillons.pavillon(self, lambda x, z: (6.8 + x, 149.0 + z))
            zwinger_pavillons.pavillon(self, lambda x, z: (2.7 - x, -54.0 - z), uhr=True)
            zwinger_pavillons.podeste(self.g)
        else:
            zwinger_kronentor.kronentor(self)
        return self.g


# Terrassen der Eckpavillons: Mittelpunkt der Trommel, Laufrichtung, Enden der Vorderkante, Tiefe, freie Enden
TERRASSEN = [((49.3, -1.45), (1, -.03), -21.2, 14.7, 2.95, (0,)),
             ((50.3, 97.75), (-1, .034), -13.8, 21.5, 3.9, (1,)),
             ((-39.35, 101.0), (-1, .033), -21.7, 13.5, 3.7, (0,)),
             ((-41.7, 2.1), (1, -.035), -14.7, 21.4, 3.2, (1,))]
# Becken vor den Wandbrunnen der Langgalerien
BECKEN = [[(62.2, 34.2), (62.0, 32.7), (63.1, 31.8), (63.0, 29.1), (62.4, 29.1), (61.6, 27.0), (63.0, 25.5), (62.9, 23.6), (61.4, 23.3), (60.6, 20.4), (61.4, 19.2),
           (62.8, 19.0), (62.8, 16.7), (62.1, 16.7), (61.6, 15.2), (62.7, 13.5), (62.7, 11.1), (62.0, 11.2), (61.2, 9.4), (62.0, 7.9), (64.0, 7.9), (64.0, 34.6)],
          [(64.0, 87.6), (63.5, 87.6), (62.9, 86.3), (64.0, 84.8), (63.9, 82.1), (63.4, 82.1), (62.6, 80.1), (63.9, 78.5), (63.9, 76.6), (62.4, 76.3), (61.6, 73.5),
           (62.4, 72.2), (63.8, 72.1), (63.8, 69.8), (63.1, 69.8), (62.6, 68.2), (63.7, 66.6), (63.7, 64.1), (63.0, 64.2), (62.2, 62.4), (62.5, 61.2), (64.0, 60.9)]]

def hoehe(x, z):
    """Boden unter einem Punkt des Hofs: Terrasse, Podest oder Hofebene"""
    for c, e, a0, a1, t, _ in TERRASSEN:
        l = math.hypot(*e)
        a, b = ((x - c[0]) * e[0] + (z - c[1]) * e[1]) / l, (-(x - c[0]) * e[1] + (z - c[1]) * e[0]) / l
        if a0 - .2 < a < a1 + .2 and -t - 1 < b < .2 or math.hypot(a, b) < 7.9 and b > 0:
            return TT
    return PODEST if zwinger_pavillons.auf_podest(x, z) else 0.0


def strahler():
    """Bodenstrahler im Hof und am Graben, dazu Lichter auf den Terrassen für Pavillons und Kronentor"""
    L = []
    hof = [(27.4, -4.0), (64.2, -4.5), (64.2, 100.8), (29.0, 102.0), (29.6, 134.0), (21.6, 146.1), (6.8, 143.6), (-8, 146.5), (-16.4, 135.6), (-17.5, 103.8), (-62.9, 105.3),
           (-63, -.2), (-20.7, -1.4), (-21.4, -35.5), (-13.0, -47.3), (2.7, -45.6), (18.9, -48.0), (27.3, -37.0)]
    w = Wand(hof + [hof[0]])
    n = int(w.L / 8.0)
    # der Ring läuft um den Hof: innen liegt die Seite mit negativem Abstand der Außenwand, also d > 0 im umgekehrten Lauf
    sg = 1.0 if (w.xz(20.0, 4.0)[1] > -4.3) else -1.0
    for i in range(n):
        x, z = w.xz((i + .5) * w.L / n, sg * 5.0)
        L.append(((x, hoehe(x, z) + .5, z), 1500.0))
        x, z = w.xz(i * w.L / n, sg * 1.7)
        L.append(((x, hoehe(x, z) + .4, z), 130.0))
    for z in range(-12, 114, 8):
        L.append(((78.0, -.5, z), 2200.0))
    for x in range(-52, 66, 9):
        if abs(x - 2.7) > 28:
            L.append(((x, .5, -42.5), 1500.0))
    # Obergeschosse der Eckpavillons
    for x0, x1, zf, d in ((34.7, 64.1, -4.3, 2.2), (34.9, 64.2, 101.3, -.9), (-52.8, -23.4, 104.5, -.6), (-57.0, -27.6, -.8, .4)):
        for i in range(5):
            L.append(((x0 + (x1 - x0) * (i + .5) / 5, 9.2, zf + math.copysign(1.4, d)), 90.0))
    # Wall- und Glockenspielpavillon, Kronentor
    for x in (-7, 0, 7):
        L += [((6.8 + x, 1.0, 131.0), 5200.0), ((2.7 + x, 1.0, -34.0), 5200.0), ((2.7 + x, 1.0, -72.0), 4200.0)]
    for z in (39.0, 48.2, 57.4):
        L += [((52.0, 1.0, z), 5200.0), ((84.0, 1.0, z), 6500.0)]
    for z in (40.5, 56.0):
        for x in (65.4, 69.8):
            L.append(((x, 9.3, z), 420.0))
    return L


def bau():
    return Zwinger().bau('kronentor')
