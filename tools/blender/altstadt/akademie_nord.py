"""Kunstakademie an der Brühlschen Terrasse (Constantin Lipsius, 1887 bis 1894): Elbflügel mit Mittelbau, Eckpavillons, West- und Osttrakt.

Grundriss LoD2. Höhen und Achsen aus einem entzerrten Drohnenfoto der Elbfront (Kamera über Festpunkte gelöst, Restfehler unter 0,2 m),
gegengeprüft an einem Telefoto vom Neustädter Ufer: Hauptgesims 18,8 m, Attikagesims der Pavillons 25,3 m, Kuppelspitze 33,1 m.

Achsen: s längs der Elbfront von Ost nach West, b in die Tiefe (Süden). Bezugsflucht b = 0 ist die Front der Eckpavillons.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import *

OX, OZ = 862.0, -285.0
INFO = {"glied": .12, "file": "akademie_nord.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 34.0, "boden": -3.0,
        "notes": "Kunstakademie, Elbflügel: Grundriss LoD2, Höhen und Achsen aus entzerrtem Drohnenfoto."}
P0 = np.array([906.5 - OX, -284.1 - OZ])
T, N_ = np.array([-.99014, -.14007]), np.array([.14007, -.99014])
P = lambda s, b=0.0: tuple(P0 + T * s - N_ * b)
W = lambda s0, b0, s1, b1: Wand([P(s0, b0), P(s1, b1)])
TER, HOF = 4.72, -.35
YG, YK = 16.95, 18.85                     # Unterkante Gebälk, Oberkante Hauptgesims
PB, PT = 12.94, 15.76                     # Eckpavillon: Breite, Tiefe
M0, M1, MA = 36.62, 50.36, 43.49          # Mittelbau und seine Achse
BF, BR = 2.2, 15.05                       # Front und Rückwand der Flügel
_w = lambda s, b, y: (P(s, b)[0] + OX, y, P(s, b)[1] + OZ)
ANSICHTEN = {
    'foto_ost': (_w(-31, -21, 6.4), _w(14, 2, 14.2), 62, (60, 42)), 'mitte': (_w(43.5, -24, 6.4), _w(43.5, 0, 14.5), 68, (320, 45)),
    'nah': (_w(24, -13, 6.4), _w(17, 1, 11.5), 78, (330, 48)), 'fluss': (_w(20, -175, 3), _w(48, 0, 15), 30, (330, 40)),
    'west': (_w(121, -14, 6.4), _w(90, 1, 11.5), 60, (290, 35)), 'ostpav': (_w(-31, -12, 6.4), _w(-10, 5, 9.5), 62, (60, 40)),
    'hof': (_w(42, 46, 26), _w(43, 14, 12), 78, (190, 48)), 'oben': (_w(-28, -40, 46), _w(28, 6, 14), 62, (330, 45)),
    'drohne': (_w(42.3, -97.4, 46.3), _w(43, 0, 15), 52, (330, 38)), 'pav': (_w(3, -20, 9), _w(6.5, 0, 19.5), 66, (330, 45)),
}
HELL, DUNKEL = .30, .90
GL = dict(glas='GlasHaus', holz='Eisen')
RO = [(.30, 0), (.30, .08), (.24, .12), (.18, .12), (.15, .06), (.05, .06), (.03, .02), (0, .02)]


def seiten(s0, s1, b0, b1):
    """Außenwände eines Baukörpers: Nord, West, Süd, Ost"""
    return W(s0, b0, s1, b0), W(s1, b0, s1, b1), W(s1, b1, s0, b1), W(s0, b1, s0, b0)


def ring(s0, s1, b0, b1):
    return [P(s0, b0), P(s1, b0), P(s1, b1), P(s0, b1)]


class Schraeg:
    """Dachfläche mit eigenen Koordinaten: s längs, v die Schräge hinauf, e senkrecht zur Fläche"""

    def __init__(self, a, b, y0, a1, b1, y1):
        A, B, C, D = [np.array([q[0], y, q[1]]) for q, y in ((a, y0), (b, y0), (b1, y1), (a1, y1))]
        self.A, self.L = A, np.linalg.norm(B - A)
        self.t = (B - A) / self.L
        v = (C + D) / 2 - (A + B) / 2
        self.H = np.linalg.norm(v)
        self.v = v / self.H
        n = np.cross(self.v, self.t)
        self.n = n if n[1] > 0 else -n
        self.ecken = [A, B, C, D]

    def p(self, s, v, e=0.0):
        return self.A + self.t * s + self.v * v + self.n * e

    def flaeche(self, g, mat, **k):
        g.dach(mat, [tuple(q) for q in self.ecken], **k)

    def quader(self, g, s0, s1, v0, v1, e0, e1, mat, **k):
        c = lambda s, v, e: self.p(s, v, e)
        Fl = [([(s0, v0, e1), (s1, v0, e1), (s1, v1, e1), (s0, v1, e1)], self.n), ([(s0, v0, e0), (s1, v0, e0), (s1, v0, e1), (s0, v0, e1)], -self.v),
              ([(s0, v1, e0), (s1, v1, e0), (s1, v1, e1), (s0, v1, e1)], self.v), ([(s0, v0, e0), (s0, v1, e0), (s0, v1, e1), (s0, v0, e1)], -self.t), ([(s1, v0, e0), (s1, v1, e0), (s1, v1, e1), (s1, v0, e1)], self.t)]
        for q, n in Fl:
            g.poly(mat, [tuple(c(*r)) for r in q], n=tuple(n), **k)

    def dachfenster(self, g, s, br, v0, v1, cols=4, rows=2):
        """Atelierfenster in der Dachfläche: Blechrahmen, Sprossen, schräg liegendes Glas"""
        a, b = s - br / 2, s + br / 2
        k = dict(age=.4, ash=0)
        for q in ((a - .12, a, v0 - .12, v1 + .12), (b, b + .12, v0 - .12, v1 + .12), (a, b, v0 - .12, v0), (a, b, v1, v1 + .12)):
            self.quader(g, *q, 0, .20, 'ZinkDach', **k)
        g.poly('GlasDach', [tuple(self.p(*q, .09)) for q in ((a, v0), (b, v0), (b, v1), (a, v1))], n=tuple(self.n), **N0)
        if lmlib.FLACH:
            return
        for i in range(1, cols):
            x = a + br * i / cols
            self.quader(g, x - .025, x + .025, v0, v1, .09, .15, 'ZinkDach', **k)
        for i in range(1, rows):
            v = v0 + (v1 - v0) * i / rows
            self.quader(g, a, b, v - .025, v + .025, .09, .15, 'ZinkDach', **k)


def ochsenauge(g, w, s, y, r, d0, d1, mat='ZinkDach'):
    """rundes Dachfenster als kurzer Zylinder, der aus der Mansarde ragt"""
    g.scheibe(w, s, y, [(r * 1.35, d0), (r * 1.35, d1 - .06), (r * 1.28, d1), (r * 1.05, d1 + .02), (r, d1 - .06)], 16, mat, age=.4, ash=0)
    g.scheibe(w, s, y, [(r, d1 - .06), (0, d1 - .06)], 16, 'GlasDach', **N0)
    for a in (0, 1):
        g.box(w, s - (r if a else .025), s + (r if a else .025), y - (.025 if a else r), y + (.025 if a else r), d1 - .06, d1 - .02, mat, faces='flrtb', age=.4, ash=0)
    g.scheibe(w, s, y + r * 1.55, [(r * .3, d1 - .12), (r * .2, d1 + .04), (0, d1 + .06)], 6, mat, age=.4, ash=0)


def firstgitter(g, a, b, y, step=.52):
    """Schmiedeeiserner Lilienkamm auf der Dachkante"""
    w = Wand([a, b])
    g.box(w, 0, w.L, y, y + .05, -.02, .02, 'Eisen', **N0)
    g.box(w, 0, w.L, y + .42, y + .45, -.012, .012, 'Eisen', **N0)
    vor = g.grp
    n = int(w.L / step)
    for i in range(n):
        s = w.L * (i + .5) / n
        hoch = i % 2 == 0
        g.grp = vor
        h = 1.15 if hoch else .80
        g.box(w, s - .014, s + .014, y, y + h, -.014, .014, 'Eisen', faces='flr', **N0)
        g.grp = 'nah'
        for q in (-1, 1):
            L = [(q * .02, h - .42), (q * .13, h - .30), (q * .10, h - .12), (q * .19, h - .06)] if hoch else [(q * .02, .10), (q * .18, .20), (q * .19, .34), (q * .06, .40)]
            pts = [w.xz(s + u, 0) for u, _ in L]
            g.tube('Eisen', [(p[0], y + v, p[1]) for p, (_, v) in zip(pts, L)], [.012, .02, .02, .008], 3, **N0)
        if hoch:
            g.scheibe(w, s, y + h - .02, [(.055, -.01), (0, .05)], 4, 'Eisen', **N0)
            g.scheibe(w, s, y + h - .02, [(.055, -.01), (.0, -.05)], 4, 'Eisen', **N0)
    g.grp = vor


def rankenfries(g, w, s0, s1, y0, y1, d=.0, mat='Gold'):
    """vergoldeter Zinkfries über dem Hauptgesims: Ranke zwischen zwei Leisten, Rosetten, Löwenköpfe"""
    g.box(w, s0, s1, y0, y1, -.35, d, mat, faces='ft', **N0)
    for y in (y0, y1 - .07):
        g.sweep(mat, w.teil(s0, s1, d), [(0, y), (.05, y), (.07, y + .035), (.05, y + .07), (0, y + .07)], caps=True, **N0)
    vor, L = g.grp, s1 - s0
    g.grp = 'nah'
    n = max(1, int(round(L / .62)))
    for i in range(n):
        a, b = s0 + L * i / n, s0 + L * (i + 1) / n
        q = 1 if i % 2 else -1
        m, h = (y0 + y1) / 2, (y1 - y0) * .26
        X = [w.xz(a + (b - a) * t, d + .035) for t in (0, .3, .62, .85, .62)]
        g.tube(mat, [(x[0], m + q * h * u, x[1]) for x, u in zip(X, (-.8, .3, .95, .1, -.35))], [.025, .034, .034, .028, .02], 4, **N0)
        g.scheibe(w, a + (b - a) * .62, m + q * h * .1, [(.085, d), (.07, d + .07), (0, d + .09)], 7, mat, **N0)
    for s in np.arange(s0 + L / 6, s1, L / 3):
        x, z = w.xz(s, d + .02)
        g.fig('loewe', x, y0 - .03, z, w.yaw(s), (y1 - y0) * 1.05, mat)
    g.grp = vor


def laufhund(g, w, s0, s1, y, h, d, alt=.7):
    """laufender Hund: Wellenband aus eingerollten Voluten"""
    vor = g.grp
    g.grp = 'nah'
    n = max(1, int(round((s1 - s0) / (h * 1.55))))
    L = (s1 - s0) / n
    for i in range(n):
        s = s0 + L * (i + .5)
        g.scheibe(w, s, y + h * .55, [(h * .42, d), (h * .42, d + .05), (h * .26, d + .05), (h * .22, d + .015), (h * .12, d + .02), (h * .10, d + .06), (0, d + .06)], 9, age=alt, ash=0)
        g.box(w, s - L * .5, s - h * .1, y, y + h * .26, d, d + .045, faces='ftl', age=alt, ash=0)
    g.grp = vor


# ---------------------------------------------------------------- Fassadenachsen
def achse_eg(g, w, m, d=0.0, br=2.3, rahmen=1.92, alt=.52, kopf=True, raum=0):
    """Erdgeschossachse: Stichbogenfenster in einer Werksteintafel mit seitlichen Leisten, Rosetten, Muschelschlussstein, gerader Verdachung"""
    g.raum = raum
    k = dict(age=alt, ash=0)
    t = d + .16
    o = fen(g, w, m, br, 7.0, 10.12, 'seg', .62, frame=[(.20, 0), (.20, .05), (.12, .08), (.05, .05), (0, .02)], cols=4, rows=4, bank=False, alt=alt, rise=.45, d=t, **GL)
    g.panel(w, m - rahmen, m + rahmen, 6.95, 11.0, [o], d=t, age=alt, ash=0)
    wangen(g, w, m - rahmen, m + rahmen, 6.95, 11.0, d, t, faces='lr', **k)
    for q in (-1, 1):
        x = m + q * (rahmen - .22)
        g.box(w, x - .16, x + .16, 7.05, 10.05, t, t + .09, faces='flrt', c=.02, **k)
        g.box(w, x - .22, x + .22, 10.05, 10.20, t, t + .15, c=.03, **k)
        g.scheibe(w, m + q * (rahmen - .34), 10.62, [(.17, t), (.16, t + .05), (.09, t + .03), (.05, t + .07), (0, t + .08)], 10, **k)
    # Verdachung und Muschelschlussstein
    g.sweep('Stone', kropf(w, [(m, 2 * rahmen + .1, t + .02)], m - rahmen - .05, m + rahmen + .05), [(0, 11.0), (.05, 11.02), (.06, 11.10), (.20, 11.14), (.20, 11.24), (.27, 11.30), (-.1, 11.36)], caps=True, age=alt + .25, ash=0)
    schlussstein(g, w, m, 10.50, 11.02, .58, .40, .16, alt + .3, d0=t)
    if kopf:
        for i in range(5):
            a = math.radians(30 + 30 * i)
            x, z = w.xz(m, t + .18)
            _, n = w.at(np.array([m]))
            aus, tw = np.array([n[0, 0], 0, n[0, 1]]), np.array([n[0, 1], 0, -n[0, 0]])
            g.leaf((x, 10.62, z), aus, tw * math.cos(a) + np.array([0, 1, 0]) * math.sin(a), .34, .17, .08, 'Stone', nu=3, nv=4, lobes=False, age=alt + .3, ash=0)
    # Brüstungsbank auf Konsolen
    g.sweep('Stone', w.teil(m - rahmen, m + rahmen), [(d, 6.42), (d + .22, 6.46), (d + .30, 6.62), (d + .42, 6.66), (d + .44, 6.86), (d + .38, 6.95), (d - .3, 7.0)], caps=True, age=alt + .3, ash=0)
    for q in (-1, 1):
        konsole(g, w, m + q * (rahmen - .32), 5.95, 6.44, .34, .34, age=alt + .3)
    return o


def achse_og(g, w, m, d=0.0, halb=2.085, sa=1.49, name='', alt=.36, raum=1):
    """Obergeschossachse: durchgehende Atelierverglasung, davor zwei ionische Säulen auf Postamenten, Architrav und Namenstafel"""
    g.raum = raum
    k = dict(age=alt, ash=0)
    o = Op(m, 2 * halb, 12.80, YG - .02, 'rect')
    g.fenster(w, o, .66, d=d, frame=None, cols=7, rows=4, bar=.045, rahmen=.08, glas='GlasHaus', holz='Eisen', **k)
    for q in (-1, 1):
        x = m + q * (halb + .19)
        g.box(w, x - .19, x + .19, 12.35, YG, d, d + .10, faces='flr', c=.02, **k)                 # Gewände
        g.box(w, x - .24, x + .24, YG - .30, YG - .16, d, d + .17, c=.03, **k)
        g.box(w, x - .24, x + .24, 12.55, 12.80, d, d + .16, c=.03, **k)
        x = m + q * sa
        g.box(w, x - .36, x + .36, 12.15, 13.02, d - .52, d + .20, c=.02, **k)                      # Säulenpostament
        g.box(w, x - .41, x + .41, 13.02, 13.14, d - .56, d + .25, c=.03, **k)
        ionisch(g, w, x, d - .16, .205, 13.14, YG, alt)
    # Bank zwischen den Postamenten
    g.box(w, m - halb, m + halb, 12.62, 12.80, d - .3, d + .12, c=.03, age=alt + .15, ash=0)
    # Architrav und Tafel
    a, b = m - halb - .40, m + halb + .40
    g.sweep('Stone', w.teil(a, b, d), [(.04, YG), (.10, YG), (.10, YG + .16), (.14, YG + .19), (.14, YG + .32), (.20, YG + .36), (.20, YG + .42), (.02, YG + .45)], caps=True, **k)
    if name:
        n = len(name)
        tafel(g, w, m, YG + .50, 3.25, .50, d + .05, name, alt=alt, hb=.56 if n < 14 else .50)
    return o


def pilaster_dunkel(g, w, s, br, p, d=0.0, alt=DUNKEL, post=True, y1=YG):
    """glatter Kolossalpilaster der Flügel mit Gurtstreifen und einfachem Kopfprofil auf breitem Postament"""
    k = dict(age=alt, ash=0)
    Q = lambda b, q: kropf(w, [(s, b, q)], s - b / 2 - .03, s + b / 2 + .03, d)
    if post:
        g.sweep('Stone', Q(br + .62, p + .24), [(.06, TER - .5), (.06, 5.05), (0, 5.15), (0, 7.42), (.05, 7.48), (.08, 7.62), (.08, 7.72), (-.3, 7.80)], age=alt, ash=0)
        g.sweep('Stone', Q(br, p), [(.16, 7.72), (.16, 7.92), (.09, 8.06), (.12, 8.14), (0, 8.22)], **k)
    g.sweep('Stone', Q(br, p), [(0, 8.2), (0, 13.75), (.035, 13.77), (.035, 13.86), (.0, 13.88), (0, 14.10), (.035, 14.12), (.035, 14.20), (0, 14.22), (0, y1 - .42)], age=alt, ash=.8)
    g.sweep('Stone', Q(br, p), [(0, y1 - .44), (.04, y1 - .42), (.04, y1 - .34), (.0, y1 - .32), (0, y1 - .18), (.07, y1 - .12), (.09, y1 - .02), (.09, y1)], age=alt - .35, ash=0)


def kolossal(g, w, s, d, r, y0, y1, alt=DUNKEL):
    """Kolossalsäule mit Kompositkapitell, unteres Drittel als verzierte Trommel"""
    k = dict(age=alt, ash=0)
    g.box(w, s - r * 1.42, s + r * 1.42, y0, y0 + .16, d - r * 1.42, d + r * 1.42, **k)
    g.column((s, d), r, y0 + .16, y1, w=w, hb=r * .85, hc=r * 2.35, segs=26, trommel=1.5, **k)
    y = y0 + .16 + r * .85
    h = (y1 - y0) * .30
    g.lathe('Stone', (s, d), [(r + .015, y + h), (r + .05, y + h + .03), (r + .05, y + h + .10), (r, y + h + .13)], 26, w=w, **k)
    vor = g.grp
    g.grp = 'nah'
    x, z = w.xz(s, d)
    for i in range(6):
        a = math.tau * i / 6
        c, q = math.cos(a), math.sin(a)
        for v, br, ho in ((.12, .30, .55), (.42, .34, .62), (.72, .26, .50)):
            o = (x + c * (r + .01), y + h * v, z + q * (r + .01))
            g.leaf(o, np.array([c, 0, q]), np.array([0, 1.0, 0]), ho, br, .05, 'Stone', nu=3, nv=5, lobes=True, **k)
    g.grp = vor


def bossenwand(g, w, s0, s1, y0, y1, ops, d=0.0, alt=.72):
    g.panel(w, s0, s1, y0, y1, ops, d=d, mat='Bossen', age=alt, ash=1.0)


# ---------------------------------------------------------------- Flügel
def fluegel(g, s0, s1, achsen, namen):
    w = W(s0, BF, s1, BF)
    L = w.L
    A = [a - s0 for a in achsen]
    eg, og, kel = [], [], []
    for m in A:
        eg.append(Op(m, 3.80, 6.95, 11.0, 'rect'))
        kel.append(fen(g, w, m, 1.25, 5.12, 5.72, 'seg', .4, frame=None, cols=2, rows=1, bank=False, alt=.8, rise=.12, glas='GlasDach', holz='Eisen', d=.18))
    for m, n in zip(A, namen):
        achse_eg(g, w, m)
        og.append(achse_og(g, w, m, name=n))
    # Sockel, Bossenstreifen, Brüstungszone, Wand hinter dem Gebälk
    g.panel(w, 0, L, TER - .6, 6.0, kel, d=.18, mat='Bossen', age=.88, ash=1.0)
    g.sweep('Stone', w.teil(0, L), [(.18, 5.98), (.24, 6.0), (.24, 6.12), (.0, 6.2)], age=.85, ash=0)
    bossenwand(g, w, 0, L, 6.1, 11.45, eg, alt=.80)
    g.sweep('Stone', w.teil(0, L), [(0, 11.42), (.05, 11.44), (.05, 11.78), (.16, 11.84), (.18, 11.98), (.10, 12.04), (0, 12.08)], age=.72, ash=0)
    laufhund(g, w, 0, L, 11.50, .26, .05)
    g.panel(w, 0, L, 12.05, YG, og, age=.45, ash=0)
    zw = [(a + b) / 2 for a, b in zip(A, A[1:])]
    for s in zw:
        pilaster_dunkel(g, w, s, 1.36, .30)
        g.box(w, s - .50, s + .50, 11.42, 12.10, .30, .44, c=.03, age=.8, ash=0)
    # Hauptgesims, über den Pilastern verkröpft
    kranz(g, kropf(w, [(s, 1.36, .30) for s in zw]), YG, alt=.55)
    # Attikastufe, Goldfries, Muschelaufsätze
    g.box(w, 0, L, YK, 19.18, -.75, -.02, faces='ft', age=.6, ash=0)
    kanten = [0] + zw + [L]
    for a, b in zip(kanten, kanten[1:]):
        rankenfries(g, w, a + (.62 if a else .05), b - (.62 if b < L else .05), 19.16, 19.70, -.12)
    for s in zw:
        muschelaufsatz(g, w, s, -.02, 19.02, 1.18, 1.85, .82)
        g.box(w, s - .66, s + .66, YK, 19.1, -.8, .30, faces='ftlr', age=.6, ash=0)
    # Mansarde
    f = Schraeg(P(s0, BF + .42), P(s1, BF + .42), 19.62, P(s0, BF + 2.35), P(s1, BF + 2.35), 23.02)
    f.flaeche(g, 'Schiefer', age=.45, ash=1.0)
    f.quader(g, 0, L, -.12, .22, 0, .05, 'ZinkDach', age=.5, ash=0)
    for m in A:
        f.dachfenster(g, m, 2.3, .85, 3.05)
    # Firstrolle, Gitter, flaches Zinkdach
    K = [P(s0, BF + 2.30), P(s1, BF + 2.30)]
    g.sweep('ZinkDach', K, [(.02, 22.90), (.10, 22.94), (.14, 23.04), (.10, 23.14), (0, 23.17), (-.25, 23.17)], age=.4, ash=0)
    firstgitter(g, K[0], K[1], 23.16)
    return w


def dach_hof(g, s0, s1, b1=BR, y1=22.35, gauben=(), rand=True):
    """hofseitige Dachhälfte: Zinkfläche mit leichtem Gefälle, Schiefermansarde mit Ochsenaugen"""
    g.dach('ZinkDach', [(*P(s0, BF + 2.2),)[0:1] + (23.12,) + (P(s0, BF + 2.2)[1],), (P(s1, BF + 2.2)[0], 23.12, P(s1, BF + 2.2)[1]),
                        (P(s1, b1 - 2.0)[0], y1, P(s1, b1 - 2.0)[1]), (P(s0, b1 - 2.0)[0], y1, P(s0, b1 - 2.0)[1])], age=.35, ash=1.0)
    f = Schraeg(P(s1, b1 - .35), P(s0, b1 - .35), 19.0, P(s1, b1 - 2.0), P(s0, b1 - 2.0), y1)
    f.flaeche(g, 'Schiefer', age=.45, ash=1.0)
    g.sweep('ZinkDach', [P(s1, b1 - 2.0), P(s0, b1 - 2.0)], [(.0, y1 - .10), (.10, y1 - .06), (.12, y1 + .04), (.04, y1 + .10), (-.2, y1 + .10)], age=.4, ash=0)
    w = W(s1, b1, s0, b1)
    for s in gauben:
        ochsenauge(g, w, s1 - s, 20.35, .36, -1.6, -.30)


# ---------------------------------------------------------------- Eckpavillon
def attikafigur(g, w, s, d, name, y=20.35, h=3.0, alt=None):
    x, z = w.xz(s, d)
    g.fig(name, x, y, z, w.yaw(s), h)


def pavillon(g, sp, aussen, namen, figuren, genius):
    """Eckpavillon ab s = sp; aussen: -1 Ostpavillon (freie Seite Osten), 1 Westpavillon (freie Seite Westen)"""
    wn, ww, ws, wo = seiten(sp, sp + PB, 0, PT)
    m = PB / 2
    S4 = (m - 4.62, m + 4.62)
    # --- Elbseite: Erd- und Obergeschoss
    kel = [fen(g, wn, m, 1.5, 5.12, 5.72, 'seg', .4, frame=None, cols=2, rows=1, bank=False, alt=.8, rise=.12, glas='GlasDach', holz='Eisen', d=.25)]
    g.panel(wn, 0, PB, TER - .6, 6.0, kel, d=.25, mat='Bossen', age=.9, ash=1.0)
    eg = Op(m, 3.84, 6.95, 11.0, 'rect')
    achse_eg(g, wn, m, br=2.4)
    og = achse_og(g, wn, m, halb=2.15, sa=1.68, name=namen[0])
    # panel kennt keine übereinanderliegenden Öffnungen: Wand in der Höhe teilen
    bossenwand(g, wn, 0, PB, 6.2, 11.4, [eg], alt=.80)
    bossenwand(g, wn, 0, PB, 11.4, YG, [Op(m, 5.1, 11.4, YG, 'rect')], alt=.80)
    g.panel(wn, m - 2.55, m + 2.55, 12.05, YG, [og], age=.42, ash=0)
    g.sweep('Stone', wn.teil(m - 2.55, m + 2.55), [(0, 11.38), (.05, 11.44), (.05, 11.78), (.16, 11.84), (.18, 11.98), (.10, 12.04), (0, 12.08)], caps=True, age=.72, ash=0)
    laufhund(g, wn, m - 2.5, m + 2.5, 11.50, .26, .05)
    DS, RS = .80, .46
    for s in S4:
        # Postament, Rücklagepilaster, Säule
        g.sweep('Stone', kropf(wn, [(s, 2.05, DS + .66)], s - 1.03, s + 1.03), [(.07, TER - .5), (.07, 5.10), (0, 5.22), (0, 7.30), (.05, 7.36), (.09, 7.52), (.09, 7.62), (0, 7.66)], age=.93, ash=.6)
        kappe(g, kropf(wn, [(s, 2.05, DS + .66)], s - 1.03, s + 1.03), 7.655, age=.93, ash=0)
        g.pilaster(wn, s, 1.10, .20, 7.68, YG, hb=.45, hc=1.10, age=.85, ash=.8)
        kolossal(g, wn, s, DS, RS, 7.68, YG)
    vor = [(s, 1.42, DS + RS * .90) for s in S4]
    kranz(g, kropf(wn, vor) + ww.teil(0, ww.L)[1:] + ws.teil(0, ws.L)[1:-1] + wo.teil(0, wo.L)[:-1], YG, alt=.55, closed=True)
    gebaelkkopf(g, wn, vor, YG)
    # --- Attikageschoss
    ya = YK + .06
    F = .30                                         # Rücksprung der Attikawand hinter die Bezugsflucht
    an, aw, as_, ao = seiten(sp + F, sp + PB - F, F, PT - F)
    ma = an.L / 2
    bo = Op(ma, 3.80, 19.55, 22.20, 'arch')
    g.raum = 1
    g.fenster(an, bo, .75, d=0, frame=None, cols=6, rows=5, bar=.045, rahmen=.09, glas='GlasHaus', holz='Eisen', age=.5, ash=0)
    g.panel(an, 0, an.L, ya, 25.4, [bo], age=.78, ash=0)
    # Archivolte mit Kämpfern
    n = 25
    au = [(bo.c - 1.90 * math.cos(math.pi * i / (n - 1)), 22.2 + 1.90 * math.sin(math.pi * i / (n - 1))) for i in range(n)]
    g.sweep('Stone', au, [(.52, 0), (.52, .16), (.44, .22), (.34, .20), (.30, .13), (.16, .13), (.12, .08), (.03, .08), (0, 0)], w=an, plane='v', age=.55, ash=0)
    for q in (-1, 1):
        x = ma + q * 2.22
        g.box(an, x - .32, x + .32, ya, 22.0, 0, .14, faces='flr', c=.02, age=.8, ash=0)
        g.box(an, x - .42, x + .42, 21.98, 22.22, 0, .26, c=.04, age=.6, ash=0)
        # Zwickelrelief: Akanthus und Früchte
        for (a, b), r in (((1.1, 24.35), .5), ((1.9, 23.9), .45), ((2.35, 23.1), .38)):
            akanthus_(g, an, [(ma + q * .45, 24.75), (ma + q * a, b + .15), (ma + q * (a + .35), b - .25)], .10, .03, r, .06, alt=.92, n=6)
        g.scheibe(an, ma + q * 1.95, 24.35, [(.34, 0), (.26, .16), (0, .22)], 9, age=.92, ash=0)
    x, z = an.xz(ma, .24)
    schlussstein(g, an, ma, 23.95, 25.15, .75, .50, .34, .92)
    g.fig('maske', x + an.n[0][0] * .15, 24.35, z + an.n[0][1] * .15, an.yaw(ma), .80)
    # Pfeiler mit Figuren davor
    SP = (ma - 4.62, ma + 4.62)
    for i, s in enumerate(SP):
        aus = -1 if i == 0 else 1
        g.sweep('Stone', kropf(an, [(s, 2.55, .55)], s - 1.28, s + 1.28), [(.10, ya), (.10, 19.35), (.02, 19.48), (0, 19.5), (0, 24.30)], age=.70, ash=.7)
        for q in (-1, 1):
            g.box(an, s + q * .92 - .26, s + q * .92 + .26, 19.95, 24.0, .55, .67, faces='flrt', c=.02, age=.62, ash=0)
            g.box(an, s + q * .92 - .33, s + q * .92 + .33, 23.98, 24.2, .5, .76, c=.04, age=.6, ash=0)
        g.sweep('Stone', kropf(an, [(s, 1.50, 1.42)], s - .751, s + .751), [(.06, ya), (.06, 19.15), (0, 19.22), (0, 20.02), (.07, 20.08), (.10, 20.22), (.10, 20.30), (0, 20.34)], caps=True, age=.85, ash=0)
        kappe(g, kropf(an, [(s, 1.50, 1.42)], s - .751, s + .751), 20.335, age=.85, ash=0)
        attikafigur(g, an, s, .98, figuren[i])
    # Seitenwände des Attikageschosses
    freie = aw if aussen > 0 else ao
    for w_ in (aw, ao):
        c = w_.L / 2
        ops = []
        if w_ is freie:
            for q in (-1, 1):
                ops.append(fen(g, w_, c + q * .58, .92, 20.45, 22.35, 'rect', .30, frame=None, cols=2, rows=2, bank=False, alt=.35))
            k = dict(age=.35, ash=0)
            for x_, b_ in ((-1.22, .18), (0, .12), (1.22, .18)):
                g.box(w_, c + x_ - b_, c + x_ + b_, 20.4, 22.42, 0, .13, faces='flr', c=.02, **k)
            g.box(w_, c - 1.55, c + 1.55, 20.12, 20.42, 0, .22, c=.04, **k)
            g.sweep('Stone', kropf(w_, [(c, 3.0, .10)], c - 1.5, c + 1.5), [(0, 22.40), (.04, 22.42), (.04, 22.68), (.10, 22.74), (.24, 22.78), (.26, 22.90), (.0, 22.95)], caps=True, **k)
            haube(g, w_, c, 22.92, 3.45, 'drei', rise=.85, dick=.22, aus=.32, age=.45)
            giebelfeld(g, w_, c, 22.95, 3.1, .74, .10, .3)
            for q in (-1, 1):
                konsole(g, w_, c + q * 1.22, 22.05, 22.72, .26, .22, age=.4)
                medaillon_gross(g, w_, c + q * 5.45, 22.85, .72, .0, .55)
            # Felderrahmen
            for a, b in ((c - 7.05, c - 6.85), (c - 4.15, c - 1.95), (c + 1.95, c + 4.15), (c + 6.85, c + 7.05)):
                if b - a > .5:
                    g.sweep('Stone', [(a, 19.9), (a, 24.0), (b, 24.0), (b, 19.9)], [(0, 0), (.02, .05), (.10, .05), (.13, 0)], w=w_, plane='v', closed=True, age=.3, ash=0)
        g.panel(w_, 0, w_.L, ya, 24.32, ops, age=.30, ash=.5)
        for s in (.75, w_.L - .75):
            g.box(w_, s - .75, s + .75, ya, 24.3, 0, .12, faces='flr', c=.02, age=.42, ash=.6)
    # Rückseite: Ziegel mit drei Rundbogenfenstern
    ops = [fen(g, as_, as_.L / 2 + q * 3.3, 1.25, 20.1, 21.9, 'arch', .35, frame=RO, cols=2, rows=3, bank=True, alt=.4) for q in (-1, 0, 1)]
    g.panel(as_, 0, as_.L, ya, 25.4, ops, mat='Ziegel', age=.4, ash=1.0)
    for s in (.6, as_.L - .6):
        g.box(as_, s - .6, s + .6, ya, 24.4, 0, .10, faces='flr', age=.45, ash=.5)
    g.sweep('Stone', as_.teil(1.2, as_.L - 1.2), [(0, 21.75), (.07, 21.78), (.07, 21.95), (0, 21.98)], age=.4, ash=0)
    # Traufgesims: seitlich waagerecht, vorn und hinten als flacher Giebel hochgezogen
    y = 24.30
    PR = [(0, 0), (.06, .02), (.06, .20), (.12, .26), (.12, .46), (.42, .50), (.44, .62), (.52, .70), (.58, .86), (.60, .96), (.55, 1.0), (-.35, 1.06)]
    pn = kropf(an, [(s, 2.55, .55) for s in SP])
    hinten = as_.teil(0, as_.L)
    # Pfeilerköpfe und Seiten
    li, re = SP[0] + 1.275, SP[1] - 1.275
    zug = kropf(an, [(SP[1], 2.55, .55)], re, an.L) + aw.teil(0, aw.L)[1:] + as_.teil(0, 1.6)[1:]
    zug2 = as_.teil(as_.L - 1.6, as_.L) + ao.teil(0, ao.L)[1:] + kropf(an, [(SP[0], 2.55, .55)], 0, li)[1:]
    for z_ in (zug, zug2):
        g.sweep('Stone', z_, [(a, y + b) for a, b in PR], caps=True, age=.62, ash=0)
        modillons(g, z_, y + .26, y + .49, .10, .38, .52, .20, .6)
    for w_, a, b, dd, hoch in ((an, li, re, .0, 1.30), (as_, 1.6, as_.L - 1.6, 0, 1.05)):
        c = (a + b) / 2
        pf = [(a - .05, y), (c - .62, y + hoch), (c + .62, y + hoch), (b + .05, y)]
        g.sweep('Stone', pf, [(b_, a_ + dd) for a_, b_ in reversed(PR[:-1])] + [(0, dd)], w=w_, plane='v', caps=True, age=.62, ash=0)
        V = [(a, y - .4), (a, y + .5), (c - .62, y + hoch + .5), (c + .62, y + hoch + .5), (b, y + .5), (b, y - .4)]
        VV, NN = w_.map(np.array([q[0] for q in V]), np.array([q[1] for q in V]), np.full(6, dd), np.repeat([[0, 0, 1.0]], 6, 0))
        g.add('Stone' if w_ is an else 'Ziegel', VV, NN, np.array(V), [(0, 1, 5), (1, 4, 5), (1, 2, 4), (2, 3, 4)], age=.85 if w_ is an else .4, ash=0 if w_ is an else 1.0)
        # Giebelsockel mit Voluten
        g.sweep('Stone', kropf(w_, [(c, 1.55, .45)], c - .78, c + .78), [(.04, y + hoch + .95), (.04, y + hoch + 1.12), (0, y + hoch + 1.18), (0, y + hoch + 2.0), (.08, y + hoch + 2.1), (.12, y + hoch + 2.28), (-.75, y + hoch + 2.34)], age=.5, ash=0)
        schacht(g, w_, c - .775, c + .775, y + hoch + .95, y + hoch + 2.33, -.75, .44, age=.5, ash=0)
        for q in (-1, 1):
            volutenbock(g, w_, c + q * .80, y + hoch + 1.0, .95, .85, q, .30, .62)
        if w_ is an:
            x, z = w_.xz(c, -.12)
            g.fig(genius, x, y + hoch + 2.32, z, w_.yaw(c), 3.05, 'Gold')
    for s in SP:
        x, z = an.xz(s, .10)
        g.fig('kopfaufsatz', x, y + 1.0, z, an.yaw(s), 2.05)
    # Zinkdach mit Laterne
    I = .10
    E = [(sp + F + I, F + I), (sp + PB - F - I, F + I), (sp + PB - F - I, PT - F - I), (sp + F + I, PT - F - I)]
    # Stirn unter der hochgezogenen Dachkante der beiden Giebelseiten: Das Dach steigt früher an als das Kranzgesims davor
    for a, b in ((0, 1), (2, 3)):
        A_, B_, sm = E[a], E[b], sp + PB / 2
        s_ = 1 if a == 0 else -1
        X = [(A_, y + .5), (A_, y + 1.02), ((sm - .7 * s_, A_[1]), y + 2.24), ((sm + .7 * s_, A_[1]), y + 2.24), (B_, y + 1.02), (B_, y + .5)]
        n_ = np.array(P(0, -s_)) - np.array(P(0, 0))
        g.poly('ZinkDach', [(P(*p)[0], h_, P(*p)[1]) for p, h_ in X], n=(n_[0], 0, n_[1]), age=.45, ash=0)
    c, bm, lx, lz = sp + PB / 2, PT / 2 + .2, 1.75, 2.75
    La = [(c - lx, bm - lz), (c + lx, bm - lz), (c + lx, bm + lz), (c - lx, bm + lz)]
    q3 = lambda p, y_: (P(*p)[0], y_, P(*p)[1])
    for i in range(4):
        j = (i + 1) % 4
        if i % 2 == 0:                              # Giebelseiten: Grat in der Mitte
            sm = sp + PB / 2
            be = E[i][1]
            Ed = [(E[i], y + 1.03), ((sm - .7 * (1 if i == 0 else -1), be), y + 2.25), ((sm + .7 * (1 if i == 0 else -1), be), y + 2.25), (E[j], y + 1.03)]
            La_ = [La[i], ((La[i][0] + sm) / 2, La[i][1]), ((La[j][0] + sm) / 2, La[i][1]), La[j]]
            for a in range(3):
                g.dach('ZinkDach', [q3(*Ed[a]), q3(*Ed[a + 1]), q3(La_[a + 1], y + 3.25), q3(La_[a], y + 3.25)], age=.35, ash=1.0)
        else:
            g.dach('ZinkDach', [q3(E[i], y + 1.03), q3(E[j], y + 1.03), q3(La[j], y + 3.25), q3(La[i], y + 3.25)], age=.35, ash=1.0)
    laterne(g, La, y + 3.15, y + 5.05)
    # --- untere Seitenwände
    freie = ww if aussen > 0 else wo
    innen = wo if aussen > 0 else ww
    # freie Seite: Bossen an den Ecken, dazwischen helles glattes Feld mit Rundbogenfenster
    c = freie.L / 2
    vorn_ = 0 if aussen > 0 else freie.L            # Lauflänge der Elbecke
    of = fen(g, freie, c, 1.55, 13.0, 15.3, 'arch', .45, frame=FT, cols=2, rows=3, bank=True, alt=.35)
    schlussstein(g, freie, c, 16.05, 16.65, .55, .38, .2, .35)
    y0 = TER - .6
    k3, k4 = c - 4.4, c + 4.4
    g.panel(freie, 0, freie.L, HOF - 2.0, y0, [], mat='Bossen', age=.88, ash=1.0)                  # Unterbau: die Gasse liegt fünf Meter unter der Terrasse
    bossenwand(g, freie, 0, k3, y0, YG, [], alt=.80)
    bossenwand(g, freie, k4, freie.L, y0, YG, [], alt=.80)
    bossenwand(g, freie, k3, k4, y0, 11.4, [], alt=.62)
    g.panel(freie, k3, k4, 11.4, YG, [of], d=-.04, age=.22, ash=.55)
    g.sweep('Stone', [(k3, 11.45), (k3, YG - .1), (k4, YG - .1), (k4, 11.45)], [(0, -.04), (.02, .04), (.12, .04), (.16, -.04)], w=freie, plane='v', closed=True, age=.3, ash=0)
    # Sockel um beide Ecken der Elbseite: sonst klafft neben dem vorgezogenen Sockelfeld der Front ein Spalt
    bo, bw = (PT, BF + .1) if aussen < 0 else (BF + .1, PT)
    g.sweep('Stone', [P(sp, bo), P(sp, -.25)], [(0, y0), (.25, y0), (.25, 5.985), (0, 5.99)], caps=True, age=.88, ash=.7)
    g.sweep('Stone', [P(sp + PB, -.25), P(sp + PB, bw)], [(0, y0), (.25, y0), (.25, 5.985), (0, 5.99)], caps=True, age=.88, ash=.7)
    g.sweep('Stone', [P(sp, bo), P(sp, 0), P(sp + PB, 0), P(sp + PB, bw)], [(0, 5.975), (.25, 5.98), (.32, 6.0), (.32, 6.14), (0, 6.24)], caps=True, age=.88, ash=0)
    # innere Seite: nur das Stück vor der Flügelflucht ist sichtbar
    if aussen > 0:
        bossenwand(g, innen, innen.L - BF - .3, innen.L, y0, YG, [], alt=.80)
    else:
        bossenwand(g, innen, 0, BF + .3, y0, YG, [], alt=.80)
    # zum Hof springt der Pavillon 70 cm vor die Flügel
    a, b = (0, PT - BR + .3) if aussen > 0 else (BR - .3, PT)
    ziegelwand(g, innen, a, b, [], ecken=False)
    # Hofseite: Ziegel, je Geschoss drei Fenster
    ops = [fen(g, ws, m + q * 3.4, 1.45, 12.7, 15.0, 'arch', .4, frame=RO, cols=2, rows=3, bank=True, alt=.4) for q in (-1, 0, 1)]
    ops += [fen(g, ws, m + q * 3.4, 1.45, 7.0, 9.6, 'arch', .4, frame=RO, cols=2, rows=3, bank=True, alt=.4) for q in (-1, 0, 1)]
    ops += [fen(g, ws, m + q * 3.4, 1.35, 1.2, 3.4, 'seg', .4, frame=RO, cols=2, rows=2, bank=True, alt=.5, rise=.25) for q in (-1, 0, 1)]
    ziegelwand(g, ws, 0, ws.L, ops)
    g.kol(ring(sp, sp + PB, 0, PT), TER - 7, 25.3)
    for s in S4:
        g.kol([wn.xz(s - 1.03, DS + .66), wn.xz(s + 1.03, DS + .66), wn.xz(s + 1.03, 0), wn.xz(s - 1.03, 0)], TER - 1, 7.7)


def volutenbock(g, w, s, y, br, h, q, d0, d1):
    """seitlich angelehnte Volute neben einem Aufsatz; q = 1 rechts, -1 links"""
    pts = [(s, y), (s + q * br, y), (s + q * br * .92, y + h * .20), (s + q * br * .55, y + h * .26), (s + q * br * .25, y + h * .55), (s, y + h)]
    if q > 0:
        pts = pts[::-1]
    g.sweep('Stone', pts, [(0, d0 - .3), (0, d1 - .04), (-.04, d1)], w=w, plane='v', closed=True, age=.6, ash=0)
    V, N = w.map(np.array([a for a, _ in pts]), np.array([b for _, b in pts]), np.full(len(pts), d1), np.repeat([[0, 0, 1.0]], len(pts), 0))
    k = 0 if q < 0 else len(pts) - 1                # Fächer ab dem inneren Fußpunkt
    f = [(k, i, i + 1) for i in range(len(pts) - 1) if k not in (i, i + 1)]
    f = [t if np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]) @ N[0] > 0 else (t[0], t[2], t[1]) for t in f]
    g.add('Stone', V, N, np.array(pts), f, age=.6, ash=0)
    g.scheibe(w, s + q * br * .74, y + h * .20, [(h * .22, d0), (h * .22, d1 + .05), (h * .12, d1 + .03), (h * .08, d1 + .08), (0, d1 + .09)], 12, age=.6, ash=0)


def laterne(g, R, y0, y1):
    """verglaster Dachaufsatz mit Zinkgesims, flachem Walmdach und vier Knäufen"""
    Q = [P(*p) for p in R]
    n = len(Q)
    for i in range(n):
        w = Wand([Q[i], Q[(i + 1) % n]])
        g.box(w, 0, w.L, y0 - .4, y0 + .35, -.1, .06, 'ZinkDach', faces='ft', age=.4, ash=0)
        g.rect(w, .1, w.L - .1, y0 + .3, y1 - .3, -.08, 'GlasDach', **N0)
        m = max(3, int(round(w.L / .62)))
        for j in range(m + 1):
            s = w.L * j / m
            b = .13 if j in (0, m) else .035
            g.box(w, max(0, s - b), min(w.L, s + b), y0 + .3, y1 - .3, -.08, .05 if b > .1 else 0, 'ZinkDach', faces='flr', age=.4, ash=0)
    g.sweep('ZinkDach', Q, [(0, y1 - .35), (.05, y1 - .33), (.05, y1 - .20), (.22, y1 - .14), (.24, y1 - .02), (.30, y1 + .04), (-.2, y1 + .10)], closed=True, age=.4, ash=0)
    s0, s1, b0, b1 = R[0][0], R[1][0], R[0][1], R[2][1]
    e, h = (s1 - s0) / 2, y1 + .95
    A = [(s0 - .05, b0 - .05), (s1 + .05, b0 - .05), (s1 + .05, b1 + .05), (s0 - .05, b1 + .05)]
    q3 = lambda p, y: (P(*p)[0], y, P(*p)[1])
    F0, F1 = ((s0 + s1) / 2, b0 + e), ((s0 + s1) / 2, b1 - e)
    k = dict(age=.35, ash=1.0)
    g.dach('ZinkDach', [q3(A[0], y1 + .08), q3(A[1], y1 + .08), q3(F0, h)], **k)
    g.dach('ZinkDach', [q3(A[1], y1 + .08), q3(A[2], y1 + .08), q3(F1, h), q3(F0, h)], **k)
    g.dach('ZinkDach', [q3(A[2], y1 + .08), q3(A[3], y1 + .08), q3(F1, h)], **k)
    g.dach('ZinkDach', [q3(A[3], y1 + .08), q3(A[0], y1 + .08), q3(F0, h), q3(F1, h)], **k)
    for f in (F0, F1):
        g.lathe('ZinkDach', P(*f), [(.10, h - .1), (.12, h + .1), (.05, h + .18), (.15, h + .34), (.09, h + .48), (.02, h + .85), (0, h + .9)], 8, age=.4, ash=0)


# ---------------------------------------------------------------- Mittelbau
def mittelbau(g):
    BV, BH = -1.07, 5.05
    wn, ww, ws, wo = seiten(M0, M1, BV, BH)
    L, m = wn.L, MA - M0
    y0 = TER - .6
    # Portal
    tb = 2.72
    tuer_ = Op(m, tb, TER + .28, 8.94, 'arch')
    k = dict(age=.55, ash=0)
    fo = [(.02, 0), (.02, .06), (.0, .06)]
    g.fenster(wn, tuer_, .95, frame=None, cols=1, rows=1, bar=.0, rahmen=.10, glas='TuerDunkel', holz='Tuer', sill=False, age=.5, ash=0)
    portalfluegel(g, wn, m, tb, TER + .28, 8.94, -.95)
    og = Op(m, 5.2, 12.72, 16.62, 'rect')
    g.raum = 1
    g.fenster(wn, og, .85, frame=[(.30, 0), (.30, .10), (.22, .14), (.06, .10), (0, .04)], cols=9, rows=4, bar=.045, rahmen=.08, glas='GlasHaus', holz='Rahmen', age=.35, ash=0)
    g.panel(wn, 0, L, y0, 11.4, [tuer_], age=.62, ash=.7)
    g.panel(wn, 0, L, 11.4, YG, [og], age=.42, ash=.4)
    for q in (-1, 1):                               # zwei ionische Säulen im dreiteiligen Fenster
        x = m + q * 1.02
        g.box(wn, x - .34, x + .34, 11.95, 12.95, -.62, .16, c=.02, age=.35, ash=0)
        g.box(wn, x - .39, x + .39, 12.95, 13.07, -.66, .20, c=.03, age=.35, ash=0)
        ionisch(g, wn, x, -.24, .215, 13.07, 16.62, .3)
        x = m + q * 2.98
        g.box(wn, x - .34, x + .34, 11.95, YG, 0, .16, faces='flr', c=.02, age=.35, ash=0)
    g.sweep('Stone', kropf(wn, [(m, 6.7, .16)], m - 3.4, m + 3.4), [(0, 11.35), (.05, 11.40), (.05, 11.72), (.16, 11.80), (.18, 11.93), (0, 11.98)], caps=True, age=.62, ash=0)
    # Archivolte mit Kopf, Rahmenstreifen, Genien in den Zwickeln
    n = 25
    bogen_ = [(m - tb / 2, TER + .3)] + [(m - tb / 2 * math.cos(math.pi * i / (n - 1)), 8.94 + tb / 2 * math.sin(math.pi * i / (n - 1))) for i in range(n)] + [(m + tb / 2, TER + .3)]
    g.sweep('Stone', bogen_, [(.78, 0), (.78, .20), (.68, .28), (.54, .26), (.50, .16), (.20, .16), (.16, .24), (.05, .22), (0, .06), (0, -.2)], w=wn, plane='v', caps=True, age=.55, ash=0)
    vor = g.grp
    g.grp = 'nah'
    for i in range(23):                             # Blattwerk auf der Archivolte
        a = math.pi * (i + .5) / 23
        s, y = m - (tb / 2 + .35) * math.cos(a), 8.94 + (tb / 2 + .35) * math.sin(a)
        g.scheibe(wn, s, y, [(.13, .14), (.10, .24), (.04, .21), (0, .26)], 7, age=.7, ash=0)
    for q in (-1, 1):
        for y in np.arange(5.6, 8.9, .42):
            g.scheibe(wn, m + q * (tb / 2 + .35), y, [(.13, .14), (.10, .24), (.04, .21), (0, .26)], 7, age=.7, ash=0)
    g.grp = vor
    for q, nm in ((-1, 'zwickel_l'), (1, 'zwickel_r')):
        x, z = wn.xz(m + q * 2.05, .06)
        g.fig(nm, x, 9.05, z, wn.yaw(m), 2.25)
    schlussstein(g, wn, m, 10.2, 11.42, .95, .62, .42, .8)
    x, z = wn.xz(m, .52)
    g.fig('maske', x, 10.42, z, wn.yaw(m), .95)
    for q in (-1, 1):                               # Rahmenpilaster des Portals
        x = m + q * 2.92
        g.box(wn, x - .24, x + .24, TER, 11.3, 0, .16, faces='flr', c=.02, age=.6, ash=.4)
        g.box(wn, x - .30, x + .30, TER, 5.5, 0, .24, faces='flrt', c=.03, age=.8, ash=0)
    # Säulenpaare
    PV, RS = 2.55, .50
    paare = (m - 4.88, m + 4.88)
    for p in paare:
        g.sweep('Stone', kropf(wn, [(p, 3.42, PV)], p - 1.72, p + 1.72), [(.10, y0), (.10, 5.15), (.02, 5.30), (0, 5.32), (0, 7.62), (.05, 7.70), (.12, 7.86), (.12, 8.05), (0, 8.10)], age=.92, ash=.6)
        kappe(g, kropf(wn, [(p, 3.42, PV)], p - 1.72, p + 1.72), 8.095, age=.92, ash=0)
        for x in (p - .775, p + .775):
            g.pilaster(wn, x, 1.06, .22, 8.1, YG - .25, hb=.5, hc=1.15, age=.80, ash=.7)
            kolossal(g, wn, x, 1.45, RS, 8.1, YG - .25)
            # Relieffelder am Postament
            g.sweep('Stone', [(x - .52, 5.7), (x - .52, 7.3), (x + .52, 7.3), (x + .52, 5.7)], [(0, PV), (.02, PV + .05), (.09, PV + .05), (.11, PV)], w=wn, plane='v', closed=True, age=.9, ash=0)
    kp = [(p, 2.72, 2.05) for p in paare]
    R0 = kropf(wn, kp)
    kranz(g, R0 + ww.teil(0, ww.L)[1:] + ws.teil(0, ws.L)[1:-1] + wo.teil(0, wo.L)[:-1], YG - .25, alt=.50, k=1.06, closed=True)
    # Unterseite der Gebälkblöcke
    for p in paare:
        q = [wn.xz(p + a, b) for a, b in ((-1.36, 0), (1.36, 0), (1.36, 2.05), (-1.36, 2.05))]
        g.poly('Stone', [(x, YG - .24, z) for x, z in q], n=(0, -1, 0), age=.7, ash=0)
        g.poly('Stone', [(x, 18.80, z) for x, z in q], n=(0, 1, 0), age=.7, ash=0)
    # Attika
    F = .55
    an, aw, as_, ao = seiten(M0 + F, M1 - F, BV + F, BH)
    ma, yb = an.L / 2, 18.78
    for w_ in (an, aw, ao):
        g.panel(w_, 0, w_.L, yb, 23.3, [], age=.50, ash=.5)
    pp = [(ma + q * 4.70, 2.75, .55) for q in (-1, 1)]
    R1 = kropf(an, pp) + aw.teil(0, aw.L)[1:]
    R1 = R1 + as_.teil(0, as_.L)[1:-1] + ao.teil(0, ao.L)[:-1]
    g.sweep('Stone', R1, [(.12, yb), (.12, 19.35), (.03, 19.50), (0, 19.52), (0, 22.70), (.05, 22.74), (.05, 22.95), (.10, 23.0), (.34, 23.10), (.36, 23.26), (.46, 23.42), (.48, 23.55), (.30, 23.62), (-.3, 23.66), (-.34, 23.64), (-.34, 21.8)], closed=True, age=.52, ash=0)
    g.sweep('Stone', kropf(an, [(q[0], 3.0, .75) for q in pp], 0, an.L), [(-.35, 23.60), (-.10, 23.62), (-.10, 24.10), (-.02, 24.16), (-.02, 24.28), (-1.6, 24.30)], caps=True, age=.55, ash=0)
    # seitliche Felder
    for w_ in (aw, ao):
        c = w_.L / 2 + (.2 if w_ is aw else -.2)
        g.sweep('Stone', [(c - 1.9, 19.9), (c - 1.9, 22.4), (c + 1.9, 22.4), (c + 1.9, 19.9)], [(0, 0), (.02, .06), (.12, .06), (.16, 0)], w=w_, plane='v', closed=True, age=.4, ash=0)
        g.sweep('Stone', [(c - .6, 20.3), (c - .6, 22.0), (c + .6, 22.0), (c + .6, 20.3)], [(0, 0), (.02, .09), (.14, .09), (.18, 0)], w=w_, plane='v', closed=True, age=.4, ash=0)
    # Inschrift, Löwenmaske, Kartusche
    tf = .30
    g.box(an, ma - 3.25, ma + 3.25, 20.72, 22.62, 0, tf, c=.03, age=.45, ash=0)
    g.sweep('Stone', [(ma - 3.0, 20.95), (ma - 3.0, 22.42), (ma + 3.0, 22.42), (ma + 3.0, 20.95)], [(.10, tf), (.10, tf + .08), (.03, tf + .10), (0, tf + .03)], w=an, plane='v', closed=True, age=.4, ash=0)
    g.rect(an, ma - 3.0, ma + 3.0, 20.95, 22.42, tf + .03, 'TafelRot', **N0)
    schrift(g, an, ma - 1.52, 21.78, .40, 'STAATLICHE', tf + .045)
    schrift(g, an, ma + 1.48, 21.78, .40, 'AKADEMIE', tf + .045)
    schrift(g, an, ma, 21.16, .34, 'DER BILDENDEN KUENSTE', tf + .045)
    x, z = an.xz(ma, .62)
    g.fig('kartusche_ak', x, 22.35, z, an.yaw(ma), 3.9, 'Kuppel')
    g.fig('kartusche_gold', x, 22.35, z, an.yaw(ma), 3.9, 'Gold')
    x, z = an.xz(ma, .10)
    g.fig('loewe', x, 19.75, z, an.yaw(ma), .95)
    for q in (-1, 1):
        akanthus_(g, an, [(ma + q * .4, 20.15), (ma + q * 1.1, 20.35), (ma + q * 1.9, 20.10)], .09, .03, .42, .05, alt=.85, n=6)
    # Putten auf den Gebälkblöcken, Standfiguren auf der Attika
    for i, x_ in enumerate((-5.62, -4.12, 4.12, 5.62)):
        s = m + x_
        g.sweep('Stone', kropf(wn, [(s, 1.18, 2.0)], s - .6, s + .6), [(.05, 18.7), (.05, 19.0), (0, 19.05), (0, 19.62), (.07, 19.68), (.07, 19.80), (0, 19.82)], age=.7, ash=0)
        kappe(g, kropf(wn, [(s, 1.18, 2.0)], s - .6, s + .6), 19.815, age=.7, ash=0)
        x, z = wn.xz(s, 1.42)
        g.fig(('fluegelknabe_a', 'fluegelknabe_b')[i % 2], x, 19.82, z, wn.yaw(s) + (.25 if i % 2 else -.25), 2.55)
        x, z = an.xz(ma + x_ * .985, .10)
        g.fig(('heil_c', 'heil_f', 'heil_b', 'juengling')[i], x, 24.28, z, an.yaw(ma), 3.15)
    # Seitenwände unten
    for w_, a, b in ((ww, 0, BF - BV + .2), (wo, wo.L - (BF - BV) - .2, wo.L)):
        g.panel(w_, a, b, y0, YG, [], age=.60, ash=.9)
    g.kol(ring(M0, M1, BV, BH), TER - 7, 24.2)
    for p in paare:
        g.kol([wn.xz(p - 1.7, PV), wn.xz(p + 1.7, PV), wn.xz(p + 1.7, 0), wn.xz(p - 1.7, 0)], TER - 1, 18.8)
    treppchen(g, wn, m, tb)
    kuppel(g)


def treppchen(g, w, m, tb):
    """Stufe und Schwelle vor dem Portal"""
    for h, d, b in ((TER + .28, .75, 2.4), (TER + .14, 1.10, 2.75)):
        g.box(w, m - b, m + b, TER - .3, h, -.96, d, 'Granit', faces='flrt', **N0)
    g.kol([w.xz(m - 2.75, 1.1), w.xz(m + 2.75, 1.1), w.xz(m + 2.75, -.9), w.xz(m - 2.75, -.9)], TER - .3, TER + .2)


def portalfluegel(g, w, m, br, y0, y1, d):
    """zweiflügelige Eichentür mit ovalen Fenstern, darüber Kämpfer und strahlenförmiges Oberlicht"""
    k = dict(age=.4, ash=0)
    yk = y1 - .55
    g.rect(w, m - br / 2, m + br / 2, y0, yk, d + .02, 'Tuer', **k)
    g.box(w, m - br / 2, m + br / 2, yk - .02, yk + .22, d, d + .20, 'Tuer', c=.03, **k)
    for q in (-1, 1):
        c = m + q * br / 4
        g.box(w, c - br / 4 + .05, c + br / 4 - .02, y0 + .05, yk - .04, d + .02, d + .08, 'Tuer', c=.02, **k)
        g.sweep('Tuer', oval_(c, y0 + 2.45, .33, .62), [(.10, d + .08), (.08, d + .14), (0, d + .12), (0, d + .06)], w=w, plane='v', closed=True, **k)
        g.scheibe(w, c, y0 + 2.45, [(.33, d + .085), (0, d + .085)], 18, 'GlasDach', sq=(1, 1.88), **N0)
        for a, b in ((.25, .95), (1.05, 1.55)):
            g.sweep('Tuer', [(c - .42, y0 + a), (c - .42, y0 + b), (c + .42, y0 + b), (c + .42, y0 + a)], [(0, d + .08), (-.03, d + .13), (-.10, d + .13), (-.13, d + .09)], w=w, plane='v', closed=True, **k)
        g.tube('Messing', [(*w.xz(m + q * .10, d + .16)[:1], y0 + 1.1, w.xz(m + q * .10, d + .16)[1]), (w.xz(m + q * .10, d + .16)[0], y0 + 1.6, w.xz(m + q * .10, d + .16)[1])], .02, 6, **N0)
    g.box(w, m - .06, m + .06, y0, yk, d + .02, d + .13, 'Tuer', **k)
    r = br / 2
    # Oberlicht: Glas mit Speichen
    n = 14
    pts = [(m, yk + .22)] + [(m + r * .985 * math.cos(math.pi * i / n), y1 + r * .985 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    V, N = w.map(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), np.full(len(pts), d + .06), np.repeat([[0, 0, 1.0]], len(pts), 0))
    f = [(0, i, i + 1) for i in range(1, n + 1)]
    f = [t if np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]) @ N[0] > 0 else (t[0], t[2], t[1]) for t in f]
    g.add('GlasDach', V, N, np.array(pts), f, **N0)
    for i in range(1, 6):
        a = math.pi * i / 6
        X = [w.xz(m + rr * math.cos(a), d + .09) for rr in (.35, r * .97)]
        g.tube('Tuer', [(X[0][0], y1 - .2 + .35 * math.sin(a), X[0][1]), (X[1][0], y1 + r * .97 * math.sin(a), X[1][1])], .03, 4, **k)
    H = [(m + .40 * math.cos(math.pi * i / 8), y1 - .25 + .40 * math.sin(math.pi * i / 8)) for i in range(9)]
    X = [w.xz(s, d + .09) for s, _ in H]
    g.tube('Tuer', [(x[0], h[1], x[1]) for x, h in zip(X, H)], .04, 5, **k)


def oval_(s, y, a, b, n=20):
    return [(s - a * math.cos(math.tau * i / n), y + b * math.sin(math.tau * i / n)) for i in range(n)]


def kuppel(g):
    """achteckige Glaskuppel über dem Treppenhaus mit Zinkrippen, Laternenkranz und Knauf"""
    c = P(43.52, 5.65)
    rot = math.radians(22.5) + math.atan2(T[1], T[0])
    E = lambda r, n=8, dr=0.0: [(c[0] + r * math.cos(rot + dr - math.tau * i / n), c[1] + r * math.sin(rot + dr - math.tau * i / n)) for i in range(n)]
    dreh = E(1.0)
    if flaeche2(dreh) > 0:
        E_ = E
        E = lambda r, n=8, dr=0.0: E_(r, n, dr)[::-1]
    # Unterbau
    R = E(5.95)
    for i in range(8):
        w = Wand([R[i], R[(i + 1) % 8]])
        g.panel(w, 0, w.L, 18.5, 24.0, [], age=.45, ash=.5)
    g.sweep('Stone', R, [(0, 23.5), (.05, 23.55), (.05, 23.75), (.25, 23.85), (.27, 24.0), (.34, 24.12), (.34, 24.22), (-1.4, 24.36)], closed=True, age=.5, ash=0)
    F = E(4.72)
    g.sweep('ZinkDach', F, [(.42, 24.25), (.42, 24.55), (.30, 24.70), (.12, 24.80), (.10, 25.15), (.22, 25.25), (.22, 25.38), (0, 25.45)], closed=True, age=.4, ash=0)
    PRF = [(4.70, 25.40), (4.74, 26.0), (4.68, 26.7), (4.52, 27.4), (4.24, 28.1), (3.85, 28.8), (3.36, 29.45), (2.92, 29.95), (2.50, 30.35)]
    rings = [E(r) for r, _ in PRF]
    for i in range(8):
        j = (i + 1) % 8
        for a in range(len(PRF) - 1):
            q = [(*rings[a][i][:1], PRF[a][1], rings[a][i][1]), (rings[a][j][0], PRF[a][1], rings[a][j][1]), (rings[a + 1][j][0], PRF[a + 1][1], rings[a + 1][j][1]), (rings[a + 1][i][0], PRF[a + 1][1], rings[a + 1][i][1])]
            n = np.cross(np.array(q[1]) - q[0], np.array(q[3]) - q[0])
            m = (np.array(q[0]) + q[2]) / 2 - (c[0], 26, c[1])
            g.poly('GlasKuppel', q, n=tuple(n if n @ m > 0 else -n), **N0)
        # Gratrippe mit Nieten
        def linie(u, dr):
            """Punktfolge auf der Fläche i bei Anteil u der Seitenbreite, um dr nach außen gerückt"""
            out = []
            for (r, y), rg in zip(PRF, rings):
                p = np.array(rg[i]) * (1 - u) + np.array(rg[j]) * u
                v = p - c
                L = np.linalg.norm(v)
                p = c + v * (L + dr) / L
                out.append((p[0], y + dr * .3, p[1]))
            return out
        g.tube('ZinkDach', linie(0, .02), .16, 6, age=.35, ash=0)
        for u in (.16, .84):
            g.tube('ZinkDach', linie(u, .0)[:-1], .055, 5, age=.35, ash=0)
        for u in (.33, .5, .67):
            g.tube('Eisen', linie(u, .0)[:-1], .022, 4, **N0)
        for a in range(1, len(PRF) - 1):
            A, B = linie(.10, .0)[a], linie(.90, .0)[a]
            g.tube('ZinkDach' if a in (1, 7) else 'Eisen', [A, B], .06 if a in (1, 7) else .02, 4, age=.35, ash=0)
        vor = g.grp
        g.grp = 'nah'
        Lr = linie(0, .17)
        for a in range(len(Lr) - 1):
            for t in (0, .5):
                x = np.array(Lr[a]) * (1 - t) + np.array(Lr[a + 1]) * t
                g.lathe('ZinkDach', (x[0], x[2]), [(0, x[1] - .07), (.06, x[1] - .03), (.07, x[1]), (.05, x[1] + .05), (0, x[1] + .07)], 5, age=.3, ash=0)
        g.grp = vor
        # Oberlichtkranz: Zierbogen über jedem Feld
        A, B = linie(.12, .03)[-2], linie(.88, .03)[-2]
        g.tube('ZinkDach', [A, tuple((np.array(A) + B) / 2 + (0, .32, 0)), B], .05, 4, age=.35, ash=0)
    k = dict(age=.38, ash=0)
    g.lathe('ZinkDach', c, [(2.45, 30.25), (2.62, 30.30), (2.62, 30.42), (2.40, 30.50), (2.40, 30.86), (2.55, 30.92), (2.78, 31.0), (2.80, 31.10), (2.66, 31.18)], 32, **k)
    g.lathe('ZinkDach', c, [(2.68, 31.17), (1.6, 31.52), (.62, 31.98), (.34, 32.12)], 32, age=.35, ash=1.0)
    g.lathe('ZinkDach', c, [(.36, 32.05), (.40, 32.16), (.22, 32.26), (.16, 32.40), (.30, 32.56), (.32, 32.66), (.20, 32.80), (.08, 32.90), (.05, 33.05), (0, 33.12)], 12, **k)
    for i in range(16):
        a = math.tau * i / 16
        g.lathe('ZinkDach', (c[0] + 2.42 * math.cos(a), c[1] + 2.42 * math.sin(a)), [(.10, 30.5), (.10, 30.86)], 5, **k)


# ---------------------------------------------------------------- Hofseite
def ziegelwand(g, w, s0, s1, ops, y1=YG, ecken=True, bander=(5.55, 11.55)):
    """Hofwand: Ziegel zwischen Sandsteinlisenen und Gurten, Sockel aus Quadern"""
    g.panel(w, s0 - .1, s1 + .1, HOF - .6, .75, [o for o in ops if o.y0 < .75], d=.10,           # um seine Stärke über die Ecken geführt
             mat='Bossen', age=.75, ash=1.0)
    lochwand(g, w, s0, s1, .75, y1, [o for o in ops if o.y0 >= .75], mat='Ziegel', age=.42, ash=1.0)
    g.sweep('Stone', w.teil(s0, s1), [(.10, .72), (.16, .75), (.16, .88), (0, .95)], caps=True, age=.7, ash=0)
    for y in bander:
        g.sweep('Stone', w.teil(s0, s1), [(0, y), (.05, y + .02), (.05, y + .26), (.14, y + .32), (.15, y + .42), (0, y + .47)], caps=True, age=.5, ash=0)
    if ecken:
        for s in (s0 + .45, s1 - .45):
            g.box(w, s - .45, s + .45, .9, y1, 0, .09, faces='flr', c=.02, age=.48, ash=.8)


def efeu(g, w, s0, s1, y0, y1, ops, rng, dichte=34):
    """Wilder Wein: Blätter dicht an der Wand, Öffnungen bleiben frei, Rand franst nach oben aus"""
    n = int((s1 - s0) * (y1 - y0) * dichte)
    s, y = rng.uniform(s0, s1, n), rng.uniform(y0, y1, n)
    rand = y1 - 1.2 - 1.6 * (np.sin(s * 1.3) * .5 + .5) - .8 * np.sin(s * 3.7 + 1)
    ok = (y < rand) | (rng.random(n) < .12)
    for o in ops:
        ok &= ~((s > o.a - .28) & (s < o.b + .28) & (y > o.y0 - .22) & (y < o.top + .30))
    s, y = s[ok], y[ok]
    n = len(s)
    d = rng.uniform(.05, .20, n)
    gr = rng.uniform(.13, .22, n)
    a = rng.uniform(-.7, .7, n)
    V, NN = [], []
    for u, v in ((0, .5), (-.5, .05), (0, -.55), (.5, .05)):
        du, dv = u * np.cos(a) - v * np.sin(a), u * np.sin(a) + v * np.cos(a)
        VV, N = w.map(s + du * gr, y + dv * gr, d + (.05 if v < -.3 else -.02 if v > .3 else .0), np.repeat([[0, .35, .94]], n, 0))
        V.append(VV)
        NN.append(N)
    V, NN = np.stack(V, 1).reshape(-1, 3), np.stack(NN, 1).reshape(-1, 3)
    i = np.arange(n) * 4
    F = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)])
    g.add('Laub', V, NN, np.zeros((4 * n, 2)), F, **N0)


def hofseite(g):
    rng = np.random.default_rng(11)
    V0, V1, VB = 26.8, 60.4, 19.4
    vor = g.grp
    for s0, s1, weit in ((PB, V0, False), (V1, 75.05, True)):
        w = W(s1, BR, s0, BR)
        n = 4
        ops = []
        for i in range(n):
            s = w.L * (i + .5) / n
            ops += [fen(g, w, s, 1.25, 1.3, 3.5, 'seg', .4, frame=RO, cols=2, rows=2, alt=.5, rise=.25), fen(g, w, s, 1.35, 6.9, 9.3, 'arch', .4, frame=RO, cols=2, rows=3, alt=.45),
                    fen(g, w, s, 1.45, 12.5, 15.1, 'rect', .4, frame=RO, cols=2, rows=3, alt=.4)]
            for q in (-1, 1):
                ops.append(fen(g, w, s + q * .42, .62, 16.05, 16.75, 'rect', .3, frame=[(.10, 0), (.10, .05), (0, .03)], cols=1, rows=1, bank=False, alt=.4))
        ziegelwand(g, w, 0, w.L, ops)
        kranz(g, w.teil(0, w.L), YG, alt=.5, mod=True, k=.98)
        g.grp = 'nah'
        efeu(g, w, .3, w.L - .3, HOF, 16.6, ops, rng)
        g.grp = vor
        dach_hof(g, s0, s1, gauben=[s0 + (s1 - s0) * (i + .5) / 4 for i in range(4)])
    # Hofrisalit
    wn, ww, ws, wo = seiten(V0, V1, BR, VB)
    L, m = ws.L, ws.L / 2
    ops = []
    for q in (-1, 1):
        for s in (3.6, 6.4):
            ops += [fen(g, ws, m + q * s, 1.25, 1.1, 3.4, 'arch', .4, frame=RO, cols=2, rows=3, alt=.5), fen(g, ws, m + q * s, 1.3, 12.6, 15.0, 'arch', .4, frame=RO, cols=2, rows=3, alt=.4),
                    fen(g, ws, m + q * s, 1.3, 6.9, 9.3, 'rect', .4, frame=RO, cols=2, rows=3, alt=.4)]
        s = m + q * 11.6
        ops += [fen(g, ws, s, 2.6, 6.8, 10.2, 'arch', .5, frame=FT, cols=3, rows=4, alt=.4), fen(g, ws, s, 1.6, 1.2, 3.4, 'seg', .4, frame=RO, cols=2, rows=2, alt=.5, rise=.3)]
        for e in (-1, 1):
            ops.append(fen(g, ws, s + e * .75, 1.1, 14.6, 15.8, 'rect', .4, frame=RO, cols=2, rows=1, alt=.4))
    tor = fen(g, ws, m, 2.4, HOF + .35, 3.4, 'arch', .7, frame=FT, cols=2, rows=3, bank=False, alt=.5, glas='GlasHaus', holz='Rahmen')
    gross = fen(g, ws, m, 3.0, 12.3, 16.2, 'rect', .6, frame=FT, cols=4, rows=4, alt=.35)
    mitt = fen(g, ws, m, 2.2, 6.9, 9.9, 'arch', .5, frame=FT, cols=2, rows=4, alt=.4)
    ops += [tor, gross, mitt]
    ziegelwand(g, ws, 0, L, ops)
    for q in (-1, 1):
        ionisch(g, ws, m + q * .75, -.10, .16, 12.35, 16.2, .3)
        g.box(ws, m + q * 2.05 - .35, m + q * 2.05 + .35, .9, YG, 0, .16, faces='flr', c=.03, age=.42, ash=.8)
        g.box(ws, m + q * 8.6 - .4, m + q * 8.6 + .4, .9, YG, 0, .12, faces='flr', c=.03, age=.45, ash=.8)
    for w_ in (ww, wo):
        o2 = [fen(g, w_, w_.L / 2, 1.2, 12.6, 15.0, 'arch', .4, frame=RO, cols=2, rows=3, alt=.4), fen(g, w_, w_.L / 2, 1.2, 6.9, 9.3, 'arch', .4, frame=RO, cols=2, rows=3, alt=.4)]
        ziegelwand(g, w_, 0, w_.L, o2)
    kranz(g, wo.teil(0, wo.L)[:0] + ww.teil(0, ww.L) + ws.teil(0, L)[1:] + wo.teil(0, wo.L)[1:], YG, alt=.5, k=.98)
    g.grp = 'nah'
    for a, b in ((.4, 7.6), (L - 7.6, L - .4)):
        efeu(g, ws, a, b, HOF, 15.4, ops, rng, 30)
    g.grp = vor
    # Dach über dem Risalit: Mansarde, Zinkfläche, Giebel in der Mitte, seitlich Segmentgiebel
    dach_hof(g, V0, V1, VB, 22.6, gauben=[MA - 13.9, MA - 8.7, MA - 5.9, MA + 5.9, MA + 8.7, MA + 13.9])
    for w_, b0 in ((ww, 0), (wo, 1)):
        pts = [(0 if b0 == 0 else w_.L, 18.9), (0 if b0 == 0 else w_.L, 22.6), ((w_.L - 2.0) if b0 == 0 else 2.0, 22.55), ((w_.L - .35) if b0 == 0 else .35, 19.0)]
        VV, NN = w_.map(np.array([q[0] for q in pts]), np.array([q[1] for q in pts]), np.zeros(4), np.repeat([[0, 0, 1.0]], 4, 0))
        f = [(0, 1, 2), (0, 2, 3)]
        f = [t if np.cross(VV[t[1]] - VV[t[0]], VV[t[2]] - VV[t[0]]) @ NN[0] > 0 else (t[0], t[2], t[1]) for t in f]
        g.add('Schiefer', VV, NN, np.array(pts), f, age=.45, ash=1.0)
        # Das Risalitdach fällt flacher als die Nachbardächer: Stirnfläche dazwischen
        s = V0 if b0 == 0 else V1
        for q in (-1, 1):                       # von beiden Dächern aus zu sehen
            g.poly('ZinkDach', [(P(s, b)[0], y, P(s, b)[1]) for b, y in ((BF + 2.2, 23.11), (VB - 2.0, 22.59), (VB - 2.0, 20.6), (BR - 2.1, 20.6), (BF + 2.2, 22.9))], n=(w_.n[0][0] * q, 0, w_.n[0][1] * q), age=.45, ash=0)
    # Mittelgiebel
    gi = Wand([P(MA + 3.6, VB + .06), P(MA - 3.6, VB + .06)])
    o3 = [fen(g, gi, gi.L / 2 + q * 1.35, .95, 19.5, 21.0, 'arch', .35, frame=RO, cols=2, rows=2, alt=.4) for q in (-1, 0, 1)]
    g.panel(gi, 0, gi.L, 18.8, 22.3, o3, mat='Ziegel', age=.4, ash=1.0)
    giebelfeld(g, gi, gi.L / 2, 22.3, gi.L + .3, 1.75, 0, .4, 'Ziegel')
    g.sweep('Stone', gi.teil(0, gi.L), [(0, 22.05), (.06, 22.08), (.06, 22.22), (.22, 22.28), (.24, 22.4), (0, 22.45)], caps=True, age=.5, ash=0)
    haube(g, gi, gi.L / 2, 22.42, gi.L + .7, 'drei', rise=1.6, dick=.30, aus=.42, age=.5)
    q3 = lambda s, b, y: (P(s, b)[0], y, P(s, b)[1])
    for q in (-1, 1):
        g.poly('ZinkDach', [q3(MA + q * u, b, 22.58) for u, b in ((3.95, VB + .08), (3.95, VB - 5), (3.55, VB - 5), (3.55, VB + .08))], n=(0, -1, 0), age=.5, ash=0)
        g.dach('ZinkDach', [q3(MA + q * 3.95, VB + .08, 22.6), q3(MA + q * 3.95, VB - 5, 22.6), q3(MA, VB - 5.2, 24.3), q3(MA, VB + .08, 24.3)], age=.35, ash=1.0)
        for b in (VB + .06,):
            w_ = W(MA + q * 3.6, VB + .06 if q > 0 else VB - 2.2, MA + q * 3.6, VB - 2.2 if q > 0 else VB + .06) if False else None
        a, b = P(MA + q * 3.6, VB + .06), P(MA + q * 3.6, VB - 2.3)
        w_ = Wand([b, a]) if q > 0 else Wand([a, b])
        g.panel(w_, 0, w_.L, 18.8, 22.5, [], mat='Ziegel', age=.4, ash=1.0)
        # Segmentgiebel über den Seitenachsen
        s = m - q * 11.6
        g.box(ws, s - 3.0, s + 3.0, 18.8, 19.15, -.6, .10, faces='ftlr', age=.5, ash=0)
        haube(g, ws, s, 19.1, 6.2, 'seg', rise=1.35, dick=.34, aus=.46, age=.5)
        XS = np.linspace(-2.95, 2.95, 13)
        r = (3.1 ** 2 + 1.35 ** 2) / 2.7
        top = 19.1 + 1.35 - r + np.sqrt(r * r - XS ** 2)
        VV, NN = ws.map(np.concatenate([s + XS, s + XS]), np.concatenate([np.full(13, 19.1), top]), np.full(26, .08), np.repeat([[0, 0, 1.0]], 26, 0))
        g.add('Ziegel', VV, NN, np.stack([np.concatenate([XS, XS]), np.concatenate([np.full(13, 0), top - 19])], 1), [f for i in range(12) for f in ((i, i + 1, i + 14), (i, i + 14, i + 13))], age=.4, ash=1.0)
        for i in range(12):
            a, b = ws.xz(s + XS[i], .3), ws.xz(s + XS[i + 1], .3)
            a1, b1 = ws.xz(s + XS[i], -1.9), ws.xz(s + XS[i + 1], -1.9)
            g.dach('ZinkDach', [(a[0], top[i] + .36, a[1]), (b[0], top[i + 1] + .36, b[1]), (b1[0], top[i + 1] + .5, b1[1]), (a1[0], top[i] + .5, a1[1])], age=.4, ash=0)
    g.kol(ring(PB - .1, 75.1, BF, BR), TER - 7, 21)
    g.kol(ring(V0, V1, BR - .1, VB), -3, 21)


# ---------------------------------------------------------------- niedrige Trakte
KT = [(0, 0), (.05, .02), (.05, .28), (.10, .32), (.02, .36), (.02, .62), (.08, .68), (.12, .74), (.36, .80), (.38, .92), (.48, 1.02), (.50, 1.10), (-.3, 1.16)]
YT = 10.75


def traktfenster(g, w, s, br, alt=.55, raum=0, y0=7.0, y1=9.85):
    """Stichbogenfenster mit Balustradenfeld darunter"""
    g.raum = raum
    t = .14
    o = fen(g, w, s, br, y0, y1, 'seg', .5, frame=[(.12, 0), (.12, .05), (0, .03)], cols=4, rows=4, bank=False, alt=alt, rise=.45, d=t, holz='Rahmen')
    b = br / 2 + .34
    k = dict(age=alt, ash=0)
    g.panel(w, s - b, s + b, 5.35, 6.8, [Op(s, br + .1, 5.62, 6.62, 'rect')], d=t, age=alt, ash=0)
    g.panel(w, s - b, s + b, 6.8, YT, [o], d=t, age=alt, ash=0)
    wangen(g, w, s - b, s + b, 5.35, YT, 0, t, faces='lrb', **k)
    g.box(w, s - br / 2 - .05, s + br / 2 + .05, 5.62, 6.62, -.30, -.28, 'Stone', faces='f', age=.85, ash=0)
    wangen(g, w, s - br / 2 - .05, s + br / 2 + .05, 5.56, 5.64, -.3, t, faces='t', **k)
    wangen(g, w, s - br / 2 - .05, s + br / 2 + .05, 6.60, 6.63, -.3, t, faces='b', **k)
    for u, v in ((s - br / 2 - .07, s - br / 2 - .05), (s + br / 2 + .05, s + br / 2 + .07)):      # Laibungen der Nische
        wangen(g, w, u, v, 5.60, 6.63, -.3, t, faces='r' if u < s else 'l', **k)
    for i in range(6):
        x, z = w.xz(s + (i - 2.5) * br / 6.2, -.05)
        g.baluster(x, z, 5.62, 1.0, .12, 7, age=alt, ash=0)
    g.box(w, s - b - .05, s + b + .05, 6.62, 6.98, 0, t + .14, c=.03, age=alt + .15, ash=0)
    schlussstein(g, w, s, 10.15, YT, .5, .34, .14, alt + .15, d0=t)
    return Op(s, 2 * b, 5.35, YT, 'rect')


def kopfmedaillon(g, w, s, y, r=.42, d=0.0):
    k = dict(age=.86, ash=0)
    g.scheibe(w, s, y, [(r, d), (r, d + .10), (r * .86, d + .13), (r * .78, d + .05), (0, d + .05)], 18, **k)
    g.scheibe(w, s, y + r * .08, [(r * .42, d + .05), (r * .36, d + .20), (r * .2, d + .26), (0, d + .27)], 10, sq=(.85, 1.15), **k)
    g.scheibe(w, s, y - r * .48, [(r * .5, d + .05), (r * .4, d + .13), (0, d + .14)], 8, sq=(1.0, .5), **k)


def bossenpfeiler(g, w, s, br, p, alt=.88):
    """vortretender Pfeiler aus wechselnd breiten Bossenquadern, Postament, Kopfplatte"""
    rustika(g, w, s, br, 5.98, 10.35, p, .06, age=alt)
    g.sweep('Stone', kropf(w, [(s, br + .12, p + .10)], s - br / 2 - .07, s + br / 2 + .07), [(.05, TER - .6), (.05, 5.0), (0, 5.08), (0, 5.82), (.06, 5.90), (.06, 6.0), (-.2, 6.03)], age=alt, ash=0)
    g.sweep('Stone', kropf(w, [(s, br, p)], s - br / 2 - .03, s + br / 2 + .03), [(0, 10.32), (.06, 10.38), (.06, 10.5), (0, 10.52), (0, YT)], age=alt - .2, ash=0)


def westtrakt(g):
    S0, S1, B0, B1 = 87.98, 115.5, 2.45, 10.3
    wn, ww, ws, _ = seiten(S0, S1, B0, B1)
    L = wn.L
    A = [89.9, 95.15, 100.9, 106.65, 112.1]
    ops = [traktfenster(g, wn, a - S0, 2.35 if a < 110 else 1.7) for a in A]
    bossenwand(g, wn, 0, L, TER - .6, YT, ops, alt=.86)
    for s in (98.03, 103.78):
        kopfmedaillon(g, wn, s - S0, 9.1)
    pf = [(93.06 - S0, 1.45, .75), (109.35 - S0, 1.45, .75), (114.45 - S0, 1.35, .36)]
    for s, b, p in pf:
        bossenpfeiler(g, wn, s, b, p)
    pw = [(1.35, 1.35, .30), (6.75, 1.35, .30)]
    for s, b, p in pw:
        bossenpfeiler(g, ww, s, b, p)
    # Westseite: Tür mit Dreiecksgiebel
    c = 4.05
    t = fen(g, ww, c, 1.5, TER + .15, 8.1, 'rect', .45, frame=FT, cols=2, rows=1, bank=False, alt=.35, glas='Tuer', holz='Tuer')
    bossenwand(g, ww, 0, ww.L, TER - .8, YT, [t], alt=.84)
    tuer(g, ww, c, 1.5, TER + .15, 8.1, -.44, 2, 4, 'Tuer')
    k = dict(age=.32, ash=0)
    for q in (-1, 1):
        konsole(g, ww, c + q * 1.15, 8.0, 8.75, .28, .30, age=.35)
        g.box(ww, c + q * 1.15 - .16, c + q * 1.15 + .16, TER + .1, 8.05, 0, .12, faces='flr', **k)
    g.box(ww, c - 1.35, c + 1.35, 8.45, 8.78, 0, .14, c=.02, **k)
    g.box(ww, c - 1.55, c + 1.55, 8.78, 8.98, 0, .40, c=.05, **k)
    haube(g, ww, c, 8.96, 3.2, 'drei', rise=.75, dick=.20, aus=.38, age=.45)
    giebelfeld(g, ww, c, 8.98, 2.9, .66, .10, .3)
    g.box(ww, c - 1.3, c + 1.3, TER - .3, TER + .15, -.45, .55, 'Granit', faces='flrt', **N0)
    # Gassenseite: tiefer Sockel zur Terrassengasse
    o2 = []
    for i in range(7):
        s = ws.L * (i + .5) / 7
        o2.append(fen(g, ws, s, 1.5, 6.6, 9.3, 'seg', .4, frame=FA, cols=2, rows=3, alt=.5, rise=.3))
        o2.append(fen(g, ws, s, 1.3, .4, 2.3, 'seg', .4, frame=FA, cols=2, rows=2, alt=.6, rise=.25, gitter=True))
    g.panel(ws, 0, ws.L, -3.0, 4.4, [o for o in o2 if o.y0 < 4], mat='Bossen', age=.85, ash=1.0)
    g.panel(ws, 0, ws.L, 4.4, YT, [o for o in o2 if o.y0 > 4], age=.6, ash=.9)
    g.sweep('Stone', ws.teil(0, ws.L), [(0, 4.35), (.10, 4.38), (.12, 4.6), (0, 4.7)], age=.7, ash=0)
    # Gesims, Attikastreifen, Dach
    R = kropf(wn, pf) + kropf(ww, pw)[1:] + ws.teil(0, ws.L)[1:]
    g.sweep('Stone', R, [(a, YT + b) for a, b in KT], caps=True, age=.55, ash=0)
    g.box(wn, 0, L, 11.85, 12.15, -.7, -.05, faces='ft', age=.6, ash=0)
    g.box(ww, 0, ww.L, 11.85, 12.15, -.7, -.05, faces='ft', age=.6, ash=0)
    # flache Muschelgiebel an der Pavillonecke
    muschelaufsatz(g, wn, 1.4, -.1, 11.6, 1.7, 1.3, .7, maske=False)
    E = [(S0, B0 + .55), (S1 - .55, B0 + .55), (S1 - .55, B1 - .1), (S0, B1 - .1)]
    bm = (B0 + B1) / 2
    q3 = lambda s, b, y: (P(s, b)[0], y, P(s, b)[1])
    kd = dict(age=.35, ash=1.0)
    g.dach('ZinkDach', [q3(*E[0], 12.1), q3(*E[1], 12.1), q3(S1 - 4.2, bm, 12.75), q3(S0, bm, 12.75)], **kd)
    g.dach('ZinkDach', [q3(*E[1], 12.1), q3(*E[2], 11.9), q3(S1 - 4.2, bm, 12.75)], **kd)
    g.dach('ZinkDach', [q3(*E[2], 11.9), q3(*E[3], 11.9), q3(S0, bm, 12.75), q3(S1 - 4.2, bm, 12.75)], **kd)
    # Knabenfiguren auf den Pfeilern
    for w_, s, p, nm in ((wn, pf[0][0], .30, 'putto_a'), (wn, pf[1][0], .30, 'putto_b'), (wn, pf[2][0], -.05, 'putto_a'), (ww, pw[0][0] + .3, -.05, 'putto_b'), (ww, pw[1][0], -.05, 'putto_a')):
        g.sweep('Stone', kropf(w_, [(s, 1.0, p + .48)], s - .5, s + .5), [(.04, 11.85), (.04, 11.95), (0, 12.0), (0, 12.12), (.05, 12.16), (.05, 12.24), (0, 12.25)], age=.75, ash=0)
        kappe(g, kropf(w_, [(s, 1.0, p + .48)], s - .5, s + .5), 12.245, age=.75, ash=0)
        g.box(w_, s - .5, s + .5, 11.85, 12.26, p - .48, p + .48, faces='lrtb', age=.75, ash=0)
        x, z = w_.xz(s, p)
        g.fig(nm, x, 12.24, z, w_.yaw(s), 2.05)
    rohr(g, wn, 93.06 - S0 + 1.0, TER, YT, .12, .07, 'ZinkDach')
    schmiedezaun(g, [P(88.6, B0 - 2.6), P(108.4, B0 - 2.6)], TER)
    g.kol(ring(S0, S1, B0, B1), -4, 12)


def schmiedezaun(g, Pts, y, h=1.15):
    """niedriges Schmiedegitter mit Rankenwerk vor dem Kellerabgang"""
    vor = g.grp
    for a, b in zip(Pts, Pts[1:]):
        w = Wand([a, b])
        n = max(1, int(round(w.L / 1.9)))
        for q in (.12, h - .22):
            g.box(w, 0, w.L, y + q, y + q + .035, -.015, .015, 'Zink', **N0)
        for i in range(n + 1):
            s = min(max(w.L * i / n, .02), w.L - .02)
            x, z = w.xz(s, 0)
            g.lathe('Zink', (x, z), [(.05, y), (.05, y + .1), (.022, y + .14), (.022, y + h - .1), (.05, y + h - .05), (.03, y + h), (0, y + h + .06)], 6, **N0)
        g.grp = 'nah'
        for i in range(n):
            m = w.L * (i + .5) / n
            t = w.L / n
            for q in (-1, 1):
                L = [(q * .04, .16), (q * t * .20, .30), (q * t * .38, .52), (q * t * .30, .80), (q * t * .14, .78), (q * t * .16, .60), (q * t * .24, .62)]
                X = [w.xz(m + u, 0) for u, _ in L]
                g.tube('Zink', [(x[0], y + v, x[1]) for x, (_, v) in zip(X, L)], .014, 4, **N0)
            x, z = w.xz(m, 0)
            g.tube('Zink', [(x, y + .14, z), (x, y + h - .05, z)], .014, 4, **N0)
            g.scheibe(w, m, y + h - .02, [(.07, -.02), (.05, .04), (0, .05)], 6, 'Zink', **N0)
        g.grp = vor
        g.kol([w.xz(0, .1), w.xz(w.L, .1), w.xz(w.L, -.1), w.xz(0, -.1)], y - .2, y + h)


def osttrakt(g):
    """Verbindungsbau mit rundem Eckpavillon zur Treppe am Georg-Treu-Platz"""
    CS, CB, RP = -14.46, 5.12, 4.95
    c = P(CS, CB)
    S0, B0 = -10.3, 2.75
    wn = W(S0, B0, 0, B0)
    ops = [traktfenster(g, wn, s - S0, 2.35) for s in (-7.1, -2.0)]
    bossenwand(g, wn, 0, wn.L, TER - .6, YT, ops, alt=.84)
    kopfmedaillon(g, wn, -4.55 - S0, 9.35)
    # Rundbau: sechs Pfeiler, dazwischen Fenster
    a0 = math.atan2(N_[1], N_[0])                   # Richtung Fluss
    vz = 1 if (P(CS - 1, CB)[0] - c[0]) * -math.sin(a0) + (P(CS - 1, CB)[1] - c[1]) * math.cos(a0) > 0 else -1
    pol = lambda gr, r: (c[0] + r * math.cos(a0 + vz * math.radians(gr)), c[1] + r * math.sin(a0 + vz * math.radians(gr)))
    # gr > 0 liegt östlich (kleineres s); die Wand läuft von Ost nach West, also von großen zu kleinen Winkeln
    GR = lambda g1, g0, r, n: [pol(g1 + (g0 - g1) * i / n, r) for i in range(n + 1)]
    wr = Wand(GR(150, -100, RP, 60), glatt=True)
    s_g = lambda gr: (150 - gr) / 250 * wr.L
    o = []
    for gr in (30, -30, 90):
        s = s_g(gr)
        if gr == 90:                                # Eingang von der Treppe her
            o.append(fen(g, wr, s, 1.6, TER + .2, 9.0, 'arch', .5, frame=FT, cols=2, rows=4, bank=False, alt=.5, glas='GlasHaus', holz='Tuer'))
        else:
            o.append(fen(g, wr, s, 2.3, 7.05, 9.85, 'seg', .5, frame=FT, cols=4, rows=4, bank=True, alt=.5, rise=.45))
            for i in range(6):
                x, z = wr.xz(s + (i - 2.5) * .37, .12)
                g.baluster(x, z, 5.62, 1.1, .12, 7, age=.5, ash=0)
            g.box(wr, s - 1.4, s + 1.4, 5.35, 5.62, 0, .28, c=.03, age=.7, ash=0)
            g.box(wr, s - 1.4, s + 1.4, 6.70, 6.88, 0, .28, c=.03, age=.6, ash=0)
    g.panel(wr, 0, wr.L, TER - .6, YT, o, mat='Bossen', age=.82, ash=1.0)
    pf = [(s_g(gr), 1.30, .42) for gr in (120, 60, 0, -60)]
    for s, b, p in pf:
        rustika(g, wr, s, b, 5.98, 10.3, p, .06, age=.86)
        g.sweep('Stone', kropf(wr, [(s, b + .14, p + .1)], s - b / 2 - .08, s + b / 2 + .08), [(.05, TER - .6), (.05, 5.05), (0, 5.12), (0, 5.84), (.06, 5.92), (.06, 6.02), (-.2, 6.05)], age=.88, ash=0)
        g.sweep('Stone', kropf(wr, [(s, b, p)], s - b / 2 - .03, s + b / 2 + .03), [(0, 10.28), (.06, 10.34), (.06, 10.48), (0, 10.5), (0, YT)], age=.6, ash=0)
    g.sweep('Stone', kropf(wr, pf), [(a, YT - .35 + b) for a, b in KT], caps=True, age=.55, ash=0, smooth=False)
    g.sweep('Stone', wn.teil(0, wn.L), [(a, YT + b) for a, b in KT], caps=True, age=.55, ash=0)
    # Terrasse über dem Gesims, Tambour mit Ochsenaugen, Zinkkuppel
    RT = 4.15
    y = YT + .78
    g.lathe('Stone', c, [(RP + .1, y - .1), (RP - .25, y + .05), (RT + .06, y + .1)], 48, age=.6, ash=0)
    wt = Wand(GR(180, -180, RT, 72), glatt=True)
    st = lambda gr: (180 - gr) / 360 * wt.L
    oc = []
    for gr in (150, 90, 30, -30, -90, -150):
        q = Op(st(gr), 1.15, 12.75, 14.05, 'oval')
        g.fenster(wt, q, .30, frame=FA, cols=2, rows=2, bar=.04, rahmen=.07, glas='GlasHaus', holz='Rahmen', sill=False, age=.45, ash=0)
        oc.append(q)
        # Rahmen wölbt das Gesims über dem Auge auf
        n = 13
        bo = [(st(gr) - 1.02 * math.cos(math.pi * i / (n - 1)), 13.75 + .95 * math.sin(math.pi * i / (n - 1))) for i in range(n)]
        g.sweep('Stone', bo, [(.24, 0), (.24, .30), (.14, .34), (.10, .16), (0, .14), (0, 0)], w=wt, plane='v', caps=True, age=.5, ash=0)
        x, z = wt.xz(st(gr), .22)
        g.lathe('Stone', (x, z), [(.14, 14.85), (.16, 14.95), (.07, 15.05), (.13, 15.2), (.05, 15.45), (0, 15.85)], 7, age=.9, ash=0)
    g.panel(wt, 0, wt.L, y, 14.0, oc, age=.42, ash=.5)
    g.sweep('Stone', wt.teil(0, wt.L), [(0, y), (.14, y + .02), (.14, y + .40), (.05, y + .50), (0, y + .52)], age=.6, ash=0)
    g.sweep('Stone', wt.teil(0, wt.L), [(0, 13.92), (.05, 13.95), (.05, 14.10), (.24, 14.18), (.28, 14.32), (.28, 14.40), (-.2, 14.46)], age=.5, ash=0)
    KU = [(4.42, 14.38), (4.46, 14.52), (4.36, 14.95), (4.12, 15.5), (3.72, 16.08), (3.15, 16.65), (2.45, 17.12), (1.65, 17.45), (1.05, 17.6)]
    g.lathe('ZinkDach', c, KU, 48, age=.38, ash=0)
    for i in range(24):
        a = math.tau * i / 24
        g.tube('ZinkDach', [(c[0] + (r + .02) * math.cos(a), h, c[1] + (r + .02) * math.sin(a)) for r, h in KU[1:]], .035, 4, age=.4, ash=0)
    g.lathe('ZinkDach', c, [(1.12, 17.5), (1.18, 17.62), (1.05, 17.72), (.80, 17.80), (.80, 18.25), (.95, 18.32), (.98, 18.44), (.70, 18.56), (.40, 18.70), (.22, 18.95), (.10, 19.05), (0, 19.3)], 20, age=.4, ash=0)
    for i in range(8):
        a = math.tau * (i + .5) / 8
        g.lathe('ZinkDach', (c[0] + .83 * math.cos(a), c[1] + .83 * math.sin(a)), [(.10, 17.78), (.10, 18.28)], 5, age=.4, ash=0)
    # Kindergruppen über den Pfeilern, Muschelgirlande auf dem Gesims
    for i, (s, b, p) in enumerate(pf):
        x, z = wr.xz(s, .02)
        g.sweep('Stone', kropf(wr, [(s, 1.1, .40)], s - .55, s + .55), [(.04, y), (.04, y + .12), (0, y + .16), (0, y + .30), (.05, y + .36), (-.5, y + .4)], age=.85, ash=0)
        for q, nm in ((-.28, 'putto_a'), (.28, 'putto_b')):
            x, z = wr.xz(s + q, -.02)
            g.fig(nm, x, y + .36, z, wr.yaw(s) - q * .9, 1.62)
    for gr in (30, -30, 90):
        s = s_g(gr)
        for q in (-1, 1):
            akanthus_(g, wr, [(s, y + .16), (s + q * .6, y + .42), (s + q * 1.35, y + .20)], .12, .05, .42, -.12, alt=.85, n=5)
    # Rückwärtiger Teil bis an den Lipsiusbau
    H = [(911.4, -268.6), (904.4, -269.6)]
    loc = lambda p: (p[0] - OX, p[1] - OZ)
    A = [pol(150, RP), loc((931.5, -268.5)), loc((922.7, -259.6)), loc((917.7, -265.0)), loc((915.1, -263.3)), loc((911.3, -265.2)), loc(H[0]), loc(H[1])]
    # Umlauf so, dass die Wände nach außen schauen (Bossen zur Terrasse, Ziegel zum Vorhof)
    ring_ = [P(0, B0 + .3), P(S0, B0 + .3)] + A
    dreh = flaeche2(ring_) > 0
    for p, q in zip(A, A[1:]):
        w = Wand([q, p] if dreh else [p, q])
        g.panel(w, 0, w.L, HOF - 2.4, YT, [], mat='Bossen' if p is A[0] else 'Ziegel', age=.7, ash=1.0)
    g.sweep('Stone', A[::-1] if dreh else A, [(a, YT + b) for a, b in KT], caps=True, age=.55, ash=0)
    fl = [P(0, B0 + .3), P(S0, B0 + .3)] + [pol(gr, RP - .4) for gr in range(-60, 151, 15)] + A[1:]
    deck_schraeg(g, fl, 11.95)
    g.kol([P(0, B0), P(S0, B0)][::-1] + A[::-1][:1] if False else ring(S0, 0, B0, 13), -3, 12)
    g.kol(GR(180, -180, RP + .3, 12)[:-1], -3, 14.4)
    g.kol([loc((931.5, -268.5)), loc((922.7, -259.6)), loc((911.3, -265.2)), P(-10, 4)], -3, 12)
    schmiedezaun(g, [P(-8.9, B0 - 2.5), P(-.4, B0 - 2.5)], TER)


def deck_schraeg(g, R, y):
    """flaches Zinkdach über unregelmäßigem Grundriss"""
    from stadtlib import deck
    deck(g, 'ZinkDach', R, y, [])


def vorplatz(g):
    """Lorbeerkugeln in Kübeln entlang der Front, wie sie im Sommerhalbjahr stehen"""
    rng = np.random.default_rng(5)
    for s in (2.4, 10.4, 18.4, 24.6, 30.8, 35.0, 52.0, 56.2, 62.4, 68.7, 77.4, 85.4):
        x, z = P(s, -2.6 if s < PB or s > 75 else -.9)
        kugelbaum(g, x, z, TER, rng)


def bau():
    g = Geo()
    fluegel(g, PB, M0, [15.4, 21.55, 27.7, 33.88], ['IKTINOS', 'PRAXITELES', 'POLYKLEITOS', 'LYSIPPOS'])
    fluegel(g, M1, 75.05, [53.1, 59.33, 65.56, 71.8], ['ERWIN V.STEINBACH', 'LIONARDO', 'MICHELANGELO', 'RAFFAEL'])
    pavillon(g, 0.0, -1, ['PHEIDIAS'], ('heil_a', 'juengling'), 'genius_a')
    pavillon(g, 75.05, 1, ['DUERER'], ('juengling', 'heil_d'), 'genius_b')
    mittelbau(g)
    hofseite(g)
    heben(g, [(5.3, 0), (23.0, .86), (26.5, .7), (31.0, .1)])            # Berichtigung nach der amtlichen Befliegung
    westtrakt(g)
    m = marke(g)
    osttrakt(g)
    heben(g, [(11.9, 0), (14.4, .35), (17.6, .9)], ab=m)
    vorplatz(g)
    return g


def strahler():
    """Fassadenlicht der Elbseite: Bodenstrahler vor Pavillons und Mittelbau"""
    L = []
    for s in (2.5, 10.5, 77.5, 85.5, 38.5, 48.5):
        x, z = P(s, -5.0)
        L.append(((x, TER + .3, z), 2600.0))
    for s in (18.4, 24.6, 30.8, 56.2, 62.4, 68.7):
        x, z = P(s, -2.2)
        L.append(((x, TER + .3, z), 1500.0))
    return L
