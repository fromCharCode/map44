"""Neue Synagoge am Hasenberg (Wandel, Hoefer, Lorch und Hirsch, 2001): Maße, Lage und Mauerwerk für Synagoge, Gemeindehaus und Hof.

Alle drei Teile stehen auf demselben Schichtraster: 60 cm hohe Formsteine, 1,23 m lang im halben Verband. y = 0 ist der Hof (Spielhöhe
1,76). Aus Fotos gemessen: 35 Schichten über dem Hof bis zur Oberkante der Synagoge, 21 beim Gemeindehaus, 6 bei der Mauer zur
Straßenbahn, eine bei den Mauern zum Hasenberg. Jede Schicht der Synagoge ist gegen die nächste um rund 0,22 Grad gedreht: unten liegt
sie parallel zum Grundstück, oben blickt sie genau nach Osten. Der Grundriss beider Lagen steht im Stadtmodell. Gegengeprüft an den
Laserdaten des Landes (Raster 1 m, Stand 2024): Brüstung der Synagoge 22,7 bis 22,8, des Gemeindehauses 14,3, das Schichtmodell mit 0,60 m
passt besser als mit 0,59 m, Drehungen zwischen 0,21 und 0,24 Grad je Schicht sind darin nicht zu unterscheiden.
"""
import math
import random
import numpy as np
import lmlib
from modlib import *

HOF = 1.76                         # Spielhöhe des Hofs
H, HALB = .60, .615                # Schichthöhe, halbe Steinlänge
OBEN, UNTEN = 34, -7               # oberste und unterste Schicht der Synagoge
MITTE = (1166.78, -229.09)
GRAD0, DREH = 7.70, .2205          # Drehung der obersten Schicht gegen Osten, Zuwachs je Schicht nach unten
NS, NW_ = 42, 38                   # halbe Steine auf Süd-/Nordseite und West-/Ostseite
LX, LZ = NS * HALB, NW_ * HALB
HAUS = (1148.0, -158.61)           # Mitte des Gemeindehauses
HAUS_GRAD = 14.92
HX, HZ = 42 * HALB, 43 * HALB
GT = 1.75                          # Glasfront steht hinter der Rahmenfront zurück


class Lage:
    """Umrechnung zwischen Spielkoordinaten und den Koordinaten eines Teilmodells"""

    def __init__(self, x, z, grad=0.0):
        self.x, self.z, self.a = x, z, math.radians(grad)
        self.info = dict(x=x, y=HOF, z=z, yaw=-grad)

    def ort(self, x, z):
        dx, dz = x - self.x, z - self.z
        return (dx * math.cos(self.a) + dz * math.sin(self.a), -dx * math.sin(self.a) + dz * math.cos(self.a))

    def welt(self, x, z):
        return (self.x + x * math.cos(self.a) - z * math.sin(self.a), self.z + x * math.sin(self.a) + z * math.cos(self.a))


L_SYN = Lage(*MITTE, GRAD0)
L_HAUS = Lage(*HAUS, HAUS_GRAD)


def ecken(j):
    """Ecken der Schicht j in Koordinaten der Synagoge: Südwest, Südost, Nordost, Nordwest"""
    b = math.radians((OBEN - j) * DREH)
    c, s = math.cos(b), math.sin(b)
    return [(x * c - z * s, x * s + z * c) for x, z in ((-LX / 2, LZ / 2), (LX / 2, LZ / 2), (LX / 2, -LZ / 2), (-LX / 2, -LZ / 2))]


def ecken_welt(j):
    return [L_SYN.welt(*p) for p in ecken(j)]


def waende(j):
    sw, so, no, nw = ecken(j)
    return Wand([sw, so]), Wand([nw, sw]), Wand([no, nw]), Wand([so, no])


# ---------------------------------------------------------------- Mauerwerk
def _ton(rnd):
    """Alter eines Steins: Betonsteine streuen kaum, einzelne sind deutlich heller oder grauer"""
    q = rnd.random()
    if q < .045:
        return .02
    if q > .95:
        return .62
    return min(.62, max(.12, rnd.gauss(.34, .075)))


def stein(g, w, s0, s1, y0, y1, d, alter, mat='SBlock', randl=False, randr=False, fase=.007, fuge=.0035, tief=.010):
    """ein Formstein mit gebrochenen Kanten; an Gebäudeecken (rand) läuft er bis zur Kante durch"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, d, mat, age=alter, ash=0)
        return
    a, b = s0 + (0 if randl else fuge), s1 - (0 if randr else fuge)
    p, q = y0 + fuge * .6, y1 - fuge * .6
    ai, bi, pi, qi = a + (0 if randl else fase), b - (0 if randr else fase), p + fase, q - fase
    A = [(a, p), (b, p), (b, q), (a, q)]
    I = [(ai, pi), (bi, pi), (bi, qi), (ai, qi)]
    S, Y, D, N, F = [], [], [], [], []

    def quad(P, n):
        o = len(S)
        for s, y, t in P:
            S.append(s); Y.append(y); D.append(d + t); N.append(n)
        F.extend([(o, o + 1, o + 2), (o, o + 2, o + 3)])

    quad([(*x, 0.0) for x in I], (0, 0, 1.0))
    r = math.sqrt(.5)
    for i, n in enumerate(((0, -r, r), (r, 0, r), (0, r, r), (-r, 0, r))):
        k = (i + 1) % 4
        if (i == 1 and randr) or (i == 3 and randl):
            continue
        quad([(*A[i], -tief), (*A[k], -tief), (*I[k], 0.0), (*I[i], 0.0)], n)
    V, NN = w.map(np.array(S), np.array(Y), np.array(D), np.array(N, float))
    g.add(mat, V, NN, np.stack([S, Y], 1), F, age=alter, ash=0)


def schicht(g, w, j, n, voll, ops=(), saat=0, d=0.0, mat='SBlock', randl=True, randr=True, dunkel=None, laenge=None):
    """Eine Schicht im halben Verband. n: halbe Steine, voll: beginnt links mit ganzem Stein.
    ops: ausgesparte Bereiche (von, bis) in halben Steinen. dunkel(s, j): Zuschlag zum Alter (Feuchte, Spritzwasser)"""
    h = laenge / n if laenge else HALB
    y0, y1 = j * H, (j + 1) * H
    rnd = random.Random(saat * 7919 + (j + 50) * 104729)
    laeufe, x = [], 0
    for a, b in sorted(ops):
        if a > x:
            laeufe.append((x, a))
        x = max(x, b)
    if x < n:
        laeufe.append((x, n))
    for a, b in laeufe:
        if lmlib.FLACH:
            m = max(1, int((b - a) * h / 7))
            for i in range(m):
                p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
                g.rect(w, p * h, q * h, y0, y1, d, mat, age=.33 + (dunkel((p + q) / 2 * h, j) if dunkel else 0), ash=0)
            continue
        F = [a] + [i for i in range(int(math.floor(a)) + 1, int(math.ceil(b))) if (i % 2 == 0) == voll and a < i < b] + [b]
        if not lmlib.GROB:
            g.rect(w, a * h, b * h, y0, y1, d - .010, 'SFuge', age=.4, ash=0)
        for p, q in zip(F[:-1], F[1:]):
            t = _ton(rnd) + (dunkel((p + q) / 2 * h, j) if dunkel else 0)
            stein(g, w, p * h, q * h, y0, y1, d, min(1.0, t), mat, randl and p == 0, randr and q == n)


def leibung(g, w, s0, s1, y0, y1, d0, d1, mat='SBlock', faces='lrtb', **k):
    """Innenseiten einer Öffnung: wangen() zeichnet die Außenseiten eines Quaders, hier blicken die Flächen in die Öffnung"""
    for f, (a, b, u, v), q in (('l', (s0 - 1, s0, y0, y1), 'r'), ('r', (s1, s1 + 1, y0, y1), 'l'), ('t', (s0, s1, y1, y1 + 1), 'b'), ('b', (s0, s1, y0 - 1, y0), 't')):
        if f in faces:
            wangen(g, w, a, b, u, v, d0, d1, mat, q, **k)


def fenster_klein(g, w, a, j, raum=0, offen=0.0, h=HALB):
    """Kleines Fenster in der Größe eines Steins: dunkler Blendrahmen, oben angeschlagener Flügel. offen: Winkel in Grad"""
    s0, s1, y0, y1 = a * h, (a + 2) * h, j * H, (j + 1) * H
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, .012, 'SFensterrahmen', **N0)
        g.scheibe_raum(w, s0 + .07, s1 - .07, y0 + .06, y1 - .06, .018, raum)
        return
    leibung(g, w, s0, s1, y0, y1, -.14, 0, age=.5, ash=0)
    g.rect(w, s0, s1, y0, y1, -.14, 'MFuge', **N0)
    r, t0, t1 = .045, -.09, .018                        # Blendrahmen steht knapp vor der Wand
    for p, q, u, v, f in ((s0 + .004, s0 + r, y0 + .004, y1 - .004, 'flr'), (s1 - r, s1 - .004, y0 + .004, y1 - .004, 'flr'),
                          (s0 + r, s1 - r, y1 - r, y1 - .004, 'ftb'), (s0 + r, s1 - r, y0 + .004, y0 + r, 'ftb')):
        g.box(w, p, q, u, v, t0, t1, 'SFensterrahmen', faces=f, **N0)
    vor = {k: len(v) for k, v in g.ch.items()}
    a0, a1, b0, b1, e = s0 + r + .003, s1 - r - .003, y0 + r + .003, y1 - r - .003, .038
    for p, q, u, v, f in ((a0, a0 + e, b0, b1, 'flr'), (a1 - e, a1, b0, b1, 'flr'), (a0 + e, a1 - e, b1 - e, b1, 'ftb'), (a0 + e, a1 - e, b0, b0 + e, 'ftb')):
        g.box(w, p, q, u, v, -.05, .006, 'SFensterrahmen', faces=f, **N0)
    g.scheibe_raum(w, a0 + e, a1 - e, b0 + e, b1 - e, -.012, raum)
    if offen:
        # Flügel um die obere Kante nach außen drehen
        x, z = w.xz(s0, .006)
        ax = np.array([*w.t[0]])
        aus = np.array([*w.n[0]])
        c, s = math.cos(math.radians(offen)), math.sin(math.radians(offen))

        def dreh(V):
            u = V[:, 0] * ax[0] + V[:, 2] * ax[1]
            d = V[:, 0] * aus[0] + V[:, 2] * aus[1]
            y = V[:, 1]
            d, y = d * c - y * s, d * s + y * c
            return np.stack([ax[0] * u + aus[0] * d, y, ax[1] * u + aus[1] * d], 1)
        o = np.array([x, b1, z])
        for k, L in g.ch.items():
            for i in range(vor.get(k, 0), len(L)):
                V, N, U, C, F = L[i]
                L[i] = (dreh(V - o) + o, dreh(N), U, C, F)
        for s_ in (a0 + .02, a1 - .02):                  # Ausstellscheren
            p, q = np.array([*w.xz(s_, -.02)]), np.array([*w.xz(s_, .006 + (b1 - b0) * .62 * s)])
            g.tube('MStahl', [(p[0], b0 + .20, p[1]), (q[0], b1 - (b1 - b0) * .62 * c, q[1])], .006, 4, **N0)


def patch(g, mat, a, b, c, d, y, nu, nv, oben=True, rand=0.0, hoehen=None, **k):
    """Viereck a-b-c-d (Grundriss) als Netz; rand: erste und letzte Reihe so schmal, damit die Verdeckung an Mauern scharf bleibt"""
    def teil(n):
        if lmlib.GROB:
            n = max(1, n // 4)
        t = np.linspace(0, 1, n + 1)
        if rand and n >= 3 and not lmlib.GROB:
            t = np.concatenate([[0, rand], np.linspace(0, 1, n + 1)[1:-1], [1 - rand, 1]])
        return t
    U, W_ = np.meshgrid(teil(nu), teil(nv), indexing='ij')
    A, B, C, D = (np.array(p, float) for p in (a, b, c, d))
    P = (A * ((1 - U) * (1 - W_))[..., None] + B * (U * (1 - W_))[..., None] + C * (U * W_)[..., None] + D * ((1 - U) * W_)[..., None])
    Y = np.full(U.shape, float(y)) if hoehen is None else hoehen(P[..., 0], P[..., 1])
    N = np.zeros(U.shape + (3,))
    N[..., 1] = 1 if oben else -1
    g.grid(mat, np.stack([P[..., 0], Y, P[..., 1]], -1), N, P, **k)


# ---------------------------------------------------------------- Inschrift über dem Portal
# Jesaja 56,7. Buchstaben als Striche (x0, y0, x1, y1) in Einheiten der Buchstabenhöhe, eigene Zeichnung
_B = {
    'כ': (.62, [(0, 1, .55, 1), (.55, 1, .55, 0), (0, 0, .55, 0)]),
    'י': (.22, [(.11, 1, .11, .52)]),
    'ב': (.70, [(0, 1, .56, 1), (.56, 1, .56, 0), (0, 0, .70, 0)]),
    'ת': (.72, [(.06, 1, .64, 1), (.64, 1, .64, 0), (.16, 1, .16, 0), (0, 0, .16, 0)]),
    'פ': (.62, [(.04, 1, .55, 1), (.55, 1, .55, 0), (0, 0, .55, 0), (.08, 1, .08, .5), (.08, .5, .30, .5)]),
    'ל': (.56, [(.06, 1.42, .06, 1), (.06, 1, .50, 1), (.50, 1, .50, .55), (.50, .55, .28, 0)]),
    'ה': (.68, [(0, 1, .60, 1), (.60, 1, .60, 0), (.10, .62, .10, 0)]),
    'ק': (.66, [(0, 1, .58, 1), (.58, 1, .58, .45), (.58, .45, .36, .05), (.10, .62, .10, -.38)]),
    'ר': (.58, [(0, 1, .50, 1), (.50, 1, .50, 0)]),
    'א': (.72, [(.04, 1, .66, 0), (.60, 1, .60, .62), (.60, .62, .44, .38), (.24, .66, .08, .40), (.08, .40, .08, 0)]),
    'ע': (.66, [(.56, 1, .56, .45), (.56, .45, .38, .06), (0, 0, .42, .06), (.08, 1, .36, .10)]),
    'מ': (.74, [(.22, 1, .64, 1), (.64, 1, .64, 0), (.34, 0, .64, 0), (.05, 1, .20, .80), (.24, .95, .06, 0)]),
    'ם': (.70, [(.04, 1, .62, 1), (.62, 1, .62, 0), (.06, 0, .62, 0), (.06, 1, .06, 0)]),
    '-': (.34, [(.04, .96, .30, .96)]),
    ' ': (.42, []),
}
TEXT = 'כי ביתי בית-תפלה יקרא לכל-העמים'


def inschrift(g, w, s, y, hoehe, laenge, d, mat='SGold'):
    """Schrift läuft von rechts nach links, mittig um s"""
    br = sum(_B[c][0] + .17 for c in TEXT) - .17
    kx = laenge / br
    x = s + laenge / 2
    for c in TEXT:
        b, striche = _B[c]
        x -= b * kx
        for x0, y0, x1, y1 in striche:
            dx, dy = (x1 - x0) * kx, (y1 - y0) * hoehe
            ln = math.hypot(dx, dy)
            t = .15 * hoehe if abs(dy) < .01 else .115 * hoehe          # waagerechte Striche sind im Hebräischen die kräftigen
            ex, ey = dx / ln * t / 2, dy / ln * t / 2
            nx, ny = -dy / ln * t / 2, dx / ln * t / 2
            p = [(x + x0 * kx - ex + nx, y + y0 * hoehe - ey + ny), (x + x0 * kx - ex - nx, y + y0 * hoehe - ey - ny),
                 (x + x1 * kx + ex - nx, y + y1 * hoehe + ey - ny), (x + x1 * kx + ex + nx, y + y1 * hoehe + ey + ny)]
            V, N = w.map(np.array([q[0] for q in p]), np.array([q[1] for q in p]), np.full(4, d), np.tile([0, 0, 1.0], (4, 1)))
            g.add(mat, V, N, np.array(p), [(0, 1, 2), (0, 2, 3)], **N0)
        x -= .17 * kx


def stern(g, w, s, y, r, d, mat='SGold'):
    """Davidstern der alten Synagoge: zwei verschränkte Dreiecke, dazwischen kurze Strahlen"""
    def strich(a, b, t, dd):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * t / 2, dx / ln * t / 2
        P = [(a[0] + nx, a[1] + ny), (a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny)]
        for q, n in ((dd, 1.0), (dd - .012, -1.0)):
            V, N = w.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(4, q), np.tile([0, 0, n], (4, 1)))
            g.add(mat, V, N, np.array(P), [(0, 1, 2), (0, 2, 3)], **N0)
    e = [(s + r * math.sin(math.radians(60 * i)), y + r * math.cos(math.radians(60 * i))) for i in range(6)]
    for k in (0, 1):
        for i in range(3):
            strich(e[k + 2 * i], e[(k + 2 * i + 2) % 6], r * .11, d + .006 * k)
    for i in range(12):
        a = math.radians(30 * i + 15)
        strich((s + r * .66 * math.sin(a), y + r * .66 * math.cos(a)), (s + r * .92 * math.sin(a), y + r * .92 * math.cos(a)), r * .035, d)
