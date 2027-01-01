extends RefCounted
## Maxim-Gorki-Straße, Hans-Sachs-Straße und die Kleingärten dazwischen (Kachel 410_5660).
##
## Die Kartendaten bleiben, wie sie sind. Zwei Dateien unter assets/gorki ergänzen sie beim Laden, bevor irgendetwas gebaut wird:
##   look_410_5660.json    Aussehen je Haus und Ecktürme (tools/gorki/haeuser.py, nach Fotos)
##   garten_410_5660.json  vermessene Gärten (tools/gorki/garten.py, aus DOM1, Luftbild und OpenStreetMap)
## Das Raster der Pipeline tools/allotments.py entfällt innerhalb dieser Anlagen, gezeichnet wird weiter von allotments.gd.

const KACHEL := "410_5660"
const ORDNER := "res://assets/gorki/"
const Sued := preload("res://scripts/loebtau_sued.gd")


static func daten(tile: Tile) -> void:
	if tile.key != KACHEL:
		return
	_haeuser(tile, _lesen("look_"))
	_gaerten(tile, _lesen("garten_"))
	_allee(tile)
	_parken(tile)


## Zwischen Waldstraße und Maxim-Gorki-Straße fehlt der Karte die Angabe zum Parken, auf Fotos stehen die Autos dort wie im südlichen Abschnitt auf
## beiden Seiten. Mit den Autos rückt die Fahrspur nach innen, sonst streifte der Verkehr sie. Straßenbreite und Bordstein bleiben
const OHNE_ANGABE := 500274331
const STREIFEN := 2.0
const TAKT := 5.9                  # m je Auto, wie in den Kartendaten nebenan


static func _parken(tile: Tile) -> void:
	for e: Dictionary in (tile.city.get("graph", {}) as Dictionary).get("edges", []):
		if int(e.get("wid", -1)) == OHNE_ANGABE:
			e["pl"] = STREIFEN
			e["pr"] = STREIFEN
	for r: Dictionary in tile.city.get("roads", []):
		if int(r.get("id", -1)) != OHNE_ANGABE or float(r.get("pl", 0.0)) > 0.0:
			continue
		r["pl"] = STREIFEN
		r["pr"] = STREIFEN
		var seite := float(r["width"]) * 0.5 - STREIFEN * 0.5
		var pts: Array = r["pts"]
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var t := Vector2(pts[i + 1][0], pts[i + 1][1]) - a
			var frei := Vector2(8.0 if i == 0 else 3.0, 10.0 if i == pts.size() - 2 else 3.0)          # Kreuzungen und Knicke
			for k in int((t.length() - frei.x - frei.y) / TAKT) + 1:
				for sd: float in [-1.0, 1.0]:
					var los := absi(hash(Vector3i(i, k, int(sd))))
					if los % 100 < 18:
						continue                              # Lücke
					var q := a + t.normalized() * (frei.x + TAKT * k + 0.4 * (los % 7) / 7.0) + t.normalized().orthogonal() * -sd * seite
					(tile.city["parked"] as Array).append([q.x, q.y, atan2(t.x, t.y) - (PI if sd > 0.0 else 0.0), los % 1000])


## Die Straße trägt eine Allee aus Ginkgos (Naturdenkmal). Das Kataster der Karte kennt die Art nicht, und ohne Angabe würfelt TreeModels zwischen
## fünf Gattungen. Einen Ginkgo gibt es nicht im Bestand, die Linde kommt Krone und Stamm am nächsten und hält die Allee einheitlich
static func _allee(tile: Tile) -> void:
	var a := Vector2(-216.0, -3999.0)
	var b := Vector2(-23.0, -4395.0)
	for t: Array in tile.city.get("trees", []):
		var q := Vector2(t[0], t[1])
		if t.size() > 6 and str(t[6]) == "" and float(t[3]) > 7.0 and Geometry2D.get_closest_point_to_segment(q, a, b).distance_to(q) < 12.0:
			t[6] = "tree_linden"


static func _lesen(art: String) -> Dictionary:
	var pfad := ORDNER + art + KACHEL + ".json"
	var d = JSON.parse_string(FileAccess.get_file_as_string(pfad)) if FileAccess.file_exists(pfad) else null
	return d if d is Dictionary else {}


static func _haeuser(tile: Tile, d: Dictionary) -> void:
	if d.is_empty():
		return
	var look: Dictionary = d["look"]
	var weg := {}
	for id: String in d["weg"]:
		weg[id] = true
	var bleibt: Array = (tile.city.get("buildings", []) as Array).filter(func(b: Dictionary) -> bool: return not weg.has(str(b["id"])))
	bleibt.append_array(d["neu"])
	for b: Dictionary in bleibt:
		var art: Dictionary = look.get(str(b["id"]), {})
		if art.is_empty() or b.has("look"):
			continue
		Sued._ansehen(b, art)
		if art.has("mansarde"):
			var kante: Array = (d["kante"] as Dictionary).get(str(b["id"]), [1.0, 0.0])
			Sued._traufkante(b, kante[0], kante[1])
		for t: Array in (d["frei"] as Dictionary).get(str(b["id"]), []):
			_turmfrei(b, t)
	bleibt.append_array(d["teile"])
	tile.city["buildings"] = bleibt


## Unter einem Eckturm darf das alte Dach nichts durchstecken: Kleine Giebel des LoD2 stünden in der Turmwand, und FacadeRelief.chimneys setzt
## Schornsteine nach der Lage der Dachdreiecke, auch mitten in den Turm. Dreiecke, deren Schornstein dorthin fiele, werden geteilt, bis ihr
## Punkt außerhalb liegt oder sie dafür zu klein sind (unter 1 m²)
static func _turmfrei(b: Dictionary, umriss: Array) -> void:
	var turm := PackedVector2Array()
	for i in range(0, umriss.size() - 1, 2):
		turm.append(Vector2(umriss[i], umriss[i + 1]))
	var weit := Geometry2D.offset_polygon(turm, 2.2)                       # die Haube steht über, und ein Schornstein ist einen Meter breit
	var rand: PackedVector2Array = weit[0] if not weit.is_empty() else turm
	if b.get("gables") is Array:
		var g: Array = b["gables"]
		var bleibt: Array = []
		for k in range(0, g.size() - 10, 11):
			var m := Vector2(float(g[k + 2]) + float(g[k + 5]) + float(g[k + 8]), float(g[k + 4]) + float(g[k + 7]) + float(g[k + 10])) / 3.0
			if not Geometry2D.is_point_in_polygon(m, turm):
				bleibt.append_array(g.slice(k, k + 11))
		b["gables"] = bleibt
	if not b.get("roof") is Array:
		return
	var neu: Array = []
	var r: Array = b["roof"]
	for k in range(0, r.size() - 8, 9):
		_teilen(neu, rand, Vector3(r[k], r[k + 1], r[k + 2]), Vector3(r[k + 3], r[k + 4], r[k + 5]), Vector3(r[k + 6], r[k + 7], r[k + 8]), 7)
	b["roof"] = neu


static func _teilen(aus: Array, turm: PackedVector2Array, a: Vector3, b: Vector3, c: Vector3, tiefe: int) -> void:
	var oben := a if a.y >= b.y and a.y >= c.y else (b if b.y >= c.y else c)
	var p := ((a + b + c) / 3.0).lerp(oben, 0.45)              # dieselbe Stelle wie in FacadeRelief.chimneys
	if tiefe == 0 or (b - a).cross(c - a).length() < 2.0 or not Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), turm):
		for q: Vector3 in [a, b, c]:
			aus.append_array([q.x, q.y, q.z])
		return
	# längste Kante halbieren
	var ab := a.distance_to(b)
	var bc := b.distance_to(c)
	var ca := c.distance_to(a)
	if ab >= bc and ab >= ca:
		_teilen(aus, turm, a, (a + b) * 0.5, c, tiefe - 1)
		_teilen(aus, turm, (a + b) * 0.5, b, c, tiefe - 1)
	elif bc >= ca:
		_teilen(aus, turm, a, b, (b + c) * 0.5, tiefe - 1)
		_teilen(aus, turm, a, (b + c) * 0.5, c, tiefe - 1)
	else:
		_teilen(aus, turm, a, b, (c + a) * 0.5, tiefe - 1)
		_teilen(aus, turm, (c + a) * 0.5, b, c, tiefe - 1)


## Die Karte errechnet den Ort der Laterne am Haupttor, sie stand genau vor der Namenstafel. Im Luftbild 2026 liegt der Mastschatten östlich des Wegs
const LATERNE := [Vector2(-105.2, -4447.29), Vector2(-100.6, -4446.0)]


static func _gaerten(tile: Tile, d: Dictionary) -> void:
	if d.is_empty() or not tile.city.has("allotments"):
		return
	for l: Array in tile.city.get("lamps", []):
		if Vector2(l[0], l[1]).distance_to(LATERNE[0]) < 0.3:
			l[0] = (LATERNE[1] as Vector2).x
			l[1] = (LATERNE[1] as Vector2).y
	var flaechen: Array[PackedVector2Array] = []
	var huellen: Array[Rect2] = []
	for f: Array in d["flaechen"]:
		var p := PackedVector2Array()
		for i in range(0, f.size() - 1, 2):
			p.append(Vector2(f[i], f[i + 1]))
		var r := Rect2(p[0], Vector2.ZERO)
		for q in p:
			r = r.expand(q)
		flaechen.append(p)
		huellen.append(r.grow(1.0))
	var drin := func(x: float, z: float) -> bool:
		var q := Vector2(x, z)
		for i in flaechen.size():
			if huellen[i].has_point(q) and Geometry2D.is_point_in_polygon(q, flaechen[i]):
				return true
		return false

	var alt: Dictionary = tile.city["allotments"]
	for art: String in ["huts", "beds", "glass"]:
		alt[art] = (alt.get(art, []) as Array).filter(func(h: Array) -> bool: return not drin.call(h[0], h[1]))
	alt["hedges"] = (alt.get("hedges", []) as Array).filter(func(h: Array) -> bool: return not drin.call((float(h[0]) + float(h[2])) * 0.5, (float(h[1]) + float(h[3])) * 0.5))
	alt["lanes"] = (alt.get("lanes", []) as Array).filter(func(l: Array) -> bool:
		var m: Array = l[l.size() / 2] if not l.is_empty() else [0.0, 0.0]
		return not drin.call(m[0], m[1]))
	tile.city["trees"] = (tile.city.get("trees", []) as Array).filter(func(t: Array) -> bool: return t.size() < 8 or str(t[7]) != "allot" or not drin.call(t[0], t[1]))
	(tile.city["trees"] as Array).append_array(d["trees"])
	# Kleinbauten, die jetzt als vermessene Laube dastehen
	var weg := {}
	for id: String in d["weg"]:
		weg[id] = true
	tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not weg.has(str(b["id"])))
	alt["vermessen_ab"] = (alt["hedges"] as Array).size()
	for art: String in ["huts", "hedges", "beds", "glass", "lanes", "gates", "dinge"]:
		var liste: Array = alt.get(art, [])
		liste.append_array(d[art])
		alt[art] = liste
