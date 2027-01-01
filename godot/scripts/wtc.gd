class_name Wtc
extends Node3D
## World Trade Center Dresden (Freiberger Straße Ecke Ammonstraße) mit eigenem Modell, die Häuser der Freiberger Straße bis Löbtau und dort
## die Huschhalle am Dreikaiserhof.
##
## Aufruf in tile.gd neben Moderne.einbauen, vor den Gebäuden: Die ersetzten Häuser der Karte entfallen, jedes Bauteil bringt seine Kollision mit.
## Modelle: tools/blender/wtc, Knoten <teil>_nah, _mittel, _fern und _kollision. Die Fernstufe hat nur einen Werkstoff, also einen Zeichenaufruf je Teil.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/wtc/"
const URSPRUNG := Vector3(-617.83, 0.0, 104.47)       # Nordwestecke des Kammbaus
const DREHUNG := 0.28734                              # Bogenmaß; die Passage läuft um diesen Winkel gegen Süden verdreht
const WEIT := 4500.0

static var enabled := not OS.has_environment("MAP44_OHNE_WTC")      # aus nur für Vergleichsbilder

## nah, mittel: Entfernung zur Mitte des Bauteils, ab der die nächste Stufe gilt. Lange Bauteile brauchen mehr, sonst wechselte ihr nahes Ende sichtbar
const TEILE := [
	{"kachel": Vector2i(410, 5656), "datei": "turm", "nah": 125.0, "mittel": 420.0},
	{"kachel": Vector2i(410, 5656), "datei": "bug", "nah": 120.0, "mittel": 400.0},
	{"kachel": Vector2i(410, 5656), "datei": "kamm1", "nah": 125.0, "mittel": 420.0},
	{"kachel": Vector2i(410, 5656), "datei": "kamm2", "nah": 115.0, "mittel": 400.0},
	{"kachel": Vector2i(410, 5656), "datei": "passage", "nah": 105.0, "mittel": 360.0, "trocken": [AABB(Vector3(-23.4, 0.0, 32.5), Vector3(23.4, 24.0, 119.9))]},
	{"kachel": Vector2i(410, 5654), "datei": "westriegel", "nah": 125.0, "mittel": 420.0},
	{"kachel": Vector2i(410, 5654), "datei": "kamm3", "nah": 120.0, "mittel": 420.0},
	{"kachel": Vector2i(410, 5654), "datei": "sued", "nah": 115.0, "mittel": 420.0},
]
## Häuser der Karte, die das Modell ersetzt. Die Kachelgrenze läuft durch den Bau, deshalb gilt die Liste in beiden Kacheln
const WEG := [
	"DESNATPU1000DWLY", "DESNATPU1000DJYu", "DESNATPU1000GOuk", "DESNATPU1000C704", "DESNATPU1000Dy50", "DESNATPU1000F2Je", "DESNATPU1000ELDt",
	"DESNATPU1000C3iR", "DESNATPU1000FSgm", "DESNATPU1000G2fb", "DESNATPU1000EmWb", "DESNATPU1000GFgi", "DESNATP1cN0000mE", "DESNATP16f0000PD",
	"DESNATP19o0005fl", "DESNATP1gB0001HP",
]

## Neubauten der Freiberger Straße, jeder für sich: Fehlt sein Modell, bleibt das Haus der Karte stehen (tools/blender/wtc/strasse.py)
const STRASSE := [
	{"kachel": Vector2i(408, 5654), "datei": "kontor", "nah": 110.0, "mittel": 380.0, "ort": Vector3(-1090.0, 0.0, 335.0), "dreh": 0.0,
		"weg": ["DESNATPU1000FdON", "DESNATP16f0000Dj"]},
	{"kachel": Vector2i(408, 5654), "datei": "gewerbe_ost", "nah": 100.0, "mittel": 360.0, "ort": Vector3(-1496.0, 0.0, 595.0), "dreh": 0.3549, "weg": []},
	{"kachel": Vector2i(408, 5654), "datei": "gewerbe_west", "nah": 100.0, "mittel": 360.0, "ort": Vector3(-1596.0, 0.0, 633.0), "dreh": 0.3487,
		"weg": ["DESNATP1cN0000jt"]},
	# Huschhalle, Tharandter Straße 1 (tools/blender/wtc/huschhalle.py). y = Boden des Laubengangs, knapp über dem höchsten Punkt des Geländes darunter
	{"kachel": Vector2i(408, 5654), "datei": "huschhalle", "nah": 60.0, "mittel": 190.0, "ort": Vector3(-1836.17, 11.27, 766.84), "dreh": -2.02891,
		"weg": ["DESNATPU1000H42o"],
		"trocken": [AABB(Vector3(-0.7, -0.5, 0.0), Vector3(15.0, 3.7, 2.9)), AABB(Vector3(14.45, -0.5, -0.35), Vector3(3.55, 2.6, 3.4))]},
	# Einzelne Häuser nach Fotos (tools/blender/wtc/haeuser.py). Nr. 59 liegt auf der Kachelgrenze und
	# kommt erst aus FacadeParts.apply, das in tile.gd vor diesem Schritt läuft. Beide Teile (_0, _1) tragen dieselbe gid. Der Eckturm
	# gehört vor die Ecke von Nr. 57, und der Kopfbau ersetzt nur den vorderen Teil des Seniorenheims (siehe _kopf_abtrennen)
	{"kachel": Vector2i(410, 5656), "datei": "elsa", "nah": 75.0, "mittel": 260.0, "ort": Vector3(-652.0, 0.0, 70.0), "dreh": 0.0, "weg": []},
	{"kachel": Vector2i(410, 5656), "datei": "steig", "nah": 45.0, "mittel": 150.0, "ort": Vector3(-589.68, 0.0, 78.98), "dreh": -2.84323, "weg": []},
	{"kachel": Vector2i(410, 5654), "datei": "haus59", "nah": 65.0, "mittel": 230.0, "ort": Vector3(-989.44, 3.66, 243.04), "dreh": -2.69590, "weg": ["DESNATPU1000Dtv8"]},
	{"kachel": Vector2i(410, 5654), "datei": "eck57", "nah": 60.0, "mittel": 220.0, "ort": Vector3(-975.14, 3.40, 236.80), "dreh": -2.73204, "weg": []},
	{"kachel": Vector2i(408, 5654), "datei": "nr89", "nah": 60.0, "mittel": 220.0, "ort": Vector3(-1264.05, 4.72, 489.35), "dreh": -2.33781, "weg": ["DESNATPU1000CZky"]},
]
## Auf dem Orthophoto 2025/26 steht hier Wiese: abgerissene Gewerbebauten an der Nordseite
const ABGERISSEN := ["DESNATPU1000IAz4", "DESNATPU1000HN5l", "DESNATPU1000DMfb"]

## Hier stehen jetzt Bauten oder Belag: Bäume, Laternen, geparkte Autos und Möbel der Karte entfallen. Rechtecke in der Lage des jeweiligen
## Bauwerks, baum = so weit müssen Stämme von der Wand entfernt sein, sonst wächst die Krone durch die Fassade
const RAEUMEN := [
	{"ort": URSPRUNG, "dreh": DREHUNG, "baum": 0.8, "flaeche": [Rect2(-23.4, 39.5, 23.4, 112.5), Rect2(-38.2, 14.0, 14.8, 146.2), Rect2(-50.4, 40.0, 28.8, 27.0),
		Rect2(0.0, 0.0, 68.4, 14.4), Rect2(0.0, 0.0, 14.4, 211.0), Rect2(14.4, 45.8, 40.4, 14.5), Rect2(14.4, 91.7, 40.4, 14.5), Rect2(14.4, 137.7, 109.4, 14.3)]},
	{"ort": Vector3(-1496.0, 0.0, 595.0), "dreh": 0.3549, "baum": 4.5, "flaeche": [Rect2(0.0, -31.5, 76.0, 31.5)]},
	{"ort": Vector3(-1596.0, 0.0, 633.0), "dreh": 0.3487, "baum": 4.0, "flaeche": [Rect2(0.0, -27.6, 81.9, 27.6)]},
	{"ort": Vector3(-1115.0, 0.0, 341.0), "dreh": 0.785, "baum": 2.0, "flaeche": [Rect2(-24.0, 0.0, 76.0, 12.0)]},
	{"ort": Vector3(-1836.17, 0.0, 766.84), "dreh": -2.02891, "baum": 0.0, "flaeche": [Rect2(-0.9, -7.9, 15.3, 11.0), Rect2(14.3, -0.5, 4.2, 4.6)]},
]

## Häuser der Freiberger Straße nach freien Fotos (Schlüssel siehe FacadeVorgaben und BuildingFix.LOOK_GID)
const RUHIG := {"balkon": [], "erker": [], "zwerch": [], "turm": false, "laeden": 0}
const HOEHNE := {"style": 0, "era": 8, "wall": "ece3cb", "trim": "f3eddc", "roof": "#8f3f2c", "gauben": 1}      # Wohnzeile der 1920er am Ebertplatz
const AUSSEHEN := {
	"DESNATPU1000F7lT": {"style": 0, "era": 7, "wall": "cfb27a", "trim": "93503f", "st": 5, "gauben": 0, "verdachung": 1},      # Nr. 87
	"DESNATPU1000CMSd": {"style": 0, "era": 4, "wall": "a4967c", "trim": "b3a68c", "gauben": 0},
	"DESNATPU1000FEwU": {"style": 0, "era": 4, "wall": "b9ab8e", "trim": "b3a68c", "gauben": 0},      # Nr. 89 mit Anbauten
	"DESNATPU1000CI6s": {"style": 6, "era": 6, "wall": "c5844f", "layer": BuildingFix.L_BRICK, "trim": "cdb88e", "st": 4, "gauben": 0, "verdachung": 2,
		"eg": {"wall": "b79c72", "layer": BuildingFix.L_BLOCK}, "balkon": [[270, 0, 1, 2, 1]]},      # Nr. 111: gelbroter Klinker, Sandstein im Erdgeschoss
	"DESNATPU1000Gnl2": {"style": 6, "era": 6, "wall": "c5844f", "layer": BuildingFix.L_BRICK, "trim": "cdb88e", "st": 4, "gauben": 0, "verdachung": 2,
		"eg": {"wall": "b79c72", "layer": BuildingFix.L_BLOCK}},
	"DESNATPU1000IWde": HOEHNE, "DESNATPU1000JXga": HOEHNE, "DESNATPU1000F6Kl": HOEHNE, "DESNATPU1000ES7d": HOEHNE, "DESNATPU1000BDes": HOEHNE,
	"DESNATPU1000HPQT": HOEHNE, "DESNATPU1000HIAJ": HOEHNE, "DESNATPU1000DzUb": HOEHNE,
	"DESNATPU1000EiLa": {"style": 0, "era": 7, "wall": "ead3a0", "trim": "c6a678", "roof": "#8a3b2c", "quader": true, "verdachung": 0},      # Seniorenheim
	"DESNATPU1000Dumz": {"style": 0, "era": 11, "wall": "d3d6d8", "trim": "e4e4e0", "roof": "#8a3f2e", "st": 5, "gauben": 1, "verdachung": 0,
		"eg": {"wall": "c6b48d", "layer": BuildingFix.L_BLOCK}},      # Nr. 57: hellgrauer Putz über Sandstein, der gläserne Eckturm ist ein eigenes Modell
	"DESNATPU1000D7Ec": {"style": 0, "era": 11, "wall": "d3d6d8", "trim": "e4e4e0", "roof": "#8a3f2e", "st": 5, "gauben": 1, "verdachung": 0},
	"DESNATPU1000FxhM": {"style": 0, "era": 4, "wall": "dedbd2", "trim": "cfcabd", "verdachung": 1, "rust": true},      # Nr. 65: weißgrau gequadert
	"DESNATPU1000G2Yj": {"style": 0, "era": 11, "wall": "ead9b4", "trim": "d8c49c"},
	"DESNATPU1000DkcM": {"style": 4, "era": 10, "wall": "c48a5e", "layer": BuildingFix.L_AGG, "trim": "ddd5c4"},      # Nr. 31: Plattenbau mit rötlichen Brüstungen
	"DESNATP19o0005Xl": {"style": 4, "era": 10, "wall": "dedad0", "layer": BuildingFix.L_BRICK, "trim": "56585a", "roof": "#4c4d4e"},      # Flachbau davor
}

## Flächen (shaders/wtc_platte.gdshader): Farbe linear, zweiter Ton, dazu abweichende Parameter. Farben wie FERN in tools/blender/wtc/wandbau.py
const PLATTE := {
	"Sandstein": [Vector3(0.415, 0.316, 0.193), Vector3(0.340, 0.266, 0.172), {"platte": Vector2(0.98, 0.56), "fuge": 0.006, "ton": 0.14, "fleck": 0.13, "korn": 0.06, "rau": 0.88}],
	"Putz": [Vector3(0.560, 0.555, 0.525), Vector3.ZERO, {"fleck": 0.10, "korn": 0.05, "rau": 0.92}],
	"Putzgelb": [Vector3(0.470, 0.290, 0.095), Vector3.ZERO, {"fleck": 0.09, "korn": 0.05, "rau": 0.92}],
	"Beton": [Vector3(0.310, 0.310, 0.300), Vector3(0.285, 0.285, 0.275), {"platte": Vector2(2.2, 1.15), "fuge": 0.008, "ton": 0.08, "fleck": 0.14, "korn": 0.05, "rau": 0.80}],
	"Rahmen": [Vector3(0.045, 0.050, 0.055), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.42, "metall": 0.35}],
	"Lamelle": [Vector3(0.175, 0.180, 0.184), Vector3(0.160, 0.166, 0.170), {"platte": Vector2(60.0, 0.24), "fuge": 0.028, "ton": 0.06, "fleck": 0.05, "korn": 0.0, "rau": 0.50, "metall": 0.25, "licht_kraft": 1.7}],
	"Dachblech": [Vector3(0.290, 0.312, 0.326), Vector3(0.262, 0.284, 0.298), {"platte": Vector2(0.60, 40.0), "fuge": 0.010, "ton": 0.05, "fleck": 0.10, "korn": 0.0, "rau": 0.48, "metall": 0.25}],
	"Kies": [Vector3(0.200, 0.184, 0.158), Vector3.ZERO, {"fleck": 0.30, "korn": 0.30, "rau": 0.98}],
	"Granit": [Vector3(0.158, 0.150, 0.142), Vector3(0.120, 0.115, 0.112), {"platte": Vector2(0.60, 0.60), "fuge": 0.005, "ton": 0.16, "versatz": 0.5, "fleck": 0.12, "korn": 0.10, "rau": 0.62}],
	"Stahl": [Vector3(0.330, 0.345, 0.355), Vector3.ZERO, {"fleck": 0.04, "korn": 0.0, "rau": 0.45, "metall": 0.3}],
	"Gitter": [Vector3(0.110, 0.115, 0.120), Vector3(0.110, 0.115, 0.120), {"platte": Vector2(0.10, 0.10), "fuge": 0.030, "fleck": 0.03, "korn": 0.0, "rau": 0.55, "metall": 0.3, "licht_farbe": Vector3(0.50, 0.66, 1.0), "licht_kraft": 18.0}],
	"Weiss": [Vector3(0.620, 0.620, 0.600), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.50}],
	"Lindgruen": [Vector3(0.420, 0.520, 0.035), Vector3.ZERO, {"fleck": 0.04, "korn": 0.0, "rau": 0.55, "licht_farbe": Vector3(1.0, 0.95, 0.80), "licht_kraft": 1.1}],
	"Schrift": [Vector3(0.018, 0.028, 0.090), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.50}],
	"Rotbraun": [Vector3(0.160, 0.045, 0.030), Vector3.ZERO, {"fleck": 0.06, "korn": 0.0, "rau": 0.60}],
	"Leuchte": [Vector3(0.700, 0.680, 0.620), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.40, "licht_farbe": Vector3(1.0, 0.86, 0.66), "licht_kraft": 3.2}],
	"Wasser": [Vector3(0.022, 0.040, 0.042), Vector3.ZERO, {"fleck": 0.10, "korn": 0.0, "rau": 0.06}],
	"Laub": [Vector3(0.045, 0.075, 0.022), Vector3.ZERO, {"fleck": 0.35, "korn": 0.40, "rau": 0.85}],
	"Paneel": [Vector3(0.500, 0.480, 0.450), Vector3(0.460, 0.440, 0.410), {"platte": Vector2(0.92, 3.5), "fuge": 0.008, "ton": 0.07, "fleck": 0.12, "korn": 0.0, "rau": 0.42, "metall": 0.15}],
	"Gruenblech": [Vector3(0.020, 0.185, 0.140), Vector3.ZERO, {"fleck": 0.08, "korn": 0.0, "rau": 0.45, "metall": 0.15}],
	"Glasstein": [Vector3(0.250, 0.325, 0.305), Vector3(0.340, 0.400, 0.380), {"platte": Vector2(0.24, 0.24), "fuge": 0.018, "ton": 0.30, "fleck": 0.05, "korn": 0.0, "rau": 0.18}],
	"Ziegelorange": [Vector3(0.560, 0.270, 0.105), Vector3(0.500, 0.232, 0.092), {"platte": Vector2(0.30, 0.075), "fuge": 0.004, "ton": 0.20, "versatz": 0.5, "fleck": 0.07, "korn": 0.05, "rau": 0.86}],
	"Hallenblech": [Vector3(0.440, 0.445, 0.440), Vector3(0.425, 0.430, 0.425), {"platte": Vector2(0.25, 60.0), "fuge": 0.030, "fleck": 0.07, "korn": 0.0, "rau": 0.50, "metall": 0.2}],
	"Dachbahn": [Vector3(0.520, 0.520, 0.505), Vector3.ZERO, {"fleck": 0.18, "korn": 0.05, "rau": 0.90}],
	"Gruendach": [Vector3(0.120, 0.075, 0.060), Vector3.ZERO, {"fleck": 0.45, "korn": 0.40, "rau": 0.98}],
	# Huschhalle
	"Schiefer": [Vector3(0.042, 0.044, 0.049), Vector3(0.030, 0.032, 0.036), {"platte": Vector2(0.30, 0.19), "fuge": 0.006, "ton": 0.30, "versatz": 0.5, "fleck": 0.16, "korn": 0.06, "rau": 0.66}],
	"Putzcreme": [Vector3(0.540, 0.390, 0.255), Vector3.ZERO, {"fleck": 0.08, "korn": 0.05, "rau": 0.92, "licht_kraft": 1.5}],
	"Sockelgruen": [Vector3(0.028, 0.140, 0.102), Vector3.ZERO, {"fleck": 0.10, "korn": 0.05, "rau": 0.70, "licht_kraft": 1.5}],
	"Saeulengruen": [Vector3(0.100, 0.285, 0.222), Vector3.ZERO, {"fleck": 0.08, "korn": 0.0, "rau": 0.48, "licht_kraft": 1.5}],
	"Holzbraun": [Vector3(0.058, 0.033, 0.021), Vector3.ZERO, {"fleck": 0.18, "korn": 0.10, "rau": 0.72, "licht_kraft": 1.5}],
	"Tischholz": [Vector3(0.400, 0.245, 0.120), Vector3.ZERO, {"fleck": 0.14, "korn": 0.06, "rau": 0.50, "licht_kraft": 1.5, "naesse": 0.0}],
	"Markisengelb": [Vector3(0.500, 0.275, 0.065), Vector3.ZERO, {"fleck": 0.06, "korn": 0.0, "rau": 0.90, "licht_kraft": 1.5}],
	"Bannergruen": [Vector3(0.012, 0.085, 0.072), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.60}],
	"Tuergruen": [Vector3(0.012, 0.050, 0.040), Vector3.ZERO, {"fleck": 0.10, "korn": 0.0, "rau": 0.50, "licht_kraft": 1.5}],
	"Pfeilerstein": [Vector3(0.345, 0.290, 0.205), Vector3(0.310, 0.260, 0.190), {"platte": Vector2(0.90, 0.62), "fuge": 0.004, "ton": 0.10, "fleck": 0.16, "korn": 0.10, "rau": 0.90, "licht_kraft": 1.5}],
	"Terrazzo": [Vector3(0.205, 0.190, 0.162), Vector3(0.165, 0.153, 0.132), {"platte": Vector2(0.50, 0.50), "fuge": 0.005, "ton": 0.14, "fleck": 0.20, "korn": 0.14, "rau": 0.88, "licht_kraft": 1.5, "naesse": 0.0}],
	"Schildweiss": [Vector3(0.640, 0.650, 0.640), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.30, "licht_farbe": Vector3(0.95, 0.98, 1.0), "licht_kraft": 1.5}],
	"Schildrot": [Vector3(0.400, 0.022, 0.018), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.30, "licht_farbe": Vector3(1.0, 0.9, 0.8), "licht_kraft": 3.4}],
	"Rotglas": [Vector3(0.480, 0.020, 0.014), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.20, "licht_farbe": Vector3(1.0, 0.8, 0.7), "licht_kraft": 5.0}],
	"Speisekarte": [Vector3(0.600, 0.530, 0.330), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.35, "licht_farbe": Vector3(1.0, 0.94, 0.80), "licht_kraft": 1.15}],
	"Markisenweiss": [Vector3(0.480, 0.450, 0.385), Vector3.ZERO, {"fleck": 0.07, "korn": 0.0, "rau": 0.90, "licht_kraft": 1.5}],
	"Gratblech": [Vector3(0.270, 0.275, 0.270), Vector3.ZERO, {"fleck": 0.22, "korn": 0.04, "rau": 0.62}],
	"Waschbeton": [Vector3(0.190, 0.175, 0.155), Vector3.ZERO, {"fleck": 0.16, "korn": 0.42, "rau": 0.96}],
	"Gardine": [Vector3(0.470, 0.440, 0.370), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.95, "licht_kraft": 1.5}],
	"Messing": [Vector3(0.420, 0.270, 0.080), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.30, "metall": 0.6}],
	"Schwarz": [Vector3(0.012, 0.012, 0.013), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.60}],
	# Einzelne Häuser der Freiberger Straße
	"Fenskeputz": [Vector3(0.560, 0.430, 0.265), Vector3.ZERO, {"fleck": 0.10, "korn": 0.05, "rau": 0.92}],
	"Cremeputz": [Vector3(0.590, 0.520, 0.340), Vector3.ZERO, {"fleck": 0.10, "korn": 0.05, "rau": 0.92}],
	"Graubraun": [Vector3(0.235, 0.190, 0.145), Vector3.ZERO, {"fleck": 0.20, "korn": 0.10, "rau": 0.95}],
	"Altputz": [Vector3(0.270, 0.255, 0.225), Vector3.ZERO, {"fleck": 0.18, "korn": 0.12, "rau": 0.95}],
	"Eckputz": [Vector3(0.560, 0.560, 0.540), Vector3.ZERO, {"fleck": 0.08, "korn": 0.04, "rau": 0.90}],
	"Hellgrau": [Vector3(0.480, 0.485, 0.480), Vector3.ZERO, {"fleck": 0.08, "korn": 0.0, "rau": 0.45}],
	"Lisene": [Vector3(0.470, 0.345, 0.245), Vector3.ZERO, {"fleck": 0.10, "korn": 0.05, "rau": 0.90}],
	"Gewaende": [Vector3(0.430, 0.360, 0.255), Vector3(0.390, 0.325, 0.230), {"platte": Vector2(1.10, 0.50), "fuge": 0.003, "ton": 0.08, "fleck": 0.14, "korn": 0.08, "rau": 0.90}],
	"Altstein": [Vector3(0.235, 0.185, 0.130), Vector3.ZERO, {"fleck": 0.22, "korn": 0.12, "rau": 0.92}],
	"Fasche": [Vector3(0.520, 0.480, 0.390), Vector3.ZERO, {"fleck": 0.14, "korn": 0.06, "rau": 0.90}],
	"Rustika": [Vector3(0.105, 0.078, 0.055), Vector3.ZERO, {"fleck": 0.30, "korn": 0.20, "rau": 0.95}],
	"Bruchstein": [Vector3(0.250, 0.190, 0.120), Vector3(0.150, 0.115, 0.078), {"platte": Vector2(0.52, 0.24), "fuge": 0.011, "ton": 0.45, "versatz": 0.37, "fleck": 0.28, "korn": 0.22, "rau": 0.96}],
	"Schornstein": [Vector3(0.160, 0.085, 0.060), Vector3(0.120, 0.064, 0.046), {"platte": Vector2(0.25, 0.077), "fuge": 0.006, "ton": 0.30, "versatz": 0.5, "fleck": 0.20, "korn": 0.10, "rau": 0.94}],
	"Dachziegel": [Vector3(0.300, 0.075, 0.040), Vector3(0.245, 0.060, 0.034), {"platte": Vector2(0.20, 0.34), "fuge": 0.012, "ton": 0.24, "versatz": 0.5, "fleck": 0.14, "korn": 0.05, "rau": 0.84}],
	"Teerpappe": [Vector3(0.050, 0.050, 0.052), Vector3(0.044, 0.044, 0.046), {"platte": Vector2(1.0, 9.0), "fuge": 0.008, "ton": 0.10, "fleck": 0.22, "korn": 0.15, "rau": 0.92}],
	"Zink": [Vector3(0.230, 0.245, 0.255), Vector3.ZERO, {"fleck": 0.14, "korn": 0.0, "rau": 0.50, "metall": 0.3}],
	"Rollladen": [Vector3(0.430, 0.410, 0.360), Vector3(0.410, 0.390, 0.340), {"platte": Vector2(20.0, 0.052), "fuge": 0.006, "ton": 0.03, "fleck": 0.10, "korn": 0.0, "rau": 0.60}],
	"Fensterholz": [Vector3(0.085, 0.030, 0.022), Vector3.ZERO, {"fleck": 0.10, "korn": 0.0, "rau": 0.60}],
	"Torblau": [Vector3(0.040, 0.110, 0.260), Vector3.ZERO, {"fleck": 0.10, "korn": 0.0, "rau": 0.55}],
	"Torrot": [Vector3(0.400, 0.045, 0.035), Vector3.ZERO, {"fleck": 0.10, "korn": 0.0, "rau": 0.55}],
	"Gelaender": [Vector3(0.014, 0.015, 0.017), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.50, "metall": 0.3}],
}

static var _mats := {}
static var _schloss := Mutex.new()


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	if not enabled:
		return
	var hier := Vector2i(tile.e_km, tile.n_km)
	var fertig := 0
	var soll := 0
	for e: Dictionary in TEILE:
		if World.quitting:
			return
		if e["kachel"] != hier:
			continue
		soll += 1
		var modul := bauen(e, noise)
		if modul != null:
			tile._mods.append(modul)
			fertig += 1
	if hier in [Vector2i(410, 5656), Vector2i(410, 5654), Vector2i(408, 5654)]:
		raeumen(tile.city)
		_saeulenbaeume(tile.city)
	var weg: Array = ABGERISSEN.duplicate()
	for e: Dictionary in STRASSE:
		if World.quitting:
			return
		if e["kachel"] == hier:
			var modul := bauen(e, noise)
			if modul != null:
				tile._mods.append(modul)
				weg.append_array(e["weg"])
				if e["datei"] == "huschhalle":
					var gaeste := WtcGaeste.new()
					gaeste.name = "Gaeste"
					modul.add_child(gaeste)
				if e["datei"] == "elsa":
					_kopf_abtrennen(tile.city["buildings"])
	if soll > 0 and fertig == soll:                      # fehlt ein Modell, bleiben die Häuser der Karte stehen
		weg.append_array(WEG)
	tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not String(b.get("gid", "")) in weg)
	for b: Dictionary in tile.city["buildings"]:
		var lk: Dictionary = AUSSEHEN.get(String(b.get("gid", "")), {})
		if lk.is_empty():
			continue
		b["look"] = lk.merged(RUHIG)
		for k: String in ["style", "era", "wall"]:
			b[k] = "#" + String(lk[k]) if k == "wall" else lk[k]


static func _saeulenbaeume(city: Dictionary) -> void:
	## An der Haltestelle vor dem World Trade Center stehen Säulenhainbuchen zwischen Gleis und Fahrbahn. Das Baumkataster nennt nur die Gattung,
	## breite Kronen ragten dort in die Oberleitung und über die Fahrspuren
	var lage := Transform3D(Basis(Vector3.UP, -2.84323), Vector3(-589.68, 0.0, 78.98)).affine_inverse()
	for t: Array in city.get("trees", []):
		var p := lage * Vector3(t[0], 0.0, t[1])
		if t.size() > 6 and p.x > -5.0 and p.x < 60.0 and p.z > -7.0 and p.z < 3.5:
			t[3] = clampf(float(t[3]), 12.5, 15.5)
			t[5] = 1.7
			t[6] = "buche_a"


static func _kopf_abtrennen(haeuser: Array) -> void:
	## Der Kopfbau des Seniorenheims an der Ecke zur Ammonstraße ist ein eigenes Modell. Die Karte kennt nur ein Haus für die ganze Anlage,
	## deshalb wird dessen Umriss an der Fuge geschlossen. Dachflächen, die hinüberreichen, bleiben und ducken sich unter das neue Dach
	const A := Vector2(-658.41, 58.68)
	var quer := Vector2(-0.5967, 0.8024)                 # von der Fuge zum Kopf
	var vorn := func(x: float, z: float) -> bool: return (Vector2(x, z) - A).dot(quer) > -0.3 and x < -639.0
	for b: Dictionary in haeuser:
		if String(b.get("gid", "")) != "DESNATPU1000EiLa":
			continue
		var ring: Array = b["rings"][0]
		var rest := ring.filter(func(q: Array) -> bool:
			var v := Vector2(q[0], q[1])
			return not vorn.call(v.x, v.y) or v.distance_to(Vector2(-657.92, 59.05)) < 0.2 or v.distance_to(Vector2(-641.0, 71.6)) < 0.2)
		if rest.size() == ring.size() or rest.size() < 4:
			return
		b["rings"][0] = rest
		b.erase("_poly")
		var dach: Array = b["roof"]
		var neu: Array = []
		for t in range(0, dach.size() - 8, 9):
			var d := dach.slice(t, t + 9)
			var n := 0
			for k in 3:
				if vorn.call(float(d[k * 3]), float(d[k * 3 + 2])):
					n += 1
					d[k * 3 + 1] = minf(float(d[k * 3 + 1]), 17.0)
			if n < 3:
				neu.append_array(d)
		b["roof"] = neu
		var giebel: Array = b.get("gables", [])
		var bleibt: Array = []
		for t in range(0, giebel.size() - 10, 11):
			var g := giebel.slice(t, t + 11)
			if not (vorn.call(float(g[2]), float(g[4])) and vorn.call(float(g[5]), float(g[7]))):
				bleibt.append_array(g)
		b["gables"] = bleibt
		return


static func raeumen(city: Dictionary) -> void:
	var life: Dictionary = city.get("life", {})
	# Dritte Angabe: Stelle der Ostkoordinate im Eintrag, wie in facade_parts.gd
	for e: Array in [[city, "trees", 0], [city, "lamps", 0], [city, "props", 0], [city, "parked", 0], [life, "furniture", 1], [life, "litter", 1]]:
		var o := int(e[2])
		var baum: bool = e[1] == "trees"
		var lst: Array = (e[0] as Dictionary).get(e[1], [])
		var bleibt := lst.filter(func(q: Array) -> bool:
			for r: Dictionary in RAEUMEN:
				var d: Vector3 = Basis(Vector3.UP, -float(r["dreh"])) * (Vector3(q[o], 0.0, q[o + 1]) - (r["ort"] as Vector3))
				for f: Rect2 in r["flaeche"]:
					if f.grow(float(r["baum"]) if baum else 0.0).has_point(Vector2(d.x, d.z)):
						return false
			return true)
		if bleibt.size() < lst.size():
			(e[0] as Dictionary)[e[1]] = bleibt


static func bauen(e: Dictionary, noise: Texture2D) -> Wtc:
	var pfad: String = DIR + e["datei"] + ".glb"
	var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
	if szene == null:
		push_warning("WTC: %s fehlt, die Häuser der Karte bleiben stehen" % e["datei"])
		return null
	werkstoffe(noise)
	var modul := Wtc.new()
	modul.name = "Wtc" + String(e["datei"]).to_pascal_case()
	modul.transform = Transform3D(Basis(Vector3.UP, float(e.get("dreh", DREHUNG))), e.get("ort", URSPRUNG))
	var root := szene.instantiate()
	modul.setzen(root, float(e["nah"]), float(e["mittel"]))
	for a: AABB in e.get("trocken", []):                 # unter diesen Dächern fällt kein Regen, der Kasten meldet den Raum beim Wetter an
		var t := Node3D.new()
		t.name = "Trocken"
		t.transform = Transform3D(Basis.from_scale(a.size), a.get_center())
		t.add_to_group("trocken")
		modul.add_child(t)
	root.free()
	return modul


func setzen(root: Node, nah: float, mittel: float) -> void:
	var netze := {}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		netze[String(n.name).get_slice("_", 1)] = (n as MeshInstance3D).mesh
	if netze.has("fein"):                               # kleine Schrift, aus größerer Entfernung ohnehin nicht zu lesen
		var f := MeshInstance3D.new()
		f.name = "fein"
		f.mesh = netze["fein"]
		f.visibility_range_end = 20.0
		f.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in f.mesh.get_surface_count():
			f.set_surface_override_material(i, _mats.get(String(f.mesh.surface_get_material(i).resource_name)))
		add_child(f)
	# Gemeinsame Hülle: visibility_range misst ab deren Mitte, so wechseln alle Stufen bei derselben Entfernung
	var huelle: AABB = (netze["nah"] as Mesh).get_aabb().merge((netze["mittel"] as Mesh).get_aabb()).merge((netze["fern"] as Mesh).get_aabb())
	for s: Array in [["nah", 0.0, nah], ["mittel", nah, mittel], ["fern", mittel, WEIT]]:
		var mi := MeshInstance3D.new()
		mi.name = s[0]
		mi.mesh = netze[s[0]]
		mi.custom_aabb = huelle
		mi.visibility_range_begin = s[1]
		mi.visibility_range_end = s[2]
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			var nm := String(m.resource_name) if m != null else ""
			if _mats.has(nm):
				mi.set_surface_override_material(i, _mats[nm])
			else:
				push_warning("WTC: Werkstoff fehlt: %s" % nm)
		add_child(mi)
	var body := StaticBody3D.new()
	body.name = "Koerper"
	body.collision_layer = 1
	body.set_meta("kind", "landmark")
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(Ladetakt.flaechen(netze["kollision"] as Mesh))
	cs.shape = sh
	body.add_child(cs)
	add_child(body)


static func werkstoffe(noise: Texture2D) -> void:
	_schloss.lock()
	if _mats.is_empty():
		var platte: Shader = load("res://shaders/wtc_platte.gdshader")
		for nm: String in PLATTE:
			var m := ShaderMaterial.new()
			m.shader = platte
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("farbe", PLATTE[nm][0])
			m.set_shader_parameter("farbe2", PLATTE[nm][1])
			for k: String in PLATTE[nm][2]:
				m.set_shader_parameter(k, PLATTE[nm][2][k])
			_mats[nm] = m
		var glas: Shader = load("res://shaders/wtc_glas.gdshader")
		for nm: String in ["Bueroglas", "Turmglas", "Gruenglas", "Kneipenglas"]:
			var g := ShaderMaterial.new()
			g.shader = glas
			if nm == "Turmglas":                         # beschichtetes Glas: silbrig blau, spiegelt den Himmel deutlich stärker
				g.set_shader_parameter("vorn", 0.26)
				g.set_shader_parameter("spiegel_ton", Vector3(0.86, 0.96, 1.08))
				g.set_shader_parameter("gegen", 0.10)
			elif nm == "Gruenglas":                      # getöntes Glas des Kontorhauses
				g.set_shader_parameter("vorn", 0.17)
				g.set_shader_parameter("spiegel_ton", Vector3(0.62, 1.0, 0.88))
				g.set_shader_parameter("durch_ton", Vector3(0.40, 0.80, 0.66))
			elif nm == "Kneipenglas":                    # Gastraum der Huschhalle: rotes Licht hinter den Scheiben
				g.set_shader_parameter("durch_ton", Vector3(1.0, 0.34, 0.20))
			Moderne._himmel(g)
			_mats[nm] = g
		var fern := ShaderMaterial.new()
		fern.shader = load("res://shaders/wtc_fern.gdshader")
		Moderne._himmel(fern)
		_mats["Fern"] = fern
		var dach := ShaderMaterial.new()                 # klare Scheiben über der Passage
		dach.shader = load("res://shaders/moderne_glas.gdshader")
		dach.set_shader_parameter("glas_rau", 0.02)
		dach.set_shader_parameter("toenung", 0.16)
		dach.set_shader_parameter("spiegel", 0.62)
		dach.set_shader_parameter("gegen_boden", 2.0)
		Moderne._himmel(dach)
		_mats["Dachglas"] = dach
	_schloss.unlock()
