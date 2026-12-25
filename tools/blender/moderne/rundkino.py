"""Rundkino an der Prager Straße (Manfred Fasold und Winfried Sziegoleit, 1972), Gitterschmuck am Obergeschoss nach Gerhard Papstein.

Achsen wie im Spiel, Ursprung in der Mitte des Rundbaus, Höhe 0 ist der Fußboden (Spielhöhe 2,47). Azimut in Grad, 0 = Süden, 90 = Osten.
Gemessen: 72 weiße Streifen zu je 14 Kassetten und 36 Gitterfelder aus vier Fotos mit gemeinsam gelösten Kameras (Restfehler 1 bis 3
Bildpunkte), Teilung und Drehung dazu im Orthofoto, Dachform, Terrasse, Rampe und Glaspavillon im Höhenmodell, Kreis im Kataster.
Die Fotos allein lassen die Drehung um Vielfache von 10 Grad offen; Mauer, Treppe, Pflanzbeet und Kühlgeräte legen sie fest.
Angenommen: Nordostseite des Erdgeschosses zwischen 68 und 165 Grad (kein Foto), Rückwand des Durchgangs, alle Räume, Plakatmotive.
"""
import math
import numpy as np
import lmlib
import pflanzen
import uflib
from uflib import *
from uflib import Geo, N0
from uf_kristall import plakat, tuerfront, bistro

MITTE = (0.0, 0.0)
CX, CZ, SPIEL = 460.42, 617.13, 2.47
INFO = dict(file='rundkino.glb', x=CX, y=SPIEL, z=CZ, yaw=0.0, mitte=MITTE, ao_weite=3.0, teilhoehe=7.75,
            notes='Rundkino Dresden, nach Fotos, Höhenmodell und Kataster eigen modelliert, Plakate erfunden')
R_STREIFEN, R_WAND = 21.34, 20.95                          # weiße Kassetten und dunkle Wand des Saals
R_RING, R_GITTER = 24.90, 25.50                            # Außenwand des Obergeschosses, Vorderkante der Gitterfelder
R_GLAS, R_SAEULE, R_INNEN, R_GANG = 24.18, 24.40, 19.80, 20.60
SOFFITTE, ATTIKA, DACH = 2.53, 7.80, 7.69
KASS_Y, KASS_H, KASS_B, REIHEN = 8.15, .80, 1.267, 14
STREIFEN0, FELD0 = 2.2, 7.2                                # Azimut des ersten Streifens und der ersten Säule
R_TERR = 27.90                                             # Rand der Terrasse
PLAZA = -.53
# Erdgeschoss: Feld n liegt zwischen den Säulen bei 7,2+10n und 17,2+10n Grad
ART = {-9: 'kasten', -8: 'rot', -7: 'rot', -6: 'gast', -5: 'gasttuer', -4: 'gast', -3: 'gast', -2: 'gast', -1: 'tuer', 0: 'schau', 1: 'treppe', 2: 'tuer', 3: 'tuer',
       14: 'milch', 15: 'milch', 16: 'treppe', 17: 'tuer', 18: 'tuer', 19: 'tuer', 20: 'schau', 21: 'schau', 22: 'tuer',
       23: 'gang', 24: 'gang', 25: 'gang', 26: 'gang'}
GANG = (237.2, 277.2)                                      # offener Durchgang, die Säulen stehen frei
PLAKATE = {-9: 6, -8: 11, -7: None, -6: 20, -5: 8, -4: 26, 4: None, 3: 14, 19: 31}       # Gitterfeld k an der Säule 7,2+10k; None: Wegweiser
STRAHLER = (*PLAKATE, 2, 20, 21, 22)                      # Gitterfelder mit Strahler am Ausleger
ROHRE = (-3, -2, -1, 1, 18, 21, 23, 24)                    # leere Plakathalter: zwei waagerechte Rohre quer über die Rahmen
FENSTER = lambda az: -176 <= az <= -37 or 27 <= az <= 68


def P(az, r):
    t = math.radians(az)
    return (r * math.sin(t), r * math.cos(t))


def tang(az, r, br):
    """Wand quer zum Halbmesser, von außen gesehen von links nach rechts"""
    x, z = P(az, r)
    t = math.radians(az)
    return Wand([(x - math.cos(t) * br / 2, z + math.sin(t) * br / 2), (x + math.cos(t) * br / 2, z - math.sin(t) * br / 2)])


def sehne(a, b, r):
    return Wand([P(a, r), P(b, r)])


def dreh(g, mat, prof, a0=0.0, a1=360.0, teil=5.0, uv=None, glatt=False, start=0.0, **k):
    """Drehkörper aus einem Profil (r, y), außen links in Laufrichtung. uv(az, r, y, weg) liefert die Texturachsen"""
    if lmlib.GROB:
        teil = max(teil, 10.0 if lmlib.FLACH else 5.0)
    n = max(1, int(round((a1 - a0) / teil)))
    A = np.linspace(a0, a1, n + 1) + start
    k = {**N0, **k}
    weg = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(prof[:-1], prof[1:])])])
    uv = uv or (lambda az, r, y, s: (math.radians(az) * prof[0][0], s))
    nn = []
    for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
        q = np.array([y1 - y0, r0 - r1])
        nn.append(q / (np.linalg.norm(q) + 1e-9))
    for j in range(len(prof) - 1):
        ecken = []
        for i, m in ((j, j - 1), (j + 1, j + 1)):
            q = nn[j] + (nn[m] if glatt and 0 <= m < len(nn) and nn[m] @ nn[j] > .6 else 0)
            ecken.append((prof[i], q / np.linalg.norm(q), weg[i]))
        V = np.zeros((n + 1, 2, 3))
        N, U = np.zeros((n + 1, 2, 3)), np.zeros((n + 1, 2, 2))
        for i, az in enumerate(A):
            s, c = math.sin(math.radians(az)), math.cos(math.radians(az))
            for e, ((r, y), (nr, ny), w) in enumerate(ecken):
                V[i, e], N[i, e], U[i, e] = (r * s, y, r * c), (nr * s, ny, nr * c), uv(az, r, y, w)
        g.grid(mat, V, N, U, **k)


def ringfl(g, mat, r0, r1, a0, a1, y, oben=True, weite=1.3, teil=5.0, y1=None):
    """ebene Ringfläche; y1: Höhe am Ende (Rampe längs des Rings)"""
    m = 1 if lmlib.GROB else max(1, int(math.ceil((r1 - r0) / weite)))
    n = max(1, int(round((a1 - a0) / (teil if not lmlib.GROB else max(teil, 5.0)))))
    rm = (r0 + r1) / 2
    A, R = np.meshgrid(np.linspace(a0, a1, n + 1), np.linspace(r0, r1, m + 1), indexing='ij')
    T = np.radians(A)
    Y = np.full(A.shape, float(y)) if y1 is None else y + (y1 - y) * (A - a0) / (a1 - a0)
    N = np.zeros(A.shape + (3,))
    N[..., 1] = 1 if oben else -1
    g.grid(mat, np.stack([R * np.sin(T), Y, R * np.cos(T)], -1), N, np.stack([T * rm, R], -1), **N0)


def radial(g, mat, az, r0, r1, y0, y1, links=True, dy=1.3):
    """Wand entlang des Halbmessers, sichtbar aus Richtung kleinerer (links) oder größerer Azimute"""
    a, b = P(az, r0), P(az, r1)
    w = Wand([b, a]) if links else Wand([a, b])
    g.rect(w, 0, w.L, y0, y1, 0, mat, dy=dy, **N0)
    return w


# ---------------------------------------------------------------- Saalzylinder
def saal(g):
    n = 72
    for i in range(n):
        az = STREIFEN0 + 5 * i
        w = tang(az, R_STREIFEN, KASS_B)
        oben = KASS_Y + KASS_H * REIHEN
        uv = (KASS_B * i, -KASS_Y)
        if lmlib.GROB:
            g.rect(w, 0, w.L, KASS_Y, oben, 0, 'RkStreifenF', dy=99, uvo=uv, **N0)
            if not lmlib.FLACH:
                for a, b in ((w.xz(0, -.30), w.xz(0, 0)), (w.xz(w.L, 0), w.xz(w.L, -.30))):
                    g.rect(Wand([a, b]), 0, .30, KASS_Y, oben, 0, 'RkFlanke', dy=99, **N0)
            continue
        for j in range(REIHEN):
            y = KASS_Y + KASS_H * j
            g.box(w, .004, w.L - .004, y + .010, y + KASS_H - .010, -.12, 0, 'RkStreifenF', faces='flrtb', c=.008, uvo=uv, **N0)
        for s in (.10, w.L - .10):                          # Tragschienen hinter den Kassetten
            g.box(w, s - .03, s + .03, KASS_Y + .05, oben - .05, -.38, -.125, 'RkSchiene', faces='lr', **N0)
    # dunkle Wand, Ecken hinter den Streifen
    for i in range(n):
        az = STREIFEN0 + 5 * i
        w = sehne(az, az + 5, R_WAND)
        g.rect(w, 0, w.L, DACH - .05, 19.42, 0, 'RkSaalwand', dy=2.4, uvo=(w.L * i, 0), **N0)
        if lmlib.GROB:
            continue
        m = w.L / 2
        if i in (40, 41, 42, 58):                               # Lüftungslamellen im Spalt, im Foto von Nordwesten zu sehen
            for y in np.arange(8.3, 14.0, .11):
                g.box(w, m - .28, m + .28, y, y + .055, 0, .05, 'RkSchiene', faces='ftb', **N0)
        for y in {5: (10.6,), 23: (10.6, 14.0), 26: (10.6, 14.0), 47: (12.0,), 58: (10.6,), 64: (14.0,)}.get(i, ()):
            g.box(w, m - .28, m + .28, y, y + 1.35, 0, .05, 'RkSchiene', faces='lrtb', **N0)
            g.rect(w, m - .24, m + .24, y + .05, y + 1.30, .03, 'RkScheibe', **N0)
    # Dachrand aus schmalen Blechtafeln, oben nach innen geneigt; die Streifen stehen ein Stück davor
    tafel = lambda az, r, y, s: (az / 360 * 320 * .42, s)
    dreh(g, 'RkBlende', [(20.96, 19.12), (21.18, 19.12), (21.12, 19.46), (20.98, 19.78), (20.78, 19.96)], teil=2.5, uv=tafel, glatt=False)
    dreh(g, 'RkRand', [(20.78, 19.96), (20.50, 20.02), (19.20, 19.66), (19.12, 19.50)], teil=2.5, uv=lambda az, r, y, s: (az / 360 * 320 * .42, r))
    haut = [(19.12, 19.50), (18.5, 19.17), (17.5, 18.81), (15.5, 18.23), (13.5, 17.79), (11.5, 17.44), (9.5, 17.15), (7.5, 16.95), (5.5, 16.83), (3.5, 16.80), (.55, 16.86)]
    if lmlib.GROB:
        haut = haut[::3] + [haut[-1]]
    dreh(g, 'RkHaut', haut, teil=3.75, uv=lambda az, r, y, s: (az / 360 * 96, r), glatt=True)
    dreh(g, 'RkRand', [(.55, 16.80), (.55, 17.35), (.42, 17.48), (.01, 17.50)], teil=30, uv=lambda az, r, y, s: (az / 360 * 3.4, s))
    if lmlib.GROB:
        return
    rng = np.random.default_rng(96)
    hoch = lambda r: float(np.interp(r, [q[0] for q in haut[::-1]], [q[1] for q in haut[::-1]]))
    for i in range(300):                                     # kurze Flicken über den Seilen der Dachhaut
        az, r = 3.75 * int(rng.integers(96)) + 1.9, rng.uniform(4.0, 18.2)
        l, b = rng.uniform(.18, .42), math.degrees(.045 / r)
        q = [(*P(az + s * b, r + e * l)[:1], hoch(r + e * l) + .012, P(az + s * b, r + e * l)[1]) for s, e in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        g.poly('RkFlicken', q, n=(0, 1, 0), **N0)
    for az in (-18, 72, 162, 252):                           # Fangstangen am Dachrand, oben zur Mitte abgewinkelt
        (x, z), (a, b) = P(az, 20.72), P(az, 19.15)
        g.tube('RkZink', [(x, 19.7, z), (x, 22.35, z)], .022, 5, **N0)
        g.tube('RkZink', [(x, 22.35, z), (a, 22.95, b)], .016, 5, **N0)
        for q in (P(az - 2.6, 21.0), P(az + 2.6, 21.0), P(az, 19.9)):
            g.tube('RkZink', [(x, 20.75, z), (q[0], 19.72, q[1])], .014, 4, **N0)
    x, z = P(-95.7, 20.0)                                    # Gittermast mit Antenne, im Foto von Südwesten links am Rand
    for k in range(3):
        q, r = P(120 * k, .16), P(120 * k + 120, .16)
        g.tube('RkZink', [(x + q[0], 19.8, z + q[1]), (x + q[0], 21.9, z + q[1])], .014, 4, **N0)
        for j in range(5):
            y = 19.9 + .4 * j
            g.tube('RkZink', [(x + q[0], y, z + q[1]), (x + r[0], y + .4, z + r[1])], .008, 3, **N0)
    g.tube('RkZink', [(x, 21.8, z), (x, 24.0, z)], .012, 4, **N0)


# ---------------------------------------------------------------- Ring des Obergeschosses mit den Gitterfeldern
def ring_og(g):
    n = 72
    for i in range(n):
        a0 = FELD0 + 5 * i
        am = (a0 + 2.5 + 180) % 360 - 180
        w = sehne(a0, a0 + 5, R_RING)
        uvo = (w.L * i, 0)
        if not FENSTER(am):
            g.rect(w, 0, w.L, SOFFITTE, ATTIKA, 0, 'RkPutz', dy=1.4, uvo=uvo, **N0)
        else:
            y0, y1 = 4.58, 6.45
            g.rect(w, 0, w.L, SOFFITTE, y0, 0, 'RkPutz', dy=1.4, uvo=uvo, **N0)
            g.rect(w, 0, w.L, y1, ATTIKA, 0, 'RkPutz', dy=1.4, uvo=uvo, **N0)
            if lmlib.GROB:
                g.rect(w, 0, w.L, y0, y1, -.08, 'RkGlasO', uvo=(0, -y0), ash=himmel(w) / 4 + .05)
            else:
                leibung(g, w, 0, w.L, y0, y1, -.16, 0, 'RkPutz', 'tb')
                for k in range(2):
                    p, q = w.L * k / 2, w.L * (k + 1) / 2
                    for a, b, u, o in ((p, p + .045, y0, y1), (q - .045, q, y0, y1)):
                        g.box(w, a, b, u, o, -.16, -.05, 'RkAlu', faces='flr', **N0)
                    for u, o in ((y0, y0 + .06), (y0 + .50, y0 + .57), (y1 - .06, y1)):
                        g.box(w, p + .045, q - .045, u, o, -.16, -.05, 'RkAlu', faces='ftb', **N0)
                    g.scheibe_klar(w, p + .045, q - .045, y0 + .06, y0 + .50, -.11, himmel(w), 'UGlas')
                    g.scheibe_klar(w, p + .045, q - .045, y0 + .57, y1 - .06, -.11, himmel(w), 'UGlas')
                    if (i * 7 + k * 5) % 11 < 5:
                        g.rect(w, p + .02, q - .02, y0, y1, -.42, 'RkVorhang' if (i // 6) % 2 else 'RkStoff', dy=.6, **N0)
                g.box(w, 0, w.L, y0 - .04, y0, 0, .06, 'RkAttika', faces='ftb', **N0)
        if not lmlib.GROB:
            g.box(w, 0, w.L, 3.95, 4.02, 0, .06, 'RkMast', faces='ftb', **N0)                  # Leiste über der Arbeitsfuge
            g.box(w, 0, w.L, 7.17, 7.19, 0, .008, 'RkSchiene', faces='f', **N0)
    if not lmlib.GROB:                                       # Zimmer hinter den Fenstern: Boden, Decke, Rückwand
        for a0, a1 in ((-178, -32.8), (22.2, 72.2)):
            ringfl(g, 'UBoden', 21.4, R_RING - .16, a0, a1, 3.62)
            ringfl(g, 'UIDecke', 21.4, R_RING - .16, a0, a1, 6.75, oben=False)
            dreh(g, 'UIWand', [(21.4, 3.62), (21.4, 5.2), (21.4, 6.75)], a0, a1)
            for k, az in enumerate(np.arange(a0 + 6, a1, 10)):
                ringfl(g, 'UILicht', 22.9, 23.05, az - 2, az + 2, 6.73, oben=False, teil=4)
                if k % 2:
                    for l in (True, False):
                        radial(g, 'UIWand', az + 1.2 + (.1 if l else 0), 21.4, R_RING - .18, 3.62, 6.75, not l)
            for az, l in ((a0, False), (a1, True)):
                radial(g, 'UIWand', az, 21.4, R_RING - .16, 3.62, 6.75, l)
    # Attika mit heller Abdeckung, Dachfläche, Untersicht
    fuge = lambda az, r, y, s: (az / 360 * 156.4, s)
    dreh(g, 'RkAttika', [(R_RING, ATTIKA), (R_RING + .04, ATTIKA), (R_RING + .04, ATTIKA + .06), (24.46, ATTIKA + .10), (24.46, ATTIKA + .02)], uv=fuge, start=FELD0)
    dreh(g, 'RkPutz', [(24.48, ATTIKA + .04), (24.48, DACH)], start=FELD0)
    ringfl(g, 'RkKies', R_WAND - .1, 24.48, FELD0, FELD0 + 360, DACH, weite=1.8)
    for a0, a1 in ((-82.8, 237.2),):
        ringfl(g, 'RkUntersicht', R_GLAS - .1, R_RING, a0, a1, SOFFITTE, oben=False)
    ringfl(g, 'RkSoffitte', R_GANG - .05, R_RING, *GANG, SOFFITTE, oben=False, teil=2.5)
    for k in range(36):
        gitterfeld(g, k if k < 27 else k - 36)
    if not lmlib.GROB:
        dachgeraet(g)


def gitterfeld(g, k):
    """fünf ineinanderliegende Rahmen aus hochkant gestelltem Flachstahl vor einem Mittelmast"""
    az = FELD0 + 10 * k
    w = tang(az, R_GITTER, 4.10)
    m = w.L / 2
    R = [(2.05, 2.61, 7.93), (1.65, 3.12, 7.40), (1.255, 3.65, 6.89), (.855, 4.16, 6.33), (.43, 4.68, 5.81)]
    if lmlib.FLACH:
        for a, u, o in R[:1] + R[1::2]:
            for s0, s1, y0, y1 in ((m - a, m - a + .10, u, o), (m + a - .10, m + a, u, o), (m - a, m + a, u, u + .10), (m - a, m + a, o - .10, o)):
                g.rect(w, s0, s1, y0, y1, 0, 'RkRahmen', dy=99, **N0)
    else:
        for i, (a, u, o) in enumerate(R):
            pfad = [(m - a, u), (m - a, o), (m + a, o), (m + a, u)]
            b = .07
            innen_ = [(0, -.20), (0, 0), (-b, 0), (-b, -.20)]
            if not lmlib.GROB:                                # Strangpressprofil mit zwei Rillen in den Seiten
                nut = lambda x, q: [(x, -.145), (x + q, -.139), (x + q, -.125), (x, -.119), (x, -.081), (x + q, -.075), (x + q, -.061), (x, -.055)]
                innen_ = [(0, -.20)] + nut(0, -.012) + [(0, 0), (-b, 0)] + nut(-b, .012)[::-1] + [(-b, -.20)]
            g.sweep('RkRahmen', pfad, innen_, w=w, plane='v', closed=True, smooth=False, **N0)
            if not lmlib.GROB:
                g.sweep('RkRahmen', pfad, [(-b, -.20), (0, -.20)], w=w, plane='v', closed=True, smooth=False, **N0)
    g.box(w, m - .11, m + .11, SOFFITTE + .02, 7.86, -.36, -.205, 'RkMast', faces='flrtb', **N0)
    if not lmlib.GROB:
        for y in (3.0, 5.2, 7.3):                            # Konsolen des Mastes
            g.box(w, m - .05, m + .05, y, y + .12, -.66, -.36, 'RkMast', faces='lrtb', **N0)
        for q in (-1, 1):                                    # Streben von den Rahmenecken zur Wand
            for y, dy in ((7.30, -.25), (3.30, .25)):
                a, b = w.xz(m + q * 2.0, -.19), w.xz(m + q * 1.72, -.80)
                g.tube('RkMast', [(a[0], y, a[1]), (b[0], y + dy, b[1])], .022, 4, **N0)
    if k in PLAKATE:
        nr, y0, y1, h = PLAKATE[k], 3.17, 7.35, 1.60
        if nr is None:
            wegweiser(g, w, m, h, y0, y1, k)
        else:
            plakat(g, w, m - h, m + h, y0, y1, .02, nr)
        if not lmlib.GROB:
            g.rect(Wand([w.xz(m + h, .015), w.xz(m - h, .015)]), 0, 2 * h, y0, y1, 0, 'USchatten', dy=99, **N0)
    if k in ROHRE and not lmlib.GROB:
        for y in (4.55, 5.98):
            a, b = w.xz(m - 1.68, .03), w.xz(m + 1.68, .03)
            g.tube('RkRahmen', [(a[0], y, a[1]), (b[0], y, b[1])], .022, 5, **N0)
    if k in STRAHLER and not lmlib.GROB:
        v = tang(az, R_GITTER + 1.10, .5)                 # Strahler an einem Ausleger über dem Plakat
        a, b = P(az, 24.6), P(az, R_GITTER + 1.05)
        g.tube('UStahl', [(a[0], ATTIKA + .10, a[1]), (b[0], 7.98, b[1])], .016, 4, **N0)
        g.box(v, .08, .42, 7.86, 8.00, -.10, .06, 'UStahlD', faces='flrtb', **N0)
        deckel(g, 'ULampe', [v.xz(.11, -.08), v.xz(.11, .04), v.xz(.39, .04), v.xz(.39, -.08)], 7.855, oben=False)


def wegweiser(g, w, m, h, y0, y1, k):
    """neutraler Wegweiser zum Eingang: goldener Pfeil auf Nachtblau"""
    g.rect(w, m - h, m + h, y0, y1, .02, 'UPNacht', **N0)
    if lmlib.FLACH:
        return
    e = senkrecht(g, w, 'UPGelb', [])
    t = math.radians(-135)                                    # Pfeil zeigt nach links unten zum Durchgang
    dreh2 = lambda a, b: (m + a * math.cos(t) - b * math.sin(t), 5.75 + a * math.sin(t) + b * math.cos(t))
    for T in ([(-.95, -.17), (.15, -.17), (.15, .17), (-.95, .17)], [(.10, -.60), (.95, 0), (.10, .60)]):
        e._poly(g, 'UPGelb', [dreh2(*q) for q in T], .032, e.n, (0, 0), N0)
    if not lmlib.GROB:
        schrift(g, w, m, 3.95, .42, 'EINGANG', .034, 'UPGelb', dick=.20)


def dachgeraet(g):
    # Lüfterhauben, Schüsseln und Klimageräte auf dem Ring, Rohrgeländer am Rand, ein Fluter am Fuß jedes Streifens
    for az, r, ra, h in ((1.2, 22.7, .72, 1.25), (29.3, 22.2, .55, .85), (-9.2, 22.8, .30, .60), (89.6, 22.6, .70, 1.30), (-122.9, 22.7, .70, 1.45)):
        x, z = P(az, r)
        g.lathe('RkZink', (x, z), [(ra, DACH), (ra, DACH + h * .72), (ra * 1.12, DACH + h * .74), (ra * 1.12, DACH + h * .92), (ra * .5, DACH + h), (0, DACH + h)], 20, **N0)
    for az in (-40.5, -36.2):
        w = tang(az, 22.0, .85)
        g.box(w, 0, .85, DACH + .16, DACH + .74, -.15, .15, 'UGeraet', faces='flrt', **N0)
        g.rect(Wand([w.xz(.85, -.15), w.xz(0, -.15)]), 0, .85, DACH + .16, DACH + .74, 0, 'UGeraet', **N0)
        g.rect(w, .10, .55, DACH + .23, DACH + .67, .155, 'ULueftung', **N0)
        for s in (.12, .73):
            quader(g, 'UBetonG', w.xz(s)[0] - .07, w.xz(s)[0] + .07, w.xz(s)[1] - .2, w.xz(s)[1] + .2, DACH, DACH + .16, True, weite=99)
    x, z = P(-76.2, 22.7)                                     # großer Lüfter mit gefalteter Haube
    g.lathe('RkZink', (x, z), [(.72, DACH), (.72, DACH + 1.05), (.80, DACH + 1.10), (.80, DACH + 1.22), (.60, DACH + 1.30), (.60, DACH + 1.52), (0, DACH + 1.52)], 22, **N0)
    for k in range(4):
        a, b, c, d = P(90 * k + 5, .30), P(90 * k + 85, .30), P(90 * k + 82, .95), P(90 * k + 8, .95)
        Q = [(x + q[0], y, z + q[1]) for q, y in ((a, DACH + 1.55), (b, DACH + 1.55), (c, DACH + 2.0), (d, DACH + 2.0))]
        for s in (1, -1):
            vieleck(g, 'RkZink', [(q[0], q[1] - .01 * (s < 0), q[2]) for q in Q], (0, s, 0), None)
    tube = lambda a, b, r=.025: g.tube('RkZink', [a, b], r, 5, **N0)
    for i in range(72):
        a, b = P(5 * i, 24.05), P(5 * i + 5, 24.05)
        tube((a[0], DACH + .42, a[1]), (b[0], DACH + .42, b[1]))
        tube((a[0], DACH, a[1]), (a[0], DACH + .42, a[1]), .032)
        q = tang(STREIFEN0 + 5 * i, 22.15, .24)
        g.box(q, 0, .24, DACH + .10, DACH + .20, -.10, .08, 'UStahlD', faces='flrtb', **N0)
        deckel(g, 'RkFluter', [q.xz(.02, -.09), q.xz(.02, .07), q.xz(.22, .07), q.xz(.22, -.09)], DACH + .205)
    for az in (-68.9, -65.1, -60.8, -55.9):                   # Empfangsschüsseln
        x, z = P(az, 23.2)
        g.tube('UStahl', [(x, DACH, z), (x, DACH + .9, z)], .03, 6, **N0)
        n = v3((-.15 - .01 * (az % 7), .50, .82))
        n /= np.linalg.norm(n)
        a = np.cross((0, 1, 0), n)
        a /= np.linalg.norm(a)
        b, c = np.cross(n, a), v3((x, DACH + .95, z)) + n * .15
        K = [[c + n * (.18 * q * q - .06) + (a * math.cos(t) + b * math.sin(t)) * q for t in np.linspace(0, 6.2832, 15)] for q in (.001, .27, .52)]
        for i in range(2):
            for j in range(14):
                q = [K[i][j], K[i + 1][j], K[i + 1][j + 1], K[i][j + 1]]
                for s in (1, -1):
                    vieleck(g, 'UGeraet', [p - n * .006 * (s < 0) for p in q], n * s, None)


# ---------------------------------------------------------------- Erdgeschoss
def saeule(g, az, frei=False):
    w = tang(az, R_SAEULE, .52)
    g.box(w, 0, w.L, -.1, SOFFITTE, -.46 if frei or not lmlib.GROB else -.22, 0, 'RkStein', faces='flr', c=0 if lmlib.GROB else .012, **N0)
    if frei:
        g.rect(Wand([w.xz(w.L, -.46), w.xz(0, -.46)]), 0, w.L, -.1, SOFFITTE, 0, 'RkStein', dy=1.3, **N0)


def feld(g, n, art):
    a0 = FELD0 + 10 * n
    w = sehne(a0, a0 + 10, R_GLAS)
    s0, s1 = .25, w.L - .25
    b = (s1 - s0) / 4
    ri = himmel(w)
    if lmlib.GROB:
        voll = {'kasten': 'RkDisplay', 'rot': 'RkFolie'}.get(art) if lmlib.FLACH else None
        if voll:                                              # aus der Ferne ersetzt die Folie die Scheibe, sonst wechselt die Farbe beim Umschalten
            g.rect(w, s0, s1, 0, SOFFITTE, 0, voll, dy=99, **N0)
            return
        g.rect(w, s0, s1, 0, SOFFITTE, 0, 'RkGlasE', uvo=(-s0, 0), ash=ri / 4 + .05)
        if art in ('kasten', 'rot'):
            g.rect(w, s0 + .06, s1 - .06, .5 if art == 'kasten' else .08, 2.35, .02, 'RkDisplay' if art == 'kasten' else 'RkFolie', dy=99, **N0)
        return
    tuer = art in ('tuer', 'gasttuer', 'rot')
    for i in range(5):
        s = s0 + b * i
        g.box(w, max(s0, s - .035), min(s1, s + .035), 0, SOFFITTE, -.10, .03, 'RkAlu', faces='flr', **N0)
    g.box(w, s0, s1, SOFFITTE - .07, SOFFITTE, -.10, .03, 'RkAlu', faces='fb', **N0)
    for i in range(4):
        p, q = s0 + b * i + .035, s0 + b * (i + 1) - .035
        if tuer and i in (1, 2):
            continue
        g.box(w, p, q, 0, .08, -.08, .02, 'RkAlu', faces='ft', **N0)
        if art == 'kasten':
            g.scheibe_klar(w, p, q, .08, 2.12, -.03, ri, 'UGlas')
            g.box(w, p, q, 2.12, SOFFITTE - .07, -.08, .0, 'RkBlende', faces='fb', **N0)
            continue
        g.box(w, p, q, .92, .99, -.08, .02, 'RkAlu', faces='ftb', **N0)
        g.scheibe_klar(w, p, q, .08, .92, -.03, ri, 'UGlas')
        g.scheibe_klar(w, p, q, .99, SOFFITTE - .07, -.03, ri, 'UGlas')
    if tuer:
        for i in (1, 2):
            p, q = s0 + b * i + .037, s0 + b * (i + 1) - .037
            g.sweep('RkAlu', [(p, .02), (p, SOFFITTE - .08), (q, SOFFITTE - .08), (q, .02)], [(0, -.06), (0, .02), (-.085, .02), (-.085, -.06)], w=w, plane='v', closed=True, smooth=False, **N0)
            g.box(w, p + .085, q - .085, .90, 1.02, -.05, .015, 'RkAlu', faces='ftb', **N0)
            g.scheibe_klar(w, p + .085, q - .085, .105, .90, -.02, ri, 'UGlas')
            g.scheibe_klar(w, p + .085, q - .085, 1.02, SOFFITTE - .165, -.02, ri, 'UGlas')
            s = q - .05 if i == 1 else p + .05
            g.box(w, s - .05, s + .05, .98, 1.18, .02, .07, 'RkAlu', faces='flrtb', **N0)
    if art == 'rot':                                          # bedruckte Folie hinter dem Glas: Bogen in Weiß und Schwarz auf Rot
        e = senkrecht(g, w, 'RkFolie', [])
        for i in range(4):
            p, q = s0 + b * i + .05, s0 + b * (i + 1) - .05
            e.flaeche(g, 'RkFolie', [(p, .1), (q, .1), (q, SOFFITTE - .08), (p, SOFFITTE - .08)], -.12, 1.3)
            for r, m, k in ((2.6, 'USchatten', .004), (2.35, 'UPWeiss', .008), (1.35, 'RkFolie', .012)):
                B = [(w.L / 2 + (1 if n == -8 else -1) * 2.1 + r * math.cos(t), .35 + r * .62 * math.sin(t)) for t in np.linspace(0, math.pi, 19)]
                q_ = schneide(schneide(schneide(schneide(B, 1, 0, q), -1, 0, -p), 0, 1, SOFFITTE - .09), 0, -1, -.35)
                if len(q_) > 2:
                    e._poly(g, m, q_, -.12 + k, e.n, (0, 0), N0)
    if art in ('schau', 'treppe'):                            # Plakate in Wechselrahmen direkt hinter dem Glas
        for i in range(4) if art == 'schau' else (3,):
            s = s0 + b * (i + .5)
            g.box(w, s - .34, s + .34, 1.12, 2.16, -.16, -.12, 'UKante', faces='flrtb', **N0)
            plakat(g, w, s - .30, s + .30, 1.16, 2.12, -.112, 100 + n * 5 + i, True)
    if art == 'milch':
        g.rect(w, s0, s1, .08, SOFFITTE - .07, -.12, 'RkMilch', dy=1.2, **N0)
    if art == 'kasten':
        g.box(w, s0 + .05, s1 - .05, .45, 2.35, -.40, -.30, 'USchatten', faces='flrtb', **N0)
        e = senkrecht(g, w, 'RkDisplay', [])
        e.flaeche(g, 'RkDisplay', [(s0 + .1, .5), (s1 - .1, .5), (s1 - .1, 2.3), (s0 + .1, 2.3)], -.295, 9)
        rng = np.random.default_rng(5)
        for i in range(9):
            x, y, r = rng.uniform(s0 + .5, s1 - .5), rng.uniform(.8, 2.0), rng.uniform(.10, .26)
            e._poly(g, 'UPTuerkisL', [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 6.283, 15)[:-1]], -.292 + i * .0004, e.n, (0, 0), N0)
        schrift(g, w, w.L / 2, 1.30, .36, 'WILLKOMMEN', -.285, 'UPWeissL', dick=.20)


def erdgeschoss(g):
    for n in range(-9, 27):
        a0 = FELD0 + 10 * n
        art = ART.get(n, 'wand')
        if art == 'wand':
            wandfeld(g, n, a0)
        elif art != 'gang':
            feld(g, n, art)
        vor = ART.get(n - 1 if n > -9 else 26, 'wand')
        if not (art == 'wand' and vor == 'wand'):
            saeule(g, a0, 'gang' in (art, vor))
    durchgang(g)
    markisen(g)
    if lmlib.GROB:
        return
    # Räume: Boden, Decke, Rückwand; Trennwände an den Wechseln der Nutzung
    for a0, a1 in ((-82.8, 47.2), (147.2, 237.2)):
        ringfl(g, 'UBoden', R_INNEN, R_GLAS - .02, a0, a1, .005, teil=5)
        for b0, b1 in (((a0, 13.5), (24.5, a1)) if a0 < 0 else ((a0, 163.5), (174.5, a1))):
            ringfl(g, 'UIDecke', R_INNEN, R_GLAS - .02, b0, b1, SOFFITTE + .04, oben=False)
        dreh(g, 'UIWand', [(R_INNEN, 0), (R_INNEN, 1.3), (R_INNEN, SOFFITTE + .04)], a0, a1, teil=2.5)
        for az, l in ((a0, False), (a1, True)):
            radial(g, 'UIWand', az, R_INNEN, R_GLAS, 0, SOFFITTE + .04, l)
        for az in np.arange(a0 + 5, a1, 5):
            if not (12 < az < 26 or 162 < az < 176):
                for r in (21.2, 23.0):
                    ringfl(g, 'UILicht', r - .06, r + .06, az - 1.4, az + 1.4, SOFFITTE + .02, oben=False, teil=3)
    for az in (-52.8, -2.8, 27.2, 207.2):
        for l in (True, False):
            radial(g, 'UIWand', az + (-.12 if l else .12), R_INNEN, R_GLAS - .45, 0, SOFFITTE + .04, l)
    # Treppen ins Obergeschoss, hinter dem Glas nach links ansteigend; Schacht über dem Deckenloch
    for a0, a1 in ((25.2, 13.0), (175.2, 163.0)):
        treppe_blech(g, P(a0, 22.6), P(a1, 22.6), 1.5, 0, 3.6, hoch=.95, stufe='UStufe', blech_='RkGelaender', unten='UBetonI', dick=.22)
        l, r = min(a0, a1) + .5, max(a0, a1) - .7
        dreh(g, 'UIWand', [(21.5, SOFFITTE), (21.5, 5.4)], l, r)
        ringfl(g, 'UIDecke', 21.5, R_GLAS, l, r, 5.4, oben=False)
        for az, s in ((l, False), (r, True)):
            radial(g, 'UIWand', az, 21.5, R_GLAS, SOFFITTE, 5.4, s)
        dreh(g, 'UIWand', [(R_GLAS, 5.4), (R_GLAS, SOFFITTE)], l, r)
    # Gaststube: Tische am Fenster, Tresen vor der Rückwand; in der Halle Kassen und Bänke
    for i, az in enumerate((-50, -46, -31, -27, -20, -16.5, -10, -6)):
        bistro(g, *P(az, 23.0 if i % 2 else 22.7), .005, i)
    for a0, a1, m in ((-42, -10, 'RkFolie'), (180, 200, 'UTheke'), (30, 44, 'UTheke')):
        dreh(g, m, [(21.0, 0), (21.0, 1.08)], a0, a1, teil=2.5)
        dreh(g, 'UKante', [(20.3, 1.08), (21.06, 1.08), (21.06, 1.13), (20.3, 1.13)][1:], a0, a1, teil=2.5)
        for az in np.arange(a0 + 3, a1 - 2, 6):
            w = tang(az, R_INNEN + .06, 1.5)
            g.box(w, 0, w.L, 1.55, 2.20, 0, .06, 'UKante', faces='lrtb', **N0)
            g.rect(w, .03, w.L - .03, 1.58, 2.17, .062, 'USchirm', **N0)


def wandfeld(g, n, a0):
    """geschlossene Wand der Ostseite, vorn drei kleine Fenster, eine Tür und zwei Oberlichter; zwischen 62 und 98 Grad liegt davor der Hof"""
    loch = {4: [(49.2, .46, 2.10, 2.44), (52.2, .46, 2.10, 2.44), (55.3, .46, 2.10, 2.44)], 5: [(60.3, 1.05, 0, 2.38), (63.7, .78, 1.72, 2.38), (66.8, .78, 1.72, 2.38)],
            7: [(80.0, 2.4, PLAZA, 2.0)], 8: [(89.5, 1.1, PLAZA, 1.7)], 10: [(110.0, .95, 0, 2.20), (113.2, .8, 1.5, 2.3)], 12: [(130.5, .9, 1.5, 2.3), (134.0, .9, 1.5, 2.3)]}.get(n, [])
    w = sehne(a0, a0 + 10, R_GLAS + .05)
    uvo = (w.L * n, 0)
    fuss = PLAZA - .25 if 5 <= n <= 9 else -.1
    if lmlib.GROB:
        g.rect(w, 0, w.L, fuss, SOFFITTE, 0, 'RkPutz', dy=99, uvo=uvo, **N0)
        return
    x, S = 0, []
    for az, br, y0, y1 in sorted(loch):
        s = (az - a0) / 10 * w.L
        S.append((s - br / 2, s + br / 2, y0, y1))
    for s0, s1, y0, y1 in S + [(w.L, w.L, 0, 0)]:
        g.rect(w, x, s0, fuss, SOFFITTE, 0, 'RkPutz', dy=1.3, uvo=uvo, **N0)
        x = s1
        if s1 <= s0:
            continue
        tuer = y1 - y0 > 1.5
        g.rect(w, s0, s1, y1, SOFFITTE, 0, 'RkPutz', uvo=uvo, **N0)
        g.rect(w, s0, s1, fuss, y0, 0, 'RkPutz', dy=1.3, uvo=uvo, **N0)
        leibung(g, w, s0, s1, y0, y1, -.16, 0, 'RkPutz', 'lrtb')
        if not tuer:
            g.rect(w, s0, s1, y0, y1, -.13, 'RkScheibe', **N0)
            for a, b, u, o in ((s0, s1, y0, y0 + .05), (s0, s1, y1 - .05, y1), (s0, s0 + .05, y0, y1), (s1 - .05, s1, y0, y1)):
                g.box(w, a, b, u, o, -.13, -.08, 'RkAlu', faces='flrtb', **N0)
            continue
        k = 2 if s1 - s0 > 1.5 else 1
        for i in range(k):
            a, b = s0 + (s1 - s0) * i / k, s0 + (s1 - s0) * (i + 1) / k
            g.box(w, a + .01, b - .01, y0 + .01, y1 - .01, -.16, -.10, 'UTuer', faces='flrt', **N0)
            q = b - .16 if k == 1 or i == 0 else a + .05
            g.box(w, q, q + .11, y0 + 1.02, y0 + 1.05, -.10, -.04, 'RkAlu', faces='flrtb', **N0)


def durchgang(g):
    """offener Durchgang im Westen: helle Decke mit Strahlern, dahinter die Eingangstüren zwischen Klinkerwänden"""
    a0, a1 = GANG
    ringfl(g, 'RkBelag', R_GANG, 24.9, a0, a1, .005, teil=2.5)
    for az, l in ((a0, False), (a1, True)):
        radial(g, 'RkStein' if l else 'RkPutz', az, R_GANG, R_GLAS, -.05, SOFFITTE, l)
    # einzelne Tür mit Oberlicht
    w = sehne(a0, a0 + 4.3, R_GANG)
    g.rect(w, 0, w.L, 2.40, SOFFITTE, 0, 'RkPutz', **N0)
    for s0, s1 in ((0, .25), (w.L - .25, w.L)):
        g.rect(w, s0, s1, -.05, 2.40, 0, 'RkPutz', dy=1.2, **N0)
    tuerfront(g, w, .25, w.L - .25, .01, 2.02, 2.40, 1, -.03, 'RkAlu')
    if not lmlib.GROB:
        g.rect(w, .25, w.L - .25, .01, 2.40, -1.2, 'UIWand', **N0)
    # Klinker, davor ein Schaukasten mit drei Plakaten
    for u, o, kasten_ in ((a0 + 4.3, 249.2, False), (249.2, 256.0, True), (267.6, a1, False)):
        w = sehne(u, o, R_GANG)
        g.rect(w, 0, w.L, -.05, SOFFITTE, 0, 'RkKlinker', dy=1.2, **N0)
        if kasten_ and not lmlib.GROB:
            g.box(w, .25, w.L - .25, .75, 2.05, 0, .10, 'UKante', faces='flrtb', **N0)
            b = (w.L - .62) / 3
            for k in range(3):
                plakat(g, w, .31 + b * k + .03, .31 + b * (k + 1) - .03, .81, 1.99, .104, 140 + k, True)
    # Haupteingang: zwei Doppeltüren zu beiden Seiten eines Steinpfeilers
    w = sehne(256.0, 267.6, R_GANG)
    m = w.L / 2
    tuerfront(g, w, .10, m - .30, .01, 2.15, SOFFITTE, 2, 0.0, 'RkAlu')
    tuerfront(g, w, m + .30, w.L - .10, .01, 2.15, SOFFITTE, 2, 0.0, 'RkAlu')
    for s0, s1 in ((0, .10), (m - .30, m + .30), (w.L - .10, w.L)):
        g.box(w, s0, s1, -.05, SOFFITTE, -.2, .10, 'RkStein', faces='flr', **N0)
    if lmlib.GROB:
        return
    h0, h1 = 253.0, 270.0                                     # Vorhalle hinter den Türen
    ringfl(g, 'UBoden', 16.5, R_GANG - .02, h0, h1, .005)
    ringfl(g, 'UIDecke', 16.5, R_GANG - .02, h0, h1, SOFFITTE, oben=False)
    dreh(g, 'UOrange', [(16.5, 0), (16.5, SOFFITTE)], h0, h1)
    for az, l in ((h0, False), (h1, True)):
        radial(g, 'UIWand', az, 16.5, R_GANG - .05, 0, SOFFITTE, l)
    for az in np.arange(h0 + 3, h1, 5):
        ringfl(g, 'UILicht', 18.3, 18.5, az - 1.5, az + 1.5, SOFFITTE - .02, oben=False, teil=3)
    for az in np.arange(a0 + 5, a1, 5):                       # runde Einbauleuchten
        for r in (21.6, 23.4):
            x, z = P(az, r)
            K = [(x + .09 * math.cos(6.2832 * k / 12), z + .09 * math.sin(6.2832 * k / 12)) for k in range(12)]
            deckel(g, 'ULampe', K, SOFFITTE - .012, oben=False)
            g.lathe('UKante', (x, z), [(.09, SOFFITTE - .014), (.12, SOFFITTE - .014), (.12, SOFFITTE)], 12, **N0)
    for az in np.arange(a0, a1 + 1, 10):                      # Strahlergruppen an den Säulenköpfen
        w = tang(az, R_SAEULE + .16, .8)
        for s in (.04, .76):
            (x, z), (a, b) = w.xz(s, -.2), w.xz(s + (.10 if s > .4 else -.10), .02)
            g.tube('UStahlD', [(x, SOFFITTE, z), (x, SOFFITTE - .12, z)], .012, 4, **N0)
            g.tube('UStahlD', [(x, SOFFITTE - .10, z), (a, SOFFITTE - .24, b)], .045, 7, **N0)
    for az in (a0, 267.2):                                    # blaue Fahnen an zwei Säulen
        w = tang(az, R_SAEULE + .015, .24)
        g.box(w, 0, .24, .55, 2.40, 0, .02, 'UPBlau', faces='flrtb', **N0)
        for i, c in enumerate('EINGANG'):
            schrift(g, w, .12, 2.14 - i * .245, .17, c, .024, 'UPWeiss', dick=.24)


def markisen(g):
    """zwei rote Markisen an der Unterkante des Rings, mittig unter den Gitterfeldern"""
    for k in (-3, -2):
        w = tang(FELD0 + 10 * k, R_GITTER - .05, 3.9)
        s1 = w.L
        if lmlib.FLACH:
            g.rect(w, 0, s1, 2.12, 2.50, .40, 'RkMarkise', **N0)
            continue
        x0, x1 = w.xz(0, -.02), w.xz(s1, -.02)
        g.tube('UStahlD', [(x0[0], 2.50, x0[1]), (x1[0], 2.50, x1[1])], .06, 7, **N0)
        q = [(*w.xz(s, d)[:1], y, w.xz(s, d)[1]) for s, d, y in ((0, 0, 2.54), (s1, 0, 2.54), (s1, .55, 2.36), (0, .55, 2.36))]
        vieleck(g, 'RkMarkise', q, (0, 1, 0), 1.3)
        vieleck(g, 'RkMarkise', [(x, y - .008, z) for x, y, z in q], (0, -1, 0), 1.3)
        n = 13                                                # Volant mit leichtem Wurf
        S_ = np.linspace(0, s1, n)
        for r in (False, True):
            for i in range(n - 1):
                a, b = w.xz(S_[i], .55 + .02 * (i % 2)), w.xz(S_[i + 1], .55 + .02 * ((i + 1) % 2))
                v = Wand([b, a]) if r else Wand([a, b])
                g.rect(v, 0, v.L, 2.12, 2.36, 0, 'RkMarkise', **N0)
        for s in (.5, s1 - .5):
            a, b = w.xz(s, -.02), w.xz(s, .52)
            g.tube('UStahlD', [(a[0], 2.44, a[1]), (b[0], 2.33, b[1])], .015, 4, **N0)


# ---------------------------------------------------------------- Terrasse
# Bogenstücke in Grad, im Nordosten spiegelt sich die Folge der Südseite. Zwischen OSTRAND und NORDRAND liegt der Hof 0,53 m tiefer
STUFEN = ((-18.8, 6.6), (27.0, 35.3), (99.0, 117.5), (140.0, 157.5))
BEETE = ((6.6, 27.0, .62), (117.5, 140.0, .22))                # dazu die Höhe der Pflanzen
OSTRAND, NORDRAND, WESTRAND = 62.0, 99.0, 184.0
RAMPEN = (((-40.0, -18.8), (0, 1), (-56.0, -18.8), 30.25), ((157.5, 180.0), (1, 0), (157.5, 184.0), 31.30))     # Lauf, Gefälle, Mauer, Außenkante der Mauer
C0, C1, C2, C3 = P(35.3, R_TERR), (18.5, 25.1), (25.9, 16.5), P(OSTRAND, R_TERR)
PLATTFORM = [C0, C1, C2, C3] + [P(az, R_TERR) for az in np.arange(60.0, 35.4, -2.5)]
SW = lambda x: 12.47 + .33 * (x + 42.42)                      # Oberkante der geraden Treppe zur Prager Straße (z über x)
SW_X = (-44.0, -21.3)


def rundstufen(g, a0, a1, n=4, t=.40):
    h = -PLAZA / n
    for i in range(n):
        r, y = R_TERR + t * i, -h * i
        dreh(g, 'RkStufe', [(r, y - h), (r, y)], a0, a1, uv=lambda az, r_, y_, s: (math.radians(az) * R_TERR, s))
        if i < n - 1:
            ringfl(g, 'RkStufe', r, r + t, a0, a1, y - h)
    for az, l in ((a0, True), (a1, False)):                    # Wangen
        radial(g, 'RkMauer', az, R_TERR - .05, R_TERR + t * (n - 1), PLAZA - .3, 0, l)


def mauer(g, P0, y0, y1, br=.40, mat='RkMauer'):
    """freistehende Mauer entlang eines Linienzugs (Außenseite links in Laufrichtung gesehen von außen)"""
    for a, b in zip(P0[:-1], P0[1:]):
        w = Wand([a, b])
        g.box(w, 0, w.L, y0, y1, -br, 0, mat, faces='flrt', **N0)
        g.rect(Wand([w.xz(w.L, -br), w.xz(0, -br)]), 0, w.L, y0, y1, 0, mat, dy=1.3, **N0)


def terrasse(g):
    ringfl(g, 'RkPflaster', R_GLAS - .3, R_TERR, RAMPEN[0][2][0], OSTRAND, 0, weite=1.4)
    ringfl(g, 'RkPflaster', R_GLAS - .3, R_TERR, NORDRAND, WESTRAND, 0, weite=1.4)
    for a in STUFEN:
        rundstufen(g, *a)
    for a0, a1, h in BEETE:
        beet(g, a0, a1, h)
    radial(g, 'RkMauer', OSTRAND, R_GLAS, R_TERR, PLAZA - .3, 0, False)
    radial(g, 'RkMauer', NORDRAND, R_GLAS, R_TERR, PLAZA - .3, 0, True)
    # Stufen vom Personaleingang in den Hof
    h, r = -PLAZA / 4, 25.75
    for i in range(3):
        a = OSTRAND + .85 * i
        ringfl(g, 'RkStufe', R_GLAS, r, a, a + .85, -h * (i + 1), teil=.85)
        radial(g, 'RkStufe', a + .85, R_GLAS, r, -h * (i + 2), -h * (i + 1), False)
    dreh(g, 'RkStufe', [(r, PLAZA - .2), (r, -h * 3)], OSTRAND, OSTRAND + 2.55, teil=.85)
    if not lmlib.GROB:
        a, b = P(OSTRAND, r - .06), P(OSTRAND + 2.55, r - .06)
        for q, y in ((a, 0), (b, -h * 3)):
            g.tube('RkWeiss', [(q[0], y - .1, q[1]), (q[0], y + .95, q[1])], .028, 6, **N0)
        for d in (.95, .50):
            g.tube('RkWeiss', [(a[0], d, a[1]), (b[0], d - h * 3, b[1])], .024, 6, **N0)
    # Plattform mit dem Kellerschacht, davor das weiße Geländer
    platte(g, 'RkPflaster', PLATTFORM, -.2, 0, weite=1.6)
    for a, b in ((C0, C1), (C1, C2), (C2, C3)):
        w = Wand([a, b])
        g.rect(w, 0, w.L, PLAZA - .3, 0, 0, 'RkMauer', dy=1, **N0)
        gelaender(g, w, .1, w.L - .1)
    schacht(g)
    # gerade Freitreppe zur Prager Straße, dahinter ein Streifen Belag
    x0, x1 = SW_X
    w = Wand([(x0, SW(x0)), (x1, SW(x1))])
    h, t = .118, .45
    for i in range(5):
        g.rect(w, 0, w.L, -h * (i + 1) - .2 * (i == 4), -h * i, t * i, 'RkStufe', dy=9, **N0)
        if i < 4:
            wangen(g, w, 0, w.L, -h * (i + 1) - .1, -h * (i + 1), t * i, t * (i + 1), 'RkStufe', 't', **N0)
    wangen(g, w, 0, w.L, -.1, 0, -1.6, 0, 'RkPflaster', 't', **N0)
    for s, f in ((0, True), (w.L, False)):
        a, b = w.xz(s, 0), w.xz(s, t * 4)
        v = Wand([a, b]) if f else Wand([b, a])
        g.rect(v, 0, v.L, PLAZA - .3, 0, 0, 'RkStufe', **N0)
    # Rampen längs der Terrasse, außen von einer Sandsteinmauer gefasst
    for (a0, a1), (u, o), (m0, m1), r in RAMPEN:
        A = np.linspace(m0, m1, 8 if m1 - m0 > 30 else 6)
        y0, y1 = (PLAZA + .01) * u, (PLAZA + .01) * o
        ringfl(g, 'RkPflaster', R_TERR, r - .35, a0, a1, y0, y1=y1, teil=2.5)
        b0, b1 = (m0, a0) if u == 0 else (a1, m1)              # ebenes Stück am oberen Ende
        ringfl(g, 'RkPflaster', R_TERR, r - .35, b0, b1, 0)
        dreh(g, 'RkMauer', [(R_TERR, PLAZA - .3), (R_TERR, .12), (R_TERR - .22, .12), (R_TERR - .22, -.05)], a0 + (1 if u == 0 else 0), a1 - (0 if u == 0 else 1))
        mauer(g, [P(az, r) for az in A], PLAZA - .3, .33)
        if not lmlib.GROB:
            for a, b in zip(A[:-1], A[1:]):
                if a >= a0 - 5 and b <= a1 + .1:
                    v = Wand([P(a, R_TERR - .1), P(b, R_TERR - .1)])
                    gelaender(g, v, 0, v.L, .12, .85)
    if not lmlib.GROB:
        aussenmoebel(g)


def beet(g, a0, a1, wuchs):
    """Pflanzbeet zwischen den Treppen mit Klinkerrand"""
    dreh(g, 'RkBeet', [(29.55, PLAZA - .3), (29.55, .15), (29.20, .15), (29.20, .02)], a0, a1)
    dreh(g, 'RkBeet', [(28.05, .02), (28.05, .15), (27.78, .15), (27.78, -.02)], a0, a1)
    for az, l in ((a0, True), (a1, False)):
        radial(g, 'RkBeet', az, 27.78, 29.55, PLAZA - .3, .15, l)
    ringfl(g, 'RkErde', 28.05, 29.20, a0, a1, .04)
    rng = np.random.default_rng(72)
    for i, az in enumerate(np.arange(a0 + 1, a1 - .5, .62 if not lmlib.GROB else 2.2)):
        r, q = rng.uniform(.32, .52), P(az, rng.uniform(28.35, 28.90))
        h = wuchs * rng.uniform(.72, 1.28) * (1 if i % 9 or wuchs < .5 else 2.6)
        if lmlib.FLACH and i % 2:
            continue
        if lmlib.GROB:
            g.lathe('RkHecke', q, [(r * .7, .02), (r * 1.15, h * .45), (r * .7, h * .85), (0, h)], 5, **N0)
        elif h > 1.2:                                         # einzelne hohe Sträucher überragen die geschnittene Reihe
            pflanzen.setze('strauch_a', q[0], .02, q[1], h * 1.25, .75, 67 * i)
        else:
            pflanzen.setze('strauch_b', q[0], .0, q[1], h * 1.15, r * 1.25, 67 * i)


def gelaender(g, w, s0, s1, y=0.0, h=.95):
    """weißes Stahlgeländer mit senkrechten Stäben"""
    if lmlib.GROB:
        if not lmlib.FLACH:
            g.rect(w, s0, s1, y + h - .05, y + h, -.08, 'RkWeiss', dy=9, **N0)
        return
    for a, b in ((y + .08, y + .12), (y + h - .05, y + h)):
        g.box(w, s0, s1, a, b, -.10, -.06, 'RkWeiss', faces='flrtb', **N0)
        g.rect(Wand([w.xz(s1, -.10), w.xz(s0, -.10)]), 0, s1 - s0, a, b, 0, 'RkWeiss', **N0)
    n = max(1, int(round((s1 - s0) / 1.9)))
    for i in range(n + 1):
        x, z = w.xz(s0 + (s1 - s0) * i / n, -.08)
        g.tube('RkWeiss', [(x, y - .05, z), (x, y + h, z)], .028, 6, **N0)
    m = max(2, int(round((s1 - s0) / .125)))
    for i in range(1, m):
        x, z = w.xz(s0 + (s1 - s0) * i / m, -.08)
        g.tube('RkWeiss', [(x, y + .10, z), (x, y + h - .03, z)], .011, 4, **N0)


SCHACHT = [(19.4, 17.1), (21.6, 19.1), (24.5, 15.3), (22.2, 13.4)]


def schacht(g):
    Q = SCHACHT
    for i in range(4):
        w = Wand([Q[i], Q[(i + 1) % 4]])
        g.box(w, 0, w.L, -.02, .85, -.18, 0, 'UBetonG', faces='flrt', **N0)
        g.rect(Wand([w.xz(w.L, -.18), w.xz(0, -.18)]), 0, w.L, 0, .85, 0, 'UBetonG', dy=1, **N0)
    if lmlib.GROB:
        return
    m = np.mean(Q, 0)
    d = np.subtract(Q[1], Q[0])
    d = d / np.linalg.norm(d)
    e = np.array([-d[1], d[0]])
    for k in (-.75, .75):                                     # Rückkühler mit je drei Lüftern
        c = m + np.array(e) * k * 1.1
        K = [tuple(c + d * a + e * b) for a, b in ((-1.2, -.45), (1.2, -.45), (1.2, .45), (-1.2, .45))]
        koerper(g, 'UGeraet', K, .02, K, .98)
        for j in (-.78, 0, .78):
            q = c + d * j
            g.lathe('UStahlD', (q[0], q[1]), [(.33, .98), (.33, 1.12), (.28, 1.12), (.28, 1.0), (0, 1.0)], 14, **N0)
    # niedriges Treppenhaus der Tiefgarage am Ostrand
    K = [(25.6, -.6), (28.7, -.2), (28.3, 6.6), (25.1, 5.6)]
    koerper(g, 'UBetonG', K, PLAZA - .2, K, .55)
    koerper(g, 'UStahlD', K, .55, [(25.7, -.5), (28.6, -.1), (28.2, 6.5), (25.2, 5.5)], [1.32, 1.0, 1.0, 1.32])


def aussenmoebel(g):
    """Tische und Schirme der Gaststätte, Pflanzkübel; Leuchten und Papierkörbe liefert die Karte"""
    for i, az in enumerate((-69, -64, -58, -52, -30, -26, -20, -14, -8, -2)):
        x, z = P(az, 26.4)
        bistro(g, x, z, .005, i)
        if i % 2 == 0:
            g.tube('UStahl', [(x, .02, z), (x, 2.55, z)], .022, 6, **N0)
            K = [(x + 1.35 * math.cos(math.radians(a)), z + 1.35 * math.sin(math.radians(a))) for a in range(22, 382, 45)]
            for q, r in zip(K, K[1:] + K[:1]):
                for s in (1, -1):
                    vieleck(g, 'RkSchirm', [(q[0], 2.12 - .008 * (s < 0), q[1]), (r[0], 2.12 - .008 * (s < 0), r[1]), (x, 2.60 - .008 * (s < 0), z)], (0, s, 0), None)
    for az, r in ((-71.5, 26.8), (-61, 27.2), (-49, 26.9), (-41, 25.2), (208, 26.2), (228, 26.2)):
        x, z = P(az, r)
        quader(g, 'UBetonG', x - .32, x + .32, z - .32, z + .32, 0, .55, True, weite=99)
        pflanzen.setze('strauch_b', x, .50, z, .95, .46, az)


# ---------------------------------------------------------------- Glaspavillon über den Rolltreppen des Nachbarhauses
PAV, PAV_R = (-19.27, -30.03), 3.05


def pavillon(g):
    n = 24
    dach = lambda x, z: 3.03 + (-30.13 - z) * .28 + (x + 18.9) * .12     # Pultdach, im Nordosten hoch
    pt = lambda i, r=PAV_R: (PAV[0] + r * math.sin(2 * math.pi * i / n), PAV[1] + r * math.cos(2 * math.pi * i / n))
    K = [pt(i) for i in range(n)]
    for i in range(n):
        w = Wand([pt(i), pt(i + 1)])
        ya, yb = dach(*pt(i)), dach(*pt(i + 1))
        if lmlib.GROB:
            e = senkrecht(g, w, 'RkGlasE', [])
            e._poly(g, 'RkGlasE', [(0, .1), (w.L, .1), (w.L, yb), (0, ya)], 0, e.n, (0, 0), {**N0, 'ash': himmel(w) / 4 + .05})
            continue
        e = senkrecht(g, w, 'UGlas', [])
        e.scheibe(g, [(.03, .12), (w.L - .03, .12), (w.L - .03, yb - .06), (.03, ya - .06)], 'UGlas')
        g.box(w, 0, w.L, 0, .12, -.05, .03, 'UStahl', faces='ft', **N0)
        v = Wand([w.xz(-.035), w.xz(.035)])
        g.box(v, 0, v.L, 0, ya, -.12, .03, 'UStahl', faces='flr', **N0)
        g.rect(Wand([v.xz(v.L, -.12), v.xz(0, -.12)]), 0, v.L, 0, ya, 0, 'UStahl', **N0)
        a, b = pt(i, PAV_R + .10), pt(i + 1, PAV_R + .10)
        g.tube('UTraufe', [(a[0], ya + .04, a[1]), (b[0], yb + .04, b[1])], .07, 6, **N0)
    oben = [(x, dach(x, z) + .03, z) for x, z in K]
    ne = v3((-.12, 1, .28)) / np.linalg.norm((.12, 1, .28))
    if lmlib.GROB:
        vieleck(g, 'RkZink', oben, ne)
    else:
        e = Ebene(oben, ne)
        e.scheibe(g, [e.uv(q) for q in oben], 'UGlasDach')
        for k in (-2.2, -1.1, 0, 1.1, 2.2):                    # Sparren und Sonnenschutzrolle
            t = math.sqrt(PAV_R ** 2 - k * k) - .1
            x = PAV[0] + k
            balken(g, (x, dach(x, PAV[1] - t) - .02, PAV[1] - t), (x, dach(x, PAV[1] + t) - .02, PAV[1] + t), .07, .16, 'UStahl', True, True)
        A, B = (PAV[0] - 2.4, PAV[1] - 1.5), (PAV[0] + .9, PAV[1] - 2.6)    # Rolle der Dachmarkise
        g.tube('RkZink', [(A[0], dach(*A) + .24, A[1]), (B[0], dach(*B) + .30, B[1])], .15, 12, **N0)
        # Kranz: Geländer aus Edelstahlrohren
        for y, r in ((1.02, .025), (.80, .012), (.60, .012), (.40, .012), (.20, .012)):
            K2 = [pt(i, 4.15) for i in range(3, n - 2)]
            g.tube('UStahl', [(x, y, z) for x, z in K2], r, 6, **N0)
        for i in range(3, n - 2, 2):
            x, z = pt(i, 4.15)
            g.tube('UStahl', [(x, 0, z), (x, 1.02, z)], .022, 6, **N0)
        # innen zwei Rolltreppen in die Tiefe, dunkler Schacht
        deckel(g, 'USchatten', [pt(i, 2.6) for i in range(n)], .012)
        for k in (-.75, .75):
            quader(g, 'UKante', PAV[0] + k - .55, PAV[0] + k - .47, PAV[1] - 2.0, PAV[1] + 2.0, 0, .95, True, weite=9)
            quader(g, 'UKante', PAV[0] + k + .47, PAV[0] + k + .55, PAV[1] - 2.0, PAV[1] + 2.0, 0, .95, True, weite=9)
    g.kol([pt(i) for i in range(n)], -.2, 3.2)


def kollision(g):
    rund = lambda r, a0=0, a1=360, t=7.5: [P(a, r) for a in np.linspace(a0, a1, int((a1 - a0) / t) + 1)][:None if a1 - a0 < 360 else -1]
    g.kol(rund(R_GLAS, -82.8, 237.2, 5.0) + rund(R_GANG, 237.2, 277.2, 5.0), PLAZA - .5, SOFFITTE)
    for a in np.arange(247.2, 270, 10):
        w = tang(a, R_SAEULE, .52)
        g.kol([w.xz(0, 0), w.xz(.52, 0), w.xz(.52, -.46), w.xz(0, -.46)], -.2, SOFFITTE)
    g.kol(rund(R_GITTER, 0, 360, 10), SOFFITTE + .05, DACH)
    R = rund(R_GITTER, 0, 360, 10)
    for i in range(1, len(R) - 1):                             # Untersicht
        g.col += [(R[0][0], SOFFITTE + .05, R[0][1]), (R[i][0], SOFFITTE + .05, R[i][1]), (R[i + 1][0], SOFFITTE + .05, R[i + 1][1])]
    g.kol(rund(R_STREIFEN, 0, 360, 10), DACH, 19.6)
    # Terrasse: Ringstücke, Treppen als schiefe Ebenen, Rampe, Mauern
    def streifen(r0, r1, a0, a1, f, t=5.0):
        A = np.linspace(a0, a1, max(1, int(round((a1 - a0) / t))) + 1)
        for a, b in zip(A[:-1], A[1:]):
            q = [(*P(x, r)[:1], f(x, r), P(x, r)[1]) for x, r in ((a, r0), (b, r0), (b, r1), (a, r1))]
            g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
    eben = lambda a, r: 0.0
    streifen(R_GANG, R_TERR, -122.8, -82.8, eben)
    streifen(R_GLAS - .2, R_TERR, -82.8, OSTRAND, eben)
    streifen(R_GLAS - .2, R_TERR, NORDRAND, WESTRAND, eben)
    streifen(R_GLAS - .2, 25.75, OSTRAND, OSTRAND + 3.2, lambda a, r: PLAZA * (a - OSTRAND) / 3.2, 3.2)
    for a0, a1 in STUFEN:
        streifen(R_TERR, R_TERR + 1.6, a0, a1, lambda a, r: PLAZA * (r - R_TERR) / 1.6)
    for (a0, a1), (u, o), (m0, m1), r in RAMPEN:
        b0, b1 = (m0, a0) if u == 0 else (a1, m1)
        streifen(R_TERR, r - .35, b0, b1, eben)
        streifen(R_TERR, r - .35, a0, a1, lambda a, q, a0=a0, a1=a1, u=u, o=o: PLAZA * (u + (o - u) * (a - a0) / (a1 - a0)))
        g.kol([P(a, r) for a in np.linspace(m0, m1, 7)] + [P(a, r - .4) for a in np.linspace(m1, m0, 7)], PLAZA - .3, .33)
    for a0, a1, h in BEETE:
        g.kol([P(a, 29.55) for a in np.linspace(a0, a1, 6)] + [P(a, 27.78) for a in np.linspace(a1, a0, 6)], PLAZA - .3, h * .8)
    g.boden(PLATTFORM, 0)
    for a, b in ((C0, C1), (C1, C2), (C2, C3)):
        w = Wand([a, b])
        g.kol([a, b, w.xz(w.L, -.12), w.xz(0, -.12)], PLAZA - .3, .95)
    g.kol(SCHACHT, -.2, .85)
    g.kol([(25.6, -.6), (28.7, -.2), (28.3, 6.6), (25.1, 5.6)], PLAZA - .3, 1.2)
    w = Wand([(SW_X[0], SW(SW_X[0])), (SW_X[1], SW(SW_X[1]))])
    q = [(*w.xz(s, d)[:1], y, w.xz(s, d)[1]) for s, d, y in ((0, -1.6, 0), (w.L, -1.6, 0), (w.L, 0, 0), (0, 0, 0), (w.L, 1.80, -.59), (0, 1.80, -.59))]
    for i in ((0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)):
        g.col += [q[j] for j in i]


def bau():
    g = Geo()
    saal(g)
    ring_og(g)
    erdgeschoss(g)
    if not lmlib.GROB:                                        # Schriftzug der Gaststätte, neutral
        w = tang(-36.8, R_GITTER + .10, 4.4)
        schrift(g, w, 2.2, 2.66, .34, 'RESTAURANT', 0, 'UPWeissL', dick=.22)
        for s in (.9, 2.2, 3.5):
            g.box(w, s - .02, s + .02, 2.64, 2.70, -.12, -.01, 'UStahlD', faces='lrtb', **N0)
    terrasse(g)
    pavillon(g)
    kollision(g)
    return g


def strahler():
    L = [((*P(az, 22.4)[:1], 2.1, P(az, 22.4)[1]), 70) for az in np.arange(-77.8, 47, 10)]
    L += [((*P(az, 22.4)[:1], 2.1, P(az, 22.4)[1]), 70) for az in np.arange(152.2, 237, 10)]
    L += [((*P(az, 22.6)[:1], 2.2, P(az, 22.6)[1]), 90) for az in np.arange(242.2, 277, 9)]
    L += [((*P(az, 18.6)[:1], 2.1, P(az, 18.6)[1]), 60) for az in (257, 266)]
    L += [((*P(az, 23.0)[:1], 6.2, P(az, 23.0)[1]), 45) for az in list(np.arange(-172, -36, 12)) + [30, 42, 54, 66]]
    L += [((*P(az, 22.5)[:1], DACH + .45, P(az, 22.5)[1]), 260) for az in np.arange(4.7, 360, 10)]
    L += [((*P(FELD0 + 10 * k, 27.0)[:1], 8.2, P(FELD0 + 10 * k, 27.0)[1]), 60) for k in STRAHLER]
    return L
