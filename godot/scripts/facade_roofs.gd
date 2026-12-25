class_name FacadeRoofs
extends RefCounted
## Bausatz für große Flachdächer: Entlüftungen, Lichtkuppeln, Lüftungsgeräte, Aufzugsköpfe und ein Kiesstreifen am Rand.
## Von oben (Brücken, Türme, Freikamera) waren sie glatte Flächen. Die Teile sind Instanzen im selben Verfahren wie Schornsteine
## (FacadeRelief), der Kiesstreifen liegt im Dachnetz. Die Dachhaut selbst gliedert shaders/roof.gdshader; die Richtung der Bahnen
## bekommt er über ein Gefälle von zwei Prozent in der Normalen.

const MIN_AREA := 120.0
const MAX_PARTS := 36
const TILT := 0.02
const SHEET := Color(0.50, 0.52, 0.53, 5.5 / 8.0)
const DOME := Color(0.80, 0.82, 0.82, 1.5 / 8.0)
const GRAVEL := 4.5 / 16.0


static func axis(ring: Array) -> Vector2:
	## Richtung der längsten Kante: So laufen Bahnen, Lichtbänder und Gerätereihen
	var best := Vector2.RIGHT
	var ln := 0.0
	for i in ring.size():
		var d := Vector2(ring[(i + 1) % ring.size()][0], ring[(i + 1) % ring.size()][1]) - Vector2(ring[i][0], ring[i][1])
		if d.length() > ln:
			ln = d.length()
			best = d / ln
	return best


static func tilt(e: Vector2) -> Vector3:
	return Vector3(e.x * TILT, 1.0, e.y * TILT).normalized()


static func model(name: String, st: SurfaceTool) -> bool:
	match name:
		"dachrohr":
			# Strangentlüftung mit Haube auf Blechkragen, Höhe 0,7 m
			FacadeRelief._lathe(st, 0.0, 0.0, [Vector2(0.20, 0.0), Vector2(0.09, 0.07), Vector2(0.09, 0.55), Vector2(0.17, 0.55), Vector2(0.17, 0.66), Vector2(0.0, 0.72)], 7)
		"dachkuppel":
			# Lichtkuppel: Aufsetzkranz und gewölbte Schale, Grundfläche 1 x 1
			_ring(st, 0.5, 0.5, 0.0, 0.26)
			_ring(st, 0.5, 0.42, 0.26, 0.33)
			_ring(st, 0.42, 0.26, 0.33, 0.45)
			_ring(st, 0.26, 0.0, 0.45, 0.49)
		"dachgeraet":
			# Lüftungsgerät auf Kufen, Grundfläche 1 x 1, Höhe 1: Gehäuse, Ansaugkragen, zwei Lüfterringe
			_ring(st, 0.46, 0.46, 0.0, 0.14)
			_ring(st, 0.5, 0.5, 0.14, 0.92)
			_ring(st, 0.5, 0.0, 0.92, 0.94)
			for x: float in [-0.24, 0.24]:
				FacadeRelief._lathe(st, x, 0.0, [Vector2(0.19, 0.92), Vector2(0.19, 1.04), Vector2(0.15, 1.04), Vector2(0.15, 0.95)], 10)
			FacadeRelief._q(st, Vector3(-0.38, 0.28, -0.505), Vector3(0.10, 0.28, -0.505), Vector3(0.10, 0.80, -0.505), Vector3(-0.38, 0.80, -0.505), Vector3(0, 0, -1))
		_:
			return false
	return true


static func _ring(st: SurfaceTool, r0: float, r1: float, y0: float, y1: float) -> void:
	## Vier Seiten eines Pyramidenstumpfs
	for i in 4:
		var u := Vector2.from_angle(PI * 0.25 + PI * 0.5 * float(i)) * sqrt(2.0)
		var v := Vector2.from_angle(PI * 0.75 + PI * 0.5 * float(i)) * sqrt(2.0)
		var m := (u + v).normalized()
		var n := Vector3(m.x * (y1 - y0), r0 - r1, m.y * (y1 - y0)).normalized()
		FacadeRelief._q(st, Vector3(u.x * r0, y0, u.y * r0), Vector3(v.x * r0, y0, v.y * r0), Vector3(v.x * r1, y1, v.y * r1), Vector3(u.x * r1, y1, u.y * r1), n)


static func _put(bld: Buildings, name: String, at: Vector3, e: Vector2, size: Vector3, col: Color) -> void:
	var key := ["fr_%s_m" % name, bld._cell_of(Vector2(at.x, at.z))]
	var rec: Array = bld._relief.get(key, [])
	if rec.is_empty():
		rec = [[], []]
		bld._relief[key] = rec
	var x := Vector3(e.x, 0.0, e.y)
	(rec[0] as Array).append(Transform3D(Basis(x * size.x, Vector3.UP * size.y, x.cross(Vector3.UP) * size.z), at))
	(rec[1] as Array).append(col)


static func gravel(rings: Array, y: float, inset: float, col: Color, rv: PackedVector3Array, rn: PackedVector3Array, rc: PackedColorArray, ri: PackedInt32Array) -> void:
	## Kiesstreifen hinter der Attika: je Kante ein Viereck, an den Ecken auf Gehrung
	var ring: Array = rings[0]
	var n := ring.size()
	var pts := PackedVector2Array()
	var area := 0.0
	for q in ring:
		pts.append(Vector2(q[0], q[1]))
	for i in n:
		area += pts[i].cross(pts[(i + 1) % n])
	var sg := 1.0 if area > 0.0 else -1.0
	var gc := Color(clampf(col.r * 0.5 + 0.27, 0.0, 0.62), clampf(col.g * 0.5 + 0.26, 0.0, 0.60), clampf(col.b * 0.5 + 0.24, 0.0, 0.56), GRAVEL)
	var off := PackedVector2Array()                       # Lot nach innen je Ecke
	for i in n:
		var a := (pts[i] - pts[(i + n - 1) % n]).normalized()
		var b := (pts[(i + 1) % n] - pts[i]).normalized()
		var na := Vector2(-a.y, a.x) * sg
		var nb := Vector2(-b.y, b.x) * sg
		off.append((na + nb) / maxf(1.0 + na.dot(nb), 0.35))
	for i in n:
		var j := (i + 1) % n
		var ln := pts[i].distance_to(pts[j])
		if ln < 2.5:
			continue
		var k := rv.size()
		for q: Array in [[i, inset], [j, inset], [j, inset + 0.55], [i, inset + 0.55]]:
			var w: Vector2 = pts[q[0]] + off[q[0]] * float(q[1])
			rv.append(Vector3(w.x, y + 0.025, w.y))
			rn.append(Vector3.UP)
			rc.append(gc)
		if Buildings._front_normal(rv[k], rv[k + 1], rv[k + 2]).y > 0.0:
			ri.append_array([k, k + 1, k + 2, k, k + 2, k + 3])
		else:
			ri.append_array([k, k + 2, k + 1, k, k + 3, k + 2])


static func level(rf: Array, eave: float) -> bool:
	## Dachliste ohne Neigung: alle Ecken liegen auf Höhe der Traufe
	for k in range(1, rf.size(), 3):
		if absf(float(rf[k]) - eave) > 0.2:
			return false
	return true


static func flats(rf: Array, ref: float) -> Array:
	## Waagerechte Stücke eines vermessenen Dachs, nach Höhe zusammengefasst: [Höhe, Dreiecke, Fläche]
	var by := {}
	for t in range(0, rf.size() - 8, 9):
		var y := float(rf[t + 1])
		if absf(float(rf[t + 4]) - y) > 0.12 or absf(float(rf[t + 7]) - y) > 0.12:
			continue
		var a := Vector2(rf[t], rf[t + 2])
		var b := Vector2(rf[t + 3], rf[t + 5])
		var c := Vector2(rf[t + 6], rf[t + 8])
		var ar := absf((b - a).cross(c - a)) * 0.5
		if ar < 0.5:
			continue
		var key := roundi(y * 4.0)
		if not by.has(key):
			by[key] = [ref + y, [], 0.0]
		(by[key][1] as Array).append(PackedVector2Array([a, b, c]))
		by[key][2] += ar
	return by.values().filter(func(q: Array) -> bool: return float(q[2]) >= MIN_AREA)


static func furnish(bld: Buildings, p: Dictionary, e: Vector2, y: float, area: float, rings: Array, tris: Array, wall: Color) -> int:
	## Aufbauten in Reihen längs der Hauptachse. Die Fläche ist entweder ein Ring mit Löchern oder eine Liste von Dreiecken.
	if area < MIN_AREA or float(p["h"]) < 3.4:
		return 0
	var style: int = p["style"]
	var era: int = p["era"]
	var seed: float = p["seed"]
	var f := Vector2(-e.y, e.x)
	var polys: Array = []
	for r: Array in rings:
		var q := PackedVector2Array()
		for w in r:
			q.append(Vector2(w[0], w[1]))
		polys.append(q)
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for q: PackedVector2Array in (polys.slice(0, 1) if tris.is_empty() else tris):
		for w in q:
			var m := Vector2(w.dot(e), w.dot(f))
			lo = lo.min(m)
			hi = hi.max(m)
	var one := func(w: Vector2) -> bool:
		if tris.is_empty():
			for i in polys.size():
				if Geometry2D.is_point_in_polygon(w, polys[i]) != (i == 0):
					return false
			return true
		for t: PackedVector2Array in tris:
			if Geometry2D.point_is_inside_triangle(w, t[0], t[1], t[2]):
				return true
		return false
	var free := func(w: Vector2, r: float) -> bool:
		return one.call(w) and one.call(w + e * r) and one.call(w - e * r) and one.call(w + f * r) and one.call(w - f * r)
	var hall := style == 5 and era >= 8
	var office: bool = style == 4 or p["mono"] and era >= 8
	var step := 8.0 if hall else (10.5 if style == 2 else 7.5)
	var lane := 7.0 if hall else 5.2
	var nu := floori((hi.x - lo.x) / step)
	var nv := maxi(1, floori((hi.y - lo.y - 2.0) / lane))
	if nu < 1:
		return 0
	var cap := mini(MAX_PARTS + int(area / 300.0), 90)
	var thin := maxf(1.0, float(nu * nv) / (2.0 * float(cap)))   # sehr große Dächer: gleichmäßig ausdünnen statt vorn aufzuhören
	var done := 0
	var heads := 0
	for iu in nu:
		for iv in nv:
			if done >= cap:
				return done
			var h := FacadeRelief._h21(float(iu) * 1.31 + seed * 57.0, float(iv) * 2.17 + seed * 13.0)
			if h * thin > 1.0:
				continue
			h = fposmod(h * thin * 7.13, 1.0)
			var j := FacadeRelief._h11(h * 91.0 + seed)
			var w := e * (lo.x + (float(iu) + 0.5) * (hi.x - lo.x) / float(nu)) + f * (lo.y + (float(iv) + 0.5) * (hi.y - lo.y) / float(nv))
			if not hall:
				w += e * (j - 0.5) * 2.6 + f * (fposmod(j * 5.7, 1.0) - 0.5) * 1.6
			var at := Vector3(w.x, y, w.y)
			if hall:
				if h < 0.62 and free.call(w, 1.7):
					_put(bld, "dachkuppel", at, e, Vector3(1.5, 1.0, 2.4), DOME)
				elif h < 0.72 and free.call(w, 2.2):
					_put(bld, "dachgeraet", at, e, Vector3(3.0, 1.7, 2.0), SHEET)
				elif h < 0.86 and free.call(w, 0.8):
					_put(bld, "dachrohr", at, e, Vector3(1.6, 1.4, 1.6), SHEET)
				else:
					continue
			elif style == 2:
				# Plattenbau: gemauerte Lüfterköpfe über den Bädern, dazwischen Entlüftungsrohre, je Dach ein oder zwei Aufzugsköpfe
				if heads < 2 and float(p["h"]) > 20.0 and h < 0.16 and free.call(w, 2.6):
					_put(bld, "kamin", at, e, Vector3(4.2, 2.5, 3.4), Color(wall.r, wall.g, wall.b, 5.5 / 8.0))
					heads += 1
				elif h < 0.55 and free.call(w, 1.2):
					_put(bld, "kamin", at, e, Vector3(1.7, 0.95, 0.75), Color(0.52, 0.51, 0.49, 5.5 / 8.0))
				elif h < 0.85 and free.call(w, 0.7):
					_put(bld, "dachrohr", at, e, Vector3.ONE, SHEET)
				else:
					continue
			else:
				if h < (0.24 if office else 0.05) and free.call(w, 2.0):
					_put(bld, "dachgeraet", at, e, Vector3(lerpf(1.8, 3.2, j), lerpf(1.2, 1.8, j), lerpf(1.2, 1.9, j)), SHEET)
				elif heads < 1 and float(p["h"]) > 12.0 and h < 0.34 and free.call(w, 2.4):
					_put(bld, "kamin", at, e, Vector3(3.4, 2.1, 2.8), Color(wall.r, wall.g, wall.b, 1.5 / 8.0))
					heads += 1
				elif h < 0.50 and free.call(w, 1.1):
					_put(bld, "dachkuppel", at, e, Vector3(1.25, 1.0, 1.25), DOME)
				elif h < 0.88 and free.call(w, 0.6):
					_put(bld, "dachrohr", at, e, Vector3.ONE * lerpf(0.8, 1.3, j), SHEET)
				else:
					continue
			done += 1
	return done
