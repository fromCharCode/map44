"""Flachreliefs als Höhenfeld: Figuren und Pflanzen aus weichen Grundformen, eigene vereinfachte Entwürfe ohne Vorlage im Einzelnen.

Gerechnet wird fein (6 mm), ins Modell kommt ein gröberes Netz mit den Normalen des feinen Feldes.
"""
from amlib import *


class Feld:
    def __init__(self, br, h, fein=.006):
        self.br, self.h = br, h
        self.nx, self.ny = int(round(br / fein)) + 1, int(round(h / fein)) + 1
        self.X, self.Y = np.meshgrid(np.linspace(-br / 2, br / 2, self.nx), np.linspace(0, h, self.ny), indexing='ij')
        self.H = np.zeros_like(self.X)

    def auf(self, h, grund=0.0, weich=.004):
        """Form auf das Feld legen; grund hebt sie über das, was darunter liegt"""
        a = np.where(h > 0, h + grund, 0)
        d = np.clip(.5 + .5 * (a - self.H) / weich, 0, 1)
        m = np.maximum(a, self.H)
        self.H = np.where((h > 0) | (self.H > 0), m + weich * .25 * (1 - np.abs(2 * d - 1)) * (h > 0) * (self.H > 0), 0)

    def kapsel(self, P, r, hoch=1.0, grund=0.0, form=lambda t, q: 1.0):
        """Linienzug mit wechselndem Radius, Querschnitt halbrund"""
        P = np.array(P, float)
        r = np.broadcast_to(np.asarray(r, float), (len(P),)) if np.ndim(r) else np.full(len(P), float(r))
        best = np.zeros_like(self.H)
        for (a, b, ra, rb) in zip(P[:-1], P[1:], r[:-1], r[1:]):
            v = b - a
            t = np.clip(((self.X - a[0]) * v[0] + (self.Y - a[1]) * v[1]) / max(1e-9, v @ v), 0, 1)
            q = np.hypot(self.X - a[0] - v[0] * t, self.Y - a[1] - v[1] * t)
            R = ra + (rb - ra) * t
            best = np.maximum(best, np.sqrt(np.maximum(0, R * R - q * q)))
        self.auf(best * hoch, grund)

    def oval(self, x, y, a, b, h, w=0.0, grund=0.0, eck=2.0):
        c, s = math.cos(w), math.sin(w)
        u, v = ((self.X - x) * c + (self.Y - y) * s) / a, (-(self.X - x) * s + (self.Y - y) * c) / b
        self.auf(h * np.maximum(0, 1 - np.abs(u) ** eck - np.abs(v) ** eck) ** .5, grund)

    def blatt(self, x, y, lang, br, w, h=.022, grund=0.0):
        """Blatt mit Mittelrippe, Wurzel bei (x, y), Richtung w"""
        c, s = math.cos(w), math.sin(w)
        u, v = ((self.X - x) * c + (self.Y - y) * s) / lang, -(self.X - x) * s + (self.Y - y) * c
        g = br * np.sin(math.pi * np.clip(u, 0, 1) ** .8)
        q = np.where((u > 0) & (u < 1) & (g > 1e-4), np.abs(v) / np.maximum(g, 1e-4), 2)
        self.auf(np.where(q < 1, h * (np.sqrt(np.maximum(0, 1 - q * q)) * .8 + .2 - .45 * np.exp(-(q / .10) ** 2)), 0), grund)

    def bluete(self, x, y, r, n=9, h=.040, grund=0.0):
        a, q = np.arctan2(self.Y - y, self.X - x), np.hypot(self.X - x, self.Y - y) / r
        R = .72 + .28 * np.abs(np.cos(a * n / 2)) ** .7
        k = h * np.sqrt(np.maximum(0, 1 - (q / R) ** 4)) * (.55 + .45 * np.abs(np.cos(a * n / 2)))
        self.auf(np.where(q < R, k, 0), grund)
        k = np.where(q < .40, h * 1.25 * (1 - .35 * np.exp(-(q / .16) ** 2)) + .003 * np.cos((self.X - x) * 330) * np.cos((self.Y - y) * 330), 0)
        self.auf(k, grund)

    def aehre(self, P, r=.0075, korn=.030, z=None):
        """Halm mit Ähre am Ende"""
        Q = np.array(lmlib.weich(P, 5))
        self.kapsel(Q[::3] if len(Q) > 9 else Q, r, 1.3)
        e, t = Q[-1], Q[-1] - Q[-4]
        w = math.atan2(t[1], t[0])
        for i in range(6):
            for s in (-1, 1):
                m = e + np.array([math.cos(w), math.sin(w)]) * korn * .85 * i
                self.blatt(m[0], m[1], korn * 1.45, korn * .36, w + s * .42, .028)
        m = e + np.array([math.cos(w), math.sin(w)]) * korn * 5.2
        self.blatt(m[0], m[1], korn * 1.4, korn * .34, w, .028)

    def figur(self, x, y, h, q=1, kopf='tuch', last='korb', hose=False, z=None):
        """arbeitende Figur im Halbprofil, q = Blickrichtung, h = Höhe; Maße in Teilen der Körperhöhe"""
        f = lambda a, b: (x + q * a * h, y + b * h)
        K = lambda P, r, hoch=1.0, gr=0.0: self.kapsel([f(*p) for p in P], [v * h for v in r], hoch, gr)
        O = lambda a, b, ra, rb, hh, w=0.0, gr=0.0, eck=2.0: self.oval(*f(a, b), ra * h, rb * h, hh * h, q * w, gr, eck)
        # hinterer Arm
        if last == 'krug':
            K([(.05, .775), (.15, .76), (.185, .875)], (.036, .031, .024), .95)
        else:
            K([(.05, .77), (.13, .65), (.235, .675)], (.036, .031, .024), .9)
        # Beine und Schuhe
        for a, b in ((-.045, -.055), (.07, .085)):
            K([(a, .45 if not hose else .57), (b * 1.05, .24 if not hose else .28), (b, .055)], (.058, .046 if not hose else .056, .028 if not hose else .042), .72)
            O(b + .035, .022, .058, .024, .040, .05, .004)
        if not hose:                                                                 # Rock mit Falten
            v = np.clip((self.Y - y) / h, 0, 1)
            u = (self.X - x) * q / h
            o, un = .60, .165 + .012 * np.sin(u * 30)
            t = np.clip((o - v) / (o - .165), 0, 1)
            hb = .068 + .085 * t ** .75
            m = .010 * t
            e = (u - m) / hb
            k = np.sqrt(np.maximum(0, 1 - np.abs(e) ** 2.6)) * (.062 + .012 * t)
            k = k + t * .0085 * np.cos(e * 8.5 + 1.4 * t) - .004
            self.auf(np.where((np.abs(e) < 1) & (v < o) & (v > un), np.maximum(k * h, .004), 0), .012 * h)
            e2 = (u - m - .012) / (hb * .62)                                         # Schürze darüber
            k2 = np.sqrt(np.maximum(0, 1 - np.abs(e) ** 2.6)) * (.062 + .012 * t) + .010 + t * .004 * np.cos(e * 5)
            self.auf(np.where((np.abs(e2) < 1) & (v < .595) & (v > .25 + .02 * np.cos(u * 40)), k2 * h, 0), .012 * h)
        # Rumpf
        K([(-.002, .575), (.004, .66), (.018, .765)], (.066, .072, .083), .78, .010 * h)
        if not hose:
            O(.045, .730, .054, .050, .072, 0, .006 * h)
        O(0, .600, .078, .016, .074, 0, .012 * h)                                    # Bund
        # Hals und Kopf
        K([(.022, .80), (.036, .865)], (.034, .031), .9, .012 * h)
        O(.052, .915, .054, .066, .062, -.12, .014 * h)
        K([(.098, .930), (.113, .906), (.098, .900)], (.008, .013, .009), 1.2, .034 * h)   # Nase
        K([(.090, .872), (.098, .868)], (.013, .012), 1.0, .032 * h)                 # Kinn
        O(.076, .925, .012, .006, .010, 0, .062 * h)                                 # Auge
        if kopf == 'hut':
            O(.045, .950, .150, .020, .072, .10, .020 * h)
            O(.035, .975, .070, .050, .074, .06, .016 * h, 2.6)
        elif kopf == 'tuch':
            O(.022, .930, .064, .070, .070, .35, .014 * h, 2.3)
            K([(-.030, .90), (-.060, .855), (-.085, .80)], (.030, .026, .010), .9, .012 * h)
            K([(.075, .985), (.045, .930), (.030, .865)], (.006, .008, .007), 1.0, .066 * h)
        else:
            O(.026, .938, .066, .062, .068, .3, .012 * h)
            O(-.042, .915, .030, .032, .056, 0, .012 * h)
        # vorderer Arm
        if last == 'krug':
            K([(.000, .775), (.075, .675), (.165, .755)], (.042, .034, .025), .95, .030 * h)
            O(.190, .80, .052, .070, .070, -.15, .018 * h)
            O(.196, .885, .026, .030, .054, -.15, .018 * h)
            O(.200, .912, .036, .010, .060, -.15, .018 * h)
        elif last == 'garbe':
            K([(.000, .775), (.030, .640), (.150, .620)], (.042, .034, .025), .95, .034 * h)
            for i in range(7):
                a = (i - 3) * .10
                K([(.15 - math.sin(a) * .20, .45), (.155, .615), (.16 + math.sin(a) * .34, .84)], (.010, .012, .010), 1.3, .016 * h)
                self.blatt(*f(.16 + math.sin(a) * .34, .83), .085 * h, .019 * h, math.pi / 2 - q * a * 1.3, .040 * h, .010 * h)
            O(.155, .612, .050, .014, .058, 0, .020 * h)
        else:
            K([(.000, .775), (.045, .645), (.170, .660)], (.042, .034, .025), .95, .032 * h)
            u, v = (self.X - x) * q / h - .225, (self.Y - y) / h - .555
            hb = .072 + .30 * v
            e = u / np.maximum(hb, .01)
            k = np.sqrt(np.maximum(0, 1 - e * e)) * .062 + .0045 * np.sign(np.sin(v * 190)) * np.sign(np.sin(e * 11 + (np.floor(v * 190 / math.pi) % 2) * math.pi / 2))
            self.auf(np.where((np.abs(e) < 1) & (v > -.075) & (v < .055), np.maximum(k, .004) * h, 0), .012 * h)
            O(.225, .615, .094, .012, .066, 0, .014 * h)
            for a, b in ((.17, .628), (.21, .640), (.25, .636), (.285, .625)):       # Früchte
                O(a, b, .026, .024, .052, 0, .012 * h)

    def netz(self, g, w, s, y, d, zelle=.0165, mat='ARelief'):
        """Netz über den erhabenen Teilen; der Grund ist eine einzelne Fläche"""
        kx, ky = max(1, int(round(zelle / (self.br / (self.nx - 1))))), max(1, int(round(zelle / (self.h / (self.ny - 1)))))
        H = self.H
        for _ in range(4):                                                           # gegen Treppen am Rand leicht glätten
            Z = np.pad(H, 1, mode='edge')
            H = (Z[1:-1, 1:-1] * 2 + Z[:-2, 1:-1] + Z[2:, 1:-1] + Z[1:-1, :-2] + Z[1:-1, 2:]) / 6
        dx, dy = self.br / (self.nx - 1), self.h / (self.ny - 1)
        gx, gy = np.gradient(H, dx, dy)
        I, J = np.arange(0, self.nx, kx), np.arange(0, self.ny, ky)
        A = np.ix_(I, J)
        N = np.stack([-gx[A], -gy[A], np.ones_like(gx[A])], -1)
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        X, Y, D = self.X[A], self.Y[A], H[A]
        V, NN = w.map(s + X, y + Y, d + D - .0015, N)
        a, b = X.shape
        i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij')
        q = (i * b + j).ravel()
        hoch = np.maximum.reduce([D[:-1, :-1], D[1:, :-1], D[:-1, 1:], D[1:, 1:]]).ravel() > .0016
        q = q[hoch]
        # Diagonale entlang des kleineren Höhenunterschieds
        F1 = np.concatenate([np.stack([q, q + b, q + b + 1], 1), np.stack([q, q + b + 1, q + 1], 1)])
        F2 = np.concatenate([np.stack([q, q + b, q + 1], 1), np.stack([q + 1, q + b, q + b + 1], 1)])
        f = D.ravel()
        k = np.abs(f[q] - f[q + b + 1]) <= np.abs(f[q + b] - f[q + 1])
        g.add(mat, V, NN, np.stack([X, Y], -1), np.where(np.concatenate([k, k])[:, None], F1, F2), age=.45, ash=0)


_FERTIG = {}


def erntefeld(saat, br=.70, h=2.86):
    """hohes Feld mit zwei Figuren, Getreide und Sonnenblumen"""
    if (saat, br, h) in _FERTIG:
        return _FERTIG[(saat, br, h)]
    z = random.Random(saat)
    F = Feld(br, h)
    q = 1 if saat % 2 else -1
    hf = h * .435
    y2 = h * .465
    for i in range(5):                                                               # Halme hinter den Figuren
        x = q * (.10 + .055 * i)
        F.aehre([(x, .02), (x + z.uniform(-.02, .03) * q, h * .16), (min(br / 2 - .05, abs(x) + z.uniform(.0, .04)) * q, h * z.uniform(.25, .35))])
    for i in range(3):
        x = -q * (.20 + .05 * i)
        P = [(x, y2 + .02), (x - q * .01, y2 + h * .13), (x - q * z.uniform(-.02, .02), y2 + h * z.uniform(.20, .28))]
        F.kapsel(P, .008, 1.3)
        for k in range(4):
            F.blatt(x, y2 + .08 + h * .055 * k, .15, .026, math.pi / 2 + (-1) ** k * .75, .022)
    k = [('tuch', 'krug', False), ('hut', 'korb', False), ('haar', 'garbe', False), ('hut', 'garbe', True), ('tuch', 'korb', False), ('hut', 'krug', True)]
    a, b = k[saat % 6], k[(saat * 5 + 2) % 6]
    if a == b:
        b = k[(saat + 1) % 6]
    F.oval(0, .012, br * .46, .030, .040, eck=4)
    F.figur(-q * .05, .02, hf, q, *a)
    F.oval(0, y2 - .010, br * .46, .026, .045, eck=4)
    F.figur(-q * .02, y2, hf, q, *b)
    for x, y, r in ((-.205, h - .15, .125), (.185, h - .17, .145), (-.015, h - .10, .085)):
        F.bluete(x, y, r)
    for x, y, w in ((-.31, h - .33, 1.2), (.31, h - .40, 2.0), (-.10, h - .29, .3), (.02, h - .27, 2.7)):
        F.blatt(x, y, .15, .035, w, .024)
    _FERTIG[(saat, br, h)] = F
    return F
