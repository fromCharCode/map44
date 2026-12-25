class_name RailDecks
extends RefCounted
## Bahnbrücken der Kartendaten: Schotterbett über die ganze Breite.
##
## Der Kartenbau legte je Gleis nur einen schmalen Schotterstreifen auf das Deck und füllte den Rest mit Beton. Zwischen den
## Gleisen stand deshalb auf fast allen Bahndecks eine helle Platte. In Wirklichkeit liegt das Schotterbett zwischen den beiden
## Randkappen, frei bleibt nur der Dienstweg am Rand.
## An der Weißeritzmündung waren zusätzlich drei Bauwerke in einem Deck zusammengefasst; sie werden hier getrennt.

const EDGE := 1.1                                    # Randkappe mit Dienstweg
const SKIP := ["DESNATPU100048MW"]                   # Eisenbahn-Marienbrücke: eigener Aufbau
const LIFT := 0.03

## Weißeritz an der Bahnbrücke nach dem Luftbild 2024: ein einzelnes Gleis mit zwei Dienstwegen, daneben zwei Gleise in
## durchgehendem Schotter. Das dritte Gleis des alten Decks gehört auf den Damm (rail_dam.gd). [Ecken West-Nord, Ost-Nord, Ost-Süd,
## West-Süd, Breite der Randkappe]
const SPLIT := "DESNATPU100049FY"
const PARTS := [
	[Vector2(-2933.7, -1063.9), Vector2(-2911.6, -1053.1), Vector2(-2914.2, -1047.6), Vector2(-2936.4, -1058.4), 1.35],
	[Vector2(-2937.6, -1052.3), Vector2(-2912.8, -1035.9), Vector2(-2916.5, -1025.3), Vector2(-2941.8, -1042.1), 0.55]]
const DECK_Y := 3.59
const DECK_H := 1.15
const RAIL := ["steel", "#5a5552", 1.1]
## Uferwand unter dem westlichen Ende beider Decks, östlich steht die Stützmauer der Karte
const BANK := [[-2934.7, -1027.5], [-2934.5, -1036.0], [-2934.2, -1046.0], [-2933.6, -1056.0], [-2932.9, -1065.5]]


static func prepare(city: Dictionary, key: String) -> int:
	if key == "408_5656":
		_split(city)
	var n := 0
	for bm: Dictionary in city.get("bridge_meshes", []):
		if String(bm.get("id", "")) in SKIP or (bm.get("top_ballast", []) as Array).size() < 9 or (bm.get("top_conc", []) as Array).size() < 9:
			continue
		if not (bm.get("top", []) as Array).is_empty() or not (bm.get("top_walk", []) as Array).is_empty() or bm.has("own"):
			continue
		n += int(_widen(bm, city.get("rails", [])))
	return n


static func _split(city: Dictionary) -> void:
	var list: Array = city.get("bridge_meshes", [])
	var at := -1
	for i in list.size():
		if String(list[i].get("id", "")) == SPLIT:
			at = i
	if at < 0:
		return
	list.remove_at(at)
	city["bridge_rails"] = (city.get("bridge_rails", []) as Array).filter(func(r: Array) -> bool:
		var m := Vector2(float(r[0]) + float(r[2]), float(r[1]) + float(r[3])) * 0.5
		return absf(float(r[4]) - DECK_Y) > 0.05 or not Rect2(-2942.0, -1072.0, 31.0, 107.0).has_point(m))
	for k in PARTS.size():
		var c: Array = PARTS[k]
		var q: Array[Vector3] = []
		for i in 4:
			q.append(Vector3(c[i].x, DECK_Y, c[i].y))
		var e: float = c[4]
		var wn := (q[3] - q[0]).normalized() * e
		var en := (q[2] - q[1]).normalized() * e
		var inn: Array[Vector3] = [q[0] + wn, q[1] + en, q[2] - en, q[3] - wn]
		var up := Vector3(0, 0.16, 0)                 # Kappe steht über dem Schotter
		var down := Vector3(0, -DECK_H, 0)
		var bm := {"id": SPLIT + "_%d" % k, "own": true, "top": [], "top0": [], "top_conc": [], "top_ballast": [], "side": [], "bot": []}
		_quad(bm["top0"], q[0], q[1], q[2], q[3])
		_quad(bm["top_ballast"], inn[0], inn[1], inn[2], inn[3])
		_quad(bm["top_conc"], q[0] + up, q[1] + up, inn[1] + up, inn[0] + up)
		_quad(bm["top_conc"], inn[3] + up, inn[2] + up, q[2] + up, q[3] + up)
		_quad(bm["side"], inn[0] + up, inn[1] + up, inn[1], inn[0])
		_quad(bm["side"], inn[2] + up, inn[3] + up, inn[3], inn[2])
		_quad(bm["side"], q[1] + up, q[0] + up, q[0] + down, q[1] + down)
		_quad(bm["side"], q[3] + up, q[2] + up, q[2] + down, q[3] + down)
		_quad(bm["side"], q[0] + up, q[3] + up, q[3] + down, q[0] + down)
		_quad(bm["side"], q[2] + up, q[1] + up, q[1] + down, q[2] + down)
		_quad(bm["bot"], q[0] + down, q[3] + down, q[2] + down, q[1] + down)
		list.append(bm)
		for s: Array in [[q[0] + wn * (0.12 / e), q[1] + en * (0.12 / e)], [q[3] - wn * (0.12 / e), q[2] - en * (0.12 / e)]]:
			(city["bridge_rails"] as Array).append([s[0].x, s[0].z, s[1].x, s[1].z, DECK_Y + 0.16] + RAIL)
	if city.has("barriers"):
		(city["barriers"] as Array).append({"kind": "retaining_wall", "h": null, "pts": BANK.duplicate(true), "mat": "", "bridge": false})


static func _quad(out: Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	for p: Vector3 in [a, b, c, a, c, d]:
		out.append(p.x)
		out.append(p.y)
		out.append(p.z)


static func _outline(t: Array) -> PackedVector2Array:
	## Außenkante der Deckfläche aus den Dreiecken; leer, wenn sie aus mehreren Teilen besteht oder Löcher hat
	var next := {}
	var pos := {}
	var area := 0.0
	for i in range(0, t.size() - 8, 9):
		var p: Array[Vector2] = [Vector2(t[i], t[i + 2]), Vector2(t[i + 3], t[i + 5]), Vector2(t[i + 6], t[i + 8])]
		var f := (p[1] - p[0]).cross(p[2] - p[0])
		if absf(f) < 0.002:
			continue
		area += absf(f) * 0.5
		if f < 0.0:
			p = [p[0], p[2], p[1]]
		for k in 3:
			var a := Vector2i((p[k] * 50.0).round())
			var b := Vector2i((p[(k + 1) % 3] * 50.0).round())
			pos[a] = p[k]
			if next.has(b) and (next[b] as Dictionary).has(a):
				(next[b] as Dictionary).erase(a)
			else:
				if not next.has(a):
					next[a] = {}
				next[a][b] = true
	var best := PackedVector2Array()
	var most := 0.0
	while true:
		var start = null
		for a in next:
			if not (next[a] as Dictionary).is_empty():
				start = a
				break
		if start == null:
			break
		var loop := PackedVector2Array()
		var at: Vector2i = start
		for guard in 4000:
			var o: Dictionary = next.get(at, {})
			if o.is_empty():
				break
			var to: Vector2i = o.keys()[0]
			o.erase(to)
			loop.append(pos[at])
			at = to
			if at == start:
				break
		var s := absf(_area(loop))
		if s > most:
			most = s
			best = loop
	return best if absf(most - area) < area * 0.03 else PackedVector2Array()


static func _area(p: PackedVector2Array) -> float:
	var s := 0.0
	for i in p.size():
		s += p[i].cross(p[(i + 1) % p.size()])
	return s * 0.5


static func _tidy(p: PackedVector2Array) -> PackedVector2Array:
	## Punkte auf fast geraden Kanten weglassen: Die Kanten werden einzeln eingerückt
	var out := p.duplicate()
	var i := 0
	while i < out.size() and out.size() > 4:
		var a := out[(i + out.size() - 1) % out.size()]
		var b := out[(i + 1) % out.size()]
		if Geometry2D.get_closest_point_to_segment(out[i], a, b).distance_to(out[i]) < 0.12:
			out.remove_at(i)
			i = maxi(i - 1, 0)
		else:
			i += 1
	return out


static func _track_dir(rails: Array, m: Vector2) -> Vector2:
	var best := 30.0
	var dir := Vector2.ZERO
	for r: Dictionary in rails:
		var p: Array = r["pts"]
		for i in p.size() - 1:
			var a := Vector2(p[i][0], p[i][1])
			var b := Vector2(p[i + 1][0], p[i + 1][1])
			if minf(a.x, b.x) > m.x + best or maxf(a.x, b.x) < m.x - best or minf(a.y, b.y) > m.y + best or maxf(a.y, b.y) < m.y - best:
				continue
			var d := Geometry2D.get_closest_point_to_segment(m, a, b).distance_to(m)
			if d < best and a.distance_to(b) > 0.05:
				best = d
				dir = (b - a).normalized()
	return dir


static func _widen(bm: Dictionary, rails: Array) -> bool:
	var top: Array = bm.get("top0", [])
	if top.size() < 9:
		return false
	var o := _tidy(_outline(top))
	if o.size() < 4:
		return false
	if _area(o) < 0.0:
		o.reverse()
	# Längskanten rücken um die Randkappe ein, an den Enden läuft der Schotter durch
	var n := o.size()
	var lines: Array = []
	for i in n:
		var a := o[i]
		var b := o[(i + 1) % n]
		var t := (b - a).normalized()
		var dir := _track_dir(rails, (a + b) * 0.5)
		if dir == Vector2.ZERO:
			return false
		var e := EDGE if absf(t.dot(dir)) > 0.8 else 0.0
		lines.append([a + Vector2(-t.y, t.x) * e, t])
	var inner := PackedVector2Array()
	for i in n:
		var p: Array = lines[(i + n - 1) % n]
		var q: Array = lines[i]
		var hit = Geometry2D.line_intersects_line(p[0], p[1], q[0], q[1])
		if hit == null or (hit as Vector2).distance_to(o[i]) > 6.0:
			inner.append(q[0])
		else:
			inner.append(hit)
	var whole := absf(_area(o))
	var got := 0.0
	var tris: Array = []
	for part: PackedVector2Array in Geometry2D.intersect_polygons(o, inner):
		if Geometry2D.is_polygon_clockwise(part) != Geometry2D.is_polygon_clockwise(o):
			return false                             # Loch: eingerückte Kante überschlägt sich
		var idx := Geometry2D.triangulate_polygon(part)
		if idx.is_empty():
			return false
		got += absf(_area(part))
		for i in range(0, idx.size(), 3):
			var q := [idx[i], idx[i + 1], idx[i + 2]]
			if (part[q[1]] - part[q[0]]).cross(part[q[2]] - part[q[0]]) < 0.0:
				q.reverse()                              # Roads nimmt die Normale aus dem Umlauf
			for k: int in q:
				tris.append_array([part[k].x, _y(top, part[k]) + LIFT, part[k].y])
	if got < whole * 0.45 or got > whole * 1.001:
		return false
	bm["top_ballast"] = (bm["top_ballast"] as Array) + tris
	return true


static func _y(t: Array, p: Vector2) -> float:
	## Höhe der Deckfläche, außerhalb die des nächsten Dreiecks
	var best := INF
	var y := 0.0
	for i in range(0, t.size() - 8, 9):
		var a := Vector2(t[i], t[i + 2])
		var u := Vector2(t[i + 3], t[i + 5]) - a
		var w := Vector2(t[i + 6], t[i + 8]) - a
		var f := u.cross(w)
		if absf(f) < 0.002:
			continue
		var r := p - a
		var g := r.cross(w) / f
		var h := u.cross(r) / f
		var out := maxf(maxf(-g, -h), g + h - 1.0)
		if out < best:
			best = out
			y = float(t[i + 1]) + (float(t[i + 4]) - float(t[i + 1])) * g + (float(t[i + 7]) - float(t[i + 1])) * h
			if out <= 0.0:
				break
	return y
