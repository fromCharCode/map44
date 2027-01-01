class_name DampferGaeste
extends Node3D
## Fahrgäste rund um den Spieler an Bord. Die einfachen Figuren der Schiffe sind für den Blick vom Ufer gebaut. Wer selbst an Deck steht,
## sitzt ihnen auf einen Meter gegenüber: Dort treten die Figuren der Fußgänger an ihre Stelle, sitzend in den Haltungen, die auch Bahn und
## Bus benutzen (fahrgaeste.gd), stehend in ihrer Ruhehaltung. So einen Knoten hat ein Schiff erst, wenn der Spieler an seinem Steg steht
## oder an Bord geht; ist die Kamera weit weg, kostet er nichts.

const NAH := 7.5                 # ab hier die gute Figur
const FERN := 10.0               # und sie bleibt bis hier, sonst wechselte sie beim Auf- und Abgehen ständig
const HOECHSTENS := 16
const SITZE := "res://scripts/fahrgaeste.gd"
const KINDER := ["ped_kind1", "k"]
const STEHENDE := [["ped_frau1", "f"], ["ped_mann1", "m"], ["ped_frau3", "f"], ["ped_mann2", "m"], ["ped_mann3", "m"], ["ped_frau5", "f"], ["ped_mann4", "m"], ["ped_senior", "a"],
	["ped_frau6", "f"], ["ped_mann5", "m"]]
const FUEHRER := ["ped_mann5", "m"]
const OFFEN := 0.01              # sitzt im Tageslicht: Taschen sind abgelegt, die Deckenlampen leuchten nicht mit

static var _ruhe := {}           # Modell -> Haltungen im Stehen [{Knochen: [Ort, Drehung]}]
static var _stoffe := {}         # Werkstoff und Lichtanteil -> eigener Werkstoff

var _b: Dictionary
var _sitze: GDScript             # setzt eine Figur hin; gehört zum Mitfahren in Bahn und Bus
var _fein := {}                  # [Gruppe, Nummer] -> gute Figur
var _ohne := {}                  # ohne Modell, sie bleiben einfach
var _pause := 0.0


## Mehrmals aufrufen schadet nicht
static func neu(b: Dictionary) -> void:
	if not ResourceLoader.exists(SITZE) or not b.has("gast_gruppen") or not is_instance_valid(b.get("gaeste")):
		return
	var an := b["gaeste"] as Node3D
	if an.has_node("Gäste_nah"):
		return
	var g := DampferGaeste.new()
	g.name = "Gäste_nah"
	g._b = b
	g._sitze = load(SITZE) as GDScript
	an.add_child(g)


## Höchstens eine neue Figur je Aufruf, das Anlegen dauert ein bis zwei Millisekunden
func _process(delta: float) -> void:
	_pause -= delta
	if _pause > 0.0:
		return
	_pause = 0.05
	var cam := get_viewport().get_camera_3d()
	if cam == null or not is_visible_in_tree():
		return
	var ich := global_transform.affine_inverse() * cam.global_position
	if _fein.is_empty() and ich.length() > float(_b["d"]["laenge"]) * 0.5 + NAH:
		_pause = 0.5
		return
	var gruppen: Array = _b["gast_gruppen"]
	var best := Vector2i(-1, -1)
	var best_d := NAH
	var anders := {}
	var letzter := Vector2i(-1, -1)               # die gute Figur, die am weitesten weg ist
	var letzter_d := 0.0
	for g in gruppen.size():
		var lage: Array = gruppen[g]["lage"]
		for k in lage.size():
			var d := ich.distance_to((lage[k] as Transform3D).origin + Vector3(0.0, 0.8, 0.0))
			var wer := Vector2i(g, k)
			if _fein.has(wer):
				if d > FERN:
					(_fein[wer] as Node).queue_free()
					_fein.erase(wer)
					anders[g] = true
				elif d > letzter_d:
					letzter_d = d
					letzter = wer
			elif d < best_d and not _ohne.has(wer):
				best_d = d
				best = wer
	if best.x >= 0 and _fein.size() >= HOECHSTENS and letzter_d > best_d + 1.0:
		(_fein[letzter] as Node).queue_free()      # voll besetztes Deck: Die nächsten zählen
		_fein.erase(letzter)
		anders[letzter.x] = true
	if best.x >= 0 and _fein.size() < HOECHSTENS:
		var f := _figur(String(gruppen[best.x]["haltung"]), gruppen[best.x]["lage"][best.y], best)
		if f:
			_fein[best] = f
			anders[best.x] = true
		else:
			_ohne[best] = true
	for g: int in anders:
		_einfache_zeigen(g)


## Wo die gute Figur sitzt, schrumpft die einfache auf null. Der ganze Puffer geht neu an die Grafikkarte, eine einzelne Lage zu setzen
## würde ihn vorher zurücklesen
func _einfache_zeigen(g: int) -> void:
	var gr: Dictionary = (_b["gast_gruppen"] as Array)[g]
	var orte: Array = []
	for k in (gr["lage"] as Array).size():
		var x: Transform3D = gr["lage"][k]
		orte.append(Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), x.origin) if _fein.has(Vector2i(g, k)) else x)
	for mm: MultiMesh in gr["netze"]:
		mm.buffer = RenderUtil.puffer(orte, Transform3D.IDENTITY, false, [], true, gr["farben"])


func _figur(haltung: String, lage: Transform3D, wer: Vector2i) -> Node3D:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([String(_b["key"]), wer.x, wer.y])
	var sitzt := haltung.begins_with("sitzt") or haltung == "kind0"
	var fuehrer := haltung == "fuehrer"
	var art: Array = KINDER if haltung == "kind0" else FUEHRER
	if not fuehrer and haltung != "kind0":
		if sitzt:
			var los: Array = []
			for f: Array in _sitze.get_script_constant_map()["FIGUREN"]:
				if String(f[1]) != "k":
					for _k in int(f[2]):
						los.append(f)
			art = los[rng.randi() % los.size()]
		else:
			art = STEHENDE[rng.randi() % STEHENDE.size()]
	var n := Node3D.new()
	n.name = "Gast_%d_%d" % [wer.x, wer.y]
	# Die einfachen Figuren blicken nach +z, die guten nach −z
	n.transform = Transform3D(lage.basis.orthonormalized() * Basis(Vector3.UP, PI).scaled(Vector3.ONE * (1.0 if fuehrer else rng.randf_range(0.96, 1.03))), lage.origin)
	_sitze.call("setzen", n, String(art[0]), String(art[1]), rng, 4 if fuehrer else rng.randi() % 4, fuehrer)
	var sk := n.find_child("Skeleton3D", true, false) as Skeleton3D
	if sk == null:
		n.free()
		return null
	var licht := 0.0
	if sitzt:
		# im Salon kommt das Licht von den Lampen, unter dem Zeltdach und auf dem Vorschiff vom Himmel
		licht = OFFEN
		for l: Array in _b["d"]["salonlicht"] if _b["d"].get("salonlicht") is Array else []:
			var hoch := float(l[1]) - lage.origin.y
			if absf(lage.origin.z + float(_b["d"]["laenge"]) * 0.5 - float(l[0])) < 5.5 and hoch > 0.3 and hoch < 2.0:
				licht = 1.0
	else:
		_aufstellen(sk, String(art[0]), rng, fuehrer)
	for q: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if not sitzt:
			q.custom_aabb = AABB(Vector3(-0.6, -0.1, -0.6), Vector3(1.2, 2.2, 1.2))
		if licht < 0.5:
			q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		for s in q.mesh.get_surface_count():
			q.set_surface_override_material(s, _stoff(q.get_surface_override_material(s), licht))
	if fuehrer:
		n.add_to_group("schiffsfuehrer")
		for q: Node in get_parent().get_children():
			if q.is_in_group("schiffsfuehrer"):
				n.visible = (q as Node3D).visible             # steht der Spieler selbst am Ruder, bleibt der Platz leer
	add_child(n)
	n.reset_physics_interpolation()
	return n


static func _stoff(m: Material, licht: float) -> Material:
	var sm := m as ShaderMaterial
	if sm == null:
		return m
	var k := [sm, licht]
	if not _stoffe.has(k):
		var r := sm.duplicate() as ShaderMaterial
		r.set_shader_parameter("innen", licht)
		_stoffe[k] = r
	return _stoffe[k]


## Aus dem Sitz in die Ruhehaltung der Fußgänger. Der Schiffsführer behält die Arme am Rad
static func _aufstellen(sk: Skeleton3D, datei: String, rng: RandomNumberGenerator, am_rad: bool) -> void:
	if not _ruhe.has(datei):
		_ruhe[datei] = _ruhe_lesen(datei)
	var h: Array = _ruhe[datei]
	if h.is_empty():
		return
	var pose: Dictionary = h[rng.randi() % h.size()]
	for k: String in pose:
		if am_rad and (k.contains("Shoulder") or k.contains("Arm") or k.contains("Hand")):
			continue
		var i := sk.find_bone(k)
		if i >= 0:
			sk.set_bone_pose_position(i, pose[k][0])
			sk.set_bone_pose_rotation(i, pose[k][1])


static func _ruhe_lesen(datei: String) -> Array:
	var aus: Array = []
	var f := (load(Peds.DIR + datei + ".glb") as PackedScene).instantiate()
	var ap := f.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var sk := f.find_child("Skeleton3D", true, false) as Skeleton3D
	if ap and sk:
		for nm: String in ["Idle", "Look", "Phone"]:
			if not ap.has_animation(nm) or nm == String(Peds.OHNE.get(datei, "")):
				continue
			var a := ap.get_animation(nm)
			for t: float in ([0.1, 0.6] if nm != "Phone" else [0.5]):
				var pose := {}
				for spur in a.get_track_count():
					var pfad := a.track_get_path(spur)
					if pfad.get_subname_count() == 0:
						continue
					var k := String(pfad.get_subname(0))
					var i := sk.find_bone(k)
					if i < 0:
						continue
					if not pose.has(k):
						pose[k] = [sk.get_bone_pose_position(i), sk.get_bone_pose_rotation(i)]
					if a.track_get_type(spur) == Animation.TYPE_POSITION_3D:
						pose[k][0] = a.position_track_interpolate(spur, a.length * t)
					elif a.track_get_type(spur) == Animation.TYPE_ROTATION_3D:
						pose[k][1] = a.rotation_track_interpolate(spur, a.length * t)
				aus.append(pose)
	f.free()
	return aus
