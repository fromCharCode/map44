extends SceneTree
## Lässt das Schadensmodell fremde Knoten am Wagen in Ruhe (Entwickler, ohne Bild)? Das sind „Contact“, die dunkle Zone auf der
## Straße (car_contact.gd), und „Hoses“, die Wendelleitungen am Sattelzug. Jedes Fahrzeug wird zweimal gleich getroffen, einmal mit
## und einmal ohne sie. Umriss und Schaden müssen übereinstimmen, und an den fremden Knoten darf sich nichts ändern.
##   godot --headless --fixed-fps 60 --path . -s res://scripts/dev/contact_skip.gd
## „Contact“ hängt als MultiMesh am Wagen wie im Spiel, „Hoses“ als gewöhnliches, gedrehtes Netz. Beide sind hier größer als der
## Wagen, damit ein falscher Umriss auffällt. Über den Typ allein fiele nur das erste aus der Teilesuche.

const FILES := ["taxi_limousine.glb", "bus_articulated.glb"]


class Ground extends Node3D:
	func height_at(_x: float, _z: float) -> float:
		return 0.0


var rows: Array = []
var n := 0


func _initialize() -> void:
	process_frame.connect(_frame)


func _frame() -> void:
	n += 1
	if n == 2:
		_setup()
	elif n == 10:
		for r in rows:
			var c: AICar = r["car"]
			var x := c.global_transform
			c.player_impact(-x.basis.x * 6.0 * 1500.0 / (1500.0 + c.mass_kg()), 0.0, x * Vector3(0.9, 0.7, 0.6), x.basis.x)
	elif n == 90:
		_report()


func _setup() -> void:
	var ground := Ground.new()
	root.add_child(ground)
	var traffic := Traffic.new()
	traffic.enabled = false
	root.add_child(traffic)
	traffic.terrain = ground
	traffic.player = ground
	traffic.ignore_player = true
	traffic.add_graph({"nodes": [{"id": 0, "pos": [0.0, 0.0, 0.0]}, {"id": 1, "pos": [0.0, 0.0, -3000.0]}],
		"edges": [{"a": 0, "b": 1, "oneway": 0, "len": 3000.0, "cls": "secondary", "speed": 50.0, "width": 7.0, "lanes": 2,
		"pts": [[0.0, 0.0, 0.0], [0.0, -1500.0, 0.0], [0.0, -3000.0, 0.0]]}]})
	for f: String in FILES:
		for zone in [false, true]:
			var big := f.begins_with("bus")
			var c: AICar = BusCar.new() if big else AICar.new()
			traffic.add_child(c)
			c.is_bus = big
			c.setup(traffic, f, Color(0.68, 0.1, 0.1), 0, 1, 120.0)
			c.set_physics_process(false)
			c.sync_to_physics = false
			c.global_position = Vector3(30.0 * rows.size(), 0, 0)
			var r := {"file": f, "car": c, "zone": []}
			if zone:
				_hang(c.model_root, r)
				var rear := c.model_root.find_child("Rear", true, false) as Node3D
				if rear != null:
					_hang(rear, r)
			rows.append(r)


func _hang(at: Node3D, r: Dictionary) -> void:
	var box := BoxMesh.new()
	box.size = Vector3(4.0, 0.6, 16.0)
	# derselbe Shader wie am Lack: Nur der Name schützt die Zone vor der Schadensfassung
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/car_paint.gdshader")
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = box
	mm.instance_count = 1
	var multi := MultiMeshInstance3D.new()
	multi.multimesh = mm
	var plain := MeshInstance3D.new()
	plain.mesh = box
	for z: GeometryInstance3D in [multi, plain]:
		z.name = "Contact" if z == multi else "Hoses"
		z.material_override = m if z == multi else null
		at.add_child(z)
		r["zone"].append([z, box, m])
	plain.set_surface_override_material(0, m)
	plain.rotation.y = 0.4


func _report() -> void:
	var bad := 0
	for i in range(0, rows.size(), 2):
		var a: CarDamage = _damage(rows[i]["car"])
		var b: CarDamage = _damage(rows[i + 1]["car"])
		var why := PackedStringArray()
		if a == null or b == null or a.total <= 0.0:
			why.append("kein Schaden, Probe ungültig")
		else:
			var ba := a._model_box()
			var bb := b._model_box()
			if not ba.is_equal_approx(bb):
				why.append("Umriss %s statt %s" % [bb.size, ba.size])
			if absf(a.total - b.total) > 0.005 or absf(a.last_depth - b.last_depth) > 0.002:
				why.append("Schaden %.3f/%.0f mm statt %.3f/%.0f mm" % [b.total, b.last_depth * 1000.0, a.total, a.last_depth * 1000.0])
			for e: Array in rows[i + 1]["zone"]:
				var z: GeometryInstance3D = e[0]
				var plain := z as MeshInstance3D
				if z.get_parent() == null or z.custom_aabb.size != Vector3.ZERO:
					why.append("Zone verändert")
				elif plain != null and (plain.mesh != e[1] or plain.get_surface_override_material(0) != e[2]):
					why.append("Zone mit Schadensfassung")
		bad += int(not why.is_empty())
		print("ZONE %-22s %s%s" % [rows[i]["file"], "gut" if why.is_empty() else "FALSCH: " + ", ".join(why),
			"" if a == null else ", Schaden %.2f, %.0f mm" % [a.total, a.last_depth * 1000.0]])
	print("URTEIL %d von %d Fahrzeugen falsch" % [bad, rows.size() / 2])
	quit(1 if bad > 0 else 0)


func _damage(c: AICar) -> CarDamage:
	return c.wreck.damage if c.wreck != null else c.damage
