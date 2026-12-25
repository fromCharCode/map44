class_name FacadeVorgaben
extends RefCounted
## Vorgaben für einzelne Häuser. Sie kommen aus zwei Quellen: b["look"] setzen die Stadtteilskripte je Haus (Löbtau), b["pf"] ist das
## Stadtteilprofil. Was in look steht, geht vor. Auffällige Merkmale (Balkone zur Straße, Erker, Klappläden, Ecktürmchen, Zwerchhaus,
## Eckquader, Verdachungen, Rustika, Fachwerk) baut der Baukasten nur, wenn sie hier genannt sind: Früher entschied das Los, und
## Ortskundige sahen Balkone, die es nie gab.
##
## Wände nennt eine Himmelsrichtung in Grad, in die sie zeigen (0 Nord, 90 Ost, 180 Süd, 270 West). Achsen und Geschosse zählen ab 0,
## Achsen von links, vor der Wand stehend. Listen sind [] für "gibt es nicht".
##   st          Vollgeschosse bis zur Traufe (nach Abzug einer Mansarde)
##   achsen      [[Azimut, Zahl], ...]
##   wand        [[x, z, Zahl], ...]: Achsen des einen Wandzugs an diesem Punkt, 0 = ohne jedes Fenster, auch im Giebel. Geht achsen vor
##   balkon      [[Azimut, Achse, von, bis, Form], ...], Formen siehe Buildings._balcony_kind
##   erker       [[Azimut, Achse, von, bis], ...] oder 1 = belegt, Lage unbekannt
##   zwerch      [[Azimut, Achse], ...] oder 1
##   eingang     [Azimut] oder [Azimut, Achse]
##   eg          {"wall", "layer", "rust"}: Erdgeschoss aus anderem Material
##   verdachung  0 keine, 1 gerade, 2 Dreieck, 3 Segmentbogen
##   mansarde    [Höhe der Schräge, Rücksprung], gauben: 0 keine, 1 jede Achse, 2 jede zweite. Ein dritter Wert 1 zieht die Schräge auch über
##               Wände, über denen nur ein Füllstreifen bis 0,6 m liegt. Ohne ihn gilt er als Giebel, und die Wand geht dort gerade nach oben
##   laeden, turm, quader, stein, fachwerk    ja oder nein
##   klinker     ja oder nein: Fensterfaschen und Treppenhausachse aus rotem Klinker an Siedlungshäusern der 1920er mit Steildach
##   seiten      {"az": [Azimute], "um": Meter, "wall": Putzfarbe}: Klinker nur an den Fronten az und um die Ecke herum bis "um", sonst Putz

const KEYS := ["achsen", "balkon", "erker", "zwerch", "eingang", "eg", "verdachung", "laeden", "turm", "quader", "stein", "fachwerk", "rust", "gauben", "seiten", "klinker", "wand"]


static func merge(lk: Dictionary, pf: Dictionary) -> Dictionary:
	var v := {}
	for k: String in KEYS:
		if lk.has(k):
			v[k] = lk[k]
		elif k != "balkon" and pf.has(k):               # im Profil ist balkon eine Bauform für das ganze Haus (p["balcony"])
			v[k] = pf[k]
	return v


static func on(p: Dictionary, key: String) -> bool:
	## Ist das Merkmal für dieses Haus belegt?
	var q = (p.get("vor", {}) as Dictionary).get(key)
	if q is Array or q is Dictionary:
		return not q.is_empty()
	return q != null and float(q) > 0.0


static func listed(p: Dictionary, key: String) -> bool:
	## Steht die genaue Lage fest (auch: ausdrücklich keine)?
	return (p.get("vor", {}) as Dictionary).get(key) is Array


static func front(runs: Array, azimuth: float, with_axes := true) -> Array:
	## Wandzüge, die in diese Richtung zeigen, vom Betrachter aus von links nach rechts. Flügel weiter hinten zählen nicht dazu.
	var w := deg_to_rad(azimuth)
	var d := Vector2(sin(w), -cos(w))
	var right := Vector2(d.y, -d.x)
	var found: Array = []
	var most := -INF
	for run: Dictionary in runs:
		var rs: Array = run["segs"]
		if rs.is_empty() or rs[0]["hid"] or rs[0]["nowin"] or with_axes and int(run["n"]) == 0:
			continue
		var a: Vector2 = rs[0]["a"]
		var b: Vector2 = rs[-1]["b"]
		var e := (b - a).normalized()
		if float(run["len"]) < 1.2 or Vector2(e.y, -e.x).dot(d) < 0.866:
			continue
		var m := (a + b) * 0.5
		found.append([m.dot(right), m.dot(d), run])
		most = maxf(most, m.dot(d))
	found = found.filter(func(q: Array) -> bool: return float(q[1]) > most - 4.0)
	found.sort_custom(func(q: Array, r: Array) -> bool: return float(q[0]) < float(r[0]))
	return found.map(func(q: Array) -> Dictionary: return q[2])


static func axes(p: Dictionary, runs: Array) -> void:
	## Vorgegebene Achszahl auf die Wandzüge der Seite verteilen: run["want"]
	for q: Array in (p["vor"] as Dictionary).get("achsen", []):
		var side := front(runs, float(q[0]), false)
		var total := 0.0
		for run: Dictionary in side:
			total += float(run["len"])
		var at := 0.0
		var done := 0
		for run: Dictionary in side:
			at += float(run["len"])
			var upto := roundi(float(q[1]) * at / total)
			run["want"] = upto - done
			done = upto
	for q: Array in (p["vor"] as Dictionary).get("wand", []):
		var o := Vector2(q[0], q[1])
		var near := 0.6
		var hit := -1
		for k in runs.size():
			var rs: Array = runs[k]["segs"]
			var d := INF if rs.is_empty() else Geometry2D.get_closest_point_to_segment(o, rs[0]["a"], rs[-1]["b"]).distance_to(o)
			if d < near:
				near = d
				hit = k
		if hit < 0:
			continue
		runs[hit]["want"] = int(q[2])
		runs[hit]["blind"] = int(q[2]) == 0
		# Die Eckstücke unter einer abfallenden Dachkante (FacadeGables.lift) gehören zur selben Wand, die Zahl gilt für das Mittelstück
		for d: int in [-1, 1]:
			var by: Dictionary = runs[posmod(hit + d, runs.size())]
			if (by["segs"][0] as Dictionary).has("tail") and (by["segs"][0]["e"] as Vector2).dot(runs[hit]["segs"][0]["e"]) > 0.99:
				by["want"] = 0
				by["blind"] = runs[hit]["blind"]


static func resolve(p: Dictionary, runs: Array) -> void:
	## Rechnet die Listen in Spalten des Fensterrasters um: run["v_balkon"] usw. = {Spalte: Eintrag}. Spalten laufen im Raster von
	## rechts nach links, weil die Wand im Umlaufsinn des Grundrisses beschrieben ist.
	var v: Dictionary = p["vor"]
	for key: String in ["balkon", "erker", "zwerch", "eingang"]:
		if not v.get(key) is Array or (v[key] as Array).is_empty():
			continue
		var list: Array = v[key]
		if not list[0] is Array:
			list = [list]
		for q: Array in list:
			var k := int(q[1]) if q.size() > 1 else -1
			for run: Dictionary in front(runs, float(q[0])):
				var n := int(run["n"])
				if k < 0:
					run["v_" + key] = {-1: q}                       # nur die Seite ist bekannt
				elif k < n:
					if not run.has("v_" + key):
						run["v_" + key] = {}
					run["v_" + key][n - 1 - k] = q
					break
				else:
					k -= n


static func is_front(p: Dictionary, nrm: Vector3) -> bool:
	## Zeigt die Wand zu einer Klinkerfront (Feld seiten)? Ohne das Feld ist jede Wand gleich.
	var q = (p["vor"] as Dictionary).get("seiten")
	if not q is Dictionary or (q as Dictionary).is_empty():
		return true
	for az in q.get("az", []):
		var w := deg_to_rad(float(az))
		if Vector2(sin(w), -cos(w)).dot(Vector2(nrm.x, nrm.z)) > 0.866:
			return true
	return false


static func _to_front(p: Dictionary, way: Array, i: int, dir: int, most: float) -> float:
	## Weg an der Hauswand entlang von einem Wandstück bis zur nächsten Klinkerfront
	var d := 0.0
	for step in range(1, way.size()):
		var s: Dictionary = way[posmod(i + dir * step, way.size())]
		if is_front(p, s["nrm"]):
			return d
		d += float(s["ln"])
		if d > most:
			break
	return INF


static func sides(p: Dictionary, runs: Array) -> void:
	## Klinkerverblendung kostete Geld und endet oft kurz hinter der Hausecke: Teilt die übrigen Wände dort, wo der Putz beginnt.
	## Die Stücke mit Putz tragen s["side"], ihr Aussehen steht in p["side"].
	var q = (p["vor"] as Dictionary).get("seiten")
	if not q is Dictionary or (q as Dictionary).is_empty():
		return
	var other := p.duplicate()
	other.erase("side")
	other["wall"] = Color(String(q.get("wall", "e6dcc6")))
	other["layer"] = BuildingFix.L_SMOOTH
	p["side"] = other
	var um := float(q.get("um", 0.0))
	var way: Array = []
	for run: Dictionary in runs:
		way.append_array(run["segs"])
	var brick: Array = []                      # Klinker am Anfang und am Ende jedes Wandstücks in Metern
	for i in way.size():
		brick.append(null if is_front(p, way[i]["nrm"]) else Vector2(maxf(um - _to_front(p, way, i, -1, um), 0.0), maxf(um - _to_front(p, way, i, 1, um), 0.0)))
	var i := 0
	for run: Dictionary in runs:
		var res: Array = []
		for s: Dictionary in run["segs"]:
			var br = brick[i]
			i += 1
			if br == null:
				res.append(s)
				continue
			var ln: float = s["ln"]
			var t0 := _pier(p, run, s, br.x) if br.x > 0.3 else 0.0
			var t1 := _pier(p, run, s, ln - br.y) if br.y > 0.3 else ln
			if t1 - t0 < 0.3:
				res.append(s)
				continue
			for c: Array in [[0.0, t0, false], [t0, t1, true], [t1, ln, false]]:
				if float(c[1]) - float(c[0]) < 0.02:
					continue
				var k := s.duplicate()
				var f0 := float(c[0]) / ln
				var f1 := float(c[1]) / ln
				k["a"] = (s["a"] as Vector2).lerp(s["b"], f0)
				k["b"] = (s["a"] as Vector2).lerp(s["b"], f1)
				k["ln"] = float(c[1]) - float(c[0])
				k["ga"] = lerpf(s["ga"], s["gb"], f0)
				k["gb"] = lerpf(s["ga"], s["gb"], f1)
				k["acc"] = float(s["acc"]) + float(c[0])
				k["first"] = s["first"] and c[0] == 0.0
				k["last"] = s["last"] and c[1] == ln
				if c[2]:
					k["side"] = true
				res.append(k)
		run["segs"] = res


static func _pier(p: Dictionary, run: Dictionary, s: Dictionary, t: float) -> float:
	## Schiebt eine Teilung aus der Fensteröffnung auf den Pfeiler daneben
	var ln: float = s["ln"]
	if int(run["n"]) > 0 and not s["nowin"]:
		var pitch: float = run["pitch"]
		var need := float(p["ww"]) * 0.5 + 0.22
		var x := float(s["acc"]) + t
		var mid := (floorf(x / pitch) + 0.5) * pitch
		if absf(x - mid) < need:
			t += mid + (need if x >= mid else -need) - x
	return clampf(t, 0.0, ln)


static func is_cube(ring: Array, eave: float) -> bool:
	## Würfelhaus: freistehendes Mietshaus der Gründerzeit mit fast quadratischem Grundriss
	if eave < 8.5 or ring.size() < 4:
		return false
	var e := FacadeRoofs.axis(ring)
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for q: Array in ring:
		var w := Vector2(q[0], q[1])
		var r := Vector2(w.dot(e), w.cross(e))
		lo = lo.min(r)
		hi = hi.max(r)
	var s := hi - lo
	return minf(s.x, s.y) > 9.0 and maxf(s.x, s.y) < 26.0 and maxf(s.x, s.y) < 1.7 * minf(s.x, s.y)


static func _no_strips(walls: Array, rings: Array, old: float) -> Array:
	## Giebeldreiecke ohne die Füllstreifen, die das LoD2 an vielen Wänden unter dem Dach führt (höchstens 0,6 m über der Traufe)
	var rest: Array = []
	for r: Array in rings:
		for i in r.size():
			var a := Vector2(r[i][0], r[i][1])
			var c := Vector2(r[(i + 1) % r.size()][0], r[(i + 1) % r.size()][1])
			var mine: Array = []
			var keep: Array = []
			var high := -INF
			for k in range(0, walls.size() - 10, 11):
				var g := Vector2(float(walls[k + 2]) + float(walls[k + 5]) + float(walls[k + 8]), float(walls[k + 4]) + float(walls[k + 7]) + float(walls[k + 10])) / 3.0
				if Geometry2D.get_closest_point_to_segment(g, a, c).distance_to(g) < 0.15:
					mine.append_array(walls.slice(k, k + 11))
					high = maxf(high, maxf(walls[k + 3], maxf(walls[k + 6], walls[k + 9])))
				else:
					keep.append_array(walls.slice(k, k + 11))
			if high > old + 0.6:
				rest.append_array(mine)
			walls = keep
	rest.append_array(walls)
	return rest


static func mansard(b: Dictionary, m: Array, eave: float, flat: bool) -> void:
	## Senkt die Traufe auf eave und setzt eine steile Dachschräge bis zur Höhe eave + m[0] ein, oben um m[1] eingerückt. Das vorhandene Dach
	## bleibt als oberer Teil liegen, seine Randpunkte rücken mit. An Brandwänden und unter Giebeln geht die Wand gerade nach oben.
	var old := float(b["eave"])
	var rise: float = m[0]
	var inset: float = m[1]
	var party: Array = b.get("pw", []) if not flat else []
	var walls: Array = b["gables"] if b.get("gables") is Array else []
	var lean := m.size() > 2 and float(m[2]) > 0.0 and not flat
	if lean:
		walls = _no_strips(walls, b["rings"], old)
	var had := walls.size() if not flat else 0
	var from: Array = []                       # Ringkanten [a, c] und ihre nach innen gerückten Endpunkte [a2, c2]
	var slopes: Array = []
	var rings: Array = b["rings"]
	for ri in rings.size():
		var r: Array = rings[ri]
		var n := r.size()
		var pts := PackedVector2Array()
		var area := 0.0
		for q in r:
			pts.append(Vector2(q[0], q[1]))
		for i in n:
			area += pts[i].cross(pts[(i + 1) % n])
		var sg := 1.0 if (area > 0.0) == (ri == 0) else -1.0          # Seite, auf der das Gebäude liegt
		var nrm := PackedVector2Array()                                # Kantennormalen nach innen
		var off := PackedFloat32Array()
		for i in n:
			var a := pts[i]
			var c := pts[(i + 1) % n]
			var e := (c - a).normalized()
			nrm.append(Vector2(-e.y, e.x) * sg)
			var straight := false
			for q: Array in party:
				straight = straight or Geometry2D.get_closest_point_to_segment(Vector2(q[0], q[1]), a, c).distance_to(Vector2(q[0], q[1])) < 0.1
			for k in range(0, had - 10, 11):
				var g := Vector2((float(walls[k + 2]) + float(walls[k + 5]) + float(walls[k + 8])) / 3.0, (float(walls[k + 4]) + float(walls[k + 7]) + float(walls[k + 10])) / 3.0)
				straight = straight or Geometry2D.get_closest_point_to_segment(g, a, c).distance_to(g) < 0.15
			off.append(0.0 if straight else inset)
		var ins := PackedVector2Array()
		for i in n:
			var h := (i + n - 1) % n
			var det := nrm[h].cross(nrm[i])
			var v := nrm[i] * maxf(off[h], off[i])
			if absf(det) > 0.12:
				# Schnitt der beiden eingerückten Kanten
				v = Vector2(off[h] * nrm[i].y - off[i] * nrm[h].y, off[i] * nrm[h].x - off[h] * nrm[i].x) / det
			ins.append(pts[i] + v.limit_length(inset * 3.0))
		for i in n:
			var a := pts[i]
			var c := pts[(i + 1) % n]
			var a2 := ins[i]
			var c2 := ins[(i + 1) % n]
			from.append([a, c, a2, c2])
			for t: Array in [[a, eave, c, eave, c2, eave + rise], [a, eave, c2, eave + rise, a2, eave + rise]]:
				var p0: Vector2 = t[0]
				var p1: Vector2 = t[2]
				var p2: Vector2 = t[4]
				if off[i] == 0.0:
					walls.append_array([-nrm[i].x, -nrm[i].y, p0.x, t[1], p0.y, p1.x, t[3], p1.y, p2.x, t[5], p2.y])
				# Umlaufsinn wie in den Kartendaten (Buildings übernimmt ihn bei LoD2-Dächern ungeprüft)
				elif (p1 - p0).cross(p2 - p0) > 0.0:
					slopes.append_array([p0.x, t[1], p0.y, p1.x, t[3], p1.y, p2.x, t[5], p2.y])
				else:
					slopes.append_array([p0.x, t[1], p0.y, p2.x, t[5], p2.y, p1.x, t[3], p1.y])
	# Vorhandene Giebel über geraden Kanten: Ihre Enden rücken mit der Dachkante ein, sonst ragt die Brandwand seitlich über die Schräge
	for k in range(0, had - 10, 11):
		var g := Vector2(float(walls[k + 2]) + float(walls[k + 5]) + float(walls[k + 8]), float(walls[k + 4]) + float(walls[k + 7]) + float(walls[k + 10])) / 3.0
		for f: Array in from:
			var a: Vector2 = f[0]
			if Geometry2D.get_closest_point_to_segment(g, a, f[1]).distance_to(g) > 0.15:
				continue
			var ln := (f[1] as Vector2).distance_to(a)
			var e := ((f[1] as Vector2) - a) / maxf(ln, 0.01)
			var t0 := clampf(((f[2] as Vector2) - a).dot(e), 0.0, ln * 0.5)
			var t1 := clampf(((f[3] as Vector2) - a).dot(e), ln * 0.5, ln)
			for q: int in [2, 5, 8]:
				var t := (Vector2(walls[k + q], walls[k + q + 2]) - a).dot(e)
				var v := a + e * clampf(t, t0, t1)
				walls[k + q] = v.x
				walls[k + q + 2] = v.y
			break
	var rf: Array = b["roof"]
	var top: Array = []
	for i in range(0, rf.size() - 2, 3):
		var c := Vector2(rf[i], rf[i + 2])
		var best := 0.35
		var v := c
		for f: Array in from:
			var q := Geometry2D.get_closest_point_to_segment(c, f[0], f[1])
			var d := q.distance_to(c)
			if d < best:
				best = d
				var ln := (f[1] as Vector2).distance_to(f[0])
				v = (f[2] as Vector2).lerp(f[3], q.distance_to(f[0]) / maxf(ln, 0.01))
		var up := float(rf[i + 1]) - old
		if lean and best < 0.35 and up < 0.6:
			up = 0.0                                   # der Füllstreifen ist weg, das Dach schließt an die Schräge an
		top.append_array([v.x, eave + rise + (clampf(up, 0.0, 0.6) if flat else up), v.y])
	b["roof"] = top + slopes
	if not walls.is_empty():
		b["gables"] = walls
	b["eave"] = eave
	b["rinfo"] = null
	b["_mansard"] = true if flat else m
