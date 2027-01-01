class_name RiverBank
extends RefCounted
## Uferstreifen der Elbe: Deckwerk aus Bruchsteinen mit nassem Saum, an steilen Stellen gepflasterte Böschung,
## lose Steine an der Wasserlinie und Wirbelschleppen hinter den Strompfeilern. Entsteht beim Laden aus den
## Wasserpolygonen (scripts/water.gd: shore) und dem Gelände; aufgerufen aus scripts/walls.gd.

const CELL := 72.0
const ROCK_CELL := 36.0
const QUAY_GAP := 9          # Querprofile (je 3,5 m)
# Querprofil: Abstand vom Ufer (negativ = im Wasser), Mindesthöhe über dem Spiegel, Aufmaß über dem Gelände
## Uferabschnitte, an denen ein eigenes Bauwerk ins Wasser reicht: Mitte, Richtung zum Fluss, Länge flussab, Länge flussauf, Tiefe ab der Mitte.
## Dort entsteht kein Deckwerk, beiderseits davon läuft die Steinschüttung bis an die Mauer.
const OPEN := [
	[Vector2(9674.5, 4842.7), Vector2(-0.6652, 0.7466), 43.0, 36.0, 60.0],       # Freitreppe am Wasserpalais Pillnitz, flussab bis vor die schmale Steintreppe
	[Vector2(9612.9, 4816.7), Vector2(-0.6652, 0.7466), 0.8, 0.8, 8.0],          # zweite schmale Steintreppe, 1,3 m breit (pillnitz.gd)
]
## Kiesstrand statt Schüttung und Pflaster: Wasserlinie flussab, am Ende auf die genannte Länge in das übliche Ufer übergehend.
## Pillnitz westlich der Steintreppe nach Foto vom Elbufer und Luftbild, dahinter Wiese. Die letzten 25 m sind angenommen
const BEACH := [
	[[Vector2(9631.5, 4831.6), Vector2(9625.4, 4828.9), Vector2(9623.0, 4825.3), Vector2(9615.4, 4818.8), Vector2(9607.8, 4812.4),
		Vector2(9599.5, 4806.6), Vector2(9591.8, 4800.2), Vector2(9584.2, 4793.7), Vector2(9568.9, 4780.8), Vector2(9550.0, 4765.0)], 8.0],
]
## Flache Pflastersteine am Wasser: Anfang, Ende des geschlossenen Stücks, Ende des lückigen Stücks, Breite, Oberkante, Richtung zum Land
const FLAGS := [
	[Vector2(9628.6, 4830.0), Vector2(9625.4, 4828.9), Vector2(9623.5, 4825.3), 1.5, -4.9, Vector2(0.6652, -0.7466)],
]
## Schüttung ohne Pflaster in diesen Abschnitten: Anfang und Ende an der Wasserlinie, Breite, Länge des Auslaufs am Ende
const RIPRAP := [
	[Vector2(9631.2, 4832.1), Vector2(9653.5, 4849.2), 2.2, 6.0],                # Pillnitz: von der Steintreppe bis zum Pfeiler der Freitreppe
]
## Strompfeiler gemauerter Brücken je Brücke: Richtung der Brückenachse, dann x, z, Länge samt Vorköpfen, Dicke am Fuß.
## Die Kartendaten führen sie als Teil der Bögen und nicht in der Pfeilerliste, deshalb fehlte ihnen Stau und
## Wirbelschleppe. In die Pfeilerliste gehören sie nicht, daraus baut roads.gd Standardpfeiler.
const STREAM := [
	[Vector2(0.4146, -0.9100), [620.9, -438.4, 34.0, 7.5], [638.7, -477.6, 34.0, 7.5], [658.0, -519.9, 39.0, 7.5]],      # Augustusbrücke
	[Vector2(0.5519, 0.8339), [1695.6, -750.9, 27.0, 4.6], [1715.9, -720.2, 29.0, 6.9], [1736.2, -689.6, 27.0, 4.6]],    # Albertbrücke
	[Vector2(0.9026, -0.4304), [107.6, -1143.7, 28.0, 6.8], [137.3, -1157.8, 27.0, 5.8], [167.1, -1171.6, 27.0, 5.8],
		[197.1, -1185.1, 27.0, 5.8]],                                                                                    # Marienbrücke (Straße)
	[Vector2(-0.2110, -0.9770), [1190.4, -409.6, 30.0, 5.8], [1177.5, -469.2, 30.0, 5.8]],                               # Königin-Carola-Brücke (Maße von carola.gd)
]
const WALL_JUMP := 1.9
const PROF := [[-2.6, -1.10, -9.0], [-0.7, -0.22, -9.0], [0.5, 0.10, 0.06], [1.7, 0.16, 0.10], [3.2, 0.16, 0.07], [4.6, 0.0, -0.16]]


static func build(parent: Node3D, terrain: Terrain, waters: Array, arches: Dictionary) -> void:
	var line := Water.center_line()
	var cells := {}
	var rocks := {}
	for i in waters.size():
		if not Water.is_elbe(waters[i], line):
			continue
		var segs: Array = []
		for s in Water.shore(waters, i):
			segs.append([Vector3(s[0].x, 0, s[0].y), Vector3(s[1].x, 0, s[1].y)])
		for chain: PackedVector3Array in BridgePen.chains(segs):
			for part: PackedVector3Array in _cut(chain):
				_strip(cells, rocks, terrain, waters[i], _resample(part, 3.5))
	_riprap(rocks, terrain)
	var flags := {}
	_flags(flags, terrain)
	var mat := _material()
	for c in cells:
		var b: Dictionary = cells[c]
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = b["v"]
		arr[Mesh.ARRAY_NORMAL] = b["n"]
		arr[Mesh.ARRAY_TEX_UV] = b["uv"]
		arr[Mesh.ARRAY_TEX_UV2] = b["uv2"]
		arr[Mesh.ARRAY_INDEX] = b["i"]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		Ladetakt.netz(arr)
		mesh.surface_set_material(0, mat)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 1400.0
		parent.add_child(mi)
	for c in rocks:
		for k in 3:
			var xs: Array = rocks[c][k]
			if xs.is_empty():
				continue
			var mm := MultiMesh.new()
			mm.mesh = _rock(k)
			RenderUtil.fill_multimesh(mm, xs)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = mat
			mi.visibility_range_end = 95.0
			mi.visibility_range_end_margin = 10.0
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			parent.add_child(mi)
	for c in flags:
		for k in 4:
			var xs: Array = flags[c][k]
			if xs.is_empty():
				continue
			var mm := MultiMesh.new()
			mm.mesh = block(k)
			RenderUtil.fill_multimesh(mm, xs)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = mat
			mi.visibility_range_end = 220.0
			mi.visibility_range_end_margin = 20.0
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			parent.add_child(mi)
	_wakes(parent, terrain, arches, line)


static func _material() -> Material:
	var m := TexLib.get_shared("river_bank")
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/river_bank.gdshader")
	sm.set_shader_parameter("rock_albedo", TexLib.texture("river_rocks", "albedo", 2048))
	sm.set_shader_parameter("rock_normal", TexLib.texture("river_rocks", "normal", 2048))
	sm.set_shader_parameter("rock_rough", TexLib.texture("river_rocks", "rough"))
	sm.set_shader_parameter("face_albedo", TexLib.texture("stone_face", "albedo"))
	sm.set_shader_parameter("face_normal", TexLib.texture("stone_face", "normal"))
	return TexLib.shared_material("river_bank", sm)


static func stream_material() -> Material:
	## Dieselben Steine an einem Bach: nasser Saum nach der Lage des Steins statt nach der Elbebene
	var m := TexLib.get_shared("stream_rock")
	if m != null:
		return m
	var sm := RenderUtil.kopie(_material())
	sm.set_shader_parameter("stream", true)
	return TexLib.shared_material("stream_rock", sm)


static func pebble_material() -> Material:
	## Kies auf den Bänken eines Bachs. Mit stream_material galt der Boden unter jedem Stein als Wasserspiegel: Kiesel von 6 bis 30 cm lagen
	## ganz im nassen Algensaum und wirkten schwarz, auch vier Meter über dem Wasser
	var m := TexLib.get_shared("stream_pebble")
	if m != null:
		return m
	var sm := RenderUtil.kopie(_material())
	sm.set_shader_parameter("dry", true)
	return TexLib.shared_material("stream_pebble", sm)


static func _resample(l: PackedVector3Array, step: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in l.size() - 1:
		var n := maxi(1, ceili(l[i].distance_to(l[i + 1]) / step))
		for k in n:
			out.append(l[i].lerp(l[i + 1], float(k) / n))
	out.append(l[l.size() - 1])
	return out


static func _cut(chain: PackedVector3Array) -> Array:
	## Uferlinie ohne die Abschnitte aus OPEN
	var parts: Array = [chain]
	for o: Array in OPEN:
		var c: Vector2 = o[0]
		var d: Vector2 = o[1]
		var next: Array = []
		for l: PackedVector3Array in parts:
			var box := Rect2(l[0].x, l[0].z, 0, 0)
			for p in l:
				box = box.expand(Vector2(p.x, p.z))
			if not box.grow(o[4]).has_point(c):
				next.append(l)
				continue
			# Ecken der Karte bleiben stehen, dazu kommen nur die Schnittpunkte. Vorher wurde ausgedünnt, was in 0,5 m Schritten zerlegt war:
			# Dabei fiel in Pillnitz eine flache Ecke weg, und das Ufer lag bis zu 0,7 m im Wasser
			var cur := PackedVector3Array()
			var last := l[0]
			for i in l.size():
				var to := l[mini(i + 1, l.size() - 1)]
				var n := maxi(1, ceili(l[i].distance_to(to) / 0.5))
				for k in n:
					var p := l[i].lerp(to, float(k) / n)
					var q := Vector2(p.x, p.z) - c
					if q.cross(d) > -float(o[2]) and q.cross(d) < o[3] and q.dot(d) > -5.0 and q.dot(d) < o[4]:
						if not cur.is_empty() and cur[-1] != last:
							cur.append(last)
						if cur.size() > 1:
							next.append(cur)
						cur = PackedVector3Array()
					elif k == 0 or cur.is_empty():
						cur.append(p)
					last = p
			if cur.size() > 1:
				next.append(cur)
		parts = next
	return parts


static func _quay_row(row: PackedVector3Array, lev: float) -> PackedVector3Array:
	## Streifen am Mauerfuß enden lassen
	for k in range(3, row.size()):
		row[k].y = lev - 1.2
	row[2].y = minf(row[2].y, lev + 0.12)
	return row


static func _wall_foot(terrain: Terrain, p: Vector3, o: Vector3) -> float:
	## Abstand des Mauerfußes vom Ufer, INF ohne Mauer: Das Gelände springt auf 1,5 m um fast 2 m, so steil ist keine Böschung
	var h := PackedFloat32Array()
	for k in 13:
		h.append(terrain.height_at(p.x + o.x * k * 0.5, p.z + o.z * k * 0.5, false))
	for k in 10:
		if h[k + 3] - h[k] > WALL_JUMP:
			return k * 0.5 + 0.5
	return INF


static func _stop_at_wall(row: PackedVector3Array, foot: float) -> PackedVector3Array:
	## Das Pflaster läuft mit der Neigung davor in die Mauer hinein, sonst wölbte es sich an ihr hoch
	for k in range(2, row.size()):
		if float(PROF[k][0]) > foot:
			var dx := float(PROF[k][0]) - float(PROF[k - 1][0])
			var fall := (row[k - 1].y - row[k - 2].y) / (float(PROF[k - 1][0]) - float(PROF[k - 2][0]))
			row[k].y = minf(row[k].y, row[k - 1].y + clampf(fall, 0.0, 0.3) * dx)
	return row


static func _riprap(rocks: Dictionary, terrain: Terrain) -> void:
	## Lose Blöcke entlang einer Linie auf dem Gelände, zum Ende hin seltener und kleiner
	for e: Array in RIPRAP:
		var a: Vector2 = e[0]
		var b: Vector2 = e[1]
		var mid := (a + b) * 0.5
		if maxf(absf(mid.x - terrain.center.x), absf(mid.y - terrain.center.y)) > terrain.world_size * 0.5:
			continue
		var rnd := RandomNumberGenerator.new()
		rnd.seed = int(a.x * 13.0 + a.y * 7.0)
		var side := (b - a).normalized().orthogonal()
		for i in int(a.distance_to(b) * float(e[2]) * 11.0):
			var f := rnd.randf()
			var fade := clampf((1.0 - f) * a.distance_to(b) / float(e[3]), 0.0, 1.0)
			if rnd.randf() > fade:
				continue
			var p := a.lerp(b, f) + side * (rnd.randf() + rnd.randf() - 1.0) * float(e[2]) * 0.6
			var sz := (0.11 + 0.20 * pow(rnd.randf(), 2.0)) * lerpf(0.6, 1.0, fade)
			var bs := Basis.from_euler(Vector3((rnd.randf() - 0.5) * 0.7, rnd.randf() * TAU, (rnd.randf() - 0.5) * 0.7)).scaled_local(Vector3(sz * rnd.randf_range(1.0, 1.6), sz * rnd.randf_range(0.6, 0.9), sz))
			var key := Vector2i(floori(p.x / ROCK_CELL), floori(p.y / ROCK_CELL))
			if not rocks.has(key):
				rocks[key] = [[], [], []]
			(rocks[key][rnd.randi() % 3] as Array).append(Transform3D(bs, Vector3(p.x, terrain.height_at(p.x, p.y, false) + sz * 0.25, p.y)))


static func _beach(p: Vector2) -> float:
	## 1 am Kiesstrand (BEACH), 0 sonst, dazwischen der Auslauf am Ende
	for e: Array in BEACH:
		var l: Array = e[0]
		var all := 0.0
		for i in l.size() - 1:
			all += (l[i] as Vector2).distance_to(l[i + 1])
		var best := 4.0                 # so weit darf die Uferlinie der Karte neben der gemessenen liegen
		var at := -1.0
		var run := 0.0
		for i in l.size() - 1:
			var q := Geometry2D.get_closest_point_to_segment(p, l[i], l[i + 1])
			if q.distance_to(p) < best:
				best = q.distance_to(p)
				at = run + (l[i] as Vector2).distance_to(q)
			run += (l[i] as Vector2).distance_to(l[i + 1])
		if at >= 0.0:
			return clampf((all - at) / float(e[1]), 0.0, 1.0)
	return 0.0


static func _flags(flags: Dictionary, terrain: Terrain) -> void:
	## Flache Steine in Reihen am Wasser, im zweiten Stück lückig, größer und verdreht
	for e: Array in FLAGS:
		var mid: Vector2 = e[1]
		if maxf(absf(mid.x - terrain.center.x), absf(mid.y - terrain.center.y)) > terrain.world_size * 0.5:
			continue
		var rnd := RandomNumberGenerator.new()
		rnd.seed = int(mid.x * 13.0 + mid.y * 7.0)
		for part in 2:
			var a: Vector2 = e[part]
			var b: Vector2 = e[part + 1]
			var d := (b - a).normalized()
			var side := d.orthogonal()
			if side.dot(e[5]) < 0.0:
				side = -side
			var big := 1.0 if part == 0 else 1.35
			for r in int(float(e[3]) / (0.40 * big)):
				var u := rnd.randf() * 0.4
				while u < a.distance_to(b):
					var w := rnd.randf_range(0.42, 0.66) * big
					var p := a + d * (u + w * 0.5) + side * ((r + 0.5) * 0.40 * big + rnd.randf_range(-0.03, 0.03) * big * big)
					u += w + 0.03
					if part == 1 and rnd.randf() < 0.5:
						continue
					var ground := terrain.height_at(p.x, p.y, false)
					var top := maxf(float(e[4]), ground + 0.03) if part == 0 else ground + rnd.randf_range(0.02, 0.10)
					var turn := rnd.randf_range(-0.05, 0.05) if part == 0 else rnd.randf() * TAU
					var tip := 0.03 if part == 0 else 0.10
					# Blockform: halbe Kantenlänge rund 0,76
					var bs := Basis(Vector3(d.x, 0.0, d.y), Vector3.UP, Vector3(d.x, 0.0, d.y).cross(Vector3.UP)) * Basis.from_euler(Vector3(rnd.randf_range(-tip, tip), turn, rnd.randf_range(-tip, tip)))
					bs = bs.scaled_local(Vector3(w * 0.64, 0.13 * big, 0.25 * big))
					var key := Vector2i(floori(p.x / ROCK_CELL), floori(p.y / ROCK_CELL))
					if not flags.has(key):
						flags[key] = [[], [], [], []]
					(flags[key][rnd.randi() % 4] as Array).append(Transform3D(bs, Vector3(p.x, top - 0.10 * big, p.y)))


static func _land_side(l: PackedVector3Array, side: PackedVector3Array, w: Dictionary) -> float:
	## 1, wenn side zum Land zeigt, -1, wenn zum Wasser, 0 unentschieden. Bis zu 40 Punkte stimmen ab: Eine einzelne Probe in der Mitte versagt, wo zwei Wasserflächen
	## aneinanderstoßen. In Pillnitz lag der Kiesstrand deshalb gespiegelt im Fluss
	var rings: Array = []
	for r: Array in w["rings"]:
		var ring := PackedVector2Array()
		for p: Array in r:
			ring.append(Vector2(p[0], p[1]))
		rings.append(ring)
	var votes := 0
	for i in range(0, l.size(), maxi(1, l.size() / 40)):
		for s: float in [1.0, -1.0]:
			var p := Vector2(l[i].x, l[i].z) + Vector2(side[i].x, side[i].z) * 0.4 * s
			if not Geometry2D.is_point_in_polygon(p, rings[0]):
				continue
			var island := false
			for k in range(1, rings.size()):
				island = island or Geometry2D.is_point_in_polygon(p, rings[k])
			if not island:
				votes += int(s)
	return -signf(votes)


static func _strip(cells: Dictionary, rocks: Dictionary, terrain: Terrain, w: Dictionary, l: PackedVector3Array) -> void:
	if l.size() < 2:
		return
	var side := BridgePen.miter(l, 1.0)
	var sg := _land_side(l, side, w)
	if sg == 0.0:                                   # beiderseits Wasser oder beiderseits Land: Das Gelände entscheidet
		var rise := 0.0
		for i in l.size():
			rise += terrain.height_at(l[i].x + side[i].x * 5.0, l[i].z + side[i].z * 5.0, false) - terrain.height_at(l[i].x - side[i].x * 5.0, l[i].z - side[i].z * 5.0, false)
		sg = -1.0 if rise < 0.0 else 1.0
	var rnd := RandomNumberGenerator.new()
	rnd.seed = int(l[0].x * 13.0 + l[0].z * 7.0)
	var m := PROF.size()
	var rows: Array = []
	var s := 0.0
	for i in l.size():
		var o := side[i] * sg
		if o.length() > 1.6:
			o = o.normalized() * 1.6
		var lev := Water.ELBE[0] * l[i].x + Water.ELBE[1] * l[i].z + Water.ELBE[2] - 0.05
		var row := PackedVector3Array()
		for q in PROF:
			# leicht unregelmäßige Kante, sonst wirkt das Ufer wie gezogen
			var x := float(q[0]) + (rnd.randf() - 0.5) * (0.5 if float(q[0]) > -1.0 else 0.0)
			var p := l[i] + o * x
			var y := lev + float(q[1])
			if float(q[0]) > 0.0:
				y = maxf(y, terrain.height_at(p.x, p.z, false) + float(q[2])) if float(q[2]) > 0.0 else terrain.height_at(p.x, p.z, false) + float(q[2])
			row.append(Vector3(p.x, y, p.z))
		# Kaimauer: Das Gelände springt gleich hinter der Uferlinie hoch. Dort endet der Streifen am Mauerfuß,
		# sonst läge das Deckwerk oben auf der Promenade.
		var quay := row[3].y - lev > 1.9
		var foot := INF
		if quay:
			row = _quay_row(row, lev)
		else:
			foot = _wall_foot(terrain, l[i], o)
			if foot < INF:
				row = _stop_at_wall(row, foot)
		# Pflasterböschung, wo das Ufer auf 3 m um mehr als 1,3 m steigt
		var steep := smoothstep(1.0, 1.6, row[4].y - lev)
		if steep > 0.0 and row[3].y > lev and foot == INF:
			# An steilen Böschungen ist das Geländenetz treppig und stach in Zacken durch das Pflaster: dort über dem
			# höchsten Punkt der Umgebung verlegen
			var t := Vector3(-o.z, 0, o.x).normalized()
			for k in range(2, PROF.size() - 1):
				var p := row[k]
				var hh := p.y
				for d: Vector3 in [o * 0.5, o * 1.0, t * 1.5, t * -1.5, o * 0.6 + t * 0.8, o * 0.6 - t * 0.8]:
					var near := terrain.height_at(p.x + d.x, p.z + d.z, false) + 0.10
					# ein Sprung ist die Krone einer Mauer nebenan, keine Zacke im Netz
					if near - p.y < d.length() + 0.25:
						hh = maxf(hh, near)
				row[k].y = lerpf(p.y, hh, steep)
		rows.append([row, s, lev, steep, quay, 0.0 if quay else _beach(Vector2(l[i].x, l[i].z))])
		if i < l.size() - 1:
			s += l[i].distance_to(l[i + 1])
	# Kurze Lücken in einer Kaimauer (Treppen, Rampen, Ungenauigkeit im Gelände) gehören zur Mauer, sonst ragt dort
	# ein einzelner Pflasterkeil davor aus dem Wasser
	var last := -1
	for i in rows.size():
		if not rows[i][4]:
			continue
		if last >= 0 and i - last > 1 and i - last <= QUAY_GAP:
			for k in range(last + 1, i):
				# Zeile neu zuweisen: gepackte Felder werden als Wert übergeben
				rows[k][0] = _quay_row(rows[k][0], rows[k][2])
				rows[k][3] = 0.0
		last = i
	for i in l.size() - 1:
		var key := Vector2i(floori(l[i].x / CELL), floori(l[i].z / CELL))
		var rkey := Vector2i(floori(l[i].x / ROCK_CELL), floori(l[i].z / ROCK_CELL))
		if not rocks.has(rkey):
			rocks[rkey] = [[], [], []]
		if not cells.has(key):
			cells[key] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "uv": PackedVector2Array(), "uv2": PackedVector2Array(), "i": PackedInt32Array()}
		var b: Dictionary = cells[key]
		var v: PackedVector3Array = b["v"]
		var n: PackedVector3Array = b["n"]
		var uv: PackedVector2Array = b["uv"]
		var uv2: PackedVector2Array = b["uv2"]
		var ix: PackedInt32Array = b["i"]
		var base := v.size()
		for e in 2:
			var r: Array = rows[i + e]
			var row: PackedVector3Array = r[0]
			var prev: PackedVector3Array = rows[maxi(i + e - 1, 0)][0]
			var nxt: PackedVector3Array = rows[mini(i + e + 1, rows.size() - 1)][0]
			for k in m:
				var du := row[mini(k + 1, m - 1)] - row[maxi(k - 1, 0)]
				var nn := du.cross(nxt[k] - prev[k])
				nn = nn.normalized() if nn.length_squared() > 1e-8 else Vector3.UP
				v.append(row[k])
				n.append(nn if nn.y > 0.0 else -nn)
				uv.append(Vector2(r[1], PROF[k][0]))
				# Anteil Pflaster, am Kiesstrand negativ
				uv2.append(Vector2(row[k].y - float(r[2]), -float(r[5]) if float(r[5]) > 0.0 else float(r[3])))
		for k in m - 1:
			for t: Array in [[k, k + 1, m + k + 1], [k, m + k + 1, m + k]]:
				var a := v[base + t[0]]
				var up := (v[base + t[1]] - a).cross(v[base + t[2]] - a).y
				if up > 0.0:
					ix.append_array([base + t[0], base + t[2], base + t[1]])
				else:
					ix.append_array([base + t[0], base + t[1], base + t[2]])
		# lose Steine beiderseits der Wasserlinie, weniger auf Pflaster
		# (Schüttung: grobe Blöcke dicht an der Wasserlinie, nach oben kleiner und seltener)
		var sand := float(rows[i][5])
		var cnt := int(lerpf(lerpf(42.0, 4.0, float(rows[i][3])), 5.0, sand) + rnd.randf())
		var A: PackedVector3Array = rows[i][0]
		var B: PackedVector3Array = rows[i + 1][0]
		for q in cnt:
			var f := rnd.randf()
			# Lage quer: 0 = Uferlinie im Wasser, 1 = 1,7 m landeinwärts; Häufung an der Wasserlinie
			var g := (rnd.randf() + rnd.randf() + rnd.randf()) / 3.0
			var kk := 1 if g < 0.55 else 2
			var h := g / 0.55 if kk == 1 else (g - 0.55) / 0.45
			var p := A[kk].lerp(B[kk], f).lerp(A[kk + 1].lerp(B[kk + 1], f), h)
			var sz := (0.05 + 0.20 * pow(rnd.randf(), 2.4)) * lerpf(1.0, 0.65, float(kk - 1) * h) * lerpf(1.0, 0.7, sand)
			var bs := Basis.from_euler(Vector3((rnd.randf() - 0.5) * 0.7, rnd.randf() * TAU, (rnd.randf() - 0.5) * 0.7)).scaled_local(Vector3(sz * rnd.randf_range(1.0, 1.6), sz * rnd.randf_range(0.55, 0.9), sz))
			(rocks[rkey][rnd.randi() % 3] as Array).append(Transform3D(bs, p + Vector3(0, sz * 0.10, 0)))


static var _rocks := {}
static var _lock := Mutex.new()


static func _rock(k: int) -> Mesh:
	_lock.lock()
	if not _rocks.has(k):
		_rocks[k] = _make_rock(k)
	var m: Mesh = _rocks[k]
	_lock.unlock()
	return m


static var _block_meshes: Array = [null, null, null, null]


static func block(k: int) -> Mesh:
	## Gebrochener Steinblock in vier Formen (Bienertwehr, Blockreihe an der Weißeritz)
	_lock.lock()
	if _block_meshes[k] == null:
		_block_meshes[k] = _make_block(k)
	_lock.unlock()
	return _block_meshes[k]


static func _make_block(k: int) -> Mesh:
	## Schnittmenge aus sechs verkippten Seiten, abgeschlagenen Ecken und gebrochenen Kanten: ebene Bruchflächen wie auf den Fotos,
	## die unterteilte Kugel aus _make_rock wirkte in dieser Größe wie ein Kiesel
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 131 + k * 7
	var cuts: Array[Plane] = []
	for a: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD]:
		var tilt := Vector3(rnd.randf_range(-0.24, 0.24), rnd.randf_range(-0.24, 0.24), rnd.randf_range(-0.24, 0.24))
		cuts.append(Plane((a + tilt).normalized(), rnd.randf_range(0.66, 0.86)))
	for i in 6:
		for j in range(i + 1, 6):
			var sum := cuts[i].normal + cuts[j].normal
			if cuts[i].normal.dot(cuts[j].normal) < -0.6:
				continue                             # gegenüberliegende Seiten
			cuts.append(Plane(sum.normalized(), (cuts[i].d + cuts[j].d) / sum.length() - rnd.randf_range(0.015, 0.06)))
	for i in 5:
		var c := Vector3(1.0 if rnd.randf() < 0.5 else -1.0, 1.0 if rnd.randf() < 0.6 else -1.0, 1.0 if rnd.randf() < 0.5 else -1.0)
		c = Vector3(c.x * rnd.randf_range(0.5, 1.0), c.y * rnd.randf_range(0.4, 1.0), c.z * rnd.randf_range(0.5, 1.0)).normalized()
		cuts.append(Plane(c, rnd.randf_range(0.84, 1.02)))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in cuts.size():
		var n := cuts[i].normal
		var u := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized() * 4.0
		var v := n.cross(u.normalized()) * 4.0
		var c := n * cuts[i].d
		var poly := PackedVector3Array([c - u - v, c + u - v, c + u + v, c - u + v])
		for j in cuts.size():
			if j != i and not poly.is_empty():
				poly = _halve(poly, cuts[j])
		for q in range(1, poly.size() - 1):
			var tri := [poly[0], poly[q], poly[q + 1]]
			var w: Vector3 = (tri[2] - tri[0]).cross(tri[1] - tri[0])
			if w.length() < 1e-6:
				continue
			if w.dot(n) < 0.0:
				tri = [poly[0], poly[q + 1], poly[q]]
			for p: Vector3 in tri:
				st.set_normal((n * 0.88 + p.normalized() * 0.12).normalized())
				st.set_uv(Vector2(0, 9.0))           # UV.y = 9 kennzeichnet lose Steine
				st.set_uv2(Vector2(0, 0))
				st.add_vertex(p)
	return st.commit()


static func _halve(poly: PackedVector3Array, cut: Plane) -> PackedVector3Array:
	## Teil des Vielecks unter der Ebene
	var out := PackedVector3Array()
	for i in poly.size():
		var a := poly[i]
		var b := poly[(i + 1) % poly.size()]
		var da := cut.distance_to(a)
		var db := cut.distance_to(b)
		if da <= 0.0:
			out.append(a)
		if (da < 0.0 and db > 0.0) or (da > 0.0 and db < 0.0):
			out.append(a.lerp(b, da / (da - db)))
	return out


static func _make_rock(k: int) -> Mesh:
	## Bruchstein: unterteiltes Oktaeder, durch Schnittebenen abgeflacht (kantig, nicht kieselrund)
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 71 + k
	var cuts: Array = []
	for i in 15:
		var d := Vector3(rnd.randfn(), rnd.randfn(), rnd.randfn()).normalized()
		cuts.append([d, rnd.randf_range(0.55, 0.84)])
	var tri: Array = []
	var o := [Vector3.RIGHT, Vector3.BACK, Vector3.LEFT, Vector3.FORWARD]
	for i in 4:
		tri.append([o[i], Vector3.UP, o[(i + 1) % 4]])
		tri.append([o[(i + 1) % 4], Vector3.DOWN, o[i]])
	for step in 2:
		var nx: Array = []
		for t in tri:
			var a: Vector3 = ((t[0] + t[1]) * 0.5).normalized()
			var b: Vector3 = ((t[1] + t[2]) * 0.5).normalized()
			var c: Vector3 = ((t[2] + t[0]) * 0.5).normalized()
			nx.append_array([[t[0], a, c], [a, t[1], b], [c, b, t[2]], [a, b, c]])
		tri = nx
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for t in tri:
		var q: Array = []
		for p: Vector3 in t:
			var r := 1.0
			for c in cuts:
				var dt := p.dot(c[0])
				if dt > 0.01:
					r = minf(r, float(c[1]) / dt)
			q.append(p * r)
		var nn: Vector3 = (q[2] - q[0]).cross(q[1] - q[0]).normalized()
		if nn.dot(q[0] + q[1] + q[2]) < 0.0:
			nn = -nn
			var x: Vector3 = q[1]
			q[1] = q[2]
			q[2] = x
		for p: Vector3 in q:
			st.set_normal((nn * 0.6 + p.normalized() * 0.4).normalized())
			st.set_uv(Vector2(0, 9.0))              # UV.y = 9 kennzeichnet lose Steine
			st.set_uv2(Vector2(0, 0))
			st.add_vertex(p)
	return st.commit()


static func _wakes(parent: Node3D, terrain: Terrain, arches: Dictionary, line: PackedVector2Array) -> void:
	## Stau an der Vorlage und Wirbelschleppe hinter jedem Strompfeiler
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cnt := 0
	var own: Array = []
	for br: Array in STREAM:
		for p: Array in br.slice(1):
			if maxf(absf(float(p[0]) - terrain.center.x), absf(float(p[1]) - terrain.center.y)) <= terrain.world_size * 0.5:
				own.append([p[0], p[1], 0.0, p[2], 0.0, 0.0, p[3], br[0]])
	for pr: Array in own + arches.get("piers", []) + arches.get("gpiers", []):
		var c := Vector2(pr[0], pr[1])
		var ey := Water.ELBE[0] * c.x + Water.ELBE[1] * c.y + Water.ELBE[2] - 0.05
		var nl := Water._near_line(c, line)
		var g := terrain.height_at(c.x, c.y, false)
		# eigene Liste: steht geprüft im Wasser, das Raster hat dort Kartenpegel oder alte Baugruben
		if nl.x > 100.0 or (pr.size() < 8 and absf(g - ey) > 0.45):
			continue
		var f := Vector2(nl.y, nl.z)
		if pr.size() > 7:
			# entlang der Pfeilerflanke: Schon 6 Grad Abweichung zur Fahrwassermitte ließen den Schaum durch den Vorkopf laufen
			var side := (pr[7] as Vector2).orthogonal()
			f = side * signf(side.dot(f))
		var half := float(pr[3]) * 0.5
		var th := (float(pr[6]) if pr.size() > 6 else 2.4) * 0.5 + 0.5
		var x := Vector2(-f.y, f.x)
		var start := c - f * (half + 1.6)
		var len := half * 2.0 + 30.0
		for k in 10:
			for j in 2:
				var a0 := float(k) / 10.0
				var a1 := float(k + 1) / 10.0
				var s0 := -1.0 if j == 0 else 0.0
				var q := [[a0, s0], [a1, s0], [a1, s0 + 1.0], [a0, s0], [a1, s0 + 1.0], [a0, s0 + 1.0]]
				for e in q:
					var wd := th + 0.9 + float(e[0]) * 3.2
					var p := start + f * len * float(e[0]) + x * wd * float(e[1])
					st.set_normal(Vector3.UP)
					st.set_uv(Vector2(float(e[0]) * len, float(e[1]) * wd))
					st.set_uv2(Vector2(half * 2.0 + 1.6, th))
					# die Elbe fließt hier bei Mittelwasser ruhig: nur dünne Schaumfäden
					st.set_color(Color(f.x * 0.5 + 0.5, f.y * 0.5 + 0.5, float(e[0]), 0.42))
					st.add_vertex(Vector3(p.x, ey + 0.025, p.y))
		cnt += 1
	if cnt == 0:
		return
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	Ladetakt.menge(Ladetakt.NETZ * 2)
	mi.material_override = wake_material()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	parent.add_child(mi)


static func wake_material() -> Material:
	var m := TexLib.get_shared("water_wake")
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/water_wake.gdshader")
	sm.render_priority = 1                       # nach dem Wasser zeichnen (beide im transparenten Durchgang)
	sm.set_shader_parameter("ripple_tex", load("res://assets/water/waves_ripple.png"))
	return TexLib.shared_material("water_wake", sm)


static func wet_areas(waters: Array) -> Array:
	## Stehendes Wasser und Elbe als Prüfflächen [Umriss und Löcher, Rahmen, Pegel, Elbe?]. Bäche fehlen: Ihr Pegel in den
	## Kartendaten liegt zu hoch (stream_level.gd), trockene Böschungen gälten sonst als überflutet.
	var out: Array = []
	var stream := StreamLevel.candidates(waters)
	var line := Water.center_line()
	for i in waters.size():
		if stream.has(i) or (waters[i]["tris"] as Array).size() < 3:
			continue
		var rings: Array[PackedVector2Array] = []
		for r: Array in waters[i]["rings"]:
			var l := PackedVector2Array()
			for p: Array in r:
				l.append(Vector2(p[0], p[1]))
			rings.append(l)
		var bb := Rect2(rings[0][0], Vector2.ZERO)
		for p in rings[0]:
			bb = bb.expand(p)
		out.append([rings, bb, float(waters[i]["level"]), Water.is_elbe(waters[i], line)])
	return out


static func is_wet(areas: Array, p: Vector2, ground: float, river_only := false) -> bool:
	## Steht hier Wasser über dem Boden? Dämme und Inseln, die der Umriss überdeckt, zählen nicht.
	for a: Array in areas:
		if (river_only and not a[3]) or ground > float(a[2]) + 0.15 or not (a[1] as Rect2).has_point(p):
			continue
		var rings: Array[PackedVector2Array] = a[0]
		if not Geometry2D.is_point_in_polygon(p, rings[0]):
			continue
		var hole := false
		for k in range(1, rings.size()):
			hole = hole or Geometry2D.is_point_in_polygon(p, rings[k])
		if not hole:
			return true
	return false


static func clear_furniture(terrain: Terrain, city: Dictionary, areas: Array) -> int:
	## Möblierung im Wasser entfernen, bevor sie gebaut wird. In den Kartendaten stehen noch die Bauzäune der
	## Sanierung auf der Augustusbrücke (beendet 2021): Auf Geländehöhe gesetzt, ergaben sie eine Pfostenreihe im Fluss
	## und auf den Elbwiesen unter den Bögen. Denkmäler nur in der Elbe, in Teichen und Becken gehören sie ins Wasser.
	var life: Dictionary = city.get("life", {})
	var gone := 0
	for key: String in ["furniture", "monuments"]:
		var list: Array = life.get(key, [])
		var keep: Array = []
		for f: Array in list:
			var p := Vector2(f[1], f[2])
			var q := p - Vector2(BridgeMasonry.AUG_AXIS[0], BridgeMasonry.AUG_AXIS[1])
			var axis := Vector2(BridgeMasonry.AUG_AXIS[2], BridgeMasonry.AUG_AXIS[3])
			if String(f[0]) == "construction_fence" and absf(q.dot(axis)) < 215.0 and absf(q.cross(axis)) < 14.0:
				continue
			if not is_wet(areas, p, terrain.height_at(p.x, p.y, false), key == "monuments"):
				keep.append(f)
		if keep.size() < list.size():
			gone += list.size() - keep.size()
			life[key] = keep
	return gone
