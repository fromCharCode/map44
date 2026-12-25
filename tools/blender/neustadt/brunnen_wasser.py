"""Brunnen Stilles Wasser, Albertplatz Ostseite (1887 bis 1894): Aufbau in brunnenlib.py, Gruppen ab_stilles_* in figuren_ab.py."""
from brunnenlib import *
from brunnenlib import strahler

X, Y, Z = 1162.50, .64, -1347.54
INFO = info('brunnen_wasser.glb', X, Z, Y, 'Brunnen Stilles Wasser, Albertplatz. Maße und Haltung der Gruppen aus einem Fotorundgang, etwa 10 cm genau; Figuren teils mit Gewand ergänzt.')
ANSICHTEN = ansichten(X, Y, Z)


def bau():
    return bauen(['ab_stilles_grund', 'ab_stilles_a', 'ab_stilles_b', 'ab_stilles_c', 'ab_stilles_d'], 'ab_rand_wasser', muscheln)
