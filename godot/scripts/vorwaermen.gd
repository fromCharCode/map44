class_name Vorwaermen
## Beim ersten Start mit einer neuen Fassung kennt der Grafiktreiber keinen einzigen Shader. Er übersetzt je Kombination aus Werkstoff und Netzformat,
## und Godot wartet beim ersten Zeichnen darauf: Beim Herankommen an Neues stand das Bild bis zu drei Sekunden. Deshalb legt das Spiel hinter dem
## Ladebild jede Kombination einmal als winziges Dreieck an. assets/shader_paare.json entsteht mit scripts/dev/paare_erfassen.gd.

const PAARE := "res://assets/shader_paare.json"
const VORRAT := "res://assets/shader_vorrat.scn"
const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const JE_BILD := 24
const HOECHSTENS := 240000            # ms


## Kennung eines Werkstoffs: Shaderdatei, Quelltext oder Schalter
static func kennung(m: Material) -> String:
	if m is ShaderMaterial:
		var sh := (m as ShaderMaterial).shader
		if sh == null:
			return ""
		return sh.resource_path if sh.resource_path != "" and not sh.resource_path.contains("::") else "text " + sh.code.md5_text()
	if m is BaseMaterial3D:
		var b: Dictionary = WERKSTOFF_VORRAT.bauart(m)
		var k: Array = b.keys()
		k.sort()
		return "bauart " + " ".join(k.map(func(q: String) -> String: return "%s=%d" % [q, int(b[q])]))
	return ""


## fortschritt(Anteil 0..1) wird je Bild gerufen
static func laufen(unter: Node3D, vorrat: PackedScene, fortschritt: Callable) -> void:
	var paare: Variant = JSON.parse_string(FileAccess.get_file_as_string(PAARE)) if FileAccess.file_exists(PAARE) else null
	if vorrat == null or not (paare is Array) or OS.has_environment("MAP44_OHNE_VORLAUF"):
		return
	var t0 := Time.get_ticks_msec()
	var stoffe := {}
	var alle := vorrat.instantiate()
	for n in alle.get_children():
		if n is MeshInstance3D:
			var m := (n as MeshInstance3D).material_override
			var k := kennung(m)
			if k.begins_with("text "):
				(m as ShaderMaterial).shader = WERKSTOFF_VORRAT.eintragen((m as ShaderMaterial).shader)
			stoffe[k] = m
	alle.free()
	WERKSTOFF_VORRAT.behalten(stoffe.values())
	var wurzel := Node3D.new()
	wurzel.position = Vector3(0.0, -400.0, 0.0)
	unter.add_child(wurzel)
	var netze := {}
	var marken: Array[int] = []
	var fehlt := 0
	var tree := unter.get_tree()
	for i in (paare as Array).size():
		var p: Array = paare[i]
		var stoff: Material = stoffe.get(p[0])
		if stoff == null:
			fehlt += 1
			continue
		var k := "%d %d" % [int(p[1]), int(p[2])]
		if not netze.has(k):
			netze[k] = netz(int(p[1]), int(p[2]))
		if netze[k] == null:
			fehlt += 1
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = netze[k]
		mi.material_override = stoff
		wurzel.add_child(mi)
		if i % JE_BILD == JE_BILD - 1:
			await tree.process_frame
			marken.append(WorkerThreadPool.add_task(_nichts, false))
			fortschritt.call(0.15 * i / paare.size())
	for i in 4:
		await tree.process_frame
	marken.append(WorkerThreadPool.add_task(_nichts, false))
	# Übersetzungen laufen als Aufträge niedriger Priorität der Reihe nach. Ist ein später gestellter leerer Auftrag fertig, sind sie es auch
	var fertig := 0
	while fertig < marken.size():
		await tree.process_frame
		while fertig < marken.size() and WorkerThreadPool.is_task_completed(marken[fertig]):
			WorkerThreadPool.wait_for_task_completion(marken[fertig])
			fertig += 1
		fortschritt.call(0.15 + 0.85 * fertig / marken.size())
		if Time.get_ticks_msec() - t0 > HOECHSTENS:
			break
	wurzel.queue_free()
	print("Vorwärmen: %d Kombinationen, %d ohne Werkstoff, %d ms" % [paare.size(), fehlt, Time.get_ticks_msec() - t0])


static func _nichts() -> void:
	pass


## Dreieck mit genau diesen Merkmalen
static func netz(format: int, art: int) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	var n := 6
	var v := PackedVector3Array()
	for i in n:
		v.append(Vector3(0.01 * (i % 3), 0.01 * (i / 3), 0.01 * (i % 2)))
	a[Mesh.ARRAY_VERTEX] = v
	var drei := PackedVector3Array()
	drei.resize(n)
	drei.fill(Vector3.UP)
	var zwei := PackedVector2Array()
	zwei.resize(n)
	var vier := PackedFloat32Array()
	for i in n:
		vier.append_array([1.0, 0.0, 0.0, 1.0])
	if format & Mesh.ARRAY_FORMAT_NORMAL:
		a[Mesh.ARRAY_NORMAL] = drei
	if format & Mesh.ARRAY_FORMAT_TANGENT:
		a[Mesh.ARRAY_TANGENT] = vier
	if format & Mesh.ARRAY_FORMAT_COLOR:
		var f := PackedColorArray()
		f.resize(n)
		a[Mesh.ARRAY_COLOR] = f
	if format & Mesh.ARRAY_FORMAT_TEX_UV:
		a[Mesh.ARRAY_TEX_UV] = zwei
	if format & Mesh.ARRAY_FORMAT_TEX_UV2:
		a[Mesh.ARRAY_TEX_UV2] = zwei
	for c in 4:
		if format & (Mesh.ARRAY_FORMAT_CUSTOM0 << c):
			var typ := (format >> (Mesh.ARRAY_FORMAT_CUSTOM_BASE + c * Mesh.ARRAY_FORMAT_CUSTOM_BITS)) & Mesh.ARRAY_FORMAT_CUSTOM_MASK
			if typ >= Mesh.ARRAY_CUSTOM_R_FLOAT:
				var w := PackedFloat32Array()
				w.resize(n * (typ - Mesh.ARRAY_CUSTOM_R_FLOAT + 1))
				a[Mesh.ARRAY_CUSTOM0 + c] = w
			else:
				var w := PackedByteArray()
				w.resize(n * (8 if typ in [Mesh.ARRAY_CUSTOM_RGBA_HALF] else 4))
				a[Mesh.ARRAY_CUSTOM0 + c] = w
	if format & Mesh.ARRAY_FORMAT_BONES:
		var je := 8 if format & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS else 4
		var b := PackedInt32Array()
		b.resize(n * je)
		var w := PackedFloat32Array()
		w.resize(n * je)
		for i in n:
			w[i * je] = 1.0
		a[Mesh.ARRAY_BONES] = b
		a[Mesh.ARRAY_WEIGHTS] = w
	if format & Mesh.ARRAY_FORMAT_INDEX:
		a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 3, 4, 5])
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(art as Mesh.PrimitiveType, a, [], {}, (format & ~((1 << Mesh.ARRAY_FORMAT_CUSTOM_BASE) - 1)) as Mesh.ArrayFormat)
	return m if m.get_surface_count() == 1 else null
