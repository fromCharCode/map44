extends SceneTree
## Zerlegt die Bauwerke in Gerüst und Teiledatei (geruest.gd). Vor jedem Export und nach Änderungen an Modellen ausführen, fertige bleiben stehen:
##   godot --headless --path godot --script res://scripts/dev/geruest_bauen.gd

const SAMMEL := preload("res://scripts/haus_sammel.gd")
const EIGENE := ["grob", "weit", "umriss", "grund"]          # Stufen, die immer im Speicher bleiben

var _puffer := [0, 0]                # vorher, nachher


func _init() -> void:
	DirAccess.make_dir_recursive_absolute(Geruest.ORT)
	var n := 0
	var fehler := 0
	var soll := {}
	for o: String in Geruest.ORDNER:
		for f in DirAccess.get_files_at("res://assets/models/" + o):
			if not f.ends_with(".glb"):
				continue
			var datei := "res://assets/models/%s/%s" % [o, f]
			var md5 := FileAccess.get_md5(datei)
			soll[Geruest.name_von(datei).get_file()] = true
			if FileAccess.get_file_as_string(Geruest.name_von(datei) + ".md5") == md5:
				continue
			var r := _bauen(datei)
			if r < 0:
				fehler += 1
				push_error("Gerüst misslungen: " + datei)
			elif r > 0:
				var a := FileAccess.open(Geruest.name_von(datei) + ".md5", FileAccess.WRITE)
				a.store_string(md5)
				n += 1
	for datei: String in _haeuser("res://assets/models/" + Geruest.HAEUSER):
		# Die Sammeldatei gehört zur Prüfsumme: Passt sie nicht mehr, braucht das Haus sein ganzes Modell
		var neben := datei.trim_suffix(".glb") + SAMMEL.ENDUNG
		if not ResourceLoader.exists(neben):
			continue
		var md5 := FileAccess.get_md5(datei)
		var ziel := Geruest.name_von(datei)
		soll[ziel.get_file()] = true
		if FileAccess.get_file_as_string(ziel + ".md5") == md5 and FileAccess.get_file_as_string(ziel + ".sammel.md5") == FileAccess.get_md5(neben):
			continue
		if not _haus(datei, load(neben)):
			fehler += 1
			push_error("Gerüst misslungen: " + datei)
			continue
		for p: Array in [[".md5", md5], [".sammel.md5", FileAccess.get_md5(neben)]]:
			var a := FileAccess.open(ziel + p[0], FileAccess.WRITE)
			a.store_string(p[1])
		n += 1
	for f in DirAccess.get_files_at(Geruest.ORT):
		if not soll.has(f.get_slice(".", 0)):
			DirAccess.remove_absolute(Geruest.ORT + f)
	print("Gerüste: %d gebaut, Fehler %d, Grafikpuffer %d -> %d" % [n, fehler, _puffer[0], _puffer[1]])
	quit(1 if fehler > 0 else 0)


func _haeuser(d: String) -> Array:
	var r: Array = []
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".glb"):
			r.append(d + "/" + f)
	for u in DirAccess.get_directories_at(d):
		r.append_array(_haeuser(d + "/" + u))
	return r


func _haus(datei: String, sammel: Resource) -> bool:
	## Haus mit Sammeldatei: nur die Nahstufe bleibt ein Netz. Ihr Schattennetz nimmt blasewitz_villen.gd ohnehin heraus
	var root := (load(datei) as PackedScene).instantiate()
	if not SAMMEL.passt(sammel, root, datei):
		root.free()
		return false
	root.set_meta(&"abdruck", sammel.get_meta("abdruck"))
	var namen := {}
	for k in root.find_children("*", "MeshInstance3D", true, false):
		var mi := k as MeshInstance3D
		var m := mi.mesh as ArrayMesh
		if String(mi.name).ends_with("_nah"):
			m.shadow_mesh = null
			mi.mesh = _schlank(m, false)
			for i in mi.mesh.get_surface_count():
				mi.mesh.surface_set_material(i, _name(m.surface_get_material(i), namen))
		else:
			var p := _platzhalter(datei, m, String(mi.name))
			for i in p.stoffe.size():
				p.stoffe[i] = _name(p.stoffe[i], namen)
			mi.mesh = p
			for s: Dictionary in m.get("_surfaces"):
				_puffer[0] += 3 + (s.get("lods", []) as Array).size() / 2
	var ps := PackedScene.new()
	var ok := ps.pack(root) == OK and ResourceSaver.save(ps, Geruest.name_von(datei) + ".scn", ResourceSaver.FLAG_COMPRESS) == OK
	root.free()
	return ok


func _name(m: Material, namen: Dictionary) -> Material:
	## Vom Werkstoff des Modells liest das Spiel nur den Namen und setzt dann den gemeinsamen. 1600 echte je Kachel hielten das Bild 0,5 s an
	if m == null:
		return null
	if not namen.has(m.resource_name):
		var r := PlaceholderMaterial.new()
		r.resource_name = m.resource_name
		namen[m.resource_name] = r
	return namen[m.resource_name]


func _platzhalter(datei: String, m: ArrayMesh, kennung: String) -> Netzplatz:
	var p := Netzplatz.new()
	p.datei = datei
	p.kennung = kennung
	p.resource_name = m.resource_name
	p.huelle = m.get_aabb()
	for i in m.get_surface_count():
		p.stoffe.append(m.surface_get_material(i))
	return p


func _bauen(datei: String) -> int:
	## 1 gebaut, 0 kein Bauwerk mit Fernstufe, -1 Fehler
	var root := (load(datei) as PackedScene).instantiate()
	var grob: Node = null
	for k in root.find_children("grob*", "MeshInstance3D", true, false):
		grob = k
	if grob == null:
		root.free()
		return 0
	var platz := {}                 # Netz -> Platzhalter
	var schlank := {}               # Netz -> abgespecktes Netz
	var netze := {}
	for k in root.find_children("*", "MeshInstance3D", true, false):
		var mi := k as MeshInstance3D
		var m := mi.mesh as ArrayMesh
		if m == null:
			continue
		var nm := String(mi.name)
		var koll := nm.begins_with("kollision")
		if koll or (mi.get_parent() == grob.get_parent() and not EIGENE.any(func(e: String) -> bool: return nm.begins_with(e))):
			if not platz.has(m):
				platz[m] = _platzhalter(datei, m, "%s#%d" % [m.resource_name, platz.size()])
			if not netze.has(platz[m].kennung):
				netze[platz[m].kennung] = _schlank(m, true)
			mi.mesh = platz[m]
		else:
			if not schlank.has(m):
				schlank[m] = _schlank(m, false)
			mi.mesh = schlank[m]
	var ps := PackedScene.new()
	var teile := Resource.new()
	teile.set_meta("netze", netze)
	var ziel := Geruest.name_von(datei)
	var ok := ps.pack(root) == OK and ResourceSaver.save(ps, ziel + ".scn", ResourceSaver.FLAG_COMPRESS) == OK and ResourceSaver.save(teile, ziel + ".teile.res", ResourceSaver.FLAG_COMPRESS) == OK
	root.free()
	return 1 if ok else -1


func _schlank(m: ArrayMesh, teil: bool) -> ArrayMesh:
	## Der Import gibt jeder Fläche bis zu fünf vereinfachte Stufen und ein eigenes Schattennetz mit ebenso vielen. Einzelteile stehen nur in der
	## Nähe und werfen keinen Schatten, kleine Flächen gewinnen dadurch nichts
	var alt: Array = m.get("_surfaces")
	var neu: Array = []
	var ecken := 0
	for s: Dictionary in alt:
		var d := s.duplicate()
		var idx: int = d.get("index_count", 0)
		ecken += idx
		var lods: Array = d.get("lods", [])
		_puffer[0] += 3 + lods.size() / 2
		d.erase("lods")
		if not teil and idx >= 600:
			var groesse: int = (d["index_data"] as PackedByteArray).size()
			var letzte := groesse
			var aus: Array = []
			for i in range(0, lods.size(), 2):
				var g := (lods[i + 1] as PackedByteArray).size()
				if g <= letzte * 0.5 and aus.size() < 4:
					aus.append_array([lods[i], lods[i + 1]])
					letzte = g
			if not aus.is_empty():
				d["lods"] = aus
			_puffer[1] += aus.size() / 2
		_puffer[1] += 3
		neu.append(d)
	var r := ArrayMesh.new()
	r.resource_name = m.resource_name
	r.set("_surfaces", neu)
	r.custom_aabb = m.custom_aabb
	if m.shadow_mesh != null:
		if not teil and ecken >= 900 * alt.size():
			r.shadow_mesh = _schlank(m.shadow_mesh, false)
		else:
			for s: Dictionary in m.shadow_mesh.get("_surfaces"):
				_puffer[0] += 2 + (s.get("lods", []) as Array).size() / 2
	return r
