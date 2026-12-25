"""Kirche Briesnitz, Dresden, Merbitzer Straße (Turm von 1502, Umbau 1881/82 durch Gotthilf Ludwig Möckel): Bruchsteinbau mit Sandsteingliederung,
quadratischer Westturm mit Maßwerkbrüstung, vier Eckpavillons und offener achteckiger Laterne, Schiff mit Kleeblattgalerie unter der Traufe, Nordquerhaus,
Südkapelle mit Türmchen, zwei runde Treppentürme, Vieleckchor mit Dachreiter.

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000Bv9p), +x Chor, -z Nordseite, y über 21,0.
Grundriss aus LoD2, Höhen und Gliederung aus zehn gemeinsam gelösten Fotokameras und einem einzelnen Südfoto (±0,1 bis 0,3 m, Turmspitze ±0,4 m), gegen DOM1 geprüft.
Nicht belegt: Nord- und Ostseite des Turms unterhalb der Brüstung im Einzelnen, Südwand westlich der Kapelle, Südseite des Chors, Ostteil des Südostanbaus,
Fenster im Querhausgiebel nur aus schrägem Foto. Das Relief über dem Kapellenportal ist nur in Größe, Teilung und Farbe angedeutet.
"""
import random
from kirchenlib import *
from blasewitz import fuge, prisma, block, absatz, krabbe, speier, fallrohr

INFO = {"file": "briesnitz.glb", "x": -4008.063, "z": -2003.578, "y": 21.0, "yaw": 16.723, "teilhoehe": 22.0, "zelle": 80.0, "boden": -.3, "glied": .10,
        "notes": "Kirche Briesnitz: Westturm mit Eckpavillons und Achtecklaterne, Schiff mit Kleeblattgalerie, Nordquerhaus, Südkapelle, Vieleckchor"}
B, S, D, GL, ZI, EI = 'BruchBriesnitz', 'SandBriesnitz', 'Schiefer', 'GlasBlasewitz', 'Zink', 'Eisen'
UK = -2.6
TX, TZ, RT = -19.77, -.80, 4.75                              # Turmachse, halbe Breite
XW, XO, ZN, ZS, FZ = -16.05, 15.62, -7.05, 5.55, -.79        # Schiff: West-, Ost-, Nord-, Südwand, Firstachse
TR, FI, XF0, XF1 = 9.85, 18.5, -13.6, 13.87                  # Traufe, First und seine Enden
QX0, QX1, QZ, QM, QT, QF = 7.31, 15.60, -10.63, 11.46, 8.35, 14.5        # Nordquerhaus
KX0, KX1, KZ, KM, KT, KF = -3.73, 2.03, 10.63, -.87, 8.20, 13.30         # Südkapelle
CP = [(15.62, 3.76), (21.01, 3.75), (24.44, 1.36), (24.47, -3.17), (20.63, -5.43), (15.60, -5.43)]
CT, CF, CX = 8.42, 16.36, 21.25                              # Chor: Traufe, First, Firstende
NT, ST = (6.40, -8.50, 1.50), (3.45, 5.25, 1.60)             # Treppentürme (x, z, Halbmesser)
PN, PS = (1.45, -4.10, -10.02), (-10.02, 8.45)               # Strebepfeiler
FN, FS = (3.45, -1.48, -7.00, -12.90), (-12.90, -6.95, 6.14, 12.06)      # Fensterachsen
AX0, AX1, AZ = 8.57, 15.63, 10.17                            # Südostanbau
W1, SAND, HELL, DU = dict(ash=1.0, age=.30), dict(ash=0.0, age=.46), dict(ash=0.0, age=.22), dict(ash=0.0, age=.88)
QU = dict(ash=0.0, age=.84)
ZK = dict(ash=0, age=0)
DK = dict(ash=1.0, age=.40)


class Klee(Op):
    """Kleeblattbogen: zwei seitliche und ein oberer Pass über dem Kämpfer y1"""

    def __init__(self, c, w, y0, y1, n=14):
        super().__init__(c, w, y0, y1, 'arch', n=n)
        self.rise = w * .62
        self.top = y1 + self.rise

    def ss(self, ds=1e9):
        h = self.w / 2
        x = np.array([-1, -.94, -.78, -.60, -.50, -.40, -.22, 0]) if not lmlib.GROB else np.array([-1, -.6, 0])
        x = np.concatenate([x, -x[::-1][1:]])
        return self.c + x * h

    def hi(self, s):
        h = self.w / 2
        x = np.abs(np.asarray(s, float) - self.c) / h
        a = np.sqrt(np.maximum(0, .42 ** 2 - (x - .58) ** 2))
        b = .74 + np.sqrt(np.maximum(0, .50 ** 2 - x ** 2))
        return self.y1 + h * np.where(x < .50, b, a)


class Vier(Op):
    """stehender Vierpass als durchbrochenes Brüstungsfeld"""

    def __init__(self, c, w, y0, y1):
        super().__init__(c, w, y0, y1, 'oval')

    def ss(self, ds=1e9):
        x = np.array([-1, -.95, -.80, -.55, -.465, -.455, -.36, -.18, 0])
        return self.c + np.concatenate([x, -x[::-1][1:]]) * self.w / 2

    def hi(self, s):
        x = np.minimum(np.abs(np.asarray(s, float) - self.c) / (self.w / 2), 1)
        q = np.sqrt(np.maximum(0, .48 ** 2 - (x - .52) ** 2))
        o = np.where(x < .46, .54 + np.sqrt(np.maximum(0, .46 ** 2 - x ** 2)), 0)
        return (self.y0 + self.y1) / 2 + (self.y1 - self.y0) / 2 * np.maximum(q, o)


def weiter(o, e):
    """dieselbe Öffnung mit um e nach außen versetztem Bogen"""
    if isinstance(o, Spitz):
        return Spitz(o.c, o.w + 2 * e, o.y0, o.y1, (o.q * o.w + e) / (o.w + 2 * e), n=o.n)
    return Op(o.c, o.w + 2 * e, o.y0, o.y1 + (e if o.kind == 'rect' else 0), o.kind, n=o.n)


def kante(g, w, o, d, **k):
    """umlaufende Schmalseite einer vor die Wand tretenden Rechteckplatte"""
    g.sweep(S, [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)], [(0, -.02), (0, d)], w=w, plane='v', closed=True, **k)


def gewaende(g, w, o, prof, mat=S, k=SAND, d=0.0, bank=.25, bmat=S, bk=DU):
    """gestufte Laibung einer Öffnung: prof = [(Abstand nach außen, Tiefe)] vom Wandausschnitt bis zur lichten Öffnung; liefert den Ausschnitt für die Wand.
    bank = Höhe, um die der Wasserschlag außen tiefer liegt"""
    a = weiter(o, prof[0][0])
    a.y0 = o.y0 - bank
    if lmlib.FLACH:
        a.flach = o.flach = True
        return a
    g.sweep(mat, [(o.a, a.y0)] + o.contour(w.ds)[1:-1] + [(o.b, a.y0)], prof, w=w, plane='v', base=d, **k)
    t = prof[-1][1]
    e = prof[0][0]
    i = prof[-1][0]
    P = lambda s, y, q: punkt(w, s, y, d + q)
    g.dach(bmat, [P(a.a, a.y0, prof[0][1]), P(a.b, a.y0, prof[0][1]), P(o.b + i + .001, o.y0, t), P(o.a - i - .001, o.y0, t)], **bk)
    return a


def scheibe_glas(g, w, o, d, mat=GL, quer=0, laengs=()):
    """Glasfläche mit Windeisen"""
    s = o.ss(w.ds)
    g.between(w, s, o.lo(s), o.hi(s), d, mat, age=0, ash=0)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for i in range(1, quer):
        y = o.y0 + (o.top - o.y0) * i / quer
        h = o.half(y)
        if h > .08:
            g.box(w, o.c - h, o.c + h, y - .012, y + .012, d, d + .02, EI, faces='ftb', **ZK)
    for x in laengs:
        g.box(w, x - .009, x + .009, o.y0, float(o.hi(x)), d, d + .015, EI, faces='flr', **ZK)
    g.grp = gr


def quader(g, w, s, y0, y1, q, hoch=.43, lang=(.95, .52), start=0, k=QU, v=.014):
    """Eckquader an der Wandkante s, Verzahnung in Richtung q; v = Vorsprung"""
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        a = sorted((s, s + q * (lang[0] + lang[1]) / 2))
        g.rect(w, a[0], a[1], y0, y1, .02, S, **dict(k, age=k['age'] * .78))
        return
    gr, g.grp = g.grp, 'nah'
    n = max(1, int(round((y1 - y0) / hoch)))
    h = (y1 - y0) / n
    for i in range(n):
        l = lang[(i + start) % 2] * (1 + .10 * math.sin(7.3 * i + 3 * s))
        a = sorted((s - q * v, s + q * l))
        kk = dict(k, age=min(1, max(0, k['age'] + .10 * math.sin(5.1 * i + s))))
        g.box(w, a[0], a[1], y0 + i * h + .010, y0 + (i + 1) * h - .010, 0, v, S, faces='flrtb', **kk)
    g.grp = gr


def findlinge(g, w, n, s0, s1, y0, y1, meiden=(), saat=1, hoehen=(.13, .16, .20)):
    """einzelne dunkle Sandsteinblöcke, die auf den Fotos zwischen den hellen Plänerlagen sitzen"""
    if lmlib.GROB:
        return
    z = random.Random(saat)
    gr, g.grp = g.grp, 'nah'
    alt = list(meiden)
    for _ in range(n * 4):
        if n <= 0:
            break
        b, h = z.uniform(.26, .62), z.choice(hoehen)
        s, y = z.uniform(s0, s1 - b), z.uniform(y0, y1 - h)
        q = (s - .06, s + b + .06, y - .05, y + h + .05)
        if any(q[0] < m[1] and q[1] > m[0] and q[2] < m[3] and q[3] > m[2] for m in alt):
            continue
        alt.append(q)
        g.box(w, s, s + b, y, y + h, 0, .010, S, faces='flrtb', ash=0, age=z.uniform(.70, .98))
        n -= 1
    g.grp = gr


def gurt(g, pfad, y, aus=.09, h=.20, w=None, closed=False, k=DU):
    """Gurtgesims mit steilem Wasserschlag"""
    g.sweep(S, pfad, [(0, y - h), (aus * .45, y - h * .8), (aus, y - h * .55), (aus, y - h * .30), (0, y)], w=w, closed=closed, caps=not closed, **k)


def rinne(g, pfad, y, d=.18, w=None, closed=False):
    """Zinkrinne vor der Traufe"""
    g.sweep(ZI, pfad, [(d - .06, y - .16), (d + .05, y - .13), (d + .12, y - .05), (d + .11, y + .01), (d - .04, y + .02)], w=w, closed=closed, caps=not closed, **ZK)


def kleegalerie(g, w, s0, s1, schlitze, y0=8.11, y1=9.41, teil=.73, grund=B, enden=True):
    """Blendgalerie unter der Traufe: Kleeblattbögen zwischen Säulchen, in einzelnen Feldern schmale Fenster; schlitze(i, n) sagt, in welchen"""
    if s1 - s0 < .4:
        return
    n = max(1, int(round((s1 - s0) / teil)))
    b = (s1 - s0) / n
    if lmlib.GROB > .2 or lmlib.FLACH:
        g.rect(w, s0, s1, 8.02, y1, .0, S, **HELL)
        for i in range(n):
            if schlitze(i, n):
                g.rect(w, s0 + (i + .5) * b - .1, s0 + (i + .5) * b + .1, y0 + .4, y0 + .9, .03, 'TuerDunkel', **ZK)
        return
    ops = [Klee(s0 + (i + .5) * b, b - .13, y0 + .07, y1 - .52) for i in range(n)]
    g.panel(w, s0, s1, y0, y1, ops, 0, S, **HELL)
    for i, o in enumerate(ops):
        g.sweep(S, o.contour(w.ds), [(.035, 0), (.035, .02), (0, .015), (0, -.13)], w=w, plane='v', **SAND)
        g.box(w, o.a, o.b, o.y0 - .01, o.y0, -.13, 0, S, faces='t', **DU)
        s = o.ss(w.ds)
        if schlitze(i, n):                                   # Werksteinplatte mit eingeschnittenem Fensterschlitz
            t = Op(o.c, .19, y0 + .36, y0 + .82, 'arch', n=4)
            g.panel(w, o.a, o.b, o.y0, o.y1, [t], -.10, S, **HELL)
            g.between(w, s, np.full_like(s, o.y1), o.hi(s), -.10, S, **HELL)
            g.sweep(S, t.contour(w.ds), [(0, 0), (0, -.16)], w=w, plane='v', base=-.10, **SAND)
            g.box(w, t.a, t.b, t.y0 - .01, t.y0, -.26, -.10, S, faces='t', **DU)
            q = t.ss(w.ds)
            g.between(w, q, t.lo(q), t.hi(q), -.25, GL, **ZK)
        else:
            g.between(w, s, o.lo(s), o.hi(s), -.12, grund, **W1)
    gr, g.grp = g.grp, 'nah'
    for i in range(0 if enden else 1, n + (1 if enden else 0)):
        s = min(max(s0 + i * b, s0 + .05), s1 - .05)
        g.lathe(S, (s, .005), [(.052, y0 + .02), (.052, y0 + .09), (.034, y0 + .13), (.034, y1 - .66), (.055, y1 - .58), (.055, y1 - .53), (0, y1 - .53)], 6, a0=0, a1=180, w=w, **HELL)
    g.grp = gr


def galeriegrund(g, w, K):
    """glatte Wandstücke der Galeriezone zwischen den Feldern: K = Feldgrenzen (Anfang, Ende, Anfang, Ende)"""
    for a, b in zip([0] + list(K[1::2]), list(K[::2]) + [w.L]):
        if b - a > .01:
            g.rect(w, a, b, 8.02, 9.41, 0, S, ash=1.0, age=.45)


def masswerkfenster(g, w, c, y0, yk, br=1.10, q=.68, t=.42, sued=False, mat=B, k=W1):
    """zweibahniges Fenster mit großem Kreis und zwei kleinen im Spitzbogen; liefert den Wandausschnitt"""
    o = Spitz(c, br, y0, yk, q, n=14)
    if sued:                                                 # breite Schräge aus Sandstein
        a = gewaende(g, w, o, [(.30, 0), (.30, .02), (.24, .02), (.02, -.30), (0, -.30), (0, -t)], S, dict(ash=1.0, age=.45), bank=.12)
    else:                                                    # Bruchsteinlaibung, erst innen Werkstein
        a = gewaende(g, w, o, [(.12, 0), (.055, -.27)], mat, dict(k, age=.55), bank=.16)
        if not lmlib.FLACH:
            g.sweep(S, o.contour(w.ds), [(.055, -.27), (.0, -.27), (0, -t)], w=w, plane='v', **HELL)
            g.box(w, o.a - .055, o.b + .055, o.y0 - .01, o.y0, -t, -.27, S, faces='t', **DU)
    if lmlib.FLACH:
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), .06, GL, **ZK)
        g.box(w, c - .05, c + .05, y0, yk, 0, .09, S, faces='flr', **HELL)
        return a
    z = -t + .07
    scheibe_glas(g, w, o, -t + .02, GL, 7, (c - br * .25, c + br * .25))
    P = lambda s, y: punkt(w, s, y, z)
    n = 6 if not lmlib.GROB else 4
    g.tube(S, [P(c, y0), P(c, yk + .05)], .055, n, **HELL)
    r = br * .185
    m = yk + br * .40
    reif(g, w, c, m, r, z, .032, S, 14 if not lmlib.GROB else 8, seg=4, **HELL)
    if not lmlib.GROB:
        for e in (-1, 1):
            u = Op(c + e * br * .25, br * .46, y0, yk - .14, 'arch', n=8)
            s = u.ss()
            g.tube(S, [P(x, y) for x, y in zip(s, u.hi(s))], .034, 4, **HELL)
            reif(g, w, c + e * br * .29, yk + br * .16, br * .085, z, .025, S, 8, seg=4, **HELL)
        for a_ in (90, 210, 330):                            # Dreipass im Kreis
            t_ = math.radians(a_)
            reif(g, w, c + r * .48 * math.cos(t_), m + r * .48 * math.sin(t_), r * .46, z, .018, S, 5, a_ - 105, a_ + 105, 4, **HELL)
    if not sued:                                             # Sohlbank
        g.box(w, c - br * .5 - .22, c + br * .5 + .22, y0 - .30, y0 - .16, 0, .07, S, faces='flrtb', **DU)
    return a


def zwillingsfenster(g, w, c, y0=1.68, y1=3.52, br=1.68, sims=True):
    """gekuppeltes Kleeblattfenster mit Mittelsäulchen in bündigem Werksteinrahmen; liefert den Ausschnitt"""
    o = Op(c, br, y0, y1)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, y0, y1, .02, S, **HELL)
        for e in (-1, 1):
            g.rect(w, c + e * .355 - .20, c + e * .355 + .20, y0 + .33, y1 - .2, .05, GL, **ZK)
        o.flach = True
        return o
    L = [Klee(c + e * .355, .43, y0, y1 - .42) for e in (-1, 1)]
    g.panel(w, o.a, o.b, y0, y1, L, .012, S, **HELL)
    kante(g, w, o, .012, **HELL)
    for l in L:
        i = Op(l.c, .39, y0 + .34, y1 - .40)
        g.sweep(S, l.contour(w.ds), [(.03, .012), (.03, .035), (0, .02), (0, -.24)], w=w, plane='v', **HELL)
        g.dach(S, [punkt(w, l.a, y0, .01), punkt(w, l.b, y0, .01), punkt(w, l.b, y0 + .34, -.22), punkt(w, l.a, y0 + .34, -.22)], **SAND)
        s = l.ss(w.ds)
        g.between(w, s, np.full_like(s, i.y1), l.hi(s), -.14, S, **HELL)
        g.box(w, l.a, l.b, i.y1 - .01, i.y1, -.24, -.14, S, faces='b', **HELL)
        g.rect(w, l.a, l.b, y0 + .30, i.y1, -.22, GL, **ZK)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for j in range(1, 6):
                y = i.y0 + (i.y1 - i.y0) * j / 6
                g.box(w, l.a, l.b, y - .009, y + .009, -.22, -.20, EI, faces='ftb', **ZK)
            g.grp = gr
    if not lmlib.GROB:
        g.lathe(S, w.xz(c, .015), [(.105, y0 + .10), (.105, y0 + .20), (.085, y0 + .27), (.062, y0 + .32), (.062, y1 - .66), (.075, y1 - .63), (.075, y1 - .60), (.11, y1 - .45), (.115, y1 - .40)], 8, **HELL)
    if sims:
        g.box(w, o.a - .10, o.b + .10, y0 - .28, y0, 0, .11, S, faces='flrtb', **DU)
    return o


def pfeiler(g, w, s, b=.41, blume=True, d0=1.55, d1=.96, y0=5.67, y1=6.23, yt=8.44, yg=9.12):
    """Strebepfeiler: breiter Fuß, bemooster Wasserschlag, schlanker Schaft mit Satteldach und Kreuzblume"""
    k = dict(ash=1.0, age=.56)
    prisma(g, w, s, b + .10, d0 + .10, UK, b + .10, d0 + .10, 1.55, S, **k)
    prisma(g, w, s, b + .10, d0 + .10, 1.55, b + .02, d0, 1.80, S, **DU)
    prisma(g, w, s, b + .02, d0, 1.80, b + .02, d0, y0, S, **k)
    prisma(g, w, s, b + .06, d0 + .06, y0, b + .06, d0 + .055, y0 + .07, 'MoosSand', **DU)
    prisma(g, w, s, b + .06, d0 + .055, y0 + .07, b, d1, y1 + .05, 'MoosSand', ash=0, age=.55)
    P = lambda a, y, d: punkt(w, a, y, d)
    N = w.n[0]
    if not lmlib.FLACH:
        fuge(g, S, [P(s + q * (b + .06), y0, d) for q, d in ((-1, 0), (1, 0), (1, d0 + .06), (-1, d0 + .06))], (0, -1, 0), **DU)
    prisma(g, w, s, b, d1, y1, b, d1, yt, S, ash=1.0, age=.30)
    # Satteldach mit vorstehender Platte, dahinter bis in die Wand
    fuge(g, S, [P(s - b, yt, d1), P(s + b, yt, d1), P(s, yg - .06, d1)], (N[0], 0, N[1]), ash=0, age=.75)
    for q in (-1, 1):
        a, e = (s + q * (b + .07), yt - .10), (s, yg)
        g.dach(S, [P(a[0], a[1], d1 + .07), P(e[0], e[1], d1 + .07), P(e[0], e[1], -.05), P(a[0], a[1], -.05)], ash=0, age=.92)
        if not lmlib.GROB:
            n = np.array([-(e[1] - a[1]), e[0] - a[0]])
            n = n / np.linalg.norm(n) * (-1 if n[1] > 0 else 1) * .10
            fuge(g, S, [P(a[0], a[1], d1 + .07), P(e[0], e[1], d1 + .07), P(e[0], e[1] - .13, d1 + .07), P(a[0] + n[0], a[1] + n[1], d1 + .07)], (N[0], 0, N[1]), **DU)
            t = w.t[0] * q
            fuge(g, S, [P(a[0], a[1], d1 + .07), P(a[0] + n[0], a[1] + n[1], d1 + .07), P(a[0] + n[0], a[1] + n[1], -.05), P(a[0], a[1], -.05)], (t[0], -.5, t[1]), **DU)
            fuge(g, S, [P(a[0] + n[0], a[1] + n[1], d1 + .07), P(e[0], e[1] - .13, d1 + .07), P(e[0], e[1] - .13, d1 - .02), P(a[0] + n[0], a[1] + n[1], d1 - .02)], (-t[0], -1, -t[1]), **DU)
    if blume and not lmlib.FLACH:
        kreuzblume(g, w.xz(s, d1 - .06), yg - .06, .50, .17, S)


# ---------------------------------------------------------------- Turm
def turmseite(g, w, uhren):
    """Turmwand mit Gurten; Schallfenster überall, das Uhrfeld nur West und Süd"""
    m = w.L / 2
    ops = []
    meiden = [(m - 2.1, m + 2.1, 13.6, 23.2), (-1, .9, 0, 24), (w.L - .9, w.L + 1, 0, 24), (-1, 99, 5.5, 6.05)]
    if uhren == 2:                                           # Westseite: Portal, Laterne, Kielbogenfenster
        ops += westportal(g, w, m + .20)
        ops += kielfenster(g, w, m + .15)
        meiden += [(m - 1.5, m + 1.9, 0, 5.3), (m - .6, m + .9, 6.8, 8.9)]
    elif uhren == 1:
        ops += kielfenster(g, w, m)
        meiden += [(m - .8, m + .8, 6.8, 8.9)]
    ops += schallpaar(g, w, m)
    g.panel(w, 0, w.L, 1.58, 23.15, ops, 0, B, **W1)
    findlinge(g, w, 72, .9, w.L - .9, 1.7, 23.0, meiden, 11 + int(uhren) + int(abs(w.p[0][0])), (.16, .20, .27, .34))
    findlinge(g, w, 15, .9, w.L - .9, 21.2, 23.0, [(m - 2.0, m + 2.0, 0, 23)], 90 + int(abs(w.p[0][1])), (.20, .27, .34))
    if uhren:
        uhrfeld(g, w, m)
    else:                                                    # Brüstungsfeld unter den Schallfenstern auch ohne Uhr
        bruestungsfeld(g, w, m)
    for a, q in ((0, 1), (w.L, -1)):
        quader(g, w, a, 1.6, 23.1, q, .435, (.98, .55), start=0 if q > 0 else 1)


def westportal(g, w, c):
    o = Spitz(c, 1.62, .75, 2.18, .82, n=16)
    a = weiter(o, .66)
    P = [(.66, 0), (.66, .06), (.52, .06), (.47, .0), (.44, -.12), (.36, -.12), (.32, -.04), (.27, -.10), (.24, -.24), (.16, -.24), (.12, -.16), (.07, -.24), (.05, -.38), (0, -.40), (0, -.62)]
    if lmlib.FLACH:
        s = a.ss(w.ds)
        g.between(w, s, a.lo(s), a.hi(s), .04, S, **DU)
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), .08, 'TuerDunkel', **ZK)
        a.flach = True
        return [a]
    a.y0 = 1.58
    g.sweep(S, [(o.a, UK)] + o.contour(w.ds)[1:-1] + [(o.b, UK)], P, w=w, plane='v', ash=0, age=.70)
    # Tür: linker Flügel geschlossen, rechter offen ins Dunkel, wie auf dem Foto
    s = o.ss(w.ds)
    l, r = s <= o.c + 1e-6, s >= o.c - 1e-6
    g.between(w, s[l], o.lo(s[l]), o.hi(s[l]), -.52, 'TuerBraun', age=.9, ash=0)
    g.between(w, s[r], o.lo(s[r]), o.hi(s[r]), -.60, 'TuerDunkel', **ZK)
    g.box(w, o.c - .04, o.c + .02, o.y0, o.top - .02, -.60, -.49, 'TuerBraun', faces='flr', age=.5, ash=0)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i in range(5):
            x = o.a + .12 + .13 * i
            g.box(w, x - .008, x + .008, o.y0 + .1, float(o.hi(x)) - .05, -.52, -.505, 'TuerBraun', faces='flr', age=1, ash=0)
        g.box(w, c - .56, c - .26, 2.30, 2.75, -.52, -.49, GL, faces='flrtb', **ZK)
        g.grp = gr
        # Wandlaterne über dem Scheitel und Schaukasten links
        g.tube(EI, [punkt(w, c, 4.12, 0), punkt(w, c, 4.30, .16), punkt(w, c, 4.42, .28)], .022, 5, **ZK)
        q = w.xz(c, .28)
        g.lathe(EI, q, [(.0, 4.36), (.13, 4.42), (.15, 4.46)], 6, **ZK)
        g.lathe('GlasMilch', q, [(.13, 4.46), (.19, 4.90)], 6, **ZK)
        g.lathe(EI, q, [(.22, 4.88), (.22, 4.92), (.08, 5.06), (.03, 5.18), (0, 5.24)], 6, **ZK)
    g.box(w, c - 2.72, c - 1.68, 1.68, 2.36, 0, .13, 'TuerBraun', faces='flrtb', age=.3, ash=0)
    g.rect(w, c - 2.64, c - 1.76, 1.76, 2.26, .135, 'Zifferblatt', **ZK)
    for i in range(2):                                       # Schwelle und Stufe
        g.box(w, c - .95 - .3 * i, c + .95 + .3 * i, UK, .75 - .15 * i, -.62 if i == 0 else .10, .10 + .34 * i, 'StufenSand', faces='flrt', ash=0, age=.5)
    return [a]


def kielfenster(g, w, c):
    """kleines Rechteckfenster mit Kielbogen und Rautenglas"""
    r = Op(c, 1.09, 7.14, 8.66)
    o = Op(c, .46, 7.32, 7.98, 'kiel', rise=.36, n=8)
    if lmlib.FLACH:
        g.rect(w, r.a, r.b, r.y0, r.y1, .03, S, **SAND)
        g.rect(w, o.a, o.b, o.y0, 8.2, .06, GL, **ZK)
        r.flach = True
        return [r]
    g.panel(w, r.a, r.b, r.y0, r.y1, [o], .015, S, **SAND)
    kante(g, w, r, .015, **SAND)
    g.fenster(w, o, dep=.24, d=.015, mat=S, glas='GlasMilch', holz='TuerBraun' if not lmlib.GROB else None, cols=1, rows=1, rahmen=.03, frame=[(.09, 0), (.05, -.05), (.02, -.05)] if not lmlib.GROB else None, **SAND)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):                                    # Rautenblei
            for i in range(-2, 9):
                a = (o.a, 7.32 + .13 * i)
                e = (o.b, a[1] + .60)
                if q < 0:
                    a, e = (o.b, a[1]), (o.a, e[1])
                f0, f1 = max(0, (7.33 - a[1]) / .60), min(1, (8.12 - a[1]) / .60)
                if f1 - f0 > .05:
                    X = lambda f: punkt(w, a[0] + (e[0] - a[0]) * f, a[1] + .60 * f, -.205)
                    g.tube(EI, [X(f0), X(f1)], .006, 3, **ZK)
        g.grp = gr
    g.box(w, r.a - .03, r.b + .03, 6.97, 7.14, 0, .10, S, faces='flrtb', **DU)
    return [r]


def schallpaar(g, w, m):
    """zwei Schallfenster mit Maßwerkkopf und Mittelsäulchen"""
    out = []
    for q in (-1, 1):
        o = Spitz(m + q * .89, 1.42, 19.42, 21.52, .62, n=14)
        a = weiter(o, .20)
        if lmlib.FLACH:
            s = a.ss(w.ds)
            g.between(w, s, a.lo(s), a.hi(s), .03, S, **DU)
            s = o.ss(w.ds)
            g.between(w, s, o.lo(s), o.hi(s), .06, 'TuerDunkel', **ZK)
            a.flach = True
            out.append(a)
            continue
        g.sweep(S, o.contour(w.ds), [(.20, 0), (.20, .09), (.14, .11), (.09, .03), (.05, -.10), (.0, -.12), (0, -.55)], w=w, plane='v', ash=0, age=.72)
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), -.55, 'TuerDunkel', **ZK)
        g.box(w, a.a, a.b, 19.40, 19.42, -.55, .03, S, faces='t', **DU)
        # Kopf: volle Platte mit Vierpass, darunter zwei Lamellenfelder
        P = lambda x, y, d=-.20: punkt(w, x, y, d)
        g.tube(S, [P(o.c, 19.42), P(o.c, 21.45)], .075, 6 if not lmlib.GROB else 4, **SAND)
        yv = 21.82
        kreis = Op(o.c, .58, yv - .29, yv + .29, 'oval', n=14)
        T = [(float(a_), float(b_)) for a_, b_ in zip(s, o.hi(s))]
        giebelwand(g, w, T, 21.42, [kreis], -.20, S, ash=0, age=.65)
        g.box(w, o.a, o.b, 21.41, 21.42, -.34, -.20, S, faces='b', **DU)
        g.sweep(S, kreis.contour(w.ds), [(.05, 0), (.05, .03), (0, .02), (0, -.12)], w=w, plane='v', closed=True, base=-.20, **DU)
        for e in (-1, 1):
            f = Op(o.c + e * .355, .60, 19.42, 21.42)
            if not lmlib.GROB:
                gr, g.grp = g.grp, 'nah'
                for i in range(9):                           # rotbraune Bretter
                    y = 19.52 + .212 * i
                    q4 = [punkt(w, f.a, y, -.18), punkt(w, f.b, y, -.18), punkt(w, f.b, y + .17, -.36), punkt(w, f.a, y + .17, -.36)]
                    g.dach('LadenBraun', q4, age=.25, ash=0)
                    g.rect(w, f.a, f.b, y - .035, y, -.18, 'LadenBraun', age=.05, ash=0)
                    fuge(g, 'LadenBraun', [(x_, y_ - .035, z_) for x_, y_, z_ in q4], (0, -1, 0), age=.8, ash=0)
                g.grp = gr
            else:
                g.rect(w, f.a, f.b, 19.42, 21.42, -.30, 'LadenBraun', age=.8, ash=0)
        if not lmlib.GROB:
            for i in range(4):
                t = math.radians(90 * i)
                reif(g, w, o.c + .15 * math.cos(t), yv + .15 * math.sin(t), .13, -.22, .025, S, 6, 90 * i - 120, 90 * i + 120, 4, **SAND)
        out.append(a)
    if not lmlib.FLACH:                                      # Säulen neben und zwischen den Fenstern
        for x, r in ((m, .13), (m - 1.86, .09), (m + 1.86, .09)):
            g.lathe(S, (x, .05), [(r * 1.5, 19.22), (r * 1.5, 19.45), (r, 19.55), (r, 21.20), (r * 1.25, 21.24), (r * 1.7, 21.50), (r * 1.7, 21.60), (0, 21.62)], 8, a0=0, a1=180, w=w, **DU)
    return out


def bruestungsfeld(g, w, m):
    """Maßwerkbrüstung aus zwei Netzfeldern unter den Schallfenstern"""
    if lmlib.FLACH:
        g.rect(w, m - 1.85, m + 1.85, 17.5, 19.4, .05, S, **DU)
        return
    g.box(w, m - 1.86, m + 1.86, 17.66, 19.20, 0, .06, S, faces='flr', ash=0, age=.75)
    g.sweep(S, [(m - 1.90, 0), (m + 1.90, 0)], [(.06, 19.12), (.16, 19.20), (.20, 19.28), (.20, 19.36), (0, 19.45)], w=w, caps=True, **DU)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        a, b = sorted((m + q * .14, m + q * 1.74))
        n, h = 4, 1.30
        t = (b - a) / n
        P = lambda s, y: punkt(w, s, y, .075)
        for i in range(n):
            for u, v in ((i, i + 1), (i + 1, i)):            # Rautennetz in zwei Lagen
                for y in (17.74, 17.74 + h / 2):
                    g.tube(S, [P(a + t * u, y), P(a + t * v, y + h / 2)], .034, 4, **SAND)
            reif(g, w, a + t * (i + .5), 18.90, t * .36, .075, .028, S, 6, 0, 180, 4, **SAND)
        g.box(w, a - .05, a, 17.70, 19.12, .06, .12, S, faces='flr', **SAND)
        g.box(w, b, b + .05, 17.70, 19.12, .06, .12, S, faces='flr', **SAND)
    g.box(w, m - .10, m + .10, 17.60, 19.20, .06, .18, S, faces='flrb', **SAND)
    krabbe(g, w.xz(m, .16), 17.44, .17, S)
    g.grp = gr


def uhrfeld(g, w, m):
    """quadratisches Steinfeld mit Zifferblatt, Ring und Laubwerk in den Zwickeln"""
    if lmlib.FLACH:
        g.rect(w, m - 1.82, m + 1.82, 14.1, 17.5, .05, S, **DU)
        g.scheibe(w, m, 15.62, [(.92, .09), (0, .091)], 12, 'Zifferblatt', **ZK)
        bruestungsfeld(g, w, m)
        return
    g.box(w, m - 1.82, m + 1.82, 14.12, 17.46, 0, .05, S, faces='flr', ash=1.0, age=.72)
    for q in (-1, 1):                                        # Lisenen bis unter die Schallfenster
        a = sorted((m + q * 1.64, m + q * 1.82))
        g.box(w, a[0], a[1], 14.12, 17.46, .05, .13, S, faces='flrt', **DU)
    g.sweep(S, [(m - 1.90, 0), (m + 1.90, 0)], [(.05, 17.40), (.15, 17.48), (.20, 17.56), (.20, 17.62), (.05, 17.74)], w=w, caps=True, **DU)
    g.scheibe(w, m, 15.62, [(1.42, .05), (1.42, .10), (1.34, .13), (1.24, .13), (1.18, .07), (1.12, .07)], 32 if not lmlib.GROB else 16, S, ash=0, age=.80)
    v = Wand([w.xz(0, .05), w.xz(w.L, .05)])
    uhr(g, v, m, 15.62, .90, S, ziffern='roemisch', zeit=(10.2, 2.4), age=.75)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for x in (-1, 1):
            for y in (-1, 1):                                # Zwickel: drei Blätter um eine Knolle
                c = (m + x * 1.30, 15.72 + y * 1.28)
                krabbe(g, w.xz(c[0], .10), c[1], .13, S)
                for a in (45, 135, 225, 315):
                    t = math.radians(a)
                    if (math.cos(t) * x < 0) and (math.sin(t) * y < 0):
                        continue
                    g.tube(S, [punkt(w, c[0] + p * math.cos(t), c[1] + p * math.sin(t), d) for p, d in ((.06, .09), (.22, .15), (.32, .10))], [.05, .075, .03], 5, **SAND)
        g.grp = gr
    bruestungsfeld(g, w, m)


def brueste(g, w, s0, s1, y0=23.95, y1=24.86, d=.0, dick=.17, teil=.55):
    """durchbrochene Brüstung mit Fischblasen: Öffnungen mit Laibung, Vorder- und Rückseite, Deckplatte"""
    k = dict(ash=0, age=.36)
    if s1 - s0 < .3:
        return
    v = Wand([w.xz(s1, d - dick), w.xz(s0, d - dick)])
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1 - .1, d, S, **DU)
        if not lmlib.FLACH:
            g.rect(v, 0, v.L, y0, y1 - .1, 0, S, **DU)
    else:
        n = max(1, int(round((s1 - s0) / teil)))
        b = (s1 - s0) / n
        ops = [Vier(s0 + (i + .5) * b, min(b - .09, .50), y0 + .13, y0 + .69) for i in range(n)]
        g.panel(w, s0, s1, y0, y1 - .1, ops, d, S, **k)
        g.panel(v, 0, v.L, y0, y1 - .1, [Vier(s1 - o.c, o.w, o.y0, o.y1) for o in ops], 0, S, **k)
        for i, o in enumerate(ops):
            g.sweep(S, o.contour(w.ds), [(0, d), (0, d - dick)], w=w, plane='v', closed=True, **k)
            if i:                                            # Rautenstege zwischen den Vierpässen
                a = (o.a + ops[i - 1].b) / 2
                for q in (-1, 1):
                    g.tube(S, [punkt(w, a - .13, y0 + .41 + q * .27, d + .005), punkt(w, a, y0 + .41, d + .02), punkt(w, a + .13, y0 + .41 + q * .27, d + .005)], .022, 3, **k)
    g.sweep(S, [(s0, d), (s1, d)], [(0, y1 - .12), (.07, y1 - .08), (.07, y1 - .02), (-.04, y1), (-dick - .07, y1 - .02), (-dick - .07, y1 - .08), (-dick, y1 - .12)], w=w, caps=True, **DU)


def pavillon(g, qx, qz):
    """offener Eckpavillon mit Maßwerkbögen, kräftigem Kranzgesims und Schieferhelm; qx, qz = Vorzeichen der Turmecke"""
    e, h = 4.00, 1.07
    c = (TX + qx * e, TZ + qz * e)
    W = seiten(quadrat(c[0], c[1], h))                       # Süd, Ost, Nord, West
    aussen = {0: qz > 0, 1: qx > 0, 2: qz < 0, 3: qx < 0}
    k = dict(ash=0, age=.74)
    if lmlib.FLACH:
        for i, w in enumerate(W):
            g.rect(w, 0, w.L, 23.7, 27.0, 0, S, **k)
            if aussen[i]:
                g.rect(w, .35, w.L - .35, 24.95, 26.5, .03, 'TuerDunkel', **ZK)
    else:
        for i, w in enumerate(W):
            m = w.L / 2
            if not aussen[i]:                                # an den Turm anschließende Seiten geschlossen
                g.rect(w, 0, w.L, 23.9, 27.0, 0, S, ash=1.0, age=.7)
                v = Wand([w.xz(w.L - .16, -.16), w.xz(.16, -.16)])
                g.rect(v, 0, v.L, 23.9, 27.0, 0, B, ash=1.0, age=.6)
                continue
            o = Spitz(m, 1.34, 24.86, 25.98, .62, n=12)
            a = weiter(o, .10)
            g.panel(w, 0, w.L, 24.86, 27.0, [a], 0, S, **k)
            g.sweep(S, o.contour(w.ds), [(.10, 0), (.10, .04), (.05, .04), (0, -.03), (0, -.22)], w=w, plane='v', **SAND)
            v = Wand([w.xz(w.L - .1, -.22), w.xz(.1, -.22)])
            b = Spitz(v.L / 2, 1.34, 24.86, 25.98, .62, n=12)
            g.panel(v, 0, v.L, 24.86, 27.0, [b], 0, S, **k)
            brueste(g, w, -.02, w.L + .02, d=.02, dick=.20, teil=.53)
            n = 6 if not lmlib.GROB else 4
            P = lambda s, y: punkt(w, s, y, -.11)
            g.tube(S, [P(m, 24.86), P(m, 26.0)], .055, n, **SAND)
            if not lmlib.GROB:                               # Fächermaßwerk im Bogen
                for q in (-1, 1):
                    u = Spitz(m + q * .335, .67, 24.86, 25.96, .62, n=8)
                    s = u.ss()
                    g.tube(S, [P(x, y) for x, y in zip(s, u.hi(s))], .04, 4, **SAND)
                    g.tube(S, [P(m + q * .67 * math.cos(t) * .98, 25.98 + .66 * math.sin(t) * 1.02) for t in np.linspace(.25, 1.35, 5)], .03, 4, **SAND)
                    g.tube(S, [P(m, 26.0), P(m + q * .16, 26.30), P(m + q * .42, 26.36)], .03, 4, **SAND)
            for x in (.12, w.L - .12):                       # Säulchen an den Pfeilern
                g.lathe(S, w.xz(x, .04), [(.13, 24.88), (.13, 25.0), (.08, 25.08), (.08, 25.72), (.13, 25.84), (.15, 25.98), (.15, 26.04), (.06, 26.06), (.05, 26.9)], 6 if not lmlib.GROB else 4, **DU)
        for y, n in ((23.99, 1), (26.98, -1)):
            g.poly(S, [(x, y, z) for x, z in quadrat(c[0], c[1], h - .02)], n=(0, n, 0), **k)
    # Kranzgesims mit Laubfries, Zinkkante
    Q = quadrat(c[0], c[1], h)
    g.sweep(S, Q, [(0, 26.80), (.05, 26.86), (.07, 27.02), (.12, 27.06), (.12, 27.24), (.22, 27.34), (.28, 27.46), (.28, 27.62)], closed=True, **DU)
    g.sweep(ZI, Q, [(.28, 27.60), (.33, 27.62), (.33, 27.72), (.10, 27.80)], closed=True, **ZK)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for w in W:
            for i in range(7):
                krabbe(g, w.xz(.15 + (w.L - .3) * i / 6, .115), 27.15, .085, S)
        g.grp = gr
    ph = lambda a: lmlib.achteck(a, None, c)
    if lmlib.GROB > .2:
        dach_ring(g, D, [(quadrat(c[0], c[1], 1.36), 27.74), (quadrat(c[0], c[1], .10), 34.5)], **DK)
    else:
        dach_ring(g, D, [(lmlib.achteck(1.37, 1.30, c), 27.74), (lmlib.achteck(1.16, .95, c), 28.02), (ph(.98), 28.75), (ph(.56), 31.58), (ph(.13), 34.52)], **DK)
    fernprofil(g, ZI, c, [(.15, 34.45), (.17, 34.55), (.10, 34.75), (.065, 35.75)], 6, **ZK)
    kugel(g, c, 35.92, .17, 'Gold', 8)
    lilie(g, c, 36.05, 36.95, .22, EI, .018)
    speier(g, c, math.degrees(math.atan2(qz, qx)), 27.42, 1.55, 1.42, S)


def turm(g):
    Q = quadrat(TX, TZ, RT)
    for w, u in zip(seiten(Q), (1, 0, 0, 2)):
        turmseite(g, w, u)
    m = TZ + .20
    g.sweep(S, [(TX - RT, m + 1.48), (TX - RT, TZ + RT), (TX + RT, TZ + RT), (TX + RT, TZ - RT), (TX - RT, TZ - RT), (TX - RT, m - 1.48)], [(.16, UK), (.16, 1.34), (.12, 1.44), (0, 1.60)], caps=True, ash=1.0, age=.72)
    g.rect(Wand([(TX - RT, m - 1.48), (TX - RT, m + 1.48)]), 0, .06, UK, 1.60, .0, S, **DU)
    gurt(g, Q, 5.99, .10, .24, closed=True)
    gurt(g, Q, 14.14, .10, .24, closed=True)
    # Blütenfries und Galeriegesims
    k = dict(ash=0, age=.66)
    g.sweep(S, Q, [(0, 23.08), (.05, 23.12), (.05, 23.62), (.10, 23.66), (.30, 23.78), (.34, 23.86), (.34, 23.93), (.0, 23.96)], closed=True, **DU)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for w in seiten(quadrat(TX, TZ, RT + .05)):
            n = 21
            b = w.L / n
            for i in range(n):
                s = (i + .5) * b
                q = 1 if i % 2 else -1
                g.tube(S, [punkt(w, s - b * .44, 23.38 - q * .16, .02), punkt(w, s - b * .18, 23.38 + q * .10, .045), punkt(w, s + b * .18, 23.38 + q * .10, .045), punkt(w, s + b * .44, 23.38 - q * .16, .02)], .042, 4, **SAND)
                krabbe(g, w.xz(s, .03), 23.36 - q * .07, .07, S)
        g.grp = gr
    g.poly(S, [(x, 23.955, z) for x, z in Q], n=(0, 1, 0), **DU)
    # zurückgesetztes Obergeschoss zwischen den Pavillons
    R, hb = RT - .33, 2.93
    for i, w in enumerate(seiten(quadrat(TX, TZ, R))):
        a, b = w.L / 2 - hb, w.L / 2 + hb
        c = w.L / 2
        L = [Op(c + q * .30, .40, 25.06, 25.90, 'arch', n=8) for q in (-1, 1)]
        f = Op(c, 1.30, 24.96, 26.36)
        if lmlib.FLACH:
            g.rect(w, a, b, 23.95, 27.1, 0, B, **W1)
            g.rect(w, c - .55, c + .55, 25.0, 26.2, .04, 'TuerDunkel', **ZK)
        else:
            g.panel(w, a, b, 23.95, 27.1, [f], 0, B, **W1)
            findlinge(g, w, 5, a + .2, b - .2, 24.9, 26.4, [(c - 1.1, c + 1.1, 23, 28)], 31 + i)
            g.panel(w, f.a, f.b, f.y0, f.y1, L, -.10, S, **SAND)
            g.sweep(S, f.contour(w.ds), [(.24, 0), (.24, .05), (.16, .07), (.06, .02), (0, -.02), (0, -.10)], w=w, plane='v', **DU)
            g.box(w, f.a - .24, f.b + .24, 26.36, 26.56, 0, .14, S, faces='flrtb', **DU)
            g.box(w, f.a - .1, f.b + .1, 24.86, 24.96, -.10, .10, S, faces='flrt', **DU)
            for o in L:
                g.fenster(w, o, dep=.28, d=-.10, mat=S, glas='TuerDunkel', holz=None, **SAND)
        v = Wand([w.xz(0, RT + .20 - R), w.xz(w.L, RT + .20 - R)])
        brueste(g, v, a - .02, b + .02, teil=.55)
        # Kugelfries und Traufe
        g.sweep(S, [(a, 0), (b, 0)], [(0, 26.62), (.06, 26.66), (.06, 26.92), (.16, 27.0), (.26, 27.12), (.26, 27.26), (.18, 27.30)], w=w, **DU)
        rinne(g, [(a, 0), (b, 0)], 27.42, .28, w=w)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            n = 15
            for j in range(n):
                g.scheibe(w, a + (b - a) * (j + .5) / n, 26.79, [(.085, .06), (.06, .12), (0, .14)], 6, S, **SAND)
            g.grp = gr
    for qx in (-1, 1):
        for qz in (-1, 1):
            pavillon(g, qx, qz)
    # Schieferschürze vom Quadrat zum Achteck
    c = (TX, TZ)
    a = lambda r: lmlib.achteck(r, None, c)
    dach_ring(g, D, [(lmlib.achteck(4.74, 3.05, c), 27.34), (lmlib.achteck(4.36, 2.70, c), 28.05), (a(2.98), 33.95)], **DK)
    laternenhelm(g, c, a)


def laternenhelm(g, c, a):
    """offene achteckige Laterne mit Zwillingsbögen, acht Giebel mit Goldknäufen, Schieferhelm, Kreuz und Wetterhahn"""
    ho = dict(age=0, ash=0)
    g.sweep(ZI, a(2.98), [(0, 33.86), (.10, 33.90), (.10, 34.06), (.16, 34.10), (.16, 34.20), (.02, 34.32), (-.30, 34.33)], closed=True, **ZK)
    g.poly(D, [(x, 34.32, z) for x, z in a(2.80)], n=(0, 1, 0), **DU)
    A = 2.88
    for i, w in enumerate(seiten(a(A))):
        m = w.L / 2
        L = [Klee(m + q * .555, .90, 34.32, 36.30) for q in (-1, 1)]
        if lmlib.FLACH:
            g.rect(w, 0, w.L, 34.3, 37.12, 0, ZI, **ho)
            g.rect(w, .2, w.L - .2, 34.45, 36.6, .03, 'TuerDunkel', **ZK)
        else:
            v = Wand([w.xz(w.L - .08, -.20), w.xz(.08, -.20)])
            g.panel(w, 0, w.L, 34.32, 37.12, L, 0, ZI, **ho)
            g.panel(v, 0, v.L, 34.32, 37.12, [Klee(w.L - .08 - o.c, o.w, o.y0, o.y1) for o in L], 0, ZI, **ho)
            for o in L:
                g.sweep(ZI, o.contour(w.ds), [(0, 0), (0, -.20)], w=w, plane='v', **ho)
                for y in (34.72, 35.10):
                    g.tube(ZI, [punkt(w, o.a, y, -.1), punkt(w, o.b, y, -.1)], .022, 4, **ho)
        g.sweep(ZI, [(0, 0), (w.L, 0)], [(0, 37.00), (.09, 37.04), (.09, 37.12), (0, 37.16)], w=w, **ho)
        # Giebel mit heller Kante, Schlitz und Knauf
        G = [(m - 1.17, 37.12), (m, 39.95), (m + 1.17, 37.12)]
        flaeche(g, w, G, 0, D, **DK)
        t = 2.18                                             # Halbmesser des Helms in Firsthöhe
        for q in (0, 1):
            g.dach(D, [punkt(w, *G[q], .06), punkt(w, *G[q + 1], .06), punkt(w, G[q + 1][0], G[q + 1][1], t - A - .15), punkt(w, *G[q], -.45)], **DK)
        if not lmlib.FLACH:
            g.sweep(ZI, G, [(.02, 0), (.06, .02), (.06, .10), (-.06, .10), (-.08, .0)], w=w, plane='v', caps=True, **ho)
        if not lmlib.GROB:
            g.rect(w, m - .10, m + .10, 38.02, 38.42, .012, 'TuerDunkel', **ZK)
            g.scheibe(w, m, 38.42, [(.10, .012), (0, .013)], 8, 'TuerDunkel', **ZK)
        p = w.xz(m, .03)
        g.lathe(ZI, p, [(.075, 39.80), (.03, 40.2), (.025, 41.28)], 5, **ho)
        kugel(g, p, 41.43, .17, 'Gold', 8)
        if not lmlib.GROB:
            g.lathe(EI, p, [(.014, 41.55), (.004, 42.15)], 4, **ZK)
        n = np.array(w.xz(0, 0)) - c
        speier(g, c, math.degrees(math.atan2(n[1], n[0])), 37.06, .82, 3.08, EI)
    if not lmlib.FLACH:
        g.poly(D, [(x, 36.99, z) for x, z in a(2.75)], n=(0, -1, 0), **DU)
    r = lambda y: .215 + .133 * (54.7 - y)
    Y = [37.0, 41.5, 46.0, 50.4, 54.7] if not lmlib.GROB else [37.0, 54.7]
    dach_ring(g, D, [(a(r(y)), y) for y in Y], **DK)
    fernprofil(g, ZI, c, [(.24, 54.62), (.27, 54.74), (.20, 54.84), (.10, 56.66)], 8, **ZK)
    kugel(g, c, 57.05, .47, 'Gold', 14)
    g.lathe(EI, c, [(.05, 57.48), (.035, 60.5), (.012, 62.38)] if not lmlib.FLACH else [(.10, 57.4), (.09, 61.0), (.06, 62.38)], 6 if not lmlib.FLACH else 4, **ZK)
    # Radkreuz quer zur Schiffsachse, Wetterhahn
    w = Wand([(c[0], c[1] - 3), (c[0], c[1] + 3)])
    if lmlib.GROB:
        g.rect(w, 2.1, 3.9, 59.5, 59.68, .0, EI, **ZK)
        g.rect(Wand([(c[0], c[1] + 3), (c[0], c[1] - 3)]), 2.1, 3.9, 59.5, 59.68, .0, EI, **ZK)
        return
    reif(g, w, 3, 59.59, .52, 0, .028, EI, 18, seg=5, **ZK)
    g.tube(EI, [punkt(w, 2.08, 59.59, 0), punkt(w, 3.92, 59.59, 0)], .035, 5, **ZK)
    for s in (2.28, 3.72):
        g.tube(EI, [punkt(w, s, 59.42, 0), punkt(w, s, 59.76, 0)], .025, 4, **ZK)
    for q in (-1, 1):
        g.tube(EI, [punkt(w, 3, 57.95, 0), punkt(w, 3 + q * .2, 58.10, 0), punkt(w, 3 + q * .38, 58.11, 0)], .02, 4, **ZK)
    H = [(-.42, .10), (-.30, .34), (-.16, .10), (.10, .04), (.22, .22), (.36, .20), (.24, .02), (.10, -.18), (-.08, -.20), (-.22, -.06)]
    v = Wand([(c[0] - 3, c[1]), (c[0] + 3, c[1])])
    g.sweep('Gold', [(3 + x, 61.53 + y) for x, y in H], [(0, -.025), (0, .025)], w=v, plane='v', closed=True, **ZK)
    for d, u in ((.025, 1), (-.025, -1)):
        g.poly('Gold', [punkt(v, 3 + x, 61.53 + y, d) for x, y in H], n=(0, 0, u), **ZK)


# ---------------------------------------------------------------- Schiff
def schiff(g):
    # Nordwand in Jochen, von Ost nach West
    w = Wand([(QX0, ZN), (XW, ZN)])
    s = lambda x: QX0 - x
    ops = []
    for x in FN:
        ops.append(masswerkfenster(g, w, s(x), 4.19, 6.26))
    for x in FN[1:]:
        ops.append(zwillingsfenster(g, w, s(x) + .12))
    g.panel(w, 0, w.L, 1.74, 8.02, ops, 0, B, **W1)
    findlinge(g, w, 44, 2.6, w.L - .8, 1.9, 7.9, [(s(x) - .95, s(x) + 1.1, 0, 7.4) for x in FN] + [(s(x) - .5, s(x) + .5, 0, 9) for x in PN], 5)
    for x in PN:
        pfeiler(g, w, s(x))
    K = [QX0 - .02] + [x + q * .42 for x in PN for q in (1, -1)] + [XW + .16]
    muster = ((), (1, 4), (1, 3, 5), (0, 2, 4, 6))
    galeriegrund(g, w, [s(x) for x in K])
    for (a, b), t in zip(zip(K[::2], K[1::2]), muster):
        kleegalerie(g, w, s(a), s(b), lambda i, n, t=t: i in t)
    quader(g, w, w.L, 1.8, 7.9, -1, .45, (.85, .48), k=dict(ash=0, age=.80))
    # Westwandstücke neben dem Turm, Südwand
    for z0, z1 in ((ZN, TZ - RT), (TZ + RT, ZS)):
        v = Wand([(XW, z0), (XW, z1)])
        g.rect(v, 0, v.L, 1.74 if z0 == ZN else 1.44, 8.02, 0, B, **W1)
        e = (.10, v.L) if z0 == ZN else (0, v.L - .10)
        galeriegrund(g, v, e)
        kleegalerie(g, v, *e, lambda i, n: False, enden=False)
        gurt(g, [(0, 0), (v.L, 0)], 8.13, .11, .20, w=v)
        quader(g, v, 0 if z0 == ZN else v.L, 1.8, 7.9, 1 if z0 == ZN else -1, .45, (.85, .48), 1, dict(ash=0, age=.80))
    w = Wand([(XW, ZS), (XO, ZS)])
    s = lambda x: x - XW
    ops = []
    for x in FS:
        ops.append(masswerkfenster(g, w, s(x), 3.92, 6.44, sued=True))
    for x in FS[:3]:
        ops.append(zwillingsfenster(g, w, s(x) - .02, 1.52, 3.36))
    g.panel(w, 0, w.L, 1.44, 8.02, ops, 0, B, **W1)
    findlinge(g, w, 40, .8, w.L - .6, 1.7, 7.9, [(s(x) - 1.2, s(x) + 1.2, 0, 7.9) for x in FS] + [(s(x) - .5, s(x) + .5, 0, 9) for x in PS], 6)
    for x in PS:
        pfeiler(g, w, s(x))
    K = (XW + .16, PS[0] - .42, PS[0] + .42, KX0 - .1, ST[0] + ST[2] + .02, PS[1] - .42, PS[1] + .42, XO - .12)
    galeriegrund(g, w, [s(x) for x in K])
    for (a, b), t in zip(zip(K[::2], K[1::2]), ((0, 2, 4, 6), (1, 3, 5), (0, 2), (1, 3, 5, 7))):
        kleegalerie(g, w, s(a), s(b), lambda i, n, t=t: i in t)
    quader(g, w, 0, 1.6, 7.9, 1, .45, (.85, .48), k=dict(ash=0, age=.80))
    quader(g, w, w.L, 1.6, 7.9, -1, .45, (.85, .48), k=dict(ash=0, age=.80))
    # Ostwand über Chor und Querhaus
    v = Wand([(XO, ZS), (XO, ZN)])
    g.rect(v, 0, v.L, UK, 9.41, 0, B, **W1)
    # Umläufe: Sockel, Gurt, Traufgesims, Rinne
    N = [(QX0, ZN), (XW, ZN), (XW, TZ - RT)]
    Z = [(XW, TZ + RT), (XW, ZS), (XO, ZS)]
    for p, y in ((N, 1.76), (Z, 1.46)):
        g.sweep(S, p, [(.13, UK), (.13, y - .20), (.10, y - .12), (0, y)], ash=1.0, age=.74)
        gurt(g, p, 8.13, .11, .20)
    O = [(XO, ZS), (XO, ZN), (QX1 - .5, ZN)]
    for p in (N, Z + O[1:]):
        g.sweep(S, p, [(0, 9.40), (.05, 9.42), (.07, 9.50), (.17, 9.60), (.29, 9.66), (.29, 9.80), (0, 9.81)], caps=True, ash=0, age=.80)
        rinne(g, p, TR, .34)
    for w_, x in ((Wand([(QX0, ZN), (XW, ZN)]), QX0 + 4.72), (Wand([(XW, ZS), (XO, ZS)]), 5.17 - XW)):
        rohr(g, w_, x, 1.0, 9.6, .20)
    rohr(g, Wand([(XW, ZN), (XW, TZ - RT)]), .9, 1.0, 9.6, .20)
    if not lmlib.GROB:                                       # zwei Grabsteine lehnen an der Nordwand
        w = Wand([(QX0, ZN), (XW, ZN)])
        for x, h, b in ((-14.6, 1.7, .86), (-3.95, 1.95, .62)):
            d = .35 if x < -9 else 1.75
            block(g, w, QX0 - x - b / 2, QX0 - x + b / 2, UK, 1.1 + h, d, d + .24, S, ash=0, age=.35)
            block(g, w, QX0 - x - b / 2 - .08, QX0 - x + b / 2 + .08, 1.1 + h, 1.24 + h, d - .05, d + .30, S, ash=0, age=.85)


def rohr(g, w, s, y0, y1, d=.12):
    if not lmlib.GROB:
        g.tube(ZI, [punkt(w, s, y1, d + .08), punkt(w, s, y1 - .35, d), punkt(w, s, y0, d)], .055, 6, **ZK)


def schiffdach(g):
    u = .41
    A = [(XW - u, ZS + u), (XO + u, ZS + u), (XO + u, ZN - u), (XW - u, ZN - u)]
    K = [(XW - u + .20, ZS + u - .60), (XO + u - .16, ZS + u - .60), (XO + u - .16, ZN - u + .60), (XW - u + .20, ZN - u + .60)]
    F = [(XF0, FZ), (XF1, FZ), (XF1, FZ), (XF0, FZ)]
    dach_ring(g, D, [(A, TR), (K, TR + .62), (F, FI)], **DK)
    if not lmlib.FLACH:
        g.tube(D, [(XF0, FI + .01, FZ), (XF1, FI + .01, FZ)], .07, 4, **DU)
        for P, Q in zip(K, F):                               # Gratziegel
            g.tube(D, [(P[0], TR + .64, P[1]), (Q[0], FI, Q[1])], .05, 4, **DU)
        for x, z in ((-12.0, -1), (-6.4, -1), (-.7, -1), (4.6, -1), (-12.4, 1), (6.4, 1)):
            luke(g, x, z)
    spitze(g, (XF1, FZ), FI, 20.10, 21.2, .11)


def luke(g, x, q):
    """liegendes Dachfenster aus Zink"""
    y = lambda t: TR + .62 + (FI - TR - .62) * (t - .16) / (abs((ZS if q > 0 else ZN) - FZ) - .16)
    z0 = (ZS if q > 0 else ZN)
    P = lambda dx, t, h: (x + dx, y(t) + h, z0 - q * t)
    for h, b, m in ((.10, .30, ZI), (.105, .22, GL)):
        c = .06 if m == GL else 0
        g.dach(m, [P(-b, 1.55 + c, h), P(b, 1.55 + c, h), P(b, 2.05 - c, h), P(-b, 2.05 - c, h)], **ZK)
    R = [P(-.30, 1.55, .10), P(.30, 1.55, .10), P(.30, 2.05, .10), P(-.30, 2.05, .10)]
    M = np.mean(R, 0)
    for i in range(4):
        a, b = R[i], R[(i + 1) % 4]
        fuge(g, ZI, [a, b, (b[0], b[1] - .14, b[2]), (a[0], a[1] - .14, a[2])], np.mean([a, b], 0) - M, **ZK)


def spitze(g, c, y0, yk, y1, r=.12, kreuz=True):
    """Zinkhals, Goldknauf und kleines Eisenkreuz auf First oder Türmchen"""
    fernprofil(g, ZI, c, [(r * 1.5, y0 - .12), (r * 1.6, y0 + .06), (r * .8, y0 + .22), (r * .45, yk - r * 1.1)], 6, **ZK)
    kugel(g, c, yk, r * 1.35, 'Gold', 8)
    if kreuz:
        lilie(g, c, yk + r, y1, .17, EI, .016)


# ---------------------------------------------------------------- Querhaus und nördlicher Treppenturm
def querhaus(g):
    w = Wand([(QX1, QZ), (QX0, QZ)])                         # Nordgiebel
    L = w.L
    m = L / 2
    G = [(0, 8.42), (m, 14.70), (L, 8.42)]
    ops = []
    for q in (-1, 1):
        o = Spitz(m + q * 1.38, .92, 3.78, 6.55, .85, n=14)
        a = gewaende(g, w, o, [(.20, 0), (.20, .02), (.15, .02), (.02, -.26), (0, -.26), (0, -.40)], S, dict(ash=1.0, age=.62), bank=.10)
        if lmlib.FLACH:
            s = o.ss(w.ds)
            g.between(w, s, o.lo(s), o.hi(s), .06, GL, **ZK)
        else:
            scheibe_glas(g, w, o, -.38, GL, 8, (o.c,))
        ops.append(a)
        r = Op(m + q * 1.38, .74, 1.55, 2.90)
        if lmlib.FLACH:
            r.flach = True
            g.rect(w, r.a, r.b, r.y0, r.y1, .05, GL, **ZK)
        else:
            g.fenster(w, r, dep=.30, mat=S, glas=GL, holz=EI if not lmlib.GROB else None, cols=2, rows=4, rahmen=.03, bar=.02, frame=[(.16, 0), (.16, .02), (.03, .02)], **SAND)
        ops.append(r)
    for q, y in ((-1, 11.35), (0, 12.10), (1, 11.35)):       # gestaffelte Schlitze im Giebeldreieck
        o = Op(m + q * 1.32, .30, 10.10, y, 'arch', n=6)
        if lmlib.FLACH:
            o.flach = True
            g.rect(w, o.a, o.b, o.y0, o.top, .05, 'TuerDunkel', **ZK)
        else:
            g.fenster(w, o, dep=.26, mat=S, glas='TuerDunkel', holz=None, frame=[(.15, 0), (.15, .02), (.02, .02)], **SAND)
        ops.append(o)
    giebelwand(g, w, G, 1.74, ops, 0, B, **W1)
    findlinge(g, w, 26, .9, L - .9, 1.9, 8.0, [(m - 2.2, m + 2.2, 0, 7.6)], 7)
    gurt(g, [(0, 0), (L, 0)], 8.22, .10, .22, w=w)
    gurt(g, [(1.05, 0), (L - 1.05, 0)], 9.92, .11, .20, w=w)
    giebelkante(g, w, [(-.12, 8.30), (m, 14.76), (L + .12, 8.30)], .34, .13, .42, S, **DU)
    for q, a in ((1, 0), (-1, L)):
        quader(g, w, a, 1.8, 8.0, q, .45, (.86, .50), k=dict(ash=0, age=.82))
        e = sorted((a - q * .16, a + q * .46))               # Kragstein am Giebelfuß
        g.box(w, e[0], e[1], 7.98, 8.72, -.42, .14, S, faces='flrtb', **DU)
    # Schornstein auf dem Giebel
    C = quadrat(QM, -10.22, .72, .54)
    for v in seiten(C):
        g.rect(v, 0, v.L, 13.2, 15.42, 0, S, ash=1.0, age=.90)
    g.sweep(S, C, [(0, 15.32), (.05, 15.36), (.05, 15.48), (-.16, 15.64)], closed=True, **DU)
    g.poly(EI, [(x, 15.62, z) for x, z in quadrat(QM, -10.22, .60, .42)], n=(0, 1, 0), **ZK)
    # Ost- und Westwand
    o = Wand([(QX1, ZN), (QX1, QZ)])
    s = 1.42
    tuer = Op(s, 1.10, 0.0, 1.62, 'arch', n=12)
    if lmlib.FLACH:
        tuer.flach = True
        g.rect(o, tuer.a - .3, tuer.b + .3, -.2, 2.3, .03, S, **SAND)
        g.rect(o, tuer.a, tuer.b, -.2, 2.0, .06, 'TuerDunkel', **ZK)
    else:
        a = weiter(tuer, .34)
        g.sweep(S, tuer.contour(o.ds), [(.34, 0), (.34, .06), (.24, .06), (.20, -.06), (.13, -.06), (.08, .0), (.05, -.10), (0, -.12), (0, -.34)], w=o, plane='v', **SAND)
        q = tuer.ss(o.ds)
        g.between(o, q, tuer.lo(q), tuer.hi(q), -.32, 'TuerBraun', age=.6, ash=0)
        tuer = a
    g.panel(o, 0, o.L, 0, QT - .05, [tuer], 0, B, **W1)
    g.rect(o, 0, o.L, UK, 0, 0, B, **W1)
    g.box(o, s - .9, s + .9, UK, 0.0, -.34, .55, 'StufenSand', faces='flrt', ash=0, age=.6)
    gurt(g, [(.0, 0), (o.L, 0)], 3.60, .10, .20, w=o)
    v = Wand([(QX1, -5.43), (QX1, QZ)])                      # Strebepfeiler neben dem Chor
    p = -5.43 + 6.89
    prisma(g, v, p, .49, 1.60, UK, .49, 1.60, 2.95, S, ash=1.0, age=.66)
    prisma(g, v, p, .53, 1.64, 2.95, .40, .95, 3.70, S, **DU)
    prisma(g, v, p, .40, .95, 3.70, .40, .95, 6.10, S, ash=1.0, age=.52)
    prisma(g, v, p, .44, 1.0, 6.10, .40, .02, 7.0, S, **DU)
    quader(g, o, o.L, .1, 8.0, -1, .45, (.80, .46), 1, dict(ash=0, age=.62))
    x = Wand([(QX0, QZ), (QX0, ZN)])
    g.rect(x, 0, x.L, UK, QT - .05, 0, B, **W1)
    quader(g, x, 0, 1.8, 8.0, 1, .45, (.62, .40), 1, dict(ash=0, age=.82))
    for a in ([(QX1, ZN), (QX1, ZN - s + .90)], [(QX1, ZN - s - .90), (QX1, QZ), (QX0, QZ), (QX0, -9.75)]):
        g.sweep(S, a, [(.12, UK), (.12, 1.56), (.09, 1.64), (0, 1.76)], caps=True, ash=1.0, age=.74)
    gurt(g, [(QX1, QZ), (QX0, QZ), (QX0, -9.7)], 3.62, .10, .20)
    for a in ([(QX1, -5.3), (QX1, QZ + .2)], [(QX0, QZ + .2), (QX0, ZN)]):
        g.sweep(S, a, [(0, QT - .36), (.06, QT - .30), (.16, QT - .20), (.16, QT - .12), (0, QT - .11)], ash=0, age=.80)
        rinne(g, a, QT, .20)
    rohr(g, o, o.L - .55, .1, QT - .2, .10)
    rohr(g, x, .55, 1.0, QT - .2, .10)
    # Satteldach bis in das Schiffsdach
    for q, x0 in ((-1, QX0 - .30), (1, QX1 + .30)):
        g.dach(D, [(x0, QT, QZ + .10), (QM, QF, QZ + .10), (QM, QF, -3.4), (x0, QT, -3.4)], **DK)
    if not lmlib.FLACH:
        g.tube(D, [(QM, QF + .01, QZ + .4), (QM, QF + .01, -3.9)], .06, 4, **DU)


def nordturm(g):
    x, z, r = NT
    n = 14 if not lmlib.GROB else 6
    w = Wand(bogen(x, z, r, 305.4, 105.0, n), glatt=True, ds=.42 if not lmlib.GROB else .9)
    s = lambda a: math.radians(305.4 - a) * r
    k = dict(ash=1.0, age=.18)
    ops = []
    for a, y0, y1, kopf_ in ((186, 3.95, 5.42, 1), (218, 1.85, 2.98, 1), (252, 4.2, 4.95, 0)):
        o = Op(s(a), .40, y0, y1 - .20, 'arch', n=6)
        rahm = Op(s(a), .78, y0 - .16, y1 + .20)
        if lmlib.GROB:
            if not lmlib.FLACH:
                g.rect(w, o.a, o.b, y0, y1, .012, 'TuerDunkel', **ZK)
            continue
        g.panel(w, rahm.a, rahm.b, rahm.y0, rahm.y1, [o], .0, S, ash=0, age=.62)
        g.fenster(w, o, dep=.24, mat=S, glas=GL, holz=EI, cols=1, rows=5, rahmen=.02, bar=.016, frame=[(.07, 0), (.03, -.06)], ash=0, age=.62)
        ops.append(rahm)
    g.panel(w, 0, w.L, 1.70, 6.45, ops, 0, B, **k)
    P = [w.xz(q, 0) for q in np.linspace(0, w.L, n + 1)]
    g.sweep(S, P, [(.12, UK), (.12, 1.52), (0, 1.72)], ash=1.0, age=.74)
    gurt(g, P, 3.62, .10, .20)
    g.sweep(S, P, [(0, 6.36), (.05, 6.42), (.10, 6.52), (.10, 6.60), (0, 6.61)], ash=0, age=.80)
    rinne(g, P, 6.72, .13)
    a = [w.xz(q, .20) for q in np.linspace(0, w.L, n + 1)]
    sp = (QX0 + .02, 8.05, -7.70)
    for p, q in zip(a[:-1], a[1:]):
        g.dach(D, [(p[0], 6.72, p[1]), (q[0], 6.72, q[1]), sp], **DK)


# ---------------------------------------------------------------- Südseite: Kapelle, Treppenturm, Anbau
def suedturm(g):
    x, z, r = ST
    a0, a1 = 152.5, 8.0
    n = 12 if not lmlib.GROB else 5
    w = Wand(bogen(x, z, r, a0, a1, n), glatt=True, ds=.42 if not lmlib.GROB else .9)
    s = lambda a: math.radians(a0 - a) * r
    ops, oben = [], []
    for a, y0, y1, L in ((88, 5.52, 6.30, ops), (118, 2.9, 3.7, ops), (56, 3.3, 4.1, ops), (132, 8.62, 9.12, oben), (88, 8.62, 9.12, oben), (44, 8.62, 9.12, oben)):
        if lmlib.GROB:
            if not lmlib.FLACH:
                g.rect(w, s(a) - .13, s(a) + .13, y0, y1, .012, 'TuerDunkel', **ZK)
            continue
        ra = Op(s(a), .62, y0 - .10, y1 + .30)
        o = Klee(s(a), .30, y0, y1)
        g.panel(w, ra.a, ra.b, ra.y0, ra.y1, [o], 0, S, **HELL)
        g.sweep(S, o.contour(w.ds), [(.05, 0), (.05, .03), (0, .0), (0, -.20)], w=w, plane='v', **SAND)
        q = o.ss(w.ds)
        g.between(w, q, o.lo(q), o.hi(q), -.18, GL, **ZK)
        g.box(w, o.a, o.b, y0 - .01, y0, -.20, 0, S, faces='t', **DU)
        L.append(ra)
    g.panel(w, 0, w.L, 1.2, 8.40, ops, 0, B, **W1)
    g.panel(w, 0, w.L, 8.40, 9.80, oben, 0, B, **W1)
    P = [w.xz(q, 0) for q in np.linspace(0, w.L, n + 1)]
    g.sweep(S, P, [(.12, UK), (.12, 1.0), (0, 1.22)], ash=1.0, age=.74)
    gurt(g, P, 8.50, .10, .20)
    g.sweep(S, P, [(0, 9.62), (.05, 9.68), (.12, 9.80), (.12, 9.90), (0, 9.91)], ash=0, age=.75)
    rinne(g, P, 10.02, .14)
    a = [w.xz(q, .22) for q in np.linspace(0, w.L, n + 1)]
    sp = (x, 12.9, 3.5)
    a = [(a[0][0], 4.6)] + a + [(a[-1][0], 4.6)]
    for p, q in zip(a[:-1], a[1:]):
        g.dach(D, [(p[0], 10.02, p[1]), (q[0], 10.02, q[1]), sp], **DK)


def kapelle(g):
    y0 = -.9
    R = [(KX0, ZS), (KX0, KZ), (KX1, KZ), (KX1, ZS)]
    hell = dict(ash=0, age=.35)
    for i, (a, b) in enumerate(zip(R[:-1], R[1:])):
        w = Wand([a, b])
        ops = []
        if i == 1:
            m = KM - .10 - KX0
            # Rundbogennische mit Kielbogenfenster
            n = Op(m, 1.10, 4.84, 6.68, 'arch', n=12)
            f = Op(m, .72, 4.86, 6.36, 'kiel', rise=.40, n=10)
            if lmlib.FLACH:
                n.flach = True
                g.rect(w, f.a, f.b, f.y0, 6.6, .05, GL, **ZK)
            else:
                g.sweep(B, n.contour(w.ds), [(0, 0), (0, -.28)], w=w, plane='v', ash=1.0, age=.62)
                q = n.ss(w.ds)
                P = [(float(u), float(v)) for u, v in zip(q, n.hi(q))]
                giebelwand(g, w, P, n.y0, [f], -.28, S, **HELL)
                g.fenster(w, f, dep=.20, d=-.28, mat=S, glas=GL, holz=EI if not lmlib.GROB else None, cols=2, rows=6, rahmen=.02, bar=.016, frame=[(.09, 0), (.09, .03), (.03, .03)], **HELL)
                g.box(w, n.a, n.b, n.y0 - .01, n.y0, -.30, 0, S, faces='t', **SAND)
            ops.append(n)
            # dreiteiliges Bildfeld, nur in Umriss und Farbe
            c = m - .22
            g.box(w, c - 1.24, c + 1.24, 3.14, 4.62, 0, .10, S, faces='flrtb', ash=0, age=.70)
            if not lmlib.FLACH:
                g.sweep(S, [(c - 1.24, .10), (c + 1.24, .10)], [(0, 4.44), (.10, 4.50), (.10, 4.60), (0, 4.66), (-.08, 4.67)], w=w, caps=True, **DU)
                g.sweep(S, [(c - 1.24, .10), (c + 1.24, .10)], [(-.08, 3.06), (.05, 3.10), (.08, 3.18), (0, 3.26)], w=w, caps=True, **DU)
                for q, h in ((-.80, .27), (0, .30), (.80, .27)):
                    g.rect(w, c + q - h, c + q + h, 3.34, 4.36, .108, S, ash=0, age=.10)
                    if lmlib.GROB:
                        continue
                    gr, g.grp = g.grp, 'nah'
                    k = dict(ash=0, age=.34)
                    Z_ = lambda x, y, d=.125: punkt(w, c + q + x, y, d)
                    if q:                                    # Ranke: zwei gegenläufige Wellen mit Blättern
                        for e in (-1, 1):
                            g.tube(S, [Z_(e * .13 * math.sin(u * 2 * math.pi * 1.5), 3.38 + .94 * u) for u in np.linspace(0, 1, 13)], .024, 5, **k)
                        for y, x in ((3.54, .18), (3.54, -.18), (3.85, .19), (3.85, -.19), (4.16, .18), (4.16, -.18), (3.69, 0), (4.01, 0), (4.30, 0)):
                            krabbe(g, w.xz(c + q + x, .125), y, .055, S)
                    else:                                    # Mittelfeld: Schild mit Laubkranz
                        s_ = Op(c, .30, 3.62, 3.92, 'arch', n=8)
                        U = [(x, 7.62 - y - .05) for x, y in s_.contour(w.ds)]
                        g.sweep(S, U[::-1], [(.03, .108), (.02, .16), (0, .165), (-.02, .14)], w=w, plane='v', closed=True, **k)
                        for u in range(10):
                            v_ = 2 * math.pi * u / 10
                            krabbe(g, w.xz(c + .22 * math.cos(v_), .125), 3.85 + .40 * math.sin(v_), .06, S)
                    g.grp = gr
            # Rundbogenportal
            c = m - .10
            t = Op(c, 1.22, -.55, 1.26, 'arch', n=14)
            if lmlib.FLACH:
                t.flach = True
                g.rect(w, t.a, t.b, -.55, 1.7, .05, 'TuerDunkel', **ZK)
                ops.append(t)
            else:
                g.sweep(S, t.contour(w.ds), [(.36, 0), (.36, .05), (.28, .07), (.22, .02), (.18, -.08), (.11, -.08), (.08, -.02), (.03, -.10), (0, -.12), (0, -.36)], w=w, plane='v', **hell)
                q = t.ss(w.ds)
                g.between(w, q, t.lo(q), t.hi(q), -.34, 'TuerBraun', age=.8, ash=0)
                if not lmlib.GROB:
                    for y in (.15, 1.20):                    # Türbänder
                        g.tube(EI, [punkt(w, c - .55, y, -.32), punkt(w, c + .55, y, -.32)], .022, 4, **ZK)
                        for e in (-1, 1):
                            g.tube(EI, [punkt(w, c + e * .12, y, -.32), punkt(w, c + e * .28, y + .20, -.32), punkt(w, c + e * .45, y + .14, -.32)], .016, 4, **ZK)
                    g.lathe(EI, w.xz(c, .16), [(0, 2.42), (.07, 2.46), (.09, 2.66), (.03, 2.78), (0, 2.80)], 6, **ZK)
                ops.append(weiter(t, .36))
            g.box(w, c - 1.1, c + 1.1, UK, -.55, -.36, .45, 'StufenSand', faces='flrt', ash=0, age=.55)
        elif i == 0:
            o = Op(w.L * .55, .80, 4.6, 6.0, 'arch', n=8)
            if lmlib.FLACH:
                o.flach = True
                g.rect(w, o.a, o.b, o.y0, o.top, .05, GL, **ZK)
            else:
                g.fenster(w, o, dep=.34, mat=S, glas=GL, holz=EI if not lmlib.GROB else None, cols=2, rows=5, rahmen=.02, bar=.016, frame=[(.14, 0), (.14, .02), (.02, .02)], **HELL)
            ops.append(o)
        g.rect(w, 0, w.L, UK, y0, 0, B, **W1)
        g.panel(w, 0, w.L, y0, 7.72, ops, 0, B, **W1)
        findlinge(g, w, 12, .7, w.L - .7, -.5, 7.4, [(w.L / 2 - 1.8, w.L / 2 + 1.8, -2, 7.6)], 17 + i)
        if i == 1:
            quader(g, w, 0, -.9, 7.6, 1, .52, (.95, .60), 0, hell, .010)
            quader(g, w, w.L, -.9, 7.6, -1, .52, (.95, .60), 0, hell, .010)
        else:
            quader(g, w, w.L if i == 0 else 0, -.9, 7.6, -1 if i == 0 else 1, .52, (.95, .60), 1, hell, .010)
    g.sweep(S, R, [(0, 7.66), (.06, 7.72), (.10, 7.86), (.16, 7.94), (.16, 8.02), (0, 8.03)], ash=0, age=.62)
    rz = KZ + .05
    for a in (R[:2] + [(KM - .86, KZ)], [(KM + .86, KZ)] + R[2:]):
        rinne(g, a, KT, .20)
    # Dach: Satteldach zum Schiff, steile Walmfläche nach Süden, Zwerchhaus davor
    u = .30
    x0, x1, z1 = KX0 - u, KX1 + u, KZ + u
    v = (KM, KF, 9.62)
    h = (KM, KF, 2.2)
    g.dach(D, [(x0, KT, 4.6), (x0, KT, z1), v, h], **DK)
    g.dach(D, [(x1, KT, z1), (x1, KT, 4.6), h, v], **DK)
    c, yo = KM - .07, 9.62
    q = (yo - KT) / (KF - KT)
    zo = z1 + (9.62 - z1) * q
    l, r_, a, b = x0 + (KM - x0) * q, x1 + (KM - x1) * q, c - .86, c + .86
    g.dach(D, [(x0, KT, z1), (a, KT, z1), (a, yo, zo), (l, yo, zo)], **DK)
    g.dach(D, [(b, KT, z1), (x1, KT, z1), (r_, yo, zo), (b, yo, zo)], **DK)
    g.dach(D, [(l, yo, zo), (r_, yo, zo), v], **DK)
    for x, n in ((a, 1), (b, -1)):                           # Wangen zwischen Dachkante und Zwerchhauswand
        fuge(g, D, [(x, 7.95, KZ - .02), (x, KT, z1), (x, yo, zo), (x, yo, KZ - .02)], (n, 0, 0), **DU)
    zwerchhaus(g)
    kapellenturm(g)


def zwerchhaus(g):
    c = KM - .07
    w = Wand([(c - .86, KZ + .02), (c + .86, KZ + .02)])
    m = .86
    k = dict(ash=0, age=.30)
    if lmlib.FLACH:
        g.rect(w, 0, w.L, 7.9, 9.5, 0, S, **k)
        for q in (-1, 1):
            g.rect(w, m + q * .33 - .11, m + q * .33 + .11, 8.35, 9.0, .03, 'TuerDunkel', **ZK)
    else:
        L = [Op(m + q * .33, .24, 8.36, 8.98, 'arch', n=6) for q in (-1, 1)]
        g.panel(w, 0, w.L, 7.9, 9.60, L, 0, S, **k)
        for o in L:
            g.fenster(w, o, dep=.24, mat=S, glas='TuerDunkel', holz=None, frame=[(.10, 0), (.10, .02), (.02, -.03)], **k)
            g.box(w, o.a - .05, o.b + .05, 8.26, 8.36, 0, .08, S, faces='flrtb', **DU)
            if not lmlib.GROB:
                reif(g, w, o.c, 8.98, .24, .01, .025, S, 6, 0, 180, 4, **k)
    for q, a in ((-1, 0), (1, w.L)):
        v = Wand([w.xz(0, -1.3), w.xz(0, 0)] if q < 0 else [w.xz(w.L, 0), w.xz(w.L, -1.3)])
        g.rect(v, 0, v.L, 7.9, 9.55, 0, S, **SAND)
    # Holzgiebel mit offenem Sprengwerk
    G = [(m - 1.12, 9.40), (m, 11.36), (m + 1.12, 9.40)]
    ho = dict(age=.7, ash=0)
    flaeche(g, w, [(m - 1.05, 9.44), (m, 11.27), (m + 1.05, 9.44)], -.12, 'TuerDunkel', **ZK)
    P = lambda s, y, d: punkt(w, s, y, d)
    for q in (0, 1):
        a, b = G[q], G[q + 1]
        g.dach(D, [P(*a, .34), P(*b, .34), P(*b, -1.75), P(*a, -1.0)], **DK)
        if not lmlib.GROB:
            fuge(g, 'LadenBraun', [P(a[0], a[1] - .05, .34), P(b[0], b[1] - .05, .34), P(b[0], b[1] - .05, -.12), P(a[0], a[1] - .05, -.12)], (0, -1, 0), **ho)
    if not lmlib.GROB:
        g.sweep('LadenBraun', G, [(-.02, .20), (-.02, .355), (-.17, .355), (-.17, .20)], w=w, plane='v', caps=True, **ho)
        g.box(w, m - .95, m + .95, 9.46, 9.60, -.12, .30, 'LadenBraun', faces='flrtb', **ho)
        g.box(w, m - .06, m + .06, 9.60, 11.1, .16, .28, 'LadenBraun', faces='flr', **ho)
        for q in (-1, 1):
            g.tube('LadenBraun', [P(m + q * .85, 9.66, .22), P(m + q * .40, 10.12, .22), P(m, 10.72, .22)], .05, 4, **ho)
            g.tube(ZI, [P(m + q * 1.14, 9.36, .362), P(m + q * 1.14, 9.36, .36), P(m + q * 1.14, 9.36, -.9)], [.004, .06, .06], 5, **ZK)
    if not lmlib.FLACH:
        g.lathe(ZI, w.xz(m, .30), [(.05, 11.3), (.02, 11.75)], 5, **ZK)


def kapellenturm(g):
    """verschiefertes Achtecktürmchen mit zwei Kragen über dem Kapellenfirst"""
    c = (KM - .04, 8.38)
    a = lambda r: lmlib.achteck(r, None, c)
    dach_ring(g, D, [(a(1.16), 9.8), (a(1.12), 14.20)], **DK)
    dach_ring(g, D, [(a(1.24), 14.24), (a(1.10), 14.55), (a(1.09), 16.14)], **DK)
    dach_ring(g, D, [(a(1.27), 16.26), (a(1.02), 16.95), (a(.86), 18.0), (a(.68), 19.95), (a(.13), 26.15)] if not lmlib.GROB else [(a(1.27), 16.26), (a(.95), 17.3), (a(.13), 26.15)], **DK)
    for r, y in ((1.12, 14.16), (1.10, 16.16)):
        g.sweep(ZI, a(r), [(0, y - .06), (.13, y), (.17, y + .05), (.17, y + .11), (.02, y + .15)], closed=True, **ZK)
    fernprofil(g, 'Gruenspan', c, [(.15, 26.08), (.17, 26.2), (.11, 26.35), (.085, 27.4), (.10, 27.44), (.055, 28.45)], 6, **SAND)
    kugel(g, c, 28.60, .15, 'Gold', 8)
    lilie(g, c, 28.72, 29.85, .18, EI, .016)


def suedanbau(g):
    """niedriger Anbau in der Südostecke: zwei Giebelhäuser mit flachem Zwischenteil, Tür an der Westseite, schräge Eckstrebe"""
    w = Wand([(AX0, AZ), (AX1, AZ)])
    L = w.L
    m0, m1, hw = 1.38, L - 1.38, 1.38
    G = [(0, 4.02), (m0, 6.02), (2 * hw - .01, 4.02), (2 * hw, 3.50), (L - 2 * hw, 3.50), (L - 2 * hw + .01, 4.02), (m1, 6.02), (L, 4.02)]
    ops = []
    for m in (m0, m1):
        o = Op(m, .24, 4.42, 4.98, 'kiel', rise=.16, n=6)
        f = Op(m, .92, 1.55, 2.30, 'arch', n=12)
        if lmlib.FLACH:
            o.flach = f.flach = True
            g.rect(w, o.a, o.b, o.y0, o.top, .05, 'TuerDunkel', **ZK)
            g.rect(w, f.a, f.b, f.y0, f.top, .05, GL, **ZK)
            ops += [o, f]
            continue
        g.fenster(w, o, dep=.22, mat=S, glas='TuerDunkel', holz=None, frame=[(.12, 0), (.12, .02), (.02, .02)], **HELL)
        a = gewaende(g, w, f, [(.26, 0), (.26, .02), (.20, .02), (.03, -.22), (0, -.22), (0, -.34)], S, HELL, bank=.10)
        scheibe_glas(g, w, f, -.32, GL, 5, (f.c - .2, f.c + .2))
        ops += [o, a]
    giebelwand(g, w, G, UK, ops, 0, B, **W1)
    gurt(g, [(0, 0), (2 * hw, 0)], 4.22, .11, .20, w=w)
    gurt(g, [(L - 2 * hw, 0), (L, 0)], 4.22, .11, .20, w=w)
    for m in (m0, m1):
        giebelkante(g, w, [(m - hw - .14, 3.94), (m, 6.12), (m + hw + .14, 3.94)], .24, .10, .36, S, **DU)
        for q in (-1, 1):
            e = sorted((m + q * (hw + .14), m + q * (hw - .22)))
            g.box(w, e[0], e[1], 3.62, 4.14, -.36, .10, S, faces='flrtb', **DU)
        if not lmlib.GROB:                                   # Zierstern im Giebel
            for i in range(4):
                t = math.radians(45 * i + 22)
                g.tube(EI, [punkt(w, m - .22 * math.cos(t), 5.45 - .22 * math.sin(t), .03), punkt(w, m + .22 * math.cos(t), 5.45 + .22 * math.sin(t), .03)], .018, 4, **ZK)
        x = AX0 + m
        for q in (-1, 1):
            g.dach(D, [(x + q * (hw + .16), 3.88, AZ - .10), (x, 5.98, AZ - .10), (x, 5.98, ZS - .02), (x + q * (hw + .16), 3.88, ZS - .02)], **DK)
        for q in (-1, 1):                                    # Innenseiten über dem Flachdach
            if (q > 0) == (m == m0):
                v = Wand([(x + q * hw, AZ), (x + q * hw, ZS)] if q > 0 else [(x + q * hw, ZS), (x + q * hw, AZ)])
                g.rect(v, 0, v.L, 3.2, 3.86, 0, B, **W1)
    g.dach(ZI, [(AX0 + 2 * hw - .1, 3.42, AZ - .02), (AX1 - 2 * hw + .1, 3.42, AZ - .02), (AX1 - 2 * hw + .1, 3.72, ZS), (AX0 + 2 * hw - .1, 3.72, ZS)], **ZK)
    # Westwand mit Tür, Ostwand
    v = Wand([(AX0, ZS), (AX0, AZ)])
    t = Op(.98, .92, .25, 2.40)
    if lmlib.FLACH:
        t.flach = True
        g.rect(v, t.a, t.b, t.y0, t.y1, .05, 'TuerDunkel', **ZK)
    else:
        g.fenster(v, t, dep=.24, mat=S, glas='TuerBraun', holz=None, frame=[(.16, 0), (.16, .05), (.05, .05), (.02, -.02)], **SAND)
        g.sweep(S, [(t.a - .22, 0), (t.b + .22, 0)], [(.02, 2.66), (.10, 2.76), (.24, 2.86), (.26, 2.94), (0, 3.08)], w=v, caps=True, **DU)
        if not lmlib.GROB:
            q = v.xz(1.80, .22)
            g.tube(EI, [punkt(v, 1.80, 2.30, 0), punkt(v, 1.80, 2.36, .22)], .02, 4, **ZK)
            g.lathe('GlasMilch', q, [(.07, 2.40), (.11, 2.68)], 6, **ZK)
            g.lathe(EI, q, [(.13, 2.66), (.03, 2.82), (0, 2.86)], 6, **ZK)
    g.panel(v, 0, v.L, UK, 3.86, [t], 0, B, **W1)
    g.box(v, t.a - .3, t.b + .3, UK, .25, -.26, .6, 'StufenSand', faces='flrt', ash=0, age=.5)
    o = Wand([(AX1, AZ), (AX1, ZS)])
    g.rect(o, 0, o.L, UK, 3.86, 0, B, **W1)
    for a, u in ((v, [(0, 0), (v.L, 0)]), (o, [(0, 0), (o.L, 0)])):
        rinne(g, u, 3.90, .12, w=a)
    rohr(g, v, 2.2, .3, 3.75, .10)
    quader(g, w, 0, .2, 3.5, 1, .45, (.80, .46), k=dict(ash=0, age=.62))
    quader(g, w, L, .2, 3.5, -1, .45, (.80, .46), k=dict(ash=0, age=.62))
    # schräge Eckstrebe an der Südwestecke, nach Westen gerichtet
    s = v.L - .46
    prisma(g, v, s, .46, .92, UK, .46, .84, 1.95, S, ash=1.0, age=.80)
    prisma(g, v, s, .50, .92, 1.95, .46, .10, 3.10, S, ash=1.0, age=.92)


# ---------------------------------------------------------------- Chor
def chor(g):
    n = len(CP) - 1
    M = np.array([20.3, FZ])
    for i, (a, b) in enumerate(zip(CP[:-1], CP[1:])):
        w = Wand([a, b])
        c = w.L / 2 + (.25 if i == 0 else -.25 if i == n - 1 else 0)
        o = Spitz(c, 1.22, 2.12, 5.98, .72, n=14)
        A = gewaende(g, w, o, [(.24, 0), (.24, .02), (.18, .02), (.02, -.28), (0, -.28), (0, -.44)], S, dict(ash=1.0, age=.72), bank=.22)
        if lmlib.FLACH:
            s = o.ss(w.ds)
            g.between(w, s, o.lo(s), o.hi(s), .06, GL, **ZK)
            g.box(w, c - .05, c + .05, o.y0, 6.0, 0, .09, S, faces='flr', **SAND)
        else:
            scheibe_glas(g, w, o, -.42, GL, 10, (c - .3, c + .3))
            P = lambda s, y: punkt(w, s, y, -.36)
            g.tube(S, [P(c, o.y0), P(c, 6.0)], .06, 6 if not lmlib.GROB else 4, **SAND)
            reif(g, w, c, 6.42, .24, -.36, .036, S, 14 if not lmlib.GROB else 8, seg=4, **SAND)
            if not lmlib.GROB:
                for e in (-1, 1):
                    u = Spitz(c + e * .305, .58, 2.12, 5.62, .7, n=8)
                    s = u.ss()
                    g.tube(S, [P(x, y) for x, y in zip(s, u.hi(s))], .036, 4, **SAND)
        g.panel(w, 0, w.L, 1.30, 8.02, [A], 0, B, ash=1.0, age=.62)
        findlinge(g, w, 9, .7, w.L - .7, 1.5, 7.8, [(c - 1.0, c + 1.0, 0, 7.6)], 60 + i)
        if 0 < i < n - 1 or i == 0:
            quader(g, w, w.L, 7.0, 8.0, -1, .45, (.5, .34))
    g.sweep(S, CP, [(.12, UK), (.12, 1.10), (.09, 1.20), (0, 1.32)], ash=1.0, age=.80)
    g.sweep(S, CP, [(0, 7.92), (.05, 7.96), (.08, 8.08), (.17, 8.16), (.17, 8.26), (0, 8.27)], caps=True, ash=0, age=.82)
    rinne(g, CP, CT, .20)
    for i in range(1, n):                                    # Strebepfeiler auf den Ecken
        p = np.array(CP[i])
        o = p - M
        o = o / np.linalg.norm(o)
        t = np.array([-o[1], o[0]])
        c = p - o * .25
        v = Wand([tuple(c + t * 2), tuple(c - t * 2)])
        prisma(g, v, 2, .44, 1.62, UK, .44, 1.55, 2.30, S, ash=1.0, age=.80)
        prisma(g, v, 2, .47, 1.60, 2.30, .38, 1.28, 2.75, S, **DU)
        prisma(g, v, 2, .38, 1.28, 2.75, .38, 1.24, 5.30, S, ash=1.0, age=.76)
        prisma(g, v, 2, .42, 1.30, 5.30, .42, 1.28, 5.38, S, **DU)
        prisma(g, v, 2, .42, 1.28, 5.38, .38, .22, 6.85, S, ash=0, age=.92)
    # Dach: First bis zum Vieleck, Grate mit Zink
    u = .32
    E = []
    for i, p in enumerate(CP):
        if 0 < i < n:
            a, b = np.array(CP[i - 1]), np.array(CP[i + 1])
            t0, t1 = (np.array(p) - a) / np.linalg.norm(np.array(p) - a), (b - np.array(p)) / np.linalg.norm(b - np.array(p))
            n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]])
            E.append(tuple(np.array(p) + (n0 + n1) / (1 + n0 @ n1) * u))
        else:
            E.append((12.6, p[1] + (u if i == 0 else -u)))
    sp, an = (CX, CF, FZ), (12.6, CF, FZ)
    R = [(x, CT, z) for x, z in E]
    g.dach(D, [R[0], R[1], sp, an], **DK)
    for i in range(1, n - 1):
        g.dach(D, [R[i], R[i + 1], sp], **DK)
    g.dach(D, [R[n - 1], R[n], an, sp], **DK)
    if not lmlib.FLACH:
        g.tube(D, [(14.5, CF + .01, FZ), (CX, CF + .01, FZ)], .06, 4, **DU)
        for i in range(1, n):
            g.tube(ZI, [R[i], sp], .045, 4, **ZK)
    # Firstkreuz im Ring
    c = (CX, FZ)
    fernprofil(g, ZI, c, [(.17, CF - .15), (.19, CF + .08), (.08, CF + .3), (.05, 17.35)], 6, **ZK)
    krabbe(g, c, 17.42, .10, EI)
    g.lathe(EI, c, [(.025, 17.4), (.012, 19.0)], 5, **ZK)
    if not lmlib.GROB:
        w = Wand([(CX, FZ - 2), (CX, FZ + 2)])
        reif(g, w, 2, 18.36, .30, 0, .018, EI, 14, seg=4, **ZK)
        g.tube(EI, [punkt(w, 1.52, 18.36, 0), punkt(w, 2.48, 18.36, 0)], .018, 4, **ZK)
    dachreiter(g)


def dachreiter(g):
    c = (17.75, FZ)
    a = lambda r: lmlib.achteck(r, None, c)
    dach_ring(g, D, [(a(1.12), 14.0), (a(1.10), 16.52)], **DK)
    dach_ring(g, D, [(a(1.27), 16.62), (a(1.10), 16.92), (a(1.08), 18.46)], **DK)
    dach_ring(g, D, [(a(1.25), 18.58), (a(1.02), 19.25), (a(.84), 20.40), (a(.12), 25.15)] if not lmlib.GROB else [(a(1.25), 18.58), (a(.95), 19.6), (a(.12), 25.15)], **DK)
    for r, y in ((1.10, 16.52), (1.08, 18.48)):
        g.sweep(ZI, a(r), [(0, y - .06), (.13, y), (.17, y + .05), (.17, y + .11), (.02, y + .15)], closed=True, **ZK)
    fernprofil(g, 'Gruenspan', c, [(.15, 25.08), (.17, 25.2), (.10, 25.4), (.05, 26.65)], 6, **SAND)
    kugel(g, c, 26.80, .16, 'Gold', 8)
    lilie(g, c, 26.94, 28.1, .18, EI, .016)


def kollision(g):
    g.kol(quadrat(TX, TZ, RT), UK, 24.0)
    g.kol([(XW, ZS), (XO, ZS), (XO, ZN), (XW, ZN)], UK, TR)
    g.kol([(QX0, ZN), (QX1, ZN), (QX1, QZ), (QX0, QZ)], UK, QT)
    g.kol([(KX0, KZ), (KX1, KZ), (KX1, ZS), (KX0, ZS)], UK, KT)
    g.kol([(AX0, AZ), (AX1, AZ), (AX1, ZS), (AX0, ZS)], UK, 3.9)
    g.kol(CP, UK, CT)
    for (x, z, r), y in ((NT, 6.7), (ST, 9.9)):
        g.kol([(x + r * math.cos(t), z + r * math.sin(t)) for t in np.radians(np.linspace(180, -180, 11))[:-1]], UK, y)
    for x in PN:
        g.kol([(x - .45, ZN), (x + .45, ZN), (x + .45, ZN - 1.6), (x - .45, ZN - 1.6)], UK, 6.0)
    for x in PS:
        g.kol([(x - .45, ZS + 1.6), (x + .45, ZS + 1.6), (x + .45, ZS), (x - .45, ZS)], UK, 6.0)


def steinbild_(P, N):
    """breite Flecken: einzelne Wandteile sind heller nachgefugt, andere dunkler verwittert; Nordwand und Traufzonen dunkler"""
    a = .10 * np.sin(P[:, 0] * .9 + P[:, 1] * .55) * np.sin(P[:, 2] * .8 - P[:, 1] * .37)
    a = a + np.where(P[:, 0] < -15, .20 * np.clip((P[:, 1] - 20.0) / 3.0, 0, 1) * (P[:, 1] < 23.2), 0)
    return a + np.where((N[:, 2] < -.7) & (P[:, 1] < 10) & (P[:, 0] > -16.2), .16, 0)


def bau():
    g = Geo()
    turm(g)
    schiff(g)
    schiffdach(g)
    querhaus(g)
    nordturm(g)
    suedturm(g)
    kapelle(g)
    suedanbau(g)
    chor(g)
    farbbild(g, B, steinbild_)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """Umrissstufe ab 600 m: geschlossene Körper, Öffnungen als Felder"""
    g = Geo()
    k, h = dict(ash=0, age=.44), dict(ash=0, age=.80)
    d = dict(ash=0, age=.40)

    def koerper(P, y0, y1, mat=B, q=k):
        for w in seiten(P):
            g.rect(w, 0, w.L, y0, y1, 0, mat, **q)
    Q = quadrat(TX, TZ, RT)
    koerper(Q, UK, 23.7)
    for i, w in enumerate(seiten(Q)):
        m = w.L / 2
        g.rect(w, m - 1.8, m + 1.8, 17.5, 19.4, .06, S, **h)
        for q in (-1, 1):
            g.rect(w, m + q * .89 - .7, m + q * .89 + .7, 19.4, 22.2, .06, 'TuerDunkel', **ZK)
            g.rect(w, (0 if q < 0 else w.L - .75), (.75 if q < 0 else w.L), 1.6, 23.1, .04, S, **h)
        if i in (0, 3):
            g.rect(w, m - 1.8, m + 1.8, 14.1, 17.5, .06, S, **h)
            g.scheibe(w, m, 15.62, [(.95, .12), (0, .121)], 8, 'Zifferblatt', **ZK)
    g.sweep(S, Q, [(0, 23.1), (.34, 23.8), (.2, 23.95), (.2, 24.86), (0, 24.87)], closed=True, **h)
    koerper(quadrat(TX, TZ, RT - .33), 24.0, 27.35)
    c = (TX, TZ)
    a = lambda r: lmlib.achteck(r, None, c)
    dach_ring(g, D, [(lmlib.achteck(4.74, 3.05, c), 27.34), (a(2.98), 33.95)], **d)
    koerper(a(2.98), 33.9, 34.3, ZI, ZK)
    koerper(a(2.80), 34.3, 36.9, 'TuerDunkel', ZK)
    for w in seiten(a(2.88)):
        g.rect(w, 0, w.L, 36.6, 37.12, 0, ZI, **ZK)
        for q in (0, w.L / 2 - .08, w.L - .16):
            g.rect(w, q, q + .16, 34.3, 36.6, 0, ZI, **ZK)
        m = w.L / 2
        G = [(m - 1.17, 37.12), (m, 39.95), (m + 1.17, 37.12)]
        flaeche(g, w, G, .05, D, **d)
        for q in (0, 1):
            g.dach(D, [punkt(w, *G[q], .06), punkt(w, *G[q + 1], .06), punkt(w, *G[q + 1], -.9)], **d)
    dach_ring(g, D, [(a(2.56), 37.0), (a(.2), 54.8)], **d)
    fernprofil(g, ZI, c, [(.26, 54.7), (.12, 56.7)], 5, **ZK)
    kugel(g, c, 57.05, .5, 'Gold')
    g.lathe(EI, c, [(.12, 57.4), (.08, 62.38)], 4, **ZK)
    for v in (Wand([(c[0], c[1] - .9), (c[0], c[1] + .9)]), Wand([(c[0], c[1] + .9), (c[0], c[1] - .9)])):
        g.rect(v, 0, 1.8, 59.48, 59.70, 0, EI, **ZK)
    for x in (-1, 1):
        for z in (-1, 1):
            e = (TX + x * 4.0, TZ + z * 4.0)
            for i, w in enumerate(seiten(quadrat(*e, 1.07))):
                if ((0, 1), (1, 0), (0, -1), (-1, 0))[i][0] == x or ((0, 1), (1, 0), (0, -1), (-1, 0))[i][1] == z:
                    g.rect(w, 0, w.L, 23.9, 27.3, .0, S, **h)
                    g.rect(w, .4, w.L - .4, 24.95, 26.5, .05, 'TuerDunkel', **ZK)
            g.sweep(S, quadrat(*e, 1.07), [(0, 26.9), (.33, 27.5), (.33, 27.74)], closed=True, **h)
            dach_ring(g, D, [(quadrat(*e, 1.38), 27.74), (quadrat(*e, .92), 28.7), (quadrat(*e, .08), 35.7)], **d)
    # Schiff, Chor, Querhaus, Kapelle
    koerper([(XW, ZS), (XO, ZS), (XO, ZN), (XW, ZN)], UK, TR)
    for w in (Wand([(XW, ZS), (XO, ZS)]), Wand([(XO, ZN), (XW, ZN)])):
        g.rect(w, 0, w.L, 8.1, 9.75, .05, S, ash=0, age=.45)
    w = Wand([(QX0, ZN), (XW, ZN)])
    for x in FN:
        g.rect(w, QX0 - x - .5, QX0 - x + .5, 4.2, 6.8, .06, GL, **ZK)
    for x in PN:
        prisma(g, w, QX0 - x, .42, 1.55, UK, .42, 1.55, 5.7, S, **k)
        prisma(g, w, QX0 - x, .42, 1.55, 5.7, .42, .95, 6.2, 'MoosSand', **k)
        prisma(g, w, QX0 - x, .42, .95, 6.2, .42, .95, 8.5, S, **k)
        fuge(g, S, [punkt(w, QX0 - x + q * .42, 8.5 + (.4 if t == 0 else 0), t) for q, t in ((-1, .95), (1, .95), (1, 0), (-1, 0))], (0, 1, 0), **h)
    w = Wand([(XW, ZS), (XO, ZS)])
    for x in FS:
        g.rect(w, x - XW - .5, x - XW + .5, 3.9, 7.0, .06, GL, **ZK)
    u = .44
    dach_ring(g, D, [([(XW - u, ZS + u), (XO + u, ZS + u), (XO + u, ZN - u), (XW - u, ZN - u)], TR), ([(XF0, FZ), (XF1, FZ), (XF1, FZ), (XF0, FZ)], FI)], **d)
    for p, q in zip(CP[:-1], CP[1:]):
        w = Wand([p, q])
        g.rect(w, 0, w.L, UK, CT, 0, B, **k)
        g.rect(w, w.L / 2 - .6, w.L / 2 + .6, 2.1, 6.4, .06, GL, **ZK)
    sp, an = (CX, CF, FZ), (12.6, CF, FZ)
    R = [(12.6, CT, CP[0][1] + .3)] + [(x + (.25 if x > 17 else 0), CT, z + (.3 if z > 0 else -.3)) for x, z in CP[1:-1]] + [(12.6, CT, CP[-1][1] - .3)]
    for P in ([R[0], R[1], sp, an], [R[1], R[2], sp], [R[2], R[3], sp], [R[3], R[4], sp], [R[4], R[5], an, sp]):
        g.dach(D, P, **d)
    w = Wand([(QX1, QZ), (QX0, QZ)])
    giebelwand(g, w, [(0, 8.4), (w.L / 2, 14.7), (w.L, 8.4)], UK, (), 0, B, **k)
    for q in (-1, 1):
        g.rect(w, w.L / 2 + q * 1.38 - .45, w.L / 2 + q * 1.38 + .45, 3.8, 7.1, .06, GL, **ZK)
    for p in ([(QX1, ZN), (QX1, QZ)], [(QX0, QZ), (QX0, ZN)]):
        w = Wand(p)
        g.rect(w, 0, w.L, UK, QT, 0, B, **k)
    for x0 in (QX0 - .3, QX1 + .3):
        g.dach(D, [(x0, QT, QZ - .1), (QM, QF, QZ - .1), (QM, QF, -3.4), (x0, QT, -3.4)], **d)
    koerper(quadrat(QM, -10.22, .72, .54), 13.2, 15.6, S, h)
    g.poly(S, [(x, 15.6, z) for x, z in quadrat(QM, -10.22, .72, .54)], n=(0, 1, 0), **h)
    for p, q in (((KX0, ZS), (KX0, KZ)), ((KX0, KZ), (KX1, KZ)), ((KX1, KZ), (KX1, ZS))):
        w = Wand([p, q])
        g.rect(w, 0, w.L, UK, KT, 0, B, **k)
    x0, x1, z1, v, q = KX0 - .3, KX1 + .3, KZ + .3, (KM, KF, 9.62), (KM, KF, 2.2)
    g.dach(D, [(x0, KT, 4.6), (x0, KT, z1), v, q], **d)
    g.dach(D, [(x1, KT, z1), (x1, KT, 4.6), q, v], **d)
    g.dach(D, [(x0, KT, z1), (x1, KT, z1), v], **d)
    w = Wand([(KM - .93, KZ + .1), (KM + .79, KZ + .1)])
    giebelwand(g, w, [(0, 9.5), (.86, 11.3), (1.72, 9.5)], 7.9, (), 0, S, **k)
    for q in (0, 1):
        g.dach(D, [punkt(w, .86, 11.36, .2), punkt(w, .86 + (q * 2 - 1) * 1.12, 9.4, .2), punkt(w, .86 + (q * 2 - 1) * 1.12, 9.4, -1.0), punkt(w, .86, 11.36, -1.75)], **d)
    for c, y0, yr, y1, r in (((KM - .04, 8.38), 9.8, 16.28, 28.7, 1.1), ((17.75, FZ), 14.0, 18.6, 26.9, 1.08)):
        P = lmlib.achteck(r, None, c)
        dach_ring(g, D, [(P, y0), (P, yr)], **d)
        dach_ring(g, D, [(lmlib.achteck(1.3, None, c), yr), (lmlib.achteck(.82, None, c), yr + 1.7), (lmlib.achteck(.06, None, c), y1)], **d)
    for (x, z, r), y, s in ((NT, 6.7, (QX0, 8.05, -7.7)), (ST, 10.0, (ST[0], 12.9, 3.5))):
        P = [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.radians(np.linspace(180, -180, 9))[:-1]]
        koerper(P, UK, y)
        for p, q in zip(P, P[1:] + P[:1]):
            g.dach(D, [(p[0], y, p[1]), (q[0], y, q[1]), s], **d)
    P = [(AX0, AZ), (AX1, AZ), (AX1, ZS), (AX0, ZS)]
    koerper(P, UK, 3.9)
    for x in (AX0 + 1.38, AX1 - 1.38):
        w = Wand([(x - 1.4, AZ), (x + 1.4, AZ)])
        flaeche(g, w, [(0, 3.9), (1.4, 6.0), (2.8, 3.9)], 0, B, **k)
        for q in (-1, 1):
            g.dach(D, [(x + q * 1.5, 3.88, AZ + .1), (x, 6.0, AZ + .1), (x, 6.0, ZS), (x + q * 1.5, 3.88, ZS)], **d)
    g.dach(ZI, [(AX0 + 2.7, 3.5, AZ), (AX1 - 2.7, 3.5, AZ), (AX1 - 2.7, 3.7, ZS), (AX0 + 2.7, 3.7, ZS)], **ZK)
    return g
