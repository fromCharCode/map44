"""Häuser aus Wandebenen: Fassaden mit Fenstern, Fachwerk, Dächer. Alle Höhen absolut (y im Spiel), Wände von außen gesehen links nach rechts."""
import json
import os

import numpy as np

from bau import Rahmen, UP, bogen, dreh, eck, fenster, leibung, st, wand, zwischen
from lib import GITTER, Netz, eins, kasten_profil, schreibe, v
from sb_tal import kranz

ORDNER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(ORDNER, "../../../godot/assets/models/loschwitz")


class Ort:
    """Hausrahmen: Nullpunkt und Richtung in Spielkoordinaten, u längs, w nach rechts davon (von oben gesehen im Uhrzeigersinn)"""

    def __init__(self, p, q, null):
        d = np.array([q[0] - p[0], q[1] - p[1]], float)
        self.d = d / np.hypot(*d)
        self.n = np.array([-self.d[1], self.d[0]])
        self.o = np.array(p, float) - np.array(null, float)

    def xz(self, u, w):
        return self.o + self.d * u + self.n * w

    def p(self, u, w, y):
        a = self.xz(u, w)
        return v(a[0], y, a[1])

    def ring(self, u0, u1, w0, w1):
        """Rechteck für umlauf() und wand(). Wände: 0 an w1 (x = u - u0), 1 an u1 (x = w1 - w), 2 an w0 (x = u1 - u), 3 an u0 (x = w - w0)"""
        return [self.xz(u0, w1), self.xz(u1, w1), self.xz(u1, w0), self.xz(u0, w0)]

    def waende(self, u0, u1, w0, w1):
        r = self.ring(u0, u1, w0, w1)
        return [zwischen(r[i], r[(i + 1) % 4]) for i in range(4)]

    def wand(self, a, b):
        """Rahmen und Länge der Wand von (u, w) nach (u, w), von außen gesehen links nach rechts"""
        return zwischen(self.xz(*a), self.xz(*b))


def eckquader(n, R, x, s, y0, y1, stufe, mat="Werkstein", lang=0.62, kurz=0.40):
    """Sandsteinverzahnung einer Hausecke, s: Richtung in die Wand"""
    if stufe == 2:
        n.quader(mat, R.p(x + s * 0.22, (y0 + y1) / 2, 0.02), (0.44, y1 - y0, 0.14), R.u, UP, st(0.4, 0.0), ohne=("+y", "-y"))
        return
    y, i = y0, 0
    while y < y1 - 0.1:
        h = min(0.42, y1 - y)
        w = lang if i % 2 == 0 else kurz
        n.quader(mat, R.p(x + s * (w / 2 - 0.05), y + h / 2, 0.04), (w + 0.10, h - (0.012 if stufe == 0 else 0.0), 0.18), R.u, UP, st(0.35 + 0.1 * (i % 3), 0.0), ohne=("-z",) if stufe == 0 else ("-z", "+y", "-y"))
        y += h
        i += 1


def balken(n, R, a, b, br=0.15, t=-0.02):
    n.stab("Braunholz", R.p(*a, t), R.p(*b, t), kasten_profil(br, 0.06), R.a, enden=False)


def feldrahmen(n, R, x0, x1, y0, y1):
    """Gelb gerandetes Ziegelfeld mit abgeschrägten Ecken"""
    if x1 - x0 < 0.3 or y1 - y0 < 0.22:
        return
    d = 0.10
    l = [(x0 + d, y0), (x1 - d, y0), (x1, y0 + d), (x1, y1 - d), (x1 - d, y1), (x0 + d, y1), (x0, y1 - d), (x0, y0 + d), (x0 + d, y0)]
    for a, b in zip(l[:-1], l[1:]):
        n.stab("Rahmengelb", R.p(*a, -0.004), R.p(*b, -0.004), kasten_profil(0.045, 0.012), R.a, enden=False)


def fries(n, R, x0, x1, y0, y1, m, stufe):
    """Fachwerkband mit m Feldern"""
    if stufe == 2:
        return
    for y in (y0, y1):
        balken(n, R, (x0, y), (x1, y))
    for i in range(m + 1):
        x = x0 + (x1 - x0) * i / m
        balken(n, R, (x, y0), (x, y1))
        if i < m and stufe == 0:
            feldrahmen(n, R, x + 0.15, x + (x1 - x0) / m - 0.15, y0 + 0.14, y1 - 0.14)


def dachflaeche(n, mat, p, dick=0.10, unter="Bretter", rand="Braunholz"):
    """Dachfläche mit Unterseite und Stirnbrettern; p im Umlauf"""
    p = [np.asarray(x, float) for x in p]
    nn = eins(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)))
    if nn[1] < 0:
        p, nn = p[::-1], -nn
    n.vieleck(mat, p, st(0.4, 1.0), None, nn)
    n.vieleck(unter, [x - nn * dick for x in p[::-1]], st(0.4, 0.0, 0.7), None, -nn)
    for a, b in zip(p, p[1:] + p[:1]):
        q = [a - nn * dick, b - nn * dick, b, a]
        n.vieleck(rand, q, st(0.4, 0.0))


def f(x, yb, w, h, art="recht", **k):
    """Fenster oder Tür: Mitte x, Sohle yb, lichte Breite und Höhe. art: recht, bogen (Rundbogen), stich (flacher Bogen), tuer"""
    return dict(dict(x=x, yb=yb, w=w, h=h, art=art, gewaende="Werkstein", rahmen="Fensterweiss", glas="GlasGardine", senk=(0.5,), quer=0.68, tiefe=0.18, breit=0.14), **k)


def _loch(o, stufe):
    B = 8 if stufe == 0 else 4
    if o["art"] in ("bogen", "stich"):
        s = o["w"] / 2 if o["art"] == "bogen" else o["w"] * 0.16
        return bogen(o["x"], o["w"], o["yb"] + o["h"] - s, o["yb"], s, B)
    return eck(o["x"] - o["w"] / 2, o["x"] + o["w"] / 2, o["yb"], o["yb"] + o["h"])


def fassade(n, mat, R, unten, oben, liste, stufe, farbe=st(0.3, 0.0), licht=0):
    """Wandfläche mit allen Öffnungen. unten, oben: Höhe oder Linienzug [(x, y)]"""
    loch = [_loch(o, stufe) for o in liste]
    wand(n, mat, R, unten, oben, loch if stufe < 2 else [], farbe)
    for i, (o, l) in enumerate(zip(liste, loch)):
        x0, x1 = l["oben"][0][0], l["oben"][-1][0]
        if stufe == 2:
            q = [(x1, l["yb"])] + l["oben"][::-1] + [(x0, l["yb"])]
            n.vieleck(o["glas"] if o["art"] != "tuer" else o["rahmen"], [R.p(x, y, -0.02) for x, y in q], (1, 0, 0.3, 1), None, R.a)
            continue
        g, b = o["gewaende"], o["breit"]
        leibung(n, g or mat, R, l, o["tiefe"], st(0.35, 0.0, 0.75))
        if g:
            if o["art"] == "bogen":
                kranz(n, R, l, b, 0.03, stufe, g)
            yk = l["oben"][0][1]
            for x, s in ((x0, -1), (x1, 1)):
                n.quader(g, R.p(x + s * b / 2, (l["yb"] + yk) / 2, -0.005), (b, yk - l["yb"], 0.05), R.u, UP, st(0.35, 0.0), ohne=("+y", "-y", "-z"))
            if o["art"] in ("recht", "tuer", "stich"):
                n.quader(g, R.p(o["x"], o["yb"] + o["h"] + b / 2, -0.012), (o["w"] + 2 * b, b + (0.0 if o["art"] != "stich" else 0.04), 0.064), R.u, UP, st(0.35, 0.0), ohne=("-z",))
            if o["art"] != "tuer":
                n.quader(g, R.p(o["x"], o["yb"] - 0.06, -0.04), (o["w"] + 2 * b + 0.08, 0.12, 0.16), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        w = (o["yb"] + o["h"] * o["quer"],) if o["quer"] else ()
        fenster(n, R, l, o["tiefe"] - 0.02, o["rahmen"], o["glas"], o["senk"], w, br=0.05, spr=0.04, stufe=stufe, licht=((i * 7 + licht * 5) % 11) / 11.0)
        if o["art"] == "tuer":
            n.quader(o["rahmen"], R.p(o["x"], o["yb"] + 0.45, o["tiefe"] - 0.04), (o["w"] - 0.06, 0.9, 0.05), R.u, UP, st(0.3, 0.0), ohne=("-z",))


def sattel(n, O, u0, u1, w0, w1, first, steil, ug, ut, mat="Schiefer", walm=(0.0, 0.0), stufe=0, zink="Zink", **k):
    """Satteldach mit First längs u. ug, ut: Überstand an Giebel und Traufe. walm: Höhe des Krüppelwalms je Ende (über alles: ganzer Walm)"""
    m, h = (w0 + w1) / 2, (w1 - w0) / 2 + ut
    a, b = u0 - ug, u1 + ug
    yt = first - steil * h
    wa, wb = (min(x, first - yt) for x in walm)
    # Firstenden und Ansatzpunkte des Krüppelwalms: gleiche Neigung wie das Hauptdach
    fa, fb = a + wa / steil, b - wb / steil
    for s in (-1, 1):
        q = [O.p(a, m + s * h, yt)]
        if wa:
            q += [O.p(a, m + s * wa / steil, first - wa)] if wa < first - yt - 1e-6 else []
        q += [O.p(fa, m, first), O.p(fb, m, first)]
        if wb:
            q += [O.p(b, m + s * wb / steil, first - wb)] if wb < first - yt - 1e-6 else []
        q += [O.p(b, m + s * h, yt)]
        dachflaeche(n, mat, q, **k)
        if stufe < 2:
            n.zug(zink, [O.p(a, m + s * (h + 0.05), yt - 0.03), O.p(b, m + s * (h + 0.05), yt - 0.03)], kasten_profil(0.13, 0.11))
    for e, x, fx in ((a, wa, fa), (b, wb, fb)):
        if x:
            dachflaeche(n, mat, [O.p(e, m - x / steil, first - x), O.p(e, m + x / steil, first - x), O.p(fx, m, first)], **k)
    if stufe < 2 and fb > fa:
        n.zug(zink, [O.p(fa, m, first + 0.03), O.p(fb, m, first + 0.03)], kasten_profil(0.20, 0.06))
    return yt


def giebel(u, first, steil, m, h, walm=0.0):
    """Giebelumriss [(x, y)] für fassade(): x von m - h bis m + h unter der Dachfläche"""
    if walm:
        return [(m - h, first - steil * h), (m - walm / steil, first - walm), (m + walm / steil, first - walm), (m + h, first - steil * h)]
    return [(m - h, first - steil * h), (m, first), (m + h, first - steil * h)]


def sprossenwand(n, R, x0, x1, y0, y1, m, stufe, holz="Braunholz", bruest=0.8, quer=None, glas="GlasHaus", dick=0.09):
    """Verglaste Holzwand mit geschlossener Brüstung: m Felder"""
    if stufe == 2:
        n.vieleck(holz, [R.p(x, y, 0) for x, y in ((x0, y0), (x1, y0), (x1, y0 + bruest), (x0, y0 + bruest))], st(0.4, 0.0), None, R.a)
        n.vieleck(glas, [R.p(x, y, 0) for x, y in ((x0, y0 + bruest), (x1, y0 + bruest), (x1, y1), (x0, y1))], (1, 0, 0.4, 1), None, R.a)
        return
    n.vieleck(glas, [R.p(x, y, 0.05) for x, y in ((x0, y0 + bruest), (x1, y0 + bruest), (x1, y1), (x0, y1))], (1, 0, 0.35, 1), None, R.a)
    n.quader(holz, R.p((x0 + x1) / 2, y0 + bruest / 2, 0.05), (x1 - x0, bruest, 0.08), R.u, UP, st(0.4, 0.0))
    for y in [y0 + bruest, y1] + ([quer] if quer else []):
        n.stab(holz, R.p(x0, y, 0.03), R.p(x1, y, 0.03), kasten_profil(dick * (0.6 if y == quer else 1), 0.09), R.a, enden=False)
    for i in range(m + 1):
        x = x0 + (x1 - x0) * i / m
        n.stab(holz, R.p(x, y0, 0.03), R.p(x, y1, 0.03), kasten_profil(dick if i % 3 == 0 or m < 4 else dick * 0.55, 0.09), R.a, enden=False)


def walmdach(n, O, u0, u1, w0, w1, first, steil, ueber, mat="Schiefer", stufe=0, zink="Zink", **k):
    """Walmdach über einem Rechteck, First längs der langen Seite. first: Höhe, wenn die Flächen sich in der Mitte treffen"""
    a, b, c, d = u0 - ueber, u1 + ueber, w0 - ueber, w1 + ueber
    h = min(b - a, d - c) / 2
    yt = first - steil * h
    p = [O.p(a, c, yt), O.p(b, c, yt), O.p(b, d, yt), O.p(a, d, yt)]
    if b - a >= d - c:
        g = [O.p(a + h, (c + d) / 2, first), O.p(b - h, (c + d) / 2, first)]
        fl = [[p[0], p[1], g[1], g[0]], [p[1], p[2], g[1]], [p[2], p[3], g[0], g[1]], [p[3], p[0], g[0]]]
    else:
        g = [O.p((a + b) / 2, c + h, first), O.p((a + b) / 2, d - h, first)]
        fl = [[p[0], p[1], g[0]], [p[1], p[2], g[1], g[0]], [p[2], p[3], g[1]], [p[3], p[0], g[0], g[1]]]
    for q in fl:
        q = [x for i, x in enumerate(q) if np.linalg.norm(x - q[i - 1]) > 1e-3]
        dachflaeche(n, mat, q, **k)
    if stufe < 2:
        for i in range(4):
            n.stab(zink, p[i] - UP * 0.03, p[(i + 1) % 4] - UP * 0.03, kasten_profil(0.12, 0.11), UP)
        for i in range(4):
            n.stab(zink, p[i] + UP * 0.03, g[0 if (i in (0, 3) if b - a >= d - c else i in (0, 1)) else 1] + UP * 0.03, kasten_profil(0.14, 0.05), UP, enden=False)
        if np.linalg.norm(g[1] - g[0]) > 0.1:
            n.stab(zink, g[0] + UP * 0.03, g[1] + UP * 0.03, kasten_profil(0.16, 0.05), UP)
    return yt


def strebe(n, R, a, b, bauch, stufe, br=0.13):
    """Geschwungene Strebe von a nach b, bauch: seitlicher Ausschlag des S-Bogens"""
    k = 6 if stufe == 0 else 3
    a, b = np.array(a, float), np.array(b, float)
    q = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
    l = [a + (b - a) * t + q * bauch * np.sin(2 * np.pi * t) for t in np.linspace(0, 1, k + 1)]
    n.zug("Braunholz", [R.p(x, y, -0.018) for x, y in l], kasten_profil(br, 0.05), R.a, enden=False)


def holzwerk(n, R, pfosten, riegel, streben, stufe, br=0.17):
    """Fachwerk: pfosten [(x, y0, y1)], riegel [(x0, x1, y)], streben [(xa, ya, xb, yb, bauch)]"""
    for x0, x1, y in riegel:
        if stufe < 2 or x1 - x0 > 3:
            balken(n, R, (x0, y), (x1, y), br if stufe < 2 else 0.24)
    if stufe == 2:
        pfosten = pfosten[::2]
    for x, y0, y1 in pfosten:
        balken(n, R, (x, y0), (x, y1), br if stufe < 2 else 0.22)
    if stufe < 2:
        for xa, ya, xb, yb, c in streben:
            strebe(n, R, (xa, ya), (xb, yb), c, stufe)


def spitze(n, p, h, stufe, r=0.42):
    """Geschweifte Zinkspitze mit Kugel und Wetterdorn; p: Punkt auf dem First"""
    m = (p[0], p[2])
    y = p[1]
    if stufe == 2:
        dreh(n, "Zink", m, [(r, y - 0.25), (r * 0.25, y + h * 0.4), (0.0, y + h * 0.8)], 4, st(0.4, 0.0))
        return
    dreh(n, "Zink", m, [(r * 1.25, y - 0.45), (r * 0.62, y), (r * 0.3, y + h * 0.28), (r * 0.17, y + h * 0.5), (r * 0.36, y + h * 0.53), (r * 0.1, y + h * 0.58), (r * 0.07, y + h * 0.70), (r * 0.2, y + h * 0.74), (0.02, y + h * 0.79), (0.0, y + h)],
         10 if stufe == 0 else 6, st(0.4, 0.0))


def gaube(n, O, u, w, richt, y0, br, ho, dach, stufe, wand_="Schiefer", spitz=0.9, flach=False, glas=None):
    """Dachgaube mit Zeltdach. u, w: Mitte der Stirnfläche; richt: Blickrichtung (du, dw); y0: Sohle; dach(u, w): Höhe der Dachfläche dahinter"""
    du, dw = richt
    e = np.array([-dw, du], float)          # nach rechts von außen gesehen im Rahmen u, w
    c = lambda s, t: (u + e[0] * s - du * t, w + e[1] * s - dw * t)          # noqa: E731
    k = 0.0
    while dach(*c(0, k)) < y0 + ho + 0.2 and k < 5:
        k += 0.1
    a, b = c(-br / 2, 0), c(br / 2, 0)
    R, L = O.wand(a, b)
    if O.p(*c(0, 1), 0) @ R.a > O.p(*c(0, 0), 0) @ R.a:
        a, b = b, a
        R, L = O.wand(a, b)
    fl = f(L / 2, y0 + 0.18 if glas is None else y0 + ho * 0.32, glas or L - 0.36, ho - 0.32 if glas is None else ho * 0.55, gewaende=None, rahmen="Fensterweiss", senk=(0.5,), quer=0.0, tiefe=0.10)
    fassade(n, wand_, R, [(0, y0 - 0.5), (L, y0 - 0.5)], [(0, y0 + ho), (L, y0 + ho)], [fl], stufe, st(0.4, 1.0), 2)
    for s in (-1, 1):
        q = [O.p(*c(s * br / 2, 0), y0 - 0.6), O.p(*c(s * br / 2, k), y0 + ho - 0.1), O.p(*c(s * br / 2, k), y0 + ho), O.p(*c(s * br / 2, 0), y0 + ho)]
        nn = np.cross(q[1] - q[0], q[2] - q[0])
        aus = O.p(*c(s, 0), 0) - O.p(*c(0, 0), 0)
        n.vieleck(wand_, q if nn @ aus > 0 else q[::-1], st(0.4, 1.0))
    x, ys = 0.28, y0 + ho - 0.05
    ecken = [O.p(*c(-br / 2 - x, -x), ys), O.p(*c(br / 2 + x, -x), ys), O.p(*c(br / 2 + x, k + 0.6), ys), O.p(*c(-br / 2 - x, k + 0.6), ys)]
    t = O.p(*c(0, br / 2), ys + br * (0.28 if flach else 0.62))
    for i in range(4):
        dachflaeche(n, "Schiefer", [ecken[i], ecken[(i + 1) % 4], t], dick=0.05)
    if spitz:
        spitze(n, t, spitz, stufe, 0.20)


def ebene(p, q, r):
    """Höhenfunktion y(u, w) der Ebene durch drei Punkte (u, w, y)"""
    A = np.array([[x[0], x[1], 1.0] for x in (p, q, r)])
    k = np.linalg.solve(A, np.array([x[2] for x in (p, q, r)]))
    return lambda u, w: float(k[0] * u + k[1] * w + k[2])


def prisma(n, mat, R, pts, t0, t1, farbe=st(0.4, 0.0), hinten=False):
    """Ebenes Vieleck [(x, y)] in der Wand, von t0 (vorn) bis t1 (hinten) ausgezogen. Umlauf gegen den Uhrzeigersinn von außen gesehen"""
    n.vieleck(mat, [R.p(x, y, t0) for x, y in pts], farbe, None, R.a)
    if hinten:
        n.vieleck(mat, [R.p(x, y, t1) for x, y in pts[::-1]], farbe, None, -R.a)
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        n.vieleck(mat, [R.p(a, b, t0), R.p(a, b, t1), R.p(c, d, t1), R.p(c, d, t0)], farbe)


def verdachung(n, R, x, y, w, art, stufe, mat="Werkstein", vor=0.20):
    """Fensterverdachung über der Öffnung: gerade, dreieck oder segment. y: Unterkante"""
    if stufe == 2:
        return
    n.quader(mat, R.p(x, y + 0.07, -vor / 2), (w, 0.14, vor), R.u, UP, st(0.5, 0.0), ohne=("-z",))
    if art == "dreieck":
        prisma(n, mat, R, [(x - w / 2, y + 0.14), (x + w / 2, y + 0.14), (x, y + 0.14 + w * 0.24)], -vor * 0.8, 0.0, st(0.5, 0.0))
    elif art == "segment":
        a = np.linspace(0, np.pi, 9 if stufe == 0 else 5)
        prisma(n, mat, R, [(x + w / 2 * np.cos(t), y + 0.14 + w * 0.27 * np.sin(t)) for t in a], -vor * 0.8, 0.0, st(0.5, 0.0))


def helm(n, mat, ring, m, profil, farbe=st(0.4, 0.0)):
    """Dach über einem Vieleck: profil [(Maßstab, y)] von unten nach oben, ring im Umlauf wie bei umlauf(), m: Mitte (x, z)"""
    m = np.asarray(m, float)
    p = [np.asarray(q, float) - m for q in ring]
    for (a, y0), (b, y1) in zip(profil[:-1], profil[1:]):
        for i in range(len(p)):
            q, r = p[i], p[(i + 1) % len(p)]
            f4 = [v(m[0] + c[0] * s, y, m[1] + c[1] * s) for c, s, y in ((q, a, y0), (r, a, y0), (r, b, y1), (q, b, y1))]
            f4 = [x for j, x in enumerate(f4) if np.linalg.norm(x - f4[j - 1]) > 1e-4]
            if len(f4) > 2:
                n.vieleck(mat, f4, farbe)


def baluster(n, punkte, stufe, mat="Werkstein", hoch=0.95, abstand=0.34):
    """Steinbrüstung mit Balustern auf einem Linienzug aus Raumpunkten"""
    P = [np.asarray(p, float) for p in punkte]
    for a, b in zip(P[:-1], P[1:]):
        L = float(np.linalg.norm(b - a))
        e = eins(b - a)
        for y, h, t in ((0.07, 0.14, 0.26), (hoch - 0.08, 0.16, 0.30)):
            n.quader(mat, (a + b) / 2 + UP * y, (L + 0.12, h, t), e, UP, st(0.55, 0.0))
        m = max(2, int(L / (abstand if stufe == 0 else abstand * 2.6)))
        for i in range(m + 1):
            c = a + (b - a) * i / m
            if i in (0, m):
                n.quader(mat, c + UP * hoch / 2, (0.26, hoch - 0.1, 0.26), e, UP, st(0.55, 0.0), ohne=("+y", "-y"))
            elif stufe == 0:
                dreh(n, mat, (c[0], c[2]), [(0.045, c[1] + 0.13), (0.10, c[1] + 0.32), (0.045, c[1] + 0.62), (0.075, c[1] + hoch - 0.14)], 6, st(0.55, 0.0))
            elif stufe == 1:
                n.quader(mat, c + UP * hoch / 2, (0.15, hoch - 0.2, 0.13), e, UP, st(0.55, 0.0), ohne=("+y", "-y"))
        if stufe == 2:
            n.quader(mat, (a + b) / 2 + UP * hoch / 2, (L, hoch - 0.2, 0.10), e, UP, st(0.7, 0.0), ohne=("+y", "-y"))


def obelisk(n, p, h, stufe, mat="Werkstein", b=0.34):
    """Obelisk oder Kugelaufsatz auf einem Giebelabsatz"""
    dreh(n, mat, (p[0], p[2]), [(b * 0.9, p[1]), (b * 0.9, p[1] + h * 0.16), (b * 0.55, p[1] + h * 0.20), (b * 0.62, p[1] + h * 0.26), (b * 0.14, p[1] + h * 0.93), (0.0, p[1] + h)], 4 if stufe else 8, st(0.55, 0.0), False)


def volutengiebel(n, R, x, b, y0, h, stufe, mat, stein="Werkstein", dick=0.40, liste=()):
    """Geschweifter Giebel: zwei Absätze mit Voluten, oben Rundabschluss. Rückgabe: Höhen der beiden Absätze"""
    y1, y2 = y0 + h * 0.46, y0 + h * 0.80
    k = 7 if stufe == 0 else 4 if stufe == 1 else 2
    l = [(-b / 2, y0), (-b / 2 + 0.01, y0 + h * 0.07)]
    l += [(-b / 2 + b * 0.19 * np.sin(t), y0 + h * 0.07 + h * 0.37 * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, k)[1:]]
    l += [(-b * 0.305, y1), (-b * 0.265, y1 + 0.01)]
    l += [(-b * 0.265 + b * 0.125 * np.sin(t), y1 + h * 0.32 * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, k)[1:]]
    l += [(-b * 0.135, y2)]
    l += [(-b * 0.125 * np.cos(t), y2 + h * 0.13 * np.sin(t) + 0.02) for t in np.linspace(0, np.pi / 2, k)]
    l = l + [(-a, c) for a, c in l[-2::-1]]
    oben = [(x + a, c) for a, c in l]
    oben = [q for i, q in enumerate(oben) if i == 0 or q[0] > oben[i - 1][0] + 1e-4]
    fassade(n, mat, R, [(oben[0][0], y0), (oben[-1][0], y0)], oben, list(liste), stufe, st(0.35, 1.0), 5)
    n.vieleck(mat, [R.p(a, c, dick) for a, c in ([(oben[0][0], y0)] + oben + [(oben[-1][0], y0)])], st(0.5), None, -R.a)
    n.zug(stein, [R.p(a, c, dick / 2 - 0.05) for a, c in oben], kasten_profil(0.16, dick + 0.16), R.a, farbe=st(0.6, 0.0))
    if stufe < 2:
        for y, w in ((y0 + 0.06, b + 0.2), (y1, b * 0.64), (y2, b * 0.34)):
            n.quader(stein, R.p(x, y, -0.05), (w, 0.16, 0.20), R.u, UP, st(0.55, 0.0), ohne=("-z",))
        for s in (-1, 1):
            for a, c, r in ((b * 0.415, y0 + h * 0.13, h * 0.055), (b * 0.215, y1 + h * 0.09, h * 0.045)):
                w = np.linspace(0, 1.5 * np.pi, 8 if stufe == 0 else 5)
                n.zug(stein, [R.p(x + s * (a - r * np.cos(t) * (1 - t / 9)), c + r * np.sin(t) * (1 - t / 9), -0.05) for t in w], kasten_profil(0.10, 0.10), R.a, farbe=st(0.6, 0.0))
    return y1, y2
