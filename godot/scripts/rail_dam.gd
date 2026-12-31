class_name RailDam
extends RefCounted
## Bahndamm des Rangierbahnhofs Friedrichstadt mit den beiden Durchlässen für Weißeritz und Flügelweg.
##
## Die Karte führt das Gleis auf dem Damm ohne Brücke über beide Öffnungen. Der Kartenbau senkte es deshalb bis auf den
## Wasserspiegel ab und schnitt einen 560 m langen Graben in den Damm; unter der Bahnbrücke daneben hingen Schienen und Schwellen
## frei über dem Fluss. tools/bahndamm.py rechnet den Dammkörper aus den unversehrten Querschnitten zurück, hier wird er beim Laden
## eingesetzt: Schienenhöhe, Gelände, zwei Gewölbe mit Portalen und die Oberfläche darüber.
## Lage und Länge der Überdeckung stammen aus der Karte (Wasserfläche und Straße sind dort unterbrochen), lichte Weite aus den
## Stützmauern und dem Luftbild 2024. Bogenform und Steinbild der Portale sind angenommen.

const NET := "res://scripts/net_fix.gd"
const FILE := "res://assets/bruecken/bahndamm.json"
const KEYS := ["406_5656", "408_5656"]
const TRACKS := [1085552201, 1085552199, 1085564461, 1085564462, 1087477917, 1087477918, 125009196, 125009192]
## Durchlässe: Portalmitte Nord und Süd, halbe lichte Weite, Kämpferhöhe, Stich, Sohle an beiden Portalen, Wasser. Muss zu
## LOECHER in tools/bahndamm.py passen
const VAULTS := [
	[Vector2(-2925.5, -1021.0), Vector2(-2929.2, -975.5), 8.3, 0.2, 4.6, -4.6, -4.6, true],
	[Vector2(-2855.1, -977.4), Vector2(-2866.5, -935.3), 7.8, 0.4, 5.4, -3.9, -1.9, false]]
const ALONG := Vector2(0.895, 0.446)       # Portale laufen gleich mit den Gleisen
const ABUT := 2.2                          # Dicke der Widerlager
## Straßenbrücke der Gleise nördlich des Damms über den Flügelweg: Die Pfeilerfüße der Kartendaten enden auf der Höhe der
## Böschungsmitte und hingen an der Straßenseite bis zu 5,6 m in der Luft. [x0, z0, x1, z1], Unterkanten, neue Unterkante
const FEET := [Rect2(-2861.5, -1006.0, 21.5, 21.5), [-0.85, 1.10, 1.94], -4.6]

static var _data := {}


static func here(key: String) -> bool:
	return key in KEYS


static func _load() -> Dictionary:
	if _data.is_empty():
		var js = JSON.parse_string(FileAccess.get_file_as_string(FILE))
		if js is Dictionary:
			_data = js
	return _data


static func crown(x: float) -> float:
	var t: Array = _load().get("krone", [])
	for i in t.size() - 1:
		if x <= float(t[i + 1][0]):
			return lerpf(t[i][1], t[i + 1][1], clampf(inverse_lerp(float(t[i][0]), float(t[i + 1][0]), x), 0.0, 1.0))
	return float(t[-1][1])


static func _frame(v: Array) -> Array:
	## [Mitte, Richtung nach Norden, Querrichtung, Länge]
	var n: Vector2 = v[0]
	var s: Vector2 = v[1]
	var r := (n - s).normalized()
	return [(n + s) * 0.5, r, Vector2(-r.y, r.x), n.distance_to(s)]


static func inside(p: Vector2, i: int, side := 0.0, out := 0.0) -> bool:
	## im Durchlass i, seitlich um side und vor den Portalen um out erweitert
	var v: Array = VAULTS[i]
	var f := _frame(v)
	if absf((p - (f[0] as Vector2)).dot(f[2])) > float(v[2]) + side:
		return false
	var q := Vector2(-ALONG.y, ALONG.x)
	return (p - (v[0] as Vector2)).dot(q) > -out and (p - (v[1] as Vector2)).dot(q) < out


static func prepare(city: Dictionary, key: String) -> void:
	## vor dem Bau der Kachel: Gleise auf die Dammkrone, Mauern und Bäume aus den Durchlässen, fehlendes Straßenstück
	if not here(key) or _load().is_empty():
		return
	for r: Dictionary in city.get("rails", []):
		if int(r["id"]) in TRACKS:
			for p: Array in r["pts"]:
				if float(p[0]) < -2655.0:
					p[2] = maxf(float(p[2]), crown(float(p[0])))
	if key != "408_5656":
		return
	_feet((city.get("bridge_arches", {}) as Dictionary).get("tris", []))
	var bars: Array = city.get("barriers", [])
	for i in bars.size():
		_cut_wall(bars, i)
	city["trees"] = (city.get("trees", []) as Array).filter(func(t: Array) -> bool:
		var p := Vector2(t[0], t[1])
		return not (inside(p, 0, ABUT, 6.0) or inside(p, 1, ABUT, 12.0)))
	for r: Dictionary in city.get("roads", []):
		if int(r["id"]) == 760037829:
			var gap := r.duplicate(true)
			gap["id"] = 760037828
			gap["pts"] = [[-2866.47, -935.26, -0.99], [-2863.6, -945.8, -1.52], [-2860.8, -956.3, -2.04], [-2857.9, -966.9, -2.57], [-2855.1, -977.38, -3.09]]
			(city["roads"] as Array).append(gap)
			# auch im Fahrgraphen, sonst enden dort Autos und Buslinien (net_fix.gd gehört zum Verkehr und fehlt in älteren Ständen)
			if ResourceLoader.exists(NET) and city.has("graph"):
				load(NET).join(city["graph"], gap)
			break


static func _feet(tris: Array) -> void:
	## Unterkanten senkrechter Pfeilerflächen bis unter die Straße ziehen, Bögen und Kreisringe bleiben
	var box: Rect2 = FEET[0]
	for i in range(0, tris.size() - 8, 9):
		var p: Array[Vector3] = []
		for e in 3:
			p.append(Vector3(tris[i + e * 3], tris[i + e * 3 + 1], tris[i + e * 3 + 2]))
		var m := (p[0] + p[1] + p[2]) / 3.0
		if not box.has_point(Vector2(m.x, m.z)):
			continue
		var n := (p[1] - p[0]).cross(p[2] - p[0]).normalized()
		if absf(n.y) > 0.05:
			continue
		var lo := minf(p[0].y, minf(p[1].y, p[2].y))
		for y: float in FEET[1]:
			if absf(lo - y) < 0.03:
				for e in 3:
					if absf(p[e].y - lo) < 0.03:
						tris[i + e * 3 + 1] = FEET[2]


static func _cut_wall(bars: Array, i: int) -> void:
	## Stützmauern der Karte laufen durch den Damm, dort stehen jetzt die Widerlager
	var b: Dictionary = bars[i]
	if String(b["kind"]) != "retaining_wall":
		return
	var run: Array = []
	var parts: Array = []
	var pts: Array = b["pts"]
	var k := -1
	for j in pts.size() - 1:
		for m in 21:
			var x := Vector2(pts[j][0], pts[j][1]).lerp(Vector2(pts[j + 1][0], pts[j + 1][1]), m / 20.0)
			for e in VAULTS.size():
				if inside(x, e, 3.0, 0.6):
					k = e
	if k < 0:
		return
	for j in pts.size() - 1:
		var p := Vector2(pts[j][0], pts[j][1])
		var q := Vector2(pts[j + 1][0], pts[j + 1][1])
		var n := maxi(ceili(p.distance_to(q) / 1.0), 1)
		for m in n + (1 if j == pts.size() - 2 else 0):
			var x := p.lerp(q, float(m) / n)
			if inside(x, k, 3.0, 0.6):
				if run.size() > 1:
					parts.append(run)
				run = []
			elif m == 0 or m == n or run.is_empty() or inside(p.lerp(q, float(m + 1) / n), k, 3.0, 0.6):
				run.append([x.x, x.y])
	if run.size() > 1:
		parts.append(run)
	for j in parts.size():
		if j == 0:
			b["pts"] = parts[0]
		else:
			var c := b.duplicate()
			c["pts"] = parts[j]
			bars.append(c)


static func fill(t: Terrain, col: PackedFloat32Array) -> void:
	## Dammkörper in Höhenkarte und Kollision, Fahrbahn im Durchlass in die Bodenmaske. Aufgerufen aus Terrain._level_steps
	var key := t.data_dir.trim_suffix("/").get_file()
	BridgeGround.paint(t)                                # Böschungen an der Nossener Brücke
	BridgeEnds.level(t, col)                             # Deckenden der Stadtbrücken
	Brook.dig(t, col)                                    # Rinne der Bäche
	if not here(key) or _load().is_empty():
		return
	var w := t.grid_w
	var ox := int(t.center.x - t.world_size * 0.5)
	var oz := int(t.center.y - t.world_size * 0.5)
	var has_col := col.size() == (w + 1) * (w + 1)
	var rows: Array = _data["gelaende"]
	for r: Array in rows:
		var z := int(r[0]) - oz
		if z < 0 or z >= w:
			continue
		var x0 := int(r[1]) - ox
		var ys: Array = r[2]
		for i in ys.size():
			if x0 + i >= 0 and x0 + i < w:
				t.heights[z * w + x0 + i] = float(ys[i]) * 0.01
	if has_col:
		# Kollision auf den Zellecken: Mittel der vier Zellen, wie das gezeichnete Netz
		for r: Array in rows:
			var z := int(r[0]) - oz
			if z < 0 or z >= w:
				continue
			var x0 := int(r[1]) - ox
			for i in (r[2] as Array).size() + 1:
				var x := x0 + i
				if x < 0 or x > w:
					continue
				var l := maxi(x - 1, 0)
				var h := mini(x, w - 1)
				for e in 2:
					var a := maxi(z + e - 1, 0) * w
					var b := mini(z + e, w - 1) * w
					col[(z + e) * (w + 1) + x] = (t.heights[a + l] + t.heights[a + h] + t.heights[b + l] + t.heights[b + h]) * 0.25
	if key == "408_5656":
		_paint(t)


static func _paint(t: Terrain) -> void:
	## Fahrbahn und Gehwege des Flügelwegs unter dem Damm: In der Bodenmaske fehlt das Stück wie in der Straßenkarte
	_bare(t)
	var m := t._s0
	if m == null:
		return
	var v: Array = VAULTS[1]
	var f := _frame(v)
	var k := m.get_width() / t.world_size
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	var c: Vector2 = f[0]
	var a := Vector2i((c - Vector2(20, 32) - o) * k)
	var b := Vector2i((c + Vector2(20, 32) - o) * k)
	for z in range(a.y, b.y):
		for x in range(a.x, b.x):
			var p := (Vector2(x, z) + Vector2(0.5, 0.5)) / k + o
			if not inside(p, 1, 0.3, 2.5):
				continue
			var q := absf((p - c).dot(f[2]))
			var old := m.get_pixel(x, z)
			if old.r + old.g > 0.5 and not inside(p, 1, 0.3, 0.0):
				continue
			m.set_pixel(x, z, Color(1, 0, 0, 0) if q < 4.0 else Color(0, 1, 0, 0))
	if m.has_mipmaps():
		m.generate_mipmaps()


static func _bare(t: Terrain) -> void:
	## Das Bewuchsbild kennt nur die Dammoberfläche: In den Durchlässen wuchsen Sträucher auf Fahrbahn und Flusssohle
	if t.cover == null:
		return
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	var px := t.world_size / t.cover.get_width()
	for i in VAULTS.size():
		var c: Vector2 = _frame(VAULTS[i])[0]
		for z in range(int((c.y - 34.0 - o.y) / px), int((c.y + 34.0 - o.y) / px) + 1):
			for x in range(int((c.x - 24.0 - o.x) / px), int((c.x + 24.0 - o.x) / px) + 1):
				if inside((Vector2(x, z) + Vector2(0.5, 0.5)) * px + o, i, 1.5, 3.0) and x >= 0 and z >= 0 and x < t.cover.get_width() and z < t.cover.get_height():
					t.cover.set_pixel(x, z, Color(0, 0, 0))


static func build(parent: Node3D, terrain: Terrain) -> void:
	BridgeGround.build(parent, terrain)
	Brook.build(parent, terrain)
	if terrain.data_dir.trim_suffix("/").get_file() != "408_5656" or _load().is_empty():
		return
	var pens := {}
	var faces := PackedVector3Array()
	for i in VAULTS.size():
		_vault(pens, VAULTS[i], terrain, faces)
		if not VAULTS[i][7]:
			_lamps(parent, VAULTS[i])
	BridgePen.flush(pens, parent, BridgeMasonry.material(true), 1500.0)
	for d: Array in _data["decken"]:
		_cover(parent, d, faces)
	var body := StaticBody3D.new()
	body.set_meta("kind", "rail")                        # wie Mauern und Brüstungen der Brücken
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	cs.shape = sh
	body.add_child(cs)
	parent.add_child(body)


static func _vault(pens: Dictionary, v: Array, terrain: Terrain, faces: PackedVector3Array) -> void:
	var f := _frame(v)
	var q2: Vector2 = f[2]
	var q := Vector3(q2.x, 0, q2.y)
	var al := Vector3(ALONG.x, 0, ALONG.y)
	if al.dot(q) < 0.0:
		al = -al
	var skew := al.dot(q)                                # die Portale schneiden die Achse schräg
	var up := Vector3.UP
	var hw: float = v[2]
	var ys: float = v[3]
	var rise: float = v[4]
	var wet := 1.0 if v[7] else 0.0
	var rc := (hw * hw + rise * rise) / (2.0 * rise)
	var phi := asin(clampf(hw / rc, -1.0, 1.0))
	if rise > hw:
		phi = PI - phi
	var n := 26
	# Portale: 0 = Nord, 1 = Süd
	var mid: Array[Vector3] = []
	var outw: Array[Vector3] = []
	var top: Array[float] = []
	for e in 2:
		var p: Vector2 = v[e]
		mid.append(Vector3(p.x, 0, p.y))
		var o := Vector3(ALONG.y, 0, -ALONG.x) * (1.0 if e == 0 else -1.0)
		outw.append(o)
		# Krone der Portalwand: hält die Böschung dahinter, an beiden Enden gemessen
		var h := -INF
		for sd: float in [-1.0, 1.0]:
			var c := mid[e] + al * (hw + ABUT + 1.6) / skew * sd - o * 1.0
			h = maxf(h, terrain.ground_at(c.x, c.z))
		top.append(maxf(h + 0.35, ys + rise + 1.35))
	# Gewölbe aus dem Baukasten der Steinbrücken: Laibung, Stirnring, Zwickel, Schlussstein
	var strips: Array = []
	var ring := 0.80
	for k in n:
		var r: Array = []
		for j in 2:
			var a := -phi + 2.0 * phi * float(k + j) / n
			var w := rc * sin(a)
			var y := ys + rise - rc + rc * cos(a)
			r.append(mid[1] + al * (w / skew) + up * y)       # Süd = r, Nord = l
			r.append(mid[0] + al * (w / skew) + up * y)
		strips.append({"r0": r[0], "l0": r[1], "r1": r[2], "l1": r[3], "wp": [Vector3.ZERO, Vector3.ZERO, up * minf(top[0], top[1]), up * minf(top[0], top[1])],
			"ring": [Vector3.ZERO, Vector3.ZERO, up * ring, Vector3.ZERO]})
		_face(faces, r[0], r[1], r[3], r[2])
	var base := (mid[0] + mid[1]) * 0.5 + up * minf(v[5], v[6])
	BridgeMasonry._arch(strips, [[base, v[7]]], pens)
	for sd: float in [-1.0, 1.0]:
		# Widerlagerwände im Durchlass
		var a := mid[1] + al * (hw / skew) * sd
		var b := mid[0] + al * (hw / skew) * sd
		var L := a.distance_to(b)
		var t := (b - a) / L
		var nw := maxi(roundi(L / 6.0), 1)
		for k in nw:
			var p := a.lerp(b, float(k) / nw)
			var e := a.lerp(b, float(k + 1) / nw)
			var pn := BridgePen.at(pens, p)
			pn.top_y = ys + 1.0
			pn.base_y = -2.31 if v[7] else lerpf(v[6], v[5], float(k) / nw) + 0.8
			pn.set_part(BridgeMasonry.K_WALL, BridgeMasonry._barrel_ao(minf(k, nw - 1 - k) * 6.0 + 1.0, hw * 2.0), 0.0, wet)
			var y0 := minf(v[5], v[6])
			_wall(pn, p, e, y0, ys + 0.02, -q * sd, t)
		_face(faces, a + up * minf(v[5], v[6]), b + up * minf(v[5], v[6]), b + up * ys, a + up * ys)
	for e in 2:
		_portal(pens, v, e, mid[e], al, outw[e], skew, top[e], minf(top[0], top[1]), terrain, faces)


static func _lamps(parent: Node3D, v: Array) -> void:
	## Wandleuchten in der Straßenunterführung, am Gewölbefuß beiderseits. Sie brennen auch am Tag: Der Vorrat der Straßenlaternen
	## (street_lights.gd) leuchtet nur nachts, und auf 43 m Länge kommt durch die Portale zu wenig Licht herein. Muster wie tunnels.gd
	var q2: Vector2 = _frame(v)[2]
	var al := Vector3(ALONG.x, 0, ALONG.y)
	var skew := absf(al.dot(Vector3(q2.x, 0, q2.y)))
	var hw: float = v[2]
	var rise: float = v[4]
	var rc := (hw * hw + rise * rise) / (2.0 * rise)
	var y := 1.3                                         # über dem Kämpfer
	var w := sqrt(rc * rc - pow(y - rise + rc, 2.0))
	var body := SurfaceTool.new()
	var lens := SurfaceTool.new()
	body.begin(Mesh.PRIMITIVE_TRIANGLES)
	lens.begin(Mesh.PRIMITIVE_TRIANGLES)
	var box := BoxMesh.new()
	box.size = Vector3(0.62, 0.20, 0.09)
	var glass := BoxMesh.new()
	glass.size = Vector3(0.54, 0.13, 0.05)
	for k in 4:
		var c2 := (v[1] as Vector2).lerp(v[0], (k + 0.5) / 4.0)
		for sd: float in [-1.0, 1.0]:
			var p := Vector3(c2.x, float(v[3]) + y, c2.y) + al * (w / skew) * sd
			var axis := Vector3(c2.x, float(v[3]) + rise - rc, c2.y)          # Kreismitte des Gewölbes
			var n := axis - p
			n -= al.cross(Vector3.UP) * n.dot(al.cross(Vector3.UP))
			n = n.normalized()
			var u := n.cross(Vector3.UP).normalized()
			var b := Basis(u, n.cross(u), n)
			body.append_from(box, 0, Transform3D(b, p + n * 0.045))
			lens.append_from(glass, 0, Transform3D(b, p + n * 0.10))
			var l := OmniLight3D.new()
			l.position = p + n * 0.45
			l.omni_range = 14.0
			l.light_energy = 1.7
			l.light_color = Color(1.0, 0.93, 0.82)
			l.distance_fade_enabled = true
			l.distance_fade_begin = 75.0
			l.distance_fade_length = 20.0
			parent.add_child(l)
	for e: Array in [[body, "gehaeuse"], [lens, "glas"]]:
		var key: String = "bahndamm|leuchte_" + String(e[1])
		var m := TexLib.get_shared(key)
		if m == null:
			var sm := StandardMaterial3D.new()
			sm.albedo_color = Color(0.36, 0.37, 0.37)
			sm.roughness = 0.6
			if e[1] == "glas":
				sm.albedo_color = Color(0.85, 0.83, 0.78)
				sm.emission_enabled = true
				sm.emission = Color(1.0, 0.93, 0.82)
				sm.emission_energy_multiplier = 3.0
			m = TexLib.shared_material(key, sm)
		var mi := MeshInstance3D.new()
		mi.mesh = (e[0] as SurfaceTool).commit()
		mi.material_override = m
		mi.visibility_range_end = 220.0
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(mi)


static func _portal(pens: Dictionary, v: Array, e: int, mid: Vector3, al: Vector3, o: Vector3, skew: float, top: float, arch_top: float, terrain: Terrain, faces: PackedVector3Array) -> void:
	## Portalwand neben und über dem Bogen, Abdeckung mit Überstand, Flügelmauern entlang der Öffnung
	var up := Vector3.UP
	var hw: float = v[2]
	var wet := 1.0 if v[7] else 0.0
	var half := hw / skew
	var full := (hw + ABUT + 2.6) / skew
	var y0: float = v[5 + e]
	var pn := BridgePen.at(pens, mid)
	pn.top_y = top
	pn.base_y = -2.31 if v[7] else y0 + 0.8
	pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, wet)
	for sd: float in [-1.0, 1.0]:
		_wall(pn, mid + al * half * sd, mid + al * full * sd, y0, top, o, al)
	if top > arch_top + 0.13:
		_wall(pn, mid - al * half, mid + al * half, arch_top + 0.12, top, o, al)
	_face(faces, mid - al * full + up * (float(v[3]) + float(v[4])), mid + al * full + up * (float(v[3]) + float(v[4])), mid + al * full + up * top, mid - al * full + up * top)
	for sd: float in [-1.0, 1.0]:
		_face(faces, mid + al * half * sd + up * y0, mid + al * full * sd + up * y0, mid + al * full * sd + up * top, mid + al * half * sd + up * top)
	# Gesims und Abdeckplatten
	pn.set_part(BridgeMasonry.K_SLAB, 1.0)
	pn.box(mid + up * (top - 0.42) + o * 0.02, al * full, up * 0.10, o * 0.16, true)
	pn.box(mid + up * (top + 0.10) - o * 0.17, al * (full + 0.08), up * 0.11, o * 0.33, true)
	# Rückseite über der Böschung
	pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 0.0)
	_wall(pn, mid - al * full - o * 0.42, mid + al * full - o * 0.42, top - 1.2, top, -o, al)
	# Flügelmauern: laufen vom Portal in Richtung der Öffnung nach außen und fallen mit der Böschung ab
	var f := _frame(v)
	var r := Vector3((f[1] as Vector2).x, 0, (f[1] as Vector2).y) * (1.0 if e == 0 else -1.0)
	for sd: float in [-1.0, 1.0]:
		var inn := -al * sd
		inn = (inn - r * inn.dot(r)).normalized()             # zur Öffnung hin
		var a := mid + al * half * sd - inn * 0.25
		var last := top - 0.25
		for k in 9:
			var p := a + r * (float(k) * 1.25)
			var s := a + r * (float(k + 1) * 1.25)
			var g := s - inn * 2.6
			var y1 := clampf(terrain.ground_at(g.x, g.z) + 0.30, y0 + 0.9, last)
			if last - y0 < 1.2:
				break
			var pw := BridgePen.at(pens, p)
			pw.top_y = last
			pw.base_y = pn.base_y
			pw.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, wet)
			_slope(pw, p, s, y0, last, y1, inn, r)
			_slope(pw, p - inn * 0.6, s - inn * 0.6, y0, last, y1, -inn, r)
			pw.set_part(BridgeMasonry.K_SLAB, 1.0)
			var c0 := p + up * last
			var c1 := s + up * y1
			var d := (c1 - c0) * 0.5
			var ny := d.normalized().cross(inn).normalized()
			if ny.y < 0.0:
				ny = -ny
			pw.box((c0 + c1) * 0.5 - inn * 0.3 + ny * 0.08, d, ny * 0.09, inn * 0.38, true)
			if k == 8 or y1 - y0 < 1.2:
				pw.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, wet)
				_wall(pw, s, s - inn * 0.6, y0, y1, r, inn)
			_face(faces, p + up * y0, s + up * y0, c1, c0)
			last = y1


static func _wall(pn: BridgePen, a: Vector3, b: Vector3, y0: float, y1: float, nrm: Vector3, t: Vector3) -> void:
	_slope(pn, a, b, y0, y1, y1, nrm, t)


static func _slope(pn: BridgePen, a: Vector3, b: Vector3, y0: float, ya: float, yb: float, nrm: Vector3, t: Vector3) -> void:
	## senkrechte Wand von y0 bis ya/yb. Fugen nach Lage und Höhe, damit benachbarte Stücke durchlaufen
	var up := Vector3.UP
	var ua := a.dot(t)
	var ub := b.dot(t)
	var p := Vector3(a.x, 0, a.z)
	var q := Vector3(b.x, 0, b.z)
	pn.quad(p + up * y0, q + up * y0, q + up * yb, p + up * ya, nrm, t, Vector2(ua, y0), Vector2(ub, y0), Vector2(ub, yb), Vector2(ua, ya))


static func _face(faces: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	for p: Vector3 in [a, b, c, a, c, d]:
		faces.append(p)


static func _cover(parent: Node3D, d: Array, faces: PackedVector3Array) -> void:
	## Dammoberfläche über dem Gewölbe: Das Geländenetz ist dort offen. Schotter auf der Krone, Wildwuchs auf den Böschungen
	var nl := int(d[0])
	var nw := int(d[1])
	var raw: Array = d[2]
	var P := PackedVector3Array()
	for i in range(0, raw.size(), 3):
		P.append(Vector3(float(raw[i]) * 0.01, float(raw[i + 1]) * 0.01, float(raw[i + 2]) * 0.01))
	var v: Array[PackedVector3Array] = [PackedVector3Array(), PackedVector3Array()]
	var nn: Array[PackedVector3Array] = [PackedVector3Array(), PackedVector3Array()]
	var N := PackedVector3Array()
	for j in nl:
		for i in nw:
			var a := P[mini(j + 1, nl - 1) * nw + i] - P[maxi(j - 1, 0) * nw + i]
			var b := P[j * nw + mini(i + 1, nw - 1)] - P[j * nw + maxi(i - 1, 0)]
			var m := a.cross(b).normalized()
			N.append(m if m.y > 0.0 else -m)
	var lift := Vector3(0, 0.04, 0)
	for j in nl - 1:
		for i in nw - 1:
			var q := [j * nw + i, j * nw + i + 1, (j + 1) * nw + i + 1, (j + 1) * nw + i]
			var k := 0 if (N[q[0]] + N[q[2]]).y > 1.93 else 1
			var ccw := (P[q[1]] - P[q[0]]).cross(P[q[2]] - P[q[0]]).y > 0.0
			for t: Array in [[0, 1, 2], [0, 2, 3]]:
				for e: int in ([t[0], t[2], t[1]] if ccw else t):
					v[k].append(P[q[e]] + lift)
					nn[k].append(N[q[e]])
					faces.append(P[q[e]])
	for k in 2:
		if v[k].is_empty():
			continue
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v[k]
		arr[Mesh.ARRAY_NORMAL] = nn[k]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		Ladetakt.netz(arr)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = _ground("gravel", Color(0.74, 0.70, 0.62)) if k == 0 else _ground("grass_wild", Color(0.80, 0.70, 0.80))
		parent.add_child(mi)
	_shrubs(parent, v[1])


static func _ground(tex: String, tint: Color) -> Material:
	## Farbton wie der Boden daneben: Dort kommt er aus dem Luftbild, die Textur allein war zu grau und zu grün
	var key := "bahndamm|" + tex
	var got := TexLib.get_shared(key)
	if got != null:
		return got
	var m := TexLib.tri_material(tex, 1.0).duplicate() as StandardMaterial3D
	m.albedo_color = tint
	return TexLib.shared_material(key, m)


static func _shrubs(parent: Node3D, v: PackedVector3Array) -> void:
	## Sträucher auf den Böschungen über den Portalen, wie auf dem Damm daneben. Fester Startwert, damit sie beim Wiederkommen gleich stehen
	if v.is_empty():
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 408
	var sets := {"strauch_a": [], "strauch_b": [], "strauch_c": []}
	var names := sets.keys()
	for i in range(0, v.size(), 3):
		var area := (v[i + 1] - v[i]).cross(v[i + 2] - v[i]).length() * 0.5
		if rng.randf() < area / 7.0:
			var a := rng.randf()
			var b := rng.randf() * (1.0 - a)
			var s := rng.randf_range(0.7, 1.25)
			var p := v[i] + (v[i + 1] - v[i]) * a + (v[i + 2] - v[i]) * b
			(sets[names[rng.randi() % 3]] as Array).append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), p - Vector3(0, 0.08, 0)))
	for m: String in names:
		if not (sets[m] as Array).is_empty():
			GroundCover.add_shrubs(parent, m, sets[m], 24.0, 260.0, true, true)
