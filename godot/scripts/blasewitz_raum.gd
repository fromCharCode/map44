extends RefCounted
## Blasewitz, Straßenraum: Einfriedungen, Beläge und Elbwiese. Die Zäune selbst baut vorgarten.gd aus assets/stadtteile/gaerten,
## die Züge dafür legt tools/blasewitz/raum/einfriedung.py fest.

const DIR := "res://assets/models/blasewitz/raum/"
# Loschwitzer Straße zwischen Königsheimplatz und Händelstraße (OSM-Wege). Luftbild März 2026: hohe Mastleuchten nur auf der Nordseite,
# keine Gaslaternen; beiderseits ein Schutzstreifen für Räder, dessen Linie rund 2,75 m neben der Straßenachse liegt
const LOSCHWITZER := [216963225, 1297719645, 1297719646, 28934678]
const RADLINIE := 2.75
const KACHELN := ["414_5654", "414_5656", "416_5654", "416_5656"]
const TUER_WEIT := 14.0                 # so weit vor der Haustür gilt ein Zaun der Karte noch als ihr Vorgartenzaun (ANNAHME)
const TUER_BREIT := 1.2
const SOCKEL := 0.6                      # Höhe unter dem Zaun, der bis 1,4 m reicht (ANNAHME)


static func _lies(datei: String) -> Dictionary:
	var pfad := DIR + datei
	if not FileAccess.file_exists(pfad):
		return {}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(pfad))
	return d if d is Dictionary else {}


static func daten(tile: Tile) -> void:
	_leuchten(tile)
	if tile.key in KACHELN:
		_laternen(tile)
	_waldpark(tile)
	_kartenzaeune(tile)


## Zäune und Mauern der Karte, an deren Stelle jetzt die Einfriedung des Hauses steht: kürzen oder herausnehmen. Mauern ohne Höhe und
## Werkstoff baut walls.gd 1,9 m hoch und zu vier von zehn als glatte graue Wand, das verdeckt ganze Erdgeschosse. Ohne Beleg stehen
## hier ein Sandsteinsockel und darauf ein Zaun, im Hang eine Stützmauer aus Sandstein (ANNAHME)
static func _kartenzaeune(tile: Tile) -> void:
	var b: Array = tile.city["barriers"]
	var fort := {}
	for e: Array in _lies("zaeune_weg.json").get(tile.key, []):
		var i := int(e[0])
		if not _beginnt(b, i, e):                 # ein anderer Teil des Viertels hat die Liste geändert
			i = range(b.size()).find_custom(func(n: int) -> bool: return _beginnt(b, n, e))
		if i >= 0:
			fort[i] = e
	var neu: Array = []
	for i in b.size():
		if not fort.has(i):
			neu.append(b[i])
			continue
		var e: Array = fort[i]
		for n in (e[3] as Array).size():
			var c: Dictionary = b[i].duplicate()
			c["pts"] = e[3][n]
			if e.size() > 4:
				c["mat"] = "sandstone"
				c["h"] = float(e[4][n])
				if c["h"] == 0.0:
					c["h"] = SOCKEL
					c["zaun"] = true
			neu.append(c)
	tile.city["barriers"] = neu


static func _beginnt(b: Array, i: int, e: Array) -> bool:
	if i >= b.size() or (b[i]["pts"] as Array).is_empty():
		return false
	var p: Array = b[i]["pts"][0]
	return absf(float(p[0]) - float(e[1])) < 0.05 and absf(float(p[1]) - float(e[2])) < 0.05


## Zäune der Karte (und Sockel mit Zaun) gehen vor einer Haustür auf. Aufruf aus vorgarten.gd, bevor walls.gd sie baut.
## Rückgabe: [Mitte der Öffnung, Richtung des Zauns, Fußpunkt der Tür] für Pforte und Weg
static func tueren_frei(tile: Tile, tueren: Array) -> Array:
	var aus: Array = []
	var neu: Array = []
	var raster := {}                              # Feld von 32 m -> Türen
	for t: Array in tueren:
		var k := Vector2i(floori(t[1].x / 32.0), floori(t[1].z / 32.0))
		if not raster.has(k):
			raster[k] = []
		raster[k].append(t)
	for b: Dictionary in tile.city["barriers"]:
		if b["kind"] != "fence" and not b.has("zaun"):
			neu.append(b)
			continue
		var p := PackedVector2Array()
		var r := Rect2(b["pts"][0][0], b["pts"][0][1], 0.0, 0.0)
		for q: Array in b["pts"]:
			p.append(Vector2(q[0], q[1]))
			r = r.expand(p[-1])
		r = r.grow(TUER_WEIT)
		var auf: Array = []                       # Lagen der Öffnungen entlang der Linie
		var nah: Array = []
		for x in range(floori(r.position.x / 32.0), floori(r.end.x / 32.0) + 1):
			for z in range(floori(r.position.y / 32.0), floori(r.end.y / 32.0) + 1):
				nah.append_array(raster.get(Vector2i(x, z), []))
		for t: Array in nah:
			var fuss := Vector2(t[1].x, t[1].z)
			if not r.has_point(fuss):
				continue
			var vor := Vector2(t[2].x, t[2].z)
			var s := 0.0
			for i in p.size() - 1:
				var l := p[i].distance_to(p[i + 1])
				var hit: Variant = Geometry2D.segment_intersects_segment(fuss + vor * 0.3, fuss + vor * TUER_WEIT, p[i], p[i + 1])
				if hit != null and l > TUER_BREIT + 0.6 and _zur_strasse(tile, fuss, hit, vor):
					var lage := s + clampf(p[i].distance_to(hit), TUER_BREIT * 0.5 + 0.3, l - TUER_BREIT * 0.5 - 0.3)
					if auf.all(func(x: float) -> bool: return absf(x - lage) > TUER_BREIT + 1.0):
						auf.append(lage)
						aus.append([p[i].lerp(p[i + 1], (lage - s) / l), (p[i + 1] - p[i]) / l, fuss + vor * 0.1])
				s += l
		if auf.is_empty():
			neu.append(b)
			continue
		auf.sort()
		var lang := 0.0
		for i in p.size() - 1:
			lang += p[i].distance_to(p[i + 1])
		var von := 0.0
		for lage: float in auf + [lang + TUER_BREIT * 0.5]:
			var bis := lage - TUER_BREIT * 0.5
			if bis - von > 0.3:
				var c := b.duplicate()
				c["pts"] = WallGaps._part(b["pts"], von, bis)
				neu.append(c)
			von = lage + TUER_BREIT * 0.5
	tile.city["barriers"] = neu
	return aus


## Liegt hinter dem Zaun bei b eine Straße, höchstens 8 m bis zum Bordstein, und keine zwischen Tür und Zaun? Sonst ist es ein Zaun im Hof
static func _zur_strasse(tile: Tile, tuer: Vector2, b: Vector2, vor: Vector2) -> bool:
	var gut := false
	for r: Dictionary in tile.city["roads"]:
		var q: Array = r["pts"]
		if r["cls"] == "service" or absf(float(q[0][0]) - b.x) + absf(float(q[0][1]) - b.y) > 900.0:
			continue
		for i in q.size() - 1:
			var c := Vector2(q[i][0], q[i][1])
			var d := Vector2(q[i + 1][0], q[i + 1][1])
			if Geometry2D.segment_intersects_segment(tuer, b, c, d) != null:
				return false
			var rand := 8.0 + float(r["width"]) * 0.5
			if not gut and Geometry2D.segment_intersects_segment(b, b + vor * rand, c, d) != null:
				gut = true
	return gut


static func _strassen(tile: Tile, wege: Array) -> Array:
	return (tile.city["roads"] as Array).filter(func(r: Dictionary) -> bool: return int(r["id"]) in wege)


static func _leuchten(tile: Tile) -> void:
	var achsen := _strassen(tile, LOSCHWITZER)
	if achsen.is_empty():
		return
	for l: Array in tile.city.get("lamps", []):
		if int(l[3]) != 2:
			continue
		var p := Vector2(l[0], l[1])
		for r: Dictionary in achsen:
			var q: Array = r["pts"]
			for i in q.size() - 1:
				if Geometry2D.get_closest_point_to_segment(p, Vector2(q[i][0], q[i][1]), Vector2(q[i + 1][0], q[i + 1][1])).distance_squared_to(p) < 81.0:
					l[3] = 0
					break


## Laternen neben einem Straßenbaum des Katasters rücken am Gehweg entlang. Sonst streicht TreeModels.bereinige() den Baum, und seine
## Baumscheibe aus der Bodenkarte bleibt als leerer Rasenfleck zurück. Der Baum ist eingemessen, die Laterne nicht (ANNAHME)
static func _laternen(tile: Tile) -> void:
	var frei := TreeModels.LATERNE + 0.4
	var raster := {}
	for b: Array in tile.city.get("trees", []):
		if b.size() > 6:
			var k := Vector2i(floori(float(b[0]) / 8.0), floori(float(b[1]) / 8.0))
			if not raster.has(k):
				raster[k] = PackedVector2Array()
			raster[k].append(Vector2(b[0], b[1]))
	var abstand := func(p: Vector2) -> float:
		var d := INF
		for x in range(-1, 2):
			for z in range(-1, 2):
				for q: Vector2 in raster.get(Vector2i((p / 8.0).floor()) + Vector2i(x, z), PackedVector2Array()):
					d = minf(d, p.distance_to(q))
		return d
	for l: Array in tile.city.get("lamps", []):
		var p := Vector2(l[0], l[1])
		if abstand.call(p) >= TreeModels.LATERNE:
			continue
		var best := 400.0
		var laengs := Vector2.ZERO
		for r: Dictionary in tile.city["roads"]:
			var q: Array = r["pts"]
			if absf(float(q[0][0]) - p.x) + absf(float(q[0][1]) - p.y) > 900.0:
				continue
			for i in q.size() - 1:
				var a := Vector2(q[i][0], q[i][1])
				var b := Vector2(q[i + 1][0], q[i + 1][1])
				var d := Geometry2D.get_closest_point_to_segment(p, a, b).distance_squared_to(p)
				if d < best:
					best = d
					laengs = (b - a).normalized()
		for i in range(1, 17):
			var weit := 0.5 * ceili(i * 0.5) * (1.0 if i % 2 == 0 else -1.0)
			if laengs != Vector2.ZERO and abstand.call(p + laengs * weit) >= frei:
				l[0] = p.x + laengs.x * weit
				l[1] = p.y + laengs.y * weit
				break


static func _waldpark(tile: Tile) -> void:
	## Kiefern und Laubbäume nach dem Winterluftbild (tools/blasewitz/raum/waldpark.py), Stämme in halben Metern
	var art: Dictionary = _lies("waldpark.json").get(tile.key, {})
	if art.is_empty():
		return
	var nadel := {}
	for k: String in art:
		for q: Array in art[k]:
			nadel[Vector2i(int(q[0]), int(q[1]))] = k == "kiefer"
	for b: Array in tile.city.get("trees", []):
		var ort := Vector2i(roundi(float(b[0]) * 2.0), roundi(float(b[1]) * 2.0))
		if not nadel.has(ort):
			continue
		b[4] = 1 if nadel[ort] else 0
		if nadel[ort]:
			if b.size() > 6:
				b[6] = "kiefer_a"
			else:
				b.append("kiefer_a")


static func boden(tile: Tile, _noise: Texture2D) -> void:
	_kahl(tile)
	_sockelzaeune(tile)
	_radlinien(tile)


## Parkplätze und Höfe unter Baumkronen führt das Bewuchsbild der Karte als Wald, dort standen Farn und Efeu auf dem Asphalt. Die
## Rechtecke [Spalte, Zeile, Breite, Höhe] in Bildpunkten stammen aus tools/blasewitz/raum/rasen.py
static func _kahl(tile: Tile) -> void:
	var bild := tile.terrain.cover
	if bild == null or not tile.key in KACHELN:
		return
	for r: Array in _lies("bewuchs_frei.json").get(tile.key, []):
		bild.fill_rect(Rect2i(int(r[0]), int(r[1]), int(r[2]), int(r[3])), Color(0, 0, 0))


## Der Zaun auf dem Sockel bekommt dieselben Lücken an Wegen und Einfahrten wie der Sockel (walls.gd schneidet nur Mauern)
static func _sockelzaeune(tile: Tile) -> void:
	var b: Array = tile.city["barriers"]
	var sockel := b.filter(func(m: Dictionary) -> bool: return m.has("zaun"))
	if sockel.is_empty():
		return
	var luecken := WallGaps.of(tile.city, tile.terrain)
	for m: Dictionary in sockel:
		for teil: Array in luecken.cut(m["pts"]):
			b.append({"kind": "fence", "mat": "", "h": null, "pts": teil})


static func _radlinien(tile: Tile) -> void:
	## Linien der Radschutzstreifen, mit denselben Mitteln wie die übrigen Markierungen
	var achsen := _strassen(tile, LOSCHWITZER)
	if achsen.is_empty():
		return
	var linien := {}
	tile.roads_node._plates = Roads.BridgePlates.new([])      # nach dem Straßenbau freigegeben, Brücken gibt es auf diesem Stück nicht
	for r: Dictionary in achsen:
		for seite: float in [-RADLINIE, RADLINIE]:
			tile.roads_node._line_strip(linien, r["pts"], seite, 0.12, 0.0, 0.0, float(r["width"]) * 0.5 + 3.0)
	tile.roads_node._plates = null
	if not linien.is_empty():
		tile.roads_node._flush(linien, tile.roads_node.mark_mat, 230.0)
