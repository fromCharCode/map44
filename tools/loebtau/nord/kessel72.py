"""Kesselsdorfer Straße 72: symmetrisches Mietshaus mit Läden, zwei Eckrisaliten mit Kastenerkern und rotem Mansarddach.

Belege: ein Foto bei Wikimedia Commons (nur angesehen), eingemessen über Grundriss, Gelände und die Dachkante aus DOM1 (1,2 px Restfehler bei 1.280 px Breite); Orthophotos 2009 bis 2025 und DOM1 für Dach, Gauben
und Hofseite. Keine Ladennamen.
"""
import math

import numpy as np

from fotos22 import kellerfenster
from haus import R0, UP, e, flaeche, gitter, kiste, leibung, oeffnung, prisma, rahmen, scheibe, st, wand
from kessel import schornstein
from kessel33 import Plan, laden, nische, umriss, verdach
from nachbarn import fallrohre
from platz import konsole

W, Z = "Sandstein", "Ziegeldach"


class Mansarde:
    """Mansarddach mit einheitlichem Querschnitt: steile Fläche von der Traufe T bis zur Tiefe k, darüber die Neigung m (Höhe kn über der Wandflucht)"""

    def __init__(self, T, kn, m, steil=2.7):
        self.T, self.kn, self.m, self.steil = T, kn, m, steil
        self.k = (kn - T) / (steil - m)
        self.yk = T + steil * self.k
        self.flaechen = []

    def y(self, t):
        return self.kn + self.m * t

    def vorsprung(self, H, a, b, vor):
        """Vorlage vor einer Wand: H(u, t) Ort längs und nach innen ab ihrer Vorderkante, von a bis b, Tiefe vor. Eigenes Walmdach bis zur Kehle mit dem Hauptdach"""
        k, w, c = self.k, (b - a) / 2, (a + b) / 2
        F, yk, yw = self.flaechen, self.yk, self.y(w)
        F.append([(H(a, 0), self.T), (H(b, 0), self.T), (H(b - k, k), yk), (H(a + k, k), yk)])
        F.append([(H(a + k, k), yk), (H(b - k, k), yk), (H(c, w), yw)])
        for r, q in ((a, 1), (b, -1)):
            F.append([(H(r, 0), self.T), (H(r + q * k, k), yk), (H(r + q * k, k + vor), yk), (H(r, vor), self.T)])
            F.append([(H(r + q * k, k), yk), (H(c, w), yw), (H(c, w + vor), yw), (H(r + q * k, k + vor), yk)])

    def setzen(self, h):
        h.haupt["roof"] = [float(w) for V in self.flaechen for i in range(1, len(V) - 1) for (x, z), y in (V[0], V[i], V[i + 1]) for w in (x, y, z)]
        h.haupt["gables"] = []


def bogengaube(h, s, f, x, y, b=0.76, hoch=1.62, t=0.25, tief=2.0, stein=W, wange=Z, rahmen_="Fensterweiss", stich=0.34, ueber=0.10, teilung="T"):
    """Gaube mit rundbogigem Kopf: y Brüstung, Blechdach als flache Tonne"""
    n, R, w = h.netze[s], rahmen(h, f), b / 2 + 0.2
    o = y + hoch + 0.08
    h.gaube(s, *f, x, y, b, hoch, t=t, tief=tief, stoff=wange, stein=stein, giebel=False, rahmen=rahmen_, kopf=0.08, teilung=teilung)
    k = (10, 6, 3)[s]
    P = [(x + (w + ueber) * math.cos(math.pi - math.pi * i / k), o - 0.05 + stich * math.sin(math.pi * i / k)) for i in range(k + 1)]
    flaeche(n, stein, [R.p(a, q, t - 0.03) for a, q in P], st(0.45, 0.0), R.a)
    for (a, p), (c, q) in zip(P, P[1:]):
        flaeche(n, "Blechgrau", [R.p(a, p + 0.05, t - 0.20), R.p(c, q + 0.05, t - 0.20), R.p(c, q + 0.05, t + tief), R.p(a, p + 0.05, t + tief)], st(0.5, 1.0), UP + R.u * ((a + c) / 2 - x))
        if s < 2:
            flaeche(n, stein, [R.p(a, p - 0.06, t - 0.18), R.p(c, q - 0.06, t - 0.18), R.p(c, q + 0.05, t - 0.18), R.p(a, p + 0.05, t - 0.18)], st(0.5, 0.0), R.a)
            flaeche(n, stein, [R.p(a, p - 0.06, t - 0.18), R.p(c, q - 0.06, t - 0.18), R.p(c, q - 0.06, t), R.p(a, p - 0.06, t)], st(0.38, 0.0), -UP)


def schweif(h, s, f, x, halb, y, hoch, stoff, vor_=0.0):
    """Geschweifter Giebel über einem Fenster: glatte Fläche, gebogenes Gesims und angedeutetes Relief; vor_: Abstand der Fläche vor der Front"""
    n, R, k = h.netze[s], rahmen(h, f), (18, 10, 6)[s]
    g = lambda u: hoch * (0.5 + 0.5 * math.cos(math.pi * min(1.0, abs(u) ** 1.15)))                                     # noqa: E731
    P = [(x + halb * (2 * i / k - 1), y + g(2 * i / k - 1)) for i in range(k + 1)]
    prisma(n, stoff, R, P[::-1], -vor_ - 0.03, 0.0)
    for (a, p), (c, q) in zip(P, P[1:]):
        o = [(a, p - 0.02), (c, q - 0.02), (c, q + 0.13), (a, p + 0.13)]
        prisma(n, W, R, o, -vor_ - 0.15, 0.0)
    if s == 0:
        r = hoch * 0.52
        for w in np.linspace(0.30, math.pi - 0.30, 7):
            n.rohr(W, [R.p(x + b * r * math.cos(w + v_), y + 0.05 + b * r * math.sin(w + v_), -vor_ - 0.05) for b, v_ in ((0.25, 0.0), (0.60, 0.12), (1.0, -0.08))], 0.04, 4, enden=False)


def kastenerker(h, s, f, x, b, t, y0, y1, fenster, stoff, rahmen_="Fensterweiss"):
    """Rechteckiger Erker über zwei Geschosse: Brüstung mit Füllung, Pilaster, Gurtgesims mit geschweiftem Giebel, oben Austritt mit Gitter. fenster: [(Breite, Sohle, Sturz)]"""
    n, R = h.netze[s], rahmen(h, f)
    lo = [oeffnung(x, w, u, o) for w, u, o in fenster]
    wand(n, stoff, R, [(x - b / 2, y0), (x + b / 2, y0)], [(x - b / 2, y1), (x + b / 2, y1)], lo, st(0.45, 0.0), -t)
    for vz in (-1, 1):
        flaeche(n, stoff, [R.p(x + vz * b / 2, y, w) for y, w in ((y0, 0.0), (y0, -t), (y1, -t), (y1, 0.0))], st(0.42, 0.0), R.u * vz)
    flaeche(n, W, [R.p(x - b / 2, y0, 0.0), R.p(x + b / 2, y0, 0.0), R.p(x + b / 2, y0, -t), R.p(x - b / 2, y0, -t)], st(0.35, 0.0), -UP)
    F = R0(R, -t)
    for i, o in enumerate(lo):
        if s < 2:
            leibung(n, W, F, o, 0.12, st(0.38, 0.0, 0.8))
        scheibe(n, F, o, s, rahmen_, (i, round(x, 1), h.ort[0]), "drei", tief=0.12 if s < 2 else -0.003)
    if s == 2:
        kiste(n, W, R, x - b / 2 - 0.1, x + b / 2 + 0.1, y1 - 0.2, y1, -t - 0.2, 0.0)
        return
    for w, u, o in fenster:                       # Fensterrahmen in Stein
        for a, c, p, q in ((x - w / 2 - 0.17, x - w / 2, u, o), (x + w / 2, x + w / 2 + 0.17, u, o), (x - w / 2 - 0.24, x + w / 2 + 0.24, o, o + 0.20)):
            kiste(n, W, R, a, c, p, q, -t - 0.05, -t)
        kiste(n, W, R, x - w / 2 - 0.24, x + w / 2 + 0.24, u - 0.12, u, -t - 0.10, -t)
    kiste(n, W, R, x - b / 2 - 0.14, x + b / 2 + 0.14, y0 - 0.02, y0 + 0.12, -t - 0.14, 0.0)                              # Fußgesims
    kiste(n, W, R, x - b / 2 - 0.10, x + b / 2 + 0.10, 5.42, 5.56, -t - 0.12, 0.0)                                        # Bank über der Brüstung
    for a in (x - b / 2 + 0.24, x + b / 2 - 0.24):
        kiste(n, W, R, a - 0.16, a + 0.16, y0 + 0.12, 5.42, -t - 0.06, -t)
        for p, q in ((5.56, 7.72), (9.05, 11.10)):
            kiste(n, stoff, R, a - 0.15, a + 0.15, p, q, -t - 0.07, -t)
            kiste(n, W, R, a - 0.19, a + 0.19, q - 0.16, q, -t - 0.11, -t)
    if s == 0:                                    # Balusterreihe als Relief
        for i in range(9):
            a = x - 0.72 + 0.18 * i
            n.rohr(W, [R.p(a + 0.07 * math.cos(w), 5.07 + 0.27 * math.sin(w), -t - 0.015) for w in np.linspace(0, 2 * math.pi, 9)], 0.022, 4, enden=False)
    kiste(n, W, R, x - b / 2 - 0.16, x + b / 2 + 0.16, 7.94, 8.12, -t - 0.18, 0.0)                                        # Gurtgesims mit Schweifgiebel
    schweif(h, s, f, x, b / 2 + 0.05, 8.12, 0.86, stoff, t)
    for y, a in ((y1 - 0.42, 0.06), (y1 - 0.24, 0.16), (y1 - 0.10, 0.26)):
        kiste(n, W, R, x - b / 2 - a, x + b / 2 + a, y, y + (0.18 if a < 0.2 else 0.12), -t - a, 0.0)
    flaeche(n, "Blechgrau", [R.p(x - b / 2 - 0.26, y1 + 0.03, 0.4), R.p(x + b / 2 + 0.26, y1 + 0.03, 0.4), R.p(x + b / 2 + 0.26, y1 + 0.03, -t - 0.26), R.p(x - b / 2 - 0.26, y1 + 0.03, -t - 0.26)], st(0.5, 0.0), UP)
    gitter(n, R, x - b / 2 - 0.05, x + b / 2 + 0.05, y1 + 0.03, t + 0.12, "Gittergrau", s, 0.92)
    for a in (x - b / 2 + 0.34, x + b / 2 - 0.34):
        konsole(n, R, a, y0 - 0.02, t, s, b=0.32, hoch=0.42)


def kessel72(h):
    """Kesselsdorfer Straße 72: heller Putzbau mit Sandstein, symmetrische Front mit zwei Eckrisaliten, Kastenerkern mit Schweifgiebel und Austritt, rotem Mansarddach und breitem Dachhaus über der Mitte, Läden im Erdgeschoss.
    Belegt: Süd- und Ostfront, Läden, Erker, Dachform, Gauben, Schornstein. Das Foto zeigt den Zustand vor der Erneuerung, die Luftbilder ab 2018 zeigen helle Wände, neue Ziegel und graue Gaubendächer.
    ANNAHME: Westfront spiegelbildlich zur Ostfront, Lage der Fenster in den Seitenvorlagen und auf der Hofseite, weiße Fenster, genauer Putzton"""
    T, K, F, G = 11.75, "Putzcreme", "Fensterweiss", "Ladengrau"
    sw, so = (-2869.36, 814.90), (-2848.99, 814.90)
    H = Plan(sw, so)
    L, D, yR, xi, xe = H.L, 19.26, 1.07, 4.54, 15.88
    p0, p1, vs, xn, vn = 11.80, 15.88, 0.45, 11.72, 0.93
    P = [H(*w) for w in ((0, 0), (xi, 0), (xi, yR), (xe, yR), (xe, 0), (L, 0), (L, p0), (L + vs, p0), (L + vs, p1), (L, p1), (L, D + vn), (xn, D + vn), (xn, D), (0, D), (0, p1), (-vs, p1), (-vs, p0), (0, p0))]
    umriss(h, P)
    SW, SM, SO = [P[0], P[1]], [P[2], P[3]], [P[4], P[5]]
    O1, O2, O3 = [P[5], P[6]], [P[7], P[8]], [P[9], P[10]]
    NO, NW = [P[10], P[11]], [P[12], P[13]]
    W1, W2, W3 = [P[13], P[14]], [P[15], P[16]], [P[17], P[0]]
    # Dach: gemeinsame Oberfläche ab der Flucht der Risalite, in der Mitte springt nur die Traufe zurück
    M = Mansarde(T, 13.93, 0.575)
    k, yk = M.k, M.yk
    hf = M.y(D / 2)
    f0, f1 = (H(D / 2, D / 2), hf), (H(L - D / 2, D / 2), hf)
    s_ = (M.kn - T + M.m * yR) / (M.steil - M.m)  # Tiefe des Knicks hinter der zurückliegenden Traufe
    q = yR + s_
    a, b, c_, d_ = (H(k, k), yk), (H(L - k, k), yk), (H(L - k, D - k), yk), (H(k, D - k), yk)
    i0, i1, e0, e1 = (H(xi - k, k), yk), (H(xi - s_, q), M.y(q)), (H(xe + k, k), yk), (H(xe + s_, q), M.y(q))
    M.flaechen += [[a, i0, i1, f0], [i1, e1, f1, f0], [e1, e0, b, f1], [b, c_, f1], [c_, d_, f0, f1], [d_, a, f0],
                   [(P[0], T), (P[1], T), i0, a], [(P[1], T), (P[2], T), i1, i0], [(P[2], T), (P[3], T), e1, i1], [(P[3], T), (P[4], T), e0, e1], [(P[4], T), (P[5], T), b, e0],
                   [(H(L, 0), T), (H(L, D), T), c_, b], [(H(L, D), T), (H(0, D), T), d_, c_], [(H(0, D), T), (H(0, 0), T), a, d_]]
    M.vorsprung(lambda u, t: H(L - u, D + vn - t), 0.0, L - xn, vn)
    M.vorsprung(lambda u, t: H(L + vs - t, u), p0, p1, vs)
    M.vorsprung(lambda u, t: H(-vs + t, D - u), D - p1, D - p0, vs)
    M.setzen(h)
    LM = xe - xi
    m = LM / 2
    A = dict(sockel=0.70, sockelstoff="Sockelstein", stein=W, rahmen=F, tuer="Holzbraun", teilung="T", b=0.78, oben=T, baender=[(4.36, 0.26, 0.12)], reihen=[
        dict(y=0.75, stoff=K, br=0.98, fh=1.82, gw=0.16), dict(y=4.62, stoff=K, br=0.89, fh=1.75, gw=0.15), dict(y=8.10, stoff=K, br=0.89, fh=1.81, gw=0.15)])
    ohne = {0: dict(art="-")}
    og = {g: dict(o=oeffnung(m, 1.28, u, o), teilung="drei") for g, u, o in ((1, 4.72, 7.26), (2, 8.20, 10.80))}
    ecke = lambda x, tuer: [e(x, je={0: laden(x - 1.26, x + 1.26, 0.90, 2.95, tuer, 0.55, G, 0.34, stoff=K, brust="Sockelstein"), 1: dict(art="-"), 2: dict(art="-")})]       # noqa: E731
    h.front(*SW, {**A, "achsen": ecke(2.27, (2.93, 3.53))})
    h.front(*SM, {**A, "achsen": [
        e(m - 4.67, je=ohne), e(m - 2.75, je={0: laden(0.26, 3.86, 0.66, 3.52, rahmen_=G, stoff=K, teilung="drei")}),
        e(m, je={0: dict(art="loch", o=oeffnung(m, 2.0, 0.22, 3.85), bau=nische(1.0, 1.05, 0.24, 3.55, "Holzbraun", "hoch", K)), **og}),
        e(m + 2.75, je={0: laden(LM - 3.86, LM - 0.26, 0.66, 3.52, rahmen_=G, stoff=K, teilung="drei")}), e(m + 4.67, je=ohne)]})
    h.front(*SO, {**A, "achsen": ecke(2.22, (0.96, 1.56))})
    seite = lambda x: [e(x(3.9), je={0: dict(b=1.15)}), e(x(7.2)), e(x(9.2), b=0.50), e(x(11.0), je={1: dict(o=oeffnung(x(11.0), 0.80, 4.70, 7.26))})]                          # noqa: E731
    h.front(*O1, {**A, "achsen": seite(lambda x: x)})
    h.front(*O2, {**A, "achsen": [e((p1 - p0) / 2, b=1.05)]})
    h.front(*O3, {**A, "achsen": [e(1.95)]})
    h.front(*NO, {**A, "achsen": [e(2.55), e(5.95)]})
    h.front(*NW, {**A, "achsen": [e(1.6), e(3.9, je={0: dict(art="tuer", b=1.15, ab=0.10, bis=2.75)}), e(6.1), e(9.1)]})
    h.front(*W1, {**A, "achsen": [e(1.45)]})
    h.front(*W2, {**A, "achsen": [e((p1 - p0) / 2, b=1.05)]})
    h.front(*W3, {**A, "achsen": seite(lambda x: p0 - x)[::-1]})

    def oben(h, s):
        h.traufgesims(s, [P[-1], *P[:-1], P[-1]], T, W, vor_=0.36, hoch=0.44, ende=0.20)
        # breites Dachhaus über der Mitte, etwas hinter der Flucht
        n, R, t = h.netze[s], rahmen(h, SM), 0.26
        x0, x1, HH, y0 = m - 3.42, m + 3.42, 14.86, T + 0.45
        lo = [oeffnung(m + v_ * w, 0.56, 12.50, 13.98) for v_ in (-1, 1) for w in (0.94, 1.93)]
        wand(n, K, R, [(x0, y0), (x1, y0)], [(x0, HH), (x1, HH)], lo, st(0.45, 0.0), t)
        for i, o in enumerate(lo):
            if s < 2:
                leibung(n, W, R0(R, t), o, 0.12, st(0.38, 0.0, 0.8))
            scheibe(n, R0(R, t), o, s, F, (i, 14, h.ort[0]), "T", tief=0.12 if s < 2 else -0.003)
        flaeche(n, Z, [R.p(x0 + 0.17, T, 0.0), R.p(x1 - 0.17, T, 0.0), R.p(x1 - 0.17, T + 0.72, 0.267), R.p(x0 + 0.17, T + 0.72, 0.267)], st(0.42, 1.0), R.a)      # Ziegelstreifen unter dem Dachhaus
        if s < 2:
            for v_ in (-1, 1):
                a_, b_ = sorted((m + v_ * 0.52, m + v_ * 2.35))
                for u0, u1, w0, w1 in ((a_, b_, 13.98, 14.14), (a_, b_, 12.36, 12.50), (a_, a_ + 0.14, 12.50, 13.98), (b_ - 0.14, b_, 12.50, 13.98), (m + v_ * 1.435 - 0.21, m + v_ * 1.435 + 0.21, 12.50, 13.98)):
                    kiste(n, W, R, u0, u1, w0, w1, t - 0.05, t)
                a_, b_ = sorted((m + v_ * 2.62, m + v_ * 3.22))
                kiste(n, K, R, a_, b_, 12.45, 14.45, t - 0.05, t)
            kiste(n, W, R, x0 - 0.12, x1 + 0.12, HH - 0.28, HH - 0.10, t - 0.16, t)
            kiste(n, W, R, x0 - 0.22, x1 + 0.22, HH - 0.12, HH + 0.0, t - 0.32, t)
            kiste(n, "Rinne", R, x0 - 0.22, x1 + 0.22, HH - 0.02, HH + 0.09, t - 0.44, t - 0.31)
        tp, hp = 3.45, 16.52                      # Spitze des Dreiecks
        r = (hp - HH - 0.10) / (tp - t)
        ya = HH + 0.10 - r * 0.32
        flaeche(n, Z, [R.p(x0 - 0.22, ya, t - 0.32), R.p(x1 + 0.22, ya, t - 0.32), R.p(m, hp, tp)], st(0.42, 1.0), UP)
        for x, vz in ((x0, -1), (x1, 1)):
            flaeche(n, Z, [R.p(x + vz * 0.0, y0, t), R.p(x, HH + 0.06, t), R.p(m, hp - 0.02, tp), R.p(m, hp - 1.6, tp)], st(0.42, 1.0), R.u * vz)
            if s < 2:
                flaeche(n, Z, [R.p(x + vz * 0.22, ya, t - 0.32), R.p(m, hp, tp), R.p(m, hp - 0.1, tp), R.p(x + vz * 0.22, ya - 0.1, t - 0.32)], st(0.38, 0.0), R.u * vz)
        for x in (0.10, LM - 0.10):
            bogengaube(h, s, SM, x + (0.02 if x < 1 else -0.02), 12.52, b=0.72, hoch=1.50, t=0.18)
        # Erker mit Austritt und Gaubentür
        for f, x in ((SW, 2.27), (SO, 2.22)):
            kastenerker(h, s, f, x, 2.74, 0.48, 4.62, 11.80, [(1.42, 5.69, 7.46), (1.42, 9.27, 11.06)], K, F)
            bogengaube(h, s, f, x, 12.06, b=0.80, hoch=1.95, t=0.02, tief=2.4, stich=0.42)
        for f, xs in ((O1, (3.7, 7.15, 10.55)), (O2, (2.04,)), (O3, (1.75,)), (W3, (p0 - 10.55, p0 - 7.15, p0 - 3.7)), (W2, (2.04,)), (W1, (1.65,))):
            for x in xs:
                bogengaube(h, s, f, x, 12.45, b=0.78, hoch=1.55, t=0.12)
        for f, xs in ((NO, (3.05, 5.65)), (NW, (5.5, 8.85))):
            for x in xs:
                h.gaube(s, *f, x, 12.50, 0.95, 1.32, t=0.16, tief=1.9, stoff=Z, stein=K, giebel=False, rahmen=F, kopf=0.2, teilung="T")
        for x in (0.95, 2.55):
            h.gaube(s, *NW, x, 12.50, 1.10, 1.32, t=0.16, tief=1.9, stoff=Z, stein=K, giebel=False, rahmen=F, kopf=0.2, teilung="T")
        # Austritte der Mittelachse, seitliche Balkone
        for y in (4.72, 8.20):
            if s < 2:
                kiste(n, W, R, m - 0.86, m + 0.86, y - 0.16, y, -0.16, 0.0)
            gitter(n, R, m - 0.84, m + 0.84, y, 0.22, "Gittergrau", s, 1.0)
        for f, x in ((O1, 11.0), (W3, p0 - 11.0)):
            u, w = (x - 1.30, x + 0.78) if f is O1 else (x - 0.78, x + 1.30)
            Q = rahmen(h, f)
            kiste(n, W, Q, u, w, 4.50, 4.68, -0.72, 0.0)
            gitter(n, Q, u, w, 4.68, 0.72, "Gittergrau", s, 0.95)
            if s < 2:
                for a_ in (u + 0.3, w - 0.3):
                    konsole(n, Q, a_, 4.50, 0.55, s, b=0.26, hoch=0.5)
        for f, xs in ((SM, (m - 4.67, m - 2.75, m + 2.75, m + 4.67)), (O1, (3.9, 7.2)), (W3, (p0 - 3.9, p0 - 7.2))):
            for y in (7.26, 10.80):
                verdach(h, s, f, xs, y + 0.15, 0.62) if f is not SM or y > 9 else None
        if s < 2:                                 # flache Lisenen neben den Fenstern der Mitte, Kämpferplatten der Risalite
            h.pilaster(s, *SM, [(x - 0.17, x + 0.17, 4.70, T - 0.45) for x in (m - 1.55, m + 1.55)], K, 0.05)
            for f in (SW, SO):
                Lf = math.dist(*f)
                h.pilaster(s, *f, [(x - 0.20, x + 0.20, 3.75, 4.20) for x in (0.32, Lf - 0.32)], W, 0.10)
                h.pilaster(s, *f, [(x - 0.24, x + 0.24, 4.70, T - 0.45) for x in (0.30, Lf - 0.30)], K, 0.05)
        kellerfenster(h, s, O1, (4.0, 7.2), 0.02, 1.0, 0.55)
        kellerfenster(h, s, W3, (p0 - 7.2, p0 - 4.0), 0.02, 1.0, 0.55)
        kellerfenster(h, s, SM, (1.2, 2.9, LM - 2.9, LM - 1.2), 0.10, 0.60, 0.30)
        for f, xs in ((SW, (2.93, 3.53)), (SO, (0.96, 1.56))):                            # zwei Stufen vor den Ladentüren
            fuss, Q = h.grund(*f), rahmen(h, f)
            for i in range(3):
                kiste(n, "Sockelstein", Q, xs[0] - 0.15, xs[1] + 0.15, fuss - 0.4, 0.55 - i * (0.55 - fuss) / 3, -0.28 * (i + 1), 0.0)
        kiste(n, "Sockelstein", R, m - 0.98, m + 0.98, h.grund(*SM) - 0.4, 0.20, -0.30, 0.98)
        schornstein(h, s, SM, 11.3 - xi, 9.7 - yR, 18.4, 20.7, 0.75, 0.75, "PutzHell")
        fallrohre(h, s, SM, (0.12, LM - 0.12), T)
        fallrohre(h, s, NW, (0.14, 11.55), T)
    return dict(traufe=T, dach=Z, mansarde=False, flachstoff=Z, rueckreihen=(0.75, 4.62, 8.10), dachloch=[(SM, m - 3.25, m + 3.25, 0.45)], zutaten=[oben])


K72 = {"EK97": (["EK97"], "408_5654", kessel72)}
