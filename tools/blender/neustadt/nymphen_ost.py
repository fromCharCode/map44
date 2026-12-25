"""Östlicher Nymphenbrunnen am Neustädter Markt: lagernde Nymphe mit Ruder, einem Kind und einem Delphin; Aufbau in nymphenlib.py"""
from nymphenlib import *

INFO = info(OST, 'nymphen_ost.glb', 'Östlicher Nymphenbrunnen am Neustädter Markt mit Sitzstufen. Lage aus dem Luftbild, Form aus Fotos.')
ANSICHTEN = ansichten(OST)


def ruder(g):
    """Ruder aus Kupfer in der rechten Hand, grün überlaufen"""
    o, u = np.array([-.60, 1.62, .32]) * FIG, np.array([-.88, .62, .40]) * FIG
    q = lambda t: tuple(o + (u - o) * t + np.array([0, BLOCK, ZS]))
    g.tube('NstKupfergruen', [q(0), q(.5), q(.93)], .026, 8, **k(.3))
    g.tube('NstKupfergruen', [tuple(np.array(q(.02)) + np.array([-.09, -.02, 0])), tuple(np.array(q(.02)) + np.array([.09, .02, 0]))], .030, 8, **k(.3))
    b, e = np.array(q(.90)), np.array(q(1.12))
    x = np.array([.105, .04, .01])
    for d, n in ((.012, (.2, .2, 1)), (-.012, (-.2, -.2, -1))):
        z = np.array([0, 0, d])
        g.poly('NstKupfergruen', [tuple(b - x * .55 + z), tuple(b + x * .55 + z), tuple(b * .7 + e * .3 + x + z), tuple(e + x * .95 + z), tuple(e - x * .95 + z), tuple(b * .7 + e * .3 - x + z)], n=n, **k(.35))


def strahler():
    return []


def bau():
    g = bauen(OST, 'ny_ost', [(-.24, BLOCK + .42, .18), (-.13, BLOCK + .42, .31), (-.02, BLOCK + .26, .42), (.05, BLOCK - .02, .49), (.09, SPIEGEL, .53)], .12)
    ruder(g)
    return g
