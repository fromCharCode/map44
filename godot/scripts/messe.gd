class_name Messe
extends Node3D
## Messe Dresden und die Bauten des ehemaligen Schlachthofs im Ostragehege.
##
## Aufruf in tile.gd vor den Gebäuden: Häuser der Karte mit eigenem Modell entfallen, die übrigen bekommen ihr Aussehen aus aussehen.json (weißer Putz,
## Ziegeldach und Fensterformen nach Fotos, Schlüssel siehe FacadeVorgaben). Modelle: tools/blender/messe, Knoten <teil>_nah, _fern und _kollision.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/messe/"
const NAH := 95.0                # Abstand vom Rand des Bauteils, bis zu dem Laibungen und Sprossen stehen
const WEIT := 4500.0
const RASTER := 5.56             # Drehung des Hallenrasters gegen die Kartenachsen in Grad

## Die Kachelgrenze x = -1000 schneidet das Gelände: Foyer und Börse gehören zur westlichen Kachel. "nur": Teile des Modells.
## "grund": Grundflächen im Raster des Modells [links, oben, rechts, unten]. Die Baumliste der Karte stammt aus dem Oberflächenmodell und hielt auch
## Dachkanten und Oberlichter für Kronen, allein über den Messehallen 235 Mal. Bäume, geparkte Autos und Kleinteile darin entfallen.
## "trocken": Räume unter Dächern, in denen kein Regen fällt, als Gegenecken [x, y, z, x, y, z] im Raster des Modells.
## Eishalle und Ballsporthalle stehen in sporthallen.gd, das Spielfeld im Stadion baut sports.gd
const LISTE := [
	{"kachel": Vector2i(410, 5658), "datei": "messe_kern", "ort": Vector3(-960.0, 0.0, -2180.0), "winkel": RASTER,
		"nur": ["halle1", "halle2", "halle3", "halle4", "hof", "kopfnord", "kopfsued"], "weg": ["DESNATPU1000CoTx"],
		"grund": [[-62.0, -44.0, 28.0, 31.0], [-46.7, -112.6, 102.6, 73.9], [-89.6, 80.3, 33.7, 88.6], [-14.1, 88.0, -6.6, 104.6]]},
	{"kachel": Vector2i(408, 5658), "datei": "messe_kern", "ort": Vector3(-960.0, 0.0, -2180.0), "winkel": RASTER, "nur": ["foyer", "boerse"], "weg": ["DESNATP19o0005Y2"],
		"grund": [[-89.0, -49.5, -59.0, 30.0], [-89.6, 80.3, 33.7, 88.6], [-69.2, 88.0, -42.6, 106.5]],
		"trocken": [[-88.6, -2.5, -49.0, -60.0, 4.05, 29.5]]},
	{"kachel": Vector2i(410, 5658), "datei": "messe_bauten", "ort": Vector3(-960.0, 0.0, -2180.0), "winkel": RASTER, "nur": ["heizhaus"],
		"weg": ["DESNATPU1000GHdT", "DESNATPU1000Fx60", "DESNATPU1000G2ns", "DESNATPU1000DxCJ"], "grund": [[128.6, -28.8, 166.0, 9.6]]},
	{"kachel": Vector2i(408, 5658), "datei": "messe_bauten", "ort": Vector3(-960.0, 0.0, -2180.0), "winkel": RASTER, "nur": ["westnord", "westsued", "zelte"],
		"weg": ["DESNATPU1000HBOO", "DESNATPU1000B51G", "DESNATPU1000J4tx"], "grund": [[-240.0, -108.8, -120.2, -49.8], [-240.0, 27.4, -120.2, 103.0], [-369.0, -256.0, -317.0, -203.0], [-238.0, -242.0, -197.0, -201.0]],
		"trocken": [[-357.8, -2.5, -244.4, -327.8, 4.9, -214.4]]},
	{"kachel": Vector2i(410, 5658), "datei": "messe_amt", "ort": Vector3(-871.9, 0.0, -2053.92), "winkel": 70.71, "nur": ["verwaltung"],
		"weg": ["DESNATPU1000Dqvd"], "grund": [[-15.0, -7.1, 17.2, 9.6]]},
	{"kachel": Vector2i(408, 5658), "datei": "messe_amt", "ort": Vector3(-960.0, 0.0, -2180.0), "winkel": RASTER, "nur": ["pavillon"],
		"weg": ["DESNATPU1000GrRu"], "grund": [[-111.2, 14.2, -103.0, 36.7]], "trocken": [[-110.8, -2.8, 14.5, -103.1, 1.0, 36.4]]},
	{"kachel": Vector2i(410, 5656), "datei": "messe_sport", "ort": Vector3(-230.0, 0.0, -1200.0), "winkel": 28.6, "nur": ["spielfeld", "westkurve", "ostkurve", "kranz", "nordtribuene", "haupttribuene"],
		"weg": ["DESNATP1gB00018V", "DESNATP1gB00018T", "DESNATP1gB00018R", "DESNATP1gB00018P", "DESNATP1gB00018S", "DESNATPU1000Bxoe", "DESNATosm1172346826"],
		"grund": [[-73.0, -29.0, 46.0, -12.0], [-108.0, -12.0, 84.0, 85.0], [-121.0, 8.0, -107.0, 64.0], [-94.0, 85.0, 70.0, 124.0], [-62.0, 124.0, 44.0, 132.0],
			# Scheinbäume: Die Karte hat das Blechband des Kranzes im Höhenmodell für Baumkronen gehalten
			[84.0, 11.0, 92.0, 70.0], [69.0, 84.0, 81.0, 89.0], [49.0, -20.0, 63.0, -12.0], [-105.0, 83.0, -101.0, 87.0], [-96.0, 106.0, -93.0, 110.0],
			[-116.0, 74.0, -111.0, 79.0], [-123.0, 49.0, -120.0, 53.0], [-117.0, -2.0, -109.0, 9.0], [-94.0, -21.0, -78.0, -15.0]], "sitze": "sitze.json",
		"trocken": [[-60.9, -5.2, -26.5, 40.2, 5.4, -11.7], [-73.0, -4.5, 93.5, 47.5, 15.0, 109.2]]},
	{"kachel": Vector2i(410, 5656), "datei": "messe_sport", "ort": Vector3(-636.0, 0.0, -1410.0), "winkel": 28.45, "nur": ["dsc"], "weg": ["DESNATPU1000DQth"], "grund": [[-29.0, -59.8, 39.6, 60.5], [39.0, -59.8, 59.8, -10.6]]},
]
const KACHELN := [Vector2i(408, 5658), Vector2i(410, 5658), Vector2i(410, 5656)]

# Farben linear [hell, mittel, dunkel] für shaders/landmark_stone.gdshader, nach den Fotos von 2019 und 2023 (Putz gegen weiße Laibungen im selben Bild)
const STEIN := {
	"MessePutz": [[0.655, 0.610, 0.505], [0.585, 0.540, 0.440], [0.360, 0.330, 0.270], {"fuge": 0.0, "korn": 0.45, "ton": 0.0, "neu": 0.0, "wolken": 0.45, "fahnen": 0.16}],
	"MesseSockel": [[0.300, 0.262, 0.205], [0.235, 0.203, 0.158], [0.115, 0.100, 0.080], {"fuge": 0.006, "bosse": 0.0, "quader": Vector2(1.30, 0.55), "ton": 0.14, "neu": 0.0, "schar": 0.0, "fahnen": 0.12}],
	"MesseAltputz": [[0.430, 0.375, 0.290], [0.305, 0.258, 0.200], [0.135, 0.108, 0.085], {"fuge": 0.0, "korn": 0.8, "ton": 0.0, "neu": 0.0, "wolken": 1.0, "fahnen": 0.35}],
}

# Sitzfarben je Farbsatz (sRGB) mit ihrer Häufigkeit, nach den Fotos von 2024
const SITZFARBEN := {
	"MesseSitzG": [[Color(0.80, 0.81, 0.78, 0.0), 0.38], [Color(0.47, 0.65, 0.52, 0.0), 0.24], [Color(0.22, 0.38, 0.28, 0.0), 0.25], [Color(0.73, 0.67, 0.53, 0.0), 0.13]],
	"MesseSitzB": [[Color(0.15, 0.47, 0.67, 0.0), 0.56], [Color(0.14, 0.31, 0.49, 0.0), 0.26], [Color(0.47, 0.44, 0.37, 0.0), 0.18]],
}

static var enabled := not OS.has_environment("MAP44_OHNE_MESSE")      # aus nur für Vergleichsbilder
static var _mats := {}
static var _stuhl: ArrayMesh
static var _schloss := Mutex.new()


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var hier := Vector2i(tile.e_km, tile.n_km)
	if not enabled or not hier in KACHELN:
		return
	for e: Dictionary in LISTE:
		if World.quitting or e["kachel"] != hier:
			continue
		var modul := bauen(e, noise)
		if modul == null:
			continue
		var weg: Array = e["weg"]
		tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b: Dictionary) -> bool: return not _steht_in(String(b.get("gid", "")), weg))
		tile._mods.append(modul)
		_grund_raeumen(tile.city, e)
	aussehen(tile.city)


static func _grund_raeumen(city: Dictionary, e: Dictionary) -> void:
	var ort: Vector3 = e["ort"]
	var w := deg_to_rad(float(e["winkel"]))
	var laengs := Vector2(cos(w), sin(w))
	var frei := func(p: Variant) -> bool:
		if not p is Array or (p as Array).size() < 2:
			return true
		var d := Vector2(float(p[0]) - ort.x, float(p[1]) - ort.z)
		var s := d.dot(laengs)
		var t := laengs.cross(d)
		for r: Array in e["grund"]:
			if s > r[0] and t > r[1] and s < r[2] and t < r[3]:
				return false
		return true
	for k: String in ["trees", "parked", "props", "lamps"]:
		if city.get(k) is Array:
			city[k] = (city[k] as Array).filter(frei)
	# Sportanlagen der Karte: Aus "bleachers" baut das Spiel überdachte Tribünen, aus "stadiums" Flutlichtmasten. Am Stadion stünden sie zusätzlich
	# zum Modell, die weiße Rückwand der Westtribüne verdeckte es ganz. Der Rasen (Art 0) bleibt
	if not city.get("sports") is Dictionary:
		return
	var sport: Dictionary = city["sports"]
	for k: String in ["tracks", "bleachers"]:
		if sport.get(k) is Array:
			sport[k] = (sport[k] as Array).filter(frei)
	if sport.get("stadiums") is Array:
		sport["stadiums"] = (sport["stadiums"] as Array).filter(func(d: Dictionary) -> bool: return frei.call([d["x"], d["z"]]))
	if sport.get("pitches") is Array:
		sport["pitches"] = (sport["pitches"] as Array).filter(func(p: Array) -> bool: return int(p[0]) == 0 or frei.call([p[1], p[2]]))


static func _steht_in(gid: String, liste: Array) -> bool:
	## Gebäudeteile tragen die Kennung des Hauses mit angehängter Nummer
	for w: String in liste:
		if gid.begins_with(w):
			return true
	return false


static func aussehen(city: Dictionary) -> void:
	var pfad := DIR + "aussehen.json"
	if not FileAccess.file_exists(pfad):
		return
	var looks: Variant = JSON.parse_string(FileAccess.get_file_as_string(pfad))
	if not looks is Dictionary:
		return
	for b: Dictionary in city["buildings"]:
		# Teile eines Hauses tragen dessen Kennung mit angehängter Nummer
		var lk: Dictionary = (looks as Dictionary).get(String(b.get("gid", "")).get_slice("_", 0), {})
		if lk.is_empty():
			continue
		b["look"] = lk
		for k: String in ["style", "era", "wall"]:
			if lk.has(k):
				b[k] = "#" + String(lk[k]) if k == "wall" else lk[k]


static func bauen(e: Dictionary, noise: Texture2D) -> Messe:
	## Null, wenn das Modell fehlt oder nicht importiert ist: Dann bleiben die Häuser der Karte stehen
	var pfad: String = DIR + e["datei"] + ".glb"
	var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
	if szene == null:
		push_warning("Messe: %s fehlt, die Häuser der Karte bleiben stehen" % e["datei"])
		return null
	werkstoffe(noise)
	var modul := Messe.new()
	modul.name = String(e["datei"]).to_pascal_case()
	modul.position = e["ort"]
	modul.rotation.y = -deg_to_rad(float(e["winkel"]))
	var root := szene.instantiate()
	var sitze := {}
	if e.has("sitze"):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + String(e["sitze"])))
		if d is Dictionary:
			sitze = d
	modul.setzen(root, e["nur"], sitze)
	root.free()
	for q: Array in e.get("trocken", []):
		var von := Vector3(q[0], q[1], q[2])
		var bis := Vector3(q[3], q[4], q[5])
		var t := Node3D.new()
		t.name = "Trocken"
		t.add_to_group("trocken")
		t.transform = Transform3D(Basis.from_scale(bis - von), (von + bis) * 0.5)
		modul.add_child(t)
	return modul


func setzen(root: Node, nur: Array, sitze := {}) -> void:
	var teile := {}          # Teil -> {Stufe: Netz}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var k := String(n.name).rsplit("_", true, 1)
		if not nur.is_empty() and not k[0] in nur:
			continue
		if not teile.has(k[0]):
			teile[k[0]] = {}
		teile[k[0]][k[1]] = (n as MeshInstance3D).mesh
	for t: String in teile:
		var netze: Dictionary = teile[t]
		# Gemeinsame Hülle: visibility_range misst ab deren Mitte, so wechseln beide Stufen bei derselben Entfernung. Hallen sind bis 190 m lang,
		# deshalb zählt der Abstand vom Rand
		var huelle: AABB = (netze["nah"] as Mesh).get_aabb().merge((netze["fern"] as Mesh).get_aabb())
		var ab := NAH + Vector2(huelle.size.x, huelle.size.z).length() * 0.5
		for s: Array in [["nah", 0.0, ab], ["fern", ab, WEIT]]:
			var mi := MeshInstance3D.new()
			mi.name = "%s_%s" % [t, s[0]]
			mi.mesh = netze[s[0]]
			mi.custom_aabb = huelle
			mi.visibility_range_begin = s[1]
			mi.visibility_range_end = s[2]
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i)
				var nm := String(m.resource_name) if m != null else ""
				if _mats.has(nm):
					mi.set_surface_override_material(i, _mats[nm] as Material)
				else:
					push_warning("Messe: Werkstoff fehlt: %s" % nm)
			add_child(mi)
		if sitze.has(t):
			_sitzreihen(t, sitze[t], huelle, ab)
		if not netze.has("kollision"):
			continue
		var body := StaticBody3D.new()
		body.name = t + "_koerper"
		body.collision_layer = 1
		body.set_meta("kind", "landmark")
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(Ladetakt.flaechen(netze["kollision"] as Mesh))
		cs.shape = sh
		body.add_child(cs)
		add_child(body)


func _sitzreihen(t: String, liste: Array, huelle: AABB, bis: float) -> void:
	## Einzelne Sitzschalen als ein MultiMesh je Tribüne. In der Ferne zeigt die Schräge der Fernstufe dasselbe Farbmuster
	var farben: Array = SITZFARBEN[liste[0]]
	var zufall := RandomNumberGenerator.new()
	zufall.seed = hash(t)
	var puffer := PackedFloat32Array()
	var zahl := 0
	for r: Array in liste[1]:
		zahl += int(r[5])
	puffer.resize(zahl * 16)
	var o := 0
	var farbe: Color = farben[0][0]
	for r: Array in liste[1]:
		var a := Vector3(r[0], r[1], r[2])
		var b := Vector3(r[3], r[1], r[4])
		var l := (b - a).normalized()
		var n := int(r[5])
		for i in n:
			if zufall.randf() > 0.40:          # Auf den Fotos stehen oft zwei oder drei gleiche Sitze nebeneinander
				var w := zufall.randf()
				for f: Array in farben:
					farbe = f[0]
					w -= float(f[1])
					if w < 0.0:
						break
			var p := a.lerp(b, (i + 0.5) / n)
			# Zeilen der Matrix: x längs der Reihe, z nach hinten, weg vom Feld
			var z: Array[float] = [l.x, 0.0, -l.z, p.x, 0.0, 1.0, 0.0, p.y, l.z, 0.0, l.x, p.z, farbe.r, farbe.g, farbe.b, farbe.a]
			for k in 16:
				puffer[o + k] = z[k]
			o += 16
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _stuhl
	mm.instance_count = zahl
	mm.buffer = puffer
	var mi := MultiMeshInstance3D.new()
	mi.name = t + "_sitze"
	mi.multimesh = mm
	mi.material_override = _mats["MesseTafel"]
	mi.custom_aabb = huelle
	mi.visibility_range_end = bis
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(mi)


static func _stuhl_netz() -> ArrayMesh:
	## Sitzschale 44 cm breit: Sitzfläche mit Vorderkante, Lehne von vorn, oben und hinten
	var profil := [Vector2(-0.20, 0.36), Vector2(-0.22, 0.43), Vector2(0.17, 0.41), Vector2(0.25, 0.80), Vector2(0.29, 0.79), Vector2(0.21, 0.34)]      # (z, y)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in profil.size() - 1:
		var a: Vector2 = profil[i]
		var b: Vector2 = profil[i + 1]
		var n := Vector3(0.0, b.x - a.x, a.y - b.y).normalized()
		for e: Array in [[-0.22, a], [0.22, a], [0.22, b], [-0.22, a], [0.22, b], [-0.22, b]]:
			st.set_normal(n)
			st.set_color(Color.WHITE)
			st.set_uv(Vector2(e[0], (e[1] as Vector2).y))
			st.add_vertex(Vector3(e[0], (e[1] as Vector2).y, (e[1] as Vector2).x))
	return st.commit()


static func werkstoffe(noise: Texture2D) -> void:
	_schloss.lock()
	if _mats.is_empty():
		for nm: String in STEIN:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/landmark_stone.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(STEIN[nm][i][0], STEIN[nm][i][1], STEIN[nm][i][2]))
			for k: String in STEIN[nm][3]:
				m.set_shader_parameter(k, STEIN[nm][3][k])
			_mats[nm] = m
		var t := ShaderMaterial.new()
		t.shader = load("res://shaders/messe_tafel.gdshader")
		t.set_shader_parameter("noise_tex", noise)
		_mats["MesseTafel"] = t
		_stuhl = _stuhl_netz()
		# Ziegeldächer: derselbe Werkstoff wie auf den Kartenhäusern ringsum, den Ton trägt der Eckpunkt
		var dach := TexLib.get_shared("bld_roof") as ShaderMaterial
		if dach == null:
			var rm := ShaderMaterial.new()
			rm.shader = load("res://shaders/roof.gdshader")
			rm.set_shader_parameter("roof_alb", load("res://assets/textures/facade/roofs_alb.jpg"))
			rm.set_shader_parameter("roof_nrh", load("res://assets/textures/facade/roofs_nrh.jpg"))
			rm.set_shader_parameter("noise_tex", noise)
			dach = TexLib.shared_material("bld_roof", rm) as ShaderMaterial
		_mats["MesseZiegel"] = dach
		var g := ShaderMaterial.new()                # Scheiben mit Raum dahinter, derselbe Shader wie an den Häusern
		# In den Hallen liegen viele Meter beleuchteter Raum nebeneinander. Mit der Lampenstärke eines Ladens waren die Glaswände nachts reinweiß
		var glas: Shader = load("res://shaders/haus_glas.gdshader")
		g.shader = WERKSTOFF_VORRAT.eigener(glas.code.replace("(art == 0 ? 0.55 : 0.75)", "(art == 4 ? 0.15 : 0.75)")
			# Alte Sprossenfenster spiegeln je Feld etwas anders. Auf den großen Scheiben der Glaswände (COLOR.r 0,97) gab das ein graues Schachbrett
			.replace("art == 4 ? h21(floor(UV", "art == 4 && COLOR.r > 0.985 ? h21(floor(UV").replace("art == 4 ? 0.030 : 0.012", "art == 4 && COLOR.r > 0.985 ? 0.030 : 0.006"))
		_mats["GlasHaus"] = g
	_schloss.unlock()
