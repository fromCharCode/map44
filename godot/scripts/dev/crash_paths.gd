extends SceneTree
## Wege des Schadensmodells (Entwickler, ohne Bild): Jeder Zusammenstoß, den es im Spiel gibt, einmal mit echten Körpern.
## Geprüft wird, ob alle Beteiligten ihren Schaden bekommen, also ob der Fall überhaupt durch CarDamage läuft.
##   godot --headless --fixed-fps 90 --path . -s res://scripts/dev/crash_paths.gd [-- --faelle=0,3,7]
##   … -- --massen=0.1 [--budget=900]   Massenunfall: fünf Verkehrsautos im Abstand von 0,1 s getroffen (0 = im selben Schritt),
##   gemessen wird die Rechenzeit des Schadensmodells je Bild, für alle fünf zusammen
##   … -- --richtung=mitte   Gegenprobe: Stoßrichtung wie früher auf der Linie durch beide Fahrzeugmitten (CarDamage.push_dir)
## Je Fall eine Zeile „WEG“. „tief“ ist die tiefste Stelle im ganzen Blech in mm. Meldet Godot unterwegs einen Fehler, gilt der
## ganze Lauf als nicht bestanden: Ein verlorener Treffer fällt an den Schadenswerten allein nicht auf.
##   … -- --budget=0   Kein Treffer findet sofort Rechenzeit, alle müssen warten (CarDamage._late)

const FILE := "taxi_limousine.glb"
const SIZE := Vector3(1.88, 1.12, 4.95)
const Motion := preload("res://scripts/dev/crash_motion.gd")
const Sets := preload("res://scripts/dev/damage_sets.gd")
const GAP := 60.0
const TOTAL := 6.0

# Name, Stoßender, Tempo km/h, Ziel, wer muss Schaden haben (a Stoßender, b Ziel), fällt das Objekt um?
const CASES := [
	["Spieler, Laterne 60", "spieler", 60.0, "laterne", "a", true],
	["Spieler, Laterne 30", "spieler", 30.0, "laterne", "a", false],
	["Spieler, Poller 40", "spieler", 40.0, "poller", "a", true],
	["Spieler, Baum 50", "spieler", 50.0, "baum", "a", false],
	["Spieler, Bahn steht 50", "spieler", 50.0, "bahn_steht", "ab", false],
	["Bahn 30 in Spieler", "spieler", 0.0, "bahn_kommt", "ab", false],
	["Spieler, KI-Auto 40", "spieler", 40.0, "ki", "ab", false],
	["Wrack, Laterne 60", "wrack", 60.0, "laterne", "a", true],
	["Wrack, Laterne 30", "wrack", 30.0, "laterne", "a", false],
	["Wrack, Poller 40", "wrack", 40.0, "poller", "a", true],
	["Wrack, Baum 50", "wrack", 50.0, "baum", "a", false],
	["Wrack, Bahn steht 50", "wrack", 50.0, "bahn_steht", "ab", false],
	["Bahn 30 in Wrack", "wrack", 0.0, "bahn_kommt", "ab", false],
	["Wrack, KI-Auto 40", "wrack", 40.0, "ki", "ab", false],
	["KI-Auto in ruhendes Wrack", "wrack", 0.0, "ki", "ab", false],
	["Wrack in Wrack 50", "wrack", 50.0, "wrack", "ab", false],
	["KI gegen KI (gestellt)", "", 0.0, "ki_ki", "ab", false],
	["Spieler, Buswand Mitte 50", "spieler", 50.0, "bus", "ab", false],
	["Spieler, Buswand hinten 50", "spieler", 50.0, "bus", "ab", false],
	["Spieler, Nachläufer 50", "spieler", 50.0, "bus", "ab", false],
	["Wrack, Buswand hinten 50", "wrack", 50.0, "bus", "ab", false],
	["Spieler, Buswand Mitte 30", "spieler", 30.0, "bus", "ab", false],
	["Spieler, Pkw neben Mitte 50", "spieler", 50.0, "quer", "ab", false],
	["Spieler, Transporter 4,9 t 50", "spieler", 50.0, "quer", "ab", false],
	["Spieler, Transporter 5,1 t 50", "spieler", 50.0, "quer", "ab", false],
	["Spieler, Transporter 4,9 t 30", "spieler", 30.0, "quer", "ab", false],
	["Spieler, Transporter 5,1 t 30", "spieler", 30.0, "quer", "ab", false],
	["Wrack, Transporter 4,9 t 50", "wrack", 50.0, "quer", "ab", false],
	["Wrack, Transporter 5,1 t 50", "wrack", 50.0, "quer", "ab", false],
	["Spieler, Pkw-Heck halb 50", "spieler", 50.0, "laengs", "ab", false],
	["Spieler, Pkw-Heck Kante 50", "spieler", 50.0, "laengs", "ab", false],
	["Spieler, Bus-Heck halb 50", "spieler", 50.0, "laengs", "ab", false],
	["Spieler, Pkw schräg 50", "spieler", 50.0, "laengs", "ab", false],
	["Spieler streift Pkw 50", "spieler", 50.0, "laengs", "ab", false],
	["Spieler streift Bus 50", "spieler", 50.0, "laengs", "ab", false],
	["Spieler, fremde Ecke im Bug 50", "spieler", 50.0, "laengs", "ab", false],
	["Wrack, fremde Ecke im Bug 50", "wrack", 50.0, "laengs", "ab", false],
]
# Fahrt quer in die linke Wand eines Busses: Fall -> [Modell, Trefferstelle in Buskoordinaten (z, m)]. Eingedrückt sein müssen
# der Bug des Stoßenden und die linke Seite des Busses
const WALL := {17: ["bus_solo.glb", 0.5], 18: ["bus_solo.glb", 5.0], 19: ["bus_articulated.glb", 10.0], 20: ["bus_solo.glb", 5.0], 21: ["bus_solo.glb", 0.5],
	# dasselbe mit Autos aus dem Verkehr, dazu die Masse: an der 5-t-Grenze ändert sich nur die Steifigkeit
	22: ["kombi_nord.glb", 1.6, 1300.0], 23: ["van.glb", 2.1, 4900.0], 24: ["van.glb", 2.1, 5100.0], 25: ["van.glb", 2.1, 4900.0],
	26: ["van.glb", 2.1, 5100.0], 27: ["van.glb", 2.1, 4900.0], 28: ["van.glb", 2.1, 5100.0]}
# Von hinten gegen ein stehendes Fahrzeug: Fall -> [Modell, Versatz quer (m), Drehung des Ziels, Drehung des Stoßenden (Grad),
# erwartete Seite am Stoßenden, am Ziel („“ = beliebig)]
const ALONG := {29: ["kombi_nord.glb", 0.9, 0.0, 0.0, "vorn", "hinten"], 30: ["kombi_nord.glb", 1.55, 0.0, 0.0, "vorn", "hinten"],
	31: ["bus_solo.glb", 1.1, 0.0, 0.0, "vorn", "hinten"], 32: ["kombi_nord.glb", 0.0, 45.0, 0.0, "vorn", ""],
	33: ["kombi_nord.glb", 3.0, 0.0, -14.0, "", "links"], 34: ["bus_solo.glb", 3.4, 0.0, -14.0, "", "links"],
	35: ["kombi_nord.glb", -1.05, 45.0, 0.0, "vorn", ""], 36: ["kombi_nord.glb", -1.05, 45.0, 0.0, "vorn", ""]}


class Weighed extends AICar:
	var kg := 1300.0

	func mass_kg() -> float:
		return kg


class Stage extends Node3D:
	var env_mgr: EnvManager


class Ground extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


var holder: Node3D
var traffic: Traffic
var rows: Array = []
var only := PackedInt32Array()
var steps := 0
var bad := 0
var pile := -1.0                  # Abstand der Treffer beim Massenunfall (s), negativ = aus
var crowd: Array = []
var used: Array = []              # [ms, Zeit] je Bild
var wall: Array = []
## Zählt Fehlermeldungen der Engine und der Skripte, Warnungen nicht
class Ear extends Logger:
	var n := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		# Kopflos haben Netze keine Hülle, Godot nimmt sie nie in die Szene auf und meldet das bei jedem Teil, das am Fernmodell hängt
		if type != ERROR_TYPE_WARNING and not _code.contains("dep_instance->array_index == -1"):
			n += 1


var ear := Ear.new()
var ready_at := {}
var _t_us := 0


func _initialize() -> void:
	OS.add_logger(ear)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--faelle="):
			for x in a.substr(9).split(","):
				only.append(int(x))
		elif a.begins_with("--massen="):
			pile = float(a.substr(9))
		elif a.begins_with("--budget="):
			CarDamage.budget = int(a.substr(9))
		elif a == "--richtung=mitte":
			var s: GDScript = load("res://scripts/car_damage.gd")
			s.source_code = s.source_code.replace("	if n.length() < 0.3:\n		mid.y", "	if true:\n		mid.y")
			s.reload()
	physics_frame.connect(_step)


func _setup() -> void:
	EnvManager.register_globals()
	var env := EnvManager.new()
	root.add_child(env)
	env.setup(ImageTexture.create_from_image(FastNoiseLite.new().get_seamless_image(64, 64)))
	env.time_scale = 0.0
	holder = Stage.new()
	holder.set("env_mgr", env)
	root.add_child(holder)
	var s := StaticBody3D.new()
	holder.add_child(s)
	_shape(s, _box(Vector3(GAP * (CASES.size() + 2), 1, 400)), Vector3(GAP * CASES.size() * 0.5, -0.5, 0))
	var ground := Ground.new()
	holder.add_child(ground)
	traffic = Traffic.new()
	traffic.enabled = false
	holder.add_child(traffic)
	traffic.terrain = ground
	traffic.player = ground
	traffic.ignore_player = true
	if pile >= 0.0:
		_crowd()
		return
	for i in CASES.size():
		if only.is_empty() or only.has(i):
			_case(i)


const TYPES := ["kompakt_modern.glb", "kombi_nord.glb", "suv_kompakt.glb", "limousine_ober.glb", "kleinwagen_modern.glb"]


func _crowd() -> void:
	var g := traffic.edges.size()
	traffic.add_graph({"nodes": [{"id": 0, "pos": [0.0, 0.0, 150.0]}, {"id": 1, "pos": [0.0, 0.0, -150.0]}],
		"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 300.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
		"pts": [[0.0, 150.0, 0.0], [0.0, 0.0, 0.0], [0.0, -150.0, 0.0]]}]})
	for k in 5:
		var car := AICar.new()
		traffic.add_child(car)
		car.setup(traffic, TYPES[k], Color(0.4, 0.42, 0.45), g, 1, 60.0 + 5.2 * k)
		car.speed = 0.0
		car.set_physics_process(false)
		crowd.append(car)
		DamageLook.model_set(TYPES[k])
	# das erledigt im Spiel CarDamage.Warmup beim Laden der Stadt: Effekte und Materialien am Spielerwagen
	DamageFx.of(holder).warm()
	var m: Node3D = CarModel.make_ai(FILE, Color(0.5, 0.52, 0.55), 0.5)["root"]
	holder.add_child(m)
	var show := DamageLook.sample(m, DamageLook.model_set(FILE))
	if show != null:
		holder.add_child(show)


func _crowd_step(t: float) -> void:
	var now := Time.get_ticks_usec()
	if t > 1.4:
		var ms := CarDamage.spent / 1000.0 if CarDamage._spent_in >= Engine.get_process_frames() - 1 else 0.0
		used.append([ms, t])
		wall.append((now - _t_us) / 1000.0)
	_t_us = now
	for k in 5:
		var a: AICar = crowd[k]
		if not a.has_meta("los") and t >= 1.5 + pile * k:
			a.set_meta("los", t)
			a.set_physics_process(true)
			var fwd := Vector3(-sin(a.heading), 0.0, -cos(a.heading))
			a.player_impact(fwd * 6.0, 0.3, a.pos - fwd * a.rear_ext + Vector3(0, 0.6, 0), -fwd)
		elif a.has_meta("los") and not ready_at.has(k) and a.damage != null and a.damage.last_depth > 0.0 and a.damage._todo.is_empty() and a.damage._mix >= 1.0:
			ready_at[k] = t - float(a.get_meta("los"))
	if t < 4.0:
		return
	used.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
	wall.sort()
	var top := PackedStringArray()
	for i in 6:
		top.append("%.2f" % used[i][0])
	var over := used.filter(func(x: Array) -> bool: return x[0] > 1.0).size()
	var late := 0.0
	for k in ready_at:
		late = maxf(late, ready_at[k])
	var g := PackedFloat32Array()
	for i in 9:
		var t0 := Time.get_ticks_usec()
		var x := 0.0
		for k in 20000:
			x += sin(k * 0.1)
		g.append((Time.get_ticks_usec() - t0) / 1000.0)
	g.sort()
	# feste Rechenaufgabe zum Vergleich: deutlich über 0,30 ms steht der Rechner unter fremder Last, die Zeiten gelten dann nicht
	print("MASSEN Eichung %.2f bis %.2f ms, Abstand %.1f s, Budget %d µs: teuerste Bilder %s ms, %d Bilder über 1 ms, Blech fertig bei %d von 5 nach höchstens %.2f s, ganzes Bild median %.2f, höchstens %.2f ms" % [
		g[0], g[8], pile, CarDamage.budget, " ".join(top), over, ready_at.size(), late, wall[wall.size() / 2], wall[-1]])
	for k in 5:
		var d: CarDamage = crowd[k].damage
		var c := PackedStringArray()
		for n in d.cost:
			c.append("%s %.2f" % [n, d.cost[n]])
		print("  Auto %d gesamt %.2f tief %.0f mm: %s" % [k, d.total, d.last_depth * 1000.0, ", ".join(c)])
	quit()


func _case(i: int) -> void:
	var c: Array = CASES[i]
	var o := Vector3(i * GAP, 0, 0)
	var r := {"c": c, "o": o, "a": null, "b": null, "cs": null, "tram": null, "v": 0.0, "go": false}
	rows.append(r)
	# Ziel um den Nullpunkt, der Stoßende kommt aus +z
	match c[3]:
		"laterne", "poller":
			var b := StaticBody3D.new()
			b.collision_layer = 1 | Breakables.LAYER
			holder.add_child(b)
			var cy := CylinderShape3D.new()
			cy.radius = 0.08 if c[3] == "laterne" else 0.07
			cy.height = 3.5 if c[3] == "laterne" else 1.0
			r["cs"] = _shape(b, cy, o + Vector3(0.3, cy.height * 0.5, 0))
			if c[3] == "laterne":
				Breakables.tag(r["cs"], [], 0, [], Transform3D(Basis(), o), 170.0, 45.0, 4500.0)
			else:
				Breakables.tag(r["cs"], [], 0, [], Transform3D(Basis(), o), 35.0, 22.0, 400.0)
		"baum":
			# wie Dressing._enter_tree: Körper ohne Knoten, direkt im PhysicsServer
			var cy := CylinderShape3D.new()
			cy.radius = 0.22
			cy.height = 3.0
			r["keep"] = cy
			var rid := PhysicsServer3D.body_create()
			PhysicsServer3D.body_set_mode(rid, PhysicsServer3D.BODY_MODE_STATIC)
			PhysicsServer3D.body_set_collision_layer(rid, 1)
			PhysicsServer3D.body_set_collision_mask(rid, 0)
			PhysicsServer3D.body_add_shape(rid, cy.get_rid(), Transform3D(Basis(), o + Vector3(0.3, 1.5, 0)))
			PhysicsServer3D.body_set_space(rid, root.get_world_3d().space)
			r["rid"] = rid
		"bahn_steht":
			r["tram"] = _tram(Transform3D(Basis(Vector3.UP, PI * 0.5), o + Vector3(0, 0, -1.25)))
		"bahn_kommt":
			r["tram"] = _tram(Transform3D(Basis(Vector3.UP, PI), o + Vector3(0, 0, -30.0)))
		"ki", "ki_ki":
			var g := traffic.edges.size()
			traffic.add_graph({"nodes": [{"id": 0, "pos": [o.x, 0.0, 150.0]}, {"id": 1, "pos": [o.x, 0.0, -150.0]}],
				"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 300.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
				"pts": [[o.x, 150.0, 0.0], [o.x, 0.0, 0.0], [o.x, -150.0, 0.0]]}]})
			for k in 2 if c[3] == "ki_ki" else 1:
				var car := AICar.new()
				traffic.add_child(car)
				car.setup(traffic, "kompakt_modern.glb", Color(0.68, 0.1, 0.1), g, 1, 120.0 + 12.0 * k)
				r["b" if k == 0 else "a"] = car
		"bus", "quer", "laengs":
			var g := traffic.edges.size()
			traffic.add_graph({"nodes": [{"id": 0, "pos": [o.x, 0.0, 150.0]}, {"id": 1, "pos": [o.x, 0.0, -150.0]}],
				"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 300.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
				"pts": [[o.x, 150.0, 0.0], [o.x, 0.0, 0.0], [o.x, -150.0, 0.0]]}]})
			var bus: AICar = BusCar.new() if _wall(i)[0].begins_with("bus") else Weighed.new()
			traffic.add_child(bus)
			bus.is_bus = bus is BusCar
			if c[3] == "quer":
				(bus as Weighed).kg = WALL[i][2]
			bus.setup(traffic, _wall(i)[0], Color(0.79, 0.575, 0.07), g, 1, 120.0)
			bus.set_physics_process(false)
			bus.speed = 0.0
			bus.heading = PI * 0.5
			bus.pos = o + Vector3(-float(_wall(i)[1]), 0.0, -0.5 * bus._box_size.x - 0.05)
			bus.sync_to_physics = false
			if c[3] == "laengs":
				bus.heading = deg_to_rad(ALONG[i][2])
				# streifend getroffen wird die Seite ein Stück vor dem Heck
				bus.pos = o + Vector3(ALONG[i][1], 0.0, (4.0 if ALONG[i][3] != 0.0 else 0.0) - bus.rear_ext)
			bus.global_transform = Transform3D(Basis(Vector3.UP, bus.heading), bus.pos)
			r["wall"] = ["vorn", "links"] if c[3] != "laengs" else ALONG[i].slice(4)
			r["b"] = bus
		"wrack":
			r["b"] = _wreck(Transform3D(Basis(Vector3.UP, PI * 0.5), o + Vector3(0, 0.05, -0.9)))
	var x := 1.75 if c[3] == "ki" else 0.0
	match c[1]:
		"wrack":
			r["a"] = _wreck(Transform3D(Basis(), o + Vector3(x, 0.05, _start(c))))
		"spieler":
			var p := PlayerCar.new()
			holder.add_child(p)
			p.setup()
			p.override_input = true
			p.global_transform = Transform3D(Basis(), o + Vector3(x, 0.05, _start(c)))
			if ALONG.has(i) and ALONG[i][3] != 0.0:
				p.global_transform.basis = Basis(Vector3.UP, deg_to_rad(ALONG[i][3]))
			r["a"] = p


static func _wall(i: int) -> Array:
	return WALL[i] if WALL.has(i) else ALONG[i]


## Abstand, aus dem der Stoßende losfährt. Das KI-Auto fährt in dieselbe Richtung voraus und wird eingeholt oder läuft auf
func _start(c: Array) -> float:
	if c[3] == "ki":
		return -40.0
	return 7.0 if float(c[2]) > 0.0 else 0.0


func _wreck(xf: Transform3D) -> DamageWreck:
	var w := DamageWreck.new()
	holder.add_child(w)
	w.global_transform = xf
	var m: Node3D = CarModel.make_ai(FILE, Color(0.5, 0.52, 0.55), 0.5)["root"]
	w.add_child(m)
	w.setup(m, SIZE, 0.0, 1450.0, FILE)
	w.brake = 0.0
	w.damage = CarDamage.new()
	w.damage.setup(w, m, {})
	return w


func _tram(xf: Transform3D) -> AnimatableBody3D:
	var sc := (load("res://assets/models/props/tram_sections.glb") as PackedScene).instantiate() as Node3D
	var m := sc.find_child("Section_0", true, false) as Node3D
	sc.remove_child(m)
	m.owner = null
	m.position = Vector3.ZERO
	sc.free()
	var b := AnimatableBody3D.new()
	b.sync_to_physics = true
	b.collision_layer = 4
	b.collision_mask = 0
	var l := (m.get_node("Body_0") as MeshInstance3D).get_aabb().size.z - 0.15
	_shape(b, _box(Vector3(2.5, 3.2, l)), Vector3(0, 1.9, 0))
	b.add_child(m)
	b.transform = xf
	holder.add_child(b)
	return b


func _box(s: Vector3) -> BoxShape3D:
	var b := BoxShape3D.new()
	b.size = s
	return b


func _shape(b: Node3D, s: Shape3D, p: Vector3) -> CollisionShape3D:
	var cs := CollisionShape3D.new()
	cs.shape = s
	cs.position = p
	b.add_child(cs)
	return cs


func _step() -> void:
	steps += 1
	if steps == 2:
		_setup()
	if steps < 3:
		return
	var t := (steps - 3) / 90.0
	if pile >= 0.0:
		_crowd_step(t)
		return
	for r in rows:
		var c: Array = r["c"]
		if t >= 1.5 and not r["go"]:
			r["go"] = true
			_launch(r)
		if c[3] == "bahn_kommt" and t >= 1.5 and t < 4.5:
			var tr: AnimatableBody3D = r["tram"]
			# bremst nach dem Stoß, wie es Trams bei einem Hindernis tun
			tr.global_position.z = minf(tr.global_position.z + 30.0 / 3.6 / 90.0, o_front(r))
	if t >= TOTAL:
		for r in rows:
			_report(r)
			if r.has("rid"):
				PhysicsServer3D.free_rid(r["rid"])         # ohne Knoten räumt ihn niemand auf, Godot stürzt sonst beim Beenden ab
		var old: PackedStringArray = Sets.stale()
		if not old.is_empty():
			print("FASSUNG passt nicht mehr zum Modell: ", ", ".join(old))
		print("URTEIL gesamt: %d von %d Wegen nicht bestanden, %d Fehlermeldungen" % [bad, rows.size(), ear.n])
		quit(1 if bad > 0 or ear.n > 0 else 0)


func o_front(_r: Dictionary) -> float:
	return -4.0


func _launch(r: Dictionary) -> void:
	var c: Array = r["c"]
	var v := Vector3(0, 0, -float(c[2]) / 3.6)
	if c[3] == "ki_ki":
		# dieselben Aufrufe wie Traffic._accident_tick
		for k in ["a", "b"]:
			var a: AICar = r[k]
			var fwd := Vector3(-sin(a.heading), 0.0, -cos(a.heading))
			a.player_impact(-fwd * (7.0 if k == "a" else 5.5), 0.8, a.pos + fwd * a.front_ext + Vector3(0, 0.6, 0), fwd)
		return
	var b: RigidBody3D = r["a"]
	if c[3] == "ki":
		# das KI-Auto soll in der Spur stehen bleiben oder auflaufen: Stoßender 9 m dahinter oder 12 m davor. Seit
		# dem Umbau des Verkehrs steht es zu Beginn und hält vor dem Wrack an, deshalb bekommt es sein Tempo hier
		var ai: AICar = r["b"]
		b.global_position.z = ai.pos.z + (9.0 if float(c[2]) > 0.0 else -12.0)
		if is_zero_approx(float(c[2])):
			ai.speed = 12.0
		if float(c[2]) > 0.0:
			ai.speed = 0.0
			ai.set_physics_process(false)
	if v != Vector3.ZERO:
		b.linear_velocity = b.global_transform.basis * v if c[3] == "laengs" else v


func _damage(o: Object) -> CarDamage:
	if o == null or not is_instance_valid(o):
		return null
	if o is AnimatableBody3D and not (o is AICar):
		return o.get_meta("schaden") if o.has_meta("schaden") else null
	return o.get("damage")


func _report(r: Dictionary) -> void:
	var c: Array = r["c"]
	var out := PackedStringArray()
	var ok := true
	for k: String in ["a", "b"]:
		var o: Object = r[k] if k == "a" or r["tram"] == null else r["tram"]
		if o == null:
			ok = ok and not String(c[4]).contains(k)          # fehlt ein Beteiligter, ist der Fall nicht gelaufen
			continue
		var d := _damage(o)
		var hit := d != null and d._ready and (d.total > 0.0 or d.last_depth > 0.0)
		if String(c[4]).contains(k) and not hit:
			ok = false
		if hit and r.has("wall"):
			var v := {"vorn": d.front, "hinten": d.rear, "links": d.left, "rechts": d.right}
			var most := "vorn"
			for s: String in v:
				if v[s] > v[most]:
					most = s
			var want: String = r["wall"][0 if k == "a" else 1]
			if want != "" and most != want:
				ok = false
			out.append(most)
		out.append("%s %s" % ["Stoßender" if k == "a" else "Ziel", "ohne Schaden" if not hit else "gesamt %.2f, tief %.0f" % [d.total, Motion._deepest(d) * 1000.0]])
	var fell := ""
	if r["cs"] != null:
		var down: bool = not (r["cs"] as Node).has_meta("brk")
		ok = ok and down == bool(c[5])
		fell = ", Objekt " + ("umgefahren" if down else "steht")
	bad += int(not ok)
	var b := r["a"] as RigidBody3D
	print("WEG %-31s %s: %s%s%s" % [c[0], "ok" if ok else "FEHLT", "; ".join(out), fell, "" if b == null else ", Endtempo %.0f km/h" % (b.linear_velocity.length() * 3.6)])
