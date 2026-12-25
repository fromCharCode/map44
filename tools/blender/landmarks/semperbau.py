"""Gemäldegalerie am Zwinger (Semperbau), Gottfried Semper 1847 bis 1855.

Aufrisse und Grundriss nach „Die Bauten von Dresden“ (1878, gemeinfrei), Lage und Hauptmaße nach dem LoD2-Modell.
Die Front (-z) zeigt zum Theaterplatz, die Hofseite (+z) zum Zwinger. y = 0 ist das Pflaster des Theaterplatzes. Der
Durchgang in der Mitte ist offen und begehbar.
"""
import math
import numpy as np
from lmlib import *

INFO = {"file": "semperbau.glb", "x": 315.19, "z": -320.99, "yaw": -58.56, "teilhoehe": 99.0, "zelle": 26.0,
        "notes": "Semperbau (Gemäldegalerie): Aufriss nach Bauten von Dresden 1878, Lage LoD2, Durchgang begehbar."}

FA = [(.30, 0), (.30, .12), (.20, .15), (.16, .07), (.05, .07), (.03, .02), (0, .02)]
FK = [(.42, 0), (.42, .10), (.36, .14), (.28, .14), (.24, .08), (.10, .08), (.06, .03), (0, .03)]
SO, GU, OB, GE, KR, DA, BA = 2.2, 9.2, 10.4, 16.2, 20.4, 21.7, 23.3
XM, XP, XR, XH = 53.1, 63.5, 8.55, 6.9
ZF, ZP, ZR = -11.3, -12.3, -13.2          # Theaterplatz: Flügel, Eckbauten, Risalit
ZH, ZT, ZO, ZHP = 13.0, 11.2, 5.5, 6.5     # Hof: Risalit, Vorbau der Flügel, zurückgesetzte Oberwand, Eckbauten
# Boden der Durchfahrt: Das Pflaster draußen liegt am Theaterplatz bei 0,05, zum Hof bei 0,08, innen steht das Gelände bis 0,08 an
BODEN = ((ZR - .1, ZR + 3.2, ZH - 2.0, ZH + .1), (.06, .12, .12, .09))
BODEN_Z = np.unique(np.concatenate([np.linspace(ZR - .1, ZH + .1, 16), BODEN[0]]))


class Galerie:
    def __init__(self):
        self.g = Geo()
        self.g.vorhang = True
        self.g.age = .55

    # ---------- Bausteine
    def erd(self, w, S, keil, alt=.55):
        """rustiziertes Erdgeschoss mit Rundbogenfenstern; keil: strahlende Keilsteine (Platzseite), sonst Archivolte und Kellerfenster"""
        g, ops = self.g, []
        for s in S:
            o = Op(s, 2.6, 2.4, 6.2, 'arch')
            g.fenster(w, o, .55, frame=[(.12, 0), (.12, .04), (.04, .04), (0, .02)] if keil else FK, cols=4, rows=6, bar=.06, age=alt, ash=0)
            if keil:
                keilsteine(g, w, o, breit=1.35, d=.10, n=13, schluss=.16, age=alt)
            else:
                g.box(w, s - .22, s + .22, 7.35, 8.15, 0, .30, c=.03, age=alt + .1, ash=0)
            g.box(w, s - 1.65, s + 1.65, 2.18, 2.42, 0, .22, age=alt + .2, ash=0)
            ops.append(o)
        kel = [] if keil else [Op(s, 1.5, .75, 1.45) for s in S]
        for o in kel:
            g.fenster(w, o, .35, glas='Glass', cols=7, rows=1, bar=.03, age=.7, ash=0)
            keilsteine_gerade(g, w, o, age=alt)
        g.panel(w, 0, w.L, -1.6, SO, kel, mat='Bossen', age=alt + .1, ash=1.0)
        g.panel(w, 0, w.L, SO, GU + .1, ops, mat='Bossen', age=alt, ash=1.0)
        # Kämpferband zwischen den Bögen
        x = 0
        for o in ops + [None]:
            b = o.a - .16 if o else w.L
            if b > x + .05:
                g.sweep('Stone', [(x, 0), (b, 0)], [(0, 5.92), (.07, 5.95), (.07, 6.08), (.13, 6.14), (.13, 6.24), (0, 6.28)], w=w, caps=True, age=alt + .12, ash=0)
            x = o.b + .16 if o else 0

    def aedikula(self, w, s, alt=.5):
        """Fensterrahmung aus Pilastern, Gebälk und Dreiecksgiebel"""
        g = self.g
        for q in (-1, 1):
            g.pilaster(w, s + q * 1.92, .62, .46, OB, GE, hb=.32, hc=.75, full=True, age=alt + .05, ash=0)
            g.untersicht(w, [(s + q * 1.92, .84, .58)], OB + .004, age=alt + .15)      # die Pilasterfüße stehen über das Gurtgesims vor
            g.box(w, s + q * 1.92 - .17, s + q * 1.92 + .17, OB + .9, GE - 1.3, .46, .50, age=alt - .15, ash=0)
        h = 1.35
        haube(g, w, s, 17.15, 5.1, 'drei', h, .34, .86, age=alt + .2)
        V, N = w.map(np.array([s - 2.4, s + 2.4, s]), np.array([17.1, 17.1, 17.2 + h]), np.full(3, .42), np.repeat([[0, 0, 1.0]], 3, 0))
        g.add('Stone', V, N, np.array([[0, 0], [4.8, 0], [2.4, h]]), [(0, 1, 2)], age=alt, ash=0)
        g.scheibe(w, s, 17.62, [(.34, .42), (.3, .56), (.15, .5), (0, .62)], 12, sq=(1.5, .8), age=alt, ash=0)

    def ober_platz(self, w, S, giebel, balkon=False, alt=.48):
        """Hauptgeschoss am Theaterplatz: Fenster im Wechsel mit und ohne Ädikula, dazwischen Medaillons"""
        g, ops, v = self.g, [], []
        for i, s in enumerate(S):
            o = Op(s, 2.5, OB + .25, 14.2, 'arch')
            g.fenster(w, o, .5, frame=FK, cols=4, rows=6, bar=.06, holz='Frame', age=alt, ash=0)
            konsole(g, w, s, 15.4, 16.2, .36, .34, age=alt + .1)
            ops.append(o)
            for q in (-1, 1):
                g.scheibe(w, s + q * 1.45, 15.62, [(.30, 0), (.30, .08), (.2, .12), (.12, .05), (0, .12)], 14, age=alt, ash=0)
            if giebel(i):
                self.aedikula(w, s, alt)
                v.append((s, 4.55, .46))
            else:
                for q in (-1, 1):
                    g.pilaster(w, s + q * 1.92, .38, .10, OB, 13.95, hb=.2, hc=.3, full=False, cap=False, age=alt, ash=0)
                g.scheibe(w, s, 18.7, [(.66, 0), (.66, .12), (.56, .2), (.48, .1), (0, .1)], 24, age=alt + .1, ash=0)
                x, z = w.xz(s, .08)
                g.fig('maske', x, 18.28, z, w.yaw(s), .85)
        g.panel(w, 0, w.L, GU, GE + .2, ops, age=alt - .06, ash=1.0)
        g.panel(w, 0, w.L, GE + .2, KR + .1, [], age=alt, ash=1.0)
        x = .0
        for o in ops + [None]:
            b = o.a - .43 if o else w.L
            if b > x + .05:
                g.sweep('Stone', [(x, 0), (b, 0)], [(0, 13.92), (.06, 13.95), (.06, 14.06), (.12, 14.12), (.12, 14.22), (0, 14.26)], w=w, caps=True, age=alt + .1, ash=0)
            x = o.b + .43 if o else 0
        g.sweep('Stone', kropf(w, v), profil_gebaelk(GE, 17.12, .32), caps=True, age=alt + .15, ash=0)
        if balkon:
            for s in S:
                g.box(w, s - 2.5, s + 2.5, 9.75, 10.35, 0, 1.15, c=.03, age=alt + .2, ash=0)
                for q in (-1, 1):
                    konsole(g, w, s + q * 1.9, 8.6, 9.75, .42, .95, age=alt + .1)
                    g.pfosten(w, s + q * 2.3, .42, 10.35, 1.1, .42, d=.9, age=alt)
                g.balustrade(w, s - 2.1, s + 2.1, 10.35, 1.02, .3, d=.9, step=.34, age=alt)

    def ober_hof(self, w, S, alt=.48):
        """Hauptgeschoss am Hof: Halbsäulen zwischen den Fenstern, darüber Balustrade vor der zurückgesetzten Oberwand"""
        g, ops, v = self.g, [], []
        d = S[1] - S[0]
        for s in S:
            o = Op(s, 2.6, OB + .2, 14.05, 'arch')
            g.fenster(w, o, .5, frame=FA, cols=4, rows=6, bar=.06, age=alt, ash=0)
            konsole(g, w, s, 15.25, 15.95, .34, .3, age=alt + .1)
            ops.append(o)
            for q in (-1, 1):
                # Zwickelreliefs und schmale Pilaster unter dem Kämpfer
                g.scheibe(w, s + q * 1.33, 15.42, [(.36, 0), (.32, .13), (.16, .07), (0, .16)], 10, sq=(1.1, .9), age=alt, ash=0)
                g.pilaster(w, s + q * 1.78, .36, .16, OB, 13.8, hb=.2, hc=.34, full=False, age=alt, ash=0)
        for s in [S[0] - d / 2] + [s + d / 2 for s in S]:
            g.pfosten(w, s, .95, GU + .15, OB - GU - .15, .88, d=.2, age=alt + .1)
            g.column((s, .22), .31, OB, GE - .1, w=w, hb=.3, hc=.8, segs=16, full=True, trommel=1.6, age=alt + .1, ash=0)
            v.append((s, .85, .42))
        g.panel(w, 0, w.L, GU, GE, ops, age=alt - .05, ash=1.0)
        x = .0
        for o in ops + [None]:
            b = o.a - .32 if o else w.L
            if b > x + .05:
                g.sweep('Stone', [(x, 0), (b, 0)], [(0, 13.78), (.06, 13.8), (.06, 13.92), (.12, 13.98), (.12, 14.06), (0, 14.1)], w=w, caps=True, age=alt + .1, ash=0)
            x = o.b + .32 if o else 0
        g.sweep('Stone', kropf(w, v), profil_gebaelk(GE - .1, 17.0, .42), caps=True, age=alt + .2, ash=0)
        g.box(w, 0, w.L, 16.9, 17.1, -.5, .1, faces='ftlr', age=alt + .2, ash=0)
        ps = [S[0] - d / 2] + [s + d / 2 for s in S]
        for s in ps:
            g.pfosten(w, s, .8, 17.0, 1.35, .5, d=-.05, age=alt + .1)
        for a, b in zip([0] + [p + .4 for p in ps], [p - .4 for p in ps] + [w.L]):
            if b - a > .5:
                g.balustrade(w, a, b, 17.0, 1.25, .32, d=-.05, step=.36, age=alt + .1)

    def risalit(self, w, hof, alt=.5):
        """Triumphbogenmotiv in der Mitte: vier Säulen in zwei Geschossen, unten drei offene Bögen"""
        g, m = self.g, w.L / 2
        S = [m - 5.9, m - 2.35, m + 2.35, m + 5.9]
        K = dict(age=alt, ash=0)
        ops = [Op(m, 3.5, 0, 5.45, 'arch', n=20), Op(m - 4.12, 2.0, 0, 3.9, 'arch'), Op(m + 4.12, 2.0, 0, 3.9, 'arch')]
        for o in ops:
            g.fenster(w, o, 1.0, frame=FK if o.w > 3 else FA, glas=None, **K)
        x, z = w.xz(m, .1)
        g.fig('maske', x, 7.0, z, w.yaw(m), 1.1)
        g.panel(w, 0, w.L, -1.6, GU, ops, age=alt - .15, ash=1.0)
        # Rückseite der Portalwand
        wi = Wand([w.xz(w.L - .3, -1.0), w.xz(.3, -1.0)])
        g.panel(wi, 0, wi.L, -.2, 7.8, [Op(wi.L / 2 + (m - o.c), o.w - .02, o.y0, o.y1, 'arch', n=o.n) for o in ops], age=.35, ash=1.0)
        for q in (-1, 1):
            c = m + q * 4.12
            g.box(w, c - 1.3, c + 1.3, 5.25, 6.05, 0, .12, c=.02, **K)
            for i in range(5):
                g.scheibe(w, c - 1.0 + .5 * i, 5.65, [(.22, .1), (.2, .22), (.1, .16), (0, .26)], 8, **K)
            g.scheibe(w, c, 6.98, [(.66, 0), (.66, .14), (.54, .2), (.46, .1), (0, .1)], 24, **K)
            x, z = w.xz(c, .08)
            g.fig('maske', x, 6.55, z, w.yaw(c), .85)
        for s in S:
            g.pfosten(w, s, 1.15, 0, SO, 1.25, d=.55, **K)
            g.box(w, s - .38, s + .38, .55, 1.75, 1.15, 1.22, **K)
            g.column((s, .62), .43, SO, 7.9, w=w, hb=.4, hc=1.05, segs=20, full=True, trommel=2.6, **K)
            g.pfosten(w, s, 1.1, GU, OB - GU, 1.15, d=.52, **K)
            g.column((s, .58), .37, OB, GE, w=w, hb=.36, hc=.95, segs=18, full=True, trommel=2.6, **K)
            g.pilaster(w, s, .8, .14, SO, 7.9, hb=.4, hc=.9, full=False, **K)
            g.pilaster(w, s, .72, .14, OB, GE, hb=.36, hc=.85, full=False, **K)
        g.sweep('Stone', kropf(w, [(s, 1.05, 1.0) for s in S]), profil_gebaelk(7.9, GU, .35), caps=True, age=alt + .15, ash=0)
        g.untersicht(w, [(s, 1.05, 1.0) for s in S], 7.91, age=alt + .15)
        o2 = [Op(m, 2.4, OB + .2, 14.3, 'arch')]
        g.fenster(w, o2[0], .5, frame=FK, cols=4, rows=6, bar=.06, **K)
        for q in (-1, 1):
            c = m + q * 4.12
            if hof:
                o = Op(c, 1.5, 11.0, 13.3, 'arch')
                g.nische(w, o, .65, **K)
                g.sweep('Stone', o.contour(), FA, w=w, plane='v', **K)
                g.box(w, c - 1.0, c + 1.0, 10.75, 11.0, 0, .35, **K)
                x, z = w.xz(c, -.2)
                g.fig('heil_c' if q < 0 else 'heil_h', x, 11.0, z, w.yaw(c), 2.35)
                g.scheibe(w, c, 15.1, [(.58, 0), (.58, .14), (.46, .2), (.4, .1), (0, .14)], 24, **K)
            else:
                o = Op(c, 1.9, OB + .2, 14.0, 'arch')
                g.fenster(w, o, .5, frame=FA, cols=3, rows=6, bar=.06, **K)
            o2.append(o)
        g.panel(w, 0, w.L, GU, GE, o2, age=alt - .1, ash=1.0)
        g.box(w, m - 1.7, m + 1.7, GU + .05, OB - .1, 0, .2, **K)
        g.balustrade(w, m - 1.75, m + 1.75, GU + .05, 1.15, .3, d=.75, step=.34, **K)
        g.sweep('Stone', kropf(w, [(s, .98, .95) for s in S]), profil_gebaelk(GE, 17.2, .38), caps=True, age=alt + .15, ash=0)
        g.untersicht(w, [(s, .98, .95) for s in S], GE + .01, age=alt + .15)
        nam = ['heil_a', 'heil_d', 'heil_f', 'heil_g']
        if hof:
            # Attika mit Schrifttafel zwischen Reliefs, Standbilder vor den Pfeilern
            wa = Wand([w.xz(0, 0), w.xz(w.L, 0)])
            g.panel(wa, 0, wa.L, 17.1, 20.8, [], age=alt, ash=1.0)
            for s, n in zip(S, nam):
                g.pfosten(w, s, 1.0, 17.2, .7, 1.1, d=.4, **K)
                g.box(w, s - .4, s + .4, 17.9, 20.6, 0, .16, **K)
                x, z = w.xz(s, .5)
                g.fig(n, x, 17.9, z, w.yaw(s), 2.55)
            for c, b in ((m, 3.5), (m - 4.12, 2.3), (m + 4.12, 2.3)):
                g.sweep('Stone', [(c - b / 2, 17.8), (c - b / 2, 20.3), (c + b / 2, 20.3), (c + b / 2, 17.8)], [(.14, 0), (.14, .1), (.04, .13), (0, .05), (0, 0)], w=w, plane='v', closed=True, **K)
            for q in (-1, 1):
                x, z = w.xz(m + q * 4.12, .02)
                g.fig('kartusche', x, 17.95, z, w.yaw(m), 2.2)
            sl = [w.xz(0, -7.6), w.xz(0, 0), w.xz(w.L, 0), w.xz(w.L, -7.6)]
            g.sweep('Stone', [sl[0]] + kropf(w, [(s, 1.0, .3) for s in S]) + [sl[3]], profil_gebaelk(20.6, 21.5, .5), age=alt + .2, ash=0)
            for a, b in (sl[:2], sl[2:]):
                ws = Wand([a, b])
                g.panel(ws, 0, ws.L, GE, 20.8, [], age=alt, ash=1.0)
            g.poly('RoofMetal', [(x, 21.48, z) for x, z in sl], n=(0, 1, 0), age=.6, ash=0)
        else:
            haube(g, w, m, 17.2, 5.6, 'drei', 1.4, .36, 1.35, age=alt + .2)
            V, N = w.map(np.array([m - 2.7, m + 2.7, m]), np.array([17.15, 17.15, 18.65]), np.full(3, .9), np.repeat([[0, 0, 1.0]], 3, 0))
            g.add('Stone', V, N, np.array([[0, 0], [5.4, 0], [2.7, 1.5]]), [(0, 1, 2)], age=alt, ash=0)
            g.panel(w, 0, w.L, 17.1, KR + .1, [], age=alt, ash=1.0)
            for s, n in zip(S, nam):
                g.pfosten(w, s, .95, 17.2, 1.0, 1.0, d=.42, **K)
                x, z = w.xz(s, .5)
                g.fig(n, x, 18.2, z, w.yaw(s), 2.3)
            for s in (.62, w.L - .62):
                rustika(g, w, s, 1.24, SO, GU, .16, age=alt)
                rustika(g, w, s, 1.24, OB, KR, .14, age=alt)

    def durchgang(self):
        """dreischiffige Durchfahrt: Mitteltonne auf Pfeilern, flache Seitenschiffe"""
        g = self.g
        z0, z1 = ZR + 1.0, ZH - 1.0
        ze = np.linspace(z0, z1, 13)
        K = dict(age=.22, ash=1.0)
        for pts in ([(-6.3, z1), (-6.3, z0)], [(6.3, z0), (6.3, z1)]):
            w = Wand(pts)
            g.panel(w, 0, w.L, 0, 5.95, [], **K)
            for i in range(6):
                g.pilaster(w, w.L * (i + .5) / 6, .7, .12, .1, 5.3, hb=.3, hc=.4, full=False, age=.25, ash=0)
        zs = [z0 + (z1 - z0) * (i + .5) / 6 for i in range(6)]
        for q in (-1, 1):
            for z in zs:
                for a in ([(-.45, .45), (.45, .45)], [(.45, .45), (.45, -.45)], [(.45, -.45), (-.45, -.45)], [(-.45, -.45), (-.45, .45)]):
                    w = Wand([(q * 2.3 + x, z + y) for x, y in a])
                    g.panel(w, 0, .9, 0, 5.0, [], **K)
                R = [(q * 2.3 + x, z + y) for x, y in ((-.45, .45), (.45, .45), (.45, -.45), (-.45, -.45))]
                g.sweep('Stone', R, [(.10, 0), (.10, .5), (0, .6), (0, 4.6), (.05, 4.65), (.05, 4.75), (.14, 4.9), (.14, 5.02)], closed=True, age=.3, ash=0)
                g.kol(R, 0, 5)
            for s in (-1, 1):
                w = Wand([(q * 2.3 + s * .45, z1 if s < 0 else z0), (q * 2.3 + s * .45, z0 if s < 0 else z1)])
                w = w if (w.xz(1, 1)[0] - w.xz(1, 0)[0]) * s > 0 else Wand([w.xz(w.L), w.xz(0)])
                g.panel(w, 0, w.L, 5.0, 5.95, [], **K)
                g.sweep('Stone', [(0, 0), (w.L, 0)], [(0, 5.55), (.05, 5.6), (.14, 5.8), (.14, 5.95), (0, 5.97)], w=w, age=.3, ash=0)
            for a, b in zip(ze[:-1], ze[1:]):
                g.poly('Stone', [(q * 1.85, 5.0, a), (q * 2.75, 5.0, a), (q * 2.75, 5.0, b), (q * 1.85, 5.0, b)], n=(0, -1, 0), **K)
                g.poly('Stone', [(q * 2.75, 5.95, a), (q * 6.3, 5.95, a), (q * 6.3, 5.95, b), (q * 2.75, 5.95, b)], n=(0, -1, 0), age=.15, ash=0)
        t = np.linspace(0, math.pi, 17)
        for a, b, r, al in [(a, b, 1.85, .15) for a, b in zip(ze[:-1], ze[1:])] + [(z - .4, z + .4, 1.77, .3) for z in zs]:
            V = np.stack([np.stack([-r * np.cos(t), 5.95 + r * np.sin(t), np.full(17, z)], 1) for z in (a, b)])
            N = np.stack([np.stack([np.cos(t), -np.sin(t), np.zeros(17)], 1)] * 2)
            g.grid('Stone', V, N, np.stack([np.stack([t * r, np.full(17, z)], 1) for z in (a, b)]), age=al, ash=0)
        # Bodenplatten
        X, Z = np.meshgrid(np.linspace(-6.3, 6.3, 8), BODEN_Z, indexing='ij')
        g.grid('Stone', np.stack([X, np.interp(Z, *BODEN), Z], -1), np.tile([0, 1.0, 0], X.shape + (1,)), np.stack([X, Z], -1), age=.45, ash=1.0)

    def kuppel(self):
        g = self.g
        K = dict(ash=0)
        q = [(-6.9, 6.9), (6.9, 6.9), (6.9, -6.9), (-6.9, -6.9)]
        for w in seiten(q):
            g.panel(w, 0, w.L, 21.3, 23.7, [], age=.7, ash=1.0)
        g.sweep('Stone', q, [(0, 23.3), (.12, 23.4), (.22, 23.6), (.22, 23.8), (-1, 23.95)], closed=True, age=.8, **K)
        g.poly('RoofMetal', [(x, 23.9, z) for x, z in q], n=(0, 1, 0), age=.6, **K)
        P = achteck(6.65)
        for w in seiten(P):
            g.panel(w, 0, w.L, 23.7, 27.5, [], age=.7, ash=1.0)
            for i in range(6):
                g.box(w, w.L * i / 5 - (.3 if i in (0, 5) else .2), w.L * i / 5 + (.3 if i in (0, 5) else .2), 24.4, 27.0, 0, .14, age=.75, **K)
            g.box(w, 0, w.L, 23.8, 24.4, 0, .2, age=.75, **K)
        g.sweep('Stone', P, profil_gebaelk(26.9, 28.1, .75)[:-1], closed=True, age=.85, **K)
        pr = weich([(.62, 28.05), (.35, 28.35), (-.35, 29.3), (-1.4, 30.3), (-2.6, 31.0), (-3.5, 31.3)], 3)
        g.sweep('RoofCopper', P, [(.78, 28.0)] + pr, closed=True, age=.5, **K)
        L = achteck(3.1)
        g.sweep('RoofCopper', L, [(.1, 31.2), (.1, 31.6), (0, 31.65)], closed=True, age=.55, **K)
        for w in seiten(L):
            g.rect(w, 0, w.L, 31.6, 32.4, 0, 'Glass', age=0, **K)
            for i in range(4):
                g.box(w, w.L * i / 3 - .05, w.L * i / 3 + .05, 31.6, 32.4, 0, .06, 'RoofMetal', age=.6, **K)
        g.sweep('RoofCopper', L, [(0, 32.35), (.35, 32.45), (.4, 32.65), (-3.05, 34.0)], closed=True, age=.5, **K)
        g.lathe('RoofMetal', (0, 0), [(.12, 33.9), (.1, 34.6), (.2, 34.75), (.1, 34.95), (.03, 35.0), (.02, 36.2), (0, 36.2)], 8, age=.6, **K)

    # ---------- alles
    def bau(self):
        g = self.g
        W = lambda a, b: Wand([a, b])
        # Hofseite von West nach Ost (+x)
        for sx in (-1, 1):
            f = (lambda p: p) if sx < 0 else (lambda p: (-p[0], p[1]))
            z_ = (lambda a, b: W(f(a), f(b))) if sx < 0 else (lambda a, b: W(f(b), f(a)))
            # Vorbau der Flügel: acht Achsen, zum Eckbau ein geschlossenes Feld
            w = z_((-XM, ZT), (-XH, ZT))
            S = [XM - (11.1 + 4.95 * i) for i in range(8)]
            S = sorted(s if sx < 0 else w.L - s for s in S)
            self.erd(w, S, False, alt=.52)
            self.ober_hof(w, S)
            ws = z_((-XM, ZHP), (-XM, ZT))
            g.panel(ws, 0, ws.L, -1.6, 17.0, [], mat='Bossen', age=.55, ash=1.0)
            ws = z_((-XM, ZO), (-XH, ZO))
            g.panel(ws, 0, ws.L, 17.0, KR + .1, [], age=.5, ash=1.0)
            ws = z_((-XM, ZHP), (-XM, ZO))                 # Rücksprung der Oberwand am Eckbau
            g.panel(ws, 0, ws.L, 16.9, KR + .1, [], age=.5, ash=1.0)
            g.poly('RoofMetal', [(x, 17.08, z) for x, z in (f((-XM, ZO)), f((-XM, ZT - .1)), f((-XH, ZT - .1)), f((-XH, ZO)))], n=(0, 1, 0), age=.6, ash=0)
            # Eckbau: Hof, Stirn, Platz
            w = z_((-XP, ZHP), (-XM, ZHP))
            self.erd(w, [w.L / 2], False)
            self.ober_platz(w, [w.L / 2], lambda i: True)
            we = z_((-XP, ZP), (-XP, ZHP))
            E = [we.L * (.5 + .29 * i) for i in (-1, 0, 1)]
            self.erd(we, E, True)
            self.ober_platz(we, E, lambda i: i == 1)
            wp = z_((-XM, ZP), (-XP, ZP))
            self.erd(wp, [wp.L / 2], True)
            self.ober_platz(wp, [wp.L / 2], lambda i: True, balkon=True)
            for w in (wp, we):
                for s in (.65, w.L - .65):
                    rustika(g, w, s, 1.3, SO, GU, .14, age=.55)
                    rustika(g, w, s, 1.3, OB, KR, .12, age=.5)
            ws = z_((-XM, ZF), (-XM, ZP))
            g.panel(ws, 0, ws.L, -1.6, KR + .1, [], mat='Bossen', age=.55, ash=1.0)
            # Flügel am Theaterplatz: neun Achsen
            w = z_((-XR, ZF), (-XM, ZF))
            S = [w.L / 2 + 4.9 * i for i in range(-4, 5)]
            self.erd(w, S, True)
            self.ober_platz(w, S, lambda i: i % 2 == 1)
            ws = z_((-XR, ZR), (-XR, ZF))
            g.panel(ws, 0, ws.L, -1.6, KR + .1, [], mat='Bossen', age=.55, ash=1.0)
            ws = z_((-XH, ZT), (-XH, ZH))
            g.panel(ws, 0, ws.L, -1.6, 17.1, [], mat='Bossen', age=.55, ash=1.0)
        self.risalit(W((XR, ZR), (-XR, ZR)), False)
        self.risalit(W((-XH, ZH), (XH, ZH)), True)
        self.durchgang()
        self.kuppel()
        # ----- umlaufende Gesimse
        R = [(-XP, ZHP), (-XM, ZHP), (-XM, ZT), (-XH, ZT), (-XH, ZH), (XH, ZH), (XH, ZT), (XM, ZT), (XM, ZHP), (XP, ZHP), (XP, ZP), (XM, ZP), (XM, ZF), (XR, ZF), (XR, ZR),
             (-XR, ZR), (-XR, ZF), (-XM, ZF), (-XM, ZP), (-XP, ZP)]
        i = R.index((-XR, ZR))
        # Sockel unterbrochen, damit die Durchgangsportale frei bleiben
        for zug in (R[i:] + R[:5], R[5:i]):
            g.sweep('Stone', zug, [(.14, -1.6), (.14, .28), (.05, .42), (0, .45)], caps=True, age=.75, ash=0)
            g.sweep('Stone', zug, [(0, SO - .22), (.10, SO - .18), (.12, SO), (.04, SO + .06), (0, SO + .08)], caps=True, age=.7, ash=0)
        # Gurtgesims mit Zahnschnitt, im Hof niedriger wegen der Postamente
        g.sweep('Stone', R, [(0, GU - .05), (.06, GU), (.06, GU + .3), (.12, GU + .36), (.12, GU + .56), (.34, GU + .62), (.36, GU + .8), (.44, GU + .92), (.42, GU + 1.0), (.1, GU + 1.08), (.1, OB), (0, OB + .02)], closed=True, age=.68, ash=0)
        Q = [(-XP, ZHP), (-XM, ZHP), (-XM, ZO), (XM, ZO), (XM, ZHP), (XP, ZHP), (XP, ZP), (XM, ZP), (XM, ZF), (XR, ZF), (XR, ZR), (-XR, ZR), (-XR, ZF), (-XM, ZF), (-XM, ZP), (-XP, ZP)]
        g.sweep('Stone', Q, [(0, KR - .35), (.08, KR - .3), (.08, KR), (.16, KR + .08), (.16, KR + .2), (.42, KR + .28), (.42, KR + .5), (.95, KR + .58), (.95, KR + .86), (1.05, KR + .94), (1.16, KR + 1.2), (1.14, DA), (-.6, DA + .12)], closed=True, age=.75, ash=0)
        g.grp = 'nah'
        for P, y0, y1, d0, d1, st in ((R, GU + .38, GU + .6, .1, .3, .42), (Q, KR + .26, KR + .56, .4, .88, .8)):
            for w in seiten(P):
                n = int(w.L / st)
                for j in range(n):
                    s = w.L * (j + .5) / max(1, n)
                    g.box(w, s - st * .27, s + st * .27, y0, y1, d0, d1, faces='flrb', age=.65, ash=0)
        g.grp = 'main'
        # ----- Dachbalustrade
        for w in seiten(Q):
            if w.L < 1.5:
                continue
            n = max(1, round(w.L / 4.95))
            for j in range(n + 1):
                s = min(max(w.L * j / n, .45), w.L - .45)
                g.pfosten(w, s, .85, DA + .05, BA - DA, .6, d=-.1, age=.7)
            for j in range(n):
                g.balustrade(w, w.L * j / n + (.88 if j == 0 else .43), w.L * (j + 1) / n - (.88 if j == n - 1 else .43), DA + .05, 1.45, .36, d=-.1, step=.42, age=.66)
        for x, z in ((-XP + .5, ZHP - .5), (-XM - .5, ZHP - .5), (XM + .5, ZHP - .5), (XP - .5, ZHP - .5)):
            g.fig('heil_b' if x < 0 else 'heil_e', x, BA + .05, z, math.pi, 2.4)
        # ----- Dach mit Oberlichtern der Bildersäle
        g.poly('RoofMetal', [(x, DA + .1, z) for x, z in Q], n=(0, 1, 0), age=.55, ash=0)
        for sx in (-1, 1):
            a, b = sx * 9.5, sx * 51.5
            mat, za, zb, zm, y0, y1 = 'RoofMetal', -8.0, 3.6, -2.2, DA + .1, DA + 1.6
            for p in ([(a, y0, zb), (b, y0, zb), (b, y1, zm + 1.8), (a, y1, zm + 1.8)], [(b, y0, za), (a, y0, za), (a, y1, zm - 1.8), (b, y1, zm - 1.8)]):
                g.dach(mat, p, age=.5, ash=0)
            for x in (a, b):
                g.poly(mat, [(x, y0, za), (x, y1, zm - 1.8), (x, y1 + .7, zm), (x, y1, zm + 1.8), (x, y0, zb)], n=(1 if x == max(a, b) else -1, 0, 0), age=.5, ash=0)
            g.dach('Glass', [(a, y1, zm + 1.8), (b, y1, zm + 1.8), (b, y1 + .7, zm), (a, y1 + .7, zm)], age=0, ash=0)
            g.dach('Glass', [(b, y1, zm - 1.8), (a, y1, zm - 1.8), (a, y1 + .7, zm), (b, y1 + .7, zm)], age=0, ash=0)
            for x in np.linspace(min(a, b), max(a, b), 29):
                g.tube('Zink', [(x, y1 + .02, zm + 1.8), (x, y1 + .73, zm), (x, y1 + .02, zm - 1.8)], .04, 4, age=.3, ash=0)
        # ----- Kollision: zwei Flügel, der Durchgang bleibt frei
        for sx in (-1, 1):
            r = [(-XP, ZHP), (-XM, ZHP), (-XM, ZT), (-XH, ZT), (-XH, ZH), (-6.3, ZH), (-6.3, ZR), (-XR, ZR), (-XR, ZF), (-XM, ZF), (-XM, ZP), (-XP, ZP)]
            g.kol([(x * -sx, z) for x, z in r][::-sx], -1.5, DA)
            for za, zb in ((ZR - 1.1, ZR + 1.0), (ZH - 1.0, ZH + 1.1)):
                for xa, xb in ((1.75, 3.12), (5.12, 6.4)):
                    g.kol([(sx * xa, za), (sx * xb, za), (sx * xb, zb), (sx * xa, zb)], -.5, 6)
        g.kol([(-6.3, ZH), (6.3, ZH), (6.3, ZR), (-6.3, ZR)], 7.7, DA)
        for (a, ya), (b, yb) in zip(zip(*BODEN), list(zip(*BODEN))[1:]):
            g.col += [(-6.3, ya, a), (6.3, ya, a), (6.3, yb, b), (-6.3, ya, a), (6.3, yb, b), (-6.3, yb, b)]
        return g


def keilsteine_gerade(g, w, o, age):
    """scheitrechter Sturz über den Kellerfenstern: fünf Keilsteine"""
    n = 5
    for i in range(n):
        f = lambda q, t: o.c + (q - .5) * (o.w + (.9 if t else .1))
        a, b = i / n, (i + 1) / n
        pts = [(f(a, 0) + .015, o.y1), (f(a, 1) + .015, o.y1 + .55), (f(b, 1) - .015, o.y1 + .55), (f(b, 0) - .015, o.y1)]
        V, N = w.map(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), np.full(4, .12), np.repeat([[0, 0, 1.0]], 4, 0))
        g.add('Bossen', V, N, np.array(pts), [(0, 1, 2), (0, 2, 3)], age=age, ash=0)
        g.sweep('Bossen', pts, [(0, 0), (0, .12)], w=w, plane='v', closed=True, age=age, ash=0)


def strahler():
    R = [(-XP, ZHP), (-XM, ZHP), (-XM, ZT), (-XH, ZT), (-XH, ZH), (XH, ZH), (XH, ZT), (XM, ZT), (XM, ZHP), (XP, ZHP), (XP, ZP), (-XP, ZP)]
    L = strahlerring(R, 9.0, 7.5, .5, 5200.0, 2.4)
    for z in (-9.0, -4.5, 0.0, 4.5, 9.0):
        L.append(((0, 4.2, z), 34.0))
        L += [((q * 4.5, 4.0, z), 16.0) for q in (-1, 1)]
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        L.append(((8.6 * math.cos(a), 24.3, 8.6 * math.sin(a)), 200.0))
    return L


def bau():
    return Galerie().bau()
