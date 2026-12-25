"""Auferstehungskirche Plauen, Dresden, Reckestraße 6 (Umbau 1902): Turm mit vier Uhrengiebeln und Umgangshelm an der Südwestecke, Querarme mit gebrochenen Ecken,
Staffelgiebel zwischen Schiff und Chor, polygonaler Chor mit Rundfenstern, Kranz niedriger Sakristeibauten mit zwei Treppentürmen.

Rahmen: x läuft nach Osten entlang des Firstes, z nach Süden, y über 29,67. Grundriss aus LoD2 (DESNATPU1000EzBy), Chor, Hauben und alle Höhen aus sieben gemeinsam gelösten
Fotokameras (±0,05 bis 0,3 m), Dächer gegen DOM1. LoD2 zieht die Nordkante des Turms 0,5 m zu weit nach Süden, legt First, Traufen und Chorspitze rund 1 m zu hoch, die Ostseite des Chores 1,5 m zu breit.
Nicht belegt: Südwand des Langhauses samt Anbau (Bäume), Nordgiebel des Westbaus, unterer Teil der Westfront, Ostuhr des Turms. Glasbilder des Chores nur als Farbeindruck, Figuren und Köpfe nur als Andeutung.
"""
from kirchenlib import *
from blasewitz import block, fuge
from briesnitz import gewaende
from loschwitz import platte, tuerblatt
import cotta
from cotta import Bau, balkon, flachop, g_poly, nah, rahmen, uhrblatt, versetzt
from fernlib import FERN_DUNKEL, FERN_PUTZ, FERN_STEIN, Fern
from plauenrh import ebene, saeule, traufe

INFO = {"file": "auferstehung.glb", "x": -1839.733, "z": 2353.201, "y": 29.67, "yaw": -.348, "teilhoehe": 28.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Auferstehungskirche Plauen: Turm mit Uhrengiebeln und Umgangshelm, Querarme, Staffelgiebel, Chor mit Rundfenstern"}
P, S, T, K, GL, H, EI = cotta.P, cotta.S, cotta.T, cotta.K, cotta.GL, cotta.H, cotta.EI       # Schlüssel der Bauteile von Cotta, bau() benennt sie am Ende um
BR, SF, RO, HO, GF = 'BruchPlauen', 'Schiefer', 'RotPlauen', 'TuerBraun', 'GlasChorPlauen'
ZI, PA = 'ZinkPlauen', 'PutzAltPlauen'                             # dunkles Falzzink der Hauben, ältere graue Putzfläche im Westgiebel
NAMEN = {P: 'PutzAuferstehung', S: 'SandPlauen', T: 'BiberAuferstehung', K: 'Zink', H: 'RahmenPlauen'}
SK, DU, ZK, PK, TK, KK = cotta.SK, cotta.DU, cotta.ZK, cotta.PK, cotta.TK, cotta.KK
FA, RP, XK, SFK = dict(ash=0, age=.14), dict(ash=0, age=.90), dict(ash=0, age=.90), dict(ash=1.0, age=.35)
TU, AF = dict(ash=0, age=.80), dict(ash=0, age=.46)                  # dunkler Werkstein an Turm und Westgiebel, ältere Putzfläche innerhalb der hellen Randstreifen
UK, SO = -1.2, 1.95                                                 # Unterkante der Mauern, Oberkante Bruchsteinsockel
TX, TZ, TH, TV = -19.93, 3.735, 3.05, 3.285                         # Turm 6,1 x 6,57 m: Nordkante nach zwei Fotos bei z .45, LoD2 legt sie auf .92
ZF, YF, MF = -.20, 19.85, 1.27                                      # First des Langhauses: Lage, Höhe, Neigung
QX, QZ, QY, TQ = 3.77, 7.80, 19.85, 10.45                           # Spitze der Querarme, Traufe
CX, CZ, CY = 14.90, -.08, 17.65                                     # Spitze des Chordachs
GX, GM_ = 12.85, -.10                                               # Ebene und Mitte des Staffelgiebels
WM = -2.64                                                          # Mitte des Westgiebels
QS = [(-3.32, 9.86), (-3.32, 10.58), (.35, 14.60), (6.43, 14.60), (10.61, 10.66), (10.61, 9.60)]
QN = [(10.61, -10.35), (10.61, -10.70), (6.43, -14.62), (.35, -14.62), (-3.20, -10.66), (-3.20, -7.40)]
CH = [(12.85, 5.40), (16.90, 5.40), (20.02, 2.30), (20.02, -2.46), (16.90, -5.56), (12.85, -5.56)]
PS = [(17.85, 8.09), (20.84, 8.09), (22.64, 6.36), (22.64, 3.40), (21.29, 2.06), (18.88, 2.06), (17.19, 3.77), (17.20, 6.18)]
PN = [(16.66, -6.40), (16.67, -3.87), (18.55, -2.01), (21.20, -2.01), (22.66, -3.40), (22.66, -6.05), (20.80, -7.95), (18.15, -7.95)]
HS, HN = (16.40, 8.50), (16.30, -7.25)                              # Achsen der Treppentürme
AS, AN = 1.06, 1.90
LUKEN = ((-15.39, .38), (-11.09, 2.21), (-4.34, 2.19))              # Dachluken der Südfläche nach Foto s
ROS = (8.15, 1.10)                                                     # Rundfenster des Chores: Mitte, Halbmesser
PP, PT = (6.62, 4.72)                                               # Spitze und Traufe der Pavillons

# Flanken der geschweiften Giebel (halbe Breite, Höhe): Ostgiebel, Westgiebel oben, Nordgiebel, Turm
FO = [(7.42, 8.0), (7.42, 10.70), (6.95, 10.95), (6.90, 11.30), (6.70, 11.65), (6.35, 12.0), (6.0, 12.35), (5.66, 12.70), (5.60, 13.46), (4.84, 13.60),
      (4.80, 14.0), (4.60, 14.38), (4.28, 14.78), (3.84, 15.20), (3.78, 15.82), (3.0, 15.96), (2.96, 16.35), (2.76, 16.75), (2.44, 17.10), (2.0, 17.50),
      (1.96, 18.38), (1.18, 18.50), (1.02, 19.0), (.80, 19.3), (.80, 19.55)]
FW = [(2.72, 14.0), (2.70, 14.55), (2.50, 14.95), (2.12, 15.20), (1.98, 15.60), (1.96, 15.98), (1.26, 16.06), (1.24, 16.60), (1.10, 17.10), (.85, 17.47),
      (.50, 17.72), (0.0, 17.85)]
FN = [(2.35, 11.0), (2.10, 11.7), (1.52, 12.4), (1.45, 13.30), (.85, 13.40), (.70, 14.1), (.45, 14.75), (0, 15.35)]
FT = [(TV, 25.9), (TV, 26.34), (3.16, 26.94), (2.78, 27.55), (2.45, 27.90), (2.42, 28.22), (2.02, 28.30), (1.92, 28.85), (1.62, 29.45), (1.34, 29.90),
      (1.30, 30.22), (.90, 30.32), (.86, 30.75), (.72, 31.10), (.45, 31.40), (0.0, 31.52)]


def acht(c, a):
    return lmlib.achteck(a, None, c)


def umlauf(d, breite, innen=0.0):
    """Teilstück einer Wandmitte"""
    return d - breite / 2, d + breite / 2


# ---------------------------------------------------------------- Fenster
def schlussstein(g, w, s, y0, y1, b0, b1, d=.075, k=SK):
    if lmlib.FLACH:
        return
    platte(g, w, [(s - b0 / 2, y0), (s - b1 / 2, y1), (s + b1 / 2, y1), (s + b0 / 2, y0)], 0, d, S, **k)


class Versatz(Op):
    """Öffnung mit nach außen versetztem Rand, gerechnet auf denselben Stützpunkten: Fase und Wandausschnitt schließen fugenlos"""

    def __init__(self, o, f, ds):
        s = o.ss(ds)
        m = np.sqrt(np.maximum(0, 1 - ((s - o.c) / (o.w / 2)) ** 2)) if o.kind != 'rect' else np.ones_like(s)
        self.X, self.Y = o.c + (s - o.c) * (1 + 2 * f / o.w), o.hi(s) + f * m
        self.c, self.w, self.y0, self.y1, self.kind, self.n = o.c, o.w + 2 * f, o.y0, o.y1, 'seg', o.n
        self.a, self.b, self.top = o.c - self.w / 2, o.c + self.w / 2, float(self.Y.max())
        self.rise = self.top - self.y1

    def ss(self, ds=1e9):
        return self.X

    def hi(self, s):
        return np.interp(s, self.X, self.Y)


def lichte(g, w, o, d, dep=.26, fase=.05, cols=1, rows=1):
    """lichte Öffnung mit gefaster Werksteinkante, Glas und dunklem Rahmen; liefert den Wandausschnitt"""
    if lmlib.GROB:
        if lmlib.FLACH:
            o.flach = True
        g.fenster(w, o, dep, d, None, S, GL, cols, rows, .035, .055, H, **SK)
        return o
    a = Versatz(o, fase, w.ds)
    p, q = o.contour(w.ds), a.contour(w.ds)
    n = (w.n[0][0], 0, w.n[0][1])
    for i in range(len(p) - 1):
        if math.dist(p[i], p[i + 1]) > 1e-4:
            fuge(g, S, [punkt(w, *q[i], d), punkt(w, *q[i + 1], d), punkt(w, *p[i + 1], d - fase), punkt(w, *p[i], d - fase)], n, **SK)
    g.dach(S, [punkt(w, a.a, o.y0, d), punkt(w, a.b, o.y0, d), punkt(w, o.b, o.y0, d - fase), punkt(w, o.a, o.y0, d - fase)], **SK)
    g.fenster(w, o, dep - fase, d - fase, None, S, GL, cols, rows, .035, .055, H, **SK)
    return a


def grossfenster(g, w, c, dy=0.0):
    """hohes Stichbogenfenster mit zwei kleinen Lichtern darunter, Sandsteinrahmen in rauem Putzfeld; liefert den Wandausschnitt"""
    f = lambda y: y + dy
    ops = [lichte(g, w, flachop(c, 1.90, f(5.68), f(8.40), 'seg', rise=.35, n=10), .035, dep=.36, cols=4, rows=8)]
    for q in (-1, 1):
        ops.append(lichte(g, w, flachop(c + q * .46, .68, f(3.78), f(4.90), 'seg', rise=.15, n=6), .035, dep=.32, cols=3, rows=5))
        schlussstein(g, w, c + q * .46, f(5.04), f(5.42), .15, .21, .06)
    rahmen(g, w, c - 1.18, c + 1.18, f(3.30), f(9.16), ops, .035)
    schlussstein(g, w, c, f(8.72), f(9.72), .40, .56, .09)
    for y, a in ((5.60, .98), (3.72, .84)):
        g.sweep(S, [(c - a, 0), (c + a, 0)], [(.035, f(y) - .14), (.10, f(y) - .08), (.12, f(y) - .02), (.035, f(y) + .03)], w=w, caps=True, smooth=False, **DU)
    o = flachop(c, 2.30, f(3.33), f(9.13))
    g.panel(w, c - 1.63, c + 1.63, f(2.95), f(9.72), [o], .012, P, **RP)
    if not lmlib.GROB:
        g.sweep(P, [(c - 1.63, f(2.95)), (c - 1.63, f(9.72)), (c + 1.63, f(9.72)), (c + 1.63, f(2.95))], [(0, 0), (0, .012)], w=w, plane='v', closed=True, smooth=False, **RP)
    return flachop(c, 3.20, f(2.99), f(9.68))


def rosenfenster(g, w, c):
    """Rundfenster des Chores über drei Bogenlichtern in gemeinsamer Bogenblende"""
    y = 8.15
    o = flachop(c, 2.30, 4.95, y, 'arch', n=26)
    a = gewaende(g, w, o, [(.32, 0), (.32, .05), (.08, .05), (.02, .0), (0, -.20)], S, SK, 0, 0, S, SK)
    ro = Op(c, 2.10, y - 1.05, y + 1.05, 'oval')
    kl = [flachop(c + q * .72, .56, 5.05, 6.46, 'arch', n=8) for q in (-1, 0, 1)]
    if lmlib.FLACH:
        g.scheibe(w, c, y, [(1.45, .04), (0, .041)], 14, S, **SK)
        g.scheibe(w, c, y, [(1.10, .08), (0, .081)], 14, GF, **ZK)
        return flachop(c, 2.0, 5, 6)
    s = o.ss(w.ds)
    V = [(o.a, o.y0)] + [(float(x), float(z)) for x, z in o.contour(w.ds)[1:-1]] + [(o.b, o.y0)]
    st = [p for p in V if p[1] >= y - 1e-6]
    giebelwand(g, w, sorted({round(p[0], 5): p for p in st}.values()), o.y0, [ro] + kl, -.20, S, **SK)
    g.sweep(S, ro.contour(w.ds), [(.10, -.20), (.09, -.13), (.02, -.13), (0, -.20), (0, -.34)], w=w, plane='v', closed=True, **SK)
    q = ro.ss(w.ds)
    g.between(w, q, ro.lo(q), ro.hi(q), -.33, GF, **ZK)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i in range(1, 8):
            z = y - 1.05 + 2.1 * i / 8
            h = ro.half(z)
            b = .035 if i in (4,) else .012
            g.box(w, c - h, c + h, z - b, z + b, -.33, -.29, EI, faces='ftb', **ZK)
        for x, b in ((-.36, .03), (.36, .03)):
            h = math.sqrt(1.05 ** 2 - x * x)
            g.box(w, c + x - b, c + x + b, y - h, y + h, -.33, -.28, EI, faces='flr', **ZK)
        g.grp = gr
    for e in kl:
        g.fenster(w, e, .16, -.20, None, S, GF, 2, 5, .02, .04, H, **SK)
    schlussstein(g, w, c, 9.22, 10.0, .42, .58, .10)
    for x in (-1, 1):
        if not lmlib.GROB:
            g.box(w, *sorted((c + x * 1.40, c + x * 1.62)), y - .22, y + .22, 0, .06, S, faces='flrtb', **SK)
    return a


def zwilling(g, w, c, b=.50, teil=.80, y0=3.03, y1=4.0, dy=0.0, n=2, rand=.20):
    """gekuppelte kleine Fenster der Sakristeien mit Vorhangbögen und Schlusssteinen"""
    m = (n - 1) * teil / 2 + b / 2 + rand
    ops = []
    for i in range(n):
        x = c + (i - (n - 1) / 2) * teil
        ops.append(lichte(g, w, flachop(x, b, y0 + dy, y1 - .10 + dy, 'seg', rise=.12, n=6), .035, dep=.26, cols=3 if b > .4 else 2, rows=5))
        schlussstein(g, w, x, y1 + .04 + dy, y1 + .36 + dy, .12, .19, .08)
    rahmen(g, w, c - m, c + m, y0 - .36 + dy, y1 + .26 + dy, ops, .035)
    g.sweep(S, [(c - m - .04, 0), (c + m + .04, 0)], [(.0, y0 - .42 + dy), (.08, y0 - .40 + dy), (.09, y0 - .33 + dy), (.035, y0 - .28 + dy)], w=w, caps=True, smooth=False, **DU)
    return flachop(c, 2 * m - .06, y0 - .33 + dy, y1 + .23 + dy)


def schlitz(g, w, c, y0, y1, b=.22):
    """schmales Treppenlicht mit Kielbogensturz"""
    o = flachop(c, b, y0, y1)
    rahmen(g, w, c - b / 2 - .13, c + b / 2 + .13, y0 - .16, y1 + .18, [lichte(g, w, o, .03, dep=.22, fase=.03)], .03)
    if not lmlib.FLACH:
        platte(g, w, [(c - .16, y1 + .17), (c, y1 + .40), (c + .16, y1 + .17)], 0, .03, S, **SK)
    return flachop(c, b + .20, y0 - .12, y1 + .14)


# ---------------------------------------------------------------- Mauern
def sockel(g, V, y=SO, zu=False):
    """Bruchsteinsockel mit Werksteinabdeckung entlang eines Mauerzugs"""
    if lmlib.FLACH:
        for a, b in zip(V[:-1], V[1:]):
            w = Wand([a, b])
            g.rect(w, 0, w.L, UK, y, 0, BR, **SK)
        return
    g.sweep(BR, V, [(0, UK), (.09, UK), (.09, y - .30), (0, y - .30)], closed=zu, smooth=False, caps=not zu, **SK)
    g.sweep(S, V, [(.09, y - .30), (.12, y - .30), (.12, y - .10), (0, y + .02)], closed=zu, smooth=False, caps=not zu, **DU)


def mauer(g, a, b, y1, ops=(), y0=None, k=PK, mat=P):
    w = Wand([a, b])
    g.panel(w, 0, w.L, SO - .02 if y0 is None else y0, y1, ops, 0, mat, **k)
    return w


def eckpfeiler(g, p, n, stufen, b, kopf=0.0):
    """Strebepfeiler über Eck: p = Mauerecke, n = Richtung nach außen, stufen = [(y0, y1, Vorsprung)] mit Zinkabdeckungen"""
    l = math.hypot(*n)
    n = (n[0] / l, n[1] / l)
    t = (n[1], -n[0])                                                # Laufrichtung der gedachten Wand
    w = Wand([(p[0] - 2 * t[0], p[1] - 2 * t[1]), (p[0] + 2 * t[0], p[1] + 2 * t[1])])
    if w.n[0][0] * n[0] + w.n[0][1] * n[1] < 0:
        w = Wand([(p[0] + 2 * t[0], p[1] + 2 * t[1]), (p[0] - 2 * t[0], p[1] - 2 * t[1])])
    s0, s1, tief = 2 - b / 2, 2 + b / 2, -.45
    for i, (y0, y1, d) in enumerate(stufen):
        q = stufen[i + 1][2] if i + 1 < len(stufen) else .0
        g.box(w, s0, s1, y0, y1, tief, d, P, faces='flr', **PK)
        h = (d - q) * 1.55
        a, e = s0 - .05, s1 + .05
        V = lambda *u: [punkt(w, *x) for x in u]
        g.dach(ZI, V((a, y1, d + .09), (e, y1, d + .09), (e, y1 + h, q), (a, y1 + h, q)), **KK)
        for s, r in ((a, -1), (e, 1)):
            g_poly(g, S, V((s, y1, tief), (s, y1, d + .09), (s, y1 + h, q), (s, y1 + h, tief)), (w.t[0][0] * r, w.t[0][1] * r), **DU)
            g_poly(g, S, V((s, y1 - .22, tief), (s, y1 - .22, d + .09), (s, y1, d + .09), (s, y1, tief)), (w.t[0][0] * r, w.t[0][1] * r), **DU)
        g.rect(w, a, e, y1 - .22, y1, d + .09, S, **DU)
        g.poly(S, V((a, y1 - .22, tief), (e, y1 - .22, tief), (e, y1 - .22, d + .09), (a, y1 - .22, d + .09)), n=(0, -1, 0), **DU)
    if kopf and not lmlib.FLACH:                                     # kleiner Giebelkopf über der Abdeckung
        y = stufen[-1][1]
        d = stufen[-1][2]
        m = 2.0
        platte(g, w, [(m - b * .36, y + .05), (m - b * .30, y + kopf), (m, y + kopf * .80), (m + b * .30, y + kopf), (m + b * .36, y + .05)], tief, d * .55, S, **XK)
    g.box(w, s0 - .04, s1 + .04, UK, SO, tief, stufen[0][2] + .09, BR, faces='flrt', **SK)


def querarm(g, V, seite):
    """Mauern eines Querarms: drei Fenster in den Schrägseiten und in der Stirn"""
    for i, (a, b) in enumerate(zip(V[:-1], V[1:])):
        l = math.dist(a, b)
        w = Wand([a, b])
        ops = [grossfenster(g, w, l / 2)] if l > 4 else []
        g.panel(w, 0, l, SO - .02, TQ, ops, 0, P, **PK)
    ecken = [p for p in V if abs(p[1]) > 10.5 and -3.4 < p[0] < 10.7]
    for p in ecken:
        r = (p[0] - QX, p[1] - math.copysign(8.1, p[1]))
        eckpfeiler(g, p, r, [(SO, 4.80, .92), (4.80, 8.25, .52)], .74)
    traufe(g, [(-3.32, 7.05)] + V[1:-1] + [(10.61, 7.35)] if seite > 0 else [(10.61, -7.45)] + V[1:-1] + [(-3.20, -7.45)], TQ)


def langhaus(g):
    # Nordseite
    w = Wand([(-6.69, -6.60), (-16.95, -6.60)])
    g.panel(w, 0, w.L, SO - .02, 11.0, [grossfenster(g, w, 5.20, .60)], 0, P, **PK)
    traufe(g, [(-6.95, -6.60), (-16.95, -6.60)], 11.12)
    w = Wand([(-3.20, -7.40), (-6.69, -7.40)])
    o = flachop(2.70, 1.0, SO - .02, 3.75, 'arch', n=10)
    a = gewaende(g, w, o, [(.30, 0), (.30, .06), (.05, .02), (0, -.25)], S, SK, 0, 0, S, SK)
    tuerblatt(g, w, o, 3.70, 2, .27, HO)
    k = zwilling(g, w, 1.10, .46, .70, 4.55, 5.75)
    for i, y in enumerate((SO - .02, 1.63, 1.33, 1.03)):              # Stufen vor der Tür
        g.box(w, 1.92, 3.48, UK, y, -.25 if i == 0 else 0, .34 + .30 * i, S, faces='flrt', **DU)
    g.panel(w, 0, w.L, SO - .02, 9.95, [a, k], 0, P, **PK)
    traufe(g, [(-3.20, -7.40), (-6.69, -7.40), (-6.69, -6.60)], 10.12, False)
    mauer(g, (-6.69, -7.40), (-6.69, -6.60), 11.0)
    # Südseite samt Anbau: nicht belegt, nach der Nordseite ergänzt
    w = Wand([(TX + TH, 7.30), (-6.67, 7.30)])
    g.panel(w, 0, w.L, SO - .02, 9.65, [grossfenster(g, w, 5.10, -.12)], 0, P, **PK)
    giebelwand(g, Wand([(TX + TH, 7.02), (TX + TH, 7.30)]), [(0, 10.66), (.28, 10.30)], SO - .02, (), 0, P, **PK)
    traufe(g, [(TX + TH, 7.30), (-6.9, 7.30)], 9.79)
    w = Wand([(-6.67, 7.30), (-6.67, 9.86)])
    giebelwand(g, w, [(0, 9.98), (w.L, 6.72)], SO - .02, (), 0, P, **PK)
    w = Wand([(-6.67, 9.86), (-3.32, 9.86)])
    g.panel(w, 0, w.L, SO - .02, 6.45, [zwilling(g, w, w.L / 2)], 0, P, **PK)
    traufe(g, [(-6.67, 9.86), (-3.32, 9.86)], 6.53)
    mauer(g, (-3.32, 6.90), (-3.32, 9.86), TQ, y0=6.0)                # Querarm über dem Anbaudach
    # Westbau: Nordgiebel nicht belegt
    mauer(g, (-16.95, -6.60), (-16.95, -7.40), 11.16)
    # Wandstücke zwischen Querarmen und Staffelgiebel
    mauer(g, (10.61, 9.60), (10.61, 7.30), TQ, y0=6.5)
    mauer(g, (10.61, 7.30), (GX, 7.30), 9.72, y0=6.5)
    traufe(g, [(10.61, 7.30), (GX - .40, 7.30)], 9.79)
    mauer(g, (GX, -7.40), (10.61, -7.40), 10.05, y0=6.5)
    mauer(g, (10.61, -7.40), (10.61, -10.35), TQ, y0=6.5)
    traufe(g, [(GX - .40, -7.40), (10.61, -7.40)], 10.12)
    for z, q, y in ((7.30, 1, 9.79), (-7.40, -1, 10.12)):            # Stirn des Dachüberstands am Staffelgiebel
        g_poly(g, S, [(GX - .40, y, z), (GX - .40, y, z + q * .42), (GX - .40, y + .53, z)], (1, 0), **SK)


# ---------------------------------------------------------------- Giebel
def kniestein(g, w, a, b, y, dick, kug=.19, h=.30, k=XK, kk=None):
    """Kragstein mit Deckplatte auf einer Giebelstaffel, dazu eine Kugel"""
    a, b = sorted((a, b))
    if lmlib.FLACH:
        g.box(w, a, b, y - h, y, -dick - .05, .16, S, faces='flrtb', **k)
        return
    block(g, w, a + .10, b - .10, y - h - .10, y - .20, -dick - .03, .10, S, **k)
    block(g, w, a + .05, b - .05, y - .20, y - .09, -dick - .08, .17, S, **k)
    block(g, w, a, b, y - .09, y, -dick - .12, .23, S, **k)
    if kug:
        c = w.xz((a + b) / 2, -dick / 2 + .02)
        g.lathe(S, c, [(.10, y - .01), (.08, y + .07), (.05, y + .10)], 8, **k)
        kugel(g, c, y + .08 + kug, kug, S, 10, **(kk or k))


def giebel(g, w, m, F, y0, ops=(), R=None, dick=.45, k=PK, feld_=None, rand=.55, hinten=None, ab=0, abr=None, breite=.16, fmat=P):
    """geschweifter Giebel mit den Flanken F = [(halbe Breite, y)] von unten nach oben (R rechts): heller Randstreifen um die ältere Putzfläche feld_,
    Rückseite erst ab hinten, Abdeckung der Flanken ab Punkt ab (rechts abr)"""
    R = R or F
    if lmlib.FLACH:
        F, R = F[:ab + 1] + duenn(F[ab:], .16)[1:], R[:(ab if abr is None else abr) + 1] + duenn(R[ab if abr is None else abr:], .16)[1:]
        k = feld_ or k
    raster, lmlib.RASTER = lmlib.RASTER, 1e9 if lmlib.FLACH else lmlib.RASTER
    abr = ab if abr is None else abr
    V = [(m - x, y) for x, y in F] + [(m + x, y) for x, y in reversed(R)]
    q = {}
    for s, y in V:                                                    # senkrechte Kanten: der höhere Punkt zählt
        q[round(s, 5)] = max(y, q.get(round(s, 5), -9e9))
    V = sorted(q.items())
    giebelwand(g, w, V, y0, ops, 0, fmat if lmlib.FLACH else P, **k)
    if feld_ and not lmlib.GROB:
        I = [(m - x + rand, y - .10) for x, y in F if x > rand + .12] + [(m + x - rand, y - .10) for x, y in reversed(R) if x > rand + .12]
        giebelwand(g, w, I, y0, ops, .012, fmat, **feld_)
    h = y0 if hinten is None else hinten
    v = Wand([w.xz(w.L, -dick), w.xz(0, -dick)])
    giebelwand(g, v, [(w.L - s, y) for s, y in reversed(V)], h, (), 0, P, **PK)
    lmlib.RASTER = raster
    for q, A in ((-1, F[:ab + 1]), (1, R[:abr + 1])):                # Stirnseiten unterhalb der Abdeckung
        for (a, y), (b, z) in zip(A[:-1], A[1:]):
            if abs(a - b) < 1e-6 and z > h:
                s = m + q * a
                u = Wand([w.xz(s, -dick), w.xz(s, 0)] if q < 0 else [w.xz(s, 0), w.xz(s, -dick)])
                g.rect(u, 0, u.L, max(y, min(h, z)) if y > h else min(h, z), z, 0, P, **PK)
    for q, A in ((-1, F[ab:]), (1, R[abr:])):
        L = [(m + q * x, y) for x, y in A]
        if lmlib.FLACH:
            for (a, y), (b, z) in zip(L[:-1], L[1:]):
                l = math.hypot(b - a, z - y)
                n = np.array(w.t[0]) * (z - y) / l * q
                g.poly(S, [punkt(w, a, y, 0), punkt(w, b, z, 0), punkt(w, b, z, -dick), punkt(w, a, y, -dick)], n=(n[0], -(b - a) / l * q, n[1]), **TU)
        else:
            giebelkante(g, w, L if q < 0 else L[::-1], breite, .10, dick + .03, S, **TU)


@nah
def stufenquader(g, w, m, F, k=TU, d=.03, b=.40, h=.30):
    """getreppte Quader unter den geschwungenen Flanken"""
    fy = sorted((p[1], p[0]) for p in F)
    n = max(2, int(round((F[-1][1] - F[0][1]) / h)))
    ys = np.linspace(F[0][1], F[-1][1], n + 1)
    hx = lambda t: float(np.interp(t, [q[0] for q in fy], [q[1] for q in fy]))
    for i in range(n):
        o = min(hx(ys[i]), hx(ys[i + 1])) - .02
        e = max(0, o - b - (.10 if i % 2 else 0))
        for q in (-1, 1):
            u, v = sorted((m + q * e, m + q * o))
            g.box(w, u, v, ys[i] + .006, ys[i + 1] - .006, 0, d, S, faces='flrtb', **k)


def staffelgiebel(g):
    """Giebel zwischen Schiff und Chor mit fünf Kragsteinpaaren und bekrönender Ädikula"""
    w = Wand([(GX, 7.35), (GX, -7.55)])
    m = 7.35 - GM_
    F = FO
    giebel(g, w, m, F, 4.0, dick=.48, ab=1)
    for x0, x1, y in ((7.50, 6.44, 11.0), (5.68, 4.84, 13.56), (3.84, 3.00, 15.92), (2.04, 1.18, 18.48)):
        for q in (-1, 1):
            kniestein(g, w, m + q * x0, m + q * x1, y, .48)
    for a, b in ((2, 8), (9, 14), (15, 20)):
        stufenquader(g, w, m, F[a:b + 1], h=.36)
    if not lmlib.FLACH:                                               # Werksteinpfeiler am Giebelfuß
        for q in (-1, 1):
            for i in range(9):
                g.box(w, *sorted((m + q * 7.42, m + q * (6.72 - .12 * (i % 2)))), 7.30 + i * .37, 7.66 + i * .37, 0, .09, S, faces='flrtb', **TU)
    # Ädikula: Pfeilerblock mit Nische, Schneckenwangen, Rundbogenverdachung und Knauf
    for v, r in ((w, 1), (Wand([w.xz(w.L, -.48), w.xz(0, -.48)]), 0)):
        c = m if r else w.L - m
        ops = []
        if r and not lmlib.FLACH:
            o = Op(c, .42, 19.75, 20.25, 'arch', n=8)
            feld(g, v, o, .16, S, .06, **XK)
            ops = [o]
        g.panel(v, c - .64, c + .64, 19.40, 20.62, ops, .06, S, **XK)
    for q in (-1, 1):
        v = Wand([w.xz(m + q * .64, .06 if q > 0 else -.54), w.xz(m + q * .64, -.54 if q > 0 else .06)])
        g.rect(v, 0, v.L, 19.40, 20.62, 0, S, **XK)
        V = [(m + q * .62, 19.42), (m + q * 1.16, 19.42), (m + q * 1.28, 19.70), (m + q * 1.06, 19.98), (m + q * .82, 20.08), (m + q * .70, 20.50), (m + q * .62, 20.52)]
        V = V if q < 0 else V[::-1]
        platte(g, w, V, -.44, -.04, S, **XK)
        v = Wand([w.xz(w.L, -.44), w.xz(0, -.44)])
        flaeche(g, v, [(w.L - s, y) for s, y in V[::-1]], 0, S, **XK)
    N = [(m - .98, 20.60), (m - .90, 20.78), (m - .52, 20.98), (m, 21.08), (m + .52, 20.98), (m + .90, 20.78), (m + .98, 20.60)]
    giebelwand(g, w, N, 20.58, (), .20, S, **XK)
    v = Wand([w.xz(w.L, -.68), w.xz(0, -.68)])
    giebelwand(g, v, [(w.L - s, y) for s, y in N[::-1]], 20.58, (), 0, S, **XK)
    regel(g, S, [punkt(w, s, y, .20) for s, y in N], [punkt(w, s, y, -.68) for s, y in N], True, 1, **XK)
    g.poly(S, [punkt(w, m - .98, 20.58, .20), punkt(w, m + .98, 20.58, .20), punkt(w, m + .98, 20.58, -.68), punkt(w, m - .98, 20.58, -.68)], n=(0, -1, 0), **XK)
    c = w.xz(m, -.24)
    fernprofil(g, S, c, [(.30, 21.0), (.30, 21.40), (.46, 21.50), (.46, 21.66), (.22, 21.86), (0, 21.88)], 8, **XK)


def westgiebel(g):
    """Eingangsseite: geschweifter Giebel mit Steinkreuz, Rundfenster und drei Blendbögen (Maße aus dem Steilfoto T)"""
    w = Wand([(TX - TH, -7.40), (TX - TH, TZ - TV)])
    m = WM + 7.40
    O = FW
    F = [(m, 9.6), (m, 10.9), (3.95, 11.6), (3.50, 12.6), (3.42, 13.92)] + O
    R = [(w.L - m, 9.6), (w.L - m, 13.92)] + O
    ro = flachop(m, .92, 12.45, 13.37, 'oval')
    bl = [flachop(m + .08 + q * 1.07, .83, 6.1, 9.885, 'arch', n=12) for q in (-1, 0, 1)]
    if lmlib.FLACH:
        ro.flach = True
        for o in bl:
            o.flach = True
    giebel(g, w, m, F, SO - .02, [ro] + bl, R, .46, FA, dict(ash=0, age=.45), .55, 8.0, ab=1, abr=2, fmat=PA)
    if not lmlib.FLACH:
        g.sweep(S, ro.contour(w.ds), [(.21, 0), (.21, .06), (.05, .06), (0, .02), (0, -.28)], w=w, plane='v', closed=True, **TU)
        for x, y, b, h in ((0, .66, .13, .15), (0, -.66, .11, .13), (.66, 0, .13, .11), (-.66, 0, .13, .11)):
            g.box(w, m + x - b, m + x + b, 12.91 + y - h, 12.91 + y + h, 0, .10, S, faces='flrtb', **TU)
    s = ro.ss(w.ds)
    g.between(w, s, ro.lo(s), ro.hi(s), -.26 if not lmlib.FLACH else .05, 'GlasMilch', **ZK)
    for o in bl:
        if lmlib.FLACH:
            continue
        g.sweep(S, o.contour(w.ds), [(.12, 0), (.12, .06), (0, .06), (0, -.12)], w=w, plane='v', caps=True, **TU)
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), -.11, P, **FA)
        g.dach(S, [punkt(w, o.a, o.y0, .0), punkt(w, o.b, o.y0, .0), punkt(w, o.b, o.y0 + .04, -.12), punkt(w, o.a, o.y0 + .04, -.12)], **DU)
        schlussstein(g, w, o.c, o.top + .02, o.top + .46, .20, .30, .10, TU)
    g.sweep(S, [(m - 1.70, 0), (m + 1.86, 0)], [(0, 5.86), (.10, 5.92), (.12, 6.04), (0, 6.12)], w=w, caps=True, smooth=False, **DU)
    for q in (-1, 1):
        kniestein(g, w, m + q * 2.70, m + q * 3.46, 14.26, .46)
        kniestein(g, w, m + q * 1.24, m + q * 2.06, 16.12, .46)
    stufenquader(g, w, m, O[1:6])
    stufenquader(g, w, m, O[7:12], b=.44)
    if not lmlib.GROB:                                                # Kragstein unter dem Kreuz
        platte(g, w, [(m - .16, 16.87), (m - .30, 17.92), (m + .30, 17.92), (m + .16, 16.87)], 0, .26, S, **XK)
    block(g, w, m - .32, m + .32, 17.60, 17.95, -.62, .22, S, **XK)
    block(g, w, m - .43, m + .43, 17.95, 18.10, -.70, .32, S, **XK)
    steinkreuz(g, w, m, 18.09, 19.50, .70, .27, -.16)
    if not lmlib.GROB:
        g.tube(K, [punkt(w, 7.75, 13.9, .12), punkt(w, 7.75, 1.7, .12)], .06, 7, **KK)


def steinkreuz(g, w, m, y0, y1, arm, b, d):
    """Kreuz mit kleeblattförmigen Enden"""
    c = w.xz(m, d)
    kreuz(g, (c[0], c[1]), y0, y1, arm, y0 + (y1 - y0) * .48, b * .86, .24, S, 'z', **XK)
    if not lmlib.GROB:
        for s, y in ((m - arm + .05, y0 + (y1 - y0) * .48), (m + arm - .05, y0 + (y1 - y0) * .48), (m, y1 - .13)):
            kugel(g, w.xz(s, d), y, .155, S, 8, **XK)


def nordgiebel(g):
    """Giebel des Westbaus zur Nordseite, nicht belegt: schlicht nach dem Vorbild der Westseite"""
    w = Wand([(-16.95, -7.40), (TX - TH, -7.40)])
    m = w.L / 2
    F = [(m, 9.6), (m, 10.9)] + FN
    z = zwilling(g, w, m, .62, 1.0, 5.6, 7.6)
    ro = flachop(m, .80, 11.2, 12.0, 'oval')
    if lmlib.FLACH:
        ro.flach = True
    giebel(g, w, m, F, SO - .02, [ro, z], None, .46, hinten=8.0, ab=1)
    if not lmlib.FLACH:
        g.sweep(S, ro.contour(w.ds), [(.18, 0), (.18, .06), (0, .06), (0, -.26)], w=w, plane='v', closed=True, **DU)
    s = ro.ss(w.ds)
    g.between(w, s, ro.lo(s), ro.hi(s), -.24 if not lmlib.FLACH else .05, GL, **ZK)
    for x0, x1, y in ((m + .06, 2.30, 11.04), (1.56, .82, 13.44)):
        for q in (-1, 1):
            kniestein(g, w, m + q * x0, m + q * x1, y, .46)
    c = w.xz(m, -.22)
    kugel(g, c, 15.62, .22, S, 10, **XK)


# ---------------------------------------------------------------- Turm
def turmseite(g, w, i):
    """Schallfenster mit Uhr in gemeinsamer Bogenblende, Balkon, darüber der geschweifte Giebel"""
    m = w.L / 2
    f = m / TV
    y0, yb = 19.95, 24.62
    o = flachop(m, 2.10, y0, yb, 'arch', n=24)
    a = gewaende(g, w, o, [(.24, 0), (.24, .07), (.05, .07), (0, .02), (0, -.32)], S, TU, 0, 0, S, TU)
    sl = [flachop(m + q * .53, .86, y0 + .02, 22.98, 'arch', n=10 if not lmlib.FLACH else 4) for q in (-1, 1)]
    if lmlib.FLACH:
        for e in sl:
            g.fenster(w, e, .3, .02, None, S, HO, 1, 1, .04, .05, H, **DU)
        g.scheibe(w, m, yb, [(1.22, .06), (0, .061)], 10, S, **TU)
        g.scheibe(w, m, yb, [(.95, .10), (0, .101)], 10, 'Zifferblatt', **ZK)
    else:
        V = sorted({round(float(p[0]), 5): (float(p[0]), float(p[1])) for p in o.contour(w.ds) if p[1] >= yb - 1e-6}.values())
        giebelwand(g, w, V, y0, sl, -.32, P, **FA)
        for e in sl:
            g.fenster(w, e, .42, -.32, None, S, HO, 1, 1, .04, .05, None, **FA)
            lamellen(g, w, e, .40 + .32, HO, .24)
        g.box(w, m - .09, m + .09, y0, 23.2, -.32, -.24, S, faces='flr', **SK)
        uhrblatt(g, Wand([w.xz(0, -.24), w.xz(w.L, -.24)]), m, yb, .93, ((8.68, 4.68), (4.05, 1.4), (1.6, 7.4), (10.4, 11.0))[i])
        for q in (-1, 1):                                            # Kämpfersteine der Blende
            g.box(w, *sorted((m + q * 1.27, m + q * 1.48)), 24.30, 24.62, 0, .08, S, faces='flrtb', **TU)
    schlussstein(g, w, m, 25.86, 26.26, .40, .54, .14, TU)
    balkon(g, w, m, 1.42, 18.72, 19.95, 0, (m - 1.0, m + 1.0), TU, .82, .70)
    for s, r in ((0, 1), (w.L, -1)):                                 # helle Putzstreifen an den Ecken
        q = sorted((s - r * .022, s + r * .80))                      # über die Ecke hinaus, damit beide Streifen aneinanderstoßen
        if not lmlib.GROB:
            g.rect(w, q[0], q[1], SO, 25.3, .022, P, **FA)
            c = s + r * .80
            v = Wand([w.xz(c, .022), w.xz(c, 0)]) if r > 0 else Wand([w.xz(c, 0), w.xz(c, .022)])
            g.rect(v, 0, v.L, SO, 25.3, 0, P, **FA)
    ops = [a]
    if i == 0:                                                       # Südseite: kleines Fenster unter dem Balkon
        ops.append(schlitz(g, w, m, 15.0, 16.3, .40))
    if i == 3:                                                       # Westseite: Rundbogentür am Fuß
        t = flachop(m, 1.30, SO - .02, 4.1, 'arch', n=14)
        ops.append(gewaende(g, w, t, [(.34, 0), (.34, .08), (.06, .04), (0, -.30)], S, SK, 0, 0, S, SK))
        tuerblatt(g, w, t, 4.05, 2, .32, HO)
        ops.append(schlitz(g, w, m, 8.0, 9.3, .40))
        for j, y in enumerate((SO - .02, 1.70)):
            g.box(w, m - 1.0, m + 1.0, UK, y, -.30 if j == 0 else 0, .36 + .32 * j, S, faces='flrt', **DU)
    F = FT
    F = [(x * f, y) for x, y in F]
    ops.append(schlitz(g, w, m, 27.85, 28.60, .20))
    giebel(g, w, m, F, SO - .02, ops, None, .42, FA, AF, .62, 26.3, ab=1)
    for q in (-1, 1):
        kniestein(g, w, m + q * 2.58 * f, m + q * 2.02 * f, 28.47, .42, .15, .24, XK, dict(ash=0, age=.30))
        kniestein(g, w, m + q * 1.42 * f, m + q * .94 * f, 30.50, .42, 0, .22)
    for j, k in ((1, 5), (6, 10), (11, 15)):
        stufenquader(g, w, m, F[j:k + 1], b=.40 if j < 11 else .30)
    block(g, w, m - .56, m + .56, 30.62, 30.95, -.46, .13, S, **XK)
    c = w.xz(m, -.20)
    if lmlib.GROB:
        fernprofil(g, S, c, [(.36, 31.2), (.38, 31.9), (.10, 32.2), (0, 33.15)], 4, **XK)
    else:
        g.lathe(S, c, [(.20, 31.30), (.34, 31.50), (.40, 31.80), (.30, 32.02), (.35, 32.08), (.33, 32.16), (.15, 32.24), (.02, 33.15)], 8, **XK)
    return w


def balken(g, p, o, l, b0, h0, b1, h1, y, k):
    """Wasserspeier: verjüngter Steinbalken von p in Richtung o, Oberkante y"""
    t = (-o[1], o[0])
    P_ = lambda r, s, h: (p[0] + o[0] * r + t[0] * s, y - h, p[1] + o[1] * r + t[1] * s)
    A = [P_(-.3, -b0, 0), P_(-.3, b0, 0), P_(l, b1, 0), P_(l, -b1, 0)]
    B = [P_(-.3, -b0, h0), P_(-.3, b0, h0), P_(l, b1, h1), P_(l, -b1, h1)]
    g.poly(S, A, n=(0, 1, 0), **k)
    g.poly(S, B, n=(o[0] * .2, -1, o[1] * .2), **k)
    g_poly(g, S, [A[1], A[2], B[2], B[1]], t, **k)
    g_poly(g, S, [A[0], A[3], B[3], B[0]], (-t[0], -t[1]), **k)
    g_poly(g, S, [A[2], A[3], B[3], B[2]], o, **k)


def turm(g):
    Q = quadrat(TX, TZ, TH, TV)
    for i in range(4):
        turmseite(g, Wand([Q[i], Q[(i + 1) % 4]]), i)
    # Schiefersockel hinter den Giebeln, vier Ecktürmchen, Wasserspeier
    I = quadrat(TX, TZ, TH - .30, TV - .30)
    g.poly(SF, [(x, 26.45, z) for x, z in I], n=(0, 1, 0), **SFK)
    c = (TX, TZ)
    A = [(2.86, 26.4), (2.84, 30.0), (2.68, 31.5), (2.44, 32.9), (2.13, 34.3), (1.84, 35.6), (1.62, 36.58)]
    if lmlib.FLACH:
        A = [A[0], A[2], A[4], A[6]]
    for (a, y), (b, z) in zip(A[:-1], A[1:]):
        dach_ring(g, SF, [(acht(c, a), y), (acht(c, b), z)], **SFK)
    for qx in (-1, 1):
        for qz in (-1, 1):
            e = (TX + qx * 2.45, TZ + qz * 2.51)
            for w in seiten(acht(e, .62)):
                g.rect(w, 0, w.L, 26.2, 29.10, 0, SF, **SFK)
                g.rect(w, 0, w.L, 29.10, 29.84, .03 if not lmlib.GROB else 0, RO, ash=0, age=.35)
                if not lmlib.GROB:
                    g.scheibe(w, w.L / 2, 29.46, [(.13, .036), (0, .037)], 8, GL, **ZK)
            if not lmlib.FLACH:
                g.sweep(RO, acht(e, .62), [(0, 29.04), (.07, 29.08), (.07, 29.16), (0, 29.20)], closed=True, smooth=False, ash=0, age=.30)
                g.sweep(RO, acht(e, .62), [(0, 29.70), (.07, 29.76), (.13, 29.84), (.13, 29.90), (0, 29.92)], closed=True, smooth=False, ash=0, age=.30)
            dach_ring(g, SF, [(acht(e, .76), 29.88), (acht(e, .56), 30.35), (acht(e, .36), 31.5), (acht(e, .06), 33.60)] if not lmlib.FLACH else [(acht(e, .76), 29.84), (acht(e, .05), 33.60)], **SFK)
            kugel(g, e, 33.72, .10, ZI, 8, **KK)
            if not lmlib.GROB:
                g.tube(EI, [(e[0], 33.7, e[1]), (e[0], 34.80, e[1])], .022, 5, **ZK)
                g.lathe(EI, e, [(.0, 34.18), (.09, 34.28), (0, 34.40)], 6, **ZK)
                for a in (0, 1):
                    g.tube(EI, [(e[0] - .16 * a, 34.55, e[1] - .16 * (1 - a)), (e[0] + .16 * a, 34.55, e[1] + .16 * (1 - a))], .016, 4, **ZK)
            # Kragsteine an den Turmecken, darauf die Wasserspeier
            for u, v, ein, aus in ((26.05, 26.36, .80, .22), (25.55, 26.05, .66, .14), (25.05, 25.55, .46, .07)):
                b = (ein + aus) / 2
                g.kasten_((TX + qx * (TH + aus - b), TZ + qz * (TV + aus - b)), b, u, v, XK)
            r = math.sqrt(.5)
            balken(g, (TX + qx * TH, TZ + qz * TV), (qx * r, qz * r), 1.22, .19, .40, .13, .22, 26.37, XK)
    if not lmlib.GROB:                                                # weiß abgesetzte Zacken in der Schieferdeckung unter dem Umgang
        gr, g.grp = g.grp, 'nah'
        for u, v in zip(seiten(acht(c, 1.88)), seiten(acht(c, 1.655))):
            q = lambda w_, s, y: punkt(w_, s, y, .015)
            for s in (0, u.L):
                g.tube(K, [q(u, s, 35.42), q(v, v.L / 2, 36.46)], .022, 4, **ZK)
        g.grp = gr
    # roter Umgang
    for w in seiten(acht(c, 1.64)):
        o = Op(w.L / 2, .74, 37.10, 37.56, 'oval', n=14)
        g.panel(w, 0, w.L, 36.55, 38.0, [] if lmlib.GROB else [o], 0, RO, ash=0, age=.35)
        if lmlib.GROB:
            g.scheibe(w, w.L / 2, 37.33, [(.27, .05), (0, .051)], 8, 'GlasMilch', **ZK)
        else:
            g.sweep(RO, o.contour(w.ds), [(.08, 0), (.08, .05), (0, .05), (0, -.10)], w=w, plane='v', closed=True, ash=0, age=.20)
            s = o.ss(w.ds)
            g.between(w, s, o.lo(s), o.hi(s), -.09, 'GlasMilch', **ZK)
    g.sweep(RO, acht(c, 1.64), [(0, 36.50), (.08, 36.54), (.10, 36.66), (.04, 36.74), (0, 36.78)], closed=True, smooth=False, ash=0, age=.30)
    g.sweep(RO, acht(c, 1.64), [(0, 37.78), (.08, 37.84), (.10, 37.98), (.22, 38.08), (.26, 38.18), (.36, 38.26), (.38, 38.34), (.0, 38.36)], closed=True, smooth=False, ash=0, age=.30)
    B = [(2.03, 38.34), (1.94, 38.55), (1.64, 38.86), (1.34, 39.20), (1.20, 39.65), (1.02, 42.50), (.75, 44.55), (.49, 46.60), (.27, 48.7)]
    if lmlib.FLACH:
        B = [B[0], B[2], B[4], B[5], B[8]]
    for (a, y), (b, z) in zip(B[:-1], B[1:]):
        dach_ring(g, SF, [(acht(c, a), y), (acht(c, b), z)], **SFK)
    dach_ring(g, ZI, [(acht(c, .285), 48.66), (acht(c, .10), 51.35)], **KK)
    for w in seiten(quadrat(TX, TZ, .80)):                           # vier Dachluken im Spitzhelm
        m = w.L / 2
        for s, r in ((m - .27, -1), (m + .27, 1)):
            g_poly(g, SF, [punkt(w, s, 43.45, -.30), punkt(w, s, 43.45, .34), punkt(w, s, 44.12, .34), punkt(w, s, 44.12, -.30)], (w.t[0][0] * r, w.t[0][1] * r), **SFK)
        g.rect(w, m - .27, m + .27, 43.45, 44.12, .34, SF, **SFK)
        if not lmlib.GROB:
            g.rect(w, m - .15, m + .15, 43.58, 44.0, .345, GL, **ZK)
        q = lambda s, y, d: punkt(w, m + s, y, d)
        g.dach(SF, [q(-.36, 44.10, .44), q(.36, 44.10, .44), q(.16, 44.50, -.2), q(-.16, 44.50, -.2)], **SFK)
        g.poly(SF, [q(-.36, 44.10, .44), q(.36, 44.10, .44), q(.36, 44.10, -.2), q(-.36, 44.10, -.2)], n=(0, -1, 0), **SFK)
        for r in (-1, 1):
            g.dach(SF, [q(r * .36, 44.10, .44), q(r * .36, 44.10, -.2), q(r * .16, 44.50, -.2)], **SFK)
        g.poly(SF, [q(-.27, 43.45, -.3), q(.27, 43.45, -.3), q(.27, 43.45, .34), q(-.27, 43.45, .34)], n=(0, -1, 0), **SFK)
    kugel(g, c, 51.82, .50, 'Gold', 14)
    wetterfahne(g, c)


def wetterfahne(g, c):
    """Stange mit Schriftband und Kreuzblüte; der Fisch der Fahne nur im Umriss"""
    g.tube(EI, [(c[0], 52.2, c[1]), (c[0], 57.3, c[1])], .055 if not lmlib.GROB else .09, 6 if not lmlib.GROB else 4, **ZK)
    w = Wand([(c[0] - 2, c[1] + .015), (c[0] + 2, c[1] + .015)])
    v = Wand([w.xz(4, -.03), w.xz(0, -.03)])
    V = [(1.0, 54.42), (1.05, 54.72), (1.32, 54.62), (1.55, 54.98), (1.80, 54.80), (2.6, 54.74), (2.62, 54.90), (3.02, 54.66), (2.62, 54.42), (2.6, 54.58), (1.85, 54.56), (1.5, 54.36)]
    flaeche(g, w, V, 0, EI, **ZK)
    flaeche(g, v, [(4 - s, y) for s, y in V[::-1]], 0, EI, **ZK)
    if not lmlib.GROB:
        for y, r in ((56.35, .30), (55.55, .16)):
            g.tube(EI, [(c[0] - r, y, c[1]), (c[0] + r, y, c[1])], .025, 5, **ZK)
            g.tube(EI, [(c[0], y, c[1] - r), (c[0], y, c[1] + r)], .025, 5, **ZK)
        reif(g, w, 2, 56.35, .20, -.015, .022, EI, 12, **ZK)


# ---------------------------------------------------------------- Chor und Kranz
def chorpfeiler(g, p, n):
    """Strebepfeiler des Chores: Putzschaft, Gesims und steiles Satteldach bis an die Wand"""
    l = math.hypot(*n)
    n = (n[0] / l, n[1] / l)
    a = (n[1], -n[0])
    w = Wand([(p[0] - 2 * a[0], p[1] - 2 * a[1]), (p[0] + 2 * a[0], p[1] + 2 * a[1])])
    if w.n[0][0] * n[0] + w.n[0][1] * n[1] < 0:
        w = Wand([(p[0] + 2 * a[0], p[1] + 2 * a[1]), (p[0] - 2 * a[0], p[1] - 2 * a[1])])
    d, b, tief = .46, .29, -.45
    g.box(w, 2 - b, 2 + b, 3.8, 8.02, tief, d, P, faces='flr', **PK)
    for u, v, e in ((7.98, 8.10, .05), (8.10, 8.22, .11)) if not lmlib.FLACH else ((7.98, 8.22, .11),):
        g.box(w, 2 - b - e, 2 + b + e, u, v, tief, d + e, S, faces='flrtb', **TU)
    q = lambda s, y, t_: punkt(w, 2 + s, y, t_)
    fuge(g, S, [q(-.40, 8.20, d), q(.40, 8.20, d), q(0, 9.16, d)], (n[0], 0, n[1]), **XK)
    for s in (-1, 1):
        g.dach(ZI, [q(s * .40, 8.20, d), q(s * .40, 8.20, tief), q(0, 9.16, tief), q(0, 9.16, d)], **KK)


def chor(g):
    for i, (a, b) in enumerate(zip(CH[:-1], CH[1:])):
        w = Wand([a, b])
        g.panel(w, 0, w.L, 3.8, TQ, [rosenfenster(g, w, w.L / 2 + (.25 if i == 0 else -.25 if i == 4 else 0))], 0, P, **PK)
    for p in CH[1:-1]:
        chorpfeiler(g, p, (p[0] - 15.6, p[1] - CZ))
    traufe(g, CH, TQ)


def pavillon(g, V, sicht, dy=0.0):
    """achteckiger Sakristeibau mit gekuppelten Fenstern und Zeltdach"""
    for i, (a, b) in enumerate(zip(V, V[1:] + V[:1])):
        w = Wand([a, b])
        ops = [zwilling(g, w, sicht[i][0], sicht[i][1], sicht[i][2])] if i in sicht else []
        g.panel(w, 0, w.L, SO, PT - .02, ops, 0, P, **PK)
        if not lmlib.FLACH and i in sicht:
            for s in (0, w.L):
                q = sorted((s, s + (.16 if s == 0 else -.16)))
                g.box(w, q[0], q[1], SO, PT - .4, 0, .03, P, faces='flr', **FA)


def kranz_(g, pfad, y, zu=False, aus=.30):
    """Traufe der niedrigen Bauten"""
    g.sweep(S, pfad, [(0, y - .42), (.05, y - .40), (.07, y - .24), (.16, y - .14), (aus - .02, y - .08), (aus, y), (0, y + .02)], closed=zu, smooth=False, caps=not zu, **SK)
    if not lmlib.FLACH:
        g.sweep(K, pfad, [(aus - .03, y - .02), (aus + .10, y - .01), (aus + .12, y + .08), (aus + .08, y + .08), (aus + .06, y + .03), (aus - .06, y + .03)], closed=zu, smooth=False, caps=not zu, **KK)


def ostkranz(g):
    pavillon(g, PS, {0: (1.60, .44, .72), 1: (1.25, .52, .82), 2: (1.36, .50, .86)})
    pavillon(g, PN, {4: (1.33, .50, .86), 5: (1.33, .52, .82), 6: (1.33, .44, .76)})
    kranz_(g, PS[:5], PT)
    kranz_(g, PN[3:], PT)
    # Verbindungsbau mit Ostportal
    w = Wand([(22.30, 3.05), (22.30, -3.08)])
    k = [zwilling(g, w, 1.27, .36, .50, 3.28, 4.18, 0, 3, .10), zwilling(g, w, 5.17, .36, .50, 3.28, 4.18, 0, 3, .10)]
    g.panel(w, 0, w.L, SO, 4.62, k, 0, P, **PK)
    kranz_(g, [(22.30, 3.05), (22.30, -3.08)], 4.62, False, .24)
    portal_ost(g)
    sockel(g, PS[:4] + [(22.30, 3.05), (22.30, -3.08)] + PN[4:] + PN[:1])


def portal_ost(g):
    """schmales Portal mit Schweifgiebel in der Wand, Podest und eine an der Mauer nach Süden laufende Freitreppe"""
    z0, x0 = -.20, 22.62
    w = Wand([(x0, z0 + .95), (x0, z0 - .95)])
    m = .95
    if lmlib.FLACH:
        o = flachop(m, 1.0, 2.17, 3.9)
        g.fenster(w, o, .1, 0, None, S, HO, 1, 1, .02, .04, H, **DU)
        a = o
    else:
        o = flachop(m, 1.0, 2.17, 3.78, 'kiel', rise=.72, n=12)
        a = gewaende(g, w, o, [(.24, 0), (.22, .05), (.14, .05), (.10, -.06), (.03, -.08), (0, -.20)], S, SK, 0, 0, S, SK)
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), -.20, HO, ash=0, age=.55)
        for q in (.17, .335, .5, .665, .83):
            x = o.a + o.w * q
            g.box(w, x - .012, x + .012, o.y0, float(o.hi(x)) - .03, -.20, -.175, HO, faces='flr', **DU)
    U = [(.95, 4.45), (.95, 4.72), (.84, 5.0), (.62, 5.30), (.50, 5.62), (.40, 5.84), (.32, 5.86)]
    V = [(m - x, y) for x, y in U] + [(m + x, y) for x, y in reversed(U)]
    giebelwand(g, w, V, 1.0, [a], 0, S, **SK)
    v = Wand([w.xz(w.L, -.40), w.xz(0, -.40)])
    giebelwand(g, v, [(w.L - s, y) for s, y in reversed(V)], 4.3, (), 0, S, **TU)
    for q in (-1, 1):
        L = [(m + q * x, y) for x, y in U[1:]]
        if lmlib.FLACH:
            for (a_, y), (b_, z) in zip(L[:-1], L[1:]):
                g.dach(S, [punkt(w, a_, y, 0), punkt(w, b_, z, 0), punkt(w, b_, z, -.40), punkt(w, a_, y, -.40)], **XK)
        else:
            giebelkante(g, w, L if q < 0 else L[::-1], .16, .10, .43, S, **XK)
            g.box(w, *sorted((m + q * .95, m + q * .72)), 4.40, 4.66, 0, .12, S, faces='flrtb', **XK)
        u = Wand([w.xz(0, -.40), w.xz(0, 0)] if q < 0 else [w.xz(w.L, 0), w.xz(w.L, -.40)])
        g.rect(u, 0, u.L, 1.0, 4.72, 0, S, **SK)
    block(g, w, m - .34, m + .34, 5.84, 6.02, -.44, .06, S, **XK)
    if not lmlib.GROB:                                                # Ovalschild im Giebelfeld, Knauf
        g.sweep(S, Op(m, .34, 5.12, 5.62, 'oval').contour(w.ds), [(.07, 0), (.06, .05), (0, .05), (0, .02)], w=w, plane='v', closed=True, **XK)
        g.scheibe(w, m, 5.37, [(.16, .03), (0, .05)], 12, S, **XK)
        g.lathe(S, w.xz(m, -.19), [(.17, 6.02), (.12, 6.12), (.17, 6.26), (.19, 6.38), (.12, 6.52), (.07, 6.58), (.13, 6.68), (.12, 6.80), (.03, 6.90)], 8, **XK)
    else:
        fernprofil(g, S, w.xz(m, -.19), [(.16, 6.0), (.18, 6.4), (.10, 6.7), (0, 6.9)], 4, **XK)
    # Podest und Treppe
    zn, zs, n = z0 - 1.05, 1.05, 9
    v = Wand([(22.40, zs), (23.88, zs)])
    g.box(v, 0, v.L, UK, 2.17, zn - zs, 0, S, faces='flrt', **DU)
    v = Wand([(23.88, zn), (22.30, zn)])
    g.rect(v, 0, v.L, UK, 2.17, 0, S, **DU)
    for i in range(1, n + 1):
        z = zs + i * .29
        v = Wand([(22.86, z), (23.88, z)])
        g.box(v, 0, v.L, UK, 2.17 - .17 * i, -.30, 0, S, faces='flrt', **DU)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    x = 23.84
    unten = (zs + n * .29 - .1, 2.17 - .17 * n + 1.0)
    for h in (0, -.42, -.86):
        g.tube(EI, [(22.70, 3.17 + h, zn + .04), (x, 3.17 + h, zn + .04), (x, 3.17 + h, zs), (x, unten[1] + h, unten[0])], .020 if h == 0 else .012, 5, **ZK)
    for i in range(29):
        z = zn + .04 + (unten[0] - zn - .04) * i / 28
        y = 3.17 if z < zs else 3.17 + (unten[1] - 3.17) * (z - zs) / (unten[0] - zs)
        g.tube(EI, [(x, y - 1.0, z), (x, y, z)], .010 if i % 7 else .018, 4, **ZK)
    for i in range(7):
        g.tube(EI, [(22.72 + i * .18, 2.17, zn + .04), (22.72 + i * .18, 3.17, zn + .04)], .010, 4, **ZK)
    v = Wand([(22.30, 3.05), (22.30, -3.08)])                        # Kellerfenster neben der Treppe
    o = Op(v.L / 2 - 1.42, .62, 1.0, 1.36, 'arch', n=8)
    g.sweep(S, o.contour(v.ds), [(.12, .09), (.12, .13), (0, .13), (0, .10)], w=v, plane='v', caps=True, **DU)
    s = o.ss(v.ds)
    g.between(v, s, o.lo(s), o.hi(s), .10, GL, **ZK)
    g.grp = gr


def haube_sued(g):
    """Südlicher Treppenbau: Wand bündig mit dem Treppenlauf, schräge Ostwand, flache Zinkschürze und kleine Glockenhaube"""
    w = Wand([(15.42, 9.60), (17.25, 9.60)])
    ops = [schlitz(g, w, .91, 4.10, 5.0, .22), schlitz(g, w, .91, 2.45, 2.98, .16)]
    g.panel(w, 0, w.L, SO - .02, 5.52, ops, 0, P, **PK)
    mauer(g, (17.25, 9.60), (17.82, 7.60), 5.52)
    mauer(g, (17.82, 7.60), (17.82, 4.50), 5.52)
    kranz_(g, [(15.42, 9.60), (17.25, 9.60), (17.82, 7.60), (17.82, 4.50)], 5.60, False, .24)
    c = HS
    gl = [(1.34, 5.70), (1.13, 5.86), (1.06, 6.05), (1.03, 6.28), (.95, 6.52), (.80, 6.74), (.56, 6.90), (.25, 7.00), (.10, 7.14), (.03, 7.42)]
    if lmlib.GROB:
        gl = [gl[0], gl[3], gl[5], gl[9]]
    dach_ring(g, ZI, [(acht(c, a), y) for a, y in gl], **KK)
    kugel(g, c, 7.50, .09, ZI, 8, **KK)
    if not lmlib.GROB:
        g.tube(EI, [(c[0], 7.55, c[1]), (c[0], 7.95, c[1])], .012, 4, **ZK)
    # kleiner Schacht mit Zinkdach in der Ecke zur Sakristei
    if not lmlib.FLACH:
        klotz(g, [(17.62, 8.05), (18.45, 8.05), (18.45, 8.72), (17.62, 8.72)], 3.48, 3.70, S, TU)
        q = [(17.62, 4.22, 8.05), (18.45, 4.22, 8.05), (18.45, 3.70, 8.72), (17.62, 3.70, 8.72)]
        g.dach(ZI, q, **KK)
        g_poly(g, ZI, [q[1], q[2], (18.45, 3.70, 8.05)], (1, 0), **KK)


@nah
def rautenglas(g, w, o, d):
    """Rautenverbleiung der Galeriefenster"""
    for i in range(-3, 6):
        for q in (-1, 1):
            a = np.array([o.a + i * .16, o.y0])
            e = a + np.array([q * .62, .62])
            P_ = []
            for t in np.linspace(0, 1, 13):
                s, y = a + (e - a) * t
                if o.a <= s <= o.b and y <= o.y1:
                    P_.append((s, y))
            if len(P_) > 1:
                g.tube(EI, [punkt(w, *P_[0], d), punkt(w, *P_[-1], d)], .007, 3, **ZK)


def portalseite(w):
    return w.n[0][0] * .7071 - w.n[0][1] * .7071 > .99


def haube_nord(g):
    """Treppenturm am Nordosteingang: Putzschaft, umlaufende Holzgalerie, Zinkkuppel mit Laterne"""
    c = HN
    A = acht(c, AN)
    for w in seiten(A):
        if not portalseite(w):
            g.rect(w, 0, w.L, SO, 4.22, 0, P, **PK)
            sockel(g, [w.xz(0, 0), w.xz(w.L, 0)])
    B = acht(c, AN + .16)
    for i, w in enumerate(seiten(B)):
        ops = []
        if i in (1, 2, 3, 4):
            for q in (-1, 1):
                o = flachop(w.L / 2 + q * .36, .48, 4.66, 5.34)
                g.fenster(w, o, .10, 0, None, HO, GL, 1, 1, .02, .04, HO, **SK)
                rautenglas(g, w, o, -.06)
                ops.append(o)
        g.panel(w, 0, w.L, 4.16, 5.95, ops, 0, HO, **SK)
        if not lmlib.GROB:
            for s in (.0, w.L / 2, w.L):
                g.box(w, max(0, s - .06), min(w.L, s + .06), 4.16, 5.95, 0, .06, HO, faces='flr', **SK)
            for u, v in ((4.16, 4.30), (4.52, 4.61), (5.40, 5.50)):
                g.box(w, 0, w.L, u, v, 0, .07, HO, faces='ftb', **DU)
            k = Wand([B[i], B[(i + 1) % 8]])
            g.box(k, .0, .20, 3.88, 4.16, -.20, .10, HO, faces='flrb', **DU)
    g.poly(HO, [(x, 4.16, z) for x, z in B], n=(0, -1, 0), **DU)
    kranz = [(0, 5.80), (.10, 5.86), (.30, 5.96), (.42, 6.0), (.44, 6.08), (0, 6.12)]
    g.sweep(HO, B, kranz, closed=True, smooth=False, **SK)
    gl = [(2.52, 6.08), (2.36, 6.22), (2.10, 6.48), (1.86, 6.86), (1.55, 7.22), (1.15, 7.48), (.78, 7.62)]
    dach_ring(g, ZI, [(acht(c, a), y) for a, y in (gl if not lmlib.GROB else gl[::2])], **KK)
    for w in seiten(acht(c, .66)):
        o = flachop(w.L / 2, .30, 7.74, 7.98, 'arch', n=8)
        g.fenster(w, o, .06, 0, None, HO, 'GlasMilch', 1, 1, .02, .03, HO, **SK)
        g.panel(w, 0, w.L, 7.55, 8.20, [o], 0, HO, **SK)
    g.sweep(HO, acht(c, .66), [(0, 7.56), (.12, 7.60), (.12, 7.66), (0, 7.70)], closed=True, smooth=False, **SK)
    dach_ring(g, ZI, [(acht(c, a), y) for a, y in ((.98, 8.10), (.92, 8.18), (.72, 8.40), (.50, 8.64), (.20, 8.78), (.08, 8.96), (.03, 9.30))], **KK)
    g.poly(HO, [(x, 8.11, z) for x, z in acht(c, .97)], n=(0, -1, 0), **SK)
    kugel(g, c, 9.38, .10, ZI, 8, **KK)


def treppe_sued(g):
    """Südlicher Treppenaufgang: Eckbau unter dem Zinkdach, schräge Steinbrüstung mit Holzstützen, Spitzbogentür"""
    a, b = (10.61, 9.60), (13.10, 9.60)
    w = Wand([a, b])
    s1 = schlitz(g, w, 1.35, 5.75, 6.95, .20)
    s2 = schlitz(g, w, 1.35, 3.25, 4.25, .20)
    g.panel(w, 0, w.L, SO, 7.95, [s1, s2], 0, P, **PK)
    kranz_(g, [a, b, (13.10, 7.0)], 7.95, False, .26)
    mauer(g, b, (13.10, 5.4), 7.95, y0=4.0)
    # Treppenlauf
    w = Wand([b, (15.42, 9.60)])
    t = Spitz(.72, .98, SO - .3, 2.95, .72)
    if lmlib.FLACH:
        t.flach = True
    e = gewaende(g, w, t, [(.20, 0), (.20, .05), (.04, .0), (0, -.22)], S, SK, 0, 0, S, SK)
    d = -.215 if not lmlib.FLACH else .03
    s = t.ss(w.ds)
    g.between(w, s, t.lo(s), t.hi(s), d, HO, ash=0, age=.4)
    if not lmlib.GROB:
        for x in (.45, .72, .99):
            g.box(w, x - .012, x + .012, t.y0, float(t.hi(x)) - .03, d, d + .03, HO, faces='flr', **DU)
        platte(g, w, [(.58, 3.98), (.56, 4.32), (.72, 4.46), (.88, 4.32), (.86, 3.98)], 0, .14, S, **XK)
    ob = lambda s: 5.42 - .66 * s
    giebelwand(g, w, [(0, ob(0)), (w.L, ob(w.L))], SO - .3, [e], 0, P, **PK)
    g.sweep(S, [(0, ob(0)), (w.L, ob(w.L))], [(-.02, -.22), (.10, -.22), (.12, .08), (.02, .12), (-.16, .09), (-.20, 0)], w=w, plane='v', caps=True, smooth=False, **DU)
    v = Wand([w.xz(0, -.24), w.xz(w.L, -.24)])                       # dunkle Rückwand der offenen Galerie
    dk = lambda s: 7.44 - .70 * s
    giebelwand(g, v, [(0, dk(0)), (w.L, dk(w.L))], 3.2, (), 0, HO, ash=0, age=.75)
    n = 7
    for i in range(n):
        x = .06 + (w.L - .16) * i / (n - 1)
        if not lmlib.FLACH and dk(x) - ob(x) > .3:
            g.box(w, x - .05, x + .05, ob(x), dk(x), -.14, -.04, HO, faces='flr', **SK)
    g.sweep(HO, [(0, dk(0)), (w.L, dk(w.L))], [(-.02, -.24), (.0, .14), (-.22, .14), (-.24, -.22)], w=w, plane='v', caps=True, smooth=False, **DU)
    g.box(w, .10, 1.34, UK, SO - .30, -.26, .16, S, faces='flrt', **DU)  # Schwelle


def treppe_nord(g):
    """Nördlicher Aufgang: Eckbau mit Treppenlichtern, schräg ansteigende Holzgalerie, Portalvorbau"""
    a, b = (12.85, -10.35), (10.61, -10.35)
    w = Wand([a, b])
    g.panel(w, 0, w.L, SO, 7.95, (), 0, P, **PK)
    w = Wand([(12.85, -5.5), a])
    ops = [schlitz(g, w, w.L - .62, 5.65, 6.95, .20), schlitz(g, w, w.L - .62, 2.75, 3.75, .20)]
    g.panel(w, 0, w.L, SO, 7.95, ops, 0, P, **PK)
    kranz_(g, [(12.85, -7.2), a, b], 7.95, False, .26)
    w = Wand([(15.50, -9.15), (12.85, -9.15)])
    g.panel(w, 0, w.L, SO, 6.6, [schlitz(g, w, w.L - .75, 2.55, 3.45, .20)], 0, P, **PK)
    v = Wand([w.xz(0, .16), w.xz(w.L, .16)])
    un, ob = lambda s: 4.30 + .86 * s, lambda s: 5.95 + .72 * s
    L = [(0, ob(0)), (v.L, ob(v.L))]
    # Galerie als geneigtes Band: Fläche, Unter- und Oberholm, Stützen
    flaeche(g, v, [(0, un(0)), (v.L, un(v.L)), (v.L, ob(v.L)), (0, ob(0))], 0, HO, **SK)
    g.poly(HO, [punkt(v, 0, un(0), 0), punkt(v, v.L, un(v.L), 0), punkt(v, v.L, un(v.L), -.17), punkt(v, 0, un(0), -.17)], n=(-w.t[0][0] * .6, -1, -w.t[0][1] * .6), **DU)
    g_poly(g, HO, [punkt(v, v.L, un(v.L), 0), punkt(v, v.L, un(v.L), -.17), punkt(v, v.L, ob(v.L), -.17), punkt(v, v.L, ob(v.L), 0)], (w.t[0][0], w.t[0][1]), **DU)
    if not lmlib.GROB:
        for i in range(6):
            x = .06 + (v.L - .12) * i / 5
            g.box(v, x - .05, x + .05, un(x), ob(x), 0, .06, HO, faces='flr', **SK)
            if i < 5:
                q = x + (v.L - .12) / 10
                z = un(q) + .62
                flaeche(g, v, [(q - .14, z - .12), (q + .14, z + .12), (q + .14, z + .62), (q - .14, z + .38)], .012, GL, **ZK)
        for f, h in ((un, .06), (lambda s: un(s) + .52, .05), (ob, .07)):
            g.sweep(HO, [(0, f(0)), (v.L, f(v.L))], [(h, 0), (h, .08), (-h, .08), (-h, 0)], w=v, plane='v', caps=True, smooth=False, **DU)
        for s in (.12, v.L * .5, v.L - .12):
            block(g, w, s - .10, s + .10, un(s) - .34, un(s) - .04, 0, .22, HO, **DU)
    portal_nord(g)
    sockel(g, [(15.50, -9.15), (12.85, -9.15), a, b] + QN)


def klotz(g, ring, y0, y1, mat, k):
    """geschlossener Körper über einem konvexen Grundriss, Umlaufsinn beliebig"""
    f = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
    ring = ring if f < 0 else ring[::-1]
    for w in seiten(ring):
        g.rect(w, 0, w.L, y0, y1, 0, mat, **k)
    g.poly(mat, [(x, y0, z) for x, z in ring], n=(0, -1, 0), **k)
    g.poly(mat, [(x, y1, z) for x, z in ring], n=(0, 1, 0), **k)


def portal_nord(g):
    """Vorbau des Nordosteingangs: zwei Säulen, Rundbogen mit Kopf im Scheitel, Ziegelpultdach, Stufen"""
    r = math.sqrt(.5)
    n = (r, -r)                                                      # Achteckseite nach Nordosten
    t = (-r, -r)                                                     # nach rechts
    f = lambda s, d: (HN[0] + n[0] * (AN + d) + t[0] * (s + .10), HN[1] + n[1] * (AN + d) + t[1] * (s + .10))
    d1 = 1.12
    w = Wand([f(-1.05, d1), f(1.05, d1)])
    m = w.L / 2
    o = Op(m, 1.34, 1.62, 1.68, 'arch', n=18)
    yk, yt = 1.62, 2.72
    if lmlib.FLACH:
        for q in (-1, 1):
            g.box(w, *sorted((m + q * .67, m + q * 1.05)), -.6, yk, -.36, 0, S, faces='flrt', **SK)
        o = Op(m, 1.34, 1.62, 1.68, 'arch', n=6)
    g.panel(w, 0, w.L, yk, yt, [o], 0, S, **SK)
    v = Wand([w.xz(w.L, -.36), w.xz(0, -.36)])
    g.panel(v, 0, v.L, yk, yt, [Op(m, 1.34, 1.62, 1.68, 'arch', n=o.n)], 0, S, **DU)
    g.sweep(S, o.contour(w.ds), [(0, 0), (0, -.36)], w=w, plane='v', **DU)
    if not lmlib.GROB:
        g.sweep(S, o.contour(w.ds), [(.16, 0), (.14, .05), (.04, .05), (0, 0)], w=w, plane='v', caps=True, **SK)
        kopf(g, w, m, 2.50, .13, .10, S, **SK)
        for q in (-1, 1):
            kopf(g, w, m + q * .93, 2.42, .10, .06, S, **SK)
    for q in (-1, 1):
        x = m + q * .86
        c = w.xz(x, -.18)
        g.poly(S, [punkt(w, x - .19, yk, 0), punkt(w, x + .19, yk, 0), punkt(w, x + .19, yk, -.36), punkt(w, x - .19, yk, -.36)], n=(0, -1, 0), **DU)
        if not lmlib.FLACH:
            saeule(g, c, .42, yk, .145, SK, 14)
            for s, z in ((-1, 0), (1, 0), (0, 1), (0, -1)):         # Schnecken und Blattkranz des Kapitells
                if not lmlib.GROB:
                    p = w.xz(x + s * .17, -.18 + z * .17)
                    kugel(g, p, yk - .12, .065, S, 7, **SK)
        g.kasten_(c, .23, -.6, .36, DU)
        u = Wand([w.xz(m + q * 1.05, -.36), w.xz(m + q * 1.05, 0)][::-q])
        g.rect(u, 0, u.L, yk, 2.1, 0, S, **SK)
        # Seitenwand des Vorbaus
        ring = lambda e, i, d0, d1_: [w.xz(m + q * x, d) for x, d in ((e, d0), (e, d1_), (i, d1_), (i, d0))]
        klotz(g, ring(1.05, .69, 0, -d1 - .1), 2.1, yt, S, SK)
        klotz(g, ring(1.05, .75, -.36, -d1 - .1), -.6, 1.05, BR, SK)
    # Tür in der Turmwand
    for u in seiten(acht(HN, AN)):
        if portalseite(u):
            tu = flachop(u.L / 2, .98, .72, 2.05, 'arch', n=12)
            e = gewaende(g, u, tu, [(.20, 0), (.20, .05), (.03, .0), (0, -.16)], S, SK, 0, 0, S, SK)
            tuerblatt(g, u, tu, 2.0, 2, .18, HO)
            g.panel(u, 0, u.L, UK, 4.22, [e], 0, P, **PK)
    # Stufen und Dach
    for i, (y, d) in enumerate(((.72, d1 - .45), (.50, d1 - .15), (.28, d1 + .16), (.05, d1 + .52))):
        h = 1.05 if i > 2 else .64
        x = Wand([f(-h - (.25 if i > 2 else 0), d), f(h + (.25 if i > 2 else 0), d)])
        g.box(x, 0, x.L, -.6, y, -d - .05, 0, S, faces='flrt', **DU)
    q = lambda s, y, d: (f(s, d)[0], y, f(s, d)[1])
    y0, y1 = yt + .06, 4.02
    D = [q(-1.24, y0, d1 + .26), q(1.24, y0, d1 + .26), q(1.24, y1, -.05), q(-1.24, y1, -.05)]
    g.dach(T, D, **TK)
    g.poly(S, [(x, y - .10, z) for x, y, z in D], n=(-n[0], -1, -n[1]), **DU)
    for s, k in ((-1.24, -1), (1.24, 1)):
        g_poly(g, S, [q(s, y0, d1 + .26), q(s, y1, -.05), q(s, y1 - .10, -.05), q(s, y0 - .10, d1 + .26)], (t[0] * k, t[1] * k), **DU)
    x = Wand([f(-1.24, d1 + .26), f(1.24, d1 + .26)])
    g.rect(x, 0, x.L, y0 - .10, y0, 0, S, **DU)
    if not lmlib.GROB:
        g.sweep(K, [(-.12, 0), (x.L + .12, 0)], [(0, y0 - .10), (.10, y0 - .10), (.13, y0 + .02), (.10, y0 + .02), (.08, y0 - .04), (0, y0 - .04)], w=x, caps=True, smooth=False, **KK)
        for k in (-1, 1):                                            # Geländer
            V = [q(k * .60, 1.55, .15), q(k * .60, 1.42, d1 - .40)]
            g.tube(EI, V, .025, 5, **ZK)
            for j in range(5):
                u = np.array(V[0]) + (np.array(V[1]) - np.array(V[0])) * j / 4
                g.tube(EI, [tuple(u), (u[0], .60, u[2])], .012, 4, **ZK)


# ---------------------------------------------------------------- Dachreiter, Gauben
def dachreiter(g):
    c = (3.85, -.05)
    for a, y, b, z in ((1.02, 18.2, .90, 22.05),):
        dach_ring(g, RO, [(acht(c, a), y), (acht(c, b), z)], ash=1.0, age=.30)
    for w in seiten(acht(c, .90)):
        g.rect(w, 0, w.L, 22.0, 22.75, 0, RO, ash=0, age=.30)
        if not lmlib.GROB:
            g.sweep(RO, Op(w.L / 2, .34, 22.22, 22.56, 'oval').contour(w.ds), [(.06, 0), (.05, .035), (0, .035), (0, 0)], w=w, plane='v', closed=True, ash=0, age=.2)
            g.scheibe(w, w.L / 2, 22.39, [(.17, .010), (0, .011)], 10, GL, **ZK)
    g.sweep(RO, acht(c, .90), [(0, 21.98), (.07, 22.02), (.07, 22.10), (0, 22.14)], closed=True, smooth=False, ash=0, age=.25)
    g.sweep(RO, acht(c, .90), [(0, 22.66), (.10, 22.74), (.14, 22.88), (.30, 23.02), (.38, 23.10), (.38, 23.18), (0, 23.20)], closed=True, smooth=False, ash=0, age=.25)
    A = [(1.30, 23.17), (1.14, 23.36), (.90, 23.72), (.74, 24.3), (.40, 26.9), (.20, 28.45)]
    for (a, y), (b, z) in zip(A[:-1], A[1:]):
        dach_ring(g, SF, [(acht(c, a), y), (acht(c, b), z)], **SFK)
    dach_ring(g, ZI, [(acht(c, .21), 28.42), (acht(c, .05), 30.3)], **KK)
    kugel(g, c, 30.54, .21, 'Gold', 10)
    kreuz(g, c, 30.70, 32.75, .42, 32.15, .075, .05, EI, 'z')


def dachspitzen(g):
    """Zinkspitzen mit Knauf auf Chor, Querarmen und Pavillons"""
    for x, z, y, h, r in ((CX, CZ, CY, 1.55, .17), (QX, QZ, QY, 1.65, .19), (QX, -QZ - .08, QY, 1.65, .19), (20.08, 5.0, PP, 1.15, .11), (19.95, -5.05, PP, 1.15, .11)):
        if lmlib.GROB:
            fernprofil(g, ZI, (x, z), [(r * 1.1, y - .1), (r * .5, y + h * .8), (r, y + h * .9), (0, y + h + .1)], 4, **KK)
            continue
        g.lathe(ZI, (x, z), [(r * 1.7, y - .16), (r * 1.2, y + .06), (r * .55, y + h * .30), (r * .28, y + h * .80)], 8, **KK)
        kugel(g, (x, z), y + h * .80 + r * .9, r, ZI, 10, **KK)
        g.tube(EI, [(x, y + h, z), (x, y + h + .55, z)], .014, 4, **ZK)


def fledermaus(g, a, b, spitze, s, h0, br=1.05, hoch=.78):
    """Fledermausgaube: a, b = Traufecken der Dachfläche, spitze = (x, y, z), s = Lage auf der Traufe, h0 = Höhe über der Traufe, br = halbe Breite"""
    a3, b3 = np.array([a[0], TQ, a[1]]), np.array([b[0], TQ, b[1]])
    t = (b3 - a3) / np.linalg.norm(b3 - a3)
    N = np.cross(b3 - a3, np.array(spitze) - a3)
    N /= np.linalg.norm(N)
    N = N if N[1] > 0 else -N
    aus = np.array([N[0], 0, N[2]]) / math.hypot(N[0], N[2])        # waagerecht nach außen
    m = math.hypot(N[0], N[2]) / N[1]                               # Neigung
    fuss = a3 + t * s - aus * h0 / m + np.array([0, h0, 0])         # Fußpunkt der Stirn auf der Dachfläche
    X = np.linspace(-1, 1, 17 if not lmlib.GROB else 7)
    form = lambda u: hoch * (.5 + .5 * math.cos(math.pi * u)) ** .80
    vorn = [fuss + aus * .10 + t * u * br * 1.55 + np.array([0, form(u) + .02, 0]) for u in X]
    hinten = [fuss + t * u * br * 1.55 - aus * (form(u) / m) + np.array([0, form(u), 0]) + N * .012 for u in X]
    regel(g, T, vorn, hinten, True, 3 if not lmlib.GROB else 1, **TK)
    if not lmlib.GROB:
        tief = np.array([0, -.06, 0])
        for a_, b_ in zip(vorn[:-1], vorn[1:]):
            fuge(g, T, [a_ + tief, b_ + tief, b_, a_], tuple(aus), **TK)
            fuge(g, T, [a_ + tief, b_ + tief, b_ + tief - aus * .12, a_ + tief - aus * .12], (0, -1, 0), **TK)
    w = Wand([(fuss[0] - t[0] * 3, fuss[2] - t[2] * 3), (fuss[0] + t[0] * 3, fuss[2] + t[2] * 3)])
    y = fuss[1]
    V = [(3 + u * br * 1.55, y + form(u) + .01) for u in X]
    I = [p for p in V if abs(p[0] - 3) <= br * 1.55 + 1e-6]
    o = flachop(3, .74, y + .10, y + .44)
    giebelwand(g, w, I, y - .06, [o], 0, P, ash=0, age=.02)
    g.fenster(w, o, .12, 0, None, P, GL, 1, 4, .035, .05, H, ash=0, age=.05)
    if not lmlib.GROB:
        for i in range(7):
            f = math.radians(28 + 124 * i / 6)
            g.tube(P, [punkt(w, 3 + .34 * math.cos(f), y + .46 + .08 * math.sin(f), .01), punkt(w, 3 + .62 * math.cos(f), y + .46 + .22 * math.sin(f), .012)], .014, 4, ash=0, age=.02)


# ---------------------------------------------------------------- Dächer
def zur_spitze(V, spitze, y, aus, kanten):
    """Ebenen von Zelt- und Walmdächern: Traufe y in Abstand aus vor den Mauerkanten, alle Flächen laufen zur Spitze (x, y, z)"""
    E = []
    for a, b in kanten:
        l = math.dist(a, b)
        n = np.array([-(b[1] - a[1]) / l, (b[0] - a[0]) / l])
        p = np.array(a) + n * aus
        d = float((p - np.array([spitze[0], spitze[2]])) @ n)
        E.append(ebene(tuple(p), (-n[0], -n[1]), y, (spitze[1] - y) / d))
    return E


def dachkoerper():
    m = MF
    no, su = ebene((0, ZF), (0, 1), YF, m), ebene((0, ZF), (0, -1), YF, m)
    we = ebene((-17.1, 0), (1, 0), YF, 1.5)
    x1 = GX - .40
    M1 = [(TX - TH + .30, -7.02), (x1, -7.02), (x1, 1.0), (TX - TH + .30, 1.0)]
    M0 = [(TX + TH - .10, ZF), (x1, ZF), (x1, 7.72), (TX + TH - .10, 7.72)]
    M2 = [(-7.10, -7.82), (x1, -7.82), (x1, -6.0), (-7.10, -6.0)]
    M3 = [(-7.05, 6.5), (-3.0, 6.5), (-3.0, 10.28), (-7.05, 10.28)]
    aussen = lambda V, o: versetzt(V, o)
    o = .42
    qs = aussen(QS, o)
    qn = aussen(QN, o)
    GS = [(qs[1][0], 2.0)] + qs[1:5] + [(qs[4][0], 2.0)]
    GN = [(qn[1][0], -2.0)] + qn[1:5] + [(qn[4][0], -2.0)]
    ES = zur_spitze(None, (QX, QY, QZ), TQ, o, [(QS[0], QS[1]), (QS[1], QS[2]), (QS[2], QS[3]), (QS[3], QS[4]), (QS[4], QS[5])])
    EN = zur_spitze(None, (QX, QY, -QZ - .08), TQ, o, [(QN[0], QN[1]), (QN[1], QN[2]), (QN[2], QN[3]), (QN[3], QN[4]), (QN[4], QN[5])])
    cc = aussen(CH, o)
    EC = zur_spitze(None, (CX, CY, CZ), TQ, o, list(zip(CH[:-1], CH[1:])))
    WN = [(TX - TH + .30, -7.10), (-16.6, -7.10), (-16.6, 0.0), (TX - TH + .30, 0.0)]
    en = [ebene((-19.95, 0), (1, 0), 15.05, 1.45), ebene((-19.95, 0), (-1, 0), 15.05, 1.45)]
    WW = [(TX - TH + .30, -7.35), (-15.0, -7.35), (-15.0, 1.0), (TX - TH + .30, 1.0)]
    ew = [ebene((0, WM), (0, 1), 16.25, 1.22), ebene((0, WM), (0, -1), 16.25, 1.22)]
    A = [(T, M1, [no, su, we]), (T, M0, [no, su, we]), (T, M2, [no]), (T, M3, [su]), (T, GS, ES), (T, GN, EN), (T, cc[:1] + cc[1:-1] + cc[-1:], EC), (T, WN, en), (T, WW, ew)]
    # Zinkdächer der Eckbauten, Ziegeldächer der Treppenläufe
    ZS = [(10.4, 5.0), (13.36, 5.0), (13.36, 9.86), (10.4, 9.86)]
    A.append((ZI, ZS, [ebene((0, 9.86), (0, -1), 7.95, 1.35), ebene((13.36, 0), (-1, 0), 7.95, 1.35), ebene((10.6, 0), (-1, 0), 9.62, .10)]))
    ZN = [(10.4, -10.61), (13.11, -10.61), (13.11, -5.0), (10.4, -5.0)]
    A.append((ZI, ZN, [ebene((0, -10.61), (0, 1), 7.95, 1.35), ebene((13.11, 0), (-1, 0), 7.95, 1.35), ebene((10.6, 0), (-1, 0), 9.45, .10)]))
    A.append((T, [(13.0, 5.0), (18.05, 5.0), (17.95, 7.4), (16.90, 9.50), (15.60, 9.78), (13.0, 9.78)], [(-.70, -.37, 7.44 + .70 * 13.10 + .37 * 9.60), (-.45, 0, 7.95 + .45 * 13.10), (-.60, 0, 5.64 + .60 * 18.05)]))
    A.append((ZI, [(15.15, 9.86), (17.50, 9.86), (18.02, 7.7), (15.15, 7.7)], [ebene((0, 9.86), (0, -1), 5.66, .30), ebene((17.50, 9.86), (-.972, -.234), 5.66, .30)]))
    A.append((T, [(12.7, -9.50), (15.9, -9.50), (15.9, -5.0), (12.7, -5.0)], [(-.72, .10, 6.02 + .72 * 15.5 + .10 * 9.35)]))
    A.append((T, [(15.4, -7.4), (17.4, -7.4), (17.4, -4.9), (15.4, -4.9)], [(0, .50, 6.95 + .50 * 5.5)]))
    for V, z in ((PS, 5.0), (PN, -5.05)):
        x = 20.08 if z > 0 else 19.95
        k = list(zip(V, V[1:] + V[:1]))
        A.append((T, versetzt([V[-1]] + V + [V[0]], .30)[1:-1], zur_spitze(None, (x, PP, z), PT, .30, k)))
    A.append((ZI, [(19.0, -4.0), (22.54, -4.0), (22.54, 4.0), (19.0, 4.0)], [ebene((22.54, 0), (-1, 0), 4.64, .24)]))
    return A


@nah
def schneefang(g, pfad, y, m, h=.55):
    """Gitter über der Traufe: pfad = Traufkanten, y = Traufhöhe, m = Dachneigung, h = Höhe des Gitterfußes über der Traufe"""
    V = versetzt(pfad, -h / m)
    for z in (.05, .24):
        g.tube(K, [(p[0], y + h + z, p[1]) for p in V], .016, 4, **KK)
    for a, b in zip(V[:-1], V[1:]):
        n = max(1, int(math.dist(a, b) / .42))
        for i in range(n):
            q = [a[j] + (b[j] - a[j]) * (i + .5) / n for j in (0, 1)]
            g.tube(K, [(q[0], y + h - .03, q[1]), (q[0], y + h + .25, q[1])], .012, 4, **KK)


def dachluke(g, x, z, b=.34):
    """kleines Ausstiegsfenster in der Südfläche des Schiffs"""
    y = YF - MF * (z - ZF)
    w = Wand([(x - b, z + .30), (x + b, z + .30)])
    g.box(w, 0, 2 * b, y - .40, y + .22, -.62, 0, ZI, faces='flr', **KK)
    g.rect(w, .05, 2 * b - .05, y - .14, y + .16, .006, GL, **ZK)
    if not lmlib.GROB:
        for s in (.0, b - .02, 2 * b - .05):
            g.box(w, s, s + .05, y - .18, y + .20, .006, .02, P, faces='flr', ash=0, age=0)
    g.dach(ZI, [(x - b - .05, y + .20, z + .36), (x + b + .05, y + .20, z + .36), (x + b + .05, y + .42, z - .36), (x - b - .05, y + .42, z - .36)], **KK)


def daecher(g):
    fr = [quadrat(TX, TZ, TH - .03, TV - .03)]
    dachwerk(g, dachkoerper(), frei=fr, grat={T: T}, r=.115, schnitt=not lmlib.FLACH, **TK)
    dachspitzen(g)
    for V in (versetzt(QS, .42)[1:5], versetzt(QN, .42)[1:5], versetzt(CH, .42)):
        schneefang(g, V, TQ, 1.25)
    if not lmlib.FLACH:
        for x, z in LUKEN:
            dachluke(g, x, z)
    sp = lambda z: (QX, QY, z)
    for V, z in ((QS, QZ), (QN, -QZ - .08)):
        E = versetzt(V, .42)
        for i in (1, 3):
            fledermaus(g, E[i], E[i + 1], sp(z), math.dist(E[i], E[i + 1]) / 2, 1.55)
    E = versetzt(CH, .42)
    for i in (1, 2, 3):
        fledermaus(g, E[i], E[i + 1], (CX, CY, CZ), math.dist(E[i], E[i + 1]) / 2, 1.45, .92, .72)


@nah
def fallrohre(g):
    for a, b, s, y1, y0 in (((10.61, 10.66), (10.61, 9.60), .35, 9.9, .8), ((12.85, -10.35), (10.61, -10.35), 2.05, 7.6, .2), (CH[2], CH[3], .22, 9.9, 4.9), (CH[3], CH[2], .0, 9.9, 9.8), (PS[0], PS[1], 2.70, 4.4, .9)):
        w = Wand([a, b])
        d = .16
        g.tube(K, [punkt(w, s, y1 + .30, d + .20), punkt(w, s, y1, d), punkt(w, s, 2.4, d), punkt(w, s, 2.1, d + .10), punkt(w, s, y0, d + .10)] if y0 < 2 else [punkt(w, s, y1 + .30, d + .20), punkt(w, s, y1, d), punkt(w, s, y0, d)],
               .055, 7, **KK)


# ---------------------------------------------------------------- Zusammenbau
def kollision(g):
    g.kol([(TX - TH, -7.40), (TX - TH, 1.0), (TX + TH, 7.30), (12.85, 7.30), (12.85, -7.40)], UK, 11.0)
    g.kol(quadrat(TX, TZ, TH, TV), UK, 28.0)
    g.kol(acht((TX, TZ), 1.7), 28.0, 39.0)
    g.kol([(-3.32, 7.3)] + QS[1:5] + [(10.61, 7.3)], UK, 11.5)
    g.kol([(10.61, -7.4)] + QN[1:5] + [(-3.20, -7.4)], UK, 11.5)
    g.kol([(-6.67, 7.3), (-6.67, 9.86), (-3.32, 9.86), (-3.32, 7.3)], UK, 7.0)
    g.kol(CH, UK, 11.0)
    g.kol(PS, UK, 5.0)
    g.kol(PN, UK, 5.0)
    g.kol([(10.61, 5.4), (10.61, 9.6), (17.25, 9.6), (17.85, 8.0), (17.85, 5.4)], UK, 7.0)
    g.kol([(18.2, -5.5), (18.2, -8.0), (17.1, -9.15), (12.85, -10.35), (10.61, -10.35), (10.61, -5.5)], UK, 7.0)
    g.kol([(20.0, 3.0), (22.3, 3.0), (22.3, -3.0), (20.0, -3.0)], UK, 5.0)


def putzfarbe(Q, N):
    """Putz am Fuß und unter den Traufen dunkler, sonst große ruhige Wolken"""
    y = Q[:, 1]
    return .07 * np.sin(Q[:, 0] * .5 + y * .4) * np.sin(Q[:, 2] * .55 - y * .35) + .14 * np.clip((3.2 - y) / 1.6, 0, 1)


def steinfarbe(Q, N):
    y = Q[:, 1]
    return .10 * np.sin(Q[:, 0] * 1.3 + y * .9) * np.sin(Q[:, 2] * 1.1 - y * .7) + .08 * np.clip((y - 18) / 5, 0, 1)


def umbenennen(g):
    for k in list(g.ch):
        n = (k[0], NAMEN.get(k[1], k[1])) if isinstance(k, tuple) else NAMEN.get(k, k)
        if n != k:
            g.ch.setdefault(n, []).extend(g.ch.pop(k))


def bau():
    g = Bau()
    langhaus(g)
    querarm(g, QS, 1)
    querarm(g, QN, -1)
    staffelgiebel(g)
    westgiebel(g)
    nordgiebel(g)
    turm(g)
    chor(g)
    ostkranz(g)
    haube_sued(g)
    haube_nord(g)
    treppe_sued(g)
    treppe_nord(g)
    dachreiter(g)
    daecher(g)
    fallrohre(g)
    # Sockelzüge, an den Türen unterbrochen
    sockel(g, [(TX - TH, -7.40), (TX - TH, TZ - .99)])
    sockel(g, [(TX - TH, TZ + .99), (TX - TH, TZ + TV), (TX + TH, TZ + TV)])
    sockel(g, [(-16.95, -6.60), (-16.95, -7.40), (TX - TH, -7.40)])
    sockel(g, [(-6.69, -7.40), (-6.69, -6.60), (-16.95, -6.60)])
    sockel(g, [(-3.20, -7.40), (-5.10, -7.40)])
    sockel(g, [(TX + TH, 7.30), (-6.67, 7.30), (-6.67, 9.86)] + QS + [(13.10, 9.60), (13.18, 9.60)])
    sockel(g, [(14.46, 9.60), (17.25, 9.60), (17.72, 7.95)])
    farbbild(g, P, putzfarbe)
    farbbild(g, S, steinfarbe)
    if not lmlib.GROB:
        kollision(g)
    umbenennen(g)
    return g


def umriss():
    """fernste Stufe: geschlossene Körper mit unter 1500 Dreiecken"""
    g = Bau()
    f = Fern(g)
    XW = TX - TH
    TQ_ = quadrat(TX, TZ, TH, TV)
    # Mauern: Bruchsteinsockel und Putz
    LN, LS = [(-3.20, -7.40), (-6.69, -7.40), (-6.69, -6.60), (-16.95, -6.60), (-16.95, -7.40), (XW, -7.40)], [(TX + TH, 7.30), (-6.67, 7.30), (-6.67, 9.86), (-3.32, 9.86)]
    OS = [(10.61, 9.60), (17.25, 9.60), (17.82, 7.60)]
    ON = [(18.0, -8.2), (17.1, -9.15), (13.0, -10.35), (10.61, -10.35)]
    for V, y in ((LN[:3], 9.9), (LN[2:5], 11.0), (LS[:2], 9.6), (LS[2:], 6.4), (QS, TQ), (QN, TQ), (OS, 5.5), (ON, 5.3), (PS[:4] + [(22.30, 3.05), (22.30, -3.08)] + PN[4:] + PN[:1], PT)):
        f.zug(V, UK, SO, BR, **SK)
        f.zug(V, SO, y)
    for V in ([(XW, -7.40), (XW, TZ - TV)], [LN[4], LN[5]], [LS[1], LS[2]]):
        f.zug(V, UK, SO, BR, **SK)
    f.feld(Wand([LS[1], LS[2]]), [(0, SO), (2.56, SO), (2.56, 6.72), (0, 9.98)], 0)
    f.zug([(-3.32, 6.90), (-3.32, 9.86)], 6.0, TQ)
    f.zug([(TX + TH, 6.9), (TX + TH, 7.30)], UK, 9.7)
    f.zug([(10.61, 9.60), (10.61, 7.30)], 5.0, TQ)
    f.zug([(10.61, -7.40), (10.61, -10.35)], 5.0, TQ)
    f.zug([(10.61, 7.30), (GX, 7.30)], 5.0, 9.7)
    f.zug([(GX, -7.40), (10.61, -7.40)], 5.0, 9.9)
    f.zug([(13.18, 9.60), (13.18, 5.40)], 5.0, 7.6)
    f.zug(CH, 3.8, TQ)
    f.zug(TQ_, UK, SO, BR, True, **SK)
    f.zug(TQ_, SO, 25.9, P, True)
    for V, y, aus in (([(-3.32, 7.05)] + QS[1:], TQ, .42), (QN, TQ, .42), (CH, TQ, .42), (LN[2:4], 11.12, .4), (LN[:3], 10.1, .4), (LS[:2], 9.79, .4), (OS, 5.6, .28)):
        f.kranz(V, y, aus, .7 if y > 9 else .4)
    # Fenster
    for V in (QS, QN):
        for a, b in zip(V[1:-2], V[2:-1]):
            w = Wand([a, b])
            if w.L > 4:
                f.fenster(w, [w.L / 2], 5.05, 8.75, 1.45, .55, bogen=3)
                f.fenster(w, [w.L / 2 - .4, w.L / 2 + .4], 3.05, 4.3, .5, 0)
    for w, s, dy in ((Wand([LN[2], LN[3]]), 5.2, .60), (Wand([LS[0], LS[1]]), 5.1, -.12)):
        f.fenster(w, [s], 5.05 + dy, 8.75 + dy, 1.45, .55, bogen=3)
        f.fenster(w, [s - .4, s + .4], 3.05 + dy, 4.3 + dy, .5, 0)
    f.fenster(Wand(LN[:2]), [2.7], SO, 4.25, 1.0, 0, HO, 4)
    for i, (a, b) in enumerate(zip(CH[:-1], CH[1:])):
        w = Wand([a, b])
        s = w.L / 2 + (.25 if i == 0 else -.25 if i == 4 else 0)
        f.scheibe(w, s, ROS[0], ROS[1], GF)
    for V, I in ((PS, {0: 1.60, 1: 1.25, 2: 1.36}), (PN, {4: 1.33, 5: 1.33, 6: 1.33})):
        for i, s in I.items():
            f.fenster(Wand([V[i], V[(i + 1) % 8]]), [s - .4, s + .4], 3.03, 4.2, .5, 0)
    w = Wand([(22.30, 3.05), (22.30, -3.08)])
    f.fenster(w, [1.27, 5.17], 3.3, 4.3, 1.1, 0)
    f.fenster(w, [3.25], SO, 4.3, 1.1, 0, HO, 4)
    f.giebel(w, 3.25, [(1.0, 4.4), (.9, 5.0), (.45, 5.9), (0, 6.3)], 4.4, dick=.4, d=.2, mat=S, k=FERN_DUNKEL)
    for p in CH[1:-1]:                                               # Strebepfeiler
        r = np.array([p[0] - 15.6, p[1] - CZ]) / math.hypot(p[0] - 15.6, p[1] - CZ)
        c = tuple(np.array(p) + r * .1)
        R = [(c[0] - .35, c[1] + .35), (c[0] + .35, c[1] + .35), (c[0] + .35, c[1] - .35), (c[0] - .35, c[1] - .35)]
        f.zug(R, 4.5, 8.2, P, True)
        f.helm(R, 8.2, c, 9.1, 0, ZI, **KK)
    for V in (QS, QN):
        for p in V[1:-1]:
            r = np.array([p[0] - QX, p[1] - math.copysign(8.1, p[1])])
            c = tuple(np.array(p) + r / np.hypot(*r) * .15)
            R = quadrat(c[0], c[1], .52)
            f.zug(R, UK, 8.2, P, True)
            g.poly(ZI, [(x, 8.2, z) for x, z in R], n=(0, 1, 0), **KK)
    # Giebel
    f.giebel(Wand([(GX, 7.35), (GX, -7.55)]), 7.35 - GM_, FO + [(1.0, 20.6), (.45, 21.1), (.42, 21.7), (0, 21.88)], 5.0, dick=.5, t=.50)
    w = Wand([(XW, -7.40), (XW, TZ - TV)])
    m = WM + 7.40
    f.giebel(w, m, [(m, 9.6), (m, 10.9), (3.95, 11.6), (3.42, 13.92)] + FW, SO, [(w.L - m, 9.6), (w.L - m, 13.92)] + FW, t=.36, hinten=9.0, k=dict(ash=0, age=.45), mat=PA)
    f.scheibe(w, m, 12.91, .62, S, 6, .03, **FERN_DUNKEL)
    f.scheibe(w, m, 12.91, .44, 'GlasMilch', 6)
    c = w.xz(m, -.16)
    kreuz(g, c, 17.8, 19.5, .70, 18.78, .24, .24, S, 'z', **XK)
    w = Wand([(-16.95, -7.40), (XW, -7.40)])
    f.giebel(w, w.L / 2, [(w.L / 2, 9.6), (w.L / 2, 10.9)] + FN, SO, t=.40, hinten=9.0)
    f.fenster(w, [w.L / 2 - .5, w.L / 2 + .5], 5.6, 7.8, .62, 0)
    # Turm
    for i in range(4):
        w = Wand([TQ_[i], TQ_[(i + 1) % 4]])
        m = w.L / 2
        f.giebel(w, m, [(x * m / TV, y) for x, y in FT], 25.9, dick=.42, t=.42)
        f.fenster(w, [m], 19.95, 25.70, 2.5, 0, S, 4, .03)
        f.fenster(w, [m - .53, m + .53], 19.95, 23.4, .86, 0, HO)
        f.scheibe(w, m, 24.62, .95, 'Zifferblatt', 6, .08, **ZK)
        g.box(w, m - 1.42, m + 1.42, 18.3, 19.95, 0, .82, S, faces='flrtb', **FERN_DUNKEL)
        f.spitze(w.xz(m, -.2), 31.3, 33.1, .3)
    c = (TX, TZ)
    I = quadrat(TX, TZ, TH - .30, TV - .30)
    g.poly(SF, [(x, 26.45, z) for x, z in I], n=(0, 1, 0), **SFK)
    for (a, y), (b, z) in zip([(2.86, 26.4), (2.55, 32.4)], [(2.55, 32.4), (1.62, 36.58)]):
        f.helm(acht(c, a), y, c, z, b / a, SF, **SFK)
    f.zug(acht(c, 1.66), 36.5, 38.1, RO, True, ash=0, age=.35)
    f.helm(acht(c, 1.66), 38.0, c, 38.34, 1.22, RO, ash=0, age=.3)
    for (a, y), (b, z) in zip([(2.03, 38.3), (1.26, 39.4), (1.02, 42.5)], [(1.26, 39.4), (1.02, 42.5), (.27, 48.7)]):
        f.helm(acht(c, a), y, c, z, b / a, SF, **SFK)
    f.helm(quadrat(TX, TZ, .27, .27), 48.6, c, 51.6, .3, ZI, **KK)
    fernprofil(g, 'Gold', c, [(0, 51.3), (.5, 51.82), (0, 52.35)], 5, **ZK)
    f.stab(c, 52.2, 57.3, .10, EI)
    flaeche(g, Wand([(c[0] - 2, c[1]), (c[0] + 2, c[1])]), [(1.0, 54.4), (3.0, 54.4), (3.0, 54.9), (1.0, 54.9)], 0, EI, **ZK)
    for qx in (-1, 1):
        for qz in (-1, 1):
            e = (TX + qx * 2.45, TZ + qz * 2.51)
            R = quadrat(e[0], e[1], .58, .58)
            f.zug(R, 26.0, 29.10, SF, True, **SFK)
            f.zug(R, 29.10, 29.9, RO, True, ash=0, age=.35)
            f.helm(quadrat(e[0], e[1], .72, .72), 29.85, e, 33.8, 0, SF, **SFK)
            r = math.sqrt(.5)
            balken(g, (TX + qx * TH, TZ + qz * TV), (qx * r, qz * r), 1.22, .24, .40, .18, .24, 26.37, XK)
    # Dachreiter
    c = (3.85, -.05)
    f.zug(acht(c, .95), 18.0, 23.1, RO, True, ash=0, age=.33)
    f.helm(acht(c, 1.30), 23.1, c, 24.3, .57, SF, **SFK)
    f.helm(acht(c, .74), 24.3, c, 30.3, .07, SF, **SFK)
    fernprofil(g, 'Gold', c, [(0, 30.3), (.24, 30.54), (0, 30.8)], 4, **ZK)
    f.stab(c, 30.70, 32.75, .09, EI)
    for x, z, y in ((CX, CZ, CY), (QX, QZ, QY), (QX, -QZ - .08, QY)):
        f.spitze((x, z), y - .1, y + 1.7, .2, ZI, **KK)
    # Hauben
    for (a, y), (b, z) in zip([(1.34, 5.7), (1.03, 6.28), (.80, 6.74)], [(1.03, 6.28), (.80, 6.74), (.05, 7.4)]):
        f.helm(quadrat(HS[0], HS[1], a, a), y, HS, z, b / a, ZI, **KK)
    f.zug(acht(HN, AN + .16), 4.16, 6.0, HO, True, **SK)
    f.zug(acht(HN, AN), UK, 4.2, S, True)
    f.helm(acht(HN, 2.52), 6.05, HN, 7.62, .36, ZI, **KK)
    g.poly(HO, [(x, 6.02, z) for x, z in acht(HN, 2.52)], n=(0, -1, 0), **SK)
    f.zug(quadrat(HN[0], HN[1], .6, .6), 7.55, 8.2, HO, True, **SK)
    f.helm(quadrat(HN[0], HN[1], .9, .9), 8.1, HN, 9.3, 0, ZI, **KK)
    dachwerk(g, dachkoerper(), schnitt=False, **TK)
    farbbild(g, S, steinfarbe)
    umbenennen(g)
    f.ende()
    return g
