"""Kavaliershaus Hauptallee 6: wie die übrigen, aber die Mittelachse der Traufseite zum Palais ist ohne Fenster geblieben."""
import pgg_kav as K

OX, OZ, OY = 2176.45, 1455.91, 1.40
INFO = dict(K.INFO, file="pgg_kav_b.glb", x=OX, z=OZ, y=OY, notes="Kavaliershaus Hauptallee 6: blinde Mittelachse nach Foto, Anbau bleibt als Kartengebäude stehen.")
ANSICHTEN = {}


def bau():
    return K.haus(True)


strahler = K.strahler
