"""Keppschloss in Hosterwitz (Umbau um 1850, Tudorgotik): zwei lange Trakte mit Spitzbogenfenstern, drei Zinnentürme, Altan, dunkles Staffelgeschoss von 2006.
Rahmen: +z blickt nach Südwesten zur Elbe. Grundriss aus dem Stadtmodell, Dach- und Turmhöhen aus DOM1, Achsen und Geschosse aus zwei Fotos der Gartenseite.
Brunnen in der Schleife der Vorfahrt nach dem DOM1. Angenommen: Rückseite und Schmalseiten"""
from pillib import *

INFO = info('kp_schloss.glb', 'Keppschloss Hosterwitz', x=9193.0, z=3586.0, yaw=-45.0, boden=20.6, flut=.35)
YG, YS, YB = 19.2, 21.0, 25.42                                   # Wandfuß, Sockel, Gurt über dem Erdgeschoss
YP, YA = 29.95, 32.62                                            # Brüstung der Trakte, Dach des Staffelgeschosses
PUTZ, STEIN, TAFEL = 'PiKepp', 'PiSandGrau', 'PiTafel'
M = dict(age=.4, ash=0)


class Spitz(Op):
    """Spitzbogen aus zwei Kreisbogen über der Kämpferlinie y1; flache Stiche ergeben den Tudorbogen"""

    def __init__(self, c, w, y0, y1, rise):
        super().__init__(c, w, y0, y1, 'kiel', rise, 10)
        h = w / 2
        self.R = (h * h + rise * rise) / (2 * h) if rise >= h else None

    def hi(self, s):
        h = self.w / 2
        x = np.minimum(h, np.abs(np.asarray(s, float) - self.c))
        if self.R is None:                                       # Tudorbogen: Viertelkreis, dann gerade zum Scheitel
            q = x / h
            return self.y1 + self.rise * (.55 * np.sqrt(np.maximum(0, 1 - q * q)) + .45 * (1 - q))
        return self.y1 + np.sqrt(np.maximum(0, self.R ** 2 - (x + self.R - h) ** 2))

    def half(self, y):
        x = np.linspace(0, self.w / 2, 41)
        v = self.hi(self.c + x)
        return float(np.interp(-y, -v, x)) if y > self.y1 else self.w / 2


def einsatz(g, w, o, br=.13, dep=.20, cols=2, rows=4, d=0.0, holz='PiRahmenHell', stolz=.05):
    g.fenster(w, o, dep, d=d, frame=[(br, 0), (br, stolz), (br * .4, stolz), (0, 0)], mat=STEIN, glas='GlasHaus', holz=holz, cols=cols, rows=rows, bar=.04, rahmen=.055, sill=False, **M)
    return o


def spitz(g, w, s, d=0.0):
    return einsatz(g, w, Spitz(s, .98, 25.66, 26.85, 1.02), d=d)


def tudor(g, w, s, tuer=False, d=0.0, br=.86):
    return einsatz(g, w, Spitz(s, br, 20.98 if tuer else 22.15, 23.62, .36), rows=5 if tuer else 3, d=d)


def eckig(g, w, s, br, y0, y1, hut=True, cols=2, rows=2, d=0.0):
    """Rechteckfenster mit abgewinkelter Wasserschlagleiste darüber"""
    o = einsatz(g, w, Op(s, br, y0, y1), cols=cols, rows=rows, d=d)
    if hut:
        b, y = br / 2 + .30, y1 + .26
        P = [(s - b - .16, y - .42), (s - b, y - .42), (s - b, y), (s - .28, y), (s - .28, y + .20), (s + .28, y + .20), (s + .28, y), (s + b, y), (s + b, y - .42), (s + b + .16, y - .42)]
        g.sweep(STEIN, P[2:-2:5] if lmlib.FLACH else P, [(0, 0), (0, .13), (.05, .15), (.13, .02), (.13, 0)], w=w, plane='v', smooth=False, base=d, **M)
    return o


def masswerk(g, w, s, br, y0, y1, n):
    """Turmfenster: n schmale Bogenlichter mit Vierpasszwickeln in rechteckigem Sandsteinrahmen"""
    o = Op(s, br, y0, y1)
    if lmlib.FLACH:
        return einsatz(g, w, o)
    g.fenster(w, o, .12, frame=[(.12, 0), (.12, .06), (.05, .06), (0, .02)], mat=STEIN, glas=None, holz=None, sill=False, **M)
    b = br / n
    L = [Spitz(s - br / 2 + b * (i + .5), b * .66, y0 + .10, y1 - .52, b * .42) for i in range(n)]
    for q in L:
        g.fenster(w, q, .16, d=-.12, frame=None, mat=STEIN, glas='GlasHaus', holz=None, sill=False, **M)
    g.panel(w, o.a, o.b, y0, y1, L, -.12, STEIN, **M)
    if not lmlib.GROB:
        for q in L:
            for u in (-.13, .13):                                # Zwickelaugen
                g.scheibe(w, q.c + u, y1 - .17, [(.055, -.115), (0, -.115)], 6, 'GlasHaus', **N0)
            g.box(w, q.a, q.b, y0 + .95, y0 + .99, -.26, -.22, 'PiRahmenHell', faces='ftb', **N0)
    return o


def bogenfries(g, w, s0, s1, y, h=.30, t=.46):
    """Bogenfries aus flachem Putz unter dem Gesims: ein Streifen mit gebogter Unterkante"""
    if lmlib.GROB or s1 - s0 < 1:
        return
    n = max(1, round((s1 - s0) / t))
    s = np.linspace(s0, s1, 6 * n + 1)
    f = np.abs(np.sin(np.pi * (s - s0) * n / (s1 - s0)))
    g.between(w, s, y - h + .24 * f, np.full(len(s), y), .035, PUTZ, age=.45, ash=0)


def klotz(g, w, s0, s1, y0, y1, d0, d1):
    """rundum geschlossener Zinnenstein mit vorstehender Deckplatte"""
    P = [w.xz(s0, d1), w.xz(s1, d1), w.xz(s1, d0), w.xz(s0, d0)]
    if lmlib.GROB:                                               # kleine Profile fallen in den fernen Stufen weg, die Zinnen sollen bleiben
        for a, b in zip(P, P[1:] + P[:1]):
            v = Wand([a, b])
            g.rect(v, 0, v.L, y0, y1, 0, STEIN, **M)
    else:
        g.sweep(STEIN, P, [(0, y0), (0, y1 - .07), (.04, y1 - .06), (.04, y1)], closed=True, smooth=False, **M)
    q = 0 if lmlib.GROB else .04
    g.poly(STEIN, [(x, y1, z) for x, z in (w.xz(s0 - q, d1 + q), w.xz(s1 + q, d1 + q), w.xz(s1 + q, d0 - q), w.xz(s0 - q, d0 - q))], n=(0, 1, 0), **M)


def zinnen(g, P, y, hoch=1.35, ecke=.70, spitze=.85, n=None):
    """Gesims, Brüstung, Zinnen und höhere Eckpfeiler um einen Turm. P = geschlossener Grundriss, y = Gesims, hoch = Oberkante der Zinnen darüber"""
    k = y + hoch - .42
    g.sweep(STEIN, P, [(0, y - .30), (.07, y - .26), (.07, y - .16), (.24, y - .02), (.28, y), (.28, y + .10), (.06, y + .22), (.06, k - .10), (.12, k - .08), (.12, k), (-.32, k), (-.32, y + .1)], closed=True, smooth=False, age=.55, ash=0)
    g.poly('PiZinkGrau', [(x, y + .12, z) for x, z in P], n=(0, 1, 0), **N0)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        w = Wand([a, b])
        m = n or max(2, round((w.L - ecke) / 1.02))
        t = (w.L - ecke) / m
        for j in range(m):
            s = ecke / 2 + t * (j + .5)
            klotz(g, w, s - t * .29, s + t * .29, k, k + .42, -.30, .10)
        x, z = a
        q = ecke / 2
        E = [(x - q, z + q), (x + q, z + q), (x + q, z - q), (x - q, z - q)]
        o = k + .42 + spitze
        g.sweep(STEIN, E, [(-.02, y + .10), (-.02, o - .62), (.05, o - .56), (.05, o - .48), (-.03, o - .44), (-.03, o - .10), (.03, o - .08), (.03, o)], closed=True, smooth=False, age=.55, ash=0)
        g.poly(STEIN, [(u, o, v) for u, v in E], n=(0, 1, 0), **M)


def mauer(g, a, b, ops, y0, y1, sockel=True, gurt=True, d=0.0, nut=True):
    w = Wand([a, b])
    lochwand(g, w, 0, w.L, y0, y1, ops, mat=PUTZ, age=.3, ash=0)
    if sockel and y0 < YS:
        k = [0] + [q for o in sorted([o for o in ops if o.y0 < YS], key=lambda o: o.a) for q in (o.a - .14, o.b + .14)] + [w.L]
        for u, v in zip(k[::2], k[1::2]):
            g.sweep('PiStein', [(u, 0), (v, 0)], [(.07, y0), (.07, YS - .05), (0, YS)], w=w, age=.6, ash=.2)
        if gurt:
            g.sweep(STEIN, [(0, 0), (w.L, 0)], [(0, YB - .16), (.05, YB - .13), (.14, YB - .02), (.14, YB + .03), (0, YB + .14)], w=w, **M)
        if nut:
            nuten(g, w, .1, w.L - .1, YS + .1, YB - .5, ops=[o for o in ops if o.y0 < 24], rand=.16, h=.46, br=.03, mat='PiSandGrau')
    return w


def trakt(g, x0, x1, z, S, m, vor):
    """Langer Trakt: fünf Spitzbogenfenster, darunter Tudorfenster, in der Mitte ein flacher Risalit mit Strebepfeilern und eigenem Zinnenstück"""
    w = Wand([(x0, z), (x1, z)])
    k = S[m] - x0
    ops = [spitz(g, w, s - x0) for i, s in enumerate(S) if i != m] + [tudor(g, w, s - x0) for i, s in enumerate(S) if i != m]
    lochwand(g, w, 0, w.L, YG, YP - .2, ops, mat=PUTZ, age=.3, ash=0)
    g.sweep('PiStein', [(0, 0), (w.L, 0)], [(.07, YG), (.07, YS - .05), (0, YS)], w=w, age=.6, ash=.2)
    g.sweep(STEIN, [(0, 0), (w.L, 0)], [(0, YB - .16), (.05, YB - .13), (.14, YB - .02), (.14, YB + .03), (0, YB + .14)], w=w, **M)
    nuten(g, w, .1, w.L - .1, YS + .1, YB - .5, ops=[o for o in ops if o.y0 < 24], rand=.16, h=.46, br=.03, mat='PiSandGrau')
    g.sweep(STEIN, [(0, 0), (w.L, 0)], [(0, YP - .62), (.05, YP - .58), (.18, YP - .44), (.18, YP - .36), (.03, YP - .28), (.03, YP - .06), (.10, YP - .04), (.10, YP + .04), (-.3, YP + .06)], w=w, **M)
    for a, b in ((.1, k - 1.05), (k + 1.05, w.L - .1)):
        bogenfries(g, w, a, b, YP - .62)
    # Risalit
    r = Wand([(S[m] - 1.02, z + vor), (S[m] + 1.02, z + vor)])
    o = [spitz(g, r, 1.02), tudor(g, r, 1.02, True, br=1.0)]
    lochwand(g, r, 0, r.L, YG, YP + .1, o, mat=PUTZ, age=.3, ash=0)
    for q in (0, r.L):
        s0 = q - (.30 if q else 0)
        for y0, y1, t in ((YG, 25.2, .22), (25.2, YP - .1, .14)):
            g.box(r, s0, s0 + .30, y0, y1, -vor, t, STEIN, faces='flrt', **M)
        klotz(g, r, s0, s0 + .30, YP - .1, YP + 1.17, -.22, .14)
    g.sweep(STEIN, [(.3, 0), (r.L - .3, 0)], [(0, YP - .42), (.12, YP - .32), (.12, YP - .22), (.04, YP - .14), (.04, YP + .28), (-.22, YP + .28), (-.22, YP)], w=r, **M)
    for j in range(3):
        s = r.L / 2 + (j - 1) * .52
        klotz(g, r, s - .15, s + .15, YP + .28, YP + .62, -.22, .05)
    if not lmlib.GROB:
        for y in (YB - .95, YP - .98):                           # Reihen kleiner Blendfelder
            for j in range(6):
                s = .42 + j * (r.L - .84) / 5
                g.box(r, s - .085, s + .085, y, y + .42, 0, .03, STEIN, faces='flrt', **M)
    # Staffelgeschoss
    t = Wand([(x0, z - .95), (x1, z - .95)])
    F = [einsatz_t(g, t, s - x0) for s in S]
    lochwand(g, t, 0, t.L, YP - .3, YA - .1, F, mat=TAFEL, age=.2, ash=0)
    g.sweep('BlechDunkel', [(0, 0), (t.L, 0)], [(0, YA - .14), (.05, YA - .12), (.05, YA + .02), (-.3, YA + .04)], w=t, **N0)
    g.poly('PiZinkGrau', [(x0, YP + .02, z), (x1, YP + .02, z), (x1, YP + .02, z - .95), (x0, YP + .02, z - .95)], n=(0, 1, 0), **N0)


def einsatz_t(g, w, s):
    o = Op(s, 1.04, YP + .12, 31.75)
    g.fenster(w, o, .10, frame=[(.05, 0), (.05, .03), (0, .03)], mat='PiZink', glas='GlasHaus', holz='PiZink', cols=1, rows=1, rahmen=.04, sill=False, **N0)
    return o


def altan(g):
    """Zweigeschossiger Erker am linken Turm mit Maßwerkbrüstung"""
    P = [(-16.15, 1.7), (-16.15, 2.55), (-15.2, 3.75), (-13.3, 3.75), (-12.35, 2.55), (-12.35, 1.7)]
    for a, b in zip(P[:-1], P[1:]):                              # jede Seite eigene Wand, damit die Kanten scharf bleiben
        w = Wand([a, b])
        ops = []
        if w.L > 1:
            n = 1 if w.L < 1.7 else 2
            ops.append(einsatz(g, w, Op(w.L / 2, w.L - .46, 25.95, 28.25), br=.10, cols=n, rows=1))
            for j in range(n):
                v = (w.L - .50) / n
                ops.append(einsatz(g, w, Spitz(w.L / 2 + (j - (n - 1) / 2) * (v + .02), v - .14, 21.75, 23.45, .42), br=.07, cols=1, rows=2))
        lochwand(g, w, 0, w.L, YG, 29.4, ops, mat=STEIN, **M)
        n = max(1, int(w.L / .55))
        for j in range(0 if lmlib.GROB else n):                  # Maßwerk der Brüstung als vertiefte Vierpässe
            u = w.L * (j + .5) / n
            g.scheibe(w, u, 29.99, [(.21, .12), (.19, .145), (.15, .125), (0, .125)], 8, STEIN, **M)
            g.scheibe(w, u, 29.99, [(.09, .13), (0, .13)], 6, 'BlechDunkel', **N0)
    g.sweep('PiStein', P, [(.07, YG), (.07, YS + .2), (0, YS + .26)], age=.6, ash=.2)
    for y in (24.35, YB + .1):
        g.sweep(STEIN, P, [(0, y - .14), (.10, y - .02), (.10, y + .04), (0, y + .12)], **M)
    g.sweep(STEIN, P, [(0, 28.95), (.10, 29.10), (.26, 29.32), (.28, 29.42), (.28, 29.52), (0, 29.56)], **M)
    g.sweep('PiSandGrau', P, [(.18, 29.52), (.18, 29.64), (.12, 29.66), (.12, 30.32), (.18, 30.34), (.18, 30.46), (-.06, 30.46), (-.06, 29.5)], smooth=False, **M)
    g.poly('PiZinkGrau', [(x, 29.54, z) for x, z in P], n=(0, 1, 0), **N0)
    g.kol(P, YG, 30.4)


def portal(g, w, c, z):
    """Tudorportal zwischen zwei Fialen, darüber zwei Reihen Blendmaßwerk"""
    r = Wand([(c - 1.55, z + .35), (c + 1.55, z + .35)])
    o = Spitz(1.55, 1.95, 20.80, 22.95, .72)
    g.fenster(r, o, .30, frame=[(.20, 0), (.20, .07), (.10, .09), (0, -.12)], mat=STEIN, glas='GlasHaus', holz='PiRahmenHell', cols=4, rows=4, bar=.05, rahmen=.08, sill=False, **M)
    lochwand(g, r, 0, r.L, YG, 25.15, [o], mat=STEIN, **M)
    for a, b in (((c - 1.55, z), (c - 1.55, z + .35)), ((c + 1.55, z + .35), (c + 1.55, z))):
        g.rect(Wand([a, b]), 0, .35, YG, 25.15, 0, STEIN, **M)
    g.sweep(STEIN, [(c - 1.55, z), (c - 1.55, z + .35), (c + 1.55, z + .35), (c + 1.55, z)], [(0, 25.08), (.08, 25.14), (.08, 25.24), (-.35, 25.40)], **M)
    for q in (.02, r.L - .34):
        g.box(r, q, q + .32, YG, 25.3, 0, .20, STEIN, faces='flr', **M)
        x, zz = r.xz(q + .16, .04)
        g.lathe(STEIN, (x, zz), [(.25, 25.28), (.25, 25.40), (.17, 25.44), (.03, 26.15), (0, 26.2)], 4 if lmlib.GROB else 8, **M)
    if not lmlib.GROB:
        for y, h, n in ((23.98, .34, 9), (24.46, .46, 7)):
            for j in range(n):
                s = .52 + j * (r.L - 1.04) / (n - 1)
                g.box(r, s - .10, s + .10, y, y + h, 0, .035, STEIN, faces='flrt', **M)
    for i in range(3):
        g.box(r, .1 - .25 * i, r.L - .1 + .25 * i, YG, 20.78 - .14 * i, 0, .55 + .32 * i, 'PiStein', faces='flrt', age=.6, ash=0)


def turm_(g, x0, x1, z0, z1, y, vorn, seiten=None, links=None, hinten=None, yg=YG, **k):
    """Turm mit Putzwänden; vorn, seiten und hinten bauen die Öffnungen einer Seite und geben sie zurück"""
    P = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    for i, f in enumerate((vorn, seiten, hinten, links or seiten)):
        w = Wand([P[i], P[(i + 1) % 4]])
        mauer(g, P[i], P[(i + 1) % 4], f(w) if f else [], yg, y - .25, sockel=yg == YG, gurt=yg == YG)
        bogenfries(g, w, .15, w.L - .15, y - .32)
    zinnen(g, P, y, **k)


def brunnen(g, x, z):
    D = 8 if lmlib.GROB else 20
    g.lathe('PiSandGrau', (x, z), [(1.95, 18.25), (1.95, 18.87), (2.05, 18.93), (2.05, 19.05), (1.75, 19.07), (1.72, 18.80), (0, 18.80)], D, age=.6, ash=0)
    g.lathe('BlechDunkel', (x, z), [(.32, 18.75), (.30, 19.15), (.18, 19.30), (.18, 19.60), (.95, 19.87), (1.02, 19.99), (.90, 19.97), (.16, 19.80), (.13, 20.35), (.52, 20.57), (.58, 20.67), (.48, 20.65), (.08, 20.55), (.05, 20.85), (0, 20.87)], D, **N0)


def bau():
    g = Geo()
    # Gartenseite
    trakt(g, -11.4, 1.8, -.8, [-9.4, -7.05, -4.7, -2.35, 0.0], 2, .32)
    trakt(g, 6.4, 23.1, .5, [8.75, 11.75, 14.75, 17.75, 20.75], 2, .42)
    # linker Turm, dahinter das Haus mit Satteldach
    def rund(w):
        o = Op(w.L / 2, 1.12, 33.95, 35.07, 'oval')
        g.fenster(w, o, .10, frame=[(.11, 0), (.11, .05), (0, .02)], mat=STEIN, glas=STEIN, holz=None, sill=False, **M)
        if not lmlib.FLACH:
            for u, v in ((-.20, 0), (.20, 0), (0, -.20), (0, .20), (0, 0)):
                g.scheibe(w, w.L / 2 + u, 34.51 + v, [(.19, -.065 - .002 * (u == 0)), (0, -.065 - .002 * (u == 0))], 6 if lmlib.GROB else 10, 'GlasHaus', **N0)
        return o
    turm_(g, -17.2, -11.4, -4.1, 1.7, 40.30, lambda w: [masswerk(g, w, w.L / 2, 2.15, 37.25, 38.95, 4), rund(w), eckig(g, w, w.L / 2 - .05, 1.75, 30.05, 31.85, cols=2, rows=2)],
          lambda w: [masswerk(g, w, w.L / 2, 2.15, 37.25, 38.95, 4), rund(w)], links=lambda w: [masswerk(g, w, w.L / 2, 2.15, 37.25, 38.95, 4), rund(w), eckig(g, w, w.L / 2, 1.05, 30.2, 31.85), spitz(g, w, w.L / 2), tudor(g, w, w.L / 2)], n=6, ecke=.78)
    altan(g)
    for a, b in (((-17.1, -11.5), (-17.1, -4.1)), ((-12.2, -11.5), (-17.1, -11.5))):
        w = Wand([a, b])
        S = (1.7, 5.4) if w.L > 5 else (1.4, 3.5)
        mauer(g, a, b, [o for s in S for o in (eckig(g, w, s, .95, 29.7, 31.3, False), eckig(g, w, s, .95, 26.0, 27.8, False, rows=3), tudor(g, w, s))], YG, 33.4)
    f = (-14.65, 35.6)
    for q, x in ((-1, -17.4), (1, -11.9)):
        g.dach('PiSchiefer', [(x, 33.3, -4.1), (f[0], f[1], -4.1), (f[0], f[1], -11.75), (x, 33.3, -11.75)], age=.35, ash=0)
    g.poly(PUTZ, [(-17.1, 33.4, -11.5), (-12.2, 33.4, -11.5), (f[0], 35.5, -11.5)], n=(0, 0, -1), age=.3, ash=0)
    P = [(-18.6, -8.0), (-16.9, -8.0), (-16.9, -11.1), (-18.6, -11.1)]
    for i in range(4):
        w = Wand([P[i - 1], P[i]])
        g.rect(w, 0, w.L, YG, 24.2, 0, PUTZ, age=.3, ash=0)
    g.sweep('PiZinkGrau', P, [(0, 24.1), (.10, 24.12), (.10, 24.24), (-.8, 24.70)], closed=True, **N0)
    # mittlerer Turm mit Portal
    def mitte(w):
        c = w.L / 2
        o = eckig(g, w, c, 1.75, 25.75, 28.35, cols=4, rows=4)
        return [masswerk(g, w, c, 1.65, 33.85, 35.65, 3), eckig(g, w, c, .85, 30.05, 31.65, False, rows=3), o]
    turm_(g, 1.8, 6.4, -3.0, 1.0, 37.0, mitte, lambda w: [masswerk(g, w, w.L / 2, 1.65, 33.85, 35.65, 3)], n=5, ecke=.72)
    portal(g, None, 4.1, 1.0)
    # rechter Kopfbau mit Turm
    def kopf(w):
        S = (w.L / 2 - 1.27, w.L / 2 + 1.27)
        return [q for s in S for q in (eckig(g, w, s, .95, 30.05, 31.7), spitz(g, w, s), tudor(g, w, s))]
    turm_(g, 23.1, 30.8, -3.9, 4.1, 33.05, kopf, kopf, links=lambda w: [], hinten=lambda w: [], n=8, ecke=.70, spitze=.80)
    turm_(g, 23.6, 27.4, -6.6, -2.9, 40.45, lambda w: [masswerk(g, w, w.L / 2, 1.6, 37.3, 39.05, 3)], lambda w: [masswerk(g, w, w.L / 2, 1.6, 37.3, 39.05, 3)], hinten=lambda w: [masswerk(g, w, w.L / 2, 1.6, 37.3, 39.05, 3), eckig(g, w, w.L / 2, .8, 30.1, 31.7, False), eckig(g, w, w.L / 2, .8, 26.2, 28.0, False)], n=4, ecke=.66)
    # Rückseite: beide Trakte, Treppenhaus
    for a, b, S in (((1.6, -13.5), (-12.2, -13.5), [1.5, 4.2, 6.9, 9.6, 12.3]), ((23.6, -9.9), (7.2, -9.9), [1.6, 4.9, 8.2, 11.5, 14.8]), ((24.4, -6.6), (24.4, -9.9), [])):
        w = Wand([a, b])
        mauer(g, a, b, [o for s in S for o in (eckig(g, w, s, 1.0, 26.0, 27.9, False, rows=3), tudor(g, w, s))], YG, YP - .1)
        g.sweep(STEIN, [(0, 0), (w.L, 0)], [(0, YP - .42), (.16, YP - .28), (.16, YP - .18), (.05, YP - .1), (.05, YP + .02), (-.3, YP + .04)], w=w, **M)
        t = Wand([w.xz(0, -.9), w.xz(w.L, -.9)])
        lochwand(g, t, 0, t.L, YP - .3, YA - .1, [einsatz_t(g, t, s) for s in S], mat=TAFEL, age=.2, ash=0)
        g.sweep('BlechDunkel', [(0, 0), (t.L, 0)], [(0, YA - .14), (.05, YA - .12), (.05, YA + .02), (-.3, YA + .04)], w=t, **N0)
        g.poly('PiZinkGrau', [(x, YP + .02, z) for x, z in (w.xz(0), w.xz(w.L), w.xz(w.L, -.9), w.xz(0, -.9))], n=(0, 1, 0), **N0)
    mauer(g, (23.6, -9.9), (24.4, -9.9), [], YG, YP + .02)
    mauer(g, (-12.2, -13.5), (-12.2, -11.5), [], YG, YP + .02)
    for a, b in (((7.2, -9.9), (7.2, -12.6)), ((7.2, -12.6), (1.6, -12.6))):
        w = Wand([a, b])
        mauer(g, a, b, [o for s in ((1.5, 4.1) if w.L > 3 else ()) for o in (eckig(g, w, s, .95, 27.8, 29.6, False), eckig(g, w, s, .95, 23.9, 25.0, False))], YG, 33.1, gurt=False)
        g.sweep(STEIN, [a, b], [(0, 32.95), (.12, 33.05), (.12, 33.2), (-.3, 33.22)], **M)
    mauer(g, (1.6, -12.6), (1.6, -13.5), [], YG, YP + .02)
    g.poly('PiZinkGrau', [(1.6, 33.15, -9.0), (7.2, 33.15, -9.0), (7.2, 33.15, -12.6), (1.6, 33.15, -12.6)], n=(0, 1, 0), **N0)
    g.rect(Wand([(1.6, -9.0), (7.2, -9.0)]), 0, 5.6, YA - .1, 33.15, 0, TAFEL, **M)
    for R in ([(-12.2, -1.75), (1.8, -1.75), (1.8, -12.6), (-12.2, -12.6)], [(1.8, -.45), (23.6, -.45), (23.6, -9.0), (1.8, -9.0)]):
        g.poly('PiZinkGrau', [(x, YA + .02, z) for x, z in R], n=(0, 1, 0), **N0)
    for x, z, r, y in ((12.6, -4.0, .20, 33.9), (6.9, -5.5, .42, 34.2)):
        if r < .3:
            g.lathe('PiZink', (x, z), [(r, YA), (r, y - .25), (r + .07, y - .22), (r + .07, y), (0, y + .1)], 6 if lmlib.GROB else 10, **N0)
        else:
            K = [(x - r, z + r), (x + r, z + r), (x + r, z - r), (x - r, z - r)]
            g.sweep(PUTZ, K, [(0, YA), (0, y - .1), (.05, y - .08), (.05, y), (-.1, y + .01)], closed=True, smooth=False, **M)
            g.poly('BlechDunkel', [(a, y + .01, b) for a, b in K], n=(0, 1, 0), **N0)
    brunnen(g, 4.6, 23.6)
    for K in ([(-17.2, 1.7), (-11.4, 1.7), (-11.4, -13.5), (-17.2, -13.5)], [(-11.4, -.6), (1.8, -.6), (1.8, -13.5), (-11.4, -13.5)], [(1.8, 1.35), (6.4, 1.35), (6.4, -12.6), (1.8, -12.6)], [(6.4, .8), (23.1, .8), (23.1, -9.9), (6.4, -9.9)], [(23.1, 4.1), (30.8, 4.1), (30.8, -6.6), (23.1, -6.6)]):
        g.kol(K, YG, YA)
    t = np.linspace(0, 2 * math.pi, 9)[:-1]
    g.kol([(4.6 + 2 * math.cos(a), 23.6 - 2 * math.sin(a)) for a in t], 18.25, 19.05)
    return entdoppeln(g)


def strahler():
    return []
