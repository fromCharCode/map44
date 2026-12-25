"""Brühlscher Garten: Delphinbrunnen mit Futtermauer, Freitreppen und Rokokogittern, zwei Sphingengruppen vom Belvedere,
Denkmal für Caspar David Friedrich (Stahl, 1990) und Böttger-Stele.

Brunnenlage aus der Karte, Gliederung und Höhen aus Frontal- und Schrägaufnahmen. Örtliches System des Brunnens: u entlang
der Mauer nach Süden, b nach vorn auf den Weg.
"""
import math
import numpy as np
import lmlib
import gelaende
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import *

OX, OZ = 1020.0, -262.0
INFO = {"file": "bruehlgarten.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 6.0, "zelle": 24.0, "boden": 4.6,
        "notes": "Delphinbrunnen, Sphingen, C.-D.-Friedrich-Denkmal und Böttger-Stele im Brühlschen Garten; Lage OSM, Gliederung aus Fotos."}
O_ = np.array([993.6 - OX, -277.17 - OZ])
U_ = np.array([-.123, .9924])
N_ = np.array([-.9924, -.123])
BO, WA, KR = 4.74, 4.98, 7.20                            # Weg, Wasserspiegel, Mauerkrone
FELD = None                                              # Geländefenster, erst beim Bau gelesen
SPH = ((1056.8, -274.6, 'sphinx_a'), (1056.8, -261.8, 'sphinx_b'))
CDF = (985.5, -236.5)
STELE = (1087.4, -270.5)


def P(u, b):
    q = O_ + U_ * u + N_ * b
    return float(q[0]), float(q[1])


_w = lambda u, b, y: (P(u, b)[0] + OX, y, P(u, b)[1] + OZ)
ANSICHTEN = {
    'front': (_w(0, 17, 6.4), _w(0, 0, 6.6), 52, (235, 40)), 'schraeg': (_w(-8.6, 6.8, 7.4), _w(1, 0, 6.2), 62, (235, 40)), 'schale': (_w(-3.6, 5.2, 7.3), _w(0, -.4, 7.2), 44, (235, 40)),
    'treppe': (_w(9.2, 11.5, 6.3), _w(8.6, 1, 6.3), 52, (235, 40)), 'hinten': (_w(-6, -6.5, 8.8), _w(1, 1, 6.4), 60, (60, 45)),
    'sphinx_a': ((1050.0, 8.8, -279.0), (1056.8, 9.6, -274.6), 50, (235, 40)), 'sphinx_b': ((1050.3, 8.8, -257.0), (1056.8, 9.6, -261.8), 50, (235, 40)),
    'cdf': ((979.5, 6.4, -231.0), (985.5, 6.3, -236.5), 48, (235, 40)), 'stele': ((1090.6, 6.4, -268.2), (1087.4, 6.3, -270.5), 46, (60, 40)),
}


def um(R):
    return R if flaeche2(R) < 0 else R[::-1]


# ---------------------------------------------------------------- Rokokogitter
def spirale(cx, cy, r0, r1, a0, a1, n=13):
    t = np.linspace(0, 1, n)
    a, r = a0 + (a1 - a0) * t, r0 * (r1 / r0) ** t
    return [(cx + q * math.cos(w), cy + q * math.sin(w)) for q, w in zip(r, a)]


def _muster():
    """Kurven eines Gitterfelds in Einheiten (Länge -1..1, Höhe 0..1), rechte Hälfte; wird gespiegelt"""
    K = []
    # großer C-Schwung vom Fuß der Mitte nach außen und oben, beide Enden eingerollt
    K.append(spirale(.17, .20, .10, .025, -.6, 4.8)[::-1] + [(.30, .07), (.48, .08), (.64, .20), (.72, .40), (.70, .62)] + spirale(.57, .72, .13, .03, -.3, 5.2))
    # S-Schwung am Feldrand
    K.append(spirale(.86, .17, .10, .025, 3.6, 9.0)[::-1] + [(.78, .30), (.84, .48), (.93, .62)] + spirale(.86, .78, .09, .025, -.4, 4.9))
    # Glockenlinien der Mitte mit Knospe
    K.append([(.04, .04), (.10, .22), (.24, .44), (.30, .64)] + spirale(.21, .74, .095, .025, -.5, 5.0))
    K.append([(.0, .24), (.07, .42), (.05, .60), (.0, .74)])
    K.append([(.02, .76), (.10, .88), (.0, .97)])
    # Blattspitzen auf den Schwüngen
    K.append([(.50, .09), (.44, .24), (.34, .30), (.42, .18), (.36, .12)])
    K.append([(.70, .52), (.60, .46), (.50, .50), (.60, .54), (.69, .60)])
    K.append([(.36, .62), (.42, .84), (.52, .97), (.64, .95), (.74, .90), (.76, .72)])
    return K


MUSTER = _muster()


def gitterfeld_(g, a, b, ho=.86, r=.0105):
    """ein Feld zwischen zwei Fußpunkten (auch steigend), mit Doppelholm, Fußleiste und geschmiedetem Rankenwerk"""
    a, b = np.array(a, float), np.array(b, float)
    L = math.hypot(b[0] - a[0], b[2] - a[2])
    e = np.array([0, 1.0, 0])
    balken(g, a + e * ho, b + e * ho, .055, .026)
    balken(g, a + e * (ho - .085), b + e * (ho - .085), .026, .018)
    balken(g, a + e * .07, b + e * .07, .028, .020)
    for p in (a, b):
        balken_h(g, p, ho + .01, .036)
    vor, g.grp = g.grp, 'nah'
    n = max(1, int(round(L / 2.1)))
    hh = ho - .085 - .07
    for i in range(n):
        for s in (-1, 1):
            for k in MUSTER if L / n > 1.0 else MUSTER[2:5] + [MUSTER[1]]:
                Q = []
                for x, y in k:
                    f = (i + .5 + s * x * .5 * .97) / n
                    Q.append(a + (b - a) * f + e * (.07 + hh * min(max(y, .0), 1.0)))
                g.tube('Eisen', Q, r, 4, **N0)
        for j in range(3):                               # Ringe im Doppelholm
            m = a + (b - a) * (i + (j + .5) / 3) / n + e * (ho - .043)
            t = (b - a) / np.linalg.norm(b - a)
            g.tube('Eisen', [m + (t * math.cos(x) + e * math.sin(x)) * .030 for x in np.linspace(0, math.tau, 8)], .006, 4, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Delphinbrunnen
NI, TI = 4.12, 2.25                                      # halbe Breite und Tiefe der Nische
RN = (NI ** 2 + TI ** 2) / (2 * TI)
WN = math.asin(NI / RN)


def nische_(f):
    """Punkt der Nischenwand, f von -1 bis 1"""
    a = f * WN
    return RN * math.sin(a), -(RN * math.cos(a) - (RN - TI))


def wandfeld(g, w, s0, s1, y0, y1, alt=.62):
    R = um([(s0, y0), (s1, y0), (s1, y1), (s0, y1)])
    g.sweep('Stone', R, [(-.09, 0), (-.09, .045), (-.05, .06), (-.02, .04), (0, .01), (0, 0)], w=w, plane='v', closed=True, age=alt * .7, ash=0)
    g.rect(w, s0, s1, y0, y1, .004, 'Stone', age=alt + .25, ash=0)


def rasenband(g, Z, seite, d0, d1, hoehe, nd=7):
    """Rasen vom Mauerkopf bis ins gewachsene Gelände. Der äußere Rand taucht überall knapp unter das Höhenraster,
    sonst schneidet eine ebene Fläche das wellige Gelände in Zacken"""
    global FELD
    if FELD is None:
        FELD = gelaende.Feld(970, -300, 1015, -255)
    w = Wand(Z, True, .4)
    S = np.linspace(0, w.L, max(3, int(w.L / .35)) + 1)
    D = np.linspace(d0, d1, nd)
    V = np.zeros((len(S), nd, 3))
    K = np.array([w.xz(s) for s in np.linspace(0, w.L - 1e-6, 160)])
    for i, s in enumerate(S):
        s = min(s, w.L - 1e-6)
        for k, d in enumerate(D):
            x, z = w.xz(s, seite * d)
            r = np.hypot(*(K - (x, z)).T)
            if k == 0 or (k == nd - 1 and r.min() > .9 * abs(d1)):
                V[i, k] = (x, FELD(x + OX, z + OZ) - .07 if k else hoehe(*w.xz(s)), z)
                continue
            # Höhe nur aus dem Ort bestimmt: An einspringenden Ecken überlappen sich die Streifen, dort klafften sonst Schlitze
            a, f = hoehe(*K[r.argmin()]), min(1.0, r.min() / abs(d1))
            b = max(FELD(x + OX + p, z + OZ + q) for p in (-.3, 0, .3) for q in (-.3, 0, .3))
            V[i, k] = (x, max(a + (max(b, a - .25) - a) * f * f * (3 - 2 * f), b + .02), z)
    N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
    if N[..., 1].mean() < 0:
        N = -N
    g.grid('Rasen', V, N, V[..., [0, 2]], age=.5, ash=0)


def brunnenmauer(g):
    k = lambda a: dict(age=a, ash=0)
    n = 22
    NW = [P(*nische_(f)) for f in np.linspace(-1, 1, n + 1)]
    L = [P(-7.5, 0), P(-NI, 0)] + NW[1:-1] + [P(NI, 0), P(7.5, 0)]
    w = Wand(L, True, .4)
    g.rect(w, 0, w.L, BO - .5, KR - .16, 0, 'Stone', age=.40, ash=1.0)
    g.sweep('Stone', L, [(.06, BO - .5), (.06, WA + .55), (.03, WA + .60), (0, WA + .61)], **k(.35))
    g.sweep('Stone', L, [(0, KR - .22), (.03, KR - .20), (.06, KR - .14), (.12, KR - .11), (.13, KR - .02), (.10, KR), (-.42, KR + .01), (-.42, KR - .4)], **k(.60))
    # Rasenstreifen dahinter: dort fällt das Höhenraster schon auf den Beckengrund ab
    rasenband(g, L, -1, .38, 3.1, lambda x, z: KR - .05)
    # Lisenen mit verkröpftem Abdeckprofil, dazwischen vertiefte Felder
    ln = 7.5 - NI
    bl = w.L - 2 * ln
    PF = [ln - .30, ln + .36, ln + bl * .285, ln + bl * .715, w.L - ln - .36, w.L - ln + .30]
    for s in PF:
        b = .58 if s in (PF[0], PF[-1]) else .40
        if s in (PF[1], PF[-2]):
            continue
        g.box(w, s - b / 2, s + b / 2, BO - .4, KR - .15, 0, .09, faces='flr', c=.015, **k(.16))
        Q = w.teil(s - b / 2 - .03, s + b / 2 + .03, .10)
        g.sweep('Stone', Q, [(0, KR - .22), (.03, KR - .20), (.06, KR - .14), (.12, KR - .11), (.13, KR - .02), (.10, KR + .015), (-.45, KR + .02)], caps=True, **k(.5))
    for s0, s1 in ((.35, ln - .75), (ln + .15, PF[2] - .32), (PF[2] + .32, ln + bl * .5 - .9), (ln + bl * .5 + .9, PF[3] - .32), (PF[3] + .32, w.L - ln - .15), (w.L - ln + .75, w.L - .35)):
        wandfeld(g, w, s0, s1, WA + .72, KR - .42)
    X = [P(-7.5, 0), P(-NI, 0)] + NW[1:-1:3] + [P(NI, 0), P(7.5, 0)]
    for a, b in zip(X, X[1:]):
        g.col += quad((a[0], BO - 1, a[1]), (b[0], BO - 1, b[1]), (b[0], KR + .9, b[1]), (a[0], KR + .9, a[1]))
    # Gitter auf der Mauer
    v = Wand([P(-7.5, -.18), P(-NI + .1, -.18)] + [P(nische_(f)[0] * 1.03, nische_(f)[1] - .18) for f in np.linspace(-.9, .9, 9)] + [P(NI - .1, -.18), P(7.5, -.18)])
    S = [0.0] + list(v.c[1:-1]) + [v.L]
    zu = [S[0], S[1]] + [S[i] for i in range(3, len(S) - 2, 2)] + [S[-2], S[-1]]
    zu = sorted(set(zu))
    for a, b in zip(zu, zu[1:]):
        p, q = v.xz(min(a, v.L - 1e-6)), v.xz(min(b, v.L - 1e-6))
        gitterfeld_(g, (p[0], KR + .015, p[1]), (q[0], KR + .015, q[1]))


STUFEN = [(-.55 + .335 * i, KR - .02 - .152 * (i + 1)) for i in range(7)]
B_POD = STUFEN[-1][0]
STUFEN += [(B_POD + 1.55 + .335 * i, KR - .02 - .152 * (i + 8)) for i in range(8)]
YT = lambda b: float(np.interp(b, [-.6, -.55, B_POD + .30, B_POD + 1.40, STUFEN[-1][0] + .20, 7.4], [KR, KR, STUFEN[6][1] + .02, STUFEN[6][1] + .02, BO + .10, BO + .10]))


def treppen(g):
    rng = np.random.default_rng(8)
    B1 = STUFEN[-1][0] + .30                             # Mauerkopf am Fuß der Treppe
    for q in (-1, 1):
        t = -N_                                          # steigt von vorn nach hinten
        n = U_ * q
        for i, (b, y) in enumerate(STUFEN):
            tr = .36 if i != 6 else 1.56
            pv = np.array(P(0, b + (.335 if i != 6 else 1.55)))
            blockstufe(g, pv, t, n, 7.68, 10.55, y, .152 if i < len(STUFEN) - 1 else .36, tr, rng, alt=.42, laenge=2.9)
        platte(g, [P(7.2 * q, -.45), P(12.6 * q, -.45), P(12.6 * q, -3.3), P(7.2 * q, -3.3)], KR - .012)
        # Schräge für die Begehung
        for b0, y0, b1, y1 in ((-.6, KR, B_POD + .30, STUFEN[6][1]), (B_POD + .30, STUFEN[6][1], B_POD + 1.55, STUFEN[6][1]), (B_POD + 1.55, STUFEN[6][1], B1 + .1, BO)):
            a, b_, c, d = P(7.6 * q, b0), P(10.6 * q, b0), P(10.6 * q, b1), P(7.6 * q, b1)
            g.col += quad((a[0], y0, a[1]), (b_[0], y0, b_[1]), (c[0], y1, c[1]), (d[0], y1, d[1]))
        # Wangenmauer zum Becken und niedrige Außenwange
        kn = [-.10, B_POD + .30, B_POD + 1.40, B1 - .1, B1 + .55]
        for u, tief, innen in ((7.5, BO - .5, -1), (10.72, BO - .3, 1)):
            Z = [P(u * q, b) for b in kn]
            # Blickrichtung: Becken- bzw. Gartenseite liegt links der Laufrichtung
            tt = np.array(Z[1]) - np.array(Z[0])
            aus = U_ * q * innen
            if (-tt[1] * aus[0] + tt[0] * aus[1]) < 0:
                Z = Z[::-1]
            by = lambda x, z: YT(float((np.array([x, z]) - O_) @ N_))
            loft(g, 'Stone', Z, lambda s, x, z: [(0, tief), (0, by(x, z) - .06)], .8, age=.45, ash=1.0)
            loft(g, 'Stone', Z, lambda s, x, z: [(0, by(x, z) - .10), (.04, by(x, z) - .08), (.06, by(x, z) - .02), (.06, by(x, z) + .08), (.03, by(x, z) + .11), (-.24, by(x, z) + .11), (-.26, by(x, z) + .08), (-.26, by(x, z) - .4)], .8, age=.55, ash=0)
            if innen > 0:
                rasenband(g, Z, 1, -.04, 2.2, lambda x, z: by(x, z) - .06)
            e = P(u * q, kn[-1])
            v = Wand([P(u * q - .26, kn[-1] + .0), P(u * q + .26, kn[-1] + .0)])
            g.box(v, 0, .52, BO - .3, BO + .21, -.3, .02, faces='flrt', c=.02, age=.5, ash=0)
            F = [(u * q - innen * q * .12, b) for b in kn]
            for (ua, a), (ub, b) in zip(F, F[1:]):
                p, r = P(ua, a), P(ub, b)
                gitterfeld_(g, (p[0], YT(a) + .11, p[1]), (r[0], YT(b) + .11, r[1]), .84)
                g.col += quad((p[0], YT(a) - .5, p[1]), (r[0], YT(b) - .5, r[1]), (r[0], YT(b) + .95, r[1]), (p[0], YT(a) + .95, p[1]))
            vor, g.grp = g.grp, 'nah'                    # ausschwingendes Gitterende
            c = np.array([*P(F[-1][0], kn[-1]), 0])
            Q = [(kn[-1] + x, BO + .11 + y) for x, y in [(0, .84), (.10, .80), (.13, .62), (.12, .45), (.20, .28), (.26, .16)] + spirale(.20, .10, .065, .02, .3, -4.6, 9)]
            g.tube('Eisen', [(P(F[-1][0], b)[0], y, P(F[-1][0], b)[1]) for b, y in Q], .015, 5, **N0)
            g.grp = vor


H_ = [(7.5, 5.7), (7.44, 6.4), (7.1, 7.0), (6.5, 7.28), (5.9, 7.22), (5.58, 6.98), (5.5, 6.78), (5.1, 6.74), (2.6, 6.74), (0, 6.74)]


def becken():
    """Umriss der Wasserfläche in Weltkoordinaten (ersetzt den Umriss der Karte)"""
    R = [(-u, b) for u, b in H_] + [(u, b) for u, b in H_[::-1]][1:] + [(7.5, 0), (NI, 0)] + [nische_(f) for f in np.linspace(.94, -.94, 15)] + [(-NI, 0), (-7.5, 0)]
    return [[round(P(u, b)[0] + OX, 2), round(P(u, b)[1] + OZ, 2)] for u, b in R]


def beckenrand(g):
    """gewulsteter Beckenrand mit geschweiftem Grundriss"""
    H = H_
    R = [(-u, b) for u, b in H] + [(u, b) for u, b in H[::-1]][1:]
    Z = weich([P(u, b) for u, b in R], 2)
    g.sweep('Stone', Z, [(.10, BO - .4), (.10, BO + .20), (.17, BO + .24), (.20, BO + .31), (.17, BO + .38), (.06, BO + .43), (-.10, BO + .43), (-.20, BO + .38), (-.23, BO + .31), (-.20, BO + .24), (-.12, BO + .20), (-.12, BO - .4)], age=.78, ash=0)
    for a, b in zip(Z[::3], Z[3::3]):
        g.col += quad((a[0], BO - 1, a[1]), (b[0], BO - 1, b[1]), (b[0], BO + .43, b[1]), (a[0], BO + .43, a[1]))
    # niedriges Eisengitter vor dem Rasenstreifen
    G = [P(u, 8.0) for u in np.linspace(-7.4, 7.4, 10)]
    for a, b in zip(G, G[1:]):
        balken(g, (a[0], BO + .30, a[1]), (b[0], BO + .30, b[1]), .022, .022)
    for a in G:
        balken_h(g, (a[0], BO - .1, a[1]), .44, .026)


def geloch():
    """Ausschnitt im Gelände (Weltkoordinaten) für GELAENDE["loecher"]: bis unter den Beckenrand und .4 hinter die Mauerflucht"""
    R = [(-u, b) for u, b in H_] + [(u, b) for u, b in H_[::-1]][1:] + [(7.6, -.4), (NI + .2, -.4)] + [(a * 1.04, b - .4) for a, b in (nische_(f) for f in np.linspace(.9, -.9, 9))] + [(-NI - .2, -.4), (-7.6, -.4)]
    return [[round(P(u, b)[0] + OX, 2), round(P(u, b)[1] + OZ, 2)] for u, b in R]


def beckengrund(g):
    """eigener Boden: das Gelände des Spiels ist hier ausgeschnitten, weil es zur Mauer hin durch die Wasserfläche stieße"""
    R = [(-u, b) for u, b in H_] + [(u, b) for u, b in H_[::-1]][1:] + [(7.55, -.1), (NI, -.1)] + [(a, b - .1) for a, b in (nische_(f) for f in np.linspace(.94, -.94, 15))] + [(-NI, -.1), (-7.55, -.1)]
    deck(g, 'Stone', [P(u, b) for u, b in R], BO - .30, age=.80, ash=1.0)


def felsplatte(g, m, ea, eb, ec, la, lb, d, rng, alt):
    """gebrochene Platte: unregelmäßiger Umriss mit stumpfen Kanten; m, ea (Schichtlauf), eb (Tiefe), ec (Dicke) in (u, b, Höhe)"""
    K = 5 if lmlib.FLACH else 6 if lmlib.GROB else 10
    w = np.linspace(0, math.tau, K + 1)[:-1] + rng.uniform(-.22, .22, K)
    r = rng.uniform(.80, 1.08, K)
    f = lambda v: np.sign(v) * np.abs(v) ** .55
    A, B = la / 2 * f(np.cos(w)) * r, lb / 2 * f(np.sin(w)) * r
    R = []
    for e, h in ((1.0, -.5), (.95, .5)) if lmlib.GROB else ((.86, -.5), (1.0, -.22), (1.0, .24), (.88, .5)):
        q = m + np.outer(A * e, ea) + np.outer(B * e, eb) + np.outer(d * h + rng.normal(0, .05 * d, K), ec)
        R.append(np.array([(P(a, b)[0], y, P(a, b)[1]) for a, b, y in q]))
    mitte = np.mean(R, (0, 1))
    F = [[R[k][i], R[k][(i + 1) % K], R[k + 1][(i + 1) % K], R[k + 1][i]] for k in range(len(R) - 1) for i in range(K)]
    for X in (R[0], R[-1]):
        c = X.mean(0) + rng.normal(0, .12 * d, 3)
        F += [[X[i], X[(i + 1) % K], c] for i in range(K)]
    for q in F:
        n = np.cross(q[1] - q[0], q[-1] - q[0])
        n /= np.linalg.norm(n) + 1e-9
        if n @ (np.mean(q, 0) - mitte) < 0:
            q, n = q[::-1], -n
        g.poly('Fels', [tuple(x) for x in q], n=tuple(n), age=float(np.clip(alt + rng.uniform(-.16, .16) - .25 * n[1], 0, 1)), ash=0)


def fels(g, u, b, y, br, ho, ti, neig, rng, n=7, alt=.5):
    """Felsgruppe aus schräg anstehenden Schichten wie auf den Fotos: Platten im Winkel neig (Grad) nebeneinander gelehnt"""
    a = math.radians(neig)
    ea, ec, eb = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]), np.array([0, 1.0, 0])
    q = br * abs(math.sin(a)) + ho * abs(math.cos(a))        # Ausdehnung quer zur Schichtung
    for i in range(n):
        c = (i + .5) / n - .5
        d = q / n * rng.uniform(1.15, 1.5)
        la = (br * abs(math.cos(a)) + ho * abs(math.sin(a))) * math.sqrt(max(.12, 1 - (2 * c) ** 2 * .85)) * rng.uniform(.8, 1.08)
        m = np.array([u, b + rng.uniform(-.10, .10) * ti, y + ho * .26]) + ec * (c * q) + ea * rng.uniform(-.10, .10) * la
        v = rng.normal(0, .10)                               # die Schichten liegen nie ganz gleich
        e1, e3 = ea * math.cos(v) + ec * math.sin(v), ec * math.cos(v) - ea * math.sin(v)
        z = rng.normal(0, .12)
        felsplatte(g, m, e1 * math.cos(z) + eb * math.sin(z), eb * math.cos(z) - e1 * math.sin(z), e3, la, ti * rng.uniform(.62, 1.10) * (1 - .35 * abs(2 * c)), d, rng, alt)


def schale(g):
    """Muschelschale auf Felsen, darauf die Delphingruppe"""
    rng = np.random.default_rng(4)
    b0 = -.55
    # unter der Schale nasse, ockerfarbene Blöcke, daneben an der Mauer zwei trockene Gruppen mit steiler Schichtung
    for u, b, br, ho, ti, w, n, alt in ((-.62, b0 + .15, 1.35, .82, 1.3, 14, 4, .22), (.66, b0 + .10, 1.30, .86, 1.3, -11, 4, .26), (.05, b0 + .85, 1.7, .50, .9, 6, 3, .18), (-1.35, b0 - .1, 1.0, .62, 1.0, 38, 5, .40),
                                        (1.38, b0 - .1, 1.0, .60, 1.0, -34, 5, .42), (-2.92, nische_(-2.92 / NI)[1] + .45, 1.35, .56, .80, 47, 9, .66), (2.95, nische_(2.95 / NI)[1] + .45, 1.40, .52, .80, 146, 9, .70)):
        fels(g, u, b, WA, br, ho, ti, w, rng, n, alt)
    g.lathe('Fels', P(0, b0), [(1.0, WA - .3), (.92, WA + .35), (.78, WA + .72), (.88, WA + 1.0)], 14, age=.35, ash=0)
    n = 72
    th = np.linspace(0, math.tau, n + 1)
    fl = lambda a: .5 + .5 * np.cos(a * 9)
    # Umriss: vorn drei Überläufe mit Bleilippe, seitlich und hinten hochgezogener, gewellter Rand
    vorn = np.clip(np.cos(th), 0, 1)
    R = 1.78 * (1 + .035 * np.cos(9 * th)) * (1 - .10 * (np.cos(th) < 0) * np.abs(np.cos(th)))
    Y = WA + 1.34 + .10 * fl(th) * (1 - .6 * vorn) + .42 * np.clip(-np.cos(th) + .15, 0, 1) + .16 * np.exp(-((np.abs(np.sin(th)) - 1) / .18) ** 2)
    ov = np.maximum.reduce([np.exp(-((((th - c + math.pi) % math.tau) - math.pi) / .17) ** 4) for c in (0, .92, math.tau - .92)])
    Y = Y * (1 - ov) + (WA + 1.27) * ov
    prof = [(.34, .72, 0), (.55, .80, 0), (.80, .98, 0), (.95, 1.0, -.16), (1.0, 1.0, -.03), (1.02, 1.0, .02), (.985, 1.0, .03), (.94, 1.0, -.05), (.80, 1.0, -.20), (.45, .82, 0), (0, .80, 0)]
    V = np.zeros((n + 1, len(prof), 3))
    for j, (f, yf, dy) in enumerate(prof):
        rr = R * f
        y = WA + 1.32 * yf if yf < 1 else Y + dy
        for i in range(n + 1):
            x, z = P(rr[i] * math.sin(th[i]), b0 + rr[i] * math.cos(th[i]))
            V[i, j] = (x, y if np.isscalar(y) else y[i], z)
    gu, gv = np.gradient(V, axis=0), np.gradient(V, axis=1)
    N = np.cross(gu, gv)
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
    if N[0, 0, 1] > 0:
        N = -N
    UV = np.stack(np.meshgrid(th * 1.7, np.linspace(0, 2.4, len(prof)), indexing='ij'), -1)
    g.grid('Stone', V, N, UV, age=.62, ash=0)
    # Wasser in der Schale
    c = P(0, b0)
    pts = [P(1.62 * math.sin(a), b0 + 1.62 * math.cos(a)) for a in np.linspace(0, math.tau, 25)[:-1]]
    g.poly('Wasser', [(p[0], WA + 1.24, p[1]) for p in um(pts)], n=(0, 1, 0), **N0)
    # Bleilippen und Wasserschleier an den drei Überläufen
    for a in (0, .92, -.92):
        for s0, s1 in ((-.20, 0), (0, .20)):
            A, B = [P(1.80 * math.sin(a + s), b0 + 1.80 * math.cos(a + s)) for s in (s0, s1)]
            o = np.array(P(math.sin(a), math.cos(a))) - np.array(P(0, 0))
            nn = (o[0], 0, o[1])
            q = [(A[0], WA + 1.18, A[1]), (B[0], WA + 1.18, B[1]), (B[0], WA + 1.29, B[1]), (A[0], WA + 1.29, A[1])]
            g.poly('Zink', q if np.cross(np.array(q[1]) - q[0], np.array(q[3]) - q[0]) @ np.array(nn) > 0 else q[::-1], n=nn, **N0)
        for i in range(17):
            s = a + rng.uniform(-.19, .19)
            r1 = 1.83 + rng.uniform(0, .05)
            y1 = WA + rng.uniform(.0, .55)
            Q = [(*P(r * math.sin(s), b0 + r * math.cos(s)), y) for r, y in ((r1 - .03, WA + 1.27), (r1 + .02, WA + 1.10), (r1 + .06, (WA + 1.1 + y1) / 2), (r1 + .08, y1))]
            g.tube('Gischt', [(q[0], q[2], q[1]) for q in Q], [.004, .007, .006, .003], 4, **N0)
    Q = [(*P(rng.uniform(-.01, .01), b0 + b), y) for b, y in ((.42, WA + 2.10), (.62, WA + 2.05), (.80, WA + 1.75), (.92, WA + 1.25))]
    g.tube('Gischt', [(q[0], q[2], q[1]) for q in Q], [.03, .045, .04, .06], 7, **N0)
    # zwei Springstrahlen im Becken
    for u in (-5.2, 5.2):
        for r0, h in ((.0, 1.12), (.018, .96), (.028, .74), (.040, .50)):
            a = rng.uniform(0, math.tau)
            dx, db = r0 * math.cos(a), r0 * math.sin(a)
            Q = [(*P(u + dx * f, 3.3 + db * f), WA - .06 + h * f) for f in (0, .35, .7, 1.0)]
            g.tube('Gischt', [(q[0], q[2], q[1]) for q in Q], [.010, .015, .021, .009], 5, **N0)
        for i in range(26):                              # Tropfen der Krone, fallen im Bogen zurück
            a, r0, f = rng.uniform(0, math.tau), rng.uniform(.03, .16), rng.uniform(.1, 1.0)
            h = 1.12 * (1 - f ** 2) - .04
            c = P(u + r0 * f * math.cos(a), 3.3 + r0 * f * math.sin(a))
            g.tube('Gischt', [(c[0], WA + h, c[1]), (c[0], WA + h - .05, c[1])], [.006, .003], 3, **N0)
    x, z = P(0, b0 - .25)
    g.fig('delphinknabe', x, WA + 1.16, z, math.atan2(-N_[0], -N_[1]), 2.62, 'Stone')
    g.kol([P(1.7 * math.sin(a), b0 + 1.7 * math.cos(a)) for a in np.linspace(0, math.tau, 9)[:-1]], BO - .5, WA + 1.3)


# ---------------------------------------------------------------- Sphingen
def sphingen(g):
    for X, Z, name in SPH:
        c = np.array([X - OX, Z - OZ])
        y = 8.10 if name == 'sphinx_a' else 7.96
        hl, hb = 1.32, .66                               # Länge in Ostwestrichtung, Blick nach Westen
        q = lambda e, f=0: um([(c[0] - hl - e, c[1] - hb - e), (c[0] + hl + e, c[1] - hb - e), (c[0] + hl + e, c[1] + hb + e), (c[0] - hl - e, c[1] + hb + e)])
        k = lambda a: dict(age=a, ash=0)
        g.sweep('Stone', q(0), [(.12, y - .4), (.12, y + .28), (.10, y + .30)], closed=True, **k(.95))
        g.sweep('Stone', q(0), [(.09, y + .28), (.09, y + .55), (.05, y + .60), (.03, y + .66), (-.05, y + .68)], closed=True, **k(.34))
        R = q(-.05)
        for i in range(4):
            w = Wand([R[i], R[(i + 1) % 4]])
            L = w.L
            g.rect(w, 0, L, y + .62, y + 3.0, 0, 'Bossen', age=.62, ash=1.0)
            for s in (.17, L - .17):
                g.box(w, s - .17, s + .17, y + .66, y + 2.92, 0, .055, faces='flr', c=.01, **k(.22))
                g.box(w, s - .19, s + .19, y + 2.78, y + 2.86, 0, .085, faces='flrtb', c=.01, **k(.35))
        g.sweep('Stone', q(0), [(-.0, y + 2.90), (.02, y + 2.93), (.02, y + 3.08), (.05, y + 3.12), (.13, y + 3.16), (.15, y + 3.24), (.12, y + 3.28), (-.02, y + 3.30)], closed=True, **k(.72))
        g.sweep('Stone', q(0), [(-.02, y + 3.29), (-.02, y + 3.36), (-.05, y + 3.40), (-.05, y + 3.78), (-.02, y + 3.82), (.02, y + 3.86), (.01, y + 3.92), (-.6, y + 3.94)], closed=True, **k(.40))
        g.fig(name, c[0], y + 3.92, c[1], math.pi / 2, 2.35, 'Patina')
        g.kol(q(.05), y - .3, y + 5.6)


# ---------------------------------------------------------------- Caspar David Friedrich, Stele
def malerstube(g):
    """Atelier aus Edelstahl nach Kerstings Bild: Fensterrahmen, Staffelei, Stuhl, Strahlen zwischen Auge und Bild"""
    c = np.array([CDF[0] - OX, CDF[1] - OZ])
    y = 4.88
    m = 'Edelstahl'
    t = np.array([.80, -.60])
    n = np.array([-t[1], t[0]])
    p = lambda a, b: (float(c[0] + t[0] * a + n[0] * b), float(c[1] + t[1] * a + n[1] * b))
    w = Wand([p(-.62 + .9, -.9), p(.62 + .9, -.9)])
    L = w.L
    # Fensterkasten auf vier Rohren
    for s in (.05, L - .05):
        for d in (-.32, -.03):
            x, z = w.xz(s, d)
            g.lathe(m, (x, z), [(.028, y - .1), (.028, y + 1.0)], 10, **N0)
    for s0, s1 in ((0, .10), (L - .10, L)):
        g.box(w, s0, s1, y + .95, y + 2.98, -.36, 0, m, faces='flrb', c=.004, **N0)
        g.rect(Wand([w.xz(s0, -.36), w.xz(s1, -.36)][::-1]), 0, .10, y + .95, y + 2.98, 0, m, **N0)
    for y0, y1, d0 in ((.95, 1.02, -.36), (1.60, 1.70, -.12), (2.90, 2.98, -.36)):
        g.box(w, 0, L, y + y0, y + y1, d0, 0, m, faces='flrtb', c=.004, **N0)
    g.box(w, .10, L - .10, y + 1.02, y + 1.60, -.08, -.03, m, faces='ftb', c=.004, **N0)
    v = Wand([w.xz(L, -.08), w.xz(0, -.08)])
    g.rect(v, 0, L, y + 1.02, y + 1.60, 0, m, **N0)
    for i, z_ in enumerate(('DEM ANDENKEN', 'DES MALERS', 'CASPAR DAVID FRIEDRICH', '1774 - 1840')):
        schrift(g, w, L / 2, y + 1.48 - .115 * i, .062, z_, -.03, 'Eisen', dick=.13, alt=.1)
    for a, b, d in ((L / 2 - .012, L / 2 + .012, 0), ):
        g.box(w, a, b, y + 1.70, y + 2.90, -.10, -.06, m, faces='flr', **N0)
    g.box(w, .10, L - .10, y + 2.32, y + 2.345, -.10, -.06, m, faces='ftb', **N0)
    # Segmentbogendach
    R = (L / 2 + .04) ** 2 / (2 * .20) + .10
    bo = [(L / 2 + x, y + 3.18 - R + math.sqrt(R * R - x * x)) for x in np.linspace(-L / 2 - .04, L / 2 + .04, 15)]
    g.sweep(m, bo, [(0, -.40), (.02, -.40), (.02, .05), (0, .05), (-.02, .03), (-.02, -.38)], w=w, plane='v', caps=True, **N0)
    F = [(.0, y + 2.95)] + [(s, h) for s, h in bo[1:-1]] + [(L, y + 2.95)]
    for u, rueck in ((w, False), (Wand([w.xz(L, -.36), w.xz(0, -.36)]), True)):
        X = np.array(F)
        V, N = u.map(X[:, 0], X[:, 1], np.full(len(X), -.004), np.repeat([[0, 0, 1.0]], len(X), 0))
        g.add(m, V, N, X, [(0, i, i + 1) for i in range(1, len(F) - 1)], **N0)
    # Staffelei mit Bildtafel
    a0 = p(-1.15, .1)
    e = lambda a, b, h: (*p(a, b), y + h)
    f3 = lambda q: (q[0], q[2], q[1])
    for a, b in ((e(-1.50, .30, 0), e(-1.18, -.02, 2.15)), (e(-.80, .30, 0), e(-1.10, -.02, 2.15)), (e(-1.15, -.75, 0), e(-1.14, .0, 2.10)), (e(-1.28, .24, .55), e(-1.17, .02, 2.05)), (e(-1.02, .24, .55), e(-1.11, .02, 2.05))):
        balken(g, f3(a), f3(b), .045, .045, m)
    balken(g, f3(e(-1.62, .24, .72)), f3(e(-.68, .24, .72)), .07, .05, m)
    v = Wand([p(-1.62, .20), p(-.68, .20)])
    B = [v.xz(0, .0), v.xz(v.L, .0)]
    g.box(v, 0, v.L, y + .75, y + 1.62, -.05, 0, m, faces='flrtb', c=.004, **N0)
    g.rect(Wand([v.xz(v.L, -.05), v.xz(0, -.05)]), 0, v.L, y + .75, y + 1.62, 0, m, **N0)
    # Stuhl
    s = lambda a, b, h: f3(e(-.15 + a, .55 + b, h))
    for a, b, h in ((-.2, -.2, .46), (.2, -.2, .46), (-.2, .2, .98), (.2, .2, .98)):
        balken(g, s(a, b, 0), s(a * .98, b * (1.0 if h < .5 else 1.25), h), .032, .032, m)
    q = [s(-.23, -.23, .46), s(.23, -.23, .46), s(.23, .23, .46), s(-.23, .23, .46)]
    for d, r in ((0, 1), (.035, -1)):
        Q = [(a[0], a[1] + d, a[2]) for a in q]
        nn = np.cross(np.array(Q[1]) - Q[0], np.array(Q[2]) - Q[0])
        g.poly(m, Q if nn[1] * -r > 0 else Q[::-1], n=(0, -r, 0), **N0)
    for h in (.66, .92):
        balken(g, s(-.2, .235, h), s(.2, .235, h), .02, .07, m)
    # Sehstrahlen vom Augpunkt zu Fenster und Bild
    au = s(.0, .05, 1.22)
    for z_ in ([(*w.xz(x, -.08), h) for x in (.12, L - .12) for h in (y + 1.72, y + 2.88)] + [(*v.xz(x, .0), h) for x in (.05, v.L - .05) for h in (y + .80, y + 1.58)] + [e(-.6, 1.6, .28), e(.3, 1.6, .28)]):
        stab(g, au, f3(z_), .005, 4, m)
    w2 = Wand([p(-.75, 1.75), p(.45, 1.75)])
    g.box(w2, 0, w2.L, y - .05, y + .24, -.75, 0, m, faces='flrt', c=.01, **N0)
    g.kol([w.xz(0, -.4), w.xz(0, .05), w.xz(L, .05), w.xz(L, -.4)], y, y + 3.1)
    g.kol([p(-1.6, -.6), p(-1.6, .3), p(-.7, .3), p(-.7, -.6)], y, y + 1.9)


def stele(g):
    c = (STELE[0] - OX, STELE[1] - OZ)
    y = 5.10
    n = np.array([.81, .585])
    n /= np.linalg.norm(n)
    t = np.array([n[1], -n[0]])
    q = lambda h: um([(c[0] + t[0] * a + n[0] * b, c[1] + t[1] * a + n[1] * b) for a, b in ((-h, -h), (-h, h), (h, h), (h, -h))])
    k = lambda a: dict(age=a, ash=0)
    g.sweep('Stone', q(.95), [(0, y - .3), (0, y + .06), (-.02, y + .075), (-.9, y + .08)], closed=True, **k(.55))
    g.sweep('Stone', q(.55), [(0, y + .07), (0, y + .20), (-.02, y + .215), (-.5, y + .22)], closed=True, **k(.60))
    # Schaft mit breiter Schriftseite und gebrochenen Ecken
    ac = lambda r: um([(c[0] + t[0] * a * r + n[0] * b * r, c[1] + t[1] * a * r + n[1] * b * r) for a, b in ((-.66, 1), (.66, 1), (1, .66), (1, -.66), (.66, -1), (-.66, -1), (-1, -.66), (-1, .66))])
    g.sweep('Stone', ac(.30), [(0, y + .21), (0, y + .58), (-.02, y + .64), (-.07, y + .70)], closed=True, **k(.70))
    g.sweep('Stone', ac(.235), [(.0, y + .68), (-.02, y + 1.0), (-.025, y + 1.85), (-.06, y + 1.90), (-.2, y + 1.92)], closed=True, **k(.62))
    v = Wand([(c[0] - t[0] * .36, c[1] - t[1] * .36), (c[0] + t[0] * .36, c[1] + t[1] * .36)])
    m = v.L / 2
    for vv in (v,):
        for s in (-1, 1):
            g.scheibe(vv, m + s * .285, y + 1.80, [(.10, -.08), (.10, .10), (.075, .14), (.065, .10), (.04, .10), (.028, .15), (0, .155)], 14, **k(.62))
            g.scheibe(vv, m + s * .272, y + 1.56, [(.055, -.06), (.055, .10), (.03, .13), (0, .13)], 12, **k(.62))
    for z_, h in (('JOHANN', 1.70), ('FRIEDRICH', 1.62), ('BÖTTGER', 1.54), ('1682', 1.45), ('1719', 1.38)):
        schrift(g, v, m, y + h - .06, .034, z_, .235, 'Patina', dick=.14, alt=.9)
    g.scheibe(v, m, y + 2.24, [(.31, -.09), (.33, -.05), (.33, .06), (.30, .10), (.26, .11), (.245, .08), (.24, .05), (0, .05)], 32, sq=(1.0, 1.30), **k(.80))
    u = Wand([v.xz(v.L), v.xz(0)])
    g.scheibe(u, m, y + 2.24, [(.31, .09), (0, .10)], 32, sq=(1.0, 1.30), **k(.80))
    g.scheibe(v, m, y + 2.24, [(.242, .055), (0, .058)], 32, 'PutzWeiss', sq=(1.0, 1.30), **k(.05))
    x, z = v.xz(m, .055)
    g.fig('boettger', x, y + 1.975, z, v.yaw(m), .56, 'PutzWeiss')
    g.kol(q(.5), y, y + 2.4)


def bau():
    g = Geo()
    brunnenmauer(g)
    treppen(g)
    beckenrand(g)
    beckengrund(g)
    schale(g)
    sphingen(g)
    malerstube(g)
    stele(g)
    return g


def strahler():
    return []
