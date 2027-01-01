"""Häuser an Hans-Sachs-, Maxim-Gorki-, Rückert- und Waldstraße: Aussehen je Haus und die Ecktürme, die im LoD2 fehlen.

  haeuser.py <kachelordner 410_5660> <ausgabe.json> <bildordner>

DOK ist nach Fotos von Wikimedia Commons (2007 bis 2023) ausgefüllt: Putz- oder Klinkerfarbe, Gliederung, Dach, Balkone, Türme. Achszahlen sind
an acht Häusern gezählt (Hans-Sachs-Straße 9 bis 38, Maxim-Gorki-Straße 40 bis 72), dort steht alle 2,0 bis 2,1 m ein Fenster. Diesen Abstand
bekommen auch die übrigen Fronten.
Häuser ohne Foto bleiben ruhig: keine Balkone, Erker, Türme oder Verdachungen, Farbe aus dem Stadtteilprofil. Die Mansarde bekommen sie nur, wenn
die Traufe des LoD2 für die Geschosszahl zu hoch liegt (3,95 bis 5,1 m je Geschoss). Das ist hier die Oberkante der steilen Dachschräge.

Ausgabe, gelesen von scripts/gorki.gd: {"look": {Kennung: Vorgaben wie in facade_vorgaben.gd}, "teile": [Gebäudeteile], "weg": [Kennungen]}
"""
import colorsys
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

from lauben import luftbild

STEIN, BRAUN, SCHIEFER, ROT = "c9bea6", "6b4a3c", "474a50", "8e4632"
MANS = [2.4, 0.9]
BILD = None
GEBIET = (-420, -4650, 600, -3955)

# Kartenindex steht nicht in der Datei: Schlüssel ist die Kennung ohne "DESNATPU"
PUTZ = {"style": 0, "era": 5, "layer": 1, "trim": STEIN, "roof": SCHIEFER, "mansarde": MANS, "gauben": 1, "st": 3}
KLINKER = {"style": 6, "era": 6, "trim": "d3c8ad", "roof": SCHIEFER, "mansarde": MANS, "gauben": 1, "st": 3}
ZWANZIGER = {"style": 0, "era": 8, "layer": 0, "trim": "b9ae98", "roof": ROT, "mansarde": MANS, "gauben": 1, "st": 3, "verdachung": 0}
POST = {"style": 0, "era": 9, "layer": 0, "trim": "c9b48a", "roof": "7a4636", "verdachung": 0, "st": 3}              # Häuser von 1929 mit Satteldach
# Hier baut trachenberge (eigene Liste, zum Teil eigene Modelle)
FREMD = ("1000I2oH", "1000JTYH", "1000GQLD", "1000Gvwv", "1000BYGk", "1000J8B5", "1000IbVl")
DOK = {
    # Hans-Sachs-Straße, Westseite
    "1000Hd6i": (PUTZ, {"wall": "e6e2d8", "roof": ROT, "verdachung": 0, "zwerch": [[204, 0]], "gauben": 2}),                                    # 7
    "1000HinW": (KLINKER, {"wall": "ad5f49", "eg": {"wall": "e6e1d4", "layer": 1}, "verdachung": 1}),                                          # 9
    "1000Bnj0": (KLINKER, {"wall": "ad5f49", "eg": {"wall": "e6e1d4", "layer": 1}, "verdachung": 1}),                                          # 11
    "1000D86x": (PUTZ, {"wall": "8d7a66", "layer": 0, "trim": "ddd8cc", "eg": {"wall": "e4d9b4", "layer": 1}, "verdachung": 1, "eingang": [113, 3]}),      # 13
    "1000BFdJ": (PUTZ, {"wall": "937d5e", "layer": 0, "trim": "d5cdb8", "eg": {"wall": "e0cb8c", "layer": 1}, "verdachung": 1}),               # 15
    "1000IgZo": (PUTZ, {"wall": "ddd3b8", "verdachung": 1}),                                                                                   # 17
    "1000GYOr": (PUTZ, {"wall": "cdbb9a", "trim": "c9b491", "verdachung": 0, "balkon": [[159, 0, 1, 2, 2]]}),                                  # 23
    "1000EhwC": (PUTZ, {"wall": "e6e4de", "trim": "ddd6c6", "verdachung": 2}),                                                                 # 25
    "1000Hhtf": (PUTZ, {"wall": "e6e4de", "trim": "ddd6c6", "verdachung": 2}),                                                                 # 27
    "1000EiHW": (PUTZ, {"wall": "e4dcc4", "verdachung": 2}),                                                                                   # 29
    "1000I62Y": (PUTZ, {"wall": "e4dcc4", "verdachung": 2}),                                                                                   # 31
    "1000Dtqd": (ZWANZIGER, {"wall": "bcb29d"}),                                                                                               # 33
    "1000DlAp": (ZWANZIGER, {"wall": "bcb29d", "balkon": [[113, 1, 0, 2, 3], [113, 5, 0, 2, 3]], "eingang": [113, 3]}),                        # 35
    "1000CCdH": (ZWANZIGER, {"wall": "bcb29d"}),                                                                                               # Waldstraße 1
    # Ostseite
    "1000FIom": (PUTZ, {"wall": "e0dcd4", "verdachung": 2}),                                                                                   # 14 und Kleiststraße 16
    "1000FmpE": (KLINKER, {"wall": "a4502f", "verdachung": 2}),                                                                                # 16
    "1000DVn2": (KLINKER, {"wall": "a4502f", "verdachung": 2}),                                                                                # 18
    "1000BMmS": (PUTZ, {"wall": "e0d8c4", "verdachung": 1}),                                                                                   # 20
    "1000H48T": (PUTZ, {"wall": "e0d8c4", "verdachung": 1}),                                                                                   # 22
    "1000DuyU": (KLINKER, {"wall": "cd9a56", "eg": {"wall": "d8bb82", "layer": 1}, "verdachung": 2}),                                          # 24
    "1000GdZY": (KLINKER, {"wall": "cd9a56", "eg": {"wall": "d8bb82", "layer": 1}, "verdachung": 2}),                                          # 26
    "1000IXiI": (PUTZ, {"wall": "dfc98f", "eg": {"wall": "d4b058", "layer": 1}, "verdachung": 0, "balkon": [[245, 0, 1, 2, 2]]}),              # 28
    "1000DE4f": (PUTZ, {"wall": "d6d3c8", "verdachung": 2}),                                                                                   # 30
    "1000FfUA": (PUTZ, {"wall": "d6d3c8", "verdachung": 2}),                                                                                   # 32
    "1000IlBc": (PUTZ, {"wall": "d6d3c8", "verdachung": 2}),                                                                                   # 34
    "1000F1Cv": (PUTZ, {"wall": "e6e3da", "verdachung": 1}),                                                                                   # 36
    "1000BBvv": (PUTZ, {"wall": "e6e3da", "verdachung": 1}),                                                                                   # 38
    "1000JTwa": (PUTZ, {"verdachung": 0}),                                                                                                     # 40, nur Geschosse und Mansarde belegt
    "1000CLgG": (ZWANZIGER, {"wall": "cdb68c", "roof": "7d4636"}), "1000Hcr3": (ZWANZIGER, {"wall": "d6bb7e", "roof": "7d4636"}),              # 54, 56
    "1000Gzoz": (ZWANZIGER, {"wall": "d6bb7e", "roof": "7d4636"}), "1000IYyD": (ZWANZIGER, {"wall": "b7a684", "roof": "7d4636"}),              # 58, 60
    # Maxim-Gorki-Straße, Nordseite
    "1000ED4u": (PUTZ, {"wall": "e6e4e2", "verdachung": 2}),                                                                                   # 28
    "1000JZ8C": (KLINKER, {"wall": "bd8752", "eg": {"wall": "e2d8b6", "layer": 1}, "verdachung": 1, "st": 4, "mansarde": [2.2, 0.9], "gauben": 2,
                           "balkon": [[239, 0, 1, 2, 2]], "eingang": [239, 0]}),                                                              # 34
    "1000Iq1u": (PUTZ, {"wall": "e8e2d4", "verdachung": 2}), "1000IZTY": (PUTZ, {"wall": "e8e2d4", "verdachung": 2}),                          # 40, 42
    "1000EboU": (PUTZ, {"wall": "e8e2d4", "verdachung": 2}),                                                                                   # 44
    "1000IGUc": (PUTZ, {"wall": "dfae62", "verdachung": 1}), "1000FOhf": (PUTZ, {"wall": "dfae62", "verdachung": 1}),                          # 46, 48
    "1000ICxe": (PUTZ, {"wall": "b7cfbf", "verdachung": 2, "balkon": [[244, 0, 1, 2, 2], [194, 2, 1, 2, 4], [194, 5, 1, 2, 4]]}),              # 50
    "1000FiXb": (PUTZ, {"wall": "e2dbcb", "verdachung": 1}), "1000CObW": (PUTZ, {"wall": "e2dbcb", "verdachung": 1}),                          # 52, 54
    "1000FhE5": (PUTZ, {"verdachung": 0}),                                                                                                     # 56, nur Geschosse und Mansarde belegt
    "1000Jh9W": (ZWANZIGER, {"wall": "bfb49e", "balkon": [[104, 1, 1, 2, 3]]}),                                                                # 58
    "1000Jam1": (ZWANZIGER, {"wall": "b8a68c", "balkon": [[194, 1, 1, 2, 3], [194, 5, 1, 2, 3]]}),                                             # 60
    "1000IPj0": (PUTZ, {"wall": "cfba8c", "verdachung": 2, "balkon": [[152, 0, 1, 2, 2]]}),                                                    # 68
    "1000J0P6": (PUTZ, {"wall": "e3d2ba", "verdachung": 3}), "1000JSuc": (PUTZ, {"wall": "e3d2ba", "verdachung": 3}),                          # 70, 72
    "1000Evl2": (KLINKER, {"wall": "a8573a", "verdachung": 1, "balkon": [[194, 2, 1, 1, 2]]}),                                                 # 74, roter Klinker mit hellen Bändern
    "1000BeJB": (PUTZ, {"wall": "e6dfcf", "verdachung": 1}),                                                                                   # 78
    "1000IEVd": (KLINKER, {"wall": "b06a4c", "eg": {"wall": "e6dfcf", "layer": 1}, "verdachung": 1, "balkon": [[194, 1, 1, 1, 2], [194, 5, 1, 1, 2]]}),    # 80
    "1000IBZX": (KLINKER, {"wall": "d8b67c", "verdachung": 1}),                                                                                # 82
    "1000IUzV": (KLINKER, {"wall": "d8b67c", "verdachung": 3, "eingang": [245, 0]}),                                                           # Hubertusstraße 30
    # Südseite
    "1000Eztk": ({"style": 0, "era": 12, "layer": 1, "wall": "e2dcc4", "eg": {"wall": "9c7a66", "layer": 1}, "verdachung": 0, "balkon": []}, {}),     # 25, Neubau
    # Vereinsheim „Es geht weiter“: kein Foto, im Luftbild ein eingeschossiger Bau mit dunkelgrauem Pappdach. Schlichter Rauputz als Annahme
    "1000HnxU": ({"style": 0, "era": 7, "layer": 0, "wall": "d2cdbd", "trim": "bdb8aa", "roof": SCHIEFER, "verdachung": 0, "st": 1}, {}),
    "1000Gy0Y": ({"style": 0, "era": 8, "layer": 1, "wall": "b9b6ac", "trim": "d4d1c8", "roof": "8b8d8c", "verdachung": 0, "st": 2}, {}),           # 7
    "1000ErWx": ({"style": 0, "era": 8, "layer": 1, "wall": "b3bda4", "trim": "cfd3c4", "roof": "6f5549", "verdachung": 0, "st": 2}, {}),           # 9
    "1000Furv": (PUTZ, {"wall": "e0d09c", "verdachung": 1}), "1000B3Nk": (PUTZ, {"wall": "e0d09c", "verdachung": 1}),                          # 29, 31
    "1000IuB6": (PUTZ, {"wall": "dccfae", "layer": 0, "roof": ROT, "verdachung": 1}),                                                                   # 35
    "1000Cpwj": (PUTZ, {"wall": "dccfae", "layer": 0, "roof": ROT, "verdachung": 1, "balkon": [[20, 0, 1, 2, 2]]}),                                     # 37
    "1000HIOb": (PUTZ, {"wall": "e0c98a", "verdachung": 1}), "1000I0iH": (PUTZ, {"wall": "e0c98a", "verdachung": 1}),                          # 55 und Trachenberger Straße 65
    "1000GSCp": ({"style": 0, "era": 5, "layer": 1, "trim": STEIN, "wall": "e6e2cc", "roof": BRAUN, "verdachung": 2, "st": 3}, {}),            # 57
    "1000Ij3q": (PUTZ, {"wall": "c5cacb", "verdachung": 1}), "1000CBcp": (PUTZ, {"wall": "dcc68c", "verdachung": 1}),                          # 59, 61
    "1000BQ0R": (PUTZ, {"wall": "e4e1d8", "verdachung": 3}), "1000JMlw": (PUTZ, {"wall": "7f7064", "layer": 0, "verdachung": 3}),              # 63, 65
    "1000H9LO": (PUTZ, {"wall": "d8bd78", "verdachung": 3, "gauben": 2}),                                                                      # 67
    "1000FVSZ": (PUTZ, {"wall": "dfe1dd", "roof": ROT, "verdachung": 0}), "1000BMTd": (PUTZ, {"wall": "dfe1dd", "roof": ROT, "verdachung": 0}),     # 85, 87
    "1000IHBY": (KLINKER, {"wall": "d6b088", "roof": ROT, "verdachung": 0, "erker": [[16, 0, 1, 2]], "gauben": 2}),                            # 91
    "1000DyHX": ({"style": 1, "era": 7, "layer": 0, "plaster": True, "wall": "d6c6a0", "trim": "c6b48e", "roof": "9a472f", "verdachung": 0}, {}),        # 39, Schule Haus A
    "1000IrET": ({"style": 1, "era": 7, "layer": 1, "plaster": True, "wall": "ded3b4", "trim": "c6b48e", "roof": "9a472f", "verdachung": 0}, {}),        # Haus C
    "1000FnEh": (PUTZ, {"wall": "d9bb86", "verdachung": 2, "balkon": [[338, 0, 1, 2, 2]]}),                                                    # 83, Ecke Rückertstraße
    "1000FW39": (PUTZ, {"wall": "d3c59e", "verdachung": 3}),                                                                                   # 79
    # Rückertstraße, Westseite
    "1000IU5o": (PUTZ, {"wall": "e2dab9", "verdachung": 1}), "1000IAKO": (PUTZ, {"wall": "e2dab9", "verdachung": 1}),                          # 11, 13
    "1000IktI": (PUTZ, {"wall": "d9bd8d", "trim": "e2d6bb", "roof": ROT, "verdachung": 1, "zwerch": [[114, 1]], "balkon": [[114, 1, 1, 2, 2], [114, 2, 1, 2, 2]]}),   # 15
    "1000Ekuj": (PUTZ, {"wall": "d9bd8d", "trim": "e2d6bb", "roof": ROT, "verdachung": 1, "zwerch": [[113, 5]], "balkon": [[113, 4, 1, 2, 2], [113, 5, 1, 2, 2]]}),   # 17
    "1000CjDM": (PUTZ, {"wall": "dcc9a8", "roof": ROT, "verdachung": 1, "zwerch": [[113, 1]]}),                                                # 19
    "1000FG8A": (PUTZ, {"wall": "dcc9a8", "roof": ROT, "verdachung": 1, "zwerch": [[114, 5]]}),                                                # 21
    "1000IBHH": (POST, {"wall": "b5965e", "eingang": [113, 2]}), "1000Brjx": (POST, {"wall": "b5965e", "eingang": [113, 4]}),                  # 23, 25
    # 27 und 29: Loggien zur Südseite. Der Baukasten kennt keine, Balkone mit Putzbrüstung stehen dafür
    "1000Itu4": (POST, {"wall": "bd9a62", "eingang": [200, 3], "balkon": [[200, 0, 0, 2, 3], [200, 5, 0, 2, 3]]}),
    "1000H4NG": (POST, {"wall": "bd9a62", "eingang": [200, 2], "balkon": [[200, 0, 0, 2, 3], [200, 4, 0, 2, 3]]}),
    # Ostseite
    "1000D0Qs": ({"style": 0, "era": 8, "layer": 1, "wall": "dccda4", "trim": "cdbf9c", "roof": ROT, "verdachung": 0, "st": 3, "balkon": [[241, 2, 1, 2, 4]]}, {}),   # 12, Traufe im LoD2 richtig
    "1000JPlh": (PUTZ, {"wall": "d0b27c", "roof": ROT, "verdachung": 1, "zwerch": [[293, 4]], "gauben": 2}),                                   # 14
    "1000J5o5": (PUTZ, {"wall": "cdbfa9", "roof": ROT, "verdachung": 1, "zwerch": [[293, 2]], "gauben": 2}),                                   # 16
    "1000Crqy": (PUTZ, {"era": 8, "wall": "dccb8e", "roof": ROT, "verdachung": 0, "zwerch": [[293, 4]],
                        "balkon": [[293, 4, 1, 2, 2], [204, 1, 1, 2, 2], [204, 2, 1, 2, 2]]}),                                                 # 18
    "1000DMei": (PUTZ, {"era": 8, "wall": "dccb8e", "roof": ROT, "verdachung": 0, "zwerch": [[295, 3]], "balkon": [[295, 3, 1, 2, 2]]}),       # 20
    "1000Dvfq": (ZWANZIGER, {"wall": "a89d84"}), "1000G8kh": (ZWANZIGER, {"wall": "a89d84"}), "1000FRV3": (ZWANZIGER, {"wall": "a89d84"}),     # 22, 24, 26
    "1000F6ap": (ZWANZIGER, {"wall": "a89d84"}),                                                                                               # 28
    "1000Fitz": (ZWANZIGER, {"wall": "a89d84", "zwerch": [[294, 3]], "balkon": [[294, 3, 1, 2, 3]]}),                                          # 30
    # Waldstraße, Palmié-Häuser. "hof": Front mit Treppenhaus in der Mitte und je einer Balkonreihe links und rechts davon
    "1000HhLZ": (ZWANZIGER, {"wall": "cbbd9f", "hof": [110, 0]}), "1000D38K": (ZWANZIGER, {"wall": "cbbd9f", "hof": [110, 0]}),                # 3, 3a
    "1000BT4J": (ZWANZIGER, {"wall": "cbbd9f", "hof": [110, 0]}), "1000IOxo": (ZWANZIGER, {"wall": "d2c8b0", "hof": [20, 1]}),                 # 3b, 5
    "1000JguF": (ZWANZIGER, {"wall": "d2c8b0", "eingang": [24, 3], "zwerch": [[24, 3]], "balkon": [[114, 1, 0, 2, 3]]}),                       # 7
    "1000Id7w": (ZWANZIGER, {"wall": "d2c8b0", "hof": [114, 0]}),                                                                              # 7a
    "1000DVk3": (ZWANZIGER, {"wall": "d2c8b0"}), "1000GENY": (ZWANZIGER, {"wall": "d2c8b0"}), "1000CYa0": (ZWANZIGER, {"wall": "d2c8b0"}),     # im Hof, Farbe nach dem Hintergrund des Fotos
    "1000Ht5d": ({"style": 0, "era": 5, "layer": 1, "trim": "d6c9a4", "wall": "8fae88", "roof": BRAUN, "verdachung": 0, "st": 3}, {}),         # 69
}
# Türme: Kennung -> [(Azimut der Front, Azimut der Seite, Breite vorn, Breite seitlich, Höhe des Turmgeschosses, Haube)], Haube (Höhe, Rest oben) oder "giebel"
UNSANIERT = ("1000D86x", "1000BFdJ", "1000JMlw")          # Hans-Sachs-Straße 13 und 15, Maxim-Gorki-Straße 65: auf den Fotos grauer Altputz

TURM = {
    "1000HinW": [(114, 204, 3.7, 3.9, 3.3, (3.0, 0.12))], "1000Bnj0": [(114, 25, 3.7, 3.9, 3.3, (3.0, 0.12))],                                 # 9, 11
    "1000GYOr": [(112, 202, 3.4, 3.4, 3.3, (3.6, 0.42))],                                                                                      # 23
    "1000I62Y": [(113, 23, 3.7, 4.4, 3.2, (2.8, 0.25))],                                                                                       # 31
    "1000FIom": [(293, 203, 4.3, 4.3, 3.0, ("giebel", 3.2))],                                                                                         # 14
    "1000FmpE": [(294, 203, 4.3, 4.6, 3.1, ("giebel", 3.2))], "1000DVn2": [(293, 23, 4.3, 4.6, 3.1, ("giebel", 3.2))],                                       # 16, 18
    "1000DuyU": [(293, 203, 4.2, 4.2, 3.2, (3.2, 0.2))], "1000GdZY": [(296, 23, 4.1, 4.0, 3.3, (3.6, 0.42))],                                  # 24, 26
    "1000IXiI": [(294, 202, 3.2, 3.2, 3.6, ("giebel", 3.2))],                                                                                      # 28
    "1000JZ8C": [(195, 295, 2.6, 2.6, 0.0, (6.0, 0.05))],                                                                                      # 34, Spitzhelm über der Traufe
    "1000FnEh": [(14, 292, 3.4, 3.4, 3.3, (0.9, 0.6))],                                                                                        # 83, flaches Dach
    "1000ICxe": [(294, 194, 3.4, 3.4, 3.2, (0.9, 0.6))],                                                                                       # 50
    "1000Cpwj": [(14, 110, 4.4, 4.4, 3.2, ("giebel", 3.9))],                                                                                          # 37
    "1000H9LO": [(114, 14, 3.4, 3.4, 3.3, (3.4, 0.06))],                                                                                       # 67
    "1000IUzV": [(194, 293, 3.4, 3.4, 3.3, (4.2, 0.2))],                                                                                       # Hubertusstraße 30
    "1000IPj0": [(114, 196, 3.3, 3.3, 3.2, (3.5, 0.45))],                                                                                      # 68, runde Haube als Kuppel aus Flächen
}


def flaeche(r):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2


def kanten(r):
    s = 1 if flaeche(r) > 0 else -1
    for i, (a, b) in enumerate(zip(r, r[1:] + r[:1])):
        L = math.dist(a, b)
        if L > 0.3:
            yield i, a, b, L, math.degrees(math.atan2((b[1] - a[1]) / L * s, (b[0] - a[0]) / L * s)) % 360


def az_ab(a, b):
    return abs((a - b + 180) % 360 - 180)


def dachton(b, r):
    """Schiefer oder Ziegel: mittlere Farbe der Dachfläche im Luftbild 2026"""
    global BILD
    x0, z0, x1, z1 = GEBIET
    if BILD is None:
        BILD = np.asarray(luftbild(sys.argv[3], x0, z0, x1, z1)).astype(float)
    m = Image.new("L", (BILD.shape[1], BILD.shape[0]), 0)
    k = BILD.shape[1] / (x1 - x0)
    ImageDraw.Draw(m).polygon([((p[0] - x0) * k, (p[1] - z0) * k) for p in r], fill=1)
    f = np.median(BILD[np.asarray(m) > 0], axis=0)
    return ROT if f[0] - f[2] > 32 else (BRAUN if f[0] - f[2] > 16 else SCHIEFER)


def drei(p, q, r):
    """Dreieck mit dem Umlaufsinn der Kartendaten"""
    if (q[0] - p[0]) * (r[2] - p[2]) - (q[2] - p[2]) * (r[0] - p[0]) < 0:
        q, r = r, q
    return [round(v, 3) for t in (p, q, r) for v in t]


def dach(poly, y, haube):
    """Zeltdach mit abgeschnittener Spitze über einem gewölbten Vieleck"""
    hoch, rest = haube
    cx, cz = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    stufen = [(0.0, 1.10), (hoch, rest)] if rest != 0.45 else [(0.0, 1.07), (hoch * 0.3, 1.03), (hoch * 0.6, 0.88), (hoch * 0.84, 0.60), (hoch, 0.18)]
    ringe = [[(cx + (p[0] - cx) * k, y + h, cz + (p[1] - cz) * k) for p in poly] for h, k in stufen]
    out = []
    for u, o in zip(ringe, ringe[1:]):
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            out += drei(u[i], u[j], o[j]) + drei(u[i], o[j], o[i])
    o = ringe[-1]
    for i in range(1, len(poly) - 1):
        out += drei(o[0], o[i], o[i + 1])
    return out


def traufe(b, r):
    """Das LoD2 setzt die Traufe an die tiefste Stelle und füllt bis zum Dach mit senkrechten Streifen auf. Sind sie an den meisten Wänden 1,0 bis 2,4 m
    hoch, liegt die Oberkante der Mansardenschräge um diese Höhe weiter oben -> [Grenze, ab der ein Streifen als Giebel gilt, Hub der Traufe]"""
    g, k = b.get("gables") or [], [(p, q, 0.0) for p, q in zip(r, r[1:] + r[:1])]
    for i in range(0, len(g) - 10, 11):
        m = [(g[i + a] + g[i + a + 3] + g[i + a + 6]) / 3 for a in (2, 4)]
        d = [abstand(m, p, q) for p, q, _h in k]
        n = d.index(min(d))
        if d[n] < 0.15:
            k[n] = (*k[n][:2], max(k[n][2], max(g[i + 3], g[i + 6], g[i + 9]) - b["eave"]))
    lang = lambda f: sum(math.dist(p, q) for p, q, h in k if f(h))
    if lang(lambda h: 1.0 <= h < 2.4) < 0.5 * lang(lambda h: h < 2.4) + 0.1:
        return 1.0, 0.0
    return 2.4, round(sorted(h for p, q, h in k if 1.0 <= h < 2.4)[sum(1 for *_x, h in k if 1.0 <= h < 2.4) // 2], 2)


def abstand(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / max(dx * dx + dz * dz, 1e-9)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dz))


def ruhiger(h):
    """Putzfarben sind an sonnigen Fotos abgelesen, im Spiel kommt das warme Licht noch einmal dazu: Sättigung um ein Viertel zurück"""
    f, s, v = colorsys.rgb_to_hsv(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    return "".join("%02x" % round(c * 255) for c in colorsys.hsv_to_rgb(f, s * 0.76 if s > 0.18 else s, min(v * 1.02, 0.92)))


def platte(r, y):
    """Flachdach über einem gewölbten Grundriss"""
    out = []
    for i in range(1, len(r) - 1):
        out += drei((r[0][0], y, r[0][1]), (r[i][0], y, r[i][1]), (r[i + 1][0], y, r[i + 1][1]))
    return out


def walm(r, y, steig):
    """Flach geneigtes Walmdach für einen Grundriss mit kleinen Vorsprüngen"""
    i, a, b, L, _ = max(kanten(r), key=lambda k: k[3])
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    us = [p[0] * u[0] + p[1] * u[1] for p in r]
    vs = [-p[0] * u[1] + p[1] * u[0] for p in r]
    lu, lv = max(us) - min(us), max(vs) - min(vs)
    if lv > lu:
        u, us, vs, lu, lv = (-u[1], u[0]), vs, [-q for q in us], lv, lu
    mu, mv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    d = max((lu - lv) / 2, 0.5)
    first = [((mu + s * d) * u[0] - mv * u[1], y + steig * lv / 2, (mu + s * d) * u[1] + mv * u[0]) for s in (-1, 1)]
    out = []
    for p, q in zip(r, r[1:] + r[:1]):
        fp, fq = (first[int(w[0] * u[0] + w[1] * u[1] > mu)] for w in (p, q))
        out += drei((p[0], y, p[1]), (q[0], y, q[1]), fq)
        if fp != fq:
            out += drei((p[0], y, p[1]), fq, fp)
    return out


def teil(b, poly, y, hoch, form, look, nr):
    """Gebäudeteil auf der Traufe: So bekommt das Turmgeschoss Fenster, Gesims und Schieferdach vom selben Baukasten wie das Haus"""
    m = [sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)]
    t = {k: v for k, v in b.items() if k not in ("roof", "gables", "rings", "look")}
    t.update(id=b["id"] + "_T%d" % nr, rings=[[[round(v, 3) for v in p] for p in poly]], base=round(b["ref"] + y, 3), ref=round(b["ref"] + y, 3), elev=True, stacked=True, eave=round(hoch, 2),
             levels=1, top=[], rinfo=None, pos=[round(v, 2) for v in m], hn="", pw=[], gables=None)
    t["look"] = {k: v for k, v in look.items() if k in ("style", "era", "wall", "layer", "trim", "roof")}
    t["look"].update(st=1, balkon=[], erker=[], zwerch=[], turm=False, laeden=0, verdachung=0, gauben=0)
    if form[0] == "giebel":
        # Steile Giebel über den beiden Straßenseiten, über der Fase dazwischen und zum Hof fällt das Dach ab. poly = [P0, p, (q,) P2, innen]
        k = [(p[0], hoch, p[1]) for p in poly]
        A, B = (k[0], k[1]), (k[-3], k[-2])
        s = 1 if flaeche(poly) > 0 else -1
        mitte, quer = [], []
        for u, w in (A, B):
            L = math.dist(u, w)
            mitte.append(((u[0] + w[0]) / 2, hoch + form[1], (u[2] + w[2]) / 2))
            quer.append(((w[2] - u[2]) / L * s, -(w[0] - u[0]) / L * s))                 # Normale nach außen
        # Firste laufen senkrecht zu ihrer Seite nach innen und treffen sich in c
        (ax, _y, az), (bx, _y, bz) = mitte
        det = quer[0][0] * -quer[1][1] + quer[0][1] * quer[1][0]
        n = ((bx - ax) * -quer[1][1] + (bz - az) * quer[1][0]) / det
        c = (ax + quer[0][0] * n, hoch + form[1], az + quer[0][1] * n)
        roof, gab = [], []
        for (u, w), top, q in zip((A, B), mitte, quer):
            roof += drei(u, top, c) + drei(w, top, c)
            gab += [round(v, 4) for v in q] + [round(v, 3) for g in (u, w, top) for v in g]
        if len(poly) == 5:
            roof += drei(k[1], k[2], c)
        t["roof"], t["gables"] = roof + drei(k[-2], k[-1], c) + drei(k[-1], k[0], c), gab
    else:
        t["roof"] = dach(poly, hoch, form)
    return t


def ecke(r, vorn, seite, bv, bs):
    """Vieleck am Zusammenstoß zweier Fronten: [Ende vorn, Ecke oder Fase, Ende seitlich, innen]"""
    K = list(kanten(r))
    best = None
    for i, a, b, L, az in K:
        for j, c, d, M, bz in K:
            if az_ab(az, vorn) > 6 or az_ab(bz, seite) > 6:
                continue
            for p, q, e, f in ((b, c, a, d), (a, d, b, c)):         # p, q: die Enden beider Fronten an der Ecke
                w = math.dist(p, q)
                if w < 4.6 and (best is None or w - 0.05 * L < best[0]):
                    best = (w - 0.05 * L, p, q, e, f, L, M)
    _, p, q, e, f, L, M = best
    u = ((e[0] - p[0]) / L, (e[1] - p[1]) / L)
    v = ((f[0] - q[0]) / M, (f[1] - q[1]) / M)
    P0, P2 = (p[0] + u[0] * bv, p[1] + u[1] * bv), (q[0] + v[0] * bs, q[1] + v[1] * bs)
    # Innenecke: Schnitt der Geraden P0 + s*v und P2 + t*u
    det = v[0] * -u[1] + v[1] * u[0]
    s = ((P2[0] - P0[0]) * -u[1] + (P2[1] - P0[1]) * u[0]) / det
    inn = (P0[0] + v[0] * s, P0[1] + v[1] * s)
    return [P0, p, q, P2, inn] if math.dist(p, q) > 0.6 else [P0, p, P2, inn]


def main():
    c = json.load(open(sys.argv[1] + "/city.json"))
    B = c["buildings"]
    look, teile, weg, kennt, kante, frei = {}, [], [], set(), {}, {}
    ruhig = {"balkon": [], "erker": [], "zwerch": [], "turm": False, "laeden": 0, "quader": False}
    strassen = [r for r in c["roads"] if r.get("name")]

    def front(r, az):
        """Achsen je Hausseite, Abstand 2,05 m, in den Zwanzigern 2,6 m. FacadeVorgaben.axes verteilt die Zahl auf alle Wandzüge einer Seite (bis 30 Grad
        Abweichung, bis 4 m hinter dem vordersten), deshalb zählt hier ihre Länge zusammen. Einzeln genannt gälte nur der letzte Zug für alle"""
        K = [(a, L, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for _i, p, q, L, a in kanten(r) if L > 1.2]
        fertig, out = set(), []
        for a, L, x, z in sorted(K, key=lambda k: -k[1]):
            if L < 4.0 or (a, x) in fertig:
                continue
            d = (math.sin(math.radians(a)), -math.cos(math.radians(a)))
            seite = [(k[2] * d[0] + k[3] * d[1], k) for k in K if az_ab(k[0], a) <= 29]
            vorn = [k for t, k in seite if t > max(t for t, _k in seite) - 4.0]
            fertig |= {(k[0], k[2]) for _t, k in seite}
            out.append([round(a), max(1, round(sum(k[1] for k in vorn) / az))])
        return out

    neu = []
    for b in B:
        kurz = b["gid"][8:]
        if kurz == "1000IXiI":                          # Hans-Sachs-Straße 28 liegt im LoD2 in drei Teilen mit drei Traufen
            weg.append(b["id"])
            if b["id"].endswith("_2"):
                n = dict(b)
                n["rings"] = [[[-90.3, -4178.8], [-86.1, -4177.1], [-85.9, -4177.5], [-82.2, -4176.0], [-77.9, -4186.4], [-82.5, -4188.2], [-81.8, -4190.0], [-95.5, -4195.6],
                               [-99.95, -4186.0], [-98.15, -4182.2], [-95.0, -4180.7]]]
                n["pos"], n["pw"], n["gables"], n["rinfo"] = [-89.0, -4185.6], [], None, None
                n["roof"] = walm(n["rings"][0], n["eave"], 0.6)
                neu.append(n)
                b = n
            else:
                continue
        if kurz == "1000Eztk":
            # Maxim-Gorki-Straße 25: Das LoD2 zeigt noch den Vorgänger mit Satteldach. Grundriss des Neubaus aus dem Luftbild 2026, Höhen aus dem DOM
            # (Flachdach 13,1 m, Terrasse des Staffelgeschosses 9,9 m, mit Brüstung 10,4 m über Gelände)
            weg.append(b["id"])
            if not b["id"].endswith("_1"):
                continue
            n = dict(b)
            n["rings"] = [[[373.4, -4187.2], [351.6, -4194.0], [355.7, -4207.0], [376.9, -4200.6]]]
            n.update(id=b["id"] + "N", eave=9.9, levels=3, top=[], rinfo=None, gables=None, pw=[], era=12, pos=[364.4, -4197.2], roof=platte(n["rings"][0], 9.9))
            neu.append(n)
            b = n
            u, v = (0.957, 0.289), (-0.253, 0.967)
            oben = [[355.7 + u[0] * i + v[0] * k, -4207.0 + u[1] * i + v[1] * k] for i, k in ((21.6, 10.4), (1.7, 10.4), (1.7, 0.25), (21.6, 0.25))]
            t = teil(n, oben, 9.9, 3.2, (0.1, 0.9), {**DOK[kurz][0]}, 0)
            t["gables"], t["roof"] = None, platte(oben, 3.2)
            teile.append(t)
        x, z = b["pos"]
        if not (GEBIET[0] < x < GEBIET[2] and GEBIET[1] < z < GEBIET[3]) or b.get("stacked") or b.get("elev"):
            continue
        if kurz in FREMD:
            continue
        r = [tuple(p) for p in b["rings"][0]]
        F = abs(flaeche(r))
        if kurz == "1000DyHX" and "Haus B" in b["name"]:
            look[b["id"]] = {"style": 4, "era": 12, "wall": "bdbeba"}                 # sechsgeschossiger Anbau der Schule, grau
            continue
        if kurz in DOK:
            v = {**ruhig, **DOK[kurz][0], **DOK[kurz][1]}
            v["sauber"] = 0 if kurz in UNSANIERT else 1
            kennt.add(kurz)
        else:
            je = b["eave"] / max(b["levels"], 1)
            if b["era"] not in (4, 5, 6, 7, 8, 9) or b["style"] not in (0, 6) or F < 100 or b["levels"] < 2 or not 3.95 <= je <= 5.1 or not b.get("roof"):
                continue
            v = {**ruhig, "mansarde": MANS, "gauben": 1 if b["era"] < 8 else 2, "st": b["levels"], "verdachung": 0, "roof": dachton(b, r)}
        if F < 100:                                     # schmaler Anbau unter derselben Kennung
            v = {k: ([] if k in ("balkon", "zwerch") else w) for k, w in v.items() if k not in ("mansarde", "gauben", "eingang", "hof")}
        v.setdefault("achsen", front(r, 2.05 if v.get("era", b["era"]) < 8 else 2.6))
        if "hof" in v:
            az, von = v.pop("hof")
            n = next((q[1] for q in v["achsen"] if az_ab(q[0], az) < 12), 0)
            if n >= 4:
                v.update(balkon=[[az, 1, von, 2, 3], [az, n - 2, von, 2, 3]], eingang=[az, n // 2], zwerch=[[az, n // 2]])
        if "roof" in v:
            v["roof"] = "#" + v["roof"]
        if v.get("style", 0) == 0 and "wall" in v:
            v["wall"] = ruhiger(v["wall"])
        if v.get("eg", {}).get("layer", 0) == 1:
            v["eg"] = {**v["eg"], "wall": ruhiger(v["eg"]["wall"])}
        look[b["id"]] = v
        hub = 0.0
        if "mansarde" in v:
            grenze, hub = traufe(b, r)
            if (b["eave"] + hub - v["mansarde"][0]) / v["st"] > (4.3 if kurz in DOK else 4.0):          # so hoch ist hier kein Geschoss
                grenze, hub = 1.0, 0.0
            if grenze > 1.0:
                kante[b["id"]] = [grenze, hub]
        for nr, (vorn, seite, bv, bs, hoch, form) in enumerate(TURM.get(kurz, []) if "mansarde" in v else []):
            y = b["eave"] + hub - v["mansarde"][0]
            poly = ecke(r, vorn, seite, bv, bs)
            if hoch == 0.0:                             # Helm ohne Turmgeschoss
                y, hoch = b["eave"] + hub - 0.6, 0.6
            teile.append(teil(b, poly, y, hoch, form, v, nr))
            if kurz != "1000ICxe":                      # Nr. 50 trägt laut Foto wirklich einen Schornstein auf dem Turm
                frei.setdefault(b["id"], []).append([round(q, 2) for p in poly for q in p])
    fehlt = set(DOK) - kennt
    json.dump({"kachel": "410_5660", "quelle": "Fotos: Wikimedia Commons; Grundrisse: © GeoSN LoD2 (dl-de/by-2-0)", "look": look, "kante": kante, "frei": frei, "teile": teile, "neu": neu, "weg": weg}, open(sys.argv[2], "w"), separators=(",", ":"), ensure_ascii=False)
    print("Traufe gehoben", {k[12:]: h for k, (_g, h) in kante.items()})
    print("belegt", len(kennt), "ruhig", len(look) - len(kennt), "Türme", len(teile), "fehlt", fehlt)


if __name__ == "__main__":
    main()
