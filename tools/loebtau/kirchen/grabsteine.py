#!/usr/bin/env python3
"""Grabsteine und Grabbeete für die Annenfriedhöfe: zwölf Steinformen und zwei Beete in je drei Stufen als eine GLB.

  python3 tools/loebtau/kirchen/grabsteine.py [ziel.glb]

Knoten <form>_0 (nah), <form>_1 (mittel), <form>_2 (fern, zugleich Schattenkörper). Jede Form hat ihre mittlere Größe, das Spiel streckt
sie je Stein nur um höchstens ein Viertel, damit Fasen und Sockel nicht verzerren. Vorderseite +z, Boden y = 0, Fuß bis -0,25 m.
Eckpunkte für shaders/loebtau_grab.gdshader: COLOR = (Verdeckung, poliert, Schriftfeld, 1 Stein / 0 Beetfläche), UV = Schriftfeld 0..1.
Formen sind allgemein gehalten, keine bildet ein bestimmtes Grab nach. Braucht numpy.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[1] / "blender" / "loschwitz"))
import lib  # noqa: E402

FUSS = -0.25
F_POL, F_ROH, F_ERDE = (1, 1, 0, 1), (1, 0, 0, 1), (1, 0, 0, 0)


def bogen(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def einzug(p, f):
    """Umriss gegen den Uhrzeigersinn um f nach innen versetzt, Ecken auf Gehrung"""
    n, aus = len(p), []
    for i in range(n):
        a, b, c = (np.array(p[(i + k) % n], float) for k in (-1, 0, 1))
        u, w = lib.eins(b - a), lib.eins(c - b)
        nu, nw = np.array([-u[1], u[0]]), np.array([-w[1], w[0]])
        m = nu + nw
        aus.append(tuple(b + m * f / max(m @ nu, .35)))
    return aus


def tafel(N, um, z0, z1, fase, vorn=F_POL, rand=F_POL, schrift=None, hinten=True):
    """Stehende Platte mit Umriss um [(x, y)] zwischen z0 und z1, vorn gefast. schrift: (x0, y0, x1, y1) des Schriftfelds.
    Kanten unter 32 Grad laufen mit weichen Normalen durch, so wirken Bögen rund"""
    n = len(um)
    inn = einzug(um, fase) if fase else um
    P = [(x, y, z1) for x, y in inn]
    N.vieleck("Grab", P, vorn, [(0, 0)] * n)
    if schrift:
        x0, y0, x1, y1 = schrift
        z = z1 + .0015
        N.vieleck("Grab", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (*vorn[:2], 1, 1), [(0, 1), (1, 1), (1, 0), (0, 0)])
    kante = [lib.eins(np.subtract(um[(i + 1) % n], um[i])) for i in range(n)]
    aussen = [np.array([k[1], -k[0], 0.0]) for k in kante]
    weich = [aussen[i - 1] @ aussen[i] > math.cos(math.radians(32)) for i in range(n)]
    eck = [lib.eins(aussen[i - 1] + aussen[i]) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        if um[i][1] <= FUSS + 1e-6 and um[j][1] <= FUSS + 1e-6:
            continue
        a, b = eck[i] if weich[i] else aussen[i], eck[j] if weich[j] else aussen[i]
        zs = z1 - fase
        if fase:
            v = np.array([0, 0, 1.0])
            N.vieleck("Grab", [(*um[i], zs), (*um[j], zs), (*inn[j], z1), (*inn[i], z1)], rand, [(0, 0)] * 4, np.array([lib.eins(q + v) for q in (a, b, b, a)]))
        N.vieleck("Grab", [(*um[i], z0), (*um[j], z0), (*um[j], zs), (*um[i], zs)], rand, [(0, 0)] * 4, np.array([a, b, b, a]))
    if hinten:
        N.vieleck("Grab", [(x, y, z0) for x, y in um[::-1]], F_ROH, [(0, 0)] * n)


def block(N, x0, x1, y0, y1, z0, z1, farbe=F_ROH, unten=False, oben=None):
    e = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]
        N.vieleck("Grab", [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], farbe, [(0, 0)] * 4)
    N.vieleck("Grab", [(x, y1, z) for x, z in e], oben or farbe, [(0, 0)] * 4)
    if unten:
        N.vieleck("Grab", [(x, y0, z) for x, z in e[::-1]], farbe, [(0, 0)] * 4)


def spitz(N, u0, u1, y0, y1, farbe=F_POL, haube=0.0):
    """Vierkantpfeiler, unten u0 und oben u1 breit, darüber eine Pyramide der Höhe haube"""
    e = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]
        N.vieleck("Grab", [(a[0] * u0, y0, a[1] * u0), (b[0] * u0, y0, b[1] * u0), (b[0] * u1, y1, b[1] * u1), (a[0] * u1, y1, a[1] * u1)], farbe, [(0, 0)] * 4)
        N.vieleck("Grab", [(a[0] * u1, y1, a[1] * u1), (b[0] * u1, y1, b[1] * u1), (0, y1 + haube, 0)], farbe, [(0, 0)] * 3)


def rechteck(b, y0, h):
    return [(-b / 2, y0), (b / 2, y0), (b / 2, h), (-b / 2, h)]


def fels(b, h, d, n, stufen, saat):
    """Findling: verbeulter Körper mit einer geschliffenen Schauseite"""
    z = np.random.default_rng(saat)
    N = lib.Netz()
    ringe = []
    for j in range(stufen + 1):
        t = j / stufen
        y = FUSS + (h - FUSS) * t
        r = (1 - max(0, t - .35) ** 2 * 1.75) * (1 if j < stufen else .62)
        ringe.append([(b / 2 * r * math.cos(a) * (1 + z.normal(0, .045)), y + (z.normal(0, .02) if 0 < j else 0), min(d / 2 * r * math.sin(a) * (1 + z.normal(0, .07)), d * .33))
                      for a in (2 * math.pi * i / n for i in range(n))])
    mitte = np.array([0, h * .45, 0])
    nrm = [[lib.eins((np.array(p) - mitte) * (1, .55, 1.9)) for p in r] for r in ringe]
    for j in range(stufen):
        for i in range(n):
            k = (i + 1) % n
            q = [(j, k), (j, i), (j + 1, i), (j + 1, k)]
            P = [ringe[a][c] for a, c in q]
            for t in ((0, 1, 2), (0, 2, 3)):
                N.vieleck("Grab", [P[m] for m in t], F_ROH, [(0, 0)] * 3, np.array([nrm[q[m][0]][q[m][1]] for m in t]))
    N.vieleck("Grab", ringe[-1][::-1], F_ROH, [(0, 0)] * n, (0, 1, 0))
    if n > 8:
        um = [(x * b * .33, h * .47 + y * h * .27) for x, y in bogen(0, 0, 1, 1, 0, 330, 11)]
        tafel(N, um, d * .2, d * .33 + .012, .008, F_POL, F_ROH, (-b * .22, h * .32, b * .22, h * .62), False)
    return N


def formen():
    """{Name: [(Netz nah), (Netz mittel), (Netz fern)]}, dazu die mittlere Größe"""
    aus, mass = {}, {}

    def neu(name, b, h, d, bau):
        mass[name] = (b, h, d)
        netze = []
        for s in range(3):
            r = bau(s)
            if r is None:
                r = lib.Netz()
                block(r, -b / 2, b / 2, FUSS, h, -d / 2, d / 2, F_POL)
            netze.append(r)
        aus[name] = netze

    def sockel(N, b, d, h=.12):
        block(N, -b / 2 - .05, b / 2 + .05, FUSS, h, -d / 2 - .045, d / 2 + .045, F_ROH)
        return h

    def stele(s):
        if s == 2:
            return None
        N = lib.Netz()
        u = sockel(N, .5, .17) if s == 0 else FUSS
        um = [(-.25, u), (.25, u), (.25, 1.02), *([(.12, 1.075), (-.02, 1.095)] if s == 0 else []), (-.25, 1.1)]
        tafel(N, um, -.085, .085, .012 if s == 0 else 0, schrift=(-.19, .42, .19, .9))
        return N

    def rund(s):
        if s == 2:
            N = lib.Netz()
            tafel(N, [(-.29, FUSS), (.29, FUSS), (.29, .68), (.16, .93), (-.16, .93), (-.29, .68)], -.085, .085, 0)
            return N
        N = lib.Netz()
        u = sockel(N, .58, .17) if s == 0 else FUSS
        tafel(N, [(-.29, u), (.29, u), *bogen(0, .66, .29, .29, 0, 180, 14 if s == 0 else 6)], -.085, .085, .014 if s == 0 else 0, schrift=(-.22, .3, .22, .74))
        return N

    def schulter(s):
        if s == 2:
            return None
        N = lib.Netz()
        u = sockel(N, .62, .17) if s == 0 else FUSS
        um = [(-.31, u), (.31, u), (.31, .74), (.24, .74), *bogen(0, .74, .24, .21, 0 if s else 8, 180 if s else 172, 12 if s == 0 else 5), (-.24, .74), (-.31, .74)]
        if s:
            um = [q for i, q in enumerate(um) if i == 0 or math.dist(q, um[i - 1]) > 1e-6]
        tafel(N, um, -.085, .085, .012 if s == 0 else 0, schrift=(-.23, .3, .23, .72))
        return N

    def breit(s):
        if s == 2:
            return None
        N = lib.Netz()
        u = sockel(N, 1.25, .19, .14) if s == 0 else FUSS
        tafel(N, [(-.625, u), (.625, u), (.625, .82), *bogen(0, -1.24, 2.14, 2.14, 73.2, 106.8, 8 if s == 0 else 3), (-.625, .82)], -.095, .095, .014 if s == 0 else 0, schrift=(-.46, .34, .46, .76))
        return N

    def pult(s):
        N = lib.Netz()
        b, h, d = .23, .3, .18
        vorn, hin = d, -d                                   # Keil: hinten 0,30 m hoch, vorn 0,10 m
        o = [(-b, .1, vorn), (b, .1, vorn), (b, h, hin), (-b, h, hin)]
        N.vieleck("Grab", o, F_POL, [(0, 0)] * 4)
        if s < 2:
            t = lambda x, q: (x, .1 + (h - .1) * q + .0015, vorn + (hin - vorn) * q + .001)
            N.vieleck("Grab", [t(-b * .8, .15), t(b * .8, .15), t(b * .8, .85), t(-b * .8, .85)], (1, 1, 1, 1), [(0, 1), (1, 1), (1, 0), (0, 0)])
        N.vieleck("Grab", [(-b, FUSS, vorn), (b, FUSS, vorn), (b, .1, vorn), (-b, .1, vorn)], F_ROH, [(0, 0)] * 4)
        N.vieleck("Grab", [(b, FUSS, hin), (-b, FUSS, hin), (-b, h, hin), (b, h, hin)], F_ROH, [(0, 0)] * 4)
        N.vieleck("Grab", [(b, FUSS, vorn), (b, FUSS, hin), (b, h, hin), (b, .1, vorn)], F_ROH, [(0, 0)] * 4)
        N.vieleck("Grab", [(-b, FUSS, hin), (-b, FUSS, vorn), (-b, .1, vorn), (-b, h, hin)], F_ROH, [(0, 0)] * 4)
        return N

    def kreuz(s):
        N = lib.Netz()
        if s == 0:
            block(N, -.2, .2, FUSS, .22, -.15, .15)
        a, y0 = .065, .22 if s == 0 else FUSS
        tafel(N, [(-a, y0), (a, y0), (a, .78), (.3, .78), (.3, .91), (a, .91), (a, 1.2), (-a, 1.2), (-a, .91), (-.3, .91), (-.3, .78), (-a, .78)], -.065, .065, .01 if s == 0 else 0)
        return N

    def platte(s):
        N = lib.Netz()
        block(N, -.23, .23, FUSS, .07, -.22, .22, F_ROH, oben=F_POL)
        if s < 2:
            N.vieleck("Grab", [(-.18, .0715, .16), (.18, .0715, .16), (.18, .0715, -.16), (-.18, .0715, -.16)], (1, 1, 1, 1), [(0, 1), (1, 1), (1, 0), (0, 0)])
        return N

    def saeule(s):
        N = lib.Netz()
        if s == 0:
            block(N, -.19, .19, FUSS, .1, -.19, .19)
        spitz(N, .145, .135, .1 if s == 0 else FUSS, .94, F_POL, .09)
        if s < 2:
            N.vieleck("Grab", [(-.1, .4, .143), (.1, .4, .143), (.1, .84, .1385), (-.1, .84, .1385)], (1, 1, 1, 1), [(0, 1), (1, 1), (1, 0), (0, 0)])
        return N

    def wand(s):
        """Wandgrab: Sockel, zwei Pfeiler, Schriftplatte im Rücksprung, Gebälk mit flachem Giebel"""
        N = lib.Netz()
        if s == 2:
            tafel(N, [(-1.2, FUSS), (1.2, FUSS), (1.2, 1.62), (0, 1.86), (-1.2, 1.62)], -.17, .17, 0, F_ROH, F_ROH)
            return N
        block(N, -1.25, 1.25, FUSS, .28, -.18, .2)
        block(N, -1.05, 1.05, .28, 1.45, -.14, .06)
        for x in (-1.03, 1.03):
            block(N, x - .15, x + .15, .28, 1.45, -.15, .16)
        block(N, -1.24, 1.24, 1.45, 1.6, -.17, .2)
        tafel(N, [(-1.18, 1.6), (1.18, 1.6), (0, 1.86)], -.15, .15, .012 if s == 0 else 0, F_ROH, F_ROH)
        if s == 0:
            block(N, -1.28, 1.28, 1.585, 1.625, -.19, .235)
        tafel(N, rechteck(1.3, .45, 1.28), .05, .085, .01 if s == 0 else 0, F_POL, F_POL, (-.52, .55, .52, 1.18), False)
        return N

    def obelisk(s):
        N = lib.Netz()
        if s == 2:
            spitz(N, .28, .15, FUSS, 2.05, F_POL, .2)
            return N
        block(N, -.32, .32, FUSS, .2, -.32, .32)
        block(N, -.25, .25, .2, .62, -.25, .25, F_POL)
        if s == 0:
            block(N, -.28, .28, .62, .69, -.28, .28)
        spitz(N, .2, .135, .69 if s == 0 else .62, 2.03, F_POL, .2)
        N.vieleck("Grab", [(-.19, .27, .2515), (.19, .27, .2515), (.19, .56, .2515), (-.19, .56, .2515)], (1, 1, 1, 1), [(0, 1), (1, 1), (1, 0), (0, 0)])
        return N

    def holz(s):
        """Schlichtes Holzkreuz mit Schutzdächlein, wie es bis zur Setzung des Steins steht"""
        N = lib.Netz()
        block(N, -.035, .035, FUSS, 1.02, -.03, .03, F_ROH)
        block(N, -.28, .28, .66, .74, .0, .055, F_ROH, unten=True)
        if s < 2:
            block(N, -.2, .2, .48, .62, .03, .05, F_ROH, unten=True)
            for v in (-1, 1):
                a, b = (0, 1.12), (v * .33, .8)
                q = [(a[0], a[1], .06), (b[0], b[1], .06), (b[0], b[1], -.05), (a[0], a[1], -.05)]
                N.vieleck("Grab", q if v < 0 else q[::-1], F_ROH, [(0, 0)] * 4, doppelt=True)
        return N

    neu("stele", .51, 1.10, .17, stele)
    neu("bogen", .59, .95, .17, rund)
    neu("schulter", .62, .95, .17, schulter)
    neu("breit", 1.25, .90, .19, breit)
    neu("pult", .46, .30, .36, pult)
    neu("fels", .65, .80, .32, lambda s: fels(.65, .8, .32, *((14, 7) if s == 0 else (8, 4) if s == 1 else (5, 2)), 11))
    neu("kreuz", .60, 1.20, .13, kreuz)
    neu("platte", .46, .07, .44, platte)
    neu("saeule", .29, 1.03, .29, saeule)
    neu("wand", 2.45, 1.86, .36, wand)
    neu("obelisk", .60, 2.23, .60, obelisk)
    neu("holz", .58, 1.10, .065, holz)

    def beet(b, l):
        def bau(s):
            N = lib.Netz()
            r, h = .06, .09
            if s < 2:
                for x0, x1, z0, z1 in ((-b / 2, b / 2, l / 2 - r, l / 2), (-b / 2, b / 2, -l / 2, -l / 2 + r), (-b / 2, -b / 2 + r, -l / 2 + r, l / 2 - r), (b / 2 - r, b / 2, -l / 2 + r, l / 2 - r)):
                    block(N, x0, x1, FUSS, h, z0, z1, F_ROH)
                x, z, y = b / 2 - r, l / 2 - r, h - .03
                n = 4 if s == 0 else 1                       # die Erde ist leicht gewölbt
                H = lambda i, j: y + (.05 * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2) if n > 1 else 0)
                for i in range(n):
                    for j in range(n):
                        N.vieleck("Grab", [(-x + 2 * x * u / n, H(u, w), z - 2 * z * w / n) for u, w in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], F_ERDE, [(0, 0)] * 4, (0, 1, 0))
            else:
                block(N, -b / 2, b / 2, FUSS, h, -l / 2, l / 2, F_ROH, oben=F_ERDE)
            return N
        return bau
    neu("beet_klein", .75, .09, .95, beet(.75, .95))
    neu("beet_gross", 2.3, .09, 1.9, beet(2.3, 1.9))
    return aus, mass


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else str(HIER.parents[2] / "godot" / "assets" / "models" / "loebtau" / "kirchen" / "grabsteine.glb")
    netze, mass = formen()
    lib.schreibe(ziel, {f"{n}_{i}": m for n, l in netze.items() for i, m in enumerate(l)})
    # Die Zusatzangaben der GLB gibt Godot nicht heraus, daher die Maße daneben
    Path(ziel).with_name("grabsteine_mass.json").write_text(json.dumps(mass, separators=(",", ":")))
    print({n: tuple(m.dreiecke() for m in l) for n, l in netze.items()})


if __name__ == "__main__":
    main()
