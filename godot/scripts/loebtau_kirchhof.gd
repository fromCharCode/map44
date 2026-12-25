extends RefCounted
## Umfeld der Kirchen und Friedhöfe in Löbtau: Kartendaten, Bodenbelag, Geländekante am Alten Annenfriedhof, Hecken und Beetpflanzen.
## Zäune, Mauern und Tore stehen in den Modellen *_hof.glb (tools/loebtau/kirchen/), die Einträge der Karte an ihrer Stelle entfallen.
## Aufgerufen von loebtau_kirchen.gd im Faden der Kachel.

const KACHEL := "408_5654"
const GartenLod := preload("res://scripts/garten_lod.gd")
const ParkGardens := preload("res://scripts/park_gardens.gd")

## Befestigte Flächen aus dem Luftbild: Kanal der Bodenmaske (g Platten, b Pflaster), Umriss, ausgesparte Fläche
const FLAECHEN := [
	["b", [[-2127.3, 551.0], [-2126.0, 556.0], [-2126.6, 566.0], [-2104.5, 551.5], [-2101.5, 549.5], [-2104.5, 545.0], [-2107.0, 543.0], [-2110.0, 546.0], [-2121.0, 549.0]], []],
	["b", [[-2443.0, 791.0], [-2434.0, 790.2], [-2434.4, 809.8], [-2442.0, 810.6]], []],
	["g", [[-2238.5, 830.5], [-2231.2, 830.5], [-2230.6, 850.0], [-2238.0, 850.0], [-2246.0, 850.5], [-2247.0, 848.3], [-2238.0, 847.6]], []],
	# Hof der Hoffnungskirche: Parkplatz mit Baumbeet, daneben die Zufahrt und der Weg zum Gemeindehaus
	["b", [[-2579.0, 1331.0], [-2563.4, 1330.0], [-2562.8, 1355.0], [-2578.4, 1356.2]], [[-2573.8, 1331.4], [-2570.4, 1331.2], [-2570.2, 1334.6], [-2573.6, 1334.8]]],
	["g", [[-2581.8, 1328.0], [-2559.8, 1326.8], [-2559.6, 1329.0], [-2557.2, 1355.0], [-2557.0, 1358.0], [-2562.2, 1358.2], [-2562.8, 1355.0], [-2563.4, 1330.0], [-2581.6, 1331.2]], []],
	["b", [[-2558.2, 1343.0], [-2552.4, 1342.8], [-2551.8, 1351.0], [-2557.4, 1351.4]], []],
]

## Oberkante der Stützmauer am Alten Annenfriedhof, außen (Nordwesten) liegt links der Laufrichtung. Gleiche Werte und Regel wie in
## tools/loebtau/kirchen/alt_hof.py
const STUETZE := [[-1383.3, 1588.7], [-1370.3, 1577.4], [-1356.1, 1572.9], [-1353.8, 1575.1], [-1282.2, 1504.9], [-1246.1, 1495.1], [-1231.8, 1489.8], [-1218.2, 1485.1]]
const ALTER_FRIEDHOF := Rect2(-1390.0, 1484.0, 280.0, 266.0)

## Freitreppen aus Modellen: Vorderkante links, rechts, Tiefe, Höhe unten und oben. Der Hang wird darunter abgesenkt, sonst stünde Rasen
## auf den Stufen (frieden_hof.py)
const TREPPEN := [[-2127.6, 551.3, -2121.7, 549.55, 6.0, 14.794, 16.02]]

## Geschnittene Hecken: [Höhe, Breite, Punkte]
const HECKEN := [
	[1.5, 0.9, [[-2510.4, 1353.0], [-2474.4, 1350.4]]],                      # hinter dem hohen Lattenzaun der Hoffnungskirche
	[0.95, 0.7, [[-2515.0, 1353.9], [-2553.0, 1356.8]]],
	[1.0, 0.6, [[-2581.8, 1327.6], [-2579.9, 1356.6]]],                      # Parkplatz
	[0.9, 0.6, [[-2579.0, 1341.6], [-2575.2, 1342.0]]],
	[0.9, 0.6, [[-2568.0, 1341.4], [-2564.8, 1341.2]]],
	[1.1, 0.6, [[-2441.0, 821.2], [-2424.0, 819.8]]],                        # Vorhof der Friedhofsarkaden
	[1.6, 0.8, [[-2450.8, 1264.9], [-2466.3, 1269.0]]],                      # Südgrenze Neuer Annenfriedhof
	[1.0, 0.6, [[-2552.9, 1066.4], [-2552.8, 1068.6], [-2554.2, 1071.0], [-2556.6, 1072.0], [-2559.4, 1071.2], [-2561.1, 1068.8], [-2561.1, 1066.8]]],      # Rund um das Kreuz
	[1.0, 0.6, [[-2553.7, 1065.1], [-2555.6, 1063.8], [-2557.4, 1063.6]]],
	[1.5, 0.6, [[-1247.5, 1515.2], [-1244.1, 1515.2], [-1244.1, 1518.7], [-1247.5, 1518.7], [-1247.5, 1515.2]]],      # um den Obelisken von 1849
]

## Bepflanzte Beete: [Mitte x, z, Drehung, Länge, Breite, Höhe der Erde über dem Gelände, Pflanzen]
const BEETE := [
	[-2417.1, 815.9, 86.5, 7.2, 1.1, 0.05, ["buchs_a", "polster_rot"]],
	[-2459.6, 818.9, 86.0, 5.4, 1.0, 0.05, ["buchs_a", "polster_rot"]],
	[-2123.2, 564.8, -35.0, 1.5, 0.5, 0.53, ["polster_grau", "polster_rot"]],
	[-2119.4, 562.1, -35.0, 1.5, 0.5, 0.53, ["polster_rot", "polster_grau"]],
	[-2114.9, 559.0, -35.0, 1.5, 0.5, 0.53, ["polster_grau", "polster_rot"]],
	[-2110.0, 555.6, -35.0, 1.5, 0.5, 0.53, ["polster_rot", "polster_grau"]],
	[-2106.0, 552.8, -35.0, 1.5, 0.5, 0.53, ["polster_grau", "polster_rot"]],
]

# Bäume beider Friedhöfe, deren Nadelbaum-Kennzeichen dem laublosen Luftbild vom 11.03.2022 widerspricht: im Bild kahl (LAUB) oder immergrün (NADEL).
# Die Art zeigt das Luftbild nicht, deshalb wechselt nur das Kennzeichen.
const LAUB: Array[Vector2] = [
	Vector2(-2560.3, 850.9), Vector2(-2349.5, 898.5), Vector2(-2450.5, 909.5), Vector2(-2335.5, 909.5), Vector2(-2555.2, 924.9), Vector2(-2468.5, 939.5), Vector2(-2500.5, 948.5),
	Vector2(-2455.5, 953.5), Vector2(-2452.5, 965.5), Vector2(-2396.5, 974.5), Vector2(-2545.1, 977.0), Vector2(-2440.5, 983.5), Vector2(-2542.5, 990.0), Vector2(-2542.5, 990.5),
	Vector2(-2515.5, 990.5), Vector2(-2394.5, 1000.5), Vector2(-2458.5, 1002.5), Vector2(-2448.5, 1002.5), Vector2(-2440.5, 1030.5), Vector2(-2434.5, 1030.5), Vector2(-2424.5, 1030.5),
	Vector2(-2443.5, 1034.5), Vector2(-2435.5, 1035.5), Vector2(-2363.5, 1042.5), Vector2(-2583.5, 1051.5), Vector2(-2400.5, 1051.5), Vector2(-2338.5, 1058.5), Vector2(-2398.5, 1060.5),
	Vector2(-2500.5, 1071.5), Vector2(-2488.5, 1072.5), Vector2(-2470.5, 1073.5), Vector2(-2587.5, 1077.5), Vector2(-2580.3, 1078.9), Vector2(-2491.5, 1079.5), Vector2(-2581.4, 1085.2),
	Vector2(-2579.1, 1085.3), Vector2(-2582.9, 1085.8), Vector2(-2348.5, 1087.5), Vector2(-2576.5, 1089.5), Vector2(-2344.5, 1090.5), Vector2(-2548.8, 1092.7), Vector2(-2309.5, 1109.5),
	Vector2(-2430.5, 1113.5), Vector2(-2330.5, 1148.5), Vector2(-2332.5, 1152.5), Vector2(-2328.5, 1154.5), Vector2(-2373.5, 1156.5), Vector2(-2346.5, 1187.5), Vector2(-2316.5, 1191.5),
	Vector2(-2354.5, 1192.5), Vector2(-2369.5, 1196.5), Vector2(-2377.5, 1197.5), Vector2(-2389.5, 1198.5), Vector2(-2373.5, 1199.5), Vector2(-2376.5, 1224.5), Vector2(-2384.5, 1225.5),
	Vector2(-2413.5, 1239.5), Vector2(-2423.5, 1250.5), Vector2(-2551.5, 1279.5), Vector2(-1214.5, 1548.5), Vector2(-1206.5, 1551.5), Vector2(-1242.5, 1555.5), Vector2(-1233.5, 1556.5),
	Vector2(-1233.5, 1565.5), Vector2(-1238.5, 1611.5), Vector2(-1229.5, 1611.5), Vector2(-1316.5, 1621.5), Vector2(-1252.5, 1637.5), Vector2(-1200.5, 1663.5), Vector2(-1226.5, 1671.5),
	Vector2(-1277.5, 1672.5), Vector2(-1219.5, 1675.5), Vector2(-1216.5, 1680.5), Vector2(-1274.5, 1685.5),
]
const NADEL: Array[Vector2] = [
	Vector2(-2494.5, 806.5), Vector2(-2359.5, 809.5), Vector2(-2356.5, 817.5), Vector2(-2490.5, 819.5), Vector2(-2566.5, 826.5), Vector2(-2378.5, 829.5), Vector2(-2559.4, 843.4),
	Vector2(-2380.5, 903.5), Vector2(-2327.5, 928.5), Vector2(-2484.5, 939.5), Vector2(-2332.5, 987.5), Vector2(-2330.5, 991.5), Vector2(-2429.5, 1043.5), Vector2(-2388.5, 1067.5),
	Vector2(-2332.5, 1070.5), Vector2(-2327.5, 1073.5), Vector2(-2525.0, 1089.3), Vector2(-2497.5, 1133.5), Vector2(-2516.5, 1152.5), Vector2(-2335.5, 1202.5), Vector2(-1209.5, 1503.5),
	Vector2(-1238.5, 1523.5), Vector2(-1240.5, 1532.5), Vector2(-1154.5, 1576.5), Vector2(-1281.5, 1613.5),
]


static func daten(tile: Tile) -> void:
	if tile.key != KACHEL:
		return
	var city: Dictionary = tile.city
	var bleibt: Array = []
	for b: Dictionary in city.get("barriers", []):
		var p: Array = b["pts"]
		var a := Vector2(p[0][0], p[0][1])
		# Lattenzäune der Hoffnungskirche stehen im Modell
		if b["kind"] == "fence" and (a.distance_to(Vector2(-2553.8, 1357.8)) < 1.0 or a.distance_to(Vector2(-2509.8, 1354.3)) < 1.0):
			continue
		if b["kind"] == "wall" and p.all(func(q: Array) -> bool: return ALTER_FRIEDHOF.has_point(Vector2(q[0], q[1]))):
			b["_ufer"] = true                  # walls.gd lässt solche Mauern aus, Gelände und Bewuchs kennen sie weiter
		elif b["kind"] == "retaining_wall":
			var k := p.find_custom(func(q: Array) -> bool: return Vector2(q[0], q[1]).distance_to(Vector2(-1218.23, 1485.06)) < 0.5)
			if k > 0 and k < p.size() - 1:       # nur das Stück am Friedhof kommt aus dem Modell
				var rest := b.duplicate()
				rest["pts"] = p.slice(0, k + 1)
				bleibt.append(rest)
				b["pts"] = p.slice(k)
				b["_ufer"] = true
				# Der Zwischenspeicher des Straßenraums prüft die Kartendaten, nicht dieses Skript: Andere Flächen brauchen eine andere Kennung
				b["_belag"] = hash([FLAECHEN, STUETZE, TREPPEN, Belag.STAND])
		bleibt.append(b)
	city["barriers"] = bleibt
	# Die Freitreppe der Friedenskirche steht im Modell, der Fahrradständer der Karte läge mitten darin
	city["steps"] = (city.get("steps", []) as Array).filter(func(s: Dictionary) -> bool:
		return Vector2(s["pts"][0][0], s["pts"][0][1]).distance_to(Vector2(-2121.89, 549.02)) > 0.5)
	for q: Array in city.get("props", []):
		if String(q[3]) == "bicycle_parking" and Vector2(q[0], q[1]).distance_to(Vector2(-2121.07, 547.86)) < 0.5:
			q[0] = -2117.5
			q[1] = 548.6
	var art := {}
	for q in LAUB:
		art[q] = 0
	for q in NADEL:
		art[q] = 1
	for b: Array in city.get("trees", []):
		var q := Vector2(b[0], b[1])
		if art.has(q):
			b[4] = art[q]
	city["_fix"] = (city.get("_fix", []) as Array) + [Belag.new(tile)]


static func nach(tile: Tile) -> void:
	if tile.key != KACHEL:
		return
	var t: Terrain = tile.terrain
	GroundCover.haeuser_sperren(t, FLAECHEN.map(func(f: Array) -> Array: return [f[1]]))
	var knoten := Node3D.new()
	knoten.name = "KirchhoefeLoebtau"
	tile.add_child(knoten)
	var hecken: Array = HECKEN.map(func(h: Array) -> Dictionary: return {"art": "schnitt", "hoehe": h[0], "breite": h[1], "punkte": h[2]})
	ParkGardens.hecken(knoten, t, hecken, 320.0)
	var lod := GartenLod.new()
	lod.feld = 110.0
	knoten.add_child(lod)
	var gruppen := {}
	for b: Array in BEETE:
		var w := deg_to_rad(float(b[2]))
		var n := maxi(2, roundi(float(b[3]) / 0.5))
		for i in n:
			var r := TreeModels.hash01(float(b[0]) + i * 2.3, float(b[1]) - i * 1.1)
			var art: String = b[6][i % 2]
			var q := Vector2((float(i) + 0.5) / n - 0.5, (r - 0.5) * 0.5) * Vector2(b[3], b[4])
			var x := float(b[0]) + cos(w) * q.x + sin(w) * q.y
			var z := float(b[1]) - sin(w) * q.x + cos(w) * q.y
			var g := lerpf(0.42, 0.6, fposmod(r * 29.0, 1.0)) * (0.55 if art == "buchs_a" else 1.0)
			if not gruppen.has(art):
				gruppen[art] = []
			gruppen[art].append(Transform3D(Basis(Vector3.UP, r * TAU * 3.0) * Basis.from_scale(Vector3.ONE * g), Vector3(x, t.height_at(x, z) + float(b[5]), z)))
	for art: String in gruppen:
		lod.stuecke(art, gruppen[art], 110.0, true)


## Eintrag für tile.city["_fix"] wie bei RoadFix: terrain.gd ruft _paint, bevor es den Straßenraum rechnet und ablegt
class Belag:
	extends RefCounted
	const STAND := 1                            # hochzählen, wenn sich die Rechnung unten ändert
	var _old: Array = []
	var _new: Array = []
	var _tile: Tile

	func _init(tile: Tile) -> void:
		_tile = tile

	func _rows(_o: Vector2, _f: float, _last: Vector2i) -> Array:
		return []                               # keine Wege verlegt, die Kantenrampen bleiben

	func _paint(mask: Image, o: Vector2, f: float) -> void:
		for fl: Array in FLAECHEN:
			var p := _punkte(fl[1])
			var loch := _punkte(fl[2])
			var bb := Rect2(p[0], Vector2.ZERO)
			for q in p:
				bb = bb.expand(q)
			var farbe := Color(0, 1, 0) if fl[0] == "g" else Color(0, 0, 1)
			for z in range(maxi(int((bb.position.y - o.y) * f), 0), mini(int((bb.end.y - o.y) * f) + 1, mask.get_height())):
				for x in range(maxi(int((bb.position.x - o.x) * f), 0), mini(int((bb.end.x - o.x) * f) + 1, mask.get_width())):
					var q := Vector2(x + 0.5, z + 0.5) / f + o
					if not Geometry2D.is_point_in_polygon(q, p) or (not loch.is_empty() and Geometry2D.is_point_in_polygon(q, loch)):
						continue
					var m := mask.get_pixel(x, z)
					if m.r < 0.5:                    # Fahrbahnen behalten ihren Belag
						mask.set_pixel(x, z, Color(farbe.r, farbe.g, farbe.b, m.a))
		_kante(_tile.terrain)
		_treppen(_tile.terrain)

	static func _punkte(liste: Array) -> PackedVector2Array:
		var p := PackedVector2Array()
		for q: Array in liste:
			p.append(Vector2(q[0], q[1]))
		return p

	## Der Friedhof endet nach Nordwesten an einer rund 9,5 m hohen Mauer. Das Höhenraster zeigt dort eine Böschung, die bis zu 5 m in den
	## Friedhof reicht. Innen gilt deshalb die Höhe 8,5 m vor der Mauer, außen die Höhe 9,5 m dahinter
	static func _kante(t: Terrain) -> void:
		var linie := _punkte(STUETZE)
		var o := t.center - Vector2.ONE * t.world_size * 0.5
		var bb := Rect2(linie[0], Vector2.ZERO)
		for q in linie:
			bb = bb.expand(q)
		bb = bb.grow(9.0)
		var roh := t.heights.duplicate()
		for k in 2:
			var h := t.heights if k == 0 else t._col
			var w := t.grid_w + k
			var off := 0.5 if k == 0 else 0.0      # Höhenkarte: Rasterpunkte in Zellmitte, Kollision: auf den Ecken
			if h.size() != w * w:
				continue
			for z in range(maxi(int(bb.position.y - o.y), 0), mini(int(bb.end.y - o.y) + 1, w)):
				for x in range(maxi(int(bb.position.x - o.x), 0), mini(int(bb.end.x - o.x) + 1, w)):
					var p := Vector2(x + off, z + off) + o
					var best := INF
					var ziel := Vector2.ZERO
					var innen := false
					for i in linie.size() - 1:
						var d := linie[i + 1] - linie[i]
						var a := (p - linie[i]).dot(d) / d.length_squared()
						if (i == 0 and a < 0.0) or (i == linie.size() - 2 and a > 1.0):
							continue
						var q := linie[i] + d * clampf(a, 0.0, 1.0)
						var n := Vector2(d.y, -d.x).normalized()
						var e := p.distance_to(q)
						if e >= absf(best):
							continue
						best = e if (p - q).dot(n) >= 0.0 else -e
						innen = best < 0.8
						ziel = q - n * 8.5 if innen else q + n * 9.5
					if best <= -8.0 or best >= 9.0:
						continue
					var y := _hoehe(roh, t.grid_w, ziel - o)
					h[z * w + x] = maxf(h[z * w + x], y) if innen else minf(h[z * w + x], y)
			if k == 0:
				t.heights = h
			else:
				t._col = h

	static func _treppen(t: Terrain) -> void:
		var o := t.center - Vector2.ONE * t.world_size * 0.5
		for k in 2:
			var h := t.heights if k == 0 else t._col
			var w := t.grid_w + k
			var off := 0.5 if k == 0 else 0.0
			if h.size() != w * w:
				continue
			for s: Array in TREPPEN:
				var a := Vector2(s[0], s[1])
				var d := Vector2(s[2], s[3]) - a
				var n := Vector2(d.y, -d.x).normalized()      # bergauf
				var tief := float(s[4])
				var m := a + d * 0.5 + n * tief * 0.5
				var r := ceili(d.length() * 0.5 + tief)
				for z in range(maxi(int(m.y - o.y) - r, 0), mini(int(m.y - o.y) + r, w)):
					for x in range(maxi(int(m.x - o.x) - r, 0), mini(int(m.x - o.x) + r, w)):
						var q := Vector2(x + off, z + off) + o - a
						var f := q.dot(n) / tief
						var quer := q.dot(d.normalized())
						if f > 0.0 and f < 1.0 and quer > -0.5 and quer < d.length() + 0.5:
							h[z * w + x] = minf(h[z * w + x], lerpf(s[5], s[6], f) - 0.12)
			if k == 0:
				t.heights = h
			else:
				t._col = h

	static func _hoehe(h: PackedFloat32Array, w: int, p: Vector2) -> float:
		var u := clampf(p.x - 0.5, 0.0, w - 1.001)
		var v := clampf(p.y - 0.5, 0.0, w - 1.001)
		var i := int(v) * w + int(u)
		return lerpf(lerpf(h[i], h[i + 1], u - int(u)), lerpf(h[i + w], h[i + w + 1], u - int(u)), v - int(v))
