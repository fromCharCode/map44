class_name GroundCover
extends Node3D
## Bodenbewuchs um die Kamera.
##
## 1. Gras: 8-m-Felder mit einem gemeinsamen Netz aus Halmkarten; Art, Dichte, Höhe und Farbe bestimmt
##    shaders/grass.gdshader aus den Karten der Kachel. Hier wird nur gewählt, welche Felder da sind und wie dicht ihr
##    Netz ist. Früher standen einzelne Büschel als Modelle auf glattem Boden.
## 2. Unterholz: Zellen à 16 m mit Sträuchern, Farn, Totholz, Steinen, deterministisch je Zelle (gleiche Pflanzen an
##    gleicher Stelle beim Wiederkommen). Grundlage: Terrain.cover (R Wiese, G Wald, B frei).

const CELL := 16.0
const RADIUS := 112.0
const BUILD_PER_FRAME := 6
## Mikrosekunden je Bild für neue Grasfelder und ebenso viele für Unterholz. Nach einem Ortswechsel hielten beide das Bild sonst 10 bis 63 ms an
const JE_BILD := 1500
const FIELD := 8.0
const GRUPPE := 40.0              # Raster der Gebüschgruppen auf den Elbwiesen
const CARDS_PER_FIELD := 5200
## Anteil der Karten je Netzstufe (nach Rang sortiert, die dünneren Stufen sind Teilmengen). Die doppelte Dichte gilt nur für
## kurzen Rasen bis 8 m vor der Kamera auf der Stufe „hoch“
const DENSITY := [2.0, 1.0, 0.5, 0.25, 0.11, 0.045]
## Modelle mit fester Sichtweite
const MODELS := {"deadwood": 70.0, "stump": 60.0, "rock_small": 80.0, "heather": 50.0}

var terrains: Array = []          # Terrain-Knoten der geladenen Kacheln
var focus := Vector3.ZERO
var enabled := true
var built := 0
var placed := 0
var _cells := {}                  # Vector2i -> Node3D
var _queue: Array = []
var _timer := 0.0
var _mats := {}                   # Terrain -> ShaderMaterial
var _aue := {}                    # Terrain -> Image (R Auwiese, G Zieranlage, B Abstand zum Wasser, 8 m je Bildpunkt) oder null
static var _hof_data = null       # Rasenfelder angelegter Höfe, siehe _hoefe()
static var _aue_data := {}        # Kachel -> PNG als Base64 (tools/elbwiesen.py)
var _meshes: Array[ArrayMesh] = []
var _fields := {}                 # Vector2i -> [MeshInstance3D oder null, hohe Wiese?]
var _pool: Array[MeshInstance3D] = []
var _last := Vector2(1e9, 0)
var _feld_i := 0                  # Stand des laufenden Durchgangs in _feld_folge
var _feld_folge: Array[Vector2i] = []     # Felder um die Kamera, die nächsten zuerst
var _feld_auge := Vector2.ZERO    # Kamera zu Beginn des Durchgangs
var _feld_radius := 0.0
var _quality := -1


func add_terrain(t: Terrain) -> void:
	if t == null or t.cover == null or terrains.has(t):
		return
	terrains.append(t)
	_mats[t] = _field_material(t)
	_last = Vector2(1e9, 0)
	# Was vor dem Laden der Kachel eingestuft wurde (Spielstart, Ortswechsel), gilt als leer: neu bewerten
	for k in _cells.keys():
		if t.contains((k.x + 0.5) * CELL, (k.y + 0.5) * CELL):
			(_cells[k] as Node).queue_free()
			_cells.erase(k)
	for k in _fields.keys():
		if _fields[k][2] == null:
			_drop_field(k)


## Ergänzte Häuser (facade_parts.gd) aus dem Bewuchsbild nehmen: Die Karte kannte sie nicht und führt ihre Grundfläche meist als
## Wald. Ohne das stünden Farn, Sträucher und Brennnesseln im Haus. Läuft im Kachel-Thread, bevor die Kachel erscheint.
## boden: je Haus [Außenring, Hof, …] mit Punkten [x, z]. Höfe bleiben frei, weil jede Zeile zwischen Ein- und Austritt füllt
## wert: neuer Bewuchs der Fläche (R Wiese, G Wald, B frei); Vorgabe: hier wächst nichts
static func haeuser_sperren(t: Terrain, boden: Array, wert := Color(0, 0, 0)) -> void:
	if t == null or t.cover == null:
		return
	var n := t.cover.get_width()
	var m := n / t.world_size                  # Bildpunkte je Meter
	var ox := t.center.x - t.world_size * 0.5
	var oz := t.center.y - t.world_size * 0.5
	for haus: Array in boden:
		var lo := INF
		var hi := -INF
		for q: Array in haus[0]:
			lo = minf(lo, (float(q[1]) - oz) * m)
			hi = maxf(hi, (float(q[1]) - oz) * m)
		# zwei Abtastzeilen je Bildpunkt, damit an der Wand kein halber Meter frei bleibt
		for i in range(maxi(int(lo * 2.0), 0), mini(int(hi * 2.0) + 1, n * 2)):
			var z := (i + 0.5) * 0.5
			var xs := PackedFloat32Array()
			for ring: Array in haus:
				for j in ring.size():
					var a: Array = ring[j]
					var b: Array = ring[(j + 1) % ring.size()]
					var az := (float(a[1]) - oz) * m
					var bz := (float(b[1]) - oz) * m
					if (az <= z) != (bz <= z):
						xs.append((lerpf(float(a[0]), float(b[0]), (z - az) / (bz - az)) - ox) * m)
			xs.sort()
			for j in range(0, xs.size() - 1, 2):
				var x0 := maxi(int(xs[j]), 0)
				var x1 := mini(int(xs[j + 1]), n - 1)
				if x1 >= x0 and xs[j + 1] > 0.0:
					t.cover.fill_rect(Rect2i(x0, i / 2, x1 - x0 + 1, 1), wert)


func remove_terrain(t: Terrain) -> void:
	terrains.erase(t)
	_mats.erase(t)
	_aue.erase(t)
	# Zellen dieser Kachel entfernen (werden bei Bedarf mit der neuen Kachel neu gebaut)
	for k in _cells.keys():
		if t.contains((k.x + 0.5) * CELL, (k.y + 0.5) * CELL):
			(_cells[k] as Node).queue_free()
			_cells.erase(k)
	for k in _fields.keys():
		if t.contains((k.x + 0.5) * FIELD, (k.y + 0.5) * FIELD):
			_drop_field(k)


func _terrain_at(x: float, z: float) -> Terrain:
	for t in terrains:
		if is_instance_valid(t) and (t as Terrain).contains(x, z):
			return t
	return null


func _process(delta: float) -> void:
	if not enabled:
		if not _fields.is_empty():
			for k in _fields.keys():
				_drop_field(k)
			_last = Vector2(1e9, 0)
		return
	if terrains.is_empty():
		return
	var cam := get_viewport().get_camera_3d()
	var eye := cam.global_position if cam != null else focus
	for t in _mats:
		(_mats[t] as ShaderMaterial).set_shader_parameter("cam_pos", eye)
	_timer -= delta
	if _timer <= 0.0:
		_timer = 0.2
		_update_set()
		if Vector2(eye.x, eye.z).distance_to(_last) > 1.5:
			if _feld_i >= _feld_folge.size():          # sonst läuft noch ein Durchgang, der nächste beginnt danach
				_last = Vector2(eye.x, eye.z)
				_update_fields(eye)
	_felder_weiter()
	var n := 0
	var t0 := Time.get_ticks_usec()
	while n < BUILD_PER_FRAME and not _queue.is_empty() and (n == 0 or not Ladetakt.an or Time.get_ticks_usec() - t0 < JE_BILD):
		var k: Vector2i = _queue.pop_front()
		if not _cells.has(k):
			_build_cell(k)
			n += 1


# --- Gras ---------------------------------------------------------------------------------------------------------

func _field_material(t: Terrain) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/grass.gdshader")
	m.set_shader_parameter("grass_col", TreeModels.tex("veg_grass_col"))
	for p in ["heightmap", "splat0", "splat1", "surf_tex", "ortho", "noise_tex", "albedo_arr", "world_size", "tile_center", "tunnel_tex", "has_tunnel"]:
		m.set_shader_parameter(p, t.material.get_shader_parameter(p))
	if _aue_data.is_empty():
		_aue_data = JSON.parse_string(FileAccess.get_file_as_string(TreeModels.DIR + "elbwiesen.json"))
	var img: Image = null
	var key := Tile.key_at(t.center.x, t.center.y)
	if _aue_data.has(key):
		img = Image.new()
		img.load_png_from_buffer(Marshalls.base64_to_raw(_aue_data[key]))
	_aue[t] = img
	m.set_shader_parameter("aue_tex", ImageTexture.create_from_image(img if img != null else Image.create_empty(1, 1, false, Image.FORMAT_RGB8)))
	_add_hof(m, t)
	var tile := t.get_parent() as Tile
	if tile != null:
		add_gardens(m, t, tile.city.get("allotments", {}))
	return m


## Angelegte Höfe mit gebautem Boden (Zwingerhof): Rasen nur in den eingezeichneten Feldern (rasenfelder.json), im übrigen
## Hof wächst nichts. Je Hof eine flache Rasenfläche, davor kurze Halme.
func _add_hof(m: ShaderMaterial, t: Terrain) -> void:
	for hof in _hoefe():
		var r: Rect2 = hof["rect"]
		if not t.contains(r.get_center().x, r.get_center().y):
			continue
		m.set_shader_parameter("feld_tex", hof["tex"])
		m.set_shader_parameter("feld_rect", Vector4(r.position.x, r.position.y, 1.0 / r.size.x, 1.0 / r.size.y))
		m.set_shader_parameter("feld_y", float(hof["hoehe"]))
		var pm := PlaneMesh.new()
		pm.size = r.size
		var mat := ShaderMaterial.new()
		mat.shader = load("res://shaders/rasenfeld.gdshader")
		for p in ["albedo_arr", "rh_arr", "noise_tex"]:
			mat.set_shader_parameter(p, t.material.get_shader_parameter(p))
		mat.set_shader_parameter("feld_tex", hof["tex"])
		var mi := MeshInstance3D.new()
		mi.mesh = pm
		mi.material_override = mat
		mi.position = Vector3(r.get_center().x, float(hof["hoehe"]), r.get_center().y)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = 900.0
		t.add_child(mi)


static func _hoefe() -> Array:
	if _hof_data == null:
		_hof_data = []
		var f := TreeModels.DIR + "rasenfelder.json"
		if FileAccess.file_exists(f):
			for q in JSON.parse_string(FileAccess.get_file_as_string(f)):
				var img := Image.new()
				img.load_png_from_buffer(Marshalls.base64_to_raw(q["png"]))
				_hof_data.append({"rect": Rect2(q["ort"][0], q["ort"][1], q["ort"][2], q["ort"][3]), "hoehe": q["hoehe"], "tex": ImageTexture.create_from_image(img)})
	return _hof_data


static func add_gardens(m: ShaderMaterial, t: Terrain, data: Dictionary) -> void:
	if not t.has_meta("garten"):
		gaerten_malen(t, data)
	if t.has_meta("garten"):
		m.set_shader_parameter("garden_tex", t.get_meta("garten"))
		m.set_shader_parameter("has_garden", true)


static func gaerten_malen(t: Terrain, data: Dictionary) -> void:
	## Kleingärten: Rasen kurz, auf Beeten, Wegen und unter Lauben gar kein Gras (1 m je Bildpunkt, nur Kacheln mit Gärten).
	## Im Spiel schon im Kachelfaden (tile.gd): Auf dem Hauptfaden hielt das Malen das Bild 25 bis 65 ms an
	if (data.get("huts", []) as Array).is_empty() and (data.get("beds", []) as Array).is_empty():
		return
	var n := int(t.world_size)
	var img := Image.create_empty(n, n, false, Image.FORMAT_R8)
	var o := Vector2(t.center.x - t.world_size * 0.5, t.center.y - t.world_size * 0.5)
	for k in ["huts", "beds", "glass"]:
		for h in data.get(k, []):
			img.fill_rect(Rect2i(int(h[0] - o.x) - 11, int(h[1] - o.y) - 11, 23, 23), Color(0.5, 0, 0))
	for h in data.get("hedges", []):
		img.fill_rect(Rect2i(int((h[0] + h[2]) * 0.5 - o.x) - 6, int((h[1] + h[3]) * 0.5 - o.y) - 6, 13, 13), Color(0.5, 0, 0))
	for h in data.get("huts", []):
		_strip(img, Vector2(h[0], h[1]) - o, float(h[3]), float(h[4]) * 0.5, float(h[5]) * 0.5)
	for h in data.get("beds", []):
		_strip(img, Vector2(h[0], h[1]) - o, float(h[2]), float(h[4]) * 0.5, float(h[3]) * 0.5)
	for ln in data.get("lanes", []):
		for i in (ln as Array).size() - 1:
			var a := Vector2(ln[i][0], ln[i][1])
			var b := Vector2(ln[i + 1][0], ln[i + 1][1])
			_strip(img, (a + b) * 0.5 - o, (b - a).angle(), a.distance_to(b) * 0.5, 1.2)
	t.set_meta("garten", Ladetakt.bild(img))


static func _strip(img: Image, c: Vector2, rot: float, hu: float, hv: float) -> void:
	var ux := Vector2(cos(rot), sin(rot))
	var uz := Vector2(-ux.y, ux.x)
	var a := -hu
	while a <= hu:
		var b := -hv
		while b <= hv:
			var p := c + ux * a + uz * b
			if p.x >= 0.0 and p.y >= 0.0 and p.x < img.get_width() and p.y < img.get_height():
				img.set_pixel(int(p.x), int(p.y), Color(1, 0, 0))
			b += 0.6
		a += 0.6


func _aue_at(t: Terrain, x: float, z: float) -> float:
	return _pflege_at(t, x, z).r


func _pflege_at(t: Terrain, x: float, z: float) -> Color:
	var img: Image = _aue.get(t)
	if img == null:
		return Color(0, 0, 0)
	var n := img.get_width()
	return img.get_pixel(clampi(int((x - t.center.x + t.world_size * 0.5) / t.world_size * n), 0, n - 1),
		clampi(int((z - t.center.y + t.world_size * 0.5) / t.world_size * n), 0, n - 1))


func _uferabstand(t: Terrain, x: float, z: float) -> float:
	## Meter bis zur Uferlinie, im Wasser negativ (tools/elbwiesen.py); zwischen den 8-m-Bildpunkten gemittelt wie im Shader
	var s := t.world_size / float((_aue[t] as Image).get_width()) if _aue.get(t) != null else 8.0
	var u := x / s - 0.5
	var v := z / s - 0.5
	var a := (floorf(u) + 0.5) * s
	var b := (floorf(v) + 0.5) * s
	var oben := lerpf(_pflege_at(t, a, b).b, _pflege_at(t, a + s, b).b, u - floorf(u))
	var unten := lerpf(_pflege_at(t, a, b + s).b, _pflege_at(t, a + s, b + s).b, u - floorf(u))
	return lerpf(oben, unten, v - floorf(v)) * 63.75 - 8.0


func _make_meshes() -> void:
	## Karten zufällig im Feld, leicht geneigt und in der Mitte geknickt; Fußpunkt in CUSTOM0, damit der Shader die
	## Höhe einmal je Karte bestimmt.
	var rng := RandomNumberGenerator.new()
	rng.seed = 4711
	var v := PackedVector3Array()
	var nr := PackedVector3Array()
	var uv := PackedVector2Array()
	var cu := PackedFloat32Array()
	var ix := PackedInt32Array()
	for i in int(CARDS_PER_FIELD * DENSITY[0]):
		var rx := rng.randf() * FIELD
		var rz := rng.randf() * FIELD
		var rank := (i + 0.5) / CARDS_PER_FIELD
		var r := rng.randf()
		var yaw := fposmod(r * 7.13, 1.0) * TAU          # gleiche Formel im Shader
		var lean := rng.randf_range(-0.55, 0.55)
		var side := Vector3(cos(yaw), 0, sin(yaw))
		var fw := Vector3(-side.z, 0, side.x)
		var b := v.size()
		for row in 3:
			var h := row * 0.5
			for c in 2:
				var s := c - 0.5
				# x entlang der Karte (Einheit Breite), z Neigung (Einheit Höhe); gedreht wird erst nach dem Skalieren
				v.append(Vector3(s, h, lean * h + lean * 0.6 * h * h))
				nr.append((fw * signf(0.5 - float(i % 2)) + side * s * 1.2).normalized())
				uv.append(Vector2(float(c), 1.0 - h))
				cu.append_array(PackedFloat32Array([rx, rz, rank, r]))
		for row in 2:
			var q := b + row * 2
			ix.append_array(PackedInt32Array([q, q + 1, q + 3, q, q + 3, q + 2]))
	for f in DENSITY:
		var n := int(CARDS_PER_FIELD * f)
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v.slice(0, n * 6)
		a[Mesh.ARRAY_NORMAL] = nr.slice(0, n * 6)
		a[Mesh.ARRAY_TEX_UV] = uv.slice(0, n * 6)
		a[Mesh.ARRAY_CUSTOM0] = cu.slice(0, n * 24)
		a[Mesh.ARRAY_INDEX] = ix.slice(0, n * 12)
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		_meshes.append(m)


func _drop_field(k: Vector2i) -> void:
	var mi: MeshInstance3D = _fields[k][0]
	if mi != null:
		mi.visible = false
		_pool.append(mi)
	_fields.erase(k)


func _update_fields(eye: Vector3) -> void:
	if _meshes.is_empty():
		_make_meshes()
	var q := TreeModels.quality
	if q != _quality:
		_quality = q
		for t in _mats:
			(_mats[t] as ShaderMaterial).set_shader_parameter("reach", 1.0 if q >= 2 else 0.72)
	var k_reach := 1.0 if q >= 2 else 0.72
	var far := 78.0 * k_reach
	var e := Vector2(eye.x, eye.z)
	for k in _fields.keys():
		if e.distance_to(Vector2((k.x + 0.5) * FIELD, (k.y + 0.5) * FIELD)) > far + FIELD * 2.0:
			_drop_field(k)
	if far != _feld_radius:
		_feld_radius = far
		_feld_folge.clear()
		var r := ceili(far / FIELD)
		for ix in range(-r, r + 1):
			for iz in range(-r, r + 1):
				_feld_folge.append(Vector2i(ix, iz))
		_feld_folge.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return a.length_squared() < b.length_squared())
	_feld_auge = e
	_feld_i = 0


## Grasfelder wählen und einstufen, höchstens JE_BILD lang, der Rest folgt im nächsten Bild
func _felder_weiter() -> void:
	var t0 := Time.get_ticks_usec()
	var q := _quality
	var k_reach := 1.0 if q >= 2 else 0.72
	var far := _feld_radius
	var e := _feld_auge
	var mitte := Vector2i(floori(e.x / FIELD), floori(e.y / FIELD))
	while _feld_i < _feld_folge.size():
		if Ladetakt.an and Time.get_ticks_usec() - t0 > JE_BILD:
			return
		var k := mitte + _feld_folge[_feld_i]
		_feld_i += 1
		var c := Vector2((k.x + 0.5) * FIELD, (k.y + 0.5) * FIELD)
		var d := maxf(e.distance_to(c) - FIELD * 0.71, 0.0)
		if d > far:
			continue
		if not _fields.has(k):
			_fields[k] = _classify(c)
		var f: Array = _fields[k]
		if f[1] == 0:
			continue
		# Dichte am nächstgelegenen Punkt des Felds, gleiche Formel wie im Shader
		d = maxf(d - 1.5, 0.0)
		var tall: bool = f[1] >= 2
		var rg := (24.0 if tall else 9.0) * k_reach
		var show := 0.48 / (1.0 + pow(d / rg, 3.0)) if tall else 0.0
		if f[1] != 2:
			# kurzer Rasen, auch der gemähte Streifen neben hoher Wiese: Er braucht mehr Karten als sie, vor den Füßen doppelt so viele
			var nah := 1.0 - smoothstep(3.0, 8.0, d) if q >= 2 else 0.0
			show = maxf(show, (1.0 + nah) / (1.0 + pow(d / (9.0 * k_reach), 3.0)))
		var mi: MeshInstance3D = f[0]
		if d > rg * 3.2:
			if mi != null:
				mi.visible = false
			continue
		var lod := 0
		while lod < DENSITY.size() - 1 and float(DENSITY[lod + 1]) >= show:
			lod += 1
		if mi == null:
			mi = _field_node(k, f[2])
			f[0] = mi
		mi.visible = true
		if mi.mesh != _meshes[lod]:
			mi.mesh = _meshes[lod]


func _classify(c: Vector2) -> Array:
	## [Knoten, 0 = nichts / 1 = kurzer Rasen / 2 = hohe Wiese oder Wald / 3 = beides, Terrain]
	var t := _terrain_at(c.x, c.y)
	if t == null:
		return [null, 0, null]
	var free := false
	var tall := false
	var kurz := false
	for o in [Vector2.ZERO, Vector2(-3, -3), Vector2(3, -3), Vector2(-3, 3), Vector2(3, 3)]:
		var p: Vector2 = c + o
		var cv := t.cover_at(p.x, p.y)
		free = free or cv.b > 0.3
		for hof in _hoefe():
			free = free or (hof["rect"] as Rect2).has_point(p)
		var hoch := cv.g > 0.35 or (cv.r > 0.3 and _aue_at(t, p.x, p.y) > 0.05)
		tall = tall or hoch
		kurz = kurz or (not hoch and cv.b > 0.3)
	return [null, 0 if not free else (1 if not tall else (3 if kurz else 2)), t]


func _field_node(k: Vector2i, t: Terrain) -> MeshInstance3D:
	var mi: MeshInstance3D
	if _pool.is_empty():
		mi = MeshInstance3D.new()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(mi)
	else:
		mi = _pool.pop_back()
	# vier Drehungen, damit sich die Verteilung nicht von Feld zu Feld wiederholt
	var h := absi(_hash(k.x, k.y, 5)) % 4
	var b := Basis(Vector3.UP, h * PI * 0.5)
	var mid := Vector3((k.x + 0.5) * FIELD, 0, (k.y + 0.5) * FIELD)
	mi.transform = Transform3D(b, mid - b * Vector3(FIELD * 0.5, 0, FIELD * 0.5))
	var lo := 1e9
	var hi := -1e9
	for o in [Vector2(-4, -4), Vector2(4, -4), Vector2(-4, 4), Vector2(4, 4), Vector2.ZERO]:
		var y := t.height_at(mid.x + o.x, mid.z + o.y)
		lo = minf(lo, y)
		hi = maxf(hi, y)
	mi.custom_aabb = AABB(Vector3(-0.5, lo - 1.5, -0.5), Vector3(FIELD + 1.0, hi - lo + 4.0, FIELD + 1.0))
	mi.material_override = _mats[t]
	return mi


# --- Unterholz ----------------------------------------------------------------------------------------------------

func _update_set() -> void:
	var cx := floori(focus.x / CELL)
	var cz := floori(focus.z / CELL)
	var r := int(ceil(RADIUS / CELL))
	var want := {}
	for ix in range(cx - r, cx + r + 1):
		for iz in range(cz - r, cz + r + 1):
			var c := Vector2(ix * CELL + CELL * 0.5, iz * CELL + CELL * 0.5)
			var d := c.distance_to(Vector2(focus.x, focus.z))
			if d < RADIUS:
				want[Vector2i(ix, iz)] = d
	for k in _cells.keys():
		if not want.has(k):
			var c2 := Vector2(k.x * CELL + CELL * 0.5, k.y * CELL + CELL * 0.5)
			if c2.distance_to(Vector2(focus.x, focus.z)) > RADIUS + CELL * 1.5:
				(_cells[k] as Node).queue_free()
				_cells.erase(k)
	var missing: Array = []
	for k in want:
		if not _cells.has(k) and not _queue.has(k):
			missing.append([want[k], k])
	missing.sort_custom(func(a, b): return a[0] < b[0])
	for m in missing:
		_queue.append(m[1])


func _hash(ix: int, iz: int, i: int) -> int:
	var h := ix * 73856093 ^ iz * 19349663 ^ i * 83492791
	h = (h ^ (h >> 13)) * 1274126177
	return h ^ (h >> 16)


func _noise(x: float, z: float) -> float:
	## weiches Rauschen mit etwa 25 m Fleckengröße: Sträucher und Farn stehen in Gruppen
	return 0.5 + 0.25 * (sin(x * 0.23 + sin(z * 0.17) * 1.9) + sin(z * 0.21 + sin(x * 0.13 + 2.0) * 2.3))


func _pick(t: Terrain, x: float, z: float, r: float) -> Array:
	## [Modell, Maßstab] oder []
	var c := t.cover_at(x, z)
	if c.b < 0.5:
		return []
	var n := _noise(x, z)
	if c.g > 0.45:
		# Waldrand: dichter Strauchmantel; innen lichter
		var edge := 0.0
		for o in [Vector2(9, 0), Vector2(-9, 0), Vector2(0, 9), Vector2(0, -9)]:
			var e := t.cover_at(x + o.x, z + o.y)
			if e.g < 0.35 and e.b > 0.3:
				edge = 1.0
		var s := (0.075 + edge * 0.10) * smoothstep(0.35, 0.75, n)
		for m in [["strauch_c", s * 0.35], ["strauch_a", s * 0.45], ["strauch_b", s * 0.8], ["farn_a", 0.16 * smoothstep(0.65, 0.35, n)], ["heather", 0.02],
				["deadwood", 0.012], ["stump", 0.006], ["rock_small", 0.004]]:
			if r < float(m[1]):
				return [m[0]]
			r -= float(m[1])
	return []


## Gebüsch der Elbwiesen in lockeren Gruppen, [Modell, Lage] je Pflanze im Rechteck feld. Am Wasser stehen Weiden aller
## Größen in Reihe zum Ufer, auf der Wiese ist nur selten etwas Niedriges aufgekommen: Dort wird gemäht.
func _gebuesch(feld: Rect2) -> Array:
	var out: Array = []
	var gx := floori(feld.get_center().x / GRUPPE)
	var gz := floori(feld.get_center().y / GRUPPE)
	for ix in range(gx - 1, gx + 2):
		for iz in range(gz - 1, gz + 2):
			var rng := RandomNumberGenerator.new()
			rng.seed = _hash(ix, iz, 77)
			var m := Vector2(ix + rng.randf(), iz + rng.randf()) * GRUPPE
			var t := _terrain_at(m.x, m.y)
			if t == null:
				continue
			var pf := _pflege_at(t, m.x, m.y)
			var ufer := _uferabstand(t, m.x, m.y)
			var los := rng.randf()
			var am_wasser := pf.r > 0.1 and ufer < 26.0 and los < 0.65
			if not am_wasser and not (pf.r > 0.6 and ufer > 26.0 and los < 0.06):
				continue
			var land := Vector2(_pflege_at(t, m.x + 8.0, m.y).b - _pflege_at(t, m.x - 8.0, m.y).b,
				_pflege_at(t, m.x, m.y + 8.0).b - _pflege_at(t, m.x, m.y - 8.0).b).normalized()
			if am_wasser:
				if land == Vector2.ZERO:
					continue
				m -= land * (ufer - rng.randf_range(4.5, 8.0))
			for i in (rng.randi_range(4, 9) if am_wasser else rng.randi_range(2, 5)):
				# die ersten sind die alten, darum herum stehen kleinere
				var s := rng.randf_range(0.95, 1.4) if i == 0 else (rng.randf_range(0.6, 1.0) if i < 3 else rng.randf_range(0.28, 0.6))
				var art := rng.randf()
				var model := "weide_a"
				var p := m
				if am_wasser:
					p += land.orthogonal() * clampf(rng.randfn(0.0, 3.0 + i * 0.8), -13.0, 13.0) + land * rng.randf_range(-1.5, 3.0)
					if i > 0 and art > 0.7:
						model = "strauch_c" if art < 0.85 else "strauch_b"
				else:
					p += Vector2(rng.randfn(0.0, 2.4), rng.randfn(0.0, 2.4))
					s *= 0.8
					model = "strauch_a" if art < 0.45 else ("strauch_b" if art < 0.8 else "strauch_c")
				var yaw := rng.randf() * TAU
				var breit := rng.randf_range(0.82, 1.22)
				var hoch := rng.randf_range(0.82, 1.12)
				if feld.has_point(p) and _platz(p, 0.8 + s * 1.7):
					out.append([model, Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(s * breit, s * hoch, s * breit)),
						Vector3(p.x, _terrain_at(p.x, p.y).height_at(p.x, p.y) - 0.05, p.y))])
	return out


## Bodenpflanzen einer Zelle, Modell -> Lagen: Efeuteppiche und Brennnesselgruppen im Wald, einzelne Ampferstauden, am
## Elbufer Brennnesseln im Staudensaum. Erst werden Felder von 4 m geprüft, damit leere Zellen fast nichts kosten.
func _stauden(k: Vector2i, t: Terrain) -> Dictionary:
	var out := {}
	var rng := RandomNumberGenerator.new()
	rng.seed = _hash(k.x, k.y, 5)
	for i in 16:
		var fx := k.x * CELL + (i % 4) * 4.0
		var fz := k.y * CELL + (i / 4) * 4.0
		var c := t.cover_at(fx + 2.0, fz + 2.0)
		if c.b < 0.5:
			continue
		var wald := c.g > 0.45
		var pf := _pflege_at(t, fx + 2.0, fz + 2.0)
		var am_ufer := not wald and pf.r > 0.5 and pf.b * 63.75 - 8.0 < 18.0
		if not wald and not am_ufer:
			continue
		var nass := smoothstep(0.60, 0.80, _noise(fx * 0.9 + 41.0, fz * 0.9 - 17.0))
		var efeu := TreeModels.efeu_feld(fx + 2.0, fz + 2.0) * (1.0 - nass) if wald else 0.0
		for j in 16:
			# versetztes Raster von einem Meter: gleichmäßig genug für einen Teppich, ohne Reihen zu zeigen
			var x := fx + (j % 4) + rng.randf()
			var z := fz + (j / 4) + rng.randf()
			var r := rng.randf()
			var yaw := rng.randf() * TAU
			var s := rng.randf_range(0.72, 1.18)
			var model := ""
			if wald:
				if r < efeu * 0.95:
					model = "efeu_a"
				elif r < efeu * 0.95 + nass * 0.55:
					model = "nessel_a"
				elif r > 0.985:
					model = "ampfer_a"
			elif r < nass * 0.5:
				var u := _uferabstand(t, x, z)
				if u > 4.4 and u < 9.5:
					model = "nessel_a"
			if model == "" or not _frei(t, x, z, 0.7):
				continue
			if not out.has(model):
				out[model] = []
			if model == "efeu_a":
				out[model].append(TreeModels.am_boden(t, x, z, yaw, s * 1.2))
				continue
			# Brennnesseln stehen in Trupps: um die erste herum ein bis zwei kleinere
			for n in (rng.randi_range(2, 3) if model == "nessel_a" else 1):
				var g := s * (1.0 if n == 0 else rng.randf_range(0.55, 0.92))
				var px := x + (0.0 if n == 0 else cos(yaw + n * 2.3) * rng.randf_range(0.26, 0.48))
				var pz := z + (0.0 if n == 0 else sin(yaw + n * 2.3) * rng.randf_range(0.26, 0.48))
				var b := Basis(Vector3.UP, yaw * (n + 1)).scaled(Vector3(g, g * rng.randf_range(0.85, 1.15), g))
				out[model].append(Transform3D(b, Vector3(px, t.height_at(px, pz) - 0.02, pz)))
	return out


func _frei(t: Terrain, x: float, z: float, r: float) -> bool:
	for o in [Vector2(r, r), Vector2(-r, r), Vector2(r, -r), Vector2(-r, -r)]:
		if t.cover_at(x + o.x, z + o.y).b < 0.6:
			return false
	return true


## Unbefestigter Boden im Umkreis r: Kein Strauch ragt in einen Weg oder steht im Wasser
func _platz(p: Vector2, r: float) -> bool:
	for o in [Vector2.ZERO, Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r)]:
		var q: Vector2 = p + o
		var t := _terrain_at(q.x, q.y)
		if t == null or t.cover_at(q.x, q.y).b < 0.5:
			return false
	return _uferabstand(_terrain_at(p.x, p.y), p.x, p.y) > 2.0


func _build_cell(k: Vector2i) -> void:
	built += 1
	var node := Node3D.new()
	node.name = "GC_%d_%d" % [k.x, k.y]
	add_child(node)
	_cells[k] = node
	var x0 := k.x * CELL
	var z0 := k.y * CELL
	var t := _terrain_at(x0 + CELL * 0.5, z0 + CELL * 0.5)
	if t == null:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = _hash(k.x, k.y, 1)
	var groups := {}
	for i in 70:
		var x := x0 + rng.randf() * CELL
		var z := z0 + rng.randf() * CELL
		var r := rng.randf()
		var yaw := rng.randf() * TAU
		var s := rng.randf_range(0.7, 1.35)
		var p := _pick(t, x, z, r)
		if p.is_empty():
			continue
		var xf := Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(s, s * (0.85 + 0.3 * r), s)), Vector3(x, t.height_at(x, z) - 0.03, z))
		if not groups.has(p[0]):
			groups[p[0]] = []
		groups[p[0]].append(xf)
		placed += 1
	for g in _gebuesch(Rect2(x0, z0, CELL, CELL)):
		if not groups.has(g[0]):
			groups[g[0]] = []
		groups[g[0]].append(g[1])
		placed += 1
	var stauden := _stauden(k, t)
	for model: String in stauden:
		placed += (stauden[model] as Array).size()
		# Die feinste Stufe reicht nur 8 m weit: in Viertelzellen, damit nicht die ganze Zelle durch den Vertex-Shader läuft
		var viertel := {}
		for xf: Transform3D in stauden[model]:
			var vk := int(xf.origin.x - x0 >= CELL * 0.5) + 2 * int(xf.origin.z - z0 >= CELL * 0.5)
			if not viertel.has(vk):
				viertel[vk] = []
			viertel[vk].append(xf)
		for vk in viertel:
			for n in TreeModels.boden_knoten(model, viertel[vk], CELL * 0.36, [0]):
				node.add_child(n)
		for n in TreeModels.boden_knoten(model, stauden[model], CELL * 0.72, [1, 2]):
			node.add_child(n)
	for model in groups:
		if model in TreeModels.SHRUBS:
			add_shrubs(node, model, groups[model], 14.0, 90.0 if model == "farn_a" else 0.0)
			continue
		for part in StreetLife.parts(model):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = part["mesh"]
			RenderUtil.fill_multimesh(mm, groups[model], part["xf"])
			var inst := MultiMeshInstance3D.new()
			inst.multimesh = mm
			inst.visibility_range_end = float(MODELS[model])
			inst.visibility_range_end_margin = inst.visibility_range_end * 0.15
			inst.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			inst.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			node.add_child(inst)


## Sträucher oder Hecken mit drei Detailstufen (Überblendung im Shader). extent = halbe Größe der Gruppe
static func add_shrubs(parent: Node3D, model: String, xfs: Array, extent := 14.0, far := 0.0, schatten := true, bei_bedarf := false) -> void:
	## bei_bedarf: für ganze Kacheln, die Gruppen entstehen erst in der Nähe der Kamera (nahteile.gd)
	var lods := TreeModels.raw_lods(model)
	for l in lods.size():
		if bei_bedarf:
			var t := Nahteile.Teil.new()
			t.netz = lods[l]
			t.stoff = TreeModels.shrub_material(l)
			t.bis = [16.0 + extent, 42.0 + extent, far][l]
			if l == 2:
				t.von = maxf(20.0 - extent, 0.0)
				if model != "farn_a" and schatten:
					t.schatten_bis = TreeModels.SHRUB_CAST + extent
			Nahteile.an(parent).legen(t, xfs)
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = lods[l]
		RenderUtil.fill_multimesh(mm, xfs)
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.material_override = TreeModels.shrub_material(l)
		inst.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		# grob nach Entfernung der Gruppe aussortieren, den genauen Wechsel macht der Shader je Pflanze
		inst.visibility_range_end = [16.0 + extent, 42.0 + extent, far][l]
		if l == 2:
			inst.visibility_range_begin = maxf(20.0 - extent, 0.0)
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(inst)
		if l == 2 and model != "farn_a" and schatten:
			# Schatten wirft nur das gröbste Netz und nur nah an der Kamera
			var sh := MultiMeshInstance3D.new()
			sh.multimesh = mm
			sh.material_override = inst.material_override
			sh.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			sh.visibility_range_end = TreeModels.SHRUB_CAST + extent
			parent.add_child(sh)
