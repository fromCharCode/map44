extends SceneTree
## Vergleicht jedes Gerüst samt Teiledatei mit seinem Modell: Knoten, Lage, Netze, Werkstoffe. Teile parallel: -- --teil=0/2
##   godot --headless --path godot --script res://scripts/dev/geruest_pruef.gd


func _init() -> void:
	var teil := [0, 1]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--teil="):
			teil = [int(a.trim_prefix("--teil=").get_slice("/", 0)), int(a.get_slice("/", 1))]
	var nr := 0
	var bauwerke := 0
	var netze := 0
	var falsch := 0
	for o: String in Geruest.ORDNER:
		for f in DirAccess.get_files_at("res://assets/models/" + o):
			var datei := "res://assets/models/%s/%s" % [o, f]
			if not f.ends_with(".glb") or not ResourceLoader.exists(Geruest.name_von(datei) + ".scn"):
				continue
			nr += 1
			if nr % int(teil[1]) != int(teil[0]):
				continue
			var a := (load(datei) as PackedScene).instantiate() as Node3D
			var b := Geruest.szene(datei)
			var fehler := PackedStringArray()
			if not b.has_meta(&"geruest"):
				fehler.append("Gerüst gilt nicht")
			Geruest.nachholen(b)
			netze += _vergleich(a, b, a, fehler)
			bauwerke += 1
			if not fehler.is_empty():
				falsch += 1
				print("ABWEICHUNG %s (%d): %s" % [datei, fehler.size(), " | ".join(fehler.slice(0, 4))])
			a.free()
			b.free()
	var haeuser := _haeuser(teil)
	falsch += haeuser[1]
	print("Häuser geprüft: %d, %d mit Abweichung" % haeuser)
	print("Gerüste geprüft: %d Bauwerke, %d Netze, %d mit Abweichung" % [bauwerke, netze, falsch])
	quit(1 if falsch > 0 else 0)


## Setzt jedes Haus mit Sammeldatei einmal aus dem Modell und einmal aus dem Gerüst und vergleicht das Ergebnis im Spiel
func _haeuser(teil: Array) -> Array:
	const VILLEN := preload("res://scripts/blasewitz_villen.gd")
	const SAMMEL := preload("res://scripts/haus_sammel.gd")
	var rausch := NoiseTexture2D.new()
	VILLEN.NORD.werkstoffe(rausch)
	for o: String in ["ilgen", "platz"]:                      # Teile mit eigenen Werkstoffen
		(load("res://scripts/blasewitz_%s.gd" % o) as GDScript).call("werkstoffe", rausch)
	var zahl := 0
	var falsch := 0
	var dir := "res://assets/models/" + Geruest.HAEUSER
	for o in DirAccess.get_directories_at(dir):
		for f in DirAccess.get_files_at(dir + "/" + o):
			var datei := "%s/%s/%s" % [dir, o, f]
			if not f.ends_with(".glb") or not ResourceLoader.exists(datei.trim_suffix(".glb") + SAMMEL.ENDUNG):
				continue
			zahl += 1
			if zahl % int(teil[1]) != int(teil[0]):
				continue
			var sammel: Resource = load(datei.trim_suffix(".glb") + SAMMEL.ENDUNG)
			var fehler := PackedStringArray()
			var beide: Array[StadtteilBauten] = []
			for quelle: String in [datei, Geruest.haus(datei)]:
				var root := (load(quelle) as PackedScene).instantiate()
				if not SAMMEL.vorbereiten(sammel, root, datei):
					fehler.append("Sammeldatei passt nicht zu " + quelle)
				var modul: StadtteilBauten = VILLEN.setzen({"datei": f.get_basename(), "ort": [0.0, 0.0, 0.0]}, root, rausch)
				SAMMEL.kollision(sammel, modul)
				if SAMMEL.ersetzen([[modul, sammel]]) != 1:
					fehler.append("Stufen nicht ersetzt aus " + quelle)
				root.free()
				beide.append(modul)
			if Geruest.haus(datei) == datei:
				fehler.append("Gerüst gilt nicht")
			_vergleich(beide[0], beide[1], beide[0], fehler)
			for k in beide[1].find_children("*", "MeshInstance3D", true, false):
				var alt := beide[0].get_node(beide[1].get_path_to(k)) as MeshInstance3D
				if (k as MeshInstance3D).mesh is Netzplatz or not alt.custom_aabb.is_equal_approx((k as MeshInstance3D).custom_aabb):
					fehler.append(String(k.name) + ": Platzhalter oder Hülle")
				for i in alt.get_surface_override_material_count():
					var m := (k as MeshInstance3D).get_surface_override_material(i)
					var n := alt.get_surface_override_material(i)
					if (m == null) != (n == null) or (m != null and m != n and not (m as ShaderMaterial).get_shader_parameter("tabelle") is Texture2D):
						fehler.append("%s: Werkstoff %d" % [k.name, i])
			var fa := (beide[0].find_children("*", "CollisionShape3D", true, false)[0] as CollisionShape3D).shape as ConcavePolygonShape3D
			var fb := (beide[1].find_children("*", "CollisionShape3D", true, false)[0] as CollisionShape3D).shape as ConcavePolygonShape3D
			if fa.get_faces() != fb.get_faces() or fb.get_faces().is_empty():
				fehler.append("Kollision")
			if not fehler.is_empty():
				falsch += 1
				print("ABWEICHUNG %s (%d): %s" % [datei, fehler.size(), " | ".join(fehler.slice(0, 4))])
			for m in beide:
				m.free()
	return [zahl, falsch]


func _vergleich(a: Node, b: Node, wurzel: Node, fehler: PackedStringArray) -> int:
	var n := 0
	var wo := String(wurzel.get_path_to(a))
	if a.get_class() != b.get_class() or (a != wurzel and a.name != b.name and not String(a.name).begins_with("@")) or a.get_child_count() != b.get_child_count():
		fehler.append(wo + ": Knoten")
		return 0
	if a is Node3D and not (a as Node3D).transform.is_equal_approx((b as Node3D).transform):
		fehler.append(wo + ": Lage")
	if a is GeometryInstance3D:
		for p: String in ["cast_shadow", "visibility_range_begin", "visibility_range_end", "visible", "material_override"]:
			if a.get(p) != b.get(p):
				fehler.append(wo + ": " + p)
	if a is MeshInstance3D:
		n += 1
		var ma := (a as MeshInstance3D).mesh as ArrayMesh
		var mb := (b as MeshInstance3D).mesh as ArrayMesh
		if (ma == null) != (mb == null):
			fehler.append(wo + ": Netz fehlt")
		elif ma != null:
			var sa: Array = ma.get("_surfaces")
			var sb: Array = mb.get("_surfaces")
			if sa.size() != sb.size() or not ma.get_aabb().is_equal_approx(mb.get_aabb()):
				fehler.append(wo + ": Flächenzahl oder Hülle")
			else:
				for i in sa.size():
					for s: String in ["format", "primitive", "vertex_count", "index_count", "vertex_data", "attribute_data", "index_data"]:
						if (sa[i] as Dictionary).get(s) != (sb[i] as Dictionary).get(s):
							fehler.append("%s: Fläche %d %s" % [wo, i, s])
					if _stoff(ma.surface_get_material(i)) != _stoff(mb.surface_get_material(i)):
						fehler.append("%s: Fläche %d Werkstoff" % [wo, i])
	for i in a.get_child_count():
		n += _vergleich(a.get_child(i), b.get_child(i), wurzel, fehler)
	return n


func _stoff(m: Material) -> String:
	if m == null:
		return "-"
	var t := m.resource_name + " " + m.get_class()
	for p in m.get_property_list():
		if p["usage"] & PROPERTY_USAGE_STORAGE and p["name"] not in ["resource_path", "resource_local_to_scene", "resource_scene_unique_id"]:
			var w: Variant = m.get(p["name"])
			if w is Texture2D:
				t += " %s=%s %s" % [p["name"], (w as Texture2D).get_size(), (w as Texture2D).resource_name]
			elif not (w is Object):
				t += " %s=%s" % [p["name"], w]
	return t
