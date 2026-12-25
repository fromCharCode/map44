"""Turm der Dreikönigskirche (1854 bis 1857): Königsfiguren, Schallgeschoss mit Evangelisten, Uhr, offenes Glockengeschoss, Kuppel, Laterne und Obelisk.

Rahmen: Ursprung in der Turmachse, x nach Ostsüdosten, z nach Süden, Westseite (-x) zur Straße An der Dreikönigskirche. Höhen auf ±0,3 bis 0,5 m genau.
Der Turm ist auf allen vier Seiten gleich gebaut; Seite 0 = Süd, 1 = Ost, 2 = Nord, 3 = West, Ecke k liegt zwischen Seite k und k + 1.
"""
import lmlib
from dreikoeniglib import *
from akademielib import ABC, schrift

TX, TZ = 912.19, -1165.14
INFO = info('dreikoenig_turm.glb', 'Dreikönigskirche, Turm', x=TX, z=TZ, teilhoehe=22.0, zelle=40.0)
Q2 = math.sqrt(2)
DUNKEL = .80                                                # schwarz verkrusteter Sandstein
# Belegt (Fotos): Jahreszahl MDCCCLIV im Westen, der Spruch ES KOMMT DIE NACHT an der Nordseite, MATTHÄUS an der Nordostecke, Königsfiguren,
# Uhr und Aufbau aller Geschosse. Auf keinem Foto lesbar sind die Jahreszahlen der drei anderen Seiten und die Sprüche im Süden, Osten und
# Westen; dort steht ein abgewittertes Relief ohne lesbaren Text (None). Angenommen: Verteilung der drei übrigen Evangelisten auf die Ecken.
JAHR = (None, None, None, 'MDCCCLIV')
SPRUCH = (None, None, ('ES KOMMT', 'DIE NACHT'), None)
NAME = ('JOHANNES', 'MATTHÄUS', 'MARKUS', 'LUKAS')
EV = ('dk_ev_a', 'dk_ev_b', 'dk_ev_c', 'dk_ev_d')


def neu(k, a=DUNKEL):
    """Alter an der Ecke k: die Nordostecke ist mit hellem Stein erneuert"""
    return a - .52 if k % 4 == 1 else a


def verwittert(n, seed):
    """n Zeichen einer unleserlichen Inschrift: Breite und kurze Reste von Strichen im Einheitsfeld wie bei ABC"""
    r = np.random.default_rng(seed)
    F = [[(0, 0), (0, .9)], [(0, .35), (0, 1)], [(.42, .1), (.42, .8)], [(.0, 1), (.36, .96)], [(.04, .5), (.34, .52)], [(.05, .02), (.40, .05)], [(.06, .9), (.36, .45)],
         [(.08, .1), (.30, .5)], [(.40, .85), (.44, .55), (.34, .42)], [(.02, .2), (.12, .04), (.30, .0)]]
    out = []
    for _ in range(n):
        q = r.choice(len(F), int(r.integers(2, 4)), replace=False)
        out.append((float(r.uniform(.34, .52)), [[(u + float(r.uniform(-.03, .03)), v + float(r.uniform(-.05, .05))) for u, v in F[i]] for i in q]))
    return out


def dreh(P, k):
    """Grundrisspunkte (x, z) von der Südseite auf Seite k drehen"""
    for _ in range(k % 4):
        P = [(z, -x) for x, z in P]
    return P


def W(k, h, e):
    """Wand der Seite k in der Flucht h, Mitte bei s = e"""
    return Wand(dreh([(-e, h), (e, h)], k))


def WD(k, F, e):
    """Wand über der Ecke k, Abstand F von der Achse, Mitte bei s = e"""
    m, t = np.array([F / Q2, F / Q2]), np.array([1, -1]) / Q2
    return Wand(dreh([tuple(m - e * t), tuple(m + e * t)], k))


class Plan:
    """Umriss eines Geschosses: Flucht h der Seiten, Ecke rund eingezogen (r), abgeschrägt (F) oder spitz; Vorsprünge vor = [(x0, x1, p)] je Seitenhälfte, dv = (halbe Breite, p) auf der Schräge"""

    def __init__(self, h, r=None, F=None, vor=(), dv=None):
        self.h, self.r, self.F, self.vor, self.dv = h, r, F, vor, dv
        self.e = h - r if r else F * Q2 - h if F else h        # halbe Länge des geraden Stücks

    def seite(self, x0=0.0, wange=True):
        P, x = [], x0
        if wange and x0 > 0:                                   # Wange des ersten Vorsprungs neben der freien Mitte
            P.append((x0, self.h))
        for a, b, p in self.vor:
            if b <= x0 + 1e-6:
                continue
            if a > x + 1e-6:
                P += [(x, self.h), (a, self.h)]
            P += [(max(a, x0), self.h + p), (b, self.h + p)]
            x = b
        if x < self.e - 1e-6:
            P += [(x, self.h), (self.e, self.h)]
        elif self.r:
            P.append((self.e, self.h))
        return P

    def ecke(self):
        h = self.h
        if self.r:
            t = np.linspace(0, math.pi / 2, 9 if not lmlib.GROB else 4)
            return [(h - self.r * math.cos(a), h - self.r * math.sin(a)) for a in t]
        if self.F and self.dv:
            b, p = self.dv
            q = lambda f, t: (f / Q2 + t / Q2, f / Q2 - t / Q2)
            return [q(self.F, -b), q(self.F + p, -b), q(self.F + p, b), q(self.F, b)]
        return []

    def quart(self, k, x0=0.0, wange=True):
        a = self.seite(x0, wange)
        P = a + self.ecke() + [(z, x) for x, z in reversed(a)]
        out = [P[0]]
        for p in P[1:]:
            if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-6:
                out.append(p)
        return dreh(out, k)

    def ring(self):
        out = []
        for k in range(4):
            for p in self.quart(k):
                if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-6:
                    out.append(p)
        return out[:-1] if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-6 else out


def zug(g, plan, prof, alt=DUNKEL, x0=0.0, mat='Stone', ash=0, hell=True, wange=True, **k):
    """Profil um das ganze Geschoss, je Ecke mit eigenem Alter; x0 > 0 lässt die Mitte jeder Seite frei"""
    for i in range(4):
        P = plan.quart(i, x0, wange)
        g.sweep(mat, P, prof, age=neu(i, alt) if hell else alt, ash=ash, **k)


def deckel(g, plan, y, mat='Stone', alt=DUNKEL, unten=False):
    g.poly(mat, [(x, y, z) for x, z in plan.ring()], n=(0, -1 if unten else 1, 0), age=alt, ash=0)


def zaehne(g, plan, y0, y1, d0, d1, x0=0.0, step=.215, br=.12, alt=.6):
    """Zahnschnitt unter dem Kranzgesims"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(4):
        P = plan.quart(i, x0)
        for p, q in zip(P, P[1:]):
            L_ = math.hypot(q[0] - p[0], q[1] - p[1])
            if L_ < .2:
                continue
            w = Wand([p, q])
            n = max(1, int(L_ / step))
            for j in range(n):
                s = L_ * (j + .5) / n
                g.box(w, s - br / 2, s + br / 2, y0, y1, d0, d1, faces='flrb', age=neu(i, alt), ash=0)
    g.grp = vor


def kugel(g, c, y, r, mat='Stone', fuss=True, **k):
    """Steinkugel auf kleinem Fuß"""
    P = [(r * math.sin(a), y + r - r * math.cos(a)) for a in np.linspace(.35, math.pi, 9)]
    f = [(r * .85, y - r * .55), (r * .85, y - r * .40), (r * .45, y - r * .25), (r * .34, y)] if fuss else []
    g.lathe(mat, c, f + P, 14, **k)


def vierkant(g, w, s, d, P, alt):
    """quadratischer Aufsatz um die Achse (s, d) einer Wand; P = [(halbe Seite, Höhe)]"""
    e = .02
    g.sweep('Stone', [(s - e, d - e), (s - e, d + e), (s + e, d + e), (s + e, d - e)], [(max(0, r - e), y) for r, y in P], w=w, closed=True, age=alt, ash=0)


def vase(g, w, s, d, y, h, alt):
    """quadratische Steinschale auf hohem Fuß mit spitzem Deckel, h = Gesamthöhe"""
    P = [(.33, 0), (.33, .03), (.27, .045), (.21, .08), (.14, .13), (.105, .19), (.12, .22), (.15, .235), (.13, .255), (.17, .29), (.26, .35), (.38, .41), (.52, .465), (.56, .48), (.56, .515), (.50, .525), (.24, .55), (.20, .58),
         (.23, .60), (.20, .62), (.17, .66), (.12, .78), (.075, .885), (.065, .90), (.10, .92), (.09, .935), (.05, .945)]
    vierkant(g, w, s, d, [(r * h / 3.5, y + q * h) for r, q in P], alt)
    g.lathe('Stone', w.xz(s, d), [(.03, y + .94 * h), (.09, y + .955 * h), (.10, y + .972 * h), (.06, y + .99 * h), (0, y + h)], 10, age=alt, ash=0)


def rolle(g, w, s, q, y, r, d0, d1, alt):
    """Volutenscheibe zwischen den Ebenen d0 (hinten) und d1 (vorn) mit eingerollter Spirale"""
    K = dict(age=alt, ash=0)
    g.scheibe(w, s, y, [(r, d0), (r, d1 - .02), (r - .02, d1), (r * .72, d1), (r * .66, d1 - .05), (r * .36, d1 - .05), (r * .30, d1 + .02), (0, d1 + .03)], 18, **K)


# ---------------------------------------------------------------- Sockel und Königsgeschoss
K_X, K_B, K_P = (-2.36, 0.0, 2.36), .75, .35                 # Achsen, halbe Breite und Tiefe der Wandvorlagen


def unterbau(g):
    A = Plan(6.28)
    zug(g, A, [(0, 17.6), (0, 21.34), (-.03, 21.40), (-.35, 21.60)], DUNKEL - .02, ash=1)
    B_ = Plan(5.95)
    zug(g, B_, [(0, 21.5), (0, 27.30)], DUNKEL - .02, ash=1)
    G = [(0, 27.22), (.04, 27.25), (.06, 27.34), (.06, 27.43), (.12, 27.50), (.27, 27.55), (.29, 27.60), (.29, 27.80), (.34, 27.86), (.40, 27.96), (.42, 28.02), (.42, 28.06), (-.10, 28.20)]
    al = DUNKEL + .02
    for i in range(4):                                       # Hauptgesims, auf der Westseite nur zwischen den Vorlagen
        P = B_.quart(i)
        if i == 2:
            P = P[:-1] + dreh([(-K_X[2] - K_B, 5.95)], 3)
        if i == 3:
            P = dreh([(K_X[2] + K_B, 5.95)], 3) + P[1:]
        g.sweep('Stone', P, G, age=neu(i, al), ash=0)
    g.poly('RoofMetal', [(x, 28.19, z) for x, z in Plan(5.87).ring()], n=(0, 1, 0), age=.8, ash=0)
    w, c = W(3, 5.95, 5.95), 5.95
    for a in (-1, 1):
        g.sweep('Stone', sorted([(c + a * (K_X[2] - K_B), 0), (c + a * K_B, 0)]), G, w=w, age=al, ash=0)
    fl = [(y - 27.22, a) for a, y in reversed(G)]
    for i, x in enumerate(K_X):
        s = c + x
        a, b = s - K_B, s + K_B
        yu = 23.60
        g.box(w, a, b, yu, 27.60, 0, K_P, faces='flr', age=DUNKEL - .05, ash=1)
        for q in (-1, 1):                                    # seitliche Verkröpfung bis kurz um die Ecke
            e = s + q * K_B
            P = [(e, 0), (e, K_P), (e - q * .03, K_P)]
            g.sweep('Stone', P if q < 0 else P[::-1], G, w=w, age=al, ash=0)
        r = .92
        t0 = math.asin(.56 / r)
        bo = [(s + r * math.sin(t), 27.22 + r * (math.cos(t) - math.cos(t0)) * 1.5) for t in np.linspace(-t0, t0, 11)]
        P = [(a + .03, 27.22)] + bo + [(b - .03, 27.22)]
        g.sweep('Stone', P, fl, w=w, plane='v', base=K_P, age=al, ash=0)
        X = np.array(P).T
        g.between(w, X[0], np.full(len(P), 27.20), X[1] + .05, K_P, age=.6, ash=0)
        g.poly('RoofMetal', [w.map(np.array(u), np.array(y), np.array(d)) for u, y, d in ((a, 28.17, K_P), (s, 28.52, K_P), (b, 28.17, K_P), (b, 28.17, -.1), (a, 28.17, -.1))], n=(0, 1, 0), age=.8, ash=0)
        if not lmlib.GROB:                                   # Muschelbogen hinter dem Kopf
            g.sweep('Stone', [(s + .40 * math.cos(t), 26.72 + .40 * math.sin(t)) for t in np.linspace(math.pi, 0, 9)], [(.06, 0), (.06, .06), (0, .09), (-.03, .03)], w=w, plane='v', base=K_P, age=.5, ash=0)
        # Standplatte, Gesims und Konsole
        k_ = dict(age=.45, ash=0)
        g.sweep('Stone', [(s - .66, 0), (s - .66, K_P + .86), (s + .66, K_P + .86), (s + .66, 0)], [(0, 23.36), (.02, 23.42), (.10, 23.50), (.13, 23.55), (.13, 23.62), (.0, 23.66), (-.5, 23.67)], w=w, age=.68, ash=0)
        g.box(w, s - .60, s + .60, 23.66, 23.90, K_P, K_P + .74, faces='flrt', c=.02, age=.12, ash=0)
        g.box(w, s - .66, s + .66, 23.36, 23.50, 0, K_P + .86, faces='b', age=.68, ash=0)       # Unterseite, von der Straße aus sichtbar
        x_, z_ = w.xz(s, K_P + .36)
        g.fig(('dk_koenig_a', 'dk_koenig_b', 'dk_koenig_c')[i], x_, 23.88, z_, w.yaw(s), 2.92)
        if i == 1:
            g.box(w, s - .75, s + .75, 22.0, 23.62, 0, K_P, faces='flrb', age=DUNKEL, ash=0)
            g.box(w, s - .58, s + .58, 22.72, 23.40, K_P - .02, K_P + .72, faces='flrb', c=.02, **k_)
            g.sweep('Stone', [(s - .50, 0), (s - .50, K_P + .58), (s + .50, K_P + .58), (s + .50, 0)], [(-.1, 22.44), (.0, 22.46), (.10, 22.58), (.13, 22.64), (.13, 22.72), (-.1, 22.73)], w=w, age=.6, ash=0)
            if not lmlib.GROB:
                for j in range(7):
                    u = s + (j - 3) * .145
                    g.box(w, u - .045, u + .045, 22.32, 22.47, K_P, K_P + .56, faces='flrb', age=.55, ash=0)
        else:
            x_, z_ = w.xz(s, K_P - .02)
            g.fig('dk_konsole', x_, 21.86, z_, w.yaw(s), 1.36)
            g.box(w, s - .75, s + .75, 22.9, 23.62, 0, K_P, faces='flrb', age=DUNKEL, ash=0)


# ---------------------------------------------------------------- Schallgeschoss
SH, SR = 5.60, 1.35                                          # Wandflucht und Radius der eingezogenen Ecken
S_S, S_P = 2.32, 3.58                                       # Achsen der Säulen und Pilaster
FEN = Op(4.25, 3.00, 30.35, 36.70, 'arch', n=14)
FEN.rise, FEN.top = 1.15, 37.85                              # gedrückter Bogen


def schallfenster(g, w, c, al):
    """weinrote Laibung mit Lamellen in zwei Spalten und Fächer im Bogen"""
    o, d, K = FEN, -.34, dict(age=al, ash=0)
    g.sweep('Stone', o.contour(), [(0, .0), (0, d)], w=w, plane='v', age=al - .2, ash=0)
    g.box(w, o.a, o.b, o.y0 - .02, o.y0, d, .12, faces='t', **K)
    g.panel(w, o.a, o.b, o.y0, o.y1, [], d=d - .10, mat='TuerDunkel', **N0)
    X = np.linspace(o.a, o.b, 13)
    g.between(w, X, np.full(13, o.y1), np.array([float(o.hi(x)) for x in np.clip(X, o.a + 1e-4, o.b - 1e-4)]), d - .10, mat='GlasHaus', **N0)
    if lmlib.GROB:
        return
    M = 'LadenWein'
    f = [(0, d - .05), (0, d + .10), (-.14, d + .10), (-.14, d - .05)]
    g.sweep(M, o.contour(), f, w=w, plane='v', **N0)
    g.box(w, c - .08, c + .08, o.y0, o.y1, d - .05, d + .13, M, faces='flr', **N0)
    H = [o.y0 + (o.y1 - o.y0) * i / 3 for i in range(4)]
    for y in H:
        g.box(w, o.a, o.b, y - .07 if y > o.y0 else y, y + .07, d - .05, d + .11, M, faces='ftb', **N0)
    for t in range(1, 8):
        a = math.pi * t / 8
        g.sweep(M, [(c + 1.42 * math.cos(a), o.y1 + 1.07 * math.sin(a)), (c + .30 * math.cos(a), o.y1 + .24 * math.sin(a))], [(.03, d - .05), (.03, d + .05), (-.03, d + .05), (-.03, d - .05)], w=w, plane='v', **N0)
    g.sweep(M, [(c + .33 * math.cos(a), o.y1 + .27 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)], [(.04, d - .05), (.04, d + .06), (-.04, d + .06), (-.04, d - .05)], w=w, plane='v', **N0)
    vor, g.grp = g.grp, 'nah'
    for i in range(3):                                       # schräge Lamellen
        n = 9
        for j in range(n):
            y = H[i] + .09 + (H[i + 1] - H[i] - .18) * (j + .5) / n
            for q in (-1, 1):
                a, b = sorted((c + q * .08, c + q * 1.36))
                S_, Y = np.array([[a, a], [b, b]]), np.array([[y - .055, y + .055]] * 2)
                N = np.zeros((2, 2, 3))
                N[..., 1], N[..., 2] = .707, .707
                V, N = w.map(S_, Y, np.array([[d + .07, d - .04]] * 2), N)
                g.grid('TuerDunkel', V, N, np.stack([S_, Y], -1), **N0)
                g.box(w, a, b, y - .075, y - .055, d + .05, d + .075, 'TuerDunkel', faces='fb', **N0)
    g.grp = vor


def laubband(g, w, P, r, d, al):
    """Laub- und Fruchtgehänge entlang einer Linie in der Wandebene"""
    if lmlib.GROB:
        return
    rnd = np.random.default_rng(7)
    vor, g.grp = g.grp, 'nah'
    P = np.array(P, float)
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = int(c[-1] / (r * .95))
    for i in range(n):
        t = c[-1] * (i + .5) / n
        x, y = np.interp(t, c, P[:, 0]), np.interp(t, c, P[:, 1])
        for q in (-1, 0, 1):
            a = r * float(rnd.uniform(.42, .62))
            g.scheibe(w, x + q * r * .62 * float(rnd.uniform(.7, 1.2)), y + float(rnd.uniform(-.4, .4)) * r, [(a, d), (a * .8, d + a * .8), (0, d + a * 1.1)], 5, age=al, ash=0)
    g.grp = vor


def bogenrahmen(g, w, c, y1, r, br, d, al, yk0, f=1.0, kapitell=True):
    """Archivolte mit Kämpfer und Pfeilerstreifen"""
    K = dict(age=al, ash=0)
    B_ = [(c + r * math.cos(a), y1 + f * r * math.sin(a)) for a in np.linspace(math.pi, 0, 17 if not lmlib.GROB else 7)]
    g.sweep('Stone', B_, [(br, 0), (br, d), (br * .80, d + .03), (br * .72, d - .01), (br * .40, d - .03), (br * .34, d - .06), (0, d - .06), (0, 0)], w=w, plane='v', **K)
    for q in (-1, 1):
        a, b = sorted((c + q * r, c + q * (r + br)))
        g.box(w, a, b, yk0, y1 - .22, 0, d - .03, faces='flr', c=.015, age=al, ash=1)
        if kapitell:
            g.sweep('Stone', [(a, -.3), (a, d - .03), (b, d - .03), (b, 0)] if q > 0 else [(a, 0), (a, d - .03), (b, d - .03), (b, -.3)],
                    [(0, y1 - .24), (.03, y1 - .20), (.03, y1 - .15), (.07, y1 - .08), (.09, y1 - .05), (.09, y1), (-.05, y1 + .01)], w=w, **K)


def schallgeschoss(g):
    e = SH - SR
    P_ = Plan(SH, r=SR, vor=[(1.74, 2.90, .74), (2.96, e, .27)])
    zug(g, P_, [(.07, 28.10), (.07, 28.62), (0, 28.70), (0, 30.34), (.05, 30.40), (.05, 30.52), (0, 30.60)], DUNKEL, x0=1.74)
    deckel(g, P_, 30.60)
    wand = Plan(SH, r=SR)
    E = Plan(SH, r=SR, vor=[(1.80, 2.84, .70), (2.96, e, .26)])
    zug(g, E, [(.0, 39.0), (.0, 39.20), (.04, 39.23), (.04, 39.42), (.09, 39.48), (.09, 39.55), (.0, 39.60), (.0, 40.24), (.05, 40.28), (.05, 40.50), (.15, 40.54), (.18, 40.60), (.55, 40.64), (.58, 40.68), (.58, 40.84),
               (.66, 40.90), (.76, 41.00), (.79, 41.06)], .52)
    zug(g, E, [(.79, 41.06), (.81, 41.06), (.81, 41.09), (.0, 41.64)], .8, mat='RoofMetal', hell=False)
    deckel(g, E, 41.62, 'RoofMetal', .8)
    zaehne(g, E, 40.31, 40.50, .05, .15)
    for k in range(4):
        w, c = W(k, SH, e), e
        l, r = neu(k - 1), neu(k)
        o = FEN
        # Wand: Mitte mit Fenster, außen je Ecke
        g.panel(w, c - 1.74, c + 1.74, 30.30, 39.05, [o], age=DUNKEL - .1, ash=1)
        g.rect(w, 0, c - 1.74, 30.55, 39.05, age=l, ash=1)
        g.rect(w, c + 1.74, 2 * e, 30.55, 39.05, age=r, ash=1)
        g.sweep('Stone', dreh([(e, SH)] + wand.ecke() + [(SH, e)], k), [(0, 28.1), (0, 39.05)], age=r, ash=1)
        schallfenster(g, w, c, .55)
        bogenrahmen(g, w, c, o.y1, 1.5, .30, .14, .62, 30.34, 1.15 / 1.5)
        if not lmlib.FLACH:
            x_, z_ = w.xz(c, .02)
            g.fig('dk_konsole', x_, o.top - .08, z_, w.yaw(c), 1.04)
            for q in (-1, 1):
                laubband(g, w, [(c + q * 1.98 * math.cos(a), o.y1 + 1.62 * math.sin(a) + .08) for a in np.linspace(.55, 1.30, 9)], .23, .02, .62)
        # Brüstung mit fünf schmalen Schlitzen
        ops = [] if lmlib.GROB else [Op(c + (i - 2) * .58, .26, 28.80, 29.66, 'arch', n=5) for i in range(5)]
        for p in ops:
            p.flach = False
        g.panel(w, c - 1.74, c + 1.74, 28.1, 30.06, ops, d=.20, age=.72, ash=0)
        if ops:
            g.rect(w, c - 1.6, c + 1.6, 28.7, 29.9, -.06, 'TuerDunkel', **N0)
            for p in ops:
                g.sweep('Stone', p.contour(), [(.07, .20), (.0, .12), (0, -.06)], w=w, plane='v', age=.6, ash=0)
        g.sweep('Stone', [(c - 1.74, .20), (c + 1.74, .20)], [(0, 30.02), (.03, 30.05), (.09, 30.12), (.10, 30.16), (.10, 30.28), (-.3, 30.36)], w=w, age=.7, ash=0)
        for q, al in ((-1, l), (1, r)):
            g.pilaster(w, c + q * S_P, 1.18, .22, 30.60, 39.0, hb=.34, hc=.86, age=al - .02, ash=1)
            g.column((c + q * S_S, .27), .42, 30.60, 39.0, w=w, hb=.34, hc=.90, segs=20, trommel=1.7, age=al - .06, ash=1)
            g.box(w, c + q * S_S - .52, c + q * S_S + .52, 38.99, 39.0, 0, .70, faces='b', age=.4, ash=0)
        if not lmlib.GROB:
            if JAHR[k]:
                schrift(g, w, c, 39.70, .42, JAHR[k], .012, 'Stone', .16, .24, .15)
            else:
                vor, g.grp = g.grp, 'nah'
                Z = verwittert(8, 60 + k)
                x = c - (sum(q[0] for q in Z) + .24 * 7) * .42 / 2
                for br, zg in Z:
                    for P in zg:
                        g.sweep('Stone', [(x + u * .42, 39.70 + v * .42) for u, v in P], [(.022, 0), (.010, .007), (-.010, .007), (-.022, 0)], w=w, plane='v', age=.55, ash=0)
                    x += (br + .24) * .42
                g.grp = vor
        # Evangelist vor der eingezogenen Ecke
        m = 5.02
        b = .46
        R4 = [(m - b, m + b), (m + b, m + b), (m + b, m - b), (m - b, m - b)]
        g.sweep('Stone', dreh(R4, k), [(.09, 28.1), (.09, 28.62), (.02, 28.70), (.02, 30.10), (.05, 30.16), (.12, 30.24), (.12, 30.36), (0, 30.44), (0, 31.70), (.05, 31.76), (.15, 31.88), (.17, 31.92), (.17, 32.04), (.02, 32.10)], closed=True, age=neu(k), ash=0)
        (x, z), = dreh([(m, m)], k)
        g.poly('Stone', [(p[0], 32.10, p[1]) for p in dreh([(m - b - .02, m + b + .02), (m + b + .02, m + b + .02), (m + b + .02, m - b - .02), (m - b - .02, m - b - .02)], k)], n=(0, 1, 0), age=.8, ash=0)
        wd = WD(k, 6.05, .6)
        x, z = dreh([(m - .06, m - .06)], k)[0]
        g.fig(EV[k], x, 32.08, z, wd.yaw(.6), 3.85)
        if not lmlib.GROB:                                   # Namenstafel hoch in der Ecke
            wn = WD(k, SH * Q2 - SR + .12, .6)
            g.box(wn, .08, 1.12, 38.24, 38.66, -.2, .0, faces='flrtb', c=.02, age=neu(k, .6), ash=0)
            schrift(g, wn, .6, 38.35, .19, NAME[k], .012, 'Stone', .16, .20, .75)


# ---------------------------------------------------------------- Uhrgeschoss
UH, UY, UR = 5.58, 44.10, 1.73


def uhr(g, w, c, spruch):
    K = dict(age=.62, ash=0)
    g.scheibe(w, c, UY, [(2.02, 0), (2.02, .10), (1.96, .16), (1.88, .15), (1.84, .08), (1.79, .08), (1.76, .14), (1.70, .10), (1.70, .05)], 48, **K)
    g.scheibe(w, c, UY, [(UR, .07), (0, .071)], 48, 'SprosseWeiss', **N0)
    if lmlib.GROB:
        g.scheibe(w, c, UY, [(1.62, .08), (1.18, .081)], 24, 'EisenHell', **N0)
        return
    M = 'Eisen'
    for r0, r1 in ((1.66, 1.64), (1.54, 1.52), (1.06, 1.03)):
        g.scheibe(w, c, UY, [(r0, .08), (r1, .081)], 48, M, **N0)

    def linie(P, t):
        g.sweep(M, P, [(t, .072), (t, .088), (-t, .088), (-t, .072)], w=w, plane='v', **N0)
    pol = lambda a, r: (c + r * math.sin(a), UY + r * math.cos(a))
    for i in range(60):
        a = math.radians(6 * i)
        linie([pol(a, 1.53), pol(a, 1.65)], .022 if i % 5 == 0 else .009)
    # römische Ziffern, Fuß zur Mitte
    for i, z in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a, h = math.radians(30 * i), .37
        f = .62
        luft = .235                                          # weniger, und II bis IIII laufen zu einem Block zusammen
        br = sum(ABC[q][0] * f + luft for q in z) - luft
        x = -br / 2
        for q in z:
            for j, zg in enumerate(ABC[q][1]):
                dick = .024 if (q == 'I' or j == 0) else .012
                L_ = [(x + u * f, v) for u, v in zg]
                for p0, p1 in zip(L_, L_[1:]):
                    o = [(c + math.cos(a) * u * h + math.sin(a) * (1.10 + v * h), UY - math.sin(a) * u * h + math.cos(a) * (1.10 + v * h)) for u, v in (p0, p1)]
                    linie(o, dick if q != 'V' or p0[1] > p1[1] else .012)
            for v in (0, 1):                                 # Serifen
                E_ = [x + u * f for zg in ABC[q][1] for u, v_ in zg if abs(v_ - v) < .01]
                for e_ in sorted(set(round(e_, 3) for e_ in E_)):
                    linie([(c + math.cos(a) * u * h + math.sin(a) * (1.10 + v * h), UY - math.sin(a) * u * h + math.cos(a) * (1.10 + v * h)) for u in (e_ - .095, e_ + .095)], .008)
            x += ABC[q][0] * f + luft
    # Zeiger 12.37 Uhr, geschweift mit Blattspitze
    for ang, l, b in ((18.5, .98, .085), (222.0, 1.44, .070)):
        a = math.radians(ang)
        q = lambda r, t: (c + r * math.sin(a) + t * math.cos(a), UY + r * math.cos(a) - t * math.sin(a))
        U = [(-.30, .06), (-.20, .035), (.10, .045), (.34, .09), (.42, .035), (.62, .10), (.74, .03), (.86, .045), (1.0, 0)]
        P = [q(u * l, t * b / .085) for u, t in U] + [q(u * l, -t * b / .085) for u, t in U[-2::-1]]
        V, N = w.map(np.array(P)[:, 0], np.array(P)[:, 1], np.full(len(P), .13 if l < 1.2 else .16), np.repeat([[0, 0, 1.0]], len(P), 0))
        g.add(M, V, N, np.array(P), lmlib.ear_clip([tuple(p) for p in P]), **N0)
    g.scheibe(w, c, UY, [(.11, .07), (.11, .17), (0, .20)], 14, M, **N0)
    # Spruch auf dem Bogenband
    vor, g.grp = g.grp, 'nah'
    h, r = .255, 2.20
    for q_, text in zip((-1, 1), spruch or (None, None)):
        lesbar = text is not None
        text = [ABC[q] for q in text] if lesbar else verwittert(9, 90 + int(c * 7) % 5 + 3 * q_)
        br = sum(q[0] * h + .095 for q in text) - .095
        x = q_ * (.50 + br / 2) - br / 2                     # neben der Konsole beginnen
        for q in text:
            for zg in q[1]:
                P = []
                for u, v in zg:
                    a = (x + u * h) / (r + h / 2)
                    P.append((c + (r + v * h) * math.sin(a), UY + (r + v * h) * math.cos(a)))
                g.sweep('Stone', P, [(.021, .06), (.021, .09), (-.021, .09), (-.021, .06)] if lesbar else [(.024, .06), (.010, .069), (-.010, .069), (-.024, .06)], w=w, plane='v',
                        age=.15 if lesbar else .5, ash=0)
            x += q[0] * h + .095
    g.grp = vor


UG = [(0, 45.94), (.04, 45.98), (.04, 46.08), (.10, 46.15), (.13, 46.22), (.30, 46.28), (.32, 46.32), (.32, 46.50), (.36, 46.56), (.42, 46.68), (.43, 46.74), (-.12, 46.84)]


def uhrgeschoss(g):
    e = UH - 1.28
    P_ = Plan(UH, r=1.28, vor=[(2.30, 2.76, .12), (3.30, e, .20)])
    zug(g, P_, [(.12, 41.6), (.12, 42.29), (.06, 42.40), (0, 42.46)], x0=2.30)
    deckel(g, P_, 42.46)
    zug(g, P_, UG, DUNKEL, x0=2.30, wange=False)
    deckel(g, Plan(UH, r=1.28), 46.8, 'RoofMetal', .8)
    wand = Plan(UH, r=1.28)
    for k in range(4):
        w, c = W(k, UH, e), e
        l, r = neu(k - 1), neu(k)
        g.rect(w, c - 2.30, c + 2.30, 41.55, 46.8, age=DUNKEL - .05, ash=1)
        g.rect(w, 0, c - 2.30, 42.36, 46.77, age=l, ash=1)
        g.rect(w, c + 2.30, 2 * e, 42.36, 46.77, age=r, ash=1)
        g.sweep('Stone', dreh([(e, UH)] + wand.ecke() + [(UH, e)], k), [(0, 41.6), (0, 46.77)], age=r, ash=1)
        for q, al in ((-1, l), (1, r)):
            g.box(w, *sorted((c + q * 3.30, c + q * e)), 42.46, 46.01, 0, .20, faces='flr', c=.02, age=al, ash=1)
            g.box(w, *sorted((c + q * 2.30, c + q * 2.76)), 42.46, 46.01, 0, .12, faces='flr', c=.02, age=al, ash=1)
            if not lmlib.GROB:
                g.scheibe(w, c + q * (3.30 + e) / 2, 45.6, [(.17, .20), (.17, .25), (.08, .30), (0, .31)], 12, age=al, ash=0)
                g.box(w, *sorted((c + q * 3.42, c + q * (e - .12))), 45.6, 45.81, .20, .25, faces='flrb', age=al, ash=0)
            # liegende Volute neben dem Zifferblatt
            x = c + q * 2.10
            rolle(g, w, x, q, 42.10, .34, .0, .52, .74)
            if not lmlib.GROB:
                g.sweep('Stone', [(x + q * .30, 42.17), (x + q * .10, 42.51), (x - q * .42, 42.46), (x - q * .95, 41.91)][::q], [(.05, 0), (.05, .40), (-.05, .40), (-.05, 0)], w=w, plane='v', age=.74, ash=0)
        # Bogengesims über der Uhr
        t0 = math.radians(47)
        ra = 2.02 / math.sin(t0)
        B_ = [(c + ra * math.sin(t), 45.94 + ra * (math.cos(t) - math.cos(t0)) * 1.0) for t in np.linspace(-t0, t0, 17 if not lmlib.GROB else 7)]
        P = [(c - 2.30, 45.94)] + B_ + [(c + 2.30, 45.94)]
        g.sweep('Stone', P, [(y - 45.94, a) for a, y in reversed(UG)], w=w, plane='v', base=.12, age=DUNKEL, ash=0)
        X = np.array(P).T
        # Bandfläche für den Spruch zwischen Zifferblattring und Bogen
        if not lmlib.FLACH:
            S_ = np.linspace(c - 1.95, c + 1.95, 25)
            yu = UY + np.sqrt(np.maximum(0, 2.0 ** 2 - (S_ - c) ** 2))
            yo = np.interp(S_, X[0], X[1]) + .04
            g.between(w, S_, np.minimum(yu, yo), yo, .055, age=.66, ash=0)
        g.between(w, X[0], np.full(len(P), 46.66), np.maximum(X[1] + .75, 46.69), .10, age=.8, ash=0)
        uhr(g, w, c, SPRUCH[k])
        x_, z_ = w.xz(c, .04)                                # Konsole trägt den Scheitel des Bogens
        g.fig('dk_konsole', x_, 46.02, z_, w.yaw(c), .74)


# ---------------------------------------------------------------- Galerie, Kern und Eckpostamente
KH, KF = 4.30, 5.28                                          # Kern unter dem Glockengeschoss
S_G = 1.93                                                   # Säulenachsen des Glockengeschosses


def galerie(g):
    kern = Plan(KH, F=KF, vor=[(1.45, 2.41, .22)], dv=(.55, .22))
    zug(g, kern, [(.05, 46.76), (.05, 47.22), (0, 47.27), (0, 49.99), (.05, 50.05), (.14, 50.16), (.16, 50.22), (.16, 50.34), (.05, 50.63), (.05, 50.78), (0, 50.83)], DUNKEL + .02)
    zug(g, kern, [(0, 50.81), (0, 51.81), (.05, 51.86), (.11, 51.96), (.11, 52.07), (.0, 52.15)], DUNKEL + .02, x0=1.45)
    al = .84
    for k in range(4):
        e = 5.15
        w, c = W(k, 5.15, e), e
        schlitzbruestung(g, w, c - 1.98, c + 1.98, 46.76, 48.0, dep=.30, d=-.16, alt=al)
        for q in (-1, 1):
            schlitzbruestung(g, w, *sorted((c + q * 2.62, c + q * 3.36)), 46.76, 48.0, dep=.30, d=-.16, alt=al)
            pfeiler(g, w, c + q * 2.30, .62, 46.76, 48.24, dep=.52, d=-.14, alt=al)
            if not lmlib.GROB:
                g.scheibe(w, c + q * 2.30, 47.47, [(.17, .12), (.17, .15), (.12, .19), (0, .20)], 12, sq=(.8, 1.25), age=al, ash=0)
            x, z = w.xz(c + q * 2.30, -.14)
            kugel(g, (x, z), 48.42, .235, age=al, ash=0)
            x, z = w.xz(c + q * 2.92, .10)
            g.tube('Zink', [(x, 47.72, z), (x, 46.81, z)], .055, 7, **N0)
        # Dachhäuschen mit geschweifter Verdachung vor dem Kern
        wk, ck = W(k, KH, KH), KH
        o = Op(ck, .86, 48.46, 48.91, 'rect')
        g.box(wk, ck - .92, ck + .92, 47.95, 49.34, 0, .42, faces='flrt', age=al, ash=0)
        g.box(wk, o.a, o.b, o.y0, o.y1, .42, .425, 'TuerDunkel', faces='f', **N0)
        if not lmlib.GROB:
            g.sweep('Stone', o.contour(), [(.10, .42), (.10, .47), (0, .47), (0, .42)], w=wk, plane='v', closed=False, age=.7, ash=0)
            haube(g, wk, ck, 49.34, 2.05, 'schweif', rise=.34, dick=.22, aus=.60, age=al)
            g.scheibe(wk, ck, 49.38, [(.20, .42), (.20, .60), (.10, .66), (0, .66)], 12, age=al, ash=0)
        # Eckpostament: Brüstungsblock, Pfeiler mit Voluten, Vase
        a_ = neu(k, .86)
        wd, m = WD(k, 6.60, 1.4), 1.4
        g.sweep('Stone', [(m - 1.30, -1.5), (m - 1.30, -.16), (m - .74, -.16), (m - .74, 0), (m + .74, 0), (m + .74, -.16), (m + 1.30, -.16), (m + 1.30, -1.5)],
                [(.06, 46.76), (.06, 47.03), (0, 47.11), (0, 47.82), (.03, 47.85), (.10, 47.95), (.10, 48.14), (-.06, 48.24), (-.60, 48.25)], w=wd, age=a_, ash=0)
        g.poly('Stone', [wd.map(np.array(s), np.array(48.24), np.array(d)) for s, d in ((m - 1.28, -.2), (m + 1.28, -.2), (m + 1.28, -1.5), (m - 1.28, -1.5))], n=(0, 1, 0), age=.8, ash=0)
        b = .55
        g.sweep('Stone', [(m - b, -.10 - 2 * b), (m - b, -.10), (m + b, -.10), (m + b, -.10 - 2 * b)], [(.05, 48.20), (.05, 48.45), (0, 48.50), (0, 50.20), (.04, 50.24), (.14, 50.36), (.16, 50.42), (.16, 50.54), (-.02, 50.60)],
                w=wd, closed=True, age=a_, ash=0)
        g.poly('Stone', [wd.map(np.array(s), np.array(50.6), np.array(d)) for s, d in ((m - b, -.10), (m + b, -.10), (m + b, -.10 - 2 * b), (m - b, -.10 - 2 * b))], n=(0, 1, 0), age=.8, ash=0)
        if not lmlib.GROB:
            for q in (-1, 1):                                # Voluten an den Flanken
                x = m + q * b
                S_ = [(x + q * .05, 49.89), (x + q * .13, 49.61), (x + q * .12, 49.27), (x + q * .20, 48.95), (x + q * .42, 48.77)]
                g.sweep('Stone', S_ if q > 0 else S_[::-1], [(.07, -.95), (.07, -.24), (-.07, -.24), (-.07, -.95)], w=wd, plane='v', caps=True, age=a_, ash=0)
                rolle(g, wd, x + q * .34, q, 48.55, .30, -.95, -.22, a_)
                rolle(g, wd, x + q * .12, q, 49.75, .15, -.95, -.20, a_)
            g.box(wd, m - .30, m + .30, 48.68, 49.81, -.10, -.06, faces='flrtb', c=.02, age=a_, ash=0)
        vase(g, wd, m, -.10 - b, 50.55, 3.50, a_)
    g.poly('RoofMetal', [(x, 50.68, z) for x, z in Plan(3.6, F=4.4).ring()], n=(0, 1, 0), age=.7, ash=0)


# ---------------------------------------------------------------- Glockengeschoss
GH, GF, IH, IF = 3.85, 4.76, 2.95, 3.56                      # Außen- und Innenflucht


def glockengeschoss(g):
    A, I = Plan(GH, F=GF), Plan(IH, F=IF)
    ea, ei = A.e, I.e
    for k in range(4):
        w, c = W(k, GH, ea), ea
        o = Op(c, 2.46, 50.57, 57.2, 'arch', n=14)
        o.flach = False
        l, r = DUNKEL, neu(k, DUNKEL)
        g.panel(w, 0, 2 * ea, 52.10, 59.66, [o], age=DUNKEL, ash=1)
        g.sweep('Stone', o.contour(), [(0, 0), (0, -(GH - IH))], w=w, plane='v', age=.58, ash=1)
        bogenrahmen(g, w, c, o.y1, 1.23, .24, .12, .72, 52.14)
        x_, z_ = w.xz(c, .02)
        g.fig('dk_konsole', x_, o.top - .06, z_, w.yaw(c), 1.0)
        for q in (-1, 1):
            laubband(g, w, [(c + q * 1.58 * math.cos(a), o.y1 + 1.58 * math.sin(a) + .06) for a in np.linspace(.50, 1.25, 7)], .19, .02, .66)
            g.column((c + q * S_G, .28), .40, 52.15, 59.66, w=w, hb=.32, hc=.86, segs=18, trommel=1.6, age=DUNKEL - .04, ash=1)
        # Brüstung in der Öffnung, durchbrochen
        schlitzbruestung(g, w, c - 1.24, c + 1.24, 50.53, 52.10, dep=.36, d=.10, step=.50, alt=.80)
        for q in (-1, 1):
            a, b = sorted((c + q * 1.23, c + q * 1.48))
            g.box(w, a, b, 50.4, 52.15, -(GH - IH), KH - GH, faces='flr', age=.72, ash=0)
        # abgeschrägte Ecke mit Säule
        hd = (GH - ea) / Q2
        wd = WD(k, GF, hd)
        g.rect(wd, 0, 2 * hd, 52.10, 59.66, age=DUNKEL, ash=1)
        g.column((hd, .28), .40, 52.15, 59.66, w=wd, hb=.32, hc=.86, segs=18, trommel=1.6, age=DUNKEL - .04, ash=1)
        # Innenseiten: Laufrichtung umgekehrt, damit die Wand nach innen blickt
        wi = Wand(dreh([(ei, IH), (-ei, IH)], k))
        oi = Op(ei, 2.46, 50.57, 57.2, 'arch', n=14)
        oi.flach = False
        g.panel(wi, 0, 2 * ei, 50.48, 59.46, [oi], age=.55, ash=1)
        hi = (IH - ei) / Q2
        P = WD(k, IF, hi)
        a, b = P.xz(0), P.xz(2 * hi)
        g.rect(Wand([b, a]), 0, 2 * hi, 50.48, 59.46, age=.55, ash=1)
        if not lmlib.GROB:                                   # Geländer in der Öffnung
            for y in (52.63, 53.16):
                p, q = w.xz(c - 1.23, -.45), w.xz(c + 1.23, -.45)
                g.tube('Eisen', [(p[0], y, p[1]), (q[0], y, q[1])], .022, 5, **N0)
            for i in range(1, 6):
                p = w.xz(c - 1.23 + 2.46 * i / 6, -.45)
                g.tube('Eisen', [(p[0], 52.06, p[1]), (p[0], 53.16, p[1])], .014, 4, **N0)
        # Oberseite der Pfeiler zwischen Postament und Schaft
        q_ = Plan(KH, F=KF, vor=[(1.45, 2.41, .22)], dv=(.55, .22)).quart(k, 1.45)
        innen = dreh([(KH, 1.23), (IH, 1.23), (IH, ei), (ei, IH), (1.23, IH), (1.23, KH)], k)
        g.poly('Stone', [(x, 52.15, z) for x, z in q_ + innen], n=(0, 1, 0), age=.8, ash=0)
        # Rückseite der Postamente innen neben der Brüstung
    g.poly('Stone', [(x, 59.41, z) for x, z in I.ring()], n=(0, -1, 0), age=.4, ash=0)
    # Gebälk
    E = Plan(4.0, F=4.91, vor=[(1.43, 2.43, .52)], dv=(.54, .52))
    zug(g, E, [(0, 59.66), (0, 59.87), (.04, 59.90), (.04, 60.05), (.08, 60.11), (.08, 60.17), (0, 60.22), (0, 60.58), (.05, 60.62), (.05, 60.79), (.12, 60.83), (.14, 60.88), (.50, 60.91), (.52, 60.95), (.52, 61.08),
               (.58, 61.14), (.68, 61.24), (.70, 61.3)], .70, hell=False)
    zug(g, E, [(.70, 61.3), (.72, 61.3), (.72, 61.33), (0, 61.44)], .8, mat='RoofMetal', hell=False)
    deckel(g, E, 61.43, 'RoofMetal', .8)
    deckel(g, E, 59.66, 'Stone', .5, unten=True)
    zaehne(g, E, 60.65, 60.80, .05, .12, step=.19, br=.105)
    for k in range(4):                                       # Dreiecksgiebel
        w, c = W(k, 4.0, 4.0), 4.0
        b, y, h = 3.05, 61.24, 1.14
        g.poly('Stone', [w.map(np.array(s), np.array(v), np.array(.52)) for s, v in ((c - b, y), (c + b, y), (c, y + h))], age=.62, ash=0)
        P = [(c - b, y + .02), (c, y + h), (c + b, y + .02)]
        g.sweep('Stone', P, [(.24, .3), (.24, 1.12), (.18, 1.12), (.14, 1.04), (.06, 1.0), (.05, .64), (0, .58), (-.04, .52)], w=w, plane='v', base=.0, age=.78, ash=0)
        g.sweep('RoofMetal', P, [(.265, .3), (.265, 1.15), (.22, 1.155)], w=w, plane='v', age=.8, ash=0)
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            for q in (-1, 1):
                for i in range(11):
                    t = (i + 1) / 13
                    x = c + q * b * (1 - t)
                    yy = y + h * t - .14
                    g.box(w, x - .05, x + .05, yy, yy + .13, .52, .62, faces='flrb', age=.55, ash=0)
            g.scheibe(w, c, 60.39, [(.22, .0), (.20, .06), (0, .10)], 8, sq=(1.3, .8), age=.55, ash=0)
            g.grp = vor


# ---------------------------------------------------------------- Kuppel, Laterne, Obelisk
T8 = math.tan(math.pi / 8)


def achtflaechen(g, Y, Rr, mat, alt, ash=0, rippe=None):
    """achteckiger Körper aus der Erzeugenden (Y, Rr); Rr = Abstand der Flächen von der Achse"""
    Y, Rr = np.array(Y, float), np.array(Rr, float)
    bog = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Y), np.diff(Rr)))])
    ty, tr = np.gradient(Y, bog), np.gradient(Rr, bog)
    for i in range(8):
        a = math.pi / 4 * i
        n, t = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        U = np.stack([-Rr * T8, Rr * T8], 0)
        V = np.stack([n[0] * Rr + t[0] * U, np.broadcast_to(Y, U.shape), n[1] * Rr + t[1] * U], -1)
        N = np.stack([np.broadcast_to(n[0] * ty, U.shape), np.broadcast_to(-tr, U.shape), np.broadcast_to(n[1] * ty, U.shape)], -1)
        g.grid(mat, V, N, np.stack([U, np.broadcast_to(bog, U.shape)], -1), age=alt, ash=ash)
        if rippe:                                            # Rippe auf der Kante im Uhrzeigersinn neben Fläche i
            b, dick = rippe
            a2 = a + math.pi / 8
            n, t = np.array([math.sin(a2), math.cos(a2)]), np.array([math.cos(a2), -math.sin(a2)])
            Re = Rr / math.cos(math.pi / 8)
            Q_ = [(-b, -.12), (-b, dick), (b, dick), (b, -.12)]
            for (u0, d0), (u1, d1), m in ((Q_[0], Q_[1], -1), (Q_[1], Q_[2], 0), (Q_[2], Q_[3], 1)):
                f = np.array([[d0], [d1]])
                R2, Y2 = Re + f * ty, Y + f * -tr
                u = np.array([[u0], [u1]]) * np.ones_like(R2)
                V = np.stack([n[0] * R2 + t[0] * u, Y2, n[1] * R2 + t[1] * u], -1)
                N = np.broadcast_to(np.array([t[0] * m, 0, t[1] * m]), V.shape) if m else np.stack([np.broadcast_to(n[0] * ty, R2.shape), np.broadcast_to(-tr, R2.shape), np.broadcast_to(n[1] * ty, R2.shape)], -1)
                g.grid(mat, V, N, np.stack([u + f * abs(m), np.broadcast_to(bog, u.shape)], -1), age=alt - .06, ash=0)


def kuppel(g):
    A = Plan(4.40, F=4.66)
    zug(g, A, [(0, 61.3), (0, 62.52), (.05, 62.58), (.12, 62.73), (.13, 62.77), (.13, 62.92), (-.05, 63.02)], DUNKEL, hell=False)
    deckel(g, A, 63.01)
    al = DUNKEL
    for k in range(4):
        wd, m = WD(k, 5.32, .5), .5
        b = .46
        g.sweep('Stone', [(m - b, -2 * b), (m - b, 0), (m + b, 0), (m + b, -2 * b)], [(.0, 61.3), (0, 62.52), (.05, 62.58), (.12, 62.73), (.13, 62.92), (.02, 63.0), (.02, 63.32), (-.06, 63.48), (-.06, 64.05), (.0, 64.14), (0, 64.30), (-.14, 64.68)],
                w=wd, closed=True, age=al, ash=0)
        vierkant(g, wd, m, -b, [(.30, 64.46), (.20, 64.80), (.155, 64.95), (.20, 65.02), (.28, 65.12), (.42, 65.28), (.45, 65.31), (.45, 65.40), (.40, 65.43), (.20, 65.52), (.17, 65.60), (.20, 65.65), (.17, 65.74), (.10, 66.20),
                                (.065, 66.46), (.09, 66.50), (.08, 66.55), (.03, 66.58)], al)
        g.lathe('Stone', wd.xz(m, -b), [(.03, 66.54), (.085, 66.62), (.085, 66.70), (0, 66.80)], 9, age=al, ash=0)
        # Lüftungsauge mit Steinring am Kuppelfuß
        w, c = W(k, 4.28, 2.0), 2.0
        if not lmlib.GROB:
            g.sweep('Stone', [(c + .50 * math.cos(t), 63.78 + .50 * math.sin(t)) for t in np.linspace(math.pi + .5, -.5, 15)], [(.08, -.5), (.08, .06), (-.10, .06), (-.10, -.4)], w=w, plane='v', age=al, ash=0)
            g.scheibe(w, c, 63.73, [(.40, -.06), (.40, .02), (.27, .02), (.25, -.06)], 16, age=al, ash=0)
            g.scheibe(w, c, 63.73, [(.26, -.05), (0, -.05)], 14, 'TuerDunkel', **N0)
    t = np.linspace(0, math.radians(64), 11 if not lmlib.GROB else 5)
    y, r = 62.98 + 4.86 * np.sin(t), 4.30 * np.cos(t)
    achtflaechen(g, y, r, 'Stone', al - .04, 1, rippe=(.20, .11))


def laterne(g):
    A = Plan(1.48, F=1.72, vor=(), dv=(.36, .10))
    al = .74
    zug(g, A, [(.30, 67.1), (.30, 67.51), (.24, 67.60), (.20, 67.78), (.10, 67.89), (.10, 68.14), (.03, 68.23), (0, 68.25)], al, hell=False)
    zug(g, A, [(0, 70.12), (.05, 70.15), (.05, 70.24), (.02, 70.28), (.02, 70.42), (.08, 70.48), (.11, 70.53), (.32, 70.58), (.35, 70.62), (.35, 70.76), (.41, 70.84), (.47, 70.95), (.48, 70.99), (-.05, 71.12)], al, hell=False)
    deckel(g, Plan(1.45, F=1.70), 71.11, alt=.8)
    P = A.quart(0)
    for k in range(4):
        w, c = W(k, 1.48, A.e), A.e
        o = Op(c, .60, 68.70, 69.78, 'oval')
        g.panel(w, 0, 2 * c, 68.18, 70.14, [o], age=al, ash=0)
        q = [p for p in dreh([(A.e, 1.48)] + A.ecke() + [(1.48, A.e)], k)]
        g.sweep('Stone', q, [(0, 68.18), (0, 70.14)], age=al, ash=0)
        if lmlib.FLACH:
            continue
        ov = [(c + .30 * math.sin(t), 69.3 + .47 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
        g.scheibe(w, c, 69.3, [(.46, 0), (.46, .06), (.41, .10), (.35, .10), (.30, .04), (.30, -.22)], 20, sq=(1.0, 1.36), age=al - .1, ash=0)
        g.scheibe(w, c, 69.3, [(.32, -.2), (0, -.2)], 16, 'TuerDunkel', sq=(1.0, 1.5), **N0)
        if not lmlib.GROB:
            for i in range(9):
                y = 68.81 + i * .098
                g.box(w, c - .28, c + .28, y, y + .03, -.18, -.08, 'Eisen', faces='ftb', **N0)
            schlussstein(g, w, c, 69.84, 70.14, .26, .18, d=.16, alt=al)
        (x, z), = dreh([(1.33, 1.33)], k)
        P = [(.34, 71.30), (.34, 71.25), (.27, 71.36), (.16, 71.59), (.12, 71.85), (.15, 71.96)] + [(.30 * math.sin(a), 72.35 - .30 * math.cos(a)) for a in np.linspace(.5, 2.7, 8)] + [(.10, 72.63), (.17, 72.69), (.15, 72.75), (.11, 72.81), (.05, 73.28), (.02, 73.51), (0, 73.55)]
        g.lathe('Stone', (x, z), P, 12, age=.78, ash=0)


def obelisk(g):
    al = .72
    achtflaechen(g, [70.9, 71.40], [1.54, 1.54], 'Stone', al, 0)
    achtflaechen(g, [71.40, 71.46], [1.54, 1.46], 'Stone', al, 0)
    achtflaechen(g, np.linspace(71.46, 81.30, 3), np.linspace(1.44, .67, 3), 'Stone', al, 1, rippe=None if lmlib.GROB else (.09, .035))
    r = .67 / math.cos(math.pi / 8)
    P = [(r * math.sin(a), r * math.cos(a)) for a in math.pi / 8 + np.arange(8) * math.pi / 4]
    g.sweep('Stone', P, [(0, 81.26), (.05, 81.30), (.05, 81.40), (.02, 81.46), (.05, 81.66), (.12, 81.82), (.20, 81.92), (.21, 81.96), (.21, 82.02), (-.03, 82.30), (-.03, 82.68), (-.08, 82.74), (-.22, 82.86), (-.34, 83.06), (-.38, 83.24)], closed=True, age=al, ash=0)
    # vergoldete Kugel mit Äquatorwulst, dunkles Kreuz mit goldener Strahlensonne
    g.lathe('BlechDunkel', (0, 0), [(.34, 83.10), (.33, 83.22), (.40, 83.30), (.40, 83.36), (.34, 83.40), (.38, 83.56), (.42, 83.62)], 12, age=.7, ash=0)
    R_, m = .84, 84.36
    K = [(R_ * math.sin(a), m - R_ * math.cos(a)) for a in np.linspace(.42, math.pi / 2 - .05, 9)] + [(.885, m - .035), (.895, m), (.885, m + .035)] + [(R_ * math.sin(a), m - R_ * math.cos(a)) for a in np.linspace(math.pi / 2 + .05, math.pi - .25, 9)]
    g.lathe('Gold', (0, 0), K, 32, **N0)
    w, E = Wand([(0, -1.0), (0, 1.0)]), dict(age=0, ash=0)     # Kreuzebene längs der Westfront
    r2 = Wand([(0, 1.0), (0, -1.0)])
    M = 'Eisen'
    for a, y0, y1 in ((.27, 85.16, 85.24), (.20, 85.24, 85.40), (.28, 85.40, 85.52), (.17, 85.52, 85.60)):
        g.box(w, 1 - a, 1 + a, y0, y1, -a, a, M, faces='flrtb', **E)
    y, b = 87.26, .105
    g.box(w, 1 - b, 1 + b, 85.56, y + .62, -.07, .07, M, faces='flrtb', **E)
    g.box(w, 1 - .52, 1 + .52, y - b, y + b, -.07, .07, M, faces='flrtb', **E)
    if lmlib.GROB:
        return
    for s, v, qx, qy in ((1 - .56, y, -1, 0), (1 + .56, y, 1, 0), (1, y + .66, 0, 1)):       # Kleeblattenden
        for dx, dy, f in ((qx * .10, qy * .10, .15), (qy * .15, qx * .15, .12), (-qy * .15, -qx * .15, .12)):
            for W_ in (w, r2):
                g.scheibe(W_, s + dx if W_ is w else 2 - s - dx, v + dy, [(f, 0), (f, .07), (f * .7, .08), (0, .08)], 10, M, **E)
    for W_ in (w, r2):
        g.scheibe(W_, 1, y, [(.21, .07), (.21, .10), (.16, .13), (.12, .10), (.07, .10), (.05, .13), (0, .14)], 16, 'Gold', **N0)
        for i in range(16):
            a = math.pi * i / 8
            f, k, q = .46 if i % 2 == 0 else .33, math.cos(a), math.sin(a)
            g.sweep('Gold', [(1 + .16 * k, y + .16 * q), (1 + f * k, y + f * q)], [(.030, .07), (0, .11), (-.030, .07)], w=W_, plane='v', **N0)



def bau():
    g = Geo()
    unterbau(g)
    schallgeschoss(g)
    uhrgeschoss(g)
    galerie(g)
    glockengeschoss(g)
    kuppel(g)
    laterne(g)
    obelisk(g)
    kollision(g)
    return g


def strahler():
    """Nachtfotos (2010, 2013) zeigen den ganzen Turm warm angestrahlt: Fluter auf den Dächern ringsum, dazu gedachte Kränze vor
    den oberen Geschossen für die steil nach oben gerichteten Strahler"""
    L = []
    for a in range(0, 360, 45):
        c, s = math.cos(math.radians(a + 22.5)), math.sin(math.radians(a + 22.5))
        L += [((c * r, y, s * r), w) for r, y, w in ((21, 17.0, 3600.0), (8.6, 29.6, 380.0), (10.5, 46.0, 1200.0), (9.0, 59.0, 900.0), (6.0, 68.5, 420.0), (4.5, 78.0, 160.0))]
    return L


def kollision(g):
    for h, y0, y1 in ((6.2, 18.0, 28.2), (5.6, 28.2, 46.0), (4.3, 46.0, 61.0), (3.6, 61.0, 66.0), (1.5, 66.0, 83.0)):
        kasten_(g, -h, -h, h, h, y0, y1)


_a = lambda kam, ziel, *k: ansicht((kam[0] - 27.6, kam[1], kam[2]), (ziel[0] - 27.6, ziel[1], ziel[2]), *k)
ANSICHTEN = {
    'west': _a((-55, 1.7, 14), (0, 42, 0), 60, (230, 35)), 'uhr': _a((-17, 45, 20), (0, 43, 0), 50, (220, 35)), 'glocken': _a((17, 60, 24), (0, 56, 0), 46, (200, 35)),
    'spitze': _a((-22, 74, 22), (0, 74, 0), 52, (220, 35)), 'koenige': _a((-19, 24, 8), (-4, 27, 0), 60, (240, 35)),
}
