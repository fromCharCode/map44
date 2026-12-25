"""Kreuzkirche Dresden, Johann George Schmidt und Gottlob August Hölzer 1764 bis 1800.

Grundriss nach dem LoD2-Modell (dort fehlt die Nordhälfte der Turmfront, sie ist gespiegelt). Dach, Turmachse und Turmstufen
nach dem amtlichen Oberflächenmodell, die übrigen Höhen aus drei Fotos mit gelöster Kamera (Altmarkt, Südwesten, Rathausturm).
Front (-z) zeigt zum Altmarkt, die Chorrundung (+z) nach Osten.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from lmlib import _clean

INFO = {"file": "kreuzkirche.glb", "x": 625.8, "z": 200.9, "yaw": 81.57, "teilhoehe": 25.0, "zelle": 30.0,
        "notes": "Kreuzkirche: Grundriss LoD2, Höhen nach Oberflächenmodell und Fotos, Kreuzspitze 90 m über dem Pflaster."}

M = 'SteinKreuz'
FA = [(.32, 0), (.32, .12), (.22, .15), (.18, .07), (.05, .07), (.03, .02), (0, .02)]
SO, SB, G0, G1, AT = 1.3, 1.3, 15.85, 20.0, 24.95      # Sockel, Pilasterfuß, Gebälk, Oberkante der Kupferschräge, Attika
GH = 3.2 / 3.6                                         # Gebälkhöhe gegen das ausgemalte Profil
PG = G0 + 3.2                                          # Oberkante Kranzgesims, Fuß des Portikusgiebels
TC = (-.05, -22.8)                                     # Turmachse aus dem Oberflächenmodell
FIRST, NEIG, DR = 37.05, .605, 18.6                    # Dachfirst, Neigung, Halbmesser des Dachfußes


def ohr(g, w, s, b, y0, y1, alt):
    """Fensterumrahmung mit gerader Verdachung auf Konsolen"""
    haube(g, w, s, y1, b + 1.3, 'gerade', 0, .24, .42, M, age=alt + .15)
    for q in (-1, 1):
        konsole(g, w, s + q * (b / 2 + .32), y1 - .75, y1, .26, .30, M, age=alt)


def tuerblatt(g, w, op, dep, kaempfer, bogen, frame, alt):
    """Holztür in tiefer Laibung: vergittertes Oberlicht bis zum Kämpferholz, darunter zwei Flügel mit je drei Füllungen"""
    g.fenster(w, op, dep, frame=frame, glas='Wood', holz='Wood', cols=1, rows=1, mat=M, age=alt, ash=0)
    zz = .02 - dep
    K = dict(age=0, ash=0)
    o = Op(op.c, op.w - .24, kaempfer + .14, kaempfer + .16, 'arch') if bogen else Op(op.c, op.w - .24, kaempfer + .14, op.y1 - .06, op.kind, op.rise)
    s = o.ss(w.ds)
    g.between(w, s, o.lo(s), o.hi(s), zz + .03, 'Glass', **K)
    if lmlib.FLACH:
        return
    g.box(w, op.a, op.b, kaempfer - .12, kaempfer + .14, zz, zz + .12, 'Wood', faces='ftb', **K)
    g.box(w, op.c - .07, op.c + .07, op.y0, kaempfer - .1, zz, zz + .08, 'Wood', faces='flr', **K)
    h = kaempfer - .12 - op.y0
    for q in (-1, 1):
        m = op.c + q * op.w / 4
        for u, v in ((.05, .36), (.41, .56), (.61, .95)):
            g.box(w, m - op.w / 4 + .22, m + op.w / 4 - .22, op.y0 + h * u, op.y0 + h * v, zz, zz + .045, 'Wood', faces='flrtb', c=.03, **K)
    if lmlib.GROB:
        return
    n = int(op.w / .2)
    for i in range(1, n):
        x = o.a + o.w * i / n
        g.box(w, x - .012, x + .012, float(o.lo(x)), float(o.hi(x)), zz + .03, zz + .05, 'Frame', faces='flr', **K)
    y = o.y0 + .2
    while y < o.top - .05:
        hw = o.half(y)
        g.box(w, o.c - hw, o.c + hw, y - .012, y + .012, zz + .03, zz + .05, 'Frame', faces='ftb', **K)
        y += .2


def feston(g, w, s0, s1, y, tief=.42, r=.085, alt=.6):
    """hängende Tuchgirlande zwischen zwei Punkten, in der Mitte am dicksten"""
    if lmlib.GROB:
        return
    t = np.linspace(0, 1, 9)
    P = [w.xz(s0 + (s1 - s0) * a, .07) for a in t]
    g.tube(M, [(q[0], y - tief * 4 * a * (1 - a), q[1]) for q, a in zip(P, t)], [r * (.45 + 2.2 * a * (1 - a)) for a in t], 6, age=alt, ash=0)


def bauch(w, tief, rand=.3):
    """Grundrisslinie einer Stirnseite, die sich zwischen den Säulenpaaren im Bogen vorwölbt"""
    n = 5 if lmlib.FLACH else 7 if lmlib.GROB else 13
    q = np.linspace(-1, 1, n)
    h = w.L / 2 - rand
    return [w.xz(0, 0)] + [w.xz(w.L / 2 + a * h, tief * (1 - a * a)) for a in q] + [w.xz(w.L, 0)]


def einwaerts(P, d):
    """geschlossener Zug um d nach innen versetzt (über die Winkelhalbierenden, reicht für die flachen Ecken der Attika)"""
    P = np.array(P, float)
    if ((np.roll(P, -1, 0)[:, 0] - P[:, 0]) * (np.roll(P, -1, 0)[:, 1] + P[:, 1])).sum() < 0:
        P = P[::-1]
    v, n = P - np.roll(P, 1, 0), np.roll(P, -1, 0) - P
    v, n = v / np.linalg.norm(v, axis=1)[:, None], n / np.linalg.norm(n, axis=1)[:, None]
    a, b = np.stack([v[:, 1], -v[:, 0]], 1), np.stack([n[:, 1], -n[:, 0]], 1)
    return P + d * (a + b) / np.maximum(.4, 1 + (a * b).sum(1))[:, None]


def dachhoehe(x, z):
    """Dachfläche der Langseiten und der beiden kegelförmigen Enden (West steiler), Messung auf 0,3 m genau"""
    dz = (-11 - z) * 1.35 if z < -11 else max(0.0, z - 11)
    return FIRST - NEIG * math.hypot(x, dz)


def gaube(g, x, z, breit=1.7, h=.92):
    """Schleppgaube: dreiteiliges Fenster unter einem Dach, das nach hinten und zu den Seiten spitz ausläuft; (x, z) Mitte der Front"""
    kz = -11 if z < -11 else 11 if z > 11 else z
    n = np.array([x, z - kz], float)
    n /= np.linalg.norm(n)
    q = np.array([-n[1], n[0]])
    P = lambda s, d: np.array([x, z]) + q * s + n * d
    H = lambda p: dachhoehe(*p)
    y = H((x, z)) + h
    R3 = lambda p, yy: (p[0], yy, p[1])
    b = breit / 2
    tief = h / (NEIG - .12)
    K = dict(age=.32, ash=0)
    vl, vr, hl, hr = P(-b - .12, .12), P(b + .12, .12), P(-b - .5, -tief), P(b + .5, -tief)
    g.dach('RoofCopper', [R3(vl, y), R3(vr, y), R3(hr, H(hr) + .03), R3(hl, H(hl) + .03)], **K)
    for v, hi, s in ((vl, hl, -1), (vr, hr, 1)):
        u = P(s * (b + 1.35), -.25)
        g.dach('RoofCopper', [R3(v, y), R3(hi, H(hi) + .03), R3(u, H(u) + .02)], **K)
        f = P(s * b, 0)
        g.poly('RoofCopper', [R3(P(s * b, .10), H(P(s * b, .10)) - .05), R3(u, H(u) - .05), R3(v, y)], n=(n[0], 0, n[1]), **K)
    a, c = P(-b, 0), P(b, 0)
    w = Wand([tuple(a), tuple(c)]) if np.cross(np.append(c - a, 0), np.append(n, 0))[2] < 0 else Wand([tuple(c), tuple(a)])
    w = w if np.dot(np.array(w.xz(b, 1)) - np.array(w.xz(b, 0)), n) > 0 else Wand([tuple(c), tuple(a)])
    y0 = H((x, z)) - .1
    g.rect(w, 0, breit, y0, y, 0, 'Glass', age=0, ash=0)
    for i in range(4):
        s = breit * i / 3
        g.box(w, max(0, s - .05), min(breit, s + .05), y0, y, 0, .07, 'FrameWhite', faces='flr', age=0, ash=0)
    for yy in (y0 + .1, y - .07):
        g.box(w, 0, breit, yy, yy + .08, 0, .08, 'FrameWhite', faces='ftb', age=0, ash=0)
    g.box(w, -.12, breit + .12, y - .02, y + .08, -.05, .16, 'RoofCopper', faces='flrtb', **K)


def tonnengaube(g, x, z, b=2.6, h=1.5):
    """große Gaube der Ostseite mit Tonnendach und halbrunder Stirn (Foto vom Rathausturm)"""
    y = dachhoehe(x, z)
    n = 5 if lmlib.FLACH else 8 if lmlib.GROB else 16
    a = np.linspace(math.pi, 0, n + 1)
    X = np.concatenate([[x - b / 2], x + b / 2 * np.cos(a), [x + b / 2]])
    Y = np.concatenate([[y - .5], y + h + b / 2 * np.sin(a), [y - .5]])
    nx, ny = np.concatenate([[-1], np.cos(a), [1]]), np.concatenate([[0], np.sin(a), [0]])
    tief = (h + b / 2) / NEIG + .4
    Zt = np.array([z + .07, z - tief])
    V = np.stack([np.repeat(X[:, None], 2, 1), np.repeat(Y[:, None], 2, 1), np.repeat(Zt[None], len(X), 0)], -1)
    N = np.stack([np.repeat(nx[:, None], 2, 1), np.repeat(ny[:, None], 2, 1), np.zeros((len(X), 2))], -1)
    g.grid('RoofCopper', V, N, np.stack([V[..., 2], np.repeat(np.linspace(0, 7, len(X))[:, None], 2, 1)], -1), age=.35, ash=0)
    w = Wand([(x - b / 2, z), (x + b / 2, z)])
    o = Op(b / 2, b - .7, y + .45, y + h, 'arch')
    ss = np.linspace(0, b, 2 * n + 1)
    g.between(w, ss, np.full_like(ss, y - .5), y + h + np.sqrt(np.maximum(0, (b / 2) ** 2 - (ss - b / 2) ** 2)), -.06, 'CopperDark', age=.6, ash=0)
    g.fenster(w, o, .02, d=.05, frame=[(.14, 0), (.14, .05), (0, .05)], cols=4, rows=4, bar=.06, holz='CopperDark', mat='CopperDark', age=.5, ash=0)


class Kirche:
    def __init__(self):
        self.g = Geo()
        self.g.vorhang = False

    def achse(self, w, s, b=2.2, tuer=False, alt=.5):
        g = self.g
        K = dict(mat=M, age=alt, ash=0)
        if tuer:
            o1 = Op(s, 2.05, .15, 4.85, 'seg', rise=.6)
            tuerblatt(g, w, o1, .6, 3.55, False, FA, alt)
            haube(g, w, s, 6.55, 4.3, 'gerade', 0, .34, .55, M, age=alt + .1)
            konsole(g, w, s, 5.0, 5.95, .42, .28, M, age=alt)
            for q in (-1, 1):
                konsole(g, w, s + q * 1.62, 4.7, 6.5, .34, .36, M, age=alt)
                g.box(w, s + q * 1.62 - .17, s + q * 1.62 + .17, .1, 4.72, 0, .12, M, age=alt, ash=0)
                feston(g, w, s + q * 1.42, s + q * .22, 6.05, .40, alt=alt)
        else:
            o1 = Op(s, b - .1, 2.0, 5.35, 'seg', rise=.65)
            g.fenster(w, o1, .5, frame=FA, cols=3, rows=4, bar=.10, holz='FrameWhite', **K)
            haube(g, w, s, 6.85, b + 1.5, 'gerade', 0, .2, .36, M, age=alt + .15)
        o2 = Op(s, b, 8.95, 13.65, 'seg', rise=.78)
        g.fenster(w, o2, .5, frame=FA, cols=3, rows=5, bar=.10, holz='FrameWhite', **K)
        g.box(w, s - b / 2 - .45, s + b / 2 + .45, 8.6, 8.9, 0, .30, M, age=alt + .2, ash=0)
        g.box(w, s - b / 2 - .15, s + b / 2 + .15, 7.4, 8.4, 0, .10, M, age=alt, ash=0)
        haube(g, w, s, 14.62, b + 1.3, 'seg', .55, .22, .36, M, age=alt + .1)
        konsole(g, w, s, 14.3, 15.3, .4, .4, M, age=alt)
        o3 = Op(s, b - .15, 20.72, 22.95, 'seg', rise=.65)
        return [o1], [o2], [o3]

    def wand(self, w, o1=(), o2=(), o3=(), alt=.5, k=(0, 0)):
        g = self.g
        K = dict(mat=M, age=alt, ash=1.0)
        g.panel(w, 0, w.L, -.3, 7.6, o1, **K)
        g.panel(w, 0, w.L, 7.6, G0 + .1, o2, **K)
        # Attika etwas zurückgesetzt, Öffnungen auf derselben Achse; k kürzt die Enden an ausspringenden Ecken
        if w.glatt:
            wa = Wand([w.xz(s, -.45) for s in np.linspace(k[0], w.L - k[1], 40)], True, w.ds)
            s0, f = k[0], wa.L / (w.L - k[0] - k[1])
            o3 = [Op((o.c - s0) * f, o.w, o.y0, o.y1, o.kind, o.rise) for o in o3]
            g.panel(wa, 0, wa.L, G1 - .1, AT, o3, **K)
        else:
            wa = Wand([w.xz(0, -.45), w.xz(w.L, -.45)])
            g.panel(wa, k[0], w.L - k[1], G1 - .1, AT, o3, **K)
        for o in o3:
            g.fenster(wa, o, .32, frame=[(.25, 0), (.25, .1), (.05, .1), (0, .03)], cols=3, rows=3, bar=.10, holz='FrameWhite', mat=M, age=alt, ash=0)

    def pil(self, w, s, wd=1.15, p=.30, alt=.55):
        self.g.pilaster(w, s, wd, p, SB, G0, hb=.9, hc=1.85, mat=M, full=True, age=alt, ash=1.0)

    def saeule(self, w, s, d, alt=.6, r=.60):
        self.g.column((s, d), r, SB, G0, w=w, mat=M, hb=.6, hc=1.85, segs=20, full=True, trommel=1.25, age=alt, ash=1.0)

    def bau_unten(self):
        g = self.g
        ring = []

        def dazu(w, vor=()):
            ring.append((w, list(vor)))
        X, VS, ZO = 20.2, 1.93, 20.9        # Langhauswand, Vorsprung der Säulenvorbauten, Beginn der Ostrundung
        # ----- Ostrundung (+z), von links nach rechts gesehen: x von -X nach +X
        # Form und Tiefe nach der Befliegung (Attikakante je Meter): fast rechtwinklige Ecken, dann geschwungen vor
        halbe = [(20.2, ZO), (19.0, 21.5), (18.0, 21.95), (16.7, 22.7), (15.4, 24.0), (14.0, 25.5), (12.0, 27.1), (10.0, 28.4), (8.0, 29.3), (6.0, 30.25), (3.0, 30.9)]
        ost = weich([(-x, z) for x, z in halbe] + [(0, 31.05)] + halbe[::-1], 3)
        w = Wand(ost, True, .8)
        px, pz = np.array(ost).T
        bei = lambda x: s_bei(w, x, float(np.interp(x, px, pz)))
        ops, v = ([], [], []), []
        for x in (0, -8.7, 8.7, -14.4, 14.4):
            for L, o in zip(ops, self.achse(w, bei(x), 2.4 if abs(x) < 9 else 2.2, alt=.42)):
                L += o
        # Säulenpaare neben der Mittelachse, das Gebälk und die Attika kröpfen sich darüber vor
        self.pfeiler = [(bei(x), 2.5, 1.12) for x in (-4.3, 4.3)]
        for s, *_ in self.pfeiler:
            for q in (-.68, .68):
                self.saeule(w, s + q, .56, .42, .56)
            v.append((s, 2.6, 1.16))
            g.box(w, s - 1.25, s + 1.25, G1 - .1, AT, -.6, .67, M, faces='flr', age=.55, ash=0)
            g.box(w, s - 1.3, s + 1.3, AT, AT + .26, -1.2, .75, 'RoofCopper', faces='t', age=.35, ash=0)
        for x, b_ in ((-19.1, 1.1), (19.1, 1.1), (-16.5, 1.0), (16.5, 1.0), (-12.3, 1.0), (12.3, 1.0)):
            s = bei(x)
            self.pil(w, s, b_, .3)
            v.append((s, b_, .30))
        self.wand(w, *ops, alt=.42, k=(.29, .29))
        dazu(w, v)
        self.ost = w
        # ----- Langseiten mit Säulenportikus; Reihenfolge außen herum: Süd (+x) von Ost nach West, dann Front, dann Nord
        def seite(sx):
            zug = [((X, ZO), (X, 2.9), 2), ((X, 2.9), (X + VS, 2.9), 0), ((X + VS, 2.9), (X + VS, -11.0), 'p'), ((X + VS, -11.0), (X, -11.0), 0), ((X, -11.0), (X, -28.9), 2)]
            if sx < 0:
                zug = [((-b[0], b[1]), (-a[0], a[1]), n) for a, b, n in reversed(zug)]
            for a, b, n in zug:
                w = Wand([a, b])
                if n == 2:
                    o, v = ([], [], []), []
                    for i in range(2):
                        for L, q in zip(o, self.achse(w, w.L * (.265 + .485 * i), 2.3, alt=.5)):
                            L += q
                    for s in (.75, w.L / 2 - .7, w.L / 2 + .7, w.L - .75):
                        self.pil(w, s, 1.15, .3, .58)
                        v.append((s, 1.15, .3))
                    # Fallrohr zwischen den mittleren Pilastern, an der Attika wieder sichtbar
                    for ya, yb, d in ((1.3, G0 + .2, .12), (G1 + .7, AT - .5, -.33)):
                        x, z = w.xz(w.L / 2, d)
                        g.tube('CopperDark', [(x, ya, z), (x, yb, z)], .085, 7, age=.7, ash=0)
                    # an den Turmecken rechtwinklig, zur Ostrundung stumpf
                    e = [.45 if abs(q[1] + 28.9) < .1 else .29 if abs(q[1] - ZO) < .1 else 0 for q in (a, b)]
                    self.wand(w, *o, alt=.5, k=e)
                    dazu(w, v)
                elif n == 0:
                    for y0, y1 in ((-.3, 7.6), (7.6, G0 + .1)):
                        g.panel(w, 0, w.L, y0, y1, [], mat=M, age=.6, ash=1.0)
                    dazu(w)
                else:
                    # Portikus: vier Säulen in Paaren, Portal, Dreiecksgiebel
                    m, v = w.L / 2, []
                    o1 = Op(m, 2.3, .75, 5.95)
                    tuerblatt(g, w, o1, .7, 4.3, False, FA, .5)
                    haube(g, w, m, 6.55, 4.0, 'seg', .8, .3, .6, M, age=.6)
                    o2 = Op(m, 2.3, 9.05, 13.4, 'seg', rise=.7)
                    g.fenster(w, o2, .5, frame=FA, cols=3, rows=5, bar=.10, holz='FrameWhite', mat=M, age=.5, ash=0)
                    g.panel(w, 0, w.L, -.3, 8.2, [o1], mat=M, age=.5, ash=1.0)
                    g.panel(w, 0, w.L, 8.2, G0 + .1, [o2], mat=M, age=.5, ash=1.0)
                    for s in (1.1, 3.0, w.L - 3.0, w.L - 1.1):
                        self.saeule(w, s, .75, .62)
                    # ganze Giebelbreite verkröpft
                    v = [(2.05, 3.4, 1.35), (m, w.L - 7.5, 1.35), (w.L - 2.05, 3.4, 1.35)]
                    dazu(w, v)
                    e = m + .4
                    hh = 2.66
                    pth = [(m - e, PG - .15), (m, PG - .15 + hh), (m + e, PG - .15)]
                    g.sweep(M, pth, [(.75, -.4), (.75, 2.04), (.6, 2.09), (.45, 1.9), (.42, 1.62), (.2, 1.56), (0, 1.48), (0, -.2)], w=w, plane='v', caps=True, age=.7, ash=0)
                    V, N = w.map(np.array([m - e, m + e, m]), np.array([PG - .2, PG - .2, PG + hh]), np.full(3, 1.36), np.repeat([[0, 0, 1.0]], 3, 0))
                    g.add(M, V, N, np.array([[0, 0], [2 * e, 0], [e, hh]]), [(0, 1, 2)], age=.55, ash=1.0)
                    g.scheibe(w, m, PG + 1.0, [(.75, 1.36), (.7, 1.6), (.55, 1.6), (.45, 1.4)], 20, M, sq=(1.25, .8), age=.6, ash=0)
                    g.scheibe(w, m, PG + 1.0, [(.45, 1.4), (0, 1.41)], 20, 'Glass', sq=(1.25, .8), age=0, ash=0)
                    for q in (-1, 1):
                        A = [w.xz(m, 2.10), w.xz(m, -3.0)]
                        B = [w.xz(m + q * (e + .25), 2.10), w.xz(m + q * (e + .25), -3.0)]
                        g.dach('RoofCopper', [(A[0][0], PG + hh + .72, A[0][1]), (A[1][0], PG + hh + .72, A[1][1]), (B[1][0], PG + .62, B[1][1]), (B[0][0], PG + .62, B[0][1])], age=.4, ash=0)
                        # Unterseite des überstehenden Blechs
                        a_, b_ = (w.xz(m, .70), w.xz(m + q * (e + .25), .70)) if q > 0 else (w.xz(m + q * (e + .25), .70), w.xz(m, .70))
                        ya, yb = (PG + hh + .70, PG + .60) if q > 0 else (PG + .60, PG + hh + .70)
                        c_, d_ = (B[0], A[0]) if q > 0 else (A[0], B[0])
                        yc, yd = (PG + .60, PG + hh + .70) if q > 0 else (PG + hh + .70, PG + .60)
                        g.poly('RoofCopper', [(a_[0], ya, a_[1]), (b_[0], yb, b_[1]), (c_[0], yc, c_[1]), (d_[0], yd, d_[1])], n=(0, -1, 0), age=.4, ash=0)
                    # Stufen
                    for i in range(4):
                        g.box(w, m - 2.6 - .3 * i, m + 2.6 + .3 * i, -.5, .3 - .15 * i, 0, 1.6 + .35 * i, M, age=.6, ash=0)
        seite(1)
        # ----- Turmfront (-z): Seitenteile, geschweifte Übergänge mit Säulenpaaren, Mitte
        zf, zm = -28.9, -31.7
        halb = lambda s: weich([(s * 11.6, zf), (s * 10.4, zf - .25), (s * 9.2, -30.2), (s * 7.4, -31.2), (s * 5.6, zm + .02), (s * 4.9, zm)], 5)
        w = Wand([(X, zf), (11.6, zf)])
        o = self.achse(w, w.L / 2, 2.3, tuer=True, alt=.52)
        self.wand(w, *o, alt=.52, k=(.45, 0))
        for s in (.75, w.L - .75):
            self.pil(w, s, 1.15, .3, .6)
        dazu(w, [(.75, 1.15, .3), (w.L - .75, 1.15, .3)])

        def schweif(s):
            p = halb(s)
            w = Wand(p if s > 0 else p[::-1], True, .5)
            self.wand(w, alt=.45)
            v = []
            for x, z in ((s * 9.0, -30.35), (s * 6.7, -31.45)):
                q = s_bei(w, x, z)
                self.saeule(w, q, .72, .42, .62)
                v.append((q, 1.4, 1.35))
            dazu(w, v)
        schweif(1)
        w = Wand([(4.9, zm), (-4.9, zm)])
        m = w.L / 2
        o1 = Op(m, 3.4, .1, 6.85)
        tuerblatt(g, w, o1, .8, 3.65, True, [(.45, 0), (.45, .2), (.3, .26), (.2, .14), (.05, .12), (0, .04)], .5)
        # Gewände mit Volutenkonsolen, gerade Verdachungsstücke und dazwischen ein Segmentbogen über der Kartusche
        for q in (-1, 1):
            g.box(w, m + q * 3.0 - .42, m + q * 3.0 + .42, 1.0, 7.95, 0, .30, M, age=.55, ash=1.0)
            g.box(w, m + q * 3.0 - .24, m + q * 3.0 + .24, 1.3, 5.35, .30, .42, M, age=.5, ash=0)
            konsole(g, w, m + q * 3.0, 5.4, 7.95, .56, .72, M, age=.55)
            x0, x1 = sorted((m + q * 1.62, m + q * 3.62))
            g.sweep(M, [w.xz(x0, 0), w.xz(x0, .55), w.xz(x1, .55), w.xz(x1, 0)], [(-.12, 7.85), (0, 7.9), (.02, 8.1), (.16, 8.2), (.34, 8.28), (.36, 8.62), (.42, 8.72), (.20, 8.86), (-.55, 9.12)], age=.62, ash=0)
        g.box(w, m - 1.75, m + 1.75, 7.3, 8.0, 0, .34, M, age=.5, ash=0)
        a = np.linspace(-1.12, 1.12, 5 if lmlib.FLACH else 9 if lmlib.GROB else 19)
        pth = [(m + 2.0 * math.sin(b), 7.72 + 2.0 * math.cos(b)) for b in a]
        g.sweep(M, pth, [(.55, 0), (.55, .85), (.44, .92), (.34, .74), (.20, .66), (.14, .42), (0, .36), (0, 0)], w=w, plane='v', caps=True, age=.62, ash=0)
        x, z = w.xz(m, .36)
        g.fig('wappen', x, 7.35, z, w.yaw(m), 2.1)
        o2 = Op(m, 2.85, 10.95, 13.8, 'oval', n=24)
        g.fenster(w, o2, .5, frame=[(.55, 0), (.55, .2), (.4, .3), (.25, .16), (.06, .14), (0, .05)], mat=M, cols=3, rows=3, bar=.13, holz='FrameWhite', age=.42, ash=0)
        # halbrunde Verdachung mit eingerollten Enden über dem Rundfenster
        bog = [(m + 2.12 * math.cos(a), 12.55 + 2.12 * math.sin(a)) for a in np.linspace(math.pi, 0, 19)]
        g.sweep(M, bog, [(.34, 0), (.34, .42), (.24, .46), (.12, .30), (0, .22), (0, 0)], w=w, plane='v', caps=True, age=.55, ash=0)
        for q in (-1, 1):
            g.scheibe(w, m + q * 2.28, 12.42, [(.40, 0), (.40, .40), (.30, .46), (.22, .30), (.12, .42), (0, .46)], 14, M, age=.5, ash=0)
            g.scheibe(w, m + q * 2.28, 11.62, [(.20, 0), (.20, .22), (0, .30)], 9, M, sq=(.8, 2.0), age=.5, ash=0)
        g.panel(w, 0, w.L, -.3, 8.6, [o1], mat=M, age=.36, ash=1.0)
        g.panel(w, 0, w.L, 8.6, G0 + .1, [o2], mat=M, age=.36, ash=1.0)
        wa = Wand([w.xz(0, -.45), w.xz(w.L, -.45)])
        g.panel(wa, 0, wa.L, G1 - .1, AT, [], mat=M, age=.55, ash=1.0)
        g.box(wa, m - 2.7, m + 2.7, 21.1, 24.0, 0, .25, M, age=.45, ash=0)
        dazu(w)
        for i in range(4):
            g.box(w, m - 3.4 - .3 * i, m + 3.4 + .3 * i, -.5, .3 - .15 * i, 0, 1.4 + .35 * i, M, age=.6, ash=0)
        schweif(-1)
        w = Wand([(-11.6, zf), (-X, zf)])
        o = self.achse(w, w.L / 2, 2.3, tuer=True, alt=.55)
        self.wand(w, *o, alt=.55, k=(0, .45))
        for s in (.75, w.L - .75):
            self.pil(w, s, 1.15, .3, .6)
        dazu(w, [(.75, 1.15, .3), (w.L - .75, 1.15, .3)])
        seite(-1)
        # Untersicht der weit vorkragenden Gebälke über den frei stehenden Säulen, sonst sieht man von unten in den hohlen Dachraum
        for w, v in ring:
            for s, b_, d in v:
                if d > .5:
                    ss = np.linspace(s - b_ / 2 - .06, s + b_ / 2 + .06, 7 if w.glatt else 2)
                    g.poly(M, [(x, G0 + .01, z) for x, z in [w.xz(q, -.05) for q in ss] + [w.xz(q, d + .02) for q in ss[::-1]]], n=(0, -1, 0), age=.72, ash=0)
        # ----- umlaufende Gesimse
        zug = lambda b, p: sum((kropf(w, [(s, wd + b, d + p) for s, wd, d in v]) for w, v in ring), [])
        g.sweep(M, zug(.5, .1), [(.2, -1), (.2, .35), (.14, .45), (.0, .5), (0, 1.0), (.06, 1.05), (.12, 1.2), (.1, 1.36), (0, SO), (-.5, SO)], closed=True, age=.66, ash=0)
        # Gebälk: Architrav, Fries, Kranzgesims mit kräftigem Vorsprung, darüber Kupferabdeckung
        h = G0
        g.sweep(M, zug(.12, 0), [(a_ if a_ <= .2 else .2 + (a_ - .2) * .54, h + (b_ - h) * GH) for a_, b_ in ((0, h), (.05, h), (.05, h + .4), (.12, h + .44), (.12, h + .75), (.22, h + .86), (.2, h + .95), (.05, h + 1.0), (.05, h + 2.0), (.14, h + 2.1), (.2, h + 2.3), (.42, h + 2.36), (.42, h + 2.62), (1.0, h + 2.7),
                                 (1.0, h + 3.02), (1.08, h + 3.1), (1.22, h + 3.42), (1.24, h + 3.55), (1.1, h + 3.6))], closed=True, age=.66, ash=0)
        q = zug(.12, 0)
        g.sweep('RoofCopper', q, [(.76, h + 3.56 * GH), (.73, h + 3.64 * GH), (.22, h + 3.75), (-.27, h + 4.5)], closed=True, age=.32, ash=0)
        glatt = sum((kropf(w, [(s, wd + .12, d) for s, wd, d in v if d > 1]) for w, v in ring), [])
        g.sweep('RoofCopper', glatt, [(.03, h + 4.03), (-.5, G1 + .75)], closed=True, age=.32, ash=0)
        g0, g.grp = g.grp, 'nah'
        P = _clean(q, True)
        for a, b in zip(P, np.roll(P, -1, 0)):
            l = math.hypot(*(b - a))
            if l < .55:
                continue
            w = Wand([a, b])
            n = max(1, int(l / .62))
            for i in range(n):
                s = l * (i + .5) / n
                g.box(w, s - .17, s + .17, h + 2.4 * GH, h + 2.66 * GH, .26, .57, M, faces='flrb', age=.6, ash=0)
        g.grp = g0
        # Attika-Abschluss
        # Attikazug: Mauerflucht ohne die Portikusvorsprünge, um 0,45 m eingerückt
        lang = [p for p in _clean([p for w, v in ring for p in (kropf(w, self.pfeiler) if w is self.ost else w.teil(0, w.L, 0))], True) if abs(p[0]) < X + .1]
        innen = [p for p in _clean([p for w, v in ring for p in w.teil(0, w.L, 0)], True) if abs(p[0]) < X + .1]
        ein = lambda P: [(a - .45, b) for a, b in P]
        g.sweep(M, lang, ein([(.0, G1 - .1), (.10, G1 - .1), (.10, G1 + .66), (0, G1 + .72)]), closed=True, age=.62, ash=0)
        g.sweep(M, lang, ein([(0, AT - .8), (.08, AT - .75), (.12, AT - .5), (.34, AT - .4), (.34, AT - .12), (.4, AT)]), closed=True, age=.7, ash=0)
        g.sweep('RoofCopper', lang, ein([(.42, AT), (.38, AT + .08), (-.3, AT + .33)]), closed=True, age=.35, ash=0)
        g.sweep('RoofCopper', innen, ein([(.02, AT + .20), (-1.4, AT + .87)]), closed=True, age=.35, ash=0)
        for sx in (-1, 1):
            w = Wand([(X, 3.1), (X, -11.2)] if sx > 0 else [(-X, -11.2), (-X, 3.1)])
            wa = Wand([w.xz(0, -.45), w.xz(w.L, -.45)])
            g.panel(wa, 0, wa.L, G1 - .1, AT, [], mat=M, age=.55, ash=1.0)
        # ----- Dach: ebene Langseiten, an beiden Enden Kegel; ringsum läuft es flach zur Attika aus
        E = FIRST - NEIG * DR
        fw, fo = (0, FIRST, -11.0), (0, FIRST, 11.0)
        K = dict(age=.30, ash=0)
        for s in (-1, 1):
            g.dach('RoofCopper', [(s * DR, E, 11.0), (s * DR, E, -11.0), fw, fo], **K)
        n = 5 if lmlib.FLACH else 9 if lmlib.GROB else 14
        for f, tz, sz in ((fw, DR / 1.35, -1), (fo, DR, 1)):
            q = [(DR * math.cos(a), E, f[2] + sz * tz * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]
            for a, b in zip(q[:-1], q[1:]):
                g.dach('RoofCopper', [a, b, f], **K)
        rand = [(x, z) for x, z in einwaerts(innen, 1.7)]
        g.poly('RoofCopper', [(x, E - .02, z) for x, z in rand], n=(0, 1, 0), age=.35, ash=0)
        for x, z in ((-11.7, -13.6), (11.7, -13.6), (-12.7, -3.5), (12.6, -3.5), (-12.7, 7.2), (12.6, 7.4), (-9.2, 20.2), (9.2, 20.2)):
            gaube(g, x, z)
        tonnengaube(g, -.3, 23.4)
        g.kol([p for w, v in ring for p in (w.teil(0, w.L, .4)[:-1:4] if w.glatt else [w.xz(0, .4)])], -1, AT)

    # ----- Turm
    def turm(self):
        g = self.g
        c = TC
        K = dict(ash=0)

        def geschoss(a, b, y0, ys, yk, y1, r, rd, oeff, wolb, alt=.86, aus=1.0, sp=1.25):
            """Säulengeschoss: Achteck mit breiten Stirnseiten, Säulenpaare auf den Schrägen; y0 Fuß, ys Säulenfuß, yk Gebälk, y1 Oberkante.
            Über den Stirnseiten wölbt sich das Gebälk um wolb vor, der Schlussstein trägt es"""
            P = achteck(a, b, c)
            zug = []
            for i, w in enumerate(seiten(P)):
                m = w.L / 2
                if i % 2 == 0:
                    ops = oeff(w, m)
                    g.panel(w, 0, w.L, y0, yk + .1, ops, mat=M, age=alt, ash=1.0)
                    zug += bauch(w, wolb)
                    g.poly(M, [(x, yk + .01, z) for x, z in bauch(w, wolb + .04)], n=(0, -1, 0), age=alt, ash=0)
                else:
                    g.panel(w, 0, w.L, y0, yk + .1, [], mat=M, age=alt, ash=1.0)
                    v = []
                    for s in (m - sp, m + sp):
                        g.column((s, rd), r, ys, yk, w=w, mat=M, hb=r, hc=r * 2.7, segs=18, full=True, trommel=1.2, age=alt, ash=1.0)
                        g.sweep(M, [w.xz(s - r * 1.35, 0), w.xz(s - r * 1.35, rd + r * 1.35), w.xz(s + r * 1.35, rd + r * 1.35), w.xz(s + r * 1.35, 0)], [(.05, y0), (.05, y0 + .3), (0, y0 + .36), (0, ys - .2), (.06, ys - .12), (.04, ys), (-.3, ys + .01)], age=alt + .05, ash=0)
                    zug += kropf(w, [(m, 2 * sp + 2.5 * r, rd + r)])
            g.sweep(M, zug, profil_gebaelk(yk, y1, aus)[:-1], closed=True, age=alt + .06, ash=0)
            g.sweep('RoofCopper', zug, [(aus + .01, y1 - .02), (aus - .1, y1 + .06), (-.9, y1 + .62)], closed=True, age=.45, ash=0)
            return P
        # Sockel
        g.sweep(M, achteck(7.75, 4.4, c), [(.25, AT - .2), (.25, AT + .85), (.1, AT + .95), (.1, AT + 1.25), (.2, AT + 1.32), (0, AT + 1.4)], closed=True, age=.85, ash=0)

        def tor(w, m):
            o1, o2 = Op(m, 2.9, 26.5, 30.1), Op(m, 3.3, 31.3, 34.95, 'arch')
            g.fenster(w, o1, .5, frame=FA, mat=M, cols=2, rows=2, bar=.30, holz=M, age=.8, ash=0)
            g.fenster(w, o2, .8, frame=[(.4, 0), (.4, .18), (.25, .22), (.05, .1), (0, .04)], mat=M, cols=8, rows=8, bar=.05, age=.8, ash=0)
            g.box(w, m - 2.1, m + 2.1, 30.35, 30.65, 0, .5, M, age=.9, ash=0)
            g.balustrade(w, m - 1.65, m + 1.65, 31.3, 1.6, .3, d=-.1, step=.36, mat=M, age=.85)
            konsole(g, w, m, 36.55, 38.95, .6, .85, M, age=.9)
            for q in (-1, 1):
                feston(g, w, m + q * .4, m + q * 2.1, 38.0, .55, .13, .8)
            g.panel(w, m - 2.75, m + 2.75, 30.35, 38.0, [Op(m, 4.2, 30.35, 34.95, 'arch')], .10, M, age=.86, ash=1.0)
            g.rect(w, o2.a - .1, o2.b + .1, 30.1, 31.3, 0, M, age=.86, ash=1.0)
            for q in (-1, 1):
                g.box(w, m + q * 1.575 - .13, m + q * 1.575 + .13, 26.4, 30.4, -.5, 0, M, faces='flr', age=.86, ash=1.0)
            return [Op(m, 3.3, 26.5, 34.95, 'arch')]
        geschoss(7.2, 4.1, 25.6, 26.5, 38.95, 42.05, .68, .55, tor, .80, aus=1.05)
        # Uhrengeschoss mit Volutenanläufen an den Schrägen
        P = achteck(6.35, 3.7, c)
        for i, w in enumerate(seiten(P)):
            m = w.L / 2
            g.panel(w, 0, w.L, 42.0, 48.3, [], mat=M, age=.86, ash=1.0)
            if i % 2 == 0:
                zifferblatt(g, w, m, 45.95, 1.58, .3, 'TafelBlau', 'Gold', 'Porzellan', (0.0, 3.9))
                g.scheibe(w, m, 45.95, [(2.1, 0), (2.1, .3), (1.9, .42), (1.70, .3)], 32, M, age=.9, ash=0)
                for q in (-1, 1):
                    for y, rr in ((44.65, .55), (47.0, .45), (45.65, .35)):
                        g.scheibe(w, m + q * (2.65 if rr > .4 else 2.4), y, [(rr, 0), (rr, .5), (rr * .7, .5), (rr * .6, .3), (rr * .3, .5), (0, .55)], 12, M, age=.88, ash=0)
            else:
                g.sweep(M, [(m - 1.25, 0), (m - 1.25, 1), (m + 1.25, 1), (m + 1.25, 0)], [(.45, 42.2), (.42, 43.1), (.2, 44.1), (0, 45.1), (0, 47.1), (.1, 47.3)], w=w, age=.86, ash=1.0)
                g.scheibe(w, m, 46.0, [(.6, 1.0), (.5, 1.15), (.3, 1.1), (0, 1.2)], 12, M, sq=(1, 1.3), age=.8, ash=0)
        zug = sum((kropf(w, [(w.L / 2, 2.7, 1.0)] if i % 2 else []) for i, w in enumerate(seiten(P))), [])
        g.sweep(M, zug, profil_gebaelk(47.2, 48.4, .6)[:-1], closed=True, age=.92, ash=0)
        g.poly(M, [(x, 48.42, z) for x, z in achteck(6.95, 4.05, c)], n=(0, 1, 0), age=.8, ash=0)
        # Umgang: vor den Schrägen steinerne Postamente, vor den Uhren ein eisernes Geländer
        for i, w in enumerate(seiten(P)):
            m = w.L / 2
            if i % 2:
                g.poly(M, [(p[0], 48.43, p[1]) for p in (w.xz(m - 1.6, 0), w.xz(m - 1.6, 1.5), w.xz(m + 1.6, 1.5), w.xz(m + 1.6, 0))], n=(0, 1, 0), age=.8, ash=0)
                g.box(w, m - 1.38, m + 1.38, 48.4, 49.75, .72, 1.12, M, faces='flrtb', c=.04, age=.86, ash=1.0)
                for q in (-1, 1):
                    g.box(w, m + q * 1.20 - .18, m + q * 1.20 + .18, 48.4, 49.75, 0, .72, M, faces='flrt', age=.86, ash=1.0)
                g.sweep(M, [w.xz(m - 1.38, .70), w.xz(m - 1.38, 1.12), w.xz(m + 1.38, 1.12), w.xz(m + 1.38, .70)], [(.02, 49.62), (.08, 49.66), (.08, 49.80), (-.3, 49.84)], age=.9, ash=0)
                continue
            for y in (49.55, 49.25, 48.55):
                a, b = w.xz(-.1, .42), w.xz(w.L + .1, .42)
                g.tube('Frame', [(a[0], y, a[1]), (b[0], y, b[1])], .03, 4, age=0, ash=0)
            g0, g.grp = g.grp, 'nah'
            for s in np.arange(0, w.L + .05, .16):
                x, z = w.xz(s, .42)
                g.tube('Frame', [(x, 48.42, z), (x, 49.55, z)], .014, 4, age=0, ash=0)
            g.grp = g0

        # Glockengeschoss, nach allen Seiten offen
        def offen(w, m):
            o = Op(m, 2.55, 51.7, 57.2, 'arch')
            g.fenster(w, o, .9, frame=[(.35, 0), (.35, .16), (.22, .2), (.05, .1), (0, .04)], mat=M, glas=None, age=.84, ash=0)
            konsole(g, w, m, 58.2, 59.15, .5, .6, M, age=.9)
            for q in (-1, 1):
                feston(g, w, m + q * .3, m + q * 1.45, 58.85, .4, .10, .8)
            wi = Wand([w.xz(w.L - .5, -.9), w.xz(.5, -.9)])
            g.panel(wi, 0, wi.L, 48.4, 59.2, [Op(wi.L / 2, 2.53, 51.7, 57.2, 'arch')], mat=M, age=.8, ash=1.0)
            for y in (52.75, 52.35, 51.95):
                a, b = w.xz(m - 1.25, -.4), w.xz(m + 1.25, -.4)
                g.tube('Frame', [(a[0], y, a[1]), (b[0], y, b[1])], .035, 4, age=0, ash=0)
            return [o]
        geschoss(5.25, 2.9, 48.4, 50.3, 59.15, 61.95, .52, .42, offen, .55, aus=.85, sp=.95)
        for w in seiten(achteck(5.25, 2.9, c))[1::2]:       # Innenseite der Schrägen, durch die Schallöffnungen zu sehen
            wi = Wand([w.xz(w.L + .3, -.62), w.xz(-.3, -.62)])
            g.rect(wi, 0, wi.L, 48.4, 59.2, 0, M, age=.8, ash=1.0)
        g.poly(M, [(x, 59.12, z) for x, z in achteck(5.2, 2.9, c)], n=(0, -1, 0), age=.8, ash=0)
        # Aufsatz mit Rundöffnungen und geschweiftem Gesims, Steinhaube
        P = achteck(4.25, 2.5, c)
        g.sweep(M, P, [(1.35, 61.9), (1.35, 63.2), (1.22, 63.35), (.85, 63.6), (.50, 64.1), (.22, 64.8), (.02, 65.6)], closed=True, age=.9, ash=0)
        for i, w in enumerate(seiten(P)):
            m = w.L / 2
            g.panel(w, 0, w.L, 62.0, 67.9 if i % 2 == 0 else 67.4, [], mat=M, age=.88, ash=1.0)
            if i % 2 == 0:
                g.scheibe(w, m, 66.45, [(1.32, 0), (1.32, .3), (1.15, .38), (.98, .2), (.98, .02)], 24, M, sq=(.92, 1.16), age=.9, ash=0)
                g.scheibe(w, m, 66.45, [(.98, .02), (0, .021)], 24, 'Glass', sq=(.92, 1.16), age=0, ash=0)
                pth = [(m + q * 2.65, 67.6 + 1.30 * (.5 + .5 * math.cos(math.pi * min(1, abs(q) * 1.35)))) for q in np.linspace(-1, 1, 17)]
                g.sweep(M, pth, [(.45, -.2), (.45, .5), (.3, .56), (.2, .36), (0, .2), (0, 0)], w=w, plane='v', caps=True, age=.94, ash=0)
                ss = np.array([p[0] for p in pth])
                g.between(w, ss, np.full(17, 67.5), np.array([p[1] for p in pth]) + .02, .02, M, age=.88, ash=0)
                x, z = w.xz(m, .1)
                g.lathe('CopperGreen', (x, z), [(.2, 69.15), (.12, 69.3), (.3, 69.7), (.25, 70.1), (0, 70.4)], 8, age=.2, ash=0)
            else:
                g.pilaster(w, .4, .6, .2, 65.0, 67.35, hb=.3, hc=.5, mat=M, full=False, age=.9, ash=1.0)
                g.pilaster(w, w.L - .4, .6, .2, 65.0, 67.35, hb=.3, hc=.5, mat=M, full=False, age=.9, ash=1.0)
                g.sweep(M, [w.xz(-.2, 0), w.xz(-.2, .25), w.xz(w.L + .2, .25), w.xz(w.L + .2, 0)], [(0, 67.3), (.1, 67.4), (.3, 67.55), (.3, 67.75), (.36, 67.85), (-.5, 68.0)], age=.94, ash=0)
        H = weich([(4.35, 67.8), (4.32, 68.6), (4.25, 69.3), (4.0, 70.4), (3.6, 71.3), (3.2, 71.95), (2.65, 72.7), (2.1, 73.35)], 3)
        g.sweep(M, achteck(1.0, None, c), [(r - 1.0, y) for r, y in H], closed=True, age=.9, ash=1.0)
        # auf den Graten der Haube liegen flache Rippen
        if not lmlib.FLACH:
            f = 1 / math.cos(math.pi / 8)
            for k in range(8):
                b = math.pi / 8 + k * math.pi / 4
                g.tube(M, [(c[0] + (r * f - .06) * math.cos(b), y, c[1] + (r * f - .06) * math.sin(b)) for r, y in (H[::3] if lmlib.GROB else H)], .17, 6, age=.92, ash=0)
        # Kupferspitze, Kugel, Kreuz
        kp = weich([(2.1, 73.3), (2.05, 73.6), (1.5, 74.1), (1.15, 74.8), (1.12, 75.4), (1.55, 76.0), (1.9, 76.7), (1.9, 77.4), (1.6, 78.1), (1.12, 78.8), (.92, 79.6), (.78, 81.2), (.64, 82.6)], 3)
        g.sweep('CopperGreen', achteck(1.0, None, c), [(r - 1.0, y) for r, y in kp] + [(-.1, 82.7), (-.06, 82.85), (-.06, 83.15), (-.5, 83.35), (-.65, 83.9)], closed=True, age=.16, ash=0)
        G = dict(age=0, ash=0)
        g.lathe('Gold', c, [(.34, 83.85), (.38, 84.15), (.24, 84.45)] + [(.72 * math.cos(t), 85.3 + .72 * math.sin(t)) for t in np.linspace(-1.1, 1.3, 11)] + [(.16, 86.05), (.2, 86.2), (.1, 86.35)], 20, **G)
        w = Wand([(c[0] + 1.3, c[1] - .07), (c[0] - 1.3, c[1] - .07)])
        g.box(w, 1.2, 1.4, 86.2, 90.05, -.14, 0, 'Gold', faces='flrtb', **G)
        g.box(w, .2, 2.4, 88.8, 89.0, -.14, 0, 'Gold', faces='flrtb', **G)
        wr = Wand([(c[0] - 1.3, c[1] + .07), (c[0] + 1.3, c[1] + .07)])
        g.box(wr, 1.2, 1.4, 86.2, 90.05, -.01, 0, 'Gold', faces='f', **G)
        g.box(wr, .2, 2.4, 88.8, 89.0, -.01, 0, 'Gold', faces='f', **G)
        g.kol(achteck(7.6, 4.3, c), AT, 48.4)
        g.kol(achteck(5.4, 3.0, c), 48.4, 73)

    def bau(self):
        self.bau_unten()
        self.turm()
        return self.g


def strahler():
    um = [(-19, 20), (-10, 28), (0, 30), (10, 28), (19, 20), (20.2, 3), (23.3, -4), (20.2, -12), (20.2, -28.9), (0, -32), (-20.2, -28.9), (-20.2, -12), (-23.3, -4), (-20.2, 3)]
    L = strahlerring(um, 11.0, 9.0, .5, 7000.0, 2.8)
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        for r, y, e in ((10.5, 26.2, 900.0), (8.4, 42.6, 420.0), (6.7, 48.8, 260.0), (6.4, 62.3, 260.0)):
            L.append(((TC[0] + r * math.cos(a), y, TC[1] + r * math.sin(a)), e))
    return L


def bau():
    return Kirche().bau()
