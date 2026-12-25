"""Schwimmsportkomplex Freiberger Platz (Halle von 1969 mit Hängedach, Neubau und Sprunghalle): Lage, Maße, Bauglieder.

Hausachsen: x = s nach Osten entlang der Freiberger Straße, z = v nach Süden zum Hof; Ursprung an der Nordwestecke der alten Halle.
Höhen sind Spielhöhen. Grundriss aus dem Kataster, Dachhöhen und Durchhang aus dem amtlichen Oberflächenmodell. Fassadenteilung,
Fensterhöhen, Konsolen und Streben sind aus sechs Fotos gemessen, deren Kameras gemeinsam an Grundriss und Höhen angepasst sind
(Restfehler meist unter 6 Bildpunkten).
"""
import math
import random
import numpy as np
import lmlib
import modlib
from modlib import *
from stadtlib import lochwand
from ltlib import deckel, eck, waende_um
from synlib import Lage, leibung
from vwlib import an_ort, lampen_ort, himmel, rasten, balken, stange
from uflib import senkrecht, platte, vieleck
from akademielib import schrift
from oslib import f3, liegend

GRAD = -16.1184
LAGE = Lage(-424.18, 54.95, GRAD)
TIEF = -.6                                                  # so weit reichen Wände in den Boden
PUTZ, ROT, STEIN, WEISS, GOLD, SCHWARZ, KAPPE = 'ShPutz', 'ShRot', 'ShStein', 'ShWeiss', 'ShGold', 'ShRahmen', 'ShKappe'
P = dict(age=.25, ash=0)

# alte Halle
W0, W1, O0, O1 = -.20, .53, 60.73, 61.47                    # Giebelscheiben
ACHSEN = [6.19 + 6.08 * k for k in range(9)]                # Binder
GN, GS = -.34, 39.50                                        # Glasebenen Nord und Süd
REIHEN = [1.74, 2.73, 3.77, 4.80, 5.85, 6.88, 7.91, 8.92, 9.78, 10.64]
# Oberkante des Hängedachs über v
DACH = [(-1.45, 11.40), (-1.0, 11.28), (0, 10.96), (1, 10.62), (2, 10.31), (3, 10.04), (4, 9.77), (5, 9.50), (6, 9.24), (7, 9.00), (8, 8.78), (10, 8.38), (12, 8.07), (14, 7.82), (16, 7.66), (18, 7.59),
        (20, 7.58), (22, 7.63), (24, 7.79), (26, 8.01), (28, 8.31), (30, 8.66), (32, 9.09), (34, 9.62), (36, 10.17), (38, 10.80), (39.5, 11.26), (40.60, 11.42)]
# Neubau
N_W, N_O, V_N, V_S = -58.16, -17.57, 1.73, 63.55
N_H, F_H = 12.0, 7.0                                        # Oberkanten Neubau und Zwischenbau
FU, FO = 1.50, 4.80                                         # Fensterband
BODEN = 1.50

LAMPEN = []


def dach(v):
    return float(np.interp(v, *zip(*DACH)))


def info(datei, mitte, **k):
    x, z = LAGE.welt(*mitte)
    return dict(file=datei, x=round(x, 3), y=0.0, z=round(z, 3), yaw=-GRAD, mitte=mitte, **k)


def lampe(x, y, z, watt):
    LAMPEN.append(((x, y, z), float(watt)))


def kappe(g, P2, y, br=.42, h=.09, mat=KAPPE, zu=True):
    """Attikablech auf einem Umriss (x, z): Aufkantung mit Tropfkante"""
    prof = [(-br, 0), (-br, h * .7), (.045, h), (.045, -.07), (.03, -.07)]
    Q = list(P2)
    fl = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1]))
    if zu and fl > 0:
        Q = Q[::-1]
    g.sweep(mat, Q, prof, plane='h', closed=zu, base=y, smooth=False, age=.2, ash=0)


def band(g, w, teilung, y0, y1, d=-.14, tueren=(), rahmen=SCHWARZ, raum=None, licht='ShGlasF', br=.07, tief=.12, sturz=None):
    """Fensterband in der Wandöffnung: schmale dunkle Pfosten, unten und oben ein Riegel. teilung: Lage der Pfosten,
    tueren: Nummern der Felder mit Flügelrahmen. raum: statt klarem Glas rechnet der Shader ein Zimmer"""
    a, b = teilung[0], teilung[-1]
    ri = himmel(w, (a + b) / 2)
    if lmlib.GROB:
        if raum is not None:
            g.scheibe_raum(w, a, b, y0, y1, .02, raum)
        else:
            g.rect(w, a, b, y0, y1, .02, licht, uvo=(-a, -y0), age=0, ash=ri / 4 + .05)
        return
    for i, (p, q) in enumerate(zip(teilung[:-1], teilung[1:])):
        if raum is not None:
            g.scheibe_raum(w, p + .02, q - .02, y0 + .02, y1 - .02, d, raum)
        else:
            g.scheibe_klar(w, p + .02, q - .02, y0 + .02, y1 - .02, d, ri)
        if i in tueren:                                     # Flügelrahmen, Drücker und beleuchtetes Rettungszeichen
            for u, o in ((p + .035, p + .125), (q - .125, q - .035)):
                g.box(w, u, o, y0 + .02, y1 - .75, d - .03, d + .045, rahmen, faces='flrt', **N0)
            for u, o in ((y0 + .02, y0 + .14), (y1 - .84, y1 - .75)):
                g.box(w, p + .125, q - .125, u, o, d - .03, d + .045, rahmen, faces='ftb', **N0)
            if g.grp != 'fern':
                g.box(w, q - .20, q - .17, y0 + 1.0, y0 + 1.12, d + .045, d + .085, 'ShStahl', **N0)
                g.box(w, (p + q) / 2 - .16, (p + q) / 2 + .16, y1 - .32, y1 - .16, d - .12, d - .06, 'ShRettung', faces='flrtb', **N0)
    for s in teilung:
        g.box(w, max(a, s - br / 2), min(b, s + br / 2), y0, y1, d - tief, d + .035, rahmen, faces='flr', **N0)
    for u, o in ((y0, y0 + .07), (y1 - .08, y1)):
        g.box(w, a, b, u, o, d - tief, d + .035, rahmen, faces='ftb', **N0)


def wand_loch(g, w, y0, y1, loecher, mat=PUTZ, tief=.16, weite=3.0, d=0.0, s0=0.0, s1=None, **k):
    """Putzwand mit rechteckigen Öffnungen (a, b, u, o) samt Laibungen; Eckpunkte alle paar Meter für die gebackene Verdeckung"""
    k = k or P
    s1 = w.L if s1 is None else s1
    S = {s0, s1} | {x for l in loecher for x in l[:2]}
    Y = {y0, y1} | {x for l in loecher for x in l[2:4]}
    if not lmlib.GROB:
        S |= set(np.arange(s0 + weite, s1 - .5, weite).round(3))
        Y |= set(np.arange(y0 + weite, y1 - .5, weite).round(3))
    S, Y = sorted(S), sorted(Y)
    voll = lambda x, y: not any(a < x < b and u < y < o for a, b, u, o in loecher)
    for y, z in zip(Y[:-1], Y[1:]):
        lauf = None
        for p, q in list(zip(S[:-1], S[1:])) + [(None, None)]:
            ok = p is not None and voll((p + q) / 2, (y + z) / 2)
            if ok and lmlib.GROB:
                lauf = (lauf[0], q) if lauf else (p, q)
                continue
            if ok:
                g.rect(w, p, q, y, z, d, mat, **k)
            elif lauf:
                g.rect(w, *lauf, y, z, d, mat, **k)
                lauf = None
        if lauf:
            g.rect(w, *lauf, y, z, d, mat, **k)
    if not lmlib.GROB:
        for a, b, u, o in loecher:
            leibung(g, w, a, b, u, o, d - tief, d, mat, **k)


def lichtleisten(g, x0, x1, z0, z1, y, laengs='x', l=1.5, br=.07, dx=2.2, dz=1.5, mat='ShLicht', versatz=True):
    """schmale Lichtlinien unter der Decke, reihenweise versetzt"""
    if lmlib.GROB:
        return
    a0, a1, b0, b1 = (x0, x1, z0, z1) if laengs == 'x' else (z0, z1, x0, x1)
    j = 0
    b = b0 + dz / 2
    while b < b1:
        a = a0 + .4 + (dx / 2 if versatz and j % 2 else 0)
        while a + l < a1:
            q = (a, a + l, b - br / 2, b + br / 2) if laengs == 'x' else (b - br / 2, b + br / 2, a, a + l)
            flaeche(g, mat, *q, y - .03, False, 9.0)
            a += dx
        b += dz
        j += 1


def decke(g, mat, x0, x1, z0, z1, y, weite=3.0):
    flaeche(g, mat, x0, x1, z0, z1, y, False, weite)


def boden_(g, mat, x0, x1, z0, z1, y, weite=3.0):
    flaeche(g, mat, x0, x1, z0, z1, y, True, weite)


def innenwand(g, x0, x1, z0, z1, y0, y1, mat='ShIWand', seiten_='SWNO', weite=3.0):
    """Wände eines Raums, von innen gesehen"""
    W_ = dict(S=((x1, z1), (x0, z1)), W=((x0, z1), (x0, z0)), N=((x0, z0), (x1, z0)), O=((x1, z0), (x1, z1)))
    for c in seiten_:
        w = Wand(list(W_[c]))
        n, m = (1, 1) if lmlib.GROB else (max(1, round(w.L / weite)), max(1, round((y1 - y0) / weite)))
        for i in range(n):
            for j in range(m):
                g.rect(w, w.L * i / n, w.L * (i + 1) / n, y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m, 0, mat, **N0)


def becken(g, x0, x1, z0, z1, y, bahnen, laengs='x'):
    """Schwimmbecken: gefliester Rand, Wasser knapp unter dem Beckenrand, Leinen zwischen den Bahnen, Startblöcke"""
    r = .55
    for q in ((x0 - r, x1 + r, z0 - r, z0), (x0 - r, x1 + r, z1, z1 + r), (x0 - r, x0, z0, z1), (x1, x1 + r, z0, z1)):
        boden_(g, 'ShIRand', *q, y + .015, 6.0)
    boden_(g, 'ShWasser', x0, x1, z0, z1, y - .03, 5.0)
    if lmlib.GROB:
        return
    a0, a1, b0, b1 = (x0, x1, z0, z1) if laengs == 'x' else (z0, z1, x0, x1)
    br = (b1 - b0) / bahnen
    pt = (lambda a, h, b: (a, h, b)) if laengs == 'x' else (lambda a, h, b: (b, h, a))
    for i in range(1, bahnen):
        b = b0 + br * i
        for u, o, m in ((a0, a0 + 5, 'ShLeineR'), (a0 + 5, a1 - 5, 'ShLeineB' if i % 2 else 'ShLeineW'), (a1 - 5, a1, 'ShLeineR')):
            stange(g, pt(u, y - .005, b), pt(o, y - .005, b), .06, m, 5)
    for i in range(bahnen):
        b = b0 + br * (i + .5)
        for a, ri in ((a0, 1), (a1, -1)):
            q = (a - ri * .75, a - ri * .15)
            q = (min(q), max(q), b - .25, b + .25)
            if laengs != 'x':
                q = (q[2], q[3], q[0], q[1])
            quader(g, 'ShIWand', *q, y, y + .68)


def sitzreihen(g, a, b, v0, y0, n, auf, stufe, mat, laengs='x', ri=1):
    """Tribüne: n Stufen ab v0 in Richtung ri, Schalensitze als durchgehende Reihe aus Einzelsitzen"""
    for i in range(n):
        p, q = sorted((v0 + ri * auf * i, v0 + ri * auf * (i + 1)))
        y = y0 + stufe * (i + 1)
        k = (a, b, p, q) if laengs == 'x' else (p, q, a, b)
        boden_(g, 'ShIBoden', *k, y, 4.0)
        v = v0 + ri * auf * i
        w = (Wand([(b, v), (a, v)]) if ri > 0 else Wand([(a, v), (b, v)])) if laengs == 'x' else (Wand([(v, a), (v, b)]) if ri > 0 else Wand([(v, b), (v, a)]))
        g.rect(w, 0, w.L, y - stufe - .01, y, 0, 'ShIWand', **N0)
        if lmlib.GROB:
            g.box(w, 0, w.L, y + .30, y + .62, -auf * .75, -auf * .45, mat, faces='ft', **N0)
            continue
        s = .25
        while s + .46 < w.L:
            if int(s / 9.5) != int((s + .5) / 9.5):         # Treppenaufgang
                s += 1.2
                continue
            g.box(w, s, s + .44, y + .40, y + .45, -auf * .82, -auf * .32, mat, faces='ftlr', **N0)
            g.box(w, s, s + .44, y + .45, y + .78, -auf * .86, -auf * .82, mat, faces='ft', **N0)
            s += .50


def mast(g, x, z, y0, h, richtung, arme=2, l=1.05):
    """Lichtmast mit zwei flachen Auslegern; richtung = Winkel der Arme gegen die x-Achse"""
    g.lathe('ShMast', (x, z), [(.085, y0 - .3), (.085, y0 + 1.0), (.055, y0 + h)], 10)
    c, s = math.cos(richtung), math.sin(richtung)
    for r in (1, -1)[:arme]:
        a, b = (x, z), (x + r * c * l, z + r * s * l)
        w = Wand([a, b])
        g.box(w, .04, l * .42, y0 + h - .13, y0 + h - .07, -.03, .03, 'ShMast', **N0)
        g.box(w, l * .40, l, y0 + h - .14, y0 + h - .06, -.14, .14, 'ShMast', faces='flrt', **N0)
        g.box(Wand([b, a]), 0, l * .60, y0 + h - .14, y0 + h - .06, -.14, .14, 'ShMast', faces='f', **N0)
        q = [w.xz(u, d) for u, d in ((l * .45, -.11), (l * .97, -.11), (l * .97, .11), (l * .45, .11))]
        n = [(p[0], y0 + h - .142, p[1]) for p in q]
        g.poly('ShMastlicht', n, n=(0, -1, 0), **N0)
