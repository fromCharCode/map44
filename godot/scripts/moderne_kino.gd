extends RefCounted
## Kinos an der St. Petersburger und der Prager Straße. Liste, Werkstoffe und Kartenanpassung für moderne.gd, Aufbau der Tabellen wie in
## moderne_altmarkt.gd. Höhe 0 der Modelle ist beim Kristallpalast der Vorplatz (im Spiel 1,78), beim Rundkino der Fußboden (2,47).

const Altmarkt := preload("res://scripts/moderne_altmarkt.gd")
const GID := "DESNATPU1000CE27"
const GRUPPE := "Kristallpalast"
const RK_GID := "DESNATPU1000FvrW"
const HELL := Vector3(1.0, 0.95, 0.84)                 # kühles Hallenlicht
const BLAU := Vector3(0.10, 0.30, 1.0)                 # Fluchttreppen hinter dem Gitter
const GELB := Vector3(1.0, 0.66, 0.16)
const STAHL := Color(0.46, 0.47, 0.47)
# Fernstufen: Das Raster läuft mit den schrägen Pfosten und Riegeln, die Texturachsen sind schon im Modell verzerrt (uflib.py, glashaut)
const FERN := {
	"UGlasN": {"teilung": 1.65, "pfosten": 0.115, "sprosse": 2.72, "sprosse_b": 0.075, "toenung": 0.24, "rahmen": STAHL,
		"geschoss": Vector4(-90.0, 90.0, 0.0, 0.0), "tiefe": 9.0, "wand": Vector3(2.0, 2.5, 2.4), "licht": Vector3(0.40, 0.39, 0.33)},
	"UGlasW": {"teilung": 1.65, "pfosten": 0.10, "sprosse": 2.72, "sprosse_b": 0.06, "toenung": 0.30, "rahmen": STAHL,
		"geschoss": Vector4(-90.0, 90.0, 0.0, 0.0), "tiefe": 6.0, "wand": Vector3(1.65, 2.1, 2.0), "licht": Vector3(0.40, 0.39, 0.33)},
	"UGlasDunkel": {"teilung": 1.65, "pfosten": 0.09, "sprosse": 2.4, "sprosse_b": 0.06, "toenung": 0.40, "rahmen": Color(0.30, 0.31, 0.31),
		"geschoss": Vector4(-90.0, 90.0, 0.0, 0.0), "tiefe": 6.0, "wand": Vector3(0.95, 1.2, 1.15), "licht": Vector3(0.40, 0.39, 0.33)},
	"UDachglasF": {"teilung": 1.667, "pfosten": 0.15, "sprosse": 1.047, "sprosse_b": 0.10, "toenung": 0.22, "rahmen": Color(0.70, 0.71, 0.71),
		"geschoss": Vector4(-90.0, 90.0, 0.0, 0.0), "tiefe": 6.0, "wand": Vector3(2.8, 3.4, 3.3), "licht": Vector3(0.25, 0.24, 0.20)},
}

# Rundkino: Erdgeschoss mit vier Scheiben zwischen den Säulen, Fensterband im Obergeschoss hinter den Gittern, Eingangstüren im Durchgang
const RK_RAHMEN := Color(0.36, 0.37, 0.37)
const RK_FERN := {
	"RkGlasE": {"teilung": 0.929, "pfosten": 0.07, "riegel": [[-0.02, 0.08], [0.92, 0.99], [2.46, 2.56]], "toenung": 0.24, "rahmen": RK_RAHMEN,
		"geschoss": Vector4(0.0, 2.57, 0.0, 0.0), "tiefe": 4.4, "wand": Vector3(0.50, 0.48, 0.43), "licht": HELL},
	"RkGlasO": {"teilung": 1.086, "pfosten": 0.09, "riegel": [[-0.02, 0.06], [0.50, 0.57], [1.81, 1.90]], "toenung": 0.24, "rahmen": RK_RAHMEN,
		"geschoss": Vector4(-0.96, 2.17, 0.0, 0.0), "tiefe": 3.4, "wand": Vector3(0.50, 0.48, 0.43), "licht": HELL},
	"UGlasN": {"teilung": 0.90, "pfosten": 0.10, "riegel": [[-0.02, 0.06], [2.10, 2.20], [2.46, 2.56]], "toenung": 0.24, "rahmen": RK_RAHMEN,
		"geschoss": Vector4(0.0, 2.57, 0.0, 0.0), "tiefe": 4.1, "wand": Vector3(0.60, 0.18, 0.06), "licht": HELL},
}

# gegen: Zeilen der St. Petersburger Straße im Süden und Osten, die Prager Zeile im Westen, der Vorplatz mit dem Rundkino im Norden
const GEGEN := [Vector4(62.0, 75.0, 88.0, 62.0), Vector4(24.0, 31.0, 20.0, 25.0)]
# Rundkino: Wohnzeile im Süden, Prager Zeile im Westen, Kaufhaus im Norden, St. Petersburger Straße im Osten
const RK_GEGEN := [Vector4(38.0, 18.0, 20.0, 37.0), Vector4(34.0, 17.0, 20.0, 26.0)]
# Vom Vorplatz blickt man quer durch die Halle, und das Nahmodell ist klein. Es bleibt deshalb länger stehen als sonst
const STUFEN := Vector2(210.0, 480.0)
const BAUTEN := [
	{"file": "uf_kristall.glb", "x": 478.710, "y": 1.78, "z": 700.474, "yaw": 50.7380, "name": "KristallpalastHalle", "gruppe": GRUPPE, "gids": [GID], "gegen": GEGEN, "fern": FERN, "stufen": STUFEN},
	{"file": "uf_beton.glb", "x": 495.511, "y": 1.78, "z": 714.208, "yaw": 50.7380, "name": "KristallpalastRiegel", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": STUFEN},
	{"file": "uf_gitter.glb", "x": 504.119, "y": 1.78, "z": 719.952, "yaw": 50.7380, "name": "KristallpalastGitter", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": STUFEN},
	{"file": "rundkino.glb", "x": 460.42, "y": 2.47, "z": 617.13, "yaw": 0.0, "name": "Rundkino", "gruppe": "Rundkino", "gids": [RK_GID], "gegen": RK_GEGEN, "fern": RK_FERN, "stufen": Vector2(110.0, 280.0)},
]

const FLAECHEN := {}

# [Farbe linear, Rauheit, Metall]
const EINFACH := {
	"UFuge": [Color(0.040, 0.041, 0.042), 0.80, 0.0],
	"USchatten": [Color(0.020, 0.020, 0.020), 0.90, 0.0],
	"USitz": [Color(0.030, 0.031, 0.034), 0.50, 0.0],
	"RkHecke": [Color(0.040, 0.092, 0.020), 0.80, 0.0, {"laub": true}],
	"RkSchirm": [Color(0.640, 0.580, 0.440), 0.85, 0.0, {"laub": true}],
	"RkMarkise": [Color(0.360, 0.022, 0.016), 0.80, 0.0, {"laub": true}],
	"RkErde": [Color(0.058, 0.042, 0.028), 0.95, 0.0],
	"RkScheibe": [Color(0.022, 0.027, 0.029), 0.08, 0.0],
}

# Räume hinter klarem Glas (moderne_innen.gdshader): [Farbe linear, Muster, Rauheit]
const INNEN := {
	"UBoden": [Color(0.300, 0.292, 0.272), 2, 0.32, {"lampe": HELL}],
	"UBetonI": [Color(0.480, 0.466, 0.420), 0, 0.84, {"lampe": HELL}],
	"UOrange": [Color(0.640, 0.105, 0.022), 0, 0.60, {"lampe": HELL}],
	"UINacht": [Color(0.020, 0.022, 0.030), 0, 0.60, {"lampe": HELL}],
	"UIDecke": [Color(0.620, 0.612, 0.585), 0, 0.90, {"lampe": HELL}],
	"UIWand": [Color(0.560, 0.540, 0.490), 0, 0.85, {"lampe": HELL}],
	"UTheke": [Color(0.075, 0.080, 0.090), 0, 0.35, {"lampe": HELL}],
	"UILicht": [Color(0.800, 0.780, 0.720), 5, 0.60, {"lampe": HELL}],
	"USchirm": [Color(0.100, 0.200, 0.700), 5, 0.30, {"lampe": Vector3(0.12, 0.32, 1.0), "leucht": 2.2}],
	"RkVorhang": [Color(0.560, 0.530, 0.440), 4, 0.90, {"lampe": HELL}],
	"RkStoff": [Color(0.340, 0.230, 0.150), 4, 0.90, {"lampe": HELL}],
	"RkFolie": [Color(0.440, 0.018, 0.014), 0, 0.45, {"lampe": HELL}],
	"RkMilch": [Color(0.700, 0.720, 0.710), 0, 0.60, {"lampe": HELL}],
	"RkGelaender": [Color(0.600, 0.600, 0.580), 0, 0.50, {"lampe": HELL}],
	"UHandlicht": [Color(0.800, 0.620, 0.260), 5, 0.40, {"lampe": GELB, "leucht": 7.0}],
}

# Beton, Bleche und Beläge (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	"UBeton": [Color(0.435, 0.412, 0.362), 0.86, 0.0, 0.50, 10, {"platte": Vector2(2.60, 1.34), "fuge": 0.006, "wechsel": 0.07, "versatz": 0.0, "lampe": HELL}],
	"UBetonG": [Color(0.385, 0.366, 0.322), 0.88, 0.0, 0.75, 0, {}],
	"UKrone": [Color(0.205, 0.195, 0.172), 0.92, 0.0, 0.90, 0, {}],
	"UDachbahn": [Color(0.360, 0.365, 0.362), 0.88, 0.0, 0.60, 1, {"platte": Vector2(2.0, 9.0), "fuge": 0.010, "wechsel": 0.04, "versatz": 0.0}],
	"UFolie": [Color(0.680, 0.690, 0.700), 0.55, 0.0, 0.45, 1, {"platte": Vector2(1.6, 12.0), "fuge": 0.010, "wechsel": 0.02, "versatz": 0.0}],
	"UGeraet": [Color(0.620, 0.630, 0.620), 0.50, 0.0, 0.30, 0, {}],
	"ULueftung": [Color(0.160, 0.166, 0.172), 0.55, 0.3, 0.25, 1, {"platte": Vector2(60.0, 0.11), "fuge": 0.035, "wechsel": 0.0, "versatz": 0.0}],
	"UTuer": [Color(0.210, 0.225, 0.240), 0.50, 0.2, 0.20, 0, {}],
	"UStahl": [Color(0.500, 0.512, 0.512), 0.42, 0.45, 0.14, 0, {"lampe": HELL}],
	"UStahlD": [Color(0.130, 0.136, 0.140), 0.52, 0.40, 0.25, 0, {}],
	"UStoss": [Color(0.520, 0.532, 0.532), 0.46, 0.50, 0.25, 0, {}],
	"UZacke": [Color(0.058, 0.061, 0.065), 0.55, 0.40, 0.30, 0, {}],
	"UKante": [Color(0.400, 0.412, 0.418), 0.40, 0.60, 0.14, 0, {"lampe": HELL}],
	"UFalte": [Color(0.075, 0.081, 0.086), 0.40, 0.45, 0.10, 0, {}],
	"UBlechD": [Color(0.182, 0.190, 0.196), 0.42, 0.45, 0.12, 0, {}],
	"UBlech": [Color(0.430, 0.444, 0.446), 0.50, 0.15, 0.50, 1, {"platte": Vector2(1.45, 3.0), "fuge": 0.006, "wechsel": 0.12, "versatz": 0.0, "lampe": HELL}],
	"UBlechB": [Color(0.430, 0.444, 0.446), 0.50, 0.15, 0.40, 1, {"platte": Vector2(1.45, 3.0), "fuge": 0.006, "wechsel": 0.12, "versatz": 0.0, "lampe": BLAU}],
	"UStufe": [Color(0.340, 0.334, 0.312), 0.82, 0.0, 0.40, 0, {"lampe": HELL}],
	"UStufeB": [Color(0.340, 0.334, 0.312), 0.82, 0.0, 0.40, 0, {"lampe": BLAU}],
	"URahmenHell": [Color(0.660, 0.670, 0.665), 0.40, 0.10, 0.08, 0, {}],
	"USprosse": [Color(0.740, 0.750, 0.750), 0.38, 0.0, 0.15, 0, {}],
	"UDachblech": [Color(0.450, 0.458, 0.462), 0.42, 0.60, 0.25, 1, {"platte": Vector2(0.60, 60.0), "fuge": 0.012, "wechsel": 0.03, "versatz": 0.0}],
	"UTraufe": [Color(0.580, 0.600, 0.630), 0.36, 0.50, 0.12, 0, {}],
	"UUntersicht": [Color(0.360, 0.365, 0.368), 0.55, 0.30, 0.10, 0, {}],
	"UTrichter": [Color(0.250, 0.128, 0.060), 0.42, 0.30, 0.10, 0, {"lampe": Vector3(1.0, 0.74, 0.42)}],
	"USaeule": [Color(0.470, 0.510, 0.545), 0.45, 0.10, 0.25, 0, {}],
	"ULamelle": [Color(0.640, 0.652, 0.648), 0.50, 0.10, 0.06, 0, {"lampe": HELL}],
	"UWelle": [Color(0.400, 0.410, 0.408), 0.48, 0.40, 0.10, 1, {"platte": Vector2(0.15, 60.0), "fuge": 0.045, "wechsel": 0.0, "versatz": 0.0, "lampe": HELL}],
	"UTerrasse": [Color(0.330, 0.318, 0.290), 0.86, 0.0, 0.55, 1, {"platte": Vector2(2.40, 1.60), "fuge": 0.009, "wechsel": 0.08, "versatz": 0.0}],
	"UStein": [Color(0.450, 0.418, 0.352), 0.86, 0.0, 0.55, 1, {"platte": Vector2(1.60, 60.0), "fuge": 0.007, "wechsel": 0.07, "versatz": 0.0}],
	# Rundkino. Die Fluter am Fuß der weißen Kassettenstreifen färben den Zylinder nachts blau
	"RkStreifen": [Color(0.680, 0.668, 0.630), 0.34, 0.0, 0.22, 0, {"lampe": BLAU}],
	"RkStreifenF": [Color(0.680, 0.668, 0.630), 0.34, 0.0, 0.22, 1, {"platte": Vector2(60.0, 0.80), "fuge": 0.014, "wechsel": 0.0, "versatz": 0.0, "lampe": BLAU}],
	"RkFlanke": [Color(0.530, 0.522, 0.492), 0.45, 0.0, 0.25, 0, {"lampe": BLAU}],
	"RkSchiene": [Color(0.060, 0.058, 0.055), 0.70, 0.20, 0.30, 0, {"lampe": BLAU}],
	"RkSaalwand": [Color(0.026, 0.019, 0.015), 0.92, 0.0, 0.40, 0, {"lampe": BLAU}],
	"RkBlende": [Color(0.500, 0.435, 0.310), 0.55, 0.10, 0.45, 1, {"platte": Vector2(0.42, 60.0), "fuge": 0.012, "wechsel": 0.07, "versatz": 0.0}],
	"RkRand": [Color(0.480, 0.430, 0.330), 0.55, 0.15, 0.45, 1, {"platte": Vector2(0.84, 60.0), "fuge": 0.014, "wechsel": 0.05, "versatz": 0.0}],
	"RkHaut": [Color(0.620, 0.585, 0.540), 0.80, 0.0, 0.45, 1, {"platte": Vector2(1.0, 60.0), "fuge": 0.012, "wechsel": 0.02, "versatz": 0.0}],
	"RkFlicken": [Color(0.130, 0.115, 0.100), 0.85, 0.0, 0.10, 0, {}],
	"RkPutz": [Color(0.052, 0.036, 0.026), 0.93, 0.0, 0.45, 0, {"lampe": HELL}],
	"RkRahmen": [Color(0.250, 0.242, 0.232), 0.46, 0.45, 0.22, 0, {}],
	"RkMast": [Color(0.082, 0.062, 0.050), 0.65, 0.0, 0.25, 0, {}],
	"RkAttika": [Color(0.420, 0.428, 0.425), 0.48, 0.45, 0.45, 1, {"platte": Vector2(2.60, 60.0), "fuge": 0.010, "wechsel": 0.05, "versatz": 0.0}],
	"RkZink": [Color(0.380, 0.390, 0.392), 0.45, 0.55, 0.30, 0, {}],
	"RkKies": [Color(0.085, 0.082, 0.062), 0.95, 0.0, 0.95, 0, {"lampe": BLAU}],
	"RkAlu": [Color(0.420, 0.426, 0.424), 0.42, 0.40, 0.12, 0, {"lampe": HELL}],
	"RkStein": [Color(0.034, 0.038, 0.036), 0.20, 0.0, 0.14, 1, {"platte": Vector2(60.0, 0.62), "fuge": 0.005, "wechsel": 0.10, "versatz": 0.0, "lampe": HELL}],
	"RkKlinker": [Color(0.250, 0.160, 0.100), 0.75, 0.0, 0.25, 1, {"platte": Vector2(0.24, 0.071), "fuge": 0.009, "wechsel": 0.24, "versatz": 0.5, "lampe": HELL}],
	"RkUntersicht": [Color(0.330, 0.312, 0.275), 0.85, 0.0, 0.30, 0, {"lampe": HELL}],
	"RkSoffitte": [Color(0.680, 0.675, 0.655), 0.85, 0.0, 0.14, 0, {"lampe": HELL}],
	"RkBelag": [Color(0.250, 0.242, 0.225), 0.60, 0.0, 0.40, 1, {"platte": Vector2(0.60, 0.60), "fuge": 0.005, "wechsel": 0.08, "versatz": 0.0, "lampe": HELL}],
	"RkPflaster": [Color(0.128, 0.132, 0.134), 0.74, 0.0, 0.45, 1, {"platte": Vector2(1.10, 0.30), "fuge": 0.007, "wechsel": 0.26, "versatz": 0.5}],
	"RkStufe": [Color(0.400, 0.378, 0.335), 0.84, 0.0, 0.55, 1, {"platte": Vector2(1.80, 60.0), "fuge": 0.007, "wechsel": 0.10, "versatz": 0.0}],
	"RkMauer": [Color(0.335, 0.292, 0.212), 0.88, 0.0, 0.70, 1, {"platte": Vector2(1.10, 0.42), "fuge": 0.009, "wechsel": 0.22, "versatz": 0.5}],
	"RkBeet": [Color(0.155, 0.092, 0.070), 0.88, 0.0, 0.50, 1, {"platte": Vector2(1.20, 0.17), "fuge": 0.010, "wechsel": 0.22, "versatz": 0.5}],
	"RkWeiss": [Color(0.720, 0.722, 0.710), 0.45, 0.0, 0.25, 0, {}],
	# Großplakate, nachts von den Strahlern an den Auslegern beleuchtet
	"UPRot": [Color(0.480, 0.022, 0.016), 0.50, 0.0, 0.06, 0, {}],
	"UPBlau": [Color(0.022, 0.105, 0.400), 0.50, 0.0, 0.06, 0, {}],
	"UPGelb": [Color(0.720, 0.490, 0.030), 0.50, 0.0, 0.06, 0, {}],
	"UPNacht": [Color(0.010, 0.012, 0.028), 0.50, 0.0, 0.06, 0, {}],
	"UPTuerkis": [Color(0.030, 0.250, 0.250), 0.50, 0.0, 0.06, 0, {}],
	"UPSand": [Color(0.560, 0.370, 0.190), 0.50, 0.0, 0.06, 0, {}],
	"UPViolett": [Color(0.105, 0.032, 0.180), 0.50, 0.0, 0.06, 0, {}],
	"UPOrange": [Color(0.640, 0.155, 0.018), 0.50, 0.0, 0.06, 0, {}],
	"UPWeiss": [Color(0.720, 0.715, 0.690), 0.50, 0.0, 0.06, 0, {}],
}

# [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"ULampe": [Color(0.70, 0.69, 0.65), Color(1.0, 0.94, 0.84), 0.0, 9.0],
	"RkFluter": [Color(0.40, 0.42, 0.44), Color(0.14, 0.36, 1.0), 0.0, 14.0],
	"RkDisplay": [Color(0.010, 0.018, 0.030), Color(0.04, 0.22, 0.50), 0.10, 0.45],
	"UNotlicht": [Color(0.020, 0.260, 0.080), Color(0.10, 1.0, 0.35), 0.4, 1.6],
	"UBuchstabe": [Color(0.040, 0.105, 0.480), Color(0.09, 0.24, 1.0), 0.0, 1.8],
	"UBuchstabeG": [Color(0.420, 0.432, 0.450), Color(0.85, 0.92, 1.0), 0.0, 0.5],
	"UPRotL": [Color(0.480, 0.022, 0.016), Color(0.95, 0.05, 0.03), 0.12, 0.8],
	"UPBlauL": [Color(0.022, 0.105, 0.400), Color(0.05, 0.26, 0.95), 0.12, 0.8],
	"UPGelbL": [Color(0.720, 0.490, 0.030), Color(1.0, 0.72, 0.10), 0.12, 1.0],
	"UPNachtL": [Color(0.010, 0.012, 0.028), Color(0.10, 0.12, 0.30), 0.05, 0.2],
	"UPTuerkisL": [Color(0.030, 0.250, 0.250), Color(0.08, 0.70, 0.70), 0.12, 0.8],
	"UPSandL": [Color(0.560, 0.370, 0.190), Color(1.0, 0.74, 0.44), 0.12, 1.0],
	"UPViolettL": [Color(0.105, 0.032, 0.180), Color(0.42, 0.12, 0.80), 0.12, 0.6],
	"UPOrangeL": [Color(0.640, 0.155, 0.018), Color(1.0, 0.32, 0.05), 0.12, 0.9],
	"UPWeissL": [Color(0.720, 0.715, 0.690), Color(1.0, 0.97, 0.90), 0.15, 1.3],
}
const KLAR := {
	"UGlas": {"toenung": 0.02, "spiegel": 1.0, "durch": Vector3(0.62, 0.79, 0.77)},
	"UGlasDach": {"toenung": 0.02, "spiegel": 1.0, "durch": Vector3(0.70, 0.85, 0.83)},
}
const DURCHSICHTIG := ["UGlasN", "UGlasW", "UGlasDunkel", "UDachglasF", "UMasche", "RkGlasE", "RkGlasO"]
# Gitterroste vor der Straßenseite und Drahtgeflecht der Tore (moderne_gitter.gdshader)
const GITTER := {
	"UGitter": {"farbe": Vector3(0.165, 0.172, 0.176)},
	"UMasche": {"farbe": Vector3(0.300, 0.308, 0.312), "teilung": 0.10, "dick": 0.006, "tief": 0.006, "quer": 0.05, "quer_d": 0.005, "quer_t": 0.005, "feld": Vector4.ZERO},
}

const MITTE := Vector2(493.14, 709.68)
const UMRISS: Array[Vector2] = [Vector2(480.37, 749.49), Vector2(491.72, 737.33), Vector2(496.47, 741.47), Vector2(512.30, 722.12), Vector2(511.91, 721.80), Vector2(526.34, 704.15),
	Vector2(524.71, 702.82), Vector2(533.00, 692.67), Vector2(513.41, 676.66), Vector2(507.78, 683.55), Vector2(503.05, 681.75), Vector2(500.28, 681.04), Vector2(489.34, 680.36),
	Vector2(481.25, 679.04), Vector2(478.05, 681.85), Vector2(475.70, 693.88), Vector2(476.50, 722.30), Vector2(474.82, 731.78), Vector2(473.13, 731.95)]
const ORT := {"gid": GID, "gids": [GID], "umriss": UMRISS, "boeden": [
	# Halle und Riegel, mit Auslauf zum Vorplatz
	[[Vector2(487.45, 730.87), Vector2(476.69, 722.07), Vector2(475.70, 693.88), Vector2(478.12, 681.91), Vector2(481.27, 679.32), Vector2(489.34, 680.36), Vector2(500.22, 681.12), Vector2(502.97, 681.69), Vector2(505.26, 685.37), Vector2(509.80, 684.56), Vector2(519.09, 692.15)], 1.78, 2.5],
	# Terrasse und Freitreppe
	[[Vector2(479.37, 735.37), Vector2(482.63, 735.97), Vector2(487.55, 736.11), Vector2(491.63, 737.13), Vector2(493.02, 735.42), Vector2(496.12, 737.95), Vector2(510.36, 720.53), Vector2(511.68, 721.61), Vector2(518.70, 713.01), Vector2(517.15, 711.75), Vector2(530.38, 695.57), Vector2(525.42, 691.52), Vector2(527.64, 688.81), Vector2(513.32, 677.10), Vector2(476.61, 722.01), Vector2(475.04, 731.83)], 1.78],
	[[Vector2(491.44, 737.36), Vector2(496.47, 741.47), Vector2(512.30, 722.12), Vector2(510.36, 720.53), Vector2(496.12, 737.95), Vector2(493.02, 735.42)], 1.12],
	# Gehweg vor der Stützmauer, dann die Ostrampe in vier Streifen
	[[Vector2(511.44, 721.42), Vector2(525.87, 703.77), Vector2(527.27, 704.90), Vector2(512.84, 722.56)], 1.12],
	[[Vector2(516.92, 711.56), Vector2(518.76, 709.31), Vector2(520.54, 710.77), Vector2(518.70, 713.01)], 1.59],
	[[Vector2(518.76, 709.31), Vector2(520.59, 707.07), Vector2(522.37, 708.52), Vector2(520.54, 710.77)], 1.41],
	[[Vector2(520.59, 707.07), Vector2(522.49, 704.75), Vector2(524.27, 706.20), Vector2(522.37, 708.52)], 1.22],
	[[Vector2(522.49, 704.75), Vector2(524.32, 702.50), Vector2(526.11, 703.96), Vector2(524.27, 706.20)], 1.03],
	# Straßenseite östlich der Rampe, Stufen nach Nordosten und Fuß der Sockelmauer
	[[Vector2(524.32, 702.50), Vector2(527.30, 698.86), Vector2(530.09, 701.14), Vector2(527.11, 704.78)], 1.02],
	[[Vector2(527.30, 698.86), Vector2(530.15, 695.38), Vector2(532.93, 697.66), Vector2(530.09, 701.14)], 0.93],
	[[Vector2(525.56, 691.50), Vector2(528.22, 688.25), Vector2(535.50, 694.20), Vector2(532.78, 697.53)], 0.72],
	[[Vector2(523.13, 685.64), Vector2(524.27, 684.24), Vector2(528.53, 687.72), Vector2(527.39, 689.12)], 0.95],
	[[Vector2(518.48, 681.84), Vector2(519.62, 680.44), Vector2(524.27, 684.24), Vector2(523.13, 685.64)], 1.15],
	# Westrampe
	[[Vector2(480.37, 749.49), Vector2(491.57, 737.20), Vector2(487.55, 736.11), Vector2(479.12, 746.43)], 1.16],
	[[Vector2(487.55, 736.11), Vector2(483.26, 735.99), Vector2(477.65, 742.85), Vector2(479.12, 746.43)], 1.29],
	[[Vector2(483.26, 735.99), Vector2(482.63, 735.97), Vector2(479.37, 735.37), Vector2(476.18, 739.28), Vector2(477.65, 742.85)], 1.42],
	[[Vector2(479.37, 735.37), Vector2(476.59, 733.09), Vector2(474.63, 735.49), Vector2(476.18, 739.28)], 1.54],
	[[Vector2(476.59, 733.09), Vector2(475.04, 731.83), Vector2(473.35, 732.00), Vector2(473.25, 732.12), Vector2(474.63, 735.49)], 1.67],
]}


# Rundkino: der Kreis des Obergeschosses, davor Terrasse, Stufen und Rampen
const RK_UMRISS: Array[Vector2] = [Vector2(458.63, 591.49), Vector2(455.08, 591.99), Vector2(451.63, 592.98), Vector2(448.35, 594.44), Vector2(445.31, 596.34), Vector2(442.57, 598.64),
	Vector2(440.17, 601.31), Vector2(438.16, 604.28), Vector2(436.59, 607.50), Vector2(435.48, 610.91), Vector2(434.86, 614.44), Vector2(434.74, 618.03),
	Vector2(435.11, 621.59), Vector2(435.98, 625.07), Vector2(437.32, 628.40), Vector2(439.11, 631.50), Vector2(435.30, 634.07), Vector2(436.98, 636.33),
	Vector2(438.86, 638.42), Vector2(440.92, 640.32), Vector2(443.15, 642.03), Vector2(445.53, 643.52), Vector2(448.04, 644.79), Vector2(450.66, 645.81),
	Vector2(450.88, 645.15), Vector2(453.57, 645.93), Vector2(456.31, 646.44), Vector2(459.09, 646.70), Vector2(461.89, 646.69), Vector2(464.67, 646.42),
	Vector2(467.41, 645.89), Vector2(470.09, 645.11), Vector2(472.69, 644.07), Vector2(475.17, 642.79), Vector2(477.52, 641.29), Vector2(478.92, 642.23),
	Vector2(486.32, 633.63), Vector2(485.14, 630.28), Vector2(486.25, 627.94), Vector2(487.13, 625.52), Vector2(487.79, 623.02), Vector2(488.22, 620.47),
	Vector2(488.41, 617.90), Vector2(488.36, 615.32), Vector2(488.08, 612.75), Vector2(489.66, 612.50), Vector2(489.03, 609.54), Vector2(488.11, 606.67),
	Vector2(486.90, 603.90), Vector2(485.41, 601.27), Vector2(483.67, 598.80), Vector2(481.68, 596.53), Vector2(479.47, 594.47), Vector2(477.06, 592.65),
	Vector2(474.48, 591.08), Vector2(471.75, 589.78), Vector2(472.42, 588.17), Vector2(469.69, 587.18), Vector2(466.88, 586.45), Vector2(464.02, 585.99),
	Vector2(461.13, 585.79), Vector2(458.23, 585.86)]
const ORTE := [
	{"gid": RK_GID, "gids": [RK_GID], "umriss": RK_UMRISS, "treppe": [Vector2(416.42, 629.08), Vector2(439.12, 636.57)], "boeden": [
		# Vorplatz im Norden und Westen, eben bis unter das Haus
		[[Vector2(460.42, 617.13), Vector2(458.47, 589.20), Vector2(454.60, 589.74), Vector2(450.84, 590.82), Vector2(447.27, 592.41), Vector2(443.96, 594.48), Vector2(440.97, 596.99), Vector2(438.36, 599.89), Vector2(436.17, 603.13), Vector2(434.46, 606.64), Vector2(433.25, 610.36), Vector2(432.57, 614.20), Vector2(432.44, 618.11), Vector2(432.85, 621.99), Vector2(433.79, 625.78), Vector2(435.25, 629.40), Vector2(437.21, 632.79)], 2.47, 2.5],
		# Boden des Hauses und der Terrasse bis knapp vor ihren Rand
		[[Vector2(460.42, 617.13), Vector2(438.12, 632.17), Vector2(440.39, 635.08), Vector2(443.03, 637.66), Vector2(446.01, 639.84), Vector2(449.25, 641.60), Vector2(452.70, 642.90), Vector2(456.30, 643.71), Vector2(459.98, 644.03), Vector2(463.67, 643.83), Vector2(467.29, 643.14), Vector2(470.79, 641.95), Vector2(474.09, 640.30), Vector2(477.13, 638.21), Vector2(479.86, 635.73), Vector2(482.22, 632.89), Vector2(484.17, 629.76)], 2.47],
		[[Vector2(460.42, 617.13), Vector2(486.99, 612.92), Vector2(486.18, 609.39), Vector2(484.91, 605.99), Vector2(483.19, 602.80), Vector2(481.05, 599.87), Vector2(478.55, 597.25), Vector2(475.71, 595.00), Vector2(472.59, 593.14), Vector2(469.26, 591.72), Vector2(465.76, 590.77), Vector2(462.17, 590.29), Vector2(458.54, 590.30)], 2.47],
		# Anlieferhof im Osten
		[[Vector2(481.17, 628.16), Vector2(482.10, 626.20), Vector2(482.84, 624.17), Vector2(483.39, 622.07), Vector2(483.75, 619.94), Vector2(483.91, 617.77), Vector2(483.87, 615.61), Vector2(483.63, 613.45), Vector2(489.06, 612.59), Vector2(489.36, 615.25), Vector2(489.41, 617.93), Vector2(489.21, 620.59), Vector2(488.77, 623.23), Vector2(488.09, 625.82), Vector2(487.17, 628.33), Vector2(486.03, 630.74)], 1.94, 1.0],
		# Stufen und Pflanzbeete
		[[Vector2(451.75, 642.59), Vector2(454.04, 643.26), Vector2(456.38, 643.72), Vector2(458.75, 643.98), Vector2(461.13, 644.02), Vector2(463.51, 643.85), Vector2(463.86, 646.83), Vector2(461.21, 647.02), Vector2(458.56, 646.97), Vector2(455.93, 646.69), Vector2(453.33, 646.18), Vector2(450.78, 645.43)], 1.94],
		[[Vector2(472.63, 641.10), Vector2(474.33, 640.15), Vector2(475.96, 639.08), Vector2(477.70, 641.53), Vector2(475.89, 642.72), Vector2(473.99, 643.77)], 1.94],
		[[Vector2(486.99, 612.92), Vector2(486.56, 610.79), Vector2(485.97, 608.71), Vector2(485.20, 606.67), Vector2(484.28, 604.71), Vector2(486.94, 603.32), Vector2(487.97, 605.51), Vector2(488.82, 607.77), Vector2(489.48, 610.09), Vector2(489.95, 612.45)], 1.94],
		[[Vector2(477.71, 596.52), Vector2(475.53, 594.87), Vector2(473.19, 593.45), Vector2(470.71, 592.28), Vector2(471.86, 589.51), Vector2(474.61, 590.81), Vector2(477.21, 592.39), Vector2(479.64, 594.23)], 1.94],
		[[Vector2(463.51, 643.85), Vector2(465.87, 643.47), Vector2(468.19, 642.88), Vector2(470.45, 642.09), Vector2(472.63, 641.10), Vector2(473.90, 643.59), Vector2(471.50, 644.69), Vector2(469.00, 645.56), Vector2(466.44, 646.21), Vector2(463.83, 646.63)], 1.94],
		[[Vector2(484.28, 604.71), Vector2(482.95, 602.43), Vector2(481.40, 600.29), Vector2(479.65, 598.32), Vector2(477.71, 596.52), Vector2(479.51, 594.38), Vector2(481.65, 596.36), Vector2(483.58, 598.54), Vector2(485.29, 600.90), Vector2(486.76, 603.42)], 1.94],
		# Rampen in je vier Stücken, dazu das ebene Ende oben
		[[Vector2(443.13, 637.74), Vector2(445.11, 639.25), Vector2(443.00, 642.29), Vector2(440.75, 640.57)], 2.34],
		[[Vector2(445.11, 639.25), Vector2(447.21, 640.57), Vector2(445.40, 643.79), Vector2(443.00, 642.29)], 2.21],
		[[Vector2(447.21, 640.57), Vector2(449.44, 641.69), Vector2(447.93, 645.06), Vector2(445.40, 643.79)], 2.07],
		[[Vector2(449.44, 641.69), Vector2(451.75, 642.59), Vector2(450.56, 646.10), Vector2(447.93, 645.06)], 1.94],
		[[Vector2(438.12, 632.17), Vector2(439.61, 634.18), Vector2(441.29, 636.04), Vector2(443.13, 637.74), Vector2(440.75, 640.57), Vector2(438.66, 638.64), Vector2(436.75, 636.53), Vector2(435.05, 634.24)], 2.47],
		[[Vector2(470.71, 592.28), Vector2(468.23, 591.39), Vector2(469.61, 586.84), Vector2(472.53, 587.89)], 1.94],
		[[Vector2(468.23, 591.39), Vector2(465.67, 590.75), Vector2(466.59, 586.09), Vector2(469.61, 586.84)], 2.07],
		[[Vector2(465.67, 590.75), Vector2(463.06, 590.36), Vector2(463.52, 585.63), Vector2(466.59, 586.09)], 2.21],
		[[Vector2(463.06, 590.36), Vector2(460.42, 590.23), Vector2(460.42, 585.48), Vector2(463.52, 585.63)], 2.34],
		[[Vector2(460.42, 590.23), Vector2(458.54, 590.30), Vector2(458.21, 585.56), Vector2(460.42, 585.48)], 2.47],
		# Plattform am Kellerschacht
		[[Vector2(476.54, 639.90), Vector2(478.92, 642.23), Vector2(486.32, 633.63), Vector2(485.05, 630.23), Vector2(484.17, 629.76), Vector2(482.89, 631.91), Vector2(481.42, 633.94), Vector2(479.76, 635.82), Vector2(477.94, 637.54), Vector2(475.96, 639.08)], 1.94],
		# Freitreppe zur Prager Straße
		[[Vector2(416.92, 627.56), Vector2(439.62, 635.05), Vector2(439.12, 636.57), Vector2(416.42, 629.08)], 2.47],
		[[Vector2(416.42, 629.08), Vector2(439.12, 636.57), Vector2(438.51, 638.42), Vector2(415.81, 630.93)], 1.88],
		# Platz vor Stufen, Beeten und Freitreppe: Das Geländemodell liegt hier 10 cm über dem gemessenen Pflaster
		[[Vector2(440.03, 639.00), Vector2(442.40, 640.99), Vector2(444.97, 642.73), Vector2(447.70, 644.19), Vector2(450.57, 645.36), Vector2(453.54, 646.23), Vector2(456.59, 646.78), Vector2(459.68, 647.02), Vector2(462.78, 646.94), Vector2(465.85, 646.53), Vector2(468.87, 645.81), Vector2(471.79, 644.78), Vector2(474.59, 643.46), Vector2(477.24, 641.85), Vector2(479.71, 639.98), Vector2(481.97, 637.86), Vector2(484.00, 635.51), Vector2(485.78, 632.97), Vector2(488.41, 634.62), Vector2(486.45, 637.42), Vector2(484.21, 640.00), Vector2(481.71, 642.34), Vector2(478.99, 644.41), Vector2(476.06, 646.19), Vector2(472.97, 647.65), Vector2(469.74, 648.79), Vector2(466.42, 649.58), Vector2(463.03, 650.03), Vector2(459.61, 650.12), Vector2(456.20, 649.86), Vector2(452.83, 649.25), Vector2(449.55, 648.29), Vector2(446.38, 647.00), Vector2(443.37, 645.38), Vector2(440.53, 643.46), Vector2(437.91, 641.26)], 1.94, 3.0],
		[[Vector2(489.87, 611.94), Vector2(489.20, 609.04), Vector2(488.26, 606.22), Vector2(487.04, 603.51), Vector2(485.55, 600.93), Vector2(483.82, 598.52), Vector2(481.86, 596.28), Vector2(479.68, 594.26), Vector2(477.31, 592.46), Vector2(474.78, 590.90), Vector2(472.10, 589.61), Vector2(473.31, 586.75), Vector2(476.27, 588.18), Vector2(479.06, 589.90), Vector2(481.68, 591.89), Vector2(484.08, 594.12), Vector2(486.25, 596.59), Vector2(488.16, 599.25), Vector2(489.80, 602.10), Vector2(491.14, 605.09), Vector2(492.19, 608.20), Vector2(492.92, 611.40)], 1.94, 3.0],
		[[Vector2(415.81, 630.93), Vector2(438.51, 638.42), Vector2(437.55, 641.32), Vector2(414.85, 633.83)], 1.89, 3.0],
	]},
]


static func karte(city: Dictionary) -> void:
	Altmarkt.karte(city, ORT)


static func werkstoffe(mats: Dictionary, noise: Texture2D) -> void:
	for nm: String in GITTER:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/moderne_gitter.gdshader")
		m.set_shader_parameter("noise_tex", noise)
		for k: String in GITTER[nm]:
			m.set_shader_parameter(k, GITTER[nm][k])
		mats[nm] = m
