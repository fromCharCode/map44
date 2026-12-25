extends SceneTree
## Schiffs-Studio (Entwickler): einzelne Schiffe auf ruhigem Wasser, mit dem echten Himmel, Wetter und der Nachbearbeitung.
##   godot --path . --resolution 1920x1080 -s res://scripts/dev/ship_studio.gd -- --cfg=<datei.json>
## {"ships": [[schlüssel, x, z, drehung°], …], "shots": [{"out": pfad, "p": [x,y,z], "t": [x,y,z], "fov": 40, "roll": 0,
##   "time": 13.5, "weather": 0, "frames": 40, "klapp": 0..1, "rad": grad}, …]}
## "foto": [t, y, z, gieren, nicken, rollen, brennweite_px, bildhöhe_px] setzt die Kamera einer Fotovermessung auf das Schiff.
## "kacheln": ["410_5656", …] lädt Gelände, Wasser und Mauern samt Anlegern statt der freien Wasserfläche, "flotte": true dazu
## den Schiffsbetrieb zur Uhrzeit "time" der Aufnahme; p und t sind dann Spielkoordinaten.
## "folge": Schlüssel eines fahrenden Schiffs, p und t dann in Metern davon aus (x Steuerbord, y über Wasser, z nach achtern).
## "ohne": true blendet die Flotte aus (Vergleich der Dreieckszahl).
## "stufe0": das Schiff bleibt auch aus der Ferne in der feinsten Stufe, für Fotos mit langer Brennweite.
## "schiff": Nummer des gezeigten Schiffs (Bezug für p und t), "alle": alle Schiffe zeigen.

var env_mgr: EnvManager
var boote: Boats
var cam: Camera3D
var cfg := {}
var schiffe: Array[Node3D] = []
var ufer: Array[Node3D] = []
var keys: Array[String] = []
var si := 0
var wait := 0
var state := 0
var st := {"time": 13.5, "weather": 0}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cfg="):
			cfg = JSON.parse_string(FileAccess.get_file_as_string(a.substr(6)))
	process_frame.connect(_frame)


func _setup() -> void:
	EnvManager.register_globals()
	env_mgr = EnvManager.new()
	root.add_child(env_mgr)
	env_mgr.setup(TexLib.noise_texture(512, 0.02, 3))
	env_mgr.time_scale = 0.0
	cam = Camera3D.new()
	cam.near = 0.05
	cam.far = 4000.0
	root.add_child(cam)
	cam.make_current()
	if cfg.has("kacheln"):
		_kacheln()
	else:
		_wasser()
	for s: Array in cfg.get("ships", []):
		var t0 := Time.get_ticks_msec()
		var n := SteamerModel.build(String(s[0]))
		n.position = Vector3(s[1], float(SteamerModel.daten(String(s[0])).get("hub", 0.0)), s[2])
		n.rotation.y = deg_to_rad(float(s[3]))
		root.add_child(n)
		schiffe.append(n)
		keys.append(String(s[0]))
		print(s[0], " geladen in ", Time.get_ticks_msec() - t0, " ms")


func _kacheln() -> void:
	var noise := TexLib.noise_texture(512, 0.02, 3)
	for k: String in cfg["kacheln"]:
		var dir := DataPaths.file("tiles/" + k + "/")
		var city: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "city.json"))
		var pt := k.split("_")
		var t := Terrain.new()
		t.build(JSON.parse_string(FileAccess.get_file_as_string(dir + "terrain.json")), noise, dir, Tile.center_of(int(pt[0]), int(pt[1])))
		t.set_roads(city)
		var w := Water.new()
		w.build(city["water"], noise)
		var m := Walls.new()
		m.build(t, city)
		for n: Node3D in [t, w, m]:
			root.add_child(n)
		print("Kachel %s nach %d ms" % [k, Time.get_ticks_msec()])
	if cfg.get("flotte", false):
		boote = Boats.new()
		boote.env = env_mgr
		if cfg.has("heimat"):                    # andere Liegeplätze als im Fahrplan, um ein Foto nachzustellen
			boote.heimat = cfg["heimat"]
		root.add_child(boote)
		boote.setup(6)


## Nur die feinste Stufe zeigen, egal wie weit die Kamera weg ist
func _nah(n: Node3D) -> void:
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		if mi.visibility_range_begin > 0.0:
			mi.visible = false
		else:
			mi.visibility_range_end = 5000.0


func _wasser() -> void:
	var g := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(3000, 3000)
	g.mesh = pm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.09, 0.105, 0.085)
	m.roughness = 0.06
	var nt := NoiseTexture2D.new()
	nt.seamless = true
	nt.as_normal_map = true
	nt.bump_strength = 3.0
	var nz := FastNoiseLite.new()
	nz.frequency = 0.012
	nt.noise = nz
	m.normal_enabled = true
	m.normal_texture = nt
	m.normal_scale = 0.35
	m.uv1_scale = Vector3(260, 260, 260)
	g.material_override = m
	g.position.y = -0.01
	root.add_child(g)
	# ferner Uferstreifen, damit Spiegelungen nicht ins Leere gehen
	for sd in [-1.0, 1.0]:
		var b := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(20, 9, 3000)
		b.mesh = bm
		var gm := StandardMaterial3D.new()
		gm.albedo_color = Color(0.06, 0.085, 0.035)
		gm.roughness = 1.0
		b.material_override = gm
		b.position = Vector3(sd * 140.0, 4.0, 0)
		ufer.append(b)
		root.add_child(b)


func _folgen(s: Dictionary) -> void:
	for b: Dictionary in boote.boats:
		if b["key"] != s["folge"]:
			continue
		var l := boote.lage(b, Timetable.hours * 3600.0)
		var p := boote.punkt(l["s"], l["n"])
		var ac := boote._richtung(l["s"])
		var bug := ac * cos(l["w"]) + Vector2(-ac.y, ac.x) * sin(l["w"])
		var x := Transform3D(Basis(Vector3.UP, atan2(-bug.x, -bug.y)), Vector3(p.x, boote.water_y(p.x, p.y), p.y))
		cam.position = x * Vector3(s["p"][0], s["p"][1], s["p"][2])
		cam.look_at(x * Vector3(s["t"][0], s["t"][1], s["t"][2]))
		boote.focus = cam.position


func _frame() -> void:
	# Hinter anderen Fenstern zeichnet macOS nicht mehr: ohne diese Zeile speichert jede Aufnahme das letzte gezeichnete Bild
	if not DisplayServer.window_can_draw():
		RenderingServer.force_draw(false)
	if state == 0:
		_setup()
		state = 1
		return
	var shots: Array = cfg.get("shots", [])
	if si >= shots.size():
		quit()
		return
	var s: Dictionary = shots[si]
	var nr := int(s.get("schiff", 0))
	if state == 1:
		for i in schiffe.size():
			schiffe[i].visible = i == nr or s.has("alle")
		var og := schiffe[nr].position if not schiffe.is_empty() else Vector3.ZERO
		var neu := si == 0
		for k in st:
			if s.has(k) and st[k] != s[k]:
				st[k] = s[k]
				neu = true
		if neu:
			env_mgr.set_time(float(st["time"]))
			env_mgr.set_weather(int(st["weather"]))
			env_mgr.snap_weather()
		if s.has("foto"):
			var f: Array = s["foto"]
			var l := float(SteamerModel.daten(keys[nr])["laenge"])
			var gi := float(f[3])
			var ni := float(f[4])
			var vor := Vector3(sin(gi) * cos(ni), sin(ni), cos(gi) * cos(ni))
			cam.fov = rad_to_deg(2.0 * atan(float(f[7]) * 0.5 / float(f[6])))
			cam.position = og + Vector3(f[1], f[2], float(f[0]) - l * 0.5)
			cam.look_at(cam.position + vor)
			cam.rotate_object_local(Vector3.FORWARD, float(f[5]))
		else:
			cam.fov = float(s.get("fov", 40.0))
			cam.position = og + Vector3(s["p"][0], s["p"][1], s["p"][2])
			cam.look_at(og + Vector3(s["t"][0], s["t"][1], s["t"][2]))
		for b in ufer:                           # Teleaufnahmen von weiter weg als der Uferstreifen
			b.visible = absf(cam.position.x) < 125.0 or signf(cam.position.x) != signf(b.position.x)
		for n in schiffe:
			var e := n.get_node_or_null("Schornstein") as Node3D
			if e:
				e.rotation.x = deg_to_rad(86.0) * float(s.get("klapp", 0.0))
			for r in ["Rad_S", "Rad_B"]:
				if n.has_node(r):
					(n.get_node(r) as Node3D).rotation.x = deg_to_rad(float(s.get("rad", 0.0)))
		if s.has("stufe0"):
			_nah(schiffe[nr])
		if boote:
			Timetable.hours = float(st["time"])
			boote.visible = not s.get("ohne", false)
			boote.focus = cam.position
			if s.has("folge"):
				_folgen(s)
		wait = int(s.get("frames", 40)) + (60 if neu else 0)
		state = 2
		return
	wait -= 1
	if boote:
		Timetable.hours += root.get_process_delta_time() / 3600.0
		if s.has("folge"):
			_folgen(s)
	if wait <= 0:
		root.get_texture().get_image().save_jpg(String(s["out"]), 0.92)
		print("Bild ", s["out"], "  Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), "  Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		si += 1
		state = 1
