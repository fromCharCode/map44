"""Villa San Remo über dem Elbhang (Bergbahnstraße 12): helles Klinkerhaus mit Eckturm, offener Loggia, Kupferhaube und Volutengiebeln.

Aufruf: python pl_sanremo.py. Grundriss aus LoD2, Höhen aus DOM1, Fassaden nach Fotos.
u läuft an der Straßenfront von der Westecke zum Turm an der Nordecke, w von der Straße nach Südosten.
"""
import os

import numpy as np

from bau import UP, dreh, st, umlauf, wand, zwischen, bogen, leibung
from haus import Ort, ZIEL, baluster, dachflaeche, eckquader, f, fassade, gaube, helm, obelisk, schreibe, spitze, verdachung, volutengiebel
from lib import Netz, kasten_profil

NULL = (6250.0, -725.0)
O = Ort((6244.7, -723.4), (6253.9, -731.0), NULL)
K, W, B = "KlinkerHell", "WerksteinAlt", "Bruchstein"
E, Q = O.p(1, 0, 0) - O.p(0, 0, 0), O.p(0, 1, 0) - O.p(0, 0, 0)
UB, WB = 11.9, 13.4
BO, SO, OG, TR, FI = 87.9, 89.35, 93.45, 97.35, 103.05          # Gelände, Sockel, Obergeschoss, Traufe, Dachplatte
EIN = 3.65
TM = (10.54, 1.06)          # Turmmitte
TU = [(11.6, -1.0), (12.5, 0.1), (12.6, 2.1), (11.6, 3.1), (9.5, 3.1), (8.5, 2.1), (8.5, 0.0), (9.6, -0.9)]


def fenster_(x, yb, w=1.15, h=2.0, **k):
    return f(x, yb, w, h, **dict(dict(gewaende=W, rahmen="Gruen", senk=(0.5,), quer=0.70, breit=0.20), **k))


def geschosse(n, R, L, eg, og, stufe, i, x0=0.0):
    fassade(n, K, R, [(x0, SO), (L, SO)], [(x0, TR), (L, TR)], [fenster_(x, 90.45) for x in eg] + [fenster_(x, 94.35, 1.15, 1.95) for x in og], stufe, st(0.35, 1.0), i)
    n.quader(B, R.p((x0 + L) / 2, (BO + SO) / 2 - 0.4, -0.04), (L - x0 + 0.1, SO - BO + 0.8, 0.20), R.u, UP, st(0.6), ohne=("-y",))
    n.quader(W, R.p((x0 + L) / 2, SO, -0.05), (L - x0 + 0.1, 0.16, 0.24), R.u, UP, st(0.6, 0.0), ohne=("-z",))
    if stufe < 2:
        n.quader(W, R.p((x0 + L) / 2, OG, -0.02), (L - x0, 0.20, 0.12), R.u, UP, st(0.6, 0.0), ohne=("-z",))
        for x in eg:
            verdachung(n, R, x, 92.72, 1.75, "dreieck", stufe, W)
        for x in og:
            verdachung(n, R, x, 96.52, 1.9, "segment", stufe, W)
    n.quader(W, R.p((x0 + L) / 2, TR - 0.12, -0.12), (L - x0 + 0.2, 0.30, 0.36), R.u, UP, st(0.6, 0.0), ohne=("-z",))


def koerper(n, stufe):
    w = O.waende(0, UB, 0, WB)          # 0 Südost, 1 Nordost, 2 Straße, 3 Südwest
    geschosse(n, *w[0], [1.7, 3.9], [1.7, 3.9, 7.0, 10.0], stufe, 1)
    geschosse(n, *w[3], [1.7, 4.6], [1.7, 4.6], stufe, 2)
    geschosse(n, *w[2], [UB - 1.5, UB - 4.1], [UB - 7.1, UB - 1.5, UB - 4.1], stufe, 3)
    # Risalit nach Nordosten, darunter der Altan
    a, b = 3.2, 10.3
    R, L = O.wand((UB + 0.9, b), (UB + 0.9, a))
    geschosse(n, R, L, [], [1.3, 3.55, 5.8], stufe, 4)
    for p, q in (((UB, b), (UB + 0.9, b)), ((UB + 0.9, a), (UB, a))):
        R, L = O.wand(p, q)
        geschosse(n, R, L, [], [], stufe, 0)
    R, L = w[1]
    geschosse(n, R, WB - b, [1.5], [1.5], stufe, 5)
    a, b, y = 4.4, 10.3, 93.3
    for p, q, m in (((UB + 2.5, b), (UB + 2.5, a), 3), ((UB + 0.9, b), (UB + 2.5, b), 0), ((UB + 2.5, a), (UB + 0.9, a), 0)):
        R, L = O.wand(p, q)
        fassade(n, "Quader", R, [(0, BO - 0.4), (L, BO - 0.4)], [(0, y), (L, y)], [fenster_(L * (i + 0.5) / m, 90.3, 1.1, 1.9, art="bogen", quer=0) for i in range(m)], stufe, st(0.6), 6)
        baluster(n, [R.p(0.1, y + 0.05, 0.12), R.p(L - 0.1, y + 0.05, 0.12)], stufe, W)
    n.quader("Granit", O.p(UB + 1.7, (a + b) / 2, y), (1.7, 0.12, b - a + 0.1), E, UP, st(0.5, 1.0))
    # Straßengiebel und Talgiebel mit Balkonfenster
    for (R, L), x, b, y0, h in ((w[2], UB - 2.8, 5.6, TR, 6.3), (w[3], 10.1, 6.6, TR, 7.2)):
        volutengiebel(n, R, x, b, y0, h, stufe, K, W, 0.42, [fenster_(x, y0 + 1.15, 0.95, 1.75)])
        verdachung(n, R, x, y0 + 3.08, 1.7, "dreieck", stufe, W, 0.26)
        if stufe < 2:
            n.quader(W, R.p(x, y0 + 0.72, -0.35), (1.7, 0.16, 0.7), R.u, UP, st(0.6, 0.0), ohne=("-z",))
            baluster(n, [R.p(x - 0.75, y0 + 0.8, -0.6), R.p(x + 0.75, y0 + 0.8, -0.6)], 1 if stufe else 0, W, 0.7, 0.22)
        obelisk(n, R.p(x, y0 + h * 0.95, 0.15), 1.7, stufe, W)
        for s in (-1, 1):
            obelisk(n, R.p(x + s * (b / 2 - 0.1), y0 + 0.1, 0.12), 1.8, stufe, W, 0.38)
            if stufe < 2:
                obelisk(n, R.p(x + s * b * 0.285, y0 + h * 0.48, 0.15), 1.0, 1, W, 0.24)
    # Runder Vorbau zum Tal mit Balkon
    m, r = (0.0, 10.1), 3.35
    a = np.linspace(np.pi / 2, -np.pi / 2, 8 if stufe < 2 else 5)
    p = [(m[0] - r * np.cos(t), m[1] - r * np.sin(t)) for t in a]
    ys = 93.15
    for i, (q0, q1) in enumerate(zip(p[1:], p[:-1])):
        R, L = O.wand(q1, q0)
        mitte = 0 < i < len(p) - 2
        fassade(n, K, R, [(0, SO), (L, SO)], [(0, ys), (L, ys)], [fenster_(L / 2, 90.35, 0.95, 2.1)] if mitte else [], stufe, st(0.35, 1.0), i)
        n.quader(B, R.p(L / 2, (BO + SO) / 2 - 0.4, -0.02), (L + 0.12, SO - BO + 0.8, 0.16), R.u, UP, st(0.6), ohne=("-y", "-z"))
        n.quader(W, R.p(L / 2, ys, -0.08), (L + 0.2, 0.24, 0.30), R.u, UP, st(0.6, 0.0), ohne=("-z",))
    baluster(n, [O.p(m[0] + (q[0] - m[0]) * 0.97, m[1] + (q[1] - m[1]) * 0.97, ys + 0.1) for q in p], stufe, W)
    n.vieleck("Granit", [O.p(q[0], q[1], ys + 0.1) for q in p], st(0.5), None, UP)
    # Anbau nach Südosten
    for i, (R, L) in enumerate(O.waende(5.8, 11.6, WB, 17.7)):
        if i == 2:
            continue
        geschosse(n, R, L, [L / 2] if L < 5 else [1.6, 4.2], [L / 2] if L < 5 else [1.6, 4.2], stufe, 7 + i)
        baluster(n, [R.p(0.1, TR + 0.05, 0.1), R.p(L - 0.1, TR + 0.05, 0.1)], stufe if stufe else 0, W)
    n.quader("Granit", O.p(8.7, 15.6, TR), (5.7, 0.1, 4.2), E, UP, st(0.5))


def dach(n, stufe):
    """Abgeschnittenes Walmdach in Ziegelrot mit Dachplatte, Quergiebel hinter den Volutengiebeln, Gauben, Schornsteine"""
    x = 0.35
    s = (FI - TR) / (EIN + x)
    a = [(-x, -x), (UB + x, -x), (UB + x, WB + x), (-x, WB + x)]
    b = [(EIN, EIN), (UB - EIN, EIN), (UB - EIN, WB - EIN), (EIN, WB - EIN)]
    for i in range(4):
        j = (i + 1) % 4
        dachflaeche(n, "Ziegel", [O.p(*a[i], TR), O.p(*a[j], TR), O.p(*b[j], FI), O.p(*b[i], FI)], dick=0.10, unter="Putz", rand="Zink")
    n.vieleck("ZinkDach", [O.p(*q, FI + 0.02) for q in b[::-1]], st(0.5, 1.0), None, UP)
    if stufe < 2:
        for i in range(4):
            n.stab("Zink", O.p(*b[i], FI + 0.05), O.p(*b[(i + 1) % 4], FI + 0.05), kasten_profil(0.2, 0.14), UP)
            n.stab("Ziegel", O.p(*a[i], TR + 0.05), O.p(*b[i], FI + 0.05), kasten_profil(0.22, 0.12), UP, enden=False)
    # Quergiebel: Firste senkrecht zu den Volutengiebeln
    for m, h, fi, laengs in ((2.8, 2.75, 102.3, "w"), (10.1, 3.2, 103.0, "u")):
        for z in (-1, 1):
            t = (fi - TR) / s - x
            q = [(m, 0.38, fi), (m, t, fi), (m + z * h, -x, TR), (m + z * h, 0.38, TR)] if t > 0.4 else []
            q[2] = (m + z * h, 0.38, TR + s * 0.0)
            q = q[:3]
            dachflaeche(n, "Ziegel", [O.p(*((c, d) if laengs == "w" else (d, c)), y) for c, d, y in q], dick=0.10, unter="Putz", rand="Zink")
    # Risalitdach nach Nordosten
    a0, b0 = 3.2, 10.3
    R, L = O.wand((UB + 0.9, b0), (UB + 0.9, a0))
    t = 2.6
    for z, w0 in ((1, a0), (-1, b0)):
        dachflaeche(n, "Ziegel", [O.p(UB + 1.2, w0 - z * 0.25, TR), O.p(UB + 1.2 - t, w0 + z * t, TR + t * s), O.p(UB - t, w0 + z * t, TR + t * s), O.p(UB - 0.1, w0 - z * 0.25, TR)], dick=0.1, unter="Putz", rand="Zink")
    dachflaeche(n, "Ziegel", [O.p(UB + 1.2, a0 - 0.25, TR), O.p(UB + 1.2, b0 + 0.25, TR), O.p(UB + 1.2 - t, b0 - t, TR + t * s), O.p(UB + 1.2 - t, a0 + t, TR + t * s)], dick=0.1, unter="Putz", rand="Zink")
    hoehe = lambda u, w: TR + s * (x + min(u, w, UB - u, WB - w))          # noqa: E731
    for u, w, r, y in ((7.2, 0.95, (0, -1), 98.9), (3.0, 12.45, (0, 1), 98.9), (8.6, 12.45, (0, 1), 98.9), (0.95, 3.6, (-1, 0), 98.9), (UB + 0.1, 5.2, (1, 0), 98.9), (UB + 0.1, 8.4, (1, 0), 98.9)):
        gaube(n, O, u, w, r, y, 1.15, 0.95, hoehe if u < UB else (lambda u, w: TR + s * (UB + 1.2 - u)), stufe, "Ziegel", 0.0)
    for u, w in ((5.9, 2.9), (8.4, 5.4), (4.2, 11.0)):
        h = 105.7
        n.quader(K, O.p(u, w, (101 + h) / 2), (0.75, h - 101, 0.75), E, UP, st(0.5), ohne=("-y",))
        if stufe < 2:
            n.quader(W, O.p(u, w, h - 1.0), (0.95, 0.16, 0.95), E, UP, st(0.7, 0.0))
            for a_, b_ in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                n.quader(W, O.p(u + a_ * 0.3, w + b_ * 0.3, h + 0.25), (0.17, 0.5, 0.17), E, UP, st(0.7, 0.0), ohne=("-y", "+y"))
            n.quader(W, O.p(u, w, h + 0.56), (0.98, 0.14, 0.98), E, UP, st(0.7, 0.0))


def richtig(ring):
    """Umlaufsinn wie bei waende(): von außen gesehen links nach rechts"""
    a, b = ring[1] - ring[0], ring[2] - ring[1]
    return ring[::-1] if a[0] * b[1] - a[1] * b[0] > 0 else ring


def turm(n, stufe):
    ring = [O.xz(u, w) for u, w in TU]
    m = O.xz(*TM)
    ring = richtig(ring)
    sk = lambda s: [m + (p - m) * s for p in ring]          # noqa: E731
    seiten = lambda s: [zwischen(sk(s)[i], sk(s)[(i + 1) % 8]) for i in range(8)]          # noqa: E731
    # quadratischer Sockel mit Schräge
    for i, (R, L) in enumerate(O.waende(8.45, 12.6, -1.0, 3.15)):
        fassade(n, "Quader", R, [(0, BO - 0.6), (L, BO - 0.6)], [(0, 94.3), (L, 94.3)], [fenster_(L / 2, 90.6, 0.8, 1.6, art="bogen", quer=0)] if i in (1, 2) else [], stufe, st(0.6), i)
        n.quader(W, R.p(L / 2, 94.35, -0.12), (L + 0.5, 0.26, 0.34), R.u, UP, st(0.65, 0.0), ohne=("-z",))
    q = [O.xz(u, w) for u, w in ((8.35, -1.1), (12.7, -1.1), (12.7, 3.25), (8.35, 3.25))]
    q = richtig(q)
    helm(n, W, q, m, [(1.03, 94.45), (0.93, 95.5)], st(0.65))
    n.vieleck(W, [np.array([p[0], 95.5, p[1]]) for p in [m + (c - m) * 0.93 for c in q]], st(0.6), None, UP)
    gal = 105.0
    for i, (R, L) in enumerate(seiten(1.0)):
        fe = [f(L / 2, y, 0.62, 1.15, "stich", gewaende=W, rahmen="Fensterbraun", glas="GlasHaus", senk=(0.5,), quer=0.5, breit=0.16) for y in (96.3, 98.7, 101.1)] if L > 1.7 else []
        fassade(n, K, R, [(0, 95.2), (L, 95.2)], [(0, gal), (L, gal)], fe, stufe, st(0.35, 1.0), i)
        if stufe < 2:
            for x, s in ((0, 1), (L, -1)):
                eckquader(n, R, x, s, 95.4, 104.1, stufe, W, 0.48 if L > 1.7 else 0.40, 0.28)
            n.quader(W, R.p(L / 2, 104.35, -0.05), (L + 0.1, 0.45, 0.22), R.u, UP, st(0.7, 0.0), ohne=("-z",))
        else:
            for x, s in ((0, 1), (L, -1)):
                n.quader(W, R.p(x + s * 0.17, 99.8, 0.02), (0.34, 9.0, 0.14), R.u, UP, st(0.6, 0.0), ohne=("+y", "-y"))
    # Galerie auf Konsolen
    helm(n, W, ring, m, [(1.02, 104.4), (1.26, gal - 0.05), (1.30, gal - 0.05), (1.30, gal + 0.15), (0.70, gal + 0.16)], st(0.6, 0.0))
    p = [np.array([c[0], gal + 0.15, c[1]]) for c in sk(1.23)]
    baluster(n, p + p[:1], stufe, W, 0.95, 0.30)
    # offene Loggia: Eckpfeiler, Bögen, Gebälk
    oben = 109.3
    for i, (R, L) in enumerate(seiten(0.96)):
        w = L - 0.62
        o = bogen(L / 2, w, 107.55 - (0.0 if L > 1.7 else -0.25), gal + 0.15, min(w / 2, 0.85), 8 if stufe == 0 else 4)
        if stufe < 2:
            wand(n, W, R, [(0, gal + 0.15), (L, gal + 0.15)], [(0, oben), (L, oben)], [o], st(0.6, 0.0))
            leibung(n, W, R, o, 0.36, st(0.6, 0.0, 0.8))
            wand(n, W, type(R)(R.p(L, 0, 0.36), -R.u), [(0, gal + 0.15), (L, gal + 0.15)], [(0, oben), (L, oben)], [o], st(0.6, 0.0, 0.7))
            n.quader(K, R.p(L / 2, oben - 0.42, -0.02), (L * 0.6, 0.35, 0.06), R.u, UP, st(0.4))
        else:
            for x in (0.0, L):
                n.quader(W, R.p(x, (gal + oben) / 2, 0.15), (0.6, oben - gal, 0.4), R.u, UP, st(0.6, 0.0), ohne=("+y", "-y"))
            n.quader(W, R.p(L / 2, oben - 0.6, 0.15), (L, 1.2, 0.4), R.u, UP, st(0.6, 0.0), ohne=("+y",))
    if stufe == 0:
        for c in sk(1.04):
            dreh(n, W, (c[0], c[1]), [(0.21, gal + 0.15), (0.21, gal + 0.95), (0.15, gal + 1.0), (0.13, 107.9), (0.22, 108.15), (0.22, oben)], 8, st(0.65, 0.0))
    n.vieleck("Dunkel", [np.array([c[0], oben - 0.02, c[1]]) for c in sk(0.9)][::-1], st(0.6), None, -UP)
    # Kranzgesims, Kupferhaube, Laterne, Spitzhelm
    helm(n, W, ring, m, [(0.88, oben - 0.01), (1.06, oben), (1.10, oben + 0.18), (1.36, oben + 0.32), (1.36, oben + 0.46)], st(0.65, 0.0))
    helm(n, "Kupfer", ring, m, [(1.36, oben + 0.46), (0.98, oben + 0.86), (0.74, oben + 1.45), (0.66, oben + 1.9), (0.70, oben + 2.0), (0.60, oben + 2.05)])
    helm(n, "Dunkel", ring, m, [(0.50, oben + 2.0), (0.50, oben + 2.9)])
    for i, c in enumerate(sk(0.58)):
        d = sk(0.58)[(i + 1) % 8]
        n.quader("Kupfer", np.array([c[0], oben + 2.5, c[1]]), (0.24, 1.0, 0.24), E, UP, st(0.4, 0.0), ohne=("+y", "-y"))
        if stufe == 0:
            k = np.array([(c[0] + d[0]) / 2, oben + 2.45, (c[1] + d[1]) / 2])
            n.quader("Kupfer", k, (0.09, 0.9, 0.09), E, UP, st(0.4, 0.0), ohne=("+y", "-y"))
    helm(n, "Kupfer", ring, m, [(0.58, oben + 2.85), (0.80, oben + 2.95), (0.86, oben + 3.08)])
    helm(n, "Helm", ring, m, [(0.86, oben + 3.08), (0.62, oben + 3.55), (0.46, oben + 4.3), (0.30, oben + 5.8), (0.10, oben + 8.0)])
    dreh(n, "Kupfer", (m[0], m[1]), [(0.24, oben + 7.95), (0.12, oben + 8.3), (0.30, oben + 8.5), (0.10, oben + 8.75), (0.05, oben + 9.2), (0.13, oben + 9.35), (0.03, oben + 9.5), (0.02, oben + 11.0), (0.0, oben + 11.05)], 8 if stufe == 0 else 4, st(0.4, 0.0))
    if stufe < 2:
        for c in sk(1.30)[::2]:
            dreh(n, "Kupfer", (c[0], c[1]), [(0.10, oben + 0.44), (0.05, oben + 0.75), (0.09, oben + 0.85), (0.02, oben + 1.0), (0.0, oben + 1.5)], 5, st(0.4, 0.0))


def vorbau(n, stufe):
    """Eingangshalle mit gewundenen Säulen, Balkon darüber und Freitreppe"""
    a, b, c, y = 4.3, 8.6, -3.1, 92.55
    n.quader("Quader", O.p((a + b) / 2, c / 2, BO + 0.35), (b - a, 2.0, -c), E, UP, st(0.6), ohne=("-y",))
    n.quader(W, O.p((a + b) / 2, c / 2, y + 0.42), (b - a + 0.6, 0.85, -c + 0.3), E, UP, st(0.6, 0.0))
    n.quader("Zink", O.p((a + b) / 2, c / 2 - 0.05, y + 0.90), (b - a + 1.1, 0.10, -c + 0.7), E, UP, st(0.5, 0.0))
    baluster(n, [O.p(a + 0.1, 0.0, y + 0.95), O.p(a + 0.1, c + 0.15, y + 0.95), O.p(b - 0.1, c + 0.15, y + 0.95), O.p(b - 0.1, 0.0, y + 0.95)], stufe, W, 0.85, 0.32)
    for u in (a + 0.35, b - 0.35):
        n.quader("Quader", O.p(u, c + 0.4, BO + 1.05), (0.8, 2.1, 0.8), E, UP, st(0.6), ohne=("-y",))
        p = O.p(u, c + 0.4, 0)
        y0 = BO + 2.1
        if stufe == 0:          # gewundener Schaft: Rippen als Schraubenlinien um einen Kern
            dreh(n, W, (p[0], p[2]), [(0.30, y0), (0.30, y0 + 0.15), (0.17, y0 + 0.22), (0.17, y - 0.4), (0.30, y - 0.2), (0.34, y)], 10, st(0.6, 0.0))
            for k in range(3):
                t = np.linspace(0, 1, 15)
                n.rohr(W, [p + np.array([0.15 * np.cos(9 * s + k * 2.1), y0 + 0.25 + (y - y0 - 0.65) * s, 0.15 * np.sin(9 * s + k * 2.1)]) for s in t], 0.095, 5, enden=False)
        else:
            n.quader(W, p + UP * (y0 + y) / 2, (0.42, y - y0, 0.42), E, UP, st(0.6, 0.0), ohne=("+y", "-y"))
    # Eingangstür und Treppe
    R, L = O.wand((UB, 0), (0, 0))
    x = UB - 6.6
    n.vieleck("Dunkel", [R.p(x - 0.9, SO, -0.02), R.p(x + 0.9, SO, -0.02), R.p(x + 0.9, 92.2, -0.02), R.p(x - 0.9, 92.2, -0.02)], st(0.5, 0.0), None, R.a)
    n.quader("Fensterbraun", R.p(x, SO + 1.15, -0.05), (1.5, 2.3, 0.08), R.u, UP, st(0.4, 0.0), ohne=("-z",))
    if stufe < 2:
        for i in range(7):
            n.quader("Granit", O.p((a + b) / 2, c - 0.16 - 0.32 * i, BO + 1.24 - 0.17 * i - 0.5), (2.5, 1.0, 0.34), E, UP, st(0.5, 0.0), ohne=("-y",))
        n.quader("Leuchte", R.p(x, y - 0.35, -1.5), (0.35, 0.35, 0.35), R.u, UP, (1, 0, 0.3, 1))


def main():
    k = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        n = Netz()
        for t in (koerper, dach, turm, vorbau):
            t(n, stufe)
        k["sanremo_" + nm] = n
    n = Netz()
    for a, b, c, d, y0, y1 in ((0, UB + 0.9, 0, WB, 87.0, 101.0), (8.45, 12.6, -1.0, 3.15, 87.0, 109.5), (-3.2, 0, 7.2, 13.0, 87.0, 94.0), (UB + 0.9, UB + 2.5, 4.4, 10.3, 87.0, 94.0), (5.8, 11.6, WB, 17.7, 87.0, 98.2), (4.3, 8.6, -3.1, 0, 87.0, 89.2)):
        n.quader("Kollision", O.p((a + b) / 2, (c + d) / 2, (y0 + y1) / 2), (b - a, y1 - y0, d - c), E, UP, ohne=("-y",))
    for u in (4.65, 8.25):
        n.quader("Kollision", O.p(u, -2.7, 90.2), (0.8, 5.0, 0.8), E, UP, ohne=("-y",))
    k["sanremo_kollision"] = n
    schreibe(os.path.join(ZIEL, "pl_sanremo.glb"), k)


if __name__ == "__main__":
    main()
