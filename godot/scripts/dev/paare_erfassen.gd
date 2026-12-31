extends RefCounted
## Erfasst, welche Werkstoffe mit welchen Netzformaten vorkommen, in assets/shader_paare.json (vorwaermen.gd). Aufruf im offenen Spiel an möglichst
## verschiedenen Orten und Zeiten: --live, Schritt {"run": ".../scripts/dev/paare_erfassen.gd"}, oder --benchrun. Danach shader_vorrat.gd

const EXTRA := "res://assets/shader_extra.json"


static func run(main: Node) -> String:
	var t := main.get_tree()
	while not main.get("ready_to_play"):
		await t.create_timer(0.3).timeout
	# Fahrzeuge kommen nur zufällig vorbei, deshalb je Modell eines dazustellen
	var wagen: Array = []
	for f: String in CarModel._szenen:
		wagen.append(CarModel.make_ai(f, Color.WHITE, 0.5)["root"])
	var r := erfassen([t.root] + wagen)
	for w: Node in wagen:
		w.free()
	return r


static func erfassen(stapel: Array) -> String:
	var liste: Array = JSON.parse_string(FileAccess.get_file_as_string(Vorwaermen.PAARE)) if FileAccess.file_exists(Vorwaermen.PAARE) else []
	var da := {}
	for p: Array in liste:
		da["%s|%d|%d" % [p[0], int(p[1]), int(p[2])]] = true
	var vorher := liste.size()
	var extra: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(EXTRA))
	var texte: int = extra["texte"].size()
	var namen := {}
	while not stapel.is_empty():
		var k: Node = stapel.pop_back()
		stapel.append_array(k.get_children(true))
		var g := k as GeometryInstance3D
		if g == null:
			continue
		var m: Mesh = null
		if g is MeshInstance3D:
			m = (g as MeshInstance3D).mesh
		elif g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh != null:
			m = (g as MultiMeshInstance3D).multimesh.mesh
		elif g is GPUParticles3D:
			m = (g as GPUParticles3D).draw_pass_1
		if m == null or m is Netzplatz:
			continue
		for i in m.get_surface_count():
			var s := g.material_override
			if s == null and g is MeshInstance3D:
				s = (g as MeshInstance3D).get_surface_override_material(i)
			if s == null:
				s = m.surface_get_material(i)
			var f: int = (m as ArrayMesh).surface_get_format(i) if m is ArrayMesh else int(RenderingServer.mesh_get_surface(m.get_rid(), i)["format"])
			var art: int = (m as ArrayMesh).surface_get_primitive_type(i) if m is ArrayMesh else Mesh.PRIMITIVE_TRIANGLES
			for q: Material in [s, g.material_overlay]:
				while q != null:
					if not namen.has(q):
						namen[q] = Vorwaermen.kennung(q)
						if String(namen[q]).begins_with("text ") and not extra["texte"].has((q as ShaderMaterial).shader.code):
							extra["texte"].append((q as ShaderMaterial).shader.code)
					var kn := "%s|%d|%d" % [namen[q], f, art]
					if namen[q] != "" and not da.has(kn):
						da[kn] = true
						liste.append([namen[q], f, art])
					q = q.next_pass
	liste.sort_custom(func(a: Array, b: Array) -> bool: return "%s %d %d" % [a[0], int(a[1]), int(a[2])] < "%s %d %d" % [b[0], int(b[1]), int(b[2])])
	var o := FileAccess.open(Vorwaermen.PAARE, FileAccess.WRITE)
	o.store_string("[\n" + ",\n".join(liste.map(func(p: Array) -> String: return JSON.stringify([p[0], int(p[1]), int(p[2])]))) + "\n]\n")
	o.close()
	if extra["texte"].size() > texte:
		o = FileAccess.open(EXTRA, FileAccess.WRITE)
		o.store_string(JSON.stringify(extra, "\t"))
		o.close()
	return "Paare %d -> %d, Quelltexte %d -> %d" % [vorher, liste.size(), texte, extra["texte"].size()]
