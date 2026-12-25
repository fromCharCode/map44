extends RefCounted
## Bepflanzung der modernen Bauten: Kübel, Beete, Hecken und Hofbäume aus den Pflanzen des Spiels (assets/models/vegetation).
##
## Die Plätze schreibt tools/blender/moderne/pflanzen.py beim Bau der Modelle, je Datei und Art [x, y, z, Drehung in Grad, Maßstab x, y, z] in
## den Achsen des Modells. Ab der Fernstufe übernehmen einfache Körper im Modell.

const PLAETZE := "res://assets/models/moderne/pflanzen.json"
const BAEUME := ["obst_a", "obst_b", "ahorn_b", "linde_b"]
const FELD := 20.0                 # Pflanzen je Feld zusammen, sonst zeichnete eine Häuserzeile alle ihre Kübel in der feinsten Stufe

static var _plaetze := {}


static func setzen(datei: String, root: Node3D) -> void:
	if _plaetze.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(PLAETZE))
		_plaetze = d if d is Dictionary else {"": {}}
	var arten: Dictionary = _plaetze.get(datei, {})
	if arten.is_empty():
		return
	var grob: MeshInstance3D = null
	for n in root.find_children("grob*", "MeshInstance3D", true, false):
		grob = n as MeshInstance3D
	for art: String in arten:
		var felder := {}
		for p: Array in arten[art]:
			var b := Basis(Vector3.UP, deg_to_rad(float(p[3]))) * Basis.from_scale(Vector3(p[4], p[5], p[6]))
			var o := Vector3(p[0], p[1], p[2])
			var k := Vector2i(floori(o.x / FELD), floori(o.z / FELD))
			if not felder.has(k):
				felder[k] = []
			(felder[k] as Array).append(Transform3D(b, o))
		for k in felder:
			var gruppe := Node3D.new()
			gruppe.name = "gruen_%s_%d_%d" % [art, k.x, k.y]
			root.add_child(gruppe)
			if art in BAEUME:
				_baeume(gruppe, art, felder[k])
			else:
				GroundCover.add_shrubs(gruppe, art, felder[k], FELD * 0.75)
			if grob != null and grob.visibility_range_begin > 0.0:
				# erst wenn die Fernstufe mit ihren Ersatzkörpern verschwindet, erscheinen die Pflanzen
				for c in gruppe.get_children():
					(c as GeometryInstance3D).visibility_parent = NodePath("../../" + String(grob.name))


static func _baeume(ziel: Node3D, art: String, xfs: Array) -> void:
	## Höfe und Terrassen liegen über dem Gelände, die Baumliste der Karte setzte sie dort in den Boden. Gezeichnet wird mit der Kette der
	## Sträucher (sie blendet nicht ins Fernbild über), der Schatten kommt aus der Kette der Bäume und reicht deshalb weiter
	var netze := TreeModels.raw_lods(art)
	for l in netze.size():
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = netze[l]
		RenderUtil.fill_multimesh(mm, xfs)
		var bild := _knoten(ziel, mm, TreeModels.shrub_material(l), GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		bild.visibility_range_begin = maxf(20.0 - FELD * 0.75, 0.0) if l == 2 else 0.0
		bild.visibility_range_end = [16.0 + FELD, 42.0 + FELD, 0.0][l]
		if l > 0:
			var schatten := _knoten(ziel, mm, TreeModels.near_material(l), GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
			schatten.visibility_range_end = [0.0, TreeModels.CAST[2].x, TreeModels.CAST[2].y][l] + FELD


static func _knoten(ziel: Node3D, mm: MultiMesh, m: Material, schatten: GeometryInstance3D.ShadowCastingSetting) -> MultiMeshInstance3D:
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	i.material_override = m
	i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	i.cast_shadow = schatten
	ziel.add_child(i)
	return i
