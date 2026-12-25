"""Straßenraum der Burgkstraße und der Grumbacher Straße: Autos, Bäume, Laternen, Schilder, Zäune, Erdstreifen.

  burgk.py <karte/tiles> [korrektur.json]

Schreibt godot/assets/models/loebtau/nord/burgk_<kachel>.json, gelesen von scripts/loebtau_burgk.gd. Die Lage steht hier in
Straßenkoordinaten, so wie sie am Luftbild abgelesen ist: s läuft entlang der Achse, t quer dazu, beides in Metern.
Dazu parkflaechen.json neben diesem Skript: die Vorgärten als Rasen, die Karte führt sie als Pflaster, und das Pflaster der Hauseingänge und
Zufahrten. tools/wegraender.py liest sie von selbst.
Mit korrektur.json (Format von scripts/road_fix.gd, Schlüssel = Kachel) prüft das Skript zusätzlich, dass nichts in der Fahrbahn steht.

Quellen: Luftbild GeoSN 20 cm (Vorfrühling 2024), dl-de/by-2.0; Luftbild der Landeshauptstadt Dresden, Flug 2025/26 (öffentlicher Dienst);
Höhenmodell DOM1 und DGM1 GeoSN; Straßenbaumkataster der Landeshauptstadt; OpenStreetMap-Mitwirkende (ODbL); Fotos auf Wikimedia Commons,
2009 bis 2022, nur angesehen. Was nicht belegt ist, trägt den Vermerk ANNAHME.
"""
import json
import math
import os
import sys

from shapely.geometry import LineString, Point, Polygon, box

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HIER))), "godot", "assets", "models", "loebtau", "nord")
KACHELN = {"408_5656": (-3000, -1800, -1000, 200), "408_5654": (-3000, 200, -1000, 2200)}      # x0, z0, x1, z1

# Straße -> Ursprung und Richtung. B: t positiv nach Westen, G: t positiv nach Süden
ACHSE = {"B": ((-2358.31, 118.92), (0.2230, 0.97482)), "G": ((-2621.9, 403.64), (0.9732, -0.2298))}

# Geparkte Autos: [Straße, t, Gier, Art, "s Farbe ..."]. Gier: Front zeigt nach (-sin, -cos).
# Farbe: w weiß, g grau oder silbern, d dunkelgrau, s schwarz, r rot, b blau; Großbuchstabe = Transporter.
# Am Luftbild abgelesen. Blau ist im Hausschatten nicht von Schwarz zu trennen und steht nur, wo der Wagen im Licht steht.
AUTOS = [
    # Ostseite Burgkstraße: schräg im Winkel von 60 Grad, Front nach Nordosten zum Bord
    ("B", -3.5, -0.822, "16.9g 20.1d 24.1w 35.2w 38.0s 41.3d 44.4r 47.5w 50.6w 57.2r 60.3b 63.1g 66.9w 69.5d 78.8s 82.5g 96.6g 102.0w "
     "127.8d 131.1w 141.3w 144.1s 149.7w 153.3d 156.6w 159.9b 162.6s 166.6d 173.8b 176.9b 182.6w 187.2w 190.0d 196.4s 199.9d 224.3b "
     "229.7d 233.6b 243.0d 249.3s 252.6g 256.1b 261.6s 265.4d 268.4s 275.6d 279.4s 282.5d"),
    ("B", -4.6, 0.2249, "311.0d 324.0g"),
    # Westseite Burgkstraße: längs, Front nach Süden
    ("B", 3.5, -2.917, "26.2g 42.6s 48.5g 54.0r 59.0s 70.3w 78.0d 83.4w 87.8b 94.7d 101.2w 133.1s 142.5d 147.8s 167.8g 186.9W 192.8b "
     "204.4w 227.8g 236.6s 244.4w 249.0g 259.7d 265.6b 271.9s 283.8g 304.0W 311.2g"),
    # Südlich der Hermsdorfer Straße beiderseits längs. Bis s 408 war 2024 noch Baustelle, diese Wagen stammen aus dem Flug 2025/26
    ("B", -3.95, 0.2249, "349.5s 355.7g 360.8r 380.4w 385.0r 428.0W 434.6w 440.3w 445.8b 451.8w 456.6g 462.9s 467.4b 472.0g 489.5w"),
    ("B", 1.4, -2.917, "356.3w 362.0w 367.5s 373.3g 429.0s 436.3r 442.0b 447.7s 453.0g 457.8w 473.6s 479.0g 484.7r"),
    # Bei s 38,8 stand am Flugtag ein Wagen im Bogen der Hofzufahrt, rechts Abbiegende streiften ihn. Er fehlt deshalb hier
    ("G", -3.05, 1.795, "13.1r 19.8w 26.9b 44.7w 83.0s 88.6w 101.0d 106.3r 111.8b 117.3b 128.4s 145.3d 151.4s 163.3b 169.4s 181.0d "),
    ("G", -2.7, 1.795, "216.9g 222.3w 250.9w 261.3w 268.0d 272.8s 291.6g 306.8W"),
    ("G", 2.6, -1.346, "17.5g 26.8d 33.0W 43.0w 79.0w 84.5s 89.4d 97.0w 105.0g 113.0g 129.4w 136.9s 152.2w 158.4r 164.4s 188.1w "),
    ("G", 2.7, -1.346, "223.0g 252.5w 259.3w 269.4g 285.0s 306.9w"),
]
# Abschnitte: Straße, s von, bis, Weg der Karte, Breite von Bord zu Bord, Mitte der Fahrbahn t. Das Spiel vergleicht damit, was road_fix.gd aus dem
# Weg gemacht hat. Passt es nicht, entfallen nur die Autos, Laternen, Markierungen und Erdstreifen dieses Abschnitts, sie stünden sonst falsch.
ABSCHNITTE = [("B", 6, 338, 61321482, 10.4, -0.5), ("B", 338, 508, 4259434, 7.6, -1.3), ("G", 8, 203, 23324295, 7.7, -0.17), ("G", 203, 318, 8348044, 7.5, 0.0)]
# So weit neben der Achse gehören Autos und Laternen der Karte zum Abschnitt und entfallen
RAUM = {"B": (-7.4, 6.4), "G": (-5.8, 5.0)}
LAMPEN_WEG = {"B": (2.5, 7.0), "G": (-7.0, -4.0)}
# Alleebäume: Streifen, in dem sie stehen, und kleinster Abstand der Stammmitte zur Achse. Die Karte setzt einige genau auf den Bord
ALLEE = [("B", 8, 330, 4.0, 7.0, 5.25), ("B", 8, 330, -7.6, -5.0, -6.25)]
# Mitte des Gehwegs hinter dem Bord, links und rechts in Wegrichtung der Karte (nach Norden), sonst gehen die Fußgänger im Baumstreifen
GEHWEG = {61321482: [[61321482, 3.6, 4.0], [61321484, 3.6, 4.0]]}

# Bäume: Hopfenbuchen stehen laut Kataster im südlichen Parkstreifen, die Karte hat sie in den Gehweg gerückt: (s, t alt, t neu)
BAEUME = [("G", 85.3, 4.6, 3.0), ("G", 125.7, 4.9, 3.0), ("G", 153.3, 5.0, 3.0), ("G", 180.9, 5.0, 3.0)]

# Bäume, die der Karte fehlen: (s, t, Höhe, Kronenradius). Kronen im Höhenmodell, Standort nach dem kahlen Geäst im Luftbild. Art unbekannt.
BAEUME_NEU = [("G", 171.3, 7.0, 16.6, 5.8), ("G", 95.6, -8.4, 15.1, 5.0), ("B", 360.3, -8.9, 10.4, 3.8), ("B", 416.3, -9.6, 13.2, 3.4),
              ("B", 425.8, -9.6, 13.1, 3.6), ("B", 435.0, -9.6, 11.9, 3.4), ("B", 444.0, -9.6, 9.8, 2.9), ("B", 484.2, 6.2, 6.6, 2.0), ("G", 291.6, -7.0, 10.3, 3.9)]

# Laternen: vierseitige Laterne auf schlankem Mast (Typ 2), auf Fotos belegt an der Braunsdorfer Straße, vor der Rettungswache und an der
# Emil-Ueberall-Straße. Burgkstraße Nord: Abstand rund 30 m wie in der Karte, Stand im Erdstreifen mittig zwischen zwei Linden (ANNAHME).
# Burgkstraße Süd: s 387,5 und 418 aus dem Schatten im Luftbild, die übrigen im selben Abstand. Grumbacher Straße: s 140,5 nach dem Foto,
# die übrigen im Abstand von 30 m (ANNAHME).
LATERNEN = [("B", s, 5.6, 2) for s in (44.5, 74.2, 100.6, 132.7, 162.0, 191.3, 238.9, 265.2, 290.7)]
LATERNEN += [("B", s, 3.2, 2) for s in (357.0, 387.5, 418.0, 448.5, 479.0)] + [("G", s, -4.75, 2) for s in (21.0, 50.5, 82.0, 110.5, 140.5, 170.5)]

# Schilder und Straßennamen, die auf der verbreiterten Fahrbahn stünden: (Straße, s, t) alt -> (s, t) neu
VERSETZT = [("B", 5.9, 4.1, 6.6, 6.6), ("B", 7.5, -4.2, 8.6, -6.4), ("B", 109.8, 4.1, 107.4, 6.8), ("B", 212.5, 4.1, 208.7, 6.9),
            ("B", 212.7, 4.0, 206.9, 5.4), ("G", 72.5, 5.8, 72.5, 5.3), ("G", 138.0, 6.3, 138.0, 5.3)]

# Unbefestigter Baumstreifen hinter dem Bord, an Einmündungen unterbrochen (Luftbild; Foto Hausnummer 39): [Straße, s0, s1, t0, t1]
ERDE = [("B", 9.5, 104, -7.5, -5.88), ("B", 124, 209, -7.5, -5.88), ("B", 225, 284.7, -7.5, -5.88),
        ("B", 294.7, 329, -7.5, -5.88),      # dazwischen mündet die Straße Altlöbtau (Weg 4890379), Lücke von Bogenanfang zu Bogenanfang
        ("B", 14, 107, 4.88, 6.4), ("B", 124, 206, 4.88, 6.4), ("B", 226, 310.5, 4.88, 6.4)]
# Einfriedungen aus dem Baukasten der Stadtteile: [Haus, Art, Heckenhöhe, Gartentiefe, Straße, [(s, t), ...]]. Der Garten liegt links der
# Laufrichtung. Art: 1 Eisenzaun auf Sockel, 4 Hecke. Lage nach Schattenwurf und Beeten in den Luftbildern. ANNAHME: Bauart und Höhe,
# ausgenommen die Hecke an der Burgkstraße ab s 451 (Foto 2022)
P, N = "DESNATPU1000", "DESNATosm113104903"
ZUEGE = [
    (P + "B4QI", 1, 0.0, 3.9, "G", [(14.5, -6.8), (33.2, -6.8)]),
    (P + "DTxi", 4, 0.9, 4.0, "G", [(82.6, -7.4), (133.4, -7.4)]),
    (P + "F5j3", 1, 0.0, 3.5, "G", [(171.0, -6.8), (191.6, -6.8)]),
    (P + "HhAJ", 1, 0.8, 3.4, "G", [(216.5, -6.8), (230.6, -6.8)]),
    (P + "CgNo", 1, 0.0, 4.3, "G", [(30.4, 5.9), (13.0, 5.9)]),
    (P + "Iezh", 1, 0.0, 4.1, "G", [(61.8, 5.9), (41.6, 5.9)]),
    (P + "Fffu", 1, 0.0, 4.2, "G", [(191.0, 5.9), (169.2, 5.9)]),
    (N + "8", 4, 0.7, 4.4, "G", [(255.4, 5.9), (241.0, 5.9)]),
    (N + "9", 4, 0.7, 4.4, "G", [(278.4, 5.9), (263.8, 5.9)]),
    (P + "Hse4", 4, 1.0, 2.9, "G", [(294.0, -6.5), (302.2, -6.5), (304.1, -7.3), (304.6, -9.7)]),      # Nr. 20, Luftbilder 2009 bis 2018
    (P + "HF8j", 4, 1.2, 3.6, "B", [(348.4, -7.6), (363.6, -7.6)]),
    (P + "DHn9", 4, 1.9, 5.0, "B", [(451.0, -7.6), (473.6, -7.6)]),
]

# Stabzäune ohne Sockel: (Farbe, Höhe, Straße, [(s, t), ...]). Auf Fotos von 2022 belegt: Rettungswache (grau), Südostecke Gohliser Straße
# (hellgrau), Parkplatz an der Stollestraße (grün). Laut OpenStreetMap grüner Metallzaun: Burgkstraße Ost ab s 415. Übrige ANNAHME.
STAB = [
    ("grau", 1.2, "G", [(37.8, -6.8), (69.0, -6.8)]),
    ("grau", 1.4, "G", [(134.2, -7.05), (140.4, -7.05)]),
    ("grau", 1.4, "G", [(148.6, -6.85), (170.4, -6.85)]),
    ("dunkel", 1.4, "G", [(69.9, 6.0), (85.6, 6.0)]),
    ("dunkel", 1.4, "G", [(118.1, 6.1), (140.6, 6.1)]),        # schließt an die Pforte des Kita-Modells an (Foto 2022)
    ("dunkel", 1.4, "G", [(143.6, 6.1), (166.7, 6.1), (166.7, 12.0)]),
    ("hell", 1.25, "G", [(206.2, 12.0), (206.2, 8.1), (208.6, 5.9), (230.8, 5.9)]),
    ("dunkel", 0.9, "B", [(356.8, 5.2), (376.2, 5.2)]),
    ("gruen", 1.2, "B", [(383.6, 5.3), (399.6, 5.3), (402.6, 6.6), (403.7, 8.6), (403.7, 14.5)]),
    ("gruen", 1.3, "B", [(415.0, -7.3), (449.9, -7.6)]),
]
# Zäune der Karte, die dafür entfallen: Dort sind sie nur eine dunkle Fläche mit Löchern
ZAUN_WEG = [("G", 69, 95, 5.5, 6.6), ("G", 119, 168, 5.5, 6.8), ("B", 411, 451, -7.9, -6.9)]

# Mauern und Tafeln: (Farbe, y unten, y oben, Dicke, Straße, (s, t), (s, t)). Betonwand mit Flügeltür und Farbfeld an der Rettungswache nach dem
# Foto von 2022, ohne die Schrift. Niedrige helle Mauern nach dem Luftbild 2025/26: Sie fassen Vorgärten, die laut Geländemodell 0,35 bis 0,6 m über
# dem Gehweg liegen. Die Höhen zählen ab dem Gelände unter der Mauer, das dort schon auf halber Stufe liegt.
KAESTEN = [
    ("beton", -0.2, 1.90, 0.22, "G", (140.6, -7.0), (148.4, -7.0)),
    ("blech", 0.08, 1.78, 0.04, "G", (140.9, -6.88), (142.7, -6.88)),
    ("orange", 0.98, 1.68, 0.03, "G", (143.9, -6.88), (148.0, -6.88)),
    ("hell", -0.2, 0.25, 0.20, "G", (82.4, -6.95), (133.8, -6.95)),
    ("hell", -0.4, 0.35, 0.30, "G", (237.5, -6.55), (255.4, -6.55)),
    ("hell", -0.4, 0.35, 0.30, "G", (257.6, -6.55), (279.0, -6.55)),
    # Einfassung neben der Tiefgaragenzufahrt der Nr. 22, dahinter stehen Tonnen
    ("hell", -0.4, 0.35, 0.30, "G", (282.1, -6.55), (284.1, -6.55)),
    ("hell", -0.3, 0.55, 0.20, "G", (284.0, -6.7), (284.0, -11.4)),
    ("hell", -0.3, 0.45, 0.20, "G", (282.1, -11.5), (284.1, -11.5)),
    # Beet an der Nordseite der Burgkstraße 23: Das Foto von 2013 zeigt eine Steinkante und keinen Zaun
    ("beton", -0.2, 0.05, 0.08, "G", (291.8, 6.05), (304.6, 6.05)),
    ("beton", -0.2, 0.05, 0.08, "G", (304.6, 6.05), (304.6, 10.5)),
]
# Knierohr-Geländer um das Strauchbeet vor der Kita Grumbacher Straße 29, (s, t) je Zug. Lage aus dem Foto 17.6.2.40-040295 von 2022 über Punkte des
# Kita-Modells zurückgerechnet (rund 0,2 m genau). Der Holm läuft je Feld gerade von Pfosten zu Pfosten
for zug in ([(111.5, 5.9), (109.6, 5.9), (107.7, 5.9), (105.8, 5.9), (103.8, 5.9), (101.9, 5.9), (100.0, 5.9), (100.0, 8.1), (98.2, 8.1), (96.4, 8.1), (94.6, 8.1), (92.8, 8.1)],):
    KAESTEN += [("blech", -0.2, 0.45, 0.07, "G", (s - 0.035, t), (s + 0.035, t)) for s, t in zug]
    KAESTEN += [("blech", 0.37, 0.43, 0.05, "G", a, b) for a, b in zip(zug, zug[1:])]
# Vorgärten der Burgkstraße West: Mauer an der Straße und an den Einfahrten entlang (s von, bis, Höhe)
for a, b, h in ((424.6, 434.4, 0.44), (440.6, 459.4, 0.38), (472.2, 489.0, 0.26)):
    KAESTEN += [("hell", -0.4, h, 0.16, "B", (a, 4.85), (b, 4.85)), ("hell", -0.4, h - 0.08, 0.16, "B", (a, 4.93), (a, 8.6)), ("hell", -0.4, h - 0.08, 0.16, "B", (b, 4.93), (b, 8.6))]

# Einzelne Sträucher: (Modell, Straße, s, t, Breite, Höhe). Zwei Koniferen im Vorgarten der Burgkstraße (Luftbild, Höhe nach DOM1),
# Sträucher vor dem Eckhaus Gohliser Straße (Foto 2022)
PFLANZEN = [("strauch_b", "B", 359.6, 6.9, 3.6, 2.2), ("strauch_b", "B", 373.8, 7.6, 4.0, 3.0), ("strauch_a", "G", 209.6, 7.6, 1.7, 1.6),
            ("strauch_b", "G", 214.0, 7.9, 1.5, 1.2), ("strauch_b", "G", 222.5, 7.7, 1.6, 1.3), ("strauch_a", "G", 227.6, 7.8, 1.4, 1.2)]
# Dichte Sträucher vor der Grumbacher Straße 20, die beiden im Osten sind Forsythien (blühen im März gelb)
PFLANZEN += [("strauch_a", "G", 293.6, -8.4, 1.9, 1.7), ("strauch_b", "G", 295.4, -8.6, 1.7, 1.4), ("strauch_a", "G", 297.1, -8.2, 1.8, 1.6),
             ("strauch_b", "G", 298.7, -8.6, 1.6, 1.5), ("strauch_a", "G", 300.2, -8.0, 1.5, 1.6), ("strauch_a", "G", 302.3, -8.1, 1.5, 1.6)]
# Beet an der Nordseite der Burgkstraße 23 (Foto 2013: einzelne Büsche, nach Westen dichter) und Büsche neben der Zufahrt der Nr. 23 (Luftbild 2025/26)
PFLANZEN += [("strauch_b", "G", 302.9, 8.6, 1.3, 1.3), ("strauch_a", "G", 300.2, 7.6, 1.5, 1.2), ("strauch_b", "G", 298.0, 8.0, 1.9, 1.2),
             ("strauch_a", "G", 295.8, 8.3, 1.6, 1.4), ("strauch_b", "G", 293.3, 8.0, 1.7, 1.5),
             ("strauch_b", "G", 284.3, 8.2, 2.0, 1.7), ("strauch_a", "G", 285.4, 10.4, 1.9, 1.9), ("strauch_b", "G", 284.6, 12.6, 1.8, 1.5)]
# Runde Pflanzkübel: (Straße, s, t). Zurzeit keiner belegt. Die beiden dunklen Flecken vor der Hausecke Nr. 20 (s 306,1 und 308,1) sind keine:
# Im Vergleich von zehn Flügen werfen sie auch bei tiefer Sonne keinen Schatten und fehlen 2025, also eher flache Deckel oder Pflanzlöcher
KUEBEL = []

# Mülltonnen: (Straße, s, t, Gier, Farbe des Deckels). Standplätze nach beiden Luftbildern, die an der Hauswand von Burgkstraße 39 nach einem
# Foto von 2012 (Farben dort: schwarz und blau)
TONNEN = [("G", 240.3, 6.6 + 0.72 * i, "gelb") for i in range(4)] + [("B", 262.6 + 0.75 * i, 10.05, ["rest", "papier", "rest"][i]) for i in range(3)]
TONNEN += [("G", 87.0, 7.1, "papier"), ("G", 87.8, 7.1, "papier"), ("G", 88.7, 7.1, "papier"), ("G", 38.0, -8.5, "gelb"), ("G", 236.0, 9.6, "gelb"), ("G", 236.0, 10.4, "gelb")]
TONNEN += [("B", 351.9, 6.5, "gelb"), ("B", 353.1, 6.8, "papier"), ("B", 353.1, 7.6, "papier"), ("B", 461.0, 5.4, "gelb"), ("B", 461.0, 6.2, "gelb"), ("B", 461.0, 8.0, "papier")]
# Tonnen an den Zufahrten der Neubauten 22 und 23, die Farben sind im Luftbild 2025/26 lesbar
TONNEN += [("G", 284.5, -15.2, "papier"), ("G", 284.5, -14.4, "papier"), ("G", 285.1, -11.7, "gelb"), ("G", 285.1, -10.9, "gelb")]
TONNEN += [("G", 286.8, 9.1, "papier"), ("G", 286.8, 9.9, "papier"), ("G", 286.9, 10.7, "gelb"), ("G", 286.8, 11.7, "rest")]

# Tiefgaragenzufahrten der Neubauten: Rampe aus hellem Beton neben dem Haus, zum Garten hin eine Stützmauer, die am Ende im Bogen zum Tor führt.
# "sohle" ist die Höhe der Fahrbahn über t. Nr. 22 steht so im DGM1, das 1-m-Raster macht aus der Mauer aber eine Böschung. Bei Nr. 23 kennt das
# DGM1 die Rampe nicht, die Höhen stammen aus dem DOM1 von 2024.
# "mauern": (Dicke, hinterfüllt, Geländer, [(s, t, Krone), ...]), die Luftseite liegt zur Rampe. Kronen 0,2 bis 0,3 m über dem Garten.
# Die Wand am Haus steht 0,1 m vor der Außenwand des Hausmodells (neuhaus.py). Der Grundriss aus OpenStreetMap liegt bei Nr. 23 rund 1 m weiter östlich.
# "ecke": zusätzliche Punkte der Fahrbahn ohne Mauer.
# ANNAHME: Bauform des Geländers (im DOM1 stehen Punkte rund 1 m über der Krone), Tor in der Rückwand (vom Haus verdeckt).
RAMPEN = [
    {"name": "Nr. 22", "ab": (-1, 11.5),
     "sohle": [(-35.5, 11.13), (-32, 11.13), (-30, 11.22), (-28, 11.33), (-26, 11.53), (-24, 11.75), (-22, 12.03), (-20, 12.31), (-18, 12.60), (-16, 12.90), (-14, 13.16), (-12, 13.42), (-11, 13.47)],
     "mauern": [(0.25, 1, 1, [(281.95, -11.6, 13.85), (282.1, -14, 14.50), (282.25, -17, 14.85), (282.4, -20, 14.95), (282.45, -23, 14.95), (282.55, -26, 14.90), (282.75, -28.6, 14.90)]),
                (0.25, 1, 1, [(282.75, -28.6, 15.85), (282.45, -30.2, 15.85), (281.5, -32.3, 15.90), (280.1, -34.2, 15.95), (278.4, -35.4, 16.00)]),
                (0.25, 1, 1, [(278.4, -35.4, 14.40), (278.4, -28.5, 14.40)]),
                (0.10, 0, 0, [(278.4, -28.5, 14.40), (278.56, -11.5, 13.90)])],
     "ecke": [],
     "tor": (278.4, -33.4, -30.2, 2.30)},
    {"name": "Nr. 23", "ab": (1, 6.6),
     "sohle": [(6, 13.62), (8, 13.53), (9, 13.43), (10, 13.30), (12, 13.02), (14, 12.72), (16, 12.40), (18, 12.06), (20, 11.83), (22, 11.63), (24, 11.52), (27, 11.45)],
     "mauern": [(0.25, 1, 1, [(281.7, 6.6, 13.85), (282.7, 8.4, 14.05), (283.05, 10.2, 14.05), (282.95, 14, 13.95), (282.75, 17, 13.85), (282.4, 20, 13.75), (281.6, 22.2, 13.70), (280.7, 24.0, 13.65), (279.9, 25.6, 13.65),
                              (279.2, 26.6, 13.65), (278.2, 27.2, 13.65)]),
                (0.10, 0, 0, [(278.2, 27.2, 13.80), (278.2, 22, 13.85), (278.2, 18, 13.90), (278.2, 14, 13.93), (278.2, 10.9, 13.95)])],
     "ecke": [(278.3, 6.6)],
     "tor": (278.2, 22.3, 25.5, 2.10)},
]
# Gartenstufe hinter Nr. 22 bis zum Hof der Nr. 20 (DGM1: 1,6 m auf 2 m, im Luftbild 2025/26 die besonnte Mauer): Krone und Boden davor
STUFE = {"mauern": [(0.25, 1, 1, [(282.75, -28.6, 15.85), (290.6, -28.6, 15.85)]), (0.25, 1, 1, [(290.6, -28.6, 15.05), (294.6, -28.6, 15.05)])],
         "unten": [(282.7, 14.6), (284, 14.6), (285, 14.3), (286, 14.0), (287, 13.82), (295, 13.8)]}
HINTER = 1.0         # so weit reicht die abgesenkte Fläche hinter die Mauer: Sonst stünde die Schräge zwischen zwei Rasterpunkten vor ihr
KAHL = 1.5           # so weit darüber hinaus bleibt der Bewuchs weg: Das Bewuchsbild hat 2 m je Punkt, sonst stehen Büschel auf der Fahrbahn
BETON = 0.7          # so weit reicht der Belag unter und hinter die Mauer. Die Wegmaske läuft am Rand weich aus, bei 0,3 m lag Gras am Mauerfuß
SCHNITT = 0.5        # Länge der Stücke mit gleicher Höhe

# Das Geländemodell enthält die Stufen vor der Ladentür der Burgkstraße 23 als Buckel von 0,5 m. Der Belag läuft davor eben durch: (x von, bis), Höhe
BUCKEL = [((-2321.2, -2319.0), 13.64), ((-2319.0, -2317.0), 13.59), ((-2317.0, -2315.2), 13.52)]

# Weiße Markierung als Linienzüge (Straße, [(s, t), ...]): Grenzmarkierung auf beiden Seiten vor dem Zugang zur Schule, eine Zacke je 2 m,
# und die Sperrfläche um jede Hopfenbuche im Parkstreifen. An drei der vier Bäume ist sie im Luftbild 2025/26 lesbar, die vierte liegt im Schatten.
def zickzack(s0, s1, t0, t1):
    n = max(2, round(s1 - s0))
    return [(s0 + (s1 - s0) * i / n, (t0, t1)[i % 2]) for i in range(n + 1)]


STRICHE = [("G", zickzack(61.7, 69.7, -3.85, -2.4)), ("G", zickzack(64.4, 70.2, 1.65, 3.2))]
STRICHE += [("G", [(s - 2.5, 3.6), (s - 2.0, 1.85), (s + 2.0, 1.85), (s + 2.5, 3.6)]) for _, s, _, _ in BAEUME]

# Vorgärten: (Straße, s von, bis, t an der Einfriedung, t an der Hauswand). Zur Hauswand hin reichlich, darunter liegt das Haus. Terrassen,
# Zufahrten und Wege aus den Luftbildern sind ausgespart, der Platz vor der Ecke Nr. 20 ist Pflaster (BELAEGE). Den Garten der Kita ab s 141 führt
# conertplatz/conert.py: Dessen Datei wird vorher gelesen, ein Feld hier löschte den Gartenweg wieder.
VORGAERTEN = [
    ("G", 14.5, 33.2, -6.95, -11.0), ("G", 37.8, 69.0, -6.95, -11.0), ("G", 82.6, 133.6, -7.1, -11.5), ("G", 148.6, 170.4, -7.0, -12.0),
    ("G", 171.0, 191.4, -6.95, -10.6), ("G", 216.6, 230.4, -6.95, -10.6), ("G", 237.8, 250.0, -6.75, -9.9), ("G", 257.9, 274.0, -6.75, -10.7), ("G", 288.4, 304.3, -6.5, -10.2),
    ("G", 13.2, 30.2, 6.05, 10.4), ("G", 41.8, 61.6, 6.05, 10.2), ("G", 70.0, 85.4, 6.15, 10.0), ("G", 94.6, 118.4, 6.15, 10.6), ("G", 120.8, 134.0, 6.2, 11.0),
    ("G", 169.4, 190.8, 6.05, 10.4), ("G", 206.4, 230.6, 6.1, 10.2), ("G", 241.2, 255.2, 6.05, 10.8), ("G", 264.0, 278.2, 6.05, 11.0),
    ("G", 291.8, 304.6, 6.05, 11.0),
    ("B", 356.9, 376.1, 5.3, 9.2), ("B", 424.7, 434.3, 5.0, 8.8), ("B", 440.7, 459.3, 4.8, 8.8), ("B", 472.3, 488.8, 4.8, 8.8),
    ("B", 348.5, 363.5, -7.7, -11.4), ("B", 384.0, 396.0, -7.5, -11.0), ("B", 415.2, 449.6, -7.6, -12.0), ("B", 451.2, 473.4, -7.7, -12.8),
]
# Gärten neben den Tiefgaragenzufahrten und rund um die vier Neubauten, als Vieleck in (s, t) der Grumbacher Straße. Luftbild 2025/26: Zwischen den
# Häusern liegt Rasen mit einem schmalen Weg. Im Hausschatten ist die Grenze nicht lesbar, dort läuft sie gerade weiter
GAERTEN = [
    [(282.9, -28.5), (289.0, -28.5), (289.5, -14.5), (285.6, -11.8), (285.6, -6.3), (284.1, -6.3), (284.1, -11.4), (282.3, -11.4)],
    [(282.9, 6.4), (287.6, 6.4), (287.6, 12), (288.4, 20), (288.6, 30), (280.4, 30), (280.0, 26.4), (281.7, 23), (283.1, 18), (283.3, 9)],
    [(254.0, -31.3), (258.4, -31.3), (258.0, -22), (257.4, -17), (256.2, -9), (255.4, -9), (255.4, -11.2), (253.8, -11.2)],
    [(235.2, -31), (239.4, -31), (239.4, -9.8), (237.8, -9.8), (237.8, -6.8), (235.3, -6.8), (235.0, -20)],
    [(236.0, -38), (258.3, -38), (258.3, -33.3), (236.0, -33.3)],
    [(259.3, -16), (261.5, -16), (261.5, -10.6), (258.2, -6.8), (258.0, -6.8)],
    [(236.0, 6.2), (241.2, 6.2), (241.2, 10.6), (239.3, 10.6), (239.3, 31), (254.0, 31), (254.0, 33), (236.0, 34)],
    [(255.2, 8.5), (256.9, 8.5), (257.6, 14), (257.9, 28), (256.2, 30.5), (255.2, 30.5)],
    [(258.9, 6.2), (264.0, 6.2), (264.0, 10.6), (262.8, 10.6), (262.8, 32), (260.3, 32), (260.3, 20)],
]
# Grünstreifen am Parkplatz der Burgkstraße, in (s, t) der Burgkstraße: Er beginnt am Gehweg und läuft um die Ecke (Luftbild 2025/26)
GAERTEN_B = [
    [(383.0, 5.6), (386.5, 5.1), (395, 4.8), (400.2, 4.9), (402.2, 6.4), (403.2, 8.6), (403.0, 13.6), (401.2, 14.6), (401.6, 8.2), (399, 6.9), (395, 6.7), (388, 6.1)],
]
# Befestigte Flächen, die in der Karte fehlen: Ohne sie liegt dort Kies. Pflaster bis an die Hauswand an beiden Ecken zur Burgkstraße und zwischen
# Hecke und Gehweg, Zufahrten und Hofwege. ANNAHME: Art des Pflasters auf den Hofwegen (im Schatten) und den Zufahrten (grau und glatt)
BELAEGE = [
    ("Platz vor Nr. 20", "sett", [(304.5, -6.1), (304.5, -11.5), (311.6, -13.5), (311.6, -6.1)]),
    ("Streifen vor der Hecke Nr. 20", "sett", [(288.2, -5.9), (288.2, -6.9), (304.6, -6.9), (304.6, -5.9)]),
    ("Platz vor Burgkstraße 23", "sett", [(304.7, 5.9), (311.2, 5.9), (311.2, 13.0), (304.7, 11.5)]),
    ("Zufahrt Nr. 22", "paving_stones", [(278.1, -5.9), (283.9, -5.9), (283.9, -11.5), (277.7, -11.5)]),
    ("Zufahrt Nr. 23", "paving_stones", [(278.6, 5.7), (282.0, 5.7), (282.0, 6.7), (278.6, 6.7)]),
    ("Hofweg Nr. 20", "paving_stones", [(285.7, -5.9), (288.2, -5.9), (288.3, -11.2), (289.4, -12.4), (292.0, -12.4), (295.4, -28.4), (289.1, -28.4), (289.6, -14.5), (285.7, -11.8)]),
    ("Hofweg Burgkstraße 23", "paving_stones", [(287.7, 5.7), (292.0, 5.7), (292.0, 30), (288.7, 30), (288.5, 20), (287.7, 12)]),
    ("Weg zwischen Nr. 22 und 24", "paving_stones", [(255.5, -5.9), (257.9, -5.9), (258.2, -9), (259.3, -16), (261.6, -18), (261.6, -33.2), (239.0, -33.2), (239.0, -31.4),
                                                     (258.5, -31.4), (258.0, -22), (257.4, -17), (256.2, -9), (255.5, -8.9)]),
    ("Terrasse Nr. 24", "paving_stones", [(250.0, -6.8), (255.3, -6.8), (255.3, -11.0), (250.0, -11.0)]),
    ("Terrasse Nr. 22", "paving_stones", [(274.0, -6.8), (278.0, -6.8), (278.0, -11.4), (274.0, -11.4)]),
    ("Weg zwischen Nr. 23 und 25", "paving_stones", [(255.9, 5.8), (258.8, 5.8), (260.2, 20), (260.2, 34), (256.3, 34), (257.9, 28), (257.6, 14), (256.9, 8.5)]),
]
# Westseite der Burgkstraße, in (s, t) der Burgkstraße: Die Karte führt den geschotterten Parkplatz und die Zufahrten zwischen den Häusern als Rasen,
# die geparkten Autos standen deshalb auf einer Wiese (Luftbild 2025/26). Hinter t 19 liegt alles im Hausschatten, dort enden die Zufahrten.
# ANNAHME: Art des Pflasters der Zufahrten (grau und glatt)
BELAEGE_B = [
    ("Parkplatz Burgkstraße", "gravel", [(378.2, 4.6), (381.8, 4.6), (383.0, 5.9), (388, 6.3), (395, 6.9), (399, 7.0), (401.3, 8.5), (401.2, 32), (397, 33.6), (378.8, 33.8), (378.2, 20)]),
    ("Zufahrt bei s 350", "paving_stones", [(347.4, 4.9), (350.0, 4.9), (354.2, 5.4), (354.2, 9.8), (352.4, 9.8), (352.4, 19), (347.2, 19)]),
    ("Zufahrt bei s 422", "paving_stones", [(419.5, 4.8), (424.6, 4.8), (424.6, 9.0), (419.5, 9.0)]),
    ("Weg bei s 436", "paving_stones", [(435.0, 4.7), (437.2, 4.7), (437.2, 9.5), (439.5, 9.5), (439.5, 19), (434.0, 19), (434.0, 9.5), (435.0, 9.5)]),
    ("Zufahrt bei s 465", "paving_stones", [(459.6, 4.6), (471.6, 4.6), (471.6, 8.9), (467.8, 8.9), (467.8, 19), (462.0, 19), (462.0, 9.0), (459.6, 9.0)]),
]
# Burgkstraße Ost an der Grünanlage, in Spielkoordinaten: Südlich der Straße Altlöbtau ist der Gehweg unbefestigt (Luftbild 2025/26, OpenStreetMap:
# compacted). In Wirklichkeit endet das Pflaster bei z 403,4, die Fahrbahn der Karte reicht aber schon bis z 402. Der Belag beginnt deshalb am Bord,
# sonst bliebe ein Pflasterfleck von einem Meter Breite. Die Südkante liegt in Rasterrichtung, sonst zeigt das 1-m-Belagsbild Zacken
BELAEGE_XZ = [
    ("Gehweg an der Grünanlage", "compacted", [(-2292.5, 399.0), (-2281.0, 399.0), (-2280.5, 403.4), (-2279.0, 414.5), (-2277.5, 425.8), (-2276.0, 434.0), (-2286.5, 434.0), (-2289.0, 425.8), (-2292.0, 410.0)]),
    # Südseite der Straße Altlöbtau: Die Gehwegmaske der Karte ist 1 bis 2 m breiter als der eingetragene Weg, der Rest erschien als graue Zacken
    ("Gehweg Altlöbtau Süd", "compacted", [(-2280.32, 400.78), (-2226.21, 388.40), (-2203.00, 382.27), (-2202.11, 386.17), (-2215.57, 390.07), (-2227.00, 393.92), (-2238.52, 397.37), (-2278.93, 406.82)]),
]

FARBEN = {"w": (2, 10, 14, 19, 24), "g": (3, 8, 18, 21, 26), "d": (0, 6, 11, 15), "s": (1, 5, 9, 12, 16, 20, 23), "r": (7, 22), "b": (4, 17, 25)}


def ort(k, s, t):
    (x, z), (u, v) = ACHSE[k]
    return round(x + s * u - t * v, 2), round(z + s * v + t * u, 2)


def lage(k, x, z):
    (a, b), (u, v) = ACHSE[k]
    return (x - a) * u + (z - b) * v, -(x - a) * v + (z - b) * u


def kachel(x, z):
    return next(k for k, (a, b, c, d) in KACHELN.items() if a <= x < c and b <= z < d)


def modellzahl(s, farbe, vorher):
    """Zahl, aus der parked_cars.gd Modell (Rest durch 13) und Lack (Drittel, Rest durch 28) bildet"""
    transporter = farbe.isupper()
    toene = FARBEN[farbe.lower()]
    los = int(s * 10) * 7919 % 1009
    ton = toene[los % len(toene)]
    modell = 12 if transporter else los // 7 % 12
    while not transporter and modell == vorher:      # keine zwei gleichen Wagen hintereinander
        modell = (modell + 5) % 12
    for i in range(1092):
        if i % 13 == modell and i // 3 % 28 == ton and (i % 3 == 0 or not transporter):
            return i, modell
    raise ValueError((s, farbe))


def hoehe(kurve, w):
    """Wert an der Stelle w, linear zwischen den Stützstellen [(w, y), ...]"""
    for (a, ya), (b, yb) in zip(kurve, kurve[1:]):
        if w <= b:
            return ya + (yb - ya) * max(0.0, min(1.0, (w - a) / (b - a)))
    return kurve[-1][1]


def sohle(r):
    """Umriss der Rampe bis zu den Vorderkanten ihrer Mauern"""
    p = [q[:2] for m in r["mauern"] for q in m[3]] + r["ecke"]
    return Polygon([q for i, q in enumerate(p) if i == 0 or q != p[i - 1]])


def scheiben(flaeche, laengs, kurve, k="G"):
    """Fläche in Stücke gleicher Höhe für city["height_caps"]: Ring in Spielkoordinaten, dahinter die größte Höhe"""
    aus = []
    a, b = flaeche.bounds[laengs], flaeche.bounds[laengs + 2]
    n = math.ceil((b - a) / SCHNITT)
    for i in range(n):
        u, o = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        teil = flaeche.intersection(box(-1e3, u, 1e3, o) if laengs else box(u, -1e3, o, 1e3))
        for g in getattr(teil, "geoms", [teil]):
            if g.area > 0.05:
                aus.append([[*ort(k, *q)] for q in g.exterior.coords[:-1]] + [round(hoehe(kurve, (u + o) / 2), 2)])
    return aus


def rampen(d):
    """Mauern, Tore und Geländekappen der Tiefgaragenzufahrten und der Gartenstufe"""
    def mauer(m, luft, fuss):
        dicke, voll, stab, pts = m
        (s0, t0, _), (s1, t1, _) = pts[:2]
        # Die Reihenfolge legt fest, wo die Luftseite liegt: loebtau_burgk.gd nimmt sie links der Laufrichtung (-dz, dx)
        if not luft.contains(Point((s0 + s1) / 2 - (t1 - t0) * 0.02, (t0 + t1) / 2 + (s1 - s0) * 0.02)):
            pts = pts[::-1]
        return [dicke, voll, stab, [w for s, t, y in pts for w in (*ort("G", s, t), round(fuss(s, t) - 0.35, 2), y)]]

    for r in RAMPEN:
        f = sohle(r)
        tief = lambda s, t: hoehe(r["sohle"], t)
        seite, ab = r["ab"]
        halb = box(-1e3, ab, 1e3, 1e3) if seite > 0 else box(-1e3, -1e3, 1e3, -ab)
        weit = f.buffer(HINTER, join_style=2).intersection(halb)
        s, t0, t1, hoch = r["tor"]
        e = d[kachel(*ort("G", s, t0))]
        e["rampen"].append({"name": r["name"], "mauern": [mauer(m, f, tief) for m in r["mauern"]], "flaeche": [ort("G", *q) for q in f.buffer(HINTER + KAHL, join_style=2).exterior.coords[:-1]],
                            "tor": [*ort("G", s, (t0 + t1) / 2), *ACHSE["G"][1], round(abs(t1 - t0), 2), round(tief(s, (t0 + t1) / 2), 2), hoch]})
        e["kappen"] += scheiben(weit, 1, r["sohle"])
    vorn = box(282.7, -28.6, 294.6, -25.6)
    e = d[kachel(*ort("G", 288, -28.6))]
    e["rampen"].append({"name": "Gartenstufe", "mauern": [mauer(m, vorn, lambda s, t: hoehe(STUFE["unten"], s)) for m in STUFE["mauern"]], "flaeche": [], "tor": []})
    # Die Kappe der Rampe gilt weiter: Im Zwickel hinter beiden Mauern zählt die kleinere Höhe
    e["kappen"] += scheiben(box(283.8, -28.6 - HINTER, 294.6, -26.6), 0, STUFE["unten"])
    for (x0, x1), y in BUCKEL:
        d[kachel(x0, 341)]["kappen"].append([[x0, 341.4], [x1, 341.4], [x1, 345.6], [x0, 345.6], y])


def bauen():
    streifen = lambda k, s0, s1, t0, t1: [*ACHSE[k][0], *ACHSE[k][1], s0, s1, t0, t1]
    d = {k: {"abschnitte": [], "baeume_neu": [], "zaun_weg": [streifen(*r) for r in ZAUN_WEG], "zuege": [], "stab": [], "kaesten": [], "pflanzen": [], "kuebel": [], "tonnen": [], "rampen": [], "kappen": []}
         for k in KACHELN}
    grenze = (200.0 - ACHSE["B"][0][1]) / ACHSE["B"][1][1]      # hier schneidet die Kachelgrenze die Achse der Burgkstraße
    for k, s0, s1, weg, breite, mitte in ABSCHNITTE:
        for q in d:
            a, b = (s0, min(s1, grenze)) if q == "408_5656" else (max(s0, grenze) if k == "B" else s0, s1)
            if b - a < 5 or q == "408_5656" and k == "G":
                continue
            e = {"name": {"B": "Burgkstraße", "G": "Grumbacher Straße"}[k] + " s %d bis %d" % (s0, s1), "weg": weg, "breite": breite, "proben": [ort(k, a + (b - a) * f, mitte) for f in (0.12, 0.5, 0.88)],
                 "raum": streifen(k, s0, s1, *RAUM[k]), "laternen_weg": streifen(k, s0, s1, *LAMPEN_WEG[k]), "gehweg": GEHWEG.get(weg, []),
                 "allee": [streifen(*r[:5]) + [r[5]] for r in ALLEE if r[0] == k and s0 <= r[1] < s1], "autos": [], "baeume": [], "laternen": [], "versetzt": [], "erde": [], "striche": []}
            e["_"] = (k, s0, s1)
            d[q]["abschnitte"].append(e)

    def fach(k, s, x, z):
        return next(e for e in d[kachel(x, z)]["abschnitte"] if e["_"][0] == k and e["_"][1] <= s < e["_"][2])
    for k, t, gier, liste in AUTOS:
        m = -1
        for w in liste.split():
            s = float(w[:-1])
            x, z = ort(k, s, t)
            i, m = modellzahl(s, w[-1], m)
            fach(k, s, x, z)["autos"].append([x, z, gier, i])
    for k, s, a, n in BAEUME:
        p = ort(k, s, a)
        fach(k, s, *p)["baeume"].append([*p, *ort(k, s, n)])
    for k, s, t, typ in LATERNEN:
        p = ort(k, s, t)
        fach(k, s, *p)["laternen"].append([*p, typ])
    for k, s, t, s2, t2 in VERSETZT:
        p = ort(k, s, t)
        fach(k, max(s, ABSCHNITTE[0][1]), *p)["versetzt"].append([*p, *ort(k, s2, t2)])
    for k, s0, s1, t0, t1 in ERDE:
        # an der Kachelgrenze teilen, quer zur Straße: Der Überstand von höchstens einem halben Meter liegt auf dem Rand des Nachbarn
        schnitt = (200.0 - ACHSE[k][0][1] - (t0 + t1) / 2 * ACHSE[k][1][0]) / ACHSE[k][1][1] if k == "B" else -1
        teile = [(s0, schnitt), (schnitt, s1)] if s0 < schnitt < s1 else [(s0, s1)]
        for a, b in teile:
            fach(k, (a + b) / 2, *ort(k, (a + b) / 2, (t0 + t1) / 2))["erde"].append([round(w, 3) for w in streifen(k, a, b, t0, t1)] + [int(a == s0), int(b == s1)])
    for k, pts in STRICHE:
        o = [ort(k, *p) for p in pts]
        fach(k, pts[0][0], *o[0])["striche"].append([w for p in o for w in p])
    for k, s, t, h, r in BAEUME_NEU:
        p = ort(k, s, t)
        d[kachel(*p)]["baeume_neu"].append([*p, h, r])
    for gid, art, hecke, tief, k, pts in ZUEGE:
        o = [ort(k, *p) for p in pts]
        d[kachel(*o[0])]["zuege"].append([gid, art, round(hecke * 10), round(tief * 10), [w for p in o for w in p]])
    for farbe, h, k, pts in STAB:
        o = [ort(k, *p) for p in pts]
        d[kachel(*o[0])]["stab"].append([farbe, h, [w for p in o for w in p]])
    for farbe, y0, y1, dick, k, a, b in KAESTEN:
        o = [*ort(k, *a), *ort(k, *b)]
        d[kachel(*o[:2])]["kaesten"].append([farbe, y0, y1, dick, *o])
    for modell, k, s, t, b, h in PFLANZEN:
        p = ort(k, s, t)
        d[kachel(*p)]["pflanzen"].append([modell, *p, b, h])
    for q in KUEBEL:
        p = ort(*q)
        d[kachel(*p)]["kuebel"].append([*p])
    for k, s, t, farbe in TONNEN:
        p = ort(k, s, t)
        u = ACHSE[k][1]
        gier = math.atan2(-u[0], -u[1]) if k == "G" else math.atan2(u[1], -u[0])
        d[kachel(*p)]["tonnen"].append([*p, round(gier, 3), farbe])
    rampen(d)
    for q in d.values():
        for e in q["abschnitte"]:
            del e["_"]
    return d


def pruefen(d, tiles, korrektur):
    """Abstand aller festen Dinge zur berichtigten Fahrbahn und der Autos untereinander"""
    maengel = 0
    for k, q in d.items():
        e = {**q, **{n: [w for a in q["abschnitte"] for w in a[n]] for n in ("autos", "baeume", "laternen", "versetzt")}}
        city = json.load(open(os.path.join(tiles, k, "city.json"), encoding="utf-8"))
        for q in e["baeume"]:
            nah = min(math.dist(q[:2], t[:2]) for t in city["trees"])
            if nah > 0.5:
                maengel += 1
                print(k, "Baum nicht gefunden", q, round(nah, 2))
        for q in e["baeume_neu"]:      # Höhe des Bodens vom nächsten Baum der Karte, das Spiel setzt den Baum danach selbst aufs Gelände
            nah = min(city["trees"], key=lambda t: math.dist(q[:2], t[:2]))
            q.insert(2, nah[2])
            if math.dist(q[:2], nah[:2]) < 4:
                maengel += 1
                print(k, "Baum schon da", q, nah)
        life = [n[:2] for n in city["life"]["names"]] + [n[2:4] for n in city["life"]["signs"]]
        for q in e["versetzt"]:
            nah = min(math.dist(q[:2], p) for p in life)
            if nah > 0.5:
                maengel += 1
                print(k, "Schild nicht gefunden", q, round(nah, 2))
        feste = [("Schild", q[2:4]) for q in e["versetzt"]] + [("Laterne", q[:2]) for q in e["laternen"]] + [("Tonne", q[:2]) for q in e["tonnen"]]
        feste += [("Zaun", z[-1][i:i + 2]) for z in e["zuege"] + e["stab"] for i in range(0, len(z[-1]), 2)]
        feste += [("Mauer", z[i:i + 2]) for z in e["kaesten"] for i in (4, 6)] + [("Baum", q[:2]) for q in e["baeume_neu"]]
        for r in city["roads"]:
            if r.get("kind") in ("track", "footway", "path", "cycleway") or r.get("tunnel"):
                continue
            pts = [p[:2] for p in r["pts"]]
            for name, p in feste:
                for a, b in zip(pts, pts[1:]):
                    l = math.dist(a, b)
                    if l < 0.01:
                        continue
                    f = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l / l))
                    ab = math.dist(p, (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))) - r["width"] / 2
                    grenze = 0.35
                    for v in korrektur.get(k, []):
                        ids = v["id"] if isinstance(v["id"], list) else [v["id"]]
                        if r.get("id") in ids:
                            ab -= 0      # die eigene Straße prüft der Querschnitt unten
                            grenze = -9
                    if ab < grenze:
                        maengel += 1
                        print(k, name, p, "Abstand zur Fahrbahn", r.get("id"), r.get("name"), round(ab, 2))
                        break
        for name, p in feste:
            b, g = lage("B", *p), lage("G", *p)
            if 8 < b[0] < 330 and -5.9 < b[1] < 4.9 or 341 < b[0] < 497 and -5.3 < b[1] < 2.8 or 8 < g[0] < 313 and -4.3 < g[1] < 4.0:
                maengel += 1
                print(k, name, p, "steht in der Fahrbahn", b, g)
        laternen = [q[:2] for q in e["laternen"]]
        for t in city["trees"]:
            for q in laternen:
                if math.dist(t[:2], q) < 2.2:
                    maengel += 1
                    print(k, "Laterne dicht am Baum", q, round(math.dist(t[:2], q), 2))
        autos = e["autos"]
        for i, a in enumerate(autos):
            for b in autos[:i]:
                if math.dist(a[:2], b[:2]) < (4.35 if abs(a[2] + 0.822) > 0.01 else 2.4) and abs(a[2] - b[2]) < 0.01:
                    maengel += 1
                    print(k, "Autos dicht", [round(w, 1) for w in lage("B", *a[:2])], [round(w, 1) for w in lage("G", *a[:2])], round(math.dist(a[:2], b[:2]), 2))
    return maengel


if __name__ == "__main__":
    daten = bauen()
    kor = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else {}
    n = pruefen(daten, sys.argv[1], kor)
    for k, e in daten.items():
        with open(os.path.join(ZIEL, "burgk_%s.json" % k), "w", encoding="utf-8") as f:
            f.write("{\n" + ",\n".join('"%s": %s' % (a, json.dumps(b, ensure_ascii=False, separators=(",", ":"))) for a, b in e.items()) + "\n}\n")
        print(k, {a: len(b) for a, b in e.items()}, "Autos", sum(len(a["autos"]) for a in e["abschnitte"]))
    gruen = [[ort(k, s, t) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))] for k, s0, s1, t0, t1 in VORGAERTEN]
    gruen += [[ort(k, *p) for p in r] for k, l in (("G", GAERTEN), ("B", GAERTEN_B)) for r in l]
    flaechen = [{"name": n, "belag": b, "ring": [ort(k, *p) for p in r]} for k, l in (("G", BELAEGE), ("B", BELAEGE_B)) for n, b, r in l]
    flaechen += [{"name": n, "belag": b, "ring": r} for n, b, r in BELAEGE_XZ]
    flaechen += [{"name": "Rampe " + r["name"], "belag": "concrete", "ring": [ort("G", *p) for p in sohle(r).buffer(BETON, join_style=2).exterior.coords[:-1]]} for r in RAMPEN]
    with open(os.path.join(HIER, "parkflaechen.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps({"quelle": "Luftbilder GeoSN 2024 (dl-de/by-2.0) und Landeshauptstadt Dresden 2025/26, Umrisse gemessen", "gruen": gruen, "flaechen": flaechen}, ensure_ascii=False).replace("]], [[", "]],\n[[").replace("}, {", "},\n{") + "\n")
    print("Vorgärten", len(gruen), "Beläge", len(flaechen))
    print("Mängel", n)
