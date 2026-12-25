"""Gemeinsame Bauglieder des Landhauses (Stadtmuseum): Koordinaten, Fenster, Gesimse, Putzquader, Gauben, ionische Pilaster.

Eigenes Koordinatensystem: a läuft an den Langseiten von Westen nach Osten (0 = Mittelachse), b von der Gartenfront der Flügel
zum Garten (die Straßenfront liegt bei b = -18,4), y Meter über der Spielnull. Achsen und Höhen stammen aus fünf gemeinsam
gelösten Fotos, der Grundriss aus LoD2.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
import kurlaender as ku
from kurlaender import _r, ab, flaeche
from kanzleihaus import patch

OX, OZ, OY = 889.0, 60.0, 0.0
T_, G_ = np.array([.79382549, .60814562]), np.array([-.60814562, .79382549])
O_ = np.array([889.61062066 - OX, 59.30834026 - OZ])


def E_(a, b):
    p = O_ + a * T_ + b * G_
    return (float(p[0]), float(p[1]))


def h_(a, b, y):
    x, z = E_(a, b)
    return (x, y, z)


CR, GE, HF, STR = 'PutzKur', 'PutzLand', 'FensterBraun', 'Stone'
KW, KP, KG, KT = dict(age=.12, ash=0), dict(age=.17, ash=0), dict(age=.30, ash=0), dict(age=.44, ash=0)      # Wand, Gewände, Gesimse, Sockel
KS = dict(age=.80, ash=1.0)                                        # dunkler Sandsteinsockel mit Fugen
FUSS = .05
AO, AW, BS = 31.3, -31.2, -18.4                                    # Hausenden, Straßenfront
Y_G, Y_K = 8.95, 18.88                                             # Oberkante Gurtgesims, Oberkante Kranzgesims
EG, ME, OG1, OG2 = (1.50, 3.83), (5.52, 7.92), (9.86, 12.94), (14.79, 17.22)
BR = 1.34
GX = (16.85, 19.83, 22.78, 25.79, 28.77)                           # Achsen der Gartenflügel

GURT = [(-.10, 8.55), (0, 8.55), (.05, 8.58), (.07, 8.66), (.20, 8.72), (.21, 8.86), (.25, 8.89), (.25, 8.93), (0, 8.99)]
KRANZ = [(-.10, 18.10), (0, 18.10), (.07, 18.12), (.10, 18.20), (.20, 18.27), (.31, 18.29), (.33, 18.35), (.36, 18.37), (.36, 18.55), (.40, 18.58), (.44, 18.66), (.52, 18.74), (.54, 18.82), (0, 18.88)]
FRIES = [(0, 17.90), (.04, 17.92), (.05, 17.97), (0, 18.0)]


# ---------------------------------------------------------------- Fenster
def fen_l(g, w, s, yy, d, kind='rect', br=BR, rise=None, tief=.22, fas=.15, vorn=.05, raum=5, bank=True, spal=4, reihen=None, kaempfer=.56):
    """Kreuzstockfenster mit dunklem Holz und Putzrahmen, Kämpfer etwas über der Mitte"""
    y0, y1 = yy
    q = y0 + (y1 - y0) * kaempfer
    n = reihen or ((3, 2) if y1 - y0 > 2.8 else (2, 2))
    return ku.stock(g, w, s, br, y0, y1, d, kind, rise, tief=tief, fas=fas, vorn=vorn, spal=spal, reihen=n, quer=q, raum=raum, bank=bank, rahmen=.06, holz=HF, mat=CR, kp=KP)


def bogenfen(g, w, s, br, y0, y1, d, tief=.26, fas=.18, raum=5, reihen=4, kaempfer=True, glas_ab=None):
    """Rundbogenfenster mit Fächer, Kämpferholz und profilierter Archivolte; y1 = Scheitel. Rückgabe: Öffnung"""
    r = br / 2
    yk = y1 - r
    g.raum = raum
    o = Op(s, br, y0, yk, 'arch', n=18)
    g.fenster(w, o, tief, d=d, frame=[(fas, 0), (fas, .06), (fas * .66, .075), (fas * .55, .045), (.02, .045), (0, .03)], mat=CR, cols=2, rows=1, bar=.05, rahmen=.065, glas='GlasHaus', holz=HF, **KP)
    g.raum = 0
    z = d - tief + .02
    ym = y0 + (yk - y0) * .50
    for y in ((yk, ym) if kaempfer else (yk,)):
        g.box(w, o.a, o.b, y - .04, y + .04, z, z + .08, HF, faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        g.box(w, s + q * br / 4 - .013, s + q * br / 4 + .013, y0, yk, z, z + .03, HF, faces='flr', **N0)
    for i in range(1, reihen):
        y = y0 + (yk - y0) * i / reihen
        if abs(y - ym) > .06 or not kaempfer:
            g.box(w, o.a, o.b, y - .013, y + .013, z, z + .03, HF, faces='ftb', **N0)
    ri = r * .52
    g.sweep(HF, [(s + ri * math.cos(a), yk + ri * math.sin(a)) for a in np.linspace(math.pi, 0, 13)], [(.013, z), (.013, z + .032), (-.013, z + .032), (-.013, z)], w=w, plane='v', **N0)
    for a in (math.pi / 4, math.pi * .75):
        g.tube(HF, [_r(w, s + e * math.cos(a), yk + e * math.sin(a), z + .018) for e in (ri, r - .05)], .014, 4, **N0)
    g.grp = vor
    g.box(w, o.a - .02, o.b + .02, y0 - .045, y0 + .008, d - .12, d + .085, 'Zink', faces='flrtb', **N0)
    return o


def keil(g, w, s, y0, y1, bo, bu, d, vor=.09):
    """Schlussstein: Keil mit abgesetzter Mitte"""
    schlussstein(g, w, s, y0, y1, bo, bu, vor, KP['age'], CR, d)


def spiegel_(g, w, s, br, y0, y1, d, gelb=True, vor=.03):
    """Putzspiegel: heller Rahmen mit gelbem Feld"""
    if gelb:
        ku_rahmen(g, w, s - br / 2, s + br / 2, y0, y1, d, .07, vor)
    else:
        flaeche(g, w, s - br / 2, s + br / 2, y0, y1, d, d + vor, KP, 'flrtb', CR)


def ku_rahmen(g, w, s0, s1, y0, y1, d, br=.07, vor=.03, mat=CR, k=KP):
    alt, g.grp = g.grp, 'nah'
    g.sweep(mat, [(s0, y0), (s0, y1), (s1, y1), (s1, y0)], [(0, d), (0, d + vor), (-br, d + vor), (-br, d)], w=w, plane='v', closed=True, **k)
    g.grp = alt


def ohrenfeld(g, w, s, br, y0, y1, d):
    """gelbes Feld mit hellem Rahmen und eingezogenen Ecken (zwischen den Obergeschossen)"""
    b, e = br / 2, .10
    P = [(s - b, y0 + e), (s - b, y1 - e), (s - b + e, y1 - e), (s - b + e, y1), (s + b - e, y1), (s + b - e, y1 - e), (s + b, y1 - e), (s + b, y0 + e), (s + b - e, y0 + e), (s + b - e, y0), (s - b + e, y0), (s - b + e, y0 + e)]
    alt, g.grp = g.grp, 'nah'
    g.sweep(CR, P, [(0, d), (0, d + .03), (-.06, d + .03), (-.06, d)], w=w, plane='v', closed=True, smooth=False, **KP)
    g.grp = alt


def verdachung(g, w, s, br, y0, y1, aus, d, k=KG):
    """gerade Verdachung mit Kehle"""
    h = y1 - y0
    g.sweep(CR, [(s - br / 2, d), (s + br / 2, d)], [(0, y0), (aus * .25, y0 + .10 * h), (aus * .40, y0 + .38 * h), (aus * .85, y0 + .48 * h), (aus * .88, y0 + .80 * h), (aus, y0 + .88 * h), (aus, y0 + .97 * h), (0, y1)], w=w, caps=True, **k)
    g.box(w, s - br / 2 - .0, s + br / 2 + .0, y1 - .004, y1 + .02, d, d + aus + .02, 'RohrBraun', faces='flrt', **N0)


def bogendach(g, w, s, b, y0, y1, aus, d, enden=0.0, k=KG, blech=True):
    """Segmentverdachung über halber Breite b vom Kämpfer y0 zum Scheitel y1; enden = waagerechte Ohren"""
    h = y1 - y0
    R = (b * b + h * h) / (2 * h)
    A = np.linspace(-math.asin(b / R), math.asin(b / R), 13)
    P = [(s + R * math.sin(a), y1 - R + R * math.cos(a)) for a in A]
    if enden:
        P = [(P[0][0] - enden, P[0][1])] + P + [(P[-1][0] + enden, P[-1][1])]
    g.sweep(CR, P, [(0, d), (0, d + aus), (-.05, d + aus), (-.08, d + aus * .85), (-.15, d + aus * .82), (-.17, d + aus * .38), (-.23, d + aus * .22), (-.25, d)], w=w, plane='v', caps=True, **k)
    if blech:
        g.sweep('RohrBraun', P, [(.0, d), (.022, d), (.022, d + aus + .02), (.0, d + aus + .02)], w=w, plane='v', caps=True, **N0)


# ---------------------------------------------------------------- Putzquader
def quader(g, w, s0, s1, y0, y1, n, d, vor=.06, ecke=(0, 0), dick=.030, fuge=.035):
    """vorstehender Pfeiler aus Putzquadern: Grundfläche in jeder Entfernung, die Lagerfugen nur in der Nähe"""
    if s1 - s0 < .05:
        return
    flaeche(g, w, s0 - vor * ecke[0], s1 + vor * ecke[1], y0, y1, d, d + vor, KW, 'flrtb', CR)
    vor_, g.grp = g.grp, 'nah'
    h = (y1 - y0) / n
    e = d + vor
    for i in range(n):
        y = y0 + h * i
        g.box(w, s0 - (vor + dick) * ecke[0], s1 + (vor + dick) * ecke[1], y + fuge * (i > 0), y + h, e, e + dick, CR, faces='flrtb', **KW)
    g.grp = vor_


# ---------------------------------------------------------------- Säulen und Pilaster
def ionisch(g, w, s, wd, p, y0, y1, d=0.0, hb=.26, hc=.46):
    """ionischer Pilaster: Basis, glatter Schaft, Polster mit zwei Schnecken und Eierstab"""
    r = wd / 2
    S = lambda e: [(s - r - e, d), (s - r - e, d + p + e), (s + r + e, d + p + e), (s + r + e, d)]
    g.sweep(CR, [(s - r, d), (s - r, d + p), (s + r, d + p), (s + r, d)], [(.09, y0), (.09, y0 + .10), (.07, y0 + .12), (.05, y0 + .16), (.07, y0 + .19), (.07, y0 + .22), (.02, y0 + hb), (0, y0 + hb), (0, y1 - hc)], w=w, **KW)
    yc = y1 - hc
    g.sweep(CR, [(s - r, d), (s - r, d + p), (s + r, d + p), (s + r, d)], [(0, yc), (.03, yc + .02), (.03, yc + .05), (0, yc + .07), (0, yc + .16), (.05, yc + .24), (.06, yc + .30), (.02, yc + .34)], w=w, **KP)
    e = d + p + .05
    g.sweep(CR, [(s - r - .06, d), (s - r - .06, e + .03), (s + r + .06, e + .03), (s + r + .06, d)], [(0, y1 - .10), (.03, y1 - .08), (.05, y1 - .03), (.05, y1), (-.05, y1)], w=w, **KP)
    # Schneckenband zwischen den Augen, leicht durchhängend
    ro = .155
    yv = y1 - .10 - ro
    X = np.linspace(s - r + .02, s + r - .02, 7)
    H = y1 - .11 - .035 * np.cos((X - s) / wd * math.pi)
    g.sweep(CR, [(float(x), float(y)) for x, y in zip(X, H)], [(0, e - .06), (0, e + .015), (-.03, e + .02), (-.075, e + .02), (-.10, e - .01), (-.10, e - .06)], w=w, plane='v', **KP)
    for q in (-1, 1):
        c = s + q * (r + .0)
        g.scheibe(w, c, yv, [(ro, d), (ro, e + .02), (ro - .025, e + .035), (ro - .045, e + .015), (.075, e + .015), (.065, e + .035), (.045, e + .035), (.035, e + .02), (.03, e + .045), (0, e + .05)], 14, CR, **KP)
    vor, g.grp = g.grp, 'nah'
    for i in range(-2, 3):                                         # Eierstab
        g.scheibe(w, s + i * wd * .15, yc + .235, [(.045, d + p + .02), (.040, d + p + .065), (0, d + p + .085)], 7, CR, sq=(1, 1.35), **KP)
    g.grp = vor


def toskana(g, w, s, d, r, y0, y1, segs=24, k=KW, teller=1.30):
    """toskanische Säule mit Entasis, Halsring, Echinus und Platte"""
    H = y1 - y0
    b, h = r * .55, r * .90
    t = np.linspace(0, 1, 7)
    P = [(r * 1.28, y0), (r * 1.30, y0 + b * .25), (r * 1.28, y0 + b * .60), (r * 1.10, y0 + b * .72), (r * 1.10, y0 + b * .92), (r, y0 + b * 1.05)]
    P += [(r * (1 - .20 * u ** 1.9), y0 + b * 1.05 + (H - h - b * 1.05) * u) for u in t[1:]]
    o, a = r * .80, y1 - h
    P += [(o + .045, a + .02), (o + .045, a + .07), (o, a + .09), (o, a + h * .46), (o + .05, a + h * .50), (o + .05, a + h * .56), (r * 1.14, a + h * .76), (r * 1.16, a + h * .80)]
    g.lathe(CR, (s, d), P, segs, w=w, **k)
    e = r * teller
    g.box(w, s - e, s + e, y1 - h * .21, y1, d - e, d + e, CR, faces='flrb', **KG)
    x0, z0 = w.xz(s + e, d - e), w.xz(s - e, d - e)                 # Rückseite der Platte
    q = Wand([x0, z0])
    g.rect(q, 0, 2 * e, y1 - h * .21, y1, 0, CR, **KG)


# ---------------------------------------------------------------- Dach
MA = ([.56, .02, -.62, -2.25], [18.88, 19.20, 19.95, 22.95])       # Mansarde: Abstand vor der Wand, Höhe
KNICK, FIRST = (-1.95, 23.55), (-9.2, 29.75)


def md(y):
    """Abstand der Mansardfläche hinter der Wand in Höhe y (positiv nach außen)"""
    return float(np.interp(y, MA[1], MA[0]))


def gaube_l(g, w, s, d, y0=19.92, knauf=False):
    """Mansardgaube mit Stichbogenfenster, geraden Wangen und geschweiftem Dach auf Ohren"""
    br, h, b = .98, 1.46, .70
    yb = y0 + .20
    o = Op(s, br, yb, yb + h - .14, 'seg', .14)
    g.fenster(w, o, .12, d=d, frame=[(.09, 0), (.09, .035), (.02, .035), (0, .02)], mat=CR, cols=2, rows=1, bar=.04, rahmen=.05, glas='GlasHaus', holz=HF, **KP)
    ku.verglast(g, w, o, d - .10, 4, [yb + h * .30], yb + h * .60, .025, HF)
    S = np.linspace(s - b, s + b, 9)
    H = yb + h + .22 - .20 * ((S - s) / b) ** 2
    ku._stirn(g, w, s, d, o, (S, H), y0 - .12)
    flaeche(g, w, s - b - .03, s + b + .03, y0 - .10, y0 + .02, d, d + .05, KG, 'flrtb', CR)
    yo = float(H[0])
    for q in (-1, 1):
        x = s + q * b
        Y = np.linspace(y0 - .12, yo, 5)
        for u, v in zip(Y, Y[1:]):
            g.poly(GE, [_r(w, x, u, d), _r(w, x, v, d), _r(w, x, v, md(v) - .12), _r(w, x, u, md(u) - .12)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    ku._haube(g, w, s, d, S, H, 2.3, .09, 'Biber')
    if knauf:
        g.lathe(CR, w.xz(s, d + .02), [(.11, yb + h + .28), (.11, yb + h + .40), (.07, yb + h + .43), (.13, yb + h + .52), (.13, yb + h + .60), (.07, yb + h + .70), (0, yb + h + .73)], 8, **KP)


def rundgaube(g, w, s, d, y0, tief=1.5, wange=None):
    """kleine Rundfenstergaube im Oberdach: Halbkreisbogen über geraden Seiten, kurze Ohren in halber Höhe"""
    r, b = .37, .58
    ym = y0 + .74
    o = Op(s, 2 * r, ym - r, ym + r, 'oval', n=20)
    g.raum = 2
    g.fenster(w, o, .14, d=d, frame=[(.15, 0), (.15, .05), (.11, .07), (.03, .045), (0, .02)], mat=CR, cols=2, rows=2, bar=.035, rahmen=.045, glas='GlasHaus', holz=HF, **KP)
    g.raum = 0
    A = np.linspace(math.pi, 0, 17)
    yk = ym + .06
    S, H = s + b * np.cos(A), yk + b * np.sin(A)
    S[0], S[-1] = s - b, s + b
    ku._stirn(g, w, s, d, o, (S, H), y0 - .12)
    flaeche(g, w, s - b - .03, s + b + .03, y0 - .10, y0 + .04, d, d + .05, KG, 'flrtb', CR)
    for q in (-1, 1):
        x = s + q * b
        g.poly(wange or GE, [_r(w, x, y0 - .2, d), _r(w, x, yk, d), _r(w, x, yk, d - tief), _r(w, x, y0 - .2, d - .5)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KP)
        flaeche(g, w, *sorted((s + q * (b - .05), s + q * (b + .13))), yk - .09, yk + .05, d - .06, d + .13, KG, 'flrtb', CR)
    P = [(s + (b + .02) * math.cos(a), yk + (b + .02) * math.sin(a)) for a in A]
    g.sweep(CR, P, [(.10, d - .08), (.10, d + .15), (.06, d + .15), (.03, d + .09), (-.03, d + .06), (-.05, d)], w=w, plane='v', caps=True, **KG)
    n = len(P)                                                     # Tonnendach aus Blech
    V, N = np.empty((n, 2, 3)), np.empty((n, 2, 3))
    for i, a in enumerate(A):
        nn = np.array([w.t[0][0], 0, w.t[0][1]]) * math.cos(a) + np.array([0, math.sin(a), 0])
        for j, e in enumerate((d + .16, d - tief)):
            V[i, j], N[i, j] = _r(w, s + (b + .125) * math.cos(a), yk + (b + .125) * math.sin(a), e), nn
    g.grid('RohrBraun', V, N, np.stack([np.repeat((A * b)[:, None], 2, 1), np.repeat([[0, tief]], n, 0)], -1), **N0)


def ovalgaube(g, w, s, d, y0, tief=1.9, knauf=True, k=1.0, wange=True):
    """Rundgaube des Mitteltrakts: ovales Fenster in breitem Rahmen, geschweifter Fuß, Bogendach auf Ohren"""
    rx, ry, rr = .47 * k, .60 * k, .25 * k
    ym = y0 + .22 * k + rr + ry
    o = Op(s, 2 * rx, ym - ry, ym + ry, 'oval', n=22)
    g.raum = 2
    g.fenster(w, o, .16, d=d, frame=[(rr * .92, 0), (rr * .92, .06), (rr * .74, .085), (rr * .60, .055), (.03, .055), (0, .03)], mat=CR, cols=2, rows=2, bar=.04, rahmen=.045, glas='GlasHaus', holz=HF, **KP)
    g.raum = 0
    vor, g.grp = g.grp, 'nah'
    z = d - .14
    I = Op(s, rx * 1.1, ym - ry * .55, ym + ry * .55, 'oval', n=14)
    g.sweep(HF, I.contour(), [(.012, z), (.012, z + .03), (-.012, z + .03), (-.012, z)], w=w, plane='v', closed=True, **N0)
    for a in (.65, math.pi - .65, math.pi + .65, -.65):
        c, e = math.cos(a), math.sin(a)
        g.tube(HF, [_r(w, s + q * rx * c, ym + q * ry * e, z + .015) for q in (.55, .97)], .012, 4, **N0)
    g.grp = vor
    # Umriss: Oval mit ausschwingendem Fuß
    A = np.linspace(-.62, math.pi / 2, 15)
    R = [((rx + rr) * math.cos(a), ym + (ry + rr) * math.sin(a)) for a in A]
    F = [(1.02 * k, y0), (.98 * k, y0 + .06 * k), (.84 * k, y0 + .10 * k), (.74 * k, y0 + .20 * k), (.70 * k, y0 + .32 * k)]
    U = F + [p for p in R if p[1] > y0 + .36 * k]
    n = (w.n[0][0], 0, w.n[0][1])
    # Stirnfläche als Bänder zwischen Öffnung und Umriss
    Y = sorted(set([round(y, 4) for _, y in U] + [ym - ry, ym + ry]))
    xa = lambda y: float(np.interp(y, [p[1] for p in U], [p[0] for p in U]))
    for u, v in zip(Y, Y[1:]):
        if v - u < 1e-3:
            continue
        for q in (-1, 1):
            iu, iv = (o.half(u) if ym - ry < u < ym + ry else 0), (o.half(v) if ym - ry < v < ym + ry else 0)
            P = [(q * iu, u), (q * xa(u), u), (q * xa(v), v), (q * iv, v)]
            g.poly(CR, [_r(w, s + x, y, d) for x, y in P if True], n=n, **KP)
    # Laibung nach hinten in die Dachfläche
    if wange:
        for q in (-1, 1):
            for (x0, u), (x1, v) in zip(U, U[1:]):
                nn = np.array([(v - u), -(x1 - x0)])
                nn = nn / max(1e-6, np.linalg.norm(nn))
                g.poly(CR, [_r(w, s + q * x0, u, d), _r(w, s + q * x1, v, d), _r(w, s + q * x1, v, d - tief), _r(w, s + q * x0, u, d - tief)], n=(w.t[0][0] * q * nn[0], nn[1], w.t[0][1] * q * nn[0]), **KP)
    # Bogendach
    b, yo = .82 * k, ym + ry * .62
    S = np.linspace(-b, b, 13)
    yt = ym + ry + rr + .02
    Rb = (b * b + (yt - yo) ** 2) / (2 * (yt - yo))
    H = yt - Rb + np.sqrt(np.maximum(0, Rb * Rb - S * S))
    P = [(s + float(x), float(y)) for x, y in zip(S, H)]
    g.sweep(CR, P, [(.12, d - .10), (.12, d + .22), (.08, d + .22), (.05, d + .16), (.0, d + .14), (-.02, d + .06), (-.05, d)], w=w, plane='v', caps=True, **KG)
    g.sweep('RohrBraun', P, [(.122, d - tief), (.122, d + .24), (.10, d + .24)], w=w, plane='v', **N0)
    for q in (-1, 1):                                              # Ohren
        flaeche(g, w, min(s + q * b, s + q * (b - .16)), max(s + q * b, s + q * (b - .16)), yo - .07, yo + .05, d - .06, d + .20, KG, 'flrtb', CR)
    if knauf:
        g.lathe(CR, w.xz(s, d + .06), [(.10, yt + .11), (.10, yt + .20), (.06, yt + .23), (.115, yt + .31), (.115, yt + .37), (.06, yt + .46), (0, yt + .49)], 8, **KP)


def knickgesims(g, P, closed=False, y=22.95, caps=False, innen=0.0):
    """weißes Gesims am Dachknick; P in Haus-Koordinaten (a, b), Laufrichtung wie bei den Wänden"""
    g.sweep(CR, [E_(*p) for p in P], [(-.05, y - .06), (.05, y - .02), (.08, y + .12), (.18, y + .20), (.20, y + .32), (.28, y + .42), (.30, y + .52), (.05, y + .62)] + ([(-innen, y + .60)] if innen else []), closed=closed, caps=caps, **KP)


def fang(g, A, B, h=.26):
    """Schneefanggitter zwischen zwei Raumpunkten"""
    vor, g.grp = g.grp, 'nah'
    A, B = np.array(A, float), np.array(B, float)
    L = np.linalg.norm(B - A)
    for y in (.06, .15, .24):
        g.tube('RostEisen', [A + (0, y, 0), B + (0, y, 0)], .011, 4, **N0)
    for i in range(int(L / .85) + 1):
        p = A + (B - A) * min(1, i * .85 / L)
        g.tube('RostEisen', [p - (0, .03, 0), p + (0, h, 0)], .012, 4, **N0)
    g.grp = vor
