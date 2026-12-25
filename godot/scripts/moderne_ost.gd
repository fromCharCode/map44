extends RefCounted
## Ostseite des Altmarkts: Haus Altmarkt, Altmarkt 4 bis 6, Wilsdruffer Straße und Weiße Gasse. Liste, Werkstoffe und Kartenanpassung für moderne.gd,
## Aufbau der Tabellen wie in moderne_altmarkt.gd.

const GID := "DESNATPU1000Gnne"
const ARKADE_GID := "DESNATPU1000HVmG"                  # niedriger Bau vor der Wilsdruffer Straße, unten offen über der Weißen Gasse
const HOF1_GID := "DESNATPU1000BPpz"                    # zwei flache Hofbauten, im Modell der Wilsdruffer Straße enthalten
const HOF2_GID := "DESNATPU1000G9fA"
const GRUPPE := "AltmarktOst"
const WARM := Vector3(1.0, 0.88, 0.70)
const FERN := {}

const BAUTEN := [
	{"file": "os_haus.glb", "x": 623.0, "y": 0.0, "z": 79.0, "yaw": 0.0, "name": "HausAltmarkt", "gruppe": GRUPPE, "gids": [GID, ARKADE_GID, HOF1_GID, HOF2_GID], "gegen": [Vector4(60.0, 145.0, 45.0, 60.0), Vector4(27.0, 26.0, 21.0, 27.0)], "fern": FERN, "stufen": Vector2(90.0, 240.0)},
	{"file": "os_zeile.glb", "x": 612.0, "y": 0.0, "z": 120.0, "yaw": 0.0, "name": "AltmarktOstZeile", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(20.0, 140.0, 60.0, 60.0), Vector4(20.0, 26.0, 27.0, 27.0)], "fern": FERN, "stufen": Vector2(100.0, 250.0)},
	# 80 m Straßenfront, die Sichtweite zählt ab der Mitte
	{"file": "os_wils.glb", "x": 690.0, "y": 0.0, "z": 100.0, "yaw": 0.0, "name": "WilsdrufferStrasse", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(45.0, 60.0, 32.0, 18.0), Vector4(20.0, 27.0, 23.0, 23.0)], "fern": FERN, "stufen": Vector2(110.0, 260.0)},
]

# Oberflächen im Shader landmark_stone, Farben linear als [hell, mittel, dunkel]
const FLAECHEN := {
	"OSandstein": [[0.590, 0.470, 0.305], [0.455, 0.352, 0.222], [0.205, 0.168, 0.116], {"fuge": 0.005, "quader": [1.05, 0.46], "ton": 0.28, "streu": 0.09, "korn": 0.32, "rau": 0.88, "jung": 0.18}],
	"OQuader": [[0.590, 0.475, 0.312], [0.460, 0.360, 0.230], [0.205, 0.168, 0.116], {"fuge": 0.014, "quader": [1.10, 0.56], "ton": 0.26, "streu": 0.08, "korn": 0.32, "rau": 0.88, "jung": 0.18}],
	"OSandsteinGrau": [[0.420, 0.375, 0.300], [0.315, 0.278, 0.222], [0.150, 0.134, 0.108], {"fuge": 0.005, "quader": [1.05, 0.46], "ton": 0.18, "korn": 0.34, "rau": 0.90, "jung": 0.10}],
	"OSims": [[0.560, 0.462, 0.320], [0.425, 0.345, 0.236], [0.180, 0.150, 0.108], {"korn": 0.35, "rau": 0.88, "jung": 0.14}],
	"OSimsDunkel": [[0.270, 0.232, 0.178], [0.180, 0.152, 0.114], [0.070, 0.061, 0.048], {"korn": 0.40, "rau": 0.90, "jung": 0.05}],
	"OPutzHell": [[0.720, 0.672, 0.540], [0.650, 0.602, 0.478], [0.420, 0.382, 0.300], {"korn": 0.16, "rau": 0.88}],
	"OPutzKopf": [[0.705, 0.615, 0.395], [0.635, 0.548, 0.345], [0.405, 0.345, 0.222], {"korn": 0.18, "rau": 0.88}],
	"OPutzRosa": [[0.660, 0.392, 0.260], [0.590, 0.342, 0.224], [0.375, 0.220, 0.150], {"korn": 0.20, "rau": 0.88}],
	"OPutzOcker": [[0.665, 0.492, 0.255], [0.590, 0.428, 0.216], [0.365, 0.266, 0.144], {"korn": 0.20, "rau": 0.88}],
	"OPutzGruen": [[0.585, 0.552, 0.300], [0.515, 0.482, 0.256], [0.322, 0.300, 0.168], {"korn": 0.20, "rau": 0.88}],
}

# [Farbe linear, Rauheit, Metall, {deckt: Durchsicht}]
const EINFACH := {
	"OGelaender": [Color(0.260, 0.220, 0.165), 0.90, 0.0, {"deckt": 0.62}],
}
const INNEN := {}

# Bleche, Grate und Bronze (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	# Ziegeldächer (Muster 11), Farben nach Turmfotos von der Kreuzkirche
	"OZiegel": [Color(0.300, 0.106, 0.066), 0.86, 0.0, 0.45, 11, {"platte": Vector2(0.180, 0.165), "fuge": 0.005, "wechsel": 0.10, "ableiter": 9.6, "farbe2": Vector3(0.220, 0.077, 0.049), "farbe3": Vector3(0.360, 0.134, 0.082)}],
	"OZiegelDunkel": [Color(0.175, 0.090, 0.064), 0.86, 0.0, 0.45, 11, {"platte": Vector2(0.180, 0.165), "fuge": 0.005, "wechsel": 0.10, "ableiter": 9.6, "farbe2": Vector3(0.120, 0.064, 0.048), "farbe3": Vector3(0.225, 0.116, 0.078)}],
	"OFirst": [Color(0.235, 0.088, 0.058), 0.86, 0.0, 0.50, 0, {}],
	"OSchiefer": [Color(0.090, 0.099, 0.108), 0.58, 0.35, 0.35, 0, {}],
	"ODachkasten": [Color(0.520, 0.470, 0.350), 0.70, 0.0, 0.35, 0, {}],
	"OBronze": [Color(0.052, 0.045, 0.034), 0.46, 0.65, 0.35, 0, {}],
}

# [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"OLaternenglas": [Color(0.78, 0.71, 0.56), Color(1.0, 0.80, 0.54), 0.0, 8.0],
}
const KLAR := {}
const DURCHSICHTIG := ["OGelaender"]

# Hausecken in Spielkoordinaten (Kataster) ohne den offenen Hof, dessen Bäume stehen bleiben
const UMRISS: Array[Vector2] = [Vector2(617.70, 60.80), Vector2(636.10, 65.10), Vector2(635.00, 69.90), Vector2(685.25, 82.35), Vector2(685.67, 80.65), Vector2(698.97, 83.95),
	Vector2(698.55, 85.64), Vector2(713.30, 89.30), Vector2(710.40, 108.30), Vector2(702.60, 134.00), Vector2(682.50, 127.20), Vector2(687.00, 114.00), Vector2(692.60, 115.90),
	Vector2(698.50, 98.80), Vector2(670.50, 92.40), Vector2(669.00, 98.30), Vector2(644.00, 92.50), Vector2(640.50, 108.50), Vector2(628.60, 105.90), Vector2(624.00, 124.00),
	Vector2(621.90, 125.20), Vector2(617.00, 145.40), Vector2(620.20, 146.20), Vector2(615.90, 162.30), Vector2(598.40, 157.60), Vector2(602.80, 141.50), Vector2(603.50, 141.70),
	Vector2(615.20, 93.80), Vector2(610.30, 92.70)]
# Schwellen der Läden: Das Pflaster davor läuft auf die Türhöhe zu, [Umriss, Höhe, Auslauf]. Vor dem Haus Altmarkt nicht, dort führen Stufen hinauf
const BOEDEN := [
	[[Vector2(613.52, 100.60), Vector2(603.48, 141.70), Vector2(604.18, 141.87), Vector2(614.22, 100.77)], 0.95, 4.0],
	[[Vector2(602.78, 141.49), Vector2(598.38, 157.59), Vector2(599.08, 157.78), Vector2(603.48, 141.68)], 1.05, 3.0],
	[[Vector2(713.30, 89.28), Vector2(698.55, 85.62), Vector2(698.38, 86.32), Vector2(713.13, 89.98)], 0.80, 3.0],
	[[Vector2(698.97, 83.93), Vector2(685.67, 80.63), Vector2(685.50, 81.33), Vector2(698.80, 84.62)], 0.80, 3.0],
	[[Vector2(685.25, 82.33), Vector2(639.83, 71.07), Vector2(639.66, 71.77), Vector2(685.08, 83.03)], 0.80, 3.0],
	[[Vector2(702.62, 134.01), Vector2(710.42, 108.31), Vector2(709.73, 108.10), Vector2(701.93, 133.80)], 0.80, 3.0],
	[[Vector2(710.42, 108.30), Vector2(713.32, 89.30), Vector2(712.61, 89.19), Vector2(709.71, 108.19)], 0.80, 3.0],
]
const ARKADE: Array[Vector2] = [Vector2(748.20, 92.00), Vector2(703.10, 81.50), Vector2(702.30, 85.30), Vector2(714.00, 88.50), Vector2(713.00, 97.60), Vector2(732.10, 102.20), Vector2(733.60, 92.80), Vector2(747.30, 96.10)]
const ORTE := [
	{"gid": GID, "gids": [GID, HOF1_GID, HOF2_GID], "umriss": UMRISS, "boeden": BOEDEN},
	# Unter dem Arkadenbau laufen Gehweg und Gasse durch: Das Gelände bleibt, nur Bäume und Kartenmöbel in den Pfeilern verschwinden
	{"gid": GID, "gids": [ARKADE_GID], "umriss": ARKADE, "boeden": [], "nur_karte": true},
]
