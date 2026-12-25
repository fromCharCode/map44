"""Bauglieder der Kunstakademie von Constantin Lipsius: ionische Fensterordnung, Kranzgesims, Muschelaufsätze, Medaillons, Inschriften"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *

# Strichalphabet, Raster 1 hoch; Breite steht vorn
ABC = {
    'A': (.72, [[(0, 0), (.36, 1), (.72, 0)], [(.13, .36), (.59, .36)]]), 'B': (.6, [[(0, 0), (0, 1), (.36, 1), (.5, .88), (.5, .66), (.36, .54), (0, .54)], [(.36, .54), (.6, .4), (.6, .14), (.42, 0), (0, 0)]]),
    'C': (.7, [[(.68, .82), (.5, .98), (.24, .96), (.04, .7), (.04, .3), (.24, .04), (.5, .02), (.68, .18)]]), 'D': (.7, [[(0, 0), (0, 1), (.34, 1), (.62, .8), (.7, .5), (.62, .2), (.34, 0), (0, 0)]]),
    'E': (.52, [[(.52, 0), (0, 0), (0, 1), (.52, 1)], [(0, .52), (.42, .52)]]), 'F': (.5, [[(0, 0), (0, 1), (.5, 1)], [(0, .5), (.4, .5)]]),
    'G': (.74, [[(.7, .82), (.5, .98), (.24, .96), (.04, .7), (.04, .3), (.24, .04), (.52, .02), (.72, .18), (.72, .46), (.44, .46)]]), 'H': (.68, [[(0, 0), (0, 1)], [(.68, 0), (.68, 1)], [(0, .52), (.68, .52)]]),
    'I': (.06, [[(.03, 0), (.03, 1)]]), 'K': (.62, [[(0, 0), (0, 1)], [(.58, 1), (0, .42)], [(.2, .62), (.62, 0)]]), 'L': (.5, [[(0, 1), (0, 0), (.5, 0)]]),
    'M': (.84, [[(0, 0), (.08, 1), (.42, .2), (.76, 1), (.84, 0)]]), 'N': (.7, [[(0, 0), (0, 1), (.7, 0), (.7, 1)]]), 'O': (.8, [[(.4, 1), (.12, .86), (0, .5), (.12, .14), (.4, 0), (.68, .14), (.8, .5), (.68, .86), (.4, 1)]]),
    'P': (.56, [[(0, 0), (0, 1), (.36, 1), (.56, .86), (.56, .6), (.36, .46), (0, .46)]]), 'R': (.62, [[(0, 0), (0, 1), (.36, 1), (.54, .86), (.54, .64), (.36, .52), (0, .52)], [(.3, .52), (.62, 0)]]),
    'S': (.52, [[(.5, .84), (.34, .99), (.12, .95), (.04, .76), (.14, .58), (.4, .44), (.52, .26), (.42, .06), (.18, 0), (0, .16)]]), 'T': (.62, [[(0, 1), (.62, 1)], [(.31, 1), (.31, 0)]]),
    'U': (.66, [[(0, 1), (0, .28), (.14, .04), (.33, 0), (.52, .04), (.66, .28), (.66, 1)]]), 'V': (.7, [[(0, 1), (.35, 0), (.7, 1)]]), 'W': (1.0, [[(0, 1), (.24, 0), (.5, .84), (.76, 0), (1, 1)]]),
    'X': (.64, [[(0, 0), (.64, 1)], [(0, 1), (.64, 0)]]), 'Y': (.64, [[(0, 1), (.32, .5), (.64, 1)], [(.32, .5), (.32, 0)]]), 'Z': (.6, [[(0, 1), (.6, 1), (0, 0), (.6, 0)]]), '.': (.1, [[(.0, .04), (.1, .04)]]), ' ': (.34, []),
    'J': (.42, [[(.40, 1), (.40, .22), (.30, .03), (.12, 0), (0, .12)]]), 'Q': (.8, [[(.4, 1), (.12, .86), (0, .5), (.12, .14), (.4, 0), (.68, .14), (.8, .5), (.68, .86), (.4, 1)], [(.48, .26), (.80, -.06)]]),
    '0': (.6, [[(.3, 1), (.08, .84), (0, .5), (.08, .16), (.3, 0), (.52, .16), (.6, .5), (.52, .84), (.3, 1)]]), '1': (.3, [[(0, .78), (.24, 1), (.24, 0)]]),
    '2': (.54, [[(.02, .80), (.14, .97), (.36, .98), (.50, .80), (.46, .58), (0, 0), (.54, 0)]]), '3': (.52, [[(.02, .88), (.2, 1), (.42, .92), (.46, .70), (.34, .55), (.16, .53)], [(.34, .55), (.52, .38), (.48, .12), (.26, 0), (0, .10)]]),
    '4': (.58, [[(.44, 0), (.44, 1), (0, .28), (.58, .28)]]), '5': (.52, [[(.48, 1), (.08, 1), (.04, .56), (.28, .62), (.50, .46), (.50, .18), (.28, 0), (0, .08)]]),
    '6': (.56, [[(.48, .92), (.30, 1), (.08, .74), (0, .34), (.12, .06), (.32, 0), (.54, .16), (.54, .42), (.34, .58), (.10, .50)]]), '7': (.52, [[(0, 1), (.52, 1), (.16, 0)]]),
    '8': (.54, [[(.27, .54), (.06, .66), (.06, .88), (.27, 1), (.48, .88), (.48, .66), (.27, .54), (.02, .38), (.02, .12), (.27, 0), (.52, .12), (.52, .38), (.27, .54)]]),
    '9': (.56, [[(.08, .08), (.26, 0), (.48, .26), (.56, .66), (.44, .94), (.24, 1), (.02, .84), (.02, .58), (.22, .42), (.46, .50)]]), '-': (.34, [[(0, .46), (.34, .46)]]),
}
_punkte = lambda b, y=1.22: [[(b * .28, y), (b * .28 + .06, y)], [(b * .72 - .06, y), (b * .72, y)]]
for _u, _g in (('Ä', 'A'), ('Ö', 'O'), ('Ü', 'U')):
    ABC[_u] = (ABC[_g][0], ABC[_g][1] + _punkte(ABC[_g][0]))

def _klein():
    """Kleinbuchstaben einer Antiqua, x-Höhe .66, für neuere Leuchtschriften"""
    k = lambda x, y, rx, ry, a, b, n=9: [(x + rx * math.cos(math.radians(a + (b - a) * i / n)), y + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    rund = k(.24, .33, .23, .33, 0, 360, 14)
    return {
        'a': (.50, [k(.21, .20, .20, .20, 0, 360, 12), [(.42, 0), (.42, .46)] + k(.23, .46, .19, .20, 0, 150, 6)]),
        'b': (.50, [[(.02, 0), (.02, 1.0)], k(.25, .33, .23, .33, 0, 360, 14)]), 'c': (.42, [k(.24, .33, .23, .33, 45, 315, 11)]),
        'd': (.50, [rund, [(.47, 0), (.47, 1.0)]]), 'e': (.47, [[(.03, .36), (.46, .36)] + k(.24, .33, .23, .33, 5, 310, 12)]),
        'g': (.50, [rund, [(.47, .66), (.47, -.10)] + k(.25, -.10, .22, .20, 0, -150, 7)]), 'h': (.46, [[(.02, 0), (.02, 1.0)], k(.23, .42, .21, .24, 180, 0, 8) + [(.44, 0)]]),
        'i': (.06, [[(.03, 0), (.03, .66)], [(.03, .84), (.03, .94)]]), 'l': (.06, [[(.03, 0), (.03, 1.0)]]),
        'n': (.46, [[(.02, 0), (.02, .66)], k(.23, .42, .21, .24, 180, 0, 8) + [(.44, 0)]]), 'o': (.48, [rund]),
        'p': (.50, [[(.02, -.30), (.02, .66)], k(.25, .33, .23, .33, 0, 360, 14)]), 'r': (.32, [[(.02, 0), (.02, .66)], k(.22, .42, .20, .24, 180, 60, 5)]),
        's': (.38, [k(.19, .49, .16, .17, 50, 270, 8) + k(.19, .16, .17, .16, 90, -140, 8)]), 't': (.34, [[(.14, .92), (.14, .16)] + k(.27, .16, .13, .16, 180, 300, 5), [(0, .66), (.30, .66)]]),
    }


ABC.update(_klein())


def schrift(g, w, s, y, h, text, d, mat='Gold', dick=.13, spat=.24, alt=0.0):
    """Inschrift, mittig bei s, Unterkante y, Buchstabenhöhe h; der Text liest sich von außen, die Wand läuft dabei von links nach rechts"""
    b = sum(ABC[c][0] + spat for c in text) - spat
    x = s - b * h / 2
    vor = g.grp
    g.grp = 'nah'
    k = dick * h / 2
    for c in text:
        br, zuege = ABC[c]
        for z in zuege:
            P = np.array(z, float) * h + [x, y]
            V, F = [], []
            for a, e in zip(P, P[1:]):
                t = (e - a) / max(1e-9, np.linalg.norm(e - a))
                q = np.array([-t[1], t[0]]) * k
                a, e = a - t * k * .7, e + t * k * .7
                i = len(V)
                V += [a - q, a + q, e + q, e - q]
                F += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
            V = np.array(V)
            W, N = w.map(V[:, 0], V[:, 1], np.full(len(V), d), np.repeat([[0, 0, 1.0]], len(V), 0))
            # Umlaufsinn nach der Wandnormale ausrichten
            f = []
            for a, c_, e in F:
                n = np.cross(W[c_] - W[a], W[e] - W[a])
                f.append((a, c_, e) if n @ N[a] > 0 else (a, e, c_))
            g.add(mat, W, N, V, f, age=alt, ash=0)
        x += (br + spat) * h
    g.grp = vor


def tafel(g, w, s, y, br, h, d, text='', mat='TafelBlau', alt=.5, hb=.62):
    """Namenstafel: dunkle Glasplatte im Steinrahmen, Goldbuchstaben, darunter Fruchtgehänge"""
    c = [(s - br / 2, y), (s - br / 2, y + h), (s + br / 2, y + h), (s + br / 2, y)]
    g.sweep('Stone', c, [(.07, d), (.07, d + .06), (.02, d + .08), (0, d + .03)], w=w, plane='v', closed=True, age=alt, ash=0)
    g.rect(w, s - br / 2, s + br / 2, y, y + h, d + .03, mat, **N0)
    if text:
        schrift(g, w, s, y + h * (1 - hb) * .5, h * hb, text, d + .042)


def ionisch(g, w, s, d, r, y0, y1, alt=.45, segs=14):
    """glatte ionische Säule mit attischer Basis und Volutenkapitell"""
    k = dict(age=alt, ash=0)
    g.box(w, s - r * 1.4, s + r * 1.4, y0, y0 + r * .4, d - r * 1.4, d + r * 1.4, faces='flrt', **k)
    hc = r * 1.15
    e = y1 - hc
    b = y0 + r * .4
    g.lathe('Stone', (s, d), [(r * 1.34, b), (r * 1.38, b + r * .18), (r * 1.2, b + r * .34), (r * 1.1, b + r * .42), (r * 1.18, b + r * .58), (r, b + r * .72), (r * .99, b + (e - b) * .4), (r * .86, e - r * .15),
                              (r * .95, e - r * .1), (r * .95, e), (r * .86, e + r * .05), (r * 1.1, e + r * .55)], segs, w=w, **k)
    g.box(w, s - r * 1.25, s + r * 1.25, e + r * .5, e + r * .86, d - r * 1.05, d + r * 1.05, **k)
    g.box(w, s - r * 1.42, s + r * 1.42, e + r * .86, y1, d - r * 1.3, d + r * 1.3, c=r * .1, **k)
    vor = g.grp
    g.grp = 'nah'
    for q in (-1, 1):
        g.scheibe(w, s + q * r * 1.16, e + r * .42, [(r * .5, d + r * .7), (r * .5, d + r * 1.1), (r * .38, d + r * 1.16), (r * .34, d + r * 1.08), (r * .2, d + r * 1.1), (r * .16, d + r * 1.2), (0, d + r * 1.24)], 12, **k)
    g.grp = vor


def modillons(g, P, y0, y1, d0, d1, step=.62, br=.24, alt=.6, rand=.25):
    """Kragsteinreihe entlang eines Linienzugs aus Weltpunkten, an jedem Teilstück eingemittet"""
    if lmlib.FLACH:
        return
    for p, q in zip(P, P[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < br + .15:
            continue
        w = Wand([p, q])
        n = max(1, int(round((L - 2 * rand + step * .5) / step)))
        for i in range(n):
            s = L / 2 + (i - (n - 1) / 2) * (min(step, (L - 2 * rand) / max(1, n - 1)) if n > 1 else 0)
            if lmlib.GROB:                                        # Fernstufe: Keil statt geschwungenem Kragstein
                g.sweep('Stone', [(s - br / 2, 0), (s + br / 2, 0)], [(d0, y0), (d1, y0 + (y1 - y0) * .35), (d1, y1)], w=w, caps=True, age=alt, ash=0)
                continue
            g.sweep('Stone', [(s - br / 2, 0), (s + br / 2, 0)], [(d0, y0 + (y1 - y0) * .35), (d0 + (d1 - d0) * .55, y0), (d1 - .04, y0 + (y1 - y0) * .25), (d1, y0 + (y1 - y0) * .5), (d1, y1)], w=w, caps=True, age=alt, ash=0)


# Hauptgesims der Akademie: Ausladung über Höhe, gemessen ab der Wandflucht (Unterkante Architrav = 0, Oberkante 1.9)
KRANZ = [(0, 0), (.05, 0), (.05, .26), (.09, .29), (.09, .48), (.13, .52), (.02, .56), (.02, 1.10), (.09, 1.16), (.13, 1.24), (.13, 1.48), (.52, 1.51), (.55, 1.56), (.55, 1.69), (.62, 1.75), (.70, 1.86), (.71, 1.90), (-.25, 1.96)]


def gebaelkkopf(g, w, vor, y, k=1.0, alt=.8):
    """Untersicht und Abdeckung verkröpfter Gebälke über freistehenden Säulen; vor wie bei kropf. kranz() zieht nur das Profil und
    ist dort von unten und von oben hohl"""
    for s, b, v in vor:
        R = [w.xz(s - b / 2, -.05), w.xz(s + b / 2, -.05), w.xz(s + b / 2, v), w.xz(s - b / 2, v)]
        g.poly('Stone', [(x, y + .005, z) for x, z in R], n=(0, -1, 0), age=alt, ash=0)
        g.poly('Stone', [(x, y + 1.955 * k, z) for x, z in R], n=(0, 1, 0), age=alt, ash=0)


def kranz(g, P, y, alt=.62, k=1.0, mod=True, caps=True, prof=KRANZ, closed=False):
    g.sweep('Stone', P, [(a * k, y + b * k) for a, b in prof], caps=caps and not closed, closed=closed, age=alt, ash=0)
    if mod:
        modillons(g, list(P) + ([P[0]] if closed else []), y + 1.24 * k, y + 1.50 * k, .12 * k, .48 * k, .58 * k, .24 * k, alt)


def muschelaufsatz(g, w, s, d, y, br=1.15, h=1.7, alt=.8, maske=True, mat='Stone'):
    """Akroterion: Postament, darüber Muschel mit Löwenkopf"""
    k = dict(age=alt, ash=0)
    t = br * .62
    Q = [w.xz(s - br / 2, d - t / 2), w.xz(s + br / 2, d - t / 2), w.xz(s + br / 2, d + t / 2), w.xz(s - br / 2, d + t / 2)]
    Q = Q if flaeche2(Q) < 0 else Q[::-1]
    a = y + h * .40
    g.sweep(mat, Q, [(.06, y - .1), (.06, y + .08), (0, y + .14), (0, a - .12), (.06, a - .06), (.06, a), (-t * .5, a + .02)], closed=True, **k)
    R = br * .46
    c = a + h * .16
    for i in range(9):
        q = math.radians(-14 + i * 208 / 8)
        x, z = w.xz(s, d)
        _, n = w.at(np.array([s]))
        aus, tw = np.array([n[0, 0], 0, n[0, 1]]), np.array([n[0, 1], 0, -n[0, 0]])
        up = tw * math.cos(q) + np.array([0, 1, 0]) * math.sin(q)
        for e in (1, -1):
            g.leaf((x, c, z), aus * e, up if e > 0 else up, h * .44, R * .62, .10, mat, nu=3, nv=4, lobes=False, **k)
    g.scheibe(w, s, c, [(R * .7, d - .16), (R * .7, d + .10), (R * .5, d + .2), (0, d + .26)], 12, mat, **k)
    if maske:
        x, z = w.xz(s, d + .18)
        g.fig('loewe', x, c - .22, z, w.yaw(s), .62)


def medaillon_gross(g, w, s, y, r=.62, d=0.0, alt=.55, schild=True):
    """Bildnismedaillon mit Palmette, Fruchtgehänge und Namensschild (Seitenwände der Attika)"""
    k = dict(age=alt, ash=0)
    g.scheibe(w, s, y, [(r, d), (r, d + .14), (r * .88, d + .18), (r * .82, d + .08), (r * .74, d + .10), (r * .70, d + .04), (0, d + .04)], 24, **k)
    vor = g.grp
    g.grp = 'nah'
    g.scheibe(w, s - r * .04, y + r * .10, [(r * .34, d + .04), (r * .30, d + .15), (r * .16, d + .20), (0, d + .21)], 12, sq=(.85, 1.1), **k)
    g.scheibe(w, s + r * .02, y - r * .38, [(r * .42, d + .04), (r * .32, d + .11), (0, d + .12)], 10, sq=(1.0, .55), **k)
    g.scheibe(w, s, y + r * 1.22, [(r * .30, d), (r * .26, d + .16), (0, d + .22)], 9, sq=(1.1, .9), **k)
    for q in (-1, 1):
        akanthus_(g, w, [(s + q * r * .2, y + r * 1.15), (s + q * r * .8, y + r * 1.30), (s + q * r * 1.35, y + r * 1.28)], .05, .02, r * .42, d + .03, alt=alt)
        L = [(w.xz(s + q * r * a, d + .10), y + r * b) for a, b in ((1.18, .30), (1.22, -.25), (1.05, -.75), (.60, -1.12), (.05, -1.18))]
        g.tube('Stone', [(x, h, z) for (x, z), h in L], [r * .07, r * .13, r * .17, r * .19, r * .13], 6, **k)
    if schild:
        g.box(w, s - r * .95, s + r * .95, y - r * 1.95, y - r * 1.55, d, d + .07, c=.02, **k)
        g.box(w, s - .03, s + .03, y - r * 1.55, y - r * 1.2, d, d + .05, **k)
    g.grp = vor


def akanthus_(g, w, pts, r0, r1, blatt, d=.03, mat='Stone', alt=.5, n=None):
    """Blattranke entlang einer Linie auf der Wand"""
    P = np.array(weich(pts, 4), float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    u = L / L[-1]
    X = [w.xz(p[0], d) for p in P]
    g.tube(mat, [(x[0], p[1], x[1]) for x, p in zip(X, P)], [r0 + (r1 - r0) * v for v in u], 5, age=alt, ash=0)
    n = n or max(3, int(L[-1] / (blatt * .5)))
    for i in range(n):
        v = (i + .5) / n
        s, y = np.interp(v, u, P[:, 0]), np.interp(v, u, P[:, 1])
        a_, b_ = [np.array([np.interp(q, u, P[:, 0]), np.interp(q, u, P[:, 1])]) for q in (max(v - .03, 0), min(v + .03, 1))]
        t = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
        x, z = w.xz(s, d)
        _, nn = w.at(np.array([s]))
        aus, tw = np.array([nn[0, 0], 0, nn[0, 1]]), np.array([nn[0, 1], 0, -nn[0, 0]])
        for e in (-1, 1):
            a = t + e * .8
            g.leaf((x, y, z), aus, tw * math.cos(a) + np.array([0, 1, 0]) * math.sin(a), blatt * (1.05 - .4 * v), blatt * (.6 - .2 * v), blatt * .3, mat, nu=3, nv=4, age=alt, ash=0)


def kugelbaum(g, x, z, y, rng, r=.62, h=1.95):
    """Lorbeerkugel im Holzkübel: dunkler Kern, darauf einzelne Blätter"""
    e = .30
    Q = [(x - e, z - e), (x + e, z - e), (x + e, z + e), (x - e, z + e)]
    Q = Q if flaeche2(Q) < 0 else Q[::-1]
    g.sweep('Kuebel', Q, [(0, y + .04), (0, y + .56), (.025, y + .57), (.025, y + .62), (-.05, y + .62), (-.06, y + .55)], closed=True, **N0)
    g.poly('Erde', [(a, y + .56, b) for a, b in gehrung(Q, -.04)], n=(0, 1, 0), **N0)
    k = y + h - r
    g.tube('Rinde', [(x, y + .5, z), (x, k - r * .6, z)], [.035, .03], 6, **N0)
    g.lathe('Laub', (x, z), [(r * .93 * math.sin(a), k - r * .93 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], 14, **N0)
    vor = g.grp
    g.grp = 'nah'
    n = 420
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    c = np.array([x, k, z]) + v * (r * rng.uniform(.9, 1.06, n))[:, None]
    t = v * .5 + rng.normal(0, .7, (n, 3))
    t /= np.linalg.norm(t, axis=1)[:, None]
    q = np.cross(t, v)
    q /= np.maximum(1e-6, np.linalg.norm(q, axis=1))[:, None]
    L, B = rng.uniform(.09, .14, n)[:, None], .032
    V = np.stack([c - t * L * .5, c + q * B, c + t * L * .5, c - q * B], 1).reshape(-1, 3)
    N = np.repeat(v, 4, 0)
    g.add('Laub', V, N, np.zeros((4 * n, 2)), [f for i in range(0, 4 * n, 4) for f in ((i, i + 1, i + 2), (i, i + 2, i + 3))], **N0)
    g.grp = vor
