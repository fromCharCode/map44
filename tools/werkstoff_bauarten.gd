extends SceneTree
## Sucht die Bauarten (Schalterstellungen) aller Werkstoffe in den Modellen unter res://assets und meldet, welche in werkstoff_vorrat.gd fehlen.
## godot --headless --path godot --script ../tools/werkstoff_bauarten.gd [-- teil von]    Ende mit 1, wenn etwas fehlt

const VORRAT := preload("res://scripts/werkstoff_vorrat.gd")


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var teil := int(a[0]) if a.size() == 2 else 0
	var von := int(a[1]) if a.size() == 2 else 1
	var dateien: Array[String] = []
	_suchen("res://assets", dateien)
	dateien.sort()
	var gesehen := {}
	var geladen := 0
	for i in range(teil, dateien.size(), von):
		var ps := ResourceLoader.load(dateien[i], "", ResourceLoader.CACHE_MODE_IGNORE)
		if ps == null:
			print("nicht ladbar: ", dateien[i])
			continue
		geladen += 1
		var stoffe: Array[Material] = []
		if ps is PackedScene:
			var root := (ps as PackedScene).instantiate()
			for n in root.find_children("*", "MeshInstance3D", true, false) + ([root] if root is MeshInstance3D else []):
				var netz := (n as MeshInstance3D).mesh
				for f in (netz.get_surface_count() if netz != null else 0):
					stoffe.append(netz.surface_get_material(f))
			root.free()
		elif ps is Mesh:
			for f in (ps as Mesh).get_surface_count():
				stoffe.append((ps as Mesh).surface_get_material(f))
		elif ps is Material:
			stoffe.append(ps)
		for m in stoffe:
			if m is BaseMaterial3D:
				var b := VORRAT.bauart(m)
				var k := JSON.stringify(b, "", true)
				if not gesehen.has(k):
					gesehen[k] = [0, dateien[i]]
				gesehen[k][0] += 1
	var da := {}
	for b: Dictionary in VORRAT.BAUARTEN:
		da[JSON.stringify(b, "", true)] = true
	var fehlt := 0
	for k: String in gesehen:
		if not da.has(k):
			fehlt += 1
			print("FEHLT %s   %d mal, zuerst %s" % [k, gesehen[k][0], gesehen[k][1]])
	print("Modelle %d, Bauarten %d, davon fehlen %d" % [geladen, gesehen.size(), fehlt])
	quit(1 if fehlt > 0 else 0)


func _suchen(ordner: String, dateien: Array[String]) -> void:
	for f in DirAccess.get_files_at(ordner):
		if f.get_extension() in ["glb", "gltf", "tres", "material", "mesh"] or (f.get_extension() == "res" and not f.ends_with(".sammel.res")):
			if ResourceLoader.exists(ordner + "/" + f):
				dateien.append(ordner + "/" + f)
	for d in DirAccess.get_directories_at(ordner):
		if not FileAccess.file_exists(ordner + "/" + d + "/.gdignore"):
			_suchen(ordner + "/" + d, dateien)
