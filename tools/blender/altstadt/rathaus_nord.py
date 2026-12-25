"""Neues Rathaus, Nordflügel an der Kreuzstraße: drei geknickte Fluchten mit Mansarde und zwei Attikarisaliten (Karl Roth, 1905 bis 1910).

Erdgeschossläden unter Rundbögen, eine offene Durchfahrt zum Hof. Achsen und Höhen aus Fotos, Grundriss LoD2; die westliche
Flucht ist nach der mittleren gegliedert, weil sie auf den Fotos nur in starker Verkürzung zu sehen ist.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from landhauslib import fang
from rathauslib import *
from rathauslib import _r
from rathausalt import *
from akademielib import schrift

INFO = {"file": "rathaus_nord.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 45.0, "zelle": 24.0, "boden": 1.2,
        "notes": "Neues Rathaus, Nordflügel: Grundriss LoD2, Achsen und Höhen aus Fotos."}
Z = Zug((764.4, 259.5), (791.0, 275.0), (797.1, 264.7), (769.7, 248.8), (720.8, 224.8), (680.6, 208.3), (659.5, 260.1))
E3, N3, N2, N1 = Z.W[1:5]
HZ = Zug((671.9, 261.0), (686.9, 223.8), (715.5, 235.5), (764.4, 259.5), (791.0, 275.0))
H1, H2, H3 = HZ.W[1:4]
X1 = [2.13 + T * i for i in range(11)]
X2 = [2.36 + T * i for i in range(5)] + [23.56 + T * i for i in range(5)] + [44.50 + T * i for i in range(3)]
R2 = (20.5, 42.3)
X3, R3, X3R = [2.55, 6.60, 25.0, 28.95], (8.95, 22.75), [11.35, 15.85, 20.35]
XE = [3.9, 8.0]
TOR = X2[2]                                                                              # Durchfahrt zum Hof
ANSICHTEN = {
    'front': ((772, 3.0, 214), (747, 12, 238), 60, (20, 42)), 'risalit': ((754.8, 3.4, 215), (743.6, 10.5, 236), 62, (30, 42)), 'achse': ((757, 2.9, 231), (751, 5.5, 240), 66, (30, 42)),
    'giebel': ((752, 14, 229), (747.6, 14.5, 238), 50, (30, 42)), 'nordost': ((816, 3.4, 236), (786, 12, 262), 62, (60, 42)), 'nordwest': ((676, 3.4, 186), (694, 12, 212), 66, (330, 42)),
    'luft': ((760, 60, 178), (742, 18, 244), 48, (20, 42)), 'hof': ((738, 26, 276), (742, 14, 249), 74, (200, 48)), 'tor': ((757.5, 2.8, 233.5), (755.5, 3.2, 243), 66, (30, 42)),
}


def front(g):
    # mittlere Flucht mit Attikarisalit und Balkon
    alt = lambda s: .52 + .22 * (.5 + .5 * math.sin(s * .55 + 1.3))
    art = ['g', 'g', 'f', 'b', 'w', 'b', 'h', 't', 'w', 'w', 'g', 'w', 'g']
    ops = {0: [], 1: [], 2: []}
    for i, s in enumerate(X2):
        k = 0 if i < 5 else 1 if i < 10 else 2
        ops[k] += achse(g, N2, s, art[i], RISALIT if k == 1 else 0, alt(s), k == 1, i * 5, balkon=i in (6, 7, 8), verd=i in (6, 7, 8))
    for k, (a, b, y) in enumerate(((0, R2[0], YH), (*R2, YTR), (R2[1], N2.L, YH))):
        d = RISALIT if k == 1 else 0
        lochwand(g, N2, a, b, .7, y, ops[k], d=d, age=.62, ash=1.0)
    wangen(g, N2, *R2, .7, YTR, 0, RISALIT, 'Stone', 'lr', age=.6, ash=1.0)
    for i in range(6):                                                                   # Lisenen des Risalits
        s = X2[5] - T / 2 + T * i
        s = min(max(s, R2[0] + .50), R2[1] - .50)
        lisene(g, N2, s, 11.20, 19.40, RISALIT, .60)
        lisene(g, N2, s, 20.62, 23.20, RISALIT, .45)
    balkon(g, N2, X2[7], RISALIT)
    lisene(g, N2, .45, 7.55, 19.40, 0, .42, 1.0)
    rohr(g, N2, 16.08, YB0, 20.0, .13, .06, 'RohrBraun')
    # östliche Flucht: gekuppelte Fenster im Risalit, Portale
    ops = {0: [], 1: [], 2: []}
    for i, s in enumerate(X3):
        ops[0 if i < 2 else 2] += achse(g, N3, s, ('h', 'w', 'w', 'g')[i], 0, alt(s + 60), False, i * 3 + 2)
    for i, s in enumerate(X3R):
        ops[1] += kuppel(g, N3, s, i, .60)
    for k, (a, b, y) in enumerate(((0, R3[0], YH), (*R3, YTR), (R3[1], N3.L, YH))):
        lochwand(g, N3, a, b, .7, y, ops[k], d=RISALIT if k == 1 else 0, age=.64, ash=1.0)
    wangen(g, N3, *R3, .7, YTR, 0, RISALIT, 'Stone', 'lr', age=.6, ash=1.0)
    for s in (R3[0] + .5, 13.60, 18.10, R3[1] - .5):
        lisene(g, N3, s, 7.62, 19.40, RISALIT, .62)
        lisene(g, N3, s, 20.62, 23.20, RISALIT, .50)
    for w, s in ((N3, .5), (N3, N3.L - .5), (E3, .5), (E3, E3.L - .5), (N1, .5), (N1, N1.L - .5)):
        lisene(g, w, s, 7.62, 19.40, 0, .66, .92)
    ops = []
    for i, s in enumerate(XE):                                                           # Seite zum Ratskeller: hoher Sockel ohne Läden, darüber Fenster
        ops += [o for o in achse(g, E3, s, None, 0, .70, False, i + 6) if o.y1 > 7]
        ops.append(rf(g, E3, s, 1.16, 5.02, 6.62, ra=.20, vor=.04, dep=.26, cols=2, rows=2, holz=WB, alt=.55, bank=.14, raum=1))
    o = Op(3.9, 1.05, -.25, 1.80)                                                        # vergittertes Kellerfenster an der Kellertreppe
    g.fenster(E3, o, .30, frame=[(.12, 0), (.12, .03), (0, .03)], cols=2, rows=2, bar=.05, rahmen=.05, glas='GlasHaus', holz='Rahmen', age=.55, ash=0)
    for i in range(6):
        x = o.a + 1.05 * (i + .5) / 6
        g.box(E3, x - .012, x + .012, o.y0, o.y1, -.06, -.035, 'Eisen', faces='flr', **N0)
    for i in range(1, 6):
        y = o.y0 + 2.05 * i / 6
        g.box(E3, o.a, o.b, y - .015, y + .015, -.05, -.025, 'Eisen', faces='ftb', **N0)
    lochwand(g, E3, 0, E3.L, -1.95, YH, [o] + ops, age=.62, ash=1.0)
    g.sweep('Stone', [E3.xz(0), E3.xz(E3.L)], [(0, 3.42), (.05, 3.45), (.06, 3.58), (.14, 3.70), (.17, 3.74), (.17, 3.84), (0, 3.92)], caps=True, age=.75, ash=0)
    schrift(g, E3, 3.9, 4.12, .27, 'RATSKELLER', .035, 'Gold', spat=.95)
    # westliche Flucht
    ops = []
    for i, s in enumerate(X1):
        ops += achse(g, N1, s, 'gwgbhgwgbwg'[i], 0, alt(s + 25) + .04, False, i * 3 + 1)
    lochwand(g, N1, 0, N1.L, .7, YH, ops, age=.68, ash=1.0)
    for s in (T * 3 + .17, T * 7 + .17):
        rohr(g, N1, s, YB0, 20.0, .13, .06, 'BlechDunkel')


def balkon(g, w, s, d):
    """steinerner Balkon über drei Achsen auf vier Konsolen"""
    b, t = 6.55, 1.25
    P = [(s - b, d), (s - b, d + t), (s + b, d + t), (s + b, d)]
    k = dict(age=.74, ash=0)
    g.sweep('Stone', P, [(-.25, 7.08), (0, 7.10), (.03, 7.16), (.03, 7.30), (.09, 7.36), (.10, 7.52), (.07, 7.56), (-.3, 7.58)], w=w, **k)
    g.box(w, s - b + .2, s + b - .2, 7.09, 7.10, d, d + t - .2, 'Stone', faces='b', **k)
    g.box(w, s - b, s + b, 7.56, 7.57, d, d + t, 'Platten', faces='t', age=.5, ash=1.0)
    for q in (-5.88, -1.96, 1.96, 5.88):
        n = w.t[0]
        S_ = [(0, 5.83), (.28, 5.88), (.62, 6.45), (1.02, 6.98), (1.02, 7.10), (0, 7.10)]
        for e in (-1, 1):
            g.poly('Stone', [_r(w, s + q + e * .30, y, d + a) for a, y in S_], n=(n[0] * e, 0, n[1] * e), **k)
        for (a0, y0), (a1, y1) in zip(S_[:4], S_[1:5]):
            m = np.array([w.n[0][0] * (y1 - y0), -(a1 - a0), w.n[0][1] * (y1 - y0)])
            g.poly('Stone', [_r(w, s + q - .30, y0, d + a0), _r(w, s + q + .30, y0, d + a0), _r(w, s + q + .30, y1, d + a1), _r(w, s + q - .30, y1, d + a1)], n=tuple(m / np.linalg.norm(m)), **k)
    # Brüstung: Postamente über den Konsolen, dazwischen Baluster
    for a, e in ((-b, -5.35), (-2.55, -1.37), (1.37, 2.55), (5.35, b)):
        g.box(w, s + a, s + e, 7.57, 8.30, d + t - .30, d + t - .06, 'Stone', **k)
    for a, e in ((-5.35, -2.55), (-1.37, 1.37), (2.55, 5.35)):
        n = int(round((e - a) / .235))
        for i in range(n):
            x, z = w.xz(s + a + (e - a) * (i + .5) / n, d + t - .18)
            g.lathe('Stone', (x, z), [(.075, 7.66), (.075, 7.72), (.045, 7.76), (.085, 7.90), (.075, 7.98), (.04, 8.16), (.06, 8.21), (.07, 8.24), (.07, 8.30)], 6 if lmlib.GROB else 9, **k)
        g.box(w, s + a, s + e, 7.57, 7.67, d + t - .28, d + t - .08, 'Stone', faces='ftb', **k)
        if not lmlib.FLACH:
            g.box(w, s + a, s + e, 7.57, 7.67, d + t - .281, d + t - .28, 'Stone', faces='t', **k)
    Q = [(s - b + .08, d), (s - b + .08, d + t - .06), (s + b - .08, d + t - .06), (s + b - .08, d)]
    g.sweep('Stone', Q, [(-.24, 8.30), (.02, 8.30), (.05, 8.34), (.05, 8.42), (.02, 8.45), (-.27, 8.45), (-.30, 8.40), (-.27, 8.30)], w=w, **k)
    for a in (-b + .08, b - .08):                                                        # geschlossene Seitenbrüstungen
        v = [(s + a - .12 * np.sign(a) - .12, d), (s + a - .12 * np.sign(a) + .12, d)]
        g.box(w, v[0][0], v[1][0], 7.57, 8.31, d, d + t - .1, 'Stone', faces='lr', **k)


# ---------------------------------------------------------------- Gesimse und Dach
def gesimse(g):
    def linie():
        L = [tuple(Z.P[1]), tuple(Z.P[2])]
        for w, r in ((N3, R3), (N2, R2)):
            L += [w.xz(r[0], 0), w.xz(r[0], RISALIT), w.xz(r[1], RISALIT), w.xz(r[1], 0)]
            L.append(w.xz(w.L, 0))
        return L + [tuple(Z.P[5])]
    L = linie()
    g.sweep('Stone', L, [(0, 7.00), (.05, 7.03), (.07, 7.16), (.04, 7.20), (.04, 7.34), (.12, 7.40), (.15, 7.50), (0, 7.56)], caps=True, age=.74, ash=0)
    g.sweep('Stone', L, HAUPT, caps=True, age=.84, ash=0)
    # Sockelgesims unter dem zweiten Obergeschoss
    g.sweep('Stone', L, [(0, 11.02), (.05, 11.04), (.06, 11.16), (0, 11.20)], caps=True, age=.70, ash=0)
    for w, r in ((N3, R3), (N2, R2)):
        Q = [w.xz(r[0], -.4), w.xz(r[0], RISALIT), w.xz(r[1], RISALIT), w.xz(r[1], -.4)]
        g.sweep('Stone', Q, [(0, 23.10), (.04, 23.12), (.08, 23.28), (.24, 23.38), (.28, 23.42), (.32, 23.56), (.36, 23.70)], caps=True, age=.5, ash=0)
        g.sweep('SprosseHell', Q, [(.36, 23.66), (.44, 23.68), (.46, 23.78), (.30, 23.80)], caps=True, **N0)
    for i in (1, 2, 3, 4):                                                               # Rinne vor der Mansarde
        w = Z.W[i]
        felder = {2: ((0, R3[0]), (R3[1], N3.L)), 3: ((0, R2[0]), (R2[1], N2.L))}.get(i, ((0, w.L),))
        for a, b in felder:
            g.sweep('BlechDunkel', [Z.pt(i, a, 0, 0)[::2], Z.pt(i, b, 0, 0)[::2]], [(.60, 20.36), (.72, 20.36), (.77, 20.42), (.78, 20.52), (.75, 20.52), (.72, 20.44), (.60, 20.44)], caps=True, **N0)


def dach(g):
    Z.dach(g, 1, [(0, E3.L, 'm')], first_=False)
    Z.dach(g, 2, [(0, R3[0], 'm'), (*R3, 'a'), (R3[1], N3.L, 'm')])
    Z.dach(g, 3, [(0, R2[0], 'm'), (*R2, 'a'), (R2[1], N2.L, 'm')])
    Z.dach(g, 4, [(0, N1.L, 'm')])
    for i in (1, 2):
        HZ.dach(g, i, [(0, HZ.W[i].L, 'a')], first_=False)
    F = -TIEFE / 2                                                                       # am Ostende nur bis zum Grat, sonst steht die Hofschräge über die Walmfläche hinaus
    haut(g, HZ.pt(3, 0, .45, YTR), Z.pt(1, 0, .45, YTR), Z.pt(1, 0, F, YFI), HZ.pt(3, 0, F, YFI), alt=.55, m=6)
    for i in (1, 2):                                                                     # Grate der Ostseite
        for a, b in (((.62, 20.44), (-.75, YKN)), ((-.68, YKN + .02), (-TIEFE / 2, YFI))):
            p, q = Z.ecke(i, a[0]), Z.ecke(i, b[0])
            first(g, (p[0], a[1], p[1]), (q[0], b[1], q[1]))
    for i, S in ((1, XE), (2, X3), (3, X2[:5] + X2[10:]), (4, X1)):
        gauben_m(g, Z.W[i], S, raum=i)
    gauben_a(g, N2, [X2[5] + .1, X2[7], X2[9] - .1])
    gauben_a(g, N3, [X3R[0], X3R[2]])
    n = (YFI - YTR) / (TIEFE / 2 + .45)
    # freie Stirnen der höheren Risalitdächer
    for w, (a, b) in ((N2, R2), (N3, R3)):
        for s, q in ((a, -1), (b, 1)):
            t = w.t[0]
            F = -TIEFE / 2
            g.poly('PutzCreme', [_r(w, s, 20.3, 0), _r(w, s, YTR + .30, .20), _r(w, s, YFI, F), _r(w, s, YKN - .1, -.75), _r(w, s, 20.3, -.70)], n=(t[0] * q, 0, t[1] * q), age=.35, ash=0)
            g.tube('Zink', [_r(w, s, YTR + .03, .45), _r(w, s, YFI + .03, F)], .05, 5, **N0)
    for w, a, b, y, e in ((N1, 1, N1.L - 1, 24.6, -1.15), (N2, 1, R2[0] - .5, 24.6, -1.15), (N2, R2[1] + .5, N2.L - 1, 24.6, -1.15), (N2, R2[0] + .5, R2[1] - .5, 24.3, -.10), (N3, .5, R3[0] - .5, 24.6, -1.15), (N3, R3[1] + .5, N3.L - 1, 24.6, -1.15)):
        fang(g, _r(w, a, y, e), _r(w, b, y, e))
    for w, s, b in ((N1, 9.0, -6.6), (N1, 30.0, -6.4), (N2, 14.0, -6.8), (N2, 45.0, -6.5), (N3, 12.0, -6.6)):
        x, z = w.xz(s, b)
        kamin(g, x + OX, z + OZ, 29.0, 32.6, .55, .40, math.degrees(math.atan2(w.t[0][1], w.t[0][0])))
    for i in (2, 3, 4):
        for s in (6.0, Z.W[i].L - 6.0):
            blitz(g, Z.pt(i, s, -TIEFE / 2, YFI + .1))


def hoefe(g):
    """Hofseiten; hinter angebauten Querflügeln bleibt die Wand geschlossen"""
    inv = lambda w, x, z: float((np.array(P_(x, z)) - np.array(w.xz(0, 0))) @ np.array(w.t[0]))
    for w, n in ((H1, 7), (H2, 13), (H3, 5)):
        X = [w.L * (i + .5) / n for i in range(n)]
        ops, frei = [], set()
        zu = {id(H1): ((704.8, 231.1), (715.5, 235.5)), id(H2): ((733.4, 244.3), (744.0, 249.5)), id(H3): ((778.0, 267.6), (791.0, 275.0))}[id(w)]
        a, b = inv(w, *zu[0]) - .9, inv(w, *zu[1]) + .9
        voll = {i for i, s in enumerate(X) if a < s < b}
        if w is H2:                                                                      # hofseitige Mündung der Durchfahrt
            x, z = N2.xz(TOR, -TIEFE)
            s = inv(H2, x + OX, z + OZ)
            o = Op(s, 2 * RB, .9, YK, 'arch')
            ops = [o]
            archivolte(g, H2, o, ra=.42, vor=.05, alt=.45)
            frei = {(0, i) for i, q in enumerate(X) if abs(q - s) < 2.3}
        hofzeile(g, w, X, frei, ops, voll=voll)
    g.dach('Pflaster', [_r(N2, TOR - RB, 1.27, .1), _r(N2, TOR + RB, 1.27, .1), _r(N2, TOR + RB, 1.27, -TIEFE), _r(N2, TOR - RB, 1.27, -TIEFE)], age=.55, ash=1.0)


def kollision(g):
    R = lambda *P: [P_(*p) for p in P]
    g.kol(R((797.1, 264.7), (791.0, 275.0), (764.4, 259.5), (769.7, 248.8)), .5, 24.0)
    g.kol(R((720.8, 224.8), (715.5, 235.5), (686.9, 223.8), (680.6, 208.3)), .5, 24.0)
    a, b = TOR - RB, TOR + RB
    for s0, s1, y0 in ((0, a, .5), (b, N2.L, .5), (a, b, 4.8)):
        g.kol([N2.xz(s0, 0), N2.xz(s0, -TIEFE), N2.xz(s1, -TIEFE), N2.xz(s1, 0)], y0, 24.0)
    s = X2[7]
    g.kol([N2.xz(s - 6.5, 1.4), N2.xz(s - 6.5, 0), N2.xz(s + 6.5, 0), N2.xz(s + 6.5, 1.4)], 7.1, 8.45)


@gehoben(HOEHEN)
def bau():
    g = Geo()
    front(g)
    gesimse(g)
    dach(g)
    hoefe(g)
    kollision(g)
    umfaerben(g, 'Stone', 'SteinRat')               # brauner als an der Ostfront
    umfaerben(g, 'Biber', 'BiberNeu')               # die Dächer sind neu gedeckt und leuchten orangerot
    return g
