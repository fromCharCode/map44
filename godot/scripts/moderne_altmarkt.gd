extends RefCounted
## Altmarkt-Galerie, Altmarkt 25 und die Nachbarn am Altmarkt: Liste, Werkstoffe und Kartenanpassung für moderne.gd.
## Eigene Datei, damit moderne.gd übersichtlich bleibt. Aufbau der Tabellen wie dort; Rauheit -1 steht für die gemeinsame Glasrauheit.

const SUED_GID := "DESNATP1BT0003B6"                    # fehlt in der Karte, die Hausergänzung setzt dort einen Kasten hin
const NORD_GID := "DESNATP19o0005Y0"
const HOF_GID := "DESNATPU1000Bb1c"
const WEST_GID := "DESNATP19o0005Xy"                    # Arkadenzeile Altmarkt 13 bis 24
const A10_GID := "DESNATPU1000BlZ5"                     # Geschäftshaus Altmarkt 10
const A7_GID := "DESNATPU1000E21L"                      # Hotel Altmarkt 7, An der Kreuzkirche 2

const WARM := Vector3(1.0, 0.90, 0.74)                  # Ladenlicht, rund 3800 K
const FERN := {
	"GGlasF": {"teilung": 1.62, "pfosten": 0.06, "toenung": 0.28, "rahmen": Color(0.085, 0.09, 0.10), "geschoss": Vector4(0.0, 4.3, 4.9, 9.3), "tiefe": 9.0,
		"riegel": [[-0.02, 0.10], [2.75, 2.83]], "wand": Vector3(0.50, 0.46, 0.40), "licht": WARM},
}

const GRUPPE := "AltmarktGalerie"
const WEST := "AltmarktWest"
const GARAGE := Vector2(529.94, 125.91)                 # Treppe der Tiefgarage auf dem Platz, helle Brüstung 1,2 m hoch (Foto vom Oktober 2012)
const SUED := "AltmarktSued"
const BAUTEN := [
	{"file": "ag_a.glb", "x": 370.0, "y": 0.0, "z": 100.0, "yaw": 0.0, "name": "GalerieA", "gruppe": GRUPPE, "gids": [SUED_GID, HOF_GID], "gegen": [Vector4(11.0, 18.0, 18.0, 16.0), Vector4(20.0, 20.0, 20.0, 12.0)], "fern": FERN},
	{"file": "ag_b.glb", "x": 367.0, "y": 0.0, "z": 168.0, "yaw": 0.0, "name": "GalerieB", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(10.0, 18.0, 11.0, 24.0), Vector4(20.0, 20.0, 20.0, 22.0)], "fern": FERN},
	{"file": "ag_c.glb", "x": 366.0, "y": 0.0, "z": 238.0, "yaw": 0.0, "name": "GalerieC", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(30.0, 20.0, 10.0, 20.0), Vector4(19.0, 20.0, 20.0, 17.0)], "fern": FERN},
	{"file": "ag_hof.glb", "x": 419.0, "y": 0.0, "z": 118.0, "yaw": 0.0, "name": "GalerieHof", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(28.0, 12.0, 26.0, 9.0), Vector4(20.0, 20.0, 21.0, 26.0)], "fern": FERN},
	{"file": "ag_no.glb", "x": 398.0, "y": 0.0, "z": 42.0, "yaw": 0.0, "name": "GalerieNordOst", "gruppe": GRUPPE, "gids": [NORD_GID], "gegen": [Vector4(20.0, 12.0, 42.0, 20.0), Vector4(20.0, 20.0, 24.0, 26.0)], "fern": FERN},
	{"file": "ag_nw.glb", "x": 296.0, "y": 0.0, "z": 14.0, "yaw": 0.0, "name": "GalerieNordWest", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(14.0, 60.0, 40.0, 12.0), Vector4(21.0, 22.0, 24.0, 20.0)], "fern": FERN},
	{"file": "am25.glb", "x": 463.0, "y": 0.0, "z": 39.0, "yaw": 0.0, "name": "Altmarkt25", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(80.0, 12.0, 42.0, 95.0), Vector4(26.0, 20.0, 26.0, 26.0)], "fern": FERN},
	# Die Zeile ist bis zu 85 m lang, Sichtweiten zählen aber ab ihrer Mitte: am Ende stünde man sonst schon vor der Fernstufe
	{"file": "aw_nord.glb", "x": 462.0, "y": 0.0, "z": 97.0, "yaw": 0.0, "name": "AltmarktWestNord", "gruppe": WEST, "gids": [WEST_GID], "gegen": [Vector4(110.0, 14.0, 60.0, 92.0), Vector4(24.0, 20.0, 24.0, 27.0)], "fern": FERN, "stufen": Vector2(110.0, 260.0)},
	{"file": "aw_mitte.glb", "x": 454.0, "y": 0.0, "z": 168.0, "yaw": 0.0, "name": "AltmarktWestMitte", "gruppe": WEST, "gids": [], "gegen": [Vector4(50.0, 24.0, 110.0, 96.0), Vector4(26.0, 20.0, 26.0, 27.0)], "fern": FERN, "stufen": Vector2(100.0, 250.0)},
	{"file": "cafe.glb", "x": 446.0, "y": 0.0, "z": 226.0, "yaw": 0.0, "name": "Seestrasse2", "gruppe": WEST, "gids": ["DESNATPU1000D7JS", "DESNATPU1000EmCt"], "gegen": [Vector4(60.0, 40.0, 130.0, 26.0), Vector4(24.0, 20.0, 26.0, 26.0)], "fern": FERN, "stufen": Vector2(95.0, 250.0)},
	{"file": "cafe_anbau.glb", "x": 416.0, "y": 0.0, "z": 221.0, "yaw": 0.0, "name": "Markthalle", "gruppe": WEST, "gids": ["DESNATP16f0000VO", "DESNATP16f0000VL", "DESNATP16f0000VR"], "gegen": [Vector4(40.0, 24.0, 40.0, 12.0), Vector4(24.0, 20.0, 20.0, 26.0)], "fern": FERN},
	{"file": "a10.glb", "x": 495.5, "y": 0.0, "z": 182.0, "yaw": 0.0, "name": "Altmarkt10", "gruppe": SUED, "gids": [A10_GID], "gegen": [Vector4(12.0, 15.0, 130.0, 7.0), Vector4(24.0, 26.0, 20.0, 24.0)], "fern": FERN, "stufen": Vector2(90.0, 240.0)},
	{"file": "a7.glb", "x": 555.0, "y": 0.0, "z": 194.0, "yaw": 0.0, "name": "Altmarkt7", "gruppe": SUED, "gids": [A7_GID], "gegen": [Vector4(9.0, 7.0, 130.0, 24.0), Vector4(27.0, 23.0, 20.0, 26.0)], "fern": FERN, "stufen": Vector2(95.0, 250.0)},
]

# Oberflächen im Shader landmark_stone, Farben linear als [hell, mittel, dunkel]
const FLAECHEN := {
	"GGruendach": [[0.170, 0.175, 0.080], [0.105, 0.115, 0.048], [0.055, 0.056, 0.030], {"korn": 1.0, "rau": 0.96}],
	"GSandstein": [[0.560, 0.440, 0.270], [0.430, 0.330, 0.200], [0.185, 0.148, 0.100], {"fuge": 0.005, "quader": [0.95, 0.40], "ton": 0.24, "korn": 0.35, "rau": 0.86, "jung": 0.15}],
	"GKies": [[0.365, 0.345, 0.298], [0.268, 0.253, 0.218], [0.130, 0.122, 0.105], {"korn": 1.0, "rau": 0.95}],
	"ASandstein": [[0.580, 0.475, 0.335], [0.450, 0.362, 0.250], [0.240, 0.200, 0.147], {"fuge": 0.005, "quader": [1.05, 0.42], "ton": 0.30, "streu": 0.09, "korn": 0.32, "rau": 0.88, "jung": 0.24}],
	"ASims": [[0.530, 0.445, 0.325], [0.400, 0.332, 0.240], [0.180, 0.153, 0.115], {"korn": 0.35, "rau": 0.88, "jung": 0.16}],
	"AKeil": [[0.580, 0.475, 0.335], [0.450, 0.362, 0.250], [0.240, 0.200, 0.147], {"korn": 0.32, "rau": 0.88, "jung": 0.24}],
	"ARelief": [[0.480, 0.415, 0.305], [0.355, 0.305, 0.225], [0.155, 0.135, 0.104], {"korn": 0.40, "rau": 0.90, "jung": 0.12}],
	"AFigur": [[0.440, 0.405, 0.335], [0.320, 0.292, 0.240], [0.140, 0.128, 0.106], {"korn": 0.45, "rau": 0.90, "jung": 0.10}],
	"AGiebelfeld": [[0.520, 0.455, 0.330], [0.400, 0.348, 0.250], [0.180, 0.158, 0.118], {"fuge": 0.005, "quader": [1.00, 0.46], "ton": 0.26, "streu": 0.06, "korn": 0.32, "rau": 0.88, "jung": 0.16}],
	"AGranit": [[0.370, 0.360, 0.335], [0.275, 0.268, 0.250], [0.140, 0.136, 0.128], {"fuge": 0.004, "quader": [1.60, 0.70], "ton": 0.12, "korn": 0.60, "rau": 0.80, "schar": 0.0}],
	"APutz": [[0.700, 0.515, 0.360], [0.625, 0.452, 0.312], [0.400, 0.295, 0.210], {"korn": 0.22, "rau": 0.88}],
	"APutzHell": [[0.700, 0.645, 0.540], [0.620, 0.568, 0.472], [0.390, 0.355, 0.295], {"korn": 0.18, "rau": 0.86}],
	"WSandstein": [[0.470, 0.405, 0.315], [0.350, 0.295, 0.225], [0.160, 0.138, 0.108], {"fuge": 0.005, "quader": [1.05, 0.42], "ton": 0.20, "streu": 0.05, "korn": 0.34, "rau": 0.88, "jung": 0.12}],
	"WSims": [[0.450, 0.390, 0.305], [0.330, 0.280, 0.215], [0.140, 0.122, 0.096], {"korn": 0.36, "rau": 0.88, "jung": 0.10}],
	"WPlatten": [[0.480, 0.415, 0.320], [0.360, 0.305, 0.232], [0.165, 0.142, 0.110], {"fuge": 0.005, "quader": [0.61, 1.60], "ton": 0.22, "streu": 0.05, "korn": 0.30, "rau": 0.86, "jung": 0.12, "schar": 0.0}],
	"ASimsDunkel": [[0.290, 0.255, 0.200], [0.195, 0.168, 0.130], [0.075, 0.067, 0.054], {"korn": 0.40, "rau": 0.90, "jung": 0.05}],
	"APutzGelb": [[0.690, 0.495, 0.250], [0.610, 0.428, 0.212], [0.370, 0.262, 0.142], {"korn": 0.20, "rau": 0.88}],
	"APutzHof": [[0.690, 0.590, 0.430], [0.610, 0.512, 0.365], [0.375, 0.315, 0.228], {"korn": 0.20, "rau": 0.88}],
	"APutzGrau": [[0.600, 0.580, 0.530], [0.515, 0.495, 0.448], [0.320, 0.305, 0.272], {"korn": 0.20, "rau": 0.88}],
	"ZKies": [[0.355, 0.340, 0.300], [0.262, 0.250, 0.220], [0.125, 0.119, 0.105], {"korn": 1.0, "rau": 0.95}],
}

# [Farbe linear, Rauheit, Metall, {deckt: Durchsicht, laub: beidseitig mit Durchlicht}]
const EINFACH := {
	"GSegel": [Color(0.620, 0.640, 0.660), 0.24, 0.85],
	"GRahmenS": [Color(0.014, 0.015, 0.018), 0.38, 0.3],
	"GRahmenD": [Color(0.019, 0.022, 0.027), 0.38, 0.3],
	"GBruest": [Color(0.090, 0.125, 0.160), 0.10, 0.0],
	"GJalousie": [Color(0.040, 0.050, 0.060), 0.5, 0.2],
	"GTraeger": [Color(0.520, 0.530, 0.535), 0.42, 0.3],
	"GSaegeWeiss": [Color(0.710, 0.710, 0.700), 0.45, 0.0],
	"GChrom": [Color(0.600, 0.610, 0.620), 0.18, 0.9],
	"GSchiene": [Color(0.260, 0.265, 0.270), 0.38, 0.7],
	"GTafel": [Color(0.050, 0.055, 0.065), 0.32, 0.0],
	"GPuppe": [Color(0.740, 0.710, 0.660), 0.32, 0.0],
	"GKleid": [Color(0.020, 0.022, 0.040), 0.9, 0.0],
	"GKleidB": [Color(0.022, 0.066, 0.205), 0.9, 0.0],
	"GKleidR": [Color(0.310, 0.012, 0.016), 0.9, 0.0],
	"GKleidH": [Color(0.590, 0.510, 0.340), 0.9, 0.0],
	"GPlakat": [Color(0.600, 0.565, 0.500), 0.4, 0.0],
	"GPlakatB": [Color(0.100, 0.210, 0.390), 0.4, 0.0],
	"GPlakatR": [Color(0.470, 0.065, 0.048), 0.4, 0.0],
	"GSchriftRand": [Color(0.090, 0.090, 0.095), 0.45, 0.4],
	"GKuebel": [Color(0.070, 0.070, 0.075), 0.6, 0.0],
	"GStamm": [Color(0.105, 0.064, 0.036), 0.9, 0.0],
	"GLaub": [Color(0.036, 0.098, 0.020), 0.65, 0.0, {"laub": true}],
	"GGlasDach": [Color(0.240, 0.310, 0.310), -1.0, 0.0, {"deckt": 0.24}],
	"GGlasKuppel": [Color(0.300, 0.350, 0.360), 0.08, 0.0],
	"GDachglasF": [Color(0.085, 0.110, 0.120), -1.0, 0.0],
	"AHolz": [Color(0.760, 0.755, 0.720), 0.40, 0.0],
	"AEisen": [Color(0.014, 0.014, 0.016), 0.5, 0.3],
	"ABlei": [Color(0.310, 0.340, 0.365), 0.52, 0.45],
	"ALeiste": [Color(0.640, 0.590, 0.465), 0.8, 0.0],
	"AGold": [Color(0.660, 0.420, 0.100), 0.35, 0.9],
	"AGoldF": [Color(0.420, 0.290, 0.090), 0.45, 0.5],
	"AGitterF": [Color(0.020, 0.020, 0.022), 0.6, 0.2, {"deckt": 0.45}],
	"AHolzRot": [Color(0.170, 0.045, 0.024), 0.45, 0.0],
	"AMessing": [Color(0.600, 0.420, 0.150), 0.30, 0.9],
	"AKupfer": [Color(0.165, 0.305, 0.240), 0.72, 0.0],
	"AKupferDunkel": [Color(0.048, 0.044, 0.037), 0.55, 0.4],
	"ALoggia": [Color(0.050, 0.070, 0.100), 0.80, 0.0],
	"ADecke": [Color(0.360, 0.358, 0.340), 0.85, 0.0],
	"ADeckeGelb": [Color(0.700, 0.390, 0.060), 0.70, 0.0],
	"AFallrohr": [Color(0.300, 0.318, 0.330), 0.50, 0.5],
	"ADunkel": [Color(0.030, 0.026, 0.020), 0.95, 0.0],
	"ZEdelstahl": [Color(0.550, 0.560, 0.570), 0.25, 0.9],
	"ZDachglas": [Color(0.085, 0.110, 0.120), -1.0, 0.0],
	"YKuppel": [Color(0.720, 0.740, 0.750), 0.25, 0.0],
	"YVordach": [Color(0.420, 0.470, 0.480), 0.22, 0.0, {"deckt": 0.55}],
}

const INNEN := {
	"GIWand": [Color(0.640, 0.605, 0.540), 0, 0.85, {"lampe": WARM}],
	"GIWandB": [Color(0.130, 0.205, 0.290), 0, 0.85, {"lampe": WARM}],
	"GIWandR": [Color(0.330, 0.040, 0.030), 0, 0.85, {"lampe": WARM}],
	"GIWandG": [Color(0.390, 0.365, 0.300), 0, 0.85, {"lampe": WARM}],
	"GIBoden": [Color(0.270, 0.222, 0.165), 2, 0.30, {"lampe": WARM}],
	"GIDecke": [Color(0.700, 0.695, 0.680), 0, 0.90, {"lampe": WARM}],
	"GIRegal": [Color(0.235, 0.135, 0.066), 0, 0.60, {"lampe": WARM}],
	"GISockel": [Color(0.750, 0.735, 0.700), 0, 0.40, {"lampe": WARM}],
	"GITreppe": [Color(0.440, 0.430, 0.395), 0, 0.50, {"lampe": WARM}],
	"GILicht": [Color(0.8, 0.78, 0.72), 5, 0.60, {"lampe": WARM}],
}

# Platten, Bleche und Putz (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	# Ziegeldächer (Muster 11), Farben nach Turmfotos von der Kreuzkirche
	"GZiegel": [Color(0.315, 0.098, 0.056), 0.86, 0.0, 0.45, 11, {"platte": Vector2(0.180, 0.165), "fuge": 0.005, "wechsel": 0.10, "ableiter": 11.0, "farbe2": Vector3(0.235, 0.070, 0.042), "farbe3": Vector3(0.380, 0.125, 0.072)}],
	"AZiegelAlt": [Color(0.205, 0.082, 0.052), 0.86, 0.0, 0.45, 11, {"platte": Vector2(0.180, 0.165), "fuge": 0.005, "wechsel": 0.10, "ableiter": 9.6, "farbe2": Vector3(0.135, 0.058, 0.041), "farbe3": Vector3(0.265, 0.108, 0.066)}],
	"AZiegel": [Color(0.345, 0.092, 0.046), 0.86, 0.0, 0.45, 11, {"platte": Vector2(0.180, 0.165), "fuge": 0.005, "wechsel": 0.10, "ableiter": 9.6, "farbe2": Vector3(0.255, 0.066, 0.036), "farbe3": Vector3(0.410, 0.120, 0.060)}],
	"YZiegel": [Color(0.345, 0.078, 0.032), 0.86, 0.0, 0.45, 11, {"platte": Vector2(0.300, 0.340), "fuge": 0.005, "wechsel": 0.10, "farbe2": Vector3(0.265, 0.058, 0.026), "farbe3": Vector3(0.400, 0.100, 0.044)}],
	"GStein": [Color(0.585, 0.528, 0.450), 0.62, 0.0, 0.30, 1, {"platte": Vector2(1.283, 0.625), "fuge": 0.009, "wechsel": 0.055}],
	"GSockel": [Color(0.400, 0.330, 0.250), 0.62, 0.0, 0.55, 1, {"platte": Vector2(1.283, 0.625), "fuge": 0.009, "wechsel": 0.06}],
	"GMauer": [Color(0.345, 0.268, 0.178), 0.80, 0.0, 0.50, 1, {"platte": Vector2(0.90, 0.30), "fuge": 0.008, "wechsel": 0.14}],
	"GGranitWand": [Color(0.034, 0.030, 0.028), 0.16, 0.0, 0.12, 1, {"platte": Vector2(0.95, 0.62), "fuge": 0.005, "wechsel": 0.10}],
	"GGranit": [Color(0.105, 0.105, 0.108), 0.26, 0.0, 0.25, 1, {"platte": Vector2(0.60, 0.60), "fuge": 0.004, "wechsel": 0.12, "versatz": 0.0}],
	"GPlatten": [Color(0.275, 0.260, 0.232), 0.85, 0.0, 0.60, 1, {"platte": Vector2(0.60, 0.40), "fuge": 0.005, "wechsel": 0.12}],
	"GDeck": [Color(0.215, 0.205, 0.188), 0.85, 0.0, 0.60, 1, {"platte": Vector2(0.50, 0.50), "fuge": 0.006, "versatz": 0.0}],
	"GMetall": [Color(0.420, 0.435, 0.445), 0.42, 0.5, 0.25, 0, {}],
	"GMetallH": [Color(0.600, 0.612, 0.620), 0.40, 0.4, 0.25, 0, {}],
	"GMetallDunkel": [Color(0.046, 0.051, 0.055), 0.45, 0.3, 0.30, 0, {}],
	"GSegelOben": [Color(0.340, 0.365, 0.385), 0.50, 0.4, 0.60, 0, {}],
	"GKappe": [Color(0.075, 0.080, 0.086), 0.45, 0.3, 0.45, 0, {}],
	"GProfil": [Color(0.098, 0.108, 0.120), 0.40, 0.35, 0.20, 0, {}],
	"GLamelle": [Color(0.135, 0.160, 0.176), 0.45, 0.3, 0.30, 0, {}],
	"GLamelleF": [Color(0.098, 0.116, 0.128), 0.45, 0.3, 0.30, 1, {"platte": Vector2(60.0, 0.24), "fuge": 0.060, "wechsel": 0.0, "versatz": 0.0}],
	"GFirst": [Color(0.250, 0.078, 0.042), 0.86, 0.0, 0.50, 0, {}],
	"GRinne": [Color(0.170, 0.178, 0.182), 0.50, 0.4, 0.50, 0, {}],
	"GSoffit": [Color(0.320, 0.318, 0.308), 0.70, 0.0, 0.25, 0, {}],
	"GSoffitW": [Color(0.690, 0.685, 0.665), 0.75, 0.0, 0.15, 0, {}],
	"GPutz": [Color(0.640, 0.600, 0.530), 0.86, 0.0, 0.45, 0, {}],
	"GPutzWeiss": [Color(0.740, 0.720, 0.670), 0.86, 0.0, 0.45, 0, {}],
	"GPutzHell": [Color(0.600, 0.585, 0.550), 0.86, 0.0, 0.45, 0, {}],
	"GPutzLila": [Color(0.400, 0.360, 0.390), 0.86, 0.0, 0.45, 0, {}],
	"GPutzRot": [Color(0.345, 0.050, 0.021), 0.80, 0.0, 0.35, 0, {}],
	"GTorGrau": [Color(0.170, 0.178, 0.188), 0.50, 0.2, 0.40, 1, {"platte": Vector2(60.0, 0.25), "fuge": 0.010, "wechsel": 0.02, "versatz": 0.0}],
	"CBlech": [Color(0.650, 0.660, 0.660), 0.36, 0.0, 0.18, 0, {}],
	"CRot": [Color(0.480, 0.014, 0.014), 0.26, 0.0, 0.10, 0, {}],
	"CBeton": [Color(0.420, 0.410, 0.390), 0.75, 0.0, 0.30, 0, {}],
	"GBeton": [Color(0.350, 0.340, 0.312), 0.85, 0.0, 0.70, 0, {}],
	# Altmarkt 10. Das Modell legt die senkrechten Fugen auf die Fensterkanten: u zählt Platten, v Meter
	"ZStein": [Color(0.565, 0.480, 0.355), 0.80, 0.0, 0.30, 7, {"platte": Vector2(1.0, 0.701), "fuge": 0.006, "wechsel": 0.10, "versatz": 0.0, "farbe2": Vector3(0.535, 0.415, 0.265), "farbe3": Vector3(0.485, 0.440, 0.365), "ader": Vector2(0.17, 0.60), "ocker": 0.30}],
	"ZRundstab": [Color(0.540, 0.450, 0.325), 0.80, 0.0, 0.30, 0, {}],
	"ZGranit": [Color(0.255, 0.255, 0.248), 0.55, 0.0, 0.40, 1, {"platte": Vector2(1.20, 0.81), "fuge": 0.004, "wechsel": 0.08}],
	"ZGranitBoden": [Color(0.270, 0.264, 0.248), 0.62, 0.0, 0.45, 1, {"platte": Vector2(0.90, 0.60), "fuge": 0.005, "wechsel": 0.10}],
	"ZLeiste": [Color(0.040, 0.041, 0.044), 0.45, 0.4, 0.20, 0, {}],
	"ZRahmen": [Color(0.032, 0.036, 0.042), 0.40, 0.35, 0.15, 0, {}],
	"ZBehang": [Color(0.150, 0.158, 0.165), 0.45, 0.4, 0.10, 1, {"platte": Vector2(60.0, 0.08), "fuge": 0.012, "wechsel": 0.02, "versatz": 0.0}],
	"ZTafel": [Color(0.035, 0.042, 0.050), 0.28, 0.2, 0.10, 0, {}],
	"ZZink": [Color(0.070, 0.082, 0.092), 0.48, 0.45, 0.40, 0, {}],
	"ZZinkHell": [Color(0.300, 0.350, 0.360), 0.45, 0.4, 0.30, 0, {}],
	"ZAlu": [Color(0.480, 0.500, 0.510), 0.42, 0.5, 0.20, 0, {}],
	"ZDecke": [Color(0.620, 0.600, 0.550), 0.85, 0.0, 0.20, 0, {}],
	"ZPutzHell": [Color(0.660, 0.630, 0.570), 0.86, 0.0, 0.35, 0, {}],
	"ZPutzHof": [Color(0.660, 0.640, 0.590), 0.86, 0.0, 0.50, 0, {}],
	"ZBahn": [Color(0.095, 0.108, 0.122), 0.90, 0.0, 0.60, 0, {}],
	# Flachdach des Hotels: blaugraue Bahnen mit hellen Nähten, Randstreifen aus Blech
	"YBahn": [Color(0.088, 0.104, 0.120), 0.85, 0.0, 0.35, 1, {"platte": Vector2(1.05, 7.5), "fuge": 0.014, "wechsel": 0.05, "fugenton": 0.45}],
	"YRandblech": [Color(0.460, 0.455, 0.440), 0.55, 0.1, 0.35, 0, {}],
	"YRohr": [Color(0.030, 0.030, 0.030), 0.60, 0.0, 0.20, 0, {}],
	"ZFuge": [Color(0.100, 0.095, 0.085), 0.90, 0.0, 0.20, 0, {}],
	"ZZiegel": [Color(0.330, 0.105, 0.062), 0.82, 0.0, 0.35, 7, {"platte": Vector2(0.45, 0.2043), "fuge": 0.010, "wechsel": 0.16, "versatz": 0.0, "farbe2": Vector3(0.255, 0.075, 0.045), "farbe3": Vector3(0.360, 0.135, 0.085), "ader": Vector2(0.30, 0.30), "ocker": 0.35}],
	"ZZiegelBoden": [Color(0.185, 0.082, 0.058), 0.86, 0.0, 0.55, 7, {"platte": Vector2(0.45, 0.30), "fuge": 0.010, "wechsel": 0.14, "versatz": 0.0, "farbe2": Vector3(0.135, 0.062, 0.046), "farbe3": Vector3(0.215, 0.110, 0.082), "ader": Vector2(0.30, 0.30), "ocker": 0.35}],
	# Hotel Altmarkt 7: dünne Platten im wilden Verband, drei Schichten je Meter
	"YStein": [Color(0.510, 0.425, 0.305), 0.82, 0.0, 0.32, 7, {"platte": Vector2(0.95, 0.33333), "fuge": 0.005, "wechsel": 0.13, "versatz": 1.0, "unregel": 0.6, "farbe2": Vector3(0.465, 0.290, 0.125), "farbe3": Vector3(0.370, 0.335, 0.285), "ader": Vector2(0.35, 1.90), "ocker": 0.52}],
	"YGranit": [Color(0.150, 0.148, 0.142), 0.50, 0.0, 0.40, 1, {"platte": Vector2(1.10, 0.90), "fuge": 0.004, "wechsel": 0.08}],
	"YRahmen": [Color(0.050, 0.046, 0.042), 0.42, 0.4, 0.15, 0, {}],
	"YBlech": [Color(0.105, 0.105, 0.104), 0.50, 0.4, 0.35, 0, {}],
	"YTafel": [Color(0.085, 0.083, 0.080), 0.50, 0.3, 0.20, 0, {}],
	"YGaube": [Color(0.420, 0.385, 0.335), 0.50, 0.2, 0.30, 0, {}],
	"YBlei": [Color(0.160, 0.165, 0.170), 0.60, 0.3, 0.40, 0, {}],
	"YZiegelgrat": [Color(0.310, 0.072, 0.030), 0.85, 0.0, 0.40, 0, {}],
	"YHolz": [Color(0.410, 0.310, 0.215), 0.75, 0.0, 0.25, 8, {"farbe2": Vector3(0.245, 0.175, 0.115)}],
}

# [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"GStrahler": [Color(0.80, 0.77, 0.68), Color(1.0, 0.88, 0.70), 0.4, 12.0],
	"GSchriftWeiss": [Color(0.78, 0.78, 0.77), Color(1.0, 0.97, 0.92), 0.0, 2.6],
	"GSchriftRot": [Color(0.42, 0.010, 0.010), Color(1.0, 0.035, 0.020), 0.0, 2.4],
	"GSchriftOrange": [Color(0.60, 0.160, 0.012), Color(1.0, 0.30, 0.03), 0.0, 2.4],
	"GSchriftBlau": [Color(0.020, 0.060, 0.300), Color(0.06, 0.16, 1.0), 0.0, 2.4],
	"ZLicht": [Color(0.80, 0.77, 0.68), Color(1.0, 0.88, 0.70), 0.4, 12.0],
	"ZNummer": [Color(0.78, 0.78, 0.76), Color(1.0, 0.95, 0.86), 0.0, 2.4],
	"ZSchrift": [Color(0.78, 0.78, 0.77), Color(1.0, 0.97, 0.92), 0.0, 2.2],
	"YSchrift": [Color(0.62, 0.62, 0.61), Color(1.0, 0.96, 0.90), 0.0, 1.8],
	"YSchriftGruen": [Color(0.090, 0.340, 0.140), Color(0.20, 1.0, 0.40), 0.0, 1.6],
}
const KLAR := {"GDachglas": {"toenung": 0.38}}
const DURCHSICHTIG := ["GGlasF", "GDachglasF", "GGlasDach", "AGitterF", "YVordach"]

# Umriss des ganzen Komplexes in Spielkoordinaten, aus den Grundflächen der Modelle vereinfacht (tools/blender/moderne/ag_*.py, am25.py)
const UMRISS: Array[Vector2] = [Vector2(249.0, 14.5), Vector2(252.0, 24.0), Vector2(270.6, 19.6), Vector2(274.7, 38.0), Vector2(330.7, 51.5), Vector2(343.0, 54.4),
	Vector2(338.0, 63.7), Vector2(330.3, 128.0), Vector2(330.3, 139.0), Vector2(335.4, 191.0), Vector2(340.8, 201.9), Vector2(311.0, 205.5), Vector2(314.8, 227.0),
	Vector2(309.0, 230.0), Vector2(310.8, 238.3), Vector2(336.9, 233.0), Vector2(345.6, 276.0), Vector2(374.7, 270.2), Vector2(377.5, 287.5), Vector2(381.0, 287.2),
	Vector2(385.5, 270.8), Vector2(407.7, 263.5), Vector2(395.7, 204.3), Vector2(384.0, 199.0), Vector2(398.6, 189.0), Vector2(403.5, 146.5), Vector2(402.0, 135.5),
	Vector2(426.5, 138.7), Vector2(431.0, 134.7), Vector2(435.8, 92.6), Vector2(411.0, 90.0), Vector2(411.3, 80.9), Vector2(413.4, 71.3), Vector2(416.0, 60.4),
	Vector2(439.3, 66.0), Vector2(443.3, 49.4), Vector2(471.4, 56.0), Vector2(477.8, 27.6), Vector2(454.7, 22.3), Vector2(451.8, 28.2), Vector2(349.5, 3.5),
	Vector2(342.5, 1.8), Vector2(266.7, -15.7), Vector2(257.2, -18.6), Vector2(253.9, -6.0), Vector2(252.2, 2.0)]
const WEST_UMRISS: Array[Vector2] = [Vector2(469.4, 55.4), Vector2(464.2, 78.4), Vector2(451.1, 199.4), Vector2(450.1, 208.3), Vector2(459.1, 209.3), Vector2(455.0, 245.3),
	Vector2(446.1, 244.3), Vector2(445.1, 253.2), Vector2(422.7, 250.8), Vector2(416.4, 250.2), Vector2(417.0, 243.7), Vector2(414.1, 243.5), Vector2(409.9, 222.5),
	Vector2(407.0, 220.6), Vector2(405.0, 217.7), Vector2(404.4, 214.2), Vector2(405.0, 210.8), Vector2(407.0, 207.8), Vector2(405.9, 202.4), Vector2(428.6, 196.8),
	Vector2(442.5, 74.7), Vector2(448.0, 50.5)]
# Begehbare Böden der Modelle: Umriss und Höhe. Das Gelände darf dort nicht durchstoßen, soll aber dicht darunter bleiben, weil man darauf läuft
const BOEDEN := [
	[[Vector2(336.0, 128.2), Vector2(398.7, 134.6), Vector2(397.6, 145.9), Vector2(335.4, 139.6)], 0.675],
	[[Vector2(340.8, 190.8), Vector2(382.5, 189.3), Vector2(382.4, 200.2), Vector2(341.1, 200.2)], 0.675],
	[[Vector2(477.6, 27.8), Vector2(454.8, 22.6), Vector2(448.7, 50.6), Vector2(471.2, 55.8)], 0.60],
	[[Vector2(272.5, -14.7), Vector2(257.3, -18.3), Vector2(255.4, -10.6), Vector2(270.6, -6.9)], -0.43],
]
# Drittes Feld: so weit läuft das Pflaster davor aus. Das Gelände wird unter dem Gang auf Bodenhöhe gebracht, denn die Laserdaten sind
# unter den Häusern nur ergänzt und liegen 10 cm zu tief, am Südende des Platzes dagegen 20 cm höher als der Gang
const WEST_BOEDEN := [
	[[Vector2(450.5, 199.3), Vector2(464.2, 78.4), Vector2(469.4, 55.4), Vector2(464.1, 54.1), Vector2(458.8, 77.5), Vector2(445.0, 198.7)], 0.70, 5.0],
	[[Vector2(456.0, 150.3), Vector2(456.8, 143.3), Vector2(439.6, 141.3), Vector2(438.9, 148.4)], 0.70, 3.0],
	[[Vector2(455.0, 245.3), Vector2(459.1, 209.3), Vector2(451.3, 208.4), Vector2(447.3, 244.4)], 0.70, 4.0],
	[[Vector2(450.1, 208.3), Vector2(451.1, 199.4), Vector2(445.6, 198.8), Vector2(444.7, 207.7)], 0.70, 4.0],
	[[Vector2(428.6, 197.8), Vector2(405.9, 202.4), Vector2(407.0, 207.8), Vector2(409.9, 222.5), Vector2(414.1, 243.5), Vector2(423.4, 244.4)], 0.90],
]
const A10_UMRISS: Array[Vector2] = [Vector2(522.31, 162.57), Vector2(473.33, 157.51), Vector2(468.69, 199.14), Vector2(473.24, 199.96), Vector2(516.45, 210.70), Vector2(517.13, 204.16), Vector2(518.03, 204.24)]
const A7_UMRISS: Array[Vector2] = [Vector2(586.77, 163.61), Vector2(543.79, 163.96), Vector2(528.33, 163.23), Vector2(530.02, 218.23), Vector2(568.54, 227.82), Vector2(577.58, 176.70), Vector2(587.20, 176.37)]

# Zusammengehörige Bauten: "gid" sagt, ob die Gruppe im Einsatz ist, "gids" nennt die ersetzten Häuser
const ORTE := [
	{"gid": SUED_GID, "gids": [SUED_GID, NORD_GID, HOF_GID], "umriss": UMRISS, "boeden": BOEDEN},
	{"gid": WEST_GID, "gids": [WEST_GID, "DESNATPU1000D7JS", "DESNATPU1000EmCt", "DESNATP16f0000VO", "DESNATP16f0000VL", "DESNATP16f0000VR"], "umriss": WEST_UMRISS, "boeden": WEST_BOEDEN},
	# Südseite: beide Häuser haben Gänge, Durchfahrten und Läden zu ebener Erde, deshalb liegt das Gelände unter dem ganzen Haus dicht am Boden
	{"gid": A10_GID, "gids": [A10_GID], "umriss": A10_UMRISS, "boeden": [[A10_UMRISS, 0.74, 5.0]]},
	{"gid": A7_GID, "gids": [A7_GID], "umriss": A7_UMRISS, "boeden": [[A7_UMRISS, 0.92, 4.0]]},
]


static func karte(city: Dictionary, ort: Dictionary) -> void:
	## Wo die Häuser in der Karte fehlen, stehen dort Bäume; außerdem Ladenschilder, Möbel und eine Mauer der Tiefgarage
	var rand: PackedVector2Array = Geometry2D.offset_polygon(PackedVector2Array(ort["umriss"]), 0.7)[0]
	for k in ["trees", "props"]:
		city[k] = (city.get(k, []) as Array).filter(func(p) -> bool: return not Geometry2D.is_point_in_polygon(Vector2(p[0], p[1]), rand))
	if ort.has("ohne"):                                 # Kartenmöbel vor der Front, die das Modell genauer mitbringt
		var breit: PackedVector2Array = Geometry2D.offset_polygon(PackedVector2Array(ort["umriss"]), float(ort["ohne_rand"]))[0]
		city["props"] = (city["props"] as Array).filter(func(p) -> bool: return not (String(p[3]) in ort["ohne"] and Geometry2D.is_point_in_polygon(Vector2(p[0], p[1]), breit)))
	city["barriers"] = (city.get("barriers", []) as Array).filter(func(b) -> bool: return not (b["pts"] as Array).all(func(p) -> bool: return Geometry2D.is_point_in_polygon(Vector2(p[0], p[1]), rand)))
	for b in city["barriers"]:                          # Brüstung der Garagentreppe: in der Karte ohne Material, walls.gd machte eine Ziegelwand daraus
		if b["kind"] == "wall" and Vector2(b["pts"][0][0], b["pts"][0][1]).distance_to(GARAGE) < 0.5:
			b.merge({"kind": "retaining_wall", "beton": true, "top": 2.35, "bot": 0.70, "thick": 0.60}, true)
	if ort.has("treppe"):                               # Treppen, die das Modell selbst mitbringt: im Umriss oder quer über der angegebenen Oberkante
		var o: Array = ort["treppe"]
		city["steps"] = (city.get("steps", []) as Array).filter(func(s) -> bool:
			var pts: Array = s["pts"]
			if pts.all(func(p) -> bool: return Geometry2D.is_point_in_polygon(Vector2(p[0], p[1]), rand)):
				return false
			for i in pts.size() - 1:
				if Geometry2D.segment_intersects_segment(Vector2(pts[i][0], pts[i][1]), Vector2(pts[i + 1][0], pts[i + 1][1]), o[0], o[1]) != null:
					return false
			return true)
	var life: Dictionary = city.get("life", {})
	for k in ["furniture", "litter"]:
		if life.has(k):
			life[k] = (life[k] as Array).filter(func(p) -> bool: return not Geometry2D.is_point_in_polygon(Vector2(p[1], p[2]), rand))
	for s in life.get("shops", []):                     # die Modelle haben eigene Läden mit neutraler Schrift
		if (ort["gids"] as Array).any(func(g) -> bool: return String(s[0]).begins_with(g)):
			s[8] = ""
			s[9] = "other"
			s[10] = 0


static func ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, ort: Dictionary) -> PackedFloat32Array:
	# Unter den geschlossenen Häusern 30 cm tiefer, damit in den Läden kein Gelände durch den Boden kommt. Am Rand bleibt es, wie es ist
	var bb := bereich(ort)
	var kern: PackedVector2Array = Geometry2D.offset_polygon(PackedVector2Array(ort["umriss"]), -1.4)[0]
	var boeden := []
	for b in ort["boeden"]:
		var feld := Rect2(b[0][0], Vector2.ZERO)
		for p: Vector2 in b[0]:
			feld = feld.expand(p)
		boeden.append([PackedVector2Array(b[0]), float(b[1]), float(b[2]) if b.size() > 2 else 0.0, feld.grow(float(b[2]) if b.size() > 2 else 0.01)])
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var p := Vector2(ox + x, oz + z)
			var i := z * w + x
			var frei := false
			var nah := 1.0                              # 0 am Gang, 1 am Ende des Auslaufs
			var ziel := 0.0
			for b in boeden:
				if not (b[3] as Rect2).has_point(p):
					continue
				if Geometry2D.is_point_in_polygon(p, b[0]):
					frei = true
					h[i] = b[1] - 0.015 if b[2] > 0.0 else minf(h[i], b[1] - 0.025)
				elif b[2] > 0.0:
					var weit := abstand(p, b[0]) / float(b[2])
					if weit < nah:
						nah = weit
						ziel = b[1] - 0.015
			if frei:
				continue
			if Geometry2D.is_point_in_polygon(p, kern):
				h[i] -= 0.3
			elif nah < 1.0:
				h[i] = lerpf(ziel, h[i], smoothstep(0.0, 1.0, nah))
	return h


static func abstand(p: Vector2, r: PackedVector2Array) -> float:
	var a := INF
	for i in r.size():
		a = minf(a, p.distance_to(Geometry2D.get_closest_point_to_segment(p, r[i], r[(i + 1) % r.size()])))
	return a


static func bereich(ort: Dictionary) -> Rect2:
	var r := Rect2(ort["umriss"][0], Vector2.ZERO)
	for p in ort["umriss"]:
		r = r.expand(p)
	var rand := 0.0
	for b in ort["boeden"]:
		for p: Vector2 in b[0]:                         # Freitreppen und Rampen reichen über den Umriss des Hauses hinaus
			r = r.expand(p)
		if b.size() > 2:
			rand = maxf(rand, b[2])
	return r.grow(rand)
