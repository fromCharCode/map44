"""Bahnhof Dresden-Neustadt, gemeinsame Maße und Bauglieder.

Koordinaten des Modells: x = a längs der Gleise nach Nordosten, z = q quer nach Südosten zum Schlesischen Platz, y absolut wie in der Karte.
Grundriss aus der Karte (Gebäudeumriss, Gleise), Höhen und Gliederung nach Fotos und Luftbild; Hallenmaße 146 x 70,5 m, Mittelschiff
35,24 m breit, Empfangshalle 52 x 30 x 17 m nach der Literatur.
"""
import math

import numpy as np
import lmlib
from lmlib import Op, Wand, konsole, kropf, profil_gebaelk, zifferblatt
from modlib import flaeche, gelaender, quader
from bahnlib import Geo, klotz
from stadtlib import N0
import hbflib

GLEIS, STEIG = 5.47, 6.22                  # Schotter und Bahnsteig
A0, A1 = -60.0, 78.0                       # Bahnsteighalle
FELD = 11.5
QN, QS = -47.0, 23.5                       # Außenwände der Halle
QA, QB = -28.7, 6.5                        # Stützenreihen
QM = (QA + QB) / 2
STEIGE = [(10.6, 19.1), (-7.3, 1.9), (-24.1, -15.0), (-41.7, -33.2)]
TA0, TA1, TY, TH = .4, 5.9, 1.70, 4.50     # Fußgängertunnel
H0, H1 = -25.7, 30.7                       # Block der Empfangshalle
QF = 55.6                                  # Front zum Platz
YI = -.70
K = dict(age=.45, ash=1.0)
G_ = dict(age=.55, ash=0)


def y_bogen(q):
    """Unterkante der Dachschale im Mittelschiff"""
    h, r = (QB - QA) / 2, 6.2
    R = (h * h + r * r) / (2 * r)
    return 19.0 + r - R + math.sqrt(max(R * R - (q - QM) ** 2, 0))


def y_pult(q):
    """Dachfläche der Seitenschiffe"""
    t = (q - QB) / (QS - QB) if q > QM else (QA - q) / (QA - QN)
    return 16.0 - 3.2 * t


def umbenennen(g):
    """Bahnhofsmöbel aus dem Hauptbahnhof bekommen eigene Werkstoffe, weil das Hallenlicht am Ort hängt"""
    neu = {}
    for (gr, m), L in g.ch.items():
        neu.setdefault((gr, 'N' + m[1:] if m[0] == 'H' and m[1].isupper() and m not in ('HLampe', 'HSchild', 'HUhr', 'HZiffer', 'HAnzeige') else m), []).extend(L)
    g.ch = neu
    return g
