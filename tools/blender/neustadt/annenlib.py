"""Annenkirche: gemeinsame Maße, geschwungener Umriss, Pilaster, Gebälk, Putzflächen und Fenster der drei Teilmodelle.

Rahmen: Ursprung in der Mitte des Kirchenschiffs, x = Längsachse nach Nordosten zum Turm, z = nach Südosten, y = Höhe im Spiel.
Belegt: Grundriss des Turms aus LoD2 (DESNATPU1000IzLI), Achsen, Höhen und Schwung der Langseiten aus fünf gemeinsam gelösten Fotokameras
(2014 bis 2026), rund ±0,1 bis 0,15 m genau, am Turm ±0,2 bis 0,3 m. Beide Langseiten sind nach denselben Maßen gebaut.
Angenommen: Räume hinter den Fenstern, Fußpunkt des südlichen Schornsteins, Rückseite der Turmgeschosse.
"""
import kanzleilib
from kanzleilib import *
strahler = lambda: []                                         # die Elbfluter der Staatskanzlei gelten hier nicht
from dreikoeniglib import quaderwand, stein, flaeche
from akademielib import modillons, schrift

OX, OZ, YAW = -199.24, 184.08, 49.72
FUSS, SOK, BA = 2.45, 3.72, 4.25                            # Unterkante im Boden, Oberkante Sockelplatte, Oberkante Pilasterbasis
SCH = .553                                                  # Schichthöhe der Putzfugen
KU, AR, AO, FR, TR = 13.95, 15.10, 15.84, 17.12, 18.05      # Kapitell, Architrav, Fries, Kranzgesims, Traufe
HX, HZ, CX, CR = 16.36, 11.17, -3.33, 16.77                 # halbe Länge und Breite des Schiffs, Mittelpunkt und Halbmesser der Chorwand
TX = 21.85                                                  # Turmfront im untersten Geschoss
CUT = 9.2                                                   # |z|, bei dem der Chor an das Schiff stößt
PUTZ, HOLZ, RINNE = 'PutzSand', 'SprosseHell', 'BlechDunkel'
SAAL, FOYER, DACHBODEN = 1, 1, 2
ALT = .52                                                   # Patina des Sandsteins, Nordwestseite dunkler
FUGEN = [BA + SCH * k for k in (1, 6, 7, 11, 12, 17)]       # waagerechte Doppelfugen der Pilaster

# Schwung der Langseite zwischen den Pilastern: x, |z|
WELLE = [(3.42, 12.02), (3.67, 11.84), (3.92, 11.66), (4.17, 11.51), (4.43, 11.36), (4.71, 11.25), (5.0, 11.14), (5.27, 11.06), (5.6, 10.99), (5.94, 10.95),
         (6.24, 10.93), (6.54, 10.94), (6.83, 10.97), (7.13, 11.01), (7.42, 11.08), (7.71, 11.17), (8.04, 11.33)]


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 60.0, "zelle": 34.0, "boden": -.2, "notes": notiz}, **k)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


# ---------------------------------------------------------------- Umriss
def _bogen(z0, z1, n=30):
    a = np.linspace(math.asin(z0 / CR), math.asin(z1 / CR), n + 1)
    return [(CX - CR * math.cos(t), CR * math.sin(t)) for t in a]


class Umriss:
    """Offene Grundrisslinie aus geraden und geschwungenen Wänden, von der Turmseite im Norden um den Chor bis zur Turmseite im Süden.
    Orte sind (Wand, s); Glieder laufen verkröpft um Pilaster und Ecken."""

    def __init__(self, teile):
        self.n = [t[0] for t in teile]
        self.w = [Wand(P, glatt=gl, ds=.42) for _, P, gl in teile]
        self.i = {n: i for i, n in enumerate(self.n)}

    def s(self, name, c):
        """Hauskoordinate (x an den Langseiten und am Turm, z an Schultern und Chor) als Lauflänge der Wand"""
        w = self.w[self.i[name]]
        p = np.array(w.p)
        k = 0 if name[0] in 'NSTV' else 1
        c_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        o = np.argsort(p[:, k])
        return float(np.interp(c, p[o, k], c_[o]))

    def wand(self, name):
        return self.w[self.i[name]]

    def zug(self, von, bis, vor, d=0.0):
        """Punkte von (Wand, s) bis (Wand, s); vor = {Wand: [(a, b, Vorsprung)]} in Hauskoordinaten"""
        i0, i1, seg = self.i[von[0]], self.i[bis[0]], []
        for i in range(i0, i1 + 1):
            w, nm = self.w[i], self.n[i]
            a0, b0 = (von[1] if i == i0 else 0.0), (bis[1] if i == i1 else w.L)
            V = [tuple(sorted((self.s(nm, a), self.s(nm, b)))) + (p,) for a, b, p in vor.get(nm, ())]
            T = sorted({round(t, 5) for t in [a0, b0] + [x for v in V for x in v[:2]] if a0 - 1e-6 <= t <= b0 + 1e-6})
            for a, b in zip(T[:-1], T[1:]):
                if b - a > 2e-3:
                    m = (a + b) / 2
                    seg.append((i, a, b, max([p for u, v, p in V if u <= m <= v] + [0.0]) + d))
        # am offenen Ende einer gekrümmten Wand kurze Endstrecke, damit das Nachbarmodell dieselbe Richtung hat
        out = []

        def rein(q):
            if not out or math.hypot(out[-1][0] - q[0], out[-1][1] - q[1]) > 2e-3:
                out.append(q)
        for k, (i, a, b, p) in enumerate(seg):
            w = self.w[i]
            P = w.teil(a, b, p)
            if w.glatt and k == 0:
                P = P[:1] + [w.xz(a + .03, p)] + P[1:]
            if w.glatt and k == len(seg) - 1:
                P = P[:-1] + [w.xz(b - .03, p)] + P[-1:]
            if k and seg[k - 1][0] != i:                       # Ecke zwischen zwei Wänden
                j, _, e, q = seg[k - 1]
                n0, n1 = np.array(self.w[j].at(np.array([e]))[1][0]), np.array(w.at(np.array([a]))[1][0])
                kr = abs(n0[0] * n1[1] - n0[1] * n1[0])
                if kr > .8 or (abs(p - q) < 1e-6 and kr > .03):
                    A, B = np.array(self.w[j].xz(e, q)), np.array(w.xz(a, p))
                    S = np.linalg.solve(np.array([n0, n1]), [n0 @ A, n1 @ B])
                    out.pop()
                    rein(tuple(S))
                    P = P[1:]
            for q in P:
                rein(tuple(q))
        return out


def _wellen(q, vz):
    """Punkte des geschwungenen Feldes; q = Seite (+1 Süden), vz = Vorzeichen von x"""
    P = [(vz * x, q * z) for x, z in WELLE]
    return P if (vz * q > 0) else P[::-1]


U = Umriss([
    ('TN', [(17.6, -4.92), (HX, -4.92)], False), ('OSN', [(HX, -4.92), (HX, -HZ)], False),
    ('N1', [(HX, -HZ), (8.04, -HZ)], False), ('NA', _wellen(-1, 1), True), ('NM', [(3.42, -12.02), (-3.42, -12.02)], False),
    ('NB', _wellen(-1, -1), True), ('N5', [(-8.04, -HZ), (-HX, -HZ)], False),
    ('WN', [(-HX, -HZ), (-16.84, -9.94)], False), ('CH', _bogen(-9.94, 9.94), True), ('WS', [(-16.84, 9.94), (-HX, HZ)], False),
    ('S1', [(-HX, HZ), (-8.04, HZ)], False), ('SB', _wellen(1, -1), True), ('SM', [(-3.42, 12.02), (3.42, 12.02)], False),
    ('SA', _wellen(1, 1), True), ('S5', [(8.04, HZ), (HX, HZ)], False),
    ('OSS', [(HX, HZ), (HX, 4.92)], False), ('TS', [(HX, 4.92), (17.6, 4.92)], False),
    ('VS', [(17.6, 4.92), (TX, 4.92)], False), ('OF', [(TX, 4.92), (TX, -4.92)], False), ('VN', [(TX, -4.92), (17.6, -4.92)], False)])


def vorlagen(schaft=0.0, streif=0.0, block=False):
    """Vorsprünge der Pilaster und Rücklagen in Hauskoordinaten; schaft und streif verbreitern den Vorsprung (Sockel, Basis)"""
    V, a, b = {}, schaft, streif
    e = a * .85                                             # seitliche Zugabe
    for n, q in (('N1', 1), ('S5', 1), ('N5', -1), ('S1', -1)):
        L = [(8.04, 9.18 + e, .28 + a), (9.18, 9.72 + e, .14 + b), (14.45 - e, 15.0, .14 + b), (15.0 - e, 16.15 + e, .28 + a), (16.15, HX, .14 + b)]
        V[n] = [(q * u, q * v, p) for u, v, p in L]
    for n in ('NM', 'SM'):
        V[n] = [(q * (2.30 - e), q * 3.42, .20 + a) for q in (1, -1)]
    for n, q in (('OSN', -1), ('OSS', 1)):
        V[n] = [(q * u, q * v, p) for u, v, p in ((4.92, 5.80 + e, .14 + b), (9.93 - e, 11.08 + e, .20 + a), (11.08, HZ, .08 + b))]
    for n in ('TN', 'TS'):
        V[n] = [(HX, 17.2 + e, .20 + a)]
    for n, q in (('WN', -1), ('WS', 1)):
        V[n] = [(q * 9.94, q * (11.02 + min(e, .1)), .20 + a), (q * 11.02, q * HZ, .08 + b)]
    V['CH'] = [(q * u, q * v, p) for q in (1, -1) for u, v, p in ((3.49 - e, 4.55 + (.6 if block else e), .28 + a), (4.55, 5.14, .14 + b), (5.14 - e, 6.26 + e, .28 + a),
                                                               (6.26, 6.49, .06 + b), (6.49 - e * .5, 7.07 + e, .14 + b))]
    for n in ('VS', 'VN'):
        V[n] = [(19.95 - e, 20.30, .14 + b), (20.30 - e, 21.50 + (e if not block else 0), .30 + a), (21.50, TX, (.30 if block else .10) + b)]
    V['OF'] = [(q * u, q * v, p) for q in (1, -1) for u, v, p in ((4.88, 4.92, (.22 if block else .10) + b), (3.63 - e, 4.88, .22 + a), (3.05, 3.63, (.22 if block else .08) + b), (1.95 - e, 3.05 + e, .22 + a))]
    return V


ROH, BLOCK, SOCKELV = vorlagen(), vorlagen(block=True), vorlagen(.16, .16)
KAP = {'N1': [(8.61, .28, 0), (9.45, .14, 1), (14.72, .14, 1), (15.575, .28, 0)], 'NM': [(2.87, .20, 0), (-2.87, .20, 0)],
       'OSN': [(-10.50, .20, 0), (-5.50, .14, 1)], 'TN': [(16.90, .20, 1)], 'WN': [(-10.48, .20, 0)],
       'CH': [(q * z, p, k) for q in (1, -1) for z, p, k in ((4.02, .28, 0), (5.70, .28, 0), (6.78, .14, 1))]}
KAP['N5'] = [(-x, p, k) for x, p, k in KAP['N1']]
KAP['S5'], KAP['S1'], KAP['SM'], KAP['TS'] = KAP['N1'], KAP['N5'], KAP['NM'], KAP['TN']
KAP['VS'] = KAP['VN'] = [(20.90, .30, 0), (20.12, .14, 1)]
KAP['OF'] = [(q * z, .22, 0) for q in (1, -1) for z in (4.255, 2.50)]
KAP['OSS'], KAP['WS'] = [(-x, p, k) for x, p, k in KAP['OSN']], [(-x, p, k) for x, p, k in KAP['WN']]


def teile(chor):
    """Anfang und Ende der Abschnitte: False = Schiff mit Schultern, True = Chor, 'turm' = Turmfront"""
    if chor == 'turm':
        return [(('VS', 0.0), ('VN', U.wand('VN').L))]
    a, b = ('CH', U.s('CH', -CUT)), ('CH', U.s('CH', CUT))
    return [(a, b)] if chor else [(('TN', 0.0), a), (b, ('TS', U.wand('TS').L))]


def dunkel(name):
    """Alter des Steins je Himmelsrichtung: Nordwestseite und Turmschulter im Norden sind fast schwarz"""
    if name in ('VS', 'OF', 'VN'):
        return .66 if name == 'VN' else .36
    return ALT + (.26 if name[0] == 'N' or name in ('OSN', 'TN', 'WN') else 0)


def abschnitte(chor):
    """(Wandname, s0, s1) jeder Wand eines Teilmodells"""
    for v, b in teile(chor):
        for i in range(U.i[v[0]], U.i[b[0]] + 1):
            yield U.n[i], (v[1] if U.n[i] == v[0] else 0.0), (b[1] if U.n[i] == b[0] else U.w[i].L)


def ohne(v, b, luecken):
    """Abschnitt von v bis b ohne die Lücken [(Wand, s0, s1)]"""
    L, akt = [], v
    for n, s0, s1 in sorted(luecken, key=lambda q: (U.i[q[0]], q[1])):
        if (U.i[n], s0) > (U.i[v[0]], v[1]) and (U.i[n], s1) < (U.i[b[0]], b[1]):
            L.append((akt, (n, s0)))
            akt = (n, s1)
    return L + [(akt, b)]


# ---------------------------------------------------------------- umlaufende Glieder
BASIS = [(.15, SOK - .02), (.15, 3.84), (.13, 3.88), (.145, 3.93), (.145, 3.99), (.12, 4.05), (.075, 4.08), (.06, 4.13), (.075, 4.17), (.06, 4.21), (0, BA)]
ARCHI = [(-.35, AR - .02), (.0, AR - .02), (.03, AR), (.03, 15.28), (.055, 15.30), (.055, 15.55)]
HAUBE = [(-.29, .055), (-.27, .07), (-.24, .075), (-.14, .13), (-.09, .165), (-.05, .20), (0, .20)]       # Traufprofil des Architravs: (Abstand von der Oberkante, d)
KRANZ = [(0, FR - .04), (.03, FR), (.05, FR + .05), (.11, FR + .12), (.12, FR + .16), (.12, FR + .33), (.17, FR + .36), (.24, FR + .43), (.28, FR + .46), (.62, FR + .49),
         (.64, FR + .47), (.64, FR + .64), (.69, FR + .67), (.74, FR + .73), (.84, FR + .80), (.89, FR + .86), (.89, TR - .05), (.86, TR)]


def pfad_v(P):
    """Profil (Abstand unter der Oberkante, d) als waagerechtes Glied (Ausladung, Höhe)"""
    return [(d, AO + o) for o, d in P] + [(.0, AO + .02)]


def laeufe(chor, vor):
    """zusammenhängende Pilastergruppen als (Wand, s0, Wand, s1), auch um Ecken herum"""
    L = []
    for v, b in teile(chor):
        vorher = None
        for i in range(U.i[v[0]], U.i[b[0]] + 1):
            n, w = U.n[i], U.w[i]
            s0, s1 = (v[1] if n == v[0] else 0.0), (b[1] if n == b[0] else w.L)
            V = [tuple(sorted((U.s(n, a), U.s(n, e)))) + (p,) for a, e, p in vor.get(n, ())]
            for a, e in gruppen(V):
                if e < s0 + .01 or a > s1 - .01:
                    continue
                if a < .02 and vorher and vorher == U.n[i - 1]:
                    L[-1][2:] = [n, e]
                else:
                    L.append([n, a, n, e])
                vorher = n if e > w.L - .02 else None
    return [tuple(q) for q in L]


def glieder(g, chor=False, luecken=(), augen=()):
    """Sockel, Pilaster, Architrav und Kranzgesims; augen = [(Wand, Mitte[, Halbmesser, Kämpfer])] der Fenster, um deren Bögen das Traufprofil des Architravs steigt"""
    turm = chor == 'turm'
    dy = .38 if turm else 0.0                                # der Turm steht auf einem höheren Sockel
    for v, b in teile(chor):
        for a_, b_ in ohne(v, b, luecken):
            g.sweep('Stone', U.zug(a_, b_, SOCKELV, .05), [(0, FUSS), (0, SOK + dy - .05), (-.04, SOK + dy), (-.30, SOK + dy + .01)], age=.90 if turm else .30 if chor else .62, ash=1, caps=True)
        mitte = lambda q: dunkel(q[0][0] if q[0][0] == q[1][0] or q[1][0][0] in 'NST' else q[1][0])
        A = [(tuple(q[:4]) + (1.52, 14.98))[:4] for q in augen]
        for q in ohne(v, b, [(n, c, c) for n, c, r, y in A if n != 'CH']):   # Stoß in den Fensterachsen, damit jede Seite ihre eigene Patina hat
            g.sweep('Stone', U.zug(*q, BLOCK), KRANZ + [(-.35, TR + .02)], age=mitte(q) + .20, ash=0)
        for q in ohne(v, b, [(n, c - r * .66, c + r * .66) for n, c, r, y in A]):
            g.sweep('Stone', U.zug(*q, BLOCK), ARCHI, age=mitte(q) - .06, ash=0)
        for q in ohne(v, b, [(n, c - r - .08, c + r + .08) for n, c, r, y in A]):
            g.sweep('Stone', U.zug(*q, BLOCK), [(d_, AO + o) for o, d_ in HAUBE] + [(0, AO + .02), (-.05, AO + .02)], age=mitte(q), ash=0)
        for (n, c, r, y), q in zip(A, augen):
            if U.i[v[0]] <= U.i[n] <= U.i[b[0]]:
                haube(g, U.wand(n), c, .10 if len(q) > 4 else dunkel(n), r, y, q[4] if len(q) > 4 else 'Stone')
    for n0, a, n1, b in laeufe(chor, ROH):
        Q = U.zug((n0, a), (n1, b), ROH)
        for n, e, k in ((n0, a, 0), (n1, b, -1)):               # die Seiten der Pilaster führen bis auf die Wand
            q = U.wand(n).xz(e, 0)
            Q = [q] + Q if k == 0 else Q + [q]
        al = dunkel(n0 if n0[0] != 'T' else n1)
        g.sweep('Stone', Q, heb(BASIS, dy), age=.92 if turm else al + (-.22 if chor or n0[0] == 'W' or n1[0] == 'W' else .12), ash=0)
        pr = [(0, BA + dy)]
        for y in FUGEN[1:] if turm else FUGEN:
            pr += [(0, y - .011), (-.012, y), (0, y + .011)] if not lmlib.GROB else []
        g.sweep(PUTZ, Q, pr + [(0, AR + .01)], smooth=False, age=.30, ash=0)
    for n, s0, s1 in abschnitte(chor):
        w = U.wand(n)
        for c, p, kl in KAP.get(n, ()):
            s = U.s(n, c)
            if s0 < s < s1:
                x, z = w.xz(s, p - (.14 if kl else .28))
                g.fig('ak_kap_s' if kl else 'ak_kap', x, KU, z, w.yaw(s), 1.0)


def haube(g, w, c, al, R=1.52, yk=14.98, mat='Stone'):
    """Traufprofil über dem Fensterbogen und flaches Band darunter"""
    t0 = math.asin((AO - yk) / R)
    bo = [(c - R * math.cos(t), yk + R * math.sin(t)) for t in np.linspace(t0, math.pi - t0, 5 if lmlib.FLACH else 9 if lmlib.GROB else 19)]
    P = [(c - R - .08, AO)] + bo + [(c + R + .08, AO)]
    g.sweep(mat, P, [(0, 0)] + HAUBE[::-1] + [(-.29, 0)], w=w, plane='v', age=al, ash=0)
    if not lmlib.FLACH:
        B2 = [(c - (R - .25) * math.cos(t), yk + (R - .25) * math.sin(t)) for t in np.linspace(.0, math.pi, 7 if lmlib.GROB else 17)]
        g.sweep(mat, B2, [(0, .055), (-.12, .055)], w=w, plane='v', age=max(0, al - .10), ash=0)


def eckmass(n, ende, p):
    """um wie viel ein Vorsprung p an der Hausecke über das Wandende hinausreicht (Gehrung mit der Nachbarwand)"""
    i = U.i[n]
    j = i + 1 if ende else i - 1
    if not 0 <= j < len(U.w):
        return 0.0
    w, v = U.w[i], U.w[j]
    V = [tuple(sorted((U.s(U.n[j], a), U.s(U.n[j], b)))) + (q,) for a, b, q in BLOCK.get(U.n[j], ())]
    e = 0.0 if ende else v.L
    q = max([q for a, b, q in V if a - 1e-4 <= e <= b + 1e-4] + [0.0])
    m, k = w.at(np.array([w.L if ende else 0.0]))[1][0], v.at(np.array([e]))[1][0]
    if abs(m[0] * k[1] - m[1] * k[0]) < .8:
        return 0.0
    A, B = np.array(w.xz(w.L if ende else 0.0, p)), np.array(v.xz(e, q))
    S_ = np.linalg.solve(np.array([m, k]), [m @ A, k @ B])
    t = np.array([m[1], -m[0]])
    return float((S_ - A) @ t) * (1 if ende else -1)


def gruppen(V):
    """zusammenhängende Vorsprünge zu Bereichen vereinen"""
    out = []
    for a, b, p in sorted(V):
        if out and a <= out[-1][1] + .01:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(q) for q in out]


class Auge:
    """Archivolte, die in die Quader des Frieses schneidet"""
    ganz, op, bank = None, None, False

    def __init__(self, c, r=1.50, yk=14.98):
        self.c, self.r, self.yk = c, r, yk

    def h(self, y):
        return math.sqrt(max(0, self.r ** 2 - (y - self.yk) ** 2)) if y < self.yk + self.r - .02 else 0.0


def fries(g, n, s0, s1, augen=(), alt=None, seed=0, hell=.16):
    """Quaderfries eines Wandabschnitts, um die Fensterbögen herumgeführt und über den Pilastern verkröpft"""
    w, al = U.wand(n), dunkel(n) if alt is None else alt
    V = [tuple(sorted((U.s(n, a), U.s(n, b)))) + (p,) for a, b, p in BLOCK.get(n, ())]
    T = sorted({round(t, 4) for t in [s0, s1] + [x for v in V for x in v[:2]] if s0 - 1e-6 <= t <= s1 + 1e-6})
    st = []
    for a, b in zip(T[:-1], T[1:]):
        if b - a > .004:
            p = max([p for u, v, p in V if u <= (a + b) / 2 <= v] + [0.0])
            if st and abs(st[-1][2] - p) < 1e-6:
                st[-1][1] = b
            else:
                st.append([a, b, p])
    zone = (AO, FR, 3)
    for k, (a, b, p) in enumerate(st):
        ea = eckmass(n, False, p) if a < .01 else 0.0
        eb = eckmass(n, True, p) if b > w.L - .01 else 0.0
        a_, b_ = a - ea, b + eb
        W, d = w, p
        if not w.glatt and p > 0:
            W, d, a_, b_ = Wand([w.xz(a_, p), w.xz(b_, p)]), 0.0, 0.0, b_ - a_
        A = [Auge(*c) for c in [q if isinstance(q, tuple) else (q,) for q in augen] if a < c[0] < b]
        x = np.random.default_rng(seed + k * 7)
        if d > 0 or b_ - a_ < .5:
            for i in range(3):                                # Blöcke auf gekrümmter Wand und schmale Streifen
                h = (FR - AO) / 3
                e = [a_, (a_ + b_) / 2 + float(x.uniform(-.15, .15)), b_] if b_ - a_ > .9 else [a_, b_]
                for u, v in zip(e[:-1], e[1:]):
                    g.rect(W, u, v, AO + i * h, AO + (i + 1) * h, d, age=float(x.uniform(.05, .3)) if x.random() < hell else al + float(x.uniform(-.12, .1)), ash=0)
        else:
            quaderwand(g, W, a_, b_, A, alt=al, seed=seed + k * 7, rand=(a_, b_), zone=zone, laenge=.95, zier=False, streu=.10, hell=hell, tief=.02, fase=.010, fug=.004)
            for q in A if not lmlib.GROB else ():             # Zwickel zwischen Haube und unterster Schicht über dem Scheitel
                h = (FR - AO) / 3
                y = AO + h * int((q.yk + q.r - AO) / h)
                r = q.h(y + .001)
                if r < .05:
                    continue
                X = np.linspace(-r, r, 11)
                g.between(W, q.c + X, q.yk + np.sqrt(np.maximum(0, q.r ** 2 - X ** 2)), y + h * (1 - np.abs(X) / r) + .004, -.004, age=al - .05, ash=0)
        for e, nb in ((a, st[k - 1][2] if k else 0.0), (b, st[k + 1][2] if k < len(st) - 1 else 0.0)):
            if p > nb + .01 and not (e < .01 and abs(ea) > 1e-6) and not (e > w.L - .01 and abs(eb) > 1e-6):
                q = [w.xz(e, nb), w.xz(e, p)]
                g.rect(Wand(q if e == a else q[::-1]), 0, p - nb, AO, FR, 0, age=al, ash=0)


# ---------------------------------------------------------------- Putzflächen und Fenster
def putz(g, n, s0, s1, y0, y1, fugen=True, d=0.0, w=None):
    """Putzfläche mit Fugenraster, Lagerfugen in Höhe der Pilasterfugen"""
    if s1 - s0 > 1e-3 and y1 - y0 > 1e-3:
        g.rect(U.wand(n) if w is None else w, s0, s1, y0, y1, d, PUTZ, age=.34, ash=1 if fugen else 0, uvo=(0, -BA))


def kreisring(g, w, c, y, r0, r1, a0, a1, d, mat=PUTZ, age=.34, n=16, **k):
    t = np.linspace(a0, a1, n + 1)
    R, T = np.meshgrid([r0, r1], t, indexing='ij')
    S_, Y = c - R * np.cos(T), y + R * np.sin(T)
    N = np.zeros(S_.shape + (3,))
    N[..., 2] = 1
    V, N = w.map(S_, Y, np.full(S_.shape, d), N)
    g.grid(mat, V, N, np.stack([S_, Y], -1), age=age, ash=0, **k)


def bogenfeld(g, w, c, y, r, d, n=9, r0=1.0):
    """in den Putz geritzter Keilsteinfächer über einem Rundbogen"""
    kreisring(g, w, c, y, r0, r, 0, math.pi, d, n=8 if lmlib.GROB else 18)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    t = np.linspace(0, math.pi, n + 1)
    for a in t[1:-1]:
        x = np.array([math.cos(a), math.sin(a)])
        q = np.array([-x[1], x[0]]) * .006
        P = [np.array([c, y]) + np.array([-1, 1]) * (x * e) + np.array([-1, 1]) * q * f for e, f in ((r0, 1), (r, 1), (r, -1), (r0, -1))]
        g.poly(PUTZ, [tuple(w.map(np.array(p[0]), np.array(p[1]), np.array(d + .003))) for p in P], n=(*[float(v) for v in _nrm(w, c)],), age=.98, ash=0)
    kreisring(g, w, c, y, r - .006, r + .006, 0, math.pi, d + .003, age=.98, n=18)
    g.grp = vor


def _nrm(w, s):
    n = w.at(np.array([s]))[1][0]
    return float(n[0]), 0.0, float(n[1])


def feldwand(g, n, s0, s1, eg=(), og=(), fugen=True, y0=SOK - .02, y1=AR + .02, w=None, ry=(4.62, 7.31), oy=(10.62, 14.98), bo=True, extra=()):
    """Putzfeld zwischen zwei Pilastern mit Öffnungen in zwei Geschossen; eg und og = Fenstermitten, extra = [(Mitte, Breite, y0, y1)] freie Rechtecke"""
    W = U.wand(n) if w is None else w
    L = [(c - 1.0, c + 1.0, ry[0], ry[1]) for c in eg] + [(c - 1.0, c + 1.0, oy[0], y1) for c in og] + [(c - b / 2, c + b / 2, a, e) for c, b, a, e in extra]
    if bo:
        L += [(c - 1.86, c + 1.86, ry[1], ry[1] + 1.86) for c in eg]
    Y = sorted({y0, y1} | {y for q in L for y in q[2:] if y0 < y < y1})
    for a, b in zip(Y[:-1], Y[1:]):
        x = s0
        for q in sorted(q for q in L if q[2] < (a + b) / 2 < q[3]):
            putz(g, n, x, q[0], a, b, fugen, w=W)
            x = q[1]
        putz(g, n, x, s1, a, b, fugen, w=W)
    for c in eg if bo else ():                                # Zwickel um den geritzten Fächer
        o = Op(c, 3.72, ry[1], ry[1], 'arch', n=18)
        x = o.ss()
        g.between(W, x, o.hi(x), np.full_like(x, ry[1] + 1.86), 0, PUTZ, age=.34, ash=1 if fugen else 0, uvo=(0, -BA))
        bogenfeld(g, W, c, ry[1], 1.86, 0.0)


def holzteilung(g, w, o, zz, cols=3, rows=5, bar=.075, mat=HOLZ, stern=2, r0=None, blei_=True, yk=None):
    """Holzfenster mit Rundbogen: Pfosten, Riegel, kleiner Bogen über der Mittelbahn und strahlige Sprossen, dazu Bleisprossen"""
    yk = o.y1 if yk is None else yk
    K = dict(age=0, ash=0)
    R_ = o.w / 2
    for i in range(1, cols):
        x = o.a + o.w * i / cols
        g.box(w, x - bar / 2, x + bar / 2, o.y0, yk, zz, zz + .07, mat, faces='flr', **K)
    for j in range(1, rows + 1):
        y = o.y0 + (yk - o.y0) * j / rows
        g.box(w, o.a, o.b, y - bar / 2, y + bar / 2, zz, zz + .07, mat, faces='ftb', **K)
    if o.kind == 'arch':
        r0 = r0 or o.w / cols / 2
        q = lambda r, n: [(o.c - r * math.cos(t), yk + r * math.sin(t)) for t in np.linspace(0, math.pi, n)]
        g.sweep(mat, q(r0 + bar / 2, 9), [(0, 0), (0, .07), (-bar, .07), (-bar, 0)], w=w, plane='v', base=zz, **K)
        for i in range(1, stern + 1):
            a = math.pi * i / (stern + 1) if stern != 2 else (math.radians(56), math.radians(124))[i - 1]
            c_, s_ = math.cos(a), math.sin(a)
            g.sweep(mat, [(o.c - c_ * r0, yk + s_ * r0), (o.c - c_ * R_, yk + s_ * R_)], [(bar / 2, 0), (bar / 2, .07), (-bar / 2, .07), (-bar / 2, 0)], w=w, plane='v', base=zz, **K)
    if lmlib.GROB or not blei_:
        return
    vor, g.grp = g.grp, 'nah'
    t = .007
    for i in range(cols):
        x = o.a + o.w * (i + .5) / cols
        g.box(w, x - t, x + t, o.y0, yk + (0 if i == cols // 2 and o.kind == 'arch' else 0), zz, zz + .014, 'Eisen', faces='f', **K)
    for j in range(rows):
        y = o.y0 + (yk - o.y0) * (j + .5) / rows
        g.box(w, o.a, o.b, y - t, y + t, zz, zz + .014, 'Eisen', faces='f', **K)
    if o.kind == 'arch':
        g.sweep('Eisen', [(o.c - .62 * R_ * math.cos(a), yk + .62 * R_ * math.sin(a)) for a in np.linspace(0, math.pi, 13)], [(t, 0), (t, .014), (-t, .014), (-t, 0)], w=w, plane='v', base=zz, **K)
        for a in (28, 90, 152):
            c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            g.sweep('Eisen', [(o.c - c_ * r0, yk + s_ * r0), (o.c - c_ * R_, yk + s_ * R_)], [(t, 0), (t, .014), (-t, .014), (-t, 0)], w=w, plane='v', base=zz, **K)
    g.grp = vor


GEW = [(.295, 0), (.295, .10), (.25, .125), (.21, .125), (.17, .08), (.08, .075), (.05, .11), (0, .11)]
GEW2 = [(.24, 0), (.24, .09), (.20, .11), (.16, .11), (.13, .07), (.06, .065), (.04, .09), (0, .09)]


def oberfenster(g, w, s, alt, br=1.74, y0=10.85, y1=14.98, bank=False, raum=SAAL, ohren=True, rows=5, gew=GEW, unten=.40):
    """hohes Kirchenfenster: Rundbogen mit profiliertem Gewände, das unten und am Kämpfer zu Ohren vorspringt"""
    o = Op(s, br, y0, y1, 'arch', n=16)
    r0, g.raum = g.raum, raum
    g.fenster(w, o, .42, frame=gew, glas='GlasHaus', holz=None, age=alt, ash=0)
    g.raum = r0
    K = dict(age=alt, ash=0)
    if not lmlib.FLACH:
        zz = -.40
        g.sweep(HOLZ, o.contour(w.ds), [(0, .06), (-.075, .06), (-.075, 0)], w=w, plane='v', base=zz, **N0)
        g.box(w, o.a, o.b, y0, y0 + .08, zz, zz + .06, HOLZ, faces='ft', **N0)
        holzteilung(g, w, o, zz, 3, rows)
    b = br / 2 + gew[0][0]
    if ohren:
        for q in (-1, 1):
            u, v = sorted((s + q * (b - .12), s + q * (b + .085)))
            g.box(w, u, v, y0 - unten, y0 + .84, 0, .10, faces='flrt', **K)
            g.box(w, u, v, y1 - .34, AR - .01, 0, .10, faces='flrb', **K)
    if bank:
        fensterbank(g, w, s, y0, alt)
    else:
        g.box(w, s - b - (.085 if ohren else 0), s + b + (.085 if ohren else 0), y0 - unten, y0 + .01, 0, .13, faces='flrtb', c=.02, **K)


def fensterbank(g, w, s, y, alt, br=3.03, konsole_=True):
    """Sohlbank auf zwei gerollten Konsolen, dazwischen ein Fruchtgehänge auf Steinplatte"""
    K = dict(age=alt - .10, ash=0)
    g.sweep('Stone', [(s - br / 2 + .32, 0), (s - br / 2 + .32, .05), (s + br / 2 - .32, .05), (s + br / 2 - .32, 0)],
            [(0, y - .34), (.02, y - .33), (.04, y - .28), (.16, y - .22), (.19, y - .20), (.19, y - .14), (.23, y - .12), (.27, y - .05), (.29, y - .03), (.29, y + .02), (-.05, y + .04)], w=w, caps=True, **K)
    g.box(w, s - 1.02, s + 1.02, y - 1.13, y - .30, 0, .035, faces='flrb', age=alt - .2, ash=0)
    if lmlib.FLACH:
        return
    for q in (-1, 1):
        x, z = w.xz(s + q * 1.18, .0)
        g.fig('ak_konsole', x, y - 1.16, z, w.yaw(s), 1.0)
    x, z = w.xz(s, .03)
    g.fig('ak_gehaenge', x, y - .82, z, w.yaw(s), 1.0)


def unterfenster(g, w, s, alt, br=1.74, y0=4.86, y1=7.31):
    """Rundbogenfenster im Erdgeschoss mit Steinplatte unter der Sohlbank"""
    o = Op(s, br, y0, y1, 'arch', n=16)
    r0, g.raum = g.raum, SAAL
    g.fenster(w, o, .42, frame=GEW2, glas='GlasHaus', holz=None, age=alt, ash=0)
    g.raum = r0
    K = dict(age=alt, ash=0)
    b = br / 2 + .24
    if not lmlib.FLACH:
        g.sweep(HOLZ, o.contour(w.ds), [(0, .06), (-.075, .06), (-.075, 0)], w=w, plane='v', base=-.40, **N0)
        g.box(w, o.a, o.b, y0, y0 + .08, -.40, -.34, HOLZ, faces='ft', **N0)
        holzteilung(g, w, o, -.40, 3, 3)
        # Ohren am Bogenscheitel
        g.sweep('Stone', [(s - .40, y1 + b - .16), (s - .40, y1 + b + .10), (s + .40, y1 + b + .10), (s + .40, y1 + b - .16)][::1], [(0, 0), (0, .09), (-.10, .10), (-.12, .0)], w=w, plane='v', **K)
    g.box(w, s - b - .03, s + b + .03, y0 - .36, y0 + .01, 0, .10, faces='flrtb', c=.015, age=alt - .16, ash=0)


def buchstabe(g, w, s, y, text, d=.0):
    """kupferne Türbuchstaben neben den Portalen"""
    if lmlib.GROB:
        return
    schrift(g, w, s, y, .36, text, d + .012, mat='KupferBuchstabe', dick=.13)


def fallrohr(g, w, s, y0=3.4, d=.14, oben=None):
    """Regenrohr von der Rinne über das Gesims an die Wand und hinab zum Sockel"""
    p = lambda pts: [(w.xz(s, e)[0], y, w.xz(s, e)[1]) for y, e in pts]
    o = oben or 1.0
    g.tube(RINNE, p([(TR + .02, o), (TR - .12, o), (TR - .45, o - .12), (FR + .05, .34), (AO + .1, .30), (AR - .2, .27), (KU + .4, d + .02), (KU - .2, d), (10, d), (7, d), (y0, d)]), .062, 7, age=.5, ash=0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for y in (13.2, 10.9, 8.6, 6.3, 4.4):
        x, z = w.xz(s, d)
        g.lathe(RINNE, (x, z), [(.064, y), (.080, y + .01), (.080, y + .05), (.064, y + .06)], 7, age=.7, ash=0)
    g.grp = vor


def ziergitter(g, w, s, d, y, B=.955):
    """zweiflügeliges Schmiedegitter mit Voluten und geschwungener Oberkante"""
    vor, g.grp = g.grp, 'nah'
    M = 'GitterBlau'
    p = lambda P, dd=0.0: [(w.xz(s + a, d + dd)[0], y + b, w.xz(s + a, d + dd)[1]) for a, b in P]
    ob = lambda a: 1.62 + .36 * max(0.0, 1 - ((abs(a) - .28) / .30) ** 2) ** .5 if abs(abs(a) - .28) < .30 else 1.62 - .10 * math.sin((abs(a) - .58) / .37 * math.pi)
    for q in (-1, 1):
        g.tube(M, p([(q * (B - .01), 0), (q * (B - .01), 1.80)]), .022, 6, **N0)
        g.tube(M, p([(q * .03, 0), (q * .03, 2.0)]), .018, 6, **N0)
        g.tube(M, p([(q * .52, 0), (q * .52, 1.90)]), .016, 6, **N0)
        for a in (.15, .28, .40, .64, .76, .87):
            g.tube(M, p([(q * a, .06), (q * a, 1.40 if a < .5 else ob(a))]), .009, 4, **N0)
        g.tube(M, p([(q * a, ob(q * a)) for a in np.linspace(.02, B, 17)]), .013, 5, **N0)
        for h in (.06, .66, 1.36):
            g.tube(M, p([(q * .02, h), (q * B, h + (.05 if h > .5 else 0))]), .013, 5, **N0)
        for cx, cy, r, a0, dr in ((.16, 1.66, .095, -1.2, 7.2), (.38, 1.70, .085, 3.6, -7.0), (.27, 1.50, .06, 0, 6.6), (.66, 1.50, .06, 2.6, -6.4), (.80, 1.52, .05, .4, 6.2)):
            t = np.linspace(0, 1, 15)
            g.tube(M, p([(q * (cx + r * (1 - .78 * u) * math.cos(a0 + dr * u)), cy + r * (1 - .78 * u) * math.sin(a0 + dr * u)) for u in t]), .008, 4, **N0)
        g.scheibe(w, s + q * .10, y + .92, [(.075, d - .012), (.075, d + .018), (.03, d + .035), (0, d + .03)], 12, M, **N0)
    g.grp = vor


# ---------------------------------------------------------------- Dachform
UEB, KNZ, KNO, KNW = .97, 10.35, 15.35, -15.45              # Traufüberstand; Dachknick: |z| der Langseiten, x im Nordosten und an der Chorecke
KNY, FIRST = 22.62, 30.78
FI = (-7.87, 7.50)                                          # Enden des Firstes
_PR = [(0, 18.08), (.20, 18.28), (.42, 18.60), (.85, 19.40), (1.20, 20.30), (1.50, 21.30), (1.72, 22.28), (1.79, KNY)]
_TR = [(0, 12.99), (2.5, 12.99), (3.1, 12.90), (3.7, 12.66), (4.3, 12.36), (4.9, 12.13), (5.5, 11.98), (6.2, 11.91), (6.9, 11.94), (7.6, 12.04), (8.3, 12.12), (9.0, 12.14), (18, 12.14)]
GIB = (7.35, 17.95, 21.12)                                  # Segmentgiebel des Chores: halbe Breite, Fuß und Scheitel der Oberkante


def traufe(x):
    """|z| der Traufe über einer Langseite; sie folgt dem Schwung der Wand"""
    return float(np.interp(abs(x), *zip(*_TR)))


def dach_h(y):
    """Anteil des Weges von der Traufe zum Dachknick in Höhe y"""
    return float(np.interp(y, [p[1] for p in _PR], [p[0] / 1.79 for p in _PR]))


def dach_z(x, y):
    t = traufe(x)
    return t + (KNZ - t) * dach_h(y)


def giebel_oben(z):
    b, y0, y1 = GIB
    r = (b * b + (y1 - y0) ** 2) / (2 * (y1 - y0))
    return y1 - r + math.sqrt(max(0, r * r - z * z))


def west_traufe():
    """Traufe über dem Chor von der Nord- zur Südecke"""
    P = U.zug(('N5', U.wand('N5').L - .3), ('S1', .3), {}, UEB)
    return [p for p in P[1:-1]]


def west_knick(z):
    """x des Dachknicks über dem Chor"""
    return float(np.interp(abs(z), [0, 3, 6, 7.5, 8.75, KNZ], [-18.75, -18.55, -17.72, -17.15, -16.55, KNW]))
