class_name Brook
extends RefCounted
## Bäche, die in den Kartendaten nur als Linie stehen (Prießnitz, Kaitzbach, Lockwitzbach). tools/baeche.py hat die Linie in die
## Sohle des Geländemodells gerückt und Spiegel und Breite berechnet. Hier entstehen daraus die Rinne im Gelände, der
## Wasserstreifen, Steine im Bett, Stauden am Ufer und Mauerstirnen, wo der Bach in ein Rohr oder unter einen Damm läuft.

const DIR := "res://assets/bruecken/baeche/"
const DEEP := 0.42                         # so tief liegt die Sohle in der Mitte unter dem Spiegel
const CHUNK := 24                          # Stützpunkte je Wasserstück (rund 48 m)
const FAR := 250.0
const CELL := 28.0

## Aus ohne Umgebungsvariable MAP44_BAECHE, bis die Messung der Bildzeit bestanden ist (höchstens 0,3 ms mit Blick auf den Bach)
static var an := OS.has_environment("MAP44_BAECHE")
static var _data := {}
static var _lock := Mutex.new()            # Kacheln werden in mehreren Threads gebaut


class Run:
	var p := PackedVector3Array()          # Mitte des Spiegels
	var hw := PackedFloat32Array()
	var fall := PackedFloat32Array()
	var side := PackedVector2Array()       # quer zur Fließrichtung
	var a := 0
	var e := 0


static func runs(key: String) -> Array:
	if not an:
		return []
	_lock.lock()
	if not _data.has(key):
		_data[key] = _read(key)
	var out: Array = _data[key]
	_lock.unlock()
	return out


static func _read(key: String) -> Array:
	var out: Array[Run] = []
	if not FileAccess.file_exists(DIR + key + ".json"):
		return out
	var js = JSON.parse_string(FileAccess.get_file_as_string(DIR + key + ".json"))
	for d: Dictionary in js if js is Array else []:
		var r := Run.new()
		var v: Array = d["p"]
		for i in range(0, v.size(), 5):
			r.p.append(Vector3(v[i], v[i + 2], v[i + 1]) * 0.01)
			r.hw.append(float(v[i + 3]) * 0.01)
			r.fall.append(float(v[i + 4]) * 0.001)
		var n := r.p.size()
		for i in n:
			var t := r.p[mini(i + 1, n - 1)] - r.p[maxi(i - 1, 0)]
			r.side.append(Vector2(-t.z, t.x).normalized())
		r.a = int(d["a"])
		r.e = int(d["e"])
		if n > 2:
			out.append(r)
	return out


static func key_of(t: Terrain) -> String:
	return t.data_dir.trim_suffix("/").get_file()


# --- Gelände -----------------------------------------------------------------------------------------------------------

static func dig(t: Terrain, col: PackedFloat32Array) -> void:
	## Rinne in Höhenkarte und Kollision, Bewuchs aus dem Bett. Aufgerufen aus RailDam.fill (Terrain._level_steps)
	var list := runs(key_of(t))
	if list.is_empty():
		return
	var w := t.grid_w
	var ox := t.center.x - t.world_size * 0.5
	var oz := t.center.y - t.world_size * 0.5
	var low := {}                          # Rasterzelle -> neue Höhe
	var rim := {}                          # Zellen am Ufer -> Mindesthöhe, sonst hinge der Wasserrand auf flacher Sohle frei
	for r: Run in list:
		for i in r.p.size() - 1:
			var a := Vector2(r.p[i].x - ox, r.p[i].z - oz)
			var b := Vector2(r.p[i + 1].x - ox, r.p[i + 1].z - oz)
			var hw := maxf(r.hw[i], r.hw[i + 1])
			var box := Rect2(a, Vector2.ZERO).expand(b).grow(hw + 2.2)
			for z in range(maxi(floori(box.position.y), 0), mini(ceili(box.end.y), w)):
				for x in range(maxi(floori(box.position.x), 0), mini(ceili(box.end.x), w)):
					var q := Vector2(x + 0.5, z + 0.5)
					var c := Geometry2D.get_closest_point_to_segment(q, a, b)
					var d := q.distance_to(c)
					if d > hw + 2.1:
						continue
					var y := lerpf(r.p[i].y, r.p[i + 1].y, clampf(a.distance_to(c) / maxf(a.distance_to(b), 0.01), 0.0, 1.0))
					if d > hw + 0.45:
						rim[z * w + x] = minf(rim.get(z * w + x, INF), y + 0.05)
						continue
					var f := d / (hw + 0.45)
					# Schmale Bäche brauchen einen Kasten: Das gezeichnete Netz mittelt über vier Zellen und höbe die Mitte einer Mulde über das Wasser
					var h := y - DEEP * (1.0 - (f * f if hw > 1.1 else pow(f, 6.0)))
					var o := z * w + x
					low[o] = minf(low.get(o, INF), h)
	for o: int in rim:
		if not low.has(o) and t.heights[o] < rim[o] and t.heights[o] > float(rim[o]) - 1.3:
			low[o] = INF
			t.heights[o] = rim[o]
	for o: int in low:
		t.heights[o] = minf(t.heights[o], low[o])
	collide(t, col, low.keys())
	if t.cover != null:
		var k := t.cover.get_width() / t.world_size
		for o: int in low:
			t.cover.set_pixel(int((o % w + 0.5) * k), int((o / w + 0.5) * k), Color(0, 0, 0))
	t.set_meta("bach", t.heights.duplicate())          # Stand vor Terrain._level_walls, für again()


static func again(t: Terrain, col: PackedFloat32Array, city: Dictionary) -> void:
	## Aufgerufen nach Terrain._level_walls. Dessen _fill_wall_pits füllt neben Stützmauern jeden Graben unter 4 m Breite, damit dort keine
	## Autos hochkant stehen. Das trifft auch das Bachbett: An der Prießnitz lag der Boden danach über dem Wasser
	BridgeEnds.again(t, col)
	if not t.has_meta("bach"):
		return
	var vor: PackedFloat32Array = t.get_meta("bach")
	t.remove_meta("bach")
	var walls := {}                        # 8-m-Zellen mit Stützmauer
	for br: Dictionary in city.get("barriers", []):
		if String(br.get("kind", "")) in ["retaining_wall", "city_wall"]:
			var pts: Array = br["pts"]
			for i in pts.size() - 1:
				var a := Vector2(pts[i][0], pts[i][1])
				var b := Vector2(pts[i + 1][0], pts[i + 1][1])
				for j in int(a.distance_to(b) / 4.0) + 2:
					var q := a.move_toward(b, 4.0 * j) / 8.0
					walls[Vector2i(floori(q.x), floori(q.y))] = true
	var w := t.grid_w
	var o0 := t.center - Vector2.ONE * t.world_size * 0.5
	var done := {}
	for r: Run in runs(key_of(t)):
		for i in r.p.size() - 1:
			var c := Vector2i(floori(r.p[i].x / 8.0), floori(r.p[i].z / 8.0))
			var hit := false
			for e in 9:
				hit = hit or walls.has(c + Vector2i(e % 3 - 1, e / 3 - 1))
			if not hit:
				continue
			for f in 3:
				var m := Vector2(r.p[i].x, r.p[i].z).lerp(Vector2(r.p[i + 1].x, r.p[i + 1].z), f / 3.0) - o0
				for k in range(-9, 10):
					var q := m + r.side[i] * (k * 0.7)
					if q.x < 0.0 or q.y < 0.0 or q.x >= w or q.y >= w:
						continue
					var o := int(q.y) * w + int(q.x)
					if t.heights[o] > vor[o]:
						t.heights[o] = vor[o]
						done[o] = true
	collide(t, col, done.keys())


static func collide(t: Terrain, col: PackedFloat32Array, cells: Array) -> void:
	## Kollision an geänderten Rasterzellen nachziehen. Sie liegt auf den Zellecken: Mittel der vier Zellen, wie das gezeichnete Netz
	var w := t.grid_w
	if col.size() != (w + 1) * (w + 1):
		return
	for o: int in cells:
		for e in 4:
			var x := o % w + (e & 1)
			var z := o / w + (e >> 1)
			var l := maxi(x - 1, 0)
			var h := mini(x, w - 1)
			var a := maxi(z - 1, 0) * w
			var b := mini(z, w - 1) * w
			col[z * (w + 1) + x] = (t.heights[a + l] + t.heights[a + h] + t.heights[b + l] + t.heights[b + h]) * 0.25


static func prepare(city: Dictionary, key: String) -> void:
	## vor dem Bau der Kachel: Bäume aus dem Bett an das Ufer rücken
	var list := runs(key)
	if list.is_empty():
		return
	var at := {}
	for r: Run in list:
		for i in r.p.size():
			at[Vector2i(floori(r.p[i].x / 4.0), floori(r.p[i].z / 4.0))] = [r, i]
	for t: Array in city.get("trees", []):
		var q := Vector2(t[0], t[1])
		var best := INF
		var hit: Array = []
		for e in 9:
			var c := Vector2i(floori(q.x / 4.0) + e % 3 - 1, floori(q.y / 4.0) + e / 3 - 1)
			if at.has(c):
				var g: Array = at[c]
				var d := q.distance_to(Vector2((g[0] as Run).p[g[1]].x, (g[0] as Run).p[g[1]].z))
				if d < best:
					best = d
					hit = g
		if hit.is_empty():
			continue
		var r: Run = hit[0]
		var i: int = hit[1]
		var o := (q - Vector2(r.p[i].x, r.p[i].z)).dot(r.side[i])
		var want := r.hw[i] + 0.9
		if absf(o) < want:
			q += r.side[i] * ((want if o >= 0.0 else -want) - o)
			t[0] = q.x
			t[1] = q.y


static func classes(t: Terrain, img: Image) -> void:
	## Kies im Bett (Klasse 4): Dort wachsen keine Halme. Aufgerufen aus StreamBank.paint
	var k := img.get_width() / t.world_size
	var o := t.center - Vector2.ONE * t.world_size * 0.5
	for r: Run in runs(key_of(t)):
		for i in r.p.size():
			var s := int(ceil(r.hw[i] * 2.0 * k))
			var c := Vector2i(((Vector2(r.p[i].x, r.p[i].z) - o) * k).floor()) - Vector2i.ONE * (s / 2)
			img.fill_rect(Rect2i(c, Vector2i.ONE * s), Color8(16, 0, 0))


# --- Bauten ------------------------------------------------------------------------------------------------------------

static func build(parent: Node3D, t: Terrain) -> void:
	var list := runs(key_of(t))
	if list.is_empty():
		return
	var water := Water.new()
	water.name = "Brooks"
	var stones := {}
	var veg := {}
	var pens := {}
	var dark := SurfaceTool.new()
	dark.begin(Mesh.PRIMITIVE_TRIANGLES)
	var mouths := 0
	for r: Run in list:
		var i := 0
		while i < r.p.size() - 1:
			var j := mini(i + CHUNK, r.p.size() - 1)
			if r.p.size() - 1 - j < 6:
				j = r.p.size() - 1
			water.add_mesh(_ribbon(r, i, j))
			var mi := water.get_child(water.get_child_count() - 1) as GeometryInstance3D
			mi.visibility_range_end = FAR + 24.0             # zählt ab der Mitte des Stücks
			mi.visibility_range_end_margin = 12.0
			i = j
		_bed(stones, veg, t, r)
		for e in 2:
			if (r.a if e == 0 else r.e) == 1:
				_mouth(pens, dark, t, r, e == 1)
				mouths += 1
	RenderUtil.gi_off(water)
	parent.add_child(water)
	var node := Node3D.new()
	node.name = "BrookBank"
	parent.add_child(node)
	if mouths > 0:
		BridgePen.flush(pens, node, BridgeMasonry.material(), 400.0)
		var mi := MeshInstance3D.new()
		mi.mesh = dark.commit()
		Ladetakt.menge(Ladetakt.NETZ * 2)
		mi.material_override = _black()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(mi)
	for c: Vector2i in stones:
		var teil := Nahteile.Teil.new()
		teil.netz = RiverBank.block(absi(c.x + c.y) % 4)
		teil.stoff = RiverBank.stream_material()
		teil.bis = 95.0
		teil.rand = 6.0
		Nahteile.an(node).legen(teil, stones[c])
	if TreeModels._shrub.is_empty():         # kopflose Prüfungen ohne geladenen Bewuchs
		return
	for c: Vector2i in veg:
		for model: String in veg[c]:
			if model in TreeModels.SHRUBS:
				GroundCover.add_shrubs(node, model, veg[c][model], CELL * 0.72, 180.0, true, true)
			else:
				TreeModels.boden_legen(Nahteile.an(node), model, veg[c][model], CELL * 0.72)


static func _ribbon(r: Run, from: int, to: int) -> Array:
	## Wasserstreifen, fünf Punkte quer. Er reicht 80 cm unter die Böschung, das Gelände schneidet die Uferlinie
	var v := PackedVector3Array()
	var nm := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var col := PackedColorArray()
	var idx := PackedInt32Array()
	var last := r.p.size() - 1
	for i in range(from, to + 1):
		var s := r.side[i]
		var flow := Vector2(s.y, -s.x)
		var full := r.hw[i] + 0.80
		var wild := clampf(smoothstep(0.018, 0.07, r.fall[i]), 0.0, 0.85)
		var p := r.p[i]
		if (i == 0 and r.a == 1) or (i == last and r.e == 1):       # bis unter die Mauerstirn
			p += Vector3(flow.x, 0, flow.y) * (0.6 if i == last else -0.6)
		for k in 5:
			var u := (k - 2) * 0.5
			v.append(p + Vector3(s.x, 0, s.y) * (u * full))
			nm.append(Vector3.UP)
			var d := maxf(r.hw[i] - absf(u) * full, 0.0)
			uv.append(Vector2(d, r.hw[i] * 2.0))
			uv2.append(flow * (0.55 + 1.1 * wild) * (1.0 - 0.6 * absf(u)))
			var land := s * signf(u)
			col.append(Color(land.x * 0.5 + 0.5, land.y * 0.5 + 0.5, 0.5, 1.0 - wild * (1.0 - 0.5 * absf(u))))
	for i in to - from:
		for k in 4:
			var a := i * 5 + k
			# side zeigt nach rechts in Fließrichtung, von oben im Uhrzeigersinn
			idx.append_array([a, a + 5, a + 6, a, a + 6, a + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nm
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_COLOR] = col
	arr[Mesh.ARRAY_INDEX] = idx
	return arr


static func _bed(stones: Dictionary, veg: Dictionary, t: Terrain, r: Run) -> void:
	## Steine im Bett und am Rand, dichter auf den Rauschen; Stauden am Ufer, Gruppen statt gleichmäßiger Streuung
	var rnd := RandomNumberGenerator.new()
	rnd.seed = int(r.p[0].x * 7.0 + r.p[0].z * 3.0)
	for i in r.p.size() - 1:
		var clump := 0.5 + 0.5 * sin(i * 0.37 + sin(i * 0.11) * 2.3)
		for k in int(1.2 + 3.2 * clump + 60.0 * r.fall[i] + rnd.randf()):
			var u := rnd.randf_range(-1.0, 1.0)
			u = signf(u) * pow(absf(u), 0.6)                    # häufiger am Rand
			var q := r.p[i].lerp(r.p[i + 1], rnd.randf()) + Vector3(r.side[i].x, 0, r.side[i].y) * (u * (r.hw[i] + 0.25))
			var size := rnd.randf_range(0.07, 0.20) * (1.0 if rnd.randf() < 0.8 else 1.7)
			var b := Basis(Vector3.UP, rnd.randf() * TAU) * Basis.from_scale(Vector3(size, size * rnd.randf_range(0.45, 0.75), size * rnd.randf_range(0.6, 0.95)))
			var c := Vector2i(floori(q.x / CELL), floori(q.z / CELL))
			if not stones.has(c):
				stones[c] = []
			(stones[c] as Array).append(Transform3D(b, Vector3(q.x, t.ground_at(q.x, q.z) + size * 0.15, q.z)))
		for sd: float in [-1.0, 1.0]:
			for k in int(0.9 * clump + rnd.randf()):
				var q := r.p[i].lerp(r.p[i + 1], rnd.randf()) + Vector3(r.side[i].x, 0, r.side[i].y) * (sd * (r.hw[i] + rnd.randf_range(0.35, 1.7)))
				var m := t.mask_at(q.x, q.z)
				if m.r + m.g + m.b + m.a > 0.15:
					continue
				var g := t.ground_at(q.x, q.z)
				if g < r.p[i].y + 0.02 or g > r.p[i].y + 2.5:
					continue
				var x := rnd.randf()
				var model := "nessel_a" if x < 0.55 else ("ampfer_a" if x < 0.92 else ("weide_a" if x < 0.95 else "strauch_a"))
				var sc := rnd.randf_range(0.65, 1.15) * (0.6 if x >= 0.92 else 1.0)
				var c := Vector2i(floori(q.x / CELL), floori(q.z / CELL))
				if not veg.has(c):
					veg[c] = {}
				if not veg[c].has(model):
					veg[c][model] = []
				veg[c][model].append(Transform3D(Basis(Vector3.UP, rnd.randf() * TAU).scaled(Vector3.ONE * sc), Vector3(q.x, g - 0.04, q.z)))


static func _mouth(pens: Dictionary, dark: SurfaceTool, t: Terrain, r: Run, down: bool) -> void:
	## Mauerstirn mit rechteckigem Durchlass, wo der Bach in ein Rohr oder unter einen Damm läuft. Form angenommen
	var i := r.p.size() - 2 if down else 1
	var p := r.p[i]
	var s := Vector3(r.side[i].x, 0, r.side[i].y)
	var o := Vector3(r.side[i].y, 0, -r.side[i].x) * (-1.0 if down else 1.0)            # zum offenen Wasser
	var hw := r.hw[i] + 0.10
	var full := hw + 1.5
	var y0 := p.y - 0.9
	var lid := p.y + clampf(hw * 0.8, 0.65, 1.3)
	var top := lid + 0.45
	for sd: float in [-1.0, 0.0, 1.0]:
		var g := p + s * (full * sd) - o * 1.6
		top = maxf(top, minf(t.ground_at(g.x, g.z) + 0.25, lid + 2.2))
	var up := Vector3.UP
	var pn := BridgePen.at(pens, p)
	pn.base_y = p.y
	pn.top_y = top
	pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 1.0)
	var face := func(a: Vector3, b: Vector3, ya: float, yb: float, n: Vector3, u: Vector3) -> void:
		var L := a.distance_to(b)
		pn.quad(a + up * ya, b + up * ya, b + up * yb, a + up * yb, n, u, Vector2(0, ya), Vector2(L, ya), Vector2(L, yb), Vector2(0, yb))
	var q := Vector3(p.x, 0, p.z)
	face.call(q - s * full, q - s * hw, y0, top, o, s)
	face.call(q + s * hw, q + s * full, y0, top, o, s)
	face.call(q - s * hw, q + s * hw, lid, top, o, s)
	for sd: float in [-1.0, 1.0]:
		face.call(q + s * (full * sd), q + s * (full * sd) - o * 1.2, y0, top, s * sd, o)       # Enden der Stirnmauer
		pn.set_part(BridgeMasonry.K_WALL, 0.45, 0.0, 1.0)
		face.call(q + s * (hw * sd), q + s * (hw * sd) - o * 0.7, y0, lid, -s * sd, o)          # Leibung
		pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 1.0)
	pn.set_part(BridgeMasonry.K_SLAB, 0.4)
	pn.quad(q - s * hw + up * lid, q + s * hw + up * lid, q + s * hw - o * 0.7 + up * lid, q - s * hw - o * 0.7 + up * lid, -up, s,
		Vector2(0, 0), Vector2(hw * 2.0, 0), Vector2(hw * 2.0, 0.7), Vector2(0, 0.7))
	pn.set_part(BridgeMasonry.K_SLAB, 1.0)
	pn.box(q + up * (top + 0.09) - o * 0.22, s * (full + 0.06), up * 0.10, o * 0.30, true)
	var d := q - o * 0.62
	var c := [d - s * hw + up * y0, d + s * hw + up * y0, d + s * hw + up * lid, d - s * hw + up * lid]
	var front := ((c[1] as Vector3) - (c[0] as Vector3)).cross((c[2] as Vector3) - (c[0] as Vector3)).dot(o) < 0.0       # Godot: Vorderseite im Uhrzeigersinn
	for k: int in ([0, 1, 2, 0, 2, 3] if front else [0, 2, 1, 0, 3, 2]):
		dark.set_normal(o)
		dark.add_vertex(c[k])


static func _black() -> Material:
	var m := TexLib.get_shared("bach_rohr")
	if m != null:
		return m
	var sm := StandardMaterial3D.new()
	sm.albedo_color = Color(0.012, 0.012, 0.011)
	sm.roughness = 1.0
	sm.metallic_specular = 0.0
	return TexLib.shared_material("bach_rohr", sm)
