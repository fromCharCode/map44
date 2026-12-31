extends SceneTree
## Fahrlinien der Autobahn gegen die gezeichnete Markierung prüfen, ohne Spielwelt und über alle Kacheln:
##   godot --headless --path godot --script res://scripts/dev/mw_netz.gd
## 1. Abstand jeder Fahrlinie von der Mitte zwischen den Linien links und rechts, 2. Fahrlinien durch Sperrflächen, 3. Stellen der
## Hauptfahrbahn, an denen das Netz eine enge Kurve sieht.

const HALF := 0.95                # halbe Wagenbreite

var net := LaneNet.new()
var cells := {}
var sperr := {}


func _init() -> void:
	var t0 := Time.get_ticks_msec()
	var root := OS.get_environment("MAP44_DATA")
	if root == "":
		root = OS.get_user_data_dir() + "/data"
	var nodes: Array = []
	var edges: Array = []
	var keys := {}
	for fn in DirAccess.get_files_at(Autobahn.DIR):
		if not fn.ends_with(".json"):
			continue
		var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Autobahn.DIR + fn))
		var city = JSON.parse_string(FileAccess.get_file_as_string("%s/tiles/%s/city.json" % [root, fn.get_basename()]))
		if not city is Dictionary:
			print("fehlt: ", fn)
			continue
		var g: Dictionary = city["graph"]
		for q: Array in js.get("kanten", []):
			var e: Dictionary = g["edges"][int(q[0])]
			if int(e.get("wid", -1)) != int(q[1]):
				continue
			e["pts"] = q[8]
			e["width"] = q[2]
			e["pl"] = q[3]
			e["pr"] = q[4]
			e["ab"] = Vector3(q[5], q[6], q[7])
			var s := 0.0
			for k in (q[8] as Array).size() - 1:
				s += Vector2(q[8][k + 1][0] - q[8][k][0], q[8][k + 1][1] - q[8][k][1]).length()
			e["len"] = s
		var remap := {}
		for n in g["nodes"]:
			var p: Array = n["pos"]
			var k := Vector2i(roundi(p[0] * 2.0), roundi(p[2] * 2.0))
			if not keys.has(k):
				keys[k] = nodes.size()
				nodes.append({"id": nodes.size(), "pos": p, "signal": false, "app": [], "rbl": 0, "jr": 6.0})
			remap[int(n["id"])] = keys[k]
		for e in g["edges"]:
			if LaneNet.mw_kind(e) == 0:
				continue
			e["a"] = remap[int(e["a"])]
			e["b"] = remap[int(e["b"])]
			edges.append(e)
		for q: Array in js.get("linie", []):
			for o in range(2, q.size() - 5, 3):
				_seg(cells, Vector2(q[o], q[o + 1]), Vector2(q[o + 3], q[o + 4]), float(q[o + 2]))
		for q: Array in js.get("sperr", []):
			var c := (Vector2(q[0], q[1]) + Vector2(q[2], q[3]) + Vector2(q[4], q[5]) + Vector2(q[6], q[7])) * 0.25
			var k := Vector2i(floori(c.x / 10.0), floori(c.y / 10.0))
			if not sperr.has(k):
				sperr[k] = []
			sperr[k].append([PackedVector2Array([Vector2(q[0], q[1]), Vector2(q[2], q[3]), Vector2(q[4], q[5]), Vector2(q[6], q[7])]), float(q[8])])
	net.grow(nodes, edges, 0)
	for n in nodes.size():
		net.ensure_node(n)
	print("NETZ %d Kanten, %d Bahnen nach %.0f s" % [edges.size(), net.len_.size(), (Time.get_ticks_msec() - t0) / 1000.0])
	_check()
	_twins()
	quit()


## Zwei Fahrlinien auf derselben Fläche: gleiche Richtung, gleiche Höhe, weniger als 2,4 m auseinander und keine Verbindung untereinander
func _twins() -> void:
	var grid := {}
	for l in net.len_.size():
		if net.l_mw[l] == 0 or net.l_de[l] < 0:
			continue
		var x := 2.0
		while x < net.len_[l] - 2.0:
			var p := net.at(l, x)
			var k := Vector2i(floori(p.x / 8.0), floori(p.z / 8.0))
			if not grid.has(k):
				grid[k] = []
			grid[k].append([l, x, p, net.dir_at(l, x)])
			x += 4.0
	var found := {}
	for k: Vector2i in grid:
		for a: Array in grid[k]:
			for cx in 3:
				for cz in 3:
					for b: Array in grid.get(k + Vector2i(cx - 1, cz - 1), []):
						if int(b[0]) <= int(a[0]) or absf(a[2].y - b[2].y) > 2.0 or (a[3] as Vector2).dot(b[3]) < 0.95:
							continue
						var d := Vector2(b[2].x - a[2].x, b[2].z - a[2].z)
						if absf(d.dot(a[3])) > 2.1:
							continue
						var y := absf(d.dot(Vector2(-a[3].y, a[3].x)))
						if y < 2.4:
							var key := Vector2i(a[0], b[0])
							if not found.has(key):
								found[key] = [0, y, a[2]]
							found[key][0] += 1
							found[key][1] = minf(found[key][1], y)
	var rows: Array = []
	for key: Vector2i in found:
		rows.append([found[key][0], key])
	rows.sort_custom(func(p, q): return p[0] > q[0])
	print("NETZ Bahnpaare auf derselben Fläche: %d" % rows.size())
	for r in rows.slice(0, 40):
		var q: Array = found[r[1]]
		print("    %d m, Abstand %.1f m (%.0f, %.0f) %s | %s" % [int(q[0]) * 4, q[1], q[2].x, q[2].z, _name(r[1].x), _name(r[1].y)])


func _name(l: int) -> String:
	var de := net.l_de[l]
	return "%s %d Str. %d/%d wid %d L %.0f%s%s" % ["Haupt" if net.l_mw[l] == 1 else "Rampe", l, net.l_k[l] + 1, net.de_n[de], int(net.edges[de >> 1].get("wid", 0)), net.len_[l], " endet %d" % net.l_end[l] if net.l_end[l] > 0 else "", " ohne ab" if not net.edges[de >> 1].has("ab") else ""]


func _seg(d: Dictionary, a: Vector2, b: Vector2, y: float) -> void:
	var n := maxi(ceili(a.distance_to(b) / 5.0), 1)
	for i in n:
		var u := a.lerp(b, float(i) / n)
		var w := a.lerp(b, float(i + 1) / n)
		var k := Vector2i(floori(u.x / 10.0), floori(u.y / 10.0))
		if not d.has(k):
			d[k] = []
		d[k].append([u, w, y])


## Abstand zur nächsten Längslinie links und rechts (INF = keine). Leitlinien haben Lücken: Liegt genau querab keine, wird auch vor und
## hinter der Stelle gesucht. In engen Kurven wäre das falsch, dort biegt die Linie bis dahin schon ab.
func _lines(p: Vector3, t: Vector2) -> Vector2:
	var q := _abreast(p, t, 0.0)
	return q if q.x + q.y < 4.9 else _abreast(p, t, 12.0)


func _abreast(p: Vector3, t: Vector2, reach: float) -> Vector2:
	var r := Vector2(-t.y, t.x)
	var m := Vector2(p.x, p.z)
	var best := Vector2(INF, INF)
	for cx in range(floori((p.x - 12.0) / 10.0), floori((p.x + 12.0) / 10.0) + 1):
		for cz in range(floori((p.z - 12.0) / 10.0), floori((p.z + 12.0) / 10.0) + 1):
			for s: Array in cells.get(Vector2i(cx, cz), []):
				if absf(float(s[2]) - p.y) > 2.5:
					continue
				var a: Vector2 = s[0] - m
				var b: Vector2 = s[1] - m
				var d := (b - a).normalized()
				var u := a.dot(t)
				var w := b.dot(t)
				if absf(d.dot(t)) < 0.985 or u * w > 0.0 and minf(absf(u), absf(w)) > reach:
					continue
				var y := a.lerp(b, u / (u - w)).dot(r) if u * w < 0.0 else a.dot(r)
				if y > 0.0:
					best.y = minf(best.y, y)
				else:
					best.x = minf(best.x, -y)
	return best


func _check() -> void:
	var dev := {1: PackedFloat32Array(), 2: PackedFloat32Array()}
	var bad: Array = []
	var cross := {}
	var slow: Array = []
	for l in net.len_.size():
		var kind := net.l_mw[l]
		if kind == 0:
			continue
		var de := net.l_de[l]
		if de >= 0 and not net.edges[de >> 1].has("ab"):
			continue
		var worst := 0.0
		var at := Vector3.ZERO
		var x := 0.0
		while x < net.len_[l]:
			var p := net.at(l, x)
			var t := net.dir_at(l, x)
			# Streifen, die gerade beginnen oder enden, laufen absichtlich vom Nachbarn herüber
			var taper := de >= 0 and (net.l_end[l] > 0 and net.len_[l] - x < 80.0 or _born(l) and x < 80.0)
			if de >= 0 and not taper:
				var q := _lines(p, t)
				if q.x + q.y > 2.6 and q.x + q.y < 4.6:
					var d := (q.x - q.y) * 0.5
					dev[kind].append(absf(d))
					if absf(d) > absf(worst):
						worst = d
						at = p
			var c := Vector2i(floori(p.x / 10.0), floori(p.z / 10.0))
			for cx in 3:
				for cz in 3:
					for s: Array in sperr.get(c + Vector2i(cx - 1, cz - 1), []):
						if absf(float(s[1]) - p.y) > 2.5 or cross.has(l):
							continue
						var h := Vector2(-t.y, t.x) * HALF
						var m := Vector2(p.x, p.z)
						if not Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([m - h, m + h]), s[0]).is_empty():
							cross[l] = "%s (%.0f, %.0f) %s" % ["Haupt" if kind == 1 else "Rampe", p.x, p.z, "Str. %d/%d, %.0f m vor Ende, %.0f nach Anfang%s" % [net.l_k[l] + 1, net.de_n[de], net.len_[l] - x, x, " (Übergang)" if taper else ""] if de >= 0 else "Verbindung"]
			x += 4.0
		if absf(worst) > 0.35:
			bad.append([absf(worst), "%s (%.0f, %.0f) Str. %d/%d quer %.2f, wid %d" % ["Haupt" if kind == 1 else "Rampe", at.x, at.z, net.l_k[l] + 1, net.de_n[de], worst, int(net.edges[de >> 1].get("wid", 0))]])
		if kind == 1:
			var sl := net.l_slow[l]
			for k in range(0, sl.size(), 2):
				var v := sqrt(2.6 * sl[k + 1]) * 3.6
				if v < 130.0:
					var p := net.at(l, sl[k])
					slow.append([v, "%.0f km/h Halbmesser %.0f (%.0f, %.0f)%s" % [v, sl[k + 1], p.x, p.z, _link(l) if de < 0 else " Str. %d/%d%s" % [net.l_k[l] + 1, net.de_n[de], " (beginnt oder endet)" if net.l_end[l] > 0 or _born(l) else ""]]])
	for k in dev:
		var a: PackedFloat32Array = dev[k]
		a.sort()
		var over := 0
		for v in a:
			if v > 0.35:
				over += 1
		print("NETZ %s: %d Stellen, Querabweichung p50 %.2f p95 %.2f p99 %.2f max %.2f m, über 0,35 m: %.2f %%" % ["Hauptfahrbahn" if k == 1 else "Rampen", a.size(), a[a.size() / 2], a[int(a.size() * 0.95)], a[int(a.size() * 0.99)], a[a.size() - 1], 100.0 * over / a.size()])
	bad.sort_custom(func(p, q): return p[0] > q[0])
	print("NETZ Bahnen mit mehr als 0,35 m: %d" % bad.size())
	for q in bad.slice(0, 25):
		print("    ", q[1])
	print("NETZ Fahrlinien durch Sperrflächen: %d" % cross.size())
	for l in cross.keys().slice(0, 30):
		print("    ", cross[l])
	slow.sort_custom(func(p, q): return p[0] < q[0])
	print("NETZ enge Stellen der Hauptfahrbahn unter 130 km/h: %d" % slow.size())
	for q in slow.slice(0, 30):
		print("    ", q[1])


## Beginnt dieser Streifen hier neu, zweigt er also vom Nachbarn ab?
func _born(l: int) -> bool:
	for c in net.l_prev[l]:
		var f := net.c_from[c]
		if net.l_next[f].size() < 2:
			return false
	return not net.l_prev[l].is_empty() and net.l_right[l] < 0


func _link(l: int) -> String:
	var a := net.c_from[l]
	var b := net.c_to[l]
	var p := net.pts[a]
	var q := net.pts[b]
	var u := p[p.size() - 1]
	var w := q[0]
	var t := net._tangent_end(p)
	return " Verbindung %d m: Str. %d/%d -> %s %d/%d, quer %.2f, Knick %.1f Grad, %d Kanten am Knoten, gemessen %s/%s%s" % [int(net.len_[l]), net.l_k[a] + 1, net.de_n[net.l_de[a]],
		net.edges[net.l_de[b] >> 1]["cls"], net.l_k[b] + 1, net.de_n[net.l_de[b]], (w.x - u.x) * -t.y + (w.z - u.z) * t.x, rad_to_deg(t.angle_to(net._tangent_start(q))), net.inc[net.l_node[l]].size(),
		net.edges[net.l_de[a] >> 1].has("ab"), net.edges[net.l_de[b] >> 1].has("ab"), " endet" if net.l_end[a] > 0 else ""] + " Kanten %.1f und %.1f m, Bahnen %.1f und %.1f m, Richtung %s %s" % [net.edges[net.l_de[a] >> 1]["len"], net.edges[net.l_de[b] >> 1]["len"], net.len_[a], net.len_[b], t, net._tangent_start(net.pts[l])]
