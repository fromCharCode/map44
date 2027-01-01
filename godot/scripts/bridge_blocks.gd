extends Node3D
## Absperrung gesperrter Brückenfahrbahnen: Schranken, Leitbaken und Verbotszeichen aus absperrung.glb. Plätze unter „sperrung“ in der
## JSON der Brücke, im Rahmen des Modells (s entlang, t quer, Höhe).
##
## Die Teile stehen nur lose auf ihren Fußplatten, der Spieler darf durchfahren: Sie liegen allein auf der Ebene der umfahrbaren
## Dinge und nicht zusätzlich auf Ebene 1. Als festes Hindernis hielten sie ein langsam anfahrendes Auto auf wie eine unsichtbare Wand.

const FILE := "res://assets/models/bruecken/absperrung.glb"
const REACH := 420.0                     # Sichtweite; das Brett einer Schranke ist dort unter einem Bildpunkt hoch
const GAP := 25.0                        # größere Lücken trennen zwei Enden, jedes bekommt eigene MultiMeshes
const LEN := 2.0                         # Länge der Schranke im Modell
# Teil: [Kollisionskasten, dessen Mitte, Masse kg, Bruchgeschwindigkeit km/h, Sachschaden €]
const KINDS := {
	"SCHRANKE": [Vector3(0.14, 1.12, 1.96), Vector3(0.0, 0.57, -1.0), 65.0, 4.5, 280.0],
	"BAKE": [Vector3(0.12, 1.30, 0.25), Vector3(0.0, 0.66, 0.0), 34.0, 4.5, 120.0],
	"VERBOT": [Vector3(0.08, 2.75, 0.10), Vector3(0.0, 1.38, 0.0), 42.0, 4.5, 190.0]}


static func add(tile: Tile, e: Dictionary) -> void:
	var path := "res://assets/models/bruecken/%s.json" % e["file"]
	if not FileAccess.file_exists(path) or not ResourceLoader.exists(FILE):
		return
	var meta = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not meta is Dictionary or not (meta as Dictionary).has("sperrung"):
		return
	var b := new()
	b.name = "Absperrung" + String(e["file"]).capitalize().replace(" ", "")
	tile._mods.append(b)
	var fr := Transform3D(Basis(Vector3.UP, deg_to_rad(float(meta["yaw_deg"]))), Vector3(float(meta["x"]), 0.0, float(meta["z"])))
	var teile := _meshes(e)
	for kind: String in meta["sperrung"]:
		if not teile.has(kind) or not KINDS.has(kind):
			continue
		var end: Array = []
		for p: Array in meta["sperrung"][kind]:
			var x := fr * _place(p)
			if not end.is_empty() and (end.back() as Transform3D).origin.distance_to(x.origin) > GAP:
				b._row(kind, teile[kind], end)
				end = []
			end.append(x)
		b._row(kind, teile[kind], end)


static func _place(p: Array) -> Transform3D:
	if p.size() == 4:                    # [s, t, Höhe, Drehung] wie die Einzelteile der Brücke
		return Transform3D(Basis(Vector3.UP, deg_to_rad(float(p[3]))), Vector3(float(p[1]), float(p[2]), -float(p[0])))
	var a := Vector3(float(p[1]), float(p[2]), -float(p[0]))          # Schranke: beide Enden, sie folgt der Querneigung
	var d := Vector3(float(p[4]), float(p[5]), -float(p[3])) - a
	return Transform3D(Basis(Vector3(-d.z, 0.0, d.x).normalized(), Vector3.UP, -d / LEN), a)


static func _meshes(e: Dictionary) -> Dictionary:
	## je Teil ein Netz mit den Stoffen der Brücke als Flächen: Die Trümmer (Breakables) übernehmen nur das Netz
	var out := {}
	var ps := load(FILE) as PackedScene
	if ps == null:
		return out
	var root := ps.instantiate()
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var m := (n as MeshInstance3D).mesh
		if m == null or m.get_surface_count() == 0:
			continue
		var kind := String(n.name).get_slice("_", 0)
		if not out.has(kind):
			out[kind] = ArrayMesh.new()
		var am: ArrayMesh = out[kind]
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, m.surface_get_arrays(0))
		Ladetakt.menge(Ladetakt.NETZ * 2)
		var mat := m.surface_get_material(0)
		am.surface_set_material(am.get_surface_count() - 1, ElbBridges.material(String(mat.resource_name) if mat != null else "", e))
	root.free()
	return out


func _row(kind: String, mesh: ArrayMesh, xfs: Array) -> void:
	if xfs.is_empty():
		return
	var k: Array = KINDS[kind]
	var c: Vector3 = (xfs[xfs.size() / 2] as Transform3D).origin
	var loc: Array = []
	var bb := AABB()
	for x: Transform3D in xfs:
		var l := Transform3D(x.basis, x.origin - c)
		bb = l * mesh.get_aabb() if loc.is_empty() else bb.merge(l * mesh.get_aabb())
		loc.append(l)
	var mm := MultiMesh.new()
	mm.mesh = mesh
	RenderUtil.fill_multimesh(mm, loc, Transform3D.IDENTITY, [], [], true)         # umfahrbar: Breakables
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.position = c
	# Breakables schiebt umgefahrene Teile zwei Kilometer nach unten. Ohne feste Hülle wanderte deren Mitte mit und die Sichtweite
	# blendete alle übrigen Teile dieses Endes aus
	mi.custom_aabb = bb
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = REACH
	mi.visibility_range_end_margin = 30.0
	mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	add_child(mi)
	var body := StaticBody3D.new()
	body.collision_layer = Breakables.LAYER
	body.collision_mask = 0
	var box := BoxShape3D.new()
	box.size = k[0]
	var parts := [{"mesh": mesh, "xf": Transform3D.IDENTITY}]
	for i in xfs.size():
		var x: Transform3D = xfs[i]
		var cs := CollisionShape3D.new()
		cs.shape = box
		cs.transform = Transform3D(x.basis.orthonormalized(), x * (k[1] as Vector3))
		Breakables.tag(cs, [mm], i, parts, x, k[2], k[3], k[4])
		body.add_child(cs)
	add_child(body)
