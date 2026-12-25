class_name StreamBank
extends RefCounted
## Ufer der Weißeritz: Böschung mit Steinsatz am Fuß, begrünte Berme, Blockreihe am Wasser und Gebüsch, dazu Ufermauern
## dort, wo die Karte Stützmauern führt. Das Höhenraster zeigt die Berme (rund 4 m) und die Böschung (rund 6 m hoch auf 7,5 m)
## schon richtig, eine Mauer nur als Rampe von 1 bis 2 m Breite, weil eine Zelle 1 m misst.
## Vorbild: Fotos vom Emrich-Ambros-Ufer (10.5.2025), am Bienertgarten in Plauen (3.9.2023) und am Bienertwehr.
## survey() läuft im Kachelbau vor der Bodenmaske (terrain.gd), build() nach dem Wasserspiegel (stream_level.gd).

const AREA := Rect2(-3300, -1500, 1800, 8500)     # von der Mündung bis zur Stadtgrenze
const STEP := 1.5                    # Abstand der Querprofile
const DOWN := 0.75                   # Abstand der Punkte im Querprofil
const IN := 2                        # so viele Punkte liegen auf der Wasserseite der Uferlinie
const N := 20
const CELL := 72.0
const VEG_CELL := 28.0
const NEAR := 16.0                   # Stützmauern bis zu diesem Abstand gehören zum Ufer
## Abschnitte von Nord nach Süd: bis z, Höhe des Steinsatzes, Blöcke je m, Sträucher je m² und Kräuter je m². Unterlauf bis
## Löbtau: glatte Grasböschung mit einzelnen Sträuchern. Plauen: Mauern, davor Staudenfluren. Plauenscher Grund: naturnah, dicht.
## Einzelne Strecken lassen sich über city["ufer"]["abschnitte"] davon ausnehmen, siehe section().
const REACH := [[1000.0, 1.30, 1.15, 0.010, 0.10], [2250.0, 1.10, 0.85, 0.035, 0.28], [9000.0, 0.0, 0.95, 0.110, 0.30]]


class Line:
	var p := PackedVector3Array()    # Uferlinie
	var o := PackedVector2Array()    # Richtung zum Land
	var s := PackedFloat32Array()
	var foot := PackedFloat32Array() # Böschungsfuß und -kopf, Abstand ab Uferlinie. Fuß NAN = keine Böschung
	var yf := PackedFloat32Array()
	var head := PackedFloat32Array()
	var yh := PackedFloat32Array()
	var wall := PackedFloat32Array() # Abstand zur Ufermauer, sonst INF
	var e: Array[Dictionary] = []    # Eintrag aus city["ufer"]["abschnitte"], leer = Werte aus REACH
	var own := PackedByteArray()     # 1 = hier steht ein eigenes Bauwerk, dieses Skript baut nichts

	func at(i: int, d: float) -> Vector2:
		return Vector2(p[i].x, p[i].z) + o[i] * d

	func depth(i: int) -> float:
		## So weit reicht das Ufer landeinwärts
		var d := head[i] + 0.6 if not is_nan(foot[i]) else 4.0
		return minf(d, wall[i] - 0.4)


class Wall:
	var p := PackedVector3Array()
	var n := PackedVector2Array()    # Richtung zum Wasser, auf Gehrung
	var low := PackedFloat32Array()
	var high := PackedFloat32Array()
	var toe := PackedFloat32Array()  # Vorderkante vor der Kartenlinie: Dort beginnt im Raster die Rampe
	var under := PackedByteArray()   # 1 = Brücke oder Straße darüber
	var own := false                 # steht als Modell da, hier nur für die Vermessung des Ufers


# --- Vermessung --------------------------------------------------------------------------------------------------------

static func survey(t: Terrain, city: Dictionary) -> Dictionary:
	if city.has("_ufer"):
		return city["_ufer"]
	var lines: Array[Line] = []
	var walls: Array[Wall] = []
	var out := {"lines": lines, "walls": walls}
	city["_ufer"] = out
	var half := t.world_size * 0.5
	if not AREA.intersects(Rect2(t.center - Vector2(half, half), Vector2(half, half) * 2.0)):
		return out
	var waters: Array = city.get("water", [])
	var grid := {}
	for i: int in StreamLevel.candidates(waters):
		var ring := PackedVector2Array()
		for q: Array in waters[i]["rings"][0]:
			ring.append(Vector2(q[0], q[1]))
		var segs: Array = []
		for s: Array in Water.shore(waters, i):
			segs.append([Vector3(s[0].x, 0, s[0].y), Vector3(s[1].x, 0, s[1].y)])
		for chain: PackedVector3Array in BridgePen.chains(segs):
			var l := RiverBank._resample(chain, STEP)
			if l.size() < 5 or not AREA.has_point(Vector2(l[0].x, l[0].z)):
				continue
			var ln := Line.new()
			ln.p = l
			var side := BridgePen.miter(l, 1.0)
			var votes := 0
			for k in 5:
				var m := int((k + 0.5) / 5.0 * l.size())
				var q := l[m] + side[m].normalized() * 0.35
				votes += 1 if Geometry2D.is_point_in_polygon(Vector2(q.x, q.z), ring) else -1
			var sg := -1.0 if votes > 0 else 1.0
			var run := 0.0
			for k in l.size():
				ln.o.append(Vector2(side[k].x, side[k].z).normalized() * sg)
				ln.s.append(run)
				if k < l.size() - 1:
					run += l[k].distance_to(l[k + 1])
				var g := Vector2i(floori(l[k].x / 8.0), floori(l[k].z / 8.0))
				if not grid.has(g):
					grid[g] = []
				grid[g].append(Vector2(l[k].x, l[k].z))
			lines.append(ln)
	if lines.is_empty():
		return out
	var hit := {}
	for bar: Dictionary in city.get("barriers", []):
		if bar["kind"] == "retaining_wall" and not bar.get("bridge", false):
			var w := _survey_wall(t, city, bar["pts"], grid)
			if w != null:
				bar["_ufer"] = true          # walls.gd lässt sie aus
				w.own = bool(bar.get("modell", false))
				walls.append(w)
				for q in w.p:
					for e in 9:
						hit[Vector2i(floori(q.x) + e % 3 - 1, floori(q.z) + e / 3 - 1)] = true
	var parts: Array = (city.get("ufer", {}) as Dictionary).get("abschnitte", [])
	var stones: Array = city.get("sohlpflaster", [])
	for ln in lines:
		_profile(t, ln, hit)
		for i in ln.p.size():
			ln.e.append(section(parts, ln.at(i, 0.0), ln.o[i]))
			ln.own.append(1 if bool(ln.e[i].get("eigen", false)) or _in_any(stones, ln.at(i, 1.0)) else 0)
			if ln.own[i] == 1:
				ln.foot[i] = NAN             # kein Steinsatz
	return out


static func _in_any(rings: Array, p: Vector2) -> bool:
	## Liegt der Punkt in einer der Flächen aus city["sohlpflaster"]? Das sind Umrisse (PackedVector2Array, x und z) gesetzter
	## Wasserbausteine, die ein anderes Skript als Netz baut. Dort entfallen Steinsatz, Blockreihe, Kies und Bewuchs
	for ring: PackedVector2Array in rings:
		if Geometry2D.is_point_in_polygon(p, ring):
			return true
	return false


static func section(parts: Array, p: Vector2, land: Vector2) -> Dictionary:
	## Eintrag aus city["ufer"]["abschnitte"] an dieser Stelle der Uferlinie, leer = Werte aus REACH. Ein Eintrag gilt im Rechteck
	## "feld" [x von, z von, x bis, z bis]. "seite" schränkt ihn auf das Ufer ein, dessen Landseite in diese Richtung zeigt
	## (Vector2, etwa Vector2.LEFT für das Westufer). Spätere Einträge gehen vor. Werte: "eigen" (Ufer kommt aus einem Modell),
	## "steinsatz" (Höhe in m), "bloecke" (je m), "straeucher" und "kraeuter" (je m²)
	for k in range(parts.size() - 1, -1, -1):
		var e: Dictionary = parts[k]
		var f: Array = e["feld"]
		if p.x >= f[0] and p.y >= f[1] and p.x <= f[2] and p.y <= f[3] and (e.get("seite", land) as Vector2).dot(land) > 0.0:
			return e
	return {}


static func _survey_wall(t: Terrain, city: Dictionary, pts: Array, grid: Dictionary) -> Wall:
	var l := PackedVector3Array()
	for q: Array in pts:
		var v := Vector3(q[0], 0, q[1])
		if l.is_empty() or l[l.size() - 1].distance_to(v) > 0.2:
			l.append(v)
	if l.size() < 2:
		return null
	l = RiverBank._resample(l, STEP)
	var close := 0
	var box := Rect2(l[0].x, l[0].z, 0, 0)
	for q in l:
		var v := Vector2(q.x, q.z)
		box = box.expand(v)
		var ok := false
		for e in 25:
			for r: Vector2 in grid.get(Vector2i(floori(v.x / 8.0) + e % 5 - 2, floori(v.y / 8.0) + e / 5 - 2), []):
				if r.distance_squared_to(v) < NEAR * NEAR:
					ok = true
					break
			if ok:
				break
		close += int(ok)
	if close < l.size() * 0.6:
		return null
	# Widerlager, die ein Gleis queren, bleiben bei walls.gd: Dort richtet sich die Krone nach den Schienen
	box = box.grow(4.0)
	for r: Dictionary in city.get("rails", []):
		var rp: Array = r["pts"]
		for k in rp.size() - 1:
			var a := Vector2(rp[k][0], rp[k][1])
			var b := Vector2(rp[k + 1][0], rp[k + 1][1])
			if not box.intersects(Rect2(a, Vector2.ZERO).expand(b).grow(0.1)):
				continue
			for j in l.size() - 1:
				if Geometry2D.segment_intersects_segment(a, b, Vector2(l[j].x, l[j].z), Vector2(l[j + 1].x, l[j + 1].z)) != null:
					return null
	var w := Wall.new()
	w.p = l
	var side := BridgePen.miter(l, 1.0)
	var rows: Array[PackedFloat32Array] = []
	var tilt := 0.0
	for i in l.size():
		var row := PackedFloat32Array()
		for k in 13:                     # -3 m bis +3 m
			var q := l[i] + side[i] * ((k - 6) * 0.5)
			var g := t.ground_at(q.x, q.z)
			if k > 3 and k < 10 and i > 0 and i < l.size() - 1:      # Rasterzacken zwischen den Profilen
				var tan := (l[i + 1] - l[i - 1]).normalized() * 0.5
				g = maxf(g, maxf(t.ground_at(q.x + tan.x, q.z + tan.z), t.ground_at(q.x - tan.x, q.z - tan.z)))
			row.append(g)
		rows.append(row)
		tilt += row[12] - row[0]
	if tilt > 0.0:                       # Die tiefe Seite ist die Wasserseite
		for i in l.size():
			side[i] = -side[i]
			rows[i].reverse()
	for i in l.size():
		var r := rows[i]
		var lo := minf(r[10], r[11])
		var hi := maxf(r[2], r[3])
		w.n.append(Vector2(side[i].x, side[i].z))
		w.low.append(lo)
		w.high.append(maxf(hi, lo + 0.45))
		var toe := 0.25
		# Ist es unterhalb der Linie genauso steil wie an ihr, steht die Mauer oben auf einer Böschung und nicht an deren Fuß
		var slope := r[4] - r[8] < 1.5 * 2.0 * (r[10] - r[12])
		if slope:
			w.low[i] = minf(r[6], r[7])
			w.high[i] = maxf(hi, w.low[i] + 0.45)
		for k in range(10, 5, -1) if not slope else []:
			if r[k] > lo + 0.25 + 0.12 * (10 - k):
				toe = (k - 6) * 0.5 + 0.3
				break
		w.toe.append(clampf(toe, 0.25, 1.9))
		var m := t.mask_at(l[i].x, l[i].z)
		w.under.append(1 if m.r + m.a > 0.3 else 0)
	w.high = _mean(_peak(w.high, 1), 3)
	w.toe = _mean(_peak(w.toe, 1), 2)
	w.low = _mean(w.low, 2)
	return w


static func _profile(t: Terrain, ln: Line, hit: Dictionary) -> void:
	var n := ln.p.size()
	for i in n:
		var y := PackedFloat32Array()
		var far := INF
		for k in N:
			var q := ln.at(i, (k - IN) * DOWN)
			y.append(t.ground_at(q.x, q.y))
			if far == INF and k > IN and hit.has(Vector2i(floori(q.x), floori(q.y))):
				far = (k - IN) * DOWN + 0.5
		ln.wall.append(far)
		var last := N - 1 if far == INF else clampi(int((far - 1.6) / DOWN) + IN, 0, N - 1)
		var best := 0.5 * 2.0 * DOWN
		var kb := -1
		for k in range(0, last - 1):
			if y[k + 2] - y[k] > best:
				best = y[k + 2] - y[k]
				kb = k
		var a := kb
		var b := kb + 2
		if kb >= 0:
			while a > 0 and y[a] - y[a - 1] > 0.34 * DOWN:
				a -= 1
			while b < last and y[b + 1] - y[b] > 0.34 * DOWN:
				b += 1
		var ok := kb >= 0 and y[b] - y[a] > 1.2
		if ok:
			var m := t.mask_at(ln.at(i, (a - IN) * DOWN).x, ln.at(i, (a - IN) * DOWN).y)
			ok = m.r + m.g + m.b + m.a < 0.4          # Brücke, Rampe oder Weg am Fuß
		ln.foot.append((a - IN) * DOWN if ok else NAN)
		ln.yf.append(y[maxi(a, 0)])
		ln.head.append((b - IN) * DOWN)
		ln.yh.append(y[b])
	# glätten: Die Böschung ist ein gerades Bauwerk, die Zacken kommen vom Raster
	for f: String in ["foot", "yf", "head", "yh"]:
		ln.set(f, _calm(ln.get(f), ln.foot))


static func _calm(v: PackedFloat32Array, valid: PackedFloat32Array) -> PackedFloat32Array:
	## Median über 5, dann Mittel über 7 Profile, nur über Profile mit Böschung
	for pass_no in 2:
		var out := v.duplicate()
		var r := 2 if pass_no == 0 else 3
		for i in v.size():
			if is_nan(valid[i]):
				continue
			var a: Array = []
			for k in range(maxi(i - r, 0), mini(i + r + 1, v.size())):
				if not is_nan(valid[k]):
					a.append(v[k])
			if pass_no == 0:
				a.sort()
				out[i] = a[a.size() / 2]
			else:
				var sum := 0.0
				for q: float in a:
					sum += q
				out[i] = sum / a.size()
		v = out
	return v


static func _peak(v: PackedFloat32Array, r: int) -> PackedFloat32Array:
	var out := v.duplicate()
	for i in v.size():
		for k in range(maxi(i - r, 0), mini(i + r + 1, v.size())):
			out[i] = maxf(out[i], v[k])
	return out


static func _mean(v: PackedFloat32Array, r: int) -> PackedFloat32Array:
	var out := v.duplicate()
	for i in v.size():
		var sum := 0.0
		var c := 0
		for k in range(maxi(i - r, 0), mini(i + r + 1, v.size())):
			sum += v[k]
			c += 1
		out[i] = sum / c
	return out


static func reach(z: float) -> Array:
	for r: Array in REACH:
		if z < r[0]:
			return r
	return REACH[REACH.size() - 1]


static func paint(t: Terrain, city: Dictionary, img: Image) -> void:
	## Klasse der Grundfläche im Rotkanal des Belagsbildes (4 * Klasse, tools/grundflaechen.py): 1 Rasen auf Berme und Böschung,
	## 4 Splitt auf den Kiesbänken. Aufruf in Terrain.set_roads im Kachel-Thread, sobald die
	## Höhen feststehen: survey() misst am Gelände und merkt sich das Ergebnis für walls.gd und build(). Boden (terrain.gdshader) und Halme
	## (grass.gdshader) lesen dieselbe Karte. Ohne Klasse bleibt dort nackte Erde, weil das Luftbild die steilen Böschungen
	## nicht grün genug zeigt.
	BridgeGround.classes(t, img)             # Böschungen an der Nossener Brücke
	Brook.classes(t, img)                    # Kies im Bett der Bäche
	var lines: Array = survey(t, city)["lines"]
	if lines.is_empty():
		return
	var w := img.get_width()
	var b := img.get_data()                  # Einzelpixel über das Bild kosteten hier das Zehnfache
	var k := w / t.world_size
	var org := t.center - Vector2.ONE * t.world_size * 0.5
	for ln: Line in lines:
		for i in ln.p.size():
			if ln.own[i] == 1:
				continue
			var tan := ln.o[i].orthogonal()
			var end := ln.depth(i)
			var bar := _bar(ln.at(i, 0.0))
			var d := -0.6 if bar > 0.0 else 0.4
			while d < end:
				var kl := 16 if d < bar else 4
				for e in 3:
					var q := (ln.at(i, d) + tan * (e - 1) * 0.55 - org) * k
					if q.x >= 0.0 and q.y >= 0.0 and q.x < w and q.y < w:
						var j := (int(q.y) * w + int(q.x)) * 2
						if b[j] < 32:            # Fahrbahnen bleiben
							b[j] = kl
				d += 0.5
	for ring: PackedVector2Array in city.get("sohlpflaster", []):
		# Splitt unter und zwischen den Steinen, sonst wüchse Gras hindurch
		var box := Rect2(ring[0], Vector2.ZERO)
		for q in ring:
			box = box.expand(q)
		var lo := ((box.position - org) * k).floor().clamp(Vector2.ZERO, Vector2(w, w))
		var hi := ((box.end - org) * k).ceil().clamp(Vector2.ZERO, Vector2(w, w))
		for y in range(int(lo.y), int(hi.y)):
			for x in range(int(lo.x), int(hi.x)):
				var j := (y * w + x) * 2
				if b[j] < 32 and Geometry2D.is_point_in_polygon(Vector2(x + 0.5, y + 0.5) / k + org, ring):
					b[j] = 16
	img.set_data(w, img.get_height(), false, img.get_format(), b)


static func _bar(p: Vector2) -> float:
	## Breite der Kiesbank an dieser Stelle der Uferlinie, 0 = keine. Dort setzt die Blockreihe aus
	var v := 0.5 + 0.5 * sin(p.x * 0.31 + sin(p.y * 0.23) * 2.0)
	return 0.0 if v >= 0.16 else 0.7 + (0.16 - v) * 11.0


# --- Bauten ------------------------------------------------------------------------------------------------------------

static func build(parent: Node3D, t: Terrain, city: Dictionary, runs: Array) -> void:
	var sv := survey(t, city)
	var lines: Array[Line] = sv["lines"]
	var walls: Array[Wall] = sv["walls"]
	if lines.is_empty():
		return
	var node := Node3D.new()
	node.name = "StreamBank"
	parent.add_child(node)
	var cells := {}
	var rocks := {}
	var veg := {}
	var pebbles := {}
	var pens := {}
	for ln in lines:
		_pitching(cells, t, ln)
		_blocks(rocks, ln, runs)
		_gravel(pebbles, t, ln)
		_plants(veg, t, ln)
	var body := StaticBody3D.new()
	body.name = "Ufermauern"
	body.set_meta("kind", "wall")
	for w in walls:
		if w.own:
			continue
		_wall(pens, cells, t, w)
		_solid(body, w)
	node.add_child(body)
	BridgePen.flush(pens, node, BridgeMasonry.material(), 1600.0)
	var mat := _material()
	for c: Vector2i in cells:
		var mi := MeshInstance3D.new()
		mi.mesh = (cells[c] as SurfaceTool).commit()
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 700.0
		mi.visibility_range_end_margin = 60.0
		node.add_child(mi)
	for c: Vector2i in rocks:
		for k in 3:
			var xs: Array = rocks[c][k]
			if xs.is_empty():
				continue
			var teil := Nahteile.Teil.new()
			teil.netz = RiverBank.block(k)
			teil.stoff = RiverBank.stream_material()
			teil.bis = 220.0
			teil.rand = 20.0
			Nahteile.an(node).legen(teil, xs)
	for c: Vector2i in pebbles:
		var teil := Nahteile.Teil.new()
		teil.netz = RiverBank.block(absi(c.x + c.y) % 4)
		teil.stoff = RiverBank.pebble_material()
		teil.bis = 70.0
		teil.rand = 6.0
		Nahteile.an(node).legen(teil, pebbles[c])
	if TreeModels._shrub.is_empty():         # kopflose Prüfungen ohne geladenen Bewuchs
		return
	for c: Vector2i in veg:
		for model: String in veg[c]:
			if model in TreeModels.SHRUBS:
				GroundCover.add_shrubs(node, model, veg[c][model], VEG_CELL * 0.72, 320.0, true, true)
			else:
				TreeModels.boden_legen(Nahteile.an(node), model, veg[c][model], VEG_CELL * 0.72)


static func _material() -> Material:
	var m := TexLib.get_shared("bank_pitching")
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bank_pitching.gdshader")
	sm.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
	sm.set_shader_parameter("face_normal", TexLib.texture("stone_face", "normal"))
	return TexLib.shared_material("bank_pitching", sm)


static func _tool(cells: Dictionary, p: Vector3) -> SurfaceTool:
	var c := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
	if not cells.has(c):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		cells[c] = st
	return cells[c]


static func _strip(cells: Dictionary, rows: Array, s: PackedFloat32Array) -> void:
	## Flächenstreifen. rows: je Profil [Punkte, UV2 je Punkt], von unten (Wasserseite) nach oben, Normalen aus den Nachbarprofilen
	var m := (rows[0][0] as PackedVector3Array).size()
	var nor: Array[PackedVector3Array] = []
	var len: Array[PackedFloat32Array] = []
	for i in rows.size():
		var a: PackedVector3Array = rows[maxi(i - 1, 0)][0]
		var b: PackedVector3Array = rows[mini(i + 1, rows.size() - 1)][0]
		var r: PackedVector3Array = rows[i][0]
		var nn := PackedVector3Array()
		var v := PackedFloat32Array([0.0])
		for k in m:
			var x := (b[k] - a[k]).cross(r[mini(k + 1, m - 1)] - r[maxi(k - 1, 0)])
			nn.append((x if x.y > 0.0 else -x).normalized())
			if k > 0:
				v.append(v[k - 1] + r[k].distance_to(r[k - 1]))
		nor.append(nn)
		len.append(v)
	for i in rows.size() - 1:
		var A: PackedVector3Array = rows[i][0]
		var B: PackedVector3Array = rows[i + 1][0]
		var st := _tool(cells, A[0])
		for k in m - 1:
			var q := [[i, k], [i + 1, k], [i + 1, k + 1], [i, k + 1]]
			var front := (B[k] - A[k]).cross(A[k + 1] - A[k]).y < 0.0          # Godot: Vorderseite im Uhrzeigersinn
			for f: int in ([0, 1, 2, 0, 2, 3] if front else [0, 2, 1, 0, 3, 2]):
				var a: int = q[f][0]
				var b: int = q[f][1]
				st.set_normal(nor[a][b])
				st.set_uv(Vector2(s[a], len[a][b]))
				st.set_uv2((rows[a][1] as PackedVector2Array)[b])
				st.add_vertex((rows[a][0] as PackedVector3Array)[b])


static func _pitching(cells: Dictionary, t: Terrain, ln: Line) -> void:
	## Steinsatz am Böschungsfuß. Er liegt knapp über dem höchsten Geländepunkt der Umgebung, sonst stechen die Rasterzacken durch.
	var rows: Array = []
	var s := PackedFloat32Array()
	var shift := PackedFloat32Array()
	var n := ln.p.size()
	var skip := PackedByteArray()
	skip.resize(n)
	for i in n:
		shift.append(0.0)
		if is_nan(ln.foot[i]):
			continue
		var r := clampf((ln.head[i] - ln.foot[i]) / maxf(ln.yh[i] - ln.yf[i], 0.5), 0.45, 1.8)
		var tan := ln.o[i].orthogonal()
		for e: float in [0.35, 0.7, 1.05, 1.4]:
			var q := ln.at(i, ln.foot[i] + e * r)
			var g := maxf(t.ground_at(q.x, q.y), maxf(t.ground_at(q.x + tan.x * 0.7, q.y + tan.y * 0.7), t.ground_at(q.x - tan.x * 0.7, q.y - tan.y * 0.7)))
			shift[i] = maxf(shift[i], (g + 0.05 - ln.yf[i] - e) * r)
		if shift[i] > 1.1:                   # Damm oder Rampe quer zum Ufer: Dort gibt es keinen Steinsatz
			skip[i] = 1
		shift[i] = clampf(shift[i], 0.0, 1.1)
	shift = _mean(_peak(shift, 1), 2)
	for i in n + 1:
		var h: float = ln.e[mini(i, n - 1)].get("steinsatz", reach(ln.p[mini(i, n - 1)].z)[1])
		if i == n or is_nan(ln.foot[i]) or h < 0.1 or skip[i] > 0:
			if rows.size() > 3:
				_strip(cells, rows, s)
			rows = []
			s = PackedFloat32Array()
			continue
		var r := clampf((ln.head[i] - ln.foot[i]) / maxf(ln.yh[i] - ln.yf[i], 0.5), 0.45, 1.8)
		var pts := PackedVector3Array()
		var uv := PackedVector2Array()
		for e: float in [-0.35, 0.0, 0.35, 0.7, 1.0]:
			var hh := e * h if e > 0.0 else e
			var q := ln.at(i, ln.foot[i] + hh * r - shift[i])
			pts.append(Vector3(q.x, ln.yf[i] + hh, q.y))
			uv.append(Vector2(hh, h))
		# oberer Rand taucht ins Gelände
		var top := ln.at(i, ln.foot[i] + (h + 0.35) * r)
		pts.append(Vector3(top.x, minf(t.ground_at(top.x, top.y) - 0.08, ln.yf[i] + h + 0.6), top.y))
		uv.append(Vector2(h + 0.35, h))
		rows.append([pts, uv])
		s.append(ln.s[i])


static func _level(runs: Array, p: Vector2) -> float:
	for r: StreamLevel in runs:
		var s := r._run_at(p)
		if s >= 0.0:
			var y := r._at(s)
			var w := Weir.level(p, y).x
			return y if is_nan(w) else w
	return NAN


static func _works(p: Vector2) -> bool:
	## Baustelle des Bienertwehrs: Dort stehen Mauern, Rücken und Plattform aus weir.gd
	if not Weir.near(p):
		return false
	var q := Weir.uv(p)
	return q.y > -7.0 and q.y < 20.0 and q.x > -12.0 and q.x < 62.0


static func _blocks(rocks: Dictionary, ln: Line, runs: Array) -> void:
	## Blockreihe an der Wasserlinie: gebrochene Steine von 0,35 bis 1 m in Gruppen, halb eingesunken und vom Bewuchs unterbrochen
	var rnd := RandomNumberGenerator.new()
	rnd.seed = int(ln.p[0].x * 13.0 + ln.p[0].z * 7.0)
	var i := 0
	var s := 0.3
	var end := ln.s[ln.s.size() - 1]
	while s < end:
		while i < ln.s.size() - 2 and ln.s[i + 1] < s:
			i += 1
		var f := clampf((s - ln.s[i]) / maxf(ln.s[i + 1] - ln.s[i], 0.01), 0.0, 1.0)
		var p := ln.at(i, 0.0).lerp(ln.at(i + 1, 0.0), f)
		var long := lerpf(0.35, 1.0, pow(rnd.randf(), 1.6))
		var per: float = ln.e[i].get("bloecke", reach(p.y)[2])
		if per < 0.05:
			s += STEP
			continue
		s += long / per * rnd.randf_range(0.85, 1.25)
		if ln.own[i] == 1 or _bar(p) > 0.0 or ln.wall[i] < 1.5 or _works(p):
			continue
		if 0.5 + 0.25 * (sin(p.x * 0.47 + sin(p.y * 0.19) * 2.1) + sin(p.y * 0.36 + 1.3)) < rnd.randf_range(0.25, 0.50):
			continue                             # dazwischen reicht das Gras bis ans Wasser
		var y := _level(runs, p - ln.o[i] * 1.2)
		if is_nan(y):
			continue
		var q := p + ln.o[i] * rnd.randf_range(-0.30, 0.15)
		var tan := ln.o[i].orthogonal()
		var b := Basis.from_euler(Vector3(rnd.randf_range(-0.12, 0.12), atan2(-tan.y, tan.x) + rnd.randf_range(-0.3, 0.3), rnd.randf_range(-0.1, 0.1)))
		b = b * Basis.from_scale(Vector3(long * 0.58, long * rnd.randf_range(0.20, 0.34) + 0.05, long * rnd.randf_range(0.30, 0.48) + 0.05))
		var c := Vector2i(floori(q.x / CELL), floori(q.y / CELL))
		if not rocks.has(c):
			rocks[c] = [[], [], []]
		(rocks[c][rnd.randi() % 3] as Array).append(Transform3D(b, Vector3(q.x, y - 0.05 * long, q.y)))


static func _gravel(pebbles: Dictionary, t: Terrain, ln: Line) -> void:
	## Grober Kies auf den Bänken, einzelne Steine von 6 bis 30 cm, zur Wasserlinie hin größer und dichter
	var rnd := RandomNumberGenerator.new()
	rnd.seed = int(ln.p[0].x * 3.0 + ln.p[0].z * 17.0) + 9
	for i in ln.p.size() - 1:
		var wide := minf(_bar(ln.at(i, 0.0)), ln.wall[i] - 0.5)
		if wide < 0.5 or ln.own[i] == 1 or _works(ln.at(i, 0.0)):
			continue
		for k in int(wide * STEP * 5.0):
			var u := rnd.randf()
			var d := lerpf(-0.5, wide, u * u)
			var q := ln.at(i, d) + ln.o[i].orthogonal() * rnd.randf_range(-0.75, 0.75)
			var size := rnd.randf_range(0.06, 0.17) * (1.0 if rnd.randf() < 0.85 else 1.8)
			var b := Basis(Vector3.UP, rnd.randf() * TAU) * Basis.from_scale(Vector3(size, size * rnd.randf_range(0.4, 0.7), size * rnd.randf_range(0.6, 0.9)))
			var c := Vector2i(floori(q.x / VEG_CELL), floori(q.y / VEG_CELL))
			if not pebbles.has(c):
				pebbles[c] = []
			(pebbles[c] as Array).append(Transform3D(b, Vector3(q.x, t.ground_at(q.x, q.y) + size * 0.12, q.y)))


static func _plants(veg: Dictionary, t: Terrain, ln: Line) -> void:
	var rnd := RandomNumberGenerator.new()
	rnd.seed = int(ln.p[0].x * 5.0 + ln.p[0].z * 11.0) + 3
	for i in ln.p.size() - 1:
		if ln.own[i] == 1:
			continue
		var r := reach(ln.p[i].z)
		if not ln.e[i].is_empty():
			r = [r[0], ln.e[i].get("steinsatz", r[1]), r[2], ln.e[i].get("straeucher", r[3]), ln.e[i].get("kraeuter", r[4])]
		var depth := minf(ln.depth(i), 9.0)
		var area := maxf(depth - 0.9, 0.0) * (ln.s[i + 1] - ln.s[i])
		for kind in 2:
			var want: float = area * float(r[3 + kind])
			for k in int(want + rnd.randf()):
				var d := rnd.randf_range(0.9, depth)
				if d < _bar(ln.at(i, 0.0)):
					continue
				var q := ln.at(i, d) + ln.o[i].orthogonal() * rnd.randf_range(-0.7, 0.7)
				var m := t.mask_at(q.x, q.y)
				if m.r + m.g + m.b + m.a > 0.15 or _works(q):
					continue
				var on_stone: bool = not is_nan(ln.foot[i]) and d > ln.foot[i] - 0.4 and d < ln.foot[i] + r[1] * 1.2
				# Gruppen statt gleichmäßiger Streuung
				var clump := 0.5 + 0.25 * (sin(q.x * 0.29 + sin(q.y * 0.21) * 1.9) + sin(q.y * 0.26 + sin(q.x * 0.17 + 2.0) * 2.3))
				if clump < rnd.randf() * 0.75 or (on_stone and rnd.randf() < 0.7):
					continue
				var model := ""
				var sc := 1.0
				if kind == 0:
					var u := rnd.randf()
					model = "weide_a" if d < 3.0 and u < 0.35 else ("strauch_a" if u < 0.6 else ("strauch_b" if u < 0.85 else "strauch_c"))
					sc = rnd.randf_range(0.45, 0.85) if r[0] < 2000.0 else rnd.randf_range(0.6, 1.15)
				else:
					model = "nessel_a" if rnd.randf() < 0.7 else "ampfer_a"
					sc = rnd.randf_range(0.7, 1.2)
				var c := Vector2i(floori(q.x / VEG_CELL), floori(q.y / VEG_CELL))
				if not veg.has(c):
					veg[c] = {}
				if not veg[c].has(model):
					veg[c][model] = []
				veg[c][model].append(Transform3D(Basis(Vector3.UP, rnd.randf() * TAU).scaled(Vector3(sc, sc * rnd.randf_range(0.85, 1.1), sc)),
					Vector3(q.x, t.ground_at(q.x, q.y) - 0.04, q.y)))


static func _wall(pens: Dictionary, cells: Dictionary, t: Terrain, w: Wall) -> void:
	## Quadermauer: senkrechte Fläche am Fuß der Rampe, Abdeckplatten, dahinter ein Streifen Boden bis zum gewachsenen Gelände
	var n := w.p.size()
	var face := PackedVector3Array()
	for i in n:
		face.append(Vector3(w.p[i].x + w.n[i].x * w.toe[i], 0, w.p[i].z + w.n[i].y * w.toe[i]))
	var s := 0.0
	var rows: Array = []
	var rs := PackedFloat32Array()
	var up := Vector3.UP
	for i in n - 1:
		var L := face[i].distance_to(face[i + 1])
		if L < 0.02:
			continue
		var tan := (face[i + 1] - face[i]) / L
		var o := Vector3(tan.z, 0, -tan.x)
		if o.dot(Vector3(w.n[i].x, 0, w.n[i].y)) < 0.0:
			o = -o
		var pn := BridgePen.at(pens, face[i])
		var low := minf(w.low[i], w.low[i + 1])
		var cut := 1.1 if w.under[i] + w.under[i + 1] > 0 else -0.04      # unter Brücken bleibt Platz für den Überbau
		var y0 := w.high[i] - cut
		var y1 := w.high[i + 1] - cut
		pn.base_y = low - 0.15
		pn.top_y = maxf(y0, y1) + 0.26
		pn.set_part(BridgeMasonry.K_WALL, 1.0, 0.0, 1.0)
		if minf(y0, y1) > low:
			pn.quad(face[i] + up * (w.low[i] - 0.7), face[i + 1] + up * (w.low[i + 1] - 0.7), face[i + 1] + up * y1, face[i] + up * y0, o, tan,
				Vector2(s, w.low[i] - 0.7), Vector2(s + L, w.low[i + 1] - 0.7), Vector2(s + L, y1), Vector2(s, y0))
			if i == 0 or i == n - 2:                    # Stirn an den freien Enden
				var e := face[i] if i == 0 else face[i + 1]
				var ye := y0 if i == 0 else y1
				var dir := -tan if i == 0 else tan
				var back := e - o * (w.toe[i] + 0.5)
				pn.quad(e + up * (low - 0.7), back + up * (low - 0.7), back + up * ye, e + up * ye, dir, o, Vector2(0, low - 0.7), Vector2(w.toe[i] + 0.5, low - 0.7),
					Vector2(w.toe[i] + 0.5, ye), Vector2(0, ye))
		if cut < 0.0:
			# Abdeckung: 0,50 m breit, 0,22 m stark, 5 cm Überstand, oben leicht zum Wasser geneigt
			pn.set_part(BridgeMasonry.K_SLAB, 1.0)
			var ia := Vector3(w.n[i].x, 0, w.n[i].y)
			var ib := Vector3(w.n[i + 1].x, 0, w.n[i + 1].y)
			var prof := [Vector2(-0.45, 0.0), Vector2(0.05, 0.0), Vector2(0.05, 0.17), Vector2(0.02, 0.20), Vector2(-0.45, 0.24), Vector2(-0.45, 0.0)]
			var v := 0.0
			for k in 5:
				var a: Vector2 = prof[k]
				var b: Vector2 = prof[k + 1]
				var dv := a.distance_to(b)
				var nn := (o * (b.y - a.y) + up * (a.x - b.x)).normalized()
				pn.quad(face[i] + ia * a.x + up * (y0 + a.y), face[i + 1] + ib * a.x + up * (y1 + a.y), face[i + 1] + ib * b.x + up * (y1 + b.y), face[i] + ia * b.x + up * (y0 + b.y),
					nn, tan, Vector2(s, v), Vector2(s + L, v), Vector2(s + L, v + dv), Vector2(s, v + dv))
				v += dv
		s += L
	_apron(cells, t, w)
	s = 0.0
	for i in n + 1:
		if i == n or w.under[i] > 0 or w.toe[i] < 0.4:
			if rows.size() > 1:
				_strip(cells, rows, rs)
			rows = []
			rs = PackedFloat32Array()
			continue
		var pts := PackedVector3Array()
		var uv := PackedVector2Array()
		var back := -1.4
		for f: float in [0.0, 0.5, 1.0]:
			var d := lerpf(w.toe[i] - 0.40, back, f)
			var q := Vector2(w.p[i].x, w.p[i].z) + w.n[i] * d
			var tan := w.n[i].orthogonal().normalized() * 0.75
			var g := t.ground_at(q.x, q.y)
			var g2 := maxf(g, maxf(t.ground_at(q.x + tan.x, q.y + tan.y), t.ground_at(q.x - tan.x, q.y - tan.y)))
			pts.append(Vector3(q.x, maxf(g2 + 0.04, w.high[i] + 0.06) if f < 1.0 else g - 0.05, q.y))
			uv.append(Vector2(f, -1.0))              # -1 = nur Bewuchs, kein Steinsatz
		rows.append([pts, uv])
		if i > 0:
			s += w.p[i].distance_to(w.p[i - 1])
		rs.append(s)


static func _apron(cells: Dictionary, t: Terrain, w: Wall) -> void:
	## Steinsatz vor dem Mauerfuß wie am Bienertgarten: Granitblöcke, rund 1,5 m breit. Er deckt zugleich die Zacken, die das
	## Raster vor jeder Mauer stehen lässt.
	const OUT: Array[float] = [-0.15, 0.45, 1.0, 1.5, 1.9]
	const UP: Array[float] = [0.75, 0.55, 0.32, 0.10, -0.12]
	var n := w.p.size()
	var lift: Array[PackedFloat32Array] = []
	for k in 4:
		var v := PackedFloat32Array()
		for i in n:
			var q := Vector2(w.p[i].x, w.p[i].z) + w.n[i] * (w.toe[i] + maxf(OUT[k], 0.1))
			var tan := w.n[i].orthogonal().normalized() * 0.6
			var g := maxf(t.ground_at(q.x, q.y), maxf(t.ground_at(q.x + tan.x, q.y + tan.y), t.ground_at(q.x - tan.x, q.y - tan.y)))
			v.append(maxf(w.low[i] + UP[k], g + 0.06))
		lift.append(_mean(_peak(v, 2), 2))          # mit kleinerem Umkreis schnitt das Mittel die Spitzen ab, der Boden stand in Zacken vor der Mauer
	var rows: Array = []
	var rs := PackedFloat32Array()
	var s := 0.0
	for i in n + 1:
		if i < n and i > 0:
			s += w.p[i].distance_to(w.p[i - 1])
		if i == n or w.high[i] - w.low[i] < 1.4:
			if rows.size() > 2:
				_strip(cells, rows, rs)
			rows = []
			rs = PackedFloat32Array()
			continue
		var pts := PackedVector3Array()
		var uv := PackedVector2Array()
		for k in range(4, -1, -1):
			var q := Vector2(w.p[i].x, w.p[i].z) + w.n[i] * (w.toe[i] + OUT[k])
			var y := lift[k][i] if k < 4 else t.ground_at(q.x, q.y) - 0.12
			pts.append(Vector3(q.x, minf(y, w.high[i] - 0.3), q.y))
			uv.append(Vector2(0.12 + UP[k], 9.0))
		rows.append([pts, uv])
		rs.append(s)


static func _solid(body: StaticBody3D, w: Wall) -> void:
	## Kollision: je geradem Abschnitt ein konvexer Körper aus Vorderfläche, Abdeckplatte und Hinterfüllung. Das Raster hat hier
	## nur eine Rampe, auf der man sonst durch die Mauer liefe und in den Bodenstreifen dahinter einsänke.
	var n := w.p.size()
	var i := 0
	while i < n - 1:
		var j := i + 1
		while j < n - 1 and w.under[j] == w.under[i] and _flat(w, i, j + 1):
			j += 1
		var pts := PackedVector3Array()
		var lap := (w.p[j] - w.p[i]).normalized() * 0.05       # Körper überlappen, sonst bleibt am Stoß ein Haarspalt
		for e: int in [i, j]:
			var o := Vector3(w.n[e].x, 0, w.n[e].y)
			var at := Vector3(w.p[e].x, 0, w.p[e].z) + (lap if e == j else -lap)
			var toe := w.toe[e]
			if w.under[i] > 0 or w.under[j] > 0:       # unter Brücken bleibt Platz für den Überbau
				var y := w.high[e] - 1.1
				if y < w.low[e]:
					continue
				for q: Vector2 in [Vector2(toe, w.low[e] - 0.6), Vector2(toe, y), Vector2(toe - 0.6, y), Vector2(toe - 0.6, w.low[e] - 0.6)]:
					pts.append(at + o * q.x + Vector3.UP * q.y)
				continue
			var y := w.high[e] + 0.04
			for q: Vector2 in [Vector2(toe, w.low[e] - 0.6), Vector2(toe + 0.03, y + 0.19), Vector2(toe - 0.45, y + 0.24), Vector2(minf(toe - 0.9, -1.2), y), Vector2(minf(toe - 0.9, -1.2), w.low[e] - 0.6)]:
				pts.append(at + o * q.x + Vector3.UP * q.y)
		if pts.size() >= 8:
			var sh := ConvexPolygonShape3D.new()
			sh.points = pts
			var cs := CollisionShape3D.new()
			cs.shape = sh
			body.add_child(cs)
		i = j


static func _flat(w: Wall, i: int, j: int) -> bool:
	## Liegen Mauerfuß und Krone zwischen i und j so gerade, dass ein Körper genügt? Höchstens 12 m, 6 cm Abweichung
	if (j - i) * STEP > 12.0:
		return false
	var a := Vector3(w.p[i].x + w.n[i].x * w.toe[i], w.high[i], w.p[i].z + w.n[i].y * w.toe[i])
	var b := Vector3(w.p[j].x + w.n[j].x * w.toe[j], w.high[j], w.p[j].z + w.n[j].y * w.toe[j])
	for k in range(i + 1, j):
		var q := Vector3(w.p[k].x + w.n[k].x * w.toe[k], w.high[k], w.p[k].z + w.n[k].y * w.toe[k])
		if q.distance_to(Geometry3D.get_closest_point_to_segment(q, a, b)) > 0.06:
			return false
	return true
