class_name Hegereiter
extends RefCounted
## Hegereiterbrücke am Bienertwehr (erbaut 1779 bis 1782): drei flache Segmentbögen aus Sandstein über die Weißeritz. Die
## Kartendaten kennen hier nur eine 1 m dicke, waagerechte Platte.
## Lage und Breite: LoD2-Deck. Pfeiler: Luftbild (DOP20), Abstand 14,25 m. Widerlager: Uferkanten im Höhenraster. Lichte Weiten, Stich,
## Gesims und Vorlagen: Fotos von 2007 bis 2023 (Wikimedia Commons, Kategorie Hegereiterbrücke), Quellen in docs/bruecken_innenstadt.md.
##
## Örtliche Achsen: s entlang der Brücke von Westen nach Osten, q quer nach Oberstrom, jeweils in Metern ab dem westlichen Ende.

const TILE := "408_5652"
const LOD2 := "DESNATPU10003oh0"
const A := Vector2(-2110.405, 2809.485)
const D := Vector2(0.5670, -0.8237)
const N := Vector2(0.8237, 0.5670)
const LEN := 49.35
const MID := 25.4
const HALF := 2.85                   # Stirnwand
const CURB := 2.45                   # Innenkante der Gesimsplatte
const PIERS := [18.275, 32.525]
const PIER_W := 1.475                # halbe Pfeilerbreite
const ENDS := [5.5, 45.3]            # Stirnflächen der Widerlager
const CROWN := 25.40                 # Scheitel der Laibung
const RISE := 2.2
const RING := 0.9
const BED := 20.6                    # Gründung unter der Sohle (21,9)
const STEP := 0.12                   # Gesimsplatte über dem Pflaster
const BAND := 0.42                   # Gesims von der Oberkante bis zur Wand


static func pt(s: float, q: float, y: float) -> Vector3:
	return Vector3(A.x + D.x * s + N.x * q, y, A.y + D.y * s + N.y * q)


static func deck(s: float) -> float:
	## Pflaster, in der Mitte 32 cm höher als an den Enden (Blick über die Brücke, Deutsche Fotothek 17.6.2.40-040761)
	return 26.44 + 0.32 * maxf(1.0 - pow((s - MID) / 24.0, 2.0), 0.0)


static func prepare(city: Dictionary, key: String) -> void:
	## Platte und Geländer der Kartendaten entfernen. Zwei Zäune der Karte liefen am Flussbett unter der Brücke entlang
	if key != TILE:
		return
	city["bridge_meshes"] = (city.get("bridge_meshes", []) as Array).filter(func(m: Dictionary) -> bool: return String(m.get("id", "")) != LOD2)
	city["bridge_rails"] = (city.get("bridge_rails", []) as Array).filter(func(r: Array) -> bool:
		return not _on(Vector2((float(r[0]) + float(r[2])) * 0.5, (float(r[1]) + float(r[3])) * 0.5)))
	# Aus der Platte hatte der Kartenbau einen eigenen Flachbogen gerechnet, er stand schräg unter dem östlichen Bogen
	var arch: Dictionary = city.get("bridge_arches", {})
	var keep: Array = []
	var nrm: Array = []
	var tris: Array = arch.get("tris", [])
	var nn: Array = arch.get("n", [])
	var per := nn.size() / maxi(tris.size() / 9, 1)
	for i in tris.size() / 9:
		var o := i * 9
		if not _on(Vector2(float(tris[o]) + float(tris[o + 3]) + float(tris[o + 6]), float(tris[o + 2]) + float(tris[o + 5]) + float(tris[o + 8])) / 3.0):
			keep.append_array(tris.slice(o, o + 9))
			nrm.append_array(nn.slice(i * per, i * per + per))
	if not arch.is_empty():
		arch["tris"] = keep
		arch["n"] = nrm
	var out: Array = []
	for b: Dictionary in city.get("barriers", []):
		if String(b["kind"]) != "fence":
			out.append(b)
			continue
		var part: Array = []
		for p: Array in b["pts"]:
			if not part.is_empty() and _on((Vector2(p[0], p[1]) + Vector2(part[-1][0], part[-1][1])) * 0.5):
				if part.size() > 1:
					out.append(_with(b, part))
				part = []
			part.append(p)
		if part.size() == (b["pts"] as Array).size():
			out.append(b)
		elif part.size() > 1:
			out.append(_with(b, part))
	city["barriers"] = out


static func _on(p: Vector2) -> bool:
	return (p - A).dot(D) > 0.0 and (p - A).dot(D) < LEN and absf((p - A).dot(N)) < 4.5


static func _with(b: Dictionary, pts: Array) -> Dictionary:
	var c := b.duplicate()
	c["pts"] = pts
	return c


static func _wall(pens: Dictionary, a: Vector3, b: Vector3, top_a: float, top_b: float, out: Vector3, faces: PackedVector3Array) -> void:
	## senkrechte Quaderfläche zwischen a und b (Unterkante) bis zu den angegebenen Oberkanten
	var pn := BridgePen.at(pens, a)
	var t := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
	pn.base_y = Weir.POOL
	pn.top_y = maxf(top_a, top_b) + BAND
	pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 1.0)
	var c := Vector3(b.x, top_b, b.z)
	var d := Vector3(a.x, top_a, a.z)
	var u := BridgeMasonry._run_u(a, t)
	var l := a.distance_to(Vector3(b.x, a.y, b.z))
	pn.quad(a, b, c, d, out, t, Vector2(u, a.y), Vector2(u + l, b.y), Vector2(u + l, c.y), Vector2(u, d.y))
	faces.append_array([a, b, c, a, c, d])


static func _slab(pens: Dictionary, s0: float, s1: float, q0: float, q1: float, y0: float, y1: float) -> void:
	## Platte oder Werkstein als Quader
	var c := pt((s0 + s1) * 0.5, (q0 + q1) * 0.5, (y0 + y1) * 0.5)
	var pn := BridgePen.at(pens, c)
	pn.base_y = Weir.POOL
	pn.top_y = y1 + 0.3
	pn.set_part(BridgeMasonry.K_SLAB, 1.0, 0.0, 1.0)
	pn.box(c, Vector3(D.x, 0, D.y) * (s1 - s0) * 0.5, Vector3.UP * (y1 - y0) * 0.5, Vector3(N.x, 0, N.y) * (q1 - q0) * 0.5)


static func build(parent: Node3D, terrain: Terrain) -> void:
	var half := terrain.world_size * 0.5
	var m := pt(MID, 0, 0)
	if absf(m.x - terrain.center.x) > half or absf(m.z - terrain.center.y) > half:
		return
	var td := Vector3(D.x, 0, D.y)
	var tn := Vector3(N.x, 0, N.y)
	var pens := {}
	var faces := PackedVector3Array()
	var under := func(s: float) -> float: return deck(s) + STEP - BAND
	# --- Bögen ---
	var bays := [[ENDS[0], PIERS[0] - PIER_W], [PIERS[0] + PIER_W, PIERS[1] - PIER_W], [PIERS[1] + PIER_W, ENDS[1]]]
	for bay: Array in bays:
		var span: float = bay[1] - bay[0]
		var R := (span * span * 0.25 + RISE * RISE) / (2.0 * RISE)
		var phi := asin(span * 0.5 / R)
		var strips: Array = []
		var n := 24
		for k in n:
			var st := {}
			for e in 2:
				var a := lerpf(-phi, phi, float(k + e) / n)
				var s: float = (bay[0] + bay[1]) * 0.5 + R * sin(a)
				var y := CROWN - R * (1.0 - cos(a))
				st["r%d" % e] = pt(s, -HALF, y)
				st["l%d" % e] = pt(s, HALF, y)
				st["t%d" % e] = pt(s, -HALF, under.call(s))
			st["wp"] = [st["r0"], st["r1"], st["t1"], st["t0"]]
			st["ring"] = [st["r0"], Vector3.ZERO, Vector3(0, RING, 0), st["r0"]]
			strips.append(st)
		BridgeMasonry._arch(strips, [[Vector3(m.x, Weir.POOL, m.z), true]], pens, true)
	# --- Wände über den Pfeilern und an den Widerlagern, Pfeiler- und Widerlagerflanken ---
	var spring := CROWN - RISE
	for q: float in [-HALF, HALF]:
		for seg: Array in [[-0.6, ENDS[0]], [PIERS[0] - PIER_W, PIERS[0] + PIER_W], [PIERS[1] - PIER_W, PIERS[1] + PIER_W], [ENDS[1], LEN + 0.6]]:
			_wall(pens, pt(seg[0], q, BED), pt(seg[1], q, BED), under.call(seg[0]) + 0.1, under.call(seg[1]) + 0.1, tn * signf(q), faces)
	for bay: Array in bays:
		for e in 2:
			_wall(pens, pt(bay[e], -HALF, BED), pt(bay[e], HALF, BED), spring + 0.02, spring + 0.02, td * (1.0 if e == 0 else -1.0), faces)
	for p: float in PIERS:
		var s0 := p - PIER_W
		var s1 := p + PIER_W
		var top: float = under.call(p) - 0.03
		# Unterstrom: rechteckige Vorlage bis unter das Gesims, am Fuß ein Sockel
		for g: Array in [[0.60, 0.0, BED, top - 0.10], [0.75, 0.12, BED, Weir.POOL + 0.28]]:
			var f := -HALF - float(g[0])
			var w := float(g[1])
			_wall(pens, pt(s0 - w, f, g[2]), pt(s1 + w, f, g[2]), g[3], g[3], -tn, faces)
			_wall(pens, pt(s0 - w, f, g[2]), pt(s0 - w, -HALF + 0.02, g[2]), g[3], g[3], -td, faces)
			_wall(pens, pt(s1 + w, f, g[2]), pt(s1 + w, -HALF + 0.02, g[2]), g[3], g[3], td, faces)
		_slab(pens, s0 - 0.05, s1 + 0.05, -HALF - 0.66, -HALF + 0.02, top - 0.12, top)
		_slab(pens, s0 - 0.12, s1 + 0.12, -HALF - 0.75, -HALF - 0.55, Weir.POOL + 0.18, Weir.POOL + 0.28)
		# kurze Kragsteine beiderseits der Vorlage
		_slab(pens, s0 - 0.62, s0 + 0.02, -HALF - 0.34, -HALF + 0.05, top - 0.72, top - 0.42)
		_slab(pens, s1 - 0.02, s1 + 0.62, -HALF - 0.34, -HALF + 0.05, top - 0.72, top - 0.42)
		# Oberstrom: dreieckiger Vorkopf mit geneigten Deckplatten
		var tip := HALF + 1.45
		var ye := top - 0.75
		_wall(pens, pt(s0, HALF, BED), pt(p, tip, BED), ye, ye, (tn * PIER_W - td * 1.45).normalized(), faces)
		_wall(pens, pt(p, tip, BED), pt(s1, HALF, BED), ye, ye, (tn * PIER_W + td * 1.45).normalized(), faces)
		var pn := BridgePen.at(pens, pt(p, HALF, ye))
		pn.set_part(BridgeMasonry.K_SLAB, 1.0, 0.0, 1.0)
		pn.top_y = top + 0.4
		pn.base_y = Weir.POOL
		var peak := pt(p, HALF - 0.02, top - 0.12)
		for e: float in [-1.0, 1.0]:
			var foot := pt(p + e * (PIER_W + 0.10), HALF - 0.02, ye + 0.06)
			var nose := pt(p, tip + 0.12, ye + 0.06)
			var nn := (foot - peak).cross(nose - peak).normalized()
			nn = -nn if nn.y < 0.0 else nn
			var t := (nose - foot).normalized()
			var l := foot.distance_to(nose)
			pn.tri(foot, nose, peak, nn, t, Vector2(0, 0), Vector2(l, 0), Vector2((peak - foot).dot(t), 0.9))
			var dn := Vector3(0, -0.12, 0)
			var o := Vector3(nn.x, 0, nn.z).normalized()
			pn.quad(foot + dn, nose + dn, nose, foot, o, t, Vector2(0, 0), Vector2(l, 0), Vector2(l, 0.12), Vector2(0, 0.12))
			faces.append_array([foot, nose, peak])
	# --- Gesims und Pflaster ---
	var steps := 32
	for q: float in [-1.0, 1.0]:
		var line := PackedVector3Array()
		var rail := PackedVector3Array()
		for k in steps + 1:
			var s := lerpf(-0.4, LEN + 0.2, float(k) / steps)
			line.append(pt(s, q * HALF, deck(s) + STEP))
			rail.append(pt(s, q * 2.72, deck(s) + STEP - 0.235))
		var side := BridgePen.miter(line, 1.0)
		if side[0].dot(tn * q) < 0.0:
			side = BridgePen.miter(line, -1.0)
		var prof := PackedVector2Array([Vector2(0.0, -BAND), Vector2(0.07, -BAND), Vector2(0.07, -0.12), Vector2(0.17, -0.12), Vector2(0.17, -0.015), Vector2(0.15, 0.0),
			Vector2(CURB - HALF, 0.0), Vector2(CURB - HALF, -0.2)])
		for k in steps:
			var pn := BridgePen.at(pens, line[k])
			pn.top_y = line[k].y
			pn.base_y = Weir.POOL
			pn.set_part(BridgeMasonry.K_SLAB, 1.0, 0.0, 0.0)
			pn.sweep(PackedVector3Array([line[k], line[k + 1]]), PackedVector3Array([side[k], side[k + 1]]), prof, false, line[0].distance_to(line[k]), 0.0)
			var g := [line[k] + side[k] * 0.15, line[k + 1] + side[k + 1] * 0.15, line[k + 1] + side[k + 1] * (CURB - HALF), line[k] + side[k] * (CURB - HALF)]
			var dn := Vector3(0, -STEP, 0)
			faces.append_array([g[0], g[1], g[2], g[0], g[2], g[3], g[3], g[2], g[2] + dn, g[3], g[2] + dn, g[3] + dn])
		for e: Array in [[-0.4, -0.42], [LEN + 0.2, LEN + 0.22]]:
			_slab(pens, minf(e[0], e[1]), maxf(e[0], e[1]), q * CURB, q * (HALF + 0.17), deck(e[0]) + STEP - BAND, deck(e[0]) + STEP - 0.001)
		var segs: Array = []
		for k in range(1, steps - 1):
			segs.append([rail[k].x, rail[k].z, rail[k + 1].x, rail[k + 1].z, rail[k].y, "steel", "#33383b", 1.08, rail[k + 1].y])
		BridgeParts.railings(parent, segs, faces)
	BridgePen.flush(pens, parent, BridgeMasonry.material(), 1800.0)
	var v := PackedVector3Array()
	var nr := PackedVector3Array()
	var uv := PackedVector2Array()
	# Vor und hinter der Brücke taucht das Pflaster in den Weg ein
	var rows: Array = [[-1.6, 26.34]]
	for k in steps + 1:
		var s := lerpf(-0.4, LEN + 0.2, float(k) / steps)
		rows.append([s, deck(s)])
	rows.append([LEN + 1.2, 26.0])
	for k in rows.size() - 1:
		var a := pt(rows[k][0], -CURB, rows[k][1])
		var b := pt(rows[k + 1][0], -CURB, rows[k + 1][1])
		var c := pt(rows[k + 1][0], CURB, rows[k + 1][1])
		var d := pt(rows[k][0], CURB, rows[k][1])
		var nn := (b - a).cross(d - a).normalized()
		var order := [a, b, c, a, c, d]
		if nn.y > 0.0:                                     # Vorderseite im Uhrzeigersinn
			order = [a, c, b, a, d, c]
		nn = -nn if nn.y < 0.0 else nn
		for p: Vector3 in order:
			v.append(p)
			nr.append(nn)
			uv.append(Vector2(p.x, p.z) * 0.25)
		faces.append_array([a, b, c, a, c, d])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nr
	arr[Mesh.ARRAY_TEX_UV] = uv
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	Ladetakt.netz(arr)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = load("res://assets/materials/bridge_paving_setts.tres")
	mi.visibility_range_end = 1800.0
	parent.add_child(mi)
	var body := StaticBody3D.new()
	body.set_meta("kind", "lod2:" + LOD2)                 # wie das Deck, das es ersetzt
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	cs.shape = sh
	body.add_child(cs)
	parent.add_child(body)
