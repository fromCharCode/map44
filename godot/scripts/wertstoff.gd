class_name Wertstoff
extends Node3D
## Die acht Wertstoffhöfe der Stadt: Friedrichstadt, Hammerweg, Johannstadt, Kaditz, Reick, Leuben, Loschwitz und Plauen.
## Lage jeder Mulde aus dem Luftbild, Modelle und Daten baut tools/blender/wertstoff/ (bausatz.py, hoefe.py), den Bodenbelag trägt tools/wertstoff/belag.py
## ein. Alle Höfe sind eben, die Mulden stehen auf dem Boden: Rampen gibt es an keinem der acht.
##
## tile.gd ruft daten() vor dem Gelände auf (Kartendaten: Häuser, Bäume, Leuchten, Autos) und boden() nach den Straßen (alles Sichtbare).

const VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/wertstoff/"
const NAH := 46.0                 # bis hier Modelle mit Beschlägen, danach die grobe Stufe
const WEIT := 420.0
const KLEIN := 170.0              # Kleinteile und Markierungen
const TAFEL_WEIT := 130.0
const ZELLE := 20.0               # m, so werden häufige Stücke aufgeteilt: Nur die nahe Gruppe zeigt die feine Stufe
const ZAUNFELD := 2.5             # Doppelstabmatte
const ZAUN_NAH := 22.0
const ZAUN_KARTE := 260.0
const ZAUN_GRUEN := Color(0.020, 0.070, 0.036)
const FIGUREN := [0.0, 60.0, 130.0, 230.0]
## landmark_stone.gdshader: hell, mittel, dunkel, Werte
const STEIN := {
	"Block": [[0.330, 0.315, 0.285], [0.255, 0.243, 0.220], [0.120, 0.114, 0.104], {"quader": Vector2(1.6, 0.8), "fuge": 0.012, "bosse": 0.03, "ton": 0.22, "neu": 0.08, "korn": 0.7, "schar": 0.0, "fahnen": 0.5}],
	"Mauer": [[0.235, 0.105, 0.072], [0.180, 0.078, 0.054], [0.085, 0.045, 0.034], {"quader": Vector2(0.25, 0.077), "fuge": 0.006, "bosse": 0.003, "ton": 0.18, "neu": 0.0}],
	"Blechweiss": [[0.560, 0.555, 0.530], [0.470, 0.465, 0.440], [0.300, 0.290, 0.265], {"fuge": 0.0, "falz": 0.25, "korn": 0.10, "rau": 0.5, "neu": 0.0, "fahnen": 0.16}],
	"Blechgrau": [[0.330, 0.335, 0.325], [0.265, 0.268, 0.258], [0.150, 0.148, 0.138], {"fuge": 0.0, "falz": 0.25, "korn": 0.10, "rau": 0.55, "metall": 0.1, "neu": 0.0, "fahnen": 0.22}],
}
## Kollision je Stück: Breite, Höhe, Länge. Ohne Eintrag ist das Stück durchlässig (Füllungen)
const HUELLE := {
	"mulde": Vector3(1.78, 1.55, 3.70), "mulde_deckel": Vector3(1.90, 2.10, 3.80), "mulde_kunst": Vector3(1.90, 1.80, 3.80), "abroll": Vector3(2.48, 2.35, 6.60), "presse": Vector3(2.48, 2.50, 6.60),
	"rollbehaelter": Vector3(1.37, 1.35, 1.07), "rollbehaelter_gelb": Vector3(1.37, 1.35, 1.07), "tonne": Vector3(0.60, 1.07, 0.78), "kleider": Vector3(1.15, 2.15, 1.12), "gitterbox": Vector3(1.24, 0.97, 0.84), "ibc": Vector3(1.20, 1.16, 1.00),
	"absetzkipper": Vector3(2.50, 2.90, 7.60), "radlader": Vector3(2.00, 2.60, 5.20), "sammelwagen": Vector3(2.55, 3.40, 7.90), "bagger": Vector3(2.90, 3.60, 5.00), "anhaenger": Vector3(1.50, 1.10, 2.40), "buero": Vector3(2.44, 2.80, 6.06), "tafel": Vector3(0.75, 1.70, 0.30),
	"hoftafel": Vector3(2.20, 2.40, 0.16), "hoftafel2": Vector3(2.20, 2.40, 0.16), "weissgeraete": Vector3(3.80, 1.60, 0.70), "silo": Vector3(3.00, 9.60, 3.00),
}

static var enabled := true
static var _daten := {}
static var _mats := {}
static var _netze := {}           # Name des Bauteils -> Netz
static var _zaun: Array = []      # Stäbe, Karte, Pfosten
static var _schloss := Mutex.new()


static func _lesen() -> Dictionary:
	_schloss.lock()
	if _daten.is_empty() and FileAccess.file_exists(DIR + "hoefe.json"):
		var js: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + "hoefe.json"))
		if js is Dictionary:
			_daten = js
	_schloss.unlock()
	return _daten


static func _hoefe(tile: Tile) -> Array:
	var alle := _lesen()
	return alle.keys().filter(func(nm: String) -> bool: return int(alle[nm]["kachel"][0]) == tile.e_km and int(alle[nm]["kachel"][1]) == tile.n_km)


## Kartendaten: ersetzte Häuser und Mauern, falsche Bäume (die Karte hält Silos und Container für Bäume), Mastleuchten, geparkte Autos
static func daten(tile: Tile) -> void:
	if not enabled:
		return
	for nm: String in _hoefe(tile):
		var h: Dictionary = _daten[nm]
		var city := tile.city
		var m := Vector3(h["mitte"][0], h["mitte"][1], h["mitte"][2])
		var weg: Array = h["weg"]
		if not weg.is_empty():
			city["buildings"] = (city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not String(b.get("gid", "")) in weg)
		for b: Dictionary in city["buildings"]:
			var ton: String = (h["dach"] as Dictionary).get(String(b.get("gid", "")), "")
			if ton != "":
				b["roof_col"] = ton
		var kaesten: Array = []           # Grundflächen: Transform2D in den Kasten, halbe Größe
		for s: Array in h["stuecke"]:
			if HUELLE.has(s[0]):
				var g: Vector3 = HUELLE[s[0]]
				kaesten.append([Transform2D(-float(s[3]), Vector2(s[1], s[2])).affine_inverse(), Vector2(g.x, g.z) * 0.5])
		for f: Array in h["fest"]:
			kaesten.append([Transform2D(-deg_to_rad(f[6]), Vector2(float(f[0]) + m.x, float(f[2]) + m.z)).affine_inverse(), Vector2(f[3], f[5]) * 0.5])
		var innen := func(p: Vector2, rand: float) -> bool:
			return p.distance_squared_to(Vector2(m.x, m.z)) < 14400.0 and kaesten.any(func(k: Array) -> bool:
				var q: Vector2 = ((k[0] as Transform2D) * p).abs() - (k[1] as Vector2)
				return q.x < rand and q.y < rand)
		# In Bauten, Mulden und Wänden wächst nichts: Sträucher kamen sonst durch Wand und Dach
		var frei: Array = (city.get("boden_frei", []) as Array).duplicate()
		var lager := kaesten.size() > 300      # Behälterlager Hammerweg: Die Tonnen stehen zu Hunderten auf blankem Beton, dort wächst ohnehin nichts
		for k: Array in kaesten:
			if lager and (k[1] as Vector2).x < 0.8:
				continue
			var lage := (k[0] as Transform2D).affine_inverse()
			var halb: Vector2 = (k[1] as Vector2) + Vector2(0.7, 0.7)
			var ring: Array = []
			for e: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				var q := lage * (e * halb)
				ring.append([q.x, q.y])
			frei.append([ring])
		var haeuser: Array[PackedVector2Array] = []
		var asphalt: Array[PackedVector2Array] = []           # dort stehen Bäume der Karte, die es auf keinem Luftbild gibt
		for b: Array in h["boden"]:
			if int(b[0]) == 7:
				var eck := PackedVector2Array()
				for i in range(0, (b[1] as Array).size(), 2):
					eck.append(Vector2(b[1][i], b[1][i + 1]))
				asphalt.append(eck)
		for u: Array in h["haus"]:
			var ring: Array = []
			var eck := PackedVector2Array()
			for i in range(0, u.size(), 2):
				ring.append([u[i], u[i + 1]])
				eck.append(Vector2(u[i], u[i + 1]))
			frei.append([ring])
			haeuser.append(eck)
		city["boden_frei"] = frei
		city["trees"] = (city["trees"] as Array).filter(func(t: Array) -> bool:
			var p := Vector2(t[0], t[1])
			return not innen.call(p, 0.6) and not (haeuser + asphalt).any(func(r: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(p, r)))
		# Mauern der Karte, an deren Stelle die Blockwände des Modells stehen
		city["barriers"] = (city["barriers"] as Array).filter(func(w: Dictionary) -> bool:
			if String(w.get("kind", "")) != "wall" or (w["pts"] as Array).size() < 2:
				return true
			var drin := 0
			for i in range(1, (w["pts"] as Array).size()):
				var a: Array = w["pts"][i - 1]
				var b: Array = w["pts"][i]
				if innen.call(Vector2(float(a[0]) + float(b[0]), float(a[1]) + float(b[1])) * 0.5, 0.7):
					drin += 1
			return drin * 2 < (w["pts"] as Array).size() - 1)
		var wege: Array = (h["wege"] as Array).map(func(w: float) -> int: return int(w))
		for e: Dictionary in (city.get("graph", {}) as Dictionary).get("edges", []):
			if not wege.is_empty() and int(e.get("wid", 0)) in wege:
				e["cls"] = "track"            # LaneNet.NO_CAR: befahrbar für den Spieler, kein Verkehr
		for l: Array in h["leuchten"]:
			(city["lamps"] as Array).append([l[0], l[1], m.y - 0.5, 0])
		for a: Array in h["autos"]:
			(city["parked"] as Array).append([a[0], a[1], a[2], int(a[3])])


static func boden(tile: Tile, noise: Texture2D) -> void:
	if not enabled:
		return
	for nm: String in _hoefe(tile):
		if World.quitting:
			return
		var t0 := Time.get_ticks_msec()
		var modul := Wertstoff.new()
		modul.name = "Wertstoffhof_" + nm.to_pascal_case()
		modul.bauen(nm, tile.terrain, noise)
		tile._mods.append(modul)
		if Time.get_ticks_msec() - t0 > 150: print("Wertstoffhof %s: %d ms" % [nm, Time.get_ticks_msec() - t0])


func bauen(nm: String, t: Terrain, noise: Texture2D) -> void:
	_werkstoffe(noise)
	var h: Dictionary = _daten[nm]
	var m := Vector3(h["mitte"][0], h["mitte"][1], h["mitte"][2])
	var fest := StaticBody3D.new()
	fest.name = "Fest"
	fest.collision_layer = 1
	fest.set_meta("kind", "landmark")
	if h["modell"]:
		_festes(nm, m, t)
	for f: Array in h["fest"]:
		_kasten(fest, Transform3D(Basis(Vector3.UP, deg_to_rad(f[6])), m + Vector3(f[0], f[1], f[2])), Vector3(f[3], f[4], f[5]))
	_stuecke(h["stuecke"], t, fest)
	for z: Array in h["zaun"]:
		_zaunzug(z[1], z[0], t, fest)
	_leute(h["leute"], t, hash(nm))
	add_child(fest)


static func _kasten(fest: StaticBody3D, xf: Transform3D, g: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var form := BoxShape3D.new()
	form.size = g
	cs.shape = form
	cs.transform = xf
	fest.add_child(cs)


## Hallen, Blockwände, Platten und Markierungen des Hofs in einem Stück
func _festes(nm: String, ort: Vector3, t: Terrain) -> void:
	var pfad := DIR + "hof_%s.glb" % nm
	var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
	if szene == null:
		push_warning("Wertstoff: %s fehlt" % pfad)
		return
	var wurzel := szene.instantiate()
	for n in wurzel.find_children("*", "MeshInstance3D", true, false):
		var mi := MeshInstance3D.new()
		mi.name = n.name
		mi.mesh = (n as MeshInstance3D).mesh
		if String(n.name) == "boden":
			mi.mesh = _aufgelegt(mi.mesh, ort, t)
		mi.position = ort
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = (WEIT if String(n.name) == "bau" else KLEIN) + RenderUtil.mesh_half(mi.mesh)
		for i in mi.mesh.get_surface_count():
			var w := mi.mesh.surface_get_material(i)
			var art := String(w.resource_name) if w != null else ""
			if _mats.has(art):
				mi.set_surface_override_material(i, _mats[art])
			else:
				push_warning("Wertstoff: Werkstoff fehlt: %s" % art)
		add_child(mi)
	wurzel.free()


static func _aufgelegt(vorlage: Mesh, ort: Vector3, t: Terrain) -> ArrayMesh:
	## Platten und Markierungen: y der Vorlage ist der Abstand zum Boden. Die Höhen stehen erst nach dem Einebnen der Fahrbahnen fest
	var aus := ArrayMesh.new()
	var hoch := {}                     # Nachbarfelder teilen ihre Ecken
	for i in vorlage.get_surface_count():
		var felder := vorlage.surface_get_arrays(i)
		var v: PackedVector3Array = felder[Mesh.ARRAY_VERTEX]
		for j in v.size():
			var p := Vector2(v[j].x, v[j].z)
			if not hoch.has(p):
				hoch[p] = t.height_at(ort.x + p.x, ort.z + p.y) - ort.y
			v[j].y += float(hoch[p])
		felder[Mesh.ARRAY_VERTEX] = v
		aus.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, felder)
		aus.surface_set_material(i, vorlage.surface_get_material(i))
	return aus


func _stuecke(liste: Array, t: Terrain, fest: StaticBody3D) -> void:
	var je := {}
	var zahl := {}
	for s: Array in liste:
		zahl[s[0]] = int(zahl.get(s[0], 0)) + 1
	for s: Array in liste:
		var art: String = s[0]
		var x: float = s[1]
		var z: float = s[2]
		var dreh := Basis(Vector3.UP, float(s[3]))
		var g: Vector3 = HUELLE.get(art, Vector3(1.7, 1.0, 3.4))
		# Stücke kippen mit dem Gelände: Höhe vorn, hinten, links und rechts
		var vor := dreh * Vector3(0, 0, -g.z * 0.42)
		var re := dreh * Vector3(g.x * 0.42, 0, 0)
		var hv := t.ground_at(x + vor.x, z + vor.z)
		var hh := t.ground_at(x - vor.x, z - vor.z)
		var hr := t.ground_at(x + re.x, z + re.z)
		var hl := t.ground_at(x - re.x, z - re.z)
		var hoch := Vector3.UP
		if art not in ["silo", "buero", "tafel", "hoftafel", "hoftafel2"]:
			hoch = (2.0 * re + Vector3(0, hr - hl, 0)).cross(2.0 * vor + Vector3(0, hv - hh, 0)).normalized()
			hoch = hoch if hoch.y > 0.0 else -hoch
		var lage := Basis(Quaternion(Vector3.UP, hoch)) * dreh
		var o := Vector3(x, (hv + hh + hr + hl) * 0.25, z) + hoch * float(s[6])
		var gruppe := art
		if int(zahl[art]) > 40:
			gruppe = "%s %d %d" % [art, floori(x / ZELLE), floori(z / ZELLE)]
		if not je.has(gruppe):
			je[gruppe] = [[], []]
		(je[gruppe][0] as Array).append(Transform3D(lage * Basis.from_scale(Vector3(s[7], s[8], s[9])), o))
		(je[gruppe][1] as Array).append(Color(s[4][0], s[4][1], s[4][2], float(s[5])))
		if HUELLE.has(art):
			_kasten(fest, Transform3D(lage, o + hoch * g.y * 0.5), g)
	for gruppe: String in je:
		var art := gruppe.get_slice(" ", 0)
		var xfs: Array = je[gruppe][0]
		var halb := RenderUtil.half_extent(xfs)
		var weit := TAFEL_WEIT if art in ["tafel", "gitterbox", "ibc"] else WEIT
		for st in 2:
			var netz: Mesh = _netze.get(art + ["_nah", "_fern"][st])
			if netz == null:
				push_warning("Wertstoff: Bauteil fehlt: %s" % art)
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = netz
			RenderUtil.fill_multimesh(mm, xfs, Transform3D.IDENTITY, [], je[gruppe][1])
			var mi := MultiMeshInstance3D.new()
			mi.name = "%s_%d" % [gruppe.replace(" ", "_"), st]
			mi.multimesh = mm
			mi.material_override = _mats["Satz"]
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.visibility_range_begin = 0.0 if st == 0 else NAH + halb
			mi.visibility_range_end = NAH + halb if st == 0 else weit + halb
			if art.begins_with("f_"):
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # liegt in der Mulde, deren Wand wirft den Schatten
			add_child(mi)


## Doppelstabmattenzaun, grün beschichtet (so auf den Straßenfotos von Hammerweg und Friedrichstadt)
func _zaunzug(c: Array, hoch: float, t: Terrain, fest: StaticBody3D) -> void:
	_zaunnetze()
	var felder: Array = []
	var pfosten: Array = []
	for i in range(0, c.size() - 2, 2):
		var a := Vector2(c[i], c[i + 1])
		var b := Vector2(c[i + 2], c[i + 3])
		var n := maxi(1, roundi(a.distance_to(b) / ZAUNFELD))
		for k in n + 1:
			var p := a.lerp(b, float(k) / n)
			var yp := t.ground_at(p.x, p.y)
			if k < n or i + 4 >= c.size():
				pfosten.append(Transform3D(Basis(Vector3.UP, atan2(a.y - b.y, b.x - a.x)) * Basis.from_scale(Vector3(1, hoch / 2.0, 1)), Vector3(p.x, yp, p.y)))
			if k == n:
				continue
			var q := a.lerp(b, float(k + 1) / n)
			var yq := t.ground_at(q.x, q.y)
			var d := (q - p).normalized()
			felder.append(Transform3D(Basis(Vector3(q.x - p.x, yq - yp, q.y - p.y), Vector3(0, hoch / 2.0, 0), Vector3(-d.y, 0, d.x)), Vector3((p.x + q.x) * 0.5, (yp + yq) * 0.5, (p.y + q.y) * 0.5)))
			_kasten(fest, Transform3D(Basis(Vector3.UP, atan2(p.y - q.y, q.x - p.x)), Vector3((p.x + q.x) * 0.5, (yp + yq) * 0.5 + hoch * 0.5 - 0.2, (p.y + q.y) * 0.5)), Vector3(p.distance_to(q), hoch + 0.4, 0.08))
	# Je 30 m ein Netz: Die Stäbe stehen nur im Nahbereich, ein Netz über den ganzen Hof zöge sie überall mit
	var je := {}
	for xf: Transform3D in felder:
		var k := Vector2i(floori(xf.origin.x / 30.0), floori(xf.origin.z / 30.0))
		if not je.has(k):
			je[k] = []
		(je[k] as Array).append(xf)
	for k: Vector2i in je:
		_zaunteil(0, je[k], ZAUN_NAH + 3.0)
	_zaunteil(1, felder, ZAUN_KARTE)
	_zaunteil(2, pfosten, ZAUN_KARTE)


func _zaunteil(art: int, xfs: Array, weit: float) -> void:
	var mi := Vorgarten._instanz(_zaun[art], true)
	var farben: Array = []
	farben.resize(xfs.size())
	farben.fill(ZAUN_GRUEN)
	RenderUtil.fill_multimesh(mi.multimesh, xfs, Transform3D.IDENTITY, farben)
	mi.visibility_range_end = weit + RenderUtil.half_extent(xfs)
	if art != 1:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(mi)


static func _zaunnetze() -> void:
	_schloss.lock()
	if _zaun.is_empty():
		var eisen := Vorgarten._stoff("", 0.55, 0.1)
		var staebe := Vorgarten.Netz.new()
		for k in 50:
			staebe.stab((k + 0.5) / 50.0 - 0.5, 0.05, 2.02, 0.006 / ZAUNFELD, 0.006, 0.0)
		for k in 11:
			for s: float in [-1.0, 1.0]:
				staebe.kasten(Vector3(0, 0.06 + k * 0.19, 0.007 * s), Vector3(1.0, 0.008, 0.008))
		var karte := Vorgarten.Netz.new()
		karte.karte(0.0, 2.0)
		var pfosten := Vorgarten.Netz.new()
		pfosten.stab(0.0, -0.3, 2.06, 0.06, 0.04, 0.0)
		for k in 3:
			pfosten.kasten(Vector3(0, 0.3 + k * 0.75, 0.03), Vector3(0.05, 0.05, 0.03))
		_zaun = [staebe.fertig(eisen), karte.fertig(_zaunkarte()), pfosten.fertig(eisen)]
	_schloss.unlock()


## Matte aus der Ferne: Stäbe von 6 mm sind dann schmaler als ein Bildpunkt, es bleibt ein grüner Schleier mit dichteren Querstäben
static func _zaunkarte() -> StandardMaterial3D:
	var img := Image.create(200, 80, true, Image.FORMAT_RGBA8)
	for x in 200:
		for y in 80:
			var dicht := 0.85 if x % 4 == 1 else 0.0
			if y % 8 == 3:
				dicht = 0.90
			img.set_pixel(x, y, Color(1, 1, 1, dicht))
	var m := Vorgarten._kartenstoff(img)
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	m.distance_fade_min_distance = ZAUN_NAH - 4.0
	m.distance_fade_max_distance = ZAUN_NAH + 3.0
	return m


## Besucher und Beschäftigte: [x, z, Blickrichtung (Kompass), 1 = Beschäftigte in Orange]. Gleiche Figuren wie an Deck der Schiffe
func _leute(liste: Array, t: Terrain, saat: int) -> void:
	Boats._gaeste_laden()
	var z := RandomNumberGenerator.new()
	z.seed = saat
	var wer := {}
	for p: Array in liste:
		var k: String = ("steht0" if z.randf() < 0.5 else "steht1") + ("_dienst" if int(p[3]) == 1 else "")
		if not wer.has(k):
			wer[k] = [[], []]
		(wer[k][0] as Array).append(Transform3D(Basis(Vector3.UP, -deg_to_rad(float(p[2]) + z.randf_range(-8, 8))).scaled(Vector3.ONE * z.randf_range(0.95, 1.05)), Vector3(p[0], t.ground_at(p[0], p[1]), p[1])))
		(wer[k][1] as Array).append(Color(z.randf() * z.randf(), z.randf(), 0.62 if int(p[3]) == 1 else z.randf(), 0.1 if int(p[3]) == 1 else z.randf()))
	for k: String in wer:
		var netze: Array = Boats._gast_netze.get(k.trim_suffix("_dienst"), [])
		for st in mini(netze.size(), 3):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = netze[st]
			RenderUtil.fill_multimesh(mm, wer[k][0], Transform3D.IDENTITY, [], wer[k][1])
			var mi := MultiMeshInstance3D.new()
			mi.name = "%s_%d" % [k, st]
			mi.multimesh = mm
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if st == 1 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_begin = FIGUREN[st]
			mi.visibility_range_end = FIGUREN[st + 1]
			if k.ends_with("_dienst"):
				mi.material_override = _mats["Dienst"]
			add_child(mi)


static func _werkstoffe(noise: Texture2D) -> void:
	_schloss.lock()
	if _mats.is_empty():
		var satz := ShaderMaterial.new()
		satz.shader = load("res://shaders/wertstoff_lack.gdshader")
		satz.set_shader_parameter("noise_tex", noise)
		satz.set_shader_parameter("blatt_tex", load(DIR + "schilder.png"))
		_mats["Satz"] = satz
		for nm: String in STEIN:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/landmark_stone.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(STEIN[nm][i][0], STEIN[nm][i][1], STEIN[nm][i][2]))
			for k: String in STEIN[nm][3]:
				m.set_shader_parameter(k, STEIN[nm][3][k])
			_mats[nm] = m
		# Arbeitskleidung: derselbe Shader, das achte Oberteil in Warnorange statt Ocker
		var dienst := ShaderMaterial.new()
		dienst.shader = VORRAT.eigener((load("res://shaders/ship_guest.gdshader") as Shader).code.replace("vec3(0.46, 0.30, 0.055)", "vec3(0.66, 0.135, 0.012)"))
		_mats["Dienst"] = dienst
		var satznetze := (load(DIR + "bausatz.glb") as PackedScene).instantiate()
		for n in satznetze.find_children("*", "MeshInstance3D", true, false):
			_netze[String(n.name)] = (n as MeshInstance3D).mesh
		satznetze.free()
	_schloss.unlock()
