"""Kapelle des Alten Annenfriedhofs (Chemnitzer Straße): schlichter weißer Satteldachbau, blaue Tür, Kruzifix im Giebel.

Rahmen: x entlang des Firsts, der Giebel mit der Tür steht bei x = -5,15 am Ende des Hauptwegs; z quer dazu, y über 20,91.
Grundriss aus dem Stadtmodell, Dachflächen aus DOM1 (First 29,7, Neigung 40,5°), Giebel aus drei Fotos.
Die beiden hohen, blau gerahmten Fenster der Chorwände und das kleine Seitenfenster sind nur von innen belegt (zwei Fotos), ihre Außenmaße geschätzt.
Annahme: übrige Wände ohne Öffnungen.
"""
from putzbau import *

INFO = {"file": "kapelle_alt.glb", "x": -1194.4, "z": 1612.07, "y": 20.91, "yaw": -40.439, "teilhoehe": 40.0, "zelle": 40.0, "boden": -.5, "glied": .08,
        "notes": "Alter Annenfriedhof, Kapelle: weißer Putz, Satteldach, blaue Tür, Kruzifix im Giebel"}
RING = [(-5.15, 6.86), (1.75, 6.86), (1.75, 3.95), (5.17, .38), (1.74, -3.04), (1.74, -6.02), (-2.90, -6.02), (-2.90, -6.86), (-5.15, -6.86)]
FY, FZ, M = 8.80, .38, .855                                   # First, seine Lage, Dachneigung
PU, ZI = 'PutzKapelle', 'ZiegelLoebtau'
K = dict(ash=0, age=.45)
dach_ = lambda z: FY - abs(z - FZ) * M


def waende(g, tuer=True):
    for a, b in zip(RING, RING[1:] + RING[:1]):
        w = Wand([a, b])
        if a[0] == b[0] == -5.15:                            # Giebel mit Tür
            s = w.L / 2 - (FZ if w.p[0][1] > w.p[1][1] else -FZ) * -1
            s = abs(w.p[0][1] - FZ)
            o = Op(s, 2.16, 0, 2.62, 'seg')
            P = [(0, dach_(a[1])), (s, FY), (w.L, dach_(b[1]))]
            if not tuer:
                giebelwand(g, w, P, -.6, d=0, mat=PU, **K)
                g.rect(w, o.a, o.b, 0, 2.55, .03, 'TuerBlau', **K)
                continue
            giebelwand(g, w, P, -.6, [o], 0, PU, **K)
            g.sweep(PU, o.contour(w.ds), [(0, 0), (0, -.24)], w=w, plane='v', ash=0, age=.55)
            q = o.ss(w.ds)
            g.between(w, q, o.lo(q), o.hi(q), -.20, 'TuerBlau', **K)
            n = 16                                            # senkrechte Bretter, Stoß in der Mitte
            for i in range(n):
                x = o.a + (i + .5) * o.w / n
                g.box(w, x - o.w / n / 2 + .008, x + o.w / n / 2 - .008, .04, 2.42, -.20, -.185, 'TuerBlau', faces='flr', **K)
            g.box(w, o.c - .035, o.c + .035, .03, 2.5, -.19, -.165, 'TuerBlau', faces='flr', **K)
            g.box(w, o.c + .10, o.c + .16, 1.02, 1.22, -.185, -.13, 'EisenGrau', faces='flrtb', **K)
            g.box(w, o.a - .15, o.b + .15, -.5, 0, -.25, .42, 'StufenGranit', faces='flrt', **K)
            continue
        if tuer:
            chor = max(a[0], b[0]) > 5
            o = Op(w.L / 2, 2.3, .25, 4.1) if chor else Op(2.2 if a[1] > 6 else -9, .75, 1.35, 2.10)
            if o.c > 0:
                g.fenster(w, o, dep=.16, mat=PU, glas='GlasKirche', holz='RahmenBlau', cols=3 if chor else 1, rows=4 if chor else 1, bar=.06, rahmen=.08, **K)
                P = [(0, dach_(a[1]) - .04), (w.L, dach_(b[1]) - .04)]
                giebelwand(g, w, P, -.6, [o], 0, PU, **K)
                continue
        n = max(1, int(np.linalg.norm(np.subtract(b, a)) / 1.2))
        s = np.linspace(0, w.L, n + 1)
        z = np.linspace(a[1], b[1], n + 1)
        if min(a[1], b[1]) < FZ < max(a[1], b[1]):
            f = (FZ - a[1]) / (b[1] - a[1])
            s, z = np.sort(np.append(s, f * w.L)), None
            z = a[1] + (b[1] - a[1]) * s / w.L
        flaeche(g, w, [(0, -.6), (w.L, -.6)] + [(float(p), float(dach_(q)) - .04) for p, q in zip(s[::-1], z[::-1])], 0, PU, **K)


def dachflaechen(g, u=.12):
    """zwei Dachhälften über dem Grundriss, am Rand etwas vorgezogen"""
    e = .22
    sued = [(-5.15 - u, 6.86 + e), (1.75 + u, 6.86 + e), (1.75 + u, 3.95 + .04), (5.17 + u * 1.4, FZ), (-5.15 - u, FZ)]
    nord = [(-5.15 - u, FZ), (5.17 + u * 1.4, FZ), (1.74 + u, -3.04), (1.74 + u, -6.02 - e), (-2.90 + u * .5, -6.02 - e), (-2.90 + u * .5, -6.86 - e), (-5.15 - u, -6.86 - e)]
    for P in (sued, nord):
        g.dach(ZI, [(x, dach_(z) + .10, z) for x, z in P], ash=1, age=.4)
        g.poly(PU, [(x, dach_(z) - .02, z) for x, z in P], n=(0, -1, 0), ash=0, age=.6)
        for a, b in zip(P, P[1:] + P[:1]):
            if a[1] == b[1] == FZ:
                continue
            w = Wand([a, b])
            if (w.p[1] - w.p[0]) @ np.array([1, 0]) == 0 and abs(a[0] + 5.15 + u) < .01 or True:
                m = (np.array(a) + b) / 2 + np.array(w.n[0]) * .05
                if (m[0] - (-1)) * w.n[0][0] + (m[1] - FZ) * w.n[0][1] < 0:
                    w = Wand([b, a])
                    a, b = b, a
                q = 'KappeHell' if abs(a[0] - b[0]) < .01 and a[0] < -5 else 'Zink'
                g.add(q, np.array([(a[0], dach_(a[1]) - .06, a[1]), (b[0], dach_(b[1]) - .06, b[1]), (b[0], dach_(b[1]) + .11, b[1]), (a[0], dach_(a[1]) + .11, a[1])]),
                      np.repeat([[w.n[0][0], 0, w.n[0][1]]], 4, 0), np.array([(0, 0), (w.L, 0), (w.L, .17), (0, .17)], float), np.array([[0, 1, 2], [0, 2, 3]]), ash=0, age=.4)


def bau():
    g = Geo()
    waende(g)
    dachflaechen(g)
    g.tube(ZI, [(-5.25, FY + .10, FZ), (5.3, FY + .10, FZ)], .10, 8, ash=0, age=.5)
    rinne(g, (-5.2, 7.12), (1.85, 7.12), dach_(6.86 + .22) + .02)
    # Kreuz, 3,3 m hoch, mit dem Korpus aus dunkler Bronze
    w = Wand([(-5.15, -6.86), (-5.15, 6.86)])
    if w.n[0][0] > 0:
        w = Wand([(-5.15, 6.86), (-5.15, -6.86)])
    s = abs(w.p[0][1] - FZ)
    g.box(w, s - .13, s + .13, 3.30, 6.62, .05, .21, 'HolzKreuz', faces='flrtb', **K)
    g.box(w, s - .85, s + .85, 5.80, 6.08, .05, .20, 'HolzKreuz', faces='flrtb', **K)
    g.box(w, s - .12, s + .12, 3.62, 3.72, .21, .36, 'HolzKreuz', faces='flrtb', **K)
    if not lmlib.GROB:
        g.fig('lk_korpus', -5.15 - .27, 3.74, FZ, math.radians(90), 2.02, 'BronzeDunkel')
        g.kol(RING, -.6, 3.4)
    return g


def umriss():
    g = Geo()
    waende(g, False)
    dachflaechen(g)
    w = Wand([(-5.15, -6.86), (-5.15, 6.86)])
    if w.n[0][0] > 0:
        w = Wand([(-5.15, 6.86), (-5.15, -6.86)])
    s = abs(w.p[0][1] - FZ)
    g.rect(w, s - .13, s + .13, 3.30, 6.62, .12, 'HolzKreuz', **K)
    g.rect(w, s - .85, s + .85, 5.80, 6.08, .13, 'HolzKreuz', **K)
    return g
