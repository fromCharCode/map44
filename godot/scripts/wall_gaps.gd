class_name WallGaps
extends RefCounted
## Öffnungen in den Mauern der Karte. Mauerlinien und Straßen stammen aus verschiedenen Erfassungen: Grundstücksmauern laufen über
## Einfahrten hinweg, Stützmauern über Treppen, und breite Terrassenmauern stehen mit einer Seite auf der Fahrbahn. Seit die
## Mauern das Auto aufhalten, darf davon nichts im Weg stehen.
## Kreuzt eine Mauer eine Straße, Durchfahrt oder Treppe, bekommt sie dort eine Lücke. Läuft sie längs in der Fahrbahn, wird sie
## zur Straße hin schmaler; was dann noch hineinragt, bleibt ohne Kollision.

const G := 16.0
const ROAD := 0
const PASSAGE := 1
const STEPS := 2

var _grid := {}                      # Zelle -> [[a, b, ya, yb, halbe Breite, Art, Nummer]]
var _count := 0
var _terrain: Terrain


static func of(city: Dictionary, terrain: Terrain) -> WallGaps:
	var w := WallGaps.new()
	w._terrain = terrain
	for r: Dictionary in city.get("roads", []):
		if not r["bridge"] and not r.get("tunnel", false):
			w._line(r["pts"], float(r["width"]) * 0.5, ROAD)
	for p: Dictionary in city.get("passages", []):
		w._line(p["pts"], float(p["w"]) * 0.5, PASSAGE)
	for st: Dictionary in city.get("steps", []):
		var q: Array = st["pts"]
		if q.size() < 2:
			continue
		var pts: Array = []
		for v: Array in q:
			pts.append([v[0], v[1], NAN])
		# Antritt und Austritt 1,2 m weit frei
		var a := Vector2(q[0][0] - q[1][0], q[0][1] - q[1][1]).normalized() * 1.2
		var b := Vector2(q[-1][0] - q[-2][0], q[-1][1] - q[-2][1]).normalized() * 1.2
		pts[0] = [pts[0][0] + a.x, pts[0][1] + a.y, NAN]
		pts[-1] = [pts[-1][0] + b.x, pts[-1][1] + b.y, NAN]
		w._line(pts, clampf(float(st["width"]), 1.2, 8.0) * 0.5, STEPS)
	return w


func _line(pts: Array, half: float, kind: int) -> void:
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var r := Rect2(a, Vector2.ZERO).expand(b).grow(half + 2.0)
		var z := [a, b, float(pts[i][2]), float(pts[i + 1][2]), half, kind, _count]
		_count += 1
		for x in range(floori(r.position.x / G), floori(r.end.x / G) + 1):
			for y in range(floori(r.position.y / G), floori(r.end.y / G) + 1):
				var c := Vector2i(x, y)
				if not _grid.has(c):
					_grid[c] = []
				(_grid[c] as Array).append(z)


func cut(pts: Array) -> Array:
	## Mauerlinie in die Stücke zwischen den Öffnungen teilen
	var gaps: Array = []
	var s := 0.0
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var L := a.distance_to(b)
		if L < 0.01:
			continue
		var u := (b - a) / L
		var seen := {}
		var n := maxi(1, ceili(L / (G * 0.5)))
		for k in n + 1:
			var q := a.lerp(b, float(k) / n)
			for z: Array in _grid.get(Vector2i(floori(q.x / G), floori(q.y / G)), []):
				if seen.has(z[6]):
					continue
				seen[z[6]] = true
				var hit: Variant = Geometry2D.segment_intersects_segment(a, b, z[0], z[1])
				if hit == null:
					continue
				var v := ((z[1] as Vector2) - (z[0] as Vector2)).normalized()
				var sn := absf(u.cross(v))
				if sn < 0.4:
					continue                         # läuft fast längs: keine Einfahrt
				var h: Vector2 = hit
				if z[5] != STEPS:
					var y := lerpf(z[2], z[3], (z[0] as Vector2).distance_to(h) / maxf((z[0] as Vector2).distance_to(z[1]), 0.01))
					if absf(y - _terrain.height_at(h.x, h.y)) > 1.5:
						continue                     # Straße liegt dort über oder unter dem Gelände
				var w := (float(z[4]) + (0.05 if z[5] == STEPS else 0.35)) / sn
				var at := s + a.distance_to(h)
				gaps.append(Vector2(at - w, at + w))
		s += L
	if gaps.is_empty():
		return [pts]
	gaps.sort_custom(func(p: Vector2, q: Vector2) -> bool: return p.x < q.x)
	var out: Array = []
	var from := 0.0
	for g: Vector2 in gaps:
		if g.x - from > 0.6:
			out.append(_part(pts, from, g.x))
		from = maxf(from, g.y)
	if s - from > 0.6:
		out.append(_part(pts, from, s))
	return out


static func _part(pts: Array, s0: float, s1: float) -> Array:
	## Teil der Linie zwischen zwei Längen
	var out: Array = []
	var s := 0.0
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1])
		var b := Vector2(pts[i + 1][0], pts[i + 1][1])
		var L := a.distance_to(b)
		if L < 0.01:
			continue
		if s + L > s0 and s < s1:
			if out.is_empty():
				var p := a.lerp(b, clampf((s0 - s) / L, 0.0, 1.0))
				out.append([p.x, p.y])
			var q := a.lerp(b, clampf((s1 - s) / L, 0.0, 1.0))
			out.append([q.x, q.y])
		s += L
	return out


func room(p: Vector2, n: Vector2, want: float) -> float:
	## Wie weit eine breite Mauer von p aus in Richtung n reichen darf, ohne auf der Fahrbahn oder einer Treppe zu stehen
	var res := want
	for z: Array in _grid.get(Vector2i(floori(p.x / G), floori(p.y / G)), []):
		var d := Geometry2D.get_closest_point_to_segment(p, z[0], z[1]) - p
		var l := d.length()
		if l < 0.01 or d.dot(n) < l * 0.5:
			continue
		res = minf(res, maxf(l - float(z[4]) - (0.0 if z[5] == STEPS else 0.15), 0.28))
	return res


func blocks(p: Vector2, lo: float, hi: float) -> bool:
	## Steht dort ein Mauerstück zwischen den Höhen lo und hi auf einer Fahrbahn oder in einer Durchfahrt?
	for z: Array in _grid.get(Vector2i(floori(p.x / G), floori(p.y / G)), []):
		if z[5] == STEPS:
			continue
		var c := Geometry2D.get_closest_point_to_segment(p, z[0], z[1])
		if c.distance_to(p) >= float(z[4]):
			continue
		var y := lerpf(z[2], z[3], (z[0] as Vector2).distance_to(c) / maxf((z[0] as Vector2).distance_to(z[1]), 0.01))
		if hi > y + 0.12 and lo < y + 1.8:
			return true
	return false
