"""Finanzministerium: westlicher Kopfbau gegenüber der Staatskanzlei mit Wappengiebel über ionischen Säulen"""
import finanz_kopf
from finanzlib import *

INFO = info('finanz_west.glb', 'Westlicher Kopfbau des Finanzministeriums, Achsen vom Ostkopf übernommen und an drei Schrägfotos geprüft, Portal im Einzelnen angenommen')


def bau():
    return finanz_kopf.bauen(-1)


ANSICHTEN = {
    'strasse': ansicht((-112, 2.6, 26), (-70, 15, 0), 56, (240, 38)), 'portal': ansicht((-84, 2.6, 4), (-73, 6.0, 0), 60, (250, 40)), 'elbe': ansicht((-61, 2.6, 66), (-60.5, 14, 35), 52, (190, 38)),
}
