"""Schillergarten am Blauen Wunder: Fachwerkhaus mit Mittelgiebel, Querflügel zur Elbe, Balkonflügel, Veranda, Torbau und Hofhalle.

Aufruf: python pl_schiller.py. Umriss aus LoD2, Firste und Traufen aus DOM1, Fassaden nach Fotos (Straßenseite und Elbseite).
u läuft an der Straßenfront von der Platzseite zur Elbe, w von der Straße in den Hof.
"""
import os

import numpy as np

from bau import UP, dreh, gelaender, schrift, st, zwischen
from haus import Ort, ZIEL, dachflaeche, f, fassade, gaube, holzwerk, schreibe, spitze, sprossenwand, walmdach
from lib import Netz, kasten_profil

NULL = (5490.0, -160.0)
O = Ort((5481.7, -135.0), (5505.2, -152.5), NULL)
P, H = "PutzCreme", "Braunholz"
E, Q = O.p(1, 0, 0) - O.p(0, 0, 0), O.p(0, 1, 0) - O.p(0, 0, 0)
UA, UB, WB = 3.0, 30.0, 7.8                              # Haupthaus: Platzgiebel, Elbseite, Hofseite
SO, GU, TR = -0.45, 3.30, 6.75                           # Sockel, Schwelle des Fachwerks, Traufe
FI, WM, UE = 11.8, 3.9, 0.9                              # First, Firstlinie, Überstand
ST = (FI - TR) / (WM + UE)
QU, QF, QH = 26.4, 12.0, 3.9                             # Querflügel: Firstlinie, First, halbe Breite an der Traufe
MU, MF, MH = 12.0, 11.0, 3.7                             # Mittelgiebel zur Straße
HU, HF, HH = 16.4, 11.8, 3.6                             # Hofgiebel


def boden(u):
    """Straße fällt zur Elbe"""
    return float(np.interp(u, [-8, 1, 13, 25, 34, 40], [-0.7, -1.05, -1.8, -2.6, -2.75, -3.2]))


def fen(x, yb, w=0.95, h=1.70, **k):
    return f(x, yb, w, h, **dict(dict(gewaende=None, senk=(0.5,), quer=0.70, tiefe=0.10), **k))


def stein(x, yb, w=1.0, h=1.9, **k):
    return f(x, yb, w, h, **dict(dict(senk=(0.5,), quer=0.70, breit=0.20), **k))


def zwerchdach(n, u, first, h, w0, w1, wl, stufe, tief=None):
    """Dach eines Quergiebels: vorn bei w0 mit Krüppelwalm wl, hinten bis zum Schnitt mit dem Hauptdach bei w1"""
    s = (first - TR) / h
    r = 1 if w1 > w0 else -1
    wr = WM - r * (FI - min(first, FI)) / ST              # Treffpunkt des Quergiebelfirsts mit dem Hauptdach
    tr = WM - r * (WM + UE)                               # Traufe des Hauptdachs
    for z in (-1, 1):
        p = [O.p(u + z * h, w0, TR)]
        if wl:
            p += [O.p(u + z * wl / s, w0, first - wl), O.p(u, w0 + r * wl / 1.5, first)]
        else:
            p += [O.p(u, w0, first)]
        p += [O.p(u, wr, first)]
        p += [O.p(u + z * h, tr, TR)] if tief is None or z != tief else [O.p(u + z * h, wr, TR)]
        dachflaeche(n, "Schiefer", p, dick=0.13)
    if wl:
        dachflaeche(n, "Schiefer", [O.p(u - wl / s, w0, first - wl), O.p(u + wl / s, w0, first - wl), O.p(u, w0 + r * wl / 1.5, first)], dick=0.13)
        if stufe < 2:
            n.stab("Zink", O.p(u - wl / s - 0.1, w0 - r * 0.05, first - wl), O.p(u + wl / s + 0.1, w0 - r * 0.05, first - wl), kasten_profil(0.12, 0.10), UP)
        spitze(n, O.p(u, w0 + r * wl / 1.5, first), 2.3, stufe)


def ortgang(n, u, first, h, w, wl, stufe):
    """Bogenbinder unter dem Dachüberstand eines Giebels"""
    if stufe == 2:
        return
    s = (first - TR) / h
    ho = lambda x: min(first - wl, first - s * abs(x)) - 0.28          # noqa: E731
    xs = np.linspace(-h + 0.35, h - 0.35, 13 if stufe == 0 else 7)
    n.zug(H, [O.p(u + x, w, ho(x) - 0.55 - 0.30 * abs(np.sin(x / h * np.pi))) for x in xs], kasten_profil(0.16, 0.14), Q, enden=False)
    for z in (-1, 1):
        for x in (h * 0.36, h * 0.72):
            n.stab(H, O.p(u + z * x, w, ho(x) + 0.1), O.p(u + z * x, w, ho(x) - 0.85), kasten_profil(0.12, 0.12), Q, enden=False)
    n.stab(H, O.p(u - h * 0.46, w, first - s * h * 0.46 - 0.45), O.p(u + h * 0.46, w, first - s * h * 0.46 - 0.45), kasten_profil(0.14, 0.14), Q, enden=False)


def giebelwand(R, x, first, h, y0, links, rechts):
    """Oberkante einer Wand mit Quergiebel um x"""
    s = (first - TR) / h
    a = lambda t: first - 0.13 - s * abs(t - x)          # noqa: E731
    return [(links, max(y0, a(links))), (x, a(x)), (rechts, max(y0, a(rechts)))]


def strasse(n, stufe):
    R, L = O.wand((UB, 0), (UA, 0))
    X = lambda u: UB - u          # noqa: E731
    unten = lambda a: [(0, a), (L, a)]          # noqa: E731
    # Sockel aus Bruchstein, unten der Straße nach
    n.vieleck("Bruchstein", [R.p(0, boden(UB) - 0.8, -0.12), R.p(L, boden(UA) - 0.8, -0.12), R.p(L, SO, -0.12), R.p(0, SO, -0.12)], st(0.55), None, R.a)
    if stufe < 2:
        n.quader("Werkstein", R.p(L / 2, SO, -0.06), (L + 0.1, 0.16, 0.20), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        n.quader("Werkstein", R.p(L / 2, 0.42, -0.02), (L, 0.12, 0.07), R.u, UP, st(0.35, 0.0), ohne=("-z",))
    eg = [stein(X(6.0), 0.75, 1.0, 1.95), stein(X(11.3), 0.55, 0.75, 2.1), stein(X(12.3), 0.55, 0.75, 2.1), stein(X(18.9), 0.75, 0.85), stein(X(21.2), 0.75, 0.85), stein(X(26.0), 0.55, 0.62, 2.0), stein(X(26.85), 0.55, 0.62, 2.0)]
    fassade(n, P, R, unten(SO), unten(GU), eg, stufe, st(0.25, 0.0), 1)
    og = [fen(X(5.6), 4.35, 0.62), fen(X(6.3), 4.35, 0.62), fen(X(11.6), 3.75, 0.72, 2.1), fen(X(12.4), 3.75, 0.72, 2.1), fen(X(18.8), 4.35, 0.8), fen(X(21.2), 4.35, 0.8), stein(X(15.9), 3.55, 1.25, 2.6, art="bogen", senk=(0.35, 0.65), quer=0.55)]
    fassade(n, P, R, unten(GU), unten(TR), og, stufe, st(0.2, 0.0), 4)
    # Giebelfelder über der Traufe
    for u, first, h, fe in ((MU, MF, MH, [fen(X(MU), 7.75, 0.75, 1.5)]), (QU, QF, QH, [fen(X(QU) - 0.45, 7.75, 0.7, 1.5), fen(X(QU) + 0.45, 7.75, 0.7, 1.5)])):
        s = (first - TR) / h
        a, b = X(u) - min(h, UB - u), X(u) + h
        fassade(n, P, R, [(a, TR), (b, TR)], [(a, max(TR, first - 0.13 - s * (X(u) - a))), (X(u), first - 0.13), (b, TR)], fe, stufe, st(0.2, 0.0), 6)
        zf = lambda x: first - 0.35 - s * abs(x - X(u))          # noqa: B023,E731
        c = X(u)
        pf = [(c + d, TR, zf(c + d)) for d in ((-2.2, -1.1, 1.1, 2.2) if u == QU else (-2.0, -0.85, 0.85, 2.0))]
        holzwerk(n, R, pf, [(a + 0.2, b - 0.2, TR + 0.05), (c - 2.3, c + 2.3, 7.6), (c - 1.5, c + 1.5, 9.4)], [(c - 2.0, TR + 0.1, c - 0.9, 8.7, 0.1), (c + 2.0, TR + 0.1, c + 0.9, 8.7, -0.1)], stufe)
        ortgang(n, u, first, h, -1.15, 1.3 if u == QU else 1.1, stufe)
    # Fachwerk des Obergeschosses
    pf = [(x, GU, TR) for x in (0.09, 1.5, 6.0, 7.2, 8.2, 9.35, 10.6, 12.0, 12.95, 15.35, 16.8, 17.3, 18.95, 20.2, 21.8, 22.8, 23.3, 25.0, L - 0.09)]
    rg = [(0, L, GU + 0.08), (0, 13.2, 4.15), (15.2, L, 4.15), (0, 13.2, 6.15), (15.2, L, 6.15)]
    sb = [(6.0, 6.1, 7.2, 4.2, 0.12), (9.4, 6.1, 10.5, 4.2, 0.12), (15.5, 6.1, 16.7, 4.2, 0.14), (20.1, 6.1, 19.0, 4.2, -0.14), (26.8, 6.1, 25.2, 4.2, -0.14), (21.9, 4.2, 22.7, 6.1, 0.1)]
    holzwerk(n, R, pf, rg, sb, stufe)
    # Balkon am Mittelgiebel auf Steinkonsolen
    b0, b1 = X(MU) - 1.7, X(MU) + 1.7
    n.quader(H, R.p(X(MU), GU + 0.02, -0.65), (3.4, 0.22, 1.3), R.u, UP, st(0.5, 0.0))
    if stufe < 2:
        for x in (b0 + 0.35, b1 - 0.35):
            n.quader("Werkstein", R.p(x, GU - 0.35, -0.42), (0.34, 0.52, 0.84), R.u, UP, st(0.5, 0.0), ohne=("-z",))
            n.quader("Werkstein", R.p(x, GU - 0.80, -0.22), (0.30, 0.40, 0.44), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        gelaender(n, H, [R.p(b0 + 0.05, GU + 0.13, 0), R.p(b0 + 0.05, GU + 0.13, -1.24), R.p(b1 - 0.05, GU + 0.13, -1.24), R.p(b1 - 0.05, GU + 0.13, 0)], 0.95, 1.1, 0.16, stufe, (1.0,), 0.035)
    # Erker am Querflügel
    c, t = X(QU), 0.95
    R1 = [R.p(c - 1.55, 0, -0.0), R.p(c - 1.25, 0, -t), R.p(c + 1.25, 0, -t), R.p(c + 1.55, 0, 0)]
    for p, q in zip(R1[:-1], R1[1:]):
        r, l = zwischen(p[[0, 2]], q[[0, 2]])
        m = 2 if l > 2 else 1
        fassade(n, P, r, [(0, GU + 0.1), (l, GU + 0.1)], [(0, TR - 0.15), (l, TR - 0.15)], [fen(l * (i + 0.5) / m, 4.4, 0.95 if m == 2 else 0.6, 1.7) for i in range(m)], stufe, st(0.2, 0.0), 8)
        holzwerk(n, r, [(0.07, GU, TR - 0.1), (l - 0.07, GU, TR - 0.1)] + ([(l / 2, GU, TR - 0.1)] if m == 2 else []), [(0, l, GU + 0.15), (0, l, 4.25), (0, l, 6.25)], [], stufe, 0.15)
    n.vieleck("Schiefer", [R.p(c - 1.75, TR - 0.15, 0.1), R.p(c - 1.4, TR - 0.18, -t - 0.2), R.p(c + 1.4, TR - 0.18, -t - 0.2), R.p(c + 1.75, TR - 0.15, 0.1)], st(0.4), None, UP)
    n.vieleck("Schiefer", [R.p(c - 1.4, TR - 0.18, -t - 0.2), R.p(c + 1.4, TR - 0.18, -t - 0.2), R.p(c + 1.2, TR + 0.45, 0.0), R.p(c - 1.2, TR + 0.45, 0.0)][:4], st(0.4))
    n.quader(H, R.p(c, GU + 0.0, -t / 2), (2.7, 0.2, t + 0.05), R.u, UP, st(0.5, 0.0))
    for x in (c - 0.95, c + 0.95):
        n.quader("Werkstein", R.p(x, GU - 0.40, -0.36), (0.36, 0.60, 0.72), R.u, UP, st(0.5, 0.0), ohne=("-z",))
    # Hauseingang mit Steinportal, tiefer als das Erdgeschoss
    x, y0 = X(16.4), boden(16.4) + 0.12
    if stufe < 2:
        n.quader("Werkstein", R.p(x, (y0 + 2.75) / 2, -0.10), (2.0, 2.75 - y0, 0.24), R.u, UP, st(0.4, 0.0), ohne=("-z", "-y"))
    n.vieleck("Fensterbraun" if stufe < 2 else H, [R.p(x - 0.62, y0, -0.235), R.p(x + 0.62, y0, -0.235), R.p(x + 0.62, y0 + 2.45, -0.235), R.p(x - 0.62, y0 + 2.45, -0.235)], st(0.4, 0.0), None, R.a)
    n.vieleck("GlasHaus", [R.p(x - 0.62, y0 + 2.6, -0.235), R.p(x + 0.62, y0 + 2.6, -0.235), R.p(x + 0.62, 2.3, -0.235), R.p(x - 0.62, 2.3, -0.235)], (1, 0, 0.5, 1), None, R.a)
    if stufe == 0:
        # Ausleger mit Schild und Laterne am Eingang
        n.stab("Schwarz", R.p(X(18.0), 3.05, 0), R.p(X(18.0), 3.05, -1.7), kasten_profil(0.05, 0.06), UP)
        dreh(n, "Kassengelb", tuple(R.p(X(18.0), 0, -1.05)[[0, 2]]), [(0.0, 2.05), (0.42, 2.2), (0.55, 2.45), (0.42, 2.7), (0.0, 2.85)], 10, st(0.4, 0.0))
        dreh(n, "Leuchte", tuple(R.p(x - 1.25, 0, -0.45)[[0, 2]]), [(0.0, 1.3), (0.12, 1.35), (0.17, 1.75), (0.0, 1.9)], 8, (1, 1, 0.3, 1))
    if stufe < 2:
        for u in (8.6, 22.6):
            n.rohr("Zink", [R.p(X(u), TR - 0.1, -0.12), R.p(X(u), boden(u), -0.12)], 0.055, 6 if stufe == 0 else 4, enden=False)


def platzgiebel(n, stufe):
    R, L = O.wand((UA, 0), (UA, WB))
    s = ST
    fassade(n, P, R, [(0, -1.3), (L, -1.3)], [(0, GU), (L, GU)], [], stufe, st(0.25, 0.0))
    fassade(n, P, R, [(0, GU), (L, GU)], [(0, TR), (L, TR)], [fen(3.9, 4.35, 0.72, 1.75), fen(4.7, 4.35, 0.72, 1.75)], stufe, st(0.2, 0.0), 5)
    top = [(0, FI - 0.13 - s * WM), (WM - 0.95, FI - 1.45), (WM + 0.95, FI - 1.45), (L, FI - 0.13 - s * (L - WM))]
    fassade(n, P, R, [(0, TR), (L, TR)], top, [fen(3.5, 8.0, 0.72, 1.85), fen(4.3, 8.0, 0.72, 1.85)], stufe, st(0.2, 0.0), 3)
    zf = lambda x: min(FI - 1.5, FI - 0.3 - s * abs(x - WM))          # noqa: E731
    pf = [(x, GU, TR) for x in (0.09, 1.55, 3.45, 5.15, 6.4, L - 0.09)] + [(x, TR, zf(x)) for x in (1.6, 2.95, 4.85, 6.2)]
    holzwerk(n, R, pf, [(0, L, GU + 0.08), (0, L, 5.9), (0, L, TR), (0.5, L - 0.5, 7.85), (2.6, 5.2, 9.95)],
             [(1.6, 5.8, 3.4, 4.0, 0.2), (6.3, 5.8, 5.2, 4.0, -0.2), (6.1, 7.9, 4.95, 9.5, 0.12), (1.7, 7.9, 2.85, 9.5, -0.12)], stufe)
    # Schild und Konsolen
    n.quader("Braunrot", R.p(WM + 0.1, 7.25, -0.42), (5.3, 1.05, 0.08), R.u, UP, st(0.3, 0.0))
    if stufe < 2:
        schrift(n, "Fensterweiss", R, "SCHILLERGARTEN", 1.6, 6.4, 7.12, 7.62, -0.46, 0.055, 0.02)
        for x in (0.5, 1.9, 3.3, 4.7, 6.1, 7.4):
            n.quader(H, R.p(x, TR - 0.12, -0.32), (0.16, 0.22, 0.64), R.u, UP, st(0.5, 0.0), ohne=("-z",))
            strebe_k(n, R, x)
        # Bogenbinder vor dem Giebel
        xs = np.linspace(-0.5, L + 0.5, 13 if stufe == 0 else 7)
        n.zug(H, [R.p(x, FI - 0.75 - s * abs(x - WM) - 0.22 * abs(np.sin((x - WM) * 0.9)) if abs(x - WM) > 1.4 else FI - 0.75 - s * 1.4, -0.98) for x in xs], kasten_profil(0.15, 0.13), R.a, enden=False)
        for x in (WM - 0.95, WM, WM + 0.95):
            n.stab(H, R.p(x, FI - 1.4, -0.98), R.p(x, FI - 2.9, -0.98), kasten_profil(0.13, 0.13), R.a, enden=False)
        n.stab(H, R.p(WM - 1.7, FI - 2.55, -0.98), R.p(WM + 1.7, FI - 2.55, -0.98), kasten_profil(0.15, 0.13), R.a, enden=False)


def strebe_k(n, R, x):
    n.stab(H, R.p(x, TR - 0.95, -0.02), R.p(x, TR - 0.2, -0.56), kasten_profil(0.13, 0.12), R.u, enden=False)


def dach(n, stufe):
    ys = lambda w: FI - ST * abs(w - WM)          # noqa: E731
    wa, wb, ua, wl = -UE, WB + UE, UA - 1.1, 1.35
    # Platzende mit Krüppelwalm
    e0 = [O.p(ua, wa, TR), O.p(ua, WM - wl / ST, FI - wl), O.p(ua + wl / 1.4, WM, FI)]
    e1 = [O.p(ua, wb, TR), O.p(ua, WM + wl / ST, FI - wl), O.p(ua + wl / 1.4, WM, FI)]
    # Straßenseite mit Kehlen am Mittelgiebel und am Querflügel, Hofseite mit Kehle am Hofgiebel
    mr, hr = WM - (FI - MF) / ST, WM + (FI - HF) / ST
    dachflaeche(n, "Schiefer", e0 + [O.p(QU, WM, FI), O.p(QU - QH, wa, TR), O.p(MU + MH, wa, TR), O.p(MU, mr, MF), O.p(MU - MH, wa, TR)], dick=0.13)
    dachflaeche(n, "Schiefer", e1 + [O.p(HU, WM, FI), O.p(HU - HH, wb, TR)], dick=0.13)
    dachflaeche(n, "Schiefer", [O.p(HU + HH, wb, TR), O.p(HU, hr, HF), O.p(QU, WM, FI), O.p(QU - QH, wb, TR)], dick=0.13)
    dachflaeche(n, "Schiefer", [e0[1], e1[1], e0[2]], dick=0.13)
    spitze(n, e0[2], 2.6, stufe, 0.5)
    zwerchdach(n, MU, MF, MH, -1.35, 5.0, 1.1, stufe)
    zwerchdach(n, HU, HF, HH, WB + 1.05, 0.0, 0.0, stufe)
    # Querflügel: durchgehender First von der Straße in den Hof
    s = (QF - TR) / QH
    sh = (QF - TR) / (UB + 0.8 - QU)
    wv, wh, w2 = -1.35, WB + 1.05, 1.3
    dachflaeche(n, "Schiefer", [O.p(QU - QH, wv, TR), O.p(QU - w2 / s, wv, QF - w2), O.p(QU, wv + w2 / 1.5, QF), O.p(QU, WM, QF), O.p(QU - QH, wa, TR)], dick=0.13)
    dachflaeche(n, "Schiefer", [O.p(QU, WM, QF), O.p(QU, wh, QF), O.p(QU - QH, wh, TR), O.p(QU - QH, wb, TR)], dick=0.13)
    dachflaeche(n, "Schiefer", [O.p(UB + 0.8, wv, TR), O.p(QU + w2 / sh, wv, QF - w2), O.p(QU, wv + w2 / 1.5, QF), O.p(QU, wh, QF), O.p(UB + 0.8, wh, TR)], dick=0.13)
    dachflaeche(n, "Schiefer", [O.p(QU - w2 / s, wv, QF - w2), O.p(QU + w2 / sh, wv, QF - w2), O.p(QU, wv + w2 / 1.5, QF)], dick=0.13)
    spitze(n, O.p(QU, wv + w2 / 1.5, QF), 2.4, stufe, 0.46)
    if stufe < 2:
        for l in ([(ua, wa), (MU - MH, wa)], [(MU + MH, wa), (QU - QH, wa)], [(ua, wb), (HU - HH, wb)], [(HU + HH, wb), (QU - QH, wb)], [(UB + 0.8, wv), (UB + 0.8, wh)]):
            n.stab("Zink", *[O.p(u, w, TR - 0.05) for u, w in l], kasten_profil(0.15, 0.12), UP)
    # Gauben
    vorn, hinten, elbe = (lambda u, w: ys(w)), (lambda u, w: ys(w)), (lambda u, w: QF - sh * (u - QU))
    for u, w, r, d in ((6.7, 0.9, (0, -1), vorn), (17.6, 0.9, (0, -1), vorn), (20.0, 0.9, (0, -1), vorn), (7.6, 6.9, (0, 1), hinten), (21.4, 6.9, (0, 1), hinten), (29.0, 1.5, (1, 0), elbe)):
        gaube(n, O, u, w, r, 8.35, 1.25, 1.15, d, stufe)
    gaube(n, O, 29.7, 4.9, (1, 0), 7.6, 3.0, 2.6, elbe, stufe, P, 0.0, True, 0.85)
    n.quader("Schiefer", O.p(8.2, WM, FI + 0.35), (2.1, 1.1, 1.1), E, UP, st(0.6, 0.0), ohne=("-y",))
    n.quader("Zink", O.p(8.2, WM, FI + 0.98), (2.4, 0.10, 1.4), E, UP, st(0.6, 0.0))


def hofseite(n, stufe):
    R, L = O.wand((UA, WB), (UB, WB))
    X = lambda u: u - UA          # noqa: E731
    fassade(n, P, R, [(0, -1.4), (L, -1.4)], [(0, TR), (L, TR)], [fen(X(u), 4.3, 0.95, 1.6, gewaende="Werkstein") for u in (4.6, 15.6, 17.4, 20.5, 23.0, 26.4, 28.5)], stufe, st(0.3, 0.0), 2)
    for u, first, h in ((HU, HF, HH), (QU, QF, QH)):
        s = (first - TR) / h
        a, b = X(u) - h, min(L, X(u) + h)
        fassade(n, P, R, [(a, TR), (b, TR)], [(a, TR), (X(u), first - 0.13), (b, max(TR, first - 0.13 - s * (b - X(u))))], [fen(X(u), 7.9, 0.9, 1.6, gewaende="Werkstein")], stufe, st(0.3, 0.0), 9)
    # Elbseite des Haupthauses, über der Veranda Fachwerk
    R, L = O.wand((UB, WB), (UB, 0))
    fassade(n, P, R, [(0, -3.4), (L, -3.4)], [(0, TR), (L, TR)], [fen(x, 4.3, 0.9, 1.7) for x in (3.6, 5.6)] + [fen(5.0, 0.3, 1.6, 2.3)], stufe, st(0.25, 0.0), 7)
    holzwerk(n, R, [(x, GU, TR) for x in (1.2, 2.9, 4.6, 6.4, L - 0.09)], [(1.2, L, GU + 0.08), (1.2, L, 4.15), (1.2, L, 6.15), (1.2, L, TR - 0.05)], [(1.3, 6.1, 2.8, 4.2, 0.12), (7.7, 6.1, 6.5, 4.2, -0.12)], stufe)


def balkonfluegel(n, stufe):
    """Niedriger Fachwerkflügel längs der Elbe mit Balkon"""
    a, b, c, d, top = 30.4, 36.8, 6.6, 18.6, 5.75
    first, m, hs = 7.45, 33.6, 0.40
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):          # 0 Hofgiebel, 1 Elbe, 2 Haupthaus, 3 Hofseite
        fe = {0: [fen(x, 3.85, 0.62, 1.45) for x in (2.45, 3.2, 3.95)], 1: [fen(1.6, 3.85, 0.95, 1.45)] + [fen(x, 3.05 if j % 2 == 0 else 3.85, 0.95, 2.25 if j % 2 == 0 else 1.45) for j, x in enumerate((4.0, 6.1, 8.2, 10.4))], 3: [fen(x, 3.8, 0.9, 1.4) for x in (2.0, 5.0, 8.0)]}.get(i, [])
        oben = [(0, top), (L, top)] if i % 2 else [(0, top), (L / 2, first - 0.1), (L, top)]
        fassade(n, P, R, [(0, -2.2), (L, -2.2)], [(0, 2.95), (L, 2.95)], [stein(x, -0.05, 1.0, 2.4) for x in np.arange(1.4, L - 0.8, 1.9)] if i == 0 else [], stufe, st(0.25, 0.0), 3)
        fassade(n, P, R, [(0, 2.95), (L, 2.95)], oben, fe, stufe, st(0.2, 0.0), i)
        k = max(3, int(round(L / 1.05)))
        xs = [0.09 + (L - 0.18) * j / k for j in range(k + 1)]
        frei = lambda x: not any(abs(x - o["x"]) < o["w"] / 2 + 0.02 for o in fe)          # noqa: B023,E731
        kreuz = [(p, 3.05, q, 5.6, 0.0) for p, q in zip(xs[:-1], xs[1:]) if not any(p < o["x"] + o["w"] / 2 and q > o["x"] - o["w"] / 2 for o in fe)]
        holzwerk(n, R, [(x, 2.95, top) for x in xs if frei(x)], [(0, L, 3.02), (0, L, 5.66)], kreuz + [(q, y0, p, y1, 0.0) for p, y0, q, y1, _ in kreuz], stufe)
        if i == 0:
            n.vieleck("Bretter", [R.p(0.2, top - 0.05, -0.03), R.p(L - 0.2, top - 0.05, -0.03), R.p(L / 2, first - 0.3, -0.03)], st(0.6, 0.0), None, R.a)
    y = lambda u: first - hs * abs(u - m)          # noqa: E731
    for u in (a - 0.4, b + 1.15):
        dachflaeche(n, "Schiefer", [O.p(m, WB + 0.2 if u < m else 5.2, first), O.p(m, d + 1.2, first), O.p(u, d + 1.2, y(u)), O.p(u, WB + 0.2 if u < m else 5.2, y(u))], dick=0.12)
        if stufe < 2:
            n.stab("Zink", O.p(u, 5.2 if u > m else WB + 0.2, y(u) - 0.05), O.p(u, d + 1.2, y(u) - 0.05), kasten_profil(0.14, 0.11), UP)
    # Balkon vor den mittleren Türen
    n.quader(H, O.p(b + 0.75, 10.4, 2.95), (1.5, 0.20, 8.8), E, UP, st(0.5, 0.0))
    if stufe < 2:
        gelaender(n, H, [O.p(b, 14.75, 3.05), O.p(b + 1.45, 14.75, 3.05), O.p(b + 1.45, 6.05, 3.05), O.p(b, 6.05, 3.05)], 0.95, 1.45, 0.12, stufe, (1.0,), 0.04)
    else:
        n.vieleck(H, [O.p(b + 1.45, 14.8, 3.05), O.p(b + 1.45, 6.0, 3.05), O.p(b + 1.45, 6.0, 4.0), O.p(b + 1.45, 14.8, 4.0)], st(0.4, 0.0), None, E)


def veranda(n, stufe):
    """Verglaster Gastraum auf der Mauer über dem Elbufer"""
    a, b, c, d = 30.0, 39.9, 0.0, 17.6
    yu, yo = 0.30, 2.62
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):
        if i == 3:
            continue
        stein_ = i == 2
        n.vieleck("Bruchstein" if stein_ else P, [R.p(0, -4.0, 0), R.p(L, -4.0, 0), R.p(L, yu, 0), R.p(0, yu, 0)], st(0.5, 1.0 if stein_ else 0.0), None, R.a)
        n.quader("Werkstein", R.p(L / 2, yu - 0.05, -0.05), (L + 0.2, 0.12, 0.18), R.u, UP, st(0.45, 0.0), ohne=("-z",))
        if i == 1 and stufe < 2:
            n.quader("Werkstein", R.p(L / 2, -0.55, -0.03), (L, 0.10, 0.10), R.u, UP, st(0.45, 0.0), ohne=("-z",))
        sprossenwand(n, R, 0.0, L, yu, yo, int(round(L / 0.62)), stufe, "StahlHolz", 0.30, 1.95, "GlasGast", 0.13)
    # Dach: flach geneigtes Zinkblech
    dachflaeche(n, "ZinkDach", [O.p(a, c - 0.3, 3.15), O.p(b + 0.35, c - 0.3, yo + 0.05), O.p(b + 0.35, d + 0.3, yo + 0.05), O.p(a, d + 0.3, 3.15)], 0.10, "Fensterweiss", "StahlHolz")
    R, L = O.wand((b, d), (b, c))
    if stufe < 2:
        schrift(n, H, R, "SCHILLERGARTEN", 0.9, 11.4, -1.95, -0.95, 0.0, 0.13, 0.03)
    else:
        n.vieleck(H, [R.p(x, y, -0.02) for x, y in ((0.9, -1.6), (11.4, -1.6), (11.4, -1.35), (0.9, -1.35))], st(0.4, 0.0), None, R.a)
    # Terrasse neben der Veranda bis zur Ufermauer
    n.quader("Granit", O.p(34.6, 23.0, -0.62), (10.6, 0.16, 10.8), E, UP, st(0.5, 1.0), ohne=("-y",))
    n.quader("Bruchstein", O.p(39.9, 23.2, -2.2), (0.45, 3.9, 11.2), E, UP, st(0.55), ohne=("-y",))
    if stufe < 2:
        gelaender(n, "Rotbraunholz", [O.p(39.9, 17.7, -0.25), O.p(39.9, 28.7, -0.25)], 1.0, 1.8, 0.14, stufe, (1.0,), 0.03)
        for u, w in ((37.6, 20.0), (37.6, 23.4), (33.8, 21.6), (33.8, 25.2)):
            m = tuple(O.p(u, w, 0)[[0, 2]])
            dreh(n, "Kassengelb", m, [(0.10, 0.2), (0.20, 0.3), (0.16, 1.5), (0.05, 1.95), (0.0, 2.02)], 8 if stufe == 0 else 5, st(0.4, 0.0))
            n.rohr("StahlDunkel", [O.p(u, w, -0.56), O.p(u, w, 0.3)], 0.03, 5, enden=False)
            if stufe == 0:
                for z in (-1, 1):
                    tisch(n, u + z * 1.2, w)


def tisch(n, u, w, y=-0.54):
    """Biergartentisch mit zwei Bänken"""
    n.quader("HolzHell", O.p(u, w, y + 0.74), (0.62, 0.05, 1.9), E, UP, st(0.4, 0.0))
    for s in (-1, 1):
        n.quader("HolzHell", O.p(u + s * 0.62, w, y + 0.45), (0.26, 0.04, 1.9), E, UP, st(0.4, 0.0))
        for t in (-0.7, 0.7):
            n.quader("StahlDunkel", O.p(u + s * 0.62, w + t, y + 0.21), (0.22, 0.42, 0.04), E, UP, st(0.4, 0.0), ohne=("+y", "-y"))
    for t in (-0.65, 0.65):
        n.quader("StahlDunkel", O.p(u, w + t, y + 0.36), (0.50, 0.72, 0.04), E, UP, st(0.4, 0.0), ohne=("+y", "-y"))


def torbau(n, stufe):
    """Niedriger Torbau mit zwei Giebeln, Tor mit Schriftbogen, Pavillon mit Markise"""
    a, b, c, d, tr = -0.9, UA, -0.15, 7.2, 1.95
    f1, gm = 3.75, ((1.55, 1.85), (5.35, 1.85))
    R, L = O.wand((b, c), (a, c))
    fassade(n, P, R, [(0, -1.6), (L, -1.6)], [(0, tr), (L, tr)], [f(2.1, boden(1) + 0.05, 1.15, 2.35, "bogen", senk=(), quer=0, glas="Blende", rahmen="Blende", breit=0.28)], stufe, st(0.3, 0.0), 1)
    R, L = O.wand((a, c), (a, d))
    s = (f1 - tr) / 1.95
    top = [(0, tr), (gm[0][0] + 0.15, f1), (3.6, tr + 0.05), (gm[1][0] + 0.15, f1), (L, tr)]
    fassade(n, P, R, [(0, -1.6), (L, -1.6)], top, [f(x + 0.15, -0.95, 1.15, 2.5, "bogen", senk=(0.5,), quer=0.0, rahmen=H, glas="GlasHaus", breit=0.24) for x, _ in gm], stufe, st(0.3, 0.0), 2)
    R, L = O.wand((a, d), (b, d))
    fassade(n, P, R, [(0, -1.6), (L, -1.6)], [(0, tr), (L, tr)], [], stufe, st(0.3, 0.0))
    for x, h in gm:
        for z in (-1, 1):
            dachflaeche(n, "Schiefer", [O.p(a - 0.25, x, f1 + 0.1), O.p(b, x, f1 + 0.1), O.p(b, x + z * 2.05, f1 + 0.1 - s * 2.05), O.p(a - 0.25, x + z * 2.05, f1 + 0.1 - s * 2.05)], dick=0.10)
        if stufe < 2:
            spitze(n, O.p(a - 0.1, x, f1 + 0.1), 0.5, stufe, 0.18)
    # Tor: Pfeiler, Gitter, Schriftbogen
    y0 = -0.85
    ps = ((-2.0, 0.4), (-2.0, 4.6))
    for u, w in ps:
        for y, h, br in ((y0 - 0.3, 0.8, 0.72), (y0 + 0.5, 1.9, 0.56), (y0 + 2.4, 0.22, 0.80)):
            n.quader("Werkstein", O.p(u, w, y + h / 2), (br, h, br), E, UP, st(0.55, 0.0), ohne=("-y",) if h > 1 else ())
    if stufe < 2:
        for w0, w1, z in ((0.7, 1.9, 0), (3.1, 4.3, 0)):
            for y in (y0 + 0.15, y0 + 1.1, y0 + 1.9):
                n.stab("Schwarz", O.p(-2.0, w0, y), O.p(-2.0, w1, y), kasten_profil(0.05, 0.04), UP)
            for w in np.arange(w0, w1 + 0.01, 0.12 if stufe == 0 else 0.4):
                n.stab("Schwarz", O.p(-2.0, w, y0 + 0.1), O.p(-2.0, w, y0 + 2.15), kasten_profil(0.022, 0.022), E, enden=False)
        for u, w in ps:
            n.rohr("Stahl", [O.p(u, w, y0 + 2.6), O.p(u, w, y0 + 4.1)], 0.045, 6)
        R, L = O.wand((-2.0, 0.4), (-2.0, 4.6))
        x = np.linspace(0, L, 9)
        y = y0 + 3.05 + 0.55 * np.sin(x / L * np.pi)
        for i in range(8):
            for t, um in ((-0.03, 1), (0.03, -1)):
                q = [R.p(x[i], y[i], t), R.p(x[i + 1], y[i + 1], t), R.p(x[i + 1], y[i + 1] + 0.62, t), R.p(x[i], y[i] + 0.62, t)]
                n.vieleck("Blende", q[::um], st(0.4, 0.0), None, R.a * um)
        if stufe == 0:
            for k, z in enumerate("SCHILLERGARTEN"):
                xa = 0.18 + k * (L - 0.36) / 14
                yb = y0 + 3.05 + 0.55 * np.sin((xa + 0.13) / L * np.pi)
                schrift(n, "Schwarz", R, z, xa, xa + (L - 0.36) / 14, yb + 0.14, yb + 0.48, -0.03, 0.035, 0.012)
    # Pavillon mit Zeltdach und roter Markise (Umriss des Kartenhauses)
    pav = Ort((5472.7, -128.4), (5476.7, -131.3), NULL)
    for i, (R, L) in enumerate(pav.waende(0.1, 4.9, 0.1, 7.1)):
        fassade(n, P, R, [(0, -1.4), (L, -1.4)], [(0, 2.35), (L, 2.35)], [stein(x, 0.15, 1.3, 1.6, senk=(0.33, 0.66)) for x in ((1.7, 5.2) if L > 6 else (2.4,))] if i != 2 else [f(1.2, -0.55, 1.0, 2.2, "tuer", rahmen=H), stein(3.2, 0.15, 1.6, 1.6)], stufe, st(0.3, 0.0), i)
        n.quader("Bruchstein", R.p(L / 2, -0.95, -0.03), (L + 0.12, 0.7, 0.12), R.u, UP, st(0.5), ohne=("-y", "-z"))
    walmdach(n, pav, 0.0, 5.0, 0.0, 7.2, 4.5, 0.62, 0.45, stufe=stufe, dick=0.10)
    R, L = pav.wand((4.9, 0.1), (0.1, 0.1))
    q = [R.p(0.1, 2.1, -0.05), R.p(0.1, 1.55, -1.5), R.p(L - 0.1, 1.55, -1.5), R.p(L - 0.1, 2.1, -0.05)]
    n.vieleck("Markise", q, st(0.3, 0.0), None, None, True)
    n.vieleck("Markise", [R.p(0.1, 1.32, -1.5), R.p(L - 0.1, 1.32, -1.5), R.p(L - 0.1, 1.55, -1.5), R.p(0.1, 1.55, -1.5)], st(0.3, 0.0), None, None, True)


def hof(n, stufe):
    """Ziegelgedeckter Hofflügel und flache Hofhalle"""
    a, b, c, d = 7.4, 13.5, WB, 19.0
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):
        if i == 2:
            continue
        oben = [(0, 4.55), (L, 4.55)] if i % 2 else [(0, 4.55), (L / 2, 6.75), (L, 4.55)]
        fe = [stein(x, y, 1.0, 1.5) for x in np.arange(1.5, L - 0.9, 2.2) for y in (0.1, 2.6)]
        fassade(n, P, R, [(0, -1.4), (L, -1.4)], oben, fe, stufe, st(0.3, 0.0), i)
    m, fi = (a + b) / 2, 6.95
    for u in (a - 0.45, b + 0.45):
        y = fi - 0.68 * abs(u - m)
        dachflaeche(n, "Biberschwanz", [O.p(m, WB, fi), O.p(m, d + 0.4, fi), O.p(u, d + 0.4, y), O.p(u, WB, y)], dick=0.12)
        if stufe < 2:
            n.stab("Zink", O.p(u, WB, y - 0.05), O.p(u, d + 0.4, y - 0.05), kasten_profil(0.14, 0.11), UP)
    a, b, c, d = 13.5, 30.4, WB, 23.3
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):
        if i == 2:
            continue
        fassade(n, P, R, [(0, -1.8), (L, -1.8)], [(0, 3.05), (L, 3.05)], [f(x, -0.55, 1.5, 2.5, gewaende=None, rahmen=H, senk=(0.5,), quer=0.75, glas="GlasGast") for x in np.arange(1.6, L - 1.0, 2.35)] if i != 1 else [], stufe, st(0.3, 0.0), i)
        if stufe < 2:
            n.quader("Zink", R.p(L / 2, 3.08, -0.04), (L + 0.12, 0.14, 0.30), R.u, UP, st(0.4, 0.0))
    n.vieleck("Kies", [O.p(a, c, 3.02), O.p(b, c, 3.02), O.p(b, d, 3.02), O.p(a, d, 3.02)][::-1], st(0.4, 0.0), None, UP)


def main():
    k = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        n = Netz()
        for t in (strasse, platzgiebel, dach, hofseite, balkonfluegel, veranda, torbau, hof):
            t(n, stufe)
        k["schiller_" + nm] = n
    n = Netz()
    for (a, b, c, d, y0, y1) in ((UA, UB, 0, WB, -3.6, 9.0), (30.0, 39.9, 0.0, 17.6, -4.2, 2.8), (30.4, 36.8, 6.6, 18.6, 2.0, 6.5), (-0.9, UA, -0.15, 7.2, -1.6, 2.4), (7.4, 13.5, WB, 19.0, -1.5, 5.6), (13.5, 30.4, WB, 23.3, -1.8, 3.02)):
        n.quader("Kollision", O.p((a + b) / 2, (c + d) / 2, (y0 + y1) / 2), (b - a, y1 - y0, d - c), E, UP, ohne=("-y",))
    n.quader("Kollision", O.p(34.7, 23.2, -2.5), (10.6, 3.3, 11.2), E, UP, ohne=("-y",))
    for w in (0.4, 4.6):
        n.quader("Kollision", O.p(-2.0, w, 0.0), (0.6, 2.6, 0.6), E, UP, ohne=("-y",))
    pav = Ort((5472.7, -128.4), (5476.7, -131.3), NULL)
    n.quader("Kollision", pav.p(2.5, 3.6, 0.6), (4.8, 4.0, 7.0), pav.p(1, 0, 0) - pav.p(0, 0, 0), UP, ohne=("-y",))
    k["schiller_kollision"] = n
    schreibe(os.path.join(ZIEL, "pl_schiller.glb"), k)


if __name__ == "__main__":
    main()
