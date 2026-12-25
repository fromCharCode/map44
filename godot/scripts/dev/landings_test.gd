extends SceneTree
## Entwicklertest ohne Fenster: baut Gelände und Anleger der Innenstadtkacheln und prüft Kaihöhen, Rampen und Landgänge.
##   MAP44_DATA=<Datenordner> godot --headless --path . -s res://scripts/dev/landings_test.gd


func _initialize() -> void:
	for key: String in ["410_5656", "412_5656"]:
		var dir := DataPaths.file("tiles/" + key + "/")
		if not FileAccess.file_exists(dir + "city.json"):
			printerr("ERROR: Kartendaten fehlen unter ", dir, " (MAP44_DATA setzen)")
			quit(1)                                  # sonst liefe die leere Szene endlos weiter
			return
		var city: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "city.json"))
		var pt := key.split("_")
		var t := Terrain.new()
		t.build(JSON.parse_string(FileAccess.get_file_as_string(dir + "terrain.json")), null, dir, Tile.center_of(int(pt[0]), int(pt[1])))
		var col := FileAccess.get_file_as_bytes(dir + "terrain_col.f32").to_float32_array()
		t.mask = t._s0                                  # wie in Terrain.set_roads
		var n0 := t.get_child_count()
		var nb := (city["barriers"] as Array).size()
		var t0 := Time.get_ticks_msec()
		var ketten := Landings._kai(city.duplicate(false))
		for k: Dictionary in ketten:
			Landings._rampen(k, Landings.daten())
			Landings._profil(t, k)
			print("Mauer %s bis %s, %.0f m" % [k["p"][0], k["p"][-1], k["l"]])
			for r: Dictionary in k["rampen"]:
				print("  Rampe %s bei u=%.0f, %.1f m tief, Kai %.2f m, innen %.2f m über Wasser" % [r["id"], r["u"], r["tief"], Landings._platte(k, r["u"], 0.0) - Landings.wasser(r["m"]), Landings._platte(k, r["u"], 8.0) - Landings.wasser(r["m"])])
		var t1 := Time.get_ticks_msec()
		Landings.build_tile(t, city, col)
		print("Kachel %s: %d Mauern vorher, %d nachher, %d Knoten, %d ms (Vorprobe %d ms)" % [key, nb, (city["barriers"] as Array).size(), t.get_child_count() - n0, Time.get_ticks_msec() - t1, t1 - t0])
		# Belagsfläche: Breite je 20 m, Lage über dem Gelände in der Mitte jeder dritten Reihe
		var tief := 0.0
		var hoch := -1.0
		var aus := 0
		var kopf := 0
		var frei_hoch := 0                               # Belag deutlich über dem Gelände: nur an den Rampen zulässig
		for m: MeshInstance3D in t.get_children().filter(func(q: Node) -> bool: return q is MeshInstance3D and (q as MeshInstance3D).material_override == Landings._pflaster(true)):
			var v := (m.mesh as ArrayMesh).surface_get_arrays(0)
			var ps: PackedVector3Array = v[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = v[Mesh.ARRAY_INDEX]
			for i in range(0, ix.size(), 3):
				var p := (ps[ix[i]] + ps[ix[i + 1]] + ps[ix[i + 2]]) / 3.0
				var h := p.y - t.ground_at(p.x, p.z)
				if (ps[ix[i + 1]] - ps[ix[i]]).cross(ps[ix[i + 2]] - ps[ix[i]]).y > 0.0 or (v[Mesh.ARRAY_NORMAL] as PackedVector3Array)[ix[i]].y < 0.5:
					kopf += 1                        # Vorderseite ist im Uhrzeigersinn, von oben gesehen
				if h < -0.003:
					var l := Landings._lot(ketten[0] if p.distance_to(Vector3(ketten[0]["p"][0].x, p.y, ketten[0]["p"][0].y)) < 400.0 else ketten[-1], Vector2(p.x, p.z))
					aus += 1
					if aus % 12 == 1:
						print("  Abweichung %.3f m bei u=%.1f, %.1f m landwärts" % [h, l.x, l.y])
				if h > 0.25:
					frei_hoch += 1
					if frei_hoch % 10 == 1:
						var best := {}
						var nah := INF
						for k: Dictionary in ketten:
							var lo := Landings._lot(k, Vector2(p.x, p.z))
							if absf(lo.y) < nah:
								nah = absf(lo.y)
								best = {"u": lo.x, "a": lo.y}
						print("  Hoch %.2f m bei (%.1f, %.1f), u=%.1f, %.1f m landwärts" % [h, p.x, p.z, best["u"], best["a"]])
				tief = minf(tief, h)
				hoch = maxf(hoch, h)
			print("  Belag %d Dreiecke" % (ix.size() / 3))
		print("  Belag über Gelände %.3f bis %.3f m, %d Dreiecke unter dem Gelände, %d mehr als 0,25 m darüber, %d verkehrt herum" % [tief, hoch, aus, frei_hoch, kopf])
		for k: Dictionary in ketten:
			if (k["rampen"] as Array).is_empty():
				continue
			var r: Dictionary = k["rampen"][0]
			for c: float in [0.0, 3.0, 12.0]:
				var z := ""
				for a in range(-3, 13):
					var p := (r["m"] as Vector2) - (r["r"] as Vector2) * a + (r["r"] as Vector2).orthogonal() * c
					z += "%6.2f" % (t.ground_at(p.x, p.y) - Landings.wasser(p))
				print("  Schnitt %s quer %4.1f: %s" % [r["id"], c, z])
		var dr := 0
		for m: MeshInstance3D in t.find_children("*", "MeshInstance3D", true, false):
			if m.mesh is ArrayMesh and m.mesh.get_surface_count() > 0:
				dr += m.mesh.surface_get_array_index_len(0) / 3
		print("  Dreiecke aller Stufen ", dr)
		t.free()
	quit()
