"""Neues Rathaus, Westteil: Straßenseite zur Gewandhausstraße und Schulgasse, Querflügel, Höfe, Lichthof und Zwischenbau am Turm.

Umrisse, Traufen und Firste aus LoD2. Die Höfe sind nach Fotos gegliedert, die Straßenseite sinngemäß zur Nordseite.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from kanzleihaus import first
from landhauslib import fang
from rathauslib import *
from rathauslib import _r
from rathausalt import *
from rathaushof import steg, steg_kollision, tor_

INFO = {"file": "rathaus_west.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 45.0, "zelle": 24.0, "boden": 1.2,
        "notes": "Neues Rathaus, Westteil und Höfe: Grundriss LoD2, Höhen aus LoD2 und Fotos."}
Z = Zug((720.8, 224.8), (680.6, 208.3), (659.5, 260.1), (645.9, 259.0))
W1 = Z.W[1]                                                                              # Mansardseite
AN, AW = W_((659.5, 260.1), (645.9, 259.0)), W_((645.9, 259.0), (637.4, 305.8))        # hohe Westteile
X1 = [2.7, 6.1] + [10.3 + T * i for i in range(12)]
XN, XW = [2.72 + 4.1 * i for i in range(3)], [3.28 + 4.1 * i for i in range(11)]
YA = 23.72
WEISS = 'PutzWeiss'
ANSICHTEN = {
    'west': ((612, 3.2, 246), (664, 12, 238), 66, (250, 42)), 'nordwest': ((662, 3.4, 190), (678, 12, 214), 66, (320, 42)), 'sw': ((606, 3.4, 300), (644, 13, 276), 66, (240, 42)),
    'luft': ((610, 78, 220), (684, 16, 268), 48, (250, 42)), 'luft_s': ((700, 92, 340), (694, 14, 272), 50, (170, 48)), 'hof1': ((696, 2.9, 254), (681, 12, 236), 78, (120, 50)),
    'hof2': ((728, 2.9, 296), (727, 14, 278), 78, (190, 50)), 'hof3': ((664, 2.8, 303), (668, 12, 276), 78, (170, 50)), 'hof4': ((756, 3, 262), (737, 14, 262), 76, (90, 50)),
}


def strasse(g):
    alt = lambda s: .58 + .20 * (.5 + .5 * math.sin(s * .5 + .4))
    ops = []
    for i, s in enumerate(X1):
        if i > 1:
            ops += achse(g, W1, s, 'gwgtwgbwghwg'[i - 2], 0, alt(s), False, i * 3)
        else:
            ops.append(laden(g, W1, s if i else 2.6, 'g', 0, alt(s)))
            ops.append(rf(g, W1, s if i else 2.6, 1.10, 5.54, 6.55, ra=.16, vor=.02, dep=.22, cols=1, rows=1, holz='Rahmen', alt=alt(s), bank=0))
    lochwand(g, W1, 0, W1.L, .7, YH, ops, age=.66, ash=1.0)
    # Erker der ersten beiden Achsen auf Konsolen, bis in die Attika
    a, b, d = .7, 8.1, .60
    ops = kuppel(g, W1, 2.7, 0, .62, d, False) + kuppel(g, W1, 6.1, 1, .62, d, False)
    lochwand(g, W1, a, b, 7.30, YTR, ops, d=d, age=.62, ash=1.0)
    wangen(g, W1, a, b, 7.30, YTR, -.8, d, 'Stone', 'lrb', age=.62, ash=1.0)
    U = [(a, 0), (a, d), (b, d), (b, 0)]
    for P in ([(0, 6.98), (.06, 7.0), (.10, 7.12), (.10, 7.28), (0, 7.34)], [(0, 11.02), (.05, 11.04), (.06, 11.16), (0, 11.20)], [(p, y) for p, y in HAUPT], [(0, 23.10), (.04, 23.12), (.08, 23.28), (.24, 23.38), (.32, 23.56), (.36, 23.70)]):
        g.sweep('Stone', U, P, w=W1, caps=True, age=.74, ash=0)
    g.box(W1, a, b, 6.98, 7.32, 0, d, 'Stone', faces='flrb', age=.7, ash=0)
    for s in (a + .5, (a + b) / 2, b - .5):
        S_ = [(0, 5.55), (.16, 5.60), (.38, 6.20), (d - .04, 6.75), (d - .04, 6.99), (0, 6.99)]
        t = W1.t[0]
        for e in (-1, 1):
            g.poly('Stone', [_r(W1, s + e * .24, y, q) for q, y in S_], n=(t[0] * e, 0, t[1] * e), age=.75, ash=0)
        for (q0, y0), (q1, y1) in zip(S_[:4], S_[1:5]):
            m = np.array([W1.n[0][0] * (y1 - y0), -(q1 - q0), W1.n[0][1] * (y1 - y0)])
            g.poly('Stone', [_r(W1, s - .24, y0, q0), _r(W1, s + .24, y0, q0), _r(W1, s + .24, y1, q1), _r(W1, s - .24, y1, q1)], n=tuple(m / np.linalg.norm(m)), age=.75, ash=0)
    L = [W1.xz(0, 0), W1.xz(W1.L, 0)]
    g.sweep('Stone', [W1.xz(b, 0), L[1]], [(0, 7.00), (.05, 7.03), (.07, 7.16), (.04, 7.20), (.04, 7.34), (.12, 7.40), (.15, 7.50), (0, 7.56)], caps=True, age=.74, ash=0)
    g.sweep('Stone', [W1.xz(b, 0), L[1]], [(0, 11.02), (.05, 11.04), (.06, 11.16), (0, 11.20)], caps=True, age=.70, ash=0)
    g.sweep('Stone', L, HAUPT, caps=True, age=.84, ash=0)
    g.sweep('BlechDunkel', [Z.pt(1, b, 0, 0)[::2], L[1]], [(.60, 20.36), (.72, 20.36), (.77, 20.42), (.78, 20.52), (.75, 20.52), (.72, 20.44), (.60, 20.44)], caps=True, **N0)
    lisene(g, W1, W1.L - .5, 7.62, 19.40, 0, .66, .92)
    for s in (X1[4] + T / 2, X1[8] + T / 2):
        rohr(g, W1, s, YB0, 20.0, .13, .06, 'BlechDunkel')
    altfront(g, AN, XN)
    altfront(g, AW, XW)
    altgesimse(g, [AN.xz(0, 0), AN.xz(AN.L, 0), AW.xz(AW.L, 0)])


# ---------------------------------------------------------------- Dächer
def schnitt_(w, b, v, c):
    """Schnittpunkt zweier Wandfluchten, um b und c nach außen versetzt"""
    p, q = np.array(w.xz(0, b)), np.array(v.xz(0, c))
    k = np.linalg.solve(np.array([w.t[0], -v.t[0]]).T, q - p)
    return tuple(float(e) for e in p + np.array(w.t[0]) * k[0])


def dach(g):
    F = -TIEFE / 2
    # Mansarde der Westseite; über dem Erker eine glatte Schräge, südlich bis unter das hohe Dach des Mittelflügels
    Z.dach(g, 1, [(0, .7, 'u'), (8.1, W1.L, 'm')], first_=False)
    w = W1
    n = (YFI - YTR) / (TIEFE / 2 + .45)
    ym, A = YTR + 1.15 * n, Z.pt(1, 0, F, YFI)                                           # links endet die Schräge am Grat zum Nordbau
    haut(g, _r(w, .7, YTR, .45), _r(w, 8.1, YTR, .45), _r(w, 8.1, ym, -.7), _r(w, .7, ym, -.7), alt=.55, m=2)
    haut(g, _r(w, .7, ym, -.7), _r(w, 8.1, ym, -.7), _r(w, 8.1, YFI, F), A, alt=.55, m=5)
    e = -(np.array(w.t[0]) + np.array(w.n[0])) * .7071
    g.poly('PutzCreme', [_r(w, .7, YKN - .1, -.7), _r(w, .7, ym, -.7), A], n=(float(e[0]), 0, float(e[1])), age=.35, ash=0)
    e = 6.0
    haut(g, _r(w, w.L - .2, YKN, -.68), _r(w, w.L + e, YKN, -.68), _r(w, w.L + e, YFI, F), _r(w, w.L - .2, YFI, F), alt=.55, m=5)
    first(g, Z.pt(1, 0, F, YFI), _r(w, w.L + e, YFI, F))
    p, q = Z.ecke(1, .62), Z.ecke(1, -.75)
    first(g, (p[0], 20.44, p[1]), (q[0], YKN, q[1]))
    p, q = Z.ecke(1, -.68), Z.ecke(1, F)
    first(g, (p[0], YKN + .02, p[1]), (q[0], YFI, q[1]))
    gauben_m(g, W1, X1[2:], raum=1)
    gauben_a(g, W1, [2.7, 6.1])
    for s, q in ((.7, -1), (8.1, 1)):
        oben = [_r(w, s, YTR + 1.15 * n, -.7)] if q < 0 else [_r(w, s, YFI, F), _r(w, s, YKN - .1, -.75)]
        g.poly('PutzCreme', [_r(w, s, 20.3, 0), _r(w, s, YTR + .30, .20)] + oben + [_r(w, s, 20.3, -.70)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), age=.35, ash=0)
    # Hofseite des Westflügels
    v = I6
    h = W_((686.9, 223.8), (715.5, 235.5))                                               # Kehle zum Nordbau
    p, q = schnitt_(v, .45, h, .45), schnitt_(v, F, h, F)
    haut(g, _r(v, -e, YTR, .45), (p[0], YTR, p[1]), (q[0], YFI, q[1]), _r(v, -e, YFI, F), alt=.5, m=6)
    # hohe Westteile, Mittelflügel und Flügel zum Turm: gemeinsame Traufe 23,72, First 31,2
    b, b3 = -6.42, -5.90
    K = Zug((733.4, 244.3), (723.4, 265.1), (645.9, 259.0), (637.4, 305.8), (636.4, 318.6))
    A0, A1 = K.W[1], K.W[2]
    R = Zug((659.0, 307.4), (650.2, 306.7), (656.5, 272.8), (730.85, 278.42), (744.0, 249.5))
    B1, B2, B3 = R.W[1], R.W[2], R.W[3]
    fk = schnitt_(B2, b, B3, b3)                                                         # hier treffen sich die Firste von Mittel- und Turmflügel
    fk = (fk[0], 31.2, fk[1])
    haut(g, K.pt(1, 0, .5, YA), K.pt(1, A0.L, .5, YA), K.pt(1, A0.L, b, 31.2), fk, alt=.5, m=6)
    haut(g, _r(K.W[0], -5.0, YA, .5), K.pt(0, K.W[0].L, .5, YA), fk, _r(K.W[0], -5.0, 31.2, b3), alt=.5, m=6)
    haut(g, K.pt(2, 0, .5, YA), K.pt(2, A1.L, .5, YA), K.pt(2, A1.L, b, 31.2), K.pt(2, 0, b, 31.2), alt=.5, m=6)
    haut(g, K.pt(3, 0, .5, YA), _r(K.W[3], 3.0, YA, .5), _r(K.W[3], 6.4, 31.2, b), K.pt(3, 0, b, 31.2), alt=.5, m=6)
    haut(g, _r(B1, -5.0, YA, .45), R.pt(1, B1.L, .45, YA), R.pt(1, B1.L, b, 31.2), _r(B1, -5.0, 31.2, b), alt=.5, m=6)
    haut(g, R.pt(2, 0, .45, YA), R.pt(2, B2.L, .45, YA), fk, R.pt(2, 0, b, 31.2), alt=.5, m=6)
    haut(g, R.pt(3, 0, .45, YA), _r(B3, B3.L + 5.0, YA, .45), _r(B3, B3.L + 5.0, 31.2, b3), fk, alt=.5, m=6)
    first(g, fk, K.pt(1, A0.L, b, 31.2))
    first(g, fk, _r(B3, B3.L + 5.0, 31.2, b3))
    first(g, R.pt(3, 0, .45, YA + .02), fk)
    first(g, K.pt(2, 0, b, 31.2), K.pt(2, A1.L, b, 31.2))
    first(g, K.pt(2, 0, .5, YA), K.pt(2, 0, b, 31.2))
    first(g, K.pt(3, 0, b, 31.2), _r(K.W[3], 6.4, 31.2, b))
    n = (31.2 - YA) / (.5 - b)
    altgauben(g, AW, XW, n)
    altgauben(g, AN, XN, n)
    # Querflügel zwischen den Höfen: Firste laufen in die Nachbardächer
    for (l, r), y in (((L20, R20), YTR), ((L12, R12), 23.61), ((L26, R26), 23.45)):
        o = 5.0
        hw = abs((np.array(l.xz(l.L / 2, 0)) - np.array(r.xz(r.L / 2, 0))) @ np.array(l.n[0])) / 2
        yf = y + (hw + .45) * (YFI - YTR) / (TIEFE / 2 + .45)
        for w in (l, r):
            haut(g, _r(w, -o, y, .45), _r(w, w.L + o, y, .45), _r(w, w.L + o, yf, -hw), _r(w, -o, yf, -hw), alt=.45, m=6)
        first(g, _r(l, -o, yf, -hw), _r(l, l.L + o, yf, -hw))
    for w, a, c in ((W1, 9, W1.L - 1), (AW, 1, AW.L - 1)):
        y, e_ = (24.6, -1.15) if w is W1 else (24.3, .5 - .58 / n)
        fang(g, _r(w, a, y, e_), _r(w, c, y, e_))
    for w, s, b_ in ((W1, 22.0, -6.6), (W1, 41.0, -6.5), (AW, 16.0, -7.0), (AW, 36.0, -7.0)):
        x, z = w.xz(s, b_)
        kamin(g, x + OX, z + OZ, 29.0, 32.7, .55, .40, math.degrees(math.atan2(w.t[0][1], w.t[0][0])))


# ---------------------------------------------------------------- Höfe
I6 = W_((671.9, 261.0), (686.9, 223.8))                                                 # Westflügel, Hofseite
N24, S24 = W_((730.4, 265.7), (671.9, 261.0)), W_((656.5, 272.8), (731.2, 278.5))      # Mittelflügel
I18 = W_((650.2, 306.7), (656.5, 272.8))
L20, R20 = W_((704.8, 231.1), (689.4, 262.4)), W_((701.6, 263.4), (715.5, 235.5))
L3, R3_ = W_((733.4, 244.3), (723.4, 265.1)), W_((730.8, 278.3), (744.0, 249.5))
L12, R12 = W_((676.3, 274.3), (674.2, 308.5)), W_((686.3, 309.4), (688.0, 275.2))
L26, R26 = W_((709.4, 276.7), (707.4, 311.0)), W_((719.5, 311.9), (721.2, 277.6))


def stellen(w, n):
    return [w.L * (i + .5) / n for i in range(n)]


def lage(w, x, z):
    return float((np.array(P_(x, z)) - np.array(w.xz(0, 0))) @ np.array(w.t[0]))


def hoefe(g):
    hofzeile(g, I6, stellen(I6, 10), voll={4, 5, 6, 7})
    hofzeile(g, I18, stellen(I18, 8), voll={3, 4, 5})
    anbauten(g)
    for w, zu, n in ((N24, ((723.4, 730.4), (689.4, 701.6)), 14), (S24, ((676.3, 688.0), (709.4, 721.2)), 18)):
        X = stellen(w, n)
        voll, frei = set(), set()
        for a, b in zu:
            p, q = sorted((lage(w, a, w.xz(0, 0)[1] + OZ), lage(w, b, w.xz(0, 0)[1] + OZ)))
            voll |= {i for i, s in enumerate(X) if p - .9 < s < q + .9}
        if w is S24:                                                                     # Lichthof verdeckt die unteren Geschosse
            p, q = lage(w, 688.0, 275.2), lage(w, 709.4, 276.7)
            frei = {(j, i) for i, s in enumerate(X) if p < s < q for j in range(3)}
        hofzeile(g, w, X, frei, voll=voll)
    for w, n in ((L20, 8), (R20, 7), (L12, 8), (R26, 8)):
        X = stellen(w, n)
        s = X[n // 2]
        hofzeile(g, w, X, {(0, n // 2)}, [tor_(g, w, s)] if w is not R20 else (), voll={3} if w is R20 else ())
    for w, n in ((R12, 8), (L26, 8)):                                                    # Seiten zum Lichthof, erst über dessen Dach sichtbar
        hofzeile(g, w, stellen(w, n), {(j, i) for j in range(2) for i in range(n)}, ab=9.0)
    # Südwand des Lichthofs; darüber zieht der Südflügel sein Dach flacher bis an den Lichthof herab
    w = W_((707.6, 307.3), (686.5, 305.8))
    hofwand(g, w, [(12.0, 14.5, 'r'), (16.6, 18.4, 'r'), (21.2, 22.9, 'r')], stellen(w, 5), 9.0, 25.62, mat='Putz', ash=0, alt=.45, sockel=False)
    schleppe(g, w)
    lichthof(g)
    turmfluegel(g)
    steg(g)
    # kleiner Bau im Westhof
    R = [P_(*p) for p in ((669.8, 283.5), (668.9, 299.4), (663.6, 299.1), (664.5, 283.2))]
    R = R if flaeche2(R) < 0 else R[::-1]
    for i in range(4):
        v = Wand([R[i], R[(i + 1) % 4]])
        X = stellen(v, max(1, int(v.L / 2.6)))
        ops = []
        for s in X:
            o = Op(s, 1.9, 1.75, 4.7)
            g.fenster(v, o, .12, frame=None, cols=2, rows=1, rahmen=.06, bar=.05, glas='GlasHaus', holz='Rahmen', sill=False, **N0)
            ops.append(o)
        lochwand(g, v, 0, v.L, .8, 5.65, ops, mat='PutzCreme', age=.35, ash=0)
    g.sweep('BlechDunkel', R, [(0, 5.55), (.30, 5.57), (.30, 5.70), (0, 5.72)], closed=True, **N0)
    M0, M1 = [tuple((np.array(R[i]) + np.array(R[j])) / 2) for i, j in ((0, 1), (2, 3))]
    if math.dist(M0, M1) < math.dist(R[0], R[1]):
        M0, M1 = [tuple((np.array(R[i]) + np.array(R[j])) / 2) for i, j in ((1, 2), (3, 0))]
        E = ((R[0], R[1], M0, M1), (R[2], R[3], M1, M0), (R[1], R[2], M0), (R[3], R[0], M1))
    else:
        E = ((R[1], R[2], M1, M0), (R[3], R[0], M0, M1), (R[0], R[1], M0), (R[2], R[3], M1))
    for P in E:
        Y = [5.7, 5.7] + [7.2] * (len(P) - 2)
        haut(g, *[(p[0], y, p[1]) for p, y in zip(P, Y)], mat='Blechdeck', m=2)


ANBAU = ((I6, ((16.6, 0), (16.6, 6.0), (28.6, 6.2), (31.0, 4.4), (31.6, 0)), 24.97, 25.98, (1, 4, 1, 1)),
         (I18, ((13.4, 0), (13.4, 5.2), (25.4, 5.0), (25.4, 0)), 24.97, 25.60, (1, 3, 1)),
         (R20, ((12.7, 0), (12.7, 5.1), (17.4, 5.1), (17.4, 0)), 29.20, 29.40, (1, 1, 1)))


def anbauten(g):
    """Treppenhäuser und Anbauten in den drei Westhöfen: verputzt, mit flachem Dach, vom Hofboden bis über die Traufe"""
    for w, P, yd, yo, zahl in ANBAU:
        Q = [w.xz(*p) for p in P]
        for a, b, n in zip(Q, Q[1:], zahl):
            v = Wand([a, b])
            X = stellen(v, n)
            R = [(2.4, 4.4, 'r'), (8.3, 10.2, 'r'), (12.0, 14.5, 'r'), (16.6, 18.4, 'r'), (21.3, 22.9, 'r')] + ([(25.2, 27.2, 'r')] if yo > 27 else [])
            hofwand(g, v, R, X, .9, yo, mat='Putz', ash=0, alt=.42)
            g.sweep('Stone', v.teil(0, v.L), [(0, 20.3), (.06, 20.32), (.10, 20.45), (.20, 20.56), (.22, 20.70), (0, 20.78)], caps=True, **KM)
        hinten = [w.xz(P[-1][0], -4.6), w.xz(P[0][0], -4.6)]                              # der Dachkörper reicht bis in das Hauptdach
        U = [hinten[1]] + Q + [hinten[0]]
        g.sweep('Stone', U, [(0, yo - .22), (.10, yo - .20), (.12, yo - .02), (.12, yo), (-.30, yo), (-.30, yd - .05)], caps=True, **KM)
        for a, b in ((U[0], U[1]), (U[-2], U[-1])):
            v = Wand([a, b])
            g.rect(v, 0, v.L, 23.4, yo, 0, 'Putz', age=.42, ash=0)
        g.poly('Blechdeck', [(x, yd, z) for x, z in U], n=(0, 1, 0), age=.4, ash=0)
        if yo > 27:                                                                          # zwei große Dachlichter
            for a, b in ((-3.4, -.2), (.4, 4.1)):
                R = [w.xz(13.6, a), w.xz(13.6, b), w.xz(16.5, b), w.xz(16.5, a)]
                R = R if flaeche2(R) < 0 else R[::-1]
                g.sweep('EisenHell', R, [(0, yd), (0, yd + .42), (-.12, yd + .42)], closed=True, **N0)
                g.poly('GlasDach', [(x, yd + .36, z) for x, z in R], n=(0, 1, 0), **N0)


def schleppe(g, w):
    """Dachschleppe des Südflügels über dem Lichthof: unten flacher als das Hauptdach, seitlich in den Dächern der Querflügel"""
    F = W_((657.7, 323.6), (733.1, 329.3))
    n, t = np.array(F.n[0]), np.array(F.t[0])
    o = np.array(F.xz(0, 0))
    ab = lambda q: ((np.array(q) - o) @ t, (np.array(q) - o) @ n)
    bu, yu, bo, yo = ab(w.xz(w.L / 2, 0))[1] + .28, 25.78, -12.66, 30.97              # Traufe über der Südwand, Knick im Hauptdach
    bm = bu + (30.35 - yu) * (bo - bu) / (yo - yu)                                       # hier liegt die Schleppe auf Firsthöhe der Querflügel
    def rand(a, e, q):                                                                    # Laufmeter des Querflügelfirsts bei bm und bo, der Traufe bei bu
        (s0, b0), (s1, b1) = ab(P_(*a)), ab(P_(*e))
        s = lambda b: s0 + (s1 - s0) * (b - b0) / (b1 - b0)
        return s(bu) + q * 4.1, s(bm), s(bo)
    l, r = rand((682.15, 274.75), (680.25, 308.95), 1), rand((715.3, 277.15), (713.45, 311.95), -1)
    haut(g, _r(F, r[0], yu, bu), _r(F, l[0], yu, bu), _r(F, l[1], 30.35, bm), _r(F, r[1], 30.35, bm), alt=.5, m=5)
    haut(g, _r(F, r[1], 30.35, bm), _r(F, l[1], 30.35, bm), _r(F, l[2], yo, bo), _r(F, r[2], yo, bo), alt=.5, m=1)
    a, e = _r(F, l[0], yu, bu), _r(F, r[0], yu, bu)
    rinne(g, [(a[0], a[2]), (e[0], e[2])], yu + .02)
    g.poly('Stone', [_r(F, l[0], yu - .10, bu), _r(F, r[0], yu - .10, bu), _r(F, r[0], yu - .16, bu - .30), _r(F, l[0], yu - .16, bu - .30)], n=(0, -1, 0), age=.6, ash=0)
    g.poly('Stone', [_r(F, l[0], yu - .10, bu), _r(F, r[0], yu - .10, bu), _r(F, r[0], yu, bu), _r(F, l[0], yu, bu)], n=(-F.n[0][0], 0, -F.n[0][1]), age=.6, ash=0)


def lichthof(g):
    """verglastes Walmdach über dem ehemaligen Lichthof; der First liegt nach der Befliegung nur zwei Meter über der Traufe"""
    R = [P_(*p) for p in ((686.5, 305.8), (688.0, 275.2), (709.4, 276.7), (707.6, 307.3))]
    c = np.mean(np.array(R), 0)
    a, b = (np.array(R[1]) + R[2]) / 2, (np.array(R[0]) + R[3]) / 2
    u = (b - a) / np.linalg.norm(b - a)
    F0, F1 = a + u * 9.0, b - u * 9.0
    p = lambda q, y: (float(q[0]), y, float(q[1]))
    for P in ((p(R[1], 11.95), p(R[2], 11.95), p(F0, 14.85)), (p(R[2], 11.95), p(R[3], 11.95), p(F1, 14.85), p(F0, 14.85)), (p(R[3], 11.95), p(R[0], 11.95), p(F1, 14.85)), (p(R[0], 11.95), p(R[1], 11.95), p(F0, 14.85), p(F1, 14.85))):
        haut(g, *P, mat='GlasDach', alt=0, m=2)
        A, B, C = np.array(P[0]), np.array(P[1]), [np.array(q) for q in P[2:]]
        n = max(2, int(np.linalg.norm(B - A) / 1.6))
        for i in range(1, n):                                                            # Sprossen
            t = i / n
            q0 = A + (B - A) * t
            q1 = C[0] if len(C) == 1 else C[1] + (C[0] - C[1]) * t
            if len(C) == 1:
                q1 = q0 + (C[0] - (A + B) / 2) * min(1, 2 * min(t, 1 - t))
            g.tube('EisenHell', [q0 + (0, .04, 0), q1 + (0, .04, 0)], .03, 4, **N0)
        for q in C:
            g.tube('EisenHell', [A + (0, .05, 0) if q is C[-1] else B + (0, .05, 0), q + (0, .05, 0)], .05, 4, **N0)
    g.tube('EisenHell', [p(F0, 14.90), p(F1, 14.90)], .06, 5, **N0)


def durchgang():
    """Lage der offenen Durchfahrt im Flügel zum Turm: Achse in der Ostseite und in der Westseite"""
    s = R3_.L * 3.5 / 8
    x, z = R3_.xz(s, -11.80)
    return s, float((np.array((x, z)) - np.array(L3.xz(0, 0))) @ np.array(L3.t[0]))


def turmfluegel(g):
    """Flügel zwischen Nordbau und Turm mit offener Durchfahrt zwischen den Höfen"""
    s, q = durchgang()
    o, p = Op(s, 2.6, .8, 3.2, 'arch'), Op(q, 2.6, .8, 3.2, 'arch')
    laibung(g, R3_, o, 11.80, age=.5)
    for w, e in ((R3_, o), (L3, p)):
        archivolte(g, w, e, ra=.42, vor=.06, alt=.5)
        for k in (-1, 1):
            a, b = sorted((e.c + k * 1.3, e.c + k * 1.72))
            g.box(w, a, b, .9, 3.2, 0, .06, 'Stone', faces='flr', age=.5, ash=1.0)
        # Schrifttafel über dem Bogen
        g.box(w, e.c - .95, e.c + .95, 5.05, 5.85, 0, .06, 'Stone', faces='flrtb', c=.02, age=.45, ash=0)
        g.sweep('Stone', w.teil(e.c - 1.1, e.c + 1.1), [(0, 5.85), (.05, 5.87), (.14, 5.95), (.15, 6.04), (0, 6.08)], caps=True, age=.5, ash=0)
    X = stellen(R3_, 8)
    zu = {i for i, a in enumerate(X) if a < 8.6}                                         # hinter Zwischenbau und Turm keine Fenster
    hofzeile(g, R3_, X, {(0, i) for i, a in enumerate(X) if abs(a - s) < 2.4}, [o], voll=zu)
    X = stellen(L3, 6)
    hofzeile(g, L3, X, {(0, i) for i, a in enumerate(X) if abs(a - q) < 2.6}, [p])
    P = [R3_.xz(s - 1.3, .3), R3_.xz(s + 1.3, .3), R3_.xz(s + 1.3, -12.1), R3_.xz(s - 1.3, -12.1)]
    # leicht geneigt von Hof zu Hof, das Gelände liegt darunter
    g.dach('Pflaster', [(x, y, z) for (x, z), y in zip(P, (1.45, 1.45, 1.34, 1.34))], age=.55, ash=1.0)


def kollision(g):
    for w, P, yd, yo, _ in ANBAU:
        U = [w.xz(*p) for p in P]
        g.kol(U if flaeche2(U) < 0 else U[::-1], .5, yd)
    R = lambda *P: [P_(*p) for p in P]
    for P, y in (((659.5, 260.1), (680.6, 208.3), (686.9, 223.8), (671.9, 261.0)), 24), (((731.2, 278.5), (656.5, 272.8), (645.9, 259.0), (730.4, 265.7)), 24), (((637.4, 305.8), (645.9, 259.0), (656.5, 272.8), (650.2, 306.7)), 24), \
            (((689.4, 262.4), (704.8, 231.1), (715.5, 235.5), (701.6, 263.4)), 24), (((674.2, 308.5), (676.3, 274.3), (688.0, 275.2), (686.3, 309.4)), 24), \
            (((707.4, 311.0), (709.4, 276.7), (721.2, 277.6), (719.5, 311.9)), 24), (((686.5, 310.0), (688.0, 275.2), (709.4, 276.7), (707.6, 311.0)), 11.5), (((669.8, 283.5), (668.9, 299.4), (663.6, 299.1), (664.5, 283.2)), 5.5):
        g.kol(R(*P), .3, y)
    s, _ = durchgang()
    e = 11.80
    for a, b, y in ((0, s - 1.3, .3), (s + 1.3, R3_.L, .3), (s - 1.3, s + 1.3, 4.5)):
        g.kol([R3_.xz(a, 0), R3_.xz(b, 0), R3_.xz(b, -e), R3_.xz(a, -e)], y, 24)
    steg_kollision(g)


@gehoben(HOEHEN)
def bau():
    g = Geo()
    strasse(g)
    dach(g)
    hoefe(g)
    kollision(g)
    umfaerben(g, 'Stone', 'SteinRat')               # brauner als an der Ostfront
    umfaerben(g, 'Biber', 'BiberNeu')               # die Dächer sind neu gedeckt und leuchten orangerot
    return g
