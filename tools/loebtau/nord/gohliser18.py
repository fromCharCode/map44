"""Gohliser Straße 18, Eckhaus zur Hermsdorfer Straße: gelber Klinker mit roten Ziegelrahmen, Eckgeschoss und zwei Schmuckgiebeln"""
import math

import numpy as np

from bau import dreh
from burgkstrasse import eigiebel
from fotos22 import bogenfeld, flach, freitreppe, gesims, ziegelrahmen
from gohliser import neue_ecken
from haus import R0, UP, Rahmen, e, flaeche, kiste, oeffnung, prisma, rahmen, st, v
from nachbarn import fallrohre
from platz import konsole

T, C, F, STEIG, ROT = 11.45, 14.05, 16.30, 1.9, "KlinkerZiegel"


def rauten(h, s, f, a, c, y=13.32, hoch=0.40):
    """Rautenfries aus roten Ziegeln, in der Nahstufe treppenförmig gemauert"""
    if s == 2:
        return
    k = max(1, round((c - a) / 0.62))
    w = (c - a) / k / 2
    for i in range(k):
        m = a + w * (2 * i + 1)
        for vx in (-1, 1):
            for vy in (-1, 1):
                if s:
                    P = [(m + vx * w * u, y + hoch / 2 + vy * hoch / 2 * q) for u, q in ((0.98, 0.0), (0.0, 0.98), (0.0, 0.62), (0.72, 0.0))]
                    h.netze[s].vieleck(ROT, [rahmen(h, f).p(x, z, -0.012) for x, z in (P if vx * vy > 0 else P[::-1])], st(0.42), None, rahmen(h, f).a)
                    continue
                for j in range(4):
                    x, z = m + vx * w * (0.86 - 0.24 * j), y + hoch / 2 + vy * hoch * (0.05 + 0.125 * j)
                    h.feld(s, *f, ([(x - 0.075, z - 0.027), (x + 0.075, z - 0.027)], [(x - 0.075, z + 0.027), (x + 0.075, z + 0.027)]), ROT, 0.010)


def haube(h, s, f, m, halb, y=10.17, hoch=0.38):
    """Flache Bogenverdachung über einem Fenster des zweiten Obergeschosses: glattes Feld, gebogene Leiste"""
    n, R, k = h.netze[s], rahmen(h, f), (10, 6, 3)[s]
    P = lambda i, d: (m + (halb - d) * math.cos(math.pi * i / k), y + 0.03 + (hoch - 0.03 - d) * math.sin(math.pi * i / k))          # noqa: E731
    prisma(n, "Sandstein", R, [P(i, 0.02) for i in range(k + 1)], -0.05, 0.0)
    if s < 2:
        for i in range(k):
            prisma(n, "Sandstein", R, [P(i, 0.07), P(i, 0.0), P(i + 1, 0.0), P(i + 1, 0.07)], -0.13, 0.0)
        h.pilaster(s, *f, [(m - halb + 0.12, m + halb - 0.12, y, y + 0.09)], vor_=0.09)


def ranken(h, s, f, m, halb, y, hoch):
    """Relief im Bogenfeld, angedeutet durch einen Kopf und eingerollte Blätter"""
    if s:
        return
    n, R = h.netze[s], rahmen(h, f)
    for vz in (-1, 1):
        for a, b, r in ((0.30, 0.16, 0.15), (0.62, 0.15, 0.11), (0.22, 0.52, 0.12)):
            n.rohr("Putzweiss", [R.p(m + vz * (a * halb + r * math.cos(q) * (1 - q / 9)), y + b * hoch + 0.04 + r * math.sin(q) * (1 - q / 9), -0.045) for q in np.linspace(0.0, 5.0, 8)], 0.032, 4, enden=False)
    n.quader("Putzweiss", R.p(m, y + hoch * 0.50, -0.05), (0.16, 0.26, 0.09), R.u)


def kleeblatt(h, s, f, m, y=6.86, relief=False):
    """Blendfeld in Kleeblattform über dem dreiteiligen Fenster des ersten Obergeschosses, mit Ziegelbogen und Schlussstein"""
    if s == 2:
        return
    k = 5 if s == 0 else 3
    seite = [(1.13 - 0.60 * (1 - math.cos(q)), y + 0.52 * math.sin(q)) for q in np.linspace(0.0, math.pi / 2, k + 1)]
    mitte = [(0.50 * math.cos(q), y + 0.41 + 0.50 * math.sin(q)) for q in np.linspace(0.25, math.pi / 2, k + 1)]
    halb = seite + mitte
    innen = [(m - a, b) for a, b in halb] + [(m + a, b) for a, b in halb[-2::-1]]
    aussen = [(m + (a - m) * (1 + 0.22 / 1.13 if abs(a - m) > 0.55 else 1.42), b + 0.24 * (b - y) / 0.52 if abs(a - m) > 0.55 else b + 0.24) for a, b in innen]
    h.feld(s, *f, ([(aussen[0][0], y), (aussen[-1][0], y)], aussen), ROT, 0.010)
    h.feld(s, *f, ([(innen[0][0], y), (innen[-1][0], y)], innen), "Putzweiss", 0.022)
    h.pilaster(s, *f, [(m - 0.09, m + 0.09, 7.70, 8.06)], vor_=0.08)
    if relief:
        ranken(h, s, f, m, 0.95, y, 0.72)


def schmiedebalkon(h, s, f, m, y, b=2.52, t=0.95, dick=0.16, g="Eisengrau"):
    """Steinplatte mit Profil, darauf ein nach drei Seiten gebauchtes Schmiedegitter mit gebrochenen Ecken (Ranken vereinfacht)"""
    n, R = h.netze[s], rahmen(h, f)
    kiste(n, "Sandstein", R, m - b / 2, m + b / 2, y - 0.08, y, -t, 0.0, st(0.55, 0.0))
    kiste(n, "Sandstein", R, m - b / 2 + 0.07, m + b / 2 - 0.07, y - dick, y - 0.08, -t + 0.07, 0.0, st(0.5, 0.0))
    w, d = b / 2 - 0.12, t - 0.12
    if s == 2:
        flaeche(n, "Gitterfern", [R.p(m - w, y, -d), R.p(m + w, y, -d), R.p(m + w, y + 0.9, -d), R.p(m - w, y + 0.9, -d)], st(0.5, 0.0), R.a)
        return
    plan = [(-w, 0.0), (-w, d - 0.22), (-w + 0.20, d), (w - 0.20, d), (w, d - 0.22), (w, 0.0)]
    weg = [0.0]
    for p, q in zip(plan, plan[1:]):
        weg.append(weg[-1] + math.dist(p, q))

    def ort(l, hoch, aus):                        # Punkt des Gitters bei l Metern Abwicklung, aus: Bauchung nach außen
        i = min(max(j for j, w_ in enumerate(weg) if w_ <= l + 1e-9), len(plan) - 2)
        p, q = np.array(plan[i]), np.array(plan[i + 1])
        r = p + (q - p) * (l - weg[i]) / (weg[i + 1] - weg[i])
        a = np.array([r[0] / w * (1.0 if abs(r[0]) > w - 0.21 else 0.0), max(0.0, (r[1] - d + 0.22) / 0.22)])
        r = r + a * aus
        return R.p(m + r[0], y + hoch, -r[1])
    bauch = ((0.03, 0.02), (0.14, 0.17), (0.32, 0.20), (0.48, 0.10), (0.66, 0.02), (0.90, 0.0))
    for hoch, aus, dicke in ((0.05, 0.06, 0.016), (0.44, 0.13, 0.016), (0.78, 0.005, 0.014), (0.90, 0.0, 0.024)):
        n.rohr(g, [ort(l, hoch, aus) for l in weg], dicke, 5 if s == 0 else 3, enden=False)
    k = 28 if s == 0 else 12
    for i in range(k + 1):
        l = weg[-1] * i / k
        n.rohr(g, [ort(l, a, c) for a, c in (bauch if s == 0 else bauch[::2] + bauch[-1:])], 0.010, 3, enden=False)
    if s == 0:                                    # Voluten zwischen den Gurten
        for i in range(9):
            l = weg[2] + (weg[3] - weg[2]) * (i + 0.5) / 9
            for y0, r in ((0.61, 0.09), (0.20, 0.08)):
                n.rohr(g, [ort(l + r * math.cos(q) * (1 - q / 12), y0 + r * math.sin(q) * (1 - q / 12), 0.03 if y0 > 0.5 else 0.19) for q in np.linspace(0.0, 5.6, 8)], 0.009, 3, enden=False)


def bogengaube(h, s, f, x, K):
    """Gaube mit gelben Klinkerwangen, roten Ziegelpfeilern und geschwungenem Steinsturz über einem Bogenfenster"""
    n, R, t = h.netze[s], rahmen(h, f), 0.14
    h.gaube(s, *f, x, 11.62, 0.76, 1.78, t=t, tief=1.5, stoff=K, stein=ROT, giebel=False, rahmen="Fenstergruen", teilung="T")
    k = 6 if s == 0 else 3
    bogen_ = [(0.38 * math.cos(math.pi - math.pi * i / k), 13.12 + 0.27 * math.sin(math.pi * i / k)) for i in range(k + 1)]
    oben = [(0.84, 13.12), (0.84, 13.56), (0.56, 13.58), (0.48, 13.76), (0.20, 13.82), (0.15, 14.05)]
    prisma(n, "Sandstein", R, [(x + a, y) for a, y in [(-0.84, 13.12), *bogen_, *oben, *[(-a, y) for a, y in oben[:0:-1]]]], t - 0.14, t + 0.30)
    flaeche(n, "Blechgrau", [R.p(x - 0.76, 13.66, t), R.p(x + 0.76, 13.66, t), R.p(x + 0.76, 13.70, t + 1.5), R.p(x - 0.76, 13.70, t + 1.5)], st(0.5, 0.0), UP)


def schmuckgiebel(h, s, f, m, K, muschel):
    """Giebel über einem Endrisalit: zwei Fenster in rotem Ziegel, darüber geschweifter Steinaufsatz mit Vase"""
    n, R, t = h.netze[s], rahmen(h, f), 0.05
    h.giebel(s, *f, [(m - 1.45, 0.0), (m - 1.45, 1.75), (m + 1.45, 1.75), (m + 1.45, 0.0)], ROT, [oeffnung(m + vz * 0.56, 0.60, T + 0.12, 13.10, "segment") for vz in (-1, 1)], rahmen="Fenstergruen", stein=ROT, kante=0.05, t=t, unter=0.2)
    halb = [(1.49, 13.08), (1.49, 14.06), (0.98, 14.11), (0.96, 14.38), (0.80, 14.47), (0.61, 14.58), (0.49, 14.76), (0.47, 15.02), (0.42, 15.12), (0.42, 15.47)]
    P = eigiebel(halb, m)
    P = P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]
    prisma(n, "Sandstein", R, P, t - 0.08, t + 0.40)
    hinten = Rahmen(R.p(m, 0, t + 0.40), -R.u)
    n.vieleck("Sandstein", [hinten.p(m - a, y, 0.0) for a, y in P[::-1]], st(0.5, 0.0), None, -R.a)
    kiste(n, "Sandstein", R, m - 0.54, m + 0.54, 15.47, 15.62, t - 0.18, t + 0.50)
    c = R.p(m, 0, t + 0.18)
    dreh(n, "Sandstein", (c[0], c[2]), [(0.30, 15.62), (0.22, 15.74), (0.16, 15.80), (0.27, 15.98), (0.24, 16.12), (0.09, 16.24), (0.17, 16.33), (0.08, 16.41), (0.12, 16.50), (0.0, 16.62)], (12, 6, 4)[s])
    if s < 2:
        b, y0, hoch = (0.98, 13.42, 0.42) if not muschel else (0.70, 13.34, 0.62)
        k = 10 if s == 0 else 5
        B = [R.p(m - b * math.cos(math.pi * i / k), y0 + hoch * math.sin(math.pi * i / k), t - 0.09) for i in range(k + 1)]
        n.rohr("Sandstein", B, 0.045, 4, enden=False)
        if muschel and s == 0:                    # Muschel im Bogenfeld der Südfront
            for q in np.linspace(0.2, math.pi - 0.2, 9):
                n.rohr("Sandstein", [R.p(m - 0.14 * math.cos(q), y0 + 0.13 * math.sin(q), t - 0.09), R.p(m - 0.58 * math.cos(q), y0 + 0.52 * math.sin(q), t - 0.09)], 0.035, 3, enden=False)
        for vz in (-1, 1):                        # Rollen am Fuß der Schweifung
            c = R.p(m + vz * 0.86, 14.30, t - 0.10)
            n.rohr("Sandstein", [c, R.p(m + vz * 0.86, 14.30, t + 0.30)], 0.13, 8 if s == 0 else 5)
    # Wangen und Satteldach dahinter
    for vz in (-1, 1):
        flaeche(n, K, [R.p(m + vz * 1.45, T - 0.1, t + 0.30), R.p(m + vz * 1.45, T - 0.1, 2.3), R.p(m + vz * 1.45, 13.95, 2.3), R.p(m + vz * 1.45, 13.95, t + 0.30)], st(0.45, 1.0), R.u * vz)
        flaeche(n, "Biberschwanz", [R.p(m + vz * 1.62, 13.88, t + 0.36), R.p(m + vz * 1.62, 13.88, 2.6), R.p(m, 15.05, 2.6), R.p(m, 15.05, t + 0.36)], st(0.42, 1.0), UP + R.u * vz)


def gohliser18(h):
    """Gohliser Straße 18, Ecke Hermsdorfer Straße. Fotos GohliserStr18 DD.jpg (2012) und Gohliser Straße 18 DD.jpg, gemeinsam über den Grundriss entzerrt (1,7 und 1,4 px): Traufe 11,45 m, Eckgeschoss
    14,05 m, Blechdach der Ecke 15,1 m und Hauptdach 16,3 m wie im DOM1. Vorsprung der Nordseite nach dem Kataster, ihre drei Achsen, Gauben und die Schornsteine nach den Orthophotos 2018 bis 2025. Aufschriften und Leuchtkästen weggelassen.
    ANNAHME: Ostseite, Hofseite, Schwelle der Haustür in der Westfront (hinter der Einfriedung)"""
    K, W = "Klinkergelb", "Sandstein"
    ecke, ecke2 = (-2397.35, 444.93), (-2395.02, 446.42)
    for b in h.teile:                             # vermessene Kanten der abgeschrägten Ecke
        b["rings"][0] = [{(-2397.22, 444.74): ecke, (-2395.05, 446.09): ecke2}.get((round(p[0], 2), round(p[1], 2)), tuple(p)) for p in b["rings"][0]]
    neue_ecken(h, [((-2397.22, 444.74), ecke), ((-2395.05, 446.09), ecke2)])
    W1, W2 = [(-2401.31, 426.73), (-2400.11, 432.06)], [(-2399.50, 431.93), (-2397.54, 440.61)]
    W3, E = [(-2398.10, 440.73), ecke], [ecke, ecke2]
    S3, S2, S1 = [ecke2, (-2390.67, 445.27)], [(-2390.79, 444.74), (-2382.19, 442.75)], [(-2382.07, 443.27), (-2376.75, 442.05)]
    O, O2 = [(-2376.75, 442.05), (-2378.46, 434.00)], [(-2380.91, 429.00), (-2382.53, 422.25)]
    Na, N, Nc = [(-2382.53, 422.25), (-2387.26, 423.38)], [(-2387.36, 422.92), (-2395.97, 424.98)], [(-2395.85, 425.42), (-2401.31, 426.73)]
    A = dict(sockel=0.42, stein=W, sockelstoff=W, rahmen="Fenstergruen", tuer="Tuergruen", teilung="T", baender=[(3.80, 0.22, 0.13), (10.03, 0.17, 0.05)], oben=T, reihen=[
        dict(y=0.72, stoff=K, br=0.70, fh=1.83, form="korb", gw=0.17), dict(y=4.02, stoff=K, br=0.78, fh=1.88, gewaende=None, gw=0.03, leibung=ROT), dict(y=7.50, stoff=K, br=0.82, fh=1.85, gewaende=None, gw=0.03, leibung=ROT)])
    hoch = {**A, "oben": C, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.23, fh=1.43, gewaende=None, gw=0.03, leibung=ROT)]}
    leer = {0: dict(art="-")}
    laden = lambda b, ab=0.61, bis=3.06: {0: dict(art="laden", b=b, ab=ab, bis=bis, form="gerade", gw=0.12)}                   # noqa: E731
    nur = lambda x, j: e(x, je={**j, 1: dict(art="-"), 2: dict(art="-")})                                                      # noqa: E731
    drei = lambda x: [e(x + a, b=b, teilung=q, je={**leer, 2: dict(fh=1.85 - d)}) for a, b, q, d in ((-0.87, 0.46, "hoch", 0.17), (0.0, 0.84, "T", 0.0), (0.87, 0.46, "hoch", 0.17))]          # noqa: E731
    l = {k: math.dist(*f) for k, f in (("W1", W1), ("W2", W2), ("W3", W3), ("E", E), ("S3", S3), ("S2", S2), ("S1", S1), ("N", N), ("O", O))}
    xw, xs, xn, m1, m3, me, m4, m2 = (1.31, 4.29, 7.17), (1.74, 4.50, 7.57), (1.86, 4.43, 7.00), 2.73, 2.10, l["E"] / 2, 2.31, 2.66
    h.front(*O2, {**A, "dachteile": (1,), "achsen": [e(3.4, b=1.0)]})
    h.front(*Na, {**A, "dachteile": (0, 1), "steilbis": (-1.0, math.dist(*Na) + 0.16), "achsen": []})
    h.front(*N, {**A, "dachteile": (0, 1), "steilbis": (-0.12, l["N"] + 0.12), "achsen": [e(x, b=1.0) for x in xn]})
    h.front(*Nc, {**A, "dachteile": (0, 1), "steilbis": (-0.16, math.dist(*Nc) + 1.0), "achsen": []})
    h.front(*W1, {**A, "steilbis": False, "achsen": drei(m1) + [nur(m1 + 0.05, laden(2.45))]})
    h.front(*W2, {**A, "dachteile": (0,), "steilbis": (-5.8, l["W2"] + 0.3), "achsen": [e(xw[0], b=1.12, je={0: dict(b=1.06)}), e(xw[1], b=1.12, je={0: dict(art="tuer", b=1.66, ab=0.45, bis=3.20, form="rund", gw=0.34)}), e(xw[2], b=1.12, je={0: dict(b=1.10)})]})
    h.front(*W3, {**hoch, "achsen": [e(m3, b=1.10, je={**laden(2.05), 3: dict(b=0.90)})]})
    h.front(*E, {**hoch, "achsen": [e(me, b=1.16, je={0: dict(art="tuer", b=1.25, ab=0.47, bis=3.28, form="segment", gewaende=None, tuerglas=True), 1: dict(br=0.02, fh=2.64), 2: dict(br=0.02, fh=2.65), 3: dict(b=0.93)})]})
    h.front(*S3, {**hoch, "achsen": [e(m4, b=1.02, je={0: dict(art="-"), 3: dict(b=0.90, x=2.18)}), e(2.41, je={**laden(2.08), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})]})
    h.front(*S2, {**A, "dachteile": (0, 3, 4), "steilbis": (-0.3, l["S2"] + 5.8), "achsen": [e(x, b=0.98, je={0: dict(b=0.92)}) for x in xs]})
    h.front(*S1, {**A, "steilbis": False, "achsen": drei(m2) + [nur(m2 - 0.15, laden(2.40, 0.55))]})
    h.front(*O, {**A, "dachteile": (3, 4), "achsen": [e(2.6, b=1.0), e(5.6, b=1.0)]})
    for b in h.teile:                             # ebenes Dach, davor ringsum Ziegelmansarde; der Eckbau liegt tiefer
        eck_ = abs(b["eave"] - 14.96) < 0.2
        b["roof"], b["gables"], b["eave"] = [] if eck_ else flach(b["rings"][0], F + h.ref - b["ref"]), [], (C if eck_ else F) + h.ref - b["ref"]
    M1, M2, I = (-2398.10, 440.73), (-2390.67, 445.27), (-2391.99, 439.42)

    def oben(h, s):
        n = h.netze[s]
        kranz = [(0.0, -0.33), (0.12, -0.32), (0.16, -0.22), (0.35, -0.15), (0.40, -0.03), (0.0, 0.04), (-0.4, 0.18)]
        for zug in ((O2[0], Na[0], Na[1], N[0], N[1], Nc[0], Nc[1], W1[1]), W2, S2, (S1[0], S1[1], O[1])):
            gesims(h, s, zug, T, kranz, W, 0.42)
        gesims(h, s, (M1, ecke, ecke2, M2), T, [*kranz[:5], (0.0, 0.08)], W)
        gesims(h, s, (M1, ecke, ecke2, M2), C, [(0.0, -0.33), (0.08, -0.31), (0.11, -0.19), (0.27, -0.14), (0.32, 0.0), (0.0, 0.05)], W)
        # Blechdach der Ecke: ringsum ansteigend, oben eben
        innen, linien, Z = 1.65, [(M1, ecke), (ecke, ecke2), (ecke2, M2)], 15.10
        g = [(np.array([b[1] - a[1], a[0] - b[0]]) / math.dist(a, b), np.array(a)) for a, b in linien]
        g = [(q, p) if (np.array(I) - p) @ q > 0 else (-q, p) for q, p in g]
        ecke_i = lambda i, j: tuple(np.linalg.solve(np.array([g[i][0], g[j][0]]), [g[i][0] @ g[i][1] + innen, g[j][0] @ g[j][1] + innen]))            # noqa: E731
        richtung = lambda p: tuple(np.array(p) + (np.array(I) - p) / math.dist(p, I) * innen)                   # noqa: E731
        ring, kern = [M1, ecke, ecke2, M2], [richtung(M1), ecke_i(0, 1), ecke_i(1, 2), richtung(M2)]
        L_ = lambda p, y: v(h.lokal(p)[0], y, h.lokal(p)[1])                                                    # noqa: E731
        for a, b, c, d_ in zip(ring, ring[1:], kern[1:], kern):
            flaeche(n, "Blechgrau", [L_(a, C + 0.05), L_(b, C + 0.05), L_(c, Z), L_(d_, Z)], st(0.5, 0.0), UP)
        flaeche(n, "Blechgrau", [L_(p, Z) for p in (*kern, I)], st(0.5, 0.0), UP)
        for a, b, tief in ((M1, I, 1), (I, M2, 0)):      # Stirnseiten des Hauptdachs über dem Eckbau
            q, r = h.lokal(a), h.lokal(b)
            L = math.dist(a, b)
            u = (np.asarray(r) - q) / L
            x0, x1 = (0.6 + (F - T) / STEIG, L) if tief else (0.0, L - 0.55 - (F - T) / STEIG)
            c = (x0 - (F - C) / STEIG, x1) if tief else (x0, x1 + (F - C) / STEIG)
            flaeche(n, "Biberschwanz", [v(*(q + u * c[0])[[0]], C, (q + u * c[0])[1]), v(*(q + u * c[1])[[0]], C, (q + u * c[1])[1]), v(*(q + u * x1)[[0]], F, (q + u * x1)[1]), v(*(q + u * x0)[[0]], F, (q + u * x0)[1])], st(0.42, 1.0), v(u[1], 0, -u[0]) * -1)
        steil = lambda f, P: flaeche(n, "Biberschwanz", [rahmen(h, f).p(x, y, (y - T) / STEIG) for x, y in P], st(0.42, 1.0), UP)               # noqa: E731
        q = (F - T) / STEIG
        steil(W2, [(-5.47, T), (-5.47 + q, T), (-5.47 + q, F)])                        # Dachflächen hinter den Endrisaliten bis zum Grat
        steil(S2, [(14.29, T), (14.29 - q, T), (14.29 - q, F)])
        for a, b, lang in ((M1, I, 2.9), (M2, I, 2.9)):                                # Seitenwände des Eckgeschosses über den Dachflächen
            R = rahmen(h, (a, b))
            for vz in (-1, 1):
                flaeche(n, K, [R.p(x, y, 0.02 * vz) for x, y in ((0.0, T - 0.1), (lang, T - 0.1), (lang, Z), (innen, Z), (0.0, C + 0.05))], st(0.45, 1.0), R.a * -vz)
        for a, b in (((-2382.75, 435.01), (-2378.46, 434.0)), ((-2380.91, 429.0), (-2384.02, 429.75))):         # Stirnwände der Hofflügel, der Dachneigung folgend
            R, L = rahmen(h, (a, b)), math.dist(a, b)
            P = [(0.0, T), (L, T), (L - q, F), (0.0, F)] if a[0] < b[0] else [(0.0, T), (L, T), (L, F), (q, F)]
            for vz in (-1, 1):
                flaeche(n, K, [R.p(x, y, 0.02 * vz) for x, y in P], st(0.45, 1.0), R.a * -vz)
        for a, b in (((-2387.36, 422.92), (-2387.26, 423.38)), ((-2395.97, 424.98), (-2395.85, 425.42))):       # Dachversatz am Vorsprung der Nordseite
            R, d_ = rahmen(h, (a, b)), math.dist(a, b)
            for vz in (-1, 1):
                flaeche(n, "Biberschwanz", [R.p(x, y, 0.01 * vz) for x, y in ((0.0, T), (d_, T), (d_ + q, F), (q, F))], st(0.42, 1.0), R.a * -vz)
        for f, t in ((W1, 0.61), (S1, 0.54)):                # Dachstreifen über den Endrisaliten
            R, L = rahmen(h, f), math.dist(*f)
            flaeche(n, "Biberschwanz", [R.p(0, T, -0.05), R.p(L, T, -0.05), R.p(L, T + 0.12, t + 0.06), R.p(0, T + 0.12, t + 0.06)], st(0.42, 1.0), UP)
        alle = [(W1, [m1], 2.20), (W2, xw, 1.12), (W3, [m3], 1.10), (E, [me], 1.16), (S3, [m4], 1.02), (S2, xs, 0.98), (S1, [m2], 2.20)]
        for f, xs_, b in alle:
            L = math.dist(*f)
            h.pilaster(s, *f, [(0.0, L, 10.20, 11.14)], "Putzweiss", 0.012)
            h.pilaster(s, *f, [(0.0, L, 10.98, 11.13)], "Putzweiss", 0.07)
            sued = f in (S1, S2, S3)
            for x in xs_:
                ziegelrahmen(h, s, f, x, b, 8.32 if f != E else 7.66, 10.02)
                ziegelrahmen(h, s, f, x, b, 4.80 if f != E else 4.16, 6.68)
                if s < 2 and f != E:              # Ziegelschicht unter den Sohlbänken
                    for y in (4.40, 7.90):
                        h.feld(s, *f, ([(x - b / 2 - 0.14, y), (x + b / 2 + 0.14, y)], [(x - b / 2 - 0.14, y + 0.28), (x + b / 2 + 0.14, y + 0.28)]), ROT, 0.010)
                haube(h, s, f, x, min(b, 1.2) / 2 + 0.26)
                if f == E:
                    continue
                if s < 2:
                    h.pilaster(s, *f, [(x - b / 2 - 0.17, x + b / 2 + 0.17, 6.67, 6.86)], vor_=0.10)
                if b > 2:
                    kleeblatt(h, s, f, x, relief=sued)
                    for y0, y1, y2 in ((4.80, 6.71, 6.71), (8.32, 10.15, 10.0)):
                        h.pilaster(s, *f, [(x + vz * 0.53 - 0.10, x + vz * 0.53 + 0.10, y0, y1) for vz in (-1, 1)], vor_=0.05)
                else:
                    bogenfeld(h, s, f, x, b + 0.10, 6.86, 0.55, "Putzweiss", ROT, 0.26)
                    if sued:
                        ranken(h, s, f, x, b / 2, 6.86, 0.55)
            if s < 2:                             # Ziegelstreifen und Werksteinlagen im Erdgeschoss, zwischen den Öffnungen
                weg = {W1[0]: [(1.43, 4.13)], W2[0]: [(0.60, 2.02), (3.10, 5.48), (6.44, 7.90)], W3[0]: [(0.95, 3.25)], E[0]: [(0.32, l["E"] - 0.32)], S3[0]: [(1.25, 3.57)], S2[0]: [(x - 0.65, x + 0.65) for x in xs], S1[0]: [(1.19, 3.83)]}[f[0]]
                x = 0.0
                for a, c in [*weg, (L, L)]:
                    if a - x > 0.08:
                        for y, d_, stoff in ((1.36, 0.21, ROT), (2.17, 0.23, ROT), (3.00, 0.21, ROT), (1.14, 0.21, W), (0.57, 0.15, W)):
                            h.feld(s, *f, ([(x, y), (a, y)], [(x, y + d_), (a, y + d_)]), stoff, 0.010)
                    if f not in (E,):
                        h.pilaster(s, *f, [(x, a, 0.42, 0.57)], vor_=0.09)
                    x = c
        # Bogenfenster des Erdgeschosses: Ziegelbogen, Schlussstein, Ohren am Kämpfer
        if s < 2:
            k = 8 if s == 0 else 4
            for f, xs_, b in ((W2, (xw[0], xw[2]), 1.08), (S2, xs, 0.92)):
                for x in xs_:
                    a = b / 2 + 0.17
                    bg = lambda r, o: [(x - r * math.cos(math.pi * i / k), 2.96 + o * math.sin(math.pi * i / k)) for i in range(k + 1)]            # noqa: E731, B023
                    P, Q = bg(a, 0.47), bg(a + 0.07, 0.68)
                    for i in range(1, k - 1):
                        prisma(h.netze[s], ROT, rahmen(h, f), [P[i], P[i + 1], Q[i + 1], Q[i]], -0.025, 0.0)
                    h.pilaster(s, *f, [(x - 0.10, x + 0.10, 3.22, 3.62)], vor_=0.11)
                    h.pilaster(s, *f, [(x + vz * (a + 0.04) - 0.04, x + vz * (a + 0.04) + 0.04, 2.78, 3.06) for vz in (-1, 1)] + [(x - a - 0.04, x + a + 0.04, 1.24, 1.42)], vor_=0.09)
            h.pilaster(s, *W2, [(xw[1] - 0.15, xw[1] + 0.15, 3.18, 3.72)], vor_=0.14)
            h.pilaster(s, *S3, [(x - 0.33, x + 0.33, -0.10, 0.19) for x in (2.15, 3.08)], "Eisengrau", 0.055)
        # Eckgeschoss: Ziegelrahmen, Steinfelder über den Fenstern, Rautenfries
        for f, x, b in ((W3, m3, 0.90), (E, me, 0.93), (S3, 2.18, 0.90)):
            L = math.dist(*f)
            ziegelrahmen(h, s, f, x, b, 11.68, 13.02)
            h.pilaster(s, *f, [(x - b / 2 - 0.24, x + b / 2 + 0.24, 13.11, 13.25)], W, 0.07)
            h.pilaster(s, *f, [(x - b / 2, x + b / 2, 13.25, C - 0.33)], "Putzcreme", 0.02)
            if s < 2:
                h.pilaster(s, *f, [(x + vz * (b / 2 + 0.17) - 0.07, x + vz * (b / 2 + 0.17) + 0.07, 13.0, 13.11) for vz in (-1, 1)], W, 0.07)
                h.pilaster(s, *f, [(x + vz * (b / 2 + 0.10) - 0.10, x + vz * (b / 2 + 0.10) + 0.10, 13.25, C - 0.33) for vz in (-1, 1)], ROT, 0.04)
            for a, c in ((0.0, x - b / 2 - 0.24), (x + b / 2 + 0.24, L)):
                if s < 2:
                    h.feld(s, *f, ([(a, 13.16), (c, 13.16)], [(a, 13.30), (c, 13.30)]), ROT, 0.008)
                rauten(h, s, f, a, c)
        # Portal der Ecke: Werksteinfeld, Pfeiler, Volutenkonsolen, zwei Schmiedebalkone, drei Stufen
        R = rahmen(h, E)
        h.feld(s, *E, ([(me - 1.04, 0.47), (me + 1.04, 0.47)], [(me - 1.04, 3.86), (me + 1.04, 3.86)], [oeffnung(me, 1.25, 0.47, 3.28, "segment")]), W, 0.05)
        paar = lambda x, w, y0, y1: [(me + vz * x - w, me + vz * x + w, y0, y1) for vz in (-1, 1)]               # noqa: E731
        h.pilaster(s, *E, paar(0.92, 0.185, 0.0, 2.62), W, 0.16)
        h.pilaster(s, *E, paar(0.92, 0.26, 2.62, 2.78), W, 0.25)
        if s < 2:
            h.pilaster(s, *E, paar(0.92, 0.24, 0.42, 0.58), W, 0.21)
            h.pilaster(s, *E, paar(0.92, 0.20, 2.34, 2.39), W, 0.19)
            h.pilaster(s, *E, [(me + vz * 0.92 + q - 0.035, me + vz * 0.92 + q + 0.035, 2.80, 3.26) for vz in (-1, 1) for q in (-0.12, 0.0, 0.12)], W, 0.12)
            h.pilaster(s, *E, [(me - 0.64, me + 0.64, 2.61, 2.78)], W, 0.07)
            prisma(n, W, R, [(me - 0.10, 3.24), (me + 0.10, 3.24), (me + 0.15, 3.70), (me - 0.15, 3.70)], -0.14, 0.0)
            h.pilaster(s, *E, [(me - 0.62, me + 0.62, 6.71, 7.34)], W, 0.06)
            prisma(n, W, R, [(me - 0.10, 6.69), (me + 0.10, 6.69), (me + 0.16, 7.20), (me - 0.16, 7.20)], -0.13, 0.0)
            h.pilaster(s, *E, paar(0.96, 0.22, 6.16, 6.27), W, 0.15)
        for vz in (-1, 1):
            konsole(n, R, me + vz * 0.94, 3.86, 0.74, s, b=0.40, hoch=0.62)
            konsole(n, R, me + vz * 0.96, 7.34, 0.70, s, b=0.40, hoch=1.16)
        schmiedebalkon(h, s, E, me, 4.02)
        schmiedebalkon(h, s, E, me, 7.50)
        freitreppe(h, s, E, me, 1.55, 0.47, 3, wangen=False, stoff=W)
        freitreppe(h, s, W2, xw[1], 1.8, 0.45, 3, wangen=False, stoff=W)
        for f, xs_ in ((W2, xw), (S2, xs), (N, xn)):
            for x in xs_:
                bogengaube(h, s, f, x, K)
        schmuckgiebel(h, s, W1, m1, K, False)
        schmuckgiebel(h, s, S1, m2, K, True)
        fallrohre(h, s, W2, (0.12,), T)
        fallrohre(h, s, S2, (l["S2"] - 0.12,), T)
        # Schornsteine nach dem Orthophoto 2018
        for px, py in ((272, 165), (373, 165), (475, 140), (293, 258), (307, 325), (332, 418), (435, 375)):
            p = h.lokal((-2389 + (px - 352) / 23.5 - 0.9, 435 + (py - 352) / 23.5 + 0.6))
            n.quader(ROT, v(p[0], F + 0.45, p[1]), (0.46, 1.1, 0.62), v(0.974, 0, -0.225))
    return dict(traufe=T, dach="Biberschwanz", flachstoff="Schiefer", mansardstoff="Biberschwanz", steigung=STEIG, rueckwand=K, giebelstoff=K, neben=[dict(bei=(-2380.6, 434.5), oben=T), dict(bei=(-2382.46, 429.37), oben=T), dict(bei=(-2395.0, 440.07), oben=C - 0.3), dict(bei=(-2391.3, 442.4), oben=C - 0.3)], rueckreihen=(0.9, 4.0, 7.5), zutaten=[oben])


GOHLISER18 = {"I7IX": (["I7IX"], "408_5654", gohliser18)}
