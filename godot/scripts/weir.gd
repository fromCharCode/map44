class_name Weir
extends RefCounted
## Bienertwehr im Plauenschen Grund nach Fotos von 2013 bis 2016 (Wikimedia Commons, Kategorie Bienertwehr): Eine gerade
## Krone mit niedrigem Aufsatz staut die Weißeritz schräg zum Lauf. Dahinter liegt kein senkrechter Absturz, sondern ein
## rund 12 m langer Rücken aus Steinplatten, über den das Wasser als dünner, streifiger Film läuft. Am westlichen Ende
## stehen die Fischtreppe aus Bohlen, der Ablaufkanal und das Krafthaus auf seiner Betonplattform.
## Lage, Höhen und Neigung stammen aus dem Geländeraster (DGM1): Oberwasser 21,93 m, Rücken 32,7 %, Unterwasser 17,3 m.
##
## Örtliche Achsen: u entlang der Krone nach Südwesten, v flussab, jeweils in Metern ab dem östlichen Kronenende.

const A := Vector2(-2101.3, 2747.0)
const T := Vector2(-0.407, 0.9134)
const D := Vector2(-0.9134, -0.407)
const REACH := 75.0
const POOL := 22.0                   # Oberwasser: 7 cm über dem Raster, damit auch dessen flache Ränder bedeckt sind
const TAIL := 17.35
const RIVER := 16.62                 # Weißeritz unterhalb der Blockstrecke
const BACK_Y := 21.68                # Oberkante des Rückens an der Krone, 12 cm über dem Raster
const SLOPE := 0.327
const CREST := 35.6                  # Länge der überströmten Krone
const LADDER := 37.9                 # Außenkante der Fischtreppe
const QUAY := 40.4                   # Kante der Plattform am Ablaufkanal
const DECK_Y := 20.55
const BAY := 1.4                     # Länge eines Beckens der Fischtreppe
const BAYS := 10
const DROP := 0.45


# --- Wasserspiegel (stream_level.gd) -----------------------------------------------------------------------------------

static func uv(p: Vector2) -> Vector2:
	return Vector2((p - A).dot(T), (p - A).dot(D))


static func near(p: Vector2) -> bool:
	return absf(p.x - A.x + 14.0) < REACH and absf(p.y - A.y - 16.0) < REACH


static func level(p: Vector2, calc: float) -> Vector2:
	## Spiegel und Weißwasser an einer Stelle, x = NAN außerhalb. Die berechnete Strecke entlang des Laufs trifft die schräge
	## Krone nur teilweise: Oberwasser stand über dem Rücken, Unterwasser reichte die Schräge hinauf.
	if not near(p):
		return Vector2(NAN, 0.0)
	var q := uv(p)
	if q.y < 0.0:
		if q.y < -45.0 or q.x < -25.0 or q.x > 70.0:
			return Vector2(NAN, 0.0)
		return Vector2(lerpf(POOL, calc, smoothstep(30.0, 45.0, -q.y)), 0.0)
	if q.x < -14.0 or q.x > 62.0 or q.y > 60.0:
		return Vector2(NAN, 0.0)
	var y := lerpf(TAIL, RIVER, smoothstep(17.0, 27.0, q.y))
	if q.y > 26.0:
		y = lerpf(y, minf(calc, RIVER), smoothstep(26.0, 34.0, q.y))
	var on := smoothstep(-1.5, 0.5, q.x) * (1.0 - smoothstep(CREST - 0.5, CREST + 1.5, q.x))
	var wild := 0.95 * (1.0 - smoothstep(12.8, 16.5, q.y)) * on
	return Vector2(y, maxf(wild, 0.38 * smoothstep(16.0, 19.0, q.y) * (1.0 - smoothstep(24.0, 29.0, q.y))))


static func blocked(p: Vector2) -> bool:
	## Zellen unter dem Rücken und den Bauten bleiben ohne Wasser, sonst mitteln die Ecken Ober- und Unterwasser
	if not near(p):
		return false
	var q := uv(p)
	return q.y > 0.0 and q.y < 8.0 and q.x > -5.0 and q.x < 54.0


static func cutter(p: Vector2, size: float) -> PackedVector2Array:
	## Schneidet eine Zelle mit der Ecke p an der Kronenlinie: Fläche unterstrom der Krone, leer, wenn sie nicht berührt wird
	if not near(p):
		return PackedVector2Array()
	var lo := INF
	var hi := -INF
	for k in 4:
		var q := uv(p + Vector2(k & 1, k >> 1) * size)
		if q.x < -6.0 or q.x > 55.0:
			return PackedVector2Array()
		lo = minf(lo, q.y)
		hi = maxf(hi, q.y)
	if lo >= 0.0 or hi <= 0.0:
		return PackedVector2Array()
	return PackedVector2Array([A - T * 9.0, A + T * 58.0, A + T * 58.0 + D * 6.0, A - T * 9.0 + D * 6.0])


# --- Bauwerk -----------------------------------------------------------------------------------------------------------

static func pt(u: float, v: float, y: float) -> Vector3:
	return Vector3(A.x + T.x * u + D.x * v, y, A.y + T.y * u + D.y * v)


static func _back(v: float) -> float:
	return BACK_Y - SLOPE * v


static func _floor(v: float) -> float:
	## Sohle des Ablaufkanals zwischen Fischtreppe und Plattform
	return lerpf(20.6, 19.0, clampf(v / 2.2, 0.0, 1.0)) if v < 2.2 else lerpf(19.0, 16.9, clampf((v - 2.2) / 12.3, 0.0, 1.0))


static func build(parent: Node3D, terrain: Terrain) -> void:
	var half := terrain.world_size * 0.5
	if absf(A.x - terrain.center.x) > half or absf(A.y - terrain.center.y) > half:
		return
	var tu := Vector3(T.x, 0, T.y)
	var tv := Vector3(D.x, 0, D.y)
	var up := Vector3.UP
	var faces := PackedVector3Array()
	var wet := BridgePen.new()
	wet.top_y = POOL
	wet.base_y = TAIL
	# Rücken: Raster 1,3 x 1 m mit gesetzten Platten, die Fugen zeichnet der Shader
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 41
	var nu := 28
	var nv := 15
	var ys: Array[PackedFloat32Array] = []
	for j in nv + 1:
		var row := PackedFloat32Array()
		for i in nu + 1:
			row.append(_back(float(j)) + (rnd.randf_range(-0.045, 0.045) if j > 0 else 0.0))
		ys.append(row)
	_field(wet, ys, 0.0, CREST, nu, 1.0, 1.0, faces)
	var fl: Array[PackedFloat32Array] = []
	for j in nv + 1:
		fl.append(PackedFloat32Array([_floor(float(j)), _floor(float(j)) - 0.05, _floor(float(j))]))
	_field(wet, fl, LADDER, QUAY, 2, 1.0, 0.10, faces)
	# Aufsatz: 12 cm starke Bohle, darüber und davor das überlaufende Wasser
	wet.set_part(1, 1.0, 1.0)
	for i in nu:
		var a := CREST * float(i) / nu
		var b := CREST * float(i + 1) / nu
		var ta := POOL + 0.012
		var p := [pt(a, -0.10, ta), pt(b, -0.10, ta), pt(b, 0.05, ta - 0.03), pt(a, 0.05, ta - 0.03), pt(a, 0.17, BACK_Y - 0.06), pt(b, 0.17, BACK_Y - 0.06)]
		wet.quad(p[0], p[1], p[2], p[3], up, tu, Vector2(a, 0), Vector2(b, 0), Vector2(b, 0.15), Vector2(a, 0.15))
		wet.quad(p[3], p[2], p[5], p[4], (tv + up * 0.35).normalized(), tu, Vector2(a, 0.15), Vector2(b, 0.15), Vector2(b, 0.5), Vector2(a, 0.5))
	# Fischtreppe: Becken mit Querwänden, der Durchlass wechselt die Seite
	var wood := BridgePen.new()
	var iron := BridgePen.new()
	iron.set_part(BridgeParts.S_WELD, 1.0, 0.12)
	iron.top_y = 23.0
	iron.base_y = 15.0
	var v0 := 0.04
	var um := (CREST + LADDER) * 0.5
	for k in BAYS + 1:
		var v := v0 + BAY * k
		var y := POOL - 0.12 - DROP * k                         # Spiegel oberhalb dieser Wand
		var left := k % 2 == 0
		var w := LADDER - CREST - 0.20 - 0.40
		var uc := um + (0.20 if left else -0.20)
		wood.box(pt(uc, v, y - 0.42), tu * (w * 0.5), up * 0.48, tv * 0.04)
		var ug := CREST + 0.10 + 0.20 if left else LADDER - 0.10 - 0.20
		wet.set_part(1, 0.9, 1.0)
		wet.quad(pt(ug - 0.2, v, y), pt(ug + 0.2, v, y), pt(ug + 0.2, v + 0.14, y - DROP), pt(ug - 0.2, v + 0.14, y - DROP), (tv + up * 0.3).normalized(), tu,
			Vector2(ug - 0.2, 0.15), Vector2(ug + 0.2, 0.15), Vector2(ug + 0.2, 0.6), Vector2(ug - 0.2, 0.6))
		if k < BAYS:
			wet.set_part(2, 0.75, 1.0)
			wet.quad(pt(CREST + 0.05, v, y - DROP), pt(LADDER - 0.05, v, y - DROP), pt(LADDER - 0.05, v + BAY, y - DROP), pt(CREST + 0.05, v + BAY, y - DROP), up, tu,
				Vector2(0.0, 0.0), Vector2(2.2, 0.0), Vector2(2.2, BAY), Vector2(0.0, BAY))
		for u: float in [CREST, LADDER]:
			var o := -tu if u == CREST else tu                    # nach außen
			var top := y + 0.42
			iron.box(pt(u, v, top - 1.55) + o * 0.09, tv * 0.035, up * 1.58, tu * 0.05)
			if k == BAYS:
				continue
			# Wand eines Beckens, oben mit dem Gefälle
			var lo := y - DROP - 2.6
			for side: float in [1.0, -1.0]:
				var n := o * side
				var s := pt(u, v, 0.0) + n * 0.04
				var e := pt(u, v + BAY, 0.0) + n * 0.04
				var L := top - lo
				wood.quad(s + up * lo, e + up * (lo - DROP), e + up * (top - DROP), s + up * top, n, tv, Vector2(BAY * k, 0), Vector2(BAY * (k + 1), 0), Vector2(BAY * (k + 1), L), Vector2(BAY * k, L))
				if side > 0.0:
					faces.append_array([s + up * lo, e + up * (lo - DROP), e + up * (top - DROP), s + up * lo, e + up * (top - DROP), s + up * top])
			var a := pt(u, v, top)
			var b := pt(u, v + BAY, top - DROP)
			var hw := tu * 0.07
			iron.quad(a - hw, a + hw, b + hw, b - hw, (up + tv * 0.32).normalized(), tv, Vector2(0, 0), Vector2(0, 0.14), Vector2(BAY, 0.14), Vector2(BAY, 0))
			for side: float in [1.0, -1.0]:
				var h := hw * side
				iron.quad(a + h - up * 0.10, b + h - up * 0.10, b + h, a + h, tu * side, tv, Vector2(0, 0), Vector2(BAY, 0), Vector2(BAY, 0.10), Vector2(0, 0.10))
	# Beton: Abschlusswand des Oberwassers, Plattform des Krafthauses. Dessen Unterkante liegt in den Daten auf dem Unterwasser
	var conc := BridgePen.new()
	for b: Array in [[LADDER, 47.5, -0.40, 0.0, 15.0, 22.45], [QUAY, 52.0, 0.0, 20.2, 14.0, DECK_Y], [QUAY, 52.0, 19.9, 20.25, 14.0, DECK_Y + 0.12], [QUAY - 0.05, QUAY + 0.30, 0.0, 20.25, 14.0, DECK_Y + 0.12]]:
		var c := pt((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[4] + b[5]) * 0.5)
		var ax := tu * (float(b[1]) - float(b[0])) * 0.5
		var ay := up * (float(b[5]) - float(b[4])) * 0.5
		var az := tv * (float(b[3]) - float(b[2])) * 0.5
		conc.box(c, ax, ay, az, false)
		_box_faces(faces, c, ax, ay, az)
	# Schütz am Einlauf: Rahmen, Tafel und Spindel
	for u: float in [38.25, 40.05]:
		iron.box(pt(u, -0.55, 22.3), tu * 0.07, up * 1.35, tv * 0.07)
	iron.box(pt(39.15, -0.55, 23.58), tu * 1.05, up * 0.08, tv * 0.09)
	iron.box(pt(39.15, -0.55, 23.05), tu * 0.025, up * 0.55, tv * 0.025)
	wood.box(pt(39.15, -0.55, 21.9), tu * 0.83, up * 0.62, tv * 0.04)
	# Geländer an Kanal und Unterwasser
	var rail := BridgePen.new()
	rail.set_part(BridgeParts.S_WELD, 1.0, 0.1)
	rail.top_y = DECK_Y + 1.2
	rail.base_y = DECK_Y
	for line: Array in [[Vector2(QUAY + 0.12, 0.6), Vector2(QUAY + 0.12, 20.08)], [Vector2(QUAY + 0.12, 20.08), Vector2(51.8, 20.08)]]:
		var a: Vector2 = line[0]
		var b: Vector2 = line[1]
		var n := roundi(a.distance_to(b) / 1.6)
		for k in n + 1:
			var m := a.lerp(b, float(k) / n)
			rail.box(pt(m.x, m.y, DECK_Y + 0.62), tu * 0.022, up * 0.50, tv * 0.022)
		for h: float in [0.42, 0.78, 1.12]:
			BridgeMasonry._tube(rail, PackedVector3Array([pt(a.x, a.y, DECK_Y + 0.12 + h - 0.12), pt(b.x, b.y, DECK_Y + h)]), 0.024, 8)
	# Sandsteinmauer am östlichen Ende, oben mit dem Rücken abgetreppt
	var stone := BridgePen.new()
	for b: Array in [[-4.5, 3.5, 22.75], [3.5, 7.5, 21.9], [7.5, 13.0, 20.6]]:
		var c := pt(-0.35, (float(b[0]) + float(b[1])) * 0.5, (15.0 + float(b[2])) * 0.5)
		var ay := up * (float(b[2]) - 15.0) * 0.5
		var az := tv * (float(b[1]) - float(b[0])) * 0.5
		stone.box(c, tu * 0.35, ay, az, false)
		_box_faces(faces, c, tu * 0.35, ay, az)
	for e: Array in [[wet, material(), 1500.0, false], [wood, load("res://assets/materials/bridge_wood_timber.tres"), 420.0, true], [iron, BridgeParts.steel(Color(0.30, 0.30, 0.29)), 420.0, true],
			[conc, BridgeParts.concrete(true), 1500.0, true], [rail, BridgeParts.steel(Color(0.17, 0.33, 0.56)), 260.0, true], [stone, BridgeMasonry.material(true), 1500.0, true]]:
		var mi := MeshInstance3D.new()
		mi.mesh = (e[0] as BridgePen).mesh()
		mi.material_override = e[1]
		mi.visibility_range_end = e[2]
		if not e[3]:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(mi)
	_rocks(parent)
	_plants(parent)
	var body := StaticBody3D.new()
	body.set_meta("kind", "rail")                        # wie Mauern und Brüstungen der Brücken
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	cs.shape = sh
	body.add_child(cs)
	parent.add_child(body)


static func _field(pn: BridgePen, ys: Array[PackedFloat32Array], u0: float, u1: float, nu: int, dv: float, flow: float, faces: PackedVector3Array) -> void:
	## Fläche mit weichen Normalen aus Höhenreihen, ys[j][i] bei v = j * dv
	var tu := Vector3(T.x, 0, T.y)
	var du := (u1 - u0) / nu
	pn.set_part(0, 1.0, flow)
	var at := func(i: int, j: int) -> Vector3: return pt(u0 + du * i, dv * j, ys[j][i])
	var nrm := func(i: int, j: int) -> Vector3:
		var a: Vector3 = at.call(mini(i + 1, nu), j) - at.call(maxi(i - 1, 0), j)
		var b: Vector3 = at.call(i, mini(j + 1, ys.size() - 1)) - at.call(i, maxi(j - 1, 0))
		var n := a.cross(b).normalized()
		return n if n.y > 0.0 else -n
	for j in ys.size() - 1:
		for i in nu:
			var p: Vector3 = at.call(i, j)
			var q: Vector3 = at.call(i + 1, j)
			var r: Vector3 = at.call(i + 1, j + 1)
			var s: Vector3 = at.call(i, j + 1)
			var a := u0 + du * i
			pn.quad_n(p, q, r, s, nrm.call(i, j), nrm.call(i + 1, j), nrm.call(i + 1, j + 1), nrm.call(i, j + 1), tu,
				Vector2(a, dv * j), Vector2(a + du, dv * j), Vector2(a + du, dv * (j + 1)), Vector2(a, dv * (j + 1)), pn.color, pn.color, pn.color, pn.color)
	# Für die Kollision genügt die Ebene in Streifen von 3 m
	for j in range(0, ys.size() - 1, 3):
		var k := mini(j + 3, ys.size() - 1)
		var p: Vector3 = at.call(0, j)
		var q: Vector3 = at.call(nu, j)
		var r: Vector3 = at.call(nu, k)
		var s: Vector3 = at.call(0, k)
		faces.append_array([p, q, r, p, r, s])


static func _box_faces(faces: PackedVector3Array, c: Vector3, ax: Vector3, ay: Vector3, az: Vector3) -> void:
	for e: Array in [[ax, ay, az], [az, ay, ax], [ax, az, ay]]:
		for s: float in [1.0, -1.0]:
			var o: Vector3 = c + e[2] * s
			var a: Vector3 = o - e[0] - e[1]
			var b: Vector3 = o + e[0] - e[1]
			var d: Vector3 = o + e[0] + e[1]
			var f: Vector3 = o - e[0] + e[1]
			faces.append_array([a, b, d, a, d, f])


static func _rocks(parent: Node3D) -> void:
	## Blöcke am Fuß des Rückens und in der Strecke darunter: dicht am Ende der Fischtreppe, sonst einzeln (Fotos 2014, 2015)
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 17
	var xs: Array = [[], [], [], []]
	for g: Array in [[25.0, 36.5, 13.5, 21.0, 95, 0.18, 0.46], [0.5, 10.0, 13.0, 23.0, 38, 0.15, 0.40], [2.0, 38.0, 13.0, 29.0, 60, 0.10, 0.30], [12.0, 24.0, 15.0, 19.0, 14, 0.18, 0.36]]:
		for k in int(g[4]):
			var u := rnd.randf_range(g[0], g[1])
			var v := rnd.randf_range(g[2], g[3])
			var sz := lerpf(g[5], g[6], pow(rnd.randf(), 1.8))
			var y := lerpf(TAIL, RIVER, smoothstep(17.0, 27.0, v)) - sz * rnd.randf_range(0.05, 0.45)
			var bs := Basis.from_euler(Vector3((rnd.randf() - 0.5) * 0.6, rnd.randf() * TAU, (rnd.randf() - 0.5) * 0.6)).scaled_local(Vector3(sz * rnd.randf_range(1.0, 1.7), sz * rnd.randf_range(0.6, 0.95), sz))
			(xs[rnd.randi() % 4] as Array).append(Transform3D(bs, pt(u, v, y)))
	for k in 4:
		var mm := MultiMesh.new()
		RenderUtil.fill_multimesh(mm, xs[k])
		mm.mesh = RiverBank.block(k)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = RiverBank.stream_material()
		mi.visibility_range_end = 320.0
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		parent.add_child(mi)


static func _plants(parent: Node3D) -> void:
	## Büschel in den Fugen des Rückens und in den Becken der Fischtreppe, Weidenschösslinge zwischen den Blöcken (Fotos vom Sommer)
	if TreeModels._shrub.is_empty():         # kopflose Prüfungen ohne geladenen Bewuchs
		return
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 29
	var veg := {}
	var put := func(model: String, u: float, v: float, y: float, sc: float) -> void:
		var b := Basis(Vector3.UP, rnd.randf() * TAU).scaled(Vector3(sc, sc * rnd.randf_range(0.85, 1.15), sc))
		(veg.get_or_add(model, []) as Array).append(Transform3D(b, pt(u, v, y)))
	for k in 26:                             # in den Querfugen, nach unten hin mehr
		var v := roundf(1.0 + 12.0 * sqrt(rnd.randf()))
		put.call("ampfer_a" if rnd.randf() < 0.6 else "nessel_a", rnd.randf_range(0.8, CREST - 0.6), v, _back(v) - 0.05, rnd.randf_range(0.35, 0.65))
	for k in BAYS:
		if rnd.randf() < 0.6:
			var v := 0.04 + BAY * (k + rnd.randf_range(0.3, 0.7))
			put.call("nessel_a", rnd.randf_range(CREST + 0.5, LADDER - 0.5), v, _floor(v) + 0.1, rnd.randf_range(0.5, 0.8))
	for k in 16:
		var v := rnd.randf_range(14.5, 24.0)
		var u := rnd.randf_range(24.0, 36.0) if k % 4 > 0 else rnd.randf_range(1.0, 10.0)
		var y := lerpf(TAIL, RIVER, smoothstep(17.0, 27.0, v)) - 0.05
		put.call("weide_a" if k % 3 == 0 else "nessel_a", u, v, y, rnd.randf_range(0.35, 0.6) if k % 3 == 0 else rnd.randf_range(0.7, 1.1))
	for model: String in veg:
		if model in TreeModels.SHRUBS:
			GroundCover.add_shrubs(parent, model, veg[model], 24.0, 320.0, true, true)
		else:
			for n: Node3D in TreeModels.boden_knoten(model, veg[model], 24.0):
				parent.add_child(n)


static func material() -> Material:
	var m := TexLib.get_shared("weir")
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/weir.gdshader")
	sm.set_shader_parameter("tail", TAIL)
	return TexLib.shared_material("weir", sm)
