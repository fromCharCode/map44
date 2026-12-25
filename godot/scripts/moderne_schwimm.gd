extends RefCounted
## Schwimmsportkomplex Freiberger Platz: alte Halle mit Hängedach, Neubau, Foyer, Sprunghalle und Vorplatz mit Stufenanlage. Liste,
## Werkstoffe und Kartenanpassung für moderne.gd, Aufbau der Tabellen wie in moderne_altmarkt.gd. Höhen sind Spielhöhen.

const Altmarkt := preload("res://scripts/moderne_altmarkt.gd")
const Mhm := preload("res://scripts/moderne_mhm.gd")
const GID := "DESNATP19o0005Xj"
const GIDS := [GID, "DESNATPU1000DwL1", "DESNATPU1000DgD6"]
const GRUPPE := "Schwimmhalle"
const HELL := Vector3(1.0, 0.93, 0.81)
const KALT := Vector3(0.94, 0.97, 1.0)
const RAHMEN := Color(0.030, 0.031, 0.033)
# Achsen des Hauses wie in tools/blender/moderne/shlib.py: s nach Osten, v nach Süden, Ursprung an der Nordwestecke der alten Halle
const URSPRUNG := Vector2(-424.18, 54.95)
const ACHSE := Vector2(0.96069, -0.27762)
const MITTE := Vector2(-355.0, 75.0)

const FERN := {
	# Glasfelder der alten Halle in goldfarbenen Rahmen
	"ShGlasA": {"teilung": 1.82, "pfosten": 0.06, "sprosse": 1.03, "sprosse_b": 0.05, "toenung": 0.30, "rahmen": Color(0.36, 0.29, 0.13),
		"geschoss": Vector4(0.0, 8.9, 0.0, 0.0), "tiefe": 14.0, "wand": Vector3(0.50, 0.50, 0.48), "licht": KALT},
	# dunkle Fensterbänder von Neubau, Foyer und Treppenhaus
	"ShGlasF": {"teilung": 3.0, "pfosten": 0.07, "riegel": [[-0.03, 0.06], [3.26, 3.36]], "toenung": 0.34, "rahmen": RAHMEN,
		"geschoss": Vector4(0.0, 3.35, 6.70, 10.05), "tiefe": 9.0, "wand": Vector3(0.52, 0.51, 0.48), "licht": HELL},
}
# gegen: Wohnblöcke jenseits der Straße im Norden und Westen, Höfe im Süden, der Platz im Osten
const GEGEN := [Vector4(40.0, 48.0, 42.0, 75.0), Vector4(14.0, 17.0, 16.0, 18.0)]
const BAUTEN := [
	{"file": "sh_alt.glb", "x": -389.321, "y": 0.0, "z": 65.174, "yaw": 16.1184, "name": "SchwimmhalleAlt", "gruppe": GRUPPE, "gids": GIDS, "gegen": GEGEN, "fern": FERN, "stufen": Vector2(110.0, 260.0)},
	{"file": "sh_neu.glb", "x": -443.182, "y": 0.0, "z": 94.375, "yaw": 16.1184, "name": "SchwimmhalleNeubau", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": Vector2(110.0, 260.0)},
	{"file": "sh_sued.glb", "x": -371.017, "y": 0.0, "z": 102.042, "yaw": 16.1184, "name": "SchwimmhalleFoyer", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": Vector2(110.0, 260.0)},
	{"file": "sh_sprung.glb", "x": -332.479, "y": 0.0, "z": 127.337, "yaw": 16.1184, "name": "SchwimmhalleSprungturm", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": Vector2(100.0, 260.0)},
	{"file": "sh_platz.glb", "x": -345.827, "y": 0.0, "z": 73.944, "yaw": 16.1184, "name": "SchwimmhallePlatz", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": Vector2(95.0, 240.0)},
]

# Oberflächen im Shader landmark_stone, Farben linear als [hell, mittel, dunkel]
const FLAECHEN := {
	"ShPutz": [[0.475, 0.432, 0.372], [0.415, 0.376, 0.322], [0.262, 0.236, 0.202], {"korn": 0.40, "rau": 0.94, "jung": 0.16}],
	"ShRot": [[0.330, 0.072, 0.042], [0.285, 0.058, 0.034], [0.165, 0.036, 0.023], {"korn": 0.34, "rau": 0.93, "jung": 0.14}],
	"ShStein": [[0.560, 0.545, 0.500], [0.480, 0.466, 0.426], [0.270, 0.262, 0.240], {"korn": 0.30, "rau": 0.86}],
	"ShWeiss": [[0.730, 0.725, 0.700], [0.660, 0.655, 0.630], [0.400, 0.396, 0.380], {"korn": 0.14, "rau": 0.85, "jung": 0.12}],
	"ShBeton": [[0.450, 0.442, 0.420], [0.370, 0.363, 0.343], [0.195, 0.191, 0.180], {"korn": 0.26, "rau": 0.86}],
	"ShDach": [[0.105, 0.108, 0.110], [0.074, 0.076, 0.078], [0.040, 0.041, 0.042], {"korn": 0.30, "rau": 0.90}],
	"ShKies": [[0.400, 0.390, 0.362], [0.300, 0.292, 0.270], [0.150, 0.146, 0.135], {"korn": 1.0, "rau": 0.95}],
	"ShSplitt": [[0.270, 0.264, 0.250], [0.190, 0.186, 0.176], [0.090, 0.088, 0.083], {"korn": 1.0, "rau": 0.95}],
	"ShErde": [[0.110, 0.086, 0.062], [0.072, 0.056, 0.040], [0.034, 0.027, 0.019], {"korn": 1.0, "rau": 0.97}],
}

# [Farbe linear, Rauheit, Metall]; Rauheit -1 nimmt GLAS_RAU
const EINFACH := {
	"ShFuge": [Color(0.040, 0.040, 0.039), 0.90, 0.0],
	"ShGold": [Color(0.430, 0.330, 0.130), 0.36, 0.8],
	"ShRahmen": [Color(0.030, 0.031, 0.033), 0.42, 0.2],
	"ShEdel": [Color(0.500, 0.505, 0.510), 0.28, 0.9],
	"ShPV": [Color(0.012, 0.015, 0.026), 0.12, 0.0],
	"ShBlauR": [Color(0.680, 0.685, 0.680), 0.45, 0.0],
	"ShAushang": [Color(0.560, 0.580, 0.560), 0.30, 0.0],
}

# Räume hinter klarem Glas (moderne_innen.gdshader): [Farbe linear, Muster, Rauheit]
const INNEN := {
	"ShIWand": [Color(0.680, 0.672, 0.640), 0, 0.88, {"lampe": HELL}],
	"ShIDecke": [Color(0.700, 0.695, 0.670), 0, 0.90, {"lampe": HELL}],
	"ShIBoden": [Color(0.235, 0.238, 0.236), 2, 0.38, {"lampe": HELL}],
	"ShIRand": [Color(0.520, 0.560, 0.580), 2, 0.34, {"lampe": KALT}],
	"ShIFliese": [Color(0.440, 0.560, 0.610), 2, 0.26, {"lampe": KALT}],
	"ShIBeton": [Color(0.430, 0.425, 0.405), 0, 0.82, {"lampe": HELL}],
	"ShIDunkel": [Color(0.022, 0.022, 0.024), 0, 0.55, {"lampe": HELL}],
	"ShIGruen": [Color(0.200, 0.330, 0.085), 0, 0.70, {"lampe": HELL}],
	"ShIHolz": [Color(0.330, 0.205, 0.105), 1, 0.45, {"lampe": HELL}],
	"ShIBlau": [Color(0.035, 0.110, 0.260), 0, 0.40, {"lampe": HELL}],
	"ShMatte": [Color(0.030, 0.030, 0.032), 0, 0.95, {"lampe": HELL}],
	"ShWasser": [Color(0.050, 0.290, 0.370), 0, 0.04, {"lampe": KALT}],
	"ShSitzB": [Color(0.024, 0.085, 0.300), 0, 0.42, {"lampe": KALT}],
	"ShSitzG": [Color(0.640, 0.400, 0.014), 0, 0.42, {"lampe": KALT}],
	"ShLeineR": [Color(0.520, 0.030, 0.022), 0, 0.45, {"lampe": KALT}],
	"ShLeineB": [Color(0.020, 0.070, 0.420), 0, 0.45, {"lampe": KALT}],
	"ShLeineW": [Color(0.700, 0.700, 0.690), 0, 0.45, {"lampe": KALT}],
	"ShLicht": [Color(0.800, 0.790, 0.750), 5, 0.60, {"lampe": HELL}],
}

# Bleche, Holz und Beläge (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	"ShKappe": [Color(0.400, 0.405, 0.405), 0.46, 0.4, 0.20, 0, {}],
	"ShOrtgang": [Color(0.082, 0.090, 0.096), 0.52, 0.3, 0.28, 0, {}],
	"ShBlechG": [Color(0.520, 0.528, 0.530), 0.45, 0.2, 0.16, 0, {}],
	"ShStahl": [Color(0.200, 0.204, 0.206), 0.45, 0.4, 0.12, 0, {}],
	"ShStrebe": [Color(0.640, 0.640, 0.625), 0.62, 0.0, 0.20, 0, {}],
	"ShLichtkuppel": [Color(0.560, 0.590, 0.600), 0.24, 0.0, 0.25, 0, {}],
	"ShTuer": [Color(0.380, 0.372, 0.340), 0.48, 0.0, 0.14, 0, {}],
	"ShSchrift": [Color(0.560, 0.575, 0.590), 0.32, 0.6, 0.08, 0, {}],
	"ShDeck": [Color(0.150, 0.108, 0.074), 0.80, 0.0, 0.30, 8, {}],
	"ShHolz": [Color(0.300, 0.150, 0.066), 0.62, 0.0, 0.18, 8, {}],
	# Sprunghalle: weiße Flächen, graue Tafeln mit aufgedruckten dunkleren Rechtecken, brauner Turm
	"ShTafelW": [Color(0.660, 0.668, 0.665), 0.70, 0.0, 0.14, 0, {}],
	"ShTafel": [Color(0.225, 0.238, 0.250), 0.50, 0.0, 0.10, 0, {}],
	"ShTafelD": [Color(0.182, 0.194, 0.205), 0.50, 0.0, 0.10, 0, {}],
	"ShSockel": [Color(0.048, 0.050, 0.053), 0.60, 0.1, 0.25, 0, {}],
	"ShBraun": [Color(0.040, 0.031, 0.026), 0.42, 0.3, 0.12, 0, {}],
	# Platz: Betonpflaster 30 x 20 cm, entlang der Stufen mit der Kante gedreht, dazu Kleinpflaster und Blockstufen
	"ShPlatz": [Color(0.415, 0.410, 0.388), 0.86, 0.0, 0.34, 1, {"platte": Vector2(0.30, 0.20), "fuge": 0.005, "wechsel": 0.07, "versatz": 0.5}],
	"ShBand": [Color(0.415, 0.410, 0.388), 0.86, 0.0, 0.34, 1, {"platte": Vector2(0.20, 0.30), "fuge": 0.005, "wechsel": 0.07, "versatz": 0.0}],
	"ShLaeufer": [Color(0.445, 0.440, 0.416), 0.84, 0.0, 0.30, 0, {}],
	"ShKlein": [Color(0.235, 0.236, 0.232), 0.82, 0.0, 0.40, 1, {"platte": Vector2(0.105, 0.105), "fuge": 0.014, "wechsel": 0.22, "versatz": 0.5}],
	"ShRinne": [Color(0.060, 0.061, 0.062), 0.50, 0.6, 0.30, 0, {}],
	"ShStufe": [Color(0.490, 0.482, 0.455), 0.82, 0.0, 0.30, 0, {}],
	"ShKontrast": [Color(0.180, 0.178, 0.176), 0.85, 0.0, 0.20, 0, {}],
	"ShMauer": [Color(0.370, 0.365, 0.345), 0.84, 0.0, 0.50, 0, {}],
	"ShMast": [Color(0.028, 0.029, 0.031), 0.45, 0.4, 0.10, 0, {}],
}

# [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"ShMastlicht": [Color(0.70, 0.70, 0.67), Color(1.0, 0.90, 0.74), 0.2, 9.0],
	"ShBlau": [Color(0.040, 0.130, 0.420), Color(0.16, 0.42, 1.0), 0.15, 3.2],
	"ShRettung": [Color(0.020, 0.320, 0.110), Color(0.12, 1.0, 0.38), 0.5, 1.2],
}
const KLAR := {
	"ShGlasK": {"toenung": 0.24},
}
const DURCHSICHTIG := ["ShGlasK"]

# Grundriss aller Teile in Hausachsen
const UMRISS: Array[Vector2] = [Vector2(-58.16, 1.73), Vector2(-17.57, 1.73), Vector2(-17.57, 7.4), Vector2(-0.2, 7.4), Vector2(-0.2, -1.2), Vector2(61.47, -1.2), Vector2(61.47, 28.85),
	Vector2(64.08, 28.85), Vector2(64.08, 83.42), Vector2(93.33, 83.42), Vector2(93.33, 111.75), Vector2(60.23, 111.75), Vector2(60.23, 118.95), Vector2(47.41, 118.95),
	Vector2(47.41, 98.5), Vector2(36.15, 98.5), Vector2(36.15, 71.6), Vector2(52.55, 71.6), Vector2(52.55, 63.55), Vector2(-58.16, 63.55)]

# Höhen und Kante der Stufenanlage gleichlautend in tools/blender/moderne/sh_platz.py, dort steht auch, woher sie stammen
const FASSADE: Array[Vector2] = [Vector2(17.5, -0.02), Vector2(22, 0.05), Vector2(24, 0.14), Vector2(26, 0.28), Vector2(28, 0.42), Vector2(34, 0.72), Vector2(40, 1.04), Vector2(46, 1.34),
	Vector2(50, 1.48), Vector2(54, 1.50), Vector2(58, 1.46), Vector2(76, 1.46), Vector2(82, 1.49), Vector2(96, 1.49)]
const OBEN: Array[Vector2] = [Vector2(17.5, -0.12), Vector2(21.3, 0.045), Vector2(24.6, 0.21), Vector2(28.7, 0.375), Vector2(32.9, 0.54), Vector2(37.7, 0.705), Vector2(43.6, 0.87),
	Vector2(49.5, 1.035), Vector2(57.0, 1.20), Vector2(66, 1.24), Vector2(90, 1.27), Vector2(96, 1.22)]
const UNTEN: Array[Vector2] = [Vector2(16, -0.12), Vector2(58, -0.10), Vector2(76, -0.04), Vector2(88, 0.02), Vector2(100, 0.10)]
const BEGINN: Array[float] = [17.5, 21.3, 24.6, 28.7, 32.9, 37.7, 43.6, 49.5, 57.0]
const FUSS := Vector2(75.6, 29.0)
const STEIGT := 0.5175
const AUFTRITT := 0.38
const STREIF := 0.50
const ENDE := 62.0
const ERDE := 1.02
const LAMPEN: Array[Vector2] = [Vector2(66.8, 21.7), Vector2(77.7, 49.6), Vector2(77.1, 65.3), Vector2(77.0, 78.5), Vector2(92.9, 74.3)]


static func haus(x: float, z: float) -> Vector2:
	var d := Vector2(x, z) - URSPRUNG
	return Vector2(d.dot(ACHSE), d.dot(Vector2(-ACHSE.y, ACHSE.x)))


static func welt(s: float, v: float) -> Vector2:
	return URSPRUNG + ACHSE * s + Vector2(-ACHSE.y, ACHSE.x) * v


static func bereich() -> Rect2:
	return Rect2(welt(-62.0, -9.0), Vector2.ZERO).expand(welt(112.0, -9.0)).expand(welt(-62.0, 122.0)).expand(welt(112.0, 122.0))


static func _kurve(k: Array[Vector2], x: float) -> float:
	var y := k[0].y
	for i in k.size() - 1:
		if x >= k[i].x:
			y = lerpf(k[i].y, k[i + 1].y, clampf((x - k[i].x) / (k[i + 1].x - k[i].x), 0.0, 1.0))
	return y


static func stufe(s: float, v: float) -> Vector2:
	## Lage zur untersten Stufe: x entlang der Kante nach Südosten, y quer nach oben zum Platz
	var lang := sqrt(1.0 + STEIGT * STEIGT)
	var d := Vector2(s, v) - FUSS
	return Vector2((d.x * STEIGT + d.y) / lang, (d.y * STEIGT - d.x) / lang)


static func tiefe(t: float) -> float:
	## Breite der Stufenanlage: Mit jeder Stufe, die am Rand dazukommt, wächst sie um einen Auftritt
	var lang := sqrt(1.0 + STEIGT * STEIGT)
	var a := -1.0e6
	var b := 0.0
	for k in BEGINN.size():
		var tk := (BEGINN[k] - STEIGT / lang * AUFTRITT * k - FUSS.y) * lang
		if t < tk:
			return b if k == 0 else lerpf(b, AUFTRITT * k, (t - a) / (tk - a))
		a = tk
		b = AUFTRITT * k
	return b


static func platz(s: float, v: float) -> float:
	var q := stufe(s, v)
	var breit := maxf(s - 66.0 + (q.y - tiefe(q.x) - STREIF) * sqrt(1.0 + STEIGT * STEIGT), 1.0)
	return lerpf(_kurve(FASSADE, v), _kurve(OBEN, v), clampf((s - 66.0) / breit, 0.0, 1.0))


static func boden(s: float, v: float, alt: float, kern: PackedVector2Array) -> float:
	## Das Raster des Geländes hat 1 m. Unter Belag, Erde und Stufen des Modells liegt es deshalb etwas tiefer, unter den Häusern ganz unten
	if Geometry2D.is_point_in_polygon(Vector2(s, v), kern):
		return 0.3
	# Beete um die alte Halle und ihre Stützmauern
	if s > -0.4 and s < 66.15 and v > -5.65 and v < 33.1 and (v < 1.0 or s > 61.0):
		return minf(alt, ERDE - 0.08) if s < 61.0 and v > -1.4 else ERDE - 0.08
	if s > -2.0 and s < 68.6 and v > -8.0 and v <= -5.65:
		return lerpf(minf(alt, lerpf(0.13, -0.05, clampf(s / 66.0, 0.0, 1.0))), alt, smoothstep(-6.6, -8.0, v))
	if s >= 66.15 and v > -8.0 and v < 17.5 and s < 71.0:
		return lerpf(minf(alt, -0.04), alt, smoothstep(68.5, 71.0, s))
	if s > 64.0 and s < 66.7 and v > 56.4 and v < 83.4:
		return 1.38
	if v < 17.5 or s < 64.0 or v > 90.0:
		return alt
	var q := stufe(s, v)
	if q.x > ENDE or (v > 84.0 and s < 85.0):
		return alt
	if q.y > tiefe(q.x) + STREIF * 0.6:
		return lerpf(platz(s, v) - 0.05, alt, smoothstep(82.5, 86.0, v))
	var fuss := _kurve(UNTEN, FUSS.y + q.x * 0.888)
	if q.y > 0.0:
		return fuss - 0.18
	return lerpf(fuss - 0.02, alt, smoothstep(1.3, 4.5, -q.y))


static func _kern() -> PackedVector2Array:
	return Geometry2D.offset_polygon(PackedVector2Array(UMRISS), -1.25)[0]


static func ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	var bb := bereich()
	var kern := _kern()
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var q := haus(ox + x, oz + z)
			var i := z * w + x
			h[i] = boden(q.x, q.y, h[i], kern)
	return h


static func belag(s: float, v: float) -> int:
	## 1 befestigt, 0 Rasen, -1 wie in der Karte
	if Geometry2D.is_point_in_polygon(Vector2(s, v), PackedVector2Array(UMRISS)):
		return 1
	if s > -0.4 and s < 66.6 and v > -6.0 and v < 33.4 and (v < 1.0 or s > 61.0):
		return 1
	if v < 17.0 or v > 84.0 or s < 64.0:
		return -1
	var q := stufe(s, v)
	return 1 if q.y > -1.4 and q.x < ENDE else -1


static func maske(bild: Image, ecke: Vector2, je_m: float) -> void:
	Mhm.maskieren(bild, ecke, je_m, bereich(), haus, belag)


static func karte(city: Dictionary) -> void:
	## Bäume, Möbel und Läden im Grundriss weg, dazu alles, was das Modell auf dem Platz selbst mitbringt
	var um: Array[Vector2] = []
	for p in UMRISS:
		um.append(welt(p.x, p.y))
	Altmarkt.karte(city, {"umriss": um, "gids": GIDS})
	var drin := func(x: float, z: float) -> bool:           # Vorplatz samt Stufen und Sitzlandschaft
		var q := haus(x, z)
		if q.y > 3.0 and q.y < 20.0:
			return q.x > 66.0 and q.x < 76.0
		return q.y > 17.0 and q.y < 84.0 and q.x > 61.0 and stufe(q.x, q.y).y > -0.5
	city["props"] = (city.get("props", []) as Array).filter(func(p) -> bool: return not drin.call(p[0], p[1]))
	city["steps"] = (city.get("steps", []) as Array).filter(func(t) -> bool: return not (t["pts"] as Array).any(func(p) -> bool: return drin.call(p[0], p[1])))
	city["lamps"] = (city.get("lamps", []) as Array).filter(func(l) -> bool:
		var q := haus(l[0], l[1])
		return not (LAMPEN as Array).any(func(m: Vector2) -> bool: return m.distance_to(q) < 5.0))
	for l: Array in city["lamps"]:                          # eine Laterne der Karte steht auf den Stufen, sie gehört an deren Fuß
		var q := stufe(haus(l[0], l[1]).x, haus(l[0], l[1]).y)
		if q.x > 0.0 and q.x < ENDE and q.y > -1.6 and q.y < 3.5:
			var ab := ACHSE * (1.6 + q.y)
			l[0] += ab.x
			l[1] += ab.y
	var life: Dictionary = city.get("life", {})
	for k in ["furniture", "litter"]:
		if life.has(k):
			life[k] = (life[k] as Array).filter(func(p) -> bool: return not drin.call(p[1], p[2]))


static func pflanzen() -> Array:
	## Sträucher in den Beeten: dichte Reihe vor dem Foyer, lockerer Rosen- und Strauchstreifen an der alten Halle
	var aus: Array = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 1969
	var setze := func(s: float, v: float, y: float, k: float) -> void:
		var p := welt(s, v)
		aus.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(k, k * rng.randf_range(0.85, 1.2), k)), Vector3(p.x, y - 0.03, p.y)))
	var v := 57.3
	while v < 82.8:
		setze.call(65.25 + rng.randf_range(-0.25, 0.25), v, 2.02, rng.randf_range(0.42, 0.58))
		v += rng.randf_range(0.75, 1.05)
	v = 32.4
	while v > -3.0:
		setze.call(rng.randf_range(64.4, 65.4), v, ERDE, rng.randf_range(0.26, 0.50))
		if rng.randf() < 0.6:
			setze.call(rng.randf_range(62.6, 63.9), v - 0.6, ERDE, rng.randf_range(0.22, 0.42))
		v -= rng.randf_range(0.9, 1.7)
	var s := 2.0
	while s < 54.0:
		setze.call(s, rng.randf_range(-5.2, -4.4), ERDE, rng.randf_range(0.20, 0.36))
		s += rng.randf_range(1.0, 2.2)
	return aus
