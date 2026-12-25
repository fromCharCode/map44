"""Luisenhof am Weißen Hirsch, der „Balkon Dresdens“: Zinnenturm, Altbau mit Ziegeldach, Rundturm, Glasgiebel, weiße Balkonbänder.

Aufruf: python pl_luisenhof.py. Grundriss aus LoD2, alle Höhen aus DOM1 (die LoD2-Höhen der oberen Teile sind 8 bis 11 m zu groß), Fassaden nach Fotos.
u läuft an der Talfront von Nordwest nach Südost, w zeigt zum Tal.
"""
import os

import numpy as np

from bau import UP, dreh, gelaender, st, zwischen
from haus import Ort, ZIEL, dachflaeche, eckquader, f, fassade, gaube, helm, prisma, schreibe
from lib import Netz, kasten_profil

NULL = (6185.0, -760.0)
O = Ort((6178.9, -756.6), (6183.3, -747.5), NULL)
P, KG, Z = "PutzHell", "KlinkerGelb", "Ziegel"
E, Q = O.p(1, 0, 0) - O.p(0, 0, 0), O.p(0, 1, 0) - O.p(0, 0, 0)
TE = 102.45          # Terrasse


def g(x, yb, w, h, **k):
    """Fenster ohne Gewände mit weißem Rahmen"""
    return f(x, yb, w, h, **dict(dict(gewaende=None, rahmen="Fensterweiss", glas="GlasHaus", senk=(0.5,), quer=0.70, tiefe=0.14), **k))


def platte(n, mat, a, b, c, d, y, farbe=st(0.4, 0.0)):
    n.vieleck(mat, [O.p(a, d, y), O.p(b, d, y), O.p(b, c, y), O.p(a, c, y)], farbe, None, UP)


def band(n, pts, y0, y1, dick, stufe):
    """Weißes Balkonband: Brüstung und Kragplatte längs eines Linienzugs (u, w), außen links nach rechts"""
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        R, L = O.wand(p, q)
        n.quader(P, R.p(L / 2, (y0 + y1) / 2, dick / 2), (L, y1 - y0, dick), R.u, UP, st(0.3, 0.0))
        if stufe < 2:
            n.quader("Zink", R.p(L / 2, y1 + 0.03, dick / 2), (L + 0.06, 0.07, dick + 0.10), R.u, UP, st(0.4, 0.0))


def neubau(n, stufe):
    """Talflügel: Klinkersockel, zwei Balkonbänder, Fensterbänder, Dachterrasse, Glasgiebel"""
    a, b, c, d = 0.3, 17.6, -11.0, 7.7
    w = O.waende(a, b, c, d)
    # Sockel aus gelbem Klinker
    R, L = w[0]
    fassade(n, KG, R, [(0, 93.5), (L, 93.5)], [(0, 101.4), (L, 101.4)], [g(1.9 + 2.55 * i, 98.95, 1.65, 1.95) for i in range(6)] + [g(5.2, 95.6, 1.4, 0.9, quer=0), g(8.3, 95.6, 1.4, 0.9, quer=0)], stufe, st(0.4, 1.0), 1)
    R, L = w[1]
    fassade(n, KG, R, [(0, 93.0), (L, 93.0)], [(0, 101.4), (L, 101.4)], [g(x, 98.95, 1.65, 1.95) for x in (1.8, 4.3, 7.2, 9.7)] + [g(x, 95.9, 1.6, 1.7) for x in (7.0, 9.0)], stufe, st(0.4, 1.0), 2)
    R, L = w[3]
    fassade(n, KG, R, [(0, 95.0), (L, 95.0)], [(0, 101.4), (L, 101.4)], [], stufe, st(0.4, 1.0))
    # Hauptgeschoss und Dachgeschoss mit Fensterbändern
    for i, m in ((0, 7), (1, 8), (3, 0)):
        R, L = w[i]
        s = L / max(m, 1)
        fassade(n, P, R, [(0, 101.4), (L, 101.4)], [(0, 107.0), (L, 107.0)], [g(s * (j + 0.5), 102.95, s - 0.62, 2.75, senk=(0.5,), quer=0.60, glas="GlasGast") for j in range(m)], stufe, st(0.25, 0.0), 3 + i)
    a2, b2, d2 = 0.9, 16.9, 6.3
    for i, (R, L) in enumerate(O.waende(a2, b2, c, d2)):
        if i == 2:
            continue
        m = {0: 7, 1: 8, 3: 0}[i]
        s = L / max(m, 1)
        fassade(n, P, R, [(0, 107.0), (L, 107.0)], [(0, 111.2), (L, 111.2)], [g(s * (j + 0.5), 108.5, s - 0.45, 2.1, senk=(0.33, 0.66), quer=0.72, glas="GlasGardine" if j % 3 == 0 else "GlasGast") for j in range(m)], stufe, st(0.25, 0.0), 5 + i)
        n.quader("Zink", R.p(L / 2, 111.28, -0.28), (L + 0.7, 0.20, 0.66), R.u, UP, st(0.4, 0.0), ohne=("-z",))
    platte(n, "Dachbahn", a2 - 0.3, b2 + 0.3, c, d2 + 0.4, 111.38)
    # Bänder: Kragplatten mit Brüstung
    for y0, y1, x, wl, wr in ((101.35, 102.95, 0.0, 6.0, -11.5), (106.95, 108.75, 0.35, -0.5, -11.8)):
        li, re, vo = -0.9 - x, 19.7, 9.5 + x * 0.3
        n.quader(P, O.p((li + re) / 2, (vo + wr) / 2, y0 + 0.10), (re - li, 0.20, vo - wr), E, UP, st(0.35, 0.0))
        band(n, [(li, wl), (li, vo), (re, vo), (re - 1.0, wr)], y0, y1, 0.22, stufe)
        platte(n, "Granit", li + 0.2, re - 0.2, wr, vo - 0.2, y0 + 0.62)
    # Glasgiebel mit Ziegeldach
    fi, ur, h, wv, wh = 116.45, 5.0, 5.15, 1.0, -14.3
    R, L = O.wand((ur - h, 0.0), (ur + h, 0.0))
    dach = lambda x: max(111.31, fi - 0.16 - 0.98 * abs(x - h))          # noqa: E731
    fe = [g(h + x, 111.55, 0.95, 1.30 if abs(x) > 2 else 1.55, quer=0, senk=()) for x in (-2.9, -0.6, 0.6, 1.75, 2.9)] + [g(h + x, 113.35, 0.95, 1.35, quer=0, senk=()) for x in (-1.75, -0.6, 0.6, 1.75)]
    fassade(n, P, R, [(0, 111.3), (L, 111.3)], [(0, dach(0)), (h, dach(h)), (L, dach(L))], fe, stufe, st(0.2, 0.0), 7)
    for s in (-1, 1):
        q = [(h + s * 0.12, 115.0), (h + s * 0.95, 115.0), (h + s * 0.12, 115.8)]
        n.vieleck("GlasHaus", [R.p(x, y, -0.02) for x, y in (q if s > 0 else q[::-1])], (1, 0, 0.6, 1), None, R.a)
        z = fi - 0.98 * (h + 0.35)
        dachflaeche(n, Z, [O.p(ur, wv, fi), O.p(ur, wh, fi), O.p(ur + s * (h + 0.35), wh, z), O.p(ur + s * (h + 0.35), wv, z)], dick=0.16, unter="Putz", rand="Zink")
    R, L = O.wand((ur + h, wh), (ur - h, wh))
    fassade(n, P, R, [(0, 111.3), (L, 111.3)], [(0, dach(0)), (h, dach(h)), (L, dach(L))], [], stufe, st(0.2, 0.0))
    if stufe < 2:
        gelaender(n, "StahlDunkel", [O.p(a2 + 0.2, 6.0, 111.4), O.p(b2 - 0.2, 6.0, 111.4), O.p(b2 - 0.2, -6.0, 111.4)], 1.0, 1.9, 0.0, stufe, (1.0, 0.5))
        n.rohr("Zink", [O.p(1.9, -2.5, 113.0), O.p(1.9, -2.5, 117.0)], 0.16, 8 if stufe == 0 else 5)


def altbau(n, stufe):
    """Altbau hinter der Terrasse: Ziegeldach zum Tal, flacher Rücken, Gauben, Schornsteine"""
    a, b, wt, wh, tr = -9.7, 14.6, -8.3, -22.0, 111.75
    w = O.waende(a, b, wh, wt)
    R, L = w[0]
    fe = [f(1.9 + 2.75 * i, y, 1.55, 1.75, rahmen="Fensterweiss", gewaende="Werkstein", senk=(0.5,), quer=0.68, breit=0.12) for i in range(4) for y in (108.9,)]
    fassade(n, P, R, [(0, 101.5), (L, 101.5)], [(0, tr), (L, tr)], fe, stufe, st(0.3, 0.0), 2)
    for i in (1, 2, 3):
        R, L = w[i]
        oben = [(0, 114.6), (L, 114.6)] if i == 2 else [(0, tr), (6.2, 114.7), (L, 114.7)] if i == 1 else [(0, 114.7), (L - 6.2, 114.7), (L, tr)]
        xs = np.arange(2.2, L - 1.2, 3.1)
        fassade(n, P, R, [(0, 100.0), (L, 100.0)], oben, [g(x, y, 1.25, 1.6, glas="GlasGardine") for x in xs for y in ((102.6, 105.8, 109.0, 112.2) if i == 2 else (109.0,))], stufe, st(0.3, 0.0), i)
    platte(n, "Dachbahn", a, b, wh, -14.3, 114.66)
    if stufe < 2:
        for i in (1, 2, 3):
            R, L = w[i]
            x0, x1 = {1: (6.2, L), 2: (0, L), 3: (0, L - 6.2)}[i]
            n.quader("Zink", R.p((x0 + x1) / 2, 114.72, -0.05), (x1 - x0, 0.14, 0.35), R.u, UP, st(0.4, 0.0))
        gelaender(n, "StahlDunkel", [O.p(b - 0.3, -14.6, 114.7), O.p(b - 0.3, wh + 0.3, 114.7), O.p(a + 4, wh + 0.3, 114.7)], 1.0, 1.9, 0.0, stufe, (1.0, 0.5))
    # Dachfläche zum Tal
    s = (114.95 - tr) / (-8.0 + 14.3)
    y = lambda u, w: tr + s * (-7.9 - w)          # noqa: E731
    dachflaeche(n, Z, [O.p(a - 0.3, -7.6, y(0, -7.6)), O.p(b + 0.2, -7.6, y(0, -7.6)), O.p(b + 0.2, -14.35, y(0, -14.35)), O.p(a - 0.3, -14.35, y(0, -14.35))], dick=0.14, unter="Putz", rand="Zink")
    if stufe < 2:
        n.stab("Zink", O.p(a - 0.3, -7.55, y(0, -7.6) - 0.05), O.p(b + 0.2, -7.55, y(0, -7.6) - 0.05), kasten_profil(0.14, 0.12), UP)
        for u in (-4.6, -2.6):          # Dachfenster
            q = [O.p(u - 0.65, -12.0, y(0, -12.0) + 0.06), O.p(u + 0.65, -12.0, y(0, -12.0) + 0.06), O.p(u + 0.65, -13.2, y(0, -13.2) + 0.06), O.p(u - 0.65, -13.2, y(0, -13.2) + 0.06)]
            n.vieleck("GlasHaus", q, (1, 0, 0.9, 1), None, UP)
    for u in (-3.9, -0.6):
        gaube(n, O, u, -8.9, (0, 1), 111.95, 2.0, 1.5, y, stufe, P, 0.0, True)
    for u, w_, h, br in ((-7.2, -13.0, 116.3, 1.4), (4.2 - 2.3, -15.0, 116.4, 1.1), (11.8, -13.2, 116.0, 1.5)):
        n.quader(Z, O.p(u, w_, 114.2), (br, 2 * (h - 114.2), 0.9), E, UP, st(0.5), ohne=("-y",))
    # Walmdachflügel im Nordwesten
    a, b, c, d, tr = -18.9, -9.7, -21.0, -13.2, 108.0
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):
        if i != 1:
            fassade(n, P, R, [(0, 101.5), (L, 101.5)], [(0, tr), (L, tr)], [f(x, 104.4, 1.2, 1.7, rahmen="Fensterweiss", breit=0.16) for x in np.arange(1.7, L - 1, 2.6)], stufe, st(0.3, 0.0), i)
            for x, s in ((0, 1), (L, -1)):
                if stufe < 2:
                    eckquader(n, R, x, s, 101.8, tr - 0.2, stufe)
    e, m, fi = 0.5, (c + d) / 2, 113.9
    k = [(a - e, d + e), (b, d + e), (b, c - e), (a - e, c - e)]
    h = (d - c) / 2 + e
    dachflaeche(n, Z, [O.p(*k[0], tr), O.p(*k[1], tr), O.p(b, m, fi), O.p(a - e + h, m, fi)], dick=0.12, unter="Bretter", rand="Zink")
    dachflaeche(n, Z, [O.p(*k[2], tr), O.p(*k[3], tr), O.p(a - e + h, m, fi), O.p(b, m, fi)], dick=0.12, unter="Bretter", rand="Zink")
    dachflaeche(n, Z, [O.p(*k[3], tr), O.p(*k[0], tr), O.p(a - e + h, m, fi)], dick=0.12, unter="Bretter", rand="Zink")
    q = lambda u, w: O.p(u, w, tr + (fi - tr) / h * (d + e - w) + 0.07)          # noqa: E731
    n.vieleck("GlasHaus", [q(-15.0, -14.3), q(-11.0, -14.3), q(-11.0, -15.6), q(-15.0, -15.6)], (1, 0, 0.9, 1), None, UP)


def zinnenturm(n, stufe):
    a, b, c, d = -12.8, -9.5, -21.2, -17.7
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):
        x = L / 2
        fe = [f(x + s, 118.85, 0.42, 0.95, "bogen", gewaende="Werkstein", rahmen="Fensterweiss", glas="GlasHaus", senk=(), quer=0, breit=0.10) for s in (-0.75, 0.0, 0.75)]
        fe += [f(x, 115.2, 0.6, 1.15, "bogen", gewaende="Werkstein", rahmen="Fensterweiss", glas="GlasHaus", senk=(), quer=0.5, breit=0.18), f(x, 111.9, 0.6, 0.9, gewaende="Werkstein", rahmen="Fensterweiss", glas="GlasHaus", senk=(), quer=0, breit=0.12)]
        fassade(n, P, R, [(0, 104.0), (L, 104.0)], [(0, 121.2), (L, 121.2)], fe, stufe, st(0.35, 0.0), i)
        for u, s in ((0, 1), (L, -1)):
            eckquader(n, R, u, s, 104.0, 120.4, stufe, "Werkstein", 0.62, 0.42)
        if stufe < 2:
            for j in range(6 if stufe == 0 else 4):          # Konsolen unter dem Umgang
                k = 6 if stufe == 0 else 4
                prisma(n, "Werkstein", type(R)(R.p(L * (j + 0.5) / k, 0, 0), -R.a), [(-0.5, 121.2), (-0.5, 121.0), (0.02, 120.35), (0.02, 121.2)], -0.13, 0.13, st(0.5, 0.0), True)
    t = 0.55
    n.quader("Werkstein", O.p((a + b) / 2, (c + d) / 2, 121.35), (b - a + 2 * t, 0.30, d - c + 2 * t), E, UP, st(0.55, 0.0))
    for R, L in O.waende(a - t, b + t, c - t, d + t):
        n.quader(P, R.p(L / 2, 121.95, 0.14), (L, 0.90, 0.24), R.u, UP, st(0.45, 0.0), ohne=("-y",))
        n.quader("Werkstein", R.p(L / 2, 122.45, 0.14), (L, 0.12, 0.34), R.u, UP, st(0.5, 0.0))
        if stufe == 0:
            for j in range(9):
                n.quader("Werkstein", R.p(L * (j + 0.5) / 9, 121.95, -0.01), (0.12, 0.8, 0.06), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        if stufe < 2:
            gelaender(n, "StahlDunkel", [R.p(0.3, 122.5, 0.14), R.p(L - 0.3, 122.5, 0.14)], 0.65, 1.0, 0.0, stufe, (1.0, 0.5))
        n.quader("Werkstein", R.p(0.17, 122.4, 0.17), (0.52, 1.8, 0.52), R.u, UP, st(0.5, 0.0), ohne=("-y",))
        n.quader("Werkstein", R.p(0.17, 123.35, 0.17), (0.62, 0.14, 0.62), R.u, UP, st(0.5, 0.0))
    n.rohr("StahlDunkel", [O.p(-12.0, -20.4, 122.0), O.p(-12.0, -20.4, 125.4)], 0.03, 5)


def vorbauten(n, stufe):
    """Rundturm, Gaststube mit Blechdach, Glasanbau, Terrasse mit Stützmauer"""
    m, r = (-8.85, -8.3), 2.5
    t = np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8
    ring = [(m[0] + r * np.cos(x), m[1] - r * np.sin(x)) for x in t]
    for i in range(8):
        p, q = ring[i], ring[(i + 1) % 8]
        R, L = zwischen(O.xz(*p), O.xz(*q))
        if (O.xz(*p) + O.xz(*q)) @ R.a[[0, 2]] < 2 * O.xz(*m) @ R.a[[0, 2]]:
            R, L = zwischen(O.xz(*q), O.xz(*p))
        fassade(n, P, R, [(0, 101.5), (L, 101.5)], [(0, 111.2), (L, 111.2)], [f(L / 2, 108.7, 0.85, 1.75, rahmen="Fensterweiss", breit=0.12)], stufe, st(0.3, 0.0), i)
        n.quader("Werkstein", R.p(L / 2, 111.1, -0.10), (L + 0.3, 0.28, 0.30), R.u, UP, st(0.4, 0.0), ohne=("-z",))
    rg = [O.xz(*p) for p in ring]
    x, y = rg[1] - rg[0], rg[2] - rg[1]
    rg = rg[::-1] if x[0] * y[1] - x[1] * y[0] > 0 else rg
    helm(n, "Schiefer", rg, O.xz(*m), [(1.16, 111.2), (1.0, 111.55), (0.80, 112.5), (0.48, 113.4), (0.12, 113.95), (0.0, 114.0)])
    c = O.xz(*m)
    dreh(n, "Zink", (c[0], c[1]), [(0.22, 113.8), (0.08, 114.2), (0.16, 114.4), (0.02, 114.6), (0.0, 115.3)], 6 if stufe == 0 else 4, st(0.4, 0.0))
    # Gaststube unter flach geneigtem Blechdach
    a, b, wv, wh = -15.0, -0.9, -1.6, -8.3
    for p, q, mm in (((a, wv), (b, wv), 9), ((a, wh - 4.9), (a, wv), 0)):
        R, L = O.wand(p, q)
        s = L / max(mm, 1)
        fassade(n, P, R, [(0, 101.5), (L, 101.5)], [(0, 106.6), (L, 106.6)], [g(s * (j + 0.5), 102.6, s - 0.22, 3.2, senk=(0.5,), quer=0.62, glas="GlasGast") for j in range(mm)], stufe, st(0.3, 0.0), 4)
    y = lambda w: 106.75 + (wv + 0.7 - w) * 0.24          # noqa: E731
    dachflaeche(n, "ZinkDach", [O.p(a - 0.4, wv + 0.7, y(wv + 0.7)), O.p(b, wv + 0.7, y(wv + 0.7)), O.p(b, wh, y(wh)), O.p(a - 0.4, wh, y(wh))], dick=0.12, unter="Bretter", rand="Zink")
    dachflaeche(n, "ZinkDach", [O.p(a - 0.4, wh, y(wh)), O.p(-9.7, wh, y(wh)), O.p(-9.7, -13.2, y(wh) + 0.05), O.p(a - 0.4, -13.2, y(wh) + 0.05)], dick=0.12, unter="Bretter", rand="Zink")
    # Glasanbau vor dem Neubau
    for i, (R, L) in enumerate(O.waende(-4.3, -0.9, -1.6, 6.8)):
        if i in (0, 3):
            mm = 3 if i == 0 else 6
            s = L / mm
            fassade(n, "Fensterweiss", R, [(0, 101.5), (L, 101.5)], [(0, 107.0), (L, 107.0)], [g(s * (j + 0.5), y0, s - 0.16, h, senk=(), quer=0, glas="GlasGast", tiefe=0.08) for j in range(mm) for y0, h in ((102.7, 1.85), (104.7, 1.0), (105.85, 0.85))], stufe, st(0.3, 0.0), i)
    platte(n, "ZinkDach", -4.5, -0.7, -1.6, 7.0, 107.05)
    n.quader("Zink", O.p(-2.6, 7.0, 107.0), (3.8, 0.16, 0.12), E, UP, st(0.4, 0.0))
    # Terrasse
    R, L = O.wand((-20.5, 7.75), (0.35, 7.75))
    n.vieleck("Bruchstein", [R.p(0, 93.5, 0), R.p(L, 93.5, 0), R.p(L, TE, 0), R.p(0, TE, 0)], st(0.6), None, R.a)
    R2, L2 = O.wand((-20.5, -6.0), (-20.5, 7.75))
    n.vieleck("Bruchstein", [R2.p(0, 97.0, 0), R2.p(L2, 95.0, 0), R2.p(L2, TE, 0), R2.p(0, TE, 0)], st(0.6), None, R2.a)
    platte(n, "Granit", -20.5, 0.35, -1.6, 7.75, TE, st(0.5, 1.0))
    platte(n, "Granit", -20.5, -15.0, -6.0, -1.6, TE, st(0.5, 1.0))
    n.quader(P, R.p(L / 2, TE - 0.12, -0.06), (L, 0.50, 0.24), R.u, UP, st(0.35, 0.0), ohne=("-z",))
    if stufe < 2:
        gelaender(n, "StahlDunkel", [O.p(-20.4, -5.9, TE), O.p(-20.4, 7.65, TE), O.p(-0.9, 7.65, TE)], 1.05, 1.5, 0.14, stufe, (1.0,), 0.022)
        for u, w in ((-18.4, 5.8), (-13.2, 5.8), (-5.4, 5.8), (-15.8, 2.2), (-10.4, 2.2)):
            p = O.p(u, w, 0)
            dreh(n, "Markise", (p[0], p[2]), [(0.10, TE + 1.0), (0.22, TE + 1.1), (0.15, TE + 2.5), (0.04, TE + 2.95), (0.0, TE + 3.0)], 7 if stufe == 0 else 4, st(0.4, 0.0))
            n.rohr("StahlDunkel", [O.p(u, w, TE), O.p(u, w, TE + 1.1)], 0.03, 5, enden=False)
            if stufe == 0:
                for du in (-1.3, 1.3):          # Tisch mit vier Stühlen
                    n.quader("Fensterweiss", O.p(u + du, w, TE + 0.73), (0.85, 0.04, 0.85), E, UP, st(0.3, 0.0))
                    n.rohr("Eisengrau", [O.p(u + du, w, TE), O.p(u + du, w, TE + 0.72)], 0.03, 5, enden=False)
                    for x, z in ((0.75, 0), (-0.75, 0), (0, 0.75), (0, -0.75)):
                        n.quader("Eisengrau", O.p(u + du + x, w + z, TE + 0.44), (0.42, 0.04, 0.42), E, UP, st(0.3, 0.0))
                        n.quader("Eisengrau", O.p(u + du + x * 1.25, w + z * 1.25, TE + 0.66), (0.06 if x else 0.42, 0.46, 0.42 if x else 0.06), E, UP, st(0.3, 0.0))
                        n.quader("Eisengrau", O.p(u + du + x, w + z, TE + 0.21), (0.05, 0.42, 0.05), E, UP, st(0.3, 0.0), ohne=("+y", "-y"))


def suedost(n, stufe):
    """Flacher Flügel mit Bullaugen, Stahlpergola und gläsernes Treppenhaus"""
    a, b, c, d, y = -4.2, 19.4, -28.1, -11.0, 108.15
    w = O.waende(a, b, c, d)
    R, L = w[1]
    xs = [2.2 + 1.55 * i for i in range(9)]
    fassade(n, KG, R, [(0, 98.0), (L, 98.0)], [(0, y), (L, y)], [g(x, 101.6, 1.5, 2.2) for x in (2.2, 4.4, 7.6, 9.8, 13.0, 15.2)], stufe, st(0.4, 1.0), 3)
    k = np.linspace(0, 2 * np.pi, 13 if stufe == 0 else 9)[:-1]
    for x in xs:
        if stufe == 2:
            n.quader("GlasHaus", R.p(x, 106.4, -0.02), (0.7, 0.7, 0.04), R.u, UP, (1, 0, 0.5, 1), ohne=("-z",))
            continue
        n.vieleck("GlasHaus", [R.p(x + 0.40 * np.cos(t), 106.4 + 0.40 * np.sin(t), -0.03) for t in k], (1, 0, (x * 0.37) % 1, 1), None, R.a)
        l = [R.p(x + 0.46 * np.cos(t), 106.4 + 0.46 * np.sin(t), -0.03) for t in k]
        n.zug("Fensterweiss", l + l[:2], kasten_profil(0.12, 0.08), R.a, enden=False)
    n.quader("Zink", R.p(L / 2, y, -0.04), (L + 0.1, 0.2, 0.3), R.u, UP, st(0.4, 0.0), ohne=("-z",))
    R, L = w[2]
    fassade(n, KG, R, [(0, 99.5), (L, 99.5)], [(0, y), (L, y)], [g(x, yy, 1.4, 1.7) for x in np.arange(2.0, L - 1, 3.0) for yy in (101.6, 105.0)], stufe, st(0.4, 1.0), 4)
    R, L = w[3]
    fassade(n, KG, R, [(0, 99.5), (L, 99.5)], [(0, y), (L, y)], [], stufe, st(0.4, 1.0), 4)
    platte(n, "Dachbahn", a, b, c, d, y)
    if stufe < 2:
        gelaender(n, "StahlDunkel", [O.p(b - 0.25, d, y), O.p(b - 0.25, c + 0.25, y), O.p(a + 0.25, c + 0.25, y)], 1.05, 1.9, 0.0, stufe, (1.0, 0.5))
    # Pergola: geknickte Stahlrahmen, je Feld ein anderer First
    rm = lambda i: [(b - 0.3, y + 0.05), (b - 0.5, y + 1.9), (b - 2.4 - 0.5 * (i % 2), y + 3.5 - 0.7 * ((i // 2) % 2)), (b - 5.2, y + 2.6), (b - 5.2, y + 0.05)]          # noqa: E731
    ws = np.linspace(-27.6, -12.6, 11 if stufe == 0 else 6)
    P_ = [[O.p(u, w_, h) for u, h in rm(i if stufe == 0 else 2 * i)] for i, w_ in enumerate(ws)]
    for i, l in enumerate(P_):
        n.zug("StahlDunkel", l, kasten_profil(0.10 if stufe < 2 else 0.2, 0.14), Q)
        if i and stufe < 2:
            for j in range(1, 4):
                n.stab("StahlDunkel", P_[i - 1][j], l[j], kasten_profil(0.08, 0.10), UP, enden=False)
                if stufe == 0 and j < 3:
                    n.stab("StahlDunkel", (P_[i - 1][j] + P_[i - 1][j + 1]) / 2, (l[j] + l[j + 1]) / 2, kasten_profil(0.05, 0.07), UP, enden=False)
    # Treppenhaus aus Glas mit Schrägdach, Rauchrohr
    a, b, c, d = 15.2, 17.9, -16.5, -12.1
    for i, (R, L) in enumerate(O.waende(a, b, c, d)):
        oben = {0: [(0, 115.2), (L, 115.2)], 1: [(0, 115.2), (L, 117.0)], 2: [(0, 117.0), (L, 117.0)], 3: [(0, 117.0), (L, 115.2)]}[i]
        if i == 1:
            n.vieleck("GlasHaus", [R.p(0, y, 0), R.p(L, y, 0), R.p(L, 117.0, 0), R.p(0, 115.2, 0)], (1, 0, 0.55, 1), None, R.a)
            if stufe < 2:
                for x in (0.05, L / 3, 2 * L / 3, L - 0.05):
                    n.stab("Zink", R.p(x, y, -0.03), R.p(x, 115.2 + 1.8 * x / L, -0.03), kasten_profil(0.10, 0.08), R.a, enden=False)
                for j in range(9 if stufe == 0 else 5):
                    yy = y + 0.1 + j * (6.9 / (8 if stufe == 0 else 4))
                    n.stab("Zink", R.p(0, yy, -0.03), R.p(L, yy, -0.03), kasten_profil(0.08, 0.08), R.a, enden=False)
        else:
            fassade(n, P, R, [(0, y), (L, y)], oben, [], stufe, st(0.3, 0.0))
    dachflaeche(n, "Zink", [O.p(a - 0.15, d + 0.15, 115.2), O.p(b + 0.15, d + 0.15, 115.2), O.p(b + 0.15, c - 0.15, 117.05), O.p(a - 0.15, c - 0.15, 117.05)], dick=0.12, unter="Zink", rand="Zink")
    n.rohr("Zink", [O.p(17.4, -17.0, y), O.p(17.4, -17.0, 118.2)], 0.22, 8 if stufe == 0 else 5)


def main():
    kn = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        n = Netz()
        for t in (neubau, altbau, zinnenturm, vorbauten, suedost):
            t(n, stufe)
        kn["luisenhof_" + nm] = n
    n = Netz()
    for a, b, c, d, y0, y1 in ((0.3, 17.6, -11, 7.7, 93, 111.4), (-1.0, 19.7, -11.6, 9.5, 101.3, 103.0), (-1.0, 19.7, -11.6, 9.5, 106.9, 108.8), (-9.7, 14.6, -22, -8.3, 100, 114.6), (-18.9, -9.7, -21, -13.2, 101, 110), (-12.8, -9.5, -21.2, -17.7, 101, 122.5), (-15, -0.9, -13.2, -1.6, 101, 107), (-4.3, -0.9, -1.6, 6.8, 101, 107), (-4.2, 19.4, -28.1, -11, 98, 108.15), (-20.5, 0.35, -1.6, 7.75, 93.5, TE), (-20.5, -15.0, -6.0, -1.6, 97, TE), (15.2, 17.9, -16.5, -12.1, 108, 116)):
        n.quader("Kollision", O.p((a + b) / 2, (c + d) / 2, (y0 + y1) / 2), (b - a, y1 - y0, d - c), E, UP, ohne=("-y",))
    for p, q in (((-20.4, 7.65), (-0.9, 7.65)), ((-20.4, -5.9), (-20.4, 7.65))):          # Geländer der Terrasse
        R, L = O.wand(p, q)
        n.quader("Kollision", R.p(L / 2, TE + 0.52, 0), (L, 1.05, 0.08), R.u, UP, ohne=("-y",))
    kn["luisenhof_kollision"] = n
    schreibe(os.path.join(ZIEL, "pl_luisenhof.glb"), kn)


if __name__ == "__main__":
    main()
