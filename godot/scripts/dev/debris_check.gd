extends SceneTree
## Liegen abgefallene Teile auf der Straße auf? (Entwickler, ohne Bild)
##   godot --headless --fixed-fps 90 --path . -s res://scripts/dev/debris_check.gd [-- --wagen=taxi_limousine]
## Jeder Wagen wird am Bug und am Heck eingedrückt, alle Teile fallen ab. Nach fünf Sekunden zählt der Abstand des tiefsten
## Netzpunkts zur Straße, mit derselben Verschiebung wie im Bild (ohne die feinen Falten). Mehr als 4 cm darüber oder 6 cm
## darunter gilt als Fehler.

const HIGH := 0.04
const DEEP := -0.06

var _wrong := 0
var _n := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--wagen="):
			only = a.trim_prefix("--wagen=")
	var ground := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = WorldBoundaryShape3D.new()
	ground.add_child(cs)
	root.add_child(ground)
	for f in ResourceLoader.list_directory("res://assets/models/cars/damage"):
		if f.ends_with(".glb") and (only == "" or f.get_basename() == only):
			await _car(f)
	print("LAGE %d von %d Teilen liegen falsch" % [_wrong, _n])
	quit(1 if _wrong > 0 else 0)


func _car(file: String) -> void:
	DamageDebris.clear()
	var w := DamageWreck.new()
	root.add_child(w)
	w.position = Vector3(0, 0.1, 0)
	var m: Node3D = CarModel.make_ai(file, Color(0.5, 0.5, 0.5), 0.5)["root"]
	w.add_child(m)
	w.setup(m, Vector3(1.88, 1.12, 4.95), 0.0, 1450.0, file)
	w.damage = CarDamage.new()
	w.damage.setup(w, m, {})
	w.damage.file = file
	for hit in [[Vector3(0.3, 0.6, -2.2), Vector3(0, 0, 1)], [Vector3(-0.3, 0.6, 2.2), Vector3(0, 0, -1)]]:
		w.damage.strike(hit[0], hit[1], 16.0, 725.0)
		for i in 60:
			await physics_frame
	var d := w.damage
	print("BEREICH %s: %s bis %s, Wagen %s bis %s" % [file.get_basename(), d.field.hot.position.snappedf(0.01), d.field.hot.end.snappedf(0.01), d.field.lo.snappedf(0.01), (d.field.lo + d.field.size).snappedf(0.01)])
	for i: int in d.hinges.state:
		d.hinges.drop(i, 6.0)
	for i in 450:
		await physics_frame
	var out := PackedStringArray()
	for e in DamageDebris.list:
		var b := e[0] as RigidBody3D
		if b == null or b.name.begins_with("Rad"):
			continue
		var mi: MeshInstance3D = b.find_children("*", "MeshInstance3D", false, false)[0]
		var low := INF
		for s in mi.mesh.get_surface_count():
			for v: Vector3 in mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
				low = minf(low, (mi.global_transform * (v + d.field.at(v))).y)
		_n += 1
		var bad := low > HIGH or low < DEEP
		_wrong += int(bad)
		out.append("%s%.0f mm%s" % ["" if (b.get_child(0) as CollisionShape3D).shape is ConvexPolygonShape3D else "Quader ", low * 1000.0, " FALSCH" if bad else ""])
	print("LAGE %-24s %s, längste Dauer beim Abfallen %.2f ms" % [file.get_basename(), ", ".join(out), float(d.cost.get("truemmer", 0.0))])
	w.queue_free()
	await process_frame
