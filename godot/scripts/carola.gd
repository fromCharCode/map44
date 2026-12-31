class_name Carola
extends Node3D
## Königin-Carola-Brücke von 1892 bis 1895 (Hermann Klette) an der Stelle der abgebrochenen Brücke von 1971. Modell und Maße:
## tools/blender/carola/ (bruecke.py baut die Netze, netz.py Straßen und Verkehrsnetz, boden.py ist die Vorlage für level()).
##
## AN = false stellt den heutigen Zustand her (nur Fluss und Ufer): attach() und level() kehren dann sofort zurück, die
## Kartendaten sind nie verändert.
## Aufrufe: attach() in tile.gd vor dem Gelände, level() in terrain.gd (_level_steps).
##
## Brückensystem: s = Weg auf der Achse nach Norden (0 am Rathenauplatz zwischen den Sandsteingruppen), t = Meter rechts davon.
## Modellsystem der Netze: Ursprung in Strommitte (s 305,4), x = t, -z = s auf der Geraden; die Bögen stecken in den Netzen.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const RoadFix := preload("res://scripts/road_fix.gd")

const AN := true                 # historische Brücke an oder aus
const PAVILLONS := true          # die vier Pavillons auf den Uferpfeilern standen 1895 nur als Probe
const MASTEN := true             # ebenso die vier Masten auf den Strompfeilern

const KACHEL := "412_5656"
const DIR := "res://assets/models/carola/"
const DATEN := "res://assets/bruecken/carola.json"
const NETZ := "res://assets/bruecken/carola_netz.json"
const BAND := [70.0, 170.0, 560.0]        # Wechsel nah, mittel, fern, weit: Abstand zur Mitte der Zone (24 m)
const ZONE := 24.0
const KLEIN := [34.0, 110.0, 700.0]       # Baluster, Pfosten, Konsolen: nah, mittel, fern bis
const GROSS := {"PAV": [55.0, 160.0, 4000.0], "MAST": [55.0, 160.0, 4000.0], "TURM": [55.0, 160.0, 4000.0], "LAMPE": [45.0, 130.0, 1200.0],
	"FELD": [30.0, 75.0, 1200.0], "UHR": [60.0, 170.0, 900.0], "WETTER": [60.0, 170.0, 900.0], "NIET": [26.0, 0.0, 0.0],
	"KART": [50.0, 150.0, 900.0], "GKAR": [50.0, 150.0, 900.0], "SCHL": [50.0, 150.0, 900.0], "GKON": [34.0, 100.0, 500.0],
	"ELBE": [45.0, 140.0, 3000.0], "DRESDA": [45.0, 140.0, 3000.0], "WILD": [45.0, 140.0, 3000.0], "RUHE": [45.0, 140.0, 3000.0]}
const REIHE_ALT := "void vertex() {\n"
const REIHE_NEU := "void vertex() {\n\tvec2 ort_ = floor(MODEL_MATRIX[3].xz * 8.0 + 0.5);\n\tUV.x += floor(hash21(ort_) * 60.0) * 1.35;\n\tUV.y += floor(hash21(ort_ + 7.0) * 9.0) * 0.61;\n"
## Einzelne Baluster zwischen helleren sollen dunkler sein, aber nicht schwarz: oberhalb von 0,6 steigt der Patinagrad flacher
const PATINA_ALT := "\tvec3 col = p < 0.5 ?"
const PATINA_NEU := "\tp = min(p, 0.60 + 0.30 * (p - 0.60));\n\tvec3 col = p < 0.5 ?"
## Kollision der Figurengruppen: [Größe, Mitte] im Netz der Gruppe
const SOCKEL_BLOCK := [[Vector3(3.6, 0.75, 2.16), Vector3(0.0, -1.45, 0.0)], [Vector3(2.5, 1.1, 1.5), Vector3(0.0, -0.55, 0.0)], [Vector3(2.6, 2.6, 1.2), Vector3(0.0, 1.3, 0.0)]]
const SOCKEL_KANZEL := [[Vector3(3.0, 1.72, 1.3), Vector3(0.0, -0.86, -0.75)], [Vector3(5.8, 1.72, 1.6), Vector3(0.0, -0.86, 0.35)], [Vector3(4.2, 1.72, 1.4), Vector3(0.0, -0.86, 1.7)], [Vector3(2.0, 3.6, 1.4), Vector3(0.0, 1.8, 0.0)]]
const SOCKEL := {"WILD": SOCKEL_BLOCK, "RUHE": SOCKEL_BLOCK, "ELBE": SOCKEL_KANZEL, "DRESDA": SOCKEL_KANZEL}
const GEH := 0.11                # Gehweg über der Fahrbahn in der Achse
const BORD := 0.085              # Oberkante des Granitbords über der Fahrbahn in der Achse
const PLATZ := 2.86              # heutige Höhe des Carolaplatzes hinter dem Damm von 1971
const S_ANFANG := -20.0          # erste Zeile der Achse
## Zwei Wege am Terrassenufer liefen in die Brücke. Neuer Verlauf [x, z, y] zwischen zwei Punkten der Karte: der Einbahnweg durch den
## Rundbogendurchlass der Rampe (s 139) statt gegen die Mauer bei s 134, die Zufahrt zum Kai außen um den Zwischenpfeiler (s 187)
const UMWEGE := {
	26071708: [[1172.47, -275.37, -2.47], [1184.0, -275.95, -2.45], [1190.6, -275.8, -2.45], [1199.0, -275.55, -2.45], [1207.6, -275.3, -2.45],
		[1216.0, -275.1, -2.44], [1224.6, -274.9, -2.4], [1236.0, -274.1, -2.27], [1254.41, -272.55, -2.09]],
	243667669: [[1218.76, -313.95, -2.97], [1219.2, -317.16, -3.02], [1220.05, -320.51, -3.1], [1220.97, -322.82, -3.15], [1221.18, -324.98, -3.2], [1220.57, -327.07, -3.27], [1219.04, -329.15, -3.35], [1217.09, -331.16, -3.43], [1215.52, -332.71, -3.48]],
}
## Farben und Kennwerte für ElbBridges.material
const STOFF := {"file": "carola", "steel": "#3b444b", "steel2": "#7d8a90", "rail": "#2c3538", "field": 2.68, "bars": "zier",
	"rod": [0.2233, 0.026, 0.026, 0.17, 0.15], "panel": Vector3(0.11, 1.09, 0.55), "bounce": 0.24}

static var _achse: Array = []

var _tile: Tile
var _heads: Array[Vector3] = []
var _belag: Belag                          # Bodenmaske und Grünflächen, bis alles eingehängt ist
var _boden: Terrain                        # Gelände, auf das im ersten Bild noch die Borde kommen
var _pflege := ""                          # Pflegekarte der Kachel mit den Grünflächen als Zieranlage
var _rasen: Image                          # Bodenklassen der Kachel mit den Grünflächen beider Brückenköpfe
var _head_kinds := PackedByteArray()
var _zeiger: Array = []                   # [Knoten, Lage ohne Drehung, großer Zeiger]
var _minute := -1


static func _netz() -> Dictionary:
	var js = JSON.parse_string(FileAccess.get_file_as_string(NETZ))
	if not js is Dictionary:
		return {}
	_achse = js["achse"]
	return js


static func station(x: float, z: float) -> Vector2:
	## (s, t) eines Punkts; außerhalb der Achse wird sie gerade verlängert
	var n := _achse.size()
	var s := clampf((_achse[0][1] - z) / (float(_achse[0][1]) - float(_achse[n - 1][1])) * (n - 1), 0.0, n - 1.0)
	for k in 4:
		var a: Array = _achse[clampi(roundi(s), 0, n - 1)]
		s = roundf(clampf(s, 0.0, n - 1.0)) + (x - float(a[0])) * float(a[2]) - (z - float(a[1])) * float(a[3])
	var a: Array = _achse[clampi(roundi(s), 0, n - 1)]
	var d := Vector2(x - float(a[0]), z - float(a[1]))
	return Vector2(clampf(roundf(s), 0.0, n - 1.0) + d.x * float(a[2]) - d.y * float(a[3]) + S_ANFANG, d.x * float(a[3]) + d.y * float(a[2]))


## Umkehrung von station(): Punkt (x, z) an der Station s, t Meter neben der Achse
static func ort(s: float, t: float) -> Vector2:
	var a: Array = _achse[clampi(roundi(s - S_ANFANG), 0, _achse.size() - 1)]
	var d := s - S_ANFANG - roundf(s - S_ANFANG)
	return Vector2(float(a[0]) + float(a[3]) * t + float(a[2]) * d, float(a[1]) + float(a[2]) * t - float(a[3]) * d)


static func fahrbahn(s: float) -> float:
	var f := clampf(s - S_ANFANG, 0.0, _achse.size() - 1.001)
	return lerpf(_achse[int(f)][4], _achse[int(f) + 1][4], f - int(f))


static func attach(tile: Tile) -> void:
	if not AN or tile.key != KACHEL or not ResourceLoader.exists(DIR + "strom.glb"):
		return
	var netz := _netz()
	var daten = JSON.parse_string(FileAccess.get_file_as_string(DATEN))
	if netz.is_empty() or not daten is Dictionary:
		push_warning("Carolabrücke: Daten fehlen")
		return
	var belag := Belag.new(tile.city, netz)
	_strassen(tile.city, netz)
	_verkehr(tile.city.get("graph", {}), netz)
	_raeumen(tile.city, netz)
	tile.city["_fix"] = (tile.city.get("_fix", []) as Array) + [belag, belag.frei]       # malt nach RoadFix in dieselbe Bodenmaske
	_ampel(tile.city, netz)
	var b := Carola.new()
	b.name = "Carolabruecke"
	b._tile = tile
	b._belag = belag
	b._pflege = _pflegekarte(belag, Tile.center_of(tile.e_km, tile.n_km), Tile.SIZE)
	var klasse := DataPaths.file("tiles/%s/%s" % [KACHEL, Terrain.BAKED["s1"]])
	if FileAccess.file_exists(klasse):
		b._rasen = belag.rasen(ResourceLoader.load(klasse, "Image", ResourceLoader.CACHE_MODE_IGNORE) as Image,
			Tile.center_of(tile.e_km, tile.n_km) - Vector2.ONE * Tile.SIZE * 0.5, Tile.SIZE)
	tile._mods.append(b)
	b._bauen(daten)


# --- Kartendaten im Speicher ------------------------------------------------------------------------------------------------

static func _strassen(city: Dictionary, netz: Dictionary) -> void:
	var weg := {}
	for i in netz["weg"]:
		weg[int(i)] = true
	var einbahn: Array = (netz["einbahn"] as Array).map(func(i) -> int: return int(i))
	city["roads"] = (city["roads"] as Array).filter(func(r: Dictionary) -> bool: return not weg.has(int(r["id"])))
	for r: Dictionary in city["roads"]:
		if UMWEGE.has(int(r["id"])):
			r["pts"] = _umweg(int(r["id"]), r["pts"])
		if int(r["id"]) in einbahn:
			r.merge({"oneway": 1, "lanes": 1, "nomv": false, "cls": "secondary", "speed": 50.0}, true)
		for k: Array in netz["kuerzen"]:
			if int(r["id"]) == int(k[0]):
				r["pts"] = (r["pts"] as Array).slice(0, int(k[1]))
	(city["roads"] as Array).append_array(netz["strassen"])


static func _umweg(id: int, pts: Array) -> Array:
	var neu: Array = UMWEGE[id]
	var an := func(p: Array, q: Array) -> bool: return Vector2(p[0] - q[0], p[1] - q[1]).length() < 0.2
	var i := pts.find_custom(an.bind(neu[0]))
	var j := pts.find_custom(an.bind(neu[-1]))
	return pts.slice(0, i) + neu.duplicate(true) + pts.slice(j + 1) if i >= 0 and j > i else pts


static func _verkehr(graph: Dictionary, netz: Dictionary) -> void:
	## Die Kanten kommen hinten an, damit die Nummern der Karte gültig bleiben
	if graph.is_empty():
		return
	var edges: Array = graph["edges"]
	var nodes: Array = graph["nodes"]
	if edges.size() != int(netz["n_kanten"]) or nodes.size() != int(netz["n_knoten"]):
		push_warning("Carolabrücke: Verkehrsnetz der Karte hat sich geändert, netz.py neu rechnen")
		return
	var by_id := {}
	for n: Dictionary in nodes:
		by_id[int(n["id"])] = n
	for i in netz["kanten_einbahn"]:
		(edges[int(i)] as Dictionary).merge({"oneway": 1, "lanes": 1, "cls": "secondary", "speed": 50.0}, true)
	for k: Array in netz["kuerzen"]:
		for e: Dictionary in edges:
			if int(e["wid"]) == int(k[0]):
				e["pts"] = (e["pts"] as Array).slice(0, int(k[1]))
				var q: Array = e["pts"][-1]
				by_id[int(e["b"])]["pos"] = [q[0], q[2], q[1]]
				e["len"] = RoadFix._length(RoadFix._flat(e["pts"]))
	for e: Dictionary in edges:
		if UMWEGE.has(int(e["wid"])):
			e["pts"] = _umweg(int(e["wid"]), e["pts"])
			e["len"] = RoadFix._length(RoadFix._flat(e["pts"]))
	edges.append_array(netz["kanten"])
	nodes.append_array(netz["knoten"])
	for a: Array in netz["app_weg"]:
		var n: Dictionary = by_id[int(a[0])]
		n["app"] = (n["app"] as Array).filter(func(x: Array) -> bool: return int(x[0]) != int(a[1]) or int(x[1]) != int(a[2]))
	for a: Array in netz["vorfahrt"]:
		for x: Array in by_id[int(a[0])]["app"]:
			if int(x[0]) == int(a[1]):
				x[3] = int(a[2])
	for a: Array in netz["app"]:
		(by_id[int(a[0])]["app"] as Array).append(a[1])



static func _ampel(city: Dictionary, netz: Dictionary) -> void:
	## Der Mast an der früheren Ausfahrt der Westfahrbahn entfällt, einer an der Haltelinie nördlich der Brücke kommt dazu
	var weg := Vector2(netz["mast_weg"][0], netz["mast_weg"][1])
	city["signal_heads"] = (city.get("signal_heads", []) as Array).filter(func(h: Array) -> bool: return Vector2(h[0], h[1]).distance_to(weg) > 1.0) + [netz["mast"]]


static func _frei(x: float, z: float, mehr: float) -> bool:
	## liegt der Punkt außerhalb von Brücke, Treppen und neuen Fahrbahnen?
	if x < 1080.0 or x > 1270.0 or z > -100.0 or z < -745.0:
		return true
	var q := station(x, z)
	var t := absf(q.y)
	if q.x > -4.0 and q.x < 505.0 and t < 9.0 + mehr:
		return false
	if q.x > 136.0 and q.x < 172.0 and t < 13.0 + mehr:            # Freitreppe Altstadt
		return false
	if (absf(q.x - 215.5) < 5.0 or absf(q.x - 274.65) < 4.0 or absf(q.x - 336.15) < 4.0 or absf(q.x - 395.35) < 5.0) and t < 18.0 + mehr:
		return false
	return not (q.x > 484.0 and q.x < 499.0 and t < 31.5 + mehr)       # Flügelmauern und Treppen Neustadt


static func _raeumen(city: Dictionary, netz: Dictionary) -> void:
	var bahnen: Array = []
	for r: Dictionary in netz["strassen"]:
		if not bool(r["bridge"]):
			bahnen.append([RoadFix._flat(r["pts"]), float(r["width"]) * 0.5])
	var frei := func(x: float, z: float, mehr: float) -> bool:
		if not _frei(x, z, mehr):
			return false
		if x < 1080.0 or x > 1270.0 or z > -100.0 or z < -745.0:
			return true
		return not bahnen.any(func(b: Array) -> bool: return RoadFix._dist(b[0], Vector2(x, z)) < float(b[1]) + minf(mehr, 1.0))
	for k: Array in [["trees", 3.5], ["lamps", 0.6], ["parked", 2.0], ["props", 0.5], ["manholes", 0.3], ["grates", 0.3], ["signals", 0.3], ["tram_poles", 0.5]]:
		if city.has(k[0]):
			city[k[0]] = (city[k[0]] as Array).filter(func(q: Array) -> bool: return frei.call(float(q[0]), float(q[1]), float(k[1])))
	var life: Dictionary = city.get("life", {})
	for key: String in ["furniture", "litter", "signs"]:
		if life.get(key) is Array:
			life[key] = (life[key] as Array).filter(func(q) -> bool:
				return not (q is Array and q.size() > 2 and (q[1] is float or q[1] is int) and (q[2] is float or q[2] is int)) or frei.call(float(q[1]), float(q[2]), 0.6))
	if life.get("furniture") is Array:                    # Bauzaunfelder rund um die Abrissstelle am Carolaplatz
		life["furniture"] = (life["furniture"] as Array).filter(func(f: Array) -> bool:
			if String(f[0]) != "construction_fence":
				return true
			var q := station(float(f[1]), float(f[2]))
			return q.x < 440.0 or q.x > 612.0 or absf(q.y) > 40.0)
	if life.get("monuments") is Array:                    # „Ruhige Elbe; Bewegte Elbe“: die beiden Gruppen stehen jetzt als Modell am Altstädter Kopf
		life["monuments"] = (life["monuments"] as Array).filter(func(m: Array) -> bool: return frei.call(float(m[1]), float(m[2]), 1.0))
	for n: Array in life.get("names", []):                # Straßenschilder rücken seitlich aus der neuen Fahrbahn
		var q := station(float(n[0]), float(n[1]))
		var a: Array = _achse[clampi(roundi(q.x - S_ANFANG), 0, _achse.size() - 1)]
		var aus := Vector2(float(a[3]), float(a[2])) * (1.0 if q.y >= 0.0 else -1.0)
		for i in 24:
			if frei.call(float(n[0]), float(n[1]), 0.4):
				break
			n[0] = float(n[0]) + aus.x * 0.5
			n[1] = float(n[1]) + aus.y * 0.5
	city["steps"] = (city.get("steps", []) as Array).filter(func(b: Dictionary) -> bool:
		return (b["pts"] as Array).all(func(q: Array) -> bool: return frei.call(float(q[0]), float(q[1]), 0.0)))
	# Zäune quer über die Trasse oder eine Fahrbahn daneben gehören zur Abrissstelle und entfallen ganz, Mauern und Hecken werden an
	# der Trasse unterbrochen
	var feld := Rect2(1080, -745, 190, 645)
	var wege: Array = []
	for r: Dictionary in city["roads"]:
		if not bool(r["bridge"]) and String(r["cls"]) != "service":
			var w := RoadFix._flat(r["pts"])
			for i in w.size() - 1:
				if feld.has_point(w[i]) or feld.has_point(w[i + 1]):
					wege.append([w[i], w[i + 1]])
	var sperrt := func(p: Array) -> bool:
		for i in p.size() - 1:
			var a := Vector2(p[i][0], p[i][1])
			var b := Vector2(p[i + 1][0], p[i + 1][1])
			for w: Array in wege:
				if Geometry2D.segment_intersects_segment(a, b, w[0], w[1]) != null:
					return true
		return false
	var bleibt: Array = []
	for b: Dictionary in city.get("barriers", []):
		var zug: Array = []
		var stueck: Array = []
		var quer := false
		var p: Array = b["pts"]
		if String(b.get("kind", "")) == "fence" and sperrt.call(p):
			continue
		# Zwei Mauern begleiteten östlich die Auffahrt von 1971, auf dem eingeebneten Vorplatz stünden sie frei im Rasen
		if String(b.get("kind", "")) == "wall" and p.all(func(v: Array) -> bool:
				var q := station(v[0], v[1])
				return q.x > 505.0 and q.x < 575.0 and absf(q.y) < 36.0):
			continue
		var mauer := String(b.get("kind", "")) == "retaining_wall"
		for i in p.size():
			var n := 1 if i == p.size() - 1 else maxi(1, ceili(Vector2(p[i][0], p[i][1]).distance_to(Vector2(p[i + 1][0], p[i + 1][1]))))
			for j in n:
				var v := Vector2(p[i][0], p[i][1])
				if n > 1:
					v = v.lerp(Vector2(p[i + 1][0], p[i + 1][1]), float(j) / n)
				# Die Kaimauer am Terrassenufer (landings.gd) läuft 4 m vor dem Uferpfeiler unter dem Bogen durch
				if frei.call(v.x, v.y, 0.4) or (mauer and absf(station(v.x, v.y).x - 225.0) < 5.0):
					if j == 0 or stueck.is_empty():
						stueck.append([v.x, v.y])
					elif stueck.size() > 1 and stueck[-1].size() == 3:
						stueck[-1] = [v.x, v.y, 0]
					else:
						stueck.append([v.x, v.y, 0])
				else:
					quer = true
					if stueck.size() > 1:
						zug.append(stueck)
					stueck = []
		if not quer:
			bleibt.append(b)
			continue
		if String(b.get("kind", "")) == "fence":
			continue
		if stueck.size() > 1:
			zug.append(stueck)
		for z: Array in zug:
			var c := b.duplicate()
			c["pts"] = z.map(func(v: Array) -> Array: return [v[0], v[1]])
			bleibt.append(c)
	city["barriers"] = bleibt


## Bodenmaske: gleiche Aufrufe wie ein Eintrag von RoadFix (terrain.gd malt alle Einträge aus city["_fix"])
class Frei:
	extends RefCounted
	## Nach dem Malen legt Terrain vorgerechnete Kantenrampen der Kartenwege über die Bodenmaske, ausgenommen in den Bändern, die ein
	## Eintrag nennt (RoadFix.free_paths). Hier stehen als Bänder alle von Belag gemalten Bildpunkte, je Meterzeile ein Strich
	var _old: Array = []
	var _new: Array = []
	var _box := Rect2i(1080, -745, 190, 645)
	var _punkte := PackedByteArray()

	func _paint(_mask: Image, _o: Vector2, _f: float) -> void:
		for z in _box.size.y:
			var von := -1
			for x in _box.size.x + 1:
				var da := x < _box.size.x and _punkte[z * _box.size.x + x] == 1
				if da and von < 0:
					von = x
				elif not da and von >= 0:
					var a := Vector2(_box.position) + Vector2(von + 0.5, z + 0.5)
					_old.append([PackedVector2Array([a, a + Vector2(x - 1 - von, 0.0)]), -0.55, false])
					von = -1
		_punkte = PackedByteArray()

	func _rows(o: Vector2, f: float, _last: Vector2i) -> Array:
		var a := (Vector2(_box.position) - o) * f
		return range(_box.size.y * f).map(func(z: int) -> Vector3i: return Vector3i(int(a.y) + z, int(a.x), int(a.x + _box.size.x * f)))

	func merken(p: Vector2) -> void:
		if _punkte.is_empty():
			_punkte.resize(_box.size.x * _box.size.y)
		var q := Vector2i(p.floor()) - _box.position
		if q.x >= 0 and q.y >= 0 and q.x < _box.size.x and q.y < _box.size.y:
			_punkte[q.y * _box.size.x + q.x] = 1


class Belag:
	extends RefCounted
	const GEHWEG := 3.2
	## Grünflächen am Altstädter und am Neustädter Kopf, begrenzt von den Gehwegen der Karte (x, z)
	static var RASEN: Array[PackedVector2Array] = [
		PackedVector2Array([Vector2(1182.2, -256.5), Vector2(1182.2, -241.2), Vector2(1186.0, -241.2), Vector2(1186.0, -234.2),
			Vector2(1194.0, -232.4), Vector2(1195.4, -230.5), Vector2(1192.5, -220.0), Vector2(1189.8, -210.0), Vector2(1187.4, -200.0),
			Vector2(1184.8, -190.0), Vector2(1182.2, -180.0), Vector2(1179.2, -170.0), Vector2(1175.8, -160.0), Vector2(1173.4, -154.0),
			Vector2(1171.6, -144.0), Vector2(1172.3, -139.5), Vector2(1186.0, -135.2), Vector2(1200.0, -130.2), Vector2(1211.0, -126.4),
			Vector2(1217.0, -124.3), Vector2(1221.5, -122.6), Vector2(1227.0, -134.0), Vector2(1227.8, -137.5), Vector2(1228.3, -149.0),
			Vector2(1229.2, -160.0), Vector2(1231.1, -171.0), Vector2(1231.7, -182.0), Vector2(1233.1, -204.0), Vector2(1233.3, -226.0),
			Vector2(1233.2, -238.5), Vector2(1237.7, -239.5), Vector2(1237.7, -256.5)]),
		PackedVector2Array([Vector2(1101.4, -720.8), Vector2(1110.0, -721.4), Vector2(1128.0, -721.4), Vector2(1140.0, -720.7),
			Vector2(1155.0, -719.7), Vector2(1168.0, -718.6), Vector2(1171.6, -717.8), Vector2(1170.4, -700.0), Vector2(1169.2, -683.0),
			Vector2(1168.9, -655.0), Vector2(1168.4, -644.0), Vector2(1167.5, -636.0), Vector2(1121.0, -636.0), Vector2(1119.0, -648.0),
			Vector2(1117.0, -660.0), Vector2(1113.8, -675.2), Vector2(1115.6, -676.0), Vector2(1112.0, -690.0), Vector2(1109.0, -700.0),
			Vector2(1104.5, -713.0)])]
	var _old: Array = []                       # entfallende Fahrbahnen: [Punkte, halbe Breite, Brücke]
	var _new: Array = []                       # neue Fahrbahnen
	var _rest: Array = []                      # Straßen und Wege der Karte, die bleiben
	var _fahr: Array = []                      # davon die Fahrbahnen
	var _umwege: Array = []                    # verlegte Wege (UMWEGE): je [Kennung, bisheriges Band, neues Band]
	## Grünflächen ohne Gehwege, Postamente und Vorplatz, die Ränder in Stücken bis 1 m. fest: je Stück 1, wenn außen Belag liegt
	var flaechen: Array[PackedVector2Array] = []
	var fest: Array[PackedByteArray] = []
	var frei := Frei.new()
	var _box := Rect2(1080, -745, 190, 645)

	func _init(city: Dictionary, netz: Dictionary) -> void:
		var weg: Array = (netz["weg"] as Array).map(func(i) -> int: return int(i))
		for r: Dictionary in city["roads"]:
			var p := RoadFix._flat(r["pts"])
			var bb := Rect2(p[0], Vector2.ZERO)
			for x in p:
				bb = bb.expand(x)
			if not bb.grow(10.0).intersects(_box) or bool(r["bridge"]):
				continue
			if UMWEGE.has(int(r["id"])):
				_umwege.append([int(r["id"]), [[p, float(r["width"]) * 0.5]], [[RoadFix._flat(Carola._umweg(int(r["id"]), r["pts"])), float(r["width"]) * 0.5]]])
			for k: Array in netz["kuerzen"]:           # das Reststück gekürzter Wege wird frei
				if int(r["id"]) == int(k[0]):
					_old.append([p.slice(int(k[1]) - 1), float(r["width"]) * 0.5, false])
					p = p.slice(0, int(k[1]))
			(_old if int(r["id"]) in weg else _rest).append([p, float(r["width"]) * 0.5, false])
			if not int(r["id"]) in weg and not String(r["cls"]) in ["footway", "path", "steps", "pedestrian", "cycleway", "track"]:
				_fahr.append(_rest[-1])
		for r: Dictionary in netz["strassen"]:
			if not bool(r["bridge"]):
				_new.append([RoadFix._flat(r["pts"]), float(r["width"]) * 0.5, false])
		_schneiden()

	## Umrisse der Grünflächen aus RASEN, Straßenachsen und Brückenkopf verschneiden
	func _schneiden() -> void:
		const FEIN := 20.0                        # Geometry2D nähert Bögen auf ein Viertel der Einheit an, deshalb in Schritten von 5 cm
		for g: PackedVector2Array in RASEN:
			var lage := Transform2D(0.0, Vector2.ONE * FEIN, 0.0, -g[0] * FEIN)
			var ab: Array[PackedVector2Array] = []
			var bb := Rect2(g[0], Vector2.ZERO)
			for x in g:
				bb = bb.expand(x)
			for b: Array in _new + _fahr:
				var p: PackedVector2Array = b[0]
				var r := float(b[1]) + GEHWEG
				var nah := false
				for i in p.size() - 1:
					nah = nah or Rect2(p[i], Vector2.ZERO).expand(p[i + 1]).grow(r).intersects(bb)
				if nah:
					ab.append_array(Geometry2D.offset_polyline(lage * p, r * FEIN, Geometry2D.JOIN_ROUND, Geometry2D.END_ROUND))
			for f: Array in [[-19.0, 14.0, 13.5], [13.0, 163.0, 8.6], [476.0, 505.5, 31.0]]:      # Postamente, Rampe, Neustädter Vorplatz
				var u := PackedVector2Array()
				for k: float in [-1.0, 1.0]:
					for i in 12:
						u.append(Carola.ort(lerpf(f[0], f[1], (i if k < 0.0 else 11 - i) / 11.0), f[2] * k))
				ab.append(lage * u)
			var teile: Array[PackedVector2Array] = [lage * g]
			for a in ab:
				if Geometry2D.is_polygon_clockwise(a) and a.size() > 24:
					continue                         # von Straßen umschlossenes Loch
				var neu: Array[PackedVector2Array] = []
				for q in teile:
					neu.append_array(Geometry2D.clip_polygons(q, a))
				teile = neu
			for q in teile:
				for e in Geometry2D.offset_polygon(q, -0.5 * FEIN, Geometry2D.JOIN_ROUND):      # Zipfel unter 1 m weg, Ecken mit 50 cm Halbmesser
					for u in Geometry2D.offset_polygon(e, 0.5 * FEIN, Geometry2D.JOIN_ROUND):
						var ring := _stuecke(lage.affine_inverse() * u)
						if ring.size() > 12:
							flaechen.append(ring)

	## Ring ohne überzählige Punkte (3 cm Abweichung), danach in Stücke bis 1 m geteilt
	static func _stuecke(g: PackedVector2Array) -> PackedVector2Array:
		var p := PackedVector2Array()
		for q in g:
			if p.is_empty() or q.distance_to(p[-1]) > 0.12:
				p.append(q)
		var i := 0
		while i < p.size() and p.size() > 3:
			var a := p[i - 1]
			var b := p[(i + 1) % p.size()]
			if p[i].distance_to(Geometry2D.get_closest_point_to_segment(p[i], a, b)) < 0.012:
				p.remove_at(i)
			else:
				i += 1
		var res := PackedVector2Array()
		for k in p.size():
			var a := p[k]
			var b := p[(k + 1) % p.size()]
			var n := ceili(a.distance_to(b) - 0.05)
			for j in maxi(n, 1):
				res.append(a.lerp(b, float(j) / maxi(n, 1)))
		return res

	## Schnittpunkte einer Zeile mit den Ringen, sortiert: Ein Punkt liegt innen, wenn links von ihm eine ungerade Zahl liegt
	static func _schnitte(ringe: Array[PackedVector2Array], z: float) -> PackedFloat32Array:
		var x := PackedFloat32Array()
		for g in ringe:
			var a := g[-1]
			for b in g:
				if (a.y > z) != (b.y > z):
					x.append(a.x + (z - a.y) / (b.y - a.y) * (b.x - a.x))
				a = b
		x.sort()
		return x

	func geweitet(m: float) -> Array[PackedVector2Array]:
		var res: Array[PackedVector2Array] = []
		for g in flaechen:
			res.append_array(Geometry2D.offset_polygon(g, m, Geometry2D.JOIN_MITER))
		return res

	func _rows(o: Vector2, f: float, last: Vector2i) -> Array:
		var lo := {}
		var hi := {}
		for q: Array in _old + _new:
			var far := float(q[1]) + GEHWEG + 1.0
			var p: PackedVector2Array = q[0]
			for i in p.size() - 1:
				_zeilen(lo, hi, p[i], p[i + 1], far, o, f, last)
		for r: Vector2i in [Vector2i(-4, 164), Vector2i(489, 505)]:      # Rampe und Neustädter Vorplatz
			for s in range(r.x, r.y, 4):
				var a: Array = Carola._achse[s - int(S_ANFANG)]
				var b: Array = Carola._achse[mini(s + 4, r.y) - int(S_ANFANG)]
				_zeilen(lo, hi, Vector2(a[0], a[1]), Vector2(b[0], b[1]), 9.0 if s < 400 else 32.0, o, f, last)
		for g: PackedVector2Array in RASEN:
			for i in g.size():
				_zeilen(lo, hi, g[i], g[(i + 1) % g.size()], 1.0, o, f, last)
		var res: Array = []
		for z: int in lo:
			res.append(Vector3i(z, maxi(int((lo[z] - o.x) * f), 0), mini(int((hi[z] - o.x) * f), last.x)))
		return res

	static func _zeilen(lo: Dictionary, hi: Dictionary, a: Vector2, b: Vector2, far: float, o: Vector2, f: float, last: Vector2i) -> void:
		for z in range(maxi(int((minf(a.y, b.y) - far - o.y) * f), 0), mini(int((maxf(a.y, b.y) + far - o.y) * f), last.y) + 1):
			lo[z] = minf(lo.get(z, INF), minf(a.x, b.x) - far)
			hi[z] = maxf(hi.get(z, -INF), maxf(a.x, b.x) + far)

	static func _nah(bands: Array, z: float, far: float) -> Array:
		## Stücke der Fahrbahnen, die diese Zeile erreichen: [Anfang, Ende, halbe Breite]
		var res: Array = []
		for q: Array in bands:
			var p: PackedVector2Array = q[0]
			var r := float(q[1]) + far
			for i in p.size() - 1:
				if z > minf(p[i].y, p[i + 1].y) - r and z < maxf(p[i].y, p[i + 1].y) + r:
					res.append([p[i], p[i + 1], float(q[1])])
		return res

	static func _abstand(segs: Array, p: Vector2) -> float:
		## Abstand zum nächsten Fahrbahnrand, innen negativ
		var d := INF
		for g: Array in segs:
			d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, g[0], g[1])) - float(g[2]))
		return d

	func _paint(mask: Image, o: Vector2, f: float) -> void:
		for row: Vector3i in _rows(o, f, Vector2i(mask.get_width() - 1, mask.get_height() - 1)):
			var z := (row.x + 0.5) / f + o.y
			var neu := _nah(_new, z, GEHWEG)
			var rest := _nah(_rest, z, 0.2)
			var alt := _nah(_old, z, 0.6)
			var fahr := _nah(_fahr, z, GEHWEG)
			var innen := _schnitte(flaechen, z)
			var anlage := _schnitte(RASEN, z)
			for x in range(row.y, row.z + 1):
				var p := Vector2((x + 0.5) / f + o.x, z)
				var m := mask.get_pixel(x, row.x)
				var c := _farbe(p, m, _abstand(neu, p), _abstand(rest, p), _abstand(alt, p), _abstand(fahr, p),
					innen.bsearch(p.x) % 2 == 1, anlage.bsearch(p.x) % 2 == 1)
				if c.r >= 0.0:
					mask.set_pixel(x, row.x, c)
					frei.merken(p)
		_raender(mask, o, f)
		for w: Array in _umwege:
			var bb := Rect2(UMWEGE[w[0]][0][0], UMWEGE[w[0]][0][1], 0.0, 0.0)
			for q: Array in UMWEGE[w[0]]:
				bb = bb.expand(Vector2(q[0], q[1]))
			bb = Rect2((bb.position - o) * f, bb.size * f)
			var rand := 6.0 * f                       # quer so weit, wie die alte Lage von der neuen abweicht
			var hoch := bb.size.y > bb.size.x
			var andere := _fahr.filter(func(b: Array) -> bool: return b[0] != w[1][0][0])
			for y in range(int(bb.position.y - (0.0 if hoch else rand)), int(bb.end.y + (0.0 if hoch else rand)) + 1):
				var z := (y + 0.5) / f + o.y
				var alt := _nah(w[1], z, 0.8)
				var neu := _nah(w[2], z, 0.8)
				var sonst := _nah(andere, z, 0.2)
				for x in range(int(bb.position.x - (rand if hoch else 0.0)), int(bb.end.x + (rand if hoch else 0.0)) + 1):
					var p := Vector2((x + 0.5) / f + o.x, z)
					var m := mask.get_pixel(x, y)
					if _abstand(neu, p) <= 0.0:
						mask.set_pixel(x, y, Color(1.0, 0.0, 1.0, m.a))
						frei.merken(p)
					elif m.r > 0.0 and _abstand(alt, p) <= 0.8 and _abstand(sonst, p) > 0.2:      # frei wird Pflaster wie ringsum
						mask.set_pixel(x, y, Color(0.0, m.g if m.g > 0.5 else 0.0, 1.0, m.a))
						frei.merken(p)

	## Ränder der Grünflächen: Die Maske hat zwei Punkte je Meter, hart gemalt wird jede schräge Kante zur Welle. Hier steigt der Belag
	## über 2 m gleichmäßig an, die Schwelle des Geländeshaders (0,5) liegt damit genau auf der Kante
	func _raender(mask: Image, o: Vector2, f: float) -> void:
		var naechste := {}                         # Bildpunkt -> [Abstand, Kanal des Belags außen]
		fest.clear()
		for g in flaechen:
			var art := PackedByteArray()
			art.resize(g.size())
			var links := _links(g)
			for i in g.size():
				var a := g[i]
				var b := g[(i + 1) % g.size()]
				var aus := (b - a).normalized().orthogonal() * (1.0 if links else -1.0)
				var q := Carola.station((a.x + b.x) * 0.5, (a.y + b.y) * 0.5)
				var g_ := 0
				var b_ := 0
				for w: float in [0.8, 1.3, 1.8]:
					var c := mask.get_pixelv(Vector2i(((a + b) * 0.5 + aus * w - o) * f))
					g_ += int(c.g > 0.5 or c.r > 0.5)
					b_ += int(c.b > 0.5 and c.g <= 0.5)
				if g_ + b_ < 2 or (q.x > 14.3 and q.x < 165.0 and absf(q.y) < 9.4):
					continue                          # Wiese schließt an oder die Mauer der Rampe steht hier
				art[i] = 1
				var bb := Rect2(a, Vector2.ZERO).expand(b).grow(1.0)
				var von := Vector2i((bb.position - o) * f)
				var bis := Vector2i((bb.end - o) * f)
				for z in range(von.y, bis.y + 1):
					for x in range(von.x, bis.x + 1):
						var p := Vector2(x + 0.5, z + 0.5) / f + o
						var d := p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b))
						var k := Vector2i(x, z)
						if d < 1.0 and d < (naechste[k][0] if naechste.has(k) else 1.0):
							naechste[k] = [d, 1 if g_ >= b_ else 2]
			fest.append(art)
		var zeilen := {}
		for k: Vector2i in naechste:
			if not zeilen.has(k.y):
				zeilen[k.y] = _schnitte(flaechen, (k.y + 0.5) / f + o.y)
			var innen: bool = (zeilen[k.y] as PackedFloat32Array).bsearch((k.x + 0.5) / f + o.x) % 2 == 1
			var c := mask.get_pixelv(k)
			if c.r > 0.5 and not innen:
				continue
			# innen beide Kanäle, sonst spränge die Kante, wo außen Gehweg und Pflaster wechseln
			var kanal: int = naechste[k][1]
			var wert := 0.5 + float(naechste[k][0]) * (-0.5 if innen else 0.5)
			frei.merken((Vector2(k) + Vector2(0.5, 0.5)) / f + o)
			mask.set_pixelv(k, Color(0.0, wert if innen or kanal == 1 or c.g > 0.5 else 0.0, wert if innen or kanal == 2 or c.b > 0.5 else 0.0, c.a))

	## Liegt die Fläche in Laufrichtung links (x nach rechts, z nach oben gedacht)?
	static func _links(g: PackedVector2Array) -> bool:
		var a := 0.0
		for i in g.size():
			a += g[i - 1].cross(g[i])
		return a > 0.0

	func _farbe(p: Vector2, m: Color, neu: float, rest: float, alt: float, fahr: float, gruen: bool, anlage: bool) -> Color:
		var q := Carola.station(p.x, p.y)
		var t := absf(q.y)
		if q.x > 498.0 and q.x < 507.0 and absf(neu + 0.13) < 0.5 and rest > 0.2:
			# Am Neustädter Ende steigt der Gehweg gleichmäßig an, die Schwelle liegt 13 cm vor dem Bord unter der Rinne: Hart gemalt läge
			# sie im Raster von 1 m stellenweise hinter dem Bord, und dort wüchse ein Streifen Gras
			var w := 0.5 + neu + 0.13
			return Color(1.0 - w, w, 0.0, m.a)
		if neu <= 0.0 or (q.x > -3.0 and q.x < 8.0 and t < 4.8) or (q.x > 490.0 and q.x < 501.0 and t < 4.8):
			return Color(1.0, 0.0, 0.0, m.a)       # läuft ein Stück unter das Modell, damit der Bord nicht quer davor steht
		if q.x > -1.0 and q.x < 163.0 and t < 8.6:
			return Color(0.0, 1.0, 0.0, m.a)       # unter der Rampe: befestigt, sonst wüchse Gras durch das Deck
		if gruen:
			return Color(0.0, 0.0, 0.0, m.a)
		if anlage and neu > GEHWEG:                # Pflaster um die Postamente der Sandsteingruppen, sonst Gehweg bis an die Grünfläche
			if fahr <= 0.2:
				return Color(-1.0, 0.0, 0.0)
			return Color(0.0, 0.0, 1.0, m.a) if q.x < 14.0 and fahr > GEHWEG else Color(0.0, 1.0, 0.0, m.a)
		if rest <= 0.2:
			return Color(-1.0, 0.0, 0.0)
		if neu <= GEHWEG or (q.x > 497.0 and q.x < 508.0 and t < 31.0 and (q.x < 503.5 or m.r < 0.3)):
			return Color(0.0, 1.0, 0.0, m.a)
		if alt <= 0.6 and (m.r > 0.3 or alt <= 0.0):
			return Color(0.0, 1.0 if q.x < 14.0 or q.x > (497.0 if t < 31.0 else 505.0) else 0.0, 0.0, m.a)      # wo die Rampen von 1971 abgingen, läuft der Gehweg durch
		return Color(-1.0, 0.0, 0.0)

	## Rasenklasse der Kachel (splat1, Rot) um die Grünflächen ergänzen. Das Bild liegt blockweise gepackt vor (BC3, 4 x 4 Punkte zu
	## 16 Byte: 8 Byte Wasser, zwei Farben, 16 Zeiger), nur die betroffenen Blöcke werden neu geschrieben.
	func rasen(im: Image, o: Vector2, groesse: float) -> Image:
		if im == null or im.get_format() != Image.FORMAT_DXT5 or not im.has_mipmaps():
			return null
		var b := im.get_data()
		var ringe := geweitet(0.8)                 # unter den Belag geführt, dort entscheidet allein dessen Kante
		# Auf dem Neustädter Vorplatz wächst nichts. Der Gehwegstreifen an der Straße zeigte sonst Rasen, wo die Maske noch Fahrbahn sagt
		var platz := PackedVector2Array([Carola.ort(498.8, -31.0), Carola.ort(505.5, -31.0), Carola.ort(505.5, 31.0), Carola.ort(498.8, 31.0)])
		for stufe in 5:
			var w := im.get_width() >> stufe
			var m := groesse / w                       # Meter je Punkt
			var ab := im.get_mipmap_offset(stufe)
			for g: PackedVector2Array in RASEN + [platz]:
				var bb := Rect2(g[0], Vector2.ZERO)
				for x in g:
					bb = bb.expand(x)
				bb = bb.grow(1.0)
				for by in range(int((bb.position.y - o.y) / m / 4.0), int((bb.end.y - o.y) / m / 4.0) + 1):
					var innen: Array[PackedFloat32Array] = []
					var aus: Array[PackedFloat32Array] = []
					for k in 4:
						innen.append(_schnitte(ringe, o.y + (by * 4 + k + 0.5) * m))
						aus.append(_schnitte([platz], o.y + (by * 4 + k + 0.5) * m))
					for bx in range(int((bb.position.x - o.x) / m / 4.0), int((bb.end.x - o.x) / m / 4.0) + 1):
						_block(b, ab + (by * (w / 4) + bx) * 16, o.x + bx * 4.0 * m, m, innen, aus)
		return Image.create_from_data(im.get_width(), im.get_height(), true, Image.FORMAT_DXT5, b)

	static func _block(b: PackedByteArray, i: int, links: float, m: float, innen: Array[PackedFloat32Array], aus: Array[PackedFloat32Array]) -> void:
		var f := [0, 0, 0, 0]                      # Rot der vier Farben des Blocks (0 bis 3 Drittel)
		for k in 2:
			var c := b.decode_u16(i + 8 + 2 * k)
			if c & 0x7FF > 0x82:
				return                                # Wald oder Parkplatz im Block: so lassen
			f[k] = roundi((c >> 11) / 31.0 * 3.0)
		f[2] = roundi((2 * f[0] + f[1]) / 3.0)
		f[3] = roundi((f[0] + 2 * f[1]) / 3.0)
		var alt := b.decode_u32(i + 12)
		var neu := 0
		for k in 16:
			var rot: int = f[(alt >> (2 * k)) & 3]
			if rot < 3 and innen[k / 4].bsearch(links + (k % 4 + 0.5) * m) % 2 == 1:
				rot = 3
			elif aus[k / 4].bsearch(links + (k % 4 + 0.5) * m) % 2 == 1:
				rot = 0
			neu |= [1, 3, 2, 0][rot] << (2 * k)
		b.encode_u16(i + 8, 0xF800)
		b.encode_u16(i + 10, 0)
		b.encode_u32(i + 12, neu)


# --- Gelände --------------------------------------------------------------------------------------------------------------------

static func level(t: Terrain, col: PackedFloat32Array) -> void:
	if not AN or Tile.key_at(t.center.x, t.center.y) != KACHEL or not ResourceLoader.exists(DIR + "strom.glb"):
		return
	if _achse.is_empty() and _netz().is_empty():
		return
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	for g: Array in [[t.heights, t.grid_w, 0.5], [col, t.grid_w + 1, 0.0]]:
		var h: PackedFloat32Array = g[0]
		var w: int = g[1]
		if h.size() != w * w:
			continue
		var v := float(g[2])
		for i in _achse.size():
			var s := i + S_ANFANG
			if s < -22.0 or (s > 168.0 and s < 474.0) or s > 556.0:
				continue
			var a: Array = _achse[i]
			var z := int(floorf(float(a[1]) - o.y))
			if i > 0 and int(floorf(float(_achse[i - 1][1]) - o.y)) == z:
				continue                               # jede Zeile einmal, auch wo die Achse schräg liegt
			for x in range(int(float(a[0]) - 42.0 - o.x), int(float(a[0]) + 42.0 - o.x) + 1):
				var q := station(o.x + x + v, o.y + z + v)
				if absf(q.y) < 40.0:
					h[z * w + x] = _hoehe(q.x, absf(q.y), h[z * w + x])


static func _rampenboden(s: float) -> float:
	var a := [0.0, 106.0, 112.0, 118.0, 126.0, 132.0, 164.0]
	var b := [2.2, 2.9, 1.6, -0.6, -1.7, -2.4, -2.6]
	for i in 6:
		if s <= a[i + 1]:
			return lerpf(b[i], b[i + 1], clampf((s - a[i]) / (a[i + 1] - a[i]), 0.0, 1.0))
	return b[6]


static func _hoehe(s: float, q: float, y: float) -> float:
	## neue Höhe an der Station s, q Meter neben der Achse; y ist die heutige (Vorlage: tools/blender/carola/boden.py)
	if s >= -17.0 and s < 163.6:
		var d := y
		if s < 114.0:                               # Damm: unter der Fahrbahn tiefer, neben der Brüstung auf Gehweghöhe
			var ziel := fahrbahn(s) + GEH
			if s < -0.8:                            # vor dem Modell liegt die Straße auf dem Boden, am Plattenende mit deren Quergefälle
				var rand := 0.012 * minf(q, 4.8) * smoothstep(-8.0, -2.0, s) + (0.006 if s < -2.0 else 0.012)
				d = y + (ziel - GEH - rand - y) * (1.0 - smoothstep(8.5, 20.0, q)) * smoothstep(-17.0, -8.0, s)
			elif q < 7.9:
				d = ziel - 0.62
			else:
				d = y + (ziel - 0.06 - y) * (1.0 - smoothstep(10.5, 24.0, q))
			if s < 104.0:
				return d
		var f := _rampenboden(s)                    # Rampenmauer: davor das heutige Gelände, geglättet; innen hohl
		var v: float
		if q < 7.6 and not (s > 136.6 and s < 141.4):
			v = minf(y, f - 0.5)
		else:
			var g := f if s < 132.0 else -2.45 - 0.15 * smoothstep(150.0, 164.0, s)
			v = y + (g - y) * (1.0 - smoothstep(13.5, 24.0, q))
		return v if s >= 114.0 else lerpf(d, v, smoothstep(104.0, 114.0, s))
	# Eine Rasterzelle reicht 1,19 m längs der Brücke: Zellen am Plattenende (s 500, seitlich 500,6) brauchen alle Eckpunkte oben
	if s >= 478.0 and s < (498.8 if q < 7.9 else 499.4):    # Vorhof der Neustädter Treppen, bis 2,4 m hinter die Mauer
		if s >= 497.0 and q < 7.9:
			return fahrbahn(s) + GEH - 0.62
		var weit := 1.0 - (smoothstep(29.6, 34.0, q) if s < 497.0 else smoothstep(28.5, 30.0, q))
		return y + (-1.5 - y) * smoothstep(478.0, 488.0, s) * weit
	if s >= 498.8 and s < 546.0:                    # Der Damm von 1971 entfällt, die Straße steigt mit 1 % auf die Höhe des Carolaplatzes
		var grund := lerpf(fahrbahn(minf(s, 500.6)), PLATZ, smoothstep(500.0, 532.0, s))
		var ziel := grund - 0.012 * minf(q, 4.8) * (1.0 - smoothstep(500.0, 507.0, s)) - (0.012 if s < 500.0 else 0.006)
		if q >= 7.9:                                # Vorplatz: am Gehweg fällt er mit der Fahrbahn, ab 4 m daneben liegt er an der Mauer waagerecht
			var platz := lerpf(grund, fahrbahn(497.0), smoothstep(8.0, 12.0, q) * (1.0 - smoothstep(501.0, 510.0, s)))
			ziel = platz + GEH * (1.0 - smoothstep(504.0, 514.0, s)) - 0.012
		return y + (ziel - y) * (1.0 - smoothstep(29.5, 36.0, q)) * (1.0 - smoothstep(526.0, 546.0, s))
	return y


# --- Modell -----------------------------------------------------------------------------------------------------------------------

func _ready() -> void:
	if _rasen != null and _tile != null and _tile.terrain != null:
		_tile.terrain.material.set_shader_parameter("splat1", ImageTexture.create_from_image(_rasen))
		_rasen = null
		_bewuchs(_tile.terrain)
		_boden = _tile.terrain
	# Die Straßenbeleuchtung liest die Köpfe aus Dressing, das erst nach der Brücke gebaut wird
	if _tile != null and _tile.dressing != null and not _heads.is_empty():
		_tile.dressing.lamp_heads.append_array(_heads)
		_tile.dressing.lamp_kinds.append_array(_head_kinds)
		# Die Lichtpunkte der Ferne hat Dressing schon gebaut, die Brücke bekommt ihre eigenen
		var farben := PackedColorArray()
		for k in _head_kinds:
			farben.append(Dressing.LAMP_COLOR[k])
		var fern := FarLights.build(PackedVector3Array(_heads), farben)
		var punkt := (fern.mesh as ArrayMesh).surface_get_material(0).duplicate() as ShaderMaterial
		punkt.set_shader_parameter("begin", 60.0)       # der Glühkörper der Laternen ist schon in der mittleren Stufe kaum ein Bildpunkt
		fern.material_override = punkt
		add_child(fern)
	# Gehwege und Ufertreppen erst jetzt: Gelände und Straßennetz sollen sie nicht sehen, die Fußgänger lesen sie nach dem Einhängen
	if _tile != null and not (_tile.city["roads"] as Array).any(func(r: Dictionary) -> bool: return r.has("carola")):
		(_tile.city["roads"] as Array).append_array(_netz().get("fusswege", []))
	_tile = null
	set_process(_boden != null or not _zeiger.is_empty())


## Pflegekarte (8 m je Punkt, tools/elbwiesen.py) mit den Grünflächen als Zieranlage, im Kachelfaden gerechnet
static func _pflegekarte(belag: Belag, mitte: Vector2, groesse: float) -> String:
	var alle = JSON.parse_string(FileAccess.get_file_as_string(TreeModels.DIR + "elbwiesen.json"))
	var bild := Image.new()
	if not alle is Dictionary or not alle.has(KACHEL) or bild.load_png_from_buffer(Marshalls.base64_to_raw(alle[KACHEL])) != OK:
		return ""
	var o := mitte - Vector2.ONE * groesse * 0.5
	var n := groesse / bild.get_width()
	var ringe := belag.geweitet(5.0)
	for z in range(int((-745.0 - o.y) / n), int((-100.0 - o.y) / n) + 1):
		var innen := Belag._schnitte(ringe, o.y + (z + 0.5) * n)
		for i in range(0, innen.size() - 1, 2):
			for x in range(int((innen[i] - o.x) / n + 0.5), int((innen[i + 1] - o.x) / n + 0.5)):
				var c := bild.get_pixel(x, z)
				bild.set_pixel(x, z, Color(c.r, 1.0, c.b))
	return Marshalls.raw_to_base64(bild.save_png_to_buffer())


## Bewuchsbild (2 m je Punkt): Auf den Grünflächen wächst kurzer Rasen, gepflegt wie in den Anlagen der Altstadt. Die Pflegekarte
## (8 m je Punkt, Grün = Zieranlage) liest GroundCover beim Einhängen der Kachel, gleich nach dieser Funktion
func _bewuchs(t: Terrain) -> void:
	if t.cover == null:
		return
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	var m := t.world_size / t.cover.get_width()
	var ringe := _belag.geweitet(0.8)
	for z in range(int((-745.0 - o.y) / m), int((-100.0 - o.y) / m) + 1):
		var innen := Belag._schnitte(ringe, o.y + (z + 0.5) * m)
		for i in range(0, innen.size() - 1, 2):
			for x in range(int((innen[i] - o.x) / m + 0.5), int((innen[i + 1] - o.x) / m + 0.5)):
				t.cover.set_pixel(x, z, Color(1.0, 0.0, 1.0))
	if not _pflege.is_empty():
		if GroundCover._aue_data.is_empty():
			GroundCover._aue_data = JSON.parse_string(FileAccess.get_file_as_string(TreeModels.DIR + "elbwiesen.json"))
		GroundCover._aue_data[KACHEL] = _pflege
		_pflege = ""
	# Unter der Rampe, zwischen den Neustädter Treppen und auf dem Vorplatz wächst nichts
	for b: Array in [[-6.0, 164.0, 11.0], [480.0, 505.0, 31.0]]:
		for i in int(float(b[1]) - float(b[0])) + 1:
			for k in range(-int(b[2]), int(b[2]) + 1):
				var p := (ort(float(b[0]) + i, k) - o) / m
				t.cover.set_pixel(int(p.x), int(p.y), Color(0.0, 0.0, 0.0))


## Granitborde der Grünflächen, 10 cm breit und 4 cm über dem Gehweg: ein durchgehender Zug je Rand, an den Ecken auf Gehrung. Gezeichnet
## mit dem Geländematerial (COLOR.b = 1: Bordstein mit Stoßfugen, UV.x in Steinlängen), wie die Borde der Straßen
func _einfassung(t: Terrain) -> void:
	# quer: [Abstand von der Kante zum Rasen hin, Höhe, Anteil der Normale zur Seite, zur Höhe, Höhe in der Ansichtsfläche]
	const QUER := [[-0.02, -0.08, -1.0, 0.0, 0.6], [-0.02, 0.032, -1.0, 0.0, 0.95], [-0.012, 0.04, -0.6, 0.8, 1.0], [-0.004, 0.04, 0.0, 1.0, 1.0],
		[0.068, 0.04, 0.0, 1.0, 1.0], [0.076, 0.04, 0.6, 0.8, 1.0], [0.084, 0.032, 1.0, 0.0, 0.95], [0.084, -0.08, 1.0, 0.0, 0.6]]
	var felder := {}
	for r in _belag.fest.size():
		var g := _belag.flaechen[r]
		var fest := _belag.fest[r]
		var n := g.size()
		var links := Belag._links(g)
		var start := maxi(fest.find(0), 0)            # in einer Lücke beginnen, damit jeder Zug am Stück liegt
		var i := 0
		while i < n:
			if fest[(start + i) % n] == 0:
				i += 1
				continue
			var zahl := 0
			while i + zahl < n and fest[(start + i + zahl) % n] == 1:
				zahl += 1
			if zahl > 2:
				var lang := 0.0
				for k in zahl:
					lang += g[(start + i + k) % n].distance_to(g[(start + i + k + 1) % n])
				var u := 0.0
				var vor := {}
				for k in zahl + 1:
					var p := g[(start + i + k) % n]
					var ende := (k == 0 or k == zahl) and zahl < n
					var d0 := (p - g[(start + i + k - 1 + n) % n]).normalized()
					var d1 := (g[(start + i + k + 1) % n] - p).normalized()
					if ende:
						d0 = d1 if k == 0 else d0
						d1 = d0
					var quer := -(d0 + d1).normalized().orthogonal() * (1.0 if links else -1.0)
					var weit := 1.0 / maxf((d0 + d1).normalized().dot(d1), 0.4)
					var y := t.height_at(p.x, p.y)
					var zelle := Vector2i(floori(p.x / 40.0), floori(p.y / 40.0))
					if k > 0:                            # Querschnitt an der Feldgrenze in beide Felder
						_quer(felder, vor["zelle"], QUER, p, y, quer, weit, u + p.distance_to(vor["p"]) * roundf(lang) / lang, true, links)
						u += p.distance_to(vor["p"]) * roundf(lang) / lang
					if k == 0 or zelle != vor["zelle"]:
						_quer(felder, zelle, QUER, p, y, quer, weit, u, false, links)
					vor = {"p": p, "zelle": zelle}
			i += zahl
	_naht(t, felder)
	for zelle: Vector2i in felder:
		var b: Array = felder[zelle]
		var netz := ArrayMesh.new()
		netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b)
		Ladetakt.netz(b)
		netz.surface_set_material(0, t.material)
		var mi := MeshInstance3D.new()
		mi.name = "Rasenbord_%d_%d" % [zelle.x, zelle.y]
		mi.mesh = netz
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 150.0
		add_child(mi)


## Neustädter Ende der Gehwege und des Vorplatzes: Die Platten des Modells laufen als flache Rampen unter das Gelände, dessen Raster von
## 1 m gäbe eine Wellenlinie. Eine Granitzeile bei s 499,8 schließt sie gerade ab, dahinter deckt ein Streifen im Belag des Platzes die
## Rampen zu und läuft nach 2,8 m auf dem Gelände aus
static func _naht(t: Terrain, felder: Dictionary) -> void:
	const ZEILE := [[-0.08, -0.12, -1.0, 0.0, 0.8], [-0.08, 0.008, -1.0, 0.0, 1.0], [-0.074, 0.013, -0.6, 0.8, 1.0], [-0.066, 0.013, 0.0, 1.0, 1.0],
		[0.08, 0.013, 0.0, 1.0, 1.0], [0.08, -0.12, 1.0, 0.0, 1.0]]
	const S := [499.87, 500.2, 500.6, 501.0, 501.4, 501.8, 502.2, 502.65]
	if t.grid_w < 2 or _achse.is_empty():
		return
	var ende := fahrbahn(500.0) + GEH
	var wand := fahrbahn(497.0) + GEH
	for k: float in [-1.0, 1.0]:
		var zelle := Vector2i(1000 + int(k), 0)
		var u := 0.0
		for i in range(-1, 53):
			var q := lerpf(4.98, 30.5, maxi(i, 0) / 52.0)
			# Oberkante der Platten: Gehweg der Brücke mit Quergefälle, daneben steigt der Vorplatz auf die Höhe an der Mauer
			var platte := ende - 0.015 * (8.0 - q) if q < 8.0 else lerpf(ende, wand, smoothstep(8.0, 12.0, q))
			var p := ort(499.79, q * k)
			var laengs := (ort(500.8, q * k) - ort(499.8, q * k)).normalized()
			if i >= 0:
				_quer(felder, zelle, ZEILE, p, platte, laengs, 1.0, u, i > 0, laengs.orthogonal().dot(ort(500.0, k) - ort(500.0, 0.0)) > 0.0)
				u += 25.52 / 52.0
			var platz := zelle + Vector2i(0, 1)
			var b: Array = felder[platz] if felder.has(platz) else _feld(felder, platz)
			var a: int = (b[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
			for j in S.size():
				# Rand hinter dem Bordstein, dessen Linie sich von der Achse entfernt (carola_netz.json, Straßen 990001002 und 990001005)
				var o := ort(S[j], (q if i > 0 else (4.98 if i == 0 else 4.97) + 0.03 * maxf(S[j] - 500.0, 0.0) + 0.013 * pow(maxf(S[j] - 500.0, 0.0), 2.0)) * k)
				var boden := t.height_at(o.x, o.y)
				var rampe := platte - 0.075 * maxf(S[j] - (500.0 if q < 8.0 else 501.4), 0.0)
				var y := maxf(lerpf(platte, boden, smoothstep(500.0, 502.0, S[j])), maxf(rampe, boden)) + 0.012
				if j == S.size() - 1:
					y = boden - 0.03
				elif i < 0:
					y -= 0.07
				b[Mesh.ARRAY_VERTEX].append(Vector3(o.x, y, o.y))
				b[Mesh.ARRAY_NORMAL].append(Vector3.UP)
				b[Mesh.ARRAY_COLOR].append(Color(0.0, 1.0, 0.0, 1.0))
				b[Mesh.ARRAY_TEX_UV].append(Vector2(u, 3.0))
				b[Mesh.ARRAY_TEX_UV2].append(Vector2(0.0, 0.0))
				if i >= 0 and j > 0:
					var e := [a + j - 1, a + j, a + j - 1 - S.size(), a + j - 1 - S.size(), a + j, a + j - S.size()]
					if k > 0.0:
						e.reverse()
					b[Mesh.ARRAY_INDEX].append_array(e)


static func _feld(felder: Dictionary, zelle: Vector2i) -> Array:
	var neu := []
	neu.resize(Mesh.ARRAY_MAX)
	neu[Mesh.ARRAY_VERTEX] = PackedVector3Array()
	neu[Mesh.ARRAY_NORMAL] = PackedVector3Array()
	neu[Mesh.ARRAY_COLOR] = PackedColorArray()
	neu[Mesh.ARRAY_TEX_UV] = PackedVector2Array()
	neu[Mesh.ARRAY_TEX_UV2] = PackedVector2Array()
	neu[Mesh.ARRAY_INDEX] = PackedInt32Array()
	felder[zelle] = neu
	return neu


static func _quer(felder: Dictionary, zelle: Vector2i, form: Array, p: Vector2, y: float, quer: Vector2, weit: float, u: float, weiter: bool, links: bool) -> void:
	var b: Array = felder[zelle] if felder.has(zelle) else _feld(felder, zelle)
	var k: int = (b[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var v := 0.0
	for i in form.size():
		var f: Array = form[i]
		if i > 0:
			v += Vector2(f[0] - form[i - 1][0], f[1] - form[i - 1][1]).length()
		var q := p + quer * float(f[0]) * weit
		b[Mesh.ARRAY_VERTEX].append(Vector3(q.x, y + float(f[1]), q.y))
		b[Mesh.ARRAY_NORMAL].append(Vector3(quer.x * float(f[2]), float(f[3]), quer.y * float(f[2])).normalized())
		b[Mesh.ARRAY_COLOR].append(Color(0.0, 1.0, 1.0, 0.56))
		b[Mesh.ARRAY_TEX_UV].append(Vector2(u, v))
		b[Mesh.ARRAY_TEX_UV2].append(Vector2(atan2(quer.x, -quer.y), float(f[4])))
	if weiter:
		var a := k - form.size()
		for i in form.size() - 1:
			if links:
				b[Mesh.ARRAY_INDEX].append_array([a + i, k + i, a + i + 1, a + i + 1, k + i, k + i + 1])
			else:
				b[Mesh.ARRAY_INDEX].append_array([a + i, a + i + 1, k + i, a + i + 1, k + i + 1, k + i])


static func steg(weg: Dictionary, s: float, y: float) -> float:
	## Höhe eines Fußgängers bei der Bogenlänge s: auf Gehwegen und Treppen der Brücke die des Wegs, sonst die übergebene des Geländes
	var r: Dictionary = weg.get("r", {})
	if not r.has("carola"):
		return y
	var cum: PackedFloat32Array = weg["cum"]
	var i := clampi(cum.bsearch(s) - 1, 0, cum.size() - 2)
	var a := float(r["pts"][i][2])
	var b := float(r["pts"][i + 1][2])
	return y if minf(a, b) < -90.0 else lerpf(a, b, clampf((s - cum[i]) / maxf(cum[i + 1] - cum[i], 0.001), 0.0, 1.0))


func _process(_dt: float) -> void:
	if _boden != null:                         # ein Bild nach dem Einhängen, damit sich die Last verteilt
		if is_instance_valid(_boden):
			_einfassung(_boden)
		_boden = null
		_belag = null
		if _zeiger.is_empty():
			set_process(false)
			return
	# Die Uhr am westlichen Treppentürmchen zeigt die Spielzeit
	var m := int(Timetable.hours * 60.0)
	if m == _minute:
		return
	_minute = m
	for z: Array in _zeiger:
		var w := TAU * (fposmod(m, 60.0) / 60.0 if z[2] else fposmod(m / 60.0, 12.0) / 12.0)
		(z[0] as Node3D).transform = (z[1] as Transform3D) * Transform3D(Basis(Vector3.BACK, w), Vector3.ZERO)


static func _lage(s: float, t: float, grad: float, spiegel := 1.0) -> Basis:
	## Drehung im Modellsystem (x = t, z = -s) von s nach t, dazu Spiegelung an der Achse
	var c := cos(deg_to_rad(grad))
	var n := sin(deg_to_rad(grad))
	return Basis(Vector3(c * spiegel, 0, n * spiegel), Vector3.UP, Vector3(-n, 0, c))


func _bauen(daten: Dictionary) -> void:
	var fr := Transform3D(Basis(Vector3.UP, deg_to_rad(float(daten["yaw_deg"]))), Vector3(float(daten["x"]), 0.0, float(daten["z"])))
	var teile := {}                            # Name -> Stufe -> Zone -> Stoff -> Netz
	for datei: String in ["strom", "flut", "schmuck", "figuren"]:
		if not ResourceLoader.exists(DIR + datei + ".glb"):
			continue
		var root := (load(DIR + datei + ".glb") as PackedScene).instantiate()
		for n in root.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			var p := String(mi.name).split("_")
			var zone := p[p.size() - 1].to_int()
			var stoff := ElbBridges._mat_name(mi)
			var a: Dictionary = teile.get_or_add(p[0], {}).get_or_add(p[1], {}).get_or_add(zone, {})
			a[stoff] = mi.mesh
		root.free()
	for name_: String in daten["teile"]:
		if teile.has(name_):
			_bauwerk(teile[name_], daten["teile"][name_], fr)
	var plaetze: Dictionary = daten["plaetze"]
	for n: String in plaetze:
		if not teile.has(n) or (n == "PAV" and not PAVILLONS) or (n == "MAST" and not MASTEN):
			continue
		_reihe(teile[n], n, plaetze[n], fr)
	if teile.has("ZSTD") and plaetze.has("UHR"):
		_uhr(teile, plaetze["UHR"], daten["uhren"], fr)
	_lichter(plaetze, fr)
	_kollision(teile, daten, fr)


func _bauwerk(stufen: Dictionary, d: Dictionary, fr: Transform3D) -> void:
	for l: Array in d["lagen"]:
		var xf := fr * Transform3D(_lage(l[0], l[1], l[2], float(l[3])), Vector3(float(l[1]), 0.0, -float(l[0])))
		for i in 4:
			var netze: Dictionary = stufen.get("nmfw"[i], {})
			for zone: int in netze:
				var k: Array = d["zonen"][str(zone)]
				var box := AABB(Vector3(k[1], k[2], -float(k[3])), Vector3(float(k[4]) - float(k[1]), float(k[5]) - float(k[2]), float(k[3]) - float(k[0])))
				for stoff: String in netze[zone]:
					var mi := MeshInstance3D.new()
					mi.mesh = netze[zone][stoff]
					mi.transform = xf
					mi.custom_aabb = box
					mi.material_override = material(stoff)
					_stufe(mi, BAND[i - 1] if i > 0 else 0.0, BAND[i] if i < 3 else 0.0)
					if i > 0:
						mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
					add_child(mi)


static func _stufe(o: GeometryInstance3D, von: float, bis: float) -> void:
	# ohne Übergangsbereich: beide Fassungen wechseln bei genau derselben Entfernung zur selben Hülle
	o.visibility_range_begin = von
	o.visibility_range_end = bis
	o.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	o.lod_bias = 8.0                           # die Stufen sind gebaut, die Vereinfachung des Imports risse Löcher


static func _platz(p: PackedFloat32Array) -> Transform3D:
	## Platz [s, t, Höhe, Grad, Länge, Anstieg]; das Teil zeigt mit +s seines Netzes in Richtung Grad
	var b := _lage(p[0], p[1], p[3])
	if p[4] != 1.0 or p[5] != 0.0:             # Geländerfeld: Länge und Anstieg längs -z des Netzes
		b = b * Basis(Vector3.RIGHT, Vector3.UP, Vector3(0.0, -p[5] / 2.68, p[4]))
	return Transform3D(b, Vector3(p[1], p[2], -p[0]))


func _reihe(stufen: Dictionary, name_: String, flach: Array, fr: Transform3D) -> void:
	## Wiederholteile als MultiMesh je Zone, drei Stufen mit gemeinsamer Hülle
	var zonen := {}
	for i in range(0, flach.size(), 6):
		var p := PackedFloat32Array(flach.slice(i, i + 6))
		var z := floori(p[0] / ZONE + 0.5) if not GROSS.has(name_) or name_ in ["FELD", "NIET", "GKON", "LAMPE"] else i
		zonen.get_or_add(z, []).append(fr * _platz(p))
	var band: Array = GROSS.get(name_, KLEIN)
	var nah := AABB()
	for abschnitt: int in stufen["n"]:
		for stoff: String in stufen["n"][abschnitt]:
			var hu := (stufen["n"][abschnitt][stoff] as Mesh).get_aabb()
			nah = nah.merge(hu) if nah.has_surface() else hu
	for z in zonen:
		var xfs: Array = zonen[z]
		var c: Vector3 = (xfs[xfs.size() / 2] as Transform3D).origin
		var box := AABB()
		var loc: Array = []
		for x: Transform3D in xfs:
			var y := Transform3D(x.basis, x.origin - c)
			loc.append(y)
			box = box.merge(y * nah) if box.has_surface() else y * nah
		for i in 3:
			var stufe: Dictionary = stufen.get("nmf"[i], {})
			for abschnitt: int in stufe:         # große Netze sind in Abschnitte geteilt
				var netze: Dictionary = stufe[abschnitt]
				for stoff: String in netze:
					var mm := MultiMesh.new()
					mm.mesh = netze[stoff]
					RenderUtil.fill_multimesh(mm, loc)
					var mi := MultiMeshInstance3D.new()
					mi.multimesh = mm
					mi.position = c
					mi.custom_aabb = box
					mi.material_override = material(stoff + "_reihe" if stoff in ["elbstein", "elbstein_gesims"] and not name_ in ["TURM", "MAST"] and not SOCKEL.has(name_) else stoff)
					mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
					_stufe(mi, float(band[i - 1]) if i > 0 else 0.0, float(band[i]))
					if stoff in ["laternenglas", "leuchte_licht", "gelaender_fern"] or name_ == "NIET":
						mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					add_child(mi)


func _uhr(teile: Dictionary, flach: Array, uhren: Array, fr: Transform3D) -> void:
	var t := fr * _platz(PackedFloat32Array(flach.slice(0, 6)))
	for u: Array in uhren:                      # Mitte, Querachse, Hochachse, Normale im Netz des Türmchens (s, t, y)
		var v: Array[Vector3] = []
		for i in 4:
			v.append(Vector3(float(u[i * 3 + 1]), float(u[i * 3 + 2]), -float(u[i * 3])))
		# Netz des Zeigers: y nach oben, -z nach vorn; für den Betrachter liegt +x links, im Uhrzeigersinn heißt also +z
		var xf := t * Transform3D(Basis(v[3].cross(v[2]), v[2], -v[3]), v[0] + v[3] * 0.02)
		for lang: bool in [false, true]:
			for stoff: String in teile["ZMIN" if lang else "ZSTD"]["n"][0]:
				var mi := MeshInstance3D.new()
				mi.mesh = teile["ZMIN" if lang else "ZSTD"]["n"][0][stoff]
				mi.material_override = material(stoff)
				mi.visibility_range_end = 220.0
				mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				add_child(mi)
				mi.transform = xf
				_zeiger.append([mi, xf, lang])


func _lichter(plaetze: Dictionary, fr: Transform3D) -> void:
	## Köpfe für die echten Lichtquellen (street_lights.gd), für die Ferne ein weicher Fleck auf dem Deck
	var fleck: Array = []
	for i in range(0, (plaetze.get("LAMPE", []) as Array).size(), 6):
		var x := fr * _platz(PackedFloat32Array(plaetze["LAMPE"].slice(i, i + 6)))
		_heads.append(x * Vector3(0.0, 2.55, 0.0))
		_head_kinds.append(2)
		var s := float(plaetze["LAMPE"][i])
		if s > -300.0 and s < 186.0 and absf(float(plaetze["LAMPE"][i + 1])) < 12.0:
			fleck.append(Transform3D(fr.basis, x * Vector3(0.0, -0.97, 0.0) + fr.basis * Vector3(-3.0 * signf(float(plaetze["LAMPE"][i + 1])), 0.0, 0.0)))
	for n: Array in [["PAV", PAVILLONS, 6.6], ["MAST", MASTEN, 9.8]]:
		if not n[1]:
			continue
		for i in range(0, (plaetze.get(n[0], []) as Array).size(), 6):
			_heads.append(fr * _platz(PackedFloat32Array(plaetze[n[0]].slice(i, i + 6))) * Vector3(0.0, float(n[2]), 0.0))
			_head_kinds.append(1)
	if fleck.is_empty():
		return
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE * 9.0
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/light_pool.gdshader")
	quad.material = m
	var c: Vector3 = (fleck[fleck.size() / 2] as Transform3D).origin
	var mm := MultiMesh.new()
	mm.mesh = quad
	RenderUtil.fill_multimesh(mm, fleck.map(func(x: Transform3D) -> Transform3D: return Transform3D(x.basis, x.origin - c)))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.position = c
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = 1200.0
	add_child(mi)


func _kollision(teile: Dictionary, daten: Dictionary, fr: Transform3D) -> void:
	## Baukörper aus der groben Fassung (Stufe k), Fahrbahn und Gehwege genau nach der Achse, Brüstungen als Wände
	var f := PackedVector3Array()
	for n: String in daten["teile"]:
		var netze: Dictionary = (teile.get(n, {}) as Dictionary).get("k", {})
		for l: Array in daten["teile"][n]["lagen"]:
			var xf := fr * Transform3D(_lage(l[0], l[1], l[2], float(l[3])), Vector3(float(l[1]), 0.0, -float(l[0])))
			for zone: int in netze:
				for stoff: String in netze[zone]:
					f.append_array(xf * Ladetakt.flaechen(netze[zone][stoff] as Mesh))
	var quer := [[-8.3, 1.13], [-8.0, 1.13], [-8.0, GEH], [-4.83, BORD], [-4.80, -0.058], [0.0, 0.0], [4.80, -0.058], [4.83, BORD], [8.0, GEH], [8.0, 1.13], [8.3, 1.13]]
	var s := -2.0
	while s < 500.0:
		var b := minf(s + 2.0, 500.0)
		for grenze: float in [155.4, 159.3, 493.0]:
			if s < grenze - 0.001 and b > grenze:
				b = grenze
		for i in quer.size() - 1:
			# keine Brüstung an den Sandsteingruppen, vor den Altstädter Treppen und auf dem Vorplatz (dort aus "begehbar")
			if (i < 2 or i > 7) and (s < 0.0 or s >= 492.99 or (s > 155.39 and s < 159.29)):
				continue
			var p := [_punkt(s, quer[i]), _punkt(b, quer[i]), _punkt(b, quer[i + 1]), _punkt(s, quer[i + 1])]
			f.append_array(PackedVector3Array([p[0], p[1], p[2], p[0], p[2], p[3]]))
		s = b
	for v: Array in _netz().get("begehbar", []):      # Treppen, Podeste, Vorplatz: im ausgedünnten Netz fehlen sie
		var p := v.map(func(w: Array) -> Vector3: return Vector3(w[0], w[2], w[1]))
		f.append_array(PackedVector3Array([p[0], p[1], p[2], p[0], p[2], p[3]]))
	var body := StaticBody3D.new()
	body.collision_layer = 1
	body.set_meta("kind", "carolabruecke")
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(f)
	cs.shape = sh
	body.add_child(cs)
	for n: Array in [["PAV", 2.3, 6.0, PAVILLONS], ["MAST", 1.1, 6.0, MASTEN], ["TURM", 1.2, 7.0, true], ["LAMPE", 0.2, 2.5, true]]:
		if not n[3]:
			continue
		var zyl := CylinderShape3D.new()
		zyl.radius = float(n[1])
		zyl.height = float(n[2])
		var pl: Array = daten["plaetze"].get(n[0], [])
		for i in range(0, pl.size(), 6):
			var c := CollisionShape3D.new()
			c.shape = zyl
			c.position = fr * Vector3(float(pl[i + 1]), float(pl[i + 2]) + float(n[2]) * 0.5, -float(pl[i]))
			body.add_child(c)
	# Sockel und Figuren: x quer zur Schauseite, y ab Fuß, z zur Schauseite; Ursprung ist die Oberkante des Sockels
	for g: String in SOCKEL:
		if not teile.has(g) or not daten["plaetze"].has(g):
			continue
		var xf := fr * _platz(PackedFloat32Array(daten["plaetze"][g]))
		for m: Array in SOCKEL[g]:
			var kiste := BoxShape3D.new()
			kiste.size = m[0]
			var c := CollisionShape3D.new()
			c.shape = kiste
			c.transform = xf * Transform3D(Basis.IDENTITY, m[1])
			body.add_child(c)
	add_child(body)


static func _punkt(s: float, q: Array) -> Vector3:
	var fs := clampf(s - S_ANFANG, 0.0, _achse.size() - 1.001)
	var a: Array = _achse[int(fs)]
	var b: Array = _achse[int(fs) + 1]
	var k := fs - int(fs)
	var t := float(q[0])
	return Vector3(lerpf(a[0], b[0], k) + t * lerpf(a[3], b[3], k), fahrbahn(s) + float(q[1]), lerpf(a[1], b[1], k) + t * lerpf(a[2], b[2], k))


# --- Stoffe -----------------------------------------------------------------------------------------------------------------------

static func _platten(ton: Color, platte: Vector2, verband: float, fuge: float, streuung: float, rau: float, spur: float, splitt: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(DIR + "platten.gdshader")
	m.set_shader_parameter("korn", TexLib.texture("concrete", "albedo"))
	for k: Array in [["ton", ton], ["platte", platte], ["verband", verband], ["fuge", fuge], ["streuung", streuung], ["rau", rau], ["spur", spur], ["splitt", splitt]]:
		m.set_shader_parameter(k[0], k[1])
	return m


static func material(name_: String) -> Material:
	var key := "carola|" + name_
	var m := TexLib.get_shared(key)
	return m if m != null else TexLib.shared_material(key, _stoff(name_))


static func _stoff(name_: String) -> Material:
	match name_:
		"eisen":
			var a := ElbBridges._steel(Color("#4c565a"), 0.0, 0.52, 0.55)
			a.set_shader_parameter("bounce", 0.50)
			return a
		"eisen_hell":
			var a := ElbBridges._steel(Color("#7d888a"), 0.0, 0.48, 0.42)
			a.set_shader_parameter("bounce", 0.40)
			return a
		"guss":
			return ElbBridges._steel(Color("#3a4744"), 0.15, 0.44, 0.40)
		"guss_hell":
			return ElbBridges._steel(Color("#8a9293"), 0.15, 0.46, 0.35)
		"gelaender":
			return ElbBridges._steel(Color("#2c3538"), 0.30, 0.44, 0.35)
		"bronze":
			var br := ShaderMaterial.new()
			br.shader = load(DIR + "bronze.gdshader")
			return br
		"schiene":
			return ElbBridges._steel(Color("#8d8a85"), 0.85, 0.34, 0.25, 1.0)
		"zifferblatt":
			return ElbBridges._steel(Color("#ddd8c8"), 0.0, 0.35, 0.12)
		"instrument":
			return ElbBridges._steel(Color("#1c1a17"), 0.0, 0.40, 0.10)
		"tuerholz":
			return ElbBridges._steel(Color("#4b3322"), 0.0, 0.70, 0.40)
		"asphaltplatten":
			return _platten(Color("#56534f"), Vector2(0.25, 0.25), 0.5, 0.0035, 0.09, 0.84, 1.0, 0.5)
		"gussasphalt":
			return _platten(Color("#4b4947"), Vector2.ZERO, 0.0, 0.0, 0.0, 0.78, 0.0, 0.8)
		"bord":
			return ElbBridges._concrete(3, Color("#9a928a"), 0.55)
		"gehwegplatten":
			return _platten(Color("#8b857a"), Vector2(0.30, 0.30), 0.0, 0.004, 0.10, 0.90, 0.0, 0.0)
		"stufen":
			var st := ElbBridges._concrete(1, Color("#9d9281"), 0.65)
			st.set_shader_parameter("joint_len", 1.6)
			return st
		"laternenglas":
			var g := StandardMaterial3D.new()
			g.albedo_color = Color(0.80, 0.88, 0.90, 0.16)
			g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			g.roughness = 0.06
			g.cull_mode = BaseMaterial3D.CULL_DISABLED
			return g
		"leuchte_licht", "opalglas":
			var l := ShaderMaterial.new()
			l.shader = load(DIR + "glas.gdshader")
			l.set_shader_parameter("lamp", Color(1.0, 0.80, 0.52) if name_ == "opalglas" else Color(1.0, 0.76, 0.44))
			l.set_shader_parameter("power", 1.6 if name_ == "opalglas" else 7.0)
			return l
		"figurstein":
			var fs := ShaderMaterial.new()
			fs.shader = load(DIR + "figurstein.gdshader")
			fs.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
			fs.set_shader_parameter("face_rough", TexLib.texture("stone_face", "rough"))
			fs.set_shader_parameter("tile_m", TexLib.tile_size("stone_face"))
			return fs
		"elbstein", "elbstein_gesims", "elbstein_reihe", "elbstein_gesims_reihe":
			var ss := RenderUtil.kopie(BridgeMasonry.material())
			ss.set_shader_parameter("fresh_col", Vector3(0.490, 0.394, 0.276))
			ss.set_shader_parameter("aged_col", Vector3(0.296, 0.228, 0.162))
			ss.set_shader_parameter("crust_col", Vector3(0.085, 0.074, 0.064))
			ss.set_shader_parameter("age", 0.46 if name_.begins_with("elbstein_gesims") else 0.36)
			ss.set_shader_parameter("fresh_part", 0.10)
			ss.set_shader_parameter("sky_fill", 0.17)
			if name_.ends_with("_reihe"):
				ss.set_shader_parameter("age", 0.36 if name_.begins_with("elbstein_gesims") else 0.29)
				# Baluster, Pfosten und Konsolen teilen sich ein Netz. Jeder Einbauort bekommt seinen eigenen Stein: Verschiebung um
				# ganze Werkstücke (1,35 m, siehe joints_x für Bauart 4) nach der Lage des Exemplars
				ss.shader = WERKSTOFF_VORRAT.eigener(ss.shader.code.replace(REIHE_ALT, REIHE_NEU).replace(PATINA_ALT, PATINA_NEU))
			return ss
	return ElbBridges._make(name_, STOFF)
