"""Taschenbergpalais, Westteil: Westhof mit geschwungener Rückfront, Flügel an der Sophienstraße, Westhofbau und deren Dächer."""
from taschenlib import *
from landhauslib import _r
from akademielib import schrift
from kanzleihaus import wandlaterne

INFO = {"file": "taschen_west.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 24.0, "boden": -1.4,
        "notes": "Taschenbergpalais, Westhof und Westflügel: Grundriss LoD2, Achsen aus drei gelösten Fotos, Dächer nach Luftbild."}
NF, WN, WS = W_((42.56, -.73), (57.04, -.77)), W_((57.04, -.77), (56.94, -33.68)), W_((56.94, -33.68), (56.88, -56.78))
SF, YO = W_((56.88, -56.78), (42.40, -56.73)), W_((42.40, -56.73), (42.47, -34.58))
HO, YS_, IO = W_((42.53, -13.44), (42.56, -.73)), W_((42.47, -34.58), (17.1, -34.50)), W_((17.1, -34.5), (16.1, -18.0))
ANSICHTEN = {
    'hof': ((368.5, 1.0, -201.5), (364.5, 7.5, -176), 62, (330, 45)), 'hof_n': ((370.0, .4, -194), (366, 4.0, -177), 66, (330, 45)), 'krone': ((372, 14, -203), (365, 18, -176), 40, (330, 45)),
    'foto2': ((284.0, .6, -86), (331, 7.5, -156), 50, (240, 42)), 'nordwest': ((330, 1.0, -222), (347, 8, -186), 60, (290, 42)), 'eg': ((326, .2, -170), (336, .8, -160), 66, (250, 42)),
    'sued': ((318, 4, -100), (338, 9, -136), 56, (210, 42)), 'yard': ((362.0, 14, -112), (358, 9, -146), 66, (180, 45)), 'luft': ((318, 46, -204), (352, 10, -160), 50, (270, 45)), 'luft_s': ((330, 50, -92), (356, 12, -150), 50, (200, 45)),
    'foto11': ((317.0, 23, -112), (331, 12, -170), 60, (250, 45)),
}


def westhof(g):
    w, m, r, mr = hoffront(g, 24.585, -18.0, 42.53, -18.02, -13.42, -13.44, -18.0, True)
    schrift(g, r, mr, 16.12, .56, 'Grand Hotel Taschenbergpalais', .07, 'Gold', .17)
    # Attika mit Wappen über dem Hauptgesims
    P = [(mr - 4.75, 17.40), (mr - 4.45, 17.62), (mr - 4.25, 17.95), (mr - 4.12, 18.55), (mr + 4.12, 18.55), (mr + 4.25, 17.95), (mr + 4.45, 17.62), (mr + 4.75, 17.40)]
    g.poly(CR, [_r(r, a, b, .30) for a, b in P], n=(r.n[0][0], 0, r.n[0][1]), **KP)
    g.poly(CR, [_r(r, a, b, -.05) for a, b in P[::-1]], n=(-r.n[0][0], 0, -r.n[0][1]), **KP)
    g.sweep(CR, P, [(.02, -.05), (.02, .34), (-.05, .36), (-.12, .32), (-.14, .30)], w=r, plane='v', caps=True, **KG)
    flaeche(g, r, mr - 4.20, mr - 1.0, 18.55, 18.68, -.12, .42, KG, 'flrtb')
    flaeche(g, r, mr + 1.0, mr + 4.20, 18.55, 18.68, -.12, .42, KG, 'flrtb')
    figur(g, 'ta_wappen', r, mr, 17.45, .32, .98)
    return w, m, r, mr


def hofseite(g):
    """Hofseite des Westflügels, Spiegelbild der schlichten Hauptbauseite"""
    w = HO
    X = [w.L - 1.75 - 3.07 * i for i in range(3)]
    ops = []
    for s in X + [1.70]:
        br = BR if s > 2 else .95
        for f in range(4):
            ops.append(rahmenfen(g, w, s, f, 0, br, ohren=False))
        if s > 2:
            facher(g, w, s, 0)
            for y0, y1 in ((G1, G2 - .27), (G2, G3 - .27), (G3, 15.5)):
                linien(g, w, s - 1.32, s + 1.32, y0 + .02, y1 - .14, 0)
    waende(g, w, 0, w.L, ops, 0)
    eckquader(g, w, w.L - .62, w.L, 0, ecke=(0, 1))
    for a, b in ((2.50, 2.95), (0, .60)):
        eckquader(g, w, a, b, 0)
    for x in (.45, 1.05, 2.25, 2.80):
        figur(g, 'ta_konsole', w, x, 15.95, 0, .86)
    sockelband(g, w, 0, w.L, 0)
    fallrohr(g, w, .75)


def strasse(g):
    # Front zum Taschenberg: fünf Achsen zwischen Quaderecken
    X = [a - 42.56 for a in (44.62, 47.20, 49.78, 52.34, 54.92)]
    schlicht(g, NF, 0, NF.L, X, fas=.22)
    for a, b, e in ((0, .62, (1, 0)), (NF.L - .62, NF.L, (0, 1))):
        eckquader(g, NF, a, b, 0, ecke=e)
    fallrohr(g, NF, .95)
    fallrohr(g, NF, NF.L - .95)
    wandlaterne(g, NF, NF.L - 1.3, 1.75)
    # Sophienstraße, Nordteil mit fünfzehn Achsen und Läden
    X = [1.45 + 2.115 * i for i in range(15)]
    schlicht(g, WN, 0, WN.L, X, eg='ftbbftftffftftf', fas=.19)
    eckquader(g, WN, 0, .48, 0, ecke=(1, 0))
    fallrohr(g, WN, WN.L - .02)
    # Südteil: neun Achsen ohne Feldlinien
    Y = [1.98 + 2.385 * i for i in range(9)]
    schlicht(g, WS, 0, WS.L, Y, eg='fftffftff', felder=False, fas=.22, faecher=False)
    schrift(g, WN, X[4], 2.02, .26, 'DRESDNER PORZELLAN', .02, 'Messing')
    schrift(g, WN, X[13], 1.98, .50, 'CAFE', .02, 'Messing')
    schrift(g, WS, Y[2], 1.98, .46, 'SOPHIENKELLER', .02, 'Messing')
    for s in (X[1] + 1.05, X[7] + 1.05, X[10] + 1.05, X[13] - 1.05):
        wandlaterne(g, WN, s, 1.70)
    wandlaterne(g, WS, Y[6] + 1.2, 1.70)
    # Südseite und Hofseite des jüngeren Teils
    S = [1.66 + 2.585 * i + .15 for i in range(5)]
    schlicht(g, SF, 0, SF.L, S, felder=False, fas=.22, faecher=False)
    fallrohr(g, SF, .35)
    fallrohr(g, SF, SF.L - .35)
    schlicht(g, YO, 0, YO.L, [2.0 + 2.29 * i for i in range(9)], felder=False, fas=.22, faecher=False)
    # Westhofbau: Südseite zum Lieferhof und Ostseite zum Innenhof
    schlicht(g, YS_, 0, YS_.L, [2.2 + 2.45 * i for i in range(5)], felder=False, faecher=False)
    schlicht(g, IO, 0, IO.L, [2.0 + 2.55 * i for i in range(6)], fas=.18, felder=False, faecher=False)


def gesimse(g):
    zugsimse(g, [(42.53, -13.44)] + AUSSEN[5:11] + [(17.1, -34.5), (16.1, -18.0)])


def dach(g):
    R = AUSSEN[2:11] + [(17.1, -34.5), (16.1, -18.0), (-16.9, -18.0)]     # Umriss der hohen Westteile, Südseite bis zum Innenhof verlängert
    mansarde(g, R, [2, 3, 4], auf=False)
    mansarde(g, R, [1, 5, 6, 7, 8, 9], knick=False)
    walmdach(g, [(54.40, -3.40), (54.30, -31.15), (45.12, -31.15), (45.20, -3.40)], (49.78, -7.5), (49.74, -26.9))
    verflacht(g, [(18.75, -15.10), (21.8, -15.10), (21.8, -20.55), (45.2, -20.55), (45.2, -31.0), (54.35, -31.0), (54.33, -54.20), (45.0, -54.18), (45.02, -32.1), (19.6, -31.95)])
    for b in (3.25, 6.35, 9.45, 12.55, 15.65, 18.75, 21.85, 24.95, 28.05, 31.1):
        gaube(g, WN, b, -.42)
    for s in (2.53, 5.95, 9.37, 12.79, 16.21, 19.63):
        kastengaube(g, WS, s, -.50)
    for s in (2.9, 7.0, 11.2):
        kastengaube(g, SF, s, -.50)
    for a in (3.0, 7.24, 11.5):
        gaube(g, NF, a, -.42)
    for s in (3.2, 9.0):
        gaube(g, HO, HO.L - s, -.42)
    for s in (3.5, 8.0, 12.6, 17.2):
        gaube(g, YO, s, -.42)
    for s in (3.2, 7.0, 10.8):
        gaube(g, YS_, s, -.42)
    for i in range(6):
        gaube(g, IO, 2.0 + 2.55 * i, -.42)
    r = W_((24.585, -18.0), (42.53, -18.02))
    for a in (28.6, 38.45, 40.6):                                  # neben dem Wappen
        gaube(g, r, a - 24.585, -.42)
    # Schornsteine: vier Gruppen auf dem First, zwei Blechköpfe auf dem Flachdach, vier über dem Westhof
    for b, l in ((-10.0, .95), (-13.0, .5), (-20.6, .5), (-23.4, .95)):
        kamin(g, 49.76, b, 27.4, 30.9, .50, l)
    for b in (-39.0, -46.5):
        P = [E_(50 + i * .95, b + j * .7) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        P = P if flaeche2(P) < 0 else P[::-1]
        g.sweep('Zink', P, [(0, 23.4), (0, 26.2), (.10, 26.25), (.12, 26.40), (0, 26.48), (-.3, 26.52)], closed=True, **N0)
        g.poly('Zink', [(x, 26.52, z) for x, z in P], n=(0, 1, 0), **N0)
    for a in (28.0, 33.55, 39.0):
        kamin(g, a, -21.2, 23.3, 26.4)


def kollision(g):
    ring = lambda *P: [E_(*p) for p in P]
    g.kol(ring((42.56, -.73), (57.04, -.77), (56.88, -56.78), (42.40, -56.73)), -2.2, 17.4)
    g.kol(ring((16.1, -18.0), (42.53, -18.0), (42.47, -34.58), (17.1, -34.54)), -2.2, 17.4)
    g.kol(ring((24.585, -13.42), (26.8, -14.0), (28.4, -16.3), (29.0, -18.0), (24.585, -18.0)), -2.2, 12.2)
    g.kol(ring((42.53, -13.44), (42.53, -18.0), (38.1, -18.0), (38.7, -16.3), (40.3, -14.0)), -2.2, 12.2)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(-1.3, 0), (18.0, -.45), (23.8, -.95), (28.2, -2.1)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    westhof(g)
    hofseite(g)
    strasse(g)
    gesimse(g)
    dach(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts: warmes Licht am Hofportal, schwächer die Fronten zum Zwinger"""
    q = [((E_(33.55 + e, -14.5)[0], -.9, E_(33.55 + e, -14.5)[1]), 260.0) for e in (-3.0, 3.0)]
    return q + [((E_(60.6, -b)[0], -1.0, E_(60.6, -b)[1]), 320.0) for b in (5, 12, 19, 26)]
