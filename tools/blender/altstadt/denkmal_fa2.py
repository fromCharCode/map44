"""Denkmal für König Friedrich August II. auf dem Neumarkt (Ernst Julius Hähnel, 1867).

Achteckige Sandsteinplatte mit Eisengitter, Unterbau aus rötlichem Granit mit vier vorgezogenen Blöcken für die Tugenden, achtkantiges
Bronzepostament mit geriffelten Eckpilastern, darüber Schriftblock und Standbild. Maße aus Fotos; Maßstab ist das Gitter (1,15 m).
Örtliches Kreuz: -z = Blickrichtung des Königs (zur Frauenkirche), +x = seine rechte Hand.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import schrift, ABC
from denkmal_fag import seiten_

OX, OZ, OY = 760.1, -50.2, 1.28
INFO = {"file": "denkmal_fa2.glb", "x": OX, "z": OZ, "yaw": -27.4, "y": OY, "teilhoehe": 4.0, "zelle": 12.0, "boden": .18,
        "notes": "Denkmal Friedrich Augusts II.: Maße aus Fotos, Standort aus Luftbild und Höhenmodell."}
_an = lambda e, z, f, su: ((e[0] + OX, e[1] + OY, e[2] + OZ), (z[0] + OX, z[1] + OY, z[2] + OZ), f, su)
ANSICHTEN = {
    'front': _an((1.5, 1.7, -13), (0, 3.6, 0), 40, (330, 40)), 'seite': _an((13, 1.7, -3), (0, 3.6, 0), 40, (40, 40)), 'hinten': _an((-3, 1.7, 13), (0, 3.6, 0), 40, (150, 40)),
    'koenig': _an((1.0, 5.2, -5.5), (0, 6.1, 0), 34, (330, 40)), 'koenig_l': _an((-5.4, 5.6, -2.0), (0, 6.1, 0), 34, (300, 40)), 'koenig_h': _an((1.5, 6.0, 5.5), (0, 6.1, 0), 34, (150, 45)),
    'fromm': _an((1.2, 2.4, -5.0), (0, 2.75, -1.0), 32, (330, 40)), 'gerecht': _an((5.0, 2.4, -1.4), (1.0, 2.75, 0), 32, (40, 40)), 'weise': _an((-5.0, 2.4, -1.4), (-1.0, 2.75, 0), 32, (300, 40)),
    'stark': _an((1.2, 2.4, 5.0), (0, 2.75, 1.0), 32, (150, 40)), 'gitter': _an((3.2, 1.5, -6.6), (1.2, .8, -3.4), 50, (330, 40)), 'oben': _an((4, 11, -8), (0, 1.5, 0), 50, (330, 45)),
}
k = lambda a, f=0: dict(age=a, ash=f)
G, B = 'GranitRosa', 'Bronze'
W2 = 2 - math.sqrt(2)
PL, BO, ST, GR, Y1, YS, YA, YG, YK = .18, .30, .62, 2.07, 2.58, 2.74, 3.60, 4.21, 4.73      # Platte, Boden im Gitter, Granitstufe, Granit, Fuß, Schaft, Architrav, Gesims, Standfläche


def okt(a, c=None):
    """Quadrat der halben Breite a mit Fasen c, ohne Angabe regelmäßiges Achteck"""
    c = a * W2 if c is None else c
    P = [(-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c)]
    return P if flaeche2(P) < 0 else P[::-1]


def umlauf_(L):
    """Umriss aus dem Stück einer Seite, viermal um die Achse gedreht"""
    P = [(x * c - z * s, x * s + z * c) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)) for x, z in L]
    return P if flaeche2(P) < 0 else P[::-1]


def boden(g):
    a = 5.0
    P = okt(a)
    # Stufenkante aus einzelnen Blöcken, Belag aus Sandsteinplatten
    for w in seiten_(P):
        n = 3
        for i in range(n):
            g.box(w, w.L * i / n, w.L * (i + 1) / n, -.7, PL, -.42, 0, faces='ft', c=.01, age=.46 + .1 * ((i * 5 + int(w.p[0][0] * 3)) % 3), ash=0)
    deck(g, 'Stone', gehrung(P, -.40), PL - .004, [], age=.42, ash=1.0)
    Q = okt(3.55)
    g.sweep('Stone', Q, [(0, PL - .02), (0, PL + .150), (-.015, PL + .165), (-.28, PL + .165), (-.28, BO - .02)], closed=True, age=.58, ash=0)
    deck(g, 'Stone', gehrung(Q, -.26), BO, [], age=.62, ash=1.0)
    g.kol(P, -.7, PL)
    g.kol(Q, PL, PL + .165)


def gitter(g):
    """Lanzengitter zwischen acht Rundpfosten"""
    y = PL + .165
    for w in seiten_(okt(3.41)):
        x, z = w.xz(0, 0)
        g.lathe('Eisen', (x, z), [(.075, y - .01), (.075, y + .035), (.050, y + .055), (.044, y + .12), (.052, y + .13), (.044, y + .15), (.040, y + .92), (.054, y + .94), (.054, y + .97), (.040, y + .99), (.040, y + 1.06), (.056, y + 1.075), (.050, y + 1.10), (.022, y + 1.13), (.026, y + 1.155), (.012, y + 1.18), (0, y + 1.215)], 10, **k(0))
        for a, h in ((.09, .030), (.86, .030)):
            g.box(w, .03, w.L - .03, y + a, y + a + h, -.012, .012, 'Eisen', **k(0))
        n = 23
        for i in range(n):
            s = w.L * (i + .5) / n
            x, z = w.xz(s, 0)
            if lmlib.FLACH:
                continue
            g.tube('Eisen', [(x, y + .05, z), (x, y + .97, z)], .0085, 4, **k(0))
            g.lathe('Eisen', (x, z), [(.0085, y + .955), (.017, y + .972), (.010, y + .985), (.019, y + 1.02), (0, y + 1.085)], 5, **k(0))
            vor, g.grp = g.grp, 'nah'
            for q in (-1, 1):                          # kleine Voluten an jeder Lanze
                g.tube('Eisen', [_p(w, s, y + .895), _p(w, s + q * .022, y + .925), _p(w, s + q * .040, y + .955), _p(w, s + q * .034, y + .972), _p(w, s + q * .024, y + .960)], .0042, 4, **k(0))
            g.grp = vor
        g.kol([w.xz(0, .04), w.xz(w.L, .04), w.xz(w.L, -.04), w.xz(0, -.04)], y - .1, y + 1.0)


def _p(w, s, y, d=0.0):
    x, z = w.xz(s, d)
    return (x, y, z)


def granit(g):
    # untere Stufe aus vier großen Blöcken je Seite
    P = okt(2.10, .62)
    for w in seiten_(P):
        n = 2 if w.L > 1.5 else 1
        for i in range(n):
            g.box(w, w.L * i / n, w.L * (i + 1) / n, BO - .1, ST, -.9, 0, G, faces='ft', c=.012, **k(.35 + .12 * i))
    deck(g, G, okt(1.9, .55), ST - .003, [], **k(.4))
    e, b, a, c = 1.62, .50, 1.14, .32
    Q = umlauf_([(-a + c, -a), (-b, -a), (-b, -e), (b, -e), (b, -a), (a - c, -a)])
    g.sweep(G, Q, [(.085, ST - .02), (.085, ST + .20), (.070, ST + .235), (.025, ST + .275), (.010, ST + .29), (0, ST + .31), (0, GR - .30), (.012, GR - .285), (.018, GR - .25), (.040, GR - .225), (.090, GR - .180), (.096, GR - .165), (.096, GR - .095), (.080, GR - .080), (.055, GR - .070), (.055, GR - .004), (.050, GR)], closed=True, smooth=False, **k(.42))
    g.poly(G, [(x, GR, z) for x, z in gehrung(Q, .050)], n=(0, 1, 0), **k(.4))
    g.kol(P, PL, ST)
    g.kol(okt(1.62, .75), ST, YK)


def postament(g):
    # Fuß mit den vier Sitzblöcken
    F = okt(.79, .21)
    g.sweep(B, F, [(.045, GR - .004), (.045, GR + .070), (.030, GR + .095), (.006, GR + .110), (0, GR + .13), (0, Y1 - .10), (.010, Y1 - .09), (.030, Y1 - .055), (.030, Y1 - .015), (.015, Y1), (-.06, Y1 + .02), (-.075, Y1 + .06), (-.092, Y1 + .075), (-.092, Y1 + .10), (-.115, Y1 + .12), (-.115, YS)], closed=True, smooth=False, **k(.7))
    for i in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
        R = [(x * c - z * s, x * s + z * c) for x, z in ((-.31, -.70), (.31, -.70), (.31, -1.20), (-.31, -1.20))]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep(B, R, [(.030, GR - .004), (.030, GR + .055), (.012, GR + .075), (0, GR + .085), (0, GR + .425), (.012, GR + .435), (.024, GR + .455), (.024, GR + .495), (.010, GR + .510)], closed=True, smooth=False, **k(.7))
        g.poly(B, [(x, GR + .510, z) for x, z in gehrung(R, .010)], n=(0, 1, 0), **k(.6))
    # Schaft: Pilaster an den Enden der breiten Seiten, Felder dazwischen und auf den Fasen
    a, c, v, bp = .66, .17, .030, .165
    e = a - c
    U = umlauf_([(-e, -a - v), (-e + bp, -a - v), (-e + bp, -a), (e - bp, -a), (e - bp, -a - v), (e, -a - v)])
    g.sweep(B, U, [(.016, YS - .06), (.016, YS - .03), (.006, YS - .015), (0, YS), (0, YA - .115), (.008, YA - .11), (.008, YA - .095), (0, YA - .09), (0, YA - .04), (.012, YA - .034), (.020, YA - .012), (.020, YA), (.004, YA + .004), (.004, YA + .085), (.012, YA + .09), (.012, YA + .155), (.030, YA + .170), (.034, YA + .190), (.0, YA + .20)], closed=True, smooth=False, **k(.72))
    for w in seiten_(okt(a, c)):
        breit = w.L > .5
        s0, s1 = (bp + .045, w.L - bp - .045) if breit else (.055, w.L - .055)
        R = [(s0, YS + .045), (s0, YA - .15), (s1, YA - .15), (s1, YS + .045)]
        g.sweep(B, R, [(0, .001), (0, .014), (.012, .018), (.022, .010), (.030, .010), (.034, .001)], w=w, plane='v', closed=True, **k(.6))
        if breit and not lmlib.FLACH:
            vor, g.grp = g.grp, 'nah'
            for m in (bp / 2, w.L - bp / 2):
                for i in range(7):
                    x = m + (i - 3) * .0205
                    g.box(w, x - .0052, x + .0052, YS + .02, YA - .125, v, v + .009, B, faces='flr', **k(.45))
                for i in range(3):
                    g.scheibe(w, m + (i - 1) * .050, YA - .065, [(.013, v), (.012, v + .006), (0, v + .009)], 8, B, **k(.5))
            g.grp = vor
        # Eierstab am Rahmen als feine Perlreihe
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            for x in (s0 + .017, s1 - .017):
                for y in np.arange(YS + .07, YA - .17, .030):
                    g.scheibe(w, x, y, [(.0085, .014), (0, .024)], 5, B, sq=(.8, 1.2), **k(.5))
            g.grp = vor
    # Fries, Zahnschnitt, ausladendes Kranzgesims
    f = okt(a + .010, c + .005)
    g.sweep(B, f, [(0, YA + .195), (0, YG - .235), (.012, YG - .225), (.022, YG - .205), (.022, YG - .150), (.060, YG - .140), (.066, YG - .120), (.120, YG - .100), (.126, YG - .090), (.126, YG - .040), (.140, YG - .032), (.152, YG - .006), (.152, YG), (-.10, YG + .035)], closed=True, smooth=False, **k(.72))
    vor, g.grp = g.grp, 'nah'
    if not lmlib.GROB:
        for w in seiten_(okt(a + .032, c + .014)):
            n = max(2, round(w.L / .052))
            for i in range(n):
                s = w.L * (i + .5) / n
                g.box(w, s - .015, s + .015, YG - .198, YG - .152, 0, .030, B, faces='flrb', **k(.5))
    g.grp = vor
    # Schriftblock
    t = okt(.505, .145)
    g.sweep(B, t, [(.075, YG + .010), (.075, YG + .050), (.066, YG + .065), (.030, YG + .105), (.012, YG + .120), (0, YG + .135), (0, YK - .125), (.012, YK - .118), (.030, YK - .100), (.036, YK - .080), (.036, YK - .062), (.012, YK - .050), (.012, YK - .004), (.008, YK)], closed=True, smooth=False, **k(.7))
    g.poly(B, [(x, YK, z) for x, z in gehrung(t, .008)], n=(0, 1, 0), **k(.6))
    z = {round(math.atan2(w.n[0][0], -w.n[0][1]) / (math.pi / 4)) % 8: w for w in seiten_(t)}
    if not lmlib.FLACH:
        # Vorderseite und Rückseite, nur mit Buchstaben, die das Alphabet kennt
        for w, L in ((z[0], (('FRIEDRICH AUGUST II', .078, .235), ('KOENIG VON SACHSEN', .078, .145))), (z[4], (('SEINEM ANDENKEN', .060, .270), ('DAS DANKBARE VATERLAND', .060, .200), ('MDCCCLXVI', .050, .140)))):
            for text, h, y in L:
                fehlt = [q for q in text if q not in ABC]
                assert not fehlt, fehlt
                br = sum(ABC[q][0] + .24 for q in text) - .24
                h_ = min(h, (w.L - .03) / br)
                schrift(g, w, w.L / 2, YG + y, h_, text, .004, 'Gold')


def figuren_(g):
    g.fig('fa_koenig', 0, YK - .012, 0, 0, 2.72, B)
    r, m = 1.02, 1.42
    for nm, x, z_ in (('fa_fromm', 0, -1), ('fa_gerecht', 1, 0), ('fa_stark', 0, 1), ('fa_weise', -1, 0)):
        g.fig(nm, x * r, GR - .004, z_ * r, math.atan2(-x, -z_), m, B)


def bau():
    g = Geo()
    boden(g)
    gitter(g)
    granit(g)
    postament(g)
    figuren_(g)
    return g


def strahler():
    return []
