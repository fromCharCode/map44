extends SceneTree
## Stimmt die feinere Teilung an der Trefferstelle von Bus und Bahn (DamageFine, Entwickler, ohne Bild)?
##   godot --headless --path . -s res://scripts/dev/fine_set.gd
## Jedes vermessene Modell bekommt einen Treffer in Pkw-Breite an die Seite und einen ans Ende. Geprüft wird: gleiche Flächenzahl wie am
## Fahrzeug, gleicher Flächeninhalt, keine Kante über DamageFine.EDGE in der Zone und kein neuer freier Rand. Ein Rand entstünde, wenn
## Nachbarflächen dieselbe Kante verschieden teilen, dort risse das Blech beim Verformen auf.

const NU := 21
const NV := 5


func _initialize() -> void:
	var bad := 0
	var n := 0
	for key: String in DamageLook.big():
		var model := _model(key)
		var hull: Dictionary = DamageLook.big()[key]["hull"]
		var base := {}
		for side: String in ["right", "rear" if key.begins_with("bus") else "front"]:
			var job := DamageFine.Job.new()
			job.key = key.replace(".glb:", "_").trim_suffix(".glb")
			job.base = base
			job.spots = [_spot(side, hull[side])]
			job.run()
			base = job.base
			var wrong := PackedStringArray()
			if job.out.is_empty():
				wrong.append("nichts geteilt")
			var before := 0
			var after := 0
			for nm: String in job.out:
				var mi := model.find_child(nm, true, false) as MeshInstance3D
				if mi == null:
					wrong.append("%s fehlt am Fahrzeug" % nm)
					continue
				var a := _look_at(_arrays(mi.mesh), [], Vector3.ZERO)
				var b := _look_at(_arrays(job.out[nm]), job.zones, base["nodes"][nm]["off"])
				# Ränder gegen die ungeteilten Ausgangsdaten: Das Netz am Fahrzeug ist beim Import auf ein Raster gerundet
				var old: Array = []
				for s: Array in base["nodes"][nm]["surf"]:
					old.append([s[0], s[3]])
				a["rim"] = _look_at(old, [], Vector3.ZERO)["rim"]
				if b["rim"] > a["rim"] * 1.001 + 0.01:
					# Fallen zwei gleiche Punkte beim Runden auf verschiedene Seiten, sieht das wie ein Rand aus. Mit versetztem Raster
					# verschwindet er dann, ein echter bleibt
					var a2: float = _look_at(old, [], Vector3.ZERO, 0.37)["rim"]
					var b2: float = _look_at(_arrays(job.out[nm]), [], Vector3.ZERO, 0.37)["rim"]
					if b2 - a2 < b["rim"] - a["rim"]:
						a["rim"] = a2
						b["rim"] = b2
				before += a["n"]
				after += b["n"]
				if mi.mesh.get_surface_count() != (job.out[nm] as Mesh).get_surface_count():
					wrong.append("%s: %d statt %d Flächen" % [nm, (job.out[nm] as Mesh).get_surface_count(), mi.mesh.get_surface_count()])
				if absf(a["area"] - b["area"]) > 0.002 * a["area"] + 0.001:
					wrong.append("%s: %.3f statt %.3f m²" % [nm, b["area"], a["area"]])
				if b["rim"] > a["rim"] * 1.001 + 0.01:
					wrong.append("%s: %.2f m neuer Rand" % [nm, b["rim"] - a["rim"]])
				if b["long"] > DamageFine.EDGE + 0.004:
					wrong.append("%s: Kante von %.2f m in der Zone" % [nm, b["long"]])
			n += 1
			bad += int(not wrong.is_empty())
			print("TEILUNG %-28s %-5s %s: %d Netze, %d statt %d Dreiecke, %.0f ms im Nebenfaden, Zone %s" % [key, side, "gut" if wrong.is_empty() else "FALSCH", job.out.size(), after, before, job.ms, job.zones[0].size.snappedf(0.01)])
			for w in wrong:
				print("     ", w)
		model.free()
	print("URTEIL Teilung: %d von %d falsch" % [bad, n])
	quit(1 if bad > 0 else 0)


func _model(key: String) -> Node3D:
	var f := key.get_slice(":", 0)
	return (load("res://assets/models/%s/%s" % ["props" if key.contains(":") else "cars", f]) as PackedScene).instantiate() as Node3D


## Stoßfänger eines Pkw: 1,8 m breit, bis 0,85 m hoch, liegt überall 5 cm im Blech
func _spot(side: String, h: Dictionary) -> Dictionary:
	var sd: Array = DamageField.SIDES[side]
	var mid := 1.0 if sd[2] == 2 else 0.0
	var s := {"side": side, "hull": h, "nu": NU, "nv": NV, "u0": maxf(h["u0"], mid - 2.2), "u1": minf(h["u1"], mid + 2.2), "v0": h["v0"], "v1": minf(h["v1"], 2.0)}
	var obst := PackedFloat32Array()
	for j in NV:
		for i in NU:
			var u := lerpf(s["u0"], s["u1"], i / float(NU - 1))
			var v := lerpf(s["v0"], s["v1"], j / float(NV - 1))
			obst.append(DamageField.hull_at(h, u, v) + 0.05 * float(sd[1]) if absf(u - mid) < 0.9 and v < 0.85 else INF)
	s["obst"] = obst
	s["at"] = Vector3.ZERO
	return s


func _arrays(m: Mesh) -> Array:
	var out: Array = []
	for s in m.get_surface_count():
		var arr := m.surface_get_arrays(s)
		out.append([arr[Mesh.ARRAY_VERTEX], arr[Mesh.ARRAY_INDEX]])
	return out


## Dreiecke, Flächeninhalt, Länge der freien Ränder und längste Kante, die ganz in einer Zone liegt
func _look_at(list: Array, zones: Array, off: Vector3, shift := 0.0) -> Dictionary:
	var area := 0.0
	var n := 0
	var long := 0.0
	var ids := {}
	var edges := {}
	for s: Array in list:
		var p: PackedVector3Array = s[0]
		var idx: PackedInt32Array = s[1]
		var weld := PackedInt32Array()
		weld.resize(p.size())
		for i in p.size():
			var k := Vector3i((p[i] * 2000.0 + Vector3.ONE * shift).round())
			if not ids.has(k):
				ids[k] = ids.size()
			weld[i] = ids[k]
		for t in range(0, idx.size(), 3):
			var a := p[idx[t]]
			var b := p[idx[t + 1]]
			var c := p[idx[t + 2]]
			var f := (b - a).cross(c - a).length() * 0.5
			if f <= 0.0:
				continue
			area += f
			n += 1
			for e in 3:
				var i := idx[t + e]
				var j := idx[t + (e + 1) % 3]
				var id := (mini(weld[i], weld[j]) << 32) | maxi(weld[i], weld[j])
				var l := p[i].distance_to(p[j])
				if not edges.has(id):
					edges[id] = [0, l]
				edges[id][0] += 1
				for z: AABB in zones:
					if z.has_point(p[i] + off) and z.has_point(p[j] + off):
						long = maxf(long, l)
	var rim := 0.0
	for id in edges:
		if edges[id][0] == 1:
			rim += edges[id][1]
	return {"n": n, "area": area, "rim": rim, "long": long}
