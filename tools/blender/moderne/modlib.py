"""Bauglieder der modernen Bauten: Pfosten-Riegel-Fassaden, Scheiben mit Innenraum, Plattenwände, Untersichten, Treppen.

Ergänzt den Baukasten der Altstadt (stadtlib.py, lmlib.py), gleiche Koordinaten und Vertexfarben. Unterschied zur Altstadt:
Hinter großen Verglasungen steht ein echter Innenraum aus Böden, Decken, Stützen und Treppen. Sein Lampenlicht wird wie die
Anstrahlung der Wahrzeichen in Kanal A gebacken. Werkstoffe mit M am Anfang legt moderne.gd an.

Scheiben (GlasKlar) kennen wie GlasHaus ihre Maße: u ab Scheibenmitte + 64 x Kennung, v ab Unterkante + 64 x Himmelsrichtung,
Farbe G = Breite / 8 m, B = Höhe / 12 m. Die Himmelsrichtung wählt im Shader das Gegenüber, das sich spiegelt.
"""
import math
import numpy as np
import lmlib
import stadtlib
from lmlib import *
from stadtlib import N0, wangen, flaeche2

SUED, WEST, NORD, OST = 0, 1, 2, 3


class Geo(stadtlib.Geo):
    def scheibe_klar(self, w, s0, s1, y0, y1, d, seite=0, mat='GlasKlar'):
        """durchsichtige Scheibe; gebacken wird sie nicht, sonst läge der Raum dahinter im Dunkeln"""
        if s1 - s0 < .05 or y1 - y0 < .05:
            return
        vor, r = self.grp, self.raum
        self.grp, self.raum = 'glas', seite
        s = np.array([s0, s1], float)
        self.between(w, s, np.full(2, float(y0)), np.full(2, float(y1)), d, 'GlasHaus', age=0, ash=0)
        self.ch.setdefault((self.grp, mat), []).append(self.ch[(self.grp, 'GlasHaus')].pop())
        if not self.ch[(self.grp, 'GlasHaus')]:
            del self.ch[(self.grp, 'GlasHaus')]
        self.grp, self.raum = vor, r

    def scheibe_raum(self, w, s0, s1, y0, y1, d, raum=0):
        """undurchsichtige Scheibe, den Raum dahinter rechnet der Glasshader der Altstadt"""
        if s1 - s0 < .05 or y1 - y0 < .05:
            return
        r, self.raum = self.raum, raum
        s = np.array([s0, s1], float)
        self.between(w, s, np.full(2, float(y0)), np.full(2, float(y1)), d, 'GlasHaus', age=0, ash=0)
        self.raum = r


def seiten(x, z):
    """vier Wände eines Rechtecks, von außen gesehen von links nach rechts: Süd, West, Nord, Ost"""
    return (Wand([(-x, z), (x, z)]), Wand([(-x, -z), (-x, z)]), Wand([(x, -z), (-x, -z)]), Wand([(x, z), (x, -z)]))


def ring(x, z):
    """geschlossener Umriss für umlaufende Profile, Normale nach außen"""
    return [(-x, z), (x, z), (x, -z), (-x, -z)]


def flaeche(g, mat, x0, x1, z0, z1, y, oben=True, weite=3.0, y1=None, laengs='x', **k):
    """waagerechtes Feld mit Eckpunkten alle 'weite' Meter, weil Verdeckung und Lampenlicht in den Eckpunkten liegen.
    y1: Höhe am zweiten Rand (z1, bei laengs='z' an x1) für geneigte Untersichten"""
    if x1 - x0 < 1e-3 or z1 - z0 < 1e-3:
        return
    if lmlib.GROB:
        weite = max(weite, 24.0 if lmlib.FLACH else 9.0)
    a, b = (max(1, int(math.ceil((q - p) / weite))) for p, q in ((x0, x1), (z0, z1)))
    X, Z = np.meshgrid(np.linspace(x0, x1, a + 1), np.linspace(z0, z1, b + 1), indexing='ij')
    y1 = y if y1 is None else y1
    t = (Z - z0) / (z1 - z0) if laengs == 'x' else (X - x0) / (x1 - x0)
    Y = y + (y1 - y) * t
    N = np.zeros(X.shape + (3,))
    st = (y1 - y) / ((z1 - z0) if laengs == 'x' else (x1 - x0))
    N[..., 1] = 1
    N[..., 2 if laengs == 'x' else 0] = -st
    N /= math.sqrt(1 + st * st)
    k.setdefault('age', 0)
    k.setdefault('ash', 0)
    g.grid(mat, np.stack([X, Y, Z], -1), N if oben else -N, np.stack([X, Z], -1), **k)


def rahmenloch(g, mat, aussen, innen, y, oben=True, weite=3.0, **k):
    """Rechteckring (x0, x1, z0, z1) um ein Rechteck"""
    (a, b, c, d), (e, f, h, i) = aussen, innen
    flaeche(g, mat, a, b, c, h, y, oben, weite, **k)
    flaeche(g, mat, a, b, i, d, y, oben, weite, **k)
    flaeche(g, mat, a, e, h, i, y, oben, weite, **k)
    flaeche(g, mat, f, b, h, i, y, oben, weite, **k)


def pfosten(g, w, s, y0, y1, br=.14, t=.075, innen=.16, mat='MAlu', nut=.030, d=0.0):
    """Pfosten aus zwei Halbschalen mit Schattennut dazwischen, innen als schmale Schwertstütze sichtbar"""
    if lmlib.GROB:
        g.rect(w, s - br / 2, s + br / 2, y0, y1, d + .02, mat, **N0)
        return
    h, f, n = br / 2, .012, nut / 2
    P = [(s - h, d - .02), (s - h, d + t - f), (s - h + f, d + t), (s - n - .004, d + t), (s - n, d + t - .028), (s + n, d + t - .028),
         (s + n + .004, d + t), (s + h - f, d + t), (s + h, d + t - f), (s + h, d - .02)]
    g.sweep(mat, P, [(0, y0), (0, y1)], w=w, smooth=False, **N0)
    if innen:
        wangen(g, w, s - .032, s + .032, y0, y1, d - innen, d - .02, mat, 'lr', **N0)


def riegel(g, w, s0, s1, ya, yb, t=.045, innen=.05, mat='MAlu', d=0.0):
    """waagerechtes Rahmenstück zwischen zwei Scheiben"""
    if lmlib.GROB:
        g.rect(w, s0, s1, ya, yb, d + .015, mat, **N0)
        return
    g.sweep(mat, [(s0, d), (s1, d)], [(-.02, ya), (t - .008, ya), (t, ya + .008), (t, yb - .008), (t - .008, yb), (-.02, yb)], w=w, smooth=False, **N0)
    if innen:
        wangen(g, w, s0, s1, ya, yb, d - innen, d - .02, mat, 'tb', **N0)


def platten(g, w, fugen, y0, y1, d=0.0, mat='MBlende', spalt=.014, tief=.022, fuge='MFuge', **k):
    """Blechplatten mit echten Fugen: fugen = Lagen der Stöße einschließlich beider Enden"""
    k = {**N0, **k}
    if lmlib.GROB:
        g.rect(w, fugen[0], fugen[-1], y0, y1, d, mat, **k)
        if not lmlib.FLACH:
            for s in fugen[1:-1]:
                g.rect(w, s - .02, s + .02, y0, y1, d + .012, fuge, **N0)
        return
    for i, (a, b) in enumerate(zip(fugen[:-1], fugen[1:])):
        p, q = a + (spalt / 2 if i else 0), b - (spalt / 2 if i < len(fugen) - 2 else 0)
        g.rect(w, p, q, y0, y1, d, mat, **k)
        # Plattenkanten in der Fuge
        for s, f in ((p, 'l'), (q, 'r')):
            if a < s < b:
                wangen(g, w, s if f == 'l' else p, q if f == 'r' else q, y0, y1, d - tief, d, mat, f, **k)
    for s in fugen[1:-1]:
        g.rect(w, s - spalt, s + spalt, y0, y1, d - tief, fuge, **N0)


def trichter(g, w, a, b, t=None, mat='MBlende', **k):
    """vier schräge Laibungen zwischen zwei Rechtecken (s0, s1, y0, y1, d)"""
    s0, s1, y0, y1, d0 = a
    p0, p1, q0, q1, d1 = b
    k = {**N0, **k}
    E = [((s0, y0), (p0, q0)), ((s0, y1), (p0, q1)), ((s1, y1), (p1, q1)), ((s1, y0), (p1, q0))]
    for i in range(4):
        (A, a_), (B, b_) = E[i], E[(i + 1) % 4]
        P = np.array([[A[0], A[1], d0], [B[0], B[1], d0], [b_[0], b_[1], d1], [a_[0], a_[1], d1]])
        n = np.cross(P[1] - P[0], P[3] - P[0])
        n /= np.linalg.norm(n) + 1e-12
        m = np.array([(s0 + s1) / 2, (y0 + y1) / 2, d0])
        if n @ (m - P[:2].mean(0)) < 0:                  # Laibungen blicken in die Öffnung
            n = -n
        V, N = w.map(P[:, 0], P[:, 1], P[:, 2], np.repeat(n[None], 4, 0))
        g.add(mat, V, N, P[:, :2] + P[:, 2:], [(0, 1, 2), (0, 2, 3)], **k)


def gelaender(g, w, s0, s1, y0, d, holm=(.86, 1.06), dicke=.09, abstand=.125, pf=3.0, mat='MBlende', stab='MAlu', enden=True):
    """Balkonbrüstung: breiter Holm auf Pfosten, darunter dünne senkrechte Stäbe"""
    g.box(w, s0, s1, y0 + holm[0], y0 + holm[1], d - dicke, d, mat, faces='flrtb', c=.012, **N0)
    if lmlib.GROB:
        return
    n = max(1, int(round((s1 - s0) / pf)))
    for i in range(0 if enden else 1, n + 1 if enden else n):
        s = min(max(s0 + (s1 - s0) * i / n, s0 + .03), s1 - .03)
        g.box(w, s - .03, s + .03, y0, y0 + holm[0], d - dicke + .015, d - .015, mat, faces='flr', **N0)
    vor, g.grp = g.grp, 'nah'
    m = max(2, int(round((s1 - s0) / abstand)))
    t = d - dicke / 2
    for i in range(1, m):
        s = s0 + (s1 - s0) * i / m
        g.box(w, s - .006, s + .006, y0 + .07, y0 + holm[0], t - .006, t + .006, stab, faces='flr', **N0)
    g.box(w, s0, s1, y0 + .055, y0 + .075, t - .012, t + .012, stab, faces='ftb', **N0)
    g.grp = vor


def leuchte(g, x, z, y, a=.17, eckig=True, mat='MLeuchte', rand='MFuge'):
    """bündige Deckenleuchte: dunkler Einsatz mit Lampe, einen Fingerbreit unter der Untersicht, damit nichts flimmert"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    if eckig:
        flaeche(g, rand, x - a, x + a, z - a, z + a, y - .006, False, 9)
        flaeche(g, mat, x - a * .62, x + a * .62, z - a * .62, z + a * .62, y - .010, False, 9)
    else:
        for r, m, t in ((a, rand, .006), (a * .7, mat, .010)):
            g.poly(m, [(x + r * math.cos(q), y - t, z + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 13)[:-1]], n=(0, -1, 0), **N0)
    g.grp = vor


def vierling(g, x, z, y, a=.15, p=.42, mat='MRaster'):
    """Vierergruppe quadratischer Leuchten in der Innendecke"""
    for i in (-.5, .5):
        for j in (-.5, .5):
            flaeche(g, mat, x + i * p - a, x + i * p + a, z + j * p - a, z + j * p + a, y - .008, False, 9)


def rundstuetze(g, x, z, r, y0, y1, mat='IWand', segs=20):
    g.lathe(mat, (x, z), [(r, y) for y in np.linspace(y0, y1, max(2, int((y1 - y0) / 1.5) + 1))], segs, **N0)


def treppe(g, a, b, breit, y0, y1, dick=.30, stufe='IStufe', wange='IWand', glas=True):
    """gerader Lauf von a nach b (Grundriss) mit Stufen, Untersicht und Glasbrüstungen"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(3, int(round((y1 - y0) / .165)))
    w = Wand([a, b])                                   # d zeigt quer zum Lauf
    h, t = (y1 - y0) / n, L / n
    for i in range(n):
        s, y = i * t, y0 + (i + 1) * h
        V, N = w.map(np.array([[s, s], [s + t, s + t]]), np.full((2, 2), y), np.array([[-breit / 2, breit / 2]] * 2), np.tile([0, 1.0, 0], (2, 2, 1)))
        g.grid(stufe, V, N, np.array([[[s, 0], [s, breit]], [[s + t, 0], [s + t, breit]]]), **N0)
        V, N = w.map(np.array([[s, s], [s, s]]), np.array([[y - h, y - h], [y, y]]), np.array([[-breit / 2, breit / 2]] * 2), np.tile([-1.0, 0, 0], (2, 2, 1)))
        g.grid(stufe, V, N, np.array([[[0, 0], [0, breit]], [[h, 0], [h, breit]]]), **N0)
    m = 6
    S = np.linspace(0, L, m + 1)
    Y = y0 + (y1 - y0) * S / L
    st = (y1 - y0) / L
    V, N = w.map(np.stack([S, S], 1), np.stack([Y, Y], 1) - dick, np.tile([-breit / 2, breit / 2], (m + 1, 1)), np.tile(np.array([st, -1.0, 0]) / math.hypot(st, 1), (m + 1, 2, 1)))
    g.grid(wange, V, N, np.stack([np.stack([S, S], 1), np.tile([0, breit], (m + 1, 1))], -1), **N0)
    for q in (-1, 1):
        Nn = np.tile([0, 0, float(q)], (m + 1, 2, 1))
        V, N = w.map(np.stack([S, S], 1), np.stack([Y - dick, Y + .04 + h], 1), np.full((m + 1, 2), q * breit / 2), Nn)
        g.grid(wange, V, N, np.stack([np.stack([S, S], 1), np.stack([Y - dick, Y], 1)], -1), **N0)
        # Handlauf auf Pfosten
        P = [w.xz(s, q * (breit / 2 - .05)) for s in (0, L)]
        g.tube('MStahl', [(P[0][0], y0 + 1.0, P[0][1]), (P[1][0], y1 + 1.0, P[1][1])], .022, 6, **N0)
        for i in range(0, n + 1, 3):
            x, z = w.xz(min(L, i * t), q * (breit / 2 - .05))
            g.tube('MStahl', [(x, y0 + (y1 - y0) * i / n, z), (x, y0 + (y1 - y0) * i / n + 1.0, z)], .014, 5, **N0)


def quader(g, mat, x0, x1, z0, z1, y0, y1, oben=True, unten=False, innen=False, weite=3.0):
    """freistehender Körper; innen: Flächen blicken nach innen (Zimmer)"""
    if innen:
        for w in (Wand([(x1, z1), (x0, z1)]), Wand([(x1, z0), (x1, z1)]), Wand([(x0, z0), (x1, z0)]), Wand([(x0, z1), (x0, z0)])):
            g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
        return
    mx, mz, hx, hz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2
    for w in (Wand([(x0, z1), (x1, z1)]), Wand([(x0, z0), (x0, z1)]), Wand([(x1, z0), (x0, z0)]), Wand([(x1, z1), (x1, z0)])):
        g.rect(w, 0, w.L, y0, y1, 0, mat, **N0)
    if oben:
        flaeche(g, mat, x0, x1, z0, z1, y1, True, weite)
    if unten:
        flaeche(g, mat, x0, x1, z0, z1, y0, False, weite)


def pflaster(g, x0, x1, z0, z1, hoehe, heb=.03, mat='MPlatten', weite=1.0):
    """Bodenbelag, der dem Gelände des Spiels folgt; hoehe(x, z) in Koordinaten des Bauwerks"""
    if lmlib.GROB:
        weite = 6.0
    a, b = (max(1, int(math.ceil((q - p) / weite))) for p, q in ((x0, x1), (z0, z1)))
    X, Z = np.meshgrid(np.linspace(x0, x1, a + 1), np.linspace(z0, z1, b + 1), indexing='ij')
    Y = np.array([[hoehe(x, z) + heb for x, z in zip(p, q)] for p, q in zip(X, Z)])
    N = np.stack([-np.gradient(Y, X[:, 0], axis=0), np.ones_like(Y), -np.gradient(Y, Z[0], axis=1)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    g.grid(mat, np.stack([X, Y, Z], -1), N, np.stack([X, Z], -1), age=.25, ash=1)
