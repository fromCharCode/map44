"""Südflügel der Gläsernen Manufaktur mit dem Riegel zum Botanischen Garten, an der Diagonale gespiegelter Nordflügel."""
from vwfluegel import *

MITTE = (-28.0, 82.0)
INFO = info('vw_sued.glb', MITTE, ao_weite=3.0, teilhoehe=10.0, notes='Raster und Dachaufbauten aus dem Luftbild von 2024, Innenleben und Sockel angenommen')
LAENGE = 20.2


def bau():
    g = Geo()
    f = Fl(g, True)
    riegel_(f)
    fluegel(f, LAENGE, False, -HALLE_V)
    rohdach(f)
    technik(f)
    kollision(f, LAENGE)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(lampen(True, LAENGE), MITTE)
