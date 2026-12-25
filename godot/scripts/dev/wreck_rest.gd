extends SceneTree
## Ruheprobe für Wracks (Entwickler, ohne Bild): stellt beschädigte Autos auf Asphalt, an den Bordstein und an den Hang,
## lässt sie eine Minute liegen und misst den tiefsten Punkt von Karosserie und Reifen gegen die Fahrbahn.
##   godot --headless --fixed-fps 90 --path . -s res://scripts/dev/wreck_rest.gd [-- --dauer=60 --faelle=0,3,7]
## Je Fall eine Zeile „RUHE“. Negative Werte bedeuten: steckt im Boden. Bei „alt“ steht der frühere Wrackkörper aus
## parked_cars.gd ohne Räder zum Vergleich daneben. Bestanden: höchstens LIMIT eingetaucht, nach 10 s nie schneller als CREEP,
## am Ende schläft der Körper (der Spielerwagen darf wach bleiben).

const KERB := 0.12
const FILE := "taxi_limousine.glb"
const SIZE := Vector3(1.88, 1.47, 4.95)
const LIMIT := 0.03                # m, die Hülle oder Reifen höchstens eintauchen dürfen
const CREEP := 0.01                # m/s nach den ersten 10 s

# Name, Boden, Art, verlorene Räder, platte Reifen, Anfangslage (Grad um z), Anstoß (m/s)
const CASES := [
	["alt Asphalt", "eben", "alt", [], [], 0.0, Vector3(1.5, 0, -2.0)],
	["Asphalt", "eben", "parkt", [], [], 0.0, Vector3(1.5, 0, -2.0)],
	["Asphalt Dreiecksnetz", "netz", "parkt", [], [], 0.0, Vector3(1.5, 0, -2.0)],
	["Bordstein längs", "bord", "parkt", [], [], 0.0, Vector3(0.4, 0, -1.2)],
	["Bordstein quer", "bord_quer", "parkt", [], [], 0.0, Vector3(0.0, 0, 1.0)],
	["Hang 8 Grad längs", "hang", "parkt", [], [], 0.0, Vector3(0.5, 0, -1.0)],
	["Hang 10 Grad quer", "hang_quer", "parkt", [], [], 0.0, Vector3(0.5, 0, -1.0)],
	["Verkehrsauto am Hang", "hang", "verkehr", [], [], 0.0, Vector3(0.5, 0, 3.0)],
	["Rad vorn links ab", "eben", "parkt", ["FL"], [], 0.0, Vector3(0.5, 0, -1.0)],
	["beide Vorderräder ab", "eben", "parkt", ["FL", "FR"], [], 0.0, Vector3(0.5, 0, -1.0)],
	["zwei Reifen platt", "eben", "parkt", [], ["FR", "RR"], 0.0, Vector3(0.5, 0, -1.0)],
	["auf dem Dach", "eben", "parkt", [], [], 180.0, Vector3(0.5, 0, -1.0)],
	["auf der Seite", "eben", "parkt", [], [], 95.0, Vector3(0.0, 0, -0.5)],
	["Verkehr auf der Seite", "eben", "verkehr", [], [], -95.0, Vector3(0.0, 0, -3.0)],
	["Verkehr, Rad hinten ab", "bord", "verkehr", ["RR"], ["FL"], 0.0, Vector3(0.0, 0, -4.0)],
	["Spieler, Reifen platt", "eben", "spieler", [], ["FL"], 0.0, Vector3.ZERO],
	["Spieler, Rad ab", "eben", "spieler", ["FR"], [], 0.0, Vector3.ZERO],
]


class Stage extends Node3D:
	var env_mgr: EnvManager


var holder: Node3D
var cars: Array = []               # {"n": Name, "b": Körper, "d": CarDamage, "m": Modell, "o": Ursprung, "g": Boden, "mark": Vector3}
var steps := 0
var total := 60.0
var marks := [3.0, 15.0]
var bad := 0
var only := PackedInt32Array()


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--dauer="):
			total = float(a.substr(8))
		elif a.begins_with("--faelle="):
			for x in a.substr(9).split(","):
				only.append(int(x))
	marks.append(total)
	physics_frame.connect(_step)


func _setup() -> void:
	EnvManager.register_globals()
	var env := EnvManager.new()
	root.add_child(env)
	var nz := FastNoiseLite.new()
	env.setup(ImageTexture.create_from_image(nz.get_seamless_image(64, 64)))
	env.time_scale = 0.0
	holder = Stage.new()
	holder.set("env_mgr", env)                # Cockpit und Anzeigen des Spielerwagens fragen dort die Helligkeit ab
	root.add_child(holder)
	for i in CASES.size():
		if not only.is_empty() and not only.has(i):
			continue
		var c: Array = CASES[i]
		var o := Vector3(i * 40.0, 0, 0)
		_ground(c[1], o)
		var b: RigidBody3D
		var d: CarDamage
		var m: Node3D
		var up := height(c[1], 0.0, 0.0)
		var xf := Transform3D(Basis(normal(c[1]).cross(Vector3.FORWARD).normalized() * -1.0, normal(c[1]), Vector3.BACK), o + Vector3(0, up + 0.05, 0)).orthonormalized()
		if c[2] == "spieler":
			var p := PlayerCar.new()
			holder.add_child(p)
			p.setup()
			p.override_input = true
			p.in_handbrake = true
			p.global_transform = xf
			b = p
			d = p.damage
			m = p.model
			d.strike(Vector3(0.6, 0.6, -2.3), Vector3(0, 0, 1), 4.0, 1200.0)
		else:
			var made := CarModel.make_ai(FILE, Color(0.5, 0.52, 0.55), 0.5)
			m = made["root"]
			if float(c[5]) != 0.0:
				xf = xf * Transform3D(Basis(Vector3.BACK, deg_to_rad(c[5])), Vector3.ZERO)
				xf.origin.y += 1.9 if float(c[5]) > 150.0 else 1.3
			if c[2] == "verkehr":
				var w := DamageWreck.new()
				holder.add_child(w)
				w.global_transform = xf
				w.add_child(m)
				w.setup(m, Vector3(SIZE.x, SIZE.y - 0.35, SIZE.z), 0.0, 1450.0, FILE)
				w.damage = CarDamage.new()
				w.damage.setup(w, m, {})
				w.linear_velocity = xf.basis * (c[6] as Vector3)
				w.damage.strike(Vector3(-0.4, 0.6, 2.4), Vector3(0, 0, -1), 6.0, 800.0)
				b = w
			else:
				b = _old_body(m, xf, xf.basis * (c[6] as Vector3))
				if c[2] == "parkt":
					DamageWreck.take(b, made, FILE, SIZE, 0.0)
					b = m.get_parent() as RigidBody3D
			d = (b as DamageWreck).damage if b is DamageWreck else null
		cars.append({"n": c[0], "b": b, "d": d, "m": m, "o": o, "g": c[1], "mark": Vector3.ZERO, "lost": c[3], "flat": c[4], "set": false, "low": INF, "creep": 0.0, "from": Vector3.ZERO})


## Wrackkörper, wie ihn parked_cars.gd anlegt
func _old_body(m: Node3D, xf: Transform3D, v: Vector3) -> RigidBody3D:
	var body := RigidBody3D.new()
	body.mass = 1250.0
	body.collision_layer = 4
	body.collision_mask = 1 | 2 | 4
	body.linear_damp = 0.12
	body.angular_damp = 1.6
	body.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	body.center_of_mass = Vector3(0, 0.55, 0)
	var shape := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(SIZE.x, SIZE.y - 0.35, SIZE.z)
	shape.shape = bs
	shape.position = Vector3(0, 0.35 + (SIZE.y - 0.35) * 0.5, 0)
	body.add_child(shape)
	body.add_child(m)
	holder.add_child(body)
	body.global_transform = xf
	body.linear_velocity = v
	return body


func normal(g: String) -> Vector3:
	match g:
		"hang":
			return Vector3(0, cos(deg_to_rad(8.0)), sin(deg_to_rad(8.0)))
		"hang_quer":
			return Vector3(sin(deg_to_rad(10.0)), cos(deg_to_rad(10.0)), 0)
	return Vector3.UP


## Fahrbahnhöhe am Ort x, z relativ zur Mitte des Falls
func height(g: String, x: float, z: float) -> float:
	match g:
		"bord":
			return KERB if x > 0.0 else 0.0
		"bord_quer":
			return KERB if z < 0.0 else 0.0
		"hang", "hang_quer":
			var n := normal(g)
			return -(n.x * x + n.z * z) / n.y
	return 0.0


func _ground(g: String, o: Vector3) -> void:
	var s := StaticBody3D.new()
	s.collision_layer = 1
	holder.add_child(s)
	if g == "netz":
		var f := PackedVector3Array()
		for i in 12:
			for j in 12:
				var a := Vector3(i * 3.0 - 18.0, 0, j * 3.0 - 18.0)
				f.append_array([a, a + Vector3(3, 0, 0), a + Vector3(3, 0, 3), a, a + Vector3(3, 0, 3), a + Vector3(0, 0, 3)])
		var cp := ConcavePolygonShape3D.new()
		cp.set_faces(f)
		cp.backface_collision = true
		var cs := CollisionShape3D.new()
		cs.shape = cp
		s.add_child(cs)
		s.global_position = o
		return
	_slab(s, Vector3(38, 1, 60), Vector3(0, -0.5, 0))
	if g == "bord":
		_slab(s, Vector3(19, 1, 60), Vector3(9.5, KERB - 0.5, 0))
	elif g == "bord_quer":
		_slab(s, Vector3(38, 1, 30), Vector3(0, KERB - 0.5, -15.0))
	var n := normal(g)
	s.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, n)), o)


func _slab(s: Node3D, size: Vector3, p: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	cs.position = p
	s.add_child(cs)


func _step() -> void:
	if holder == null:
		_setup()
		return
	steps += 1
	var t := steps / float(Engine.physics_ticks_per_second)
	if t > 1.0:
		for c in cars:
			if not c["set"] and c["d"] != null:
				c["set"] = true
				_break(c)
	if steps % 90 == 0 and t > 4.0:
		# über eine Sekunde gemittelt: einzelne Schritte zittern um weniger als einen Millimeter
		for c in cars:
			var g: Vector3 = (c["b"] as RigidBody3D).global_position
			if t > 11.0:
				c["creep"] = maxf(float(c["creep"]), g.distance_to(c["from"]))
			c["from"] = g
	if marks.is_empty() or t < float(marks[0]):
		return
	marks.pop_front()
	for c in cars:
		_report(c, t, marks.is_empty())
	if marks.is_empty():
		print("URTEIL gesamt: %d von %d Fällen nicht bestanden (alter Wrackkörper nicht mitgezählt)" % [bad, cars.size()])
		quit()


## Räder und Reifen erst nach dem ersten Aufsetzen beschädigen, so wie im Spiel nach dem Treffer
func _break(c: Dictionary) -> void:
	var d: CarDamage = c["d"]
	for k in c["lost"]:
		d.wheel_lost[k] = true
		d._shed.append(k)
	for k in c["flat"]:
		d.wheel_dmg[k] = 0.6
	d.mech.judge(1.0)
	if d.on_change.is_valid():
		d.on_change.call()
	if c["b"] is PlayerCar:
		(c["b"] as PlayerCar)._apply_damage_effects()
	(c["b"] as RigidBody3D).sleeping = false


func _report(c: Dictionary, t: float, last: bool) -> void:
	var b: RigidBody3D = c["b"]
	var m: Node3D = c["m"]
	var lo := INF
	var at := Vector3.ZERO
	var pts := _hull(c)
	for p in pts:
		var w := m.global_transform * p
		var h := w.y - height(c["g"], w.x - c["o"].x, w.z - c["o"].z)
		if h < lo:
			lo = h
			at = p
	var tyres := PackedStringArray()
	var wl := INF
	for k in ["FL", "FR", "RL", "RR"]:
		var h := _wheel(c, k)
		if h < 1e8:
			wl = minf(wl, h)
		tyres.append("%s %s" % [k, "ab" if h > 1e8 else "%.0f" % (h * 1000.0)])
	var drift := b.global_position.distance_to(c["mark"]) if c["mark"] != Vector3.ZERO else 0.0
	c["mark"] = b.global_position
	c["low"] = minf(float(c["low"]), minf(lo, wl))
	print("RUHE %-24s %4.0f s: Karosserie %+.0f mm bei %s, Reifen mm %s, gewandert %.0f mm, schläft %s, %d Punkte" % [c["n"], t, lo * 1000.0, str(at.snapped(Vector3.ONE * 0.01)), ", ".join(tyres), drift * 1000.0, b.sleeping, pts.size()])
	if last:
		var ok: bool = float(c["low"]) >= -LIMIT and float(c["creep"]) < CREEP and (b.sleeping or b is PlayerCar)
		print("URTEIL %-24s %s: tiefster Punkt %+.0f mm, schnellste Sekunde %.1f mm/s, schläft %s" % [c["n"], "bestanden" if ok else "NICHT bestanden", float(c["low"]) * 1000.0, float(c["creep"]) * 1000.0, b.sleeping])
		if not ok and c["d"] != null:
			bad += 1


static var _pts := {}


## Karosseriepunkte in Wagenkoordinaten mit Verformung und Bauteillage, wie sie der Shader zeigt (ohne feine Falten)
func _hull(c: Dictionary) -> PackedVector3Array:
	var d: CarDamage = c["d"]
	var st: Dictionary = DamageLook.model_set(FILE)
	if _pts.is_empty():
		var seen := {}
		var list: Array = []
		var me := st["meshes"]["Body"] as Mesh if not st.is_empty() else (c["m"].find_child("Body", true, false) as MeshInstance3D).mesh
		for s in me.get_surface_count():
			var ar := me.surface_get_arrays(s)
			if ar.is_empty() or ar[Mesh.ARRAY_VERTEX] == null:
				continue
			var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
			var cu: Variant = ar[Mesh.ARRAY_CUSTOM0]
			for i in v.size():
				var id := int(float(cu[i * 4]) + 0.5) if cu is PackedFloat32Array and (cu as PackedFloat32Array).size() == v.size() * 4 else 0
				var key := [Vector3i((v[i] * 25.0).round()), id]
				if not seen.has(key):
					seen[key] = true
					list.append([v[i], id])
		if list.is_empty() and not st.is_empty():
			# ohne Grafikspeicher liefert das Netz keine Punkte: Ecken der Bauteile aus der Vermessung
			for i in st["meta"]["parts"]:
				var p: Dictionary = st["meta"]["parts"][i]
				for e in 8:
					list.append([Vector3(p["hi" if e & 1 else "lo"][0], p["hi" if e & 2 else "lo"][1], p["hi" if e & 4 else "lo"][2]), int(i)])
		_pts["list"] = list
	var out := PackedVector3Array()
	for e in _pts["list"]:
		var p: Vector3 = e[0]
		var id: int = e[1]
		if d != null and d._ready:
			if d._flag[id].x > 0.5:
				continue
			if d._flag[id].z < 0.5:
				p += d.field.at(p)
			var r0 := d._part[id * 3]
			var r1 := d._part[id * 3 + 1]
			var r2 := d._part[id * 3 + 2]
			var q := Vector4(p.x, p.y, p.z, 1.0)
			p = Vector3(r0.dot(q), r1.dot(q), r2.dot(q))
		out.append(p)
	return out


## Abstand der Lauffläche zur Fahrbahn (m), INF = Rad fehlt
func _wheel(c: Dictionary, k: String) -> float:
	var n := (c["m"] as Node3D).find_child("Wheel_" + k, true, false) as Node3D
	if n == null or not n.is_visible_in_tree():
		return INF
	var d: CarDamage = c["d"]
	var r := 0.345
	var drop := 0.0
	if d != null:
		if bool(d.wheel_lost[k]):
			return INF
		r = d.wheel_radius(k)
		drop = d.flat_drop(k)
	var lo := INF
	var ax := n.global_transform.basis.x.normalized()
	for s in [-0.105, 0.0, 0.105]:
		var w: Vector3 = n.global_position + ax * s
		# tiefster Punkt eines Kreises quer zur Achse
		var dn := (Vector3.DOWN - ax * Vector3.DOWN.dot(ax)).normalized()
		w += dn * (r - drop)
		lo = minf(lo, w.y - height(c["g"], w.x - c["o"].x, w.z - c["o"].z))
	return lo
