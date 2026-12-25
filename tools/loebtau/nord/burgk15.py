"""Burgkstraße 15, Eckhaus zur Hermsdorfer Straße, mit zwei Giebelrisaliten und Freitreppe an der schrägen Ecke"""
import math

import numpy as np

from burgkstrasse import nutenquader, rautengitter
from fotos22 import kellerfenster
from gohliser import lunette, neue_ecken
from haus import UP, e, flaeche, kiste, oeffnung, prisma, rahmen, st
from kessel import innen
from nachbarn import fallrohre
from platz import bankkonsolen, giebelchen

ROT = "KlinkerZiegel"
PUTZ = "Putzlachs"                                # Fries, Band und Blendfelder: rötlich brauner Putz, über die Verschattung abgedunkelt


def putz(h, s, f, felder, vor_=0.02):
    """Glatte Putzfelder in der Wandfläche"""
    R = rahmen(h, f)
    for x0, x1, y0, y1 in felder:
        kiste(h.netze[s], PUTZ, R, x0, x1, y0, y1, -vor_, 0.0, f=st(0.35, 0.0, 0.66))


def fluegel(*o):
    """Öffnung mit einem Flügel und Oberlicht"""
    return {**oeffnung(*o), "art": "hoch"}


def bogensteine(h, s, f, m, b, y, oben, steine=5):
    """Keilsteine eines Segmentbogens über einer Öffnung (Breite b, Scheitel y), oben waagerecht abgeschlossen"""
    if s == 2:
        return
    n, R, w = h.netze[s], rahmen(h, f), 0.60
    r = b / 2 / math.sin(w)
    c = y - r
    g = [-w + 2 * w * i / steine for i in range(steine + 1)]
    for i, (a0, a1) in enumerate(zip(g, g[1:])):
        o = oben + (0.10 if i == steine // 2 else 0.0)
        P = lambda q, h_: (m + (h_ - c) * math.tan(q) if h_ else m + r * math.sin(q), h_ or c + r * math.cos(q))            # noqa: E731,B023
        d = 0.012
        (x0, y0), (x1, y1), (x2, _), (x3, _) = P(a0, 0), P(a1, 0), P(a1, o), P(a0, o)
        prisma(n, "Sandstein", R, [(x0 + d, y0), (x1 - d, y1), (x2 - d, o), (x3 + d, o)], -0.09 if i == steine // 2 else -0.065, 0.0)


def spiegelfeld(h, s, f, x0, x1, y0, y1, rand=0.10, vor_=0.05):
    """Steintafel mit vertieftem Spiegel: Rand aus vier Leisten vor der Grundplatte"""
    h.pilaster(s, *f, [(x0, x1, y0, y1)], vor_=vor_)
    if s == 0:
        h.pilaster(s, *f, [(x0, x1, y0, y0 + rand), (x0, x1, y1 - rand, y1), (x0, x0 + rand, y0 + rand, y1 - rand), (x1 - rand, x1, y0 + rand, y1 - rand)], vor_=vor_ + 0.03)


def risalit(h, s, f, m, w, d, eg, T):
    """Giebelrisalit um die Mitte m mit halber Breite w, Achsen bei m-d und m+d (vermessen an der Hermsdorfer Straße, dort w 3,20 und d 1,25)"""
    n, R = h.netze[s], rahmen(h, f)
    a, i_ = d + 0.43, d - 0.43                    # äußere und innere Kante der Öffnungen
    # Erdgeschoss: Blendfeld über den Fenstern, darüber zwei Konsolstreifen im Putzband
    q = eg + 0.70
    putz(h, s, f, [(m - q, m + q, 3.86, 4.25)])
    h.pilaster(s, *f, [(m + vz * 0.62 - 0.20, m + vz * 0.62 + 0.20, 4.40, 4.84) for vz in (-1, 1)], vor_=0.07)
    # Erstes Obergeschoss: Pilasterstellung mit Gebälk und Dreiecksgiebel in der Mitte
    putz(h, s, f, [(m - i_ + 0.19, m + i_ - 0.19, 5.88, 7.98)])
    if s < 2:
        for vz in (-1, 1):
            for x0, x1 in ((i_ - 0.50, i_ - 0.20), (a, a + 0.30)):
                x0, x1 = sorted((m + vz * x0, m + vz * x1))
                h.pilaster(s, *f, [(x0, x1, 6.14, 7.70)], vor_=0.07)
                h.pilaster(s, *f, [(x0 - 0.03, x1 + 0.03, 5.88, 6.14), (x0 - 0.02, x1 + 0.02, 7.70, 7.80), (x0 - 0.05, x1 + 0.05, 7.86, 7.98)], vor_=0.11)
                if s == 0:                        # Kanneluren
                    h.pilaster(s, *f, [(x0 + 0.04 + 0.08 * k, x0 + 0.08 + 0.08 * k, 6.22, 7.64) for k in range(3)], vor_=0.09)
            z = sorted((m + vz * (i_ - 0.20), m + vz * a))
            h.pilaster(s, *f, [(*z, 7.62, 7.80)], vor_=0.04)
    b = a + 0.34
    h.pilaster(s, *f, [(m - b, m + b, 7.98, 8.28)], vor_=0.09)
    h.pilaster(s, *f, [(m - b - 0.12, m + b + 0.12, 8.28, 8.46)], vor_=0.24)
    giebelchen(h, s, f, m, 8.40, 0.84, 0.64)
    if s < 2:
        h.pilaster(s, *f, [(m - b - 0.10, m + b + 0.10, 5.70, 5.88)], vor_=0.17)
        h.pilaster(s, *f, [(m - b, m + b, 5.20, 5.70)], vor_=0.05)
        for x0, x1 in ((-b + 0.06, -i_ + 0.14), (i_ - 0.14, b - 0.06)):
            spiegelfeld(h, s, f, m + x0, m + x1, 5.24, 5.66, 0.08, 0.055)
        putz(h, s, f, [(m - 0.30, m + 0.30, 5.24, 5.66)], 0.056)
    # Zweites Obergeschoss: gerahmtes Blendfeld, Segmentbogen im Fries, Brüstungstafeln mit Ohren
    putz(h, s, f, [(m - i_ + 0.19, m + i_ - 0.19, 9.47, 11.46)])
    if s < 2:
        h.pilaster(s, *f, [(m - a - 0.17, m + a + 0.17, 11.46, 11.64)], vor_=0.04)
        h.pilaster(s, *f, [(m - a - 0.17, m + a + 0.17, 9.30, 9.47)], vor_=0.15)
        h.pilaster(s, *f, [(m - a - 0.15, m + a + 0.15, 8.56, 9.30), (m - a - 0.25, m + a + 0.25, 8.56, 8.80)], vor_=0.045)
        for vz in (-1, 1):
            spiegelfeld(h, s, f, *sorted((m + vz * (i_ - 0.10), m + vz * (a + 0.10))), 8.72, 9.24, 0.08, 0.05)
        putz(h, s, f, [(m - i_ + 0.20, m + i_ - 0.20, 9.10, 9.28)], 0.05)
    lunette(h, s, f, m, 11.79, 0.80, 0.44, 0.16)
    # Giebelgeschoss: Ecklisenen mit Kapitell, Blendfeld mit drei kleinen Rundbögen, Gesimsleiste
    g = h.giebel(s, *f, [(m - w, 0.0), (m - w + 0.002, 2.95), (m + w - 0.002, 2.95), (m + w, 0.0)], ROT, [fluegel(m + vz * d, 0.86, 12.95, 14.38) for vz in (-1, 1)], kante=0.06)
    h.pilaster(s, *f, [(m - w, m + w, T + 0.10, 12.78)], vor_=0.04)
    h.pilaster(s, *f, [(m - w, m + w, 12.78, 12.95)], vor_=0.12)
    putz(h, s, f, [(m - i_ + 0.19, m + i_ - 0.19, 12.95, 14.92)])
    for vz in (-1, 1):
        x0, x1 = sorted((m + vz * w, m + vz * (w - 0.30)))
        h.pilaster(s, *f, [(x0, x1, 12.95, 14.72)], vor_=0.07)
        if s < 2:
            h.pilaster(s, *f, [(x0 - 0.02, x1 + 0.02, 12.95, 13.12), (x0 - 0.02, x1 + 0.02, 14.60, 14.80), (x0 - 0.05, x1 + 0.05, 14.80, 15.00)], vor_=0.13)
        z = sorted((m + vz * (i_ - 0.10), m + vz * (w - 0.30)))
        h.pilaster(s, *f, [(*z, 14.80, 14.98)], vor_=0.06)
    if s < 2:                                     # drei Bogensteine über dem Blendfeld
        k, r = (8, 4)[s], (i_ - 0.19) / 3 + 0.02
        for j in (-1, 0, 1):
            c = m + j * (i_ - 0.19) * 2 / 3
            B = lambda q, z: (c + q * math.cos(math.pi * z / k), 14.84 + q * 1.05 * math.sin(math.pi * z / k))              # noqa: E731,B023
            for z in range(k):
                prisma(n, "Sandstein", R, [B(r - 0.07, z), B(r + 0.07, z), B(r + 0.07, z + 1), B(r - 0.07, z + 1)], -0.08, 0.0)
            h.pilaster(s, *f, [(c + vz * r - 0.055, c + vz * r + 0.055, 14.66, 14.86) for vz in ((-1, 1) if j == 0 else (j,))], vor_=0.08)
    # Giebeldreieck: Sandstein, darin das abgetreppte Klinkerfeld mit gekuppelten Rundbogenfenstern
    y, hals = 15.50, 0.52
    fe = [(m + vz * 0.355, 0.42, 16.05, 16.88, "rund") for vz in (-1, 1)]
    h.giebel(s, *f, [(m - w, 0.05), (m - hals, 3.18), (m + hals, 3.18), (m + w, 0.05)], "Sandstein", fe, y=y, kante=0.12)
    if s < 2:
        o, u_ = [], []
        for j in range(8):
            q0 = (w - 0.66) + (0.50 - (w - 0.66)) * j / 7
            o += [(-q0 - 0.001 * (j == 0), y + 0.06 + 0.336 * j), (-q0 + 0.002, y + 0.06 + 0.336 * (j + 1))]
        o = o[1:]
        u_ = [(m - (w - 0.66), y + 0.06), (m + (w - 0.66), y + 0.06)]
        h.feld(s, *f, (u_, [(m + a_, b_) for a_, b_ in o] + [(m - a_, b_) for a_, b_ in o[::-1]], [oeffnung(*z) for z in fe]), ROT, 0.014)
        h.pilaster(s, *f, [(m + vz * 0.70 - 0.11, m + vz * 0.70 + 0.11, 16.05, 17.22) for vz in (-1, 1)] + [(m - 0.09, m + 0.09, 16.05, 17.22), (m - 0.60, m + 0.60, 17.02, 17.22)], vor_=0.07)
        h.pilaster(s, *f, [(m - 0.95, m + 0.95, 17.22, 17.38), (m - 0.90, m + 0.90, 15.87, 16.05)], vor_=0.17)
        h.pilaster(s, *f, [(m - 0.78, m + 0.78, 15.52, 15.87)], vor_=0.05)
        h.pilaster(s, *f, [(m + vz * 0.70 - 0.10, m + vz * 0.70 + 0.10, 15.55, 15.87) for vz in (-1, 1)] + [(m - 0.18, m + 0.18, 15.55, 15.80)], vor_=0.12)
    giebelchen(h, s, f, m, 17.30, 0.56, 0.42)
    # Giebelkopf mit Rundbogenaufsatz, kleine Aufsätze an den Füßen
    kiste(n, "Sandstein", R, m - 0.58, m + 0.58, 18.60, 18.80, -0.06, 0.44)
    kiste(n, "Sandstein", R, m - 0.71, m + 0.71, 18.80, 19.04, -0.18, 0.54)
    k = (12, 6, 4)[s]
    bogen = [(m + 0.36 * math.cos(math.pi * z / k), 19.04 + 0.42 * math.sin(math.pi * z / k)) for z in range(k + 1)]
    prisma(n, "Sandstein", R, bogen, -0.06, 0.44)
    flaeche(n, "Sandstein", [R.p(x, y_, 0.44) for x, y_ in bogen], st(0.45, 0.0), -R.a)
    flaeche(n, "Sandstein", [R.p(m - 0.71, 18.80, 0.54), R.p(m + 0.71, 18.80, 0.54), R.p(m + 0.71, 19.04, 0.54), R.p(m - 0.71, 19.04, 0.54)], st(0.45, 0.0), -R.a)
    if s == 0:
        prisma(n, "Sockelstein", R, [(m + 0.20 * math.cos(math.pi * z / 8), 19.08 + 0.25 * math.sin(math.pi * z / 8)) for z in range(9)], -0.075, -0.05)
    return g


def giebeldach(h, s, f, m, w, tief):
    """Satteldach hinter einem Giebel, First 18,6 m"""
    n, R = h.netze[s], rahmen(h, f)
    for vz in (-1, 1):
        flaeche(n, "Schiefer", [R.p(m + vz * w, 15.52, 0.30), R.p(m, 18.62, 0.30), R.p(m, 18.62, tief), R.p(m + vz * w, 15.52, tief)], st(0.42, 1.0), UP + R.u * vz)
        if s == 0:
            flaeche(h.kollision, "Putz", [R.p(m + vz * w, 15.52, 0.30), R.p(m, 18.62, 0.30), R.p(m, 18.62, tief), R.p(m + vz * w, 15.52, tief)], st(), UP)


def platte(n, stoff, R, plan, y0, y1):
    """Stufe mit beliebigem Grundriss plan [(x, Abstand vor der Wand)]"""
    flaeche(n, stoff, [R.p(x, y1, -t) for x, t in plan], st(0.52, 0.0), UP)
    c = np.mean(plan, axis=0)
    for (xa, ta), (xb, tb) in zip(plan, plan[1:]):
        aus = R.u * ((xa + xb) / 2 - c[0]) + R.a * ((ta + tb) / 2 - c[1])
        flaeche(n, stoff, [R.p(xa, y0, -ta), R.p(xb, y0, -tb), R.p(xb, y1, -tb), R.p(xa, y1, -ta)], st(0.40, 0.0), aus)


def schneefang(h, s, f, x0, x1, y, t):
    """Schneefanggitter auf der Dachkante"""
    if s:
        return
    n, R = h.netze[s], rahmen(h, f)
    for dy in (0.04, 0.22):
        n.rohr("Rinne", [R.p(x0, y + dy, t), R.p(x1, y + dy, t)], 0.012, 3, enden=False)
    for x in np.linspace(x0, x1, max(2, round((x1 - x0) / 0.16))):
        n.rohr("Rinne", [R.p(x, y, t), R.p(x, y + 0.22, t)], 0.007, 3, enden=False)


def burgk15(h):
    """Burgkstraße 15 (1903), Ecke Hermsdorfer Straße. Foto 17.6.2.40-040421 vom 12.06.2022 (Nordfront und Ecke) und Foto Burgkstraße 15 DD.JPG von 2012 (Nordfront und Westseite), gemeinsam entzerrt
    (Kamera aus Grundriss und Gelände, 0,7 und 2,0 px): Traufe 12,55 m, Giebelkopf 19,5 m, am DOM1 geprüft. Aufschrift des Hotels weggelassen.
    Die Front zur Burgkstraße ist nur im Streiflicht zu sehen: Giebelbreite aus DOM1 und Fallrohr, fünf Öffnungen im Erdgeschoss. ANNAHME: ihre Fenster in den Obergeschossen und deren Schmuck, dritte Achse
    der Westseite, sechste Achse der Nordfront im Erdgeschoss, Hofseite. Das Orthophoto von 2025 zeigt das Haus eingerüstet, der Bau folgt dem Stand von 2022"""
    T, K = 12.55, ROT
    a, b = (-2295.29, 444.56), (-2293.19, 445.59)
    neue_ecken(h, [((-2295.2, 444.46), a), ((-2293.25, 445.69), b)])
    O, E, N = [(-2289.86, 460.01), b], [b, a], [a, (-2313.26, 448.64)]
    W2, W = [(-2313.26, 448.64), (-2312.25, 452.96)], [(-2312.63, 453.04), (-2309.85, 463.15)]
    LO, LE, LN, LW2, LW = (math.dist(*x) for x in (O, E, N, W2, W))
    mn, wn, dn = 3.21, 3.20, 1.25
    mo, wo, do = LO - 2.86, 2.85, 1.12
    A = dict(sockel=1.0, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fensterweiss", tuer="Fensterweiss", b=0.91, teilung="hoch", oben=T, reihen=[
        dict(y=1.0, stoff="Quaderstein", br=0.66, fh=1.92, gw=0.13), dict(y=5.20, stoff=K, br=0.67, fh=1.78, gw=0.155), dict(y=8.85, stoff=K, br=0.62, fh=1.82, gw=0.155)])
    ohne = {1: dict(gw=0.03), 2: dict(gw=0.17)}
    xn, xo = (7.17, 9.09, 11.17, 13.05, 14.86, 16.55), tuple(LO - t for t in (13.5, 11.1, 8.7, 6.45))
    xw = (1.9, 4.85, 7.9)
    eg = {0: dict(b=1.0)}
    m = LE / 2
    h.front(*O, {**A, "steilbis": (0.0, LO - 5.6), "achsen": [e(x, je=eg) for x in xo] + [e(mo, je={0: dict(b=1.3), 1: dict(art="-"), 2: dict(art="-")})] + [e(mo + vz * do, b=0.86, je={0: dict(art="-"), **ohne}) for vz in (-1, 1)]})
    h.front(*E, {**A, "steilbis": False, "achsen": [e(m, je={0: dict(art="tuer", b=1.02, ab=1.08, bis=3.72, gewaende=None, tuerglas=True), 1: dict(art="nische", nb=0.96, nbis=2.60, b=0.70, br=-0.10, fh=2.28, nt=0.22), 2: dict(b=0.82)})]})
    h.front(*N, {**A, "steilbis": (6.3, LN), "achsen": [e(mn + vz * dn, b=0.86, je={0: dict(b=1.14), **ohne}) for vz in (-1, 1)] + [e(x, je={0: dict(b=1.25, form="segment", gewaende=None)} if i == 4 else eg) for i, x in enumerate(xn)]})
    h.front(*W2, {**A, "achsen": [e(2.5, je=eg)]})
    h.front(*W, {**A, "achsen": [e(x, je=eg) for x in xw]})
    # Fronten mit ihren Flügelachsen: (Front, Länge, [(Achse, geschmückt)], Fenstergruppen im Erdgeschoss, freie Bereiche des Mauerwerks)
    flug = ((O, LO, tuple(zip(xo, (False, True, True, False))), ((0, 1), (2, 3))), (N, LN, tuple(zip(xn, (False, False, True, True, False, False))), ((0, 1), (2, 3))),
            (W2, LW2, ((2.5, False),), ()), (W, LW, tuple((x, False) for x in xw), ()))

    def oben(h, s):
        n = h.netze[s]
        zug = [O[0], b, a, N[1], W2[1]]
        for z in (zug, W):
            h.traufgesims(s, z, T, hoch=0.36, vor_=0.44, rinne=False)
            h.traufgesims(s, z, 5.22, vor_=0.24, rinne=False, hoch=0.38, ende=0.05)
        for z in ([O[0], np.asarray(O[0]) + np.subtract(O[1], O[0]) * (LO - 5.72) / LO], [np.asarray(N[0]) + np.subtract(N[1], N[0]) * 6.46 / LN, N[1], W2[1]], W):
            h.traufgesims(s, [tuple(p) for p in z], T + 0.02, hoch=0.10, vor_=0.46)
        for f, L in ((O, LO), (E, LE), (N, LN), (W2, LW2), (W, LW), ((W2[1], W[0]), math.dist(W2[1], W[0]))):       # zuletzt der schmale Rücksprung der Westseite
            h.pilaster(s, *f, [(0.0, L, 11.64, 11.79)], vor_=0.07)
            putz(h, s, f, [(0.0, L, 11.79, 12.24), (0.0, L, 4.40, 4.86)])
            h.pilaster(s, *f, [(0.0, L, 4.25, 4.40)] if f is not E else [(0.0, 0.42, 4.25, 4.40), (L - 0.42, L, 4.25, 4.40)], vor_=0.09)
        # Flügel: Quaderpfeiler, Blendfelder über den Fensterpaaren, Verdachungen
        lagen = [1.06 + 0.32 * i for i in range(10)]
        for f, L, achsen, paare in flug:
            xs = [x for x, _ in achsen]
            weg = [(x - 0.66, x + 0.66, 1.48, 3.86) for x in xs]
            for i, j in paare:
                x0, x1 = xs[i] - 0.66, xs[j] + 0.66
                weg.append((x0, x1, 3.86, 4.30))
                putz(h, s, f, [(x0, x1, 3.84, 4.25)])
                h.pilaster(s, *f, [(xs[i] + 0.66, xs[j] - 0.66, 3.72, 3.96)], vor_=0.07)
            if f is N:
                weg += [(mn + vz * dn - 0.72, mn + vz * dn + 0.72, 1.48, 3.86) for vz in (-1, 1)] + [(mn - dn - 0.70, mn + dn + 0.70, 3.80, 4.30), (xn[4] - 0.70, xn[4] + 0.70, 3.0, 4.30)]
                bogensteine(h, s, f, xn[4], 1.30, 3.60, 4.25)
            if f is O:
                weg += [(mo - 0.78, mo + 0.78, 1.48, 3.86), (mo - 1.35, mo + 1.35, 3.80, 4.30)]
            nutenquader(h, s, f, lagen, 0.292, weg, 0.05, "Sandstein")
            kellerfenster(h, s, f, xs, 0.30, 0.8, 0.36)
            if s < 2:
                h.pilaster(s, *f, [(x - 0.66, x + 0.66, 1.52, 1.66) for x in xs], vor_=0.09)
            schlicht, zier = [x for x, z in achsen if not z], [x for x, z in achsen if z]
            bankkonsolen(h, s, f, xs, 9.36, 1.34)
            bankkonsolen(h, s, f, schlicht, 5.76, 1.34)
            if s < 2:
                gerade = [x for x in schlicht if f is not W2]          # an der Westseite trägt das nördliche Feld keine Verdachung
                h.pilaster(s, *f, [(x - 0.61, x + 0.61, 7.80, 8.06) for x in gerade], vor_=0.045)
                h.pilaster(s, *f, [(x - 0.68, x + 0.68, 8.02, 8.10) for x in gerade], vor_=0.12)
                h.pilaster(s, *f, [(x - 0.75, x + 0.75, 8.10, 8.24) for x in gerade], vor_=0.20)
                h.pilaster(s, *f, [(x - 0.62, x + 0.62, 7.78, 8.10) for x in zier] + [(x - 0.60, x + 0.60, 8.20, 9.30) for x in zier] + [(x - 0.61, x + 0.61, 11.44, 11.66) for x in zier], vor_=0.05)
                h.pilaster(s, *f, [(x - 0.68, x + 0.68, 5.70, 5.87) for x in zier], vor_=0.14)
                for x in zier:
                    spiegelfeld(h, s, f, x - 0.62, x + 0.62, 5.22, 5.70)
                    h.pilaster(s, *f, [(x + vz * 0.53 - 0.09, x + vz * 0.53 + 0.09, 8.95, 9.36) for vz in (-1, 1)], vor_=0.09)
            for x in zier:
                giebelchen(h, s, f, x, 8.06, 0.77, 0.66)
                lunette(h, s, f, x, 11.79, 0.77, 0.40, 0.15)
        # Risalite
        if s < 2:
            h.pilaster(s, *N, [(mn + vz * dn - 0.72, mn + vz * dn + 0.72, 1.50, 1.66) for vz in (-1, 1)], vor_=0.09)
            h.pilaster(s, *O, [(mo - 0.78, mo + 0.78, 1.50, 1.66)], vor_=0.09)
        risalit(h, s, N, mn, wn, dn, dn, T)
        risalit(h, s, O, mo, wo, do, 0.62, T)
        # Ecke: Haustür unter Keilsteinen, Balkon in der Bogennische, gerahmtes Fenster, Eckgeschoss
        bogensteine(h, s, E, m, 1.30, 3.78, 4.52)
        nutenquader(h, s, E, lagen, 0.292, [(m - 0.62, m + 0.62, 0.0, 3.80), (m - 0.80, m + 0.80, 3.78, 4.6)], 0.05, "Sandstein")
        if s < 2:
            h.pilaster(s, *E, [(m + vz * 0.565 - 0.055, m + vz * 0.565 + 0.055, 1.08, 3.78) for vz in (-1, 1)] + [(m - 0.51, m + 0.51, 3.72, 3.80)], vor_=0.03)
        rautengitter(h, s, E, m, 5.10, 2.50, 1.02, hoch=0.98, aus=0.16)
        if s < 2:
            h.pilaster(s, *E, [(m + vz * 0.60 - 0.05, m + vz * 0.60 + 0.05, *z) for vz in (-1, 1) for z in ((9.40, 9.74), (11.10, 11.46))], vor_=0.05)
            h.pilaster(s, *E, [(m - 0.55, m + 0.55, 11.44, 11.66), (m - 0.66, m + 0.66, 9.34, 9.47)], vor_=0.08)
            spiegelfeld(h, s, E, m - 0.62, m + 0.62, 8.56, 9.34)
        lunette(h, s, E, m, 11.79, 0.70, 0.40, 0.15)
        h.giebel(s, *E, [(0.0, 0.0), (0.002, 2.95), (LE - 0.002, 2.95), (LE, 0.0)], K, [fluegel(m, 0.70, 12.95, 14.30)], kante=0.06)
        h.pilaster(s, *E, [(0.0, LE, T + 0.10, 12.78)], vor_=0.04)
        h.pilaster(s, *E, [(0.0, LE, 12.78, 12.95)], vor_=0.12)
        for x0 in (0.0, LE - 0.30):
            h.pilaster(s, *E, [(x0, x0 + 0.30, 12.95, 14.72)], vor_=0.07)
            if s < 2:
                h.pilaster(s, *E, [(x0 - 0.02, x0 + 0.32, 12.95, 13.12), (x0 - 0.02, x0 + 0.32, 14.60, 14.80), (x0 - 0.05, x0 + 0.35, 14.80, 15.00)], vor_=0.13)
        h.pilaster(s, *E, [(0.30, LE - 0.30, 14.80, 14.98)], vor_=0.06)
        # Kranzgesims des Giebelgeschosses um die Ecke, Dächer dahinter
        auf = lambda f, x: tuple(np.asarray(f[0]) + np.subtract(f[1], f[0]) * x / math.dist(*f))                        # noqa: E731
        h.traufgesims(s, [auf(O, LO - 5.76), b, a, auf(N, 6.47)], 15.50, vor_=0.32, rinne=False, hoch=0.26, ende=0.34)
        kn, ko = (np.asarray(innen(N, mn, 0.0)), np.asarray(innen(N, mn, 1.0))), (np.asarray(innen(O, mo, 0.0)), np.asarray(innen(O, mo, 1.0)))
        t = np.linalg.solve(np.array([kn[1] - kn[0], -(ko[1] - ko[0])]).T, ko[0] - kn[0])           # Schnittpunkt der beiden Giebelfirste
        giebeldach(h, s, N, mn, wn, 8.0)
        giebeldach(h, s, O, mo, wo, float(t[1]))
        p, q, c = h.lokal(b), h.lokal(a), h.lokal(np.mean([a, b], axis=0) + (np.asarray(innen(E, m, 1.0)) - np.asarray(innen(E, m, 0.0))) * 1.6)
        flaeche(n, "Schiefer", [np.array([p[0], 15.52, p[1]]), np.array([q[0], 15.52, q[1]]), np.array([c[0], 16.1, c[1]])], st(0.42, 1.0), UP)
        for f, x, vz in ((N, mn + wn, 1), (O, mo - wo, -1)):                      # Wangen des Giebelgeschosses über dem Dach
            R = rahmen(h, f)
            flaeche(n, "Schiefer", [R.p(x, T, 0.0), R.p(x, T, 3.2), R.p(x, 15.52, 3.2), R.p(x, 15.52, 0.0)], st(0.42, 1.0), R.u * vz)
            if s < 2:                             # kleiner Aufsatz am Giebelfuß
                x0, x1 = sorted((x - vz * 0.12, x + vz * 0.20))
                kiste(n, "Sandstein", R, x0, x1, 15.50, 15.86, -0.16, 0.30)
                kiste(n, "Sandstein", R, x0 - 0.05, x1 + 0.05, 15.86, 15.95, -0.21, 0.35)
        # Gauben mit Steinfronten und Verdachung, Schneefang
        doppelt = dict(b=1.78, h=1.36, t=0.10, kopf=0.44, gesims=True, giebel=False, doppel=True, teilung="hoch")
        einzeln = {**doppelt, "b": 0.84, "doppel": False}
        for f, reihe in ((N, ((8.13, doppelt), (12.12, doppelt), (15.80, doppelt))), (O, ((LO - 6.45, einzeln), (LO - 8.95, doppelt), (LO - 12.3, einzeln))), (W2, ((2.5, einzeln),)), (W, tuple((x, einzeln) for x in xw))):
            for x, g in reihe:
                h.gaube(s, *f, x, 13.02, **g)
        for f, x0, x1 in ((N, 6.6, LN - 1.0), (O, 1.0, LO - 6.0), (W2, 1.0, LW2 - 0.2), (W, 0.6, LW - 1.0)):
            schneefang(h, s, f, x0, x1, 14.94, 0.86)
        # Freitreppe: oben zwischen Wangen, unten vier breite Stufen mit abgeschrägten Ecken
        R, fuss = rahmen(h, E), h.grund(*E)
        hoch = (1.08 - fuss) / 9
        for i in range(5):
            kiste(n, "Werkstein", R, m - 0.78, m + 0.78, fuss - 0.4, 1.08 - i * hoch, -0.62 - 0.28 * i, 0.0)
        for i in range(4):
            q, t_ = 1.02 + 0.30 * i, 2.00 + 0.30 * i
            platte(n, "Werkstein", R, [(m - q, 0.9), (m - q, t_ - 0.55), (m - q + 0.55, t_), (m + q - 0.55, t_), (m + q, t_ - 0.55), (m + q, 0.9)], fuss - 0.4, 1.08 - (5 + i) * hoch)
        for vz in (-1, 1):
            x = m + vz * 0.95
            seite = [(0.0, fuss - 0.4), (-1.72, fuss - 0.4), (-1.72, 0.98), (-0.72, 1.82), (0.0, 1.82)]
            for q in (-1, 1):
                flaeche(n, "Werkstein", [R.p(x + q * 0.17, y, w) for w, y in seite], st(0.42, 0.0), R.u * q)
            flaeche(n, "Werkstein", [R.p(x - 0.17, seite[1][1], -1.72), R.p(x + 0.17, seite[1][1], -1.72), R.p(x + 0.17, 0.98, -1.72), R.p(x - 0.17, 0.98, -1.72)], st(0.42, 0.0), R.a)
            for (ta, ya), (tb, yb) in zip(seite[2:], seite[3:]):              # helle Deckplatten
                q = R.a * 0.5 * (ta != tb and ya != yb) + UP
                for dy, br, nn in ((0.05, 0.21, q), (0.0, 0.21, -q)):
                    flaeche(n, "Naturstein", [R.p(x - br, ya + dy, ta), R.p(x + br, ya + dy, ta), R.p(x + br, yb + dy, tb), R.p(x - br, yb + dy, tb)], st(0.62 if dy else 0.35, 0.0), nn)
                for z in (-1, 1):
                    flaeche(n, "Naturstein", [R.p(x + z * 0.21, ya, ta), R.p(x + z * 0.21, yb, tb), R.p(x + z * 0.21, yb + 0.05, tb), R.p(x + z * 0.21, ya + 0.05, ta)], st(0.55, 0.0), R.u * z)
            if s < 2:
                g_ = x - vz * 0.10
                n.rohr("Gittergrau", [R.p(g_, 1.98, -0.30), R.p(g_, 1.98, -0.70), R.p(g_, 1.10, -1.75), R.p(g_, 0.55, -2.45), R.p(g_, fuss, -2.45)], 0.022, 6 if s == 0 else 4)
        fallrohre(h, s, N, (6.40,), T)
        fallrohre(h, s, O, (LO - 5.76,), T)
        # Gelber Klinkerschornstein
        kiste(n, "Klinkergelb", rahmen(h, N), 9.0, 9.7, 16.4, 19.75, 4.75, 5.25)
        kiste(n, "Eisengrau", rahmen(h, N), 8.96, 9.74, 19.75, 19.83, 4.71, 5.29)
        SW, SO = [(-2309.8, 463.1), (-2297.6, 460.2)], [(-2297.2, 461.7), (-2289.9, 460.0)]          # Südseite: weiß und rot, Gauben nach dem Orthophoto 2021
        for f, x, b_ in ((SW, 2.3, 1.5), (SW, 5.9, 0.8), (SW, 8.6, 0.8), (SO, 1.7, 0.8), (SO, 5.0, 1.5)):
            h.gaube(s, *f, x, T + 0.50, b_, 1.25, t=-0.15, giebel=True, stein="PutzHell", doppel=b_ > 1)
    return dict(traufe=T, dach="Schiefer", mansardstoff="Schiefer", giebelstoff="Schiefer", rueckwand="PutzHell", neben=[dict(bei=(-2293.5, 460.8), stoff=K)], rueckreihen=(1.0, 5.20, 8.85, 11.9), zutaten=[oben])


BURGK15 = {"HZHW": (["HZHW"], "408_5654", burgk15)}
