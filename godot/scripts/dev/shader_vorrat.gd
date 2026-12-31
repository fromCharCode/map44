extends SceneTree
## Baut assets/shader_vorrat.scn: je Shader des Spiels ein Knoten. Das Spiel lädt die Szene nie. Der Export übersetzt aber nur Shader vorab, die an
## Werkstoffen in Szenen hängen, und unsere laden zum größten Teil Skripte. Nach neuen Shadern oder Bauarten erneut ausführen:
##   godot --headless --path godot --script res://scripts/dev/shader_vorrat.gd

const ZIEL := "res://assets/shader_vorrat.scn"
const EXTRA := "res://assets/shader_extra.json"
const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")


func _dateien(d: String, r: Array) -> void:
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".gdshader"):
			r.append(d + "/" + f)
	for u in DirAccess.get_directories_at(d):
		_dateien(d + "/" + u, r)


func _init() -> void:
	var wurzel := Node3D.new()
	wurzel.name = "ShaderVorrat"
	var zahl := {}
	var dazu := func(n: Node, art: String) -> void:
		zahl[art] = int(zahl.get(art, 0)) + 1
		wurzel.add_child(n)
		n.owner = wurzel
	var liste: Array = []
	_dateien("res://shaders", liste)
	_dateien("res://assets", liste)
	liste.sort()
	var shader: Array = liste.map(func(p: String) -> Shader: return load(p))
	var d: Dictionary = {"texte": [], "bauarten": [], "teilchen": []}
	if FileAccess.file_exists(EXTRA):
		d = JSON.parse_string(FileAccess.get_file_as_string(EXTRA))
	for c: String in d["texte"]:
		var sh := Shader.new()
		sh.code = c
		shader.append(sh)
	for sh: Shader in shader:
		var m := ShaderMaterial.new()
		m.shader = sh
		match sh.get_mode():
			Shader.MODE_SPATIAL:
				var n := MeshInstance3D.new()
				n.material_override = m
				dazu.call(n, "Flächen")
			Shader.MODE_PARTICLES:
				var n := GPUParticles3D.new()
				n.emitting = false
				n.process_material = m
				dazu.call(n, "Teilchen")
			Shader.MODE_CANVAS_ITEM:
				var n := ColorRect.new()
				n.material = m
				dazu.call(n, "Oberfläche")
			Shader.MODE_SKY:
				var n := WorldEnvironment.new()
				n.environment = Environment.new()
				n.environment.sky = Sky.new()
				n.environment.sky.sky_material = m
				dazu.call(n, "Himmel")
	for b: Dictionary in WERKSTOFF_VORRAT.BAUARTEN + d["bauarten"]:
		var m: BaseMaterial3D = ORMMaterial3D.new() if b.has("orm") else StandardMaterial3D.new()
		for k: String in b:
			if k != "orm":
				m.set(k, bool(b[k]) if typeof(m.get(k)) == TYPE_BOOL else int(b[k]))
		var n := MeshInstance3D.new()
		n.material_override = m
		dazu.call(n, "Bauarten")
	for s: String in d["teilchen"]:
		var e: Dictionary = Marshalls.base64_to_variant(s)
		var m := ParticleProcessMaterial.new()
		for k: String in e:
			var w: Variant = e[k]
			if w is String and ClassDB.is_parent_class(w, "Resource"):
				w = ClassDB.instantiate(w)
			if w != null:
				m.set(k, w)
		var n := GPUParticles3D.new()
		n.emitting = false
		n.process_material = m
		dazu.call(n, "Teilchen")
	var ps := PackedScene.new()
	ps.pack(wurzel)
	print("Shadervorrat: %s, Fehler %d" % [zahl, ResourceSaver.save(ps, ZIEL, ResourceSaver.FLAG_COMPRESS)])
	wurzel.free()
	quit()
