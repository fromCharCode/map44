"""Festspielhaus Hellerau, Eingangsseite: Pfeilerhalle mit Giebel, Südfronten der Seitenflügel, Freitreppe und Terrasse."""
from helleraulib import *

INFO = info('hellerau_sued.glb', 'Eingangsseite des Festspielhauses Hellerau: Pfeilerhalle, Giebel, Südfronten der Seitenflügel, Terrasse')
FUGEN = [(4.68, 6.52, 10.39), (4.63, 6.49, 10.19), (6.53, 8.42), (4.66, 6.51, 10.20)]


def schienen(g):
    """Bannerhalter an den Eckpfeilern: je vier Rohre auf kurzen Stützen"""
    if lmlib.GROB:
        return
    v = stirn(1, PZ, PX)
    for e in (-1, 1):
        a, b = sorted((e * 7.24, e * 8.58))
        for y in (13.62, 10.37, 7.12, 3.83):
            g.box(v, a, b, y - .03, y + .03, .09, .15, 'EisenHell', faces='flrtb', **N0)
            for s in (a + .12, b - .12):
                g.box(v, s - .02, s + .02, y - .02, y + .02, 0, .09, 'EisenHell', faces='lrtb', **N0)


def bau():
    g = Geo()
    halle(g, 1, FUGEN)
    schienen(g)
    for e in (-1, 1):
        fluegelstirn(g, 1, e)
    terrasse(g)
    halle_kollision(g, 1)
    return g


ANSICHTEN = {'front': ansicht((0.2, 1.7, 84), (0, 9.5, 27), 34), 'suedost': ansicht((31.6, 1.6, 58), (3, 9, 27), 46), 'halle': ansicht((3.5, 2.7, 33), (-1.5, 7.5, 25), 80)}
