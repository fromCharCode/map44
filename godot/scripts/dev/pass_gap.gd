extends RefCounted
## Wie viel Platz bleibt zwischen zwei Wagen, die nebeneinander oder aneinander vorbei fahren?
## Gemessen wird zwischen den Hüllen in voller Breite und Länge, getrennt nach Gegenverkehr und Nachbarstreifen. Wer hintereinander
## fährt, zählt nicht. Auf Wunsch kommen Busse bestimmter Linien dazu (--buslines=61,333,400): Nach Fahrplan führe in der
## Messzeit manche Linie gar nicht.

const CLOSE := 0.3                           # darunter (m) sieht es wie eine Berührung aus
const EVERY := 15.0                          # s zwischen zwei zusätzlichen Bussen
const KINDS := ["zwei Pkw", "Bus oder Lkw und Pkw", "zwei Busse oder Lkw"]

var traffic: Traffic
var center := Vector2.ZERO
var radius := 320.0
var lines := PackedStringArray()
var best := {}                               # Art -> [Abstand, t, Ort, Beschreibung]
var met := {}                                # Paar -> kleinster Abstand
var kind_of := {}
var seen := {}                               # Bus -> Linie, sobald er im Umkreis war
var _next := 5.0
var _turn := 0
var _spots: Array = []                       # [Linie, Bogenlänge am Ort]
var placed := 0
var rail := {}                               # Straßenbahn und Wagen -> [Art, kleinster Abstand, t, Ort, Tempo Bahn, Tempo Wagen]
var passed := {}                             # beim Fahrgastwechsel rechts an der Bahn vorbeigefahren
var changes := {}                            # Halte mit Fahrgastwechsel
var halts := {}                              # Straßenbahn -> längster Stillstand abseits der Haltestelle


func setup() -> void:
	for ri in traffic.bus_routes.size():
		var r: Dictionary = traffic.bus_routes[ri]
		if not lines.has(String(r["ref"])):
			continue
		var pr := traffic.route_project(ri, center, 0.0, INF)
		if float(pr[1]) < 40.0:
			_spots.append([ri, float(pr[0])])
	print("BEGEGNUNG: %d Linienwege der Linien %s führen hier entlang" % [_spots.size(), ", ".join(lines)])


## Abwechselnd je Linie einen Bus außer Sicht einsetzen, der gleich vorbeikommt
func feed(t: float) -> void:
	if _spots.is_empty() or t < _next:
		return
	_next = t + EVERY
	for q in _spots.size():
		var sp: Array = _spots[(_turn + q) % _spots.size()]
		for d in [180.0, 220.0, 260.0, 300.0, 340.0, 380.0, 420.0]:
			if traffic._place_bus(sp[0], sp[1] - d, Vector3(center.x, 0.0, center.y), true):
				_turn = (_turn + q + 1) % _spots.size()
				placed += 1
				return


func sample(t: float) -> void:
	var near: Array = []
	for c in traffic.cars:
		var a := c as AICar
		var p := a.world_pos()
		if a.ghost_t > 0.0 or a.wrecked or Vector2(p.x, p.z).distance_to(center) > radius:
			continue
		near.append([a, p, hull(a, 0.0)])
		if a is BusCar and (a as BusCar).line >= 0:
			seen[a.uid] = String(traffic.bus_routes[(a as BusCar).line]["ref"])
	_trams(t, near)
	for i in near.size():
		var a: AICar = near[i][0]
		var fa := Vector2(-sin(a.heading), -cos(a.heading))
		for j in range(i + 1, near.size()):
			var b: AICar = near[j][0]
			if absf(near[i][1].y - near[j][1].y) > 2.5 or (near[i][1] as Vector3).distance_squared_to(near[j][1]) > 400.0:
				continue
			var fb := Vector2(-sin(b.heading), -cos(b.heading))
			var co := fa.dot(fb)
			if absf(co) < 0.8 or not _beside(near[i][2], near[j][2], fa):
				continue                         # quer zueinander zählt _check_overlaps
			var k: String = ("Gegenverkehr, " if co < 0.0 else "Nachbarstreifen, ") + KINDS[int(a.width > 2.3) + int(b.width > 2.3)]
			var g := gap(near[i][2], near[j][2])
			var key := "%s %d-%d" % ["g" if co < 0.0 else "n", mini(a.uid, b.uid), maxi(a.uid, b.uid)]
			met[key] = minf(met.get(key, INF), g)
			kind_of[key] = k
			if not best.has(k) or g < best[k][0]:
				best[k] = [g, t, near[i][1], "%.0f und %.0f km/h" % [a.speed * 3.6, b.speed * 3.6]]


## Straßenbahnen im Umkreis gegen dieselben Wagen
func _trams(t: float, near: Array) -> void:
	if traffic.trams == null:
		return
	for o in traffic.trams.trams:
		var tu := o as TramUnit
		if tu.dead or Vector2(tu.head_pos.x, tu.head_pos.z).distance_to(center) > radius:
			continue
		var id := tu.get_instance_id()
		halts[id] = maxf(halts.get(id, 0.0), tu.stands)
		if tu.boarding():
			changes["%d %d" % [id, int(tu.dist)]] = true
		for i in tu.bodies.size():
			var b := (tu.bodies[i] as Node3D).global_transform
			var f := Vector2(-b.basis.z.x, -b.basis.z.z).normalized()
			var c := Vector2(b.origin.x, b.origin.z)
			var side := Vector2(-f.y, f.x) * 1.3
			var ln := f * tu.sec_half[i]
			var h := PackedVector2Array([c + ln + side, c + ln - side, c - ln - side, c - ln + side])
			for n in near:
				var a: AICar = n[0]
				if absf(n[1].y - b.origin.y) > 3.0 or Vector2(n[1].x, n[1].z).distance_squared_to(c) > 400.0:
					continue
				var fa := Vector2(-sin(a.heading), -cos(a.heading))
				var co := fa.dot(f)
				var key := "%d %d" % [id, a.uid]
				var g := gap(h, n[2])
				if not rail.has(key) or g < float(rail[key][1]):
					rail[key] = ["längs" if co > 0.8 else ("entgegen" if co < -0.8 else "quer"), g, t, n[1], tu.speed, a.speed]
				var y := f.cross(Vector2(n[1].x, n[1].z) - c)
				if tu.boarding() and tu.dwell > 3.0 and co > 0.85 and a.speed > 1.0 and y > 1.8 and y < 8.0 and y < tu.island + 0.9:
					passed[key] = true


func report() -> void:
	var tr := {}
	for k in rail:
		var q: Array = rail[k]
		var s: Array = tr.get(q[0], [0, INF, null, 0])
		s[0] += 1
		if float(q[1]) <= 0.0:
			s[3] += 1
			print("  BAHN BERÜHRT WAGEN %s bei (%.0f, %.0f), t=%.0f, Bahn %.0f, Wagen %.0f km/h" % [q[0], q[3].x, q[3].z, q[2], q[4] * 3.6, q[5] * 3.6])
		if float(q[1]) < s[1]:
			s[1] = float(q[1])
			s[2] = q[3]
		tr[q[0]] = s
	for k in tr:
		print("BAHN, Wagen %s: %d Begegnungen, kleinster Abstand %.2f m, Berührungen %d" % [k, tr[k][0], tr[k][1], tr[k][3]])
	print("BAHN: %d Halte mit Fahrgastwechsel, dabei vorbeigefahren %d, längster Stillstand abseits der Haltestelle %.0f s" % [changes.size(), passed.size(), halts.values().max() if not halts.is_empty() else 0.0])
	var by := {}
	for u in seen:
		by[seen[u]] = int(by.get(seen[u], 0)) + 1
	print("BEGEGNUNGEN, Umkreis %.0f m: Linienbusse %s, davon %d zusätzlich eingesetzt" % [radius, by, placed])
	var ks := best.keys()
	ks.sort()
	for k in ks:
		var n := 0
		var c := 0
		for q in met:
			if kind_of[q] == k:
				n += 1
				c += 1 if met[q] < CLOSE else 0
		print("  %s: kleinster Abstand %.2f m bei (%.0f, %.0f), t=%.0f, %s · %d Begegnungen, %d unter %.1f m" % [k, best[k][0], best[k][2].x, best[k][2].z, best[k][1], best[k][3], n, c, CLOSE])


## Umriss des Wagens, je Seite um inset verkleinert
static func hull(c: AICar, inset: float) -> PackedVector2Array:
	var f := Vector2(-sin(c.heading), -cos(c.heading))
	var r := Vector2(-f.y, f.x) * (c.width * 0.5 - inset)
	var w := c.world_pos()
	var p := Vector2(w.x, w.z)
	var a := p + f * (c.front_ext - inset)
	var b := p - f * (c.rear_ext - inset)
	return PackedVector2Array([a + r, a - r, b - r, b + r])


## Überdecken sich die beiden in Längsrichtung?
static func _beside(a: PackedVector2Array, b: PackedVector2Array, f: Vector2) -> bool:
	var lo := [INF, INF]
	var hi := [-INF, -INF]
	for q in 4:
		lo[0] = minf(lo[0], a[q].dot(f))
		hi[0] = maxf(hi[0], a[q].dot(f))
		lo[1] = minf(lo[1], b[q].dot(f))
		hi[1] = maxf(hi[1], b[q].dot(f))
	return minf(hi[0], hi[1]) - maxf(lo[0], lo[1]) > 0.3


static func gap(a: PackedVector2Array, b: PackedVector2Array) -> float:
	if not Geometry2D.intersect_polygons(a, b).is_empty():
		return 0.0
	var r := INF
	for i in 4:
		for j in 4:
			r = minf(r, a[i].distance_to(Geometry2D.get_closest_point_to_segment(a[i], b[j], b[(j + 1) % 4])))
			r = minf(r, b[j].distance_to(Geometry2D.get_closest_point_to_segment(b[j], a[i], a[(i + 1) % 4])))
	return r
