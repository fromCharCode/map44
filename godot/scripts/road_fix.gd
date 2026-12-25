extends RefCounted
## Berichtigungen an den Straßen der Kartendaten: seitlich versetzte Achsen und falsche Breiten. Angewendet wird direkt nach dem
## Lesen der Kachel (tile.gd), damit Maske, Bordstein, Gehweg, Brücken und Verkehr dieselbe Achse sehen. Die Kartendaten selbst
## bleiben unverändert.
##
## assets/strasse/korrektur/<kachel>.json:  {"v": 1, "wege": [{
##   "id"       Wegnummer (roads.id, graph.edges.wid) oder Liste, wenn der Abschnitt über mehrere Wege geht
##   "von"      Abschnitt auf der alten Achse, [x, z] in Spielkoordinaten. Dort gilt der volle Versatz
##   "bis"
##   "versatz"  Meter nach rechts, von „von“ nach „bis“ gesehen; negativ nach links
##   "auslauf"  [m, m] vor „von“ und hinter „bis“: Der Versatz läuft dort weich auf 0, auch in den nächsten Weg hinein. An Kreuzung
##              und Kachelgrenze ist er 0. Endet die Straße vorher frei, bleibt er bis zum Ende
##   "breite"   neue Gesamtbreite samt Parkstreifen, "pl" und "pr" deren Breite links und rechts in Wegrichtung der Karte. Dürfen
##              fehlen, gelten nur von „von“ bis „bis“. Liegt eines davon höchstens 3 m neben einem Wegende, gilt die Breite bis dorthin
##   "breite_ganz" true = die Breite gilt bis an die Enden der Wege, in denen „von“ und „bis“ liegen
##   "wagen"    zusätzliche geparkte Autos [x, z, Drehung, Kennzahl] wie in den Kartendaten, bezogen auf die neue Lage
##   "wagen_neu" true = die Autos der Kartendaten entfallen auf den Wegen von „von“ bis „bis“, dort gilt nur "wagen"
##   "baeume_bleiben" true = Bäume in einer neuen Parkbucht bleiben zwischen den Autos stehen, statt an den Rand zu rücken
##   "rand"     true = der Versatz bleibt bis an die Kachelgrenze. Nur, wenn der Eintrag der Nachbarkachel dort denselben Versatz und
##              dieselbe Breite hat, sonst passen Fahrbahn und Verkehrsnetz nicht aneinander
##   "schalter" Name einer Umgebungsvariablen. Der Eintrag gilt nur, wenn sie gesetzt ist, und muss in StreetCache.key stehen
##   "grund"    Beleg in einem Satz
## }], "entfallen": [Wegnummern], "gesperrt": [[Wegnummer, x, z]], "wagen_weg": [[x, z]]}
## Entfallende Wege liegen in Wirklichkeit nicht auf dem Boden, etwa auf Parkdecks. Die Kartendaten haben ihre Ebene verloren. Sie
## verschwinden aus Fahrbahn und Verkehrsnetz, die Bodenmaske darunter bleibt: Das Haus verdeckt sie.
## Gesperrt ist die Kante, die einen Knoten bei [x, z] hat: ein Stich, der nur noch vor einem entfallenen Weg endet. Er bleibt als Fahrbahn
## liegen, trägt im Netz aber "zu" und bekommt keinen Verkehr.
## "wagen_weg" nennt einzelne geparkte Autos der Kartendaten, die in der Fahrgasse stehen, etwa im Knick einer Parkreihe.

const DIR := "res://assets/strasse/korrektur/"
const STEP := 2.5              # so dicht stehen die Punkte, wo sich der Versatz ändert
const ALONG := ["manholes", "grates", "parked", "crossings"]                                 # rücken mit der Achse
const ASIDE := ["lamps", "signals", "signal_heads", "props", "tram_poles", "trees"]         # weichen nur aus
const DROP := 6.0              # so weit neben einem entfallenden Weg entfallen auch seine geparkten Autos (Querparker)
const DROP_LAMP := 2.5         # Laternen, Ampeln und Übergänge: höchstens so weit neben seinem Rand
const NEAR := 4.0              # so weit neben der Fahrbahn rücken Gullys, Schachtdeckel, Übergänge und geparkte Autos mit
const FOOT := ["footway", "path", "pedestrian", "cycleway", "steps"]

var _p := PackedVector2Array()         # alte Achse über Abschnitt und Auslauf hinaus
var _s := PackedFloat32Array()         # Weglänge dazu
var _n := PackedVector2Array()         # Richtung nach rechts je Punkt
var _q := PackedVector2Array()         # neue Achse, dicht abgetastet
var _qs := PackedFloat32Array()
var _ways: Array = []                  # Stücke der Kette in Laufrichtung: [Straße, vorwärts, Weglänge am Anfang, am Ende, alte Breite]
var _from := 0.0                       # Abschnitt mit vollem Versatz
var _to := 0.0
var _run := Vector2.ZERO               # Auslauf davor und dahinter, INF = freies Ende
var _off := 0.0
var _width := -1.0
var _wide := Vector2.ZERO              # Abschnitt mit neuer Breite
var _area := Rect2()                    # darin liegen alle Punkte, die sich bewegen können
var _others: Array = []                # Straßen, die liegen bleiben: [Punkte, halbe Breite]
var _old: Array = []                   # Fahrbahnen vorher und nachher: [Punkte, halbe Breite, Brücke]
var _new: Array = []


static func apply(city: Dictionary, tile: String, rect: Rect2) -> void:
	## Straßen, Verkehrsnetz und abhängige Punkte berichtigen; "_fix" merkt sich die Änderung für die Bodenmaske
	var fn := DIR + tile + ".json"
	if not FileAccess.file_exists(fn):
		return
	var js = JSON.parse_string(FileAccess.get_file_as_string(fn))
	if not js is Dictionary or int(js.get("v", 0)) != 1:
		push_warning("Straßenkorrektur %s: Format unbekannt" % tile)
		return
	_drop(city, js.get("entfallen", []))
	_close(city.get("graph", {}), js.get("gesperrt", []), tile)
	_tow(city, js.get("wagen_weg", []), tile)
	var res: Array = []
	var roads: Array = city["roads"]
	var edges: Array = city.get("graph", {}).get("edges", [])
	var road_box := _boxes(roads)
	var edge_box := _boxes(edges)
	var near := _sort_points(city)
	for e: Dictionary in js["wege"]:
		if e.has("schalter") and OS.get_environment(e["schalter"]) == "":
			continue
		var f = new()
		var err := ""
		var some: Array = []
		var box := Rect2()
		# Alle Straßen der Kachel braucht nur eine Kette, die über den Umkreis hinausläuft
		for wide: float in [400.0, 1e5]:
			f = new()
			box = Rect2(Vector2(e["von"][0], e["von"][1]), Vector2.ZERO).expand(Vector2(e["bis"][0], e["bis"][1])).grow(wide)
			some = []
			for i in roads.size():
				if box.intersects(road_box[i]):
					some.append(roads[i])
			err = f._chain(some, e, rect)
			if f._inside(box):
				break
		if err != "":
			push_warning("Straßenkorrektur %s, %s: %s" % [tile, _name(e), err])
			continue
		f._collect_others(some)
		f._move_points(near, e)
		var few := PackedInt32Array()
		for i in edges.size():
			if box.intersects(edge_box[i]):
				few.append(i)
		f._move_graph(city.get("graph", {}), few, e)
		var n := roads.size()
		f._move_roads(roads, some, e)
		road_box.append_array(_boxes(roads.slice(n)))
		if e.has("wagen") and city.has("parked"):
			for q: Array in e["wagen"]:
				city["parked"].append(q)
				_sort_in(near["parked"], q)
		res.append(f)
	for key in ALONG:
		if city.has(key):
			city[key] = (city[key] as Array).filter(func(q: Array) -> bool: return not q.is_empty())
	city["_fix"] = res


static func _boxes(list: Array) -> Array[Rect2]:
	## Umriss je Straße oder Kante. Der Zuschlag deckt ab, was mehrere Berichtigungen zusammen verschieben
	var res: Array[Rect2] = []
	for r: Dictionary in list:
		var pts: Array = r["pts"]
		var bb := Rect2(pts[0][0], pts[0][1], 0.0, 0.0)
		for q: Array in pts:
			bb = bb.expand(Vector2(q[0], q[1]))
		res.append(bb.grow(15.0))
	return res


static func _sort_in(cells: Dictionary, q: Array) -> void:
	var c := Vector2i(int(q[0]) >> 6, int(q[1]) >> 6)
	if not cells.has(c):
		cells[c] = []
	cells[c].append(q)


static func _sort_points(city: Dictionary) -> Dictionary:
	## Punkte nach Feldern von 64 m, einmal für alle Berichtigungen der Kachel. Allein die Bäume sind mehr als 10.000
	var res := {}
	for key in ALONG + ASIDE:
		res[key] = {}
		for q in city.get(key, []):
			if q is Array and q.size() >= 2 and (q[0] is float or q[0] is int):
				_sort_in(res[key], q)
	res["stops"] = {}
	for v in (city.get("stops", {}) as Dictionary).values():
		if v is Array:
			for q in v:
				if q is Array and q.size() >= 2 and (q[0] is float or q[0] is int):
					_sort_in(res["stops"], q)
	return res


func _inside(box: Rect2) -> bool:
	## Liegt die ganze Kette im betrachteten Ausschnitt? Sonst könnten an ihren Enden Straßen fehlen
	if _p.is_empty():
		return false
	for x in _p:
		if not box.has_point(x):
			return false
	return true


func _around(cells: Dictionary) -> Array:
	## Punkte in den Feldern um die Berichtigung
	var res: Array = []
	var a := Vector2i(((_area.position - Vector2.ONE * 15.0) / 64.0).floor())
	var b := Vector2i(((_area.end + Vector2.ONE * 15.0) / 64.0).floor())
	for z in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			res.append_array(cells.get(Vector2i(x, z), []))
	return res


static func _drop(city: Dictionary, list: Array) -> void:
	if list.is_empty():
		return
	var ids := {}
	for i in list:
		ids[int(i)] = true
	var gone: Array = []
	var stay: Array = []
	for r: Dictionary in city["roads"]:
		(gone if ids.has(int(r["id"])) else stay).append(r)
	city["roads"] = stay
	# Die Zufahrten der Knoten nennen ihre Kante über deren Platz in der Liste
	var graph: Dictionary = city.get("graph", {})
	var at := {}
	var edges: Array = []
	var all: Array = graph.get("edges", [])
	for i in all.size():
		if not ids.has(int(all[i].get("wid", -1))):
			at[i] = edges.size()
			edges.append(all[i])
	if edges.size() < all.size():
		graph["edges"] = edges
		for nd: Dictionary in graph.get("nodes", []):
			if nd.has("app"):
				nd["app"] = (nd["app"] as Array).filter(func(a: Array) -> bool: return at.has(int(a[0])))
				for a: Array in nd["app"]:
					a[0] = at[int(a[0])]
	# Geparkte Autos, Schachtdeckel und Gullys gehen mit, wenn keine bleibende Straße näher liegt
	var bands := func(roads: Array) -> Array:
		return roads.map(func(r: Dictionary) -> Array:
			var p := _flat(r["pts"])
			var bb := Rect2(p[0], Vector2.ZERO)
			for x in p:
				bb = bb.expand(x)
			return [p, float(r["width"]) * 0.5, bb.grow(float(r["width"]) * 0.5 + DROP)])
	var weg: Array = bands.call(gone)
	var da: Array = bands.call(stay)
	var near := func(list2: Array, x: Vector2) -> float:
		var d := DROP
		for q: Array in list2:
			if (q[2] as Rect2).has_point(x):
				d = minf(d, _dist(q[0], x) - float(q[1]))
		return d
	for key in ["manholes", "grates", "parked"]:
		if city.has(key):
			city[key] = (city[key] as Array).filter(func(q: Array) -> bool:
				var x := Vector2(q[0], q[1])
				var d: float = near.call(weg, x)
				return d >= DROP or d >= float(near.call(da, x)))      # die vielen bleibenden Straßen nur dort prüfen
	# Laternen, Ampeln und Übergänge nur unmittelbar am entfallenden Weg: Die Beleuchtung vor dem Haus gehört zur Straße draußen
	for key in ["lamps", "signals", "signal_heads", "crossings"]:
		if city.has(key):
			city[key] = (city[key] as Array).filter(func(q: Array) -> bool:
				var x := Vector2(q[0], q[1])
				var d: float = near.call(weg, x)
				return d >= DROP_LAMP or d >= float(near.call(da, x)))


static func _close(graph: Dictionary, list: Array, tile: String) -> void:
	for q: Array in list:
		var found := false
		for e: Dictionary in graph.get("edges", []):
			if int(e.get("wid", -1)) != int(q[0]):
				continue
			for n in [e["a"], e["b"]]:
				var pos: Array = graph["nodes"][int(n)]["pos"]
				if Vector2(pos[0], pos[2]).distance_to(Vector2(q[1], q[2])) < 0.2:
					e["zu"] = true
					found = true
		if not found:
			push_warning("Straßenkorrektur %s: gesperrte Kante an Weg %d nicht gefunden" % [tile, int(q[0])])


static func _tow(city: Dictionary, list: Array, tile: String) -> void:
	for q: Array in list:
		var at := Vector2(q[0], q[1])
		var n: int = city["parked"].size()
		city["parked"] = (city["parked"] as Array).filter(func(c: Array) -> bool: return Vector2(c[0], c[1]).distance_to(at) > 0.1)
		if city["parked"].size() == n:
			push_warning("Straßenkorrektur %s: kein geparktes Auto bei %s" % [tile, at])


static func _name(e: Dictionary) -> String:
	return "Weg " + ", ".join((e["id"] if e["id"] is Array else [e["id"]]).map(func(i) -> String: return str(int(i))))


static func _key(x: float, z: float) -> Vector2i:
	return Vector2i(roundi(x * 20.0), roundi(z * 20.0))


# ---- Kette der Wege über den Abschnitt und die Ausläufe -------------------------------------------------------------------------

func _chain(roads: Array, e: Dictionary, rect: Rect2) -> String:
	var ids := {}
	for i in (e["id"] if e["id"] is Array else [e["id"]]):
		ids[int(i)] = true
	var a := Vector2(e["von"][0], e["von"][1])
	var b := Vector2(e["bis"][0], e["bis"][1])
	var first: Dictionary = {}
	var best := 1.5
	for r: Dictionary in roads:
		if ids.has(int(r["id"])):
			var d := _dist(_flat(r["pts"]), a) + 0.001 * _dist(_flat(r["pts"]), b)
			if d < best:
				best = d
				first = r
	if first.is_empty():
		return "„von“ liegt mehr als 1,5 m neben jedem Weg dieser Nummer"
	# Anschlüsse: Straßenende -> [Straße, liegt am Ende]; Fußwege zählen nicht als Kreuzung
	var ends := {}
	var inner := {}
	for r: Dictionary in roads:
		if String(r["cls"]) in FOOT and not ids.has(int(r["id"])):
			continue
		var n: int = r["pts"].size()
		for i in n:
			var k := _key(r["pts"][i][0], r["pts"][i][1])
			if i == 0 or i == n - 1:
				if not ends.has(k):
					ends[k] = []
				ends[k].append([r, i > 0])
			else:
				inner[k] = true
	var run: Array = e.get("auslauf", [18.0, 18.0])
	var need := maxf(float(run[0]), float(run[1])) + a.distance_to(b) * 1.5 + 10.0
	var list: Array = [[first, true]]
	var free := [true, true]                     # Ende ohne Anschluss und nicht an der Kachelgrenze
	for side in 2:
		var got := 0.0
		while true:
			var w: Array = list[0] if side == 0 else list[-1]
			var pts: Array = w[0]["pts"]
			var tip: Array = pts[-1] if (side == 1) == bool(w[1]) else pts[0]
			var k := _key(tip[0], tip[1])
			var next: Array = ends[k].filter(func(o: Array) -> bool: return not is_same(o[0], w[0]))
			var mine: Array = next.filter(func(o: Array) -> bool: return ids.has(int(o[0]["id"])))
			if next.is_empty() and not inner.has(k):
				free[side] = e.get("rand", false) or rect.grow(-1.0).has_point(Vector2(tip[0], tip[1]))
				break
			free[side] = false
			if got > need or (mine.is_empty() and (next.size() > 1 or inner.has(k))):
				break
			var o: Array = mine[0] if not mine.is_empty() else next[0]
			if list.any(func(q: Array) -> bool: return is_same(q[0], o[0])):
				break                                # Ring
			got += _length(_flat(o[0]["pts"]))
			if side == 0:
				list.push_front([o[0], o[1]])        # berührt mit seinem Ende: läuft vorwärts auf die Kette zu
			else:
				list.append([o[0], not o[1]])
	_join(list)
	var sa := _project(a)
	var sb := _project(b)
	if sa.y > 1.5 or sb.y > 1.5:
		return "„von“ oder „bis“ liegt mehr als 1,5 m neben der Achse"
	if sa.x > sb.x:
		list.reverse()
		for w: Array in list:
			w[1] = not w[1]
		free.reverse()
		_join(list)
		sa = _project(a)
		sb = _project(b)
	_from = sa.x
	_to = sb.x
	var room := Vector2(_from, _s[-1] - _to)
	for k in 2:
		_run[k] = float(run[k]) if room[k] >= float(run[k]) else (INF if free[k] else room[k])
		if _run[k] < 6.0 and absf(float(e.get("versatz", 0.0))) > 0.3:
			push_warning("Straßenkorrektur, %s: nur %.1f m Auslauf bis zur Kreuzung" % [_name(e), _run[k]])
	_off = float(e.get("versatz", 0.0))
	_width = float(e.get("breite", -1.0))
	_wide = Vector2(_from, _to)
	if e.get("breite_ganz", false):
		_wide = Vector2(_way_at(_from)[2], _way_at(_to)[3])
	var mid := (_from + _to) * 0.5               # Kurze Wege, etwa auf Brücken: Beide Enden liegen dort nahe an „von“
	for w: Array in _ways:
		for v: float in [w[2], w[3]]:            # keine kurzen Stummel in alter Breite stehen lassen
			if absf(v - _from) < 3.0 and v < mid:
				_wide.x = v
			elif absf(v - _to) < 3.0 and v > mid:
				_wide.y = v
	var s := maxf(_from - _run.x, 0.0)
	var stop := minf(_to + _run.y, _s[-1])
	var at := PackedFloat32Array([s, _from, _to, stop])
	for v in _s:
		if v > s and v < stop:
			at.append(v)
	while s < stop:
		s += STEP
		at.append(minf(s, stop))
	at.sort()
	for v in at:
		if _qs.is_empty() or v - _qs[-1] > 0.05:
			_qs.append(v)
			_q.append(_at(v) + shift(v))
	for w: Array in _ways:
		var lo := maxf(w[2], _qs[0])
		var hi := minf(w[3], _qs[-1])
		var hw := float(w[4]) * 0.5
		var br := bool(w[0].get("bridge", false))
		if hi - lo > 0.05:
			_old.append([_piece(lo, hi, false), hw, br])
			var marks := [lo, clampf(_wide.x, lo, hi), clampf(_wide.y, lo, hi), hi]
			for k in 3:
				if float(marks[k + 1]) - float(marks[k]) > 0.05:
					_new.append([_piece(marks[k], marks[k + 1], true), _width * 0.5 if k == 1 and _width > 0.0 else hw, br])
		# was der Kette vor und hinter der Korrektur bleibt
		for m: Array in [[w[2], minf(w[3], _qs[0])], [maxf(w[2], _qs[-1]), w[3]]]:
			if float(m[1]) - float(m[0]) > 0.05 and not br:
				_others.append([_piece(m[0], m[1], false), hw])
	return ""


func _piece(lo: float, hi: float, moved: bool) -> PackedVector2Array:
	var res := PackedVector2Array()
	for s: float in [lo] + Array(_qs if moved else _s).filter(func(v: float) -> bool: return v > lo + 0.02 and v < hi - 0.02) + [hi]:
		res.append(_at(s) + (shift(s) if moved else Vector2.ZERO))
	return res


func _join(list: Array) -> void:
	_p.clear()
	_s.clear()
	_n.clear()
	_ways.clear()
	for w: Array in list:
		var pts := _flat(w[0]["pts"])
		if not w[1]:
			pts.reverse()
		var s0 := 0.0 if _s.is_empty() else _s[-1]
		for q in pts:
			if _p.is_empty() or _p[-1].distance_to(q) > 0.02:
				_s.append(0.0 if _p.is_empty() else _s[-1] + _p[-1].distance_to(q))
				_p.append(q)
		_ways.append([w[0], w[1], s0, _s[-1], float(w[0]["width"])])
	for i in _p.size():
		var t := (_p[mini(i + 1, _p.size() - 1)] - _p[i]).normalized() + (_p[i] - _p[maxi(i - 1, 0)]).normalized()
		_n.append(Vector2(-t.y, t.x).normalized())


static func _flat(pts: Array) -> PackedVector2Array:
	var res := PackedVector2Array()
	for q: Array in pts:
		res.append(Vector2(q[0], q[1]))
	return res


static func _length(p: PackedVector2Array) -> float:
	var l := 0.0
	for i in p.size() - 1:
		l += p[i].distance_to(p[i + 1])
	return l


static func _dist(p: PackedVector2Array, x: Vector2) -> float:
	var d := INF
	for i in p.size() - 1:
		d = minf(d, Geometry2D.get_closest_point_to_segment(x, p[i], p[i + 1]).distance_to(x))
	return d


func _project(x: Vector2) -> Vector2:
	## Weglänge des nächsten Punkts auf der alten Achse und Abstand dazu
	var res := Vector2(0.0, INF)
	for i in _p.size() - 1:
		var c := Geometry2D.get_closest_point_to_segment(x, _p[i], _p[i + 1])
		var d := c.distance_to(x)
		if d < res.y:
			res = Vector2(_s[i] + _p[i].distance_to(c), d)
	return res


func _seg(s: float) -> int:
	return clampi(_s.bsearch(s, false) - 1, 0, _s.size() - 2)


func _at(s: float) -> Vector2:
	var i := _seg(s)
	return _p[i].lerp(_p[i + 1], clampf((s - _s[i]) / (_s[i + 1] - _s[i]), 0.0, 1.0))


func _right(s: float) -> Vector2:
	var i := _seg(s)
	return _n[i].lerp(_n[i + 1], clampf((s - _s[i]) / (_s[i + 1] - _s[i]), 0.0, 1.0)).normalized()


func _part(s: float) -> float:
	## Anteil des Versatzes an dieser Stelle
	if s < _from:
		return 1.0 if is_inf(_run.x) else (smoothstep(0.0, 1.0, 1.0 - (_from - s) / _run.x) if _run.x > 0.01 else 0.0)
	if s > _to:
		return 1.0 if is_inf(_run.y) else (smoothstep(0.0, 1.0, 1.0 - (s - _to) / _run.y) if _run.y > 0.01 else 0.0)
	return 1.0


func shift(s: float) -> Vector2:
	return _right(s) * _off * _part(s)


func _touched(s: float) -> bool:
	return s > _from - _run.x - 0.01 and s < _to + _run.y + 0.01


func _way_at(s: float) -> Array:
	for w: Array in _ways:
		if s <= float(w[3]):
			return w
	return _ways[-1]


# ---- Anwenden -------------------------------------------------------------------------------------------------------------------

func _bend(pts: Array, h: int) -> Array:
	## Punkte eines Stücks der Kette verschieben und dort verdichten, wo der Versatz wirkt; h = Stelle der Höhe im Punkt
	var res: Array = []
	for i in pts.size():
		var a: Array = pts[i]
		var sa := _project(Vector2(a[0], a[1])).x
		var o := shift(sa)
		var c := a.duplicate()
		c[0] = snappedf(float(a[0]) + o.x, 0.01)
		c[1] = snappedf(float(a[1]) + o.y, 0.01)
		res.append(c)
		if i == pts.size() - 1:
			break
		var b: Array = pts[i + 1]
		var sb := _project(Vector2(b[0], b[1])).x
		var k := int(ceil(absf(sb - sa) / STEP)) if maxf(sa, sb) > _from - _run.x and minf(sa, sb) < _to + _run.y and _off != 0.0 else 1
		for j in range(1, k):
			var s := lerpf(sa, sb, float(j) / k)
			var p := _at(s) + shift(s)
			c = a.duplicate()
			c[0] = snappedf(p.x, 0.01)
			c[1] = snappedf(p.y, 0.01)
			c[h] = snappedf(lerpf(a[h], b[h], float(j) / k), 0.01)
			res.append(c)
	return res


func _moved() -> Dictionary:
	## alte Punkte der Kette -> Verschiebung, für einmündende Wege und Knoten
	var res := {}
	for i in _p.size():
		var o := shift(_s[i])
		if o.length() > 0.005:
			res[_key(_p[i].x, _p[i].y)] = o
	return res


func _nudge(pts: Array, moved: Dictionary) -> void:
	for q: Array in pts:
		var o: Vector2 = moved.get(_key(q[0], q[1]), Vector2.ZERO)
		if o != Vector2.ZERO:
			q[0] = snappedf(float(q[0]) + o.x, 0.01)
			q[1] = snappedf(float(q[1]) + o.y, 0.01)


func _set_width(r: Dictionary, e: Dictionary) -> void:
	for k: Array in [["breite", "width"], ["pl", "pl"], ["pr", "pr"]]:
		if e.has(k[0]):
			r[k[1]] = float(e[k[0]])


func _move_roads(roads: Array, near: Array, e: Dictionary) -> void:
	var moved := _moved()
	for r: Dictionary in near:
		if not _ways.any(func(w: Array) -> bool: return is_same(w[0], r)):
			_nudge(r["pts"], moved)
	for w: Array in _ways:
		var r: Dictionary = w[0]
		var lo := maxf(w[2], _wide.x)
		var hi := minf(w[3], _wide.y)
		var old: Array = r["pts"]
		if _width > 0.0 and hi - lo > 0.5:
			# gilt die neue Breite nur für einen Teil, wird der Weg dort geteilt
			var cuts: Array = []
			if lo - float(w[2]) > 0.5:
				cuts.append(lo)
			if float(w[3]) - hi > 0.5:
				cuts.append(hi)
			if not w[1]:
				cuts.reverse()
			for c: float in cuts:
				var parts := _split(old, c)
				var piece := r.duplicate()
				piece["pts"] = _bend(parts[0], 2)
				var mid := (_project(Vector2(parts[0][0][0], parts[0][0][1])).x + c) * 0.5
				if mid > _wide.x and mid < _wide.y:
					_set_width(piece, e)
				roads.append(piece)
				old = parts[1]
			var m := (_project(Vector2(old[0][0], old[0][1])).x + _project(Vector2(old[-1][0], old[-1][1])).x) * 0.5
			if m > _wide.x and m < _wide.y:
				_set_width(r, e)
		r["pts"] = _bend(old, 2)


func _split(pts: Array, s: float) -> Array:
	var c := _at(s)
	for i in pts.size() - 1:
		var a := _project(Vector2(pts[i][0], pts[i][1])).x
		var b := _project(Vector2(pts[i + 1][0], pts[i + 1][1])).x
		if (a - s) * (b - s) <= 0.0:
			var q: Array = [snappedf(c.x, 0.01), snappedf(c.y, 0.01), lerpf(pts[i][2], pts[i + 1][2], absf(s - a) / maxf(absf(b - a), 0.01))]
			return [pts.slice(0, i + 1) + [q], [q.duplicate()] + pts.slice(i + 1)]
	return [pts, pts.slice(-2)]


static func _heading(pts: Array, at_end: bool) -> float:
	## Richtung, in der ein Auto am Ende der Kante ankommt, über 5 m gemittelt
	var p := _flat(pts)
	if not at_end:
		p.reverse()
	var tip := p[-1]
	for i in range(p.size() - 2, -1, -1):
		if p[i].distance_to(tip) > 5.0 or i == 0:
			return (tip - p[i]).angle()
	return 0.0


func _move_graph(graph: Dictionary, few: PackedInt32Array, e: Dictionary) -> void:
	var moved := _moved()
	var ids := {}
	for w: Array in _ways:
		ids[int(w[0]["id"])] = true
	var turn := {}                               # Kante -> Drehung am Anfang und am Ende
	var edges: Array = graph.get("edges", [])
	var ends := {}
	for ei in few:
		var g: Dictionary = edges[ei]
		ends[int(g["a"])] = true
		ends[int(g["b"])] = true
		var pts: Array = g["pts"]
		var on := ids.has(int(g.get("wid", -1))) and pts.all(func(q: Array) -> bool: return _project(Vector2(q[0], q[1])).y < 0.1)
		if not on and not moved.has(_key(pts[0][0], pts[0][1])) and not moved.has(_key(pts[-1][0], pts[-1][1])):
			continue
		var before := Vector2(_heading(pts, false), _heading(pts, true))
		if on:
			var s := (_project(Vector2(pts[0][0], pts[0][1])).x + _project(Vector2(pts[-1][0], pts[-1][1])).x) * 0.5
			if _width > 0.0 and s > _wide.x and s < _wide.y:
				_set_width(g, e)
			g["pts"] = _bend(pts, 2)
		else:
			_nudge(pts, moved)
		g["len"] = snappedf(_length(_flat(g["pts"])), 0.1)
		turn[ei] = Vector2(_heading(g["pts"], false), _heading(g["pts"], true)) - before
	for ni: int in ends:
		var nd: Dictionary = graph["nodes"][ni]
		var o: Vector2 = moved.get(_key(nd["pos"][0], nd["pos"][2]), Vector2.ZERO)
		nd["pos"][0] = float(nd["pos"][0]) + o.x
		nd["pos"][2] = float(nd["pos"][2]) + o.y
		for a: Array in nd.get("app", []):
			if turn.has(int(a[0])):
				a[2] = snappedf(wrapf(float(a[2]) + float(turn[int(a[0])][1 if int(a[1]) > 0 else 0]), -PI, PI), 0.001)


func _move_points(near: Dictionary, e: Dictionary) -> void:
	## Gullys, Schachtdeckel, Autos und Übergänge gehören zur Achse und rücken mit. Laternen, Bäume, Schilder und Haltestellen sind
	## eigenständig vermessen und weichen nur, wenn sie sonst auf der Fahrbahn stünden
	_area = _box()
	for key in ALONG:
		for q: Array in _around(near[key]):
			if not q.is_empty() and not _along(q, e, key == "parked"):
				q.clear()                                # entfällt, apply() räumt die leeren Einträge am Ende weg
	for key in ASIDE + ["stops"]:
		if key == "trees" and e.get("baeume_bleiben", false):
			continue
		for q: Array in _around(near[key]):
			_aside(q)


func _along(q: Array, e: Dictionary, car: bool) -> bool:
	var x := Vector2(q[0], q[1])
	if not _area.has_point(x):
		return true
	var at := _project(x)
	var w := _way_at(at.x)
	var hw := float(w[4]) * 0.5
	if car and e.get("wagen_neu", false) and at.y < hw + NEAR and at.x > float(_way_at(_from)[2]) and at.x < float(_way_at(_to)[3]):
		return false
	if at.y > hw + NEAR or not _touched(at.x) or _at(at.x).distance_to(x) > at.y + 0.01:
		return true
	var rt := _right(at.x)
	var lat := (x - _at(at.x)).dot(rt)
	var o := shift(at.x)
	if _width > 0.0 and at.x > _wide.x and at.x < _wide.y:
		var side := "pr" if (lat > 0.0) == bool(w[1]) else "pl"
		var strip := float(w[0].get(side, 0.0))
		if car and strip > 0.5 and float(e.get(side, strip)) < 0.5 and absf(lat) > hw - strip:
			return false                             # Parkstreifen entfällt
		if absf(lat) > hw - (maxf(strip, 1.0) if car else 1.0):
			o += rt * signf(lat) * (_width * 0.5 - hw)       # am Fahrbahnrand und im Parkstreifen
	q[0] = snappedf(x.x + o.x, 0.01)
	q[1] = snappedf(x.y + o.y, 0.01)
	return true


func _aside(q: Array) -> void:
	var x := Vector2(q[0], q[1])
	if not _area.has_point(x):
		return
	var at := _project(x)
	if not _touched(at.x):
		return
	var hw := (_width if _width > 0.0 and at.x > _wide.x and at.x < _wide.y else float(_way_at(at.x)[4])) * 0.5
	if at.y < float(_way_at(at.x)[4]) * 0.5:
		return                                       # stand schon auf der Fahrbahn: Insel oder Mittelstreifen
	var axis := _at(at.x) + shift(at.x)
	var rt := _right(at.x)
	var lat := (x - axis).dot(rt)
	if absf(lat) < hw + 0.3:
		var side := signf((x - _at(at.x)).dot(rt))
		x += rt * (side * (hw + 0.5) - lat)
		q[0] = snappedf(x.x, 0.01)
		q[1] = snappedf(x.y, 0.01)


# ---- Bodenmaske -----------------------------------------------------------------------------------------------------------------

func _collect_others(roads: Array) -> void:
	var box := Rect2(_at(_from), Vector2.ZERO)
	for x in _q:
		box = box.expand(x)
	box = box.grow(30.0)
	for r: Dictionary in roads:
		if bool(r.get("bridge", false)) or _ways.any(func(w: Array) -> bool: return is_same(w[0], r)):
			continue
		var p := _flat(r["pts"])
		var bb := Rect2(p[0], Vector2.ZERO)
		for x in p:
			bb = bb.expand(x)
		if box.intersects(bb):
			_others.append([p, float(r["width"]) * 0.5])


func _box() -> Rect2:
	## Umriss von alter und neuer Fahrbahn; mehr als NEAR daneben ändert sich nichts
	var res := Rect2(_q[0], Vector2.ZERO)
	for x in _q:
		res = res.expand(x)
	for i in _p.size():
		if _touched(_s[i]):
			res = res.expand(_p[i])
	return res.grow(_reach() + NEAR)


func _reach() -> float:
	var hw := _width
	for w: Array in _ways:
		hw = maxf(hw, w[4])
	return hw * 0.5 + 1.5


static func _slim(p: PackedVector2Array) -> PackedVector2Array:
	## Punkte weglassen, die auf der Geraden zwischen ihren Nachbarn liegen (1 cm): Die Achse ist alle 2,5 m abgetastet, meist läuft sie gerade
	var res := PackedVector2Array([p[0]])
	for i in range(1, p.size() - 1):
		if Geometry2D.get_closest_point_to_segment(p[i], res[-1], p[i + 1]).distance_to(p[i]) > 0.01 or res[-1].distance_to(p[i]) > 40.0:
			res.append(p[i])
	res.append(p[-1])
	return res


static func _marked(grid: PackedByteArray, bits: int) -> PackedInt32Array:
	## Plätze mit einem der Kennzeichen. Das Feld ist fast leer, acht Bildpunkte werden auf einmal verworfen
	var res := PackedInt32Array()
	var full := grid.size() & ~7
	for i in range(0, full, 8):
		if grid.decode_u64(i) & bits:
			for j in range(i, i + 8):
				if grid[j] & bits:
					res.append(j)
	for j in range(full, grid.size()):
		if grid[j] & bits:
			res.append(j)
	return res


static func _cover(grid: PackedByteArray, box: Rect2i, o: Vector2, f: float, bands: Array, more: float, bit: int, bit_bridge: int) -> void:
	## Kennzeichnet alle Bildpunkte, deren Mitte höchstens halbe Breite + more neben einer der Linien liegt. Ein Stück mit runden Enden ist
	## konvex und deckt je Bildzeile genau einen Abschnitt. So bleibt die Rechenzeit bei der Fläche der Straße; der Abstand jedes Punkts
	## zu jedem Stück kostete bei 30 Berichtigungen in einer Kachel mehrere Sekunden
	var w := box.size.x
	for q: Array in bands:
		var r := float(q[1]) + more
		var set_bit := bit_bridge if q.size() > 2 and q[2] else bit
		var p := _slim(q[0])
		for i in p.size() - 1:
			var a := p[i]
			var b := p[i + 1]
			if a.y > b.y:
				a = p[i + 1]
				b = p[i]
			if a.y - r > (box.end.y / f + o.y) or b.y + r < (box.position.y / f + o.y):
				continue
			var d := b - a
			var n := Vector2(-d.y, d.x).normalized() * r
			var c0 := a + n
			var c1 := b + n
			var c2 := b - n
			var c3 := a - n
			for z in range(maxi(ceili((a.y - r - o.y) * f - 0.5), box.position.y), mini(floori((b.y + r - o.y) * f - 0.5), box.end.y - 1) + 1):
				var y := (z + 0.5) / f + o.y
				var lo := INF
				var hi := -INF
				var h := r * r - (y - a.y) * (y - a.y)
				if h >= 0.0:
					h = sqrt(h)
					lo = a.x - h
					hi = a.x + h
				h = r * r - (y - b.y) * (y - b.y)
				if h >= 0.0:
					h = sqrt(h)
					lo = minf(lo, b.x - h)
					hi = maxf(hi, b.x + h)
				var u := c0
				for v: Vector2 in [c1, c2, c3, c0]:
					if (u.y <= y) != (v.y <= y):
						var x := u.x + (v.x - u.x) * (y - u.y) / (v.y - u.y)
						lo = minf(lo, x)
						hi = maxf(hi, x)
					u = v
				var k := (z - box.position.y) * w - box.position.x
				for x in range(maxi(ceili((lo - o.x) * f - 0.5), box.position.x), mini(floori((hi - o.x) * f - 0.5), box.end.x - 1) + 1):
					grid[k + x] |= set_bit


func _cells(o: Vector2, f: float, size: Vector2i) -> Rect2i:
	## Bildausschnitt um alte und neue Fahrbahn, mit Platz für den Belag daneben
	var r := _box()
	var a := Vector2i(((r.position - o) * f).floor()) - Vector2i.ONE * 4
	var b := Vector2i(((r.end - o) * f).ceil()) + Vector2i.ONE * 4
	return Rect2i(a, b - a).intersection(Rect2i(Vector2i.ZERO, size))


static func _frame(bands: Array, more: float, o: Vector2, f: float, size: Vector2i) -> Rect2i:
	## Bildausschnitt um alle Linien samt halber Breite und Zuschlag; ohne Linien leer
	var r := Rect2()
	for q: Array in bands:
		for x: Vector2 in q[0]:
			var one := Rect2(x, Vector2.ZERO).grow(float(q[1]) + more)
			r = r.merge(one) if r.has_area() else one
	if not r.has_area():
		return Rect2i()
	var a := Vector2i(((r.position - o) * f).floor())
	var b := Vector2i(((r.end - o) * f).ceil())
	return Rect2i(a, b - a).intersection(Rect2i(Vector2i.ZERO, size))


static func paint(ter: Terrain, fixes: Array, mask: Image) -> void:
	for f in fixes:
		f._paint(mask, ter.center - Vector2.ONE * ter.world_size * 0.5, mask.get_width() / ter.world_size)
	if not fixes.is_empty() and mask.has_mipmaps():
		mask.generate_mipmaps()


func _paint(mask: Image, o: Vector2, f: float) -> void:
	## Fahrbahn an die neue Stelle zeichnen. Was frei wird, bekommt den Belag, der dort am Fahrbahnrand lag
	var last := Vector2i(mask.get_width() - 1, mask.get_height() - 1)
	var box := _cells(o, f, mask.get_size())
	if box.size.x < 1 or box.size.y < 1:
		return
	var src := mask.get_region(box)
	var grid := PackedByteArray()
	grid.resize(box.size.x * box.size.y)
	_cover(grid, box, o, f, _new, 0.0, 1, 2)             # 1 neue Fahrbahn, 2 neue Fahrbahn auf einer Brücke, die steht nicht in der Bodenmaske
	_cover(grid, box, o, f, _old, 0.6, 4, 4)             # 4 alte Fahrbahn mit ihren Randpixeln, 8 ohne
	_cover(grid, box, o, f, _old, 0.0, 8, 8)
	_cover(grid, box, o, f, _others, 0.2, 16, 16)        # 16 Straßen, die liegen bleiben
	var freed: Array[Vector2i] = []
	var w := box.size.x
	for at in _marked(grid, 0x0707070707070707):
		var x := at % w + box.position.x
		var z := at / w + box.position.y
		var g := grid[at]
		var m := src.get_pixel(x - box.position.x, z - box.position.y)
		var road := m.r > 0.5
		if g & 3:
			if g & 1 and not road:
				mask.set_pixel(x, z, Color(1.0, 0.0, 0.0, m.a))
			continue
		# Frei wird, was auf der alten Fahrbahn lag. Die Randpixel daneben gehen mit, sonst bleibt eine gepunktete Linie stehen
		if g & 16 or (not road and (m.g + m.b < 0.5 or g & 8)):
			continue
		var p := (Vector2(x, z) + Vector2(0.5, 0.5)) / f + o
		var was := _project(p)
		if not road and (was.x < 0.01 or was.x > _s[-1] - 0.01):
			continue
		var hw := float(_way_at(was.x)[4]) * 0.5
		var side := signf((p - _at(was.x)).dot(_right(was.x)))
		var e := (_at(was.x) + _right(was.x) * side * (hw + 1.1) - o) * f
		var c := src.get_pixelv((Vector2i(e) - box.position).clamp(Vector2i.ZERO, box.size - Vector2i.ONE))
		mask.set_pixel(x, z, Color(0.0, c.g, c.b, m.a) if c.r < 0.5 else Color(0.0, 1.0, 0.0, m.a))
		freed.append(Vector2i(x, z))
	# Vom Belag neben der alten Kante bleiben sonst einzelne Punkte im Gras stehen
	for q in freed:
		for i in 9:
			var n := (q + Vector2i(i % 3 - 1, i / 3 - 1)).clamp(Vector2i.ONE, last - Vector2i.ONE)
			var m := mask.get_pixelv(n)
			if m.r > 0.5 or m.g + m.b < 0.5:
				continue
			var near := 0
			for j in 9:
				var c := mask.get_pixelv(n + Vector2i(j % 3 - 1, j / 3 - 1))
				near += int(c.r + c.g + c.b > 0.5)
			if near < 3:                                 # er selbst und höchstens ein Nachbar
				mask.set_pixelv(n, Color(0.0, 0.0, 0.0, m.a))


static func free_paths(ter: Terrain, fixes: Array, img: Image) -> void:
	## Die Kantenrampe der Wege (tools/wegraender.py) kennt nur die alte Lage
	if img == null:
		return
	var o := ter.center - Vector2.ONE * ter.world_size * 0.5
	var f := img.get_width() / ter.world_size
	for q in fixes:
		# Einträge anderer Skripte (carola.gd, loebtau_kirchhof.gd) bringen nur _old und _new mit, der Ausschnitt kommt deshalb aus den Linien
		var box := _frame(q._old + q._new, 1.0, o, f, img.get_size())
		if box.size.x < 1 or box.size.y < 1:
			continue
		var grid := PackedByteArray()
		grid.resize(box.size.x * box.size.y)
		_cover(grid, box, o, f, q._old, 1.0, 1, 1)
		_cover(grid, box, o, f, q._new, 1.0, 1, 1)
		for at in _marked(grid, 0x0101010101010101):
			var x := at % box.size.x + box.position.x
			var z := at / box.size.x + box.position.y
			var c := img.get_pixel(x, z)
			if c.a > 0.0:
				c.a = 0.0
				img.set_pixel(x, z, c)
