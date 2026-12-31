class_name Allotments
extends Node3D
## Kleingartenanlagen einer Kachel (Pipeline tools/allotments.py -> city["allotments"]): Parzellen mit Hecke oder
## Zaun, Laube, Beeten, Gewächshaus und Kieswegen. Obstbäume laufen über die normale Baumdarstellung.
## Hecken und Beetpflanzen sind Laubnetze aus TreeModels, alles Feste teilt sich shaders/garden.gdshader.

# Anstriche als Farbmuster (sRGB); hellster Ton ~0,6 linear, sonst brennen die Lauben unter dem Sonnenlicht aus
const WALLS := [Color(0.80, 0.77, 0.69), Color(0.50, 0.33, 0.21), Color(0.36, 0.26, 0.19), Color(0.74, 0.65, 0.43),
	Color(0.38, 0.47, 0.36), Color(0.52, 0.20, 0.16), Color(0.72, 0.73, 0.72), Color(0.38, 0.47, 0.55)]
const ROOFS := [Color(0.21, 0.21, 0.22), Color(0.36, 0.17, 0.13), Color(0.24, 0.27, 0.24), Color(0.33, 0.31, 0.29),
	Color(0.17, 0.22, 0.18)]
enum {PLAIN, BOARDS, SHINGLE, WINDOW, SOIL, WAVE, LATH, DOOR, WIRE}
const GartenLod := preload("res://scripts/garten_lod.gd")
const GROUP := 48.0               # Hecken und Pflanzen je 48-m-Feld zusammenfassen
const VIS := 650.0
## Laubnetze der Hecken bis hierher, dahinter ein schlichter Körper: 24.000 Stücke standen in Löbtau in Sichtweite, jedes in der
## gröbsten Stufe noch mit 230 Dreiecken
const NETZ := 90.0
const KOERPER := Vector2(1.42, 1.0)      # Höhe gegen die der Hecke, Dicke in Metern: das Laub steht über die Maße des Modells hinaus

var terrain: Terrain
var _col := PackedVector3Array()
var _tools := {}                  # [Stoffart, Feld x, Feld z] -> SurfaceTool
var _hedge := {}                  # Feld -> [Transform3D]
var _koerper: Array = []          # Hecken für die Ferne, Stücke bis 8 m
var _green := {}                  # Feld -> {Strauchmodell: [Transform3D]}
var _cards := {}                  # Feld -> [[Transform3D], [Color]]

static var _mats := {}


static func _mat(key: String) -> Material:
	if _mats.has(key):
		return _mats[key]
	var m: Material
	match key:
		"lane":
			m = TexLib.tri_material("gravel", 0.95)
		"glass":
			var g := StandardMaterial3D.new()
			g.albedo_color = Color(0.72, 0.84, 0.86, 0.32)
			g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			g.roughness = 0.08
			g.metallic = 0.2
			g.cull_mode = BaseMaterial3D.CULL_DISABLED
			m = g
		_:
			var v := ShaderMaterial.new()
			v.shader = load("res://shaders/garden.gdshader")
			m = v
	_mats[key] = m
	return m


## Netz einer Stoffart je 250-m-Feld. Mit einem Netz je Kachel fehlten Lauben und Zäune, sobald die Kachelmitte weiter als
## die Sichtweite weg war.
func _tool(kind: String, x: float, z: float) -> SurfaceTool:
	var ck := [kind, floori(x / 250.0), floori(z / 250.0)]
	if not _tools.has(ck):
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		_tools[ck] = s
	return _tools[ck]


func build(t: Terrain, data: Dictionary) -> void:
	terrain = t
	if data.is_empty():
		return
	for h in data.get("huts", []):
		_hut(_tool("paint", h[0], h[1]), h)
	for h in data.get("hedges", []):
		var kind := int(h[5])
		if kind == 0:
			_hedge_row(Vector2(h[0], h[1]), Vector2(h[2], h[3]), float(h[4]))
		elif kind == 1:
			_wall(_tool("paint", h[0], h[1]), Vector2(h[0], h[1]), Vector2(h[2], h[3]), float(h[4]), Color(0.50, 0.40, 0.30), LATH)
		else:
			_wall(_tool("wire", h[0], h[1]), Vector2(h[0], h[1]), Vector2(h[2], h[3]), float(h[4]), Color(0.30, 0.40, 0.33), WIRE)
	for b in data.get("beds", []):
		_bed(_tool("paint", b[0], b[1]), b)
	for g in data.get("glass", []):
		_glasshouse(_tool("glass", g[0], g[1]), _tool("paint", g[0], g[1]), g)
	for ln in data.get("lanes", []):
		if ln.is_empty():
			continue
		var m: Array = ln[ln.size() / 2]
		_lane(_tool("lane", m[0], m[1]), ln)
	for ck in _tools:
		var k: String = ck[0]
		var s: SurfaceTool = _tools[ck]
		var mesh := s.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
		if mesh.get_surface_count() == 0:
			continue
		mesh.surface_set_material(0, _mat(k))
		if k in ["paint", "wire"]:
			(_mat(k) as ShaderMaterial).set_shader_parameter("noise_tex", terrain.material.get_shader_parameter("noise_tex"))
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.visibility_range_end = RenderUtil.cell_range(VIS if k != "lane" else 900.0, RenderUtil.mesh_half(mesh))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if k in ["lane", "glass", "wire"] else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		add_child(mi)
	_tools.clear()
	_plants()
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


func _quad(s: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, solid := false, part := PLAIN, unit := false) -> void:
	## Viereck a-b-c-d, Normale aus der Reihenfolge (von außen gegen den Uhrzeigersinn gesehen). UV in Metern: u entlang
	## a-b, v von a-b nach oben; unit = 0..1 über die Fläche. UV2 = Bauteil, Höhe der Fläche bzw. Zufall.
	var n := (b - a).cross(c - a).normalized()      # sichtbare Seite (Godot: im Uhrzeigersinn)
	var u := (b - a).normalized()
	var w := u.cross(n)
	if w.dot(d - a) < 0.0:
		w = -w
	var len := absf((d - a).dot(w))
	for p in [a, c, b, a, d, c]:
		var q: Vector3 = p - a
		var uv := Vector2(q.dot(u), q.dot(w))
		if unit:
			uv = Vector2(uv.x / maxf((b - a).length(), 0.01), uv.y / maxf(len, 0.01))
		s.set_normal(n)
		s.set_color(col)
		s.set_uv(uv)
		s.set_uv2(Vector2(float(part), len if part in [LATH, WIRE] else fposmod(a.x * 0.37 + a.z * 0.71, 1.0)))
		s.add_vertex(p)
		if solid:
			_col.append(p)


func _out(s: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, solid := false, part := PLAIN) -> void:
	## wie _quad, sichtbare Seite umgekehrt (Wände und Dächer waren vorher nur von innen zu sehen)
	_quad(s, b, a, d, c, col, solid, part)


func _gable(s: SurfaceTool, a: Vector3, b: Vector3, t: Vector3, col: Color) -> void:
	var u := (a - b).normalized()
	for p in [b, t, a]:
		s.set_normal((b - a).cross(t - a).normalized() * -1.0)
		s.set_color(col)
		s.set_uv(Vector2((p - b).dot(u), p.y - a.y))
		s.set_uv2(Vector2(BOARDS, 0.3))
		s.add_vertex(p)


func _box(s: SurfaceTool, c: Vector3, ux: Vector3, uz: Vector3, hx: float, hz: float, h: float, col: Color, solid := false, top := true, part := PLAIN, top_part := PLAIN) -> void:
	var p := [c - ux * hx - uz * hz, c + ux * hx - uz * hz, c + ux * hx + uz * hz, c - ux * hx + uz * hz]
	var up := Vector3(0, h, 0)
	for i in 4:
		var a: Vector3 = p[i]
		var b: Vector3 = p[(i + 1) % 4]
		_out(s, a, b, b + up, a + up, col, solid, part)
	if top:
		_out(s, p[0] + up, p[1] + up, p[2] + up, p[3] + up, col, solid, top_part)


# --- Hecken und Beetpflanzen -----------------------------------------------------------------------------------

static func _slot(d: Dictionary, x: float, z: float, empty: Variant) -> Variant:
	var k := Vector2i(floori(x / GROUP), floori(z / GROUP))
	if not d.has(k):
		d[k] = empty
	return d[k]


func _hedge_row(a: Vector2, b: Vector2, h: float) -> void:
	## Heckenstücke von rund einem Meter hintereinander, jedes leicht anders in Höhe und Dicke, abwechselnd gedreht
	var d := b - a
	var L := d.length()
	if L < 0.3:
		return
	var n := maxi(1, int(round(L / 1.05)))
	var t := d / L
	var step := L / n
	for i in n:
		var p := a + t * (i + 0.5) * step
		var r := TreeModels.hash01(p.x, p.y)
		var yaw := atan2(-t.y, t.x) + (PI if r > 0.5 else 0.0)
		var y0 := terrain.height_at(p.x - t.x * step * 0.5, p.y - t.y * step * 0.5)
		var y1 := terrain.height_at(p.x + t.x * step * 0.5, p.y + t.y * step * 0.5)
		var bs := Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(step * 1.06, h * lerpf(0.95, 1.06, r), lerpf(0.9, 1.12, fposmod(r * 7.3, 1.0))))
		_slot(_hedge, p.x, p.y, []).append(Transform3D(bs, Vector3(p.x, minf(y0, y1) - 0.05, p.y)))
	var w := maxi(1, ceili(L / 8.0))
	for i in w:
		var p := a + d * (float(i) / w)
		var q := a + d * (float(i + 1) / w)
		var u := Vector3(p.x, terrain.height_at(p.x, p.y) - 0.05, p.y)
		var v := Vector3(q.x, terrain.height_at(q.x, q.y) - 0.05, q.y)
		_koerper.append(Transform3D(Basis(v - u, Vector3(0, h * KOERPER.x, 0), Vector3(-t.y, 0, t.x) * KOERPER.y), (u + v) * 0.5))
	# feste Form: eine schlichte Wand je Abschnitt
	var m := maxi(1, int(ceil(L / 4.0)))
	var nn := Vector3(-t.y, 0, t.x) * 0.3
	var up := Vector3(0, h, 0)
	for i in m:
		var p := a + d * (float(i) / m)
		var q := a + d * (float(i + 1) / m)
		var p3 := Vector3(p.x, terrain.height_at(p.x, p.y) - 0.05, p.y)
		var q3 := Vector3(q.x, terrain.height_at(q.x, q.y) - 0.05, q.y)
		for f in [[p3 + nn, q3 + nn], [q3 - nn, p3 - nn]]:
			var e0: Vector3 = f[0]
			var e1: Vector3 = f[1]
			_col.append_array(PackedVector3Array([e0, e1 + up, e1, e0, e0 + up, e1 + up]))


func _plants() -> void:
	if not _hedge.is_empty():
		var lod := GartenLod.new()
		add_child(lod)
		lod.feld = GROUP
		for k in _hedge:
			lod.stuecke("hecke_a", _hedge[k], NETZ, true)
		lod.feld = 250.0
		lod.koerper_ab["hecke_a Körper"] = NETZ
		lod.fern("hecke_a Körper", _koerper, TreeModels.hecken_koerper("hecke_a", true), null, VIS)
		_koerper.clear()
	for k in _green:
		for m in _green[k]:
			GroundCover.add_shrubs(self, m, _green[k][m], GROUP * 0.7, 160.0, true, true)
	if _cards.is_empty():
		return
	if not _mats.has("card"):
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/veg_card.gdshader")
		sm.set_shader_parameter("grass_col", TreeModels.tex("veg_grass_col"))
		_mats["card"] = sm
		_mats["card_mesh"] = _cross()
	for k in _cards:
		var t := Nahteile.Teil.new()
		t.netz = _mats["card_mesh"]
		t.stoff = _mats["card"]
		t.eigen = true
		t.bis = 110.0
		Nahteile.an(self).legen(t, _cards[k][0], Transform3D.IDENTITY, [], _cards[k][1])
	_hedge.clear()
	_green.clear()
	_cards.clear()


static func _cross() -> ArrayMesh:
	## drei gekreuzte Karten 1 x 1
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 3:
		var u := Vector3(cos(i * PI / 3.0), 0, sin(i * PI / 3.0)) * 0.5
		var n := Vector3(-u.z, 0, u.x).normalized()
		var p := [-u, u, u + Vector3.UP, -u + Vector3.UP]
		var t := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		for j in [0, 1, 2, 0, 2, 3]:
			st.set_normal(n)
			st.set_uv(t[j])
			st.add_vertex(p[j])
	return st.commit()


func _hut(s: SurfaceTool, h: Array) -> void:
	var rot := float(h[3])
	var ux := Vector3(cos(rot), 0, sin(rot))
	var uz := Vector3(-sin(rot), 0, cos(rot))
	var hw := float(h[4]) * 0.5
	var hd := float(h[5]) * 0.5
	var wh := float(h[6])
	var c := Vector3(float(h[0]), 0.0, float(h[1]))
	var y := 1e9
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var q: Vector3 = c + ux * hw * sx + uz * hd * sz
			y = minf(y, terrain.height_at(q.x, q.z))
	c.y = y - 0.1
	var wall: Color = WALLS[int(h[7]) % WALLS.size()]
	var roof: Color = ROOFS[int(h[8]) % ROOFS.size()]
	var form := int(h[9])
	_box(s, c, ux, uz, hw, hd, wh + 0.1, wall, true, form == 2, BOARDS)
	var top := c + Vector3(0, wh + 0.1, 0)
	var ov := 0.3
	if form == 2:
		# Flachdach mit Überstand
		_box(s, top, ux, uz, hw + ov, hd + ov, 0.12, roof, false, true, PLAIN, SHINGLE)
	elif form == 1:
		# Pultdach: vorn hoch, hinten niedrig
		var a := top - ux * (hw + ov) - uz * (hd + ov) + Vector3(0, 0.7, 0)
		var b := top + ux * (hw + ov) - uz * (hd + ov) + Vector3(0, 0.7, 0)
		var cc := top + ux * (hw + ov) + uz * (hd + ov)
		var d := top - ux * (hw + ov) + uz * (hd + ov)
		_out(s, a, b, cc, d, roof, false, WAVE)
		_quad(s, a, b, cc, d, roof.darkened(0.3))
		_out(s, top - ux * hw - uz * hd, top + ux * hw - uz * hd, b - ux * ov + uz * ov, a + ux * ov + uz * ov, wall, false, BOARDS)
		for sx in [-1.0, 1.0]:
			var p0: Vector3 = top + ux * hw * sx - uz * hd
			var p1: Vector3 = top + ux * hw * sx + uz * hd
			if sx > 0:
				_out(s, p0, p1, p1, p0 + Vector3(0, 0.7, 0), wall, false, BOARDS)
			else:
				_out(s, p1, p0, p0 + Vector3(0, 0.7, 0), p1, wall, false, BOARDS)
	else:
		# Satteldach, First entlang der Tiefe
		var rh := 0.55 + hw * 0.35
		var r0 := top - uz * (hd + ov) + Vector3(0, rh, 0)
		var r1 := top + uz * (hd + ov) + Vector3(0, rh, 0)
		for sx in [-1.0, 1.0]:
			var e0: Vector3 = top + ux * (hw + ov) * sx - uz * (hd + ov) - Vector3(0, ov * rh / hw, 0)
			var e1: Vector3 = top + ux * (hw + ov) * sx + uz * (hd + ov) - Vector3(0, ov * rh / hw, 0)
			if sx > 0:
				_out(s, e0, e1, r1, r0, roof, false, SHINGLE)
				_quad(s, e0, e1, r1, r0, roof.darkened(0.3))
			else:
				_out(s, e1, e0, r0, r1, roof, false, SHINGLE)
				_quad(s, e1, e0, r0, r1, roof.darkened(0.3))
		for sz in [-1.0, 1.0]:                           # Giebeldreiecke
			var g0: Vector3 = top - ux * hw + uz * hd * sz
			var g1: Vector3 = top + ux * hw + uz * hd * sz
			var gt: Vector3 = top + uz * hd * sz + Vector3(0, rh, 0)
			if sz > 0:
				_gable(s, g1, g0, gt, wall)
			else:
				_gable(s, g0, g1, gt, wall)
	# Tür und Fenster zur Wegseite (−uz)
	var f := c - uz * (hd + 0.02)
	var door := Color(0.42, 0.31, 0.21)
	var dx := -hw * 0.35
	_quad(s, f + ux * (dx + 0.42) + Vector3(0, 0.1, 0), f + ux * (dx - 0.42) + Vector3(0, 0.1, 0),
		f + ux * (dx - 0.42) + Vector3(0, 2.0, 0), f + ux * (dx + 0.42) + Vector3(0, 2.0, 0), door, false, DOOR)
	var wx := hw * 0.45
	_quad(s, f + ux * (wx + 0.5) + Vector3(0, 1.0, 0), f + ux * (wx - 0.5) + Vector3(0, 1.0, 0),
		f + ux * (wx - 0.5) + Vector3(0, 1.9, 0), f + ux * (wx + 0.5) + Vector3(0, 1.9, 0), Color(0.80, 0.79, 0.75), false, WINDOW, true)


func _wall(s: SurfaceTool, a: Vector2, b: Vector2, h: float, col: Color, part: int) -> void:
	## Lattenzaun bzw. Maschendraht: eine Fläche, Latten schneidet der Shader aus
	var d := b - a
	var L := d.length()
	if L < 0.3:
		return
	var n := maxi(1, int(ceil(L / 4.0)))
	var up := Vector3(0, h, 0)
	for i in n:
		var p := a + d * (float(i) / n)
		var q := a + d * (float(i + 1) / n)
		var p3 := Vector3(p.x, terrain.height_at(p.x, p.y) - 0.05, p.y)
		var q3 := Vector3(q.x, terrain.height_at(q.x, q.y) - 0.05, q.y)
		_quad(s, p3, q3, q3 + up, p3 + up, col, false, part)
		_quad(s, q3, p3, p3 + up, q3 + up, col, false, part)        # Rückseite


func _bed(s: SurfaceTool, b: Array) -> void:
	var rot := float(b[2])
	var ux := Vector3(cos(rot), 0, sin(rot))                # Längsrichtung
	var uz := Vector3(-sin(rot), 0, cos(rot))
	var hw := float(b[3]) * 0.5
	var hl := float(b[4]) * 0.5
	var c := Vector3(float(b[0]), 0, float(b[1]))
	var pts: Array = []
	for q in [c - ux * hl - uz * hw, c + ux * hl - uz * hw, c + ux * hl + uz * hw, c - ux * hl + uz * hw]:
		pts.append(Vector3(q.x, terrain.height_at(q.x, q.z), q.z))
	# leicht gewölbte Erde: Ränder auf Geländehöhe, Mitte 9 cm höher
	var m0: Vector3 = (pts[0] + pts[3]) * 0.5 + ux * 0.15 + Vector3(0, 0.09, 0)
	var m1: Vector3 = (pts[1] + pts[2]) * 0.5 - ux * 0.15 + Vector3(0, 0.09, 0)
	_quad(s, pts[1], pts[0], m0, m1, Color.WHITE, false, SOIL)
	_quad(s, pts[3], pts[2], m1, m0, Color.WHITE, false, SOIL)
	var flowers := int(b[5]) == 1
	var kind := TreeModels.hash01(c.x, c.z)
	for row in 3:
		var off := (float(row) - 1.0) * hw * 0.6
		var rk := fposmod(kind * 7.0 + row * 0.37, 1.0)
		var gap := lerpf(0.28, 0.5, rk)
		var x := -hl + 0.3
		while x < hl - 0.25:
			var q := c + ux * (x + (TreeModels.hash01(x, c.z) - 0.5) * 0.1) + uz * (off + (TreeModels.hash01(c.x, x) - 0.5) * 0.08)
			var r := TreeModels.hash01(q.x, q.z)
			q.y = terrain.height_at(q.x, q.z) + 0.09 * (1.0 - absf(off) / hw)
			x += gap
			if r < 0.08:
				continue                                       # Lücke: abgeerntet
			var yaw := Basis(Vector3.UP, r * TAU)
			if flowers or rk > 0.62:
				var layer := 4.0 if flowers else 6.0            # Blumen bzw. breitblättriges Gemüse
				var w := lerpf(0.42, 0.62, r) if flowers else lerpf(0.38, 0.5, r)
				var hh := lerpf(0.42, 0.68, r) if flowers else lerpf(0.24, 0.36, r)
				var slot: Array = _slot(_cards, q.x, q.z, [[], []])
				slot[0].append(Transform3D(yaw.scaled(Vector3(w, hh, w)), q))
				slot[1].append(Color(layer, r, 0, 0))
			else:
				var k: float = lerpf(0.20, 0.34, fposmod(r * 5.0, 1.0)) * lerpf(0.8, 1.25, rk)
				var dd: Dictionary = _slot(_green, q.x, q.z, {})
				if not dd.has("strauch_b"):
					dd["strauch_b"] = []
				dd["strauch_b"].append(Transform3D(yaw.scaled(Vector3(k, k * 1.1, k)), q))


func _glasshouse(sg: SurfaceTool, sp: SurfaceTool, g: Array) -> void:
	var rot := float(g[2])
	var ux := Vector3(cos(rot), 0, sin(rot))
	var uz := Vector3(-sin(rot), 0, cos(rot))
	var c := Vector3(float(g[0]), 0, float(g[1]))
	c.y = terrain.height_at(c.x, c.z) - 0.05
	_box(sg, c, ux, uz, 1.0, 1.5, 1.7, Color.WHITE, false, false)
	var top := c + Vector3(0, 1.7, 0)
	var r0 := top - uz * 1.5 + Vector3(0, 0.55, 0)
	var r1 := top + uz * 1.5 + Vector3(0, 0.55, 0)
	_quad(sg, top + ux - uz * 1.5, top + ux + uz * 1.5, r1, r0, Color.WHITE)
	_quad(sg, top - ux + uz * 1.5, top - ux - uz * 1.5, r0, r1, Color.WHITE)
	# Sockel und Rahmen
	_box(sp, c, ux, uz, 1.03, 1.53, 0.25, Color(0.55, 0.55, 0.53), true)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_box(sp, c + ux * sx + uz * 1.5 * sz, ux, uz, 0.025, 0.025, 1.7, Color(0.82, 0.84, 0.84), false, false)


func _lane(s: SurfaceTool, ln: Array) -> void:
	for i in ln.size() - 1:
		var a := Vector2(ln[i][0], ln[i][1])
		var b := Vector2(ln[i + 1][0], ln[i + 1][1])
		var d := b - a
		var L := d.length()
		if L < 0.5:
			continue
		var t := d / L
		var nn := Vector2(-t.y, t.x) * 1.3
		var n := maxi(1, int(ceil(L / 3.0)))
		for k in n:
			var p := a + d * (float(k) / n)
			var q := a + d * (float(k + 1) / n)
			var pts: Array = []
			for v in [p - nn, q - nn, q + nn, p + nn]:
				pts.append(Vector3(v.x, terrain.height_at(v.x, v.y) + 0.05, v.y))
			for idx in [0, 2, 1, 0, 3, 2]:
				var v3: Vector3 = pts[idx]
				s.set_normal(Vector3.UP)
				s.set_color(Color.WHITE)
				s.set_uv(Vector2(v3.x, v3.z) * 0.4)
				s.add_vertex(v3)
