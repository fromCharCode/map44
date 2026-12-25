"""Westlicher Nymphenbrunnen am Neustädter Markt: lagernde Nymphe mit zwei Kindern und einem Delphin; Aufbau in nymphenlib.py"""
from nymphenlib import *

INFO = info(WEST, 'nymphen_west.glb', 'Westlicher Nymphenbrunnen am Neustädter Markt mit Sitzstufen. Lage aus dem Luftbild, Form aus Fotos.')
ANSICHTEN = ansichten(WEST)


def strahler():
    return []


def bau():
    return bauen(WEST, 'ny_west', [(.23, BLOCK + .42, .28), (.21, BLOCK + .38, .36), (.20, BLOCK + .16, .42), (.20, SPIEGEL, .45)], .16)
