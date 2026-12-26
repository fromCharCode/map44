extends RefCounted
## Blasewitz, Dächer der Häuser aus der Karte: zwei Regeln gegen Messfehler der Laservermessung, nur innerhalb der Stadtteilgrenze und nur an Häusern ohne eigenes
## Modell und ohne Vorgabe (aussehen.json). Aufgerufen von blasewitz.gd als letzter Teil vor den Gebäuden: Erst dann sind die Häuser mit Modell herausgenommen,
## die Vorgaben eingetragen und die Gebäudeteile von jenseits der Kachelgrenze ergänzt (FacadeParts läuft nach dem Schritt daten).
##
## Regel A: Über niedrigen Nebengebäuden und Vorbauten steht oft ein Baum als Dach in den Daten, 8 m hoch auf 2,4 m Traufe. BuildingFix._garage staucht solche
##   Dächer schon, aber nur an Bauten, die als Garage oder Schuppen eingetragen sind. b["nebenbau"] = true nimmt die übrigen dazu (kind "yes" und andere).
## Regel B: b["dachkeil"] = 0 sagt dem Fassadenbau (Buildings._split_wedges), dass fensterlose Giebelkeile im Dachwerkstoff stehen sollen. Nach dem Bau steht
##   dort die Zahl der Dreiecke.
## Ein Haus mit Vorgabe nimmt an beiden Regeln teil, wenn in seiner aussehen.json "dachregel": 1 steht.

static var enabled := not OS.has_environment("MAP44_OHNE_BLASEWITZ_DACH")     # aus nur für Vergleichsbilder
# Grenze des Stadtteils (Statistische Stadtteile der Landeshauptstadt), auf 5 m vereinfacht, x und z im Wechsel
const GRENZE: PackedInt32Array = [3926, -935, 4009, -1279, 4015, -1320, 4000, -1328, 4022, -1409, 4212, -1373, 4528, -1293, 4660, -1254, 4840, -1183,
	4894, -1169, 5084, -1053, 5248, -916, 5319, -841, 5322, -814, 5425, -626, 5496, -440, 5515, -427, 5648, -137, 5837, 196, 5994, 515, 6145, 897,
	6078, 931, 6145, 1078, 6258, 1252, 6247, 1269, 6250, 1287, 6192, 1340, 6175, 1345, 6066, 1179, 5969, 979, 5832, 1143, 5872, 1178, 5621, 1557,
	5519, 1514, 5396, 1662, 5352, 1671, 5288, 1402, 5278, 1308, 5276, 1150, 5482, 596, 5435, 586, 5449, 553, 5351, 491, 5245, 403, 4779, 120,
	4773, 105, 4739, 113, 4738, 98, 4706, 79, 4562, 10, 4400, -47, 4369, 8, 4348, 1, 4351, -22, 4314, -31, 4313, -47, 4292, -60, 4273, -51,
	4252, -55, 4225, -62, 4225, -79, 4009, -119, 4017, -191, 4015, -310, 3892, -292, 3885, -297, 3894, -671]
# Regel A: höchstens so viele m² Grundfläche und so hohe Traufe, Dach ab HOCH Metern (Grenze von BuildingFix._garage) und über dem STEIL-fachen der kurzen Seite
const FLAECHE := 60.0
const TRAUFE := 3.2
const HOCH := 3.2
const STEIL := 0.8
const TURM := ["church", "chapel", "tower", "chimney", "bell_tower", "water_tower", "cathedral", "synagogue", "monument", "ruins", "bridge"]


static func vor(tile: Tile, _noise: Texture2D) -> void:
	if enabled:
		regeln(tile.city)


static func regeln(city: Dictionary) -> Vector2i:
	## Rückgabe: Zahl der Häuser mit dem Merkmal nebenbau und mit dem Merkmal dachkeil
	var grenze := PackedVector2Array()
	for i in range(0, GRENZE.size(), 2):
		grenze.append(Vector2(GRENZE[i], GRENZE[i + 1]))
	var flach := {}
	var haupt := {}                              # Häuser mit einem richtigen Hauptteil: An Garagen und Schuppen ist der blinde Putzgiebel echt
	var keile: Array = []
	for b: Dictionary in city["buildings"]:
		var ring: Array = b["rings"][0]
		if ring.size() < 3 or not b.get("roof") is Array or (b["roof"] as Array).size() < 9 or b["roof"][0] is Array or String(b.get("kind", "")) in TURM:
			continue
		if b.has("look") and int((b["look"] as Dictionary).get("dachregel", 0)) == 0:
			continue
		if not Geometry2D.is_point_in_polygon(Vector2(ring[0][0], ring[0][1]), grenze):
			continue
		var m2 := _flaeche(ring)
		if m2 < FLAECHE and float(b["eave"]) <= TRAUFE and not b.get("stacked", false) and not b.get("elev", false) and _zu_steil(b, ring):
			b["nebenbau"] = true
			flach[b["gid"]] = true
		if b.get("gables") is Array and (b["gables"] as Array).size() >= 11:
			keile.append(b)
			if m2 >= FLAECHE and float(b["eave"]) > TRAUFE:
				haupt[b["gid"]] = true
	for b: Dictionary in keile:
		if haupt.has(b["gid"]):
			b["dachkeil"] = 0
	return Vector2i(flach.size(), haupt.size())


static func _flaeche(ring: Array) -> float:
	var s := 0.0
	for i in ring.size():
		var q: Array = ring[(i + 1) % ring.size()]
		s += float(ring[i][0]) * float(q[1]) - float(q[0]) * float(ring[i][1])
	return absf(s) * 0.5


static func _zu_steil(b: Dictionary, ring: Array) -> bool:
	var eave := float(b["eave"])
	var rf: Array = b["roof"]
	var hoch := 0.0
	for i in range(1, rf.size(), 3):
		hoch = maxf(hoch, float(rf[i]) - eave)
	# kurze Seite: kleinste Breite quer zu einer der Kanten
	var kurz := INF
	for i in ring.size():
		var p := Vector2(ring[i][0], ring[i][1])
		var e := Vector2(ring[(i + 1) % ring.size()][0], ring[(i + 1) % ring.size()][1]) - p
		if e.length() < 0.8:
			continue
		var quer := e.orthogonal().normalized()
		var lo := INF
		var hi := -INF
		for q: Array in ring:
			var d := (Vector2(q[0], q[1]) - p).dot(quer)
			lo = minf(lo, d)
			hi = maxf(hi, d)
		kurz = minf(kurz, hi - lo)
	return hoch >= HOCH and hoch > STEIL * kurz
