"""Neues Rathaus, Südflügel zum Dr.-Külz-Ring: Hauptbau von 1952/62 mit Loggienband, Ratskellertrakt und altes Westende.

Siebzehn Achsen zu 4,40 m. a läuft an der Front von Westen nach Osten, d nach außen, y Meter über der Spielnull.
Die Hofseite und das von Bäumen verdeckte Westende sind nach den sichtbaren Teilen gegliedert.
"""
import math
import numpy as np
import gelaende
import lmlib
from lmlib import *
from stadtlib import *
from akademielib import schrift
from landhauslib import fang
from kanzleihaus import first
from rathauslib import *
from rathauslib import _r
from rathausalt import altfront, altgesimse, altgauben, hofzeile
from rathaushof import tor_
from rathaus_ost import gehrung_offen

INFO = {"file": "rathaus_sued.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 45.0, "zelle": 24.0, "boden": 1.5,
        "notes": "Neues Rathaus, Südflügel: Grundriss LoD2, Achsen und Höhen aus Fotos."}
F = W_((657.7, 323.6), (733.1, 329.3))                                                   # Hauptfront
K_ = W_((733.4, 325.9), (761.0, 328.4))                                                 # Ratskellertrakt
A_ = W_((636.4, 318.6), (658.0, 320.3))                                                 # altes Westende
RL, RR = W_((658.0, 320.3), (657.7, 323.6)), W_((733.1, 329.3), (733.4, 325.9))
E2, W2 = W_((761.0, 328.4), (764.3, 322.4)), W_((637.4, 305.8), (636.4, 318.6))
HN, HK, HA = W_((734.3, 313.0), (659.0, 307.4)), W_((750.4, 314.4), (734.3, 313.0)), W_((659.0, 307.4), (650.2, 306.7))
AX = [2.61 + 4.4 * i for i in range(17)]
AK = [2.9 + 4.4 * i for i in range(6)]
MI = AX[8]                                                                               # Mitte des Eingangs
YP, YM = 2.15, 1.42                                                                     # Podest, Vorplatz
YT, YF = 25.7, 36.55
NEIG = (YF - YT) / 8.66
SH = 'SteinHell'
KO = dict(age=.36, ash=1.0)
DUNKEL = .74                                                                             # Fensterrahmen aus dunklem Stein
REIHEN = ((4.45, 7.07, 3), (8.85, 11.40, 3), (13.05, 16.45, 4), (18.30, 20.40, 2))
ANSICHTEN = {
    'front': ((690, 3.2, 372), (696, 13, 326), 58, (150, 42)), 'eingang': ((697, 3.0, 347), (695.4, 5.4, 327), 58, (165, 45)), 'tor': ((693, 3.6, 334.5), (697, 4.6, 326), 66, (165, 45)),
    'keller': ((741, 3.2, 346), (752, 5.0, 327), 62, (150, 42)), 'ecke_o': ((776, 3, 352), (752, 14, 325), 62, (140, 42)), 'west': ((628, 3, 350), (650, 13, 320), 62, (200, 42)),
    'luft': ((676, 58, 384), (702, 18, 318), 46, (150, 42)), 'hof': ((727, 30, 280), (715, 14, 311), 66, (330, 45)), 'loggia': ((700, 24, 344), (704, 24, 327), 50, (165, 45)),
}


# ---------------------------------------------------------------- Hauptfront
def fassade(g):
    seiten_ops = ([], [])
    for i, s in enumerate(AX):
        if i in (7, 8, 9):
            continue
        for j, (y0, y1, n) in enumerate(REIHEN):
            raum = 1 if (i * 7 + j * 5) % 9 == 0 else 0
            seiten_ops[i > 8].append(rf(g, F, s, 1.66, y0, y1, ra=.19, vor=.05, dep=.30, cols=3, rows=n, alt=DUNKEL, bank=.13, raum=raum, kaempfer=False))
    a, b = AX[7] - 2.2, AX[9] + 2.2
    for (s0, s1), ops in zip(((0, a), (b, F.L)), seiten_ops):
        lochwand(g, F, s0, s1, 1.0, 22.80, ops, **KO)
    ops = eingang(g)
    for i in (7, 8, 9):
        ops += dreierfenster(g, F, AX[i], 7.95, 11.35, raum=1, gel=False)
        ops += dreierfenster(g, F, AX[i], 12.25, 20.40, teil=17.10, raum=1 if i == 8 else 0)
    lochwand(g, F, a, b, 1.0, 22.80, ops, **KO)
    for w in (RL, RR):
        g.rect(w, 0, w.L, 1.0, 25.75, 0, 'Stone', **KO)
    # Sockel und Dachgesims unter dem Loggienband
    U = [RL.xz(0, 0), F.xz(0, 0), F.xz(F.L, 0), RR.xz(RR.L, 0)]
    for s0, s1 in ((0, MI - 7.2), (MI + 7.2, F.L)):
        g.sweep('Stone', F.teil(s0, s1), [(.05, 1.0), (.05, 2.95), (.02, 3.0), (0, 3.0)], caps=True, age=.62, ash=1.0)
    g.sweep('Stone', U, [(0, 22.74), (.04, 22.76), (.06, 22.82), (.24, 22.92), (.30, 22.94), (.30, 23.05)], caps=True, age=.60, ash=0)
    g.sweep('BlechDunkel', U, [(.30, 23.05), (.315, 23.05), (.315, 23.075), (-.02, 23.09)], **N0)


def loggia(g):
    """zurückliegendes Fensterband zwischen Pfeilern auf den halben Achsen"""
    zb, y0, y1 = -1.30, 23.07, 25.30
    P = [s - 2.2 for s in AX] + [AX[-1] + 2.2]
    for i, s in enumerate(P):
        a, b = (0.0 if i == 0 else s - .215), (F.L if i == 17 else s + .215)
        g.box(F, a, b, y0, y1, -.45, 0, 'Stone', faces='flr', **KM)
        g.rect(Wand([F.xz(b, -.45), F.xz(a, -.45)]), 0, b - a, y0, y1, 0, 'Stone', **KM)
    for i, s in enumerate(AX):
        g.raum = 1 if i % 6 == 2 else 0
        o = Op(s, 4.10, y0 + .16, y1 - .12)
        g.fenster(F, o, .07, d=zb, frame=None, cols=5, rows=1, bar=.09, rahmen=.08, glas='GlasHaus', holz=WB, sill=False, age=.3, ash=0)
        z = zb - .05
        g.box(F, o.a, o.b, 24.58, 24.64, z, z + .05, WB, faces='ftb', **N0)
        g.panel(F, s - 2.2, s + 2.2, y0, y1, [o], d=zb, mat='BlechDunkel', **N0)
        for e, r in ((23.20, .014), (24.27, .024)):
            g.tube('Eisen', [_r(F, s - 1.985, e, -.16), _r(F, s + 1.985, e, -.16)], r, 5, **N0)
        vor, g.grp = g.grp, 'nah'
        for k in range(1, 27):
            x = s - 1.985 + 3.97 * k / 27
            g.tube('Eisen', [_r(F, x, 23.20, -.16), _r(F, x, 24.27, -.16)], .008, 4, **N0)
        g.grp = vor
    a, b = .02, F.L - .02
    g.poly('Platten', [_r(F, *q) for q in ((a, y0, 0), (b, y0, 0), (b, y0, zb), (a, y0, zb))], n=(0, 1, 0), age=.5, ash=1.0)
    g.poly('Stone', [_r(F, *q) for q in ((a, y1, 0), (b, y1, 0), (b, y1, zb), (a, y1, zb))], n=(0, -1, 0), **KM)
    for s, q in ((a, 1), (b, -1)):                                                       # Stirnwände der Loggia
        v = Wand([F.xz(s, 0), F.xz(s, zb)][::q])
        g.rect(v, 0, v.L, y0, y1, 0, 'Stone', **KM)
    U = [RL.xz(0, 0), F.xz(0, 0), F.xz(F.L, 0), RR.xz(RR.L, 0)]
    g.rect(F, 0, F.L, y1, 25.56, 0, 'Stone', **KM)
    g.sweep('Stone', U, [(0, 25.44), (.03, 25.45), (.06, 25.50), (.34, 25.54), (.36, 25.56), (.36, 25.66)], caps=True, **KM)
    rinne(g, gehrung_offen(U, .36), 25.76)


def eingang(g):
    """drei Rundbogentore unter der Vordachplatte, Inschrift und Balkon"""
    ops = []
    for i in (7, 8, 9):
        s = AX[i]
        o = Op(s, 2.72, YP, 5.34, 'arch', n=26)
        g.raum = 1
        g.fenster(F, o, .55, frame=[(.10, 0), (.10, .03), (.02, .03), (0, 0)], mat='Stone', cols=2, rows=1, bar=.07, rahmen=.09, glas='GlasHaus', holz='Rahmen', sill=False, age=.45, ash=1.0)
        z = -.55 + .02
        g.box(F, o.a, o.b, 4.50, 4.66, z, z + .11, 'Rahmen', faces='ftb', **N0)
        for q in (-1, 1):                                                                # Türflügel: Rahmen, Sockelblech, Griffstange
            for x0, x1 in ((.04, .13), (.90, .99)):
                a, b = sorted((s + q * x0, s + q * x1))
                g.box(F, a, b, YP, 4.50, z, z + .08, 'Rahmen', faces='flr', **N0)
            a, b = sorted((s + q * .13, s + q * .90))
            g.box(F, a, b, YP + .02, YP + .30, z, z + .07, 'Rahmen', faces='ft', **N0)
            g.tube('Messing', [_r(F, s + q * .20, 3.0, z + .07), _r(F, s + q * .20, 3.0, z + .15), _r(F, s + q * .20, 3.75, z + .15), _r(F, s + q * .20, 3.75, z + .07)], .016, 6, **N0)
        ops.append(o)
    schrift(g, F, MI, 6.98, .30, 'RATHAUS', .03, 'Gold')
    a, b, t = MI - 7.45, MI + 7.45, 3.0
    g.box(F, a, b, 7.55, 7.85, 0, t, 'Granit', faces='flrb', c=.02, **N0)
    g.box(F, a, b, 7.80, 7.86, 0, t - .01, 'Platten', faces='t', age=.5, ash=1.0)
    g.box(F, a - .03, b + .03, 7.78, 7.87, t - .02, t + .03, 'BlechDunkel', faces='flrtb', **N0)
    for q in (-6.87, -2.33, 2.33, 6.87):
        s = MI + q
        g.box(F, s - .275, s + .275, YP - .1, 7.55, 2.30, 2.85, 'Granit', faces='flr', c=.02, **N0)
        g.rect(Wand([F.xz(s + .275, 2.30), F.xz(s - .275, 2.30)]), 0, .55, YP - .1, 7.55, 0, 'Granit', **N0)
        g.box(F, s - .33, s + .33, YP - .1, 7.55, 0, .14, 'Granit', faces='flr', **N0)
    H = [(a + .10, 0), (a + .10, t - .10), (b - .10, t - .10), (b - .10, 0)]
    for (s0, d0), (s1, d1) in zip(H, H[1:]):
        L = math.hypot(s1 - s0, d1 - d0)
        for y, r in ((7.98, .013), (8.95, .024)):
            g.tube('Eisen', [_r(F, s0, y, d0), _r(F, s1, y, d1)], r, 5, **N0)
        for k in range(int(L / 2.1) + 1):
            u = k / int(L / 2.1)
            g.tube('Eisen', [_r(F, s0 + (s1 - s0) * u, 7.85, d0 + (d1 - d0) * u), _r(F, s0 + (s1 - s0) * u, 8.95, d0 + (d1 - d0) * u)], .020, 5, **N0)
        vor, g.grp = g.grp, 'nah'
        m = int(L / .13)
        for k in range(m):
            u = (k + .5) / m
            g.tube('Eisen', [_r(F, s0 + (s1 - s0) * u, 7.98, d0 + (d1 - d0) * u), _r(F, s0 + (s1 - s0) * u, 8.95, d0 + (d1 - d0) * u)], .0075, 4, **N0)
        g.grp = vor
    for q in (-4.6, 4.6):                                                                # Leuchten unter der Platte
        x, z = F.xz(MI + q, 1.5)
        g.lathe('Milchglas', (x, z), [(0, 7.36), (.17, 7.40), (.20, 7.48), (.20, 7.55)], 14, **N0)
    for q in (-3.55, 3.55):                                                              # Messingtafeln neben den Toren
        g.box(F, MI + q * .62 - .2, MI + q * .62 + .2, 3.5, 4.0, .14, .16, 'Messing', **N0)
    return ops


def podest(g):
    a, b, d = MI - 8.1, MI + 8.1, 6.5
    g.dach('Platten', [_r(F, *q) for q in ((a, YP, 0), (b, YP, 0), (b, YP, d), (a, YP, d))], age=.42, ash=1.0)
    stufen(g, F, a, b, d, YP, 5, .36, (YP - YM) / 5, seiten_='')
    for s0, s1 in ((a - .55, a), (b, b + .55)):
        P = [(s0, 0), (s0, 8.45), (s1, 8.45), (s1, 0)]
        g.sweep(SH, P, [(0, YM - .5), (0, YP + .06), (.03, YP + .06), (.03, YP + .16)], w=F, age=.55, ash=0)
        g.box(F, s0 - .03, s1 + .03, YP + .15, YP + .16, 0, 8.48, SH, faces='t', age=.55, ash=0)
        s = (s0 + s1) / 2
        H = [_r(F, s, YP + .16, 6.4), _r(F, s, YP + 1.04, 6.4), _r(F, s, YP + 1.04, 6.6), _r(F, s, YP + .62, 8.3), _r(F, s, YP + .16, 8.3)]
        g.tube('Edelstahl', H, .022, 6, **N0)
    for q in (-10.2, 10.2):
        x, z = F.xz(MI + q, 8.6)
        fahnenmast(g, x, z, gelaende.belag(x + OX, z + OZ) - .05, 13.0)
    for s in (14.0, 27.2, 48.4, 61.6):
        x, z = F.xz(s, 7.3)
        kandelaber(g, x, z, gelaende.belag(x + OX, z + OZ) - .06, 3.5, 2)


# ---------------------------------------------------------------- Ratskellertrakt
def keller(g):
    ops = []
    for i, s in enumerate(AK):
        for j, (y0, y1, n) in enumerate(REIHEN):
            raum = 1 if (j == 0 and i % 2 == 0) or (i * 5 + j * 3) % 11 == 4 else 0
            ops.append(rf(g, K_, s, 1.66, y0 - .5, y1 - .5, ra=.22, vor=.06, dep=.28, cols=2, rows=min(n, 3), alt=DUNKEL, bank=.13, raum=raum, kaempfer=False))
        ops.append(rf(g, K_, s, 2.3, 1.88, 2.24, ra=0, dep=.22, cols=4, rows=1, holz='Rahmen', bank=0, raum=1 if i % 2 else 0))
    lochwand(g, K_, 0, K_.L, .9, 21.40, ops, **KO)
    # doppelte Rillenlisenen auf den halben Achsen, dazwischen flache Rahmen um die Fensterachsen
    if not lmlib.FLACH:
        for i in range(7):
            m = AK[0] - 2.2 + 4.4 * i
            for q in (-.42, .42):
                s = min(max(m + q, .20), K_.L - .20)
                g.box(K_, s - .17, s + .17, 2.95, 20.9, 0, .05, 'Stone', faces='flrt', age=.42, ash=1.0)
                vor, g.grp = g.grp, 'nah'
                for e in (-.07, .07):
                    g.box(K_, s + e - .018, s + e + .018, 3.05, 20.8, .05, .068, 'Stone', faces='flr', age=.5, ash=0)
                g.grp = vor
    U = [K_.xz(0, 0), K_.xz(K_.L, 0), E2.xz(E2.L, 0)]
    g.sweep('Stone', U, [(.06, .9), (.06, 1.80), (0, 1.84)], caps=True, age=.7, ash=1.0)
    g.sweep('Stone', U, [(0, 21.36), (.05, 21.38), (.08, 21.46), (.22, 21.52), (.24, 21.54), (.24, 21.62)], caps=True, age=.60, ash=0)
    # Fensterband unter der Traufe
    y0, y1, zb = 21.60, 23.62, -.35
    P = [0.0] + [s - 2.2 for s in AK[1:]] + [K_.L]
    E = [(a, b) for a, b in zip([p + (.21 if k else .45) for k, p in enumerate(P[:-1])], [p - (.21 if k < 5 else .45) for k, p in enumerate(P[1:])])]
    rand = [0.0] + [q for e in E for q in e] + [K_.L]
    for a, b in zip(rand[::2], rand[1::2]):
        g.box(K_, a, b, y0, y1, zb, 0, 'Stone', faces='flr', **KM)
    for k, (a, b) in enumerate(E):
        g.raum = 1 if k == 3 else 0
        o = Op((a + b) / 2, b - a - .02, y0 + .12, y1 - .06)
        g.fenster(K_, o, .07, d=zb, frame=None, cols=5, rows=1, bar=.09, rahmen=.08, glas='GlasHaus', holz=WB, sill=False, **N0)
        g.box(K_, o.a, o.b, 22.98, 23.04, zb - .05, zb, WB, faces='ftb', **N0)
        g.panel(K_, a, b, y0, y1, [o], d=zb, mat='BlechDunkel', **N0)
    g.box(K_, 0, K_.L, y0 - .01, y0 + .02, zb, .0, 'BlechDunkel', faces='t', **N0)
    wangen(g, K_, 0, K_.L, y1, y1 + .1, zb, 0, 'Stone', 'b', **KM)
    g.rect(K_, 0, K_.L, y1, 24.15, 0, 'Stone', **KM)
    g.rect(E2, 0, E2.L, .9, 24.15, 0, 'Stone', **KO)
    g.sweep('Stone', U, [(0, 23.95), (.03, 23.96), (.05, 24.02), (.28, 24.07), (.30, 24.09), (.30, 24.18)], caps=True, **KM)
    rinne(g, gehrung_offen(U, .30), 24.28)
    # Wappen und Inschrift
    x, z = K_.xz(AK[4], .03)
    g.fig('rh_ratswappen', x, 3.12, z, K_.yaw(AK[4]), 1.0, 'KupferGruen')
    schrift(g, K_, AK[4], 2.36, .20, 'RATSKELLER', .04, 'Gold', spat=.95)
    # Brüstung vor den Kellerfenstern
    H = [(.9, 0), (.9, 2.2), (25.9, 2.2), (25.9, 0)]
    yb = 1.55
    g.sweep('Granit', H, [(.12, yb - .5), (.12, yb + .36), (.10, yb + .40), (-.12, yb + .40), (-.12, yb - .5)], w=K_, caps=True, age=.5, ash=0)
    for (s0, d0), (s1, d1) in zip(H, H[1:]):
        L = math.hypot(s1 - s0, d1 - d0)
        for y, r in ((yb + .52, .014), (yb + 1.18, .024)):
            g.tube('Eisen', [_r(K_, s0, y, d0), _r(K_, s1, y, d1)], r, 5, **N0)
        n = max(1, int(L / 2.0))
        for k in range(n + 1):
            u = k / n
            g.tube('Eisen', [_r(K_, s0 + (s1 - s0) * u, yb + .38, d0 + (d1 - d0) * u), _r(K_, s0 + (s1 - s0) * u, yb + 1.18, d0 + (d1 - d0) * u)], .020, 5, **N0)
        vor, g.grp = g.grp, 'nah'
        m = int(L / .13)
        for k in range(m):
            u = (k + .5) / m
            g.tube('Eisen', [_r(K_, s0 + (s1 - s0) * u, yb + .52, d0 + (d1 - d0) * u), _r(K_, s0 + (s1 - s0) * u, yb + 1.18, d0 + (d1 - d0) * u)], .0075, 4, **N0)
        g.grp = vor


# ---------------------------------------------------------------- altes Westende
def altbau(g):
    altfront(g, A_, [2.6 + 4.1 * i for i in range(5)])
    altfront(g, W2, [2.35, 6.45, 10.55])
    altgesimse(g, [W2.xz(0, 0), W2.xz(W2.L, 0), A_.xz(A_.L, 0)])
    # helle Ecke zum höheren Neubau
    g.box(A_, A_.L - .35, A_.L, .9, 23.2, 0, .04, 'Stone', faces='fl', age=.5, ash=1.0)


# ---------------------------------------------------------------- Hofseite
def hofseite(g):
    """verputzte Hofwände; hinter Querflügeln und Treppenhaus geschlossen"""
    X = [2.4 + 4.1 * i for i in range(18)]
    hofzeile(g, HN, X, voll={i for i, s in enumerate(X) if 13.0 < s < 61.5}, mat='PutzCreme', alt=.34, yt=25.55, holz=WB, art='rect')
    X = [2.6 + 3.7 * i for i in range(4)]
    hofzeile(g, HK, X, {(0, 1)}, [tor_(g, HK, X[1], 2.6)], mat='PutzCreme', alt=.34, yt=24.10, holz=WB, art='rect')
    hofzeile(g, HA, [2.4, 6.2], alt=.42)
    for s in (.5, 28.6, 46.6, 62.0, HN.L - .5):
        rohr(g, HN, s, 1.4, 25.1, .13, .06, 'BlechDunkel')
    # Stirnen über den niedrigeren Nachbardächern
    for P in (((733.4, 325.9), (734.3, 313.0)), ((659.0, 307.4), (658.0, 320.3))):
        v = W_(*P)
        g.rect(v, 0, v.L, 12.0, 25.75, 0, 'Stone', **KO)


# ---------------------------------------------------------------- Dächer
def dach(g):
    walmdach(g, F, -.5, F.L + .5, -16.9, .5, YT, 8.19, 67.46, -8.16, YF, m=9)
    f = lambda y: .5 - (y - YT) / NEIG
    ye = YT + .5 * NEIG
    fang(g, _r(F, 1.6, 26.35, f(26.35)), _r(F, F.L - 1.6, 26.35, f(26.35)))
    for i in range(1, 17, 2):
        y = 27.45
        gaube(g, F, AX[i], f(y - .3) + .03, y, .78, .86, NEIG, ye, 'flach', 'BlechDunkel', holz=WB, cols=2, rows=1, raum=2, dach='BlechDunkel', rand=.10, vor=.14, stirn='BlechDunkel', alt=.4)
    for a in (12.0, 38.0, 64.0):
        blitz(g, _r(F, a, YF + .1, -8.16))
    # Laufstege mit Geländer am First
    for a, b in ((24.0, 31.0), (33.5, 46.5)):
        for y in (.45, .95):
            g.tube('EisenHell', [_r(F, a, YF + y, -7.75), _r(F, b, YF + y, -7.75)], .016, 5, **N0)
        for x in np.linspace(a, b, int((b - a) / 1.6) + 1):
            g.tube('EisenHell', [_r(F, x, YF - .5, -7.75), _r(F, x, YF + .95, -7.75)], .016, 5, **N0)
    # Ratskellertrakt: läuft westlich unter den hohen Walm, östlich abgewalmt gegen den Ostflügel
    yt, yf, rb = 24.25, 32.30, -6.45
    U = gehrung_offen([K_.xz(0, 0), K_.xz(K_.L, 0), E2.xz(E2.L, 0)], .45)
    ec, en = np.array(U[1]), np.array(U[2])
    t = (en - ec) / np.linalg.norm(en - ec)
    hinten = ec + t * 13.9
    p = lambda q, y: (float(q[0]), y, float(q[1]))
    T0, T1, T2, T3 = _r(K_, -5.0, yt, .45), p(ec, yt), p(hinten, yt), _r(K_, -5.0, yt, -13.35)
    F0, F1 = _r(K_, -5.0, yf, rb), _r(K_, 23.5, yf, rb)
    haut(g, T0, T1, F1, F0, m=6)
    haut(g, T1, T2, F1, m=6)
    haut(g, T2, _r(K_, .15, yt, -13.35), F0, F1, m=6)                                    # endet an der Hofwand des hohen Baus
    first(g, F0, F1)
    first(g, T1, F1)
    first(g, T2, F1)
    n = (yf - yt) / 6.90
    fang(g, _r(K_, .4, 24.9, .45 - .65 / n), _r(K_, K_.L - .7, 24.9, .45 - .65 / n))
    # Westende: Walm zur Kreuzstraße, östlich unter den hohen Walm geschoben
    yt, yf = 23.72, 31.20
    walmdach(g, A_, -.5, A_.L + 5.0, -13.4, .5, yt, 6.45, A_.L + 5.0, -6.45, yf, teile='flh', kanten='l', m=6)
    n = (yf - yt) / 6.95
    altgauben(g, A_, [2.6 + 4.1 * i for i in range(5)], n)
    altgauben(g, W2, [2.35, 6.45, 10.55], n)


def kollision(g):
    R = lambda *P: [P_(*p) for p in P]
    g.kol(R((657.7, 323.6), (733.1, 329.3), (734.3, 313.0), (659.0, 307.4)), .5, 26.0)
    g.kol(R((733.4, 325.9), (761.0, 328.4), (764.3, 322.4), (750.4, 314.4), (734.3, 313.0)), .5, 24.0)
    g.kol(R((636.4, 318.6), (658.0, 320.3), (659.0, 307.4), (637.4, 305.8)), .5, 24.0)
    a, b = MI - 8.1, MI + 8.1
    g.boden([F.xz(*q) for q in ((a, 0), (a, 6.5), (b, 6.5), (b, 0))], YP)
    P = [_r(F, *q) for q in ((a, YM, 8.35), (b, YM, 8.35), (b, YP, 6.5), (a, YP, 6.5))]
    g.col.extend([P[i] for i in (0, 1, 2, 0, 2, 3)])
    for s0, s1 in ((a - .55, a), (b, b + .55)):
        g.kol([F.xz(s0, 8.45), F.xz(s1, 8.45), F.xz(s1, 0), F.xz(s0, 0)], .5, YP + .16)
    for q in (-6.87, -2.33, 2.33, 6.87):
        g.kol([F.xz(MI + q - .275, 2.85), F.xz(MI + q + .275, 2.85), F.xz(MI + q + .275, 2.30), F.xz(MI + q - .275, 2.30)], 1.0, 7.6)
    g.kol([F.xz(MI - 7.45, 3.0), F.xz(MI + 7.45, 3.0), F.xz(MI + 7.45, 0), F.xz(MI - 7.45, 0)], 7.55, 7.86)
    for q in (-10.2, 10.2):
        g.kol([F.xz(MI + q + i * .8, 8.6 + j * .8) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))], .5, 3.4)
    for a, b, c, e in ((.8, 26.0, 2.08, 2.32), (.8, 1.0, 0, 2.3), (25.8, 26.0, 0, 2.3)):
        g.kol([K_.xz(a, e), K_.xz(b, e), K_.xz(b, c), K_.xz(a, c)], .5, 2.75)


@gehoben(HOEHEN)
def bau():
    g = Geo()
    fassade(g)
    loggia(g)
    podest(g)
    keller(g)
    altbau(g)
    hofseite(g)
    dach(g)
    kollision(g)
    umfaerben(g, 'Biber', 'BiberNeu')               # die Dächer sind neu gedeckt und leuchten orangerot
    return g


@gehoben(HOEHEN)
def strahler():
    """nur der Eingang ist beleuchtet: warmes Licht unter der Vordachplatte und aus der Halle"""
    out = []
    for q in (-4.6, 0, 4.6):
        x, z = F.xz(MI + q, 1.6)
        out.append(((x, 7.0, z), 60))
    return out
