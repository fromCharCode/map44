"""Johanneum am Neumarkt (Verkehrsmuseum): Hauptblock um einen Lichthof, zwei kurze Flügel zum Stallhof, Freitreppe von 1729.

Grundriss LoD2, Höhen und Achsen aus zwölf gemeinsam gelösten Fotos (Restfehler um 5 cm): Gurtgesims 7,4 m, Hauptgesims 18,92 m,
Attikabalustrade bis 20,3 m, First 23,4 m. Umbau 1876: cremefarbener Putz, Balustraden und Portale Sandstein, Dach graues Stehfalzblech.
Die Westfront ist auf keinem freien Foto zu sehen, sie folgt den Achsen der Ostfront.

s läuft je Seite von links nach rechts, von außen gesehen; d nach außen; y Meter über der Spielnull.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from akademielib import schrift, modillons, akanthus_
from albertinumlib import stein4, einzug
from terrassenlib import tonne

OX, OZ = 645.0, -175.0
INFO = {"glied": .12, "file": "johanneum.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 26.0, "boden": .1, "flut": .35,
        "notes": "Johanneum mit Freitreppe: Grundriss LoD2, Höhen und Achsen aus Fotos vermessen."}
E_ = lambda x, z: (x - OX, z - OZ)
SW, SO, NO, NP, NQ = E_(633.1, -137.3), E_(679.9, -151.6), E_(658.95, -219.3), E_(658.0, -220.2), E_(653.1, -215.3)
HO, HW, WN, WW = E_(657.0, -203.1), E_(622.95, -192.45), E_(619.3, -204.4), E_(613.1, -202.5)
RING = [SW, SO, NO, NP, NQ, HO, HW, WN, WW]
LICHT = [E_(656.8, -163.3), E_(645.3, -159.9), E_(638.4, -182.8), E_(649.9, -186.3)]
FUSS, SOCK, GURT, GES = -1.1, .92, 7.4, 18.92
PC, PQ = 'PutzCreme', 'PutzQuader'
KP = dict(age=.30, ash=0)
KR = dict(age=.30, ash=1.0)
S_, O_, G_, D_, H_, F_, N_, W_ = (Wand([a, b]) for a, b in ((SW, SO), (SO, NO), (NO, NP), (NP, NQ), (NQ, HO), (HO, HW), (HW, WN), (WN, WW)))
X_ = Wand([WW, SW])                                    # Westfront ab der Nordecke des Westflügels
SM, FM = S_.L / 2, 17.84                               # Mitten der Südfront und der Hofseite
RIS_S, RIS_H = (SM, 15.9, .14), (18.12, 7.57, .22)      # Mittelrisalite (Mitte, Breite, Vorsprung)
SA = [SM + q for q in (-20.6, -15.45, -10.3, -4.75, 0, 4.75, 10.3, 15.45, 20.6)]
OA = [14.9 + 5.27 * k for k in range(8)] + [59.0, 65.4]
WA = [X_.L - (55.5 - 5.28 * k) for k in range(9)]
HA = [2.70, 7.45, 12.35, 17.84, 23.30, 28.20, 33.05]
TOR = 65.4                                             # Achse der Durchfahrt zum Stallhof
SAL, SAH = 14.23, 15.78                                # Bogenfenster der Südfront: Bogenmitte, Scheitel
ANSICHTEN = {
    'front': ((662.5, 1.9, -108), (656.6, 10.5, -144.4), 72, (215, 42)), 'treppe': ((655, 1.9, -124), (656.8, 5.5, -144), 78, (215, 48)),
    'seite': ((640, 1.9, -119), (661, 7, -142), 74, (215, 42)), 'portal': ((671, 1.9, -138), (670.6, 4.2, -148.5), 70, (150, 45)),
    'gesims': ((650, 9, -128), (652, 16.5, -142), 60, (215, 42)), 'attika': ((655, 18, -122), (656.5, 21.8, -145), 40, (215, 35)),
    'ost': ((702, 1.9, -150), (674, 9, -182), 78, (110, 40)), 'nische': ((690, 1.9, -154), (678.5, 9.5, -158), 72, (120, 42)),
    'ostfl': ((634, 1.9, -222), (655.5, 8, -209.5), 74, (290, 45)), 'nordost': ((676, 1.9, -226), (662, 8, -210), 76, (60, 40)), 'hof': ((632, 1.9, -221), (640, 9, -198), 80, (300, 48)),
    'hofportal': ((637.5, 1.9, -211), (640, 6, -198), 74, (300, 48)), 'fluegel': ((640, 1.9, -214), (655, 8, -209), 78, (290, 45)),
    'west': ((596, 2, -160), (622, 10, -170), 76, (260, 40)), 'westfl': ((632, 1.9, -221), (618, 8.5, -201), 66, (330, 45)), 'halle': ((625.5, 1.8, -207.5), (616, 3.0, -199), 80, (330, 45)),
    'oben': ((700, 48, -112), (648, 12, -174), 52, (140, 45)), 'lauf': ((649.5, 5.2, -137.5), (652, 5.2, -141.5), 80, (215, 50)),
}


def platte_(g, w, pts, d, dick, mat=PC, rand=.018, **k):
    """erhabene Platte mit gefasten Kanten, konvexer Umriss im Uhrzeigersinn [(s, y)]"""
    k = k or KP
    P = np.array(pts, float)
    I = np.array(einzug(P, rand))
    g.sweep(mat, [tuple(p) for p in P], [(0, d), (-rand, d + dick)], w=w, plane='v', closed=True, **k)
    V, N = w.map(I[:, 0], I[:, 1], np.full(len(I), d + dick), np.repeat([[0, 0, 1.0]], len(I), 0))
    g.add(mat, V, N, I, [(0, i, i + 1) for i in range(1, len(I) - 1)], **k)


def rahmen_(g, w, a, b, y0, y1, d=0.0, br=.09, t=.030, mat=PC, **k):
    """profilierte Leiste um ein vertieftes Wandfeld"""
    k = k or KP
    g.sweep(mat, [(a, y0), (a, y1), (b, y1), (b, y0)], [(0, d), (0, d + t), (-br * .35, d + t), (-br * .6, d + t * .4), (-br, d + .002)], w=w, plane='v', closed=True, **k)


def sprossen(g, w, o, dq, senk=(), waag=(), m=.05, mat='FensterOliv', d=.0):
    """kräftige Setzhölzer und Kämpfer vor den dünnen Sprossen"""
    for s, y0, y1 in senk:
        g.box(w, s - m, s + m, y0, min(y1, float(o.hi(s))), dq, dq + .11, mat, faces='flr', **N0)
    for y in waag:
        h = o.half(y)
        g.box(w, o.c - h, o.c + h, y - m * 1.1, y + m * 1.1, dq, dq + .13, mat, faces='ftb', **N0)


def faecher_(g, w, o, d=0.0, frei=.17, hoch=1.35, n=7, oben=None):
    """Keilsteinfächer in der geputzten Quaderung über den Stichbogenfenstern: Mitte am höchsten, nach außen je eine Schicht tiefer"""
    r = (o.w ** 2 / 4 + o.rise ** 2) / (2 * o.rise)
    c = (o.c, o.top - r)
    R = r + frei
    A = math.asin((o.w / 2 + frei) / R)
    for i in range(n):
        a0, a1 = -A + 2 * A * i / n + .010 / R, -A + 2 * A * (i + 1) / n - .010 / R
        k = abs(i - (n - 1) / 2)
        yo = (oben or o.top + hoch) - k * .34
        P = lambda a, q: (c[0] + q * math.sin(a), c[1] + q * math.cos(a))
        lo = [P(a0, R + .004), P(a1, R + .004)]
        hi = [P(a, (yo - c[1]) / math.cos(a)) for a in (a0, a1)]
        platte_(g, w, [lo[0], hi[0], hi[1], lo[1]], d, .022, PQ, age=.30, ash=0)


# ---------------------------------------------------------------- Fenster
FB = [(.17, 0), (.17, .035), (.13, .045), (.03, .045), (0, .03)]
FO = [(.37, 0), (.37, .055), (.31, .085), (.26, .085), (.22, .05), (.08, .05), (.04, .025), (0, .02)]
FM_ = [(.10, 0), (.10, .03), (0, .03)]


def eg_fenster(g, w, s, br=1.73, y0=1.71, y1=5.82, d=0.0, art='seg', gitter=True, cols=4, rows=7):
    g.raum = 5
    o = Op(s, br, y0, y1 - (.34 if art == 'seg' else br / 2), art, .34 if art == 'seg' else None)
    g.fenster(w, o, .34, d=d, frame=FB, mat=PC, cols=cols, rows=rows, bar=.028, rahmen=.07, glas='GlasHaus', holz='FensterOliv', **KP)
    m = y0 + (y1 - y0) * .53
    sprossen(g, w, o, d - .31, [(s, y0, y1)], [m] if art == 'seg' else [m, o.y1])
    g.box(w, o.a - .17, o.b + .17, y0 - .16, y0, d, d + .10, 'Stone', age=.55, ash=0)
    if art == 'seg':
        faecher_(g, w, o, d, oben=7.02)
    g.raum = 0
    return o


def og_fenster(g, w, s, d=0.0, bank=True):
    """Bogenfenster im ersten Obergeschoss der Ost- und Hofseite mit Volutenstein, Rosetten und Sohlbank auf Konsolen"""
    g.raum = 5
    o = Op(s, 1.96, 8.89, 12.06, 'arch')
    g.fenster(w, o, .36, d=d, frame=FO, mat=PC, cols=2, rows=1, bar=.05, rahmen=.075, glas='GlasHaus', holz='FensterOliv', **KP)
    sprossen(g, w, o, d - .33, [(s, 8.89, 13.1)], [12.06])
    for y in (9.93, 10.97):
        g.box(w, o.a, o.b, y - .018, y + .018, d - .34, d - .29, 'FensterOliv', faces='ftb', **N0)
    g.raum = 0
    # Schlussstein als Volute, darüber die kleine Platte
    schlussstein(g, w, s, 13.02, 13.62, .44, .30, d=.17, alt=.32, mat=PC, d0=d)
    g.box(w, s - .27, s + .27, 13.62, 13.74, d, d + .22, PC, **KP)
    for q in (-1, 1):
        g.scheibe(w, s + q * .15, 13.50, [(.085, d + .10), (.085, d + .20), (.03, d + .22), (0, d + .20)], 10, PC, **KP)
        g.scheibe(w, s + q * 1.60, 13.50, [(.21, d), (.21, d + .03), (.16, d + .045), (.14, d + .02), (.08, d + .02), (.06, d + .06), (0, d + .07)], 14, PC, **KP)
    if bank:
        g.sweep(PC, [(s - 1.46, 0), (s - 1.46, .0001), (s + 1.46, .0001), (s + 1.46, 0)], [(d + .02, 8.62), (d + .12, 8.66), (d + .22, 8.72), (d + .24, 8.76), (d + .24, 8.86), (d + .20, 8.89), (d - .01, 8.90)], w=w, caps=True, **KP)
        for q in (-1, 1):
            volutenkonsole(g, w, s + q * 1.17, 7.86, 8.63, .25, .20, d)
    return o


def volutenkonsole(g, w, s, y0, y1, br, aus, d=0.0, mat=PC, k=KP):
    """schlanke S-Konsole mit zwei Rinnen und Tropfen"""
    h = y1 - y0
    P = [(0, y0), (aus * .30, y0 + .02 * h), (aus * .48, y0 + .10 * h), (aus * .42, y0 + .22 * h), (aus * .34, y0 + .40 * h), (aus * .55, y0 + .62 * h), (aus * .95, y0 + .76 * h), (aus, y0 + .90 * h), (aus * .96, y1), (0, y1)]
    for a, b, m in ((s - br / 2, s - br * .20, 1), (s - br * .20, s + br * .20, .86), (s + br * .20, s + br / 2, 1)):
        g.sweep(mat, [(a, d), (b, d)], [(p * m, y) for p, y in P], w=w, caps=True, **k)
    vor, g.grp = g.grp, 'nah'
    for i in range(3):
        g.scheibe(w, s + (i - 1) * br * .30, y0 - .04, [(.035, d), (.035, d + .05), (0, d + .06)], 6, mat, **k)
    g.grp = vor


def mezzanin(g, w, s, d=0.0, herme=True):
    """gekuppelte Fenster im Halbgeschoss, in der Mitte eine Herme"""
    g.raum = 5
    O = []
    for q in (-1, 1):
        o = Op(s + q * .725, 1.05, 15.18, 17.60)
        g.fenster(w, o, .33, d=d, frame=None, mat=PC, cols=2, rows=4, bar=.026, rahmen=.065, glas='GlasHaus', holz='FensterOliv', **KP)
        sprossen(g, w, o, d - .30, [], [16.62], m=.040)
        O.append(o)
    g.raum = 0
    # Gewände: seitliche Pfosten mit Kopfstück, durchlaufender Sturz
    for q in (-1, 1):
        a = s + q * 1.36
        g.box(w, a - .11, a + .11, 15.15, 17.45, d, d + .05, PC, faces='flr', **KP)
        g.box(w, a - .15, a + .15, 17.45, 17.62, d, d + .09, PC, **KP)
    if herme:
        g.box(w, s - .20, s + .20, 15.15, 17.62, d - .33, d - .10, PC, faces='flr', **KP)
        x, z = w.xz(s, d - .06)
        g.fig('jo_herme', x, 15.16, z, w.yaw(s), 2.46, PC)
    return O


def rankentafel(g, w, s, d=0.0, b=1.25, y0=15.3, y1=17.5):
    rahmen_(g, w, s - b / 2, s + b / 2, y0, y1, d, .08, .03)
    x, z = w.xz(s, d + .02)
    g.fig('jo_ranke', x, y0 + .12, z, w.yaw(s), y1 - y0 - .24, PC)


def medaillon_(g, w, s, y, r, d, name, mat=PC):
    """Bildnismedaillon mit Profilrahmen"""
    g.scheibe(w, s, y, [(r, d), (r, d + .06), (r * .93, d + .09), (r * .88, d + .05), (r * .80, d + .05), (r * .78, d + .025), (0, d + .025)], 28, mat, **KP)
    x, z = w.xz(s, d + .03)
    g.fig(name, x, y - r * .72, z, w.yaw(s), r * 1.42, mat)


# ---------------------------------------------------------------- umlaufende Glieder
def ring_(vs=.14, vh=.22):
    """Umriss mit den beiden flachen Mittelrisaliten, im Gegenuhrzeigersinn wie die Wände"""
    P = kropf(S_, [(RIS_S[0], RIS_S[1], vs)])
    P += [NO, NP, NQ]
    P += kropf(F_, [(RIS_H[0], RIS_H[1], vh)])
    P += [WN, WW]
    return P


GEBAELK = [(.0, 17.68), (.05, 17.72), (.05, 17.84), (.09, 17.86), (.09, 17.95), (.13, 17.98), (.02, 18.01), (.02, 18.38), (.07, 18.42), (.12, 18.46), (.12, 18.66),
           (.60, 18.69), (.62, 18.71), (.62, 18.79), (.66, 18.82), (.75, 18.89), (.77, 18.92), (.30, 18.99)]
GURT_ = [(.03, 7.06), (.03, 7.18), (.10, 7.21), (.13, 7.27), (.15, 7.29), (.15, 7.38), (.10, 7.41), (0, 7.44)]
GURT2 = [(.0, 14.12), (.05, 14.15), (.05, 14.25), (.11, 14.30), (.15, 14.36), (.15, 14.43), (0, 14.47)]
SOHL2 = [(0, 14.97), (.06, 15.0), (.09, 15.05), (.09, 15.12), (0, 15.15)]


def gesimse(g):
    R = ring_()
    g.sweep(PC, R, GEBAELK, closed=True, **KP)
    # Oberseite des Gesimses und die Unterlage der Balustrade: beregnet, fast schwarz
    g.sweep('Stone', R, [(.755, 18.915), (.74, 18.94), (.28, 19.02), (.28, 19.20), (.24, 19.22), (-.24, 19.22)], closed=True, age=.95, ash=0)
    g.sweep(PC, R, GURT_, closed=True, **KP)
    n = len(R)
    modillons_putz(g, R + [R[0]])
    # Gurt über dem ersten Obergeschoss an allen Seiten außer der Südfront
    P = [SO, NO, NP, NQ] + kropf(F_, [(RIS_H[0], RIS_H[1], RIS_H[2])]) + [WN, WW, SW]
    g.sweep(PC, P, GURT2, caps=True, **KP)
    g.sweep(PC, P, SOHL2, caps=True, **KP)
    # Sockel aus Sandstein
    sock = [(.16, FUSS), (.16, SOCK - .16), (.12, SOCK - .08), (.04, SOCK - .02), (0, SOCK)]
    luecken = {0: [(SA[1] - 3.2, SA[1] + 3.2), (SM - 11.7, SM + 11.7), (SA[7] - 3.2, SA[7] + 3.2)], 1: [(TOR - 3.2, TOR + 3.2)], 4: [(-.2, RB - .1), (9.45, 10.45)], 5: [(HA[0] - 2.1, HA[0] + 2.1), (RIS_H[0] - 3.8, RIS_H[0] + 3.8), (HA[6] - 2.1, HA[6] + 2.1)], 6: [(HAL - 1.45, HAL + 1.45), (N_.L - HAL - 1.45, N_.L - HAL + 1.45)], 7: [(1.8, 4.7)], 8: [(HAL - 1.45, HAL + 1.45)]}
    for i, w in enumerate((S_, O_, G_, D_, H_, F_, N_, W_, X_)):
        if w is D_:                                      # dort stößt der Lange Gang an
            continue
        x = 0.0
        for a, b in luecken.get(i, []) + [(w.L, w.L)]:
            if a - x > .05:
                g.sweep('Stone', w.teil(x - (.155 if x == 0 else 0), a + (.150 if a == w.L else 0)), sock, caps=True, age=.72, ash=1.0)
            x = b


def modillons_putz(g, P):
    """große Zahnschnittblöcke unter der Hängeplatte, an jedem Teilstück eingemittet"""
    if lmlib.FLACH:
        return
    for p, q in zip(P, P[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < .6:
            continue
        w = Wand([p, q])
        n = max(1, int(round((L - .3) / .66)))
        st = (L - .3) / n
        for i in range(n):
            s = .15 + st * (i + .5)
            g.sweep(PC, [(s - .14, .11), (s - .14, .1101), (s + .14, .1101), (s + .14, .11)][::3], [(0, 18.48), (.25, 18.50), (.25, 18.67)] if lmlib.GROB else [(0, 18.48), (.22, 18.50), (.25, 18.53), (.25, 18.67), (0, 18.67)], w=w, caps=True, **KP)


def friesplatten(g):
    for w, A, r in ((S_, SA, RIS_S), (O_, OA, None), (F_, HA, RIS_H), (X_, WA, None)):
        for s in A:
            d = .02 + (r[2] if r and abs(s - r[0]) < r[1] / 2 else 0)
            x, z = w.xz(s, d + .01)
            g.fig('jo_friesplatte', x, 18.06, z, w.yaw(s), .29, PC)


# ---------------------------------------------------------------- Balustrade auf dem Dach
def docken(g, w, s0, s1, y0=19.20, y1=20.08, d=0.0, step=.335):
    """Dockenreihe: Sockelband, Docken, schwarz bewachsener Handlauf"""
    if s1 - s0 < .3:
        return
    k = dict(age=.97, ash=0)
    g.sweep('Stone', [(s0, d), (s1, d)], [(.19, y1 - .02), (.21, y1 + .02), (.23, y1 + .06), (.23, y1 + .13), (.19, y1 + .18), (-.19, y1 + .18), (-.23, y1 + .13), (-.23, y1 + .02), (-.19, y1 - .02), (.19, y1 - .02)], w=w, **k)
    g.box(w, s0, s1, y0, y0 + .09, d - .15, d + .15, faces='ftb', age=.80, ash=0)
    g.rect(Wand([w.xz(s1, d - .15), w.xz(s0, d - .15)]), 0, s1 - s0, y0, y0 + .09, 0, 'Stone', age=.8, ash=0)
    if lmlib.FLACH:                                               # Weitstufe: Docken als geschlossenes Band, sonst schwebt der Handlauf
        fuellband(g, w, s0, s1, y0 + .09, y1, d, age=.62, ash=0)
        return
    n = max(1, int(round((s1 - s0) / step)))
    h, b = y1 - y0 - .09, y0 + .09
    r = .105
    fein = [(.80, 0), (.80, .07), (.52, .11), (1.0, .32), (.52, .62), (.42, .74), (.62, .81), (.84, 1)]        # 19 m über dem Platz, mehr Wulste sieht niemand
    vor = g.grp
    for grp, sg, pr in (('nah', 6, fein), ('fern', 3 if lmlib.GROB else 4, [(.8, 0), (.85, .35), (.55, 1)] if lmlib.GROB else [(.75, 0), (.95, .30), (.45, .72), (.8, 1)])):
        g.grp = grp
        for i in range(n):
            x, z = w.xz(s0 + (s1 - s0) * (i + .5) / n, d)
            g.lathe('Stone', (x, z), [(a * r, b + q * h) for a, q in pr], sg, age=.40, ash=0)
    g.grp = vor


def sockel_(g, w, s, br, y0, y1, d=0.0, tief=.62, alt=.62, kopf=.95, mat='Stone'):
    """Postament mit Fuß, Schaft und vorkragender Deckplatte"""
    a, b, t = s - br / 2, s + br / 2, tief / 2
    pth = [(a, d - t), (a, d + t), (b, d + t), (b, d - t)]
    h = y1 - y0
    g.sweep(mat, pth, [(.05, y0), (.05, y0 + .12), (.01, y0 + .17), (0, y0 + .18), (0, y1 - .20)], w=w, closed=True, age=alt, ash=0)
    g.sweep(mat, pth, [(0, y1 - .20), (.04, y1 - .17), (.07, y1 - .13), (.07, y1 - .03), (.04, y1), (-min(t, br / 2) * .98, y1 + .01)], w=w, closed=True, age=kopf, ash=0)


def dachbalustrade(g):
    # Südfront: Statuen bei +-7,5 und an den Ecken, Mittelblock mit Inschrift
    fr = RIS_S[2]
    P = [(.62, 1.35, 1), (6.35, .78, 0), (11.35, .78, 0), (SM - 7.5, 1.2, 2), (SM + 7.5, 1.2, 2), (S_.L - 11.35, .78, 0), (S_.L - 6.35, .78, 0), (S_.L - .62, 1.35, 1)]
    dd = lambda s: fr if abs(s - SM) < RIS_S[1] / 2 else 0.0
    for s, br, art in P:
        y1 = 20.56 if art else 20.42
        sockel_(g, S_, s, br, 19.20, y1, dd(s), .95 if art else .62, .55)
        if art == 1:
            x, z = S_.xz(s, 0)
            q = s < SM
            g.fig('jo_eck_a' if q else 'jo_eck_b', x, y1, z, S_.yaw(s) + (.45 if q else -.45), 2.15)
        elif art == 2:
            x, z = S_.xz(s, dd(s))
            g.fig('jo_harnisch_a' if s < SM else 'jo_harnisch_b', x, y1, z, S_.yaw(s), 2.12)
    G = [(1.30, 5.96), (6.74, 10.96), (11.74, SM - 8.1), (SM - 6.9, SM - 3.0)]
    for a, b in G + [(S_.L - b, S_.L - a) for a, b in G]:
        m = (a + b) / 2
        d = dd(m)
        sockel_(g, S_, m, .26, 19.20, 20.08, d, .36, .55, .6)
        docken(g, S_, a, m - .13, d=d)
        docken(g, S_, m + .13, b, d=d)
    attika(g, fr)
    # übrige Seiten: Postamente zwischen den Achsen
    for w, A, ab, bis in ((O_, [3.7, 9.2] + [17.5 - 5.27] + [17.55 + 5.27 * k for k in range(7)] + [55.6, 62.2], 1.35, O_.L - .7), (X_, [5.6, 12.1] + [X_.L - q for q in (52.9, 47.6, 42.3, 37.0, 31.7, 26.4, 21.2, 15.9, 11.0, 5.6)], .7, X_.L - 1.35),
                          (H_, [H_.L / 2], .5, H_.L - .35), (F_, [5.05, 9.9, 14.75, 21.5, 25.75, 30.65], .35, F_.L - .35), (N_, [N_.L / 2], .35, N_.L - .5), (W_, [], .5, W_.L - .5), (D_, [D_.L / 2], .5, D_.L - .5)):
        x = ab
        e = RIS_H[2] if w is F_ else 0
        inn = lambda s: e if abs(s - RIS_H[0]) < RIS_H[1] / 2 and w is F_ else 0.0
        for s in sorted(A) + [bis + .28]:
            if s < bis:
                sockel_(g, w, s, .62, 19.20, 20.42, inn(s), .56, .55)
            docken(g, w, x, s - .31 if s < bis else bis, d=inn((x + s) / 2))
            x = s + .31
    # Eckpfosten der Flügel, am Nordende des Ostflügels helle Trophäen
    for w, s, troph in ((O_, O_.L - .35, 1), (H_, .25, 1), (F_, .0, 0), (F_, F_.L, 0), (N_, N_.L - .25, 0), (X_, .35, 0)):
        sockel_(g, w, s, .70, 19.20, 20.46, -.02, .70, .5)
        if troph:
            x, z = w.xz(s, -.02)
            g.fig('jo_eck_b' if w is O_ else 'jo_eck_a', x, 20.46, z, w.yaw(s) + (.4 if w is O_ else 0), 1.8)


def attika(g, fr):
    """Mittelblock mit Goldinschrift, Stufengiebel und Königswappen"""
    b = 2.94
    p = lambda h: [(SM - h, -.75), (SM - h, fr + .05), (SM + h, fr + .05), (SM + h, -.75)]
    k = dict(age=.50, ash=0)
    g.sweep('Stone', p(b), [(.06, 19.20), (.06, 19.34), (.01, 19.42), (0, 19.42), (0, 20.60)], w=S_, closed=True, **k)
    g.sweep('Stone', p(b), [(0, 20.60), (.05, 20.64), (.12, 20.70), (.18, 20.74), (.18, 20.86), (.24, 20.93), (.24, 20.97), (-.35, 21.05)], w=S_, closed=True, age=.92, ash=0)
    for q in (-1, 1):                                     # breite Ecklisenen am Block
        g.box(S_, SM + q * (b - .28) - .26, SM + q * (b - .28) + .26, 19.42, 20.58, fr + .05, fr + .10, faces='flr', age=.5, ash=0)
    rahmen_(g, S_, SM - 2.28, SM + 2.28, 19.52, 20.50, fr + .05, .08, .03, 'Stone', age=.55, ash=0)
    schrift(g, S_, SM, 20.04, .27, 'MUSEUM JOHANNEUM', fr + .075, spat=.26)
    schrift(g, S_, SM, 19.68, .17, 'MDCCCLXXV', fr + .075, spat=.26)
    for i, (h, y) in enumerate(((2.62, 21.02), (2.36, 21.24), (2.12, 21.46))):
        g.sweep('Stone', p(h), [(0, y), (0, y + .16), (.05, y + .19), (.05, y + .235), (-.30, y + .25)], w=S_, closed=True, age=.93, ash=0)
    g.box(S_, SM - 2.05, SM + 2.05, 21.68, 21.76, -.62, fr, age=.95, ash=0)
    x, z = S_.xz(SM, -.24)
    g.fig('jo_wappen', x, 21.70, z, S_.yaw(SM), 3.12)
    g.box(S_, SM - 1.4, SM + 1.4, 19.2, 21.0, -.76, -.74, faces='', age=.6, ash=0)


# ---------------------------------------------------------------- Portale
def bossenbogen(g, w, s, d, y0, yk, r, br=.62, n=13, alt=.58, schluss=.16, zahn=.12):
    """Portalgewände: Bossenquader abwechselnd lang und kurz, darüber der gezahnte Keilsteinbogen"""
    k = dict(ash=0)
    m = max(3, int(round((yk - y0) / .46)))
    h = (yk - y0) / m
    for i in range(m):
        b = br + (zahn if i % 2 else -zahn * .4)
        for q in (-1, 1):
            a, e = (s + q * (r + .015), s + q * (r + b))
            a, e = min(a, e), max(a, e)
            g.box(w, a, e, y0 + h * i + .012, y0 + h * (i + 1) - .012, d, d + .13, 'Stone', c=.03, age=alt + .1 * (i % 3 == 1) - .12 * (i % 4 == 2), **k)
    for i in range(n):
        mi = i == n // 2
        a0, a1 = math.pi * i / n + .010, math.pi * (i + 1) / n - .010
        R = r + br + (zahn if i % 2 == 0 else -zahn * .4) + (.16 if mi else 0)
        P = lambda a, q: (s - q * math.cos(a), yk + q * math.sin(a))
        am = (a0 + a1) / 2
        platte_(g, w, [P(a0, r + .015), P(a0, R), P(am, R), P(a1, R), P(a1, r + .015)], d, .13 + (schluss if mi else 0), 'Stone', .035, age=alt + .12 * (i % 3 == 0), **k)


def bossensaeule(g, w, s, d, y0, y1, r=.38, alt=.62):
    """Halbsäule, deren Schaft abwechselnd in Trommeln und Quadern steckt"""
    k = dict(ash=0)
    g.box(w, s - .52, s + .52, FUSS, y0 + .72, 0, d + .52, 'Stone', c=.02, age=alt + .1, ash=1.0)
    g.sweep('Stone', [(s - .52, 0), (s - .52, d + .52), (s + .52, d + .52), (s + .52, 0)], [(0, y0 + .72), (.04, y0 + .76), (.04, y0 + .84), (0, y0 + .88), (-.10, y0 + .89)], w=w, age=alt + .15, **k)
    b = y0 + .86
    g.lathe('Stone', (s, d), [(r * 1.28, b), (r * 1.28, b + .08), (r * 1.10, b + .13), (r * 1.18, b + .19), (r * 1.02, b + .24)], 18, w=w, age=alt, **k)
    n = 6
    H = (y1 - .52 - b - .24) / n
    for i in range(n):
        u, o = b + .24 + H * i, b + .24 + H * (i + 1)
        if i % 2:
            g.box(w, s - .475, s + .475, u + .015, o - .015, 0, d + .47, 'Stone', c=.05, age=alt + .08, ash=0)
        else:
            g.lathe('Stone', (s, d), [(r * (1.0 - .02 * i), u), (r * (.99 - .02 * i), o)], 18, w=w, age=alt - .05, ash=0)
    q = r * .86
    y = y1 - .52
    g.lathe('Stone', (s, d), [(q, y - .02), (q + .05, y + .02), (q + .05, y + .08), (q, y + .10), (q, y + .22), (q + .07, y + .26), (q + .16, y + .36), (q + .17, y + .40)], 18, w=w, age=alt + .1, **k)
    g.box(w, s - .52, s + .52, y + .40, y1, 0, d + .52, 'Stone', age=alt + .15, **k)


def portal_(g, w, s, y0, offen=False, tiere=('jo_hund', 'jo_pferd')):
    """Rustikaportal der Südfront und der Durchfahrt: Bossenbogen zwischen Halbsäulen, schweres Gebälk, Löwenmaske und Tierschilde.
    Gibt die Wandöffnung zurück"""
    r, yk = 1.525, 3.58
    o = Op(s, 3.05, y0, yk, 'arch', n=18)
    d = .10
    # Rücklage des Portals
    g.panel(w, s - 3.2, s + 3.2, FUSS, 6.16, [Op(s, 3.05, FUSS, yk, 'arch', n=18)], d, 'Stone', age=.55, ash=1.0)
    wangen(g, w, s - 3.2, s + 3.2, FUSS, 6.16, 0, d, 'Stone', age=.55, ash=0)
    bossenbogen(g, w, s, d, y0, yk, r)
    g.sweep('Stone', o.contour(), [(0, d + .10), (0, -.42)], w=w, plane='v', age=.70, ash=0)
    for q in (-1, 1):
        bossensaeule(g, w, s + q * 2.65, .38, y0, 6.16)
    # Gebälk: über den Säulen verkröpft
    P = [(s - 3.25, 0), (s - 3.25, .86), (s - 2.05, .86), (s - 2.05, .36), (s + 2.05, .36), (s + 2.05, .86), (s + 3.25, .86), (s + 3.25, 0)]
    g.sweep('Stone', P, [(0, 6.16), (0, 6.34), (.04, 6.36), (.04, 6.52), (.08, 6.56), (-.02, 6.60), (-.02, 7.08), (.05, 7.12), (.10, 7.20)], w=w, age=.55, ash=0)
    Q = [(s - 3.25, 0), (s - 3.25, .86), (s + 3.25, .86), (s + 3.25, 0)]
    g.sweep('Stone', Q, [(-.5, 7.20), (.12, 7.20), (.16, 7.26), (.16, 7.38), (.24, 7.42), (.32, 7.52), (.33, 7.56), (.10, 7.66)], w=w, age=.78, ash=0)
    g.box(w, s - 3.35, s + 3.35, 7.60, 7.67, 0, .97, 'Stone', faces='t', age=.98, ash=0)
    g.box(w, s - 2.05, s + 2.05, 7.19, 7.21, .30, .80, 'Stone', faces='b', age=.6, ash=0)
    g.box(w, s - 2.05, s + 2.05, 6.15, 6.17, 0, .36, 'Stone', faces='b', age=.6, ash=0)
    x, z = w.xz(s, d + .16)
    g.fig('maske' if offen else 'loewe', x, 5.18, z, w.yaw(s), 1.02)
    for q, t in ((-1, tiere[0]), (1, tiere[1])):
        x, z = w.xz(s + q * 1.52, d + .02)
        g.fig(t, x, 4.98, z, w.yaw(s), 1.16)
    if not offen:
        torfluegel(g, w, s, 3.05, y0, yk, -.40)
    return Op(s, 3.05, FUSS, yk, 'arch', n=18)


def torfluegel(g, w, s, br, y0, yk, d, wappen=True):
    """helles Eichentor: zwei Flügel mit rautenförmigen und runden Füllungen, im Bogenfeld das geschnitzte Wappen"""
    m = 'TuerHolz'
    k = dict(age=.25, ash=0)
    o = Op(s, br, y0, yk, 'arch', n=18)
    sx = o.ss()
    g.between(w, sx, np.full_like(sx, y0), o.hi(sx), d, m, **k)
    g.sweep(m, o.contour(), [(0, d + .10), (-.09, d + .10), (-.11, d)], w=w, plane='v', **k)
    g.box(w, o.a, o.b, yk - .12, yk + .10, d, d + .13, m, faces='ftb', **k)
    g.box(w, o.a, o.b, yk - .02, yk + .06, d, d + .17, m, faces='ftb', **k)
    g.box(w, s - .07, s + .07, y0, yk - .12, d, d + .12, m, faces='flr', **k)
    h = yk - .12 - y0
    for q in (-1, 1):
        a, b = (s + .12, o.b - .14) if q > 0 else (o.a + .14, s - .12)
        c = (a + b) / 2
        for u, v in ((.10, h * .24), (h * .30, h * .80), (h * .85, h - .06)):
            P = [(a, y0 + u), (a, y0 + v), (b, y0 + v), (b, y0 + u)]
            g.sweep(m, P, [(0, d), (0, d + .06), (-.05, d + .07), (-.09, d + .02), (-.13, d + .02), (-.19, d + .055), (-.21, d + .055)], w=w, plane='v', closed=True, **k)
            g.rect(w, a + .21, b - .21, y0 + u + .21, max(y0 + u + .22, y0 + v - .21), d + .055, m, **k)
        y = y0 + h * .55
        g.sweep(m, [(c - .40, y), (c, y + .62), (c + .40, y), (c, y - .62)], [(0, d + .055), (0, d + .10), (-.05, d + .11), (-.09, d + .07)], w=w, plane='v', closed=True, **k)
        g.scheibe(w, c, y, [(.24, d + .055), (.24, d + .10), (.17, d + .09), (.08, d + .14), (0, d + .15)], 14, m, **k)
        g.scheibe(w, s + q * .17, y0 + h * .37, [(.05, d + .06), (.05, d + .13), (0, d + .16)], 8, 'Messing', **N0)
    if wappen:
        x, z = w.xz(s, d + .02)
        g.fig('jo_tuerwappen', x, yk + .10, z, w.yaw(s), 1.18, m)
    # Schwelle
    g.box(w, o.a - .1, o.b + .1, FUSS, y0, d - .1, .30, 'Granit', faces='ftlr', **N0)


# ---------------------------------------------------------------- Südfront
def sued(g):
    ris = RIS_S[2]
    a, b = SM - RIS_S[1] / 2, SM + RIS_S[1] / 2
    dd = lambda s: ris if a < s < b else 0.0
    eg, og = [], []
    # Erdgeschoss: Portale, Fenster, kleine Fenster über den Zwischenpodesten der Treppe
    for s, t in ((SA[1], ('jo_hund', 'jo_pferd')), (SA[7], ('jo_baer', 'jo_hund'))):
        eg.append(portal_(g, S_, s, .33, tiere=t))
    for s in (SA[0], SA[8]):
        eg.append(eg_fenster(g, S_, s, 2.05, 1.70, 5.65))
    for q in (-1, 1):
        s = SM + q * 10.15
        g.raum = 5
        o = Op(s, 1.75, 4.75, 5.40, 'seg', .24)
        g.fenster(S_, o, .34, frame=FB, mat=PC, cols=4, rows=2, bar=.026, rahmen=.07, glas='GlasHaus', holz='FensterOliv', **KP)
        faecher_(g, S_, o, 0, oben=7.02)
        g.raum = 0
        eg.append(o)
    # Obergeschoss: neun hohe Bogenfenster
    r = 2.68 / 2
    for i, s in enumerate(SA):
        d = dd(s)
        g.raum = 5
        o = Op(s, 2.68, 8.65, 14.44, 'arch', n=20)
        g.fenster(S_, o, .40, d=d, frame=[(.42, 0), (.42, .05), (.37, .09), (.31, .09), (.26, .05), (.16, .05), (.13, .08), (.06, .08), (.03, .04), (0, .03)], mat=PC, cols=4, rows=1, bar=.028, rahmen=.09, glas='GlasHaus', holz='FensterOliv', **KP)
        z = d - .38
        sprossen(g, S_, o, z, [(s, 8.65, 15.8)], [11.27, 14.05], m=.055)
        for y in (9.30, 9.95, 10.61, 11.95, 12.65, 13.35):
            g.box(S_, o.a, o.b, y - .014, y + .014, z, z + .045, 'FensterOliv', faces='ftb', **N0)
        for q in (.40, .72):                                # Halbkreise und Strahlen im Bogenfeld
            P = [(s - r * q * math.cos(t), 14.30 + r * q * math.sin(t)) for t in np.linspace(.12, math.pi - .12, 11)]
            g.sweep('FensterOliv', P, [(.014, z), (.014, z + .045), (-.014, z + .045), (-.014, z)], w=S_, plane='v', **N0)
        g.raum = 0
        # Kämpfer: Blöckchen am Gewände
        og.append(o)
        # Brüstungsfeld
        rahmen_(g, S_, s - 1.22, s + 1.22, 7.62, 8.34, d)
        g.box(S_, s - 1.76, s + 1.76, 8.50, 8.66, d, d + .11, PC, **KP)
    lochwand(g, S_, 0, a, SOCK - .02, 7.10, [o for o in eg if o.c < a], mat=PQ, **KR)
    lochwand(g, S_, b, S_.L, SOCK - .02, 7.10, [o for o in eg if o.c > b], mat=PQ, **KR)
    g.rect(S_, a, b, 5.8, 7.10, ris, PQ, **KR)
    for x0, x1, d in ((0, a, 0), (a, b, ris), (b, S_.L, 0)):
        g.panel(S_, x0, x1, 7.40, 17.72, [o for o in og if x0 < o.c < x1], d, PC, **KP)
    for x in (a, b):
        wangen(g, S_, x - .001 if x == b else x, x if x == b else x + .001, 5.0, 17.72, 0, ris, PC, faces='l' if x == a else 'r', **KP)
    # Kämpfergurt zwischen den Fenstern, um das Gewände gekröpft
    GK = [(0, 13.86), (.04, 13.88), (.04, 13.98), (.09, 14.03), (.13, 14.12), (.14, 14.20), (.10, 14.24), (0, 14.26)]
    x = -.004
    for s in SA + [S_.L + 1.76 + .004]:
        e = s - 1.76
        for u, v in ((x, min(e, a)), (max(x, a), min(e, b)), (max(x, b), e)):
            if v - u > .05:
                g.sweep(PC, S_.teil(u, v, dd((u + v) / 2)), GK, caps=True, **KP)
        if s < S_.L:
            for q in (-1, 1):
                g.sweep(PC, S_.teil(s + q * 1.55 - .21, s + q * 1.55 + .21, dd(s) + .07), GK, caps=True, **KP)
        x = s + 1.76
    # Wandfelder zwischen den Fenstern: unter und (im Risalit) über dem Kämpfer
    M = [(.42, SA[0] - 2.0)] + [(p + 2.0, q - 2.0) for p, q in zip(SA, SA[1:])] + [(SA[8] + 2.0, S_.L - .42)]
    for u, v in M:
        if u < a < v or u < b < v:
            c = a if u < a < v else b
            teile = ((u, c - .32), (c + .28, v))
        else:
            teile = ((u, v),)
        for p, q in teile:
            if q - p > .4:
                rahmen_(g, S_, p + .08, q - .08, 9.0, 13.42, dd((p + q) / 2))
                rahmen_(g, S_, p + .08, q - .08, 7.62, 8.34, dd((p + q) / 2))
                if a < p and q < b:
                    rahmen_(g, S_, p + .20, q - .20, 14.62, 17.10, ris)
    # Bildschmuck: Seitenteile mit Kartuschen, Medaillons und Gehängen, Risalit mit Tafeln und fliegenden Putten
    ya = S_.yaw(0)
    f = lambda n, s, y, m, d=0.0, mat=PC: g.fig(n, *(lambda p: (p[0], y, p[1]))(S_.xz(s, d + .02)), ya, m, mat)
    prof = iter(('jo_profil_a', 'jo_profil_b', 'jo_profil_c', 'jo_profil_d'))
    for i in (0, 1, 2, 6, 7, 8):
        f('jo_kart', SA[i], 16.42, .98)
    for p, q in ((0, 1), (1, 2), (6, 7), (7, 8)):
        c = (SA[p] + SA[q]) / 2
        medaillon_(g, S_, c, 16.20, .66, 0, next(prof))
        f('jo_palmette', c, 16.86, .62)
        f('jo_medgehaenge', c, 14.80, .92)
        for e in (-1, 1):
            f('jo_gehaenge', c + e * 1.62, 16.28, .78)
    for s in (1.55, SM - 8.75, SM + 8.75, S_.L - 1.55):
        f('jo_medgehaenge', s, 15.80, .82)
    for i, t in ((3, 'FR.AUGUST'), (4, 'JOHANN'), (5, 'ALBERT')):
        s = SA[i]
        # Rahmen um das Zwickelfeld, unten steht er auf dem Kämpfer
        g.sweep(PC, [(s - 1.80, 14.27), (s - 1.80, 17.22), (s + 1.80, 17.22), (s + 1.80, 14.27)], [(0, ris), (0, ris + .025), (-.03, ris + .025), (-.045, ris + .010), (-.07, ris + .002)], w=S_, plane='v', caps=True, **KP)
        f('jo_schild', s, 16.42, .56, ris)
        schrift(g, S_, s, 16.60, .15, t, ris + .10)
        f('jo_flieger_l', s - 1.16, 15.52, 1.62, ris)
        f('jo_flieger_r', s + 1.16, 15.52, 1.62, ris)
    for x in (a - .16, b + .16):
        rohr(g, S_, x, 5.2, 18.45, .13, .062, 'RohrBraun')
    freitreppe(g)


# ---------------------------------------------------------------- Freitreppe
Y0, YZ, YP, YA = .33, 3.30, 4.55, 7.50                 # Vorplatz, Wendepodest, oberes Podest, Altan
DA, DI, DP, DO = 8.6, 6.1, 5.21, 2.83                   # Außenfront, innere Wange, kurzer Lauf vorn und oben


def bruestung(g, w, s0, y0, s1, y1, d, dick=.24, h=1.0, alt=.72, enden=(0.0, 0.0), innen=True):
    """Treppenbrüstung aus Steinplatten mit schmalen ovalen Durchbrüchen, läuft mit der Treppe schräg mit.
    w Wand, d Mitte der Brüstung, y0 und y1 Fußhöhe an beiden Enden"""
    L = s1 - s0
    n = max(1, int(round(L / .36)))
    st = L / n
    yb = lambda s: y0 + (y1 - y0) * (s - s0) / L
    t = dick / 2
    pth = [(s0, y0), (s1, y1)]
    ff = 1 / math.sqrt(1 + ((y1 - y0) / L) ** 2)
    k = dict(age=alt, ash=0)
    lauf = lambda P, a: g.sweep('Stone', pth, [(o * ff, q) for o, q in P], w=w, plane='v', base=d, caps=True, age=a, ash=0)
    lauf([(-.05, -t - .05), (.12, -t - .05), (.15, -t), (.15, t), (.12, t + .05), (-.05, t + .05), (-.05, -t - .05)], alt + .1)
    lauf([(h - .17, -t), (h - .13, -t - .06), (h - .03, -t - .08), (h, -t - .04), (h, t + .04), (h - .03, t + .08), (h - .13, t + .06), (h - .17, t), (h - .17, -t)], .97)
    if lmlib.FLACH:                                               # aus 200 m nur noch ein Band
        lauf([(.15, -t), (h - .17, -t)], alt + .1)
        lauf([(h - .17, t), (.15, t)], alt + .1)
        return
    tx, tz = w.t[0]
    for q, e in ((s0, -1), (s1, 1)):                              # Stirnen: ohne sie sieht man am Ende in die hohle Platte
        E = [(w.xz(q, d - t), yb(q) + .14), (w.xz(q, d + t), yb(q) + .14), (w.xz(q, d + t), yb(q) + h - .16), (w.xz(q, d - t), yb(q) + h - .16)]
        g.poly('Stone', [(x, y, z) for (x, z), y in E], n=(tx * e, 0, tz * e), age=alt, ash=0)
    # Platten: Zelle mit Oval, Leibung und Bandring
    ho, hu, a, b = h - .17, .15, min(.105, st * .30), (h - .17 - .15) * .40
    c = (ho + hu) / 2
    # die vier Ecken der Zelle müssen Stützwinkel sein, sonst fehlt dort je ein Dreieck in der Platte
    ek = math.atan2(ho - hu, st)
    th = np.unique(np.round(np.concatenate([np.linspace(0, 2 * math.pi, 9 if lmlib.GROB else 13), [ek, math.pi - ek, math.pi + ek, 2 * math.pi - ek]]), 6))
    nt = len(th)
    cs, sn = np.cos(th), np.sin(th)
    m = np.maximum(np.abs(cs) / (st / 2), np.abs(sn) / ((ho - hu) / 2))
    for i in range(n):
        m0 = s0 + st * (i + .5)
        for sg in ((1, -1) if innen else (1,)):
            ring = lambda f, q, aus: (m0 + f * cs * a + aus * cs, c + f * sn * b + aus * sn, np.full(nt, d + sg * q))
            R = [(m0 + cs / m, c + sn / m, np.full(nt, d + sg * t))] + ([] if lmlib.GROB else [ring(1, t, .055), ring(1, t + .028, .045), ring(1, t + .028, .012)]) + [ring(1, t, 0)] + ([ring(1, -t, 0)] if sg > 0 else [])
            for j, (p, q) in enumerate(zip(R, R[1:])):
                S, Y, Dq = (np.stack([p[z], q[z]], 1) for z in range(3))
                Y = Y + yb(S)
                nn = np.zeros(S.shape + (3,))
                if j == 0 or j == 2 and not lmlib.GROB:
                    nn[..., 2] = sg
                else:
                    e = 1 if j == 1 and not lmlib.GROB else -1
                    nn[..., 0], nn[..., 1] = e * cs[:, None], e * sn[:, None]
                V, N = w.map(S, Y, Dq, nn)
                g.grid('Stone', V, N, np.stack([S, Y], -1), age=alt - .10 * (i % 5 == 2), ash=0)


def wandstueck(g, w, s0, s1, ya, yb, d, alt=.60, n=1, ops=()):
    """Quaderwand unter einem schrägen Lauf; ya fest, yb(s) Oberkante"""
    if ops:
        x = s0
        for o in sorted(ops, key=lambda o: o.a):
            S = np.linspace(x, o.a, 3)
            g.between(w, S, np.full_like(S, ya), np.array([yb(q) for q in S]), d, 'Stone', age=alt, ash=1.0)
            S = o.ss()
            g.between(w, S, o.hi(S), np.array([yb(q) for q in S]), d, 'Stone', age=alt, ash=1.0)
            if o.y0 > ya:
                g.between(w, S, np.full_like(S, ya), o.lo(S), d, 'Stone', age=alt, ash=1.0)
            x = o.b
        s0 = x
    S = np.linspace(s0, s1, n + 2)
    g.between(w, S, np.full_like(S, ya), np.array([yb(q) for q in S]), d, 'Stone', age=alt, ash=1.0)


def stufen(g, w, s0, s1, y0, y1, d0, d1, n, alt=.45):
    """n Steigungen von s0 (unten) nach s1 (oben) quer zur Laufrichtung zwischen d0 und d1"""
    h, t = (y1 - y0) / n, (s1 - s0) / n
    v = 1 if t > 0 else -1
    for i in range(n):
        a = s0 + t * i
        e = a + t + v * .04 if i < n - 1 else a + t
        g.box(w, min(a, e), max(a, e), y0 + h * i - (.02 if i else .5), y0 + h * (i + 1), d0, d1, 'Stone', faces='tl' if v > 0 else 'tr', age=alt + .06 * (i % 3), ash=0)


def freitreppe(g):
    w = S_
    k = dict(age=.60, ash=1.0)
    B1, B2 = 4.31, 5.55                                    # Oberkanten der Podestbrüstungen
    for q in (-1, 1):
        s = lambda a: SM + q * a
        so = lambda a, b: (min(s(a), s(b)), max(s(a), s(b)))
        # --- unterer Lauf: 17 Steigungen vom Antritt nach außen
        stufen(g, w, s(3.25), s(8.40), Y0, YZ, DI + .22, DA - .22, 17)
        ra = lambda x: Y0 + (YZ - Y0) * np.clip((abs(x - SM) - 3.25) / 5.15, 0, 1)
        a, b = so(3.5, 8.40)
        for d, dn in ((DA, 1), (DI, -1)):
            if dn > 0:
                wandstueck(g, w, a, b, FUSS, lambda x: float(ra(x)) + .16, DA, .60)
            else:
                ww = Wand([w.xz(b, DI), w.xz(a, DI)])
                wandstueck(g, ww, 0, b - a, FUSS, lambda x: float(ra(b - x)) + .16, 0, .66)
            ya, yb_ = float(ra(a)), float(ra(b))
            bruestung(g, w, a, ya + .16, b, yb_ + .02 + .0, d - dn * .14)
        # Antrittspfosten mit Putto
        for d in (DA - .14, DI + .14):
            pfeiler(g, w, s(3.2), d, .62, FUSS, 1.95 if d > 7 else 1.70)
        x, z = w.xz(s(3.2), DA - .14)
        g.fig('jo_putto_kruke' if q > 0 else 'jo_putto_hut', x, 1.95, z, w.yaw(0) - q * .25, 1.35)
        # --- Wendepodest
        a, b = so(8.40, 11.6)
        g.rect(w, a, b, FUSS, YZ + .02, DA, 'Stone', **k)
        g.box(w, a, b, YZ - .25, YZ, DP, DA - .02, 'Stone', faces='t', age=.55, ash=0)
        gurtstreifen(g, w, a, b, YZ - .10, DA)
        for u, v in ((8.62, 9.80), (10.10, 11.30)):
            bruestung(g, w, *(lambda r: (r[0], YZ, r[1], YZ))(so(u, v)), DA - .14, h=B1 - YZ)
        for u in (8.45, 9.95, 11.45):
            pfeiler(g, w, s(u), DA - .14, .30, YZ - .05, B1 + .03, kopf=False)
        # Außenseite: eine Wand quer zur Front, von der Front zurück zum Haus
        sw = Wand([w.xz(s(11.6), DA), w.xz(s(11.6), 0)] if q > 0 else [w.xz(s(11.6), 0), w.xz(s(11.6), DA)])
        t = (lambda d: DA - d) if q > 0 else (lambda d: d)
        st = lambda u, v: (min(t(u), t(v)), max(t(u), t(v)))
        hi = lambda x: float(np.interp(x if q < 0 else DA - x, [0, DO, DP, DA], [YP, YP, YZ, YZ]))
        for u, v in ((0, DO), (DO, DP), (DP, DA)):
            wandstueck(g, sw, *st(u, v), FUSS, lambda x: hi(x) + .02, 0, .60)
        for u, v, yu, yv in ((.30, DO, YP, YP), (DO + .10, DP - .05, YP - .02, YZ + .02), (DP + .25, DA - .32, YZ, YZ)):
            p, e = (t(v), t(u)) if q > 0 else (t(u), t(v))
            yp, ye = (yv, yu) if q > 0 else (yu, yv)
            bruestung(g, sw, p, yp, e, ye, -.14, h=B2 - YP)
        for d, y in ((DO, YP), (DP, YZ), (.16, YP)):
            pfeiler(g, sw, t(d), -.14, .30, y - .05, y + (B2 - YP) + .03, kopf=False)
        # --- kurzer Lauf zum Haus hin: sieben Steigungen quer zur Front
        n = 7
        h, tr = (YP - YZ) / n, (DP - DO) / n
        ax, bx = so(8.62, 11.36)
        for i in range(n):
            d1 = DP - tr * i
            g.box(w, ax, bx, YZ + h * i - .02, YZ + h * (i + 1), DO - .02 if i == n - 1 else d1 - tr - .04, d1, 'Stone', faces='ft', age=.50, ash=0)
        # innere Brüstung am kurzen Lauf und seine Wand zum Vorhof
        iw = Wand([w.xz(s(8.40), DA - 2.5), w.xz(s(8.40), DO)] if q < 0 else [w.xz(s(8.40), DO), w.xz(s(8.40), DA - 2.5)])
        ti = (lambda d: DI - d) if q < 0 else (lambda d: d - DO)
        hi2 = lambda x: float(np.interp(DI - x if q < 0 else DO + x, [DO, DP, DI], [YP, YZ, YZ]))
        wandstueck(g, iw, 0, iw.L, FUSS, lambda x: hi2(x) + .02, 0, .70, n=5)
        p, e = sorted((ti(DP - .05), ti(DO + .12)))
        bruestung(g, iw, p, hi2(p), e, hi2(e), -.14, h=B2 - YP)
        pfeiler(g, iw, ti(DP + .12), -.14, .30, YZ - .05, B1 + .03, kopf=False)
        # --- oberes Podest
        g.box(w, ax - .22 if q > 0 else ax, bx + .22 if q < 0 else bx, YP - .3, YP, 0, DO, 'Stone', faces='t', age=.5, ash=0)
        # --- oberer Lauf an der Wand entlang zum Altan
        stufen(g, w, s(8.40), s(2.72), YP, YA, 0, DO - .22, 17)
        rb = lambda x: YP + (YA - YP) * np.clip((8.40 - abs(x - SM)) / 5.68, 0, 1)
        a, b = so(2.66, 8.40)
        O = [Op(s(4.12), 1.70, 1.75, 5.42 - .85, 'arch'), Op(s(6.55), 1.50, 1.75, 4.10 - .75, 'arch')]
        wandstueck(g, w, a, b, FUSS, lambda x: float(rb(x)) + .14, DO, .60, ops=O)
        for o in O:
            g.raum = 5
            g.fenster(w, o, .42, d=DO, frame=[(.20, 0), (.20, .05), (.15, .08), (.05, .08), (0, .04)], cols=4, rows=5, bar=.028, rahmen=.07, glas='GlasHaus', holz='FensterOliv', age=.62, ash=0)
            sprossen(g, w, o, DO - .39, [(o.c, o.y0, o.top)], [o.y1])
            g.raum = 0
            schlussstein(g, w, o.c, o.top + .02, o.top + .46, .40, .28, d=.16, alt=.6, d0=DO)
            g.box(w, o.a - .25, o.b + .25, o.y0 - .18, o.y0, DO, DO + .14, age=.75, ash=0)
        bruestung(g, w, a, float(rb(a)) + .06, b, float(rb(b)) + .06, DO - .14, h=1.05)
        g.sweep('Stone', [(a, float(rb(a)) - .08), (b, float(rb(b)) - .08)], [(-.10, 0), (-.06, .04), (.06, .07), (.12, .07), (.14, 0)], w=w, plane='v', base=DO, age=.85, ash=0)
        pfeiler(g, w, s(8.52), DO - .14, .30, YP - .05, B2 + .06, kopf=False)
        # Kollision: schräge Laufflächen, Podeste, Außenwände
        rampe(g, w, s(3.25), s(8.40), Y0, YZ, DI, DA)
        rampe(g, w, s(8.40), s(11.6), YZ, YZ, DP, DA)
        rampe(g, w, s(8.40), s(11.6), YP, YP, 0, DO)
        rampe(g, w, s(8.40), s(2.7), YP, YA, 0, DO)
        P = [w.xz(s(8.40), DO), w.xz(s(11.6), DO), w.xz(s(11.6), DP), w.xz(s(8.40), DP)]
        g.col += [(P[0][0], YP, P[0][1]), (P[1][0], YP, P[1][1]), (P[2][0], YZ, P[2][1]), (P[0][0], YP, P[0][1]), (P[2][0], YZ, P[2][1]), (P[3][0], YZ, P[3][1])]
        for p, e, y in (((3.4, DA), (8.4, DA), None), ((8.4, DA), (11.6, DA), B1), ((11.6, DA), (11.6, DP), B1), ((11.6, DP), (11.6, 0), B2), ((3.4, DI), (8.4, DI), None), ((8.4, DI), (8.4, DO), B1), ((8.4, DO), (2.66, DO), B2)):
            p0, p1 = w.xz(s(p[0]), p[1]), w.xz(s(e[0]), e[1])
            u, v = (1.5, B1) if y is None else (y, y)
            if (p[1], e[1]) == (DO, DO):
                u, v = B2, 8.5
            g.col += [(p0[0], FUSS, p0[1]), (p1[0], FUSS, p1[1]), (p1[0], v, p1[1]), (p0[0], FUSS, p0[1]), (p1[0], v, p1[1]), (p0[0], u, p0[1])]
    altan(g, w)


def rampe(g, w, s0, s1, y0, y1, d0, d1):
    P = [w.xz(s0, d0), w.xz(s1, d0), w.xz(s1, d1), w.xz(s0, d1)]
    Y = (y0, y1, y1, y0)
    q = [(p[0], y, p[1]) for p, y in zip(P, Y)]
    g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def gurtstreifen(g, w, s0, s1, y, d):
    g.sweep('Stone', w.teil(s0, s1, d), [(0, y - .06), (.05, y - .03), (.08, y + .02), (.08, y + .10), (.04, y + .13), (0, y + .14)], caps=True, age=.88, ash=0)


def pfeiler(g, w, s, d, br, y0, y1, kopf=True, alt=.70):
    """Brüstungspfeiler; kopf: mit Fuß und Karnies unter der Figur"""
    h = br / 2
    P = [(s - h, d - h), (s - h, d + h), (s + h, d + h), (s + h, d - h)]
    if kopf:
        g.sweep('Stone', P, [(.06, y0), (.06, .62), (.02, .70), (0, .72), (0, y1 - .26), (.03, y1 - .22), (.08, y1 - .14), (.08, y1 - .04), (.05, y1), (-h * .98, y1 + .01)], w=w, closed=True, age=alt, ash=0)
    else:
        h += .02
        P = [(s - h, d - h), (s - h, d + h), (s + h, d + h), (s + h, d - h)]
        g.sweep('Stone', P, [(0, y0), (0, y1 - .16), (.05, y1 - .12), (.06, y1 - .03), (.02, y1), (-h * .98, y1 + .01)], w=w, closed=True, age=alt, ash=0)


def altan(g, w):
    """Mitte der Freitreppe: Bogenportal, Eckpfeiler mit Kartuschen, Austritt mit Brüstung und Puttenpaaren"""
    F, h = 3.55, 2.66
    o = Op(SM, 2.90, Y0, 5.05, 'arch', n=20)
    of = Op(SM, 2.90, FUSS, 5.05, 'arch', n=20)
    k = dict(age=.58, ash=1.0)
    g.panel(w, SM - h, SM + h, FUSS, 7.40, [of], F, 'Stone', **k)
    for q in (-1, 1):
        x = SM + q * h
        s0 = Wand([w.xz(x, F), w.xz(x, DO - .4)] if q > 0 else [w.xz(x, DO - .4), w.xz(x, F)])
        g.rect(s0, 0, s0.L, FUSS, 7.40, 0, 'Stone', **k)
        # Eckpfeiler mit Sockel, Kämpfer und Kartusche
        a, b = sorted((SM + q * 1.98, SM + q * (h + .02)))
        g.box(w, a, b, FUSS, 1.02, F, F + .20, 'Stone', age=.75, ash=1.0)
        g.sweep('Stone', w.teil(a, b, F), [(.20, 1.02), (.16, 1.10), (.09, 1.14), (.09, 1.15)], caps=False, age=.85, ash=0)
        g.box(w, a, b, 1.10, 5.92, F, F + .09, 'Stone', faces='flr', age=.55, ash=1.0)
        g.sweep('Stone', w.teil(a, b, F), [(.09, 5.90), (.12, 5.95), (.17, 6.02), (.17, 6.10), (.09, 6.12)], caps=True, age=.75, ash=0)
        xx, zz = w.xz((a + b) / 2, F + .06)
        g.fig('kartusche', xx, 6.12, zz, w.yaw(SM), 1.22)
    # Archivolte mit Kämpfern und Schlussstein
    g.sweep('Stone', o.contour()[1:-1], [(.42, F), (.42, F + .10), (.36, F + .15), (.28, F + .15), (.24, F + .10), (.10, F + .10), (.07, F + .06), (0, F + .05), (0, F - .75)], w=w, plane='v', caps=True, age=.58, ash=0)
    for q in (-1, 1):
        a, b = sorted((SM + q * 1.45, SM + q * 1.90))
        g.box(w, a, b, Y0 - 1, 4.82, F - .75, F + .10, 'Stone', faces='flr', c=.0, age=.60, ash=1.0)
        g.sweep('Stone', [(a, F - .75), (a, F + .10), (b, F + .10), (b, F - .75)], [(0, 4.80), (.05, 4.84), (.10, 4.92), (.10, 5.02), (.06, 5.05), (-.1, 5.06)], w=w, age=.75, ash=0)
    schlussstein(g, w, SM, 6.46, 7.24, .62, .42, d=.30, alt=.60, d0=F)
    x, z = w.xz(SM, F + .26)
    g.fig('maske', x, 6.52, z, w.yaw(SM), .66)
    # Glastüren im Bogen: dunkle Pfosten, Kämpfer, seitliche Standflügel; darüber die blaue Leuchtschrift
    d = F - .75
    g.raum = 5
    sx = o.ss()
    g.between(w, sx, o.lo(sx), o.hi(sx), d, 'GlasHaus', age=0, ash=0)
    g.raum = 0
    g.sweep('Eisen', o.contour(), [(0, d + .10), (-.08, d + .10), (-.08, d)], w=w, plane='v', **N0)
    for x_ in (-.62, 0, .62):
        g.box(w, SM + x_ - .035, SM + x_ + .035, Y0, 2.75, d, d + .08, 'Eisen', faces='flr', **N0)
    for y in (2.75, 5.05):
        g.box(w, o.a, o.b, y - .06, y + .06, d, d + .12, 'Eisen', faces='ftb', **N0)
    for y, t in ((3.55, 'VERKEHRS'), (3.12, 'MUSEUM')):
        schrift(g, w, SM, y, .27, t, d + .13, mat='SchriftBlau', dick=.17)
    # Decke der Halle, Schwelle
    g.box(w, SM - 1.6, SM + 1.6, FUSS, Y0 + .02, d - .1, F + .25, 'Granit', faces='ftlr', **N0)
    # Altangesims und Boden
    P = [(SM - h, 0), (SM - h, F), (SM + h, F), (SM + h, 0)]
    g.sweep('Stone', P, [(0, 7.36), (.05, 7.40), (.08, 7.46), (.18, 7.52), (.20, 7.56), (.20, 7.64), (.14, 7.69), (-.2, 7.71)], w=w, age=.88, ash=0)
    g.box(w, SM - h, SM + h, YA - .2, YA, 0, F - .05, 'Stone', faces='t', age=.5, ash=0)
    rampe(g, w, SM - h, SM + h, YA, YA, 0, F)
    B = 8.62
    for q in (-1, 1):
        c = SM + q * (h - .24)
        pfeiler_breit(g, w, c, F - .24, .74, 7.68, B + .04)
        x, z = w.xz(c, F - .24)
        g.fig('jo_putten_a' if q < 0 else 'jo_putten_b', x, B + .04, z, w.yaw(SM), 1.36)
    pfeiler(g, w, SM, F - .20, .26, 7.66, B, kopf=False)
    bruestung(g, w, SM - h + .60, 7.60, SM - .14, 7.60, F - .20, h=B - 7.62)
    bruestung(g, w, SM + .14, 7.60, SM + h - .60, 7.60, F - .20, h=B - 7.62)
    p = [w.xz(SM + a, b) for a, b in ((-h, DO), (-h, F), (h, F), (h, DO))]
    for a, b, y0 in ((p[0], p[1], FUSS), (p[2], p[3], FUSS), (p[1], p[2], FUSS)):
        g.col += [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], B, b[1]), (a[0], y0, a[1]), (b[0], B, b[1]), (a[0], B, a[1])]


def pfeiler_breit(g, w, s, d, br, y0, y1):
    h = br / 2
    P = [(s - h, d - h), (s - h, d + h), (s + h, d + h), (s + h, d - h)]
    g.sweep('Stone', P, [(.04, y0), (.04, y0 + .10), (0, y0 + .14), (0, y1 - .18), (.05, y1 - .13), (.07, y1 - .04), (.04, y1), (-h * .98, y1 + .01)], w=w, closed=True, age=.78, ash=0)


# ---------------------------------------------------------------- Ost- und Westfront
def langseite(g, w, achsen, nische, ecke, rohre, ohne_eg=(), tor=None, aussen=()):
    """Ost- oder Westfront: Normalachsen, Nischenfeld neben der Südecke, Rankentafeln zwischen den Halbgeschossfenstern"""
    eg, og, mz = list(aussen), [], []
    for s in achsen:
        if s != tor and s not in ohne_eg:
            eg.append(eg_fenster(g, w, s))
        og.append(og_fenster(g, w, s))
        mz += mezzanin(g, w, s)
    if tor is not None:
        eg.append(portal_(g, w, tor, -.42, offen=True, tiere=('jo_pferd', 'jo_baer')))
    ni = Op(nische, 1.72, 9.32, 11.86, 'arch', n=14)
    lochwand(g, w, 0, w.L, SOCK - .02, 7.10, eg, mat=PQ, **KR)
    lochwand(g, w, 0, w.L, 7.40, 17.72, og + mz + [ni], mat=PC, **KP)
    nischenfeld(g, w, nische, ni)
    # Rankentafeln und Wandfelder zwischen den Achsen
    A = sorted(achsen)
    for p, q in zip(A, A[1:]):
        c = (p + q) / 2
        if q - p < 6.0 or True:
            rankentafel(g, w, c)
        rahmen_(g, w, p + 2.02, q - 2.02, 9.05, 13.75, br=.07, t=.022)
    for a, b in ecke:
        rahmen_(g, w, a, b, 9.05, 13.70, br=.07, t=.022)
        rahmen_(g, w, a, b, 15.35, 17.45, br=.07, t=.022)
    for s in rohre:
        rohr(g, w, s, -.3, 18.45, .13, .062, 'RohrBraun')
    return ni


def nischenfeld(g, w, s, o):
    """Feld neben der Südecke: Standbild in der Nische, darüber Medaillon, darunter vergoldete Rahmenkartusche"""
    for a in (s - 2.05, s + 2.05):                       # Lisenen fassen das Feld ein
        g.box(w, a - .16, a + .16, 7.42, 17.70, 0, .05, PC, faces='flr', **KP)
    g.nische(w, o, .72, mat=PC, **KP)
    g.sweep(PC, o.contour()[1:-1], [(.22, 0), (.22, .06), (.16, .09), (.05, .09), (0, .04)], w=w, plane='v', **KP)
    for q in (-1, 1):
        a = s + q * (.86 + .13)
        g.box(w, a - .13, a + .13, 9.32, 11.72, 0, .07, PC, faces='flr', **KP)
        g.box(w, a - .17, a + .17, 11.72, 11.92, 0, .11, PC, **KP)
    schlussstein(g, w, s, 12.66, 13.22, .42, .28, d=.18, alt=.32, mat=PC)
    x, z = w.xz(s, .02)
    g.fig('jo_palmette', x, 13.18, z, w.yaw(s), .62, PC)
    # Konsole: Platte, Kehle, Blattkelch
    P = [(s - 1.10, 0), (s - 1.10, .52), (s + 1.10, .52), (s + 1.10, 0)]
    g.sweep(PC, P, [(-.50, 8.86), (-.20, 8.94), (-.05, 9.06), (0, 9.10), (0, 9.22), (.05, 9.26), (.05, 9.32), (-.3, 9.33)], w=w, **KP)
    g.box(w, s - 1.12, s + 1.12, 9.24, 9.325, -.1, .54, PC, faces='t', **KP)
    for i in range(5):
        a = -.72 + .36 * i
        _, n = w.at(np.array([s]))
        n = n[0]
        p = w.xz(s + a * .55, .10)
        g.leaf((p[0], 8.18, p[1]), np.array([n[0], 0, n[1]]), np.array([0, 1, 0]), .80, .42, .26, PC, nu=4, nv=6, **KP)
    g.lathe(PC, (s, .06), [(.02, 7.98), (.12, 8.04), (.14, 8.12), (.10, 8.20), (.30, 8.50), (.62, 8.86)], 12, 0, 180, w=w, **KP)
    x, z = w.xz(s, -.16)
    g.fig('jo_nische', x, 9.32, z, w.yaw(s), 2.55, PC)
    # Medaillon im oberen Feld
    rahmen_(g, w, s - 1.80, s + 1.80, 14.95, 17.55, br=.10, t=.035)
    medaillon_(g, w, s, 16.22, .62, 0, 'jo_profil_b')
    for q in (-1, 1):
        rahmen_(g, w, *sorted((s + q * .85, s + q * 1.62)), 15.25, 17.2, br=.06, t=.022)
    # vergoldete Kartusche im Erdgeschoss
    x, z = w.xz(s, .03)
    g.fig('kartusche', x, 4.25, z, w.yaw(s), 1.30, 'Gold')
    g.box(w, s - 1.25, s + 1.25, 3.82, 3.94, 0, .12, PC, **KP)


# ---------------------------------------------------------------- Seiten zum Stallhof
def hofseite(g):
    w, (m, br, v) = F_, RIS_H
    a, b = m - br / 2, m + br / 2
    eg, og, mz = [], [], []
    for i in (0, 6):
        s = HA[i]
        o = Op(s, 3.05, FUSS, 3.66, 'arch', n=18)
        bossenbogen(g, w, s, 0, .3, 3.66, 1.525, br=.52, n=15, alt=.45, schluss=.10, zahn=.05)
        g.sweep('Stone', Op(s, 3.05, .3, 3.66, 'arch', n=18).contour(), [(0, .10), (0, -.42)], w=w, plane='v', age=.6, ash=0)
        torfluegel(g, w, s, 3.05, .3, 3.66, -.40)
        x, z = w.xz(s, .10)
        g.fig('jo_hirsch', x, 5.35, z, w.yaw(s), 1.42)
        eg.append(o)
    for s in (HA[1], HA[5]):
        eg.append(eg_fenster(g, w, s))
    for s in (HA[2], HA[4]):
        eg.append(eg_fenster(g, w, s, 1.67, 1.71, 5.85, art='arch'))
    for s in HA:
        d = v if a < s < b else 0
        og.append(og_fenster(g, w, s, d, bank=d == 0))
        mz += mezzanin(g, w, s, d)
    p = Op(HA[3], 3.07, FUSS, 4.13, 'arch', n=18)
    lochwand(g, w, 0, a, SOCK - .02, 7.10, [o for o in eg if o.c < a], mat=PQ, **KR)
    lochwand(g, w, b, w.L, SOCK - .02, 7.10, [o for o in eg if o.c > b], mat=PQ, **KR)
    for x0, x1, d in ((0, a, 0), (a, b, v), (b, w.L, 0)):
        lochwand(g, w, x0, x1, 7.40, 17.72, [o for o in og + mz if x0 < o.c < x1], d=d, mat=PC, **KP)
    for x in (a, b):
        wangen(g, w, x - .001 if x == b else x, x if x == b else x + .001, 7.0, 17.72, 0, v, PC, faces='l' if x == a else 'r', **KP)
    for i, (p0, q0) in enumerate(zip(HA, HA[1:])):
        if i in (0, 1, 4, 5):
            rankentafel(g, w, (p0 + q0) / 2, b=1.1)
            rahmen_(g, w, p0 + 1.72, q0 - 1.72, 9.05, 13.75, br=.07, t=.022)
    # Lisenen des Mittelrisalits mit Kopf und Fuß, Gurte laufen gekröpft herum
    for c in (a + .82, b - .82):
        for y0, y1 in ((7.44, 14.12), (14.50, 14.96), (15.18, 17.70)):
            g.box(w, c - .72, c + .72, y0, y1, v, v + .06, PC, faces='flrt', **KP)
        rahmen_(g, w, c - .46, c + .46, 9.05, 13.72, v + .06, br=.07, t=.022)
        rahmen_(g, w, c - .46, c + .46, 15.40, 17.30, v + .06, br=.07, t=.022)
    hofportal(g, w, HA[3], a, b, v, p)
    for x in (a - .22, b + .22):
        rohr(g, w, x, 0, 18.45, .13, .062, 'RohrBraun')


def hofportal(g, w, s, a, b, v, p):
    """Sandsteinportal mit Balkon auf Doppelkonsolen"""
    k = dict(age=.42, ash=1.0)
    d = v + .06
    g.panel(w, a, b, FUSS, 7.66, [p], d, 'Stone', **k)
    wangen(g, w, a, b, FUSS, 7.66, 0, d, 'Stone', age=.45, ash=0)
    o = Op(s, 3.07, .2, 4.13, 'arch', n=18)
    g.sweep('Stone', o.contour(), [(.36, d), (.36, d + .06), (.30, d + .10), (.10, d + .10), (.06, d + .05), (0, d + .04), (0, -.45)], w=w, plane='v', caps=True, age=.42, ash=0)
    # Tür: untere Hälfte Eiche mit rundbogiger Schlupftür, Oberlicht mit Rautengitter
    m, y = 'TuerHolz', 4.13
    kk = dict(age=.25, ash=0)
    g.rect(w, o.a, o.b, .2, y, -.42, m, **kk)
    g.box(w, o.a, o.b, y - .10, y + .10, -.42, -.27, m, faces='ftb', **kk)
    for q in (-1, 1):
        for u, e in ((.35, 1.35), (1.50, 3.85)):
            x0, x1 = sorted((s + q * .72, s + q * 1.42))
            g.sweep(m, [(x0, .2 + u), (x0, .2 + e - .1), (x1, .2 + e - .1), (x1, .2 + u)], [(0, -.42), (0, -.36), (-.05, -.35), (-.09, -.40), (-.15, -.37), (-.17, -.37)], w=w, plane='v', closed=True, **kk)
        g.box(w, s + q * .60 - .06, s + q * .60 + .06, .2, y - .1, -.42, -.32, m, faces='flr', **kk)
    t = Op(s, .98, .3, 2.35, 'arch', n=10)
    g.sweep(m, t.contour(), [(.07, -.42), (.07, -.35), (0, -.34), (-.03, -.39)], w=w, plane='v', **kk)
    t = Op(s, .62, 1.45, 2.20, 'arch', n=10)
    g.sweep(m, t.contour(), [(.03, -.42), (.03, -.37), (-.03, -.37), (-.05, -.42)], w=w, plane='v', **kk)
    g.scheibe(w, s, 3.10, [(.13, -.42), (.13, -.36), (.05, -.33), (0, -.33)], 12, m, **kk)
    g.raum = 5
    ob = Op(s, 3.07, y + .10, y + .101, 'arch', n=18)
    sx = ob.ss()
    g.between(w, sx, np.full_like(sx, y + .1), ob.hi(sx), -.42, 'GlasHaus', age=0, ash=0)
    g.raum = 0
    g.box(w, s - .05, s + .05, y, 5.7, -.42, -.32, m, faces='flr', **kk)
    vor, g.grp = g.grp, 'nah'
    for i in range(-11, 12):
        for q in (-1, 1):
            P = [(s + i * .28 + q * e, y + .1 + e) for e in np.linspace(0, 1.55, 24)]
            P = [c for c in P if math.hypot(c[0] - s, c[1] - y) < 1.50]
            if len(P) > 1:
                g.sweep('Eisen', [P[0], P[-1]], [(.009, -.395), (.009, -.38), (-.009, -.38), (-.009, -.395)], w=w, plane='v', **N0)
    g.grp = vor
    x, z = w.xz(s, d + .03)
    g.fig('kartusche', x, 5.72, z, w.yaw(s), 1.90)
    # Doppelkonsolen und Balkon
    for c in (a + .55, a + 1.38, b - 1.38, b - .55):
        volutenkonsole(g, w, c, 5.35, 7.05, .42, .82, d, 'Stone', dict(age=.45, ash=0))
    for c in (a + .965, b - .965):
        g.sweep('Stone', [(c - .80, d), (c - .80, d + .88), (c + .80, d + .88), (c + .80, d)], [(0, 7.05), (.03, 7.09), (.03, 7.20), (-.02, 7.22), (-.02, 7.60), (.04, 7.66)], w=w, age=.45, ash=0)
        g.box(w, c - .8, c + .8, 7.04, 7.06, d, d + .88, faces='b', age=.5, ash=0)
    P = [(a, d), (a, d + .92), (b, d + .92), (b, d)]
    g.sweep('Stone', P, [(-.9, 7.64), (.04, 7.64), (.10, 7.70), (.14, 7.78), (.14, 7.88), (.08, 7.92), (-.3, 7.94)], w=w, age=.75, ash=0)
    g.box(w, a, b, 7.80, 7.93, d - .1, d + .9, 'Stone', faces='t', age=.6, ash=0)
    for u, e in ((a, a + 1.35), (b - 1.35, b)):
        g.sweep('Stone', [(u, d), (u, d + .88), (e, d + .88), (e, d + .60)], [(0, 7.90), (0, 8.72), (.05, 8.76), (.07, 8.82), (.05, 8.89), (-.25, 8.90)], w=w, age=.60, ash=0)
        g.box(w, u, e, 8.86, 8.895, d + .5, d + .9, 'Stone', faces='t', age=.85, ash=0)
        g.rect(Wand([w.xz(e, d + .6), w.xz(u + .25, d + .6)]), 0, e - u - .25, 7.9, 8.86, 0, 'Stone', age=.6, ash=0)
    bruestung(g, w, a + 1.35, 7.90, b - 1.35, 7.90, d + .74, h=.99, alt=.55)
    g.box(w, o.a - .1, o.b + .1, FUSS, .2, -.5, d + .25, 'Granit', faces='ftlr', **N0)


RT, RB, RD = 3.1, 6.30, -.14                             # Nische hinter dem Arkadenbogen: Tiefe, Breite, Bodenhöhe


def ostfluegel(g):
    """Ostflügel: Westseite zum Stallhof mit zwei Achsen wie am Westflügel; unten greift die Arkade des Langen Gangs mit einem Bogen
    herüber (Modell langer_gang), dahinter liegt eine Nische mit der Durchfahrt"""
    w = H_
    ops, hi = [], []
    for s in (2.75, 9.45):
        fensterachse(g, w, s, hi, blind=True)
    for a, b in ((.22, .98), (4.60, 7.60), (11.30, w.L - .30)):
        for y0, y1 in ((8.95, 13.95), (14.15, 14.85), (15.05, 17.45)):
            rahmen_(g, w, a, b, y0, y1, br=.06, t=.022)
    o = Op(8.45, .90, 1.30, 2.65)
    g.fenster(w, o, .32, frame=FM_, mat=PC, cols=2, rows=3, bar=.028, rahmen=.065, glas='GlasHaus', holz='FensterOliv', **KP)
    ops.append(o)
    t = Op(9.95, .98, FUSS, 2.40)
    g.sweep(PC, [(t.a, .0), (t.a, t.y1), (t.b, t.y1), (t.b, .0)], [(.14, 0), (.14, .05), (0, .04), (0, -.28)], w=w, plane='v', **KP)
    tuer(g, w, t.c, t.w, .20, t.y1, -.26, 1, 3, 'TuerDunkel')
    g.box(w, t.a, t.b, FUSS, .20, -.28, .30, 'Granit', **N0)
    ops.append(t)
    x = Op(11.95, .50, 1.55, 2.20)
    g.fenster(w, x, .28, frame=FM_, mat=PC, cols=1, rows=1, bar=.03, rahmen=.06, glas='GlasHaus', holz='FensterOliv', **KP)
    ops.append(x)
    g.box(w, 9.15, 10.95, 2.90, 2.95, 0, .85, 'Zink', **N0)       # Vordach über der Tür, zwei Wandleuchten
    for s in (9.15, 10.95):
        g.box(w, s - .07, s + .07, 2.25, 2.52, 0, .12, 'Eisen', **N0)
    lochwand(g, w, RB - .1, w.L, SOCK - .02, 7.10, ops, mat=PQ, **KR)
    g.rect(w, 0, RB - .1, 7.0, 7.10, 0, PQ, **KR)
    lochwand(g, w, 0, w.L, 7.40, 17.72, hi, mat=PC, **KP)
    durchgang(g)
    for q in (G_, D_):
        if q is G_:
            g.rect(q, 0, q.L, SOCK - .02, 7.10, 0, PQ, **KR)
        g.rect(q, 0, q.L, 7.40, 17.72, 0, PC, **KP)
    rahmen_(g, D_, .9, D_.L - .9, 9.0, 13.7, br=.09, t=.03)
    rahmen_(g, D_, .9, D_.L - .9, 15.35, 17.4, br=.09, t=.03)


def fensterachse(g, w, s, F, blind=False):
    """gekuppelte Fenster in zwei Reihen, dazwischen Relief mit Pferdekopf und Putten; blind = unten nur geputzte Felder"""
    if blind:
        for q in (-1, 1):
            rahmen_(g, w, s + q * .92 - .76, s + q * .92 + .76, 8.98, 12.05, br=.08, t=.03)
    else:
        F += gekuppelt(g, w, s, 8.80, 11.95, 5)
        g.box(w, s - 1.85, s + 1.85, 8.48, 8.62, 0, .10, PC, **KP)
    F += gekuppelt(g, w, s, 14.25, 16.65, 4)
    rahmen_(g, w, s - 1.72, s + 1.72, 8.62, 12.13, 0, .10, .04)
    rahmen_(g, w, s - 1.72, s + 1.72, 12.28, 13.98, 0, .09, .035)
    rahmen_(g, w, s - 1.72, s + 1.72, 14.10, 16.80, 0, .10, .04)
    for nm, dx, y, h in (('jo_pferd', 0, 12.46, 1.30), ('jo_putto_hut', -1.05, 12.36, 1.42), ('jo_putto_kruke', 1.05, 12.36, 1.42)):
        x, z = w.xz(s + dx, .02 if dx == 0 else .06)
        g.fig(nm, x, y, z, w.yaw(s), h, PC)
    for q in (-1, 0, 1):
        x, z = w.xz(s + q * 1.12, .02)
        g.fig('jo_medgehaenge', x, 16.88, z, w.yaw(s), .78, PC)


def durchgang(g):
    """Durchfahrt vom Jüdenhof in den Stallhof: kurze Tonne, dann die Nische, in die auch der Bogengang mündet"""
    a = np.array(O_.xz(TOR, -.42))
    _, n = O_.at(np.array([TOR]))
    n = -n[0]
    p, t = H_.p[0], H_.t[0]                                # Schnitt der Achse mit der Westseite des Flügels
    u, s = np.linalg.solve(np.array([[n[0], -t[0]], [n[1], -t[1]]]), p - a)
    s = float(s)
    b = np.array(H_.xz(s, -RT))
    INFO['tor'] = (tuple(a), tuple(b), s)
    o = Op(0, 3.05, FUSS, 3.58, 'arch', n=18)
    tonne(g, a, b, o, FUSS + .7, FUSS + .7, alt=(.55, .62))
    k = dict(age=.40, ash=0)
    # Rückwand der Nische, von der Schräge des Bogengangs bis zur Südwand
    tief = .889                                          # Tiefe je Meter entlang der Schräge
    R = Wand([H_.xz(-.458 / tief * RT, -RT), H_.xz(RB, -RT)])
    r0 = s + .458 / tief * RT
    e = Op(r0, 3.05, FUSS, 3.58, 'arch', n=18)
    bossenbogen(g, R, r0, 0, -.2, 3.58, 1.525, br=.42, n=13, alt=.55, schluss=.08, zahn=.04)
    f = Op(R.L - .95, .90, 1.20, 2.95)
    g.raum = 2
    g.fenster(R, f, .25, frame=FM_, mat=PC, cols=2, rows=4, bar=.03, rahmen=.06, glas='GlasHaus', holz='Eisen', **k)
    g.raum = 0
    lochwand(g, R, 0, R.L, FUSS, 6.55, [e, f], mat='PutzWeiss', **k)
    # Öffnung zum Bogengang in der Schräge
    I = Wand([D_.xz(D_.L), D_.xz(D_.L - RT / tief)])
    d = Op(2.62, 1.60, FUSS, 3.4, 'arch', n=16)
    g.panel(I, 0, I.L, FUSS, 6.55, [d], 0, 'PutzWeiss', **k)
    g.panel(Wand([I.xz(I.L), I.xz(0)]), 0, I.L, FUSS, 6.55, [Op(I.L - d.c, d.w, d.y0, d.y1, 'arch', n=16)], .01, 'PutzWeiss', **k)      # Seite zum Bogengang, durch die Arkade sieht man sie von weitem
    g.rect(Wand([H_.xz(RB, -RT), H_.xz(RB, -.01)]), 0, RT - .01, FUSS, 6.55, 0, 'PutzWeiss', **k)
    P = [H_.xz(0, .0), H_.xz(RB, .0), H_.xz(RB, -RT), H_.xz(-.458 / tief * RT, -RT)]
    g.poly('PutzWeiss', [(q[0], 6.54, q[1]) for q in P], n=(0, -1, 0), **k)
    g.poly('Pflaster', [(q[0], RD, q[1]) for q in P], n=(0, 1, 0), age=.5, ash=1.0)
    g.poly('Pflaster', [(q[0], y, q[1]) for q, y in ((O_.xz(TOR - 1.52, 0), -.51), (O_.xz(TOR + 1.52, 0), -.51), (H_.xz(s - 1.52, -RT), RD), (H_.xz(s + 1.52, -RT), RD))], n=(0, 1, 0), age=.5, ash=1.0)
    # offenes Gittertor an der Rückwand
    for i in range(12):
        x = r0 + 1.62 + .115 * i
        if x < R.L - 1.5:
            g.box(R, x - .012, x + .012, RD + .05, 2.55, .10, .125, 'Eisen', faces='flr', **N0)
    for y in (.0, 1.2, 2.45):
        g.box(R, r0 + 1.58, min(R.L - 1.5, r0 + 2.95), y - .02, y + .02, .095, .13, 'Eisen', **N0)
    # Hängelaterne im Scheitel
    c = (a + b) / 2
    g.tube('Eisen', [(c[0], 5.08, c[1]), (c[0], 4.25, c[1])], .012, 4, **N0)
    g.lathe('Eisen', (c[0], c[1]), [(.02, 4.28), (.20, 4.16), (.20, 4.13), (.17, 4.12)], 6, **N0)
    g.lathe('Milchglas', (c[0], c[1]), [(.09, 3.66), (.165, 4.12)], 6, **N0)
    g.lathe('Eisen', (c[0], c[1]), [(0, 3.60), (.10, 3.63), (.10, 3.67)], 6, **N0)


HAL, TIEF = 3.13, 6.05                                  # Achse der Seitenbögen ab der Nordkante, Tiefe der Halle


def bogen_(w, s):
    return Op(s, 2.90, FUSS, 6.55 - 1.45, 'arch', n=18)


def laibung(g, w, o, tief, mat=PQ):
    """glatte Bogenlaibung ohne Gewände, Fugen laufen durch"""
    g.sweep(mat, o.contour(), [(0, 0), (0, -tief)], w=w, plane='v', caps=False, **KR)
    # im Sockelbereich Sandstein, eine Spur vor dem Putz
    for q in (-1, 1):
        x = o.c + q * (o.w / 2 - .02)
        a, b = sorted((x, x + q * .02))
        g.box(w, a, b, FUSS, SOCK - .02, -tief, .10, 'Stone', faces='l' if q > 0 else 'r', age=.55, ash=0)


def gekuppelt(g, w, s, y0, y1, reihen, k=2):
    """gekuppelte Rechteckfenster mit gemeinsamem Rahmen"""
    g.raum = 5
    O = []
    for q in (-1, 1):
        o = Op(s + q * .92, 1.28, y0, y1)
        g.fenster(w, o, .33, frame=None, mat=PC, cols=k, rows=reihen, bar=.026, rahmen=.065, glas='GlasHaus', holz='FensterOliv', **KP)
        sprossen(g, w, o, -.30, [(o.c, y0, y1)], [y0 + (y1 - y0) * .42], m=.040)
        O.append(o)
    g.raum = 0
    return O


def westfluegel(g):
    """Westflügel: unten eine nach drei Seiten offene Bogenhalle, darüber an der Nordseite Reiterrelief, Goldinschrift und Medaillon"""
    w = W_
    s = 3.25
    o = bogen_(w, s)
    laibung(g, w, o, .75)
    kreisfaecher(g, w, o)
    halle(g)
    lochwand(g, w, 0, w.L, SOCK - .02, 7.10, [o], mat=PQ, **KR)
    g.rect(w, 0, w.L, 7.40, 17.72, 0, PC, **KP)
    # Inschrift, Reiter, Medaillon
    g.box(w, s - 1.75, s + 1.75, 9.02, 10.14, 0, .05, 'Stone', age=.45, ash=0)
    rahmen_(g, w, s - 1.75, s + 1.75, 9.02, 10.14, .05, .09, .035, 'Stone', age=.55, ash=0)
    for i, (t, h) in enumerate((('ANNO', .15), ('MDLXXXVI', .15), ('RENOVATVM', .13), ('MDCCCLXXVI', .13))):
        schrift(g, w, s, 9.86 - .235 * i - (.0 if i < 2 else -.01), h, t, .085)
    rahmen_(g, w, s - 1.72, s + 1.72, 10.22, 13.95, 0, .11, .04)
    x, z = w.xz(s, .02)
    g.fig('jo_reiter', x, 10.42, z, w.yaw(s), 3.0, PC)
    rahmen_(g, w, s - 1.72, s + 1.72, 15.05, 17.45, 0, .10, .035)
    medaillon_(g, w, s, 16.25, .62, 0, 'jo_profil_d')
    for q in (-1, 1):                                    # waagrechte Leisten links und rechts des Medaillons, gerahmte Eckstreifen
        a, b = sorted((s + q * .95, s + q * 1.50))
        g.box(w, a, b, 16.21, 16.30, 0, .03, PC, faces='flrtb', **KP)
        a, b = sorted((s + q * 2.02, s + q * 2.98))
        for y0, y1 in ((8.55, 13.95), (14.15, 14.85), (15.05, 17.45)):
            rahmen_(g, w, a, b, y0, y1, br=.06, t=.022)
    # Ostseite zum Hof: Blendbogen mit Tür, offener Bogen, darüber zwei Reihen gekuppelter Fenster mit Relieffeldern
    w = N_
    s0, s1 = HAL, w.L - HAL
    b, o = bogen_(w, s0), bogen_(w, s1)
    laibung(g, w, o, .75)
    laibung(g, w, b, .30)
    kreisfaecher(g, w, b)
    kreisfaecher(g, w, o)
    t = Op(s0 + .72, 1.05, FUSS + .01, 2.30)
    g.sweep('Stone', [(t.a, 0), (t.a, t.y1), (t.b, t.y1), (t.b, 0)], [(.14, -.30), (.14, -.25), (.02, -.25), (0, -.27), (0, -.42)], w=w, plane='v', age=.4, ash=0)
    tuer(g, w, t.c, t.w, .0, t.y1, -.42, 1, 3, 'TuerDunkel')
    sx = b.ss()
    p, q = sx[sx <= t.a + 1e-6], sx[sx >= t.b - 1e-6]
    p, q = np.append(p, t.a), np.insert(q, 0, t.b)
    m = np.array([t.a] + [v for v in sx if t.a < v < t.b] + [t.b])
    hi = lambda v: np.array([float(b.hi(x)) for x in v])
    for v, u in ((p, FUSS), (q, FUSS), (m, t.y1)):
        g.between(w, v, np.full(len(v), u), hi(v), -.30, PC, **KP)
    lochwand(g, w, 0, w.L, SOCK - .02, 7.10, [b, o], mat=PQ, **KR)
    F = []
    for s in (s0, s1):
        fensterachse(g, w, s, F)
    for a, b_ in ((.24, 1.02), (s0 + 2.05, s1 - 2.05), (w.L - 1.02, w.L - .24)):
        for y0, y1 in ((8.55, 13.95), (14.15, 14.85), (15.05, 17.45)):
            rahmen_(g, w, a, b_, y0, y1, br=.06, t=.022)
    lochwand(g, w, 0, w.L, 7.40, 17.72, F, mat=PC, **KP)


def kreisfaecher(g, w, o, n=9, d=0.0):
    """Keilsteine der geputzten Quaderung um einen Rundbogen, Mitte am höchsten"""
    c, R = (o.c, o.top - o.w / 2), o.w / 2 + .012
    for i in range(n):
        a0, a1 = -math.pi / 2 + math.pi * i / n + .006, -math.pi / 2 + math.pi * (i + 1) / n - .006
        k_ = abs(i - (n - 1) / 2)
        T = R + (.95 if k_ == 0 else .80 - .09 * k_)
        P = lambda a, q: (c[0] + q * math.sin(a), c[1] + q * math.cos(a))
        yo = min(7.02, c[1] + T)
        am = (a0 + a1) / 2
        if abs(am) < .75:                                # obere Steine enden waagrecht unter dem Gurt, seitliche an der Lagerfuge
            hi = [P(a, (yo - .19 * k_ - c[1]) / math.cos(a)) for a in (a0, a1)]
        else:
            u = c[0] + math.copysign(R + .55, am)
            hi = [(u, c[1] + abs(u - c[0]) / math.tan(max(abs(a), .05))) for a in (a0, a1)]
        platte_(g, w, [P(a0, R), hi[0], hi[1], P(a1, R)], d, .022, PQ, age=.30, ash=0)


def halle(g):
    """Bogenhalle im Kopf des Westflügels, offen nach Hof, Norden und zur Pferderampe; Südwand mit Tür und Fenster"""
    w, m, D = W_, .75, TIEF
    M = np.array(w.xz(w.L / 2, -D / 2))
    k = dict(age=.45, ash=0)

    def wand(p, q):
        """Wand, deren sichtbare Seite in die Halle zeigt"""
        u = Wand([p, q])
        c = np.array(u.xz(u.L / 2, .1)) - M
        e = np.array(u.xz(u.L / 2, 0)) - M
        return u if np.hypot(*c) < np.hypot(*e) else Wand([q, p])

    A, B, C, E = w.xz(m, -m), w.xz(w.L - m, -m), w.xz(w.L - m, -D), w.xz(m, -D)
    for p, q, ext, s in ((A, B, W_, 3.25), (A, E, N_, N_.L - HAL), (B, C, X_, HAL)):
        u = wand(p, q)
        c = np.array(ext.xz(s, -m)) - np.array(u.p[0])
        x = float(c @ np.array(u.t[0]))
        g.panel(u, 0, u.L, FUSS, 6.7, [Op(x, 2.90, FUSS, 6.55 - 1.45, 'arch', n=18)], 0, PC, **k)
    h = wand(C, E)
    t, f = Op(h.L * .36, 1.10, .05, 2.45), Op(h.L * .36, 1.35, 3.15, 5.35, 'seg', .25)
    tuer(g, h, t.c, t.w, t.y0, t.y1, -.10, 1, 3, 'TuerDunkel')
    g.sweep('Stone', [(t.a, 0), (t.a, t.y1), (t.b, t.y1), (t.b, 0)], [(.14, 0), (.14, .05), (.02, .05), (0, .03), (0, -.10)], w=h, plane='v', age=.4, ash=0)
    g.raum = 5
    g.fenster(h, f, .2, frame=FM_, mat=PC, cols=2, rows=4, bar=.03, rahmen=.06, glas='GlasHaus', holz='FensterOliv', **k)
    g.raum = 0
    lochwand(g, h, 0, h.L, FUSS, 6.7, [t, f], mat=PC, **k)
    P = [A, B, C, E]
    g.poly(PC, [(p[0], 6.68, p[1]) for p in P], n=(0, -1, 0), **k)
    Q = [w.xz(0, .0), w.xz(w.L, .0), w.xz(w.L, -D), w.xz(0, -D)]
    g.poly('Platten', [(p[0], .05, p[1]) for p in Q], n=(0, 1, 0), age=.5, ash=1.0)


def westfront(g):
    w = X_
    bg = bogen_(w, HAL)
    laibung(g, w, bg, .75)
    kreisfaecher(g, w, bg)
    og = [og_fenster(g, w, 4.4)]
    mz = mezzanin(g, w, 4.4)
    langseite_west(g, w, bg, og, mz)


def langseite_west(g, w, bg, og, mz):
    eg = [bg]
    for s in WA:
        eg.append(eg_fenster(g, w, s))
        og.append(og_fenster(g, w, s))
        mz += mezzanin(g, w, s)
    c = w.L - 6.7
    ni = Op(c, 1.72, 9.32, 11.86, 'arch', n=14)
    lochwand(g, w, 0, w.L, SOCK - .02, 7.10, eg, mat=PQ, **KR)
    lochwand(g, w, 0, w.L, 7.40, 17.72, og + mz + [ni], mat=PC, **KP)
    nischenfeld(g, w, c, ni)
    A = [4.4] + sorted(WA)
    for p, q in zip(A, A[1:]):
        if q - p < 6.2:
            rankentafel(g, w, (p + q) / 2)
        rahmen_(g, w, p + 2.02, q - 2.02, 9.05, 13.75, br=.07, t=.022)
    rahmen_(g, w, w.L - 3.7 + 1.0, w.L - .5, 9.05, 13.7, br=.07, t=.022)
    rahmen_(g, w, w.L - 3.7 + 1.0, w.L - .5, 15.35, 17.45, br=.07, t=.022)
    for s in (7.3, w.L - 10.3, w.L - 3.2):
        rohr(g, w, s, -.3, 18.45, .13, .062, 'RohrBraun')


# ---------------------------------------------------------------- Dach
def dach(g):
    m = 'ZinkDach'
    k = dict(age=.42, ash=0)
    E = gehrung(RING, -1.05)                                # hinter der Balustrade
    R = [E_(639.2, -148.6), E_(668.4, -157.5), E_(656.6, -195.7), E_(627.7, -186.5)]      # First: SW, SO, NO, NW
    T0, FI, IN = 19.42, 23.45, 20.10
    # Rinne zwischen Balustrade und Traufe
    O = RING
    for i in range(len(O)):
        j = (i + 1) % len(O)
        g.poly('Blechdeck', [(O[i][0], 19.24, O[i][1]), (O[j][0], 19.24, O[j][1]), (E[j][0], T0, E[j][1]), (E[i][0], T0, E[i][1])], n=(0, 1, 0), age=.6, ash=0)
    p = lambda q, y: (q[0], y, q[1])
    esw, eso, eno, enp, enq, eho, ehw, ewn, eww = E
    # Hauptblock außen: die Ost- und Westseite laufen in die Flügel weiter, deshalb Traufpunkte auf Blocktiefe
    def auf(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    to, tw = 55.4 / 70.8, 1 - 55.4 / 68.2
    bo, bw = auf(eso, eno, to), auf(eww, esw, tw)
    g.dach(m, [p(esw, T0), p(eso, T0), p(R[1], FI), p(R[0], FI)], **k)
    g.dach(m, [p(eso, T0), p(bo, T0), p(R[2], FI), p(R[1], FI)], **k)
    g.dach(m, [p(bo, T0), p(eho, T0), p(R[2], FI)], **k)
    g.dach(m, [p(eho, T0), p(ehw, T0), p(R[3], FI), p(R[2], FI)], **k)
    g.dach(m, [p(ehw, T0), p(bw, T0), p(R[3], FI)], **k)
    g.dach(m, [p(bw, T0), p(esw, T0), p(R[0], FI), p(R[3], FI)], **k)
    L = [LICHT[1], LICHT[0], LICHT[3], LICHT[2]]
    for i in range(4):
        j = (i + 1) % 4
        g.dach(m, [p(R[i], FI), p(R[j], FI), p(L[j], IN), p(L[i], IN)], **k)
    # Flügel: flache Satteldächer, die in die Nordfläche des Hauptdachs laufen
    fy = 20.75
    a, b = auf(bo, eho, .5), auf(eno, enq, .5)
    a1 = auf(a, R[2], .28)
    g.dach(m, [p(bo, T0), p(eno, T0), p(b, fy), p(a1, fy)], **k)
    g.dach(m, [p(enq, T0), p(eho, T0), p(a1, fy), p(b, fy)], **k)
    g.dach(m, [p(eno, T0), p(enp, T0), p(enq, T0), p(b, fy)], **k)
    a, b = auf(bw, ehw, .5), auf(eww, ewn, .5)
    a1, b1 = auf(a, R[3], .28), auf(b, a, .22)
    g.dach(m, [p(ehw, T0), p(ewn, T0), p(b1, fy), p(a1, fy)], **k)
    g.dach(m, [p(ewn, T0), p(eww, T0), p(b1, fy)], **k)
    g.dach(m, [p(eww, T0), p(bw, T0), p(a1, fy), p(b1, fy)], **k)
    # Firstkappen
    for q in ((R[0], R[1]), (R[1], R[2]), (R[2], R[3]), (R[3], R[0])):
        g.tube('RoofMetal', [p(q[0], FI + .02), p(q[1], FI + .02)], .07, 5, age=.5, ash=0)
    for q in ((esw, R[0]), (eso, R[1]), (eho, R[2]), (ehw, R[3])):
        g.tube('RoofMetal', [p(q[0], T0 + .02), p(q[1], FI + .02)], .05, 5, age=.5, ash=0)
    # Aufbauten: Dachausstiege, Lüfter, zwei verblechte Schächte
    for i, (u, v) in enumerate(((.30, .45), (.62, .55), (.85, .35))):
        for a, b, c, d in ((esw, eso, R[0], R[1]), (eso, bo, R[1], R[2])):
            q0, q1 = auf(a, b, u), auf(c, d, u)
            q = auf(q0, q1, v)
            y = T0 + (FI - T0) * v
            g.lathe('Zink', q, [(.13, y - .2), (.13, y + .55), (.20, y + .56), (.20, y + .62), (0, y + .72)], 8, **N0)
    hof(g, LICHT, 14.6, IN, [(16.95, 18.5)], mat=PC, alt=.4)
    # Glasdach über dem Hof: Satteldach in Längsrichtung, zum Neumarkt abgewalmt
    so, sw, nw, no = [np.array(q) for q in LICHT]
    ye, yf = 15.1, 16.3
    f0, f1 = (nw + no) / 2, (so + sw) / 2
    f1 = f1 + (f0 - f1) / np.linalg.norm(f0 - f1) * 4.2
    m = 7 if lmlib.FLACH else 17
    for a, b, c, d in ((no, so, f1, f0), (sw, nw, f0, f1)):
        g.dach('GlasDach', [p(a, ye), p(b, ye), p(c, yf), p(d, yf)], **N0)
        for i in range(m + 1):
            q0, q1 = (a + (b - a) * i / m, d + (c - d) * i / m) if a is no else (b + (a - b) * i / m, c + (d - c) * i / m)
            g.tube('EisenHell', [p(q0, ye + .04), p(q1, yf + .04)], .035, 4, **N0)
    g.dach('GlasDach', [p(so, ye), p(sw, ye), p(f1, yf)], **N0)
    g.tube('EisenHell', [p(f0, yf + .06), p(f1, yf + .06)], .10, 5, **N0)


# ---------------------------------------------------------------- Zusammenbau
def kollision(g):
    g.kol([SW, SO, O_.xz(55.97), HO, HW, X_.xz(X_.L - 55.97)], FUSS, 20.2)
    # Flügel; der östliche bleibt unten in Durchfahrt und Nische offen
    a, b, s = INFO['tor']
    h = 1.525
    r = lambda q: H_.xz(q, -RT)
    g.kol([O_.xz(55.97), O_.xz(TOR - h), r(s + h), r(RB), H_.xz(RB), HO], FUSS, 20.2)
    g.kol([O_.xz(TOR + h), NO, NP, D_.xz(D_.L - RT / .889), r(s - h)], FUSS, 20.2)
    g.kol([O_.xz(TOR - h), O_.xz(TOR + h), r(s - h), r(s + h)], 4.6, 20.2)
    g.kol([r(-1.6), NQ, H_.xz(RB), r(RB)], 6.5, 20.2)
    # Westflügel: über der Bogenhalle geschlossen, unten stehen nur die Eckpfeiler
    T = TIEF
    g.kol([HW, N_.xz(N_.L - T), X_.xz(T), X_.xz(X_.L - 55.97)], FUSS, 20.2)
    g.kol([N_.xz(N_.L - T), WN, WW, X_.xz(T)], 6.0, 20.2)
    for a, b in ((0, 1.8), (4.7, W_.L)):
        g.kol([W_.xz(a), W_.xz(b), W_.xz(b, -1.7), W_.xz(a, -1.7)], FUSS, 6.0)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(0, 0), (19.42, .52), (23.45, .35)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    sued(g)
    langseite(g, O_, OA, 6.7, [(.5, 2.7), (10.75, 12.95)], (3.2, 10.3, 55.2), tor=TOR)
    ostfluegel(g)
    hofseite(g)
    westfluegel(g)
    westfront(g)
    gesimse(g)
    friesplatten(g)
    dachbalustrade(g)
    dach(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts liegt die Südfront nur schwach im Licht des Platzes, etwas heller ist die Freitreppe"""
    out = []
    for s, d, watt in ((6, 9, 900), (15, 12, 900), (34, 12, 900), (43, 9, 900), (SM - 1.6, 5.4, 260), (SM + 1.6, 5.4, 260)):
        x, z = S_.xz(s, d)
        out.append(((x, .8, z), watt))
    return out
