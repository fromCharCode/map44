"""Kesselsdorfer Straße 60 und 62: symmetrische Zeile aus gelbem Klinker mit rotem Mansarddach und zwei Abschnitten mit vollem viertem Geschoss.

Belege: zwei Fotos bei Wikimedia Commons (nur angesehen), gemeinsam eingemessen über Grundriss, Gelände und die Dachkante aus DOM1 (1,2 und 0,9 px Restfehler bei 1.280 px Breite); Orthophotos 2009 bis 2025 und DOM1
für Dach, Schornsteine, Gauben und Hofseite. Keine Ladennamen und keine Inschriften.
"""
import math

import numpy as np

from fotos22 import kellerfenster
from gohliser18 import rauten
from haus import UP, bogen, e, flaeche, kiste, oeffnung, rahmen, st
from kessel import schornstein
from kessel33 import Plan, absatz, baenke, dach, kranz, laden, podest, tief_fenster, umriss, verdach, wange
from kessel57 import ring
from nachbarn import fallrohre
from platz import dachfenster

W, K, Z, Q, P_ = "Sandstein", "Klinkergelb", "Ziegeldach", "Werkstein", "PutzHell"


def zahnfries(h, s, f, y, hoch=0.62, x0=0.0, x1=None):
    """Kranz aus roten und gelben Klinkern unter dem Steingesims (Oberkante y): zwei Zahnreihen und ein rotes Band"""
    x1 = math.dist(*f) if x1 is None else x1
    if s == 2:
        h.pilaster(s, *f, [(x0, x1, y - hoch, y - 0.06)], "Klinkerrot", 0.012)
        return
    h.pilaster(s, *f, [(x0, x1, y - 0.07, y), (x0, x1, y - hoch * 0.55, y - hoch * 0.42)], K, 0.10)
    h.pilaster(s, *f, [(x0, x1, y - hoch, y - hoch + 0.09)], "Klinkerrot", 0.035)
    if s:
        h.pilaster(s, *f, [(x0, x1, y - hoch * 0.42, y - 0.07), (x0, x1, y - hoch + 0.09, y - hoch * 0.55)], "Klinkerrot", 0.02)
        return
    k = max(1, round((x1 - x0) / 0.27))
    w = (x1 - x0) / k
    for u, o in ((y - hoch * 0.42, y - 0.07), (y - hoch + 0.09, y - hoch * 0.55)):
        h.pilaster(s, *f, [(x0, x1, u, o)], "KlinkerDunkel", 0.012)
        h.pilaster(s, *f, [(x0 + w * (i + 0.25), x0 + w * (i + 0.75), u, o) for i in range(k)], K, 0.075)


def ziegelstreifen(h, s, f, y, vor_=0.42, hoch=0.34):
    """Schmales Ziegeldach auf dem Gesims vor einem vollen Dachgeschoss"""
    n, R, L = h.netze[s], rahmen(h, f), math.dist(*f)
    flaeche(n, Z, [R.p(0.0, y + 0.04, -vor_), R.p(L, y + 0.04, -vor_), R.p(L, y + hoch, 0.0), R.p(0.0, y + hoch, 0.0)], st(0.45, 1.0), UP)
    if s < 2:
        for x, vz in ((0.0, -1), (L, 1)):
            flaeche(n, "Blechgrau", [R.p(x, y, -vor_), R.p(x, y + 0.04, -vor_), R.p(x, y + hoch, 0.0), R.p(x, y, 0.0)], st(0.42, 0.0), R.u * vz)
        kiste(n, "Blechgrau", R, 0.0, L, y + hoch - 0.04, y + hoch + 0.05, -0.05, 0.0)


def pultdach(h, s, f, vor, H, r, kn, m, stoff="Blechgrau"):
    """Seitliche Dreiecke zwischen dem flachen Dach einer Vorlage und der Walmfläche dahinter"""
    n, R, L = h.netze[s], rahmen(h, f), math.dist(*f)
    a = H + r * vor
    t = vor + (a - kn) / (m - r)
    for x, vz in ((0.0, -1), (L, 1)):
        flaeche(n, stoff, [R.p(x, kn - 0.05, vor), R.p(x, a + 0.02, vor), R.p(x, a + r * (t - vor) + 0.02, t)], st(0.5, 0.0), R.u * vz)


def schneefang(h, s, f, x0, x1, t, y):
    """Schneefanggitter auf der Dachfläche"""
    if s:
        return
    n, R = h.netze[s], rahmen(h, f)
    for o in (0.10, 0.28):
        n.rohr("Rinne", [R.p(x0, y + o, t), R.p(x1, y + o, t)], 0.014, 4, enden=False)
    k = round((x1 - x0) / 0.30)
    for i in range(k + 1):
        x = x0 + (x1 - x0) * i / k
        n.rohr("Rinne", [R.p(x, y - 0.04, t), R.p(x, y + 0.29, t)], 0.010, 3, enden=False)


def kessel60(h):
    """Kesselsdorfer Straße 60 und 62: zwei gespiegelte Häuser aus gelbem Klinker, Erdgeschoss aus Sandstein, Rautenfries, Zahnkranz, rotes Mansarddach mit Doppelgauben, je fünf Achsen mit vollem viertem Geschoss.
    Belegt: Straßenfront, Westgiebel, Läden an beiden Enden, Portale, Gesimse, Gauben, Dachform, Schornsteine, Achsen und heller Putz der Hofseite.
    ANNAHME: Ostgiebel wie Westgiebel, Bögen über allen Doppelfenstern des zweiten Obergeschosses, Fenstermaße und Treppenhausfenster der Hofseite, Lage der Hofgauben auf 0,5 m"""
    T, F, HM = 11.22, "Fenstergruen", 14.12
    sw, so = (-2711.78, 790.76), (-2668.74, 782.60)
    H = Plan(sw, so)
    L, D, vs, vw, vo = H.L, 13.6, 0.12, 0.60, 0.40
    c = L / 2 - 0.10                              # Spiegelachse
    a0, a1, b0, b1 = c - 14.70, c - 2.98, c + 2.98, c + 14.70
    y0, y1 = 5.24, 8.64
    P = [H(*w) for w in ((0, 0), (a0, 0), (a0, -vs), (a1, -vs), (a1, 0), (b0, 0), (b0, -vs), (b1, -vs), (b1, 0), (L, 0), (L, y0), (L + vo, y0), (L + vo, y1), (L, y1), (L, D), (0, D), (0, y1), (-vw, y1), (-vw, y0), (0, y0))]
    umriss(h, P)
    S1, S2, S3, S4, S5 = [P[0], P[1]], [P[2], P[3]], [P[4], P[5]], [P[6], P[7]], [P[8], P[9]]
    O1, O2, O3, N = [P[9], P[10]], [P[11], P[12]], [P[13], P[14]], [P[14], P[15]]
    W1, W2, W3 = [P[15], P[16]], [P[17], P[18]], [P[19], P[0]]
    kn, m, hf = 13.42, 0.60, 17.55
    y_ = (hf - kn) / m
    hp = kn + m * 6.0
    Pw, Po = H((a0 + a1) / 2, 6.0), H((b0 + b1) / 2, 6.0)
    dach(h, (P[0], P[9], P[14], P[15]), (H(6.6, y_), H(L - 6.6, y_)), kn, hf, [(S2, vs, HM, Pw, hp), (S4, vs, HM, Po, hp)])
    mw, rs, Hv = (hf - kn) / 6.6, 0.16, 13.98
    for f, vor, q in ((W2, vw, lambda t, y: H(t - vw, y)), (O2, vo, lambda t, y: H(L + vo - t, y))):       # flache Dächer der Seitenvorlagen bis zur Walmfläche
        t = vor + (Hv + rs * vor - kn) / (mw - rs)
        u, o = (y1, y0) if f is W2 else (y0, y1)
        V = [(q(0.0, u), Hv), (q(0.0, o), Hv), (q(t, o), Hv + rs * t), (q(t, u), Hv + rs * t)]
        h.haupt["roof"] += [float(w) for i in (1, 2) for (x, z), y in (V[0], V[i], V[i + 1]) for w in (x, y, z)]
    A = dict(sockel=1.38, sockelstoff="Quaderstein", stein=W, rahmen=F, tuer="Tuergruen", teilung="T", b=0.95, oben=T, baender=[(1.38, 0.10, 0.07), (4.10, 0.30, 0.14)], reihen=[
        dict(y=0.90, stoff=Q, br=0.86, fh=1.83, gw=0.15), dict(y=4.12, stoff=K, br=0.86, fh=1.80, gw=0.15), dict(y=7.40, stoff=K, br=0.85, fh=1.80, gw=0.15)])
    B = {**A, "oben": HM - 0.05, "steilbis": False, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.36, fh=1.54, gw=0.15, fenster=dict(b=0.90, teilung="einfach"))]}

    def paar(x):
        """Doppelfenster, im zweiten Obergeschoss unter gemeinsamem flachem Bogen"""
        return e(x, doppel=True, b=0.73, je={2: dict(art="loch", doppel=False, o=bogen(x, 1.68, 9.76, 8.25, 0.30), bau=tief_fenster(0.14, F, "kreuz"))})
    w1, w2, dd = c - 20.35, c - 18.45, c - 15.95
    x3 = (w1 - 0.48, w2 + 0.48)
    leer = {0: dict(art="-")}
    h.front(*S1, {**A, "steilbis": (-1.2, a0), "achsen": [e(w1, je=leer), e(w2, je={0: laden(*x3, 0.72, 3.60, (x3[1] - 0.92, x3[1]), 0.24, "Fensterweiss", 0.26, stoff=Q, brust="Quaderstein")}), paar(dd)]})
    fuenf = [c - 13.0 + 2.125 * i for i in range(5)]
    tor = {0: dict(art="tuer", b=1.34, ab=0.45, bis=3.58)}
    block = lambda xs, a: [e(x - a, je=tor if i == 2 else {}) for i, x in enumerate(xs)]                               # noqa: E731
    h.front(*S2, {**B, "achsen": block(fuenf, a0)})
    h.front(*S3, {**A, "steilbis": (0.0, b0 - a1), "achsen": [paar(c - 1.66 - a1), paar(c + 1.66 - a1)]})
    h.front(*S4, {**B, "achsen": block([2 * c - x for x in fuenf[::-1]], b0)})
    g_, g2, g1 = (2 * c - x - b1 for x in (dd, w2, w1))
    x4 = (g2 - 0.48, g1 + 0.48)
    h.front(*S5, {**A, "steilbis": (0.0, L - b1 + 1.2), "achsen": [paar(g_), e(g2, je={0: laden(*x4, 0.95, 3.60, (x4[0], x4[0] + 0.92), 0.24, "Fensterrot", 0.26, stoff=Q, brust=Q)}), e(g1, je=leer)]})
    schmal = [e(1.70, b=0.72, je={0: dict(b=0.52)})]
    h.front(*O1, {**A, "steilbis": (-1.2, y0), "achsen": []})
    h.front(*O2, {**B, "achsen": schmal})
    h.front(*O3, {**A, "steilbis": (0.0, D - y1 + 1.2), "achsen": []})
    xn = [1.4, 4.0, 6.8, 9.7, 12.0, 14.3, 16.5, 18.7, 20.6]
    hof = [e(L / 2 + vz * x, b=1.60 if x == 9.7 else 1.02, teilung="drei" if x == 9.7 else "T", je={0: dict(art="tuer", b=1.2, ab=0.10, bis=2.5)} if x == 9.7 else {}) for vz in (-1, 1) for x in xn]
    h.front(*N, {**A, "sockelstoff": "Sockelstein", "baender": [], "reihen": [dict(r, stoff=P_, gewaende=None, leibung=P_) for r in A["reihen"]], "achsen": sorted(hof, key=lambda a: a["x"])})
    h.front(*W1, {**A, "steilbis": (-1.2, D - y1), "achsen": []})
    h.front(*W2, {**B, "achsen": schmal})
    h.front(*W3, {**A, "steilbis": (0.0, y0 + 1.2), "achsen": []})

    def oben(h, s):
        n = h.netze[s]
        h.traufgesims(s, [P[-1], *P[:-1], P[-1]], T, W, vor_=0.42, hoch=0.30)
        for f in (S1, S2, S3, S4, S5, O1, O2, O3, W1, W2, W3):
            zahnfries(h, s, f, T - 0.28)
            rauten(h, s, f, 0.06, math.dist(*f) - 0.06, 7.30, 0.62)
        for f, vor, Hk in ((S2, vs, HM), (S4, vs, HM), (W2, vw, Hv), (O2, vo, Hv)):
            kranz(h, s, f, Hk - 0.03, 0.40, 0.24, tief=vor + 0.2)
            zahnfries(h, s, f, Hk - 0.26, 0.40)
            ziegelstreifen(h, s, f, T)
        r = (hp - HM) / 6.0
        for f, PP in ((S2, Pw), (S4, Po)):
            wange(h, s, f, K, T, HM, vs, r, kn, m)
            absatz(h, s, f, vs, HM, PP, hp, kn, Z)
        for f, vor in ((W2, vw), (O2, vo)):
            wange(h, s, f, K, T, Hv, vor, rs, kn, mw)
            pultdach(h, s, f, vor, Hv, rs, kn, mw, K)
        # Doppelfenster: gemeinsamer Bogen, Mittelpfosten aus Stein, im Erdgeschoss Gesims
        for f, xs in ((S1, (dd,)), (S3, (c - 1.66 - a1, c + 1.66 - a1)), (S5, (g_,))):
            R = rahmen(h, f)
            for x in xs:
                ring(h, s, f, x, 0.83, 1.00, 9.76, 0.30, 0.47, W, 0.05)
                ring(h, s, f, x, 1.00, 1.16, 9.76, 0.47, 0.62, "Klinkerrot", 0.035)
                h.pilaster(s, *f, [(x - 0.99, x - 0.84, 8.25, 9.76), (x + 0.84, x + 0.99, 8.25, 9.76)], W, 0.05)
                h.pilaster(s, *f, [(x + vz * 1.06 - 0.12, x + vz * 1.06 + 0.12, 9.58, 9.76) for vz in (-1, 1)], W, 0.08)
                if s < 2:
                    kiste(n, W, R, x - 0.12, x + 0.12, 8.25, 10.02, -0.04, 0.13)
            baenke(h, s, f, xs, 8.25, 1.02)
            verdach(h, s, f, xs, 3.76, 1.06)
        # Verdachungen des ersten Obergeschosses, an den Enden je eine gemeinsame, über den Portalen ein Dreieck
        for f, xs in ((S2, [x - a0 for x in fuenf]), (S4, [2 * c - x - b0 for x in fuenf[::-1]])):
            verdach(h, s, f, [x for i, x in enumerate(xs) if i != 2], 6.92, 0.76)
            verdach(h, s, f, (xs[2],), 6.92, 0.86, "dreieck", giebel=0.36)
            x, R = xs[2], rahmen(h, f)
            h.pilaster(s, *f, [(x - 1.00, x - 0.69, 0.45, 3.62), (x + 0.69, x + 1.00, 0.45, 3.62)], W, 0.10)        # Portal
            h.pilaster(s, *f, [(x - 1.04, x + 1.04, 3.62, 4.06)], W, 0.12)
            h.pilaster(s, *f, [(x - 1.22, x + 1.22, 4.06, 4.24)], W, 0.30)
            h.pilaster(s, *f, [(x - 0.62, x + 0.62, 4.44, 4.86)], W, 0.10)
            podest(h, s, f, x - 0.95, x + 0.95, 0.44, 3, tief=0.75)
            for vz in (-1, 1):                    # Gesimsstücke der Mitte auf Konsolen
                h.pilaster(s, *f, [(x + vz * 1.05 - 0.12, x + vz * 1.05 + 0.12, HM - 0.62, HM - 0.26)], W, 0.24)
        for f, a_, b_ in ((S1, w1, w2), (S5, g2, g1)):
            verdach(h, s, f, ((a_ + b_) / 2,), 6.92, (b_ - a_) / 2 + 0.72)
            fuss, R, tx = h.grund(*f), rahmen(h, f), (x3[1] - 0.92, x3[1]) if f is S1 else (x4[0], x4[0] + 0.92)
            for i in range(2):
                kiste(n, "Sockelstein", R, tx[0] - 0.1, tx[1] + 0.1, fuss - 0.4, 0.24 - i * (0.24 - fuss) / 2, -0.30 * (i + 1), 0.0)
        # Gauben
        g = dict(b=1.46, h=1.34, tief=1.8, stoff=Z, stein=W, giebel=False, rahmen=F, doppel=True, kopf=0.14, gesims=True, teilung="T")
        for f, xs in ((S1, ((w1 + w2) / 2, dd - 0.10)), (S3, (c - 1.72 - a1, c + 1.72 - a1)), (S5, (g_ + 0.10, (g1 + g2) / 2))):
            for x in xs:
                h.gaube(s, *f, x, T + 0.42, t=0.05, **g)
        for x in (1.8, 4.3, 6.2, 11.9, 15.2, 18.9):
            for vz in (-1, 1):
                h.gaube(s, *N, L / 2 + vz * x, T + 0.45, 0.92, 1.25, t=0.05, tief=1.8, stoff=Z, stein=P_, giebel=False, rahmen=F, kopf=0.12, teilung="T")
        dachfenster(h, s, S1, kn, m, [(5.6, 3.0)], b=0.8, hoch=1.0)
        dachfenster(h, s, S3, kn, m, [(1.4, 3.0), (4.5, 3.0)], b=0.8, hoch=1.0)
        dachfenster(h, s, S5, kn, m, [(0.9, 3.0)], b=0.8, hoch=1.0)
        for f in (S2, S4):
            dachfenster(h, s, f, HM, r, [(5.35, 2.4), (6.35, 2.4)], b=0.7, hoch=1.0)
            schneefang(h, s, f, 0.5, 11.2, 0.45, HM + r * 0.45)
        schneefang(h, s, S1, 1.4, 6.6, 1.35, kn + m * 1.35)
        schneefang(h, s, S3, 0.3, 5.6, 1.35, kn + m * 1.35)
        schneefang(h, s, S5, 0.4, 5.6, 1.35, kn + m * 1.35)
        R = rahmen(h, S3)                         # Brandwand als heller Streifen im Dach
        for (p, a_), (q, b_) in (((1.25, kn + m * 1.25), (y_, hf)), ((y_, hf), (D - 1.2, kn + m * 1.2))):
            flaeche(n, "Blechgrau", [R.p(2.85, a_ + 0.06, p), R.p(3.10, a_ + 0.06, p), R.p(3.10, b_ + 0.06, q), R.p(2.85, b_ + 0.06, q)], st(0.5, 0.0), UP)
        for x, y, o, b in ((14.4, 6.3, 19.0, 0.95), (28.8, 6.3, 19.0, 0.95), (2.3, 6.0, 19.1, 0.85), (41.3, 6.0, 19.1, 0.85), (10.2, 10.4, 18.3, 0.62), (15.7, 10.0, 18.3, 0.62), (27.6, 10.1, 18.3, 0.62), (34.6, 10.1, 18.3, 0.62)):
            schornstein(h, s, [P[0], P[9]], x, y, 14.6, o, b, b * 0.8, "Klinkerrot")
        kellerfenster(h, s, W2, (1.55,), 0.35, 0.50, 0.40)
        for f, xs in ((S2, (2.0, 8.0, 10.2)), (S3, (1.3, 4.6)), (S4, (1.4, 3.6, 9.8))):
            kellerfenster(h, s, f, xs, 0.45, 0.70, 0.42)
        fallrohre(h, s, S1, (a0 - 0.12,), T)
        fallrohre(h, s, S3, (0.12, b0 - a1 - 0.12), T)
        fallrohre(h, s, S5, (0.12,), T)
        fallrohre(h, s, N, (0.2, L / 2, L - 0.2), T)
    return dict(traufe=T, dach=Z, mansardstoff=Z, giebelstoff=K, dachloch=[(S2, 0.0, a1 - a0, 0.0), (S4, 0.0, b1 - b0, 0.0), (W2, 0.0, y1 - y0, 0.0), (O2, 0.0, y1 - y0, 0.0)], rueckreihen=(0.9, 4.12, 7.40), zutaten=[oben])


K60 = {"JZXX": (["JZXX", "FWk8"], "408_5654", kessel60)}
