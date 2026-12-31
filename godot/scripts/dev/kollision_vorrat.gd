extends SceneTree
## Legt die Dreiecke aller Kollisionsnetze aus den Modellen in assets/kollision.res ab (siehe ladetakt.gd). Nach Änderungen an Modellen
## mit Netzen namens *kollision*, KOL_* oder *_k_* und an den Modellen in GANZ erneut ausführen:
##   godot --headless --path godot --script res://scripts/dev/kollision_vorrat.gd

# Modelle, deren sämtliche Netze als Kollision dienen (landmarks.gd, trimesh_kind)
const GANZ := ["res://assets/models/landmarks/blaues_wunder.glb"]


func _dateien(d: String, r: Array) -> void:
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".glb"):
			r.append(d + "/" + f)
	for u in DirAccess.get_directories_at(d):
		_dateien(d + "/" + u, r)


func _init() -> void:
	var liste: Array = []
	_dateien("res://assets", liste)
	liste.sort()
	var netze := {}
	var stand := {}
	var ecken := 0
	for p: String in liste:
		if not ResourceLoader.exists(p):
			continue
		var ps := load(p) as PackedScene
		if ps == null:
			continue
		var s := ps.get_state()
		for i in s.get_node_count():
			var nm := String(s.get_node_name(i))
			if not (GANZ.has(p) or nm.contains("kollision") or nm.begins_with("KOL_") or nm.contains("_k_")):
				continue
			for k in s.get_node_property_count(i):
				if s.get_node_property_name(i, k) != &"mesh":
					continue
				var m := s.get_node_property_value(i, k) as ArrayMesh
				if m == null:
					continue
				var soll := 0
				for q in m.get_surface_count():
					var n := m.surface_get_array_index_len(q)
					soll += n if n > 0 else m.surface_get_array_len(q)
				var f := m.get_faces()
				var name := Ladetakt.schluessel(m)
				if f.size() != soll or (netze.has(name) and netze[name] != f):
					push_error("%s: %d statt %d Ecken oder doppelter Name" % [name, f.size(), soll])
					continue
				netze[name] = f
				stand[p] = FileAccess.get_md5(p)
				ecken += f.size()
	var r := Resource.new()
	r.set_meta("netze", netze)
	r.set_meta("stand", stand)
	print("Kollisionsvorrat: %d Netze aus %d Dateien, %d Dreiecke, Fehler %d" % [netze.size(), stand.size(), ecken / 3, ResourceSaver.save(r, Ladetakt.VORRAT, ResourceSaver.FLAG_COMPRESS)])
	quit()
