"""Japanisches Palais: gemeinsame Maße, Fassadenachsen, Gebälk, Dächer und Kuppeln der vier Teilmodelle.

Rahmen: Ursprung in der Mitte des Palais, x = a (nach Südosten), z = b (zum Palaisgarten und zur Elbe), y = Höhe im Spiel.
Grundriss aus LoD2 (DESNATPU1000C4jy), Achsen und Höhen aus vier entzerrten Fotos (Genauigkeit 0,1 bis 0,3 m), Hof nach Gurlitt 1903.

Belegt: Platzfront, Gartenfront und Südostseite aus Fotos, Gliederung der Hofwände aus Gurlitts Aufrissen und zwei Hoffotos.
Angenommen: Nordwestseite spiegelbildlich zur Südostseite, Hofflügel dort, wo kein Foto den Boden zeigt (Rücksprung der Obergeschosse, Terrassen),
Tiefe der Loggia und der Kuppeln, geschlossene Hoftür, alle Räume hinter den Fenstern. Weggelassen: Banner, Gerüste, Pergola und Sommerbauten.
Die Kupferdächer sind nach heutigen Fotos ungleichmäßig patiniert, unter Gauben und Schornsteinen laufen dunklere Bahnen.
"""
import math
import os
import sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
for _p in ('../altstadt', '../landmarks'):
    _q = os.path.normpath(os.path.join(HIER, _p))
    if _q not in sys.path:
        sys.path.append(_q)
import lmlib
import stadtlib
from stadtlib import *

OX, OZ, YAW = 538.96, -1040.79, -62.993
RI, HG, FR, AR, FO = 17.84, 16.72, 16.02, 15.50, 15.38      # Rinne, Kranzgesims, Fries, Architrav, Oberkante der Wandfelder
GU, GF, GV = 6.78, 6.42, 5.92                               # Gurt über dem Erdgeschoss, sein Fries, Unterkante
SK, SO = 1.19, 2.16                                         # Kellersockel, Sohlbankband
FUSS, FIRST = -2.6, 21.6
PA, PI_, PNV, PNH = 36.65, 24.30, -26.06, -13.65            # Eckpavillons: außen, innen, Platzseite vorn und hinten
PSV, PSH = 31.50, 18.70                                     # Eckpavillons an der Gartenseite
RN, RS, RA = -24.75, 29.85, 36.05                           # Fluchten der Rücklagen: Platz, Garten, Seiten
RVL, RVR = -4.95, 9.90                                      # Mittelrisalite der Seiten
POR = 9.32                                                  # Anschluss der Rücklagen, knapp hinter der Seitenwand des Portikus
HN, HS, HE, HO = -14.90, 12.98, 21.50, 24.60                # Hof: Straßenflügel, Gartenflügel, Seiten im Erdgeschoss und darüber
NUT = .40                                                   # Schichthöhe der Fugen im Erdgeschoss
HOLZ, KU = 'FensterOliv', 'Kupfer'
MUSEUM, SAAL, KELLER = 5, 1, 2
FAS = [(.25, 0), (.25, .10), (.19, .13), (.14, .08), (.04, .08), (.0, .05)]        # Fasche der Fenster
FAE = [(.25, 0), (.25, .08), (.03, .10), (.0, .07)]                               # glatte Fasche im Erdgeschoss


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 40.0, "zelle": 26.0, "boden": -.2, "notes": notiz}, **k)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    """Kamera der Kontrollbilder: Standort und Ziel in Hauskoordinaten, zurück in Weltkoordinaten"""
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


# ---------------------------------------------------------------- Wandflächen
def stufe(g, w, s, dl, dr, y0, y1, **k):
    """Seitenfläche zwischen zwei Wandstreifen verschiedener Tiefe (links dl, rechts dr)"""
    if abs(dl - dr) > 1e-4 and y1 > y0:
        grob, lmlib.GROB = lmlib.GROB, 0.0                                       # auch in der Fernstufe: ohne die Seitenfläche bleibt ein Schlitz
        g.sweep(k.pop('mat', 'Stone'), [(s, dl), (s, dr)], [(0, y0), (0, y1)], w=w, smooth=False, **k)
        lmlib.GROB = grob


def streifen(g, w, S, y0, y1, **k):
    """Wand aus senkrechten Streifen S = [(s0, s1, Tiefe, Öffnungen)], Sprünge erhalten ihre Seitenflächen"""
    S = sorted([q if len(q) > 3 else q + ((),) for q in S])
    for i, (a, b, d, ops) in enumerate(S):
        lochwand(g, w, a, b, y0, y1, list(ops), d=d, **k)
        if i:
            stufe(g, w, a, S[i - 1][2], d, y0, y1, **k)


def leiste(g, w, s0, s1, y0, y1, d0, d1, faces='ftb', c=0.0, **k):
    g.box(w, s0, s1, y0, y1, d0, d1, k.pop('mat', 'Stone'), faces=faces, c=c, **k)


def ecke(P, i, n=.30, t=.08):
    """Hausecke mit eingezogenem Eckstreifen: fünf Punkte statt einem (Laufrichtung wie Wand)"""
    a, p, c = (np.array(P[j], float) for j in (i - 1, i, i + 1))
    t0, t1 = (p - a) / np.linalg.norm(p - a), (c - p) / np.linalg.norm(c - p)
    n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]])
    q = [p - t0 * n, p - t0 * n - n0 * t, p - n0 * t - n1 * t, p + t1 * n - n1 * t, p + t1 * n]
    return [(float(x), float(z)) for x, z in q]


def kasten_(g, x0, z0, x1, z1, y0, y1):
    """Kollisionsquader"""
    g.kol([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1)


def rampe(g, x0, x1, zo, yo, zu, yu):
    """Freitreppe für die Physik: schiefe Ebene auf den Stufenkanten statt einzelner Tritte"""
    q = [(x0, yo, zo), (x1, yo, zo), (x1, yu, zu), (x0, yu, zu)]
    g.col += [q[0], q[1], q[2], q[0], q[2], q[3]]


def ring(P, ecken, n=.30, t=.08):
    """Grundrisslinie, an den genannten Punkten mit eingezogenen Eckstreifen"""
    out = []
    for i, p in enumerate(P):
        out += ecke(P, i, n, t) if i in ecken else [p]
    return out


SOCKEL = [(.30, FUSS), (.30, SK - .06), (.25, SK), (.11, SK), (.11, 1.76), (.07, 1.80), (.05, 1.80), (.05, SO - .03), (.02, SO), (-.05, SO)]


def eckwand(g, P, alt, eg=None):
    """Eckstreifen vom Fuß bis zum Architrav, im Erdgeschoss mit den Fugen der Nachbarflächen; eg = eigenes Alter des Erdgeschosses"""
    pr = list(SOCKEL[:-1]) + nutprofil(SO, GV - .32) + [(0, GV - .32)]
    # kurzes gerades Stück an beiden Enden: sonst richtet sich die Gehrung des vorstehenden Sockels nach dem Rücksprung und lässt ein Loch
    Q = [np.array(p, float) for p in P]
    if len(Q) == 5:
        t0, t1 = Q[2] - Q[1], Q[3] - Q[2]
        P = [tuple(Q[0] - t0 / np.linalg.norm(t0) * .003)] + list(P) + [tuple(Q[-1] + t1 / np.linalg.norm(t1) * .003)]
    elif np.linalg.norm(Q[1] - Q[0]) > np.linalg.norm(Q[-1] - Q[-2]):
        t1 = Q[-2] - Q[-3] if np.linalg.norm(Q[-2] - Q[-3]) > .1 else Q[-3] - Q[-4]
        P = list(P) + [tuple(Q[-1] + t1 / np.linalg.norm(t1) * .003)]
    else:
        t0 = Q[2] - Q[1] if np.linalg.norm(Q[2] - Q[1]) > .1 else Q[3] - Q[2]
        P = [tuple(Q[0] - t0 / np.linalg.norm(t0) * .003)] + list(P)
    # Die Fernstufe strafft den Grundriss und verlöre dabei die kurzen Enden. Der Streifen behält deshalb seine Punkte, nur das Profil wird einfacher
    grob, lmlib.GROB = lmlib.GROB, 0.0
    if grob:
        pr = [SOCKEL[0], SOCKEL[len(SOCKEL) // 2 - 1], (0, SO), (0, GV - .32)] if lmlib.FLACH else list(SOCKEL[:-1:2]) + [(0, SO), (0, GV - .32)]
    g.sweep('Stone', P, pr, ash=1, age=alt if eg is None else eg, smooth=False)
    g.sweep('Stone', P, [(0, GV - .32), (0, AR)], ash=1, age=alt, smooth=False)
    lmlib.GROB = grob


def nutprofil(y0, y1, d=0.0, tief=.035):
    """Wandprofil mit waagerechten Fugen im Abstand NUT"""
    pr = [(d, y0)]
    n = int(math.floor((y1 - y0) / NUT + .02))
    for i in range(1, n + 1):
        y = y1 - (n - i) * NUT
        if lmlib.FLACH or y > y1 - .05:
            continue
        pr += [(d, y - .030), (d - tief, y - .008), (d - tief, y + .008), (d, y + .030)]
    return pr + [(d, y1)]


def gurt(g, P, alt, closed=False, w=None):
    """Gurtgesims zwischen Erdgeschoss und Obergeschoss: schmale Leiste, Fries, Platte"""
    g.sweep('Stone', P, [(0, GV), (.05, GV + .03), (.09, GV + .10), (.09, GV + .16), (.02, GV + .18), (.02, GF), (.06, GF + .03), (.11, GF + .10),
                         (.22, GF + .15), (.24, GF + .19), (.24, GF + .29), (.20, GU - .02), (-.10, GU + .01)], w=w, closed=closed, age=alt + .22, ash=0)


def gebaelk(g, P, alt, closed=False, rinne=True, mat='Stone', aus=.76, w=None):
    """Architrav, glatter Fries und Kranzgesims mit Rinne; aus = Ausladung"""
    f = aus / .76
    g.sweep(mat, P, [(0, AR), (.05, AR), (.05, AR + .14), (.09, AR + .16), (.09, AR + .32), (.13, AR + .36), (.18, AR + .44), (.18, FR), (.04, FR + .015)], w=w, closed=closed, age=alt + .10, ash=0)
    g.sweep(mat, P, [(.04, FR + .015), (.04, HG)], w=w, closed=closed, age=alt + .02, ash=1)
    g.sweep(mat, P, [(.04, HG), (.10, HG + .03), (.12, HG + .10), (.20, HG + .17), (.26, HG + .20), (.28, HG + .28), (.58 * f, HG + .33), (.60 * f, HG + .37), (.60 * f, HG + .62),
                     (.64 * f, HG + .66), (.70 * f, HG + .76), (.75 * f, HG + .90), (.76 * f, HG + .96), (-.05, HG + 1.02)], w=w, closed=closed, age=alt + .24, ash=0)
    if rinne:
        g.sweep(KU, P, [(.70 * f, HG + .97), (.80 * f, HG + 1.00), (.88 * f, HG + 1.06), (.90 * f, RI), (.86 * f, RI), (.82 * f, HG + 1.05), (.60 * f, HG + 1.03)], w=w, closed=closed, age=.84, ash=0)


# ---------------------------------------------------------------- Fensterachsen
def kreuz(g, w, o, y, zz, br=.075):
    """Kämpfer mit Profil und starker Setzpfosten vor den Sprossen"""
    if lmlib.FLACH:
        return
    h = o.half(y)
    g.box(w, o.c - h, o.c + h, y - .07, y + .07, zz + .03, zz + .12, HOLZ, faces='ftb', **N0)
    g.box(w, o.c - br, o.c + br, o.y0, float(o.hi(o.c)) - .02, zz + .03, zz + .085, HOLZ, faces='flr', **N0)


def fenster_(g, w, s, br, y0, y1, kind='seg', rise=.26, d=0.0, frame=FAS, rows=6, cols=4, kaempfer=.5, dep=.34, alt=.4, raum=MUSEUM, bank=False):
    """Fenster des Palais: Sprossenraster vier Felder breit, Kämpfer in der Höhe 'kaempfer' (Anteil), Laibung und Fasche"""
    o = Op(s, br, y0, y1, kind, rise)
    r0, g.raum = g.raum, raum
    g.fenster(w, o, dep, d=d, frame=frame, cols=cols, rows=rows, bar=.032, rahmen=.07, glas='GlasHaus', holz=HOLZ, age=alt, ash=0)
    g.raum = r0
    zz = d - dep + .02
    if kaempfer:
        kreuz(g, w, o, y0 + (o.top - y0) * kaempfer, zz)
    if bank:
        q = max([f[0] for f in frame]) if frame else .1
        g.box(w, o.a - q, o.b + q, y0 - .16, y0, d, d + .13, age=alt + .2, ash=0)
    return o


def bogenfenster(g, w, s, br, y0, y1, d=0.0, frame=FAS, rows=5, dep=.34, alt=.4, raum=MUSEUM, tuer=False, flach=None):
    """Rundbogenfenster: im Bogenfeld Halbkreis mit vier Strahlen, darunter Sprossenraster; y1 = Kämpferhöhe"""
    o = Op(s, br, y0, y1, 'arch')
    if flach:
        o.rise = flach
        o.top = y1 + flach
    r0, g.raum = g.raum, raum
    g.fenster(w, o, dep, d=d, frame=frame, cols=1, rows=1, rahmen=.07, glas='GlasHaus', holz=HOLZ, age=alt, ash=0)
    g.raum = r0
    if lmlib.FLACH:
        return o
    zz, h = d - dep + .02, br / 2
    kreuz(g, w, Op(s, br, y0, y1), y1, zz)
    for i in (1, 3):
        x = o.a + br * i / 4
        g.box(w, x - .016, x + .016, y0, y1, zz, zz + .035, HOLZ, faces='flr', **N0)
    for j in range(1, rows):
        y = y0 + (y1 - y0) * j / rows
        g.box(w, o.a, o.b, y - .016, y + .016, zz, zz + .035, HOLZ, faces='ftb', **N0)
    if tuer:                                                # geschlossene Brüstungsfelder der Türflügel
        for q in (-1, 1):
            g.box(w, s + q * h * .52 - h * .40, s + q * h * .52 + h * .40, y0 + .10, y0 + (y1 - y0) * .30, zz, zz + .05, HOLZ, **N0)
    # Fächer im Bogenfeld
    f = o.rise / h
    ri = h * .52
    P = [(s - ri * math.cos(t), y1 + ri * f * math.sin(t)) for t in np.linspace(0, math.pi, 11)]
    g.sweep(HOLZ, P, [(.018, 0), (.018, .035), (-.018, .035), (-.018, 0)], w=w, plane='v', base=zz, **N0)
    for t in (36, 72, 108, 144):
        c, q = math.cos(math.radians(t)), math.sin(math.radians(t))
        n = np.array([-q, c]) * .016
        A, B = np.array([s - ri * c, y1 + ri * f * q]), np.array([s - h * .97 * c, y1 + h * f * .97 * q])
        g.sweep(HOLZ, [tuple(A), tuple(B)], [(.016, .0), (.016, .035), (-.016, .035), (-.016, 0)], w=w, plane='v', base=zz, **N0)
    return o


def ovaltafel(g, w, s, y0, y1, br, d, alt):
    """Brüstungstafel: drei verschlungene Ovale in einem vertieften Feld"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    q = [(s - br / 2, y0), (s - br / 2, y1), (s + br / 2, y1), (s + br / 2, y0)]
    g.sweep('Stone', q, [(.02, d), (.02, d + .035), (-.03, d + .035), (-.05, d)], w=w, plane='v', closed=True, age=alt, ash=0)
    h = (y1 - y0) / 2 - .05
    for i in (-1, 0, 1):
        c = s + i * br * .315
        P = [(c - br * .155 * math.cos(t), (y0 + y1) / 2 + h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
        g.sweep('Stone', P, [(.0, d), (.0, d + .05), (-.055, d + .05), (-.055, d)], w=w, plane='v', closed=True, age=alt, ash=0)
    for i in (-.5, .5):
        g.scheibe(w, s + i * br * .315, (y0 + y1) / 2, [(.05, d), (.04, d + .06), (0, d + .07)], 6, age=alt, ash=0)
    g.grp = vor


def verdachung(g, w, s, y, br, d, alt, aus=.36):
    """gerade Verdachung mit Karnies"""
    g.sweep('Stone', [(s - br / 2 + .12, y), (s + br / 2 - .12, y)], [(.40, 0), (.40, .09), (.34, .09), (.30, .13), (.30, 0)], w=w, plane='v', base=d, caps=True, age=alt, ash=0)
    p = [(0, y + .10), (.05, y + .12), (.09, y + .20), (.14, y + .24), (aus - .06, y + .27), (aus - .04, y + .40), (aus, y + .43), (aus, y + .47), (0, y + .53)]
    g.sweep('Stone', [(s - br / 2 + .1, d), (s - br / 2 + .1, d + .10), (s + br / 2 - .1, d + .10), (s + br / 2 - .1, d)], [(q[0] - .10 if q[0] > .1 else 0, q[1]) for q in p], w=w, age=alt + .15, ash=0)


def schweifhaube(g, w, s, y, br, d, alt, aus=.42):
    """geschweifte Verdachung der Seitenrisalite: gerade Enden, flacher Segmentbogen in der Mitte"""
    h, m = br / 2, br * .30
    P = [(s - h, y), (s - m - .12, y), (s - m, y + .05)]
    P += [(s + m * u, y + .10 + .34 * math.cos(u * math.pi / 2) ** .8) for u in np.linspace(-.86, .86, 9)]
    P += [(s + m, y + .05), (s + m + .12, y), (s + h, y)]
    g.sweep('Stone', P, [(.32, 0), (.32, aus), (.26, aus), (.20, aus * .90), (.17, aus * .62), (.10, aus * .55), (.06, aus * .28), (0, aus * .20), (0, 0)], w=w, plane='v', base=d, caps=True, age=alt + .12, ash=0)


# ---------------------------------------------------------------- Fassadenabschnitte
def sockelzone(g, w, s0, s1, achsen, alt, br=1.76, keller=True):
    """Kellersockel mit vergitterten Fenstern und Sohlbankband"""
    ops = []
    if keller:
        for s in achsen:
            o = Op(s, br, .04, .84)
            r0, g.raum = g.raum, KELLER
            g.fenster(w, o, .30, d=.30, cols=3, rows=2, bar=.05, rahmen=.05, glas='GlasHaus', holz='Eisen', age=alt + .3, ash=0)
            g.raum = r0
            if not lmlib.GROB:
                vor, g.grp = g.grp, 'nah'
                for i in range(1, 9):
                    x = o.a + br * i / 9
                    g.box(w, x - .008, x + .008, o.y0, o.y1, .12, .136, 'Eisen', faces='flr', **N0)
                g.grp = vor
            ops.append(o)
    g.panel(w, s0, s1, FUSS, SK - .06, ops, d=.30, age=alt + .22, ash=1)
    g.sweep('Stone', [(s0, 0), (s1, 0)], SOCKEL[1:], w=w, age=alt + .16, ash=1)


def erdgeschoss(g, w, s0, s1, achsen, alt, art='seg', br=1.76, oben=5.18, unten=2.20, nut=True, felder=()):
    """Erdgeschosswand zwischen Sockel und Gurt. art: seg Stichbogen, rect gerader Sturz, arch Rundbogen"""
    ops = []
    for s in achsen:
        if art == 'arch':
            ops.append(bogenfenster(g, w, s, br, unten, oben - br / 2, frame=FAE, alt=alt))
        else:
            r = .22 if art == 'seg' else None
            ops.append(fenster_(g, w, s, br, unten, oben - (r or 0), art, r, frame=FAE, kaempfer=.53, alt=alt))
        # Sohlbankblöcke unter der Fasche
        for q in (-1, 1):
            g.box(w, s + q * (br / 2 + .13) - .19, s + q * (br / 2 + .13) + .19, 1.80, unten + .02, 0, .13, age=alt + .1, ash=0)
    if nut:
        g.panel(w, s0, s1, SO, GV, ops, d=-.036, age=alt, ash=0)
        oben_ = GV - .32
        kanten = [s0] + [x for s in achsen for x in (s - br / 2 - .26, s + br / 2 + .26)] + [s1]
        for a, b in zip(kanten[::2], kanten[1::2]):
            if b - a > .08:
                g.sweep('Stone', [(a, -.036), (a, 0), (b, 0), (b, -.036)], nutprofil(SO, oben_), w=w, smooth=False, age=alt, ash=1)
        g.box(w, s0, s1, oben_, GV, -.036, 0, faces='fb', age=alt, ash=1)
    else:
        S, x = [], s0
        for a, b in felder:
            S += [(x, a, 0.0, [o for o in ops if x <= o.c <= a]), (a, b, -.05)]
            x = b
        S.append((x, s1, 0.0, [o for o in ops if x <= o.c <= s1]))
        g.rect(w, s0, s1, SO, 2.45, 0, age=alt, ash=1) if False else None
        streifen(g, w, S, SO, GV - .30, age=alt, ash=1)
        g.box(w, s0, s1, GV - .30, GV, -.05, 0, faces='fb', age=alt, ash=1)


def og_pavillon(g, w, s0, s1, achsen, alt, h=1.41, mitte='jp_baldachin', seite='jp_ranke'):
    """Obergeschosse der Eckpavillons: vertiefte Achsfelder zwischen Lisenen, Stichbogenfenster"""
    S, x, n = [], s0, len(achsen)
    for i, s in enumerate(achsen):
        a = fenster_(g, w, s, 1.76, 7.71, 11.03, 'seg', .23, d=-.07, alt=alt)
        b = fenster_(g, w, s, 1.76, 13.40, 14.66, 'seg', .23, d=-.07, rows=3, kaempfer=None, alt=alt)
        S += [(x, s - h, 0.0), (s - h, s + h, -.07, [a, b])]
        x = s + h
        g.box(w, s - 1.13, s + 1.13, 13.14, 13.38, -.07, .05, age=alt + .1, ash=0)                       # Sohlbank des zweiten Geschosses
        g.box(w, s - .80, s + .80, 12.62, 13.02, -.07, -.035, faces='flrt', age=alt, ash=0)
        ovaltafel(g, w, s, 6.96, 7.52, 1.52, -.02, alt + .22)
        g.box(w, s - 1.0, s + 1.0, GU, 7.66, -.07, -.02, age=alt + .12, ash=0)
        mi = i == n // 2
        if not mi:
            verdachung(g, w, s, 11.95, 2.86, -.07, alt + .12)
        nm = mitte if mi else seite
        if nm:
            x_, z_ = w.xz(s, -.07)
            g.fig(nm, x_, 11.05 if mi else 11.12, z_, w.yaw(s), 1.0)
        if mi:                                                    # Volutenohren neben dem Mittelfenster
            for q in (-1, 1):
                g.scheibe(w, s + q * 1.16, 11.06, [(.13, -.07), (.13, .05), (.08, .03), (.05, .08), (0, .09)], 10, age=alt + .1, ash=0)
                g.scheibe(w, s + q * 1.13, 10.62, [(.08, -.07), (.08, .04), (0, .07)], 8, age=alt + .1, ash=0)
    S.append((x, s1, 0.0))
    streifen(g, w, S, GU, AR if lmlib.FLACH else FO, age=alt, ash=1)
    g.box(w, s0, s1, FO, AR, -.07, 0, faces='fb', age=alt, ash=1)
    for a, b, d, *_ in S:                                          # Postamente der Lisenen
        if d == 0 and b - a > .1:
            g.box(w, a, b, GU, 7.66, 0, .05, faces='flrt', c=.02, age=alt + .12, ash=0)


def og_ruecklage(g, w, s0, s1, achsen, alt, art='seg', br=1.70, y1=(11.42, 15.02), y0=(7.75, 13.62), felder=(), haube_=False, brust=False, frame=FAS):
    """Obergeschosse der Rücklagen: glatte Wand, auf Wunsch schmale vertiefte Felder zwischen den Fenstern"""
    ops = []
    for s in achsen:
        r = .30 if art == 'seg' else None
        for k, (u, o) in enumerate(zip(y0, y1)):
            kd = 'seg' if (art == 'seg' or (art == 'misch' and k)) else 'rect'
            r = (.30 if k == 0 else .22) if kd == 'seg' else None
            ops.append(fenster_(g, w, s, br, u, o - (r or 0), kd, r, rows=6 if k == 0 else 3, kaempfer=.5 if k == 0 else None, alt=alt, frame=frame, bank=True))
        g.box(w, s - br * .46, s + br * .46, y1[0] + .62, y0[1] - .52, 0, .03, faces='flrt', age=alt, ash=0)
        if haube_:
            verdachung(g, w, s, y1[0] + .28, br + .95, 0, alt + .1, .28)
        if brust:
            ovaltafel(g, w, s, 6.98, 7.50, br * .86, .02, alt + .2)
        g.box(w, s - br / 2 - .27, s + br / 2 + .27, GU, y0[0] - .16, 0, .035, faces='flrt', age=alt + .08, ash=0)
    S, x = [], s0
    for a, b in felder:
        S += [(x, a, 0.0, [o for o in ops if x <= o.c <= a]), (a, b, -.05)]
        x = b
    S.append((x, s1, 0.0, [o for o in ops if x <= o.c <= s1]))
    g.box(w, s0, s1, GU, 7.62, -.05, .02, faces='ft', age=alt + .08, ash=1)
    streifen(g, w, S, 7.62, AR if lmlib.FLACH else FO, age=alt, ash=1)
    g.box(w, s0, s1, FO, AR, -.05, 0, faces='fb', age=alt, ash=1)


def fallrohr(g, w, s, y1=17.0, y0=-.1, d=.16):
    """Kupferrohr in der Ecke zwischen zwei Baukörpern"""
    x, z = w.xz(s, d)
    g.tube(KU, [(x, y, z) for y in np.linspace(y0, y1, 4)], .075, 7, age=.86, ash=0)
    g.box(w, s - .16, s + .16, y1 - .1, y1 + .30, d - .12, d + .16, KU, age=.86, ash=0)
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(y0 + 1.0, y1, 2.6):
        g.lathe(KU, (x, z), [(.088, y), (.092, y + .02), (.092, y + .05), (.088, y + .07)], 7, age=.9, ash=0)
    g.grp = vor


# ---------------------------------------------------------------- Dächer
HELM = [(0, 17.80), (.68, 18.32), (1.30, 19.00), (1.86, 19.85), (2.24, 20.75), (2.48, 21.55), (2.62, 22.10)]
HAUBE = [(2.44, 22.34), (3.05, 22.72), (3.62, 23.16), (4.26, 23.98), (4.80, 24.90), (5.16, 25.80), (5.34, 26.30)]


def helm(g, a0, b0, a1, b1, prof, alt=.35, mat=KU, grat=True):
    """vierseitiges Dach mit geschweiften Flächen: prof = [(Einzug, Höhe)] ab Traufe. v läuft in der Falllinie, die Falze stehen auf der Traufe"""
    pr = np.array(prof, float)
    if lmlib.FLACH:
        pr = pr[[0] + list(range(2, len(pr) - 1, 2)) + [len(pr) - 1]] if len(pr) > 4 else pr
    t = np.gradient(pr, axis=0)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
    m = 1 if lmlib.GROB else 4
    f = np.linspace(-1, 1, m + 1)
    for q, (A, B, C) in enumerate((((a1 - a0) / 2, (b1 - b0) / 2, 0), ((b1 - b0) / 2, (a1 - a0) / 2, 90), ((a1 - a0) / 2, (b1 - b0) / 2, 180), ((b1 - b0) / 2, (a1 - a0) / 2, 270))):
        c, s = round(math.cos(math.radians(C))), round(math.sin(math.radians(C)))
        X = np.outer(f, A - pr[:, 0])
        Z = np.repeat((B - pr[:, 0])[None], m + 1, 0)
        Y = np.repeat(pr[:, 1][None], m + 1, 0)
        nl = np.hypot(t[:, 0], t[:, 1])
        ny, nz = np.repeat((t[:, 0] / nl)[None], m + 1, 0), np.repeat((t[:, 1] / nl)[None], m + 1, 0)
        o = ((a0 + a1) / 2, (b0 + b1) / 2)
        V = np.stack([o[0] + c * X + s * Z, Y, o[1] - s * X + c * Z], -1)
        N = np.stack([s * nz, ny, c * nz], -1)
        g.grid(mat, V, N, np.stack([X + 40 * q, np.repeat(L[None], m + 1, 0)], -1), age=alt, ash=0)
    if grat and not lmlib.FLACH:
        for sa, sb in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            P = [((a0 + a1) / 2 + sa * ((a1 - a0) / 2 - e), y + .02, (b0 + b1) / 2 + sb * ((b1 - b0) / 2 - e)) for e, y in pr]
            g.tube(mat, P, .045, 6, age=alt + .2, ash=0)


def rechteck(a0, b0, a1, b1):
    """geschlossener Umriss in Laufrichtung der Wände"""
    return [(a0, b1), (a1, b1), (a1, b0), (a0, b0)]


def eckdach(g, a0, b0, a1, b1, alt=.34):
    """Dach eines Eckpavillons: geschweifter Helm, Blechgesims, eingezogene zweite Schweifung, Kappe mit Gesims. Maße der Wandflucht"""
    e = .70
    a0, b0, a1, b1 = a0 - e, b0 - e, a1 + e, b1 + e
    helm(g, a0, b0, a1, b1, HELM, alt)
    R = lambda q: rechteck(a0 + q, b0 + q, a1 - q, b1 - q)
    g.sweep(KU, R(2.62), [(0, 22.08), (.05, 22.12), (.10, 22.20), (.22, 22.24), (.24, 22.30), (.20, 22.35), (-.10, 22.38)], closed=True, age=alt + .25, ash=0)
    helm(g, a0, b0, a1, b1, HAUBE, alt + .04)
    g.sweep(KU, R(5.34), [(0, 26.28), (.03, 26.36), (.16, 26.42), (.42, 26.46), (.45, 26.52), (.38, 26.60), (.10, 26.68), (-.30, 27.10), (-.40, 27.30), (-.46, 27.32)], closed=True, age=alt + .22, ash=0)
    q = 5.34 + .46
    P = R(q)
    g.poly(KU, [(x, 27.32, z) for x, z in P], n=(0, 1, 0), age=alt + .2, ash=0)
    x, z = (a0 + a1) / 2, (b0 + b1) / 2
    g.tube('Eisen', [(x, 27.3, z), (x, 28.4, z), (x, 29.6, z)], [.030, .022, .012], 5, **N0)


def schleppgaube(g, w, s, y0, y1, br, vorn, tief, alt=.5, steig=.30):
    """liegende Dachgaube: dunkler Fensterkasten, weit ausladendes Schleppdach. w = Linie der Traufe, vorn = Abstand der Stirn nach innen"""
    d = -vorn
    o = Op(s, br - .26, y0 + .12, y1 - .10)
    r0, g.raum = g.raum, KELLER
    g.fenster(w, o, .10, d=d, mat=KU, cols=2, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=HOLZ, age=.8, ash=0)
    g.raum = r0
    g.panel(w, s - br / 2, s + br / 2, y0 - .25, y1, [o], d=d, mat=KU, age=.78, ash=0)
    a, b, v = s - br / 2 - .16, s + br / 2 + .16, d + .30
    n = .10 + steig * tief                                             # das Schleppdach steigt flach zur Dachfläche an
    for q, m in ((s - br / 2, -1), (s + br / 2, 1)):
        P = [(d, y0 - .4), (d, y1), (d - tief, y1 + n - .05), (d - tief, y0 - .4)]
        t, nn = w.at(np.array(.1))
        g.poly(KU, [(w.xz(q, e)[0], y, w.xz(q, e)[1]) for e, y in P], n=(m * float(nn[1]), 0, -m * float(nn[0])), age=.72, ash=0)
    P = [(a, v), (b, v), (b, d - tief), (a, d - tief)]
    ob = [(w.xz(p, q)[0], y1 + (.06 if q == v else n), w.xz(p, q)[1]) for p, q in P]
    g.dach(KU, ob, age=alt, ash=0)
    g.poly(KU, [(x, y - .07, z) for x, y, z in ob][::-1], age=.85, ash=0)
    for i in range(4):
        p, q = ob[i], ob[(i + 1) % 4]
        g.poly(KU, [(p[0], p[1] - .07, p[2]), (q[0], q[1] - .07, q[2]), q, p], age=.6, ash=0)


def satteldach(g, u0, v0, u1, v1, uf, y0=17.80, first=FIRST, alt=.34, laengs='b'):
    """Zwischentrakt: zwei Dachflächen von Traufe u0 über First uf zu Traufe u1. laengs = Achse, in der der Trakt verläuft"""
    P = (lambda u, y, v: (v, y, u)) if laengs == 'a' else (lambda u, y, v: (u, y, v))
    for u in (u0, u1):
        l = math.hypot(uf - u, first - y0)
        n = max(1, 1 if lmlib.GROB else int(abs(v1 - v0) / 4))
        V = np.array([[P(u, y0, v), P(uf, first, v)] for v in np.linspace(v0, v1, n + 1)])
        q = np.array(P((first - y0) * (1 if u > uf else -1), abs(uf - u), 0)) / l
        N = np.broadcast_to(q, V.shape)
        UV = np.array([[(v, 0), (v, l)] for v in np.linspace(v0, v1, n + 1)])
        g.grid(KU, V, N, UV, age=alt, ash=0)
    if not lmlib.FLACH:
        g.tube(KU, [P(uf, first + .03, v0), P(uf, first + .03, v1)], .07, 6, age=alt + .2, ash=0)


def schornstein(g, x, z, y0=20.6, alt=.86, ab=0.0):
    """verkleideter Kaminkopf mit zwei Gesimsen und geschmiedeter Krone; das Blech ist auf allen Fotos fast schwarzgrün"""
    R = lambda h: rechteck(x - h, z - h, x + h, z + h)
    h = .46
    g.sweep('KupferDunkel', R(h), [(.10, y0), (.10, 22.35 - ab), (.02, 22.45 - ab), (0, 22.45 - ab), (0, 24.05 - ab), (.06, 24.10 - ab), (.10, 24.18 - ab), (.10, 24.26 - ab), (.02, 24.30 - ab), (.02, 24.62 - ab), (.08, 24.68 - ab), (.14, 24.76 - ab), (.14, 24.86 - ab), (.02, 24.92 - ab)],
            closed=True, age=alt, ash=0)
    g.poly('KupferDunkel', [(a, 24.92 - ab, b) for a, b in R(h + .02)], n=(0, 1, 0), age=alt, ash=0)
    if lmlib.FLACH:
        return
    if not lmlib.GROB:
        for i in range(4):                                             # Spiegel der Seitenflächen
            P = R(h)
            w = Wand([P[i], P[(i + 1) % 4]])
            q = [(.16, 22.66 - ab), (.16, 23.86 - ab), (w.L - .16, 23.86 - ab), (w.L - .16, 22.66 - ab)]
            g.sweep('KupferDunkel', q, [(0, 0), (0, .03), (-.05, .03), (-.05, 0)], w=w, plane='v', closed=True, age=alt - .1, ash=0)
    # Krone aus vier starken Volutenbändern um eine Balusterspitze
    y = 24.92 - ab
    n = 4
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        c, s = math.cos(a), math.sin(a)
        prof = [(.26, y + .02), (.44, y + .10), (.50, y + .24), (.40, y + .36), (.24, y + .46), (.10, y + .60), (.05, y + .72)]
        g.tube('KupferDunkel', [(x + r * c, q, z + r * s) for r, q in prof], [.05, .075, .07, .055, .05, .045, .04] if not lmlib.GROB else .06, 6 if not lmlib.GROB else 3, age=alt, ash=0)
        if not lmlib.GROB:
            g.lathe('KupferDunkel', (x + .50 * c, z + .50 * s), [(0, y + .02), (.07, y + .06), (.09, y + .13), (.06, y + .20), (0, y + .22)], 7, age=alt, ash=0)
    g.lathe('KupferDunkel', (x, z), [(.30, y), (.20, y + .10), (.07, y + .22), (.06, y + .52), (.13, y + .60), (.17, y + .68), (.10, y + .78), (.05, y + .84), (.05, y + .96), (.13, y + 1.05), (.16, y + 1.15), (.11, y + 1.26), (.03, y + 1.38), (.012, y + 1.56), (0, y + 1.60)], 10, age=alt, ash=0)


KUPPEL = [(.0, 1.0, .845), (.15, .993, .812), (.30, .982, .745), (.45, .957, .668), (.58, .915, .606), (.70, .858, .550), (.80, .792, .498), (.88, .705, .456), (.94, .600, .428), (.98, .490, .408), (1.0, .405, .392)]


def kuppel(g, X, zm, Z, y0, y1, alt=.4, mat='KuppelGruen'):
    """Klostergewölbe mit breiten Eckbändern: vier gewölbte Felder, dazwischen Bänder mit radialen Falzen, die zum Scheitel hin auslaufen.
    X, Z halbe Breite und Tiefe am Fuß; KUPPEL = (Höhenanteil, Halbmesser, Halbmesser der Feldkante).
    Die Kuppel am Platz ist stark abgewittert (KuppelGruen), die am Garten so hell wie die übrigen Dächer"""
    K = KUPPEL[::2] if lmlib.FLACH else KUPPEL
    ys = np.array([y0 + (y1 - y0) * k[0] for k in K])
    ein = np.array([X * (1 - k[1]) for k in K])                         # Einzug gegen den Fuß, für beide Richtungen gleich
    ec = np.array([7.62 * (k[1] - k[2]) for k in K])                    # Breite der Eckbänder, bei beiden Kuppeln dieselbe
    XX, ZZ = X - ein, Z - ein
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ein), np.diff(ys)))])
    t = np.stack([np.gradient(ein), np.gradient(ys)], 1)
    t /= np.linalg.norm(t, axis=1)[:, None]                             # Normale im Schnitt: (nach außen, nach oben) = (dy, dein)
    m = 1 if lmlib.GROB else 6
    ku = []
    for q, (sx, sz) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        H, T = (XX, ZZ) if sx == 0 else (ZZ, XX)
        U = np.outer(np.linspace(-1, 1, m + 1), H - (ec if sx == 0 else ec * .55))      # die Bänder liegen flacher zur Stirnseite
        D = np.repeat(T[None], m + 1, 0)
        Y = np.repeat(ys[None], m + 1, 0)
        rx, rz = sz, -sx                                               # nach rechts, von außen gesehen
        V = np.stack([U * rx + D * sx, Y, zm + U * rz + D * sz], -1)
        N = np.stack([np.repeat((t[:, 1] * sx)[None], m + 1, 0), np.repeat(t[:, 0][None], m + 1, 0), np.repeat((t[:, 1] * sz)[None], m + 1, 0)], -1)
        g.grid(mat, V, N, np.stack([U + 30 * q, np.repeat(L[None], m + 1, 0)], -1), age=alt, ash=0)
        ku.append((V[0], V[-1]))
    for q in range(4):
        A, B = ku[q][1], ku[(q + 1) % 4][0]                            # rechte Kante des Feldes bis linke Kante des nächsten
        n = np.cross(np.gradient(A, axis=0), B - A + 1e-6)
        aus = np.stack([A[:, 0] + B[:, 0], np.full(len(A), 1.0), A[:, 2] + B[:, 2] - 2 * zm], 1)
        n = n / np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]
        n[(n * aus).sum(1) < 0] *= -1
        n[-1] = n[-2]
        br = np.linalg.norm(B - A, axis=1)
        g.grid(mat, np.stack([A, B], 1), np.stack([n, n], 1), np.stack([np.stack([L + 200, -br / 2], 1), np.stack([L + 200, br / 2], 1)], 1), age=alt - .1, ash=0)
        if not lmlib.FLACH:
            for P in (A, B):
                g.tube(KU, P + n * .02, .055, 5, age=.82, ash=0)
    # Scheitel unter dem Aufsatz schließen
    g.poly(mat, [tuple(k[i][-1]) for k in ku for i in (0, 1)], n=(0, 1, 0), age=alt, ash=0)


def kuppelaufsatz(g, X, zm, Z, y0, alt=.55, mat=KU):
    """flacher Aufsatz auf dem Kuppelscheitel: Hohlkehle, Wulst und Platte, Fahnenstange"""
    R = rechteck(-X, zm - Z, X, zm + Z)
    g.sweep(mat, R, [(.15, y0 - .18), (.12, y0), (.02, y0 + .12), (.02, y0 + .24), (.12, y0 + .34), (.22, y0 + .46), (.24, y0 + .58), (.18, y0 + .70), (.04, y0 + .76), (0, y0 + .80), (.02, y0 + 1.08), (.07, y0 + 1.14), (.07, y0 + 1.20), (-.10, y0 + 1.22)],
            closed=True, age=alt, ash=0)
    g.poly(mat, [(x, y0 + 1.22, z) for x, z in rechteck(-X + .10, zm - Z + .10, X - .10, zm + Z - .10)], n=(0, 1, 0), age=alt, ash=0)
    g.tube('Eisen', [(0, y0 + 1.2, zm), (0, y0 + 2.3, zm), (0, y0 + 3.3, zm)], [.035, .025, .012], 5, **N0)


# ---------------------------------------------------------------- Balustraden
def ovalbalustrade(g, w, s0, s1, y0, h=.92, d=0.0, dep=.20, alt=.6, step=.36):
    """durchbrochene Brüstung aus stehenden Ovalen zwischen Sockel und Handlauf"""
    L = s1 - s0
    if L < .2:
        return
    if lmlib.FLACH:
        g.box(w, s0, s1, y0 - .05, y0 + h, d - .14, d + .14, faces='fbt', age=alt, ash=0)
        return
    a, b = d - dep / 2, d + dep / 2
    u, o = y0 + .13, y0 + h - .15
    for v, r in ((b, 1), (a, -1)):
        P = [(s0, v), (s1, v)] if r > 0 else [(s1, v), (s0, v)]
        g.sweep('Stone', P, [(.05, y0 - .05), (.05, u - .03), (0, u)], w=w, age=alt, ash=0)
        g.sweep('Stone', P, [(0, o), (.03, o + .02), (.07, o + .06), (.07, y0 + h - .02), (.05, y0 + h)], w=w, age=alt + .1, ash=0)
    g.box(w, s0, s1, o, y0 + h, a - .05, b + .05, faces='t', age=alt + .12, ash=0)
    n = max(1, int(round(L / step)))
    p = L / n
    ops = [Op(s0 + p * (i + .5), p * .60, u + .04, o - .04, 'oval', n=10) for i in range(n)]
    g.panel(w, s0, s1, u, o, ops, d=b, age=alt, ash=0)
    w2 = Wand([w.xz(s1, a), w.xz(s0, a)])                              # Rückseite blickt zum Haus
    g.panel(w2, 0, L, u, o, [Op(L - (q.c - s0), q.w, q.y0, q.y1, 'oval', n=10) for q in ops], d=0, age=alt, ash=0)
    for q in ops:
        g.sweep('Stone', q.contour(), [(0, 0), (0, -dep)], w=w, plane='v', closed=True, base=b, age=alt, ash=0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    for i in range(n + 1):                                             # Knoten des Bandes zwischen den Ovalen
        s = s0 + p * i
        if s0 + .08 < s < s1 - .08:
            for y in (u + (o - u) * .22, u + (o - u) * .78):
                g.scheibe(w, s, y, [(p * .15, b), (p * .13, b + .03), (0, b + .035)], 7, age=alt, ash=0)
            g.box(w, s - .022, s + .022, u + .10, o - .10, b, b + .02, faces='flr', age=alt, ash=0)
    g.grp = vor


def postament(g, w, s, br, y0, h=.98, d=0.0, dep=.34, alt=.6, zier=False):
    """Pfosten der Brüstung mit Abdeckplatte"""
    g.pfosten(w, s, br, y0, h, dep, d, age=alt)
    if zier and not lmlib.GROB:
        g.scheibe(w, s, y0 + h * .50, [(.12, d + dep / 2), (.10, d + dep / 2 + .03), (.05, d + dep / 2 + .02), (0, d + dep / 2 + .05)], 8, age=alt, ash=0)


# ---------------------------------------------------------------- Hof: Hermenpfeiler und umlaufender Balkon
HB = (6.28, 6.60, 7.50)                                     # Unterkante und Oberkante der Balkonplatte, Oberkante der Brüstung
HERMEN = ('jp_h1', 'jp_h2', 'jp_h3', 'jp_h4', 'jp_h5', 'jp_h6')


def prisma(g, w, s, y0, h0, d0, y1, h1, d1, d=0.0, **k):
    """nach unten verjüngter Pfeilerschaft: halbe Breite und Vorsprung unten und oben"""
    Q = [((-h0, d), (-h1, d)), ((-h0, d0), (-h1, d1)), ((h0, d0), (h1, d1)), ((h0, d), (h1, d))]
    for a, b in zip(Q[:-1], Q[1:]):
        P = [(s + a[0][0], y0, a[0][1]), (s + b[0][0], y0, b[0][1]), (s + b[1][0], y1, b[1][1]), (s + a[1][0], y1, a[1][1])]
        V = np.array([w.map(np.array(p[0]), np.array(p[1]), np.array(p[2])) for p in P]).reshape(4, 3)
        n = np.cross(V[1] - V[0], V[3] - V[0])
        n /= np.linalg.norm(n)
        L = np.linalg.norm(V[1] - V[0])
        g.add('Stone', V, np.repeat(n[None], 4, 0), [(0, y0), (L, y0), (L, y1), (0, y1)], [(0, 1, 2), (0, 2, 3)], **k)


def herme(g, w, s, nr, alt):
    """Hermenpfeiler: Sockel, Wandvorlage, verjüngter Schaft mit Chinesenfigur, Kämpferblock unter dem Balkon"""
    g.sweep('Stone', [(s - .50, 0), (s - .50, .62), (s + .50, .62), (s + .50, 0)], [(0, FUSS), (0, .92), (-.04, .96), (-.04, 1.24), (.02, 1.28), (.02, 1.34), (-.12, 1.38)], w=w, age=alt + .22, ash=1)
    g.box(w, s - .52, s + .52, 1.38, HB[0], 0, .12, faces='flr', age=alt, ash=1)
    g.sweep('Stone', [(s - .36, .12), (s - .36, .56), (s + .36, .56), (s + .36, .12)], [(0, 1.36), (0, 1.62), (-.05, 1.68)], w=w, age=alt + .05, ash=0)
    prisma(g, w, s, 1.66, .28, .50, 4.40, .38, .56, .12, age=alt, ash=0)
    g.sweep('Stone', [(s - .33, .10), (s - .33, .50), (s + .33, .50), (s + .33, .10)], [(0, 4.40), (0, 5.62), (.06, 5.68), (.10, 5.78), (.10, 5.84), (.02, 5.88), (.02, HB[0])], w=w, age=alt + .08, ash=0)
    x, z = w.xz(s, .12)
    g.fig(HERMEN[nr % len(HERMEN)], x, 2.62, z, w.yaw(s), 1.0)
    x, z = w.xz(s, .515)
    g.fig('jp_behang', x, 3.50, z, w.yaw(s), 1.0 if nr % 2 else .94)


def hermenwand(g, w, s0, s1, achsen, breiten, hermen, alt, tief=.80, tueren=(), felder=(), von=None, bis=None, start=0):
    """Erdgeschoss im Hof: Rundbogenfenster zwischen Hermenpfeilern, darüber Balkonplatte mit Ovalbrüstung.
    von, bis: Ausdehnung des Balkons; felder: Trophäenfelder zwischen gekuppelten Hermen"""
    ops = []
    for s, br in zip(achsen, breiten):
        t = s in tueren
        ops.append(bogenfenster(g, w, s, br, .84 if t else 1.90, (5.30 if t and br > 2.1 else 4.95) - br / 2, frame=FAE, alt=alt, tuer=t))
        if not t:
            o = Op(s, 1.55, .0, .62)
            r0, g.raum = g.raum, KELLER
            g.fenster(w, o, .30, d=.10, cols=2, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz='Eisen', age=alt + .3, ash=0)
            g.raum = r0
            ops.append(o)
    unten = [o for o in ops if o.y1 < 1]
    oben = [o for o in ops if o.y1 > 1]
    hoch = [o for o in oben if o.y0 < 1]
    P = [(s0, 0), (s1, 0)]
    x = s0
    for o in sorted(hoch, key=lambda o: o.a) + [None]:             # Türen schneiden den Sockel auf
        e = o.a - .25 if o else s1
        if e - x > .05:
            g.panel(w, x, e, FUSS, 1.24, [q for q in unten if x < q.c < e], d=.10, age=alt + .24, ash=1)
            g.sweep('Stone', [(x, 0), (e, 0)], [(.10, 1.24), (.12, 1.28), (.12, 1.34), (0, 1.40)], w=w, age=alt + .18, ash=0)
        if o:
            x = o.b + .25
    g.panel(w, s0, s1, 1.36, HB[0], [o for o in oben if o not in hoch] + [Op(o.c, o.w, 1.36, o.y1, 'arch') for o in hoch], age=alt, ash=1)
    for o in hoch:
        for q in (-1, 1):
            c = o.c + q * (o.w / 2 + .125)
            g.rect(w, c - .125, c + .125, .80, 1.40, 0, age=alt + .1, ash=0)
        g.rect(w, o.a - .25, o.b + .25, FUSS, .86, 0, age=alt + .2, ash=0)
    # Gesims unter der Platte, zwischen den Hermen
    g.sweep('Stone', P, [(0, 5.42), (.05, 5.44), (.05, 5.60), (.10, 5.66), (.14, 5.74), (.02, 5.78)], w=w, age=alt + .12, ash=0)
    for i, s in enumerate(hermen):
        herme(g, w, s, start + i * 5 % 6 + (i // 6), alt)
    for s in felder:
        q = [(s - .48, 1.75), (s - .48, 5.25), (s + .48, 5.25), (s + .48, 1.75)]
        g.sweep('Stone', q, [(0, 0), (0, .03), (-.04, .03), (-.06, .0)], w=w, plane='v', closed=True, age=alt + .1, ash=0)
        x_, z_ = w.xz(s, .0)
        g.fig('jp_hoftrophaee', x_, 1.95, z_, w.yaw(s), 1.0)
    a, b = s0 if von is None else von, s1 if bis is None else bis
    vor = [(s, 1.02, .16) for s in hermen]
    pf = [(s, 1.02, .16) for s in hermen if a < s < b]
    K = []
    x = a
    for s, br, v in sorted(pf):
        K += [(x, tief)] if not K else []
        K += [(s - br / 2, tief), (s - br / 2, tief + v), (s + br / 2, tief + v), (s + br / 2, tief)]
    K = ([(a, tief)] if not K else K) + [(b, tief)]
    g.sweep('Stone', K, [(-tief + .02, HB[0]), (-.22, HB[0]), (-.20, HB[0] + .05), (-.06, HB[0] + .09), (-.04, HB[0] + .16), (.0, HB[0] + .20), (.0, HB[0] + .28), (-.03, HB[1])], w=w, smooth=False, age=alt + .22, ash=0)
    g.sweep(KU, K, [(-.03, HB[1]), (.02, HB[1] - .03), (.02, HB[1] + .01), (-.25, HB[1] + .03)], w=w, smooth=False, age=.7, ash=0)
    g.box(w, a, b, HB[1] - .01, HB[1] + .01, 0, tief, faces='t', age=alt + .2, ash=0)
    # Brüstung zwischen den Pfosten
    kante = [a] + [q for s in sorted(p[0] for p in pf) for q in (s - .42, s + .42)] + [b]
    for u, v in zip(kante[::2], kante[1::2]):
        ovalbalustrade(g, w, u, v, HB[1] + .02, HB[2] - HB[1] - .02, d=tief - .20, alt=alt + .10)
    for s, _, _ in pf:
        postament(g, w, s, .80, HB[1] + .02, HB[2] - HB[1] + .05, d=tief - .12, dep=.40, alt=alt + .14, zier=True)


def treppe(g, w, s, br, n, y0, y1, d0, lauf=.34, wangen_=True, alt=.6):
    """gerade Freitreppe vor einer Wand: n Stufen von y1 hinab auf y0, Podest bis d0, seitlich geneigte Wangen"""
    h = (y1 - y0) / n
    P = [(s - br / 2, 0), (s - br / 2, d0), (s + br / 2, d0), (s + br / 2, 0)]
    g.box(w, s - br / 2, s + br / 2, y1 - .02, y1, 0, d0, faces='t', age=alt, ash=0)
    for i in range(n):
        o, d = y1 - h * i, d0 + lauf * i
        g.sweep('Stone', [(s - br / 2, d), (s + br / 2, d)], [(-.03, o - h - (.6 if i == n - 1 else .05)), (-.03, o - .06), (.02, o - .05), (.02, o - .01), (.0, o), (-lauf - .02, o)], w=w, age=alt, ash=0)
    if not wangen_:                                                # Treppenstirn seitlich schließen
        t, nn = w.at(np.array(.1))
        for q in (-1, 1):
            p = [(y0 - .6, 0), (y1, 0), (y1, d0)] + [c for i in range(1, n) for c in ((y1 - h * i, d0 + lauf * (i - 1)), (y1 - h * i, d0 + lauf * i))] + [(y0 - .6, d0 + lauf * (n - 1))]
            V = [w.map(np.array(s + q * br / 2), np.array(y), np.array(d)) for y, d in p]
            g.poly('Stone', V, n=(q * float(nn[1]), 0, -q * float(nn[0])), age=alt, ash=0)
    if wangen_:
        e = d0 + lauf * (n - 1) + .25
        for q in (-1, 1):
            a = s + q * (br / 2 + .20)
            for x, m in ((a - .20, -1), (a + .20, 1)):
                p = [(x, y0 - .6, 0), (x, y0 - .6, e), (x, y0 + .16, e), (x, y1 + .10, d0 - .15), (x, y1 + .10, 0)]
                V = [w.map(np.array(c[0]), np.array(c[1]), np.array(c[2])) for c in p]
                t, nn = w.at(np.array(.1))
                g.poly('Stone', V, n=(m * float(nn[1]), 0, -m * float(nn[0])), age=alt + .1, ash=0)
            for (u, yu), (v, yv) in (((0, y1 + .10), (d0 - .15, y1 + .10)), ((d0 - .15, y1 + .10), (e, y0 + .16)), ((e, y0 + .16), (e, y0 - .6))):
                V = [w.map(np.array(c[0]), np.array(c[1]), np.array(c[2])) for c in ((a - .20, yu, u), (a + .20, yu, u), (a + .20, yv, v), (a - .20, yv, v))]
                nv = np.cross(np.array(V[1]) - np.array(V[0]), np.array(V[2]) - np.array(V[1]))
                g.poly('Stone', V, n=(float(nn[0]), 0, float(nn[1])) if u == v else nv / np.linalg.norm(nv) * (1 if nv[1] >= 0 else -1), age=alt + .15, ash=0)
