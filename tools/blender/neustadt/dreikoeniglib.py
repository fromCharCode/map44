"""Dreikönigskirche: gemeinsame Maße, umlaufende Glieder, Quaderwerk, Fenster und Gauben der drei Teilmodelle.

Rahmen: Ursprung in der Mitte des Kirchenschiffs, x = u (nach Ostsüdosten zur Hauptstraße), z = v (nach Süden), y = Höhe im Spiel.
Maße aus LoD2 (DESNATPU1000G9q7) und zwei gelösten Kameras; Höhen am Schiff rund ±0,25 m, am Turm ±0,3 bis 0,5 m genau.
"""
import palaislib
from palaislib import *

OX, OZ, YAW = 934.515, -1148.92, -35.99
L, B = 32.85, 15.33                                         # halbe Länge und Breite des Schiffs
RIS, RB = 33.74, 6.30                                       # Mittelrisalite der Stirnseiten: Flucht und halbe Breite
FUSS, SO = .30, 1.86                                        # Unterkante im Boden, Oberkante Sockel
SCH, NS = .511, 8                                           # Schichthöhe und Zahl der Schichten im Erdgeschoss
QO = SO + NS * SCH                                          # Oberkante der Quader (5,95)
GU, GO, BR = 6.75, 7.20, 8.00                               # Gurt: Unterkante, Oberkante; Oberkante der Brüstung
PS, KA, KO, AO, FR, TR = 8.44, 16.30, 16.92, 17.22, 18.10, 18.95     # Schaftfuß, Kapitell, Architrav, Fries, Traufe
DO, KN = 19.42, 33.30                                       # Oberkante der Kastenrinne, Dachknick
HOLZ, BLECH = 'SprosseHell', 'RoofMetal'
AX_L = [q * a for a in (28.65, 22.8, 15.43, 7.7) for q in (-1, 1)]    # Fensterachsen der Langseiten ohne die Mitte
RL, PI2 = .08, .22                                          # Tiefe der Rücklage und des Pilasters
E1 = 13.10                                                  # Schnitt zwischen Schiff und Stirnseiten: Beginn des Eckpfeilers
SAAL, FOYER, KELLER = 1, 1, 2


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 60.0, "zelle": 34.0, "boden": -.2, "notes": notiz}, **k)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    """Kamera der Kontrollbilder: Standort und Ziel in Hauskoordinaten, zurück in Weltkoordinaten"""
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


# ---------------------------------------------------------------- Grundrisslinie
class Ring:
    """Geschlossene Grundrisslinie aus rechtwinklig stoßenden Wänden. Orte werden als Lauflänge t angegeben, Glieder laufen damit
    verkröpft um die Ecken, ohne dass jede Ecke einzeln gerechnet werden muss."""

    def __init__(self, P):
        n = len(P)
        self.w = [Wand([P[i], P[(i + 1) % n]]) for i in range(n)]
        self.t = np.concatenate([[0], np.cumsum([w.L for w in self.w])])
        self.L = float(self.t[-1])

    def at(self, i, s):
        return float(self.t[i] + s)

    def zug(self, t0, t1, vor=(), d=0.0):
        """Punkte von t0 bis t1 im Abstand d; vor = [(ta, tb, Vorsprung)], es gilt der größte Vorsprung"""
        n, V = len(self.w), []
        for a, b, p in vor:
            V += [(a + k * self.L, b + k * self.L, p) for k in (-1, 0, 1)]
        T = [t0, t1] + [self.t[i] + k * self.L for i in range(n) for k in (-1, 0, 1)] + [x for v in V for x in v[:2]]
        T = sorted({round(float(x), 5) for x in T if t0 - 1e-6 <= x <= t1 + 1e-6})
        seg = []
        for a, b in zip(T[:-1], T[1:]):
            if b - a < 1e-4:
                continue
            m = (a + b) / 2
            k = math.floor(m / self.L)
            i = int(np.searchsorted(self.t, m - k * self.L, side='right') - 1)
            p = max([q for u, v, q in V if u <= m <= v] + [0.0]) + d
            seg.append((i, a - k * self.L - self.t[i], b - k * self.L - self.t[i], p))
        out = [self.w[seg[0][0]].xz(seg[0][1], seg[0][3])]
        for (i, _, e, p), (j, s, _, q) in zip(seg[:-1], seg[1:]):
            if i == j:
                out += [self.w[i].xz(e, p), self.w[j].xz(s, q)]
            else:
                c, m = np.array(self.w[i].xz(e, p)), np.array(self.w[j].xz(0, q)) - np.array(self.w[j].xz(0, 0))
                out.append((float(c[0] + m[0]), float(c[1] + m[1])))
        out.append(self.w[seg[-1][0]].xz(seg[-1][2], seg[-1][3]))
        return out


R = Ring([(-L, B), (L, B), (L, RB), (RIS, RB), (RIS, -RB), (L, -RB), (L, -B), (-L, -B), (-L, -RB), (-RIS, -RB), (-RIS, RB), (-L, RB)])
SUED, OA, OB, OC, OD, OE, NORD, WA, WB, WC, WD, WE = range(12)


def s_(i, x):
    """Hauskoordinate (u auf den Langseiten, v auf den Stirnseiten) in Wandkoordinate der Wand i"""
    w = R.w[i]
    k = 0 if i in (SUED, NORD, OB, OD, WB, WD) else 1
    return abs(x - w.p[0][k])


def t_(i, x):
    return R.at(i, s_(i, x))


def vorlagen(rl=RL, pi=PI2, block=False):
    """Rücklagen und Pilaster rundum als Vorsprünge; block = Gebälk, das Pilasterpaare zusammenfasst"""
    V = []
    e = .10 if block else 0.0
    for i, j in ((SUED, OA), (OE, NORD), (NORD, WA), (WE, SUED)):          # Eckpfeiler
        a, b = R.t[i + 1] - 2.23, R.t[i + 1] + 2.23
        V += [(a, b, rl), (a + .62 - e, a + 1.60 + e, pi), (b - 1.60 - e, b - .62 + e, pi)]
    for i in (SUED, NORD):
        for u in (-19.1, 19.1):
            t = t_(i, u)
            V += [(t - .74, t + .74, rl), (t - .49 - e, t + .49 + e, pi)]
    for i, j, k in ((OB, OC, OD), (WB, WC, WD)):                            # Risalite: Seiten und äußere Felder
        V += [(R.t[i], t_(j, 2.74 if j == OC else -2.74), rl), (t_(j, -2.74 if j == OC else 2.74), R.t[k + 1], rl)]
        for q in (-1, 1):
            a, b = sorted((t_(j, q * 3.24), t_(j, q * 5.64)))
            V += [(a - .10, b + .10, pi)] if block else [(a, a + .97, pi), (b - .97, b, pi)]
    return V


ROH, BLOCK = vorlagen(), vorlagen(block=True)


def teile(vorn):
    """Lauflängen je Teilmodell: vorn = False Langseiten mit Eckpfeilern, True die beiden Stirnseiten"""
    a, b, c, d = t_(OA, E1), t_(OE, -E1), t_(WA, -E1), t_(WE, E1)
    return [(a, b), (c, d)] if vorn else [(b, c), (d, a + R.L)]


def ohne(t0, t1, luecken):
    """Abschnitt [t0, t1] ohne die Lücken (Türen, Portale)"""
    out, x = [], t0
    for a, b in sorted((a + k * R.L, b + k * R.L) for a, b in luecken for k in (0, 1)):
        if b <= t0 or a >= t1:
            continue
        if a > x:
            out.append((x, a))
        x = max(x, b)
    if x < t1:
        out.append((x, t1))
    return out


def zwischen(t0, t1, vor=None):
    """Abschnitte zwischen den Rücklagen: dort liegt der weiße Putz frei"""
    return ohne(t0, t1, [(a, b) for a, b, p in (vor or ROH)])


# ---------------------------------------------------------------- umlaufende Glieder
def glieder(g, vorn, alt=.22, luecken=(), gurtluecken=(), gurtvor=()):
    """Sockel, Gurt, Brüstung, Rücklagen, Pilaster und Gebälk für einen Teil des Baus"""
    for t0, t1 in teile(vorn):
        for a, b in ohne(t0, t1, luecken):
            g.sweep('Stone', R.zug(a, b), [(.17, FUSS), (.17, 1.50), (.15, 1.55), (.10, 1.57), (.10, 1.72), (.07, 1.80), (.02, SO), (-.06, SO)], age=alt + .14, ash=0, caps=True)
        for a, b in ohne(t0, t1, gurtluecken):
            P = R.zug(a, b, gurtvor)
            g.sweep('Stone', P, [(-.04, QO), (.05, QO + .02), (.05, QO + .07), (.0, QO + .11), (0, GU - .14), (.03, GU - .12), (.10, GU - .03), (.13, GU), (.36, GU + .02),
                                 (.38, GU + .05), (.38, GU + .30), (.10, GO), (-.05, GO + .01)], age=alt + .10, ash=0, caps=True)
        # Brüstung unter den Fenstern
        for a, b in ohne(t0, t1, [(x, y) for x, y, p in ROH] + list(gurtluecken)):
            if b - a > .3:
                g.sweep('Stone', R.zug(a, b), [(.05, GO - .04), (.05, BR - .03), (.02, BR), (-.02, BR)], age=alt + .05, ash=0)
        # Rücklagen und Pilaster in einem Zug: Postament, Basis, Schaft, Kapitell
        for a, b, p in [v for v in ROH if v[2] == RL]:
            for k in (0, 1):
                a_, b_ = a + k * R.L, b + k * R.L
                if a_ < t0 - .01 or b_ > t1 + .01:
                    continue
                # an den einspringenden Ecken der Risalite stößt die Rücklage stumpf an die Wand
                ea, eb = (0 if min(abs(x - R.t[i]) for i in (OB, OE, WB, WE)) < 1e-6 else .001 for x in (a, b))
                P = R.zug(a_ - ea, b_ + eb, ROH)
                K = dict(age=alt, ash=0)
                g.sweep('Stone', P, [(.07, GO - .16), (.07, 8.00), (.10, 8.04), (.10, 8.13), (.03, 8.17), (.07, 8.18), (.085, 8.24), (.07, 8.30), (.03, 8.32), (.035, 8.38), (.0, PS)], **K)
                g.sweep('Stone', P, [(0, PS), (0, KA)], smooth=False, **K)
                g.sweep('Stone', P, [(0, KA), (.03, KA + .02), (.03, KA + .07), (.0, KA + .09), (0, KA + .24), (.03, KA + .27), (.05, KA + .31), (.10, KA + .38), (.13, KA + .40), (.13, KA + .54), (.165, KA + .58),
                                     (.165, KA + .61), (0, KO)], age=alt + .05, ash=0)
                g.sweep('Stone', R.zug(a_ - ea, b_ + eb, BLOCK), [(0, AO), (0, FR)], smooth=False, **K)
        # Architrav: zwei Platten auf der Wandfläche, über den Pilastern nur die obere
        for a, b in zwischen(t0, t1):
            g.sweep('Stone', R.zug(a, b), [(0, 16.60), (.03, 16.62), (.03, 16.84), (.055, 16.86), (.055, KO)], age=alt + .04, ash=0)
        P = R.zug(t0, t1, BLOCK)
        g.sweep('Stone', P, [(.055, KO), (.055, 17.06), (.09, 17.10), (.105, 17.18), (0, AO)], age=alt + .08, ash=0)
        g.sweep('Stone', P, [(0, FR), (.04, FR + .02), (.07, FR + .08), (.15, FR + .15), (.18, FR + .22), (.20, FR + .32), (.50, FR + .38), (.52, FR + .42), (.52, FR + .62),
                             (.56, FR + .66), (.60, FR + .72), (.66, FR + .80), (.67, TR), (-.10, TR + .02)], age=alt + .16, ash=0)
    if vorn:
        return
    for i, s in tri_orte(vorn):
        triglyph(g, R.w[i], s, PI2, alt)


def rinne(g, t0, t1):
    """Kastenrinne aus Blech über dem Kranzgesims"""
    P = R.zug(t0, t1, BLOCK)
    g.sweep(BLECH, P, [(.67, TR), (.70, TR + .01), (.71, TR + .10), (.77, TR + .30), (.82, TR + .38), (.82, DO - .03), (.79, DO), (.45, DO + .01)], age=.86, ash=0)


def tri_orte(vorn):
    if vorn:
        return [(i, s_(i, q * v)) for i in (OC, WC) for q in (-1, 1) for v in (3.72, 5.15)]
    L_ = [(i, s_(i, u)) for i in (SUED, NORD) for u in (-19.1, 19.1, -L + 1.12, L - 1.12)]
    return L_ + [(i, s_(i, q * (B - 1.12))) for i, q in ((OA, 1), (OE, -1), (WA, -1), (WE, 1))]


def triglyph(g, w, s, d, alt, b=.50):
    """Dreischlitz mit Tropfenleiste über einem Pilaster"""
    K = dict(age=alt + .02, ash=0)
    for q in (-1, 0, 1):
        g.box(w, s + q * b / 3 - b * .125, s + q * b / 3 + b * .125, AO + .02, FR - .12, d, d + .045, faces='flr', c=.015, **K)
    g.box(w, s - b / 2 - .02, s + b / 2 + .02, FR - .12, FR + .02, d, d + .055, **K)
    g.box(w, s - b / 2, s + b / 2, KO + .06, KO + .13, d, d + .10, **K)
    vor, g.grp = g.grp, 'nah'
    for i in range(6):
        x = s + (i - 2.5) * b / 6
        g.box(w, x - .026, x + .026, KO, KO + .06, d + .03, d + .095, **K)
    g.grp = vor


# ---------------------------------------------------------------- Quaderwerk des Erdgeschosses
def stein(g, w, P, d0, d1, fase=.018, fug=.006, rand=(), age=.25, mat='Stone', kissen=0.0, rnd=None):
    """ein Quader mit gefasten Kanten: P konvexes Vieleck (s, y) gegen den Uhrzeigersinn, rand = s-Werte ohne Fase (Hausecken).
    kissen = Wölbung einer grob behauenen Bosse über dem Randschlag, rnd = Zufall für ihre unebene Oberfläche"""
    P = np.array(P, float)
    n = len(P)
    if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0:
        P = P[::-1]
    Q = np.roll(P, -1, 0)
    e = Q - P
    ln = np.linalg.norm(e, axis=1)
    ok = ln > 1e-3
    P, Q, e, ln = P[ok], Q[ok], e[ok], ln[ok]
    n = len(P)
    a = np.stack([e[:, 1], -e[:, 0]], 1) / ln[:, None]                     # nach außen
    am = np.array([any(abs(p[0] - r) < 1e-3 and abs(q[0] - r) < 1e-3 for r in rand) for p, q in zip(P, Q)])

    def innen(m):
        o = np.where(am, 0, m)
        c = (a * P).sum(1) - o
        out = []
        for i in range(n):
            j = (i - 1) % n
            M = np.array([a[j], a[i]])
            out.append(np.linalg.solve(M, [c[j], c[i]]) if abs(np.linalg.det(M)) > 1e-6 else P[i] - a[i] * o[i])
        return np.array(out)
    A, C = innen(fug), innen(fug + fase)
    S, Y, D, N, F = [], [], [], [], []
    for i in range(n):
        j = (i + 1) % n
        b = len(S)
        for (x, y), d in ((A[i], d0), (A[j], d0), (C[j], d1), (C[i], d1)):
            S.append(x), Y.append(y), D.append(d)
        q = np.array([a[i][0], a[i][1], 0.0 if am[i] else (fase / max(1e-6, d1 - d0))])
        N += [q / np.linalg.norm(q)] * 4
        F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    if kissen:
        E = innen(fug + fase + .075)
        ho = d1 + kissen * (rnd.uniform(.55, 1.25, n) if rnd is not None else np.ones(n))
        for i in range(n):
            j = (i + 1) % n
            b = len(S)
            for (x, y), d in ((C[i], d1), (C[j], d1), (E[j], ho[j]), (E[i], ho[i])):
                S.append(x), Y.append(y), D.append(d)
            q = np.array([a[i][0], a[i][1], .075 / kissen])
            N += [q / np.linalg.norm(q)] * 4
            F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        b = len(S)                                              # Bossenrücken als Fächer um einen eigenen Mittelpunkt
        m = E.mean(0)
        S.append(m[0]), Y.append(m[1]), D.append(float(ho.mean()) + kissen * .35), N.append(np.array([0, 0, 1.0]))
        for i in range(n):
            v = E[i] - m
            S.append(E[i][0]), Y.append(E[i][1]), D.append(ho[i])
            q = np.array([v[0] * kissen * 1.2, v[1] * kissen * 2.5, .12])
            N.append(q / np.linalg.norm(q))
        F += [(b, b + 1 + i, b + 1 + (i + 1) % n) for i in range(n)]
        V, N = w.map(np.array(S), np.array(Y), np.array(D), np.array(N))
        g.add(mat, V, N, np.stack([S, Y], 1), F, age=age, ash=0)
        return
    b = len(S)
    for x, y in C:
        S.append(x), Y.append(y), D.append(d1), N.append(np.array([0, 0, 1.0]))
    F += [(b, b + i, b + i + 1) for i in range(1, n - 1)]
    V, N = w.map(np.array(S), np.array(Y), np.array(D), np.array(N))
    g.add(mat, V, N, np.stack([S, Y], 1), F, age=age, ash=0)


class Loch:
    """Öffnung im Quaderwerk: Fenster oder Tür mit Stichbogen und Keilsteinfächer; ganz = Feld ohne Quader (Portal)"""

    def __init__(self, op=None, ys=None, oben=1.72, ganz=None, zone=(SO, QO, NS)):
        self.op, self.ys, self.oben, self.ganz = op, ys, oben, ganz
        self.so, self.qo, self.sch = zone[0], zone[1], (zone[1] - zone[0]) / zone[2]
        self.c = op.c if op else (ganz[0] + ganz[1]) / 2

    def h(self, y):
        if self.ganz:
            return (self.ganz[1] - self.ganz[0]) / 2
        o = self.op
        if y < o.y0 - .02:
            return o.w / 2 if y > o.y0 - self.sch - .02 and o.y0 > self.so + .3 else 0.0        # die Sohlbank liegt als Block in ihrer Schicht
        return o.w / 2 if y <= self.ys else o.w / 2 + (self.oben - o.w / 2) * (y - self.ys) / (self.qo - self.ys)


def quaderwand(g, w, s0, s1, loecher, alt=.25, seed=0, rand=(), tief=.03, zone=(SO, QO, NS), laenge=1.22, zier=True, streu=.055, hell=0.0, innen=(False, False), **q_):
    """Geschosswand aus einzelnen Quadern im Verband; Fugen sind echte Rillen. zone = Unterkante, Oberkante und Zahl der Schichten.
    streu = Streuung der Patina von Stein zu Stein, hell = Anteil heller Ersatzsteine"""
    so, qo, ns = zone
    sch = (qo - so) / ns
    ops = [l.op for l in loecher if l.op]
    grenzen = [s0] + sorted(x for l in loecher if l.ganz for x in l.ganz) + [s1]
    felder = [(a, b) for a, b in zip(grenzen[::2], grenzen[1::2]) if b - a > .02]
    u0 = g.uvs
    if lmlib.GROB:                                             # aus der Ferne zeichnet der Shader die Fugen in derselben Teilung
        g.uvs = .46 / sch
        for a, b in felder:
            g.panel(w, a, b, so, qo, [o for o in ops if a < o.c < b], age=alt, ash=1, uvo=(0, -so * g.uvs), mat=q_.get('mat', 'Stone'))
        g.uvs = u0
    else:
        for a, b in felder:
            # Grund der Fugen; er reicht hinter das Gurtprofil darunter und darüber und an einspringenden Ecken bis in die Nachbarwand
            o_ = [o for o in ops if a < o.c < b]
            u_ = 0 if any(o.y0 < so + .1 for o in o_) else .12
            g.panel(w, a - (tief if innen[0] and a == s0 else 0), b + (tief if innen[1] and b == s1 else 0), so - u_, qo + .06, o_, d=-tief, age=alt + .25, ash=0)
        rnd = np.random.default_rng(seed)
        al = lambda: float(rnd.uniform(.02, .16)) if hell and rnd.random() < hell else float(np.clip(alt + rnd.normal(0, streu), .05, .6 if streu < .08 else .93))
        if q_.get('kissen'):
            q_['rnd'] = rnd
        lo = sorted(loecher, key=lambda l: l.c)
        for k in range(ns):
            ya, yb = so + k * sch, so + (k + 1) * sch
            akt = [l for l in lo if l.h(ya + .01) > 0]
            kan = [(lambda y: s0)] + [f for l in akt for f in ((lambda y, l=l: l.c - l.h(y)), (lambda y, l=l: l.c + l.h(y)))] + [(lambda y: s1)]
            yy = lambda l_: sorted({ya, yb} | {l.ys for l in l_ if l.op and ya + .02 < l.ys < yb - .02})
            for m in range(0, len(kan), 2):
                fl, fr = kan[m], kan[m + 1]
                Y = yy(akt)
                a, b = max(fl(ya + .001), fl(yb - .001)), min(fr(ya + .001), fr(yb - .001))
                if fr(ya + .001) - fl(ya + .001) < .06:
                    continue
                n = max(1, int(round((b - a) / laenge)))
                l_ = (b - a) / n
                J = [a + l_ * i for i in range(1, n)] if k % 2 else [a + l_ * (i + .5) for i in range(n)]
                J = [x + float(rnd.uniform(-.06, .06)) for x in J if x - a > .22 and b - x > .22]
                for i in range(len(J) + 1):
                    li = [(fl(min(max(y, ya + .001), yb - .001)), y) for y in Y] if i == 0 else [(J[i - 1], ya), (J[i - 1], yb)]
                    re = [(fr(min(max(y, ya + .001), yb - .001)), y) for y in Y] if i == len(J) else [(J[i], ya), (J[i], yb)]
                    stein(g, w, re + li[::-1], -tief, 0, rand=rand, age=al(), **q_)
        for l in lo:
            if not l.op:
                continue
            o = l.op
            if o.y0 > so + .3 and getattr(l, 'bank', True):
                stein(g, w, [(o.a, o.y0 - sch), (o.b, o.y0 - sch), (o.b, o.y0), (o.a, o.y0)], -tief, .02, age=al())
            (getattr(l, 'faecher', None) or (lambda *a: faecher(a[0], a[1], l, *a[2:])))(g, w, tief, al)
    for l in loecher if zier else ():                          # Schlussstein mit Tropfen steht vor den Keilsteinen
        if l.op:
            o = l.op
            schlussstein(g, w, o.c, o.top - .06, qo + .02, .46, .30, d=.10, alt=alt + .05)
            vor, g.grp = g.grp, 'nah'
            for q in (-1, 1):
                x, z = w.xz(o.c + q * .075, .055)
                g.lathe('Stone', (x, z), [(0, o.top - .17), (.035, o.top - .13), (.045, o.top - .05)], 7, age=alt + .1, ash=0)
            g.grp = vor


def faecher(g, w, l, tief, al, n=7):
    """Keilsteine über einem Stichbogen, oben waagerecht abgeschnitten"""
    o = l.op
    x = np.linspace(-o.w / 2, o.w / 2, n + 1)
    for i in range(n):
        if i == n // 2:
            continue
        a, b = x[i], x[i + 1]
        m = [(o.c + q, float(o.hi(o.c + q))) for q in (a, (a + b) / 2, b)]
        k = l.oben / (o.w / 2)
        stein(g, w, [(m[0][0], max(m[0][1], l.ys)), (m[2][0], max(m[2][1], l.ys)), (o.c + b * k, l.qo), (o.c + a * k, l.qo)], -tief, 0, age=al())


# ---------------------------------------------------------------- Fenster
def blei(g, w, o, d, cols, rows, y1=None):
    """dünne Bleisprossen: jede Scheibe zwischen den Holzsprossen ist noch einmal geteilt"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    t = .007
    for i in range(cols):
        x = o.a + o.w * (i + .5) / cols
        g.box(w, x - t, x + t, o.y0, float(o.hi(x)), d, d + .016, 'Eisen', faces='flr', **N0)
    top = y1 or o.top
    for j in range(rows):
        y = o.y0 + (top - o.y0) * (j + .5) / rows
        h = o.half(y)
        g.box(w, o.c - h, o.c + h, y - t, y + t, d, d + .016, 'Eisen', faces='ftb', **N0)
    g.grp = vor


def eg_fenster(g, w, s, br=1.99, alt=.25, raum=FOYER):
    """vergittertes Fenster im Quaderwerk"""
    y0 = SO + 2 * SCH
    o = Op(s, br, y0, 5.02, 'seg', SO + 7 * SCH - 5.02)
    r0, g.raum = g.raum, raum
    g.fenster(w, o, .40, cols=3, rows=4, bar=.06, rahmen=.08, glas='GlasHaus', holz=HOLZ, age=alt, ash=0)
    g.raum = r0
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for i in range(1, 11):
            x = o.a + br * i / 11
            xx, zz = w.xz(x, .045)
            g.tube('Eisen', [(xx, y0 - .06, zz), (xx, float(o.hi(x)) - .03, zz)], .011, 5, **N0)
        for j in range(5):
            y = y0 + .22 + j * .50
            a, b = w.xz(s - o.half(y) - .05, .06), w.xz(s + o.half(y) + .05, .06)
            g.tube('Eisen', [(a[0], y, a[1]), (b[0], y, b[1])], .013, 5, **N0)
        g.grp = vor
    return Loch(o, 5.02)


def haubenlinie(s, br, y, h, n=15):
    """Grundlinie der geschweiften Verdachung: kurze gerade Enden, Gegenschwung, flacher Bogen"""
    b = br / 2
    P = [(s - b, y), (s - b * .80, y)]
    for q in np.linspace(-1, 1, n):
        f = math.cos(q * math.pi / 2) ** 2
        P.append((s + q * b * .74, y + h * (1.25 * f - .25 * f * f) / 1.0 if abs(q) < 1 else y + .01))
    return P + [(s + b * .80, y), (s + b, y)]


def blechhaube(g, w, P, dick, aus, y1, ein=.86, alt=.8, mat=BLECH, wulst=True):
    """Blechdeckung einer Verdachung: vorn folgt sie dem Schwung, an der Wand endet sie waagerecht"""
    c = (P[0][0] + P[-1][0]) / 2
    n = np.array([(p[0], p[1]) for p in P])
    S = np.stack([n[:, 0], c + (n[:, 0] - c) * ein], 1)
    Y = np.stack([n[:, 1] + dick + .01, np.maximum(y1, n[:, 1] + dick + .03)], 1)
    D = np.stack([np.full(len(n), aus + .03), np.zeros(len(n))], 1)
    # Normale der geneigten Fläche aus den Nachbarpunkten
    V0 = np.stack([S, Y, D], -1)
    ts, td = np.gradient(V0, axis=0), V0[:, 1:] - V0[:, :1]
    N = np.cross(np.repeat(td, 2, 1), ts)
    N = N / np.linalg.norm(N, axis=-1, keepdims=True)
    N = N if N[..., 1].sum() > 0 else -N                       # nicht je Punkt: an den steilen Enden kippt die Normale sonst nach innen
    V, N = w.map(S, Y, D, N)
    g.grid(mat, V, N, np.stack([S, Y + D], -1), age=alt, ash=0)
    t, nn = w.at(np.array(.05))
    for i, q in ((0, -1), (-1, 1)):
        p = [(S[i, 0], Y[i, 0], D[i, 0]), (S[i, 0], Y[i, 0], 0), (S[i, 1], Y[i, 1], 0)]
        g.poly(mat, [w.map(*[np.array(v) for v in k]) for k in p], n=(q * float(nn[1]), 0, -q * float(nn[0])), age=alt, ash=0)
    if wulst:                                                  # abgekantete Tropfkante
        g.sweep(mat, P, [(dick + .015, 0), (dick + .015, aus + .03), (dick - .03, aus + .035)], w=w, plane='v', age=alt, ash=0)


def hohes_fenster(g, w, s, br=1.97, y0=BR, y1=14.60, rows=8, hbr=3.10, alt=.20, raum=SAAL):
    """Fenster des Kirchenraums: Gewände, Ohren, geschweifte Verdachung mit Blechhaube und Tropfenstein"""
    o = Op(s, br, y0, y1, 'seg', .30, n=8)
    r0, g.raum = g.raum, raum
    F = [(.30, 0), (.30, .07), (.24, .09), (.21, .05), (.07, .04), (.05, .07), (0, .06)]
    g.fenster(w, o, .34, frame=F, cols=3, rows=rows, bar=.088, rahmen=.13, glas='GlasHaus', holz=HOLZ, age=alt, ash=0)
    g.raum = r0
    blei(g, w, o, -.31, 3, rows)
    K = dict(age=alt, ash=0)
    yh = y1 + .42                                              # Unterkante der Haube an den Enden
    P = haubenlinie(s, hbr, yh, .46)
    # Spiegel zwischen Bogen und Haube, seitlich die schmalen Ohren
    b = br / 2 + .30
    S_ = np.linspace(s - b, s + b, 13)
    px, py = np.array(P).T
    ya = np.where(np.abs(S_ - s) <= br / 2 + .001, o.hi(np.clip(S_, o.a, o.b)) + .28, y1 + .22)
    if not lmlib.FLACH:
        g.between(w, S_, ya, np.interp(S_, px, py) + .05, .05, **K)
    for q in (-1, 1):
        x = s + q * (br / 2 + .30 + .075)
        g.box(w, x - .075, x + .075, y1 - .95, yh + .03, 0, .05, faces='flrb', **K)
        g.scheibe(w, x, y1 - 1.02, [(.045, 0), (.045, .045), (0, .06)], 8, **K)
        g.scheibe(w, x, y1 - 1.13, [(.032, 0), (.032, .035), (0, .045)], 7, **K)
    g.sweep('Stone', P, [(.30, 0), (.30, .40), (.25, .40), (.21, .37), (.18, .33), (.11, .31), (.09, .17), (.05, .12), (0, .10), (0, 0)], w=w, plane='v', caps=True, age=alt + .10, ash=0)
    blechhaube(g, w, P, .30, .40, yh + .98)
    schlussstein(g, w, s, o.top - .10, yh + .52, .52, .30, d=.17, alt=alt + .04)
    if not lmlib.GROB:
        g.lathe('Stone', w.xz(s, .10), [(0, o.top - .26), (.05, o.top - .22), (.075, o.top - .15), (.06, o.top - .09)], 8, **K)
    return o


def putzfeld(g, i, a, b, ops=(), y0=BR, y1=FR + .05):
    """weiße Wandfläche zwischen zwei Rücklagen (Wandkoordinaten)"""
    lochwand(g, R.w[i], a, b, y0, y1, list(ops), mat='PutzWeiss', age=.18, ash=0)


def regenrohr(g, w, s, alt=.7):
    """Fallrohr vom Kranzgesims auf den Gurt und darunter weiter bis zum Boden"""
    p = lambda pts: [(w.xz(s, d)[0], y, w.xz(s, d)[1]) for y, d in pts]
    g.tube('BlechDunkel', p([(FR + .36, .50), (FR + .22, .44), (FR - .02, .17), (FR - .25, .13), (12.6, .13), (BR + .1, .13), (BR - .25, .20), (GO + .02, .30)]), .062, 7, age=.6, ash=0)
    g.tube('BlechDunkel', p([(GU + .06, .12), (4.0, .12), (1.95, .12), (1.55, .24), (.95, .24)]), .062, 7, age=.6, ash=0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for y in (16.9, 14.6, 12.2, 9.8, 6.4, 4.4, 2.4):
        x, z = w.xz(s, .13 if y > 7 else .12)
        g.lathe('BlechDunkel', (x, z), [(.064, y), (.078, y + .01), (.078, y + .05), (.064, y + .06)], 7, age=.7, ash=0)
    g.grp = vor


# ---------------------------------------------------------------- Dach
def flaeche(g, mat, P, weite=1.6, unten=False, **k):
    """ebene Dachfläche (Viereck, unten links beginnend, gegen den Uhrzeigersinn von außen) als Netz; u entlang der Traufe, v in Falllinie.
    Zeigt immer nach oben, mit unten=True nach unten (Untersichten)"""
    A, B_, C, D = [np.array(p, float) for p in P]
    n = np.cross(B_ - A, D - A) if np.linalg.norm(D - A) > 1e-6 else np.cross(B_ - A, C - A)
    n = n / np.linalg.norm(n)
    n = n if (n[1] > 0) != unten else -n
    t = np.array([n[2], 0, -n[0]]) if abs(n[1]) < .9999 else np.array([1.0, 0, 0])
    t = t / np.linalg.norm(t)
    f = np.cross(n, t)
    f = f if f[1] > 0 else -f
    W = weite * (5 if lmlib.FLACH else 2 if lmlib.GROB else 1)
    a = max(1, int(math.ceil(max(np.linalg.norm(B_ - A), np.linalg.norm(C - D)) / W)))
    b = max(1, int(math.ceil(max(np.linalg.norm(D - A), np.linalg.norm(C - B_)) / W)))
    U, Q = np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1), indexing='ij')
    V = ((A[None, None] * (1 - U[..., None]) + B_[None, None] * U[..., None]) * (1 - Q[..., None])
         + (D[None, None] * (1 - U[..., None]) + C[None, None] * U[..., None]) * Q[..., None])
    g.grid(mat, V, np.broadcast_to(n, V.shape), np.stack([V @ t, V @ f], -1), **k)


def steingaube(g, w, s, vorn, yf, br, y0, y1, rise, dach, alt=.24, cols=3, rows=4, lamellen=False, raum=KELLER):
    """Dachgaube mit steinerner Stirn, Stichbogenfenster, geschweifter Verdachung und Blechdach.
    w = Traufwand, vorn = Abstand der Stirn nach innen, yf = Fuß der Stirn, dach(y) = Abstand der Dachfläche nach innen in Höhe y"""
    d, gw = -vorn, .36 if br > 1.2 else .28                    # gw = Breite der steinernen Pfosten
    o = Op(s, br, y0, y1, 'seg', rise, n=8)
    K = dict(age=alt, ash=0)
    b = br / 2 + gw
    r0, g.raum = g.raum, raum
    g.fenster(w, o, .20, d=d, frame=[(.12, 0), (.12, .03), (0, .03)], cols=cols, rows=rows, bar=.05, rahmen=.06, glas='GlasHaus', holz='FensterBraun', **K)
    g.raum = r0
    if lamellen and not lmlib.GROB:
        for i in range(int((o.top - y0) / .13)):
            y = y0 + .06 + i * .13
            h = o.half(y + .05)
            if h > .1:
                g.box(w, s - h, s + h, y, y + .05, d - .16, d - .06, 'TuerDunkel', faces='ftb', **N0)
    yh = o.top + .10
    P = haubenlinie(s, 2 * b + .30, yh - .12, .30, 11)
    px, py = np.array(P).T
    S_ = np.linspace(s - b, s + b, 13)
    lochwand(g, w, s - b, s + b, yf, y1 - .02, [], d=d, **K) if lmlib.FLACH else g.panel(w, s - b, s + b, yf, yh - .13, [o], d=d, **K)
    if not lmlib.FLACH:
        g.between(w, S_, np.full(13, yh - .13), np.interp(S_, px, py) + .04, d, **K)
    g.box(w, s - b - .05, s + b + .05, y0 - .22, y0 - .02, d, d + .09, age=alt + .12, ash=0)                    # Sohlbank
    for q in (-1, 1):                                                                                         # Pfosten
        x = s + q * (br / 2 + gw * .66)
        g.box(w, x - gw * .30, x + gw * .30, y0, yh - .16, d, d + .05, **K)
    g.sweep('Stone', P, [(.24, 0), (.24, .26), (.20, .26), (.15, .22), (.12, .12), (.05, .08), (0, .06), (0, 0)], w=w, plane='v', base=d, caps=True, age=alt + .10, ash=0)
    # Wangen: Steinstirn seitlich 0,22 m tief, dahinter Blech
    t, nn = w.at(np.array(.05))
    for q in (-1, 1):
        x = s + q * b
        m = (q * float(nn[1]), 0, -q * float(nn[0]))
        yt, hi = yh + .12, -dach(yh + .29) - .25                                                              # oben bis unter das leicht ansteigende Dach
        for a_, b_, ya, yb, mat, al in ((d, d - .22, yt, yt, 'Stone', alt), (d - .22, hi, yt, yh + .28, 'BlechDunkel', .7)):
            g.poly(mat, [w.map(np.array(x), np.array(y), np.array(e)) for y, e in ((yf - .6, a_), (ya, a_), (yb, b_), (yf - .6, b_))], n=m, age=al, ash=0)
    # Dach: vom Schwung der Haube nach hinten auf die Dachfläche
    n = np.array(P)
    y_ = n[:, 1] + .25
    S2 = np.stack([n[:, 0], n[:, 0]], 1)
    Y2 = np.stack([y_, y_ + .16], 1)
    D2 = np.stack([np.full(len(n), d + .28), np.array([-dach(y) - .20 for y in y_ + .16])], 1)
    N = np.zeros(S2.shape + (3,))
    sl = np.gradient(y_, n[:, 0] + np.arange(len(n)) * 1e-6)
    N[..., 0], N[..., 1] = -np.clip(sl, -1.5, 1.5)[:, None], 1
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, N = w.map(S2, Y2, D2, N)
    g.grid(BLECH, V, N, np.stack([S2, D2], -1), age=.75, ash=0)
    g.sweep(BLECH, P, [(.255, .02), (.255, .285), (.20, .29)], w=w, plane='v', base=d, caps=False, age=.75, ash=0)
    if not lmlib.FLACH:                                                                                        # Unterseite des seitlichen Überstands
        for i, q in ((0, -1), (-1, 1)):
            y, e = y_[i] - .01, n[i, 0]
            i_ = s + q * (b - .02)
            g.poly('BlechDunkel', [w.map(np.array(x), np.array(h), np.array(z)) for x, h, z in ((i_, y, d + .02), (e, y, d + .02), (e, y + .16, D2[i, 1]), (i_, y + .16, D2[i, 1]))], n=(0, -1, 0), age=.8, ash=0)


def schlitzbruestung(g, w, s0, s1, y0, y1, dep=.34, d=0.0, step=.44, alt=.45):
    """Balustrade aus Platten mit schmalen, oben und unten gerundeten Durchbrüchen"""
    h = y1 - y0
    u, v = y0 + h * .20, y1 - h * .16
    K = dict(age=alt, ash=0)
    a, b = d - dep / 2, d + dep / 2
    r = Wand([w.xz(s1), w.xz(s0)])                              # Rückseite mit eigener Laufrichtung
    L_ = s1 - s0
    for W_, f, m in ((w, lambda s: s, 1), (r, lambda s: s1 - s, -1)):
        e = b if m > 0 else -a
        p, q = sorted((f(s0), f(s1)))
        g.sweep('Stone', [(p, e), (q, e)], [(.05, y0), (.05, u - .08), (.0, u - .02), (0, u)], w=W_, **K)
        g.sweep('Stone', [(p, e), (q, e)], [(0, v), (.03, v + .04), (.09, v + .10), (.10, v + .14), (.10, y1 - .05), (.06, y1), (-dep / 2, y1 + .015)], w=W_, age=alt + .12, ash=0)
        n = max(1, int(round(L_ / step)))
        ops = []
        if not lmlib.FLACH:
            for i in range(n):
                o = Op(p + L_ * (i + .5) / n, .17, u + .16, v - .17, 'arch', n=4)
                o.flach = False
                ops.append(o)
                if m > 0 and not lmlib.GROB:
                    g.sweep('Stone', o.contour(), [(0, 0), (0, -(dep - .10))], w=W_, plane='v', base=e - .05, age=alt + .2, ash=0)
                    g.box(W_, o.a, o.b, o.y0 - .01, o.y0, e - dep + .05, e - .05, faces='t', **K)
        g.panel(W_, p, q, u, v, ops, d=e - .05, **K)
        g.box(W_, p, q, u - .001, u, e - .06, e, faces='t', **K)


def pfeiler(g, w, s, br, y0, y1, dep=.62, d=0.0, alt=.42):
    """Postament der Balustrade"""
    a, b, e, f = s - br / 2, s + br / 2, d - dep / 2, d + dep / 2
    h = y1 - y0
    g.sweep('Stone', [(a, e), (a, f), (b, f), (b, e)], [(.05, y0), (.05, y0 + h * .16), (0, y0 + h * .20), (0, y1 - h * .17), (.03, y1 - h * .15), (.10, y1 - h * .09), (.10, y1 - .04), (.06, y1)], w=w, closed=True, age=alt, ash=0)
    g.box(w, a - .06, b + .06, y1 - .001, y1, e - .06, f + .06, faces='t', age=alt + .15, ash=0)
