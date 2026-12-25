"""Altmarkt-Galerie, Block B zwischen Webergasse und Zahnsgasse, mit der gedeckten Zahnsgasse. Maße und Quellen in aglib.py.

Die Ostseite am Herbert-Wehner-Platz ist aus einem Foto entzerrt, die Westseite folgt dem Foto aus Richtung Zahnsgasse.
Angenommen: Läden der Westseite, Einrichtung.
"""
from aglib import *

MITTE = (367.0, 168.0)
INFO = info('ag_b.glb', MITTE, ao_weite=3.5, teilhoehe=9.0, notes='Ostseite nach entzerrtem Foto, Höhen nach Laserdaten, Einrichtung angenommen')

ECKEN = [(335.66, 191.84), (398.27, 189.68), (403.28, 146.5), (330.57, 139.11)]
P = versatz(ECKEN, [.9, 0, 0, 0])
C_NORD = [(341.07, 200.25), (382.46, 200.17)]                                        # Nordwand des Flügels von Block C
LAMPEN = []


def bau():
    g = Geo()
    LAMPEN.clear()
    sw, so, no, nw = P
    f = Front(g, so, no)                                                             # Herbert-Wehner-Platz
    L = f.L
    f.streifen(1.0, 4.7, 'l')
    f.streifen(L - 4.65, L - 1.0, 'r')
    f.eingang(6.65, 9.10)
    f.eingang(L - 8.95, L - 6.75)
    for i, (a, b, t, k, w_) in enumerate(((10.45, 16.20, 11.6, 2, 'KAFFEE'), (17.45, 26.10, 18.4, 3, 'BÜCHER'), (27.35, 33.0, 30.2, 2, 'SPRACHEN'))):
        f.laden(a, b, tuer=t, kaesten=k, text=w_, farbe=['GSchriftWeiss', 'GSchriftWeiss', 'GSchriftBlau'][i], saat=40 + i)
    f.loggia(12.25, 31.80, 4)
    f.tafeln(32.8, 38.6, [11.0, 12.3, 13.55, 14.8, 16.1, 17.4], ['', 'OPTIK', 'SPORT', 'MODE', 'SCHUHE', 'BÜCHER'], ['GSchriftWeiss', 'GSchriftWeiss', 'GSchriftOrange', 'GSchriftRot', 'GSchriftWeiss', 'GSchriftWeiss'])
    if not lmlib.GROB:
        strahlerarm(g, f.w, 5.9, 10.6)
        kasten(g, f.w, 4.95, 6.35, 1.95, 2.60, 0, .04, 'GTafel')
    f.fertig()
    LAMPEN.extend(f.lampen)
    f = ordnung(Front(g, nw, sw), 6, text=5, tafel='l')
    f.fertig()
    LAMPEN.extend(f.lampen)
    strassenwand(g, no, nw, text=6, lampen=LAMPEN)
    strassenwand(g, sw, so, text=9, laeden=(2.2, 47.2, 6.6), lampen=LAMPEN)
    wa, wb = Wand([sw, so]), Wand(C_NORD)
    A = [wa.xz(5.2), wa.xz(47.0)]
    B = [wb.xz(.05), wb.xz(41.3)]
    ladenstrasse(g, A, B, 10, (A[0], B[0], 1.37), (B[1], A[1], 1.38), bruecke=(.38, .62), lampen=LAMPEN)
    dachkranz(g, P, (0, 0, -.5, 0))
    kuppel(g, (375.5, 165.5), oben=18.90)
    if not lmlib.GROB:
        for x, z, r, h in ((362, 163, .6, .8), (356, 170, .5, .6), (388, 178, .5, .9)):
            g.lathe('GKappe', (x, z), [(r, GRUEN), (r, GRUEN + h), (0, GRUEN + h + .2)], 16, **N0)
    g.kol([tuple(p) for p in P], -1.0, 20.5)
    for a, b in ((A[0], B[0]), (B[1], A[1])):
        w = Wand([a, b])
        g.kol([w.xz(0, .3), w.xz(w.L, .3), w.xz(w.L, -.3), w.xz(0, -.3)], 0, 19.0)
    g.kol([A[0], A[1], B[1], B[0]], 16.0, 17.4)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
