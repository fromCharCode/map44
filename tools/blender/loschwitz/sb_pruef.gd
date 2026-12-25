extends SceneTree
# Eingriffe in die Kartendaten, Geländekappung und Fahrplan der Schwebebahn ohne Modelle und ohne Fenster
func _initialize() -> void:
	var dir := OS.get_cmdline_user_args()[0]
	var city: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "/416_5656/city.json"))
	var vorher := {}
	for k: String in ["buildings", "steps", "trees", "lamps", "lamps0", "barriers"]: vorher[k] = (city.get(k, []) as Array).duplicate(true)
	var m := Loschwitz.new()
	var t0 := Time.get_ticks_usec()
	m._karte(city, Loschwitz.LISTE[0])
	print("Karte in %.1f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	for k: String in vorher:
		var a: Array = vorher[k]; var b: Array = city.get(k, [])
		var anders := 0
		if a.size() == b.size():
			for i in a.size():
				if a[i] != b[i]:
					anders += 1
					if k != "barriers": print("   ", k, " ", a[i], " -> ", b[i])
		print("%s: %d -> %d, geändert %d" % [k, a.size(), b.size(), anders])
	for b: Dictionary in city["barriers"]:
		for p: Array in b["pts"]:
			if Vector2(p[0], p[1]).distance_to(Vector2(6273.7, -332.7)) < 9.0: print("   Mauer ", b["pts"]); break
	for s: Array in city["life"]["shops"]:
		if String(s[0]).begins_with("DESNATPU1000GMdW"): print("   Laden ", s)
	# Fahrplan mit Platzhaltern statt der Wagenmodelle
	var bahn := Bergbahnen.new()
	bahn._plan = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/loschwitz/schwebebahn.json"))
	bahn.t0 = bahn._plan["t0"]
	for p: Array in bahn._plan["achse"]: bahn.achse.append(Vector3(p[0], p[1], p[2]))
	bahn._weg.append(0.0)
	for i in bahn.achse.size() - 1: bahn._weg.append(bahn._weg[i] + bahn.achse[i].distance_to(bahn.achse[i + 1]))
	bahn._von = bahn._weg_bei(bahn._plan["halt_tal"]); bahn._bis = bahn._weg_bei(bahn._plan["halt_berg"])
	for i in 2:
		var w := Node3D.new(); bahn.add_child(w); bahn._wagen.append(w)
	m.add_child(bahn); root.add_child(m)
	m._waehle(bahn); bahn._neigung = 0.33; bahn._zapfen = 2.35 * sqrt(1.0 + 0.33 * 0.33)
	await process_frame
	bahn.set_process(false)
	for tempo: float in [1.0, 60.0]:
		bahn._minute = -1; bahn._fahrt = -1.0
		var uhr := 9.0 * 3600.0 + 1700.0; var fahrten := 0; var alt := -1.0; var sprung := 0.0; var pos := Vector3.INF; var min_ab := 1e9
		var halt := []
		for i in int(3 * 3600 / 0.1 / (1.0 if tempo == 1.0 else 3.0)):
			uhr += 0.1 * tempo
			Timetable.hours = fposmod(uhr / 3600.0, 24.0)
			bahn._process(0.1)
			if bahn._fahrt >= 0.0 and alt < 0.0:
				fahrten += 1
				if halt.size() < 4: halt.append("%02d:%02d" % [int(Timetable.hours), int(fposmod(Timetable.hours * 60.0, 60.0))])
			alt = bahn._fahrt
			if pos != Vector3.INF: sprung = maxf(sprung, pos.distance_to(bahn._wagen[0].position))
			pos = bahn._wagen[0].position
			min_ab = minf(min_ab, bahn._wagen[0].position.distance_to(bahn._wagen[1].position))
		print("Uhr %dfach: %d Fahrten, Abfahrten %s, größter Schritt je 0,1 s %.3f m, kleinster Abstand der Wagen %.2f m" % [int(tempo), fahrten, halt, sprung, min_ab])
	bahn._fahrt = 100.0
	var n := 20000
	t0 = Time.get_ticks_usec()
	for i in n: bahn._fahrt = 100.0 + (i % 100) * 0.01; bahn._process(0.0)
	print("Betrieb: %.4f ms je Bild" % ((Time.get_ticks_usec() - t0) / 1000.0 / n))
	# Schneise: Bäume und Bewuchsbild mit denselben Regeln wie im Spiel
	var ter := Terrain.new()
	ter.data_dir = dir + "/416_5656/"
	ter.center = Tile.center_of(416, 5656)
	ter._make_cover(null, null)
	var gnd := BuildingFix.load_ground("416_5656", null)
	ter.heights = gnd.h
	ter.grid_w = 2000
	var elbe := TreeModels.elbe_near(ter.center, 1700.0)
	var eng := func(l: Array) -> Array:
		var aus := []
		for b: Array in l:
			if b[0] < 6015.0 or b[0] > 6330.0 or b[1] < -390.0 or b[1] > -200.0: continue
			var q := m._bahnlage(b[0], b[1])
			if q.x <= m._t0 or q.x >= m._t0 + m._achse.size() - 1: continue
			var sp := TreeModels.pick(b, ter.cover_at(b[0], b[1]).g, TreeModels.meadow(b[0], b[2], b[1], elbe))
			var r := float(TreeModels.RADIUS[sp]) * TreeModels.scale_for(b, sp).x
			if absf(q.y) - r < 6.85: aus.append("t %d q %.1f r %.1f h %.1f Spitze unter Schiene %.1f" % [q.x, q.y, r, b[3], q.z - b[2] - b[3]])
		return aus
	print("Bäume in der Schneise vorher: ", eng.call(vorher["trees"]))
	t0 = Time.get_ticks_usec()
	m._schneise(city, ter)
	print("Schneise in %.1f ms, Bäume %d; danach: %s" % [(Time.get_ticks_usec() - t0) / 1000.0, city["trees"].size(), eng.call(city["trees"])])
	# Geländekappung
	var h := PackedFloat32Array(); h.resize(330 * 190)
	for z in 190:
		for x in 330: h[z * 330 + x] = gnd.at(6010.0 + x + 0.5, -390.0 + z + 0.5)
	var alt_h := h.duplicate()
	t0 = Time.get_ticks_usec()
	h = m._kappen(h, 330, 190, 6010.0, -390.0, 0.5)
	var zahl := 0; var tief := 0.0; var wo := Vector2.ZERO
	for i in h.size():
		if alt_h[i] - h[i] > 0.02:
			zahl += 1
			if alt_h[i] - h[i] > tief: tief = alt_h[i] - h[i]; wo = Vector2(6010.0 + i % 330, -390.0 + i / 330)
	print("Gelände: %d m² abgesenkt, höchstens %.2f m bei %s, %.1f ms" % [zahl, tief, wo, (Time.get_ticks_usec() - t0) / 1000.0])
	var fa := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	fa.store_buffer(h.to_byte_array()); fa.close()
	var plan: Dictionary = bahn._plan
	m._sockel = plan["sockel"]; m._mauer = plan["mauer"]
	var vor := h.duplicate()
	t0 = Time.get_ticks_usec()
	h = m._schuetten(h, 330, 190, 6010.0, -390.0, 0.5)
	var dauer := (Time.get_ticks_usec() - t0) / 1000.0
	var auf := 0; var ab := 0; var hoch := 0.0; var ort := Vector2.ZERO; var tiefer := 0.0
	for i in h.size():
		if h[i] - vor[i] > 0.02:
			auf += 1
			if h[i] - vor[i] > hoch: hoch = h[i] - vor[i]; ort = Vector2(6010.0 + i % 330, -390.0 + i / 330)
		elif vor[i] - h[i] > 0.02:
			ab += 1; tiefer = maxf(tiefer, vor[i] - h[i])
	print("Anschüttung: %d m² höher (höchstens %.2f m bei %s), %d m² tiefer (höchstens %.2f m), %.1f ms" % [auf, hoch, ort, ab, tiefer, dauer])
	fa = FileAccess.open(OS.get_cmdline_user_args()[1].replace(".f32", "_fertig.f32"), FileAccess.WRITE)
	fa.store_buffer(h.to_byte_array()); fa.close()
	quit()
