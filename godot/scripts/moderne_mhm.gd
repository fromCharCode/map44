extends RefCounted
## Militärhistorisches Museum in der Albertstadt: Altbau, Keil und Vorplatz mit Stützmauer. Liste, Werkstoffe und Kartenanpassung für
## moderne.gd, Aufbau der Tabellen wie in moderne_altmarkt.gd. Höhe 0 der Modelle ist der Vorplatz am Haus, im Spiel 28,93.

const Altmarkt := preload("res://scripts/moderne_altmarkt.gd")
const GID := "DESNATPU1000I5X9"
const GIDS := [GID, "DESNATP1Ak0000To", "DESNATP1Ak0000Tq"]
const GRUPPE := "MilitaerMuseum"
const HELL := Vector3(1.0, 0.92, 0.79)
const WARM := Vector3(1.0, 0.86, 0.66)
# Achsen des Hauses wie in tools/blender/moderne/mhlib.py: s nach rechts, v nach vorn, Ursprung in der Mitte der Front
const MITTE := Vector2(2133.0, -3063.0)
const ACHSE := Vector2(0.880201, 0.474600)
const Y0 := 28.93

const FERN := {}
# gegen: Olbrichtplatz im Süden, Fahrzeughallen im Westen und Norden, Kasernenbauten im Osten
const GEGEN := [Vector4(130.0, 70.0, 45.0, 75.0), Vector4(12.0, 9.0, 8.0, 11.0)]
const STUFEN := Vector2(110.0, 280.0)
const BAUTEN := [
	{"file": "mh_mitte.glb", "x": 2136.797, "y": 28.93, "z": -3070.042, "yaw": -28.334, "name": "MuseumMitteltrakt", "gruppe": GRUPPE, "gids": GIDS, "gegen": GEGEN, "fern": FERN, "stufen": STUFEN},
	{"file": "mh_west.glb", "x": 2105.165, "y": 28.93, "z": -3112.092, "yaw": -28.334, "name": "MuseumWestfluegel", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": STUFEN},
	{"file": "mh_ost.glb", "x": 2189.048, "y": 28.93, "z": -3066.862, "yaw": -28.334, "name": "MuseumOstfluegel", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": STUFEN},
	# Das Nahmodell des Keils ist klein, durch die Lamellen sieht man das Tragwerk noch von der Stauffenbergallee
	{"file": "mh_spitze.glb", "x": 2145.478, "y": 28.93, "z": -3090.355, "yaw": -28.334, "name": "MuseumKeil", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": Vector2(110.0, 420.0)},
	{"file": "mh_platz.glb", "x": 2130.627, "y": 28.93, "z": -3058.599, "yaw": -28.334, "name": "MuseumVorplatz", "gruppe": GRUPPE, "gids": [], "gegen": GEGEN, "fern": FERN, "stufen": Vector2(100.0, 260.0)},
]

# Oberflächen im Shader landmark_stone, Farben linear als [hell, mittel, dunkel]
const FLAECHEN := {
	"MhPutz": [[0.745, 0.680, 0.515], [0.682, 0.616, 0.458], [0.440, 0.392, 0.290], {"korn": 0.14, "rau": 0.90, "jung": 0.12}],
	"MhSockel": [[0.480, 0.420, 0.330], [0.370, 0.320, 0.248], [0.165, 0.145, 0.114], {"korn": 0.45, "rau": 0.90}],
	"MhStein": [[0.600, 0.520, 0.400], [0.470, 0.402, 0.304], [0.215, 0.186, 0.144], {"korn": 0.36, "rau": 0.90, "jung": 0.10}],
	"MhSaeule": [[0.665, 0.580, 0.435], [0.545, 0.466, 0.340], [0.300, 0.256, 0.190], {"korn": 0.30, "rau": 0.88, "jung": 0.10}],
	"MhDach": [[0.400, 0.448, 0.478], [0.318, 0.360, 0.388], [0.178, 0.204, 0.222], {"falz": 0.60, "korn": 0.10, "rau": 0.46, "metall": 0.35}],
	# Stützmauer: brauner Bruchstein, darauf Kronenquader, von denen etwa jeder dritte erneuert ist
	"MhMauer": [[0.460, 0.365, 0.235], [0.300, 0.244, 0.164], [0.105, 0.090, 0.068], {"fuge": 0.012, "quader": [0.62, 0.31], "ton": 0.30, "streu": 0.16, "korn": 0.60, "rau": 0.94, "kipp": 0.05, "bosse": 0.03, "schar": 0.0}],
	"MhKrone": [[0.520, 0.440, 0.320], [0.275, 0.254, 0.212], [0.080, 0.077, 0.069], {"korn": 0.50, "rau": 0.92}],
	"MhStufe": [[0.520, 0.500, 0.452], [0.410, 0.394, 0.355], [0.205, 0.198, 0.180], {"korn": 0.40, "rau": 0.88}],
}

# [Farbe linear, Rauheit, Metall]; Rauheit -1 nimmt GLAS_RAU
const EINFACH := {
	"MhLuft": [Color(0.014, 0.014, 0.015), 0.90, 0.0],
	"MhDunkel": [Color(0.030, 0.031, 0.033), 0.85, 0.0],
	"MhEdel": [Color(0.500, 0.505, 0.510), 0.28, 0.9],
	"MhMilch": [Color(0.540, 0.590, 0.605), 0.30, 0.0],
	"MhOberlicht": [Color(0.022, 0.028, 0.030), -1.0, 0.0],
}

# Räume hinter klarem Glas (moderne_innen.gdshader): [Farbe linear, Muster, Rauheit]
const INNEN := {
	"MhIBoden": [Color(0.200, 0.192, 0.178), 2, 0.35, {"lampe": HELL}],
	"MhIWand": [Color(0.720, 0.710, 0.680), 0, 0.88, {"lampe": HELL}],
	"MhIStein": [Color(0.440, 0.370, 0.262), 0, 0.88, {"lampe": WARM}],
	"MhIDecke": [Color(0.720, 0.715, 0.695), 0, 0.90, {"lampe": HELL}],
	"MhISchwarz": [Color(0.020, 0.020, 0.021), 0, 0.45, {"lampe": HELL}],
	"MhILicht": [Color(0.800, 0.780, 0.720), 5, 0.60, {"lampe": HELL}],
}

# Holz, Bleche und Beläge (moderne_halle.gdshader): [Farbe linear, Rauheit, Metall, Wetterspuren, Muster, weitere Werte]
const HALLE := {
	"MhHolz": [Color(0.112, 0.020, 0.018), 0.42, 0.0, 0.12, 0, {}],
	"MhTuer": [Color(0.125, 0.020, 0.016), 0.45, 0.0, 0.15, 0, {}],
	"MhTorgrau": [Color(0.290, 0.310, 0.322), 0.45, 0.2, 0.18, 0, {}],
	"MhLuftbl": [Color(0.180, 0.150, 0.125), 0.55, 0.2, 0.20, 0, {}],
	"MhMessing": [Color(0.420, 0.270, 0.095), 0.35, 0.9, 0.20, 0, {}],
	"MhZink": [Color(0.300, 0.338, 0.365), 0.48, 0.5, 0.35, 0, {}],
	"MhZinkhell": [Color(0.500, 0.522, 0.540), 0.44, 0.5, 0.25, 0, {}],
	"MhGuss": [Color(0.160, 0.166, 0.172), 0.50, 0.4, 0.30, 0, {}],
	"MhRohr": [Color(0.250, 0.260, 0.268), 0.40, 0.5, 0.20, 0, {}],
	"MhStahl": [Color(0.062, 0.065, 0.068), 0.42, 0.3, 0.08, 0, {}],
	"MhPlatten": [Color(0.360, 0.348, 0.318), 0.80, 0.0, 0.35, 1, {"platte": Vector2(0.80, 0.80), "fuge": 0.006, "wechsel": 0.08, "versatz": 0.0}],
	# Vorplatz: helles Granitkleinpflaster, die schrägen Wege aus großen Betonfeldern
	"MhPflaster": [Color(0.440, 0.442, 0.436), 0.84, 0.0, 0.38, 1, {"platte": Vector2(0.115, 0.115), "fuge": 0.008, "wechsel": 0.16, "versatz": 0.5}],
	"MhWeg": [Color(0.500, 0.488, 0.452), 0.85, 0.0, 0.40, 1, {"platte": Vector2(2.40, 2.40), "fuge": 0.008, "wechsel": 0.05, "versatz": 0.0}],
	"MhBord": [Color(0.510, 0.500, 0.470), 0.84, 0.0, 0.30, 0, {}],
	"MhBeton": [Color(0.620, 0.612, 0.585), 0.80, 0.0, 0.35, 0, {}],
	"MhLeiste": [Color(0.640, 0.632, 0.605), 0.60, 0.0, 0.20, 0, {}],
	"MhStele": [Color(0.300, 0.312, 0.322), 0.42, 0.5, 0.15, 0, {}],
	# Keil: Tragwerk, Kantenbleche, Dach und die fein gelochten Rückseiten
	"MhTraeger": [Color(0.500, 0.508, 0.510), 0.48, 0.2, 0.15, 0, {}],
	"MhKante": [Color(0.220, 0.232, 0.242), 0.40, 0.5, 0.12, 0, {}],
	"MhRandblech": [Color(0.660, 0.672, 0.680), 0.42, 0.3, 0.25, 0, {}],
	"MhDachbahn": [Color(0.420, 0.414, 0.396), 0.90, 0.0, 0.50, 1, {"platte": Vector2(1.5, 10.0), "fuge": 0.010, "wechsel": 0.04, "versatz": 0.0}],
	"MhTechnik": [Color(0.620, 0.632, 0.640), 0.46, 0.3, 0.22, 1, {"platte": Vector2(0.90, 60.0), "fuge": 0.012, "wechsel": 0.03, "versatz": 0.0}],
	"MhFein": [Color(0.260, 0.272, 0.282), 0.45, 0.5, 0.12, 9, {"platte": Vector2(2.40, 1.20), "fuge": 0.008, "wechsel": 0.04, "offen": 0.30}],
	# Weitstufe: Lamellen und Lücken zusammengerechnet
	"MhKeilF": [Color(0.480, 0.492, 0.505), 0.50, 0.20, 0.08, 0, {}],
}

# [Farbe linear, Lichtfarbe, Leuchtdichte am Tag, bei Nacht]
const LEUCHTEN := {
	"MhLicht": [Color(0.70, 0.71, 0.68), Color(1.0, 0.93, 0.82), 0.2, 6.0],
}
const KLAR := {
	"MhGlas": {"toenung": 0.26},
}
# MhWurf fehlt hier mit Absicht: Diese Fläche wirft den Schatten der offenen Spitze
const DURCHSICHTIG := ["MhLamF", "MhLamW", "MhLamS", "MhLamN", "MhLamD"]

# Lamellen (moderne_lamelle.gdshaderinc). Teilung, Reihen und Achsen druckt tools/blender/moderne/mh_spitze.py mit werte()
const LAMELLEN := {
	"MhLamF": {"farbe": Vector3(0.640, 0.655, 0.672), "teilung": 0.3950, "breit": 0.29, "reihe": Vector2(-0.1522, 2.2640), "quer": Vector3(0.7572, -0.1498, -0.6358), "laengs": Vector3(0.3158, 0.9360, 0.1557)},
	"MhLamW": {"farbe": Vector3(0.640, 0.655, 0.672), "teilung": 0.3970, "breit": 0.29, "reihe": Vector2(0.1595, 2.3568), "quer": Vector3(-0.2176, 0.1190, 0.9688), "laengs": Vector3(0.0739, 0.9917, -0.1052)},
	"MhLamS": {"farbe": Vector3(0.650, 0.668, 0.685), "teilung": 0.6411, "breit": 0.52, "reihe": Vector2(-0.1181, 2.5581), "quer": Vector3(-0.7056, 0.3117, 0.6364), "laengs": Vector3(0.4041, 0.9147, 0.0), "offen": 0.0},
	"MhLamN": {"farbe": Vector3(0.520, 0.540, 0.560), "teilung": 0.3580, "breit": 0.33, "reihe": Vector2(0.1258, 60.4730), "quer": Vector3(-0.9873, -0.0987, 0.1247), "laengs": Vector3(0.0, 0.7842, 0.6205), "offen": 0.0, "verbinder": 0.0},
	# gedrehte Lamellen im Sichtband, jede ist ein eigenes Blech
	"MhLamD": {"farbe": Vector3(0.640, 0.655, 0.672), "teilung": 0.3950, "breit": 0.29, "tief": 0.0, "verbinder": 0.0},
}

# Haus samt Höfen in Spielkoordinaten
const UMRISS: Array[Vector2] = [Vector2(2117.28, -3162.37), Vector2(2224.48, -3104.57), Vector2(2183.67, -3028.86), Vector2(2076.46, -3086.67)]
const ORT := {"gid": GID, "gids": GIDS, "umriss": UMRISS, "boeden": []}
# Höhe am Fuß der Stützmauer über s, relativ zum Vorplatz (Oberflächenmodell); gleichlautend in tools/blender/moderne/mh_platz.py
const FUSS: Array[Vector2] = [Vector2(-95, -0.60), Vector2(-90, -0.62), Vector2(-80, -0.91), Vector2(-70, -1.40), Vector2(-60, -1.93), Vector2(-50, -2.53), Vector2(-40, -3.09), Vector2(-30, -3.55), Vector2(-20, -3.85),
	Vector2(-10, -4.02), Vector2(0, -4.08), Vector2(10, -4.00), Vector2(20, -3.85), Vector2(30, -3.66), Vector2(40, -3.15), Vector2(50, -2.57), Vector2(60, -1.95), Vector2(70, -1.43), Vector2(80, -0.90), Vector2(90, -0.50), Vector2(95, -0.35)]


static func haus(x: float, z: float) -> Vector2:
	var d := Vector2(x, z) - MITTE
	return Vector2(d.dot(ACHSE), d.dot(Vector2(-ACHSE.y, ACHSE.x)))


static func welt(s: float, v: float) -> Vector2:
	return MITTE + ACHSE * s + Vector2(-ACHSE.y, ACHSE.x) * v


static func bereich() -> Rect2:
	return Rect2(welt(-100.0, -86.0), Vector2.ZERO).expand(welt(100.0, -86.0)).expand(welt(-100.0, 71.0)).expand(welt(100.0, 71.0))


static func platz(v: float) -> float:
	return -0.56 * clampf((v - 8.0) / 32.0, 0.0, 1.0)


static func unten(s: float, v: float) -> float:
	var y := FUSS[0].y
	for i in FUSS.size() - 1:
		if s >= FUSS[i].x:
			y = lerpf(FUSS[i].y, FUSS[i + 1].y, clampf((s - FUSS[i].x) / (FUSS[i + 1].x - FUSS[i].x), 0.0, 1.0))
	return y - 0.035 * maxf(v - 52.0, 0.0)


static func boden(s: float, v: float, alt: float) -> float:
	## Geländehöhe relativ zum Vorplatz. Das Raster hat 1 m und die Mauer steht schräg darin: Schon ab v 43,35 gilt die untere Höhe, damit
	## die Böschung zwischen zwei Rasterpunkten ganz hinter der Mauer bleibt. Den Streifen darüber deckt der Belag des Modells
	if v > 43.35:
		var u := unten(s, v)
		if s > -15.4 and s < 15.2 and v < 50.6:
			return u - 0.25
		if s > -9.3 and s < 8.4 and v < 64.2:
			return minf(u - 0.2, -4.45)
		if absf(s + 0.45) < 10.5 and v >= 64.2:             # Austritt der Freitreppe
			return lerpf(-4.33, alt, smoothstep(66.5, 70.0, v))
		var rand := smoothstep(-95.0, -87.0, s) * (1.0 - smoothstep(85.2, 93.0, s))
		if v < 47.0:
			return lerpf(alt, u, rand)
		if v < 54.0:                                        # verschmierte Mauerkrone der Laserdaten
			return lerpf(alt, minf(alt, u + 0.04), rand)
		return alt
	var weg := maxf(maxf(-94.5 - s, s - 92.0), 0.0)
	if v < 4.6:
		var hof := Vector2(maxf(maxf(-68.0 - s, s - 67.5), 0.0), maxf(-80.0 - v, 0.0)).length()
		weg = minf(Vector2(weg, 4.6 - v).length(), hof)
	return lerpf(platz(v) - 0.03, alt, smoothstep(0.0, 5.0, weg))


static func ebnen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float) -> PackedFloat32Array:
	var bb := bereich()
	for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
		for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
			var q := haus(ox + x, oz + z)
			if absf(q.x) > 100.0 or q.y < -86.0 or q.y > 71.0:
				continue
			var i := z * w + x
			h[i] = Y0 + boden(q.x, q.y, h[i] - Y0)
	return h


static func belag(s: float, v: float) -> int:
	## 1 befestigt, 0 Rasen, -1 außerhalb. Grenzen wie in mh_platz.py
	if v < 4.6:
		return 1 if s > -68.0 and s < 67.5 and v > -80.0 else -1
	if s < -94.5 or s > 92.0 or v > 65.5:
		return -1
	if v > 44.75:
		return 1 if (v < 50.6 and s > -15.4 and s < 15.2) or (s > -9.3 and s < 8.4) else -1
	if v < 12.2 or v > 42.0 or (s > -6.0 and s < 5.1):
		return 1
	if s < 0.0:                                             # schräger Weg vom Westflügel zur Mitte
		return 1 if s > -77.0 + (v - 12.2) * 2.7734 and s < -62.0 + (v - 12.2) * 2.7317 else 0
	return 1 if s > 38.4 - (v - 12.2) * 0.9631 and s < 45.2 - (v - 12.2) * 0.9799 else 0


static func maske(bild: Image, ecke: Vector2, je_m: float) -> void:
	maskieren(bild, ecke, je_m, bereich(), haus, belag)


static func maskieren(bild: Image, ecke: Vector2, je_m: float, bb: Rect2, achsen: Callable, art: Callable) -> void:
	## Bodenmaske nach den wirklichen Wegen: Unter den Belägen des Modells wächst kein Gras, und die Wege der Karte quer durch Rasen und
	## Höfe verschwinden. Ein Feld ist 1 m groß, so fein lädt terrain.gd die Maske hoch. art(s, v) in Hausachsen wie belag()
	if bild == null:
		return
	var n := maxi(1, roundi(je_m))
	var fest := Color(0.0, 1.0, 0.0, 0.0)
	var gruen := Color(0.0, 0.0, 0.0, 0.0)
	var ganz := Rect2i(Vector2i.ZERO, bild.get_size())
	for z in range(floori(bb.position.y - ecke.y), ceili(bb.end.y - ecke.y)):
		for x in range(floori(bb.position.x - ecke.x), ceili(bb.end.x - ecke.x)):
			var feld := Rect2i(x * n, z * n, n, n).intersection(ganz)
			if feld.size.x <= 0 or feld.size.y <= 0:
				continue
			var q: Vector2 = achsen.call(ecke.x + x + 0.5, ecke.y + z + 0.5)
			var b: int = art.call(q.x, q.y)
			if b >= 0:
				bild.fill_rect(feld, fest if b == 1 else gruen)
	if bild.has_mipmaps():
		bild.generate_mipmaps()


static func karte(city: Dictionary) -> void:
	Altmarkt.karte(city, ORT)
	# Ein Baum der Karte steht mitten im Rasen, dort ist nur die Reihe an der Mauer echt
	city["trees"] = (city.get("trees", []) as Array).filter(func(t) -> bool:
		var q := haus(t[0], t[1])
		return absf(q.x) > 94.0 or q.y < 0.0 or q.y > 36.0)
	# Stützmauer und Freitreppe bringt das Modell mit
	var alle := func(pts: Array, s: float, v0: float, v1: float) -> bool: return pts.all(func(p) -> bool:
		var q := haus(p[0], p[1])
		return absf(q.x) < s and q.y > v0 and q.y < v1)
	city["barriers"] = (city.get("barriers", []) as Array).filter(func(b) -> bool: return not (String(b["kind"]) == "wall" and alle.call(b["pts"], 89.0, 42.0, 67.0)))
	city["steps"] = (city.get("steps", []) as Array).filter(func(t) -> bool: return not alle.call(t["pts"], 10.0, 45.0, 68.0))
	# Fahrradständer beiderseits der Treppe zwei Meter von den Lichtstelen abrücken
	var ab := Vector2(-ACHSE.y, ACHSE.x) * 2.0
	var life: Dictionary = city.get("life", {})
	for liste: Array in [[city.get("props", []), 0], [life.get("furniture", []), 1]]:
		for p: Array in liste[0]:
			var i: int = liste[1]
			var q := haus(p[i], p[i + 1])
			if absf(q.x) < 15.0 and q.y > 53.5 and q.y < 57.5:
				p[i] += ab.x
				p[i + 1] += ab.y


static func werkstoffe(mats: Dictionary, noise: Texture2D) -> void:
	for nm: String in LAMELLEN:
		var teile: Array[ShaderMaterial] = []
		for datei: String in ["moderne_lamelle", "moderne_lamelle_innen"]:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/%s.gdshader" % datei)
			m.set_shader_parameter("noise_tex", noise)
			for k: String in LAMELLEN[nm]:
				m.set_shader_parameter(k, LAMELLEN[nm][k])
			teile.append(m)
		teile[1].render_priority = -1                      # Innenseiten vor den Außenseiten
		teile[0].next_pass = teile[1]
		mats[nm] = teile[0]
	var wurf := ShaderMaterial.new()
	wurf.shader = load("res://shaders/moderne_wurf.gdshader")
	mats["MhWurf"] = wurf
