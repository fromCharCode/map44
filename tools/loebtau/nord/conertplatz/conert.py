"""Conertplatz in Löbtau: Wege, Rasen, Spielplätze, Hecken, Beet, Bänke und Bäume, dazu die Gärten der beiden Kitas an der Grumbacher Straße.

  conert.py <karte/tiles> [bild.jpg luftbild.png s0 t0 pixel_je_meter]

Schreibt godot/assets/models/loebtau/nord/burgk_park_408_5654.json (gelesen von scripts/loebtau_burgk.gd) und parkflaechen.json neben diesem
Skript (gelesen von tools/wegraender.py und tools/grundflaechen.py). Mit den Zusatzangaben zeichnet es die Umrisse zur Kontrolle auf ein Luftbild.
Alle Lagen in Straßenkoordinaten der Grumbacher Straße: s entlang der Achse nach Osten, t quer nach Süden, in Metern (siehe burgk.py).

Quellen: OpenStreetMap-Mitwirkende (ODbL) für Rasenflächen, Hecken, Bänke, Spielgeräte und Bäume; Luftbild der Landeshauptstadt Dresden,
Flug 2025/26 (öffentlicher Dienst) für Ränder, Rondell, Steine, Tischtennisplatte und Sandflächen; Geländemodell DGM1 und Oberflächenmodell DOM1 GeoSN
(dl-de/by-2.0) für Sandkasten, Hecken und Strauchhöhen; ein Foto des Stadtplanungsamts von etwa 2012 (Beet, rotes Dreibein), nur angesehen.
Was nicht belegt ist, trägt den Vermerk ANNAHME. Braucht numpy und shapely.
"""
import json
import math
import os
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
from burgk import ACHSE, ZIEL, lage, ort  # noqa: E402

KACHEL = "408_5654"

# ---- Flächen --------------------------------------------------------------------------------------------------------------------
PARK = [(-95.3, 94.9), (-96.1, 93.1), (-96.7, 70.4), (-96.7, 60.4), (-97.3, 21.9), (-97.5, 9.8), (-96.9, 8.1), (-95.7, 6.4), (-93.5, 5.5), (-91.4, 5.6),
        (-80.4, 5.7), (-25.1, 6.8), (-14.2, 7.1), (-13.0, 7.5), (-11.8, 8.3), (-11.0, 9.6), (-10.6, 11.1), (-10.9, 89.2), (-11.0, 94.7), (-11.7, 96.1), (-13.3, 96.7), (-59.1, 96.3), (-93.4, 95.9)]
RASEN = [
    # aus OpenStreetMap, am Luftbild geprüft
    [(-93.1, 63.6), (-79.3, 63.6), (-76.9, 62.8), (-74.8, 61.7), (-73.1, 60.3), (-71.6, 58.5), (-70.6, 56.7), (-69.8, 54.6), (-69.5, 52.2), (-69.7, 49.5), (-70.5, 46.6), (-72.2, 43.9),
     (-94.4, 20.5), (-95.2, 20.0), (-96.2, 20.1), (-97.0, 20.7), (-97.3, 21.9), (-96.7, 60.4), (-96.2, 61.7), (-95.5, 62.5), (-94.4, 63.3)],
    [(-65.0, 61.3), (-65.7, 60.7), (-66.4, 60.2), (-67.5, 60.2), (-68.3, 60.7), (-70.5, 63.3), (-71.0, 65.1), (-70.7, 67.0), (-69.6, 68.7), (-68.2, 69.7), (-66.4, 70.0), (-65.0, 69.8),
     (-63.9, 69.3), (-61.9, 67.1), (-61.4, 66.2), (-61.5, 65.2), (-61.7, 64.3), (-62.4, 63.7), (-63.3, 64.7), (-65.9, 62.4)],
    [(-66.6, 40.3), (-65.6, 41.2), (-66.6, 42.1), (-67.5, 42.4), (-68.7, 42.2), (-69.8, 41.7), (-96.4, 12.6), (-97.1, 11.3), (-97.5, 9.8), (-96.9, 8.1), (-95.7, 6.4), (-93.5, 5.5),
     (-91.4, 5.6), (-90.0, 6.2), (-88.8, 7.2), (-62.9, 35.2), (-62.2, 36.2), (-62.0, 37.2), (-62.2, 38.2), (-62.9, 38.9), (-63.9, 37.9)],
    [(-42.2, 41.8), (-41.4, 42.7), (-40.5, 43.0), (-39.8, 42.9), (-39.2, 42.5), (-12.3, 14.9), (-11.3, 13.9), (-10.7, 12.4), (-10.6, 11.1), (-11.0, 9.6), (-11.8, 8.3), (-13.0, 7.5),
     (-14.2, 7.1), (-15.5, 7.0), (-16.8, 7.4), (-17.7, 7.9), (-45.2, 35.6), (-45.9, 36.6), (-46.0, 37.5), (-45.6, 38.5), (-44.9, 39.2), (-44.0, 38.4), (-41.5, 41.0)],
    [(-32.8, 71.3), (-14.7, 90.6), (-13.6, 91.0), (-12.5, 91.1), (-11.5, 90.5), (-10.9, 89.2), (-10.7, 23.6), (-11.1, 22.5), (-11.9, 21.6), (-13.0, 21.2), (-14.3, 21.5), (-37.3, 45.3),
     (-38.0, 46.7), (-38.7, 48.9), (-39.0, 50.8), (-38.9, 53.0), (-38.3, 55.2), (-37.2, 57.4), (-34.7, 59.9), (-33.2, 62.3), (-33.1, 64.8), (-33.5, 66.4), (-33.6, 68.2), (-33.4, 69.7)],
    [(-75.0, 83.4), (-75.1, 90.8), (-90.3, 90.7), (-90.3, 72.1), (-84.5, 72.2), (-84.5, 68.0), (-84.9, 67.4), (-85.4, 67.1), (-93.1, 67.0), (-94.3, 67.3), (-95.5, 67.9), (-96.2, 69.1),
     (-96.7, 70.4), (-96.1, 93.1), (-95.3, 94.9), (-93.4, 95.9), (-64.5, 96.3), (-64.4, 83.6)],
    [(-80.6, 72.3), (-78.0, 72.4), (-76.7, 72.8), (-75.8, 73.6), (-75.3, 74.8), (-75.3, 77.4), (-72.3, 77.3), (-72.4, 72.5), (-72.9, 71.0), (-73.9, 70.0), (-74.9, 69.3), (-76.2, 68.9),
     (-80.0, 69.0), (-80.6, 69.4), (-80.8, 70.0)],
    [(-45.2, 63.9), (-45.8, 64.6), (-46.2, 65.3), (-46.3, 66.3), (-45.8, 67.1), (-43.2, 69.3), (-41.4, 69.9), (-39.5, 69.6), (-37.8, 68.6), (-36.8, 67.1), (-36.4, 65.4), (-36.6, 64.0),
     (-37.1, 62.8), (-39.3, 60.8), (-40.2, 60.3), (-41.2, 60.4), (-42.1, 60.6), (-42.7, 61.3), (-41.7, 62.2), (-44.0, 64.8)],
    # am Luftbild gemessen: der erhöhte Rasen um das Denkmal, das Gehölz an seiner Ostseite und die Wiese um den Spielplatz Süd
    [(-90.6, 71.8), (-84.4, 72.2), (-80.4, 72.2), (-76.6, 72.6), (-75.2, 74.8), (-75.0, 91.0), (-90.6, 91.0)],
    [(-75.6, 77.2), (-72.2, 77.2), (-69.5, 78.3), (-66.8, 80.5), (-64.6, 83.0), (-64.3, 84.0), (-75.2, 84.0)],
    [(-58.9, 76.0), (-59.0, 71.0), (-58.6, 69.4), (-57.6, 68.3), (-56.2, 67.8), (-53.4, 67.6), (-51.2, 67.2), (-49.4, 68.9), (-47.2, 70.8), (-44.4, 72.2), (-41.0, 72.7), (-38.0, 72.6),
     (-36.0, 73.5), (-14.4, 96.4), (-59.4, 96.4)],
]
RONDELL = (-54.6, 51.3, 10.5)           # Mitte und Radius, im Luftbild auf 10 cm rund
SPIEL_NORD = [(-59.4, 34.3), (-81.8, 9.4), (-82.0, 8.2), (-81.9, 7.1), (-81.4, 6.3), (-80.4, 5.7), (-25.1, 6.8), (-24.0, 7.4), (-23.7, 8.3), (-23.6, 9.3), (-49.3, 34.4), (-51.9, 33.5), (-54.2, 33.3), (-56.9, 33.5)]
# Sand, hell im Luftbild. Rechts davon verdecken Kronen den Boden: festgetretene Fläche um Wippe und Bänke ist ANNAHME
SAND_NORD = [(-70.5, 11.0), (-64.0, 10.4), (-50.0, 10.3), (-43.0, 10.6), (-41.6, 14.0), (-41.3, 18.0), (-42.0, 21.5), (-44.0, 24.8), (-48.0, 28.8), (-50.3, 32.0), (-51.0, 34.6), (-57.8, 34.6), (-59.0, 32.8),
             (-61.0, 29.5), (-64.0, 26.2), (-68.0, 22.0), (-71.0, 19.0), (-72.4, 16.0), (-72.0, 13.0)]
TRITT_NORD = [(-44.0, 9.8), (-28.6, 9.6), (-27.0, 10.6), (-37.2, 20.6), (-43.0, 21.2), (-42.6, 14.0)]
SAND_SUED = [(-58.8, 81.3), (-57.6, 79.2), (-55.6, 77.7), (-53.2, 77.2), (-50.8, 77.7), (-48.8, 79.2), (-47.5, 81.3), (-47.3, 83.7), (-48.0, 86.0), (-49.7, 87.9), (-51.9, 88.9), (-54.4, 88.9), (-56.6, 87.9),
             (-58.3, 86.1), (-59.0, 83.7)]
PFAD = ([(-75.6, 78.6), (-78.4, 80.0), (-81.1, 82.4), (-84.4, 86.3), (-87.4, 89.8), (-95.4, 94.6)], 1.2)      # Trampelpfad, Mitte und Breite
BEET = [(-52.1, 46.7), (-50.2, 46.6), (-50.1, 48.5), (-48.9, 49.7), (-48.6, 51.2), (-49.0, 52.5), (-50.0, 53.6), (-49.9, 55.7), (-52.0, 55.7), (-52.9, 56.7), (-54.3, 57.2), (-55.6, 56.9), (-56.7, 55.9),
        (-58.8, 55.9), (-58.9, 53.8), (-60.0, 52.6), (-60.4, 51.1), (-60.1, 49.7), (-59.1, 48.6), (-59.1, 46.9), (-57.0, 46.9), (-56.0, 45.7), (-54.5, 45.3), (-53.1, 45.7)]

# Zwei Kitas mit eingezäunten Gärten südlich der Grumbacher Straße, gebaut ist, was durch den Zaun zu sehen ist. Alles nach dem Luftbild 2025/26.
# Kinderwelt: Eingangsweg am Tor, Gartenweg, Hof mit Müllplatz, Schleife hinter dem Haus. Befestigung des Hofs im Hausschatten ist ANNAHME
KITA_WEGE = [("Eingangsweg", "paving_stones", 1.4, [(142.1, 5.9), (142.3, 28.0)]), ("Weg zum Haus", "paving_stones", 1.0, [(135.8, 7.9), (142.1, 7.9)]),
             ("Gartenweg", "paving_stones", 1.5, [(142.8, 7.8), (150.0, 8.0), (154.0, 8.5), (158.0, 9.6), (160.6, 11.6), (161.3, 13.6), (160.4, 15.8), (158.0, 17.8), (153.0, 19.8), (146.5, 22.0)]),
             ("Schleife", "asphalt", 1.5, [(87.0, 32.0), (84.6, 36.0), (84.4, 41.0), (86.8, 46.0), (91.0, 48.6), (97.0, 49.8), (104.0, 49.8), (110.0, 49.0), (118.0, 49.8), (127.0, 50.0)])]
KITA_FLAECHEN = [("Müllplatz und Zufahrt", "paving_stones", [(85.6, 5.9), (91.6, 5.9), (91.6, 27.4), (82.4, 27.4), (82.4, 22.6), (88.4, 22.6), (88.4, 9.8), (85.6, 9.8)]),
                 ("Hof", "asphalt", [(85.4, 27.4), (91.0, 27.4), (90.4, 30.4), (87.6, 32.4), (85.0, 34.0)]),
                 ("Sand rund", "sand", list(Point(159.5, 27.6).buffer(3.1, 6).exterior.coords)[:-1]),
                 ("Sand West", "sand", [(88.5, 33.0), (91.0, 31.8), (94.0, 33.5), (95.2, 38.0), (94.6, 42.0), (97.0, 46.6), (93.0, 46.0), (89.2, 43.0), (88.3, 38.0)]),
                 ("Sand Mitte", "sand", [(119.5, 31.5), (124.0, 30.2), (127.4, 33.0), (127.0, 40.0), (124.6, 44.8), (121.8, 40.0)]),
                 # Nautilus: der Zaun an der Straße im Süden gibt den Blick frei
                 ("Nautilus, Sand am Gerüst", "sand", [(149.0, 64.0), (151.0, 62.4), (153.6, 64.0), (154.6, 68.0), (153.4, 73.0), (152.8, 78.0), (150.4, 75.0), (149.2, 70.0)]),
                 ("Nautilus, Sandkasten", "sand", list(Point(142.4, 72.2).buffer(2.4, 5).exterior.coords)[:-1]),
                 ("Nautilus, Hof West", "sand", [(88.6, 83.6), (91.6, 81.0), (94.2, 83.6), (99.2, 86.4), (99.4, 91.0), (96.0, 92.6), (91.0, 91.2), (88.4, 88.0)]),
                 ("Nautilus, Tritt Mitte", "compacted", [(138.0, 77.0), (141.0, 77.8), (144.2, 80.2), (145.6, 84.6), (145.2, 87.4), (142.2, 85.2), (139.4, 82.0)]),
                 ("Nautilus, Tritt Süd", "compacted", [(124.8, 85.2), (129.4, 86.0), (133.0, 88.4), (138.2, 92.0), (137.0, 94.4), (127.4, 94.4), (125.8, 90.0)])]
KITA_RASEN = [(141.0, 6.4), (166.4, 6.5), (166.4, 33.0), (141.0, 33.0)]
KITA_GARTEN = [[(70.2, 6.3), (166.4, 6.5), (166.4, 50.3), (157.1, 50.6), (157.1, 63.4), (165.4, 63.4), (165.0, 96.2), (72.4, 95.6), (72.6, 52.4), (70.0, 52.0)]]

# ---- Gegenstände ----------------------------------------------------------------------------------------------------------------
# Hecke um den Spielplatz Nord, zum Rondell hin offen. An der Straße klafft im Oberflächenmodell eine Lücke. Höhe dort gemessen, wo keine
# Krone darüber steht (1,0 bis 1,7 m), Breite im Luftbild
HECKEN = [[(-59.4, 34.3), (-81.8, 9.4), (-82.0, 8.2), (-81.9, 7.1), (-81.4, 6.3), (-80.4, 5.9), (-76.8, 5.9)], [(-72.2, 6.1), (-25.1, 6.9), (-24.0, 7.5), (-23.7, 8.3), (-23.7, 9.3), (-49.3, 34.4)]]
HECKE = (1.4, 1.2)
# Geschnittene Hecke gleich hinter dem Zaun der Kita, im Luftbild rostbraun wie Buche im Winter, 1,2 bis 1,4 m hoch (DOM1). Am Haus fehlt sie
KITA_HECKEN = [[(75.8, 6.55), (85.2, 6.55)], [(121.5, 6.65), (140.6, 6.65)], [(143.8, 6.65), (165.8, 6.65)]]
KITA_HECKE = (1.3, 0.7)

# Spielgeräte: Modell (aus Löbtau Süd), s, t, Blick nach (ds, dt), Maßstab. Lage und Art aus OpenStreetMap, die Bauform der Modelle ist ANNAHME.
# Turm und Rutsche sind dort zwei Punkte 2 m nebeneinander, das Modell vereint beide
GERAETE = [("sp_balken", -67.4, 12.6, (1, 0), 1.0), ("sp_feder", -73.0, 11.4, (0.8, 0.6), 1.0), ("sp_feder", -64.9, 18.3, (0.9, -0.4), 1.0), ("sp_turm", -52.2, 18.0, (-1, 0), 1.0), ("sp_wippe", -33.1, 11.2, (0, -1), 1.0)]
# Findlinge am Rand der Wiese, vier davon im Luftbild sichtbar, rund 1 m groß
GERAETE += [("pk_findling", s, t, (math.sin(i * 2.1), math.cos(i * 2.1)), m) for i, (s, t, m) in enumerate([(-56.2, 70.5, 1.15), (-54.8, 70.4, 1.05), (-57.0, 72.4, 1.2), (-56.4, 74.0, 1.15), (-53.2, 72.3, 1.0)])]
# Holzgerüst im Sand der Kita Nautilus: Balken im Luftbild, bis 1,8 m im DOM1. Die Bauform des Modells ist ANNAHME
GERAETE += [("sp_klettern", 151.6, 67.6, (-1, 0), 0.85)]
DREIBEIN = (-53.0, 82.3)                # rotes Klettergerät mit Mittelmast auf dem Spielplatz Süd: Foto 2012, Mastschatten im Luftbild
PLATTEN = [(-41.6, 85.6, (0, 1))]       # Tischtennis, Längsachse quer zur Straße (Luftbild)

# Bänke stehen schon in den Kartendaten, meist alle in eine Richtung: (s, t, Blick)
RAND = math.sqrt(0.5)
BAENKE = [(-43.1, 40.1, "mitte"), (-64.3, 62.9, "mitte"), (-65.0, 39.4, "mitte"), (-43.3, 63.1, "mitte"),
          (-61.5, 29.1, (0.743, -0.669)), (-68.4, 21.2, (0.743, -0.669)), (-74.0, 15.2, (0.743, -0.669)), (-77.7, 8.3, (0.9, 0.4)), (-78.6, 9.5, (0.9, 0.4)),
          (-47.1, 30.2, (-0.699, -0.715)), (-38.0, 21.2, (-0.699, -0.715)), (-36.3, 19.3, (-0.699, -0.715)), (-28.5, 12.5, (-0.699, -0.715)),
          (-36.6, 9.2, (0, 1)), (-44.7, 9.3, (0, 1)), (-51.3, 8.9, (0, 1))]

# Doppelte Bäume der Karte: Punkte aus dem Oberflächenmodell neben Bäumen des Katasters, zwei davon mitten im Sand
BAEUME_WEG = [(-58.5, 23.0), (-56.2, 26.7), (-71.9, 18.9), (-35.0, 36.8), (-93.7, 91.7), (-50.3, 22.3)]
# Fehlende Bäume nach OpenStreetMap: s, t, Höhe (DOM1), Kronenradius. Die beiden kleinen sind Nachpflanzungen, Höhe ANNAHME
BAEUME_NEU = [(-32.3, 8.6, 12.8, 3.6), (-31.9, 14.2, 10.5, 3.0), (-18.2, 56.5, 4.5, 1.1), (-93.2, 61.1, 13.1, 4.0)]
# Sträucher einzeln im Oberflächenmodell (1 bis 4 m) und im Luftbild: Art, s, t, Breite, Höhe. Arten ANNAHME
STRAEUCHER = [("strauch_b", -25.6, 65.6, 3.0, 2.3), ("strauch_b", -23.2, 67.0, 2.8, 2.4), ("strauch_a", -20.9, 70.2, 2.6, 2.4), ("strauch_b", -20.2, 77.0, 3.0, 2.8), ("strauch_b", -18.8, 81.0, 3.2, 3.0), ("strauch_b", -16.4, 84.2, 3.4, 3.0),
              ("strauch_b", -95.0, 68.6, 2.8, 2.3), ("strauch_b", -92.2, 68.4, 2.6, 2.2), ("strauch_b", -90.6, 47.2, 2.8, 2.1), ("strauch_a", -91.6, 44.6, 2.2, 1.9),
              ("strauch_b", -73.6, 82.4, 2.8, 2.2), ("strauch_a", -71.2, 81.2, 2.6, 2.3), ("strauch_b", -68.8, 82.6, 2.8, 2.4), ("strauch_a", -66.4, 83.6, 2.4, 2.2), ("strauch_b", -72.4, 85.2, 2.6, 2.1),
              ("strauch_b", -86.0, 93.4, 2.4, 1.9), ("strauch_a", -83.4, 94.2, 2.2, 1.8), ("strauch_b", -77.6, 93.8, 2.6, 1.9), ("strauch_b", -74.6, 94.0, 2.4, 1.9), ("strauch_a", -49.2, 94.0, 2.2, 1.6), ("strauch_b", -40.6, 94.2, 2.4, 1.7),
              ("strauch_b", -80.2, 8.6, 2.4, 2.0), ("strauch_a", -78.4, 12.0, 2.0, 1.7)]

# Kanten als Quader: Farbe, y unten, y oben, Dicke, Linienzug. Heller Bordstein am Westrand der südlichen Wiese und Wange der Treppe zum
# Denkmal nach dem Luftbild. Einfassung des Sandkastens als Ring im DGM1, Holz ist ANNAHME
KANTEN = [("hell", -0.12, 0.05, 0.10, [(-56.2, 67.7), (-57.7, 68.2), (-58.7, 69.3), (-59.1, 71.0), (-59.0, 76.0)]),
          ("hell", -0.25, 0.45, 0.35, [(-81.3, 69.6), (-81.3, 71.9)]),
          ("holz", -0.15, 0.22, 0.20, [(-59.9, 15.0), (-57.6, 13.2), (-49.6, 14.0), (-47.1, 17.0), (-48.6, 20.5), (-53.6, 20.7), (-59.1, 18.5), (-59.9, 15.0)])]
# Zwei Schuppen der Kitas als Quader mit flachem Dach: Grundriss nach Luftbild und DOM1, 2,5 m hoch, die Karte kennt sie nicht. Wände ANNAHME
KANTEN += [("hell", -0.25, 2.35, 5.5, [(83.7, 19.4), (87.8, 19.4)]), ("beton", 2.35, 2.50, 5.8, [(83.55, 19.4), (87.95, 19.4)]),
           ("holz", -0.25, 2.35, 3.9, [(147.1, 90.2), (152.0, 90.2)]), ("rot", 2.35, 2.50, 4.3, [(146.9, 90.2), (152.2, 90.2)])]


def blick(ds, dt):
    """Gier, bei der die Vorderseite (-Z) in Straßenkoordinaten nach (ds, dt) zeigt"""
    u, v = ACHSE["G"][1]
    return round(math.atan2(-(ds * u - dt * v), -(ds * v + dt * u)), 3)


def flaechen():
    """[(Name, Belag, Polygon)] und die Rasenflächen"""
    park = Polygon(PARK)
    rondell = Point(*RONDELL[:2]).buffer(RONDELL[2], 24)
    rasen = [Polygon(r).buffer(0) for r in RASEN] + [rondell]
    # Zwischen Rasen und Parkrand bleiben Streifen von wenigen Zentimetern, die gerastert als Flecken erschienen: weg damit
    wege = park.difference(unary_union(rasen + [Polygon(SPIEL_NORD)]).buffer(0.08)).buffer(-0.5).buffer(0.5)
    aus = [("Wege", "compacted", w) for w in getattr(wege, "geoms", [wege]) if w.area > 4]
    aus += [("Spielplatz Nord", "sand", Polygon(SAND_NORD)), ("Spielplatz Nord, Ostteil", "compacted", Polygon(TRITT_NORD)), ("Spielplatz Süd", "sand", Polygon(SAND_SUED))]
    aus.append(("Trampelpfad", "compacted", LineString(PFAD[0]).buffer(PFAD[1] / 2, cap_style=2).intersection(park)))
    aus += [("Kita, " + n, b, Polygon(r)) for n, b, r in KITA_FLAECHEN]
    aus += [("Kita, " + n, b, LineString(l).buffer(w / 2, cap_style=2)) for n, b, w, l in KITA_WEGE]
    return aus, rasen


def ring(linie):
    return [list(ort("G", s, t)) for s, t in list(linie.coords)[:-1]]


def bauen(tiles):
    hoehe = np.fromfile(os.path.join(tiles, KACHEL, "terrain.f32"), "<f4").reshape(2000, 2000)
    y = lambda x, z: round(float(hoehe[int(z - 200), int(x + 3000)]), 2)          # noqa: E731
    # Das Bewuchsbild hat 2 m je Bildpunkt, dafür genügen grobe Umrisse
    fl = [(a, b, p.simplify(0.4)) for a, b, p in flaechen()[0]]
    d = {"rasen": [[list(ort("G", *p)) for p in r] for r in [PARK] + KITA_GARTEN],
         "kahl": [ring(p.exterior) for _, _, p in fl if not len(p.interiors)],
         "wege": [[ring(p.exterior)] + [ring(i) for i in p.interiors] for _, _, p in fl if len(p.interiors)]}
    # Die Gärten reichen um die Häuser herum, in ihnen darf nichts wachsen
    garten = [Polygon(r) for r in KITA_GARTEN]
    for b in json.load(open(os.path.join(tiles, KACHEL, "city.json"), encoding="utf-8"))["buildings"]:
        if len(b["rings"][0]) > 2 and any(g.contains(Polygon([lage("G", *p) for p in b["rings"][0]]).representative_point()) for g in garten):
            d["kahl"].append([[round(w, 2) for w in p] for p in b["rings"][0]])
    d["beet"] = [list(ort("G", *p)) for p in BEET]
    d["baenke"] = [[*ort("G", s, t), blick(RONDELL[0] - s, RONDELL[1] - t) if b == "mitte" else blick(*b)] for s, t, b in BAENKE]
    d["baeume_weg"] = [list(ort("G", *p)) for p in BAEUME_WEG]
    d["baeume_neu"] = [[*ort("G", s, t), y(*ort("G", s, t)), h, r] for s, t, h, r in BAEUME_NEU]
    d["platten"] = [[*ort("G", s, t), blick(-b[1], b[0])] for s, t, b in PLATTEN]
    d["geraete"] = [[m, *ort("G", s, t), blick(*b), k] for m, s, t, b, k in GERAETE]
    d["dreibein"] = [*ort("G", *DREIBEIN), blick(0, 1)]
    d["hecken"] = [{"art": "schnitt", "hoehe": HECKE[0], "breite": HECKE[1], "punkte": [list(ort("G", *p)) for p in h]} for h in HECKEN]
    d["hecken"] += [{"art": "schnitt", "hoehe": KITA_HECKE[0], "breite": KITA_HECKE[1], "punkte": [list(ort("G", *p)) for p in h]} for h in KITA_HECKEN]
    d["straeucher"] = [[m, *ort("G", s, t), b, h] for m, s, t, b, h in STRAEUCHER]
    d["kanten"] = [[f, y0, y1, dick, *ort("G", *a), *ort("G", *b)] for f, y0, y1, dick, pts in KANTEN for a, b in zip(pts, pts[1:])]
    return d


def pruefen(tiles):
    """Nichts steht auf dem Weg, in einer Hecke oder in einem Baum, und alles Verschobene gibt es in der Karte"""
    n = 0
    fl, _ = flaechen()
    wege = unary_union([p for name, _, p in fl if name == "Wege"])
    hecke = unary_union([LineString(h).buffer(HECKE[1] / 2) for h in HECKEN])
    city = json.load(open(os.path.join(tiles, KACHEL, "city.json"), encoding="utf-8"))
    baeume = [t for t in city["trees"]]
    for m, s, t, _, _ in GERAETE:
        p = Point(s, t)
        for was, f in (("Weg", wege), ("Hecke", hecke)):
            if f.distance(p) < 0.6:
                n += 1
                print(m, (s, t), "steht im", was)
    for s, t, _ in BAENKE:
        x, z = ort("G", s, t)
        if not any(f[0] == "bench" and math.dist((x, z), f[1:3]) < 0.5 for f in city["life"]["furniture"]):
            n += 1
            print("Bank fehlt in der Karte", (s, t))
        if hecke.distance(Point(s, t)) < 0.35:
            n += 1
            print("Bank in der Hecke", (s, t), round(hecke.distance(Point(s, t)), 2))
    for s, t in BAEUME_WEG:
        if min(math.dist(ort("G", s, t), b[:2]) for b in baeume) > 0.3:
            n += 1
            print("Baum fehlt in der Karte", (s, t))
    weg = [ort("G", *p) for p in BAEUME_WEG]
    bleibt = [b[:2] for b in baeume if min(math.dist(b[:2], w) for w in weg) > 0.3] + [ort("G", s, t) for s, t, _, _ in BAEUME_NEU]
    for m, s, t in [(g[0], g[1], g[2]) for g in GERAETE] + [("Dreibein", *DREIBEIN), ("Platte", *PLATTEN[0][:2])]:
        ab = min(math.dist(ort("G", s, t), b) for b in bleibt)
        if ab < 1.2:
            n += 1
            print(m, (s, t), "Baum im Abstand", round(ab, 2))
    u, v = ACHSE["G"][1]
    for b in bleibt:
        dx, dz = b[0] - ACHSE["G"][0][0], b[1] - ACHSE["G"][0][1]
        p = Point(dx * u + dz * v, -dx * v + dz * u)
        if wege.contains(p):
            print("Hinweis: Baum auf dem Weg", (round(p.x, 1), round(p.y, 1)), "Abstand zum Rand", round(wege.boundary.distance(p), 1))
    return n


def zeichnen(ziel, luft, s0, t0, k):
    from PIL import Image, ImageDraw
    im = Image.open(luft).convert("RGB")
    r = ImageDraw.Draw(im)
    pt = lambda q: [((s - s0) * k, (t - t0) * k) for s, t in q]          # noqa: E731
    fl, _ = flaechen()
    for name, _, p in fl:
        for q in [p.exterior, *p.interiors]:
            r.line(pt(q.coords), fill=(255, 0, 0) if name == "Wege" else (255, 255, 0), width=2)
    for h in HECKEN + KITA_HECKEN:
        r.line(pt(h), fill=(0, 255, 0), width=round(HECKE[1] * k / 3))
    r.line(pt(BEET + BEET[:1]), fill=(255, 0, 255), width=2)
    for _, _, _, _, q in KANTEN:
        r.line(pt(q), fill=(0, 255, 255), width=2)
    for s, t, b in BAENKE:
        b = (RONDELL[0] - s, RONDELL[1] - t) if b == "mitte" else b
        l = math.hypot(*b)
        r.line(pt([(s, t), (s + 1.5 * b[0] / l, t + 1.5 * b[1] / l)]), fill=(80, 160, 255), width=3)
    for m, s, t, b, _ in GERAETE:
        r.ellipse([*pt([(s - 0.5, t - 0.5)])[0], *pt([(s + 0.5, t + 0.5)])[0]], outline=(255, 128, 0), width=3)
    for _, s, t, b, _ in STRAEUCHER:
        r.ellipse([*pt([(s - b / 2, t - b / 2)])[0], *pt([(s + b / 2, t + b / 2)])[0]], outline=(0, 160, 60), width=2)
    im.save(ziel, quality=88)


if __name__ == "__main__":
    daten = bauen(sys.argv[1])
    with open(os.path.join(ZIEL, "burgk_park_%s.json" % KACHEL), "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join('"%s": %s' % (a, json.dumps(b, ensure_ascii=False, separators=(",", ":"))) for a, b in daten.items()) + "\n}\n")
    fl, rasen = flaechen()
    with open(os.path.join(HIER, "parkflaechen.json"), "w", encoding="utf-8") as f:
        json.dump({"quelle": "OpenStreetMap-Mitwirkende (ODbL); Luftbild der Landeshauptstadt Dresden 2025/26; DGM1 GeoSN (dl-de/by-2.0). Umrisse aus conert.py",
                   "frei": [[list(ort("G", *p)) for p in PARK]],
                   "gruen": [ring(r.exterior) for r in rasen + [Polygon(SPIEL_NORD), Polygon(KITA_RASEN)]],
                   "flaechen": [{"name": "Conertplatz, " + a if not a.startswith("Kita") else a, "belag": b, "ring": ring(p.exterior), "loecher": [ring(i) for i in p.interiors]} for a, b, p in fl]}, f, ensure_ascii=False, indent=None)
        f.write("\n")
    print({a: len(b) for a, b in daten.items()}, "Flächen", [(a, round(p.area)) for a, _, p in fl])
    print("Mängel", pruefen(sys.argv[1]))
    if len(sys.argv) > 2:
        zeichnen(sys.argv[2], sys.argv[3], *map(float, sys.argv[4:7]))
