"""Finanzministerium: östlicher Kopfbau am Carolaplatz mit Wappengiebel und Hauptportal"""
import finanz_kopf
from finanzlib import *

INFO = info('finanz_ost.glb', 'Kopfbau des Finanzministeriums am Carolaplatz, Grundriss LoD2, Achsen und Höhen aus gelöster Kamera, Portal nach frontalem Nahfoto, Wappengiebel nach Detailfoto')


def bau():
    return finanz_kopf.bauen(1)


ANSICHTEN = {
    'platz': ansicht((118, 3.9, 34), (72, 15, 0), 52, (110, 35)), 'portal': ansicht((90, 3.9, 0), (76, 7.4, 0), 56, (110, 38)), 'giebel': ansicht((100, 22, 3), (75, 26.4, 0), 24, (110, 40)),
    'elbe': ansicht((61, 2.6, 66), (60.5, 14, 35), 52, (170, 38)), 'ecke': ansicht((84, 3.9, 50), (66, 16, 30), 60, (140, 38)),
}
