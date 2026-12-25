extends RefCounted
## Sächsischer Landtag: Altbau mit Turm, gläserner Elbflügel und Plenarsaal. Liste, Werkstoffe und Kartenanpassung für moderne.gd, Aufbau der
## Tabellen wie in moderne_altmarkt.gd. Höhe 0 der Modelle ist die Terrasse des Neubaus, im Spiel 0,14.

const Altmarkt := preload("res://scripts/moderne_altmarkt.gd")
const GID := "DESNATPU1000JXNl"                         # Altbau
const NEU_GID := "DESNATPU1000BFFk"
const GRUPPE := "Landtag"
const HELL := Vector3(1.0, 0.92, 0.79)
const RAHMEN := Color(0.075, 0.080, 0.085)
# Fassadenraster der Fernstufen. Die Feldbreiten stehen auch in tools/blender/moderne/ltlib.py (FERNRASTER), Höhen ab Unterkante der Scheiben
const FERN := {
	# schwebender Glaskasten im Obergeschoss
	"LGlasF": {"teilung": 2.45, "pfosten": 0.05, "riegel": [[-0.02, 0.04], [0.67, 0.73], [1.68, 1.74], [2.70, 2.76], [3.73, 3.79], [4.75, 4.82]], "toenung": 0.36, "rahmen": RAHMEN,
		"geschoss": Vector4(0.0, 4.78, 0.0, 0.0), "tiefe": 11.0, "wand": Vector3(0.46, 0.44, 0.40), "licht": HELL},
	# Eingangshalle darunter
	"LGlasE": {"teilung": 2.50, "pfosten": 0.07, "riegel": [[-0.02, 0.05], [2.53, 2.60], [3.67, 3.74], [4.31, 4.38]], "toenung": 0.36, "rahmen": RAHMEN,
		"geschoss": Vector4(0.0, 4.35, 0.0, 0.0), "tiefe": 9.0, "wand": Vector3(0.40, 0.38, 0.34), "licht": HELL},
	# hohe Halle am Plenarsaal
	"LGlasH": {"teilung": 2.50, "pfosten": 0.07, "riegel": [[-0.02, 0.05], [2.60, 2.67], [4.34, 4.41], [6.09, 6.16], [7.84, 7.91], [9.59, 9.66], [11.39, 11.46]], "toenung": 0.36, "rahmen": RAHMEN,
		"geschoss": Vector4(0.0, 11.45, 0.0, 0.0), "tiefe": 12.0, "wand": Vector3(0.40, 0.36, 0.30), "licht": HELL},
	# zweigeschossiger Verbindungsbau zum Altbau
	"LGlasV": {"teilung": 3.68, "pfosten": 0.05, "riegel": [[-0.02, 0.04], [1.42, 1.50], [2.97, 3.04], [3.80, 3.86], [5.50, 5.56]], "toenung": 0.36, "rahmen": RAHMEN,
		"geschoss": Vector4(0.0, 5.55, 0.0, 0.0), "tiefe": 6.0, "wand": Vector3(0.46, 0.44, 0.40), "licht": HELL},
	# die 40 Felder der Trommel
	"LGlasT": {"teilung": 2.111, "pfosten": 0.075, "riegel": [[-0.02, 0.05], [2.62, 2.70], [5.44, 5.52], [8.29, 8.37], [11.14, 11.22]], "toenung": 0.36, "rahmen": RAHMEN,
		"geschoss": Vector4(0.0, 11.2, 0.0, 0.0), "tiefe": 20.0, "wand": Vector3(0.36, 0.27, 0.17), "licht": HELL},
}

# gegen: Theaterplatz und Semperoper im Süden, Häuser der Devrientstraße im Westen, Erlweinspeicher im Norden, die Elbe im Osten
const BAUTEN := [
	# 80 bis 105 m lang, die Sichtweite zählt ab der Mitte des Netzes
	{"file": "lt_alt.glb", "x": 201.404, "y": 0.14, "z": -687.409, "yaw": 33.3617, "name": "LandtagAltbau", "gruppe": GRUPPE, "gids": [GID, NEU_GID], "gegen": [Vector4(90.0, 26.0, 45.0, 45.0), Vector4(12.0, 17.0, 30.0, 11.0)], "fern": FERN, "stufen": Vector2(120.0, 280.0)},
	{"file": "lt_neu.glb", "x": 258.340, "y": 0.14, "z": -700.951, "yaw": 33.3617, "name": "LandtagElbfluegel", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(100.0, 45.0, 60.0, 240.0), Vector4(14.0, 17.0, 14.0, 9.0)], "fern": FERN, "stufen": Vector2(110.0, 270.0)},
	{"file": "lt_plenum.glb", "x": 204.464, "y": 0.14, "z": -737.316, "yaw": 33.3617, "name": "LandtagPlenum", "gruppe": GRUPPE, "gids": [], "gegen": [Vector4(50.0, 30.0, 45.0, 240.0), Vector4(16.0, 17.0, 34.0, 9.0)], "fern": FERN, "stufen": Vector2(110.0, 270.0)},
]

# Oberflächen im Shader landmark_stone, Farben linear als [hell, mittel, dunkel]
const FLAECHEN := {
	"LPutz": [[0.555, 0.460, 0.342], [0.512, 0.424, 0.314], [0.425, 0.350, 0.258], {"korn": 0.36, "rau": 0.93, "jung": 0.10}],
	"LPutzHof": [[0.510, 0.436, 0.340], [0.465, 0.398, 0.310], [0.375, 0.320, 0.249], {"korn": 0.34, "rau": 0.93, "jung": 0.06}],
	"LGranit": [[0.370, 0.362, 0.342], [0.290, 0.284, 0.268], [0.145, 0.142, 0.134], {"korn": 0.42, "rau": 0.82}],
	"LSockel": [[0.300, 0.292, 0.275], [0.230, 0.224, 0.211], [0.110, 0.107, 0.100], {"fuge": 0.005, "quader": [1.25, 0.55], "ton": 0.12, "korn": 0.42, "rau": 0.86, "schar": 0.0}],
	"LDach": [[0.330, 0.340, 0.332], [0.245, 0.256, 0.250], [0.128, 0.133, 0.129], {"falz": 0.60, "korn": 0.10, "rau": 0.48, "metall": 0.30}],
	"LBeton": [[0.410, 0.404, 0.385], [0.325, 0.320, 0.303], [0.160, 0.157, 0.148], {"korn": 0.22, "rau": 0.84}],
	"LDachkies": [[0.470, 0.430, 0.365], [0.345, 0.315, 0.268], [0.170, 0.156, 0.134], {"korn": 1.0, "rau": 0.95}],
	"LSplitt": [[0.390, 0.388, 0.378], [0.290, 0.288, 0.280], [0.145, 0.143, 0.138], {"korn": 1.0, "rau": 0.95}],
	"LSchlot": [[0.330, 0.285, 0.225], [0.245, 0.210, 0.165], [0.115, 0.099, 0.078], {"korn": 0.40, "rau": 0.92}],
	"LHofgruen": [[0.120, 0.165, 0.055], [0.078, 0.112, 0.036], [0.040, 0.052, 0.020], {"korn": 1.0, "rau": 0.96}],
}

# [Farbe linear, Rauheit, Metall, {laub}]; Rauheit -1 nimmt GLAS_RAU
const EINFACH := {
	"LFenster": [Color(0.660, 0.655, 0.630), 0.40, 0.0],
	"LSchatten": [Color(0.022, 0.022, 0.022), 0.85, 0.0],
	"LFuge": [Color(0.040, 0.040, 0.039), 0.90, 0.0],
	"LEisen": [Color(0.030, 0.031, 0.033), 0.45, 0.4],
	"LEdelstahl": [Color(0.500, 0.505, 0.510), 0.30, 0.9],
	"LRot": [Color(0.390, 0.028, 0.018), 0.38, 0.0],
	"LDachglas": [Color(0.050, 0.075, 0.074), -1.0, 0.0],
	"LWasser": [Color(0.016, 0.016, 0.011), 0.03, 0.0],
	"LKuebel": [Color(0.060, 0.062, 0.065), 0.60, 0.0],
	"LTisch": [Color(0.560, 0.555, 0.540), 0.35, 0.0],
	"LSitz": [Color(0.022, 0.026, 0.038), 0.60, 0.0],
	"LSitzHell": [Color(0.620, 0.610, 0.580), 0.40, 0.0],
	"LBusch": [Color(0.040, 0.085, 0.020), 0.85, 0.0, {"laub": true}],
	"LSchrift": [Color(0.720, 0.730, 0.735), 0.35, 0.2],
}

# Räume hinter klarem Glas (moderne_innen.gdshader): [Farbe linear, Muster, Rauheit]
const INNEN := {
	"LIWand": [Color(0.640, 0.625, 0.590), 0, 0.85, {"lampe": HELL}],
	"LIDecke": [Color(0.690, 0.685, 0.665), 0, 0.90, {"lampe": HELL}],
	"LIBoden": [Color(0.250, 0.170, 0.105), 6, 0.40, {"lampe": HELL}],
	"LIStein": [Color(0.300, 0.298, 0.288), 2, 0.28, {"lampe": HELL}],
	"LIHolz": [Color(0.330, 0.200, 0.100), 1, 0.50, {"lampe": HELL}],
	"LIRot": [Color(0.390, 0.030, 0.022), 0, 0.70, {"lampe": HELL}],
	"LILicht": [Color(0.800, 0.780, 0.720), 5, 0.60, {"lampe": HELL}],
}

# Bleche, Platten und Beläge (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	"LTraufe": [Color(0.540, 0.515, 0.455), 0.75, 0.0, 0.22, 0, {}],
	"LSohlblech": [Color(0.130, 0.136, 0.140), 0.45, 0.5, 0.25, 0, {}],
	"LAttika": [Color(0.120, 0.126, 0.130), 0.48, 0.5, 0.25, 0, {}],
	"LDachgrat": [Color(0.210, 0.218, 0.214), 0.48, 0.3, 0.20, 0, {}],
	"LDachrinne": [Color(0.200, 0.207, 0.206), 0.50, 0.4, 0.30, 0, {}],
	"LFallrohr": [Color(0.120, 0.072, 0.045), 0.50, 0.5, 0.25, 0, {}],
	"LMast": [Color(0.640, 0.640, 0.625), 0.35, 0.0, 0.08, 0, {}],
	"LHolztuer": [Color(0.290, 0.150, 0.060), 0.45, 0.0, 0.05, 8, {}],
	"LTor": [Color(0.200, 0.205, 0.208), 0.50, 0.3, 0.15, 0, {}],
	"LSonnenschutz": [Color(0.660, 0.660, 0.640), 0.70, 0.0, 0.12, 0, {}],
	"LDachbahn": [Color(0.310, 0.302, 0.285), 0.90, 0.0, 0.40, 0, {}],
	"LStahl": [Color(0.090, 0.097, 0.101), 0.42, 0.3, 0.10, 0, {}],
	"LUnterD": [Color(0.062, 0.062, 0.060), 0.55, 0.2, 0.08, 0, {}],
	"LUntersicht": [Color(0.620, 0.615, 0.595), 0.75, 0.0, 0.06, 0, {}],
	"LAlu": [Color(0.560, 0.565, 0.560), 0.38, 0.5, 0.10, 0, {}],
	"LZink": [Color(0.330, 0.340, 0.345), 0.42, 0.7, 0.18, 0, {}],
	"LRohr": [Color(0.550, 0.555, 0.560), 0.20, 1.0, 0.08, 0, {}],
	"LBlende": [Color(0.150, 0.158, 0.164), 0.45, 0.4, 0.12, 0, {}],
	"LBetonHell": [Color(0.480, 0.472, 0.445), 0.80, 0.0, 0.28, 0, {}],
	# weiß beschichtete Blechtafeln am Aufgang, am Treppenhaus und an den Dachkästen
	"LTafel": [Color(0.680, 0.690, 0.690), 0.36, 0.0, 0.14, 1, {"platte": Vector2(1.25, 0.55), "fuge": 0.008, "wechsel": 0.02, "versatz": 0.0}],
	# gelochte Lamellen, warmes Hellgrau; von weitem Blech und Schatten zusammen
	"LLamelle": [Color(0.370, 0.345, 0.325), 0.50, 0.3, 0.10, 9, {"platte": Vector2(400.0, 400.0), "fuge": 0.0, "wechsel": 0.0, "offen": 0.24}],
	"LLamelleF": [Color(0.245, 0.229, 0.216), 0.60, 0.2, 0.05, 1, {"platte": Vector2(200.0, 0.67), "fuge": 0.18, "wechsel": 0.0, "versatz": 0.0}],
	"LBehang": [Color(0.040, 0.042, 0.047), 0.50, 0.4, 0.05, 1, {"platte": Vector2(60.0, 0.075), "fuge": 0.012, "wechsel": 0.0, "versatz": 0.0}],
	# Gitterroste vor dem Beton der Terrassen und im Vordach
	"LGitter": [Color(0.250, 0.235, 0.200), 0.60, 0.5, 0.35, 1, {"platte": Vector2(0.100, 0.033), "fuge": 0.016, "wechsel": 0.0, "versatz": 0.0}],
	"LRostgitter": [Color(0.090, 0.096, 0.100), 0.55, 0.5, 0.20, 1, {"platte": Vector2(0.100, 0.033), "fuge": 0.018, "wechsel": 0.0, "versatz": 0.0}],
	# schmale Granitdielen mit durchlaufenden Querfugen
	"LPlatten": [Color(0.250, 0.254, 0.252), 0.72, 0.0, 0.40, 1, {"platte": Vector2(0.255, 1.15), "fuge": 0.006, "wechsel": 0.13, "versatz": 0.0}],
	"LGranitP": [Color(0.265, 0.268, 0.265), 0.70, 0.0, 0.35, 0, {}],
	"LDachplatten": [Color(0.250, 0.268, 0.272), 0.85, 0.0, 0.30, 1, {"platte": Vector2(1.0, 1.0), "fuge": 0.010, "wechsel": 0.05, "versatz": 0.0}],
	"LRasenpflaster": [Color(0.170, 0.172, 0.108), 0.95, 0.0, 0.85, 1, {"platte": Vector2(0.17, 0.17), "fuge": 0.030, "wechsel": 0.16}],
	"LHolzdeck": [Color(0.170, 0.122, 0.084), 0.80, 0.0, 0.30, 8, {}],
	"LBank": [Color(0.105, 0.045, 0.032), 0.55, 0.0, 0.10, 8, {}],
	"LRost": [Color(0.170, 0.062, 0.028), 0.88, 0.0, 0.70, 0, {}],
	"LSchirm": [Color(0.720, 0.700, 0.640), 0.85, 0.0, 0.06, 0, {}],
}

# [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"LLampe": [Color(0.78, 0.76, 0.69), Color(1.0, 0.90, 0.74), 0.2, 9.0],
}
const KLAR := {
	"LGlas": {"toenung": 0.34},
	"LGlasHell": {"toenung": 0.16},
}
const DURCHSICHTIG := ["LGlasF", "LGlasE", "LGlasH", "LGlasV", "LGlasT"]

const MITTE := Vector2(219.21, -696.74)
# Umriss beider Bauten samt Terrassen, Podest und Wasserbecken in Spielkoordinaten
const UMRISS: Array[Vector2] = [Vector2(142.44, -716.59), Vector2(159.56, -727.87), Vector2(161.91, -730.85), Vector2(169.93, -736.13), Vector2(170.78, -735.01), Vector2(229.41, -773.62),
	Vector2(250.42, -741.71), Vector2(246.08, -738.85), Vector2(286.39, -677.63), Vector2(291.02, -680.68), Vector2(298.17, -669.83), Vector2(295.20, -667.87),
	Vector2(291.74, -664.04), Vector2(281.22, -657.11), Vector2(280.50, -658.19), Vector2(276.87, -655.80), Vector2(270.30, -665.78), Vector2(266.17, -670.97),
	Vector2(265.59, -671.84), Vector2(221.12, -642.56), Vector2(223.15, -639.47), Vector2(209.12, -630.23), Vector2(206.04, -634.91), Vector2(199.19, -630.40)]
const HOF: Array[Vector2] = [Vector2(192.28, -701.63), Vector2(230.45, -726.77), Vector2(258.66, -683.92), Vector2(220.49, -658.79)]
const ORT := {"gid": GID, "gids": [GID, NEU_GID], "umriss": UMRISS, "boeden": [
	# Becken: Das Modell bringt Wasser und Rand mit, das Gelände liegt darunter
	[[Vector2(270.63, -665.82), Vector2(291.43, -679.52), Vector2(297.75, -669.91), Vector2(276.96, -656.22)], -2.44],
	# Fuß der Stufen und der Rampe, dann die Türen von Turm und Platzseite
	[[Vector2(280.72, -657.50), Vector2(291.58, -664.65), Vector2(293.12, -662.31), Vector2(282.26, -655.16)], -1.82, 3.0],
	[[Vector2(296.22, -666.15), Vector2(298.31, -667.52), Vector2(299.24, -666.10), Vector2(297.16, -664.73)], -1.82, 2.0],
	[[Vector2(213.60, -633.42), Vector2(218.45, -636.61), Vector2(219.88, -634.44), Vector2(215.03, -631.25)], -1.66, 3.0],
	[[Vector2(241.05, -655.92), Vector2(245.40, -658.78), Vector2(246.99, -656.36), Vector2(242.65, -653.50)], -1.66, 3.0],
]}


static func karte(city: Dictionary) -> void:
	## Die Bäume des grünen Hofs bleiben stehen; Becken und Freitreppe der Karte ersetzt das Modell
	var hof := PackedVector2Array(HOF)
	var bleibt := (city.get("trees", []) as Array).filter(func(t) -> bool: return Geometry2D.is_point_in_polygon(Vector2(t[0], t[1]), hof))
	Altmarkt.karte(city, ORT)
	(city["trees"] as Array).append_array(bleibt)
	var rand: PackedVector2Array = Geometry2D.offset_polygon(PackedVector2Array(UMRISS), 4.0)[0]
	var innen := func(pts: Array) -> bool: return pts.all(func(p) -> bool: return Geometry2D.is_point_in_polygon(Vector2(p[0], p[1]), rand))
	city["water"] = (city.get("water", []) as Array).filter(func(w) -> bool: return not innen.call(w["rings"][0]))
	city["steps"] = (city.get("steps", []) as Array).filter(func(s) -> bool: return not innen.call(s["pts"]))
