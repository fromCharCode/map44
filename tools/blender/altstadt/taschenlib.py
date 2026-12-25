"""Gemeinsame Bauglieder des Taschenbergpalais: Koordinaten, Geschosshöhen, Fensterarten, Gesimse, Mansarddach, Gauben, Schornsteine.

Eigenes Koordinatensystem: a läuft an der Hauptfront von Osten nach Westen (0 = Mittelachse), b von der Hauptfront nach Norden zum
Taschenberg (die Höfe und Flügel liegen bei negativem b), y Meter über der Spielnull. Grundriss aus LoD2, Achsen und Höhen aus fünf
gemeinsam gelösten Fotos.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
import kurlaender as ku
from kurlaender import _r, ab, flaeche, feldrahmen
import landhauslib as lh
from landhauslib import bogendach, fang
from kanzleihaus import patch, first

OX, OZ, OY = 397.28, -182.62, 0.0
T_, N_ = np.array([-.9623788, -.27171134]), np.array([.27171134, -.9623788])


def E_(a, b):
    p = a * T_ + b * N_
    return (float(p[0]), float(p[1]))


def h_(a, b, y):
    x, z = E_(a, b)
    return (x, y, z)


def W_(*P):
    """Wand durch Hauspunkte (a, b), von außen gesehen links nach rechts"""
    return Wand([E_(*p) for p in P])


CR, OR, GB, HF, BL = 'PutzKur', 'PutzOrange', 'PutzTasch', 'FensterBraun', 'Feldlinie'
ORN, GBN = 'PutzOrangeNut', 'PutzTaschNut'
KW, KP, KG, KT, KF = dict(age=.12, ash=0), dict(age=.17, ash=0), dict(age=.32, ash=0), dict(age=.46, ash=0), dict(age=.12, ash=1.0)
FUSS, YS = -1.75, -1.05                                            # Unterkante, Oberkante des glatten Sockels
F0, F1, F2, F3 = (-.24, 1.46), (3.86, 6.12), (8.14, 10.33), (13.32, 14.95)
G1, G2, G3, YA, YF, YK = 2.80, 7.32, 12.10, 15.90, 16.72, 17.40    # Oberkanten: Gurtgesimse, Architrav, Fries, Kranzgesims
BR = 1.13
KNICK, FIRST = 23.95, 28.62
MA = ([.62, .16, -.30, -2.55], [17.42, 17.74, 18.40, 23.35])        # Mansarde: Abstand vor der Wand, Höhe

GURT = lambda y: [(0, y - .27), (.045, y - .25), (.06, y - .19), (.14, y - .15), (.155, y - .06), (.19, y - .03), (.19, y), (0, y + .035)]
ARCH = [(0, 15.50), (.03, 15.51), (.03, 15.60), (.055, 15.61), (.055, 15.74), (.085, 15.75), (.12, 15.80), (.14, 15.87), (.14, 15.90), (0, 15.93)]
KRANZ = [(0, 16.62), (.05, 16.64), (.07, 16.72), (.16, 16.79), (.18, 16.84), (.36, 16.87), (.38, 16.90), (.38, 17.06), (.43, 17.09), (.47, 17.18), (.56, 17.29), (.58, 17.37), (0, 17.42)]


def gurt(g, P, prof, mat=CR, k=KG, blech=None, caps=True):
    """Gesims entlang des Hauszugs P (a, b), bei blech = Oberkante mit Abdeckung"""
    Q = [E_(*p) for p in P]
    g.sweep(mat, Q, prof, caps=caps, **k)
    if blech:
        e = max(x for x, _ in prof)
        g.sweep('Zink', Q, [(.0, blech + .045), (e + .012, blech + .008), (e + .012, blech - .012)], caps=False, **N0)


# ---------------------------------------------------------------- Fenster
REIHEN = {0: (3, 3), 1: (3, 3), 2: (3, 3), 3: (2, 2)}
GESCH = {0: F0, 1: F1, 2: F2, 3: F3}


def glasfen(g, w, s, f, d, br=BR, tief=.20, raum=3, yy=None, fas=0, vorn=0, reihen=None):
    """Kreuzstockfenster mit sechs oder vier Scheiben je Flügel"""
    y0, y1 = yy or GESCH[f]
    return ku.stock(g, w, s, br, y0, y1, d, tief=tief, fas=fas, vorn=vorn, spal=4, reihen=reihen or REIHEN[f], quer=y0 + (y1 - y0) * .53, raum=raum, bank=False, rahmen=.05, holz=HF, mat=CR, kp=KP)


def rahmenfen(g, w, s, f, d, br=BR, fas=.23, vorn=.05, bank=True, ohren=True, raum=3, yy=None, reihen=None, zink=True):
    """weiß gerahmtes Fenster mit Ohren und Sohlbank. Rückgabe: Öffnung"""
    y0, y1 = yy or GESCH[f]
    o = glasfen(g, w, s, f, d, br, raum=raum, yy=yy, reihen=reihen)
    b = br / 2
    for q in (-1, 1):
        x0, x1 = sorted((s + q * b, s + q * (b + fas)))
        flaeche(g, w, x0, x1, y0 - .02, y1 + fas, d, d + vorn, KP, 'flr')
        if ohren:
            x0, x1 = sorted((s + q * (b + fas), s + q * (b + fas + .045)))
            flaeche(g, w, x0, x1, y1 + fas - .42, y1 + fas, d, d + vorn, KP, 'flrtb')
    flaeche(g, w, s - b, s + b, y1, y1 + fas, d, d + vorn, KP, 'fb')
    wangen(g, w, s - b - fas, s + b + fas, y1, y1 + fas, d, d + vorn, CR, faces='t', **KP)
    if bank:
        e = b + fas + .06
        g.sweep(CR, [(s - e, d), (s + e, d)], [(.04, y0 - .15), (.07, y0 - .13), (.09, y0 - .07), (.15, y0 - .05), (.15, y0 - .015), (0, y0 + .005)], w=w, caps=True, **KP)
    if zink:
        g.box(w, s - b - .01, s + b + .01, y0 - .03, y0 + .012, d - .12, d + .16, 'Zink', faces='flrt', **N0)
    return o


def linien(g, w, s0, s1, y0, y1, d, oben=True, unten=False, br=.022):
    """feine rötlichbraune Einfassung der Putzfelder, wie gemalt"""
    vor, g.grp = g.grp, 'nah'
    k = dict(age=0, ash=0)
    for s in (s0, s1):
        g.box(w, s - br / 2, s + br / 2, y0, y1, d, d + .004, BL, faces='f', **k)
    for y, m in ((y1, oben), (y0, unten)):
        if m:
            g.box(w, s0, s1, y - br / 2, y + br / 2, d, d + .004, BL, faces='f', **k)
    g.grp = vor


def feld(g, w, s0, s1, y0, y1, d, vor=.03, mat=CR, k=KP):
    """erhabenes Putzfeld"""
    flaeche(g, w, s0, s1, y0, y1, d, d + vor, k, 'flrtb', mat)


def leiste(g, w, s0, s1, y0, y1, aus, d, mat=CR, k=KP):
    """profiliertes waagerechtes Band"""
    h = y1 - y0
    g.sweep(mat, [(s0, d), (s1, d)], [(0, y0), (aus * .35, y0 + .12 * h), (aus * .5, y0 + .45 * h), (aus * .9, y0 + .60 * h), (aus, y0 + .75 * h), (aus, y0 + .95 * h), (0, y1)], w=w, caps=True, **k)


def figur(g, name, w, s, y, d, sk=1.0, mat=CR, yaw=0.0):
    x, z = w.xz(s, d)
    g.fig(name, x, y, z, w.yaw(s) + yaw, sk, mat)


def facher(g, w, s, d, y1=F0[1], br=BR, mat=BL):
    """Keilfugen über den Erdgeschossfenstern der schlichten Fronten"""
    vor, g.grp = g.grp, 'nah'
    f, y0 = .018, y1 + .24
    for t in (-.80, -.42, .42, .80):
        P = [(s + t * .62, y0), (s + t * 1.02, y0 + .62)]
        q = np.array([P[1][0] - P[0][0], P[1][1] - P[0][1]])
        q = np.array([-q[1], q[0]]) / np.linalg.norm(q) * f / 2
        g.poly(mat, [_r(w, x + e * q[0], y + e * q[1], d + .004) for (x, y), e in ((P[0], -1), (P[1], -1), (P[1], 1), (P[0], 1))], n=(w.n[0][0], 0, w.n[0][1]), age=0, ash=0)
    g.box(w, s - .82, s + .82, y0 + .61, y0 + .63, d, d + .004, mat, faces='f', age=0, ash=0)
    g.grp = vor


def kellerluke(g, w, s, d, y=-1.42):
    vor, g.grp = g.grp, 'nah'
    g.box(w, s - .24, s + .24, y - .11, y + .11, d, d + .012, 'Eisen', faces='flrtb', **N0)
    g.grp = vor


def eckquader(g, w, s0, s1, d, y0=YS, y1=15.50, ecke=(0, 0), vor=.05, mat=GBN):
    """genutete Hausecke; die Lagerfugen zeichnet der Werkstoff"""
    for u, v in ((y0, G1 - .27), (G1 + .02, G2 - .27), (G2 + .02, G3 - .27), (G3 + .02, y1)):
        if v > u:
            flaeche(g, w, s0 - vor * ecke[0], s1 + vor * ecke[1], u, v, d, d + vor, KF, 'flr', mat)


def sockelband(g, w, s0, s1, d, tueren=(), vor=.05):
    """glatter weißer Sockel, setzt an Türen aus; tueren = [(s, halbe Breite)]"""
    E = [s0] + [e for s, b in sorted(tueren) for e in (s - b, s + b)] + [s1]
    for a, b in zip(E[::2], E[1::2]):
        if b - a > .02:
            flaeche(g, w, a, b, FUSS, YS, d - .05, d + vor, KT, 'flrt')


def waende(g, w, s0, s1, ops, d, mats=(GBN, GB, GB, GB), y1=16.62):
    """die vier Geschosswände mit ihren Öffnungen; Türen reichen bis zum Boden"""
    for (u, v), m in zip(((FUSS, G1), (G1, G2), (G2, G3), (G3, y1)), mats):
        O = [o for o in ops if u - .6 < o.y0 and o.top < v + .01 and o.top > u]
        O = [ab(o, u + .002) if o.y0 < u + .002 else o for o in O]
        lochwand(g, w, s0, s1, u, v, O, d=d, mat=m, **(KF if m.endswith('Nut') else KW))


def fallrohr(g, w, s, d=0.0, y1=16.9, y0=-1.4, mat='Zink', gurte=(G3, G2, G1)):
    """Regenrohr, das um die Gesimse gekröpft ist; gurte = Oberkanten der umgangenen Gurtgesimse von oben nach unten"""
    r = .055
    x = [(y1 + .45, .60), (y1 + .10, .56), (y1 - .55, .13)]
    for y in gurte:
        x += [(y + .25, .13), (y - .05, .27), (y - .42, .13)]
    x.append((y0, .13))
    g.tube(mat, [_r(w, s, y, d + e) for y, e in x], r, 7, **N0)
    vor, g.grp = g.grp, 'nah'
    for y in [h for h in (-.6, 1.2, 4.2, 6.0, 8.6, 10.9, 13.4, 15.2) if h < y1 - .8]:
        g.lathe(mat, w.xz(s, d + .13), [(r + .016, y), (r + .016, y + .05)], 7, **N0)
    g.lathe('Eisen', w.xz(s, d + .13), [(r + .012, y0 - .02), (r + .012, y0 + 1.1), (r, y0 + 1.12)], 8, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Rundbogenfenster der Höfe
def bogen(g, w, s, br, y0, y1, d, fas=.20, ohren=True, raum=3, gitter=None, bank=True):
    """Rundbogenfenster mit weißem Gewände, Kämpferstücken und Fächer; gitter = Brüstungshöhe des goldenen Gitters"""
    r = br / 2
    yk = y1 - r
    g.raum = raum
    o = Op(s, br, y0, yk, 'arch', n=16 if br > 1 else 10)
    tief = .22
    g.fenster(w, o, tief, d=d, frame=[(fas, 0), (fas, .05), (fas * .5, .06), (.02, .045), (0, .03)], mat=CR, cols=2, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=HF, **KP)
    g.raum = 0
    z = d - tief + .02
    n = 4 if (yk - y0) > 1.9 else 3
    ym = y0 + (yk - y0) * (.5 if n == 4 else .34)
    for y in (yk, ym):
        g.box(w, o.a, o.b, y - .038, y + .038, z, z + .07, HF, faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.box(w, s + q * br / 4 - .013, s + q * br / 4 + .013, y0, yk, z, z + .03, HF, faces='flr', **N0)
    for i in range(1, n):
        y = y0 + (yk - y0) * i / n
        if abs(y - ym) > .06:
            g.box(w, o.a, o.b, y - .013, y + .013, z, z + .03, HF, faces='ftb', **N0)
    ri = r * .55
    g.sweep(HF, [(s + ri * math.cos(a), yk + ri * math.sin(a)) for a in np.linspace(math.pi, 0, 11)], [(.012, z), (.012, z + .03), (-.012, z + .03), (-.012, z)], w=w, plane='v', **N0)
    for a in (math.pi * .2, math.pi * .4, math.pi * .6, math.pi * .8):
        g.tube(HF, [_r(w, s + e * math.cos(a), yk + e * math.sin(a), z + .018) for e in (ri, r - .04)], .012, 4, **N0)
    g.grp = vor
    if ohren:
        for q in (-1, 1):
            x0, x1 = sorted((s + q * (r + fas - .01), s + q * (r + fas + .05)))
            flaeche(g, w, x0, x1, yk - .10, yk + .04, d, d + .055, KP, 'flrtb')
    if gitter:
        goldgitter(g, w, s, br, y0, y0 + gitter, d - .04)
        flaeche(g, w, s - r - fas, s + r + fas, y0 - .42, y0 - .02, d, d + .05, KP, 'flr')
    elif bank:
        e = r + fas + .05
        g.sweep(CR, [(s - e, d), (s + e, d)], [(.03, y0 - .14), (.07, y0 - .10), (.12, y0 - .06), (.12, y0 - .01), (0, y0 + .005)], w=w, caps=True, **KP)
        g.box(w, s - r, s + r, y0 - .03, y0 + .010, d - .12, d + .13, 'Zink', faces='flrt', **N0)
    return o


def goldgitter(g, w, s, br, y0, y1, d):
    """vergoldetes Brüstungsgitter: Rahmen, Palmette in der Mitte, Volutenpaare"""
    vor, g.grp = g.grp, 'nah'
    b, h = br / 2 - .015, y1 - y0
    p = lambda x, y: _r(w, s + x, y0 + y, d)
    t = lambda P, r=.012: g.tube('Gold', [p(*q) for q in P], r, 4, **N0)
    for y in (.03, h):
        t([(-b, y), (b, y)], .018)
    for q in (-1, 1):
        t([(q * b, 0), (q * b, h)], .016)
        for cx, cy, r, a0, dr in ((.30, .62, .17, 2.4, -5.6), (.66, .38, .17, -.7, 5.6), (.62, .74, .09, 2.0, -5.0), (.86, .70, .08, -2.0, 5.0)):
            r = r * min(h, .62) / .62
            A = np.linspace(0, 1, 13)
            t([(q * (cx * b + r * (1 - .75 * u) * math.cos(a0 + dr * u)), cy * h + r * (1 - .75 * u) * math.sin(a0 + dr * u)) for u in A])
        t([(0, .03), (q * .16 * b, .30 * h), (q * .40 * b, .22 * h), (q * b, .60 * h)])
        for a in (.35, .75, 1.15):                                 # Palmettenblätter
            t([(0, .18 * h), (q * .30 * h * math.cos(a) * 1.1, .18 * h + .62 * h * math.sin(a)), (q * .42 * h * math.cos(a) * 1.1, .18 * h + .60 * h * math.sin(a))], .013)
    t([(0, .03), (0, .92 * h)], .014)
    g.grp = vor


# ---------------------------------------------------------------- Dach
# Außenumriss des ganzen Hauses (außen = links der Laufrichtung) und der Innenhof
AUSSEN = [(-24.585, -16.1), (-24.585, 0), (24.585, 0), (24.585, -18.0), (42.53, -18.03), (42.56, -.73), (57.04, -.77), (56.94, -33.68), (56.88, -56.78), (42.40, -56.73), (42.47, -34.58),
          (28.35, -34.54), (28.10, -57.36), (-17.03, -56.61), (-33.30, -55.67), (-43.85, -54.90), (-56.86, -54.13), (-57.56, -20.91), (-57.90, -.96), (-43.43, -.72), (-43.20, -16.2)]
INNEN = [(16.1, -18.0), (-16.9, -18.0), (-18.44, -33.6), (-18.7, -42.8), (15.7, -43.1), (17.1, -34.5)]
LICHT = [(-42.1, -34.2), (-42.4, -42.75), (-33.0, -42.9), (-32.7, -33.8)][::-1]      # kleiner Lichthof im Ostteil


def versatz(P, e, zu=False):
    """Hauszug (a, b) um e nach außen versetzen, außen = links der Laufrichtung; Enden offener Züge rechtwinklig"""
    P = [np.array(p, float) for p in P]
    n = len(P)
    S = [(P[i], P[(i + 1) % n]) for i in range(n if zu else n - 1)]
    M = []
    for a, b in S:
        t = (b - a) / np.linalg.norm(b - a)
        M.append((t, np.array([-t[1], t[0]])))
    out = []
    for i in range(n):
        if not zu and i in (0, n - 1):
            out.append(tuple(P[i] + e * M[0 if i == 0 else -1][1]))
            continue
        n0, n1 = M[i - 1][1], M[i % len(M)][1]
        out.append(tuple(P[i] + e * (n0 + n1) / max(.25, 1 + n0 @ n1)))
    return out


def md(y):
    """Abstand der Mansardfläche vor der Wand in Höhe y (nach innen negativ)"""
    return float(np.interp(y, MA[1], MA[0]))


def mansarde(g, P, seiten, alt=.36, knick=True, rinne=True, fangg=True, auf=True):
    """steile Dachfläche über den Seiten (Nummern) des geschlossenen Umrisses P mit Rinne und weißem Gesims am Knick.
    auf = Rinne liegt auf dem Ziegelfuß, darunter bleibt ein Streifen Ziegel sichtbar"""
    D, Y = MA
    n = len(P)
    R = [versatz(P, e, True) for e in D]
    for i in seiten:
        for (A, y), (B, z) in zip(zip(R, Y), zip(R[1:], Y[1:])):
            j = (i + 1) % n
            patch(g, h_(*A[i], y), h_(*A[j], y), h_(*B[i], z), h_(*B[j], z), m=1 if z - y < 1 else 4, alt=alt)
    Z = []                                                         # zusammenhängende Züge
    for i in seiten:
        if Z and Z[-1][-1] == i:
            Z[-1].append(i + 1)
        else:
            Z.append([i, i + 1])
    if len(Z) > 1 and Z[-1][-1] == n and Z[0][0] == 0:
        Z = [Z[-1][:-1] + [n + k for k in Z[0]]] + Z[1:-1]
    for z in Z:
        ring = len(z) == n + 1
        idx = z[:-1] if ring else z
        Q = lambda e: [E_(*versatz(P, e, True)[k % n]) for k in idx]
        if rinne and auf:
            g.sweep('Zink', Q(0), [(.12, 17.76), (.24, 17.72), (.31, 17.76), (.33, 17.86), (.30, 17.86), (.24, 17.79), (.10, 17.86)], closed=ring, caps=not ring, **N0)
            g.sweep('Biber', Q(0), [(.50, 17.36), (.64, 17.36), (.64, 17.43)], closed=ring, caps=not ring, age=.5, ash=0)
        elif rinne:
            g.sweep('Zink', Q(0), [(.56, 17.36), (.68, 17.36), (.74, 17.41), (.76, 17.50), (.73, 17.50), (.68, 17.42), (.58, 17.44)], closed=ring, caps=not ring, **N0)
        if knick:
            g.sweep(CR, Q(D[-1]), [(-.05, 23.28), (.05, 23.31), (.07, 23.44), (.17, 23.52), (.19, 23.64), (.28, 23.74), (.31, 23.84), (.05, 23.93), (-.15, 23.97), (-.151, 23.40)], closed=ring, caps=not ring, **KP)
        else:
            g.sweep('Zink', Q(D[-1]), [(-.02, 23.30), (.06, 23.32), (.06, 23.42), (-.30, 23.50)], closed=ring, caps=not ring, **N0)
        for k in (idx if ring else idx[1:-1]):                     # Grate mit Firstziegeln an den ausspringenden Ecken
            p, q, s = [np.array(P[(k + e) % n]) for e in (-1, 0, 1)]
            t0, t1 = (q - p) / np.linalg.norm(q - p), (s - q) / np.linalg.norm(s - q)
            if t0[0] * t1[1] - t0[1] * t1[0] < -.3:
                for (A, y), (B, zz) in zip(zip(R, Y), zip(R[1:], Y[1:])):
                    first(g, h_(*A[k % n], y + .02), h_(*B[k % n], zz + .02))
        if fangg:
            F = versatz(P, md(18.50), True)
            for u, v in zip(idx, idx[1:] + (idx[:1] if ring else [])):
                a, b = np.array(h_(*F[u % n], 18.50)), np.array(h_(*F[v % n], 18.50))
                if np.linalg.norm(b - a) > 3:
                    c = (b - a) / np.linalg.norm(b - a) * .4
                    fang(g, a + c, b - c, .20)
    return R


def walmdach(g, R, f0, f1, y0=KNICK, y1=FIRST, alt=.34, reihen=True):
    """flaches Oberdach über dem Viereck R (a, b) mit First f0-f1; R beginnt an der Langseite, die f0 zum Anfang hat"""
    A, B, C, D = [h_(*p, y0) for p in R]
    u, v = h_(*f0, y1), h_(*f1, y1)
    Q = [E_(*p) for p in R]                                        # Blechschürze unter der Traufe: Das Flachdach daneben liegt einen halben Meter tiefer
    g.sweep('Zink', Q if flaeche2(Q) < 0 else Q[::-1], [(-.04, y0 - .66), (-.04, y0 - .02), (.01, y0 - .01), (.01, y0 + .02)], closed=True, smooth=False, **N0)
    patch(g, A, B, u, v, m=6, alt=alt)
    patch(g, C, D, v, u, m=6, alt=alt)
    patch(g, B, C, v, v, m=6, alt=alt)
    patch(g, D, A, u, u, m=6, alt=alt)
    up = lambda p: (p[0], p[1] + .02, p[2])
    first(g, up(u), up(v))
    for p, q in ((A, u), (D, u), (B, v), (C, v)):
        first(g, up(p), up(q))


def gaube(g, w, s, d, y0=18.55, br=1.02, h=1.62, art='gerade', mat='Zink', aufsatz=None):
    """Mansardgaube mit Stichbogenfenster, seitlichen Voluten am Fuß und gebogener Verdachung auf Ohren.
    art 'prunk' = die reicher gerahmten der Hauptfront, 'gerade' = die einfachen der Flügel"""
    b, yb = br / 2 + .24, y0 + .22
    rise = .15
    o = Op(s, br, yb, yb + h - rise, 'seg', rise)
    g.fenster(w, o, .13, d=d, frame=[(.12, 0), (.12, .04), (.03, .04), (0, .02)], mat=CR, cols=2, rows=1, bar=.04, rahmen=.05, glas='GlasHaus', holz=HF, **KP)
    ku.verglast(g, w, o, d - .11, 4, [yb + h * f for f in (.20, .40, .80)], yb + h * .60, .025, HF)
    S = np.linspace(s - b, s + b, 5 if lmlib.GROB else 11)
    H = yb + h + .26 - .24 * ((S - s) / b) ** 2
    ku._stirn(g, w, s, d, o, (S, H), y0 - .15)
    leiste(g, w, s - b - .04, s + b + .04, y0 - .06, y0 + .09, .10, d)
    yo = float(H[0])
    for q in (-1, 1):                                              # Wangen bis in die Dachfläche
        x = s + q * b
        Y = np.linspace(y0 - .15, yo, 2 if lmlib.GROB else 5)
        for u, v in zip(Y, Y[1:]):
            g.poly(CR if art == 'gerade' else mat, [_r(w, x, u, d), _r(w, x, v, d), _r(w, x, v, md(v) - .12), _r(w, x, u, md(u) - .12)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
        flaeche(g, w, *sorted((s + q * (b - .02), s + q * (b + .13))), yo - .10, yo + .04, d - .05, d + .15, KG, 'flrtb', CR)
        if art == 'prunk':                                         # Volute am Gaubenfuß
            g.scheibe(w, s + q * (b + .10), y0 + .20, [(.15, d - .10), (.15, d + .02), (.11, d + .04), (.07, d + .01), (.05, d + .05), (0, d + .06)], 12, CR, **KP)
            g.sweep(CR, [(s + q * (b + .20), y0 + .26), (s + q * (b + .08), y0 + .52), (s + q * (b + .03), y0 + .95)][::q], [(.04, d - .10), (.04, d + .02), (-.06, d + .02)], w=w, plane='v', caps=True, **KP)
    ku._haube(g, w, s, d, S, H, 2.2, .11, mat)
    if aufsatz:
        flaeche(g, w, s - .20, s + .20, float(H[len(H) // 2]) + .08, float(H[len(H) // 2]) + .24, d - .30, d + .14, KP, 'flrt', CR)
        figur(g, aufsatz, w, s, float(H[len(H) // 2]) + .24, d - .08, .95)


def kastengaube(g, w, s, d, y0=18.75, br=1.05, h=1.25):
    """schlichte Blechgaube der jüngeren Südteile mit flachem Dach"""
    b, yb = br / 2 + .10, y0 + .12
    o = Op(s, br, yb, yb + h)
    g.fenster(w, o, .10, d=d, frame=None, mat=CR, cols=2, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=HF, **KP)
    g.panel(w, s - b, s + b, y0 - .1, yb + h + .14, [o], d, 'Zink', **N0)
    y = yb + h + .14
    for q in (-1, 1):
        x = s + q * b
        Y = np.linspace(y0 - .1, y, 4)
        for u, v in zip(Y, Y[1:]):
            g.poly('Zink', [_r(w, x, u, d), _r(w, x, v, d), _r(w, x, v, md(v) - .12), _r(w, x, u, md(u) - .12)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)
    e = md(y + .1) - .2
    g.poly('Zink', [_r(w, s - b - .07, y, d + .10), _r(w, s + b + .07, y, d + .10), _r(w, s + b + .07, y + .10, e), _r(w, s - b - .07, y + .10, e)], n=(0, 1, 0), **N0)
    g.box(w, s - b - .07, s + b + .07, y - .09, y, d, d + .10, 'Zink', faces='flrb', **N0)


def rundgaube(g, w, s, d, y0):
    lh.rundgaube(g, w, s, d, y0, wange=CR)


def kamin(g, a, b, y0, y1, la=.62, lb=.50, mat=CR):
    """weiß geputzter Schornsteinkopf mit Fußblech, Gesims und Abdeckplatte"""
    P = [E_(a + i * la, b + j * lb) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    P = P if flaeche2(P) < 0 else P[::-1]
    g.sweep('Zink', P, [(.05, y0), (.05, y1 - 1.55), (0, y1 - 1.50)], closed=True, **N0)
    g.sweep(mat, P, [(0, y1 - 1.55), (0, y1 - .52), (.05, y1 - .49), (.05, y1 - .40), (.12, y1 - .34), (.13, y1 - .24), (.02, y1 - .20), (.02, y1 - .04)], closed=True, **KT)
    g.sweep('Zink', P, [(.03, y1 - .05), (.05, y1 - .01), (-.10, y1 + .03)], closed=True, **N0)
    g.poly('Zink', [(x, y1 + .03, z) for x, z in P], n=(0, 1, 0), **N0)
    g.box(Wand([E_(a - la, b + lb), E_(a + la, b + lb)]), .25, 2 * la - .25, y1 - 1.25, y1 - .65, 0, .012, 'Eisen', faces='f', **N0)


def verflacht(g, ring, y=23.46, mat='Blechdeck', loecher=(), alt=.4):
    """flache Dachinnenfläche"""
    deck(g, mat, [E_(*p) for p in ring], y, [[E_(*p) for p in l] for l in loecher], age=alt, ash=1.0)


# ---------------------------------------------------------------- schlichte Fronten der Flügel
def strassentuer(g, w, s, br, y1, d, glas=True, mat='TuerHolz'):
    """Ladentür mit weißem Gewände: verglaster Flügel mit Oberlicht oder Holztür. Rückgabe: Öffnung"""
    z, y0 = d - .30, FUSS + .22
    b = br / 2
    if glas:
        g.raum = 4
        g.rect(w, s - b, s + b, y0, y1, z, 'GlasHaus', **N0)
        g.raum = 0
        for x in (s - b, s - .035, s + b - .07):
            g.box(w, x, x + .07, y0, y1, z, z + .06, HF, faces='flr', **N0)
        for y, h in ((y0, .16), (y1 - .55, .08), (y1 - .07, .07)):
            g.box(w, s - b, s + b, y, y + h, z, z + .06, HF, faces='ftb', **N0)
    else:
        tuer(g, w, s, br, y0, y1, z, 2 if br > 1.05 else 1, 3, mat)
    g.sweep(CR, [(s - b, FUSS), (s - b, y1), (s + b, y1), (s + b, FUSS)], [(.20, d), (.20, d + .05), (.0, d + .045), (0, z)], w=w, plane='v', caps=True, **KP)
    g.box(w, s - b, s + b, FUSS, y0, z, d + .02, 'Platten', faces='ft', **KT)
    return Op(s, br, FUSS, y1)


def schlicht(g, w, s0, s1, X, d=0.0, eg=None, felder=True, faecher=True, br=BR, kunst=GB, nut=GBN, geschosse=(0, 1, 2, 3), fas=.20, bogen3=()):
    """Front ohne Bauschmuck: weiß gerahmte Fenster, feine Feldlinien. eg = Kennbuchstabe je Achse:
    f Fenster, b bodentiefes Fenster, t Ladentür, h Holztür, r Rundbogentor, - nichts; bogen3 = Achsen mit Rundbogenfenster oben"""
    eg = eg or 'f' * len(X)
    ops, tr = [], []
    for i, s in enumerate(X):
        for f in geschosse:
            if f == 0:
                a = eg[i]
                if a == 'f':
                    ops.append(rahmenfen(g, w, s, 0, d, br, fas=fas, ohren=False, raum=4))
                elif a == 'b':
                    ops.append(rahmenfen(g, w, s, 0, d, br, fas=fas, ohren=False, raum=4, yy=(-1.04, F0[1]), reihen=(4, 3), bank=False))
                elif a in 'th':
                    ops.append(strassentuer(g, w, s, br + .06, F0[1] + .02, d, a == 't'))
                    tr.append((s, br / 2 + .23))
                elif a == 'r':
                    o = Op(s, 1.70, FUSS, .75, 'arch', n=14)
                    g.panel(w, s - .85, s + .85, FUSS + .2, 1.60, [], d - .32, 'TuerHolz', **N0)
                    g.box(w, s - .03, s + .03, FUSS + .2, 1.6, d - .32, d - .26, 'TuerHolz', faces='flr', **N0)
                    g.box(w, s - .85, s + .85, .70, .80, d - .32, d - .24, 'TuerHolz', faces='ftb', **N0)
                    g.sweep(CR, [(s - .85, FUSS), (s - .85, .75)] + [(s + .85 * math.cos(u), .75 + .85 * math.sin(u)) for u in np.linspace(math.pi, 0, 13)][1:-1] + [(s + .85, .75), (s + .85, FUSS)],
                            [(.20, d), (.20, d + .05), (0, d + .045), (0, d - .32)], w=w, plane='v', caps=True, **KP)
                    ops.append(o)
                    tr.append((s, 1.05))
                if faecher and a != 'r' and a != '-':
                    facher(g, w, s, d, br=br)
            elif f == 3 and i in bogen3:
                ops.append(bogen(g, w, s, .98, 13.05, 15.05, d, fas=.16, ohren=False))
            else:
                ops.append(rahmenfen(g, w, s, f, d, br, fas=fas, ohren=False))
    waende(g, w, s0, s1, ops, d, (nut, kunst, kunst, kunst))
    sockelband(g, w, s0, s1, d, tr)
    if felder:
        E = sorted(X)
        for f, u, v in ((1, G1, G2 - .27), (2, G2, G3 - .27), (3, G3, 15.50)):
            if f not in geschosse:
                continue
            y0, y1 = GESCH[f]
            for i, s in enumerate(E):
                l = min(1.02, (s - E[i - 1]) / 2 - .06 if i else 1.02, (E[i + 1] - s) / 2 - .06 if i + 1 < len(E) else 1.02)
                linien(g, w, s - l, s + l, u + .12, v - .10, d, False)
                if v - y1 > .70:
                    linien(g, w, s - .62, s + .62, y1 + .34, v - .14, d, True, True)
                if y0 - u > .90:
                    linien(g, w, s - .62, s + .62, u + .16, y0 - .28, d, True, True)
    return ops


def zugsimse(g, P, blech=True):
    """alle durchlaufenden Gesimse einer Front entlang des Hauszugs P"""
    for y in (G1, G2, G3):
        gurt(g, P, GURT(y), blech=y if blech else None)
    gurt(g, P, ARCH, blech=YA if blech else None)
    gurt(g, P, KRANZ)


# ---------------------------------------------------------------- Rückfront der beiden offenen Höfe
def hoffront(g, a0, b0, a1, b1, br0, br1, br2, prunk):
    """Rückfront eines Hofs zwischen (a0, b0) links und (a1, b1) rechts: drei Bogenachsen zwischen gequaderten Lisenen, an beiden Enden
    geschwungene Rundungen mit Altan darüber. br0, br1 = Ansatz der Rundung an den Seitenwänden (b), br2 = b der Rückwand;
    prunk = Westhof mit Schriftzug und Wappenattika. Rückgabe: Wand, Mitte"""
    am = (a0 + a1) / 2
    L = [(0, 0), (.42, .28), (.82, 1.05), (1.42, 2.25), (2.07, 3.25), (2.97, 4.05), (3.77, 4.48)]
    k0, k1 = (br0 - br2) / 4.65, (br1 - br2) / 4.65
    f0, f1 = (am - 4.60 - a0) / 4.38, (a1 - am - 4.60) / 4.38
    li = [(am - 4.60 - x * f0, br2 + y * k0) for x, y in L] + [(a0, br0)]
    re = [(am + 4.60 + x * f1, br2 + y * k1) for x, y in L] + [(a1, br1)]
    fein = lambda P: [tuple(p) for p in lh_kurve(P)]
    li, re = fein(li), fein(re)
    P = li[::-1] + re                                              # Zug von links nach rechts
    w = Wand([E_(*p) for p in P], True)
    m, s = 0.0, 0.0
    for i in range(len(P) - 1):
        l = math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])
        if P[i][0] <= am <= P[i + 1][0]:
            m = s + (am - P[i][0]) / max(1e-6, P[i + 1][0] - P[i][0]) * l
        s += l
    sl, sr = m - 4.60, m + 4.60
    ops = []
    for q in (-1, 0, 1):
        s = m + q * 2.97
        ops.append(bogen(g, w, s, 1.46, 3.24, 6.72, 0, gitter=.74))
        ops.append(bogen(g, w, s, 1.46, 7.80, 11.10, 0, gitter=.48))
        o = Op(s, 1.26, 13.95 - .63, 13.95 + .63, 'oval', n=20)
        g.fenster(w, o, .20, d=0, frame=[(.26, 0), (.26, .05), (.20, .07), (.06, .05), (0, .03)], mat=CR, cols=2, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=HF, **KP)
        vor, g.grp = g.grp, 'nah'
        for e in (-.31, .31):
            h = math.sqrt(.63 ** 2 - e * e)
            g.box(w, s + e - .012, s + e + .012, 13.95 - h, 13.95 + h, -.18, -.15, HF, faces='flr', **N0)
            g.box(w, s - h, s + h, 13.95 + e - .012, 13.95 + e + .012, -.18, -.15, HF, faces='ftb', **N0)
        g.box(w, s - .63, s + .63, 13.94, 13.965, -.18, -.15, HF, faces='ftb', **N0)
        g.grp = vor
        ops.append(o)
        if q:
            ops.append(bogen(g, w, s, 1.46, -.95, 1.80, 0, raum=4, ohren=False))
        for y0, y1 in ((G1, G2 - .27), (G2, G3 - .27), (G3, 15.5)):
            for e in (-1, 1):
                linien(g, w, s + e * 1.22 - .001, s + e * 1.22 + .001, y0 + .12, y1 - .12, 0, False)
    figur(g, 'lh_bogen', w, m, 5.99 - .02, .04, .80)
    figur(g, 'ta_kart', w, m, 6.55, .06, .62)
    figur(g, 'lh_bogen', w, m, 10.37 - .02, .04, .80)
    figur(g, 'ku_troph_m', w, m, 11.42, .06, .72)
    # Bogentor mit Kartusche
    tb, ty, th = 1.42, 1.05, .52
    o = Op(m, 2 * tb, FUSS, ty, 'seg', th)
    ops.append(o)
    C = [(m - tb, FUSS), (m - tb, ty)] + [(float(x), float(o.hi(x))) for x in np.linspace(m - tb + .03, m + tb - .03, 13)] + [(m + tb, ty), (m + tb, FUSS)]
    g.sweep(CR, C, [(.30, 0), (.30, .06), (.20, .11), (.12, .07), (.02, .06), (0, .03), (0, -.36)], w=w, plane='v', caps=True, **KP)
    g.raum = 4
    g.panel(w, m - tb, m + tb, FUSS + .2, ty + th + .02, [], -.36, 'GlasHaus', **N0)
    g.raum = 0
    for x in (-tb, -.72, -.04, .64, tb - .08):
        g.box(w, m + x, m + x + .08, FUSS + .2, ty + (.0 if abs(x) > 1 else .40), -.36, -.28, 'TuerHolz', faces='flr', **N0)
    for y in (FUSS + .2, .80):
        g.box(w, m - tb, m + tb, y, y + .14, -.36, -.28, 'TuerHolz', faces='ftb', **N0)
    figur(g, 'ta_kart_portal', w, m, 1.50, .06, .86)
    for e in (-1, 1):
        figur(g, 'ta_wein', w, m + (1.46 if e > 0 else -.40), 2.22, .05, .92)
        wandlaterne_klein(g, w, m + e * 1.95, 1.55)
    # Rundungen: drei Fenster, von der Lisene zur Seitenwand breiter
    for q, sc, L_ in ((-1, sl, sl), (1, sr, w.L - sr)):
        for t, b in ((.165, .74), (.475, .94), (.80, 1.16)):
            s = sc + q * t * L_
            blind = q < 0 and b < 1 and prunk
            ops.append(bogen(g, w, s, b, 3.55, {.74: 6.0, .94: 6.35, 1.16: 6.62}[b], 0, fas=.15))
            if blind:                                              # im Westhof ist das schmale Fenster links oben nur aufgemauert
                n = Op(s, b, 8.0, 10.55 - b / 2, 'arch', n=10)
                g.panel(w, n.a, n.b, n.y0, n.top, [], -.12, GB, **KW)
                g.sweep(CR, n.contour(), [(.15, 0), (.15, .05), (0, .045), (0, -.12)], w=w, plane='v', closed=True, **KP)
                ops.append(n)
            else:
                ops.append(bogen(g, w, s, b, 7.95, {.74: 10.4, .94: 10.75, 1.16: 11.0}[b], 0, fas=.15))
            ops.append(bogen(g, w, s, b, -.70, {.74: 1.30, .94: 1.45, 1.16: 1.60}[b], 0, fas=.13, raum=4))
        for t in (.055, .315, .635, .965):
            s = sc + q * t * L_
            for y0, y1 in ((G1, G2 - .27), (G2, G3 - .27)):
                linien(g, w, s - .001, s + .001, y0 + .12, y1 - .12, 0, False)
    for (u, v), mt in zip(((FUSS, G1), (G1, G2), (G2, G3)), (GBN, GB, GB)):
        lochwand(g, w, 0, w.L, u, v, [ab(o, u + .002) if o.y0 < u else o for o in ops if u - .6 < o.y0 and u < o.top < v], d=0, mat=mt, **(KF if mt == GBN else KW))
    r = W_((a0, br2), (a1, br2))                                   # gerade Wand des dritten Obergeschosses
    mr = am - a0
    O3 = [Op(mr + (o.c - m), o.w, o.y0, o.top, 'oval', n=20) for o in ops if o.kind == 'oval']
    for q in (-1, 1):
        O3.append(rahmenfen(g, r, mr + q * 6.10, 3, 0, 1.05, fas=.17, ohren=False))
        O3.append(rahmenfen(g, r, mr + q * 8.0, 3, 0, 1.05, fas=.17, ohren=False)) if mr > 9.2 else None
        linien(g, r, *sorted((mr + q * 5.0, mr + q * 7.1)), G3 + .5, 15.40, 0)
    lochwand(g, r, 0, r.L, G3, 16.62, O3, d=0, mat=GB, **KW)
    for q in (-1, 1):                                              # Seitenwände über dem Altan
        x, bb = (a0, br0) if q < 0 else (a1, br1)
        z = W_((x, bb), (x, br2)) if q < 0 else W_((x, br2), (x, bb))
        o = rahmenfen(g, z, z.L * .52, 3, 0, 1.0, fas=.17, ohren=False)
        lochwand(g, z, 0, z.L, G3 - .3, 16.62, [o], d=0, mat=GB, **KW)
        e0, e1 = sorted((m + q * 3.98, m + q * 4.60))
        for u, v in ((YS, G1 - .27), (G1 + .02, G2 - .27), (G2 + .02, G3 - .27)):
            flaeche(g, w, e0, e1, u, v, 0, .10, KF, 'flr', GBN)
        x0, x1 = sorted((mr + q * 3.98, mr + q * 4.60))
        flaeche(g, r, x0, x1, G3 + .02, 15.50, 0, .10, KF, 'flr', GBN)
        # Altan über der Rundung mit Balustrade
        Z = [p for p in (li if q < 0 else re)]
        ring = Z + [(Z[-1][0], br2)]
        g.poly('Platten', [h_(a, b, G3 + .03) for a, b in ring], n=(0, 1, 0), **KT)
        Q = Z[::-1] if q < 0 else Z
        docken_rund(g, Q, G3 + .02, G3 + 1.02)
    Kz = [(m - 4.60, 0), (m - 4.60, .10), (m - 3.98, .10), (m - 3.98, 0), (m + 3.98, 0), (m + 3.98, .10), (m + 4.60, .10), (m + 4.60, 0)]
    ku_ = [(0, 0)] + [(float(s), 0) for s in w.c if 0 < s < m - 4.65] + Kz + [(float(s), 0) for s in w.c if m + 4.65 < s < w.L] + [(w.L, 0)]
    for y in (G1, G3):
        g.sweep(CR, ku_, GURT(y), w=w, caps=True, **KG)
    # das zweite Gurtgesims schwingt über dem Mittelfenster nach oben
    for teil in ([p for p in ku_ if p[0] < m - 1.45] + [(m - 1.45, 0)], [(m + 1.45, 0)] + [p for p in ku_ if p[0] > m + 1.45]):
        g.sweep(CR, teil, GURT(G2), w=w, caps=True, **KG)
    g.sweep(CR, [(m + 1.45 * u, G2 + .15 * (1 + math.cos(u * math.pi))) for u in np.linspace(-1, 1, 17)], [(.035, 0), (.0, .19), (-.03, .19), (-.06, .155), (-.15, .14), (-.19, .06), (-.27, 0)], w=w, plane='v', caps=True, **KG)
    Kr = [(0, 0)] + [(s - m + mr, e) for s, e in Kz] + [(r.L, 0)]
    for pr in (ARCH, [(-.14, 16.60)] + KRANZ):                       # Kranzgesims reicht hinter die Wand: an der Verkröpfung steht es 10 cm vor
        g.sweep(CR, Kr, pr, w=r, caps=True, **KG)
    # über dem Altan laufen Architrav und Kranzgesims der Seitenwände bis in die Hofecke, sonst steht die Traufe dort offen
    for Q in ([(a0, br0), (a0, br2)], [(a1, br2), (a1, br1)]):
        gurt(g, Q, ARCH, blech=YA, caps=False)
        gurt(g, Q, KRANZ, caps=False)
    sockelband(g, w, 0, w.L, 0, [(m, tb + .30)])
    return w, m, r, mr


def lh_kurve(P, n=4):
    """Hauszug mit Catmull-Rom-Kurve glätten"""
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, e = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3))
    return out + [P[-1]]


def docken_rund(g, P, y0, y1):
    """weiße Balustrade mit gedrehten Docken entlang des Hauszugs P, bündig über der Wand"""
    Q = [E_(*p) for p in P]
    g.sweep(CR, Q, [(-.24, y0), (.02, y0), (.02, y0 + .14), (-.02, y0 + .17), (-.20, y0 + .17), (-.24, y0 + .14)], caps=True, **KT)
    g.sweep(CR, Q, [(-.21, y1 - .14), (-.01, y1 - .14), (.04, y1 - .10), (.05, y1 - .02), (.03, y1), (-.25, y1), (-.27, y1 - .10)], caps=True, **KT)
    w = Wand(Q)
    if lmlib.FLACH:
        return fuellband(g, w, 0, w.L, y0 + .16, y1 - .13, -.11, mat=CR, **KT)
    n = int(w.L / .27)
    h = y1 - y0 - .31
    for i in range(n):
        s = w.L * (i + .5) / n
        if i % 8 == 7 or i in (0, n - 1):
            g.box(w, s - .12, s + .12, y0 + .16, y1 - .13, -.22, .0, CR, faces='flr', **KT)
            continue
        k = [(.055, 0), (.055, .05), (.035, .08), (.045, .16), (.078, .30), (.080, .40), (.055, .60), (.036, .78), (.050, .86), (.036, .89), (.055, .94), (.055, 1.0)]
        g.lathe(CR, w.xz(s, -.11), [(r, y0 + .17 + v * h) for r, v in k], 8, **KT)


def wandlaterne_klein(g, w, s, y):
    """gusseiserne Glockenlaterne auf Wandarm, wie sie um den Hof hängen"""
    g.tube('Eisen', [_r(w, s, y - .45, .02), _r(w, s, y - .50, .25), _r(w, s, y - .38, .42), _r(w, s, y - .25, .42)], .016, 6, **N0)
    x = w.xz(s, .42)
    g.lathe('Eisen', x, [(.02, y - .30), (.085, y - .25), (.095, y - .20)], 10, **N0)
    g.lathe('Milchglas', x, [(.09, y - .20), (.13, y - .05), (.14, y + .10), (.12, y + .18)], 10, **N0)
    g.lathe('Eisen', x, [(.18, y + .17), (.19, y + .20), (.13, y + .27), (.08, y + .38), (.05, y + .42), (.055, y + .48), (.02, y + .51), (.03, y + .56), (0, y + .59)], 10, **N0)
