extends RefCounted
## Prüfstand: Fußgänger auf der Fahrbahn. Schaut alle 0,5 s nach, wer im Umkreis einer Kreuzung auf einer Fahrbahn ist. Maßgeblich
## ist der Ort der Person, nicht ihr eigener Merker (on_road): Wer auf einem falsch liegenden Gehweg läuft, hält sich selbst nicht
## für jemanden auf der Fahrbahn.

const R := 90.0                  # weiter weg vereinfacht peds.gd das Verhalten (ab 110 m vom Spieler)
const EDGE := 0.3                # so nah am Bordstein gilt noch als Gehweg
const DRIVE := ["primary", "secondary", "tertiary", "residential", "unclassified", "primary_link", "secondary_link", "tertiary_link"]
const KINDS := ["am Überweg oder an der Ampel", "quert Hauptstraße ohne Überweg", "quert Nebenstraße ohne Überweg", "läuft längs auf der Fahrbahn"]

var center := Vector2.ZERO
var secs := 0.0
var samples := 0
var people := 0
var seen := {}                   # Person -> true
var hits := [0, 0, 0, 0]         # Beobachtungen je Art
var who := [{}, {}, {}, {}]      # Personen je Art
var spots := {}                  # Feld von 10 m -> Beobachtungen außerhalb von Überwegen
var _t := 0.0


## Straße, auf deren Fahrbahn der Punkt liegt. nearest() reicht nicht: Die nächste Achse kann eine schmale Nachbarstraße sein.
static func road_at(world: World, q: Vector2, margin: float) -> Array:
	for k in world.tiles:
		var ri: RoadIndex = (world.tiles[k] as Tile).road_index
		if ri == null:
			continue
		for cx in range(floori((q.x - 12.0) / RoadIndex.CELL), floori((q.x + 12.0) / RoadIndex.CELL) + 1):
			for cz in range(floori((q.y - 12.0) / RoadIndex.CELL), floori((q.y + 12.0) / RoadIndex.CELL) + 1):
				for seg in ri.cells.get(Vector2i(cx, cz), []):
					var road: Dictionary = ri.roads[seg[4]]
					if bool(road.get("bridge", false)) or not String(road["cls"]) in DRIVE:
						continue
					var a := Vector2(seg[0], seg[1])
					var b := Vector2(seg[2], seg[3])
					var hw := float(road["width"]) * 0.5 - margin
					if hw > 0.0 and Geometry2D.get_closest_point_to_segment(q, a, b).distance_squared_to(q) < hw * hw:
						return [road, (b - a).normalized()]
	return []


## Verschiebung vom Standort bis zum nächsten Punkt mindestens 2 m neben jeder Fahrbahn
static func beside(world: World, at: Vector3) -> Vector3:
	var p := Vector2(at.x, at.z)
	for r in range(2, 42, 2):
		for i in 16:
			var o := Vector2.from_angle(TAU * float(i) / 16.0) * float(r)
			if road_at(world, p + o, -2.0).is_empty():
				return Vector3(o.x, 0.0, o.y)
	return Vector3.ZERO


func sample(peds: Peds, delta: float) -> void:
	secs += delta
	_t -= delta
	if _t > 0.0 or peds == null:
		return
	_t = 0.5
	samples += 1
	for q in peds.peds:
		var p: Peds.Ped = q
		if p.dead or p.pos.distance_to(center) > R:
			continue
		var id := p.get_instance_id()
		people += 1
		seen[id] = true
		var hit := road_at(peds.world, p.pos, EDGE)
		if hit.is_empty():
			continue
		var kind := 1
		if p.on_road and (p.zebra != Vector2.INF or p.cross.get("sig") != null):
			kind = 0
		elif absf(p.hv.normalized().cross(hit[1])) < 0.5:
			kind = 3                                   # weniger als 30 Grad zur Fahrbahnachse
		elif String(hit[0]["cls"]) in ["residential", "unclassified"]:
			kind = 2
		hits[kind] += 1
		who[kind][id] = true
		if kind != 0:
			var c := Vector2i(floori(p.pos.x / 10.0), floori(p.pos.y / 10.0))
			spots[c] = int(spots.get(c, 0)) + 1


func report() -> void:
	var n := maxf(samples, 1.0)
	print("  FUSSGÄNGER %.0f s, bis %d m um (%.0f, %.0f): Ø %.1f Personen, %d verschiedene" % [secs, int(R), center.x, center.y, people / n, seen.size()])
	var out := {}
	for k in KINDS.size():
		print("    %-32s Ø %.2f zugleich, %d Personen" % [KINDS[k], hits[k] / n, (who[k] as Dictionary).size()])
		if k > 0:
			out.merge(who[k])
	print("    außerhalb von Überwegen zusammen %d Personen, Ø %.2f zugleich" % [out.size(), (hits[1] + hits[2] + hits[3]) / n])
	var ks := spots.keys()
	ks.sort_custom(func(a, b): return spots[a] > spots[b])
	for c in ks.slice(0, 6):
		print("    Stelle (%d, %d): %d Beobachtungen" % [c.x * 10 + 5, c.y * 10 + 5, spots[c]])
