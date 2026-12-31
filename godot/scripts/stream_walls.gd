class_name StreamWalls
extends RefCounted
## Betonmauern am Unterlauf der Weißeritz, zwischen der Brücke an der Mündung und der Hamburger Straße.
##
## Die Karte führt sie nicht. Das Höhenraster verschleift den 4 bis 6 m hohen Absatz auf zwei Meter, im Spiel stand dort eine
## Grasklippe mit gezogener Textur. Fotos von 2024 und 2025 zeigen auf beiden Seiten senkrechten Beton mit Dehnfugen, hellem Fußband
## und Kalkfahnen, am Westufer mit einem grünen Maschendrahtzaun, am Ostufer mit überhängendem Gebüsch.
## Verlauf, Krone und Fuß misst tools/ufermauern.py.

const FILE := "res://assets/bruecken/ufermauern.json"
const BACK := 1.5              # so weit hinter der Kante liegt der Boden schon auf Fußhöhe, sonst sticht das Meternetz vorn durch die Mauer
const COVER := 3.4             # so weit reicht der Boden hinter der Mauerkrone, der diese Lücke deckt
const BERM := 0.45             # Anlandung am Mauerfuß
const THICK := 0.45
const WING := 1.4              # an den freien Enden läuft die Mauer auf dieser Länge schräg in die Böschung
const WIDE := 1.8             # Kronenbreite neben befestigten Flächen ("fest" zählt diese Felder vom südlichen Ende): Dort bleibt der Boden dahinter
const KEEP := 1.0              # so weit vor den Enden bleibt der Boden, wie er ist: Sonst sähe man seitlich unter die Hinterfüllung

## Bogen der Brücke an der Mündung. Die Karte kennt nur eine ebene Platte. Fotos von 2005 und 2020 zeigen einen flachen Betonbogen von
## Mauer zu Mauer und in der Mitte je Seite einen Block im Geländer. Stich und Blockmaße sind am 1,1 m hohen Geländer der Fotos geschätzt
const ARCH_AT := Vector2(-3012.76, -1429.76)      # Nullpunkt: stromauf liegende Deckkante am Westende
const ARCH_DIR := Vector2(0.84426, -0.53594)
const ARCH_Q := [-0.10, 5.41]                      # Deckkanten, quer zur Brücke
const ARCH_S := [2.4, 26.9]                        # Kämpfer, längs
const ARCH_DECK := -5.1
const ARCH_CROWN := -6.16                          # knapp unter der Platte
const ARCH_RISE := 2.2
const ARCH_WATER := -9.46

static var _all = null
static var _lock := Mutex.new()


static func _load() -> Array:
	# Kacheln entstehen in mehreren Threads
	_lock.lock()
	if _all == null:
		var got = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
		_all = got if got is Array else []
	var res: Array = _all
	_lock.unlock()
	return res


static func _box(w: Dictionary) -> Rect2:
	var pts: Array = w["p"]
	var box := Rect2(pts[0][0], pts[0][1], 0.0, 0.0)
	for p: Array in pts:
		box = box.expand(Vector2(p[0], p[1]))
	return box


static func prepare(city: Dictionary, area: Rect2) -> void:
	## Steinsatz, Blockreihe, Kies und Bewuchs von stream_bank.gd entfallen zwischen den Mauern: Die Uferlinie der Karte läuft hier auf
	## der Mauerkrone, der Kies lag deshalb oben auf dem Weg
	var all := _load()
	if all.is_empty():
		return
	var box := _box(all[0])
	for w: Dictionary in all:
		box = box.merge(_box(w))
	box = box.grow(4.0)
	if not box.intersects(area):
		return
	var bank: Dictionary = city.get("ufer", {})
	var parts: Array = (bank.get("abschnitte", []) as Array).duplicate()
	parts.append({"feld": [box.position.x, box.position.y, box.end.x, box.end.y], "eigen": true})
	bank["abschnitte"] = parts
	city["ufer"] = bank


static func level(t: Terrain, done: Dictionary) -> void:
	## Boden vor der Mauer auf den Fuß, dahinter auf die Krone. Aufgerufen aus BridgeEnds.level
	var half := t.world_size * 0.5
	var org := t.center - Vector2(half, half)
	for w: Dictionary in _load():
		var box := _box(w).grow(5.0)
		if not box.intersects(Rect2(org, Vector2(t.world_size, t.world_size))):
			continue
		var pts: Array = w["p"]
		var water := Vector2(w["wasser"][0], w["wasser"][1])
		var paved: int = pts.size() - 1 - int(w.get("fest", 0))      # ab diesem Feld
		for z in range(maxi(floori(box.position.y - org.y), 0), mini(ceili(box.end.y - org.y), t.grid_w)):
			for x in range(maxi(floori(box.position.x - org.x), 0), mini(ceili(box.end.x - org.x), t.grid_w)):
				var q := org + Vector2(x + 0.5, z + 0.5)
				var best := INF
				var off := 0.0
				var top := 0.0
				var foot := 0.0
				var hard := false
				for i in pts.size() - 1:
					var a := Vector2(pts[i][0], pts[i][1])
					var d := Vector2(pts[i + 1][0], pts[i + 1][1]) - a
					var f := (q - a).dot(d) / d.length_squared()
					# an den Knicken überlappen die Felder, an den Enden der Mauer nicht
					if f < (0.0 if i == 0 else -0.3) or f > (1.0 if i == pts.size() - 2 else 1.3):
						continue
					f = clampf(f, 0.0, 1.0)
					if (i == 0 and f * d.length() < KEEP) or (i == pts.size() - 2 and (1.0 - f) * d.length() < KEEP):
						continue
					var gap := q - (a + d * f)
					if gap.length() < best:
						best = gap.length()
						off = best * signf(gap.dot(water))
						top = lerpf(pts[i][2], pts[i + 1][2], f)
						foot = lerpf(pts[i][3], pts[i + 1][3], f)
						hard = i >= paved or (i == paved - 1 and (1.0 - f) * d.length() < KEEP)
				if best > 4.0 or (hard and off < 0.0):
					continue
				var o := z * t.grid_w + x
				if off > -BACK:
					var y := foot + BERM * (1.0 - clampf(off / 3.5, 0.0, 1.0))
					if t.heights[o] > y:
						t.heights[o] = y
						done[o] = true
				elif off > -COVER and t.heights[o] < top:
					t.heights[o] = top
					done[o] = true


static func build(parent: Node3D, t: Terrain) -> void:
	## Aufgerufen aus walls.gd
	var half := t.world_size * 0.5
	var area := Rect2(t.center - Vector2(half, half), Vector2(half, half) * 2.0)
	var pens := {}
	var cells := {}
	var shrubs := {}
	var fence := SurfaceTool.new()
	fence.begin(Mesh.PRIMITIVE_TRIANGLES)
	var posts: Array = []
	var body := StaticBody3D.new()
	body.name = "Betonufer"
	body.set_meta("kind", "wall")
	for w: Dictionary in _load():
		_wall(w, t, area, pens, cells, body)
		if w["name"] == "West":
			_fence(w, area, fence, posts)
		else:
			_shrubs(w, t, area, shrubs)
	var span := {}
	if area.has_point(Vector2(ARCH_AT.x, ARCH_AT.y)):
		_arch(span, body)
	if body.get_child_count() == 0:
		body.free()
		return
	var node := Node3D.new()
	node.name = "StreamWalls"
	parent.add_child(node)
	node.add_child(body)
	BridgePen.flush(pens, node, _concrete(), 1600.0)
	BridgePen.flush(span, node, BridgeParts.concrete(), 1600.0)
	for c: Vector2i in cells:
		var mi := MeshInstance3D.new()
		mi.mesh = (cells[c] as SurfaceTool).commit()
		mi.material_override = StreamBank._material()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 700.0
		mi.visibility_range_end_margin = 60.0
		node.add_child(mi)
	if not posts.is_empty():
		var mat: Material = parent.get("mat_fence")
		var mi := MeshInstance3D.new()
		mi.mesh = fence.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 260.0
		mi.visibility_range_end_margin = 20.0
		node.add_child(mi)
		var post := CylinderMesh.new()
		post.top_radius = 0.024
		post.bottom_radius = 0.024
		post.height = 1.35
		post.radial_segments = 8
		post.rings = 1
		var mm := MultiMesh.new()
		RenderUtil.fill_multimesh(mm, posts)
		mm.mesh = post
		var pi := MultiMeshInstance3D.new()
		pi.multimesh = mm
		pi.material_override = BridgeParts.steel(Color("#25382c"))
		pi.visibility_range_end = 160.0
		pi.visibility_range_end_margin = 12.0
		node.add_child(pi)
	if TreeModels._shrub.is_empty():         # kopflose Prüfungen ohne geladenen Bewuchs
		return
	for model: String in shrubs:
		GroundCover.add_shrubs(node, model, shrubs[model], 60.0, 320.0, true)


static func _concrete() -> Material:
	var m := TexLib.get_shared("bridge_concrete_ufer")
	if m != null:
		return m
	var sm := RenderUtil.kopie(BridgeParts.concrete())
	sm.set_shader_parameter("wall_uv", true)                 # Dehnfugen alle 8 m, Abdeckung alle 2 m
	sm.set_shader_parameter("tint", Vector3(1.08, 0.99, 0.86))      # Waschbeton mit braunem Zuschlag (Fotos)
	return TexLib.shared_material("bridge_concrete_ufer", sm)


static func _wall(w: Dictionary, t: Terrain, area: Rect2, pens: Dictionary, cells: Dictionary, body: StaticBody3D) -> void:
	const UP := Vector3.UP
	var water := Vector3(w["wasser"][0], 0.0, w["wasser"][1])
	var pts: Array = (w["p"] as Array).duplicate()
	pts.push_front(_wing(pts[0], pts[1], water, t))
	pts.push_back(_wing(pts[-1], pts[-2], water, t))
	var n := pts.size()
	var paved: int = n - 2 - int(w.get("fest", 0))      # ab diesem Feld breite Krone statt Bodenstreifen
	if paved == n - 2:
		paved = n
	var line := PackedVector3Array()
	for p: Array in pts:
		line.append(Vector3(p[0], 0.0, p[1]))
	var side := BridgePen.miter(line, 1.0)                   # Gehrung: Felder stoßen am Knick ohne Keil aneinander
	for i in n:
		if side[i].dot(water) < 0.0:
			side[i] = -side[i]
	var s := 0.0
	var rows: Array = []
	var rs := PackedFloat32Array()
	for i in n - 1:
		var a := line[i]
		var b := line[i + 1]
		var L := a.distance_to(b)
		var here := area.has_point(Vector2((a.x + b.x) * 0.5, (a.z + b.z) * 0.5))      # jedes Feld gehört genau einer Kachel
		if here:
			var tan := (b - a) / L
			var o := Vector3(tan.z, 0.0, -tan.x)
			o = o if o.dot(water) > 0.0 else -o
			var ta := float(pts[i][2]) + 0.12
			var tb := float(pts[i + 1][2]) + 0.12
			var fa := float(pts[i][3])
			var fb := float(pts[i + 1][3])
			var back := WIDE if i >= paved else THICK
			var pn := BridgePen.at(pens, (a + b) * 0.5)
			pn.top_y = maxf(ta, tb)
			pn.base_y = minf(fa, fb) + BERM
			# Querschnitt von unten: Fußband 6 cm vor der Wand, Wand, Abdeckung mit 4 cm Überstand
			var foot := 1.25
			var prof := [[0.06, -0.9, 0], [0.06, foot - 0.05, 0], [0.0, foot, 0]]
			for k in prof.size() - 1:
				var p0: Array = prof[k]
				var p1: Array = prof[k + 1]
				pn.set_part(BridgeParts.C_KAPPE if k == 1 else BridgeParts.C_SIDE, 0.95)
				_band(pn, a, b, side[i], side[i + 1], [p0[0], fa + p0[1], fb + p0[1]], [p1[0], fa + p1[1], fb + p1[1]], tan, s, L)
			pn.set_part(BridgeParts.C_SIDE, 1.0)
			_band(pn, a, b, side[i], side[i + 1], [0.0, fa + foot, fb + foot], [0.0, ta - 0.16, tb - 0.16], tan, s, L)
			pn.set_part(BridgeParts.C_KAPPE, 1.0)
			_band(pn, a, b, side[i], side[i + 1], [0.0, ta - 0.16, tb - 0.16], [0.04, ta - 0.16, tb - 0.16], tan, s, L)
			_band(pn, a, b, side[i], side[i + 1], [0.04, ta - 0.16, tb - 0.16], [0.04, ta, tb], tan, s, L)
			_band(pn, a, b, side[i], side[i + 1], [0.04, ta, tb], [-back, ta + 0.01, tb + 0.01], tan, s, L)
			_band(pn, a, b, side[i], side[i + 1], [-back, ta + 0.01, tb + 0.01], [-back, ta - 0.6, tb - 0.6], tan, s, L)
			if i == paved:                           # Seite der breiten Krone
				pn.quad(a - o * THICK + UP * (ta - 0.6), a - o * back + UP * (ta - 0.6), a - o * back + UP * (ta + 0.01), a - o * THICK + UP * (ta + 0.01), -tan, o,
					Vector2(0, ta - 0.6), Vector2(back - THICK, ta - 0.6), Vector2(back - THICK, ta), Vector2(0, ta))
			for e in 2:                              # Stirn an den freien Enden
				if (e == 0 and i == 0) or (e == 1 and i == n - 2):
					var c := a if e == 0 else b
					var y0 := (fa if e == 0 else fb) - 0.9
					var y1 := ta if e == 0 else tb
					pn.set_part(BridgeParts.C_SIDE, 0.95)
					pn.quad(c + UP * y0, c - o * THICK + UP * y0, c - o * THICK + UP * y1, c + UP * y1, -tan if e == 0 else tan, o, Vector2(0, y0), Vector2(THICK, y0),
						Vector2(THICK, y1), Vector2(0, y1))
			# Körper: Wand samt Hinterfüllung, auf der man oben steht
			var lap := tan * 0.05
			var hull := PackedVector3Array()
			var deep := back if i >= paved else COVER
			for e: Array in [[a - lap, side[i], fa, ta], [b + lap, side[i + 1], fb, tb]]:
				for q: Vector2 in [Vector2(0.05, e[2] - 0.9), Vector2(0.05, e[3]), Vector2(-back, e[3]), Vector2(-deep, e[3] - 0.10), Vector2(-deep, e[2] - 0.9)]:
					hull.append((e[0] as Vector3) + (e[1] as Vector3) * q.x + UP * q.y)
			var shape := ConvexPolygonShape3D.new()
			shape.points = hull
			var cs := CollisionShape3D.new()
			cs.shape = shape
			body.add_child(cs)
			if i < paved:
				if rows.is_empty():
					rows.append(_cover(line[i], side[i], float(pts[i][2]), t, 0.0 if i == 0 else 1.0))
					rs.append(s)
				# Vor der breiten Krone taucht der Streifen neben der Mauer in den Boden
				rows.append(_cover(line[i + 1], side[i + 1], float(pts[i + 1][2]), t, 0.0 if i == n - 2 else (0.2 if i == paved - 1 else 1.0)))
				rs.append(s + L)
		s += L
	if rows.size() > 1:
		StreamBank._strip(cells, rows, rs)


static func _arch(pens: Dictionary, body: StaticBody3D) -> void:
	const UP := Vector3.UP
	var tan := Vector3(ARCH_DIR.x, 0.0, ARCH_DIR.y)
	var out := Vector3(ARCH_DIR.y, 0.0, -ARCH_DIR.x)            # quer, stromab
	var org := Vector3(ARCH_AT.x, 0.0, ARCH_AT.y)
	var mid: float = (ARCH_S[0] + ARCH_S[1]) * 0.5
	var half: float = (ARCH_S[1] - ARCH_S[0]) * 0.5
	var pn := BridgePen.at(pens, org + tan * mid + out * 2.6)
	pn.top_y = ARCH_DECK
	pn.base_y = ARCH_WATER
	const N := 24
	const LIP := 0.04                                           # Bogenrand steht vor der Stirnwand
	var q0: float = ARCH_Q[0]
	var q1: float = ARCH_Q[1]
	for i in N:
		var s := [mid + half * (2.0 * i / N - 1.0), mid + half * (2.0 * (i + 1) / N - 1.0)]
		var y := []
		var nn := []
		var hb := []
		for k in 2:
			var u: float = (s[k] - mid) / half
			y.append(ARCH_CROWN - ARCH_RISE * u * u)
			nn.append((tan * (-2.0 * ARCH_RISE * u / half) - UP).normalized())
			hb.append(0.22 + 0.30 * absf(u))
		var a: Vector3 = org + tan * s[0]
		var b: Vector3 = org + tan * s[1]
		# Untersicht
		pn.set_part(BridgeParts.C_SOFFIT, 0.62)
		var c := pn.color
		pn.quad_n(a + out * (q0 - LIP) + UP * y[0], b + out * (q0 - LIP) + UP * y[1], b + out * (q1 + LIP) + UP * y[1], a + out * (q1 + LIP) + UP * y[0], nn[0], nn[1], nn[1], nn[0], tan,
			Vector2(s[0], 0.0), Vector2(s[1], 0.0), Vector2(s[1], q1 - q0), Vector2(s[0], q1 - q0), c, c, c, c)
		for f: Array in [[q0, -1.0], [q1, 1.0]]:
			var o: Vector3 = out * float(f[1])
			var at := out * float(f[0]) - o * 0.004
			var lip := out * float(f[0]) + o * LIP
			pn.set_part(BridgeParts.C_SIDE, 0.95)
			pn.quad(a + at + UP * y[0], b + at + UP * y[1], b + at + UP * (ARCH_DECK - 0.98), a + at + UP * (ARCH_DECK - 0.98), o, tan, Vector2(s[0], y[0]), Vector2(s[1], y[1]),
				Vector2(s[1], ARCH_DECK - 0.98), Vector2(s[0], ARCH_DECK - 0.98))
			pn.set_part(BridgeParts.C_KAPPE, 0.95)
			pn.quad(a + lip + UP * y[0], b + lip + UP * y[1], b + lip + UP * (y[1] + hb[1]), a + lip + UP * (y[0] + hb[0]), o, tan, Vector2(s[0], 0.0), Vector2(s[1], 0.0), Vector2(s[1], hb[1]), Vector2(s[0], hb[0]))
			pn.quad(a + lip + UP * (y[0] + hb[0]), b + lip + UP * (y[1] + hb[1]), b + at + UP * (y[1] + hb[1]), a + at + UP * (y[0] + hb[0]), UP, tan, Vector2(s[0], 0.0), Vector2(s[1], 0.0), Vector2(s[1], LIP), Vector2(s[0], LIP))
		if i % 3 == 0:
			var e: float = minf(mid + half * (2.0 * (i + 3) / N - 1.0), ARCH_S[1])
			var hull := PackedVector3Array()
			for x: float in [s[0], e]:
				var u := (x - mid) / half
				for q in [q0, q1]:
					hull.append(org + tan * x + out * q + UP * (ARCH_CROWN - ARCH_RISE * u * u))
					hull.append(org + tan * x + out * q + UP * (ARCH_DECK - 0.5))
			_solid(body, hull)
	# Gesims an den Deckkanten, darauf steht das Geländer
	for f: Array in [[q0, -1.0], [q1, 1.0]]:
		var o: Vector3 = out * float(f[1])
		pn.set_part(BridgeParts.C_KAPPE, 1.0)
		var a: Vector3 = org + tan * (float(ARCH_S[0]) - 0.4) + out * float(f[0])
		var b: Vector3 = org + tan * (float(ARCH_S[1]) + 0.4) + out * float(f[0])
		var L := a.distance_to(b)
		var prof := [[-0.01, ARCH_DECK - 0.36], [0.07, ARCH_DECK - 0.33], [0.07, ARCH_DECK + 0.02], [-0.42, ARCH_DECK + 0.04]]
		for k in 3:
			var p: Array = prof[k]
			var q: Array = prof[k + 1]
			_band(pn, a, b, o, o, [p[0], p[1], p[1]], [q[0], q[1], q[1]], tan, 0.0, L)
		# Block in der Mitte. Seine Jahreszahlen sind auf den Fotos nicht sicher lesbar und fehlen deshalb
		var c: Vector3 = org + tan * mid + out * float(f[0]) - o * 0.20
		pn.set_part(BridgeParts.C_SIDE, 1.0)
		pn.box(c + UP * (ARCH_DECK + 0.63), tan * 0.76, UP * 0.65, o * 0.29, false)
		pn.set_part(BridgeParts.C_KAPPE, 1.0)
		pn.box(c + UP * (ARCH_DECK + 1.33), tan * 0.80, UP * 0.06, o * 0.33)
		var hull := PackedVector3Array()
		for x: float in [-0.78, 0.78]:
			for z: float in [-0.3, 0.3]:
				for h: float in [0.0, 1.39]:
					hull.append(c + tan * x + o * z + UP * (ARCH_DECK + h))
		_solid(body, hull)
	# Widerlager hinter den Kämpfern
	pn.set_part(BridgeParts.C_SIDE, 0.9)
	for e: float in [float(ARCH_S[0]) - 0.6, float(ARCH_S[1]) + 0.6]:
		pn.box(org + tan * e + out * (q0 + q1) * 0.5 + UP * (ARCH_WATER - 0.5 + ARCH_DECK - 0.98) * 0.5, tan * 0.6, UP * (ARCH_DECK - 0.98 - ARCH_WATER + 0.5) * 0.5, out * (q1 - q0) * 0.5, false)


static func _solid(body: StaticBody3D, hull: PackedVector3Array) -> void:
	var shape := ConvexPolygonShape3D.new()
	shape.points = hull
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)


static func _band(pn: BridgePen, a: Vector3, b: Vector3, na: Vector3, nb: Vector3, p: Array, q: Array, tan: Vector3, s: float, L: float) -> void:
	## Fläche zwischen zwei Punkten des Querschnitts: je [Abstand zum Wasser, Höhe am Anfang, Höhe am Ende]
	var a0 := a + na * float(p[0]) + Vector3.UP * float(p[1])
	var b0 := b + nb * float(p[0]) + Vector3.UP * float(p[2])
	var a1 := a + na * float(q[0]) + Vector3.UP * float(q[1])
	var b1 := b + nb * float(q[0]) + Vector3.UP * float(q[2])
	var dx := float(q[0]) - float(p[0])
	var dy := float(q[1]) - float(p[1])
	var o := (na + nb).normalized()
	var nrm := (o * dy - Vector3.UP * dx).normalized()
	var wide := Vector2(dx, dy).length()
	pn.quad(a0, b0, b1, a1, nrm, tan, Vector2(s, a0.y), Vector2(s + L, b0.y), Vector2(s + L, b0.y + wide), Vector2(s, a0.y + wide))


static func _wing(end: Array, prev: Array, water: Vector3, t: Terrain) -> Array:
	## Punkt jenseits eines freien Endes: Krone knapp unter dem Boden
	var d := Vector2(end[0] - prev[0], end[1] - prev[1]).normalized() * WING
	var q := Vector2(end[0], end[1]) + d - Vector2(water.x, water.z) * 0.4
	return [end[0] + d.x, end[1] + d.y, clampf(t.ground_at(q.x, q.y) - 0.22, float(end[3]) + 1.6, end[2]), end[3]]


static func _cover(p: Vector3, side: Vector3, top: float, t: Terrain, high: float) -> Array:
	## Boden hinter der Krone. Er liegt innen knapp über dem Gelände und taucht am Ende darunter, am Flügel auf ganzer Breite
	## (high = 0). high: Anteil der Breite, der auf Kronenhöhe liegt
	var out := PackedVector3Array()
	var uv := PackedVector2Array()
	for f: float in [0.0, 0.35, 0.75, 1.0]:
		var d := lerpf(-THICK + 0.06, -COVER - 0.4, f)
		var q := p + side * d
		var g := maxf(t.ground_at(q.x, q.z), top - 0.8)      # jenseits der Kachelgrenze kennt das Gelände nur seine Randzelle
		if f >= high:
			q.y = g - 0.10
		else:
			q.y = top + 0.08 if f < 0.5 else (maxf(top, g) + 0.05 if f < 0.9 else g - 0.10)
		out.append(q)
		uv.append(Vector2(f, -1.0))                  # nur Bewuchs, kein Steinsatz (bank_pitching.gdshader)
	return [out, uv]


static func _fence(w: Dictionary, area: Rect2, st: SurfaceTool, posts: Array) -> void:
	## Maschendraht auf der Krone des Westufers, Rohrpfosten alle 2,5 m
	var pts: Array = w["p"]
	var water := Vector3(w["wasser"][0], 0.0, w["wasser"][1])
	var s := 0.0
	for i in pts.size() - 1:
		var a := Vector3(pts[i][0], float(pts[i][2]) + 0.12, pts[i][1]) - water * 0.25
		var b := Vector3(pts[i + 1][0], float(pts[i + 1][2]) + 0.12, pts[i + 1][1]) - water * 0.25
		var L := a.distance_to(b)
		if area.has_point(Vector2((a.x + b.x) * 0.5, (a.z + b.z) * 0.5)):
			var up := Vector3.UP * 1.25
			for q: Array in [[a, 0.0, 1.0], [b + up, L, 0.0], [b, L, 1.0], [a, 0.0, 1.0], [a + up, 0.0, 0.0], [b + up, L, 0.0]]:
				st.set_normal(water)
				st.set_uv(Vector2(s + float(q[1]), q[2]))
				st.add_vertex(q[0])
			var n := maxi(1, roundi(L / 2.5))
			for k in n:
				posts.append(Transform3D(Basis(), a.lerp(b, float(k) / n) + Vector3.UP * 0.66))
		s += L


static func _shrubs(w: Dictionary, t: Terrain, area: Rect2, out: Dictionary) -> void:
	## Dichtes Gebüsch hinter der Ostmauer, es hängt über die Krone. Die ersten 25 m am Biergarten sind frei (Foto vom 12. Mai 2024)
	var pts: Array = w["p"]
	var water := Vector3(w["wasser"][0], 0.0, w["wasser"][1])
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 4711
	var s := 0.0
	for i in pts.size() - 1:
		var a := Vector3(pts[i][0], pts[i][2], pts[i][1])
		var b := Vector3(pts[i + 1][0], pts[i + 1][2], pts[i + 1][1])
		var L := a.distance_to(b)
		var here := area.has_point(Vector2((a.x + b.x) * 0.5, (a.z + b.z) * 0.5))
		var k := 0.0
		while k < L:
			var u := rnd.randf()
			var sc := rnd.randf_range(0.8, 1.35)
			var p := a.lerp(b, k / L) - water * rnd.randf_range(0.7, 1.7)
			var turn := rnd.randf() * TAU
			k += rnd.randf_range(1.0, 1.7)
			if not here or s + k < 25.0:
				continue
			var m := t.mask_at(p.x, p.z)
			if m.r + m.g > 0.3:                       # nicht auf dem Weg
				continue
			var model := "strauch_a" if u < 0.4 else ("strauch_b" if u < 0.75 else "weide_a")
			if not out.has(model):
				out[model] = []
			(out[model] as Array).append(Transform3D(Basis(Vector3.UP, turn).scaled(Vector3(sc, sc, sc)), p + Vector3.UP * 0.02))
		s += L
