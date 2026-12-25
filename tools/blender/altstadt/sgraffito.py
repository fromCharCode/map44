"""Zeichnet die Sgraffito-Malereien des Stallhofs als eigenen Entwurf im Stil der Vorlage: Rankenfries, Rollwerk unter der Traufe,
Ringkette, Giebelfüllung, Sonnenuhr und gemalte Diamantquader. Ergebnis ist ein Bilderbogen von 2048 x 2048 Punkten.

Aufruf: python sgraffito.py ziel.jpg
Felder (Bildpunkte, Ursprung oben links) und ihre Maße in Metern stehen in FELD, die Modelle lesen sie von dort.
"""
import math
import sys
import numpy as np

N = 2048
# name: (x0, y0, Breite, Höhe in Punkten, Breite in m, Höhe in m)
FELD = {
    'fries_a': (0, 0, 2048, 350, 4.70, .803), 'fries_b': (0, 356, 2048, 350, 4.70, .803),
    'rollwerk': (0, 712, 2048, 457, 5.6025, 1.25), 'kette': (0, 1176, 2048, 64, 5.6025, .175),
    'giebel': (0, 1250, 1000, 190, 2.30, .437), 'uhr': (1020, 1244, 640, 800, 1.80, 2.25),
    'diamant': (0, 1450, 960, 480, 1.96, .98), 'glatt': (1000, 2046, 1, 1, .001, .001),
}
for _i in range(8):                                      # Wappen der sächsischen Lande über den Säulen
    FELD['wappen_%d' % _i] = (1672 + 188 * (_i % 2), 1250 + 199 * (_i // 2), 184, 195, .50, .53)
DUNKEL, HELL = .040, .70                                 # Grundton und Kalkweiß, linear


class Blatt:
    """Zeichenfläche in Metern, Ursprung unten Mitte"""

    def __init__(self, name, grund=DUNKEL):
        self.x0, self.y0, self.w, self.h, self.b, self.t = FELD[name]
        self.k = self.w / self.b
        self.a = np.full((self.h, self.w), grund)
        X, Y = np.meshgrid((np.arange(self.w) + .5) / self.k - self.b / 2, self.t - (np.arange(self.h) + .5) / self.k)
        self.X, self.Y = X, Y

    def fleck(self, x0, y0, x1, y1):
        """Ausschnitt der Fläche um einen Kasten"""
        i0, i1 = int((x0 + self.b / 2) * self.k) - 3, int((x1 + self.b / 2) * self.k) + 4
        j0, j1 = int((self.t - y1) * self.k) - 3, int((self.t - y0) * self.k) + 4
        return slice(max(0, j0), max(0, min(self.h, j1))), slice(max(0, i0), max(0, min(self.w, i1)))

    def setzen(self, F, d, ton):
        """d < 0 innen; schmaler dunkler Rand trennt übereinanderliegende Formen"""
        px = 1 / self.k
        c = np.clip(.5 - d / px, 0, 1)
        ton = np.where(d > -1.6 * px, ton * .45, ton)
        self.a[F] = self.a[F] * (1 - c) + ton * c

    def band(self, P, W, schraff=52.0, rippe=False, zacken=0, licht=1):
        """Streifen veränderlicher Breite entlang einer Linie, eine Seite schraffiert"""
        P = np.array(P, float)
        W = np.broadcast_to(np.array(W, float), (len(P),)) if np.ndim(W) == 0 or len(np.atleast_1d(W)) == len(P) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(W)), W)
        m = W.max() + .01
        F = self.fleck(P[:, 0].min() - m, P[:, 1].min() - m, P[:, 0].max() + m, P[:, 1].max() + m)
        X, Y = self.X[F], self.Y[F]
        if X.size == 0:
            return
        A, B = P[:-1], P[1:]
        L = np.maximum(1e-9, np.hypot(*(B - A).T))
        s0 = np.concatenate([[0], np.cumsum(L)])
        beste, sg, tt, ww = np.full(X.shape, 9.0), np.zeros(X.shape), np.zeros(X.shape), np.full(X.shape, 1e-3)
        for a, b, l, s, w0, w1 in zip(A, B, L, s0, W[:-1], W[1:]):
            u = (b - a) / l
            q = np.clip((X - a[0]) * u[0] + (Y - a[1]) * u[1], 0, l)
            ex, ey = X - a[0] - u[0] * q, Y - a[1] - u[1] * q
            w = w0 + (w1 - w0) * q / l
            t = (s + q) / s0[-1]
            if zacken:
                w = w * (.62 + .38 * np.abs(np.sin(math.pi * zacken * t)) ** .7)
            r = np.hypot(ex, ey)
            d = r - w
            n = d < beste
            beste = np.where(n, d, beste)
            sg = np.where(n, (ex * -u[1] + ey * u[0]) * licht, sg)
            tt, ww = np.where(n, s + q, tt), np.where(n, w, ww)
        s = sg / np.maximum(ww, 1e-3)
        sch = np.clip((-s + .05) / .55, 0, 1)
        h = np.clip(.5 + 1.1 * np.sin(tt * schraff * 6.28 + s * 2.6), 0, 1)
        if W.max() < .036 and not rippe:                 # dünne Stängel nur schattieren, Querstriche sähen aus wie ein Tau
            h = .62
        lang = np.clip(1.6 * np.sin(s * 9.0 + 1.3 * np.sin(tt * 21)) - .9, 0, 1)      # Pinselzug in Laufrichtung
        ton = HELL * (1 - .60 * sch * h - .22 * lang * (1 - sch))
        if rippe:
            ton = np.where(np.abs(s) < .10, ton * .55, ton)
        self.setzen(F, beste, ton)

    def scheibe(self, c, r, ton=HELL, n=0, tiefe=.25, rot=0.0, kern=.28):
        """Kreis oder Blüte mit n Blättern"""
        F = self.fleck(c[0] - r - .01, c[1] - r - .01, c[0] + r + .01, c[1] + r + .01)
        X, Y = self.X[F] - c[0], self.Y[F] - c[1]
        R, a = np.hypot(X, Y), np.arctan2(Y, X) - rot
        t = np.full(X.shape, ton)
        if n:
            z = np.abs(np.cos(a * n / 2))
            rand = r * (1 - tiefe + tiefe * z ** .6)
            t = t * (1 - .5 * np.clip(1 - z * 3.2, 0, 1)) * (1 - .35 * np.clip(1 - R / (r * .75), 0, 1) * (.5 + .5 * np.sin(a * n * 5)))
            t = np.where(R < r * kern, np.where(R > r * kern * .82, .14, HELL * (1 - .4 * (X + Y < 0))), t)
            d = (R - rand) * .8
        else:
            t = t * (1 - .45 * np.clip(-(X + Y) / r, 0, 1))
            d = R - r
        self.setzen(F, d, t)

    def spiegel(self, f):
        """zeichnet f auf der rechten Hälfte und legt sie gespiegelt nach links"""
        f()
        m = self.w // 2
        self.a[:, :self.w - m] = self.a[:, m:][:, ::-1]


def bogen(c, r0, r1, a0, a1, n=40):
    """Spirale von Halbmesser r0 bei a0 nach r1 bei a1 (Grad)"""
    t = np.linspace(0, 1, n)
    a, r = np.radians(a0 + (a1 - a0) * t), r0 + (r1 - r0) * t
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def kurve(*P, n=28):
    """weiche Linie durch die Punkte (Catmull-Rom)"""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    o = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = Q[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [P[-1:]])


def akanthus(B, p, a, L, w, biege=.5, zacken=4, licht=1):
    """gezacktes Blatt ab Punkt p in Richtung a (Grad), biegt sich um biege (Bogenmaß)"""
    t = np.linspace(0, 1, 22)
    A = math.radians(a) + biege * t ** 1.4
    P = np.array(p) + np.stack([np.cumsum(np.cos(A)), np.cumsum(np.sin(A))], 1) * L / 22
    B.band(P, w * np.sin(np.pi * np.clip(t * .93 + .06, 0, 1)) ** .75, rippe=True, zacken=zacken, licht=licht)


def tendril(B, p, a, r, dreh=1, w=.007):
    """dünner eingerollter Trieb"""
    q = math.radians(a)
    c = (p[0] - dreh * r * math.sin(q), p[1] + dreh * r * math.cos(q))
    P = bogen(c, r, r * .25, a - 90 * dreh, a - 90 * dreh + 430 * dreh)
    B.band(P, [w, w * .8, w * .7])


def ranke(B, c, r, a0, dreh, gross, seed, stiel=.021):
    """große Volute um c: Stängel rollt sich ein, geschwungene Blätter nach außen und innen, in der Mitte eine üppige Blüte"""
    z = np.random.default_rng(seed)
    P = bogen(c, r, r * .52, a0, a0 + dreh * 430, 70)
    for k in range(11):
        i = 2 + k * 6
        if i > 67:
            break
        q, t = P[i], P[i + 1] - P[i]
        a = math.degrees(math.atan2(t[1], t[0]))
        aus = -dreh if k % 2 == 0 else dreh
        L = r * (.66 if aus == -dreh else .34) * z.uniform(.85, 1.15)
        if i > 48:
            L *= .55
        akanthus(B, q, a + aus * 12, L, r * (.17 if aus == -dreh else .11), aus * z.uniform(1.0, 1.7), 5, aus)
    B.band(P, [stiel, stiel * .95, stiel * .8, stiel * .6], licht=dreh)
    n = 5 if gross else 6
    R = r * (.60 if gross else .54)
    for k in range(n):                                   # äußere Blütenblätter einzeln und breit, dadurch unregelmäßig
        akanthus(B, c, 360 / n * k + 20 + z.uniform(-10, 10), R * z.uniform(.9, 1.08), R * .30, z.uniform(.3, .9) * dreh, 3)
    for k in range(n):
        akanthus(B, c, 360 / n * (k + .5) + 20, R * .62, R * .19, -.4 * dreh, 2)
    B.scheibe(c, R * .22)
    for k in range(6):
        B.scheibe((c[0] + R * .12 * math.cos(k * 1.047), c[1] + R * .12 * math.sin(k * 1.047)), R * .045, .2)


def fries(name, art, seed):
    B = Blatt(name)
    m = B.t / 2

    def rechts():
        z = np.random.default_rng(seed)
        # von der Mitte aus: Stängel, erste Volute, Gegenschwung, zweite Volute, Auslauf an der Konsole
        for p, a, L, w, bi in (((.10, .10), 58, .46, .060, .9), ((.26, .09), 38, .44, .055, 1.1), ((.40, .09), 20, .30, .045, -.9), ((.16, .09), -20, .26, .036, .5)):
            akanthus(B, p, a, L, w, bi, 6)
        B.band(kurve((.04, .11), (.30, .075), (.62, .10), (.90, m - .275)), [.042, .034, .024, .021])
        ranke(B, (1.80, m - .01), .30, 98, -1, False, seed + 1)
        ranke(B, (.92, m + .01), .29, -95, 1, True, seed)
        B.band(kurve((.90, m - .275), (1.12, .09), (1.38, .30), (1.52, .62), (1.78, m + .29)), [.021, .026, .026, .021])
        for p, a, L, w, bi in (((1.16, .11), -8, .34, .042, .6), ((1.30, .22), 8, .30, .046, 1.0), ((1.34, .26), 118, .36, .056, -1.2), ((1.44, .46), 140, .30, .046, 1.1), ((1.47, .54), 40, .24, .040, 1.0), ((1.60, .69), 170, .30, .040, -.6)):
            akanthus(B, p, a, L, w, bi, 5)
        for p, a, r, d in (((1.22, .52), 100, .060, 1), ((1.46, .10), -10, .045, 1), ((.50, .42), 60, .060, -1), ((.60, .62), 20, .05, 1), ((1.30, .73), 200, .04, -1), ((2.18, .24), 20, .05, 1), ((2.16, .58), -30, .055, -1), ((.34, .56), 80, .05, 1), ((1.56, .10), 40, .04, -1), ((.72, .72), 160, .04, 1)):
            tendril(B, p, a, r, d)
        for c, r in (((.62, .71), .068), ((1.24, .68), .060), ((2.24, .42), .082), ((2.20, .10), .062), ((2.22, .72), .055), ((1.50, .08), .040), ((.40, .70), .045)):
            for k in range(5):
                akanthus(B, c, 72 * k + 20, r, r * .40, .3, 2)
            B.scheibe(c, r * .24, .2)
        # Verbindung der freien Blüten mit dem Stängel
        for P in (((.48, .36), (.50, .56), (.60, .68)), ((2.05, .55), (2.16, .50), (2.22, .44)), ((2.02, .22), (2.12, .12), (2.19, .11))):
            B.band(kurve(*P), [.010, .008, .006])

    B.spiegel(rechts)
    if art == 'vase':
        # Kandelaber: Fuß, Schaft mit Knauf, Schale mit Blättern
        for y, w in ((.05, .15), (.10, .085), (.30, .055), (.40, .085), (.45, .15)):
            B.band([(-w, y), (w, y)], .018)
        B.band([(0, .06), (0, .22), (0, .36), (0, .50)], [.045, .07, .030, .060])
        for q in (-1, 1):
            akanthus(B, (q * .02, .48), 90 - q * 38, .30, .055, -q * .8, 5, q)
            akanthus(B, (q * .02, .20), 90 - q * 70, .20, .040, q * 1.0, 3, q)
        akanthus(B, (0, .48), 90, .27, .055, .0, 5)
    else:
        # Palmette über einem Blattkelch
        for q in (-1, 1):
            for i, a in enumerate((16, 36, 58, 78)):
                akanthus(B, (0, .30), 90 - q * a, .36 - .035 * i, .042, -q * .35, 3, q)
            akanthus(B, (0, .28), 270 + q * 40, .25, .045, q * .8, 3, q)
        akanthus(B, (0, .30), 90, .42, .045, 0, 5)
        B.scheibe((0, .30), .075)
        B.scheibe((0, .30), .035, .16)
    return B


def rollwerk():
    """hängendes Rollwerk unter der Traufe: über dem Fenstergiebel hoch, seitlich davon tief, zwischen den Fenstern flach"""
    B = Blatt('rollwerk')
    T = B.t

    def volute(x, y, r, a, d, w=.055):
        P = bogen((x, y), r, r * .20, a, a + d * 470, 60)
        B.band(P, [w, w * .95, w * .7, w * .5], licht=d)
        B.scheibe((x, y), r * .20)

    def trompete(x, y, a, L, w):
        q = math.radians(a)
        e = (x + L * math.cos(q), y + L * math.sin(q))
        B.band([(x, y), (x + (e[0] - x) * .6, y + (e[1] - y) * .6), e], [w * .35, w * .5, w], schraff=30)
        n = (-math.sin(q) * w, math.cos(q) * w)
        B.band([(e[0] - n[0], e[1] - n[1]), (e[0] + n[0], e[1] + n[1])], .012)

    def rechts():
        B.band([(0, T - .16), (1.3, T - .17), (2.2, T - .13), (2.82, T - .12)], .030)
        for x, y, a, L, w in ((.08, T - .22, 15, .30, .07), (.62, T - .30, -35, .26, .06), (1.02, T - .20, 5, .30, .075), (1.48, T - .52, -65, .30, .085), (1.72, T - .30, -30, .25, .07), (2.05, T - .18, -12, .26, .055), (1.25, T - .62, -130, .20, .055), (.48, T - .12, 160, .22, .05)):
            trompete(x, y, a, L, w)
        for x, y, r, a, d in ((.36, T - .26, .16, 100, 1), (.80, T - .24, .15, 80, -1), (1.18, T - .40, .19, 95, 1), (1.52, T - .30, .20, 60, -1), (1.40, T - .74, .15, 100, 1), (1.86, T - .30, .15, 110, 1), (2.22, T - .19, .11, 80, -1), (1.02, T - .58, .10, 40, -1)):
            volute(x, y, r, a, d, .28 * r + .012)
        for p, a, L, b in (((.55, T - .16), -60, .22, -.8), ((1.66, T - .52), -40, .26, .9), ((1.98, T - .40), -50, .22, 1.0), ((2.36, T - .16), -30, .22, .9), ((1.24, T - .82), -100, .20, .8), ((2.02, T - .12), 200, .16, .6), ((.98, T - .12), -80, .18, .6)):
            akanthus(B, p, a, L, .045, b, 3)
        for p, a, L, b in (((.22, T - .10), 30, .24, -.7), ((.92, T - .08), 200, .22, .7), ((1.34, T - .10), 20, .26, -.8), ((1.74, T - .10), 10, .26, -.7), ((2.44, T - .08), 190, .24, .6), ((2.62, T - .20), 200, .20, -.8), ((1.30, T - .52), -20, .20, .9), ((1.60, T - .66), -70, .24, 1.0), ((.90, T - .44), -110, .18, -.8), ((2.18, T - .32), -40, .18, .9)):
            akanthus(B, p, a, L, .040, b, 4)
        # Blüte in der Mitte zwischen zwei Fenstern
        for k in range(8):
            akanthus(B, (2.79, T - .20), 45 * k, .15, .032, .4, 2)
        B.scheibe((2.79, T - .20), .040)
        tendril(B, (2.55, T - .24), -20, .06, -1)
        tendril(B, (1.62, T - .98), -80, .055, 1)

    B.spiegel(rechts)
    for k in range(5):
        akanthus(B, (0, T - .20), -90 + (k - 2) * 38, .20, .040, 0, 3)
    B.scheibe((0, T - .20), .050)
    return B


def kette():
    B = Blatt('kette', .05)
    n = 32
    d = B.b / n
    r = np.abs((B.X + B.b / 2) % d - d / 2)
    y = B.Y - B.t / 2
    R = np.hypot(r, y)
    ring = np.abs(R - .050) - .013
    kn = R - .018
    ver = np.maximum(np.abs(y) - .011, .060 - r)
    q = np.minimum(np.minimum(ring, kn), ver)
    B.a = np.where(q < 0, HELL * np.where(y < -.01, .72, 1), B.a)
    for u in (.006, B.t - .006):
        B.a = np.where(np.abs(B.Y - u) < .010, HELL, B.a)
    return B


def giebel():
    B = Blatt('giebel')
    h = B.t

    def rechts():
        for x, r in ((.30, .105), (.60, .075), (.84, .045)):
            P = bogen((x, r + .02), r, r * .3, 170, 170 - 460, 50)
            B.band(P, [r * .30, r * .24, r * .15])
            akanthus(B, (x + r * .4, .03), 40, r * 1.9, r * .35, -.7, 3)
            B.scheibe((x, r + .02), r * .25)
        B.band([(.10, .03), (.95, .022)], .012)
        akanthus(B, (.12, .06), 62, .22, .035, -.5, 4)

    B.spiegel(rechts)
    # Muschel in der Mitte
    for k in range(7):
        akanthus(B, (0, .07), 90 + (k - 3) * 24, .29 - .012 * abs(k - 3), .034, 0, 2)
    B.scheibe((0, .08), .055)
    B.scheibe((0, .08), .024, .16)
    # außerhalb des Dreiecks dunkel lassen
    B.a = np.where(B.Y > h * (1 - np.abs(B.X) / (B.b / 2)) + .004, DUNKEL, B.a)
    return B


def uhr():
    """Sonnenuhr: ovale Scheibe mit Ziffernring, Stundenlinien, Sonne; außerhalb dunkel"""
    from PIL import Image, ImageDraw, ImageFont
    B = Blatt('uhr')
    X, Y = B.X, B.Y - B.t / 2
    e = np.hypot(X / (B.b / 2 - .02), Y / (B.t / 2 - .02))
    B.a = np.where(e < 1, .60, B.a)
    B.a = np.where(np.abs(e - .985) < .012, .30, B.a)
    B.a = np.where(e < .80, .19, B.a)
    B.a = np.where(np.abs(e - .80) < .012, .72, B.a)
    o = (0, .62 + B.t / 2)
    for i in range(6):                                   # Datumslinien
        P = kurve((-.62, .18 - .10 * i + B.t / 2 - .02 * i * i * .4), (0, .05 - .13 * i + B.t / 2), (.62, .30 - .13 * i + B.t / 2))
        P = P[np.hypot(P[:, 0] / .70, (P[:, 1] - B.t / 2) / .86) < .98]
        if len(P) > 3:
            B.band(P, .0045)
    im = Image.new('L', (B.w, B.h), 0)
    dr = ImageDraw.Draw(im)
    for f in ('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', '/System/Library/Fonts/Times.ttc'):
        try:
            fo = ImageFont.truetype(f, 44)
            break
        except OSError:
            fo = ImageFont.load_default()
    for i, t in enumerate(('IV', 'III', 'II', 'I', 'XII', 'XI', 'X', 'IX', 'VIII')):
        a = math.radians(-8 - 164 / 8 * i)
        x, y = .79 * math.cos(a), 1.0 * math.sin(a)
        B.band([(o[0], o[1] - .05), (x * .84, y * .84 + B.t / 2)], .0035)
        z = Image.new('L', (110, 60), 0)
        ImageDraw.Draw(z).text((55, 30), t, fill=255, font=fo, anchor='mm')
        z = z.rotate(math.degrees(a) + 90, expand=True, resample=Image.BICUBIC)
        im.paste(255, (int((x + B.b / 2) * B.k - z.width / 2), int((B.t / 2 - y) * B.k - z.height / 2)), z)
    m = np.asarray(im) / 255
    B.a = B.a * (1 - m) + .05 * m
    for k in range(16):                                  # Sonne
        akanthus(B, (0, o[1]), 22.5 * k, .20 if k % 2 == 0 else .14, .020, .25 * (-1) ** k, 0)
    B.scheibe(o, .075)
    B.band([(0, o[1]), (.03, B.t / 2 - .10), (.05, B.t / 2 - .42)], .010)     # Schatten werfender Stab, gemalt
    return B


def diamant():
    """zwei Reihen gemalter Diamantquader im Verband: Licht von links oben, untere Flanken dunkel mit Pinselstrich"""
    B = Blatt('diamant')
    z = np.random.default_rng(4)
    h, b = .49, .98
    for r in (0, 1):
        for s in (-2, -1, 0, 1, 2):
            x0, y0 = s * b + (b / 2 if r else 0), r * h
            u, v = B.X - x0, B.Y - y0
            m = (u >= 0) & (u < b) & (v >= 0) & (v < h)
            # Abstand zu den vier Kanten: die nächste Kante bestimmt die Flanke; der Grat ist eine kurze Linie
            f = np.stack([v, h - v, u * .78, (b - u) * .78], -1)
            k = np.argmin(f, -1)
            t = np.array([.085, .66, .52, .20])[k]
            tief = np.min(f, -1)
            st = .5 + .5 * np.sin(B.X * 310 + 3 * np.sin(B.Y * 37 + s) + B.Y * 60)
            t = t * (1 + (.32 * st - .16) * np.isin(k, (0, 3))) + .02 * np.sin(B.X * 41 + B.Y * 23)
            t = np.where(tief > .200, .70, t)            # schmaler heller Grat
            t = np.where(tief < .020, .64, t)             # geputzte Fuge
            t = np.where((tief >= .020) & (tief < .026), .16, t)
            B.a = np.where(m, t, B.a)
    return B


def wappen():
    """acht Schilde, vereinfacht nach den Ahnenwappen: Farben linear, jeder füllt sein Feld bis zum Rand"""
    from PIL import Image, ImageDraw
    G, S, R, B, W, N = (176, 124, 34), (26, 25, 26), (150, 34, 26), (38, 74, 132), (214, 208, 192), (54, 104, 52)
    o = []
    q = 4                                                 # vierfach zeichnen, dann verkleinern: glatte Kanten
    w, h = 184 * q, 195 * q

    def feld(c):
        im = Image.new('RGB', (w, h), c)
        return im, ImageDraw.Draw(im)

    def loewe(d, x, y, k, c, streifen=None):
        """steigender Löwe aus wenigen Kurven, nach links gewandt"""
        P = lambda L: [(x + a * k, y + b * k) for a, b in L]
        zug = lambda L, br: d.line([tuple(p) for p in np.array(P(kurve(*L, n=10)))], fill=c, width=int(br * k), joint='curve')
        zug([(.02, .30), (.10, .05), (.04, -.18), (-.06, -.32)], .20)
        d.ellipse([x - .22 * k, y - .50 * k, x + .06 * k, y - .22 * k], fill=c)
        d.polygon(P([(-.20, -.42), (-.32, -.35), (-.31, -.29), (-.18, -.27)]), fill=c)
        for L in (((-.02, -.16), (-.22, -.18), (-.34, -.10)), ((.00, -.06), (-.20, -.02), (-.30, .08)), ((.02, .28), (-.12, .30), (-.20, .46)), ((.10, .26), (.22, .34), (.16, .50)), ((.12, .26), (.34, .20), (.30, -.04), (.40, -.24), (.32, -.38))):
            zug(L, .075)
            e = L[-1]
            d.ellipse([x + (e[0] - .055) * k, y + (e[1] - .055) * k, x + (e[0] + .055) * k, y + (e[1] + .055) * k], fill=c)
        d.polygon(P([(-.17, -.48), (-.15, -.58), (-.10, -.51), (-.05, -.60), (-.01, -.50), (.04, -.55), (.03, -.44)]), fill=G if c != S else R)

    im, d = feld(G)                                       # Sachsen: neunmal geteilt, Rautenkranz
    for i in range(5):
        d.rectangle([0, h * (2 * i) / 10, w, h * (2 * i + 1) / 10], fill=S)
    P = kurve((.02, .10), (.45, .40), (.98, .92))
    d.line([(a * w, b * h) for a, b in P], fill=N, width=w // 9)
    for a, b in P[4::7]:
        d.polygon([((a + .02) * w, (b - .20) * h), ((a + .09) * w, (b - .08) * h), ((a - .05) * w, (b - .04) * h)], fill=N)
    o.append(im)
    im, d = feld(G); loewe(d, w * .5, h * .52, w * .80, S); o.append(im)                       # Meißen
    im, d = feld(B); loewe(d, w * .5, h * .52, w * .80, W)                                      # Thüringen: gestreift
    a = np.asarray(im).copy(); m = (np.abs(a.astype(int) - np.array(W)).sum(-1) < 12) & ((np.arange(h)[:, None] // (h // 14)) % 2 == 0)
    a[m] = R; o.append(Image.fromarray(a))
    im, d = feld(G)                                       # Landsberg: zwei Pfähle
    for i in (1, 3):
        d.rectangle([w * i / 5, 0, w * (i + 1) / 5, h], fill=B)
    o.append(im)
    im, d = feld(S); d.rectangle([0, h / 2, w, h], fill=W)                                      # Erzmarschall: gekreuzte Schwerter
    for s in (-1, 1):
        d.line([(w * (.5 - s * .32), h * .88), (w * (.5 + s * .30), h * .12)], fill=R, width=w // 22)
        d.line([(w * (.5 - s * .32 + s * .02), h * .66), (w * (.5 - s * .10 + s * .02), h * .84)], fill=R, width=w // 26)
    o.append(im)
    im, d = feld(W)                                       # Altenburg: Rose
    for r, c in ((.30, R), (.13, G)):
        for k in range(5):
            a = 2 * math.pi * k / 5 - math.pi / 2
            x, y = w * (.5 + r * .72 * math.cos(a)), h * .5 + w * r * .72 * math.sin(a)
            d.ellipse([x - w * r * .52, y - w * r * .52, x + w * r * .52, y + w * r * .52], fill=c)
    o.append(im)
    im, d = feld(W)                                       # Brehna: drei Seeblätter
    for x, y in ((.30, .30), (.70, .30), (.50, .68)):
        for s in (-1, 1):
            d.ellipse([w * (x + s * .065 - .085), h * (y - .10), w * (x + s * .065 + .085), h * (y + .06)], fill=R)
        d.polygon([(w * (x - .145), h * (y + .005)), (w * (x + .145), h * (y + .005)), (w * x, h * (y + .19))], fill=R)
    o.append(im)
    im, d = feld(W)                                       # Eisenberg: drei Balken
    for i in range(3):
        d.rectangle([0, h * (.10 + .31 * i), w, h * (.25 + .31 * i)], fill=B)
    o.append(im)
    return [(np.asarray(i.resize((184, 195), Image.LANCZOS)) / 255.) for i in o]


def bogenbild():
    a = np.full((N, N), DUNKEL)
    for B in (fries('fries_a', 'vase', 11), fries('fries_b', 'palmette', 23), rollwerk(), kette(), giebel(), uhr(), diamant()):
        a[B.y0:B.y0 + B.h, B.x0:B.x0 + B.w] = B.a
    # Putz ist nie ganz gleichmäßig: feines Korn und weiche Wolken
    z = np.random.default_rng(1)
    g = z.normal(0, 1, (N, N))
    g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1) + np.roll(g, (1, 1), (0, 1))) / 2
    x = np.linspace(0, 6.2832, N, endpoint=False)
    w = sum(np.sin(x[None] * i + p) * np.sin(x[:, None] * j + q) for i, j, p, q in ((3, 5, 1, 2), (7, 4, 0, 5), (11, 13, 3, 1), (17, 9, 2, 4)))
    return np.clip(a * (1 + .035 * g + .045 * w), 0, 1)


def srgb(a):
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


if __name__ == '__main__':
    from PIL import Image
    a = bogenbild()
    # Dunkler Grund ist blaugrau, Weiß leicht warm
    f = np.clip((a - .05) / .5, 0, 1)[..., None]
    c = a[..., None] * ((1 - f) * np.array([.90, 1.0, 1.20]) + f * np.array([1.035, 1.0, .93]))
    c = srgb(np.clip(c, 0, 1))
    for i, q in enumerate(wappen()):
        x, y, b, h = FELD['wappen_%d' % i][:4]
        c[y:y + h, x:x + b] = q
    Image.fromarray((c * 255 + .5).astype(np.uint8)).save(sys.argv[1], quality=92)
