"""Gemeinsame Bauglieder des Albertinums: vier Seiten, ein Höhenplan.

Umriss nach LoD2. Höhen und Achsen aus drei Fotos der Platzseite, die gemeinsam auf eine Kamera gerechnet wurden, einem Luftbild (Südwestseite, Dach)
und zwei entzerrten Aufnahmen der Terrassenseite. Restfehler der Kameras zwei bis fünf Bildpunkte, also etwa fünf Zentimeter.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import *

OX, OZ = 992.0, -161.0
ECK = {k: np.array((x - OX, z - OZ)) for k, x, z in (('N', 972.8, -222.8), ('W', 937.5, -178.2), ('S', 1009.2, -98.9), ('O', 1045.7, -141.9))}
FOLGE = 'NWSO'
k_ = lambda a: dict(age=a, ash=0)

# Schichten der gebänderten Rustika im Hauptgeschoss
BAND = [(8.14, 8.60), (9.20, 9.67), (10.35, 10.80), (11.52, 11.96)]
GURT = [(.10, 6.08), (.10, 6.44), (.15, 6.48), (.15, 6.55), (.35, 6.60), (.37, 6.77), (.42, 6.83), (.42, 6.90), (.0, 7.03)]
GURT2 = [(0, 12.66), (.05, 12.69), (.07, 12.79), (.02, 12.84), (.02, 13.62), (.10, 13.65), (.14, 13.72), (.30, 13.75), (.33, 13.86), (.36, 13.91), (.36, 13.94), (.0, 14.06)]
HAUPT = [(0, 17.25), (.04, 17.25), (.04, 17.42), (.08, 17.44), (.08, 17.60), (.14, 17.66), (.14, 17.72), (.02, 17.76), (.02, 18.04), (.06, 18.07), (.17, 18.27), (.18, 18.30),
         (.18, 18.58), (.74, 18.60), (.76, 18.75), (.81, 18.78), (.92, 18.90), (.95, 18.93), (.95, 18.98), (.05, 19.14)]
ATTIKA = [(-.05, 19.08), (-.05, 19.34), (-.10, 19.39), (-.10, 19.96), (-.03, 20.01), (-.02, 20.18), (-.05, 20.22), (-.95, 20.28)]
SOCKEL = [(.46, .30), (.46, .36), (.40, .50), (.36, .72), (.30, .80), (.20, .81)]
SOCKELDECKE = [(.20, 1.59), (.30, 1.60), (.38, 1.66), (.47, 1.72), (.47, 1.90), (.44, 1.94)]
DACH0, DACH1 = (-1.05, 20.26), (-6.5, 26.6)             # Fuß und First der Ziegelschräge: (d, y)
BRUCH = 3.70                                            # an der Terrassenseite liegt unten ein Blechstreifen, der bis hier reicht


# ---------------------------------------------------------------- Seiten
class Seite(Wand):
    """eine Hausseite von Ecke zu Ecke; zug() führt Gesimse mit Gehrung um die Hausecken"""

    def __init__(self, a, b):
        super().__init__([tuple(ECK[a]), tuple(ECK[b])])
        self.a, self.b = a, b
        i, j = FOLGE.index(a), FOLGE.index(b)
        p, q = ECK[FOLGE[i - 1]], ECK[FOLGE[(j + 1) % 4]]
        self.vor = (ECK[a] - p) / np.linalg.norm(ECK[a] - p)
        self.nach = (q - ECK[b]) / np.linalg.norm(q - ECK[b])

    def zug(self, st, links=False, rechts=False):
        """Stücke [(s0, s1, d)] als Linienzug; links/rechts: vier Millimeter um die Hausecke weiter, damit das Profil auf Gehrung endet"""
        P = []
        for s0, s1, d in st:
            P += [self.xz(s0, d), self.xz(s1, d)]
        if links:
            P = [tuple(ECK[self.a] - self.vor * .004)] + P
        if rechts:
            P = P + [tuple(ECK[self.b] + self.nach * .004)]
        return P


def einspringend(g, mat, w, st, links, rechts, prof, caps=False, **k):
    """Profil hinter der Fassadenflucht um die Hausecken: Die vier Millimeter aus zug() reichen nur für ausladende Gesimse. Nach
    innen kehrt sich ein so kurzes Stück um und zieht den Eckpunkt mit, zwischen beiden Seiten klafft dann ein Schlitz. Deshalb
    hier weit um die Ecke ziehen und an der Winkelhalbierenden abschneiden, wo ohnehin eine Reihe Eckpunkte liegt."""
    Z = w.zug(st, links, rechts)
    E = []
    if links:
        Z[0] = tuple(ECK[w.a] - w.vor * 4.0)
        E.append((ECK[w.a], w.vor + (ECK[w.b] - ECK[w.a]) / np.linalg.norm(ECK[w.b] - ECK[w.a]), -1))
    if rechts:
        Z[-1] = tuple(ECK[w.b] + w.nach * 4.0)
        E.append((ECK[w.b], w.nach + (ECK[w.b] - ECK[w.a]) / np.linalg.norm(ECK[w.b] - ECK[w.a]), 1))
    L = g.ch.setdefault((g.grp, mat), [])
    n = len(L)
    g.sweep(mat, Z, prof, caps=caps, **k)
    for i in range(n, len(L)):
        V, N, U, C, F = L[i]
        m = V[F].mean(1)[:, [0, 2]]
        frei = np.ones(len(F), bool)
        for c, q, sg in E:
            frei &= ((m - c) @ q) * sg < 1e-4
        L[i] = (V, N, U, C, F[frei])


def ecken(w, s0, s1, d):
    """Wandstück in der Tiefe d bis zur Gehrung verlängert, wenn es an einer Hausecke endet. Die Ecken sind 80 und 97 Grad weit,
    ohne die Verlängerung klafft vor der Grundlinie ein senkrechter Schlitz. Gibt (s0, s1, links frei, rechts frei) zurück"""
    if not isinstance(w, Seite):
        return s0, s1, True, True
    T = (ECK[w.b] - ECK[w.a]) / np.linalg.norm(ECK[w.b] - ECK[w.a])
    weit = lambda q: d * math.sqrt((1 - T @ q) / (1 + T @ q))
    li, re = s0 < .01, s1 > w.L - .01
    return s0 - weit(w.vor) * li, s1 + weit(w.nach) * re, not li, not re


def rueckwand(g, w, s0, s1, y0, y1, d, ops=(), alt=.92, tief=.45, vor=0.0):
    """glatte Wand hinter den Bruchsteinen, an freien Enden mit Stirnfläche bis hinter die Grundlinie.
    vor: so weit steht sie an Vorsprüngen über die Kante hinaus, damit sie die Rückwand der Wange trifft"""
    a, b, li, re = ecken(w, s0, s1, d)
    a, b = a - vor * li, b + vor * re
    lochwand(g, w, a, b, y0, y1, list(ops), d=d, mat='Stone', **k_(alt))
    for frei, s, f in ((li, a, 'l'), (re, b, 'r')):
        if frei:
            g.box(w, *((s, s + .02) if f == 'l' else (s - .02, s)), y0, y1, d - tief, d, faces=f, **k_(alt))


# ---------------------------------------------------------------- Bruchsteinquader
def _hash21(x, y):
    f = np.float32
    p = np.array([f(x) * f(123.34), f(y) * f(345.45)], f)
    p = p - np.floor(p)
    p = p + (p[0] * (p[0] + f(34.345)) + p[1] * (p[1] + f(34.345)))
    q = p[0] * p[1]
    return float(q - np.floor(q))


# Werkstoff "Bruch": ein Steinraster von sechs Metern, jeder Quader liegt mitten in seiner eigenen Zelle. So zieht der Shader keine
# Fugen durch die Quader, gibt aber jedem Stein eigenen Ton und eigene Hiebspuren
_LANG, _VER = 6.0 * (.75 + .55 * _hash21(0, 7)), _hash21(0, 3) * 7.0


def _zelle(g, rng):
    return (int(rng.integers(8, 120)) + .5 - _VER) * _LANG / g.uvs, 3.0 / g.uvs


def quader_(g, w, a, b, y0, y1, d, aus, alt, rng, mat='Bruch'):
    """ein roh behauener Quader mit Randschlag: Stirn aus 5 x 4 Punkten, leicht unruhig"""
    if lmlib.GROB:                                                # Fernstufe: Kissen aus vier Dreiecken
        V, N = w.map(np.array([a, b, b, a, (a + b) / 2]), np.array([y0, y0, y1, y1, (y0 + y1) / 2]), np.array([d + aus * .5] * 4 + [d + aus * 1.05]),
                     np.array([[-.35, -.35, .9], [.35, -.35, .9], [.35, .35, .9], [-.35, .35, .9], [0, 0, 1.0]]))
        u, v = _zelle(g, rng)
        U = np.array([[a, y0], [b, y0], [b, y1], [a, y1], [(a + b) / 2, (y0 + y1) / 2]]) - [(a + b) / 2 - u, (y0 + y1) / 2 - v]
        g.add(mat, V, N, U, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], age=float(np.clip(alt + rng.normal(0, .10), 0, 1)), ash=1)
        return
    e, f = min(.05, (b - a) * .22), min(.055, (y1 - y0) * .2)
    m = (a + b) / 2 + rng.uniform(-.12, .12) * (b - a)
    S, Y = np.meshgrid([a, a + e, m, b - e, b], [y0, y0 + f, y1 - f, y1], indexing='ij')
    D = np.full(S.shape, d)
    D[1:4, 1:3] = d + aus * rng.uniform(.70, 1.25, (3, 2))
    ds = np.gradient(D, axis=0) / np.maximum(.03, np.gradient(S, axis=0))
    dy = np.gradient(D, axis=1) / np.maximum(.03, np.gradient(Y, axis=1))
    N = np.stack([-ds * .8, -dy * .8, np.ones_like(D)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, N = w.map(S, Y, D, N)
    u, v = _zelle(g, rng)
    g.grid(mat, V, N, np.stack([S - m + u, Y - (y0 + y1) / 2 + v], -1), age=float(np.clip(alt + rng.normal(0, .10), 0, 1)), ash=1)


def einzug(P, r):
    """konvexes Vieleck (im Uhrzeigersinn) um r nach innen versetzen"""
    n = len(P)
    T = [(P[(i + 1) % n] - P[i]) / max(1e-6, np.linalg.norm(P[(i + 1) % n] - P[i])) for i in range(n)]
    N = [np.array([t[1], -t[0]]) for t in T]
    # nicht weiter als bis kurz vor die Mitte
    c = P.mean(0)
    r = min(r, .80 * min(float((c - P[i]) @ N[i]) for i in range(n)))
    out = []
    for i in range(n):
        A = np.array([N[i - 1], N[i]])
        b = np.array([N[i - 1] @ P[i] + r, N[i] @ P[i] + r])
        out.append(np.linalg.solve(A, b) if abs(np.linalg.det(A)) > 1e-3 else P[i] + N[i] * r)
    return np.array(out)


def stein4(g, w, P4, d, aus, alt, rng, mat='Bruch', rand=.05, ash=1):
    """Stein mit vier Ecken [(s, y)] im Uhrzeigersinn ab links unten: ringsum abgeschrägt, Stirn vor der Wand"""
    P4 = np.array(P4, float)
    c = P4.mean(0)
    I = einzug(P4, rand)
    u, v = _zelle(g, rng) if ash else (0, 0)
    k = dict(age=float(np.clip(alt + rng.normal(0, .08), 0, 1)), ash=ash)
    q = d + aus * rng.uniform(.8, 1.2) if ash else d + aus
    for i in range(4):
        j = (i + 1) % 4
        t = P4[j] - P4[i]
        n = np.array([-t[1], t[0]]) / max(1e-6, np.linalg.norm(t))
        h = max(.02, np.linalg.norm(I[i] - P4[i]))
        nn = np.array([n[0] * aus, n[1] * aus, h])
        nn /= np.linalg.norm(nn)
        X = np.array([P4[i], P4[j], I[j], I[i]])
        V, N = w.map(X[:, 0], X[:, 1], np.array([d, d, q, q]), np.repeat(nn[None], 4, 0))
        g.add(mat, V, N, X - c + [u, v], [(0, 1, 2), (0, 2, 3)], **k)
    V, N = w.map(I[:, 0], I[:, 1], np.full(4, q), np.repeat([[0, 0, 1.0]], 4, 0))
    g.add(mat, V, N, I - c + [u, v], [(0, 1, 2), (0, 2, 3)], **k)


def reihe(g, w, s0, s1, y0, y1, d, sperr=(), lang=1.0, versatz=0.0, aus=.075, alt=.6, rng=None, mat='Bruch'):
    """eine Quaderschicht; sperr = [(a, b, ya, yb)] bleibt frei (Fenster, Bogensteine)"""
    frei = [(s0, s1)]
    for a, b, ya, yb in sperr:
        if yb <= y0 + .04 or ya >= y1 - .04:
            continue
        neu = []
        for p, q in frei:
            if b <= p or a >= q:
                neu.append((p, q))
            else:
                neu += [(p, a)] * int(a > p) + [(b, q)] * int(b < q)
        frei = neu
    for p, q in frei:
        if q - p < .10:
            continue
        if lmlib.FLACH:                                           # Weitstufe: die ganze Schicht als ein Feld
            V, N = w.map(np.array([p, q, q, p]), np.array([y0, y0, y1, y1]), np.full(4, d + aus * .8), np.repeat([[0, 0, 1.0]], 4, 0))
            g.add(mat, V, N, np.array([[p, y0], [q, y0], [q, y1], [p, y1]]), [(0, 1, 2), (0, 2, 3)], age=alt, ash=1)
            continue
        # Stoßfugen im festen Raster der Wand, damit sie über Schichten hinweg wechseln
        x = [p]
        t = math.floor(p / lang) * lang + versatz * lang
        while t < q - .30 * lang:
            if t > p + .30 * lang:
                x.append(t + rng.uniform(-.09, .09) * lang)
            t += lang
        x.append(q)
        for a, b in zip(x, x[1:]):
            quader_(g, w, a, b, y0, y1, d, aus, alt, rng, mat)


def bossenwand(g, w, s0, s1, y0, y1, d, sperr=(), hoehe=.475, lang=1.0, alt=.66, rng=None, aus=.075):
    n = max(1, int(round((y1 - y0) / hoehe)))
    h = (y1 - y0) / n
    for i in range(n):
        reihe(g, w, s0, s1, y0 + i * h, y0 + (i + 1) * h, d, sperr, lang, .5 * (i % 2), aus, alt, rng)


def faecher(g, w, o, d, L, alt, rng, aus=.10, halb=None, schluss=True, mitte=None):
    """Bogensteine über einer Öffnung: Strahlen aus dem Bogenmittelpunkt, L = Längen von der Mitte nach außen. Gibt gesperrte Flächen zurück"""
    h = o.w / 2
    if o.kind == 'seg':
        r = o.rise
        R = (h * h + r * r) / (2 * r)
        yc = o.y1 + r - R
        a = halb or math.asin(h / R) * 1.16
    else:
        R, yc = h, o.y1
        a = halb or math.radians(80)
    n = 2 * len(L) - 1
    st = 2 * a / n
    out = []
    for i in range(n):
        j = abs(i - n // 2)
        a0, a1 = -a + st * i, -a + st * (i + 1)
        P = lambda q, t: (o.c + math.sin(q) * t, yc + math.cos(q) * t)
        ro = R + L[j]
        p = [P(a0, R + .005), P(a0, ro), P(a1, ro), P(a1, R + .005)]
        if j == 0 and schluss:
            if mitte is None:
                # Diamantquader als Schlussstein
                stein4(g, w, p, d, .06, alt - .1, rng, rand=.03)
                q = [(o.c + (x - o.c) * .80, yc + (y - yc) * .97 + (.06 if y < yc + R + .2 else 0)) for x, y in p]
                stein4(g, w, q, d + .06, .14, alt - .25, rng, mat='Stone', rand=.12, ash=0)
            else:
                mitte(p)
        else:
            stein4(g, w, p, d, aus, alt, rng)
        ys = [y for _, y in p]
        for y in np.arange(min(ys), max(ys), .12):
            m = max((abs(p[u][0] + (p[v][0] - p[u][0]) * (y - p[u][1]) / (p[v][1] - p[u][1]) - o.c) for u, v in ((0, 1), (1, 2), (2, 3), (3, 0)) if (p[u][1] - y) * (p[v][1] - y) <= 0 and abs(p[u][1] - p[v][1]) > 1e-6), default=0)
            out.append((o.c - m, o.c + m, y - .06, y + .06))
    return out


# ---------------------------------------------------------------- Kleinteile
def rautengitter(g, w, o, d, step=.21, m=1.35, br=.020, y1=None, mat='EisenHell'):
    """Fenstergitter aus gekreuzten Flachstäben, auf die Öffnung zugeschnitten"""
    vor, g.grp = g.grp, 'nah'
    t = np.linspace(o.a + .012, o.b - .012, 41)
    ob = o.hi(t) - .012 if y1 is None else np.minimum(o.hi(t), y1)
    H = o.top - o.y0
    n = int((o.w * m + H) / (step * m)) + 2
    for q in (1, -1):
        for i in range(n):
            y = o.y0 - o.w * m + i * step * m + m * ((t - o.a) if q > 0 else (o.b - t))
            ok = (y >= o.y0) & (y <= ob)
            if ok.sum() < 2:
                continue
            j = np.nonzero(ok)[0]
            a, b = np.array([t[j[0]], y[j[0]]]), np.array([t[j[-1]], y[j[-1]]])
            v = (b - a) / np.linalg.norm(b - a) * br / 2
            e = np.array([-v[1], v[0]])
            X = np.array([a - e, a + e, b + e, b - e])
            V, N = w.map(X[:, 0], X[:, 1], np.full(4, d + (.008 if q > 0 else 0)), np.repeat([[0, 0, 1.0]], 4, 0))
            g.add(mat, V, N, X, [(0, 1, 2), (0, 2, 3)], **N0)
    g.grp = vor


def perlen(g, w, a, b, d, step=.13, r=.035, alt=.5, h=None):
    """Perl- oder Eierstab zwischen zwei Wandpunkten [(s, y)]: je Glied eine kleine vierseitige Kuppe"""
    vor, g.grp = g.grp, 'nah'
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    n = max(1, int(L / step))
    t = (b - a) / L
    e = np.array([-t[1], t[0]])
    h = h or r
    V, N, F = [], [], []
    for i in range(n):
        c = a + t * L * (i + .5) / n
        j = len(V)
        for p, q in ((-t * r * 1.15, -t), (e * h, e), (t * r * 1.15, t), (-e * h, -e)):
            V.append((*(c + p), d))
            N.append((q[0] * .75, q[1] * .75, .66))
        V.append((*c, d + r * .9))
        N.append((0, 0, 1))
        F += [(j, j + 1, j + 4), (j + 1, j + 2, j + 4), (j + 2, j + 3, j + 4), (j + 3, j, j + 4)]
    V, N = np.array(V), np.array(N)
    P, M = w.map(V[:, 0], V[:, 1], V[:, 2], N)
    g.add('Stone', P, M, V[:, :2], F, **k_(alt))
    g.grp = vor


def rahmenfeld(g, w, a, b, y0, y1, d, t=.035, br=.07, alt=.4, tief=True):
    """profilierter Rahmen auf einer Fläche (Füllung von Pilastern, Brüstungen und Attiken)"""
    c = [(a, y0), (a, y1), (b, y1), (b, y0)]
    g.sweep('Stone', c, [(0, d), (0, d + t), (-br * .4, d + t), (-br * .7, d + t * .35), (-br, d + .002)], w=w, plane='v', closed=True, **k_(alt))


def maeander(g, w, s0, s1, y0, y1, d, alt=.45):
    """Mäanderband als flaches Relief (nur in der Nähe)"""
    vor, g.grp = g.grp, 'nah'
    h = y1 - y0
    n = max(1, int(round((s1 - s0) / (h * 1.25))))
    q, t = (s1 - s0) / n, h * .13
    for i in range(n):
        x = s0 + i * q
        for a, b, u, v in ((0, 1, 0, t), (0, t / q, 0, h), (0, .78, h - t, h), (.78 - t / q, .78, h * .30, h), (.36, .78, h * .30, h * .30 + t), (.36, .36 + t / q, h * .30, h * .66)):
            g.box(w, x + a * q, x + b * q, y0 + u, y0 + v, d, d + .025, faces='flrt', **k_(alt))
    g.grp = vor


def tropfenkonsole(g, w, s, y0, y1, d, br=.30, aus=.20, alt=.5):
    """Hängekonsole im Fries unter dem zweiten Obergeschoss: Platte, zwei Schlitze, Voluten, Tropfen"""
    if lmlib.FLACH:
        return
    h = y1 - y0
    a, b = s - br / 2, s + br / 2
    g.sweep('Stone', [(a, 0), (b, 0)], [(d, y0 + .26 * h), (d + aus * .45, y0 + .28 * h), (d + aus * .55, y0 + .42 * h), (d + aus * .55, y0 + .78 * h), (d + aus, y0 + .86 * h), (d + aus, y1), (d, y1)], w=w, caps=True, **k_(alt))
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.scheibe(w, s + q * br * .28, y0 + .80 * h, [(br * .22, d + aus * .5), (br * .22, d + aus * 1.05), (0, d + aus * 1.08)], 7, **k_(alt))
        g.box(w, s + q * br * .22 - .02, s + q * br * .22 + .02, y0 + .40 * h, y0 + .70 * h, d, d + aus * .75, faces='flr', **k_(alt))
    g.grp = vor
    x, z = w.xz(s, d + aus * .28)
    g.lathe('Stone', (x, z), [(0, y0), (br * .16, y0 + .07 * h), (br * .30, y0 + .20 * h), (br * .36, y0 + .28 * h)], 7, **k_(alt + .1))


def wandpilaster(g, w, s, wd, p, y0, y1, d=0.0, alt=.42, hb=.36, hc=.30, fuell=True):
    """breiter Wandpfeiler mit Rahmenfüllung, Blattkapitell als Wulst"""
    a, b = s - wd / 2, s + wd / 2
    g.box(w, a, b, y0, y1, d, d + p, faces='flr', **k_(alt))
    c = [(a, d), (a, d + p), (b, d + p), (b, d)]
    g.sweep('Stone', c, [(.07, y0), (.07, y0 + hb * .5), (.03, y0 + hb * .72), (.05, y0 + hb * .82), (0, y0 + hb)], w=w, **k_(alt + .15))
    g.sweep('Stone', c, [(0, y1 - hc), (.025, y1 - hc + .03), (0, y1 - hc + .06), (.05, y1 - hc * .30), (.10, y1 - hc * .22), (.10, y1), (0, y1)], w=w, **k_(alt + .1))
    perlen(g, w, (a, y1 - hc * .52), (b, y1 - hc * .52), d + p + .01, .115, .05, alt + .05, .075)
    if fuell:
        rahmenfeld(g, w, a + .13, b - .13, y0 + hb + .12, y1 - hc - .10, d + p, .03, .06, alt)


def holzkreuz(g, w, o, dq, yk, mitte=True, st=.085, unten=True):
    """Fensterkreuz: kräftiger Kämpfer, darunter Mittelpfosten"""
    h = o.half(yk)
    g.box(w, o.c - h, o.c + h, yk - st * .7, yk + st * .7, dq, dq + .11, 'Rahmen', faces='ftb', **N0)
    if mitte:
        g.box(w, o.c - st / 2, o.c + st / 2, o.y0 if unten else yk, yk if unten else float(o.hi(o.c)), dq, dq + .09, 'Rahmen', faces='flr', **N0)


# ---------------------------------------------------------------- Fensterachsen der drei Platzseiten
def sockelgeschoss(g, w, s0, s1, d, fuss, rng, spiegel=(), alt=.74, enden=(False, False), diamant=(), frei=(), vor=False):
    """Sockel: Granitstufe, Karnies, eine Schicht großer Bruchquader, zinkgedeckte Abdeckplatte"""
    st = [(s0, s1)]
    for a, b in frei:
        # Hinterlage in den Aussparungen: neben den Portalpfeilern bleibt sonst ein Spalt ins Innere
        for u, v in ((a - .1, a + .35), (b - .35, b + .1)):
            g.rect(w, u, v, fuss, 2.45, d - .12, **k_(alt))
        st = [x for p, q in st for x in ([(p, q)] if b <= p or a >= q else [(p, a)] * int(a > p + .05) + [(b, q)] * int(b < q - .05))]
    for p, q in st:
        zug = w.zug([(p, q, d)], enden[0] and p == s0, enden[1] and q == s1)
        k = dict(caps=not (enden[0] or enden[1]))
        g.sweep('Stone', zug, [(.46, fuss), (.46, .30)], age=.93, ash=.9)
        g.sweep('Stone', zug, SOCKEL, age=.90, ash=0, **k)
        g.sweep('Stone', zug, SOCKELDECKE, age=.72, ash=0, **k)
        g.sweep('Zink', zug, [(.485, 1.90), (.485, 1.935), (.12, 2.10)], **N0, **k)
        g.sweep('Stone', zug, [(.12, 2.02), (.20, 2.06), (.18, 2.20), (.14, 2.30)], age=.80, ash=0, **k)
        aus = (p == s0) * vor, (q == s1) * vor       # nur die Enden an der Risalitkante, nicht die an der Aussparung
        rueckwand(g, w, p - .228 * aus[0], q + .228 * aus[1], .74, 1.66, d + .228)
        for e, f in ((enden[0] and p == s0, 'l'), (enden[1] and q == s1, 'r')):
            if not e:                                    # freies Ende neben einem Portal: Stirn zwischen Karnies und Abdeckplatte
                t = w.t[0] * (1 if f == 'r' else -1)
                g.poly('Stone', [(w.xz(u, d + v)[0], y, w.xz(u, d + v)[1]) for v, y in [(0, 1.55)] + SOCKELDECKE + [(.12, 2.10), (.12, 2.30), (0, 2.45)] for u in ((q if f == 'r' else p),)], n=(t[0], 0, t[1]), age=.8, ash=0)
                wangen(g, w, p, q, fuss, 2.10, d - .1, d + .228, 'Stone', f, age=.85, ash=0)
        a, b = ecken(w, p, q, d + .24)[:2]
        a, b = a - .24 * aus[0], b + .24 * aus[1]
        reihe(g, w, a, b, .80, 1.60, d + .24, [(s - .34, s + .34, 0, 3) for s in diamant], 1.42, .2, .11, alt, rng)
    for s in diamant:
        stein4(g, w, [(s - .33, .81), (s - .33, 1.59), (s + .33, 1.59), (s + .33, .81)], d + .24, .06, alt, rng, mat='Stone', ash=0, rand=.05)
        stein4(g, w, [(s - .20, 1.0), (s - .20, 1.42), (s + .20, 1.42), (s + .20, 1.0)], d + .30, .11, alt + .1, rng, mat='Stone', ash=0, rand=.10)


def eg_fenster(g, w, s, d, rng, br=2.05, y0=2.50, y1=4.95, rise=.45, alt=.70):
    """vergittertes Stichbogenfenster mit sieben Bogensteinen; d = Rustikaebene"""
    o = Op(s, br, y0, y1, 'seg', rise)
    g.raum = 5
    g.fenster(w, o, .66, d=d + .03, frame=None, cols=1, rows=1, rahmen=.10, glas='GlasHaus', holz='Rahmen', **k_(alt - .1))
    holzkreuz(g, w, o, d - .61, y0 + (y1 - y0) * .66)
    g.sweep('Stone', o.contour(), [(.13, d - .01), (.13, d + .035), (0, d + .035)], w=w, plane='v', caps=True, **k_(alt - .2))
    g.box(w, o.a - .30, o.b + .30, y0 - .20, y0, d, d + .10, faces='flrt', **k_(alt + .1))
    rautengitter(g, w, o, d - .12)
    sp = faecher(g, w, o, d, [1.17, 1.08, .92, .62], alt, rng, halb=math.radians(56))
    return o, sp + [(o.a - .13, o.b + .13, 0, y1 + .1)]


def erdgeschoss_(g, w, s0, s1, d, rng, fen=(), sperr=(), ops=(), alt=.70, y0=2.30, y1=6.08, vor=0.0):
    """Bossenmauerwerk mit Öffnungen; fen = Fensterachsen"""
    O, sp = list(ops), list(sperr)
    for s in fen:
        o, q = eg_fenster(g, w, s, d, rng, alt=alt)
        O.append(o)
        sp += q
    rueckwand(g, w, s0, s1, y0 - .3, y1 + .05, d - .012, O, vor=max(0, vor - .012))
    a, b = ecken(w, s0, s1, d)[:2]
    a, b = a - vor, b + vor
    bossenwand(g, w, a, b, y0, y1, d, sp, .4725, 1.0, alt, rng)


def og_fenster(g, w, s, d, saeule=False, alt=.36, rng=None):
    """Hauptgeschoss: hohes Fenster in einer Ädikula mit Dreiecksgiebel; saeule: Dreiviertelsäulen statt Pilaster (Risalite)"""
    br, y0, y1 = (1.95, 7.55, 11.02) if saeule else (1.80, 7.42, 10.86)
    x0 = 1.46 if saeule else 1.27
    g.raum = 5
    o = Op(s, br, y0, y1)
    g.fenster(w, o, .46, d=d, frame=[(.30, 0), (.30, .06), (.25, .09), (.12, .09), (.09, .04), (0, .04)], cols=1, rows=1, rahmen=.09, glas='GlasHaus', holz='Rahmen', **k_(alt))
    holzkreuz(g, w, o, d - .44, y0 + (y1 - y0) * .715)
    for q in (-1, 1):
        perlen(g, w, (s + q * (br / 2 + .185), y0 + .1), (s + q * (br / 2 + .185), y1), d + .09, .15, .05, alt + .1)
    g.box(w, s - x0 - .30, s + x0 + .30, 7.04, y0 - .10, d, d + .10, faces='flrtb', **k_(alt + .08))
    g.box(w, o.a - .02, o.b + .02, y0 - .10, y0, d, d + .16, faces='flrtb', **k_(alt + .2))
    yk = 11.66 if not saeule else 11.62
    for q in (-1, 1):
        x = s + q * x0
        if saeule:
            g.box(w, x - .29, x + .29, 7.04, 7.46, d, d + .52, faces='flrt', c=.02, **k_(alt + .15))
            g.column((x, d + .27), .205, 7.46, 11.62, w=w, hc=.52, segs=16, age=alt + .06, ash=0)
        else:
            g.box(w, x - .22, x + .22, 7.04, 7.44, d, d + .23, faces='flrt', c=.02, **k_(alt + .15))
            g.box(w, x - .17, x + .17, 7.44, 11.06, d, d + .16, faces='flr', **k_(alt))
            vor, g.grp = g.grp, 'nah'
            for u in (-.10, -.033, .033, .10):          # Kanneluren als schmale Stege
                g.box(w, x + u - .013, x + u + .013, 7.62, 10.92, d + .16, d + .182, faces='flr', **k_(alt + .05))
            g.grp = vor
            g.capital(w, x, 11.06, .60, .34, .16, age=alt + .1, ash=0)
    # Gebälk zwischen den Stützen, Gesims und Giebel darüber
    t = d + (.12 if saeule else .10)
    g.sweep('Stone', w.teil(s - x0 + .14, s + x0 - .14), [(t - .12, y1 + .13), (t, y1 + .14), (t, y1 + .30), (t + .04, y1 + .32), (t + .04, yk - .22), (t + .09, yk - .15), (t + .09, yk), (t - .12, yk)], **k_(alt + .05))
    a = x0 + (.34 if saeule else .30)
    v = .46 if saeule else .19
    P = [w.xz(s - a, d), w.xz(s - a, d + v), w.xz(s + a, d + v), w.xz(s + a, d)]
    h = 12.28 if saeule else 11.66
    if saeule:
        g.sweep('Stone', P, [(0, 11.62), (.03, 11.63), (.03, 11.86), (.06, 11.88), (.06, 12.0), (0, 12.03), (0, 12.22), (.06, 12.28)], **k_(alt + .05))
    wangen(g, w, s - a, s + a, 11.62 if saeule else h, h, d - .05, d + v, faces='b', **k_(alt + .1))       # Untersicht
    g.sweep('Stone', P, [(0, h), (.05, h + .03), (.05, h + .10), (.22, h + .13), (.24, h + .24), (.29, h + .29), (-.3, h + .31)], **k_(alt + .22))
    vor, g.grp = g.grp, 'nah'
    n = int(2 * a / .17)
    for i in range(n):
        x = s - a + 2 * a * (i + .5) / n
        g.box(w, x - .045, x + .045, h + .03, h + .12, d + v, d + v + .15, faces='flrb', **k_(alt + .1))
    g.grp = vor
    rise = 1.06 if saeule else .98
    haube(g, w, s, h + .24, 2 * (a + .26), 'drei', rise, .24, v + .36, **k_(alt + .28))
    giebelfeld(g, w, s, h + .26, 2 * a, rise * .92, d + v - .06, alt + .25)
    stein4(g, w, [(s - a * .52, h + .33), (s, h + rise * .70), (s + .01, h + rise * .70), (s + a * .52, h + .33)], d + v - .06, .05, alt + .1, rng, mat='Stone', ash=0, rand=.05)
    # Zinkabdeckung der Giebelschrägen
    e = a + .28
    for q in (-1, 1):
        A, B = (s + q * (e + .03), h + .50), (s, h + .24 + rise + .275)
        g.poly('Zink', [(*w.xz(A[0], d)[:1], A[1], w.xz(A[0], d)[1]), (w.xz(A[0], d + v + .39)[0], A[1], w.xz(A[0], d + v + .39)[1]), (w.xz(B[0], d + v + .39)[0], B[1], w.xz(B[0], d + v + .39)[1]), (w.xz(B[0], d)[0], B[1], w.xz(B[0], d)[1])], n=_oben(w, q, rise, e), **N0)
    return o


def _oben(w, q, rise, e):
    p, n = w.at(np.array([1.0]))
    t = np.array([n[0, 1], 0, -n[0, 0]])
    t = t if abs((w.at(np.array([2.0]))[0] - p)[0] @ [t[0], t[2]] - 1) < .01 else -t
    v = t * q * rise + np.array([0, e, 0])
    return tuple(v / np.linalg.norm(v))


def doppelfenster(g, w, s, d, alt=.36, pil=1.95):
    """zweites Obergeschoss: zwei Fenster mit Herme dazwischen, außen je ein Wandpfeiler"""
    g.raum = 5
    O = []
    for q in (-1, 1):
        o = Op(s + q * .77, 1.10, 14.24, 16.74)
        g.fenster(w, o, .44, d=d, frame=[(.12, 0), (.12, .04), (.03, .04), (0, .0)], cols=1, rows=1, rahmen=.075, glas='GlasHaus', holz='Rahmen', **k_(alt))
        holzkreuz(g, w, o, d - .42, 15.95, st=.07, mitte=False)
        O.append(o)
        # Ohren des Sturzes
        g.box(w, s + q * .30 - (.0 if q > 0 else 1.18), s + q * .30 + (1.18 if q > 0 else 0), 16.86, 17.0, d, d + .06, faces='flrtb', **k_(alt + .05))
        wandpilaster(g, w, s + q * pil, .78, .13, 14.12, 17.25, d, alt + .02)
        for u in (-.24, .24):
            tropfenkonsole(g, w, s + q * pil + u, 12.86, 13.64, d + .02, alt=alt + .12)
    # Herme: Konsole, nach unten verjüngter Schaft, Blattmaske
    g.box(w, s - .19, s + .19, 14.24, 14.60, d - .10, d + .13, faces='flrt', c=.02, **k_(alt + .1))
    stein4(g, w, [(s - .10, 14.60), (s - .16, 16.20), (s + .16, 16.20), (s + .10, 14.60)], d - .06, .15, alt, np.random.default_rng(3), mat='Stone', ash=0, rand=.02)
    g.box(w, s - .17, s + .17, 16.20, 16.26, d - .06, d + .13, faces='flrtb', **k_(alt + .1))
    x, z = w.xz(s, d + .06)
    g.fig('maske', x, 16.30, z, w.yaw(s), .36)
    g.box(w, s - .20, s + .20, 16.68, 16.86, d - .08, d + .14, faces='flrtb', c=.02, **k_(alt + .1))
    maeander(g, w, s - 1.40, s - .12, 13.10, 13.44, d + .02, alt + .1)
    maeander(g, w, s + .12, s + 1.40, 13.10, 13.44, d + .02, alt + .1)
    return O


def eierstab(g, w, s0, s1, d, alt=.55, y=18.17):
    perlen(g, w, (s0, y), (s1, y), d + .10, .215, .085, alt, .10)


def hauptgesims(g, w, st, links=False, rechts=False, alt=.62, caps=False, attika=True, prof=HAUPT):
    """Gebälk der Flügel mit Kragsteinen, Eierstab, Traufattika"""
    Z = w.zug(st, links, rechts)
    g.sweep('Stone', Z, prof, caps=caps, **k_(alt))
    g.sweep('Zink', Z, [(.955, 18.97), (.955, 18.995), (.05, 19.155)], caps=caps, **N0)
    if attika:
        einspringend(g, 'Stone', w, st, links, rechts, ATTIKA, caps, **k_(.84))
    for s0, s1, d in st:
        eierstab(g, w, s0 + .02, s1 - .02, d, alt)
        a, b = s0 - (.18 if links and s0 < .1 else -.12), s1 + (.18 if rechts and s1 > w.L - .1 else -.12)
        modillons(g, [w.xz(max(.0, a), d), w.xz(min(w.L, b), d)], 18.31, 18.59, .17, .66, .63, .21, alt, .16)


def fluegel(g, w, s0, s1, achsen, d, rng, pil=1.95, alt=.36, eg=True, sperr=(), ops=(), egfen=None):
    """Fassadenabschnitt zwischen Eckblock und Risalit"""
    erdgeschoss_(g, w, s0, s1, d + .10, rng, achsen if egfen is None else egfen, sperr, ops)
    O = [og_fenster(g, w, s, d, rng=rng, alt=alt) for s in achsen]
    lochwand(g, w, s0, s1, 7.0, 12.70, O, d=d, mat='Stone', age=alt - .06, ash=1)
    g.box(w, s0, s1, 7.02, 7.34, d, d + .05, faces='ft', **k_(alt + .1))
    sp = [(s - 1.49, s + 1.49, 0, 20) for s in achsen]
    for i, (a, b) in enumerate(BAND):
        reihe(g, w, s0, s1, a, b, d, sp, 1.02, .5 * (i % 2), .075, .72, rng)
    O = []
    for s in achsen:
        O += doppelfenster(g, w, s, d, alt, pil)
    lochwand(g, w, s0, s1, 14.0, 17.28, O, d=d, mat='Stone', age=alt, ash=1)
    # Blendfelder zwischen den Wandpfeilern
    x = [s0] + [q for s in achsen for q in (s - pil - .39, s + pil + .39)] + [s1]
    for a, b in zip(x[::2], x[1::2]):
        if b - a > .7:
            rahmenfeld(g, w, a + .14, b - .14, 14.62, 16.88, d, .03, .07, alt + .05)


def eckblock(g, w, s0, s1, rng, d=0.0, alt=.38, eg=True, tuer_=None, bild=True, sperr=(), ops=(), aussen='beide'):
    """Eckbau: Quaderkanten mit Bruchsteinbändern, Konsolfries, oben ein gerahmtes Bildfeld zwischen Wandpfeilern"""
    if eg:
        erdgeschoss_(g, w, s0, s1, d + .10, rng, (), sperr, ops)
    g.rect(w, s0, s1, 7.0, 12.70, d, age=alt - .05, ash=1)
    g.box(w, s0, s1, 7.02, 7.34, d, d + .05, faces='ft', **k_(alt + .1))
    m = min(1.35, (s1 - s0) * .30)
    for i, (a, b) in enumerate(BAND):
        for p, q in ((s0, s0 + m - .22 * (i % 2)), (s1 - m + .22 * (i % 2), s1)):
            reihe(g, w, p, q, a, b, d, (), 1.6, 0, .075, .72, rng)
        g.box(w, s0 + m, s1 - m, b - .02, b + .015, d - .03, d + .012, faces='ftb', **k_(alt + .2))
    n = max(2, int(round((s1 - s0) / .72)))
    for i in range(n):
        tropfenkonsole(g, w, s0 + (s1 - s0) * (i + .5) / n, 12.86, 13.64, d + .02, alt=alt + .12)
    g.rect(w, s0, s1, 14.0, 17.28, d, age=alt, ash=1)
    pw = min(.80, (s1 - s0) * .17)
    for s in (s0 + pw / 2, s1 - pw / 2):
        wandpilaster(g, w, s, pw, .13, 14.12, 17.25, d, alt + .02)
    if bild:
        a, b = s0 + pw + .22, s1 - pw - .22
        g.sweep('Stone', [(a, 14.50), (a, 16.70), (b, 16.70), (b, 14.50)], [(0, d), (0, d + .06), (-.07, d + .06), (-.12, d + .02), (-.15, d + .003)], w=w, plane='v', closed=True, **k_(alt + .05))
        maeander(g, w, a, b, 16.80, 17.02, d, alt + .05)


def eckwangen(g, w, s0, s1, d, alt=.46):
    """schmale Seitenflächen der Eckbauten neben den zurückliegenden Flügeln (Flucht d); s0, s1 = innere Kanten der Eckbauten"""
    for u in (Wand([w.xz(s0, 0), w.xz(s0, d)]), Wand([w.xz(s1, d), w.xz(s1, 0)])):
        g.rect(u, 0, u.L, .4, 19.0, 0, age=alt, ash=1)


# ---------------------------------------------------------------- oberes Geschoss der Risalite: Bogenfenster mit kleinen Säulen
def bogenfenster(g, w, s, d, alt=.38, br=1.97, y0=14.46, y1=17.45, aussen=.58, saeulen=True, schluss=True, dep=.55):
    o = Op(s, br, y0, y1, 'arch', n=14)
    r = br / 2
    g.raum = 5
    g.fenster(w, o, dep, d=d, frame=None, cols=1, rows=1, rahmen=.09, glas='GlasHaus', holz='Rahmen', **k_(alt))
    holzkreuz(g, w, o, d - dep + .02, y1 - .12)
    g.box(w, s - .045, s + .045, y1 - .1, y1 + r * .42, d - dep + .02, d - dep + .10, 'Rahmen', faces='flrt', **N0)
    # Archivolte, darunter Kämpfer auf kleinen Säulen
    bg = Op(s, br, y1 + .02, y1 + .02, 'arch', n=16)
    c = [(s - r * math.cos(t), y1 + .02 + r * math.sin(t)) for t in np.linspace(0, math.pi, 17)]
    g.sweep('Stone', c, [(aussen, d), (aussen, d + .12), (aussen * .86, d + .16), (aussen * .72, d + .13), (aussen * .66, d + .10), (aussen * .34, d + .10), (aussen * .30, d + .06), (.04, d + .06), (0, d)], w=w, plane='v', caps=True, **k_(alt + .05))
    for q in (-1, 1):
        x = s + q * (r + aussen * .52)
        a, b = sorted((s + q * r, s + q * (r + aussen + .02)))
        g.sweep('Stone', [w.xz(a, d - .02), w.xz(a, d + .16), w.xz(b, d + .16), w.xz(b, d - .02)], [(0, y1 - .30), (.03, y1 - .28), (.03, y1 - .16), (.09, y1 - .08), (.09, y1 + .02), (-.1, y1 + .03)], **k_(alt + .15))
        if saeulen:
            g.box(w, x - .23, x + .23, y0 - .04, y0 + .10, d, d + .36, faces='flrtb', **k_(alt + .2))
            g.column((x, d + .16), .155, y0 + .10, y1 - .30, w=w, hc=.40, segs=12, age=alt + .1, ash=0)
        else:
            g.box(w, x - .2, x + .2, y0, y1 - .30, d, d + .10, faces='flr', **k_(alt))
    if schluss:
        schlussstein(g, w, s, y1 + r + .02, y1 + r + aussen + .34, .40, .26, .24, alt + .1, d0=d)
        x, z = w.xz(s, d + .20)
        g.fig('maske', x, y1 + r + .14, z, w.yaw(s), .52)
    return o


def zwickel(g, w, s, d, r, y1, hb, yo, alt=.55):
    """Blattranken in den Zwickeln über einem Bogen (r = Außenradius)"""
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        e = s + q * (hb - .16)
        ym = y1 + r * .62
        akanthus_(g, w, [(e, y1 + .15), (e - q * .03, ym), (s + q * r * .84, yo - .30), (s + q * r * .60, yo - .16)], .035, .02, .17, d, alt=alt)
        g.scheibe(w, e - q * .12, yo - .28, [(.15, d), (.15, d + .05), (.09, d + .08), (0, d + .10)], 9, **k_(alt))
    g.grp = vor


# ---------------------------------------------------------------- Dach
def gratpunkt(e, d, y):
    """Punkt auf der Winkelhalbierenden der Ecke e, d waagerecht hinter beiden Fluchten"""
    i = FOLGE.index(e)
    p, c, q = ECK[FOLGE[i - 1]], ECK[e], ECK[FOLGE[(i + 1) % 4]]
    a, b = (c - p) / np.linalg.norm(c - p), (q - c) / np.linalg.norm(q - c)
    n1, n2 = np.array([-a[1], a[0]]), np.array([-b[1], b[0]])
    x = c + np.linalg.solve(np.array([n1, n2]), np.array([d, d]))
    return (float(x[0]), y, float(x[1]))


def dachflaeche(g, a, b, mat='Biber', von=DACH0, bis=DACH1):
    """Dachschräge einer Seite zwischen den beiden Graten, in Streifen, damit die Verdeckung nicht über die ganze Länge verschmiert"""
    P = [np.array(gratpunkt(a, *von)), np.array(gratpunkt(b, *von)), np.array(gratpunkt(b, *bis)), np.array(gratpunkt(a, *bis))]
    n = max(1, int(np.linalg.norm(P[1] - P[0]) / 6))
    for i in range(n):
        u, v = i / n, (i + 1) / n
        g.dach(mat, [tuple(P[0] * (1 - u) + P[1] * u), tuple(P[0] * (1 - v) + P[1] * v), tuple(P[3] * (1 - v) + P[2] * v), tuple(P[3] * (1 - u) + P[2] * u)], **k_(.30))
    return P


def dachrand(g, w, a, b):
    """Blechrinne hinter der Attika, Schneefang, Firstblech"""
    einspringend(g, 'ZinkDach', w, [(0, w.L, 0)], True, True, [(-.90, 20.26), (-1.12, 20.26)], **k_(.4))
    p, q = np.array(gratpunkt(a, DACH1[0], DACH1[1] + .05)), np.array(gratpunkt(b, DACH1[0], DACH1[1] + .05))
    g.tube('ZinkDach', [tuple(p), tuple(q)], .11, 6, **k_(.5))
    vor, g.grp = g.grp, 'nah'
    f = .07
    y = DACH0[1] + (DACH1[1] - DACH0[1]) * f + .16
    d = DACH0[0] + (DACH1[0] - DACH0[0]) * f
    g.tube('Eisen', [gratpunkt(a, d, y), gratpunkt(b, d, y)], .02, 4, **N0)
    p, q = np.array(gratpunkt(a, d, y)), np.array(gratpunkt(b, d, y))
    n = int(np.linalg.norm(q - p) / 1.0)
    for i in range(1, n):
        c = p + (q - p) * i / n
        g.tube('Eisen', [(c[0], c[1] - .16, c[2]), (c[0], c[1] + .03, c[2])], .012, 4, **N0)
    g.grp = vor


def balkon(g, w, s, d, br=4.0, alt=.62):
    """Austritt vor den Säulen der Risalitfenster: Platte auf zwei Volutenkonsolen"""
    a, b = s - br / 2, s + br / 2
    g.sweep('Stone', [w.xz(a, d), w.xz(a, d + .62), w.xz(b, d + .62), w.xz(b, d)], [(-.1, 6.54), (.0, 6.56), (.02, 6.68), (.10, 6.74), (.12, 6.90), (.12, 6.98), (-.5, 7.05)], **k_(alt))
    for q in (-1, 1):
        x = s + q * 1.46
        g.sweep('Stone', [(x - .24, 0), (x + .24, 0)], [(d, 5.92), (d + .14, 5.93), (d + .26, 6.02), (d + .24, 6.14), (d + .20, 6.24), (d + .30, 6.38), (d + .56, 6.46), (d + .60, 6.52), (d + .60, 6.58), (d, 6.58)], w=w, caps=True, **k_(alt + .05))
        vor, g.grp = g.grp, 'nah'
        for u in (-.245, .245):
            g.scheibe(w, x, 6.10, [(.10, d + .27), (.06, d + .30), (0, d + .31)], 8, **k_(alt))
        x0, z0 = w.xz(x, d + .28)
        _, n = w.at(np.array([x]))
        g.leaf((x0, 6.42, z0), (n[0, 0], 0, n[0, 1]), (0, -1, 0), .44, .34, .12, 'Stone', nu=3, nv=4, **k_(alt))
        g.grp = vor


# ---------------------------------------------------------------- Risalite
GEBAELK = [(0, 19.62), (.05, 19.62), (.05, 19.76), (.09, 19.78), (.09, 19.92), (.15, 19.98), (.15, 20.06), (.02, 20.10), (.02, 20.86), (.06, 20.88), (.16, 21.05), (.18, 21.08), (.18, 21.36),
           (.66, 21.38), (.68, 21.56), (.73, 21.60), (.80, 21.75), (.83, 21.79), (.83, 21.85), (-.5, 22.02)]
GEBAELKZINK = [(.835, 21.84), (.835, 21.865), (-.5, 22.035)]
GURT3 = [(0, 13.98), (.06, 14.0), (.10, 14.10), (.24, 14.14), (.26, 14.28), (.30, 14.32), (.30, 14.38), (.0, 14.44)]


def wange(g, us, y0, y1, dw, ds, hoehe, lang=1.0, aus=.07, alt=.70, rng=None, versatz=True):
    """Quader und Rückwand auf den beiden Seiten eines Vorsprungs, vorn um die eigene Tiefe verlängert, damit die Kante schließt"""
    n = max(1, int(round((y1 - y0) / hoehe)))
    h = (y1 - y0) / n
    for i, u in enumerate(us):
        a, b = (0, u.L + 1) if i == 0 else (-1, u.L)
        z = lambda d: (max(a, -d), min(b, u.L + d))
        g.rect(u, *z(dw), y0 - .06, y1 + .06, dw, **k_(.92))
        for j in range(n):
            reihe(g, u, *z(ds), y0 + j * h, y0 + (j + 1) * h, ds, (), lang, .5 * (j % 2) if versatz else 0, aus, alt, rng)


def wangen_risalit(w, s0, s1, d, fd):
    """die beiden Seitenwände eines Vorsprungs, jeweils von außen gesehen links nach rechts"""
    return [Wand([w.xz(s0, fd), w.xz(s0, d)]), Wand([w.xz(s1, d), w.xz(s1, fd)])]


def risalit_unten(g, w, s0, s1, d, fd, rng, fen=(), diamant=(), frei=(), sperr=(), ops=(), oben=22.0, fuss=-1.3):
    """Sockel, Bossengeschoss und Seitenwände eines Risalits samt umlaufenden Gurten. Gibt Seitenwände und Linienzug zurück"""
    sei = wangen_risalit(w, s0, s1, d, fd)
    zug = [w.xz(s0, fd), w.xz(s0, d), w.xz(s1, d), w.xz(s1, fd)]
    for u in sei:
        g.rect(u, 0, u.L, 1.9, oben, 0, age=.40, ash=1)
        for a, b in BAND:
            reihe(g, u, 0, u.L, a, b, 0, (), 1.6, 0, .075, .72, rng)
    wange(g, sei, 2.30, 6.08, .088, .10, .4725, rng=rng)
    wange(g, sei, .80, 1.60, .228, .24, .8, 1.6, .11, .74, rng, False)
    sockelgeschoss(g, w, s0, s1, d, fuss, rng, diamant=diamant, frei=frei, vor=True)
    # die Seiten des Sockels: bis zur Aussparung um die Ecke geführt, damit die Profile auf Gehrung schließen
    z = [zug] if not frei else [[zug[0], zug[1], w.xz(s0 + .02, d)], [w.xz(s1 - .02, d), zug[2], zug[3]]]
    for q in z:
        for m, pr, a in (('Stone', [(.46, fuss), (.46, .30)] + SOCKEL, .92), ('Stone', SOCKELDECKE, .72), ('Zink', [(.485, 1.90), (.485, 1.935), (.12, 2.10)], 0), ('Stone', [(.12, 2.02), (.20, 2.06), (.18, 2.20), (.14, 2.30)], .8)):
            g.sweep(m, q, pr, **k_(a))
    erdgeschoss_(g, w, s0, s1, d + .10, rng, fen, sperr, ops, vor=.10)
    g.sweep('Stone', zug, GURT, **k_(.62))
    g.sweep('Zink', zug, [(.425, 6.895), (.425, 6.915), (.0, 7.045)], **N0)
    return sei, zug


def gebaelk(g, P, alt=.62, dy=0.0):
    """Hauptgebälk eines Risalits entlang eines Linienzugs mit Eierstab und Kragsteinen je Teilstück"""
    g.sweep('Stone', P, [(d, y + dy) for d, y in GEBAELK], **k_(alt))
    g.sweep('Zink', P, [(d, y + dy) for d, y in GEBAELKZINK], **N0)
    for i in range(len(P) - 1):
        u = Wand([P[i], P[i + 1]])
        if u.L < .3:
            continue
        a = -.12 if 0 < i else 0
        b = u.L + (.12 if i < len(P) - 2 else 0)
        # an einspringenden Ecken endet die Reihe früher
        def innen(j):
            if j <= 0 or j >= len(P) - 1:
                return False
            p, q, r = (np.array(P[j + e]) for e in (-1, 0, 1))
            t, n = q - p, r - q
            return (t[0] * n[1] - t[1] * n[0]) < 0
        a = .75 if innen(i) else a
        b = u.L - .75 if innen(i + 1) else b
        perlen(g, u, (0, 20.97 + dy), (u.L, 20.97 + dy), .09, .215, .085, alt - .07, .10)
        if b - a > .4:
            x0, x1 = max(a, 0), min(b, u.L)
            modillons(g, [u.xz(x0, 0), u.xz(x1, 0)], 21.07 + dy, 21.37 + dy, .17, .58, .66, .20, alt, .12 if u.L > 2 else .2)


def attikawand(g, w, a, b, y0, y1, h, v, alt=.80):
    """freistehende Aufsatzmauer mit Deckgesims; h Rückseite, v Vorderseite"""
    g.box(w, a, b, y0, y1, h, v, faces='flr', c=.0, **k_(alt))
    u = Wand([w.xz(b, h), w.xz(a, h)])
    g.rect(u, 0, u.L, y0, y1, 0, **k_(alt))
    P = [w.xz(a, h), w.xz(a, v), w.xz(b, v), w.xz(b, h)]
    g.sweep('Stone', P, [(0, y1 - .24), (.05, y1 - .20), (.12, y1 - .16), (.12, y1 - .02), (.09, y1), (-(v - h) / 2, y1 + .03)], closed=True, **k_(.92))
    g.sweep('Stone', P, [(.08, y0), (.08, y0 + .14), (0, y0 + .22)], closed=True, **k_(alt + .1))


def saeulenbogen(g, w, s, d, br, y0, yk, yo, alt=.36, aussen=.50):
    """Bogenfenster zwischen großen Säulen: Pfeilerchen mit Kämpfer, Archivolte, Volutenschlussstein, Scheiben in den Zwickeln"""
    o = Op(s, br, y0, yk, 'arch', n=16)
    r = br / 2
    g.raum = 5
    g.fenster(w, o, .55, d=d, frame=None, cols=1, rows=1, rahmen=.09, glas='GlasHaus', holz='Rahmen', **k_(alt))
    holzkreuz(g, w, o, d - .53, yk - .10, st=.10)
    g.scheibe(w, s, yk + .14, [(.10, d - .52), (.10, d - .40), (0, d - .38)], 8, 'Rahmen', **N0)
    c = [(s - r * math.cos(t), yk + .02 + r * math.sin(t)) for t in np.linspace(0, math.pi, 19)]
    g.sweep('Stone', c, [(aussen, d), (aussen, d + .12), (aussen * .84, d + .16), (aussen * .70, d + .12), (aussen * .36, d + .12), (aussen * .30, d + .07), (.04, d + .07), (0, d)], w=w, plane='v', caps=True, **k_(alt + .04))
    for q in (-1, 1):
        a, b = sorted((s + q * r, s + q * (r + aussen - .06)))
        g.box(w, a, b, y0 - .02, yk - .28, d, d + .10, faces='flr', **k_(alt))
        g.sweep('Stone', [w.xz(a, d - .02), w.xz(a, d + .12), w.xz(b, d + .12), w.xz(b, d - .02)], [(0, yk - .42), (.03, yk - .40), (0, yk - .36), (.0, yk - .22), (.05, yk - .18), (.09, yk - .08), (.09, yk + .02), (-.1, yk + .03)], **k_(alt + .12))
        x, y = s + q * (r + aussen) * .86, yk + (r + aussen) * .86
        g.scheibe(w, x, y, [(.24, d), (.24, d + .05), (.18, d + .06), (.14, d + .02), (0, d + .05)], 14, **k_(alt + .08))
    schlussstein(g, w, s, yk + r - .04, yo, .50, .36, .34, alt + .08, d0=d)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.scheibe(w, s + q * .20, yo - .16, [(.13, d + .30), (.13, d + .40), (.07, d + .43), (0, d + .44)], 9, **k_(alt + .1))
    g.grp = vor
    return o


def gruppe(g, w, s, d, y, was, m=1.0):
    """Bildwerkgruppe auf einem Aufsatz: Mittelfigur auf eigenem Block, Begleiter tiefer zu beiden Seiten. Alles aus dunklem Sandstein"""
    T = {'saxonia': (('al_saxonia', 0, .42, .05, 0, 3.55), ('al_putto_palme', -1.50, 0, .12, .35, 2.15), ('al_putto_schild', 1.48, 0, .12, -.35, 2.15)),
         'stadt': (('al_genius_stadt', 0, .62, .0, 0, 3.35), ('al_sitzende_a', 2.05, .0, .05, -.95, 2.15), ('al_sitzende_b', -2.05, .0, .05, .95, 2.15)),
         'elbe': (('al_genius_elbe', 0, 1.15, -.15, 0, 3.45), ('al_begleiter_a', -1.02, .0, .30, .45, 2.55), ('al_begleiter_b', 1.05, .0, .30, -.45, 2.55))}[was]
    bw, bt, bh = {'saxonia': (1.15, 1.05, .42), 'stadt': (.95, .85, .62), 'elbe': (.62, .75, 1.15)}[was]
    g.box(w, s - bw * m, s + bw * m, y, y + bh * m, d - bt * m, d + bt * m, 'Patina', faces='flrtb', c=.03, **k_(.9))
    for q in (-1, 1):
        # Felsen und Waffen schließen die Lücken zwischen Mittelblock und Begleitern
        for i in range(3):
            x, z = w.xz(s + q * (bw + .18 + .22 * i) * m, d - .12 * m)
            g.lathe('Patina', (x, z), [(.38 * m, y), (.33 * m, y + (.26 - .05 * i) * m), (.20 * m, y + (.52 - .14 * i) * m), (0, y + (.62 - .15 * i) * m)], 7, **k_(.9))
    if was == 'stadt':
        g.scheibe(w, s, y + .46, [(0, d + .70 * m), (.50 * m, d + .72 * m), (.50 * m, d + .92 * m), (.43 * m, d + .96 * m), (.40 * m, d + .90 * m), (.18 * m, d + .93 * m), (0, d + 1.02 * m)], 20, 'Patina', **k_(.9))
    for n, a, h, t, dr, gr in T:
        x, z = w.xz(s + a * m, d + t * m)
        g.fig(n, x, y + h * m, z, w.yaw(s) + dr, gr * m, 'Patina')


# ---------------------------------------------------------------- Bronzereliefs der Terrassenseite
_REL = {}


def reliefbild(name, nx, ny):
    """Höhenbild eines Reliefs (0 bis 1): Figuren werden von vorn abgetastet und in der Tiefe gestaucht. Fläche b x h in Metern nach Vorbild"""
    if (name, nx, ny) in _REL:
        return _REL[name, nx, ny]
    import figuren_alt as F
    A, H, S_, V = F.Akt, F.Heiliger, F.Sitzfigur, F.V3
    hoch = lambda q: (V(q * .23, .86, -.05), V(q * .17, 1.04, -.12))
    weit = lambda q: (V(q * .27, .74, -.04), V(q * .43, .80, -.08))
    ab = lambda q: (V(q * .20, .62, -.02), V(q * .22, .47, -.08))
    vor_ = lambda q: (V(q * .24, .66, -.06), V(q * .34, .72, -.14))
    # (Figur, x, Fuß y, Drehung um die Hochachse, Neigung in der Bildebene, Größe); b, h; Bäume (x, Höhe)
    L = {
        # Lebensalter und Paare unter Bäumen
        'lang_a': (6.1, 1.93, [(A(201, 1, *(weit(1), hoch(-1)), neig=.2, dreh=.4, haar='lang'), .75, .42, .7, -.62, 1.62), (A(202, -1, weit(1), vor_(-1), neig=.3), 1.95, .10, -.5, -.20, 1.62),
                               (A(203, 1, vor_(1), weit(-1), neig=.1, dreh=-.4), 2.80, .10, .5, .16, 1.62), (A(204, 1, hoch(1), ab(-1), neig=.3, dreh=.5, haar='lang'), 3.80, .10, .6, .05, 1.60),
                               (A(205, -1, vor_(1), hoch(-1), neig=.4), 4.45, .10, -.4, -.06, 1.55), (A(206, 1, ab(1), hoch(-1), neig=.15, haar='lang'), 5.42, .10, .1, .0, 1.66)], [(3.35, 1.8), (5.0, 1.85), (1.35, 1.6)]),
        # Mittelfigur mit ausgebreiteten Armen, Sitzende zu beiden Seiten
        'lang_b': (6.1, 1.93, [(A(211, 1, vor_(1), hoch(-1), neig=.3, haar='lang'), .62, .10, -.7, -.30, 1.55), (A(212, -1, weit(1), ab(-1), neig=.4), 1.25, .10, -.6, -.22, 1.52),
                               (S_(213, nackt=True, frau=False, haar='locken', neig=.4), 2.08, .10, -.8, .0, 1.22), (A(214, 1, weit(1), weit(-1), neig=.05, haar='lang'), 3.05, .10, .0, .0, 1.74),
                               (S_(215, haar='lang', neig=.5), 3.85, .10, .9, .0, 1.25), (S_(216, nackt=True, frau=False, haar='bart', neig=.5), 4.55, .10, -.5, .0, 1.20), (S_(217, haar='lang', neig=.3), 5.35, .12, .7, .0, 1.38)], [(.95, 1.8), (5.0, 1.8), (5.75, 1.7)]),
        'kurz_a': (2.0, 1.93, [(H(221, 1, kopf='schleier', armr=(V(.18, .62, -.05), V(.04, .66, -.17)), arml=(V(-.18, .62, -.05), V(-.05, .58, -.18))), .42, .08, .3, .03, 1.62), (H(222, -1, kopf='schleier'), 1.02, .08, .0, .0, 1.68), (H(223, 1, kopf='locken', armr=ab(1)), 1.60, .08, -.4, -.03, 1.66)], []),
        'kurz_b': (2.0, 1.93, [(A(231, 1, weit(1), ab(-1), neig=.2, haar='lang'), .42, .08, .5, -.10, 1.62), (A(232, -1, weit(1), weit(-1), neig=.1), 1.02, .08, .1, .04, 1.66), (A(233, 1, ab(1), weit(-1), neig=.3, haar='lang'), 1.60, .08, -.5, .10, 1.62)], []),
    }[name]
    b, h, fig, baum = L
    X, Y = np.meshgrid(np.linspace(0, b, nx), np.linspace(0, h, ny), indexing='ij')
    Z = np.zeros(X.shape)
    # leichte Bodenwelle und Baumstämme mit Laubwolken
    Z = np.maximum(Z, .30 * np.clip((.17 + .05 * np.sin(X * 5.1) + .03 * np.sin(X * 11.7 + 1) - Y) / .10, 0, 1))
    for x, hb in baum:
        s = np.abs(X - x - .06 * np.sin(Y * 3 + x)) / .055
        Z = np.maximum(Z, np.where(Y < hb, .26 * np.sqrt(np.clip(1 - s * s, 0, 1)), 0))
        r = np.hypot((X - x) / .52, (Y - hb + .12) / .30)
        Z = np.maximum(Z, .22 * np.clip(1 - r, 0, 1) ** .4 * (.72 + .28 * np.sin(X * 31 + 9 * np.sin(Y * 17)) * np.sin(Y * 37)) * (r < 1))
    for f, x, y0, yaw, roll, m in fig:
        # Strahlen von vorn auf die Figur
        px, py = (X - x), (Y - y0)
        ca, sa = math.cos(roll), math.sin(roll)
        ym = .5 * m
        qx, qy = px * ca + (py - ym) * sa, -px * sa + (py - ym) * ca + ym
        nah = (np.abs(qx) < .62 * m) & (qy > -.1) & (qy < 1.2 * m)
        ix = np.nonzero(nah)
        # das Bild zeigt die Figur von vorn: ihre rechte Hand (+x) liegt im Bild links
        P = np.stack([-qx[ix] / m, qy[ix] / m, np.full(len(ix[0]), -.55)], 1)
        cy, sy = math.cos(yaw), math.sin(yaw)
        T = np.zeros(len(P))
        lebt = np.ones(len(P), bool)
        for _ in range(34):
            j = np.nonzero(lebt)[0]
            if not len(j):
                break
            q = P[j] + np.array([0, 0, 1.0]) * T[j][:, None]
            q = np.stack([q[:, 0] * cy - q[:, 2] * sy, q[:, 1], q[:, 0] * sy + q[:, 2] * cy], 1)
            dd = f(q)
            T[j] += np.maximum(dd * .8, .002)
            lebt[j] = (dd > .004) & (T[j] < 1.0)
        tief = -.55 + T                               # vorn etwa -.3, hinten +.2
        # Standplatten und die nach hinten hängenden Mäntel gehören nicht ins Relief
        tr = (T < .98) & (tief < .055) & (P[:, 1] > .045)
        z = np.where(tr, .42 + .58 * np.clip((.12 - tief) / .42, 0, 1), 0)
        W = np.zeros(X.shape)
        W[ix] = z
        Z = np.maximum(Z, W)
    # eine Glättung nimmt die Treppen an steilen Rändern
    K = np.pad(Z, 1, mode='edge')
    Z = .5 * Z + .125 * (K[:-2, 1:-1] + K[2:, 1:-1] + K[1:-1, :-2] + K[1:-1, 2:])
    _REL[name, nx, ny] = (Z, b, h)
    return _REL[name, nx, ny]


def relief(g, w, s, y0, name, d, aus=.13, mat='BronzeBlau', spiegel=False):
    """Bronzetafel mit Mitte s: fein in der Nähe, grob für die Ferne"""
    vor = g.grp
    for grp, dx in (('nah', .042), ('fern', .60 if lmlib.FLACH else .24 if lmlib.GROB else .12)):
        g.grp = grp
        b, h = {'l': (6.1, 1.93), 'k': (2.0, 1.93)}[name[0]]
        nx, ny = int(b / dx) + 1, int(h / dx) + 1
        Z, b, h = reliefbild(name, nx, ny)
        Z = Z[::-1] if spiegel else Z
        S_, Y = np.meshgrid(np.linspace(s - b / 2, s + b / 2, nx), np.linspace(y0, y0 + h, ny), indexing='ij')
        D = d + aus * Z
        ds, dy = np.gradient(D, S_[1, 0] - S_[0, 0], Y[0, 1] - Y[0, 0])
        N = np.stack([-ds, -dy, np.ones_like(D)], -1)
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        V, M = w.map(S_, Y, D, N)
        g.grid(mat, V, M, np.stack([S_, Y], -1), age=.35, ash=0)
    g.grp = vor


def band_(g, w, pts, d, br=.02, mat='Eisen'):
    """Flachband in der Wandebene (Schmiedearbeit im Fensterbogen)"""
    P = np.array(pts, float)
    T = np.gradient(P, axis=0)
    T /= np.maximum(1e-6, np.linalg.norm(T, axis=1))[:, None]
    E = np.stack([-T[:, 1], T[:, 0]], 1) * br / 2
    X = np.stack([P + E, P - E], 0)
    V, N = w.map(X[..., 0], X[..., 1], np.full(X.shape[:2], d), np.broadcast_to([0, 0, 1.0], X.shape[:2] + (3,)))
    n = len(P)
    F = []
    for i in range(n - 1):
        F += [(i, i + 1, n + i + 1), (i, n + i + 1, n + i)]
    g.add(mat, V.reshape(-1, 3), N.reshape(-1, 3), X.reshape(-1, 2), F, **N0)


def rankengitter(g, w, o, d, mat='RostEisen'):
    """Bogenfeld des Fenstergitters: Halbkreise und Voluten, symmetrisch"""
    vor, g.grp = g.grp, 'nah'
    r = o.w / 2
    c, y = o.c, o.y1
    for q in (.96, .52):
        t = np.linspace(0, math.pi, 19)
        band_(g, w, np.stack([c - r * q * np.cos(t), y + r * q * np.sin(t)], 1), d, .024, mat)
    for a in (25, 58, 90, 122, 155):
        e = math.radians(a)
        band_(g, w, [(c + r * .52 * math.cos(e), y + r * .52 * math.sin(e)), (c + r * .74 * math.cos(e), y + r * .74 * math.sin(e)), (c + r * .96 * math.cos(e), y + r * .96 * math.sin(e))], d, .02, mat)
        for q in (-1, 1):
            t = np.linspace(0, 3.6 * math.pi / 2 + 1.2, 16)
            m = (c + r * .75 * math.cos(e + q * .27), y + max(.06, r * .75 * math.sin(e + q * .27)))
            ra = r * (.155 - .018 * t)
            band_(g, w, np.stack([m[0] + ra * np.cos(e + math.pi * .5 * q + q * t), m[1] + ra * np.sin(e + math.pi * .5 * q + q * t)], 1), d + .006, .016, mat)
    for q in (-1, 1):
        t = np.linspace(0, 5.5, 18)
        ra = r * (.21 - .03 * t)
        band_(g, w, np.stack([c + q * (r * .24 + ra * np.cos(t)), y + r * .22 + ra * np.sin(t)], 1), d + .006, .018, mat)
    g.scheibe(w, c, y + r * .30, [(.05, d), (.05, d + .03), (0, d + .05)], 8, mat, **N0)
    g.grp = vor
