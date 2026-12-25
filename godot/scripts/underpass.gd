class_name Underpass
extends RefCounted
## Unterführungen: Unter den Decks steht die Mauer des Widerlagers über die ganze Durchfahrt, davor liegt der Gehweg eben.
##
## Das Höhenraster der Karte kennt die Lage dieser Mauern nur verschliffen und ist unter Decks geschätzt. Zwischen Mauer und Gehweg blieb
## ein zackiger Wall stehen, hinter dem die Stützmauer der Karte verschwand (Bischofsplatz, Eschenstraße, Flügelweg, insgesamt 82 Straßenseiten).
## tools/widerlager.py rechnet Mauern, Gehweghöhen und Belag aus den Kartendaten nach widerlager.json, hier werden sie vor dem Bau der
## Kachel eingesetzt. Höhen und Mauern gehen über city["height_caps"] und city["barriers"]: Beide zählen zur Prüfsumme des Straßenraums
## (street_cache.gd), nur die betroffenen Kacheln werden neu gerechnet.

const FILE := "res://assets/bruecken/widerlager.json"
const THICK := 3.26             # FRONT + BACK aus tools/widerlager.py: Die Mauer deckt den tiefen Streifen dahinter mit ab

static var _all := {}
static var _read := false
static var _lock := Mutex.new()


static func _of(key: String) -> Dictionary:
	# Kacheln entstehen in mehreren Threads
	_lock.lock()
	if not _read:
		_read = true
		var got = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
		if got is Dictionary:
			_all = got
	var res: Dictionary = _all.get(key, {})
	_lock.unlock()
	return res


static func prepare(city: Dictionary, key: String) -> void:
	## Aufgerufen aus Tile.build nach RoadFix.apply, das city["_fix"] neu anlegt
	var d := _of(key)
	if d.is_empty() or not city.has("barriers"):
		return
	city["height_caps"] = (city.get("height_caps", []) as Array) + (d["kappen"] as Array)
	for m: Dictionary in d["mauern"]:
		var pts: Array = []
		var tops: Array = []
		for p: Array in m["p"]:
			pts.append([p[0], p[1]])
			tops.append(p[2])
		# keine "retaining_wall": Deren Umgebung gleicht terrain.gd an, hier stehen die Höhen schon fest
		(city["barriers"] as Array).append({"kind": "wall", "h": null, "mat": "sandstone", "bridge": false, "pts": pts, "thick": THICK,
			"top": tops, "bot": m["u"], "run": m["s"]})
	_feet((city.get("bridge_arches", {}) as Dictionary).get("tris", []), d)
	city["_fix"] = (city.get("_fix", []) as Array) + [Belag.new(d)]


static func _feet(tris: Array, d: Dictionary) -> void:
	## Pfeiler der Brücken steckten in dem Boden, der hier abgetragen wird, und hingen danach in der Luft. Die alte Höhe wird
	## mitgeprüft: Passen Kartendaten und widerlager.json nicht zusammen, bleibt die Fläche, wie sie ist
	var f: Array = d["fuesse"]
	for i in range(0, f.size() - 2, 3):
		var k := int(f[i])
		if k < tris.size() and absf(float(tris[k]) - float(f[i + 1])) < 0.02:
			tris[k] = f[i + 2]
	# Ersatzwiderlager flacher Decks: tief unter den Boden, damit Form und Reihenfolge der Dreiecke bleiben
	for i in d["weg"]:
		for k in range(int(i) * 9 + 1, int(i) * 9 + 9, 3):
			if k < tris.size():
				tris[k] = float(tris[k]) - 60.0


## Eintrag für city["_fix"] wie bei RoadFix: terrain.gd ruft _paint, bevor es den Straßenraum rechnet und ablegt
class Belag:
	extends RefCounted
	var _old: Array = []            # Bänder, in denen terrain.gd die Kantensteine der Kartenwege weglässt
	var _new: Array = []
	var _rows_px: Array

	func _init(d: Dictionary) -> void:
		_rows_px = d["gehweg"]
		for w: Array in d["wege"]:
			_old.append([PackedVector2Array([Vector2(w[0][0], w[0][1]), Vector2(w[1][0], w[1][1])]), float(w[2]) - 1.0, false])

	func _rows(_o: Vector2, _f: float, _last: Vector2i) -> Array:
		return []

	func _paint(mask: Image, _o: Vector2, f: float) -> void:
		## Zeilen zu 0,5 m: z, von, bis. Fahrbahn und vorhandener Gehweg behalten ihren Belag
		var k := f / 2.0
		for i in range(0, _rows_px.size(), 3):
			for z in range(int(float(_rows_px[i]) * k), maxi(int((float(_rows_px[i]) + 1.0) * k), int(float(_rows_px[i]) * k) + 1)):
				for x in range(int(float(_rows_px[i + 1]) * k), int(ceilf(float(_rows_px[i + 2]) * k))):
					var m := mask.get_pixel(x, z)
					if m.r + m.g + m.b < 0.5:
						mask.set_pixel(x, z, Color(0.0, 1.0, 0.0, m.a))
