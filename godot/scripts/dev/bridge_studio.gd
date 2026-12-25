extends SceneTree
## Brücken-Studio (Entwickler): Gelände, Fluss, Straßen und Brücken einzelner Kacheln mit dem echten Himmel, Wetter und
## Nachbearbeitung, aber ohne Häuser, Verkehr und Pflanzen. Startet in Sekunden statt Minuten. Zwei gleichwertige Aufrufe:
##   godot --path . --resolution 1920x1080 -s res://scripts/dev/bridge_studio.gd -- --steps=<datei.json> --tiles=410_5656[,416_5656+]
##       mehrere Kacheln zugleich, mit Mauern und Uferstreifen; ein Plus hinter der Kachel baut auch die Wahrzeichen (Blaues Wunder)
##   godot --path . --resolution 1920x1080 -s res://scripts/dev/bridge_studio.gd -- --cfg=<datei.json> [--tile=414_5656] [--walls]
##       eine Kachel, ein Schritt {"tile": kachel} wechselt sie
## Schritte wie in live_shot.gd, gemischte Einträge sind erlaubt: {"time"}, {"weather"}, {"wait"}, {"cam": [x, z, gier, nick, h]},
## "y" (absolut, sonst h über Gelände), "fov", {"shot": pfad, "frames": n}, {"perf": name}
## {"stufe": m} zeigt die Brückenmodelle überall so, wie sie in m Metern Entfernung erscheinen (0 = wieder nach Abstand), für
## Bildpaare vor und nach einem Wechsel. {"fahrt": [dx, dz], "frames": n, "shots": [a, b]} bewegt die Kamera je Bild um
## (dx, dz) und speichert die beiden letzten, unmittelbar aufeinanderfolgenden Bilder
## {"ende": [nummer, quer, vor, hoch]} stellt die Kamera vor ein Deckende aus enden.json: so viele Meter quer und davor, Augenhöhe
## über dem Boden, Blick flach auf die Kante

var env_mgr: EnvManager
var cam: Camera3D
var noise_tex: ImageTexture
var cmds: Array = []
var args := {}
var built: Array[Tile] = []


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var p := a.trim_prefix("--").split("=", true, 1)
		args[p[0]] = p[1] if p.size() > 1 else ""
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(String(args.get("cfg", args.get("steps", "")))))
	if not parsed is Array:
		push_error("Schrittdatei fehlt oder ist unlesbar")
		quit(1)
		return
	cmds = parsed
	_run.call_deferred()


func _run() -> void:
	await process_frame
	var t0 := Time.get_ticks_msec()
	EnvManager.register_globals()
	env_mgr = EnvManager.new()
	root.add_child(env_mgr)
	var nz := FastNoiseLite.new()
	nz.frequency = 0.01
	noise_tex = ImageTexture.create_from_image(nz.get_seamless_image(512, 512))
	env_mgr.setup(noise_tex)
	env_mgr.time_scale = 0.0
	cam = Camera3D.new()
	cam.near = 0.05
	cam.far = 6000.0
	root.add_child(cam)
	cam.make_current()
	for t in String(args.get("tiles", "")).split(",", false):
		_tile(t.trim_suffix("+"), true, t.ends_with("+"))
	if args.has("tile"):
		_tile(String(args["tile"]), args.has("walls"), false)
	print("Studio aufgebaut in %d ms" % (Time.get_ticks_msec() - t0))
	env_mgr.set_time(13.5)
	env_mgr.set_weather(0)
	env_mgr.snap_weather()
	await _frames(30)
	for s: Dictionary in cmds:
		await _step(s)
	quit()


func _tile(key: String, walls: bool, marks: bool) -> void:
	var t0 := Time.get_ticks_msec()
	var dir := DataPaths.file("tiles/%s/" % key)
	var p := key.split("_")
	var tile := Tile.new()
	built.append(tile)
	tile.key = key
	tile.e_km = int(p[0])
	tile.n_km = int(p[1])
	tile.city = JSON.parse_string(FileAccess.get_file_as_string(dir + "city.json"))
	ElbBridges.attach(tile)          # wie im Spiel: Modelle statt LoD2-Körper, Senkungsflächen für das Gelände
	var terrain := Terrain.new()
	tile.terrain = terrain
	tile._mods.append(terrain)
	terrain.build(JSON.parse_string(FileAccess.get_file_as_string(dir + "terrain.json")), noise_tex, dir, Tile.center_of(tile.e_km, tile.n_km))
	var water := Water.new()
	tile._mods.append(water)
	water.build(tile.city["water"], noise_tex)
	var idx := RoadIndex.new()
	idx.build(tile.city["roads"])
	var roads := Roads.new()
	tile._mods.append(roads)
	roads.build(terrain, tile.city, idx)
	if walls:
		var w := Walls.new()
		tile._mods.append(w)
		w.build(terrain, tile.city)                        # baut auch den Uferstreifen (river_bank.gd)
	if marks:
		var lm := Landmarks.new()
		tile._mods.append(lm)
		lm.build(terrain, noise_tex)
	for m: Node in tile._mods:
		root.add_child(m)
	print("Kachel %s in %d ms" % [key, Time.get_ticks_msec() - t0])


func _clear() -> void:
	for t in built:
		for m: Node in t._mods:
			m.queue_free()
		t._mods.clear()
		t.free()
	built.clear()


func _ground(x: float, z: float) -> float:
	for t in built:
		if t.terrain.contains(x, z):
			return t.terrain.height_at(x, z)
	return 0.0


func _step(s: Dictionary) -> void:
	if s.has("tile"):
		_clear()
		_tile(String(s["tile"]), args.has("walls"), false)
		await _frames(5)
	if s.has("time"):
		env_mgr.set_time(float(s["time"]))
	if s.has("weather"):
		env_mgr.set_weather(int(s["weather"]))
		env_mgr.snap_weather()
	if s.has("cam"):
		var c: Array = s["cam"]
		cam.position = Vector3(c[0], float(s["y"]) if s.has("y") else _ground(c[0], c[1]) + float(c[4]), c[1])
		cam.rotation_degrees = Vector3(c[3], c[2], 0.0)
		cam.fov = float(s.get("fov", 70.0))
		cam.reset_physics_interpolation()
	if s.has("ende"):
		_end_view(s["ende"], float(s.get("fov", 45.0)))
	if s.has("stufe"):
		_stage(float(s["stufe"]))
	if s.has("fahrt"):
		await _drive(s["fahrt"], int(s.get("frames", 40)), s["shots"])
	if s.has("wait"):
		await _frames(int(s["wait"]))
	elif (s.has("time") or s.has("weather")) and not s.has("shot"):
		await _frames(30)
	if s.has("shot"):
		await _frames(int(s.get("frames", 40)))
		root.get_texture().get_image().save_jpg(String(s["shot"]), 0.9)
		print("Bild ", s["shot"])
	if s.has("perf"):
		await _perf(String(s["perf"]))


func _end_view(v: Array, fov: float) -> void:
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ElbBridges.Ends.FILE))
	var e: Dictionary = all[built[0].key][int(v[0])]
	var n := Vector2(e["nx"], e["nz"])
	var o := Vector2(e["x"], e["z"]) + Vector2(-n.y, n.x) * float(v[1])
	var p := o + n * float(v[2])
	cam.position = Vector3(p.x, _ground(p.x, p.y) + float(v[3]), p.y)
	cam.look_at(Vector3(o.x, _ground(o.x, o.y) + 0.1, o.y))
	cam.fov = fov
	cam.reset_physics_interpolation()


func _stage(dist: float) -> void:
	for t in built:
		for m: Node in t._mods:
			if not m is ElbBridges:
				continue
			for n in m.get_children():
				var g := n as GeometryInstance3D
				if g == null:
					continue
				if not g.has_meta("stufe"):
					g.set_meta("stufe", [g.visibility_range_begin, g.visibility_range_end])
				var r: Array = g.get_meta("stufe")
				var frei := dist <= 0.0
				g.visibility_range_begin = r[0] if frei else 0.0
				g.visibility_range_end = r[1] if frei else 0.0
				g.visible = frei or (dist >= float(r[0]) and (float(r[1]) <= 0.0 or dist < float(r[1])))


func _drive(step: Array, n: int, paths: Array) -> void:
	var pics: Array[Image] = []
	for i in n:
		cam.position += Vector3(step[0], 0.0, step[1])
		await _frames(1)
		if i >= n - 2:
			pics.append(root.get_texture().get_image())
	for i in 2:
		pics[i].save_jpg(String(paths[i]), 0.95)
		print("Bild ", paths[i])


func _perf(label: String) -> void:
	var rid := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	await _frames(30)
	var gpu := 0.0
	for i in 60:
		await process_frame
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
	print("%s: GPU %.2f ms, %d Zeichenaufrufe, %d Dreiecke" % [label, gpu / 60.0,
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])


func _frames(n: int) -> void:
	for i in n:
		await process_frame
		if not DisplayServer.window_can_draw():
			# Ist das Fenster verdeckt, zeichnet macOS nicht. Ohne die Zwischenbilder fehlte den Aufnahmen die Kantenglättung
			RenderingServer.force_draw(false, 1.0 / 30.0)
