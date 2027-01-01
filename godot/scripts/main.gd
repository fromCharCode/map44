extends Node3D
## Dresden – Hauptprogramm: lädt die Welt, startet das Spiel.
##
## Entwickler-Optionen (nach "--"):
##   --shot=<pfad.png>        Screenshot nach N Frames, dann beenden
##   --frames=<n>             Frames bis zum Screenshot (Standard 120)
##   --cam=x,z,yaw,pitch,h    freie Kamera statt Spiel (Spielkoordinaten, Grad, Höhe über Boden)
##   --drive=x,z              Spielerstart an Position (nächste Straße)
##   --autodrive=<gas>        Gas-Test ohne Eingabe (nur mit --shot)
##   --time=<h>               Tageszeit, --quality=<0..3>, --traffic=<n>
##   --drivebench=<s>         Fahr-Leistungstest (scripts/dev/drive_bench.gd; --benchspeed, --benchabl, --attachtrace,
##                            --nostream, --nosdfgi), z. B. mit --resolution 3840x2160
##   --tunneltest=<kachel>:<i> Durchfahrt Tunnelkette i (scripts/dev/tunnel_test.gd; --tunnelgas)
##   --bridgeaudit[=k1,k2]   alle Brücken prüfen: Fahrbahn auf/unter Brücken frei (scripts/dev/bridge_audit.gd)
##   --routetest=<kachel>:<weg>[:-1]  Durchfahrt eines Weges mit Fahrphysik (scripts/dev/route_test.gd; mit --drive=x,z)
##   --vehshot=<ordner>      Nahaufnahmen von Bussen/Bahnen (scripts/dev/veh_shot.gd; --vehkind=bus|tram)
##   --skidtest               Reifenspuren-Test (Vollgas, dann Handbremse + Einschlag), mit --shot/--street
##   --live=<ordner>          Grafik-Labor: Shader neu laden, Kameras, Bilder, Messungen per Befehlsdatei
##                            (scripts/dev/live_shot.gd; --loadr=<m> verkleinert den Laderadius)
##   --scale=<0.5..1>         3D-Auflösung (FSR2); ohne Angabe automatisch nach Bildschirmgröße

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
var world: World
var trams: Trams
var boats: Boats
var peds: Peds
var walker: Walker                  # Spielfigur zu Fuß, active = ausgestiegen
var mitfahrt: Mitfahrt              # zu Fuß in Bus, Bahn, Bergbahn oder Schiff mitfahren, auf Bänken sitzen
var dampfer: Dampfer                # an Bord der Weißen Flotte: Deckgang, Mitfahren, Steuern
var tree_lod: TreeLOD
var taxi: TaxiGame
var ground_cover: GroundCover
var pending_graphs: Array = []
var last_safe := Vector3.ZERO
var street_picker: StreetPicker
var route_guide: RouteGuide
var speed_cams: SpeedCams
var help_overlay: HelpOverlay
var _teleporting := false
var _ziel := Vector3.ZERO                # Zielort während eines Sprungs
const SPRUNG_NAH := 300.0                # so weit um den Zielort steht alles, bevor sich das Ladebild öffnet (700 m kosteten 48 s)
var env_mgr: EnvManager
var traffic: Traffic
var player: PlayerCar
var cam_rig: CamRig
var hud: Hud
var audio: CarAudio
var world_audio: WorldAudio
var noise: ImageTexture
var args := {}
var frame := 0
var ready_to_play := false
var neu_hier := false            # erster Start mit dieser Fassung auf dieser Grafikkarte
var _shader_vorrat: Resource     # nur beim ersten Start: alle Shader des Spiels, siehe _build

var fly_cam: Camera3D
var fly_yaw := 0.0
var fly_pitch := 0.0

var loading_layer: CanvasLayer
var loading_label: Label
var loading_bar: ProgressBar
var pause_layer: CanvasLayer
var pause_buttons := {}
var pause_sliders := {}
var paused_menu := false
var auto_lights := true
var _was_night := false
var traffic_levels := [0, 35, 100, 150]        # Verkehr: Prozent der gezählten Verkehrsmenge (Traffic.target_count)
var traffic_i := 2
var test_t := 0.0
var ft: PackedFloat32Array = PackedFloat32Array()
var test_log_t := 0.0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.lstrip("-").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	Controls.setup()
	PlayerCar.debug = args.has("dbg")
	_make_loading()
	await get_tree().process_frame
	await get_tree().process_frame
	await _build()


func _make_loading() -> void:
	loading_layer = CanvasLayer.new()
	loading_layer.layer = 100
	add_child(loading_layer)
	var bg := ColorRect.new()
	bg.color = Color(0.05, 0.06, 0.08)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	loading_layer.add_child(bg)
	var title := Label.new()
	title.text = "DRESDEN"
	title.add_theme_font_size_override("font_size", 72)
	title.set_anchors_preset(Control.PRESET_CENTER)
	title.position = Vector2(-140, -110)
	title.add_theme_color_override("font_color", Color(0.95, 0.9, 0.75))
	loading_layer.add_child(title)
	loading_label = Label.new()
	loading_label.text = "Lade ..."
	loading_label.add_theme_font_size_override("font_size", 22)
	loading_label.set_anchors_preset(Control.PRESET_CENTER)
	loading_label.position = Vector2(-450, 10)
	loading_label.custom_minimum_size = Vector2(900, 30)
	loading_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	loading_layer.add_child(loading_label)
	loading_bar = ProgressBar.new()
	loading_bar.set_anchors_preset(Control.PRESET_CENTER)
	loading_bar.position = Vector2(-200, 50)
	loading_bar.custom_minimum_size = Vector2(400, 14)
	loading_bar.show_percentage = false
	loading_bar.max_value = 100
	loading_layer.add_child(loading_bar)


func _stage(text: String, pct: float) -> void:
	loading_label.text = text
	loading_bar.value = pct
	await get_tree().process_frame


func _build() -> void:
	var t0 := Time.get_ticks_msec()
	EnvManager.register_globals()
	noise = TexLib.noise_texture(512, 0.02, 3)

	if args.has("loadr"):
		World.LOAD_R = float(args["loadr"])

	await _stage("Himmel und Licht ...", 12)
	env_mgr = EnvManager.new()
	env_mgr.name = "Env"
	add_child(env_mgr)
	if args.has("time"):
		env_mgr.hours = float(args["time"])
	else:
		# ohne Vorgabe: Ortszeit des Rechners beim Start
		var now := Time.get_time_dict_from_system()
		env_mgr.hours = float(now.hour) + float(now.minute) / 60.0 + float(now.second) / 3600.0
	GameSettings.load_settings()
	env_mgr.quality = clampi(int(args.get("quality", GameSettings.quality)), 0, EnvManager.QUALITY_NAMES.size() - 1)
	env_mgr.render_scale = float(args.get("scale", GameSettings.render_scale))
	if not EnvManager._is_metal() and not args.has("cam"):
		env_mgr.sparen = GameSettings.sparen
	env_mgr.setup(noise)
	if args.has("weather"):
		env_mgr.set_weather(int(args["weather"]))
		env_mgr.snap_weather()
	# Ab hier hinter dem Ladebild mitzeichnen: Erst ein gezeichnetes Bild zeigt Godot, welche Fassungen der Shader gebraucht werden
	# (Bewegungsvektoren, Spiegelungen, Umgebungslicht). Danach übersetzt es jedes neue Modell nebenher, während die Kachel entsteht.
	# Ohne das kam beim ersten Start nach der Installation alles auf einmal, und das Fenster stand minutenlang
	var vorkamera := Camera3D.new()
	vorkamera.name = "Vorkamera"
	vorkamera.far = 4000.0
	vorkamera.position = Vector3(0.0, 150.0, 0.0)
	add_child(vorkamera)
	vorkamera.make_current()

	await _stage("Modelle vorbereiten ...", 8)
	WERKSTOFF_VORRAT.anlegen()    # vor dem ersten Modell: hält die Shader fest (Absturz unter Metal, siehe dort)
	TexLib.prewarm()              # gemeinsame, komprimierte Texturen (Plattencache user://texcache)
	ParkedCars.prewarm()          # Modelle einmal im Haupt-Thread zerlegen; der Kachel-Thread liest nur
	Dressing.prewarm()
	StreetLife.prewarm()
	Stops.prewarm()
	CarModel.glass_material()
	world = World.new()
	world.name = "World"
	# Physik-Interpolation nur für Körper, die im Physikschritt bewegt werden. Statische Kachelinhalte und alles,
	# was in _process umgesetzt wird (Baum-LOD-Plätze, Fußgänger, Dampfer), sonst gleitet ein umgesetzter
	# MultiMesh-Platz einen Physikschritt lang quer durchs Bild (Baum „auf der Straße“ bei hoher Geschwindigkeit).
	world.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(world)
	world.setup(noise)
	trams = Trams.new()
	trams.name = "Trams"
	add_child(trams)
	trams.init(int(args.get("trams", 8)))
	boats = Boats.new()
	boats.name = "Boats"
	boats.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(boats)
	boats.setup(int(args.get("boats", 6)))
	tree_lod = TreeLOD.new()
	tree_lod.name = "TreeLOD"
	tree_lod.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(tree_lod)
	tree_lod.setup()
	ground_cover = GroundCover.new()
	ground_cover.name = "GroundCover"
	ground_cover.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(ground_cover)
	peds = Peds.new()
	peds.name = "Peds"
	peds.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(peds)
	peds.setup(world)
	peds.target_count = int(args.get("peds", 80))
	world.tile_added.connect(_on_tile_added)
	world.tile_removed.connect(_on_tile_removed)

	if args.has("street"):
		var found := _find_street(String(args["street"]))
		if found.size() == 2:
			args["drive"] = "%f,%f" % [found[0], found[1]]
	var sx := 494.0
	var sz := 60.0
	if args.has("cam"):
		var c0: PackedStringArray = String(args["cam"]).split(",")
		sx = float(c0[0])
		sz = float(c0[1])
	elif args.has("drive") and String(args["drive"]).contains(","):
		var d0: PackedStringArray = String(args["drive"]).split(",")
		sx = float(d0[0])
		sz = float(d0[1])
	world.focus = Vector3(sx, 0.0, sz)
	vorkamera.position = Vector3(sx, 150.0, sz)
	vorkamera.rotation_degrees = Vector3(-35.0, 0.0, 0.0)
	# Erster Start mit dieser Fassung auf dieser Grafikkarte: Der Treiber übersetzt über tausend Shaderfassungen, das dauert
	var erster := ConfigFile.new()
	erster.load("user://shader.cfg")
	var kennung := "%s %s %s" % [ProjectSettings.get_setting("application/config/version", ""), RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_driver_name()]
	neu_hier = erster.get_value("shader", "kennung", "") != kennung
	# Ohne Vorlauf stand das Bild beim ersten Besuch neuer Gegenden bis zu vier Sekunden. Der Vorrat (scripts/dev/shader_vorrat.gd) enthält alle
	# Shader. Für den Mac liegen im Paket keine fertig übersetzten, dort übersetzt sie schon das Laden nebenher in user://shader_cache
	var vorlauf := neu_hier and DisplayServer.get_name() != "headless"
	if vorlauf:
		ResourceLoader.load_threaded_request("res://assets/shader_vorrat.scn", "", true)
	await _stage("Stadtteil laden, Shader für die Grafikkarte vorbereiten (nur beim ersten Start) ..." if neu_hier else "Stadtteil laden ...", 30)
	var k0 := Tile.key_at(sx, sz)
	if not world.available.has(k0):
		push_error("Keine Kachel %s unter dem Startpunkt" % k0)
	await world.load_now(k0)

	if args.has("cam"):
		_setup_fly()
		if args.has("perf"):
			var pr := PerfRun.new()
			pr.name = "PerfRun"
			add_child(pr)
			pr.call_deferred("start", self, fly_cam, env_mgr, args)
		if args.has("live"):
			var ls := LiveShot.new()
			ls.name = "LiveShot"
			add_child(ls)
			ls.start(self, fly_cam, env_mgr, String(args["live"]))
	else:
		await _stage("Taxi und Verkehr bereitstellen ...", 92)
		_setup_game()
		if args.has("trafficbench"):
			var tb := TrafficBench.new()
			tb.name = "TrafficBench"
			add_child(tb)
			tb.start(self, traffic, float(args["trafficbench"]))
			if args.has("crashai"):
				tb.crash_at = float(args["crashai"])
			if args.has("benchcam"):
				tb.setup_cam(String(args["benchcam"]), String(args.get("benchshots", "")))
				tb.shot_every = float(args.get("shotevery", 20.0))

	if args.has("crashtest") and player:
		var fw := -player.global_transform.basis.z
		fw.y = 0.0
		fw = fw.normalized()
		var dist := float(args.get("crashdist", 45.0))
		var wall := StaticBody3D.new()
		wall.collision_layer = 1
		var wcs := CollisionShape3D.new()
		var wbs := BoxShape3D.new()
		wbs.size = Vector3(14.0, 5.0, 1.0)
		wcs.shape = wbs
		wall.add_child(wcs)
		add_child(wall)
		var ppos := player.global_position
		wall.global_transform = Transform3D(Basis.looking_at(fw, Vector3.UP), ppos + fw * dist + Vector3(0, 2.0, 0))
		var vis := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = wbs.size
		vis.mesh = bm
		wall.add_child(vis)
		player.linear_velocity = fw * float(args["crashtest"])
		player.in_throttle = 0.0
		player.override_input = true
		print("Crash-Test: Wand bei ", wall.global_position)
	if args.has("dmgtest") and player:
		var lvl := float(args["dmgtest"])
		player.damage.impact(Vector3(0.35, 0.65, -2.35), Vector3(0, 0, 1), 7.0 * lvl)
		player.damage.impact(Vector3(-0.5, 0.7, -2.2), Vector3(0.3, 0, 1), 9.0 * lvl)
		player.damage.impact(Vector3(1.0, 0.75, 0.3), Vector3(-1, 0, 0), 8.0 * lvl)
		player.damage.impact(Vector3(-0.9, 0.9, -0.4), Vector3(1, 0, 0), 6.0 * lvl)
		player.damage.impact(Vector3(0.3, 0.7, 2.3), Vector3(0, 0, -1), 6.0 * lvl)
		player._apply_damage_effects()
		var dc := Camera3D.new()
		add_child(dc)
		dc.global_position = player.global_transform * Vector3(-3.4, 1.7, -4.2)
		dc.look_at(player.global_position + Vector3(0, 0.7, 0), Vector3.UP)
		dc.make_current()
	if args.has("bridgetest"):
		await _bridge_test()
	if args.has("proberay"):
		var pr: Node = load("res://scripts/dev/probe_ray.gd").new()
		add_child(pr)
		pr.call_deferred("run", self, String(args["proberay"]))
	if args.has("bridgeaudit"):
		var ba := BridgeAudit.new()
		ba.name = "BridgeAudit"
		add_child(ba)
		ba.start(self, args)
		ba.call_deferred("run")
	if traffic:
		var wagen := PackedStringArray(["bus_solo.glb", "bus_articulated.glb"])
		for m: Array in traffic.flow.models:
			if not wagen.has(String(m[0])):
				wagen.append(String(m[0]))
		CarModel.vorladen(wagen)
	await _stage("Shader für die Grafikkarte vorbereiten (nur beim ersten Start) ..." if neu_hier else "Fertig", 100)
	await _nahbau_abwarten()
	if vorlauf:
		while ResourceLoader.load_threaded_get_status("res://assets/shader_vorrat.scn") == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await get_tree().process_frame
		_shader_vorrat = ResourceLoader.load_threaded_get("res://assets/shader_vorrat.scn")
		await Vorwaermen.laufen(self, _shader_vorrat as PackedScene, func(a: float) -> void:
			loading_label.text = "Shader für die Grafikkarte vorbereiten (nur beim ersten Start) ... %d %%" % int(a * 100.0))
	await _ruhe_abwarten(90.0 if neu_hier else 4.0)
	vorkamera.queue_free()
	print("Pipelines: ", PackedInt64Array([0, 1, 2, 3, 4].map(func(i: int) -> int: return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS + i))))
	print("Aufbau gesamt: %d ms" % (Time.get_ticks_msec() - t0))
	loading_layer.queue_free()
	erster.set_value("shader", "kennung", kennung)
	erster.save("user://shader.cfg")
	ready_to_play = true
	Ladetakt.an = true
	if not EnvManager._is_metal() and DisplayServer.get_name() != "headless" and (args.has("bildrate") or not args.has("cam")):
		var rate: Node = load("res://scripts/bildrate.gd").new()
		rate.name = "Bildrate"
		rate.set("env", env_mgr)
		if args.has("bildrate"):
			rate.set("zu_lang", float(args["bildrate"]))
		add_child(rate)
	var protokoll: Node = load("res://scripts/leistung.gd").new()
	protokoll.name = "Leistung"
	protokoll.main = self
	add_child(protokoll)


func _nahbau_abwarten() -> void:
	## Die Feinteile der Bauwerke ringsum sollen stehen, bevor das Bild aufgeht (nahbau.gd)
	var t1 := Time.get_ticks_msec()
	for i in 12:
		await get_tree().process_frame
	while Nahbau.offen() > 0 and Time.get_ticks_msec() - t1 < 4000:
		await get_tree().process_frame


func _ruhe_abwarten(hoechstens: float, zuegig := 80, bilder := 10) -> void:
	## Das Ladebild bleibt, bis die Schadensfassung des Taxis einmal gezeichnet ist (car_damage.gd, Warmup) und mehrere Bilder in Folge
	## zügig kamen (Grenze in ms). Beim ersten Start unter Vulkan übersetzte die Grafikkarte sonst im Spiel weiter: 2 Bilder je Sekunde,
	## zehn Sekunden lang. Langsame Rechner erreichen die Grenze nie, dort zählt das schnellste Bild bisher
	var warm: CarDamage.Warmup
	if player:
		for k in player.get_children():
			if k is CarDamage.Warmup:
				warm = k
	var t1 := Time.get_ticks_msec()
	var ruhig := 0
	var beste := 1000
	while Time.get_ticks_msec() - t1 < hoechstens * 1000.0:
		var t2 := Time.get_ticks_msec()
		await get_tree().process_frame
		var d := Time.get_ticks_msec() - t2
		beste = mini(beste, d)
		ruhig = ruhig + 1 if d < maxi(zuegig, beste * 3 / 2) else 0
		if ruhig >= bilder and (warm == null or warm.step >= 4):
			break


func _setup_fly() -> void:
	fly_cam = Camera3D.new()
	fly_cam.name = "FlyCam"
	fly_cam.far = 4000.0
	fly_cam.fov = 70.0
	add_child(fly_cam)
	fly_cam.make_current()
	var c: PackedStringArray = String(args.get("cam", "494,60,180,-8,1.8")).split(",")
	var cx := float(c[0])
	var cz := float(c[1])
	fly_yaw = deg_to_rad(float(c[2]) if c.size() > 2 else 0.0)
	fly_pitch = deg_to_rad(float(c[3]) if c.size() > 3 else 0.0)
	var h_off := float(c[4]) if c.size() > 4 else 1.8
	fly_cam.position = Vector3(cx, world.height_at(cx, cz) + h_off, cz)
	fly_cam.rotation = Vector3(fly_pitch, fly_yaw, 0.0)
	if args.has("tramcam") and trams.trams.size() > 0:
		var tu: TramUnit = trams.trams[0]
		var hp := trams.way_point(tu.way, tu.s)
		var ahead := Vector3(tu.system.way_dir(tu.way, tu.s, tu.dir).x, 0, tu.system.way_dir(tu.way, tu.s, tu.dir).y)
		var side := Vector3(-ahead.z, 0, ahead.x)
		fly_cam.global_position = hp + ahead * 16.0 + side * 9.0 + Vector3(0, 2.4, 0)
		fly_cam.look_at(hp - ahead * 14.0 + Vector3(0, 1.8, 0), Vector3.UP)
		print("Tram bei ", hp, " Abschnitte: ", tu.bodies.size(), " Offsets: ", tu.offsets)
	if not args.has("shot") and not args.has("perf") and not args.has("live"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _find_street(q: String) -> Array:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(DataPaths.file("streets.json")))
	if not (parsed is Array):
		return []
	var ql := q.to_lower()
	var best: Array = []
	var best_d := 1e9
	for s in parsed:
		var nl: String = String(s[0]).to_lower()
		if nl == ql or nl.contains(ql):
			var d: float = float(s[3]) + (0.0 if nl == ql else 1000.0)
			if d < best_d:
				best_d = d
				best = [float(s[1]), float(s[2])]
	return best


func _durchreichen() -> void:
	## Hinter dem Ladebild: Der Kachelfaden wartet bei Abfragen an den Renderer, bis der Hauptfaden dessen Aufträge abarbeitet. Einmal je Bild
	## kostete das gut die Hälfte der Ladezeit, darum zwischen zwei Bildern des Ladebilds laufend
	var t := Time.get_ticks_msec()
	while world.is_busy() and world._thread.is_alive() and Time.get_ticks_msec() - t < 50:
		RenderingServer.force_sync()
		OS.delay_usec(150)


func _teleport_to(x: float, z: float, label: String) -> void:
	if _teleporting or player == null:
		return
	if on_foot():
		_board(true)                       # die Straßenwahl versetzt den Wagen, also erst hineinsetzen
	_teleporting = true
	var cover := ColorRect.new()
	cover.color = Color(0.05, 0.06, 0.08, 0.92)
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	var lab := Label.new()
	lab.text = "Lade %s ..." % label
	lab.add_theme_font_size_override("font_size", 28)
	lab.set_anchors_preset(Control.PRESET_CENTER)
	lab.position = Vector2(-160, -20)
	cover.add_child(lab)
	var cl := CanvasLayer.new()
	cl.layer = 90
	cl.add_child(cover)
	add_child(cl)
	await get_tree().process_frame
	await get_tree().process_frame
	# Hinter dem Ladebild: Altes weg, dann baut der Kachelfaden ungebremst, was in der Nähe fehlt. Vorher entstand nur die Zielkachel, auf dem
	# Hauptfaden und in kleinen Mengen je Bild, und die alte Gegend blieb stehen: 8 bis 36 s Ladebild, danach bis zu 60 s Nachladen beim Fahren
	_ziel = Vector3(x, 0.0, z)
	var takt := Ladetakt.an
	Ladetakt.an = false
	player.linear_velocity = Vector3.ZERO
	player.angular_velocity = Vector3.ZERO
	player.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	player.freeze = true                           # unter dem Wagen verschwindet gleich der Boden
	world.focus = _ziel
	world.raeumen(_ziel)
	var t0 := Time.get_ticks_msec()
	var nah := world.fehlen(_ziel, SPRUNG_NAH)
	var rest := world.is_busy()
	while world.fehlen(_ziel, SPRUNG_NAH) > 0 and Time.get_ticks_msec() - t0 < 180000:
		await get_tree().process_frame
		_durchreichen()
	var t1 := Time.get_ticks_msec()
	Ladetakt.an = takt
	var sp := _spawn_point_near(Vector2(x, z), label)
	player.freeze = false
	player.linear_velocity = Vector3.ZERO
	player.angular_velocity = Vector3.ZERO
	player.global_transform = Transform3D(Basis(Vector3.UP, sp[1]), sp[0])
	player.reset_physics_interpolation()
	last_safe = player.global_position
	cam_rig._started = false
	await _nahbau_abwarten()
	var t2 := Time.get_ticks_msec()
	await _ruhe_abwarten(4.0, 28, 15)         # in einer neuen Gegend übersetzt die Grafikkarte noch Shader: bis 240 ms je Bild, das bleibt verdeckt
	cl.queue_free()
	_teleporting = false
	print("Sprung %s: %d Kacheln%s %d ms, Feinteile %d ms, ruhiges Bild %d ms" % [label, nah, " nach einer angefangenen" if rest else "", t1 - t0, t2 - t1, Time.get_ticks_msec() - t2])
	if hud:
		hud.message("Hier: " + label, 3.0)


func _bridge_test() -> void:
	## Entwicklertest: schiebt ein autogroßes Kollisionsvolumen über jede Fahrbrücke der geladenen Kacheln.
	var keys: Array = world.available.keys()
	keys.sort_custom(func(a, b): return world._dist_to_tile(a, Vector3.ZERO) < world._dist_to_tile(b, Vector3.ZERO))
	var maxn := int(args.get("bridgetest", 12))
	var bad_total := 0
	var count := 0
	for k in keys.slice(0, maxn):
		if not world.tiles.has(k):
			await world.load_now(k)
		var tile: Tile = world.tiles.get(k)
		if tile == null:
			continue
		await get_tree().physics_frame
		await get_tree().physics_frame
		var space := get_viewport().world_3d.direct_space_state
		var tl: Array = []
		for r in tile.city["roads"]:
			if r["bridge"] and String(r["cls"]) not in ["footway", "path", "cycleway", "steps", "pedestrian", "bridleway"]:
				tl.append(r)
		for b in tl:
			count += 1
			var pts: Array = b["pts"]
			var blocked := 0
			var first := ""
			var acc := 0.0
			for i in pts.size() - 1:
				var a := Vector3(pts[i][0], pts[i][2], pts[i][1])
				var c := Vector3(pts[i + 1][0], pts[i + 1][2], pts[i + 1][1])
				var seg := a.distance_to(c)
				var dir := (c - a).normalized()
				var n := int(seg / 2.0) + 1
				for j in n:
					var p := a.lerp(c, float(j) / n)
					var bs := BoxShape3D.new()
					bs.size = Vector3(1.8, 0.7, 4.0)
					var q := PhysicsShapeQueryParameters3D.new()
					q.shape = bs
					q.collision_mask = 1
					var basis := Basis.looking_at(Vector3(dir.x, 0, dir.z).normalized(), Vector3.UP)
					q.transform = Transform3D(basis, p + Vector3(0, 0.75, 0))
					var hits := space.intersect_shape(q, 4)
					if hits.size() > 0:
						blocked += 1
						if first == "":
							var col: Object = hits[0]["collider"]
							first = "bei (%.0f,%.0f,y=%.1f) %s" % [p.x, p.z, p.y, String(col.get_parent().name) + "/" + String(col.name)]
					# Boden unter dem Fahrzeug: Deck muss tragen
					var rq := PhysicsRayQueryParameters3D.create(p + Vector3(0, 1.5, 0), p - Vector3(0, 2.0, 0), 1)
					var rh := space.intersect_ray(rq)
					if rh.is_empty() or absf(rh["position"].y - p.y) > 0.5:
						blocked += 1
						if first == "":
							first = "kein Boden bei (%.0f,%.0f) Soll y=%.1f ist %s" % [p.x, p.z, p.y, "keiner" if rh.is_empty() else "%.1f" % rh["position"].y]
				acc += seg
			if blocked > 0:
				bad_total += 1
				print("BRÜCKE KAPUTT %s id=%s Länge %.0f m, %d Stellen, erste: %s" % [k, str(b["id"]), acc, blocked, first])
	print("BRÜCKENTEST: %d Brücken geprüft, %d auffällig" % [count, bad_total])
	get_tree().quit()


func _on_tile_added(tile: Tile) -> void:
	if taxi:
		taxi.add_stands(tile)
	var t0 := Time.get_ticks_usec()
	var tr := OS.get_cmdline_user_args().has("--attachtrace")
	peds.add_tile(tile)
	if tr: print("tile_added %s: peds %.1f ms" % [tile.key, (Time.get_ticks_usec() - t0) / 1000.0])
	# Während der Fahrt die drei Blöcke (Fußgänger, Gleise, Fahrgraph: zusammen bis 65 ms) auf drei Bilder verteilen.
	# Beim Start bleibt alles in einem Bild, weil der Aufbau gleich danach auf den Graphen zugreift.
	var spread := traffic != null and ready_to_play
	if spread:
		await get_tree().process_frame
		if not is_instance_valid(tile) or not world.tiles.has(tile.key):
			return
	t0 = Time.get_ticks_usec()
	tree_lod.register(tile.dressing)
	ground_cover.add_terrain(tile.terrain)
	var stops: Array = []
	for fu in tile.city.get("life", {}).get("furniture", []):
		if String(fu[0]) == "stop_pole":
			stops.append(Vector2(float(fu[1]), float(fu[2])))
	for m in tile.city.get("stops", {}).get("masts", []):
		if String(m[6]) == "tram":
			stops.append(Vector2(float(m[0]), float(m[1])))
	trams.add_rails(tile.terrain, tile.city["rails"], tile.tram_container, tile.city.get("tram_poles", []), stops)
	if tr: print("tile_added %s: tram %.1f ms" % [tile.key, (Time.get_ticks_usec() - t0) / 1000.0])
	if spread:
		await get_tree().process_frame
		# Rechnet der Verkehr gerade, hielte das Abwarten das Bild bis 64 ms an: lieber ein paar Bilder später anhängen
		for i in 60:
			if not is_instance_valid(traffic) or not traffic.rechnet():
				break
			await get_tree().process_frame
		if not is_instance_valid(tile) or not world.tiles.has(tile.key):
			return
	t0 = Time.get_ticks_usec()
	if traffic:
		traffic.add_graph(tile.city["graph"], tile.key)
	else:
		pending_graphs.append([tile.city["graph"], tile.key])
	if tr: print("tile_added %s: graph %.1f ms" % [tile.key, (Time.get_ticks_usec() - t0) / 1000.0])


func _on_tile_removed(tile: Tile) -> void:
	if taxi:
		taxi.remove_stands(tile)
	peds.remove_tile(tile)
	tree_lod.unregister(tile.dressing)
	ground_cover.remove_terrain(tile.terrain)


func _spawn_point() -> Array:
	var start := Vector2(494.0, 60.0)
	if args.has("drive") and String(args["drive"]).contains(","):
		var d: PackedStringArray = String(args["drive"]).split(",")
		start = Vector2(float(d[0]), float(d[1]))
	var hit: Dictionary = world.nearest(start.x, start.y, 120.0, String(args.get("street", "")))
	if hit.is_empty():
		return [Vector3(start.x, world.height_at(start.x, start.y) + 1.0, start.y), 0.0]
	var t := Vector2(hit["tx"], hit["tz"])
	var n := Vector2(-t.y, t.x)
	var p := Vector2(hit["px"], hit["pz"]) + n * minf(float(hit["road"]["width"]) * 0.22, 1.8)
	var yaw := atan2(-t.x, -t.y)
	var py: float = float(hit["py"]) + 0.9 if bool(hit["bridge"]) else world.height_at(p.x, p.y) + 0.9
	return [Vector3(p.x, py, p.y), yaw]


func _setup_game() -> void:
	player = PlayerCar.new()
	player.name = "Taxi"
	add_child(player)
	player.setup()
	var sp := _spawn_point()
	player.global_transform = Transform3D(Basis(Vector3.UP, sp[1]), sp[0])
	if args.has("autodrive"):
		player.override_input = true
		player.in_throttle = float(args["autodrive"])
		player.in_steer = float(args.get("steerval", 0.0))
	cam_rig = CamRig.new()
	cam_rig.name = "CamRig"
	add_child(cam_rig)
	cam_rig.setup(player)
	cam_rig.cam.make_current()
	var skid := SkidFX.new()
	skid.name = "SkidFX"
	add_child(skid)
	skid.setup(player)
	cam_rig.mode = int(args.get("camera", 0))
	walker = Walker.new()
	walker.name = "Walker"
	add_child(walker)
	walker.setup(self, world)
	mitfahrt = Mitfahrt.new()
	mitfahrt.name = "Mitfahrt"
	add_child(mitfahrt)
	mitfahrt.setup(self, walker)

	traffic = Traffic.new()
	traffic.name = "Traffic"
	add_child(traffic)
	traffic.setup(world, Dressing.new(), player, cam_rig.cam)
	Departures.traffic = traffic
	Departures.trams = trams
	for g in pending_graphs:
		traffic.add_graph(g[0], g[1])
	pending_graphs.clear()
	traffic.target_count = int(args.get("traffic", traffic_levels[traffic_i]))
	traffic.bus_target = int(args.get("buses", 7))
	if args.has("aisync"):
		AICar.sync_phys = args["aisync"] == "1"
	traffic.trams = trams

	audio = CarAudio.new()
	audio.name = "Audio"
	add_child(audio)
	audio.setup(player)
	world_audio = WorldAudio.new()
	world_audio.name = "WorldAudio"
	add_child(world_audio)
	world_audio.setup(traffic, trams, cam_rig.cam, env_mgr, world)
	if args.has("drivebench"):
		var db := DriveBench.new()
		db.name = "DriveBench"
		add_child(db)
		db.start(self, player, traffic, world, args)
		AudioServer.set_bus_mute(0, true)
	if args.has("routetest") or args.has("routelist"):
		var rt := RouteTest.new()
		rt.name = "RouteTest"
		add_child(rt)
		rt.start(self, args)
		AudioServer.set_bus_mute(0, true)
	if args.has("tunneltest"):
		var tt := TunnelTest.new()
		tt.name = "TunnelTest"
		add_child(tt)
		tt.start(self, args)
		AudioServer.set_bus_mute(0, true)
	if args.has("walktest"):
		var wt := WalkTest.new()
		wt.name = "WalkTest"
		add_child(wt)
		wt.start(self, args)
		AudioServer.set_bus_mute(0, true)
	if args.has("vehshot"):
		var vs := VehShot.new()
		vs.name = "VehShot"
		add_child(vs)
		vs.start(self, args)
		AudioServer.set_bus_mute(0, true)
	if args.has("shot") or args.has("trafficbench"):
		audio.volume = 0.0
		audio.set_muted(true)

	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	hud = Hud.new()
	layer.add_child(hud)
	hud.car = player
	hud.env_mgr = env_mgr
	hud.traffic = traffic
	hud.index = world
	hud.world = world
	hud.cam_rig = cam_rig
	hud.walker = walker
	dampfer = Dampfer.new()
	dampfer.name = "Dampfer"
	boats.add_child(dampfer)            # rechnet damit nach den Schiffen und vor Figur und Kamera
	dampfer.setup(self, boats)
	if args.has("dampfertest"):
		var pt := DampferTest.new()
		pt.name = "DampferTest"
		add_child(pt)
		pt.start(self, args)
		AudioServer.set_bus_mute(0, true)
	if not args.has("notaxi") and not args.has("routelist") and not args.has("routetest") and not args.has("trafficbench"):
		taxi = TaxiGame.new()
		taxi.name = "TaxiGame"
		add_child(taxi)
		taxi.setup(player, traffic, hud)
		hud.taxi = taxi
		for tk in world.tiles:
			taxi.add_stands(world.tiles[tk])
	route_guide = RouteGuide.new()
	route_guide.name = "RouteGuide"
	add_child(route_guide)
	route_guide.setup(player, traffic, taxi, world)
	help_overlay = HelpOverlay.new()
	help_overlay.name = "Help"
	add_child(help_overlay)
	if hud:
		hud.message("H zeigt alle Befehle", 7.0)
	speed_cams = SpeedCams.new()
	speed_cams.name = "SpeedCams"
	add_child(speed_cams)
	speed_cams.setup(player, hud, taxi, world)
	speed_cams.traffic = traffic
	if OS.get_cmdline_user_args().has("--attachtrace"):
		FrameProbe.install(self)
	if args.has("routeguide"):
		var rg := String(args["routeguide"]).split(",")
		route_guide.fixed_target = Vector3(float(rg[0]), 0.0, float(rg[1]))
		route_guide.enabled = true
	street_picker = StreetPicker.new()
	street_picker.name = "StreetPicker"
	add_child(street_picker)
	street_picker.chosen.connect(_teleport_to)
	_make_pause_menu()
	if not args.has("shot"):
		hud.message("Los geht's!  R = zurücksetzen · C = Kamera · L = Licht · M = Karte · Eingabe = aussteigen", 5.0)
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		if Controls.steam_controller_desktop_mode():
			hud.message("Steam Controller im Desktop-Modus: Spiel über Steam mit Layout „Gamepad“ starten (F1 zeigt wie) · Notbehelf RT/LT = Gas/Bremse", 9.0)


func _make_pause_menu() -> void:
	pause_layer = CanvasLayer.new()
	pause_layer.layer = 50
	pause_layer.process_mode = Node.PROCESS_MODE_ALWAYS
	pause_layer.visible = false
	add_child(pause_layer)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.55)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	pause_layer.add_child(dim)
	var panel := PanelContainer.new()
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.position = Vector2(-200, -330)
	panel.custom_minimum_size = Vector2(400, 660)
	pause_layer.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	panel.add_child(box)
	var title := Label.new()
	title.text = "Pause"
	title.add_theme_font_size_override("font_size", 34)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(title)
	for def in [["resume", "Weiter"], ["time", ""], ["weather", ""], ["quality", ""], ["scale", ""], ["traffic", ""], ["damage", ""], ["route", ""], ["repair", "Auto reparieren (F5)"], ["input", "Eingabetest (Controller)"], ["quit", "Beenden"]]:
		var b := Button.new()
		b.text = def[1]
		b.custom_minimum_size = Vector2(0, 46)
		b.add_theme_font_size_override("font_size", 22)
		box.add_child(b)
		pause_buttons[def[0]] = b
		b.pressed.connect(_on_pause_button.bind(def[0]))
		if def[0] == "resume":
			# Lautstärke direkt unter "Weiter"
			GameSettings.load_settings()
			for sdef in [["master", "Lautstärke gesamt", GameSettings.master_volume], ["vehicle", "Lautstärke Fahrzeug", GameSettings.vehicle_volume]]:
				var row := HBoxContainer.new()
				var lb := Label.new()
				lb.custom_minimum_size = Vector2(190, 0)
				lb.add_theme_font_size_override("font_size", 18)
				row.add_child(lb)
				var sl := HSlider.new()
				sl.min_value = 0
				sl.max_value = 100
				sl.step = 5
				sl.value = roundf(float(sdef[2]) * 100.0)
				sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				sl.custom_minimum_size = Vector2(0, 32)
				sl.focus_mode = Control.FOCUS_ALL
				row.add_child(sl)
				box.add_child(row)
				pause_sliders[sdef[0]] = [sl, lb, sdef[1]]
				sl.value_changed.connect(_on_volume.bind(sdef[0]))
				_on_volume(sl.value, sdef[0], false)
	var hint := Label.new()
	hint.text = "RT Gas · LT Bremse/Rückwärts · linker Stick lenken · rechter Stick umsehen · RB Handbremse · LB zurückschauen\nA/X hoch-/runterschalten · B Reset (2× = reparieren) · Y Kamera · L3 Hupe · R3 Automatik/Manuell\nSteuerkreuz ↑ Licht · ↓ Karte · ←/→ Tageszeit · Start Pause\nEingabe (Y halten) aussteigen und zu Fuß gehen · P (B) Taxi herbeirufen"
	hint.add_theme_font_size_override("font_size", 13)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD
	box.add_child(hint)
	_refresh_pause_labels()


func _on_volume(v: float, id: String, save: bool = true) -> void:
	if id == "master":
		GameSettings.master_volume = v / 100.0
	else:
		GameSettings.vehicle_volume = v / 100.0
	GameSettings.apply_audio()
	var e: Array = pause_sliders.get(id, [])
	if not e.is_empty():
		(e[1] as Label).text = "%s: %d %%" % [e[2], int(v)]
	if save:
		GameSettings.save_settings()


func _refresh_pause_labels() -> void:
	pause_buttons["time"].text = "Tageszeit: %02d:%02d  (+3 Std.)" % [int(env_mgr.hours), int(fposmod(env_mgr.hours, 1.0) * 60.0)]
	pause_buttons["quality"].text = "Grafik: " + EnvManager.QUALITY_NAMES[env_mgr.quality]
	pause_buttons["weather"].text = "Wetter: " + EnvManager.WEATHER_NAMES[env_mgr.weather] + " (F6)"
	var esc := env_mgr.effective_scale()
	# Eine feste Auflösung schaltet den Ausgleich der Bildrate ab, das muss dastehen
	var hinweis := EnvManager.upscaler_name() if esc < 0.99 else "nativ"
	if not EnvManager._is_metal():
		hinweis = "hält 60 Bilder/s" if env_mgr.render_scale <= 0.0 else hinweis + ", Bildrate nicht geregelt"
	pause_buttons["scale"].text = "Auflösung: %s%d %% (%s)" % ["Auto " if env_mgr.render_scale <= 0.0 else "fest ", int(round(esc * 100.0)), hinweis]
	pause_buttons["traffic"].text = "Verkehr: " + ["Leer", "Wenig", "Normal", "Dicht"][traffic_i]
	pause_buttons["damage"].text = "Schaden: " + ("An" if player.damage_enabled else "Aus") + " (F4)"
	pause_buttons["route"].text = "Routenspur: " + ("An" if route_guide and route_guide.enabled else "Aus") + " (F7)"


func _cycle_quality() -> void:
	env_mgr.apply_quality((env_mgr.quality + 1) % EnvManager.QUALITY_NAMES.size())
	GameSettings.quality = env_mgr.quality
	GameSettings.save_settings()


func _on_pause_button(id: String) -> void:
	match id:
		"resume":
			_toggle_pause()
		"time":
			env_mgr.set_time(env_mgr.hours + 3.0)
		"quality":
			_cycle_quality()
		"weather":
			env_mgr.set_weather(env_mgr.weather + 1)
		"scale":
			var steps := [-1.0, 1.0, 0.85, 0.77, 0.67, 0.5]
			var cur := 0
			for i in steps.size():
				if absf(steps[i] - env_mgr.render_scale) < 0.01:
					cur = i
			env_mgr.set_render_scale(steps[(cur + 1) % steps.size()])
			GameSettings.render_scale = env_mgr.render_scale
			GameSettings.save_settings()
		"traffic":
			traffic_i = (traffic_i + 1) % 4
			traffic.target_count = traffic_levels[traffic_i]
		"damage":
			player.damage_enabled = not player.damage_enabled
		"route":
			if route_guide:
				route_guide.toggle()
		"repair":
			player.repair()
			hud.message("Auto repariert", 2.0)
		"input":
			hud.show_input = true
			_toggle_pause()
		"quit":
			get_tree().quit()
	_refresh_pause_labels()


func _toggle_pause() -> void:
	paused_menu = not paused_menu
	get_tree().paused = paused_menu
	pause_layer.visible = paused_menu
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if paused_menu else Input.MOUSE_MODE_CAPTURED
	if paused_menu:
		_refresh_pause_labels()
		(pause_buttons["resume"] as Button).grab_focus()


func _process(delta: float) -> void:
	if env_mgr:
		Departures.hours = env_mgr.hours
		Departures.minute_offset = Time.get_ticks_msec() / 60000.0 if env_mgr.time_scale == 0.0 else 0.0
		Timetable.hours = env_mgr.hours
		Timetable.clock_offset = Time.get_ticks_msec() / 1000.0 if env_mgr.time_scale == 0.0 else 0.0
	frame += 1
	if not ready_to_play:
		return
	world.set_night(env_mgr.night_value)
	Landmarks.set_night(env_mgr.night_value)
	AutobahnSchilder.zeigen(AutobahnTempo.shown(env_mgr.hours, env_mgr._wet))        # dieselbe Regel stellt in traffic.gd den Verkehr
	var focus := Vector3.ZERO
	if _teleporting:
		focus = _ziel
	elif on_foot():
		focus = walker.global_position
	elif player:
		focus = player.global_position
	elif fly_cam:
		focus = fly_cam.global_position
	if Input.is_action_just_pressed("street_picker") and street_picker and not paused_menu:
		street_picker.toggle()
	world.focus = focus
	world.update_lights(focus, delta)
	if world.street_lights._quality != env_mgr.quality:
		world.street_lights.set_quality(env_mgr.quality)
	trams.focus = focus
	boats.focus = focus
	peds.focus = focus
	# Detailstufen in Fahrtrichtung vorausschauen (bei 120 km/h ~40 m), damit nahe Bäume/Bewuchs nicht nachhinken
	var ahead := focus
	if player:
		var mv := walker.velocity if on_foot() else player.linear_velocity
		var hv := Vector3(mv.x, 0.0, mv.z) * 1.2
		ahead = focus + hv.limit_length(45.0)
	tree_lod.focus = ahead
	tree_lod.set_quality(env_mgr.quality)
	Buildings.set_quality(get_tree(), env_mgr.quality)
	ground_cover.focus = ahead
	ground_cover.enabled = env_mgr.quality >= 1

	if args.has("skidtest") and player:
		# Entwicklertest Reifenspuren: 3 s Vollgas, dann Handbremse + voller Einschlag, Bild aus der Verfolgerkamera
		test_t += delta
		player.override_input = true
		player.in_throttle = 1.0 if test_t < 3.5 else 0.3
		player.in_steer = 0.0 if test_t < 3.5 else 1.0
		player.in_handbrake = test_t >= 3.5 and test_t < 5.0
	if args.has("shot") and frame >= int(args.get("frames", 120)) + 30 and world.all_loaded():
		if args.has("probe"):
			Probe.run(self, String(args["probe"]))
		var img := get_viewport().get_texture().get_image()
		img.save_png(String(args["shot"]))
		var extra := ""
		if player:
			var moving := 0
			var vsum := 0.0
			for c in traffic.cars:
				vsum += (c as AICar).speed
				if (c as AICar).speed > 1.0:
					moving += 1
			extra = " v=%.1f km/h gear=%d rpm=%d grounded=%d cars=%d (fahrend %d, Ø %.1f km/h)" % [player.get_speed_kmh(), player.gear, player.rpm, player.grounded, traffic.cars.size(), moving, vsum / maxf(traffic.cars.size(), 1) * 3.6]
			extra += " peds=%d pfade=%d" % [peds.peds.size(), peds.cells.size()]
			if player.damage:
				extra += " SCHADEN=%.2f vorn=%.2f glas=%d" % [player.damage.total, player.damage.front, player.damage.glass_level]
		print("Screenshot gespeichert: ", args["shot"], " FPS: ", Engine.get_frames_per_second(), extra, "  GroundCover: Zellen ", ground_cover.built, " Pflanzen ", ground_cover.placed, " Kacheln ", ground_cover.terrains.size())
		get_tree().quit()
		return

	if args.has("coltest"):
		_collision_test()
		return
	# --- Verkehr: Anfang --- Flug- und Bildmodus haben kein Spielerauto, die Zuweisungen am Ende dieser Funktion erreichen sie nie.
	# Ohne diesen Block führen nachts alle Wagen und Bahnen ohne Licht, und bei Regen bremste niemand früher.
	if player == null:
		if traffic:
			traffic.set_night(env_mgr.night_value)
			traffic.rain = env_mgr._wet
		trams.set_night(env_mgr.night_value)
	# --- Verkehr: Ende ---
	if fly_cam:
		_fly(delta)
		return
	if player == null:
		return
	if args.has("drivetest"):
		_drive_test(delta)
		return

	if Input.is_action_just_pressed("inputtest"):
		hud.show_input = not hud.show_input
	if on_foot():
		_park_car()
	else:
		_check_player_bounds()
	# Spiel-Eingaben
	if traffic and traffic.radio != "" and hud:
		hud.message(traffic.radio, 7.0)
		traffic.radio = ""
	if Input.is_action_just_pressed("help"):
		help_overlay.toggle()
	if Input.is_action_just_pressed("pause"):
		if help_overlay.is_open():
			help_overlay.close()
			return
		_toggle_pause()
	if Input.is_action_just_pressed("weather") and hud:
		env_mgr.set_weather(env_mgr.weather + 1)
		hud.message("Wetter: " + EnvManager.WEATHER_NAMES[env_mgr.weather], 2.0)
	if paused_menu:
		return
	_foot_input(delta)
	if Input.is_action_just_pressed("lights") and not on_foot():
		player.lights_on = not player.lights_on
		auto_lights = false
	if Input.is_action_just_pressed("reset") and not Input.is_action_pressed("look_back") and not on_foot():
		player.reset_upright()
	if Input.is_action_just_pressed("repair") and not on_foot():
		player.repair()
		hud.message("Auto repariert", 2.0)
	if Input.is_action_just_pressed("damage_toggle"):
		player.damage_enabled = not player.damage_enabled
		hud.message("Schaden: " + ("an" if player.damage_enabled else "aus"), 2.0)
	if Input.is_action_just_pressed("map"):
		hud.minimap.big = not hud.minimap.big
	var cruising: bool = player != null and player.cruise_on      # Steuerkreuz ←/→ stellt dann den Tempomat
	if Input.is_action_pressed("time_forward") and not cruising:
		env_mgr.set_time(env_mgr.hours + dampfer.zeitschritt(delta))
	if Input.is_action_pressed("time_back") and not cruising and not dampfer.aktiv():
		env_mgr.set_time(env_mgr.hours - delta * 1.2)
	if Input.is_action_just_pressed("quality"):
		_cycle_quality()
		hud.message("Grafik: " + EnvManager.QUALITY_NAMES[env_mgr.quality], 1.5)
	var night := env_mgr.night_value > 0.35
	if night != _was_night:
		_was_night = night
		if on_foot():
			auto_lights = true                   # am abgestellten Wagen bleibt das Licht aus
		elif auto_lights:
			player.lights_on = night
		else:
			auto_lights = true
			player.lights_on = night
	traffic.set_night(env_mgr.night_value)
	traffic.rain = env_mgr._wet
	if player:
		player.world_ref = world
		player.grip = lerpf(1.0, 0.78, clampf(env_mgr._wet, 0.0, 1.0))
	trams.set_night(env_mgr.night_value)


func _fly(delta: float) -> void:
	if args.has("shot"):
		return
	var v := Vector3.ZERO
	if Input.is_key_pressed(KEY_W): v.z -= 1
	if Input.is_key_pressed(KEY_S): v.z += 1
	if Input.is_key_pressed(KEY_A): v.x -= 1
	if Input.is_key_pressed(KEY_D): v.x += 1
	if Input.is_key_pressed(KEY_E): v.y += 1
	if Input.is_key_pressed(KEY_Q): v.y -= 1
	var spd := 12.0 * (4.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0)
	fly_cam.position += fly_cam.global_transform.basis * v * spd * delta
	if Input.is_key_pressed(KEY_T):
		env_mgr.set_time(env_mgr.hours + delta * 2.0)


func _unhandled_input(event: InputEvent) -> void:
	if fly_cam and event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		fly_yaw -= event.relative.x * 0.003
		fly_pitch = clampf(fly_pitch - event.relative.y * 0.003, -1.5, 1.5)
		fly_cam.rotation = Vector3(fly_pitch, fly_yaw, 0.0)
	if fly_cam and event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else Input.MOUSE_MODE_CAPTURED


func _drive_test(delta: float) -> void:
	## Automatischer Fahrtest: Gas, Kurve, Vollbremsung, Rückwärts. Ausgabe als Zahlen.
	test_t += delta
	player.override_input = true
	var t := test_t
	var thr := 0.0
	var brk := 0.0
	var st := 0.0
	if args.has("straight"):
		thr = 0.9 if t < 14.0 else 0.0
		if t >= 16.0:
			_print_frame_stats()
			get_tree().quit()
		player.in_throttle = thr
		player.in_steer = 0.0
		if int(t * 2.0) != int((t - delta) * 2.0) and int(t * 2.0) % 2 == 0:
			print("S t=%4.1f v=%6.1f km/h gang=%d rpm=%d kr=%.2f" % [t, player.get_speed_kmh(), player.gear, player.rpm, player._kappa_rear])
			if args.has("dbg"):
				print("   ", player.dbg)
		if t > 3.0:
			ft.append(delta)
			if delta > 0.025:
				print("SPIKE t=%.2f %.0f ms busy=%s attaching=%d tiles=%d" % [t, delta * 1000.0, world.is_busy(), world._attaching.size(), world.tiles.size()])
		return
	if t < 6.0:
		thr = 1.0
	elif t < 10.0:
		thr = 0.55
		st = 0.45
	elif t < 12.0:
		thr = 0.7
		st = -0.9
	elif t < 15.0:
		brk = 1.0
	elif t < 18.0:
		brk = 1.0          # Rückwärts
	else:
		print("JITTER=%.5f m/s je Physikschritt" % player.jitter)
		get_tree().quit()
	player.in_throttle = thr
	player.in_brake = brk
	player.in_steer = st
	test_log_t -= delta
	if test_log_t <= 0.0:
		test_log_t = 0.5
		var b := player.global_transform.basis
		var roll := rad_to_deg(asin(clampf(b.x.y, -1.0, 1.0)))
		var pitch := rad_to_deg(asin(clampf(-b.z.y, -1.0, 1.0)))
		var lat := player.linear_velocity.dot(b.x)
		print("t=%4.1f v=%6.1f km/h  vlat=%5.2f  gier=%6.1f°/s  roll=%5.1f°  nick=%5.1f°  gang=%d  rpm=%4d  räder=%d  y=%.2f" % [t, player.get_speed_kmh() * signf(player.speed), lat, rad_to_deg(player.angular_velocity.y), roll, pitch, player.gear, player.rpm, player.grounded, player.global_position.y])
		if args.has("dbg"):
			print("   ", player.dbg)


func _print_frame_stats() -> void:
	var a := Array(ft)
	a.sort()
	if a.is_empty():
		return
	var sum := 0.0
	for v in a:
		sum += v
	print("FRAMEZEIT: Ø %.2f ms · p99 %.2f ms · max %.2f ms · Ausreißer(>25ms): %d von %d" % [sum / a.size() * 1000.0, a[int(a.size() * 0.99)] * 1000.0, a[a.size() - 1] * 1000.0, a.filter(func(x): return x > 0.025).size(), a.size()])


var _coltest_done := false
func _collision_test() -> void:
	## Vergleicht die Physik-Oberfläche mit der Geländehöhe an vielen Punkten.
	if _coltest_done or frame < 20:
		return
	_coltest_done = true
	var space := get_world_3d().direct_space_state
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var bad := 0
	var total := 0
	var worst := 0.0
	var pts: Array = []
	for i in 400:
		pts.append(Vector2(rng.randf_range(-990, 990), rng.randf_range(-990, 990)))
	for p in pts:
		var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, 200.0, p.y), Vector3(p.x, -200.0, p.y), 1)
		var hit := space.intersect_ray(q)
		if hit.is_empty():
			print("KEIN TREFFER bei ", p)
			bad += 1
			continue
		total += 1
		var vis := world.height_at(p.x, p.y)
		var phys: float = hit["position"].y
		# Treffer auf Gebäuden/Mauern ignorieren (liegen über dem Gelände)
		if phys > vis + 0.5:
			continue
		var diff := absf(phys - vis)
		worst = maxf(worst, diff)
		if diff > 0.35:
			bad += 1
			if bad <= 12:
				print("ABWEICHUNG bei (%.0f, %.0f): sichtbar %.2f  Physik %.2f" % [p.x, p.y, vis, phys])
	print("KOLLISIONSTEST: %d Punkte, %d auffällig, größte Abweichung %.2f m" % [total, bad, worst])
	get_tree().quit()


# --- Zu Fuß ---------------------------------------------------------------------------------------
var _y_hold := -1.0                 # Haltezeit der Kamerataste: kurz = Kamera, lang = aussteigen (Gamepad Y)
const ENTER_R := 3.2                # so nah an der Karosserie lässt sich einsteigen, auch über ein Geländer hinweg (Blaues Wunder: 2,8 m)


func on_foot() -> bool:
	return walker != null and walker.active


func _foot_input(delta: float) -> void:
	var foot := on_foot()
	hud.can_enter = foot and _car_gap() < ENTER_R
	if dampfer.eingabe(delta) or Erlebnisse.eingabe(self, delta, hud.can_enter):
		_y_hold = -1.0
		return
	if Input.is_action_just_pressed("camera") and not Input.is_action_pressed("look_back"):
		_y_hold = 0.0
	if _y_hold >= 0.0:
		_y_hold += delta
		if Input.is_action_just_released("camera"):
			_y_hold = -1.0
			var pad := not Input.is_key_pressed(KEY_C) and not Input.get_connected_joypads().is_empty() and _pad_last
			if foot and pad and hud.can_enter:
				_board()
			elif foot:
				cam_rig.walk_mode = (cam_rig.walk_mode + 1) % 3
				hud.message(cam_rig.mode_name(), 1.2)
			else:
				cam_rig.cycle_mode()
				hud.message(cam_rig.mode_name(), 1.2)
		elif _y_hold > 0.45 and not foot:
			_y_hold = -1.0
			_leave_car()
			return
	if Input.is_action_just_pressed("leave_car"):
		if not foot:
			_leave_car()
		elif hud.can_enter:
			_board()
		else:
			hud.message("Das Taxi steht %d m entfernt (P = herbeirufen)" % int(_car_gap()), 2.5)
	if not on_foot():
		return
	if Input.is_action_just_pressed("call_taxi") and not Input.is_action_pressed("look_back"):
		_call_taxi()
	if Input.is_action_just_pressed("walk_figure"):
		walker.set_figure(walker.figure() + 1)
		GameSettings.figure = walker.figure()
		GameSettings.save_settings()


var _pad_last := false              # kam die letzte Taste vom Gamepad?


func _input(event: InputEvent) -> void:
	if event is InputEventJoypadButton:
		_pad_last = true
	elif event is InputEventKey:
		_pad_last = false


func _car_gap() -> float:
	## Abstand der Figur zur Karosserie (Rechteck 4,8 x 1,9 m)
	var l := player.global_transform.affine_inverse() * walker.global_position
	return Vector2(maxf(absf(l.x) - 0.95, 0.0), maxf(absf(l.z) - 2.4, 0.0)).length() + maxf(absf(l.y) - 2.0, 0.0)


func _leave_car() -> void:
	if walker == null or _teleporting or player.override_input:
		return
	if player.linear_velocity.length() > 1.4:
		hud.message("Zum Aussteigen erst anhalten", 2.0)
		return
	var spot = _door_spot()
	if spot == null:
		hud.message("Hier ist kein Platz zum Aussteigen", 2.5)
		return
	player.parked = true
	player.lights_on = false
	walker.set_figure(GameSettings.figure)
	walker.start(spot, player.global_transform.basis.get_euler().y)
	traffic.walker = walker
	if taxi:
		taxi.on_foot = true
	cam_rig.board(walker)
	if audio and not audio._muted:
		audio.door(true)
		get_tree().create_timer(0.8).timeout.connect(func(): if on_foot(): audio.door(false))
	hud.message("W A S D gehen · Umschalt rennen · Leertaste springen · Eingabe einsteigen · P Taxi rufen", 6.0)


func _board(quiet := false) -> void:
	## Einsteigen
	Erlebnisse.abbrechen(self)                  # Straßenwahl während einer Mitfahrt
	dampfer.abbrechen()                         # Straßenwahl, während die Figur an Bord ist
	walker.stop()
	traffic.walker = null
	if taxi:
		taxi.on_foot = false
	player.freeze = false
	player.visible = true
	player.parked = false
	last_safe = player.global_position
	var b := player.global_transform.basis
	if b.y.y < 0.4:
		player.reset_upright()                   # liegt auf der Seite: aufrichten
	player.lights_on = env_mgr.night_value > 0.35 if auto_lights else player.lights_on
	cam_rig.board(null)
	if quiet:
		cam_rig._glide = 0.0
	if audio and not audio._muted:
		if not quiet:
			audio.door(false)
		audio.start_engine()


func _door_spot():
	## Freier Stehplatz neben dem Wagen: Fahrertür, sonst Beifahrerseite, dahinter, davor. null = keiner
	var yaw := player.global_transform.basis.get_euler().y
	var b := Basis(Vector3.UP, yaw)
	var c := player.global_position
	for o: Vector3 in [Vector3(-1.45, 0, 0.1), Vector3(-1.45, 0, -0.9), Vector3(-1.45, 0, 1.1), Vector3(1.45, 0, 0.1), Vector3(1.45, 0, 1.1),
			Vector3(0, 0, 2.95), Vector3(0, 0, -2.95), Vector3(-2.2, 0, 0.1), Vector3(2.2, 0, 0.1)]:
		var p = _stand(c + b * o, c.y)
		if p != null:
			return p
	return null


func _stand(p: Vector3, y: float):
	## Boden unter p in Höhe y und Platz für einen stehenden Menschen? Gibt den Standpunkt oder null
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, y + 1.3, p.z), Vector3(p.x, y - 2.2, p.z), 1)
	var hit := space.intersect_ray(q)
	if hit.is_empty() or (hit["normal"] as Vector3).y < 0.7:
		return null
	var foot: Vector3 = hit["position"]
	var cap := CapsuleShape3D.new()
	cap.radius = Walker.RADIUS + 0.04
	cap.height = Walker.HEIGHT - 0.1
	var s := PhysicsShapeQueryParameters3D.new()
	s.shape = cap
	s.collision_mask = 1 | 2 | 4
	s.transform = Transform3D(Basis(), foot + Vector3(0, Walker.HEIGHT * 0.5 + 0.12, 0))
	if not space.intersect_shape(s, 1).is_empty() or walker.water_depth(foot) > 0.5:
		return null
	return foot + Vector3(0, 0.03, 0)


func _park_car() -> void:
	## Abgestellter Wagen: Ohne Boden (Kachel entladen) fiele er durch die Welt. Er friert ein, sobald er steht oder weit weg ist
	var p := player.global_position
	var ground := world.has_ground(p.x, p.z)
	player.visible = ground
	var far := p.distance_to(walker.global_position) > 250.0
	if not ground or far:
		if not player.freeze:
			player.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
			player.freeze = true
	elif player.freeze and world.all_loaded():
		player.freeze = false
	else:
		_taxi_beiseite()


var _rand_t := 0.0                  # nächste Prüfung, ob das leere Taxi im Weg steht
var _rand_ort := Vector3.INF        # hier ist schon geprüft


## Wer an der Haltestelle aussteigt und auf die Bahn wartet, darf sie nicht mit dem eigenen Taxi aussperren: Vor dem Wagen des Spielers
## halten die Bahnen an, dahinter staut sich alles. Steht er auf dem Gleis oder mitten auf der Fahrbahn, rückt er an den Straßenrand,
## sobald niemand hinsieht. Am Bord geparkt bleibt er, wo er ist.
func _taxi_beiseite() -> void:
	_rand_t -= get_process_delta_time()
	if _rand_t > 0.0:
		return
	_rand_t = 1.0
	var p := player.global_position
	var d := p.distance_to(walker.global_position)
	if player.linear_velocity.length() > 0.3:
		return
	var wartet := false                      # jemand kommt seit 12 s nicht vorbei: dann auch vor den Augen des Spielers
	for c: AICar in traffic.cars:
		if c.blocker == player and c.blocked_t > 12.0:
			wartet = true
	if not wartet and (d < 6.0 or p.distance_to(_rand_ort) < 0.5 or (d < 90.0 and cam_rig.cam.is_position_in_frustum(p + Vector3(0, 0.7, 0)))):
		return
	_rand_ort = p
	var v := -player.global_transform.basis.z * 2.1
	if not walker.fahrbahn(p, 1.4) and not _am_gleis(p, v, trams.gleise_nahe(p, 6.0)):
		return
	var at := _taxi_beside(p, true)
	if at.is_empty():
		return
	player.global_transform = Transform3D(Basis(Vector3.UP, at[1]), at[0])
	player.linear_velocity = Vector3.ZERO
	player.angular_velocity = Vector3.ZERO
	player.reset_physics_interpolation()
	last_safe = player.global_position
	_rand_ort = last_safe
	if wartet:
		hud.message("Dein Taxi stand im Weg und wartet jetzt am Straßenrand", 4.0)


## Ragt ein Wagen an p (v = Mitte bis Bug) in das Lichtraumprofil einer Bahn?
func _am_gleis(p: Vector3, v: Vector3, gleise: Array) -> bool:
	for g: Array in gleise:
		for k: float in [-1.0, 0.0, 1.0]:
			var q := Vector2(p.x + v.x * k, p.z + v.z * k)
			if Geometry2D.get_closest_point_to_segment(q, g[0], g[1]).distance_to(q) < 2.6:
				return true
	return false


func _call_taxi() -> void:
	## Das Taxi steht auf der nächsten Straße bereit: rechter Fahrstreifen, in Fahrtrichtung, 4 bis 60 m entfernt und frei von anderen
	var at := _taxi_spot(walker.global_position)
	if at.is_empty() or Vector2(at[0].x - walker.global_position.x, at[0].z - walker.global_position.z).length() > 28.0:
		# Fußgängerzone, Park, Feldweg: Die nächste Straße ist weit, also hält es auf freier Fläche gleich nebenan
		var near := _taxi_beside(walker.global_position)
		if not near.is_empty():
			at = near
	if at.is_empty():
		hud.message("Hier kommt kein Taxi hin", 2.5)
		return
	player.freeze = false
	player.visible = true
	player.linear_velocity = Vector3.ZERO
	player.angular_velocity = Vector3.ZERO
	player.global_transform = Transform3D(Basis(Vector3.UP, at[1]), at[0])
	player.reset_physics_interpolation()
	player.honk_t = 0.35
	last_safe = player.global_position
	hud.message("Dein Taxi steht bereit, %d m entfernt" % int(_car_gap() + 1.0), 3.0)


func _taxi_beside(me: Vector3, am_rand := false) -> Array:
	## Freie, ebene Stelle im Umkreis von me, möglichst im Blick. am_rand: neben Fahrbahn und Gleis
	var gleise: Array = trams.gleise_nahe(me, 24.0) if am_rand else []
	var space := get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(2.4, 1.2, 5.6)
	for r: float in [5.0, 7.0, 9.0, 12.0, 16.0]:
		for k in 16:
			# abwechselnd links und rechts, vorn beginnend
			var a := cam_rig.walk_yaw + (0.5 + float(k / 2)) * TAU / 16.0 * (1.0 if k % 2 == 0 else -1.0)
			var d := Vector3(-sin(a), 0, -cos(a))
			var p := me + d * r
			var yaw := a + PI * 0.5
			var f := Vector3(-sin(yaw), 0, -cos(yaw)) * 2.1
			var s := Vector3(f.z, 0, -f.x).normalized() * 0.85
			if am_rand and (_am_gleis(p, f, gleise) or [f + s, f - s, -f + s, -f - s].any(func(o: Vector3) -> bool: return walker.fahrbahn(p + o))):
				continue
			var ys: Array[float] = []
			for o: Vector3 in [f + s, f - s, -f + s, -f - s, Vector3.ZERO]:
				var ray := PhysicsRayQueryParameters3D.create(p + o + Vector3(0, 1.6, 0), p + o - Vector3(0, 2.0, 0), 1)
				var hit := space.intersect_ray(ray)
				if hit.is_empty() or (hit["normal"] as Vector3).y < 0.9:
					break
				ys.append((hit["position"] as Vector3).y)
			if ys.size() < 5 or ys.max() - ys.min() > 0.5 or walker.water_depth(Vector3(p.x, ys[4], p.z)) > 0.05:
				continue
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.collision_mask = 1 | 4 | Walker.LAYER
			q.transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(p.x, ys.max() + 0.95, p.z))
			if not space.intersect_shape(q, 1).is_empty():
				continue
			return [Vector3(p.x, ys.max() + 0.45, p.z), yaw]
	return []


const TAXI_ROADS := ["primary", "secondary", "tertiary", "residential", "unclassified", "living_street", "primary_link", "secondary_link", "tertiary_link",
	"trunk", "trunk_link", "motorway", "motorway_link", "service"]


func _taxi_spot(me: Vector3) -> Array:
	var best: Array = []
	var cand: Array = []
	var seen := {}
	for ring in [1, 4]:                                  # erst die Umgebung, dann bis 400 m
		for cx in range(floori(me.x / 100.0) - ring, floori(me.x / 100.0) + ring + 1):
			for cz in range(floori(me.z / 100.0) - ring, floori(me.z / 100.0) + ring + 1):
				for ei: int in traffic.edge_near_cells.get(Vector2i(cx, cz), []):
					if seen.has(ei):
						continue
					seen[ei] = true
					var e: Dictionary = traffic.edges[ei]
					if not (String(e["cls"]) in TAXI_ROADS):
						continue
					var pen := 25.0 if String(e["cls"]) == "service" else 0.0
					# Autobahn: auf dem Standstreifen halten, nicht auf der rechten Spur
					var mwl := Traffic.mw_layout(e)
					var side := (mwl.y + mwl.z) * 0.5 if mwl.z >= 2.2 else 0.0
					for dir: int in ([1, -1] if int(e["oneway"]) == 0 else [int(e["oneway"])]):
						var pts := traffic.edge_points(ei, dir)
						var l := float(e["len"])
						var s := minf(4.0, l * 0.5)
						while s <= l - minf(4.0, l * 0.5) + 0.01:
							var p := traffic._point_at(pts, s)
							var p2 := traffic._point_at(pts, minf(s + 1.5, l))
							if side > 0.0:
								var r := Vector3(-(p2.z - p.z), 0.0, p2.x - p.x).normalized() * side
								p += r
								p2 += r
							var d := Vector2(p.x - me.x, p.z - me.z).length()
							if d > 4.5 and d < 420.0:
								cand.append([absf(d - 8.0) + pen + absf(p.y - me.y) * 4.0, p, p2, d])
							s += 4.0
		if not cand.is_empty():
			break
	cand.sort_custom(func(a, b): return a[0] < b[0])
	var space := get_world_3d().direct_space_state
	var box := BoxShape3D.new()
	box.size = Vector3(2.1, 1.2, 5.4)
	for i in mini(cand.size(), 90):
		var p: Vector3 = cand[i][1]
		var t: Vector3 = cand[i][2] - p
		if Vector2(t.x, t.z).length() < 0.2:
			continue
		var yaw := atan2(-t.x, -t.z)
		var ray := PhysicsRayQueryParameters3D.create(p + Vector3(0, 2.2, 0), p - Vector3(0, 2.5, 0), 1)
		var hit := space.intersect_ray(ray)
		if hit.is_empty() or (hit["normal"] as Vector3).y < 0.85:
			continue
		var y: float = (hit["position"] as Vector3).y
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = box
		q.collision_mask = 1 | 4 | Walker.LAYER
		q.transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(p.x, y + 1.15, p.z))
		if not space.intersect_shape(q, 1).is_empty():
			continue
		return [Vector3(p.x, y + 0.45, p.z), yaw]
	return best


func _check_player_bounds() -> void:
	if player == null or _teleporting:               # während eines Sprungs steht der Wagen absichtlich ohne Boden
		return
	var p := player.global_position
	var has := world.has_ground(p.x, p.z)
	if has and (p.y > world.height_at(p.x, p.z) - 6.0 or Tunnels.inside(p)) and p.y < 600.0:
		last_safe = p
		return
	var target := last_safe if last_safe != Vector3.ZERO else p
	var sp := _spawn_point_near(Vector2(target.x, target.z))
	player.linear_velocity = Vector3.ZERO
	player.angular_velocity = Vector3.ZERO
	player.global_transform = Transform3D(Basis(Vector3.UP, sp[1]), sp[0])
	if hud:
		hud.message("Zurück auf die Straße gesetzt", 2.5)


func _spawn_point_near(start: Vector2, pref_name: String = "") -> Array:
	var hit: Dictionary = world.nearest(start.x, start.y, 250.0, pref_name)
	if hit.is_empty():
		return [Vector3(start.x, world.height_at(start.x, start.y) + 1.0, start.y), 0.0]
	var t := Vector2(hit["tx"], hit["tz"])
	var n := Vector2(-t.y, t.x)
	var pp := Vector2(hit["px"], hit["pz"]) + n * minf(float(hit["road"]["width"]) * 0.22, 1.8)
	var py: float = float(hit["py"]) + 0.9 if bool(hit["bridge"]) else world.height_at(pp.x, pp.y) + 0.9
	return [Vector3(pp.x, py, pp.y), atan2(-t.x, -t.y)]


func _exit_tree() -> void:
	_release_statics()


static func _release_statics() -> void:
	## Statische Caches leeren, bevor die Engine herunterfährt: halten statische Felder beim Beenden noch
	## Texturen/Materialien, gibt Godot sie erst nach dem RenderingServer frei -> Absturz beim Beenden
	## (im exportierten Spiel beobachtet). Kindknoten (World samt Worker-Thread) sind hier schon raus.
	TexLib._tex.clear()
	TexLib._mats.clear()
	DamageFx.release()                 # SCHADEN: Netze, Shader und Klänge des Schadensmodells
	TreeModels.release()
	Allotments._mats.clear()
	preload("res://scripts/park_beds.gd").release()
	preload("res://scripts/park_gardens.gd").release()
	Terrain._arrays_cache.clear()
	Terrain._grid_cache.clear()
	Trams.emit_mats.clear()
	TramUnit._glass = null
	Dressing._part_cache.clear()
	Dressing._sig_parts.clear()
	Dressing._lamp_mats.clear()
	FarLights.release()
	Landmarks.freigeben()
	WERKSTOFF_VORRAT.freigeben()
	Peds._tint_cache.clear()
	SkidFX._dot = null
	Boats._puff = null
	CarModel._glass = null
	CarModel.shared_emit.clear()
	CarModel._ai_paint.clear()
	CarModel._ai_light.clear()
	CarModel.ai_emit.clear()
	StreetLife._parts.clear()
	StreetLife._font = null
	StreetLife._serif_font = null
	StreetLife._sign_cells.clear()
	StreetLife._sign_plates.clear()
	StreetLife._mat_cache.clear()
	ParkedCars._static_parts.clear()
	Stops._scenes.clear()
	Stops._mats.clear()
	Stops._rail_parts.clear()
	Tunnels._mats.clear()
	Terrain._tun_shader = null
	# Alle übrigen statischen Vorräte (Liste aus tools/statik_liste.py)
	var liste: Dictionary = preload("res://scripts/statik_liste.gd").LISTE
	for name: String in liste:
		var pfad := "res://scripts/" + name
		if not ResourceLoader.has_cached(pfad):
			continue
		var skript := load(pfad) as GDScript
		for feld: String in liste[name]:
			var wert: Variant = skript.get(feld)
			if wert is Dictionary or wert is Array:
				if not wert.is_read_only():
					wert.clear()
			elif wert is RefCounted:
				skript.set(feld, null)
	if "--statik" in OS.get_cmdline_args() + OS.get_cmdline_user_args():
		load("res://scripts/dev/statik_pruef.gd").run()
