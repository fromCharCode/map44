"""Bergpalais, die beiden Eckpavillons: zum Park orange mit roten Feldern zwischen den Geschossen und Tür in der Mittelachse, zum
Lustgarten wie am Wasserpalais mit Galerie. Zwei Kaminköpfe statt drei"""
from pillib import *
import wp_pavillons as W

INFO = info('bp_pavillons.glb', 'Eckpavillons des Bergpalais', flut=.4, **BERG)


def parkseite(g, ost):
    w = Wand([(XZ, ZV), (XP, ZV)])
    F = W.F
    ops = []
    for i, s in enumerate(W.AX):
        ops.append(fenster(g, w, s, 1.10, 9.42, 10.78, fasche=F, rows=2))
        if i == 2:
            ops.append(fenster(g, w, s, 1.38, PO + .05, 6.98, fasche=F, laden='zu', aussen='PiTuer', rows=4, bank=False))
        else:
            ops.append(fenster(g, w, s, 1.18, 4.70, 6.92, fasche=F, laden='zu', aussen='PiTuer', rows=3))
        feld(g, w, s - .62, s + .62, 7.38, 8.92, 'PiRotFeld', 'PiRotFeld')
    lochwand(g, w, 0, w.L, 2.6, 11.2, ops, mat='PiOrangeHell', age=.3, ash=0)
    g.sweep('PiStein', [(XZ, ZV), (XP, ZV), (XP, ZV - .4)], [(.06, PO - .1), (.06, PO + .26), (.02, PO + .32), (0, PO + .32)], age=.5, ash=0)


def pavillon(ost):
    g = Geo()
    g.raum = MUSEUM
    parkseite(g, ost)
    W.seiten(g, ost)
    W.gartenseite(g, ost, True)
    W.dach(g, ost, (-1, 1))
    g.kol([(XZ, ZV), (XP, ZV), (XP, ZG), (XZ, ZG)], 2.5, 12.4)
    return g


def bau():
    g = Geo()
    dazu(g, pavillon(True))
    spiegeln(g, pavillon(False))
    return kappen(entdoppeln(parkkupfer(g)), 2.5)


def strahler():
    return [((q * x, 4.3, 1.0), 240) for q in (-1, 1) for x in (21, 27)] + [((q * x, 3.6, -19.5), 240) for q in (-1, 1) for x in (21, 27)]
