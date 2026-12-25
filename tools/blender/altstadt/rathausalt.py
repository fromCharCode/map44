"""Altbauteile des Neuen Rathauses (1905 bis 1910): Straßenachsen mit Bogen, Mezzanin und Segmentgiebeln, Mansarde, Attikarisalit, Hofwände.

Achsmaß 3,92 m. Höhen aus der frontalen Aufnahme der Kreuzstraße; y in Metern über der Spielnull.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from landhauslib import fang
from kanzleihaus import first
from rathauslib import *
from rathauslib import _r

T = 3.92
YB0, YK, RB = 1.25, 3.60, 1.19                                                          # Gehweg, Kämpfer, Bogenhalbmesser
YH, YTR, YKN, YFI = 20.35, 23.70, 23.95, 31.20                                          # Hauptgesims, Traufe Risalit und Hof, Knick, First
TIEFE = 11.94
RISALIT = .16                                                                            # Vorsprung der Attikarisalite
HAUPT = [(0, 19.35), (.05, 19.38), (.07, 19.62), (.13, 19.68), (.15, 19.80), (.40, 19.92), (.44, 20.02), (.58, 20.08), (.62, 20.22), (.74, 20.28), (.75, 20.35), (-.05, 20.40)]


class Zug:
    """Gebäudeflucht aus mehreren Wänden, von außen links nach rechts; Gehrungspunkte für Gesimse und Dächer"""

    def __init__(self, *P):
        self.P = [np.array(P_(*p), float) for p in P]
        self.W = [Wand([tuple(a), tuple(b)]) for a, b in zip(self.P, self.P[1:])]

    def ecke(self, i, b):
        n = [np.array(self.W[j].n[0], float) for j in (i - 1, i) if 0 <= j < len(self.W)]
        q = self.P[i] + (n[0] * b if len(n) == 1 else (n[0] + n[1]) / (1 + n[0] @ n[1]) * b)
        return float(q[0]), float(q[1])

    def pt(self, i, s, b, y):
        w = self.W[i]
        x, z = self.ecke(i, b) if s <= 1e-6 else self.ecke(i + 1, b) if s >= w.L - 1e-6 else w.xz(s, b)
        return float(x), float(y), float(z)

    def dach(self, g, i, felder, alt=.55, m=6, first_=True, back=False):
        """Dach über der Wand i: felder = [(s0, s1, Art)], Art m = Mansarde, a = Attika oder Hof mit durchgehender Schräge"""
        w, F = self.W[i], -TIEFE / 2
        p = lambda s, b, y: self.pt(i, s, b, y)
        for s0, s1, art in felder:
            if art in 'mu':                                        # u = nur die Steilfläche, das Oberdach folgt gesondert
                haut(g, p(s0, .62, 20.42), p(s1, .62, 20.42), p(s1, -.75, YKN), p(s0, -.75, YKN), alt=alt, m=3)
            if art == 'm':
                haut(g, p(s0, -.68, YKN), p(s1, -.68, YKN), p(s1, F, YFI), p(s0, F, YFI), alt=alt, m=m)
                g.sweep('BlechDunkel', [p(s0, 0, 0)[::2], p(s1, 0, 0)[::2]], [(-.80, YKN - .05), (-.62, YKN - .06), (-.60, YKN + .02), (-.78, YKN + .10)], caps=True, **N0)
            elif art == 'a':
                haut(g, p(s0, .45, YTR), p(s1, .45, YTR), p(s1, F, YFI), p(s0, F, YFI), alt=alt, m=m)
        if first_:
            first(g, p(0, F, YFI), p(w.L, F, YFI))


# ---------------------------------------------------------------- Fenster der Straßenseite
def ohren(g, w, s, br, y0, y1, d, alt, ra=.30, **k):
    """Fenster im Ohrenrahmen"""
    o = rf(g, w, s, br, y0, y1, ra=ra, vor=.06, dep=.30, cols=2, rows=2, spr=2, alt=alt, bank=.14, d=d, holz=k.pop('holz', WB), **k)
    for q in (-1, 1):
        a, b = sorted((s + q * (br / 2 + ra - .02), s + q * (br / 2 + ra + .10)))
        g.box(w, a, b, y1 - .30, y1 + ra, d, d + .055, 'Stone', faces='flrtb', age=alt, ash=0)
    return o


def segmentgiebel_(g, w, s, br, y, d, alt):
    """offener Segmentgiebel über gerieften Pilastern"""
    b = br / 2 + .28
    for q in (-1, 1):
        # Pilaster mit Rillen, unten schmaler, oben Volutenkonsole
        x = s + q * (br / 2 + .24)
        P = [(x - .10, y - 3.20), (x + .10, y - 3.20), (x + .14, y - .34), (x - .14, y - .34)]
        n = (float(w.n[0][0]), 0, float(w.n[0][1]))
        g.poly('Stone', [_r(w, a, e, d + .11) for a, e in P], n=n, age=alt, ash=0)
        for (a0, e0), (a1, e1), f in ((P[0], P[3], -1), (P[1], P[2], 1)):
            R = [_r(w, a0, e0, d), _r(w, a0, e0, d + .11), _r(w, a1, e1, d + .11), _r(w, a1, e1, d)]
            g.poly('Stone', R, n=(w.t[0][0] * f, 0, w.t[0][1] * f), age=alt, ash=0)
        vor, g.grp = g.grp, 'nah'
        for e in (-.055, 0, .055):
            g.box(w, x + e - .012, x + e + .012, y - 3.0, y - .50, d + .11, d + .128, 'Stone', faces='flr', age=min(1, alt + .1), ash=0)
        g.grp = vor
        g.box(w, x - .16, x + .16, y - .34, y - .02, d, d + .24, 'Stone', faces='flrb', c=.03, age=alt, ash=0)
        g.box(w, x - .19, x + .19, y - .10, y, d, d + .29, 'Stone', faces='flrb', age=alt, ash=0)
        # waagerechtes Gesimsstück
        a, e = sorted((s + q * (b + .20), s + q * (b - .42)))
        g.sweep('Stone', [(a, 0), (a, .22), (e, .22), (e, 0)], [(0, y), (.03, y + .01), (.05, y + .08), (.13, y + .13), (.14, y + .19), (0, y + .22)], w=w, base=0, age=min(1, alt + .12), ash=0)
    # Bogen
    R, h = b + .16, .60
    r = (R * R + h * h) / (2 * h)
    A = [(s + u, y + .20 + h - r + math.sqrt(r * r - u * u)) for u in np.linspace(-R, R, 5 if lmlib.FLACH else 9 if lmlib.GROB else 15)]
    g.sweep('Stone', A, [(.20, 0), (.20, .34), (.14, .33), (.11, .24), (.04, .20), (.02, .12), (0, .10), (0, 0)], w=w, plane='v', base=d, caps=True, age=min(1, alt + .15), ash=0)
    g.box(w, s - .42, s + .42, y + .02, y + .52, d, d + .10, 'Stone', faces='flrt', c=.03, age=alt, ash=0)


def lisene(g, w, s, y0, y1, d, alt, br=.95):
    """doppelt abgestufter flacher Wandpfeiler"""
    g.box(w, s - br / 2, s + br / 2, y0, y1, d, d + .06, 'Stone', faces='flrt', age=alt, ash=1.0)
    g.box(w, s - br / 2 + .10, s + br / 2 - .10, y0, y1, d + .06, d + .13, 'Stone', faces='flrt', age=alt, ash=1.0)
    for y in (y0, y1 - .62):
        g.box(w, s - br / 2 - .03, s + br / 2 + .03, y, y + .16, d, d + .17, 'Stone', faces='flrtb', c=.02, age=min(1, alt + .08), ash=0)


def laden(g, w, s, art, d, alt, raum=1):
    """Bogenöffnung im Erdgeschoss; Art: g, w, b Ladenfenster mit gelbem, weißem, blauem Bogenfeld, t Holztor, h Haustür, f offene Durchfahrt"""
    o = Op(s, 2 * RB, YB0, YK, 'arch')
    k = dict(age=alt, ash=1.0)
    tief = .60
    g.raum = raum
    if art == 'f':
        laibung(g, w, o, TIEFE, d=d, mat='Stone', **k)
    else:
        g.fenster(w, o, tief, d=d, frame=None, mat='Stone', glas='GlasHaus' if art not in 't' else None, holz='Rahmen' if art not in 't' else None, cols=2 if art == 'h' else 1, rows=1, rahmen=.09, sill=False, **k)
    archivolte(g, w, o, ra=.50, vor=.035, alt=alt, d=d)
    z = d - tief + .02
    if art in 'gwb':
        g.box(w, o.a, o.b, YB0 - .05, 1.72, z, z + .06, 'Rahmen', faces='ft', **N0)
        vor, g.grp = g.grp, 'nah'
        for i in range(1, 20):
            x = o.a + 2 * RB * i / 20
            g.box(w, x - .03, x + .03, YB0, 1.66, z + .06, z + .085, 'Eisen', faces='flr', **N0)
        g.grp = vor
        g.box(w, o.a, o.b, 3.42, 3.62, z, z + .10, {'g': 'BannerGelb', 'w': 'TuerRot', 'b': 'TafelBlau'}[art], faces='ftb', **N0)
        S = o.ss()
        hi = o.hi(S)
        g.between(w, S, np.full(len(S), 3.60), hi, z + .03, {'g': 'BannerGelb', 'w': 'SprosseHell', 'b': 'SprosseHell'}[art], **N0)
        g.box(w, s - .03, s + .03, 1.72, 3.42, z, z + .05, 'Rahmen', faces='flr', **N0)
    elif art in 'th':
        mat = 'TuerHolz' if art == 't' else 'Rahmen'
        if art == 't':
            S = o.ss()
            g.between(w, S, np.full(len(S), YB0 - .05), o.hi(S), z, 'TuerHolz', **N0)
            for i in range(0, 15):
                x = o.a + 2 * RB * (i + .5) / 15
                g.box(w, x - .06, x + .06, YB0 + .05, 3.5, z, z + .025, 'TuerHolz', faces='flrt', **N0)
        g.box(w, o.a, o.b, YK - .10, YK + .08, z, z + .10, mat, faces='ftb', **N0)
        g.box(w, s - .04, s + .04, YB0, YK, z, z + .06, mat, faces='flr', **N0)
    # Kämpferband an den Pfeilern
    for a, b in ((s - T / 2, o.a), (o.b, s + T / 2)):
        g.box(w, a, b, YK - .08, YK + .06, d, d + .035, 'Stone', faces='fltb' if a > s else 'frtb', age=alt, ash=0)
    return o


def achse(g, w, s, eg='g', d=0.0, alt=.66, risalit=False, raum=0, balkon=False, verd=False):
    """eine Fensterachse der Straßenseite; Rückgabe: Öffnungen"""
    r = lambda j: 1 if (raum + j * 3) % 8 == 1 else 0
    ops = [laden(g, w, s, eg, d, alt)] if eg else []
    if eg:                                                         # ohne Laden sitzt im Erdgeschoss ein eigenes Fenster
        ops.append(rf(g, w, s, 1.10, 5.54, 6.55, ra=.16, vor=.02, dep=.22, cols=1, rows=1, holz='Rahmen', alt=alt, bank=0, d=d, raum=r(0)))
    if balkon:
        ops.append(ohren(g, w, s, 1.34, 7.66, 10.06, d, alt, ra=.34, raum=r(1)))
    else:
        ops.append(ohren(g, w, s, 1.34, 8.37, 10.06, d, alt, ra=.34, raum=r(1)))
    if verd:
        g.sweep('Stone', [(s - 1.12, d), (s - 1.12, d + .10), (s + 1.12, d + .10), (s + 1.12, d)], [(0, 10.52), (.04, 10.54), (.07, 10.66), (.20, 10.72), (.21, 10.80), (0, 10.86)], w=w, age=min(1, alt + .15), ash=0)
    ops.append(rf(g, w, s, 1.38, 11.98, 14.46, ra=.10, vor=.05, dep=.32, cols=2, rows=2, spr=2, alt=alt, bank=.16, d=d, raum=r(2)))
    segmentgiebel_(g, w, s, 1.38, 15.02, d, alt)
    ops.append(ohren(g, w, s, 1.34, 16.50, 18.19, d, alt, raum=r(3)))
    if risalit:
        ops.append(ohren(g, w, s, 1.30, 20.92, 22.42, d, min(alt, .5), ra=.28, raum=r(4), holz='FensterBraun'))
    return ops


def gauben_m(g, w, S, alt=.7, raum=0):
    """steinerne Kastengauben der Mansarde"""
    neig = (YKN - 20.42) / 1.37
    ye = 20.42 + .62 * neig
    for i, s in enumerate(S):
        gaube(g, w, s, -.02, 21.05, 1.20, 1.42, neig, ye, 'flach', 'Stone', cols=2, rows=2, spr=2, raum=1 if (i + raum) % 5 == 2 else 0, dach='BlechDunkel', rand=.20, vor=.16, stirn='Stone', alt=alt)


def gauben_a(g, w, S, y0=24.55, neig=None):
    """kleine Blechgauben in der glatten Dachschräge über Risalit oder Hof"""
    neig = neig or (YFI - YTR) / (TIEFE / 2 + .45)
    ye = YTR + .45 * neig
    for s in S:
        gaube(g, w, s, .45 - (y0 - .3 - YTR) / neig + .03, y0, .72, 1.05, neig, ye, 'flach', 'Zink', holz='Rahmen', cols=2, rows=2, raum=2, dach='Zink', rand=.13, vor=.10, stirn='Zink', alt=.4)


# ---------------------------------------------------------------- Hofwand mit Bogenfenstern und Attika
REIHEN_HOF = [(2.4, 5.0, 'b', 1.7), (8.3, 10.2, 'r'), (12.0, 14.5, 'r'), (16.6, 18.4, 'r')]


def hofzeile(g, w, X, frei=(), ops=(), alt=.45, voll=(), mat='Putz', ab=.9, yt=YTR, holz=WM, art='seg'):
    """Hofseite der Altbauten: Putz mit steinernen Rahmen, Gesims, Attika; frei = Felder (Reihe, Achse), voll = Achsen ganz ohne Fenster,
    ab = Fuß der Wand, yt = Traufe, art = Form der Attikafenster (seg Stichbogen, rect gerade)"""
    fr = set(frei) | {(j, i) for i in voll for j in range(4)}
    hofwand(g, w, REIHEN_HOF, X, ab, 20.5, mat=mat, ash=0, alt=alt, frei=fr, ops=ops, sockel=ab < 2, holz=holz)
    at = [rf(g, w, s, 1.5 if art == 'seg' else 1.3, 21.3, 22.6 + (yt - YTR) * .5, ra=0 if art == 'seg' else .13, vor=.03, dep=.2, cols=2, rows=1 if art == 'seg' else 2, holz=holz, alt=.35, bank=.1, kind=art) for i, s in enumerate(X) if i not in voll]
    lochwand(g, w, 0, w.L, 20.5, yt + .02, at, mat=mat, age=alt - .05, ash=0)
    g.sweep('Stone', w.teil(0, w.L), [(0, 20.3), (.06, 20.32), (.10, 20.45), (.30, 20.56), (.32, 20.70), (0, 20.78)], caps=True, **KM)
    e = yt - YTR
    g.sweep('Stone', w.teil(0, w.L), [(0, 23.42 + e), (.04, 23.44 + e), (.08, 23.54 + e), (.30, 23.60 + e), (.32, 23.72 + e)], caps=True, **KM)
    rinne(g, [w.xz(0, .32), w.xz(w.L, .32)], 23.80 + e)


def kuppel(g, w, s, i, alt, d=RISALIT, eg=True):
    """breite Risalitachse mit gekuppelten Fenstern; unten rundes Bleiglasfenster oder Portal"""
    out = []
    if eg and i == 1:
        out.append(laden(g, w, s, 'h', d, alt))
        x, z = w.xz(s, d)
        g.fig('rh_kartusche', x, 5.75, z, w.yaw(s), .85, 'Stone')
    elif eg:
        o = Op(s, 1.9, 2.55, 4.45, 'oval', n=24)
        g.raum = 1
        g.fenster(w, o, .34, d=d, frame=[(.30, 0), (.30, .06), (.20, .08), (.05, .05), (0, 0)], glas='GlasHaus', holz='Eisen', cols=4, rows=4, bar=.03, rahmen=.05, mat='Stone', age=alt, ash=0)
        out.append(o)
    for y0, y1, ra in ((8.37, 10.06, .22), (12.05, 14.46, .22), (16.5, 18.19, .22), (20.92, 22.42, .22)):
        for q in (-.78, .78):
            out.append(rf(g, w, s + q, 1.10, y0, y1, ra=ra, vor=.06, dep=.30, cols=2, rows=2, spr=2, alt=alt, bank=0, d=d, raum=1 if (i + int(y0)) % 5 == 0 else 0))
        g.box(w, s - 1.72, s + 1.72, y0 - .16, y0, d, d + .20, 'Stone', c=.02, age=min(1, alt + .15), ash=0)
        if 8 < y0 < 17:
            g.sweep('Stone', [(s - 1.62, d), (s - 1.62, d + .08), (s + 1.62, d + .08), (s + 1.62, d)], [(0, y1 + .26), (.04, y1 + .28), (.07, y1 + .38), (.18, y1 + .44), (.19, y1 + .51), (0, y1 + .56)], w=w, age=min(1, alt + .15), ash=0)
    return out


def altfront(g, w, X):
    """schlichte Straßenseite der Westteile: vier Fensterreihen bis unter das hohe Hauptgesims"""
    ops = []
    for i, s in enumerate(X):
        for j, (y0, y1) in enumerate(((4.20, 6.90), (8.60, 10.90), (12.70, 15.50), (18.20, 20.40))):
            ops.append(rf(g, w, s, 1.55, y0, y1, ra=.24, vor=.07, dep=.32, cols=2, rows=3 if j in (0, 2) else 2, alt=.80, bank=.16, raum=1 if (i * 3 + j) % 7 == 2 else 0))
            if j == 2:
                g.box(w, s - 1.15, s + 1.15, y1 + .34, y1 + .52, 0, .20, 'Stone', c=.02, age=.88, ash=0)
    lochwand(g, w, 0, w.L, .7, 23.25, ops, age=.72, ash=1.0)


def altgesimse(g, U):
    """Sockel, Gurt, Hauptgesims und Rinne zu altfront; U = Linienzug im Grundriss"""
    g.sweep('Stone', U, [(.12, .7), (.12, 2.55), (.05, 2.68), (0, 2.70)], caps=True, age=.88, ash=1.0)
    g.sweep('Stone', U, [(0, 7.30), (.06, 7.34), (.08, 7.55), (.16, 7.62), (.17, 7.72), (0, 7.78)], caps=True, age=.85, ash=0)
    g.sweep('Stone', U, [(0, 22.60), (.05, 22.62), (.07, 22.95), (.14, 23.02), (.18, 23.16), (.46, 23.26), (.50, 23.42), (.62, 23.52), (.64, 23.66), (-.1, 23.70)], caps=True, age=.85, ash=0)
    g.sweep('BlechDunkel', U, [(.50, 23.68), (.58, 23.67), (.65, 23.71), (.675, 23.80), (.655, 23.80), (.63, 23.73), (.57, 23.70), (.50, 23.78)], caps=True, **N0)


def altgauben(g, w, X, n, yt=23.72, raum=3):
    """breite Gauben mit steinerner Stirn über altfront"""
    for i, s in enumerate(X):
        y = 24.55
        gaube(g, w, s, .5 - (y - .3 - yt) / n + .03, y, 1.50, 1.30, n, yt + .5 * n, 'flach', 'BlechDunkel', cols=3, rows=2, raum=1 if i % 5 == raum else 0, rand=.14, vor=.24, stirn='Stone', alt=.6)
