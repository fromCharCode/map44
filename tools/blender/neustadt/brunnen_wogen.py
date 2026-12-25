"""Brunnen Stürmische Wogen, Albertplatz Westseite (1894): Aufbau in brunnenlib.py, Gruppen ab_wogen_* in figuren_ab.py."""
from brunnenlib import *
from brunnenlib import strahler

X, Y, Z = 1117.75, .62, -1377.92
INFO = info('brunnen_wogen.glb', X, Z, Y, 'Brunnen Stürmische Wogen, Albertplatz. Maße und Haltung der Gruppen aus einem Fotorundgang, etwa 10 cm genau; Figuren teils mit Gewand ergänzt.')
ANSICHTEN = ansichten(X, Y, Z)


def bau():
    return bauen(['ab_wogen_grund', 'ab_wogen_a', 'ab_wogen_b', 'ab_wogen_c', 'ab_wogen_d'], 'ab_rand_wogen', seepocken)
