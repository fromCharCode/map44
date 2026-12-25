"""Königin-Carola-Brücke: Zwischenpfeiler der Flutbrücken, Altstädter Kopf (Bastion, Freitreppe, Rampenmauer mit Durchlass) und Neustädter
Kopf (Flügelmauern mit Nische und doppelter Freitreppe).

Vorlagen: Klette 1897, Fig. 2 (Treppenaufgang Altstadt) und Fig. 9 (Türmchen), Postkarte „Blick nach dem Redlichhaus“ (Bastion, Rampe),
Fotothek 0400257 (Neustädter Freitreppe) und 0400258 (Flutbrücke, 1895). Stufenzahl und Höhen folgen dem heutigen Gelände.
"""
import math

import numpy as np

import bau as C
from bau import E, F, GEH, GESIMS, KANTE, LEIBUNG, QUADER, STEIN, TAU, UP, V, W, WERK, achsen, blatt, bruestung, dreh, eben, ellipsoid, gitter, keilstein, kurve, rohr, rundung, spirale, werkstein, zug

SO = "+x-x+y+z-z"


def ring(k, O, prof, seg, w0, w1, r0, r1=None, **kw):
    """Drehfläche um O; Winkel 0 zeigt nach r0, w wächst zu r1 (beide waagerecht)"""
    A = np.linspace(w0, w1, seg + 1)
    r1 = np.cross(UP, r0) if r1 is None else r1
    G = np.array([[O + r0 * (r * math.cos(a)) + r1 * (r * math.sin(a)) + UP * y for a in A] for r, y in prof])
    m = np.array([O + UP * (y0 + y1) / 2 for (_, y0), (_, y1) in zip(prof[:-1], prof[1:])])[:, None]
    kw.setdefault("uv", np.array([[(a * prof[0][0], y) for a in A] for _, y in prof]))
    gitter(k, STEIN if "mat" not in kw else kw.pop("mat"), G, aussen=m, kind=WERK, breite=0.0, **kw)


# ----------------------------------------------------------------------------------------------- Zwischenpfeiler der Flutbrücken
def zwischenpfeiler(k, sc, b, yk, boden):
    """Rundkopf mit Wulst in Kämpferhöhe und Kugelkappe, darüber Lisene mit Muschelnische und Tragkonsole; b: halbe Dicke, yk: Kämpferhöhe"""
    kw = dict(top=F(sc) + GEH, base=boden)
    Pf = C.Pfeiler(sc, b + .12, 8.15, b + .35)
    wu = [(.0, .10)] + [(.30 * math.sin(f), .06 - .30 * (1 - math.cos(f))) for f in np.linspace(.2, math.pi - .35, 9)] + [(.05, -.60), (.0, -.66), (.0, -.75)]
    Pf.mantel(k, STEIN, [(-.40, .12)] + wu, yk, 3, knick=32, **kw)
    y, d, j = -.75, .0, 0
    while yk + y > boden - .1:
        h, d2 = .62, d + .035
        Pf.mantel(k, STEIN, [(d - .045, y), (d - .04, y - .02), (d + .01, y - .045), (d + .03, y - .11), (d2 + .01, y - h + .045), (d2 - .02, y - h + .012), (d2 - .045, y - h)], yk, 5 + j, **kw)
        y, d, j = y - h, d2, j + 1
    ex, et = achsen(sc)
    o = F(sc) + GEH
    for sg in (-1, 1):
        r = et * sg
        O = W(sc, sg * 8.15, yk + .08)
        G = np.array([[O + ex * (b + .12) * math.cos(p) * math.sin(w) + r * (b + .35) * math.cos(p) * math.cos(w) + UP * (1.55 * math.sin(p)) for w in np.linspace(-math.pi / 2, math.pi / 2, 25)] for p in np.linspace(0, math.pi / 2 - .02, 10)])
        gitter(k, STEIN, G, aussen=O - UP, uv=[[(w * b, 1.5 * p) for w in np.linspace(-1.57, 1.57, 25)] for p in np.linspace(0, 1.5, 10)], kind=WERK, breite=0.0, knick=40, **kw)
        A = W(sc, sg * KANTE, o)
        ys, h = yk - o + .9, 0
        # Lisene aus wechselnd breiten Quadern bis unter die Platte
        for i in range(12):
            y0, y1 = -.46 - .44 * i, -.46 - .44 * (i + 1)
            if y1 < ys:
                break
            werkstein(k, STEIN, A + UP * (y0 + y1) / 2, ex * (min(b, 1.55) - (.0 if i % 2 else .10)), r * (.24 if i % 2 else .20), UP * .215, .03, i, sicht=SO, **kw)
        muschel(k, A + r * .22 + UP * -1.55, ex, r, 1.0, kw)
        konsole2(k, A + r * .10, ex, r, .62, .80, 1.05, kw)


def muschel(k, O, ex, r, m, kw):
    """Muschelnische: Fächer aus Rippen im Rundbogen über einem Wulst mit Kartusche"""
    if m == 1.0 and C.einzeln("MUSCH", O, r):
        return
    g = dict(kind=WERK, breite=0.0, **kw)
    for j in range(-4, 5):
        w = j * .36
        d = E(UP * math.cos(w) + ex * math.sin(w))
        blatt(k, STEIN, O + r * .02 + d * .10 * m, E(np.cross(d, r)), d, r, .56 * m, .24 * m, .16, 1, .035, 8, **g)
    rohr(k, STEIN, [O + (ex * math.sin(w) * .70 + UP * math.cos(w) * .70) * m + r * .05 for w in np.linspace(-1.75, 1.75, 21)], .055 * m, 7, **g)
    ellipsoid(k, STEIN, O - UP * .26 * m + r * .05, ex * .24 * m, UP * .28 * m, r * .15, 16, 5, halb=True, **g)
    rohr(k, STEIN, [O - UP * .26 * m + (ex * .30 * math.cos(w) + UP * .34 * math.sin(w)) * m + r * .07 for w in np.linspace(0, TAU, 25)], .04 * m, 6, **g)
    for s in (-1, 1):
        rohr(k, STEIN, eben(O + r * .07, ex * s * m, UP * m, np.concatenate([spirale((.66, -.10), .15, math.pi / 2, 1.1, .22, 14)[::-1], [(.50, .06), (.40, -.10)]])), .042 * m, 6, **g)
        blatt(k, STEIN, O + ex * s * .28 * m - UP * .40 * m + r * .03, E(ex * s * .5 - UP), E(ex * s + UP * .3), r, .44 * m, .24 * m, .35, 3, .025, 8, **g)
    blatt(k, STEIN, O - UP * .52 * m + r * .05, ex, -UP, r, .50 * m, .30 * m, .35, 3, .03, 9, **g)


def konsole2(k, O, ex, r, b, tief, hoch, kw):
    """Tragkonsole mit S-Schwung unter der Kragplatte, vorn ein Akanthusblatt"""
    name = {.62: "KON1", .40: "KON2", .30: "KON3"}[b]
    if C.einzeln(name, O, r):
        return
    S = kurve([(tief, -.46), (tief + .02, -.46 - hoch * .16), (tief * .82, -.46 - hoch * .38), (tief * .45, -.46 - hoch * .62), (tief * .30, -.46 - hoch * .86), (.0, -.46 - hoch)], 4)
    X = [(-1, 0), (-1, 1), (-.74, 1), (-.66, .8), (.66, .8), (.74, 1), (1, 1), (1, 0)]
    G = np.array([[O + ex * x * b * (.80 + .20 * a / tief) + r * (0 if v == 0 else max(a - (.03 if v == .8 else 0), 0)) + UP * y for x, v in X] for a, y in S])
    gitter(k, STEIN, G, aussen=np.array([[O + r * a * .4 + UP * (y + .05)] for a, y in S[:-1]]), kind=WERK, breite=0.0, knick=40, **kw)
    g = dict(kind=WERK, breite=0.0, **kw)
    blatt(k, STEIN, O + r * (tief * .98) + UP * -.56, ex, E(-UP - r * .40), E(r - UP * .4), hoch * .80, b * 1.05, .30, 4, .035, 12, **g)
    for s in (-1, 1):
        rohr(k, STEIN, eben(O + ex * s * b * 1.02, r, UP, spirale((tief * .66, -.46 - hoch * .20), tief * .26, .4, -1.25, .22, 16)), .04, 6, **g)


# ---------------------------------------------------------------------------------------------------------- Mauerwerk mit Bossen
def bossen(k, O, X, Y, L, zeilen, nr, kw, luecke=None, tief=.07):
    """Reihen vortretender Bossenquader auf einer Mauerflucht. O: Fußpunkt, X längs, Y nach außen; zeilen: Höhen der Reihen;
    luecke(x0, x1, y0, y1): kein Quader"""
    for z, y in enumerate(zeilen):
        x, i = -.15 * (z % 2), 0
        while x < L - .05:
            q = abs(math.sin(z * 12.99 + i * 78.23 + nr) * 43758.5) % 1
            l = .62 + .42 * q
            a, b = max(x, 0) + .012, min(x + l, L) - .012
            if b - a > .22 and not (luecke and luecke(a, b, y - .2, y + .2)):
                werkstein(k, STEIN, O + X * (a + b) / 2 + UP * y, X * (b - a) / 2, Y * (tief + .03 * (q > .5)), UP * .195, .035, nr + 9 * z + i, sicht=SO, rauh=.035, **kw)
            x, i = x + l, i + 1


def wand(k, O, X, Y, S, unten, oben, kw, n=6, kind=QUADER):
    """Mauerfläche zwischen den Kurven unten(x) und oben(x)"""
    v = np.linspace(0, 1, n)
    G = np.array([[O + X * x + UP * (unten(x) + (oben(x) - unten(x)) * f) for x in S] for f in v])
    gitter(k, STEIN, G, aussen=O + X * np.mean(S) - Y * 9, uv=np.array([[(x, unten(x) + (oben(x) - unten(x)) * f) for x in S] for f in v]), kind=kind, breite=0.0, **kw)


def lisene(k, O, X, Y, y0, y1, br, nr, kw, tief=.20, fuss=.55):
    """Lisene aus Quadern, jeder zweite bossiert und breiter, unten ein Sockel"""
    if fuss:
        werkstein(k, STEIN, O + UP * (y0 + fuss / 2), X * (br + .10), Y * (tief + .10), UP * fuss / 2, .03, nr, sicht=SO, **kw)
    n = max(1, int(round((y1 - y0 - fuss) / .44)))
    h = (y1 - y0 - fuss) / n
    for i in range(n):
        werkstein(k, STEIN, O + UP * (y0 + fuss + h * (i + .5)), X * (br if i % 2 else br - .09), Y * (tief if i % 2 else tief - .06), UP * (h / 2 - .006), .035, nr + i, sicht=SO, rauh=.045 if i % 2 else 0, **kw)


def rundbogen(k, O, X, Y, w, ys, y0, tief, hoch, nr, kw, tuer=True, keil=9, vor=.10):
    """Rundbogenöffnung mit Keilsteinen: halbe Weite w, Kämpfer ys, Sohle y0; tuer: Holztür mit Oberlicht in der Nische"""
    f = np.linspace(-math.pi / 2, math.pi / 2, 21)
    U = [(-w, y0)] + [(w * math.sin(a), ys + w * math.cos(a)) for a in f] + [(w, y0)]
    G = np.array([[O + X * x + UP * y - Y * d for x, y in U] for d in (0, tief)])
    gitter(k, STEIN, G, aussen=2 * G[:1, :-1] - (O + UP * ys), kind=WERK, breite=0.0, knick=30, **kw)
    Q = lambda a, d, o: O + X * ((w + d) * math.sin(a)) + UP * (ys + (w + d) * math.cos(a)) + Y * o
    A = np.linspace(-math.pi / 2, math.pi / 2, keil + 1)
    for j in range(keil):
        m = j == keil // 2
        keilstein(k, Q, A[j] + .012, A[j + 1] - .012, .0, hoch * (1.35 if m else (1.0 if j % 2 else .86)), vor * (2.0 if m else 1.0), O + UP * ys - Y, nr + j, kw, .03)
    for s in (-1, 1):                                          # Gewände
        n = max(1, int(round((ys - y0) / .42)))
        h = (ys - y0) / n
        for i in range(n):
            b = hoch * (.5 if i % 2 else .42)
            werkstein(k, STEIN, O + X * s * (w + b) + UP * (y0 + h * (i + .5)), X * b, Y * vor * (1.0 if i % 2 else .8), UP * (h / 2 - .006), .03, nr + i, sicht=SO, **kw)
    if tuer:
        B = O - Y * tief
        P = [B + X * x + UP * y for x, y in U]
        k.poly("tuerholz", P, Y, X, UP, kind=0, width=.3, top=ys + 1, base=y0)
        for s in (-1, 1):                                      # zwei Flügel mit Rahmen und schräger Brettung, Kämpfer, Oberlichtstäbe
            for x0, x1, a, b in ((.03, w - .03, y0 + .10, y0 + .75), (.03, w - .03, y0 + .85, ys - .10)):
                for u, v, hu, hv in (((x0 + x1) / 2, a, (x1 - x0) / 2, .05), ((x0 + x1) / 2, b, (x1 - x0) / 2, .05), (x0 + .04, (a + b) / 2, .045, (b - a) / 2), (x1 - .04, (a + b) / 2, .045, (b - a) / 2)):
                    werkstein(k, "tuerholz", B + X * s * u + UP * v, X * hu, Y * .035, UP * hv, .01, kind=0, sicht=SO)
                n = int((b - a) / .11)
                for i in range(n):
                    y = a + (b - a) * (i + .5) / n
                    k.beam("tuerholz", B + X * s * (x0 + .08) + UP * (y - .10) + Y * .012, B + X * s * (x1 - .08) + UP * (y + .10) + Y * .012, .012, .012, kind=0)
            ellipsoid(k, "guss", B + X * s * .10 + UP * (y0 + 1.05) + Y * .06, X * .03, UP * .03, Y * .03, 8, 5, kind=3)
        werkstein(k, "tuerholz", B + UP * (ys - .02), X * w, Y * .06, UP * .05, .01, kind=0, sicht=SO)
        for a in np.linspace(-1.2, 1.2, 5):
            rohr(k, "guss", [B + UP * ys + Y * .03, B + X * w * math.sin(a) + UP * (ys + w * math.cos(a)) + Y * .03], .018, 5, kind=3)
        rohr(k, "guss", [B + X * w * .5 * math.sin(a) + UP * (ys + w * .5 * math.cos(a)) + Y * .035 for a in f[::2]], .016, 5, kind=3)
    werkstein(k, STEIN, O + UP * (y0 + .02) - Y * tief / 2, X * w, Y * (tief / 2 + .12), UP * .08, .02, nr, sicht=SO, **kw)


def stufen(k, O, X, Y, n, tritt, steig, b0, b1, kw):
    """n Stufen aus Sandsteinblöcken; O oben an der Antrittskante der obersten Stufe, X abwärts, Y quer von b0 bis b1"""
    for i in range(n):
        y = -steig * (i + 1)
        c = O + X * (tritt * (i + .5) + .02) + Y * (b0 + b1) / 2 + UP * (y - steig / 2 - .02)
        werkstein(k, "stufen", c, X * (tritt / 2 + .035), Y * (b1 - b0) / 2, UP * (steig / 2 + .02), .018, i, sicht="+x+z", **kw)


WANGE = [(-.30, .0), (-.24, .0), (-.24, .06), (.12, .06), (.16, .03), (.16, -.08), (.12, -.11), (.12, -.20)] + rundung(.12, -.20, .05, -.27, 4, 1)[1:] + [(.0, -.30), (.0, -.34), (-.30, -.34)]


# ------------------------------------------------------------------------------------------------------------- Altstädter Kopf
A_BAST = (161.2, 9.6, 2.15)                    # Bastion: Station, Abstand von der Achse, Halbmesser
A_ANTRITT, A_TRITT, A_N = 155.4, .30, 18       # oberste Stufe, Auftritt, Stufen je Lauf
A_PODEST, A_T = 1.4, (8.0, 11.30)              # Zwischenpodest; Treppe von t bis t
A_BODEN = -2.45                                # Gelände am Treppenfuß
DURCH = (139.0, 2.1, -.85)                     # Durchlass: Station, halbe Weite, Kämpferhöhe
RAMPE = (108.0, 157.0)


def rampenboden(s):
    """Gelände vor der Rampenmauer (heutige Höhen, geglättet)"""
    return float(np.interp(s, [0, 106, 112, 118, 126, 132, 164], [2.2, 2.9, 1.6, -.6, -1.7, -2.4, -2.6]))


def rampe(k, balu, balr, lampe):
    ex, et = achsen(130)
    for sg in C.SEITEN:
        Y = et * sg
        O = W(0, sg * KANTE, 0)
        kw = dict(top=F(135) + GEH, base=-2.6)
        c, w, ys = DURCH
        ob = lambda s: F(s) + GEH - .43
        un = lambda s: -3.6
        bo = lambda s: ys + math.sqrt(max(w * w - (s - c) ** 2, 0))
        wand(k, O, ex, Y, np.linspace(RAMPE[0], c - w, 18), un, ob, kw)
        wand(k, O, ex, Y, c + w * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 25)), bo, ob, kw)
        wand(k, O, ex, Y, np.linspace(c + w, 163.6, 14), un, ob, kw)
        # Sockel folgt dem Gelände
        for a, b in ((RAMPE[0], c - w - .02), (c + w + .02, 145.0)):
            S = np.linspace(a, b, 14)
            prof = [(.0, .62), (.05, .60), (.14, .50), (.14, -2.0)]
            G = np.array([[W(s, sg * (KANTE + d), rampenboden(s) + h) for s in S] for d, h in prof])
            gitter(k, STEIN, G, aussen=W((a + b) / 2, 0, -3), kind=WERK, breite=0.0, uv=[[(s, h) for s in S] for _, h in prof], **kw)
        for i, s in enumerate((110.0, 114.6, 119.2, 123.8, 128.4, 133.0)):
            lisene(k, W(s, sg * KANTE, 0), ex, Y, rampenboden(s) - .3, ob(s) - .02, .52, 20 * i, kw)
            konsole2(k, W(s, sg * (KANTE + .12), F(s) + GEH), ex, Y, .40, .30, .62, kw)
        rundbogen(k, W(c, sg * KANTE, 0), ex, Y, w, ys, -3.3, .8, .62, 90, kw, tuer=False, keil=13, vor=.12)
        # Brüstung der Rampe: flache Stäbe zwischen Hauptpfosten, auf jedem dritten eine Laterne
        S = np.arange(3.0, A_ANTRITT + .01, .4)
        pts = [(s, sg * KANTE) for s in S]
        P, N = C.pfad(pts)
        H = [int(round((s - 3.0) / .4)) for s in np.arange(3.4, 154, 4.4)] + [len(S) - 1]
        for p, g in bruestung(k, P, N, balr, H, laternen=range(2, len(H) - 1, 3), docke=.235):
            lampe(p, g)


def durchlass(k):
    """Gewölbe für den Einbahnweg unter der Rampe"""
    c, w, ys = DURCH
    f = np.linspace(-math.pi / 2, math.pi / 2, 19)
    U = [(-w, -3.6)] + [(w * math.sin(a), ys + w * math.cos(a)) for a in f] + [(w, -3.6)]
    T = np.linspace(-7.3, 7.3, 6)
    G = np.array([[W(c + x, t, y) for t in T] for x, y in U])
    gitter(k, STEIN, G, aussen=2 * G[:-1, :-1] - W(c, 0, ys), uv=[[(t, i * .5) for t in T] for i in range(len(U))], kind=LEIBUNG, breite=0.0, knick=40, top=3.2, base=-2.7)


def bastion(k, balu, turm):
    sc, tc, R = A_BAST
    ex, et = achsen(sc)
    y0 = F(sc) + GEH
    for sg in C.SEITEN:
        r = et * sg
        O = W(sc, sg * tc, 0)
        kw = dict(top=y0 + 1, base=A_BODEN)
        w = math.pi * .62
        # Trommel: glatte, leicht gewölbte Schichten wechseln mit Bossenreihen (Postkarte)
        ring(k, O, [(R + .12, -3.6), (R + .12, A_BODEN + .62), (R + .02, A_BODEN + .72)], 28, -w, w, r, ex, **kw)
        y, i = A_BODEN + .72, 0
        while y < y0 - .60:
            h = min(.46, y0 - .44 - y)
            if i == 6:                                         # Gurt auf halber Höhe, läuft an der Treppenwand weiter
                ring(k, O, [(R, y), (R + .10, y + .03), (R + .20, y + .12), (R + .20, y + .20), (R + .04, y + .27), (R, y + .27)], 28, -w, w, r, ex, **kw)
                y += .27
            elif i % 2 == 0:
                ring(k, O, [(R - .02, y), (R + .01, y + .02)] + [(R + .03 + .06 * math.sin(f), y + h / 2 - (h / 2 - .04) * math.cos(f)) for f in np.linspace(.2, math.pi - .2, 6)] + [(R + .01, y + h - .02), (R - .02, y + h)], 28, -w, w, r, ex, knick=30, **kw)
                y += h
            else:
                ring(k, O, [(R - .02, y), (R - .02, y + h)], 28, -w, w, r, ex, **kw)
                n = 13
                for j in range(n):
                    a = -w + 2 * w * (j + .5) / n
                    q = r * math.cos(a) + ex * math.sin(a)
                    werkstein(k, STEIN, O + q * R + UP * (y + h / 2), np.cross(UP, q) * (w * R / n - .012), q * .075, UP * (h / 2 - .01), .035, 13 * i + j, sicht=SO, rauh=.035, **kw)
                y += h
            i += 1
        # Kragplatte, geschlossene Rundbrüstung mit Lisenen und vertieften Feldern, Deckplatte
        kwp = dict(top=y0 + 1, base=A_BODEN)
        W_ = np.linspace(-math.pi, math.pi, 57)
        P = np.array([O + (r * math.cos(a) + ex * math.sin(a)) * R + UP * y0 for a in W_])
        N = np.array([r * math.cos(a) + ex * math.sin(a) for a in W_])
        fl = 1 if np.cross(P[1] - P[0], N[0])[2] > 0 else -1
        zug(k, GESIMS, P, N, C.GESIMSPROFIL, kind=WERK, flip=fl, knick=30, **kwp)
        ring(k, O + UP * y0, [(R + .16, .0), (R + .16, .16), (R + .10, .20), (R + .02, .22), (R + .02, .80), (R + .06, .82), (R + .16, .87), (R + .18, .95), (R + .10, .99), (1.30, 1.03), (.0, 1.03)], 56, -math.pi, math.pi, r, ex, knick=30, **kwp)
        for j in range(12):
            a = TAU * (j + .5) / 12
            q = r * math.cos(a) + ex * math.sin(a)
            t = np.cross(UP, q)
            werkstein(k, STEIN, O + q * (R + .02) + UP * (y0 + .51), t * .13, q * .085, UP * .30, .02, j, sicht=SO, **kwp)
            a = TAU * j / 12
            q = r * math.cos(a) + ex * math.sin(a)
            t = np.cross(UP, q)
            if q @ r > -.9:
                for dx, dy, hx, hy in ((0, .22, .36, .035), (0, -.22, .36, .035), (.34, 0, .03, .19), (-.34, 0, .03, .19)):
                    werkstein(k, STEIN, O + q * (R - .01) + t * dx + UP * (y0 + .51 + dy), t * hx, q * .06, UP * hy, .012, j, sicht="+x-x+y+z-z", **kwp)
        for i, (d, h) in enumerate(((.82, .15), (.48, .30))):   # zwei Rundstufen zum Gehweg, Bronzetafel darüber
            ring(k, O + UP * y0, [(R + d, .0), (R + d, h - .03), (R + d - .03, h), (R, h)], 24, math.pi - 1.05 + .2 * i, math.pi + 1.05 - .2 * i, r, ex, mat="stufen", knick=30, **kwp)
        werkstein(k, "bronze", O - r * (R + .02) + UP * (y0 + .56), ex * .34, -r * .035, UP * .20, .02, kind=2, breite=.4)
        for x, y in ((-.29, .15), (.29, .15), (-.29, -.15), (.29, -.15)):
            ellipsoid(k, "bronze", O - r * (R + .055) + ex * x + UP * (y0 + .56 + y), ex * .018, UP * .018, -r * .012, 8, 4, halb=True, kind=2)
        turm(O + UP * (y0 + 1.03), math.degrees(math.atan2(-r[1], -r[0])), sg)
        # Anschluss der Balustrade an die Flutbrücke
        a = W(163.35, sg * KANTE, y0)
        werkstein(k, STEIN, a + UP * -1.9, ex * .30, r * .22, UP * 1.45, .03, 3, sicht=SO, **kw)


def treppe_altstadt(k, balu, lampe):
    ex, et = achsen(150)
    X = -ex
    st = (F(157) + GEH - A_BODEN) / (2 * A_N)
    L1 = A_N * A_TRITT
    y0 = F(157) + GEH
    y1 = y0 - A_N * st
    p1 = L1 + A_PODEST
    ende = p1 + L1
    auf = 4.0                                                  # oberes Podest vor dem Antritt bis zur Bastion
    linie = lambda x: y0 if x <= 0 else (y0 - x * st / A_TRITT if x < L1 else (y1 if x < p1 else y1 - (x - p1) * st / A_TRITT))
    for sg in C.SEITEN:
        Y = et * sg
        kw = dict(top=y0, base=A_BODEN)
        O = W(A_ANTRITT, 0, 0)
        t0, t1 = A_T
        i_, a_ = O + Y * t0, O + Y * t1
        stufen(k, O + UP * y0, X, Y, A_N, A_TRITT, st, t0, t1 - .30, kw)
        stufen(k, O + X * p1 + UP * y1, X, Y, A_N, A_TRITT, st, t0, t1 - .30, kw)
        for a, b, y in ((-auf - .4, .02, y0), (L1 + .02, p1 + .02, y1)):       # Podeste
            n = max(2, int((b - a) / .8))
            G = np.array([[O + X * x + Y * t + UP * y for x in np.linspace(a, b, n + 1)] for t in np.linspace(t0 - .02, t1 - .28, 4)])
            gitter(k, "gehwegplatten", G, aussen=O - UP * 50, uv=[[(x, t) for x in np.linspace(a, b, n + 1)] for t in np.linspace(0, 3, 4)])
        # Außenwand mit Bossenreihen, Tür unter jedem Podest, Kartusche unter dem ersten Lauf
        tueren = [(-2.1, .55, -.40), (L1 + .55, .52, -.70)]
        S = np.unique(np.r_[np.linspace(-auf, ende, 40), 0, L1, p1] + [0.0])
        ober = lambda x: linie(x) - .28
        loch = lambda x: next((ys + math.sqrt(max(w * w - (x - c) ** 2, 0)) for c, w, ys in tueren if abs(x - c) < w), None)
        teile = [-auf] + [v for c, w, _ in tueren for v in (c - w, c + w)] + [ende]
        for a, b in zip(teile[:-1], teile[1:]):
            m = (a + b) / 2
            q = loch(m)
            Sx = np.unique(np.r_[np.linspace(a, b, 13 if q is not None else max(3, int((b - a) / .6))), [v for v in (0, L1, p1) if a < v < b]])
            if q is not None:
                c, w, ys = next(z for z in tueren if abs(m - z[0]) < z[1])
                wand(k, a_, X, Y, c + w * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 17)), lambda x: ys + math.sqrt(max(w * w - (x - c) ** 2, 0)), ober, kw, 3)
            else:
                wand(k, a_, X, Y, Sx, lambda x: -3.4, ober, kw)
        frei = lambda a, b, u, o: o > min(ober(a), ober(b)) - .12 or any(b > c - w - .50 and a < c + w + .50 and u < ys + w + .50 for c, w, ys in tueren) or (a < L1 / 2 + .62 and b > L1 / 2 - .62 and abs((u + o) / 2 + .75) < .95) or any(abs((a + b) / 2 - z) < .55 + (b - a) / 2 for z in (-auf + .35, L1 - .70))
        bossen(k, a_ - X * auf, X, Y, ende + auf, [A_BODEN + .95 + .84 * j for j in range(6)], 5, kw, luecke=lambda a, b, u, o: frei(a - auf, b - auf, u, o))
        prof = [(.0, .60), (.04, .58), (.11, .50), (.11, -1.2)]                 # Sockel
        G = np.array([[a_ + X * x + Y * d + UP * (A_BODEN + h) for x in (-auf, tueren[0][0] - .55)] for d, h in prof])
        for a, b in zip([-auf, tueren[0][0] + .55, tueren[1][0] + .52], [tueren[0][0] - .55, tueren[1][0] - .52, ende]):
            Sx = np.linspace(a, b, 5)
            G = np.array([[a_ + X * x + Y * d + UP * (A_BODEN + h) for x in Sx] for d, h in prof])
            gitter(k, STEIN, G, aussen=a_ + X * (a + b) / 2 - Y * 9, uv=[[(x, h) for x in Sx] for _, h in prof], kind=WERK, breite=0.0, **kw)
        for z in (-auf + .35, L1 - .70):
            lisene(k, a_ + X * z, X, Y, A_BODEN, ober(z) - .02, .30, 7, kw, tief=.17, fuss=.62)
        yg = A_BODEN + .72 + 6 * .46                             # Gurt in Höhe des Bastionsgurts
        for a, b in ((-auf, 1.6),):
            Sx = np.linspace(a, b, 5)
            prof = [(.0, .0), (.10, .03), (.18, .12), (.18, .20), (.04, .27), (.0, .27)]
            G = np.array([[a_ + X * x + Y * d + UP * (yg + h) for x in Sx] for d, h in prof])
            gitter(k, STEIN, G, aussen=a_ + X * (a + b) / 2 - Y * 9 + UP * (yg + .12), kind=WERK, breite=0.0, **kw)
        for i, (c, w, ys) in enumerate(tueren):
            rundbogen(k, a_ + X * c, X, Y, w, ys, A_BODEN, .55, .34, 40 + 20 * i, kw)
        muschel(k, a_ + X * (L1 / 2) + UP * -.62 + Y * .05, X, Y, 1.0, kw)
        # Brüstung: oben geschlossene Felder, dann Docken entlang der Läufe
        def zugbr(xs, haupt, **m):
            P = np.array([a_ - Y * .10 + X * x + UP * linie(x) for x in xs])
            return bruestung(k, P, np.tile(Y, (len(P), 1)), balu, [int(np.argmin(np.abs(np.array(xs) - h))) for h in haupt], platte=WANGE, **m)
        oben = list(np.linspace(-auf + .1, .0, 11))
        P = np.array([a_ - Y * .10 + X * x + UP * y0 for x in oben])
        bruestung(k, P, np.tile(Y, (len(P), 1)), lambda *a: None, [0, 5, 10], platte=WANGE, zwei=False, gehaenge=(1,))
        for a in (-auf + .1 + .98, -auf + .1 + 2.93):           # geschlossene Felder mit Rahmen
            werkstein(k, STEIN, a_ + X * a + UP * (y0 + .51), X * .70, Y * .10, UP * .32, .01, 5, sicht="+y-y", **kw)
            for d in (-1, 1):
                for dx, dy, hx, hy in ((0, .23, .56, .035), (0, -.23, .56, .035), (.54, 0, .035, .20), (-.54, 0, .035, .20)):
                    werkstein(k, STEIN, a_ + X * (a + dx) + UP * (y0 + .51 + dy) + Y * d * .10, X * hx, Y * d * .035, UP * hy, .01, 6, sicht=SO, **kw)
        lauf1, lauf2 = list(np.linspace(0, L1, 13)), list(np.linspace(p1, ende - .1, 13))
        zugbr(lauf1, (0, L1 / 2, L1))
        zugbr(list(np.linspace(L1, p1, 5)), (L1, p1))
        zugbr(lauf2, (p1, p1 + L1 / 2))
        # Endpfosten mit Baluster-Urne auf bossiertem Sockel (Fig. 2 rechts)
        q = a_ - Y * .14 + X * (ende + .30)
        for y, h, b, bo in ((A_BODEN + .10, .50, .56, 0), (A_BODEN + .84, .24, .47, .05), (A_BODEN + 1.12, .06, .55, 0), (A_BODEN + 1.62, .44, .34, 0), (A_BODEN + 2.10, .05, .46, 0)):
            for a, b2 in ((Y, X), (X, Y), (-Y, X), (-X, Y)):
                werkstein(k, STEIN if h > .07 else GESIMS, q + UP * y, b2 * b, a * b, UP * h, .02, int(y * 9), sicht="+y+z-z" if a is Y else "+y", rauh=bo, **kw)
        for a, b2 in ((Y, X), (X, Y), (-Y, X), (-X, Y)):
            blatt(k, STEIN, q + a * .33 + UP * (A_BODEN + 1.98), b2, -UP, a, .62, .34, .35, 3, .03, 10, kind=WERK, breite=0.0, **kw)
        dreh(k, STEIN, q + UP * (A_BODEN + 2.15), [(.40, .0), (.36, .05), (.26, .10), (.16, .14), (.13, .19), (.20, .24), (.28, .34), (.30, .44), (.24, .52), (.18, .55), (.20, .60), (.13, .70), (.07, .78), (.09, .83), (.0, .92)], 20, kind=WERK, breite=0.0, **kw)
        # Laterne am Austritt
        lampe(a_ - Y * .02 + X * .0 + UP * (y0 + 1.062), math.degrees(math.atan2(Y[1], Y[0])))


# ------------------------------------------------------------------------------------------------------------- Neustädter Kopf
N_WAND, N_ENDE, N_M = 497.0, 30.5, 18.0        # Flucht der Flügelmauer, ihr Ende, Mitte der Nische
N_BODEN = -1.5
N_TIEF = 2.9                                   # Treppentiefe vor der Mauer


def zyklopen(k, O, X, Y, feld, nr, kw, mass=.60):
    """Zyklopenmauerwerk: Vieleckquader mit gefasten Rändern in einem konvexen Feld (Liste von (x, y))"""
    from scipy.spatial import Voronoi
    feld = np.asarray(feld, float)
    lo, hi = feld.min(0) - 1.5, feld.max(0) + 1.5
    rg = np.random.default_rng(nr)
    nx, ny = (int((hi[i] - lo[i]) / mass) + 1 for i in (0, 1))
    pts = np.array([[lo[0] + (i + .5 * (j % 2) + rg.uniform(-.34, .34)) * mass, lo[1] + (j + rg.uniform(-.34, .34)) * mass * .92] for j in range(ny) for i in range(nx)])
    vo = Voronoi(pts)
    cc = feld.mean(0)
    kanten = []
    for a, b in zip(feld, np.roll(feld, -1, 0)):
        n = np.array([b[1] - a[1], a[0] - b[0]])
        n = n / np.linalg.norm(n)
        n = n if n @ (a - cc) > 0 else -n
        kanten.append((n, n @ a))

    def schnitt(P, n, d):
        o = []
        for a, b in zip(P, P[1:] + P[:1]):
            u, v = n @ a - d, n @ b - d
            if u <= 0:
                o.append(a)
            if u * v < 0:
                o.append(a + (b - a) * u / (u - v))
        return o
    for i, reg in enumerate(vo.point_region):
        R = vo.regions[reg]
        if not R or -1 in R:
            continue
        P = [vo.vertices[j] for j in R]
        for n, d in kanten:
            P = schnitt(P, n, d)
            if len(P) < 3:
                break
        if len(P) < 3:
            continue
        P = np.array(P)
        w = np.arctan2(P[:, 1] - P[:, 1].mean(), P[:, 0] - P[:, 0].mean())
        P = P[np.argsort(w)]
        A = .5 * abs(np.dot(P[:, 0], np.roll(P[:, 1], 1)) - np.dot(P[:, 1], np.roll(P[:, 0], 1)))
        if A < .02:
            continue
        c, gr = P.mean(0), math.sqrt(A)
        vor = .045 + .03 * rg.random()
        lage = lambda q, h: [O + X * x + UP * y + Y * h for x, y in c + (P - c) * (1 - q / gr)]
        u0 = 1.35 * i + .67 - c[0]
        uv = [[(x + u0, y) for x, y in np.r_[P, P[:1]]]] * 3
        gitter(k, STEIN, [lage(.012, 0), lage(.022, vor * .7), lage(.07, vor)], zu=True, aussen=O + X * c[0] + UP * c[1] - Y, uv=uv, kind=WERK, breite=0.0, knick=24, **kw)
        Q = lage(.07, vor)
        for a, b in zip(range(1, len(Q) - 1), range(2, len(Q))):
            k.tri(STEIN, (Q[0], Q[a], Q[b]), Y, [(P[z][0] + u0, P[z][1]) for z in (0, a, b)], kind=WERK, width=0.0, **kw)


def neustadt(k, balu, lampe):
    ex, et = achsen(N_WAND)
    y0 = F(N_WAND) + GEH
    h1, n1 = .16, 8                                             # gemeinsamer unterer Lauf
    yp = N_BODEN + h1 * n1
    n2 = int(round((y0 - yp) / .158))
    h2 = (y0 - yp) / n2
    tr, pod = .30, 1.95
    L = n2 * tr
    for sg in C.SEITEN:
        X, Y = et * sg, -ex                                    # X vom Bauwerk weg, Y zum Fluss
        O = W(N_WAND, 0, 0)
        kw = dict(top=y0, base=N_BODEN)
        M = O + X * N_M
        # Seitenwand vom Widerlager bis zur Flügelmauer
        wand(k, W(493.0, sg * KANTE, 0), ex, X, np.linspace(-2.6, N_WAND - 493.0, 6), lambda x: -4.2, lambda x: y0 - .43, kw)
        # Vorplatz: am Gehweg der Brücke fällt er mit der Fahrbahn, ab 4 m daneben liegt er waagerecht
        Tq = np.r_[np.linspace(KANTE - .01, KANTE + 4, 9), np.linspace(KANTE + 5, N_ENDE, 16)]
        platz = lambda t, d: y0 - (F(N_WAND) - F(N_WAND + max(d, 0))) * (1 - np.clip((t - KANTE) / 4, 0, 1) ** 2 * (3 - 2 * np.clip((t - KANTE) / 4, 0, 1)))
        Dq = (-.05, 0, .9, 1.8, 2.4, 3.0, 4.4, 5.2, 6.4, 8.0)     # bis 4,4 m eben über der verdeckten Hangkante (steiles Gelände zeigt Gras), dann Rampe wie C.absenkung
        fall = lambda d: C.ABSENKUNG[1] * max(d - 4.4, 0)
        G = np.array([[O + X * t - Y * d + UP * (platz(t, min(d, 3.0)) - fall(d)) for t in Tq] for d in Dq])
        gitter(k, "gehwegplatten", G, aussen=O - UP * 99, uv=[[(t, d) for t in Tq] for d in Dq])
        G = np.array([[O + X * N_ENDE - Y * d + UP * (y0 - fall(d) - y) for d in Dq] for y in (0, .6)])                       # Stirn am Mauerende
        gitter(k, "bord", G, aussen=O, breite=.17)
        # Rückwand hinter Nische und Läufen, Zyklopenfelder
        un, ob = N_BODEN - 1.0, y0 - .43
        # Nische nach der Aufnahme von 1895: Der Nischenscheitel liegt unter dem Gesims, die Verdachung steigt vom Gesims bis zum Handlauf
        # und lehnt an einer geschlossenen Brüstung, über die der Handlauf glatt durchläuft. Zum Platz ragt nichts darüber hinaus.
        nw = .85                                              # halbe Nischenweite
        yk = y0 - .80 - nw                                     # Kämpfer der Nische
        ra, ri, sp = 1.857, 1.497, 1.65                        # Verdachung: äußerer und innerer Halbmesser, halbe Weite am Gesims
        zv = y0 + .985 - ra                                    # Mittelpunkt der Verdachung
        xp = 2.0                                               # Hauptpfosten beiderseits der Verdachung
        bogenfeld = lambda x: zv + math.sqrt(max(((ra + ri) / 2) ** 2 - (x - N_M) ** 2, 0))
        for a, b in ((KANTE, N_M - nw), (N_M + nw, N_ENDE)):
            wand(k, O, X, Y, np.linspace(a, b, 12), lambda x: un, lambda x: ob, kw)
        S = N_M + nw * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 17))
        wand(k, O, X, Y, S, lambda x: yk + math.sqrt(max(nw * nw - (x - N_M) ** 2, 0)), lambda x: bogenfeld(x), kw, 3)
        for s in (-1, 1):                                      # Bogenfeld neben der Nische
            wand(k, O, X, Y, np.sort(N_M + s * np.linspace(nw, sp - .04, 9)), lambda x: ob, lambda x: max(bogenfeld(x), ob + .01), kw, 2)
        # geschlossene Brüstung zwischen den Hauptpfosten: zum Fluss die Zwickel über der Verdachung, zum Platz drei gerahmte Felder
        wand(k, O + Y * .265, X, Y, N_M + np.linspace(-xp, xp, 41), lambda x: max(bogenfeld(x), y0) if abs(x - N_M) < sp else y0, lambda x: y0 + .84, kw, 3)
        P = np.array([M + X * x + UP * y0 for x in np.linspace(-xp, xp, 5)])
        for prof in (C.SOCKELPROFIL[:4], C.LAUFPROFIL):
            zug(k, STEIN if len(prof) == 4 else GESIMS, P + Y * .10, np.tile(Y, (5, 1)), prof if len(prof) > 4 else [(min(a, -.10), b) for a, b in prof], kind=WERK, flip=1 if X[0] * Y[1] - X[1] * Y[0] > 0 else -1, uv=np.array([[(x, .1 * j) for x in np.linspace(0, 2 * xp, 5)] for j in range(len(prof))]), knick=30, **kw)
        werkstein(k, STEIN, M + Y * .10 + UP * (y0 + .51), X * (xp - .2), Y * .165, UP * .33, .012, 41, sicht="-y", **kw)
        fb = (2 * xp - .57) / 3
        for j in (-1, 0, 1):
            q = M + X * j * fb + Y * (.10 - .165) + UP * (y0 + .51)
            for dx, dy, hx, hy in ((0, .235, fb / 2 - .05, .035), (0, -.235, fb / 2 - .05, .035), (fb / 2 - .085, 0, .035, .20), (.085 - fb / 2, 0, .035, .20)):
                werkstein(k, STEIN, q + X * dx + UP * dy, X * hx, Y * .018, UP * hy, .007, 43 + j, sicht="+x-x-y+z-z", **kw)
        werkstein(k, GESIMS, M + Y * .335 + UP * (y0 + .955), X * .62, Y * .462, UP * .085, .02, 47, **kw)          # Scheitelplatte der Verdachung
        for i, (a, b) in enumerate(((KANTE + .3, N_M - 2.45), (N_M + 2.45, N_ENDE - .5))):
            for q in np.arange(a, b - .1, 3.0):
                e = min(q + 3.0, b)
                zyklopen(k, O, X, Y, [(q + .02, N_BODEN - .2), (e - .02, N_BODEN - .2), (e - .02, ob - .04), (q + .02, ob - .04)], int(q * 10) + (sg > 0), kw)
        # Nische: halbe Trommel mit Viertelkugel und Sitzbank
        W_ = np.linspace(-math.pi / 2, math.pi / 2, 21)
        G = np.array([[M + X * nw * math.sin(w) - Y * nw * .75 * math.cos(w) + UP * y for w in W_] for y in np.linspace(yp - .1, yk, 6)])
        gitter(k, STEIN, G, aussen=2 * G[:-1, :-1] - (M + UP * (yp + yk) / 2), uv=[[(w * nw, y) for w in W_] for y in np.linspace(yp, yk, 6)], kind=QUADER, breite=0.0, **kw)
        G = np.array([[M + X * nw * math.sin(w) * math.cos(p) - Y * nw * .75 * math.cos(w) * math.cos(p) + UP * (yk + nw * math.sin(p)) for w in W_] for p in np.linspace(0, math.pi / 2 - .01, 9)])
        gitter(k, STEIN, G, aussen=2 * G[:-1, :-1] - (M + UP * yk), kind=LEIBUNG, breite=0.0, knick=50, **kw)
        G = np.array([[M + (X * math.sin(w) * nw - Y * math.cos(w) * nw * .75) * f + UP * (yp + .46) for w in W_] for f in (1, .52)])
        gitter(k, "stufen", G, aussen=M - UP * 9, **kw)
        G = np.array([[M + (X * math.sin(w) * nw - Y * math.cos(w) * nw * .75) * .55 + UP * y for w in W_] for y in (yp - .05, yp + .46)])
        gitter(k, STEIN, G, aussen=2 * G[:1, :-1] - M - UP * yp, kind=WERK, breite=0.0, **kw)
        for s in (-1, 1):                                      # Wangen der Sitzbank in der Mauerflucht
            werkstein(k, STEIN, M + X * s * nw * .775 - Y * .05 + UP * (yp + .20), X * nw * .225, Y * .05, UP * .258, .012, 90 + s, sicht="+y", **kw)
        # Strahlenkranz aus Keilsteinen, seitlich Lisenen mit Bossen, darüber die Verdachung auf Konsolen
        Q = lambda a, d, o: M + X * ((nw + d) * math.sin(a)) + UP * (yk + (nw + d) * math.cos(a)) + Y * o
        A = np.linspace(-math.pi / 2, math.pi / 2, 12)
        for j in range(11):
            keilstein(k, Q, A[j] + .012, A[j + 1] - .012, .0, .92 if j % 2 else .74, .24 if j == 5 else (.16 if j % 2 else .09), M + UP * yk - Y, 60 + j, kw, .04)
        for s in (-1, 1):
            B = M + X * s * 1.62
            n = 7
            hq = (y0 - 1.18 - N_BODEN) / n
            for i in range(n):
                werkstein(k, STEIN, B + UP * (N_BODEN + hq * (i + .5)), X * (.50 if i % 2 else .44), Y * (.34 if i % 2 else .24), UP * (hq / 2 - .008), .05, 30 + i, sicht=SO, rauh=.04 if i % 2 == 0 else 0, **kw)
                werkstein(k, STEIN, B + X * s * .74 + UP * (N_BODEN + hq * (i + .5)), X * (.26 if i % 2 else .16), Y * .12, UP * (hq / 2 - .012), .03, 50 + i, sicht=SO, rauh=.06, **kw)
            K = M + X * s * 1.62 + UP * (y0 + .12)            # Kämpferplatte auf Höhe des Gesimses, Oberkante 2 cm unter dem Platz
            konsole2(k, K + Y * .10, X, Y, .30, .50, .86, kw)
            werkstein(k, GESIMS, K + UP * -.36 + Y * .30, X * .46, Y * .52, UP * .10, .03, 3, sicht=SO, **kw)
            werkstein(k, GESIMS, K + UP * -.20 + Y * .32, X * .52, Y * .60, UP * .06, .02, 4, sicht=SO, **kw)
        f = np.linspace(-1.17, 1.17, 33)                      # Verdachung: gebogenes Gesims, die Enden stecken in den Kämpferplatten
        rm = (ra + ri) / 2
        prof = [(ri, -.03), (ri, .56), (ri + .07, .60), (ri + .11, .68), (ri + .24, .72), (ri + .28, .82), (ra - .03, .84), (ra, .78), (ra, -.02), (ri, -.03)]
        G = np.array([[M + X * r_ * math.sin(a) + UP * (zv + r_ * math.cos(a)) + Y * o for a in f] for r_, o in prof])
        gitter(k, GESIMS, G, aussen=np.array([M + X * rm * math.sin(a) + UP * (zv + rm * math.cos(a)) + Y * .3 for a in (f[1:] + f[:-1]) / 2])[None], kind=WERK, breite=0.0, knick=30, **kw)
        for e in (0, -1):
            k.poly(GESIMS, [q for q in G[:, e]], (X if e else -X), Y, UP, kind=WERK, width=0.0, **kw)
        # doppelte Läufe und mittleres Podest
        tb = N_TIEF
        for s in (-1, 1):
            Xs = X * s
            stufen(k, M + Xs * (pod + L) + UP * y0, -Xs, Y, n2, tr, h2, 0, tb - .30, kw)
            la = lambda x: yp if x < pod else min(yp + (x - pod) * h2 / tr, y0)
            aus = pod + L + 1.7
            G = np.array([[M + Xs * x + Y * t + UP * y0 for x in np.linspace(pod + L - .02, aus, 4)] for t in np.linspace(0, tb - .28, 4)])
            gitter(k, "gehwegplatten", G, aussen=M - UP * 50, uv=[[(x, t) for x in np.linspace(0, 1.7, 4)] for t in np.linspace(0, 2.6, 4)])
            # Wange zum Fluss
            a_ = M + Y * tb
            tx, tw, ts = pod + 4.7, .55, N_BODEN + 1.62        # Tür unter dem Lauf
            loch = lambda x: ts + math.sqrt(max(tw * tw - (x - tx) ** 2, 0))
            ober = lambda x: la(x) - .28
            for a, b in ((pod, tx - tw), (tx + tw, aus)):
                wand(k, a_, Xs, Y, np.unique(np.r_[np.linspace(a, b, 9), [v for v in (pod + L,) if a < v < b]]), lambda x: un, ober, kw)
            wand(k, a_, Xs, Y, tx + tw * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 15)), loch, ober, kw, 3)
            rundbogen(k, a_ + Xs * tx, Xs, Y, tw, ts, N_BODEN, .5, .34, 70, kw)
            wand(k, a_ + Xs * aus, -Y, Xs, np.linspace(0, tb, 4), lambda x: un, lambda x: y0 - .28, kw)
            hq = (y0 - .30 - N_BODEN + .35) / 9                    # Eckquader, abwechselnd lang und kurz
            for i in range(9):
                l_ = .46 if i % 2 else .30
                werkstein(k, STEIN, a_ + Xs * (aus + .05 - l_) + Y * (.11 - (.76 - l_)) + UP * (N_BODEN - .35 + hq * (i + .5)), Xs * l_, Y * (.76 - l_), UP * (hq / 2 - .010), .035, 80 + i, sicht="+x+y+z-z", rauh=.03, **kw)
            # Zyklopenfelder unter dem Lauf (konvexe Stücke)
            fuss = N_BODEN - .1
            for a, b in ((pod + .9, tx - tw - .45), (tx + tw + .45, pod + L), (pod + L, aus - .98)):
                if b - a > .3:
                    zyklopen(k, a_, Xs, Y, [(a, fuss), (b, fuss), (b, ober(b) - .08), (a, max(ober(a) - .08, fuss + .05))], int(a * 10) + 3 * s, kw, .56)
            # Brüstung mit Hauptpfosten über der Tür
            xs = list(np.linspace(pod + .25, pod + L, 20))
            P = np.array([a_ - Y * .10 + Xs * x + UP * la(x) for x in xs])
            bruestung(k, P, np.tile(Y, (len(P), 1)), balu, [int(np.argmin(np.abs(np.array(xs) - h))) for h in (tx, pod + L)], platte=WANGE)
            xs = np.linspace(pod + L, aus, 5)
            P = np.concatenate([[a_ - Y * .10 + Xs * x + UP * y0 for x in xs], [a_ - Xs * .10 + Xs * aus - Y * t + UP * y0 for t in np.linspace(.35, tb - .1, 5)]])
            N = np.concatenate([np.tile(Y, (4, 1)), [E(Y + Xs)], np.tile(Xs, (5, 1))])
            bruestung(k, P, N, balu, [0, 4, 9], platte=WANGE)
            q = a_ - Y * .02 + Xs * tx + UP * (la(tx) + 1.06)   # Kugel mit Knauf auf dem Pfosten
            dreh(k, STEIN, q, [(.24, .0), (.22, .05)] + [(.22 * math.cos(w), .05 + .22 * math.sin(w)) for w in np.linspace(.1, 1.2, 6)] + [(.05, .27), (.07, .33), (.05, .38), (.0, .42)], 18, kind=WERK, breite=0.0, **kw)
            # Laternenpostament am Fuß des Laufs, davor die geschwungene Wange des unteren Laufs
            q = a_ - Y * .25 + Xs * (pod + .05)
            dreh(k, STEIN, q + UP * N_BODEN, [(.60, -.4), (.60, 1.18), (.66, 1.22), (.70, 1.32), (.66, 1.42), (.52, 1.50), (.46, 1.60), (.42, 2.05), (.40, 2.20), (.50, 2.28), (.54, 2.36), (.50, 2.42), (.0, 2.44)], 26, kind=WERK, breite=0.0, knick=30, **kw)
            lampe(q + UP * (N_BODEN + 2.44), math.degrees(math.atan2(Y[1], Y[0])))
            K = kurve([(pod + .05, .20), (pod + .25, 1.1), (pod + .62, 1.9), (pod + 1.15, 2.45)], 6)
            P = np.array([a_ + Xs * (x - .15) + Y * y for x, y in K])
            T = E(np.gradient(P, axis=0))
            N = np.stack([-T[:, 1], T[:, 0], T[:, 2] * 0], 1)
            N = N if N[0] @ Xs > 0 else -N
            top = np.linspace(yp + .62, N_BODEN + .78, len(P))
            G = np.array([P + N * d + UP * (np.full(len(P), N_BODEN - .4) if h is None else top + h)[:, None] for d, h in ((-.22, None), (-.22, -.06), (-.17, .0), (.17, .0), (.22, -.06), (.22, None))])
            gitter(k, STEIN, G, aussen=((P[1:] + P[:-1]) / 2 + UP * N_BODEN)[None], kind=WERK, breite=0.0, knick=30, **kw)
            q = P[-1] + E(P[-1] - P[-2]) * .38
            dreh(k, STEIN, q * [1, 1, 0] + UP * N_BODEN, [(.46, -.4), (.46, .66), (.50, .70), (.50, .78), (.44, .80)] + [(.40 * math.cos(w), .80 + .36 * math.sin(w)) for w in np.linspace(.05, 1.5, 8)] + [(.0, 1.17)], 24, kind=WERK, breite=0.0, knick=30, **kw)
        Tp = np.r_[-nw * .45, np.linspace(-.02, tb, 5)]           # bis unter die gerundete Sitzbank
        G = np.array([[M + X * x + Y * t + UP * yp for x in np.linspace(-pod, pod, 6)] for t in Tp])
        gitter(k, "gehwegplatten", G, aussen=M - UP * 50, uv=[[(x, t) for x in np.linspace(-pod, pod, 6)] for t in Tp])
        for i in range(-1, n1):                                # unterer Lauf, nach vorn breiter
            br = pod - .1 + 1.05 * (max(i + .5, 0) / n1) ** 1.6
            c = M + Y * (tb + .32 * (i + .5) + .02) + UP * (yp - h1 * (i + 1.5) - .02)
            werkstein(k, "stufen", c, Y * .195, X * br, UP * (h1 / 2 + .02), .018, i, sicht="+x+z", **kw)
        # Balustrade: an der Brückenseite, um die Ecke auf die Flügelmauer, unterbrochen an Verdachung und Austritten
        ecke = 1.1
        P0 = [(s, KANTE) for s in np.arange(493.75, N_WAND - ecke, .4)] + [(N_WAND - ecke + ecke * math.sin(w), KANTE + ecke - ecke * math.cos(w)) for w in np.linspace(0, math.pi / 2, 9)]
        ao, bo = N_M - pod - L - 1.75, N_M - pod - L - .05
        P0 += [(N_WAND, t) for t in np.linspace(KANTE + ecke + .05, max(ao, KANTE + ecke + .1), 3)]
        punkt = lambda s, t: O + ex * (s - N_WAND) + X * t + UP * y0

        def br(pts, haupt, **m):
            P = np.array([punkt(s, t) for s, t in pts])
            T = np.gradient(P, axis=0)
            T = E(T)
            N = np.stack([-T[:, 1], T[:, 0], T[:, 0] * 0], 1) * sg
            for p, g in bruestung(k, P, N, balu, [int(np.argmin([abs(a - s) + abs(b - t) for a, b in pts])) for s, t in haupt], **m):
                lampe(p, g)
        br(P0, [(493.75, KANTE), P0[-1]])
        br([(N_WAND, t) for t in np.linspace(bo, N_M - xp, 16)], [(N_WAND, bo), (N_WAND, (bo + N_M - xp) / 2), (N_WAND, N_M - xp)], laternen=(1,), gehaenge=(2,))
        br([(N_WAND, t) for t in np.linspace(N_M + xp, 2 * N_M - bo, 16)], [(N_WAND, N_M + xp), (N_WAND, (2 * N_M - bo + N_M + xp) / 2), (N_WAND, 2 * N_M - bo)], laternen=(1,), gehaenge=(0,))
        br([(N_WAND, t) for t in np.linspace(2 * N_M - ao, N_ENDE, 7)], [(N_WAND, 2 * N_M - ao), (N_WAND, N_ENDE)], laternen=(1,))
        # Mauerkopf am Ende, 4,5 m in die Böschung zurückgeführt
        wand(k, O + X * N_ENDE, -Y, X, np.linspace(0, 4.5, 6), lambda x: un, lambda x: y0, kw)
        for i in range(9):
            hq = (y0 - .43 - N_BODEN + .3) / 9
            l_ = .42 if i % 2 else .28
            werkstein(k, STEIN, O + X * (N_ENDE + .04 - l_) + Y * (.10 - .70 + l_) + UP * (N_BODEN - .3 + hq * (i + .5)), X * l_, Y * (.70 - l_), UP * (hq / 2 - .010), .035, 90 + i, sicht="+x+y+z-z", rauh=.03, **kw)
        for i in range(9):                                      # Endpfeiler unter der Volute
            hq = (y0 - .02 - N_BODEN + .5) / 9
            werkstein(k, STEIN, O + X * (N_ENDE + .56) - Y * .30 + UP * (N_BODEN - .5 + hq * (i + .5)), X * (.60 - .02 * (i % 2)), Y * (.42 - .02 * (i % 2)), UP * (hq / 2 - .008), .035, 130 + i, sicht=SO + "-y", rauh=.03 if i % 2 == 0 else 0, **kw)
        # Volute am Ende der Mauer
        q = punkt(N_WAND, N_ENDE + .28) + Y * .10
        G = eben(q, X, UP, np.concatenate([[(-.1, .98), (.25, .97)], spirale((.42, .52), .46, math.pi / 2, -1.6, .14, 34)]))
        rohr(k, STEIN, G, np.linspace(.13, .06, len(G)), 8, kind=WERK, breite=0.0, **kw)
        werkstein(k, STEIN, q + X * .35 + UP * .35, X * .55, Y * .14, UP * .36, .03, 8, sicht=SO + "-y", **kw)
