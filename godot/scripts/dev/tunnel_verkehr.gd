extends RefCounted
## Verkehr in den Tunneln, Zusatz zum Verkehrsprüfstand: --tunnelzahl=1. Zählt je Röhre, wie viele verschiedene Fahrzeuge durchfahren, wie
## schnell sie sind, wer steht, und wie weit Räder und Fahrbahn auseinanderliegen (Höhe der Röhre aus city["tunnels"]).

var tubes := {}                  # Name + Richtung -> [Punkte, halbe Breite, gesehen {}, Tempo Summe, Zahl, steht, Höhenfehler]
var known := {}
var t := 0.0


func sample(tr: Traffic, world, dt: float) -> void:
	t += dt
	if t < 1.0:
		return
	t = 0.0
	for k in world.tiles:
		if known.has(k):
			continue
		known[k] = true
		for q in (world.tiles[k] as Tile).city.get("tunnels", []):
			var p: Array = q["pts"]
			var line := PackedVector3Array()
			for a in p:
				line.append(Vector3(a[0], a[2], a[1]))
			tubes["%s %s (%.0f, %.0f)" % [k, q.get("name", ""), p[0][0], p[0][1]]] = [line, float(q["w"]) * 0.5, {}, 0.0, 0, 0, PackedFloat32Array(), 0.0]
	var f := tr.flow
	for i in f.hi:
		if f.mode[i] == TrafficFlow.FLOW:
			var x := f.axles(i)
			_put(x[0], "f%d.%d" % [i, int(f.born[i] * 10.0)], f.v[i], INF)
	for c in tr.cars:
		var a := c as AICar
		_put(a.pos, "a%d" % a.uid, a.speed, a.pos.y)


func _put(p: Vector3, id: String, v: float, y: float) -> void:
	for k in tubes:
		var q: Array = tubes[k]
		var line: PackedVector3Array = q[0]
		if absf(p.x - line[0].x) > 2600.0 or absf(p.z - line[0].z) > 2600.0:
			continue
		var best := INF
		var h := 0.0
		for j in range(0, line.size(), 2):
			var d := Vector2(line[j].x - p.x, line[j].z - p.z).length_squared()
			if d < best:
				best = d
				h = line[j].y
		if best > float(q[1]) * float(q[1]) or absf(h - p.y) > 3.5:
			continue
		if not q[2].has(id):
			q[2][id] = true
		q[3] += v
		q[4] += 1
		if v < 0.5:
			q[5] += 1
		q[6].append(p.y - h)


func result() -> void:
	for k in tubes:
		var q: Array = tubes[k]
		var e: PackedFloat32Array = q[6]
		e.sort()
		print("TUNNEL %s: %d Fahrzeuge, Ø %.0f km/h, steht %.0f %%%s" % [k, q[2].size(), q[3] / maxf(q[4], 1) * 3.6, 100.0 * q[5] / maxf(q[4], 1), ", Höhe über der Achse %.2f bis %.2f m (Median %.2f)" % [e[0], e[e.size() - 1], e[e.size() / 2]] if e.size() > 0 else ""])
