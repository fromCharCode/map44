"""Gemeinsame Bauglieder des Schauspielhauses: Hauskoordinaten, Höhen, Fensterarten, Gesimse, Mansarddächer, Gauben.

Eigenes Koordinatensystem: a läuft an der Hauptfront zur Ostra-Allee von Süden (Postplatz) nach Norden, b steht nach Osten zum Zwinger
hinaus (das Haus liegt bei negativem b), y Meter über der Spielnull. Grundriss aus LoD2, Achsen und Höhen aus sechs gelösten Fotos.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
import kurlaender as ku
from kurlaender import _r, ab
from akademielib import ABC, schrift
from landhauslib import fang
from kanzleihaus import patch, first
from taschenlib import versatz

T_, N_ = np.array([-.4757513, -.87957984]), np.array([.87957984, -.4757513])
_O = np.array([138.155, -209.92])
B0 = -22.0                                                         # Hauspunkt (0, B0) ist der Nullpunkt des Modells
OX, OZ = (float(v) for v in _O + B0 * N_)
OY = 0.0


def E_(a, b):
    p = a * T_ + (b - B0) * N_
    return (float(p[0]), float(p[1]))


def h_(a, b, y):
    x, z = E_(a, b)
    return (x, y, z)


def W_(*P, **k):
    """Wand durch Hauspunkte (a, b), von außen gesehen links nach rechts"""
    return Wand([E_(*p) for p in P], **k)


PW, ST, SH, HF, RB = 'PutzWeiss', 'SteinOcker', 'SteinWeiss', 'SprosseWeiss', 'RohrBraun'
KW, KP, KG, KT = dict(age=.12, ash=0), dict(age=.18, ash=0), dict(age=.30, ash=0), dict(age=.48, ash=0)
KS, KQ, KD = dict(age=.34, ash=0), dict(age=.30, ash=1.0), dict(age=.72, ash=0)     # Sandstein glatt, mit Quaderfugen, dunkel gewittert
FUSS, YG = -2.6, 3.15                                              # Unterkante, Oberkante des Gurtgesimses
G1, G2 = 7.05, 10.95                                               # Teilungen der Wandflächen zwischen den Fensterreihen
YT = 13.30                                                         # Unterkante des Traufgesimses
FF = {1: (4.10, 6.15), 2: (8.36, 9.76), 3: (12.07, 12.95)}         # Vorderhaus
FS = {0: (1.15, 2.48), 1: (4.28, 6.22), 2: (7.75, 9.62), 3: (11.38, 12.86)}       # Südflügel
MA = ([.58, .16, -.42, -1.18], [13.86, 14.20, 15.05, 17.00])       # Mansarde: Abstand vor der Wand, Höhe
KNICK, FIRST = 17.0, 21.0
M = -.30                                                           # Mittelachse der Hauptfront
AX = [M + 3.80 * k for k in range(-3, 4)]

# Buchstaben, die der Inschrift der Akademie fehlten
_A, _O2, _U = ABC['A'], ABC['O'], ABC['U']
for z, q in (('Ä', _A), ('Ö', _O2), ('Ü', _U)):
    m_ = q[0] / 2
    ABC.setdefault(z, (q[0], list(q[1]) + [[(m_ - .17, 1.14), (m_ - .10, 1.14)], [(m_ + .10, 1.14), (m_ + .17, 1.14)]]))
ABC.setdefault('u', (.46, [[(.04, .68), (.04, .16), (.14, 0), (.30, 0), (.42, .14)], [(.42, .68), (.42, 0)]]))
ABC.setdefault('k', (.44, [[(.04, 1.0), (.04, 0)], [(.40, .68), (.06, .30)], [(.16, .40), (.44, 0)]]))
ABC.setdefault('v', (.44, [[(0, .68), (.22, 0), (.44, .68)]]))
ABC.setdefault('&', (.64, [[(.62, .02), (.16, .66), (.16, .88), (.28, 1.0), (.42, .88), (.40, .72), (.06, .36), (.04, .14), (.20, 0), (.38, .04), (.60, .36)]]))


def korb(c, w, y0, y1, rise, n=16):
    """Öffnung mit gedrücktem Korbbogen"""
    o = Op(c, w, y0, y1, 'arch', n=n)
    o.rise, o.top = rise, y1 + rise
    return o


def flaeche(g, w, s0, s1, y0, y1, d0, d1, k=KP, faces='flrtb', mat=PW):
    g.box(w, s0, s1, y0, y1, d0, d1, mat, faces=faces, **k)


def gurt(g, P, prof, mat=PW, k=KG, blech=None, caps=True, holz=RB):
    """Gesims entlang des Hauszugs P (a, b), bei blech = Oberkante mit Abdeckung"""
    Q = [E_(*p) for p in P]
    g.sweep(mat, Q, prof, caps=caps, **k)
    if blech:
        e = max(x for x, _ in prof)
        g.sweep(holz, Q, [(.0, blech + .045), (e + .012, blech + .008), (e + .012, blech - .012)], caps=False, **N0)


def figur(g, name, w, s, y, d, sk=1.0, mat=PW, yaw=0.0):
    """Figur vor die Wand setzen, Blick nach außen"""
    x, z = w.xz(s, d)
    g.fig(name, x, y, z, w.yaw(s) + yaw, sk, mat)


# ---------------------------------------------------------------- Fenster
def fz(g, w, s, y0, y1, d=0.0, br=.98, fas=.145, raum=0, quer=None, reihen=(3, 2), spal=4, bank='schmal', mat=SH, tief=.20, licht=None):
    """weißes Sprossenfenster im Sandsteingewände. quer = Lage des Kämpferholzes (Anteil), bank: schmal, breit (Sohlbank steht seitlich über), None"""
    o = Op(s, br, y0, y1)
    g.raum = raum
    fr = [(fas, 0), (fas, .035), (.02, .035), (0, .020)]
    g.fenster(w, o, tief, d=d, frame=fr, mat=mat, cols=2, rows=1, bar=.075, rahmen=.055, glas='GlasHaus', holz=HF, **KG)
    g.raum = 0
    if quer:
        q = y0 + (y1 - y0) * quer
        a, b = reihen
        Y = [y0 + (q - y0) * i / a for i in range(1, a)] + [q + (y1 - q) * i / b for i in range(1, b)]
    else:
        q, n = None, sum(reihen) if isinstance(reihen, tuple) else reihen
        Y = [y0 + (y1 - y0) * i / n for i in range(1, n)]
    ku.verglast(g, w, o, d - tief + .02, spal, Y, q, .032, HF)
    b = br / 2 + fas
    if bank:
        flaeche(g, w, s - b, s + b, y0 - .15, y0, d, d + .035, KG, 'flrb', mat)
        wangen(g, w, s - b, s + b, y0 - .15, y0, d, d + .035, mat, faces='t', **KG)
        g.box(w, s - br / 2 - .01, s + br / 2 + .01, y0 - .03, y0 + .012, d - .14, d + .06, RB, faces='flrt', **N0)
    if bank == 'breit':
        e = b + .06
        g.sweep(mat, [(s - e, d), (s + e, d)], [(.02, y0 - .27), (.06, y0 - .25), (.11, y0 - .19), (.13, y0 - .18), (.13, y0 - .13), (.02, y0 - .11)], w=w, caps=True, **KG)
    return o


def putzfeld(g, w, s, br, y0, y1, d, vor=.022):
    """flach aufgesetztes Putzfeld unter den Fenstern"""
    flaeche(g, w, s - br / 2, s + br / 2, y0, y1, d, d + vor, KP, 'flrtb')


def blendbogen(g, w, s, y, r, d, ohr=.10, vor=.035, mat=PW):
    """halbrunde Putzleiste über dem Gewände mit kurzen waagerechten Ohren"""
    P = [(s - r - ohr, y)] + [(s - r * math.cos(a), y + r * .92 * math.sin(a)) for a in np.linspace(0, math.pi, 15)] + [(s + r + ohr, y)]
    g.sweep(mat, P, [(.030, d), (.030, d + vor), (-.012, d + vor), (-.030, d + .008), (-.030, d)], w=w, plane='v', caps=True, **KP)


def lisene(g, w, s0, s1, y0, y1, d, vor=.045):
    flaeche(g, w, s0, s1, y0, y1, d, d + vor, KW, 'flr')


def wandfelder(g, w, s0, s1, ops, d, y0=YG - .05, y1=YT + .05, mat=PW, k=KW):
    lochwand(g, w, s0, s1, y0, y1, ops, d=d, mat=mat, **k)


def fallrohr(g, w, s, d=0.0, y1=13.0, y0=-1.6, gurt_=YG, aus=.30):
    """rotbraunes Regenrohr, um das Gurtgesims gekröpft, am Fuß ein Gussstück"""
    r = .060
    x = [(y1 + .80, .50), (y1 + .42, .46), (y1 - .15, .13)]
    if gurt_ is not None and y0 < gurt_ - 1:
        x += [(gurt_ + .30, .13), (gurt_ + .02, .13 + aus), (gurt_ - .42, .13 + aus), (gurt_ - .72, .13)]
    x.append((y0, .13))
    g.tube(RB, [_r(w, s, y, d + e) for y, e in x], r, 8, **N0)
    g.box(w, s - .13, s + .13, y1 + .30, y1 + .62, d + .30, d + .56, RB, **N0)
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(y0 + 1.3, y1 - .4, 2.3):
        if gurt_ is None or abs(y - gurt_) > .8:
            g.lathe(RB, w.xz(s, d + .13), [(r + .016, y), (r + .016, y + .05)], 8, **N0)
    g.grp = vor


def wandlaterne(g, w, s, y, d=0.0):
    """hohe zylindrische Theaterlaterne vor einer Eisenplatte; y = Mitte des Glases"""
    x, z = w.xz(s, d + .34)
    P = [(s - .10, y - .98), (s - .10, y - .16), (s + .10, y - .16), (s + .10, y - .98), (s, y - 1.10)]
    g.poly('Eisen', [_r(w, a, b, d + .035) for a, b in P], n=tuple(_nor(w, s)), **N0)
    g.sweep('Eisen', P, [(0, d), (0, d + .035)], w=w, plane='v', closed=True, **N0)
    g.tube('Eisen', [_r(w, s, y - .72, d + .03), _r(w, s, y - .80, d + .18), _r(w, s, y - .72, d + .32), _r(w, s, y - .56, d + .34)], .022, 6, **N0)
    g.tube('Eisen', [_r(w, s, y - .30, d + .03), _r(w, s, y - .42, d + .20), _r(w, s, y - .46, d + .33)], .018, 6, **N0)
    g.lathe('Eisen', (x, z), [(.02, y - .60), (.055, y - .54), (.05, y - .46), (.13, y - .42), (.175, y - .37), (.175, y - .33)], 12, **N0)
    g.lathe('Milchglas', (x, z), [(.145, y - .33), (.165, y + .33)], 12, **N0)
    for i in range(6):
        a = math.radians(60 * i + 30)
        g.tube('Eisen', [(x + .152 * math.cos(a), y - .34, z + .152 * math.sin(a)), (x + .174 * math.cos(a), y + .34, z + .174 * math.sin(a))], .011, 4, **N0)
    g.lathe('Eisen', (x, z), [(.17, y + .32), (.225, y + .34), (.225, y + .38), (.14, y + .47), (.12, y + .53), (.05, y + .57), (.035, y + .62), (0, y + .70)], 12, **N0)


def _nor(w, s):
    a, b = _r(w, s, 0, 0), _r(w, s, 0, 1.0)
    return np.array(b) - np.array(a)


# ---------------------------------------------------------------- Dach
TRAUF = [(0, 12.98), (.05, 13.00), (.05, 13.12), (.12, 13.20), (.14, 13.32), (.30, 13.40), (.36, 13.44), (.36, 13.60), (.41, 13.64), (.46, 13.76), (.52, 13.80), (.52, 13.86), (-.10, 13.90)]


def md(y, ma=MA):
    """Abstand der Mansardfläche vor der Wand in Höhe y (nach innen negativ)"""
    return float(np.interp(y, ma[1], ma[0]))


def traufe(g, P, zu=False, rinne=True):
    """weißes Traufgesims, darüber Ziegelfuß und Rinne"""
    Q = [E_(*p) for p in P]
    g.sweep(PW, Q, TRAUF, closed=zu, caps=not zu, **KP)
    if rinne:
        R = [E_(*p) for p in versatz(P, MA[0][0], zu)]
        g.sweep('Biber', R, [(-.10, 13.84), (.02, 13.85), (.02, 13.92)], closed=zu, caps=not zu, age=.5, ash=0)
        g.sweep(RB, R, [(-.16, 14.10), (-.04, 14.05), (.03, 14.08), (.05, 14.18), (.02, 14.18), (-.04, 14.11), (-.18, 14.18)], closed=zu, caps=not zu, **N0)


FASEN = []                                                         # Nummern der Punktpaare abgeschrägter Ecken im Zug


def steil(g, P, ma=MA, zu=False, seiten=None, alt=.36, grate=True, sims=True, fangg=True, fase=None):
    """steile, unten ausschwingende Dachfläche entlang des Zugs P (a, b) mit Grat- und Kehlziegeln und Blechsims am Knick"""
    D, Y = ma
    vs = versatz if fase is None else fase
    n = len(P)
    R = [vs(P, e, zu) for e in D]
    m = n if zu else n - 1
    S = range(m) if seiten is None else seiten
    for i in S:
        j = (i + 1) % n
        for (A, y), (B, z) in zip(zip(R, Y), zip(R[1:], Y[1:])):
            patch(g, h_(*A[i], y), h_(*A[j], y), h_(*B[i], z), h_(*B[j], z), m=1 if z - y < .6 else 3, alt=alt)
    if grate:
        for i in range(n) if zu else range(1, n - 1):
            p, q, s = [np.array(P[(i + e) % n], float) for e in (-1, 0, 1)]
            t0, t1 = (q - p) / np.linalg.norm(q - p), (s - q) / np.linalg.norm(s - q)
            c = t0[0] * t1[1] - t0[1] * t1[0]
            if fase is not None and i in FASEN:
                c = -1.0 if i in FASEN[::2] else 0.0             # abgeschrägte Hausecke: ein Grat für beide Punkte
            for (A, y), (B, z) in zip(zip(R, Y), zip(R[1:], Y[1:])):
                if c < -.3:
                    first(g, h_(*A[i], y + .02), h_(*B[i], z + .02))
                elif c > .3:                                       # Blechkehle
                    g.tube(RB, [h_(*A[i], y + .015), h_(*B[i], z + .015)], .07, 5, **N0)
    if sims:
        g.sweep(RB, [E_(*p) for p in R[-1]], [(-.02, Y[-1] - .10), (.07, Y[-1] - .06), (.10, Y[-1] + .02), (.10, Y[-1] + .08), (-.25, Y[-1] + .14)], closed=zu, caps=not zu, **N0)
    if fangg:
        y = Y[0] + .62
        F = vs(P, md(y, ma), zu)
        for i in S:
            a, b = np.array(h_(*F[i], y)), np.array(h_(*F[(i + 1) % n], y))
            if np.linalg.norm(b - a) > 3:
                c = (b - a) / np.linalg.norm(b - a) * .4
                fang(g, a + c, b - c, .20)
    return R[-1]


def flach(g, A, B, U, V, y0=KNICK + .06, y1=FIRST, alt=.34, m=5):
    """obere Dachfläche: Hauspunkte A-B am Knick, U-V am First"""
    patch(g, h_(*A, y0), h_(*B, y0), h_(*U, y1), h_(*V, y1), m=m, alt=alt)


def grat(g, A, U, y0=KNICK + .06, y1=FIRST):
    first(g, h_(*A, y0 + .02), h_(*U, y1 + .02))


def schleppgaube(g, w, s, d=0.0, br=.92, y0=14.62, h=.78, spal=4, reihen=3, doppel=False):
    """Gaube mit Blechwangen und kleinem, allseits ausschwingendem Ziegeldach. d = Wandebene"""
    b = br / 2 + .15
    v = d + md(y0) + .10                                           # Stirn steht knapp vor der Dachfläche
    o = Op(s, br, y0 + .10, y0 + .10 + h)
    g.raum = 0
    g.fenster(w, o, .10, d=v, frame=None, mat=RB, cols=4 if doppel else 2, rows=1, bar=.06, rahmen=.05, glas='GlasHaus', holz=HF, **N0)
    ku.verglast(g, w, o, v - .08, spal * (2 if doppel else 1), [o.y0 + h * i / reihen for i in range(1, reihen)], None, .028, HF)
    y1 = o.top + .12
    g.panel(w, s - b, s + b, y0 - .12, y1, [o], v, RB, **N0)
    g.box(w, s - b - .05, s + b + .05, y0 - .06, y0 + .05, v, v + .07, RB, faces='flrtb', **N0)
    t = d + md(y1) - .10
    for q in (-1, 1):
        x = s + q * b
        Y = np.linspace(y0 - .12, y1, 4)
        for u, o_ in zip(Y, Y[1:]):
            g.poly(RB, [_r(w, x, u, v), _r(w, x, o_, v), _r(w, x, o_, d + md(o_) - .10), _r(w, x, u, d + md(u) - .10)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)
    # Dach: Traufe ringsum .22 vor, First läuft waagerecht in die Mansarde
    a, f, yf = b + .24, v + .26, y1 + .40
    bk = d + md(yf) - .15
    T = [(s - a, f), (s + a, f), (s + a, t), (s - a, t)]
    A, B_ = _r(w, s - a, y1 + .02, f), _r(w, s + a, y1 + .02, f)
    C, D = _r(w, s + a, y1 + .06, t - .1), _r(w, s - a, y1 + .06, t - .1)
    U, V = _r(w, s, yf, f - .52), _r(w, s, yf, bk)
    patch(g, A, B_, U, U, m=2, alt=.40)
    patch(g, B_, C, U, V, m=2, alt=.40)
    patch(g, D, A, V, U, m=2, alt=.40)
    for p, q in ((A, U), (B_, U), (U, V)):
        first(g, (p[0], p[1] + .02, p[2]), (q[0], q[1] + .02, q[2]))
    g.sweep(RB, [(s - a, t - .05), (s - a, f), (s + a, f), (s + a, t - .05)], [(-.26, y1 - .06), (-.02, y1 - .05), (.0, y1 + .04)], w=w, caps=False, **N0)


def bogengaube(g, w, s, d=0.0, b=3.45, y0=14.20, h=1.72):
    """breite Segmentbogengaube mit vier Fenstern; b = halbe Breite, y0 = Fuß"""
    v = d + md(y0) + .12
    R = (b * b + h * h) / (2 * h)
    f = lambda x, e=0.0: y0 + h - R + math.sqrt(max(0, (R + e) ** 2 - x * x))
    al = math.asin(b / R)
    A = np.linspace(-al, al, 25)
    P = [(s + R * math.sin(a), y0 + h - R + R * math.cos(a)) for a in A]
    # Stirn mit vier Öffnungen, oben dem Bogen folgend
    X = (-2.28, -.80, .80, 2.28)
    q0 = [s + x + e * (.50 if abs(x) < 1 else .46) for x in X for e in (-1, 1)]
    S = sorted(set([p[0] for p in P] + q0))
    for u, o in zip(S, S[1:]):
        m = (u + o) / 2
        i = next((k for k in range(4) if q0[2 * k] <= m <= q0[2 * k + 1]), None)
        yu, yo = f(u - s), f(o - s)
        if i is None:
            g.poly(PW, [_r(w, u, y0, v), _r(w, o, y0, v), _r(w, o, yo, v), _r(w, u, yu, v)], n=tuple(_nor(w, s)), **KP)
        else:
            tu, to = [min(f(x - s, -.24), y0 + 1.34) for x in (u, o)]
            g.poly(PW, [_r(w, u, tu, v), _r(w, o, to, v), _r(w, o, yo, v), _r(w, u, yu, v)], n=tuple(_nor(w, s)), **KP)
            g.poly(PW, [_r(w, u, y0, v), _r(w, o, y0, v), _r(w, o, y0 + .18, v), _r(w, u, y0 + .18, v)], n=tuple(_nor(w, s)), **KP)
    for k in range(4):
        a, e = q0[2 * k], q0[2 * k + 1]
        ta, te = [min(f(x - s, -.24), y0 + 1.34) for x in (a, e)]
        K = [(a, y0 + .18), (a, ta), (e, te), (e, y0 + .18)]
        g.sweep(PW, K, [(0, v), (0, v - .16)], w=w, plane='v', closed=True, **KG)
        z = v - .13
        g.raum = 0
        g.rect(w, a, e, y0 + .18, min(ta, te), z, 'GlasHaus', **N0)
        if abs(ta - te) > .02:
            hi, lo_ = (a, e) if ta > te else (e, a)
            g.poly('Eisen', [_r(w, *p, z) for p in ((a, min(ta, te)), (e, min(ta, te)), (hi, max(ta, te)))], n=tuple(_nor(w, s)), **N0)
        g.sweep(HF, K, [(0, z), (0, z + .05), (-.05, z + .05), (-.05, z)], w=w, plane='v', closed=True, **N0)
        c = (a + e) / 2
        g.box(w, c - .04, c + .04, y0 + .18, min(ta, te) + abs(ta - te) / 2, z, z + .06, HF, faces='flr', **N0)
        for x in ((a + c) / 2, (c + e) / 2):
            g.box(w, x - .013, x + .013, y0 + .18, min(ta, te) + .25 * abs(ta - te), z, z + .03, HF, faces='flr', **N0)
        for i in range(1, 4):
            y = y0 + .18 + 1.16 * i / 4
            if y < min(ta, te):
                g.box(w, a, e, y - .013, y + .013, z, z + .03, HF, faces='ftb', **N0)
    g.sweep(PW, P, [(.10, v - .1), (.10, v + .10), (.03, v + .10), (.0, v + .05), (-.13, v + .05), (-.16, v)], w=w, plane='v', caps=True, **KG)
    g.box(w, s - b - .10, s + b + .10, y0 - .10, y0 + .02, v - .1, v + .10, PW, faces='flrt', **KG)
    # gewölbtes Dach: zieht sich von der Stirn waagerecht bis in die Mansarde
    Q = [(s + (R + .11) * math.sin(a), y0 + h - R + (R + .11) * math.cos(a)) for a in A]
    V, N, U = np.zeros((25, 2, 3)), np.zeros((25, 2, 3)), np.zeros((25, 2, 2))
    for i, ((x, y), a) in enumerate(zip(Q, A)):
        for j, e in enumerate((v + .12, min(v, d + md(min(y, 16.9)) - .25))):
            V[i, j], U[i, j] = _r(w, x, y, e), (x, e)
            N[i, j] = np.array([w.t[0][0], 0, w.t[0][1]]) * math.sin(a) + np.array([0, math.cos(a), 0])
    g.grid(RB, V, N, U, **N0)
    g.sweep(RB, Q, [(.015, v + .02), (.015, v + .13), (-.03, v + .13)], w=w, plane='v', **N0)


def schornstein(g, a, b, y0, y1, la=.45, lb=.45, mat=PW):
    P = [E_(a + i * la, b + j * lb) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    P = P if flaeche2(P) < 0 else P[::-1]
    g.sweep(mat, P, [(0, y0), (0, y1 - .3), (.05, y1 - .26), (.05, y1 - .1), (0, y1 - .06), (0, y1)], closed=True, **KT)
    g.poly('Zink', [(x, y1, z) for x, z in P], n=(0, 1, 0), **N0)


def deckel(g, ring, y, mat='Blechdeck', alt=.4):
    """flache Dachinnenfläche über dem Hausring (a, b)"""
    deck(g, mat, [E_(*p) for p in ring], y, age=alt, ash=1.0)


FD = 20.85                                                         # Flachdach beiderseits des Zuschauerhauses
AT, AH, AF = 14.35, 21.70, 18.50                                   # Dachterrasse über den Seitenwänden: Höhe, Rückwand; Beginn des Flachdachs


def zwischentrakt(g, q, hinten):
    """Süd (q = -1) und Nord (q = 1): Dachterrasse hinter der Seitenwand, dahinter weiße Wand und Ziegelschräge bis zum Flachdach am Zuschauerhaus.

    Höhen und Kanten nach der Befliegung vom November 2024; Fenster der Terrassenwand sinngemäß."""
    v, h = -14.25, -20.35 if q < 0 else -20.90
    w = W_((-AH, h), (-AH, v)) if q < 0 else W_((AH, v), (AH, h))
    ops = [fz(g, w, w.L * (i + .5) / 3, 14.80, 15.72, br=.98, reihen=2) for i in range(3)]
    wandfelder(g, w, 0, w.L, ops, 0, AT - .4, 16.10)
    g.sweep(RB, [w.xz(0), w.xz(w.L)], [(0, 16.04), (.16, 16.08), (.20, 16.16), (.20, 16.22), (-.12, 16.26)], caps=True, **N0)
    u = lambda a, b, y: h_(q * a, b, y)
    vo = -7.2
    P = [(AH + .10, hinten), (AH + .10, vo)] if q < 0 else [(AH + .10, vo), (AH + .10, hinten)]
    o = [(AF, b) for a, b in P]
    patch(g, u(*P[0], 16.22), u(*P[1], 16.22), u(*o[0], FD + .02), u(*o[1], FD + .02), m=5, alt=.36)
    first(g, u(*o[0], FD + .05), u(*o[1], FD + .05))
    # Terrasse mit Attika aus Blech, hinten schließt der Flügel an
    deckel(g, [(q * 25.10, v + .2), (q * AH, v + .2), (q * AH, h - .5), (q * 25.10, h - .5)], AT)
    s = W_((-25.15, h), (-25.15, v)) if q < 0 else W_((25.15, v), (25.15, h))
    g.box(s, 0, s.L, 14.05, AT + .55, -.30, .16, PW, faces='flrt', **KP)
    r = W_((-24.85, v), (-24.85, h)) if q < 0 else W_((24.85, h), (24.85, v))
    g.rect(r, 0, r.L, AT, AT + .55, 0, PW, **KP)
    g.sweep(RB, [(0, .16), (s.L, .16)], [(-.02, AT + .50), (.05, AT + .52), (.05, AT + .59), (-.52, AT + .64)], w=s, caps=True, **N0)
    # Giebelwand am Ende der Mansarde des Vorderhauses
    E = [md(y) for y in MA[1]]
    Q = [h_(q * (25.15 + e), v - .01, y) for e, y in zip(E, MA[1])] + [h_(q * AH, v - .01, 17.05), h_(q * AH, v - .01, 13.9)]
    g.poly(PW, Q, n=(-N_[0], 0, -N_[1]), age=.4, ash=0)
    # Flachdach bis an das Zuschauerhaus
    if q < 0:                                                      # überdeckt den Rand des tieferen Technikdachs
        hinten -= .75
        e = W_((-16.6, hinten), (-AF, hinten))
        g.rect(e, 0, e.L, FD - .6, FD, 0, 'Zink', **N0)
    D = [(q * AF, vo - .1), (q * 11.4, vo - .1), (q * 11.4, -24.4), (q * 16.6, -24.4), (q * 16.6, hinten), (q * AF, hinten)]
    deckel(g, D, FD)


def ring(*P):
    return [E_(*p) for p in P]


# ---------------------------------------------------------------- weiße Flügel (Süd- und Nordflügel, Rundbau)
GW = [(0, 2.72), (.03, 2.74), (.03, 2.90), (.08, 2.95), (.13, 3.03), (.16, 3.05), (.16, 3.12), (-.18, 3.17)]     # weißes Gurtgesims


def weissgurt(g, P, zu=False):
    Q = [E_(*p) for p in P]
    g.sweep(PW, Q, GW, closed=zu, caps=not zu, **KG)
    g.sweep(RB, Q, [(.172, 3.10), (.172, 3.14), (-.18, 3.19)], closed=zu, caps=False, **N0)


def lage(w, a, b):
    """Wandkoordinate des Hauspunkts (a, b) auf einer geraden Wand"""
    x, z = E_(a, b)
    x0, z0 = w.xz(0, 0)
    return (x - x0) * w.t[0][0] + (z - z0) * w.t[0][1]


def fluegelachse(g, w, s, d=0.0, br=.98, bogen_=True, reihen=(1, 2, 3), feld_=True, H=FS):
    """Normalachse der weißen Flügel: Fenster mit Sprossen, Putzbogen über dem zweiten Obergeschoss, Feld zwischen erstem und zweitem"""
    ops = []
    if 1 in reihen:
        ops.append(fz(g, w, s, *H[1], d=d, br=br, quer=.66, reihen=(4, 2), bank='breit', raum=0))
    if 2 in reihen:
        ops.append(fz(g, w, s, *H[2], d=d, br=br, quer=.66, reihen=(4, 2), raum=0))
        if bogen_:
            blendbogen(g, w, s, H[2][1] + .20, br / 2 + .02, d)
    if 3 in reihen:
        ops.append(fz(g, w, s, *H[3], d=d, br=br, reihen=5, raum=0))
    if feld_ and 1 in reihen and 2 in reihen:
        putzfeld(g, w, s, br + .28, H[1][1] + .28, H[2][0] - .22, d)
    return ops


def sockel(g, w, s0, s1, y, d=0.0, ops=(), mat=SH):
    """niedriger Steinsockel, an Türen und Kellerfenstern unterbrochen"""
    x = s0
    for o in sorted(ops, key=lambda o: o.a):
        if o.y0 < y - .02:
            if o.a - .14 > x:
                g.box(w, x, o.a - .14, FUSS, y, d, d + .05, mat, faces='flrt', **KT)
            x = o.b + .14
    if s1 > x:
        g.box(w, x, s1, FUSS, y, d, d + .05, mat, faces='flrt', **KT)


def kellerbogen(g, w, s, y0=-1.02, y1=-.10, br=1.02, d=0.0, tief=.26):
    """Korbbogenfenster im Sockelgeschoss"""
    o = Op(s, br, y0, y1 - .34, 'seg', .34)
    g.raum = 2
    g.fenster(w, o, tief, d=d, frame=[(.12, 0), (.12, .03), (.02, .03), (0, .02)], mat=SH, cols=2, rows=1, bar=.06, rahmen=.05, glas='GlasHaus', holz=HF, **KG)
    g.raum = 0
    ku.verglast(g, w, o, d - tief + .02, 4, [y0 + (y1 - y0) * i / 4 for i in (1, 2, 3)], None, .028, HF)
    return o


def ovalfenster(g, w, s, y, rx=.38, ry=.30, d=0.0):
    o = Op(s, 2 * rx, y - ry, y + ry, 'oval', n=20)
    g.raum = 2
    g.fenster(w, o, .20, d=d, frame=[(.17, 0), (.17, .04), (.12, .06), (.03, .035), (0, .02)], mat=SH, cols=2, rows=2, bar=.035, rahmen=.045, glas='GlasHaus', holz=HF, **KG)
    g.raum = 0
    return o


def haustuer(g, w, s, br, y0, y1, d=0.0, mat='TuerHolz'):
    """einfache Brettertür in Steinrahmen"""
    o = Op(s, br, y0, y1)
    g.fenster(w, o, .26, d=d, frame=[(.14, 0), (.14, .04), (.02, .04), (0, .02)], mat=SH, cols=1, rows=1, bar=0, rahmen=0, glas='TuerDunkel', holz='TuerDunkel', sill=False, **KG)
    tuer(g, w, s, br, y0, y1, d - .24, 1, 3, mat, .09)
    return o


def schiefzylinder(g, w, s, y, r, d0, d1, mat=RB):
    """Rundfenstergaube mit Blechtonne"""
    o = Op(s, 2 * r - .22, y - r + .11, y + r - .11, 'oval', n=18)
    g.fenster(w, o, .10, d=d1, frame=[(.11, -.02), (.11, .03), (0, .02)], mat=mat, cols=2, rows=2, bar=.035, rahmen=.04, glas='GlasHaus', holz=HF, **N0)
    A = np.linspace(0, 2 * math.pi, 19)
    V = np.array([[_r(w, s + r * math.cos(a), y + r * math.sin(a), e) for e in (d0, d1)] for a in A])
    c = np.array([_r(w, s, y, e) for e in (d0, d1)])
    N = V - c[None]
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    g.grid(mat, V, N, np.stack(np.meshgrid(A * r, [d0, d1], indexing='ij'), -1), **N0)


def docke4(g, w, s, d, y0, h, r=.085, mat=SH, k=KG):
    """vierkantige Docke der Balustraden, Seiten parallel zur Brüstung"""
    t = w.t[int(np.clip(np.searchsorted(w.c, s, side='right') - 1, 0, len(w.t) - 1))]
    x, z = w.xz(s, d)
    pr = [(.95, 0), (.95, .10), (.62, .15), (.62, .20), (.95, .34), (1.0, .42), (.86, .56), (.55, .74), (.55, .80), (.92, .86), (.92, 1.0)]
    for q in range(4):
        c, e = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]
        u = np.array([t[0] * c - t[1] * e, t[1] * c + t[0] * e])   # Richtung der Seitenfläche
        n = np.array([-u[1], u[0]])
        R = np.array([p[0] * r for p in pr])
        Y = np.array([y0 + p[1] * h for p in pr])
        V = np.array([[(x + n[0] * a + f * u[0] * a, y, z + n[1] * a + f * u[1] * a) for f in (-1, 1)] for a, y in zip(R, Y)])
        dr, dy = np.gradient(R), np.gradient(Y)
        l = np.hypot(dr, dy)
        N = np.array([[(n[0] * b / m, -a / m, n[1] * b / m)] * 2 for a, b, m in zip(dr, dy, l)])
        g.grid(mat, V, N, np.stack(np.meshgrid(Y, [0, 2 * r], indexing='ij'), -1), **k)


def balustrade4(g, w, s0, s1, y0, h, d, posten, br=.95, dicke=.34, step=.36, mat=SH, k=KG, enden=(True, True)):
    """Balustrade mit Vierkantdocken entlang der (gekrümmten) Wand; posten = Mitten der breiten Postamente"""
    a, b = d - dicke / 2, d + dicke / 2
    q = np.linspace(s0, s1, max(2, int((s1 - s0) / .5)))
    for lo_, hi, e in ((y0, y0 + .16, .03), (y0 + h - .17, y0 + h, .04)):
        Q = [w.xz(s, b) for s in q] + [w.xz(s, a) for s in q[::-1]]
        g.sweep(mat, Q, [(0, lo_), (e, lo_ + .03), (e, hi - .03), (0, hi)], closed=True, **k)
        for y, n in ((hi, 1.0), (lo_, -1.0)):                      # Oberseite und Unterseite, die Riegel stehen frei über der Wand
            V = np.array([[_r(w, s, y, a), _r(w, s, y, b)] for s in q])
            g.grid(mat, V, np.broadcast_to([0, n, 0], V.shape), np.stack(np.meshgrid(q, [a, b], indexing='ij'), -1), **k)
    P = [p for p in posten]
    for p in P:
        g.box(w, p - br / 2, p + br / 2, y0, y0 + h + .02, a - .05, b + .05, mat, faces='flrt', **k)
        inn = [_r(w, x, y, a - .05) for x, y in ((p + br / 2, y0), (p - br / 2, y0), (p - br / 2, y0 + h + .02), (p + br / 2, y0 + h + .02))]
        g.poly(mat, inn, n=tuple(-_nor(w, p)), **k)
        g.sweep(mat, [w.xz(p - br / 2, a - .05), w.xz(p - br / 2, b + .05), w.xz(p + br / 2, b + .05), w.xz(p + br / 2, a - .05)], [(0, y0 + h - .16), (.035, y0 + h - .13), (.035, y0 + h - .02), (0, y0 + h + .02)], closed=True, **k)
    K = [s0 - (0 if enden[0] else 0)] + [x for p in P for x in (p - br / 2, p + br / 2)] + [s1]
    if lmlib.GROB:                                                # in den Fernstufen Kästchen bzw. ein geschlossenes Band
        for u, v in zip(K[::2], K[1::2]):
            if lmlib.FLACH:
                fuellband(g, w, u, v, y0 + .15, y0 + h - .16, d, mat=mat, **k)
                continue
            n = int(round((v - u) / step))
            for s in [u + (v - u) * (i + .5) / n for i in range(n)]:
                g.box(w, s - .065, s + .065, y0 + .15, y0 + h - .16, d - .065, d + .065, mat, faces='flr', **k)
        return
    vor, g.grp = g.grp, 'nah'
    for u, v in zip(K[::2], K[1::2]):
        n = int(round((v - u) / step))
        for i in range(n):
            docke4(g, w, u + (v - u) * (i + .5) / n, d, y0 + .15, h - .31, mat=mat, k=k)
    g.grp = vor
