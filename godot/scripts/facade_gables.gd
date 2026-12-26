class_name FacadeGables
extends RefCounted
## Wände oberhalb der niedrigsten Traufe eines Hauses: Giebel, höhere Flügel, zurückgesetzte Geschosse. Die Vermessung liefert
## sie als Dreiecke ohne Fensterraster, deshalb standen an Häusern mit mehreren Höhen Flächen von mehreren hundert
## Quadratmetern leer. Hier setzen sie die Achsen der Wand darunter und die Geschosse des Hauses fort. Freie Brandwände
## bleiben blind und bekommen im Shader Kaminzüge und Putzflicken (Kennung BRAND in CUSTOM1.w).

const BRAND := -2.0
const MAX_WIN := 1400                    # je Bauteil: Der Barkhausen-Bau braucht über 800, mit 420 blieben ganze Flügel blind
const MAX_FRAMES := 400
static var probe: Variant = null         # Prüfläufe: Array aus [Fläche, Fenster, Brandwand, Mitte, Breite]


class Face:
	var n: Vector3
	var e: Vector2
	var o: Vector2
	var tris: Array = []
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	var area := 0.0

	func add(t: PackedVector2Array) -> void:
		tris.append(t)
		for q in t:
			lo = lo.min(q)
			hi = hi.max(q)
		area += absf((t[1] - t[0]).cross(t[2] - t[0])) * 0.5

	func inside(q: Vector2) -> bool:
		for t: PackedVector2Array in tris:
			if Geometry2D.point_is_inside_triangle(q, t[0], t[1], t[2]):
				return true
		return false

	func fits(x: float, yb: float, w: float, h: float) -> bool:
		var s := w * 0.5 + 0.35
		return inside(Vector2(x - s, yb - 0.3)) and inside(Vector2(x + s, yb - 0.3)) \
			and inside(Vector2(x - s, yb + h + 0.35)) and inside(Vector2(x + s, yb + h + 0.35)) and inside(Vector2(x, yb + h * 0.5))


static func faces(g: Array, ref: float, gref: float) -> Array:
	## Dreiecke einer Wandebene zusammenfassen; Koordinaten: entlang der Wand, Höhe über der Bezugshöhe des Hauses
	var by := {}
	for q in range(0, g.size() - 10, 11):
		var nx := float(g[q])
		var nz := float(g[q + 1])
		var px := float(g[q + 2])
		var pz := float(g[q + 4])
		var key := Vector3i(roundi(nx * 12.0), roundi(nz * 12.0), roundi((px * nx + pz * nz) / 0.4))
		var f: Face = by.get(key)
		if f == null:
			f = Face.new()
			f.n = Vector3(nx, 0.0, nz).normalized()
			f.e = Vector2(-f.n.z, f.n.x)
			f.o = Vector2(px, pz)
			by[key] = f
		var t := PackedVector2Array()
		for k in 3:
			t.append(Vector2((Vector2(g[q + 2 + k * 3], g[q + 4 + k * 3]) - f.o).dot(f.e), ref + float(g[q + 3 + k * 3]) - gref))
		f.add(t)
	return by.values()


static func mark(runs: Array, g: Array, ref: float, gref: float, y_top: float) -> bool:
	## s["on"] = true, wo die Wand über der niedrigsten Traufe des Hauses weitergeht (höherer Flügel). Dort gehören weder Kranzgesims noch
	## Dachrinne hin, sie liefen am Barkhausen-Bau mitten über die Fassade. Dreiecksgiebel behalten ihr Gesims.
	var any := false
	for f: Face in faces(g, ref, gref):
		var wide := f.hi.x - f.lo.x
		var high := f.hi.y - f.lo.y
		if high < 1.5 or f.area < 0.72 * wide * high or absf(f.lo.y - (y_top - gref)) > 0.6:
			continue
		for run: Dictionary in runs:
			for s: Dictionary in run["segs"]:
				var iv := _over(f, s)
				if minf(iv.y, f.hi.x) - maxf(iv.x, f.lo.x) > 0.7 * float(s["ln"]):
					s["on"] = true
					any = true
	return any


static func lift(b: Dictionary, step := 0.3) -> void:
	## Die Traufe in den Daten ist der tiefste Dachpunkt. Fällt das Dach nur an einer Ecke ab, fehlte rundum ein Geschoss, und die Rinne lief
	## mitten durch die Wand. Liegt das Dach an fast drei Vierteln des Umfangs höher auf der Wand auf, gilt diese Höhe.
	## Ab 0,3 m, denn das LoD2 führt an vielen Wänden einen schmalen Füllstreifen unter dem Dach: Er stand als blinde Wand über dem Gesims
	## und hielt Mansarden gerade, weil er wie ein Giebel aussieht.
	## Liegt nur eine Traufseite höher, gilt ihre Höhe bis 1,5 m Unterschied ebenfalls.
	## Die übrigen Kanten enden an ihrer eigenen Dachkante: b["_low"] = {Ring * 1000 + Kante: Höhe über ref}. b["_own"] nennt davon die Kanten,
	## an denen dort wirklich ein Dach aufliegt: Nur sie tragen Gesims und Rinne.
	## b["_ends"] = {Schlüssel: [Meter vom Anfang, Meter vom Ende]} nennt Giebelwände, über deren Ecken das Dach unter die Traufe fällt. Dort
	## endet die gerade Wand vorher (Buildings._runs), sonst stünden Mauer, Gesims und Rinne frei neben der Dachschräge.
	var g = b.get("gables")
	var rf = b.get("roof")
	if not g is Array or (g as Array).size() < 44 or not rf is Array or not b.get("lod2", false) or b.get("stacked", false) or b.has("_low"):
		return
	var old := float(b["eave"])
	var tris := FacadeBays.roof_tris(rf, 0.0)
	var edges: Array = []                       # [Schlüssel, Länge, tiefste Dachhöhe an der Kante]
	var owner := PackedInt32Array()             # Kante je Dreieck
	owner.resize((g as Array).size() / 11)
	owner.fill(-1)
	var total := 0.0
	var rings: Array = b["rings"]
	for ri in rings.size():
		var ring: Array = rings[ri]
		var sum := 0.0
		for i in ring.size():
			sum += float(ring[i][0]) * float(ring[(i + 1) % ring.size()][1]) - float(ring[(i + 1) % ring.size()][0]) * float(ring[i][1])
		var sg := 0.12 if (sum > 0.0) == (ri == 0) else -0.12          # Seite, auf der das Dach liegt
		for i in ring.size():
			var a := Vector2(ring[i][0], ring[i][1])
			var c := Vector2(ring[(i + 1) % ring.size()][0], ring[(i + 1) % ring.size()][1])
			var ln := a.distance_to(c)
			total += ln
			var top := INF
			var flat := -1.0                      # Dachhöhe, wenn die Dachkante hier waagerecht liegt
			var skew := -1.0                      # ebenso, wenn sie leicht schief zur Wand liegt
			var line := Vector2.ZERO              # Dachhöhe an beiden Enden, wenn die Dachkante gleichmäßig um höchstens 1,3 m fällt
			if ln > 0.3:
				var e := (c - a) / ln
				var most := -INF
				for f: float in [0.12, 0.5, 0.88]:
					var y := FacadeBays.roof_at(tris, a.lerp(c, f) + Vector2(-e.y, e.x) * sg)
					top = minf(top, y if y > -100.0 else old)
					most = maxf(most, y if y > -100.0 else INF)
				if most - top < 0.3:
					flat = top
					for f: float in [0.04, 0.3, 0.7, 0.96]:
						var y := FacadeBays.roof_at(tris, a.lerp(c, f) + Vector2(-e.y, e.x) * sg)
						if absf(y - top) > 0.35:
							flat = -1.0
				if ln > 2.0 and most - top < minf(1.3, 0.05 * ln):
					var y0 := FacadeBays.roof_at(tris, a + e * 0.1 + Vector2(-e.y, e.x) * sg)
					var y1 := FacadeBays.roof_at(tris, c - e * 0.1 + Vector2(-e.y, e.x) * sg)
					if absf(y0 - y1) < 1.3 and minf(y0, y1) > top - 0.35 and maxf(y0, y1) < most + 0.35:
						line = Vector2(y0, y1)
						if flat < 0.0 and ln > 3.0 and most - top < 0.6:
							skew = minf(y0, y1)
				for t in owner.size():
					if owner[t] >= 0:
						continue
					var on := true
					for k in 3:
						var q := Vector2(g[t * 11 + 2 + k * 3], g[t * 11 + 4 + k * 3]) - a
						on = on and absf(q.cross(e)) < 0.12 and q.dot(e) > -0.12 and q.dot(e) < ln + 0.12
					if on:
						owner[t] = edges.size()
			edges.append([ri * 1000 + i, ln, top if top < INF else -1.0, flat, a, c, sg, skew, line])
	var best := old
	for q: Array in edges:
		var h: float = q[2]
		if h < old + step or h <= best:
			continue
		var share := 0.0
		var least := h
		for r: Array in edges:
			if float(r[2]) > h - 0.25:
				share += r[1]
				least = minf(least, r[2])
		if share > 0.72 * total and least > maxf(best, old + 0.2):
			best = least
	if best <= old:
		for q: Array in edges:
			var h: float = q[3]
			if h < old + step or h > old + 1.5 or h <= best:
				continue
			var share := 0.0
			for r: Array in edges:
				if absf(float(r[3]) - h) < 0.25:
					share += r[1]
			if share > 0.2 * total:
				best = h
	if best <= old:
		return
	if not b.has("_level") and _level(b, edges, best):
		b["_level"] = true
		lift(b, step)
		return
	var low := {}
	var own := {}
	var ends := {}
	var mans := BuildingFix.look_for(b).has("mansarde") or BuildingFix.MANSARD_GID.has(String(b.get("gid", "")))      # bekommt gleich ein neues Dach
	for q: Array in edges:
		if float(q[2]) < best - 0.01:
			var lies := maxf(q[3], q[7])
			low[q[0]] = clampf(lies, old, best)
			if lies > 0.0 or best - old < 1.5 and float(q[2]) < old + 0.3:
				own[q[0]] = true
		elif float(q[1]) > 3.0 and not mans:
			var en := _ends(tris, q[4], q[5], q[6], best)
			if en != Vector2.ZERO:
				ends[q[0]] = en
	var rest: Array = []
	for t in owner.size():
		var tri: Array = (g as Array).slice(t * 11, t * 11 + 11)
		var cut := best
		if owner[t] >= 0:
			cut = low.get(edges[owner[t]][0], best)
		if owner[t] < 0 or cut < old + 0.01:
			rest.append_array(tri)
			continue
		if ends.has(edges[owner[t]][0]):
			# Über den abfallenden Ecken bleibt das Dreieck bis zur alten Traufe stehen, nur das Mittelstück wird unten abgeschnitten
			var ed: Array = edges[owner[t]]
			var en: Vector2 = ends[ed[0]]
			var o := Vector3((ed[4] as Vector2).x, 0.0, (ed[4] as Vector2).y)
			var dir := (Vector3((ed[5] as Vector2).x, 0.0, (ed[5] as Vector2).y) - o) / float(ed[1])
			var full: Array = [Vector3(tri[2], tri[3], tri[4]), Vector3(tri[5], tri[6], tri[7]), Vector3(tri[8], tri[9], tri[10])]
			var x0 := en.x
			var x1 := float(ed[1]) - en.y
			if en.x > 0.0:
				_fan(rest, tri, _half(full, -dir, -dir.dot(o) - x0))
			if en.y > 0.0:
				_fan(rest, tri, _half(full, dir, dir.dot(o) + x1))
			_fan(rest, tri, _half(_half(_half(full, dir, dir.dot(o) + x0), -dir, -dir.dot(o) - x1), Vector3.UP, cut - 0.01))
			continue
		# Dreieck an der neuen Traufe abschneiden, nur was darüber liegt, bleibt Giebel. Ein Zentimeter Überdeckung schließt die Fuge
		var poly: Array = []
		for k in [3, 6, 9]:
			if float(tri[k]) > cut and float(tri[k]) < cut + 0.25:
				tri[k] = cut - 0.01                # sonst bliebe zwischen Wand und Giebel ein Schlitz
		for k in 3:
			var p := Vector3(tri[2 + k * 3], tri[3 + k * 3], tri[4 + k * 3])
			var n := Vector3(tri[2 + (k + 1) % 3 * 3], tri[3 + (k + 1) % 3 * 3], tri[4 + (k + 1) % 3 * 3])
			if p.y >= cut - 0.01:
				poly.append(p)
			if (p.y >= cut - 0.01) != (n.y >= cut - 0.01):
				poly.append(p.lerp(n, (cut - 0.01 - p.y) / (n.y - p.y)))
		_fan(rest, tri, poly)
	b["gables"] = rest
	b["eave"] = best
	b["_low"] = low
	b["_own"] = own
	b["_ends"] = ends
	b["_old"] = old


static func _level(b: Dictionary, edges: Array, best: float) -> bool:
	## Lange Traufen fallen in den Daten manchmal über die ganze Länge um bis zu 1,3 m ab. Gebaut sind sie waagerecht: Liegt das hohe Ende auf
	## der Traufe des Hauses, kommt auch das andere dorthin, samt der Dachkante über kurzen Knicken derselben Flucht.
	var pick := {}
	for k in edges.size():
		var q: Array = edges[k]
		var l: Vector2 = q[8]
		if float(q[1]) > 6.0 and absf(l.x - l.y) >= 0.35 and absf(maxf(l.x, l.y) - best) < 0.35:
			pick[k] = true
	if pick.is_empty():
		return false
	for r in 3:
		for k: int in pick.keys():
			for d: int in [-1, 1]:
				var j := posmod(k + d, edges.size())
				var q: Array = edges[j]
				var l: Vector2 = q[8]
				if pick.has(j) or l == Vector2.ZERO or minf(l.x, l.y) < best - 1.3 or maxf(l.x, l.y) > best + 0.35 or int(q[0]) / 1000 != int(edges[k][0]) / 1000:
					continue
				if ((q[5] as Vector2) - (q[4] as Vector2)).normalized().dot(((edges[k][5] as Vector2) - (edges[k][4] as Vector2)).normalized()) > 0.95:
					pick[j] = true
	for part: Array in [[b["roof"], 0, 9], [b["gables"], 2, 11]]:
		var v: Array = part[0]
		for t in range(0, v.size() - int(part[2]) + 1, part[2]):
			for c in 3:
				var i := t + int(part[1]) + c * 3
				if float(v[i + 1]) >= best or float(v[i + 1]) < best - 1.6:
					continue
				var o := Vector2(v[i], v[i + 2])
				for k: int in pick:
					if Geometry2D.get_closest_point_to_segment(o, edges[k][4], edges[k][5]).distance_to(o) < 0.15:
						v[i + 1] = best
						break
	return true


static func _ends(tris: Array, a: Vector2, c: Vector2, sg: float, best: float) -> Vector2:
	## Wie weit liegt das Dach am Anfang und am Ende dieser Wand unter der Traufe? Kleine Abfälle bleiben als Giebelschulter stehen
	var ln := a.distance_to(c)
	var e := (c - a) / ln
	var n := Vector2(-e.y, e.x) * sg
	var res := Vector2.ZERO
	for d in 2:
		var o := a if d == 0 else c
		var f := e if d == 0 else -e
		var y := FacadeBays.roof_at(tris, o + n + f * 0.1)
		if y < -100.0 or y > best - 0.6:
			continue
		var x := 0.3
		var far := minf(12.0, ln * 0.3)
		while x < far and FacadeBays.roof_at(tris, o + n + f * x) < best - 0.05:
			x += 0.1
		if x < far:
			res[d] = x
	return res


static func _half(poly: Array, n: Vector3, d: float) -> Array:
	## Teil des Vielecks auf der Seite n · p >= d
	var res: Array = []
	for k in poly.size():
		var p: Vector3 = poly[k]
		var q: Vector3 = poly[(k + 1) % poly.size()]
		var hp := n.dot(p) - d
		var hq := n.dot(q) - d
		if hp >= 0.0:
			res.append(p)
		if (hp >= 0.0) != (hq >= 0.0):
			res.append(p.lerp(q, hp / (hp - hq)))
	return res


static func _fan(rest: Array, tri: Array, poly: Array) -> void:
	for k in range(1, poly.size() - 1):
		if ((poly[k] - poly[0]) as Vector3).cross(poly[k + 1] - poly[0]).length() > 0.02:
			for q in [tri[0], tri[1], poly[0].x, poly[0].y, poly[0].z, poly[k].x, poly[k].y, poly[k].z, poly[k + 1].x, poly[k + 1].y, poly[k + 1].z]:
				rest.append(q)


static func _over(f: Face, s: Dictionary) -> Vector2:
	## Abschnitt der Fläche, unter dem dieses Wandstück steht, sonst (0, 0)
	if (s["nrm"] as Vector3).dot(f.n) < 0.98:
		return Vector2.ZERO
	var d: Vector2 = (s["a"] as Vector2) - f.o
	if absf(d.dot(Vector2(f.n.x, f.n.z))) > 0.35:
		return Vector2.ZERO
	var x := d.dot(f.e)
	return Vector2(x, x + float(s["ln"]))


static func _behind(bld: Buildings, f: Face, x: float) -> float:
	## Traufe des Hauses direkt vor dieser Stelle der Wand: Was darunter liegt, sieht niemand
	var q := f.o + f.e * x + Vector2(f.n.x, f.n.z) * 3.0 - bld._hg_o
	var ix := int(q.x / 4.0)
	var k := int(q.y / 4.0) * bld._hg_w + ix
	return bld._hgrid[k] if q.x > 0.0 and q.y > 0.0 and ix < bld._hg_w and k < bld._hgrid.size() else -INF


static func has_brand(p: Dictionary, runs: Array) -> bool:
	## Altbauten mit angebauten Nachbarn: Ragt die Wand über den Nachbarn hinaus, ist sie eine Brandwand
	if not p["firewall"] or int(p["era"]) > 10:
		return false
	for run: Dictionary in runs:
		for s: Dictionary in run["segs"]:
			if s.get("party", false) and s["nowin"]:
				return true
	return false


static func is_brand(runs: Array, n: Vector3, m: Vector3) -> bool:
	## Liegt dieses Giebeldreieck (Normale, Schwerpunkt) über einer Brandwand?
	for run: Dictionary in runs:
		for s: Dictionary in run["segs"]:
			if not s.get("party", false) or not s["nowin"] or (s["nrm"] as Vector3).dot(n) < 0.98:
				continue
			var d := Vector2(m.x, m.z) - (s["a"] as Vector2)
			var x := d.dot(s["e"])
			if absf(d.dot(Vector2(n.x, n.z))) < 0.35 and x > -0.5 and x < float(s["ln"]) + 0.5:
				return true
	return false


static func windows(bld: Buildings, walls: Buildings.Surf, p: Dictionary, runs: Array, g: Array, ref: float, col: Color, k2: Vector4, k3: Vector4) -> void:
	var style: int = p["style"]
	var era: int = p["era"]
	if era == 16 or era == 17 or style == 7 or style == 5 and era >= 10 or int(p["flags"]) & BuildingFix.F_NOWIN:
		return                                                    # Schloss und Kirchen, neue Hallen: Blechwand ohne Fenster ist dort richtig
	var gref: float = p["gref"]
	var fh := maxf(float(p["fh"]), 2.6)
	var y0 := float(p["y0"]) + float(p["wy"])
	var pitch := maxf(float(p["pitch"]), 1.2)
	var ww := k3.x * 0.88
	var full := minf(k3.y, fh - 0.85)
	if style == 4:
		pitch = maxf(pitch, 2.4)
		ww = pitch * 0.74
		full = minf(k3.y, fh * 0.62)
	if ww < 0.4 or full < 0.5:
		return
	var small := minf(full, 1.55)
	var framed: bool = style in [0, 1] and (era <= 7 or era == 13) and not p.get("plain", false)
	var left := MAX_WIN
	var frames := MAX_FRAMES
	for f: Face in faces(g, ref, gref):
		if f.area < 5.0 or f.hi.x - f.lo.x < ww + 0.8:
			continue
		var sk: Array = [col, null, k2] if FacadeVorgaben.is_front(p, f.n) else bld._keys(p["side"])      # verputzte Seite eines Klinkerhauses
		var cols: Array = []                                  # [Stelle, Raumnummer, eigenes Raster]
		var used: Array = []
		var brand := false
		var blind := false
		for run: Dictionary in runs:
			for s: Dictionary in run["segs"]:
				var iv := _over(f, s)
				if iv.y - iv.x < 0.1:
					continue
				if run.get("blind", false):
					blind = true
					used.append(iv)                               # belegt fensterlos (Vorgabe wand)
					continue
				var party: bool = s.get("party", false) and s["nowin"]
				if not party and (s["hid"] or int(run["n"]) == 0) or party and not p["firewall"]:
					continue                                      # unten verdeckt oder zu niedrig für Fenster, darüber frei: eigenes Raster
				used.append(iv)
				brand = brand or party
				if s["nowin"] or float(s["ln"]) < 4.0:
					continue
				for c in int(run["n"]):
					var x := (float(c) + 0.5) * float(run["pitch"]) - float(s["acc"])
					if x > 0.0 and x < float(s["ln"]):
						cols.append([iv.x + x, int(run["id"]) + c * 3, not s.has("on")])
		# Teile ohne Wand darunter (Flügel über einem Vorbau, Staffelgeschoss) bekommen ein eigenes Raster
		if f.area > 12.0:
			used.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
			used.append(Vector2(f.hi.x, f.hi.x))
			var at := f.lo.x
			for iv: Vector2 in used:
				var free := iv.x - at
				if free > ww + 1.4:
					var m := maxi(1, roundi(free / pitch))
					while m > 1 and free / float(m) < ww + 0.5:
						m -= 1
					for c in m:
						cols.append([at + (float(c) + 0.5) * free / float(m), 31 + c * 3, true])
				at = maxf(at, iv.y)
		var done := 0
		if not cols.is_empty():
			var solid := f.area > 0.72 * (f.hi.x - f.lo.x) * (f.hi.y - f.lo.y)      # Wandfläche, kein Dreiecksgiebel
			var rows: Array = []
			var low := maxi(0, ceili((f.lo.y + 0.3 - y0) / fh))
			# Das Geschoss, durch das die Traufe des niedrigen Flügels läuft, fehlte in beiden Rastern: Wand und Giebel ließen es aus
			for r in range(maxi(mini(low, int(p["rows"])), low - 1), floori((f.hi.y - small - 0.35 - y0) / fh) + 1):
				rows.append([y0 + float(r) * fh, r])
			var room_h := f.hi.y - f.lo.y
			if (solid or f.area > 40.0) and room_h > small + 0.75:
				rows.append([f.lo.y + minf(0.9, room_h - small - 0.4), -1])      # Ausweichreihe: Staffelgeschoss neben dem Raster des Hauses
			var seg := {"a": f.o, "e": f.e, "nrm": f.n}
			for q: Array in rows:
				var yb: float = q[0]
				if int(q[1]) < 0:
					if done > 0:
						break
					q[1] = roundi(yb / fh)
				for c: Array in cols:
					if left <= 0:
						break
					if _behind(bld, f, c[0]) > gref + yb + 0.4:
						continue
					var h := full if solid else small
					if yb < f.lo.y + 0.3:
						if c[2] or yb + h < f.lo.y or not f.inside(Vector2(c[0], minf(yb + h + 0.35, f.hi.y - 0.05))):
							continue
					elif not f.fits(c[0], yb, ww, h):
						h = small
						if not solid or not f.fits(c[0], yb, ww, h):
							continue
					bld._window_quad(walls, sk[0], p, sk[2], k3, seg, c[0], gref + yb, ww, h, 0.13, int(c[1]) + int(q[1]) * 11)
					if (framed or style == 0 and era == 8) and solid and frames > 0:
						FacadeRelief.gable_window(bld._relief, bld._cell_of, p, f.o, f.e, c[0], gref + yb, ww, h, "r" if not framed and FacadeVorgaben.on(p, "klinker") else "w", 0.0)
						frames -= 1
					left -= 1
					done += 1
		if done == 0 and not brand and not blind and left > 1:
			var n := _under_ridge(bld, walls, f, p, sk, k3, gref, y0, fh, ww, small, cols.is_empty())
			left -= n
			done += n
		if probe != null and f.area > 25.0:
			var mid := f.o + f.e * (f.lo.x + f.hi.x) * 0.5
			(probe as Array).append([f.area, done, brand, mid, f.hi.x - f.lo.x, f.hi.y - f.lo.y, "Stil %d/%d Achsen %d belegt %d Unterkante %.1f" % [style, era, cols.size(), used.size(), f.lo.y]])


static func _under_ridge(bld: Buildings, walls: Buildings.Surf, f: Face, p: Dictionary, sk: Array, k3: Vector4, gref: float, y0: float, fh: float, ww: float, h: float, bare: bool) -> int:
	## Freier Dreiecksgiebel, in den keine Achse der Wand darunter passt (gerade Achsenzahl, steiles schmales Dach): Fenster mittig unter dem First,
	## im untersten Geschoss zwei nebeneinander, wenn die Schräge das zulässt. Ohne sie stand jeder dritte Giebel als kahles Dreieck da.
	var high := f.hi.y - f.lo.y
	if high < h + 1.3 or f.area > (0.85 if bare else 0.72) * (f.hi.x - f.lo.x) * high:      # bare: gar keine Achse, auch halbe Giebel (Knick in der Mitte)
		return 0
	var mid := 0.0
	var m := 0
	var cx := 0.0
	var sum := 0.0
	for t: PackedVector2Array in f.tris:
		for q in t:
			if q.y > f.hi.y - 0.15:
				mid += q.x
				m += 1
		var ta := absf((t[1] - t[0]).cross(t[2] - t[0]))
		cx += (t[0].x + t[1].x + t[2].x) / 3.0 * ta
		sum += ta
	mid /= float(m)
	cx /= maxf(sum, 0.01)
	var w := minf(ww, 1.15)
	var seg := {"a": f.o, "e": f.e, "nrm": f.n}
	var first := y0 + float(ceili((f.lo.y + 0.3 - y0) / fh)) * fh      # Geschosshöhe des Hauses, sonst knapp über der Traufe
	if not f.fits(mid, first, w, h) and not f.fits(cx, first, w, h):
		first = f.lo.y + 0.85
	if not f.fits(mid, first, w, h):
		mid = cx                                                      # First am Rand der Fläche: Schwerpunkt statt First
	var n := 0
	for r in 2:
		var yb := first + float(r) * fh
		var off := w * 0.5 + 0.55
		var at: Array = [mid - off, mid + off] if r == 0 and f.fits(mid - off, yb, w, h) and f.fits(mid + off, yb, w, h) else [mid]
		for x: float in at:
			if f.fits(x, yb, w, h) and _behind(bld, f, x) <= gref + yb + 0.4:
				bld._window_quad(walls, sk[0], p, sk[2], k3, seg, x, gref + yb, w, h, 0.13, 47 + n * 3 + r * 11)
				n += 1
	return n
