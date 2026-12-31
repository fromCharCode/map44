class_name Loschwitz
extends Node3D
## Bauten rund um den Körnerplatz, die ein eigenes Modell haben: Schwebebahn und Standseilbahn mit ihren Stationen (Bahnbetrieb: bergbahnen.gd).
##
## Aufruf in tile.gd nach dem Gelände und vor den Gebäuden: Die ersetzten Häuser der Karte entfallen, Bäume, Mauern und Lampen im
## Weg der Bahn auch, und das Gelände wird dort abgesenkt, wo es sonst durch Bahnsteige und Fahrgruben stäche.
## Modelle: tools/blender/loschwitz, Knoten <teil>_nah, <teil>_mittel, <teil>_fern, wahlweise <teil>_weit, und <teil>_kollision.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/loschwitz/"
const DIR_REICK := "res://assets/models/reick/"
const GASOMETER := Vector3(3919.8, 0.0, 2823.0)
const NULL_SB := Vector3(6104.17, 0.0, -279.06)          # Nullpunkt aller Modelle der Schwebebahn
# Wechsel der Stufen, gemessen ab der Mitte der gemeinsamen Hülle
const NAH := 95.0
const MITTEL := 300.0
const FERN := 700.0              # nur Modelle mit der vierten Stufe _weit
const WEIT := 4500.0

const LISTE := [
	{"kachel": Vector2i(416, 5656), "dateien": ["sb_strecke", "sb_tal", "sb_berg"], "ort": NULL_SB, "bahn": "schwebebahn",
		"weg": ["DESNATPU1000Gd7W", "DESNATPU1000CRS4", "DESNATPU1000GMdW"]},
	{"kachel": Vector2i(416, 5656), "dateien": ["ss_strecke", "ss_tal", "ss_berg"], "ort": Vector3(6100.0, 0.0, -570.0), "bahn": "standseilbahn",
		# vom Trakt am Hang nur die Halle, die Anbauten bleiben. Der Anbau neben den Gleisen bekommt den hellen Putz der Hallenwand
		"weg": ["DESNATPU1000DUqd", "DESNATPU1000D6fN", "DESNATPU1000FhTF_2"], "putz": {"DESNATPU1000HpsM": "#d8d5cc"}},
	{"kachel": Vector2i(416, 5656), "dateien": ["pl_marie"], "ort": Vector3(5490.0, 0.0, -160.0), "weg": ["DESNATPU1000HjF3"]},
	{"kachel": Vector2i(416, 5656), "dateien": ["pl_schiller"], "ort": Vector3(5490.0, 0.0, -160.0), "weg": ["DESNATPU1000CJPx", "DESNATPU1000DWxH"]},
	{"kachel": Vector2i(416, 5656), "dateien": ["pl_koerner"], "ort": Vector3(5920.0, 0.0, -291.0), "weg": ["DESNATPU1000GWwK"]},
	{"kachel": Vector2i(416, 5656), "dateien": ["pl_luisenhof"], "ort": Vector3(6185.0, 0.0, -760.0), "weg": ["DESNATPU1000Jagc"]},
	{"kachel": Vector2i(416, 5656), "dateien": ["pl_sanremo"], "ort": Vector3(6250.0, 0.0, -725.0), "weg": ["DESNATPU1000GqHL", "DESNATPU1000DKlh"]},
	{"kachel": Vector2i(414, 5656), "dateien": ["pl_saloppe"], "ort": Vector3(4095.0, 0.0, -1530.0),
		"weg": ["DESNATPU1000B3Sq", "DESNATPU1000ENzN", "DESNATPU1000CiU1", "DESNATP1CX0001hr", "DESNATP1CX0001ht"]},
	# Gasanstalt Reick: großer Gasbehälter von Erlwein und Panometer. "frei": Halbmesser ohne Bäume der Karte (dort stehen Rohrstützen, die das Höhenmodell für Bäume hält)
	{"kachel": Vector2i(414, 5652), "dir": DIR_REICK, "dateien": ["gasometer"], "ort": GASOMETER, "nah": 150.0, "mittel": 450.0, "frei": 32.5, "boden": true,
		"weg": ["DESNATP1aL0000gx", "DESNATP1aL0000h1", "DESNATP1aL0000gv", "DESNATP1aL0000gs", "DESNATP1aL0000gp"]},
	{"kachel": Vector2i(414, 5652), "dir": DIR_REICK, "dateien": ["panometer"], "ort": Vector3(4031.24, 0.0, 2839.92), "nah": 130.0, "mittel": 400.0, "weg": ["DESNATPU1000EFcy"]},
]
# Gelände am großen Gasbehälter, nach DOM1: Rasenböschung [Abstand von der Mitte, Höhe] in zwei Winkelbereichen [von, bis, Auslauf am Anfang, Auslauf am Ende]
# (Grad, 0 = Osten, 90 = Süden) und die Grube im Inneren. Auf der Torseite zwischen den Türmen bei 342 und 54 Grad bleibt das Gelände eben: Der Boden trägt dort
# in den Kartendaten hellen Kies, eine Böschung daraus sah wie eine Schneewehe aus.
const BOESCHUNG := [[32.9, 7.2], [34.0, 7.0], [35.0, 6.6], [37.0, 5.9], [39.0, 5.0], [41.0, 4.2], [43.0, 3.8]]
const BOESCHUNG_VON_BIS := [[57.0, 126.5, 7.0, 4.0], [271.0, 321.0, 4.0, 4.0]]
const GRUBE := [[-17.3, -18.8], [0.2, -13.8], [-0.1, 1.4], [-8.1, 10.3], [-24.8, 4.1]]          # einen Meter weiter als im Modell, der Rand liegt unter dem Innenboden
const GRUBE_HOEHE := 0.8
# Mastleuchten auf Vorplatz und Zuwegung in Reick, die in der Karte fehlen: [x, z, Masthöhe]. Lage aus zwei eingemessenen Fotos und den Zäunen der Karte (etwa 1 bis 2 m genau,
# am Tor 3 m): zwei am Zaun des Parkplatzes, eine an der Einmündung, eine auf dem Rasen, drei am Fußweg zum Panometer, eine rechts vom Tor des großen Behälters
const LEUCHTEN := [[3992.5, 2920.0, 4.0], [3990.4, 2910.3, 4.0], [3995.9, 2900.0, 3.0], [4011.1, 2887.4, 3.0], [4008.8, 2880.5, 3.0], [4023.1, 2877.4, 3.0], [4038.6, 2874.0, 3.0], [3963.4, 2834.5, 4.0]]
const LEUCHTEN_FARBE := Color(1.0, 0.82, 0.55)
# Kartendaten, die ein Modell ersetzt: Treppen und Mauern am ersten Punkt erkannt, Bäume am Standort
const WEG_TREPPEN := [[6302.85, -332.55], [6308.69, -331.05], [6203.12, -795.34], [4049.92, -1546.17]]
const WEG_MAUERN := [[4053.06, -1530.53], [5520.97, -136.01]]          # Sockel der Saloppe, Quermauer im Schillergarten
const WEG_BAEUME := [[6220.5, -315.5]]
# [Standort, neuer Standort, neue Höhe oder null]: Lampe unter dem Wagen, Lampe am Turm
const VERSETZT := [[6084.05, -275.44, 6083.43, -276.70, null], [6303.99, -347.16, 6304.4, -348.7, null]]
const WEG_LATERNEN := [[6297.29, -328.94]]          # stünde mitten auf der Caféterrasse der Bergstation
# Stützmauer am Steinweg: Das Stück unter der Halle bringt das Modell mit [erster Punkt der Karte, erster und letzter Punkt der Lücke]
const MAUER_LUECKE := [[6282.04, -348.28], [6272.04, -338.8], [6275.39, -326.68]]
# Ufermauer am Schillergarten: endet an der Terrasse des Modells [erster Punkt der Karte, neuer letzter Punkt]
const MAUER_KURZ := [[5535.18, -129.92], [5531.07, -135.48]]
# Geländeflächen, die höchstens so hoch sein dürfen: [Umriss, Höhe]
const KAPPEN := [
	[[[6041.06, -238.29], [6047.77, -232.60], [6051.78, -237.33], [6045.07, -243.02]], 3.30],          # Vorhalle und Erdgeschoss
	[[[6035.56, -241.39], [6040.43, -237.25], [6042.44, -239.61], [6037.57, -243.76]], 3.75],          # Gehweg vor der linken Mauer
	[[[6046.83, -231.81], [6051.71, -227.66], [6053.72, -230.03], [6048.84, -234.17]], 3.25],          # Gehweg vor der rechten Mauer
]
const TAL_VORPLATZ := [-69.0, -58.0, -4.9, 5.9, 7.15]          # Bahnweg von bis, quer von bis, Höhe
const WEG_BRUECKEN := ["DESNATPU10004AQ8", "DESNATPU10004DFG"]
const BRUECKEN_FELD := Rect2(6030.0, -625.0, 110.0, 110.0)
const BRUECKEN_HOEHE := [28.42, 32.42]
const DURCHFAHRT := {53128494: 2.6, 762198355: 2.8}          # Veilchenweg (ausgeschildert), 1. Steinweg: lichte Höhe unter den Wagen in Metern
const LICHTRAUM := 5.60          # so tief unter der Schiene liegt das Gelände mindestens
const LICHT_BREIT := 4.6
const HANG_BREIT := 32.0          # so weit neben der Achse bekommt nackter Steilhang Unterholz
const HANG_STEIL := 0.20          # ab dieser Steigung (11 Grad)
const UNTERWUCHS := 3.5           # lichte Höhe unter der Schiene, ab der Sträucher dicht neben den Stützen stehen dürfen
const SCHNEISE := 6.85            # bis hierher neben der Achse bleibt es frei: halbe Bahnbreite 3,85 m und 3 m Abstand zur Krone

# Verwitternde Oberflächen (shaders/landmark_stone.gdshader): Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const STEIN := {
	"Werkstein": [[0.50, 0.415, 0.29], [0.375, 0.303, 0.205], [0.13, 0.112, 0.086], {"quader": Vector2(1.2, 0.5), "fuge": 0.005, "ton": 0.18}],
	"Kruste": [[0.130, 0.120, 0.105], [0.078, 0.073, 0.066], [0.040, 0.038, 0.036], {"fuge": 0.0}],
	"Granit": [[0.40, 0.385, 0.36], [0.30, 0.287, 0.265], [0.15, 0.144, 0.135], {"quader": Vector2(1.0, 0.6), "fuge": 0.006, "ton": 0.2, "schar": 0.0}],
	"Beton": [[0.42, 0.405, 0.375], [0.31, 0.298, 0.275], [0.16, 0.153, 0.142], {"fuge": 0.0, "korn": 0.5}],
	"BetonErl": [[0.455, 0.395, 0.285], [0.355, 0.303, 0.213], [0.155, 0.132, 0.098], {"fuge": 0.0, "korn": 0.6}],          # Gasbehälter Reick: gelblicher Beton, glatte Bänder
	"BetonErlRau": [[0.315, 0.268, 0.192], [0.236, 0.199, 0.142], [0.115, 0.098, 0.074], {"fuge": 0.0, "korn": 1.0, "rau": 0.96}],          # derselbe Beton, rau gestockt
	"SandsteinReick": [[0.60, 0.545, 0.415], [0.50, 0.445, 0.325], [0.25, 0.215, 0.155], {"quader": Vector2(0.95, 0.36), "fuge": 0.006, "ton": 0.24}],          # Panometer: heller Sandstein mit einzelnen dunkleren Quadern
	"DachReick": [[0.265, 0.270, 0.245], [0.200, 0.205, 0.185], [0.115, 0.118, 0.106], {"fuge": 0.0, "korn": 0.12, "rau": 0.62, "metall": 0.15, "neu": 0.0}],
	"Bahnsteig": [[0.235, 0.230, 0.220], [0.175, 0.171, 0.163], [0.100, 0.097, 0.092], {"quader": Vector2(1.5, 1.5), "fuge": 0.006, "korn": 0.8, "ton": 0.10, "neu": 0.0}],
	"Putz": [[0.62, 0.57, 0.46], [0.51, 0.465, 0.37], [0.27, 0.245, 0.20], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzHell": [[0.68, 0.655, 0.60], [0.585, 0.56, 0.505], [0.32, 0.305, 0.275], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"Ziegel": [[0.45, 0.115, 0.050], [0.345, 0.083, 0.038], [0.18, 0.060, 0.036], {"fuge": 0.006, "bosse": 0.010, "quader": Vector2(0.18, 0.155), "ton": 0.28, "rau": 0.87, "neu": 0.0}],
	"Wellblech": [[0.44, 0.455, 0.46], [0.325, 0.340, 0.350], [0.165, 0.174, 0.180], {"fuge": 0.0, "falz": 0.16, "korn": 0.12, "rau": 0.52, "metall": 0.25, "neu": 0.0}],
	"Klinker": [[0.40, 0.125, 0.062], [0.315, 0.088, 0.043], [0.16, 0.058, 0.036], {"fuge": 0.008, "bosse": 0.004, "quader": Vector2(0.25, 0.077), "ton": 0.28, "rau": 0.9, "neu": 0.0}],
	"Schiefer": [[0.115, 0.125, 0.145], [0.080, 0.088, 0.105], [0.045, 0.050, 0.060], {"fuge": 0.008, "bosse": 0.010, "quader": Vector2(0.30, 0.20), "ton": 0.30, "rau": 0.62, "neu": 0.0}],
	"Bettung": [[0.250, 0.235, 0.212], [0.185, 0.173, 0.155], [0.095, 0.089, 0.080], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "rau": 0.97}],
	"Erde": [[0.120, 0.125, 0.055], [0.085, 0.088, 0.040], [0.050, 0.046, 0.026], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "rau": 0.98}],
	"Bretter": [[0.62, 0.59, 0.51], [0.51, 0.48, 0.41], [0.29, 0.27, 0.23], {"fuge": 0.004, "bosse": 0.004, "quader": Vector2(4.0, 0.14), "ton": 0.10, "rau": 0.7, "neu": 0.0}],
	"PutzGelb": [[0.64, 0.405, 0.125], [0.54, 0.330, 0.100], [0.29, 0.185, 0.070], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzCreme": [[0.70, 0.655, 0.52], [0.60, 0.555, 0.43], [0.33, 0.305, 0.245], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzVilla": [[0.68, 0.545, 0.245], [0.58, 0.455, 0.200], [0.32, 0.255, 0.125], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"KlinkerLachs": [[0.50, 0.225, 0.135], [0.41, 0.172, 0.100], [0.21, 0.092, 0.058], {"fuge": 0.008, "bosse": 0.004, "quader": Vector2(0.25, 0.077), "ton": 0.20, "rau": 0.9, "neu": 0.0}],
	"KlinkerHell": [[0.60, 0.545, 0.405], [0.50, 0.450, 0.330], [0.27, 0.245, 0.185], {"fuge": 0.008, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.16, "rau": 0.85, "neu": 0.0}],
	"KlinkerOcker": [[0.47, 0.235, 0.098], [0.375, 0.178, 0.073], [0.19, 0.095, 0.046], {"fuge": 0.008, "bosse": 0.004, "quader": Vector2(0.25, 0.077), "ton": 0.28, "rau": 0.9, "neu": 0.0}],
	"KlinkerGelb": [[0.50, 0.375, 0.205], [0.41, 0.300, 0.160], [0.22, 0.165, 0.095], {"fuge": 0.008, "bosse": 0.003, "quader": Vector2(0.25, 0.077), "ton": 0.22, "rau": 0.9, "neu": 0.0}],
	"WerksteinAlt": [[0.235, 0.185, 0.125], [0.150, 0.118, 0.082], [0.055, 0.048, 0.040], {"quader": Vector2(1.1, 0.45), "fuge": 0.005, "ton": 0.30, "rau": 0.95}],
	"SandsteinNeu": [[0.66, 0.615, 0.505], [0.565, 0.522, 0.420], [0.33, 0.305, 0.245], {"quader": Vector2(1.0, 0.42), "fuge": 0.005, "ton": 0.12}],
	"Kupfer": [[0.255, 0.440, 0.345], [0.180, 0.345, 0.268], [0.085, 0.150, 0.120], {"fuge": 0.0, "korn": 0.12, "rau": 0.68, "neu": 0.0}],
	"Helm": [[0.085, 0.066, 0.058], [0.058, 0.045, 0.040], [0.032, 0.026, 0.024], {"fuge": 0.008, "bosse": 0.008, "quader": Vector2(0.30, 0.20), "ton": 0.25, "rau": 0.7, "neu": 0.0}],
	"Dachbahn": [[0.115, 0.115, 0.112], [0.085, 0.085, 0.083], [0.050, 0.050, 0.049], {"fuge": 0.0, "korn": 0.6, "rau": 0.95, "neu": 0.0}],
	"Biberschwanz": [[0.340, 0.135, 0.070], [0.255, 0.095, 0.050], [0.130, 0.060, 0.040], {"fuge": 0.008, "bosse": 0.010, "quader": Vector2(0.18, 0.155), "ton": 0.30, "rau": 0.88, "neu": 0.0}],
	"Kies": [[0.33, 0.32, 0.30], [0.25, 0.243, 0.225], [0.13, 0.126, 0.116], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "rau": 0.95}],
	"ZinkDach": [[0.40, 0.43, 0.46], [0.30, 0.33, 0.36], [0.17, 0.19, 0.21], {"fuge": 0.0, "korn": 0.12, "rau": 0.5, "metall": 0.35, "neu": 0.0}],
	"Blende": [[0.52, 0.545, 0.545], [0.40, 0.425, 0.425], [0.21, 0.225, 0.225], {"fuge": 0.0, "korn": 0.15, "rau": 0.5, "metall": 0.2, "neu": 0.0}],
}
# Mauerwerk aus roh behauenem Sandstein (MAUER_CODE): Farben linear als [hell, mittel, dunkel, Fuge], dazu Parameter. Maße nach Fotos:
# Talstation der Schwebebahn neun Lagen auf 3,4 m, also 0,38 m, Steine 0,75 bis 1,35 m lang, Fugen kaum sichtbar, Stützmauern der Standseilbahn aus vieleckigem Bruchstein
const MAUER := {
	"Quader": [[0.475, 0.395, 0.285], [0.350, 0.285, 0.200], [0.140, 0.115, 0.085], [0.170, 0.135, 0.095], {"quader": Vector2(0.95, 0.38), "fuge": 0.0045, "ton": 0.26}],
	"Bruchstein": [[0.430, 0.355, 0.245], [0.315, 0.255, 0.170], [0.130, 0.105, 0.075], [0.220, 0.185, 0.140], {"quader": Vector2(0.52, 0.24), "fuge": 0.007, "ton": 0.34}],
	"Bruchwerk": [[0.460, 0.385, 0.262], [0.340, 0.278, 0.185], [0.150, 0.124, 0.092], [0.390, 0.362, 0.305], {"quader": Vector2(0.46, 0.36), "fuge": 0.010, "ton": 0.36, "bruch": 1.0}],
}
const BRUCHWERK := ["ss_tal", "ss_strecke"]          # Modelle, deren Bruchstein vieleckig statt in Lagen gemauert ist
# gestrichener Stahl (shaders/bridge_steel.gdshader)
const STAHL := {"Stahl": Color(0.34, 0.52, 0.44), "StahlHalle": Color(0.17, 0.36, 0.305), "StahlFern": Color(0.28, 0.43, 0.365), "StahlWeit": Color(0.34, 0.52, 0.44),
	"StahlViadukt": Color(0.270, 0.335, 0.325), "StahlDunkel": Color(0.215, 0.260, 0.265)}
# glatte Werkstoffe: [Farbe linear, Rauheit, Metall]
const GLATT := {
	"Schiene": [Color(0.030, 0.029, 0.028), 0.42, 0.6], "Seil": [Color(0.022, 0.021, 0.020), 0.5, 0.4], "Rad": [Color(0.035, 0.035, 0.036), 0.6, 0.3],
	"Zink": [Color(0.36, 0.375, 0.38), 0.45, 0.4], "Eisen": [Color(0.020, 0.020, 0.021), 0.6, 0.2], "Eisengrau": [Color(0.105, 0.112, 0.120), 0.5, 0.3],
	"Kabine": [Color(0.42, 0.45, 0.47), 0.4, 0.3], "Gold": [Color(0.70, 0.40, 0.055), 0.42, 0.25], "Rotholz": [Color(0.20, 0.032, 0.026), 0.5, 0.0], "Braunholz": [Color(0.060, 0.040, 0.030), 0.55, 0.0],
	"Tuer": [Color(0.012, 0.150, 0.100), 0.45, 0.0], "Dunkel": [Color(0.012, 0.012, 0.012), 0.9, 0.0], "Schwarz": [Color(0.012, 0.012, 0.012), 0.6, 0.0], "Gelb": [Color(0.70, 0.46, 0.03), 0.5, 0.0],
	"Creme": [Color(0.66, 0.585, 0.395), 0.28, 0.0], "Rotbraun": [Color(0.085, 0.018, 0.014), 0.32, 0.0], "Grau": [Color(0.31, 0.325, 0.345), 0.42, 0.2], "Laufsteg": [Color(0.075, 0.045, 0.030), 0.85, 0.0],
	"Unterboden": [Color(0.040, 0.040, 0.041), 0.8, 0.0], "Gummi": [Color(0.012, 0.012, 0.013), 0.7, 0.0], "Fuge": [Color(0.045, 0.040, 0.030), 0.8, 0.0],
	"Schwelle": [Color(0.095, 0.082, 0.068), 0.85, 0.0], "WagenGelb": [Color(0.78, 0.50, 0.030), 0.27, 0.0], "WagenWeiss": [Color(0.68, 0.69, 0.69), 0.27, 0.0], "WagenDach": [Color(0.52, 0.55, 0.57), 0.36, 0.1],
	"Ruecklicht": [Color(0.24, 0.012, 0.010), 0.3, 0.0], "Braunrot": [Color(0.160, 0.040, 0.025), 0.5, 0.0], "Fensterbraun": [Color(0.215, 0.092, 0.034), 0.45, 0.0], "Rahmengelb": [Color(0.60, 0.32, 0.09), 0.7, 0.0],
	"Fensterweiss": [Color(0.66, 0.655, 0.625), 0.45, 0.0], "StahlHolz": [Color(0.105, 0.112, 0.122), 0.5, 0.1], "Markise": [Color(0.42, 0.010, 0.022), 0.85, 0.0], "Laub": [Color(0.045, 0.095, 0.025), 0.95, 0.0], "Lochblech": [Color(0.27, 0.285, 0.29), 0.55, 0.35],
	"Rotbraunholz": [Color(0.130, 0.045, 0.030), 0.6, 0.0], "Kassengelb": [Color(0.76, 0.44, 0.030), 0.4, 0.0], "Gruen": [Color(0.018, 0.125, 0.088), 0.42, 0.0],
}
# Flächen im Wagen und Zifferblätter: nachts vom Deckenlicht aufgehellt [Farbe linear, Leuchtanteil bei Nacht]
const INNEN := {
	"Holz": [Color(0.36, 0.175, 0.062), 0.55], "Polster": [Color(0.23, 0.070, 0.080), 0.5], "Bodenbelag": [Color(0.060, 0.060, 0.062), 0.45], "Decke": [Color(0.60, 0.565, 0.47), 1.0],
	"Zifferblatt": [Color(0.66, 0.655, 0.62), 0.9], "Leuchte": [Color(0.62, 0.55, 0.42), 3.5], "Strassenlampe": [Color(0.62, 0.55, 0.42), 3.5], "Lampe": [Color(0.62, 0.60, 0.55), 1.2],
	"HolzHell": [Color(0.42, 0.25, 0.11), 0.55], "PolsterRot": [Color(0.24, 0.012, 0.025), 0.5], "S_Leuchte": [Color(0.62, 0.58, 0.48), 3.5], "T_Leuchte": [Color(0.70, 0.64, 0.50), 3.0],
}
const INNEN_CODE := """shader_type spatial;
global uniform float night;
uniform vec3 farbe;
uniform float licht;
uniform float immer = 0.0;          // Tunnelleuchten brennen auch am Tag
uniform float dauer = 0.0;          // Straßenlampe: die ganze Nacht, auch nach Betriebsschluss
instance uniform float betrieb = 1.0;
void fragment() {
	ALBEDO = farbe * mix(1.0, COLOR.r, 0.6);
	ROUGHNESS = 0.6;
	EMISSION = farbe * vec3(1.0, 0.80, 0.55) * licht * max(night, immer) * max(betrieb, dauer);
}
"""
# Fensterscheiben ohne sichtbaren Raum dahinter. COLOR.b entscheidet, ob nachts Licht brennt
const GLAS_CODE := """shader_type spatial;
global uniform float night;
global uniform float lit_frac;
uniform float immer = 0.0;
instance uniform float betrieb = 1.0;
uniform vec3 grund = vec3(0.020, 0.024, 0.027);          // was hinter der Scheibe zu sehen ist: dunkler Raum oder helle Gardine
uniform float rau = 0.07;
uniform float mehr = 0.05;          // Zuschlag zum Anteil beleuchteter Fenster der Stadt
void fragment() {
	ALBEDO = grund;
	ROUGHNESS = rau;
	SPECULAR = 0.6;
	// Leuchtdichten wie in facade.gdshader (Wohnräume 0,08 bis 0,3); die Fernstufe zeigt den Mittelwert aller Fenster
	float h = fract(COLOR.b * 191.37);
	float anteil = min(lit_frac + mehr, max(0.33, mehr));
	float an = mix(step(COLOR.b, anteil), anteil, immer) * betrieb;
	EMISSION = mix(vec3(1.0, 0.66, 0.36), vec3(1.0, 0.80, 0.56), h) * night * an * mix(0.06, 0.24, mix(h * h, 0.33, immer));
}
"""
# Geländer: Stäbe werden nie schmaler als gut ein Bildpunkt gezeichnet und dafür durchscheinend, sonst zerfallen sie ab 40 m in Striche.
# COLOR.a trägt den Halbmesser (1 = 5 cm). Schatten rechnen mit der wahren Dicke
const DUENN_CODE := """shader_type spatial;
render_mode blend_mix, depth_prepass_alpha;
uniform vec3 farbe;
varying float deck;
void vertex() {
	deck = 1.0;
	if (PROJECTION_MATRIX[3][3] < 0.5) {
		float r = max(COLOR.a * 0.05, 0.002);
		float punkt = 2.0 * length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz) / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
		float b = max(r, 0.65 * punkt);
		VERTEX += NORMAL * (b - r);
		deck = r / b;
	}
}
void fragment() {
	ALBEDO = farbe;
	ROUGHNESS = 0.5;
	METALLIC = 0.1;
	ALPHA = deck > 0.97 ? 1.0 : max(deck, 0.10);
}
"""
# Mauerwerk: UV in Metern (v nach oben), COLOR.r Umgebungsverdeckung, COLOR.g Fugen an/aus, COLOR.b Alter. Jeder Stein bekommt einen eigenen
# Ausschnitt der Steinoberfläche. bruch = 1: vieleckige Steine aus einem Voronoi-Netz mit echtem Kantenabstand (wie eb_rubble.gdshader)
const MAUER_CODE := """shader_type spatial;
render_mode cull_disabled;
global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float kachel = 2.0;
uniform vec3 c_hell;
uniform vec3 c_mittel;
uniform vec3 c_dunkel;
uniform vec3 c_fuge;
uniform vec2 quader = vec2(0.8, 0.31);        // mittlere Steinlänge und Lagenhöhe in Metern
uniform float fuge = 0.005;                   // halbe Fugenbreite
uniform float ton = 0.3;
uniform float bruch = 0.0;
varying vec3 wpos;
varying vec3 wnorm;
vec2 hash22(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}
float stoss(float i, float row) {             // Lage der Stoßfuge i in ihrer Schicht
	return i + (hash22(vec2(i, row)).x - 0.5) * 0.55;
}
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 n = normalize(wnorm);
	if (!FRONT_FACING) {
		n = -n;
	}
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec3 wdx = dFdx(wpos);
	vec3 wdy = dFdy(wpos);
	float px = max(max(length(dx), length(dy)), 1e-4);
	float ao = COLOR.r;
	float mit = COLOR.g;
	vec2 id;
	float e;                                    // Abstand zur nächsten Fugenmitte
	vec2 en;                                    // Richtung dorthin
	if (bruch > 0.5) {
		vec2 p = UV / quader;
		vec2 ip = floor(p);
		vec2 fp = p - ip;
		vec2 mr = vec2(0.0);
		vec2 mg = vec2(0.0);
		float md = 8.0;
		for (int j = -1; j <= 1; j++) {
			for (int i = -1; i <= 1; i++) {
				vec2 g = vec2(float(i), float(j));
				vec2 r = g + 0.5 + (hash22(ip + g) - 0.5) * 0.80 - fp;
				if (dot(r, r) < md) {
					md = dot(r, r);
					mr = r;
					mg = g;
				}
			}
		}
		e = 8.0;
		for (int j = -2; j <= 2; j++) {
			for (int i = -2; i <= 2; i++) {
				vec2 g = mg + vec2(float(i), float(j));
				vec2 r = g + 0.5 + (hash22(ip + g) - 0.5) * 0.80 - fp;
				vec2 df = r - mr;
				if (dot(df, df) > 1e-5) {
					float d = dot(0.5 * (mr + r), normalize(df));
					if (d < e) {
						e = d;
						en = normalize(df);
					}
				}
			}
		}
		e *= min(quader.x, quader.y);
		id = ip + mg;
	} else {
		// vier wechselnde Lagenhöhen, Steinlängen gestreut
		vec4 kante = vec4(0.94, 2.06, 2.90, 4.0) * quader.y;
		float gr = floor(UV.y / kante.w);
		float y = UV.y - gr * kante.w;
		float k = y < kante.x ? 0.0 : (y < kante.y ? 1.0 : (y < kante.z ? 2.0 : 3.0));
		float u = k < 0.5 ? 0.0 : (k < 1.5 ? kante.x : (k < 2.5 ? kante.y : kante.z));
		float o = k < 0.5 ? kante.x : (k < 1.5 ? kante.y : (k < 2.5 ? kante.z : kante.w));
		float row = gr * 4.0 + k;
		float xs = UV.x / quader.x + hash22(vec2(row, 3.7)).x * 13.0;
		float i = floor(xs);
		i += xs < stoss(i, row) ? -1.0 : (xs > stoss(i + 1.0, row) ? 1.0 : 0.0);
		float l = (xs - stoss(i, row)) * quader.x;
		float r = (stoss(i + 1.0, row) - xs) * quader.x;
		e = min(min(l, r), min(y - u, o - y));
		en = e == l ? vec2(-1.0, 0.0) : (e == r ? vec2(1.0, 0.0) : (e == y - u ? vec2(0.0, -1.0) : vec2(0.0, 1.0)));
		id = vec2(i, row);
	}
	vec2 h = hash22(id + 7.3);
	vec2 h2 = hash22(id + 31.7);
	float sicht = 1.0 - smoothstep(0.25, 0.8, px / quader.y);          // aus der Ferne der Mittelwert der Steine
	// Fuge: schmaler als ein Bildpunkt wird sie blasser statt zu flimmern
	float b = max(fuge, px * 0.7);
	float linie = (1.0 - smoothstep(b * 0.6, b * 1.4, e)) * fuge / b * mit;
	// Oberfläche: je Stein ein anderer Ausschnitt, beim Bruchstein auch gedreht
	float a = bruch * h2.x * 6.2832;
	mat2 rot = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	vec2 tuv = rot * UV / kachel + (mit > 0.5 ? h * 5.0 : vec2(0.0));
	vec2 tdx = rot * dx / kachel;
	vec2 tdy = rot * dy / kachel;
	vec3 face = textureGrad(face_albedo, tuv, tdx, tdy).rgb / vec3(0.63, 0.352, 0.171);
	vec2 fn = transpose(rot) * (textureGrad(face_normal, tuv, tdx, tdy).xy * 2.0 - 1.0);
	float grob = textureGrad(face_rough, tuv, tdx, tdy).r;
	float korn = dot(face, vec3(0.3, 0.45, 0.25));
	// Verwitterung in Weltlage: Wolken, Flecken, Ablauffahnen
	vec3 w = vec3(-n.z, 0.0, n.x);
	bool wand = abs(n.y) < 0.72;
	vec2 p0 = wand ? vec2(dot(wpos, normalize(w + vec3(1e-4, 0.0, 0.0))), wpos.y) : wpos.xz;
	float g1 = textureGrad(noise_tex, p0 * vec2(0.021, 0.026) + 0.13, wdx.xy * 0.026, wdy.xy * 0.026).r;
	float g2 = textureGrad(noise_tex, p0 * 0.11 + 0.37, wdx.xy * 0.11, wdy.xy * 0.11).r;
	float fahne = textureGrad(noise_tex, p0 * vec2(0.19, 0.012) + 0.21, wdx.xy * 0.1, wdy.xy * 0.1).r;
	float pat = COLOR.b - 0.26 + (g1 - 0.5) * 0.95 + (g2 - 0.5) * 0.55 + (mix(0.5, h.x, sicht) - 0.5) * ton * 2.0 + (1.0 - korn) * 0.22;
	pat += (wand ? smoothstep(0.50, 0.72, fahne) * 0.26 : 0.0) + smoothstep(0.2, 0.8, n.y) * 0.22 - (1.0 - ao) * 0.18;
	pat = clamp(pat, 0.0, 1.0);
	vec3 col = pat < 0.5 ? mix(c_hell, c_mittel, pat * 2.0) : mix(c_mittel, c_dunkel, pat * 2.0 - 1.0);
	// einzelne Steine gelb, rötlich oder grau
	vec3 stich = h.y > 0.80 ? vec3(1.10, 0.94, 0.70) : (h.y > 0.62 ? vec3(1.06, 0.95, 0.88) : (h.y < 0.20 ? vec3(0.92, 0.97, 1.02) : vec3(1.0)));
	col *= mix(vec3(1.0), stich, sicht * mit);
	col *= mix(0.62, 1.38, clamp(korn * 0.5, 0.0, 1.0));
	col = mix(col, mix(c_fuge, c_dunkel, pat * 0.75), linie);
	col *= mix(0.72, 1.0, smoothstep(0.05, 0.75, ao));
	ALBEDO = col * mix(1.0, 0.70, wetness);
	ROUGHNESS = clamp(mix(0.82, 0.98, grob) * mix(1.0, 0.62, wetness), 0.12, 1.0);
	SPECULAR = 0.35;
	AO = mix(1.0, ao, 0.65);
	AO_LIGHT_AFFECT = 0.12;
	// Relief: Oberfläche und leichte Wölbung zur Fuge hin (roh behauene Ansicht). Richtungen von u und v aus den Bildschirmableitungen
	float rund = (1.0 - smoothstep(fuge, fuge + 0.045, e)) * mit * clamp(0.02 / px, 0.0, 1.0);
	vec2 hang = fn * 1.15 + en * rund * 0.38;
	vec3 cx = cross(wdy, n);
	vec3 cy = cross(n, wdx);
	vec3 tu = cx * dx.x + cy * dy.x;
	vec3 tv = cx * dx.y + cy * dy.y;
	float im = inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-20));
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + (tu * hang.x + tv * hang.y) * im), 0.0)).xyz);
}
"""
# Gitterrost: Stäbe quer zur Bahn (UV.x = Bahnweg in Metern), in der Ferne ihr Mittelwert
const ROST_CODE := """shader_type spatial;
void fragment() {
	float fern = smoothstep(0.25, 0.7, fwidth(UV.x) / 0.045);
	float stab = smoothstep(0.30, 0.55, abs(fract(UV.x / 0.045) - 0.5) * 2.0);
	float quer = smoothstep(0.86, 0.95, abs(fract(UV.y / 0.30) - 0.5) * 2.0);
	float g = mix(max(stab, quer), 0.62, fern);
	ALBEDO = mix(vec3(0.018, 0.021, 0.020), vec3(0.250, 0.262, 0.262), g) * mix(0.6, 1.0, COLOR.r);
	METALLIC = 0.35 * g;
	ROUGHNESS = 0.62;
}
"""

static var _mats := {}
static var _schloss := Mutex.new()

var _gelaende: Terrain
var _kachel: Tile                # nur bis zum Einhängen, für die Lichtköpfe der Mastleuchten
var _koepfe := PackedVector3Array()
var _leuchtend := {}             # Datei -> Netze mit Licht im Betrieb
var _bahnen: Array[Bergbahnen] = []
# Daten der Bahn, die gerade eingebaut wird (_waehle)
var _plan := {}
var _achse := PackedVector3Array()
var _t0 := 0.0
var _sockel: Array = []          # Fundamente am Hang: [Bahnweg, quer, halbe Breite, halbe Länge, Oberkante]
var _klassen: Image              # Klassen der Grundfläche (tools/grundflaechen.py), nur während des Einbaus
var _mauer := {}                 # Stützmauer am Veilchenweg: Linie, Kronenhöhen, Gelände davor


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var hier := Vector2i(tile.e_km, tile.n_km)
	var modul: Loschwitz = null
	for e: Dictionary in LISTE:
		if World.quitting or e["kachel"] != hier:
			continue
		if not (e["dateien"] as Array).all(func(d: String) -> bool: return ResourceLoader.exists(String(e.get("dir", DIR)) + d + ".glb")):
			push_warning("Loschwitz: Modelle fehlen, die Häuser der Karte bleiben stehen")
			continue
		if modul == null:
			modul = Loschwitz.new()
			modul.name = "Loschwitz"
			werkstoffe(noise)
		modul._karte(tile.city, e)
		for d: String in e["dateien"]:
			modul._setzen(d, e["ort"], e.get("dir", DIR), e.get("nah", NAH), e.get("mittel", MITTEL))
		if e.has("bahn"):
			var bahn := Bergbahnen.new()
			bahn.name = String(e["bahn"]).capitalize()
			bahn.einrichten(DIR + e["bahn"] + ".json")
			for d: String in e["dateien"]:
				bahn.leuchtend.append_array(modul._leuchtend[d])
			modul._bahnen.append(bahn)
			modul.add_child(bahn)
	if modul == null:
		return
	modul._gelaende = tile.terrain
	var t := tile.terrain
	if not modul._bahnen.is_empty():
		modul._klassen = _grundklassen(t)
	for b in modul._bahnen:
		modul._waehle(b)
		modul._schneise(tile.city, t)
		if b._plan.has("tunnel") and not OS.has_environment("DRESDEN_NOTUNMASK"):
			t.set_tunnel_mask(modul._tunnelbild(t))
	var h := t.heights
	t.heights = PackedFloat32Array()             # einzige Referenz, sonst kopiert jeder Schreibzugriff das ganze Raster
	for b in modul._bahnen:
		modul._waehle(b)
		h = modul._formen(h, t.grid_w, t.grid_w, t.center.x - t.world_size * 0.5, t.center.y - t.world_size * 0.5, 0.5)
	if LISTE.any(func(e: Dictionary) -> bool: return e["kachel"] == hier and e.has("boden")):
		h = _gasometer_boden(h, t.grid_w, t.grid_w, t.center.x - t.world_size * 0.5, t.center.y - t.world_size * 0.5, 0.5)
	t.heights = h
	modul._klassen = null
	if LISTE.any(func(e: Dictionary) -> bool: return e["kachel"] == hier and e.has("boden")):
		modul._leuchten(t)
		modul._kachel = tile
	tile._mods.append(modul)


func _waehle(b: Bergbahnen) -> void:
	_plan = b._plan
	_achse = b.achse
	_t0 = b.t0
	_sockel = _plan.get("sockel", [])
	_mauer = _plan.get("mauer", {})


func _im_tunnel(t: float) -> bool:
	return (_plan.get("tunnel", []) as Array).any(func(r: Array) -> bool: return t > r[0] and t < r[1])


func _karte(city: Dictionary, e: Dictionary) -> void:
	var an := func(p: Array, q: Array) -> bool: return Vector2(p[0], p[1]).distance_to(Vector2(q[0], q[1])) < 0.4
	var weg: Array = e["weg"]
	var putz: Dictionary = e.get("putz", {})
	var ids := {}
	if e.has("frei"):
		var m := Vector2(e["ort"].x, e["ort"].z)
		city["trees"] = (city.get("trees", []) as Array).filter(func(b: Array) -> bool: return Vector2(b[0], b[1]).distance_to(m) > float(e["frei"]))
	city["buildings"] = (city["buildings"] as Array).filter(func(b: Dictionary) -> bool:
		if String(b.get("gid", "")) in weg or String(b["id"]) in weg or String(b["id"]).get_slice("_", 0) in weg:
			ids[String(b["id"])] = true
			return false
		if putz.has(String(b["id"])):
			b["wall"] = putz[String(b["id"])]
		return true)
	for s: Array in (city.get("life", {}) as Dictionary).get("shops", []):          # Läden bleiben Ziele für Fußgänger, ihr Schild hing am alten Haus
		if ids.has(String(s[0])):
			s[8] = ""
			s[9] = "other"
			s[10] = 0
	city["steps"] = (city.get("steps", []) as Array).filter(func(b: Dictionary) -> bool: return not WEG_TREPPEN.any(func(q: Array) -> bool: return an.call(b["pts"][0], q)))
	city["trees"] = (city.get("trees", []) as Array).filter(func(b: Array) -> bool: return not WEG_BAEUME.any(func(q: Array) -> bool: return an.call(b, q)))
	# Der Viadukt der Standseilbahn liegt im Stadtmodell als flache Platte mit Geländer unter der Trasse
	city["bridge_meshes"] = (city.get("bridge_meshes", []) as Array).filter(func(b: Dictionary) -> bool: return not String(b["id"]) in WEG_BRUECKEN)
	for feld: String in ["bridge_rails", "bridge_rails0"]:
		if city.has(feld):
			city[feld] = (city[feld] as Array).filter(func(b: Array) -> bool: return not (BRUECKEN_FELD.has_point(Vector2(b[0], b[1])) and float(b[4]) in BRUECKEN_HOEHE))
	for k: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):          # Durchfahrtshöhe, ausgewertet vom Verkehr
		if DURCHFAHRT.has(int(k.get("wid", 0))):
			k["max_h"] = DURCHFAHRT[int(k["wid"])]
	for feld: String in ["lamps", "lamps0"]:
		if city.has(feld):
			city[feld] = (city[feld] as Array).filter(func(b: Array) -> bool: return not WEG_LATERNEN.any(func(q: Array) -> bool: return an.call(b, q)))
		for b: Array in city.get(feld, []):
			for v: Array in VERSETZT:
				if an.call(b, v):
					b[0] = v[2]
					b[1] = v[3]
					if v[4] != null:
						b[2] = v[4]
					break
	var mauern: Array = []
	for b: Dictionary in city.get("barriers", []):
		if WEG_MAUERN.any(func(q: Array) -> bool: return an.call(b["pts"][0], q)):
			continue
		if an.call(b["pts"][0], MAUER_KURZ[0]):
			var kurz := b.duplicate()
			kurz["pts"] = MAUER_KURZ.duplicate(true)
			mauern.append(kurz)
			continue
		if not an.call(b["pts"][0], MAUER_LUECKE[0]):
			mauern.append(b)
			continue
		var teil: Array = []
		var luecke := false
		for p: Array in b["pts"]:
			if an.call(p, MAUER_LUECKE[2]):
				luecke = false
			if not luecke:
				teil.append(p)
			if an.call(p, MAUER_LUECKE[1]):
				if teil.size() > 1:
					var vorn := b.duplicate()
					vorn["pts"] = teil
					mauern.append(vorn)
				teil = []
				luecke = true
		if teil.size() > 1:
			var hinten := b.duplicate()
			hinten["pts"] = teil
			mauern.append(hinten)
	city["barriers"] = mauern


static func _gasometer_boden(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, o: float) -> PackedFloat32Array:
	## Böschung und Grube des großen Gasbehälters in Reick. Die Karte hat dort ebenes Gelände
	var grube := PackedVector2Array()
	for q: Array in GRUBE:
		grube.append(Vector2(q[0], q[1]))
	for z in range(maxi(0, int(GASOMETER.z - 44.0 - oz)), mini(d, int(GASOMETER.z + 44.0 - oz))):
		for x in range(maxi(0, int(GASOMETER.x - 44.0 - ox)), mini(w, int(GASOMETER.x + 44.0 - ox))):
			var p := Vector2(ox + x + o - GASOMETER.x, oz + z + o - GASOMETER.z)
			var r := p.length()
			if r < 32.0:
				if Geometry2D.is_point_in_polygon(p, grube):
					h[z * w + x] = GRUBE_HOEHE
				continue
			if r < BOESCHUNG[0][0] or r > BOESCHUNG[-1][0]:
				continue
			var grad := fposmod(rad_to_deg(p.angle()), 360.0)
			var anteil := 0.0
			for b: Array in BOESCHUNG_VON_BIS:
				anteil = maxf(anteil, clampf(minf((grad - float(b[0])) / float(b[2]), (float(b[1]) - grad) / float(b[3])), 0.0, 1.0))
			for i in BOESCHUNG.size() - 1:
				if r <= BOESCHUNG[i + 1][0]:
					var y := remap(r, BOESCHUNG[i][0], BOESCHUNG[i + 1][0], BOESCHUNG[i][1], BOESCHUNG[i + 1][1])
					h[z * w + x] = lerpf(h[z * w + x], maxf(h[z * w + x], y), anteil)
					break
	return h


func _setzen(datei: String, ort: Vector3, dir := DIR, nah := NAH, mittel := MITTEL) -> void:
	_leuchtend[datei] = []
	var root := (load(dir + datei + ".glb") as PackedScene).instantiate() as Node3D
	var teile := {}          # Teil -> {Stufe: Netz}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var k := String(n.name).rsplit("_", true, 1)
		if not teile.has(k[0]):
			teile[k[0]] = {}
		teile[k[0]][k[1]] = (n as MeshInstance3D).mesh
	for t: String in teile:
		_leuchtend[datei].append_array(stufen(self, teile[t], ort, t, nah, mittel, WEIT, FERN, datei in BRUCHWERK))
		if teile[t].has("kollision"):
			var body := StaticBody3D.new()
			body.name = t + "_koerper"
			body.position = ort
			body.collision_layer = 1
			body.set_meta("kind", "landmark")
			var cs := CollisionShape3D.new()
			var sh := ConcavePolygonShape3D.new()
			sh.backface_collision = true
			sh.set_faces(Ladetakt.flaechen(teile[t]["kollision"] as Mesh))
			cs.shape = sh
			body.add_child(cs)
			add_child(body)
	for n in root.get_children():
		if String(n.name).begins_with("uhr_"):          # Lage der Zifferblätter, die Zeiger dreht bergbahnen.gd
			var z := Marker3D.new()
			z.name = n.name
			z.transform = Transform3D((n as Node3D).basis, (n as Node3D).position + ort)
			z.add_to_group("bergbahn_uhr")
			add_child(z)
	root.free()


static func stufen(ziel: Node3D, netze: Dictionary, ort: Vector3, titel: String, nah: float, mittel: float, weit: float, fern := 0.0, bruchwerk := false) -> Array[MeshInstance3D]:
	## Drei oder vier Stufen mit gemeinsamer Hülle: visibility_range misst ab deren Mitte, so wechseln alle bei genau derselben Entfernung.
	## Rückgabe: die Netze mit Werkstoffen, die der Bahnbetrieb an- und ausschaltet
	var hell: Array[MeshInstance3D] = []
	var huelle: AABB = (netze["nah"] as Mesh).get_aabb().merge((netze["mittel"] as Mesh).get_aabb()).merge((netze["fern"] as Mesh).get_aabb())
	var liste := [["nah", 0.0, nah], ["mittel", nah, mittel], ["fern", mittel, weit]]
	if netze.has("weit"):
		huelle = huelle.merge((netze["weit"] as Mesh).get_aabb())
		liste[2][2] = fern
		liste.append(["weit", fern, weit])
	for s: Array in liste:
		var mi := MeshInstance3D.new()
		mi.name = "%s_%s" % [titel, s[0]]
		mi.mesh = netze[s[0]]
		mi.position = ort
		mi.custom_aabb = huelle
		mi.visibility_range_begin = s[1]
		mi.visibility_range_end = s[2]
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			var nm := String(m.resource_name) if m != null else ""
			if bruchwerk and nm == "Bruchstein":
				nm = "Bruchwerk"
			if _mats.has(nm):
				mi.set_surface_override_material(i, _mats[nm])
				if (INNEN.has(nm) or nm in ["GlasHaus", "GlasFern", "GlasGardine"]) and not mi in hell:
					hell.append(mi)
			else:
				push_warning("Loschwitz: Werkstoff fehlt: %s" % nm)
		ziel.add_child(mi)
	return hell


# --- Schneise ---------------------------------------------------------------------------------------------------------

func _bahnlage(x: float, z: float) -> Vector3:
	## (Bahnweg, Abstand nach rechts, Schienenhöhe) zum nächsten Punkt der Achse
	var best := 0
	var d := INF
	for i in _achse.size():
		var e := Vector2(_achse[i].x - x, _achse[i].z - z).length_squared()
		if e < d:
			d = e
			best = i
	var a := _achse[maxi(best - 1, 0)]
	var b := _achse[mini(best + 1, _achse.size() - 1)]
	var f := Vector2(b.x - a.x, b.z - a.z).normalized()
	return Vector3(_t0 + best, (x - _achse[best].x) * -f.y + (z - _achse[best].z) * f.x, _achse[best].y)


func _schneise(city: Dictionary, t: Terrain) -> void:
	## Der Hang unter der Bahn ist freigeschnitten: Kronen rücken bis 5 m nach außen, sonst entfällt der Baum. Art und Breite der
	## Krone bestimmt TreeModels aus dem Standort, deshalb nach jedem Schritt neu fragen und das Bewuchsbild vorher ändern. RADIUS ist die
	## Hülle der Krone, einzelne Zweige reichen bis 1,3-mal so weit
	if _achse.is_empty():
		return
	_hang(city, t)
	_bewuchs(t)
	var elbe := TreeModels.elbe_near(t.center, 1700.0)
	var breit: float = _plan.get("schneise", SCHNEISE)
	var tief: float = _plan.get("tief", 8.0)
	var platz := Rect2(_achse[0].x, _achse[0].z, 0.0, 0.0)
	for p in _achse:
		platz = platz.expand(Vector2(p.x, p.z))
	var weit := platz.grow(20.0)
	var bleibt: Array = []
	for b: Array in city.get("trees", []):
		if not weit.has_point(Vector2(b[0], b[1])):
			bleibt.append(b)
			continue
		var l := _bahnlage(b[0], b[1])
		if l.x <= _t0 or l.x >= _t0 + _achse.size() - 1 or float(b[2]) + float(b[3]) < l.z - tief or _im_tunnel(l.x):
			bleibt.append(b)
			continue
		var i := int(l.x - _t0)
		var f := Vector2(_achse[i + 1].x - _achse[i].x, _achse[i + 1].z - _achse[i].z).normalized()
		var aussen := Vector2(-f.y, f.x) * (1.0 if l.y > 0.0 else -1.0)
		for k in 11:
			var n := b if k == 0 else b.duplicate()          # der unveränderte Eintrag bleibt derselbe, andere Stellen korrigieren daran noch die Fußhöhe
			n[0] = float(b[0]) + aussen.x * k * 0.5
			n[1] = float(b[1]) + aussen.y * k * 0.5
			if k > 0:
				n[2] = t.height_at(n[0], n[1])
			var sp := TreeModels.pick(n, t.cover_at(n[0], n[1]).g, TreeModels.meadow(n[0], n[2], n[1], elbe))
			if absf(l.y) + k * 0.5 - float(TreeModels.RADIUS[sp]) * 1.3 * TreeModels.scale_for(n, sp).x > breit:
				bleibt.append(n)
				break
	city["trees"] = bleibt


func _hang(city: Dictionary, t: Terrain) -> void:
	## Der Steilhang neben der Bahn ist auf den Fotos dicht bewachsen. Das Luftbild ist eine Winteraufnahme, die Bodenmaske kennt dort weder Wiese
	## noch Wald und zeigt nackte Erde. Im Bewuchsbild (2 m je Punkt) wird daraus Unterholz: nur steile, freie Punkte abseits von Häusern
	if t.cover == null or t.cover.is_compressed():
		return
	var w := t.cover.get_width()
	var m := t.world_size / w
	var ecke := Vector2(t.center.x, t.center.y) - Vector2.ONE * t.world_size * 0.5
	var feld := Rect2(_achse[0].x, _achse[0].z, 0.0, 0.0)
	for p in _achse:
		feld = feld.expand(Vector2(p.x, p.z))
	feld = feld.grow(HANG_BREIT + 20.0)
	# Bodenmaske vor dem Straßenbau. Liegt sie nicht mehr im Speicher (abgelegte Straßen), wird sie nur für die Fläche unter dem Viadukt gelesen
	var maske: Image = t._s0
	if maske == null and _plan.has("tunnel"):
		maske = Image.load_from_file(t.data_dir + "splat0.png")
	var fertig := {}
	for b: Dictionary in city["buildings"]:
		var ring := PackedVector2Array()
		for q: Array in b["rings"][0]:
			ring.append(Vector2(q[0], q[1]))
		if ring.size() < 3 or not feld.has_point(ring[0]):
			continue
		if Geometry2D.is_polygon_clockwise(ring):
			ring.reverse()
		for teil: PackedVector2Array in Geometry2D.offset_polygon(ring, 1.8):
			var r := Rect2(teil[0], Vector2.ZERO)
			for q in teil:
				r = r.expand(q)
			for z in range(int((r.position.y - ecke.y) / m), int((r.end.y - ecke.y) / m) + 1):
				for x in range(int((r.position.x - ecke.x) / m), int((r.end.x - ecke.x) / m) + 1):
					if Geometry2D.is_point_in_polygon(ecke + Vector2(x + 0.5, z + 0.5) * m, teil):
						fertig[Vector2i(x, z)] = true
	for i in range(0, _achse.size() - 1, 2):
		var f := Vector2(_achse[i + 1].x - _achse[i].x, _achse[i + 1].z - _achse[i].z).normalized()
		for j in range(-int(HANG_BREIT), int(HANG_BREIT) + 1):          # je Meter, sonst bleiben auf schrägen Strecken Punkte aus
			var p := Vector2(_achse[i].x, _achse[i].z) + Vector2(-f.y, f.x) * j
			var k := Vector2i(((p - ecke) / m).floor())
			if k.x < 0 or k.y < 0 or k.x >= w or k.y >= w or fertig.has(k):
				continue
			fertig[k] = true
			var c := t.cover.get_pixelv(k)
			if c.b < 0.9 and absi(j) < 9 and _plan.has("tunnel") and _achse[i].y - t.height_at(p.x, p.y) > 3.0 and _ohne_weg(t, maske, p):
				c = Color(0, 0, 1)          # hier lag die Brückenplatte der Karte, der Hang darunter ist frei
			if c.b < 0.9 or c.r > 0.5 or c.g > 0.5 or _befestigt(t, p):
				continue
			var s := Vector2(t.height_at(p.x + 2.0, p.y) - t.height_at(p.x - 2.0, p.y), t.height_at(p.x, p.y + 2.0) - t.height_at(p.x, p.y - 2.0)) / 4.0
			if s.length() > HANG_STEIL:
				c.g = 1.0
			t.cover.set_pixelv(k, c)


static func _grundklassen(t: Terrain) -> Image:
	## Belagsbild der Kachel (tools/grundflaechen.py), 1 m je Punkt. Terrain liest es erst beim Straßenbau, also nach den Bauten hier
	var fn := "res://assets/strasse/belag/" + t.data_dir.trim_suffix("/").get_file() + ".json"
	if not FileAccess.file_exists(fn):
		return null
	var js = JSON.parse_string(FileAccess.get_file_as_string(fn))
	var img := Image.new()
	if not (js is Dictionary and js.has("png")) or img.load_png_from_buffer(Marshalls.base64_to_raw(String(js["png"]))) != OK:
		return null
	return img


func _befestigt(t: Terrain, p: Vector2) -> bool:
	## Rasen (1), Pflaster (2), Asphalt (3) oder Splitt (4)? Dort wächst kein Unterholz. 0 heißt keine Angabe, 5 Waldboden
	if _klassen == null:
		return false
	var k := Vector2i(((p - Vector2(t.center.x, t.center.y) + Vector2.ONE * t.world_size * 0.5) * (_klassen.get_width() / t.world_size)).floor())
	var v := _klassen.get_pixelv(k.clampi(0, _klassen.get_width() - 1)).r8 >> 2
	return v >= 1 and v <= 4


func _ohne_weg(t: Terrain, maske: Image, p: Vector2) -> bool:
	## Kein Weg, keine Straße und kein Platz im Umkreis eines Meters
	if maske == null:
		return false
	var m := t.world_size / maske.get_width()
	var ecke := Vector2(t.center.x, t.center.y) - Vector2.ONE * t.world_size * 0.5
	for o: Vector2 in [Vector2.ZERO, Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
		var c := maske.get_pixelv(Vector2i(((p + o - ecke) / m).floor()).clampi(0, maske.get_width() - 1))
		if maxf(maxf(c.r, c.g), maxf(c.b, c.a)) > 0.2:
			return false
	return true


func _bewuchs(t: Terrain) -> void:
	# Bewuchsbild (2 m je Punkt): keine Sträucher in der Schneise, kein Gras in Fahrgruben und auf Bahnsteigen
	if t.cover == null or t.cover.is_compressed():
		return
	var m := t.world_size / t.cover.get_width()
	var kahl: Array = _plan.get("kahl", [[-1000.0, -40.0, 6.0], [177.0, 1000.0, 6.0]])
	for i in _achse.size() - 1:
		if _im_tunnel(_t0 + i):
			continue
		var p := _achse[i]
		var f := Vector2(_achse[i + 1].x - p.x, _achse[i + 1].z - p.z).normalized()
		var bau := 0.0
		for k: Array in kahl:
			if _t0 + i > k[0] and _t0 + i < k[1]:
				bau = k[2]
		for j in 17:
			var q := j - 8.0
			var x := int((p.x - f.y * q - t.center.x + t.world_size * 0.5) / m)
			var z := int((p.z + f.x * q - t.center.y + t.world_size * 0.5) / m)
			if x < 0 or z < 0 or x >= t.cover.get_width() or z >= t.cover.get_height():
				continue
			var c := t.cover.get_pixel(x, z)
			# an der Standseilbahn reichen Sträucher bis ans Geländer, am Viadukt bis an die Stützen
			if not _plan.has("tunnel") or absf(q) < 3.5 or (absf(q) < 5.5 and p.y - t.height_at(p.x - f.y * q, p.z + f.x * q) < UNTERWUCHS):
				c.g = 0.0
			if absf(q) < bau:
				c.b = 0.0
			t.cover.set_pixel(x, z, c)


# --- Gelände -----------------------------------------------------------------------------------------------------------
# Sichtbares Raster vor dem Straßenbau (Kachel-Thread), Kollisionsraster beim Einhängen: Dessen Datei liest terrain.gd erst in
# set_roads, die fertigen Felder hängen dann als TerrainBody_* unter dem Gelände.

func _formen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, o: float) -> PackedFloat32Array:
	if _plan.has("gelaende"):
		return _zellen(h, w, d, ox, oz, o)
	return _schuetten(_kappen(h, w, d, ox, oz, o), w, d, ox, oz, o)


func _zellen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, o: float) -> PackedFloat32Array:
	## Vorab gerechnete Geländehöhen (tools/blender/loschwitz/ss_boden.py): Folge aus x-Anfang, z, Anzahl, Höhen in cm je Zelle.
	## Netzpunkte des Kollisionsrasters liegen zwischen vier Zellen und bekommen deren Mittel
	var l: Array = _plan["gelaende"]
	var i := 0
	var g := _gelaende
	var gx := int(g.center.x - g.world_size * 0.5) if g != null else 0
	var gz := int(g.center.y - g.world_size * 0.5) if g != null else 0
	while i < l.size():
		var x0 := int(l[i])
		var z0 := int(l[i + 1])
		var n := int(l[i + 2])
		if o > 0.0:
			var z := z0 - int(oz)
			for k in n if z >= 0 and z < d else 0:
				var x := x0 + k - int(ox)
				if x >= 0 and x < w:
					h[z * w + x] = float(l[i + 3 + k]) * 0.01
		else:
			for dz in 2:
				var z := z0 + dz - int(oz)
				if z < 0 or z >= d:
					continue
				var r := (z0 + dz - gz) * g.grid_w + x0 - gx
				for k in n + 1:
					var x := x0 + k - int(ox)
					if x >= 0 and x < w:
						h[z * w + x] = (g.heights[r + k] + g.heights[r + k - 1] + g.heights[r + k - g.grid_w] + g.heights[r + k - 1 - g.grid_w]) * 0.25
		i += 3 + n
	return h


func _tunnelbild(t: Terrain) -> Image:
	## Maske für terrain.gd (2 m je Punkt): R = Schienenhöhe, G > 0,5 in den Tunnelmündern. G fällt mit dem Abstand vom Rand gleichmäßig ab,
	## die lineare Filterung legt die Kante dadurch genau auf die Röhrenwand. Nur die ersten Meter hinter den Stirnmauern werden ausgeblendet
	var img := Image.create(1000, 1000, false, Image.FORMAT_RGH)
	var x0 := t.center.x - 1000.0
	var z0 := t.center.y - 1000.0
	for r: Array in _plan["tunnel"]:
		for m: Array in [[r[0], 1.0], [r[1], -1.0]]:
			var c := _ort(m[0], 0.0)
			var v := _ort(float(m[0]) + float(m[1]), 0.0)
			var f := Vector2(v.x - c.x, v.z - c.z).normalized()
			for z in range(int((c.z - z0) / 2.0) - 7, int((c.z - z0) / 2.0) + 8):
				for x in range(int((c.x - x0) / 2.0) - 7, int((c.x - x0) / 2.0) + 8):
					var p := Vector2(x0 + x * 2.0 + 1.0 - c.x, z0 + z * 2.0 + 1.0 - c.z)
					var laengs := p.dot(f)
					var rand := minf(float(r[2]) - absf(p.dot(Vector2(-f.y, f.x))), minf(laengs + 0.9, 4.0 - laengs))          # das Gelände steigt schon kurz vor der Stirnmauer
					var y := lerpf(c.y, v.y, clampf(laengs, -3.0, 6.0))
					img.set_pixel(x, z, Color(y, clampf(0.5 + rand * 0.125, 0.0, 1.0), 0.0))
	return img


func _kappen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, o: float) -> PackedFloat32Array:
	for k: Array in KAPPEN:
		var poly := PackedVector2Array()
		var bb := Rect2(Vector2(k[0][0][0], k[0][0][1]), Vector2.ZERO)
		for q: Array in k[0]:
			poly.append(Vector2(q[0], q[1]))
			bb = bb.expand(Vector2(q[0], q[1]))
		for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
			for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
				if Geometry2D.is_point_in_polygon(Vector2(ox + x + o, oz + z + o), poly):
					h[z * w + x] = minf(h[z * w + x], k[1])
	# Lichtraum unter den Wagen und Vorplatz der Talhalle: in halben Metern längs und quer zur Bahn abtasten
	for i in _achse.size() - 1:
		var a := _achse[i]
		var b := _achse[i + 1]
		var f := Vector2(b.x - a.x, b.z - a.z).normalized()
		for j in 2:
			var p := a.lerp(b, j * 0.5)
			var t := _t0 + i + j * 0.5
			var platz := t > TAL_VORPLATZ[0] and t < TAL_VORPLATZ[1]
			var q := -LICHT_BREIT if not platz else float(TAL_VORPLATZ[2])
			while q <= (LICHT_BREIT if not platz else float(TAL_VORPLATZ[3])):
				var x := roundi(p.x - f.y * q - ox - o)
				var z := roundi(p.z + f.x * q - oz - o)
				if x >= 0 and z >= 0 and x < w and z < d and t > TAL_VORPLATZ[0] and t < 178.0:
					var y := p.y - LICHTRAUM
					if t < -40.0:
						y = float(TAL_VORPLATZ[4]) if platz else maxf(y, TAL_VORPLATZ[4])
					h[z * w + x] = minf(h[z * w + x], y)
				q += 0.5
	return h


func _ort(t: float, q: float) -> Vector3:
	## Punkt im Grundriss (x, y Schiene, z) nach Bahnweg und Abstand nach rechts
	var i := clampi(int(floorf(t - _t0)), 0, _achse.size() - 2)
	var f := Vector2(_achse[i + 1].x - _achse[i].x, _achse[i + 1].z - _achse[i].z).normalized()
	var p := _achse[i].lerp(_achse[i + 1], t - _t0 - i)
	return Vector3(p.x - f.y * q, p.y, p.z + f.x * q)


func _schuetten(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, o: float) -> PackedFloat32Array:
	## Anschüttung an den Fundamenten, sonst steht die talseitige Kante als Keil frei. Unter den Wagen bleibt sie 5,5 m unter der Schiene
	for s: Array in _sockel:
		if s[0] < -5.0:
			continue          # steht hinter der Mauer
		var m := _ort(s[0], s[1])
		var v := _ort(float(s[0]) + 0.5, s[1])
		var f := Vector2(v.x - m.x, v.z - m.z).normalized()
		var r := float(s[2]) + 3.5
		for z in range(maxi(0, floori(m.z - r - oz)), mini(d, ceili(m.z + r - oz) + 1)):
			for x in range(maxi(0, floori(m.x - r - ox)), mini(w, ceili(m.x + r - ox) + 1)):
				var p := Vector2(ox + x + o - m.x, oz + z + o - m.z)
				var laengs := p.dot(f)
				var quer := p.dot(Vector2(-f.y, f.x))
				var e := Vector2(maxf(absf(laengs) - float(s[3]), 0.0), maxf(absf(quer) - float(s[2]), 0.0)).length()
				if e > 3.0 or float(s[0]) + laengs > 171.7:          # ab 172 beginnt der Steinweg
					continue
				var y := float(s[4]) - 0.06 - maxf(e - 0.7, 0.0) * 0.8
				if absf(quer + float(s[1])) < LICHT_BREIT:
					y = minf(y, _ort(float(s[0]) + laengs, 0.0).y - 5.5)
				h[z * w + x] = maxf(h[z * w + x], y)
	if _mauer.is_empty():
		return h
	var linie := PackedVector2Array()
	var bb := Rect2()
	for q: Array in _mauer["linie"]:
		var p := _ort(q[0], q[1])
		bb = Rect2(p.x, p.z, 0.0, 0.0) if linie.is_empty() else bb.expand(Vector2(p.x, p.z))
		linie.append(Vector2(p.x, p.z))
	bb = bb.grow(4.0)
	var oben := _ort(float(_mauer["linie"][0][0]) + 5.0, _mauer["linie"][0][1])          # Seite des Hangs
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var p := Vector2(ox + x + o, oz + z + o)
			var best := INF
			var y := 0.0
			var hinten := false
			for i in linie.size() - 1:
				var a := linie[i]
				var e := linie[i + 1] - a
				var k := (p - a).dot(e) / e.length_squared()
				if k < 0.0 or k > 1.0:
					continue
				var seite := e.cross(p - a) / e.length() * signf(e.cross(Vector2(oben.x, oben.z) - a))
				if absf(seite) >= best:
					continue
				best = absf(seite)
				hinten = seite > 0.55
				y = float(_mauer["krone"][i]) - 0.22 if hinten else float(_mauer["weg"][0]) + float(_mauer["weg"][1]) * lerpf(_mauer["linie"][i][1], _mauer["linie"][i + 1][1], k)
			if best < (3.5 if hinten else 2.6):
				h[z * w + x] = maxf(h[z * w + x], y) if hinten else minf(h[z * w + x], y)
	return h


func _leuchten(t: Terrain) -> void:
	## Parkleuchten mit flachem Teller auf rundem Mast. Aus der Nähe übernimmt der Lichtvorrat der Straßenlaternen (street_lights.gd), dahinter Lichtfleck und Lichtpunkt
	var je_hoehe := {}
	var flecken: Array = []
	var farben := PackedColorArray()
	var body := StaticBody3D.new()
	body.name = "Leuchten_koerper"
	body.collision_layer = 1
	body.set_meta("kind", "landmark")
	for l: Array in LEUCHTEN:
		var fuss := Vector3(l[0], t.height_at(l[0], l[1]), l[1])
		if not je_hoehe.has(l[2]):
			je_hoehe[l[2]] = []
		je_hoehe[l[2]].append(Transform3D(Basis.IDENTITY, fuss))
		_koepfe.append(fuss + Vector3(0.0, float(l[2]) - 0.25, 0.0))
		farben.append(LEUCHTEN_FARBE)
		flecken.append(Transform3D(Basis().scaled(Vector3(6.0, 1.0, 6.0)), fuss + Vector3(0.0, 0.05, 0.0)))
		var cs := CollisionShape3D.new()
		var zyl := CylinderShape3D.new()
		zyl.radius = 0.08
		zyl.height = l[2]
		cs.shape = zyl
		cs.position = fuss + Vector3(0.0, float(l[2]) * 0.5, 0.0)
		body.add_child(cs)
	add_child(body)
	for hoch: float in je_hoehe:
		_reihe(_leuchte(hoch), je_hoehe[hoch], 560.0)
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/light_pool.gdshader")
	quad.material = m
	_reihe(quad, flecken, 1600.0)
	add_child(FarLights.build(_koepfe, farben))


func _reihe(netz: Mesh, lagen: Array, weit: float) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = netz
	RenderUtil.fill_multimesh(mm, lagen)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = weit
	add_child(mi)


static func _leuchte(h: float) -> ArrayMesh:
	## Drehkörper aus [Halbmesser, Höhe]: Mast mit Türkasten und Teller aus verzinktem Stahl, dazwischen der Glaszylinder
	var netz := ArrayMesh.new()
	var mast := [[0.080, -0.30], [0.080, 0.85], [0.057, 0.90], [0.045, h - 0.50], [0.150, h - 0.40], [0.150, h - 0.37], [0.0, h - 0.37]]
	var teller := [[0.0, h - 0.07], [0.410, h - 0.045], [0.425, h - 0.03], [0.410, h - 0.015], [0.0, h]]
	var glas := [[0.145, h - 0.37], [0.160, h - 0.06]]
	for teil: Array in [["Zink", [mast, teller]], ["Strassenlampe", [glas]]]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for profil: Array in teil[1]:
			for i in profil.size() - 1:
				var a := Vector2(profil[i][0], profil[i][1])
				var b := Vector2(profil[i + 1][0], profil[i + 1][1])
				var n2 := Vector2(b.y - a.y, a.x - b.x).normalized()          # zeigt nach außen, wenn das Profil von unten nach oben läuft
				for k in 12:
					var w0 := TAU * k / 12.0
					var w1 := TAU * (k + 1) / 12.0
					var ecken := [[a, w0], [b, w1], [b, w0], [a, w0], [a, w1], [b, w1]]          # von außen im Uhrzeigersinn
					for e: Array in ecken:
						var r: Vector2 = e[0]
						var c := cos(float(e[1]))
						var s := sin(float(e[1]))
						st.set_color(Color.WHITE)
						st.set_normal(Vector3(n2.x * c, n2.y, n2.x * s))
						st.add_vertex(Vector3(r.x * c, r.y, r.x * s))
		st.commit(netz)
		netz.surface_set_material(netz.get_surface_count() - 1, _mats[teil[0]])
	return netz


func _enter_tree() -> void:
	boden_formen()


var _geformt := false


func boden_formen() -> void:
	## Ruft der Kachelfaden am Ende des Baus auf (tile.gd)
	if _gelaende == null or _geformt:
		return
	_geformt = true
	# Kollision des Geländes wie der sichtbare Boden: Sie kommt aus einem eigenen Raster der Karte und kennt die Umbauten hier nicht
	if _kachel != null:
		for f: Array in _felder(Rect2(GASOMETER.x - 45.0, GASOMETER.z - 45.0, 90.0, 90.0)):
			f[0].map_data = _gasometer_boden(f[0].map_data, f[0].map_width, f[0].map_depth, f[1].x, f[1].y, 0.0)
		if _kachel.dressing != null:
			for k in _koepfe:
				_kachel.dressing.lamp_heads.append(k)
				_kachel.dressing.lamp_kinds.append(1)          # warmes Rundumlicht wie die Kandelaber
		_kachel = null
	for b in _bahnen:
		_waehle(b)
		var platz := Rect2(Vector2(_achse[0].x, _achse[0].z), Vector2.ZERO)
		for p in _achse:
			platz = platz.expand(Vector2(p.x, p.z))
		for f: Array in _felder(platz.grow(16.0)):
			f[0].map_data = _formen(f[0].map_data, f[0].map_width, f[0].map_depth, f[1].x, f[1].y, 0.0)


func _felder(platz: Rect2) -> Array:
	## Kollisionsfelder des Geländes, die das Rechteck berühren: [Form, Nordwestecke]
	var liste: Array = []
	for n in _gelaende.get_children():
		var bd := n as StaticBody3D
		if bd == null or not String(bd.name).begins_with("TerrainBody_"):
			continue
		var sh := (bd.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
		var ecke := Vector2(bd.position.x, bd.position.z) - Vector2.ONE * float(sh.map_width - 1) * 0.5
		if Rect2(ecke, Vector2.ONE * float(sh.map_width - 1)).intersects(platz, true):
			liste.append([sh, ecke])
	return liste


# --- Werkstoffe --------------------------------------------------------------------------------------------------------

static func werkstoffe(noise: Texture2D) -> void:
	_schloss.lock()
	if _mats.is_empty():
		for nm: String in STEIN:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/landmark_stone.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(STEIN[nm][i][0], STEIN[nm][i][1], STEIN[nm][i][2]))
			for k: String in STEIN[nm][3]:
				m.set_shader_parameter(k, STEIN[nm][3][k])
			_mats[nm] = m
		var mauer: Shader = WERKSTOFF_VORRAT.eigener(MAUER_CODE)
		for nm: String in MAUER:
			var m := ShaderMaterial.new()
			m.shader = mauer
			m.set_shader_parameter("noise_tex", noise)
			for k: String in ["albedo", "normal", "rough"]:
				m.set_shader_parameter("face_" + k, TexLib.texture("stone_face", k))
			m.set_shader_parameter("kachel", TexLib.tile_size("stone_face"))
			for i in 4:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel", "c_fuge"][i], Vector3(MAUER[nm][i][0], MAUER[nm][i][1], MAUER[nm][i][2]))
			for k: String in MAUER[nm][4]:
				m.set_shader_parameter(k, MAUER[nm][4][k])
			_mats[nm] = m
		for nm: String in STAHL:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/bridge_steel.gdshader")
			m.set_shader_parameter("paint", STAHL[nm])
			_mats[nm] = m
		for nm: String in GLATT:
			var s := StandardMaterial3D.new()
			s.albedo_color = (GLATT[nm][0] as Color).linear_to_srgb()
			s.roughness = GLATT[nm][1]
			s.metallic = GLATT[nm][2]
			_mats[nm] = s
		var duenn: Shader = WERKSTOFF_VORRAT.eigener(DUENN_CODE)
		for nm: String in ["StahlViadukt", "StahlDunkel", "StahlHalle", "Gruen"]:
			var m := ShaderMaterial.new()
			m.shader = duenn
			var c: Color = (STAHL[nm] as Color).srgb_to_linear() if STAHL.has(nm) else GLATT[nm][0]
			m.set_shader_parameter("farbe", Vector3(c.r, c.g, c.b))
			_mats[nm + "_d"] = m
		var innen: Shader = WERKSTOFF_VORRAT.eigener(INNEN_CODE)
		for nm: String in INNEN:
			var m := ShaderMaterial.new()
			m.shader = innen
			var c: Color = INNEN[nm][0]
			m.set_shader_parameter("farbe", Vector3(c.r, c.g, c.b))
			m.set_shader_parameter("licht", INNEN[nm][1])
			m.set_shader_parameter("immer", 1.0 if nm == "T_Leuchte" else 0.0)
			m.set_shader_parameter("dauer", 1.0 if nm == "Strassenlampe" else 0.0)
			_mats[nm] = m
		var glas: Shader = WERKSTOFF_VORRAT.eigener(GLAS_CODE)
		for nm: String in ["GlasHaus", "GlasFern", "GlasGardine", "GlasGast", "GlasLicht"]:
			var m := ShaderMaterial.new()
			m.shader = glas
			m.set_shader_parameter("immer", 1.0 if nm == "GlasFern" else 0.0)
			if nm == "GlasGardine":
				m.set_shader_parameter("grund", Vector3(0.27, 0.265, 0.25))
			elif nm == "GlasGast":          # Gastraum mit hellen Tischen und Lampen
				m.set_shader_parameter("grund", Vector3(0.050, 0.046, 0.038))
				m.set_shader_parameter("mehr", 0.55)
			elif nm == "GlasLicht":         # Lichtband im Dach: helles Drahtglas
				m.set_shader_parameter("grund", Vector3(0.150, 0.190, 0.210))
				m.set_shader_parameter("rau", 0.22)
			_mats[nm] = m
		var rost := ShaderMaterial.new()
		rost.shader = WERKSTOFF_VORRAT.eigener(ROST_CODE)
		_mats["Rost"] = rost
		for nm: String in ["Glas", "GlasKlar"]:
			var s := StandardMaterial3D.new()
			s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			s.albedo_color = Color(0.30, 0.36, 0.37, 0.24)
			s.roughness = 0.04
			s.metallic_specular = 0.7
			_mats[nm] = s
	_schloss.unlock()
