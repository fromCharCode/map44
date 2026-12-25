class_name BridgeEnds
extends RefCounted
## Deckenden der Stadtbrücken: Der Boden trifft die Fahrbahn auf dem Deck in gleicher Höhe.
##
## Der Datenbau senkt das Gelände unter jedem Deck um rund 12 cm, bis zu drei Meter über das Deckende hinaus. Quer über der
## Fahrbahn stand dort eine Kante von 5 bis 20 cm, und am Anfang der Westrampe der Löbtauer Brücke ragte der Boden durch den Belag.
## tools/brueckenenden.py misst die Decks und schreibt je Meter Weg die Sollhöhe nach enden.json. Kurze Straßenbrücken gleicht
## short_decks.gd aus, die Elbbrücken elb_bridge_ends.gd.

const FILE := "res://assets/bruecken/enden.json"
const FADE := 1.6              # auf dieser Breite neben der Fahrbahn läuft der Ausgleich aus
const SIDE := 0.35             # neben der Fahrbahn bleibt stehen, was stärker abweicht: dort steht eine Mauer oder Böschung
const BELOW := 0.07            # so tief bleibt der Boden unter dem Belag, sobald das Deck trägt

static var _all = null         # Inhalt von FILE
static var _lock := Mutex.new()


static func prepare(city: Dictionary, key: String) -> void:
	## Stützmauern der Karte mit neuem Verlauf. Ohne neuen Verlauf entfällt die Mauer: Das Modell der Rampe bringt sie mit
	_list(key)
	var gone := {}
	for m: Dictionary in (_all as Dictionary).get("mauern", {}).get(key, []):
		for br: Dictionary in city.get("barriers", []):
			var pts: Array = br["pts"]
			if pts.size() == int(m["n"]) and absf(float(pts[0][0]) - float(m["a"][0])) + absf(float(pts[0][1]) - float(m["a"][1])) < 0.05:
				if (m["pts"] as Array).is_empty():
					gone[br] = true
				else:
					br["pts"] = (m["pts"] as Array).duplicate(true)
	if not gone.is_empty():
		city["barriers"] = (city["barriers"] as Array).filter(func(br: Dictionary) -> bool: return not gone.has(br))


static func _list(key: String) -> Array:
	# Kacheln entstehen in mehreren Threads
	_lock.lock()
	if _all == null:
		_all = {}
		if FileAccess.file_exists(FILE):
			var got = JSON.parse_string(FileAccess.get_file_as_string(FILE))
			if got is Dictionary:
				_all = got
	var res: Array = (_all as Dictionary).get(key, [])
	_lock.unlock()
	return res


static func kennung() -> String:
	## Für den Zwischenspeicher des Straßenraums: Diese Dateien ändern Höhen und Bodenmaske erst in Terrain._level_steps, also nach
	## dem Vergleich der Prüfsummen. Hier stehen nur Daten und Schalter. Skripte gehören in street_cache.gd (CODE_FREMD): Im
	## exportierten Spiel fehlt der Quelltext, mit seiner Prüfsumme passte der vorgebackene Straßenraum dort nie
	var files: Array = [FILE, RailDam.FILE, BridgeGround.FILE, StreamWalls.FILE]
	if Brook.an:
		var brooks := Array(DirAccess.get_files_at(Brook.DIR)).filter(func(f: String) -> bool: return f.ends_with(".json"))
		brooks.sort()
		files += brooks.map(func(f: String) -> String: return Brook.DIR + f)
	var s := "bäche %s;" % Brook.an
	for f: String in files:
		s += FileAccess.get_md5(f) + ";"
	# Ohne sein Modell bleibt ein Deckende, wie es ist. Nach dem Import darf dieser Stand nicht weitergelten
	_list("")
	var seen := {}
	for key: String in _all:
		if _all[key] is Array:
			for e: Dictionary in _all[key]:
				if e["m"] != "" and not seen.has(e["m"]):
					seen[e["m"]] = ResourceLoader.exists("res://assets/models/bruecken/%s.glb" % e["m"])
	return s + str(seen) + ";"


static func level(t: Terrain, col: PackedFloat32Array) -> void:
	## Aufgerufen aus RailDam.fill (Terrain._level_steps), nach den Höhengrenzen der Modelle
	var done := {}
	_raise(t, done)
	StreamWalls.level(t, done)
	var front: Array = []                      # Zellen vor den Decks: Nummer, Sollhöhe, Anteil, größte Abweichung nach oben, nach unten
	for e: Dictionary in _list(Brook.key_of(t)):
		# ohne Modellnamen: Platte aus elb_bridges_city.gd, die immer gebaut wird
		if e["m"] == "" or ResourceLoader.exists("res://assets/models/bruecken/%s.glb" % e["m"]):
			_end(t, e, front, done)
	# erst nach dem Abtragen unter allen Decks: Die Fahrbahnen einer Brücke enden nebeneinander an versetzten Kanten
	for f: Array in front:
		var o: int = f[0]
		var diff := float(f[1]) - t.heights[o]
		if diff < float(f[3]) and diff > -float(f[4]):
			t.heights[o] += diff * float(f[2])
			done[o] = true
	Brook.collide(t, col, done.keys())


static func _raise(t: Terrain, done: Dictionary) -> void:
	## Unter breiten Decks ist das Höhenraster nur geschätzt und fällt mitunter weit vor der Ufermauer ab. Dort bis zur Mauer auffüllen
	var org := t.center - Vector2(t.world_size, t.world_size) * 0.5
	for f: Dictionary in _list_of("auffuellen", Brook.key_of(t)):
		var ring := PackedVector2Array()
		var box := Rect2(Vector2(f["p"][0][0], f["p"][0][1]), Vector2.ZERO)
		for q: Array in f["p"]:
			ring.append(Vector2(q[0], q[1]))
			box = box.expand(ring[-1])
		for z in range(maxi(int(box.position.y - org.y), 0), mini(int(box.end.y - org.y) + 1, t.grid_w)):
			for x in range(maxi(int(box.position.x - org.x), 0), mini(int(box.end.x - org.x) + 1, t.grid_w)):
				var o := z * t.grid_w + x
				if t.heights[o] < float(f["y"]) and Geometry2D.is_point_in_polygon(org + Vector2(x + 0.5, z + 0.5), ring):
					t.heights[o] = float(f["y"])
					done[o] = true
	# Einschnitte für Bauteile im Ufer, die das Höhenraster nicht kennt: Zelle (x, z ab Kachelecke) und Höhe, nur abtragen
	var cut := _list_of("abgraben", Brook.key_of(t))
	for i in range(0, cut.size(), 3):
		var o := int(cut[i + 1]) * t.grid_w + int(cut[i])
		t.heights[o] = minf(t.heights[o], float(cut[i + 2]))
		done[o] = true


static func again(t: Terrain, col: PackedFloat32Array) -> void:
	## Aufgerufen aus Brook.again, nach Terrain._level_walls. Das senkt den Boden an Stützmauern ab 45 cm vor ihrer Achse. Hinter einer
	## Terrassenmauer (3,2 m dick, walls.gd) brach der Straßenrand dadurch noch vor der Mauer weg. Zelle (x, z ab Kachelecke) und die
	## Zelle auf der Straße, deren Höhe sie mindestens bekommt
	var up := _list_of("anheben", Brook.key_of(t))
	var done: Array = []
	for i in range(0, up.size(), 4):
		var o := int(up[i + 1]) * t.grid_w + int(up[i])
		var y := t.heights[int(up[i + 3]) * t.grid_w + int(up[i + 2])]
		if t.heights[o] < y:
			t.heights[o] = y
			done.append(o)
	if not done.is_empty():
		Brook.collide(t, col, done)


static func _list_of(part: String, key: String) -> Array:
	_list(key)                                 # liest die Datei beim ersten Aufruf
	return ((_all as Dictionary).get(part, {}) as Dictionary).get(key, [])


static func _end(t: Terrain, e: Dictionary, front: Array, done: Dictionary) -> void:
	var w := t.grid_w
	var ox := t.center.x - t.world_size * 0.5
	var oz := t.center.y - t.world_size * 0.5
	var half := float(e["h"])
	var skew := float(e["k"])                  # die Deckkante liegt schräg: so weit wandert sie je Meter quer
	var pts: Array = e["p"]                    # je Meter Weg: x, z, Höhe, Gewicht (2 = nur abtragen), Quergefälle
	var box := Rect2(pts[0][0] - ox, pts[0][1] - oz, 0.0, 0.0)
	for p: Array in pts:
		box = box.expand(Vector2(p[0] - ox, p[1] - oz))
	box = box.grow(half + FADE)
	var start := Vector2(pts[0][0], pts[0][1])
	var way := (Vector2(pts[-1][0], pts[-1][1]) - start).normalized()
	for z in range(maxi(floori(box.position.y), 0), mini(ceili(box.end.y), w)):
		for x in range(maxi(floori(box.position.x), 0), mini(ceili(box.end.x), w)):
			var q := Vector2(ox + x + 0.5, oz + z + 0.5)
			var best := INF
			var at := 0.0
			var l := 0.0
			# die Punkte liegen 1 m auseinander und fast gerade, die Umgebung der Projektion genügt
			var near := int((q - start).dot(way))
			for i in range(maxi(near - 3, 0), mini(near + 4, pts.size() - 1)):
				var a := Vector2(pts[i][0], pts[i][1])
				var d := Vector2(pts[i + 1][0], pts[i + 1][1]) - a
				var f := (q - a).dot(d) / maxf(d.length_squared(), 0.0001)
				if f < (-0.5 if i > 0 else 0.0) or f > (1.5 if i < pts.size() - 2 else 1.0):
					continue
				var c := a + d * clampf(f, 0.0, 1.0)
				if q.distance_to(c) < best:
					best = q.distance_to(c)
					at = i + clampf(f, 0.0, 1.0)
					l = Vector2(-d.y, d.x).normalized().dot(q - c)
			if best > half + FADE:
				continue
			var from := at - skew * l
			if from < 0.0 or from > pts.size() - 1:
				continue
			var y := _mix(pts, at, 2) + _mix(pts, at, 4) * l
			var o := z * w + x
			if maxf(pts[int(from)][3], pts[ceili(from)][3]) > 1.0:
				if absf(l) < half and t.heights[o] > y - BELOW:
					t.heights[o] = y - BELOW
					done[o] = true
			elif absf(l) <= half:
				front.append([o, y, _mix(pts, from, 3), e["t"], INF])
			else:
				front.append([o, y, _mix(pts, from, 3) * (1.0 - smoothstep(half, half + FADE, absf(l))), SIDE, SIDE])


static func _mix(pts: Array, at: float, k: int) -> float:
	return lerpf(pts[int(at)][k], pts[ceili(at)][k], at - int(at))
