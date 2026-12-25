"""Sächsischer Landtag: Lage, Maße und gemeinsame Bauglieder für Altbau, Elbflügel und Plenarsaal.

Alle drei Teile rechnen in denselben Achsen: Ursprung an der Südecke des Turms, x zur Elbe, z zum Bernhard-von-Lindenau-Platz,
y = Höhe über der Terrasse des Neubaus (Spielhöhe 0,14), der Platz liegt bei rund -1,9. Grundrisse aus dem Stadtmodell und dem amtlichen
Luftbild, Dach- und Bodenhöhen aus dem amtlichen Oberflächenmodell. Das Fassadenraster stammt aus Fotos, deren Kameras gemeinsam an
Grundriss und Höhen angepasst sind. Ein erster Ausgleich ohne Höhenmodell lag 4 bis 7 % zu niedrig, die Fassaden des Altbaus sind noch
in diesen Fotomaßen beschrieben und werden mit strecken() auf die amtlichen Höhen gebracht. an_ort() schiebt ein fertiges Teil in seine eigene Mitte, weil Sichtweiten je Modell gelten.
"""
import math
import random
import numpy as np
import lmlib
import modlib
from modlib import *
from stadtlib import lochwand
from synlib import Lage, leibung
from vwlib import an_ort, lampen_ort, himmel, rasten, balken, stuetze, stange, stabgelaender
import akademielib
from akademielib import schrift

ECKE, GRAD = (209.12, -630.23), -33.3617
LAGE = Lage(*ECKE, GRAD)
SPIEL = .14                        # Spielhöhe der Terrasse
PLATZ = -1.5                       # Platz in den Fotomaßen des Altbaus
TIEF = -3.4                        # so weit reichen Wände in den Boden

if 'ä' not in akademielib.ABC:
    _b, _z = akademielib.ABC['a']
    akademielib.ABC['ä'] = (_b, _z + [[(.10, .86), (.16, .86)], [(.29, .86), (.35, .86)]])
NAME = 'Sächsischer Landtag'


def info(datei, mitte, **k):
    x, z = LAGE.welt(*mitte)
    return dict(file=datei, x=round(x, 3), y=SPIEL, z=round(z, 3), yaw=-GRAD, mitte=mitte, **k)


def waende_um(x0, x1, z0, z1):
    """vier Außenwände eines Rechtecks: Süd, West, Nord, Ost, jeweils von außen gesehen von links nach rechts"""
    return (Wand([(x0, z1), (x1, z1)]), Wand([(x0, z0), (x0, z1)]), Wand([(x1, z0), (x0, z0)]), Wand([(x1, z1), (x1, z0)]))


def zug(g, mat, punkte, prof, base=0.0, **k):
    """umlaufendes Profil; Umriss in beliebiger Laufrichtung, die Ausladung zeigt immer nach außen"""
    P = list(punkte)
    if flaeche2(P) > 0:                              # Normale (-tz, tx) zeigt nur bei dieser Laufrichtung nach außen
        P = P[::-1]
    g.sweep(mat, P, prof, closed=True, base=base, smooth=False, **{**N0, **k})


def deckel(g, mat, P, y, oben=True, **k):
    g.poly(mat, [(x, y, z) for x, z in P], uv=[[x, z] for x, z in P], n=(0, 1.0 if oben else -1.0, 0), **{**N0, **k})


def eck(x0, x1, z0, z1):
    return [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]


def rohr_(g, mat, pts, r, segs=6):
    if lmlib.GROB and r < lmlib.GROB * .5:
        return
    g.tube(mat, pts, r, segs, **N0)


# ---------------------------------------------------------------- Neubau: gemeinsame Glieder
# Feldbreite der Fernstufen je Fassadenart, gleich den Werten in godot/scripts/moderne_landtag.gd (FERN)
FERNRASTER = {'LGlasF': 2.45, 'LGlasE': 2.50, 'LGlasH': 2.50, 'LGlasV': 3.68}


def front(g, w, s0, s1, reihen, n, mat='LGlas', fern='LGlasF', d=0.0, rahmen='LStahl', offen=(), lb=.05, qb=.055, lt=.07, vor=.025, raum=None, uv0=0.0):
    """Scheibenfront: schmale Stahlpfosten und Querriegel. raum: statt durchsichtiger Scheiben rechnet der Glasshader Zimmer dahinter.
    offen: (Feld, Reihe) mit weiß gerahmtem Lüftungsflügel"""
    if lmlib.GROB and raum is None:
        g.rect(w, s0, s1, reihen[0], reihen[-1], d, fern, uvo=(-s0 + uv0, -reihen[0]), age=0, ash=himmel(w, (s0 + s1) / 2) / 4 + .05)
        if fern in FERNRASTER:                             # das Fassadenraster des Shaders auf die gebauten Felder strecken
            c = g.ch[(g.grp, fern)][-1]
            c[2][..., 0] *= FERNRASTER[fern] * n / (s1 - s0)
        for i, j in offen if not lmlib.FLACH else ():
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            for q in ((a, b, reihen[j], reihen[j] + .09), (a, b, reihen[j + 1] - .09, reihen[j + 1]), (a, a + .09, reihen[j], reihen[j + 1]), (b - .09, b, reihen[j], reihen[j + 1])):
                g.rect(w, *q, d + .02, 'LAlu', **N0)
        return
    ri = himmel(w, (s0 + s1) / 2)
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    if lmlib.GROB:
        g.rect(w, s0, s1, reihen[0], reihen[-1], d, rahmen, **N0)
        k = 1 if not lmlib.FLACH else 2
        for a, b in zip(S[:-1:k], S[k::k]):
            for u, v in zip(reihen[:-1], reihen[1:]):
                g.scheibe_raum(w, a + .05, b - .05, u + .05, v - .05, d + .02, raum)
        return
    for j, (u, v) in enumerate(zip(reihen[:-1], reihen[1:])):
        for i in range(n):
            q = (w, S[i] + lb * .3, S[i + 1] - lb * .3, u + qb * .3, v - qb * .3)
            if raum is None:
                g.scheibe_klar(*q, d, ri, mat)
            else:
                g.scheibe_raum(*q, d, raum)
    for s in S:
        g.box(w, max(s0, s - lb / 2), min(s1, s + lb / 2), reihen[0], reihen[-1], d - lt, d + vor, rahmen, faces='flr', **N0)
    for y in reihen:
        g.box(w, s0, s1, max(reihen[0], y - qb / 2), min(reihen[-1], y + qb / 2), d - lt, d + vor + .008, rahmen, faces='ftb', **N0)
    for i, j in offen:
        fluegelrahmen(g, w, S[i] + lb / 2 + .03, S[i + 1] - lb / 2 - .03, reihen[j] + qb / 2 + .02, reihen[j + 1] - qb / 2 - .02, d + vor)


def fluegelrahmen(g, w, a, b, u, v, d, br=.085, mat='LAlu'):
    """hell gerahmter Lüftungsflügel oder Türflügel vor der Front"""
    if lmlib.GROB:
        return
    g.sweep(mat, [(a, u), (a, v), (b, v), (b, u)], [(0, d - .03), (0, d + .035), (-br, d + .035), (-br, d - .03)], w=w, plane='v', closed=True, smooth=False, **N0)


def glastuer(g, w, a, b, y0, y1, d, fl=2, mat='LAlu'):
    """Tür aus hell gerahmten Glasflügeln mit Stangengriffen; das Glas gehört zur Front dahinter"""
    if lmlib.GROB:
        if not lmlib.FLACH:
            for q in ((a, a + .12, y0, y1), (b - .12, b, y0, y1), (a, b, y1 - .12, y1), ((a + b) / 2 - .08, (a + b) / 2 + .08, y0, y1)):
                g.rect(w, *q, d + .03, mat, **N0)
        return
    c = (b - a) / fl
    for i in range(fl):
        p, q = a + c * i + .008, a + c * (i + 1) - .008
        fluegelrahmen(g, w, p, q, y0 + .01, y1, d + .035, .10, mat)
        s = q - .20 if i % 2 == 0 else p + .20
        x, z = w.xz(s, d + .13)
        g.tube('LEdelstahl', [(x, y0 + .75, z), (x, y0 + 1.45, z)], .014, 6, **N0)
        for y in (y0 + .80, y0 + 1.40):
            o = w.xz(s, d + .05)
            g.tube('LEdelstahl', [(o[0], y, o[1]), (x, y, z)], .009, 4, **N0)


def reling(g, pts, y=0.0, hoehen=None, h=1.02):
    """Edelstahlgeländer über einen Streckenzug, Füllung aus waagerechten Stäben"""
    if lmlib.GROB:                                          # von weitem bleibt nur der Handlauf
        if not lmlib.FLACH:
            q = hoehen or (lambda px, pz: y)
            for a, b in zip(pts[:-1], pts[1:]):
                g.tube('LEdelstahl', [(a[0], q(*a) + h, a[1]), (b[0], q(*b) + h, b[1])], .035, 3, **N0)
        return
    for a, b in zip(pts[:-1], pts[1:]):
        w = Wand([a, b])
        f = None if hoehen is None else (lambda s, w=w: hoehen(*w.xz(s)))
        stabgelaender(g, w, 0, w.L, y, 0, h, 6, 1.55, 'LEdelstahl', hoehen=f)


def traeger(g, a, b, h, br=.18, mat='LStahl', st=.02, fl=.03):
    """Doppel-T-Träger zwischen zwei Punkten auf der Oberkante"""
    if lmlib.GROB:
        balken(g, a, b, br, h, mat)
        return
    a, b = np.array(a, float), np.array(b, float)
    u = np.array([0, 1.0, 0])
    balken(g, a, b, br, fl, mat, True, True)
    balken(g, a - u * (h - fl), b - u * (h - fl), br, fl, mat, True, True)
    balken(g, a - u * fl, b - u * fl, st, h - 2 * fl, mat, False, False)


def scheren(g, vorher, mitte, richtung, je_meter, y0=0.0):
    """alles seit 'vorher' Gebaute mit der Höhe seitlich verschieben: schräg stehende Glaswände"""
    for k, L in g.ch.items():
        for i in range(vorher.get(k, 0), len(L)):
            V, N, U, C, F = L[i]
            V = V.copy()
            t = (V[:, 1] - y0) * je_meter
            V[:, 0] += t * richtung[0]
            V[:, 2] += t * richtung[1]
            L[i] = (V, N, U, C, F)


def gitterwand(g, w, s0, s1, y0, y1, d=0.0, **k):
    """Sockelwand der Terrasse: Beton hinter Stahlgittermatten, oben eine Betonkante"""
    g.rect(w, s0, s1, y0, y1 - .14, d, 'LGitter', **N0)
    g.box(w, s0, s1, y1 - .14, y1, d - .4, d + .05, 'LBeton', faces='flrtb', age=.4, ash=0)


def strecken(g, regel):
    """alles bisher Gebaute samt Kollision in der Höhe abbilden; regel(x, z, y) -> neue y, als Felder"""
    for L in g.ch.values():
        for i, (V, N, Uv, C, F) in enumerate(L):
            V = V.copy()
            V[:, 1] = regel(V[:, 0], V[:, 2], V[:, 1])
            L[i] = (V, N, Uv, C, F)
    if g.col:
        P = np.array(g.col, float)
        P[:, 1] = regel(P[:, 0], P[:, 2], P[:, 1])
        g.col[:] = [tuple(p) for p in P]
