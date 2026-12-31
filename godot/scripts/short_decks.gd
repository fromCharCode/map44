extends RefCounted
## Kurze Straßenbrücken: Die Straße läuft in Höhe, Belag, Bordstein und Markierung ohne Unterschied durch, das Bauwerk zeigt sich nur
## an Kappe, Geländer, Stirn und Untersicht.
##
## Der Datenbau senkt das Gelände unter jedem Deck um 12 cm und legt die Deckplatte darüber. An allen kurzen Brücken stand deshalb
## eine Stufe quer über der Fahrbahn, mit fremdem Belag und Bordsteinen, die unter der Platte verschwanden. Hier wird das Gelände im
## Grundriss des Decks zuerst auf Straßenhöhe gehoben (raise). Danach entstehen Bordsteine, Rinnen und Gehwege wie auf jeder anderen
## Straße. Zum Schluss (lower) fallen nur die Rasterpunkte über der Öffnung wieder auf das Bachbett, darüber liegt ein Netz mit dem
## Bodenmaterial und eine passende Kollision (build).

const MAX_LEN := 25.0          # längste Überfahrt entlang der Straße
const JOIN := 0.45             # so weit darf das Gelände am Deckende von der Deckhöhe abweichen, sonst schließt dort keine Straße an
const OPEN := 0.5              # ab dieser Tiefe unter dem Deck gilt ein Rasterpunkt als Öffnung
const DIP := 0.12              # so tief legt der Datenbau das Gelände unter die Decks, stellenweise bis drei Meter daneben
const RUN := 4.0               # so weit vor dem Deck wird die Fahrspur geglättet
const EDGE := 1.0              # so viel höheres Gelände direkt am Deckrand wird abgetragen, sonst zieht es den Gehweg mit hoch
const BANK := 0.6              # dasselbe auf den Metern vor den Deckenden, darüber ist es eine Mauer oder Böschung
const RISE := 0.08             # Anstieg je Meter, mit dem der Gehweg vor dem Deck wieder auf das Gelände läuft
const HOLE := 2.0              # so tiefe Mulden vor dem Deckende füllt die Fahrbahn noch auf
const TRACK := 1.3             # halbe Breite, in der die Kartendaten das Straßenbahngleis in die Bodenmaske zeichnen
const LEAD := 9.0             # so weit um das Deck wird die Fahrbahn der anschließenden Straßen geglättet
const ABUT := 1.0              # bis zu dieser Tiefe bleibt das Gelände unter der Deckkante auf Straßenhöhe
const SOFT := 12               # Durchgänge der Glättung
const STEP := 0.5              # Abstand der Stützpunkte entlang einer Stützkante
const CLIFF := 1.0             # Abfall auf einem Meter neben der Fahrbahn, ab dem dort eine Mauer steht (Böschungen haben höchstens 0,7)
const FOOT := ["footway", "path", "pedestrian", "cycleway", "steps"]
const PITS := 16               # so viele Öffnungen kennt terrain.gdshader je Kachel
const SHARED := "res://assets/bruecken/randdecks.json"     # Decks über einer Kachelgrenze (tools/randdecks.py)
const RING := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]

var bm: Dictionary             # Deck der Kartendaten
var box := Rect2()
var drive := PackedVector3Array()      # Dreiecke in Fahrbahnhöhe (Gehwege um den Bordstein abgesenkt)
var walk_from := 0             # ab diesem Punkt gehören die Dreiecke zum Gehweg
var _on: Array = []            # Fahrbahnen auf dem Deck: [Straße, erster Punkt, letzter Punkt, Richtung]
var _tracks: Array = []        # Straßenbahngleise auf dem Deck
var _shared := false           # liegt über der Kachelgrenze, die Nachbarkachel baut die andere Hälfte
var _beyond: Array = []        # deren Straßen auf und an dem Deck
var _lanes: Array = []         # Fahrbahnen auf dem Deck und die daran anschließenden: [a, b, halbe Breite]
var _plates: Array = []        # Füllplatten des Datenbaus, die zu diesem Deck gehören
var _taken := false            # Füllplatte, die ein kurzes Deck übernommen hat
var _near: Array = []          # übrige Straßen und Wege, die neben dem Deck vorbeiführen
var _rim := PackedVector3Array()       # Anschlussstellen: x, z, Abweichung des Geländes von der Deckhöhe
var _low := {}                 # Rasterpunkt über der Öffnung -> Höhe des Bachbetts
var _low_c := {}               # dasselbe im Kollisionsraster
var _road := {}                # Rasterpunkt -> Straßenhöhe, auch einen Meter um das Deck herum
var _road_c := {}
var _deck := {}                # nur die Rasterpunkte im Grundriss des Decks -> Straßenhöhe beim Anheben
var _deck_c := {}
var _strip := PackedVector3Array()     # Fahrbahnrand entlang der Stützkanten
var _cheeks: Array = []        # Stützkanten: [Fahrbahnrand oben, Richtung nach außen, Unterkante], gezeichnet von walls.gd (cheeks)


static var _shared_list = null         # Inhalt von SHARED


static func raise(ter: Terrain, h: PackedFloat32Array, col: PackedFloat32Array, city: Dictionary) -> Array:
	var res: Array = []
	var all: Array = []
	for b: Dictionary in city.get("bridge_meshes", []):
		var fill := String(b.get("id", "")).begins_with("fill:")
		if (b.get("top", []) as Array).is_empty() and not fill:
			continue
		var d = new()
		d.bm = b
		d._collect(fill)
		if d.drive.size() >= 3:
			all.append(d)
	# Über der Kachelgrenze baut jede Seite ihren Teil. Dafür muss auch die Nachbarkachel das Deck kennen (SHARED), sonst behält
	# es seine Platte: Raster und Netz enden am Rand, jenseits fehlte die Fahrbahn
	_join_shared(ter, all)
	var tile := Rect2(ter.center - Vector2.ONE * ter.world_size * 0.5, Vector2.ONE * ter.world_size)
	var plates := all.filter(func(d) -> bool: return String(d.bm["id"]).begins_with("fill:"))
	for d in all:
		if not d in plates and minf(d.box.size.x, d.box.size.y) < 60.0:
			for f in plates:
				if f.box.grow(0.3).intersects(d.box):
					d._annex(f, city)
	for d in all.filter(func(d) -> bool: return not d in plates) + plates:
		if not d._taken and (d._shared or tile.encloses(d.box)) and (d.bm.get("top_ballast", []) as Array).is_empty() and minf(d.box.size.x, d.box.size.y) < 60.0 and d._fits(city, all) and d._lift_nodes(ter, h, col):
			d.bm["street"] = true
			for f in d._plates:
				f.bm["street"] = true
				f._taken = true
			res.append(d)
	for d in res:
		d._move(city)
		var ids: Array = d._on.map(func(r: Array) -> Variant: return r[0]["id"])
		for way: Dictionary in city.get("roads", []):
			if way["id"] in ids:
				continue
			for i in (way["pts"] as Array).size() - 1:
				var a := Vector2(way["pts"][i][0], way["pts"][i][1])
				var b := Vector2(way["pts"][i + 1][0], way["pts"][i + 1][1])
				if d.box.grow(4.0).intersects(Rect2(a, Vector2.ZERO).expand(b)):
					d._near.append([a, b, float(way.get("width", 3.0)) * 0.5 + 0.5])
	# Vor dem Straßenbau: Terrain._follow_lanes führt danach nur Punkte nach, deren Kollision hier schon zum Gelände passt
	for d in res:
		d._follow(ter, h, col)
	return res


static func _join_shared(ter: Terrain, all: Array) -> void:
	if _shared_list == null:
		var js = JSON.parse_string(FileAccess.get_file_as_string(SHARED)) if FileAccess.file_exists(SHARED) else null
		_shared_list = js["decks"] if js is Dictionary and int(js.get("v", 0)) == 1 else []
	var key := ter.data_dir.trim_suffix("/").get_file()
	for e: Dictionary in _shared_list:
		var d = null
		if key == e["kachel"]:
			for o in all:
				if o.bm["id"] == e["id"]:
					d = o
		elif key == e["nachbar"]:
			d = new()
			d.bm = (e["deck"] as Dictionary).duplicate(true)      # den Baukörper zeichnet die Kachel, zu der das Deck gehört
			d._collect(false)
			all.append(d)
		if d != null:
			d._shared = true
			d._beyond = e["wege"][e["nachbar"] if key == e["kachel"] else e["kachel"]]
			for p: Array in e["rand"]:
				d._rim.append(Vector3(p[0], p[1], p[2]))


static func keep(h: PackedFloat32Array, col: PackedFloat32Array, decks: Array) -> void:
	## Straßenhöhe auf dem Deck wiederherstellen, nachdem Treppen und Senkungsflächen das Gelände geändert haben
	for d in decks:
		for i: int in d._deck:
			h[i] = d._deck[i]
		for i: int in d._deck_c:
			col[i] = d._deck_c[i]


static func paint(ter: Terrain, decks: Array, mask: Image) -> void:
	## Fahrbahn, Gleise und Gehwege der Decks in die Bodenmaske, bevor Bordlinien und Gehwegstreifen daraus entstehen
	for d in decks:
		d._paint(mask, ter)
	if not decks.is_empty() and mask.has_mipmaps():
		mask.generate_mipmaps()


static func street(city: Dictionary, decks: Array) -> Dictionary:
	## Kartendaten, in denen Straßen und Straßenbahngleise über kurze Brücken keine Brücken mehr sind: Dort gelten die Regeln der
	## gewöhnlichen Straße
	var on := {"roads": {}, "rails": {}}
	for d in decks:
		for r: Array in d._on:
			on["roads"][r[0]["id"]] = true
		for r: Dictionary in d._tracks:
			on["rails"][r["id"]] = true
	var res := city
	for key: String in on:
		var ids: Dictionary = on[key]
		if not (city.get(key, []) as Array).any(func(r: Dictionary) -> bool: return bool(r["bridge"]) and ids.has(r["id"])):
			continue
		if is_same(res, city):
			res = city.duplicate()
		res[key] = (city[key] as Array).map(func(r: Dictionary) -> Dictionary:
			if not (ids.has(r["id"]) and bool(r["bridge"])):
				return r
			var c := r.duplicate()
			c["bridge"] = false
			return c)
	return res


func _collect(fill: bool) -> void:
	var up := float(bm.get("walk_raise", 0.15))
	for part: Array in [["top_conc" if fill else "top", 0.0], ["top_walk", up]]:
		if part[0] == "top_walk":
			walk_from = drive.size()
		var t: Array = bm.get(part[0], [])
		for i in range(0, t.size() - 2, 3):
			drive.append(Vector3(t[i], float(t[i + 1]) - float(part[1]), t[i + 2]))
	if not drive.is_empty():
		box = Rect2(drive[0].x, drive[0].z, 0, 0)
		for p in drive:
			box = box.expand(Vector2(p.x, p.z))


func _annex(f, city: Dictionary) -> void:
	## Füllplatten flicken im Datenbau die Straßenbreite, wo das Gelände neben dem Deck absackt. Bei kurzen Brücken lägen sie als
	## Betonstücke auf der Straße: Sie gehören deshalb zum Deck. Außerhalb der Straße (nach einer Achskorrektur) entfallen sie
	var id := int(String(f.bm["id"]).trim_prefix("fill:"))
	var ways: Array = (city.get("roads", []) as Array).filter(func(r: Dictionary) -> bool: return int(r["id"]) == id)
	var inside := 0.0
	var total := 0.0
	for i in range(0, f.drive.size() - 2, 3):
		var a := Vector2(f.drive[i].x, f.drive[i].z)
		var b := Vector2(f.drive[i + 1].x, f.drive[i + 1].z)
		var c := Vector2(f.drive[i + 2].x, f.drive[i + 2].z)
		var m := (a + b + c) / 3.0
		var size := absf((b - a).cross(c - a))
		total += size
		for r: Dictionary in ways:
			var pts: Array = r["pts"]
			var hit := false
			for k in pts.size() - 1:
				var q := Geometry2D.get_closest_point_to_segment(m, Vector2(pts[k][0], pts[k][1]), Vector2(pts[k + 1][0], pts[k + 1][1]))
				hit = hit or q.distance_to(m) < float(r.get("width", 5.0)) * 0.5
			if hit:
				inside += size
				break
	_plates.append(f)
	if inside < total * 0.3:
		f.set_meta("weg", true)
		return
	drive = drive.slice(0, walk_from) + f.drive + drive.slice(walk_from)
	walk_from += f.drive.size()
	box = box.merge(f.box)


func _fits(city: Dictionary, all: Array) -> bool:
	## Fahrbahnen auf dem Deck suchen. Kurz ist die Brücke, wenn die Überfahrt samt anschließender Decks unter MAX_LEN bleibt.
	## Führt unter dem Deck eine Straße oder ein Gleis hindurch, bleibt es bei der Platte: Dort braucht das Gelände die untere Höhe
	for way: Dictionary in (city.get("roads", []) as Array) + _beyond + (city.get("rails", []) as Array):
		var pts: Array = way["pts"]
		var road := way.has("cls")
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			if (pts[i] as Array).size() < 3 or not box.grow(1.0).intersects(Rect2(a, Vector2.ZERO).expand(b)):
				continue
			var n := maxi(int(a.distance_to(b) * 2.0), 1)
			var first := Vector2.INF
			var last := Vector2.INF
			for j in n + 1:
				var f := float(j) / float(n)
				var q := a.lerp(b, f)
				var y := surface(q.x, q.y, walk_from)
				if is_nan(y):
					continue
				var d := y - lerpf(float(pts[i][2]), float(pts[i + 1][2]), f)
				if d > 1.5:
					return false
				if absf(d) < 0.8:
					last = q
					if first == Vector2.INF:
						first = q
			if road and first != Vector2.INF and first != last:
				_on.append([way, first, last, (b - a).normalized()])
			elif not road and first != Vector2.INF and String(way.get("kind", "")) == "tram" and not _tracks.has(way):
				_tracks.append(way)
	if _on.is_empty():
		return false
	var best: Array = _on[0]
	for r: Array in _on:
		if (r[1] as Vector2).distance_squared_to(r[2]) > (best[1] as Vector2).distance_squared_to(best[2]):
			best = r
	var near := all.filter(func(d) -> bool: return d.box.grow(1.0).intersects(box.grow(MAX_LEN)))
	var mid: Vector2 = (best[1] + best[2]) * 0.5
	var sum := 0.0
	for s: float in [-1.0, 1.0]:
		var o := 0.5
		while o < MAX_LEN and near.any(func(d) -> bool: return not is_nan(d.surface(mid.x + best[3].x * o * s, mid.y + best[3].y * o * s, d.walk_from))):
			o += 0.5
		sum += o
	if sum > MAX_LEN:
		return false
	# Straßen auf dem Deck und alle, die an ihren Enden anschließen
	var ends := {}
	for r: Array in _on:
		for k: int in [0, -1]:
			ends[Vector2(r[0]["pts"][k][0], r[0]["pts"][k][1]).snapped(Vector2(0.1, 0.1))] = true
	for way: Dictionary in (city.get("roads", []) as Array) + _beyond:
		if String(way["cls"]) in FOOT:
			continue
		var pts: Array = way["pts"]
		if not [0, -1].any(func(k: int) -> bool: return ends.has(Vector2(pts[k][0], pts[k][1]).snapped(Vector2(0.1, 0.1)))):
			continue
		for i in pts.size() - 1:
			var a := Vector2(pts[i][0], pts[i][1])
			var b := Vector2(pts[i + 1][0], pts[i + 1][1])
			if box.grow(LEAD).intersects(Rect2(a, Vector2.ZERO).expand(b).grow(0.1)):
				_lanes.append([a, b, float(way.get("width", 5.0)) * 0.5])
	return true


func _lane_nodes(w: int, ox: float, oz: float, off: float, more: float, reach := LEAD) -> Dictionary:
	## Rasterpunkte auf der Fahrbahn, auf dem Deck und bis LEAD davor
	var res := {}
	var area := box.grow(reach)
	for l: Array in _lanes:
		var bb := Rect2(l[0], Vector2.ZERO).expand(l[1]).grow(l[2] + more).intersection(area)
		for z in range(maxi(ceili(bb.position.y - oz - off), 0), mini(floori(bb.end.y - oz - off), w - 1) + 1):
			for x in range(maxi(ceili(bb.position.x - ox - off), 0), mini(floori(bb.end.x - ox - off), w - 1) + 1):
				var p := Vector2(x + off + ox, z + off + oz)
				if Geometry2D.get_closest_point_to_segment(p, l[0], l[1]).distance_to(p) < l[2] + more:
					res[z * w + x] = true
	return res


func _smooth(plan: Dictionary, res: Dictionary, h: PackedFloat32Array, w: int, ox: float, oz: float, off: float) -> Dictionary:
	## Rückgabe: Rasterpunkte unter der Fahrbahn. Im Geländemodell ziehen sich vor manchen Brücken Gräben und Buckel von 10 bis 30 cm quer über die Straße (Durchlass,
	## Mauerfuß, Fuge zweier Befliegungen). Gemittelt wird nur unter Fahrbahnpunkten, das Deck selbst gibt höchstens 6 cm nach
	var lane := _lane_nodes(w, ox, oz, off, 0.0)
	# Nachbarn einmal suchen und in gepackten Feldern rechnen, das Anheben läuft bei jedem Laden einer Kachel
	var at := PackedInt32Array(lane.keys())
	var place := {}
	var old := PackedFloat32Array()
	var much := PackedFloat32Array()
	for k in at.size():
		place[at[k]] = k
		old.append(res[at[k]] if plan.has(at[k]) else h[at[k]])
		much.append(0.06 if plan.has(at[k]) else 0.35)
	var near := PackedInt32Array()
	for i in at:
		for n: Vector2i in RING:
			var x := i % w + n.x
			near.append(int(place.get(i + n.y * w + n.x, -1)) if x >= 0 and x < w else -1)
	var v := old.duplicate()
	# Das Kollisionsraster (off 0) übernimmt die Fahrbahn am Ende aus dem sichtbaren Gelände (_follow)
	for k in SOFT if off > 0.0 else 0:
		var neu := v.duplicate()
		var most := 0.0
		for i in at.size():
			var y := v[i]
			var sum := y * 2.0
			var g := 2.0
			for j in range(i * 8, i * 8 + 8):
				# mehr als 50 cm sind die Kante einer Mauer oder Öffnung, keine Unebenheit
				if near[j] >= 0 and absf(v[near[j]] - y) < 0.5:
					sum += v[near[j]]
					g += 1.0
			neu[i] = clampf(sum / g, old[i] - much[i], old[i] + much[i])
			most = maxf(most, absf(neu[i] - y))
		v = neu
		if most < 0.002:
			break
	for k in at.size():
		if res.has(at[k]):
			res[at[k]] = v[k]
		if not plan.has(at[k]):
			h[at[k]] = v[k]
	# Liegt ein Absatz genau am Fahrbahnrand, trägt das Gelände den Bordstein nicht: die nächste Reihe Punkte mitnehmen
	for i: int in _lane_nodes(w, ox, oz, off, 0.7):
		if lane.has(i) or plan.has(i):
			continue
		var top := -INF
		for n: Vector2i in RING:
			var j := i + n.y * w + n.x
			if place.has(j) and absi(j % w - i % w) < 2:
				top = maxf(top, v[place[j]])
		if top - h[i] > 0.08 and top - h[i] < 0.6:
			h[i] = top
			if res.has(i):
				res[i] = top
	return lane


func surface(x: float, z: float, count: int) -> float:
	## Fahrbahnhöhe des Decks, NAN außerhalb; count begrenzt auf die ersten Punkte (ohne Gehwege)
	var p := Vector2(x, z)
	if not box.grow(0.01).has_point(p):
		return NAN
	for i in range(0, count, 3):
		var a := drive[i]
		var b := drive[i + 1]
		var c := drive[i + 2]
		if x < minf(a.x, minf(b.x, c.x)) or x > maxf(a.x, maxf(b.x, c.x)) or z < minf(a.z, minf(b.z, c.z)) or z > maxf(a.z, maxf(b.z, c.z)):
			continue
		var y := _height_in(p, a, b, c)
		if not is_nan(y):
			return y
	return NAN


static func _height_in(p: Vector2, a: Vector3, b: Vector3, c: Vector3) -> float:
	var u := Vector2(b.x - a.x, b.z - a.z)
	var v := Vector2(c.x - a.x, c.z - a.z)
	var f := u.cross(v)
	if absf(f) < 1e-7:
		return NAN
	var q := p - Vector2(a.x, a.z)
	var s := q.cross(v) / f
	var t := u.cross(q) / f
	if s < -1e-4 or t < -1e-4 or s + t > 1.0002:
		return NAN
	return a.y + (b.y - a.y) * s + (c.y - a.y) * t


func _raster(w: int, ox: float, oz: float, off: float) -> Dictionary:
	## Rasterpunkt -> Fahrbahnhöhe; off: Lage der Punkte in ihrer Zelle
	var res := {}
	for i in range(0, drive.size() - 2, 3):
		var a := drive[i]
		var b := drive[i + 1]
		var c := drive[i + 2]
		for z in range(maxi(ceili(minf(a.z, minf(b.z, c.z)) - oz - off), 0), mini(floori(maxf(a.z, maxf(b.z, c.z)) - oz - off), w - 1) + 1):
			for x in range(maxi(ceili(minf(a.x, minf(b.x, c.x)) - ox - off), 0), mini(floori(maxf(a.x, maxf(b.x, c.x)) - ox - off), w - 1) + 1):
				var y := _height_in(Vector2(x + off + ox, z + off + oz), a, b, c)
				if not is_nan(y):
					res[z * w + x] = y
	return res


func shift(x: float, z: float) -> float:
	## Abweichung der Straße von der Deckhöhe der Kartendaten: an den Enden genau die des Geländes, dazwischen gemittelt
	var s := 0.0
	var g := 0.0
	for r in _rim:
		var k := 1.0 / maxf((r.x - x) * (r.x - x) + (r.y - z) * (r.y - z), 0.04)
		s += r.z * k
		g += k
	return s / g if g > 0.0 else 0.0


func _lift_nodes(ter: Terrain, h: PackedFloat32Array, col: PackedFloat32Array) -> bool:
	var w := ter.grid_w
	var ox := ter.center.x - ter.world_size * 0.5
	var oz := ter.center.y - ter.world_size * 0.5
	# Anschluss: Straßenhöhe zwei Meter vor jedem Deckende, meist reicht die Senke des Datenbaus nicht so weit
	for r: Array in _on if not _shared else []:        # sonst aus der Datei, beide Kacheln brauchen dieselben Werte
		var dir: Vector2 = r[3]
		var side := Vector2(-dir.y, dir.x)
		var hw := float(r[0].get("width", 5.0)) * 0.4
		for e: Array in [[r[1], -dir], [r[2], dir]]:
			for t: float in [-hw, 0.0, hw]:
				var q: Vector2 = e[0] + side * t
				var y := NAN
				var o := 0.0
				while o < 4.0:
					var z := surface(q.x, q.y, drive.size())
					if is_nan(z):
						break
					y = z
					q += e[1] * 0.25
					o += 0.25
				if is_nan(y) or o >= 4.0:
					continue                       # die Fahrbahn läuft auf demselben Deck weiter
				var dy := 0.0
				for k in 4:
					var g: Vector2 = q + e[1] * (1.75 + k)
					dy = ter.ground_at(g.x, g.y) - y
					if absf(dy + DIP) > 0.02:      # noch in der Senke: einen Meter weiter draußen messen
						break
				if absf(dy) < JOIN:
					_rim.append(Vector3(q.x, q.y, dy))
	if _rim.is_empty():
		return false                       # keine anschließende Straße: Deck unverändert lassen
	_road = _level(_raster(w, ox, oz, 0.5), _low, _deck, h, w, ox, oz, 0.5)
	if col.size() == (w + 1) * (w + 1):
		_road_c = _level(_raster(w + 1, ox, oz, 0.0), _low_c, _deck_c, col, w + 1, ox, oz, 0.0)
	return not _road.is_empty()


func _level(plan: Dictionary, low: Dictionary, deck: Dictionary, h: PackedFloat32Array, w: int, ox: float, oz: float, off: float) -> Dictionary:
	var res := {}
	for i: int in plan:
		res[i] = float(plan[i]) + shift(i % w + off + ox, i / w + off + oz)
		if float(plan[i]) - h[i] > OPEN:
			low[i] = h[i]
	# Senke des Datenbaus neben dem Deck: Punkte, die genau um DIP unter der Deckhöhe liegen
	var raw := plan.duplicate()
	var front: Array = plan.keys()
	for k in 3:
		var next: Array = []
		for i: int in front:
			for n: Vector2i in RING:
				var x := i % w + n.x
				var z := i / w + n.y
				var j := z * w + x
				if x < 0 or z < 0 or x >= w or z >= w or res.has(j) or absf(h[j] - float(raw[i]) + DIP) > 0.02:
					continue
				raw[j] = raw[i]
				h[j] = float(raw[i]) + shift(x + off + ox, z + off + oz)
				res[j] = h[j]
				next.append(j)
		front = next
	_approach(plan, res, h, w, ox, oz, off)
	var lane := _smooth(plan, res, h, w, ox, oz, off)
	# Kranz von einem Meter: gibt den angeschnittenen Zellen am Rand eine Höhe. Der Boden daneben steht bis nach den Bordsteinen
	# auf Straßenhöhe, sonst kippte der Gehweg am Deckrand zum Bach hin ab (_low gibt ihn danach zurück)
	front = []
	for n: Vector2i in RING:
		for i: int in plan:
			var x := i % w + n.x
			var z := i / w + n.y
			var j := z * w + x
			if x < 0 or z < 0 or x >= w or z >= w or res.has(j):
				continue
			res[j] = res[i]
			if lane.has(j) and float(res[i]) - h[j] < 0.6 and h[j] < float(res[i]):
				h[j] = res[i]                  # Fahrbahn vor dem Deckende: flache Mulde, kein Bach
			elif h[j] < float(res[i]) - 0.05:
				low[j] = h[j]
				h[j] = res[i]
			elif h[j] - float(res[i]) < EDGE:
				h[j] = res[i]
				front.append(j)
	# Vor den Deckenden läuft der Gehweg mit sanftem Anstieg auf das Gelände, statt an der Kante des Kranzes hochzuspringen
	var seen := {}
	for k in 4:
		var next: Array = []
		for i: int in front:
			for n: Vector2i in RING:
				var x := i % w + n.x
				var z := i / w + n.y
				var j := z * w + x
				if x < 0 or z < 0 or x >= w or z >= w or res.has(j) or seen.has(j) or not _in_walk(Vector2(x + off + ox, z + off + oz)):
					continue
				var top := h[i] + RISE
				if h[j] > top and h[j] - top < BANK:
					h[j] = top
					seen[j] = true
					next.append(j)
		front = next
	# Widerlager: Die letzte Reihe Punkte unter dem Deckende trägt die Fahrbahn davor mit. Fiele sie auf das Bachbett, zöge sie
	# den angeschnittenen Streifen zwischen Deckkante und nächstem Rasterpunkt mit hinab
	for i: int in low.keys():
		if not lane.has(i) or float(res[i]) - float(low[i]) > ABUT:
			continue
		for n: Vector2i in RING:
			var j := i + n.y * w + n.x
			if lane.has(j) and not plan.has(j) and not low.has(j) and absi(j % w - i % w) < 2:
				low.erase(i)
				h[i] = res[i]
				break
	for i: int in plan:
		h[i] = res[i]
		deck[i] = res[i]
	return res


func _in_walk(p: Vector2) -> bool:
	## Fahrbahn und Gehwege der Straßen auf dem Deck, auch in der Verlängerung vor den Enden
	for r: Array in _on:
		if absf((p - r[1]).cross(r[3])) < float(r[0].get("width", 5.0)) * 0.5 + 2.5:
			return true
	return false


func _approach(plan: Dictionary, res: Dictionary, h: PackedFloat32Array, w: int, ox: float, oz: float, off: float) -> void:
	## Die letzten Meter vor dem Deck: In der Fahrspur gleichen Mulden und Buckel sich auf die Gerade zwischen Deckkante und
	## Straße aus, größere Abweichungen sind Gelände und bleiben. Auf der Fahrbahn selbst verschwinden auch tiefere Mulden: Die
	## Böschung des Bachs greift im 1-m-Raster stellenweise unter das Deckende, dort klaffte ein Loch
	var neu := {}
	for r: Array in _on:
		var dir: Vector2 = r[3]
		var side := Vector2(-dir.y, dir.x)
		var hw := float(r[0].get("width", 5.0)) * 0.5 + 0.5
		for e: Array in [[r[1], -dir], [r[2], dir]]:
			var o: Vector2 = e[1]
			# Nur am Ende des Decks: Wo sich die Straße mitten auf der Brücke verengt, liegt neben dem Deck der Bach
			# Der letzte Punkt auf dem Deck ist nur auf einen halben Meter genau
			var out := 0.0
			while out < 0.8 and not is_nan(surface(e[0].x + o.x * out, e[0].y + o.y * out, drive.size())):
				out += 0.1
			var hole := HOLE if out < 0.8 else 0.3
			var bb := Rect2(e[0], Vector2.ZERO)
			for q: Vector2 in [e[0] + side * hw - o * hw, e[0] - side * hw - o * hw, e[0] + side * hw + o * (hw + RUN), e[0] - side * hw + o * (hw + RUN)]:
				bb = bb.expand(q)
			for z in range(maxi(int(bb.position.y - oz), 0), mini(int(bb.end.y - oz) + 1, w)):
				for x in range(maxi(int(bb.position.x - ox), 0), mini(int(bb.end.x - ox) + 1, w)):
					var j := z * w + x
					var p := Vector2(x + off + ox, z + off + oz)
					if plan.has(j) or absf((p - e[0]).dot(side)) > hw:
						continue
					# in halben Metern zurück bis zum ersten Rasterpunkt auf dem Deck, dann dessen genaue Fläche
					var d := 0.0
					var y := NAN
					while d < RUN - 1.0 and is_nan(y):
						d += 0.5
						if plan.has(int(z + 0.5 - o.y * d) * w + int(x + 0.5 - o.x * d)):
							y = surface(p.x - o.x * d, p.y - o.y * d, drive.size())
					var far := p + o * (RUN - d) - Vector2(off + ox, off + oz)
					if is_nan(y) or far.x < 0.0 or far.y < 0.0 or far.x > w - 2.0 or far.y > w - 2.0:
						continue
					y += shift(p.x - o.x * d, p.y - o.y * d)
					var i := int(far.y) * w + int(far.x)
					var fx := far.x - int(far.x)
					var y2 := lerpf(lerpf(h[i], h[i + 1], fx), lerpf(h[i + w], h[i + w + 1], fx), far.y - int(far.y))
					var line := lerpf(y, y2, d / RUN)
					if h[j] - line < 0.3 and line - h[j] < hole and absf(y2 - y) < 0.6:
						neu[j] = line
	for j: int in neu:
		h[j] = neu[j]
		res[j] = neu[j]


func _move(city: Dictionary) -> void:
	## Das Bauwerk rückt mit: Kappe, Stirn, Untersicht und Geländer behalten ihren Abstand zur Straße
	for r: Array in city.get("bridge_rails", []):
		var m := Vector2(float(r[0]) + float(r[2]), float(r[1]) + float(r[3])) * 0.5
		if not box.grow(0.6).has_point(m):
			continue
		var y := NAN
		for o: Vector2 in [Vector2.ZERO, Vector2(0.6, 0), Vector2(-0.6, 0), Vector2(0, 0.6), Vector2(0, -0.6)]:
			y = surface(m.x + o.x, m.y + o.y, drive.size()) if is_nan(y) else y
		if not is_nan(y) and absf(float(r[4]) - y) < 1.0:
			r[4] = float(r[4]) + shift(m.x, m.y)
	for part in [self] + _plates:
		for key: String in ["top", "top_walk", "top_conc", "curb", "side", "bot"]:
			var t: Array = part.bm.get(key, [])
			if part.has_meta("weg"):
				t.clear()
			for i in range(0, t.size() - 2, 3):
				t[i + 1] = float(t[i + 1]) + shift(t[i], t[i + 2])


func _cells(f: float, o: Vector2, n: int) -> Dictionary:
	## Zellen eines Rasters mit f Zellen je Meter, deren Mitte auf dem Deck liegt
	var res := {}
	for i in range(0, drive.size() - 2, 3):
		var a := drive[i]
		var b := drive[i + 1]
		var c := drive[i + 2]
		for z in range(maxi(ceili((minf(a.z, minf(b.z, c.z)) - o.y) * f - 0.5), 0), mini(floori((maxf(a.z, maxf(b.z, c.z)) - o.y) * f - 0.5), n - 1) + 1):
			for x in range(maxi(ceili((minf(a.x, minf(b.x, c.x)) - o.x) * f - 0.5), 0), mini(floori((maxf(a.x, maxf(b.x, c.x)) - o.x) * f - 0.5), n - 1) + 1):
				var p := Vector2i(x, z)
				if not res.has(p) and not is_nan(_height_in((Vector2(p) + Vector2(0.5, 0.5)) / f + o, a, b, c)):
					res[p] = true
	return res


func _paint(mask: Image, ter: Terrain) -> void:
	## Der Datenbau zeichnet Brücken nicht in die Bodenmaske: Auf dem Deck steht dort Platz, die Fahrbahn endet davor in Halbkreisen.
	## Gezeichnet wird wie dort (Achse ± halbe Breite im selben Raster), sonst bekäme der Bordstein an der Deckkante einen Knick
	var f := mask.get_width() / ter.world_size
	var o := ter.center - Vector2.ONE * ter.world_size * 0.5
	for p: Vector2i in _cells(f, o, mask.get_width()):
		var m := mask.get_pixelv(p)
		if m.r < 0.5:
			mask.set_pixelv(p, Color(0.0, 1.0, 0.0, m.a))
	var done := {}
	for r: Array in _on:
		var way: Dictionary = r[0]
		var piece := "%d %s" % [int(way["id"]), way["pts"][0]]       # an der Kachelgrenze gibt es einen Weg zweimal, je Seite ein Stück
		if done.has(piece) or String(way["cls"]) in FOOT:
			continue
		done[piece] = true
		# Ein Weg mit Brückenkennung reicht oft einige Meter über das Deck hinaus, auch dort fehlt er in der Maske
		_band(mask, way["pts"], float(way.get("width", 5.0)) * 0.5, 6.0 if bool(way["bridge"]) else 1.0, f, o, false)
	for way: Dictionary in _tracks:
		_band(mask, way["pts"], TRACK, 6.0 if bool(way["bridge"]) else 1.0, f, o, true)
	_trim(mask, ter, f, o)


func _trim(mask: Image, ter: Terrain, f: float, o: Vector2) -> void:
	## Belag neben dem Deck, unter dem der Boden abfällt: Bei schmalen Decks liegt die Straßenachse der Karte neben der Deckmitte,
	## die Fahrbahn ragte dort als Asphaltstreifen auf die Böschung. Fester Boden neben dem Deck behält seinen Belag
	var on := _cells(f, o, mask.get_width())
	var bb := box.grow(2.0)
	for z in range(maxi(int((bb.position.y - o.y) * f), 0), mini(int((bb.end.y - o.y) * f) + 1, mask.get_height())):
		for x in range(maxi(int((bb.position.x - o.x) * f), 0), mini(int((bb.end.x - o.x) * f) + 1, mask.get_width())):
			var m := mask.get_pixel(x, z)
			if maxf(m.r, maxf(m.g, m.b)) < 0.5 or on.has(Vector2i(x, z)):
				continue
			var p := (Vector2(x, z) + Vector2(0.5, 0.5)) / f + o
			var i := int(p.y - o.y) * ter.grid_w + int(p.x - o.x)
			var ground: float = _low.get(i, ter.heights[i])
			for r: Array in _on:
				var c := Geometry2D.get_closest_point_to_segment(p, r[1], r[2])
				if absf((p - c).dot(r[3])) > 0.05 or p.distance_to(c) > float(r[0].get("width", 5.0)) * 0.5 + 2.5 or ground > ter.ground_at(c.x, c.y) - 0.4:
					continue
				if not _near.any(func(s: Array) -> bool: return Geometry2D.get_closest_point_to_segment(p, s[0], s[1]).distance_to(p) < s[2]):
					mask.set_pixel(x, z, Color(0.0, 0.0, 0.0, m.a))
				break


func _band(mask: Image, pts: Array, hw: float, out: float, f: float, o: Vector2, track: bool) -> void:
	## Straße oder Gleis auf dem Deck und bis out Meter davor in die Maske zeichnen
	var room := box.grow(out)
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var bb := Rect2(a, Vector2.ZERO).expand(b).grow(hw).intersection(room)
		if not bb.has_area():
			continue
		for z in range(maxi(int((bb.position.y - o.y) * f), 0), mini(int((bb.end.y - o.y) * f) + 1, mask.get_height())):
			for x in range(maxi(int((bb.position.x - o.x) * f), 0), mini(int((bb.end.x - o.x) * f) + 1, mask.get_width())):
				var p := (Vector2(x, z) + Vector2(0.5, 0.5)) / f + o
				if Geometry2D.get_closest_point_to_segment(p, a, b).distance_squared_to(p) > hw * hw or not room.has_point(p):
					continue
				var m := mask.get_pixel(x, z)
				if track:
					m.a = 1.0
				elif m.r > 0.5:
					continue
				else:
					m = Color(1.0, 0.0, 0.0, m.a)
				mask.set_pixel(x, z, m)


static func free_paths(ter: Terrain, decks: Array, img: Image) -> void:
	## Die Kantenrampe der Wege stammt aus der Maske ohne Decks und legte dort wieder Platz auf den Gehweg
	if img == null:
		return
	var o := ter.center - Vector2.ONE * ter.world_size * 0.5
	for d in decks:
		for p: Vector2i in d._cells(4.0 * img.get_width() / ter.world_size, o, img.get_width() * 4):
			var c := img.get_pixel(p.x >> 2, p.y >> 2)
			if c.a > 0.0:
				c.a = 0.0
				img.set_pixel(p.x >> 2, p.y >> 2, c)


static func pits(ter: Terrain, decks: Array) -> void:
	## Öffnungen für terrain.gdshader: Die Bodenmaske gilt für das Deck, das Bachbett darunter liegt in Schotter statt in Asphalt
	var n := 0
	var at := PackedVector4Array()
	var size := PackedVector4Array()
	var skew := PackedFloat32Array()
	for d in decks:
		if d._low.is_empty() or n >= PITS:
			continue
		var r: Array = d._on[0]
		for q: Array in d._on:
			if float(q[0].get("width", 5.0)) > float(r[0].get("width", 5.0)):
				r = q
		var dir: Vector2 = r[3]
		var side := Vector2(-dir.y, dir.x)
		var lo := Vector2.INF
		var hi := -Vector2.INF
		for p: Vector3 in d.drive:
			var q := Vector2(Vector2(p.x, p.z).dot(dir), Vector2(p.x, p.z).dot(side))
			lo = lo.min(q)
			hi = hi.max(q)
		# schräge Widerlager: Lage der beiden Deckenden am linken und am rechten Rand
		var mid := (lo + hi) * 0.5
		var ends := [Vector2(INF, -INF), Vector2(INF, -INF)]
		for p: Vector3 in d.drive:
			var t := Vector2(p.x, p.z).dot(side)
			if absf(t - mid.y) > (hi.y - lo.y) * 0.3:
				var e: Vector2 = ends[0 if t < mid.y else 1]
				var s := Vector2(p.x, p.z).dot(dir)
				ends[0 if t < mid.y else 1] = Vector2(minf(e.x, s), maxf(e.y, s))
		var slant: float = (ends[1].x + ends[1].y - ends[0].x - ends[0].y) * 0.5 / maxf(hi.y - lo.y, 1.0) if ends[0].x < INF and ends[1].x < INF else 0.0
		var c := dir * mid.x + side * mid.y
		var y: float = ter.road_at(c.x, c.y)
		if d._shared:                          # die Mitte kann jenseits der Kachelgrenze liegen
			y = d.surface(c.x, c.y, d.drive.size())
			y = ter.road_at(c.x, c.y) if is_nan(y) else y + d.shift(c.x, c.y)
		var rise := (ter.road_at(c.x + dir.x * 2.0, c.y + dir.y * 2.0) - ter.road_at(c.x - dir.x * 2.0, c.y - dir.y * 2.0)) * 0.25
		at.append(Vector4(c.x, c.y, dir.x, dir.y))
		size.append(Vector4((hi.x - lo.x - absf(slant) * (hi.y - lo.y)) * 0.5, (hi.y - lo.y) * 0.5, y, rise))
		skew.append(slant)
		n += 1
	if n == 0:
		return
	at.resize(PITS)
	size.resize(PITS)
	skew.resize(PITS)
	ter.material.set_shader_parameter("pit_at", at)
	ter.material.set_shader_parameter("pit_size", size)
	ter.material.set_shader_parameter("pit_skew", skew)
	ter.material.set_shader_parameter("pit_n", n)


static func lower(ter: Terrain, h: PackedFloat32Array, col: PackedFloat32Array, decks: Array) -> void:
	## Nach den Bordsteinen: Höhen für das Netz merken, über der Öffnung das Bachbett zurückgeben
	for d in decks:
		_settle(d._road, d._low, h)
		_settle(d._road_c, d._low_c, col)
		for i: int in d._road:
			if absf(float(d._road[i]) - h[i]) > 0.02:
				ter.over[i] = d._road[i]
		# Zellen zu 0,25 m und eine Zelle Rand: Gröber fiel am schrägen Rand ein Streifen Gehweg ins Bachbett
		var wide := ter.grid_w * 4
		var cells: Dictionary = d._cells(4.0, ter.center - Vector2.ONE * ter.world_size * 0.5, wide)
		for p: Vector2i in cells:
			ter.on_deck[p.y * wide + p.x] = true
			for n: Vector2i in RING:
				var q := p + n
				if q.x >= 0 and q.y >= 0 and q.x < wide and q.y < wide:
					ter.on_deck[q.y * wide + q.x] = true
		d._banks(ter, h, col)


func _follow(ter: Terrain, h: PackedFloat32Array, col: PackedFloat32Array) -> void:
	## Kollision der Fahrbahn aus der sichtbaren Fläche ableiten. Beide Raster stammen aus eigenen Rechnungen und wichen vor den
	## Decks bis 16 cm voneinander ab, dort schwebte das Auto oder sank ein
	var w := ter.grid_w
	if col.size() != (w + 1) * (w + 1):
		return
	var ox := ter.center.x - ter.world_size * 0.5
	var oz := ter.center.y - ter.world_size * 0.5
	for j: int in _lane_nodes(w + 1, ox, oz, 0.0, 1.0):
		var x := j % (w + 1)
		var z := j / (w + 1)
		if x < 1 or z < 1 or x >= w or z >= w:
			continue
		var i := z * w + x
		var y := (h[i] + h[i - 1] + h[i - w] + h[i - w - 1]) * 0.25
		if absf(col[j] - y) < 0.4:
			col[j] = y
			if _road_c.has(j):
				_road_c[j] = y
			if _deck_c.has(j):
				_deck_c[j] = y                 # keep() stellt sonst die alte Höhe wieder her


func _chains() -> Array:
	## Fahrbahnen vor und auf dem Deck als durchgehende Linien mit Stützpunkten alle STEP Meter: [Punkte, halbe Breiten]
	var ways: Array = []
	for l: Array in _lanes:
		var hit := false
		for c: Array in ways:
			# Wege wechseln an der Brücke die Nummer, die Kante läuft durch
			for turn in 2:
				var a: Vector2 = l[turn]
				var b: Vector2 = l[1 - turn]
				for e: int in [-1, 0]:
					var p: PackedVector2Array = c[0]
					var dir := (p[-1] - p[-2]) if e == -1 else (p[0] - p[1])
					if hit or p[e].distance_to(a) > 0.05 or absf(float(c[1][e]) - float(l[2])) > 0.8 or dir.normalized().dot((b - a).normalized()) < 0.8:
						continue
					hit = true
					if e == -1:
						c[0].append(b)
						c[1].append(l[2])
					else:
						c[0].insert(0, b)
						c[1].insert(0, l[2])
		if not hit and (l[0] as Vector2).distance_to(l[1]) > 0.05:
			ways.append([PackedVector2Array([l[0], l[1]]), PackedFloat32Array([l[2], l[2]])])
	var res: Array = []
	var area := box.grow(LEAD + 6.0)
	for c: Array in ways:
		var pts := PackedVector2Array()
		var hw := PackedFloat32Array()
		var rest := 0.0
		for i in c[0].size() - 1:
			var a: Vector2 = c[0][i]
			var b: Vector2 = c[0][i + 1]
			var len := a.distance_to(b)
			while rest < len:
				var p := a.lerp(b, rest / len)
				if area.has_point(p):
					pts.append(p)
					hw.append(lerpf(c[1][i], c[1][i + 1], rest / len))
				rest += STEP
			rest -= len
		if pts.size() > 3:
			res.append([pts, hw])
	return res


func _level_at(p: Vector2, nodes: Dictionary, h: PackedFloat32Array, w: int, ox: float, oz: float) -> float:
	## Höhe der Fahrbahn aus den Rasterpunkten unter der Fahrbahn allein (ausgleichende Ebene, nahe Punkte zählen mehr). Das
	## gezeichnete Gelände mittelt an der Kante den Abgrund daneben mit ein
	var s := PackedFloat64Array()
	s.resize(9)                                # Gewicht, x, z, xx, xz, zz, y, xy, zy
	for z in range(maxi(int(p.y - oz - 2.7), 0), mini(int(p.y - oz + 2.7), w - 1) + 1):
		for x in range(maxi(int(p.x - ox - 2.7), 0), mini(int(p.x - ox + 2.7), w - 1) + 1):
			var i := z * w + x
			var u := x + 0.5 + ox - p.x
			var v := z + 0.5 + oz - p.y
			var g := 1.0 - (u * u + v * v) / 6.25
			if g <= 0.0 or not nodes.has(i):
				continue
			g *= g
			var y: float = _road.get(i, h[i])
			for k: Array in [[0, 1.0], [1, u], [2, v], [3, u * u], [4, u * v], [5, v * v], [6, y], [7, u * y], [8, v * y]]:
				s[k[0]] += g * k[1]
	if s[0] < 0.8:
		return NAN
	var f := s[0] * (s[3] * s[5] - s[4] * s[4]) - s[1] * (s[1] * s[5] - s[4] * s[2]) + s[2] * (s[1] * s[4] - s[3] * s[2])
	if f < 0.01 * s[0] * s[0] * s[0]:
		return s[6] / s[0]
	return (s[6] * (s[3] * s[5] - s[4] * s[4]) - s[1] * (s[7] * s[5] - s[4] * s[8]) + s[2] * (s[7] * s[4] - s[3] * s[8])) / f


func _banks(ter: Terrain, h: PackedFloat32Array, col: PackedFloat32Array) -> void:
	## Stützkanten: Läuft die Straße vor dem Deck auf einer Ufermauer, fällt der Boden gleich neben der Fahrbahn um Meter ab. Im
	## 1-m-Raster wird daraus eine Schräge, die schon auf der Fahrbahn beginnt. Hier bleibt die Fahrbahn bis zur Kante eben, die
	## Kante selbst ist eine Mauer (walls.gd)
	var w := ter.grid_w
	var o := ter.center - Vector2.ONE * ter.world_size * 0.5
	var room := Rect2(o, Vector2.ONE * ter.world_size).grow(-4.0)
	var nodes := {}
	var free := func(e: Vector2, n: Vector2) -> bool:
		return room.has_point(e) and is_nan(surface(e.x, e.y, drive.size())) and is_nan(surface(e.x + n.x * 0.3, e.y + n.y * 0.3, drive.size())) and not _in_lane(e + n * 0.4)
	for c: Array in _chains():
		var pts: PackedVector2Array = c[0]
		var m := pts.size()
		for side: float in [1.0, -1.0]:
			var out := PackedVector2Array()        # Richtung nach außen
			var drop := PackedFloat32Array()       # Abfall neben der Kante, unter 0: hier gibt es keine freie Kante
			for i in m:
				var t := (pts[mini(i + 1, m - 1)] - pts[maxi(i - 1, 0)]).normalized()
				var n := Vector2(-t.y, t.x) * side
				var e := pts[i] + n * float(c[1][i])
				out.append(n)
				var fall := -1.0
				if free.call(e, n):
					for k in 5:
						var u := e + n * (k * 0.4 - 0.8)
						fall = maxf(fall, ter.ground_at(u.x, u.y) - ter.ground_at(u.x + n.x, u.y + n.y))
				drop.append(fall)
			var i := 0
			while i < m:
				var k := i
				var most := 0.0
				var near := false
				while k < m and drop[k] > CLIFF * 0.55:
					most = maxf(most, drop[k])
					near = near or box.grow(LEAD).has_point(pts[k])
					k += 1
				if most > CLIFF and near and k - i > 2:
					if nodes.is_empty():
						nodes = _lane_nodes(w, o.x, o.y, 0.5, 0.0, LEAD + 7.0)
						for j: int in _deck:
							nodes[j] = true
					_bank(ter, h, col, c, out, i, k - 1, nodes, free)
				i = k + 1


func _bank(ter: Terrain, h: PackedFloat32Array, col: PackedFloat32Array, c: Array, out: PackedVector2Array, from: int, to: int, nodes: Dictionary, free: Callable) -> void:
	var w := ter.grid_w
	var o := ter.center - Vector2.ONE * ter.world_size * 0.5
	var rows: Array = []                       # je Stützpunkt vier Punkte quer: Straßenmitte (höchstens 2,2 m innen) bis Kante
	var top := PackedVector3Array()
	var nrm := PackedVector2Array()
	var low := PackedFloat32Array()
	for i in range(from - 1, to + 2):
		var q := clampi(i, 0, out.size() - 1)
		var p: Vector2 = c[0][q]
		var n := out[q]
		var hw: float = c[1][q]
		var wall := i >= from and i <= to
		if not wall and q != i:
			continue
		if not wall:
			# Am Deck genau bis an dessen Kante, sonst läuft der Streifen einen Schritt weiter auf das Gelände aus
			var g := from if i < from else to
			if not free.call(p + n * hw, n):
				var a := 0.0
				var b := 1.0
				for k in 5:
					var f := (a + b) * 0.5
					var u := out[g].lerp(n, f).normalized()
					if free.call(c[0][g].lerp(c[0][q], f) + u * lerpf(c[1][g], hw, f), u):
						a = f
					else:
						b = f
				p = c[0][g].lerp(p, b)
				n = out[g].lerp(n, b).normalized()
				hw = lerpf(c[1][g], hw, b)
				wall = true
		var inner := maxf(hw - 2.2, 0.0)
		var row := PackedVector3Array()
		for k in 4:
			var x := p + n * lerpf(inner, hw + 0.05, k / 3.0)
			var y := _level_at(x, nodes, h, w, o.x, o.y) if wall else _drawn(x, h, w, o)
			row.append(Vector3(x.x, y if not is_nan(y) else ter.ground_at(x.x, x.y), x.y))
		rows.append(row)
		if wall:
			var foot := INF
			for u: float in [0.6, 1.2, 1.8, 2.4]:
				foot = minf(foot, ter.ground_at(row[3].x + n.x * u, row[3].z + n.y * u))
			top.append(row[3])
			nrm.append(n)
			low.append(foot - 0.5)
	for i in rows.size() - 1:
		for k in 3:
			var a: Vector3 = rows[i][k]
			var b: Vector3 = rows[i][k + 1]
			var d: Vector3 = rows[i + 1][k]
			var e: Vector3 = rows[i + 1][k + 1]
			if (b - a).cross(d - a).y > 0.0:       # Vorderseite oben
				_strip.append_array([a, d, b, b, d, e])
			else:
				_strip.append_array([a, b, d, b, e, d])
	_cheeks.append([top, nrm, low])
	# Kollision bis zur Mauerkrone auf Höhe der Fahrbahn: einen Rasterschritt darüber hinaus, sonst fällt sie schon davor ab
	if col.size() != (w + 1) * (w + 1):
		return
	for i in top.size() - 1:
		var a := Vector2(top[i].x, top[i].z) - o
		var b := Vector2(top[i + 1].x, top[i + 1].z) - o
		var n := nrm[i]
		var quad := PackedVector2Array([a + n * 1.2, b + nrm[i + 1] * 1.2, b - nrm[i + 1] * 2.0, a - n * 2.0])
		var bb := Rect2(quad[0], Vector2.ZERO).expand(quad[1]).expand(quad[2]).expand(quad[3]).grow(0.01)
		for z in range(maxi(ceili(bb.position.y), 1), mini(floori(bb.end.y), w - 1) + 1):
			for x in range(maxi(ceili(bb.position.x), 1), mini(floori(bb.end.x), w - 1) + 1):
				if Geometry2D.is_point_in_polygon(Vector2(x, z), quad) or Geometry2D.get_closest_point_to_segment(Vector2(x, z), a, b).distance_to(Vector2(x, z)) < 1.2:
					var y := _level_at(Vector2(x, z) + o, nodes, h, w, o.x, o.y)
					if not is_nan(y):
						col[z * (w + 1) + x] = y


static func _drawn(p: Vector2, h: PackedFloat32Array, w: int, o: Vector2) -> float:
	## Höhe des gezeichneten Geländes: Ecken auf ganzen Metern als Mittel der vier Rasterpunkte, zwei Dreiecke je Feld (Terrain._grid)
	var x := clampi(int(p.x - o.x), 1, w - 2)
	var z := clampi(int(p.y - o.y), 1, w - 2)
	var e := PackedFloat32Array()
	for k in 4:
		var i := (z + k / 2) * w + x + k % 2
		e.append((h[i] + h[i - 1] + h[i - w] + h[i - w - 1]) * 0.25)
	var u := p.x - o.x - x
	var v := p.y - o.y - z
	return e[0] + (e[1] - e[0]) * u + (e[2] - e[0]) * v if u + v <= 1.0 else e[3] + (e[2] - e[3]) * (1.0 - u) + (e[1] - e[3]) * (1.0 - v)


static func _settle(road: Dictionary, low: Dictionary, h: PackedFloat32Array) -> void:
	for i: int in road:
		if absf(h[i] - float(road[i])) < 0.3:
			road[i] = h[i]                     # von den Bordsteinen angepasst oder gewachsener Boden vor dem Deck
	for i: int in low:
		h[i] = low[i]


func build(parent: Node3D, ter: Terrain) -> PackedVector3Array:
	## Netz mit dem Bodenmaterial über dem Deck, Rückgabe sind die Dreiecke für die Kollision
	var ox := ter.center.x - ter.world_size * 0.5
	var oz := ter.center.y - ter.world_size * 0.5
	var v := _patch(_road, ter.heights, ter.grid_w, ox, oz, 0.5)
	v.append_array(_apron(ter.heights, ter.grid_w, ox, oz))
	v.append_array(_strip)
	if v.is_empty():
		return v
	var n := PackedVector3Array()
	var c := PackedColorArray()
	n.resize(v.size())
	c.resize(v.size())
	c.fill(Color(1, 1, 0, 0))              # terrain.gdshader: eigene Höhe, gewöhnlicher Bodenbelag
	for i in v.size():
		n[i] = _normal(v[i], ter.grid_w, ox, oz)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_COLOR] = c
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	Ladetakt.netz(arr)
	m.surface_set_material(0, ter.material)
	var mi := MeshInstance3D.new()
	mi.name = "Kurzdeck"
	mi.mesh = m
	parent.add_child(mi)
	return _patch(_road_c, PackedFloat32Array(), ter.grid_w + 1, ox, oz, 0.0) if not _road_c.is_empty() else v


func _sags(x: int, z: int, h: PackedFloat32Array, w: int) -> bool:
	## Zieht das Bachbett das gezeichnete Gelände zwischen den Rasterpunkten (x, z) und (x + 1, z + 1) nach unten? Dessen Ecken
	## liegen auf ganzen Metern und mitteln je vier Rasterpunkte (Terrain._grid), deshalb wirkt noch die Reihe davor und dahinter
	for v in range(maxi(z - 1, 0), mini(z + 2, w - 1) + 1):
		for u in range(maxi(x - 1, 0), mini(x + 2, w - 1) + 1):
			var i := v * w + u
			if _road.has(i) and float(_road[i]) - h[i] > 0.02:
				return true
	return false


func _apron(h: PackedFloat32Array, w: int, ox: float, oz: float) -> PackedVector3Array:
	## Anschluss vor der Deckkante: Das Gelände sackt dort schon bis zu zwei Meter vor dem Deck zum Bach hin ab, sichtbar fuhr man
	## durch eine Kerbe von bis zu einem Meter. Das Decknetz reicht deshalb bis zum ersten Feld, das kein tiefer Punkt mehr berührt
	var res := PackedVector3Array()
	var seen := {}
	var firm := {}                             # Rasterpunkt -> trägt die Straße (auf dem Deck oder fester Boden)
	for i: int in _low:
		if float(_road.get(i, h[i])) - h[i] <= 0.02:
			continue
		for dz in range(-2, 2):
			for dx in range(-2, 2):
				var x := i % w + dx
				var z := i / w + dz
				var j := z * w + x
				if x < 0 or z < 0 or x > w - 2 or z > w - 2 or seen.has(j):
					continue
				seen[j] = true
				var on := 0
				var out := -1
				var q := PackedVector3Array()
				# im Uhrzeigersinn von oben, damit nach dem Weglassen einer Ecke ein richtig gedrehtes Dreieck bleibt
				for k: int in [j, j + 1, j + w + 1, j + w]:
					var p := Vector2(k % w + 0.5 + ox, k / w + 0.5 + oz)
					if not firm.has(k):
						firm[k] = 2 if _road.has(k) and not is_nan(surface(p.x, p.y, drive.size())) else (1 if not _low.has(k) or _in_lane(p) else 0)
					if firm[k] == 0:
						out = q.size() if out < 0 else 9     # über dem Bach
					on += 1 if firm[k] == 2 else 0
					q.append(Vector3(p.x, float(_road.get(k, h[k])), p.y))
				if on == 4 or out == 9:
					continue                       # ganz auf dem Deck (_patch) oder offene Seite
				if out >= 0:
					q.remove_at(out)
				for k in range(1, q.size() - 1):
					res.append_array([q[0], q[k], q[k + 1]])
	return res


func _in_lane(p: Vector2) -> bool:
	return _lanes.any(func(l: Array) -> bool: return Geometry2D.get_closest_point_to_segment(p, l[0], l[1]).distance_to(p) < l[2])


func _normal(p: Vector3, w: int, ox: float, oz: float) -> Vector3:
	var i := int(p.z - oz) * w + int(p.x - ox)
	if not _road.has(i):
		return Vector3.UP
	var y: float = _road[i]
	return Vector3(float(_road.get(i - 1, y)) - float(_road.get(i + 1, y)), 2.0, float(_road.get(i - w, y)) - float(_road.get(i + w, y))).normalized()


func _patch(road: Dictionary, h: PackedFloat32Array, w: int, ox: float, oz: float, off: float) -> PackedVector3Array:
	## Deckgrundriss an den Rasterzellen zerschnitten, Höhe je Zelle bilinear wie beim Gelände. Mit h entfallen Zellen, in denen
	## das Gelände selbst auf Straßenhöhe liegt
	var res := PackedVector3Array()
	for i in range(0, drive.size() - 2, 3):
		var t := PackedVector2Array()
		for k in 3:
			t.append(Vector2(drive[i + k].x - ox - off, drive[i + k].z - oz - off))
		if absf((t[1] - t[0]).cross(t[2] - t[0])) < 1e-6:
			continue
		# Der letzte halbe Meter vor der Kachelgrenze hat nur auf einer Seite Rasterpunkte, dort gilt wie beim Gelände der äußerste
		var lo := -1 if off > 0.0 else 0
		var hi := w - 1 if off > 0.0 else w - 2
		for z in range(maxi(floori(minf(t[0].y, minf(t[1].y, t[2].y))), lo), mini(floori(maxf(t[0].y, maxf(t[1].y, t[2].y))), hi) + 1):
			for x in range(maxi(floori(minf(t[0].x, minf(t[1].x, t[2].x))), lo), mini(floori(maxf(t[0].x, maxf(t[1].x, t[2].x))), hi) + 1):
				var j := maxi(z, 0) * w + maxi(x, 0)
				var jx := maxi(z, 0) * w + mini(x + 1, w - 1)
				var jz := mini(z + 1, w - 1) * w + maxi(x, 0)
				var jq := mini(z + 1, w - 1) * w + mini(x + 1, w - 1)
				if not (road.has(j) and road.has(jx) and road.has(jz) and road.has(jq)):
					continue
				if not h.is_empty() and absf(road[j] - h[j]) + absf(road[jx] - h[jx]) + absf(road[jz] - h[jz]) + absf(road[jq] - h[jq]) < 0.02 and not _sags(x, z, h, w):
					continue
				var x0 := maxf(x, -off)
				var z0 := maxf(z, -off)
				var x1 := minf(x + 1, w - 1 + off)
				var z1 := minf(z + 1, w - 1 + off)
				var cell := PackedVector2Array([Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)])
				for poly: PackedVector2Array in Geometry2D.intersect_polygons(t, cell):
					var q := PackedVector3Array()
					for p in poly:
						var fx := p.x - x
						var fz := p.y - z
						var y := lerpf(lerpf(road[j], road[jx], fx), lerpf(road[jz], road[jq], fx), fz)
						q.append(Vector3(p.x + ox + off, y, p.y + oz + off))
					for k in range(1, q.size() - 1):
						# Vorderseite oben: im Uhrzeigersinn von oben gesehen
						if (q[k] - q[0]).cross(q[k + 1] - q[0]).y > 0.0:
							res.append_array([q[0], q[k + 1], q[k]])
						else:
							res.append_array([q[0], q[k], q[k + 1]])
	return res
