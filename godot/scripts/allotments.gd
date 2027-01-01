class_name Allotments
extends Node3D
## Kleingartenanlagen einer Kachel (Pipeline tools/allotments.py -> city["allotments"]): Parzellen mit Hecke oder
## Zaun, Laube, Beeten, Gewächshaus und Kieswegen. Obstbäume laufen über die normale Baumdarstellung.
## Hecken und Beetpflanzen sind Laubnetze aus TreeModels, alles Feste teilt sich shaders/garden.gdshader.
##
## Die Anlagen an der Hans-Sachs-Straße sind vermessen (tools/gorki/garten.py, eingesetzt von gorki.gd) und bringen mehr mit: "gates" für die
## Pforten, "dinge" für Platten, Sitzplätze, Tonnen, Komposter und Becken, dazu je Laube Dachton, Firstrichtung und Dachhöhe. Wo das fehlt,
## entscheidet der Ort der Laube über ihre Form, damit sie bei jedem Laden gleich aussieht.
##
## Sichtweiten nach Größe: Lauben und Beete bis VIS, Zäune und Kleinteile nur nah. Schatten werfen Lauben und nahe Zäune, sonst nichts.

# Anstriche als Farbmuster (sRGB); hellster Ton ~0,6 linear, sonst brennen die Lauben unter dem Sonnenlicht aus
const WALLS := [Color(0.78, 0.75, 0.67), Color(0.48, 0.32, 0.21), Color(0.35, 0.26, 0.19), Color(0.72, 0.64, 0.44),
	Color(0.36, 0.42, 0.33), Color(0.44, 0.20, 0.16), Color(0.70, 0.70, 0.67), Color(0.42, 0.46, 0.48)]
const PUTZTON := [0, 3, 6]        # diese Anstriche gibt es auch auf Rauputz, die übrigen sind Holzlasuren
const ROOFS := [Color(0.21, 0.21, 0.22), Color(0.36, 0.17, 0.13), Color(0.24, 0.27, 0.24), Color(0.33, 0.31, 0.29),
	Color(0.17, 0.22, 0.18)]
const HOLZ := Color(0.50, 0.40, 0.30)
## Farbe der Wege nach dem Luftbild 2026. Alpha 0: Erde, an deren Rand Gras hereinwächst
const BELAG := {"erde": Color(0.45, 0.405, 0.345, 0.0), "kies": Color(0.46, 0.43, 0.38), "asphalt": Color(0.37, 0.37, 0.37)}
const DRAHT := Color(0.30, 0.40, 0.33)
enum {PLAIN, BOARDS, SHINGLE, WINDOW, SOIL, WAVE, LATH, DOOR, WIRE, SLABS, FELT, RENDER, WATER, UPRIGHT, PATH}
const GartenLod := preload("res://scripts/garten_lod.gd")
const GROUP := 32.0               # Hecken im mittleren Abstand je 32-m-Feld zusammenfassen
const KARTEN := 70.0              # so weit stehen Blumen und Blattgemüse
const VIS := 650.0
## Stoffart -> [Werkstoff, Feldgröße, Sichtweite, wirft Schatten, Schatten nur bis]
const ARTEN := {
	"paint": ["paint", 250.0, VIS, true, 0.0],              # Lauben
	"boden": ["paint", 250.0, VIS, false, 0.0],             # Beete und Platten: flach, ihr Schatten wäre nie zu sehen
	"klein": ["paint", 125.0, 90.0, false, 0.0],            # Fensterläden, Rinnen, Tonnen, Möbel
	"latten": ["zaun", 125.0, 260.0, true, 40.0],
	"wire": ["zaun", 125.0, 130.0, false, 0.0],             # dahinter deckt das Geflecht nur noch ein Achtel
	"glass": ["glass", 250.0, 450.0, false, 0.0],
	"wege": ["paint", 125.0, 450.0, false, 0.0],
}
## Laubnetze der Hecken bis hierher, dahinter ein schlichter Körper: 24.000 Stücke standen in Löbtau in Sichtweite, jedes in der
## gröbsten Stufe noch mit 230 Dreiecken
const NETZ := 56.0
const KOERPER := Vector2(1.42, 1.0)      # Höhe gegen die der Hecke, Dicke in Metern: das Laub steht über die Maße des Modells hinaus

var terrain: Terrain
var _col := PackedVector3Array()
var _tools := {}                  # [Stoffart, Feld x, Feld z] -> SurfaceTool
var _hedge: Array = []            # Heckenstücke von rund einem Meter
var _koerper: Array = []          # Hecken für die Ferne, Stücke bis 8 m
var _green: Array = []            # Gemüse als Laubnetz
var _busch := {}                  # Strauchart -> Lagen; die Höhe steht im Maßstab, geteilt wird durch die Höhe des Modells
var _cards: Array = [[], []]      # Blumen und Blattgemüse als Karten: Lagen, Schichten

static var _mats := {}


static func _mat(key: String) -> Material:
	if _mats.has(key):
		return _mats[key]
	var m: Material
	match key:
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
			v.shader = load("res://shaders/garden_zaun.gdshader" if key == "zaun" else "res://shaders/garden.gdshader")
			m = v
	_mats[key] = m
	return m


## Netz einer Stoffart je Feld. Mit einem Netz je Kachel fehlten Lauben und Zäune, sobald die Kachelmitte weiter als
## die Sichtweite weg war.
func _tool(kind: String, x: float, z: float) -> SurfaceTool:
	var feld: float = ARTEN[kind][1]
	var ck := [kind, floori(x / feld), floori(z / feld)]
	if not _tools.has(ck):
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		_tools[ck] = s
	return _tools[ck]


func build(t: Terrain, data: Dictionary) -> void:
	terrain = t
	if data.is_empty():
		return
	_collect(data)
	_commit()


func _collect(data: Dictionary) -> void:
	for h in data.get("huts", []):
		_hut(h)
	var hecken: Array = data.get("hedges", [])
	for h in hecken:
		var kind := int(h[5])
		if kind == 0:
			_hedge_row(Vector2(h[0], h[1]), Vector2(h[2], h[3]), float(h[4]))
		elif kind == 1:
			_wall(_tool("latten", h[0], h[1]), Vector2(h[0], h[1]), Vector2(h[2], h[3]), float(h[4]), HOLZ, LATH)
		else:
			_wall(_tool("wire", h[0], h[1]), Vector2(h[0], h[1]), Vector2(h[2], h[3]), float(h[4]), DRAHT, WIRE)
	_gaps(hecken.slice(0, int(data.get("vermessen_ab", hecken.size()))))      # vermessene Zäune nennen ihre Pforten selbst
	for g in data.get("gates", []):
		_gate(Vector2(g[0], g[1]), float(g[2]), 1.0, int(g[4]), float(g[5]), int(g[3]) == 1)
	for b in data.get("beds", []):
		_bed(_tool("boden", b[0], b[1]), b)
	for g in data.get("glass", []):
		_glasshouse(_tool("glass", g[0], g[1]), _tool("paint", g[0], g[1]), g)
	for d in data.get("dinge", []):
		_thing(d)
	for ln in data.get("lanes", []):
		# Nur vermessene Wege. Die Rasterwege der Pipeline waren wegen des falschen Umlaufsinns nie zu sehen und lägen neben den echten
		if not ln.is_empty() and (ln[0] as Array).size() > 3:
			var m: Array = ln[ln.size() / 2]
			_lane(_tool("wege", m[0], m[1]), ln)


func _commit() -> void:
	for ck in _tools:
		var art: Array = ARTEN[ck[0]]
		var mesh: ArrayMesh = (_tools[ck] as SurfaceTool).commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
		if mesh.get_surface_count() == 0:
			continue
		mesh.surface_set_material(0, _mat(art[0]))
		if art[0] in ["paint", "zaun"]:
			(_mat(art[0]) as ShaderMaterial).set_shader_parameter("noise_tex", terrain.material.get_shader_parameter("noise_tex"))
		var halb := RenderUtil.mesh_half(mesh)
		_show(mesh, RenderUtil.cell_range(art[2], halb), GeometryInstance3D.SHADOW_CASTING_SETTING_ON if art[3] and art[4] == 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		if art[4] > 0.0:
			_show(mesh, float(art[4]) + halb, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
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


func _show(mesh: Mesh, weit: float, schatten: GeometryInstance3D.ShadowCastingSetting) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.visibility_range_end = weit
	mi.cast_shadow = schatten
	add_child(mi)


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
		_hedge.append(Transform3D(bs, Vector3(p.x, minf(y0, y1) - 0.05, p.y)))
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
	if _hedge.is_empty() and _green.is_empty() and _cards[0].is_empty() and _busch.is_empty():
		return
	var lod := GartenLod.new()
	add_child(lod)
	if not _hedge.is_empty():
		lod.feld = GROUP
		lod.stuecke("hecke_a", _hedge, NETZ, true)
		for art: String in _busch:
			var g := (TreeModels.raw_lods(art)[0] as Mesh).get_aabb().size
			var mass := Basis.from_scale(Vector3(1.0 / maxf(g.x, g.z), 1.0 / g.y, 1.0 / maxf(g.x, g.z)))
			lod.stuecke(art, (_busch[art] as Array).map(func(x: Transform3D) -> Transform3D: return Transform3D(x.basis * mass, x.origin)), NETZ, true)
		lod.feld = 250.0
		lod.koerper_ab["hecke_a Körper"] = NETZ
		lod.fern("hecke_a Körper", _koerper, TreeModels.hecken_koerper("hecke_a", true), null, VIS)
	if not _green.is_empty():
		# Gemüse gibt es nur rund um die Kamera. Sein gröbstes Netz hat noch über 200 Dreiecke, bis 160 m Entfernung kamen in einer großen
		# Anlage zwei Millionen zusammen. Dahinter zeichnet garden.gdshader die Reihen auf die Beeterde
		var a := GartenLod.Art.new()
		var fein: Array = TreeModels.raw_lods("strauch_b")
		a.netze = [fein[1], fein[2], fein[2]]                      # kniehoch: Die feinste Stufe (2142 Dreiecke) sieht man einer Kohlpflanze nicht an
		a.stoffe = [TreeModels.shrub_material(0), TreeModels.shrub_material(1), TreeModels.shrub_material(2)]
		a.stufen = GartenLod.STUFEN + [GartenLod.STUFE_SCHATTEN]
		lod.arten["gemuese"] = a
		GartenLod._einsortieren(a, _green, [])
	if not _cards[0].is_empty():
		if not _mats.has("card"):
			var sm := ShaderMaterial.new()
			sm.shader = load("res://shaders/veg_card.gdshader")
			sm.set_shader_parameter("grass_col", TreeModels.tex("veg_grass_col"))
			_mats["card"] = sm
			_mats["card_mesh"] = _cross()
		lod.karten("beetkarte", _cards[0], _cards[1], _mats["card_mesh"], _mats["card"], KARTEN)
	_hedge.clear()
	_koerper.clear()
	_busch.clear()
	_green.clear()
	_cards = [[], []]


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


## Laube. h = [x, z, y, Drehung, Breite, Tiefe, Wandhöhe, Wandfarbe, Dachfarbe, Dachform (0 Sattel, 1 Pult, 2 flach)], bei vermessenen Lauben
## dazu [Dachton als Hex, quer, Dachanstieg]. Vorn ist −z des Rahmens, dort liegt der Weg.
func _hut(h: Array) -> void:
	var s := _tool("paint", h[0], h[1])
	var kl := _tool("klein", h[0], h[1])
	var rot := float(h[3])
	var f := Transform3D(Basis(Vector3.UP, -rot), Vector3(float(h[0]), 0.0, float(h[1])))
	var hw := float(h[4]) * 0.5
	var hd := float(h[5]) * 0.5
	var wh := float(h[6]) + 0.1
	var y := 1e9
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var q := f * Vector3(hw * sx, 0.0, hd * sz)
			y = minf(y, terrain.height_at(q.x, q.z))
	f.origin.y = y - 0.1
	var z1 := TreeModels.hash01(f.origin.x, f.origin.z)                # Zufall aus dem Ort, je Frage eine eigene Zahl
	var z2 := fposmod(z1 * 17.3, 1.0)
	var z3 := fposmod(z1 * 61.7, 1.0)
	var z4 := fposmod(z1 * 139.1, 1.0)
	var ton := int(h[7]) % WALLS.size()
	var wall: Color = WALLS[ton]
	var form := int(h[9])
	var vermessen := h.size() > 12
	var roof: Color = ROOFS[int(h[8]) % ROOFS.size()]
	if vermessen and String(h[10]) != "":
		roof = Color.html(String(h[10]))
	var quer := int(h[11]) == 1 if vermessen else (form == 0 and z4 > 0.55)
	var rise := 0.0
	if form == 0:
		rise = 0.55 + (hd if quer else hw) * 0.35
	elif form == 1:
		rise = 0.7
	if vermessen and form < 2:
		rise = clampf(float(h[12]), 0.35, (hd if quer else hw) * 0.95)
	var wand := RENDER if ton in PUTZTON and z2 < 0.6 else (UPRIGHT if z2 > 0.8 else BOARDS)
	var dach := FELT if form == 2 else (WAVE if form == 1 and z3 < 0.6 or form == 0 and z3 < 0.3 else SHINGLE if form == 0 else FELT)
	var leiste := Color(0.62, 0.60, 0.55) if z3 > 0.5 else wall.darkened(0.35)      # Ortgang, Blenden, Fensterrahmen

	# Überdachter Sitzplatz im Grundriss: Die Vorderwand steht zurück, das Dach läuft auf Pfosten weiter
	var laube := 1.35 if hd > 1.95 and z1 < 0.42 else 0.0
	var vorn := -hd + laube
	var hoch := func(x: float, z: float) -> float:
		if form == 2:
			return 0.0
		if form == 1:
			return rise * clampf((hd + z if quer else hd - z) / (2.0 * hd), 0.0, 1.0)
		return rise * maxf(0.0, 1.0 - (absf(z) / hd if quer else absf(x) / hw))
	var mitte_x := form == 0 and not quer                              # Giebelwände knicken unter dem First
	var mitte_z := form == 0 and quer
	var ring := [Vector2(-hw, vorn), Vector2(hw, vorn), Vector2(hw, hd), Vector2(-hw, hd)]
	for i in 4:
		var a: Vector2 = ring[i]
		var b: Vector2 = ring[(i + 1) % 4]
		var teile := [a, b]
		if mitte_x and a.x * b.x < 0.0:
			teile = [a, Vector2(0.0, a.y), b]
		elif mitte_z and a.y * b.y < 0.0:
			teile = [a, Vector2(a.x, 0.0), b]
		for k in teile.size() - 1:
			var p: Vector2 = teile[k]
			var q: Vector2 = teile[k + 1]
			_out(s, f * Vector3(p.x, 0.0, p.y), f * Vector3(q.x, 0.0, q.y), f * Vector3(q.x, wh + float(hoch.call(q.x, q.y)), q.y),
				f * Vector3(p.x, wh + float(hoch.call(p.x, p.y)), p.y), wall, true, wand)
	if laube > 0.0:
		_porch(s, f, hw, hd, vorn, wh, hoch, mitte_x, wall, leiste, wand, z2)
	_roof(s, kl, f, hw, hd, wh, rise, form, quer, roof, dach, leiste, z4)

	# Tür und Fenster zur Wegseite
	var seite := 1.0 if z3 < 0.5 else -1.0
	var breit := hw > 1.35
	var dx := -seite * hw * (0.52 if breit else 0.0)
	var tuer: Color = [Color(0.40, 0.29, 0.20), Color(0.62, 0.61, 0.57), wall.darkened(0.3), Color(0.24, 0.33, 0.26)][int(z4 * 4.0) % 4]
	var th := minf(1.98, wh - 0.08)
	_front(s, f, dx, vorn - 0.02, 0.84, 0.1, th, tuer, DOOR)
	_front(s, f, dx, vorn - 0.01, 1.0, 0.1, minf(th + 0.09, wh - 0.02), leiste, PLAIN)
	if breit:
		var wb := minf(1.25, hw * 0.75)
		_window(s, kl, f, seite * hw * 0.45, vorn, wb, 0.98, minf(1.9, wh - 0.12), leiste, wall, z1 > 0.3, z2 < 0.4)
	for sx in [-1.0, 1.0]:                                              # Längswände
		var tief := hd - vorn
		if tief > 2.4 and (sx == seite or z4 < 0.4):
			var g := f * Transform3D(Basis(Vector3.UP, -PI * 0.5 * sx), Vector3(hw * sx, 0.0, (vorn + hd) * 0.5))
			_window(s, kl, g, 0.0, 0.0, 0.8, 1.05, minf(1.8, wh - 0.12), leiste, wall, z1 > 0.55, false)
	_block(kl, f, Vector3(dx, 0.0, vorn - 0.28), Vector3(0.45, 0.22, 0.22), Color(0.48, 0.47, 0.44))      # Trittstufe
	if z2 > 0.55 and wh > 2.0:                                          # Ofenrohr
		_block(kl, f, Vector3(-seite * hw * 0.5, wh, hd * 0.45), Vector3(0.07, rise + 0.65, 0.07), Color(0.30, 0.29, 0.28))
	if not vermessen:                                                   # sonst stehen Tonne und Bank in "dinge"
		if z3 > 0.35:
			_barrel(kl, f * Vector3(seite * (hw + 0.36), 0.05, vorn + 0.5), 0.29, 0.9, Color(0.12, 0.27, 0.19) if z1 > 0.4 else Color(0.10, 0.14, 0.24))
		if breit and z4 > 0.45 and laube == 0.0:
			_bench(kl, f * Transform3D(Basis.IDENTITY, Vector3(seite * hw * 0.45, 0.1, vorn - 0.34)), 1.3)


## Rechteck auf der Vorderseite (−z) des Rahmens f, Mitte x, von y0 bis y1
func _front(s: SurfaceTool, f: Transform3D, x: float, z: float, b: float, y0: float, y1: float, col: Color, part: int, unit := false) -> void:
	_quad(s, f * Vector3(x + b * 0.5, y0, z), f * Vector3(x - b * 0.5, y0, z), f * Vector3(x - b * 0.5, y1, z), f * Vector3(x + b * 0.5, y1, z), col, false, part, unit)


func _window(s: SurfaceTool, kl: SurfaceTool, f: Transform3D, x: float, z: float, b: float, y0: float, y1: float, rahmen: Color, wall: Color, laeden: bool, kasten: bool) -> void:
	_front(s, f, x, z - 0.02, b, y0, y1, Color(0.70, 0.69, 0.65), WINDOW, true)
	_front(s, f, x, z - 0.01, b + 0.16, y0 - 0.08, y1 + 0.08, rahmen, PLAIN)
	_block(kl, f, Vector3(x, y0 - 0.06, z - 0.06), Vector3(b * 0.5 + 0.1, 0.05, 0.07), rahmen)
	if laeden:
		var ton := wall.darkened(0.45) if wall.v > 0.55 else Color(0.62, 0.59, 0.50)
		for sx in [-1.0, 1.0]:
			_block(kl, f, Vector3(x + sx * (b * 0.75 + 0.06), y0 - 0.03, z - 0.025), Vector3(b * 0.25, y1 - y0 + 0.06, 0.02), ton, BOARDS)
	if kasten:
		_block(kl, f, Vector3(x, y0 - 0.2, z - 0.15), Vector3(b * 0.46, 0.17, 0.09), Color(0.34, 0.20, 0.14))
		for i in 3:
			var q := f * Vector3(x + (i - 1) * b * 0.3, y0 - 0.06, z - 0.15)
			var r := TreeModels.hash01(q.x, q.z)
			_card(q, Vector3(0.36, 0.34, 0.36), r, 4.0)


## Quader im Rahmen f: m = Mitte der Unterseite, g = halbe Breite, Höhe, halbe Tiefe
func _block(s: SurfaceTool, f: Transform3D, m: Vector3, g: Vector3, col: Color, part := PLAIN, solid := false) -> void:
	_box(s, f * m, f.basis.x, f.basis.z, g.x, g.z, g.y, col, solid, true, part, SOIL if part == SOIL else PLAIN)


## Dach mit Blenden, darunter dunkle Untersicht. Der Rahmen g ist so gedreht, dass das Gefälle quer zu seiner z-Achse (Satteldach) oder längs
## dazu (Pultdach, hoch bei −z) läuft
func _roof(s: SurfaceTool, kl: SurfaceTool, f: Transform3D, hw: float, hd: float, wh: float, rise: float, form: int, quer: bool, col: Color, part: int, leiste: Color, z: float) -> void:
	var ov := lerpf(0.18, 0.38, z)
	var g := f * Transform3D(Basis.IDENTITY, Vector3(0.0, wh, 0.0))
	var up := Vector3(0.0, 0.11, 0.0)
	var unten := col.darkened(0.45)
	if form == 2:
		var e := [Vector3(-hw - ov, 0, -hd - ov), Vector3(hw + ov, 0, -hd - ov), Vector3(hw + ov, 0, hd + ov), Vector3(-hw - ov, 0, hd + ov)]
		_plate(s, g, e, up * 1.6, col, part, leiste, unten)
		return
	if form == 1:
		if quer:
			g = g * Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
		var st := rise / (2.0 * hd)
		var a := rise + ov * st
		var b := -ov * st
		_plate(s, g, [Vector3(-hw - ov, a, -hd - ov), Vector3(hw + ov, a, -hd - ov), Vector3(hw + ov, b, hd + ov), Vector3(-hw - ov, b, hd + ov)], up, col, part, leiste, unten)
		_block(kl, g, Vector3(0.0, b - 0.02, hd + ov + 0.06), Vector3(hw + ov, 0.09, 0.055), Color(0.42, 0.43, 0.43))
		return
	var q := hw
	var r := hd
	if quer:
		g = g * Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3.ZERO)
		q = hd
		r = hw
	var e := -ov * rise / q
	for d in 2:
		var k := g * Transform3D(Basis(Vector3.UP, PI * d), Vector3.ZERO)
		# Dachhälfte zur +x-Seite des Rahmens
		var pl := [Vector3(0.0, rise, -r - ov), Vector3(q + ov, e, -r - ov), Vector3(q + ov, e, r + ov), Vector3(0.0, rise, r + ov)]
		_out(s, k * (pl[1] + up), k * (pl[2] + up), k * (pl[3] + up), k * (pl[0] + up), col, false, part)
		_quad(s, k * pl[1], k * pl[2], k * pl[3], k * pl[0], unten)
		_out(s, k * pl[1], k * pl[2], k * (pl[2] + up), k * (pl[1] + up), leiste)
		_out(s, k * pl[0], k * pl[1], k * (pl[1] + up), k * (pl[0] + up), leiste)
		_out(s, k * pl[2], k * pl[3], k * (pl[3] + up), k * (pl[2] + up), leiste)
		_block(kl, k, Vector3(q + ov + 0.06, e - 0.02, 0.0), Vector3(0.055, 0.09, r + ov), Color(0.42, 0.43, 0.43))
	_block(kl, g, Vector3(0.0, rise + 0.08, 0.0), Vector3(0.12, 0.06, r + ov + 0.01), col.darkened(0.2))


## Ebene Platte aus vier Ecken (wie in _box gezählt) mit Dicke
func _plate(s: SurfaceTool, g: Transform3D, e: Array, up: Vector3, col: Color, part: int, leiste: Color, unten: Color) -> void:
	_out(s, g * (e[0] + up), g * (e[1] + up), g * (e[2] + up), g * (e[3] + up), col, false, part)
	_quad(s, g * e[0], g * e[1], g * e[2], g * e[3], unten)
	for i in 4:
		var a: Vector3 = e[i]
		var b: Vector3 = e[(i + 1) % 4]
		_out(s, g * a, g * b, g * (b + up), g * (a + up), leiste)


func _porch(s: SurfaceTool, f: Transform3D, hw: float, hd: float, vorn: float, wh: float, hoch: Callable, mitte: bool, wall: Color, leiste: Color, wand: int, z: float) -> void:
	_quad(s, f * Vector3(hw, 0.14, -hd), f * Vector3(-hw, 0.14, -hd), f * Vector3(-hw, 0.14, vorn), f * Vector3(hw, 0.14, vorn), Color(0.50, 0.49, 0.46), true, SLABS)
	# Blende über den Pfosten bis unter das Dach, von außen und innen
	var linien := [[Vector2(-hw, -hd), Vector2(hw, -hd)], [Vector2(hw, -hd), Vector2(hw, vorn)], [Vector2(-hw, vorn), Vector2(-hw, -hd)]]
	if mitte:
		linien[0] = [Vector2(-hw, -hd), Vector2(0.0, -hd)]
		linien.append([Vector2(0.0, -hd), Vector2(hw, -hd)])
	for l: Array in linien:
		var a: Vector2 = l[0]
		var b: Vector2 = l[1]
		var e := [f * Vector3(a.x, wh - 0.16, a.y), f * Vector3(b.x, wh - 0.16, b.y), f * Vector3(b.x, wh + float(hoch.call(b.x, b.y)), b.y), f * Vector3(a.x, wh + float(hoch.call(a.x, a.y)), a.y)]
		_out(s, e[0], e[1], e[2], e[3], wall, false, wand)
		_quad(s, e[0], e[1], e[2], e[3], wall.darkened(0.3))
	var n := 3 if hw > 1.7 else 2
	for i in n:
		_block(s, f, Vector3(lerpf(-hw + 0.06, hw - 0.06, float(i) / (n - 1)), 0.0, -hd + 0.06), Vector3(0.05, wh - 0.1, 0.05), leiste)
	if z > 0.35:                                                        # Brüstung neben dem Eingang
		for sx in [-1.0, 1.0]:
			_block(s, f, Vector3(sx * (hw - 0.025), 0.1, (-hd + vorn) * 0.5), Vector3(0.025, 0.85, (vorn + hd) * 0.5), wall, wand, true)
		var s2 := -1.0 if z > 0.7 else 1.0
		_block(s, f, Vector3(s2 * hw * 0.5, 0.1, -hd + 0.03), Vector3(hw * 0.48, 0.85, 0.025), wall, wand, true)


func _barrel(s: SurfaceTool, c: Vector3, r: float, h: float, col: Color, solid := false, oben := Color(0.05, 0.07, 0.07), wasser := true) -> void:
	c.y = terrain.height_at(c.x, c.z) - 0.03
	var n := 8 if r < 0.6 else 14
	var up := Vector3(0.0, h, 0.0)
	var m := c + Vector3(0.0, h - (0.05 if wasser else 0.0), 0.0)
	for i in n:
		var a := c + Vector3(cos(TAU * i / n), 0.0, sin(TAU * i / n)) * r
		var b := c + Vector3(cos(TAU * (i + 1) / n), 0.0, sin(TAU * (i + 1) / n)) * r
		_out(s, a, b, b + up, a + up, col, solid)
		_quad(s, a, b, b + up, a + up, col.darkened(0.3))
		_quad(s, m, b + m - c, a + m - c, m, oben, false, WATER if wasser else SOIL)


func _bench(s: SurfaceTool, f: Transform3D, l: float) -> void:
	var holz := Color(0.42, 0.30, 0.19)
	_block(s, f, Vector3(0.0, 0.40, 0.0), Vector3(l * 0.5, 0.05, 0.19), holz)
	_block(s, f, Vector3(0.0, 0.52, 0.17), Vector3(l * 0.5, 0.32, 0.02), holz)
	for sx in [-1.0, 1.0]:
		_block(s, f, Vector3(sx * l * 0.4, 0.0, 0.0), Vector3(0.03, 0.41, 0.17), holz.darkened(0.2))


func _card(p: Vector3, g: Vector3, r: float, schicht: float) -> void:
	_cards[0].append(Transform3D(Basis(Vector3.UP, r * TAU).scaled(g), p))
	_cards[1].append(Color(schicht, r, 0.0, KARTEN))


## Was in vermessenen Gärten steht: [Art, x, z, Drehung, Maß a, Maß b, Farbe]
func _thing(d: Array) -> void:
	var x := float(d[1])
	var z := float(d[2])
	var c := Vector3(x, terrain.height_at(x, z), z)
	var r := TreeModels.hash01(x, z)
	var f := Transform3D(Basis(Vector3.UP, -float(d[3])), c)
	var kl := _tool("klein", x, z)
	match String(d[0]):
		"platten":
			_strip(_tool("boden", x, z), Vector2(x, z), Vector2(float(d[4]), float(d[5])), 0.5, Color(0.50, 0.49, 0.46))
		"sitz":
			var t := Vector2(f.basis.x.x, f.basis.x.z) * float(d[4]) * 0.5
			_strip(_tool("boden", x, z), Vector2(x, z) - t, Vector2(x, z) + t, float(d[5]), [Color(0.50, 0.49, 0.46), Color(0.46, 0.36, 0.30), Color(0.55, 0.53, 0.48)][int(r * 3.0) % 3])
			f.origin.y += 0.05
			var tisch := Color(0.58, 0.57, 0.53) if r > 0.5 else Color(0.40, 0.29, 0.19)
			_block(kl, f, Vector3(0.0, 0.70, 0.0), Vector3(0.62, 0.04, 0.38), tisch)
			_block(kl, f, Vector3(0.0, 0.0, 0.0), Vector3(0.05, 0.70, 0.05), tisch.darkened(0.3))
			_bench(kl, f * Transform3D(Basis.IDENTITY, Vector3(0.0, 0.0, 0.68)), 1.25)
			if r < 0.6:
				_bench(kl, f * Transform3D(Basis(Vector3.UP, PI), Vector3(0.0, 0.0, -0.68)), 1.25)
			if r > 0.68:
				_parasol(kl, f, [Color(0.62, 0.57, 0.46), Color(0.30, 0.42, 0.33), Color(0.50, 0.22, 0.17)][int(r * 97.0) % 3])
		"tonne":
			_barrel(kl, c, float(d[4]), float(d[5]), Color.html(String(d[6])))
		"becken":
			_barrel(_tool("paint", x, z), c, float(d[4]), float(d[5]), Color(0.50, 0.57, 0.62), true, Color.html(String(d[6])))
		"tor":
			_entrance(f, float(d[4]), String(d[6]))
		"busch":
			# Beerensträucher und Ziergehölze, dahinter wie bei den Hecken ein schlichter Körper für die Ferne
			var breit := float(d[4])
			var hoch := float(d[5])
			var art: String = ["strauch_a", "strauch_b", "strauch_b", "strauch_c"][int(r * 4.0) % 4]
			if not _busch.has(art):
				_busch[art] = []
			(_busch[art] as Array).append(Transform3D(Basis(Vector3.UP, r * TAU).scaled(Vector3(breit, hoch, breit)), c - Vector3(0.0, 0.04, 0.0)))
			_koerper.append(Transform3D(Basis(Vector3.UP, r * TAU).scaled(Vector3(breit * 0.8, hoch * KOERPER.x * 0.9, breit * 0.8)), c - Vector3(0.0, 0.05, 0.0)))
		"hochbeet":
			_raised(kl, f, float(d[4]), float(d[5]), r)
		"kuebel":
			_barrel(kl, c, float(d[4]), float(d[5]), Color.html(String(d[6])), false, Color(0.16, 0.12, 0.09), false)
			for i in 3:
				var w := TAU * (i / 3.0 + r)
				_card(c + Vector3(cos(w) * 0.07, float(d[5]) - 0.05, sin(w) * 0.07), Vector3(0.36, 0.42, 0.36), fposmod(r + i * 0.31, 1.0), 4.0)
		"holz":
			# Brennholz unter einem Wellblech
			var l := float(d[4]) * 0.5
			var h := float(d[5])
			_block(kl, f, Vector3(0.0, 0.08, 0.0), Vector3(l, h, 0.17), Color(0.44, 0.33, 0.22), PLAIN)
			for i in int(h / 0.16):
				_block(kl, f, Vector3(0.0, 0.14 + i * 0.16, 0.0), Vector3(l - 0.02, 0.05, 0.185), Color(0.60, 0.47, 0.31).darkened(0.25 * fposmod(r * 9.0 + i * 0.37, 1.0)))
			_block(kl, f, Vector3(0.0, h + 0.10, 0.0), Vector3(l + 0.08, 0.02, 0.26), Color(0.40, 0.42, 0.42))
		"schaukel":
			_swing(kl, f, [Color(0.28, 0.40, 0.31), Color(0.55, 0.50, 0.40), Color(0.42, 0.20, 0.17)][int(r * 3.0) % 3])
		"stangen":
			# Bohnenstangen paarweise gegeneinander gestellt, oben eine Querstange
			var l := float(d[5]) * 0.5 - 0.2
			for i in 5:
				var t := lerpf(-l, l, i / 4.0)
				for sx: float in [-1.0, 1.0]:
					_rod(kl, f * Vector3(sx * 0.36, -0.05, t), f * Vector3(-sx * 0.06, 2.0, t), 0.014, Color(0.47, 0.37, 0.25))
					for k in 3:
						var q := f * Vector3(sx * lerpf(0.30, 0.02, k / 2.0), 0.15 + 0.62 * k, t)
						_green.append(Transform3D(Basis(Vector3.UP, (r + k * 0.3 + i * 0.17) * TAU).scaled(Vector3(0.24, 0.36, 0.24)), q))
			_rod(kl, f * Vector3(0.0, 1.86, -l - 0.1), f * Vector3(0.0, 1.86, l + 0.1), 0.014, Color(0.47, 0.37, 0.25))
		"trampolin":
			_trampoline(f, float(d[4]), float(d[5]))
		"feuer":
			# Feuerstelle: Steinring mit Asche
			var k := _tool("boden", x, z)
			for i in 12:
				var w := TAU * i / 12.0
				_block(kl, f * Transform3D(Basis(Vector3.UP, w), Vector3.ZERO), Vector3(0.0, -0.05, float(d[4])), Vector3(0.24, 0.26, 0.12), Color(0.46, 0.45, 0.42).darkened(0.2 * fposmod(i * 0.37, 1.0)))
				var o := c + Vector3(0.0, 0.05, 0.0)
				var v := w + TAU / 12.0
				_out(k, o + Vector3(sin(v), 0.0, cos(v)) * float(d[4]), o + Vector3(sin(w), 0.0, cos(w)) * float(d[4]), o, o, Color(0.20, 0.19, 0.18))
		"kompost":
			var m := float(d[4]) * 0.5
			for i in 4:
				var g := f * Transform3D(Basis(Vector3.UP, i * PI * 0.5), Vector3.ZERO)
				_quad(_tool("latten", x, z), g * Vector3(m, -0.05, -m), g * Vector3(-m, -0.05, -m), g * Vector3(-m, float(d[5]), -m), g * Vector3(m, float(d[5]), -m), HOLZ, false, LATH)
			_block(kl, f, Vector3.ZERO, Vector3(m - 0.05, float(d[5]) * lerpf(0.45, 0.85, r), m - 0.05), Color.WHITE, SOIL)


## Eingang einer Anlage: zwei offene Torflügel aus Stahlrohr, daneben je ein Stück Bretterzaun, darüber die Tafel mit dem Namen. +x des Rahmens führt
## in die Anlage
func _entrance(f: Transform3D, halb: float, name_: String) -> void:
	var s := _tool("paint", f.origin.x, f.origin.z)
	var stahl := Color(0.55, 0.57, 0.57)
	var holz := Color(0.27, 0.19, 0.15)
	for sz in [-1.0, 1.0]:
		_block(s, f, Vector3(0.0, -0.1, sz * (halb + 0.06)), Vector3(0.05, 1.6, 0.05), stahl)
		_block(s, f, Vector3(0.0, -0.1, sz * (halb + 0.16 + 1.1)), Vector3(0.025, 1.5, 1.1), holz, UPRIGHT, true)
		# Flügel, nach innen aufgeschlagen
		var g := f * Transform3D(Basis(Vector3.UP, sz * 0.12), Vector3(0.05, 0.08, sz * halb))
		for y in [0.0, 0.62, 1.22]:
			_block(s, g, Vector3(halb * 0.48, y, 0.0), Vector3(halb * 0.48, 0.035, 0.018), stahl)
		for i in 8:
			_block(s, g, Vector3(halb * 0.96 * i / 7.0, 0.0, 0.0), Vector3(0.012 if i % 7 > 0 else 0.02, 1.25, 0.012), stahl)
	# Die Tafel steht rechts vom Tor: Links verdeckt die Krone des Straßenbaums den Namen. Der halbe Meter nach außen hält sie vom Laternenmast frei
	var t := f * Transform3D(Basis.IDENTITY, Vector3(-0.06, 1.55, halb + 1.76))
	for sz in [-0.95, 0.95]:
		_block(s, t, Vector3(0.03, -1.6, sz), Vector3(0.035, 2.2, 0.035), holz)
	_block(s, t, Vector3(-0.02, 0.0, 0.0), Vector3(0.02, 0.5, 1.05), Color(0.58, 0.54, 0.43))
	var schrift := Label3D.new()
	schrift.text = "Kleingartenanlage\n" + name_
	schrift.font_size = 64
	schrift.pixel_size = 0.0025
	schrift.outline_size = 0
	schrift.modulate = Color(0.10, 0.16, 0.09)
	schrift.shaded = true
	schrift.double_sided = false
	schrift.visibility_range_end = 60.0
	schrift.transform = t * Transform3D(Basis(Vector3.UP, -PI * 0.5), Vector3(-0.045, 0.25, 0.0))
	add_child(schrift)
	# Schaukasten für Aushänge auf der anderen Seite
	var k := f * Transform3D(Basis.IDENTITY, Vector3(-0.07, 0.85, -(halb + 1.26)))
	_block(s, k, Vector3.ZERO, Vector3(0.05, 0.62, 0.42), stahl.darkened(0.25))
	_block(s, k, Vector3(-0.055, 0.05, 0.0), Vector3(0.006, 0.52, 0.36), Color(0.66, 0.67, 0.65))


## Hochbeet aus Brettern, darin Kräuter und Salat
func _raised(s: SurfaceTool, f: Transform3D, b: float, l: float, r: float) -> void:
	var holz: Color = [Color(0.45, 0.33, 0.22), Color(0.55, 0.50, 0.43), Color(0.33, 0.25, 0.19)][int(r * 3.0) % 3]
	var h := lerpf(0.42, 0.78, fposmod(r * 5.0, 1.0))
	for sz: float in [-1.0, 1.0]:
		_block(s, f, Vector3(0.0, -0.05, sz * (l * 0.5 - 0.02)), Vector3(b * 0.5, h + 0.05, 0.025), holz, UPRIGHT)
		_block(s, f, Vector3(sz * (b * 0.5 - 0.02), -0.05, 0.0), Vector3(0.025, h + 0.05, l * 0.5), holz, UPRIGHT)
	_block(s, f, Vector3.ZERO, Vector3(b * 0.5 - 0.04, h - 0.06, l * 0.5 - 0.04), Color(0.20, 0.34, 0.16), SOIL)
	for i in 8:
		var q := f * Vector3((float(i % 2) - 0.5) * b * 0.46, h - 0.08, lerpf(-l * 0.5 + 0.25, l * 0.5 - 0.25, float(i / 2) / 3.0))
		var t := fposmod(r * 11.0 + i * 0.29, 1.0)
		if t < 0.6:
			_card(q, Vector3(0.42, lerpf(0.24, 0.40, t), 0.42), t, 6.0)
		else:
			_green.append(Transform3D(Basis(Vector3.UP, t * TAU).scaled(Vector3(0.24, 0.26, 0.24)), q))


## Hollywoodschaukel: zwei Böcke, Sitz mit Lehne, Stoffdach. -z ist vorn
func _swing(s: SurfaceTool, f: Transform3D, stoff: Color) -> void:
	var rohr := Color(0.62, 0.62, 0.60)
	for sx: float in [-1.0, 1.0]:
		for sz: float in [-1.0, 1.0]:
			_rod(s, f * Vector3(sx * 0.98, 0.0, sz * 0.60), f * Vector3(sx * 0.92, 1.62, 0.0), 0.022, rohr)
		_rod(s, f * Vector3(sx * 0.80, 0.44, 0.0), f * Vector3(sx * 0.80, 1.62, 0.0), 0.012, rohr)
	_rod(s, f * Vector3(-0.95, 1.62, 0.0), f * Vector3(0.95, 1.62, 0.0), 0.022, rohr)
	_block(s, f, Vector3(0.0, 0.42, -0.02), Vector3(0.80, 0.09, 0.27), stoff)
	_block(s, f * Transform3D(Basis(Vector3.RIGHT, 0.22), Vector3(0.0, 0.50, 0.24)), Vector3.ZERO, Vector3(0.80, 0.50, 0.05), stoff)
	_block(s, f * Transform3D(Basis(Vector3.RIGHT, -0.10), Vector3(0.0, 1.70, 0.0)), Vector3.ZERO, Vector3(1.05, 0.035, 0.62), stoff.darkened(0.12))


## Gartentrampolin mit Fangnetz. Es ist groß genug, um auch aus der Luft aufzufallen, deshalb steht es bei den Lauben und nicht beim Kleinkram
func _trampoline(f: Transform3D, r: float, h: float) -> void:
	var s := _tool("paint", f.origin.x, f.origin.z)
	var netz := _tool("wire", f.origin.x, f.origin.z)
	var n := 16
	var blau := Color(0.20, 0.31, 0.44)
	for i in n:
		var a := Vector3(cos(TAU * i / n), 0.0, sin(TAU * i / n))
		var b := Vector3(cos(TAU * (i + 1) / n), 0.0, sin(TAU * (i + 1) / n))
		var y := Vector3(0.0, h, 0.0)
		var i0 := f * (a * r * 0.84 + y)
		var i1 := f * (b * r * 0.84 + y)
		var o0 := f * (a * r + y)
		var o1 := f * (b * r + y)
		_out(s, i0, i1, f * y, f * y, Color(0.11, 0.11, 0.12))
		_out(s, o0, o1, i1, i0, blau)
		_out(s, o0 - Vector3(0.0, 0.16, 0.0), o1 - Vector3(0.0, 0.16, 0.0), o1, o0, blau.darkened(0.2))
		if i % 4 == 0:
			_rod(s, f * (a * r * 0.97), f * (a * r * 0.97 + Vector3(0.0, h + 1.75, 0.0)), 0.02, Color(0.55, 0.57, 0.58))
		_quad(netz, o0, o1, o1 + Vector3(0.0, 1.7, 0.0), o0 + Vector3(0.0, 1.7, 0.0), Color(0.10, 0.11, 0.12), false, WIRE)


func _parasol(s: SurfaceTool, f: Transform3D, col: Color) -> void:
	_block(s, f, Vector3.ZERO, Vector3(0.025, 2.45, 0.025), Color(0.60, 0.60, 0.58))
	var spitze := f * Vector3(0.0, 2.5, 0.0)
	for i in 8:
		var a := f * Vector3(cos(TAU * i / 8.0) * 1.35, 2.05, sin(TAU * i / 8.0) * 1.35)
		var b := f * Vector3(cos(TAU * (i + 1) / 8.0) * 1.35, 2.05, sin(TAU * (i + 1) / 8.0) * 1.35)
		_out(s, a, b, spitze, spitze, col if i % 2 == 0 else col.lightened(0.12))
		_quad(s, a, b, spitze, spitze, col.darkened(0.35))


## Plattenbelag als Streifen knapp über dem Rasen, folgt dem Gelände
func _strip(s: SurfaceTool, a: Vector2, b: Vector2, breit: float, col: Color) -> void:
	var L := a.distance_to(b)
	if L < 0.3:
		return
	var t := (b - a) / L
	var n := Vector2(-t.y, t.x) * breit * 0.5
	var m := maxi(1, ceili(L / 2.0))
	for i in m:
		var p := a + t * L * i / m
		var q := a + t * L * (i + 1) / m
		var e: Array = []
		for v: Vector2 in [p - n, q - n, q + n, p + n]:
			e.append(Vector3(v.x, terrain.height_at(v.x, v.y) + 0.045, v.y))
		_out(s, e[0], e[1], e[2], e[3], col, false, SLABS)


# --- Pforten -----------------------------------------------------------------------------------------------------

## Lücken in den Zäunen der Pipeline: Zwei Stücke gleicher Art und Höhe liegen hintereinander auf einer Linie, dazwischen fehlen 1,2 m
func _gaps(hecken: Array) -> void:
	for i in hecken.size() - 1:
		var h: Array = hecken[i]
		var g: Array = hecken[i + 1]
		if h[5] != g[5] or h[4] != g[4]:
			continue
		var a := Vector2(h[2], h[3])
		var b := Vector2(g[0], g[1])
		var l := a.distance_to(b)
		if l < 0.9 or l > 1.6 or absf((b - a).normalized().dot((a - Vector2(h[0], h[1])).normalized())) < 0.97:
			continue
		var m := (a + b) * 0.5
		_gate(m, (b - a).angle(), l * 0.5, int(h[5]), float(h[4]), int(h[5]) == 0 and TreeModels.hash01(m.x, m.y) < 0.15)


## Pforte zwischen zwei Pfosten; art wie bei den Zäunen, halb = halbe Lücke. In Hecken hängt eine Holz- oder Drahttür, bogen = Rosenbogen
func _gate(m: Vector2, winkel: float, halb: float, art: int, hoch: float, bogen: bool) -> void:
	var c := Vector3(m.x, terrain.height_at(m.x, m.y) - 0.05, m.y)
	var f := Transform3D(Basis(Vector3.UP, -winkel), c)
	var r := TreeModels.hash01(m.x, m.y)
	var draht := art == 2 or (art == 0 and r > 0.55)
	var h := clampf(hoch, 0.85, 1.25)
	var kl := _tool("klein", m.x, m.y)
	var stahl := Color(0.20, 0.27, 0.22) if r > 0.3 else Color(0.36, 0.37, 0.37)
	var ton := stahl if draht else HOLZ.darkened(0.15)
	var d := 0.035 if draht else 0.055
	for sx in [-1.0, 1.0]:
		_block(kl, f, Vector3(sx * (halb - d), 0.0, 0.0), Vector3(d, h + 0.22, d), ton)
	var b := 2.0 * (halb - 2.0 * d) - 0.03
	var fl := f * Transform3D(Basis.IDENTITY, Vector3(-halb + 2.0 * d, 0.06, 0.0))
	if r < 0.12 or r > 0.95:
		fl = fl * Transform3D(Basis(Vector3.UP, 1.2 if r < 0.12 else -1.1), Vector3.ZERO)       # steht offen
	_quad(_tool("wire" if draht else "latten", m.x, m.y), fl * Vector3(b, 0.0, 0.0), fl * Vector3.ZERO, fl * Vector3(0.0, h, 0.0), fl * Vector3(b, h, 0.0), DRAHT if draht else Color(HOLZ, 0.4), false, WIRE if draht else LATH)
	if draht:
		for y in [0.0, h - 0.03]:
			_block(kl, fl, Vector3(b * 0.5, y, 0.0), Vector3(b * 0.5, 0.035, 0.018), stahl)
		for x in [0.018, b - 0.018]:
			_block(kl, fl, Vector3(x, 0.0, 0.0), Vector3(0.018, h, 0.018), stahl)
	_block(kl, fl, Vector3(b - 0.08, h * 0.62, 0.0), Vector3(0.05, 0.03, 0.05), Color(0.12, 0.12, 0.12))      # Klinke
	if bogen:
		var alt := Vector3(-halb, 0.0, 0.0)
		for i in range(1, 9):
			var w := PI * (i - 1) / 7.0
			var p := Vector3(-cos(w) * halb, 1.75 + sin(w) * halb * 0.8, 0.0)
			for sz in [-0.22, 0.22]:
				_rod(kl, f * (alt + Vector3(0.0, 0.0, sz)), f * (p + Vector3(0.0, 0.0, sz)), 0.016, stahl)
			for k in 2:
				var q := f * (p + Vector3(0.0, -0.18, (k - 0.5) * 0.36))
				_card(q, Vector3(0.62, 0.42, 0.62), fposmod(r * 9.0 + i * 0.37 + k * 0.5, 1.0), 4.0)
			alt = p
		for sz in [-0.22, 0.22]:
			_rod(kl, f * Vector3(halb, 0.0, sz), f * Vector3(halb, 1.75, sz), 0.016, stahl)
		for sx in [-1.0, 1.0]:
			for i in 6:
				_card(f * Vector3(sx * halb, i * 0.3, (i % 2 - 0.5) * 0.3), Vector3(0.5, 0.42, 0.5), fposmod(r * 5.0 + i * 0.29, 1.0), 4.0 if i > 2 else 6.0)


## Rundstab als Vierkant von a nach b
func _rod(s: SurfaceTool, a: Vector3, b: Vector3, d: float, col: Color) -> void:
	var t := (b - a).normalized()
	var u := t.cross(Vector3.UP if absf(t.y) < 0.9 else Vector3.RIGHT).normalized() * d
	var v := t.cross(u).normalized() * d
	var e := [u + v, u - v, -u - v, v - u]
	for i in 4:
		_quad(s, a + e[i], a + e[(i + 1) % 4], b + e[(i + 1) % 4], b + e[i], col)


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
	var art := int(b[5])                                   # 0 Gemüse, 1 Blumen, 2 Erdbeeren und Kräuter, 3 unter Vlies, 4 frisch geharkt
	var flowers := art == 1
	var kind := TreeModels.hash01(c.x, c.z)
	var laub := Color(lerpf(0.20, 0.34, kind), lerpf(0.34, 0.42, kind), 0.16, 0.0)      # Alpha 0: garden.gdshader malt fern grüne Reihen
	if art == 2:
		laub = Color(0.24, 0.38, 0.17, 0.0)
	elif art >= 3:
		laub.a = 1.0                                        # keine Reihen in der Ferne
	_quad(s, pts[1], pts[0], m0, m1, laub, false, SOIL)
	_quad(s, pts[3], pts[2], m1, m0, laub, false, SOIL)
	if b.size() > 6 and int(b[6]) == 1:
		var kl := _tool("klein", c.x, c.z)
		var rand: Color = [Color(0.42, 0.31, 0.21), Color(0.52, 0.51, 0.48)][int(kind * 31.0) % 2]      # Bretter oder Kantensteine
		for k in 4:
			var p0: Vector3 = pts[k]
			var p1: Vector3 = pts[(k + 1) % 4]
			var m := (p0 + p1) * 0.5
			m.y = minf(p0.y, p1.y)
			var g := Transform3D(Basis(Vector3.UP, atan2(-(p1.z - p0.z), p1.x - p0.x)), m)
			_block(kl, g, Vector3(0.0, -0.08, 0.0), Vector3(Vector2(p1.x - p0.x, p1.z - p0.z).length() * 0.5 + 0.02, 0.22, 0.025), rand)
	if art == 3:
		# Vliestunnel: fünf Streifen über Bögen
		var vlies := Color(0.74, 0.76, 0.75)
		for i in 5:
			var w0 := PI * i / 5.0
			var w1 := PI * (i + 1) / 5.0
			var q0 := uz * -cos(w0) * hw * 0.85 + Vector3(0.0, sin(w0) * 0.5, 0.0)
			var q1 := uz * -cos(w1) * hw * 0.85 + Vector3(0.0, sin(w1) * 0.5, 0.0)
			var a0: Vector3 = (pts[0] + pts[3]) * 0.5 + ux * 0.2
			var a1: Vector3 = (pts[1] + pts[2]) * 0.5 - ux * 0.2
			_out(s, a0 + q0, a1 + q0, a1 + q1, a0 + q1, vlies.darkened(0.05 * (i % 2)))
			_out(s, a0 + q0, a0 + q1, a0, a0, vlies)
			_out(s, a1 + q1, a1 + q0, a1, a1, vlies)
		return
	for row in 2 if hw < 0.4 else 3:
		var off := (float(row) - (0.5 if hw < 0.4 else 1.0)) * hw * 0.6
		var rk := fposmod(kind * 7.0 + row * 0.37, 1.0)
		var gap := lerpf(0.28, 0.5, rk)
		var x := -hl + 0.3
		while x < hl - 0.25:
			var q := c + ux * (x + (TreeModels.hash01(x, c.z) - 0.5) * 0.1) + uz * (off + (TreeModels.hash01(c.x, x) - 0.5) * 0.08)
			var r := TreeModels.hash01(q.x, q.z)
			q.y = terrain.height_at(q.x, q.z) + 0.09 * (1.0 - absf(off) / hw)
			x += gap
			if r < (0.8 if art == 4 else 0.08):
				continue                                       # Lücke: abgeerntet
			var yaw := Basis(Vector3.UP, r * TAU)
			if art == 2:
				_card(q, Vector3(0.34, lerpf(0.16, 0.24, r), 0.34), r, 6.0)
			elif flowers or rk > 0.62:
				var layer := 4.0 if flowers else 6.0            # Blumen bzw. breitblättriges Gemüse
				var w := lerpf(0.42, 0.62, r) if flowers else lerpf(0.38, 0.5, r)
				var hh := lerpf(0.42, 0.68, r) if flowers else lerpf(0.24, 0.36, r)
				_card(q, Vector3(w, hh, w), r, layer)
			else:
				var k: float = lerpf(0.20, 0.34, fposmod(r * 5.0, 1.0)) * lerpf(0.8, 1.25, rk)
				_green.append(Transform3D(yaw.scaled(Vector3(k, k * 1.1, k)), q))


func _glasshouse(sg: SurfaceTool, sp: SurfaceTool, g: Array) -> void:
	var rot := float(g[2])
	var ux := Vector3(cos(rot), 0, sin(rot))
	var uz := Vector3(-sin(rot), 0, cos(rot))
	var c := Vector3(float(g[0]), 0, float(g[1]))
	c.y = terrain.height_at(c.x, c.z) - 0.05
	var hb := float(g[3]) * 0.5 if g.size() > 4 else 1.0
	var hl := float(g[4]) * 0.5 if g.size() > 4 else 1.5
	_box(sg, c, ux, uz, hb, hl, 1.7, Color.WHITE, false, false)
	var top := c + Vector3(0, 1.7, 0)
	var r0 := top - uz * hl + Vector3(0, 0.55, 0)
	var r1 := top + uz * hl + Vector3(0, 0.55, 0)
	_quad(sg, top + ux * hb - uz * hl, top + ux * hb + uz * hl, r1, r0, Color.WHITE)
	_quad(sg, top - ux * hb + uz * hl, top - ux * hb - uz * hl, r0, r1, Color.WHITE)
	# Sockel und Rahmen
	_box(sp, c, ux, uz, hb + 0.03, hl + 0.03, 0.25, Color(0.55, 0.55, 0.53), true)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_box(sp, c + ux * hb * sx + uz * hl * sz, ux, uz, 0.025, 0.025, 1.7, Color(0.82, 0.84, 0.84), false, false)
	# First, Traufen und Sparren: Die hellen Rippen machen ein Gewächshaus erst kenntlich
	var weiss := Color(0.82, 0.84, 0.84)
	var nr := maxi(2, roundi(hl * 2.0 / 0.8))
	_rod(sp, r0, r1, 0.022, weiss)
	for sx: float in [-1.0, 1.0]:
		_rod(sp, top + ux * hb * sx - uz * hl, top + ux * hb * sx + uz * hl, 0.018, weiss)
		for i in nr + 1:
			var v := uz * lerpf(-hl, hl, float(i) / nr)
			_rod(sp, top + ux * hb * sx + v, top + v + Vector3(0.0, 0.55, 0.0), 0.014, weiss)


func _lane(s: SurfaceTool, ln: Array) -> void:
	## Punkte [x, z, halbe Breite, Belag]. Quer fünf Punkte und längs alle 0,8 m einer, sonst sticht an Knicken das Gelände durch
	var halb := float(ln[0][2])
	var ton: Color = BELAG[str(ln[0][3])]
	# Erdwege zweigen mitten auf dem Hauptweg ab. Auf gleicher Höhe flimmerten beide, deshalb liegen sie etwas tiefer
	var hoch := 0.04 if ton.a < 0.5 else 0.06
	var weit := 0.0
	for i in ln.size() - 1:
		var a := Vector2(ln[i][0], ln[i][1])
		var d := Vector2(ln[i + 1][0], ln[i + 1][1]) - a
		var L := d.length()
		if L < 0.3:
			continue
		var nn := Vector2(-d.y, d.x) / L * halb
		var n := maxi(1, ceili(L / 0.8))
		for k in n:
			for q in 4:
				var ecken: Array[Vector3] = []
				var uv: Array[Vector2] = []
				for z: Vector2i in [Vector2i(k, q), Vector2i(k + 1, q), Vector2i(k + 1, q + 1), Vector2i(k, q + 1)]:
					var v := a + d * (float(z.x) / n) + nn * (float(z.y) * 0.5 - 1.0)
					ecken.append(Vector3(v.x, terrain.height_at(v.x, v.y) + hoch, v.y))
					uv.append(Vector2(weit + L * z.x / n, halb * 0.5 * z.y))
				for idx: int in [0, 1, 2, 0, 2, 3]:
					s.set_normal(Vector3.UP)
					s.set_color(ton)
					s.set_uv(uv[idx])
					s.set_uv2(Vector2(float(PATH), halb * 2.0))
					s.add_vertex(ecken[idx])
		weit += L
