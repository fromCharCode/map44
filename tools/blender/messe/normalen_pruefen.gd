extends SceneTree
## Sucht in allen Modellen Dreiecke, deren Normale nach dem Import gegen die Fläche zeigt: Solche Felder erscheinen im Spiel schwarz.
## Steht die Normale in der GLB-Datei richtig, hat Godots Packung von Normale und Tangente sie umgekippt. Dann hilft in der .import-Datei
## meshes/force_disable_compression=true. Bei Pflanzen ist die Abweichung oft gewollt. Aufruf: werk.sh check <kopie> --script <dieser Pfad>

func _init() -> void:
	var liste: Array[String] = []
	_suchen("res://assets", liste)
	print("Modelle ", liste.size())
	for d: String in liste:
		var szene := load(d) as PackedScene
		if szene == null:
			continue
		var wurzel: Node = szene.instantiate()
		var summe := 0
		var flaeche := 0.0
		for mi: MeshInstance3D in wurzel.find_children("*", "MeshInstance3D", true, false):
			var falsch := 0
			var alle := 0
			if mi.mesh == null:
				continue
			for f in mi.mesh.get_surface_count():
				if mi.mesh.surface_get_primitive_type(f) != Mesh.PRIMITIVE_TRIANGLES:
					continue
				var a := mi.mesh.surface_get_arrays(f)
				if a[Mesh.ARRAY_NORMAL] == null or a[Mesh.ARRAY_INDEX] == null or a[Mesh.ARRAY_VERTEX] == null:
					continue
				var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
				var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
				if n.is_empty():
					continue
				for i in range(0, ix.size(), 3):
					var g := (p[ix[i + 2]] - p[ix[i]]).cross(p[ix[i + 1]] - p[ix[i]])
					if g.length() < 0.02:
						continue
					alle += 1
					var w := g.normalized().dot((n[ix[i]] + n[ix[i + 1]] + n[ix[i + 2]]) / 3.0)
					if w < -0.5:
						falsch += 1
						flaeche += g.length() * 0.5
			summe += falsch
		if summe > 0:
			print(d.trim_prefix("res://assets/"), " ", summe, " Dreiecke, ", snappedf(flaeche, 0.1), " m2")
		wurzel.free()
	print("PRUEFUNG ENDE")
	quit()


func _suchen(pfad: String, liste: Array[String]) -> void:
	for f: String in DirAccess.get_files_at(pfad):
		if f.ends_with(".glb"):
			liste.append(pfad + "/" + f)
	for o: String in DirAccess.get_directories_at(pfad):
		_suchen(pfad + "/" + o, liste)
