"""Quartier VII/2 am Jüdenhof: gemeinsame Eckpunkte und kleine Bauteile."""
from vilib import *
from vilib import _r

# Ecken des Quartiers in Weltmetern (LoD2), im Uhrzeigersinn ab der Nordostecke gegen die Laufrichtung der Wände
C, N, NW, W1, W2, S1, S2, E0, B = ((620.3, -131.7), (578.0, -138.0), (577.4, -137.5), (574.4, -119.8), (571.6, -99.0), (605.8, -91.4), (617.3, -90.6), (618.0, -95.7), (619.1, -118.2))
N10 = punkt(C, N, 10.0)                                            # Dinglingerhaus | Neubau Sporergasse
N30 = punkt(C, N, 30.0)                                            # Neubau Sporergasse | Schössergasse 14
E12 = punkt(E0, B, 12.0)                                           # rosa Haus | graues Haus
WG = punkt(W1, W2, 2.51)                                           # Schössergasse 14 | Neubau


def offen(g, w, s, br, y0, y1, d, mat, holz='RahmenGrau', tief=.22, teile=2, brust=1.02):
    """bodentiefes Fenster mit Glasbrüstung und Handlauf"""
    o = Op(s, br, y0, y1)
    g.raum = 3
    g.fenster(w, o, tief, d=d, frame=None, mat=mat, cols=teile, rows=1, bar=.07, rahmen=.07, glas='GlasHaus', holz=holz, sill=False, **KP)
    g.raum = 0
    if brust:
        g.rect(w, o.a + .02, o.b - .02, y0 + .06, y0 + brust, d - .05, 'GlasMatt', **N0)
        g.box(w, o.a, o.b, y0 + brust, y0 + brust + .035, d - .07, d - .03, holz, faces='ftb', **N0)
    g.box(w, o.a - .03, o.b + .03, y0 - .05, y0, d - .04, d + .05, holz, faces='flrtb', **N0)
    return o


def bogenfeld(g, w, s, br, y0, ys, st, d, mat, holz, tuer=False, rb=0.0, tief=.30, ym=None):
    """Bogenöffnung im Erdgeschoss: ys = Kämpfer, st = Stich; Tür mit zwei Flügeln oder Schaufenster mit Brüstung"""
    o = Op(s, br, -.4, ys, 'seg' if st < br * .42 else 'arch', st)
    g.fenster(w, o, tief + .03, d=d, frame=None, mat=mat, glas=None, sill=False, **KP)
    ym = ym or ys - .30
    u = y0 if tuer else y0 + .34
    g.raum = 4
    for q in (-1, 1):
        g.fenster(w, Op(s + q * br / 4, br / 2, u + .02, ym), tief, d=d, frame=None, mat=holz, cols=1, rows=1, bar=.05, rahmen=.075 if tuer else .05, glas='GlasHaus', holz=holz, sill=False, **N0)
    g.fenster(w, Op(s, br, ym + .07, ys, o.kind, o.rise), tief, d=d, frame=None, mat=holz, cols=2, rows=1, bar=.04, rahmen=.055, glas='GlasHaus', holz=holz, sill=False, **N0)
    g.raum = 0
    g.box(w, o.a, o.b, ym - .02, ym + .09, d - tief - .02, d - tief + .08, holz, faces='ftb', **N0)
    g.box(w, o.a, o.b, -.5, u, d - tief - .04, d + (.03 if tuer else -.02), 'SteinHell', faces='ft', **N0)
    if rb:
        S = np.linspace(o.a, o.b, 13)
        g.sweep(mat, [(o.a, -.4)] + [(float(x), float(y)) for x, y in zip(S, o.hi(S))] + [(o.b, -.4)], [(rb, d), (rb, d + .035), (.01, d + .035), (0, d + .01), (0, d - .02)], w=w, plane='v', caps=False, **KG)
    return o


def ganz_umfaerben(g, alt, neu):
    """Werkstoff in Flächen und Figuren tauschen"""
    umfaerben(g, alt, neu)
    for i, m in list(g.figmat.items()):
        if m == alt:
            g.figmat[i] = neu
    return g
