"""Festspielhaus Hellerau, Gartenseite: Pfeilerhalle mit getäfelten Türen und zwei Fensterreihen, Nordfronten der Seitenflügel."""
from helleraulib import *

INFO = info('hellerau_nord.glb', 'Gartenseite des Festspielhauses Hellerau: nördliche Pfeilerhalle, Giebel, Nordfronten der Seitenflügel')
FUGEN = [(4.7, 8.45, 12.0), (3.0, 6.6, 9.1), (3.1, 8.5, 12.1), (3.6, 7.1, 9.0)]


def boden(g):
    """Hallenboden mit einer Stufe zum Garten; das Gelände steht im Norden fast in dieser Höhe"""
    k = dict(age=.4, ash=1)
    flaeche(g, PLATTE, [(-PX, BO, -PZ - .30), (PX, BO, -PZ - .30), (PX, BO, -KZ + .05), (-PX, BO, -KZ + .05)], 2.5, **k)
    g.sweep(PLATTE, [(PX, -PZ), (PX, -PZ - .30), (-PX, -PZ - .30), (-PX, -PZ)], [(-.01, BO - 1.7), (-.01, BO - .03), (0, BO - .025), (0, BO - .005), (-.005, BO)], smooth=False, age=.45, ash=0)
    g.kol([(-PX, -KZ + .1), (PX, -KZ + .1), (PX, -PZ - .30), (-PX, -PZ - .30)], BO - .9, BO)


def bau():
    g = Geo()
    halle(g, -1, FUGEN)
    for e in (-1, 1):
        fluegelstirn(g, -1, e)
    boden(g)
    halle_kollision(g, -1)
    return g


ANSICHTEN = {'nord': ansicht((-2.3, 2.3, -58.4), (0, 9.5, -27), 44), 'nordost': ansicht((40.8, 2.2, -27), (20, 5, -24), 50)}
