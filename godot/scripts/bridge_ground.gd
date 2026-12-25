class_name BridgeGround
extends RefCounted
## Boden rings um die Nossener Brücke und an den Flanken des Bahndamms an der Weißeritz. Die Karte führt die Umgebung der
## Nossener Brücke als Baufläche, die Bodenmaske machte daraus einen Platz mit Großpflaster auf Böschungen und unter Bäumen; die
## Dammflanken lässt sie offen. tools/bauflaeche.py hat die Flächen aus dem Luftbild neu eingeteilt: bewachsene Böschung,
## gesperrte Nordfahrbahn mit Gehweg, Schotter unter der Brücke.

const FILE := "res://assets/bruecken/boden.json"
const KEYS := ["408_5654", "408_5656"]
const CELL := 28.0
const MASK := [Color(0, 0, 0, 0), Color(1, 0, 0, 0), Color(0, 1, 0, 0), Color(0, 0, 0, 0)]        # Böschung, Fahrbahn, Gehweg, Schotter
const KLASSE := [4, 0, 0, 16, 4]           # Rotkanal des Belagsbildes: 4 * Klasse aus tools/grundflaechen.py, 1 Rasen, 4 Splitt

static var _data := {}


static func _of(t: Terrain) -> Dictionary:
	## Daten der Kachel, leer = nichts zu tun
	var key := t.data_dir.trim_suffix("/").get_file()
	if not key in KEYS:
		return {}
	if _data.is_empty():
		var js = JSON.parse_string(FileAccess.get_file_as_string(FILE))
		if js is Dictionary:
			_data = js
	return _data.get(key, {})


static func paint(t: Terrain) -> void:
	## Bodenmaske, aufgerufen aus RailDam.fill (Terrain._level_steps)
	var m := t._s0
	var z: Array = _of(t).get("zeilen", [])
	if m == null or z.is_empty():
		return
	var k := m.get_width() / 4000.0
	for i in range(0, z.size(), 4):
		if int(z[i + 3]) >= MASK.size():        # Art 4: Maske bleibt, nur die Klasse ändert sich
			continue
		var a := Vector2i((Vector2(float(z[i + 1]), float(z[i])) * k).floor())
		var b := Vector2i((Vector2(float(z[i + 2]), float(z[i]) + 1.0) * k).ceil())
		m.fill_rect(Rect2i(a, b - a), MASK[int(z[i + 3])])
	if m.has_mipmaps():
		m.generate_mipmaps()


static func classes(t: Terrain, img: Image) -> void:
	## Klasse der Grundfläche ins Belagsbild (1 m je Bildpunkt), damit auf den Böschungen Rasen wächst. Aufgerufen aus StreamBank.paint
	var k := img.get_width() / 4000.0
	var z: Array = _of(t).get("zeilen", [])
	for i in range(0, z.size(), 4):
		if int(z[i]) % 2 == 0:
			var a := int(round(float(z[i + 1]) * k))
			img.fill_rect(Rect2i(a, int(float(z[i]) * k), int(round(float(z[i + 2]) * k)) - a, 1), Color8(KLASSE[int(z[i + 3])], 0, 0))


static func build(parent: Node3D, t: Terrain) -> void:
	## Gebüsch auf den Böschungen, Standorte aus dem Luftbild. Fester Startwert, damit es beim Wiederkommen gleich steht
	var p: Array = _of(t).get("busch", [])
	if p.is_empty() or TreeModels._shrub.is_empty():
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 1964
	var sets := {}                                       # Feld und Modell -> Standorte: Die Sichtweite zählt ab der Mitte der Gruppe
	for i in range(0, p.size(), 2):
		var x := float(p[i])
		var z := float(p[i + 1])
		var s := rng.randf_range(0.65, 1.3)
		var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.8, 1.1), s))
		var key := [floori(x / CELL), floori(z / CELL), ["strauch_a", "strauch_b", "strauch_c"][rng.randi() % 3]]
		if not sets.has(key):
			sets[key] = []
		(sets[key] as Array).append(Transform3D(b, Vector3(x, t.ground_at(x, z) - 0.08, z)))
	for key: Array in sets:
		GroundCover.add_shrubs(parent, key[2], sets[key], CELL * 0.72, 260.0, true, true)
