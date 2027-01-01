extends Node3D
## Abgestellte Bahnen in der offenen Halle des Betriebshofs Trachenberge: Niederflurwagen aus dem Fuhrpark des Spiels, dazu eine Reihe gelber
## Tatrawagen wie auf einem Foto von 2026. Belegung der Gleise angenommen. Hofmaße: u entlang der Gleise nach Nordosten, v quer.

const ECKE := Vector2(69.09, -3969.22)
const HU := Vector2(0.793, -0.6092)
const HV := Vector2(0.6092, 0.793)
const PROPS := "res://assets/models/props/"
const TATRA := "res://assets/models/strassenbahn/tw_2000.glb"
const NAH := 75.0
const WEIT := 340.0
const NUMMERN := [3.1, 6.8, 10.5, 14.2, 17.8, 21.4, 25.1, 28.7, 34.1, 37.5, 41.3, 44.9, 48.6, 52.3, 55.9, 60.0]
# Modell, v des Gleises, u der Front, Länge; alle schauen nach Westen zur Einfahrt
const WAGEN := [["tram_dxdd.glb", 10.5, 7.0, 43.5], ["tram_sections.glb", 14.2, 58.0, 45.2], ["tram_sections.glb", 21.4, 13.0, 45.2], ["tram_dxdd.glb", 25.1, 31.0, 43.5],
	["tram_dxdd.glb", 37.5, 66.0, 43.5], ["tram_sections.glb", 44.9, 9.0, 45.2], ["tram_sections.glb", 55.9, 40.0, 45.2]]
const REIHE := [[3.1, 15.5], [3.1, 30.4], [3.1, 45.3], [3.1, 60.2], [3.1, 75.1], [52.3, 84.0], [52.3, 98.9]]


static func einbauen(moderne: Node3D) -> void:
	var n := (load("res://scripts/strassenbahnmuseum_hof.gd") as GDScript).new() as Node3D
	n.name = "BetriebshofTrachenberge"
	n.call("_einrichten")
	moderne.add_child(n)


func _einrichten() -> void:
	for e: Array in WAGEN:
		_niederflur(e[0], e[1], e[2])
		_koerper(e[1], float(e[2]) + float(e[3]) * 0.5, e[3], 2.6)
	_tatra()
	for e: Array in REIHE:
		_koerper(e[0], e[1], 14.6, 2.3)
	var t := Node3D.new()                                # unter dem Dach regnet es nicht
	t.add_to_group("trocken")
	var m := ECKE + HU * 72.6 + HV * 31.4
	t.transform = Transform3D(Basis(Vector3(HU.x, 0.0, HU.y) * 144.6, Vector3.UP * 6.4, Vector3(HV.x, 0.0, HV.y) * 62.2), Vector3(m.x, -1.96 + 3.2, m.y))
	add_child(t)
	for i in NUMMERN.size():
		for s in 2:
			var l := Label3D.new()
			l.font = load("res://assets/fonts/NotoSans-CondensedSemiBold.ttf")
			l.font_size = 48
			l.outline_size = 0
			l.pixel_size = 0.30 / 34.0
			l.modulate = Color(0.05, 0.05, 0.05)
			l.double_sided = false
			l.shaded = true
			l.visibility_range_end = 70.0
			l.text = str(i + 1)
			var r := -HU if s == 0 else HU
			l.transform = Transform3D(Basis(Vector3.UP, atan2(r.x, r.y)), _ort(-0.18 if s == 0 else 145.48, NUMMERN[i], 5.28))
			add_child(l)


## Höhe über den Schienenköpfen; der Hof fällt quer zu den Gleisen um wenige Zentimeter
func _ort(u: float, v: float, y: float) -> Vector3:
	var p := ECKE + HU * u + HV * v
	return Vector3(p.x, lerpf(-1.88, -1.96, clampf(v / 45.0, 0.0, 1.0)) + y, p.y)


func _koerper(v: float, u: float, lang: float, breit: float) -> void:
	var koerper := StaticBody3D.new()
	var form := CollisionShape3D.new()
	var kasten := BoxShape3D.new()
	kasten.size = Vector3(breit, 3.3, lang)
	form.shape = kasten
	koerper.collision_layer = 1
	koerper.transform = Transform3D(Basis(Vector3.UP, atan2(HU.x, HU.y)), _ort(u, v, 1.75))
	koerper.add_child(form)
	add_child(koerper)


func _niederflur(datei: String, v: float, u: float) -> void:
	## Front zeigt im Modell nach -z. Aus der Ferne nur der Wagenkasten; die Lampen sind aus
	if not ResourceLoader.exists(PROPS + datei):
		return
	var root := (load(PROPS + datei) as PackedScene).instantiate() as Node3D
	root.transform = Transform3D(Basis(Vector3.UP, atan2(HU.x, HU.y)), _ort(u, v, 0.0))
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var nm := String(mi.name)
		if nm.begins_with("Lamps_"):
			mi.get_parent().remove_child(mi)
			mi.free()
			continue
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = WEIT if nm.begins_with("Body_") else NAH
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m != null and m.resource_name in ["DisplayEmit", "LcdEmit", "DaylightEmit", "Blinker"]:
				mi.set_surface_override_material(i, Moderne._mats.get("TwSchwarz"))
	add_child(root)


func _tatra() -> void:
	## je Netz und Werkstoff ein Aufruf für die ganze Reihe, in gelbem Lack statt Rot und Creme
	if not ResourceLoader.exists(TATRA):
		return
	var stellen: Array = []
	for e: Array in REIHE:
		stellen.append(Transform3D(Basis(Vector3.UP, atan2(HU.x, HU.y) + PI * 0.5), _ort(e[1], e[0], 0.0)))
	var root := (load(TATRA) as PackedScene).instantiate()
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var nm := String(mi.name)
		if nm.begins_with("kollision") or nm.begins_with("weit"):
			continue
		var netz := mi.mesh.duplicate() as Mesh
		for i in netz.get_surface_count():
			var m := netz.surface_get_material(i)
			var w := String(m.resource_name) if m != null else ""
			if w in ["TwRotT", "TwCremeT"]:
				w = "BhGelb"
			if Moderne._mats.has(w):
				netz.surface_set_material(i, Moderne._mats[w])
		var mm := MultiMesh.new()
		mm.mesh = netz                                   # vor dem Füllen, sonst liest Godot den Puffer von der Grafikkarte zurück
		RenderUtil.fill_multimesh(mm, stellen)
		var k := MultiMeshInstance3D.new()
		k.multimesh = mm
		k.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if nm.begins_with("grob"):
			k.visibility_range_begin = 130.0
			k.visibility_range_end = WEIT
		elif nm.begins_with("fern"):
			k.visibility_range_begin = 60.0
			k.visibility_range_end = 130.0
		else:
			k.visibility_range_end = 60.0 if nm.begins_with("nah") else 130.0
		add_child(k)
	root.free()
