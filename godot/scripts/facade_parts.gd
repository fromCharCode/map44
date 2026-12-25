class_name FacadeParts
extends RefCounted
## Gebäudeteile, die in den Kartendaten bis Stand v20 fehlen: Ein Haus steht nur in einer amtlichen Kacheldatei, auch wenn es
## über deren Rand ragt, und alles jenseits der Grenze ging beim Bau der Karte verloren. tools/lod2_parts.py erzeugt die Teile
## mit denselben Feldern wie city["buildings"]. Hier kommen sie vor dem Bau der Kachel dazu, danach sind es gewöhnliche Teile:
## Fassade, Dach, Kollision, Fernstufe und das Ausblenden unter Wahrzeichen brauchen keinen Sonderweg.
## Ein Teil liegt in der Kachel seines Hauses, auch wenn es selbst jenseits der Grenze steht. Das Gelände dort kennt
## BuildingFix.Ground aus der Nachbarkachel.

const DIR := "res://assets/models/facade/lod2_parts/"
const BLOCKS := "res://assets/models/facade/dom_blocks/"
const TREES := "res://assets/models/facade/trees_out/"
const FENCES := "res://assets/models/facade/zaun_weg.json"
const WALL_GAP := 0.5                     # m, so weit bleibt der Bewuchs von den Wänden ergänzter Häuser weg
static var enabled := not OS.has_environment("MAP44_OHNE_TEILE")      # aus nur für Vergleichsbilder


static func apply(city: Dictionary, tile_key: String) -> void:
	_missing(city, tile_key)
	if enabled:
		_too_low(city, BLOCKS + tile_key + ".json")
		_fell(city, TREES + tile_key + ".json")
		_fences(city, tile_key)


static func _fences(city: Dictionary, tile_key: String) -> void:
	## Bauzäune alter Baustellen, auf denen das Haus inzwischen steht (Quartier Hoym): Sie standen quer vor den Schaufenstern.
	## Je Kachel Ort der Zaunfelder in Zentimetern.
	var all = JSON.parse_string(FileAccess.get_file_as_string(FENCES)) if FileAccess.file_exists(FENCES) else null
	if not all is Dictionary or not (all as Dictionary).has(tile_key) or not city.has("life"):
		return
	var gone := {}
	var pts: Array = all[tile_key]
	for i in range(0, pts.size() - 1, 2):
		gone[Vector2i(int(pts[i]), int(pts[i + 1]))] = true
	city["life"]["furniture"] = (city["life"]["furniture"] as Array).filter(func(o: Array) -> bool:
		return o[0] != "construction_fence" or not gone.has(Vector2i(roundi(float(o[1]) * 100.0), roundi(float(o[2]) * 100.0))))


static func _fell(city: Dictionary, path: String) -> void:
	## Bäume, deren Stamm in einem Haus steckt oder die ein Vordach durchstoßen: entfernen oder vor die Wand rücken
	## (tools/trees_in_houses.py). Angaben in Dezimetern.
	if not FileAccess.file_exists(path):
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		return
	var out: Array = (data as Dictionary).get("weg", [])
	var move: Array = (data as Dictionary).get("neu", [])
	var spots := {}
	for i in range(0, out.size() - 1, 2):
		spots[Vector2i(int(out[i]), int(out[i + 1]))] = null
	for i in range(0, move.size() - 3, 4):
		spots[Vector2i(int(move[i]), int(move[i + 1]))] = Vector2(move[i + 2], move[i + 3]) * 0.1
	var keep: Array = []
	var moved: Array = []                     # dieselben Einträge wie in city["trees"]: Dressing setzt ihre Fußhöhe neu
	for t: Array in city.get("trees", []):
		var k := Vector2i(floori(float(t[0]) * 10.0 + 0.5), floori(float(t[1]) * 10.0 + 0.5))
		if spots.has(k):
			if spots[k] == null:
				continue
			t[0] = (spots[k] as Vector2).x
			t[1] = (spots[k] as Vector2).y
			moved.append(t)
		keep.append(t)
	city["trees"] = keep
	city["versetzt"] = moved


static func _too_low(city: Dictionary, path: String) -> void:
	## Neubauten stehen in der Vermessung oft nur als Klotz von 3 m Höhe. tools/dom_blocks.py hat sie aus dem Oberflächenmodell
	## aufgebaut: Die alten Teile entfallen, die neuen tragen dieselbe Hauskennung und schon die richtige Höhe.
	if not FileAccess.file_exists(path):
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		return
	var gone := {}
	for id: String in (data as Dictionary).get("weg", []):
		gone[id] = true
	var keep: Array = []
	var home := {}                            # alte Teilkennung -> neue Teile desselben Hauses
	var parts := {}
	for b: Dictionary in (data as Dictionary).get("teile", []):
		if not b.get("elev", false) and not b.get("stacked", false):
			parts.get_or_add(str(b.get("gid", b["id"])), []).append(b)
	for b: Dictionary in city.get("buildings", []):
		if not gone.has(str(b["id"])):
			keep.append(b)
		elif parts.has(str(b.get("gid", ""))):
			home[str(b["id"])] = parts[str(b["gid"])]
	keep.append_array((data as Dictionary).get("teile", []))
	city["buildings"] = keep
	_rehome(city, home)


static func _rehome(city: Dictionary, home: Dictionary) -> void:
	## Durchfahrten und Läden hängen in der Karte an der Kennung des Bauteils. Ohne diese Umschreibung fuhren Wege nach dem Austausch
	## gegen eine geschlossene Wand, und die Läden verschwanden. Was kein neues Teil trifft, entfällt.
	var gone: Array = []
	for ps: Dictionary in city.get("passages", []):
		var ids: Array = ps.get("bs", [ps["b"]])
		if not ids.any(func(id) -> bool: return home.has(str(id))):
			continue
		var line := PackedVector2Array()
		for q: Array in ps["pts"]:
			line.append(Vector2(q[0], q[1]))
		var res: Array = []
		var best := 0.0
		for id in ids:
			if not home.has(str(id)):
				res.append(id)
				continue
			for b: Dictionary in home[str(id)]:
				var ln := 0.0
				for piece: PackedVector2Array in Geometry2D.intersect_polyline_with_polygon(line, _ring(b)):
					for i in piece.size() - 1:
						ln += piece[i].distance_to(piece[i + 1])
				if ln < 0.3 or res.has(b["id"]):
					continue
				res.append(b["id"])
				if ln > best:                 # das Teil mit dem längsten Stück trägt Decke und Wände der Durchfahrt
					best = ln
					ps["b"] = b["id"]
		if res.is_empty():
			gone.append(ps)
		else:
			ps["bs"] = res
	for ps: Dictionary in gone:
		(city["passages"] as Array).erase(ps)
	gone.clear()
	for sh: Array in (city.get("life", {}) as Dictionary).get("shops", []):
		if not home.has(str(sh[0])):
			continue
		var mid := Vector2(float(sh[1]) + float(sh[3]), float(sh[2]) + float(sh[4])) * 0.5
		var near := 3.0
		for b: Dictionary in home[str(sh[0])]:
			var r := _ring(b)
			for i in r.size():
				var d := Geometry2D.get_closest_point_to_segment(mid, r[i], r[(i + 1) % r.size()]).distance_to(mid)
				if d < near:
					near = d
					sh[0] = b["id"]
		if near >= 3.0 and not (home[str(sh[0])] as Array).any(func(b: Dictionary) -> bool: return b["id"] == sh[0]):
			gone.append(sh)
	for sh: Array in gone:
		(city["life"]["shops"] as Array).erase(sh)


static func _ring(b: Dictionary) -> PackedVector2Array:
	var r := PackedVector2Array()
	for q: Array in b["rings"][0]:
		r.append(Vector2(q[0], q[1]))
	return r


static func _missing(city: Dictionary, tile_key: String) -> void:
	var blds: Array = city.get("buildings", [])
	var path := DIR + tile_key + ".json"
	# Neu gebaute Karten (Feld "open") sind vollständig, dort entstünde alles doppelt
	if not enabled or not FileAccess.file_exists(path) or not blds.is_empty() and (blds[0] as Dictionary).has("open"):
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		return
	city["boden"] = _margin((data as Dictionary).get("boden", []))      # Umrisse für den Bewuchs (ground_cover.gd, haeuser_sperren)
	var known := {}
	for b: Dictionary in blds:
		known[str(b["id"])] = true
	for b: Dictionary in (data as Dictionary).get("teile", []):
		if not known.has(str(b["id"])):
			blds.append(b)
	# Zufahrten, die durch ein ergänztes Haus führen, bekommen dort eine Durchfahrt
	var ways: Array = (data as Dictionary).get("durchfahrten", [])
	if not ways.is_empty():
		var all: Array = city.get("passages", [])
		all.append_array(ways)
		city["passages"] = all
	var free: Array = (data as Dictionary).get("frei", [])
	if not free.is_empty():
		_clear(city, free)


static func _margin(houses: Array) -> Array:
	## Umrisse mit Wandabstand: Sträucher und Farne, deren Fuß genau an der Hauswand steht, wachsen mit den Zweigen durch sie hindurch
	var out: Array = []
	for f: Array in houses:
		var r := PackedVector2Array()
		for q: Array in f[0]:
			r.append(Vector2(q[0], q[1]))
		var ring: Array = []
		for q in _grown(r):
			ring.append([q.x, q.y])
		var h: Array = f.duplicate()
		h[0] = ring
		out.append(h)
	return out


static func _grown(r: PackedVector2Array) -> PackedVector2Array:
	var best := r
	var most := 0.0
	for g: PackedVector2Array in Geometry2D.offset_polygon(r, WALL_GAP):
		var sum := 0.0                    # An fast geschlossenen Höfen entsteht innen ein zweiter Ring: der größte ist der äußere
		for i in g.size():
			sum += g[i].cross(g[(i + 1) % g.size()])
		if absf(sum) > most:
			most = absf(sum)
			best = g
	return best


static func _clear(city: Dictionary, free: Array) -> void:
	## Bäume und Möbel, die beim Kartenbau auf der vermeintlich leeren Fläche landeten, stünden jetzt im Haus
	var houses: Array = []                    # je Haus [Außenring, Hof, …]; was im Hof steht, bleibt
	var wide: Array[PackedVector2Array] = []  # Außenringe mit Wandabstand, gelten nur für Bäume und Sträucher
	var boxes: Array[Rect2] = []
	var cells := {}                           # 64-m-Zelle -> Nummern der Häuser: Eine Kachel hat über 20.000 Bäume und Möbel
	for f: Array in free:
		var rings: Array[PackedVector2Array] = []
		for ring: Array in f:
			var r := PackedVector2Array()
			for q: Array in ring:
				r.append(Vector2(q[0], q[1]))
			rings.append(r)
		var out := _grown(rings[0])
		wide.append(out)
		var bb := Rect2(out[0], Vector2.ZERO)
		for q in out:
			bb = bb.expand(q)
		for cx in range(floori(bb.position.x / 64.0), floori(bb.end.x / 64.0) + 1):
			for cz in range(floori(bb.position.y / 64.0), floori(bb.end.y / 64.0) + 1):
				var c := Vector2i(cx, cz)
				if not cells.has(c):
					cells[c] = PackedInt32Array()
				cells[c].append(houses.size())
		houses.append(rings)
		boxes.append(bb)
	var life: Dictionary = city.get("life", {})
	# Dritte Angabe: Stelle der Ostkoordinate im Eintrag
	for e: Array in [[city, "trees", 0], [city, "lamps", 0], [city, "props", 0], [city, "parked", 0], [life, "furniture", 1], [life, "litter", 1]]:
		var lst: Array = (e[0] as Dictionary).get(e[1], [])
		var keep: Array = []
		for o: Array in lst:
			var p := Vector2(o[int(e[2])], o[int(e[2]) + 1])
			var c := Vector2i(floori(p.x / 64.0), floori(p.y / 64.0))
			if not cells.has(c):
				keep.append(o)
				continue
			var hit := false
			for i: int in cells[c]:
				if not boxes[i].has_point(p) or not Geometry2D.is_point_in_polygon(p, wide[i] if e[1] == "trees" else houses[i][0]):
					continue
				hit = true
				for h in range(1, (houses[i] as Array).size()):
					if Geometry2D.is_point_in_polygon(p, houses[i][h]):
						hit = false
				if hit:
					break
			if not hit:
				keep.append(o)
		if keep.size() < lst.size():
			e[0][e[1]] = keep
