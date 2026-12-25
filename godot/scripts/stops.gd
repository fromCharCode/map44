class_name Stops
extends Node3D
## Haltestellen einer Kachel (Pipeline: tools/stops.py -> city["stops"]): Bahnsteige (erhöht, Bordkante, Blinden-
## leitstreifen, Kollision), DVB-Masten mit Name und Linien, Wartehallen, Abfahrtsanzeiger (Departures) und Mülleimer.
## Aufbau im Kachel-Thread; Beschriftungen (Label3D) entstehen erst im Haupt-Thread und in Kameranähe (nahtexte.gd), Anzeiger werden alle
## paar Sekunden aktualisiert.

const DIR := "res://assets/models/stops/"
## Ersatz, solange die eigenen Modelle fehlen
const FALLBACK := {"dvb_mast": "", "wall_shelter": "res://assets/models/props/bus_stop.glb",
	"wall_shelter_long": "res://assets/models/props/bus_stop.glb", "dfi_large": "", "dfi_small": "", "stop_bin": "",
	"ticket_machine": ""}
## Haltestellen mit eigenem Bahnsteigdach: Name -> [Modell des Dachs, Leuchten darunter als [x, z, Höhe über dem Bahnsteig]].
## Die normalen Wartehallen entfallen dort, sobald das Modell vorhanden ist. Das Dach selbst stellt das Skript des Stadtteils auf
const ROOFED := {"Tharandter Straße": ["res://assets/models/loebtau/nord/zentralhaltestelle.glb", []]}
const VIS := {"dvb_mast": 220.0, "wall_shelter": 300.0, "wall_shelter_long": 300.0, "dfi_large": 220.0, "dfi_small": 160.0,
	"stop_bin": 120.0, "ticket_machine": 160.0}

static var _scenes := {}
static var _man := {}
static var _man_loaded := false
static var _mats := {}

var terrain: Terrain
var light_heads: Array[Vector3] = []       # LED-Leisten der Wartehallen, tile.gd gibt sie an den Laternenvorrat
var _label_specs: Array = []
var _dfi_specs: Array = []       # [Transform3D (Anzeigemitte), w, h, name, lines, pos2]
var _dfis := {}                  # Nummer in _dfi_specs -> [name, pos2, lines, [ [Label3D linie, Label3D ziel, Label3D min], usw. ] ], nur Tafeln in Kameranähe
var _dfi_neu: Array[int] = []    # Tafeln, die noch entstehen müssen
var _dfi_t := 0.0
var _near_t := 0.0


static func manifest() -> Dictionary:
	if not _man_loaded:
		_man_loaded = true
		var p := DIR + "MANIFEST.json"
		if FileAccess.file_exists(p):
			var j = JSON.parse_string(FileAccess.get_file_as_string(p))
			if j is Dictionary:
				_man = j
	return _man


static func scene(model: String) -> PackedScene:
	if _scenes.has(model):
		return _scenes[model]
	var p := DIR + model + ".glb"
	if not ResourceLoader.exists(p):
		p = String(FALLBACK.get(model, ""))
	var ps: PackedScene = load(p) if p != "" and ResourceLoader.exists(p) else null
	_scenes[model] = ps
	return ps


static func prewarm() -> void:
	for m in FALLBACK:
		scene(m)
	manifest()
	_rail_mesh_parts()


static var _rail_parts: Array = []      # [[Mesh, Transform3D relativ zur Modellwurzel], …] aus platform_rail.glb
static var _rail_loaded := false


static func _rail_mesh_parts() -> Array:
	if _rail_loaded:
		return _rail_parts
	_rail_loaded = true
	var ps := scene("platform_rail")
	if ps == null:
		return _rail_parts
	var root := ps.instantiate() as Node3D
	var stack: Array = [[root, Transform3D.IDENTITY]]
	while not stack.is_empty():
		var e: Array = stack.pop_back()
		var nd: Node = e[0]
		var xf: Transform3D = e[1]
		if nd is MeshInstance3D and (nd as MeshInstance3D).mesh != null:
			_rail_parts.append([(nd as MeshInstance3D).mesh, xf])
		for c in nd.get_children():
			if c is Node3D:
				stack.append([c, xf * (c as Node3D).transform])
	root.free()
	return _rail_parts


static func model_info(model: String) -> Dictionary:
	return manifest().get("models", {}).get(model + ".glb", {})


static func _anchor(model: String, key: String, def_pos: Vector3, def_size := Vector2(0.4, 0.15)) -> Dictionary:
	## Anker aus dem Manifest: {"pos": Vector3, "normal": Vector3, "w", "h", "found"}
	var a = model_info(model).get("anchors", {}).get(key, null)
	if a is Dictionary:
		var p: Array = a.get("position", [def_pos.x, def_pos.y, def_pos.z])
		var n: Array = a.get("normal", [0, 0, 1])
		var sz = a.get("size", null)
		var w := def_size.x
		var h := def_size.y
		if sz is Array and sz.size() >= 2:
			w = float(sz[0])
			h = float(sz[1])
		return {"pos": Vector3(float(p[0]), float(p[1]), float(p[2])), "normal": Vector3(float(n[0]), float(n[1]), float(n[2])),
			"w": w, "h": h, "found": true}
	return {"pos": def_pos, "normal": Vector3(0, 0, 1), "w": def_size.x, "h": def_size.y, "found": false}


func build(t: Terrain, data: Dictionary) -> void:
	terrain = t
	if data.is_empty():
		return
	_platforms(data.get("platforms", []))
	_prails(data.get("prails", []))
	for m in data.get("masts", []):
		_mast(m)
	# Fahrkartenautomat: je größerer Straßenbahn-Haltestelle (ab 4 Linien) einer, neben der ersten Wartehalle
	var big := {}
	for m in data.get("masts", []):
		if String(m[6]) == "tram" and String(m[5]).split(",", false).size() >= 4:
			big[String(m[4])] = true
	var roofs := {}
	for s in data.get("shelters", []):
		var own: Array = ROOFED.get(String(s[5]), [])
		var roofed := not own.is_empty() and ResourceLoader.exists(String(own[0]))
		if not roofed:
			_place(String(s[0]), float(s[1]), float(s[2]), float(s[3]), float(s[4]))
			_shelter_name(String(s[0]), float(s[1]), float(s[2]), float(s[3]), float(s[4]), String(s[5]))
		elif not roofs.has(s[5]):
			roofs[s[5]] = true
			for l: Array in own[1]:
				light_heads.append(Vector3(float(l[0]), float(s[4]) + float(l[2]), float(l[1])))
		var lp := _anchor(String(s[0]), "Anchor_Light", Vector3(0.0, 2.33, 0.0))
		if lp["found"] and not roofed:
			light_heads.append(Vector3(float(s[1]), float(s[4]) - 0.06, float(s[2])) + Basis(Vector3.UP, float(s[3])) * (lp["pos"] as Vector3))
		if big.get(String(s[5]), false):
			big[String(s[5])] = false
			var at := _anchor(String(s[0]), "Anchor_Ticket", Vector3.ZERO)
			if at["found"]:
				var tp: Vector3 = Basis(Vector3.UP, float(s[3])) * (at["pos"] as Vector3)
				_place("ticket_machine", float(s[1]) + tp.x, float(s[2]) + tp.z, float(s[3]), float(s[4]))
	for d in data.get("dfis", []):
		_dfi(d)
	for b in data.get("bins", []):
		_place("stop_bin", float(b[0]), float(b[1]), float(b[2]), float(b[3]))
	if not _label_specs.is_empty():
		Nahtexte.an(self, _label_specs, _schrift)
	set_process(not _dfi_specs.is_empty())


func _place(model: String, x: float, z: float, yaw: float, y: float) -> Node3D:
	var ps := scene(model)
	if ps == null:
		return null
	var n := ps.instantiate() as Node3D
	n.transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(x, y, z))
	var vr: float = VIS.get(model, 200.0)
	var stack: Array = [n]
	while not stack.is_empty():
		var c: Node = stack.pop_back()
		stack.append_array(c.get_children())
		if c is GeometryInstance3D:
			(c as GeometryInstance3D).visibility_range_end = vr
			(c as GeometryInstance3D).gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if c is MeshInstance3D:
			_fix_emit(c as MeshInstance3D)
	add_child(n)
	return n


static func _fix_emit(mi: MeshInstance3D) -> void:
	## Vitrinen/Anzeigen nachts beleuchtet (Material PosterEmit/DfiEmit: Emission dauerhaft schwach)
	if mi.mesh == null:
		return
	for i in mi.mesh.get_surface_count():
		var m := mi.mesh.surface_get_material(i) as StandardMaterial3D
		if m == null:
			continue
		var nm := String(m.resource_name)
		if nm.begins_with("PosterEmit") or nm.begins_with("ShelterLightEmit") or nm.begins_with("DfiEmit"):
			if not m.emission_enabled:
				m.emission_enabled = true
				m.emission = Color(1.0, 0.97, 0.9) if not nm.begins_with("DfiEmit") else Color(0.02, 0.02, 0.02)
				if nm.begins_with("PosterEmit"):
					# hinterleuchtetes Plakat: Emission = Bild (gedämpft, sonst überstrahlt es nachts zu Weiß)
					m.emission_texture = m.albedo_texture
					m.emission = Color(0.42, 0.41, 0.38)
					m.emission_energy_multiplier = 0.15
			if not Trams.emit_mats.has(m):
				Trams.emit_mats.append(m)       # nachts heller (Trams.set_night)


# --- Masten ------------------------------------------------------------------------------------------------
func _mast(m: Array) -> void:
	var x := float(m[0])
	var z := float(m[1])
	var yaw := float(m[2])
	var y := float(m[3])
	var name := String(m[4])
	var rows: Array = m[8] if m.size() > 8 else []
	if rows.is_empty():
		for l in String(m[5]).split(",", false):
			rows.append([l.strip_edges(), ""])
	var dfi := String(m[9]) if m.size() > 9 else ""
	var mast := _place("dvb_mast", x, z, yaw, y)
	var basis := Basis(Vector3.UP, yaw)
	var sign: Dictionary = model_info("dvb_mast").get("sign", {})
	var pitch := float(sign.get("row_pitch", 0.1))
	var nrows := mini(rows.size(), 7)
	if mast != null and (nrows > 1 or dfi != ""):
		# Fahne modular (MANIFEST sign.row_rule/footer_rule): Linienzeile je Linie vervielfachen, Fußzeile nachrücken
		var row := mast.find_child("LineRow", true, false) as Node3D
		var foot := mast.find_child("Footer", true, false) as Node3D
		if row != null:
			for i in range(1, nrows):
				var r2 := row.duplicate() as Node3D
				r2.position.y -= pitch * i
				row.get_parent().add_child(r2)
		if foot != null:
			foot.position.y -= pitch * (nrows - 1) + (float(sign.get("dfi_module_height", 0.28)) if dfi != "" else 0.0)
	for sfx in ["", "_Back"]:
		var an := _anchor("dvb_mast", "Anchor_Name" + sfx, Vector3(0.014, 2.822, 0.398), Vector2(0.54, 0.176))
		var ar := _anchor("dvb_mast", "Anchor_Row0" + sfx, Vector3(0.014, 2.682, 0.398), Vector2(0.54, 0.096))
		var nrm: Vector3 = an["normal"]
		var face := basis * Basis.looking_at(-nrm, Vector3.UP)
		var c0: Vector3 = Vector3(x, y, z) + basis * (an["pos"] + nrm * 0.004)
		_text_spec(name, Transform3D(face, c0), an["w"] * 0.94, an["h"] * 0.62, Color(0.06, 0.06, 0.06), 60.0)
		var rw: float = ar["w"]
		var rh: float = ar["h"]
		var right := face.x                     # Leserichtung auf dieser Seite
		for i in nrows:
			var r: Array = rows[i]
			var cr: Vector3 = Vector3(x, y, z) + basis * (ar["pos"] - Vector3(0, pitch * i, 0) + nrm * 0.004)
			# Nummer fett links (Feld ~0,14 m), Ziel rechts daneben, kleiner
			_text_spec(String(r[0]), Transform3D(face, cr + right * (-rw * 0.5 + 0.075)), 0.13, rh * 0.7, Color(0.04, 0.04, 0.04), 45.0)
			if String(r[1]) != "":
				_text_spec(String(r[1]), Transform3D(face, cr + right * (-rw * 0.5 + 0.165)), rw - 0.18, rh * 0.36,
					Color(0.08, 0.08, 0.08), 30.0, HORIZONTAL_ALIGNMENT_LEFT)
	if dfi != "" and mast != null:
		# LED-Modul unter den Linienzeilen (Manifest: position.y = stack_top_y - n*row_pitch)
		var top := float(sign.get("stack_top_y", 2.73)) - pitch * nrows
		var dy := top - float(model_info("dfi_small").get("default_position_y", 2.63))
		var mod := _place("dfi_small", x, z, yaw, y + dy)
		if mod != null:
			for sfx in ["", "_Back"]:
				var a := _anchor("dfi_small", "Anchor_Display" + sfx, Vector3(0.0155, 2.495, 0.398), Vector2(0.46, 0.19))
				var nrm: Vector3 = a["normal"]
				var face := basis * Basis.looking_at(-nrm, Vector3.UP)
				var c: Vector3 = Vector3(x, y + dy, z) + basis * (a["pos"] + nrm * 0.004)
				var dv := Vector2(float(m[10]), float(m[11])) if m.size() > 11 else Vector2.ZERO
				_dfi_specs.append([Transform3D(face, c), a["w"], a["h"], name, String(m[5]), Vector2(x, z), dv])


func _shelter_name(model: String, x: float, z: float, yaw: float, y: float, name: String) -> void:
	if name == "":
		return
	var basis := Basis(Vector3.UP, yaw)
	for sfx in ["", "_Back"]:
		var an := _anchor(model, "Anchor_Name" + sfx, Vector3(-0.9, 2.58, -0.742), Vector2(1.9, 0.13))
		if not an["found"] and sfx != "":
			continue
		var nrm: Vector3 = an["normal"] if an["found"] else Vector3(0, 0, -1)
		var face := basis * Basis.looking_at(-nrm, Vector3.UP)
		var c0: Vector3 = Vector3(x, y, z) + basis * (an["pos"] + nrm * 0.004)
		_text_spec(name, Transform3D(face, c0), an["w"] * 0.95, an["h"] * 0.8, Color(0.08, 0.08, 0.08), 80.0)


func _text_spec(txt: String, xf: Transform3D, w: float, h: float, col: Color, vis: float,
		align := HORIZONTAL_ALIGNMENT_CENTER) -> void:
	if txt == "":
		return
	# Schrift NICHT hier vermessen: diese Funktion läuft im Kachel-Thread, und der Textserver ist nicht threadsicher
	# (gleichzeitiges Zeichnen von HUD/Cockpit im Haupt-Thread ließ das Spiel abstürzen). Die Schriftgröße wird in
	# _process aus "_fit" bestimmt.
	_label_specs.append({"text": txt, "font_size": 64, "_fit": Vector2(w, h), "modulate": col, "outline_size": 0,
		"shaded": true, "double_sided": false, "alpha_cut": Label3D.ALPHA_CUT_DISCARD, "visibility_range_end": vis,
		"horizontal_alignment": align, "transform": xf})


# --- Abfahrtsanzeiger ------------------------------------------------------------------------------------------
func _dfi(d: Array) -> void:
	var model := String(d[0])
	var x := float(d[1])
	var z := float(d[2])
	var yaw := float(d[3])
	var y := float(d[4])
	var n := _place(model, x, z, yaw, y)
	if n == null:
		return
	var basis := Basis(Vector3.UP, yaw)
	for sfx in ["", "_Back"]:
		var a := _anchor(model, "Anchor_Display" + sfx, Vector3(0.083, 3.0, 0.63), Vector2(0.8, 0.7))
		if not a["found"]:
			continue
		var nrm: Vector3 = a["normal"]
		var face := basis * Basis.looking_at(-nrm, Vector3.UP)
		var c: Vector3 = Vector3(x, y, z) + basis * (a["pos"] + nrm * 0.006)
		var dv := Vector2(float(d[7]), float(d[8])) if d.size() > 8 else Vector2.ZERO
		_dfi_specs.append([Transform3D(face, c), a["w"], a["h"], String(d[5]), String(d[6]), Vector2(x, z), dv])


static func _mat(key: String, c: Color) -> StandardMaterial3D:
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.6
	_mats[key] = m
	return m


static func _tex_mat(tex: String, with_normal: bool) -> StandardMaterial3D:
	## Bodenplatten-Material aus assets/models/stops/<tex>.png (+ _n.png), erzeugt von make_stop_textures.py
	if _mats.has(tex):
		return _mats[tex]
	var m := StandardMaterial3D.new()
	m.roughness = 0.85
	m.albedo_color = Color(0.86, 0.86, 0.85)
	var p := DIR + tex + ".png"
	if ResourceLoader.exists(p):
		m.albedo_texture = load(p)
		if with_normal and ResourceLoader.exists(DIR + tex + "_n.png"):
			m.normal_enabled = true
			m.normal_texture = load(DIR + tex + "_n.png")
			m.normal_scale = 1.2
	_mats[tex] = m
	return m


func _make_dfi(spec: Array) -> Array:
	var xf: Transform3D = spec[0]
	var w: float = spec[1]
	var h: float = spec[2]
	var rows: Array = []
	var nrows := 6 if h > 0.5 else 3
	var rh := h / float(nrows)
	for i in nrows:
		var yv := h * 0.5 - rh * (i + 0.5)
		var row: Array = []
		for col in [[-w * 0.5 + w * 0.08, w * 0.14, HORIZONTAL_ALIGNMENT_CENTER], [-w * 0.5 + w * 0.17 + w * 0.29, w * 0.58, HORIZONTAL_ALIGNMENT_LEFT],
				[w * 0.5 - w * 0.11, w * 0.2, HORIZONTAL_ALIGNMENT_RIGHT]]:
			var lb := Label3D.new()
			lb.font_size = 48
			lb.pixel_size = rh * 0.62 / 48.0
			lb.modulate = LedSign.COLOR
			lb.outline_size = 0
			lb.shaded = false
			lb.double_sided = false
			lb.alpha_cut = Label3D.ALPHA_CUT_DISCARD
			lb.horizontal_alignment = col[2]
			lb.visibility_range_end = 60.0
			# Spaltenanker: links-/rechtsbündige Label3D haben ihren Ursprung an der linken/rechten Textkante
			var off := Vector3(float(col[0]), yv, 0.0)
			if col[2] == HORIZONTAL_ALIGNMENT_LEFT:
				off.x = -w * 0.5 + w * 0.17
			elif col[2] == HORIZONTAL_ALIGNMENT_RIGHT:
				off.x = w * 0.5 - w * 0.02
			lb.transform = Transform3D(xf.basis, xf.origin + xf.basis * off)
			add_child(lb)
			row.append(lb)
		rows.append(row)
	return [String(spec[3]), spec[5], String(spec[4]).replace(" ", "").split(",", false), rows,
		spec[6] if spec.size() > 6 else Vector2.ZERO, w]   # Tafelbreite (Zielspalte je Zeile aus der Minutenbreite)


func _update_dfis(welche: Array) -> void:
	for d in welche:
		var rows: Array = d[3]
		var dep := Departures.board(String(d[0]), d[1], d[2], rows.size(), d[4])
		if OS.has_environment("DRESDEN_TTDBG") and not dep.is_empty():
			print("TTDBG Tafel %s: %s" % [String(d[0]), str(dep)])
		if dep.is_empty() and OS.has_environment("DRESDEN_DFIDBG"):
			print("DFIDBG leer: ", d[0], " pos ", d[1], " linien ", d[2], " dir ", d[4], " built ", Departures._built,
				" idx ", Departures._idx.size(), " name ", Departures._entries(String(d[0]), d[1]).size())
		for i in rows.size():
			var r: Array = rows[i]
			if i < dep.size():
				(r[0] as Label3D).text = String(dep[i][0])
				# Minuten zuerst: das Ziel bekommt genau den Platz, der links davon frei bleibt
				var mt := Departures.fmt_min(float(dep[i][2]))
				(r[2] as Label3D).text = mt
				var dw: float = float(d[5])
				var max_w := dw * (0.98 - 0.17 - 0.04) - _text_w(mt, r[2] as Label3D)
				(r[1] as Label3D).text = _fit_text(String(dep[i][1]), r[1] as Label3D, max_w)
			else:
				for lb in r:
					(lb as Label3D).text = ""


static func _text_w(txt: String, lb: Label3D) -> float:
	return ThemeDB.fallback_font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, lb.font_size).x * lb.pixel_size


static func _fit_text(txt: String, lb: Label3D, max_w: float) -> String:
	## Ziel kürzen, bis es in die Spalte passt (sonst überlappt es die Minutenangabe)
	var t := txt
	if _text_w(t, lb) <= max_w:
		return t
	# erst den Zusatz nach dem Komma weglassen ("Radebeul Ost, Gleisschleife" -> "Radebeul Ost"), dann Zeichen
	var c := t.find(", ")
	if c > 2:
		t = t.substr(0, c)
	while t.length() > 3 and _text_w(t, lb) > max_w:
		t = t.trim_suffix(".")
		t = t.substr(0, t.length() - 1).strip_edges()
		while t.length() > 1 and ",;-/ ".contains(t[t.length() - 1]):
			t = t.substr(0, t.length() - 1)
		t += "."
	return t


static func _schrift(spec: Dictionary) -> Label3D:
	var lb := Label3D.new()
	if spec.has("_fit"):
		var fit: Vector2 = spec["_fit"]
		var sz := ThemeDB.fallback_font.get_string_size(String(spec["text"]), HORIZONTAL_ALIGNMENT_CENTER, -1, 64)
		spec["pixel_size"] = minf(fit.x / maxf(sz.x, 1.0), fit.y / maxf(sz.y, 1.0))
		spec.erase("_fit")
	for k in spec:
		lb.set(k, spec[k])
	return lb


## Abfahrtstafeln: Jede hat 18 Schriften. Sie entstehen auf 95 m Entfernung (zu sehen sind sie bis 60 m), jenseits von 130 m
## verschwinden sie wieder. Neue Tafeln füllen sich sofort, danach alle 4 s.
func _process(delta: float) -> void:
	_dfi_t -= delta
	_near_t -= delta
	if _near_t <= 0.0:
		_near_t = 0.5
		var cam := get_viewport().get_camera_3d()
		if cam == null:
			return
		var q := Vector2(cam.global_position.x, cam.global_position.z)
		_dfi_neu.clear()
		for i in _dfi_specs.size():
			var d := (_dfi_specs[i][5] as Vector2).distance_to(q)
			if _dfis.has(i):
				if d > 130.0:
					for r: Array in _dfis[i][3]:
						for lb: Label3D in r:
							lb.queue_free()
					_dfis.erase(i)
			elif d < 95.0:
				_dfi_neu.append(i)
	if not _dfi_neu.is_empty():
		var i: int = _dfi_neu.pop_back()
		_dfis[i] = _make_dfi(_dfi_specs[i])
		_update_dfis([_dfis[i]])
	if _dfi_t <= 0.0:
		_dfi_t = 4.0
		_update_dfis(_dfis.values())


# --- Schutzgitter an Haltestelleninseln (tools/platform_rails.py: [x, z, y, yaw] je 2-m-Segment) ------------------
func _prails(segs: Array) -> void:
	if segs.is_empty():
		return
	var parts := _rail_mesh_parts()
	if parts.is_empty():
		return
	# je Insel eine Gruppe (Segmente liegen hintereinander; Lücke > 3 m = neue Insel) -> gutes Culling
	var groups: Array = []
	var cur: Array = []
	var last := Vector2(INF, INF)
	for sg in segs:
		var p := Vector2(float(sg[0]), float(sg[1]))
		if not cur.is_empty() and p.distance_to(last) > 3.0:
			groups.append(cur)
			cur = []
		cur.append(sg)
		last = p
	if not cur.is_empty():
		groups.append(cur)
	var box := BoxShape3D.new()
	box.size = Vector3(2.0, 1.05, 0.12)
	for g in groups:
		var xfs: Array = []
		var body := StaticBody3D.new()
		for sg in g:
			var xf := Transform3D(Basis(Vector3.UP, float(sg[3])), Vector3(float(sg[0]), float(sg[2]), float(sg[1])))
			xfs.append(xf)
			var cs := CollisionShape3D.new()
			cs.shape = box
			cs.transform = xf.translated_local(Vector3(0, 0.52, 0))
			body.add_child(cs)
		for part in parts:
			var mm := MultiMesh.new()
			mm.mesh = part[0]
			RenderUtil.fill_multimesh(mm, xfs, part[1])
			var mmi := MultiMeshInstance3D.new()
			mmi.multimesh = mm
			mmi.visibility_range_end = 260.0
			mmi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mmi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
			add_child(mmi)
		add_child(body)


# --- Bahnsteige ------------------------------------------------------------------------------------------------
func _platforms(plats: Array) -> void:
	if plats.is_empty():
		return
	var top := SurfaceTool.new()
	var side := SurfaceTool.new()
	var tact := SurfaceTool.new()
	var band := SurfaceTool.new()        # helles Betonband (Bordstein + Platte) an der Bahnsteigkante
	for st in [top, side, tact, band]:
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var col := PackedVector3Array()
	for p in plats:
		var pts: Array = p["pts"]
		var h := float(p["h"])
		var n := pts.size()
		var v: Array = []
		for q in pts:
			v.append(Vector3(float(q[0]), float(q[2]), float(q[1])))
		var tris: Array = p["tris"]
		for i in range(0, tris.size(), 3):
			var a: Vector3 = v[int(tris[i])]
			var b: Vector3 = v[int(tris[i + 1])]
			var c: Vector3 = v[int(tris[i + 2])]
			var nn := (b - a).cross(c - a)
			if nn.y < 0.0:
				var tmp := b
				b = c
				c = tmp
			for q in [a, c, b]:
				top.set_normal(Vector3.UP)
				top.set_uv(Vector2(q.x, q.z) * 0.5)
				top.add_vertex(q)
				col.append(q)
		# Seitenflächen rundum (Bordstein), bis knapp unter Boden
		for i in n:
			var a: Vector3 = v[i]
			var b: Vector3 = v[(i + 1) % n]
			var ga := minf(terrain.height_at(a.x, a.z), a.y - h) - 0.06
			var gb := minf(terrain.height_at(b.x, b.z), b.y - h) - 0.06
			var a0 := Vector3(a.x, ga, a.z)
			var b0 := Vector3(b.x, gb, b.z)
			var nrm := (b - a).cross(Vector3.UP).normalized()
			var L := a.distance_to(b)
			var quad := [[a, Vector2(0, 0)], [b0, Vector2(L, h)], [a0, Vector2(0, h)],
					[a, Vector2(0, 0)], [b, Vector2(L, 0)], [b0, Vector2(L, h)]]
			# beidseitig (Umlaufsinn der Pipeline-Umrisse nicht garantiert)
			for sgn in [1.0, -1.0]:
				for k in 6:
					var q: Array = quad[k if sgn > 0.0 else 5 - k]
					side.set_normal(nrm * sgn)
					side.set_uv(q[1] * 2.0)
					side.add_vertex(q[0])
			for q in [a, b0, a0, a, b, b0]:
				col.append(q)
		# Leitstreifen (Rillenplatten) 0,30 m breit, 0,6 m hinter der Kante
		var edge: Array = p.get("edge", [])
		if edge.size() >= 2:
			var run := 0.0                  # Lauflänge entlang der Kante (Texturraster: Platten 0,30 m, Bordsteine 1 m)
			for i in edge.size() - 1:
				var a: Vector3 = v[int(edge[i])]
				var b: Vector3 = v[int(edge[i + 1])]
				var dirv := (b - a)
				dirv.y = 0.0
				if dirv.length() < 0.01:
					continue
				var inward := Vector3(-dirv.z, 0, dirv.x).normalized()
				# nach innen zeigt die Richtung zum Bahnsteiginneren (gegenüber liegender Umrisspunkt)
				var opp: Vector3 = v[n - 1 - int(edge[i])]
				if inward.dot(opp - a) < 0.0:
					inward = -inward
				var o0 := inward * 0.6
				var o1 := inward * 0.9
				var lift := Vector3(0, 0.006, 0)
				var q := [a + o0 + lift, b + o0 + lift, b + o1 + lift, a + o1 + lift]
				var seg_l := dirv.length()
				var quv := [Vector2(run / 0.3, 0.0), Vector2((run + seg_l) / 0.3, 0.0), Vector2((run + seg_l) / 0.3, 1.0),
						Vector2(run / 0.3, 1.0)]
				var e1 := inward * 0.40
				var lift2 := Vector3(0, 0.004, 0)
				var qb := [a + lift2, b + lift2, b + e1 + lift2, a + e1 + lift2]
				var tng := dirv.normalized()
				for k in [0, 2, 1, 0, 3, 2, 0, 1, 2, 0, 2, 3]:
					tact.set_normal(Vector3.UP)
					tact.set_tangent(Plane(tng, 1.0))
					tact.set_uv(quv[k])
					tact.add_vertex(q[k])
					band.set_normal(Vector3.UP)
					band.set_uv(Vector2(quv[k].x * 0.3, quv[k].y))
					band.add_vertex(qb[k])
				run += seg_l
	var mesh := ArrayMesh.new()
	top.commit(mesh)
	mesh.surface_set_material(0, TexLib.tri_material("sidewalk", 0.8))   # wie Gehweg im Gelände-Shader (×0,84)
	side.commit(mesh)
	mesh.surface_set_material(1, TexLib.tri_material("paving_sandstone", 0.78))
	tact.commit(mesh)
	if mesh.get_surface_count() > 2:
		mesh.surface_set_material(2, _tex_mat("platform_tactile", true))
	band.commit(mesh)
	if mesh.get_surface_count() > 3:
		mesh.surface_set_material(3, _tex_mat("platform_edge", false))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = RenderUtil.cell_range(700.0, RenderUtil.mesh_half(mesh))   # ein Netz je Kachel
	add_child(mi)
	if col.size() >= 3:
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var shp := ConcavePolygonShape3D.new()
		shp.set_faces(col)
		cs.shape = shp
		body.add_child(cs)
		add_child(body)
