extends SceneTree
## Crash-Prüfstand (Entwickler): fährt den echten Spielerwagen mit festem Tempo gegen Wand, Mast oder ein zweites Auto,
## ohne Stadt. Jeder Fall beginnt aus derselben Lage, dadurch sind Bilder und Messwerte zweier Stände vergleichbar.
##   godot --path . --resolution 1920x1080 -s res://scripts/dev/crash_studio.gd -- --cfg=<datei.json>
## Aufbau der Datei:
##   {"out": "/ordner", "prefix": "vorher", "cases": [["front", 50], ["mast", 50, ["schraeg", "nah"]], …],
##    "time": 13.5, "weather": 0, "lights": 0, "keep": 0|1, "film": 0|1}
## "shaders": 1 zeichnet vorher jede Schadensfassung einmal (shader_draw.gd). Stürzt Godot dabei ab, lehnt Metal einen Shader ab
## "walks": 0 nimmt die hellen Gehwege weg, "expo_speed" ist das Tempo der Belichtungsautomatik (Spiel 0,8, hier 6)
## Fälle: siehe CASES. "keep": 1 repariert zwischen den Fällen nicht (Schäden summieren sich), "film": 1 schreibt während
## des Aufpralls jedes dritte Bild. Ein vierter Eintrag je Fall löst danach Folgen aus, etwa {"name": "brand", "fire": 0.8,
## "again": 0.1 trifft Bus oder Bahn so viele Sekunden später 2,5 m daneben ein zweites Mal,
## "burnt": 0.5, "blast": 1, "tyre": "FR", "lose": "FL", "steam": 1, "repair": 1, "after": 4.0}, "keep" behält den Schaden des vorigen Falls. Je Fall eine Zeile „MESS“ mit Tempo, Restgeschwindigkeit, Schaden und Zeiten.

const CASES := {
	# hindernis, Seitenversatz (m), Gierwinkel (Grad), Fahrtrichtung im Wagen, Ansichten
	"heil": ["nichts", 0.0, 0.0, Vector3(0, 0, -1), "vorn"],             # unbeschädigt, nur Bilder
	"front": ["wand", 0.0, 0.0, Vector3(0, 0, -1), "vorn"],
	"versetzt": ["wand", 1.10, 0.0, Vector3(0, 0, -1), "vorn"],
	"mast": ["mast", 0.0, 0.0, Vector3(0, 0, -1), "vorn"],
	"mast_aussen": ["mast", 0.55, 0.0, Vector3(0, 0, -1), "vorn"],
	"seite": ["mast", 0.0, 90.0, Vector3(1, 0, 0), "rechts"],
	"heck": ["wand", 0.0, 180.0, Vector3(0, 0, 1), "hinten"],
	"streifen": ["flucht", 0.0, -14.0, Vector3(0, 0, -1), "streifen"],
	"auto_heck": ["auto_heck", 0.25, 0.0, Vector3(0, 0, -1), "vorn"],
	"auto_seite": ["auto_seite", 0.0, 0.0, Vector3(0, 0, -1), "vorn"],
	"bus_heck": ["bus_heck", 0.3, 0.0, Vector3(0, 0, -1), "gegner"],
	"bus_kopf": ["bus_kopf", 0.5, 0.0, Vector3(0, 0, -1), "gegner"],
	"bus_seite": ["bus_seite", 0.0, 0.0, Vector3(0, 0, -1), "gegner"],
	"bahn_seite": ["bahn_seite", 0.0, 0.0, Vector3(0, 0, -1), "gegner"],
	"bahn_kopf": ["bahn_kopf", 0.3, 0.0, Vector3(0, 0, -1), "gegner"],
}
# Ansichten in Wagenkoordinaten: Ort, Blickziel, Brennweite. x wird bei Treffern links gespiegelt
const VIEWS := {
	"vorn": {
		"schraeg": [Vector3(3.3, 1.60, -4.7), Vector3(0.0, 0.62, -1.1), 38.0],
		"nah": [Vector3(1.25, 1.35, -3.9), Vector3(0.15, 0.70, -1.9), 44.0],
		"seite": [Vector3(5.6, 1.10, -1.1), Vector3(0.0, 0.70, -0.9), 38.0],
		"oben": [Vector3(0.9, 3.60, -3.6), Vector3(0.0, 0.60, -1.3), 40.0],
		"haube": [Vector3(1.15, 1.80, -2.75), Vector3(0.0, 0.82, -1.25), 42.0],
		"feuer": [Vector3(3.6, 1.25, -4.6), Vector3(0.0, 1.35, -1.2), 46.0],
		"saeule": [Vector3(-6.0, 1.50, -7.5), Vector3(0.2, 3.10, -1.0), 56.0],       # von der Häuserseite aus, die Rauchsäule steht vor dem Himmel
	},
	# Fernprobe die Straße entlang, dazu zwei Bilder mit 0,3 m Versatz gegen Flimmern und springende Muster
	"fern": {
		"200m": [Vector3(5.0, 1.75, -196.0), Vector3(0.0, 1.0, 0.0), 40.0],
		"60m": [Vector3(5.0, 1.75, -60.0), Vector3(0.0, 1.0, 0.0), 40.0],
		"links": [Vector3(3.1, 1.60, -5.2), Vector3(0.0, 0.62, -1.1), 40.0],
		"rechts": [Vector3(3.4, 1.60, -5.2), Vector3(0.0, 0.62, -1.1), 40.0],
	},
	# von der Seite in den Spalt zwischen zwei Wagen, davor stünde die Kamera im Gegner
	"kontakt": {
		"nah": [Vector3(2.35, 1.20, -3.15), Vector3(0.35, 0.66, -1.95), 46.0],
	},
	"hinten": {
		"schraeg": [Vector3(3.3, 1.60, 5.0), Vector3(0.0, 0.62, 1.3), 38.0],
		"nah": [Vector3(1.25, 1.35, 4.2), Vector3(0.15, 0.70, 2.2), 44.0],
		"seite": [Vector3(5.6, 1.10, 1.3), Vector3(0.0, 0.70, 1.1), 38.0],
		"oben": [Vector3(0.9, 3.60, 4.0), Vector3(0.0, 0.60, 1.6), 40.0],
	},
	"rechts": {
		"schraeg": [Vector3(4.6, 1.60, -3.4), Vector3(0.2, 0.65, 0.1), 38.0],
		"nah": [Vector3(3.0, 1.30, 0.9), Vector3(0.7, 0.75, 0.0), 44.0],
		"seite": [Vector3(6.0, 1.10, 0.1), Vector3(0.0, 0.70, 0.1), 38.0],
		"oben": [Vector3(3.0, 3.60, 0.2), Vector3(0.0, 0.70, 0.1), 44.0],
	},
	# Blick auf den Gegner; das eigene Auto wird dafür ausgeblendet
	"gegner": {
		"schraeg": [Vector3(3.6, 1.90, 3.4), Vector3(0.0, 1.00, -2.4), 42.0],
		"nah": [Vector3(1.5, 1.50, 0.6), Vector3(0.1, 0.90, -2.4), 44.0],
	},
	"streifen": {
		"schraeg": [Vector3(4.4, 1.50, -4.2), Vector3(0.3, 0.60, -0.4), 38.0],
		"nah": [Vector3(2.6, 1.05, -1.9), Vector3(0.8, 0.65, -1.0), 44.0],
		"seite": [Vector3(6.4, 1.10, 0.1), Vector3(0.0, 0.70, 0.1), 40.0],
		"oben": [Vector3(3.0, 3.60, -0.6), Vector3(0.0, 0.70, -0.3), 44.0],
	},
}
const MAST_R := 0.095


## Stellvertreter für main.gd: Cockpit und Anzeigen fragen dort Tageszeit und Helligkeit ab
class Stage extends Node3D:
	var env_mgr: EnvManager


## Stellvertreter für ParkedCars: macht aus dem stehenden Zweitwagen beim Treffer einen Physikkörper
class Other extends RefCounted:
	var body: StaticBody3D
	var model: Node3D
	var made := {}
	var wreck: RigidBody3D
	var file := "kompakt_modern.glb"
	var size := Vector3(1.78, 1.45, 4.2)

	func knock(_shape_node: Node, dv: Vector3, w_y: float) -> void:
		if wreck != null:
			wreck.linear_velocity += dv
			return
		wreck = RigidBody3D.new()
		wreck.mass = 1250.0
		wreck.collision_layer = 4
		wreck.collision_mask = 1 | 2 | 4
		wreck.angular_damp = 1.6
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(1.78, 1.05, 4.5)
		cs.shape = bs
		cs.position = Vector3(0, 0.88, 0)
		wreck.add_child(cs)
		body.get_parent().add_child(wreck)
		wreck.global_transform = body.global_transform
		model.reparent(wreck, true)
		wreck.linear_velocity = dv
		wreck.angular_velocity = Vector3(0, w_y, 0)
		body.collision_layer = 0
		# neues Schadensmodell: derselbe Tausch wie bei geparkten Autos (fehlt im alten Stand)
		if ResourceLoader.exists("res://scripts/damage_wreck.gd") and "cost" in CarDamage.new():
			var neu := load("res://scripts/damage_wreck.gd") as GDScript
			neu.call("take", wreck, made, file, size, 0.0)


var cfg := {}
var env_mgr: EnvManager
var cam: Camera3D
var holder: Node3D
var car: PlayerCar
var obst: Node3D                # Hindernis des laufenden Falls
var big: CollisionObject3D      # Bus oder Bahn des laufenden Falls
var big_dmg: CarDamage
var traffic: Traffic            # nur für den Bus, der Verkehr selbst ist aus
var ci := -1
var phase := 0                  # 0 Aufbau, 1 Fahrt, 2 Bilder, 3 Bild abwarten
var t := 0.0
var shots: Array = []
var wait := 0
var v0 := Vector3.ZERO
var t_hit := -1.0
var film_n := 0
var worst := 0.0                # längstes Bild seit dem Aufprall (ms)
var worst_phys := 0.0
var worst_proc := 0.0
var last_pipes: Array = [0, 0, 0, 0, 0, 0]
var frame_us := 0               # Beginn des laufenden Bildes
var work := PackedFloat32Array()        # Arbeit des Hauptfadens je Bild samt Übergabe an die Grafikkarte, ohne das Warten auf das nächste (ms)
var work_hit := -1              # Eintrag beim Aufprall
var work_net := -1              # Eintrag, in dem das feinere Netz eingesetzt wurde
var nets := 0
var again := false
var last_us := 0
var n_shapes := 0              # Kollisionsformen des heilen Wagens


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cfg="):
			cfg = JSON.parse_string(FileAccess.get_file_as_string(a.substr(6)))
	if int(cfg.get("shaders", 0)) == 1:
		var probe := (load("res://scripts/dev/shader_draw.gd") as GDScript).new() as Node
		probe.set("picture", "%s/%s_shader.jpg" % [cfg["out"], cfg["prefix"]])
		root.add_child.call_deferred(probe)
		await Signal(probe, "finished")
		probe.queue_free()
		await process_frame
	process_frame.connect(_frame)


func _setup() -> void:
	if int(cfg.get("shaders", 0)) == 0:                # die Shaderprobe hat sie schon angelegt
		EnvManager.register_globals()
	env_mgr = EnvManager.new()
	root.add_child(env_mgr)
	var nz := FastNoiseLite.new()
	nz.frequency = 0.01
	env_mgr.setup(ImageTexture.create_from_image(nz.get_seamless_image(512, 512)))
	env_mgr.time_scale = 0.0
	# Zwischen zwei Aufnahmen liegen nur 22 Bilder. Mit dem Tempo des Spiels (0,8) hinge die Helligkeit noch an der vorigen
	# Ansicht. Schneller geregelt kommt dieselbe Belichtung heraus, nur ohne Nachlauf
	env_mgr.cam_attr.auto_exposure_speed = float(cfg.get("expo_speed", 6.0))
	env_mgr.set_time(float(cfg.get("time", 13.5)))
	env_mgr.set_weather(int(cfg.get("weather", 0)))
	env_mgr.snap_weather()
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	RenderingServer.frame_post_draw.connect(func() -> void: work.append((Time.get_ticks_usec() - frame_us) / 1000.0))
	cam = Camera3D.new()
	cam.near = 0.05
	cam.far = 3000.0
	root.add_child(cam)
	cam.make_current()
	cam.position = Vector3(6, 2, 6)
	holder = Stage.new()
	holder.set("env_mgr", env_mgr)
	root.add_child(holder)
	_ground()
	car = PlayerCar.new()
	holder.add_child(car)
	car.setup()
	car.override_input = true
	n_shapes = car.get_shape_owners().size()
	# im Spiel lädt CarDamage.Warmup die Autos der Umgebung vor, hier stehen sie erst kurz vor dem Aufprall da
	DamageLook.model_set("kompakt_modern.glb")
	for c in cfg.get("cases", []):
		if (c as Array).size() > 3 and (c[3] as Dictionary).has("other"):
			DamageLook.model_set(String(c[3]["other"]))
	car.lights_on = int(cfg.get("lights", 0)) == 1


func _ground() -> void:
	var g := StaticBody3D.new()
	g.collision_layer = 1
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(400, 1, 400)
	cs.shape = bs
	cs.position.y = -0.5
	g.add_child(cs)
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(400, 400)
	mi.mesh = pm
	var gm := StandardMaterial3D.new()
	# Belag wie im Spiel (terrain.gdshader, Schicht 0, im Mittel mit 0,865 abgedunkelt). Vorher lag hier asphalt_worn mit nur 0,029
	# statt 0,071 Rückstrahlung: Die Belichtungsautomatik regelte den dunklen Boden hoch und machte den Wagen gleich mit zu hell
	gm.albedo_texture = ImageTexture.create_from_image(Terrain.ground_image("asphalt_a", "albedo", 1024))
	gm.albedo_color = Color(0.865, 0.865, 0.865).linear_to_srgb()
	gm.roughness = 0.88
	gm.uv1_scale = Vector3.ONE * (400.0 / 2.2)               # Kachel 2,2 m wie in Terrain.LAYERS
	mi.material_override = gm
	g.add_child(mi)
	root.add_child(g)
	# Helle Gehwege: Auf reinem Asphalt regelt die Belichtungsautomatik höher als in der Stadt, Lack wirkt dann stumpf und zu
	# hell. Material und Höhe wie in car_studio.gd, damit beide Studios vergleichbar sind. Nur Optik, ohne Kollision
	if int(cfg.get("walks", 1)) == 1:
		for sd in [-1.0, 1.0]:
			var k := MeshInstance3D.new()
			var km := BoxMesh.new()
			km.size = Vector3(8.0, 0.24, 140.0)
			k.mesh = km
			var wm := StandardMaterial3D.new()
			wm.albedo_texture = TexLib.texture("sidewalk", "albedo")
			wm.roughness = 0.85
			wm.uv1_triplanar = true
			wm.uv1_scale = Vector3(0.5, 0.5, 0.5)
			k.material_override = wm
			k.position = Vector3(sd * 14.0, 0.0, 0.0)
			root.add_child(k)
	# ruhige Häuserzeile als Hintergrund, damit Lack und Glas etwas zu spiegeln haben
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	for sd in [-1.0, 1.0]:
		var z := -80.0
		while z < 80.0:
			var w := rng.randf_range(12.0, 18.0)
			var h := rng.randf_range(12.0, 17.0)
			var b := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(10, h, w)
			b.mesh = bm
			var m := StandardMaterial3D.new()
			m.albedo_color = Color.from_hsv(rng.randf_range(0.06, 0.13), rng.randf_range(0.1, 0.35), rng.randf_range(0.45, 0.7))
			m.roughness = 0.9
			b.material_override = m
			b.position = Vector3(sd * 23.0, h * 0.5, z + w * 0.5)
			root.add_child(b)
			z += w


func _solid(shape: Shape3D, mesh: Mesh, p: Vector3, col: Color) -> StaticBody3D:
	var s := StaticBody3D.new()
	s.collision_layer = 1
	var cs := CollisionShape3D.new()
	cs.shape = shape
	s.add_child(cs)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = 0.85
	mi.material_override = m
	s.add_child(mi)
	s.position = p
	return s


func _box(size: Vector3, p: Vector3, col: Color) -> StaticBody3D:
	var bs := BoxShape3D.new()
	bs.size = size
	var bm := BoxMesh.new()
	bm.size = size
	return _solid(bs, bm, p, col)


func _obstacle(kind: String, off: float) -> Node3D:
	## Die getroffene Fläche liegt bei z = 0, der Wagen kommt aus +z
	match kind:
		"nichts":
			return Node3D.new()
		"wand":
			# bei Versatz beginnt die Wand erst neben der Wagenmitte: knapp 40 % Überdeckung
			return _box(Vector3(7.0, 2.6, 0.7), Vector3(0.0 if off == 0.0 else 3.5 + off - 0.95, 1.3, -0.35), Color(0.46, 0.45, 0.43))
		"mast":
			var c := CylinderShape3D.new()
			c.radius = MAST_R
			c.height = 6.0
			var m := CylinderMesh.new()
			m.top_radius = MAST_R
			m.bottom_radius = MAST_R
			m.height = 6.0
			return _solid(c, m, Vector3(off, 3.0, -MAST_R), Color(0.30, 0.31, 0.32))
		"flucht":
			return _box(Vector3(0.6, 1.1, 30.0), Vector3(1.75, 0.55, -13.0), Color(0.46, 0.45, 0.43))
	if kind.begins_with("bus") or kind.begins_with("bahn"):
		return _large(kind, off)
	var o := Other.new()
	var c: Array = cfg["cases"][ci]
	if c.size() > 3 and (c[3] as Dictionary).has("other"):
		o.file = c[3]["other"]
	var d := CarModel.make_ai(o.file, Color("8a1f1c"))
	o.model = d["root"]
	if o.file != "kompakt_modern.glb":
		var bb := (o.model.find_child("Body", true, false) as MeshInstance3D).get_aabb()
		o.size = Vector3(bb.size.x - 0.34, bb.end.y - 0.02, bb.size.z - 0.12)
	o.made = d
	var b := StaticBody3D.new()
	b.collision_layer = 4
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(o.size.x, o.size.y - 0.40, o.size.z)
	cs.shape = bs
	cs.position = Vector3(0, 0.35 + bs.size.y * 0.5, 0)
	b.add_child(cs)
	b.add_child(o.model)
	b.set_meta("parked_owner", o)
	o.body = b
	b.position = Vector3(off, 0, -o.size.z * 0.5) if kind == "auto_heck" else Vector3(0.3, 0, -o.size.x * 0.5)
	b.rotation.y = 0.0 if kind == "auto_heck" else PI * 0.5
	var n := Node3D.new()
	n.add_child(b)
	return n


class Ground extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


## Stehender Linienbus aus dem Verkehr. Nur mit ihm stimmen Masse, Steifigkeit und Stoßrichtung mit dem Spiel überein
func _bus(kind: String, off: float) -> BusCar:
	if traffic == null:
		var ground := Ground.new()
		root.add_child(ground)
		traffic = Traffic.new()
		traffic.enabled = false
		root.add_child(traffic)
		traffic.terrain = ground
		traffic.player = ground
		traffic.ignore_player = true
		traffic.add_graph({"nodes": [{"id": 0, "pos": [0.0, 0.0, 150.0]}, {"id": 1, "pos": [0.0, 0.0, -150.0]}],
			"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 300.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
			"pts": [[0.0, 150.0, 0.0], [0.0, 0.0, 0.0], [0.0, -150.0, 0.0]]}]})
	var bus := BusCar.new()
	traffic.add_child(bus)
	bus.is_bus = true
	bus.setup(traffic, "bus_solo.glb", Color(0.885, 0.66, 0.08), 0, 1, 120.0)
	bus.set_physics_process(false)
	bus.sync_to_physics = false
	bus.speed = 0.0
	if kind.ends_with("seite"):
		bus.pos = Vector3(1.5, 0, -bus._box_size.x * 0.5)
		bus.heading = PI * 0.5
	else:
		bus.pos = Vector3(off, 0, -(bus.front_ext if kind.ends_with("kopf") else bus.rear_ext))
		bus.heading = PI if kind.ends_with("kopf") else 0.0
	bus.global_transform = Transform3D(Basis(Vector3.UP, bus.heading), bus.pos)
	_arm(bus)
	return bus


## Das Umsetzen wertet die Physik als Fahrt des Busses: Er träfe den Wagen schon auf dem Weg an seinen Platz
func _arm(bus: BusCar) -> void:
	var lay := bus.collision_layer
	var mask := bus.collision_mask
	bus.collision_layer = 0
	bus.collision_mask = 0
	for i in 4:
		await physics_frame
	if is_instance_valid(bus):
		bus.collision_layer = lay
		bus.collision_mask = mask


## Bus oder Bahnabschnitt als unbewegliches Hindernis mit eigenem Schaden, so wie im Spiel
func _large(kind: String, off: float) -> Node3D:
	if kind.begins_with("bus"):
		big = _bus(kind, off)
		return big
	var n := Node3D.new()
	var r := (load("res://assets/models/props/tram_sections.glb") as PackedScene).instantiate() as Node3D
	var m := r.find_child("Section_0", true, false) as Node3D
	r.remove_child(m)
	m.owner = null
	m.position = Vector3.ZERO
	r.free()
	var u := TramUnit.new()
	u._fix_materials(m)
	u.free()
	var b := AnimatableBody3D.new()
	var bb := (m.get_node("Body_0") as MeshInstance3D).get_aabb()
	var s := Vector3(2.5, 3.2, bb.size.z - 0.15)
	b.collision_layer = 4
	b.collision_mask = 0
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = s
	cs.shape = bs
	cs.position = Vector3(0, 0.35 + s.y * 0.5, 0)
	b.add_child(cs)
	b.add_child(m)
	n.add_child(b)
	if kind.ends_with("seite"):
		b.position = Vector3(1.5, 0, -s.x * 0.5)
		b.rotation.y = PI * 0.5
	else:
		b.position = Vector3(off, 0, -s.z * 0.5)
		b.rotation.y = PI if kind.ends_with("kopf") else 0.0
	big = b
	return n


## Ansicht eines Falls, oder mit Schrägstrich aus einer anderen Gruppe: „vorn/schraeg“
func _view(group: String, view: String) -> Array:
	return VIEWS[view.get_slice("/", 0)][view.get_slice("/", 1)] if view.contains("/") else VIEWS[group][view]


func _start_case() -> void:
	ci += 1
	var cases: Array = cfg.get("cases", [])
	if ci >= cases.size():
		quit()
		return
	big = null
	big_dmg = null
	car.visible = true
	_light(cases[ci][3] if (cases[ci] as Array).size() > 3 else {})
	if obst != null:
		obst.queue_free()
		obst = null
	var c: Array = cases[ci]
	var d: Array = CASES[String(c[0])]
	var v := float(c[1]) / 3.6
	if int(cfg.get("keep", 0)) == 0 and not (c.size() > 3 and (c[3] as Dictionary).has("keep")):
		car.repair()
		DamageDebris.clear()
	obst = _obstacle(d[0], float(d[1]))
	if obst.get_parent() == null:
		holder.add_child(obst)
	var yaw := deg_to_rad(float(d[2]))
	var b := Basis(Vector3.UP, yaw)
	var dir := b * (d[3] as Vector3)
	# Abstand von der Wagenmitte bis zur vorauslaufenden Seite plus ein kurzer Anlauf, damit die Federung ruhig steht
	var reach := 2.42 if absf((d[3] as Vector3).z) > 0.5 and (d[3] as Vector3).z < 0.0 else (2.66 if (d[3] as Vector3).z > 0.5 else 0.98)
	var p := -dir * (reach + maxf(v * 0.25, 0.4))
	if String(d[0]) == "flucht":
		p = -dir * (v * 0.25) + Vector3(-0.35, 0, 3.0)
	car.linear_velocity = dir * v
	car.angular_velocity = Vector3.ZERO
	car.global_transform = Transform3D(b, Vector3(p.x, 0.0, p.z))
	car.reset_physics_interpolation()
	for k in car.wheels:
		car.wheels[k]["omega"] = v / PlayerCar.WHEEL_R * (1.0 if (d[3] as Vector3).z < -0.5 else (-1.0 if (d[3] as Vector3).z > 0.5 else 0.0))
	car.gear = 1 if (d[3] as Vector3).z < 0.5 else 0
	car.in_throttle = 0.0
	car.in_brake = 0.0
	car.in_steer = 0.0
	car.impact_events.clear()
	v0 = car.linear_velocity
	t = 0.0
	t_hit = -1.0
	worst = 0.0
	worst_phys = 0.0
	worst_proc = 0.0
	film_n = 0
	work.clear()
	work_hit = -1
	work_net = -1
	nets = 0
	again = false
	phase = 1
	var ctr := Vector3(0, 0.7, 0.4)
	cam.fov = 45.0
	cam.position = Vector3(5.5, 1.7, 2.8)
	cam.look_at(ctr)
	if String(d[0]) == "nichts":
		car.linear_velocity = Vector3.ZERO
		for k in car.wheels:
			car.wheels[k]["omega"] = 0.0
		shots.clear()
		for w in (c[2] if c.size() > 2 else ["schraeg", "nah"]):
			shots.append([w, _view(String(d[4]), w)])
		_after(c[3] if c.size() > 3 else {"after": 0.6})


## Schadensmodell von Bus oder Bahn im laufenden Fall
func _foe() -> CarDamage:
	if big == null:
		return null
	if big is AICar:
		return (big as AICar).damage
	return big.get_meta("schaden") if big.has_meta("schaden") else null


## Zweiter Treffer an derselben Seite, 2,5 m neben dem ersten
func _beside(d: CarDamage, v: float) -> void:
	if d._fine.spots.is_empty():
		return
	var spot: Dictionary = d._fine.spots[0]
	var sd: Array = DamageField.SIDES[spot["side"]]
	var h: Dictionary = spot["hull"]
	var p := Vector3(0.0, 0.65, 0.0)
	p[sd[2]] = clampf(spot["at"][sd[2]] + 2.5, h["u0"] + 1.2, h["u1"] - 1.2)
	p[sd[0]] = DamageField.hull_at(h, p[sd[2]], 0.65)
	var dir := Vector3.ZERO
	dir[sd[0]] = float(sd[1])
	d.strike(p, dir, v, 1100.0)


## Zähler für die Suche nach langen Bildern: übersetzte Pipelines (Netz, Oberfläche, Zeichnen, Spezialisierung), Grafikspeicher
func _pipes() -> Array:
	var rs := RenderingServer
	return [rs.get_rendering_info(rs.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH), rs.get_rendering_info(rs.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE),
		rs.get_rendering_info(rs.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW), rs.get_rendering_info(rs.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION),
		rs.get_rendering_info(rs.RENDERING_INFO_TEXTURE_MEM_USED), rs.get_rendering_info(rs.RENDERING_INFO_BUFFER_MEM_USED)]


## Tageszeit, Wetter und (nur zum Vergleich) andere Grenzen der Schattenkaskaden für einen Fall
func _light(o: Dictionary) -> void:
	if o.has("time"):
		env_mgr.set_time(float(o["time"]))
	if o.has("weather"):
		env_mgr.set_weather(int(o["weather"]))
		env_mgr.snap_weather()
	if o.has("split"):
		env_mgr.sun.directional_shadow_split_1 = o["split"][0]
		env_mgr.sun.directional_shadow_split_2 = o["split"][1]
		env_mgr.sun.directional_shadow_split_3 = o["split"][2]


func _run_case(delta: float) -> void:
	var c: Array = cfg["cases"][ci]
	t += delta
	var now := Time.get_ticks_usec()
	var ms := (now - last_us) / 1000.0
	if t_hit < 0.0 and not car.impact_events.is_empty():
		t_hit = t
		work_hit = maxi(work.size() - 1, 0)
	var foe := _foe()
	if foe != null:
		if foe.look.refined != nets:
			nets = foe.look.refined
			work_net = work.size() - 1
		if c.size() > 3 and (c[3] as Dictionary).has("again") and t_hit >= 0.0 and not again and t - t_hit >= float(c[3]["again"]):
			again = true
			_beside(foe, float(c[1]) / 3.6)
	var pipes := _pipes()
	if ms > 60.0 and t > 0.1:
		print("LANG %s: %.0f ms, %.2f s nach dem Treffer, neue Pipelines %s, Texturen %+.1f MB, Netze %+.1f MB" % [c[0], ms, t - t_hit if t_hit >= 0.0 else -1.0,
			str(range(4).map(func(i: int) -> int: return pipes[i] - last_pipes[i])), (pipes[4] - last_pipes[4]) / 1048576.0, (pipes[5] - last_pipes[5]) / 1048576.0])
	last_pipes = pipes
	if t_hit >= 0.0:
		worst = maxf(worst, ms)
		worst_phys = maxf(worst_phys, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
		worst_proc = maxf(worst_proc, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)
		if int(cfg.get("film", 0)) == 1 and t - t_hit < 1.2:
			film_n += 1
			if film_n % 3 == 1:
				_save("%s/%s_%s%d_film%02d.jpg" % [cfg["out"], cfg["prefix"], c[0], int(c[1]), film_n / 3])
	var glide := 1.4 if String(c[0]) == "streifen" else 0.35
	if t_hit >= 0.0 and t - t_hit > glide:
		car.in_brake = 0.7
		car.in_handbrake = true
	if t > 6.0 or (t_hit >= 0.0 and t - t_hit > glide + 0.8 and car.linear_velocity.length() < 0.25):
		var dm := car.damage
		print("MESS %s %d km/h: Aufprall nach %.2f s, danach %.1f km/h, Lage %s, Schaden vorn %.2f hinten %.2f links %.2f rechts %.2f gesamt %.2f, längstes Bild %.1f ms, Physik %.2f ms, Prozess %.2f ms" % [
			c[0], int(c[1]), t_hit, car.linear_velocity.length() * 3.6, str(car.global_position.snapped(Vector3.ONE * 0.01)), dm.front, dm.rear, dm.left, dm.right, dm.total, worst, worst_phys, worst_proc])
		if "cost" in dm:                                     # erst das neue Modell misst seine Teilschritte
			var txt := PackedStringArray()
			for k in dm.cost:
				txt.append("%s %.2f" % [k, dm.cost[k]])
			print("ZEIT %s %d km/h Eichung %.2f, Hauptthread (ms): %s, Arbeitsthread %.1f, Tiefe %.2f m" % [c[0], int(c[1]), _gauge(), ", ".join(txt), dm.last_ms, dm.last_depth])
			dm.cost.clear()
			if int(cfg.get("dump", 0)) == 1:
				_dump(dm, "%s/%s_%s%d" % [cfg["out"], cfg["prefix"], c[0], int(c[1])])
		car.in_brake = 0.0
		var set_n := String(CASES[String(c[0])][4])
		var want: Array = c[2] if c.size() > 2 else ["schraeg", "nah", "seite"]
		shots.clear()
		for w in want:
			shots.append([w, _view(set_n, w)])
		if String(CASES[String(c[0])][4]) == "gegner":
			if big is AICar:
				big_dmg = (big as AICar).damage
			elif big != null and big.has_meta("schaden"):
				big_dmg = big.get_meta("schaden")
		elif not String(CASES[String(c[0])][0]).begins_with("auto"):
			obst.visible = false
		var other := big_dmg
		for w in holder.find_children("*", "RigidBody3D", true, false):
			if w is DamageWreck:
				other = (w as DamageWreck).damage
		if other != null:
			print("GEGNER %s: Tiefe %.2f m, Arbeitsthread %.1f ms, vorn %.2f hinten %.2f links %.2f rechts %.2f, Gitter %s, lose %d, Scheiben %d" % [
				c[0], other.last_depth, other.last_ms, other.front, other.rear, other.left, other.right, str(other.field.res), other.hinges.state.values().filter(func(h: Dictionary) -> bool: return int(h["s"]) > 0).size(), other.glass_level])
			print("GEGNER Scheiben: %d zerfallen, Front %.2f, Leuchten %s" % [Array(other._pane).slice(1, 8).filter(func(q: Vector4) -> bool: return q.w >= 1.0).size(), other._pane[0].w, str(other.lamp)])
			var ot := PackedStringArray()
			for k in other.cost:
				ot.append("%s %.2f" % [k, other.cost[k]])
			print("GEGNER Hauptthread (ms): ", ", ".join(ot))
			if work_net >= 0:
				var calm := work.slice(0, work_hit)
				calm.sort()
				var most := 0.0
				for x in work.slice(work_hit, mini(work_net + 3, work.size())):
					most = maxf(most, x)
				print("NETZ %s: %d mal getauscht, ganzes Bild beim Einsetzen %.1f ms, danach %.1f ms, vom Aufprall bis dahin höchstens %.1f ms, vor dem Aufprall im Mittel %.1f ms" % [
					c[0], nets, work[work_net], work[mini(work_net + 1, work.size() - 1)], most, calm[calm.size() / 2] if not calm.is_empty() else -1.0])
		phase = 2
		if c.size() > 3:
			_after(c[3])


## Folgen eines Unfalls ohne lange Wartezeit herbeiführen
func _after(o: Dictionary) -> void:
	var dm := car.damage
	t = float(o.get("after", 1.0))
	phase = 4
	dm._ensure()                                       # „heil“ hatte keinen Treffer: Ohne Schadensmodell brennt nichts
	if o.has("steam"):
		dm.mech.coolant = 1.0
		dm.mech.temp = 0.9
	if o.has("fire"):
		dm.mech.fire = o["fire"]
		dm.mech.burnt = float(o.get("burnt", 0.0))
	if o.has("tyre"):
		dm.wheel_dmg[o["tyre"]] = 0.6
		dm.mech.judge(1.0)
		dm.on_change.call()
	if o.has("lose"):
		dm.wheel_lost[o["lose"]] = true
		dm._shed.append(String(o["lose"]))
		dm.on_change.call()
	if o.has("blast"):
		dm.mech.fire = 1.0
		dm.mech.burnt = 0.8
		dm.mech.on_blast.call()
	if o.has("repair"):
		car.repair()
		print("REPARIERT Schaden %.2f, Netzersatz %s, Trümmer %d, Formen %d" % [dm.total, dm.look.active(), DamageDebris.list.size(), car.get_shape_owners().size()])


## Feste Rechenaufgabe zum Vergleich: braucht sie deutlich länger als sonst, steht der Rechner unter fremder Last und die
## übrigen Zeiten sind nicht verwertbar
func _gauge() -> float:
	var t0 := Time.get_ticks_usec()
	var x := 0.0
	for i in 20000:
		x += sin(i * 0.1)
	return (Time.get_ticks_usec() - t0) / 1000.0


## Gitter und Bauteillagen für die Formprüfung ohne Grafikkarte (tools/damage/shape.py)
func _dump(dm: CarDamage, base: String) -> void:
	var f := FileAccess.open(base + ".f32", FileAccess.WRITE)
	f.store_buffer(dm.field.data.to_byte_array())
	f.close()
	var v3 := func(v: Vector3) -> Array: return [v.x, v.y, v.z]
	var v4 := func(l: PackedVector4Array) -> Array:
		var o := []
		for v in l:
			o.append([v.x, v.y, v.z, v.w])
		return o
	var j := FileAccess.open(base + ".json", FileAccess.WRITE)
	j.store_string(JSON.stringify({"lo": v3.call(dm.field.lo), "size": v3.call(dm.field.size), "res": v3.call(Vector3(dm.field.res)),
		"part": v4.call(dm._part), "flag": v4.call(dm._flag), "pane": v4.call(dm._pane), "hood": v4.call(PackedVector4Array([dm._hood_new, dm._lid_new])),
		"file": dm.file}))
	j.close()


func _save(path: String) -> void:
	if DisplayServer.get_name() == "headless":
		return                                               # kopflos nur Messwerte und Fehlermeldungen
	root.get_texture().get_image().save_jpg(path, 0.88)


func _frame() -> void:
	frame_us = Time.get_ticks_usec()
	if not DisplayServer.window_can_draw():
		RenderingServer.force_draw(false)                    # verdecktes Fenster zeichnet macOS nicht neu, die Bilder glichen sich
	if phase == 0:
		if car == null:
			_setup()
			wait = int(cfg.get("warm", 90))                                        # Shader übersetzen, SDFGI und Himmel einschwingen lassen
		wait -= 1
		if wait <= 0:
			_start_case()
		last_us = Time.get_ticks_usec()
		return
	var delta := root.get_process_delta_time()
	match phase:
		1:
			_run_case(delta)
		2:
			if shots.is_empty():
				_start_case()
			else:
				var v: Array = shots[0][1]
				if String(CASES[String(cfg["cases"][ci][0])][4]) == "gegner":
					# beide Beteiligten im Bild, aber nacheinander: Der eine verdeckt sonst die Beule des anderen
					var own := String(shots[0][0]).contains("/")
					car.visible = own
					obst.visible = not own
				var yaw := car.global_transform.basis.get_euler().y
				var xf := Transform3D(Basis(Vector3.UP, yaw), Vector3(car.global_position.x, 0.0, car.global_position.z))
				cam.fov = v[2]
				cam.global_position = xf * (v[0] as Vector3)
				cam.look_at(xf * (v[1] as Vector3))
				wait = 22
				phase = 3
		3:
			wait -= 1
			if wait <= 0:
				var c: Array = cfg["cases"][ci]
				var nm := String((c[3] as Dictionary).get("name", "")) if c.size() > 3 else ""
				_save("%s/%s_%s%d%s_%s.jpg" % [cfg["out"], cfg["prefix"], c[0], int(c[1]), "" if nm == "" else "_" + nm, String(shots[0][0]).replace("/", "_")])
				var vp := root.get_viewport_rid()
				print("BILD %s %s: Aufbau %.2f ms, %d Zeichenaufrufe, %.0f Tsd. Dreiecke" % [c[0], shots[0][0], RenderingServer.viewport_get_measured_render_time_cpu(vp),
					RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000.0])
				shots.pop_front()
				phase = 2
		4:
			t -= delta
			if t <= 0.0:
				phase = 2
				var c: Array = cfg["cases"][ci]
				if c.size() > 3 and (c[3] as Dictionary).has("repair"):
					print("REPARIERT nach dem Bildwechsel: Formen %d (heil %d), Trümmer %d" % [car.get_shape_owners().size(), n_shapes, DamageDebris.list.size()])
	last_us = Time.get_ticks_usec()
