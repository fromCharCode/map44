extends SceneTree
## Stellt die Reparatur den Neuzustand her? (Entwickler, ohne Bild)
##   godot --headless --fixed-fps 90 --path . -s res://scripts/dev/repair_check.gd
##   … -- --nur=spieler   nur ein Fahrzeug (spieler, taxi_limousine, kombi_nord, bus_solo)
## Je Fahrzeug werden vor dem ersten Treffer alle gespeicherten Eigenschaften aller Knoten und alle Werte des Schadensmodells
## festgehalten. Danach Treffer rundum, Räder ab, Vollbrand, Verpuffung, Reparatur, Vergleich. Zusätzlich eine Reparatur mitten
## in der laufenden Berechnung und die Gegenprobe, dass der Wagen danach wieder brennen kann.
## Je Fall eine Zeile „REPARATUR“, Abweichungen einzeln darunter. Rückgabe 1, wenn etwas nicht stimmt.

const PARTS := ["mech", "hinges", "look", "shell", "field", "mask", "sound"]
# Darf abweichen: Zufall, Uhr, Messwerte, Zwischenspeicher und was die Physik laufend bewegt
const LOOSE := ["_rng", "_t", "last_ms", "cost", "_ticker", "_scr_t", "_scr_fx", "_held", "_fine_from", "refined", "dmg", "_owner", "_limit", "_spark_t",
	"_v", "_acc", "_out", "_cur", "on_blast", "set_data", "_meta", "_model_key", "_ids", "lo", "size", "res", "hull", "body", "base", "_feet", "_feet_t", "wheel_pos", "_tail", "w", "h"]
const MOVES := ["transform", "position", "rotation", "quaternion", "basis", "linear_velocity", "angular_velocity", "sleeping", "global_transform", "owner"]

var _wrong := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--nur="):
			only = a.trim_prefix("--nur=")
	var ground := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = WorldBoundaryShape3D.new()
	ground.add_child(cs)
	root.add_child(ground)
	if only == "" or only == "spieler":
		var p := PlayerCar.new()
		root.add_child(p)
		p.setup()
		p.override_input = true
		p.position = Vector3(0, 0.1, 0)
		await _check("Spielerauto", p, p.damage, p.repair)
		p.queue_free()
	for f in ["taxi_limousine.glb", "kombi_nord.glb", "bus_solo.glb"]:
		if only != "" and only != f.get_basename():
			continue
		await _frames(5)
		var w := DamageWreck.new()
		root.add_child(w)
		w.position = Vector3(0, 0.1, 0)
		var m: Node3D = CarModel.make_ai(f, Color(0.5, 0.5, 0.5), 0.5)["root"]
		w.add_child(m)
		var bus: bool = f.begins_with("bus")
		w.setup(m, Vector3(2.55, 2.9, 12.0) if bus else Vector3(1.88, 1.12, 4.95), 0.0, 12000.0 if bus else 1450.0, f)
		w.damage = CarDamage.new()
		w.damage.setup(w, m, {})
		w.damage.file = f
		await _check(f.get_basename(), w, w.damage, w.damage.repair)
		w.queue_free()
	print("REPARATUR gesamt: %d Abweichungen" % _wrong)
	DamageFx.release()
	quit(1 if _wrong > 0 else 0)


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
		await process_frame


func _check(label: String, car: Node3D, d: CarDamage, fix: Callable) -> void:
	await _frames(420 if car is PlayerCar else 60)       # das Musterstück zum Vorwärmen der Shader hängt anfangs noch am Spielerauto
	var fresh := _state(car, d)
	var half := 1.0 if d.model.find_child("Wheel_RL", true, false) != null else 1.0
	var z := 2.2 if car is PlayerCar or not label.begins_with("bus") else 5.8
	# Reparatur, während die Verformung noch gerechnet wird
	d.strike(Vector3(0.3, 0.6, -z), Vector3(0, 0, 1), 16.0, 725.0)
	await _frames(1)
	fix.call()
	await _frames(20)
	_compare(label + ", mitten im Treffer", fresh, _state(car, d))
	# alles auf einmal
	for hit in [[Vector3(0.3, 0.6, -z), Vector3(0, 0, 1)], [Vector3(-0.3, 0.6, z), Vector3(0, 0, -1)], [Vector3(-0.9 * half, 0.6, -0.3), Vector3(1, 0, 0)],
			[Vector3(0.9 * half, 0.6, 0.4), Vector3(-1, 0, 0)], [Vector3(0.85, 0.35, -1.4), Vector3(-1, 0, 0.2)], [Vector3(-0.85, 0.35, 1.4), Vector3(1, 0, -0.2)]]:
		d.strike(hit[0], hit[1], 18.0, 725.0)
		await _frames(25)
	for i: int in d.hinges.state.keys():
		d.hinges.drop(i, 6.0)
	for k: String in ["FL", "RR"]:
		if d.wheel_node(k) != null and not d.wheel_lost[k]:
			d.wheel_lost[k] = true
			d._shed.append(k)
	d.mech.fire = 0.95
	d.mech.burnt = 0.5
	await _frames(60)
	d._blast()
	await _frames(120)
	var lying := DamageDebris.list.size()
	var burning := d.mech._fire != null
	fix.call()
	await _frames(60)
	var now := _state(car, d)
	_compare("%s, Totalschaden mit Brand (%d Teile lagen da, Brand %s)" % [label, lying, burning], fresh, now)
	# danach muss es wieder brennen können
	d.strike(Vector3(0.3, 0.6, -z), Vector3(0, 0, 1), 16.0, 725.0)
	await _frames(40)
	d.mech.fire = 0.95
	await _frames(20)
	var root_f := d.mech._fire
	var ok := root_f != null and is_instance_valid(root_f) and root_f.is_visible_in_tree()
	if ok:
		for n: String in ["Flammen", "Qualm"]:
			var g := root_f.get_node(n) as GPUParticles3D
			var hull := g.global_transform * g.visibility_aabb
			ok = ok and g.emitting and g.amount_ratio > 0.3 and hull.grow(0.1).has_point(d.model.global_transform * d.engine_point())
	print("BRAND %s nach der Reparatur: %s" % [label, "brennt" if ok else "FEHLT"])
	_wrong += 0 if ok else 1
	fix.call()
	await _frames(5)


func _state(car: Node3D, d: CarDamage) -> Dictionary:
	var out := {}
	_walk(car, car, out)
	out["Trümmer dieses Wagens"] = DamageDebris.list.filter(func(e: Array) -> bool: return int(e[2]) == d.get_instance_id()).size()
	_fields("damage", d, out)
	for k: String in PARTS:
		_fields("damage." + k, d.get(k), out)
	return out


func _walk(n: Node, top: Node, out: Dictionary) -> void:
	if n.is_queued_for_deletion():
		return
	var at := str(top.get_path_to(n))
	out[at + " (Knoten)"] = n.get_class()
	var turning := n.name.begins_with("Wheel_") or n.name == "SteeringWheel" or n is RigidBody3D
	for p in n.get_property_list():
		var nm: String = p["name"]
		if not (int(p["usage"]) & PROPERTY_USAGE_STORAGE) or int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE:
			continue
		if turning and nm in MOVES:
			continue
		out[at + ":" + nm] = _plain(n.get(nm))
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		for i in (n as MeshInstance3D).mesh.get_surface_count():
			var m := (n as MeshInstance3D).get_active_material(i)
			out["%s:Werkstoff %d" % [at, i]] = _plain(m)
			if m is ShaderMaterial and (m as ShaderMaterial).shader != null:
				for u in (m as ShaderMaterial).shader.get_shader_uniform_list():
					out["%s:Werkstoff %d.%s" % [at, i, u["name"]]] = _plain((m as ShaderMaterial).get_shader_parameter(u["name"]))
	for c in n.get_children(true):
		_walk(c, top, out)


func _fields(at: String, o: Object, out: Dictionary) -> void:
	for p in o.get_property_list():
		if int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE and not p["name"] in LOOSE:
			out[at + "." + str(p["name"])] = _plain(o.get(p["name"]))


## Vergleichbarer Wert: Objekte über ihre Nummer, damit auch ein gleich aussehendes, aber ausgetauschtes Netz auffällt
func _plain(v: Variant) -> Variant:
	if v is Object:
		return "%s#%d" % [(v as Object).get_class(), (v as Object).get_instance_id()] if is_instance_valid(v) else "null"
	if v is Callable:
		return (v as Callable).is_valid()
	if (v is PackedFloat32Array or v is PackedByteArray) and v.count(0) == v.size():
		return "leer"                                    # Arbeitsspeicher, der schon angelegt, aber wieder auf null gesetzt ist
	if v is Array and (v as Array).all(func(q: Variant) -> bool: return q is PackedByteArray and q.count(0) == q.size()):
		return "leer"
	if v is Array or v is Dictionary:
		return str(v) if v is Dictionary else str((v as Array).map(_plain))
	return "null" if v == null else v


func _same(a: Variant, b: Variant) -> bool:
	if typeof(a) != typeof(b):
		return false
	if a is float:
		return absf(a - b) < 1e-3
	if a is Vector3 or a is Transform3D or a is Basis or a is AABB or a is Quaternion:
		return a.is_equal_approx(b) or (a is Vector3 and (a as Vector3).distance_to(b) < 2e-3) or (a is Transform3D and (a as Transform3D).origin.distance_to((b as Transform3D).origin) < 2e-3 and (a as Transform3D).basis.x.distance_to((b as Transform3D).basis.x) < 2e-3)
	return a == b


func _compare(label: String, a: Dictionary, b: Dictionary) -> void:
	var off := PackedStringArray()
	for k in a:
		if not b.has(k):
			off.append("%s fehlt" % k)
		elif not _same(a[k], b[k]):
			off.append("%s: %s statt %s" % [k, str(b[k]).left(60), str(a[k]).left(60)])
	for k in b:
		if not a.has(k):
			off.append("%s ist neu" % k)
	_wrong += off.size()
	print("REPARATUR %s: %d Werte, %s" % [label, a.size(), "wie neu" if off.is_empty() else "%d ABWEICHUNGEN" % off.size()])
	for t in off.slice(0, 12):
		print("   ", t)
