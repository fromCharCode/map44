extends Node3D
## Fernsehturm und Elbhang, solange ihre Kacheln nicht geladen sind. Der Turm steht 7,6 km vor dem Altmarkt und ist aus fast der ganzen
## Stadt zu sehen, Kacheln gibt es aber nur im Umkreis von rund zwei Kilometern und die Kamera endet bei vier.
## Ein Knoten für die ganze Welt, moderne.gd hängt ihn neben die Kacheln. Tiefe und Dunst rechnet moderne_weitsicht.gdshader.

const TURM := "res://assets/models/moderne/fernsehturm.glb"
const HANG := "res://assets/models/moderne/ferngelaende.glb"      # tools/blender/moderne/ferngelaende.py
const KACHEL := "418_5654"
const ORT := Vector3(7592.53, 118.0, 1281.29)
const TURM_AB := 3300.0             # ab hier steht der Turm auch bei geladener Kachel aus der Ferne, moderne.gd blendet seinen dann aus
# Hindernisfeuer: Höhe, Halbmesser, Anzahl, Versatz (Grad); wie FEUER in tools/blender/moderne/fernsehturm.py
const FEUER := [[37.0, 4.77, 4, 45.0], [93.9, 4.35, 4, 20.0], [131.4, 8.0, 8, 11.0], [180.6, 1.95, 4, 0.0], [226.3, 1.52, 4, 45.0], [250.6, 1.05, 2, 90.0]]
const FEUER_AZ := 200.0
const FEUER_FARBE := Color(7.0, 0.42, 0.10, 0.12)
const LATERNE := Color(0.60, 0.36, 0.15, 0.10)

var _welt: World
var _turm: Node3D
var _teile := {}                    # Kachel -> Knoten, die mit ihr verschwinden
var _stoffe: Array[ShaderMaterial] = []
var _licht: ShaderMaterial
var _stand := Vector2(-1.0, -1.0)
var _fehlt := [TURM, HANG]


func _ready() -> void:
	_welt = get_parent() as World
	process_mode = Node.PROCESS_MODE_ALWAYS
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_licht = ShaderMaterial.new()
	_licht.shader = load("res://shaders/moderne_feuer.gdshader")
	if DisplayServer.get_name() == "headless":        # ohne Bild sieht den Turm niemand, und der Ersatzrenderer verträgt das Laden im Hintergrund nicht
		_fehlt.clear()
	for p: String in _fehlt.duplicate():
		if not ResourceLoader.exists(p) or ResourceLoader.load_threaded_request(p) != OK:
			_fehlt.erase(p)
	if _welt != null:
		_welt.tile_added.connect(func(t: Tile) -> void: _zeigen(t.key, false))
		_welt.tile_removed.connect(func(t: Tile) -> void: _zeigen(t.key, true))


func _zeigen(k: String, an: bool) -> void:
	for n: Node3D in _teile.get(k, []):
		n.visible = an


func _process(_d: float) -> void:
	for p: String in _fehlt.duplicate():
		var st := ResourceLoader.load_threaded_get_status(p)
		if st == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			continue
		_fehlt.erase(p)
		if st == ResourceLoader.THREAD_LOAD_LOADED:
			var sz := (ResourceLoader.load_threaded_get(p) as PackedScene).instantiate() as Node3D
			if p == TURM:
				_turm_bauen(sz)
			else:
				_hang_bauen(sz)
			sz.free()
			_stand.x = -1.0
	var cam := get_viewport().get_camera_3d()
	if _turm != null and cam != null and _welt != null:
		# Mitte des Weitnetzes, weil Godot Sichtweiten ab der Mitte eines Netzes misst
		_turm.visible = not _welt.tiles.has(KACHEL) or cam.global_position.distance_to(ORT + Vector3(0.0, 125.0, 0.0)) > TURM_AB
	var sz2 := get_tree().current_scene
	var env: Variant = sz2.get("env_mgr") if sz2 != null else null
	if not (env is EnvManager) or (env as EnvManager).env == null:
		return
	var neu := Vector2((env as EnvManager).env.fog_density, clampf((env as EnvManager).night_value, 0.0, 1.0))
	if absf(neu.x - _stand.x) < 0.02 * neu.x and absf(neu.y - _stand.y) < 0.004:
		return
	_stand = neu
	for m in _stoffe:
		m.set_shader_parameter("dunst", neu.x)
	_licht.set_shader_parameter("dunst", neu.x)
	_licht.set_shader_parameter("an", smoothstep(0.25, 0.8, neu.y))


func _stoff(werte: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/moderne_weitsicht.gdshader")
	for k: String in werte:
		m.set_shader_parameter(k, werte[k])
	_stoffe.append(m)
	return m


static func _fern(g: GeometryInstance3D) -> void:
	# Der Shader holt die Eckpunkte heran. Ohne den Zuschlag verwirft die Sichtprüfung alles jenseits der Kamerareichweite
	g.extra_cull_margin = 16000.0
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _turm_bauen(sz: Node3D) -> void:
	for n in sz.find_children("weit*", "MeshInstance3D", true, false):
		var q := n as MeshInstance3D
		var mi := MeshInstance3D.new()
		mi.name = "Turm"
		mi.mesh = q.mesh
		mi.transform = Transform3D(Basis.IDENTITY, ORT) * q.transform
		for i in q.mesh.get_surface_count():
			var o := q.mesh.surface_get_material(i)
			var mn := String(o.resource_name) if o != null else ""
			var w := {"farbe": Vector3(0.5, 0.5, 0.5)}
			if Moderne.FLAECHEN.has(mn):
				var f: Array = Moderne.FLAECHEN[mn]
				w = {"farbe": Vector3(f[1][0], f[1][1], f[1][2]), "rau": f[3].get("rau", 0.88), "metall": f[3].get("metall", 0.0)}
			elif Moderne.EINFACH.has(mn):
				var c: Color = Moderne.EINFACH[mn][0]
				w = {"farbe": Vector3(c.r, c.g, c.b), "rau": Moderne.EINFACH[mn][1], "metall": Moderne.EINFACH[mn][2]}
			mi.set_surface_override_material(i, _stoff(w))
		_fern(mi)
		add_child(mi)
		_turm = mi
	var orte: Array[Vector3] = []
	for f: Array in FEUER:
		for k in int(f[2]):
			var az := deg_to_rad(FEUER_AZ + float(f[3]) + 360.0 / float(f[2]) * k)
			orte.append(ORT + Vector3(float(f[1]) * sin(az), float(f[0]) + 0.05, -float(f[1]) * cos(az)))
	add_child(_punkte(orte, FEUER_FARBE, "Hindernisfeuer"))


func _hang_bauen(sz: Node3D) -> void:
	var boden := _stoff({"boden": true, "noise_tex": _welt.noise if _welt != null else null})
	for n in sz.find_children("*", "MeshInstance3D", true, false):
		var q := n as MeshInstance3D
		var k := String(q.name).substr(2)
		var g: GeometryInstance3D
		if String(q.name).begins_with("l_"):
			var orte: Array[Vector3] = []
			var felder := q.mesh.surface_get_arrays(0)
			if felder.is_empty() or felder[Mesh.ARRAY_VERTEX] == null:
				continue
			for v: Vector3 in felder[Mesh.ARRAY_VERTEX]:
				orte.append(v + q.position)
			g = _punkte(orte, LATERNE, "Laternen_" + k)
		else:
			var mi := MeshInstance3D.new()
			mi.name = "Hang_" + k
			mi.mesh = q.mesh
			mi.position = q.position
			mi.set_surface_override_material(0, boden)
			_fern(mi)
			g = mi
		add_child(g)
		if not _teile.has(k):
			_teile[k] = []
		_teile[k].append(g)
		g.visible = _welt == null or not _welt.tiles.has(k)


func _punkte(orte: Array[Vector3], farbe: Color, nm: String) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE
	mm.mesh = quad
	mm.instance_count = orte.size()
	for i in orte.size():
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, orte[i]))
		# Laternen brennen verschieden hell, je nachdem, wie viel Laub davor steht
		var s := 1.0 if farbe.r > 1.0 else 0.25 + 1.5 * fposmod(orte[i].x * 0.731 + orte[i].z * 1.137, 1.0) ** 2
		mm.set_instance_custom_data(i, Color(farbe.r * s, farbe.g * s, farbe.b * s, farbe.a))
	var mi := MultiMeshInstance3D.new()
	mi.name = nm
	mi.multimesh = mm
	mi.material_override = _licht
	_fern(mi)
	return mi
