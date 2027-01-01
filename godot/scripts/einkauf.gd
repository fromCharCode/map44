class_name Einkauf
extends Node3D
## Simmel-Center mit dem Hochhaus am Albertplatz und der Elbepark in Mickten, jeweils mit eigenem Modell, Belag und Stellplätzen.
##
## Aufruf in tile.gd neben Moderne.einbauen, vor den Gebäuden: Die ersetzten Häuser der Karte entfallen, jedes Bauteil bringt seine Kollision mit.
## Modelle: tools/blender/einkauf, Knoten <teil>_nah, _mittel, _fern und _kollision. Die Fernstufe hat nur einen Werkstoff, also einen Zeichenaufruf
## je Teil. Shader teilt sich das Skript mit dem World Trade Center (wtc_platte, wtc_glas, wtc_fern), damit keine neue Bauart zu übersetzen ist.

const DIR := "res://assets/models/einkauf/"
const WEIT := 4500.0

static var enabled := not OS.has_environment("MAP44_OHNE_EINKAUF")      # aus nur für Vergleichsbilder

## Ursprung und Drehung (Bogenmaß um die Senkrechte) der Modellachsen. boden: Kachel, deren Gelände der Belag folgt
const ORTE := {
	"simmel": {"ort": Vector3(1050.5, 0.0, -1537.3), "dreh": -0.36093, "boden": [Vector2i(412, 5656)]},
	"elbe": {"ort": Vector3(-2450.0, 0.0, -3980.0), "dreh": 0.17488, "boden": [Vector2i(408, 5658), Vector2i(408, 5660)]},
}

## nah, mittel: Entfernung zur Mitte des Bauteils, ab der die nächste Stufe gilt. Lange Bauteile brauchen mehr, sonst wechselte ihr nahes Ende sichtbar
const TEILE := [
	{"ort": "simmel", "kachel": Vector2i(412, 5656), "datei": "simmel_turm", "nah": 110.0, "mittel": 420.0},
	{"ort": "simmel", "kachel": Vector2i(412, 5656), "datei": "simmel_mitte", "nah": 100.0, "mittel": 380.0},
	{"ort": "simmel", "kachel": Vector2i(412, 5656), "datei": "simmel_ost", "nah": 105.0, "mittel": 380.0},
	{"ort": "simmel", "kachel": Vector2i(412, 5656), "datei": "simmel_west", "nah": 125.0, "mittel": 420.0},
	{"ort": "simmel", "kachel": Vector2i(412, 5656), "datei": "simmel_platz", "nah": 75.0, "mittel": 260.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5660), "datei": "elbe_front", "nah": 170.0, "mittel": 480.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5660), "datei": "elbe_halle", "nah": 120.0, "mittel": 190.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5660), "datei": "elbe_mall", "nah": 170.0, "mittel": 520.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5660), "datei": "elbe_rampe", "nah": 75.0, "mittel": 320.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5660), "datei": "elbe_nordhaus", "nah": 170.0, "mittel": 500.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5660), "datei": "elbe_parkplatz", "nah": 110.0, "mittel": 320.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5658), "datei": "elbe_suedhaus", "nah": 190.0, "mittel": 520.0},
	{"ort": "elbe", "kachel": Vector2i(408, 5658), "datei": "elbe_stadthaus", "nah": 130.0, "mittel": 450.0},
]
## Bauteile mit dichten Stäben vor der Wand: Den Schatten wirft ihre mittlere Stufe ohne Stäbe. Bei streifendem Licht verstärkte
## der Schatten der zehn Zentimeter schmalen Stäbe auf sich selbst das Streifenmuster auf der Wand
const LAMELLEN := ["simmel_mitte", "simmel_ost", "simmel_west"]
## Häuser der Karte, die das Modell ersetzt
const WEG := {
	"simmel": ["DESNATP1iT0000gB", "DESNATP1iT0000gd", "DESNATPU1000BJS8"],
	"elbe": ["DESNATPU1000CKBb", "DESNATPU1000H9ol", "DESNATPU1000F4tg", "DESNATPU1000BUKW"],
}

## Hier stehen jetzt Bauten oder Belag: Bäume, Laternen, geparkte Autos und Möbel der Karte entfallen. Rechtecke in Modellachsen,
## baum = so weit müssen Stämme von der Wand entfernt sein, sonst wächst die Krone durch die Fassade
const RAEUMEN := {
	"simmel": {"baum": 1.5, "flaeche": [Rect2(-5.8, -59.8, 116.0, 62.9), Rect2(36.6, -9.1, 34.4, 16.6), Rect2(71.0, -20.0, 15.0, 24.9), Rect2(86.0, 0.0, 9.8, 4.6),
		Rect2(95.8, -40.0, 29.5, 46.0), Rect2(108.0, -55.1, 6.0, 20.0)]},
	"elbe": {"baum": 1.5, "flaeche": [Rect2(-91.5, -1.5, 75.0, 228.5), Rect2(-10.5, 14.0, 230.0, 236.0), Rect2(14.0, -1.5, 205.0, 20.0), Rect2(-67.5, -117.0, 277.5, 98.0),
		Rect2(-50.0, -26.0, 104.0, 14.0), Rect2(-95.5, 253.5, 311.0, 80.5), Rect2(42.0, 354.0, 106.0, 78.0), Rect2(96.0, 430.0, 8.5, 8.0), Rect2(13.0, 401.0, 30.0, 10.0)],
		"hecken": [-1.1, 16.8, 34.75, 52.75, 70.3, 87.55, 105.1, 122.85, 140.5, 157.75, 174.6, 192.05, 209.45, 227.1], "parkplatz": Rect2(-95.0, -4.0, 80.0, 235.0)},
}

## Grundrisse in Modellachsen: Die Karte führt Fahrgassen der Tiefgarage und des Parkdecks zu ebener Erde mitten durch die Häuser. Sie enden jetzt an der
## Wand, und der Verkehr benutzt sie nicht mehr
const HAUS := {
	"simmel": [],
	"elbe": [
		[-1.5, 229.1, 28.1, 229.1, 28.1, 256.5, 64.4, 256.5, 64.4, 249.8, 153.7, 249.8, 153.7, 219.4, 158.0, 219.4, 158.0, 233.6, 159.2, 238.8, 163.9, 244.2, 170.6, 246.2, 201.9, 246.2,
			209.0, 243.2, 213.0, 237.1, 213.5, 219.4, 214.5, 219.4, 214.5, 181.3, 219.2, 181.3, 219.2, 30.9, 214.6, 30.9, 214.5, 11.1, 210.5, 3.2, 202.6, -0.8, 14.4, -0.9, 0.6, 12.1, -1.5, 15.1],
		[-95.4, 333.5, 215.3, 333.5, 215.3, 257.0, -88.5, 257.0, -95.4, 262.8],
		[-67.1, -25.6, 113.6, -25.6, 113.6, -19.7, 209.5, -19.7, 209.5, -134.0, 161.1, -134.0, 161.1, -116.3, -67.1, -116.3],
	],
}

## Flächen (shaders/wtc_platte.gdshader): Farbe linear, zweiter Ton, dazu abweichende Parameter. Farben wie FERN in tools/blender/einkauf/teile.py
const PLATTE := {
	"Creme": [Vector3(0.540, 0.480, 0.365), Vector3.ZERO, {"fleck": 0.08, "korn": 0.03, "rau": 0.78}],
	"FuellA": [Vector3(0.300, 0.190, 0.090), Vector3.ZERO, {"fleck": 0.10, "korn": 0.03, "rau": 0.80}],
	"FuellB": [Vector3(0.400, 0.310, 0.180), Vector3.ZERO, {"fleck": 0.10, "korn": 0.03, "rau": 0.80}],
	"FuellC": [Vector3(0.170, 0.145, 0.115), Vector3.ZERO, {"fleck": 0.10, "korn": 0.03, "rau": 0.80}],
	"Lamellen": [Vector3(0.455, 0.385, 0.275), Vector3(0.330, 0.255, 0.165), {"platte": Vector2(1.23, 60.0), "fuge": 0.002, "ton": 0.16, "fleck": 0.08, "korn": 0.0, "rau": 0.80}],
	"Pfeiler": [Vector3(0.330, 0.290, 0.230), Vector3.ZERO, {"fleck": 0.10, "korn": 0.05, "rau": 0.88}],
	"Bronze": [Vector3(0.085, 0.058, 0.038), Vector3(0.078, 0.053, 0.035), {"platte": Vector2(1.72, 30.0), "fuge": 0.006, "ton": 0.05, "fleck": 0.06, "korn": 0.0, "rau": 0.42, "metall": 0.35, "licht_farbe": Vector3(1.0, 0.86, 0.66)}],
	"Turmputz": [Vector3(0.480, 0.438, 0.355), Vector3.ZERO, {"fleck": 0.09, "korn": 0.06, "rau": 0.93}],
	"Turmsims": [Vector3(0.420, 0.385, 0.318), Vector3.ZERO, {"fleck": 0.12, "korn": 0.05, "rau": 0.90}],
	"Dunkel": [Vector3(0.030, 0.029, 0.028), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.90}],
	"Fensterweiss": [Vector3(0.600, 0.590, 0.560), Vector3.ZERO, {"fleck": 0.03, "korn": 0.0, "rau": 0.45}],
	"Sandsteinquader": [Vector3(0.400, 0.290, 0.150), Vector3.ZERO, {"fleck": 0.22, "korn": 0.14, "rau": 0.92}],
	"Plattenweg": [Vector3(0.215, 0.203, 0.184), Vector3(0.188, 0.178, 0.161), {"platte": Vector2(0.80, 0.40), "fuge": 0.004, "ton": 0.10, "versatz": 0.5, "fleck": 0.12, "korn": 0.05, "rau": 0.82, "licht_farbe": Vector3(1.0, 0.86, 0.66), "licht_kraft": 1.2}],
	"Stamm": [Vector3(0.110, 0.085, 0.060), Vector3.ZERO, {"fleck": 0.25, "korn": 0.25, "rau": 0.95}],
	"Erde": [Vector3(0.050, 0.038, 0.026), Vector3.ZERO, {"fleck": 0.30, "korn": 0.40, "rau": 0.98}],
	"Extensivdach": [Vector3(0.112, 0.098, 0.058), Vector3.ZERO, {"fleck": 0.24, "korn": 0.34, "rau": 0.98}],
	"Beton": [Vector3(0.300, 0.300, 0.290), Vector3.ZERO, {"fleck": 0.14, "korn": 0.05, "rau": 0.82}],
	"Betonhell": [Vector3(0.340, 0.335, 0.320), Vector3.ZERO, {"fleck": 0.12, "korn": 0.05, "rau": 0.82}],
	"Rahmen": [Vector3(0.045, 0.045, 0.045), Vector3.ZERO, {"fleck": 0.05, "korn": 0.0, "rau": 0.42, "metall": 0.35}],
	"Kies": [Vector3(0.200, 0.184, 0.158), Vector3.ZERO, {"fleck": 0.30, "korn": 0.30, "rau": 0.98}],
	"Granit": [Vector3(0.158, 0.150, 0.142), Vector3(0.120, 0.115, 0.112), {"platte": Vector2(0.60, 0.60), "fuge": 0.005, "ton": 0.16, "versatz": 0.5, "fleck": 0.12, "korn": 0.10, "rau": 0.62}],
	"Stahl": [Vector3(0.330, 0.345, 0.355), Vector3.ZERO, {"fleck": 0.04, "korn": 0.0, "rau": 0.45, "metall": 0.3}],
	"Graublech": [Vector3(0.300, 0.305, 0.310), Vector3(0.280, 0.285, 0.290), {"platte": Vector2(60.0, 0.14), "fuge": 0.010, "fleck": 0.10, "korn": 0.0, "rau": 0.50, "metall": 0.25}],
	"Weissblech": [Vector3(0.560, 0.560, 0.545), Vector3(0.530, 0.530, 0.515), {"platte": Vector2(3.0, 1.0), "fuge": 0.008, "ton": 0.04, "fleck": 0.10, "korn": 0.0, "rau": 0.48}],
	"Milchglas": [Vector3(0.560, 0.580, 0.590), Vector3.ZERO, {"fleck": 0.02, "korn": 0.0, "rau": 0.20, "licht_farbe": Vector3(1.0, 0.92, 0.78), "licht_kraft": 0.9}],
	"Leuchte": [Vector3(0.700, 0.680, 0.620), Vector3.ZERO, {"fleck": 0.0, "korn": 0.0, "rau": 0.40, "licht_farbe": Vector3(1.0, 0.86, 0.66), "licht_kraft": 3.2}],
	"Laub": [Vector3(0.045, 0.075, 0.022), Vector3.ZERO, {"fleck": 0.35, "korn": 0.40, "rau": 0.85}],
	"Holz": [Vector3(0.300, 0.170, 0.080), Vector3.ZERO, {"fleck": 0.20, "korn": 0.12, "rau": 0.80}],
	"Bronzeholz": [Vector3(0.120, 0.080, 0.050), Vector3.ZERO, {"fleck": 0.18, "korn": 0.12, "rau": 0.72}],
	"Decke": [Vector3(0.560, 0.535, 0.490), Vector3.ZERO, {"fleck": 0.04, "korn": 0.0, "rau": 0.90, "licht_farbe": Vector3(1.0, 0.86, 0.66), "licht_kraft": 1.3}],
	"Blauportal": [Vector3(0.030, 0.138, 0.240), Vector3(0.024, 0.115, 0.205), {"platte": Vector2(1.05, 1.05), "fuge": 0.014, "ton": 0.12, "fleck": 0.06, "korn": 0.0, "rau": 0.30, "metall": 0.1}],
	"Elbeige": [Vector3(0.400, 0.330, 0.225), Vector3(0.375, 0.308, 0.208), {"platte": Vector2(4.0, 1.0), "fuge": 0.010, "ton": 0.05, "fleck": 0.10, "korn": 0.03, "rau": 0.72}],
	"Kragdach": [Vector3(0.300, 0.255, 0.200), Vector3(0.275, 0.232, 0.182), {"platte": Vector2(0.9, 60.0), "fuge": 0.010, "ton": 0.06, "fleck": 0.06, "korn": 0.0, "rau": 0.60, "licht_kraft": 1.0}],
	"Blaublech": [Vector3(0.006, 0.062, 0.265), Vector3(0.005, 0.056, 0.240), {"platte": Vector2(0.30, 60.0), "fuge": 0.045, "fleck": 0.06, "korn": 0.0, "rau": 0.45}],
	"Gelbblech": [Vector3(0.600, 0.250, 0.012), Vector3(0.560, 0.230, 0.011), {"platte": Vector2(1.2, 60.0), "fuge": 0.008, "ton": 0.04, "fleck": 0.05, "korn": 0.0, "rau": 0.48, "licht_farbe": Vector3(1.0, 0.86, 0.66), "licht_kraft": 1.6}],
	"Klinker": [Vector3(0.145, 0.055, 0.038), Vector3(0.105, 0.040, 0.030), {"platte": Vector2(0.25, 0.077), "fuge": 0.005, "ton": 0.22, "versatz": 0.5, "fleck": 0.10, "korn": 0.06, "rau": 0.86}],
	"Rotblech": [Vector3(0.330, 0.016, 0.016), Vector3(0.310, 0.015, 0.015), {"platte": Vector2(3.0, 1.0), "fuge": 0.007, "fleck": 0.05, "korn": 0.0, "rau": 0.45}],
	"Violett": [Vector3(0.030, 0.036, 0.145), Vector3(0.026, 0.031, 0.128), {"platte": Vector2(2.4, 1.2), "fuge": 0.010, "ton": 0.06, "fleck": 0.07, "korn": 0.0, "rau": 0.45, "metall": 0.1}],
	"Kalkstein": [Vector3(0.490, 0.405, 0.285), Vector3(0.440, 0.360, 0.250), {"platte": Vector2(1.20, 0.60), "fuge": 0.007, "ton": 0.12, "fleck": 0.12, "korn": 0.05, "rau": 0.85}],
	"Parkdeck": [Vector3(0.165, 0.158, 0.146), Vector3(0.150, 0.144, 0.133), {"platte": Vector2(7.5, 5.0), "fuge": 0.016, "ton": 0.06, "fleck": 0.14, "korn": 0.14, "rau": 0.90}],
	"Markierung": [Vector3(0.560, 0.560, 0.540), Vector3.ZERO, {"fleck": 0.16, "korn": 0.12, "rau": 0.75}],
	"Pflasterrot": [Vector3(0.230, 0.095, 0.070), Vector3.ZERO, {"fleck": 0.18, "korn": 0.10, "rau": 0.88}],
	"Pflaster": [Vector3(0.176, 0.146, 0.111), Vector3(0.148, 0.123, 0.097), {"platte": Vector2(0.20, 0.10), "fuge": 0.004, "ton": 0.16, "versatz": 0.5, "fleck": 0.20, "korn": 0.10, "rau": 0.90}],
	"Kleinpflaster": [Vector3(0.190, 0.172, 0.150), Vector3(0.140, 0.128, 0.115), {"platte": Vector2(0.11, 0.11), "fuge": 0.008, "ton": 0.26, "versatz": 0.5, "fleck": 0.18, "korn": 0.10, "rau": 0.88}],
	"Solar": [Vector3(0.012, 0.018, 0.040), Vector3(0.011, 0.016, 0.036), {"platte": Vector2(1.0, 1.7), "fuge": 0.018, "fleck": 0.03, "korn": 0.0, "rau": 0.14}],
	"Hecke": [Vector3(0.034, 0.056, 0.016), Vector3.ZERO, {"fleck": 0.45, "korn": 0.80, "rau": 0.95}],
	"Schildgrau": [Vector3(0.420, 0.430, 0.440), Vector3.ZERO, {"fleck": 0.03, "korn": 0.0, "rau": 0.45, "licht_farbe": Vector3(1.0, 0.95, 0.88), "licht_kraft": 1.0}],
	"Schildblau": [Vector3(0.010, 0.075, 0.250), Vector3.ZERO, {"fleck": 0.03, "korn": 0.0, "rau": 0.40, "licht_farbe": Vector3(0.85, 0.95, 1.0), "licht_kraft": 2.2}],
	"Gitterkorb": [Vector3(0.220, 0.230, 0.235), Vector3(0.220, 0.230, 0.235), {"platte": Vector2(0.05, 0.05), "fuge": 0.016, "fleck": 0.03, "korn": 0.0, "rau": 0.40, "metall": 0.5}],
	"Rinne": [Vector3(0.040, 0.036, 0.034), Vector3.ZERO, {"fleck": 0.10, "korn": 0.05, "rau": 0.60}],
}

## Innenraum der Haupthalle (shaders/einkauf_innen.gdshader), das Lampenlicht steckt in den Eckpunkten
const INNEN := {
	"IFliese": [Vector3(0.520, 0.475, 0.400), Vector3(0.480, 0.436, 0.364), {"platte": Vector2(0.60, 0.30), "fuge": 0.003, "ton": 0.07, "versatz": 0.5, "fleck": 0.05, "einleger": 1.0, "spiegel": 1.0}],
	"IRand": [Vector3(0.040, 0.040, 0.044), Vector3.ZERO, {"fleck": 0.10, "spiegel": 0.8}],
	"IDecke": [Vector3(0.640, 0.590, 0.490), Vector3.ZERO, {"fleck": 0.02}],
	"IWand": [Vector3(0.600, 0.560, 0.475), Vector3.ZERO, {"fleck": 0.03}],
	"IPfeiler": [Vector3(0.380, 0.320, 0.220), Vector3.ZERO, {"fleck": 0.04}],
	"ISaeule": [Vector3(0.200, 0.265, 0.300), Vector3.ZERO, {"fleck": 0.03}],
	"IHolz": [Vector3(0.400, 0.230, 0.100), Vector3.ZERO, {"fleck": 0.14}],
	"IStahl": [Vector3(0.270, 0.285, 0.300), Vector3.ZERO, {"fleck": 0.05}],
	"IStufe": [Vector3(0.220, 0.230, 0.245), Vector3(0.200, 0.210, 0.225), {"platte": Vector2(9.0, 0.05), "fuge": 0.010, "fleck": 0.05}],
	"IKissen": [Vector3(0.060, 0.044, 0.034), Vector3.ZERO, {"fleck": 0.10}],
	"IKuebel": [Vector3(0.270, 0.024, 0.032), Vector3.ZERO, {"fleck": 0.06}],
	"IGruen": [Vector3(0.085, 0.165, 0.045), Vector3.ZERO, {"fleck": 0.20}],
	"ILeuchte": [Vector3(1.0, 0.800, 0.400), Vector3.ZERO, {"fleck": 0.0, "selbst": 1.15}],
	"ITag": [Vector3(0.860, 0.930, 1.0), Vector3.ZERO, {"fleck": 0.0, "selbst": 1.0, "himmel": 1.0}],
	"Ladenglas": [Vector3.ONE, Vector3.ZERO, {"laden": 1.0}],
	"Schaufenster": [Vector3.ONE, Vector3.ZERO, {"laden": 1.0, "aussen": 1.0, "fuss": 4.12}],
	"Schaufensterturm": [Vector3.ONE, Vector3.ZERO, {"laden": 1.0, "aussen": 1.0, "fuss": 3.70}],
	"ISchildA": [Vector3(0.620, 0.040, 0.040), Vector3.ZERO, {"fleck": 0.0, "selbst": 0.85}],
	"ISchildB": [Vector3(0.050, 0.180, 0.620), Vector3.ZERO, {"fleck": 0.0, "selbst": 0.85}],
	"ISchildC": [Vector3(0.780, 0.760, 0.700), Vector3.ZERO, {"fleck": 0.0, "selbst": 0.75}],
	"ISchildD": [Vector3(0.040, 0.420, 0.120), Vector3.ZERO, {"fleck": 0.0, "selbst": 0.80}],
}
## Lampen der Halle für Menschen und Spielfigur bei Dunkelheit, ohne Schatten: [Ort in Modellachsen, Reichweite]
const LAMPEN := [[Vector3(6.0, 1.4, 124.0), 12.0], [Vector3(24.0, 4.5, 124.0), 15.0], [Vector3(41.0, 1.4, 124.0), 12.0], [Vector3(64.0, 6.5, 124.5), 19.0], [Vector3(90.0, 6.5, 124.5), 19.0]]

## Räume unter Dächern, in Modellachsen: Hier fällt kein Regen (Gruppe „trocken“, env_manager.gd)
const TROCKEN := {
	"elbe_halle": [AABB(Vector3(-9.6, -3.0, 117.5), Vector3(56.6, 10.3, 13.0)), AABB(Vector3(46.5, -2.3, 108.5), Vector3(62.0, 9.7, 32.0)), AABB(Vector3(49.0, 7.4, 114.0), Vector3(57.0, 5.0, 21.0))],
	"elbe_front": [AABB(Vector3(-9.5, -4.0, 22.0), Vector3(8.0, 15.4, 86.0)), AABB(Vector3(-9.5, -4.0, 140.0), Vector3(8.0, 15.4, 86.0))],
	"elbe_nordhaus": [AABB(Vector3(-50.0, -3.0, -26.6), Vector3(104.0, 13.2, 13.8))],
	"elbe_stadthaus": [AABB(Vector3(39.0, -3.0, 424.0), Vector3(107.0, 14.4, 11.0))],
	"elbe_rampe": [AABB(Vector3(186.6, -2.6, -0.4), Vector3(28.0, 13.4, 31.9))],
}
## Sitzinseln der Halle (kuebel() in halle.py) und was sonst im Weg steht: [a, b, halbe Breite], für beide Ebenen
const INSELN := {
	-2.05: [Vector2(6.0, 124.0), Vector2(37.5, 124.0), Vector2(53.5, 119.5), Vector2(100.5, 119.0)],
	3.05: [Vector2(42.5, 124.0), Vector2(5.0, 124.0), Vector2(54.0, 130.0), Vector2(77.0, 113.2), Vector2(77.5, 135.6), Vector2(100.5, 131.0)],
}
const IM_WEG := [[63.3, 125.4, 0.9], [71.8, 125.4, 0.9], [80.3, 125.4, 0.9], [68.5, 127.6, 1.2], [77.5, 121.4, 1.2], [70.0, 121.0, 1.2], [79.0, 128.2, 1.2],
	[84.0, 124.5, 2.6], [88.0, 124.5, 2.6], [92.0, 124.5, 2.6], [96.0, 124.5, 2.6]]
const OFFEN := Vector2(9.5, 20.0)          # Öffnungszeit, danach ist die Halle leer

static var _mats := {}
static var _schloss := Mutex.new()

var _terrain: Terrain
var _kachel: Tile
var _lage := Transform3D.IDENTITY      # eigene Kopie: Im Hintergrundauftrag darf der Knoten nicht gefragt werden
var _belag := ""               # Datei mit den Belagflächen, leer bei Bauteilen
var _auftrag := -1


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	if not enabled:
		return
	var hier := Vector2i(tile.e_km, tile.n_km)
	for ort: String in ORTE:
		var soll := 0
		var fertig := 0
		for e: Dictionary in TEILE:
			if World.quitting:
				return
			if e["ort"] != ort or e["kachel"] != hier:
				continue
			soll += 1
			var modul := bauen(e, noise)
			if modul != null:
				tile._mods.append(modul)
				fertig += 1
		if not hier in ORTE[ort]["boden"]:
			continue
		if fertig < soll:                          # fehlt ein Modell, bleiben die Häuser und Autos der Karte stehen
			continue
		tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not String(b.get("gid", "")) in WEG[ort])
		raeumen(tile.city, ort)
		wege(tile.city, ort)
		var belag := "%sboden_%s_%d.json" % [DIR, ort, hier.y]
		if FileAccess.file_exists(belag):
			werkstoffe(noise)
			var b := Einkauf.new()
			b.name = "EinkaufBelag" + ort.to_pascal_case()
			b.transform = lage(ort)
			b._terrain = tile.terrain
			b._kachel = tile
			b._lage = b.transform
			b._belag = belag
			tile._mods.append(b)
			stellplaetze(tile, belag, ort)


static func lage(ort: String) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, float(ORTE[ort]["dreh"])), ORTE[ort]["ort"])


static func raeumen(city: Dictionary, ort: String) -> void:
	var life: Dictionary = city.get("life", {})
	var zurueck := lage(ort).affine_inverse()
	var weite: float = RAEUMEN[ort]["baum"]
	var parkplatz: Rect2 = RAEUMEN[ort].get("parkplatz", Rect2())
	# Dritte Angabe: Stelle der Ostkoordinate im Eintrag, wie in facade_parts.gd
	for e: Array in [[city, "trees", 0], [city, "lamps", 0], [city, "props", 0], [city, "parked", 0], [city, "manholes", 0], [city, "grates", 0], [life, "furniture", 1], [life, "litter", 1]]:
		var o := int(e[2])
		var baum: bool = e[1] == "trees"
		var lst: Array = (e[0] as Dictionary).get(e[1], [])
		var bleibt := lst.filter(func(q: Array) -> bool:
			var d := zurueck * Vector3(q[o], 0.0, q[o + 1])
			if baum and parkplatz.has_point(Vector2(d.x, d.z)):
				return true
			for f: Rect2 in RAEUMEN[ort]["flaeche"]:
				if f.grow(weite if baum else 0.0).has_point(Vector2(d.x, d.z)):
					return false
			return true)
		if baum and parkplatz.has_area():              # die Bäume der Karte stehen in den Hecken, bis auf gut einen Meter Messfehler
			bleibt = bleibt.map(func(q: Array) -> Array:
				var d := zurueck * Vector3(q[0], 0.0, q[1])
				if not parkplatz.has_point(Vector2(d.x, d.z)):
					return q
				var b: float = RAEUMEN[ort]["hecken"][0]
				for h: float in RAEUMEN[ort]["hecken"]:
					if absf(h - d.z) < absf(b - d.z):
						b = h
				# Die beiden nördlichen Reihen enden früher, dort schwenkt die Fahrgasse nach innen (ost() in elbepark.py)
				var w := lage(ort) * Vector3(clampf(d.x, -89.0, -26.5 if b < 20.0 else -19.5), 0.0, b)
				var neu := q.duplicate()
				neu[0] = w.x
				neu[1] = w.z
				return neu)
			(e[0] as Dictionary)[e[1]] = bleibt
		elif bleibt.size() < lst.size():
			(e[0] as Dictionary)[e[1]] = bleibt


static func wege(city: Dictionary, ort: String) -> void:
	var t := lage(ort)
	var umrisse: Array[PackedVector2Array] = []
	var rahmen := Rect2()
	for h: Array in HAUS[ort]:
		var u := PackedVector2Array()
		for i in range(0, h.size(), 2):
			var w := t * Vector3(h[i], 0.0, h[i + 1])
			u.append(Vector2(w.x, w.z))
			rahmen = Rect2(u[0], Vector2.ZERO) if umrisse.is_empty() and i == 0 else rahmen.expand(u[-1])
		umrisse.append(u)
	if umrisse.is_empty():
		return
	var bleibt: Array = []
	for r: Dictionary in city["roads"]:
		var linie := PackedVector2Array()
		var nah := false
		for p: Array in r["pts"]:
			linie.append(Vector2(p[0], p[1]))
			nah = nah or rahmen.has_point(linie[-1])
		if not nah:
			bleibt.append(r)
			continue
		var stuecke: Array[PackedVector2Array] = [linie]
		for u in umrisse:
			var weiter: Array[PackedVector2Array] = []
			for s in stuecke:
				weiter.append_array(Geometry2D.clip_polyline_with_polygon(s, u))
			stuecke = weiter
		if stuecke.size() == 1 and stuecke[0].size() == linie.size() and stuecke[0][0].distance_to(linie[0]) < 0.01 and stuecke[0][-1].distance_to(linie[-1]) < 0.01:
			bleibt.append(r)
			continue
		for s in stuecke:
			var lang := 0.0
			for i in s.size() - 1:
				lang += s[i].distance_to(s[i + 1])
			if lang < 4.0:
				continue
			var neu := r.duplicate()
			neu["pts"] = Array(s).map(func(q: Vector2) -> Array: return [q.x, q.y, _hoehe(r["pts"], q)])
			bleibt.append(neu)
	city["roads"] = bleibt
	# Verkehrsnetz: Kanten im Haus entfallen. Die Zufahrten der Knoten nennen ihre Kante über deren Platz in der Liste
	var graph: Dictionary = city.get("graph", {})
	var platz := {}
	var kanten: Array = []
	var alle: Array = graph.get("edges", [])
	for i in alle.size():
		var drin := false
		for p: Array in alle[i]["pts"]:
			var q := Vector2(p[0], p[1])
			if rahmen.has_point(q):
				for u in umrisse:
					drin = drin or Geometry2D.is_point_in_polygon(q, u)
		if not drin:
			platz[i] = kanten.size()
			kanten.append(alle[i])
	if kanten.size() < alle.size():
		graph["edges"] = kanten
		for nd: Dictionary in graph.get("nodes", []):
			if nd.has("app"):
				nd["app"] = (nd["app"] as Array).filter(func(a: Array) -> bool: return platz.has(int(a[0])))
				for a: Array in nd["app"]:
					a[0] = platz[int(a[0])]


## Höhe der Straßenachse [x, z, y] an einer Schnittstelle
static func _hoehe(pts: Array, q: Vector2) -> float:
	var best := INF
	var y: float = pts[0][2]
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var c := Geometry2D.get_closest_point_to_segment(q, a, b)
		if c.distance_to(q) < best:
			best = c.distance_to(q)
			y = lerpf(pts[i][2], pts[i + 1][2], a.distance_to(c) / maxf(a.distance_to(b), 0.001))
	return y


## Autos auf den Stellplätzen laufen über parked_cars.gd wie alle geparkten Wagen der Stadt: [x, z, Gier, Kennzahl]
static func stellplaetze(tile: Tile, datei: String, ort: String) -> void:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(datei))
	if not d is Dictionary:
		return
	var t := lage(ort)
	for p: Array in (d as Dictionary).get("autos", []):
		var w := t * Vector3(p[0], 0.0, p[1])
		var platz: Array = [w.x, w.z, float(p[2]) + float(ORTE[ort]["dreh"]), int(p[3])]
		if p.size() > 4:                            # auf dem Parkdeck, das kein Gelände ist
			platz.append(float(p[4]))
		(tile.city["parked"] as Array).append(platz)
	# Auf Platten und Pflaster wächst nichts. Die Karte kennt dort Beete und Rasen, ihr Bewuchs stieße sonst durch den Belag
	var kahl: Array = []
	for f: Array in (d as Dictionary)["flaechen"]:
		if f[0] == "Markierung":
			continue
		var ring: Array = []
		for q: Vector2 in [Vector2(f[1], f[2]), Vector2(f[3], f[2]), Vector2(f[3], f[4]), Vector2(f[1], f[4])]:
			var w := t * Vector3(q.x, 0.0, q.y)
			ring.append([w.x, w.z])
		kahl.append([ring])
	GroundCover.haeuser_sperren(tile.terrain, kahl)


static func bauen(e: Dictionary, noise: Texture2D) -> Einkauf:
	var pfad: String = DIR + e["datei"] + ".glb"
	var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
	if szene == null:
		push_warning("Einkauf: %s fehlt, die Häuser der Karte bleiben stehen" % e["datei"])
		return null
	werkstoffe(noise)
	var modul := Einkauf.new()
	modul.name = "Einkauf" + String(e["datei"]).to_pascal_case()
	modul.transform = lage(e["ort"])
	var root := szene.instantiate()
	modul.setzen(root, float(e["nah"]), float(e["mittel"]), e["datei"] in LAMELLEN)
	root.free()
	for a: AABB in TROCKEN.get(e["datei"], []):
		var t := Node3D.new()
		t.name = "Trocken"
		t.transform = Transform3D(Basis.from_scale(a.size), a.get_center())
		t.add_to_group("trocken")
		modul.add_child(t)
	if e["datei"] == "elbe_halle":
		modul._besucher()
		modul._lampen_setzen()
		for c in modul.get_children():               # liegt ganz im Haus, dessen Dach den Schatten schon wirft
			if c is MeshInstance3D:
				(c as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return modul


func setzen(root: Node, nah: float, mittel: float, grob: bool) -> void:
	var netze := {}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var nm := String(n.name)
		netze[nm.get_slice("_", nm.get_slice_count("_") - 1)] = (n as MeshInstance3D).mesh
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
				push_warning("Einkauf: Werkstoff fehlt: %s" % nm)
		add_child(mi)
		if grob and s[0] == "nah":
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var schatten := MeshInstance3D.new()
			schatten.name = "schatten"
			schatten.mesh = netze["mittel"]
			schatten.custom_aabb = huelle
			schatten.visibility_range_end = nah
			schatten.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			schatten.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			for i in schatten.mesh.get_surface_count():
				schatten.set_surface_override_material(i, _mats.get(String(schatten.mesh.surface_get_material(i).resource_name)))
			add_child(schatten)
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


# --- Lampen der Halle -------------------------------------------------------------------------------------------

var _lampen: Array[OmniLight3D] = []
var _dunkel := -1.0


func _lampen_setzen() -> void:
	for q: Array in LAMPEN:
		var l := OmniLight3D.new()
		l.position = q[0]
		l.omni_range = q[1]
		l.light_color = Color(1.0, 0.91, 0.76)
		l.light_specular = 0.2
		l.light_energy = 0.0
		l.visible = false
		l.shadow_enabled = false
		l.distance_fade_enabled = true
		l.distance_fade_begin = 50.0
		l.distance_fade_length = 20.0
		add_child(l)
		_lampen.append(l)
	var t := Timer.new()
	t.wait_time = 0.5
	t.autostart = true
	t.timeout.connect(_leute_zeigen)
	t.timeout.connect(_lampen_stellen)
	add_child(t)


func _lampen_stellen() -> void:
	var flut := maxf(Landmarks._night_last, 0.0)
	if absf(flut - _dunkel) < 0.01:
		return
	_dunkel = flut
	for l in _lampen:
		l.visible = flut > 0.02
		l.light_energy = flut


# --- Besucher ---------------------------------------------------------------------------------------------------

var _leute: Node3D


## Etwa fünfzig Menschen in der Haupthalle, mit denselben Figuren wie in den Bahnhofshallen (hallenleute.gd)
func _besucher() -> void:
	var z := RandomNumberGenerator.new()
	z.seed = 1996                       # Eröffnungsjahr
	var t := lage("elbe")
	var wer := {}
	var da: Array[Vector3] = []
	var stellen := func(haltung: String, p: Vector3, blick: Vector2, abstand: float) -> bool:
		for q in da:
			if q.distance_to(p) < abstand:
				return false
		if abstand > 0.5:
			for h: Array in IM_WEG:
				if p.y < 0.0 and Vector2(p.x - h[0], p.z - h[1]).length() < float(h[2]) + 0.35:
					return false
			for i: Vector2 in INSELN[-2.05 if p.y < 0.0 else 3.05]:
				if maxf(absf(p.x - i.x), absf(p.z - i.y)) < 1.5:
					return false
		da.append(p)
		if not wer.has(haltung):
			wer[haltung] = []
		var d := t.basis * Vector3(blick.x, 0.0, blick.y)
		(wer[haltung] as Array).append(Transform3D(Basis(Vector3.UP, atan2(d.x, d.z) + z.randf_range(-0.3, 0.3)).scaled(Vector3.ONE * z.randf_range(0.95, 1.05)), t * p))
		return true
	# Sitzinseln: Blick nach außen, je Seite zwei Plätze
	for y: float in INSELN:
		for i: Vector2 in INSELN[y]:
			for s: Vector2 in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
				for q: float in [-0.36, 0.36]:
					if z.randf() < 0.22:
						stellen.call("sitzt%d" % z.randi_range(0, 3), Vector3(i.x + s.x * 0.80 - s.y * q, y + 0.46, i.y + s.y * 0.80 + s.x * q), s, 0.5)
	for y: float in INSELN:
		# Ladenstraße: vor den Schaufenstern
		for _i in 7 if y < 0.0 else 4:
			var s := -1.0 if z.randf() < 0.5 else 1.0
			stellen.call("steht%d" % z.randi_range(0, 1), Vector3(z.randf_range(3.0, 46.0), y, 124.0 + s * z.randf_range(5.0, 5.5)), Vector2(z.randf_range(-0.4, 0.4), s), 0.9)
		# rund um den Mittelplatz ebenso
		for _i in 6:
			var w := z.randf_range(-2.5, 2.5)
			var p := Vector2(29.6 * cos(w), 14.6 * sin(w))
			stellen.call("steht%d" % z.randi_range(0, 1), Vector3(77.5 + p.x, y, 124.5 + p.y), Vector2(p.x / 961.0, p.y / 256.0).normalized(), 0.9)
	# zu zweit im Gespräch oder nebeneinander unterwegs: unten in Straße und Platz, oben nur neben den Öffnungen
	for o: Array in [[-2.05, 3.0, 46.0, 120.0, 128.0, 6], [-2.05, 55.0, 99.0, 115.5, 133.5, 7], [3.05, 1.5, 12.0, 120.0, 128.0, 2], [3.05, 33.0, 46.0, 120.0, 128.0, 2], [3.05, 62.0, 94.0, 132.6, 136.5, 2]]:
		for _i in int(o[5]):
			var p := Vector3(z.randf_range(o[1], o[2]), o[0], z.randf_range(o[3], o[4]))
			var w := z.randf() * TAU
			var r := Vector2(cos(w), sin(w))
			var allein := z.randf() < 0.3
			var nebeneinander := z.randf() < 0.45
			if stellen.call("steht%d" % z.randi_range(0, 1), p, Vector2(-r.y, r.x) if nebeneinander else r, 0.95) and not allein:
				stellen.call("steht%d" % z.randi_range(0, 1), p + Vector3(r.x, 0.0, r.y) * (0.62 if nebeneinander else 0.85), Vector2(-r.y, r.x) if nebeneinander else -r, 0.55)
	# am Geländer über dem Platz; im Osten kommt die Rolltreppe an
	for _i in 6:
		var w := z.randf_range(0.5, TAU - 0.5)
		stellen.call("lehnt%d" % z.randi_range(0, 1), Vector3(77.5 + 17.42 * cos(w), 3.05, 124.5 + 6.92 * sin(w)), Vector2(-cos(w) / 17.0, -sin(w) / 6.5).normalized(), 0.8)
	_leute = Node3D.new()
	_leute.name = "Besucher"
	_leute.transform = t.affine_inverse()          # die Figuren zählen in Weltachsen
	_leute.visible = false
	add_child(_leute)
	Hallenleute.einrichten(_leute, wer, (TROCKEN["elbe_halle"] as Array).map(func(a: AABB) -> Transform3D: return t * Transform3D(Basis.from_scale(a.size), a.get_center())), z)


## Nur für Kameras in der Halle oder kurz vor dem Portal, sonst zeichnete die Grafikkarte sie hinter den Wänden mit
func _leute_zeigen() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or _leute == null:
		return
	var ich := global_transform.affine_inverse() * cam.global_position
	_leute.visible = Timetable.hours >= OFFEN.x and Timetable.hours < OFFEN.y and AABB(Vector3(-9.6, -3.0, 108.5), Vector3(118.1, 11.0, 32.0)).grow(30.0).has_point(ich)


# --- Belag ------------------------------------------------------------------------------------------------------
# Platten, Pflaster und Markierungen folgen der fertigen Oberfläche samt Gehwegen. Die gibt es erst nach dem Straßenbau, der nach diesem Skript an der
# Reihe ist. Deshalb rechnet ein Hintergrundauftrag die Netze, sobald die Kachel im Baum hängt.

func _ready() -> void:
	if _belag != "":
		_auftrag = WorkerThreadPool.add_task(_belag_rechnen, false, "Belag Einkauf")


func _exit_tree() -> void:
	if _auftrag >= 0:
		WorkerThreadPool.wait_for_task_completion(_auftrag)
		_auftrag = -1


func _belag_rechnen() -> void:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(_belag))
	if not d is Dictionary:
		return
	var lager := {}                       # [Werkstoff, Sichtweite] -> Punkte
	for f: Array in (d as Dictionary)["flaechen"]:
		if World.quitting or not is_instance_valid(_terrain):
			return
		# [Werkstoff, a0, b0, a1, b1, Höhe über Boden, Fugen, Sichtweite]
		var key := [f[0], float(f[7])]
		if not lager.has(key):
			lager[key] = [PackedVector3Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array()]
		_flaeche(lager[key], Vector2(f[1], f[2]), Vector2(f[3], f[4]), float(f[5]), float(f[6]), f[0] in ["Plattenweg", "Kleinpflaster"])
	var netze: Array = []
	for key: Array in lager:
		var l: Array = lager[key]
		var nrm := PackedVector3Array()
		nrm.resize((l[0] as PackedVector3Array).size())
		nrm.fill(Vector3.UP)
		var arr: Array = []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = l[0]
		arr[Mesh.ARRAY_NORMAL] = nrm
		arr[Mesh.ARRAY_TEX_UV] = l[1]
		arr[Mesh.ARRAY_COLOR] = l[2]
		arr[Mesh.ARRAY_INDEX] = l[3]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		netze.append([mesh, key[0], key[1]])
	# Leuchten: [x, z, Höhe über Gelände, null] oder auf dem Deck [x, z, Höhe, Bodenhöhe]
	var koepfe: Array = []
	var flecken: Array = []
	for q: Array in (d as Dictionary).get("licht", []):
		var w := _lage * Vector3(q[0], 0.0, q[1])
		var deck: bool = q[3] != null
		var boden: float = float(q[3]) if deck else _terrain.height_at(w.x, w.z)
		var weit := 9.0 if deck else 13.0          # auf dem Deck kleiner, sonst ragt der Fleck über die Brüstung ins Leere
		koepfe.append(Vector3(w.x, float(q[2]) + (0.0 if deck else boden), w.z))
		flecken.append(Transform3D(Basis().scaled(Vector3(weit, 1.0, weit)), Vector3(q[0], boden + 0.06, q[1])))
	_belag_haengen.call_deferred(netze, koepfe, flecken)


## Rechteck in Modellachsen, auf ein Raster von höchstens einem Meter geteilt: feiner ist auch das Gelände nicht
func _flaeche(l: Array, von: Vector2, bis: Vector2, hoch: float, fugen: float, heben: bool) -> void:
	var nx := maxi(1, ceili((bis.x - von.x) / 1.0))
	var nz := maxi(1, ceili((bis.y - von.y) / 1.0))
	var p: PackedVector3Array = l[0]
	var uv: PackedVector2Array = l[1]
	var c: PackedColorArray = l[2]
	var idx: PackedInt32Array = l[3]
	var n0 := p.size()
	for j in nz + 1:
		for i in nx + 1:
			var q := Vector2(lerpf(von.x, bis.x, float(i) / nx), lerpf(von.y, bis.y, float(j) / nz))
			var w := _lage * Vector3(q.x, 0.0, q.y)
			var grund := _terrain.height_at(w.x, w.z)
			var y := grund
			if heben:                                  # Gehflächen ohne Markierung darauf: höchster Punkt ringsum, sonst stößt an Hauswänden der Rasen durch
				for d: Vector2 in [Vector2(0.6, 0.6), Vector2(-0.6, 0.6), Vector2(0.6, -0.6), Vector2(-0.6, -0.6)]:
					y = maxf(y, minf(_terrain.height_at(w.x + d.x, w.z + d.y), grund + 0.12))
			p.append(Vector3(q.x, y + hoch, q.y))
			uv.append(q)
			c.append(Color(1.0, fugen, 0.5, 0.0))
	for j in nz:
		for i in nx:
			var a := n0 + j * (nx + 1) + i
			idx.append_array(PackedInt32Array([a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1]))
	# Gepackte Felder kommen als Kopie aus dem Array, deshalb zurückschreiben
	l[0] = p
	l[1] = uv
	l[2] = c
	l[3] = idx


func _belag_haengen(netze: Array, koepfe: Array, flecken: Array) -> void:
	if _auftrag >= 0:
		WorkerThreadPool.wait_for_task_completion(_auftrag)
		_auftrag = -1
	for n: Array in netze:
		var mi := MeshInstance3D.new()
		mi.name = "Belag" + String(n[1])
		mi.mesh = n[0]
		mi.material_override = _mats.get(n[1])
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = n[2]
		add_child(mi)
	if koepfe.is_empty() or _kachel == null or _kachel.dressing == null:
		return
	# Echte Lichter verteilt street_lights.gd aus seinem festen Vorrat, in der Ferne bleibt der Lichtfleck am Boden
	for k: Vector3 in koepfe:
		_kachel.dressing.lamp_heads.append(k)
		_kachel.dressing.lamp_kinds.append(0)
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/light_pool.gdshader")
	m.set_shader_parameter("color", Color(0.98, 0.95, 0.88))
	quad.material = m
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = quad
	RenderUtil.fill_multimesh(mm, flecken)
	var fi := MultiMeshInstance3D.new()
	fi.name = "Lichtflecken"
	fi.multimesh = mm
	fi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fi)


# --- Werkstoffe -------------------------------------------------------------------------------------------------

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
		for nm: String in ["Bueroglas", "Blauglas", "Turmfenster"]:
			var g := ShaderMaterial.new()
			g.shader = glas
			if nm == "Blauglas":                       # blau beschichtetes Spiegelglas am Möbelhaus und über dem Haupteingang
				g.set_shader_parameter("vorn", 0.30)
				g.set_shader_parameter("spiegel_ton", Vector3(0.50, 0.80, 1.12))
				g.set_shader_parameter("durch_ton", Vector3(0.30, 0.55, 0.85))
				g.set_shader_parameter("gegen", 0.08)
			elif nm == "Turmfenster":                   # Wohn- und Arbeitszimmer im Hochhaus: abends gemütlicher als ein Großraumbüro
				g.set_shader_parameter("vorn", 0.18)
				g.set_shader_parameter("durch_ton", Vector3(1.05, 0.86, 0.60))
				g.set_shader_parameter("gegen", 0.16)
			else:                                       # an Parkplatz und Platz steht wenig gegenüber, die Scheiben zeigen viel Himmel
				g.set_shader_parameter("vorn", 0.18)
				g.set_shader_parameter("gegen", 0.16)
			Moderne._himmel(g)
			_mats[nm] = g
		var fern := ShaderMaterial.new()
		fern.shader = load("res://shaders/wtc_fern.gdshader")
		Moderne._himmel(fern)
		_mats["Fern"] = fern
		var innen: Shader = load("res://shaders/einkauf_innen.gdshader")
		for nm: String in INNEN:
			var m := ShaderMaterial.new()
			m.shader = innen
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("farbe", INNEN[nm][0])
			m.set_shader_parameter("farbe2", INNEN[nm][1])
			for k: String in INNEN[nm][2]:
				m.set_shader_parameter(k, INNEN[nm][2][k])
			_mats[nm] = m
		var klar := ShaderMaterial.new()                 # Glasgeländer und Windfang
		klar.shader = load("res://shaders/moderne_glas.gdshader")
		klar.set_shader_parameter("glas_rau", 0.03)
		klar.set_shader_parameter("toenung", 0.07)
		klar.set_shader_parameter("spiegel", 0.55)
		klar.set_shader_parameter("gegen_boden", 2.0)
		Moderne._himmel(klar)
		_mats["Gelaenderglas"] = klar
	_schloss.unlock()
