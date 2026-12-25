"""Ostseite des Altmarkts (Haus Altmarkt, Altmarkt 5 und 6, Wilsdruffer Straße bis Weiße Gasse): Lagen, Höhen und gemeinsame Bauglieder.

Umrisse aus dem Kataster, Dächer aus Laserdaten (Raster 1 m, Stand 2024). Fassaden: Kopfbau über eine Entzerrung seiner Westfront, lange
Zeile mit ausgerichteter Kamera (Restfehler um einen Bildpunkt), Wilsdruffer Straße nach einem Foto von der Frauenkirche, Höfe nach einem
Luftbild. Beide Zeilen haben dieselben Geschosshöhen, die Wohnfenster stimmen zwischen den Fotos auf wenige Zentimeter überein.
Angenommen: Läden und Räume, Rückseiten der Hofbauten, Südseite am Kreuzkirchplatz, Untergeschosse an der Weißen Gasse im Einzelnen.
"""
from amlib import *
from awlib import f3, ladenraum
import rellib

LAMPEN = []
EIS = dict(age=.50, ash=0)
SIMS, STEIN, HELL = 'OSims', 'OSandstein', 'OPutzHell'

# ---------------------------------------------------------------- Lagen
KS, KN_, KO = (610.3, 92.7), (617.7, 60.8), (635.22, 64.89)                          # Kopfbau: Südwest-, Nordwest-, Nordostecke
ZN, ZS = (615.2, 93.8), (603.5, 141.7)                                               # lange Zeile
EN, ES, EO = (602.8, 141.5), (598.4, 157.6), (615.9, 162.3)                          # Ecktrakt
WO, WW = (713.3, 89.3), (634.0, 69.65)                                               # Wilsdruffer Straße, Ost- und Westende
GK, GS = (710.4, 108.3), (702.6, 134.0)                                              # Weiße Gasse: Knick und Südende
HI = (631.9, 83.0)                                                                   # innere Hofecke

# Höhen der beiden Zeilen
G0, G1, G2 = 5.95, 9.44, 10.62                                                       # Gurt über dem Laden, Hauptgurt, Oberkante Steinband
REIHEN = [(10.66, 12.65), (13.96, 16.00), (17.32, 19.36), (20.63, 22.50)]
KRANZ_U, KRANZ_O, BRUEST = 23.30, 23.82, 24.72
DZ = -1.35                                                                           # Rücksprung des Dachgeschosses
TRAUFE, FIRST = 26.86, 32.95

GURT_K = lambda y: [(0, y), (.05, y), (.07, y + .05), (.07, y + .09), (0, y + .13)]
GURT_G = [(0, G1), (.06, G1 + .01), (.10, G1 + .10), (.24, G1 + .17), (.30, G1 + .30), (.38, G1 + .34), (.38, G1 + .42), (.04, G1 + .47)]
KRANZ_G = [(0, KRANZ_U), (.05, KRANZ_U + .01), (.08, KRANZ_U + .10), (.24, KRANZ_U + .16), (.28, KRANZ_U + .28), (.46, KRANZ_U + .33), (.52, KRANZ_U + .45), (.52, KRANZ_O), (-.30, KRANZ_O + .02)]


class Dach:
    """Neigung einer Dachfläche: Traufe bei dt, First bei df"""

    def __init__(self, traufe=TRAUFE, first=FIRST, dt=DZ + .45, df=-7.6):
        self.t, self.f, self.dt, self.df = traufe, first, dt, df

    def tiefe(self, y):
        return self.dt - (y - self.t) * (self.dt - self.df) / (self.f - self.t)

    def hoehe(self, d):
        return self.t + (self.dt - d) * (self.f - self.t) / (self.dt - self.df)


def dachhaut(g, w, a0, a1, D, kerben=(), mat='OZiegel', o0=None, o1=None, bis=None):
    """vordere Dachfläche von der Traufe zum First; kerben = (Mitte, halbe Breite, Wandtiefe) gemauerter Dachhäuser, o0/o1 = Firstenden bei Walmen"""
    P = [f3(w, a0, D.dt, D.t)]
    for c, h, d in sorted(kerben):
        P += [f3(w, c - h, D.dt, D.t), f3(w, c - h, d - .05, D.hoehe(d - .05)), f3(w, c + h, d - .05, D.hoehe(d - .05)), f3(w, c + h, D.dt, D.t)]
    P += [f3(w, a1, D.dt, D.t), f3(w, a1 if o1 is None else o1, D.df, D.f), f3(w, a0 if o0 is None else o0, D.df, D.f)]
    g.dach(mat, P, age=.4, ash=0)


def lampe(w, s, d, y, watt):
    LAMPEN.append((f3(w, s, d, y), float(watt)))


def rueck(w, s0, s1, d):
    """dieselbe Strecke von hinten gesehen, Fläche in der Tiefe d"""
    return Wand([w.xz(s1, d), w.xz(s0, d)])


def block(g, w, s0, s1, y0, y1, d0, d1, mat, faces='flrt', **k):
    """freistehender Quader mit Rückseite"""
    k = {**ST, **k}
    kasten(g, w, s0, s1, y0, y1, d0, d1, mat, faces, **k)
    v = rueck(w, s0, s1, d0)
    g.rect(v, 0, v.L, y0, y1, 0, mat, **k)


def liegend(g, w, s0, s1, d0, d1, y, mat, oben=True, **k):
    g.poly(mat, [f3(w, s0, d0, y), f3(w, s1, d0, y), f3(w, s1, d1, y), f3(w, s0, d1, y)], n=(0, 1 if oben else -1, 0), **{**ST, **k})


# ---------------------------------------------------------------- Fenster
def sprossen(g, w, a, b, u, o, z, fl=2, sp=2, re=3, raum=3, kampf=None, holz='AHolz'):
    """weißes Sprossenfenster: fl Flügel mit je sp Spalten und re Reihen, kampf = Höhe eines festen Kämpfers"""
    g.scheibe_raum(w, a, b, u, o, z, raum)
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        for i in range(1, fl):
            x = a + (b - a) * i / fl
            g.rect(w, x - .06, x + .06, u, o, z + .02, holz, **N0)
        for i in range(1, re, 1 if re < 4 else 2):
            y = u + (o - u) * i / re
            g.rect(w, a, b, y - .03, y + .03, z + .02, holz, **N0)
        return
    t = z + .055
    for p, q in ((a, a + .075), (b - .075, b)):
        kasten(g, w, p, q, u, o, z, t, holz, 'flr')
    kasten(g, w, a, b, u, u + .10, z, t, holz, 'ft')
    kasten(g, w, a, b, o - .075, o, z, t, holz, 'fb')
    for i in range(1, fl):
        x = a + (b - a) * i / fl
        kasten(g, w, x - .06, x + .06, u, o, z, t + .015, holz, 'flr')
    if kampf:
        kasten(g, w, a, b, kampf - .050, kampf + .050, z, t + .03, holz, 'ftb')
    vor, g.grp = g.grp, 'nah'
    for i in range(fl):
        p, q = a + (b - a) * i / fl, a + (b - a) * (i + 1) / fl
        for j in range(1, sp):
            x = p + (q - p) * j / sp
            kasten(g, w, x - .015, x + .015, u + .1, o - .07, z, t - .02, holz, 'flr')
    for i in range(1, re):
        y = u + .08 + (o - u - .15) * i / re
        if kampf and abs(y - kampf) < .12:
            continue
        kasten(g, w, a, b, y - .015, y + .015, z, t - .022, holz, 'ftb')
    g.grp = vor


def verkroepft(w, s0, s1, P, d=0.0, vor=.10):
    """Grundriss eines Gesimses, das um die Wandvorlagen P herumläuft"""
    if lmlib.GROB:
        return [(s0, d), (s1, d)]
    Q = []
    for a, b in sorted(P):
        a, b = max(a, s0), min(b, s1)
        Q += [(a, d + vor), (b, d + vor)] if a <= s0 + 1e-6 and b >= s1 - 1e-6 else ([(a, d + vor)] if a <= s0 + 1e-6 else [(a, d), (a, d + vor)]) + ([(b, d + vor)] if b >= s1 - 1e-6 else [(b, d + vor), (b, d)])
    if not Q or Q[0][0] > s0 + 1e-6:
        Q = [(s0, d)] + Q
    if Q[-1][0] < s1 - 1e-6:
        Q += [(s1, d)]
    return Q


def fenster(g, w, c, br, u, o, d=0.0, n=1, rand=.20, oben=.22, unten=.18, fl=2, sp=2, re=3, raum=3, vor=.05, tief=.20, gitter_=False, bank=True, mat=SIMS, kampf=None):
    """Fenster in glattem Steinrahmen; n Lichter mit Steinpfosten dazwischen, br = lichte Breite über alles. Liefert den Ausschnitt der Wand"""
    a, b = c - br / 2, c + br / 2
    m = .18
    t = (br - m * (n - 1)) / n
    H = [(a + i * (t + m), a + i * (t + m) + t, u, o) for i in range(n)]
    q = (a - rand, b + rand, u - unten, o + oben)
    if lmlib.FLACH:
        g.rect(w, *q, d + .03, mat, **ST)
        for h in H:
            g.scheibe_raum(w, *h, d + .06, raum)
        return q
    z = steinrahmen(g, w, *q, H, d, vor=vor, tief=tief, kante=False, mat=mat)
    for h in H:
        sprossen(g, w, *h, z, fl, sp, re, raum, kampf)
    if not lmlib.GROB:
        e = .045                                                                     # innere Profilleiste
        for p, r, y0, y1, k in ((a - e, a, u, o + e, 'fl'), (b, b + e, u, o + e, 'fr'), (a, b, o, o + e, 'ft')):
            kasten(g, w, p, r, y0, y1, d + vor, d + vor + .025, mat, k, **ST)
        if bank:
            kasten(g, w, q[0] - .04, q[1] + .04, u - unten - .02, u - unten + .08, d, d + vor + .07, mat, 'flrtb', **ST)
        if gitter_:
            brustgitter(g, w, a, b, u + .04, u + .50, d - .02)
    return (q[0] + .06, q[1] - .06, q[2] + .06, q[3] - .06)


def brustgitter(g, w, a, b, y0, y1, d, mat='AEisen'):
    """niedriges Eisengitter mit Kreisen vor den Fenstern"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for y in (y0, y1):
        kasten(g, w, a, b, y - .012, y + .012, d - .012, d + .012, mat, 'ftb')
    n = max(3, int(round((b - a) / .22)))
    for i in range(n + 1):
        s = a + (b - a) * i / n
        g.tube(mat, [f3(w, s, d, y0), f3(w, s, d, y1)], .007, 4, **N0)
    r = min((b - a) / n, y1 - y0) * .42
    for i in range(n):
        s = a + (b - a) * (i + .5) / n
        g.tube(mat, [f3(w, s + r * math.cos(t), d, (y0 + y1) / 2 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)], .006, 4, **N0)
    g.grp = vor


def haube(g, w, c, br, y, d, stich=.24, aus=.20, feld=True, mat=SIMS, unten=None):
    """flach gewölbte Verdachung; darunter ein Steinfeld mit eingezogenen Seiten bis zur Höhe unten"""
    if lmlib.FLACH:
        return
    X = np.linspace(-br / 2, br / 2, 5 if lmlib.GROB else 13)
    r = (br * br / 4 + stich * stich) / (2 * stich)
    F = lambda x: y + stich - r + np.sqrt(np.maximum(0, r * r - np.asarray(x) ** 2))
    if lmlib.GROB:
        g.between(w, c + X, F(X) - .06, F(X) + .16, d + aus * .5, mat, **ST)
        return
    g.sweep(mat, [(c + x, v) for x, v in zip(X, F(X))], [(.17, d - .02), (.17, d + aus * .9), (.13, d + aus), (.09, d + aus), (.06, d + aus * .78), (.01, d + aus * .7), (-.03, d + aus * .38), (-.08, d + aus * .3), (-.10, d + .03), (-.10, d - .02)], w=w, plane='v', caps=True, **ST)
    if feld:
        u = y - .36 if unten is None else unten
        a = br * .43
        S = [(a, y - .06), (a * .985, y - .16), (a * .86, y - .24), (a * .80, y - .30)]
        S = [q for q in S if q[1] > u + .03] + [(a * .86, u)]
        q = c + np.linspace(-S[0][0], S[0][0], 9)
        P = [(c - x, v) for x, v in S[::-1]] + [(k, float(F(k - c)) - .05) for k in q[1:-1]] + [(c + x, v) for x, v in S]
        n = (w.n[0][0], 0, w.n[0][1])
        g.poly(mat, [f3(w, k, d + .06, v) for k, v in P], n=n, **ST)
        g.sweep(mat, P, [(0, d - .01), (0, d + .06)], w=w, plane='v', closed=True, smooth=False, **ST)


def welle(g, w, c, br, y, d, stich=.30, aus=.22, unten=None, mat=SIMS):
    """Verdachung mit waagerechten Enden und aufgewölbter Mitte, darunter das eingezogene Steinfeld"""
    if lmlib.FLACH:
        return
    h = br / 2
    F = lambda x: y + stich * (.5 + .5 * np.cos(np.pi * np.clip(np.abs(x) / (h * .72), 0, 1))) ** .75
    X = np.array([-h, -h * .72, 0, h * .72, h]) if lmlib.GROB else np.concatenate([[-h], np.linspace(-h * .74, h * .74, 15), [h]])
    if lmlib.GROB:
        g.between(w, c + X, F(X) - .05, F(X) + .14, d + aus * .5, mat, **ST)
        return
    g.sweep(mat, [(c + x, v) for x, v in zip(X, F(X))], [(.13, d - .02), (.13, d + aus * .9), (.10, d + aus), (.06, d + aus), (.03, d + aus * .72), (-.02, d + aus * .6), (-.05, d + aus * .30), (-.05, d - .02)], w=w, plane='v', caps=True, **ST)
    u = y - .34 if unten is None else unten
    a = h * .70
    S = [(a, y - .02), (a * .98, y - .10), (a * .88, y - .17), (a * .86, u)]
    q = np.linspace(-a, a, 9)
    P = [(c - x, v) for x, v in S[::-1]] + [(c + k, float(F(np.array([k]))[0]) - .03) for k in q[1:-1]] + [(c + x, v) for x, v in S]
    g.poly(mat, [f3(w, k, d + .045, v) for k, v in P], n=(w.n[0][0], 0, w.n[0][1]), **ST)
    g.sweep(mat, P, [(0, d - .01), (0, d + .045)], w=w, plane='v', closed=True, smooth=False, **ST)


def rankenfeld(g, w, s0, s1, y0, y1, d, saat=0, mat='ARelief', rand=True):
    """vertieftes Relieffeld mit verschlungenen Ranken und Blättern, spiegelgleich um die Mitte, frei entworfen"""
    if lmlib.FLACH:
        return
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, d + .012, mat, **ST)
        return
    r = random.Random(saat)
    m, h, b = (s0 + s1) / 2, y1 - y0, (s1 - s0) / 2
    g.rect(w, s0, s1, y0, y1, d + .004, mat, **ST)
    if rand:
        e = min(.05, h * .1)
        for a, c, u, o, k in ((s0, s0 + e, y0, y1, 'flr'), (s1 - e, s1, y0, y1, 'flr'), (s0, s1, y0, y0 + e, 'ft'), (s0, s1, y1 - e, y1, 'fb')):
            kasten(g, w, a, c, u, o, d, d + .035, mat, k, **ST)
    vor, g.grp = g.grp, 'nah'
    T = lambda pts, rr, n=5: g.tube(mat, [f3(w, m + x, d + .012 + z, y0 + y) for x, y, z in pts], rr, n, **ST)
    k = h * .040
    art = saat % 3
    if h > 2.5 * b:                                                                  # schmales hohes Feld: Wellenranke mit Blättern
        n, k = max(3, int(h / b / 1.1)), b * .10
        S = lambda t: (b * .30 * math.sin(t * n * math.pi), h * (.05 + .90 * t))
        T([(*S(t), .012) for t in np.linspace(0, 1, n * 6 + 1)], [k] * (n * 6 + 1))
        for i in range(n):
            x, y = S((i + .5) / n)
            q = 1 if x > 0 else -1
            for a, l in ((.9, 1.0), (.15, .8), (1.7, .8)):
                T([(x, y, .01), (x - q * math.cos(a) * b * .55 * l, y + math.sin(a) * b * .55 * l, .028), (x - q * math.cos(a) * b * 1.05 * l, y + math.sin(a) * b * .85 * l, .004)], [k * .7, k * 1.9, k * .3])
        g.grp = vor
        return
    for q in (-1, 1):
        n = max(1, int(round(b / h * .95)))
        for i in range(n):                                                           # große Spiralen
            c, z = q * b * (i + .56) / n, h * (.52 + .06 * (-1) ** i)
            R = min(b / n * .46, h * .36)
            auf = (-1) ** (i + art) * q
            P = [(c + R * (1 - .72 * t) * math.cos(auf * (t * 7.2 + .6)), z + R * (1 - .72 * t) * math.sin(auf * (t * 7.2 + .6)), .012 * math.sin(t * 9)) for t in np.linspace(0, 1, 15)]
            T(P, [k * (1.1 - .5 * t) for t in np.linspace(0, 1, 15)])
            for j in range(5):                                                       # Blätter außen an der Spirale
                t = auf * (j * 1.25 + r.uniform(0, .5))
                a, e = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]) * auf
                o = np.array([c, z]) + a * R * .92
                f = min(h * .20, .15)
                Q = [o, o + a * f * .4 + e * f * .35, o + a * f * .55 + e * f * .9]
                Q = [np.array([x, min(max(y, h * .10), h * .90)]) for x, y in Q]
                T([(Q[0][0], Q[0][1], .0), (Q[1][0], Q[1][1], .014), (Q[2][0], Q[2][1], .0)], [k * .5, k * 1.45, k * .25])
        if art == 1:                                                                 # Bogen, der beide Hälften verbindet
            T([(q * b * t, h * (.16 + .62 * t ** 2), .012) for t in np.linspace(0, .84, 8)], [k * .9] * 8)
        elif art == 2:
            T([(q * b * t, h * (.86 - .60 * t ** 1.6), .012) for t in np.linspace(0, .84, 8)], [k * .9] * 8)
    if art == 0:                                                                     # Mittelmotiv: Blüte oder Fächer
        for t in np.linspace(0, 2 * math.pi, 8)[:-1]:
            T([(0, h * .5, .01), (math.cos(t) * h * .13, h * .5 + math.sin(t) * h * .13, .022), (math.cos(t) * h * .24, h * .5 + math.sin(t) * h * .24, .0)], [k * .8, k * 1.5, k * .3])
    else:
        for t in np.linspace(-.9, .9, 5):
            T([(0, h * .22, .01), (math.sin(t) * h * .22, h * .22 + math.cos(t) * h * .26, .022), (math.sin(t) * h * .40, h * .22 + math.cos(t) * h * .48, .0)], [k * .8, k * 1.35, k * .3])
    g.grp = vor


def bogenfenster(g, w, c, br, u, k, stich, d=0.0, rand=.28, oben=.30, vor=.07, tief=.24, raum=3, spalten=4, brust=.88, mat=SIMS, gold=False):
    """hohes Fenster mit Stichbogen im Steinrahmen; k = Kämpfer, stich = Höhe des Bogens. Liefert den Ausschnitt der Wand"""
    a, b, top = c - br / 2, c + br / 2, k + stich
    q = (a - rand, b + rand, u - .04, top + oben)
    if lmlib.FLACH:
        g.rect(w, *q, d + .03, mat, **ST)
        g.scheibe_raum(w, a, b, u, k + stich * .7, d + .06, raum)
        return q
    op = lmlib.Op(c, br, u, k, 'seg', rise=stich, n=4 if lmlib.GROB else 10)
    g.panel(w, *q, [op], d=d + vor, mat=mat, **ST)
    if lmlib.GROB:
        g.scheibe_raum(w, a, b, u, top, d + vor - .06, raum)
        g.rect(w, a, b, k - .55, k - .45, d + vor - .03, 'AHolz', **N0)
        g.rect(w, c - .04, c + .04, u, top, d + vor - .03, 'AHolz', **N0)
        return (q[0] + .06, q[1] - .06, q[2] + .05, q[3] - .06)
    wangen(g, w, *q, d, d + vor, mat, 'lrt', **ST)
    P = op.contour()
    g.sweep(mat, P, [(.11, d + vor), (.11, d + vor + .035), (.02, d + vor + .035), (0, d + vor), (0, d - tief)], w=w, plane='v', **ST)
    if gold:
        g.sweep('AGold', P, [(rand - .035, d + vor), (rand - .035, d + vor + .012), (rand - .06, d + vor + .012), (rand - .06, d + vor)], w=w, plane='v', **N0)
    z = d - tief
    g.scheibe_raum(w, a, b, u, top, z, raum)
    t = z + .06
    for p, r in ((a, a + .08), (b - .08, b)):
        kasten(g, w, p, r, u, k + .02, z, t, 'AHolz', 'flr')
    X = np.linspace(a, b, 11)
    Y = op.hi(X)
    g.between(w, X, Y - .09, Y + .02, t, 'AHolz', **N0)
    ym = k - .52                                                                     # kräftiger Kämpfer unter dem Oberlicht
    kasten(g, w, a, b, u, u + .10, z, t, 'AHolz', 'ft')
    kasten(g, w, a, b, ym - .06, ym + .06, z, t + .03, 'AHolz', 'ftb')
    n = max(2, spalten)
    for i in range(1, n):
        s = a + br * i / n
        e = .055 if i * 2 == n else .016
        kasten(g, w, s - e, s + e, u, float(op.hi(np.array([s]))[0]), z, t + (.012 if e > .05 else -.02), 'AHolz', 'flr')
    m = max(1, int(round((ym - u) / .84)))
    for i in range(1, m):
        y = u + (ym - u) * i / m
        kasten(g, w, a, b, y - .016, y + .016, z, t - .022, 'AHolz', 'ftb')
    if brust:
        brustgitter(g, w, a + .02, b - .02, u + .06, u + brust, d + .02)
    return (q[0] + .06, q[1] - .06, q[2] + .05, q[3] - .06)


def lisene(g, w, a, b, y0, y1, d=0.0, vor=.10, mat=HELL, fuss=True):
    """helle Wandvorlage mit Steinfuß und schmalem Halsgesims"""
    kasten(g, w, a, b, y0, y1, d, d + vor, mat, 'flr', **ST)
    if lmlib.GROB:
        return
    if fuss:
        kasten(g, w, a - .03, b + .03, y0, y0 + (.76 if fuss is True else fuss), d, d + vor + .03, SIMS, 'flrt', **ST)
    kasten(g, w, a - .03, b + .03, y1 - .30, y1 - .22, d, d + vor + .04, SIMS, 'flrtb', **ST)


def fallrohr(g, w, s, y0, y1, d=.16):
    if lmlib.GROB:
        return
    g.tube('GMetallDunkel', [f3(w, s, d, y0), f3(w, s, d, y1)], .065, 8, **N0)
    for y in np.arange(y0 + 1.0, y1, 2.6):
        kasten(g, w, s - .085, s + .085, y - .02, y + .02, d - .16, d + .08, 'GMetallDunkel', 'flrtb')


# ---------------------------------------------------------------- Balustraden
def balustrade(g, w, s0, s1, P, y0, y1, d=0.0, tief=.30, mat='OSimsDunkel', schritt=.30, wechsel=3.2, docke='OSims'):
    """Steinbrüstung: P = Bereiche der Postamente (von, bis), dazwischen Docken; sehr lange Felder bekommen Zwischenpfosten"""
    X = [s0] + [q for p in sorted(P) for q in p] + [s1]
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
        if b - a < .06:
            continue
        if i % 2:
            block(g, w, a, b, y0, y1 - .02, d - tief / 2 - .05, d + tief / 2 + .05, mat)
            continue
        if lmlib.FLACH:
            g.rect(w, a, b, y0, y1, d + tief / 2, mat, **ST)
            continue
        block(g, w, a, b, y0, y0 + .14, d - tief / 2, d + tief / 2, mat)
        if lmlib.GROB:                                                               # Docken als durchbrochene Fläche
            g.rect(w, a, b, y0 + .14, y1 - .14, d, 'OGelaender', **N0)
            continue
        m = max(1, int(round((b - a) / wechsel)))
        for j in range(1, m):
            s = a + (b - a) * j / m
            block(g, w, s - .14, s + .14, y0 + .14, y1 - .14, d - tief / 2 + .02, d + tief / 2 - .02, mat)
        vor, g.grp = g.grp, 'nah'
        for j in range(m):
            p, q = a + (b - a) * j / m + (.14 if j else 0), a + (b - a) * (j + 1) / m - (.14 if j < m - 1 else 0)
            n = max(1, int(round((q - p) / schritt)))
            h = y1 - y0 - .28
            for i2 in range(n):
                c = w.xz(p + (q - p) * (i2 + .5) / n, d)
                g.lathe(docke, c, [(.070, y0 + .14), (.070, y0 + .14 + h * .08), (.045, y0 + .14 + h * .14), (.098, y0 + .14 + h * .36), (.085, y0 + .14 + h * .50), (.042, y0 + .14 + h * .80), (.065, y0 + .14 + h * .90), (.065, y1 - .14)], 8, **ST)
        g.grp = vor
    kasten(g, w, s0, s1, y1 - .14, y1, d - tief / 2 - .05, d + tief / 2 + .05, mat, 'flrtb', **EIS)                    # Deckplatte
    v = rueck(w, s0, s1, d - tief / 2 - .05)
    g.rect(v, 0, v.L, y1 - .14, y1, 0, mat, **EIS)


def obelisk(g, w, s, y, d=0.0, h=1.75, mat='OSimsDunkel'):
    """stumpfer Obelisk auf der Dachbalustrade"""
    Q = lambda r: [w.xz(s - r, d + r), w.xz(s + r, d + r), w.xz(s + r, d - r), w.xz(s - r, d - r)]
    if lmlib.GROB:
        a, b = Q(.21), Q(.11)
        for i in range(4):
            k = (i + 1) % 4
            g.poly(mat, [(a[i][0], y, a[i][1]), (a[k][0], y, a[k][1]), (b[k][0], y + h, b[k][1]), (b[i][0], y + h, b[i][1])], **ST)
        return
    g.sweep(mat, Q(1.0), [(r - 1.0, v) for r, v in ((.30, y), (.30, y + .13), (.215, y + .20), (.115, y + h - .06), (.02, y + h))], closed=True, smooth=False, **ST)


def kolrampe(g, w, s0, s1, d0, y0, d1, y1):
    """Physik für flache Stufen: schräge Fläche statt einzelner Tritte"""
    a, b, c, e = f3(w, s0, d0, y0), f3(w, s1, d0, y0), f3(w, s1, d1, y1), f3(w, s0, d1, y1)
    g.col += [a, b, c, a, c, e]


def stufen(g, P, U, n=3, tritt=.34, hoch=.14, vor=.10, mat='AGranit', tief=.9):
    """Freitreppe entlang des Grundrisses P (Weltpunkte, Außenseite links), n Stufen von der Höhe U nach unten; Ecken laufen um"""
    pr = [(vor + tritt * n, U - hoch * (n - 1) - tief)]
    for i in range(n - 1, -1, -1):
        pr += [(vor + tritt * (i + 1), U - hoch * i), (vor + tritt * i, U - hoch * i)]
    pr = pr[:-1] + [(0, U)]
    g.sweep(mat, P, pr, caps=True, smooth=False, **ST)
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        kolrampe(g, w, 0, w.L, vor + tritt * (n + .6), U - hoch * n, vor + tritt, U)
        kolrampe(g, w, 0, w.L, vor + tritt, U, 0, U)


# ---------------------------------------------------------------- Dachaufbauten
def _f(w):
    return lambda s, d, y: f3(w, s, d, y), (-w.t[0][0], 0, -w.t[0][1]), (w.t[0][0], 0, w.t[0][1]), (w.n[0][0], 0, w.n[0][1])


def gaube(g, w, c, D, y0=27.22, h=.56, y1=28.44, art='seg', mat='OSchiefer', dach='ABlei', front='OSims', ziegel=None, br=.74):
    """kleine Dachgaube aus Stein: seg = profilierter Segmentbogen mit Blechdach, giebel = Satteldach mit Ziegeln"""
    f, nl, nr, nv = _f(w)
    d = D.tiefe(y0) + .03
    k = dict(age=.4, ash=0)
    u, o = y0 + .16, y1 - .02
    stich = .24 if art == 'seg' else .42
    X = np.linspace(-h, h, 2 + (3 if lmlib.GROB else 9))
    Y = y1 + (stich * (1 - (X / h) ** 2) if art == 'seg' else stich * (1 - np.abs(X) / h))
    if lmlib.GROB:
        g.rect(w, c - h, c + h, y0, y1, d, front, **k)
        g.between(w, c + X, np.full(len(X), y1 - .001), Y, d, front, **k)
        g.scheibe_raum(w, c - br / 2, c + br / 2, u, o, d + .03, 3)
    else:
        op = lmlib.Op(c, br, u, o - .16, 'seg', rise=.14, n=8)
        g.panel(w, c - h, c + h, y0, y1, [op], d=d, mat=front, **k)
        g.between(w, c + X, np.full(len(X), y1 - .001), Y, d, front, **k)
        g.sweep(front, op.contour(), [(.09, d), (.09, d + .035), (.02, d + .035), (0, d + .01), (0, d - .12)], w=w, plane='v', **k)
        z = d - .11
        g.scheibe_raum(w, c - br / 2, c + br / 2, u, o, z, 3)
        XB = np.linspace(-br / 2, br / 2, 9)
        YB = op.hi(c + XB)
        g.between(w, c + XB, YB - .07, YB + .01, z + .04, 'AHolz', **N0)
        for p, q, a, b in ((-.05, .05, u, o - .01), (-br / 2, br / 2, (u + o) / 2 - .015, (u + o) / 2 + .015), (-br / 2, br / 2, u, u + .08), (-br / 2, -br / 2 + .06, u, o - .12), (br / 2 - .06, br / 2, u, o - .12)):
            kasten(g, w, c + p, c + q, a, b, z, z + .045, 'AHolz', 'flrtb')
        kasten(g, w, c - h - .05, c + h + .05, y0 - .02, y0 + .07, d, d + .10, front, 'flrtb', **k)
    for q, n in ((-1, nl), (1, nr)):
        g.poly(mat, [f(c + q * h, d, y0), f(c + q * h, d, y1), f(c + q * h, D.tiefe(y1), y1)], n=n, **N0)
    if art == 'seg':
        P = [(c + x * 1.16, y + .02 - (.02 if abs(x) > h * .98 else 0)) for x, y in zip(X, Y)]
        if not lmlib.GROB:
            g.sweep(front, P, [(.10, d - .05), (.10, d + .17), (.06, d + .19), (.03, d + .15), (-.03, d + .10), (-.06, d + .04), (-.06, d)], w=w, plane='v', caps=True, **k)
        g.sweep(dach, P, [(.115, D.tiefe(y1 + stich + .1) - .1), (.115, d + .20), (.09, d + .20)], w=w, plane='v', **N0)
        return
    z = ziegel or 'OZiegel'
    for q in (-1, 1):
        e = h + .14
        ye = y1 - .10
        P = [f(c + q * e, d + .16, ye), f(c, d + .16, y1 + stich + .05), f(c, D.tiefe(y1 + stich) - .1, y1 + stich + .05), f(c + q * e, D.tiefe(ye) - .1, ye)]
        g.dach(z, P, **k)
        if not lmlib.GROB:
            g.sweep('OSims', [(c + q * e, ye), (c, y1 + stich + .05)] if q < 0 else [(c, y1 + stich + .05), (c + q * e, ye)], [(-.01, d), (-.01, d + .15), (-.09, d + .15), (-.09, d)], w=w, plane='v', caps=True, **ST)


def zwerchhaus(g, w, c, D, putz, d0=DZ, ziegel='OZiegel', voluten=True, unten=None):
    """gemauertes Dachhaus über der Wandflucht: Steinfenster mit Satteldach, seitlich frei stehende Voluten"""
    f, nl, nr, nv = _f(w)
    d, h = d0 + .015, .76
    y0, ys, yf = 27.28, 29.38, 29.92                                                 # Sohlbank, Schulter, First
    fuss = TRAUFE - .05 if unten is None else unten
    k = dict(age=.4, ash=0)
    # Putzfeld vor der Dachfläche; außerhalb der Traufenlücke steht es auf dem Dachrand
    L_ = [(-2.42, 27.08), (-2.42, 27.55), (-2.12, 27.86), (-1.86, 28.22), (-1.62, 28.50), (-1.30, 28.58), (-1.04, 28.52), (-1.22, 28.40), (-1.36, 28.14), (-1.32, 27.90), (-1.14, 27.76), (-.94, 27.78), (-.80, 27.92), (-.74, 28.05)]
    if not voluten:
        L_ = [(-1.0, 27.08), (-1.0, 27.5), (-.74, 27.6)]
    Z = [(-1.42, 27.08), (-1.42, 28.14)] + L_[8:] if voluten else L_
    Z = [(-1.0, fuss), (-1.0, 27.08)] + (Z if voluten else Z[1:])
    g.poly(putz, [f(c + a, d, b) for a, b in Z] + [f(c - a, d, b) for a, b in Z[::-1]], n=nv, **ST)
    if voluten and not lmlib.FLACH:
        for q in (-1, 1):
            V = L_[:9] + [(-1.42, 28.14), (-1.42, 27.08)]
            g.poly(HELL, [f(c - q * a, d + .02, b) for a, b in V], n=nv, **ST)
            K = [(c - q * a, b) for a, b in [(-2.66, 27.30)] + L_[1:7]]
            if lmlib.GROB:
                for (a, u), (b, o) in zip(K[:-1], K[1:]):
                    g.poly(SIMS, [f(a, d + .12, u), f(b, d + .12, o), f(b, D.tiefe(o) if D.tiefe(o) < d else d - .3, o), f(a, d - .3, u)], n=(0, 1, 0), **ST)
                continue
            K = K if q > 0 else K[::-1]
            g.sweep(SIMS, K, [(.14, d - .42), (.14, d + .16), (.10, d + .18), (.05, d + .14), (0, d + .09), (-.05, d + .05), (-.05, d - .42)], w=w, plane='v', caps=True, **ST)
            R = [(c - q * a, b) for a, b in L_[6:]]
            g.sweep(SIMS, R if q > 0 else R[::-1], [(.0, d - .42), (.0, d + .03), (-.05, d + .03), (-.05, d)], w=w, plane='v', caps=True, **ST)
            s = c - q * 2.42
            g.poly(HELL, [f(s, d + .02, 27.0), f(s, d + .02, 27.55), f(s, d - .42, 27.55), f(s, d - .42, 27.0)], n=nl if q > 0 else nr, **ST)
            # Rückseite der Volute
            g.poly(HELL, [f(c - q * a, d - .42, b) for a, b in V], n=(-w.n[0][0], 0, -w.n[0][1]), **ST)
    # Steinkörper mit Stichbogenfenster
    v = d + .06
    if lmlib.GROB:
        g.rect(w, c - h, c + h, y0, ys, v, SIMS, **k)
        g.scheibe_raum(w, c - .44, c + .44, 27.66, 28.95, v + .02, 3)
    else:
        op = lmlib.Op(c, .90, 27.66, 28.86, 'seg', rise=.14, n=8)
        g.panel(w, c - h, c + h, y0, ys, [op], d=v, mat=SIMS, **k)
        wangen(g, w, c - h, c + h, y0, ys, d - .1, v, SIMS, 'lrb', **k)
        g.sweep(SIMS, op.contour(), [(.12, v), (.12, v + .04), (.03, v + .04), (0, v + .01), (0, v - .15)], w=w, plane='v', **k)
        z = v - .14
        g.scheibe_raum(w, c - .45, c + .45, 27.66, 29.0, z, 3)
        XB = np.linspace(-.45, .45, 9)
        YB = op.hi(c + XB)
        g.between(w, c + XB, YB - .07, YB + .01, z + .045, 'AHolz', **N0)
        for a, b, u, o in ((-.055, .055, 27.66, 28.98), (-.45, .45, 28.24, 28.27), (-.45, .45, 27.66, 27.76), (-.45, -.38, 27.66, 28.9), (.38, .45, 27.66, 28.9)):
            kasten(g, w, c + a, c + b, u, o, z, z + .05, 'AHolz', 'flrtb')
        kasten(g, w, c - .62, c + .62, 27.52, 27.60, v, v + .10, SIMS, 'flrtb', **k)
    g.poly(SIMS, [f(c - h, v, ys), f(c + h, v, ys), f(c, v, yf)], n=nv, **k)
    for q, n in ((-1, nl), (1, nr)):
        s = c + q * h
        g.poly('OSchiefer', [f(s, v, 27.3), f(s, v, ys), f(s, D.tiefe(ys), ys), f(s, D.tiefe(27.3), 27.3)], n=n, **N0)
        e, ye, o = .94, ys - .10, yf + .10
        g.dach(ziegel, [f(c + q * e, v + .24, ye), f(c, v + .24, o), f(c, D.tiefe(o) - .1, o), f(c + q * e, D.tiefe(ye) - .1, ye)], **k)
        if not lmlib.GROB:
            g.poly('ODachkasten', [f(c + q * e, v + .24, ye - .02), f(c + q * h, v + .24, ye + .05), f(c + q * h, D.tiefe(ye), ye + .05), f(c + q * e, D.tiefe(ye), ye - .02)], n=(0, -1, 0), **N0)
    if not lmlib.GROB:
        g.sweep(SIMS, [(c - .94, ys - .11), (c, yf + .09), (c + .94, ys - .11)], [(-.005, v), (-.005, v + .23), (-.05, v + .24), (-.10, v + .18), (-.15, v + .08), (-.21, v + .05), (-.21, v)], w=w, plane='v', caps=True, smooth=False, **ST)


def luefter(g, w, s, D, br=.9):
    if lmlib.GROB:
        return
    block(g, w, s - br * .8, s + br * .8, D.f - .20, D.f + .24, D.df - .20, D.df + .20, 'GMetallDunkel')
    block(g, w, s - br, s + br, D.f + .24, D.f + .33, D.df - .34, D.df + .34, 'GMetallDunkel')


def rinne(g, w, s0, s1, d, y, PL=(), wand=None):
    """steinernes Gesims unter der Traufe (d = Vorderkante der Dachhaut), verkröpft über den Wandvorlagen, davor die Rinne"""
    v = d - .45 if wand is None else wand
    Q = verkroepft(w, s0, s1, [(max(a, s0), min(b, s1)) for a, b in PL if min(b, s1) - max(a, s0) > .1], v, .07)
    g.sweep(SIMS, Q, [(0, y - .50), (.03, y - .48), (.05, y - .38), (.14, y - .32), (.17, y - .22), (.32, y - .14), (.35, y - .02), (0, y + .01)], w=w, caps=True, smooth=False, **EIS)
    if not lmlib.GROB:
        g.sweep('GMetallDunkel', [(s0, d), (s1, d)], [(-.06, y - .03), (.02, y - .09), (.10, y - .07), (.13, y + .02), (.10, y + .02), (.05, y - .04), (0, y)], w=w, caps=True, **N0)
        s0, s1 = s0 + .6, s1 - .6                                                    # Schneefang, an Graten etwas eingerückt
        if s1 - s0 < 1:
            return
        vor, g.grp = g.grp, 'nah'
        for h in (.12, .27):
            g.tube('AEisen', [f3(w, s0, d - .42, y + .38 + h), f3(w, s1, d - .42, y + .38 + h)], .012, 4, **N0)
        for i in range(max(2, int((s1 - s0) / .8)) + 1):
            s = s0 + .05 + (s1 - s0 - .1) * i / max(2, int((s1 - s0) / .8))
            g.tube('AEisen', [f3(w, s, d - .42, y + .36), f3(w, s, d - .42, y + .68)], .010, 4, **N0)
        g.grp = vor


# ---------------------------------------------------------------- Erker
def erker(g, w, c, hb, vor, G, y0, y1, br, abschluss='balkon', saat=0, stirn=1.05, seite=.28, reliefs=False, konsolen=True):
    """dreiseitiger Steinerker: hb = halbe Breite an der Wand, stirn = halbe Breite der Vorderseite, seite = Tiefe bis zur Schräge,
    G = Fensterreihen, abschluss: balkon (Balustrade) oder haube (geschweiftes Blechdach)"""
    P = [(c - hb, 0), (c - hb, seite), (c - stirn, vor), (c + stirn, vor), (c + hb, seite), (c + hb, 0)]
    H = [(c - br / 2, c + br / 2, u, o) for u, o in G]
    felder(g, w, c - stirn, c + stirn, y0, y1, [] if lmlib.FLACH else H, vor, STEIN)
    for h in H:
        if lmlib.FLACH:
            g.scheibe_raum(w, *h, vor + .03, 3)
            continue
        if not lmlib.GROB:
            leibung(g, w, *h, vor - .20, vor, SIMS, 'lrtb', **ST)
        sprossen(g, w, *h, vor + .02 if lmlib.GROB else vor - .19, 2, 2, 3, 3)
        if not lmlib.GROB:
            e = .12
            for a, b, u, o, k in ((h[0] - e, h[0], h[2], h[3] + e, 'flr'), (h[1], h[1] + e, h[2], h[3] + e, 'flr'), (h[0], h[1], h[3], h[3] + e, 'ftb'), (h[0] - e - .05, h[1] + e + .05, h[2] - .10, h[2], 'flrtb')):
                kasten(g, w, a, b, u, o, vor, vor + .045, SIMS, k, **ST)
            kasten(g, w, h[0], h[1], h[2] - .46, h[2] - .18, vor, vor + .025, SIMS, 'flrtb', **ST)
    for a, b in zip(P[:2] + P[3:5], P[1:3] + P[4:]):
        v = Wand([w.xz(*a), w.xz(*b)])
        g.rect(v, 0, v.L, y0, y1, 0, STEIN, **ST)
    for (u, o), (u2, o2) in zip(G[:-1], G[1:]):                                      # Gurte zwischen den Geschossen
        y = u2 - .98
        g.sweep(SIMS, P, [(0, y - .06), (.04, y - .04), (.07, y + .06), (.17, y + .12), (.22, y + .22), (.24, y + .32), (0, y + .42)], w=w, smooth=False, **EIS)
    # auskragender Fuß auf dem Hauptgurt
    t = G1 + .05
    g.sweep(SIMS, P, [(-.42, t - .52), (-.34, t - .46), (-.30, t - .30), (-.12, t - .20), (-.06, t - .02), (.12, t + .06), (.17, t + .22), (.17, t + .34), (.05, t + .42), (.03, y0 + .10), (0, y0 + .14)], w=w, smooth=False, **EIS)
    g.poly(SIMS, [f3(w, c + (a - c) * .74, max(0, b - .42), t - .52) for a, b in P[::-1]], n=(0, -1, 0), **ST)
    if konsolen and not lmlib.GROB:                                                  # Reliefstreifen neben dem Fenster darunter
        for q in (-1, 1):
            a, b = sorted((c + q * 1.02, c + q * 1.42))
            kasten(g, w, a, b, 6.50, t - .50, 0, .10, SIMS, 'flrtb', **ST)
            rankenfeld(g, w, a + .05, b - .05, 6.62, t - .62, .10, saat + (q > 0), rand=False)
    if abschluss == 'balkon':
        g.sweep(SIMS, P, [(0, y1 - .34), (.05, y1 - .32), (.09, y1 - .20), (.20, y1 - .12), (.26, y1 + .02), (.26, y1 + .10), (-.3, y1 + .12)], w=w, smooth=False, **EIS)
        g.poly('GPlatten', [f3(w, a, b, y1 + .11) for a, b in P], n=(0, 1, 0), **ST)
        o = y1 + 1.02
        for a, b in zip(P[:-1], P[1:]):
            v = Wand([w.xz(*a), w.xz(*b)])
            m = .16 if v.L < 2 else 0
            balustrade(g, v, 0, v.L, [(0, .14), (v.L - .14, v.L)] if v.L > .5 else [(0, v.L)], y1 + .11, o, -.14, tief=.24, wechsel=9, schritt=.26)
    elif abschluss == 'haube':
        g.sweep(SIMS, P, [(0, y1 - .24), (.06, y1 - .22), (.16, y1 - .08), (.22, y1 + .02), (.22, y1 + .08), (0, y1 + .10)], w=w, smooth=False, **EIS)
        E = [(.24, y1 + .08), (.20, y1 + .20), (.02, y1 + .46), (-.22, y1 + .66), (-.42, y1 + .92)]
        if lmlib.GROB:
            E = [E[0], E[2], E[-1]]
        R = lambda e: [(c + (a - c) * (1 + e / hb), b * (1 + e / vor)) for a, b in P]
        for (e0, u), (e1, o) in zip(E[:-1], E[1:]):
            A, B = R(e0), R(e1)
            for i in range(5):
                if min(abs(A[i][0] - A[i + 1][0]) + abs(A[i][1] - A[i + 1][1]), 1) < .02:
                    continue
                g.dach('OSchiefer', [f3(w, *A[i], u), f3(w, *A[i + 1], u), f3(w, *B[i + 1], o), f3(w, *B[i], o)], **N0)
        g.poly('OSchiefer', [f3(w, a, b, E[-1][1]) for a, b in R(E[-1][0])], n=(0, 1, 0), **N0)


def erkerloch(c, hb, y0, y1):
    return (c - hb + .02, c + hb - .02, y0, y1)


# ---------------------------------------------------------------- Läden und Tore im Steinsockel
def laden(g, w, a, b, U, o, art='mode', saat=0, tuer=None, text=None, tief=.42, tafel=None, d=0.0, roh=None):
    """Schaufenster zwischen Steinpfeilern, Raum dahinter; tafel = Unterkante des dunklen Schriftfelds, tuer = Mitte der Tür"""
    q = (a, b, (U - .02) if tuer is not None else U + .42, o)
    if lmlib.FLACH:
        g.rect(w, a - .05, b + .05, U, o, d + .02, 'ADunkel', **N0)
        g.scheibe_raum(w, a, b, U + .4, tafel or o, d + .04, 4)
        return q
    z = d - tief
    if lmlib.GROB:
        g.scheibe_raum(w, a, b, q[2], tafel or o, d - .02, 4)
        if tafel:
            g.rect(w, a, b, tafel, o, d - .02, 'GRahmenS', **N0)
        return q
    leibung(g, w, *q, z, d, STEIN, 'lrtb', **ST)
    y1 = tafel or o
    if tuer is None:
        n = max(1, int(round((b - a) / 1.45)))
        S = list(np.linspace(a, b, n + 1))
        glasfeld(g, w, S, [q[2], y1], z, (), 4, offen=(0,), mat='GRahmenS')
        kasten(g, w, a - .06, b + .06, U + .36, U + .42, d - .3, d + .06, 'AGranit', 'flrtb', **ST)
    else:
        S = sorted({a, max(a, tuer - .95), min(b, tuer + .95), b})
        Y = [U, U + 2.75, y1] if y1 > U + 3.0 else [U, y1]
        glasfeld(g, w, S, Y, z, (), 4, offen=(0, 1), mat='GRahmenS')
        for x in (-.05, .05):
            kasten(g, w, tuer + x - .022, tuer + x + .022, U, Y[1], z - .03, z + .06, 'GRahmenS', 'flr')
            g.tube('GChrom', [f3(w, tuer + x * 3, z + .12, U + .85), f3(w, tuer + x * 3, z + .12, U + 1.75)], .015, 6, **N0)
        kasten(g, w, a, b, U - .03, U + .02, z - .1, d + .04, 'AGranit', 'ft', **ST)
    if tafel:
        kasten(g, w, a, b, tafel, o, z - .02, z + .10, 'GRahmenS', 'fb')
        if text:
            schrift(g, w, (a + b) / 2, tafel + (o - tafel) * .24, (o - tafel) * .50, text, z + .13, 'GSchriftWeiss', dick=.18)
    elif text:
        k = sum(ABC[x][0] + .24 for x in text) - .24
        e = min(.30, (b - a) * .7 / k)
        schrift(g, w, (a + b) / 2, o - .55, e, text, z + .10, 'GSchriftWeiss', dick=.20)
    ladenraum(g, w, a + .02, b - .02, art, saat, U=U, vorn=z - .06, tiefe=3.8, oben=min(o, 4.95))
    lampe(w, (a + b) / 2, z - 1.6, min(o, 4.9) - .8, 170)
    return q


def bogentor(g, w, c, r, U, k, D=0.0, tief=.55, breit=.30, durchgang=False, licht=True, mat='AHolzRot'):
    """Rundbogentor: Holztür mit Sprossen und Bogenlicht, liefert Bogenangabe für bogenwand"""
    if lmlib.FLACH:
        g.rect(w, c - r, c + r, U, k + r * .75, D + .03, 'ADunkel', **N0)
        return
    bogenrand(g, w, c, r, k, D - tief, D, breit, .05, SIMS)
    leibung(g, w, c - r, c + r, U - .2, k, D - tief, D, SIMS, 'lr', **ST)
    z = D - tief
    liegend(g, w, c - r, c + r, z - .1, D, U, 'AGranit')
    if lmlib.GROB:
        g.rect(w, c - r, c + r, U, k, z, mat, **N0)
        g.scheibe_raum(w, c - r, c + r, k, k + r, z, 2)
        return
    g.scheibe_raum(w, c - r, c + r, k + .06, k + r + .02, z - .02, 2)
    kasten(g, w, c - r, c + r, k - .06, k + .08, z - .02, z + .06, mat, 'ftb')
    for i in range(1, 6):
        t = math.pi * i / 6
        g.tube(mat, [f3(w, c, z + .02, k + .05), f3(w, c + r * math.cos(t), z + .02, k + r * math.sin(t))], .022, 4, **N0)
    for q in (-1, 1):                                                                # zwei Flügel, oben Glas, unten Füllungen
        a, b = sorted((c, c + q * r))
        for p, e, u, o in ((a, a + .12, U, k - .06), (b - .12, b, U, k - .06), (a, b, U, U + .22), (a, b, k - .20, k - .06), (a, b, U + 1.02, U + 1.18)):
            kasten(g, w, p, e, u, o, z - .02, z + .05, mat, 'flrtb')
        g.scheibe_raum(w, a + .12, b - .12, U + 1.18, k - .20, z, 2)
        kasten(g, w, a + .12, b - .12, U + .22, U + 1.02, z - .02, z + .015, mat, 'f')
        kasten(g, w, a + .22, b - .22, U + .32, U + .92, z, z + .035, mat, 'flrtb')
        for y in (U + 1.75, U + 2.3):
            if y < k - .3:
                kasten(g, w, a + .12, b - .12, y - .018, y + .018, z, z + .03, mat, 'ftb')
    g.tube('AMessing', [f3(w, c + .10, z + .09, U + 1.0), f3(w, c + .10, z + .09, U + 1.4)], .014, 6, **N0)
    if licht:
        for q in (-1, 1):
            wandlaterne(g, w, c + q * (r + breit + .30), k - .30, D)


def wandlaterne(g, w, s, y, d):
    if lmlib.GROB:
        return
    g.tube('AEisen', [f3(w, s, d, y + .55), f3(w, s, d + .26, y + .62), f3(w, s, d + .34, y + .52)], .014, 5, **N0)
    laterne(g, w.xz(s, d + .34), y, .42, watt=45)


def laterne(g, c, y, h=.95, watt=110.0, kette=None):
    """sechseckige Laterne mit gelblichem Glas; kette = Höhe der Decke"""
    if lmlib.GROB:
        return
    r = h * .30
    g.lathe('OLaternenglas', c, [(r * .62, y), (r, y + h * .72)], 8, **N0)
    g.lathe('AEisen', c, [(0, y - h * .10), (r * .35, y - h * .06), (r * .66, y), (r * .66, y + h * .03)], 8, **N0)
    g.lathe('AEisen', c, [(r * 1.06, y + h * .70), (r * 1.10, y + h * .76), (r * .92, y + h * .78), (r * .30, y + h * .95), (0, y + h)], 8, **N0)
    for i in range(8):
        t = math.pi * i / 4
        g.tube('AEisen', [(c[0] + r * q * math.cos(t), y + h * e, c[1] + r * q * math.sin(t)) for q, e in ((.64, 0), (1.03, .72), (1.16, .86))], h * .014, 4, **N0)
    if kette:
        for i in range(3):
            t = 2 * math.pi * i / 3
            g.tube('AEisen', [(c[0] + r * math.cos(t), y + h * .8, c[1] + r * math.sin(t)), (c[0] + r * .35 * math.cos(t), kette - .12, c[1] + r * .35 * math.sin(t))], .012, 4, **N0)
        g.lathe('AEisen', c, [(r * .5, kette - .12), (r * .6, kette - .05), (r * .3, kette)], 8, **N0)
    LAMPEN.append(((c[0], y - .25, c[1]), float(watt)))


def kreuzgewoelbe(g, w, s0, s1, d0, d1, k, h, mat='APutzHell', n=10):
    """Kreuzgratgewölbe über einem Feld; k = Kämpfer, h = Stichhöhe"""
    if lmlib.GROB:
        liegend(g, w, s0, s1, d0, d1, k + h * .8, mat, False)
        return
    a = np.linspace(-1, 1, n * 2 + 1)
    S, T = np.meshgrid(a, a, indexing='ij')
    Y = np.maximum(np.sqrt(np.maximum(0, 1 - S ** 2)), np.sqrt(np.maximum(0, 1 - T ** 2)))
    s, d = (s0 + s1) / 2 + S * (s1 - s0) / 2, (d0 + d1) / 2 + T * (d1 - d0) / 2
    V = np.zeros(S.shape + (3,))
    o, t, nn = np.array(w.xz(0, 0)), w.t[0], w.n[0]
    V[..., 0], V[..., 2], V[..., 1] = o[0] + t[0] * s + nn[0] * d, o[1] + t[1] * s + nn[1] * d, k + h * Y
    laengs = np.abs(S) < np.abs(T)                                                   # welche der beiden Tonnen hier trägt
    e = 1e-3
    fl = lambda q: np.sqrt(np.maximum(e, 1 - q ** 2))
    gs, gd = np.where(laengs, -S / fl(S), 0) * h / ((s1 - s0) / 2), np.where(laengs, 0, -T / fl(T)) * h / (abs(d1 - d0) / 2) * np.sign(d1 - d0)
    N = np.stack([gs * t[0] + gd * nn[0], -np.ones_like(S), gs * t[1] + gd * nn[1]], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    UV = np.stack([s, d], -1)
    if (d1 - d0) * 1 > 0:
        V, N, UV = V[::-1], N[::-1], UV[::-1]
    g.grid(mat, V, N, UV, **ST)


# ---------------------------------------------------------------- Bronzefiguren
def figur(g, w, s, d, y, gelenke, mat='OBronze', m=1.0, q=1, rock=None, dick=1.0):
    """Figur aus verjüngten Gliedern; gelenke: Name -> (längs, vor, hoch) in Metern bei 1,8 m Körpergröße, q spiegelt, rock = Saumhöhe eines Gewands"""
    P = lambda k: np.array(f3(w, s + q * gelenke[k][0] * m, d + gelenke[k][1] * m, y + gelenke[k][2] * m))
    mix = lambda a, b, t: P(a) * (1 - t) + P(b) * t
    n = 5 if lmlib.GROB else 12
    T = lambda pts, r: g.tube(mat, [tuple(p) for p in pts], [x * m * dick for x in r], n, **ST)
    T([mix('becken', 'brust', -.25), P('becken'), mix('becken', 'brust', .40), mix('becken', 'brust', .80), mix('brust', 'hals', .45), P('hals')], [.10, .175, .145, .185, .165, .075])
    T([P('hals'), mix('hals', 'kopf', .7)], [.066, .060])
    c = P('kopf')
    g.lathe(mat, (c[0], c[2]), [(0, c[1] - .13 * m), (.060 * m, c[1] - .11 * m), (.088 * m, c[1] - .03 * m), (.102 * m, c[1] + .05 * m), (.088 * m, c[1] + .12 * m), (0, c[1] + .16 * m)], n, **ST)
    v = np.array([w.n[0][0], 0, w.n[0][1]])
    for a in 'lr':
        T([mix('hals', 'schulter' + a, .25), P('schulter' + a), mix('schulter' + a, 'ellbogen' + a, .4), P('ellbogen' + a), mix('ellbogen' + a, 'hand' + a, .35), P('hand' + a)], [.070, .078, .062, .045, .048, .030])
        g.tube(mat, [tuple(P('hand' + a)), tuple(P('hand' + a) + (P('hand' + a) - P('ellbogen' + a)) * .28), tuple(P('hand' + a) + (P('hand' + a) - P('ellbogen' + a)) * .33)], [.036 * m, .026 * m, .004], 6, **ST)
        if rock is None:
            T([mix('becken', 'knie' + a, .04), mix('becken', 'knie' + a, .45), P('knie' + a), mix('knie' + a, 'fuss' + a, .32), P('fuss' + a)], [.105, .100, .066, .068, .042])
        f = P('fuss' + a)
        T([f - v * .06 * m, f, f + (v * .19 + np.array([0, -.03, 0])) * m, f + (v * .22 + np.array([0, -.03, 0])) * m], [.01, .050, .036, .004])
    if rock is not None:                                                             # Gewand: Schläuche vom Gürtel zum Saum ergeben die Falten
        b = P('becken')
        for i in range(5 if lmlib.GROB else 11):
            t = math.pi * 2 * i / (5 if lmlib.GROB else 11)
            k = .5 + .5 * math.cos(t)
            o = np.array([w.t[0][0], 0, w.t[0][1]]) * math.cos(t) * .17 * m + v * math.sin(t) * .14 * m
            kn = P('kniel') * (1 - k) + P('knier') * k
            fu = P('fussl') * (1 - k) + P('fussr') * k
            fu[1] = y + rock * m
            if q < 0:
                kn, fu = P('knier') * (1 - k) + P('kniel') * k, P('fussr') * (1 - k) + P('fussl') * k
                fu[1] = y + rock * m
            g.tube(mat, [tuple(b + o * .7 + np.array([0, .10, 0]) * m), tuple(b * .5 + kn * .5 + o * .95), tuple(kn + o * .85), tuple(fu + o * 1.15)], [.075 * m, .100 * m, .098 * m, .070 * m], 6, **ST)


STEHT = dict(becken=(0, 0, .98), brust=(.02, .02, 1.34), hals=(.02, .02, 1.55), kopf=(.05, .06, 1.70), schulterl=(-.21, 0, 1.46), schulterr=(.22, .03, 1.48), ellbogenl=(-.33, -.02, 1.18), handl=(-.22, .14, .98),
             ellbogenr=(.42, .10, 1.34), handr=(.62, .22, 1.44), kniel=(-.13, .06, .52), knier=(.12, .16, .53), fussl=(-.15, -.02, .07), fussr=(.15, .10, .07))
SITZT = dict(becken=(0, 0, .60), brust=(-.02, .06, .98), hals=(-.01, .06, 1.18), kopf=(-.05, .11, 1.33), schulterl=(-.20, .06, 1.10), schulterr=(.18, .04, 1.09), ellbogenl=(-.30, .20, .86), handl=(-.05, .34, .88),
             ellbogenr=(.36, .14, .92), handr=(.40, .34, 1.10), kniel=(-.15, .42, .62), knier=(.16, .44, .52), fussl=(-.12, .40, .07), fussr=(.24, .36, .07))


def paar(g, w, c, d, y, q=1):
    """Bronzegruppe auf dem Portalgebälk, frei gestaltet nach Umriss und Größe der Fotos: q = -1 Mann mit Kelch und sitzende Frau mit Laute,
    q = 1 stehende Frau mit Trauben und Winzer mit Kiepe"""
    if lmlib.FLACH:
        for a, b, h in ((-.42, -.08, 1.0), (.40, .02, .82 if q < 0 else .96)):         # aus der Ferne zählt nur der Umriss
            x, _, z = f3(w, c + a, d + b, 0)
            g.lathe('OBronze', (x, z), [(.40, y), (.24, y + 1.15 * h), (.36, y + 2.05 * h), (.15, y + 2.35 * h), (.13, y + 2.65 * h), (0, y + 2.75 * h)], 5, **ST)
        return
    m = 1.52
    kasten(g, w, c - .95, c + .95, y - .02, y + .13, d - .50, d + .62, 'OBronze', 'flrt', **ST)
    y += .10
    if q < 0:
        figur(g, w, c - .42, d - .10, y, STEHT, m=m, q=1, dick=1.08)
        figur(g, w, c + .38, d + .06, y, SITZT, m=m * .98, q=1, rock=.10)
        block(g, w, c + .05, c + .72, y, y + .62, d - .36, d + .20, 'OBronze')
    else:
        F = dict(STEHT, ellbogenr=(.36, .06, 1.22), handr=(.20, .20, 1.30), ellbogenl=(-.36, .10, 1.30), handl=(-.50, .24, 1.50), kopf=(-.06, .05, 1.70))
        figur(g, w, c + .40, d - .08, y, F, m=m, q=1, rock=.10)
        B = dict(STEHT, brust=(.02, .06, 1.24), hals=(.03, .12, 1.43), kopf=(.06, .17, 1.56), schulterl=(-.21, .08, 1.34), schulterr=(.22, .08, 1.35), handl=(-.16, .26, .98), ellbogenr=(.36, .20, 1.16), handr=(.30, .36, 1.34))
        figur(g, w, c - .42, d + .04, y, B, m=m * .94, q=1, dick=1.06)
    if lmlib.GROB:
        return
    P = lambda a, b, h: np.array(f3(w, c + a, d + b, y + h))
    if q < 0:
        h = P(-.42 + .72 * m, -.10 + .26 * m, 1.50 * m)                              # Kelch in der erhobenen Hand
        g.lathe('OBronze', (h[0], h[2]), [(.02, h[1] - .10), (.07, h[1] - .08), (.025, h[1] - .02), (.03, h[1] + .06), (.11, h[1] + .14), (.13, h[1] + .28), (0, h[1] + .30)], 10, **ST)
        a, b = P(.16, .62, 1.22), P(.86, .50, 1.62)                                   # Laute: Korpus und Hals
        g.tube('OBronze', [tuple(a + (b - a) * t) for t in (-.18, -.05, .12, .30, .42)], [.03, .16, .20, .12, .04], 10, **ST)
        g.tube('OBronze', [tuple(a + (b - a) * .40), tuple(b)], .028, 6, **ST)
    else:
        r = random.Random(4)
        for i in range(34):                                                          # Trauben in der erhobenen Hand und in der Kiepe
            o = P(-.36, .30, 2.22) + np.array([r.gauss(0, .07), -.30 * r.random(), r.gauss(0, .07)]) if i < 16 else P(-.44 + r.uniform(-.18, .18), -.34 + r.uniform(-.12, .12), 1.96 + r.uniform(0, .10))
            g.lathe('OBronze', (o[0], o[2]), [(0, o[1] - .055), (.055, o[1]), (0, o[1] + .055)], 6, **ST)
        k = P(-.42, -.36, 0)
        g.lathe('OBronze', (k[0], k[2]), [(.14, y + 1.0), (.17, y + 1.2), (.25, y + 1.94), (.26, y + 2.0), (.20, y + 1.98)], 10, **ST)


# ---------------------------------------------------------------- Höfe
def hoffront(g, w, s0, s1, A, treppen=(), zwerch=None, putz='OPutzOcker', D=None, unten=True, sockel=10.0, d=0.0, frei=0.0):
    """Hofseite einer Zeile: unten Stein, darüber Putz; A: Achse -> Zahl der Lichter, treppen: Achsen der Treppenhäuser mit durchgehenden Fensterbahnen,
    frei: darunter verdeckt (keine Fenster)"""
    ops, U = [], .5
    for c, n in A.items():
        for i, (u, o) in enumerate([(2.0, 4.3), (6.6, 8.7)] + REIHEN + [(24.65, 25.95)]):
            if o < frei or (i < 2 and not unten):
                continue
            br = (2.2 if n == 2 else 1.15) if i > 1 else (1.9 if n == 2 else 1.1)
            ops.append(fenster(g, w, c, br, u, o, d if i < 6 else d - .45, n if i > 1 else 1, rand=.14, oben=.14, unten=.14, bank=i > 1, sp=1, re=3 if i < 6 else 2))
    for c in treppen:
        if lmlib.FLACH:
            g.rect(w, c - 1.7, c + 1.7, max(frei, 1.0), 26.6, d + .02, 'APutzHell', **ST)
        for u in (6.2, 9.6, 12.95, 16.3, 19.65, 23.0):
            if u + 2.9 < frei:
                continue
            q = (c - 1.45, c + 1.45, u, u + 2.95)
            if lmlib.FLACH:
                g.scheibe_raum(w, *q, d + .05, 2)
                continue
            if not lmlib.GROB:
                leibung(g, w, *q, d - .18, d, 'APutzHell', 'lrtb', **ST)
            fluegel(g, w, *q, d + .02 if lmlib.GROB else d - .17, 4, (.33, .66), 2)
            ops.append(q)
    W = [] if lmlib.FLACH else ops
    felder(g, w, s0, s1, -.6, sockel, W, d, 'OSandsteinGrau')
    felder(g, w, s0, s1, sockel, KRANZ_U, W, d, putz)
    P = [s0] + [q for c in sorted(treppen) for q in (c - 1.75, c + 1.75)] + [s1]
    felder(g, w, s0, s1, KRANZ_U, TRAUFE, W, d - .45, putz)
    for c in treppen:                                                                # Treppenhäuser laufen bis unter ihren Giebel durch
        felder(g, w, c - 1.75, c + 1.75, KRANZ_U, TRAUFE + .3, W, d, putz)
        wangen(g, w, c - 1.75, c + 1.75, KRANZ_U, TRAUFE + .3, d - .45, d, putz, 'lr', **ST)
    for a, b in zip(P[::2], P[1::2]):
        g.sweep(SIMS, [(a, d), (b, d)], [(0, KRANZ_U + .1), (.06, KRANZ_U + .12), (.10, KRANZ_U + .26), (.24, KRANZ_U + .34), (.24, KRANZ_U + .44), (-.50, KRANZ_U + .50)], w=w, caps=True, **EIS)
        if D:
            rinne(g, w, a, b, d, TRAUFE)
    g.sweep(SIMS, [(s0, d), (s1, d)], [(0, sockel - .10), (.05, sockel - .08), (.12, sockel + .06), (.12, sockel + .14), (0, sockel + .18)], w=w, **EIS)
    for c in treppen:
        if D and zwerch:
            zwerchhaus(g, w, c, D, putz, d0=d - .04, ziegel=zwerch, voluten=False, unten=TRAUFE)


def kreuz(v, dv, w, dw):
    """Schnittpunkt zweier Wandfluchten in den Tiefen dv und dw"""
    p, q = np.array(v.xz(0, dv)), np.array(w.xz(0, dw))
    a, b = v.t[0], w.t[0]
    k = ((q - p)[0] * b[1] - (q - p)[1] * b[0]) / (a[0] * b[1] - a[1] * b[0])
    return p + a * k


def laengs(w, p):
    return float((np.asarray(p) - np.array(w.xz(0))) @ w.t[0])


def rahmen_ops(ops):
    return [] if lmlib.FLACH else [o for o in ops if o]
