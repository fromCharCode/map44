extends SceneTree
## Fahrzeug-Studio (Entwickler): Nahaufnahmen einzelner Fahrzeuge und Fußgänger ohne Stadtaufbau, mit dem echten
## Himmel, Wetter und der Nachbearbeitung des Spiels. Startet in wenigen Sekunden statt in Minuten.
##   godot --path . --resolution 1920x1080 -s res://scripts/dev/car_studio.gd -- --cfg=<datei.json>
## Aufbau der Datei:
##   {"cars": [[datei, farbe, x, z, drehung°, "ai"|"player"|"taxi"|"parked"|"ped"|"figur"|"tram"|"dienst"|"scene"], …],
##    "taxi" ist der vollständige Spielerwagen (Scheinwerferkegel, Cockpit), "ped" eine eingekleidete Figur
##    (datei = "f"|"m"|"k"|"a", farbe = Animation, siebter Wert = Zeitpunkt darin), "tram" ein Bahnmodell aus props, "dienst" ein Einsatzfahrzeug
##    (datei = ServiceCar.Service als Text "1".."3"), "figur" ein bestimmter Fußgänger (datei = Modellname oder voller Pfad einer GLB,
##    farbe = Animation, siebter Wert = Zeitpunkt; gleiche Einkleidung für alle, damit sich zwei Fassungen vergleichen lassen), "parked" eine einfache Stufe (siebter Wert "mid", "hull" oder "auto"),
##    "shots": [{"out": "/pfad/bild.png", "p": [x, y, z], "t": [x, y, z], "fov": 40, "time": 13.5, "weather": 0,
##               "lights": 0|1, "brake": 0|1, "ind": 0|1, "frames": 40, "cockpit": 0|1,
##               "env": {"ssr_enabled": false, …}, "mat": {"road_gain": 0.0, …}, "sun": {…}, "body": {…}, "sky": 0|1, "window": 0.08}, …]}
##    "env" setzt Eigenschaften der Umgebung, "sun" der Sonne, "mat" Werte an allen Shadern der Wagen (Ursachensuche: Was trägt eine Fläche bei?).
##    "body": {"shade": 0|1, "lod_bias": 20} schaltet zwischen Karosserie und Schattenkörper als Schattenwerfer um, "sky": 0 nimmt
##    den selbst gerechneten Himmel aus den Scheiben, "window" ist die Rauheit der Fenster in der Kulisse.
##    "wx": [Nässe, Wolkendecke, Wolkendunkel, Sonne, Umgebungslicht, Dunst, Trübung] ersetzt das Wetter dieser Aufnahme (EnvManager.WEATHER),
##    etwa für einen bedeckten Tag ohne Regen.
##    "walks": 0 nimmt die hellen Gehwege weg. Mit ihnen belichtet das Studio wie das Spiel, auf reinem Asphalt rund dreimal heller.
##    "occl": 0 schaltet an Lack, Glas und Fenstern ab, dass Godot Spiegelungen in dunkler Umgebung abdunkelt.
##    "drive": [x, y, z] rückt Wagen und Kamera je Bild so weit weiter und speichert zwei aufeinanderfolgende Bilder, "glint": [x, y, z]
##    stellt die Kamera dorthin, wohin eine Fläche mit dieser Normalen bei "t" die Sonne spiegelt.
##    "cockpit": 1 setzt die Kamera auf den Augpunkt des Fahrers, "t" ist dann das Blickziel im Wagen.
## Zeit, Wetter und Licht gelten weiter, bis ein späterer Eintrag sie ändert. Kulisse: Straßenschlucht aus zwei
## Häuserzeilen (Spiegelungen, SDFGI), der Wagen steht auf Asphalt.

## Stellvertreter für main.gd: Cockpit und Anzeigen fragen dort Tageszeit und Helligkeit ab
class Stage extends Node3D:
	var env_mgr: EnvManager


var env_mgr: EnvManager
var cam: Camera3D
var cfg := {}
var holder: Node3D
var made: Array = []             # [Art, Rückgabe von CarModel]
var window := StandardMaterial3D.new()
var walks: Array[MeshInstance3D] = []
var _second := false
var si := 0
var wait := 0
var state := 0
var st := {"time": 13.5, "weather": 0, "lights": 0.0, "brake": 0.0, "ind": 0.0}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cfg="):
			cfg = JSON.parse_string(FileAccess.get_file_as_string(a.substr(6)))
	process_frame.connect(_frame)


func _setup() -> void:
	EnvManager.register_globals()
	env_mgr = EnvManager.new()
	root.add_child(env_mgr)
	var nz := FastNoiseLite.new()
	nz.frequency = 0.01
	env_mgr.setup(ImageTexture.create_from_image(nz.get_seamless_image(512, 512)))
	env_mgr.time_scale = 0.0
	# Im Spiel gleitet die Belichtung über Sekunden. Zwischen zwei Aufnahmen reicht die Zeit dafür nicht, jedes Bild trüge noch
	# einen Teil der vorigen Ansicht. Das Ziel der Regelung bleibt gleich, sie kommt hier nur schneller an
	env_mgr.cam_attr.auto_exposure_speed = 6.0
	cam = Camera3D.new()
	cam.near = 0.05
	cam.far = 3000.0
	root.add_child(cam)
	cam.make_current()
	CarSky.ensure(self)
	_street()
	holder = Stage.new()
	holder.set("env_mgr", env_mgr)
	root.add_child(holder)
	var people: Peds = null
	for c in cfg.get("cars", []):
		var kind := String(c[5]) if (c as Array).size() > 5 else "ai"
		var col := Color(String(c[1])) if not kind in ["ped", "figur", "taxi", "tram", "dienst"] else Color.WHITE
		var d := {}
		if kind == "player":
			d = CarModel.make(c[0], col, true)
		elif kind == "scene":
			d = {"root": (load(c[0]) as PackedScene).instantiate()}
		elif kind == "parked":
			d = {"root": Node3D.new()}
			# siebter Wert: Stufe "mid" (sonst), "hull" oder "auto" (beide, überblendet nach Entfernung); achter: Leuchten als Bitmuster
			var stage := String(c[6]) if (c as Array).size() > 6 else "mid"
			CarStages.prewarm()
			if stage == "auto":
				CarStages.set_reach(60.0, 300.0, 60.0, "auto")
			for st_ in (["mid", "hull", "shade"] if stage == "auto" else [stage, "shade"]) + ([] if stage == "hull" else ["contact"]):
				var mm := CarStages.new_multimesh({"mid": CarStages.mid_mesh(c[0]), "hull": CarStages.hull_mesh(), "shade": CarStages.shade_mesh(), "contact": CarContact.mesh()}[st_])
				RenderUtil.fill_multimesh(mm, [Transform3D.IDENTITY], Transform3D.IDENTITY, [col],
					[Color(0.37, float(c[7]) if (c as Array).size() > 7 else 0.0, CarStages.row_of(c[0]), 0.0)])
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = mm
				mi.material_override = CarContact.material("parked") if st_ == "contact" else CarStages.material(st_, "auto" if stage == "auto" else "studio")
				mi.gi_mode = GeometryInstance3D.GI_MODE_DYNAMIC
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if st_ == "shade" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				(d["root"] as Node3D).add_child(mi)
		elif kind == "taxi":
			var pc := PlayerCar.new()
			holder.add_child(pc)
			pc.setup()
			pc.freeze = true
			pc.set_physics_process(false)
			d = {"root": pc}
		elif kind in ["ped", "figur"]:
			if people == null:
				people = Peds.new()
				holder.add_child(people)
				people.setup(null)
				people.set_process(false)
			var p := people._make(c[0]) if kind == "ped" else _figure(people, c[0])
			if p.anim:
				p.anim.play(String(c[1]))
				p.anim.seek(float(c[6]) if (c as Array).size() > 6 else 0.3, true)
			d = {"root": p.node}
		elif kind == "tram":
			d = {"root": (load(Trams.PROPS + String(c[0])) as PackedScene).instantiate()}
			var tu := TramUnit.new()                     # nur wegen der Werkstoffzuordnung
			tu._fix_materials(d["root"])
			tu.free()
			CarModel.gi_receive(d["root"])
		elif kind == "dienst":
			var sc := ServiceCar.new()
			sc.service = int(c[0]) as ServiceCar.Service
			d = CarModel.make_ai(ServiceCar.model_for(int(c[0])), ServiceCar.PAINT[int(c[0])])
			sc.model_root = d["root"]
			sc.length = float(c[6]) if (c as Array).size() > 6 else 4.9
			sc._livery()
			sc.free()
		else:
			d = CarModel.make_ai(c[0], col, float(c[6]) if (c as Array).size() > 6 else -1.0)      # siebter Wert: Zufallszahl des Wagens
		if (d["root"] as Node).get_parent() == null:
			holder.add_child(d["root"])
		(d["root"] as Node3D).position = Vector3(c[2], 0.0, c[3])
		(d["root"] as Node3D).rotation.y = deg_to_rad(float(c[4]))
		made.append([kind, d])
	if cfg.has("run"):
		var scr := GDScript.new()
		scr.source_code = FileAccess.get_file_as_string(String(cfg["run"]))
		if scr.reload() == OK:
			scr.call("run", self)


## Bestimmte Figur statt einer ausgewürfelten
func _figure(people: Peds, file: String) -> Peds.Ped:
	var p := people._make("f")
	p.node.free()
	if file.is_absolute_path() and not file.begins_with("res://"):
		var doc := GLTFDocument.new()
		var gs := GLTFState.new()
		doc.append_from_file(file, gs)
		p.node = doc.generate_scene(gs) as Node3D
		people.models.append({"scene": null, "kind": "m" if file.contains("mann") else "f", "height": 1.81 if file.contains("mann") else 1.68, "cut": 3.0})
		p.mi = people.models.size() - 1
	else:
		for i in Peds.MODELS.size():
			if Peds.MODELS[i][0] == file:
				p.mi = i
		p.node = (people.models[p.mi]["scene"] as PackedScene).instantiate() as Node3D
	p.kind = people.models[p.mi]["kind"]
	people.add_child(p.node)
	CarModel.gi_receive(p.node)
	p.anim = p.node.find_child("AnimationPlayer", true, false) as AnimationPlayer
	p.anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	people._adopt(p)
	people.rng.seed = 21
	people._dress(p)
	people._set_shadow(p, true)
	return p


func _street() -> void:
	var g := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(400, 400)
	g.mesh = pm
	var gm := StandardMaterial3D.new()
	# Belag wie im Spiel (terrain.gdshader, Schicht 0, im Mittel mit 0,865 abgedunkelt). Vorher lag hier asphalt_worn und warf nur
	# 3 statt 7,5 % zurück: Der Boden füllt das Bild, die Automatik zog ihn hoch und machte die Wagen im selben Maß zu hell
	gm.albedo_texture = ImageTexture.create_from_image(Terrain.ground_image("asphalt_a", "albedo", 1024))
	gm.albedo_color = Color(0.865, 0.865, 0.865).linear_to_srgb()
	gm.roughness = 0.88
	gm.uv1_scale = Vector3.ONE * (400.0 / 2.2)
	g.material_override = gm
	root.add_child(g)
	for sd in [-1.0, 1.0]:
		var w := MeshInstance3D.new()
		var wb := BoxMesh.new()
		wb.size = Vector3(4.0, 0.24, 140.0)
		w.mesh = wb
		var wm := StandardMaterial3D.new()
		wm.albedo_texture = TexLib.texture("sidewalk", "albedo")
		wm.roughness = 0.85
		wm.uv1_triplanar = true
		wm.uv1_scale = Vector3(0.5, 0.5, 0.5)
		w.material_override = wm
		w.position = Vector3(sd * 7.0, 0.0, 0.0)
		root.add_child(w)
		walks.append(w)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	window.albedo_color = Color(0.03, 0.035, 0.04)
	window.roughness = 0.08
	for sd in [-1.0, 1.0]:
		var z := -70.0
		while z < 70.0:
			var w := rng.randf_range(12.0, 18.0)
			var h := rng.randf_range(12.0, 17.0)
			var b := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(10, h, w)
			b.mesh = bm
			var m := StandardMaterial3D.new()
			m.albedo_color = Color.from_hsv(rng.randf_range(0.06, 0.13), rng.randf_range(0.1, 0.35), rng.randf_range(0.45, 0.8))
			m.roughness = 0.9
			b.material_override = m
			b.position = Vector3(sd * (9.0 + 5.0), h * 0.5, z + w * 0.5)
			root.add_child(b)
			var wall := StaticBody3D.new()               # verdeckt den Himmel, siehe CarSky
			var cs := CollisionShape3D.new()
			cs.shape = BoxShape3D.new()
			(cs.shape as BoxShape3D).size = bm.size
			wall.add_child(cs)
			b.add_child(wall)
			var nw := int(w / 2.6)
			for i in nw:
				for f in int(h / 3.3):
					var wi := MeshInstance3D.new()
					var wm := BoxMesh.new()
					wm.size = Vector3(0.1, 1.8, 1.15)
					wi.mesh = wm
					wi.material_override = window
					wi.position = Vector3(sd * 8.99, 2.0 + 3.3 * f, z + (i + 0.5) * w / nw)
					root.add_child(wi)
			z += w


func _apply() -> void:
	env_mgr.set_time(float(st["time"]))
	env_mgr.set_weather(int(st["weather"]))
	env_mgr.snap_weather()
	var on := float(st["lights"])
	for m in made:
		if m[0] == "taxi":
			(m[1]["root"] as PlayerCar).lights_on = on > 0.5
			(m[1]["root"] as PlayerCar).braking = float(st["brake"]) > 0.5
			(m[1]["root"] as PlayerCar)._update_visuals(0.0)
		if m[0] in ["player", "ai", "dienst"]:
			CarModel.set_lights(m[1], on, float(st["brake"]), float(st["ind"]), 0.0)
			for li in (m[1] as Dictionary).get("lights", []):
				(li as GeometryInstance3D).set_instance_shader_parameter("sign_on", on)


func _body(o: Dictionary) -> void:
	for m in made:
		var root := m[1]["root"] as Node
		var sh := root.find_child("Shade", true, false) as MeshInstance3D
		var b := root.find_child("Body", true, false) as MeshInstance3D
		if sh == null or b == null:
			continue
		if o.has("shade"):
			CarModel.shade_only(root, int(o["shade"]) == 1)
		if o.has("lod_bias"):
			b.lod_bias = float(o["lod_bias"])


func _mat(vals: Dictionary) -> void:
	for m in made:
		for mi: MeshInstance3D in (m[1]["root"] as Node).find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var sm := mi.get_active_material(i) as ShaderMaterial
				for k in vals:
					if sm != null:
						sm.set_shader_parameter(k, vals[k])


## Der Schalter ist ein render_mode, also Teil des Shadertexts: Der Text wird getauscht, die Werte der Materialien bleiben.
func _occlusion(on: bool) -> void:
	const MODE := "specular_occlusion_disabled, "
	for f: String in ["car_paint", "car_glass", "car_detail"]:
		var sh := load("res://shaders/%s.gdshader" % f) as Shader
		var plain := sh.code.replace(MODE, "")
		sh.code = plain if on else plain.replace("render_mode ", "render_mode " + MODE)
	window.disable_specular_occlusion = not on


func _frame() -> void:
	# Liegt das Fenster verdeckt, zeichnet macOS es nicht neu, und mehrere Aufnahmen hintereinander sind bitgleich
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
	if state == 1:
		var dirty := si == 0
		for k in st:
			if s.has(k) and st[k] != s[k]:
				st[k] = s[k]
				dirty = true
		if dirty:
			_apply()
		if s.has("wx"):
			env_mgr._wx = (s["wx"] as Array).duplicate()
			env_mgr._wet = float(s["wx"][0])
			env_mgr.set_time(float(st["time"]))
			dirty = true
		for k in s.get("env", {}):
			env_mgr.env.set(k, s["env"][k])
			dirty = true
		for k in s.get("sun", {}):
			env_mgr.sun.set(k, s["sun"][k])
		if s.has("mat"):
			_mat(s["mat"])
		if s.has("body"):
			_body(s["body"])
		if s.has("window"):
			window.roughness = float(s["window"])
			dirty = true
		if s.has("walks"):
			for w in walks:
				w.visible = int(s["walks"]) == 1
			dirty = true
		if s.has("occl"):
			_occlusion(int(s["occl"]) == 1)
			dirty = true
		if s.has("sky") and CarSky._node != null:
			CarSky._node.set_physics_process(int(s["sky"]) == 1)
			CarSky._node._off = int(s["sky"]) == 0
			dirty = true
		cam.fov = float(s.get("fov", 40.0))
		var tgt := Vector3(s["t"][0], s["t"][1], s["t"][2])
		var inside := int(s.get("cockpit", 0)) == 1
		for m in made:
			if m[0] == "taxi":
				var pc := m[1]["root"] as PlayerCar
				pc.cockpit.set_active(inside)
				if inside:
					cam.global_position = pc.global_transform * pc.cockpit.eye
					cam.look_at(pc.global_transform * tgt)
		if not inside:
			cam.position = Vector3(s["p"][0], s["p"][1], s["p"][2])
			if s.has("glint"):
				# dort stehen, wohin eine Fläche mit dieser Normalen die Sonne spiegelt; "p" zählt nur als Abstand zu "t"
				var gn := Vector3(s["glint"][0], s["glint"][1], s["glint"][2]).normalized()
				cam.position = tgt + env_mgr._sun_dir.reflect(gn) * cam.position.distance_to(tgt)
			cam.look_at(tgt)
		wait = int(s.get("frames", 40)) + (60 if dirty else 0)
		state = 2
		return
	wait -= 1
	if s.has("drive"):
		# Fahrt: alle Wagen und die Kamera rücken je Bild um dieselbe Strecke weiter
		var step := Vector3(s["drive"][0], s["drive"][1], s["drive"][2])
		if wait <= 24:
			holder.position += step
			cam.position += step
	if wait <= 0:
		var img := root.get_texture().get_image()
		if s.has("drive") and not _second:
			_second = true                      # gleich noch das nächste Bild, Dateiname mit _2
			img.save_jpg(String(s["out"]), 0.95)
			return
		if _second:
			_second = false
			img.save_jpg(String(s["out"]).replace(".jpg", "_2.jpg"), 0.95)
			holder.position = Vector3.ZERO
			print("Bildpaar ", s["out"])
			si += 1
			state = 1
			return
		if String(s["out"]).ends_with(".jpg"):
			img.save_jpg(String(s["out"]), 0.9)
		else:
			img.save_png(String(s["out"]))
		print("Bild ", s["out"])
		si += 1
		state = 1
