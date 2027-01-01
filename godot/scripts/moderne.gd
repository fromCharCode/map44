class_name Moderne
extends Altstadt
## Moderne Bauten der Stadt (tools/blender/moderne/): Kulturpalast, Hauptbahnhof, Neue Synagoge, Gläserne Manufaktur und folgende. Einbau, Sichtweiten und
## Fernstufe erbt das Modul von altstadt.gd, hier stehen nur Liste, Werkstoffe, Boden unter den Bauten und der Tageslauf des Lichts.
##
## Aufruf: eine Zeile in tile.gd vor dem Gebäudebau, wie bei der Altstadt.

const MODELLE := "../moderne/"      # von Altstadt.DIR aus
const GLAS_RAU := 0.0               # Rauheit aller Scheiben der modernen Bauten, einzige Stelle
const WEIT_AB := 200.0              # Abstand vom Rand eines Bauwerks, ab dem die flache Weitstufe steht
const RAUM_TAG := 0.12              # Lampenlicht in den Räumen am Tag, abends und nach Mitternacht
const RAUM_ABEND := 0.85
const RAUM_NACHT := 0.05
const HIMMEL := 0.85                # Leuchtdichte des Himmels über der Halle bei Tag
const HALLENLAMPEN := 0.32          # Lampenlicht auf den Bahnsteigen bei Nacht, am Tag brennt ein Viertel

const HBF_GEGEN := [Vector4(30.0, 300.0, 75.0, 90.0), Vector4(17.0, 5.0, 24.0, 20.0)]
const SYN_GEGEN := [Vector4(45.0, 40.0, 42.0, 70.0), Vector4(20.0, 14.0, 21.0, 22.0)]
# Gläserne Manufaktur: ringsum Park, nur an der Stübelallee und der Lennéstraße stehen Bäume vor Häusern
const VW_GEGEN := [Vector4(38.0, 45.0, 40.0, 42.0), Vector4(15.0, 16.0, 15.0, 16.0)]
const VW_PARK := Vector4(1.0, 1.0, 1.0, 1.0)
const VW_LICHT := Vector3(1.0, 0.95, 0.87)             # rund 5000 K
# Isolierglas der Manufaktur, leicht grün: Verhältnis der Farben aus dem Luftbild von 2024 gemessen (G/R 1,24, B/R 1,10)
const VW_DURCH := Vector3(0.62, 0.75, 0.69)
const VW_WARM := Vector3(1.0, 0.60, 0.27)              # Restaurant im Kegel
const VW_FERN := {
	"VGlasTurm": {"durch": Vector3(0.90, 1.08, 1.0), "tageskraft": 0.30, "teilung": 2.152, "pfosten": 0.05, "sprosse": 2.5, "sprosse_b": 0.15, "toenung": 0.24, "rahmen": Color(0.44, 0.445, 0.44), "stock": 2.5, "stock_ab": 5.0,
		"decke_d": 0.14, "decke_farbe": Vector3(0.42, 0.42, 0.41), "tiefe": 5.5, "wand": Vector3(0.20, 0.20, 0.195), "wagen": 0.72, "platz_b": 4.304, "licht": VW_LICHT},
	"VGlasRiegel": {"durch": Vector3(0.90, 1.08, 1.0), "tageskraft": 0.24, "teilung": 2.0, "pfosten": 0.045, "sprosse": 2.665, "sprosse_b": 0.10, "toenung": 0.36, "rahmen": Color(0.40, 0.405, 0.40), "stock": 2.665, "stock_ab": 1.36,
		"decke_d": 0.18, "decke_farbe": Vector3(0.24, 0.24, 0.24), "tiefe": 11.0, "wand": Vector3(0.40, 0.40, 0.39), "wagen": 0.22, "platz_b": 5.6, "licht": VW_LICHT},
	"VGlasBlock": {"durch": Vector3(0.90, 1.08, 1.0), "tageskraft": 0.30, "teilung": 2.02, "pfosten": 0.05, "sprosse": 2.757, "sprosse_b": 0.13, "toenung": 0.32, "rahmen": Color(0.42, 0.425, 0.42), "stock": 5.514, "stock_ab": 4.86,
		"decke_d": 0.45, "tiefe": 15.0, "wand": Vector3(0.46, 0.45, 0.43), "licht": VW_LICHT},
	"VGlasHalle": {"durch": Vector3(0.90, 1.08, 1.0), "tageskraft": 0.30, "teilung": 3.02, "pfosten": 0.06, "riegel": [[-0.02, 0.05], [2.845, 2.955], [3.40, 3.50], [5.605, 5.715], [8.355, 8.465], [11.115, 11.225], [13.875, 13.985], [16.625, 16.735], [19.385, 19.495]],
		"toenung": 0.32, "rahmen": Color(0.80, 0.80, 0.79), "geschoss": Vector4(0.0, 19.94, 0.0, 0.0), "tiefe": 34.0, "wand": Vector3(0.42, 0.42, 0.40), "licht": VW_LICHT},
	"VGlasPlatz": {"durch": Vector3(0.90, 1.08, 1.0), "tageskraft": 0.16, "teilung": 2.4, "pfosten": 0.06, "toenung": 0.32, "rahmen": Color(0.12, 0.125, 0.125), "geschoss": Vector4(0.0, 1.95, 0.0, 0.0), "tiefe": 7.0, "licht": VW_LICHT},
	"VGlasGast": {"durch": Vector3(0.90, 1.08, 1.0), "tageskraft": 0.24, "teilung": 2.6, "pfosten": 0.09, "toenung": 0.26, "rahmen": Color(0.42, 0.425, 0.42), "stock": 4.0, "stock_ab": 15.35, "decke_d": 0.1, "tiefe": 9.0,
		"wand": Vector3(0.62, 0.50, 0.38), "licht": VW_WARM},
}
# Scheiben mit Durchsicht (moderne_glas.gdshader) und ihre abweichenden Werte
const FT_GID := "DESNATPU10005jy8"
const FT_Y := 118.0
const FT_GEGEN := [Vector4(60.0, 60.0, 60.0, 60.0), Vector4(10.0, 10.0, 10.0, 10.0)]
const FERNSICHT := true
const KLAR := {
	"GlasKlar": {},
	"VGrau": {"toenung": 0.46, "druck": Vector3(0.105, 0.112, 0.110), "druck_deckt": 0.42},
}
const HBF_FERN := {"MGlasHalle": {"halle": true, "teilung": 1.02, "pfosten": 0.07, "sprosse": 0.95, "sprosse_b": 0.05, "toenung": 0.16, "rahmen": Color(0.36, 0.355, 0.335)}}

# gegen: Abstand und Traufhöhe der Häuser gegenüber, je Süd, West, Nord, Ost (Spiegelbild der Scheiben)
# fern: Teilung der Glasfassade für die Fernstufen, je Werkstoff (moderne_glas_fern.gdshader)
const BAUTEN := [
	{"file": "kulturpalast.glb", "x": 571.2, "y": 0.70, "z": -45.75, "yaw": -12.47, "name": "Kulturpalast", "gids": ["DESNATPU1000Fh0f"],
		"gegen": [Vector4(105.0, 19.0, 17.0, 15.0), Vector4(24.0, 20.0, 18.0, 17.0)],
		"fern": {
			"MGlasFern": {"teilung": 1.5, "geschoss": Vector4(0.04, 4.37, 5.37, 9.92), "vorhang": Vector2(0.20, 0.55),
				"riegel": [[-0.02, 0.14], [2.04, 2.10], [4.24, 4.30], [4.74, 4.92], [5.44, 5.50], [7.59, 7.65], [9.79, 9.85], [10.34, 10.44]],
				"band": [[4.30, 4.74], [4.92, 5.44], [9.85, 10.34]]},
			"MGlasLaden": {"teilung": 0.0, "geschoss": Vector4(0.0, 5.6, 0.0, 0.0), "tiefe": 14.0, "riegel": [[2.35, 2.41], [3.38, 3.44]]},
		}},
	# Hauptbahnhof: sieben Teile, weil Sichtweiten je Modell gelten. Sie ersetzen das Original nur gemeinsam
	{"file": "hbf_empfang.glb", "x": 151.611, "y": 0.0, "z": 1159.685, "yaw": -28.3595, "name": "HauptbahnhofEmpfang", "gruppe": "Hauptbahnhof", "gids": ["DESNATPU1000I7cz"], "gegen": HBF_GEGEN, "fern": HBF_FERN},
	{"file": "hbf_nord_o.glb", "x": 153.638, "y": 0.0, "z": 1092.142, "yaw": -28.3595, "name": "HauptbahnhofNordOst", "gruppe": "Hauptbahnhof", "gids": [], "gegen": HBF_GEGEN, "fern": HBF_FERN},
	{"file": "hbf_nord_w.glb", "x": 38.8, "y": 0.0, "z": 1030.154, "yaw": -28.3595, "name": "HauptbahnhofNordWest", "gruppe": "Hauptbahnhof", "gids": [], "gegen": HBF_GEGEN, "fern": HBF_FERN},
	{"file": "hbf_sued_o.glb", "x": 98.191, "y": 0.0, "z": 1205.283, "yaw": -28.3595, "name": "HauptbahnhofSuedOst", "gruppe": "Hauptbahnhof", "gids": [], "gegen": HBF_GEGEN, "fern": HBF_FERN},
	{"file": "hbf_sued_w.glb", "x": -16.647, "y": 0.0, "z": 1143.295, "yaw": -28.3595, "name": "HauptbahnhofSuedWest", "gruppe": "Hauptbahnhof", "gids": [], "gegen": HBF_GEGEN, "fern": HBF_FERN},
	{"file": "hbf_dach_o.glb", "x": 127.385, "y": 0.0, "z": 1146.04, "yaw": -28.3595, "name": "HauptbahnhofDachOst", "gruppe": "Hauptbahnhof", "gids": [], "gegen": HBF_GEGEN, "fern": HBF_FERN},
	{"file": "hbf_dach_w.glb", "x": 12.547, "y": 0.0, "z": 1084.052, "yaw": -28.3595, "name": "HauptbahnhofDachWest", "gruppe": "Hauptbahnhof", "gids": [], "gegen": HBF_GEGEN, "fern": HBF_FERN},
	{"file": "synagoge.glb", "x": 1166.78, "y": 1.76, "z": -229.09, "yaw": -7.7, "name": "Synagoge", "gruppe": "Synagoge", "gids": [SYN_GID], "gegen": SYN_GEGEN, "fern": {}},
	{"file": "synagoge_haus.glb", "x": 1148.0, "y": 1.76, "z": -158.61, "yaw": -14.92, "name": "SynagogeGemeindehaus", "gruppe": "Synagoge", "gids": ["DESNATPU1000HI27"], "gegen": SYN_GEGEN, "fern": {}},
	{"file": "synagoge_hof.glb", "x": 1155.0, "y": 1.76, "z": -192.0, "yaw": 0.0, "name": "SynagogeHof", "gruppe": "Synagoge", "gids": [], "gegen": SYN_GEGEN, "fern": {}},
	{"file": "vw_turm.glb", "x": 1739.093, "y": 0.0, "z": 718.442, "yaw": -33.0908, "name": "ManufakturTurm", "gruppe": "Manufaktur", "gids": [VW_GID, "DESNATP1aL00005t"], "gegen": VW_GEGEN, "durch": VW_DURCH, "park": VW_PARK, "fern": VW_FERN},
	{"file": "vw_halle.glb", "x": 1747.549, "y": 0.0, "z": 687.022, "yaw": -33.0908, "name": "ManufakturHalle", "gruppe": "Manufaktur", "gids": [], "gegen": VW_GEGEN, "durch": VW_DURCH, "park": VW_PARK, "fern": VW_FERN},
	{"file": "vw_nord.glb", "x": 1792.874, "y": 0.0, "z": 644.943, "yaw": -33.0908, "name": "ManufakturNord", "gruppe": "Manufaktur", "gids": [], "gegen": VW_GEGEN, "durch": VW_DURCH, "park": VW_PARK, "fern": VW_FERN},
	{"file": "vw_sued.glb", "x": 1805.282, "y": 0.0, "z": 717.483, "yaw": -33.0908, "name": "ManufakturSued", "gruppe": "Manufaktur", "gids": [], "gegen": VW_GEGEN, "durch": VW_DURCH, "park": VW_PARK, "fern": VW_FERN},
	# Der Turm ist 252 m hoch und Sichtweiten zählen ab der Mitte des Netzes: "stufen" nennt die Grenzen für Fern- und Weitstufe selbst,
	# sonst stünde schon am Fuß die Fernstufe
	{"file": "fernsehturm.glb", "x": 7592.53, "y": FT_Y, "z": 1281.29, "yaw": 0.0, "name": "Fernsehturm", "gruppe": "Fernsehturm", "gids": [FT_GID], "gegen": FT_GEGEN, "fern": {}, "stufen": Vector2(155.0, 430.0)},
	{"file": "ft_fuss.glb", "x": 7592.53, "y": FT_Y, "z": 1281.29, "yaw": 0.0, "name": "FernsehturmFuss", "gruppe": "Fernsehturm", "gids": ["DESNATPU1000I5LP", "DESNATP1Xl0008bf"], "gegen": FT_GEGEN, "fern": {}},
	{"file": "vw_platz.glb", "x": 1726.246, "y": 0.0, "z": 692.237, "yaw": -33.0908, "name": "ManufakturPlatz", "gruppe": "Manufaktur", "gids": [], "gegen": VW_GEGEN, "durch": VW_DURCH, "park": VW_PARK, "fern": VW_FERN},
]

# Oberflächen im Shader landmark_stone: Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const FLAECHEN := {
	"MBlende": [[0.80, 0.80, 0.78], [0.70, 0.70, 0.68], [0.42, 0.41, 0.385], {"korn": 0.10, "rau": 0.55}],
	"MSoffit": [[0.70, 0.69, 0.665], [0.61, 0.60, 0.58], [0.38, 0.37, 0.35], {"korn": 0.12, "rau": 0.75}],
	"MPlatte": [[0.40, 0.395, 0.38], [0.29, 0.285, 0.275], [0.15, 0.147, 0.14], {"fuge": 0.004, "quader": [1.0, 1.0], "rau": 0.85}],
	"MWabe": [[0.74, 0.73, 0.70], [0.63, 0.62, 0.595], [0.36, 0.35, 0.33], {"korn": 0.25, "rau": 0.8}],
	"MFeldWeiss": [[0.76, 0.755, 0.73], [0.66, 0.655, 0.635], [0.40, 0.39, 0.37], {"korn": 0.15, "rau": 0.6}],
	"MStuetze": [[0.66, 0.64, 0.60], [0.55, 0.53, 0.495], [0.30, 0.29, 0.27], {"korn": 0.3, "rau": 0.8}],
	"MMast": [[0.74, 0.73, 0.69], [0.61, 0.60, 0.565], [0.27, 0.255, 0.235], {"korn": 0.4, "rau": 0.8}],
	"MGranit": [[0.185, 0.078, 0.050], [0.135, 0.054, 0.035], [0.075, 0.032, 0.023], {"fuge": 0.0035, "quader": [1.15, 0.53], "ton": 0.20, "korn": 0.10, "rau": 0.24, "schar": 0.0}],
	"MSockel": [[0.13, 0.115, 0.105], [0.09, 0.08, 0.074], [0.045, 0.041, 0.038], {"rau": 0.7}],
	"MKupferWand": [[0.072, 0.086, 0.073], [0.040, 0.041, 0.036], [0.018, 0.017, 0.016], {"falz": 0.55, "korn": 0.12, "rau": 0.55, "metall": 0.10}],
	"MKupferDach": [[0.255, 0.244, 0.222], [0.192, 0.183, 0.166], [0.100, 0.095, 0.087], {"falz": 0.55, "korn": 0.12, "rau": 0.55, "metall": 0.15}],
	"MKupferKante": [[0.170, 0.165, 0.150], [0.115, 0.111, 0.101], [0.055, 0.052, 0.047], {"korn": 0.1, "rau": 0.5, "metall": 0.3}],
	"MBitumen": [[0.110, 0.110, 0.108], [0.078, 0.078, 0.077], [0.040, 0.040, 0.040], {"korn": 0.5, "rau": 0.93}],
	"MPlatten": [[0.36, 0.335, 0.30], [0.27, 0.252, 0.228], [0.15, 0.142, 0.13], {"fuge": 0.005, "quader": [1.0, 0.5], "ton": 0.24, "rau": 0.85, "schar": 0.0}],
	"SBlock": [[0.475, 0.368, 0.236], [0.475, 0.368, 0.236], [0.110, 0.115, 0.070], {"shader": "moderne_formstein", "rau": 0.9}],
	"SFuge": [[0.330, 0.262, 0.178], [0.270, 0.214, 0.146], [0.150, 0.120, 0.084], {"korn": 0.3, "rau": 0.95}],
	"SBeton": [[0.55, 0.535, 0.49], [0.44, 0.428, 0.392], [0.19, 0.183, 0.168], {"korn": 0.2, "rau": 0.75}],
	"STreppe": [[0.47, 0.385, 0.280], [0.37, 0.303, 0.220], [0.18, 0.152, 0.115], {"korn": 0.35, "rau": 0.88}],
	"SPlatten": [[0.33, 0.315, 0.285], [0.245, 0.233, 0.212], [0.13, 0.124, 0.114], {"fuge": 0.005, "quader": [0.75, 0.5], "ton": 0.2, "rau": 0.85, "schar": 0.0}],
	"SHof": [[0.118, 0.078, 0.058], [0.092, 0.061, 0.046], [0.055, 0.040, 0.032], {"korn": 0.9, "rau": 0.95}],
	"SGruendach": [[0.150, 0.112, 0.074], [0.098, 0.076, 0.046], [0.052, 0.048, 0.026], {"korn": 1.0, "rau": 0.96}],
	"SKies": [[0.30, 0.29, 0.27], [0.20, 0.195, 0.182], [0.09, 0.088, 0.084], {"korn": 1.0, "rau": 0.95}],
	"SRest": [[0.285, 0.215, 0.135], [0.155, 0.120, 0.080], [0.050, 0.043, 0.034], {"korn": 0.9, "rau": 0.92}],
	"VBelag": [[0.46, 0.445, 0.415], [0.345, 0.335, 0.312], [0.165, 0.160, 0.150], {"korn": 0.9, "rau": 0.93}],
	"VBeton": [[0.44, 0.430, 0.400], [0.330, 0.322, 0.300], [0.115, 0.111, 0.102], {"korn": 0.3, "rau": 0.85}],
	"VDachbahn": [[0.52, 0.505, 0.485], [0.430, 0.418, 0.402], [0.235, 0.222, 0.205], {"korn": 0.25, "rau": 0.88}],
	"VPutz": [[0.78, 0.775, 0.755], [0.70, 0.695, 0.675], [0.46, 0.455, 0.435], {"korn": 0.15, "rau": 0.8}],
	"FBeton": [[0.610, 0.555, 0.430], [0.520, 0.470, 0.360], [0.290, 0.265, 0.210], {"fuge": 0.004, "quader": [9.42, 1.8], "ton": 0.05, "korn": 0.22, "rau": 0.82, "schar": 0.0}],
	"FBetonU": [[0.340, 0.305, 0.240], [0.250, 0.225, 0.180], [0.120, 0.108, 0.088], {"korn": 0.3, "rau": 0.88}],
	"FMauer": [[0.420, 0.375, 0.300], [0.310, 0.278, 0.222], [0.130, 0.118, 0.096], {"fuge": 0.004, "quader": [3.0, 1.2], "ton": 0.08, "korn": 0.35, "rau": 0.88, "schar": 0.0}],
	"FKlinker": [[0.090, 0.075, 0.072], [0.058, 0.050, 0.050], [0.026, 0.023, 0.023], {"fuge": 0.006, "quader": [0.5, 0.25], "ton": 0.25, "korn": 0.25, "rau": 0.7, "schar": 0.0}],
	"FWand": [[0.760, 0.760, 0.750], [0.680, 0.680, 0.672], [0.420, 0.415, 0.405], {"korn": 0.15, "rau": 0.8}],
	"FRippe": [[0.800, 0.800, 0.790], [0.720, 0.720, 0.710], [0.460, 0.455, 0.445], {"korn": 0.12, "rau": 0.75}],
	"FKies": [[0.440, 0.400, 0.335], [0.330, 0.300, 0.250], [0.150, 0.138, 0.118], {"korn": 1.0, "rau": 0.95}],
	"FSplitt": [[0.560, 0.540, 0.500], [0.430, 0.415, 0.385], [0.200, 0.192, 0.180], {"korn": 1.0, "rau": 0.95}],
	"FDach": [[0.230, 0.228, 0.222], [0.165, 0.164, 0.160], [0.085, 0.084, 0.082], {"korn": 0.6, "rau": 0.93}],
	"FPutz": [[0.400, 0.310, 0.165], [0.300, 0.230, 0.120], [0.130, 0.102, 0.060], {"korn": 0.25, "rau": 0.85}],
	"FBlech": [[0.330, 0.375, 0.400], [0.225, 0.260, 0.280], [0.105, 0.122, 0.132], {"falz": 1.55, "korn": 0.10, "rau": 0.55, "metall": 0.25}],
	"FBlechHell": [[0.480, 0.510, 0.520], [0.390, 0.415, 0.425], [0.200, 0.213, 0.220], {"korn": 0.10, "rau": 0.50, "metall": 0.2}],
	"MBronze": [[0.115, 0.130, 0.095], [0.062, 0.058, 0.042], [0.024, 0.023, 0.019], {"korn": 0.2, "rau": 0.45, "metall": 0.5}],
}

# Einfache Werkstoffe: [Farbe linear, Rauheit, Metall]
const EINFACH := {
	"MAlu": [Color(0.66, 0.665, 0.655), 0.40, 0.0],
	"MStahl": [Color(0.36, 0.365, 0.37), 0.36, 0.8],
	"MFuge": [Color(0.014, 0.014, 0.014), 0.9, 0.0],
	"MPurpur": [Color(0.058, 0.028, 0.047), GLAS_RAU, 0.0],
	"MGlasDunkel": [Color(0.010, 0.012, 0.013), GLAS_RAU, 0.0],
	"MMessing": [Color(0.50, 0.36, 0.13), 0.35, 0.8],
	"MTor": [Color(0.20, 0.205, 0.21), 0.5, 0.2],
	"MVitrine": [Color(0.30, 0.31, 0.30), 0.12, 0.0],
	"MLeuchte": [Color(0.30, 0.30, 0.29), 0.4, 0.0],
	"SFensterrahmen": [Color(0.040, 0.039, 0.037), 0.45, 0.3],
	"SPortal": [Color(0.034, 0.029, 0.024), 0.42, 0.4],
	"SHolztuer": [Color(0.175, 0.088, 0.040), 0.5, 0.0],
	"SGold": [Color(0.62, 0.42, 0.13), 0.34, 0.9],
	"SLamelle": [Color(0.12, 0.12, 0.115), 0.5, 0.4],
	"SRahmen": [Color(0.255, 0.140, 0.062), 0.42, 0.35],
	"SScherben": [Color(0.050, 0.085, 0.068), 0.16, 0.0],
	"SGelaender": [Color(0.235, 0.232, 0.225), 0.42, 0.6],
	"HLoch": [Color(0.012, 0.012, 0.012), 0.95, 0.0],
	"HZiffer": [Color(0.012, 0.012, 0.012), 0.5, 0.0],
	"HTafel": [Color(0.016, 0.022, 0.075), 0.35, 0.0],
	"HFigur": [Color(0.090, 0.082, 0.070), 0.9, 0.0],
	"HKupfer": [Color(0.180, 0.340, 0.285), 0.6, 0.0],
	"VStahl": [Color(0.50, 0.505, 0.50), 0.36, 0.8],
	"VGel": [Color(0.46, 0.465, 0.46), 0.42, 0.55],
	"VAlu": [Color(0.58, 0.585, 0.58), 0.40, 0.6],
	"VWeiss": [Color(0.74, 0.745, 0.735), 0.35, 0.0],
	"VBlende": [Color(0.70, 0.70, 0.685), 0.45, 0.0],
	"VKante": [Color(0.36, 0.375, 0.40), 0.42, 0.45],
	"VRahmen": [Color(0.40, 0.405, 0.40), 0.42, 0.45],
	"VRahmenD": [Color(0.075, 0.078, 0.078), 0.42, 0.3],
	"VTuer": [Color(0.55, 0.56, 0.555), 0.38, 0.45],
	"VKuppel": [Color(0.70, 0.72, 0.72), 0.15, 0.0],
	"VLamelle": [Color(0.34, 0.365, 0.385), 0.45, 0.4],
	"VRost": [Color(0.24, 0.24, 0.23), 0.6, 0.4],
	"VGelb": [Color(0.60, 0.345, 0.020), 0.5, 0.0],
	"VKuebel": [Color(0.034, 0.025, 0.021), 0.45, 0.0],
	"VWuerfel": [Color(0.017, 0.017, 0.018), 0.28, 0.0],
	"VMoebel": [Color(0.300, 0.115, 0.042), 0.55, 0.0],
	"VSchirm": [Color(0.66, 0.635, 0.57), 0.9, 0.0],
	"FStahl": [Color(0.040, 0.046, 0.050), 0.55, 0.2],
	"FKabel": [Color(0.014, 0.014, 0.015), 0.6, 0.0],
	"FFassung": [Color(0.360, 0.350, 0.315), 0.5, 0.2],
	"FFenster": [Color(0.010, 0.012, 0.013), GLAS_RAU, 0.0],
	"FFensterband": [Color(0.010, 0.012, 0.016), GLAS_RAU, 0.0],
	"FRahmen": [Color(0.700, 0.705, 0.700), 0.45, 0.0],
	"FRahmenG": [Color(0.240, 0.225, 0.190), 0.55, 0.2],
	"FSpiegel": [Color(0.600, 0.600, 0.580), 0.55, 0.0],
	"FLisene": [Color(0.260, 0.300, 0.320), 0.45, 0.35],
	"FKupferglas": [Color(0.430, 0.215, 0.105), GLAS_RAU, 0.75],
	"FGruenglas": [Color(0.110, 0.270, 0.245), GLAS_RAU, 0.55],
	"FUnter": [Color(0.050, 0.053, 0.055), 0.8, 0.1],
	"FGitter": [Color(0.360, 0.385, 0.400), 0.6, 0.0],
	"FGelHell": [Color(0.440, 0.465, 0.480), 0.45, 0.35],
	"FGel": [Color(0.340, 0.095, 0.075), 0.65, 0.0],
	"FGelRot": [Color(0.165, 0.014, 0.022), 0.5, 0.0],
	"FBeige": [Color(0.480, 0.415, 0.265), 0.6, 0.0],
	"FRot": [Color(0.600, 0.045, 0.020), 0.5, 0.0],
	"FWeiss": [Color(0.720, 0.720, 0.700), 0.5, 0.0],
	"FAntenne": [Color(0.040, 0.048, 0.065), 0.55, 0.2],
	"FKorb": [Color(0.170, 0.030, 0.025), 0.6, 0.2],
	"FBand": [Color(0.014, 0.016, 0.018), 0.08, 0.0],
	"FBraun": [Color(0.120, 0.070, 0.036), 0.8, 0.0],
	"FContainer": [Color(0.560, 0.590, 0.590), 0.5, 0.0],
	"FLuefter": [Color(0.012, 0.012, 0.012), 0.7, 0.0],
	"FTuer": [Color(0.330, 0.410, 0.490), 0.5, 0.0],
	"FKante": [Color(0.500, 0.510, 0.510), 0.42, 0.55],
	"FZink": [Color(0.420, 0.500, 0.550), 0.38, 0.65],
	"FBord": [Color(0.085, 0.085, 0.090), 0.85, 0.0],
	"FRost": [Color(0.120, 0.062, 0.034), 0.8, 0.0],
	"VBaum": [Color(0.040, 0.105, 0.022), 0.7, 0.0],
}

# Innenräume (moderne_innen.gdshader): [Farbe linear, Muster, Rauheit]
const INNEN := {
	"IWand": [Color(0.60, 0.585, 0.55), 0, 0.85],
	"IDecke": [Color(0.70, 0.69, 0.66), 0, 0.9],
	"IHolz": [Color(0.30, 0.165, 0.085), 1, 0.55],
	"IStein": [Color(0.36, 0.335, 0.30), 2, 0.30],
	"IStufe": [Color(0.40, 0.375, 0.34), 0, 0.45],
	"ITeppich": [Color(0.215, 0.028, 0.026), 0, 0.95],
	"IRot": [Color(0.300, 0.026, 0.022), 0, 0.7],
	"IRegal": [Color(0.52, 0.50, 0.46), 3, 0.7],
	"IParkett": [Color(0.23, 0.130, 0.070), 6, 0.45],
	"ILicht": [Color(0.8, 0.78, 0.72), 5, 0.6],
	"MRaster": [Color(0.8, 0.78, 0.72), 5, 0.6],
	"MVorhang": [Color(0.34, 0.52, 0.46), 4, 0.9],
	# Gläserne Manufaktur: neutralweißes Licht, im Restaurant des Kegels warmes
	"VIHell": [Color(0.68, 0.68, 0.665), 0, 0.45, {"lampe": VW_LICHT}],
	"VIStahl": [Color(0.27, 0.275, 0.28), 0, 0.42, {"lampe": VW_LICHT}],
	"VIBlech": [Color(0.40, 0.405, 0.40), 0, 0.42, {"lampe": VW_LICHT}],
	"VIUnten": [Color(0.24, 0.24, 0.24), 0, 0.6, {"lampe": VW_LICHT}],
	"VIWand": [Color(0.72, 0.715, 0.695), 0, 0.85, {"lampe": VW_LICHT}],
	"VIDecke": [Color(0.66, 0.655, 0.64), 0, 0.85, {"lampe": VW_LICHT}],
	"VIDunkel": [Color(0.050, 0.051, 0.053), 0, 0.5, {"lampe": VW_LICHT}],
	"VIStein": [Color(0.060, 0.059, 0.058), 2, 0.14, {"lampe": VW_LICHT}],
	"VIParkett": [Color(0.36, 0.235, 0.125), 6, 0.38, {"lampe": VW_LICHT}],
	"VIHolz": [Color(0.34, 0.205, 0.105), 1, 0.5, {"lampe": VW_LICHT}],
	"VILicht": [Color(0.8, 0.79, 0.76), 5, 0.6, {"lampe": VW_LICHT}],
	"VKugel": [Color(0.50, 0.50, 0.49), 0, 0.34, {"lampe": VW_LICHT}],
	"VMatt": [Color(0.46, 0.63, 0.57), 4, 0.30, {"lampe": VW_LICHT}],
	"VGWand": [Color(0.62, 0.50, 0.37), 0, 0.8, {"lampe": VW_WARM}],
	"VGDecke": [Color(0.66, 0.60, 0.52), 0, 0.85, {"lampe": VW_WARM}],
	"VGLicht": [Color(0.8, 0.74, 0.62), 5, 0.6, {"lampe": VW_WARM, "leucht": 7.0}],
}

# Hauptbahnhof, Stahl, Putz und Beläge (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	"HStahl": [Color(0.140, 0.134, 0.118), 0.55, 0.0, 0.6, 0, {}],
	"HStahlHell": [Color(0.400, 0.400, 0.385), 0.5, 0.0, 0.35, 0, {}],
	"HGitter": [Color(0.150, 0.150, 0.130), 0.55, 0.0, 0.4, 0, {}],
	"HNiet": [Color(0.140, 0.134, 0.118), 0.55, 0.0, 0.6, 4, {}],
	"HGuss": [Color(0.105, 0.105, 0.098), 0.5, 0.0, 0.5, 0, {}],
	"HRahmen": [Color(0.095, 0.080, 0.066), 0.5, 0.0, 0.3, 0, {}],
	"HTor": [Color(0.150, 0.145, 0.130), 0.55, 0.0, 0.5, 0, {}],
	"HDeckel": [Color(0.420, 0.425, 0.415), 0.5, 0.0, 0.5, 0, {}],
	"HMast": [Color(0.250, 0.262, 0.262), 0.45, 0.0, 0.3, 0, {}],
	"HGruen": [Color(0.090, 0.150, 0.092), 0.55, 0.0, 0.5, 0, {}],
	"HGelb": [Color(0.560, 0.330, 0.020), 0.5, 0.0, 0.5, 0, {}],
	"HRotSitz": [Color(0.300, 0.026, 0.022), 0.4, 0.0, 0.2, 0, {}],
	"HBelag": [Color(0.360, 0.345, 0.315), 0.62, 0.0, 0.55, 1, {"platte": Vector2(0.80, 0.40)}],
	"HKante": [Color(0.400, 0.390, 0.360), 0.75, 0.0, 0.5, 1, {"platte": Vector2(1.20, 0.90)}],
	"HLeit": [Color(0.060, 0.060, 0.060), 0.7, 0.0, 0.3, 3, {}],
	"HBoden": [Color(0.250, 0.232, 0.205), 0.30, 0.0, 0.35, 1, {"platte": Vector2(0.60, 0.60)}],
	"HBeton": [Color(0.260, 0.252, 0.235), 0.85, 0.0, 1.0, 0, {}],
	"HSchotter": [Color(0.75, 0.66, 0.58), 0.95, 0.0, 0.5, 2, {}],
	"HMauer": [Color(0.330, 0.285, 0.215), 0.88, 0.0, 0.9, 5, {"platte": Vector2(1.10, 0.45)}],
	"HSandstein": [Color(0.440, 0.370, 0.265), 0.88, 0.0, 0.9, 5, {"platte": Vector2(1.15, 0.46)}],
	"HPutz": [Color(0.640, 0.620, 0.570), 0.8, 0.0, 0.2, 0, {}],
	"HPutzStein": [Color(0.560, 0.490, 0.380), 0.8, 0.0, 0.3, 0, {}],
	"HPutzOcker": [Color(0.470, 0.335, 0.150), 0.88, 0.0, 0.8, 0, {}],
	"HDecke": [Color(0.600, 0.600, 0.580), 0.7, 0.0, 0.2, 0, {}],
	# Gemeindehaus der Synagoge: Streckmetall in den geschlossenen Feldern, dazu Stahltüren und Bleche
	"SMetall": [Color(0.370, 0.205, 0.100), 0.45, 0.35, 0.3, 6, {}],
	"STuer": [Color(0.390, 0.375, 0.330), 0.6, 0.0, 0.6, 0, {}],
	"SBlech": [Color(0.260, 0.265, 0.265), 0.4, 0.5, 0.5, 0, {}],
	"SPutzWeiss": [Color(0.600, 0.590, 0.555), 0.85, 0.0, 0.7, 0, {}],
	"SLuefter": [Color(0.640, 0.640, 0.620), 0.5, 0.0, 0.4, 0, {}],
	# Gläserne Manufaktur: Edelstahltafeln an Kegel und Kapsel, Bleche, Steinplatten
	"VKegel": [Color(0.600, 0.605, 0.600), 0.36, 0.72, 0.16, 1, {"platte": Vector2(3.02, 1.3785), "fuge": 0.012, "wechsel": 0.07}],
	"VKapsel": [Color(0.600, 0.608, 0.605), 0.36, 0.72, 0.16, 1, {"platte": Vector2(3.02, 1.3785), "fuge": 0.012, "wechsel": 0.05}],
	"VBlech": [Color(0.460, 0.462, 0.455), 0.42, 0.35, 0.4, 1, {"platte": Vector2(1.20, 1.10), "fuge": 0.008, "wechsel": 0.05}],
	"VWand": [Color(0.560, 0.565, 0.560), 0.45, 0.35, 0.4, 1, {"platte": Vector2(0.60, 60.0), "fuge": 0.010, "wechsel": 0.03, "versatz": 0.0}],
	"VBlechdach": [Color(0.480, 0.482, 0.475), 0.45, 0.35, 0.6, 1, {"platte": Vector2(0.55, 60.0), "fuge": 0.012, "wechsel": 0.03, "versatz": 0.0}],
	"VUnter": [Color(0.150, 0.147, 0.142), 0.42, 0.25, 0.25, 1, {"platte": Vector2(1.20, 4.80), "fuge": 0.010, "wechsel": 0.05, "versatz": 0.0}],
	"VGlasGrauF": [Color(0.215, 0.228, 0.224), GLAS_RAU, 0.0, 0.1, 1, {"platte": Vector2(2.02, 2.757), "fuge": 0.060, "wechsel": 0.05, "versatz": 0.0}],
	"VDeck": [Color(0.122, 0.119, 0.115), 0.62, 0.0, 0.45, 1, {"platte": Vector2(1.20, 0.60), "fuge": 0.005, "wechsel": 0.10}],
	"VFaszie": [Color(0.205, 0.192, 0.180), 0.60, 0.0, 0.5, 1, {"platte": Vector2(1.20, 60.0), "fuge": 0.008, "wechsel": 0.05, "versatz": 0.0}],
	"VPlatte": [Color(0.380, 0.365, 0.335), 0.85, 0.0, 0.6, 1, {"platte": Vector2(0.50, 0.50), "fuge": 0.006, "versatz": 0.0}],
	"VBohlen": [Color(0.215, 0.180, 0.142), 0.8, 0.0, 0.7, 1, {"platte": Vector2(3.0, 0.145), "fuge": 0.006, "wechsel": 0.14}],
	"VPlinthe": [Color(0.640, 0.635, 0.610), 0.55, 0.0, 0.6, 1, {"platte": Vector2(2.40, 60.0), "fuge": 0.008, "wechsel": 0.03, "versatz": 0.0}],
	"VTafel": [Color(0.520, 0.500, 0.470), 0.5, 0.0, 0.35, 0, {}],
}

# Dachhaut, Folienkissen, Oberlichter (moderne_membran.gdshader)
const HAUT := {
	"HMembran": {},
	"HMembranInnen": {"innen": true},
	"HFolie": {"farbe": Vector3(0.30, 0.31, 0.32), "rau": 0.16, "spiegel": 0.6, "durchlass": 0.55, "schmutz": 0.4, "naht": 0.0},
	"HOberlicht": {"farbe": Vector3(0.020, 0.024, 0.026), "rau": GLAS_RAU, "spiegel": 0.87, "durchlass": 0.60, "streut": 0.12, "schmutz": 0.0, "naht": 0.0},
}

# Selbstleuchtendes: [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"HLampe": [Color(0.70, 0.70, 0.66), Color(1.0, 0.93, 0.80), 0.5, 5.0],
	"HSchild": [Color(0.62, 0.62, 0.60), Color(1.0, 0.95, 0.88), 0.0, 1.4],
	"HAnzeige": [Color(0.020, 0.030, 0.130), Color(0.16, 0.26, 1.0), 0.30, 0.45],
	"SOberlicht": [Color(0.420, 0.465, 0.475), Color(1.0, 0.89, 0.72), 0.0, 0.35],
	"SFlutlicht": [Color(0.60, 0.61, 0.60), Color(1.0, 0.90, 0.74), 0.0, 9.0],
	"HUhr": [Color(0.74, 0.73, 0.68), Color(1.0, 0.93, 0.78), 0.0, 1.1],
	"VLichtsaeule": [Color(0.76, 0.76, 0.75), Color(1.0, 0.95, 0.87), 0.0, 4.0],
	"FFeuer": [Color(0.30, 0.012, 0.006), Color(1.0, 0.045, 0.012), 0.0, 12.0],
	"VSchrift": [Color(0.78, 0.78, 0.77), Color(1.0, 0.97, 0.92), 0.0, 2.6],
}

# Nichts davon darf im Schattenkörper stehen: Glas und Folie lassen die Sonne auf die Bahnsteige
const DURCHSICHTIG := ["MGlasHalle", "HOberlicht", "HFolie", "VGlasHalle", "VGlasRiegel", "VGlasBlock", "VGlasGast"]

# Weitere Bauten mit eigenen Listen und Werkstoffen, gleicher Aufbau. Benutzt werden überall die zusammengeführten Tabellen
const Altmarkt := preload("res://scripts/moderne_altmarkt.gd")
const Marien := preload("res://scripts/moderne_marien.gd")
const Ost := preload("res://scripts/moderne_ost.gd")
const Landtag := preload("res://scripts/moderne_landtag.gd")
const Kino := preload("res://scripts/moderne_kino.gd")
const Mhm := preload("res://scripts/moderne_mhm.gd")
const Schwimm := preload("res://scripts/moderne_schwimm.gd")
const Palast := preload("res://scripts/moderne_palast.gd")
const Gruen := preload("res://scripts/moderne_gruen.gd")
const Bahn := preload("res://scripts/bahnhof.gd")             # Züge, Anzeigen und Reisende im Hauptbahnhof
const Neustadt := preload("res://scripts/bahnhof_neustadt.gd")
const Museum := preload("res://scripts/eisenbahnmuseum.gd")
const Strab := preload("res://scripts/strassenbahnmuseum.gd")
static var bauten: Array = BAUTEN + Altmarkt.BAUTEN + Marien.BAUTEN + Ost.BAUTEN + Landtag.BAUTEN + Kino.BAUTEN + Mhm.BAUTEN + Schwimm.BAUTEN + Palast.BAUTEN + Neustadt.BAUTEN + Museum.BAUTEN + Strab.BAUTEN
static var flaechen: Dictionary = FLAECHEN.merged(Altmarkt.FLAECHEN).merged(Marien.FLAECHEN).merged(Ost.FLAECHEN).merged(Landtag.FLAECHEN).merged(Kino.FLAECHEN).merged(Mhm.FLAECHEN).merged(Schwimm.FLAECHEN).merged(Neustadt.FLAECHEN)
static var einfach: Dictionary = EINFACH.merged(Altmarkt.EINFACH).merged(Marien.EINFACH).merged(Ost.EINFACH).merged(Landtag.EINFACH).merged(Kino.EINFACH).merged(Mhm.EINFACH).merged(Schwimm.EINFACH).merged(Palast.EINFACH).merged(Neustadt.EINFACH).merged(Museum.EINFACH).merged(Strab.S_EINFACH)
static var innen_: Dictionary = INNEN.merged(Altmarkt.INNEN).merged(Marien.INNEN).merged(Ost.INNEN).merged(Landtag.INNEN).merged(Kino.INNEN).merged(Mhm.INNEN).merged(Schwimm.INNEN)
static var halle: Dictionary = HALLE.merged(Altmarkt.HALLE).merged(Marien.HALLE).merged(Ost.HALLE).merged(Landtag.HALLE).merged(Kino.HALLE).merged(Mhm.HALLE).merged(Schwimm.HALLE).merged(Palast.HALLE).merged(Bahn.HALLE).merged(Neustadt.N_HALLE).merged(Museum.M_HALLE).merged(Strab.S_HALLE).merged(Strab.S_HALLE2)
static var leuchten: Dictionary = LEUCHTEN.merged(Altmarkt.LEUCHTEN).merged(Marien.LEUCHTEN).merged(Ost.LEUCHTEN).merged(Landtag.LEUCHTEN).merged(Kino.LEUCHTEN).merged(Mhm.LEUCHTEN).merged(Schwimm.LEUCHTEN).merged(Bahn.LEUCHTEN).merged(Neustadt.N_LEUCHTEN).merged(Museum.M_LEUCHTEN).merged(Strab.S_LEUCHTEN)
static var klar: Dictionary = KLAR.merged(Altmarkt.KLAR).merged(Marien.KLAR).merged(Ost.KLAR).merged(Landtag.KLAR).merged(Kino.KLAR).merged(Mhm.KLAR).merged(Schwimm.KLAR)
static var durchsichtig: Array = DURCHSICHTIG + Altmarkt.DURCHSICHTIG + Marien.DURCHSICHTIG + Ost.DURCHSICHTIG + Landtag.DURCHSICHTIG + Kino.DURCHSICHTIG + Mhm.DURCHSICHTIG + Schwimm.DURCHSICHTIG + Palast.DURCHSICHTIG + Neustadt.DURCHSICHTIG + Museum.DURCHSICHTIG + Strab.DURCHSICHTIG
static var _fernglas := {}                             # Fassadenscheiben der Fernstufen, ihr Raumlicht folgt der Uhrzeit

static var _stand := -1.0
static var _fernsicht: Node3D
var _turmlampen: Array[OmniLight3D] = []               # beleuchten die Neuwagen der untersten Ebene
static var _licht := Vector4(-1.0, 0.0, 0.0, 0.0)      # Sonnenrichtung und Stärke, mit der die Hallen zuletzt gerechnet wurden


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var weg := {}
	for e in bauten:
		if _da(e):
			for g in e["gids"]:
				weg[g] = true
	tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b) -> bool: return not weg.has(str(b.get("gid", ""))))
	var me := Moderne.new()
	me.name = "Moderne"
	tile._mods.append(me)
	var mitte := Tile.center_of(tile.e_km, tile.n_km)
	var feld := Rect2(mitte - Vector2.ONE * Tile.SIZE * 0.5, Vector2.ONE * Tile.SIZE)
	if weg.has(BAHNHOF_GID) and feld.has_point(BAHNHOF):
		me._bahnhof_karte(tile.city)
		me._bahnhof_boden(tile.terrain)
	if weg.has(SYN_GID) and feld.has_point(SYN_HOF[0]):
		me._synagoge_karte(tile.city)
		me._ebnen(tile.terrain, Rect2(SYN_UMRISS[0], Vector2.ZERO).expand(SYN_UMRISS[1]).expand(SYN_UMRISS[2]).expand(SYN_UMRISS[4]).expand(SYN_UMRISS[5]).expand(SYN_UMRISS[6]), _ebnen_synagoge)
	if weg.has(VW_GID) and feld.has_point(VW_ECKE):
		me._manufaktur_karte(tile.city)
	for ort: Dictionary in Altmarkt.ORTE + Marien.ORTE + Ost.ORTE + Kino.ORTE:
		if weg.has(ort["gid"]) and feld.intersects(Altmarkt.bereich(ort)):
			Altmarkt.karte(tile.city, ort)
			if not ort.get("nur_karte", false):
				me._ebnen(tile.terrain, Altmarkt.bereich(ort), Altmarkt.ebnen.bind(ort))
	if weg.has(Landtag.GID) and feld.has_point(Landtag.MITTE):
		Landtag.karte(tile.city)
		me._ebnen(tile.terrain, Altmarkt.bereich(Landtag.ORT), Altmarkt.ebnen.bind(Landtag.ORT))
	if weg.has(Kino.GID) and feld.has_point(Kino.MITTE):
		Kino.karte(tile.city)
		me._ebnen(tile.terrain, Altmarkt.bereich(Kino.ORT), Altmarkt.ebnen.bind(Kino.ORT))
	if weg.has(Mhm.GID) and feld.has_point(Mhm.MITTE):
		Mhm.karte(tile.city)
		me._ebnen(tile.terrain, Mhm.bereich(), Mhm.ebnen)
		if tile.terrain._s0 != null:
			Mhm.maske(tile.terrain._s0, mitte - Vector2.ONE * Tile.SIZE * 0.5, tile.terrain._s0.get_width() / Tile.SIZE)
	if weg.has(Schwimm.GID) and feld.has_point(Schwimm.MITTE):
		Schwimm.karte(tile.city)
		me._ebnen(tile.terrain, Schwimm.bereich(), Schwimm.ebnen)
		if tile.terrain._s0 != null:
			Schwimm.maske(tile.terrain._s0, mitte - Vector2.ONE * Tile.SIZE * 0.5, tile.terrain._s0.get_width() / Tile.SIZE)
		GroundCover.add_shrubs(me, "strauch_b", Schwimm.pflanzen(), 45.0)
	if weg.has(Neustadt.GID) and feld.has_point(Neustadt.ORT):
		Neustadt.karte(tile.city)
		me._ebnen(tile.terrain, Neustadt.bereich(), Neustadt.ebnen)
	if weg.has(Museum.GID) and feld.has_point(Museum.ORT):
		Museum.karte(tile.city)
		me._ebnen(tile.terrain, Museum.bereich(), Museum.ebnen)
	if weg.has(Strab.GID) and feld.has_point(Strab.ORT):
		Strab.karte(tile.city)
		me._ebnen(tile.terrain, Strab.bereich(), Strab.ebnen)
	if feld.has_point(Strab.Halt.PLATZ):
		Strab.Halt.karte(tile.city)
	elif feld.has_point(Strab.Halt.PLATZ_SUED):
		Strab.Halt.karte_sued(tile.city)
		_materialien(noise)
		_eigene(noise)
		Strab.Halt.streifen(me, tile.city, 1)
	if feld.has_point(Palast.MITTE) and _da(Palast.BAUTEN[0]):
		Palast.karte(tile.city)
		me._ebnen(tile.terrain, Palast.bereich(), Palast.ebnen)
	for e in bauten:
		var innen: bool = absf(float(e["x"]) - mitte.x) <= Tile.SIZE * 0.5 and absf(float(e["z"]) - mitte.y) <= Tile.SIZE * 0.5
		if not innen or World.quitting or not _da(e):
			continue
		_materialien(noise)
		_eigene(noise)
		var d: Dictionary = e.duplicate()
		d["file"] = MODELLE + String(e["file"])
		me._setzen(d)
		me._nacharbeiten(e)
		Gruen.setzen(String(e["file"]), me.get_node(NodePath(String(e["name"]))))
		if e["name"] == "HauptbahnhofDachOst":
			Bahn.einbauen(me)
		elif e["name"] == "BahnhofNeustadtHalle":
			Neustadt.beleben(me)
		elif e["name"] == "Lok03001":                    # letzter Teil des Museums
			Museum.beleben(me)
		elif e["name"] == "Strab_tw_226":                # letzter Wagen des Straßenbahnmuseums
			Strab.beleben(me)
		elif e["name"] == "BhHalle":
			Strab.Hof.einbauen(me)
		elif e["name"] == "Normaluhr":
			Strab.Halt.streifen(me, tile.city, 0)
	if weg.has(VW_GID) and feld.has_point(VW_ECKE) and _da(bauten.filter(func(q) -> bool: return q["name"] == "ManufakturTurm")[0]):
		me._manufaktur_wagen()


static func _da(e: Dictionary) -> bool:
	## Modell vorhanden? Teile einer Gruppe zählen nur zusammen, sonst fehlte nach dem Ausblenden des Originals die halbe Halle
	for q in bauten:
		if q["file"] == e["file"] or (e.has("gruppe") and q.get("gruppe", "") == e["gruppe"]):
			if not Geruest.da(DIR + MODELLE + String(q["file"])):
				return false
	return true


# --- Hauptbahnhof: Karte und Boden -----------------------------------------------------------------------------
# Gerechnet wird wie im Modell (tools/blender/moderne/hbflib.py) in Hallenkoordinaten: s entlang der Halle nach Ostsüdost, v quer nach
# Südsüdwest. Die Karte kennt nur den Boden: Gleise der hochliegenden Seitenhallen sinken darin bis auf die Straße ab, und das
# Höhenmodell trägt an den Fronten Grate bis 5,4 m aus der Vermessung der Fassaden.
const BAHNHOF := Vector2(66.35, 1117.64)
const BAHNHOF_GID := "DESNATPU1000I7cz"
const BAHNHOF_ACHSE := Vector2(0.879983, 0.475004)
const BODEN := 1.95                                    # Gleisbett der Mittelhalle und Boden unter den Decks

static var _raender := {}                              # Geländehöhen am Rand des Bahnhofs vor dem Einebnen
var _boden: Array = []                                 # [Bereich, Funktion] je Bauwerk, das sein Gelände anpasst


static func _sv(x: float, z: float) -> Vector2:
	var d := Vector2(x, z) - BAHNHOF
	return Vector2(d.dot(BAHNHOF_ACHSE), d.dot(Vector2(-BAHNHOF_ACHSE.y, BAHNHOF_ACHSE.x)))


static func _xz(s: float, v: float) -> Vector2:
	return BAHNHOF + BAHNHOF_ACHSE * s + Vector2(-BAHNHOF_ACHSE.y, BAHNHOF_ACHSE.x) * v


static func hoehe_gleis(s: float, sued: bool) -> float:
	## dieselbe Gerade wie im Modell: vom Brückenende im Osten zum Bahndamm im Westen
	var t := clampf((131.0 - s) / 286.0, 0.0, 1.0)
	return 6.85 - 0.65 * t if sued else 6.60 - 1.30 * t


func _bahnhof_karte(city: Dictionary) -> void:
	var drin := func(x: float, z: float, rand := 0.0) -> bool:
		var q := _sv(x, z)
		return q.x > -131.0 - rand and q.x < 131.0 + rand and absf(q.y) < 66.0 + rand
	for r in city.get("rails", []):
		if String(r["kind"]) == "tram" or bool(r["bridge"]):
			continue
		var alt: Array = r["pts"]
		var neu := []
		for i in alt.size():
			if i > 0:
				# Zwischenpunkte, damit der Knick am Hallenende auf seiner Stelle liegt
				var a := Vector2(alt[i - 1][0], alt[i - 1][1])
				var b := Vector2(alt[i][0], alt[i][1])
				var k := maxi(1, ceili(a.distance_to(b) / 6.0)) if drin.call(a.x, a.y, 20.0) or drin.call(b.x, b.y, 20.0) or (a.distance_to(b) > 60.0 and drin.call((a.x + b.x) * 0.5, (a.y + b.y) * 0.5)) else 1
				for j in range(1, k):
					var f := float(j) / k
					neu.append([lerpf(a.x, b.x, f), lerpf(a.y, b.y, f), lerpf(float(alt[i - 1][2]), float(alt[i][2]), f)])
			neu.append((alt[i] as Array).duplicate())
		for p in neu:
			var q := _sv(p[0], p[1])
			if q.x > -131.0 and q.x < 131.5 and (q.y < -38.0 or q.y > 33.0) and absf(q.y) < 67.0:
				p[2] = hoehe_gleis(q.x, q.y > 0.0)
		r["pts"] = neu
	# Stützmauern der Karte beginnen zehn Meter innerhalb der Halle, dort trägt das Modell eigene
	for b in city.get("barriers", []):
		var pts: Array = b["pts"]
		while pts.size() > 1 and drin.call(pts[0][0], pts[0][1]) and _sv(pts[1][0], pts[1][1]).x < -131.0:
			var a := Vector2(pts[0][0], pts[0][1])
			var c := Vector2(pts[1][0], pts[1][1])
			var sa := _sv(a.x, a.y).x
			var sc := _sv(c.x, c.y).x
			var m := a.lerp(c, (sa + 131.2) / (sa - sc))
			pts[0][0] = m.x
			pts[0][1] = m.y
	city["barriers"] = (city.get("barriers", []) as Array).filter(func(b) -> bool: return not (b["pts"] as Array).all(func(p) -> bool: return drin.call(p[0], p[1])))
	for k in ["trees", "props"]:
		city[k] = (city.get(k, []) as Array).filter(func(p) -> bool: return not drin.call(p[0], p[1]))
	var life: Dictionary = city.get("life", {})
	for k in ["furniture", "litter", "monuments"]:
		if life.has(k):
			life[k] = (life[k] as Array).filter(func(p) -> bool: return not drin.call(p[1], p[2]))
	for s in life.get("shops", []):                # Ladenschilder säßen in der Luft, das Modell hat neutrale
		if String(s[0]) == BAHNHOF_GID:
			s[8] = ""
			s[9] = "other"
			s[10] = 0


func _bahnhof_boden(t: Terrain) -> void:
	_terrain = t
	var ecke := t.center - Vector2.ONE * (t.world_size * 0.5 - 0.5)
	var nord := PackedFloat32Array()
	var sued := PackedFloat32Array()
	var ost := PackedFloat32Array()
	for i in 292:
		var a := _xz(-155.0 + i, -75.0) - ecke
		var b := _xz(-155.0 + i, 70.5) - ecke
		nord.append(_lies(t.heights, t.grid_w, t.grid_w, a.x, a.y))
		sued.append(_lies(t.heights, t.grid_w, t.grid_w, b.x, b.y))
	for i in 148:
		var c := _xz(136.0, -76.0 + i) - ecke
		ost.append(_lies(t.heights, t.grid_w, t.grid_w, c.x, c.y))
	_raender = {"nord": nord, "sued": sued, "ost": ost}
	_ebnen(t, Rect2(_xz(-150.0, -75.0), Vector2.ZERO).expand(_xz(-150.0, 70.5)).expand(_xz(136.0, -75.0)).expand(_xz(136.0, 70.5)), _ebnen_bahnhof)


func _ebnen(t: Terrain, bereich: Rect2, wie: Callable) -> void:
	## Sichtbares Raster sofort, Kollisionsraster beim Einhängen (_enter_tree)
	_terrain = t
	_boden.append([bereich, wie])
	var ecke := t.center - Vector2.ONE * (t.world_size * 0.5 - 0.5)
	var h := t.heights
	t.heights = PackedFloat32Array()             # einzige Referenz, sonst kopiert jeder Schreibzugriff 16 MB
	t.heights = wie.call(h, t.grid_w, t.grid_w, ecke.x, ecke.y)


static func _ebnen_bahnhof(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	## ox, oz: Weltlage des ersten Rasterpunkts. Nach außen läuft der Boden auf die Höhen am Rand aus
	var bb := Rect2(_xz(-150.0, -75.0), Vector2.ZERO).expand(_xz(-150.0, 70.5)).expand(_xz(136.0, -75.0)).expand(_xz(136.0, 70.5))
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var q := _sv(ox + x, oz + z)
			if q.x < -150.0 or q.x > 136.0 or q.y < -75.0 or q.y > 70.5:
				continue
			var i := z * w + x
			if q.x < -130.5:
				# Bahndamm: Ausreißer am Hallenende kappen und das Gleisbett auf die Deckhöhe heben
				if (q.y > -66.0 and q.y < -39.0) or (q.y > 33.0 and q.y < 65.5):
					h[i] = lerpf(h[i], hoehe_gleis(q.x, q.y > 0.0) - 0.04, smoothstep(-150.0, -134.0, q.x))
				elif q.y > 24.0 and q.y <= 33.0:
					h[i] = minf(h[i], hoehe_gleis(q.x, true) + 0.1)
				continue
			var y := lerpf(BODEN, 1.65, smoothstep(56.0, 66.0, q.x))
			if q.x > 92.0 and q.x < 123.2 and q.y > -13.0 and q.y < 5.8:
				y = 1.35                    # die Rampe im Mittelschiff sinkt zum Portal auf 1,50, sonst läge dort das Gelände auf dem Plattenboden
			if q.y < -66.3:
				y = lerpf(y, _raender["nord"][int(q.x + 155.0)], (-66.3 - q.y) / 8.7)
			elif q.y > 66.6:
				y = lerpf(y, _raender["sued"][int(q.x + 155.0)], (q.y - 66.6) / 3.9)
			if q.x > 130.4:
				y = lerpf(y, _raender["ost"][int(q.y + 76.0)], (q.x - 130.4) / 5.6)
			h[i] = y
	return h


func _enter_tree() -> void:
	# Fernsehturm und Elbhang jenseits der geladenen Kacheln: ein Knoten für die ganze Welt, die erste Kachel bringt ihn mit
	var welt := get_parent().get_parent() if get_parent() != null else null
	if FERNSICHT and welt is World and not is_instance_valid(_fernsicht):
		_fernsicht = (load("res://scripts/moderne_fern.gd") as GDScript).new() as Node3D
		_fernsicht.name = "Fernsicht"
		welt.add_child.call_deferred(_fernsicht)
	boden_formen()


func boden_formen() -> void:
	## Kollisionsraster wie altstadt.gd, am Ende des Baus im Kachelfaden (tile.gd): Beim Einhängen kostete das bis 127 ms
	if _terrain == null or _boden.is_empty() or _geformt:
		return
	_geformt = true
	for n in _terrain.get_children():
		var bd := n as StaticBody3D
		if bd == null or not String(bd.name).begins_with("TerrainBody_"):
			continue
		var sh := (bd.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
		var w := sh.map_width
		var ecke := Vector2(bd.position.x, bd.position.z) - Vector2.ONE * float(w - 1) * 0.5
		for b in _boden:
			if Rect2(ecke, Vector2.ONE * float(w - 1)).intersects(b[0]):
				sh.map_data = (b[1] as Callable).call(sh.map_data, w, sh.map_depth, ecke.x, ecke.y)


# --- Neue Synagoge: Karte und Boden ------------------------------------------------------------------------------
# Hof, Mauern und Treppen stehen im Modell (tools/blender/moderne/synagoge_hof.py). Das Gelände bleibt außen, wie es ist, und liegt unter
# dem Hof eine Handbreit tiefer als der Belag. Umrisse in Spielkoordinaten, aus denselben Maßen gerechnet wie das Modell
const SYN_GID := "DESNATPU1000EC2i"
# Hof: An der Mauer zur Straßenbahn reicht die Absenkung 0,72 m über die Außenkante hinaus. Das Raster überbrückt den Sprung auf bis zu
# 1,2 m Breite, sonst läge die Böschung vor der Mauer im Hof. Außen deckt sie der Plattenstreifen aus synagoge_hof.py ab
const SYN_HOF: Array[Vector2] = [Vector2(1136.88, -175.26), Vector2(1163.61, -167.53), Vector2(1164.55, -167.29), Vector2(1176.90, -214.27), Vector2(1175.94, -214.49), Vector2(1151.25, -221.20),
	Vector2(1146.74, -205.05), Vector2(1149.20, -204.39), Vector2(1145.27, -192.84), Vector2(1143.07, -193.43)]
const SYN_HAUS: Array[Vector2] = [Vector2(1132.12, -149.16), Vector2(1157.08, -142.51), Vector2(1163.88, -168.06), Vector2(1138.92, -174.71)]
const SYN_KERN: Array[Vector2] = [Vector2(1152.03, -221.59), Vector2(1175.71, -215.16), Vector2(1181.53, -236.59), Vector2(1157.85, -243.02)]
const SYN_RAMPE: Array[Vector2] = [Vector2(1128.23, -149.83), Vector2(1132.12, -149.16), Vector2(1138.92, -174.71), Vector2(1136.88, -175.26)]
const SYN_GRUBE: Array[Vector2] = [Vector2(1143.07, -193.43), Vector2(1145.27, -192.84), Vector2(1149.20, -204.39), Vector2(1146.74, -205.05),
	Vector2(1145.87, -201.94), Vector2(1143.96, -196.04)]
const SYN_UMRISS: Array[Vector2] = [Vector2(1128.23, -149.83), Vector2(1132.12, -149.16), Vector2(1157.08, -142.51), Vector2(1163.85, -167.47),
	Vector2(1176.18, -214.43), Vector2(1182.31, -236.98), Vector2(1157.38, -243.75), Vector2(1151.25, -221.20), Vector2(1145.87, -201.94), Vector2(1143.96, -196.04)]
# Platanen im Hof: vier Reihen zu vier Bäumen, Lage aus einem Foto zurückgerechnet und aufs Raster gelegt
const SYN_BAEUME: Array[Vector2] = [Vector2(1155.67, -212.65), Vector2(1154.73, -209.12), Vector2(1153.79, -205.60), Vector2(1152.85, -202.07),
	Vector2(1160.40, -211.39), Vector2(1159.46, -207.86), Vector2(1158.52, -204.33), Vector2(1157.59, -200.81), Vector2(1165.14, -210.13), Vector2(1164.20, -206.60),
	Vector2(1163.26, -203.07), Vector2(1162.32, -199.55), Vector2(1169.87, -208.87), Vector2(1168.93, -205.34), Vector2(1167.99, -201.81), Vector2(1167.05, -198.28)]


static func _im_umriss(x: float, z: float) -> bool:
	return Geometry2D.is_point_in_polygon(Vector2(x, z), PackedVector2Array(SYN_UMRISS))


func _synagoge_karte(city: Dictionary) -> void:
	# Mauern und Treppen der Karte liegen auf dem Umriss, deshalb zählt ihre Mitte mit einem halben Meter Zugabe
	var rand: PackedVector2Array = Geometry2D.offset_polygon(PackedVector2Array(SYN_UMRISS), 0.8)[0]
	var drin := func(b) -> bool: return (b["pts"] as Array).all(func(p) -> bool: return Geometry2D.is_point_in_polygon(Vector2(p[0], p[1]), rand))
	city["barriers"] = (city.get("barriers", []) as Array).filter(func(b) -> bool: return not (String(b["kind"]) == "wall" and drin.call(b)))
	city["steps"] = (city.get("steps", []) as Array).filter(func(b) -> bool: return not drin.call(b))
	for k in ["trees", "props"]:
		city[k] = (city.get(k, []) as Array).filter(func(p) -> bool: return not _im_umriss(p[0], p[1]))
	for p in SYN_BAEUME:
		city["trees"].append([p.x, p.y, 1.76, 6.8, 0, 2.3, "tree_plane"])      # hohe Bäume haben einen hohen Kronenansatz, im Hof geht man unter den Platanen hindurch
	var life: Dictionary = city.get("life", {})
	if life.has("litter"):
		life["litter"] = (life["litter"] as Array).filter(func(p) -> bool: return not _im_umriss(p[1], p[2]))
	if life.has("furniture"):
		# Cafétische der Karte rücken vor die Glasfront, dorthin, wo sie auf dem Foto stehen
		var n := 0
		for f in life["furniture"]:
			if String(f[0]).begins_with("cafe") and (_im_umriss(f[1], f[2]) or Vector2(f[1], f[2]).distance_to(Vector2(1137.0, -174.0)) < 3.0):
				var platz := Vector2(1156.11, -171.56) + Vector2(0.9663, 0.2575) * (2.6 * float(n / 2))
				f[1] = platz.x
				f[2] = platz.y
				f[4] = 1.76
				n += 1
	for s in life.get("shops", []):
		if String(s[0]) == "DESNATPU1000HI27":
			s[8] = ""
			s[9] = "other"
			s[10] = 0


static func _ebnen_synagoge(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	# Fläche, Höhe als Ebene c + gx x + gz z
	var teile := [
		[SYN_HOF, Vector3(1.69, 0.0, 0.0)], [SYN_HAUS, Vector3(1.60, 0.0, 0.0)], [SYN_KERN, Vector3(1.60, 0.0, 0.0)],
		[SYN_RAMPE, Vector3(-9.794, 0.0069588, -0.0204430)], [SYN_GRUBE, Vector3(0.09, 0.0, 0.0)],
	]
	for t in teile:
		var poly := PackedVector2Array(t[0])
		var bb := Rect2(poly[0], Vector2.ZERO)
		for p in poly:
			bb = bb.expand(p)
		var e: Vector3 = t[1]
		for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
			for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
				if Geometry2D.is_point_in_polygon(Vector2(ox + x, oz + z), poly):
					var i := z * w + x
					h[i] = minf(h[i], e.x + e.y * (ox + x) + e.z * (oz + z))
	return h


# --- Gläserne Manufaktur ---------------------------------------------------------------------------------------
# Örtliche Achsen wie im Modell (tools/blender/moderne/vwlib.py): Ursprung an der Ostecke, x entlang der Nordostfront, nach Westen negativ
const VW_GID := "DESNATPU1000Dfzd"
const VW_ECKE := Vector2(1873.51, 664.07)
const VW_GRAD := 33.0908
const VW_BRUECKEN := [128910576, 128910579, 149854889]      # das Modell bringt Zufahrt und Stege mit
const VW_DATEIEN := ["kompakt_modern.glb", "kleinwagen_modern.glb", "suv_kompakt.glb", "limousine_ober.glb", "elektro_limo.glb", "kombi_nord.glb"]
const VW_LACK := [Color(0.87, 0.87, 0.86), Color(0.68, 0.69, 0.71), Color(0.44, 0.45, 0.46), Color(0.24, 0.25, 0.26), Color(0.06, 0.06, 0.07), Color(0.14, 0.28, 0.58)]
# unterste Ebene des Wagenturms: [Bucht, Lack, Datei]; die Ebenen darüber stehen im Modell
const VW_EBENE := [[0, 4, 0], [1, 4, 2], [2, 2, 1], [7, 0, 3], [8, 4, 0], [9, 2, 4], [10, 5, 4], [11, 1, 3], [12, 2, 5], [13, 0, 0], [14, 0, 4], [15, 0, 2],
	[16, 5, 1], [17, 0, 5], [18, 4, 2], [19, 0, 0], [20, 3, 3], [21, 0, 1]]
const VW_SCHAU := [[-112.8, 74.6, 4.90, 200.0, 0, 4], [-103.6, 86.6, 4.90, 150.0, 5, 0]]      # Podeste der Halle: x, z, Höhe, Blick, Lack, Datei
const VW_TURM := Vector2(-82.93, 118.94)


static func _vw_welt(x: float, z: float) -> Vector2:
	return VW_ECKE + Vector2(x, z).rotated(deg_to_rad(VW_GRAD))


static func _vw_ort(x: float, z: float) -> Vector2:
	return (Vector2(x, z) - VW_ECKE).rotated(-deg_to_rad(VW_GRAD))


func _manufaktur_karte(city: Dictionary) -> void:
	var drin := func(p) -> bool:
		var q := _vw_ort(p[0], p[1])
		return q.x > -141.0 and q.x < 0.5 and q.y > -0.5 and q.y < 141.0
	city["bridges"] = (city.get("bridges", []) as Array).filter(func(b) -> bool: return not int(b["id"]) in VW_BRUECKEN)
	# Die Zufahrt endet in der Karte in einer Schleife auf dem Platz, sie läge zweieinhalb Meter unter dem Steindeck
	city["roads"] = (city.get("roads", []) as Array).filter(func(b) -> bool: return not (int(b["id"]) in VW_BRUECKEN or (b["pts"] as Array).all(drin)))
	city["passages"] = (city.get("passages", []) as Array).filter(func(b) -> bool: return String(b.get("b", "")) != "DESNATP1aL00005t")
	# Drei Wände von 19 m Höhe zeichnen in der Karte den Umriss des Kegels nach
	city["barriers"] = (city.get("barriers", []) as Array).filter(func(b) -> bool: return not (b["pts"] as Array).all(drin))
	for k in ["trees", "props"]:
		city[k] = (city.get(k, []) as Array).filter(func(p) -> bool: return not drin.call(p))
	var life: Dictionary = city.get("life", {})
	for k in ["furniture", "litter"]:
		if life.has(k):
			life[k] = (life[k] as Array).filter(func(p) -> bool: return not drin.call([p[1], p[2]]))
	for s in life.get("shops", []):
		if String(s[0]) == VW_GID:
			s[8] = ""
			s[9] = "other"
			s[10] = 0


func _manufaktur_wagen() -> void:
	## Neuwagen neben dem Fußgänger: die Fernmodelle der parkenden Autos, je Modell ein Aufruf. Sie erscheinen mit der Nahstufe des Turms
	var turm := get_node_or_null(NodePath("ManufakturTurm")) as Node3D
	var grob := turm.find_child("grob*", true, false) as MeshInstance3D if turm != null else null
	var je := {}
	for w in VW_EBENE:
		var a := deg_to_rad(148.32 + (float(w[0]) + 0.5) * 360.0 / 22.0)
		var aussen := Vector2.from_angle(a)
		var ort := VW_TURM + aussen * 11.5
		_vw_stellen(je, ort, 5.035, aussen, w[1], w[2])
	for w in VW_SCHAU:
		_vw_stellen(je, Vector2(w[0], w[1]), w[2], Vector2.from_angle(deg_to_rad(w[3])), w[4], w[5])
	for datei: String in je:
		var liste: Array = je[datei]
		for teil in ParkedCars._static_parts.get(datei, []):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = true
			mm.mesh = teil["mesh"]
			mm.instance_count = liste.size()
			for i in liste.size():
				mm.set_instance_transform(i, (liste[i][0] as Transform3D) * (teil["xf"] as Transform3D))
				mm.set_instance_color(i, liste[i][1])
				mm.set_instance_custom_data(i, Color(liste[i][2], 0.0, 0.0, 0.0))
			var mi := MultiMeshInstance3D.new()
			mi.name = "Neuwagen_" + datei.get_basename()
			mi.multimesh = mm
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
			if grob != null:
				mi.visibility_range_end = grob.visibility_range_begin
	# Lampen für die untersten Wagen, die Räume selbst leuchten aus dem gebackenen Licht
	for k in [1.5, 9.0, 13.5, 18.0]:
		var p := _vw_welt(VW_TURM.x + 11.0 * cos(deg_to_rad(148.32 + k * 360.0 / 22.0)), VW_TURM.y + 11.0 * sin(deg_to_rad(148.32 + k * 360.0 / 22.0)))
		var l := OmniLight3D.new()
		l.position = Vector3(p.x, 7.2, p.y)
		l.omni_range = 8.5
		l.light_color = Color(VW_LICHT.x, VW_LICHT.y, VW_LICHT.z).linear_to_srgb()
		l.light_specular = 0.3
		l.light_energy = 0.0
		l.distance_fade_enabled = true
		l.distance_fade_begin = 70.0
		l.distance_fade_length = 20.0
		add_child(l)
		_turmlampen.append(l)


static func _vw_stellen(je: Dictionary, ort: Vector2, hoehe: float, blick: Vector2, lack: int, datei: int) -> void:
	## Front in Richtung blick (örtliche Achsen); die Wagenmodelle schauen nach -Z
	var p := _vw_welt(ort.x, ort.y)
	var b := blick.rotated(deg_to_rad(VW_GRAD))
	var f: String = VW_DATEIEN[datei]
	if not je.has(f):
		je[f] = []
	je[f].append([Transform3D(Basis(Vector3.UP, atan2(-b.x, -b.y)), Vector3(p.x, hoehe, p.y)), VW_LACK[lack], fposmod(p.x * 0.731 + p.y * 1.137, 1.0)])


func _nacharbeiten(e: Dictionary) -> void:
	## Scheiben kennen ihr Gegenüber, das ist je Bauwerk verschieden. Außerdem hängt hier die Weitstufe vor der Fernstufe
	var root := get_node(NodePath(String(e["name"]))) as Node3D
	var grob: MeshInstance3D = null
	var weit: MeshInstance3D = null
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if String(mi.name).begins_with("grob"):
			grob = mi
		elif String(mi.name).begins_with("weit"):
			weit = mi
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			var mn := String(m.resource_name) if m != null else ""
			if klar.has(mn) or (e["fern"] as Dictionary).has(mn):
				mi.set_surface_override_material(i, _scheibe(e, mn))
	var schatten := root.find_child("schattenkoerper", false, false) as MeshInstance3D
	if schatten != null and e.has("gruppe"):
		for i in schatten.mesh.get_surface_count():
			var m := schatten.mesh.surface_get_material(i)
			if m != null and String(m.resource_name) in durchsichtig:
				schatten.set_surface_override_material(i, _mats["Leer"])
	if weit == null or grob == null or weit.visibility_range_begin > 0.0:      # setzt altstadt.gd sie schon, bleibt es dabei
		return
	var hb := weit.get_aabb()
	weit.visibility_parent = NodePath("")
	weit.visibility_range_begin = WEIT_AB + Vector2(hb.size.x, hb.size.z).length() * 0.5
	weit.visibility_range_begin_margin = 10.0
	weit.visibility_range_end = WEITE
	weit.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	weit.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	grob.visibility_parent = NodePath("../" + String(weit.name))
	if e.has("stufen"):
		grob.visibility_range_begin = (e["stufen"] as Vector2).x
		weit.visibility_range_begin = (e["stufen"] as Vector2).y
		weit.visibility_range_end = 3300.0              # weiter weg übernimmt moderne_fern.gd
		if schatten != null:
			schatten.visibility_range_end = (e["stufen"] as Vector2).x


## Scheiben an die Himmelstafeln des Autoglases anschließen. Die Bauteile entstehen in Nebenfäden, die Tafeln gehören aber dem
## Hauptfaden, deshalb verzögert. Ohne car_sky.gd spiegelt Godot selbst (moderne_himmel.gdshaderinc)
static func _himmel(m: ShaderMaterial) -> void:
	if not ResourceLoader.exists("res://scripts/car_sky.gd"):
		return
	var quelle: Script = load("res://scripts/car_sky.gd")
	m.set_shader_parameter("himmel", 1.0)
	quelle.call_deferred("attach", m)
	quelle.call_deferred("ensure", Engine.get_main_loop())


static func _scheibe(e: Dictionary, mn: String) -> Material:
	var k := "%s@%s" % [mn, e.get("gruppe", e["name"])]
	_lock.lock()
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/moderne_glas.gdshader" if klar.has(mn) else "res://shaders/moderne_glas_fern.gdshader")
		m.set_shader_parameter("glas_rau", GLAS_RAU)
		_himmel(m)
		m.set_shader_parameter("gegen_weg", e["gegen"][0])
		m.set_shader_parameter("gegen_hoch", e["gegen"][1])
		m.set_shader_parameter("gegen_boden", float(e["y"]))
		m.set_shader_parameter("gegen_park", e.get("park", Vector4.ZERO))
		if klar.has(mn):
			for p: String in klar[mn]:
				if p != "durch":
					m.set_shader_parameter(p, klar[mn][p])
			var farbe: Variant = klar[mn].get("durch", e.get("durch") if klar[mn].is_empty() else null)
			if farbe != null:
				if not klar[mn].has("toenung"):
					m.set_shader_parameter("toenung", 0.02)      # das Schlucken steckt schon in der Farbe
				# gefärbtes Glas: zuerst den Hintergrund einfärben, danach spiegeln. Die Reihenfolge steht nur über den Vorrang fest
				var ton := ShaderMaterial.new()
				ton.shader = load("res://shaders/moderne_glas_ton.gdshader")
				ton.set_shader_parameter("durch", farbe)
				ton.render_priority = -1
				ton.next_pass = m
				m = ton
		else:
			m.set_shader_parameter("raum_licht", maxf(_stand, RAUM_NACHT))
			_fernglas[k] = true
			var f: Dictionary = e["fern"][mn]
			for p: String in f:
				if f[p] is Color:
					m.set_shader_parameter(p, (f[p] as Color).linear_to_srgb())
				elif p in ["riegel", "band"]:
					var v := PackedVector2Array()
					for q in f[p]:
						v.append(Vector2(q[0], q[1]))
					m.set_shader_parameter(p + "_n", v.size())
					v.resize(10 if p == "riegel" else 6)
					m.set_shader_parameter(p, v)
				else:
					m.set_shader_parameter(p, f[p])
		_mats[k] = m
	var r: Material = _mats[k]
	_lock.unlock()
	return r


static func _eigene(noise: Texture2D) -> void:
	_lock.lock()
	if not _mats.has("MBlende"):
		var stein: Shader = load("res://shaders/landmark_stone.gdshader")
		var korn := TexLib.texture("plaster_a", "normal")
		for nm: String in flaechen:
			var w: Array = flaechen[nm]
			var m := ShaderMaterial.new()
			m.shader = stein
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", korn)
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(w[i][0], w[i][1], w[i][2]))
			var werte := {"fuge": 0.0, "neu": 0.0, "ton": 0.0, "flut_farbe": Color(1.0, 0.86, 0.68)}
			werte.merge(w[3], true)
			for k: String in werte:
				var v = werte[k]
				if k == "shader":                       # gleiche Eingaben, andere Zeichnung
					m.shader = load("res://shaders/%s.gdshader" % v)
				else:
					m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
			_mats[nm] = m
		for nm: String in einfach:
			var g: Array = einfach[nm]
			var s := StandardMaterial3D.new()
			s.albedo_color = (g[0] as Color).linear_to_srgb()
			s.roughness = g[1] if float(g[1]) >= 0.0 else GLAS_RAU
			s.metallic = g[2]
			var extra: Dictionary = g[3] if g.size() > 3 else {}
			# Rahmen, Geländer und Bleche sind in den Modellen oft nur von vorn geschlossen. Durch Glas und über Brüstungen sieht man
			# sie auch von hinten und hätte dort Löcher
			s.cull_mode = BaseMaterial3D.CULL_DISABLED
			if extra.has("deckt"):                     # dünne Glasdächer ohne Raum dahinter
				s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				s.albedo_color.a = extra["deckt"]
				s.cull_mode = BaseMaterial3D.CULL_DISABLED
				s.metallic_specular = 0.8
			if nm in ["MPurpur", "MGlasDunkel", "MVitrine"]:
				s.metallic_specular = 0.8
			if nm in ["MLeuchte", "MVitrine"]:
				s.emission_enabled = true
				s.emission = Color(1.0, 0.86, 0.68)
				s.emission_energy_multiplier = 0.0
			if nm in ["VBaum", "VSchirm"] or extra.has("laub"):
				s.cull_mode = BaseMaterial3D.CULL_DISABLED
				s.backlight_enabled = true
				s.backlight = ((g[0] as Color) * 0.7).linear_to_srgb()
			_mats[nm] = s
		var innen: Shader = load("res://shaders/moderne_innen.gdshader")
		for nm: String in innen_:
			var g: Array = innen_[nm]
			var m := ShaderMaterial.new()
			m.shader = innen
			var c: Color = g[0]
			m.set_shader_parameter("farbe", Vector3(c.r, c.g, c.b))
			m.set_shader_parameter("art", g[1])
			m.set_shader_parameter("rau", g[2])
			if g.size() > 3:
				for k: String in g[3]:
					m.set_shader_parameter(k, g[3][k])
			_mats[nm] = m
		var neuwagen := ShaderMaterial.new()
		neuwagen.shader = load("res://shaders/moderne_wagen.gdshader")
		neuwagen.set_shader_parameter("lampe", VW_LICHT)
		_mats["VWagen"] = neuwagen
		var hs: Shader = load("res://shaders/moderne_halle.gdshader")
		for nm: String in halle:
			var g: Array = halle[nm]
			var m := ShaderMaterial.new()
			m.shader = hs
			var c: Color = g[0]
			var werte := {"noise_tex": noise, "farbe": Vector3(c.r, c.g, c.b), "rau": g[1], "metall": g[2], "fleck": g[3], "art": g[4]}
			werte.merge(g[5], true)
			if int(g[4]) == 2:
				werte["belag_tex"] = TexLib.texture("gravel", "albedo")
			for k: String in werte:
				m.set_shader_parameter(k, werte[k])
			_mats[nm] = m
		Museum.aussen(_mats, halle)
		Kino.werkstoffe(_mats, noise)
		Mhm.werkstoffe(_mats, noise)
		Palast.werkstoffe(_mats, noise)
		var haut: Shader = load("res://shaders/moderne_membran.gdshader")
		for nm: String in HAUT:
			var m := ShaderMaterial.new()
			m.shader = haut
			m.set_shader_parameter("noise_tex", noise)
			for k: String in HAUT[nm]:
				m.set_shader_parameter(k, HAUT[nm][k])
			_mats[nm] = m
		for nm: String in leuchten:
			var s := StandardMaterial3D.new()
			s.albedo_color = (leuchten[nm][0] as Color).linear_to_srgb()
			s.roughness = 0.35
			s.emission_enabled = true
			s.emission = (leuchten[nm][1] as Color).linear_to_srgb()
			s.emission_energy_multiplier = 0.0
			_mats[nm] = s
		var leer := StandardMaterial3D.new()
		leer.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		leer.albedo_color = Color(1.0, 1.0, 1.0, 0.0)
		_mats["Leer"] = leer
		_licht.x = -1.0
		var b := ShaderMaterial.new()
		b.shader = load("res://shaders/moderne_bild.gdshader")
		b.set_shader_parameter("bild", load("res://assets/models/moderne/wandbild.jpg"))
		b.set_shader_parameter("korn_tex", korn)
		_mats["MWandbild"] = b
		_stand = -1.0
	_lock.unlock()


func _process(_d: float) -> void:
	# Fassadenlicht folgt den Wahrzeichen (Landmarks.set_night), die Räume brennen am Tag schwach und nach eins nur noch als Notlicht
	var flut := maxf(Landmarks._night_last, 0.0)
	var spaet := Timetable.hours >= 1.0 and Timetable.hours < 5.0
	var raum := RAUM_NACHT if spaet else lerpf(RAUM_TAG, RAUM_ABEND, flut)
	_hallenlicht(flut)
	for l in _turmlampen:                          # je Kachel eigene Lampen, deshalb vor dem gemeinsamen Vergleich
		l.light_energy = 2.2 * raum
		l.visible = raum > 0.2
	if absf(raum - _stand) < 0.004:
		return
	if not _lock.try_lock():      # nie warten: Ein Kachelfaden hält die Sperre beim Laden und braucht dafür den Hauptfaden. Dann eben im nächsten Bild
		return
	_stand = raum
	for nm: String in _mats:
		if flaechen.has(nm) or nm == "MWandbild":
			(_mats[nm] as ShaderMaterial).set_shader_parameter("flut", flut)
		elif innen_.has(nm) or nm == "VWagen" or _fernglas.has(nm):
			(_mats[nm] as ShaderMaterial).set_shader_parameter("raum_licht", raum)
	if _mats.has("MLeuchte"):
		(_mats["MLeuchte"] as StandardMaterial3D).emission_energy_multiplier = 3.0 * flut
		(_mats["MVitrine"] as StandardMaterial3D).emission_energy_multiplier = 0.35 * flut
	_lock.unlock()


func _hallenlicht(flut: float) -> void:
	## Tageslicht unter dem Membrandach aus Sonnenstand und Himmel, dazu die Hallenlampen. Der Bahnhof ist die ganze Nacht beleuchtet
	if not _mats.has("HMembran"):
		return
	var env: Variant = get_tree().current_scene.get("env_mgr") if get_tree().current_scene != null else null
	if not (env is EnvManager) or (env as EnvManager).sun == null:
		return
	var sonne := (env as EnvManager).sun
	var tag := 1.0 - clampf((env as EnvManager).night_value, 0.0, 1.0)
	var ri := sonne.global_basis.z.normalized()
	var kraft := sonne.light_energy if sonne.visible else 0.0
	var stand := Vector4(ri.x, ri.y, ri.z, kraft + tag + flut)
	if (stand - _licht).length() < 0.006:
		return
	var c := sonne.light_color.srgb_to_linear()
	var direkt := Vector3(c.r, c.g, c.b) * kraft
	var himmel := Vector3(0.72, 0.85, 1.05) * tag * HIMMEL
	# Mittel über die gewölbte Haut: Auch tief stehende Sonne trifft eine Flanke voll. Die Schlitzoberlichter geben ein Viertel dazu
	var decke := (direkt * (0.30 + 0.55 * maxf(ri.y, 0.0)) + himmel) * 0.13 * 1.25
	var lampen := HALLENLAMPEN * lerpf(0.25, 1.0, flut)
	if not _lock.try_lock():      # nie warten: Ein Kachelfaden hält die Sperre beim Laden und braucht dafür den Hauptfaden. Dann eben im nächsten Bild
		return
	_licht = stand
	for nm: String in _mats:
		if halle.has(nm) or nm.begins_with("MGlasHalle@"):
			var teil: Array = Neustadt.LICHT.get(nm, Museum.LICHT if Museum.M_HALLE.has(nm.trim_suffix("A")) else Strab.licht(nm) if Strab.S_HALLE.has(nm) or Strab.S_HALLE2.has(nm) else [Neustadt.HALLENTAG if Neustadt.N_HALLE.has(nm) else 1.0])
			(_mats[nm] as ShaderMaterial).set_shader_parameter("tageslicht", decke * float(teil[0]))
			(_mats[nm] as ShaderMaterial).set_shader_parameter("lampen", lampen if teil.size() < 3 else lerpf(teil[1], teil[2], flut))
		elif HAUT.has(nm):
			var m := _mats[nm] as ShaderMaterial
			m.set_shader_parameter("sonne", ri)
			m.set_shader_parameter("sonne_licht", direkt)
			m.set_shader_parameter("himmel", himmel)
			m.set_shader_parameter("lampen", lampen)
		elif leuchten.has(nm):
			(_mats[nm] as StandardMaterial3D).emission_energy_multiplier = lerpf(leuchten[nm][2], leuchten[nm][3], flut)
	_lock.unlock()
