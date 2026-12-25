"""Friedensbrunnen (Türkenbrunnen) auf dem Jüdenhof vor dem Johanneum: achteckiges Becken von 1616, Siegesgöttin von 1683.

Standort und Maße aus zwei Fotos trianguliert (Strahlenabstand unter 10 cm), er steht auf der Mittelachse des Johanneums, 25 m davor.
Örtliches Kreuz: -z = Blickrichtung der Göttin (vom Johanneum weg), +x = ihre rechte Hand.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from akademielib import schrift

OX, OZ = 663.8, -120.5
BODEN = .50
INFO = {"file": "friedensbrunnen.glb", "x": OX, "z": OZ, "yaw": 197.0, "y": BODEN, "teilhoehe": 2.0, "zelle": 12.0, "boden": 0.0,
        "notes": "Friedensbrunnen: Standort und Maße aus Fotos trianguliert."}
OY = BODEN
ANSICHTEN = {
    'vorn': ((OX - 4.5, 1.6 + OY, OZ - 9.0), (OX, 2.2 + OY, OZ), 42, (225, 42)), 'nah': ((OX - 2.6, 1.7 + OY, OZ - 4.6), (OX, 2.4 + OY, OZ), 48, (225, 42)),
    'figur': ((OX - 1.6, 2.2 + OY, OZ - 3.6), (OX, 3.5 + OY, OZ), 36, (225, 42)), 'hinten': ((OX + 3.5, 1.6 + OY, OZ + 5.5), (OX, 2.4 + OY, OZ), 48, (60, 42)),
    'becken': ((OX - 3.0, 1.55 + OY, OZ - 3.6), (OX - .6, .7 + OY, OZ - 2.2), 52, (225, 42)),
}
RI = 2.38                                               # halber Abstand gegenüberliegender Beckenwände (außen)
H1, H2, RAND = .13, .27, 1.19                            # Stufen und Beckenrand über dem Pflaster
k = lambda a, f=0: dict(age=a, ash=f)


def acht(r):
    """Achteck mit Stirnseite zur Blickrichtung, r = halber Abstand der Seiten"""
    R = r / math.cos(math.pi / 8)
    P = [(R * math.cos(a), R * math.sin(a)) for a in np.radians(np.arange(8) * 45 + 22.5)]
    return P if flaeche2(P) < 0 else P[::-1]


def stern(r, br, tief):
    """Quadrat mit abgeschrägten, eingezogenen Ecken (Deckplatte des Pokals)"""
    P = [(-br, -r), (br, -r), (br + tief, -r + tief), (r - tief, -br - tief), (r, -br), (r, br), (r - tief, br + tief), (br + tief, r - tief), (br, r), (-br, r), (-br - tief, r - tief), (-r + tief, br + tief), (-r, br), (-r, -br), (-r + tief, -br - tief), (-br - tief, -r + tief)]
    return P if flaeche2(P) < 0 else P[::-1]


def becken(g):
    for r, u, o in ((RI + 1.10, -.5, H1), (RI + .62, H1 - .02, H2)):
        g.sweep('Granit', acht(r), [(0, u), (0, o - .015), (-.015, o), (-.55, o)], closed=True, **k(0))
    A = acht(RI)
    # Wand: Fuß, Kehle, Fläche mit Kassetten, Gesims, runder Rand, Innenseite bis zum Wasser
    g.sweep('Stone', A, [(.07, H2 - .02), (.07, H2 + .10), (.05, H2 + .13), (.01, H2 + .17), (0, H2 + .18)], closed=True, **k(.72, 1))
    g.sweep('Stone', A, [(0, RAND - .24), (.02, RAND - .22), (.02, RAND - .19), (.05, RAND - .17), (.05, RAND - .14), (.03, RAND - .12), (.08, RAND - .09), (.10, RAND - .05), (.08, RAND - .01), (.03, RAND + .005), (-.22, RAND + .005), (-.27, RAND - .03), (-.28, RAND - .10), (-.28, .35)], closed=True, **k(.80))
    for i in range(8):
        w = Wand([A[i], A[(i + 1) % 8]])
        y0, y1 = H2 + .18, RAND - .24
        # drei Kassetten je Seite
        b, c = .44, .56
        O = [Op(w.L / 2 + q * c, b, y0 + .06, y1 - .05) for q in (-1, 0, 1)]
        g.panel(w, 0, w.L, y0, y1, O, 0, 'Stone', **k(.55))
        for o in O:
            g.sweep('Stone', [(o.a, o.y0), (o.a, o.y1), (o.b, o.y1), (o.b, o.y0)], [(.0, 0), (-.008, -.015), (-.03, -.05), (-.03, -.055)], w=w, plane='v', closed=True, **k(.62))
            g.rect(w, o.a, o.b, o.y0, o.y1, -.055, 'Stone', **k(.68))
            x, z = w.xz(o.c, -.055)
            g.fig('fb_rosette', x, (o.y0 + o.y1) / 2 - .18, z, w.yaw(o.c), .36)
        # Rundpfeiler auf den Ecken
        x, z = A[i]
        n = math.hypot(x, z)
        c = (x * (1 - .03 / n), z * (1 - .03 / n))
        g.lathe('Stone', c, [(.175, H2 - .02), (.175, H2 + .09), (.155, H2 + .14), (.165, H2 + .17), (.15, H2 + .20), (.125, H2 + .23), (.120, RAND - .24), (.145, RAND - .21), (.145, RAND - .18), (.135, RAND - .15), (.175, RAND - .11), (.19, RAND - .05), (.17, RAND + .0), (.08, RAND + .012), (0, RAND + .013)], 14, **k(.66))
    W = acht(RI - .27)
    g.poly('Wasser', [(x, RAND - .27, z) for x, z in W], n=(0, 1, 0), **N0)


def viereck(h):
    P = [(-h, -h), (h, -h), (h, h), (-h, h)]
    return P if flaeche2(P) < 0 else P[::-1]


def pokal(g):
    y0 = RAND + .16                                      # Oberkante des Brunnenstocks
    g.sweep('Stone', viereck(.255), [(0, .3), (0, y0 - .03), (-.02, y0), (-.25, y0)], closed=True, **k(.35, 1))
    # bauchiger Pokal auf geschweiftem Quadrat
    prof = [(.285, y0), (.30, y0 + .03), (.285, y0 + .06), (.25, y0 + .08), (.235, y0 + .13), (.27, y0 + .24), (.335, y0 + .42), (.385, y0 + .60), (.40, y0 + .76), (.36, y0 + .90), (.33, y0 + .95), (.40, y0 + 1.0)]
    n = 40
    th = np.linspace(0, 2 * math.pi, n + 1)
    form = 1 / (np.abs(np.cos(th)) ** 5 + np.abs(np.sin(th)) ** 5) ** .2                     # Quadrat mit weichen Ecken
    pr = np.array(prof)
    V = np.stack([np.outer(np.cos(th) * form, pr[:, 0]), np.repeat(pr[None, :, 1], n + 1, 0), np.outer(np.sin(th) * form, pr[:, 0])], -1)
    dt, dp = np.gradient(V, axis=0), np.gradient(V, axis=1)
    dt[0] = dt[-1] = (V[1] - V[-2]) / 2
    N = np.cross(dp, dt)
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    if (N[5, 8] @ np.array([V[5, 8, 0], 0, V[5, 8, 2]])) < 0:
        N = -N
    g.grid('Stone', V, N, np.stack([np.repeat(th[:, None] * .4, len(pr), 1), np.repeat(pr[None, :, 1], n + 1, 0)], -1), **k(.90))
    for i in range(4):
        w = Wand([viereck(.40)[i], viereck(.40)[(i + 1) % 4]])
        x, z = w.xz(w.L / 2, -.045)
        g.fig('fb_schild', x, y0 + .08, z, w.yaw(.4), .78)
        a = w.yaw(.4) + math.pi / 4
        e = (-math.sin(a) * .47, -math.cos(a) * .47)
        g.fig('fb_gehaenge', e[0], y0 + .20, e[1], a, .80)
        # Festons vom Eckbund zum Schild
        for q in (-1, 1):
            P = [(w.L / 2 + q * s, y0 + y) for s, y in ((.38, .80), (.30, .75), (.20, .80), (.10, .90))]
            g.tube('Stone', [(*(lambda c: (c[0], y, c[1]))(w.xz(s, .035)),) for s, y in P], [.065, .085, .075, .045], 6, **k(.92))
    v = Wand([viereck(.40)[j] for j in (0, 1)])
    vorn = next(Wand([viereck(.40)[i], viereck(.40)[(i + 1) % 4]]) for i in range(4) if abs(Wand([viereck(.40)[i], viereck(.40)[(i + 1) % 4]]).yaw(.4)) < .1)
    for i, (t, h) in enumerate((('PRO', .036), ('FELICITATE', .030), ('AN GEORG III', .030), ('ELECT SAX', .030), ('RESTAVR', .028))):
        schrift(g, vorn, .40, y0 + .60 - .058 * i, h, t, .045, 'Stone', alt=.35, dick=.16)
    # Deckplatte mit eingezogenen Ecken, darauf der Inschriftblock
    y = y0 + .98
    S = stern(.52, .30, .06)
    g.sweep('Stone', S, [(-.16, y), (-.02, y + .02), (.03, y + .05), (.05, y + .09), (.03, y + .12), (-.05, y + .15), (-.18, y + .19), (-.20, y + .20)], closed=True, **k(.95))
    g.poly('Stone', [(x * .98, y + .005, z * .98) for x, z in stern(.38, .22, .05)], n=(0, -1, 0), **k(.9))
    B = viereck(.325)
    yo = y + .335
    g.sweep('Stone', B, [(.02, y + .18), (0, y + .20), (0, yo - .02), (-.02, yo), (-.32, yo)], closed=True, **k(.80))
    f = next(Wand([B[i], B[(i + 1) % 4]]) for i in range(4) if abs(Wand([B[i], B[(i + 1) % 4]]).yaw(.3)) < .1)
    schrift(g, f, .325, y + .235, .055, 'VICTORIA', .004, 'Stone', alt=.35, dick=.16)
    g.fig('fb_friede', 0, yo - .005, 0, -.12, 1.80)
    return yo


def bau():
    g = Geo()
    becken(g)
    yo = pokal(g)
    g.kol(acht(RI + 1.1), -.5, H1)
    g.kol(acht(RI + .62), -.5, H2)
    g.kol(acht(RI + .08), -.5, RAND)
    g.kol(viereck(.42), .3, yo + 1.7)
    return g
