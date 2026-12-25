"""Gemeinsame Maße des Residenzschlosses: Lage der Bildbänder in den Texturen, Höhen der Geschosse, Grundrisslinien.

Grundriss im Schlossraster: u nach Osten, v nach Süden, Ursprung (480, -235), gegen das Kartennetz um 7,77 Grad gedreht. Aus den
LoD2-Teilen (Geobasis Sachsen) und dem Luftbild abgeleitet. Höhe 0 liegt auf -1,0 m, dem Pflaster der Gassen am Schloss.
"""
import math

LAGE = {"x": 480.0, "z": -235.0, "yaw": -7.77, "y": -1.0}

# ---------- Sgraffito: 16 m Breite auf 4096 Punkte, Bänder als (obere Bildzeile, Höhe in m)
SG_PX, SG_B = 256, 16.0
SG = {}
_y = 0
for _n, _h in (('quader', 3.68), ('og1', 2.9), ('og2', 2.9), ('kassetten', .95), ('triton', 1.3), ('ranke', .8), ('hoch', 2.9)):
    SG[_n] = (_y, _h)
    _y += int(round(_h * SG_PX)) + 16
assert _y <= 4096 + 16, _y

# Inschriften: je Zeile (Text, Länge in m, Buchstabenhöhe)
SCHRIFT_PXM, SCHRIFT_H = 102.4, .95
SCHRIFT = [('ARCHIMARSCHALCVS ET ELECTOR LANDGRAVIVS', 39.4, .52),            # Süd
           ('THVRINGIÆ MARCHIO MISNIÆ BVRGRAVIVS', 33.5, .56),                # West
           ('MAGDEBVRGENSIS', 16.0, .56),                                      # Nord links vom Turm
           ('MAVRITIVS', 15.0, .56),                                           # Nord rechts vom Turm
           ('DEI GRATIA DVX SAXONIÆ SACRI ROMANI IMPERII', 36.5, .56),         # Ost
           ('IOH · GEORG · II · SAX · I · C · EM · DVX · ELECTOR · RESTAVR · CVRAVIT · MDCLXXV', 17.5, .34),
           ('RECONSTRVCTVS EST · MCMLXXXVI · MMXIII', 13.0, .38),
           # Georgenbau: eigene Farben, als Tafel auf die gewünschte Größe gebracht
           ('PROVIDENTIÆ · MEMOR', 7.6, .50), ('1500–1539', 5.2, .66), ('G', .45, .80)]
TAFEL = (1100, 690, 400, 258)                               # Inschrifttafel über dem Jagdtor: x, y, Breite, Höhe im Bild

# ---------- Relief: 8 m auf 2048 Punkte
RE_PX, RE_B = 256, 8.0
RE = {}
_y = 0
for _n, _h in (('putten', 1.0), ('ranke', .6), ('bruest', 1.0), ('kart', 1.6), ('hoch', 2.6)):
    RE[_n] = (_y, _h)
    _y += int(round(_h * RE_PX)) + 24
assert _y <= 2048

# ---------- Malerei der Loggia: (y ab Bildoberkante, Höhe, Feldbreite, Anzahl)
FR_PX, FR_B = 128, 16.0
FR = [(0.0, 3.1, 3.2, 5), (3.1, 3.1, 3.2, 5), (6.2, 1.75, 16.0, 1)]
# unterste Bildzeile für den obersten Umgang, von/bis in Bildpunkten: 90 Punkte je Meter bei 2,5 m Höhe
FR_OBEN = {'zug': (0, 848), 'gold_l': (850, 976), 'gold_r': (978, 1104), 'herme': (1106, 1429)}
MARMOR_BILD = (1432, 796, 2046, 1022)                      # Säulenschaft liegend: Höhe nach rechts, Umfang nach unten, dort nahtlos
