"""Nordflügel der Gläsernen Manufaktur mit dem Riegel an der Grunaer Straße."""
from vwfluegel import *

MITTE = (-78.0, 28.0)
INFO = info('vw_nord.glb', MITTE, ao_weite=3.0, teilhoehe=10.0, notes='Raster und Dachaufbauten aus dem Luftbild von 2024, Innenleben angenommen')
LAENGE = 22.46


def bau():
    g = Geo()
    f = Fl(g, False)
    riegel_(f)
    fluegel(f, LAENGE, True, -TIEFE)
    rohdach(f)
    technik(f)
    kollision(f, LAENGE)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(lampen(False, LAENGE), MITTE)
