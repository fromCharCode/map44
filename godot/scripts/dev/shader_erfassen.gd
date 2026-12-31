extends RefCounted
## Erfasst Shader, die nur zur Laufzeit entstehen (abgewandelter Quelltext, Bauarten von Werkstoffen, Teilchen), in assets/shader_extra.json.
## Aufruf während einer Fahrt: --drivebench=40 --benchrun=res://scripts/dev/shader_erfassen.gd, je Ort einmal. Danach shader_vorrat.gd ausführen.

const ZIEL := "res://assets/shader_extra.json"
const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")


static func run(main: Node) -> String:
	var t := main.get_tree()
	while not main.get("ready_to_play"):
		await t.create_timer(0.3).timeout
	await t.create_timer(12.0).timeout
	var d: Dictionary = {"texte": [], "bauarten": [], "teilchen": []}
	if FileAccess.file_exists(ZIEL):
		d = JSON.parse_string(FileAccess.get_file_as_string(ZIEL))
	var vorher := [d["texte"].size(), d["bauarten"].size(), d["teilchen"].size()]
	var bekannt := {}
	for b in WERKSTOFF_VORRAT.BAUARTEN + d["bauarten"]:
		bekannt[_kennung(b)] = true
	var gesehen := {}
	var stapel: Array = [t.root]
	while not stapel.is_empty():
		var k: Node = stapel.pop_back()
		stapel.append_array(k.get_children())
		var stoffe: Array = []
		for p in k.get_property_list():
			if p["type"] == TYPE_OBJECT and p["usage"] & PROPERTY_USAGE_STORAGE:
				var o: Variant = k.get(p["name"])
				if o is Material:
					stoffe.append(o)
				elif o is Mesh:
					for i in (o as Mesh).get_surface_count():
						stoffe.append((o as Mesh).surface_get_material(i))
				elif o is MultiMesh and (o as MultiMesh).mesh != null:
					for i in (o as MultiMesh).mesh.get_surface_count():
						stoffe.append((o as MultiMesh).mesh.surface_get_material(i))
		while not stoffe.is_empty():
			var m: Material = stoffe.pop_back()
			if m == null or gesehen.has(m):
				continue
			gesehen[m] = true
			stoffe.append(m.next_pass)
			if m is ShaderMaterial and (m as ShaderMaterial).shader != null:
				var sh := (m as ShaderMaterial).shader
				if (sh.resource_path == "" or sh.resource_path.contains("::")) and not d["texte"].has(sh.code):
					d["texte"].append(sh.code)
			elif m is BaseMaterial3D:
				var b := WERKSTOFF_VORRAT.bauart(m)
				if not bekannt.has(_kennung(b)):
					bekannt[_kennung(b)] = true
					d["bauarten"].append(b)
			elif m is ParticleProcessMaterial:
				var s := Marshalls.variant_to_base64(_schalter(m))
				if not d["teilchen"].has(s):
					d["teilchen"].append(s)
	var f := FileAccess.open(ZIEL, FileAccess.WRITE)
	f.store_string(JSON.stringify(d, "\t"))
	f.close()
	return "Shader erfasst: Quelltexte %d -> %d, Bauarten %d -> %d, Teilchen %d -> %d" % [vorher[0], d["texte"].size(), vorher[1], d["bauarten"].size(), vorher[2], d["teilchen"].size()]


static func _kennung(b: Dictionary) -> String:
	var ks := b.keys()
	ks.sort()
	return ",".join(ks.map(func(k: String) -> String: return "%s=%s" % [k, int(b[k])]))


static func _schalter(m: ParticleProcessMaterial) -> Dictionary:
	## Bilder zählen nur als vorhanden oder nicht, Zahlen gehören nicht zur Bauart, stören aber auch nicht
	var r := {}
	for p in m.get_property_list():
		if p["usage"] & PROPERTY_USAGE_STORAGE and p["name"] not in ["resource_path", "resource_name", "resource_local_to_scene", "script"]:
			var w: Variant = m.get(p["name"])
			r[p["name"]] = (w as Resource).get_class() if w is Resource else w
	return r
