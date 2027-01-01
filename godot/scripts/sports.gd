class_name Sports
extends Node3D
## Sportstätten einer Kachel (Pipeline tools/sports.py -> city["sports"]): Spielfelder mit Linien, Toren und Netzen,
## Rundbahnen, Stehstufen, Flutlichtmasten und große Stadien mit umlaufenden überdachten Tribünen.

const VIS := 900.0
const WHITE := Color(0.80, 0.80, 0.78)

var terrain: Terrain
var _st: SurfaceTool             # deckende Flächen (Vertexfarben)
var _net: SurfaceTool            # Netze und Zäune (halb durchsichtig)
var _col := PackedVector3Array()
var _used_net := false
var _posts := PackedVector2Array()   # gesetzte Pfosten der Geländer an Skateparks
var _sk: SurfaceTool             # Betonflächen der Skateparks (Textur, UV in Metern)
var _sk_o := Vector3.ZERO        # Ursprung und Längsrichtung der Anlage für die Fugen
var _sk_x := Vector3.RIGHT
# zuletzt gebautes Feld (sport_feld.gd): Mitte, Achsen, Raster (x0, z0, Schritt x, Schritt z), Teilung und Punkte. Tore und Linien stehen darauf
var _feld_c := Vector3.ZERO
var _feld_x := Vector3.RIGHT
var _feld_z := Vector3.BACK
var _feld_r := Vector4.ZERO
var _feld_n := Vector2i.ZERO
var _feld_p := PackedVector3Array()
var innenrand := PackedVector3Array()
var grossfelder: Array = []      # [Mitte, halbe Länge samt Rand] der Großfelder, für die Kurvensegmente der Laufbahnen

static var _mats := {}


static func _mat(key: String) -> Material:
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.95
	if key == "net":
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mats[key] = m
	return m


## Beton der Skateparks. Mit einer einzigen Farbe ohne Textur wirkte die Fläche wie ein vergessenes weißes Brett
static func _skate_mat() -> Material:
	var got := TexLib.get_shared("skate_floor")
	if got != null:
		return got
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/skate_floor.gdshader")
	for k: String in ["albedo", "normal", "rough"]:
		m.set_shader_parameter(k + "_tex", TexLib.texture("concrete", k))
	m.set_shader_parameter("tile", TexLib.tile_size("concrete"))
	return TexLib.shared_material("skate_floor", m)


func build(t: Terrain, data: Dictionary) -> void:
	terrain = t
	if data.is_empty():
		return
	var any := false
	for p in data.get("pitches", []):
		_begin(float(p[1]), float(p[2]))
		_pitch(int(p[0]), Vector3(float(p[1]), 0, float(p[2])), float(p[3]), float(p[4]), float(p[5]))
		any = true
	for tr in data.get("tracks", []):
		_begin(float(tr[0]), float(tr[1]))
		_track(Vector3(float(tr[0]), 0, float(tr[1])), float(tr[2]), float(tr[3]), float(tr[4]))
		any = true
	for bl in data.get("bleachers", []):
		_begin(float(bl[0]), float(bl[1]))
		_bleachers(bl)
		any = true
	for sd in data.get("stadiums", []):
		_begin(float(sd["x"]), float(sd["z"]))
		_stadium(sd)
		any = true
	if not any:
		return
	if not _cur.is_empty():
		_cur[2] = bool(_cur[2]) or _used_net
	# je 300-m-Zelle ein Mesh: die Sichtweite gilt ab der Mitte des Meshes (ein Mesh für die ganze Kachel verschwand,
	# sobald die Kachelmitte weiter als die Sichtweite entfernt war)
	for key in _cells:
		var pair: Array = _cells[key]
		var mesh := (pair[0] as SurfaceTool).commit()
		if mesh != null and mesh.get_surface_count() > 0:
			mesh.surface_set_material(0, _mat("paint"))
			var mi := MeshInstance3D.new()
			mi.mesh = mesh
			mi.visibility_range_end = VIS
			add_child(mi)
		if pair[3] != null:
			var fm := (pair[3] as SurfaceTool).commit()
			if fm != null and fm.get_surface_count() > 0:
				fm.surface_set_material(0, _skate_mat())
				var fi := MeshInstance3D.new()
				fi.name = "Skate"
				fi.mesh = fm
				fi.visibility_range_end = VIS
				add_child(fi)
		if bool(pair[2]):
			var nm := (pair[1] as SurfaceTool).commit()
			if nm != null and nm.get_surface_count() > 0:
				nm.surface_set_material(0, _mat("net"))
				var ni := MeshInstance3D.new()
				ni.mesh = nm
				ni.visibility_range_end = 700.0
				ni.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(ni)
		# Beläge und Gitter haben eigene Werkstoffe. Gitter wirft keinen Schatten: der Schatten der Maschen wäre feiner als die Schattenkarte
		for w: Array in [[4, "platz", VIS], [5, "gitter", 420.0]]:
			if pair[w[0]] == null:
				continue
			var bm := (pair[w[0]] as SurfaceTool).commit()
			if bm == null or bm.get_surface_count() == 0:
				continue
			bm.surface_set_material(0, SportFeld.werkstoff(w[1], terrain))
			var bi := MeshInstance3D.new()
			bi.name = String(w[1]).capitalize()
			bi.mesh = bm
			bi.visibility_range_end = w[2]
			bi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(bi)
	_cells.clear()
	if _col.size() >= 3:
		var body := StaticBody3D.new()
		body.collision_layer = 1
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(_col)
		cs.shape = sh
		body.add_child(cs)
		add_child(body)
		_col = PackedVector3Array()


# --- Grundbausteine -------------------------------------------------------------------------------------
var _cells := {}                 # Vector2i -> [SurfaceTool deckend, SurfaceTool Netz, Netz benutzt, SurfaceTool Beton oder null, Belag oder null, Gitter oder null]
var _cur: Array = []


func _begin(x: float, z: float) -> void:
	if not _cur.is_empty():
		_cur[2] = bool(_cur[2]) or _used_net
	var key := Vector2i(floori(x / 300.0), floori(z / 300.0))
	if not _cells.has(key):
		var a := SurfaceTool.new()
		a.begin(Mesh.PRIMITIVE_TRIANGLES)
		var b := SurfaceTool.new()
		b.begin(Mesh.PRIMITIVE_TRIANGLES)
		_cells[key] = [a, b, false, null, null, null]
	_cur = _cells[key]
	_st = _cur[0]
	_net = _cur[1]
	_used_net = bool(_cur[2])


func feld_st() -> SurfaceTool:
	return _zelle(4)


func gitter_st() -> SurfaceTool:
	return _zelle(5)


func _zelle(i: int) -> SurfaceTool:
	if _cur[i] == null:
		_cur[i] = SurfaceTool.new()
		(_cur[i] as SurfaceTool).begin(Mesh.PRIMITIVE_TRIANGLES)
	return _cur[i]


func fest(p: Vector3) -> void:
	_col.append(p)


func sperre(a: Vector3, b: Vector3, hoch: float) -> void:
	## Senkrechte Wand nur für die Kollision
	var up := Vector3(0, hoch, 0)
	_col.append_array(PackedVector3Array([a, b, b + up, a, b + up, a + up]))


func merke_feld(c: Vector3, ux: Vector3, uz: Vector3, raster: Vector4, nx: int, nz: int, at: PackedVector3Array) -> void:
	_feld_c = c
	_feld_x = ux
	_feld_z = uz
	_feld_r = raster
	_feld_n = Vector2i(nx, nz)
	_feld_p = at


func hoehe_feld(p: Vector3) -> float:
	## Höhe auf dem zuletzt gebauten Feld, daneben die des Geländes
	var d := Vector3(p.x - _feld_c.x, 0.0, p.z - _feld_c.z)
	var u := (d.dot(_feld_x) - _feld_r.x) / _feld_r.z
	var v := (d.dot(_feld_z) - _feld_r.y) / _feld_r.w
	if _feld_p.is_empty() or u < -0.02 or v < -0.02 or u > _feld_n.x + 0.02 or v > _feld_n.y + 0.02:
		return terrain.height_at(p.x, p.z)
	var i := clampi(floori(u), 0, _feld_n.x - 1)
	var k := clampi(floori(v), 0, _feld_n.y - 1)
	var o := k * (_feld_n.x + 1) + i
	var q := o + _feld_n.x + 1
	return lerpf(lerpf(_feld_p[o].y, _feld_p[o + 1].y, u - i), lerpf(_feld_p[q].y, _feld_p[q + 1].y, u - i), v - k)


func _auf_feld(p: Vector3) -> Vector3:
	return Vector3(p.x, hoehe_feld(p), p.z)


func _quad_w(s: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, want: Vector3, solid := false) -> void:
	## Viereck mit vorgegebener Sichtseite (want): Reihenfolge wird passend gewählt
	if (b - a).cross(c - a).dot(want) >= 0.0:
		_quad(s, a, b, c, d, col, solid)
	else:
		_quad(s, a, d, c, b, col, solid)

func _quad(s: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, solid := false) -> void:
	var n := (b - a).cross(c - a).normalized()      # sichtbare Seite (Godot: im Uhrzeigersinn)
	var paved := s == _sk
	# Fläche: längs und quer zur Anlage. Kante: Strecke und Tiefe
	var u := _sk_x if absf(n.y) > 0.5 else Vector3(n.z, 0, -n.x).normalized()
	var v := u.cross(n)
	for p: Vector3 in [a, c, b, a, d, c]:
		s.set_normal(n)
		if paved:
			s.set_tangent(Plane(u, 1.0))
			s.set_uv(Vector2(u.dot(p - _sk_o), v.dot(p - _sk_o)))
		s.set_color(col)
		s.add_vertex(p)
		if solid:
			_col.append(p)


func _flat(c: Vector3, ux: Vector3, uz: Vector3, hl: float, hw: float, col: Color) -> void:
	## liegendes Rechteck um c (Halbmaße hl entlang ux, hw entlang uz)
	_quad(_st, c - ux * hl - uz * hw, c - ux * hl + uz * hw, c + ux * hl + uz * hw, c + ux * hl - uz * hw, col)


func _line(a: Vector3, b: Vector3, w: float, col := WHITE) -> void:
	var d := (b - a)
	d.y = 0.0
	if d.length() < 0.01:
		return
	var n := Vector3(-d.z, 0, d.x).normalized() * w * 0.5
	var up := Vector3(0, 0.012, 0)
	_quad(_st, a - n + up, a + n + up, b + n + up, b - n + up, col)


func _circle(c: Vector3, r: float, w: float, a0 := 0.0, a1 := TAU, ux := Vector3.RIGHT, uz := Vector3.BACK) -> void:
	var n := maxi(8, int(absf(a1 - a0) * r / 1.2))
	var prev := c + ux * cos(a0) * r + uz * sin(a0) * r
	for i in range(1, n + 1):
		var a := a0 + (a1 - a0) * float(i) / float(n)
		var cur := c + ux * cos(a) * r + uz * sin(a) * r
		_line(prev, cur, w)
		prev = cur


func _box(c: Vector3, ux: Vector3, uz: Vector3, hx: float, hz: float, h: float, col: Color, solid := false) -> void:
	var p := [c - ux * hx - uz * hz, c + ux * hx - uz * hz, c + ux * hx + uz * hz, c - ux * hx + uz * hz]
	if uz.cross(ux).y > 0.0:                       # sonst zeigen alle Flächen nach innen und der Kasten ist von außen offen
		p.reverse()
	var up := Vector3(0, h, 0)
	for i in 4:
		var a: Vector3 = p[i]
		var b: Vector3 = p[(i + 1) % 4]
		_quad(_st, a, b, b + up, a + up, col, solid)
	_quad(_st, p[0] + up, p[1] + up, p[2] + up, p[3] + up, col, solid)


func _ground(c: Vector3, ux: Vector3, uz: Vector3, hl: float, hw: float) -> float:
	var y := terrain.height_at(c.x, c.z)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var q: Vector3 = c + ux * hl * sx + uz * hw * sz
			y = maxf(y, terrain.height_at(q.x, q.z))
	return y + 0.05


func _net_quad(a: Vector3, b: Vector3, h: float, col: Color) -> void:
	_used_net = true
	var up := Vector3(0, h, 0)
	_quad(_net, a, b, b + up, a + up, col)


# --- Spielfelder ----------------------------------------------------------------------------------------
func _pitch(code: int, c: Vector3, ang: float, L: float, W: float) -> void:
	var ux := Vector3(cos(ang), 0, sin(ang))
	var uz := Vector3(-sin(ang), 0, cos(ang))
	c.y = _ground(c, ux, uz, L * 0.5, W * 0.5)
	match code:
		0:
			SportFeld.fussball(self, c, ux, uz, L, W)
		1:
			# Tennis: Sandplätze nebeneinander, je Platz Linien, Netz; hoher Zaun außen
			SportFeld.flaeche(self, c, ux, uz, L * 0.5, W * 0.5, 2, Color.WHITE, 0, [0.0, 0.0, 0.0, 0.0])
			var n := maxi(1, int(round(W / 17.5)))
			for i in n:
				var cc := c + uz * ((float(i) + 0.5) / float(n) - 0.5) * W
				if L >= 24.0 and W / float(n) >= 11.0:
					_tennis_lines(cc, ux, uz)
			_fence(c, ux, uz, L * 0.5 + 0.2, W * 0.5 + 0.2, 3.0)
		2, 8:
			SportFeld.flaeche(self, c, ux, uz, L * 0.5, W * 0.5, 6 if code == 2 else 4, Color(0.62, 0.30, 0.24), 0, [0.0, 0.0, 0.0, 0.0])
			var nc := maxi(1, int(round(W / 12.0))) if code == 2 else 1
			for i in nc:
				var cc2 := c + uz * ((float(i) + 0.5) / float(nc) - 0.5) * W
				var hw2 := minf(W / float(nc) * 0.5 - 1.0, 4.5)
				if hw2 > 2.0:
					for sgn: float in [-1.0, 1.0]:
						SportFeld.rohr(self, _auf_feld(cc2 + uz * (hw2 + 0.4) * sgn), _auf_feld(cc2 + uz * (hw2 + 0.4) * sgn) + Vector3(0, 2.5, 0), 0.05, Color(0.25, 0.27, 0.3))
					var na := _auf_feld(cc2 - uz * (hw2 + 0.4))
					var nb := _auf_feld(cc2 + uz * (hw2 + 0.4))
					SportFeld.gitter(self, na + Vector3(0, 1.43, 0), nb + Vector3(0, 1.43, 0), nb + Vector3(0, 2.43, 0), na + Vector3(0, 2.43, 0), 2, Color(0.10, 0.10, 0.10))
		3, 4:
			SportFeld.hartplatz(self, code, c, ux, uz, L, W)
		5:
			# Tischtennisplatte aus Beton
			_box(c + Vector3(0, 0.0, 0), ux, uz, 0.25, 0.5, 0.72, Color(0.55, 0.56, 0.55), true)
			_box(c + Vector3(0, 0.72, 0), ux, uz, 1.37, 0.76, 0.06, Color(0.20, 0.36, 0.30), true)
			_box(c + Vector3(0, 0.78, 0), ux, uz, 0.015, 0.80, 0.15, Color(0.5, 0.5, 0.5))
		6:
			SportFeld.flaeche(self, c, ux, uz, L * 0.5, W * 0.5, 6, Color.WHITE, 0, [0.0, 0.0, 0.0, 0.0])
			_fence(c, ux, uz, L * 0.5, W * 0.5, 1.2, Color(0.9, 0.9, 0.88, 0.75))
		7:
			if W > 15.0 and SportFeld.an_laufbahn(c):
				return                               # Kurvensegment oder Wurfsektor: Das Rechteck der Karte läge über Bahn und Rasen
			SportFeld.flaeche(self, c, ux, uz, L * 0.5, W * 0.5, 4 if L > W * 2.5 else 6, Color(0.62, 0.32, 0.26), 0, [0.0, 0.0, 0.0, 0.0])
		9:
			_skate(c, ux, uz, L, W)


## Skateanlagen ohne Aufbauten: Mitte (x, z). Columbusstraße unter der Löbtauer Brücke: neue Fläche seit August 2025 freigegeben,
## große Elemente waren für 2026 nur geplant, falls Geld da ist (dresden.de, Skate- und Rollschuhanlagen). Im Luftbild verdeckt
const SKATE_FLAT := [Vector2(-1732.18, 528.76)]
## Anlagen mit eigenem Umriss nach dem städtischen Luftbild vom März 2026, Höhen aus dem Höhenraster. Mitte wie in den Kartendaten,
## Rand der Betonfläche, im Norden eine geknickte Schräge (Fuß, Oberkante) vor einem Podest, im Süden eine Böschung (z von, z bis) mit
## Treppe (x von, x bis) zur oberen Ebene. Drei hohe Gegenstände auf ihr sind im Luftbild nicht zu deuten und fehlen
const SKATE_PLAN := [
	{"mitte": Vector2(-1519.71, 512.1), "podest": 0.95, "stufe": 0.6,
		"rand": [Vector2(-1520.3, 499.9), Vector2(-1517.5, 500.5), Vector2(-1515.4, 502.3), Vector2(-1513.8, 505.6), Vector2(-1512.5,
			508.8), Vector2(-1511.9, 512.5), Vector2(-1512.1, 515.9), Vector2(-1513.0, 519.1), Vector2(-1514.4, 521.6),
			Vector2(-1516.9, 523.8), Vector2(-1519.4, 524.5), Vector2(-1522.5, 523.1), Vector2(-1524.7, 520.3), Vector2(-1526.4,
			516.9), Vector2(-1527.4, 513.1), Vector2(-1527.6, 510.0), Vector2(-1527.2, 506.9), Vector2(-1526.4, 504.2),
			Vector2(-1525.3, 502.0), Vector2(-1523.4, 500.6)],
		"fuss": [Vector2(-1526.5, 504.5), Vector2(-1522.5, 506.3), Vector2(-1518.3, 506.0), Vector2(-1514.7, 503.8)],
		"kante": [Vector2(-1525.9, 503.2), Vector2(-1522.4, 504.5), Vector2(-1518.6, 504.4), Vector2(-1515.4, 502.3)],
		"farben": [Color(0.40, 0.29, 0.23), Color(0.34, 0.38, 0.28), Color(0.20, 0.32, 0.40)],
		"boeschung": [514.7, 516.7], "treppe": [-1520.3, -1518.0]},
]
const SKATE_TILT := 0.05        # stärker geneigt wird die Betonfläche nicht
const SKATE_OVER := 0.3         # so weit liegt sie höchstens über dem Boden
const SKATE_COL := Color(0.215, 0.208, 0.192)
const SKATE_DRY := Color(0.150, 0.146, 0.136, 0.0)     # unter der Brücke: Staub und Abrieb wäscht kein Regen ab. Alpha 0 = bleibt trocken
const SKATE_DROP := 0.9         # ab dieser Kantenhöhe steht ein Geländer
const SKATE_RAIL := Color(0.33, 0.34, 0.35)


func _skate(c: Vector3, ux: Vector3, uz: Vector3, L: float, W: float) -> void:
	## Skatepark: glatte Betonfläche, als Ebene durch das Gelände gelegt. Nur an Rändern und Hängen, wo der Boden von ihr abweicht,
	## folgt sie ihm. Eine waagrechte Platte auf der höchsten Ecke schwebte auf jedem Hang
	for e: Dictionary in SKATE_PLAN:
		if (e["mitte"] as Vector2).distance_to(Vector2(c.x, c.z)) < 1.0:
			_skate_plan(e)
			return
	var roofed := SKATE_FLAT.any(func(q: Vector2) -> bool: return q.distance_to(Vector2(c.x, c.z)) < 1.0)
	var tone := SKATE_DRY if roofed else SKATE_COL
	_skate_begin(c, ux)
	var step := maxf(2.0, L / 40.0)
	var nx := maxi(2, ceili(L / step))
	var nz := maxi(2, ceili(W / step))
	var row := nx + 1
	var ground := PackedFloat32Array()
	var at := PackedVector3Array()
	for k in nz + 1:
		for i in row:
			var p := c + ux * (float(i) / nx - 0.5) * L + uz * (float(k) / nz - 0.5) * W
			var h := terrain.height_at(p.x, p.z)
			for d: Vector3 in [ux, -ux, uz, -uz, ux + uz, ux - uz, uz - ux, -ux - uz]:      # das Geländenetz ist feiner als dieses Raster
				h = maxf(h, terrain.height_at(p.x + d.x * step * 0.5, p.z + d.z * step * 0.5))
			ground.append(h)
			at.append(Vector3(p.x, 0.0, p.z))
	# Neigung als Median über die halbe Anlage: Rampen und Podeste stecken im Höhenraster und dürfen die Ebene nicht kippen
	var fall := [PackedFloat32Array(), PackedFloat32Array()]
	for k in nz + 1:
		for i in row:
			if i + nx / 2 <= nx:
				fall[0].append((ground[k * row + i + nx / 2] - ground[k * row + i]) / (float(nx / 2) / nx * L))
			if k + nz / 2 <= nz:
				fall[1].append((ground[(k + nz / 2) * row + i] - ground[k * row + i]) / (float(nz / 2) / nz * W))
	var tilt := Vector2(clampf(_median(fall[0]), -SKATE_TILT, SKATE_TILT), clampf(_median(fall[1]), -SKATE_TILT, SKATE_TILT))
	var plane := PackedFloat32Array()
	var over := PackedFloat32Array()
	for i in at.size():
		plane.append(tilt.x * ux.dot(at[i] - c) + tilt.y * uz.dot(at[i] - c))
		over.append(ground[i] - plane[i])
	var lift := _skate_lift(over)
	for i in at.size():
		at[i].y = clampf(plane[i] + lift, ground[i] + 0.04, ground[i] + SKATE_OVER)
	for k in nz:
		for i in nx:
			var o := k * row + i
			_quad(_sk, at[o], at[o + row], at[o + row + 1], at[o + 1], tone, true)
	for i in nx:
		_skate_rim(at[i + 1], at[i], tone)
		_skate_rim(at[nz * row + i], at[nz * row + i + 1], tone)
	for k in nz:
		_skate_rim(at[k * row], at[(k + 1) * row], tone)
		_skate_rim(at[(k + 1) * row + nx], at[k * row + nx], tone)
	if L <= 12.0 or roofed:
		return
	for sg: float in [1.0, -1.0]:
		var p := c + ux * (L * 0.5 - 2.0) * sg
		p.y = at[nz / 2 * row + (nx - 1 if sg > 0.0 else 1)].y
		_ramp(p, ux * sg, uz * sg, 2.0, minf(W * 0.35, 5.0), 1.5 if sg > 0.0 else 1.1)


func _skate_begin(o: Vector3, ux: Vector3) -> void:
	if _cur[3] == null:
		_cur[3] = SurfaceTool.new()
		(_cur[3] as SurfaceTool).begin(Mesh.PRIMITIVE_TRIANGLES)
	_sk = _cur[3]
	_sk_o = Vector3(o.x, 0.0, o.z)
	_sk_x = ux


func _median(a: PackedFloat32Array) -> float:
	var b := a.duplicate()
	b.sort()
	return b[b.size() / 2]


func _skate_lift(over: PackedFloat32Array) -> float:
	## Höhe der Ebene: Unebenheiten bis 10 cm deckt sie zu, größeren folgt sie
	var mid := _median(over)
	var lift := mid
	for q in over:
		if q < mid + 0.1:
			lift = maxf(lift, q)
	return lift + 0.04


func _skate_rim(a: Vector3, b: Vector3, tone := SKATE_COL) -> void:
	## Einfassung bis in den Boden, von außen sichtbar. Die Fläche liegt links der Strecke a-b (von oben gesehen)
	var u := Vector3(a.x, minf(a.y, terrain.height_at(a.x, a.z)) - 0.15, a.z)
	var v := Vector3(b.x, minf(b.y, terrain.height_at(b.x, b.z)) - 0.15, b.z)
	_quad(_sk, b, a, u, v, tone.darkened(0.15), true)
	# Ab SKATE_DROP über dem Boden ein Rohrgeländer mit zwei Holmen, sonst liefe und führe man ungesichert über die Kante
	var d := Vector3(b.x - a.x, 0.0, b.z - a.z)
	if d.length() < 0.1:
		return
	d = d.normalized()
	var inner := Vector3.UP.cross(d)
	var drop := 0.0
	for f: float in [0.0, 0.5, 1.0]:
		var q := a.lerp(b, f)
		drop = maxf(drop, q.y - terrain.height_at(q.x - inner.x * 0.5, q.z - inner.z * 0.5))
	if drop < SKATE_DROP:
		return
	a += inner * 0.08
	b += inner * 0.08
	for y: float in [0.5, 1.0]:
		_box((a + b) * 0.5 + Vector3(0, y, 0), (b - a) / a.distance_to(b), inner, a.distance_to(b) * 0.5, 0.022, 0.044, SKATE_RAIL)
	for q: Vector3 in [a, b]:
		var at := Vector2(q.x, q.z)
		if not Array(_posts).any(func(w: Vector2) -> bool: return w.distance_to(at) < 1.3):
			_posts.append(at)
			_box(q, d, inner, 0.022, 0.022, 1.03, SKATE_RAIL)
	var up := Vector3(0, 1.0, 0)
	_col.append_array(PackedVector3Array([a, b, b + up, a, b + up, a + up]))


static func _line_z(line: Array, x: float) -> float:
	for i in line.size() - 1:
		if x < line[i + 1].x:
			return lerpf(line[i].y, line[i + 1].y, clampf((x - line[i].x) / (line[i + 1].x - line[i].x), 0.0, 1.0))
	return line[-1].y


func _skate_plan(e: Dictionary) -> void:
	## Anlage mit gemessenem Umriss: ein Netz über Rand, Knicklinien und inneren Punkten, Höhen aus up()
	var mid: Vector2 = e["mitte"]
	_skate_begin(Vector3(mid.x, 0.0, mid.y), Vector3.RIGHT)
	var ring := PackedVector2Array()
	var raw: Array = e["rand"]
	for i in raw.size():
		var b: Vector2 = raw[(i + 1) % raw.size()]
		var n := ceili((raw[i] as Vector2).distance_to(b))
		for k in n:
			ring.append((raw[i] as Vector2).lerp(b, float(k) / n))
	var foot: Array = e["fuss"]
	var edge: Array = e["kante"]
	var bank: Array = e["boeschung"]
	var up := func(p: Vector2) -> float:
		var zf := _line_z(foot, p.x)
		var zk := _line_z(edge, p.x)
		return clampf((zf - p.y) / (zf - zk), 0.0, 1.0) * float(e["podest"]) + clampf((p.y - bank[0]) / (bank[1] - bank[0]), 0.0, 1.0) * float(e["stufe"])
	# Knicklinien dicht besetzt, damit die Dreiecke ihnen folgen
	var pts := ring.duplicate()
	var lines: Array = [foot, edge]
	for z: float in bank:
		lines.append([Vector2(-INF, z), Vector2(INF, z)])
	var box := Rect2(ring[0], Vector2.ZERO)
	for p in ring:
		box = box.expand(p)
	var inner := PackedVector2Array(Geometry2D.offset_polygon(ring, -0.35)[0])
	var add := func(p: Vector2, gap: float) -> void:
		if Geometry2D.is_point_in_polygon(p, inner):
			for q in pts:
				if q.distance_to(p) < gap:
					return
			pts.append(p)
	for l: Array in lines:
		var x := box.position.x
		while x < box.end.x:
			add.call(Vector2(x, l[0].y if is_inf(l[0].x) else _line_z(l, x)), 0.1)
			x += 0.5
	for p: Vector2 in foot + edge:
		add.call(p, 0.05)
	for p in PackedVector2Array(Geometry2D.offset_polygon(ring, -1.3)[0]):
		add.call(p, 0.4)
	var over := PackedFloat32Array()
	for x in range(ceili(box.position.x), floori(box.end.x) + 1, 2):
		for z in range(ceili(box.position.y), floori(box.end.y) + 1, 2):
			var p := Vector2(x, z)
			if Geometry2D.is_point_in_polygon(p, inner):
				add.call(p, 0.7)
				over.append(terrain.height_at(p.x, p.y) - up.call(p))
	var base := _skate_lift(over)
	var on := PackedVector3Array()
	for i in pts.size():
		var y: float = base + up.call(pts[i])
		if i < ring.size():
			y = maxf(y, terrain.height_at(pts[i].x, pts[i].y) + 0.04)
		on.append(Vector3(pts[i].x, y, pts[i].y))
	var ix := Geometry2D.triangulate_delaunay(pts)
	for i in range(0, ix.size(), 3):
		var a := on[ix[i]]
		var b := on[ix[i + 1]]
		var d := on[ix[i + 2]]
		if (b - a).cross(d - a).y < 0.0:
			var s := b
			b = d
			d = s
		var m := (a + b + d) / 3.0
		var col := SKATE_COL
		if m.z < _line_z(foot, m.x) - 0.02 and m.z > _line_z(edge, m.x) + 0.02:
			col = e["farben"][0 if m.x < foot[1].x else (1 if m.x < foot[2].x else 2)]
		_quad(_sk, a, b, d, a, col, true)
	var turn := 1 if Geometry2D.is_polygon_clockwise(ring) else -1                 # Fläche links der Laufrichtung
	for i in ring.size():
		_skate_rim(on[i], on[posmod(i + turn, ring.size())])
	# Treppe auf der Böschung: vier Stufen, die oberste bündig mit der oberen Ebene
	var st: Array = e["treppe"]
	var paint := _st
	_st = _sk                       # _box schreibt nach _st
	for k in 4:
		var z0 := lerpf(bank[0], bank[1], k / 4.0)
		var top := base + float(e["stufe"]) * (k + 1) / 4.0
		_box(Vector3((st[0] + st[1]) * 0.5, top - 0.3, (z0 + bank[1]) * 0.5), Vector3.RIGHT, Vector3.BACK, (st[1] - st[0]) * 0.5, (bank[1] - z0) * 0.5, 0.3, SKATE_COL.darkened(0.08), true)
	_st = paint


func _ramp(c: Vector3, ux: Vector3, uz: Vector3, run: float, hw: float, h: float) -> void:
	var col := Color(0.27, 0.265, 0.25)
	var a := c - ux * run - uz * hw
	var b := c - ux * run + uz * hw
	var d := c + ux * 0.0 - uz * hw + Vector3(0, h, 0)
	var e := c + ux * 0.0 + uz * hw + Vector3(0, h, 0)
	_quad(_sk, a, b, e, d, col, true)
	_quad(_sk, c - uz * hw, c + uz * hw, e, d, col.darkened(0.2), true)


func _fence(c: Vector3, ux: Vector3, uz: Vector3, hl: float, hw: float, h: float, col := Color(0.20, 0.34, 0.26, 0.40)) -> void:
	var p := [c - ux * hl - uz * hw, c + ux * hl - uz * hw, c + ux * hl + uz * hw, c - ux * hl + uz * hw]
	for i in 4:
		var a := _auf_feld(p[i])
		var b := _auf_feld(p[(i + 1) % 4])
		if h > 2.0:
			SportFeld.gitter(self, a, b, b + Vector3(0, h, 0), a + Vector3(0, h, 0), 4, Color(0.13, 0.20, 0.15))
			for y: float in [0.05, h - 0.03]:
				SportFeld.rohr(self, a + Vector3(0, y, 0), b + Vector3(0, y, 0), 0.02, Color(0.16, 0.26, 0.20), 4)
		else:
			_net_quad(a, b, h, col)
		_col.append_array(PackedVector3Array([a, b, b + Vector3(0, h, 0), a, b + Vector3(0, h, 0), a + Vector3(0, h, 0)]))
		var n := maxi(1, int(a.distance_to(b) / 3.0))
		for k in n + 1:
			var q := a.lerp(b, float(k) / float(n))
			_box(q, ux, uz, 0.03, 0.03, h, Color(col.r, col.g, col.b).darkened(0.2))


func _tennis_lines(c: Vector3, ux: Vector3, uz: Vector3) -> void:
	var hl := 11.885
	var hw := 5.485
	var hs := 4.115                      # Einzelfeld
	var strich := func(a: Vector3, b: Vector3, w: float) -> void: _line(_auf_feld(a), _auf_feld(b), w)
	for sg: float in [-1.0, 1.0]:
		strich.call(c + ux * hl * sg - uz * hw, c + ux * hl * sg + uz * hw, 0.06)
		strich.call(c - ux * hl + uz * hw * sg, c + ux * hl + uz * hw * sg, 0.05)
		strich.call(c - ux * hl + uz * hs * sg, c + ux * hl + uz * hs * sg, 0.05)
		strich.call(c + ux * 6.4 * sg - uz * hs, c + ux * 6.4 * sg + uz * hs, 0.05)
	strich.call(c - ux * 6.4, c + ux * 6.4, 0.05)
	var a := _auf_feld(c - uz * (hw + 0.9))
	var b := _auf_feld(c + uz * (hw + 0.9))
	for p: Vector3 in [a, b]:
		SportFeld.rohr(self, p, p + Vector3(0, 1.07, 0), 0.04, Color(0.2, 0.22, 0.2))
	# Netz: in der Mitte 91 cm, an den Pfosten 107 cm hoch, oben weißes Band
	var m := _auf_feld(c)
	for h: Array in [[a, m, 1.07, 0.914], [m, b, 0.914, 1.07]]:
		var p: Vector3 = h[0]
		var q: Vector3 = h[1]
		SportFeld.gitter(self, p + Vector3(0, 0.03, 0), q + Vector3(0, 0.03, 0), q + Vector3(0, h[3], 0), p + Vector3(0, h[2], 0), 2, Color(0.10, 0.10, 0.10))
		for sg: float in [-1.0, 1.0]:
			_quad_w(_st, p + Vector3(0, h[2] - 0.06, 0), q + Vector3(0, h[3] - 0.06, 0), q + Vector3(0, h[3], 0), p + Vector3(0, h[2], 0), WHITE, ux * sg)


# --- Rundbahn ---------------------------------------------------------------------------------------------
func _track(c: Vector3, ang: float, L: float, W: float) -> void:
	if L > 300.0:
		return                                       # Galopprennbahn: das Geläuf ist Gras und liegt schon als Wiese da
	SportFeld.laufbahn(self, c, Vector3(cos(ang), 0, sin(ang)), Vector3(-sin(ang), 0, cos(ang)), L, W)


# --- Stehstufen ---------------------------------------------------------------------------------------------
func _bleachers(bl: Array) -> void:
	var c := Vector3(float(bl[0]), 0, float(bl[1]))
	var ang := float(bl[2])
	var L := float(bl[3])
	var D := float(bl[4])
	var ux := Vector3(cos(ang), 0, sin(ang))
	var uz := Vector3(-sin(ang), 0, cos(ang))
	var tow := Vector3(float(bl[5]), 0, float(bl[6]))
	if tow.length() > 0.5 and tow.dot(uz) > 0.0:
		uz = -uz                                     # uz zeigt vom Spielfeld weg (aufwärts)
	if tow.length() < 0.5:
		SportFeld.sitzstufen(self, c, ux, uz, L, D)
		return
	c.y = _ground(c, ux, uz, L * 0.5, D * 0.5)
	var rows := clampi(int(D / 0.8), 2, 30)
	var run := D / float(rows)
	var seat := Color(0.52, 0.53, 0.53)              # Farbe der Sitze ist nur für die Margon Arena belegt (grau), sonst ebenfalls neutral
	for r in rows:
		var cc := c + uz * (-D * 0.5 + (float(r) + 0.5) * run)
		_box(cc, ux, uz, L * 0.5, run * 0.5, 0.38 * float(r + 1), Color(0.62, 0.62, 0.60), r == rows - 1)
		_box(cc + Vector3(0, 0.38 * float(r + 1), 0) + uz * run * 0.15, ux, uz, L * 0.5 - 0.3, run * 0.2, 0.06, seat)
	if D >= 12.0 and L >= 40.0:
		# große Tribüne (Stadion): Pultdach über allen Reihen, hinten auf Stützen, vorn frei auskragend
		var top := 0.38 * float(rows)
		var back := c + uz * (D * 0.5)
		var front := c - uz * (D * 0.5 + 1.5)
		var r1 := back + Vector3(0, top + 3.6, 0)
		var r0 := front + Vector3(0, top + 5.2, 0)
		_quad_w(_st, r0 - ux * L * 0.5, r0 + ux * L * 0.5, r1 + ux * L * 0.5, r1 - ux * L * 0.5, Color(0.80, 0.81, 0.83), Vector3.UP)
		_quad_w(_st, r0 - ux * L * 0.5 - Vector3(0, 0.3, 0), r0 + ux * L * 0.5 - Vector3(0, 0.3, 0), r1 + ux * L * 0.5 - Vector3(0, 0.3, 0),
			r1 - ux * L * 0.5 - Vector3(0, 0.3, 0), Color(0.32, 0.33, 0.35), Vector3.DOWN)
		var trocken := Node3D.new()                     # unter dem Dach fällt kein Regen (env_manager.gd)
		trocken.add_to_group("trocken")
		trocken.transform = Transform3D(Basis(ux * L, Vector3.UP * (top + 3.9), uz * (D + 1.5)), c - uz * 0.75 + Vector3(0, (top + 3.9) * 0.5, 0))
		add_child(trocken)
		var nc := maxi(2, int(L / 10.0))
		for i in nc + 1:
			var px := -L * 0.5 + L * float(i) / float(nc)
			_box(back + ux * px - uz * 0.3, ux, uz, 0.22, 0.22, top + 3.6, Color(0.36, 0.37, 0.39), true)
			_box(c + ux * px + Vector3(0, top * 0.5, 0), ux, uz, 0.18, 0.18, top * 0.5 + 4.3, Color(0.36, 0.37, 0.39), true)


# --- Stadien ------------------------------------------------------------------------------------------------
func _stadium(sd: Dictionary) -> void:
	var c := Vector3(float(sd["x"]), 0, float(sd["z"]))
	var ang := float(sd["ang"])
	var L := float(sd["len"])
	var W := float(sd["wid"])
	var ux := Vector3(cos(ang), 0, sin(ang))
	var uz := Vector3(-sin(ang), 0, cos(ang))
	if not bool(sd.get("big", false)):
		# Masten stehen schon am Platz (sport_feld.gd), Tribünen zeigt das Luftbild an diesen Plätzen keine. Nur am Burgwartsberg
		# liegen an der Südseite vier lange Stehstufen
		if String(sd.get("name", "")) == "Stadion am Burgwartsberg":
			_bleachers([-5124.7, 3655.9, 0.11, 95.0, 3.2, 0.0, -1.0])
		return
	c.y = _ground(c, ux, uz, L * 0.5, W * 0.5) - 0.04
	# Tribünenschüssel: innen 5 m neben dem Spielfeld, 31 m tief, 19 Doppelreihen bis 21 m Höhe; Ecken geschlossen
	var il := L * 0.5 + 4.0
	var iw := W * 0.5 + 4.0
	var depth := 31.0
	var rows := 19
	var run := depth / float(rows)
	var rise := 1.08
	var y0 := 1.4
	var seat := Color(0.80, 0.60, 0.02)             # Dynamo-Gelb
	var conc := Color(0.42, 0.42, 0.41)
	var ncorner := 5
	# Umriss als geschlossener Linienzug mit Normalen nach außen: 4 Geraden + 4 Viertelkreise (Radius 0 innen)
	var ring: Array = []                              # [Punkt innen (lokal x, z), Normale (x, z)]
	for q in 4:
		var sx := 1.0 if q in [0, 3] else -1.0
		var sz := 1.0 if q in [0, 1] else -1.0
		for k in ncorner + 1:
			var a := PI * 0.5 * float(k) / float(ncorner)
			var nx := cos(a) if q in [0, 2] else sin(a)
			var nz := sin(a) if q in [0, 2] else cos(a)
			ring.append([Vector2(il * sx, iw * sz), Vector2(nx * sx, nz * sz)])
	# Reihenfolge so, dass der Zug umläuft: Quadranten 0 (+,+), 1 (−,+), 2 (−,−), 3 (+,−)
	var loop: Array = []
	var qs := [[1.0, 1.0, false], [-1.0, 1.0, true], [-1.0, -1.0, false], [1.0, -1.0, true]]
	for q in 4:
		var sx2: float = qs[q][0]
		var sz2: float = qs[q][1]
		var rev: bool = qs[q][2]
		for k in ncorner + 1:
			var f := float(k) / float(ncorner)
			if rev:
				f = 1.0 - f
			var a2 := PI * 0.5 * f
			loop.append([Vector2(il * sx2, iw * sz2), Vector2(cos(a2) * sx2, sin(a2) * sz2)])
	var nl := loop.size()
	var world := func(p: Vector2, y: float) -> Vector3:
		return c + ux * p.x + uz * p.y + Vector3(0, y, 0)
	for i in nl:
		var j := (i + 1) % nl
		var p0: Vector2 = loop[i][0]
		var n0: Vector2 = loop[i][1]
		var p1: Vector2 = loop[j][0]
		var n1: Vector2 = loop[j][1]
		# Brüstung vor der ersten Reihe
		var inw: Vector3 = -(ux * n0.x + uz * n0.y)          # zum Spielfeld
		_quad_w(_st, world.call(p0, 0.0), world.call(p1, 0.0), world.call(p1, y0), world.call(p0, y0), conc.darkened(0.15), inw, true)
		for r in rows:
			var d0 := float(r) * run
			var d1 := float(r + 1) * run
			var ya := y0 + float(r) * rise
			var col := seat if r < rows - 2 else Color(0.12, 0.12, 0.13)
			if r % 6 == 5:
				col = conc                                 # Umgang
			_quad_w(_st, world.call(p0 + n0 * d0, ya), world.call(p1 + n1 * d0, ya), world.call(p1 + n1 * d1, ya), world.call(p0 + n0 * d1, ya), col, Vector3.UP)
			_quad_w(_st, world.call(p0 + n0 * d1, ya), world.call(p1 + n1 * d1, ya), world.call(p1 + n1 * d1, ya + rise), world.call(p0 + n0 * d1, ya + rise), col.darkened(0.18), inw)
		# Außenwand und Dach
		var top := y0 + float(rows) * rise
		var o0: Vector2 = p0 + n0 * (depth + 0.6)
		var o1: Vector2 = p1 + n1 * (depth + 0.6)
		_quad_w(_st, world.call(o1, 0.0), world.call(o0, 0.0), world.call(o0, top + 2.0), world.call(o1, top + 2.0), Color(0.80, 0.80, 0.78), -inw, true)
		_quad_w(_st, world.call(o1, top + 2.0), world.call(o0, top + 2.0), world.call(o0, top + 3.4), world.call(o1, top + 3.4), seat, -inw)
		# Rückseite der obersten Reihen (von außen/oben sichtbar)
		_quad_w(_st, world.call(p0 + n0 * depth, top), world.call(p1 + n1 * depth, top), world.call(o1, top), world.call(o0, top), conc, Vector3.UP)
		var r_in0: Vector2 = p0 + n0 * 2.0
		var r_in1: Vector2 = p1 + n1 * 2.0
		var r_out0: Vector2 = p0 + n0 * (depth + 3.5)
		var r_out1: Vector2 = p1 + n1 * (depth + 3.5)
		var ry_in := top + 6.5
		var ry_out := top + 4.0
		# Dach: lichtdurchlässige Eindeckung (wirft keinen Schatten auf die Ränge), Rand als heller Träger
		_used_net = true
		_quad(_net, world.call(r_in0, ry_in), world.call(r_in1, ry_in), world.call(r_out1, ry_out), world.call(r_out0, ry_out), Color(0.90, 0.92, 0.95, 0.80))
		_quad_w(_st, world.call(r_in0, ry_in - 0.3), world.call(r_in1, ry_in - 0.3), world.call(r_in1, ry_in), world.call(r_in0, ry_in), Color(0.95, 0.95, 0.9), inw)
		_quad_w(_st, world.call(r_out0, ry_out - 0.3), world.call(r_out1, ry_out - 0.3), world.call(r_out1, ry_out), world.call(r_out0, ry_out), Color(0.85, 0.86, 0.87), -inw)
		# Dachträger und Stütze je Abschnitt
		var mo: Vector2 = p0 + n0 * (depth + 2.2)
		var tdir := Vector3(n0.x, 0, n0.y)
		var wdir := ux * n0.x + uz * n0.y
		var sdir := Vector3(-wdir.z, 0, wdir.x)
		_box(world.call(mo, 0.0), sdir, wdir, 0.35, 0.35, top + 4.1, Color(0.42, 0.44, 0.47), true)
		var ta: Vector3 = world.call(r_in0, ry_in - 0.9)
		var tb: Vector3 = world.call(r_out0, ry_out - 0.9)
		var tn := sdir * 0.18
		_quad(_st, ta - tn, tb - tn, tb - tn + Vector3(0, 0.6, 0), ta - tn + Vector3(0, 0.6, 0), Color(0.42, 0.44, 0.47))
		_quad(_st, tb + tn, ta + tn, ta + tn + Vector3(0, 0.6, 0), tb + tn + Vector3(0, 0.6, 0), Color(0.42, 0.44, 0.47))
		if tdir.length() < 0.0:
			pass
	# Schriftzug auf den Längstribünen (schwarze Sitze): als Schrift auf der Tribünenschräge
	var slope := atan2(rise, run)
	for sg in [-1.0, 1.0]:
		var lb := Label3D.new()
		lb.text = "DYNAMO"
		lb.font_size = 96
		lb.pixel_size = 0.115
		lb.modulate = Color(0.06, 0.06, 0.07)
		lb.outline_size = 0
		lb.double_sided = false
		lb.shaded = true
		var mid_d := depth * 0.48
		var pos: Vector3 = c + uz * (iw + mid_d) * sg + Vector3(0, y0 + mid_d / run * rise + 0.75, 0)
		# Schriftfläche: X entlang der Tribüne, Y die Schräge hinauf, Normale zum Spielfeld und nach oben
		var up_dir: Vector3 = (uz * sg * cos(slope) + Vector3(0, sin(slope), 0)).normalized()
		var x_dir: Vector3 = -ux * sg
		var z_dir: Vector3 = x_dir.cross(up_dir).normalized()
		lb.transform = Transform3D(Basis(x_dir, up_dir, z_dir), pos)
		lb.visibility_range_end = 700.0
		add_child(lb)
