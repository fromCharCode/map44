class_name Pillnitz
extends Altstadt
## Schloss Pillnitz (tools/blender/pillnitz/): Wasserpalais mit Freitreppe zur Elbe und folgende. Einbau und Fernstufe erbt das Modul
## von altstadt.gd, hier stehen Liste, eigene Werkstoffe, die Malerei, die Eisengeländer und das Gelände unter der Freitreppe.
##
## Aufruf: eine Zeile in tile.gd vor dem Gebäudebau, wie bei der Altstadt.

const MODELLE := "res://assets/models/pillnitz/"
const BILDER := "res://assets/textures/pillnitz/"

# licht: Anteil der Räume, in denen abends noch Licht brennt. Das Palais ist Museum und Saal, abends fast dunkel
const BAUTEN := [
	{"file": "wp_mitte.glb", "x": 9674.52, "y": 0.0, "z": 4842.66, "yaw": -41.6834, "name": "WasserpalaisMitte", "gids": ["DESNATPU1000CDes"], "licht": 0.25, "gruppe": "wasserpalais"},
	{"file": "wp_pavillons.glb", "x": 9674.52, "y": 0.0, "z": 4842.66, "yaw": -41.6834, "name": "WasserpalaisPavillons", "gids": ["DESNATPU1000CDes"], "licht": 0.2, "gruppe": "wasserpalais"},
	{"file": "wp_fluegel.glb", "x": 9674.52, "y": 0.0, "z": 4842.66, "yaw": -41.6834, "name": "WasserpalaisFluegel", "gids": ["DESNATPU1000CDes"], "licht": 0.15, "gruppe": "wasserpalais"},
	{"file": "wp_freitreppe.glb", "x": 9674.52, "y": 0.0, "z": 4842.66, "yaw": -41.6834, "name": "Freitreppe", "gids": [], "licht": 0.0, "gruppe": "wasserpalais"},
	# grund: Fläche des Hauses in Hauskoordinaten, dort wächst nichts. Das Kamelienhaus steht im Stadtmodell in Winterstellung über der
	# Pflanze, hier in Sommerstellung daneben
	{"file": "bp_mitte.glb", "x": 9792.5, "y": 0.0, "z": 4711.2, "yaw": -224.61, "name": "BergpalaisMitte", "gids": ["DESNATPU1000C9zx"], "licht": 0.15, "gruppe": "bergpalais",
		"grund": [[[-33.6, -4.6], [-33.6, 1.5], [33.6, 1.5], [33.6, -4.6], [17.6, -4.6], [17.6, -17.8], [14.4, -17.8], [14.4, -21.2], [7.4, -21.2], [7.4, -22.8], [-7.4, -22.8], [-7.4, -21.2], [-14.4, -21.2], [-14.4, -17.8], [-17.6, -17.8], [-17.6, -4.6]]]},
	{"file": "bp_pavillons.glb", "x": 9792.5, "y": 0.0, "z": 4711.2, "yaw": -224.61, "name": "BergpalaisPavillons", "gids": ["DESNATPU1000C9zx"], "licht": 0.15, "gruppe": "bergpalais",
		"grund": [[[16.6, -17.4], [31.8, -17.4], [31.8, -3.4], [16.6, -3.4]], [[-31.8, -17.4], [-16.6, -17.4], [-16.6, -3.4], [-31.8, -3.4]]]},
	{"file": "bp_fluegel.glb", "x": 9792.5, "y": 0.0, "z": 4711.2, "yaw": -224.61, "name": "BergpalaisFluegel", "gids": ["DESNATPU1000C9zx"], "licht": 0.1, "gruppe": "bergpalais",
		"grund": [[[30.2, -25.2], [77.8, -25.2], [77.8, -12.4], [40.0, -12.4], [40.0, -3.0], [30.2, -3.0]], [[-30.2, -3.0], [-40.0, -3.0], [-40.0, -12.4], [-77.8, -12.4], [-77.8, -25.2], [-30.2, -25.2]]]},
	{"file": "np_mitte.glb", "x": 9795.97, "y": 0.0, "z": 4835.66, "yaw": -133.3713, "name": "NeuesPalaisMitte", "gids": ["DESNATP1Vq00015H", "DESNATPU1000HHyi"], "licht": 0.12, "gruppe": "neues_palais",
		"grund": [[[-29.7, -17.1], [-13.0, -17.1], [-13.0, -20.0], [-2.1, -20.0], [-2.1, -21.2], [2.1, -21.2], [2.1, -20.0], [13.0, -20.0], [13.0, -17.1], [29.7, -17.1], [29.7, -3.6], [13.7, -3.6], [13.7, 7.0], [-13.7, 7.0], [-13.7, -3.6], [-29.7, -3.6]]]},
	{"file": "np_ecken.glb", "x": 9795.97, "y": 0.0, "z": 4835.66, "yaw": -133.3713, "name": "NeuesPalaisEcken", "gids": ["DESNATP1Vq00015H", "DESNATPU1000HHyi"], "licht": 0.1, "gruppe": "neues_palais",
		"grund": [[[29.3, -17.0], [43.0, -17.0], [43.0, -2.0], [29.3, -2.0]], [[-43.0, -17.0], [-29.3, -17.0], [-29.3, -2.0], [-43.0, -2.0]], [[37.8, -2.2], [38.6, 2.9], [40.4, 6.9], [38.4, 8.6], [40.3, 10.9], [42.4, 9.3], [46.3, 11.4], [50.0, 12.5], [54.7, 13.0], [63.0, 12.6], [63.0, 8.1], [54.3, 8.7], [49.7, 7.9], [46.7, 7.0], [43.8, 4.3], [41.6, -2.2]], [[-37.6, -2.2], [-38.2, 2.5], [-40.0, 7.0], [-37.7, 8.5], [-39.1, 10.9], [-41.2, 9.8], [-44.8, 13.2], [-51.1, 16.6], [-55.9, 17.2], [-63.4, 16.2], [-63.4, 12.0], [-54.0, 12.3], [-50.4, 11.8], [-45.6, 8.6], [-42.4, 3.4], [-41.5, -2.2]]]},
	{"file": "np_fluegel.glb", "x": 9795.97, "y": 0.0, "z": 4835.66, "yaw": -133.3713, "name": "NeuesPalaisFluegel", "gids": ["DESNATP1Vq00015H", "DESNATPU1000HHyi"], "licht": 0.1, "gruppe": "neues_palais",
		"grund": [[[27.6, -78.4], [42.3, -78.4], [42.3, -16.0], [27.6, -16.0]], [[-42.3, -78.4], [-27.6, -78.4], [-27.6, -16.0], [-42.3, -16.0]]]},
	{"file": "pk_englisch.glb", "x": 9642.46, "y": 0.0, "z": 4380.33, "yaw": 0.0, "name": "EnglischerPavillon", "gids": ["DESNATPU1000F1rx"], "licht": 0.0,
		"grund": [[[-6.3, 0.9], [-3.8, 5.1], [0.9, 6.3], [5.1, 3.8], [6.3, -0.9], [3.8, -5.1], [-0.9, -6.3], [-5.1, -3.8]]]},
	{"file": "pk_china.glb", "x": 10026.78, "y": 0.0, "z": 4452.91, "yaw": -40.75, "name": "ChinesischerPavillon", "gids": ["DESNATPU1000HvRP"], "licht": 0.0,
		"grund": [[[-5.9, -3.2], [-3.3, -3.2], [-3.3, -4.6], [3.3, -4.6], [3.3, -3.2], [6.2, -3.2], [6.2, 6.4], [4.3, 6.4], [4.3, 7.8], [-3.8, 7.8], [-3.8, 6.4], [-5.9, 6.4]]]},
	{"file": "pk_orangerie.glb", "x": 9768.75, "y": 0.0, "z": 4516.65, "yaw": -44.62, "name": "Orangerie", "gids": ["DESNATPU1000FaOh"], "licht": 0.0,
		"grund": [[[-48.7, -15.0], [-4.0, -15.0], [-3.7, -17.6], [3.7, -17.6], [4.0, -15.0], [48.7, -15.0], [48.7, 0.3], [47.3, 7.6], [43.6, 7.4], [43.6, 0.4], [12.5, 0.4], [8.1, 5.2], [-8.1, 5.2], [-12.5, 0.4], [-43.6, 0.4], [-43.6, 7.4], [-47.3, 7.6], [-48.7, 0.3]]]},
	{"file": "pk_palmen.glb", "x": 9874.3, "y": 0.0, "z": 4470.4, "yaw": 26.2, "name": "Palmenhaus", "gids": ["DESNATPU1000DPrv"], "licht": 0.0,
		"grund": [[[-47.0, -5.1], [-14.7, -5.1], [-14.7, -6.6], [14.7, -6.6], [14.7, -5.1], [47.0, -5.1], [47.0, 4.9], [15.0, 4.9], [15.0, 8.2], [9.5, 8.2], [4.3, 14.0], [1.8, 14.0], [1.7, 15.7], [-1.7, 15.7], [-1.8, 14.0], [-4.3, 14.0], [-9.5, 8.2], [-11.5, 8.2], [-11.5, 9.9], [-14.2, 9.9], [-15.0, 8.2], [-15.0, 4.9], [-47.0, 4.9]]]},
	{"file": "pk_kamelie.glb", "x": 9719.0, "y": 0.0, "z": 4462.6, "yaw": -103.2, "name": "Kamelienhaus", "gids": ["DESNATP110000o60"], "licht": 0.0,
		"grund": [[[-7.8, -2.6], [-5.5, -5.9], [-2.3, -7.8], [2.3, -7.8], [5.9, -5.5], [7.8, -2.3], [7.8, 2.3], [5.9, 5.7], [4.6, 6.7], [4.6, 23.4], [-4.7, 23.4], [-4.7, 6.7], [-6.8, 4.2], [-7.8, 1.5]]]},
	{"file": "pk_gondel.glb", "x": 9684.7, "y": 0.0, "z": 4667.2, "yaw": 47.9, "name": "Tritonengondel", "gids": [], "licht": 0.0,
		"grund": [[[-8.7, -3.3], [8.7, -3.3], [8.7, 3.3], [-8.7, 3.3]]]},
	{"file": "pk_ufer.glb", "x": 9626.82, "y": 0.0, "z": 4817.59, "yaw": -41.6834, "name": "Ufertreppen", "gids": [], "licht": 0.0},
	{"file": "pk_garten.glb", "x": 9733.3, "y": 0.0, "z": 4776.85, "yaw": 0.0, "name": "Lustgarten", "gids": [], "licht": 0.0,
		"grund": [[[2.96, 8.5], [5.31, 9.6], [7.86, 9.1], [9.63, 7.2], [9.94, 4.63], [8.68, 2.36], [11.34, -0.4], [8.5, -2.96], [9.6, -5.31], [9.1, -7.86], [7.2, -9.63], [4.63, -9.94], [2.36, -8.68], [-0.4, -11.34], [-2.96, -8.5], [-5.31, -9.6], [-7.86, -9.1], [-9.63, -7.2], [-9.94, -4.63], [-8.68, -2.36], [-11.34, 0.4], [-8.5, 2.96], [-9.6, 5.31], [-9.1, 7.86], [-7.2, 9.63], [-4.63, 9.94], [-2.36, 8.68], [0.4, 11.34]]]},
	{"file": "pk_wache.glb", "x": 9875.3, "y": 0.0, "z": 4820.7, "yaw": -45.0, "name": "AlteWache", "gids": ["DESNATPU1000J0wU"], "licht": 0.3,
		"grund": [[[-8.3, -7.5], [7.5, -7.5], [7.5, 1.2], [5.4, 3.9], [3.0, 4.6], [3.0, 7.4], [-4.1, 7.4], [-4.1, 4.6], [-6.4, 3.9], [-8.5, 1.2]]]},
	{"file": "ww_schloss.glb", "x": 6916.48, "y": 0.0, "z": 591.54, "yaw": -67.67, "name": "SchlossWachwitz", "gids": ["DESNATPU1000FLOY"], "licht": 0.45,
		"grund": [[[-24.2, -9.9], [-24.2, -1.0], [-19.8, -1.0], [-19.8, 2.4], [-17.4, 2.4], [-17.4, 0.2], [-6.0, 0.2], [-6.0, 2.4], [6.5, 2.4], [6.5, 0.2], [17.0, 0.2], [24.1, -0.9], [29.5, -3.0], [31.5, -5.4], [31.1, -7.5], [29.6, -9.0], [24.2, -9.9], [27.6, -28.6], [18.2, -29.8], [15.6, -13.6], [3.8, -13.6], [3.8, -17.4], [2.7, -18.0], [-2.7, -18.0], [-3.8, -17.4], [-3.8, -13.6], [-15.6, -13.6], [-18.2, -29.8], [-27.6, -28.6]]]},
	{"file": "kp_schloss.glb", "x": 9193.0, "y": 0.0, "z": 3586.0, "yaw": -45.0, "name": "Keppschloss", "gids": ["DESNATPU1000Ix7S", "DESNATP17N0002LB"], "licht": 0.4,
		"grund": [[[-18.7, -12.2], [-12.4, -14.2], [1.9, -14.2], [7.4, -13.2], [7.4, -10.4], [24.6, -10.5], [24.6, -7.2], [27.6, -7.2], [27.6, -4.2], [31.5, -4.2], [31.5, 4.6], [23.0, 4.8], [22.9, 0.8], [7.0, 0.8], [6.6, 2.9], [1.8, 2.9], [1.0, -0.5], [-10.8, -0.5], [-10.8, 2.0], [-12.7, 4.4], [-15.9, 4.6], [-17.8, 2.0], [-18.7, -7.9]], [[2.2, 23.1], [2.5, 25.0], [4.1, 26.0], [6.0, 25.7], [7.0, 24.1], [6.7, 22.2], [5.1, 21.2], [3.2, 21.5]]]},
	{"file": "hv_villa.glb", "x": 9604.4, "y": 0.0, "z": 4060.1, "yaw": -45.0, "name": "KoeniglicheVilla", "gids": ["DESNATPU1000HtrR"], "licht": 0.4,
		"grund": [[[-9.0, -14.0], [8.5, -14.0], [8.9, 13.9], [4.2, 13.9], [4.2, 16.4], [-4.0, 16.4], [-4.0, 13.9], [-9.0, 13.9]], [[-10.8, 16.3], [16.3, 16.0], [16.3, 17.4], [-10.8, 17.9]]]},
]

# Verwitternde Oberflächen wie Altstadt.WETTER: Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const FLAECHEN := {
	"PiOrange": [[0.620, 0.272, 0.094], [0.530, 0.218, 0.069], [0.320, 0.140, 0.053], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiOrangeNut": [[0.620, 0.262, 0.091], [0.530, 0.210, 0.066], [0.320, 0.135, 0.052], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiOrangeHell": [[0.78, 0.385, 0.125], [0.68, 0.315, 0.092], [0.40, 0.195, 0.068], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiOcker": [[0.780, 0.390, 0.096], [0.680, 0.326, 0.071], [0.430, 0.212, 0.060], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiOckerHell": [[0.80, 0.645, 0.365], [0.70, 0.555, 0.305], [0.42, 0.335, 0.195], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiCreme": [[0.76, 0.630, 0.440], [0.66, 0.540, 0.370], [0.38, 0.310, 0.220], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiTon": [[0.560, 0.440, 0.285], [0.480, 0.370, 0.235], [0.300, 0.235, 0.150], {"fuge": 0.0, "korn": 0.45, "ton": 0.0}],
	"PiKepp": [[0.740, 0.665, 0.475], [0.660, 0.590, 0.410], [0.400, 0.350, 0.250], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiTafel": [[0.060, 0.078, 0.100], [0.045, 0.060, 0.078], [0.030, 0.038, 0.048], {"fuge": 0.008, "quader": [1.18, 1.15], "ton": 0.10, "rau": 0.5, "neu": 0.0}],
	"PiBeige": [[0.700, 0.600, 0.455], [0.600, 0.505, 0.375], [0.360, 0.300, 0.225], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiFasche": [[0.60, 0.215, 0.080], [0.50, 0.170, 0.062], [0.28, 0.105, 0.048], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiRotFeld": [[0.430, 0.084, 0.042], [0.355, 0.065, 0.032], [0.215, 0.047, 0.026], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PiRot": [[0.38, 0.062, 0.040], [0.30, 0.046, 0.031], [0.16, 0.034, 0.026], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiGrau": [[0.68, 0.675, 0.650], [0.585, 0.580, 0.555], [0.33, 0.325, 0.310], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiGrauNut": [[0.69, 0.685, 0.660], [0.595, 0.590, 0.565], [0.33, 0.325, 0.310], {"fuge": 0.010, "quader": [90.0, 0.42], "korn": 0.3, "ton": 0.03, "neu": 0.0, "schar": 0.0}],
	"PiBlauHell": [[0.600, 0.690, 0.650], [0.530, 0.615, 0.580], [0.330, 0.385, 0.365], {"fuge": 0.0, "korn": 0.25, "ton": 0.0}],
	"PiZiegel": [[0.300, 0.125, 0.080], [0.230, 0.092, 0.060], [0.110, 0.055, 0.042], {"fuge": 0.010, "quader": [0.26, 0.08], "ton": 0.18}],
	"PiHell": [[0.74, 0.735, 0.700], [0.65, 0.640, 0.605], [0.36, 0.350, 0.330], {"fuge": 0.0, "korn": 0.25, "ton": 0.0}],
	"PiWeiss": [[0.760, 0.730, 0.655], [0.685, 0.655, 0.585], [0.500, 0.475, 0.420], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiGruen": [[0.530, 0.495, 0.365], [0.445, 0.412, 0.300], [0.250, 0.232, 0.172], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiGruenRand": [[0.62, 0.480, 0.245], [0.52, 0.395, 0.195], [0.30, 0.230, 0.125], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiMarmor": [[0.740, 0.700, 0.625], [0.640, 0.600, 0.530], [0.380, 0.365, 0.350], {"fuge": 0.0, "korn": 0.12, "ton": 0.0, "rau": 0.45, "neu": 0.0}],
	"PiKapitell": [[0.76, 0.670, 0.500], [0.63, 0.525, 0.350], [0.36, 0.280, 0.170], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiStein": [[0.62, 0.555, 0.440], [0.465, 0.412, 0.322], [0.105, 0.097, 0.086], {"fuge": 0.005, "quader": [1.25, 0.46]}],
	# Cottaer Sandstein der Säulen und Gewände an den Flügelbauten: gelbgrau, wenig verkrustet
	"PiSand": [[0.60, 0.500, 0.360], [0.475, 0.385, 0.270], [0.200, 0.170, 0.130], {"fuge": 0.005, "quader": [6.0, 0.46], "ton": 0.10, "neu": 0.0}],
	"PiQuader": [[0.610, 0.525, 0.395], [0.490, 0.412, 0.300], [0.230, 0.197, 0.150], {"fuge": 0.004, "quader": [1.5, 0.95], "ton": 0.20}],
	"PiSandGrau": [[0.60, 0.540, 0.425], [0.500, 0.445, 0.345], [0.270, 0.240, 0.190], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PiNut": [[0.78, 0.600, 0.440], [0.68, 0.500, 0.350], [0.40, 0.290, 0.200], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PiLadenGelb": [[0.76, 0.450, 0.140], [0.66, 0.375, 0.105], [0.38, 0.215, 0.070], {"fuge": 0.0, "korn": 0.15, "ton": 0.0, "rau": 0.6, "neu": 0.0}],
	"PiSockel": [[0.66, 0.590, 0.470], [0.55, 0.482, 0.375], [0.28, 0.245, 0.190], {"fuge": 0.003, "quader": [2.2, 0.62], "ton": 0.06, "neu": 0.0, "schar": 0.0}],
	"PiMauer": [[0.180, 0.148, 0.100], [0.108, 0.089, 0.061], [0.036, 0.033, 0.026], {"fuge": 0.008, "quader": [1.05, 0.46], "ton": 0.20, "neu": 0.05, "alt": 0.05, "streu": 0.13}],
	"PiStufen": [[0.165, 0.158, 0.128], [0.098, 0.097, 0.075], [0.050, 0.053, 0.037], {"fuge": 0.008, "quader": [1.90, 1.05], "ton": 0.14, "rau": 0.94, "neu": 0.03}],
	"PiSchiefer": [[0.028, 0.032, 0.041], [0.019, 0.022, 0.029], [0.012, 0.014, 0.018], {"fuge": 0.006, "bosse": 0.008, "quader": [0.26, 0.17], "ton": 0.3, "rau": 0.96, "neu": 0.0, "streu": 0.34}],
	# Freitreppe und Sockel des Neuen Palais, Fassung des Fontänenbeckens: graubraun verwitterter Sandstein ohne Kruste
	"PiSandAlt": [[0.360, 0.315, 0.245], [0.245, 0.214, 0.168], [0.110, 0.100, 0.082], {"fuge": 0.006, "quader": [1.60, 0.50], "ton": 0.20, "rau": 0.93, "neu": 0.03, "streu": 0.10}],
	"PiMauerDunkel": [[0.125, 0.110, 0.084], [0.062, 0.056, 0.044], [0.026, 0.025, 0.020], {"fuge": 0.008, "quader": [1.55, 0.95], "ton": 0.20, "neu": 0.03, "streu": 0.12}],
	"PiPlatten": [[0.44, 0.395, 0.320], [0.315, 0.283, 0.232], [0.140, 0.128, 0.110], {"fuge": 0.010, "quader": [1.7, 1.05], "ton": 0.28, "rau": 0.92, "neu": 0.03}],
	"PiLadenBlau": [[0.074, 0.092, 0.112], [0.052, 0.066, 0.082], [0.030, 0.037, 0.046], {"fuge": 0.009, "bosse": 0.022, "quader": [90.0, 0.078], "korn": 0.15, "ton": 0.0, "rau": 0.6, "neu": 0.0}],
	"PiLadenGrau": [[0.190, 0.250, 0.330], [0.145, 0.195, 0.265], [0.080, 0.105, 0.140], {"fuge": 0.009, "bosse": 0.022, "quader": [90.0, 0.078], "korn": 0.15, "ton": 0.0, "rau": 0.6, "neu": 0.0}],
	"PiLadenTuerkis": [[0.055, 0.205, 0.220], [0.040, 0.158, 0.172], [0.024, 0.085, 0.095], {"fuge": 0.009, "bosse": 0.022, "quader": [90.0, 0.078], "korn": 0.15, "ton": 0.0, "rau": 0.6, "neu": 0.0}],
	"PiPlattenRot": [[0.330, 0.205, 0.160], [0.245, 0.150, 0.118], [0.120, 0.080, 0.064], {"fuge": 0.008, "quader": [0.9, 0.6], "ton": 0.24, "rau": 0.92, "neu": 0.03}],
	"PiLadenOcker": [[0.560, 0.272, 0.086], [0.460, 0.212, 0.066], [0.270, 0.122, 0.042], {"fuge": 0.009, "bosse": 0.022, "quader": [90.0, 0.078], "korn": 0.15, "ton": 0.0, "rau": 0.65, "neu": 0.0}],
	"PiLadenCreme": [[0.77, 0.670, 0.460], [0.68, 0.580, 0.380], [0.40, 0.340, 0.230], {"fuge": 0.0, "korn": 0.15, "ton": 0.0, "rau": 0.6, "neu": 0.0}],
	# Kupferdächer der Flügelbauten: helles Blaugrün, einzelne Bahnen braun; die Stirnseite im Osten ist fast ohne Patina
	"PiKupfer": [[0.255, 0.410, 0.345], [0.180, 0.292, 0.245], [0.098, 0.102, 0.080], {"fuge": 0.0, "falz": 0.58, "korn": 0.12, "rau": 0.62, "metall": 0.1, "neu": 0.0, "ton": 0.42}],
	"PiKupferAlt": [[0.200, 0.265, 0.238], [0.118, 0.146, 0.134], [0.050, 0.055, 0.052], {"fuge": 0.0, "falz": 0.58, "korn": 0.14, "rau": 0.82, "metall": 0.00, "neu": 0.0, "ton": 0.45}],
	"PiKupferDunkel": [[0.100, 0.113, 0.109], [0.064, 0.070, 0.068], [0.034, 0.034, 0.034], {"fuge": 0.0, "falz": 0.58, "korn": 0.12, "rau": 0.80, "metall": 0.00, "neu": 0.0, "ton": 0.30}],
}
# Gemalte Flächen: [Grund, Figur, Licht, Boden], linear
const MALEREI := {
	"PiFriesRot": [[0.350, 0.056, 0.028], [0.092, 0.086, 0.122], [0.190, 0.190, 0.245], [0.500, 0.260, 0.095]],
	"PiFriesOcker": [[0.600, 0.180, 0.054], [0.215, 0.034, 0.025], [0.360, 0.085, 0.045], [0.215, 0.034, 0.025]],
	"PiFriesKoralle": [[0.620, 0.225, 0.125], [0.700, 0.290, 0.170], [0.760, 0.350, 0.220], [0.480, 0.155, 0.085]],
	"PiBildHell": [[0.700, 0.590, 0.430], [0.085, 0.100, 0.135], [0.300, 0.320, 0.350], [0.300, 0.310, 0.310]],
	# Weiß gestrichene Dachuntersichten ohne Bild: dieselbe Aufhellung vom Boden wie an den Hohlkehlen
	"PiUntersicht": [[0.640, 0.635, 0.600], [0.640, 0.635, 0.600], [0.640, 0.635, 0.600], [0.640, 0.635, 0.600]],
	"PiBildGruen": [[0.430, 0.390, 0.300], [0.100, 0.100, 0.090], [0.260, 0.250, 0.210], [0.230, 0.220, 0.180]],
	# Loggia und Fensterfelder am Bergpalais: Grautonzeichnung auf Creme, Blau auf hellerem Rot
	"PiBildCreme": [[0.690, 0.500, 0.290], [0.260, 0.240, 0.170], [0.560, 0.420, 0.250], [0.420, 0.340, 0.210]],
	"PiBildRot": [[0.330, 0.050, 0.034], [0.125, 0.135, 0.215], [0.260, 0.280, 0.360], [0.300, 0.190, 0.090]],
}
# Glatte Werkstoffe: Farbe (linear), Rauheit, Metall. Auch tools/blender/pillnitz/build_pil.py liest diese Liste
const EIGEN_GLATT := {
	"PiRahmen": [Color(0.130, 0.060, 0.040), 0.5, 0.0],
	"PiRahmenHell": [Color(0.560, 0.555, 0.530), 0.5, 0.0],
	"PiRahmenTuerkis": [Color(0.170, 0.345, 0.330), 0.5, 0.0],
	"PiTuerFlieder": [Color(0.440, 0.430, 0.480), 0.5, 0.0],
	"PiFlieseBlau": [Color(0.170, 0.205, 0.345), 0.35, 0.0],
	"PiZinkGrau": [Color(0.300, 0.305, 0.300), 0.5, 0.2],
	"PiKupferHell": [Color(0.330, 0.520, 0.460), 0.6, 0.0],
	"PiTuer": [Color(0.060, 0.076, 0.112), 0.5, 0.0],
	"PiTuerBraun": [Color(0.170, 0.118, 0.078), 0.55, 0.0],
	"PiZink": [Color(0.400, 0.410, 0.400), 0.45, 0.3],
	"PiBlech": [Color(0.070, 0.074, 0.076), 0.5, 0.3],
	"PiEisen": [Color(0.480, 0.505, 0.510), 0.5, 0.0],
	"PiRotLack": [Color(0.330, 0.052, 0.022), 0.45, 0.0],
	"PiStahlGrau": [Color(0.165, 0.175, 0.155), 0.45, 0.2],
	"PiGitterrost": [Color(0.200, 0.205, 0.200), 0.7, 0.2],
	"PiStamm": [Color(0.115, 0.080, 0.050), 0.9, 0.0],
	"PiBlatt": [Color(0.036, 0.085, 0.024), 0.55, 0.0],
	"PiBlattHell": [Color(0.075, 0.140, 0.036), 0.55, 0.0],
	# Gewächshausglas; in der Weitstufe fehlen die Sprossen, dafür ist die Scheibe dort heller und dichter
	"PiGlasKlar": [Color(0.095, 0.120, 0.120, 0.38), 0.06, 0.0],
	"PiGlasFern": [Color(0.360, 0.385, 0.380, 0.55), 0.12, 0.0],
}

# Gelände unter Terrassen, Treppen und Häusern halten, nur absenkend: Das Laserscan-Gelände trägt Podeste und Stufen selbst und läge sonst in
# den Belägen der Modelle. Neben der Treppe trägt es Reste der Ufermauer, dort gilt das glatte Profil der Böschung nebenan.
# Umriss und Höhenprofil [z, y] in Hauskoordinaten, belag = Fläche ohne Bewuchs, wenn sie kleiner ist als der Umriss.
# build_pil.py liest dieselbe Liste für das Backen
# SENKEN ANFANG
const SENKEN := [
	{"ort": "Terrasse und Freitreppe", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[9.6, 22], [9.6, 8], [14, 8], [18, 5], [22, 3], [24, -4.5], [-24, -4.5], [-22, 3], [-18, 5], [-14, 8], [-9.3, 8], [-9.3, 22]],
		"profil": [[-4.5, -0.9], [7, -1], [9, -1.7], [13, -3.5], [16, -5], [18.5, -6.5]]},
	{"ort": "Terrasse West und Böschung davor", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-9.3, 22], [-36, 22], [-36, 9], [-25.2, 9], [-26.78, 7.57], [-28.0, 7.25], [-29.3, 5.95], [-30.2, 4.5], [-29.0, 3.8], [-29.0, -4.5], [-9.3, -4.5]],
		"profil": [[-4.5, -0.55], [9, -0.55], [10, -0.7], [12, -1.5], [14, -2.45], [16, -3.25], [18, -4.05], [20, -4.95], [22, -5.25]],
		"belag": [[-9.3, 18.2], [-10.3, 17.4], [-13.05, 15.95], [-16.74, 14.24], [-20.31, 12.38], [-23.63, 10.11], [-26.78, 7.57], [-29.3, 5.5], [-30.2, 4.5], [-30.6, 2.0], [-30.6, -4.5], [-9.3, -4.5]]},
	{"ort": "Terrasse Ost und Böschung davor", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[9.6, 22], [36, 22], [36, 5], [30.3, 5], [30.2, 4.5], [29.0, 3.8], [29.0, -4.5], [9.6, -4.5]],
		"profil": [[-4.5, -0.55], [4.5, -0.55], [6, -0.95], [8, -1.25], [10, -1.85], [12, -2.75], [14, -3.65], [16, -4.45], [18, -5.2], [22, -5.3]],
		"belag": [[9.6, 18.2], [10.3, 17.4], [13.05, 15.95], [16.74, 14.24], [20.31, 12.38], [23.63, 10.11], [26.78, 7.57], [29.3, 5.5], [30.2, 4.5], [30.6, 2.0], [30.6, -4.5], [9.6, -4.5]]},
	# Beide Steintreppen: außen Boden bis an die Oberkante der Randsteine, unter den Stufen 0,2 m tiefer (Raster 1 m)
	{"ort": "Steintreppe in der Böschung West, Rand", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-43.1, 6.2], [-43.1, 21.0], [-38.9, 21.0], [-38.9, 6.2]], "belag": [],
		"profil": [[6.2, -0.23], [7.2, -0.25], [16.0, -3.62], [17.45, -3.62], [20.5, -4.87], [21.0, -4.9]]},
	{"ort": "Steintreppe in der Böschung West", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-42.4, 6.2], [-42.4, 21.4], [-39.6, 21.4], [-39.6, 6.2]],
		"profil": [[6.2, -0.4], [7.2, -0.45], [15.63, -3.68], [16.0, -3.82], [17.45, -3.82], [20.2, -5.08], [21.4, -5.2]]},
	{"ort": "Zweite Steintreppe in der Böschung West, Rand", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-64.7, 4.2], [-64.7, 21.6], [-61.9, 21.6], [-61.9, 4.2]], "belag": [],
		"profil": [[4.2, 0.12], [5.2, 0.1], [15.55, -3.55], [18, -3.55], [21.1, -4.8], [21.6, -4.82]]},
	{"ort": "Zweite Steintreppe in der Böschung West", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-64.0, 4.2], [-64.0, 22], [-62.6, 22], [-62.6, 4.2]],
		"profil": [[4.2, -0.05], [5.2, -0.1], [15.1, -3.6], [15.6, -3.75], [18, -3.75], [21.1, -5.0], [22, -5.2]]},
	{"ort": "Rand vor den Gartenpodesten", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[33, -15.6], [33, -25], [-33, -25], [-33, -15.6]],
		"profil": [[-25, 3.06], [-15.6, 3.06]], "belag": []},
	{"ort": "Mittelbau und Gartenpodest", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[16.6, -3.4], [16.6, -17.2], [13.7, -17.2], [13.7, -20.3], [6.8, -20.3], [6.8, -22.6], [-6.8, -22.6], [-6.8, -20.3], [-13.7, -20.3], [-13.7, -17.2], [-16.6, -17.2], [-16.6, -3.4]],
		"profil": [[-22.6, 2.6], [-15.7, 2.6], [-13.5, -1], [-3.4, -1]]},
	{"ort": "Eckpavillon Ost", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[16.6, -3.8], [31.2, -3.8], [31.2, -15.8], [16.6, -15.8]],
		"profil": [[-15.8, 2.6], [-13.2, 2.6], [-11, -0.9], [-3.8, -0.9]]},
	{"ort": "Weg vor dem Verbindungsbau Ost", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[30.5, -2.2], [38, -2.2], [38, -12.5], [30.5, -12.5]],
		"profil": [[-12.5, 0.45], [-9, 0.4], [-5, 0.25], [-2.2, 0.05]]},
	{"ort": "Weg vor dem Flügel Ost", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[38, -3], [76, -3], [76, -13.6], [38, -13.6]],
		"profil": [[-13.6, 0.6], [-3, 0.55]]},
	{"ort": "Podest am Flügel Ost", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[31.2, -12.9], [77, -12.9], [77, -24.4], [31.2, -24.4]],
		"profil": [[-24.4, 2.9], [-15, 2.9], [-12.9, 0.6]]},
	{"ort": "Eckpavillon West", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-16.6, -3.8], [-31.2, -3.8], [-31.2, -15.8], [-16.6, -15.8]],
		"profil": [[-15.8, 2.6], [-13.2, 2.6], [-11, -0.9], [-3.8, -0.9]]},
	{"ort": "Weg vor dem Verbindungsbau West", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-30.5, -2.2], [-38, -2.2], [-38, -12.5], [-30.5, -12.5]],
		"profil": [[-12.5, 0.45], [-9, 0.4], [-5, 0.25], [-2.2, 0.05]]},
	{"ort": "Weg vor dem Flügel West", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-38, -3], [-76, -3], [-76, -13.6], [-38, -13.6]],
		"profil": [[-13.6, 0.6], [-3, 0.55]]},
	{"ort": "Podest am Flügel West", "x": 9674.52, "z": 4842.66, "yaw": -41.6834,
		"poly": [[-31.2, -12.9], [-77, -12.9], [-77, -24.4], [-31.2, -24.4]],
		"profil": [[-24.4, 2.9], [-15, 2.9], [-12.9, 0.6]]},
	{"ort": "Podest am Bergpalais zum Park", "x": 9792.5, "z": 4711.2, "yaw": -224.61,
		"poly": [[-33.0, -4.5], [33.0, -4.5], [33.0, 0.3], [7.0, 0.3], [7.0, 2.2], [-7.0, 2.2], [-7.0, 0.3], [-33.0, 0.3]],
		"profil": [[-4.5, 3.6], [-0.5, 3.55], [0, 3.35], [0.8, 3.15], [1.3, 3.02], [2.2, 3.08]], "belag": []},
	{"ort": "Podest am Bergpalais zum Garten", "x": 9792.5, "z": 4711.2, "yaw": -224.61,
		"poly": [[-32.3, -11.8], [-32.3, -16.4], [-17.2, -16.4], [-17.2, -17.2], [-14.2, -17.2], [-14.2, -20.9], [-7.2, -20.9], [-7.2, -22.7], [7.2, -22.7], [7.2, -20.9], [14.2, -20.9], [14.2, -17.2], [17.2, -17.2], [17.2, -16.4], [32.3, -16.4], [32.3, -11.8]],
		"profil": [[-22.7, 3.1], [-20.7, 3.35], [-19.5, 3.6], [-11.8, 3.6]], "belag": []},
	{"ort": "Freitreppe am Neuen Palais", "x": 9795.97, "z": 4835.66, "yaw": -133.3713,
		"poly": [[-13.6, 2.8], [13.6, 2.8], [13.6, 10.0], [-13.6, 10.0]],
		"profil": [[2.8, 3.7], [4.5, 3.4], [5.5, 3.0], [7, 2.98], [10, 3.03]], "belag": []},
	{"ort": "Terrasse des Chinesischen Pavillons", "x": 10026.78, "z": 4452.91, "yaw": -40.75,
		"poly": [[-5.4, -3.0], [5.8, -3.0], [5.8, 6.3], [3.7, 6.3], [3.7, 8.6], [-3.4, 8.6], [-3.4, 6.3], [-5.4, 6.3]],
		"profil": [[-3, 16.3], [6, 16.3], [6.6, 16.15], [7.2, 15.85], [8.6, 15.95]], "belag": []},
	{"ort": "Treppe der Orangerie Ost", "x": 9768.75, "z": 4516.65, "yaw": -44.62,
		"poly": [[43.4, -1.0], [47.0, -1.0], [47.0, 7.4], [43.4, 7.4]],
		"profil": [[-1, 7.45], [4.3, 7.4], [4.8, 7.15], [5.8, 6.88], [6.4, 6.72], [7.4, 6.6]], "belag": []},
	{"ort": "Treppe der Orangerie West", "x": 9768.75, "z": 4516.65, "yaw": -44.62,
		"poly": [[-47.0, -1.0], [-43.4, -1.0], [-43.4, 7.4], [-47.0, 7.4]],
		"profil": [[-1, 7.45], [4.3, 7.4], [4.8, 7.15], [5.8, 6.88], [6.4, 6.72], [7.4, 6.6]], "belag": []},
	{"ort": "Tür der Orangerie Ost", "x": 9768.75, "z": 4516.65, "yaw": -44.62,
		"poly": [[46.6, -10.0], [49.2, -10.0], [49.2, -5.4], [46.6, -5.4]],
		"profil": [[-10, 6.48], [-5.4, 6.48]], "belag": []},
	{"ort": "Tür der Orangerie West", "x": 9768.75, "z": 4516.65, "yaw": -44.62,
		"poly": [[-49.2, -10.0], [-46.6, -10.0], [-46.6, -5.4], [-49.2, -5.4]],
		"profil": [[-10, 6.42], [-5.4, 6.42]], "belag": []},
	{"ort": "Palmenhaus, Mittelbau und Vorplatz", "x": 9874.3, "z": 4470.4, "yaw": 26.2,
		"poly": [[-13.6, -5.0], [14.0, -5.0], [14.0, 4.9], [14.7, 4.9], [14.7, 8.2], [9.6, 8.2], [4.9, 13.4], [3.0, 13.9], [-2.6, 13.9], [-4.6, 13.0], [-9.5, 8.2], [-14.4, 8.2], [-14.4, 5.9], [-13.6, 5.9]],
		"profil": [[-5, 12.55], [13.9, 12.55]], "belag": []},
	{"ort": "Palmenhaus, Flügel Ost", "x": 9874.3, "z": 4470.4, "yaw": 26.2,
		"poly": [[14.0, -5.0], [46.7, -5.0], [46.7, 4.4], [14.0, 4.4]],
		"profil": [[-5, 13.08], [4.4, 13.08]], "belag": []},
	{"ort": "Palmenhaus, Treppe Mitte", "x": 9874.3, "z": 4470.4, "yaw": 26.2,
		"poly": [[-1.6, 13.2], [1.7, 13.2], [1.7, 16.4], [-1.6, 16.4]],
		"profil": [[13.2, 12.55], [14, 12.15], [14.8, 11.95], [16.4, 11.98]], "belag": []},
	{"ort": "Palmenhaus, Treppe West", "x": 9874.3, "z": 4470.4, "yaw": 26.2,
		"poly": [[-14.4, 7.6], [-11.7, 7.6], [-11.7, 11.0], [-14.4, 11.0]],
		"profil": [[7.6, 12.55], [8.2, 12.32], [8.8, 11.95], [9.3, 11.8], [10, 11.86], [11, 12.02]], "belag": []},
	{"ort": "Schutzdach der Gondel", "x": 9684.7, "z": 4667.2, "yaw": 47.9,
		"poly": [[-8.6, -3.1], [8.6, -3.1], [8.6, 3.1], [-8.6, 3.1]],
		"profil": [[-3.1, 2.9], [3.1, 2.9]], "belag": []},
	{"ort": "Turmportal des Keppschlosses", "x": 9193.0, "z": 3586.0, "yaw": -45.0,
		"poly": [[1.6, 0.8], [6.9, 0.8], [6.9, 3.6], [1.6, 3.6]],
		"profil": [[0.8, 20.55], [2, 20.4], [3.6, 20.42]], "belag": []},
	{"ort": "Boden unter dem Fontänenbecken", "x": 9733.3, "z": 4776.85, "yaw": 0.0, "belag": [],
		"poly": [[3.36, 8.06], [5.38, 9.0], [7.57, 8.58], [9.08, 6.95], [9.35, 4.74], [8.28, 2.79], [10.49, -0.37], [8.06, -3.36], [9.0, -5.38], [8.58, -7.57], [6.95, -9.08], [4.74, -9.35], [2.79, -8.28], [-0.37, -10.49], [-3.36, -8.06], [-5.38, -9.0], [-7.57, -8.58], [-9.08, -6.95], [-9.35, -4.74], [-8.28, -2.79], [-10.49, 0.37], [-8.06, 3.36], [-9.0, 5.38], [-8.58, 7.57], [-6.95, 9.08], [-4.74, 9.35], [-2.79, 8.28], [0.37, 10.49]],
		"profil": [[-12.0, 2.84], [12.0, 2.84]]},
]
# SENKEN ENDE

# Lustgarten: Das Fontänenbecken der Karte ist ein grober Ring ohne Fassung, das Modell pk_garten bringt Becken, Wasser und Bänke mit
const BECKEN_PI := Vector2(9733.3, 4776.85)
const LUSTGARTEN := Rect2(9640.0, 4688.0, 156.0, 152.0)

# Mauern und Treppen der Karte, die das Modell mitbringt: Anfangspunkt in Weltkoordinaten
const WEG_MAUERN_PI := [[9649.06, 4826.69], [9694.24, 4866.36], [9882.19, 4483.91], [9865.92, 4483.74]]
const WEG_TREPPEN_PI := [[9661.82, 4857.32], [9668.79, 4842.18], [9676.11, 4848.71], [9760.33, 4858.61], [9800.76, 4550.24], [9729.71, 4490.42],
	[9881.67, 4485.65], [9641.95, 4817.7]]

# Unter den Säulenvorbauten rechnet SDFGI einzelne Sonden im Mauerwerk schwarz, an der Wand steht dann ein dunkler Fleck. Diese Häuser
# empfangen das Licht weiter, zählen aber nicht als Hindernis: Ihre Verschattung ist gebacken
const OHNE_GI := ["WasserpalaisMitte", "BergpalaisMitte", "NeuesPalaisMitte"]
const WEIT_AB_PI := 350.0            # Abstand vom Rand des Modells, ab dem die flache Weitstufe steht

static var _stand := -1.0
var _boden: Terrain


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var mitte := Tile.center_of(tile.e_km, tile.n_km)
	var hier := BAUTEN.filter(func(e) -> bool: return absf(float(e["x"]) - mitte.x) <= Tile.SIZE * 0.5 and absf(float(e["z"]) - mitte.y) <= Tile.SIZE * 0.5)
	# Ein Haus aus mehreren Dateien erscheint nur vollständig, sonst bleibt das Gebäude des Stadtmodells stehen
	if hier.is_empty() or hier.any(func(e) -> bool: return not ResourceLoader.exists(MODELLE + String(e["file"]))):
		return
	_materialien(noise)
	_eigene(noise)
	var me := Pillnitz.new()
	me.name = "Pillnitz"
	einbauen_liste(tile, noise, BAUTEN, MODELLE, me)
	me._harte_wechsel()
	me._karte_bereinigen(tile.city)
	me._senken(tile.terrain)
	if hier.any(func(e) -> bool: return e["file"] == "pk_garten.glb"):
		_ohne_graben(tile.terrain)


func _karte_bereinigen(city: Dictionary) -> void:
	for k: String in ["barriers", "steps"]:
		var weg: Array = WEG_MAUERN_PI if k == "barriers" else WEG_TREPPEN_PI
		city[k] = (city.get(k, []) as Array).filter(func(b) -> bool:
			var p := Vector2(b["pts"][0][0], b["pts"][0][1])
			return not weg.any(func(q) -> bool: return p.distance_to(Vector2(q[0], q[1])) < 0.4))
	city["water"] = (city.get("water", []) as Array).filter(func(w) -> bool:
		return Vector2(w["rings"][0][0][0], w["rings"][0][0][1]).distance_to(BECKEN_PI) > 13.0)
	city["props"] = (city.get("props", []) as Array).filter(func(b) -> bool:
		return b[3] != "bench" or not LUSTGARTEN.has_point(Vector2(b[0], b[1])))
	# Dieselben Bänke stehen auch in der Möblierung. Hydranten setzt sie nach Zufall, vor den Palais gibt es keine über der Erde
	var life: Dictionary = city.get("life", {})
	life["furniture"] = (life.get("furniture", []) as Array).filter(func(b) -> bool:
		return not String(b[0]) in ["bench", "hydrant"] or not LUSTGARTEN.has_point(Vector2(b[1], b[2])))
	# Der Gedenkstein der Karte läge im Pfeiler der Freitreppe
	life["monuments"] = (life.get("monuments", []) as Array).filter(func(m) -> bool:
		return String(m[0]) != "mon_stone" or Vector2(m[1], m[2]).distance_to(Vector2(9656.01, 4851.47)) > 0.5)
	# Auf Terrasse, Treppe und Podesten wächst nichts, begehbar bleiben sie: "boden_frei" sperrt nur Pflanzen, "boden" gilt auch den
	# Fußgängern als Haus
	var boden: Array = (city.get("boden", []) as Array).duplicate()
	var frei: Array = (city.get("boden_frei", []) as Array).duplicate()
	for f: Dictionary in SENKEN:
		var tf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(f["yaw"]))), Vector3(float(f["x"]), 0.0, float(f["z"])))
		var ring := []
		for q: Array in f.get("belag", f["poly"]):
			var w := tf * Vector3(q[0], 0.0, q[1])
			ring.append([w.x, w.z])
		if not ring.is_empty():
			frei.append([ring])
	var ringe: Array[PackedVector2Array] = []
	for e: Dictionary in BAUTEN:
		var tf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(e["yaw"]))), Vector3(float(e["x"]), 0.0, float(e["z"])))
		for r: Array in e.get("grund", []):
			var ring := PackedVector2Array()
			for q: Array in r:
				var w := tf * Vector3(q[0], 0.0, q[1])
				ring.append(Vector2(w.x, w.z))
			ringe.append(ring)
			boden.append([Array(ring).map(func(q: Vector2) -> Array: return [q.x, q.y])])
	city["boden"] = boden
	city["boden_frei"] = frei
	# Das Laserscan-Baumverzeichnis hält auch das Schutzdach der Gondel und das Kamelienhaus für Kronen
	var platz: Array[Rect2] = []
	for r in ringe:
		var b := Rect2(r[0], Vector2.ZERO)
		for q in r:
			b = b.expand(q)
		platz.append(b)
	city["trees"] = (city.get("trees", []) as Array).filter(func(t) -> bool:
		var p := Vector2(t[0], t[1])
		for i in ringe.size():
			if platz[i].has_point(p) and Geometry2D.is_point_in_polygon(p, ringe[i]):
				return false
		return true)


func _harte_wechsel() -> void:
	## Nah- und Fernteil wechseln an derselben Entfernung und ohne Übergangsstreifen: Mit Streifen standen beide Stufen zugleich
	for n in find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if OHNE_GI.has(String(_haus(g).name)):
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		g.visibility_range_begin_margin = 0.0
		g.visibility_range_end_margin = 0.0
		if String(g.name).begins_with("weit"):
			# Die Schauseite sieht man vom anderen Elbufer aus 150 bis 300 m, dort müssen Gauben, Türmchen und Fries noch plastisch stehen
			var hb := g.get_aabb()
			g.visibility_range_begin = WEIT_AB_PI + Vector2(hb.size.x, hb.size.z).length() * 0.5


func _haus(n: Node) -> Node:
	while n.get_parent() != self:
		n = n.get_parent()
	return n


func _senken(t: Terrain) -> void:
	_boden = t
	var h := t.heights
	t.heights = PackedFloat32Array()             # einzige Referenz, sonst kopiert jeder Schreibzugriff 16 MB
	t.heights = _absenken(h, t.grid_w, t.grid_w, t.center - Vector2.ONE * t.world_size * 0.5, 0.5)


static func _ohne_graben(t: Terrain) -> void:
	## Der Geländeshader senkt den Boden unter Kartenwasser um 2,4 m. Seine Maske ist gröber als die Fassung, ringsum entstünde ein
	## Graben im Rasen. Unter dem Becken liegt der Boden schon durch SENKEN tief genug
	var alt := "float wmask = textureLod(splat1, huv, 0.0).a;"
	var mat := t.material
	if not mat.shader.code.contains(alt):
		push_warning("Pillnitz: Wassermaske im Geländeshader nicht gefunden")
		return
	var sh := WERKSTOFF_VORRAT.eigener(mat.shader.code.replace(alt, alt + "\n\t\tif (distance(wp.xz, vec2(%.2f, %.2f)) < 18.0) { wmask = 0.0; }" % [BECKEN_PI.x, BECKEN_PI.y]))
	var werte := {}
	for u in RenderUtil.uniformnamen(mat.shader.code):         # nicht get_shader_uniform_list(): Die Abfrage wartet im Kachelfaden auf den Hauptfaden
		werte[u] = mat.get_shader_parameter(u)
	mat.shader = sh
	for k in werte:
		if werte[k] != null:
			mat.set_shader_parameter(k, werte[k])


static func _umriss(f: Dictionary) -> Rect2:
	var tf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(f["yaw"]))), Vector3(float(f["x"]), 0.0, float(f["z"])))
	var r := Rect2()
	for i in (f["poly"] as Array).size():
		var p := tf * Vector3(f["poly"][i][0], 0.0, f["poly"][i][1])
		r = Rect2(p.x, p.z, 0.0, 0.0) if i == 0 else r.expand(Vector2(p.x, p.z))
	return r


static func _absenken(h: PackedFloat32Array, w: int, d: int, ecke: Vector2, o: float) -> PackedFloat32Array:
	## Raster mit w x d Punkten unter die SENKEN drücken; o = Lage des Punkts in der Zelle
	for f: Dictionary in SENKEN:
		var bb := _umriss(f)
		var x0 := maxi(0, floori(bb.position.x - ecke.x))
		var x1 := mini(w, ceili(bb.end.x - ecke.x) + 1)
		var z0 := maxi(0, floori(bb.position.y - ecke.y))
		var z1 := mini(d, ceili(bb.end.y - ecke.y) + 1)
		if x0 >= x1 or z0 >= z1:
			continue
		var poly := PackedVector2Array()
		for q in f["poly"]:
			poly.append(Vector2(q[0], q[1]))
		var profil: Array = f["profil"]
		var c := cos(deg_to_rad(float(f["yaw"])))
		var s := sin(deg_to_rad(float(f["yaw"])))
		for z in range(z0, z1):
			for x in range(x0, x1):
				var dx := ecke.x + x + o - float(f["x"])
				var dz := ecke.y + z + o - float(f["z"])
				var p := Vector2(c * dx - s * dz, s * dx + c * dz)
				if Geometry2D.is_point_in_polygon(p, poly):
					var y := float(profil[0][1])
					for i in profil.size() - 1:
						if p.y >= float(profil[i][0]):
							y = lerpf(float(profil[i][1]), float(profil[i + 1][1]), clampf((p.y - float(profil[i][0])) / (float(profil[i + 1][0]) - float(profil[i][0])), 0.0, 1.0))
					h[z * w + x] = minf(h[z * w + x], y)
	return h


func _enter_tree() -> void:
	boden_formen()


func boden_formen() -> void:
	# Die Kollisionsfelder entstehen erst in Terrain.set_roads aus dem alten Raster und hängen dann unter dem Gelände.
	# Ruft der Kachelfaden am Ende des Baus auf (tile.gd)
	if _boden == null or _geformt:
		return
	_geformt = true
	for n in _boden.get_children():
		var bd := n as StaticBody3D
		if bd == null or not String(bd.name).begins_with("TerrainBody_"):
			continue
		var sh := (bd.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
		var ecke := Vector2(bd.position.x, bd.position.z) - Vector2.ONE * float(sh.map_width - 1) * 0.5
		var platz := Rect2(ecke, Vector2.ONE * float(sh.map_width - 1)).grow(2.0)
		if SENKEN.any(func(f) -> bool: return platz.intersects(_umriss(f), true)):
			sh.map_data = _absenken(sh.map_data, sh.map_width, sh.map_depth, ecke, 0.0)


static func _ufershader(stein: Shader) -> Shader:
	## Mauer, Pfeiler und Austritt an der Elbe: bis einen halben Meter über dem Wasserspiegel (-5,07) dunkel, grün und feucht
	var alt := "	ALBEDO = "
	var i := stein.code.rfind(alt)
	if i < 0:
		push_warning("Pillnitz: Farbausgabe im Steinshader nicht gefunden")
		return stein
	var ende := stein.code.find("\n", i) + 1
	var sh := Shader.new()
	sh.code = stein.code.insert(ende, """	{
		float rand = texture(noise_tex, vec2(wpos.x + wpos.z, wpos.y * 0.3) * 0.11).r * 0.55 + texture(noise_tex, vec2(wpos.x - wpos.z, wpos.y) * 0.9).r * 0.25;
		float alge = 1.0 - smoothstep(-4.98, -4.72, wpos.y - rand * 0.55 + 0.12);
		ALBEDO = mix(ALBEDO, vec3(0.030, 0.037, 0.019), alge * 0.82);
	}
""")
	return sh


static func _eigene(noise: Texture2D) -> void:
	_lock.lock()
	if not _mats.has("PiOrange"):
		var stein: Shader = load("res://shaders/landmark_stone.gdshader")
		var ufer := _ufershader(stein)
		for nm: String in FLAECHEN:
			var w: Array = FLAECHEN[nm]
			var m := ShaderMaterial.new()
			m.shader = ufer if nm in ["PiMauer", "PiStufen"] else stein
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(w[i][0], w[i][1], w[i][2]))
			for k: String in w[3]:
				var v = w[3][k]
				m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
			_mats[nm] = m
		var bogen: Texture2D = load(BILDER + "chinoiserie.png")
		for nm: String in MALEREI:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/pillnitz_malerei.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("bogen_tex", bogen)
			for i in 4:
				var v: Array = MALEREI[nm][i]
				m.set_shader_parameter(["c_grund", "c_figur", "c_licht", "c_boden"][i], Vector3(v[0], v[1], v[2]))
			_mats[nm] = m
		for w: String in ["PiTeich", "PiFontaene"]:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/pillnitz_%s.gdshader" % w.substr(2).to_lower())
			m.set_shader_parameter("noise_tex", noise)
			_mats[w] = m
		for nm: String in ["PiGitter", "PiGitterGrau"]:
			var gitter := ShaderMaterial.new()
			gitter.shader = load("res://shaders/pillnitz_gitter.gdshader")
			gitter.set_shader_parameter("muster_tex", load(BILDER + "gitter.png"))
			gitter.set_shader_parameter("vergoldet", 1.0 if nm == "PiGitter" else 0.0)      # Flügelbauten: gleiche Schwünge ohne Gold
			_mats[nm] = gitter
		for nm: String in EIGEN_GLATT:
			var g: Array = EIGEN_GLATT[nm]
			var s := StandardMaterial3D.new()
			s.albedo_color = (g[0] as Color).linear_to_srgb()
			s.roughness = g[1]
			s.metallic = g[2]
			if (g[0] as Color).a < 1.0:
				s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				s.cull_mode = BaseMaterial3D.CULL_DISABLED
			elif nm.begins_with("PiBlatt"):
				s.cull_mode = BaseMaterial3D.CULL_DISABLED
			_mats[nm] = s
		_stand = -1.0
	_lock.unlock()


func _process(_d: float) -> void:
	# Die gemeinsamen Werkstoffe versorgt das Modul der Altstadt, das in jeder Kachel mitläuft; hier nur die eigenen
	var flut := maxf(Landmarks._night_last, 0.0)
	if is_equal_approx(flut, _stand):
		return
	if not _lock.try_lock():      # nie warten: Ein Kachelfaden hält die Sperre beim Laden und braucht dafür den Hauptfaden. Dann eben im nächsten Bild
		return
	_stand = flut
	for liste: Array in [FLAECHEN.keys(), MALEREI.keys(), ["PiFontaene"]]:
		for nm: String in liste:
			if _mats.has(nm):
				(_mats[nm] as ShaderMaterial).set_shader_parameter("flut", flut)
	_lock.unlock()
