extends Kirchen
## Heizkraftwerk Nossener Brücke in Löbtau. Die Modelle stehen in Spielkoordinaten (Höhen ab BASE_HEIGHT) und ersetzen die groben
## Blöcke des Stadtmodells. Gebaut werden sie mit tools/loebtau/kraftwerk/build_kraftwerk.py, Aufruf über scripts/loebtau.gd.
## Stufen und Einbau erbt das Skript von den Kirchen, eigen sind nur die Werkstoffe.

const KW_ORDNER := "res://assets/models/loebtau/kraftwerk/"

# Drei Schornsteine liegen im Stadtmodell doppelt vor: als Teile des Hauptbaus und als eigene Bauten, deshalb vier Kennungen
const KW_BAUTEN := [
	{"file": "hkw.glb", "x": -1545.0, "y": 0.0, "z": 900.0, "yaw": 0.0, "name": "Heizkraftwerk", "licht": 0.25,
		"gids": ["DESNATPU1000DqeM", "DESNATPU10005pWS", "DESNATPU10005pIY", "DESNATPU10005kQ5"]},
	{"file": "kuehlturm.glb", "x": -1341.5, "y": 0.0, "z": 642.5, "yaw": 0.0, "name": "Kuehlturm", "gids": ["DESNATP1cN0000kL"]},
	{"file": "anlagen.glb", "x": -1410.0, "y": 0.0, "z": 780.0, "yaw": 0.0, "name": "KraftwerkAnlagen", "gids": ["DESNATP16f0000FK"]},
	{"file": "hof.glb", "x": -1400.0, "y": 0.0, "z": 760.0, "yaw": 0.0, "name": "KraftwerkHof", "licht": 0.1,
		"gids": ["DESNATP1cN0000kJ", "DESNATP1cN0000kH", "DESNATP1cN0000kD", "DESNATP1cN0000kA", "DESNATP16f0000FG", "DESNATP16f0000Et", "DESNATP16f0000FN",
			"DESNATPU1000IkG0", "DESNATPU1000IOgD", "DESNATPU1000DVDw", "DESNATPU1000JbQi", "DESNATPU1000JBFY"]},
	# Die letzten beiden Kennungen sind Schuppen im Hof, die der Laserscan nicht mehr zeigt
	{"file": "fabrik13.glb", "x": -1545.0, "y": 0.0, "z": 1290.0, "yaw": 0.0, "name": "Fabrikstrasse13", "licht": 0.35,
		"gids": ["DESNATPU1000EjKm", "DESNATPU1000IyWZ", "DESNATPU1000F2DW", "DESNATPU1000Ifv1", "DESNATPU1000DPl4"]},
	{"file": "gewerbe.glb", "x": -1595.0, "y": 0.0, "z": 1430.0, "yaw": 0.0, "name": "GewerbeFabrikstrasse", "licht": 0.1,
		"gids": ["DESNATPU1000GJZZ", "DESNATPU1000ExJ8", "DESNATPU1000GcAK", "DESNATPU1000HAHJ", "DESNATPU1000E0tQ", "DESNATPU1000GKaU"]},
	# Kraftwerk Mitte am Wettiner Platz
	{"file": "mitte.glb", "x": -555.0, "y": 0.0, "z": -285.0, "yaw": 0.0, "name": "KraftwerkMitte", "licht": 0.35,
		"gids": ["DESNATPU1000GMaa", "DESNATPU1000H2To", "DESNATP1gB0001Ap", "DESNATP1gB0001As", "DESNATP1gB0001Am", "DESNATP1gB0001Aj", "DESNATPU1000Dh5i"]},
	{"file": "theater.glb", "x": -530.0, "y": 0.0, "z": -205.0, "yaw": 0.0, "name": "KraftwerkMitteTheater", "licht": 0.35, "gids": ["DESNATP19o0005Xi"]},
	{"file": "mitte_ost.glb", "x": -520.0, "y": 0.0, "z": -230.0, "yaw": 0.0, "name": "KraftwerkMitteOst", "licht": 0.4,
		"gids": ["DESNATPU1000Dwi6", "DESNATPU1000I8XF", "DESNATPU1000BtXc", "DESNATPU1000J6Gj"]},
	{"file": "strom.glb", "x": -520.0, "y": 0.0, "z": -362.0, "yaw": 0.0, "name": "KraftwerkMitteStromwerk", "licht": 0.25,
		"gids": ["DESNATPU1000CHtI", "DESNATPU1000FK0p", "DESNATPU1000CL4T", "DESNATPU1000BQId", "DESNATPU1000D9oy", "DESNATPU1000F6H5", "DESNATPU1000Hfoi"]},
	{"file": "villa.glb", "x": -493.0, "y": 0.0, "z": -312.0, "yaw": 0.0, "name": "KraftwerkMitteVilla", "licht": 0.4,
		"gids": ["DESNATPU1000EIBF", "DESNATPU1000EA1o"]},
	{"file": "mauer.glb", "x": -595.0, "y": 0.0, "z": -322.0, "yaw": 0.0, "name": "KraftwerkMitteMauer", "gids": []},
]

# Zäune und Mauern der Karte, die die Modelle hof.glb und mauer.glb selbst mitbringen (erster Punkt der Linie)
const KW_WEG_LINIEN := [Vector2(-1378.82, 670.91), Vector2(-1346.94, 572.24), Vector2(-1471.15, 980.43), Vector2(-1613.51, 878.30),
	Vector2(-1572.97, 934.68), Vector2(-1513.34, 958.74), Vector2(-1447.34, 847.72),
	Vector2(-593.84, -327.11), Vector2(-621.71, -268.55)]

# Glatte Flächen: art des Shaders, helle und dunkle Reihe (linear), Reihe und Stoß (Abstand, Lage), Rauheit, Metall, Schmutz, Unebenheit
const WAND := {
	"KHalle": {"c_a": Vector3(0.60, 0.61, 0.585), "c_b": Vector3(0.465, 0.460, 0.410), "reihe": Vector2(1.28, 25.65), "stoss": Vector2(4.56, 0.0)},
	"KBild": {"art": 1, "c_a": Vector3(0.60, 0.61, 0.585), "c_b": Vector3(0.465, 0.460, 0.410), "reihe": Vector2(1.28, 25.65), "stoss": Vector2(4.56, 4.42)},
	"KPaneel": {"c_a": Vector3(0.500, 0.525, 0.440), "c_b": Vector3(0.500, 0.525, 0.440), "reihe": Vector2(1.04, 23.10), "stoss": Vector2(2.45, 0.0)},
	"KPaneelH": {"c_a": Vector3(0.500, 0.495, 0.440), "c_b": Vector3(0.500, 0.495, 0.440), "reihe": Vector2(1.28, 25.65), "stoss": Vector2(2.40, 0.0)},
	"KPaneelN": {"c_a": Vector3(0.430, 0.465, 0.400), "c_b": Vector3(0.430, 0.465, 0.400), "reihe": Vector2(1.04, 23.10), "stoss": Vector2(2.19, 0.0)},
	"KBildU": {"art": 6, "c_a": Vector3(0.430, 0.465, 0.400), "c_b": Vector3(0.430, 0.465, 0.400), "reihe": Vector2(1.04, 23.10), "stoss": Vector2(2.28, 0.36)},
	"KBildN": {"art": 6, "c_a": Vector3(0.60, 0.61, 0.585), "c_b": Vector3(0.465, 0.460, 0.410), "reihe": Vector2(1.28, 25.65), "stoss": Vector2(4.60, 0.24)},
	"KBlock": {"c_a": Vector3(0.560, 0.585, 0.550), "c_b": Vector3(0.560, 0.585, 0.550), "reihe": Vector2(1.32, 25.60), "stoss": Vector2(5.10, 0.0)},
	"KPlatteT": {"c_a": Vector3(0.400, 0.430, 0.350), "c_b": Vector3(0.400, 0.430, 0.350), "reihe": Vector2(3.10, 10.30), "stoss": Vector2(2.20, 0.0), "rau": 0.5, "schmutz": 0.8},
	"KRohr": {"c_a": Vector3(0.560, 0.585, 0.560), "c_b": Vector3(0.560, 0.585, 0.560), "reihe": Vector2(1.25, 7.2), "stoss": Vector2(0.0, 0.0), "fuge": Vector2(0.008, 0.0), "fuge_dunkel": 0.35, "beule": 0.0},
	"KFuge": {"c_a": Vector3(0.250, 0.235, 0.200), "c_b": Vector3(0.250, 0.235, 0.200), "reihe": Vector2(1.28, 25.65), "stoss": Vector2(4.56, 0.0), "rau": 0.6},
	"KSockel": {"art": 4, "c_a": Vector3(0.265, 0.260, 0.262), "c_b": Vector3(0.265, 0.260, 0.262), "reihe": Vector2(0.52, 12.70), "stoss": Vector2(1.22, 0.0),
		"fuge": Vector2(0.007, 0.006), "fuge_dunkel": 0.7, "rau": 0.9, "schmutz": 0.9, "beule": 0.0},
	"KSockelW": {"art": 4, "verband": 0.0, "c_a": Vector3(0.150, 0.143, 0.146), "c_b": Vector3(0.150, 0.143, 0.146), "reihe": Vector2(0.52, 11.66), "stoss": Vector2(1.22, 0.95),
		"fuge": Vector2(0.006, 0.006), "fuge_dunkel": 0.7, "rau": 0.82, "schmutz": 0.6, "beule": 0.0},
	"KPaneelO": {"c_a": Vector3(0.500, 0.525, 0.440), "c_b": Vector3(0.500, 0.525, 0.440), "reihe": Vector2(1.04, 23.10), "stoss": Vector2(2.435, 1.87)},
	"KSchlot": {"art": 2, "c_a": Vector3(0.600, 0.590, 0.530), "c_b": Vector3(0.600, 0.590, 0.530), "stoss": Vector2(0.0, 0.0), "rau": 0.38, "schmutz": 0.35, "beule": 0.0},
	"KTurm": {"art": 3, "stoss": Vector2(0.0, 0.0), "rau": 0.8, "schmutz": 0.6, "beule": 0.0},
	"KTafel": {"c_a": Vector3(0.150, 0.180, 0.140), "c_b": Vector3(0.150, 0.180, 0.140), "reihe": Vector2(2.72, 12.45), "stoss": Vector2(0.0, 0.0), "rau": 0.5},
	"KPlatte": {"c_a": Vector3(0.500, 0.530, 0.410), "c_b": Vector3(0.500, 0.530, 0.410), "reihe": Vector2(3.30, 12.40), "stoss": Vector2(0.0, 0.0), "rau": 0.55, "schmutz": 0.9},
	"KDach": {"c_a": Vector3(0.300, 0.295, 0.280), "c_b": Vector3(0.300, 0.295, 0.280), "reihe": Vector2(2.0, 0.0), "stoss": Vector2(12.0, 0.0),
		"fuge": Vector2(0.02, 0.02), "fuge_dunkel": 0.3, "rau": 0.93, "schmutz": 1.2, "beule": 0.0},
	"KTank": {"c_a": Vector3(0.640, 0.640, 0.610), "c_b": Vector3(0.640, 0.640, 0.610), "reihe": Vector2(2.40, 7.5), "stoss": Vector2(9.3, 0.0),
		"fuge": Vector2(0.008, 0.006), "fuge_dunkel": 0.35, "rau": 0.45, "schmutz": 0.8, "beule": 0.5},
	"KTankD": {"c_a": Vector3(0.640, 0.640, 0.610), "c_b": Vector3(0.640, 0.640, 0.610), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.5, "schmutz": 0.8, "beule": 0.0},
	"KBeton": {"c_a": Vector3(0.330, 0.320, 0.295), "c_b": Vector3(0.330, 0.320, 0.295), "reihe": Vector2(2.50, 7.0), "stoss": Vector2(2.5, 0.0),
		"fuge": Vector2(0.008, 0.008), "fuge_dunkel": 0.4, "rau": 0.9, "schmutz": 1.4, "beule": 0.0},
	"KTrapez": {"art": 5, "c_a": Vector3(0.190, 0.200, 0.215), "c_b": Vector3(0.190, 0.200, 0.215), "reihe": Vector2(6.0, 11.45), "stoss": Vector2(0.25, 0.0), "rau": 0.45, "beule": 0.0},
	"KTrapezH": {"art": 5, "c_a": Vector3(0.520, 0.530, 0.540), "c_b": Vector3(0.520, 0.530, 0.540), "reihe": Vector2(6.0, 7.2), "stoss": Vector2(0.267, 0.0),
		"rau": 0.34, "metall": 0.55, "schmutz": 0.3, "beule": 0.0},
	"KPlatteH": {"c_a": Vector3(0.480, 0.540, 0.500), "c_b": Vector3(0.480, 0.540, 0.500), "reihe": Vector2(3.45, 14.9), "stoss": Vector2(1.17, 0.0), "rau": 0.4, "schmutz": 0.7},
	"KLaerm": {"art": 7, "c_a": Vector3(0.018, 0.040, 0.027), "c_b": Vector3(0.120, 0.240, 0.520), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.55, "schmutz": 0.4, "beule": 0.0},
	"KBetonG": {"c_a": Vector3(0.430, 0.345, 0.225), "c_b": Vector3(0.430, 0.345, 0.225), "reihe": Vector2(2.0, 7.0), "stoss": Vector2(0.0, 0.0),
		"fuge": Vector2(0.004, 0.0), "fuge_dunkel": 0.25, "rau": 0.93, "schmutz": 1.6, "beule": 0.0},
	"KHalleW": {"c_a": Vector3(0.560, 0.550, 0.500), "c_b": Vector3(0.560, 0.550, 0.500), "reihe": Vector2(1.00, 7.8), "stoss": Vector2(6.0, 0.0), "rau": 0.5, "schmutz": 0.8},
	"KHalleG": {"c_a": Vector3(0.330, 0.345, 0.350), "c_b": Vector3(0.330, 0.345, 0.350), "reihe": Vector2(1.00, 7.8), "stoss": Vector2(6.0, 0.0), "rau": 0.48, "schmutz": 0.6},
	"KPutz": {"c_a": Vector3(0.470, 0.445, 0.400), "c_b": Vector3(0.470, 0.445, 0.400), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.93, "schmutz": 1.5, "beule": 0.0},
	"KZiegelG": {"art": 4, "c_a": Vector3(0.500, 0.390, 0.190), "c_b": Vector3(0.500, 0.390, 0.190), "reihe": Vector2(0.083, 6.8), "stoss": Vector2(0.25, 0.0),
		"fuge": Vector2(0.006, 0.006), "fuge_dunkel": 0.35, "rau": 0.9, "schmutz": 0.9, "beule": 0.0},
	"KDachR": {"art": 5, "c_a": Vector3(0.185, 0.050, 0.034), "c_b": Vector3(0.185, 0.050, 0.034), "reihe": Vector2(3.0, 0.0), "stoss": Vector2(0.177, 0.0), "rau": 0.75, "schmutz": 1.2, "beule": 0.0},
	"KDachB": {"art": 5, "c_a": Vector3(0.205, 0.235, 0.285), "c_b": Vector3(0.205, 0.235, 0.285), "reihe": Vector2(12.0, 0.0), "stoss": Vector2(0.25, 0.0), "rau": 0.55, "schmutz": 0.8, "beule": 0.0},
	"KGiebelG": {"art": 5, "c_a": Vector3(0.245, 0.240, 0.255), "c_b": Vector3(0.245, 0.240, 0.255), "reihe": Vector2(12.0, 7.0), "stoss": Vector2(0.25, 0.0), "rau": 0.5, "schmutz": 0.6, "beule": 0.0},
	"KHalleC": {"art": 5, "c_a": Vector3(0.600, 0.540, 0.440), "c_b": Vector3(0.600, 0.540, 0.440), "reihe": Vector2(12.0, 7.0), "stoss": Vector2(0.25, 0.0), "rau": 0.5, "schmutz": 0.7, "beule": 0.0},
	"KKlinker": {"art": 8, "bund": 1.0, "c_a": Vector3(0.285, 0.140, 0.088), "c_b": Vector3(0.085, 0.058, 0.052), "reihe": Vector2(0.077, 10.0), "stoss": Vector2(0.26, 0.0),
		"fuge": Vector2(0.005, 0.005), "fuge_dunkel": 0.25, "rau": 0.72, "schmutz": 0.5, "beule": 0.0},
	"KKlinkerH": {"art": 8, "bund": 1.0, "c_a": Vector3(0.360, 0.165, 0.088), "c_b": Vector3(0.150, 0.078, 0.055), "reihe": Vector2(0.077, 10.0), "stoss": Vector2(0.26, 0.0),
		"fuge": Vector2(0.005, 0.005), "fuge_dunkel": 0.25, "rau": 0.82, "schmutz": 0.9, "beule": 0.0},
	"KKlinkerD": {"art": 8, "bund": 1.0, "c_a": Vector3(0.068, 0.050, 0.050), "c_b": Vector3(0.036, 0.030, 0.034), "reihe": Vector2(0.077, 10.0), "stoss": Vector2(0.26, 0.0),
		"fuge": Vector2(0.005, 0.005), "fuge_dunkel": 0.20, "rau": 0.60, "schmutz": 0.4, "beule": 0.0},
	"KZiegelL": {"art": 8, "c_a": Vector3(0.440, 0.262, 0.130), "c_b": Vector3(0.300, 0.150, 0.072), "reihe": Vector2(0.077, 10.0), "stoss": Vector2(0.26, 0.0),
		"fuge": Vector2(0.006, 0.006), "fuge_dunkel": 0.30, "rau": 0.88, "schmutz": 0.9, "beule": 0.0},
	"KBand": {"c_a": Vector3(0.560, 0.480, 0.345), "c_b": Vector3(0.560, 0.480, 0.345), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(3.2, 0.0),
		"fuge": Vector2(0.0, 0.004), "fuge_dunkel": 0.35, "rau": 0.88, "schmutz": 0.9, "beule": 0.0},
	"KBetonB": {"c_a": Vector3(0.465, 0.415, 0.325), "c_b": Vector3(0.465, 0.415, 0.325), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.92, "schmutz": 1.3, "beule": 0.0},
	"KPutzF": {"c_a": Vector3(0.390, 0.345, 0.285), "c_b": Vector3(0.390, 0.345, 0.285), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.85, "schmutz": 0.4, "beule": 0.0},
	"KPutzD": {"c_a": Vector3(0.265, 0.238, 0.210), "c_b": Vector3(0.265, 0.238, 0.210), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.88, "schmutz": 0.4, "beule": 0.0},
	"KPutzW": {"c_a": Vector3(0.660, 0.655, 0.630), "c_b": Vector3(0.660, 0.655, 0.630), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.90, "schmutz": 0.7, "beule": 0.0},
	"KDachF": {"c_a": Vector3(0.115, 0.112, 0.106), "c_b": Vector3(0.115, 0.112, 0.106), "reihe": Vector2(1.0, 0.0), "stoss": Vector2(8.0, 0.0),
		"fuge": Vector2(0.02, 0.02), "fuge_dunkel": 0.25, "rau": 0.93, "schmutz": 1.1, "beule": 0.0},
	"KLamelleR": {"art": 5, "c_a": Vector3(0.105, 0.034, 0.029), "c_b": Vector3(0.105, 0.034, 0.029), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.36, 0.0), "rau": 0.5, "schmutz": 0.3, "beule": 0.0},
	# Gewerbehallen an der Fabrikstraße: Wandfarben nach dem Foto von 2010, Dachfarben nach dem Luftbild von 2025/2026
	"KTrapezS": {"art": 5, "c_a": Vector3(0.340, 0.365, 0.385), "c_b": Vector3(0.340, 0.365, 0.385), "reihe": Vector2(8.25, 20.3), "stoss": Vector2(0.267, 0.0), "rau": 0.38, "metall": 0.45, "schmutz": 0.7, "beule": 0.0},
	"KRaster": {"c_a": Vector3(0.185, 0.230, 0.160), "c_b": Vector3(0.185, 0.230, 0.160), "reihe": Vector2(1.57, 14.05), "stoss": Vector2(1.15, 0.0), "rau": 0.7, "fuge": Vector2(0.012, 0.010), "fuge_dunkel": 0.35, "schmutz": 1.4, "beule": 0.0},
	"KBlechN": {"art": 5, "c_a": Vector3(0.135, 0.138, 0.118), "c_b": Vector3(0.135, 0.138, 0.118), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.3, 0.0), "rau": 0.6, "schmutz": 0.9, "beule": 0.0},
	"KBlechG2": {"art": 5, "c_a": Vector3(0.300, 0.295, 0.255), "c_b": Vector3(0.300, 0.295, 0.255), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.3, 0.0), "rau": 0.6, "schmutz": 1.0, "beule": 0.0},
	"KBlechBe": {"art": 5, "c_a": Vector3(0.400, 0.355, 0.265), "c_b": Vector3(0.400, 0.355, 0.265), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.45, 0.0), "rau": 0.5, "schmutz": 0.7, "beule": 0.0},
	"KBlechW": {"art": 5, "c_a": Vector3(0.580, 0.600, 0.600), "c_b": Vector3(0.580, 0.600, 0.600), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.3, 0.0), "rau": 0.45, "schmutz": 0.6, "beule": 0.0},
	"KPutzS": {"c_a": Vector3(0.560, 0.540, 0.480), "c_b": Vector3(0.560, 0.540, 0.480), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.92, "schmutz": 1.8, "beule": 0.0},
	"KPutzBe": {"c_a": Vector3(0.470, 0.340, 0.205), "c_b": Vector3(0.470, 0.340, 0.205), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.0, 0.0), "rau": 0.92, "schmutz": 1.0, "beule": 0.0},
	"KDachZ": {"art": 5, "c_a": Vector3(0.330, 0.340, 0.340), "c_b": Vector3(0.330, 0.340, 0.340), "reihe": Vector2(6.0, 0.0), "stoss": Vector2(0.3, 0.0), "rau": 0.5, "metall": 0.35, "schmutz": 1.0, "beule": 0.0},
	"KDachRo": {"art": 5, "c_a": Vector3(0.150, 0.066, 0.042), "c_b": Vector3(0.150, 0.066, 0.042), "reihe": Vector2(6.0, 0.0), "stoss": Vector2(0.3, 0.0), "rau": 0.85, "schmutz": 1.8, "beule": 0.0},
	"KDachS": {"c_a": Vector3(0.042, 0.036, 0.035), "c_b": Vector3(0.042, 0.036, 0.035), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(1.0, 0.0), "rau": 0.92, "schmutz": 1.6, "beule": 0.0},
	"KDachW": {"art": 5, "c_a": Vector3(0.600, 0.590, 0.550), "c_b": Vector3(0.600, 0.590, 0.550), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.3, 0.0), "rau": 0.5, "schmutz": 0.8, "beule": 0.0},
	"KDachD": {"c_a": Vector3(0.085, 0.095, 0.100), "c_b": Vector3(0.085, 0.095, 0.100), "reihe": Vector2(1.0, 0.0), "stoss": Vector2(8.0, 0.0), "rau": 0.93, "fuge": Vector2(0.015, 0.015), "fuge_dunkel": 0.2, "schmutz": 1.0, "beule": 0.0},
	"KDachBe": {"art": 5, "c_a": Vector3(0.420, 0.390, 0.315), "c_b": Vector3(0.420, 0.390, 0.315), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(0.3, 0.0), "rau": 0.6, "schmutz": 0.9, "beule": 0.0},
	"KTorC": {"c_a": Vector3(0.580, 0.480, 0.270), "c_b": Vector3(0.580, 0.480, 0.270), "reihe": Vector2(50.0, 0.0), "stoss": Vector2(1.1, 0.0), "rau": 0.7, "fuge": Vector2(0.0, 0.010), "fuge_dunkel": 0.5, "schmutz": 1.0, "beule": 0.0},
	# Kraftwerk Mitte: Ziegel, Sandstein und Cortenstahl nach den Fotos vom 25. Juli 2026
	"KZiegelO": {"art": 8, "c_a": Vector3(0.420, 0.197, 0.091), "c_b": Vector3(0.312, 0.135, 0.064), "reihe": Vector2(0.077, -1.6), "stoss": Vector2(0.131, 0.0), "fuge": Vector2(0.0045, 0.0045), "fuge_dunkel": 0.45, "rau": 0.88, "schmutz": 1.1, "beule": 0.0, "ocker": Vector3(0.080, 0.160, 0.080)},
	"KZiegelR": {"art": 8, "c_a": Vector3(0.225, 0.078, 0.052), "c_b": Vector3(0.150, 0.050, 0.036), "reihe": Vector2(0.077, -1.6), "stoss": Vector2(0.131, 0.0), "fuge": Vector2(0.0045, 0.0045), "fuge_dunkel": 0.35, "rau": 0.85, "schmutz": 0.9, "beule": 0.0, "ocker": Vector3(0.120, 0.150, 0.080)},
	"KZiegelM": {"art": 8, "c_a": Vector3(0.300, 0.135, 0.075), "c_b": Vector3(0.135, 0.065, 0.048), "reihe": Vector2(0.077, -1.6), "stoss": Vector2(0.26, 0.0), "fuge": Vector2(0.0055, 0.0055), "fuge_dunkel": 0.25, "rau": 0.85, "schmutz": 0.7, "beule": 0.0, "bund": 1.0, "moertel": Vector3(0.400, 0.340, 0.260)},
	"KTurmB": {"art": 8, "c_a": Vector3(0.330, 0.215, 0.165), "c_b": Vector3(0.160, 0.088, 0.066), "reihe": Vector2(0.077, -1.6), "stoss": Vector2(0.26, 0.0), "fuge": Vector2(0.006, 0.006), "beule": 0.0, "fuge_dunkel": 0.25, "rau": 0.85, "schmutz": 0.5},
	"KStein": {"c_a": Vector3(0.135, 0.118, 0.094), "c_b": Vector3(0.135, 0.118, 0.094), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(1.15, 0.3), "fuge": Vector2(0.0, 0.006), "fuge_dunkel": 0.45, "rau": 0.94, "schmutz": 1.8, "beule": 0.0},
	"KSteinH": {"c_a": Vector3(0.430, 0.365, 0.262), "c_b": Vector3(0.430, 0.365, 0.262), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(1.15, 0.3), "fuge": Vector2(0.0, 0.005), "fuge_dunkel": 0.4, "rau": 0.92, "schmutz": 1.3, "beule": 0.0},
	"KTurmziegel": {"c_a": Vector3(0.330, 0.088, 0.040), "c_b": Vector3(0.265, 0.068, 0.032), "reihe": Vector2(0.17, 0.0), "stoss": Vector2(0.19, 0.0), "fuge": Vector2(0.012, 0.01), "fuge_dunkel": 0.45, "rau": 0.82, "schmutz": 0.9, "beule": 0.0},
	"KDachZi": {"c_a": Vector3(0.250, 0.086, 0.046), "c_b": Vector3(0.200, 0.068, 0.038), "reihe": Vector2(0.17, 0.0), "stoss": Vector2(0.21, 0.0), "fuge": Vector2(0.012, 0.01), "fuge_dunkel": 0.4, "rau": 0.86, "schmutz": 1.3, "beule": 0.0},
	"KDachM": {"art": 5, "c_a": Vector3(0.150, 0.162, 0.172), "c_b": Vector3(0.150, 0.162, 0.172), "reihe": Vector2(9.0, 0.0), "stoss": Vector2(0.5, 0.0), "rau": 0.48, "metall": 0.35, "schmutz": 0.8, "beule": 0.0},
	"KSimsW": {"c_a": Vector3(0.560, 0.525, 0.440), "c_b": Vector3(0.560, 0.525, 0.440), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(0.0, 0.0), "rau": 0.9, "schmutz": 1.4, "beule": 0.0},
	"KBetonR": {"c_a": Vector3(0.300, 0.295, 0.290), "c_b": Vector3(0.300, 0.295, 0.290), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(0.0, 0.0), "rau": 0.92, "schmutz": 1.5, "beule": 0.0},
	"KCorten": {"art": 9, "c_a": Vector3(0.190, 0.052, 0.022), "c_b": Vector3(0.150, 0.040, 0.019), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(1.33, 0.0), "fuge": Vector2(0.0, 0.008), "fuge_dunkel": 0.6, "rau": 0.86, "schmutz": 0.3, "beule": 0.6},
	"KCortenL": {"art": 10, "c_a": Vector3(0.190, 0.052, 0.022), "c_b": Vector3(0.150, 0.040, 0.019), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(1.33, 0.0), "fuge": Vector2(0.0, 0.008), "fuge_dunkel": 0.6, "rau": 0.86, "schmutz": 0.3, "beule": 0.0},
	"KKlinkerB": {"art": 8, "c_a": Vector3(0.066, 0.038, 0.033), "c_b": Vector3(0.042, 0.027, 0.024), "reihe": Vector2(0.077, -1.6), "stoss": Vector2(0.26, 0.0), "fuge": Vector2(0.0045, 0.0045), "fuge_dunkel": 0.25, "rau": 0.85, "schmutz": 0.8, "beule": 0.0, "bund": 1.0, "moertel": Vector3(0.300, 0.260, 0.210)},
	# Rollschicht aus stehenden Steinen: nur senkrechte Fugen im Abstand der Steindicke
	"KRollB": {"art": 8, "c_a": Vector3(0.066, 0.038, 0.033), "c_b": Vector3(0.042, 0.027, 0.024), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(0.077, 0.0), "fuge": Vector2(0.0, 0.005), "fuge_dunkel": 0.25, "rau": 0.85, "schmutz": 0.8, "beule": 0.0, "bund": 0.0, "moertel": Vector3(0.300, 0.260, 0.210)},
	"KZiegelS": {"art": 8, "c_a": Vector3(0.285, 0.078, 0.040), "c_b": Vector3(0.210, 0.058, 0.034), "reihe": Vector2(0.077, -1.6), "stoss": Vector2(0.26, 0.0), "fuge": Vector2(0.004, 0.004), "fuge_dunkel": 0.25, "rau": 0.85, "schmutz": 0.8, "beule": 0.0, "bund": 1.0, "moertel": Vector3(0.400, 0.280, 0.200), "ocker": Vector3(0.120, 0.150, 0.080)},
	"KPutzGr": {"c_a": Vector3(0.200, 0.255, 0.215), "c_b": Vector3(0.200, 0.255, 0.215), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(0.0, 0.0), "rau": 0.92, "schmutz": 0.7, "beule": 0.0},
	# Klinkermauer an der Könneritzstraße: alter, dunkel gewordener Teil und erneuerte Stücke an der Einfahrt
	"KMauerA": {"art": 11, "c_a": Vector3(0.215, 0.105, 0.068), "c_b": Vector3(0.070, 0.048, 0.042), "reihe": Vector2(0.077, 0.0), "stoss": Vector2(0.26, 0.0), "fuge": Vector2(0.0055, 0.0055), "moertel": Vector3(0.200, 0.165, 0.125), "rau": 0.88, "schmutz": 1.5, "beule": 0.0},
	"KMauerN": {"art": 11, "c_a": Vector3(0.350, 0.165, 0.095), "c_b": Vector3(0.220, 0.100, 0.065), "reihe": Vector2(0.077, 0.0), "stoss": Vector2(0.26, 0.0), "fuge": Vector2(0.0055, 0.0055), "moertel": Vector3(0.520, 0.450, 0.350), "rau": 0.86, "schmutz": 0.4, "beule": 0.0},
	# Villa nach der Sanierung: heller Putz und sandfarbene Rahmen, noch kaum verschmutzt
	"KPutzV": {"c_a": Vector3(0.610, 0.585, 0.520), "c_b": Vector3(0.610, 0.585, 0.520), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(0.0, 0.0), "rau": 0.94, "schmutz": 0.3, "beule": 0.0},
	"KSimsV": {"c_a": Vector3(0.590, 0.530, 0.420), "c_b": Vector3(0.590, 0.530, 0.420), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(0.0, 0.0), "rau": 0.9, "schmutz": 0.4, "beule": 0.0},
	"KSandF": {"c_a": Vector3(0.560, 0.500, 0.390), "c_b": Vector3(0.560, 0.500, 0.390), "reihe": Vector2(50.0, -10.0), "stoss": Vector2(0.0, 0.0), "rau": 0.90, "schmutz": 0.8, "beule": 0.0},
	"KProfilW": {"art": 5, "c_a": Vector3(0.600, 0.640, 0.590), "c_b": Vector3(0.600, 0.640, 0.590), "reihe": Vector2(2.35, 14.8), "stoss": Vector2(0.26, 0.0), "fuge": Vector2(0.02, 0.006), "fuge_dunkel": 0.5, "rau": 0.35, "schmutz": 0.4, "beule": 0.0},
	"KTorW": {"c_a": Vector3(0.640, 0.650, 0.640), "c_b": Vector3(0.640, 0.650, 0.640), "reihe": Vector2(0.50, 7.8), "stoss": Vector2(0.0, 0.0), "rau": 0.45, "schmutz": 0.6},
	"KTor": {"c_a": Vector3(0.460, 0.470, 0.440), "c_b": Vector3(0.460, 0.470, 0.440), "reihe": Vector2(0.50, 7.2), "stoss": Vector2(0.0, 0.0), "rau": 0.45, "schmutz": 0.8},
}

# Lamellenfelder: Farbe, Abstand, Tiefe
const LAMELLEN := {
	"KLamelleS": [Vector3(0.026, 0.025, 0.024), 0.165, 0.15],
	"KLamelleB": [Vector3(0.230, 0.200, 0.165), 0.150, 0.13],
	"KLamelleG": [Vector3(0.330, 0.320, 0.285), 0.170, 0.14],
	"KLamelleT": [Vector3(0.100, 0.105, 0.085), 0.120, 0.09],
}

const GLATTES := {
	"KBlech": [Color(0.470, 0.480, 0.450), 0.45, 0.0],
	"KBlechG": [Color(0.330, 0.330, 0.310), 0.60, 0.0],
	"KStahl": [Color(0.420, 0.430, 0.430), 0.42, 0.55],
	"KWeiss": [Color(0.660, 0.660, 0.640), 0.50, 0.0],
	"KCreme": [Color(0.560, 0.475, 0.340), 0.70, 0.0],
	"KBlende": [Color(0.470, 0.530, 0.620), 0.45, 0.0],
	"KRahmen": [Color(0.480, 0.545, 0.610), 0.42, 0.0],
	"KRahmenB": [Color(0.200, 0.280, 0.390), 0.42, 0.0],
	"KRing": [Color(0.090, 0.085, 0.078), 0.55, 0.35],
	"KDunkel": [Color(0.022, 0.023, 0.025), 0.70, 0.0],
	"KGlasD": [Color(0.030, 0.036, 0.040), 0.10, 0.0],
	"KTonne": [Color(0.500, 0.530, 0.540), 0.28, 0.0],
	"KRost": [Color(0.160, 0.165, 0.165), 0.60, 0.4],
	"KStahlW": [Color(0.600, 0.610, 0.590), 0.50, 0.0],
	"KStahlB": [Color(0.300, 0.285, 0.260), 0.40, 0.6],
	"KRot": [Color(0.480, 0.028, 0.022), 0.45, 0.0],
	"KPutzH": [Color(0.420, 0.398, 0.355), 0.93, 0.0],
	"KStahlB2": [Color(0.330, 0.420, 0.520), 0.45, 0.1],
	"KStahlP": [Color(0.170, 0.172, 0.168), 0.60, 0.2],
	"KLaermT": [Color(0.022, 0.038, 0.030), 0.60, 0.0],
	"KIsolier": [Color(0.170, 0.162, 0.148), 0.62, 0.15],
	"KStahlD": [Color(0.120, 0.125, 0.130), 0.55, 0.3],
	"KKranz": [Color(0.060, 0.135, 0.270), 0.55, 0.0],
	"KFensterW": [Color(0.640, 0.640, 0.615), 0.40, 0.0],
	"KLamRot": [Color(0.105, 0.034, 0.029), 0.50, 0.0],
	"KStahlF": [Color(0.024, 0.026, 0.028), 0.45, 0.2],
	"KDachT": [Color(0.030, 0.029, 0.028), 0.55, 0.2],
	"KGlasstein": [Color(0.300, 0.400, 0.360), 0.20, 0.0],
	"KTorB": [Color(0.160, 0.300, 0.440), 0.45, 0.0],
	"KRostF": [Color(0.230, 0.110, 0.055), 0.80, 0.0],
	"KStahlBl": [Color(0.022, 0.075, 0.300), 0.45, 0.1],
	"KRohrS": [Color(0.430, 0.430, 0.420), 0.35, 0.5],
	"KRohrB": [Color(0.170, 0.075, 0.048), 0.75, 0.0],
	"KStahlH": [Color(0.480, 0.520, 0.560), 0.45, 0.1],
	"KRahmenG": [Color(0.075, 0.070, 0.062), 0.45, 0.1],
	"KTorD": [Color(0.055, 0.075, 0.105), 0.50, 0.2],
	"KRahmenT": [Color(0.150, 0.180, 0.200), 0.40, 0.3],
	"KHolzR": [Color(0.110, 0.030, 0.022), 0.55, 0.0],
	"KBlechS": [Color(0.320, 0.300, 0.245), 0.60, 0.1],
	"KTorG": [Color(0.230, 0.235, 0.235), 0.55, 0.2],
	"KRahmenW": [Color(0.620, 0.640, 0.610), 0.40, 0.1],
	"KStrahler": [Color(0.300, 0.310, 0.310), 0.40, 0.3],
}

# 110-kV-Freileitung nach OSM (Mast, Richtung der Traversen aus den Nachbarmasten). Höhe des Fußes aus dem Geländemodell.
# Bauform nach vier Fotos: Gittermast mit zwei Traversen von je sechs Leitern, auf der oberen zwei Hörner für die Erdseile
const MASTEN := [Vector3(-1494.21, 7.35, 803.39), Vector3(-1242.25, 7.6, 790.40), Vector3(-1188.05, 5.0, 472.76), Vector3(-1139.13, 8.0, 154.66),
	Vector3(-1035.00, 8.0, 81.57), Vector3(-870.71, 8.0, -27.65)]
const MAST_BREITE := [[0.0, 4.2], [8.5, 3.65], [16.4, 3.0], [25.7, 2.45], [35.0, 1.55], [39.5, 1.28], [52.1, 1.15]]     # Höhe, halbe Breite
const TRAVERSEN := [39.5, 49.7]
const PHASEN := [-13.0, -9.1, -5.2, 5.2, 9.1, 13.0]

# Mauer an der Fabrikstraße, die der Efeu bedeckt
const EFEU_VON := Vector2(-1445.25, 844.13)
const EFEU_BIS := Vector2(-1378.82, 670.91)

# Dampf: Quelle, Zahl der Karten, Lebenszeit, Aufstieg, Abtrieb, Halbmesser, Dichte, Schein der Strahler bei Nacht
const DAMPF := [
	{"orte": [Vector3(-1341.5, 61.5, 642.5)], "zahl": 11, "dauer": 26.0, "hoehe": 62.0, "wind": Vector2(34.0, -30.0), "weite": Vector2(9.0, 30.0), "dichte": 0.50, "schein": 0.15},
	{"orte": [Vector3(-1567.55, 88.0, 928.45), Vector3(-1562.76, 88.0, 933.21), Vector3(-1557.93, 88.0, 937.74)], "zahl": 5, "dauer": 13.0, "hoehe": 24.0,
		"wind": Vector2(17.0, -15.0), "weite": Vector2(2.0, 8.5), "dichte": 0.26, "schein": 1.0},
]


static func daten(tile: Tile) -> void:
	if tile.city == null or not (tile.city as Dictionary).has("barriers") or not FileAccess.file_exists(KW_ORDNER + "hof.glb.import"):
		return
	tile.city["barriers"] = (tile.city["barriers"] as Array).filter(func(b) -> bool:
		var p := Vector2(b["pts"][0][0], b["pts"][0][1])
		return not KW_WEG_LINIEN.any(func(q: Vector2) -> bool: return q.distance_to(p) < 0.4))


static func nach(tile: Tile, noise: Texture2D) -> void:
	var hof := Node3D.new()
	hof.name = "LoebtauKraftwerkHof"
	var r := Rect2(Tile.center_of(tile.e_km, tile.n_km) - Vector2.ONE * Tile.SIZE * 0.5, Vector2.ONE * Tile.SIZE)
	_leitung(hof, r)
	_dampf(hof, noise, r)
	_efeu(hof, tile.terrain, r)
	if hof.get_child_count() > 0:
		tile.add_child(hof)
	else:
		hof.free()


func studio(noise: Texture2D) -> void:
	## Ausstattung ohne Kachel, nur für Studiobilder
	_leitung(self, Rect2(-3000, 200, 2000, 2000))
	_dampf(self, noise, Rect2(-3000, 200, 2000, 2000))
	_efeu(self, null, Rect2(-3000, 200, 2000, 2000))


static func _leitung(ziel: Node3D, r: Rect2) -> void:
	## Masten und Seile einer Kachel. Jedes Feld gehört zur Kachel seines ersten Mastes
	var stahl: Array = []
	var seile: Array = []
	var koerper := StaticBody3D.new()
	for i in MASTEN.size():
		var o: Vector3 = MASTEN[i]
		if not r.has_point(Vector2(o.x, o.z)):
			continue
		var quer := _quer(i)
		_mast(o, quer, stahl)
		for sx: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:
				var cs := CollisionShape3D.new()
				var b := BoxShape3D.new()
				b.size = Vector3(0.5, 6.0, 0.5)
				cs.shape = b
				cs.position = o + (quer * sx + Vector3(-quer.z, 0, quer.x) * sz) * 4.1 + Vector3.UP * 3.0
				koerper.add_child(cs)
		if i + 1 < MASTEN.size():
			_feld(i, seile)
		if i == 0:
			# Der erste Mast führt die Leiter senkrecht zu den Kabelendverschlüssen im Umspannwerk hinunter
			for y: float in TRAVERSEN:
				for q: float in PHASEN:
					var a := o + quer * q + Vector3.UP * y
					stahl.append([a, a + Vector3.DOWN * 2.0, 0.07])
					seile.append([a + Vector3.DOWN * 2.0, o + quer * q * 0.8 + Vector3(-2.5, 4.5, 0.0), 0.014])
	if stahl.is_empty():
		koerper.free()
		return
	ziel.add_child(koerper)
	for paar: Array in [[stahl, "Masten", Vector3(0.115, 0.125, 0.120)], [seile, "Seile", Vector3(0.055, 0.057, 0.060)]]:
		if (paar[0] as Array).is_empty():
			continue
		var mi := MeshInstance3D.new()
		mi.name = paar[1]
		mi.mesh = _stabnetz(paar[0])
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/loebtau_kraftwerk_stab.gdshader")
		m.set_shader_parameter("farbe", paar[2])
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 3500.0
		ziel.add_child(mi)


static func _quer(i: int) -> Vector3:
	## Richtung der Traversen: quer zur Winkelhalbierenden der beiden Felder
	var l := Vector3.ZERO
	if i > 0:
		l += (MASTEN[i] - MASTEN[i - 1] as Vector3).normalized()
	if i + 1 < MASTEN.size():
		l += (MASTEN[i + 1] - MASTEN[i] as Vector3).normalized()
	l.y = 0.0
	l = l.normalized()
	return Vector3(-l.z, 0.0, l.x)


static func _feld(i: int, seile: Array) -> void:
	var a: Vector3 = MASTEN[i]
	var b: Vector3 = MASTEN[i + 1]
	var laengs := Vector3(b.x - a.x, 0.0, b.z - a.z)
	var weite := laengs.length()
	laengs /= weite
	var paare: Array = []
	for y: float in TRAVERSEN:
		for q: float in PHASEN:
			var p := a + _quer(i) * q + Vector3.UP * y + laengs * 0.5
			var e := b + _quer(i + 1) * q + Vector3.UP * y - laengs * 0.5
			seile.append([p, p + laengs * 1.7 + Vector3.DOWN * 0.15, 0.075])          # Isolatoren
			seile.append([e, e - laengs * 1.7 + Vector3.DOWN * 0.15, 0.075])
			paare.append([p + laengs * 1.7 + Vector3.DOWN * 0.15, e - laengs * 1.7 + Vector3.DOWN * 0.15, 0.030, 0.013])
	for q: float in [-11.4, 11.4]:
		paare.append([a + _quer(i) * q + Vector3.UP * 54.1, b + _quer(i + 1) * q + Vector3.UP * 54.1, 0.024, 0.009])
	for s: Array in paare:
		var vor: Vector3 = s[0]
		var n := 14
		for k in range(1, n + 1):
			var t := float(k) / n
			var p := (s[0] as Vector3).lerp(s[1], t) + Vector3.DOWN * weite * float(s[2]) * 4.0 * t * (1.0 - t)
			seile.append([vor, p, s[3]])
			vor = p


static func _halb(y: float) -> float:
	for k in range(1, MAST_BREITE.size()):
		if y <= float(MAST_BREITE[k][0]):
			return remap(y, MAST_BREITE[k - 1][0], MAST_BREITE[k][0], MAST_BREITE[k - 1][1], MAST_BREITE[k][1])
	return float(MAST_BREITE[-1][1])


static func _mast(o: Vector3, quer: Vector3, st: Array) -> void:
	var lang := Vector3(-quer.z, 0.0, quer.x)
	var ecke := func(k: int, y: float) -> Vector3:
		var h := _halb(y)
		return o + quer * (h if k == 0 or k == 3 else -h) + lang * (h if k < 2 else -h) + Vector3.UP * y
	var stufen: Array[float] = [-0.6, 5.6]
	while stufen[-1] < 51.0:
		stufen.append(minf(stufen[-1] + _halb(stufen[-1]) * 1.05, 52.1))
	for i in stufen.size() - 1:
		var u := stufen[i]
		var v := stufen[i + 1]
		for k in 4:
			var a0: Vector3 = ecke.call(k, u)
			var a1: Vector3 = ecke.call(k, v)
			var b0: Vector3 = ecke.call((k + 1) % 4, u)
			var b1: Vector3 = ecke.call((k + 1) % 4, v)
			st.append([a0, a1, 0.12 if u < 30.0 else 0.09])
			st.append([a0, b1, 0.05])
			st.append([b0, a1, 0.05])
			if i == 0 or i % 6 == 0:
				st.append([a1, b1, 0.06])
				st.append([a1.lerp(b1, 0.5), b1.lerp(ecke.call((k + 2) % 4, v), 0.5), 0.045])
	for y: float in TRAVERSEN:
		var oben := y + 2.45
		for s: float in [-1.0, 1.0]:
			var vorn: Array = []
			for f: float in [-1.0, 1.0]:
				# zwei Fachwerkscheiben, die zur Spitze hin zusammenlaufen
				var fuss := func(q: float) -> Vector3: return o + quer * q * s + lang * f * lerpf(1.25, 0.35, q / 13.3) + Vector3.UP * y
				var kopf := func(q: float) -> Vector3: return o + quer * q * s + lang * f * lerpf(1.15, 0.30, q / 13.3) + Vector3.UP * oben
				st.append([fuss.call(0.0), fuss.call(13.3), 0.075])
				st.append([kopf.call(0.0), kopf.call(11.4), 0.06])
				st.append([kopf.call(11.4), fuss.call(13.3), 0.06])
				var kn := [1.2, 3.2, 5.2, 7.2, 9.2, 11.4]
				for n in kn.size() - 1:
					st.append([fuss.call(kn[n]) if n % 2 == 0 else kopf.call(kn[n]), kopf.call(kn[n + 1]) if n % 2 == 0 else fuss.call(kn[n + 1]), 0.045])
				vorn.append([fuss, kopf])
				if y > 45.0:
					var horn := o + quer * 11.4 * s + Vector3.UP * 54.2
					st.append([kopf.call(11.4), horn, 0.05])
					st.append([kopf.call(7.6), horn, 0.045])
			for q: float in [2.2, 5.2, 7.2, 9.1, 11.2, 13.0]:                        # Querstäbe zwischen den Scheiben
				st.append([vorn[0][0].call(q), vorn[1][0].call(q), 0.045])
				st.append([vorn[0][0].call(q), vorn[1][0].call(maxf(q - 2.0, 0.6)), 0.035])


static func _stabnetz(staebe: Array) -> ArrayMesh:
	## dreiseitige Prismen, UV2.x = Halbmesser für den Shader
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var u := PackedVector2Array()
	var idx := PackedInt32Array()
	for s: Array in staebe:
		var a: Vector3 = s[0]
		var b: Vector3 = s[1]
		var d := (b - a).normalized()
		var e := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
		var f := d.cross(e)
		var k := v.size()
		for i in 3:
			var w := e * cos(TAU * i / 3.0) + f * sin(TAU * i / 3.0)
			v.append(a + w * float(s[2]))
			v.append(b + w * float(s[2]))
			n.append(w)
			n.append(w)
			u.append(Vector2(s[2], 0))
			u.append(Vector2(s[2], 0))
		for i in 3:
			var p := k + i * 2
			var q := k + (i + 1) % 3 * 2
			idx.append_array([p, p + 1, q, q, p + 1, q + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_TEX_UV2] = u
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


static func _efeu(ziel: Node3D, gelaende: Terrain, r: Rect2) -> void:
	## Die Mauer an der Fabrikstraße ist dicht mit Efeu bewachsen, nur einzelne Tafeln liegen frei. Geschnittene Heckenstücke stehen
	## dafür flach gedrückt in der Mauerflucht; Gruppen von 27 m, damit nahe und ferne Netze getrennt schalten
	var a := EFEU_VON
	var weg := EFEU_BIS - EFEU_VON
	if not r.has_point(a):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 571835816
	var n := int(weg.length() / 0.85)
	var gruppe: Array = []
	for i in n:
		# Lücken in unregelmäßigen Abständen, sonst wirkt der Bewuchs wie eine Reihe einzelner Büsche
		if fmod(float(i) * 0.85 + 2.0 * sin(float(i) * 0.37), 23.0) > 1.6:
			var p := a + weg * ((float(i) + 0.5) / n)
			var y := gelaende.height_at(p.x, p.y) if gelaende != null else 7.6
			var hoch := rng.randf_range(1.95, 2.5)
			var b := Basis(Vector3.UP, -weg.angle() + (PI if rng.randf() < 0.5 else 0.0)).scaled_local(Vector3(rng.randf_range(1.15, 1.45), hoch, rng.randf_range(0.5, 0.7)))
			gruppe.append(Transform3D(b, Vector3(p.x, y - 0.05, p.y)))
		if gruppe.size() >= 32 or (i == n - 1 and not gruppe.is_empty()):
			GroundCover.add_shrubs(ziel, "hecke_a", gruppe, 15.0, 320.0)
			gruppe = []


static func _dampf(ziel: Node3D, noise: Texture2D, r: Rect2) -> void:
	for d: Dictionary in DAMPF:
		var orte: Array = d["orte"]
		if not r.has_point(Vector2(orte[0].x, orte[0].z)):
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = QuadMesh.new()
		mm.instance_count = orte.size() * int(d["zahl"])
		var rng := RandomNumberGenerator.new()
		rng.seed = 408
		var k := 0
		for ort: Vector3 in orte:
			var beginn := rng.randf()
			for i in int(d["zahl"]):
				var weg := float((d["weite"] as Vector2).x) * 0.35
				mm.set_instance_transform(k, Transform3D(Basis(), ort + Vector3(rng.randf_range(-weg, weg), 0.0, rng.randf_range(-weg, weg))))
				mm.set_instance_custom_data(k, Color(fposmod(beginn + (i + rng.randf_range(-0.2, 0.2)) / float(d["zahl"]), 1.0), rng.randf() * TAU, rng.randf_range(0.85, 1.15), d["schein"]))
				k += 1
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/loebtau_kraftwerk_dampf.gdshader")
		m.set_shader_parameter("noise_tex", noise)
		for nm: String in ["dauer", "hoehe", "wind", "weite", "dichte"]:
			m.set_shader_parameter(nm, d[nm])
		var mi := MultiMeshInstance3D.new()
		mi.name = "Dampf"
		mi.multimesh = mm
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = WEITE
		var w: Vector2 = d["wind"]
		var g := float((d["weite"] as Vector2).y) * 1.2
		var bb := AABB(orte[0], Vector3.ZERO)
		for ort: Vector3 in orte:
			bb = bb.expand(ort).expand(ort + Vector3(w.x, d["hoehe"], w.y))
		mi.custom_aabb = bb.grow(g)
		ziel.add_child(mi)


static func vor(tile: Tile, noise: Texture2D) -> void:
	var me := (load("res://scripts/loebtau_kraftwerk.gd") as GDScript).new() as Kirchen
	me.name = "LoebtauKraftwerk"
	me._noise = noise
	einbauen_liste(tile, noise, KW_BAUTEN, KW_ORDNER, me)


func _setzen(e: Dictionary, ordner := KW_ORDNER) -> void:
	_werkstoffe(_noise)
	super._setzen(e, ordner)


static func _werkstoffe(noise: Texture2D) -> void:
	_lock.lock()
	if not _mats.has("KHalle"):
		for nm: String in WAND:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/loebtau_kraftwerk_wand.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			for k: String in WAND[nm]:
				m.set_shader_parameter(k, WAND[nm][k])
			_mats[nm] = m
		for nm: String in LAMELLEN:
			var l := ShaderMaterial.new()
			l.shader = load("res://shaders/loebtau_kraftwerk_lamelle.gdshader")
			l.set_shader_parameter("noise_tex", noise)
			l.set_shader_parameter("farbe", LAMELLEN[nm][0])
			l.set_shader_parameter("teilung", LAMELLEN[nm][1])
			l.set_shader_parameter("tiefe", LAMELLEN[nm][2])
			_mats[nm] = l
		var zaun := ShaderMaterial.new()
		zaun.shader = load("res://shaders/loebtau_kraftwerk_zaun.gdshader")
		_mats["KZaun"] = zaun
		var tor := zaun.duplicate() as ShaderMaterial      # Torflügel aus der Ferne: weiße Stäbe alle 13 cm
		tor.set_shader_parameter("farbe", Vector3(0.66, 0.66, 0.64))
		tor.set_shader_parameter("stab", Vector4(0.13, 0.028, 0.0, 0.0))
		_mats["KZaunW"] = tor
		var geruest := zaun.duplicate() as ShaderMaterial  # Turmgerüst der Fabrikstraße 13 aus der Ferne: acht Stiele, Ringe alle 1,4 m
		geruest.set_shader_parameter("farbe", Vector3(0.024, 0.026, 0.028))
		geruest.set_shader_parameter("stab", Vector4(1.25, 0.15, 1.4, 0.12))
		_mats["KStahlG"] = geruest
		var staebe := zaun.duplicate() as ShaderMaterial   # Lamellen der Ostseite aus der Ferne
		staebe.set_shader_parameter("farbe", Vector3(0.105, 0.034, 0.029))
		staebe.set_shader_parameter("stab", Vector4(0.36, 0.11, 0.0, 0.0))
		_mats["KStabF"] = staebe
		for nm: String in GLATTES:
			var g: Array = GLATTES[nm]
			var s := StandardMaterial3D.new()
			s.albedo_color = (g[0] as Color).linear_to_srgb()
			s.roughness = g[1]
			s.metallic = g[2]
			_mats[nm] = s
	_lock.unlock()
