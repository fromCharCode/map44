extends SceneTree
# Standseilbahn ohne Bild prüfen: Fahrplan, Begegnung, Schneise, Gelände, Kollisionsraster, Tunnelmaske. -- <Kachelordner> <Ausgabe .f32>
func _initialize() -> void:
	var dir: String = OS.get_cmdline_user_args()[0]
	var bahn := Bergbahnen.new()
	bahn._plan = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/loschwitz/standseilbahn.json"))
	var pl := bahn._plan
	bahn.t0 = pl["t0"]
	for p: Array in pl["achse"]: bahn.achse.append(Vector3(p[0], p[1], p[2]))
	bahn._weg.append(0.0)
	for i in bahn.achse.size() - 1: bahn._weg.append(bahn._weg[i] + bahn.achse[i].distance_to(bahn.achse[i + 1]))
	bahn._von = bahn._weg_bei(pl["halt_tal"]); bahn._bis = bahn._weg_bei(pl["halt_berg"])
	bahn._neigung = pl["wagen"]["neigung"]; bahn._zapfen = float(pl["wagen"]["drehzapfen"]) * sqrt(1.0 + bahn._neigung * bahn._neigung)
	for i in 2:
		var w := Node3D.new(); bahn.add_child(w); bahn._wagen.append(w)
	root.add_child(bahn); bahn.set_process(false)
	await process_frame
	print("Schienenweg %.1f m, höchste Geschwindigkeit %.2f m/s" % [bahn._bis - bahn._von, (bahn._bis - bahn._von) / (float(pl["fahrzeit"]) - 22.0)])
	var eng := 1e9; var wo := 0.0; var neig := Vector2(9, -9)
	for k in 3001:
		bahn._fahrt = k * 0.1; bahn._oben = 1; bahn._stellen()
		var a := bahn._wagen[0].position; var b := bahn._wagen[1].position
		if a.distance_to(b) < eng: eng = a.distance_to(b); wo = k * 0.1
		var f := -bahn._wagen[0].basis.z; neig = Vector2(minf(neig.x, f.y), maxf(neig.y, f.y))
	bahn._fahrt = wo; bahn._stellen()
	var m := Loschwitz.new(); m._waehle(bahn)
	var la := m._bahnlage(bahn._wagen[0].position.x, bahn._wagen[0].position.z)
	print("Begegnung nach %.1f s bei Weg %.0f, Mittenabstand %.2f m; Kasten gegen Strecke geneigt %.3f bis %.3f" % [wo, la.x, eng, neig.x, neig.y])
	# Lage der Wagen in den Weichen: ab welchem Wegabstand sind sie weniger als 2,4 m quer getrennt?
	var krit := 0.0
	for k in 3001:
		bahn._fahrt = k * 0.1; bahn._stellen()
		var p := bahn._wagen[0].position; var q := bahn._wagen[1].position
		if p.distance_to(q) > 11.2: continue
		for s: float in [-5.2, 0.0, 5.2]:
			var e := p + -bahn._wagen[0].basis.z * s
			var l := m._bahnlage(e.x, e.z)
			var r := (q - e).dot(-bahn._wagen[1].basis.z)
			if absf(r) < 5.2: krit = maxf(krit, 2.2 - absf((q - e).dot(bahn._wagen[1].basis.x)))
	print("größte Überschneidung der Wagenkästen quer: %.2f m (negativ = Luft)" % krit)
	bahn._minute = -1; bahn._fahrt = -1.0; var fahrten := 0; var alt := -1.0; var sprung := 0.0; var pos := Vector3.INF
	var uhr := 6.0 * 3600.0
	for i in 60000:
		uhr += 0.9; Timetable.hours = fposmod(uhr / 3600.0, 24.0); bahn._process(0.9)
		if bahn._fahrt >= 0.0 and alt < 0.0: fahrten += 1
		alt = bahn._fahrt
		if pos != Vector3.INF: sprung = maxf(sprung, pos.distance_to(bahn._wagen[0].position))
		pos = bahn._wagen[0].position
	print("15 Stunden: %d Fahrten, größter Schritt je 0,9 s %.2f m" % [fahrten, sprung])
	var t0 := Time.get_ticks_usec()
	for i in 20000: bahn._fahrt = 100.0 + (i % 100) * 0.01; bahn._process(0.0)
	print("Betrieb: %.4f ms je Bild" % ((Time.get_ticks_usec() - t0) / 1000.0 / 20000))
	var city: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "/416_5656/city.json"))
	var ter := Terrain.new(); ter.data_dir = dir + "/416_5656/"; ter.center = Tile.center_of(416, 5656); ter._make_cover(null, null)
	var gnd := BuildingFix.load_ground("416_5656", null); ter.heights = gnd.h; ter.grid_w = 2000
	var vor: Array = city["trees"]
	t0 = Time.get_ticks_usec(); m._schneise(city, ter); var msch := (Time.get_ticks_usec() - t0) / 1000.0
	var nah := {}; var bleibt := 0
	for b: Array in vor:
		var l := m._bahnlage(b[0], b[1])
		if absf(l.y) < 14.0 and l.x > -5.0 and l.x < 560.0 and not m._im_tunnel(l.x): nah[int(l.x / 50.0)] = nah.get(int(l.x / 50.0), 0) + 1
	for b: Array in city["trees"]:
		var l := m._bahnlage(b[0], b[1])
		if absf(l.y) < 14.0 and l.x > -5.0 and l.x < 560.0 and not m._im_tunnel(l.x): bleibt += 1
	print("Schneise %.1f ms: Bäume %d -> %d, im 14-m-Streifen je 50 m vorher %s, danach zusammen %d" % [msch, vor.size(), city["trees"].size(), nah, bleibt])
	m._gelaende = ter
	var h := ter.heights.duplicate(); t0 = Time.get_ticks_usec()
	h = m._formen(h, 2000, 2000, 5000.0, -1800.0, 0.5)
	var ms := (Time.get_ticks_usec() - t0) / 1000.0
	var zahl := 0
	for i in h.size(): if absf(h[i] - ter.heights[i]) > 0.01: zahl += 1
	ter.heights = h
	# Kollision: ein Feld von 501 x 501 Punkten ab (6000, -800)
	var k := PackedFloat32Array(); k.resize(501 * 501); t0 = Time.get_ticks_usec()
	k = m._formen(k, 501, 501, 5900.0, -900.0, 0.0)
	var mk := (Time.get_ticks_usec() - t0) / 1000.0; var bel := 0; var falsch := 0
	for z in range(1, 500):
		for x in range(1, 500):
			if k[z * 501 + x] == 0.0: continue
			bel += 1
			var gx := 900 + x; var gz := 900 + z
			var soll := (h[gz * 2000 + gx] + h[gz * 2000 + gx - 1] + h[(gz - 1) * 2000 + gx] + h[(gz - 1) * 2000 + gx - 1]) * 0.25
			if absf(k[z * 501 + x] - soll) > 0.02: falsch += 1
	print("Gelände %d Zellen geändert in %.1f ms; Kollision %d Punkte in %.1f ms, davon falsch %d" % [zahl, ms, bel, mk, falsch])
	t0 = Time.get_ticks_usec(); var img := m._tunnelbild(ter); var mt := (Time.get_ticks_usec() - t0) / 1000.0
	var maske := func(x: float, z: float) -> Vector2:
		var u := (x - 5000.0) / 2.0 - 0.5; var v := (z + 1800.0) / 2.0 - 0.5
		var i := int(u); var j := int(v); var a := u - i; var b := v - j
		var f := func(p: int, q: int) -> Vector2: var c := img.get_pixel(p, q); return Vector2(c.r, c.g)
		return ((f.call(i, j) as Vector2).lerp(f.call(i + 1, j), a)).lerp((f.call(i, j + 1) as Vector2).lerp(f.call(i + 1, j + 1), a), b)
	for r: Array in pl["tunnel"]:
		for e: Array in [[r[0], 1.0], [r[1], -1.0]]:
			var z := ""
			for d: float in [-0.5, 0.0, 0.3, 1.0, 2.0, 3.0, 4.5]:
				var br := 0.0; var o := m._ort(e[0] + e[1] * d, 0.0)
				for q in range(-40, 41):
					var p := m._ort(e[0] + e[1] * d, q * 0.1); var g: Vector2 = maske.call(p.x, p.z)
					if g.y > 0.5: br += 0.1
				z += " %.1f:%.1f m (Höhe %+.2f)" % [d, br, (maske.call(o.x, o.z) as Vector2).x - o.y]
			print("Tunnelmund %.1f, Breite der Öffnung nach Tiefe:%s" % [e[0], z])
	print("Maske in %.1f ms" % mt)
	quit()
