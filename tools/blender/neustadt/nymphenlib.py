"""Die beiden Nymphenbrunnen am Neustädter Markt mit den Sitzstufen aus Granit, die Randplatz und tieferen Mittelplatz trennen.

Örtliches Kreuz: Beckenmitte in Höhe des Mittelplatzes, x nach rechts, +z zum Betrachter; der westliche Brunnen schaut nach Süden, der östliche
nach Westen. Belegt: Lage, Drehung, Umriss und Verlauf der Sitzstufen aus dem Luftbild (20 cm), Wandprofil, Randwulst, Sockel, Plattenstufe,
Trinkhahn und Bügel aus sechs Fotos von 2011 bis 2022. Angenommen: Beckentiefe, Rückwand, Wasserstand.
"""
from brunnenlib import kreis, k, N0
import math
import numpy as np
from lmlib import *
import lmlib

BE, PL, GH = 'NstBrunnen', 'NstPlatteDunkel', 'NstGranitHell'
STUFE, RAND, BLOCK, SPIEGEL = .09, 1.01, 1.20, .80        # Oberkanten über dem Mittelplatz
ZS, FIG = -.42, 1.12                                      # Mitte des Figurensockels, Maßstab der Gruppe
BR, HB = .74, .42                                         # Sitzstufen: Breite und Höhe über dem Mittelplatz
WEST = dict(x=789.75, z=-868.75, y=-.56, yaw=10.2, bank=(((782.75, -866.2), (784.62, -868.95), (787.45, -869.45)), ((792.35, -870.30), (794.25, -870.35), (795.55, -872.45))))
OST = dict(x=815.25, z=-851.55, y=-.63, yaw=-80.7, bank=(((815.75, -854.05), (816.05, -855.35), (817.25, -857.45)), ((816.95, -848.95), (816.65, -847.35), (815.55, -845.05))))
PROFIL = [(0, -.30), (0, .40), (-.012, .425), (-.045, .435), (-.055, .465), (-.075, .485), (-.105, .56), (-.125, .66), (-.125, .735), (-.105, .785), (-.06, .815),
          (-.035, .82), (-.035, .84), (.005, .855), (.030, .89), (.034, .935), (.012, .98), (-.04, 1.005), (-.10, RAND)]
INNEN = [(-.10, RAND), (-.34, RAND), (-.40, .995), (-.435, .955), (-.44, .90), (-.42, .86), (-.42, .25)]


def umriss(ein=0.0, n=14):
    """Beckenrand im Grundriss: gerade Seiten, vorn ein flacher Bogen; ein rückt nach innen"""
    vorn, eck, b0, b1, hin = 1.62 - ein, .92 - ein * .8, 2.36 - ein, 2.62 - ein, -1.52 + ein
    a = [(b1 * math.sin(t), eck + (vorn - eck) * (math.cos(t) - math.cos(1.25)) / (1 - math.cos(1.25))) for t in np.linspace(-1.25, 1.25, n if not lmlib.GROB else 7)]
    q = b1 / (b1 * math.sin(1.25))
    a = [(x * q, z) for x, z in a]
    return [(b0, hin), (-b0, hin)] + a


def stufe_():
    return [(2.75, -1.1), (-2.75, -1.1)] + [(x * 1.27, z + .60 + .10 * (1 - abs(x) / 2.62)) for x, z in umriss()[2:]]


def baender(P, b):
    """linker und rechter Rand eines Streifens der halben Breite b um den Linienzug"""
    P = np.asarray(P, float)
    t = np.diff(P, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    m = [t[0]] + [(u + v) / (1 + u @ v) for u, v in zip(t[:-1], t[1:])] + [t[-1]]
    s = [np.array([-q[1], q[0]]) * b for q in m]
    return [tuple(p + q) for p, q in zip(P, s)], [tuple(p - q) for p, q in zip(P, s)]


def _aussen(P):
    """Umlauf, bei dem die Ausladung nach außen zeigt"""
    A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    return P if A < 0 else P[::-1]


def info(I, datei, notiz):
    return {"file": datei, "x": I['x'], "z": I['z'], "yaw": I['yaw'], "y": I['y'], "teilhoehe": 60.0, "zelle": 60.0, "boden": 0.0, "flut": .75, "glied": .05, "grobfig": 3000, "notes": notiz}


def ansichten(I):
    a = math.radians(I['yaw'])
    w = lambda x, y, z: (I['x'] + math.cos(a) * x + math.sin(a) * z, I['y'] + y, I['z'] - math.sin(a) * x + math.cos(a) * z)
    return {'vorn': (w(0, 1.65, 9), w(0, 1.4, 0), 45, (215, 40)), 'seite': (w(-6, 1.7, 4), w(0, 1.3, 0), 45, (215, 40))}


def becken(g):
    U = _aussen(umriss())
    g.sweep(BE, U, PROFIL, closed=True, **k(.42, 1))
    g.sweep(BE, U, INNEN, closed=True, **k(.50, 1))
    g.poly(BE, [(x, .30, z) for x, z in umriss(.40)], n=(0, 1, 0), **k(.62))
    g.poly('Becken', [(x, SPIEGEL, z) for x, z in umriss(.41)], n=(0, 1, 0), **N0)
    s = _aussen(stufe_())
    g.sweep(PL, s, [(0, -.35), (0, STUFE - .015), (-.015, STUFE)], closed=True, **k(.5, 1))
    g.poly(PL, [(x, STUFE, z) for x, z in stufe_()], n=(0, 1, 0), **k(.46))


def sockel(g):
    r = lambda a, b: _aussen([(-a, ZS - b), (a, ZS - b), (a, ZS + b), (-a, ZS + b)])
    g.sweep(BE, r(1.50, .60), [(.07, .25), (.07, .905), (.045, .93), (0, .935), (0, BLOCK - .015), (-.015, BLOCK)], closed=True, **k(.50, 1))
    g.poly(BE, [(x, BLOCK, z) for x, z in r(1.485, .585)], n=(0, 1, 0), **k(.7))


def hahn(g):
    """Trinkhahn in der Mitte der Vorderwand, zwei Volutenbügel und der Rost am Boden"""
    if lmlib.GROB:
        return
    zf = 1.62
    g.lathe('Eisen', (0, zf + .02), [(.026, .37), (.030, .39), (.030, .47), (.018, .49), (.026, .505), (0, .53)], 10, **N0)
    g.tube('Eisen', [(0, .45, zf - .02), (0, .455, zf + .07), (0, .44, zf + .10), (0, .40, zf + .11)], .013, 8, **N0)
    for s in (-1, 1):
        x = s * .40
        B = [(zf + .03, .86), (zf + .10, .80), (zf + .07, .62), (zf + .10, .42), (zf + .20, .24), (zf + .24, STUFE)]
        T = np.linspace(0, len(B) - 1, 17)
        L = [(x, float(np.interp(t, range(len(B)), [q[1] for q in B])), float(np.interp(t, range(len(B)), [q[0] for q in B]))) for t in T]
        g.tube('Eisen', L, .011, 6, **N0)
        for y0, z0, r0, d in ((.86, zf + .10, .085, 1), (.30, zf + .11, .075, -1)):                                 # eingerollte Enden
            g.tube('Eisen', [(x, y0 + r0 * (1 - .75 * t) * math.sin(d * 9.2 * t + 2.6), z0 + r0 * (1 - .75 * t) * math.cos(d * 9.2 * t + 2.6)) for t in np.linspace(0, 1, 20)], .008, 5, **N0)
        g.tube('Eisen', [(x, STUFE + .22, zf + .21), (x + s * .52, STUFE + .24, zf - .02)], .008, 5, **N0)
        g.tube('Eisen', [(x, STUFE + .02, zf + .24), (x, STUFE + .02, zf + .52)], .010, 5, **N0)
    for i in range(9):
        z = zf + .12 + .045 * i
        g.tube('Eisen', [(-.26, STUFE + .012, z), (.26, STUFE + .012, z)], .008, 4, **N0)


def strahl(g, P, breit):
    """Wasser aus dem Delphinmaul: drei dünne Stränge, die sich im Fallen fächern; P Raumpunkte, breit die Breite des Mauls"""
    P = np.asarray(P, float)
    T = np.linspace(0, len(P) - 1, 4 if lmlib.GROB else 12)
    for j, s in enumerate((0,) if lmlib.GROB else (-1, 0, 1)):
        L = [tuple(np.array([np.interp(t, range(len(P)), P[:, c]) for c in range(3)]) + np.array([s * breit * (.20 + .28 * t / T[-1]) + .012 * math.sin(3 * t + 2 * j), .008 * math.sin(5 * t + j), 0])) for t in T]
        g.tube('Strahl', L, [float(breit * (.12 + .035 * math.sin(2.3 * t + 2 * j) + .08 * t / T[-1])) for t in T], 6, **N0)
    if not lmlib.GROB:
        q = P[-1]
        g.lathe('Schleier', (q[0], q[2]), [(.24, SPIEGEL + .01), (.15, SPIEGEL + .05), (.05, SPIEGEL + .11)], 12, **N0)


def baenke(g, I):
    """Sitzstufen: Granitblöcke, abgewinkelt an das Becken anschließend; Linienzug in Weltmaß"""
    a = math.radians(I['yaw'])
    ort = lambda q: (math.cos(a) * (q[0] - I['x']) - math.sin(a) * (q[1] - I['z']), math.sin(a) * (q[0] - I['x']) + math.cos(a) * (q[1] - I['z']))
    for B in I['bank']:
        l, r = baender([ort(q) for q in B], BR / 2)
        P = _aussen([tuple(map(float, q)) for q in l + r[::-1]])
        g.sweep(GH, P, [(0, -.35), (0, HB - .02), (-.02, HB)], closed=True, **k(.34, 1))
        g.poly(GH, [(x, HB, z) for x, z in l + r[::-1]], n=(0, 1, 0), **k(.26))
        g.band(P, -.35, P, HB)
        g.boden(l + r[::-1], HB)


def kollision(g):
    U, i = _aussen(umriss()), _aussen(umriss(.42))
    g.band(U, -.30, U, RAND)
    g.band(i, .30, i, RAND)
    g.band(U, RAND, i, RAND)
    g.boden(umriss(.42), .30)
    s = _aussen(stufe_())
    g.band(s, -.35, s, STUFE)
    g.boden(stufe_(), STUFE)
    q = _aussen([(-1.5, ZS - .6), (1.5, ZS - .6), (1.5, ZS + .6), (-1.5, ZS + .6)])
    g.band(q, .25, q, BLOCK + .55)
    g.boden(q, BLOCK + .55)


def bauen(I, gruppe, wasser, breit):
    g = Geo()
    becken(g)
    sockel(g)
    hahn(g)
    g.fig(gruppe, 0, BLOCK, ZS, 0, FIG, mat='SteinRuss')
    strahl(g, wasser, breit)
    baenke(g, I)
    kollision(g)
    return g
