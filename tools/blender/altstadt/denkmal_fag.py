"""Denkmal für König Friedrich August den Gerechten auf dem Schloßplatz (Ernst Rietschel, 1843, seit 2008 wieder vor dem Ständehaus).

Dreistufiger Unterbau und Sockel aus rötlichem Meißner Granit, Bronzepostament mit Eichenlaubfries, genieteten Feldern zwischen geriffelten
Eckpilastern, vier Tugenden vor den Ecken, darüber der thronende König. Maße aus Fotos, Höhe über den Personenmaßstab und die Achsen des
Ständehauses bestimmt. Örtliches Kreuz: -z = Blickrichtung des Königs, +x = seine rechte Hand.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import *

OX, OZ = 585.13, -311.57
BODEN = -.28
INFO = {"file": "denkmal_fag.glb", "x": OX, "z": OZ, "yaw": 65.1, "y": BODEN, "teilhoehe": 4.0, "zelle": 12.0, "boden": 0.0,
        "notes": "Denkmal Friedrich August des Gerechten: Maße aus Fotos, Standort aus OSM."}
OY = BODEN
ANSICHTEN = {
    'vorn': ((OX, 1.5 + OY, OZ - 11.5), (OX, 4.0 + OY, OZ), 46, (225, 42)), 'schraeg': ((OX + 7.5, 1.6 + OY, OZ - 8.5), (OX, 4.0 + OY, OZ), 48, (225, 42)),
    'links': ((OX - 10.5, 1.6 + OY, OZ - 3.5), (OX, 4.0 + OY, OZ), 48, (225, 42)), 'koenig': ((OX - 3.8, 3.6 + OY, OZ - 6.0), (OX, 6.4 + OY, OZ), 34, (225, 42)),
    'fuge': ((OX - 3.2, 2.6 + OY, OZ - 1.2), (OX - 1.0, 2.2 + OY, OZ - .3), 40, (225, 42)), 'sockel': ((OX + 2.4, 1.7 + OY, OZ - 4.4), (OX + .5, 2.4 + OY, OZ), 50, (225, 42)), 'hinten': ((OX + 5.5, 1.6 + OY, OZ + 8.0), (OX, 4.0 + OY, OZ), 48, (60, 42)),
}

BX, BZ = 1.02, 1.225                                     # halbe Breite und Tiefe des Bronzeschafts
Y1, Y2, Y3, Y4, Y5, Y6 = .73, 1.58, 2.16, 3.90, 4.28, 5.28   # Stufen, Granitsockel, Fries, Schaft, Kranzgesims, Standfläche
k = lambda a: dict(age=a, ash=0)


def R(dx, dz=None):
    """Rechteck um die Achse, dx über den Schaft hinaus"""
    a, b = BX + dx, BZ + (dx if dz is None else dz)
    P = [(-a, -b), (-a, b), (a, b), (a, -b)]
    return P if flaeche2(P) < 0 else P[::-1]


def ecken(aus, br):
    """Rechteck mit vorgezogenen Eckblöcken: aus = Überstand der Blöcke über den Schaft, br = Blockbreite"""
    a, b, v = BX + aus, BZ + aus, .055
    P = [(-a, -b), (-a, -b + br), (-a + v, -b + br), (-a + v, b - br), (-a, b - br), (-a, b), (-a + br, b), (-a + br, b - v), (a - br, b - v), (a - br, b),
         (a, b), (a, b - br), (a - v, b - br), (a - v, -b + br), (a, -b + br), (a, -b), (a - br, -b), (a - br, -b + v), (-a + br, -b + v), (-a + br, -b)]
    return P if flaeche2(P) < 0 else P[::-1]


def seiten_(P):
    return [Wand([P[i], P[(i + 1) % len(P)]]) for i in range(len(P))]


def laubfries(g, w, s0, s1, y0, y1, d, rng):
    """Eichenlaub mit Eicheln: gelappte Blätter überlagern sich zu einem dichten Band"""
    vor, g.grp = g.grp, 'nah'
    h = y1 - y0
    dx = .0145
    nx, ny = max(3, int((s1 - s0) / dx)), int(h / dx) + 1
    X, Y = np.meshgrid(np.linspace(0, s1 - s0, nx), np.linspace(0, h, ny), indexing='ij')
    Z = np.zeros(X.shape)
    n = int((s1 - s0) * 25) + 3
    for i in range(n):
        cx, cy = (i + .5) * (s1 - s0) / n, h * (.5 + .27 * math.sin(i * 2.399) + rng.uniform(-.06, .06))
        a = rng.uniform(-.7, .7) + (math.pi if cx < (s1 - s0) / 2 else 0) + .5 * (1 if i % 2 else -1)
        L, b = rng.uniform(.095, .125), rng.uniform(.040, .052)
        u = ((X - cx) * math.cos(a) + (Y - cy) * math.sin(a)) / L
        v = (-(X - cx) * math.sin(a) + (Y - cy) * math.cos(a))
        rand = b * np.sqrt(np.clip(1 - u * u, 0, 1)) * (.78 + .22 * np.cos(u * 15))
        rest = np.where(np.abs(u) < 1, np.clip(1 - np.abs(v) / np.maximum(rand, 1e-6), 0, 1), 0)
        z = np.clip(rest * 3.2, 0, 1) * (.42 + .11 * (i % 3) + .12 * u) + .30 * rest - .22 * np.exp(-(v / .007) ** 2) * (rest > 0)
        Z = np.maximum(Z, z)
        if i % 4 == 0:
            r = np.hypot((X - cx - .05) / .020, (Y - cy + .03) / .026)
            Z = np.maximum(Z, np.where(r < 1, .55 + .6 * np.sqrt(np.clip(1 - r * r, 0, 1)), 0))
    rand = np.minimum(np.minimum(X, s1 - s0 - X), np.minimum(Y, h - Y))
    D = d + .030 * Z * np.clip(rand / .02, 0, 1)
    S_ = s0 + X
    ds, dy = np.gradient(D, S_[1, 0] - S_[0, 0], Y[0, 1] - Y[0, 0])
    N = np.stack([-ds, -dy, np.ones_like(D)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, M = w.map(S_, y0 + Y, D, N)
    g.grid('Bronze', V, M, np.stack([S_, Y], -1), age=.55, ash=0)
    g.grp = vor


def lorbeer(g, w, s, y, d, r=.105, wappen=False):
    """kleiner Kranz auf einem Feld, vorn in der Mitte das Wappen mit Krone"""
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        for i in range(8):
            a = -math.pi / 2 + q * (.25 + i * .345)
            for e, m in ((.36, 1.0), (-.36, .86)):
                o, f = (r * m * math.cos(a), r * m * math.sin(a)), a + q * (math.pi / 2 - e)
                t = np.array([math.cos(f), math.sin(f)])
                n = np.array([-t[1], t[0]])
                P = [np.array(o) + t * u + n * v for u, v in ((-.024, 0), (0, -.011), (.030, 0), (0, .011))]
                V, N = w.map(np.array([s + p[0] for p in P] + [s + o[0]]), np.array([y + p[1] for p in P] + [y + o[1]]), np.array([d + .003] * 4 + [d + .016]),
                             np.array([[-t[0] * .5, -t[1] * .5, .8], [-n[0] * .6, -n[1] * .6, .8], [t[0] * .5, t[1] * .5, .8], [n[0] * .6, n[1] * .6, .8], [0, 0, 1.0]]))
                g.add('Bronze', V, N, np.zeros((5, 2)), [(4, 0, 1), (4, 1, 2), (4, 2, 3), (4, 3, 0)], **k(.35))
    if wappen:
        g.scheibe(w, s, y, [(.072, 0), (.070, .010), (.055, .016), (0, .018)], 14, 'Bronze', sq=(.86, 1.05), **k(.45))
        for i in range(4):
            g.box(w, s - .045, s + .045, y - .045 + i * .024, y - .035 + i * .024, d + .012, d + .020, 'Bronze', faces='flrtb', **k(.35))
        g.scheibe(w, s, y + .145, [(.034, 0), (.034, .012), (.020, .022), (0, .024)], 10, 'Bronze', sq=(1.15, .8), **k(.35))
        g.box(w, s - .040, s + .040, y + .100, y + .116, d, d + .016, 'Bronze', faces='flrtb', **k(.35))
        g.scheibe(w, s, y + .186, [(.009, 0), (.009, .008), (0, .012)], 8, 'Bronze', **k(.35))
    g.grp = vor


def unterbau(g):
    rng = np.random.default_rng(5)
    for i, (dx, y0, y1) in enumerate(((1.30, -.25, .25), (.98, .24, .49), (.665, .48, .73))):
        # einzelne Granitblöcke mit Stoßfugen
        P = R(dx)
        for w in seiten_(P):
            n = max(2, round(w.L / 1.55))
            f = np.linspace(0, w.L, n + 1)
            f[1:-1] += rng.uniform(-.12, .12, n - 1)
            for a, b in zip(f, f[1:]):
                g.box(w, a + (.004 if a > 0 else 0), b - (.004 if b < w.L else 0), y0, y1 + rng.uniform(-.002, .002), -.62, 0, 'GranitRot', faces='flrt', c=.012, age=.35 + .3 * rng.random(), ash=0)
        g.kol(P, y0, y1)
    P = ecken(.44, .64)
    m = 'GranitRot'
    g.sweep(m, P, [(.030, Y1 - .05), (.030, Y1 + .20), (.018, Y1 + .225), (.006, Y1 + .235), (0, Y1 + .26), (0, Y2 - .085), (.012, Y2 - .075), (.020, Y2 - .05), (.034, Y2 - .035), (.034, Y2 - .004), (0, Y2)], closed=True, smooth=False, **k(.45))
    g.poly(m, [(x, Y2, z) for x, z in P], n=(0, 1, 0), **k(.45))
    g.kol(P, Y1, Y3)


def postament(g):
    rng = np.random.default_rng(9)
    B = 'Bronze'
    P = ecken(.385, .56)
    # Fußglied, Laubband, Abdeckung
    g.sweep(B, P, [(.045, Y2 - .002), (.045, Y2 + .035), (.034, Y2 + .050), (.020, Y2 + .062), (.030, Y2 + .080), (.022, Y2 + .098), (.004, Y2 + .112), (0, Y2 + .12), (0, Y3 - .15), (.006, Y3 - .135), (.024, Y3 - .125), (.032, Y3 - .105),
                    (.026, Y3 - .090), (.046, Y3 - .060), (.058, Y3 - .048), (.058, Y3 - .012), (.050, Y3), (.0, Y3 + .002)], closed=True, smooth=False, **k(.6))
    g.poly(B, [(x, Y3 + .002, z) for x, z in P], n=(0, 1, 0), **k(.6))
    for w in seiten_(P):
        if w.L > .3:
            laubfries(g, w, .012, w.L - .012, Y2 + .125, Y3 - .155, .002, rng)
    # Sockelprofil des Schafts
    Q = R(0)
    g.sweep(B, Q, [(.060, Y3 - .01), (.060, Y3 + .060), (.048, Y3 + .072), (.052, Y3 + .092), (.040, Y3 + .110), (.018, Y3 + .118), (.010, Y3 + .135), (0, Y3 + .145), (0, Y4 + .02)], closed=True, smooth=False, **k(.42))
    # Gebälk mit Zahnschnitt und Kranzplatte
    g.sweep(B, Q, [(.012, Y4 - .205), (.026, Y4 - .19), (.026, Y4 - .175), (.014, Y4 - .165), (.014, Y4 - .09), (.024, Y4 - .085), (.024, Y4 + .02), (.034, Y4 + .025), (.040, Y4 + .045), (.066, Y4 + .065), (.066, Y4 + .125),
                    (.100, Y4 + .135), (.110, Y4 + .150), (.215, Y4 + .165), (.215, Y4 + .245), (.225, Y4 + .250), (.232, Y4 + .285), (.252, Y4 + .315), (.252, Y4 + .330), (.10, Y4 + .375), (-.2, Y5)], closed=True, smooth=False, **k(.55))
    vor = g.grp
    for w in seiten_(Q):
        g.grp = 'nah'
        n = int((w.L + .10) / .056)
        for i in range(n + 1):
            s = -.05 + (w.L + .10) * i / n
            g.box(w, s - .016, s + .016, Y4 + .068, Y4 + .122, .064, .094, B, faces='flrb', **k(.6))
        g.grp = vor
        n = round((w.L + .30) / .172)
        for i in range(n + 1):
            s = -.15 + (w.L + .30) * i / n
            g.box(w, s - .036, s + .036, Y4 + .168, Y4 + .236, .100, .205, B, faces='flrb', c=.006, **k(.7))
    # genietete Felder zwischen geriffelten Eckpilastern
    y0, y1 = Y3 + .165, Y4 - .215
    for j, w in enumerate(seiten_(Q)):
        kurz = w.L < 2.2
        pb = .235
        for s in (.015 + pb / 2, w.L - .015 - pb / 2):
            g.box(w, s - pb / 2, s + pb / 2, y0 - .02, y1 + .005, 0, .012, B, **k(.45))
            for i in range(5):
                x = s - pb / 2 + pb * (i + .5) / 5
                sw = [(x + (.0175) * math.cos(a), .012 + .014 * math.sin(a)) for a in np.linspace(math.pi, 0, 6)]
                for (a, da), (b, db) in zip(sw, sw[1:]):
                    nn = np.array([(a + b) / 2 - x, (da + db) / 2 - .012])
                    nn /= max(1e-9, np.linalg.norm(nn))
                    V, N = w.map(np.array([a, b, b, a]), np.array([y0 + .02, y0 + .02, y1 - .05, y1 - .05]), np.array([da, db, db, da]), np.array([[nn[0], 0, nn[1]]] * 4))
                    g.add(B, V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], **k(.35))
            g.box(w, s - pb / 2 - .008, s + pb / 2 + .008, y1 - .045, y1 + .012, 0, .034, B, c=.006, **k(.4))
            g.box(w, s - pb / 2 - .008, s + pb / 2 + .008, y0 - .02, y0 + .022, 0, .034, B, c=.006, **k(.5))
        n = 3 if kurz else 4
        a, b = .015 + pb + .03, w.L - .015 - pb - .03
        F = (b - a) / n
        yu, yo = y0 + .035, y1 - .03
        for i in range(n):
            s0, s1 = a + F * i + .026, a + F * (i + 1) - .026
            g.box(w, s0, s1, yu + .03, yo - .03, 0, .014, B, c=.008, **k(.30))
            g.box(w, s0 + .022, s1 - .022, yu + .052, yo - .052, .010, .0195, B, c=.005, **k(.24))
            lorbeer(g, w, (s0 + s1) / 2, yo - .33, .0195, wappen=(j == vorn_(Q) and i == 1))
        g.grp = 'nah'
        for i in range(n + 1):
            for f in range(6):
                g.scheibe(w, a + F * i, yu + .06 + (yo - yu - .12) * f / 5, [(.0165, 0), (.0150, .010), (.008, .018), (0, .020)], 8, B, **k(.4))
            if i < n:
                for y in (yu + .012, yo - .012):
                    g.scheibe(w, a + F * (i + .5), y, [(.0165, 0), (.0150, .010), (.008, .018), (0, .020)], 8, B, **k(.4))
        g.grp = vor
    # Inschriftblock
    A = R(-.03)
    g.sweep(B, A, [(.02, Y5 - .02), (.02, Y5 + .155), (.006, Y5 + .175), (-.022, Y5 + .195), (-.030, Y5 + .215), (-.030, Y6 - .165), (-.022, Y6 - .155), (-.010, Y6 - .135), (.020, Y6 - .118), (.020, Y6 - .080), (.034, Y6 - .070), (.034, Y6 - .045),
                    (-.020, Y6 - .020), (-.05, Y6), (-.5, Y6)], closed=True, smooth=False, **k(.5))
    g.poly(B, [(x, Y6, z) for x, z in R(-.3)], n=(0, 1, 0), **k(.6))
    TEXT = {0: (('FRIEDRICH AUGUST DEM GERECHTEN', .112), ('DAS DANKBARE VATERLAND.', .112)), 1: (('DENN EWIGLICH WIRD ER NICHT WANKEN', .100), ('DER NACHRUHM DES GERECHTEN BLEIBET EWIG.', .100)),
            2: (('DEM ANDENKEN', .112),), 3: (('WOHL DEM MANNE DER DEN EWIGEN FUERCHTET', .100), ('DER GROSSE LUST HAT AN DES HERRN GEBOT.', .100))}
    for w in seiten_(A):
        n = w.n[0]
        i = 0 if n[1] < -.5 else 2 if n[1] > .5 else 1 if n[0] < 0 else 3
        zeilen = TEXT[i]
        for (txt, h), y in zip(zeilen, (Y5 + .505, Y5 + .315) if len(zeilen) > 1 else (Y5 + .41,)):
            breite = sum(ABC[c][0] + .20 for c in txt) * h
            h = min(h, h * (w.L - .16) / breite)
            schrift(g, w, w.L / 2, y, h, txt, -.026, 'Gold', dick=.15, spat=.20)
    g.kol(R(-.02), Y3, Y6)


def vorn_(Q):
    return [i for i, w in enumerate(seiten_(Q)) if w.n[0][1] < -.5][0]


def raum_(w, s, y, d):
    x, z = w.xz(s, d)
    return (float(x), y, float(z))


def thron(g, mz, m):
    """Sitzkasten und Lehne mit gerahmten Rankenfeldern"""
    B = 'Bronze'
    b, y = .212 * m, Y6
    z0, z1, zl = mz - .015 * m, mz + .365 * m, mz + .245 * m
    ring = lambda q: [(-b - q, z0 - q), (-b - q, z1 + q), (b + q, z1 + q), (b + q, z0 - q)]
    um = lambda P: P if flaeche2(P) < 0 else P[::-1]
    # beginnt unter der Plinthenkante: Hinten steht der Kasten über deren Schräge, sonst sähe man von unten hinein
    g.sweep(B, um(ring(0)), [(-.02, y - .10), (.055, y - .012), (.055, y + .055), (.040, y + .070), (.020, y + .085), (.006, y + .10), (0, y + .11), (0, y + .335 * m), (.012, y + .345 * m), (.022, y + .36 * m), (.038, y + .375 * m), (.038, y + .398 * m), (-.10, y + .40 * m)], closed=True, smooth=False, **k(.5))
    g.poly(B, [(x, y + .40 * m, z) for x, z in ring(-.09)], n=(0, 1, 0), **k(.6))
    # Lehne, nach oben zurückgeneigt und bogenförmig ausgeschnitten
    n = 12
    for q in (-1, 1):
        P = [(z1 + .012, y + .39 * m), (z1 + .030, y + .660 * m)] + [(z1 + .012 - (z1 - zl + .16 * m) * u, y + (.655 - .235 * (u ** 1.6)) * m) for u in np.linspace(.12, 1, n)] + [(z1 - (z1 - zl + .16 * m), y + .39 * m)]
        for x, nx in ((q * b, q), (q * (b - .075), -q)):
            g.poly(B, [(x, yy, zz) for zz, yy in P], n=(nx, 0, 0), **k(.45))
        ob = P[1:-1]
        for (za, ya), (zb, yb) in zip(ob, ob[1:]):
            e = np.array([yb - ya, zb - za])
            nn = np.array([-e[1], e[0]]) if -e[1] > 0 else np.array([e[1], -e[0]])
            nn = nn / np.linalg.norm(nn)
            xa, xb = q * (b + .014), q * (b - .09)
            g.poly(B, [(xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)], n=(0, float(nn[0]), float(nn[1])), **k(.55))
            g.poly(B, [(xa, ya, za), (xa, yb, zb), (xa, yb - .03, zb), (xa, ya - .03, za)], n=(q, 0, 0), **k(.4))
    v = Wand([(b, z1 + .012), (-b, z1 + .012)])
    if v.n[0][1] < 0:
        v = Wand([(-b, z1 + .012), (b, z1 + .012)])
    g.box(v, 0, v.L, y + .39 * m, y + .665 * m, -.075, .012, B, c=.01, **k(.45))
    g.box(v, -.02, v.L + .02, y + .655 * m, y + .685 * m, -.09, .03, B, c=.01, **k(.5))
    r = Wand([v.xz(v.L + .02, 0), v.xz(-.02, 0)])                    # Innenseite der Lehne hinter dem Sitzenden
    g.rect(r, .02, r.L - .02, y + .39 * m, y + .665 * m, .075, B, **k(.5))
    g.rect(r, 0, r.L, y + .655 * m, y + .685 * m, .09, B, **k(.5))
    g.poly(B, [raum_(v, s, y + .655 * m, d) for s, d in ((-.02, -.09), (v.L + .02, -.09), (v.L + .02, -.075), (-.02, -.075))], n=(0, -1, 0), **k(.6))
    g.scheibe(v, v.L / 2, y + .53 * m, [(.16, .010), (.155, .026), (.13, .032), (.125, .018), (0, .02)], 24, B, **k(.4))
    # Rahmen und Ranken auf Seiten und Rückwand
    for q in (-1, 1):
        w = Wand([(q * b, z0), (q * b, z1)])
        if w.n[0][0] * q < 0:
            w = Wand([(q * b, z1), (q * b, z0)])
        s0, s1 = (.17, w.L - .16)
        s0, s1 = (s0, s1) if w.at(0)[0][1] < w.at(w.L)[0][1] else (w.L - s1, w.L - s0)
        rahmen_(g, w, s0, s1, y + .15, y + .325 * m, B)
        a = (w.L - .13, w.L - .03) if s0 > w.L - s1 - .2 and w.at(0)[0][1] < w.at(w.L)[0][1] else (.03, .13)
        rahmen_(g, w, a[0], a[1], y + .15, y + .325 * m, B, ranken=False)
        ranken_(g, lambda u, h, d, q=q: (q * (b + d), y + .435 * m + h * .165 * m, z1 - .035 - u * .185 * m), .9, B)
    rahmen_(g, v, .06, v.L - .06, y + .15, y + .325 * m, B)


def rahmen_(g, w, s0, s1, y0, y1, m, ranken=True):
    for a, b, c, d in ((s0, s1, y0, y0 + .022), (s0, s1, y1 - .022, y1), (s0, s0 + .022, y0, y1), (s1 - .022, s1, y0, y1)):
        g.box(w, a, b, c, d, 0, .016, m, c=.004, **k(.4))
    if ranken:
        br, h = s1 - s0 - .06, y1 - y0 - .06
        ranken_(g, lambda u, v, d: (*w.xz(s0 + .03 + u * br, d)[:1], y0 + .03 + v * h, w.xz(s0 + .03 + u * br, d)[1]), h, m)


def ranken_(g, ort, h, m):
    """Arabesken aus gegenläufigen Spiralen mit Blattansätzen; ort(u, v, d) bildet das Einheitsfeld auf die Fläche ab"""
    vor, g.grp = g.grp, 'nah'
    def sp(cx, cy, r, a0, a1, n=11):
        return [(cx + r * (1 - .85 * t) * math.cos(a0 + (a1 - a0) * t), cy + r * (1 - .85 * t) * math.sin(a0 + (a1 - a0) * t)) for t in np.linspace(0, 1, n)]
    Z = []
    for sx in (-1, 1):
        for cy, r, a0, a1 in ((.27, .20, -1.2, 5.6), (.72, .19, 1.2, -5.6)):
            Z.append([(.5 + sx * (x - .5), y) for x, y in sp(.76, cy, r, a0 + math.pi, a1 + math.pi)])
        Z.append([(.5, .06), (.5 + sx * .10, .30), (.5 + sx * .04, .52), (.5 + sx * .12, .74), (.5, .95)])
    for z in Z:
        g.tube(m, [ort(min(.99, max(.01, u)), min(.99, max(.01, v)), .006) for u, v in z], .0085, 5, **k(.35))
    for i in range(7):
        for sx in (-1, 1):
            u, v = .5 + sx * (.10 + .055 * i), .5 + .36 * math.sin(i * 2.1)
            P = [ort(u, v, .003), ort(u + .05, v + .03, .012), ort(u + .02, v + .14, .003), ort(u - .04, v + .05, .010)]
            n = np.cross(np.array(P[1]) - P[0], np.array(P[3]) - P[0])
            a = np.array(ort(u, v, 1.0)) - ort(u, v, 0.0)
            g.poly(m, P, n=tuple(a / np.linalg.norm(a)), **k(.3))
    g.grp = vor


def figuren_(g):
    m, mz = 2.55, .27
    thron(g, mz, m)
    g.fig('fag_koenig', 0, Y6 - .004, mz, 0, m, 'Bronze')
    for nm, x, z in (('fag_gerecht', 1, -1), ('fag_milde', -1, -1), ('fag_fromm', -1, 1), ('fag_weise', 1, 1)):
        a, b = x * (BX + .17), z * (BZ + .17)
        q = [(a - .20, b - .20), (a - .20, b + .20), (a + .20, b + .20), (a + .20, b - .20)]
        g.sweep('Bronze', q if flaeche2(q) < 0 else q[::-1], [(.012, Y3 - .01), (.012, Y3 + .055), (0, Y3 + .068), (-.012, Y3 + .075), (-.3, Y3 + .076)], closed=True, smooth=False, **k(.5))
        # Blick schräg nach außen
        g.fig(nm, a, Y3 + .073, b, yaw_(x * .80, z * 1.0), 1.42, 'Bronze')


def yaw_(dx, dz):
    """Drehung, die die Blickrichtung -z einer Figur nach (dx, dz) wendet"""
    return math.atan2(-dx, -dz)


def bau():
    g = Geo()
    unterbau(g)
    postament(g)
    figuren_(g)
    return g


def strahler():
    return []
