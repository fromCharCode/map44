"""UFA-Kristallpalast an der St. Petersburger Straße (Coop Himmelb(l)au, 1998): Lage, Maße und gemeinsame Bauglieder.

Hausachsen: Ursprung an der Straßenecke des Betonriegels im Kataster, x entlang der Straße nach Nordost, z zur Straße. Alle Höhen sind
Spielhöhen, erst fertig() zieht die Höhe des Vorplatzes ab. Kaum eine Fläche steht lotrecht, deshalb rechnet hier die Klasse Ebene:
Punkte (u, v) auf einer beliebig geneigten Fläche, d davor. Die Eckpunkte stammen aus einem gemeinsamen Ausgleich von zwölf Fotos mit
Kataster und Höhenmodell, die fünf Glasflächen sind danach auf 0,1 m eben.
"""
import math
import numpy as np
import lmlib
import modlib
from modlib import *
from ltlib import zug, deckel, eck, rohr_, waende_um, reling
from synlib import Lage, leibung
from vwlib import himmel, rasten, balken, stuetze, stabgelaender
from akademielib import schrift

ECKE, GRAD = (491.32, 734.03), math.degrees(math.atan2(-.7743, .6329))
LAGE = Lage(*ECKE, GRAD)
SPIEL = 1.78                                                # Höhe des Vorplatzes, Höhe 0 des Modells
TIEF = .2                                                   # so weit reichen Wände in den Boden (Spielhöhe)

# Eckpunkte (x, y, z)
P1, P2, P3, P4 = (-18.92, 27.55, -.10), (-9.03, 27.49, -18.80), (-2.48, 9.08, -18.60), (-13.56, 12.96, -.10)
K1, K2, K3, K4, K5 = (-10.21, 28.88, -19.09), (3.40, 28.21, -35.67), (5.74, 31.68, -40.28), (11.48, 33.51, -38.67), (25.92, 33.62, -24.84)
K7, K8 = (14.40, 14.85, -42.90), (13.14, 10.73, -39.19)
F1, F2, F3 = (32.05, 1.72, -43.0), (35.60, 1.72, -42.20), (21.30, 1.72, -37.35)
B1, BG, E1 = (45.30, 7.56, -27.92), (46.47, 1.72, -26.48), (40.25, 1.72, -35.30)
BAR_N, BAR_S = -18.60, 0.0                                  # Längswände des Betonriegels
OBEN, NO_X, NO_XO = 27.45, 52.0, 54.75
STUFE_X = 25.2                                              # hier endet der hohe Teil
FUGE_Y = 17.18                                              # Arbeitsfuge, von ihr aus zählt das Schalraster
KRONE = [(25.2, 21.75), (30.0, 22.25), (35.0, 22.90), (40.0, 23.55), (45.0, 24.25), (50.0, 24.80), (54.75, 25.27)]


def info(datei, mitte, **k):
    x, z = LAGE.welt(*mitte)
    return dict(file=datei, x=round(x, 3), y=SPIEL, z=round(z, 3), yaw=-GRAD, mitte=mitte, **k)


def fertig(g, mitte):
    o = np.array([mitte[0], SPIEL, mitte[1]])
    for L in g.ch.values():
        for i, (V, N, U, C, F) in enumerate(L):
            L[i] = (V - o, N, U, C, F)
    g.col = [(x - o[0], y - o[1], z - o[2]) for x, y, z in g.col]
    return g


def lampen(L, mitte):
    return [((x - mitte[0], y - SPIEL, z - mitte[1]), w) for (x, y, z), w in L]


def v3(p):
    return np.array(p, float)


# ---------------------------------------------------------------- ebene Vielecke
def schneide(P, a, b, c):
    """konvexes oder einfaches Vieleck an der Halbebene a u + b v <= c abschneiden"""
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 1e-9:
            out.append(p)
        if (fp < -1e-9 and fq > 1e-9) or (fp > 1e-9 and fq < -1e-9):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return [p for i, p in enumerate(out) if math.dist(p, out[i - 1]) > 1e-6]


def inhalt(P):
    return .5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def konvexe(P):
    """einfaches Vieleck in Dreiecke zerlegt, konvexe bleiben ganz"""
    s = [np.cross([*np.subtract(P[(i + 1) % len(P)], P[i]), 0], [*np.subtract(P[(i + 2) % len(P)], P[(i + 1) % len(P)]), 0])[2] for i in range(len(P))]
    if min(s) >= -1e-9 or max(s) <= 1e-9:
        return [list(P)]
    return [[P[i] for i in t] for t in lmlib.ear_clip([tuple(p) for p in P])]


class Ebene:
    """geneigte Fläche: o Bezugspunkt, u waagerecht (von außen gesehen nach rechts), v in Falllinie aufwärts, d davor"""

    def __init__(self, punkte, aussen):
        Q = np.array(punkte, float)
        c = Q.mean(0)
        n = np.linalg.svd(Q - c)[2][2]
        self.n = n if n @ v3(aussen) > 0 else -n
        a = np.array([self.n[2], 0, -self.n[0]]) if np.hypot(self.n[0], self.n[2]) > 1e-3 else np.array([1.0, 0, 0])
        self.a = a / np.linalg.norm(a)
        self.b = np.cross(self.n, self.a)
        self.o = Q[0] - self.n * ((Q[0] - c) @ self.n)
        x, z = self.n[0], self.n[2]
        self.seite = (SUED if z > 0 else NORD) if abs(z) >= abs(x) else (OST if x > 0 else WEST)

    def p(self, u, v, d=0.0):
        return self.o + self.a * u + self.b * v + self.n * d

    def uv(self, p):
        q = v3(p) - self.o
        return (float(q @ self.a), float(q @ self.b))

    def bei(self, x=None, y=None, z=None):
        """fehlende Koordinate eines Punkts auf der Fläche"""
        c, n = self.o @ self.n, self.n
        if x is None:
            return v3(((c - n[1] * y - n[2] * z) / n[0], y, z))
        if y is None:
            return v3((x, (c - n[0] * x - n[2] * z) / n[1], z))
        return v3((x, y, (c - n[0] * x - n[1] * y) / n[2]))

    def flaeche(self, g, mat, P, d=0.0, weite=2.4, uvo=(0, 0), hinten=False, **k):
        """Vieleck (u, v), für die Eckpunktfarben in ein gemeinsames Raster zerlegt. hinten: Rückseite, blickt nach innen"""
        if len(P) < 3:
            return
        k = {**N0, **k}
        n = -self.n if hinten else self.n
        if lmlib.GROB or weite is None:
            self._poly(g, mat, P, d, n, uvo, k)
            return
        for T in konvexe(P):
            U, W = [p[0] for p in T], [p[1] for p in T]
            for i in range(math.floor(min(U) / weite), math.ceil(max(U) / weite)):
                S = schneide(schneide(T, 1, 0, (i + 1) * weite), -1, 0, -i * weite)
                if len(S) < 3:
                    continue
                for j in range(math.floor(min(W) / weite), math.ceil(max(W) / weite)):
                    Z = schneide(schneide(S, 0, 1, (j + 1) * weite), 0, -1, -j * weite)
                    if len(Z) > 2 and abs(inhalt(Z)) > 1e-5:
                        self._poly(g, mat, Z, d, n, uvo, k)

    def _poly(self, g, mat, P, d, n, uvo, k):
        Q = [self.p(u, v, d) for u, v in P]
        if callable(k['age']):                              # Alter je Eckpunkt, etwa Laufspuren unter einer Mauerkrone
            k = {**k, 'age': np.array([k['age'](q) for q in Q])}
        g.poly(mat, Q, uv=[uvo(q, u, v) if callable(uvo) else [u + uvo[0], v + uvo[1]] for q, (u, v) in zip(Q, P)], n=n, **k)

    def stab(self, g, mat, p, q, br, d0, d1, faces='flr', **k):
        """Leiste auf der Fläche von p nach q (u, v), Breite br, Tiefe d0 bis d1; f vorn, b hinten, l r Flanken, e Enden"""
        p, q = np.array(p, float), np.array(q, float)
        L = np.linalg.norm(q - p)
        if L < .02 or (lmlib.GROB and br < lmlib.GROB):
            return
        t = (q - p) / L
        s = np.array([-t[1], t[0]]) * br / 2
        T = self.a * t[0] + self.b * t[1]
        S = self.a * s[0] + self.b * s[1]
        S1 = S / np.linalg.norm(S)
        E = lambda r, h, d: self.p(*(p + (q - p) * h + s * r), d)
        k = {**N0, **k}
        def vier(a, b, c, e, n, w):
            g.poly(mat, [a, b, c, e], uv=[[0, 0], [w, 0], [w, L], [0, L]], n=n, **k)
        if 'f' in faces:
            vier(E(-1, 0, d1), E(1, 0, d1), E(1, 1, d1), E(-1, 1, d1), self.n, br)
        if 'b' in faces:
            vier(E(-1, 0, d0), E(1, 0, d0), E(1, 1, d0), E(-1, 1, d0), -self.n, br)
        if lmlib.GROB:
            return
        for r, f in ((1, 'l'), (-1, 'r')):
            if f in faces:
                vier(E(r, 0, d0), E(r, 0, d1), E(r, 1, d1), E(r, 1, d0), S1 * r, d1 - d0)
        if 'e' in faces:
            for h, r in ((0, -1), (1, 1)):
                g.poly(mat, [E(-1, h, d0), E(1, h, d0), E(1, h, d1), E(-1, h, d1)], n=T * r, **k)

    def scheibe(self, g, P, mat, d=0.0):
        """klare Scheibe mit beliebigem Umriss; der Glasshader braucht ihre Mitte, Unterkante und Größe"""
        U, W = [p[0] for p in P], [p[1] for p in P]
        br, ho = max(U) - min(U), max(W) - min(W)
        if br < .06 or ho < .06 or abs(inhalt(P)) < .01:
            return
        m, u0 = (max(U) + min(U)) / 2, min(W)
        q = self.p(m, u0)
        kn = int(abs(math.sin(q[0] * 12.9898 + q[2] * 78.233 + q[1] * 37.719)) * 43758.5453) % 128
        vor, g.grp = g.grp, 'glas'
        g.poly(mat, [self.p(u, v, d) for u, v in P], uv=[[u - m + 64.0 * kn, v - u0 + 64.0 * self.seite] for u, v in P], n=self.n, age=min(1, ho / 12), ash=min(1, br / 8))
        g.grp = vor


class Gitter:
    """zwei Scharen gleichlaufender Geraden auf einer Ebene: Pfosten und Riegel. Eine Gerade ist (Richtung, Punkt je Nummer)"""

    def __init__(self, eb, post, riegel):
        """post, riegel: (Richtung (u, v), Punkt der Geraden 0, Schritt als Vektor)"""
        self.eb = eb
        self.fam = []
        for t, p, s in (post, riegel):
            n = np.array([-t[1], t[0]], float)
            n /= np.linalg.norm(n)
            w = float(n @ np.array(s, float))
            if w < 0:
                n, w = -n, -w
            self.fam.append((n, float(n @ np.array(p, float)), w))

    def nummer(self, f, p):
        n, c, w = self.fam[f]
        return (float(n @ np.array(p, float)) - c) / w

    def bereich(self, f, P):
        q = [self.nummer(f, p) for p in P]
        return min(q), max(q)

    def streifen(self, f, P, i, rand=0.0):
        n, c, w = self.fam[f]
        return schneide(schneide(P, n[0], n[1], c + (i + 1) * w - rand), -n[0], -n[1], -(c + i * w) - rand)

    def linie(self, f, P, i):
        """Stück der Geraden i im konvexen Vieleck P"""
        n, c, w = self.fam[f]
        k, out = c + i * w, []
        for a in range(len(P)):
            p, q = np.array(P[a]), np.array(P[(a + 1) % len(P)])
            fp, fq = n @ p - k, n @ q - k
            if (fp < 0) != (fq < 0):
                out.append(p + (q - p) * fp / (fp - fq))
        if len(out) < 2:
            return None
        t = np.array([-n[1], n[0]])
        out.sort(key=lambda p: p @ t)
        return (out[0], out[-1]) if math.dist(out[0], out[-1]) > .10 else None

    def zellen(self, P, rand=0.0):
        a0, a1 = self.bereich(0, P)
        b0, b1 = self.bereich(1, P)
        for i in range(math.floor(a0 + 1e-6), math.ceil(a1 - 1e-6)):
            S = self.streifen(0, P, i, rand)
            if len(S) < 3:
                continue
            for j in range(math.floor(b0 + 1e-6), math.ceil(b1 - 1e-6)):
                Z = self.streifen(1, S, j, rand)
                if len(Z) > 2:
                    yield i, j, Z

    def linien(self, f, P):
        a, b = self.bereich(f, P)
        for i in range(math.ceil(a + .03), math.floor(b - .03) + 1):
            q = self.linie(f, P, i)
            if q:
                yield i, q


def randstab(g, eb, mat, P, br, d0, d1, faces='flr', ohne=()):
    """Randprofile eines Glasfelds"""
    for i in range(len(P)):
        if i not in ohne:
            eb.stab(g, mat, P[i], P[(i + 1) % len(P)], br, d0, d1, faces)


def glashaut(g, eb, git, P, fern, mat='UGlas', stark=lambda f, i: False, pf=(.055, -.16, .03), pfs=(.11, -.50, .03), ri=(.05, -.10, .02), ris=(.10, -.22, .035),
             rahmen='UStahl', loch=None, breit=1.65, hoch=2.72):
    """Glasfläche eines Kristalls: Scheiben, Pfosten entlang der ersten Schar, Riegel entlang der zweiten. stark(schar, nummer): Hauptträger.
    In den Fernstufen rechnet der Shader das Raster, seine Texturachsen laufen deshalb mit den schrägen Scharen"""
    if lmlib.GROB:
        uv = [[git.nummer(0, p) * breit, git.nummer(1, p) * hoch] for p in P]
        g.poly(fern, [eb.p(*p) for p in P], uv=uv, n=eb.n, age=0, ash=eb.seite / 4 + .05)
        return
    for T in konvexe(P):
        for i, j, Z in git.zellen(T):
            if loch and loch(sum(q[0] for q in Z) / len(Z), sum(q[1] for q in Z) / len(Z)):
                continue
            eb.scheibe(g, Z, mat)
        for f, (br, brs) in enumerate(((pf, pfs), (ri, ris))):
            for i, (p, q) in git.linien(f, T):
                b, d0, d1 = brs if stark(f, i) else br
                if f == 0:
                    eb.stab(g, rahmen, p, q, b, d0, d1, 'flrb')
                else:                                       # Riegel: außen nur eine dunkle Fuge, das Profil liegt hinter dem Glas
                    eb.stab(g, 'UFuge', p, q, .045, 0, .008, 'f')
                    eb.stab(g, rahmen, p, q, b, d0, -.02, 'flrb')


# ---------------------------------------------------------------- Bauglieder
def senkrecht(g, w, mat, P, d=0.0, weite=2.4, hinten=False, uvo=(0, 0), **k):
    """lotrechtes Vieleck (s, y) auf einer Wand"""
    x0, z0 = w.xz(0, 0)
    n = np.array([w.n[0][0], 0, w.n[0][1]])
    t = np.array([w.t[0][0], 0, w.t[0][1]])
    e = Ebene.__new__(Ebene)
    e.n, e.a, e.b, e.o = n, t, np.array([0, 1.0, 0]), np.array([x0, 0.0, z0])
    e.seite = himmel(w)
    e.flaeche(g, mat, P, d, weite, uvo, hinten, **k)
    return e


def platte(g, mat, P, y0, y1, unten=None, rand=None, oben=True, weite=2.4):
    """waagerechte Platte über einem Grundriss (x, z)"""
    e = Ebene.__new__(Ebene)
    e.n, e.a, e.b, e.o, e.seite = np.array([0, 1.0, 0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.zeros(3), SUED
    if oben:
        e.flaeche(g, mat, P, y1, weite)
    if unten:
        e.n = -e.n
        e.flaeche(g, unten, P, -y0, weite)
    if rand:
        Q = P if inhalt(P) < 0 else P[::-1]
        for i in range(len(Q)):
            w = Wand([Q[i], Q[(i + 1) % len(Q)]])
            g.rect(w, 0, w.L, y0, y1, 0, rand, **N0)


def koerper(g, mat, R0, y0, R1, y1, oben=True, unten=False, weite=2.4):
    """schiefer Körper zwischen zwei Ringen gleicher Eckenzahl (x, z); die Höhen sind Zahlen oder Listen je Ecke"""
    n = len(R0)
    A = [(p[0], y0[i] if isinstance(y0, (list, tuple)) else y0, p[1]) for i, p in enumerate(R0)]
    B = [(p[0], y1[i] if isinstance(y1, (list, tuple)) else y1, p[1]) for i, p in enumerate(R1)]
    c = np.mean(A + B, 0)
    for i in range(n):
        q = [A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]]
        vieleck(g, mat, q, np.mean(q, 0) - c, weite)
    if oben:
        vieleck(g, mat, B, (0, 1, 0), weite)
    if unten:
        vieleck(g, mat, A, (0, -1, 0), weite)


def vieleck(g, mat, Q, aussen, weite=2.4, **k):
    """ebenes oder leicht windschiefes Vieleck im Raum"""
    Q = [v3(q) for q in Q]
    Q = [q for i, q in enumerate(Q) if np.linalg.norm(q - Q[i - 1]) > 1e-6]
    if len(Q) < 3:
        return
    if len(Q) == 4:
        e = Ebene(Q, aussen)
        if max(abs((q - e.o) @ e.n) for q in Q) > .02:      # windschief: zwei Dreiecke
            for T in ((0, 1, 2), (0, 2, 3)):
                vieleck(g, mat, [Q[i] for i in T], aussen, weite, **k)
            return
    e = Ebene(Q, aussen)
    e.flaeche(g, mat, [e.uv(q) for q in Q], 0, weite, **k)
    return e


def beton(g, Q, aussen, krone=None, mat='UBeton', d=0.0):
    """geschalter Sichtbeton: Tafelfugen in Höhe der Arbeitsfugen, krone = Höhe der Mauerkrone, unter der Wasserfahnen herablaufen"""
    Q = [v3(q) for q in Q]
    e = Ebene(Q, aussen)
    alter = (lambda q: min(1.0, max(0.0, 1 - (krone(q[0]) - q[1]) / 3.6))) if krone else 0
    steil = abs(e.n[1]) < .8
    e.flaeche(g, mat, [e.uv(q) for q in Q], d, 2.4, (lambda q, u, v: [u, q[1] - FUGE_Y]) if steil else (lambda q, u, v: [q[0], q[2]]), age=alter)
    return e


def doppelt(g, mat, Q, aussen, hinten=None, weite=1.6):
    """dünne Wand, von beiden Seiten zu sehen"""
    vieleck(g, mat, Q, aussen, weite)
    vieleck(g, hinten or mat, [v3(q) - v3(aussen) / np.linalg.norm(aussen) * .03 for q in Q], -v3(aussen), weite)


def blech(g, mat, Q, aussen, dick=.05, rand=None):
    """gekantetes Blech: Vorder- und Rückseite samt Kanten"""
    a = v3(aussen)
    e = Ebene([v3(q) for q in Q], a)
    P = [e.uv(q) for q in Q]
    e.flaeche(g, mat, P, 0)
    if lmlib.FLACH:
        return
    e.flaeche(g, mat, P, -dick, hinten=True)
    if lmlib.GROB:
        return
    c = np.mean(P, 0)
    for i in range(len(P)):
        p, q = np.array(P[i]), np.array(P[(i + 1) % len(P)])
        m = (p + q) / 2 - c
        t = q - p
        n = np.array([t[1], -t[0]])
        n = n if n @ m > 0 else -n
        n3 = e.a * n[0] + e.b * n[1]
        g.poly(rand or mat, [e.p(*p, 0), e.p(*q, 0), e.p(*q, -dick), e.p(*p, -dick)], n=n3 / np.linalg.norm(n3), **N0)


def treppe_blech(g, a, b, breit, y0, y1, hoch=1.10, stufe='UStufe', blech_='UBlech', unten='UBeton', dick=.28, seiten=(True, True), bug=0):
    """gerader Lauf mit geschlossenen Blechbrüstungen; a und b liegen auf der Mittellinie (x, z)"""
    w = Wand([a, b])
    L, n = w.L, max(2, int(round((y1 - y0) / .16)))
    st = (y1 - y0) / L
    Y = lambda s: y0 + st * s
    if not lmlib.GROB:
        h, t = (y1 - y0) / n, L / n
        for i in range(n):
            q = [w.xz(i * t, -breit / 2), w.xz(i * t, breit / 2), w.xz((i + 1) * t, breit / 2), w.xz((i + 1) * t, -breit / 2)]
            y = y0 + (i + 1) * h
            g.poly(stufe, [(x, y, z) for x, z in q], n=(0, 1, 0), **N0)
            tx, tz = w.t[0]
            g.poly(stufe, [(q[0][0], y - h, q[0][1]), (q[1][0], y - h, q[1][1]), (q[1][0], y, q[1][1]), (q[0][0], y, q[0][1])], n=(-tx, 0, -tz), **N0)
    for d, an in ((-breit / 2, seiten[0]), (breit / 2, seiten[1])):
        r = 1 if d > 0 else -1
        A, B = w.xz(0, d), w.xz(L, d)
        Q = [(A[0], y0 - dick, A[1]), (B[0], y1 - dick, B[1]), (B[0], y1 + (hoch if an else .05), B[1]), (A[0], y0 + (hoch if an else .05), A[1])]
        blech(g, blech_ if an else unten, Q, (w.n[0][0] * r, 0, w.n[0][1] * r), .06)
        if bug and an:                                      # am Fuß steht die Brüstung bis zur Höhe des Tors auf
            m = w.xz(L * .38, d)
            blech(g, blech_, [Q[3], (m[0], Y(L * .38) + hoch, m[1]), (A[0], y0 + bug, A[1])], (w.n[0][0] * r, 0, w.n[0][1] * r), .06)
    A, B, C, D = w.xz(0, -breit / 2), w.xz(0, breit / 2), w.xz(L, breit / 2), w.xz(L, -breit / 2)
    vieleck(g, unten, [(A[0], y0 - dick, A[1]), (B[0], y0 - dick, B[1]), (C[0], y1 - dick, C[1]), (D[0], y1 - dick, D[1])], (0, -1, 0))
