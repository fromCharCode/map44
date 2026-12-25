extends SceneTree
## Dampf und Motorrauch am fahrenden Spielerwagen (Entwickler), ohne Stadt: je Tempo ein Bild von hinten und eins vom Fahrersitz.
##   godot --path . --resolution 1280x720 -s res://scripts/dev/steam_probe.gd -- --out=<Ordner> [--stunde=13.5]

class Stand extends Node3D:
	var world: Object


var opt := {}
var _last := 0


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var p := a.trim_prefix("--").split("=")
		opt[p[0]] = p[1] if p.size() > 1 else "1"
	_run.call_deferred()


## Liegt das Fenster ganz hinter anderen, zeichnet macOS es nicht mehr, und Aufnahmen warteten endlos
func _process(_d: float) -> bool:
	if Engine.get_process_frames() < 12:
		print("ZEIT Bild %d: %d ms, Fenster %s" % [Engine.get_process_frames(), Time.get_ticks_msec(), "sichtbar" if DisplayServer.window_can_draw() else "verdeckt"])
	var now := Time.get_ticks_msec()
	if _last > 0 and now - _last > 400:                  # übersetzte Shader oder ein eingefrorener Lauf
		print("HÄNGER Bild %d: %d ms, bis %d ms nach dem Start" % [Engine.get_process_frames(), now - _last, now])
	_last = now
	if not DisplayServer.window_can_draw():
		RenderingServer.force_draw(false)
	return false


func _run() -> void:
	EnvManager.register_globals()
	Controls.setup()
	Engine.max_fps = 60
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)        # sonst wartet jedes Bild auf ein verdecktes Fenster
	print("ZEIT Beginn %d ms" % Time.get_ticks_msec())
	var env := EnvManager.new()
	root.add_child(env)
	var nz := FastNoiseLite.new()
	nz.frequency = 0.01
	env.setup(ImageTexture.create_from_image(nz.get_seamless_image(512, 512)))
	env.time_scale = 0.0
	env.set_time(float(opt.get("stunde", "13.5")))
	env.set_weather(0)
	env.snap_weather()
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = WorldBoundaryShape3D.new()
	body.add_child(cs)
	root.add_child(body)
	var ground := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(1600, 1600)
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.22, 0.22, 0.22)
	gm.roughness = 0.9
	pl.material = gm
	ground.mesh = pl
	root.add_child(ground)
	# Pfosten am Rand, sonst ist im Bild nicht zu sehen, wie dicht der Dampf ist
	for i in 60:
		var b := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.4, 5.0, 0.4)
		b.mesh = bm
		b.position = Vector3(5.0 if i % 2 == 0 else -5.0, 2.5, 60.0 - i * 6.0)
		root.add_child(b)
	var p := PlayerCar.new()
	root.add_child(p)
	p.setup()
	p.override_input = true
	p.global_position = Vector3(0, 0.1, 40)
	var rig := CamRig.new()
	root.add_child(rig)
	rig.setup(p)
	rig.cam.make_current()
	print("ZEIT Aufbau %d ms" % Time.get_ticks_msec())
	await process_frame
	await process_frame
	print("ZEIT zwei Bilder %d ms" % Time.get_ticks_msec())
	await _drive(p, 0.0, 1.0)
	for i in 2:
		p.damage.strike(Vector3(0.3 - 0.6 * i, 0.6, -2.2), Vector3(0, 0, 1), 11.0, 725.0)
		await _drive(p, 0.0, 0.6)
	print("DAMPFPROBE Front %.2f, %d ms, %d Bilder" % [p.damage.front, Time.get_ticks_msec(), Engine.get_process_frames()])
	for kmh in [0.0, 20.0, 42.0, 80.0]:
		for mode in [0, 2]:
			rig.mode = mode
			p.global_position = Vector3(0, p.global_position.y, 40)
			p.damage.mech.coolant = 0.0
			p.damage.mech._wet = 1.0
			p.damage.mech.temp = 0.95
			p.damage.mech.dead = false
			await _drive(p, kmh, 3.5)
			var f := "%s/dampf_%02.0f_%s.jpg" % [opt.get("out", "user://"), kmh, "sitz" if mode == 2 else "hinten"]
			if DisplayServer.get_name() != "headless":
				root.get_texture().get_image().save_jpg(f, 0.85)
			var sm := p.damage.mech._smoke
			print(Time.get_ticks_msec(), " ms DAMPF %.0f km/h, Ansicht %d: steam %.2f, Anteil %.2f, Dichte %.2f, gemessenes Tempo %.1f m/s, Lage %s" % [kmh, mode, p.damage.mech.steam,
				sm.amount_ratio if sm != null else -1.0, (sm.process_material as ParticleProcessMaterial).color.a if sm != null else -1.0,
				float(sm.get_meta("speed", 0.0)) if sm != null else -1.0, p.global_position.snappedf(0.1)])
	quit()


## Wagen mit festem Tempo geradeaus schieben, damit jede Ansicht dieselbe Fahrt zeigt
func _drive(p: PlayerCar, kmh: float, secs: float) -> void:
	for i in int(secs * Engine.physics_ticks_per_second):
		p.linear_velocity = Vector3(0, minf(p.linear_velocity.y, 0.0), -kmh / 3.6)
		p.angular_velocity = Vector3.ZERO
		for k in p.wheels:
			p.wheels[k]["omega"] = kmh / 3.6 / PlayerCar.WHEEL_R
		await physics_frame
