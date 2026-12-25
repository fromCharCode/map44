"""Kulturpalast am Altmarkt (Wolfgang Hänsch, 1969; Umbau gmp, 2017), Stand nach dem Umbau.

Maße: Grundriss aus dem Stadtmodell, Teilungen und Höhen aus fünf gemeinsam ausgeglichenen Fotos (Süden, Westen, Nordwesten),
Saaldach aus einem Luftbild. y = 0 ist das Pflaster vor den Südtüren, x zeigt entlang der Südseite nach Osten, z nach Süden.
Nordseite: zwei weitere Fotos (2011 vor dem Umbau, 2018 danach), jedes für sich ausgeglichen.
Ostseite: geschlossenes Feld und Zahl der Glasfelder nach einem Foto von der Frauenkirche. Angenommen: Plattenteilung dieses Felds,
Schaufenster im Osten, Räume hinter dem Glas.
Das Wandbild trägt nur Plattenteilung und Farben, kein Motiv (wandbild.py).
"""
import math
import random
import numpy as np
import lmlib
from modlib import *

INFO = dict(file='kulturpalast.glb', x=571.2, y=.70, z=-45.75, yaw=-12.47, ao_weite=4.0, teilhoehe=12.0,
            notes='Stand nach 2017; Wandbild ohne Motiv, Ostseite und Innenräume angenommen')

X, Z = 51.34, 36.0                 # Dachkante und Balkonplatte
GX, GZ, GN = 50.49, 33.04, 34.94   # Glasebene der Obergeschosse, GN im Norden: dort steht das Dach nur 1,06 m über
EX, EZ, EN = 45.25, 33.04, 34.84   # Wände des Erdgeschosses, EN im Norden
BU, BO = 5.89, 6.88                # Balkonplatte unten, oben
DU, DO = 17.66, 19.30              # Dachblende
GO = 17.32                         # Oberkante der Verglasung
DACH = 19.0
WABE = 31.5                        # halbe Länge der Wabenwand
BILD = (-27.95, 2.05)              # Wandbild von Nord nach Süd: 4 Felder nördlich, 20 südlich davon
FOYER = 22.5
STANGEN = [-49.5 + 9 * i for i in range(12)]
FUGEN_X = [-X] + STANGEN + [X]
FUGEN_Z = [-Z, -33.1] + [-25.1 + 6 * i for i in range(10)] + [Z]
STUETZEN = [-34.0 + 6.015 * i for i in range(12)]
# Scheiben und Brüstungsbänder von unten nach oben; k = klar, p = purpurn hinterlegt
FELDER = [(7.02, 8.92, 'k'), (8.98, 11.12, 'k'), (11.18, 11.62, 'p'), (11.80, 12.32, 'p'), (12.38, 14.47, 'k'), (14.53, 16.67, 'k'), (16.73, 17.22, 'p')]
RIEGEL = [(BO - .02, 7.02), (8.92, 8.98), (11.12, 11.18), (11.62, 11.69), (11.73, 11.80), (12.32, 12.38), (14.47, 14.53), (16.67, 16.73), (17.22, GO)]
B1, D1, B2, D2 = 6.92, 11.25, 12.25, 16.80              # Fußböden und Decken der Obergeschosse
D0 = 5.70                                               # Decke des Foyers
KERN = (-31.5, 31.5, -34.7, 21.0)                       # Saalkörper
TREPPE = (10.5, 22.0, 27.3, 29.7)                       # Treppenlöcher, spiegelbildlich
MASTEN = ((-43.2, 43.75), (-38.75, 43.71), (-34.1, 43.65))
MAST_H = 29.6
_feld = {}


def rund(x, zn, zs):
    """Umriss mit verschiedener Tiefe nach Norden (zn) und Süden (zs), Reihenfolge wie ring()"""
    return [(-x, zs), (x, zs), (x, -zn), (-x, -zn)]


def waende(x, zn, zs):
    """Süd, West, Nord, Ost wie seiten(), aber mit eigener Tiefe im Norden"""
    a, b, c, d = rund(x, zn, zs)
    return Wand([a, b]), Wand([d, a]), Wand([c, d]), Wand([b, c])


def hoehe(x, z):
    """Gelände des Spiels in Koordinaten des Bauwerks; ohne Kartendaten eben"""
    if 'f' not in _feld:
        try:
            import gelaende
            _feld['f'] = gelaende.Feld(INFO['x'] - 72, INFO['z'] - 60, INFO['x'] + 72, INFO['z'] + 60)
        except Exception:
            _feld['f'] = None
    if _feld['f'] is None:
        return 0.0
    a, b = math.cos(math.radians(INFO['yaw'])), math.sin(math.radians(INFO['yaw']))
    return _feld['f'](INFO['x'] + a * x + b * z, INFO['z'] - b * x + a * z) - INFO['y']


# ---------------------------------------------------------------- Dachblende, Balkonplatte, Untersichten
def baender(g):
    for i, w in enumerate(seiten(X, Z)):
        L = w.L / 2
        fu = [q + L for q in (FUGEN_X if i % 2 == 0 else FUGEN_Z)]
        if i in (NORD, OST):
            fu = [w.L - q for q in fu][::-1]
        platten(g, w, fu, DU, DO, 0)
        platten(g, w, fu, BU, BO, 0)
    R = ring(X, Z)
    # Attikablech, Tropfkanten und Oberseite der Balkonplatte
    g.sweep('MAlu', R, [(0, DO), (.025, DO - .03), (.025, DO + .05), (-.36, DO + .07), (-.36, DACH)], closed=True, smooth=False, **N0)
    for y in (DU, BU):
        g.sweep('MBlende', R, [(-.09, y + .03), (-.09, y), (0, y)], closed=True, smooth=False, **N0)
    rahmenloch(g, 'MPlatte', (-X, X, -Z, Z), (-GX, GX, -GN, GZ), BO, True, 4.0, age=.2)
    # obere Untersicht fällt zum Glas hin 24 cm
    y0, y1, a = 17.42, DU + .02, .09
    flaeche(g, 'MSoffit', -X + a, X - a, GZ - .15, Z - a, y0, False, 2.25, y1)
    flaeche(g, 'MSoffit', -X + a, X - a, -Z + a, -GN + .15, y1, False, 2.25, y0)
    flaeche(g, 'MSoffit', -X + a, -GX + .15, -GN, GZ, y1, False, 2.25, y0, 'z')
    flaeche(g, 'MSoffit', GX - .15, X - a, -GN, GZ, y0, False, 2.25, y1, 'z')
    rahmenloch(g, 'MSoffit', (-X + a, X - a, -Z + a, Z - a), (-EX, EX, -EN, EZ), BU + .02, False, 1.5)
    if lmlib.GROB:
        return
    for k in range(44):                                 # Süden
        x = -48.375 + 2.25 * k
        leuchte(g, x, 34.1, 17.50)
        if abs(x - .4) < 48.6:
            leuchte(g, x + .67, 33.7, BU + .02)
    for k in range(34):                                 # Norden: weiter gesetzt, unten nur jede zweite
        x = 50.85 - 3.0 * k
        if x > -50.9:
            leuchte(g, x, -35.54, 17.545, .15)
        if k % 2 and abs(x - .3) < 50:
            leuchte(g, x + .3, -35.48, BU + .02, .19)
    for s in (-1, 1):
        for k in range(23):
            leuchte(g, s * 50.95, -32.45 + 2.95 * k, 17.545, .15)
        for k in range(11):
            leuchte(g, s * 47.7, STUETZEN[k] + 3.0, BU + .02, .19)


# ---------------------------------------------------------------- Glasfassade der Obergeschosse
def glasfeld(g, w, s0, s1, m0, seite, tueren=()):
    """Pfosten bei m0 + 1,5 k zwischen s0 und s1"""
    P = [m0 + 1.5 * k for k in range(80) if s0 + .3 < m0 + 1.5 * k < s1 - .3]
    if lmlib.GROB:
        g.rect(w, s0, s1, BO - .02, GO, .02, 'MGlasFern', uvo=(-m0, -BO), age=0, ash=seite / 4 + .05)
        g.rect(w, s0, s1, GO, 17.62, -.05, 'MFuge', **N0)
        return
    K = [s0] + P + [s1]
    for i, (a, b) in enumerate(zip(K[:-1], K[1:])):
        a, b = a + (.05 if i == 0 else .07), b - (.05 if i == len(K) - 2 else .07)
        for y0, y1, art in FELDER:
            if art == 'p':
                g.rect(w, a, b, y0, y1, .012, 'MPurpur', **N0)
            else:
                g.scheibe_klar(w, a, b, y0, y1, .010, seite)
    for y0, y1 in RIEGEL:
        riegel(g, w, s0, s1, y0, y1)
    g.rect(w, s0, s1, 11.69, 11.73, .0, 'MFuge', **N0)
    g.rect(w, s0, s1, GO, 17.62, -.10, 'MFuge', **N0)
    for s in P:
        pfosten(g, w, s, BO, 11.695)
        pfosten(g, w, s, 11.725, GO)
    for s, q in ((s0, 1), (s1, -1)):                   # Eck- und Randpfosten
        g.box(w, min(s, s + q * .10), max(s, s + q * .10), BO, GO, -.10, .075, 'MAlu', faces='flr', **N0)
    for m in tueren:                                    # Balkontüren: breitere Rahmen in zwei Feldern
        for a, b in ((m - 1.5, m), (m, m + 1.5)):
            for p, q in ((a + .07, a + .19), (b - .19, b - .07)):
                g.box(w, p, q, BO + .03, 8.80, -.02, .055, 'MBlende', faces='flr', **N0)
            g.box(w, a + .07, b - .07, 8.68, 8.80, -.02, .055, 'MBlende', faces='ftb', **N0)
            g.box(w, a + .07, b - .07, BO + .03, BO + .22, -.02, .055, 'MBlende', faces='ft', **N0)


def wabenwand(g, w):
    """42 x 13 Felder: Betonrahmen, dahinter Fenster oder geschlossene Platten. Verteilung, Abstände und Tiefe aus dem Foto von 2018
    (Ausgleich über 27 Felder: Zeilen alle .81 m, Öffnung 1.23 x .54, Stege .27, Fenster .20 und Platten .14 hinter der Vorderkante)"""
    s0, s1, y0, y1 = GX - WABE, GX + WABE, BO, GO
    n, m = 42, 13
    b, h, hoch = (s1 - s0) / n, .81, .54
    rx, d = .134, .06                                  # halbe Stegbreite, Vorderkante
    oben = [y0 + hoch + h * j for j in range(m)]
    kante = [y0] + [v for q in oben for v in (q - hoch, q)] + [y1]
    for a, c in zip(kante[::2], kante[1::2]):
        if c - a > .005:
            g.rect(w, s0, s1, a, c, d, 'MWabe', **N0)
    for i in range(n + 1):
        a, c = s0 + i * b - (rx if i else 0), s0 + i * b + (rx if i < n else 0)
        if lmlib.FLACH:
            continue
        for q in oben:
            g.rect(w, a, c, q - hoch, q, d, 'MWabe', **N0)
        if not lmlib.GROB and 0 < i < n:               # Fugen zwischen den einzelnen Rahmen
            g.rect(w, s0 + i * b - .002, s0 + i * b + .002, y0, y1, d + .003, 'MFuge', **N0)
    if not lmlib.GROB:
        for q in oben[:-1]:
            g.rect(w, s0, s1, q + (h - hoch) / 2 - .002, q + (h - hoch) / 2 + .002, d + .003, 'MFuge', **N0)
    if lmlib.FLACH:
        g.rect(w, s0, s1, y0, y1, d - .05, 'MWabe', **N0)
    for q in (s0, s1):
        g.box(w, q - .01, q + .01, y0, y1, -.10, d, 'MWabe', faces='lr', **N0)
    g.rect(w, s0, s1, GO, 17.62, -.10, 'MFuge', **N0)
    for i in range(n):
        for j in range(m):
            z = m - j                                  # Zeile von oben, wie im Foto gezählt
            zu = j == 0 or z in ((6, 10) if i < 6 else (1, 5, 6, 9, 10))
            a = (s0 + i * b + rx, s0 + (i + 1) * b - rx, oben[j] - hoch, oben[j])
            if zu:
                t = (a[0] + .034, a[1] - .034, a[2] + .034, a[3] - .034)
                if not lmlib.GROB:
                    trichter(g, w, a + (d,), t + (d - .14,), mat='MWabe')
                g.rect(w, *t, d - .14 if not lmlib.GROB else d - .02, 'MWabe', **N0)
                if j == 0 and not lmlib.GROB:          # unterste Reihe: senkrecht gerippte Platten
                    for k in range(16):
                        q = t[0] + (k + .5) * (t[1] - t[0]) / 16
                        g.box(w, q - .017, q + .017, t[2], t[3], d - .14, d - .112, 'MWabe', faces='flr', **N0)
                continue
            t = (a[0] + .045, a[1] - .045, a[2] + .05, a[3] - .05)
            if lmlib.GROB:
                g.rect(w, *t, d - .02 if not lmlib.FLACH else d + .01, 'MGlasDunkel', **N0)
                continue
            trichter(g, w, a + (d,), t + (d - .20,), mat='MWabe')
            g.scheibe_raum(w, *t, d - .215, 0)
            r = [(t[0], t[2]), (t[0], t[3]), (t[1], t[3]), (t[1], t[2])]
            g.sweep('MBlende', r, [(0, .015), (-.025, .015), (-.025, 0)], w=w, plane='v', closed=True, base=d - .215, **N0)

def bildfeld(g, w, s0, s1, y0, y1, n, m, mat, d=.06, spalt=.005):
    """Plattenfeld; UV läuft über das ganze Feld von 0 bis 1"""
    def feld(a, b, c, e, dd):
        V, N = w.map(np.array([a, b, b, a]), np.array([c, c, e, e]), np.full(4, dd), np.tile([0, 0, 1.0], (4, 1)))
        uv = np.array([((p - s0) / (s1 - s0), (q - y0) / (y1 - y0)) for p, q in ((a, c), (b, c), (b, e), (a, e))])
        g.add(mat, V, N, uv, [(0, 1, 2), (0, 2, 3)], age=0, ash=0)
    if lmlib.GROB:
        feld(s0, s1, y0, y1, d)
        return
    g.rect(w, s0, s1, y0, y1, d - .02, 'MFuge', **N0)
    b, h = (s1 - s0) / n, (y1 - y0) / m
    z = random.Random(4)
    for i in range(n):
        for j in range(m):
            feld(s0 + i * b + spalt, s0 + (i + 1) * b - spalt, y0 + j * h + spalt, y0 + (j + 1) * h - spalt, d + z.uniform(-.003, .003))


def obergeschosse(g):
    S, W, N, O = waende(GX, GN, GZ)
    m0 = GX - 49.5
    glasfeld(g, S, 0, S.L, m0, SUED, tueren=(GX - 9, GX + 9))
    glasfeld(g, N, 0, GX - WABE, m0, NORD)
    glasfeld(g, N, GX + WABE, N.L, m0, NORD)
    wabenwand(g, N)
    zm = .99
    glasfeld(g, W, 0, GN + BILD[0], zm, WEST)
    glasfeld(g, W, GN + BILD[1], W.L, zm, WEST)
    bildfeld(g, W, GN + BILD[0], GN + BILD[1], BO, GO, 33, 14, 'MWandbild')
    glasfeld(g, O, 0, GZ - BILD[1], zm, OST)
    glasfeld(g, O, GZ - BILD[0], O.L, zm, OST)
    bildfeld(g, O, GZ - BILD[1], GZ - BILD[0], BO, GO, 20, 7, 'MFeldWeiss', spalt=.007)
    for w, a, b in ((W, GN + BILD[0], GN + BILD[1]), (O, GZ - BILD[1], GZ - BILD[0])):
        g.rect(w, a, b, GO, 17.62, -.05, 'MFuge', **N0)
    # Brüstung: nur vor Glas, an den drei geschlossenen Feldern läuft sie zur Wand zurück
    S, W, N, O = seiten(X - .22, Z - .22)
    zz, xx = Z - .22, X - .22
    H = (.70, .95)                                      # breites Band, gemessen in zwei Fotos: 7,58 bis 7,83 m
    gelaender(g, S, .0, S.L, BO, 0, H)
    ende = xx - 31.0
    gelaender(g, N, .0, ende, BO, 0, H)
    gelaender(g, N, N.L - ende, N.L, BO, 0, H)
    for q in (-1, 1):
        a, b = (q * 31.0, -zz + .06), (q * 31.0, -GN - .08)
        gelaender(g, Wand([b, a] if q < 0 else [a, b]), 0, math.dist(a, b), BO, 0, H)
        for v, d in ((BILD[0] + .3, 1), (BILD[1] - .3, -1)):
            a, b = sorted((q * (xx - .06), q * (GX + .08)))[::d]
            gelaender(g, Wand([(a, v), (b, v)]), 0, abs(a - b), BO, 0, H)
    gelaender(g, W, .09, zz + BILD[0] + .3, BO, 0, H)
    gelaender(g, W, zz + BILD[1] - .3, W.L - .09, BO, 0, H)
    gelaender(g, O, .09, zz - BILD[1] + .3, BO, 0, H)
    gelaender(g, O, zz - BILD[0] - .3, O.L - .09, BO, 0, H)
    # Stabpaare vor der Südseite (Hebezeug der Fassadenbühne)
    for x in STANGEN:
        for q in (-.185, .185):
            g.tube('MStahl', [(x + q, 6.25, Z + .12), (x + q, 12.6, Z + .12), (x + q, 18.85, Z + .12)], .020, 6, **N0)
            for a, b in ((6.02, 6.34), (18.58, 18.98)):
                g.lathe('MStahl', (x + q, Z + .12), [(.0, a), (.065, a), (.065, b), (0, b)], 10, **N0)
            if not lmlib.GROB:
                for y in (6.18, 18.78):
                    g.tube('MStahl', [(x + q, y, Z - .01), (x + q, y, Z + .12)], .022, 5, **N0)


# ---------------------------------------------------------------- Erdgeschoss
def fensterband(g, w, s0, s1, m0, lueftung=()):
    """Oberlichtband über dem Granit, Teilung 1,50 m"""
    y0, y1 = 4.57, BU
    P = [m0 + 1.5 * k for k in range(80) if s0 + .3 < m0 + 1.5 * k < s1 - .3]
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, -.02, 'MGlasDunkel', **N0)
        for s in P if not lmlib.FLACH else ():
            g.rect(w, s - .05, s + .05, y0, y1, .0, 'MAlu', **N0)
        g.rect(w, s0, s1, y0 - .02, y0 + .08, .0, 'MAlu', **N0)
        return
    for a, b in ((y0 - .02, y0 + .07), (BU - .15, BU + .02)):
        g.box(w, s0, s1, a, b, -.10, .02, 'MAlu', faces='ftb', **N0)
    K = [s0] + P + [s1]
    for s in P + [s0 + .035, s1 - .035]:
        g.box(w, s - .035, s + .035, y0 + .07, BU - .15, -.10, .015, 'MAlu', faces='flr', **N0)
    for a, b in zip(K[:-1], K[1:]):
        m = (a + b) / 2
        if any(p < m < q for p, q in lueftung):
            for i in range(11):
                y = y0 + .11 + i * .094
                g.sweep('MAlu', [(a + .035, 0), (b - .035, 0)], [(-.08, y + .06), (-.02, y), (-.02, y + .012), (-.08, y + .072)], w=w, smooth=False, **N0)
            g.rect(w, a, b, y0, BU, -.09, 'MFuge', **N0)
        else:
            g.scheibe_raum(w, a + .035, b - .035, y0 + .07, BU - .15, -.06, 2 if lueftung else 0)


def glasfront(g, w, s0, s1, teil, y0, y1, seite, tueren=(), kaempfer=(), pf=.075):
    """Schaufenster oder Foyerglas: teil = Pfostenlagen, tueren = Felder (Index) mit zweiflügeliger Tür"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, .0, 'MGlasLaden', uvo=(-s0, -y0), age=0, ash=seite / 4 + .05)
        for s in teil:
            g.rect(w, s - pf / 2, s + pf / 2, y0, y1, .02, 'MAlu', **N0)
        return
    K = [s0] + list(teil) + [s1]
    for s in teil:
        g.box(w, s - pf / 2, s + pf / 2, y0, y1, -.10, .035, 'MAlu', faces='flr', c=.006, **N0)
    for s, q in ((s0, 1), (s1, -1)):
        g.box(w, min(s, s + q * .06), max(s, s + q * .06), y0, y1, -.10, .03, 'MAlu', faces='flr', **N0)
    for a, b in ((y0, y0 + .07), (y1 - .07, y1)):
        g.box(w, s0, s1, a, b, -.10, .028, 'MAlu', faces='ftb', **N0)
    for y in kaempfer:
        g.box(w, s0, s1, y - .03, y + .03, -.10, .028, 'MAlu', faces='ftb', **N0)
    H = [y0 + .07] + [q for y in kaempfer for q in (y - .03, y + .03)] + [y1 - .07]
    for i, (a, b) in enumerate(zip(K[:-1], K[1:])):
        a, b = a + (.06 if i == 0 else pf / 2), b - (.06 if i == len(K) - 2 else pf / 2)
        for j in range(0, len(H), 2):
            if j == 0 and i in tueren:
                continue
            g.scheibe_klar(w, a, b, H[j], H[j + 1], -.02, seite)


def glastuer(g, w, a, b, y0, y1, seite, d=-.02):
    """zweiflügelige Rahmentür mit senkrechten Griffstangen"""
    m = (a + b) / 2
    for p, q in ((a, m - .006), (m + .006, b)):
        g.sweep('MAlu', [(p, y0), (p, y1), (q, y1), (q, y0)], [(0, d), (0, d + .05), (-.085, d + .05), (-.085, d)], w=w, plane='v', closed=True, **N0)
        g.scheibe_klar(w, p + .085, q - .085, y0 + .085, y1 - .085, d + .02, seite)
    for s in (m - .13, m + .13):
        x, z = w.xz(s, d + .12)
        g.tube('MStahl', [(x, y0 + .35, z), (x, y0 + 1.75, z)], .017, 6, **N0)
        for y in (.5, 1.6):
            p, q = w.xz(s, d + .05), w.xz(s, d + .12)
            g.tube('MStahl', [(p[0], y0 + y, p[1]), (q[0], y0 + y, q[1])], .010, 5, **N0)


def bronzetuer(g, w, a, b, y0, y1, d=.0):
    """Bronzetür mit fünf Reliefbändern je Flügel; die Bänder deuten Figuren nur als Höhenwechsel an"""
    if lmlib.GROB:
        g.rect(w, a, b, y0, y1, d + .03, 'MBronze', **N0)
        return
    m, z = (a + b) / 2, random.Random(int(a * 10))
    for f, (p, q) in enumerate(((a, m - .008), (m + .008, b))):
        g.box(w, p, q, y0, y1, d - .05, d + .02, 'MBronze', faces='flrt', c=.006, age=.5, ash=0)
        g.sweep('MBronze', [(p + .03, y0 + .03), (p + .03, y1 - .03), (q - .03, y1 - .03), (q - .03, y0 + .03)], [(0, d + .02), (0, d + .032), (-.045, d + .032), (-.045, d + .02)], w=w, plane='v', closed=True, age=.4, ash=0)
        vor, g.grp = g.grp, 'nah'
        h = (y1 - y0 - .3) / 5
        for i in range(5):
            y = y0 + .15 + h * i
            s = p + .14
            while s < q - .16:
                t = z.uniform(.05, .10)
                k = z.uniform(.5, .82) * h
                g.sweep('MBronze', [(s, y + .05), (s + t * .25, y + k), (s + t * .75, y + k), (s + t, y + .05)], [(0, d + .02), (-.012, d + .02 + z.uniform(.010, .024)), (-t * .3, d + .036)], w=w, plane='v', closed=True, age=z.uniform(.1, .7), ash=0)
                s += t + z.uniform(.015, .06)
        g.grp = vor
        s = m - .16 if f == 0 else m + .16
        g.box(w, s - .022, s + .022, y0 + .95, y0 + 1.35, d + .02, d + .10, 'MMessing', faces='flrtb', c=.008, **N0)


def vitrine(g, w, a, b, y0=.96, y1=1.95):
    """flacher Schaukasten aus Aluminium mit überstehendem Dach"""
    g.box(w, a, b, y0, y1, 0, .16, 'MAlu', faces='flrtb', **N0)
    g.box(w, a - .05, b + .05, y1, y1 + .09, 0, .26, 'MAlu', faces='flrtb', **N0)
    g.box(w, a - .02, b + .02, y0 - .05, y0, 0, .20, 'MAlu', faces='flrtb', **N0)
    if not lmlib.GROB:
        g.rect(w, a + .05, b - .05, y0 + .05, y1 - .05, .164, 'MVitrine', **N0)


def granit(g, w, s0, s1, y0, y1, ops=()):
    g.panel(w, s0, s1, y0, y1, list(ops), 0, 'MGranit', age=.25, ash=1)


def oeffnung(a, b, y0, y1):
    return Op((a + b) / 2, b - a, y0, y1)


def laibung(g, w, a, b, y0, y1, t=.12):
    """Granitkanten einer Öffnung"""
    if not lmlib.GROB:
        g.sweep('MGranit', [(a, y0), (a, y1), (b, y1), (b, y0)], [(0, 0), (0, -t)], w=w, plane='v', age=.25, ash=0)


def erdgeschoss(g):
    S, W, N, O = waende(EX, EN, EZ)
    G = 4.57
    fuss = [(w, 0, w.L) for w in (S, W, N, O)]
    for w, a, b in fuss:                                # Sockel bis unter das Gelände
        g.rect(w, a, b, -1.3, .02, -.01, 'MSockel', age=.6, ash=0)
    # --- Süden
    f0, f1 = EX - FOYER, EX + FOYER
    ops = [oeffnung(0, EX - 31.5, .08, 2.45)]
    granit(g, S, 0, f0, .0, G, ops)
    glasfront(g, S, 0, EX - 31.5, [EX + q for q in (-43.5, -40.5, -37.5, -34.5)], .08, 2.45, SUED)
    laibung(g, S, 0, EX - 31.5, .08, 2.45)
    fensterband(g, S, 0, f0, EX - 43.5)
    ops = [oeffnung(EX + 31.5, S.L, .08, 2.45)]
    granit(g, S, f1, S.L, .0, G, ops)
    glasfront(g, S, EX + 31.5, S.L, [EX + q for q in (34.5, 37.5, 40.5, 43.5)], .08, 2.45, SUED)
    laibung(g, S, EX + 31.5, S.L, .08, 2.45)
    fensterband(g, S, f1, S.L, EX - 43.5)
    for q in (-28.2, 25.0):
        vitrine(g, S, EX + q, EX + q + 2.6, 1.05, 1.95)
    glasfront(g, S, f0, f1, [f0 + 3 * k for k in range(1, 15)], .04, BU, SUED, tueren=(1, 4, 7, 10, 13), kaempfer=(2.42, 3.45))
    for k in (1, 4, 7, 10, 13):
        a = f0 + 3 * k + .04
        bronzetuer(g, S, a, a + 2.92, .05, 2.39)
    # --- Westen: Schaukästen, Nebentür, Gastraum
    z = lambda q: q + EN
    ops = [oeffnung(z(-1.6), z(.4), .04, 2.45), oeffnung(z(7.85), W.L, .08, 2.45)]
    granit(g, W, 0, W.L, .0, G, ops)
    for a in (-32.7, -26.6, -20.5, -14.4, -8.2):
        vitrine(g, W, z(a), z(a + 3.28))
    laibung(g, W, z(-1.6), z(.4), .04, 2.45)
    glasfront(g, W, z(-1.6), z(.4), [], .04, 2.45, WEST, tueren=(0,))
    laibung(g, W, z(7.85), W.L, .08, 2.45)
    glasfront(g, W, z(7.85), W.L, [z(q) for q in (10.2, 13.2, 16.2, 19.2, 22.2, 25.2, 27.05, 30.2)], .08, 2.45, WEST, tueren=(7,))
    fensterband(g, W, 0, W.L, (32.05 + EN) % 1.5)
    # --- Osten: gleiche Ordnung (angenommen), zehn weiße Aushangtafeln alle 3 m (Foto von 2011)
    z = lambda q: EZ - q
    ops = [oeffnung(0, z(21.75), .08, 2.45), oeffnung(z(6.9), z(4.9), .04, 2.45)]
    granit(g, O, 0, O.L, .0, G, ops)
    laibung(g, O, 0, z(21.75), .08, 2.45)
    glasfront(g, O, 0, z(21.75), [z(q) for q in (30.2, 27.05, 25.2)], .08, 2.45, OST, tueren=(1,))
    laibung(g, O, z(6.9), z(4.9), .04, 2.45)
    glasfront(g, O, z(6.9), z(4.9), [], .04, 2.45, OST, tueren=(0,))
    for k in range(10):
        a, b = z(-32.15 + 3.04 * k), z(-33.22 + 3.04 * k)
        if lmlib.FLACH:
            continue
        g.box(O, a, b, 1.55, 2.54, 0, .05, 'MAlu', faces='flrtb' if not lmlib.GROB else 'f', **N0)
        g.rect(O, a + .035, b - .035, 1.585, 2.505, .053, 'MBlende', **N0)
    fensterband(g, O, 0, O.L, .99)
    # --- Norden: Eingang im Osten (2018), niedrige Fenster alle 4,50 m und Kulissentor (2011, hinter dem Bauzaun von 2018 nicht zu sehen)
    e = lambda q: EX - q                                # x von Ost nach West
    tief = [(e(29.4), e(25.94), 1.40, 2.50)] + [(e(21.95 - 4.5 * k), e(18.48 - 4.5 * k), 1.48, 2.49) for k in range(12)]
    t0, t1, t2 = e(4.40), e(-4.69), 2.97
    # in zwei Lagen, weil granit() übereinanderliegende Öffnungen nicht schneidet
    granit(g, N, 0, N.L, .0, t2, [oeffnung(e(40.7), e(31.53), .04, 2.58)] + [oeffnung(*q) for q in tief])
    granit(g, N, 0, N.L, t2, G, [oeffnung(t0, t1, t2, G)])
    laibung(g, N, e(40.7), e(31.53), .04, 2.58)
    glasfront(g, N, e(40.7), e(31.53), [e(37.67), e(36.0), e(33.2), e(32.48)], .04, 2.58, NORD, tueren=(2,))
    for a, b, y0, y1 in tief:
        if lmlib.GROB:
            g.rect(N, a, b, y0, y1, .01, 'MGlasDunkel', **N0)
            continue
        laibung(g, N, a, b, y0, y1, .14)
        g.box(N, a - .02, b + .02, y0 - .03, y0, -.14, .03, 'MAlu', faces='ftblr', **N0)
        R = [(a, y0), (a, y1), (b, y1), (b, y0)]
        g.sweep('MAlu', R, [(0, -.085), (-.05, -.085), (-.05, -.14)], w=N, plane='v', closed=True, **N0)
        T = [a + .05 + (b - a - .1) * k / 3 for k in range(4)]
        for q in T[1:-1]:
            g.box(N, q - .03, q + .03, y0 + .05, y1 - .05, -.14, -.085, 'MAlu', faces='flr', **N0)
        for q0, q1 in zip(T[:-1], T[1:]):
            g.scheibe_raum(N, q0, q1, y0 + .05, y1 - .05, -.125, 2)
    # Kulissentor: zwei weiße Schiebetafeln unter der Balkonplatte, davor die Laufschiene
    m = (t0 + t1) / 2
    for a, b in ((t0, m - .03), (m + .03, t1)):
        g.box(N, a, b, t2, BU, -.12, -.04, 'MBlende', faces='fblr' if not lmlib.GROB else 'f', **N0)
        for k in range(1, 4) if not lmlib.GROB else ():
            q = a + (b - a) * k / 4
            g.rect(N, q - .003, q + .003, t2, BU, -.037, 'MFuge', **N0)
    g.rect(N, t0, t1, t2, BU, -.14, 'MFuge', **N0)
    if not lmlib.GROB:
        g.sweep('MGranit', [(t0, BU), (t0, t2), (t1, t2), (t1, BU)][::-1], [(0, 0), (0, -.14)], w=N, plane='v', age=.25, ash=0)
        g.box(N, e(7.87), e(-8.13), 2.99, 3.07, .0, .07, 'MStahl', faces='ftblr', **N0)
        for q in (e(31.48), e(22.46)):                  # Dehnfugen
            g.rect(N, q - .008, q + .008, .0, G, .003, 'MFuge', **N0)
    fensterband(g, N, 0, t0, EX - 43.5, lueftung=((e(28.5), e(22.47)),))
    fensterband(g, N, t1, N.L, (EX - 43.5) % 1.5, lueftung=((-2, -1),))
    if not lmlib.GROB:
        S_, W_, N_, O_ = S, W, N, O
        z = lambda q: q + EN
        glastuer(g, W_, z(-1.6) + .06, z(.4) - .06, .11, 2.38, WEST)
        glastuer(g, W_, z(27.05) + .04, z(30.2) - .04, .15, 2.38, WEST)
        z = lambda q: EZ - q
        glastuer(g, O_, z(30.2) + .04, z(27.05) - .04, .15, 2.38, OST)
        glastuer(g, O_, z(6.9) + .06, z(4.9) - .06, .11, 2.38, OST)
        glastuer(g, N_, e(36.0) + .04, e(33.2) - .04, .11, 2.36, NORD)
    # --- Stützen der Arkaden
    for q in (-1, 1):
        for z0 in STUETZEN:
            x0, x1 = sorted((q * 49.86, q * 49.30))
            c = .02
            P = [(x0 + c, z0 + .34), (x1 - c, z0 + .34), (x1, z0 + .34 - c), (x1, z0 - .34 + c), (x1 - c, z0 - .34), (x0 + c, z0 - .34), (x0, z0 - .34 + c), (x0, z0 + .34 - c)]
            if lmlib.GROB:
                P = [(x0, z0 + .34), (x1, z0 + .34), (x1, z0 - .34), (x0, z0 - .34)]
            g.sweep('MStuetze', P, [(0, y) for y in (-.5, .05, 1.5, 3.0, 4.5, BU + .03)], closed=True, smooth=False, age=.2, ash=0)
    # --- Belag unter der Balkonplatte
    # im Süden schließt der Vorplatz an (kp_platz.py, zwischen x = -50,35 und 50,05), dort bleiben nur die Ecken
    pflaster(g, -X, -EX + .02, -Z, EZ, hoehe)
    pflaster(g, EX - .02, X, -Z, EZ, hoehe)
    pflaster(g, -X, -50.35, EZ, Z, hoehe)
    pflaster(g, 50.05, X, EZ, Z, hoehe)
    pflaster(g, -EX, EX, -Z, -EN + .02, hoehe)
    if not lmlib.GROB:                                  # dunkler Streifen innen vor den Stützen (Fotos vom Osten, 2015)
        for x0, x1 in ((-49.02, -48.67), (48.67, 49.02)):
            pflaster(g, x0, x1, -Z, EZ, hoehe, heb=.036, mat='MSockel')


# ---------------------------------------------------------------- Dach und Saalkörper
TR = dict(NO=(13.7, -24.6), NW=(-13.4, -24.6), W=(-28.95, 2.3), SW=(-19.0, 21.6), SO=(19.0, 21.6), O=(29.3, 2.3))
FU = dict(NO=(13.7, -27.0), NW=(-13.4, -27.0), W=(-31.9, 2.6), SW=(-20.6, 24.2), SO=(20.6, 24.2), O=(32.2, 2.6))
ZAEHNE = (('O', 'NO', 10), ('NO', 'NW', 12), ('NW', 'W', 10), ('W', 'SW', 7), ('SW', 'SO', 13), ('SO', 'O', 7))      # gegen den Uhrzeiger von oben


def dachhoehe(z):
    return 28.4 - .2105 * abs(z - 2.3)


def saaldach(g):
    a, b = .27, .30
    traufe = []
    for p, q, n in ZAEHNE:
        E0, E1, F0, F1 = (np.array(t, float) for t in (TR[p], TR[q], FU[p], FU[q]))
        t = (E1 - E0) / np.linalg.norm(E1 - E0)
        aus = np.array([t[1], -t[0]])
        if aus @ (E0 + E1 - [0, 4.6]) < 0:
            aus = -aus
        k = 2 * n
        E, F = [], []
        for i in range(k + 1):
            u, v = i / k, (0 if i in (0, k) else 1)
            e = E0 + (E1 - E0) * u + aus * (a if i % 2 else -a) * v
            f = F0 + (F1 - F0) * u + aus * (-b if i % 2 else b) * v
            E.append((e[0], dachhoehe(e[1]), e[1]))
            F.append((f[0], DACH - .05, f[1]))
        L = np.linalg.norm(E1 - E0) / k
        for i in range(k):
            # Faltkante läuft vom vorspringenden Traufpunkt zum vorspringenden Fußpunkt
            D = [(E[i], F[i], E[i + 1]), (F[i], F[i + 1], E[i + 1])] if i % 2 == 0 else [(E[i], F[i], F[i + 1]), (E[i], F[i + 1], E[i + 1])]
            for d in D:
                P = np.array(d, float)
                nn = np.cross(P[1] - P[0], P[2] - P[0])
                nn /= np.linalg.norm(nn)
                if nn[0] * aus[0] + nn[2] * aus[1] < 0:
                    nn = -nn
                uv = [(i * L + np.dot(q[[0, 2]] - [E[i][0], E[i][2]], t), q[1]) for q in P]
                m = 1 if lmlib.GROB else 3              # Zwischenpunkte für die gebackene Verdeckung
                for x in range(m):
                    for y in range(m - x):
                        def pt(r, s):
                            return P[0] + (P[1] - P[0]) * r / m + (P[2] - P[0]) * s / m
                        def ut(r, s):
                            return np.array(uv[0]) + (np.array(uv[1]) - uv[0]) * r / m + (np.array(uv[2]) - uv[0]) * s / m
                        tri = [((x, y), (x + 1, y), (x, y + 1))] + ([((x + 1, y), (x + 1, y + 1), (x, y + 1))] if y < m - x - 1 else [])
                        for r in tri:
                            g.add('MKupferWand', [pt(*c) for c in r], np.tile(nn, (3, 1)), [ut(*c) for c in r], [(0, 1, 2)], age=.55, ash=1)
        traufe += E[:-1]
    # Dachflächen: vier Felder um die Mitte, Stehfalze laufen schräg vom Mittelgrat nach außen
    T = traufe + [traufe[0]]
    for sx in (-1, 1):
        for sz in (-1, 1):
            P = _viertel(T, sx, sz)
            w = math.radians(21 if sz < 0 else 15)
            r = np.array([sx * math.cos(w), sz * math.sin(w)])          # Falzrichtung im Grundriss
            quer = np.array([-r[1], r[0]])
            uv = [(float(np.dot((x, z - 2.3), quer)), float(np.dot((x, z - 2.3), r))) for x, y, z in P]
            n = np.array([0, 1.0, sz * .2105])
            g.poly('MKupferDach', P, uv=np.array(uv), n=n / np.linalg.norm(n), age=.45, ash=0)
            if lmlib.GROB:
                continue
            U = [q[0] for q in uv]
            k = math.ceil(min(U) / 2.2)
            while k * 2.2 < max(U):                     # kräftige Leisten im Takt der Falten
                schnitt = []
                for (u0, v0), (u1, v1) in zip(uv, uv[1:] + uv[:1]):
                    if (u0 - k * 2.2) * (u1 - k * 2.2) < 0:
                        t = (k * 2.2 - u0) / (u1 - u0)
                        schnitt.append(v0 + (v1 - v0) * t)
                if len(schnitt) >= 2:
                    Q = []
                    for v in np.linspace(min(schnitt), max(schnitt), 4):
                        x, z = quer * k * 2.2 + r * v
                        Q.append((x, dachhoehe(z + 2.3) + .03, z + 2.3))
                    g.tube('MKupferDach', Q, .045, 4, age=.8, ash=0)
                k += 1
    if not lmlib.FLACH:
        g.tube('MKupferKante', [(p[0], p[1] + .01, p[2]) for p in T], .065, 5, **N0)
        g.tube('MKupferKante', [(TR['W'][0], 28.42, 2.3), (0, 28.42, 2.3), (TR['O'][0], 28.42, 2.3)], .08, 6, **N0)
        g.tube('MKupferKante', [(0, dachhoehe(z) + .02, z) for z in (-24.7, -11, 2.3, 12, 21.6)], .07, 6, **N0)


def _viertel(T, sx, sz):
    """Traufpunkte eines Viertels einschließlich der Schnitte mit Mittelgrat (x = 0) und First (z = 2,3)"""
    out = [(x, dachhoehe(z), z) for x, y, z in T[:-1]]

    def halb(P, f):
        R = []
        for p, q in zip(P, P[1:] + P[:1]):
            a, b = f(p), f(q)
            if a >= 0:
                R.append(p)
            if a * b < 0:
                t = a / (a - b)
                c = tuple(p[i] + (q[i] - p[i]) * t for i in range(3))
                R.append((c[0], dachhoehe(c[2]), c[2]))
        return R
    out = halb(halb(out, lambda p: sx * p[0]), lambda p: sz * (p[2] - 2.3))
    rein = [out[0]]
    for p in out[1:]:
        if math.dist(p, rein[-1]) > 1e-4:
            rein.append(p)
    return rein


def dach(g):
    a = .36
    rahmenloch(g, 'MBitumen', (-X + a, X - a, -Z + a, Z - a), (-12.0, 12.0, -24.0, 21.0), DACH, True, 4.0, age=.4)
    saaldach(g)
    # Aufbauten: Lichtkuppeln, Lüfter, Kanäle (Lage nach dem Luftbild, Größe geschätzt)
    z = random.Random(11)
    for x, q in ((-44, -28), (-38, -30), (-24, -31), (22, -30.5), (30, -27), (38, -24), (43, -31), (44, -8), (45, 12), (40, 27), (28, 30), (-30, 30), (-41, 22), (-45, 4), (-44, -12)):
        b, t, h = z.uniform(.5, 1.0), z.uniform(.4, .8), z.uniform(.35, .9)
        quader(g, 'MAlu' if z.random() < .6 else 'MBitumen', x - b, x + b, q - t, q + t, DACH, DACH + h)
    for x, q in ((36, -14), (36, -10), (-36, -16), (-37, 14)):
        g.lathe('MAlu', (x, q), [(.32, DACH), (.32, DACH + .7), (.48, DACH + .75), (.44, DACH + .95), (0, DACH + 1.0)], 12, **N0)
    quader(g, 'MAlu', 33.0, 42.0, -20.0, -19.2, DACH + .25, DACH + 1.05, unten=True)


# ---------------------------------------------------------------- Innenräume
def vorhang(g, w, s, br, y0, y1, d, z):
    n = 6
    P = [(s - br / 2 + br * i / n, d + (.018 if i % 2 else -.018) * z.uniform(.3, 1.2)) for i in range(n + 1)]
    g.sweep('MVorhang', P, [(0, y0), (0, y1)], w=w, smooth=False, **N0)


def boden_loch(g, mat, x0, x1, z0, z1, y, oben, loecher, weite=2.0):
    """Feld mit Treppenlöchern (alle in derselben Tiefe TREPPE[2:])"""
    a, b = TREPPE[2:]
    flaeche(g, mat, x0, x1, z0, a, y, oben, weite)
    flaeche(g, mat, x0, x1, b, z1, y, oben, weite)
    u = x0
    for p, q in sorted(loecher):
        flaeche(g, mat, u, p, a, b, y, oben, weite)
        u = q
    flaeche(g, mat, u, x1, a, b, y, oben, weite)


def innen(g):
    z = random.Random(7)
    IX, IZ, IN = 50.25, 32.8, 34.7
    k0, k1, k2, k3 = KERN
    loch = [(-TREPPE[1], -TREPPE[0]), (TREPPE[0], TREPPE[1])]
    for boden, decke, mb, mk in ((B1, D1, 'IStein', 'IHolz'), (B2, D2, 'ITeppich', 'IWand')):
        oben = boden == B2
        boden_loch(g, mb, -IX, IX, k3, IZ, boden, True, loch)
        if oben:
            flaeche(g, 'IDecke', -IX, IX, k3, IZ, decke, False, 2.0)
        else:
            boden_loch(g, 'IDecke', -IX, IX, k3, IZ, decke, False, loch)
        for q in (-1, 1):
            a, b = sorted((q * IX, q * k1))
            flaeche(g, mb, a, b, -IN, k3, boden, True, 2.0)
            flaeche(g, 'IDecke', a, b, -IN, k3, decke, False, 2.0)
        # Saalkörper, Rückseiten der geschlossenen Felder
        for w in (Wand([(k0, k3), (k1, k3)]), Wand([(k0, -IN), (k0, k3)]), Wand([(k1, k3), (k1, -IN)])):
            for i in range(max(1, int(w.L / 3))):
                a, b = w.L * i / int(w.L / 3), w.L * (i + 1) / int(w.L / 3)
                g.rect(w, a, b, boden, decke, 0, mk, dy=1.5, **N0)
        for w in (Wand([(-IX, BILD[1]), (-IX, BILD[0])]), Wand([(IX, BILD[0]), (IX, BILD[1])])):
            g.rect(w, 0, w.L, boden, decke, 0, 'IWand', dy=1.5, **N0)
        # Stützen und Deckenraster
        for x in STANGEN:
            rundstuetze(g, x, 29.0 if abs(x) < 49 else 30.0, .30, boden, decke)
        for q in (-1, 1):
            for zz in (-27, -18, -9, 0, 9, 18):
                rundstuetze(g, q * 46.3, zz, .30, boden, decke)
        for i in range(44):
            for zz in (22.4, 24.65, 26.4, 30.9):
                vierling(g, -48.4 + 2.25 * i, zz, decke)
        for q in (-1, 1):
            for i in range(6):
                for j in range(24):
                    vierling(g, q * (33.8 + 2.25 * i + (.8 if i > 4 else 0)), 19.6 - 2.25 * j, decke)
        # Vorhänge: glatte Bahnen in voller Scheibenbreite, oben hinter gut jedem zweiten Feld, unten vereinzelt (Foto 2017)
        for i, w in enumerate(waende(IX, IN, IZ)):
            for s in np.arange(1.5, w.L - .7, 1.5):
                x, zz = w.xz(s)
                if (i % 2 and BILD[0] - .5 < zz < BILD[1] + .5) or (i == NORD and abs(x) < WABE):
                    continue
                if z.random() < (.55 if oben else .20):
                    vorhang(g, w, s, 1.34, boden + .02, decke - .02, -.20, z)
    # Randleisten der Treppenlöcher
    for a, b in loch:
        for u, o in ((D0, B1), (D1, B2)):
            quader(g, 'IWand', a, b, TREPPE[2], TREPPE[3], u, o, innen=True)
        q = 1 if a > 0 else -1
        m = (TREPPE[2] + TREPPE[3]) / 2
        aussen, innen_ = (b, a) if q > 0 else (a, b)
        treppe(g, (aussen, m), (innen_, m), 2.2, .06, B1)
        treppe(g, (aussen, m), (innen_, m), 2.2, B1, B2)
        for y in (B1, B2):                              # Geländer am Loch
            R = [(a, TREPPE[2]), (b, TREPPE[2]), (b, TREPPE[3]), (a, TREPPE[3])]
            for (x0, z0), (x1, z1) in ((R[0], R[1]), (R[3], R[2])):
                g.tube('MStahl', [(x0, y + 1.0, z0), (x1, y + 1.0, z1)], .022, 6, **N0)
                for i in range(9):
                    x = x0 + (x1 - x0) * i / 8
                    g.tube('MStahl', [(x, y, z0), (x, y + 1.0, z0)], .014, 5, **N0)
    # Bibliothek im zweiten Obergeschoss: Regale quer zur Fassade, Lesetische am Fenster
    for i in range(-24, 25):
        x = i * 1.9
        if abs(x) > 47:
            continue
        for y, m in ((B2, 'IRegal'),):
            quader(g, m, x - .24, x + .24, 21.6, 25.9, y, y + (1.55 if i % 5 else 2.05))
    for q in (-1, 1):
        for j in range(9):
            zz = -30 + j * 5.2
            quader(g, 'IRegal', q * 40 - 3.4, q * 40 + 3.4, zz - .24, zz + .24, B2, B2 + 1.85)
    for x in np.arange(-45, 46, 4.5):
        if TREPPE[0] - 1 < abs(x) < TREPPE[1] + 1:
            continue
        quader(g, 'IWand', x - .9, x + .9, 30.6, 31.4, B2 + .70, B2 + .74, unten=True)
        for s in (-.8, .8):
            quader(g, 'MStahl', x + s - .03, x + s + .03, 30.7, 31.3, B2, B2 + .70, oben=False)
    # Foyer im ersten Obergeschoss: Bänke
    for x in np.arange(-40.5, 41, 9.0):
        quader(g, 'IRot', x - 1.0, x + 1.0, 30.7, 31.3, B1 + .12, B1 + .44, unten=True)
    foyer(g, z)
    laeden(g, z)
    windfaenge(g)


def foyer(g, z):
    F, y, h = FOYER, .06, 15.0
    loch = [(-TREPPE[1], -TREPPE[0]), (TREPPE[0], TREPPE[1])]
    flaeche(g, 'IStein', -F, F, h, EZ - .1, y, True, 1.5)
    boden_loch(g, 'IDecke', -F, F, h, EZ - .1, D0, False, loch, 1.5)
    for w in (Wand([(-F, h), (F, h)]), Wand([(-F, EZ - .1), (-F, h)]), Wand([(F, h), (F, EZ - .1)])):
        n = int(w.L / 2.5)
        for i in range(n):
            g.rect(w, w.L * i / n, w.L * (i + 1) / n, y, D0, 0, 'IHolz' if w.L > 30 else 'IWand', dy=1.4, **N0)
    for x in (-22.5 + .5, -13.5, -4.5, 4.5, 13.5, 22.5 - .5):
        for zz in (30.4, 22.0):
            rundstuetze(g, x, zz, .32, y, D0)
    for i in range(20):
        for zz in (16.6, 18.9, 21.1, 23.4, 25.6, 31.4):
            vierling(g, -21.4 + 2.25 * i, zz, D0)
    # Kassentresen und Saaltüren
    quader(g, 'IWand', -7.5, 7.5, 18.2, 19.0, y, y + 1.08)
    quader(g, 'ILicht', -7.2, 7.2, 19.0, 19.03, y + .25, y + .85, oben=False)
    for x in (-18.0, -11.5, 11.5, 18.0):
        w = Wand([(x - 1.0, h + .04), (x + 1.0, h + .04)])
        g.box(w, 0, 2.0, y, 2.4, 0, .05, 'IRot', faces='flrt', **N0)
        g.box(w, .985, 1.015, y, 2.4, .05, .055, 'MFuge', faces='f', **N0)
    for x in (-19.5, -10.5, 0.0, 10.5, 19.5):           # Plakatständer und Bänke
        quader(g, 'IRot', x - .9, x + .9, 26.0, 26.5, y + .12, y + .44, unten=True)


def laeden(g, z):
    """Gastraum im Südwesten, Laden im Südosten"""
    for q, tief in ((-1, 7.6), (1, 21.0)):
        x0, x1 = sorted((q * (EX - .12), q * 32.0))
        zz0, zz1, y, d = tief, EZ - .12, .10, 4.45
        flaeche(g, 'IStein' if q > 0 else 'IParkett', x0, x1, zz0, zz1, y, True, 1.5)
        flaeche(g, 'IDecke', x0, x1, zz0, zz1, d, False, 1.5)
        hin = Wand([(x0, zz0), (x1, zz0)])
        lang = Wand([(32.0, zz1), (32.0, zz0)]) if q > 0 else Wand([(-32.0, zz0), (-32.0, zz1)])
        for w, m in ((hin, 'IRot' if q < 0 else 'IWand'), (lang, 'IWand')):
            n = max(1, int(w.L / 2.5))
            for i in range(n):
                g.rect(w, w.L * i / n, w.L * (i + 1) / n, y, d, 0, m, dy=1.4, **N0)
        # Wandstück zwischen Schaufensterkante und Decke von innen
        for w in (Wand([(x1, zz1), (x0, zz1)]), Wand([(q * (EX - .12), zz0), (q * (EX - .12), zz1)] if q < 0 else [(q * (EX - .12), zz1), (q * (EX - .12), zz0)])):
            g.rect(w, 0, w.L, 2.45, d, 0, 'IWand', **N0)
        for x in np.arange(x0 + 1.6, x1 - .5, 2.25):
            for zz in np.arange(zz0 + 1.6, zz1 - .5, 2.25):
                vierling(g, x, zz, d, .10, .30)
        vor, g.grp = g.grp, 'nah'
        if q < 0:
            quader(g, 'IHolz', -34.4, -33.6, 12.0, 24.0, y, y + 1.12)
            quader(g, 'IRegal', -32.4, -32.1, 12.0, 24.0, y + .9, y + 2.5)
            for i in range(4):
                for j in range(8):
                    x, zz = -43.6 + i * 2.35 + z.uniform(-.2, .2), 11.2 + j * 2.65 + z.uniform(-.2, .2)
                    if zz > 27 and x < -41 or x > -35.2:
                        continue
                    tisch(g, x, zz, y, z)
        else:
            for i in range(3):
                for j in range(3):
                    quader(g, 'IRegal', 34.4 + i * 3.4, 36.4 + i * 3.4, 22.6 + j * 3.0, 23.1 + j * 3.0, y, y + 1.45)
        g.grp = vor


def windfaenge(g):
    """kleine Räume hinter den Nebeneingängen, sonst blickte man durch die Türen ins Freie"""
    y, d = .06, 3.0
    for x0, x1, z0, z1, offen in ((30.6, 41.8, -EN + .1, -26.0, NORD), (-EX + .1, -41.0, -2.7, 1.5, WEST), (41.0, EX - .1, 3.8, 8.0, OST)):
        flaeche(g, 'IStein', x0, x1, z0, z1, y, True, 1.5)
        flaeche(g, 'IDecke', x0, x1, z0, z1, d, False, 1.5)
        R = {NORD: Wand([(x1, z0), (x0, z0)]), WEST: Wand([(x0, z0), (x0, z1)]), SUED: Wand([(x0, z1), (x1, z1)]), OST: Wand([(x1, z1), (x1, z0)])}
        for k, w in R.items():
            if k != offen:                              # Wand von innen: Laufrichtung umkehren
                q = Wand([tuple(w.p[1]), tuple(w.p[0])])
                g.rect(q, 0, q.L, y, d, 0, 'IRot' if (k + 2) % 4 == offen else 'IWand', dy=1.5, **N0)
        for i in range(max(1, int((x1 - x0) / 2.2))):
            for j in range(max(1, int((z1 - z0) / 2.2))):
                vierling(g, x0 + 1.1 + 2.2 * i, z0 + 1.1 + 2.2 * j, d, .10, .30)


def tisch(g, x, zz, y, z):
    g.lathe('IHolz', (x, zz), [(.40, y + .72), (.40, y + .75), (0, y + .752)], 14, **N0)
    g.lathe('MStahl', (x, zz), [(.24, y), (.23, y + .02), (.03, y + .04), (.03, y + .72)], 8, **N0)
    for w in range(3):
        a = z.uniform(0, .6) + w * 2.1
        p, q = x + .72 * math.cos(a), zz + .72 * math.sin(a)
        quader(g, 'IRot', p - .21, p + .21, q - .21, q + .21, y + .43, y + .47, unten=True)
        r, s = p + .20 * math.cos(a), q + .20 * math.sin(a)
        t = Wand([(r - .20 * math.sin(a), s + .20 * math.cos(a)), (r + .20 * math.sin(a), s - .20 * math.cos(a))])
        g.box(t, 0, .40, y + .62, y + .88, -.015, .015, 'IRot', faces='flrt', **N0)
        g.rect(Wand([(r + .20 * math.sin(a), s - .20 * math.cos(a)), (r - .20 * math.sin(a), s + .20 * math.cos(a))]), 0, .40, y + .62, y + .88, .015, 'IRot', **N0)
        for u, v in ((-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)):
            g.tube('MStahl', [(p + u, y, q + v), (p + u, y + .43, q + v)], .011, 4, **N0)


# ---------------------------------------------------------------- Fahnenmasten
def masten(g):
    for x, z in MASTEN:
        n, m = 8, 1 if lmlib.GROB else 10
        r0, r1 = .40, .185
        for i in range(n):
            a0, a1 = (math.radians(45 * i + d) for d in (-22.5, 22.5))
            am = (a0 + a1) / 2
            H = np.linspace(-.4, MAST_H, m + 1)
            V, U = [], []
            for h in H:
                r = r0 + (r1 - r0) * max(h, 0) / MAST_H
                V.append([(x + r * math.cos(a0), h, z + r * math.sin(a0)), (x + r * math.cos(a1), h, z + r * math.sin(a1))])
                U.append([(0, h), (2 * r * math.sin(math.radians(22.5)), h)])
            N = np.tile([math.cos(am), (r0 - r1) / MAST_H, math.sin(am)], (m + 1, 2, 1))
            g.grid('MMast', np.array(V), N, np.array(U), age=.35, ash=0)
        g.lathe('MFuge', (x, z), [(r1 + .01, MAST_H - .02), (r1 + .01, MAST_H + .06), (0, MAST_H + .10)], 8, a0=22.5, a1=382.5, **N0)
        if lmlib.GROB:
            continue
        g.lathe('MBlende', (x, z), [(.407, -.4), (.405, .30)], 8, a0=22.5, a1=382.5, age=.5, ash=0)
        w = Wand([(x - .13, z + .37), (x + .13, z + .37)])
        g.box(w, 0, .26, 4.35, 4.85, -.06, .12, 'MBlende', faces='flrtb', c=.01, **N0)
        g.tube('MStahl', [(x, 4.8, z + .43), (x, 16, z + .33), (x, MAST_H - .3, z + .22)], .012, 5, **N0)


def kollision(g):
    g.kol(rund(EX, EN, EZ), -1.0, BU)
    g.kol(ring(X, Z), BU, DO)
    g.boden(ring(X, Z)[::-1], BU)
    g.kol([FU[k] for k in ('NO', 'NW', 'W', 'SW', 'SO', 'O')], DACH - .5, 26.0)
    for q in (-1, 1):
        for z in STUETZEN:
            g.kol([(q * 49.58 + a, z + b) for a, b in ((-.28, .34), (.28, .34), (.28, -.34), (-.28, -.34))], -.5, BU)
    for x, z in MASTEN:
        g.kol([(x + a, z + b) for a, b in ((-.36, .36), (.36, .36), (.36, -.36), (-.36, -.36))], -.5, 8.0)


def bau():
    g = Geo()
    baender(g)
    obergeschosse(g)
    erdgeschoss(g)
    dach(g)
    masten(g)
    if not lmlib.GROB:
        innen(g)
        kollision(g)
    return g


def strahler():
    """Lampen für das gebackene Licht: Räume dicht unter der Decke, Untersicht der Balkonplatte mit nach unten gerückten Punkten"""
    L = []
    for d in (D1, D2):
        for x in np.arange(-47.0, 47.1, 5.875):
            L += [((float(x), d - 1.1, zz), 60.0) for zz in (23.6, 30.4)]
        for q in (-1, 1):
            for zz in np.arange(-31.0, 18.1, 6.125):
                L += [((q * x, d - 1.1, float(zz)), 60.0) for x in (36.0, 43.5)]
    for x in np.arange(-19.5, 19.6, 6.5):
        L += [((float(x), D0 - 1.1, zz), 70.0) for zz in (18.0, 24.4, 31.0)]
    for q, zz0 in ((-1, 11.0), (1, 24.0)):
        for zz in np.arange(zz0, 32.0, 5.0):
            L += [((q * x, 3.6, float(zz)), 45.0) for x in (35.5, 41.5)]
    for q in (-1, 1):
        for x in np.arange(-45.0, 45.1, 6.0):
            L.append(((float(x), 4.6, 34.4 if q > 0 else -35.4), 22.0))
        for zz in STUETZEN[:-1]:
            L.append(((q * 47.7, 4.6, zz + 3.0), 26.0))
        L.append(((q * 43.0, 2.3, -.6 if q < 0 else 5.9), 12.0))
        L.append(((36.2 + q * 2.7, 2.3, -30.5), 14.0))
        for x in np.arange(-45.0, 45.1, 9.0):           # Streulicht auf der oberen Untersicht
            L.append(((float(x), 15.9, 34.9 if q > 0 else -35.5), 9.0))
    return L
