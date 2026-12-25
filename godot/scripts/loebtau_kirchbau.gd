extends Kirchen
## Kirchen und Friedhofsbauten in Löbtau (Bauskripte in tools/loebtau/kirchen/). Einbau und Stufen erbt das Modul von kirchen.gd,
## hier stehen nur Liste und Werkstoffe. Aufruf durch loebtau_kirchen.gd vor dem Gebäudebau.
##
## Der Name darf nicht "Kirchen" lauten: Das gleichnamige Modul läuft in jeder Kachel mit und versorgt nur seine eigenen Werkstoffe.

const ABLAGE := "res://assets/models/loebtau/kirchen/"

# y = Höhe der Modellnull; licht: Anteil heller Räume (nur für Werkstoff GlasHaus)
const HAEUSER := [
	{"file": "frieden.glb", "x": -2117.924, "y": 14.65, "z": 523.55, "yaw": 16.666, "name": "FriedenskircheLoebtau", "gids": ["DESNATPU1000F0BH"], "licht": 0.1},
	{"file": "hoffnung.glb", "x": -2547.848, "y": 24.0, "z": 1326.814, "yaw": 3.992, "name": "HoffnungskircheLoebtau", "gids": ["DESNATPU1000ChyG"], "licht": 0.35},
	{"file": "glockenturm.glb", "x": -2501.6, "y": 23.9, "z": 1310.7, "yaw": 3.992, "name": "GlockenturmHoffnungskirche", "gids": [], "licht": 0.0},
	{"file": "antonius.glb", "x": -2250.87, "y": 16.55, "z": 842.225, "yaw": 3.927, "name": "StAntoniusLoebtau", "gids": ["DESNATPU1000FgnX"], "licht": 0.0},
	# Eingangsanlage des Neuen Annenfriedhofs: Der Kuppelbau in der Mitte ist seit 1945 verloren, geblieben sind zwei getrennte Hälften
	{"file": "annen_ost.glb", "x": -2435.85, "y": 19.0, "z": 838.12, "yaw": 5.08, "name": "AnnenfriedhofArkadenOst", "gids": ["DESNATPU1000DlJ4"], "licht": 0.0},
	{"file": "annen_west.glb", "x": -2435.85, "y": 19.0, "z": 838.12, "yaw": 5.08, "name": "AnnenfriedhofArkadenWest", "gids": ["DESNATPU1000EBXT"], "licht": 0.0},
]

# Verwitternde Oberflächen wie Kirchen.FLAECHEN: Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const OBERFLAECHEN := {
	# Friedenskirche: dunkel gewordener Sandstein am Turm, helle neue Fugen; die Ruinenmauern sind gereinigt und ockerfarben
	"QuaderFrieden": [[0.360, 0.280, 0.195], [0.235, 0.178, 0.130], [0.060, 0.052, 0.046], {"quader": [0.78, 0.42], "fuge": 0.008, "fugen_hell": 0.9, "fugen_farbe": Vector3(0.40, 0.350, 0.270), "bosse": 0.018, "jung": 0.08, "ton": 0.22, "streu": 0.15, "neu": 0.03, "wolken": 0.6, "fahnen": 0.18, "rau": 0.94}],
	"SandFrieden": [[0.300, 0.255, 0.200], [0.130, 0.113, 0.096], [0.034, 0.032, 0.030], {"quader": [1.1, 5.0], "fuge": 0.004, "jung": 0.02, "ton": 0.18, "neu": 0.03, "wolken": 0.8, "fahnen": 0.30, "rau": 0.93}],
	"SandPortal": [[0.660, 0.570, 0.430], [0.500, 0.420, 0.315], [0.170, 0.145, 0.115], {"quader": [0.9, 0.42], "fuge": 0.004, "jung": 0.16, "ton": 0.14, "neu": 0.05, "wolken": 0.6, "rau": 0.92}],
	"QuaderRuine": [[0.560, 0.480, 0.340], [0.430, 0.360, 0.250], [0.140, 0.120, 0.092], {"quader": [0.72, 0.40], "fuge": 0.007, "fugen_hell": 0.4, "fugen_farbe": Vector3(0.46, 0.400, 0.310), "bosse": 0.010, "jung": 0.14, "ton": 0.18, "streu": 0.12, "neu": 0.04, "wolken": 0.6, "rau": 0.94}],
	# Notkirche von Otto Bartning: lagerhafter Bruchstein aus Trümmern
	"BruchNotkirche": [[0.480, 0.410, 0.300], [0.350, 0.290, 0.205], [0.120, 0.102, 0.080], {"quader": [0.46, 0.24], "fuge": 0.011, "fugen_hell": 0.6, "fugen_farbe": Vector3(0.42, 0.370, 0.290), "bosse": 0.020, "unruhe": 0.05, "jung": 0.12, "ton": 0.30, "streu": 0.20, "neu": 0.0, "wolken": 0.5, "rau": 0.95}],
	"BruchGiebel": [[0.540, 0.450, 0.310], [0.420, 0.340, 0.230], [0.150, 0.125, 0.095], {"quader": [0.40, 0.18], "fuge": 0.009, "fugen_hell": 0.5, "fugen_farbe": Vector3(0.46, 0.400, 0.310), "bosse": 0.014, "unruhe": 0.03, "jung": 0.14, "ton": 0.26, "streu": 0.16, "neu": 0.0, "wolken": 0.5, "rau": 0.95}],
	"PutzLoggia": [[0.740, 0.660, 0.500], [0.620, 0.545, 0.405], [0.260, 0.225, 0.175], {"fuge": 0.0, "korn": 0.10, "jung": 0.14, "ton": 0.0, "neu": 0.0, "wolken": 0.45, "fahnen": 0.18, "rau": 0.94}],
	"PutzGrauHell": [[0.430, 0.420, 0.395], [0.335, 0.325, 0.305], [0.140, 0.135, 0.125], {"fuge": 0.0, "korn": 0.12, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.6, "fahnen": 0.22, "rau": 0.94}],
	"ZiegelSchlot": [[0.460, 0.180, 0.090], [0.340, 0.125, 0.066], [0.110, 0.052, 0.036], {"quader": [0.25, 0.077], "fuge": 0.005, "fugen_hell": 0.6, "fugen_farbe": Vector3(0.38, 0.330, 0.270), "bosse": 0.003, "jung": 0.06, "ton": 0.20, "streu": 0.14, "neu": 0.0, "wolken": 0.6, "rau": 0.92}],
	"Beton_": [[0.340, 0.330, 0.300], [0.250, 0.240, 0.220], [0.095, 0.092, 0.084], {"fuge": 0.0, "korn": 0.20, "jung": 0.08, "ton": 0.0, "neu": 0.0, "wolken": 0.8, "fahnen": 0.20, "rau": 0.93}],
	"Beton": [[0.500, 0.480, 0.425], [0.400, 0.380, 0.335], [0.160, 0.152, 0.135], {"fuge": 0.0, "korn": 0.18, "jung": 0.12, "ton": 0.0, "neu": 0.0, "wolken": 0.7, "fahnen": 0.20, "rau": 0.92}],
	"TorFrieden": [[0.140, 0.058, 0.044], [0.085, 0.035, 0.028], [0.036, 0.018, 0.016], {"fuge": 0.0, "korn": 0.20, "rau": 0.6, "neu": 0.0, "ton": 0.0}],
	# Hoffnungskirche: gelber Glattputz, Falzziegel, Sockel aus Sandsteinschichten
	"PutzHoffnung": [[0.830, 0.640, 0.270], [0.740, 0.555, 0.225], [0.390, 0.285, 0.130], {"fuge": 0.0, "korn": 0.10, "jung": 0.16, "ton": 0.0, "neu": 0.0, "wolken": 0.40, "fahnen": 0.10, "rau": 0.94}],
	"SandHoffnung": [[0.560, 0.460, 0.330], [0.430, 0.345, 0.245], [0.170, 0.140, 0.108], {"quader": [1.4, 0.6], "fuge": 0.004, "jung": 0.12, "ton": 0.14, "neu": 0.0, "wolken": 0.6, "rau": 0.92}],
	"BruchHoffnung": [[0.480, 0.400, 0.300], [0.340, 0.280, 0.215], [0.125, 0.105, 0.086], {"quader": [0.68, 0.30], "fuge": 0.009, "fugen_hell": 0.4, "fugen_farbe": Vector3(0.40, 0.350, 0.280), "bosse": 0.014, "unruhe": 0.02, "jung": 0.10, "ton": 0.24, "streu": 0.16, "neu": 0.0, "wolken": 0.6, "rau": 0.94}],
	"ZiegelLoebtau": [[0.580, 0.190, 0.080], [0.460, 0.142, 0.062], [0.200, 0.075, 0.045], {"quader": [0.22, 0.33], "fuge": 0.010, "bosse": 0.020, "jung": 0.14, "ton": 0.16, "streu": 0.10, "neu": 0.0, "wolken": 0.55, "fahnen": 0.10, "rau": 0.86}],
	"SchieferGaube": [[0.130, 0.135, 0.148], [0.082, 0.086, 0.096], [0.036, 0.038, 0.042], {"quader": [0.28, 0.20], "fuge": 0.004, "bosse": 0.004, "jung": 0.10, "ton": 0.20, "neu": 0.0, "wolken": 0.5, "rau": 0.62}],
	"BlechGaube": [[0.400, 0.415, 0.420], [0.310, 0.325, 0.330], [0.130, 0.138, 0.142], {"fuge": 0.0, "falz": 0.55, "korn": 0.08, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.7, "rau": 0.52, "metall": 0.35}],
	# Glockenturm im Garten
	"PutzTurm": [[0.600, 0.550, 0.440], [0.480, 0.435, 0.345], [0.190, 0.172, 0.140], {"fuge": 0.0, "korn": 0.14, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.7, "fahnen": 0.35, "rau": 0.95}],
	"BalkenTurm": [[0.120, 0.066, 0.040], [0.066, 0.038, 0.026], [0.024, 0.017, 0.014], {"fuge": 0.0, "korn": 0.30, "rau": 0.80, "neu": 0.0, "ton": 0.0, "wolken": 0.9}],
	# St. Antonius: roter Putz, sandfarbene Gesimse
	"PutzRot": [[0.470, 0.072, 0.034], [0.385, 0.054, 0.026], [0.185, 0.030, 0.018], {"fuge": 0.0, "korn": 0.12, "jung": 0.14, "ton": 0.0, "neu": 0.0, "wolken": 0.40, "fahnen": 0.10, "rau": 0.94}],
	# Neuer Annenfriedhof: heller Sandstein mit schwarzer Kruste unter den Gesimsen, fleckiger Ockerputz, feuchter Quadersockel
	"SandAnnen": [[0.560, 0.490, 0.375], [0.380, 0.330, 0.255], [0.085, 0.078, 0.068], {"quader": [1.15, 0.52], "fuge": 0.004, "jung": 0.04, "ton": 0.16, "streu": 0.08, "neu": 0.05, "wolken": 1.0, "fahnen": 0.40, "rau": 0.93}],
	"PutzAnnen": [[0.560, 0.475, 0.340], [0.410, 0.340, 0.240], [0.125, 0.105, 0.080], {"fuge": 0.0, "korn": 0.18, "jung": 0.02, "ton": 0.0, "neu": 0.0, "wolken": 1.2, "fahnen": 0.45, "rau": 0.95}],
	"QuaderAnnen": [[0.330, 0.290, 0.225], [0.185, 0.165, 0.130], [0.050, 0.050, 0.043], {"quader": [0.86, 0.42], "fuge": 0.008, "bosse": 0.016, "jung": 0.0, "ton": 0.22, "streu": 0.12, "neu": 0.0, "wolken": 0.9, "fahnen": 0.35, "rau": 0.95}],
	"StufenAnnen": [[0.300, 0.280, 0.240], [0.190, 0.180, 0.158], [0.070, 0.068, 0.062], {"fuge": 0.0, "korn": 0.20, "jung": 0.04, "ton": 0.0, "neu": 0.0, "wolken": 0.9, "rau": 0.93}],
	"PflasterAnnen": [[0.260, 0.245, 0.225], [0.165, 0.158, 0.148], [0.065, 0.063, 0.060], {"quader": [0.11, 0.10], "fuge": 0.008, "bosse": 0.012, "unruhe": 0.01, "jung": 0.06, "ton": 0.26, "streu": 0.18, "neu": 0.0, "wolken": 0.5, "fahnen": 0.0, "rau": 0.88}],
	# Alter Annenfriedhof: heller Putz der Kapelle, graue Putzmauer, Stützmauer über dem Parkplatz, helle Stele von 2006
	"PutzKapelle": [[0.780, 0.755, 0.670], [0.680, 0.655, 0.575], [0.300, 0.285, 0.245], {"fuge": 0.0, "korn": 0.10, "jung": 0.16, "ton": 0.0, "neu": 0.0, "wolken": 0.35, "fahnen": 0.12, "rau": 0.94}],
	"PutzMauer": [[0.500, 0.465, 0.400], [0.360, 0.335, 0.285], [0.120, 0.112, 0.096], {"fuge": 0.0, "korn": 0.18, "jung": 0.04, "ton": 0.0, "neu": 0.0, "wolken": 1.1, "fahnen": 0.40, "rau": 0.95}],
	"MauerStuetze": [[0.360, 0.315, 0.240], [0.235, 0.205, 0.160], [0.070, 0.066, 0.056], {"quader": [0.62, 0.31], "fuge": 0.010, "bosse": 0.016, "unruhe": 0.03, "jung": 0.04, "ton": 0.24, "streu": 0.14, "neu": 0.0, "wolken": 0.9, "fahnen": 0.35, "rau": 0.95}],
	"SteleHell": [[0.580, 0.555, 0.500], [0.470, 0.448, 0.400], [0.190, 0.182, 0.162], {"fuge": 0.0, "korn": 0.12, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.6, "fahnen": 0.22, "rau": 0.90}],
	# Einfriedungen der übrigen Höfe
	"MauerEingang": [[0.440, 0.375, 0.270], [0.330, 0.280, 0.205], [0.095, 0.085, 0.068], {"quader": [0.55, 0.33], "fuge": 0.008, "bosse": 0.012, "unruhe": 0.02, "jung": 0.05, "ton": 0.22, "streu": 0.12, "neu": 0.0, "wolken": 0.9, "fahnen": 0.30, "rau": 0.94}],
	"MauerAnnen": [[0.540, 0.490, 0.405], [0.410, 0.370, 0.305], [0.140, 0.128, 0.105], {"fuge": 0.0, "korn": 0.18, "jung": 0.04, "ton": 0.0, "neu": 0.0, "wolken": 1.0, "fahnen": 0.35, "rau": 0.95}],
	"MauerOst": [[0.620, 0.600, 0.545], [0.500, 0.482, 0.435], [0.210, 0.202, 0.180], {"fuge": 0.0, "korn": 0.14, "jung": 0.08, "ton": 0.0, "neu": 0.0, "wolken": 0.8, "fahnen": 0.30, "rau": 0.94}],
	"MauerAntonius": [[0.500, 0.485, 0.440], [0.390, 0.378, 0.340], [0.150, 0.145, 0.130], {"fuge": 0.0, "korn": 0.16, "jung": 0.08, "ton": 0.0, "neu": 0.0, "wolken": 0.8, "fahnen": 0.30, "rau": 0.94}],
	"KappeHell": [[0.680, 0.665, 0.615], [0.560, 0.545, 0.500], [0.230, 0.222, 0.200], {"fuge": 0.0, "korn": 0.12, "jung": 0.10, "ton": 0.0, "neu": 0.0, "wolken": 0.7, "fahnen": 0.15, "rau": 0.92}],
	"KappeAnnen": [[0.380, 0.350, 0.300], [0.255, 0.236, 0.202], [0.080, 0.076, 0.066], {"fuge": 0.0, "korn": 0.18, "jung": 0.03, "ton": 0.0, "neu": 0.0, "wolken": 1.0, "fahnen": 0.20, "rau": 0.94}],
	"KanteStein": [[0.420, 0.395, 0.350], [0.310, 0.292, 0.258], [0.115, 0.110, 0.098], {"fuge": 0.0, "korn": 0.18, "jung": 0.05, "ton": 0.0, "neu": 0.0, "wolken": 0.9, "rau": 0.94}],
	"StufenGranit": [[0.450, 0.440, 0.415], [0.350, 0.342, 0.322], [0.150, 0.147, 0.138], {"fuge": 0.0, "korn": 0.22, "jung": 0.08, "ton": 0.0, "neu": 0.0, "wolken": 0.7, "rau": 0.88}],
	"KuebelBeton": [[0.470, 0.440, 0.380], [0.360, 0.335, 0.288], [0.140, 0.132, 0.114], {"fuge": 0.0, "korn": 0.24, "jung": 0.06, "ton": 0.0, "neu": 0.0, "wolken": 0.9, "fahnen": 0.30, "rau": 0.94}],
	"PfostenZaun": [[0.520, 0.460, 0.350], [0.390, 0.342, 0.260], [0.145, 0.130, 0.102], {"fuge": 0.0, "korn": 0.16, "jung": 0.06, "ton": 0.0, "neu": 0.0, "wolken": 0.9, "fahnen": 0.25, "rau": 0.94}],
	"LattenGrau": [[0.300, 0.265, 0.215], [0.205, 0.180, 0.146], [0.080, 0.071, 0.060], {"fuge": 0.0, "korn": 0.28, "ton": 0.0, "neu": 0.0, "wolken": 0.9, "rau": 0.90}],
	"BalkenKreuz": [[0.170, 0.110, 0.072], [0.112, 0.072, 0.048], [0.045, 0.031, 0.023], {"fuge": 0.0, "korn": 0.28, "ton": 0.0, "neu": 0.0, "wolken": 0.8, "rau": 0.84}],
	"HolzKreuz": [[0.180, 0.062, 0.042], [0.125, 0.042, 0.030], [0.052, 0.022, 0.018], {"fuge": 0.0, "korn": 0.24, "ton": 0.0, "neu": 0.0, "wolken": 0.6, "rau": 0.76}],
	"GesimsAntonius": [[0.680, 0.600, 0.460], [0.560, 0.485, 0.360], [0.240, 0.205, 0.155], {"fuge": 0.0, "korn": 0.08, "jung": 0.12, "ton": 0.0, "neu": 0.0, "wolken": 0.45, "fahnen": 0.18, "rau": 0.92}],
}

# Zyklopenmauerwerk der Friedenskirche: [hell, mittel, dunkel, Parameter von loebtau_bruch.gdshader]
const ZYKLOPEN := {
	"BruchFrieden": [[0.330, 0.250, 0.180], [0.190, 0.142, 0.108], [0.050, 0.044, 0.039], {"moertel": Vector3(0.40, 0.345, 0.270), "stein": [0.54, 0.41], "fuge": 0.012}],
	"BruchRuine": [[0.500, 0.415, 0.280], [0.350, 0.280, 0.185], [0.115, 0.096, 0.072], {"moertel": Vector3(0.46, 0.400, 0.310), "stein": [0.56, 0.44], "fuge": 0.011}],
}

# Einfache Werkstoffe: [Farbe linear, Rauheit, Metall]
const SCHLICHT := {
	"GlasRuine": [Color(0.050, 0.056, 0.060), 0.14, 0.0],
	"GlasBlei": [Color(0.052, 0.052, 0.047), 0.22, 0.0],
	"Zifferplatte": [Color(0.120, 0.105, 0.110), 0.60, 0.1],
	"BlechHell": [Color(0.400, 0.420, 0.430), 0.45, 0.5],
	"Dachbahn": [Color(0.180, 0.200, 0.180), 0.93, 0.0],
	"TuerHoffnung": [Color(0.030, 0.020, 0.015), 0.50, 0.0],
	"HolmGelb": [Color(0.700, 0.330, 0.045), 0.45, 0.1],
	"EisenGrau": [Color(0.120, 0.125, 0.125), 0.60, 0.4],
	"RahmenAnnen": [Color(0.095, 0.050, 0.034), 0.60, 0.0],
	"GrabDunkel": [Color(0.026, 0.027, 0.029), 0.28, 0.0],
	"SplittHell": [Color(0.420, 0.335, 0.250), 0.97, 0.0],
	"MulchDunkel": [Color(0.075, 0.048, 0.034), 0.98, 0.0],
	"EisenDunkel": [Color(0.022, 0.023, 0.024), 0.50, 0.4],
	"RahmenBlau": [Color(0.045, 0.085, 0.200), 0.50, 0.1],
	"BronzeDunkel": [Color(0.030, 0.026, 0.021), 0.42, 0.5],
	"AushangHell": [Color(0.620, 0.620, 0.580), 0.85, 0.0],
	"BlattBlau": [Color(0.035, 0.070, 0.260), 0.80, 0.0],
	"BlattGelb": [Color(0.640, 0.450, 0.090), 0.80, 0.0],
	"BlattGrau": [Color(0.420, 0.420, 0.410), 0.80, 0.0],
	"LadenHell": [Color(0.300, 0.300, 0.290), 0.80, 0.0],
	"TuerGrauHell": [Color(0.370, 0.375, 0.365), 0.55, 0.0],
	"Dunkel": [Color(0.008, 0.008, 0.009), 0.95, 0.0],
}

static var _flutstand := -1.0


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var hier := Tile.center_of(tile.e_km, tile.n_km)
	if not HAEUSER.any(func(e: Dictionary) -> bool: return absf(float(e["x"]) - hier.x) <= Tile.SIZE * 0.5 and absf(float(e["z"]) - hier.y) <= Tile.SIZE * 0.5):
		return
	var me := new()
	me.name = "KirchenLoebtau"
	me._noise = noise
	einbauen_liste(tile, noise, HAEUSER, ABLAGE, me)


func _setzen(e: Dictionary, ordner := ABLAGE) -> void:
	_oertliche(_noise)
	super._setzen(e, ordner)


static func _oertliche(noise: Texture2D) -> void:
	_lock.lock()
	if not _mats.has("PutzHoffnung"):
		for nm: String in OBERFLAECHEN:
			_mats[nm] = _stein(OBERFLAECHEN[nm], noise)
			_mats[nm + FERN] = _stein(_fernwerte(OBERFLAECHEN[nm]), noise)
		for nm: String in ZYKLOPEN:
			var w: Array = ZYKLOPEN[nm]
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/loebtau_bruch.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(w[i][0], w[i][1], w[i][2]))
			for k: String in w[3]:
				var v = w[3][k]
				m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
			_mats[nm] = m
			# Umrissstufe: Mittelton mit eingerechneten hellen Fugen, ohne Voronoi-Netz
			_mats[nm + FERN] = _stein(_fernwerte([w[0], w[1], w[2], {"quader": w[3]["stein"], "fuge": w[3]["fuge"], "fugen_hell": 1.0, "fugen_farbe": w[3]["moertel"], "jung": 0.10, "neu": 0.0}]), noise)
		for nm: String in SCHLICHT:
			var g: Array = SCHLICHT[nm]
			var s := StandardMaterial3D.new()
			s.albedo_color = (g[0] as Color).linear_to_srgb()
			s.roughness = g[1]
			s.metallic = g[2]
			_mats[nm] = s
		_flutstand = -1.0
	_lock.unlock()


func _process(_d: float) -> void:
	# Anstrahlung folgt wie bei allen Wahrzeichen Landmarks, hier nur für die eigenen Werkstoffe
	var flut := maxf(Landmarks._night_last, 0.0)
	if is_equal_approx(flut, _flutstand):
		return
	if not _lock.try_lock():      # nie warten: Ein Kachelfaden hält die Sperre beim Laden und braucht dafür den Hauptfaden. Dann eben im nächsten Bild
		return
	_flutstand = flut
	for liste: Dictionary in [OBERFLAECHEN, ZYKLOPEN]:
		for nm: String in liste:
			for k: String in [nm, nm + FERN]:
				if _mats.has(k):
					(_mats[k] as ShaderMaterial).set_shader_parameter("flut", flut)
	_lock.unlock()
