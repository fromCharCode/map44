"""Coselpalais, Hauptbau: fünf Geschosse mit Mansarddach, Hoffront mit Ovalfenstern, Dreiecksgiebel und Attika.

Grundriss LoD2. Achsen und Höhen aus entzerrten Fotos der Süd-, West- und Nordseite; die Ostseite zum Nachbarhaus folgt der Gliederung
der Südseite. Das Zeltdach im LoD2 (35,6 m) gibt es nicht, der First liegt laut Fotos bei 26,6 m.

s läuft je Seite von links nach rechts, von außen gesehen; d nach außen; y Meter über der Spielnull. An der Hoffront zählt o von der Mitte aus.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from akademielib import schrift
from johanneum import volutenkonsole
from kanzleihaus import patch, wandlaterne

OX, OZ, OY = 869.0, -175.0, 0.0
INFO = {"file": "coselpalais.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": -.9,
        "notes": "Coselpalais, Hauptbau: Grundriss LoD2, Achsen und Höhen aus entzerrten Fotos."}
E_ = lambda x, z: (x - OX, z - OZ)
A, B, C, D, E = E_(856.02, -160.91), E_(882.79, -161.55), E_(881.96, -189.36), E_(880.9, -190.26), E_(855.25, -189.26)
RING = [A, B, C, D, E]
S_, O_, X_, N_, W_ = (Wand([RING[i], RING[(i + 1) % 5]]) for i in range(5))
HW = W_.L / 2                                                     # Mitte der Hoffront
FUSS = -1.3
PU, NU, SH = 'PutzCosel', 'PutzCoselNut', 'SteinHell'
KP, KS, KD = dict(age=.22, ash=0), dict(age=.24, ash=0), dict(age=.42, ash=0)
SPR = 'SprosseHell'
G1, G2, HG, RI = 4.20, 15.61, 18.75, 19.0                          # Gurt über dem Erdgeschoss, Gurt unter dem Dachgeschoss, Hauptgesims, Rinne
KN, FI, TI, TF = 21.86, 26.63, 1.2, 6.87                           # Knick und First der Mansarde, ihr Abstand hinter der Front

ACHS_S = (1.48, 3.48, 5.69, 7.68, 9.66, 11.66, 14.02, 16.44, 18.52, 20.63, 22.93, 25.02)
ACHS_N = (1.25, 3.45, 5.65, 7.75, 9.85, 12.05, 14.45, 16.90, 19.35, 21.80, 24.25)
ACHS_O = tuple(1.6 + (O_.L - 3.2) * i / 11 for i in range(12))
MITTE, SEITE = (0.0, -2.85, 2.85, -5.58, 5.58), (-12.57, -10.56, -8.50, 8.50, 10.56, 12.57)
ANSICHTEN = {
    'hof': ((838, 1.6, -175.2), (856, 10.5, -175.1), 76, (250, 38)), 'front': ((812, 1.6, -178), (856, 11, -175), 40, (250, 38)), 'foto0': ((869.5, 4, -112), (869.5, 11, -161), 40, (200, 40)),
    'krone': ((846, 9, -175.1), (856, 10.3, -175.1), 60, (240, 40)), 'giebel': ((838, 19.5, -178), (856, 20.6, -175.1), 34, (240, 40)), 'sued_nah': ((866, 1.6, -150), (864, 7, -161), 74, (200, 42)),
    'nord': ((888, 1.4, -205), (872, 9, -190), 74, (60, 45)), 'foto16': ((835.4, 1.8, -204.5), (862, 9, -186), 62, (290, 30)), 'dach': ((846, 32, -150), (866, 22, -174), 48, (220, 45)),
    'gaube': ((862, 20.5, -152), (863, 20.6, -161), 52, (200, 42)), 'luft': ((818, 46, -136), (866, 12, -175), 44, (230, 42)), 'ost': ((915, 14, -150), (882, 11, -175), 46, (130, 40)),
}


def _r(w, s, y, d):
    x, z = w.xz(s, d)
    return (x, y, z)


def versatz(ab):
    """Umriss mit eigenem Abstand je Seite (Süd, Ost, Ecke, Nord, West), als Punkte im Uhrzeigersinn der Wände"""
    L = []
    for w, a in zip((S_, O_, X_, N_, W_), ab):
        n = np.array([-w.t[0][1], w.t[0][0]])
        L.append((np.array(w.p[0]) + n * a, np.array(w.t[0])))
    out = []
    for i in range(5):
        (p, t), (q, u) = L[i - 1], L[i]
        k = np.linalg.solve(np.array([t, -u]).T, q - p)
        out.append(tuple(float(v) for v in p + t * k[0]))
    return out


def dachecke(ein):
    """Schnitt der eingerückten Ost- und Nordflucht, wenn die kurze Eckseite dazwischen schon ausgelaufen ist"""
    (p, t), (q, u) = [(np.array(w.p[0]) - np.array([-w.t[0][1], w.t[0][0]]) * ein, np.array(w.t[0])) for w in (O_, N_)]
    k = np.linalg.solve(np.array([t, -u]).T, q - p)
    return tuple(float(v) for v in p + t * k[0])


# Risalite je Seite: (s0, s1, Vorsprung)
RIS = {'S': [(4.30, 11.0, .17), (15.0, 22.2, .17)], 'O': [], 'X': [], 'N': [(4.55, 10.95, .17)],
       'W': [(HW - 11.83, HW - 9.27, .12), (HW - 4.30, HW + 4.30, .45), (HW + 9.27, HW + 11.83, .12)]}
POR = {'S': [(5.90, 9.30, .34), (16.75, 20.30, .34)], 'N': [(4.55, 10.95, .17)]}         # im Erdgeschoss


def abschnitte(k, w, eg=False):
    """Wandstreifen (s0, s1, d) einer Seite"""
    R = RIS[k]
    if eg and k in POR:
        R = []
        for a, b, v in RIS[k]:
            p = [q for q in POR[k] if a <= q[0] and q[1] <= b and q[2] > v]
            R += [(a, p[0][0], v), p[0], (p[0][1], b, v)] if p else [(a, b, v)]
    out, s = [], 0.0
    for a, b, v in R:
        if a > s + 1e-6:
            out.append((s, a, 0.0))
        out.append((a, b, v))
        s = b
    if w.L > s + 1e-6:
        out.append((s, w.L, 0.0))
    return out


def tiefe(k, w, s, eg=False):
    return next(d for a, b, d in abschnitte(k, w, eg) if a - 1e-6 <= s <= b + 1e-6)


def umriss(eg=False):
    """Grundriss mit allen Vorsprüngen als geschlossener Zug für Sockel, Gurte und Gesims"""
    P = []
    for k, w in zip('SOXNW', (S_, O_, X_, N_, W_)):
        for a, b, d in abschnitte(k, w, eg):
            P += [w.xz(a, d), w.xz(b, d)]
    out = [P[0]]
    for p in P[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > .01:
            out.append(p)
    return out


def sockelzuege(luecken):
    """Sockellinie in offene Züge teilen: vor Türen und Brunnen setzt sie aus. luecken = {Seite: [(s0, s1)]}"""
    Z, P = [], []
    for k, w in zip('SOXNW', (S_, O_, X_, N_, W_)):
        for a, b, d in abschnitte(k, w, True):
            s = a
            for u, v in sorted(q for q in luecken.get(k, []) if a <= (q[0] + q[1]) / 2 <= b):
                P += [w.xz(s, d), w.xz(u, d)]
                Z.append(P)
                P, s = [], v
            P += [w.xz(s, d), w.xz(b, d)]
    Z[0] = P + Z[0]
    out = []
    for P in Z:
        Q = [P[0]]
        for q in P[1:]:
            if math.hypot(q[0] - Q[-1][0], q[1] - Q[-1][1]) > .01:
                Q.append(q)
        out.append(Q)
    return out


SCHWELLE = {3: .48, 8: .30}                                       # Türschwellen der Südseite, der Neumarkt fällt nach Osten
TUER_N = -.52


def wand(g, k, w, ops, y0, y1, mat, eg=False, **q):
    """Putzflächen einer Seite mit den Rücksprüngen zwischen den Streifen"""
    T = abschnitte(k, w, eg)
    for i, (a, b, d) in enumerate(T):
        lochwand(g, w, a, b, y0, y1, [o for o in ops if a < o.c < b], d=d, mat=mat, **q)
        for e, s in ((i - 1, a), (i + 1, b)):
            if 0 <= e < len(T) and T[e][2] < d - 1e-6:
                wangen(g, w, a, b, y0, y1, T[e][2], d, mat, faces='l' if e < i else 'r', **q)


def fenster(g, w, s, br, y0, y1, d, kind='rect', fas=.135, rows=4, raum=0, alt=.24):
    """Kreuzstockfenster mit scharrierter Sandsteinfasche; y0, y1 = Glas, br = Glasbreite"""
    g.raum = raum
    rise = .19 if kind == 'seg' else None
    o = Op(s, br, y0, y1 - (rise or 0), kind, rise)
    g.fenster(w, o, .17, d=d, frame=[(fas, 0), (fas, .045), (.02, .045), (0, .02)], mat=SH, cols=2, rows=1, bar=.055, rahmen=.055, glas='GlasHaus', holz=SPR, age=alt, ash=0)
    zz = d - .17 + .02
    H = y1 - y0
    m = y0 + H * (.52 if rows == 4 else .60)
    g.box(w, o.a, o.b, m - .045, m + .045, zz, zz + .065, SPR, faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    for y in ([y0 + (m - y0) / 2, m + (y1 - m) / 2] if rows == 4 else [y0 + (m - y0) / 2]):
        g.box(w, o.a, o.b, y - .014, y + .014, zz, zz + .032, SPR, faces='ftb', **N0)
    g.grp = vor
    g.box(w, o.a - fas, o.b + fas, y0 - .125, y0, d, d + .045, SH, faces='flrb', age=alt + .06, ash=0)
    g.box(w, o.a - .03, o.b + .03, y0 - .012, y0 + .012, d - .12, d + .075, 'Zink', faces='flrtb', **N0)
    g.raum = 0
    return o


def eg_fenster(g, w, s, d, br=1.04):
    o = fenster(g, w, s, br, 1.19, 3.18, d, 'seg', .135, 4, 4)
    # Keilsteine der Putzquaderung über dem Stichbogen
    for q, h in ((-.17, .40), (.0, .46), (.17, .40)):
        u = q * 2.0
        P = [(s + q - .075, 3.34 - abs(q) * .1), (s + u - .10, 3.34 + h), (s + u + .10, 3.34 + h), (s + q + .075, 3.34 - abs(q) * .1)]
        g.poly(NU, [_r(w, a, y, d + .022) for a, y in P], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    return o


OG = ((4.91, 7.21), (9.24, 11.51), (13.05, 14.91))                # Glas im ersten, zweiten und dritten Obergeschoss


def normalseite(g, k, w, achsen, relief, eg):
    """Süd-, Nord- und Ostseite: gleiche Fenster in allen Achsen, Stucktafeln in den Risaliten. eg(s) -> Öffnung im Erdgeschoss oder None"""
    ops, unten = [], []
    for i, s in enumerate(achsen):
        d = tiefe(k, w, s)
        for y0, y1 in OG:
            ops.append(fenster(g, w, s, 1.07, y0, y1, d))
        ops.append(fenster(g, w, s, 1.07, 16.43, 17.80, d, 'seg', .14, 2))
        o = eg(i, s, tiefe(k, w, s, True))
        if o:
            unten.append(o)
    wand(g, k, w, unten, .81, G1 - .23, NU, True, **dict(KP, ash=1.0))
    wand(g, k, w, [o for o in ops if o.y0 < 15], G1, G2 - .30, PU, **KP)
    wand(g, k, w, [o for o in ops if o.y0 > 15], G2, 18.37, PU, **KP)
    for tr in relief:
        for j, i in enumerate(tr):
            s, d = achsen[i], tiefe(k, w, achsen[i])
            for (y0, y1), n in (((11.88, 12.91), 'quer'), ((7.58, 9.02), 'hoch')):
                g.box(w, s - .715, s + .715, y0, y1, d, d + .035, SH, age=.18, ash=0)
                rahmen = [(s - .715, y0), (s - .715, y1), (s + .715, y1), (s + .715, y0)]
                g.sweep(SH, rahmen, [(0, d + .035), (0, d + .075), (-.035, d + .080), (-.055, d + .035)], w=w, plane='v', closed=True, age=.2, ash=0)
                x, z = w.xz(s, d + .032)
                g.fig('co_%s_%s' % (n, 'lmr'[j]), x, y0 + .06, z, w.yaw(s), (y1 - y0) - .12, SH)
        # Putzstege neben den Fensterachsen
        X = [achsen[i] for i in tr]
        a, b, d = next(q for q in RIS[k] if q[0] < X[0] < q[1])
        rand = [a] + [v for u, v_ in zip(X, X[1:]) for v in (u + .84, v_ - .84)] + [b]
        for u, v in ((X[0] - .84, None), (X[-1] + .84, None)):
            pass
        for u, v in [(a, X[0] - .84)] + [(p + .84, q - .84) for p, q in zip(X, X[1:])] + [(X[-1] + .84, b)]:
            for y0, y1 in ((G1, G2 - .30), (G2, 18.37)):
                g.box(w, u, v, y0, y1, d, d + .028, PU, faces='flr', **KP)


# ---------- Türen und Portale
def portal_s(g, w, s, d, ys):
    """Hauseingang der Südseite: rotbraune Tür im Stichbogen, Ornamentfeld, Segmentgiebel vor dem Gurt"""
    br, yo = 2.20, 3.25
    o = Op(s, br, ys, yo - .28, 'seg', .28)
    g.fenster(w, o, .55, d=d, frame=[(.30, 0), (.30, .09), (.23, .12), (.16, .05), (.03, .05), (0, .02)], mat=SH, glas=None, holz=None, **KS)
    g.raum = 2
    tuer(g, w, s, br, ys, 2.35, d - .50, 2, 3, 'TuerRot')
    t = Op(s, br, 2.45, yo - .28, 'seg', .28)
    ss = t.ss(.2)
    g.between(w, ss, t.lo(ss), t.hi(ss), d - .48, 'GlasHaus', **N0)
    g.box(w, o.a, o.b, 2.33, 2.47, d - .50, d - .38, 'TuerRot', faces='ftb', **N0)
    for x in (s - br / 4, s, s + br / 4):
        g.box(w, x - .03, x + .03, 2.45, float(t.hi(x)), d - .48, d - .42, 'TuerRot', faces='flr', **N0)
    g.raum = 0
    # Ornament im Zwickel, darüber der Segmentgiebel
    x, z = w.xz(s, d + .01)
    g.fig('co_palmzweig', x, 3.42, z, w.yaw(s), .82, SH)
    b, yb, h = 1.62, 4.02, .62
    R = (b * b + h * h) / (2 * h)
    S = np.linspace(-b, b, 15)
    bo = [(s + u, yb + h - R + math.sqrt(R * R - u * u)) for u in S]
    g.sweep(SH, bo, [(.24, d - .10), (.24, d + .36), (.17, d + .36), (.12, d + .24), (.04, d + .20), (0, d + .10), (0, d)][::1], w=w, plane='v', caps=True, **KS)
    g.sweep(SH, [(s - b - .18, d), (s + b + .18, d)], [(.02, 3.80), (.10, 3.84), (.14, 3.92), (.30, 3.98), (.32, 4.06), (0, 4.10)], w=w, caps=True, **KS)
    ss = np.array([p[0] for p in bo])
    g.between(w, ss, np.full(len(ss), 4.08), np.array([p[1] + .02 for p in bo]), d + .06, PU, **KP)
    x, z = w.xz(s, d + .05)
    g.fig('co_palmzweig', x, 4.16, z, w.yaw(s), .60, SH)
    # Blech auf dem Giebel
    g.sweep('Zink', bo, [(.245, d - .12), (.245, d + .38), (.225, d + .38)], w=w, plane='v', **N0)
    for q in (-1, 1):
        volutenkonsole(g, w, s + q * 1.52, 3.18, 3.82, .22, .24, d, SH, KS)
        g.box(w, s + q * 1.52 - .13, s + q * 1.52 + .13, .81, 3.20, d, d + .03, SH, faces='flr', **KS)
    g.box(w, s - br / 2 - .30, s + br / 2 + .30, ys - .45, ys, d - .55, d + .32, 'Stone', faces='flrt', age=.62, ash=0)
    return Op(s, br + .56, .81, yo - .28 + .20, 'seg', .30)


def tuer_n(g, w, s, d):
    """Tür der Nordseite: hoher Stichbogen mit breiter Fasche, dunkelrote Tür mit Seitenlicht"""
    br, yo = 1.42, 3.34
    o = Op(s, br, TUER_N, yo - .24, 'seg', .24)
    g.fenster(w, o, .42, d=d, frame=[(.17, 0), (.17, .05), (.02, .05), (0, .02)], mat=SH, glas=None, holz=None, **KS)
    tuer(g, w, s, br, TUER_N, 2.42, d - .40, 1, 3, 'TuerRot')
    g.raum = 4
    t = Op(s, br, 2.52, yo - .24, 'seg', .24)
    ss = t.ss(.2)
    g.between(w, ss, t.lo(ss), t.hi(ss), d - .38, 'GlasHaus', **N0)
    g.box(w, o.a, o.b, 2.40, 2.54, d - .40, d - .30, 'TuerRot', faces='ftb', **N0)
    g.box(w, s - .03, s + .03, 2.54, float(t.hi(s)), d - .38, d - .33, 'TuerRot', faces='flr', **N0)
    g.raum = 0
    g.box(w, s - br / 2 - .20, s + br / 2 + .20, TUER_N - .5, TUER_N, d - .42, d + .24, 'Stone', faces='flrt', age=.62, ash=0)
    return Op(s, br + .28, .81, yo - .24, 'seg', .32)


def seiten(g):
    def sued(i, s, d):
        if i in (3, 8):
            return portal_s(g, S_, s, d, SCHWELLE[i])
        return eg_fenster(g, S_, s, d, .92 if i in (2, 4, 7, 9) else 1.04)
    normalseite(g, 'S', S_, ACHS_S, [(2, 3, 4), (7, 8, 9)], sued)
    normalseite(g, 'N', N_, ACHS_N, [(2, 3, 4)], lambda i, s, d: tuer_n(g, N_, s, d) if i in (2, 3, 4) else eg_fenster(g, N_, s, d))
    normalseite(g, 'O', O_, ACHS_O, [], lambda i, s, d: eg_fenster(g, O_, s, d))
    for y0, y1, m, k in ((.81, G1 - .23, NU, dict(KP, ash=1.0)), (G1, G2 - .30, PU, KP), (G2, 18.37, PU, KP)):
        g.panel(X_, 0, X_.L, y0, y1, [], 0, m, **k)
    for s in (2.47, 15.0 - .22, 24.0):
        rohr(g, S_, s, .1, RI - .45, d=.14 + tiefe('S', S_, s))
    for s in (2.35, 11.25, 25.35):
        rohr(g, N_, s, -.6, RI - .45)
    for s in (.35, O_.L / 2, O_.L - .4):
        rohr(g, O_, s, -.7, RI - .45)
    for w, S in ((S_, (4.42, 12.85, 22.05)), (N_, (4.35, 15.7, 23.0))):
        for s in S:
            wandlaterne(g, w, s, 3.55)


# ---------- Hoffront
def oval(g, w, s, d, art):
    """Ovalfenster: Mitte y 10,28, Glas 1,14 x 1,56, breite Fasche, innen ein kleineres Oval mit Strahlen"""
    ym, a, b = 10.28, .57, .78
    o = Op(s, 2 * a, ym - b, ym + b, 'oval', n=24)
    g.raum = 1
    g.fenster(w, o, .22, d=d, frame=[(.235, 0), (.235, .06), (.19, .085), (.05, .085), (.02, .05), (0, .02)], mat=SH, cols=2, rows=1, bar=.050, rahmen=.05, glas='GlasHaus', holz=SPR, **KS)
    g.raum = 0
    z = d - .20
    vor, g.grp = g.grp, 'nah'
    I = Op(s, 2 * a * .56, ym - b * .60, ym + b * .60, 'oval', n=16)
    g.sweep(SPR, I.contour(), [(.014, z), (.014, z + .034), (-.014, z + .034), (-.014, z)], w=w, plane='v', closed=True, **N0)
    g.box(w, o.a, o.b, ym - .014, ym + .014, z, z + .034, SPR, faces='ftb', **N0)
    for q in (-1, 1):
        for e in (-1, 1):
            c, n = math.cos(.80), math.sin(.80)
            P = [(s + q * a * f * c, ym + e * b * h * n) for f, h in ((.56, .60), (1.0, 1.0))]
            g.tube(SPR, [_r(w, x, y, z + .02) for x, y in P], .014, 4, **N0)
    g.grp = vor
    x, zz = w.xz(s, d + .02)
    g.fig(art, x, ym, zz, w.yaw(s), 1.0, SH)
    return Op(s, 2 * a + .44, ym - b - .22, ym + b + .22, 'oval', n=24)


def rundbogen(g, w, s, d):
    """hohes Rundbogenfenster des Festsaals mit Fächer im Bogen"""
    y0, yk, br = 4.20, 7.57, 1.60
    o = Op(s, br, y0, yk, 'arch', n=18)
    g.raum = 1
    g.fenster(w, o, .26, d=d, frame=[(.275, 0), (.275, .07), (.22, .10), (.06, .10), (.02, .05), (0, .02)], mat=SH, cols=4, rows=1, bar=.030, rahmen=.06, glas='GlasHaus', holz=None, **KS)
    g.raum = 0
    z = d - .24
    g.sweep(SPR, o.contour(), [(0, .05), (-.06, .05), (-.06, 0)], w=w, plane='v', base=z, **N0)
    g.box(w, s - .045, s + .045, y0, o.top - .02, z, z + .055, SPR, faces='flr', **N0)
    g.box(w, o.a, o.b, yk - .05, yk + .05, z, z + .07, SPR, faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.box(w, s + q * br / 4 - .014, s + q * br / 4 + .014, y0, yk, z, z + .035, SPR, faces='flr', **N0)
    for i in range(1, 6):
        y = y0 + (yk - y0) * i / 6
        g.box(w, o.a, o.b, y - .014, y + .014, z, z + .035, SPR, faces='ftb', **N0)
    g.sweep(SPR, [(s + .42 * math.cos(a), yk + .42 * math.sin(a)) for a in np.linspace(math.pi, 0, 11)], [(.014, z), (.014, z + .034), (-.014, z + .034), (-.014, z)], w=w, plane='v', **N0)
    for a in (.45, 1.0, math.pi - 1.0, math.pi - .45):
        g.tube(SPR, [_r(w, s + r * math.cos(a), yk + r * math.sin(a), z + .02) for r in (.42, .78)], .014, 4, **N0)
    g.grp = vor
    x, zz = w.xz(s, d + .06)
    g.fig('co_bogen', x, yk, zz, w.yaw(s), 1.0, SH)
    # Sohlbank auf dem Gurt, Verdachung über dem Schlussstein
    g.sweep(SH, [(s - 1.12, d), (s + 1.12, d)], [(.03, 9.02), (.10, 9.06), (.17, 9.13), (.18, 9.20), (0, 9.23)], w=w, caps=True, **KS)
    return Op(s, br + .50, y0, yk, 'arch', n=18)


def rankgitter(g, P, y0, y1, felder=None):
    """schmiedeeisernes Brüstungsgitter: Rahmen, gegenläufige C-Schwünge, vergoldete Palmette in der Mitte. P = Raumlinie [(x, z)]"""
    vor, g.grp = g.grp, 'nah'
    P = [np.array(p, float) for p in P]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        L = np.linalg.norm(b - a)
        t = (b - a) / L
        q = lambda s, y: (a[0] + t[0] * s, y, a[1] + t[1] * s)
        for y, r in ((y0 + .05, .012), (y0 + .16, .009), (y1 - .12, .009), (y1, .020)):
            g.tube('Eisen', [q(0, y), q(L, y)], r, 5, **N0)
        n = max(1, int(round(L / .82))) if felder is None else felder[i]
        b_ = L / n
        for j in range(n + 1):
            g.tube('Eisen', [q(b_ * j, y0), q(b_ * j, y1 + (.05 if j in (0, n) else 0))], .013, 5, **N0)
        H, ym = y1 - y0 - .28, (y0 + .16 + y1 - .12) / 2
        for j in range(n):
            m = b_ * (j + .5)
            for e in (-1, 1):
                for k in (-1, 1):
                    r = min(H * .24, b_ * .20)
                    c = (m + e * b_ * .27, ym + k * H * .25)
                    w_ = np.linspace(0, 5.0, 11)
                    g.tube('Eisen', [q(c[0] + e * r * (1 - .13 * v) * math.cos(v), c[1] - k * r * (1 - .13 * v) * math.sin(v)) for v in w_], .009, 4, **N0)
                g.tube('Eisen', [q(m + e * x, y0 + .16 + H * f) for x, f in ((.02, .0), (.07, .3), (.05, .6), (.11, .85), (.07, 1.0))], .008, 4, **N0)
            for y, r in ((ym - .02, .055), (ym + .10, .040), (ym - .15, .045)):                     # Goldrosetten
                x, _, z = q(m, 0)
                g.lathe('Gold', (x, z), [(0, y - r), (r * .8, y - r * .5), (r, y), (r * .7, y + r * .6), (0, y + r)], 6, **N0)
            for e in (-1, 1):
                x, _, z = q(m + e * b_ * .27, 0)
                g.lathe('Gold', (x, z), [(0, ym - .035), (.032, ym), (0, ym + .035)], 5, **N0)
    g.grp = vor


def balkon(g, w, s, d):
    """Mittelbalkon auf zwei Steinkonsolen über dem Wandbrunnen"""
    a, t = 1.64, .92
    R = [(s - a, d), (s - a, d + t - .30), (s - a + .30, d + t - .30), (s - a + .30, d + t), (s + a - .30, d + t), (s + a - .30, d + t - .30), (s + a, d + t - .30), (s + a, d)]
    pr = [(-.16, 3.84), (-.10, 3.88), (-.04, 3.97), (.03, 4.00), (.05, 4.07), (.05, 4.13), (.0, 4.15)]
    g.sweep('Stone', R, pr, w=w, caps=True, age=.50, ash=0)
    W = [w.xz(*p) for p in R]
    for y, n, k in ((4.15, 1, .45), (3.84, -1, .75)):
        g.poly('Stone', [(x, y, z) for x, z in W], n=(0, n, 0), age=k, ash=0)
    for q in (-1, 1):
        volutenkonsole(g, w, s + q * 1.30, 2.86, 3.86, .34, .62, d, 'Stone', dict(age=.48, ash=0))
        x, z = w.xz(s + q * 1.30, d + .30)
        g.leaf((x, 3.42, z), (w.n[0][0], 0, w.n[0][1]), (0, 1, 0), .42, .30, .16, 'Stone', nu=3, nv=5, age=.5, ash=0)
    i = .06
    G = [w.xz(*p) for p in [(s - a + i, d), (s - a + i, d + t - .30 - i), (s - a + .30 + i, d + t - .30 - i), (s - a + .30 + i, d + t - i), (s + a - .30 - i, d + t - i), (s + a - .30 - i, d + t - .30 - i), (s + a - i, d + t - .30 - i), (s + a - i, d)]]
    rankgitter(g, G, 4.17, 5.06, [1, 1, 1, 3, 1, 1, 1])


def wandbrunnen(g, w, s, d):
    """Nische unter dem Balkon mit Muschelschale, zwei Kindern und Delphin, davor das geschweifte Becken"""
    o = Op(s, 1.62, .55, 2.70, 'arch', n=16)
    g.fenster(w, o, .42, d=d, frame=[(.26, 0), (.26, .06), (.21, .09), (.13, .04), (.06, .06), (0, .02)], mat='Stone', glas=None, holz=None, age=.34, ash=0)
    ss = o.ss(.2)
    g.between(w, ss, o.lo(ss), o.hi(ss), d - .40, 'Stone', age=.30, ash=.3)
    g.box(w, s - 1.12, s + 1.12, 2.62, 2.74, d, d + .12, 'Stone', age=.34, ash=0)
    x, z = w.xz(s, d - .38)
    g.fig('co_brunnen', x, 1.62, z, w.yaw(s), .84, SH)
    # Becken: geschweifter Rand, unten zurückgesetzt
    th = np.linspace(0, math.pi, 17)
    R = [(s - 1.20 * math.cos(a) * (1 - .10 * math.sin(2 * a) ** 2), d + .02 + .86 * math.sin(a) ** .8) for a in th]
    g.sweep('Granit', R, [(-.10, .3), (-.10, .74), (-.02, .80), (.03, .90), (-.02, 1.00), (.03, 1.08), (.06, 1.16), (.02, 1.22), (-.12, 1.22), (-.16, 1.14)], w=w, caps=False, **N0)
    q = Wand([w.xz(s - 1.2, 0), w.xz(s + 1.2, 0)])
    I = [w.xz(s - (1.04) * math.cos(a) * (1 - .10 * math.sin(2 * a) ** 2), d - .02 + .72 * math.sin(a) ** .8) for a in th]
    g.poly('Wasser', [(x, 1.15, z) for x, z in I], n=(0, 1, 0), **N0)
    K_ = [w.xz(p, e) for p, e in R]
    g.kol(K_ if flaeche2(K_) < 0 else K_[::-1], -.2, 1.22)
    return Op(s, 1.62 + .50, .55, 2.70, 'arch', n=16)


def hoftuer(g, w, s, d):
    """verglaste Saaltür zum Ehrenhof im Stichbogen"""
    o = Op(s, 1.62, .66, 3.18, 'seg', .32)
    g.raum = 4
    g.fenster(w, o, .30, d=d, frame=[(.16, 0), (.16, .05), (.02, .05), (0, .02)], mat=SH, cols=4, rows=1, bar=.045, rahmen=.075, glas='GlasHaus', holz=SPR, **KS)
    g.raum = 0
    z = d - .28
    for y, h in ((2.62, .055), (1.12, .16)):
        g.box(w, o.a, o.b, y - h, y + h, z, z + .06, SPR, faces='ftb', **N0)
    return o


def hoffront(g):
    w, D = W_, lambda o, eg=False: tiefe('W', W_, HW + o, eg)
    oben, unten = [], []
    for o in MITTE + SEITE:
        s, d = HW + o, D(o)
        oben.append(fenster(g, w, s, 1.07, 13.05, 14.91, d))
        oben.append(fenster(g, w, s, 1.07, 16.43, 17.80, d, 'seg', .14, 2))
        x, z = w.xz(s, d + .03)
        if abs(o) < 3:
            for y in (15.05, 17.98):
                g.fig('co_kranz', x, y, z, w.yaw(s), .82 if y > 16 else .72, SH)
    for o in SEITE:
        s, d = HW + o, D(o)
        oben.append(fenster(g, w, s, 1.07, 9.24, 11.51, d))
        if abs(o) == 10.56:
            x, z = w.xz(s, d + .03)
            g.fig('co_kranz', x, 11.68, z, w.yaw(s), .9, SH)
            g.sweep(SH, [(s - .95, d), (s + .95, d)], [(.02, 11.98), (.12, 12.04), (.16, 12.12), (.17, 12.18), (0, 12.22)], w=w, caps=True, **KS)
    for o in MITTE:
        s, d = HW + o, D(o)
        oben.append(oval(g, w, s, d, 'co_mitte' if o == 0 else 'co_oval_bluete' if abs(o) < 3 else 'co_oval_helm'))
        oben.append(rundbogen(g, w, s, d))
        if o == 0:
            unten.append(wandbrunnen(g, w, s, d))
            balkon(g, w, s, d)
        else:
            unten.append(hoftuer(g, w, s, d))
            rankgitter(g, [w.xz(s - .80, d + .02), w.xz(s + .80, d + .02)], 4.24, 5.04, [1])
    wand(g, 'W', w, unten, .55, G1 - .23, NU, **dict(KP, ash=1.0))
    wand(g, 'W', w, [o for o in oben if o.y0 < 15], G1, G2 - .30, PU, **KP)
    wand(g, 'W', w, [o for o in oben if o.y0 > 15], G2, 18.37, PU, **KP)
    # Lisenen zwischen den Achsen, dazwischen liegen die Putzfelder vertieft
    f = 1.03
    B = [(-4.30, -2.85 - f), (-2.85 + f, -f), (f, 2.85 - f), (2.85 + f, 4.30)]
    B += [(-HW + .02, -12.57 - .86), (-9.27, -8.50 - .82), (-8.50 + .84, -5.58 - f), (-5.58 + f, -4.30), (4.30, 5.58 - f), (5.58 + f, 8.50 - .84), (8.50 + .82, 9.27), (12.57 + .86, HW - .02)]
    for a, b in B:
        d = D((a + b) / 2)
        if b - a < .08:
            continue
        for y0, y1 in ((G1, 11.90 if abs(a + b) < 9 else G2 - .30), (12.25, G2 - .30), (G2, 18.37)):
            if y0 == 12.25 and abs(a + b) >= 9:
                continue
            g.box(w, HW + a, HW + b, y0, y1, d, d + .055, PU, faces='flr', **KP)
    # Gesims über den Ovalfenstern: über den Konsolen verkröpft, in der Mitte als Bogen hochgezogen
    d = D(0)
    GP = [(.03, 11.93), (.08, 11.97), (.14, 12.05), (.24, 12.09), (.26, 12.19), (0, 12.24)]
    for e in (-1, 1):
        L = [(HW + e * 4.52, d), (HW + e * 1.98, d), (HW + e * 1.98, d + .14), (HW + e * 1.60, d + .14)]
        g.sweep(SH, L[::e] if e < 0 else L[::-1], GP, w=w, caps=True, **KS) if e > 0 else g.sweep(SH, L, GP, w=w, caps=True, **KS)
        volutenkonsole(g, w, HW + e * 1.78, 11.02, 11.94, .36, .26, d, SH, KS)
    b, h = 1.60, .74
    R = (b * b + h * h) / (2 * h)
    u = np.linspace(-1, 1, 19)
    bo = [(HW + b * math.sin(v * math.pi / 2), 11.93 + h * math.cos(v * math.pi / 2) ** .9) for v in u]
    g.sweep(SH, bo, [(.30, d - .02), (.30, d + .40), (.20, d + .38), (.16, d + .28), (.08, d + .22), (.04, d + .12), (0, d + .10), (0, d)], w=w, plane='v', caps=True, **KS)
    g.sweep('Zink', bo, [(.306, d), (.306, d + .41), (.285, d + .41)], w=w, plane='v', **N0)
    # Stuckrahmen im Bogenfeld
    g.sweep(PU, [(HW + 1.30 * math.sin(v * math.pi / 2), 11.75 + .72 * math.cos(v * math.pi / 2)) for v in u], [(.03, d), (.03, d + .03), (0, d + .03), (0, d)], w=w, plane='v', caps=True, **KP)


# ---------- Gesimse, Attika, Dach
def gesimse(g):
    U, V = umriss(True), umriss()
    L = {'S': [(ACHS_S[i] - 1.40, ACHS_S[i] + 1.40) for i in SCHWELLE], 'N': [(ACHS_N[i] - .88, ACHS_N[i] + .88) for i in (2, 3, 4)],
         'W': [(HW + o - (1.26 if o == 0 else .97), HW + o + (1.26 if o == 0 else .97)) for o in MITTE]}
    for P in sockelzuege(L):
        g.sweep('Stone', P, [(.09, FUSS), (.09, .70), (.03, .79), (0, .82)], caps=True, age=.55, ash=.8)
    k = dict(closed=True, **KS)
    g.sweep(SH, V, [(0, 3.96), (.05, 4.00), (.09, 4.08), (.10, 4.16), (.0, 4.21)], **k)
    # im Erdgeschoss springen die Portalzonen weiter vor: Streifen zwischen Gurt und Wand schließen
    for q in POR['S']:
        g.box(S_, q[0], q[1], 3.94, 4.16, .10, q[2] + .10, SH, faces='flrtb', **KS)
    g.sweep(SH, V, [(0, 15.30), (.04, 15.34), (.08, 15.42), (.16, 15.47), (.18, 15.56), (.02, 15.62), (0, 15.62)], **k)
    g.sweep(SH, V, [(0, 18.36), (.05, 18.40), (.09, 18.47), (.16, 18.50), (.26, 18.58), (.38, 18.62), (.42, 18.70), (.46, 18.76), (.40, 18.80), (0, 18.84)], **k)


def docken(g, w, s0, s1, y0, d, h=1.05, dick=.16, beid=True, mat=SH, k=KD):
    """Attika mit paarweise durchbrochenen Ovalen (flache Platten statt gedrehter Docken)"""
    ho = [(d, y0), (d, y0 + .17)]
    g.box(w, s0, s1, y0, y0 + .17, d - dick - .05, d + .05, mat, faces='ftb', **k)
    g.rect(Wand([w.xz(s1, d - dick - .05), w.xz(s0, d - dick - .05)]), 0, s1 - s0, y0, y0 + .17, 0, mat, **k)
    u, o = y0 + .17, y0 + h - .17
    n = max(1, int((s1 - s0 - .10) / .355))
    st = (s1 - s0) / n
    nk = 4 if lmlib.GROB else 7
    ops = [] if lmlib.FLACH else [Op(s0 + st * (i + .5), .205, u + .07, o - .07, 'oval', n=nk) for i in range(n)]
    r = Wand([w.xz(s1, d - dick), w.xz(s0, d - dick)])
    g.panel(w, s0, s1, u, o, ops, d, mat, **k)
    if beid:
        g.panel(r, 0, s1 - s0, u, o, [Op(s1 - q.c, q.w, q.y0, q.y1, 'oval', n=nk) for q in ops[::-1]], 0, mat, **k)
    for q in ops:
        g.sweep(mat, q.contour(), [(.055, 0), (.045, .025), (.01, .03), (0, 0), (0, -dick)], w=w, plane='v', closed=True, base=d, age=.45, ash=0)
    pr = [(-dick - .05, o + .0), (.05, o), (.09, o + .05), (.09, o + .12), (.04, o + .17), (-dick - .04, o + .17), (-dick - .09, o + .12), (-dick - .09, o + .05), (-dick - .05, o)]
    g.sweep(mat, [(s0, d), (s1, d)], pr, w=w, caps=True, age=.55, ash=0)


def postament(g, w, s, d, br, y0, y1, dick=.34, mat=SH):
    P = [w.xz(s - br / 2, d - dick), w.xz(s + br / 2, d - dick), w.xz(s + br / 2, d), w.xz(s - br / 2, d)]
    P = P if flaeche2(P) < 0 else P[::-1]
    g.sweep(mat, P, [(.03, y0), (.03, y0 + .16), (0, y0 + .18), (0, y1 - .16), (.04, y1 - .13), (.06, y1 - .05), (.03, y1), (-dick / 2 + .001, y1 + .005)], closed=True, **KD)


def attika(g):
    w, y0 = W_, 18.90
    g.box(w, .0, w.L, 18.80, y0, -.55, .12, SH, faces='flrt', **KD)
    d0 = -.02
    P = [-HW + .30, -10.3 - 1.05, -10.3 + 1.05, -7.3, -4.95]
    for e in (-1, 1):
        X = [e * p for p in (HW - .30, 11.55, 9.45, 7.30, 5.10)]
        for i, o in enumerate(X):
            postament(g, w, HW + o, d0 + .03, .52, y0, 19.98)
        for a, b in zip(X, X[1:]):
            a, b = sorted((a, b))
            docken(g, w, HW + a + .26, HW + b - .26, y0, d0)
    # Dreiecksgiebel
    m, dg = HW, .45
    b, yb, yt = 4.62, 18.84, 21.06
    f = (yt - yb) / b
    R = [(m - b, yb), (m, yt), (m + b, yb)]
    g.sweep(SH, R, [(.30, dg - .5), (.30, dg + .46), (.22, dg + .44), (.15, dg + .32), (.10, dg + .20), (.03, dg + .16), (0, dg + .06), (0, dg - .05)], w=w, plane='v', caps=True, age=.30, ash=0)
    g.poly(PU, [_r(w, m - b, yb, dg - .04), _r(w, m, yt, dg - .04), _r(w, m + b, yb, dg - .04)], n=(w.n[0][0], 0, w.n[0][1]), **KP)
    x, z = w.xz(m, dg - .03)
    g.fig('co_wappen', x, yb + .02, z, w.yaw(m), .98, SH)
    # Blechdach hinter dem Giebel bis in die Mansarde
    ko = lambda s: yt + .30 * math.hypot(1, f) - abs(s - m) * f
    for e in (-1, 1):
        q = [_r(w, m + e * (b + .30), ko(m + e * (b + .30)), dg + .44), _r(w, m, ko(m), dg + .44), _r(w, m, ko(m), -1.6), _r(w, m + e * (b + .30), ko(m + e * (b + .30)), -1.0)]
        g.dach('Zink', q if e < 0 else q[::-1], **N0)
    # Vase auf der Spitze, Kindergruppen auf den Schrägen, Vasen auf der Attika
    ys = ko(m) - .02
    postament(g, w, m, dg + .25, .62, ys - .25, ys + .34, .62)
    x, z = w.xz(m, dg - .06)
    g.fig('co_vase', x, ys + .34, z, w.yaw(m), 2.05, SH)
    for e in (-1, 1):
        s = m + e * 3.42
        postament(g, w, s, dg + .22, 1.10, ko(s) - .45, 20.40, .62)
        x, z = w.xz(s, dg - .09)
        g.fig('co_dach' if e < 0 else 'co_dach_r', x, 20.40, z, w.yaw(s), 1.36, SH)
        x, z = w.xz(m + e * 7.30, d0 - .14)
        g.fig('co_vase', x, 19.98, z, w.yaw(m), 1.45, SH)
    for o in (HW - .15,):
        for e, W2, s in ((-1, N_, N_.L - .16), (1, S_, .16)):
            postament(g, W2, s, .0, .34, y0, 19.98, .5)


def kopfgaube(g, w, s, d, y0, klein=False, zier=False):
    """Mansardgaube: hell gestrichener Rahmen mit Ohren unter gebogener Blechverdachung"""
    if klein:
        br, h, fr, hr = .62, .72, .15, .14
    else:
        br, h, fr, hr = .86, 1.42, .20, .20
    b = br / 2 + fr
    o = Op(s, br, y0 + .16, y0 + h - hr, 'seg', hr)
    g.raum = 2 if klein else 0
    g.fenster(w, o, .13, d=d, frame=[(.05, 0), (.05, .02), (0, .02)], mat='PutzWeiss', cols=2, rows=1 if klein else 3, bar=.030, rahmen=.045, glas='GlasHaus', holz=SPR, age=.2, ash=0)
    g.raum = 0
    n = 5 if lmlib.GROB else 9
    S = np.linspace(s - b, s + b, n)
    H = np.array([y0 + h + .13 - (.16 if klein else .22) * ((x - s) / b) ** 2 for x in S])
    oben = lambda x: np.interp(x, S, H)
    # Stirn: Fläche zwischen Öffnung und Verdachung
    ax = np.unique(np.concatenate([S, o.ss(.5 if lmlib.GROB else .2)]))
    for u, v in zip(ax, ax[1:]):
        c = (u + v) / 2
        inn = o.a < c < o.b
        P = [(u, float(o.hi(min(max(u, o.a), o.b))) if inn else y0 - .25), (u, float(oben(u))), (v, float(oben(v))), (v, float(o.hi(min(max(v, o.a), o.b))) if inn else y0 - .25)]
        g.poly('PutzWeiss', [_r(w, a, y, d) for a, y in P], n=(w.n[0][0], 0, w.n[0][1]), age=.22, ash=0)
        if inn:
            g.poly('PutzWeiss', [_r(w, a, y, d) for a, y in ((u, y0 - .25), (u, o.y0), (v, o.y0), (v, y0 - .25))], n=(w.n[0][0], 0, w.n[0][1]), age=.22, ash=0)
    g.box(w, o.a - .05, o.b + .05, o.y0 - .06, o.y0, d, d + .07, 'Zink', faces='flrtb', **N0)
    tief = 2.6 if not klein else 1.5
    for q in (-1, 1):
        x = s + q * b
        g.poly('ZinkDach', [_r(w, x, y, e) for y, e in ((y0 - .25, d), (float(H[0]), d), (float(H[0]), d - tief), (y0 - .25, d - tief))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), age=.35, ash=0)
        if not klein:                                             # geschweiftes Ohr am Fuß
            g.box(w, x - .02 if q > 0 else x - .13, x + .13 if q > 0 else x + .02, y0 - .22, y0 + .28, d - .10, d + .03, 'PutzWeiss', faces='flrt', age=.25, ash=0)
            g.scheibe(w, x + q * .06, y0 + .30, [(.09, d - .06), (.09, d + .035), (.04, d + .05), (0, d + .04)], 9, 'PutzWeiss', age=.25, ash=0)
    # Verdachung
    V = np.empty((n, 3, 3))
    N = np.empty((n, 3, 3))
    for i, (x, y) in enumerate(zip(S, H)):
        k = np.array([w.t[0][0], 0, w.t[0][1]]) * (2 * (.16 if klein else .22) * (x - s) / b ** 2) + np.array([0, 1.0, 0])
        for j, e in enumerate((d + .16, d - .5, d - tief)):
            V[i, j], N[i, j] = _r(w, s + (x - s) * 1.09, y + .045, e), k / np.linalg.norm(k)
    g.grid('ZinkDach', V, N, np.stack([np.repeat(S[:, None], 3, 1), np.repeat([[0, .66, tief]], n, 0)], -1), age=.35, ash=0)
    g.sweep('PutzWeiss', [(s + (x - s) * 1.09, y - .05) for x, y in zip(S, H)], [(.095, d), (.095, d + .16), (.05, d + .16), (.02, d + .08), (0, d + .06), (0, d)], w=w, plane='v', caps=True, age=.25, ash=0)
    if zier:
        x, z = w.xz(s, d + .02)
        t = float(H[n // 2]) + .05
        g.lathe(SH, (x, z), [(.10, t), (.10, t + .10), (.05, t + .14), (.11, t + .24), (.12, t + .32), (.06, t + .42), (.02, t + .54), (0, t + .56)], 8, **KD)


def dach(g):
    alle = (S_, O_, X_, N_, W_)
    T, K, F = versatz((.30, .30, .30, .30, -.42)), versatz((-TI,) * 5), versatz((-TF,) * 5)
    K2 = versatz((-TI + .16,) * 5)
    h = lambda p, y: (p[0], y, p[1])
    for i in range(5):
        j = (i + 1) % 5
        patch(g, h(T[i], RI - .02), h(T[j], RI - .02), h(K[i], KN), h(K[j], KN), alt=.30)
    # Die kurze Eckseite läuft im Oberdach schon nach einem Zehntel der Höhe in die Spitze A aus, darüber stoßen Ost- und Nordfläche
    # im Grat zusammen. Mit fünf Ecken bis oben wäre ihre Fläche verdreht und das Dach dort offen.
    f = math.dist(K2[2], K2[3])
    f = f / (f + math.dist(F[2], F[3]))
    m_ = lambda a, b: tuple(a[k] + (b[k] - a[k]) * f for k in (0, 1))
    A, B1, B4, ya = m_(K2[2], F[2]), m_(K2[1], F[1]), m_(K2[4], F[4]), KN + .16 + (FI - KN - .16) * f
    FN = dachecke(TF)
    for a, b, c, d, y0, y1 in ((K2[0], K2[1], F[0], F[1], 0, 1), (K2[4], K2[0], F[4], F[0], 0, 1), (K2[1], K2[2], B1, A, 0, .5), (B1, A, F[1], FN, .5, 1), (K2[3], K2[4], A, B4, 0, .5), (A, B4, FN, F[4], .5, 1)):
        Y = {0: KN + .16, .5: ya, 1: FI}
        patch(g, h(a, Y[y0]), h(b, Y[y0]), h(c, Y[y1]), h(d, Y[y1]), m=5, alt=.36)
    n = np.cross(np.array(h(K2[3], 0)) - h(K2[2], 0), np.array(h(A, ya)) - h(K2[2], KN + .16))
    n = n * np.sign(n[1])
    g.poly('Biber', [h(K2[2], KN + .16), h(K2[3], KN + .16), h(A, ya)], n=tuple(n / np.linalg.norm(n)), age=.36)
    # Gesims am Knick mit Rinne
    g.sweep('ZinkDach', K, [(-.03, KN - .16), (.02, KN - .12), (.06, KN - .02), (.16, KN + .02), (.18, KN + .12), (.20, KN + .16), (-.05, KN + .20)], closed=True, age=.55, ash=0)
    # Rinne der Haupttraufe, im Westen hinter der Attika nicht sichtbar
    U = umriss()
    X = [p for p in U]
    iw = X.index(min(X, key=lambda p: math.hypot(p[0] - E[0], p[1] - E[1])))
    g.sweep('Zink', X[:iw + 1], [(.34, RI - .20), (.44, RI - .20), (.52, RI - .12), (.53, RI - .01), (.50, RI), (.47, RI - .08), (.30, RI - .10)], **N0)
    g.sweep('Biber', [T[0], T[1], T[2], T[3], T[4]], [(-.02, RI - .10), (.0, RI - .10), (.0, RI)], age=.5, ash=0)
    # Grate und First
    from kanzleihaus import first
    for i in range(5):
        first(g, h(T[i], RI), h(K[i], KN))
        first(g, h(K2[i], KN + .18), h(A, ya) if i in (2, 3) else h(F[i], FI))
    first(g, h(A, ya), h(FN, FI))
    F4 = (F[0], F[1], FN, F[4])
    for a, b in zip(F4, F4[1:] + F4[:1]):
        first(g, h(a, FI + .02), h(b, FI + .02))
    mi = np.mean(np.array(F4), axis=0)
    I4 = [tuple(mi + (np.array(q) - mi) * .34) for q in F4]
    yi = 22.75
    for a, b, c, d in zip(F4, F4[1:] + F4[:1], I4, I4[1:] + I4[:1]):
        patch(g, h(b, FI), h(a, FI), h(d, yi), h(c, yi), m=4, alt=.36)
    g.poly('Blechdeck', [h(q, yi) for q in I4], n=(0, 1, 0), age=.5, ash=1)
    for u, l, q, ho in (((-1.0, -.6), 1.1, .8, 1.5), ((.9, .8), .6, .6, 1.0)):
        P = [(mi[0] + u[0] + i * l, mi[1] + u[1] + j * q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep('Zink', P, [(0, yi - .05), (0, yi + ho)], closed=True, **N0)
        g.poly('Zink', [h(q_, yi + ho) for q_ in P], n=(0, 1, 0), **N0)
    # Schneefang über dem Knick
    vor, g.grp = g.grp, 'nah'
    q = versatz((-TI - .25,) * 5)
    yq = KN + .16 + (.41) * (FI - KN - .16) / (TF - TI + .16)
    for i in range(5):
        a, b = np.array(q[i]), np.array(q[(i + 1) % 5])
        L = np.linalg.norm(b - a)
        w = Wand([tuple(a), tuple(b)])
        for y in (.06, .15, .24):
            g.box(w, 0, w.L, yq + y, yq + y + .018, -.01, .01, 'Zink', faces='ft', **N0)
        for s in np.arange(.3, w.L, .95):
            g.box(w, s - .012, s + .012, yq - .05, yq + .27, -.012, .012, 'Zink', faces='flr', **N0)
    g.grp = vor
    # Gauben: große in der Mansarde, kleine im Oberdach
    neig = (KN - RI) / (TI + .30)
    for w, X in ((S_, ACHS_S[1:11]), (N_, ACHS_N[:]), (O_, ACHS_O[1:11])):
        for s in X:
            if 1.0 < s < w.L - 1.0:
                kopfgaube(g, w, s, .02, 19.60)
    for o, z in ((-10.3, 1), (10.3, 1), (-5.56, 0), (5.56, 0)):
        kopfgaube(g, W_, HW + o, -.50, 19.55 if z else 19.45, False, bool(z))
    yk = KN + .55
    dk = -TI - (yk - KN) * (TF - TI) / (FI - KN) + .35
    for w, X in ((S_, (7.9, 11.6, 16.0, 20.1)), (N_, (6.3, 10.6, 14.9, 19.2)), (O_, (7.6, 11.8, 16.0, 20.2)), (W_, (HW - 4.6, HW, HW + 4.6))):
        for s in X:
            kopfgaube(g, w, s, dk, yk, True)
    # Schornsteine auf dem West- und dem Ostfirst
    for w, X in ((W_, (HW - 5.6, HW + 5.6)), (O_, (HW - 5.6, HW + 5.6))):
        for s in X:
            P = [w.xz(s + a, -TF + b) for a, b in ((-.72, -.48), (.72, -.48), (.72, .48), (-.72, .48))]
            P = P if flaeche2(P) < 0 else P[::-1]
            g.sweep(PU, P, [(0, FI - .7), (0, FI + .98)], closed=True, **KD)
            g.sweep(SH, P, [(0, FI + .96), (.05, FI + 1.0), (.10, FI + 1.10), (.10, FI + 1.18), (-.10, FI + 1.24)], closed=True, **KD)
            g.poly('Eisen', [(x, FI + 1.22, z) for x, z in P], n=(0, 1, 0), **N0)


def kollision(g):
    R = [w.xz(0, .10) for w in (S_, O_, X_, N_, W_)]
    g.kol(R, -2.0, 19.0)
    g.kol(versatz((-1.0,) * 5), 18.9, 22.5)
    v = versatz((-4.6,) * 5)
    g.kol([v[0], v[1], dachecke(4.6), v[4]], 22.4, FI)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(.5, 0), (21.86, 1.5), (26.63, 1.45)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    seiten(g)
    hoffront(g)
    gesimse(g)
    attika(g)
    dach(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts streift schwaches Licht aus dem Ehrenhof die Hoffront"""
    out = []
    for o, watt in ((-4.2, 420), (0, 520), (4.2, 420)):
        x, z = W_.xz(HW + o, 3.4)
        out.append(((x, .9, z), watt))
    return out
