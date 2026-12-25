"""Treppenanlage am Georg-Treu-Platz (1894, Lipsius): Futtermauer der Brühlschen Terrasse zwischen Lipsiusbau und Albertinum mit
doppelläufiger gewendelter Freitreppe, vorgewölbter Schauwand und dem Denkmal Gottfried Sempers.

Lage der Läufe aus der Karte, Höhen des Podests aus dem Laserscan, Gliederung aus zwei Frontalaufnahmen mit gemeinsamer
Kameralösung. Örtliches System: a entlang der Mauer nach Osten (0 = Treppenachse), b nach außen auf den Platz.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import *

OX, OZ = 960.0, -236.0
INFO = {"file": "treu_treppe.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 6.0, "zelle": 26.0, "boden": -.3,
        "notes": "Treppenanlage am Georg-Treu-Platz mit Semper-Denkmal; Lage OSM und Laserscan, Gliederung aus Fotos."}
L0 = np.array([950.4 - OX, -248.7 - OZ])
U_ = np.array([.6587, .7524])
N_ = np.array([-.7524, .6587])
AL, AR = -17.8, 16.45                                    # Anschluss Lipsiusbau und Albertinum
TER, LAN, FUSS = 4.72, 1.20, -.25                       # Terrasse, Podest, Platz
B0, B1, RAIL, CAP = 4.80, 5.14, 6.06, 6.50               # Bandgesims, Brüstungsfuß, Handlauf, Schauwand
BW = 2.70                                               # Vorderfläche der Schauwand
NS = 22                                                 # Steigungen je Lauf
RISE = (TER - LAN) / NS
SA = (0.0, -3.1)                                        # Standort Semper


def P(a, b):
    q = L0 + U_ * (a - AL) + N_ * b
    return float(q[0]), float(q[1])


_w = lambda a, b, y: (P(a, b)[0] + OX, y, P(a, b)[1] + OZ)
ANSICHTEN = {
    'platz': (_w(-.3, 23, 1.7), _w(0, 0, 3.4), 46, (205, 42)), 'schraeg': (_w(-13, 17, 1.6), _w(-1, 1, 2.6), 52, (205, 42)), 'lauf': (_w(9.5, 11, 1.5), _w(4.5, 1, 3.0), 60, (205, 42)),
    'pfeiler': (_w(-1.0, 11.5, 1.5), _w(-4.2, 6, 2.0), 52, (205, 42)), 'wand': (_w(0, 8.2, 2.7), _w(0, 2.5, 4.0), 66, (205, 42)), 'oben': (_w(7.6, -3.2, 6.4), _w(3.2, 5.0, 3.0), 74, (205, 42)),
    'terrasse': (_w(9.5, -13.5, 6.4), _w(-2.5, 0, 6.2), 56, (60, 40)), 'semper': (_w(-3.0, -10.5, 6.4), _w(0, -3, 8.0), 46, (60, 40)), 'luft': (_w(9, 24, 17), _w(0, 0, 2), 48, (205, 42)),
    'foto': (_w(-0.33, 23.13, 1.71), _w(-0.17, 3.15, 2.47), 46.1, (205, 42)),
    'antritt': (_w(8.0, -3.4, 6.5), _w(7.6, 1.6, 3.9), 64, (60, 48)), 'mitte': (_w(6.9, 5.0, 3.7), _w(8.2, -.5, 5.0), 70, (205, 42)),
    'plan': (_w(0, 1.5, 42), _w(0, 1.0, 0), 42, (205, 60)),
}


def um(R):
    """geschlossener Umriss mit außen liegender Normale"""
    return R if flaeche2(R) < 0 else R[::-1]


def dichte(pts, n=6):
    """glatte Kurve durch Stützpunkte (Catmull-Rom)"""
    Q = np.array([2 * np.array(pts[0]) - pts[1]] + [np.array(p, float) for p in pts] + [2 * np.array(pts[-1]) - pts[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n:
            a, b, c, d = Q[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [Q[-2]])


def _bucht():
    """rechte Hälfte der Vorwölbung: gerade Mitte, Viertelbogen, kurzes gerades Stück bis zur Mauerflucht; von der Mitte nach außen"""
    f = np.radians(np.linspace(0, 56.6, 15))
    q = np.stack([2.82 + 4.13 * np.sin(f), -1.5 + 4.13 * np.cos(f)], 1)
    return np.concatenate([[[2.3, 2.63]], q, [[6.27, -.12]]])


BUCHT = _bucht()
AUSSEN = dichte([(9.10, -.12), (9.20, .9), (9.18, 2.1), (8.80, 3.45), (7.9, 4.62), (6.7, 5.48), (5.5, 5.92), (4.40, 6.05)], 7)
INNEN = np.array([p for p in BUCHT[::-1] if p[0] > 3.62] + [[3.58, BUCHT[np.searchsorted(BUCHT[:, 0], 3.58), 1]]])


def lauf(K, f):
    """Punkt bei Anteil f der Bogenlänge einer Kurve"""
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(K, axis=0).T))])
    return np.array([np.interp(np.asarray(f) * c[-1], c, K[:, 0]), np.interp(np.asarray(f) * c[-1], c, K[:, 1])]).T


boden = lambda t: TER - (TER - LAN) * t                  # Stufenlinie
holm = lambda t: 6.02 - 3.06 * t                         # Oberkante des Handlaufs an der Außenseite


def zug(K, q):
    """Kurve, die außen beginnt, als Linienzug von links nach rechts gesehen; q = -1 Nordwestlauf (gespiegelt)"""
    return [P(a, b) for a, b in (K[::-1] if q > 0 else K * [-1, 1])]


# ---------------------------------------------------------------- Läufe und Stufen
def stufe(g, v0, v1, h0, h1, y, rise, alt, rng, mat='Granit', nase=.035):
    """Stufe zwischen zwei nicht parallelen Vorderkanten: v0-v1 vorn, h0-h1 hinten (jeweils innen, außen), y = Auftritt"""
    v0, v1, h0, h1 = (np.array(q, float) for q in (v0, v1, h0, h1))
    r = ((v0 - h0) + (v1 - h1)) / 2
    r /= np.linalg.norm(r)
    t = (v1 - v0) / np.linalg.norm(v1 - v0)
    n = np.array([-t[1], t[0]])
    n = n if n @ r > 0 else -n
    y += rng.uniform(-.003, .003)
    pr = [((0, -rise - .02), (1, 0)), ((0, -.055), (1, 0)), ((nase, -.045), (.9, -.3)), ((nase, -.012), (1, .1)), ((nase - .014, 0), (.5, .85))]
    V = np.array([[(*(v + n * d), 0) for (d, _), _ in pr] for v in (v0, v1)])
    V = np.array([[(p[0], y + q[0][1], p[1]) for p, q in zip(z, pr)] for z in V])
    N = np.array([[(n[0] * q[1][0], q[1][1], n[1] * q[1][0]) for q in pr]] * 2)
    L = np.linalg.norm(v1 - v0)
    U = np.array([[(s, b) for b in (0, .1, .12, .16, .18)] for s in (0, L)])
    g.grid(mat, V, N, U, age=alt, ash=0)
    X = [(*(v0 + n * (nase - .014)),), (*(v1 + n * (nase - .014)),), (*h1,), (*h0,)]
    g.poly(mat, [(p[0], y, p[1]) for p in X], n=(0, 1, 0), age=alt, ash=0)


def laeufe(g):
    rng = np.random.default_rng(3)
    f = np.arange(NS) / (NS - 1)
    I, A = lauf(INNEN, f), lauf(AUSSEN, f)
    for q in (-1, 1):
        X, Y = [P(a * q, b) for a, b in I], [P(a * q, b) for a, b in A]
        for i in range(NS - 1):
            # Auftritt i liegt zwischen Kante i (hinten, oben) und Kante i+1 (vorn)
            stufe(g, X[i + 1], Y[i + 1], X[i], Y[i], TER - RISE * (i + 1), RISE, .45 + rng.uniform(-.12, .15), rng)
        # oberste Setzstufe
        a, b = P(6.27 * q, -.6), P(9.10 * q, -.6)
        stufe(g, X[0], Y[0], a, b, TER, RISE, .5, rng)
        for i in range(0, NS - 1, 3):                    # begehbare Schräge
            j = min(NS - 1, i + 3)
            ya, yb = TER - RISE * i, TER - RISE * j
            g.col += quad((X[i][0], ya, X[i][1]), (Y[i][0], ya, Y[i][1]), (Y[j][0], yb, Y[j][1]), (X[j][0], yb, X[j][1]))
        g.col += quad((X[0][0], TER, X[0][1]), (Y[0][0], TER, Y[0][1]), (b[0], TER, b[1]), (a[0], TER, a[1]))
    # Podest vor der Schauwand
    R = [(-3.58, 2.5), (-3.62, 4.0), (-4.40, 6.05), (-3.3, 6.05), (-3.12, 4.74), (3.12, 4.74), (3.3, 6.05), (4.40, 6.05), (3.62, 4.0), (3.58, 2.5)]
    g.poly('Granit', [(*(lambda p: (p[0], LAN, p[1]))(P(a, b)),) for a, b in R], n=(0, 1, 0), age=.5, ash=1.0)
    for i in range(1, len(R) - 2):
        a, b, c = (P(*R[j]) for j in (0, i, i + 1))
        g.col += [(p[0], LAN, p[1]) for p in (a, b, c)]
    # gerader Antritt: acht Stufen, nach unten breiter
    n = 9
    h = (LAN - (FUSS + .04)) / n
    for i in range(n):
        b0, b1 = 4.74 + .40 * (i - 1), 4.74 + .40 * i
        w0, w1 = (3.12 + .60 * (max(0, i - 1) / 7) ** 1.4), 3.12 + .60 * (i / 7) ** 1.4
        wv = w1 + .22
        if i == 0:
            stufe(g, P(-wv, b1), P(wv, b1), P(-wv, b1 - .5), P(wv, b1 - .5), LAN, h, .5, rng)
        elif i < n - 1:
            for a0, a1 in ((-wv, -1.2), (-1.2, .9), (.9, wv)):
                stufe(g, P(a0 + .003, b1), P(a1 - .003, b1), P(a0 + .003, b0), P(a1 - .003, b0), LAN - h * i, h, .5 + rng.uniform(-.12, .15), rng)
        else:                                            # Blockstufe mit runden Enden vor den Pfeilern
            w = 3.62
            ring = [P(-w, b0 - .1)] + [P(-w - .16 * math.sin(t), b1 - .16 + .16 * -math.cos(t)) for t in np.linspace(.1, math.pi, 6)] + [P(w + .16 * math.sin(t), b1 - .16 - .16 * math.cos(t)) for t in np.linspace(math.pi, .1, 6)] + [P(w, b0 - .1)]
            y = LAN - h * i
            g.sweep('Granit', ring, [(0, FUSS - .3), (0, y - .05), (.03, y - .04), (.03, y - .012), (.016, y)], age=.55, ash=0)
            g.poly('Granit', [(p[0], y, p[1]) for p in ring], n=(0, 1, 0), age=.55, ash=0)
    a, b, c, d = P(-3.4, 4.74), P(3.4, 4.74), P(3.7, 4.74 + .40 * 8), P(-3.7, 4.74 + .40 * 8)
    g.col += quad((a[0], LAN, a[1]), (b[0], LAN, b[1]), (c[0], FUSS, c[1]), (d[0], FUSS, d[1]))


# ---------------------------------------------------------------- Außenwangen mit steigender Balustrade
def wange(g, q):
    Z = zug(AUSSEN, q)
    w = Wand(Z, True, .4)
    L = w.L
    t_ = lambda s: float(np.clip(s / L if q < 0 else 1 - s / L, 0, 1))
    H = lambda s: holm(t_(s))
    lo = lambda mat, prof, alt, **k: loft(g, mat, Z, lambda s, x, z: prof(s), 3.0, age=alt, **k)
    lo('Stone', lambda s: [(.62, FUSS - .5), (.62, .80), (.58, .86), (.42, .89)], .93, ash=1.0)
    lo('Stone', lambda s: [(.42, .86), (.50, .87), (.50, min(1.32, H(s) - 1.60)), (.42, min(1.36, H(s) - 1.56))], .84, ash=0)
    lo('Stone', lambda s: [(.42, 1.0), (.42, H(s) - 1.60)], .84, ash=1.0)
    lo('Stone', lambda s: [(.42, H(s) - 1.68), (.49, H(s) - 1.65), (.55, H(s) - 1.54), (.56, H(s) - 1.32), (.52, H(s) - 1.17), (.44, H(s) - 1.12)], .95, ash=0)
    lo('Stone', lambda s: [(.44, H(s) - 1.13), (.45, H(s) - 1.00), (.41, H(s) - .97), (.41, H(s) - .90), (.03, H(s) - .90), (.03, H(s) - .97), (0, H(s) - 1.0), (0, boden(t_(s)) - .5)], .66, ash=0)
    lo('Stone', lambda s: [(.06, H(s) - .20), (.38, H(s) - .20), (.41, H(s) - .16), (.45, H(s) - .14), (.47, H(s) - .08), (.46, H(s) - .02), (.40, H(s)), (.04, H(s)), (-.02, H(s) - .02), (-.03, H(s) - .08), (-.01, H(s) - .14), (.03, H(s) - .16), (.06, H(s) - .20)], .50, ash=0)
    # Docken, in der Mitte ein voller Block
    n = 0 if lmlib.FLACH else int(L / .335)
    if lmlib.FLACH:
        U = np.linspace(0, L, 9)
        for u, v in zip(U, U[1:]):
            fuellband(g, w, u, v, (H(u) - .95, H(v) - .95), (H(u) - .18, H(v) - .18), .22, age=.8, ash=0)
    for i in range(n):
        s = L * (i + .5) / n
        if abs(s - L * .5) < .30:
            continue
        x, z = w.xz(s, .22)
        g.baluster(x, z, H(s) - .92, .74, .108, 8, age=.72 + .2 * ((i * 7) % 5) / 5, ash=0)
    s = L * .5
    v = Wand([w.xz(s - .22, .22), w.xz(s + .22, .22)])
    g.sweep('Stone', um([v.xz(0, -.16), v.xz(0, .16), v.xz(v.L, .16), v.xz(v.L, -.16)]), [(0, H(s) - 1.05), (0, H(s) - .10)], closed=True, age=.8, ash=0)
    # dreieckiges Blendfeld unter dem steigenden Band
    pt = lambda f: L * f if q < 0 else L * (1 - f)
    F = [(pt(.12), 1.60)] + [(pt(f), holm(f) - 1.92) for f in np.linspace(.12, .60, 7)] + [(pt(.60), 1.60)] + [(pt(f), 1.60) for f in np.linspace(.60, .12, 7)][1:-1]
    F = um(F)
    g.sweep('Stone', F, [(-.10, .42), (-.10, .46), (-.06, .47), (0, .43), (0, .42)], w=w, plane='v', closed=True, age=.86, ash=0)
    # Kollision
    for a, b in zip(np.linspace(0, L, 9), np.linspace(0, L, 9)[1:]):
        R = [w.xz(a, 0), w.xz(a, .55), w.xz(b, .55), w.xz(b, 0)]
        g.kol(R, FUSS - .5, min(H(a), H(b)))


def zapfen(g, c, y, r, h, alt=.95, blatt=8):
    """Pinienzapfen über Akanthuskelch"""
    k = dict(age=alt, ash=0)
    pr = [(r * .74, y), (r * .78, y + .05 * h), (r * .60, y + .10 * h), (r * .66, y + .20 * h), (r * .92, y + .36 * h), (r * 1.0, y + .42 * h), (r * .90, y + .48 * h), (r * .72, y + .50 * h),
          (r * .86, y + .54 * h), (r * .90, y + .64 * h), (r * .84, y + .76 * h), (r * .62, y + .89 * h), (r * .30, y + .98 * h), (0, y + h)]
    g.lathe('Stone', c, pr, 20, **k)
    vor, g.grp = g.grp, 'nah'
    for i in range(blatt):
        a = math.tau * i / blatt
        o = np.array([math.cos(a), 0, math.sin(a)])
        g.leaf(np.array([c[0], y + .10 * h, c[1]]) + o * r * .60, o, (0, 1, 0), .34 * h, r * .74, r * .42, 'Stone', nu=3, nv=5, **k)
        g.leaf(np.array([c[0], y + .34 * h, c[1]]) + (lambda b: np.array([math.cos(b), 0, math.sin(b)]))(a + .39) * r * .84, (math.cos(a + .39), 0, math.sin(a + .39)), (0, 1, 0), .16 * h, r * .60, r * .30, 'Stone', nu=3, nv=4, lobes=False, **k)
    for j in range(5):                                   # Schuppen
        yy, rr = y + h * (.55 + .085 * j), r * np.interp(.55 + .085 * j, [.54, .64, .76, .89, .98], [.86, .90, .84, .62, .30])
        m = max(5, int(13 * rr / r))
        for i in range(m):
            a = math.tau * (i + .5 * (j % 2)) / m
            o = np.array([math.cos(a), 0, math.sin(a)])
            g.leaf(np.array([c[0], yy, c[1]]) + o * (rr - .012), o, (0, 1, 0), .11 * h, 5.4 * rr / m, .035, 'Stone', nu=3, nv=3, lobes=False, **k)
    g.grp = vor


def pfeiler(g, q):
    c = P(3.97 * q, 6.92)
    k = lambda a: dict(age=a, ash=0)
    g.lathe('Stone', c, [(.80, FUSS - .5), (.80, .74), (.77, .80), (.72, .82)], 28, **k(.95))
    g.lathe('Stone', c, [(.72, .80), (.72, 1.22), (.68, 1.29), (.60, 1.32)], 28, **k(.93))
    g.lathe('Stone', c, [(.60, 1.30), (.60, 1.40), (.56, 1.47), (.49, 1.55), (.46, 1.62), (.46, 2.16), (.47, 2.17), (.47, 2.19), (.46, 2.20), (.46, 2.52)], 28, **k(.36))
    g.lathe('Stone', c, [(.46, 2.50), (.52, 2.53), (.54, 2.59), (.50, 2.63), (.50, 2.72), (.57, 2.76), (.60, 2.83), (.56, 2.90), (.44, 2.92)], 28, **k(.94))
    g.lathe('Stone', c, [(.45, 2.90), (.45, 3.06), (.40, 3.10), (.30, 3.11)], 28, **k(.45))
    zapfen(g, c, 3.10, .40, 1.02)
    g.kol([(c[0] + .72 * math.cos(a), c[1] + .72 * math.sin(a)) for a in np.linspace(0, math.tau, 9)[:-1]], FUSS - .5, 3.1)
    # Schnecke der inneren Wange: kurze, zum Podest eingerollte Brüstung
    K = dichte([(3.72, 6.62), (3.42, 6.40), (3.24, 6.05), (3.20, 5.62), (3.26, 5.22)], 5)
    d = .17
    T = np.gradient(K, axis=0)
    T /= np.hypot(*T.T)[:, None]
    n = np.stack([-T[:, 1], T[:, 0]], 1)
    ende = [K[-1] + .17 * (T[-1] * math.sin(w) + n[-1] * math.cos(w)) for w in np.linspace(0, math.pi, 7)]
    R = [tuple(p) for p in K + n * d] + [tuple(p) for p in ende[1:-1]] + [tuple(p) for p in (K - n * d)[::-1]]
    R = [P(a * q, b) for a, b in R]
    R = um(R)
    g.sweep('Stone', R, [(.16, FUSS - .5), (.16, 1.24), (.12, 1.31), (.06, 1.33)], closed=True, **k(.93))
    g.sweep('Stone', R, [(.08, 1.31), (.08, 1.40), (.03, 1.50), (0, 1.54), (0, 2.16), (.02, 2.18), (.02, 2.22), (.07, 2.27), (.09, 2.33), (.08, 2.40), (.03, 2.44)], closed=True, **k(.38))
    g.poly('Stone', [(x, 2.44, z) for x, z in gehrung(R, .03)], n=(0, 1, 0), **k(.55))
    g.kol(R, FUSS, 2.44)


# ---------------------------------------------------------------- Vorwölbung, Schauwand
def blende(g, w, s0, s1, y0, y1, d, tief, alt, rand=.07, mat='Stone'):
    """vertieft gerahmtes Feld auf einer geschlossenen Wand: profilierter Rahmen, Spiegel darin"""
    R = [(s0, y0), (s1, y0), (s1, y1), (s0, y1)]
    R = um(R)
    g.sweep(mat, R, [(-rand, d), (-rand, d + tief * .6), (-rand * .5, d + tief), (0, d + tief * .7), (0, d)], w=w, plane='v', closed=True, age=min(1, alt + .1), ash=0)


def gehaenge(g, w, m, hb):
    """Fruchtgehänge zwischen den Löwenkonsolen, darunter eine Schleife mit drei weit herabhängenden, eingerollten Enden"""
    k = dict(age=.95, ash=0)
    n = 25
    t = np.linspace(0, 1, n)
    y = 4.62 - .56 * np.sin(t * math.pi) ** .9
    r = .055 + .115 * np.sin(t * math.pi) ** 1.3
    Q = [w.xz(m - hb + 2 * hb * u, .05 + q * .5) for u, q in zip(t, r)]
    g.tube('Stone', [(p[0], h, p[1]) for p, h in zip(Q, y)], list(r * .86), 10, **k)
    vor, g.grp = g.grp, 'nah'
    rng = np.random.default_rng(5)
    for i in range(1, n - 1):                            # Früchte und Blätter auf dem Strang
        for w0 in (-.9, -.1, .75):
            s, q = m - hb + 2 * hb * t[i] + rng.uniform(-.02, .02), r[i]
            b = q * rng.uniform(.34, .52)
            g.scheibe(w, s, y[i] + math.sin(w0) * q * .8, [(b, .05 + q * (.45 + .75 * math.cos(w0))), (b * .8, .05 + q * (.45 + .75 * math.cos(w0)) + b * .6), (0, .05 + q * (.45 + .75 * math.cos(w0)) + b * .95)], 7, **k)
    g.grp = vor
    T, A = (lambda a, b: (np.array([b[0] - a[0], 0, b[1] - a[1]]), None))(w.xz(m - .5, 0), w.xz(m + .5, 0))
    aus = np.array([-T[2], 0, T[0]])
    x, z = w.xz(m, .06)
    for a, l, b in ((-.66, .84, .22), (-.32, .66, .17), (0, .88, .24), (.32, .66, .17), (.66, .84, .22)):
        up = T * math.sin(a) + np.array([0, -math.cos(a), 0])
        g.leaf((x, 4.08, z), aus, up, l, b, .09, 'Stone', nu=5, nv=7, lobes=False, **k)
        if abs(a) != .32:                                # eingerolltes Bandende
            s = m + math.sin(a) * l * .95
            g.scheibe(w, s, 4.08 - math.cos(a) * l * .95, [(b * .50, 0), (b * .55, .07), (b * .40, .12), (b * .22, .09), (0, .13)], 12, sq=(1.0, .75), **k)
    g.scheibe(w, m, 4.06, [(.13, .05), (.14, .20), (.08, .26), (0, .27)], 12, sq=(1.2, .9), **k)


def vorbau(g):
    k = lambda a: dict(age=a, ash=0)
    links, rechts = zug(BUCHT[::-1], -1), zug(BUCHT[::-1], 1)
    B = links[:-1] + rechts[1:]
    w = Wand(B, True, .4)
    wv = Wand([P(-3.35, BW), P(3.35, BW)])
    # Bogenwand mit großen Quadern, unten dunkler
    g.rect(w, 0, w.L, LAN - 1.4, B0, 0, 'Stone', dy=2.0, age=.95, ash=1.0)
    # Schauwand
    g.rect(wv, 0, wv.L, LAN - .3, B0, 0, 'Stone', age=.90, ash=1.0)
    for a, b in ((P(-3.35, 2.2), P(-3.35, BW)), (P(3.35, BW), P(3.35, 2.2))):
        g.rect(Wand([a, b]), 0, .5, LAN - .3, B0, 0, 'Stone', **k(.8))
    m = wv.L / 2
    pf = [(m + x, .95, .10) for x in (-2.9, 2.9)]
    for s, b, v in pf:                                   # flache Ecklisenen
        g.box(wv, s - b / 2 + .02, s + b / 2 - .02, 2.2, B0, 0, .07, faces='flr', c=.02, **k(.80))
    Q = [P(-3.35, 2.45)] + kropf(wv, pf, -.0, wv.L) + [P(3.35, 2.45)]
    g.sweep('Stone', Q, [(.30, LAN - .2), (.30, 1.70), (.24, 1.77), (.16, 1.79)], **k(.95))
    g.sweep('Stone', Q, [(.17, 1.78), (.17, 2.10), (.15, 2.14), (.15, 2.26), (.09, 2.32), (0, 2.34)], **k(.40))
    for x in (-2.0, 2.0):
        blende(g, wv, m + x - .42, m + x + .42, 2.62, 4.30, 0, .05, .86)
    blende(g, wv, m - .92, m + .92, 2.55, 4.62, 0, .05, .72, .09)
    # Löwenkonsolen, Gehänge und Emblem der Künste
    for x, b in ((-1.22, .50), (1.22, .50)):
        s = m + x
        g.box(wv, s - b / 2, s + b / 2, 4.38, B0, 0, .32, faces='flrb', c=.03, **k(.93))
        konsole(g, wv, s, 3.78, 4.40, b * .8, .30, **k(.95))
        for a in np.linspace(-1.1, 1.1, 5):
            X = wv.xz(s, .10)
            Y = wv.xz(s + 1, .10)
            T = np.array([Y[0] - X[0], 0, Y[1] - X[1]])
            g.leaf((X[0], 3.98, X[1]), (-T[2], 0, T[0]), T * math.sin(a) + np.array([0, -math.cos(a), 0]), .30, .13, .06, 'Stone', nu=3, nv=5, lobes=False, **k(.95))
        X = wv.xz(s, .30)
        g.fig('loewe', X[0], 4.34, X[1], wv.yaw(s), .50, 'Patina')
        for e in (-1, 1):
            X = wv.xz(s + e * (b / 2 + .14), .10)
            g.fig('maske', X[0], 4.30, X[1], wv.yaw(s), .42, 'Patina')
    gehaenge(g, wv, m, .96)
    # Bandgesims läuft über Wölbung, Schauwand und die geraden Mauern
    band = [(0, B0 - .02), (.05, B0), (.13, B0 + .05), (.16, B0 + .14), (.15, B0 + .25), (.09, B0 + .32), (0, B1 + .005)]
    g.sweep('Stone', B, band, **k(.96))
    g.sweep('Stone', [P(-3.35, 2.2)] + kropf(wv, [(m, 1.95 * 2, .06)], 0, wv.L) + [P(3.35, 2.2)], [(a + .06 if a > 0 else -.3, b) for a, b in band], **k(.97))
    # Brüstungswand der Mitte: Pfeiler, Tafeln, Gesims, Segmentgiebel; Vorder- und Terrassenseite gleich
    T = .62
    wr = Wand([P(3.32, BW - T), P(-3.32, BW - T)])
    wf = Wand([P(-3.32, BW), P(3.32, BW)])
    for v, unten in ((wf, B1 - .02), (wr, TER - .1)):
        m = v.L / 2
        g.rect(v, 0, v.L, unten, 6.24, 0, 'Stone', **k(.30))
        for x in (-3.03, 3.03):
            g.box(v, m + x - .29, m + x + .29, unten, 6.24, 0, .07, faces='flr', c=.015, **k(.22))
            g.box(v, m + x - .29, m + x + .29, 6.02, 6.22, 0, .09, faces='flrtb', c=.02, **k(.80))
        for x in (-1.18, 1.18):
            g.box(v, m + x - .30, m + x + .30, unten, 6.24, 0, .10, faces='flr', c=.015, **k(.26))
            g.box(v, m + x - .30, m + x + .30, 6.02, 6.22, 0, .12, faces='flrtb', c=.02, **k(.82))
        for x in (-2.05, 2.05):
            g.box(v, m + x - .33, m + x + .33, 5.36, 5.92, 0, .035, c=.012, **k(.62))
            blende(g, v, m + x - .42, m + x + .42, 5.28, 6.0, 0, .05, .34, .06)
        g.box(v, m - .72, m + .72, 5.55, 6.14, 0, .12, c=.03, **k(.68))
        blende(g, v, m - .78, m + .78, 5.48, 6.20, .02, .12, .40, .08)
        for x in (-.55, .55):
            konsole(g, v, m + x, 5.30, 5.49, .22, .14, **k(.88))
        X = v.xz(m, .12)
        g.fig('maske', X[0], 5.40, X[1], v.yaw(m), .34, 'Patina')
        # Bogenfeld
        HW, ST, y0 = 1.52, .80, CAP + .01
        R = (HW ** 2 + ST ** 2) / (2 * ST)
        bo = [(m + x, y0 + ST - R + math.sqrt(R * R - x * x)) for x in np.linspace(-HW, HW, 21)]
        F = [(m - HW, y0 - .05)] + [(x, y - .12) for x, y in bo[1:-1]] + [(m + HW, y0 - .05)]
        A, N = v.map(np.array([p[0] for p in F]), np.array([p[1] for p in F]), np.full(len(F), .02), np.repeat([[0, 0, 1.0]], len(F), 0))
        g.add('Stone', A, N, np.array(F), [(0, i, i + 1) for i in range(1, len(F) - 1)], **k(.30))
        g.sweep('Stone', bo, [(-.20, .0), (-.20, .08), (-.14, .10), (-.12, .20), (-.04, .24), (0, .24), (.02, .20), (.02, -T / 2)], w=v, plane='v', caps=True, **k(.96))
        X = v.xz(m, .16)
        g.fig('kopfaufsatz', X[0], y0 + ST - .42, X[1], v.yaw(m), .92, 'Patina')
        if v is wr:                                      # Steinbank auf der Terrassenseite
            g.box(v, m - 2.5, m + 2.5, TER + .36, TER + .47, .02, .52, c=.03, **k(.75))
            for x in (-2.2, -.75, .75, 2.2):
                g.box(v, m + x - .14, m + x + .14, TER, TER + .37, .04, .44, c=.02, **k(.8))
    ring = [P(-3.32, BW - T), P(-3.32, BW), P(3.32, BW), P(3.32, BW - T)]
    kp = [P(-3.32, BW - T)] + kropf(wf, [(.29, .58, .07), (2.14, .60, .10), (4.50, .60, .10), (6.35, .58, .07)], 0, wf.L) + kropf(wr, [(.29, .58, .07), (2.14, .60, .10), (4.50, .60, .10), (6.35, .58, .07)], 0, wr.L)[:-1]
    g.sweep('Stone', um(kp), [(0, 6.22), (.03, 6.24), (.05, 6.30), (.14, 6.37), (.17, 6.42), (.16, 6.48), (.10, CAP), (-.33, CAP + .02)], closed=True, **k(.90))
    for u in (Wand([P(-3.32, BW - T), P(-3.32, BW)]), Wand([P(3.32, BW), P(3.32, BW - T)])):
        g.rect(u, 0, u.L, TER - .1, 6.24, 0, 'Stone', **k(.35))
    for x in (-3.03, 3.03):                              # Kugelknäufe
        c = P(x, BW - T / 2)
        s = um([P(x - .27, BW - T / 2 - .27), P(x - .27, BW - T / 2 + .27), P(x + .27, BW - T / 2 + .27), P(x + .27, BW - T / 2 - .27)])
        g.sweep('Stone', s, [(0, CAP), (0, CAP + .10), (-.05, CAP + .16), (-.12, CAP + .19)], closed=True, **k(.9))
        g.lathe('Stone', c, [(.17, CAP + .17), (.13, CAP + .26), (.15, CAP + .31), (.12, CAP + .34), (.24, CAP + .44), (.30, CAP + .55), (.30, CAP + .64), (.24, CAP + .77), (.13, CAP + .87), (.05, CAP + .92), (0, CAP + .93)], 20, **k(.97))
    g.kol(ring, TER - 1, CAP + .3)
    # Balustraden auf der Wölbung mit Endpfosten an den Treppenmündungen
    for q in (-1, 1):
        K = BUCHT[BUCHT[:, 0] >= 3.0]
        K = np.concatenate([[[3.34, BUCHT[np.searchsorted(BUCHT[:, 0], 3.34), 1]]], K[K[:, 0] > 3.36]])
        v = Wand(zug(K[::-1], q), True, .35)
        e = (.02, v.L - .50) if q > 0 else (.50, v.L - .02)
        docken(g, v, e[0], e[1], B1, RAIL, -.20)
        s = v.L - .25 if q > 0 else .25
        g.sweep('Stone', um([v.xz(s - .26, -.46), v.xz(s - .26, .06), v.xz(s + .26, .06), v.xz(s + .26, -.46)]), [(.02, TER - .1), (.02, B1 + .16), (0, B1 + .18), (0, RAIL - .14), (.05, RAIL - .08), (.06, RAIL + .02), (.02, RAIL + .05), (-.24, RAIL + .06)], closed=True, **k(.72))
        # Treppenwange an der Wölbung, folgt der Stufenlinie
        I = zug(INNEN, q)
        u = Wand(I, True, .4)
        t_ = lambda s: float(np.clip(s / u.L if q < 0 else 1 - s / u.L, 0, 1))
        loft(g, 'Stone', I, lambda s, x, z: [(.13, boden(t_(s)) - .4), (.13, boden(t_(s)) + .40), (.10, boden(t_(s)) + .44), (0, boden(t_(s)) + .46)], 3.0, age=.88, ash=0)
        blende(g, w, *((1.35, 2.75) if q < 0 else (w.L - 2.75, w.L - 1.35)), 4.05, 4.62, 0, .05, .8)
    g.kol([P(a, b) for a, b in BUCHT * [-1, 1]] + [P(a, b) for a, b in BUCHT[::-1]], LAN - 1, B1)
    for q in (-1, 1):
        for a, b in zip(BUCHT[1:], BUCHT[2:]):
            if a[0] > 3.2:
                a_, b_ = P(a[0] * q, a[1]), P(b[0] * q, b[1])
                g.col += quad((a_[0], B1, a_[1]), (b_[0], B1, b_[1]), (b_[0], RAIL, b_[1]), (a_[0], RAIL, a_[1]))


def docken(g, w, s0, s1, y0, y1, d, alt=.60, step=.335):
    """Balustrade auf gekrümmter Mauer: Sockelplatte, Docken, Handlauf"""
    k = lambda a: dict(age=a, ash=0)
    L = w.teil(s0, s1)
    g.sweep('Stone', L, [(d + .19, y0 - .02), (d + .19, y0 + .10), (d + .16, y0 + .13), (d + .15, y0 + .17), (d - .15, y0 + .17), (d - .16, y0 + .13), (d - .19, y0 + .10), (d - .19, TER - .1)], **k(alt))
    H = y1
    g.sweep('Stone', L, [(d - .14, H - .19), (d + .14, H - .19), (d + .17, H - .15), (d + .21, H - .13), (d + .23, H - .07), (d + .21, H - .01), (d + .15, H), (d - .15, H), (d - .21, H - .01), (d - .23, H - .07), (d - .21, H - .13), (d - .17, H - .15), (d - .14, H - .19)], **k(alt - .1))
    if lmlib.FLACH:
        return fuellband(g, w, s0, s1, y0 + .16, H - .18, d, age=alt + .1, ash=0)
    n = max(1, int((s1 - s0) / step))
    for i in range(n):
        x, z = w.xz(s0 + (s1 - s0) * (i + .5) / n, d)
        g.baluster(x, z, y0 + .16, H - .18 - y0 - .16 + .01, .108, 8, age=alt + .25 * ((i * 5) % 7) / 7, ash=0)


# ---------------------------------------------------------------- gerade Mauern bis zu den Nachbarbauten
def fluegel(g):
    k = lambda a: dict(age=a, ash=0)
    for a, b, frei in ((AL, -9.15, 'l'), (9.15, AR, 'r')):
        w = Wand([P(a, 0), P(b, 0)])
        L = w.L
        g.rect(w, 0, L, .9, B0, 0, 'Stone', dy=2.0, age=.95, ash=1.0)
        g.sweep('Stone', w.teil(0, L), [(.20, FUSS - .6), (.20, .80), (.16, .86), (0, .89)], age=.95, ash=1.0)
        g.sweep('Stone', w.teil(0, L), [(0, .86), (.10, .88), (.10, 1.32), (0, 1.37)], **k(.86))
        g.sweep('Stone', w.teil(0, L), [(0, B0 - .02), (.05, B0), (.13, B0 + .05), (.16, B0 + .14), (.15, B0 + .25), (.09, B0 + .32), (0, B1 + .005), (-.42, B1 + .005)], caps=True, **k(.96))
        fr = (.5, L - .9) if frei == 'l' else (.9, L - .5)
        n = 2
        for i in range(n):
            s0, s1 = fr[0] + (fr[1] - fr[0]) * i / n + .25, fr[0] + (fr[1] - fr[0]) * (i + 1) / n - .25
            blende(g, w, s0, s1, 1.75, 4.40, 0, .07, .86, .12)
        # Balustrade mit Zwischenpostamenten
        S = np.linspace(0, L, 4)
        for i, s in enumerate(S):
            if 0 < i < 3:
                g.pfosten(w, s, .50, B1, RAIL - B1 + .05, .46, -.20, **k(.85))
        for s0, s1 in zip(S, S[1:]):
            docken(g, w, max(.0, s0 + .25 * (s0 > 0)), s1 - .25 * (s1 < L), B1, RAIL, -.20, .86)
        # Sockel des Geländers bis auf die Terrasse, Eckpfosten an der Treppenmündung
        g.rect(Wand([P(b, -.40), P(a, -.40)]), 0, L, TER - .1, B1, 0, 'Stone', **k(.8))
        c = -9.45 if frei == 'l' else 9.45
        R = um([P(c - .32, -.42), P(c - .32, .40), P(c + .32, .40), P(c + .32, -.42)])
        g.sweep('Stone', R, [(.03, TER - 1.2), (.03, B1 + .14), (0, B1 + .18), (0, RAIL - .16), (.05, RAIL - .10), (.07, RAIL + .02), (.05, RAIL + .08), (-.30, RAIL + .14)], closed=True, **k(.70))
        g.kol(R, TER - 1, RAIL)
        g.kol([w.xz(0, -.4), w.xz(0, .2), w.xz(L, .2), w.xz(L, -.4)], FUSS - 1, RAIL)


# ---------------------------------------------------------------- Terrassenboden mit Mosaikpflaster und Denkmal
def platz(g):
    y = TER - .028                                       # der Platz draußen liegt auf 4,67: Belag schließt fast bündig an
    kreis = lambda r, n=48: [P(SA[0] + r * math.sin(t), SA[1] + r * math.cos(t)) for t in np.linspace(0, math.tau, n + 1)[:-1]]
    B = [(-6.27, -.12)] + [tuple(p) for p in (BUCHT * [-1, 1])[::-1][1:]] + [tuple(p) for p in BUCHT[:-1]] + [(6.27, -.12)]
    w0 = math.asin(1.1 / 8.4)
    BOGEN = [(SA[0] + 8.4 * math.cos(t), SA[1] - 8.4 * math.sin(t)) for t in np.linspace(w0, math.pi - w0, 33)]
    U = [(AL, .1), (-9.15, .1), (-9.15, -.12)] + B + [(9.15, -.12), (9.15, .1), (AR, .1), (AR, -4.2)] + BOGEN + [(AL, -4.2)]
    ring = [P(a, b) for a, b in U]
    g.sweep('Granit', [P(AR, -4.2)] + [P(a, b) for a, b in BOGEN] + [P(AL, -4.2)], [(.02, TER - .2), (.02, y + .012), (-.16, y + .012), (-.16, y - .02)], age=.5, ash=1.0)
    deck(g, 'Pflaster', ring, y, [kreis(5.25)], age=.45)
    for r0, r1, m, a in ((5.25, 4.85, 'Granit', .5), (4.85, 3.35, 'Pflaster', .25), (3.35, 3.05, 'Granit', .5), (3.05, 0, 'Pflaster', .55)):
        n = 48
        A, I = kreis(r0), kreis(max(r1, .01))
        for i in range(n):
            j = (i + 1) % n
            g.poly(m, [(p[0], y, p[1]) for p in (A[i], A[j], I[j], I[i])], n=(0, 1, 0), age=a, ash=1.0)
    g.col += [(p[0], TER, p[1]) for t in dreiecke(ring) for p in t]


def dreiecke(ring):
    return [[ring[i] for i in t] for t in ear_clip(np.array(ring, float))]


def denkmal(g):
    k = lambda a: dict(age=a, ash=0)
    q = lambda h: um([P(SA[0] - h, SA[1] - h), P(SA[0] - h, SA[1] + h), P(SA[0] + h, SA[1] + h), P(SA[0] + h, SA[1] - h)])
    m = 'GranitRot'
    y = TER
    g.sweep(m, q(1.55), [(0, y - .2), (0, y + .25), (-.02, y + .27), (-.5, y + .275)], closed=True, **k(.7))
    g.sweep(m, q(1.12), [(0, y + .26), (0, y + .53), (-.02, y + .55), (-.5, y + .555)], closed=True, **k(.7))
    g.sweep(m, q(.80), [(0, y + .54), (0, y + 1.12), (-.02, y + 1.14), (-.02, y + 1.20), (-.07, y + 1.24), (-.05, y + 1.28), (-.10, y + 1.35), (-.17, y + 1.38), (-.18, y + 1.42), (-.235, y + 2.70), (-.22, y + 2.74), (-.22, y + 2.80), (-.12, y + 2.90), (-.05, y + 2.94), (-.05, y + 3.06), (-.09, y + 3.09), (-.16, y + 3.12), (-.18, y + 3.20), (-.78, y + 3.21)], closed=True, **k(.55))
    v = Wand([P(SA[0] + .62, SA[1] - .60), P(SA[0] - .62, SA[1] - .60)])
    g.box(v, v.L / 2 - .40, v.L / 2 + .40, y + 2.05, y + 2.42, -.05, .03, 'Bronze', c=.02, **k(.8))
    schrift(g, v, v.L / 2, y + 2.275, .085, 'GOTTFRIED', .034, 'Bronze', dick=.18, alt=.1)
    schrift(g, v, v.L / 2, y + 2.10, .125, 'SEMPER', .034, 'Bronze', dick=.20, alt=.1)
    x, z = P(SA[0] + .05, SA[1] - .05)
    g.fig('semper', x, y + 3.20, z, v.yaw(v.L / 2), 2.85, 'Bronze')
    g.kol(q(1.55), y - .1, y + .3)
    g.kol(q(.80), y, y + 5.8)


def bau():
    g = Geo()
    laeufe(g)
    for q in (-1, 1):
        wange(g, q)
        pfeiler(g, q)
    vorbau(g)
    fluegel(g)
    platz(g)
    denkmal(g)
    # Zwickel zwischen Brüstungsende und Ecke des Albertinums
    platte(g, [(x - OX, z - OZ) for x, z in ((972.2, -223.5), (974.6, -225.8), (976.6, -223.2), (974.5, -221.4))], TER + .01)
    return g


def strahler():
    return [((*P(a, b)[:1], .3, P(a, b)[1]), 260.0) for a, b in ((-7, 10), (7, 10))]
