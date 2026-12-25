extends SceneTree
## Pflanzen-Studio (Entwickler): Bäume, Sträucher und Gras ohne Stadtaufbau, mit echtem Himmel, Wetter und Gelände.
##   godot --path . --resolution 1920x1080 -s res://scripts/dev/veg_studio.gd -- --cfg=<datei.json>[,<datei2.json>, …]
## Aufbau der Datei (alles optional, Reihenfolge fest):
##   {"pack_first": ["<ordner>", …], Zweig-, Rinden- und Graskarten (Eingang der Aufnahme)
##    "bake": "<ordner>",            Fernbaum-Ansichten aufnehmen (VegImpostor)
##    "bake_nur": ["linde_a", …],    nur diese Arten, Vorgabe alle
##    "exec": ["programm", "arg", …],  danach ausführen (tools/blender/veg_far_pack.py)
##    "pack": ["<ordner>", …],       Mip-Ketten zu Texture2DArrays verpacken (VegPack)
##    "tile": "410_5656",            Gelände, Bäume und Gras dieser Kachel (ohne Gebäude)
##    "hecken": [{…}, …],            Probehecken in dieser Kachel, Aufbau wie in park_gardens.gd
##    "wand": [[x, z, drehung°, breite, höhe], …],   helle Putzwände als Bezug für Farbmessungen (Drehung 0 = Fläche nach Süden)
##    "row": [[modell, stufe 0..2|"far", x, z, drehung°, maßstab], …],   einzelne Pflanzen auf ebener Fläche
##                                   ("zylinder" = grauer Vergleichskörper, Maßstab = Radius; "zylinder:<modell>" = derselbe
##                                   mit der Rinde des Modells; "stamm:<modell>" = nur die Rinde des Modells; siebter Eintrag
##                                   "grau" = Stoff des Vergleichskörpers oder [alt, neu, …] = Textersatz im Shader, auch
##                                   für ganze Pflanzen (Vorher und Nachher in einem Lauf);
##                                   "haus" = Quader von 60 x 12 m, Maßstab = Höhe)
##    "shots": [{"out": "/bild.png", "p": [x, y, z], "t": [x, y, z], "fov": 50, "time": 13.5, "weather": 0,
##               "frames": 40, "perf": 1, "par": {Shaderwert: Zahl oder [x, y]}}, …]}      mit "tile": y = Höhe über Gelände
##               in "shots" auch "baum": {Shaderwert: Zahl}, gilt für alle Baumstoffe des Spiels bis zur nächsten Änderung
##    "also": ["<datei.json>", …],   weitere Dateien im selben Lauf

var cfg := {}
var files := PackedStringArray()
var stage: Node3D                 # alles, was zu einer Datei gehört
var env_mgr: EnvManager
var cam: Camera3D
var terrain: Terrain
var tree_lod: TreeLOD
var cover: GroundCover
var stoffe: Array[ShaderMaterial] = []      # für "par"


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cfg="):
			files = a.substr(6).split(",")
	_all()


func _all() -> void:
	await process_frame
	EnvManager.register_globals()
	var i := 0
	while i < files.size():
		var f := files[i]
		i += 1
		cfg = JSON.parse_string(FileAccess.get_file_as_string(f))
		for more in cfg.get("also", []):
			files.append(String(more))
		stage = Node3D.new()
		root.add_child(stage)
		terrain = null
		cover = null
		await _run()
		stage.queue_free()
		await process_frame
	quit()


func _run() -> void:
	for d in cfg.get("pack_first", []):
		print(VegPack.pack(String(d)))
	if cfg.has("bake"):
		print(await VegImpostor.bake(root, String(cfg["bake"]), cfg.get("bake_nur", [])))
	if cfg.has("exec"):
		print("Aufruf: ", OS.execute(String(cfg["exec"][0]), PackedStringArray((cfg["exec"] as Array).slice(1))))
	for d in cfg.get("pack", []):
		print(VegPack.pack(String(d)))
	if not cfg.has("shots"):
		return
	var noise: ImageTexture = TexLib.noise_texture(512, 0.02, 3)
	if env_mgr == null:
		env_mgr = EnvManager.new()
		root.add_child(env_mgr)
		env_mgr.setup(noise)
		env_mgr.time_scale = 0.0
	cam = Camera3D.new()
	cam.near = 0.05
	cam.far = 6000.0
	stage.add_child(cam)
	cam.make_current()
	tree_lod = TreeLOD.new()
	stage.add_child(tree_lod)
	tree_lod.setup()
	tree_lod.set_quality(int(cfg.get("quality", 2)))
	if cfg.has("tile"):
		_tile(String(cfg["tile"]), noise)
	else:
		_plane()
	for r in cfg.get("row", []):
		_plant(r)
	for w in cfg.get("wand", []):
		_putzwand(w)
	while not tree_lod._jobs.is_empty():          # die Bäume einer Kachel entstehen im Arbeitsthread, unter Last dauert das Sekunden
		await process_frame
	var st := {"time": 13.5, "weather": 0}
	var first := true
	for s in cfg["shots"]:
		var dirty := first
		first = false
		for k in st:
			if s.has(k) and st[k] != s[k]:
				st[k] = s[k]
				dirty = true
		if dirty:
			env_mgr.set_time(float(st["time"]))
			env_mgr.set_weather(int(st["weather"]))
			env_mgr.snap_weather()
		for k in s.get("par", {}):
			var v = s["par"][k]
			for m in stoffe:
				m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
		for k in s.get("baum", {}):                 # Werte der Stoffe aus TreeModels, etwa für Bäume einer Kachel
			for m in TreeModels._near + [TreeModels._far]:
				(m as ShaderMaterial).set_shader_parameter(k, s["baum"][k])
		for m in stoffe:
			m.set_shader_parameter("sonne", env_mgr.sun.global_basis.z)
		cam.fov = float(s.get("fov", 50.0))
		var p := Vector3(s["p"][0], s["p"][1], s["p"][2])
		var t := Vector3(s["t"][0], s["t"][1], s["t"][2])
		if terrain != null:
			p.y += terrain.height_at(p.x, p.z)
			t.y += terrain.height_at(t.x, t.z)
		cam.look_at_from_position(p, t)
		tree_lod.focus = p
		if cover != null:
			cover.focus = p
		for i in int(s.get("frames", 40)) + (70 if dirty else 0):
			await process_frame
		if s.has("out"):
			var img := root.get_texture().get_image()
			if String(s["out"]).ends_with(".jpg"):
				img.convert(Image.FORMAT_RGB8)
				img.save_jpg(String(s["out"]), 0.9)
			else:
				img.save_png(String(s["out"]))
			print("Bild ", s["out"])
		if s.has("perf"):
			Engine.max_fps = 0
			for i in 20:
				await process_frame
			var t0 := Time.get_ticks_usec()
			for i in 60:
				await process_frame
			print("PERF %s Bild %.2f ms | %d Draws | %.2f Mio Dreiecke | VRAM %.0f MB" % [s.get("out", ""), (Time.get_ticks_usec() - t0) / 60000.0,
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6,
				Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
			Engine.max_fps = 30


func _tile(key: String, noise: ImageTexture) -> void:
	var dir := DataPaths.file("tiles/" + key + "/")
	var city: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "city.json"))
	terrain = Terrain.new()
	var pt := key.split("_")
	terrain.build(JSON.parse_string(FileAccess.get_file_as_string(dir + "terrain.json")), noise, dir, Tile.center_of(int(pt[0]), int(pt[1])))
	stage.add_child(terrain)
	var d := Dressing.new()               # nur Schlüssel für TreeLOD, bleibt leer
	d.tree_data = {}
	stage.add_child(d)
	var wege := RoadIndex.new()
	wege.build(city.get("roads", []))
	for t: Array in city.get("trees", []):       # wie dressing.gd; Plätze fehlen hier, die Bodenmaske entsteht erst mit den Straßen
		var hit := wege.nearest(t[0], t[1], 25.0)
		TreeModels.frei(t, INF if hit.is_empty() else Vector2(float(hit["px"]) - float(t[0]), float(hit["pz"]) - float(t[1])).length() - float(hit["road"]["width"]) * 0.5, terrain)
	tree_lod.start(d, city.get("trees", []), terrain)
	preload("res://scripts/park_beds.gd").build(stage, terrain)
	preload("res://scripts/park_gardens.gd").build(stage, terrain)
	if cfg.has("hecken"):
		preload("res://scripts/park_gardens.gd").hecken(stage, terrain, cfg["hecken"])
	cover = GroundCover.new()
	stage.add_child(cover)
	cover.add_terrain(terrain)
	GroundCover.add_gardens(cover._mats[terrain], terrain, city.get("allotments", {}))
	var al := Allotments.new()
	al.build(terrain, city.get("allotments", {}))
	stage.add_child(al)


func _plane() -> void:
	var g := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(900, 900)
	g.mesh = pm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.30, 0.34, 0.20)
	m.roughness = 1.0
	g.material_override = m
	stage.add_child(g)


func _plant(r: Array) -> void:
	var nm := String(r[0])
	var k := float(r[5]) if r.size() > 5 else 1.0
	if nm.begins_with("zylinder:") or nm.begins_with("stamm:"):
		_probe(nm.get_slice(":", 0), nm.get_slice(":", 1), r, k)
		return
	if nm == "haus":
		var bm := BoxMesh.new()
		bm.size = Vector3(60.0, k, 12.0)
		bm.material = _grau()
		var h := MeshInstance3D.new()
		h.mesh = bm
		h.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(float(r[4]))), Vector3(r[2], k * 0.5, r[3]))
		stage.add_child(h)
		return
	if nm == "zylinder":
		# Vergleichskörper für die Lichtseite: 4 m hoch, Radius = Maßstab
		var cy := CylinderMesh.new()
		cy.top_radius = k
		cy.bottom_radius = k
		cy.height = 4.0
		cy.material = _grau()
		var c := MeshInstance3D.new()
		c.mesh = cy
		c.position = Vector3(r[2], 2.0, r[3])
		stage.add_child(c)
		return
	var xf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(r[4]))).scaled(Vector3.ONE * k), Vector3(r[2], 0, r[3]))
	if str(r[1]) == "far":
		var m := TreeModels.far_material().duplicate() as ShaderMaterial
		m.set_shader_parameter("band", Vector4(-2, -1, 1e6, 2e6))
		m.set_shader_parameter("shadow_band", Vector2(0, 1e6))
		if r.size() > 6:
			m = _ersatz(m, r[6])
		stoffe.append(m)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = TreeModels._far_quad
		RenderUtil.fill_multimesh(mm, [xf], Transform3D.IDENTITY, [], [Color(TreeModels.TREES.find(nm), 0, 0, 0)])
		var i := MultiMeshInstance3D.new()
		i.multimesh = mm
		i.material_override = m
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		i.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		stage.add_child(i)
		# Schatten wie im Spiel als eigener Knoten mit der Tiefe der Krone. Würfe ihn das Viereck selbst, stünde eine harte
		# Schattenkante quer durch die Krone, die es im Spiel nicht gibt
		var sm := TreeModels._far_schatten.duplicate() as ShaderMaterial
		sm.set_shader_parameter("shadow_band", Vector2(0, 1e6))
		var sh := MultiMeshInstance3D.new()
		sh.multimesh = mm
		sh.material_override = sm
		sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		sh.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		stage.add_child(sh)
		return
	var mi := MeshInstance3D.new()
	mi.mesh = TreeModels.raw_lods(nm)[int(r[1])]
	mi.material_override = TreeModels.solid_material()
	if nm in TreeModels.BODEN:
		mi.material_override = TreeModels.boden_material(int(r[1])).duplicate()
		(mi.material_override as ShaderMaterial).set_shader_parameter("band", Vector4(0, 0, 1e6, 1e6))
	elif nm in TreeModels.SHRUBS:
		mi.material_override = TreeModels.shrub_material(0).duplicate()
		(mi.material_override as ShaderMaterial).set_shader_parameter("band", Vector4(0, 0, 1e6, 1e6))
		(mi.material_override as ShaderMaterial).set_shader_parameter("shadow_band", Vector2(0, 1e6))
		(mi.material_override as ShaderMaterial).set_shader_parameter("luecke", 0.0)
	if r.size() > 6:
		mi.material_override = _ersatz(mi.material_override, r[6])
	if not stoffe.has(mi.material_override):
		stoffe.append(mi.material_override)
	mi.transform = xf
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED        # wie im Spiel: in SDFGI gerastert verdunkelte sich die Krone selbst
	stage.add_child(mi)


## Heller Kalkputz wie an vielen Dresdner Fassaden: Dagegen lassen sich Laub und Rasen genauso messen wie in einem Foto
func _putzwand(w: Array) -> void:
	var bm := BoxMesh.new()
	bm.size = Vector3(w[3], w[4], 0.3)
	var putz := StandardMaterial3D.new()
	putz.albedo_color = Color(0.80, 0.78, 0.74)
	putz.roughness = 0.95
	bm.material = putz
	var mi := MeshInstance3D.new()
	mi.mesh = bm
	var fuss: float = terrain.height_at(w[0], w[1]) if terrain != null else 0.0
	mi.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(w[2])), Vector3(w[0], fuss + float(w[4]) * 0.5, w[1]))
	stage.add_child(mi)


func _grau() -> StandardMaterial3D:
	var grau := StandardMaterial3D.new()
	grau.albedo_color = Color(0.42, 0.40, 0.37)
	grau.roughness = 0.95
	return grau


## Stoff mit geändertem Shadertext: paare = [alt, neu, alt, neu, …]
func _ersatz(stoff: ShaderMaterial, paare: Array) -> ShaderMaterial:
	var m := stoff.duplicate() as ShaderMaterial
	var sh := Shader.new()
	var code := m.shader.code
	for i in range(0, paare.size(), 2):
		if not code.contains(String(paare[i])):
			printerr("ERROR Textersatz greift nicht: ", paare[i])
		code = code.replace(String(paare[i]), String(paare[i + 1]))
	sh.code = code
	m.shader = sh
	return m


## Gegenprobe fürs Licht an der Rinde: Netz und Stoff lassen sich getrennt gegen den Vergleichskörper tauschen
func _probe(art: String, modell: String, r: Array, k: float) -> void:
	var a := (TreeModels.raw_lods(modell)[int(r[1])] as Mesh).surface_get_arrays(0)
	var uv2: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var rinde := PackedInt32Array()
	for i in range(0, idx.size(), 3):
		if uv2[idx[i]].x > 63.5:
			rinde.append_array([idx[i], idx[i + 1], idx[i + 2]])
	var pos := Vector3(r[2], 0, r[3])
	if art == "stamm":
		a[Mesh.ARRAY_INDEX] = rinde
	else:
		var schicht := uv2[rinde[0]].x
		var cy := CylinderMesh.new()
		cy.top_radius = k
		cy.bottom_radius = k
		cy.height = 4.0
		cy.radial_segments = 48
		var c := cy.get_mesh_arrays()
		a = []
		a.resize(Mesh.ARRAY_MAX)
		for s in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_INDEX]:
			a[s] = c[s]
		var n := (c[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
		var u := PackedVector2Array()
		var u2 := PackedVector2Array()
		var col := PackedColorArray()
		for i in n:
			var q: Vector2 = c[Mesh.ARRAY_TEX_UV][i]
			u.append(Vector2(q.x * 3.0, q.y * 4.0))
			u2.append(Vector2(schicht, 0.08))
			col.append(Color(0.7, 0.5, 0.0, 0.0))
		a[Mesh.ARRAY_TEX_UV] = u
		a[Mesh.ARRAY_TEX_UV2] = u2
		a[Mesh.ARRAY_COLOR] = col
		pos.y = 2.0
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	var mi := MeshInstance3D.new()
	mi.mesh = am
	mi.position = pos
	mi.material_override = TreeModels.solid_material()
	if r.size() > 6:
		if r[6] is Array:
			mi.material_override = _ersatz(TreeModels.solid_material(), r[6])
		else:
			mi.material_override = _grau()
	stage.add_child(mi)
