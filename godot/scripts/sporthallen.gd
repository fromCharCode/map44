class_name Sporthallen
extends Node3D
## Sporthallen zum Betreten: JOYNEXT Arena (Eishockey) im Ostragehege und BallsportARENA (Handball) an der Weißeritzstraße. Dazu die Margon Arena
## an der Bodenbacher Straße, nur von außen: Das Gelände der Karte steigt in ihr von 0,8 auf 4,4 m, ein Hallenboden läge darunter.
## Die Modelle samt vorausgerechnetem Lampenlicht kommen aus tools/blender/sport/*.py. Sie ersetzen die Häuser der Karte.
##
## Innenraum und Sitze werden nur gezeichnet, solange die Kamera drinnen oder dicht an der Halle ist: Durch die offenen Türen sieht man sonst nichts,
## und von der Straße kostet die Halle so nicht mehr als eine Blechkiste.

const DIR := "res://assets/models/sport/"
const HALLEN: Array[Dictionary] = [
	{"kachel": Vector2i(410, 5656), "datei": "eishalle", "ort": Vector3(-535.0, 0.0, -1321.0), "winkel": 29.31, "weg": ["DESNATPU1000JQLf"], "grund": [-37.5, -78.0, 37.5, 85.5], "raum": [-29.3, -18.3, 29.3, 77.0, 15.0], "zugang": [18.5, 77.0, 27.5, 97.0], "dach": [[29.3, -1.0, -20.0, 37.0, 8.7, 78.0]],
		"kern": Vector3(0.0, 8.0, 26.0)},
	{"kachel": Vector2i(410, 5656), "datei": "ballsport", "ort": Vector3(-320.0, 0.0, -1016.0), "winkel": 30.08, "weg": ["DESNATP19o0005Xk"], "grund": [-26.8, -41.4, 48.0, 20.0], "raum": [-24.0, -38.0, 32.5, 13.4, 14.0], "tag": 1.5,
		"kern": Vector3(10.0, 6.0, -13.5)},
	{"kachel": Vector2i(416, 5652), "datei": "margon", "ort": Vector3(5452.2, 0.0, 3171.2), "winkel": 32.82, "weg": ["DESNATPU1000ItR3"], "grund": [-21.0, -17.0, 34.0, 82.0]},
]
const NAHE := 22.0                   # so weit vor der Wand wird der Innenraum eingeschaltet (m)
const STUFE := 260.0                 # ab hier genügt die Fernstufe der Hülle
const WEIT := 5200.0
const RAUM_TAG := 1.0                # Lampenlicht im Verhältnis zum Tageslicht: Eis und helle Wände erscheinen auch am Tag weiß
const RAUM_NACHT := 0.55
# Sitzfarben (sRGB) je Halle: Unterrang gemischt, Oberrang
const BLAU: Array[Color] = [Color(0.05, 0.20, 0.50), Color(0.07, 0.27, 0.60), Color(0.12, 0.36, 0.68), Color(0.04, 0.14, 0.38)]
const SCHWARZ := Color(0.085, 0.09, 0.10)

static var enabled := true
static var _mats := {}
static var _sitz: ArrayMesh = null
static var _schloss := Mutex.new()

var _innen: Array[GeometryInstance3D] = []
var _lampen: Array[OmniLight3D] = []
var _kasten: AABB
var _an := false
var _stand := -1.0
var _drin := false
var _tag := 1.0                      # Zuschlag bei Tag: Schwarze Decke und blauer Boden schlucken in der Ballsporthalle viel Licht
var _raum: Array = []                # Innenmaß [s0, t0, s1, t1, Höhe]


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var hier := Vector2i(tile.e_km, tile.n_km)
	if not enabled:
		return
	for e: Dictionary in HALLEN:
		if World.quitting or e["kachel"] != hier:
			continue
		var pfad: String = DIR + String(e["datei"]) + ".glb"
		var szene := (load(pfad) as PackedScene) if ResourceLoader.exists(pfad) else null
		if szene == null:
			push_warning("Sporthallen: %s fehlt, das Haus der Karte bleibt stehen" % e["datei"])
			continue
		var h := Sporthallen.new()
		h.name = "Sporthalle_" + String(e["datei"])
		h.position = e["ort"]
		h.rotation.y = -deg_to_rad(float(e["winkel"]))
		var root := szene.instantiate()
		_werkstoffe(noise)
		h._aufbauen(root, e)
		root.free()
		_grund_raeumen(tile.city, e)
		tile._mods.append(h)


static func _grund_raeumen(city: Dictionary, e: Dictionary) -> void:
	## Haus der Karte samt Teilen, dazu Bäume, Laternen und Kleinteile im Grundriss
	var weg: Array = e["weg"]
	city["buildings"] = (city["buildings"] as Array).filter(func(b: Dictionary) -> bool:
		var g := String(b.get("gid", ""))
		return not weg.any(func(w: String) -> bool: return g.begins_with(w)))
	var ort: Vector3 = e["ort"]
	var g: Array = e["grund"]
	var zu: Array = e.get("zugang", [])
	var laengs := Vector2.from_angle(deg_to_rad(float(e["winkel"])))
	var frei := func(p: Variant) -> bool:
		if not p is Array or (p as Array).size() < 2:
			return true
		var d := Vector2(float(p[0]) - ort.x, float(p[1]) - ort.z)
		var s := d.dot(laengs)
		var t := laengs.cross(d)
		if not zu.is_empty() and s > zu[0] and t > zu[1] and s < zu[2] and t < zu[3]:
			return false                                     # Bäume des Katasters direkt vor der Tür
		return s < g[0] or t < g[1] or s > g[2] or t > g[3]
	for k: String in ["trees", "parked", "props", "lamps"]:
		if city.get(k) is Array:
			city[k] = (city[k] as Array).filter(frei)


func _aufbauen(root: Node, e: Dictionary) -> void:
	var netze := {}
	for n in root.find_children("*", "MeshInstance3D", true, false):
		netze[String(n.name)] = (n as MeshInstance3D).mesh
	var huelle: AABB = (netze["nah"] as Mesh).get_aabb().merge((netze["fern"] as Mesh).get_aabb())
	_kasten = huelle
	var ab := STUFE + Vector2(huelle.size.x, huelle.size.z).length() * 0.5
	for s: Array in [["nah", 0.0, ab], ["fern", ab, WEIT]]:
		var mi := _netz(netze[s[0]] as Mesh, String(s[0]))
		mi.custom_aabb = huelle          # beide Stufen wechseln so bei derselben Entfernung
		mi.visibility_range_begin = s[1]
		mi.visibility_range_end = s[2]
	var body := StaticBody3D.new()
	body.name = "koerper"
	body.collision_layer = 1
	body.set_meta("kind", "landmark")
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(Ladetakt.flaechen(netze["kollision"] as Mesh))
	cs.shape = sh
	body.add_child(cs)
	add_child(body)
	if not netze.has("innen"):
		return
	var drin := _netz(netze["innen"] as Mesh, "innen")
	drin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # die Sonne kommt nur durch Türen, dafür sorgt schon die Hülle
	_innen.append(drin)
	_raum = e["raum"]
	_tag = float(e.get("tag", 1.0))
	_sitze(DIR + String(e["datei"]) + "_sitze.json")
	# Die Räume leuchten aus ihrem Werkstoff, die Spielfigur bliebe darin schwarz. Zwei Punktlichter ohne Schatten gelten nur ihr und
	# anderen Körpern, die Hallenwerkstoffe überspringen sie (light() in sport_innen.gdshader)
	for i in 2:
		var l := OmniLight3D.new()
		l.name = "figurlicht%d" % i
		l.omni_range = 70.0
		l.omni_attenuation = 0.35
		l.light_color = Color(1.0, 0.98, 0.95)
		l.light_specular = 0.3
		l.light_energy = 0.0
		l.shadow_enabled = false
		l.position = (e["kern"] as Vector3) + Vector3(-14.0 if i == 0 else 14.0, 4.0, 0.0)
		l.visible = false
		add_child(l)
		_lampen.append(l)
	var auf := OmniLight3D.new()
	auf.name = "aufhelllicht"
	auf.omni_range = 14.0
	auf.omni_attenuation = 0.6
	auf.light_color = Color(1.0, 0.98, 0.95)
	auf.light_specular = 0.0
	auf.shadow_enabled = false
	auf.visible = false
	add_child(auf)
	_lampen.append(auf)
	for g in _innen:
		g.visible = false
	_trocken(Vector3(_raum[0], -3.0, _raum[1]), Vector3(_raum[2], _raum[4], _raum[3]))
	for q: Array in e.get("dach", []):
		_trocken(Vector3(q[0], q[1], q[2]), Vector3(q[3], q[4], q[5]))


func _netz(m: Mesh, nm: String) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = m
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	for i in m.get_surface_count():
		var mat := m.surface_get_material(i)
		var k := String(mat.resource_name) if mat != null else ""
		if _mats.has(k):
			mi.set_surface_override_material(i, _mats[k] as Material)
		else:
			push_warning("Sporthallen: Werkstoff fehlt: %s" % k)
	add_child(mi)
	return mi


func _sitze(pfad: String) -> void:
	## Schalensitze als MultiMesh je Seite, damit der Rücken der Kamera nichts kostet. Farbe mal Lampenlicht steckt in der Exemplarfarbe
	if not FileAccess.file_exists(pfad):
		return
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(pfad))
	if not d is Dictionary:
		return
	var liste: Array = (d as Dictionary)["sitze"]
	var gruppen := {}
	for s: Array in liste:
		var k := int(s[5]) if int(s[5]) < 4 else (4 + (0 if float(s[0]) > 0.0 else 1))
		if not gruppen.has(k):
			gruppen[k] = []
		(gruppen[k] as Array).append(s)
	for k: int in gruppen:
		var teil: Array = gruppen[k]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = _sitz
		mm.instance_count = teil.size()
		for i in teil.size():
			var s: Array = teil[i]
			var p := Vector3(s[0], s[1], s[2])
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, float(s[3])), p))
			var h := float(posmod(int(p.x * 7.3) * 31 + int(p.z * 5.1) * 17 + i * 13, 101)) / 101.0
			var c := SCHWARZ if s.size() > 6 and int(s[6]) == 1 else (BLAU[int(h * 3.99)] if int(s[4]) == 0 else BLAU[1 if h < 0.7 else 0])
			if int(s[4]) == 1 and int(s[5]) == 0:
				c = SCHWARZ
			var l := pow(maxf(float(s[7]) if s.size() > 7 else 0.6, 0.0), 1.0 / 2.2)
			mm.set_instance_color(i, Color(c.r * l, c.g * l, c.b * l, 1.0))
		Ladetakt.viele(mm)
		var mi := MultiMeshInstance3D.new()
		mi.name = "sitze%d" % k
		mi.multimesh = mm
		mi.material_override = _mats["Innen"] as Material
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		_innen.append(mi)


func _trocken(a: Vector3, b: Vector3) -> void:
	## Kasten, in dem kein Regen fällt (env_manager.gd, Gruppe „trocken“), als Gegenecken in Hallenachsen
	var t := Node3D.new()
	t.name = "trocken"
	t.add_to_group("trocken")
	t.transform = Transform3D(Basis.from_scale(b - a), (a + b) * 0.5)
	add_child(t)


func _process(_delta: float) -> void:
	# Aufhelllicht dicht über der Kamera: Im Foyer stehen die Hallenlampen hinter der Figur, von vorn bliebe sie schwarz
	var cam := get_viewport().get_camera_3d()
	if cam != null:
		_lampen[2].global_position = cam.global_position + Vector3(0.0, 1.0, 0.0)


func _ready() -> void:
	set_process(false)                                      # läuft nur, solange die Kamera in der Halle ist
	if _innen.is_empty():
		return
	var t := Timer.new()
	t.wait_time = 0.2
	t.autostart = true
	t.timeout.connect(_schalten)
	add_child(t)
	_schalten()


func _schalten() -> void:
	## Fünfmal je Sekunde: Kamera nahe genug? Lampen nach Tageszeit
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var p := to_local(cam.global_position)
	var an := _kasten.grow(NAHE if not _an else NAHE + 4.0).has_point(p)
	if an != _an:
		_an = an
		_stand = -1.0                                # die Werkstoffe teilen sich beide Hallen, beim Betreten neu einstellen
		for g in _innen:
			g.visible = an
	if not an:
		_drin = false
		set_process(false)
		if _lampen[0].visible:
			for l in _lampen:
				l.visible = false
		return
	var drin: bool = p.x > float(_raum[0]) and p.z > float(_raum[1]) and p.x < float(_raum[2]) and p.z < float(_raum[3]) and p.y < float(_raum[4])
	if drin != _drin:
		_drin = drin
		set_process(drin)
	var nacht := clampf(Landmarks._night_last, 0.0, 1.0)
	var raum := lerpf(RAUM_TAG * _tag, RAUM_NACHT, nacht)
	for i in _lampen.size():
		_lampen[i].visible = drin
		_lampen[i].light_energy = raum * (1.5 if i < 2 else 0.7)
	if absf(raum - _stand) > 0.004:
		_stand = raum
		for nm: String in ["Innen", "Klar"]:
			(_mats[nm] as ShaderMaterial).set_shader_parameter("raum", raum)


static func _werkstoffe(noise: Texture2D) -> void:
	_schloss.lock()
	if _mats.is_empty():
		for k: Array in [["Innen", "sport_innen"], ["Huelle", "sport_huelle"], ["Klar", "sport_klar"]]:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/%s.gdshader" % k[1])
			m.set_shader_parameter("noise_tex", noise)
			_mats[k[0]] = m
		var f := ShaderMaterial.new()
		f.shader = load("res://shaders/haus_glas.gdshader")
		_mats["Fenster"] = f
		_sitz = _sitzschale()
	_schloss.unlock()


static func _sitzschale() -> ArrayMesh:
	## Schalensitz: Profil von der Vorderkante über Sitzfläche und Lehne, seitlich hochgezogen. z = nach hinten, y über der Stufe
	var profil: Array[Vector2] = [Vector2(-0.24, 0.36), Vector2(-0.22, 0.425), Vector2(-0.02, 0.405), Vector2(0.12, 0.43), Vector2(0.19, 0.60), Vector2(0.235, 0.80)]
	var quer: Array[Vector2] = [Vector2(-0.215, 0.035), Vector2(-0.14, 0.0), Vector2(0.14, 0.0), Vector2(0.215, 0.035)]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_color(Color(1.0, 1.0, 1.0, 14.0 / 31.0))
	st.set_uv2(Vector2(1.0, 0.0))
	var punkt := func(i: int, j: int) -> Vector3:
		# Hochgezogener Rand steht senkrecht auf dem Profil: unten nach oben, an der Lehne nach vorn
		var q := profil[i]
		var v := profil[mini(i + 1, 5)] - profil[maxi(i - 1, 0)]
		var n := Vector2(-v.y, v.x).normalized()
		return Vector3(quer[j].x, q.y + n.y * quer[j].y, q.x + n.x * quer[j].y)
	for i in 5:
		for j in 3:
			var a: Vector3 = punkt.call(i, j)
			var b: Vector3 = punkt.call(i, j + 1)
			var c: Vector3 = punkt.call(i + 1, j + 1)
			var d: Vector3 = punkt.call(i + 1, j)
			var n := (c - a).cross(d - b).normalized()
			for seite in 2:
				st.set_normal(n if seite == 0 else -n)
				for p: Vector3 in ([a, c, b, a, d, c] if seite == 0 else [a, b, c, a, c, d]):
					st.set_uv(Vector2(p.x, p.z))
					st.add_vertex(p)
	# Halter an der Stufe
	for x: float in [-0.12, 0.12]:
		var q: Array[Vector3] = [Vector3(x, 0.0, 0.20), Vector3(x, 0.0, 0.12), Vector3(x, 0.42, 0.05), Vector3(x, 0.42, 0.13)]
		for s in 2:
			st.set_color(Color(0.8, 0.8, 0.8, 15.0 / 31.0))
			st.set_normal(Vector3.RIGHT if s == 0 else Vector3.LEFT)
			for k: int in ([0, 1, 2, 0, 2, 3] if s == 0 else [0, 2, 1, 0, 3, 2]):
				st.set_uv(Vector2(q[k].z, q[k].y))
				st.add_vertex(q[k])
	return st.commit()
