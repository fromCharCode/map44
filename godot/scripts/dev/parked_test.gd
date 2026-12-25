extends SceneTree
## Selbsttest der geparkten Autos ohne Fenster und ohne Stadtaufbau: Netze der Stufen, Knoten und Dreiecke je Kachel, Neigung,
## Wechsel der Stufen bei einer Vorbeifahrt, Anstoßen. Beendet sich mit Rückgabewert 1, wenn etwas nicht stimmt.
##   godot --headless --path . -s res://scripts/dev/parked_test.gd -- [Kachel …]

## Gemeldete Stellen: Hier darf kein Auto stehen. Terrassenufer: Mauer der Brühlschen Terrasse läuft durch die Plätze.
## Helfenberger Grund: Die Platzreihe liegt in der Böschung über dem Ende der Zufahrt.
const FREE := {
	"410_5656": [Vector2(646.70, -354.35), Vector2(641.60, -355.37), Vector2(654.35, -352.81)],
	"418_5652": [Vector2(8479.16, 2320.76), Vector2(8474.88, 2323.54), Vector2(8468.47, 2327.71), Vector2(8466.33, 2329.10),
		Vector2(8464.19, 2330.49), Vector2(8462.05, 2331.87), Vector2(8483.25, 2313.06), Vector2(8487.52, 2310.27),
		Vector2(8491.79, 2307.49), Vector2(8493.93, 2306.09), Vector2(8496.07, 2304.70)],
}
var bad := 0
var tiles: PackedStringArray = []


func _initialize() -> void:
	tiles = OS.get_cmdline_user_args()
	if tiles.is_empty():
		tiles = ["410_5656", "412_5656", "418_5652"]
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func ok(what: String, cond: bool) -> void:
	if not cond:
		bad += 1
		print("FEHLER ", what)


func _tris(m: Mesh) -> int:
	var n := 0
	for i in m.get_surface_count():
		n += (m.surface_get_arrays(i)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return n


func _run() -> void:
	ParkedCars.prewarm()
	print("Hülle %d Dreiecke, Schattenkörper %d" % [_tris(CarStages.hull_mesh()), _tris(CarStages.shade_mesh())])
	ok("Hülle unter 300", _tris(CarStages.hull_mesh()) < 300)
	ok("Schattenkörper unter 100", _tris(CarStages.shade_mesh()) < 100)
	var pts := (CarStages.cache["points"] as ImageTexture).get_image()
	for f in ParkedCars.SIZES:
		var me := CarStages.mid_mesh(f)
		var bb := me.get_aabb()
		var hull := AABB(Vector3.ZERO, Vector3.ZERO)
		for i in range(4, 200):                    # die ersten vier Ecken sind der Bodenfleck
			var c := pts.get_pixel(i, CarStages.row_of(f) * 2)
			hull = hull.expand(Vector3(c.r, c.g, c.b))
		ok("Mittelstufe " + f, _tris(me) <= 5000 and me.get_surface_count() == 1)
		ok("Hülle so lang wie die Mittelstufe " + f, absf(hull.size.z - bb.size.z) < 0.12 and absf(hull.size.y - bb.size.y) < 0.25)
		print("  %-24s %d Dreiecke, %.2f x %.2f x %.2f m, Hülle %.2f x %.2f x %.2f m" % [f, _tris(me), bb.size.x, bb.size.y, bb.size.z, hull.size.x, hull.size.y, hull.size.z])
	var base := OS.get_environment("MAP44_DATA")
	if base == "":
		base = "user://data"
	for k in tiles:
		_tile(base + "/tiles/" + k + "/", k)
	print("Selbsttest geparkte Autos: ", "in Ordnung" if bad == 0 else "%d Fehler" % bad)
	quit(1 if bad > 0 else 0)


func _tile(dir: String, k: String) -> void:
	var city: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "city.json"))
	var ab := k.split("_")
	var ter := Terrain.new()                       # Boden wie im Spiel (Mauern, Treppen, Bordsteine), ohne Bodenbilder
	ter.data_dir = dir
	ter.center = Tile.center_of(int(ab[0]), int(ab[1]))
	ter.heights = Landmarks.ebnen(FileAccess.get_file_as_bytes(dir + "terrain.f32").to_float32_array(), ter.grid_w, ter.center)
	ter._s0 = Image.load_from_file(dir + "splat0.png")
	ter._s0.generate_mipmaps()
	ter.material = ShaderMaterial.new()
	ter.set_roads(city)
	var t0 := Time.get_ticks_msec()
	var pc := ParkedCars.new()
	pc.build(ter, {"parked": city["parked"], "barriers": city.get("barriers", []), "manholes": [], "grates": []})
	var ms := Time.get_ticks_msec() - t0
	root.add_child(pc)
	var steep := 0
	for sp in pc._spots:
		if (sp[3] as Transform3D).basis.y.angle_to(Vector3.UP) > deg_to_rad(15.5):
			steep += 1
		for q: Vector2 in FREE.get(k, []):
			ok("Auto bei %.1f / %.1f" % [q.x, q.y], q.distance_to(Vector2(sp[0].x, sp[0].z)) > 0.5)
	ok("Neigung", steep == 0)
	print("%s: %d Autos (%d weggelassen), %d Geometrieknoten, Aufbau %d ms, steiler als 15,5°: %d" % [k, pc._spots.size(),
		(city["parked"] as Array).size() - pc._spots.size(), pc._hulls.size(), ms, steep])
	# Vorbeifahrt mit 20 m/s an der dichtesten Zelle entlang
	var best := PackedInt32Array()
	for c in pc._cells:
		if (pc._cells[c] as PackedInt32Array).size() > best.size():
			best = pc._cells[c]
	var goal: Vector3 = pc._spots[best[best.size() / 2]][0]
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.make_current()
	var most := 0
	var sum := 0
	var peak := 0
	var full := 0
	for n in 900:
		cam.global_position = goal + Vector3(-150.0 + n / 3.0, 1.6, 2.0)
		var u := Time.get_ticks_usec()
		pc._process(1.0 / 60.0)
		u = Time.get_ticks_usec() - u
		sum += u
		peak = maxi(peak, u)
		most = maxi(most, pc._act.size())
		full = maxi(full, pc._near.size())
		if n % 60 == 0:
			for i in pc._spots.size():
				var d := cam.global_position.distance_to(pc._spots[i][0])
				if d < 63.0 and not pc._act.has(i):
					ok("Auto bei %.0f m ohne Mittelstufe" % d, false)
			ok("volle Modelle höchstens %d" % ParkedCars.NEAR_MAX[2], ParkedCars._near_total <= ParkedCars.NEAR_MAX[2])
	# stehen bleiben: die nächsten Autos müssen voll sein und die Mittelstufe darüber verschwunden
	cam.global_position = goal + Vector3(0, 1.6, 2.5)
	for n in 120:
		pc._process(1.0 / 60.0)
	var w := pc._want.duplicate()
	for n in mini(w.size(), ParkedCars.NEAR_MAX[2] - 2):
		ok("Rang %d hat das volle Modell" % n, pc._near.has(w[n][1]))
		if pc._near.has(w[n][1]):
			ok("Mittelstufe aufgelöst", pc._act[w[n][1]][2] == 0.0)
	print("  Vorbeifahrt: höchstens %d Autos in der Mittelstufe, %d voll, Rechenzeit im Mittel %d µs, höchstens %d µs, Geometrieknoten jetzt %d" % [most, full,
		sum / 900, peak, pc.find_children("*", "GeometryInstance3D", true, false).size()])
	# anstoßen
	var hit: int = w[0][1]
	var found := 0
	for b in pc.get_children():
		if b is StaticBody3D:
			for cs in b.get_children():
				var pk: Array = cs.get_meta("pk")
				if pk[0] == pc._spots[hit][1] and pk[1] == pc._spots[hit][2]:
					found += 1
					pc.knock(cs, Vector3(2, 0, 0), 0.4)
	ok("genau eine Kollisionsbox je Auto", found == 1)
	ok("angestoßenes Auto ist frei", not pc._spots[hit][6] and not pc._near.has(hit) and not pc._act.has(hit))
	ok("Wrack steht da", pc.find_child("ParkedWreck", false, false) != null)
	# wieder einparken, wie es TrafficParking macht
	pc._spots[hit][6] = true
	pc._show_far(pc._spots[hit], true)
	pc._process(1.0 / 60.0)
	ok("eingeparktes Auto ist zurück", pc._act.has(hit))
	cam.global_position = goal + Vector3(5000, 1.6, 0)
	pc._process(1.0 / 60.0)
	ok("nach dem Wegfahren ist alles frei", pc._act.is_empty() and pc._near.is_empty() and ParkedCars._near_total == 0)
	for p in pc._pools:
		ok("Vorrat " + p, pc._pools[p].count == 0)
	pc.free()
	ter.free()
	cam.free()
