"""Königin-Carola-Brücke (1892 bis 1895): Bauteile der Brücke, stationsweise. Quelle der Maße: H. Klette, Zeitschrift für Architektur und
Ingenieurwesen 43 (1897), Heft 5; Schmuck und Steinschnitt nach Fotografien von 1895 bis 1910. Lage und Höhen: achse.py.

Modellbezug ist die Brückenmitte mit der Richtung der geraden Strombrücke. W(s, t, y) legt eine Station der Achse (auch in den Bögen der
Flutbrücken) in dieses System.
"""
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, "..", "bruecken")]
import achse as A
import kit
import schmuck
from kit import Kit, S_CAST, S_RAIL, S_RIVET, unit
from zier import E, TAU, UP, blatt, dreh, eben, ellipsoid, gitter, kurve, perlen, rohr, rundung, spirale, werkstein, wulst, zug

V = lambda *a: np.array(a, float)
MX, MZ, MA = A.ort(A.MITTE)
QUADER, RING, LEIBUNG, WERK, SCHAFT = 0, 1, 2, 4, 5
STEIN, GESIMS, EISEN, HELL = "elbstein", "elbstein_gesims", "eisen", "eisen_hell"
BORD, GEH = 0.12, 0.11                    # Bordhöhe; Gehweg an der Brüstung über der Achse der Fahrbahn
GF, KANTE = 4.8, 8.0
F = A.fahrbahn
SEITEN = [-1, 1]                          # Brückenköpfe werden nur für +1 gebaut und gespiegelt eingesetzt
PLATZ = [None]                            # nimmt Wiederholteile auf: PLATZ[0](Name, Ort, Winkel); None baut sie ins Netz


def einzeln(name, O, r):
    """True, wenn das Teil als Wiederholteil notiert wurde. O: Ort, r: Richtung nach außen (+x des Teils)"""
    if PLATZ[0] is None:
        return False
    PLATZ[0](name, O, math.degrees(math.atan2(r[1], r[0])))
    return True


def W(s, t, y):
    x, z, _ = A.ort(s, t)
    dx, dz = x - MX, z - MZ
    return V(dx * math.sin(MA) - dz * math.cos(MA), dx * math.cos(MA) + dz * math.sin(MA), y)


def achsen(s):
    """Richtung längs und quer (Ost +) an der Station s"""
    a = A.ort(s)[2] - MA
    return V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)


def deck(s, t):
    """Oberfläche: Fahrbahn 1,2 % zur Rinne geneigt, Gehweg 1,5 % zum Bord"""
    q = abs(t)
    return F(s) - 0.012 * q if q <= GF else F(s) + GEH - 0.015 * (KANTE - q)


# ------------------------------------------------------------------------------------------------- Fahrbahn und Gehwege
GLEIS = [g + e * 0.725 for g in (-1.35, 1.35) for e in (-1, 1)]


SCHWELLE = (.42, .05)                          # Länge und Fall der Granitschwelle am Fahrbahnende


def schluss(k, s, d):
    """Stirn der Platte am Ende s, d = Richtung nach außen: Schürze 0,6 m tief, damit am Übergang zum Gelände nie ein Spalt offensteht.
    Vor der Fahrbahn liegt eine Granitschwelle, die flach unter den Asphalt der Straße ausläuft: Belagswechsel ohne Schattenfuge"""
    T = [-KANTE, -GF - .17, -GF - .03, -GF, 0.0, GF, GF + .03, GF + .17, KANTE]
    h = lambda t: F(s) + (BORD - .058 if abs(abs(t) - GF - .1) < .08 else 0) if abs(t) > GF and abs(t) < KANTE else deck(s, t)
    G = np.array([[W(s, t, h(t) - y) for t in T] for y in (0, .6)])
    gitter(k, "bord", G, aussen=W(s - d * 5, 0, F(s)), breite=.17)
    X = np.linspace(-GF, GF, 13)
    G = np.array([[W(s + d * u, t, deck(s, t) - y) for t in X] for u, y in ((0, 0), (.10, .001), (SCHWELLE[0], SCHWELLE[1]), (SCHWELLE[0], .6))])
    gitter(k, "bord", G, aussen=G.mean((0, 1)) - UP * 50, knick=40, breite=SCHWELLE[0])


ABSENKUNG = (3.6, .075)                        # Länge und Gefälle der Gehwegrampen an den Brückenenden


def absenkung(k, s, d):
    """Gehwege laufen vor dem Plattenende s als flache Rampe unter das Gelände, so bleibt keine Stufe; d = Richtung nach außen"""
    U_ = np.linspace(0, ABSENKUNG[0], 5)
    for e in (-1, 1):
        def reihe(t, y):
            return [W(s + d * u, e * t, F(s) + y - ABSENKUNG[1] * u) for u in U_]
        X = np.linspace(GF + .17, KANTE, 4)
        G = np.array([reihe(t, GEH - .015 * (KANTE - t)) for t in X])
        gitter(k, "gehwegplatten", G, aussen=G.mean((0, 1)) - UP * 50, uv=np.array([[(s + d * u, t - GF - .17) for u in U_] for t in X]))
        G = np.array([reihe(t, y) for t, y in ((GF, -.50), (GF, -.058), (GF + .015, BORD - .075), (GF + .03, BORD - .060), (GF + .17, BORD - .058))])
        gitter(k, "bord", G, aussen=G.mean((0, 1)) - UP * 5 + V(0, e * 5, 0), knick=25, breite=.17)
        G = np.array([reihe(KANTE, y) for y in (GEH, -.50)])
        gitter(k, "bord", G, aussen=W(s, 0, F(s)), breite=.17)


def bahn(k, s0, s1):
    n = max(2, int((s1 - s0) / 1.5) + 1)
    S = np.linspace(s0, s1, n)
    # Querschnitt: Asphaltplatten außen, Gussasphalt zwischen den Gleisen, Rillenschienen
    T = [(-GF, None)]
    for g in GLEIS:
        i = -1 if (g > 0) == (abs(g) > 1.35) else 1              # Rille liegt zur Gleismitte hin
        q = [g - .055, g + .055]
        T += [(q[0], "schiene"), (q[1], "schiene")]
    T.append((GF, None))
    kanten = [t for t, _ in T]
    for j, (a, b) in enumerate(zip(kanten[:-1], kanten[1:])):
        if j % 2 == 1:                                          # Schiene: Kopf, Rille, Leitkante
            m = (a + b) / 2
            innen = 1 if (m > 0) != (abs(m) > 1.35) else -1
            p = [(-.055, .0), (.004, .0), (.008, -.038), (.036, -.038), (.040, .0), (.055, .0)]
            G = np.array([[W(s, m + innen * x, deck(s, m) + y + .002) for s in S] for x, y in p])
            gitter(k, "schiene", G, aussen=G.mean((0, 1)) - UP * 50, knick=20, kind=S_CAST, breite=.1)
        else:
            mat = "asphaltplatten" if j in (0, len(kanten) - 2) else "gussasphalt"
            X = np.linspace(a, b, 4 if b - a > 1 else 2)
            G = np.array([[W(s, t, deck(s, t)) for s in S] for t in X])
            gitter(k, mat, G, aussen=G.mean((0, 1)) - UP * 50, uv=np.array([[(s, t) for s in S] for t in X]))
    for e in (-1, 1):                                          # Granitbord und Zementplatten
        p = [(GF, -.058), (GF + .015, BORD - .075), (GF + .03, BORD - .060), (GF + .17, BORD - .058)]
        G = np.array([[W(s, e * t, F(s) + y) for s in S] for t, y in p])
        gitter(k, "bord", G, aussen=G.mean((0, 1)) - UP * 5 + V(0, e * 5, 0), knick=25, breite=.17)
        X = np.linspace(GF + .17, KANTE, 4)
        G = np.array([[W(s, e * t, deck(s, t)) for s in S] for t in X])
        gitter(k, "gehwegplatten", G, aussen=G.mean((0, 1)) - UP * 50, uv=np.array([[(s, t - GF - .17) for s in S] for t in X]))


# ------------------------------------------------------------------------------------------------------- Eisenüberbau
class Bogen:
    """halbe oder ganze Stromöffnung zwischen zwei Pfeilern; Bogenunterkante als Kreisbogen aus Stich und Stützweite"""

    def __init__(self, s0, s1, stich, scheitel, knoten):
        self.a, self.b = s0, s1
        self.m = (s0 + s1) / 2
        self.l = (s1 - s0) / 2 - 1.125
        self.R = (self.l ** 2 + stich ** 2) / (2 * stich)
        self.y = scheitel
        self.n = knoten

    def unten(self, s):
        return self.y - self.R + math.sqrt(max(self.R ** 2 - (s - self.m) ** 2, 0))

    def hoch(self, s):
        return 0.80 + 0.20 * min(abs(s - self.m) / self.l, 1)

    def oben(self, s):
        return self.unten(s) + self.hoch(s)

    def teilung(self):
        """Knotenabstand: 18 Felder von 2,84 m (Mitte) oder 2,68 m (Seiten), dazu 0,88 m bis zum Kämpfer"""
        return (2 * self.l - 1.76) / self.n

    def punkte(self):
        return [self.m + self.teilung() * (i - self.n / 2) for i in range(self.n + 1)]


RIPPEN = [-7.2, -4.32, -1.44, 1.44, 4.32, 7.2]
TRAEGER = 0.50                             # Unterkante der Querträger unter der Fahrbahn
# Rautengitter am Außenträger, aus Klettes Fig. 4 zurückgerechnet (Kamera an 40 Punkten bestimmt): Oberkante unter der Fahrbahn, Höhe,
# Breite der Lisenen an den Knoten, vier Rauten je Feld, zweieinhalb übereinander; es beginnt am dritten Knoten neben dem Scheitel
GITTER_O, GITTER_H, LISENE = 0.66, 1.04, 0.24


def ueberbau(k, T, B, s0, s1):
    K = [s for s in B.punkte() if s0 - .01 <= s <= s1 + .01]
    lage = lambda s, t, y: W(s, t, y)
    for t in RIPPEN:
        aussen = abs(t) > 7
        S = np.linspace(max(s0, B.m - B.l), min(s1, B.m + B.l), 25)
        secs = []
        for s in S:
            y, h = B.unten(s), B.hoch(s)
            secs.append(kit.boxsec(lage(s, t, y + h / 2), V(0, 1, 0), UP, .56, h, .08, .022))
        k.sweep(HELL if aussen else EISEN, secs, S_RIVET, top=[B.oben(s) for s in S])
        if aussen:                                             # Kopfleiste und Fußleiste am Außenbogen, Nietreihen
            e = 1 if t > 0 else -1
            q = np.tile(V(0, e, 0), (len(S), 1))
            zug(k, HELL, [lage(s, t + e * .28, B.oben(s)) for s in S], q, [(-.05, .0), (.05, .0), (.07, .025), (.07, .055), (.03, .075), (-.05, .075)], zu=False, kind=S_CAST, flip=e, breite=.1)
            zug(k, HELL, [lage(s, t + e * .28, B.unten(s)) for s in S], q, [(-.05, -.04), (.03, -.04), (.045, -.02), (.045, .012), (-.05, .012)], kind=S_CAST, flip=e, breite=.1)
            for y, dy in ((.075, 1), (.135, 1), (-.075, 0), (-.135, 0)):
                for s in np.arange(S[0] + .06, S[-1], .12 if abs(y) < .1 else .12):
                    z = (B.unten(s) if dy else B.oben(s)) + y
                    T.platz("NIET", lage(s, t + e * .201, z), 90.0 * e)
    # Fahrbahnrost: Querträger an jedem Knoten und dazwischen, Längsträger, Buckelbleche
    Q = sorted(set(round(x, 3) for i in range(len(K) - 1) for x in (K[i], (K[i] + K[i + 1]) / 2)) | {round(K[-1], 3)})
    for s in Q:
        y = F(s) - .20
        k.beam(EISEN, lage(s, -7.55, y - .15), lage(s, 7.55, y - .15), .16, .30, lip=.07, tf=.016, kind=S_RIVET)
    S = np.linspace(s0, s1, 14)
    for t in np.arange(-6.72, 7, .96):
        for a, b in zip(S[:-1], S[1:]):
            k.beam(EISEN, lage(a, t, F(a) - .27), lage(b, t, F(b) - .27), .10, .18, lip=.045, tf=.012, kind=S_RIVET)
    X = np.linspace(-7.9, 7.9, 6)
    gitter(k, EISEN, [[lage(s, t, F(s) - .185) for s in S] for t in X], aussen=V((s0 + s1) / 2 - A.MITTE, 0, 60), kind=S_CAST, breite=1.0)
    for i, s in enumerate(K):
        yo, yu, h = F(s) - TRAEGER, B.unten(s), B.hoch(s)
        frei = yo - (yu + h)
        for a, b in zip(RIPPEN[:-1], RIPPEN[1:]):               # Querverband
            for z0, z1 in ((yu + .10, yu + h - .10), (yu + h - .10, yu + .10)):
                k.beam(EISEN, lage(s, a + .28, z0), lage(s, b - .28, z1), .09, .012, side=V(1, 0, 0), kind=S_RIVET)
            for z in (yu + .08, yu + h - .08):
                k.beam(EISEN, lage(s, a + .28, z), lage(s, b - .28, z), .10, .10, lip=.042, tf=.012, kind=S_RIVET)
            if frei > .5:
                for z0, z1 in ((yu + h, yo), (yo, yu + h)):
                    k.beam(EISEN, lage(s, a + .1, z0), lage(s, b - .1, z1), .08, .012, side=V(1, 0, 0), kind=S_RIVET)
            if i + 1 < len(K):                                  # Windverband in der Untersicht
                s2 = K[i + 1]
                for t0, t1 in ((a, b), (b, a)):
                    k.beam(EISEN, lage(s, t0, yu + .03), lage(s2, t1, B.unten(s2) + .03), .09, .012, kind=S_RIVET)
        if frei < .06:
            continue
        for t in RIPPEN:
            if abs(t) < 7:
                k.beam(EISEN, lage(s, t, yu + h), lage(s, t, yo), .18, .18, lip=.07, tf=.012, side=V(1, 0, 0), kind=S_RIVET)
                if i + 1 < len(K):                              # gekreuzte Diagonalen der Innenträger
                    s2 = K[i + 1]
                    if F(s2) - TRAEGER - B.oben(s2) > .25 or frei > .5:
                        k.beam(EISEN, lage(s, t - .05, yo), lage(s2, t - .05, max(B.oben(s2), 0)), .012, .09, side=V(0, 1, 0), kind=S_RIVET)
                        k.beam(EISEN, lage(s, t + .05, yu + h), lage(s2, t + .05, F(s2) - TRAEGER), .012, .09, side=V(0, 1, 0), kind=S_RIVET)
            else:                                               # Außenträger: Stütze mit leichter Schwellung
                L = F(s) - GITTER_O - GITTER_H - (yu + h) - .10
                if L > .12:
                    p = [(.115, .0), (.115, .05), (.085, .08)] + [(.062 + .030 * math.sin(math.pi * f), .08 + (L - .16) * f) for f in np.linspace(0, 1, 9)] + [(.085, L - .08), (.115, L - .05), (.115, L)]
                    if L > .3:
                        dreh(k, HELL, lage(s, t, yu + h + .07), p, 14, kind=S_CAST)
    # Rautengitter unter dem Deck, von der Bogenoberkante abgeschnitten; im Scheitel geschlossenes Blech
    tl = B.teilung()
    O = lambda s: F(s) - GITTER_O
    U = lambda s: max(O(s) - GITTER_H, B.oben(s) + .075)
    innen = lambda s: abs(s - B.m) < 3 * tl - .01
    for t in (-7.2, 7.2):
        e = 1 if t > 0 else -1
        S = np.unique(np.round(np.r_[np.linspace(s0, s1, 40), [x for x in (B.m - 3 * tl, B.m + 3 * tl) if s0 < x < s1]], 4))
        for a, b in zip(S[:-1], S[1:]):
            c = (a + b) / 2
            k.beam(HELL, lage(a, t, O(a) - .035), lage(b, t, O(b) - .035), .18, .07, lip=.05, tf=.012, kind=S_RIVET)
            if innen(c):
                k.quad(HELL, *[lage(s, t + e * .02, y) for s, y in ((a, B.oben(a)), (b, B.oben(b)), (b, O(b) - .03), (a, O(a) - .03))], n=V(0, e, 0), kind=S_RIVET)
            elif U(c) > B.oben(c) + .08:
                k.beam(HELL, lage(a, t, U(a) + .035), lage(b, t, U(b) + .035), .18, .07, lip=.05, tf=.012, kind=S_RIVET)
        for s in K:                                             # Lisene am Knoten, darunter die Lasche auf dem Bogen
            if not innen(s):
                k.box(HELL, lage(s, t + e * .012, (O(s) + U(s)) / 2), V(LISENE / 2, 0, 0), V(0, .022, 0), UP * ((O(s) - U(s)) / 2), kind=S_RIVET)
                for y in np.arange(U(s) + .12, O(s) - .06, .12):
                    for x in (-.085, .085):
                        T.platz("NIET", lage(s + x, t + e * .034, y), 90.0 * e)
            k.box(HELL, lage(s, t + e * .207, B.oben(s) - .16), V(.09, 0, 0), V(0, .008, 0), UP * .13, kind=S_RIVET)
            for x, y in ((-.05, -.08), (.05, -.08), (-.05, -.24), (.05, -.24)):
                T.platz("NIET", lage(s + x, t + e * .215, B.oben(s) + y), 90.0 * e)
        pw, ph = (tl - LISENE) / 4, GITTER_H / 2.5
        rand = [s for s in B.punkte()]
        felder = [(rand[0] - tl, rand[0])] + list(zip(rand[:-1], rand[1:])) + [(rand[-1], rand[-1] + tl)]
        for x0, x1 in felder:
            a, b = x0 + LISENE / 2, x1 - LISENE / 2
            if x1 < s0 or x0 > s1 or innen((a + b) / 2):
                continue
            for j in range(-3, 8):
                for d in (1, -1):
                    z = np.linspace(0, GITTER_H, 40)
                    x = a + j * pw + d * z / ph * pw
                    P = [(p, O(p) - GITTER_H + q) for p, q in zip(x, z) if max(a, s0) - .03 <= p <= min(b, s1) + .03]
                    P = [(p, q) for p, q in P if q >= U(p) - .01]
                    if len(P) > 3:
                        k.beam(HELL, lage(P[0][0], t + e * d * .007, P[0][1]), lage(P[-1][0], t + e * d * .007, P[-1][1]), .012, .068, side=V(0, 1, 0), kind=0)
            for j in range(1, 8):                               # Niete an den Kreuzungen
                for i in range(6):
                    p, q = a + j * pw / 2, i * ph / 2
                    if (i + j) % 2 == 0 and max(a, s0) < p < min(b, s1) and U(p) + .08 < O(p) - GITTER_H + q < O(p) - .08:
                        T.platz("NIET", lage(p, t + e * .014, O(p) - GITTER_H + q), 90.0 * e)
    # Gehwegkonsolen und Gussgesims
    for e in (-1, 1):
        S = np.linspace(s0, s1, 30)
        q = np.tile(V(0, e, 0), (len(S), 1))
        prof = [(-.45, .0), (.22, .0), (.25, -.015), (.25, -.07)] + rundung(.24, -.08, .13, -.19, 5, 1) + [(.13, -.215), (.10, -.22), (.10, -.27), (-.45, -.27)]
        zug(k, HELL, [lage(s, e * KANTE, F(s) + GEH - .014) for s in S], q, prof, kind=S_CAST, flip=e, breite=.3)     # Oberseite unter den Platten
        d = (K[1] - K[0]) / 4
        for s in np.arange(K[0] - d * math.floor((K[0] - s0 - .05) / d), s1 + .01, d):
            if s < s0:
                continue
            T.platz("GKON", lage(s, e * 7.36, F(s) + GEH - .27), 90.0 * e)


def kaempfer(k, B, sw, d, t):
    """Steinerner Bogenanfang (Klette: konsolartig aus dem Pfeiler dem Eisen entgegengeführt, Fig. 4). sw: Pfeilerflucht, d: Richtung in die
    Öffnung, t: Bogenträger. Oben Vorlage bis unter das Gitter, unten die eingerollte Konsole; am Außenträger mit Voluten und Gehänge"""
    s1 = sw + d * 1.125
    o, u = B.oben(s1), B.unten(s1)
    aussen = abs(t) > 7
    br = .46 if aussen else .40
    yg = F(sw + d * .5) - (GITTER_O + GITTER_H - .01 if aussen else TRAEGER)
    hohl = [(.62 + .48 * (1 - math.cos(w)), o + .14 + .85 * (1 - math.sin(w))) for w in np.linspace(0, math.pi / 2, 8)]
    prof = [(.62, yg), (.62, (yg + hohl[0][1]) / 2)] + hohl + [(1.125, o + .12), (1.125, u - .06), (1.17, u - .10), (1.20, u - .18), (1.18, u - .27), (1.10, u - .34)]
    prof += [tuple(q) for q in kurve([(1.10, u - .34), (1.13, u - .52), (1.12, u - .78), (1.00, u - 1.06), (.78, u - 1.32), (.60, u - 1.58), (.50, u - 1.86), (.36, u - 2.10), (.10, u - 2.26), (-.05, u - 2.28)], 3)][1:]
    P = lambda x, y, q: W(sw + d * x, t + q, y)
    kw = dict(top=yg, base=u - 2.3)
    f = .035
    G = np.array([[P(x - f, y, -br), P(x, y, -br + f), P(x, y, -br / 3), P(x, y, br / 3), P(x, y, br - f), P(x - f, y, br)] for x, y in prof])
    aus = np.array([[P(-1.0, (a[1] + b[1]) / 2, 0)] for a, b in zip(prof[:-1], prof[1:])])
    gitter(k, STEIN, G, aussen=aus, uv=[[(q, y) for q in (-br, -br + f, -.15, .15, br - f, br)] for _, y in prof], kind=WERK, breite=0.0, knick=35, **kw)
    for e in (-1, 1):
        G = np.array([[P(-.05 + (x - f + .05) * v, y, e * br) for v in (0, .5, 1)] for x, y in prof])
        gitter(k, STEIN, G, aussen=P(.4, o, 0), uv=[[(x * v, y) for v in (0, .5, 1)] for x, y in prof], kind=WERK, breite=0.0, **kw)
    k.quad(STEIN, P(-.05, yg, -br), P(.62, yg, -br), P(.62, yg, br), P(-.05, yg, br), n=UP, kind=WERK, **kw)
    g = dict(kind=WERK, breite=0.0, **kw)
    blatt(k, STEIN, P(1.10, u - .42, 0), V(0, 1, 0), E(V(-d * .25, 0, -1)), V(d, 0, 0), 1.25, .62, .16, 4, .035, 12, **g)
    if not aussen:
        return
    X, r_ = V(d, 0, 0), V(0, 1 if t > 0 else -1, 0)
    O = P(0, 0, r_[1] * (br + .004))
    # Außenseite: Rundstab um die Vorlage, Kanneluren am Bogenfuß, große Volute, darunter Gehänge
    rand = [(x - .09, y) for x, y in prof if o + .02 < y] + [(1.03, u - .02)]
    rohr(k, STEIN, eben(O, X, UP, np.array(rand)), .030, 7, **g)
    rohr(k, STEIN, eben(O, X, UP, np.array([(.09, yg - .02), (.09, u - .04), (.17, u - .30)])), .030, 7, **g)
    for x in (.36, .54, .72, .90):
        rohr(k, STEIN, eben(O, X, UP, np.array([(x, o + .10), (x, o - .2), (x, u + .10)])), [.020, .045, .030], 8, **g)
        ellipsoid(k, STEIN, O + X * x + UP * (u + .02), X * .055, UP * .055, r_ * .05, 10, 4, halb=True, **g)
    rohr(k, STEIN, eben(O, X, UP, np.concatenate([[(.16, u - .22), (.45, u - .20), (.74, u - .27)], spirale((.70, u - .70), .40, math.pi * .42, -1.45, .16, 34)])), np.linspace(.050, .028, 37), 8, **g)
    ellipsoid(k, STEIN, O + X * .70 + UP * (u - .70), X * .085, UP * .085, r_ * .07, 12, 5, halb=True, **g)
    blatt(k, STEIN, O + X * .40 + UP * (u - .95) + r_ * .01, X, E(-UP + X * .06), r_, 1.05, .48, .16, 4, .032, 12, **g)
    for s, a, l in ((-1, .45, .55), (1, .40, .62)):
        dl = E(-UP + X * s * a)
        blatt(k, STEIN, O + X * (.40 + s * .12) + UP * (u - .92) + r_ * .008, E(np.cross(dl, r_)), dl, r_, l, .24, .30, 3, .024, 9, **g)
    for x in (.20, .34, .48, .62):                              # Muschelrand über der Volute
        ellipsoid(k, STEIN, O + X * x + UP * (u - .11), X * .058, UP * .058, r_ * .05, 10, 4, halb=True, **g)
    # Gusslaub unter dem Gitter im letzten Feld
    g = dict(kind=S_CAST, breite=.2)
    C = P(1.30, yg - .02, 0)
    for s in (-1, 1):
        rohr(k, HELL, eben(C, X * s, UP, np.concatenate([[(.0, -.02), (.18, -.05)], spirale((.36, -.24), .20, math.pi * .55, -1.3, .2, 24)])), np.linspace(.030, .016, 26), 6, **g)
        dl = E(-UP + X * s * .75)
        blatt(k, HELL, C + X * s * .10 - UP * .06, E(np.cross(dl, r_)), dl, r_, .58, .26, .35, 3, .02, 9, **g)
        dl = E(X * s - UP * .18)
        blatt(k, HELL, C + X * s * .05 - UP * .04, E(np.cross(dl, r_)), dl, r_, .60, .20, .35, 3, .018, 9, **g)
    blatt(k, HELL, C - UP * .04, X, -UP, r_, .84, .34, .30, 4, .024, 12, **g)
    ellipsoid(k, HELL, C - UP * .10 + r_ * .05, X * .075, UP * .075, r_ * .06, 12, 5, halb=True, **g)


def gehwegkonsole():
    """Gusskonsole unter dem Gehweg der Strombrücke, Wand bei x = 0, Ausladung +x"""
    k = Kit(1000.0)
    p = [(.0, .0), (.72, .0), (.74, -.05), (.69, -.10), (.60, -.12), (.46, -.15), (.33, -.23), (.24, -.33), (.18, -.40), (.08, -.44), (.0, -.44)]
    k.plate(HELL, [V(a, 0, b) for a, b in p], V(0, 1, 0), .075, S_CAST)
    for sx in (-1, 1):
        rohr(k, HELL, [V(a, sx * .04, b) for a, b in spirale((.60, -.065), .05, 0, 1.2, .25, 12)], .012, 5, kind=S_CAST)
        rohr(k, HELL, [V(a, sx * .04, b) for a, b in spirale((.11, -.34), .075, math.pi / 2, 1.2, .25, 12)], .014, 5, kind=S_CAST)
    werkstein(k, HELL, V(.40, 0, .012), V(0, .06, 0), V(.36, 0, 0), V(0, 0, .014), .004, kind=S_CAST, breite=.1)
    return k


# --------------------------------------------------------------------------------------------------------- Uferpfeiler
class Pfeiler:
    """Pfeiler mit gerundeten Vorköpfen; umriss(d): Grundriss, um d nach außen versetzt"""

    def __init__(self, sc, b, tm, e, kante=1.35, r=4.15, tk=13.0, konsolen=None, kappe=False):
        self.sc, self.b, self.tm, self.e, self.kr, self.r, self.tk = sc, b, tm, e, kante, r, tk
        self.konsolen = KONSOLEN if konsolen is None else [math.radians(w) for w in konsolen]
        self.kappe = kappe                                 # Kugelkappe über dem Wulst (Flutbrücke) statt der Glocke (Strombrücke)
        self.flucht = r - .43                              # Halbmesser der Zwischenbögen unter der Kanzel
        w = np.linspace(-math.pi / 2, math.pi / 2, 33)
        self.w = w
        self.u = None

    def umriss(self, d, n=33):
        w = self.w
        o = [(self.sc + (self.b + d) * math.sin(a), self.tm + (self.e + d) * math.cos(a)) for a in w]
        o += [(self.sc + self.b + d, t) for t in (6.4, 4.2, 2.1, 0, -2.1, -4.2, -6.4)]
        o += [(self.sc + (self.b + d) * math.sin(-a), -self.tm - (self.e + d) * math.cos(a)) for a in w]
        o += [(self.sc - self.b - d, t) for t in (-6.4, -4.2, -2.1, 0, 2.1, 4.2, 6.4)]
        return np.array([W(s, t, 0) for s, t in o])

    def bogenlaenge(self):
        P = self.umriss(0)
        P = np.concatenate([P, P[:1]])
        return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

    def mantel(self, k, mat, prof, y0, nr, kind=WERK, **kw):
        G = np.array([self.umriss(d) + UP * (y0 + y) for d, y in prof])
        u = self.bogenlaenge() + 1.35 * nr + .4 * math.sin(nr * 2.3)
        v = [y0 + y for _, y in prof]
        uv = np.stack(np.meshgrid(u, v), 2)
        m = W(self.sc, 0, y0 + np.mean([y for _, y in prof]))
        gitter(k, mat, G, zu=True, aussen=m, uv=uv, kind=kind, breite=0.0, **kw)

    def rand(self, sg):
        """Außenkante der Kanzel in (s, t), von Süden nach Norden, dazu die Länge der geraden Anschlüsse"""
        a, r, c = self.kr, self.r, self.sc
        o = [(c - r - a + a * math.sin(f), KANTE + a - a * math.cos(f)) for f in np.linspace(0, math.pi / 2, 9)]
        o += [(c - r * math.cos(f), self.tk + r * math.sin(f)) for f in np.linspace(0, math.pi, 41)]
        o += [(c + r + a - a * math.sin(f), KANTE + a - a * math.cos(f)) for f in np.linspace(math.pi / 2, 0, 9)]
        return [(s, sg * t) for s, t in o]


def pfad(pts):
    """Raumpunkte am Deckrand und Außenrichtungen (sg = Seite)"""
    sg = 1 if pts[0][1] > 0 else -1
    P = np.array([W(s, t, F(s) + GEH) for s, t in pts])
    T = np.gradient(P, axis=0)
    T[:, 2] = 0
    T = E(T)
    return P, np.stack([-T[:, 1], T[:, 0], np.zeros(len(P))], 1) * sg


GESIMSPROFIL = [(-.42, .0), (-.24, .0), (-.24, .10), (.34, .10), (.385, .085), (.40, .055), (.40, -.075), (.365, -.10), (.365, -.27)] + rundung(.365, -.27, .27, -.35, 5, 1)[1:] + [(.22, -.36), (.20, -.38), (.20, -.44), (-.42, -.44)]
KONSOLEN = [math.radians(w) for w in (-107, -63, -24, 24, 63, 107)]          # Winkel um die Kanzelmitte, 0 = flussab bzw. flussauf


def keilstein(k, Q, a, b, d0, d1, vor, m, nr, kw, fase=.035):
    """Bogenstein zwischen den Winkeln a und b und den Höhen d0 bis d1 über der Laibung; Q(f, d, o): Punkt, o Meter vor der Wandflucht"""
    g, u = (b - a) * .07, 1.35 * nr
    d = d1 - d0
    R = [[Q(a, d0, 0), Q(b, d0, 0), Q(b, d1, 0), Q(a, d1, 0)], [Q(a, d0, vor - fase), Q(b, d0, vor - fase), Q(b, d1, vor - fase), Q(a, d1, vor - fase)],
         [Q(a + g, d0 + fase, vor), Q(b - g, d0 + fase, vor), Q(b - g, d1 - fase, vor), Q(a + g, d1 - fase, vor)]]
    gitter(k, STEIN, R, zu=True, aussen=m, uv=[[(u + x, y) for x, y in ((.3, 0), (.9, 0), (.9, d), (.3, d), (.3, 0))]] * 3, kind=WERK, breite=0.0, knick=20, **kw)
    n = E(np.cross(R[2][1] - R[2][0], R[2][3] - R[2][0]))
    n = n if n @ (R[2][0] - R[0][0]) > 0 else -n
    k.quad(STEIN, *R[2], n, [(u + x, y) for x, y in ((.35, 0), (.85, 0), (.85, d), (.35, d))], kind=WERK, width=0.0, **kw)


def diamant(k, Q, a, b, d0, d1, rand, vor, m, nr, kw):
    """Bogenstein als dachförmiger Diamantquader: vier Schrägen steigen vom Rand (rand Meter vor der Flucht) zu einem radialen Grat"""
    c, u, d = (a + b) / 2, 1.35 * nr, d1 - d0
    g0, g1 = d0 + .17, d1 - .17
    E4 = [Q(a, d0, rand), Q(b, d0, rand), Q(b, d1, rand), Q(a, d1, rand)]
    H4 = [Q(a, d0, 0), Q(b, d0, 0), Q(b, d1, 0), Q(a, d1, 0)]
    gitter(k, STEIN, [H4, E4], zu=True, aussen=m, uv=[[(u + .4, 0)] * 5, [(u + .4, .1)] * 5], kind=WERK, breite=0.0, knick=20, **kw)
    # schmaler Randschlag, dann die Schrägen
    s = (b - a) * .06
    J4 = [Q(a + s, d0 + .035, rand), Q(b - s, d0 + .035, rand), Q(b - s, d1 - .035, rand), Q(a + s, d1 - .035, rand)]
    gitter(k, STEIN, [E4, J4], zu=True, aussen=m, uv=[[(u + .4, 0)] * 5, [(u + .45, .1)] * 5], kind=WERK, breite=0.0, knick=20, **kw)
    G0, G1 = Q(c, g0, rand + vor), Q(c, g1, rand + vor)
    for P in ((J4[0], J4[1], G0), (J4[2], J4[3], G1), (J4[1], J4[2], G1, G0), (J4[3], J4[0], G0, G1)):
        P = [np.asarray(x, float) for x in P]
        n = E(np.cross(P[1] - P[0], P[2] - P[0]))
        n = n if n @ (P[0] - m) > 0 else -n
        for tri in ((0, 1, 2), (0, 2, 3))[:len(P) - 2]:
            k.tri(STEIN, [P[i] for i in tri], n, [(u + .35 + .4 * (i in (1, 2)), d * (i > 1)) for i in tri], kind=WERK, width=0.0, **kw)


def modillon(k, O, r, t, kw):
    """Volutenkonsole unter der Kragplatte (Aufnahme der Neustädter Flutbrücke): Deckleiste, S-Schwung mit Akanthusblatt, Tropfleiste. O: Wandflucht auf Gehweghöhe"""
    if einzeln("MODI", O, r):
        return
    werkstein(k, STEIN, O + r * .17 + UP * -.475, t * .42, r * .22, UP * .035, .014, 3, sicht="+x-x+y-z", **kw)
    S = kurve([(.33, -.51), (.355, -.58), (.33, -.68), (.23, -.77), (.15, -.87), (.13, -.98), (.10, -1.07), (.0, -1.10)], 3)
    B = np.interp([-y for _, y in S], [.5, .8, 1.1], [.35, .31, .27])
    X = [(-1, 0), (-1, 1), (-.70, 1), (-.62, .75), (.62, .75), (.70, 1), (1, 1), (1, 0)]
    G = np.array([[O + t * x * w + r * (-.05 if v == 0 else max(a - (.03 if v == .75 else 0), 0)) + UP * y for x, v in X] for (a, y), w in zip(S, B)])
    M = np.array([[O + r * a * .4 + UP * (y + .05)] for a, y in S[:-1]])
    gitter(k, STEIN, G, aussen=M, kind=WERK, breite=0.0, knick=40, **kw)
    for s in (-1, 1):
        rohr(k, STEIN, eben(O + t * s * .345, r, UP, spirale((.21, -.63), .115, .4, -1.2, .22, 14)), .030, 6, kind=WERK, breite=0.0, **kw)
        blatt(k, STEIN, O + t * s * .10 + r * .30 + UP * -.62, E(t + r * .1), E(-UP + t * s * .35 - r * .2), E(r - UP * .2), .30, .20, .35, 3, .02, 8, kind=WERK, breite=0.0, **kw)
    blatt(k, STEIN, O + r * .30 + UP * -.60, t, E(-UP - r * .42), E(r - UP * .42), .46, .27, .30, 3, .028, 10, kind=WERK, breite=0.0, **kw)


def schlussstein(k, O, ex, r, yb, kw):
    """Scheitelkonsole einer Flutöffnung: greift über die Plattenkante, Kartuschenkopf mit Voluten, Flügelranken auf dem Fries, Muschel am Fuß"""
    X = kurve([(.10, yb - .06), (.24, yb - .02), (.34, yb + .10), (.33, yb + .26), (.24, yb + .42), (.23, yb + .62), (.27, yb + .80), (.40, yb + 1.0), (.50, -.42), (.53, -.22), (.53, .02), (.50, .10), (.42, .13)], 3)
    W_ = np.interp([y for _, y in X], [yb, yb + .8, -.42, .13], [.27, .30, .42, .45])
    T = [(-1, 0), (-1, 1), (-.62, 1), (-.54, .8), (.54, .8), (.62, 1), (1, 1), (1, 0)]
    G = np.array([[O + ex * x * w + r * (0 if v == 0 else a - (.035 if v == .8 else 0)) + UP * y for x, v in T] for (a, y), w in zip(X, W_)])
    gitter(k, STEIN, G, aussen=np.array([[O + r * a * .4 + UP * y] for a, y in (X[1:] + X[:-1]) / 2]), kind=WERK, breite=0.0, knick=40, **kw)
    k.quad(STEIN, G[-1][0], G[-1][1], G[-1][6], G[-1][7], UP, kind=WERK, **kw)
    werkstein(k, STEIN, O + r * .17 + UP * (yb + .74), ex * .36, r * .19, UP * .035, .014, 4, sicht="+x-x+y+z-z", **kw)
    g = dict(kind=WERK, breite=0.0, **kw)
    # Muschel mit Perlen am Fuß
    for j in range(-3, 4):
        d = E(-UP * math.cos(j * .40) + ex * math.sin(j * .40))
        blatt(k, STEIN, O + r * .27 + UP * (yb + .13), E(np.cross(d, r)), d, r, .30 - .02 * abs(j), .115, .45, 1, .022, 7, **g)
    ellipsoid(k, STEIN, O + r * .33 + UP * (yb + .14), ex * .11, UP * .11, r * .09, 12, 5, halb=True, **g)
    # Kopf: Oval im Rahmen, Voluten, Blattschopf
    c = O + r * .53 + UP * -.17
    ellipsoid(k, STEIN, c, ex * .19, UP * .22, r * .10, 18, 5, halb=True, **g)
    rohr(k, STEIN, [c + ex * .24 * math.cos(w) + UP * .275 * math.sin(w) + r * .02 for w in np.linspace(0, TAU, 25)], .035, 6, **g)
    for s in (-1, 1):
        rohr(k, STEIN, eben(c + r * .03, ex * s, UP, kurve(np.concatenate([spirale((.36, .20), .12, math.pi, -1.1, .22, 14)[::-1], [(.25, .02), (.30, -.16)], spirale((.33, -.33), .09, math.pi * .7, 1.0, .25, 12)]), 2)), .042, 6, **g)
        # Flügelranken auf dem Fries unter der Platte
        P = kurve([(.36, -.66), (.62, -.60), (.90, -.72), (1.18, -.84), (1.42, -.74)], 5)
        rohr(k, STEIN, eben(O + r * .11, ex * s, UP, np.concatenate([P, spirale((1.42, -.86), .12, math.pi / 2, -1.0, .25, 10)])), np.r_[np.linspace(.07, .04, len(P)), np.linspace(.04, .02, 10)], 6, **g)
        for x, y, w, l in ((.50, -.60, .5, .34), (.72, -.62, .9, .36), (.96, -.76, .7, .34), (1.18, -.82, 1.0, .30), (.62, -.66, -.5, .34), (.90, -.76, -.8, .32), (1.12, -.86, -.7, .28)):
            d = E(ex * s * math.cos(w) + UP * math.sin(w))
            blatt(k, STEIN, O + r * .08 + ex * s * x + UP * y, E(np.cross(d, r)), d, r, l, .20, .38, 3, .022, 8, **g)
    for j in range(-2, 3):
        d = E(UP * math.cos(j * .45) + ex * math.sin(j * .45))
        blatt(k, STEIN, O + r * .50 + UP * .06, E(np.cross(d, r)), d, r, .32 - .03 * abs(j), .14, .42, 2, .02, 8, **g)


def pfeiler(k, Pf, boden, wasser):
    c = Pf.sc
    y0 = F(c) + GEH
    kw = dict(top=y0, base=wasser if wasser else boden, wet=1.0 if wasser else 0.0)
    # Hals: glatte Schichten, eine bossierte Schicht, vortretendes Band (Höhen aus der Aufnahme von 1895 zurückgerechnet)
    for j, (o, u, d) in enumerate(((-.44, -.90, -.70), (-.90, -1.36, -.70), (-1.36, -1.81, -.70), (-1.81, -2.26, -.70), (-2.26, -2.71, -.74), (-2.71, -3.15, -.60))):
        Pf.mantel(k, STEIN, [(-.80, o), (d - .07, o - .012), (d, o - .035), (d + .004, (o + u) / 2), (d, u + .035), (d - .07, u + .012), (-.80, u)], y0, 3 + j, **kw)
    P = Pf.umriss(-.74)
    P = np.concatenate([P, P[:1]])
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(round(l[-1] / .74))
    m = W(c, 0, 0)
    for i in range(n):
        q0, q1 = (np.array([np.interp((i + f) * l[-1] / n, l, P[:, j]) for j in range(3)]) for f in (.02, .98))
        ex = E(q1 - q0)
        ey = V(-ex[1], ex[0], 0)
        mm = (q0 + q1) / 2
        ey = ey if ey @ (mm - W(c, max(-Pf.tm, min(Pf.tm, mm[1])), 0)) > 0 else -ey
        werkstein(k, STEIN, mm + UP * (y0 - 2.485) + ey * .01, ex * np.linalg.norm(q1 - q0) / 2, ey * .09, UP * .205, .03, i, sicht="+x-x+y+z-z", rauh=.055, **kw)
    # Glocke, zwei Leisten, Wulst, Unterschneidung
    glocke = [(-.72, -3.15), (-.72, -3.19), (-.69, -3.21)] + [(-.69 + .80 * (1 - math.cos(f)), -3.21 - .69 * math.sin(f) / math.sin(1.42)) for f in np.linspace(.08, 1.42, 11)]
    if Pf.kappe:
        glocke = [(-.72, -3.15), (-.70, -3.19)] + [(-.62 + .66 * math.sin(f), -3.22 - 1.45 * (1 - math.cos(f))) for f in np.linspace(.12, math.pi / 2, 11)]
    Y = glocke[-1][1] + 3.90                               # Leisten und Wulst sitzen unter der Glocke bzw. Kappe
    d = glocke[-1][0]
    z = len(glocke)
    glocke += [(d + .03, -3.905), (d + .035, -4.02), (d + .015, -4.03), (d + .05, -4.055), (d + .075, -4.075), (d + .08, -4.21), (d + .062, -4.225), (d + .062, -4.25)]
    d = glocke[-1][0]
    glocke += [(d + (.43 - d) * math.sin(math.pi / 2 * f), -4.25 - .42 * (1 - math.cos(math.pi / 2 * f))) for f in np.linspace(.12, 1, 7)]
    glocke += [(.43 - .13 * (1 - math.cos(f)), -4.67 - .36 * math.sin(f)) for f in np.linspace(.2, 1.5, 7)]
    glocke += [(.20, -5.06), (.06, -5.09), (.02, -5.14), (.0, -5.22), (.0, -5.35)]
    glocke = glocke[:z] + [(a, b + Y) for a, b in glocke[z:]]
    Pf.mantel(k, STEIN, glocke, y0, 7, knick=32, **kw)
    # Schaft: Schichten mit schräg eingezogener Lagerfuge, nach unten breiter
    y, d, j = glocke[-1][1], .0, 0
    while y0 + y > (wasser + .6 if wasser else boden - .1):
        h = .93 + .04 * math.sin(j * 2.1)
        d2 = d + .055 + .012 * j
        Pf.mantel(k, STEIN, [(d - .05, y), (d - .045, y - .022), (d + .012, y - .05), (d + .035, y - .12), (d2 + .01, y - h * .6), (d2 + .012, y - h + .045), (d2 - .02, y - h + .012), (d2 - .05, y - h)], y0, 11 + j, **kw)
        y, d, j = y - h, d2, j + 1
    Pf.mantel(k, STEIN, [(d + .10, y + .02), (d + .28, y), (d + .30, y - .05), (d + .34, y - (6.0 if wasser else 1.5))], y0, 31, **kw)
    # Kanzeln
    for sg in (-1, 1):
        R = Pf.rand(sg)
        P, N = pfad(R)
        mitte = W(c, sg * (KANTE + 1.6 if Pf.tk > 11 else KANTE + .5), y0)
        for h, mat, um in ((.0, "gehwegplatten", -1), (-.44, STEIN, 1)):
            Q = np.concatenate([P, P[:1]]) + UP * h
            m = mitte + UP * h
            G = np.stack([np.repeat(m[None], len(Q), 0), Q])
            gitter(k, mat, G, aussen=m + UP * 50 * um, uv=G[:, :, :2] - G[0, 0, :2], kind=LEIBUNG if um > 0 else 0, knick=10, top=y0, base=boden)
        # Konsolen über dem Hals, dazwischen Segmentbögen aus Keilsteinen
        ort = lambda a, r: W(c + r * math.sin(a), sg * (Pf.tk + r * math.cos(a)), y0)
        ta = KANTE + Pf.kr - .05
        stand = [W(c - Pf.flucht, sg * ta, y0)] + [ort(a, Pf.flucht) for a in Pf.konsolen] + [W(c + Pf.flucht, sg * ta, y0)]
        for a in Pf.konsolen:
            w = max(-math.pi / 2, min(math.pi / 2, a))
            r = E(ort(w, 5) - ort(w, 4))
            tiefe = Pf.flucht - (Pf.b - .70) + (0 if abs(a) > 1.5 else .12)
            konsole(k, ort(a, Pf.flucht), r, V(-r[1], r[0], 0), tiefe, kw)
        for i, (p, q) in enumerate(zip(stand[:-1], stand[1:])):
            X = E(q - p)
            L = float(np.linalg.norm(q - p))
            n = V(-X[1], X[0], 0)
            n = n if n @ ((p + q) / 2 - W(c, sg * (Pf.tk - 2.0), y0)) > 0 else -n
            x0, x1 = (.0 if i == 0 else .27), L - (.0 if i == len(stand) - 2 else .27)
            mx, ha, ys, ri = (x0 + x1) / 2, (x1 - x0) / 2, -1.60, .56
            if i == 0:                                        # Anschluss an die Fahrbahnkante: halber Bogen
                mx, ha = x0, x1 - x0
            if i == len(stand) - 2:
                mx, ha = x1, x1 - x0
            f = np.linspace(-math.pi / 2 if i else 0, math.pi / 2 if i < len(stand) - 2 else 0, 17)
            K = lambda w, d=0.0, o=0.0: p + X * (mx + (ha + d) * math.sin(w)) + UP * (ys + (ri + d) * math.cos(w)) + n * o
            unten = np.array([K(w) for w in f])
            oben = unten.copy()
            oben[:, 2] = y0 - .43
            hinten = unten - n * .95
            gitter(k, STEIN, np.stack([unten, oben]), aussen=(p + q) / 2 - n * 9 - UP, uv=[[(1.35 * i + (v - p) @ X, 0) for v in unten], [(1.35 * i + (v - p) @ X, 1) for v in oben]], kind=WERK, breite=0.0, **kw)
            gitter(k, STEIN, np.stack([unten, hinten]), aussen=2 * ((unten[:-1] + unten[1:]) / 2 - n * .47)[None] - (p + X * mx + UP * (ys - .3) - n * .47), kind=WERK, breite=0.0, **kw)
            z = max(3, int(round((f[-1] - f[0]) * 7 / math.pi)))
            z += (z + 1) % 2 if 0 < i < len(stand) - 2 else 0
            A_ = np.linspace(f[0], f[-1], z + 1)
            for j in range(z):
                keilstein(k, K, A_[j] + .01, A_[j + 1] - .01, .0, .40 if j % 2 == z // 2 % 2 else .33, .075, (p + q) / 2 - n * .4 + UP * (ys + .3), 7 * i + j, kw, .028)


def konsole(k, O, r, t, tiefe, kw):
    """Kragstein: Kämpferblock, Deckplatte mit Leiste, eingezogener Schaft, Tropfen. O: Punkt in der Flucht der Zwischenbögen auf Gehweghöhe,
    r nach außen, t quer, tiefe: Abstand der Bogenflucht vor dem Hals"""
    if einzeln("K%02d" % round(tiefe * 10), O, r):
        return
    b = lambda y0_, y1_, br, v, f, n, **m: werkstein(k, STEIN, O + r * ((v - 1.1) / 2) + UP * (y0_ + y1_) / 2, t * br, r * (v + 1.1) / 2, UP * (y1_ - y0_) / 2, f, n, sicht="+x-x+y+z-z", **m, **kw)
    b(-1.60, -.44, .285, .10, .02, 40)
    b(-1.74, -1.60, .425, .30, .022, 41)
    b(-1.81, -1.74, .37, .25, .015, 42)
    b(-1.90, -1.81, .31, .20, .02, 43)
    b(-2.02, -1.94, .295, .185, .02, 44)
    # Schaft: Ansicht schwingt zum Hals zurück, Seiten leicht verjüngt, Rand als Rahmen
    u = -tiefe
    S = kurve([(.15, -1.90), (.155, -2.05), (.13, -2.25), (.02, -2.48), (-.14 + .3 * (u + .40), -2.68), (u + .22, -2.84), (u + .19, -2.94), (u + .235, -3.02), (u + .21, -3.10), (u + .06, -3.14)], 3)
    B = np.interp([-y for _, y in S], [1.9, 2.4, 3.2], [.255, .235, .20])
    X = [(-1, 0), (-1, 1), (-.72, 1), (-.62, .8), (.62, .8), (.72, 1), (1, 1), (1, 0)]
    G = np.array([[O + t * x * w + r * ((-1.1) if v == 0 else a - (.028 if v == .8 else 0)) + UP * y for x, v in X] for (a, y), w in zip(S, B)])
    M = np.array([[O + r * (a - .35) + UP * (y + .05)] for a, y in S[:-1]])
    gitter(k, STEIN, G, aussen=M, kind=WERK, breite=0.0, knick=40, **kw)
    g = dict(kind=WERK, breite=0.0, **kw)
    for s in (-1, 1):                                        # Kämpferblock mit Akanthus, am Schaft ein hängendes Blatt
        blatt(k, STEIN, O + r * .09 + t * s * .10 + UP * -1.42, E(t + r * .1 * s), E(UP + t * s * .45), r, .52, .30, .42, 3, .03, 9, **g)
        rohr(k, STEIN, eben(O + r * .12, t * s, UP, spirale((.19, -.70), .10, math.pi, -1.1, .25, 14)), .030, 6, **g)
    blatt(k, STEIN, O + r * .10 + UP * -1.45, t, UP, r, .74, .30, .42, 4, .034, 11, **g)
    blatt(k, STEIN, O + r * .13 + UP * -2.02, t, E(-UP - r * .12), r, .62, .30, .22, 3, .026, 9, **g)


def gesims(k, pts, balu, haupt, **kw):
    """Kragplatte und Balustrade am Deckrand; pts und haupt in (s, t)"""
    P, N = pfad(pts)
    U = [int(np.argmin(np.linalg.norm(P - W(s, t, P[0, 2]), axis=1))) for s, t in haupt]
    return bruestung(k, P, N, balu, U, **kw)


def bruestungspfosten(k, p, r, b, nr, gross, haengt, kw):
    """Pfosten der Steinbalustrade; p auf der Plattenkante, r nach außen, b halbe Breite"""
    mb = .10
    t = np.cross(UP, r)
    p = p + r * mb
    werkstein(k, STEIN, p + UP * .51, t * b, r * (.195 if gross else .165), UP * .33, .014, 50 + nr, sicht="+x-x+y-y", **kw)
    for s in (-1, 1):                                    # vertiefter Spiegel: Rahmen aus vier Leisten
        for dx, dy, hx, hy in ((0, .235, b, .035), (0, -.235, b, .035), (b - .03, 0, .03, .20), (.03 - b, 0, .03, .20)):
            werkstein(k, STEIN, p + UP * (.51 + dy) + r * s * (.195 if gross else .165) + t * dx, t * hx, r * .016, UP * hy, .006, 70 + nr, sicht="+x-x+y-y+z-z", **kw)
    if not gross:
        return
    werkstein(k, STEIN, p + UP * .10, t * (b + .035), r * .245, UP * .10, .018, 60 + nr, sicht="+x-x+y-y+z", **kw)
    werkstein(k, GESIMS, p + UP * .925, t * (b + .045), r * .25, UP * .085, .02, 90 + nr, **kw)
    q = p + UP * 1.01
    x, y = b + .025, .23
    G = np.array([[q + t * sx * x * f + r * sy * y * f + UP * h for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for f, h in ((1, 0), (1, .02), (.62, .05), (.55, .052), (.001, .055))])
    gitter(k, GESIMS, G, zu=True, aussen=q - UP, knick=15, kind=WERK, breite=0.0, **kw)
    if haengt:
        for s in (-1, 1):
            X = np.linspace(-1, 1, 11)
            rohr(k, STEIN, [p + r * s * .21 + t * x * (b - .08) + UP * (.60 + .13 * x * x) for x in X], .018 + .018 * (1 - X ** 2), 6, kind=WERK, breite=0.0, **kw)
            for x in (-1, 1):
                ellipsoid(k, STEIN, p + r * s * .205 + t * x * (b - .07) + UP * .735, t * .032, UP * .032, r * s * .028, 8, 4, halb=True, kind=WERK, breite=0.0, **kw)


SOCKELPROFIL = [(-.20, .0), (-.20, .17), (-.165, .20), (.165, .20), (.195, .17), (.195, .095)]
LAUFPROFIL = [(-.13, .82), (-.165, .83), (-.165, .855), (-.205, .88), (-.215, .905), (-.215, .945), (-.19, .965), (-.10, .985), (.10, .985), (.19, .965), (.215, .945), (.215, .905), (.205, .88), (.165, .855), (.165, .83), (.13, .82), (-.13, .82)]


def bruestung(k, P, N, balu, haupt, laternen=(), gehaenge=(), platte=True, zwei=True, docke=.385, **kw):
    """Kragplatte und Balustrade entlang des Randes P mit den Außenrichtungen N; balu(p, winkel): Platz einer Docke. haupt: Punktnummern der Hauptpfosten,
    laternen und gehaenge: Nummern der Hauptpfosten mit Laterne bzw. mit Tuchgehänge. Teilung nach der Aufnahme von 1895: zwischen zwei
    Hauptpfosten 2, 3 und 2 Docken mit schmalen Zwischenpfosten, an der Kanzel 3 und 3"""
    kw = dict(top=float(P[:, 2].max()) + 1.0, base=-4.8, **kw)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    T = P[1] - P[0]
    fl = 1 if T[0] * N[0][1] - T[1] * N[0][0] > 0 else -1
    uv = lambda n: np.array([[(u, .1 * j) for u in L] for j in range(n)])
    z_ = kit._duenn(np.stack([P + N * .4, P - N * .4], 1), .004)    # gerade Strecken kommen mit wenigen Punkten aus
    z_ = sorted(set(z_) | {i for a, b in zip(z_[:-1], z_[1:]) for i in range(a, b, max(1, int(math.ceil((b - a) / max(1, round((L[b] - L[a]) / 3.0))))))})
    P0, N0, L0 = P, N, L
    P, N, L = P[z_], N[z_], L[z_]
    if platte:
        prof = GESIMSPROFIL if platte is True else platte
        zug(k, GESIMS, P, N, prof, kind=WERK, flip=fl, uv=uv(len(prof)), knick=30, **kw)
    sockel, lauf = SOCKELPROFIL, LAUFPROFIL
    mb = .10
    for prof in (sockel, lauf):
        zug(k, STEIN if prof is sockel else GESIMS, P + N * mb, N, prof, kind=WERK, flip=fl, uv=uv(len(prof)) + (.5, 0), knick=30, **kw)
    P, N, L = P0, N0, L0
    ort = lambda u: (np.array([np.interp(u, L, P[:, j]) for j in range(3)]), E(np.array([np.interp(u, L, N[:, j]) for j in range(3)])))
    U = [float(L[j]) for j in haupt]
    platz = []

    def pfosten(u, b, nr, gross):
        p, r = ort(u)
        if not einzeln(("PFOG" if nr in gehaenge else "PFO") if gross else "ZPFO", p, r):
            bruestungspfosten(k, p, r, b, nr, gross, nr in gehaenge, kw)

    def docken(a, b):
        m = max(1, int(round((b - a) / docke)))
        for j in range(m):
            q, r2 = ort(a + (b - a) * (j + .5) / m)
            balu(q + r2 * mb + UP * .17, math.degrees(math.atan2(r2[1], r2[0])))

    B, Z = .285, .14
    for i, u in enumerate(U):
        pfosten(u, B, i, True)
        if i in laternen:
            p, r = ort(u)
            platz.append((p + r * mb + UP * 1.062, math.degrees(math.atan2(r[1], r[0]))))
    grenzen = ([(0.0, U[0], 1)] if U[0] > .5 else []) + [(a, b, 0) for a, b in zip(U[:-1], U[1:])] + ([(U[-1], L[-1], 2)] if L[-1] - U[-1] > .5 else [])
    for i, (a, b, art) in enumerate(grenzen):
        a, b = a + (0 if art == 1 else B), b - (0 if art == 2 else B)
        g = b - a
        if g > 2.9:
            z = [(a + g * 2 / 7 - Z / 3), (a + g * 5 / 7 + Z / 3)]
        elif g > 1.75 and zwei:
            z = [(a + b) / 2]
        else:
            z = []
        for j, u in enumerate(z):
            pfosten(u, Z, 7 * i + j, False)
        kanten = [a] + [v for u in z for v in (u - Z, u + Z)] + [b]
        for q0, q1 in zip(kanten[::2], kanten[1::2]):
            docken(q0, q1)
    return platz


def endpfosten(k, s, sg):
    """Abschluss der Steinbalustrade am Eisengeländer: Halbkugel mit eiserner Agave"""
    q = W(s, sg * (KANTE + .10), F(s) + GEH)
    ex, et = achsen(s)
    if not einzeln("ENDP", q, et * sg):
        endpfosten_bau(k, q, et * sg, ex, dict(top=q[2] + 1.6, base=-5))


def endpfosten_bau(k, q, r, ex, kw):
    for y, h, b, f in ((.10, .10, .40, .02), (.52, .33, .35, .016), (.90, .05, .39, .018), (.97, .035, .44, .02)):
        werkstein(k, STEIN if y < .9 else GESIMS, q + UP * y, ex * b, r * b, UP * h, f, 5, **kw)
    dreh(k, STEIN, q + UP * 1.0, [(.39, .0), (.39, .03), (.37, .05)] + [(.36 * math.cos(w), .05 + .34 * math.sin(w)) for w in np.linspace(.05, 1.35, 9)], 20, kind=WERK, breite=0.0, **kw)
    dreh(k, "guss", q + UP * 1.37, [(.10, .0), (.10, .03), (.06, .05), (.05, .09), (.0, .10)], 12, kind=S_CAST)
    for i in range(9):
        w = TAU * i / 9 + .2
        d = V(math.cos(w), math.sin(w), 0)
        b = .35 if i % 3 else .1
        ey = E(UP * (1 - b * .4) + d * b * .8)
        schmuck.blatt(k, "guss", q + UP * 1.42 + d * .03, V(-d[1], d[0], 0), ey, E(d - ey * (d @ ey)), .34 if i % 3 else .42, .10, .25, 1, .012, 8, kind=S_CAST)


def niet():
    """Nietkopf, Durchmesser 34 mm, Achse +x"""
    k = Kit(1000.0)
    ellipsoid(k, HELL, V(0, 0, 0), V(0, .017, 0), V(0, 0, .017), V(.013, 0, 0), 7, 3, halb=True, kind=S_CAST)
    return k


# ------------------------------------------------------------------------------------------------------ Flutöffnung
RINGHOCH = .92                             # Stirnring der Flutöffnungen


class Korb:
    """Korbbogen einer Flutöffnung, als halbe Ellipse genähert"""

    def __init__(self, s0, s1, scheitel, kaempfer):
        self.m, self.a = (s0 + s1) / 2, (s1 - s0) / 2
        self.y, self.h = kaempfer, scheitel - kaempfer

    def ort(self, f, d=0.0):
        """Winkel f vom Scheitel (0) zum Kämpfer (pi/2, Vorzeichen = Seite), d Meter radial nach außen: (s, y)"""
        nx, ny = math.sin(f) / self.a, math.cos(f) / self.h
        n = math.hypot(nx, ny)
        return self.m + self.a * math.sin(f) + d * nx / n, self.y + self.h * math.cos(f) + d * ny / n

    def teile(self, n, f0, f1):
        """n gleich lange Stücke der Laibung"""
        w = np.linspace(f0, f1, 400)
        p = np.array([self.ort(f) for f in w])
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        return np.interp(np.linspace(0, l[-1], n + 1), l, w), l[-1]

    def ruecken(self, s, d):
        w = np.linspace(-math.pi / 2, math.pi / 2, 721)
        p = np.array([self.ort(f, d) for f in w])
        return float(np.interp(s, p[:, 0], p[:, 1]))


def flut(k, B, f0, f1, wand, boden):
    """Gewölbe zwischen den Winkeln f0 und f1, Stirnringe, Zwickelwände bis zu den Stationen wand = (von, bis)"""
    kw = dict(top=F(B.m) + GEH, base=boden)
    n = max(4, int(round((f1 - f0) * 21 / (math.pi / 2))))
    A_, L = B.teile(n * 2, f0, f1)
    T = np.linspace(-KANTE, KANTE, 6)
    G = np.array([[W(B.ort(f)[0], t, B.ort(f)[1]) for t in T] for f in A_])
    ref = W(B.m, 0, B.y - 1)
    gitter(k, STEIN, G, aussen=2 * G[:-1, :-1] - ref, uv=np.array([[(t, L * i / (len(A_) - 1)) for t in T] for i in range(len(A_))]), kind=LEIBUNG, breite=0.0, knick=50, **kw)
    A_, L = B.teile(n, f0, f1)
    for sg in (-1, 1):
        t0 = sg * KANTE
        Q = lambda f, dd, o: W(B.ort(f, dd)[0], t0 + sg * o, B.ort(f, dd)[1])
        for i, (a, b) in enumerate(zip(A_[:-1], A_[1:])):     # Keilsteine mit gefasten Kanten
            fug = .012 / (L / n) * (b - a)
            m = Q((a + b) / 2, RINGHOCH / 2, -.4)
            diamant(k, Q, a + fug / 2, b - fug / 2, .0, RINGHOCH, .07, .13, m, i, kw)
        A2, _ = B.teile(n * 2, f0, f1)                         # Leiste am Bogenrücken
        prof = [(RINGHOCH, .0), (RINGHOCH, .17), (RINGHOCH + .03, .20), (RINGHOCH + .09, .20), (RINGHOCH + .11, .16), (RINGHOCH + .11, .0)]
        G = np.array([[Q(f, d, o) for f in A2] for d, o in prof])
        gitter(k, STEIN, G, aussen=np.array([Q((f + g) / 2, RINGHOCH + .05, .05) for f, g in zip(A2[:-1], A2[1:])])[None], kind=WERK, breite=0.0, knick=30, **kw)
        A2, _ = B.teile(n * 3, f0, f1)                         # Rundstab an der Laibungskante mit Zähnchen
        rohr(k, STEIN, [W(B.ort(f, .055)[0], t0 + sg * .145, B.ort(f, .055)[1]) for f in A2], .058, 8, kind=WERK, breite=0.0, **kw)
        # Zwickelwand mit vortretenden Bossen in jeder zweiten Schicht
        S = np.linspace(wand[0], wand[1], 30)
        o = lambda s: F(s) + GEH - .43
        u = lambda s: B.ruecken(min(max(s, B.m - B.a - RINGHOCH), B.m + B.a + RINGHOCH), RINGHOCH) if abs(s - B.m) < B.a + RINGHOCH else B.y
        G = np.array([[W(s, t0, u(s) + (o(s) - u(s)) * f) for s in S] for f in np.linspace(0, 1, 5)])
        gitter(k, STEIN, G, aussen=W(np.mean(S), 0, 1), uv=np.array([[(s, u(s) + (o(s) - u(s)) * f) for s in S] for f in np.linspace(0, 1, 5)]), kind=QUADER, breite=0.0, **kw)
        for r_ in range(9):
            y = o(B.m) - .30 - .44 * (r_ + .5)
            q = wand[0] + .1
            i = 0
            while q < wand[1] - 1.0:
                z_ = abs(math.sin(r_ * 12.99 + i * 78.23) * 43758.5) % 1
                l_, i = .55 + .75 * z_, i + 1
                m_ = q + l_ / 2
                if (i + r_) % 2 and y - .22 > B.ruecken(m_ - l_ / 2 if m_ < B.m else m_ + l_ / 2, RINGHOCH + .12) and y + .2 < o(m_) and abs(m_ - B.m) > l_ / 2 + .4:
                    ex, et = achsen(m_)
                    werkstein(k, STEIN, W(m_, t0, y), ex * (l_ / 2 - .008), et * sg * (.045 + .05 * (z_ > .5)), UP * .212, .02, int(m_ * 7) + r_, sicht="+x-x+y+z-z", rauh=.03, **kw)
                q += l_
            for q, e in ((wand[1] - .75, 1), (wand[0] + .75, -1)):  # Eckquader, abwechselnd lang und kurz
                b_ = .42 if r_ % 2 else .30
                q = q + e * (.42 - b_)
                if abs(q - B.m) > B.a - 1 and y - .22 > B.ruecken(q, RINGHOCH + .05):
                    ex, et = achsen(q)
                    werkstein(k, STEIN, W(q, t0, y), ex * b_, et * sg * .19, UP * .205, .035, 7 * r_, sicht="+x-x+y+z-z", rauh=.05, **kw)
        for j in range(-6, 7):                                  # Volutenkonsolen unter der Kragplatte, vom Schlussstein aus geteilt
            q = B.m + j * 2.2
            if j and wand[0] + .5 < q < wand[1] - .6 and B.ruecken(q, RINGHOCH + .11) < F(q) + GEH - 1.12:
                ex, et = achsen(q)
                modillon(k, W(q, t0, F(q) + GEH), et * sg, ex, kw)
        if wand[0] <= B.m <= wand[1]:
            ex, et = achsen(B.m)
            y = F(B.m) + GEH
            if not einzeln("SCHL", W(B.m, t0, y), et * sg):
                schlussstein(k, W(B.m, t0, y), ex, et * sg, B.ort(0)[1] - y - .04, kw)
