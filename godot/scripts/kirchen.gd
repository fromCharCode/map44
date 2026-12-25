class_name Kirchen
extends Altstadt
## Modellierte Kirchen und Rathäuser der Stadtteile (tools/blender/kirchen/), an denen man jeden Stadtteil erkennt. Einbau, Bündelung und
## Schattenkörper erbt das Modul von altstadt.gd, hier stehen Liste, eigene Werkstoffe und eine vierte Stufe für den Blick aus der Ferne.
##
## Aufruf: eine Zeile in tile.gd vor dem Gebäudebau, wie bei Altstadt und Neustadt.

const ORDNER := "res://assets/models/kirchen/"
# Abstand eines Betrachters am Boden von der nächsten Wand, ab dem die gröbere Stufe steht. _grenze rechnet ihn je Bau auf die Hüllenmitte um
const FERN_AB := 80.0               # grob_0 statt der Einzelteile
const FLACH_AB := 260.0             # weit_0
const UMRISS_AB := 600.0            # umriss_0 mit unter 1500 Dreiecken, sichtbar bis Altstadt.WEITE

# y = Boden an der Kirche; licht: Anteil heller Räume (nur für Werkstoff GlasHaus)
const BAUTEN := [
	{"file": "strehlen.glb", "x": 2410.819, "y": 15.76, "z": 2613.355, "yaw": 12.692, "name": "ChristuskircheStrehlen", "gids": ["DESNATPU1000Ilku"], "licht": 0.0},
	{"file": "petri.glb", "x": 477.084, "y": 0.59, "z": -2504.774, "yaw": 26.509, "name": "StPetriKirche", "gids": ["DESNATPU1000Eesd"], "licht": 0.0},
	{"file": "blasewitz.glb", "x": 5376.043, "y": 1.79, "z": 307.221, "yaw": 40.99, "name": "HeiligGeistKircheBlasewitz", "gids": ["DESNATPU1000C9VE"], "licht": 0.0},
	{"file": "briesnitz.glb", "x": -4008.063, "y": 21.0, "z": -2003.578, "yaw": 16.723, "name": "KircheBriesnitz", "gids": ["DESNATPU1000Bv9p"], "licht": 0.0},
	{"file": "loschwitz.glb", "x": 6104.399, "y": 5.11, "z": -194.096, "yaw": -44.452, "name": "LoschwitzerKirche", "gids": ["DESNATPU1000FhOY"], "licht": 0.0},
	{"file": "cotta.glb", "x": -2952.035, "y": 2.72, "z": -698.284, "yaw": -37.85, "name": "RathausCotta", "gids": ["DESNATPU1000HuYb"], "licht": 0.0},
	{"file": "martin.glb", "x": 1899.905, "y": 3.0, "z": -1495.950, "yaw": -22.482, "name": "MartinLutherKirche", "gids": ["DESNATPU1000GBez"], "licht": 0.0},
	{"file": "plauenrh.glb", "x": -1650.681, "y": 29.11, "z": 2353.758, "yaw": -20.45, "name": "RathausPlauen", "gids": ["DESNATPU1000GfPZ"], "licht": 0.0},
	{"file": "auferstehung.glb", "x": -1839.733, "y": 29.67, "z": 2353.201, "yaw": -0.348, "name": "AuferstehungskirchePlauen", "gids": ["DESNATPU1000EzBy"], "licht": 0.0},
	{"file": "garnison.glb", "x": 2099.415, "y": 22.39, "z": -2646.032, "yaw": -28.795, "name": "Garnisonkirche", "gids": ["DESNATPU1000HpTL"], "licht": 0.0},
	{"file": "striesen.glb", "x": 4800.879, "y": 1.10, "z": 976.742, "yaw": -29.639, "name": "VersoehnungskircheStriesen", "gids": ["DESNATPU1000C2Bc"], "licht": 0.0},
	{"file": "herzjesu.glb", "x": 3156.283, "y": 1.75, "z": 551.289, "yaw": -19.841, "name": "HerzJesuKirche", "gids": ["DESNATPU1000Boo0"], "licht": 0.0},
	{"file": "leuben.glb", "x": 6627.584, "y": 3.69, "z": 4492.975, "yaw": -29.342, "name": "HimmelfahrtskircheLeuben", "gids": ["DESNATPU1000DqZI"], "licht": 0.0},
	{"file": "markus.glb", "x": -478.034, "y": 0.26, "z": -3027.436, "yaw": -5.189, "name": "MarkuskirchePieschen", "gids": ["DESNATPU1000GxST"], "licht": 0.0},
]

# Verwitternde Oberflächen wie Altstadt.WETTER: Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const FLAECHEN := {
	# Christuskirche Strehlen: Sandstein von Ocker bis fast Schwarz, die Mörtelfugen stehen hell davor
	"SteinStrehlen": [[0.50, 0.400, 0.255], [0.205, 0.158, 0.106], [0.030, 0.028, 0.026], {"quader": [0.95, 0.43], "fuge": 0.008, "fugen_hell": 1.0, "fugen_farbe": Vector3(0.37, 0.330, 0.262), "jung": -0.05, "ton": 0.11, "streu": 0.13, "neu": 0.02, "alt": 0.04, "wolken": 0.25, "fahnen": 0.10, "schar": 0.5, "rau": 0.92}],
	"StufenSand": [[0.40, 0.330, 0.230], [0.250, 0.205, 0.145], [0.095, 0.082, 0.066], {"quader": [1.6, 5.0], "fuge": 0.004, "ton": 0.15, "neu": 0.0}],
	# Kupfer nach Fotos, bezogen auf das weiße Zifferblatt: Turmkreuze leuchtend grün, Rinnen und Abdeckungen graugrün mit dunklen Läufen
	"Gruenspan": [[0.30, 0.620, 0.520], [0.205, 0.455, 0.375], [0.070, 0.145, 0.120], {"fuge": 0.0, "korn": 0.12, "rau": 0.66, "metall": 0.05, "neu": 0.0, "ton": 0.0, "wolken": 0.6}],
	"KupferRinne": [[0.235, 0.315, 0.270], [0.150, 0.215, 0.180], [0.040, 0.056, 0.048], {"fuge": 0.0, "korn": 0.20, "rau": 0.68, "metall": 0.05, "neu": 0.0, "ton": 0.0}],
	# neue Biberschwanzdeckung: Ziegelrot mit Orangeanteil, Reihen von 15,5 cm mit Schattenkante
	"BiberKirche": [[0.46, 0.134, 0.054], [0.345, 0.094, 0.040], [0.150, 0.056, 0.034], {"quader": [0.18, 0.155], "fuge": 0.009, "bosse": 0.012, "jung": 0.16, "ton": 0.20, "streu": 0.10, "neu": 0.0, "wolken": 0.55, "fahnen": 0.12, "rau": 0.86}],
	# Goldmosaik der Christusnische, Steinchen von rund zwei Zentimetern
	"Mosaik": [[0.72, 0.500, 0.170], [0.500, 0.325, 0.095], [0.170, 0.110, 0.040], {"quader": [0.022, 0.022], "fuge": 0.0012, "korn": 0.1, "ton": 0.4, "streu": 0.35, "schar": 0.0, "rau": 0.42, "metall": 0.45, "neu": 0.0}],
	# St. Petri, Backsteinfarbe an fünf Fotos gegen das Zifferblatt derselben Turmseite gemessen: orangeroter Backstein im Reichsformat mit hellen Fugen, Formsteine ohne Fugenbild, gelbgrauer Sandstein, Sockel aus Bruchstein
	"ZiegelPetri": [[0.660, 0.262, 0.115], [0.520, 0.195, 0.085], [0.210, 0.088, 0.050], {"quader": [0.25, 0.077], "fuge": 0.005, "fugen_hell": 0.8, "fugen_farbe": Vector3(0.52, 0.390, 0.270), "bosse": 0.003, "jung": 0.10, "ton": 0.16, "streu": 0.10, "neu": 0.0, "wolken": 0.45, "fahnen": 0.12, "rau": 0.9}],
	"FormPetri": [[0.580, 0.205, 0.090], [0.460, 0.155, 0.068], [0.190, 0.078, 0.045], {"fuge": 0.0, "korn": 0.10, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.5, "fahnen": 0.12, "rau": 0.88}],
	"SandPetri": [[0.560, 0.470, 0.315], [0.350, 0.285, 0.190], [0.075, 0.066, 0.054], {"quader": [1.3, 0.62], "fuge": 0.003, "jung": 0.10, "ton": 0.12, "neu": 0.0, "wolken": 0.7, "rau": 0.92}],
	"BruchPetri": [[0.360, 0.255, 0.205], [0.225, 0.155, 0.130], [0.095, 0.074, 0.065], {"quader": [0.62, 0.36], "fuge": 0.014, "fugen_hell": 0.5, "fugen_farbe": Vector3(0.34, 0.300, 0.240), "bosse": 0.030, "jung": 0.10, "ton": 0.34, "streu": 0.22, "neu": 0.0, "wolken": 0.5, "rau": 0.94}],
	# Heilig-Geist-Kirche Blasewitz: roter Klinker mit hellen Fugen, gelbbraune Sandsteinquader, bemooste dunkle Wasserschläge, glatter Putz der vermauerten Rosen
	"ZiegelBlasewitz": [[0.600, 0.225, 0.110], [0.460, 0.165, 0.082], [0.185, 0.078, 0.050], {"quader": [0.25, 0.077], "fuge": 0.006, "fugen_hell": 0.8, "fugen_farbe": Vector3(0.46, 0.360, 0.270), "bosse": 0.003, "jung": 0.10, "ton": 0.20, "streu": 0.12, "neu": 0.0, "wolken": 0.45, "fahnen": 0.12, "rau": 0.9}],
	"BossenBlasewitz": [[0.640, 0.450, 0.238], [0.425, 0.295, 0.160], [0.080, 0.068, 0.054], {"quader": [0.56, 0.29], "fuge": 0.006, "fugen_hell": 0.3, "fugen_farbe": Vector3(0.36, 0.300, 0.210), "bosse": 0.010, "jung": 0.10, "ton": 0.15, "streu": 0.13, "neu": 0.0, "wolken": 0.7, "rau": 0.94}],
	"MoosSand": [[0.360, 0.335, 0.205], [0.185, 0.205, 0.085], [0.052, 0.060, 0.038], {"quader": [1.2, 5.0], "fuge": 0.004, "jung": 0.10, "ton": 0.14, "streu": 0.12, "neu": 0.0, "wolken": 0.9, "rau": 0.96}],
	"PutzRose": [[0.470, 0.420, 0.335], [0.360, 0.315, 0.245], [0.160, 0.140, 0.112], {"fuge": 0.0, "korn": 0.06, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.5, "fahnen": 0.10, "rau": 0.95}],
	# Kirche Briesnitz: heller Pläner in flachen, unregelmäßigen Lagen, Werksteine aus Sandstein, an Turm und Traufe schwarz verwittert
	"BruchBriesnitz": [[0.580, 0.495, 0.365], [0.300, 0.246, 0.175], [0.050, 0.042, 0.036], {"quader": [0.36, 0.125], "fuge": 0.014, "fugen_hell": 0.8, "fugen_farbe": Vector3(0.50, 0.435, 0.340), "bosse": 0.015, "jung": 0.10, "ton": 0.54, "streu": 0.30, "neu": 0.0, "wolken": 0.5, "fahnen": 0.15, "unruhe": 0.055, "rau": 0.95}],
	"SandBriesnitz": [[0.540, 0.440, 0.315], [0.200, 0.162, 0.119], [0.034, 0.030, 0.027], {"quader": [0.75, 0.42], "fuge": 0.005, "jung": 0.10, "ton": 0.26, "streu": 0.16, "neu": 0.0, "wolken": 0.8, "fahnen": 0.16, "rau": 0.93}],
	# Loschwitzer Kirche: altrosa Putz, gebrochen weiße Gliederung, graugelber Sandstein des Portals, braunes Holzwerk am Dachreiter
	"BiberLoschwitz": [[0.425, 0.120, 0.072], [0.320, 0.085, 0.053], [0.142, 0.055, 0.041], {"quader": [0.18, 0.155], "fuge": 0.009, "bosse": 0.012, "jung": 0.16, "ton": 0.20, "streu": 0.10, "neu": 0.0, "wolken": 0.55, "fahnen": 0.06, "rau": 0.86}],
	"PutzLoschwitz": [[0.650, 0.315, 0.235], [0.545, 0.243, 0.178], [0.265, 0.120, 0.090], {"fuge": 0.0, "korn": 0.35, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.9, "fahnen": 0.04, "rau": 0.94}],
	"WeissLoschwitz": [[0.780, 0.755, 0.690], [0.680, 0.650, 0.585], [0.330, 0.312, 0.275], {"fuge": 0.0, "korn": 0.25, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.5, "fahnen": 0.10, "rau": 0.92}],
	"SandLoschwitz": [[0.700, 0.640, 0.515], [0.590, 0.528, 0.412], [0.105, 0.096, 0.080], {"quader": [0.80, 0.42], "fuge": 0.005, "jung": 0.18, "ton": 0.14, "neu": 0.0, "wolken": 0.9, "fahnen": 0.18, "rau": 0.92}],
	"TurmBraun": [[0.150, 0.098, 0.072], [0.098, 0.064, 0.049], [0.045, 0.033, 0.028], {"fuge": 0.0, "korn": 0.25, "rau": 0.7, "neu": 0.0, "ton": 0.0}],
	# Rathaus Cotta: ockerfarbener Putz, graugelber Sandstein, dunkel gewordenes Kupfer von 2010
	"BiberCotta": [[0.375, 0.118, 0.060], [0.275, 0.083, 0.045], [0.120, 0.050, 0.035], {"quader": [0.18, 0.155], "fuge": 0.009, "bosse": 0.012, "jung": 0.16, "ton": 0.20, "streu": 0.10, "neu": 0.0, "wolken": 0.55, "fahnen": 0.10, "rau": 0.88}],
	"PutzCotta": [[0.640, 0.515, 0.385], [0.515, 0.405, 0.298], [0.220, 0.175, 0.130], {"fuge": 0.0, "korn": 0.35, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.45, "fahnen": 0.08, "rau": 0.94}],
	"SandCotta": [[0.610, 0.548, 0.450], [0.385, 0.340, 0.276], [0.078, 0.070, 0.062], {"quader": [0.95, 0.42], "fuge": 0.006, "jung": 0.10, "ton": 0.12, "streu": 0.10, "neu": 0.0, "wolken": 0.65, "fahnen": 0.16, "rau": 0.93}],
	"KupferCotta": [[0.088, 0.068, 0.057], [0.057, 0.046, 0.041], [0.032, 0.028, 0.027], {"fuge": 0.0, "falz": 0.0, "korn": 0.12, "rau": 0.48, "metall": 0.30, "neu": 0.0}],
	# Martin-Luther-Kirche: rötlich brauner Sandstein in flachen Quadern mit hellen Fugen, an Turm und Schrägen schwarz
	"SandMartin": [[0.600, 0.455, 0.290], [0.250, 0.180, 0.115], [0.036, 0.032, 0.029], {"quader": [0.80, 0.32], "fuge": 0.007, "fugen_hell": 0.45, "fugen_farbe": Vector3(0.40, 0.330, 0.255), "bosse": 0.006, "jung": 0.10, "ton": 0.24, "streu": 0.18, "neu": 0.0, "wolken": 0.8, "fahnen": 0.16, "rau": 0.93}],
	# Rathaus Plauen: hell graurosa Putz, ockerbrauner Sandstein (Giebel und Turmaufsatz geschwärzt), Bruchsteinsockel, glasierte dunkelrote Biberschwänze (Farbe gegen den Putz derselben Fotos gemessen), grünschwarzes Blech
	"PutzPlauen": [[0.690, 0.600, 0.520], [0.560, 0.480, 0.410], [0.260, 0.220, 0.185], {"fuge": 0.0, "korn": 0.35, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.45, "fahnen": 0.10, "rau": 0.94}],
	"SandPlauen": [[0.560, 0.440, 0.285], [0.345, 0.265, 0.172], [0.055, 0.046, 0.038], {"quader": [0.95, 0.42], "fuge": 0.005, "jung": 0.10, "ton": 0.16, "streu": 0.12, "neu": 0.0, "wolken": 0.75, "fahnen": 0.16, "rau": 0.93}],
	"BruchPlauen": [[0.360, 0.285, 0.215], [0.215, 0.168, 0.130], [0.070, 0.058, 0.050], {"quader": [0.52, 0.27], "fuge": 0.014, "fugen_hell": 0.5, "fugen_farbe": Vector3(0.30, 0.245, 0.185), "bosse": 0.030, "jung": 0.10, "ton": 0.26, "streu": 0.18, "neu": 0.0, "wolken": 0.7, "rau": 0.95}],
	"BiberPlauen": [[0.262, 0.066, 0.050], [0.188, 0.047, 0.039], [0.084, 0.035, 0.033], {"quader": [0.18, 0.155], "fuge": 0.009, "bosse": 0.012, "jung": 0.16, "ton": 0.20, "streu": 0.10, "neu": 0.0, "wolken": 0.55, "fahnen": 0.10, "rau": 0.80}],
	"BlechPlauen": [[0.092, 0.100, 0.092], [0.058, 0.064, 0.060], [0.028, 0.030, 0.030], {"fuge": 0.0, "falz": 0.0, "korn": 0.12, "rau": 0.50, "metall": 0.25, "neu": 0.0}],
	# Auferstehungskirche Plauen: heller Ockerputz, neue ziegelrote Biberschwänze, dunkelroter Anstrich an Helmumgang und Dachreiter (Farben auf den Fotos gegen den besonnten Putz gemessen)
	"PutzAuferstehung": [[0.670, 0.590, 0.430], [0.530, 0.455, 0.325], [0.215, 0.180, 0.135], {"fuge": 0.0, "korn": 0.40, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.65, "fahnen": 0.12, "rau": 0.95}],
	"PutzAltPlauen": [[0.420, 0.362, 0.232], [0.345, 0.294, 0.186], [0.170, 0.145, 0.102], {"fuge": 0.0, "korn": 0.55, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.60, "fahnen": 0.16, "rau": 0.95}],
	"ZinkPlauen": [[0.225, 0.240, 0.262], [0.152, 0.164, 0.182], [0.070, 0.076, 0.086], {"fuge": 0.0, "falz": 0.62, "korn": 0.12, "neu": 0.0, "ton": 0.0, "wolken": 0.80, "rau": 0.5, "metall": 0.20}],
	"BiberAuferstehung": [[0.460, 0.122, 0.060], [0.370, 0.092, 0.048], [0.165, 0.058, 0.040], {"quader": [0.18, 0.155], "fuge": 0.009, "bosse": 0.012, "jung": 0.16, "ton": 0.20, "streu": 0.10, "neu": 0.0, "wolken": 0.55, "fahnen": 0.08, "rau": 0.84}],
	"RotPlauen": [[0.330, 0.078, 0.055], [0.235, 0.055, 0.042], [0.095, 0.036, 0.032], {"fuge": 0.0, "korn": 0.20, "rau": 0.62, "neu": 0.0, "ton": 0.0}],
	# Garnisonkirche: gelber bis brauner Sandstein, am Hauptturm rußschwarze Bossenquader mit hell verfugten Fugen (Farben gegen das Zifferblatt derselben Fotos gemessen), rötliche Säulen, dunkles Blech
	"SandGarnison": [[0.600, 0.408, 0.185], [0.400, 0.265, 0.124], [0.060, 0.047, 0.035], {"quader": [0.66, 0.31], "fuge": 0.006, "fugen_hell": 0.25, "fugen_farbe": Vector3(0.36, 0.290, 0.200), "bosse": 0.006, "jung": 0.10, "ton": 0.20, "streu": 0.15, "neu": 0.0, "wolken": 0.75, "fahnen": 0.16, "rau": 0.93}],
	"TurmGarnison": [[0.330, 0.255, 0.160], [0.150, 0.118, 0.080], [0.036, 0.033, 0.031], {"quader": [0.60, 0.31], "fuge": 0.013, "fugen_hell": 1.0, "fugen_farbe": Vector3(0.40, 0.360, 0.285), "bosse": 0.022, "jung": 0.10, "ton": 0.22, "streu": 0.18, "neu": 0.0, "wolken": 0.6, "fahnen": 0.10, "rau": 0.94}],
	"BiberGarnison": [[0.465, 0.134, 0.060], [0.360, 0.098, 0.047], [0.165, 0.060, 0.040], {"quader": [0.18, 0.155], "fuge": 0.009, "bosse": 0.012, "jung": 0.16, "ton": 0.20, "streu": 0.10, "neu": 0.0, "wolken": 0.55, "fahnen": 0.08, "rau": 0.84}],
	"SaeuleGarnison": [[0.360, 0.150, 0.108], [0.245, 0.102, 0.076], [0.100, 0.052, 0.044], {"fuge": 0.0, "korn": 0.22, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.6, "fahnen": 0.10, "rau": 0.80}],
	"DachreiterGarnison": [[0.098, 0.094, 0.092], [0.058, 0.057, 0.059], [0.028, 0.029, 0.031], {"fuge": 0.0, "falz": 0.0, "korn": 0.16, "rau": 0.52, "metall": 0.20, "neu": 0.0}],
	"BlechGarnison": [[0.115, 0.112, 0.106], [0.066, 0.065, 0.063], [0.030, 0.030, 0.031], {"fuge": 0.0, "falz": 0.0, "korn": 0.14, "rau": 0.55, "metall": 0.20, "neu": 0.0}],
	# Versöhnungskirche Striesen: brauner bis schwarzer Elbsandstein in groben Schichten mit hellen Fugen, verwitterte und erneuerte Biberschwänze, braune Hohlziegel (Farben gegen das Zifferblatt derselben Fotos gemessen)
	"SandStriesen": [[0.410, 0.322, 0.248], [0.236, 0.184, 0.140], [0.055, 0.046, 0.040], {"quader": [0.84, 0.42], "fuge": 0.016, "fugen_hell": 1.0, "fugen_farbe": Vector3(0.50, 0.440, 0.360), "bosse": 0.014, "jung": 0.10, "ton": 0.20, "streu": 0.26, "neu": 0.0, "wolken": 0.7, "fahnen": 0.12, "rau": 0.94}],
	"BiberStriesen": [[0.430, 0.145, 0.060], [0.290, 0.118, 0.068], [0.115, 0.066, 0.048], {"quader": [0.18, 0.155], "fuge": 0.009, "bosse": 0.012, "jung": 0.16, "ton": 0.20, "streu": 0.12, "neu": 0.0, "wolken": 0.65, "fahnen": 0.08, "rau": 0.86}],
	"HohlStriesen": [[0.300, 0.190, 0.140], [0.200, 0.128, 0.098], [0.085, 0.060, 0.050], {"quader": [0.21, 0.34], "fuge": 0.016, "bosse": 0.035, "jung": 0.16, "ton": 0.15, "streu": 0.14, "neu": 0.0, "wolken": 0.55, "fahnen": 0.06, "rau": 0.88}],
	"ZiegelStriesen": [[0.470, 0.275, 0.130], [0.340, 0.195, 0.095], [0.130, 0.080, 0.050], {"quader": [0.25, 0.077], "fuge": 0.005, "fugen_hell": 0.6, "fugen_farbe": Vector3(0.42, 0.340, 0.240), "bosse": 0.003, "jung": 0.10, "ton": 0.18, "streu": 0.14, "neu": 0.0, "wolken": 0.45, "fahnen": 0.12, "rau": 0.9}],
	"BlechStriesen": [[0.400, 0.415, 0.410], [0.310, 0.325, 0.320], [0.160, 0.168, 0.165], {"fuge": 0.0, "falz": 0.60, "korn": 0.12, "neu": 0.0, "ton": 0.0, "wolken": 0.60, "rau": 0.5, "metall": 0.20}],
	"LadenBraun": [[0.105, 0.070, 0.048], [0.062, 0.043, 0.031], [0.026, 0.020, 0.016], {"fuge": 0.0, "korn": 0.25, "rau": 0.7, "neu": 0.0, "ton": 0.0}],
	"TuerGruen": [[0.165, 0.190, 0.160], [0.098, 0.112, 0.096], [0.046, 0.050, 0.045], {"fuge": 0.0, "korn": 0.12, "rau": 0.55, "metall": 0.25, "neu": 0.0, "ton": 0.0}],
	"TuerBraun": [[0.130, 0.078, 0.050], [0.078, 0.047, 0.032], [0.034, 0.023, 0.018], {"fuge": 0.0, "korn": 0.25, "rau": 0.55, "neu": 0.0, "ton": 0.0}],
	"TuerLeuben": [[0.330, 0.150, 0.052], [0.240, 0.105, 0.038], [0.110, 0.052, 0.022], {"fuge": 0.0, "korn": 0.25, "rau": 0.55, "neu": 0.0, "ton": 0.0}],
	# Herz-Jesu-Kirche Johannstadt: brauner Sandstein mit hellen Mörtelfugen, Schieferdeckung, dunkles neues Kupfer am Helm, schwarzgrün gefleckte Patina an Türmchen und Trommel
	"SandHerzJesu": [[0.460, 0.332, 0.196], [0.262, 0.184, 0.112], [0.060, 0.047, 0.036], {"quader": [0.82, 0.36], "fuge": 0.012, "fugen_hell": 1.0, "fugen_farbe": Vector3(0.48, 0.420, 0.330), "bosse": 0.006, "jung": 0.10, "ton": 0.22, "streu": 0.24, "neu": 0.0, "wolken": 0.7, "fahnen": 0.12, "rau": 0.94}],
	"SchieferHerzJesu": [[0.122, 0.125, 0.132], [0.074, 0.076, 0.081], [0.035, 0.036, 0.039], {"quader": [0.30, 0.19], "fuge": 0.006, "bosse": 0.008, "jung": 0.10, "ton": 0.20, "streu": 0.12, "neu": 0.0, "wolken": 0.5, "fahnen": 0.06, "rau": 0.66}],
	"KupferHerzJesu": [[0.120, 0.082, 0.062], [0.078, 0.056, 0.046], [0.038, 0.032, 0.030], {"fuge": 0.0, "falz": 0.62, "korn": 0.12, "neu": 0.0, "ton": 0.0, "wolken": 0.55, "rau": 0.48, "metall": 0.30}],
	"PatinaHerzJesu": [[0.200, 0.345, 0.225], [0.052, 0.078, 0.058], [0.022, 0.028, 0.024], {"fuge": 0.0, "falz": 0.62, "korn": 0.18, "jung": 0.10, "neu": 0.0, "ton": 0.0, "wolken": 1.0, "fahnen": 0.30, "rau": 0.68, "metall": 0.05}],
	# Himmelfahrtskirche Leuben: brauner bis schwarzer Sandstein mit hellen Fugen, helle Fensterrahmen; Schiefer wie Herz Jesu
	"SandLeuben": [[0.420, 0.325, 0.235], [0.152, 0.111, 0.081], [0.040, 0.034, 0.030], {"quader": [0.52, 0.225], "fuge": 0.009, "fugen_hell": 1.0, "fugen_farbe": Vector3(0.44, 0.395, 0.325), "bosse": 0.006, "jung": 0.10, "ton": 0.22, "streu": 0.34, "neu": 0.0, "wolken": 0.75, "fahnen": 0.14, "rau": 0.94}],
	# Markuskirche Pieschen: rotbrauner Verblender mit dunklen Fugen, Sandstein teils schwarz, teils erneuert
	"ZiegelMarkus": [[0.560, 0.245, 0.125], [0.440, 0.185, 0.092], [0.180, 0.075, 0.045], {"quader": [0.25, 0.077], "fuge": 0.005, "fugen_hell": 0.35, "fugen_farbe": Vector3(0.300, 0.235, 0.180), "bosse": 0.003, "jung": 0.10, "ton": 0.18, "streu": 0.12, "neu": 0.0, "wolken": 0.45, "fahnen": 0.14, "rau": 0.9}],
	"RollMarkus": [[0.530, 0.215, 0.108], [0.410, 0.162, 0.080], [0.165, 0.068, 0.041], {"quader": [0.077, 0.125], "fuge": 0.005, "fugen_hell": 0.35, "fugen_farbe": Vector3(0.300, 0.235, 0.180), "bosse": 0.003, "jung": 0.10, "ton": 0.16, "streu": 0.12, "neu": 0.0, "wolken": 0.45, "fahnen": 0.10, "rau": 0.9}],
	"FormMarkus": [[0.530, 0.220, 0.110], [0.410, 0.165, 0.082], [0.165, 0.068, 0.041], {"fuge": 0.0, "korn": 0.10, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.5, "fahnen": 0.12, "rau": 0.88}],
	"SandMarkus": [[0.560, 0.490, 0.360], [0.330, 0.285, 0.215], [0.040, 0.037, 0.034], {"quader": [0.95, 0.38], "fuge": 0.006, "fugen_hell": 0.45, "fugen_farbe": Vector3(0.360, 0.320, 0.255), "bosse": 0.006, "jung": 0.10, "ton": 0.22, "streu": 0.18, "neu": 0.0, "wolken": 0.8, "fahnen": 0.18, "rau": 0.93}],
}

# Einfache Werkstoffe: [Farbe linear, Rauheit, Metall]
const EINFACH := {
	"GlasKirche": [Color(0.016, 0.019, 0.024), 0.16, 0.0],      # Bleiglas, von außen dunkel
	"GlasMilch": [Color(0.125, 0.150, 0.165), 0.20, 0.0],       # Schutzverglasung der Konchen, graublau
	"GlasPetri": [Color(0.215, 0.245, 0.265), 0.24, 0.0],       # Kirchenfenster von St. Petri, von außen hell graublau
	"TuerDunkel": [Color(0.013, 0.014, 0.018), 0.45, 0.0],
	"GlasStriesen": [Color(0.250, 0.290, 0.350), 0.24, 0.0],   # helle Verglasung der Rundfenster der Versöhnungskirche, nur als Farbeindruck
	"GlasBlasewitz": [Color(0.095, 0.108, 0.124), 0.20, 0.0],  # Bleiverglasung der Heilig-Geist-Kirche Blasewitz, dunkelgrau
	"RinneHerzJesu": [Color(0.060, 0.040, 0.032), 0.50, 0.20],  # dunkelbraune Rinnen und Fallrohre der Herz-Jesu-Kirche
	"RahmenPlauen": [Color(0.075, 0.036, 0.030), 0.45, 0.0],    # rotbraune Fensterrahmen am Rathaus Plauen
	"GlasChorPlauen": [Color(0.022, 0.044, 0.048), 0.18, 0.0],  # Glasbilder im Chor der Auferstehungskirche, nur als dunkel blaugrüner Eindruck
	"GranitHell": [Color(0.40, 0.395, 0.38), 0.82, 0.0],
	"NischeBlau": [Color(0.008, 0.012, 0.025), 0.60, 0.0],      # Rückwand der Ostnische von St. Petri
	"Zifferblatt": [Color(0.74, 0.74, 0.70), 0.45, 0.0],
	"MosaikMarkusRing": [Color(0.42, 0.52, 0.60), 0.55, 0.0],   # Christusmosaik am Portal der Markuskirche, nur als Farbeindruck
	"MosaikMarkusBlau": [Color(0.05, 0.17, 0.45), 0.55, 0.0],
	"MosaikMarkusHaut": [Color(0.62, 0.36, 0.22), 0.55, 0.0],
}

const FERN := "@fern"                # Zusatz am Namen: derselbe Werkstoff ohne Muster für die Umrissstufe

static var _stand := -1.0
var _noise: Texture2D
var _umriss: MeshInstance3D


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var me := Kirchen.new()
	me.name = "Kirchen"
	me._noise = noise
	einbauen_liste(tile, noise, BAUTEN, ORDNER, me)


func _setzen(e: Dictionary, ordner := ORDNER) -> void:
	_eigene(_noise)
	_umriss = null
	super._setzen(e, ordner)


func _fernstufe(root: Node3D, grob: MeshInstance3D, teile: Array[GeometryInstance3D]) -> void:
	## Alle Stufen wechseln ohne Übergangsbereich bei genau einer Entfernung: Jede hängt über visibility_parent an der nächstgröberen
	for g in teile:
		if String(g.name).begins_with("umriss"):
			_umriss = g as MeshInstance3D
			_ruhig(_umriss)
	teile.erase(_umriss)
	super._fernstufe(root, grob, teile)
	var ab := _grenze(grob, FERN_AB)
	grob.visibility_range_begin = ab
	grob.visibility_range_begin_margin = 0.0
	(root.get_node("schattenkoerper") as GeometryInstance3D).visibility_range_end = ab
	# Feine Glieder wechseln mit der ganzen Nahstufe und nicht schon vorher bei NAH_WEITE
	for g in teile:
		if String(g.name).begins_with("nah"):
			g.visibility_range_end = WEITE


static func _ruhig(mi: MeshInstance3D) -> void:
	## Die Umrissstufe trägt je Fläche nur ihren Mittelton: Fugen und Flecken wären dort kleiner als ein Bildpunkt oder zögen Schlieren
	for i in mi.mesh.get_surface_count():
		var m := mi.mesh.surface_get_material(i)
		var fern := String(m.resource_name) + FERN if m != null else ""
		if _mats.has(fern):
			mi.set_surface_override_material(i, _mats[fern])


static func _fernwerte(w: Array) -> Array:
	## Farben eines Werkstoffs mit eingerechneten Fugen, alle Muster aus (Formel wie in landmark_stone.gdshader)
	var d: Dictionary = (w[3] as Dictionary).duplicate()
	var q: Array = d.get("quader", [1.15, 0.46])
	var f := 2.0 * float(d.get("fuge", 0.007)) * (1.0 / float(q[0]) + 1.0 / float(q[1]))
	var hell := f * float(d.get("fugen_hell", 0.0)) * 0.72
	var ff: Vector3 = d.get("fugen_farbe", Vector3.ZERO)
	var aus: Array = []
	for i in 3:
		var c := Vector3(w[i][0], w[i][1], w[i][2]) * (1.0 - 0.58 * f)
		c = c.lerp(ff * 0.94, hell)
		aus.append([c.x, c.y, c.z])
	for k: String in ["fuge", "bosse", "wolken", "fahnen", "ton", "streu", "neu", "alt"]:
		d[k] = 0.0
	aus.append(d)
	return aus


static func _grenze(mi: MeshInstance3D, wand: float) -> float:
	## visibility_range misst im Raum ab der Mitte der Hülle, bei hohen Türmen also auch die halbe Höhe
	var hb := mi.get_aabb()
	return Vector2(wand + Vector2(hb.size.x, hb.size.z).length() * 0.5, hb.size.y * 0.5).length()


func _weit_einhaengen(grob: MeshInstance3D, weit: MeshInstance3D) -> void:
	weit.visibility_range_begin = _grenze(weit, FLACH_AB)
	grob.visibility_parent = NodePath("../" + String(weit.name))
	if _umriss != null:
		_umriss.visibility_range_begin = _grenze(_umriss, UMRISS_AB)
		weit.visibility_parent = NodePath("../" + String(_umriss.name))


static func _eigene(noise: Texture2D) -> void:
	_lock.lock()
	if not _mats.has("SteinStrehlen"):
		for nm: String in FLAECHEN:
			_mats[nm] = _stein(FLAECHEN[nm], noise)
			_mats[nm + FERN] = _stein(_fernwerte(FLAECHEN[nm]), noise)
		for nm: String in EINFACH:
			var g: Array = EINFACH[nm]
			var s := StandardMaterial3D.new()
			s.albedo_color = (g[0] as Color).linear_to_srgb()
			s.roughness = g[1]
			s.metallic = g[2]
			_mats[nm] = s
		_stand = -1.0
	_lock.unlock()


static func _stein(w: Array, noise: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/landmark_stone.gdshader")
	m.set_shader_parameter("noise_tex", noise)
	m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
	m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
	for i in 3:
		m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(w[i][0], w[i][1], w[i][2]))
	m.set_shader_parameter("ruhe", 1.0)                # Ziegelschichten unter drei Pixeln ohne Fasen, sonst Moiré
	for k: String in w[3]:
		var v = w[3][k]
		m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
	return m


func _process(_d: float) -> void:
	# Die gemeinsamen Werkstoffe versorgt das Modul der Altstadt, das in jeder Kachel mitläuft; hier nur die eigenen
	var flut := maxf(Landmarks._night_last, 0.0)
	if is_equal_approx(flut, _stand):
		return
	if not _lock.try_lock():      # nie warten: Ein Kachelfaden hält die Sperre beim Laden und braucht dafür den Hauptfaden. Dann eben im nächsten Bild
		return
	_stand = flut
	for nm: String in FLAECHEN:
		for k: String in [nm, nm + FERN]:
			if _mats.has(k):
				(_mats[k] as ShaderMaterial).set_shader_parameter("flut", flut)
	_lock.unlock()
