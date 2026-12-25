"""Militärhistorisches Museum der Bundeswehr (Arsenalhauptgebäude 1873 bis 1877, Keil von Daniel Libeskind 2011): Lage, Maße, Bauglieder.

Hausachsen: x = s nach rechts und z = v nach vorn, von der Freitreppe aus gesehen; Ursprung in der Mitte der Vorderfront, Höhe 0 ist der
Vorplatz (Spielhöhe 28,93). Grundriss aus dem Kataster, Dachhöhen aus dem amtlichen Oberflächenmodell. Achsen, Geschosshöhen und die
Ebenen des Keils stammen aus acht Fotos, deren Kameras gemeinsam an Grundriss und Höhen angepasst sind (Restfehler um 5 Bildpunkte).
Das Achsmaß beträgt am ganzen Altbau 5,05 m.
"""
import math
import random
import numpy as np
import lmlib
import modlib
from modlib import *
from stadtlib import fen, lochwand, giebelfeld, gehrung
from ltlib import deckel, eck, waende_um, rohr_
from synlib import Lage, leibung
from vwlib import an_ort, lampen_ort, himmel, rasten, balken, stange
from uflib import Ebene, schneide, konvexe, inhalt, vieleck, senkrecht, platte, koerper
from akademielib import schrift
from oslib import f3, liegend

GRAD = 28.334
LAGE = Lage(2133.0, -3063.0, GRAD)
SPIEL = 28.93
TIEF = -1.6                                                 # so weit reichen Wände in den Boden
A = 5.05                                                    # Achsmaß
PUTZ, SOCKEL, HOLZ, DACH = 'MhPutz', 'MhSockel', 'MhHolz', 'MhDach'
P = dict(age=.30, ash=0)                                    # gestrichener Putz und Stuck
PS = dict(age=.48, ash=0)                                   # Gesimse mit Staubrändern

# Gebäudekanten
W0, W1, O0, O1 = -61.0, -34.6, 34.35, 60.75                 # West- und Ostflügel
RISW, RISO = (-56.0, -39.9), (39.5, 55.65)                  # Seitenrisalite
HINTEN, HOFWAND, VR = -67.1, -26.5, 5.0                     # Rückseite der Flügel, Hofwand des Mitteltrakts, Flucht der Risalite
WEST_A = [-57.72 + A * i for i in range(5)]                 # Achsen der Flügel: außen, drei im Risalit, innen
OST_A = [37.39 + A * i for i in range(5)]
LANG_A = [-3.2 - A * i for i in range(13)]                  # Achsen der Längsseiten, von vorn gezählt

# Höhen über dem Vorplatz
SO, BR_U, BR_O = .37, 1.23, 1.43                            # Steinsockel, Brustprofil
FUGEN = [1.43, 2.02, 2.62, 3.21, 3.82, 4.46, 5.08, 5.66]    # Lagerfugen der Putzquaderung
GU0, GU1, GK0, GK1 = 5.66, 5.85, 6.29, 6.54                 # Gurtgesims
FB = 7.24                                                   # Fensterbank im Obergeschoss
F_U, F_O, F_H = 7.34, 10.34, .84                            # große Fenster: Unterkante, Oberkante, halbe Breite
M_U, M_O = 12.22, 13.62                                     # Doppelfenster im Halbgeschoss
B_U, B_K, B_R = 1.42, 3.78, .80                             # Bogenfenster unten: Bank, Kämpfer, Halbmesser
AR, KR0, KR1, AT = 14.40, 15.40, 15.88, 16.65               # Architrav, Kranzgesims, Attikaband
TRAUFE, FIRST = 16.80, 19.80
VORK = .37                                                  # Ausladung des Kranzgesimses

LAMPEN = []


def info(datei, mitte, **k):
    x, z = LAGE.welt(*mitte)
    return dict(file=datei, x=round(x, 3), y=SPIEL, z=round(z, 3), yaw=-GRAD, mitte=mitte, **k)


def lampe(x, y, z, watt):
    LAMPEN.append(((x, y, z), float(watt)))


# ---------------------------------------------------------------- Fenster
def holz(g, w, a, b, u, o, z, spalten=2, kampf=None, reihen=(), bogen=None, raum=5, dick=.055, t=.07):
    """dunkelrotes Holzfenster vor gerechnetem Raum: Blendrahmen, Mittelpfosten, Kämpfer, Sprossen. bogen = Halbmesser über der Oberkante o"""
    if bogen:
        op = Op((a + b) / 2, b - a, u, o, 'arch')
        s = op.ss()
        r, g.raum = g.raum, raum
        g.between(w, s, op.lo(s), op.hi(s), z if not lmlib.GROB else .05, 'GlasHaus', age=0, ash=0)
        g.raum = r
    else:
        g.scheibe_raum(w, a, b, u, o, z if not lmlib.GROB else .05, raum)
    if lmlib.FLACH:
        return
    top = o + (bogen or 0)
    if lmlib.GROB:
        m = (a + b) / 2
        g.rect(w, m - .05, m + .05, u, top, .07, HOLZ, **N0)
        if kampf:
            g.rect(w, a, b, kampf - .06, kampf + .06, .07, HOLZ, **N0)
        return
    d = z + t
    if bogen:
        g.sweep(HOLZ, op.contour(), [(0, d), (-.075, d), (-.075, z)], w=w, plane='v', smooth=False, **N0)
        g.box(w, a, b, u, u + .09, z, d, HOLZ, faces='ft', **N0)
    else:
        g.sweep(HOLZ, [(a, u), (a, o), (b, o), (b, u)], [(0, d), (-.075, d), (-.075, z)], w=w, plane='v', closed=True, smooth=False, **N0)
    for i in range(1, spalten):
        x = a + (b - a) * i / spalten
        h = dick if spalten == 2 else dick * .7
        g.box(w, x - h, x + h, u, top - .01, z, d + .012, HOLZ, faces='flr', **N0)
    if kampf:
        g.box(w, a, b, kampf - .06, kampf + .06, z, d + .035, HOLZ, faces='ftb', **N0)
    vor, g.grp = g.grp, 'nah'
    for y in reihen:
        g.box(w, a + .06, b - .06, y - .018, y + .018, z, d - .02, HOLZ, faces='ftb', **N0)
    g.grp = vor


def quader(g, w, Pk, d=.040, fase=.014, mat=PUTZ, d0=0.0):
    """ein Putzquader: Vieleck (s, y) im Uhrzeigersinn, um die halbe Fuge verkleinert und an den Kanten gefast"""
    a = np.array(gehrung(Pk, -.014))
    b = np.array(gehrung(Pk, -.014 - fase))
    n = len(a)
    F = lambda q, dd, N=None: w.map(q[:, 0], q[:, 1], np.full(len(q), dd), N)
    for (p, dp), (q, dq), auf in (((a, d0), (a, d - fase), 0.0), ((a, d - fase), (b, d), .7)):
        for i in range(n):
            j = (i + 1) % n
            t = a[j] - a[i]
            L = np.linalg.norm(t)
            if L < 1e-4:
                continue
            m = np.array([-t[1], t[0]]) / L * math.sqrt(1 - auf * auf)
            N = np.tile([m[0], m[1], auf], (4, 1)).astype(float)
            V, N = w.map(np.array([p[i][0], p[j][0], q[j][0], q[i][0]]), np.array([p[i][1], p[j][1], q[j][1], q[i][1]]), np.array([dp, dp, dq, dq]), N)
            g.add(mat, V, N, [[0, 0], [L, 0], [L, .03], [0, .03]], [(0, 1, 2), (0, 2, 3)], **P)
    V, N = F(b, d, np.repeat([[0, 0, 1.0]], n, 0))
    g.add(mat, V, N, b, lmlib.ear_clip([tuple(q) for q in b]), **P)


def _rand(c, sg, k, r=.99, y0=B_K):
    """Rand der Quaderschicht k an einem Bogenfenster, von unten nach oben; sg = +1 rechts der Achse"""
    u, o = FUGEN[k], FUGEN[k + 1]
    kreis = lambda a0, a1, n=5: [(c + sg * r * math.cos(a0 + (a1 - a0) * i / n), y0 + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    w_ = lambda y: math.asin(min(1, max(0, (y - y0) / r)))
    a1, a2 = math.radians(52), math.radians(77)
    knick = (c + sg * (FUGEN[6] - y0) / math.tan(a1), FUGEN[6])
    if o <= y0 + .06:
        return [(c + sg * r, u), (c + sg * r, o)]
    if k == 4:
        return kreis(w_(u), w_(o))
    if k == 5:
        return kreis(w_(u), a1, 2) + [knick]
    return [knick] + kreis(a1, a2, 4) + [(c + sg * (o - y0) / math.tan(a2), o)]


def quaderung(g, w, s0, s1, boegen, frei=(), bis=7, breite=1.9):
    """Putzquader des Erdgeschosses zwischen Bogenöffnungen; boegen = Achsen, frei = (a, b, y) sonst freigehaltene Strecken bis zur Höhe y.
    Lange Strecken bekommen Stoßfugen wie am Bau nur an den Bögen, deshalb liegt jede Schicht in einem Stück"""
    if lmlib.GROB:
        return
    for k in range(bis):
        grenzen = [('w', s0)]
        for c in sorted(list(boegen) + [f for f in frei if f[2] > FUGEN[k] + .05], key=lambda q: q if not isinstance(q, tuple) else (q[0] + q[1]) / 2):
            grenzen.append(('b', c) if not isinstance(c, tuple) else ('f', c))
        grenzen.append(('w', s1))
        for (la, li), (ra, re) in zip(grenzen[:-1], grenzen[1:]):
            u, o = FUGEN[k], FUGEN[k + 1]
            L = [(li, u), (li, o)] if la == 'w' else [(li[1], u), (li[1], o)] if la == 'f' else _rand(li, 1, k)
            R = [(re, u), (re, o)] if ra == 'w' else [(re[0], u), (re[0], o)] if ra == 'f' else _rand(re, -1, k)
            if R[0][0] - L[0][0] < .08:
                continue
            quader(g, w, _sauber(L + R[::-1]))


def _sauber(Pk):
    return [p for i, p in enumerate(Pk) if math.dist(p, Pk[i - 1]) > 1e-3]


def schluss(g, w, c, y0=B_K, r=B_R, oben=GU0, d=.10):
    """Schlussstein zwischen den Quadern, unter 77 Grad geschnitten"""
    if lmlib.GROB:
        return
    m = 1 / math.tan(math.radians(77))
    u = y0 + r * math.sin(math.radians(77))
    quader(g, w, [(c - (u - y0) * m, u), (c - (oben - y0) * m, oben), (c + (oben - y0) * m, oben), (c + (u - y0) * m, u)], d=d, fase=.03)


def bogenfenster(g, w, c, art='fenster', raum=5):
    """Öffnung im Erdgeschoss, liefert den Ausschnitt. art: fenster, tuer (rot), stahl (graue Türen), lamelle, blind (Milchglas)"""
    boden = art in ('tuer', 'stahl')
    if boden:
        g.rect(w, c - B_R, c + B_R, TIEF, .06, 0, SOCKEL, age=.6, ash=0)
    u = .06 if boden else B_U
    op = Op(c, 2 * B_R, u, B_K, 'arch')
    dep = .34
    if lmlib.FLACH:
        op.flach = True
        s = op.ss()
        mat = {'tuer': 'MhTuer', 'stahl': 'MhTorgrau', 'lamelle': 'MhLuft'}.get(art, 'GlasHaus')
        if mat == 'GlasHaus':
            holz(g, w, op.a, op.b, u, B_K, .05, bogen=B_R, raum=raum)
        else:
            g.between(w, s, op.lo(s), op.hi(s), .06, mat, **N0)
        return op
    fr = [(.19, 0), (.19, .028), (.02, .028), (0, .010)]
    g.sweep(PUTZ, op.contour(), fr + [(0, -dep)], w=w, plane='v', caps=False, **P)
    wangen(g, w, op.a, op.b, u - .1, u, -dep, 0 if boden else .03, SOCKEL if boden else PUTZ, 't', **P)
    z = -dep + .02
    if art == 'fenster' or art == 'blind':
        holz(g, w, op.a, op.b, u, B_K, z, kampf=B_K, reihen=(u + .80, u + 1.60), bogen=B_R, raum=raum)
        if art == 'blind' and not lmlib.GROB:
            s = op.ss()
            g.between(w, s, op.lo(s), op.hi(s) - .02, z + .05, 'MhMilch', **N0)
        return op
    s = op.ss()
    if art == 'lamelle':
        g.between(w, s, op.lo(s), op.hi(s), z, 'MhLuft', **N0)
        n = 0 if lmlib.GROB else int((B_K + B_R - u) / .085)
        for i in range(n):
            y = u + .04 + .085 * i
            h = op.half(y + .03) - .01
            if h > .1:
                a, b = f3(w, c - h, z + .10, y), f3(w, c + h, z + .10, y)
                p, q = f3(w, c + h, z + .03, y + .07), f3(w, c - h, z + .03, y + .07)
                t = w.n[0]
                g.poly('MhLuftbl', [a, b, p, q], n=(t[0] * .7, .7, t[1] * .7), **N0)
        return op
    mat = 'MhTuer' if art == 'tuer' else 'MhTorgrau'
    g.between(w, s, op.lo(s), op.hi(s), z, mat, **N0)
    if lmlib.GROB:
        return op
    # zwei Flügel mit Kassetten, Kämpfer und Oberlicht
    g.sweep(mat, op.contour(), [(0, z + .07), (-.09, z + .07), (-.09, z)], w=w, plane='v', smooth=False, **N0)
    g.box(w, op.a, op.b, B_K - .78, B_K - .64, z, z + .09, mat, faces='ftb', **N0)
    g.box(w, c - .035, c + .035, u, B_K - .78, z, z + .075, mat, faces='flr', **N0)
    for sg in (-1, 1):
        m = c + sg * .385
        for y0, y1 in ((u + .16, u + 1.05), (u + 1.20, B_K - .90)):
            g.sweep(mat, [(m - .25, y0), (m - .25, y1), (m + .25, y1), (m + .25, y0)], [(0, z), (0, z + .035), (-.03, z + .035), (-.05, z + .012), (-.05, z)], w=w, plane='v', closed=True, smooth=False, **N0)
        q = w.xz(c + sg * .10, z + .13)
        g.tube('MhMessing', [(q[0], u + 1.02, q[1]), (q[0], u + 1.20, q[1])], .016, 6, **N0)
    return op


def verdachung(g, w, c, art, y=10.80, br=2.72, schlicht=False):
    """Fenstergiebel: abwechselnd Dreieck und Segment, Ranken im Feld, auf zwei Konsolen. schlicht: ohne Schmuck (hinter den Säulen)"""
    if lmlib.FLACH:
        g.box(w, c - br / 2, c + br / 2, y, y + .45, 0, .30, PUTZ, faces='flrtb', **P)
        return
    g.box(w, c - F_H - .24, c + F_H + .24, F_O + .24, y - .13, 0, .055, PUTZ, faces='flr', **P)      # Fries unter dem Giebel
    # waagerechtes Gesims
    pr = [(0, y - .13), (.05, y - .11), (.09, y - .03), (.24, y), (.27, y + .02), (.27, y + .10), (.05, y + .115), (0, y + .12)]
    h = br / 2 - .27
    g.sweep(PUTZ, [(c - h, 0), (c - h, .05), (c + h, .05), (c + h, 0)], pr, w=w, smooth=False, **PS)
    if art == 'drei':
        pfad = [(c - br / 2, y + .10), (c, y + .66), (c + br / 2, y + .10)]
        V, N = w.map(np.array([c - br / 2, c + br / 2, c]), np.array([y + .10, y + .10, y + .60]), np.full(3, .06), np.repeat([[0, 0, 1.0]], 3, 0))
        g.add(PUTZ, V, N, [[0, 0], [br, 0], [br / 2, .5]], [(0, 1, 2)], **PS)
    else:
        ri, hb = .54, br / 2
        R = (hb * hb + ri * ri) / (2 * ri)
        xs = np.linspace(-hb, hb, 11 if not lmlib.GROB else 5)
        ys = y + .10 + ri - R + np.sqrt(R * R - xs * xs)
        pfad = [(c + a, b) for a, b in zip(xs, ys)]
        g.between(w, c + xs, np.full(len(xs), y + .10), ys, .06, PUTZ, **PS)
    g.sweep(PUTZ, pfad, [(.02, 0), (.02, .32), (-.055, .30), (-.075, .22), (-.105, .10), (-.13, .06)], w=w, plane='v', caps=True, **PS)
    if lmlib.GROB or schlicht:
        return
    vor, g.grp = g.grp, 'nah'
    pos, n = w.at(np.array([c], float))
    t, n = w.t[0], n[0]
    for i, (dx, gr, w_) in enumerate(((0, .30, 0), (-.20, .27, -.45), (.20, .27, .45), (-.42, .22, -.85), (.42, .22, .85), (-.66, .17, -1.15), (.66, .17, 1.15), (-.88, .12, -1.35), (.88, .12, 1.35))):
        if art == 'drei' and abs(dx) > .8:
            continue
        o = f3(w, c + dx * .8, .06, y + .13)
        up = np.array([t[0] * math.sin(w_), math.cos(w_), t[1] * math.sin(w_)])
        g.leaf(o, (n[0], 0, n[1]), up, gr * (1 if art != 'drei' else .85), gr * .62, .10, PUTZ, nu=5, nv=5, **PS)
    for sg in (-1, 1):                                      # Konsolen am Rand der Fasche
        x = c + sg * (F_H + .24 + .11)
        lmlib.konsole(g, w, x, y - .72, y - .12, .17, .20, PUTZ, **PS)
    g.grp = vor


def grossfenster(g, w, c, art=None, raum=5, blind=False, schlicht=False):
    """hohes Fenster im Obergeschoss mit Fasche, Ohren und Giebel"""
    op = Op(c, 2 * F_H, F_U, F_O)
    dep = .30
    if art:
        verdachung(g, w, c, art, br=2.45 if schlicht else 2.72, schlicht=schlicht)
    if lmlib.FLACH:
        op.flach = True
        g.rect(w, c - F_H - .22, c + F_H + .22, F_U - .1, F_O + .22, .03, PUTZ, **PS)
        g.scheibe_raum(w, op.a, op.b, F_U, F_O, .05, raum)
        return op
    r = .24 if art else .16
    fr = [(r, 0), (r, .055), (r - .05, .070), (.10, .070), (.07, .040), (0, .035)] if not lmlib.GROB else [(r, 0), (r, .05), (0, .05)]
    g.sweep(PUTZ, op.contour(), fr + [(0, -dep)], w=w, plane='v', caps=False, **P)
    wangen(g, w, op.a, op.b, F_U - .2, F_U, -dep, .10, PUTZ, 't', **PS)
    if art and not lmlib.GROB:
        for sg in (-1, 1):
            x = c + sg * (F_H + r + .06)
            g.box(w, x - .07, x + .07, F_O - .22, F_O + r, 0, .07, PUTZ, faces='flrtb', **P)
    z = -dep + .02
    if blind:
        g.rect(w, op.a, op.b, F_U, F_O, z, PUTZ, **P)
    else:
        holz(g, w, op.a, op.b, F_U, F_O, z, kampf=F_O - 1.02, reihen=(F_U + .98,), raum=raum)
    return op


def doppelfenster(g, w, c, art='fenster', raum=5):
    """zwei schmale Fenster des Halbgeschosses in gemeinsamer Fasche"""
    ops = []
    if lmlib.FLACH:
        g.rect(w, c - .98, c + .98, M_U - .16, M_O + .18, .03, PUTZ, **PS)
        for a, b in ((-.80, -.15), (.15, .80)):
            g.scheibe_raum(w, c + a, c + b, M_U, M_O, .05, raum)
        return []
    dep = .26
    e = 0 if lmlib.GROB else .07
    for a, b in ((-.80, -.15), (.15, .80)):
        a, b = c + a, c + b
        leibung(g, w, a, b, M_U, M_O, -dep, .035, PUTZ, **P)
        z = -dep + .02
        if art == 'lamelle':
            g.rect(w, a, b, M_U, M_O, z, 'MhLuft', **N0)
            for i in range(0 if lmlib.GROB else 14):
                y = M_U + .03 + .096 * i
                t = w.n[0]
                g.poly('MhLuftbl', [f3(w, a, z + .10, y), f3(w, b, z + .10, y), f3(w, b, z + .03, y + .08), f3(w, a, z + .03, y + .08)], n=(t[0] * .7, .7, t[1] * .7), **N0)
        else:
            g.scheibe_raum(w, a, b, M_U, M_O, z if not lmlib.GROB else .05, raum)
            if not lmlib.GROB:
                g.sweep(HOLZ, [(a, M_U), (a, M_O), (b, M_O), (b, M_U)], [(0, z + .06), (-.06, z + .06), (-.06, z)], w=w, plane='v', closed=True, smooth=False, **N0)
                vor, g.grp = g.grp, 'nah'
                m = (a + b) / 2
                g.box(w, m - .017, m + .017, M_U + .05, M_O - .05, z, z + .04, HOLZ, faces='flr', **N0)
                for q in (1, 2):
                    y = M_U + (M_O - M_U) * q / 3
                    g.box(w, a + .05, b - .05, y - .017, y + .017, z, z + .04, HOLZ, faces='ftb', **N0)
                g.grp = vor
        ops.append((a, b, M_U, M_O))
    # Fasche als ein Feld mit zwei Ausschnitten
    from aglib import schnitt
    schnitt(g, w, c - .98, c + .98, M_U - .16, M_O + .18, ops, .035, PUTZ, **P)
    wangen(g, w, c - .98, c + .98, M_U - .16, M_O + .18, 0, .035, PUTZ, 'lrtb', **P)
    if not lmlib.GROB:
        g.sweep(PUTZ, [(c - .98, M_U - .16), (c - .98, M_O + .18), (c + .98, M_O + .18), (c + .98, M_U - .16)], [(0, .035), (0, .06), (-.05, .06), (-.07, .035)], w=w, plane='v', closed=True, smooth=False, **P)
    return [Op((a + b) / 2, b - a, u, o) for a, b, u, o in ops]


# ---------------------------------------------------------------- Wände
SOCKELPROFIL = [(.12, TIEF), (.12, SO - .03), (.09, SO), (.055, SO), (.055, BR_U), (.075, BR_U + .02), (.10, BR_U + .08), (.10, BR_O - .05), (.05, BR_O), (0, BR_O + .005)]
GURT = [(0, GU0), (.045, GU0 + .01), (.045, GU1 - .04), (.01, GU1), (.01, GK0 - .06), (.05, GK0 - .04), (.08, GK0 + .02), (.22, GK0 + .06), (.26, GK0 + .09), (.26, GK1 - .06), (.20, GK1 - .02), (0, GK1 + .03)]
KRANZ = [(0, AR), (.03, AR), (.03, AR + .17), (.065, AR + .18), (.065, AR + .33), (.13, AR + .37), (.13, AR + .41), (.02, AR + .43), (.02, KR0 - .10), (.07, KR0 - .07), (.12, KR0 + .06), (.27, KR0 + .10), (.29, KR0 + .13), (.29, KR0 + .27), (.33, KR0 + .31), (.37, KR0 + .41), (.37, KR1 - .02), (-.10, KR1 + .05)]


def grundriss(s0, s1, vor, tief=.14, enden=(0, 0)):
    """Gesimslinie (s, d), die um Pilaster verkröpft; vor = [(Mitte, Breite)]"""
    if lmlib.GROB:
        return [(s0, 0), (s1, 0)]
    Q = [(s0, 0)]
    for c, b in sorted(vor):
        a, e = max(s0, c - b / 2), min(s1, c + b / 2)
        Q += [(a, 0), (a, tief), (e, tief), (e, 0)]
    Q.append((s1, 0))
    return [q for i, q in enumerate(Q) if i == 0 or math.dist(q, Q[i - 1]) > 1e-4]


def gesimse(g, w, s0, s1, pil=(), unten=True, oben=True, ecke=(False, False), tueren=(), br=1.02):
    """Sockel, Gurt und Kranzgesims einer Wandstrecke. ecke: außen liegende Enden (Gehrung bis zur vollen Ausladung)"""
    def lauf(Q, prof, mat, **k):
        # auf Gehrung geschnittene Enden: ein kurzer Schenkel um die Ecke
        q = list(Q)
        if ecke[0]:
            q = [(q[0][0], -.45)] + q
        if ecke[1]:
            q = q + [(q[-1][0], -.45)]
        g.sweep(mat, q, prof, w=w, smooth=False, **k)
    if unten:
        x = s0
        T = sorted(tueren)
        for a, b in T + [(s1, s1)]:
            Q = [(x, 0), (a, 0)]
            if a - x > .05:
                e0, e1 = ecke[0] and x == s0, ecke[1] and a == s1
                pf = ([(x, -.45)] if e0 or x > s0 else []) + Q + ([(a, -.45)] if e1 or a < s1 else [])
                i = 3
                g.sweep(SOCKEL, pf, SOCKELPROFIL[:i + 1], w=w, smooth=False, age=.5, ash=0)
                g.sweep(PUTZ, pf, SOCKELPROFIL[i:], w=w, smooth=False, **PS)
            x = b
        lauf([(s0, 0), (s1, 0)], GURT, PUTZ, **PS)
    if oben:
        lauf([(s0, 0), (s1, 0)], KRANZ, PUTZ, **PS)
        # Attikaband hinter dem Gesims
        r = -.10
        g.rect(w, s0 - (r if not ecke[0] else -r), s1 + (r if not ecke[1] else r), KR1, AT, r, PUTZ, **P)


def pilaster(g, w, s, p=.14, b=.86):
    """Pilaster des Obergeschosses auf Postament, mit Kompositkapitell"""
    if lmlib.GROB:
        if not lmlib.FLACH:
            g.box(w, s - b / 2, s + b / 2, GK1, AR, 0, p, PUTZ, faces='flr', **P)
        return
    g.sweep(PUTZ, [(s - .52, 0), (s - .52, p + .05), (s + .52, p + .05), (s + .52, 0)], [(0, GK1), (0, FB - .14), (.035, FB - .11), (.035, FB - .02), (0, FB)], w=w, smooth=False, **P)
    wangen(g, w, s - .52, s + .52, FB - .1, FB, 0, p + .05, PUTZ, 't', **P)
    g.pilaster(w, s, b, p, FB, AR, hb=.36, hc=.90, mat=PUTZ, **P)


def obergeschoss(g, w, s0, s1, achsen, art0='drei', pil=(), raum=5, ohne=(), mezz=None, blind=(), schlicht=()):
    """Wand über dem Gurt mit großen Fenstern und Doppelfenstern"""
    ops = []
    for i, c in enumerate(achsen):
        if i in ohne:
            continue
        art = ('drei', 'seg')[(i + (0 if art0 == 'drei' else 1)) % 2] if art0 else None
        r = 2 if (i * 5 + int(s0 * 3)) % 7 == 3 else raum
        ops.append(grossfenster(g, w, c, art, r, blind=i in blind, schlicht=i in schlicht))
        ops += doppelfenster(g, w, c, (mezz or {}).get(i, 'fenster'), r)
    lochwand(g, w, s0, s1, GK1, AR, ops, mat=PUTZ, **P)
    if not lmlib.GROB:                                      # Bankprofil zwischen den Pilastern
        g.sweep(PUTZ, grundriss(s0, s1, []), [(0, FB - .14), (.05, FB - .11), (.05, FB - .02), (0, FB)], w=w, smooth=False, **PS)
    for s in pil:
        pilaster(g, w, s)


def erdgeschoss(g, w, s0, s1, achsen, arten=None, tor=None, raum=5, quad=True):
    """gequadertes Erdgeschoss; arten = {Nummer: art}, tor = Achse eines breiten Portals (tor_gross liefert Öffnung und freie Strecke)"""
    arten = arten or {}
    ops, boegen, tueren = [], [], []
    for i, c in enumerate(achsen):
        if tor is not None and abs(c - tor[0].c) < .1:
            continue
        a = arten.get(i, 'fenster')
        ops.append(bogenfenster(g, w, c, a, raum))
        boegen.append(c)
        if a in ('tuer', 'stahl'):
            tueren.append((c - B_R - .19, c + B_R + .19))
        if quad:
            schluss(g, w, c)
    if tor is not None:
        ops.append(tor[0])
        tueren.append((tor[1][0], tor[1][1]))
    unten = [o for o in ops if o.y0 < BR_O - .02]
    lochwand(g, w, s0, s1, SO, GU0 + .02, ops, mat=PUTZ, **P)
    if quad:
        quaderung(g, w, s0, s1, boegen, [tor[1]] if tor else [])
    return tueren


def tor_gross(g, w, c, r=1.72, y1=3.05, breit=.62, mat='MhTorgrau', offen=False):
    """breites Rundbogenportal in Bossenquadern mit Schlussstein, zweiflügliges beschlagenes Tor"""
    op = Op(c, 2 * r, .04, y1, 'arch')
    dep = .55
    if lmlib.FLACH:
        op.flach = not offen
        if not offen:
            s = op.ss()
            g.between(w, s, op.lo(s), op.hi(s), .06, mat, **N0)
        return op, (c - r - breit, c + r + breit, 9.)
    g.sweep(PUTZ, op.contour(), [(0, .03), (0, -dep)], w=w, plane='v', **P)
    wangen(g, w, op.a, op.b, -.1, .04, -dep, .12, SOCKEL, 't', age=.6, ash=0)
    if not lmlib.GROB:
        n = 9
        for i in range(n):                                  # Keilsteine wechseln in der Länge
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            m = i == n // 2
            ra = r + breit * (1.0 if i % 2 == 0 else .78) + (.22 if m else 0)
            q = lambda a, h: (c - h * math.cos(a), y1 + h * math.sin(a))
            K = [q(a0, r), q(a0, ra), q((a0 + a1) / 2, ra), q(a1, ra), q(a1, r), q((a0 + a1) / 2, r)]
            quader(g, w, K, d=.20 if m else .11, fase=.045)
        for sg in (-1, 1):
            for k, (u, o) in enumerate(((SO, .98), (.98, 1.62), (1.62, 2.30), (2.30, y1))):
                a, b = r, r + breit * (1.0 if k % 2 else .78)
                x0, x1 = (c + a, c + b) if sg > 0 else (c - b, c - a)
                quader(g, w, [(x0, u), (x0, o), (x1, o), (x1, u)], d=.11, fase=.045)
            x0, x1 = (c + r, c + r + breit) if sg > 0 else (c - r - breit, c - r)
            g.box(w, x0, x1, TIEF, SO, 0, .16, SOCKEL, faces='flrt', age=.5, ash=0)
    if offen:
        return op, (c - r - breit, c + r + breit, 9.)
    z = -dep + .03
    s = op.ss()
    g.between(w, s, op.lo(s), op.hi(s), z, mat, **N0)
    if not lmlib.GROB:
        g.box(w, c - .04, c + .04, .04, op.top - .02, z, z + .05, mat, faces='flr', **N0)
        vor, g.grp = g.grp, 'nah'
        for i in range(1, 15):                              # Nietreihen auf den Bändern
            y = .04 + .32 * i
            h = op.half(y) - .06
            if h < .3:
                continue
            g.box(w, c - h, c + h, y - .045, y + .045, z, z + .022, mat, faces='ftb', **N0)
            for x in np.arange(-h + .10, h, .20):
                g.scheibe(w, c + x, y, [(.028, z + .022), (.018, z + .040), (0, z + .045)], 6, mat, **N0)
        for sg in (-1, 1):
            q = w.xz(c + sg * .16, z + .11)
            g.tube('MhMessing', [(q[0], 1.0, q[1]), (q[0], 1.28, q[1])], .018, 6, **N0)
        g.grp = vor
    return op, (c - r - breit, c + r + breit, 9.)


def hofwand(g, w, s0, s1, achsen, arten=None, blind=(), felder=(), ops_extra=(), pil=False):
    """schlichte Hofseite: glatter Putz, Bogenfenster unten, große und doppelte Fenster ohne Giebel. felder = Nummern mit hohem Blindfeld"""
    arten = arten or {}
    ops, tueren = [], []
    for i, c in enumerate(achsen):
        a = arten.get(i, 'fenster')
        if a:
            ops.append(bogenfenster(g, w, c, a))
            if a in ('tuer', 'stahl'):
                tueren.append((c - B_R - .19, c + B_R + .19))
        if i in felder:                                     # Blindfeld über beide Geschosse
            x0, x1, y0, y1 = c - 1.35, c + 1.35, 6.9, 13.3
            if lmlib.GROB:
                continue
            leibung(g, w, x0, x1, y0, y1, -.10, 0, PUTZ, **P)
            g.rect(w, x0, x1, y0, y1, -.10, PUTZ, **P)
            ops.append(Op(c, x1 - x0, y0, y1))
            continue
        ops.append(grossfenster(g, w, c, None, 2 if i % 4 == 1 else 5, blind=i in blind))
        ops += doppelfenster(g, w, c, raum=2 if i % 4 == 1 else 5)
    lochwand(g, w, s0, s1, SO, AR + .5, ops, mat=PUTZ, **P)
    x = s0
    for a, b in sorted(tueren) + [(s1, s1)]:
        if a - x > .05:
            pf = ([(x, -.3)] if x > s0 else []) + [(x, 0), (a, 0)] + ([(a, -.3)] if a < s1 else [])
            g.sweep(SOCKEL, pf, [(.06, TIEF), (.06, SO), (0, SO)], w=w, smooth=False, age=.5, ash=0)
            g.sweep(PUTZ, pf, [(0, BR_U), (.05, BR_U + .02), (.05, BR_O - .02), (0, BR_O)], w=w, smooth=False, **PS)
        x = b
    g.sweep(PUTZ, [(s0, 0), (s1, 0)], [(0, AR + .5), (.03, AR + .5), (.03, KR0), (.10, KR0 + .06), (.24, KR0 + .10), (.24, KR0 + .30), (.30, KR1 - .06), (.30, KR1), (-.10, KR1 + .04)], w=w, smooth=False, **PS)
    g.rect(w, s0, s1, KR1, AT, -.10, PUTZ, **P)


def lueftung(g, w, s):
    """dunkler Schlitz im Attikaband"""
    if lmlib.FLACH:
        return
    g.rect(w, s - .30, s + .30, KR1 + .12, KR1 + .38, -.085, 'MhLuft', **N0)


def fallrohr(g, w, s, y0=.05, y1=KR1 - .05, d=.13):
    if lmlib.GROB:
        return
    x, z = w.xz(s, d)
    g.tube('MhZink', [(x, y, z) for y in np.linspace(y0 + 1.1, GK0 - .1, 3)], .058, 8, **N0)
    g.tube('MhZink', [(x, GK0 - .1, z), (*w.xz(s, d + .26),)[:1] + (GK0 + .05,) + (w.xz(s, d + .26)[1],), (w.xz(s, d + .26)[0], GK1 + .05, w.xz(s, d + .26)[1]), (x, GK1 + .25, z), (x, AR - .1, z)], .058, 8, **N0)
    q = w.xz(s, d + .33)
    g.tube('MhZink', [(x, AR - .1, z), (q[0], AR + .5, q[1]), (q[0], y1, q[1])], .058, 8, **N0)
    g.tube('MhGuss', [(x, y0, z), (x, y0 + 1.15, z)], .068, 8, **N0)
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(y0 + 1.9, AR - .4, 2.2):
        if not GK0 - .3 < y < GK1 + .4:
            g.lathe('MhZink', (x, z), [(.072, y), (.072, y + .05)], 8, **N0)
    g.grp = vor


def dach(g, Q, mat=DACH):
    """Blechdachfläche; Q = (s, v, h), Falze laufen in Falllinie"""
    vieleck(g, mat, [(s, h, v) for s, v, h in Q], (0, 1, 0), 3.0, age=.35, ash=0)


def rinne(g, a, b, y=AT, mat='MhZink'):
    """Traufblech mit Rinne auf dem Attikaband zwischen zwei Grundrisspunkten (von außen gesehen links nach rechts)"""
    w = Wand([a, b])
    if lmlib.GROB:
        g.rect(w, 0, w.L, y, y + .22, .05, mat, **N0)
        return
    g.sweep(mat, [(0, 0), (w.L, 0)], [(-.10, y), (.13, y + .02), (.16, y + .05), (.16, y + .17), (.12, y + .20), (-.15, y + .24)], w=w, smooth=False, caps=True, **N0)


def aufbau(g, s, v, h, br=.75, ho=.95, mat='MhZinkhell'):
    """Lüfterkasten auf dem Dach"""
    w = waende_um(s - br / 2, s + br / 2, v - br / 2, v + br / 2)
    for x in w:
        g.rect(x, 0, x.L, h - .6, h + ho, 0, mat, **N0)
    deckel(g, mat, eck(s - br / 2 - .05, s + br / 2 + .05, v - br / 2 - .05, v + br / 2 + .05), h + ho)


# ---------------------------------------------------------------- Säulen und Dächer
def saeule(g, c, w, r=.26, y0=7.43, y1=AR, mat='MhSaeule'):
    """kannelierte Säule mit Kompositkapitell; c = (s, d) auf der Wand w"""
    k = dict(age=.55, ash=0)
    hb, hc = .30, .90
    if lmlib.GROB:
        g.lathe(mat, c, [(r * 1.1, y0), (r, y0 + .4), (r * .88, y1 - hc), (r * 1.45, y1)], 8, w=w, **k)
        return
    x, z = w.xz(c[0], c[1])
    g.box(w, c[0] - r * 1.38, c[0] + r * 1.38, y0, y0 + .09, c[1] - r * 1.38, c[1] + r * 1.38, mat, faces='flrt', **k)
    g.lathe(mat, (x, z), [(r * 1.36, y0 + .09), (r * 1.40, y0 + .13), (r * 1.36, y0 + .17), (r * 1.16, y0 + .19), (r * 1.13, y0 + .22), (r * 1.22, y0 + .25), (r * 1.20, y0 + .28), (r * 1.05, y0 + hb)], 20, **k)
    n = 20                                                  # zwanzig Kanneluren, je Rinne vier Punkte
    H = y1 - hc - y0 - hb
    A_, R_ = [], []
    for i in range(n):
        for f, q in ((0, 1.0), (.18, 1.0), (.38, .925), (.80, .925)):
            A_.append(2 * math.pi * (i + f) / n)
            R_.append(q)
    A_, R_ = np.array(A_ + [2 * math.pi]), np.array(R_ + [1.0])
    ys = np.array([0, .03, .25, .5, .75, .97, 1.0])
    V = np.zeros((len(A_), len(ys), 3))
    for j, t in enumerate(ys):
        q = np.where(R_ < 1, 1.0 if j in (0, len(ys) - 1) else R_, 1.0) * r * (1 - .13 * t ** 2.0)
        V[:, j] = np.stack([x + np.cos(A_) * q, np.full(len(A_), y0 + hb + H * t), z - np.sin(A_) * q], -1)
    N = np.zeros_like(V)
    d = np.roll(V[:-1, 2], -1, 0) - np.roll(V[:-1, 2], 1, 0)
    m = np.stack([-d[:, 2], np.zeros(len(d)), d[:, 0]], -1)
    aus = np.stack([np.cos(A_[:-1]), np.zeros(n * 4), -np.sin(A_[:-1])], -1)
    m *= np.sign((m * aus).sum(1))[:, None]
    m /= np.linalg.norm(m, axis=1, keepdims=True)
    N[:-1] = m[:, None]
    N[-1] = N[0]
    UV = np.stack(np.broadcast_arrays(A_[:, None] * r, (y0 + H * ys)[None]), -1)
    g.grid(mat, V, N, UV, **k)
    kapitell(g, w, x, z, y1 - hc, hc, r, mat, **k)


def kapitell(g, w, x, z, y0, h, r, mat, **k):
    """freistehendes Kompositkapitell: zwei Blattkränze, die weit ausladen, vier Eckvoluten unter geschweiftem Abakus"""
    t, n = w.t[0], w.n[0]
    U = lambda a: np.array([t[0] * math.sin(a) + n[0] * math.cos(a), 0.0, t[1] * math.sin(a) + n[1] * math.cos(a)])
    o = np.array([x, y0, z])
    auf = np.array([0, 1.0, 0])
    g.lathe(mat, (x, z), [(r * .88, y0 - .02), (r * 1.02, y0), (r * 1.04, y0 + .04), (r * .92, y0 + .06), (r * .92, y0 + .55 * h), (r * 1.22, y0 + .86 * h)], 16, **k)
    # Abakus: vier eingezogene Seiten
    P4, e = [], r * 1.62
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        for q, f in ((-.10, 1.40), (.10, 1.40), (.50, 1.03), (math.pi / 4, .93), (math.pi / 2 - .50, 1.03)):
            P4.append(o + U(a + q) * e * f)
    ring = [(p[0], p[2]) for p in P4]
    ring = ring if inhalt(ring) < 0 else ring[::-1]
    g.sweep(mat, ring, [(-.10, y0 + .86 * h), (-.02, y0 + .87 * h), (-.02, y0 + .92 * h), (.02, y0 + .95 * h), (.02, y0 + h), (-.10, y0 + h)], closed=True, smooth=False, **k)
    g.poly(mat, [(a, y0 + .86 * h, b) for a, b in ring], n=(0, -1, 0), **k)
    vor, g.grp = g.grp, 'nah'
    for i in range(8):
        a = i * math.pi / 4
        g.leaf(o + U(a) * r * .90 + auf * .06, U(a), auf, h * .42, r * .80, r * .50, mat, nu=5, nv=6, **k)
        a += math.pi / 8
        g.leaf(o + U(a) * r * .90 + auf * .06, U(a), auf, h * .72, r * .74, r * .62, mat, nu=5, nv=6, **k)
    for i in range(4):                                      # Voluten: Band vom Kelch zur Ecke, dort eingerollt
        a = math.pi / 4 + i * math.pi / 2
        q = U(a + math.pi / 2)
        for sg in (-1, 1):
            pts = [o + U(a) * r * 1.0 + auf * h * .56 + q * sg * r * .34]
            c = o + U(a) * r * 1.72 + auf * h * .72 + q * sg * r * .10
            for j in range(12):
                b = 2.4 - j * .62
                R_ = h * .135 * (1 - j / 14)
                pts.append(c + U(a) * R_ * math.cos(b) + auf * R_ * math.sin(b))
            g.tube(mat, pts, r * .115, 5, **k)
        b = i * math.pi / 2                                 # Rosette in der Seitenmitte
        g.leaf(o + U(b) * r * 1.36 + auf * h * .80, U(b), auf, h * .22, r * .55, r * .22, mat, nu=3, nv=4, **k)
    g.grp = vor


def feld(g, w, s0, s1, y0, y1, d=0.0, tief=.04, br=.07, mat=PUTZ):
    """Rahmenleiste eines Wandfelds"""
    if lmlib.GROB:
        return
    g.sweep(mat, [(s0, y0), (s0, y1), (s1, y1), (s1, y0)], [(0, d), (0, d + tief), (-br * .5, d + tief), (-br, d)], w=w, plane='v', closed=True, smooth=False, **P)


def dachplan(g, Q, f, mat=DACH):
    """Dachfläche über einem Vieleck im Grundriss (s, v); f(s, v) = Höhe"""
    if len(Q) > 2 and abs(inhalt(Q)) > .02:
        for T in konvexe(Q):
            dach(g, [(s, v, f(s, v)) for s, v in T], mat)


NEIG = (FIRST + .15 - 17.0) / 13.25                         # Dachneigung der Flügel
vorn_h = lambda s, v: 17.0 - v * NEIG                       # vordere Dachfläche
hof_h = lambda s, v: 17.0 + (v - HOFWAND) * NEIG
VF = np.array([.5718, .7560, -.3187])                       # Vorderfläche des Keils als (s, v, h), Bezugspunkt am Fuß der Schneide
VW = np.array([-.9732, -.2246, .0487])                      # Westfläche
SCHNEIDE = np.array([-35.0, 6.8, 0.0])


def ausserhalb(Q, f, n, mass=1.0):
    """Teil eines Dachvielecks, der vor einer Keilfläche liegt; mass = so weit läuft das Dach noch in den Keil"""
    a = f(1, 0) - f(0, 0)
    b = f(0, 1) - f(0, 0)
    # n (s, v, h) mit h = a s + b v + c
    na, nb = n[0] + n[2] * a, n[1] + n[2] * b
    c = n @ SCHNEIDE - n[2] * f(0, 0)
    return schneide(Q, -na, -nb, -(c - mass))
