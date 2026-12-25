class_name CurbLines
extends RefCounted
## Bordsteinlinien einer Kachel aus den Fahrbahnachsen (Vektordaten), nicht aus der Bodenmaske.
##
## Die Maske ist ein hartes 0,5-m-Raster: jede schräge Fahrbahnkante ist darin eine Treppe mit bis zu 10 m langen
## Stufen, und jede Glättung macht daraus nur eine Welle. Die Pipeline rastert Fahrbahnen als Achse ± halbe Breite mit
## runden Enden; derselbe Umriss lässt sich hier exakt bilden: beide Randlinien jeder Straße, davon bleibt übrig, was in
## keiner anderen Fahrbahn liegt. Ergebnis: durchgehende Linien, Straßenecken ausgerundet, Gehweg auf der Seite `n`.
##
## Je Linie ein Dictionary: p (PackedVector2Array x/z), n (PackedVector2Array, Einheitsvektor zum Gehweg),
## y (Fahrbahnhöhe), h (Anschlag in m, an Übergängen abgesenkt), d (Tiefe des Gehwegs bis zur nächsten Fahrbahn/Gleis,
## höchstens APRON), isl (1 = Insel: auf der anderen Seite liegt wieder Fahrbahn), closed.

const Parallel := preload("res://scripts/parallel.gd")
const HASH := 10.0
const STEP := 2.0            # Abtastung der Ränder (Schnittpunkte werden danach eingeschachtelt)
const APRON := 3.0           # Breite des angehobenen Gehwegstreifens
const H_CURB := 0.11         # Regelanschlag Dresden: 10 bis 12 cm
const H_LOW := 0.03          # abgesenkt (Übergänge)
const R_CORNER := 4.0        # Ausrundung der Straßenecken (Schenkellänge)
const NO_CURB := ["motorway", "motorway_link", "trunk_link", "track"]

var _grid := {}                       # Rasterzelle -> Segmente als Zahlenfolge zu je SEG Werten
var _mask: PackedByteArray            # Bodenmaske RGBA (Stufe 0)
var _mw := 0
var _x0 := 0.0
var _z0 := 0.0
var _px := 2.0                        # Pixel je Meter
var _cross := {}
var _ter: Terrain


static func make(ter: Terrain, s0: Image, city: Dictionary) -> Array:
	## s0: Bodenmaske RGBA8 ohne Mipmaps; ausgerundete Ecken werden darin nachgezogen
	var c := CurbLines.new()
	c._setup(ter, s0)
	var res := c._run(city)
	c._store(s0)
	return res


static func shift(lines: Array, rings: Array) -> void:
	## Bordlinien an den Rand der Ringe aus city["_fahrbahn"] rücken (Terrain._paint_lanes): Punkte im Ring wandern entlang ihrer
	## Normalen zum Gehweg hin, bis sie ihn verlassen. Höhe und Tiefe des Gehwegs bleiben
	for ring: PackedVector2Array in rings:
		var box := Rect2(ring[0], Vector2.ZERO)
		for q in ring:
			box = box.expand(q)
		for c: Dictionary in lines:
			var p: PackedVector2Array = c["p"]
			var neu := {"p": PackedVector2Array(), "n": PackedVector2Array(), "y": PackedFloat32Array(), "h": PackedFloat32Array(),
				"d": PackedFloat32Array(), "isl": PackedByteArray()}
			var bewegt := {}
			for i in p.size():
				# Lange Abschnitte teilen, sonst folgt die Linie den Ecken des Rings nicht
				var n := 1
				if i < p.size() - 1 and box.intersects(Rect2(p[i], Vector2.ZERO).expand(p[i + 1]), true):
					n = maxi(1, ceili(p[i].distance_to(p[i + 1]) / 0.5))
				for k in n:
					if i < p.size() - 1:
						_mix(neu, c, i, float(k) / n)
					else:
						_mix(neu, c, i - 1, 1.0)
					var at: int = neu["p"].size() - 1
					var a: Vector2 = neu["p"][at]
					if not Geometry2D.is_point_in_polygon(a, ring):
						continue
					var weit := INF
					for j in ring.size():
						var x: Variant = Geometry2D.segment_intersects_segment(a, a + (neu["n"][at] as Vector2) * 5.0, ring[j], ring[(j + 1) % ring.size()])
						if x != null:
							weit = minf(weit, a.distance_to(x))
					if weit < 5.0:
						neu["p"][at] = a + (neu["n"][at] as Vector2) * weit
						bewegt[at] = true
			if bewegt.is_empty():
				continue
			var q: PackedVector2Array = neu["p"]
			for at: int in bewegt:
				# Normale aus der neuen Lage, auf derselben Seite wie vorher
				var t := (q[mini(at + 1, q.size() - 1)] - q[maxi(at - 1, 0)]).normalized()
				if t != Vector2.ZERO:
					var m := Vector2(-t.y, t.x)
					neu["n"][at] = m if m.dot(neu["n"][at]) > 0.0 else -m
			for k: String in neu:
				c[k] = neu[k]


static func cut(lines: Array, rings: Array) -> Array:
	## Linien ohne die Stücke in den Ringen (Weltmeter). Dort bringt ein Modell seinen Bordstein samt Belag selbst mit, siehe
	## city["_ohne_bord"] in Terrain._make_street. Die Enden behalten ihre Höhe, weil der Bord des Modells anschließt
	for ring: PackedVector2Array in rings:
		var box := Rect2(ring[0], Vector2.ZERO)
		for q in ring:
			box = box.expand(q)
		var res: Array = []
		for c: Dictionary in lines:
			var p: PackedVector2Array = c["p"]
			var ganz := true                           # kein Stück liegt im Ring
			var teile: Array = []
			var teil := {}
			for i in p.size() - 1:
				var a := p[i]
				var b := p[i + 1]
				var ts := [0.0, 1.0]                   # Schnitte mit dem Ring auf dem Abschnitt
				if box.intersects(Rect2(a, Vector2.ZERO).expand(b), true):
					for k in ring.size():
						var x: Variant = Geometry2D.segment_intersects_segment(a, b, ring[k], ring[(k + 1) % ring.size()])
						if x != null:
							ts.append(clampf(a.distance_to(x) / maxf(a.distance_to(b), 0.001), 0.0, 1.0))
					ts.sort()
				for k in ts.size() - 1:
					if ts[k + 1] - ts[k] < 1e-4:
						continue
					if Geometry2D.is_point_in_polygon(a.lerp(b, (ts[k] + ts[k + 1]) * 0.5), ring):
						ganz = false
						teil = {}
						continue
					if teil.is_empty():
						teil = {"p": PackedVector2Array(), "n": PackedVector2Array(), "y": PackedFloat32Array(), "h": PackedFloat32Array(),
							"d": PackedFloat32Array(), "isl": PackedByteArray(), "closed": false}
						teile.append(teil)
						_mix(teil, c, i, ts[k])
					_mix(teil, c, i, ts[k + 1])
			if ganz:
				res.append(c)
			else:
				res.append_array(teile)
		lines = res
	return lines


static func _mix(to: Dictionary, c: Dictionary, i: int, f: float) -> void:
	## Punkt bei f (0 bis 1) zwischen den Punkten i und i + 1 der Linie c anhängen
	to["p"].append((c["p"][i] as Vector2).lerp(c["p"][i + 1], f))
	to["n"].append((c["n"][i] as Vector2).lerp(c["n"][i + 1], f).normalized())
	for k: String in ["y", "h", "d"]:
		to[k].append(lerpf(c[k][i], c[k][i + 1], f))
	to["isl"].append(c["isl"][i if f < 0.5 else i + 1])


func _store(s0: Image) -> void:
	if painted:
		s0.set_data(s0.get_width(), s0.get_height(), false, s0.get_format(), _mask)


func _setup(ter: Terrain, s0: Image) -> void:
	_ter = ter
	_mw = s0.get_width()
	_px = float(_mw) / ter.world_size
	_x0 = ter.center.x - ter.world_size * 0.5
	_z0 = ter.center.y - ter.world_size * 0.5
	_mask = s0.get_data()


func _run(city: Dictionary) -> Array:
	for r in city.get("roads", []):
		_add_road(r)
	for q in city.get("crossings", []):
		# in alle neun Zellen ringsum: beim Nachschlagen (je Meter Bordstein) genügt dann eine
		var k := Vector2i(floori(float(q[0]) / 12.0), floori(float(q[1]) / 12.0))
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				var kk := k + Vector2i(dx, dz)
				if not _cross.has(kk):
					_cross[kk] = PackedVector2Array()
				_cross[kk].append(Vector2(float(q[0]), float(q[1])))
	var rs: Array = []
	for r in city.get("roads", []):
		if not (bool(r["bridge"]) or String(r["cls"]) in NO_CURB):
			rs.append(r)
	var chains := _join(Parallel.collect(rs, _outline))
	Parallel.each(chains, func run_1(c: Dictionary, _i: int) -> void: _round_corners(c))
	# Erst alle Ecken nachziehen, dann messen: So hängt keine Linie davon ab, welche andere vor ihr an der Reihe war
	for c: Dictionary in chains:
		corners.append_array(c.get("ecken", PackedVector2Array()))
	paint_corners(corners)
	return Parallel.collect(chains, _finish)


const SEG := 7                # ax, az, dx, dz, 1/Länge², (halbe Breite − 2 cm)², y


func _add_road(r: Dictionary) -> void:
	var pts: Array = r["pts"]
	var hw := float(r["width"]) * 0.5
	var hi := maxf(hw - 0.02, 0.0)
	for i in pts.size() - 1:
		var a: Array = pts[i]
		var b: Array = pts[i + 1]
		var ax := float(a[0])
		var az := float(a[1])
		var dx := float(b[0]) - ax
		var dz := float(b[1]) - az
		var l2 := dx * dx + dz * dz
		var seg := PackedFloat32Array([ax, az, dx, dz, 1.0 / l2 if l2 > 1e-6 else 0.0, hi * hi, (float(a[2]) + float(b[2])) * 0.5])
		# lange schräge Abschnitte stückweise eintragen: ihr umschließendes Rechteck wäre fast leer
		var L := sqrt(l2)
		var k := maxi(1, int(ceil(L / HASH)))
		var done := {}
		for j in k:
			var x0 := ax + dx * float(j) / float(k)
			var z0 := az + dz * float(j) / float(k)
			var x1 := x0 + dx / float(k)
			var z1 := z0 + dz / float(k)
			for gz in range(floori((minf(z0, z1) - hw) / HASH), floori((maxf(z0, z1) + hw) / HASH) + 1):
				for gx in range(floori((minf(x0, x1) - hw) / HASH), floori((maxf(x0, x1) + hw) / HASH) + 1):
					var key := Vector2i(gx, gz)
					if done.has(key):
						continue
					done[key] = true
					if not _grid.has(key):
						_grid[key] = PackedFloat32Array()
					_grid[key].append_array(seg)


func _inside(x: float, z: float, y: float) -> bool:
	## liegt der Punkt in einer Fahrbahn auf gleicher Höhe? (eigener Rand: 2 cm Spiel)
	var lst = _grid.get(Vector2i(floori(x / HASH), floori(z / HASH)))
	if lst == null:
		return false
	var s: PackedFloat32Array = lst
	for o in range(0, s.size(), SEG):
		var dx := s[o + 2]
		var dz := s[o + 3]
		var px := x - s[o]
		var pz := z - s[o + 1]
		var t := (px * dx + pz * dz) * s[o + 4]
		if t > 0.0:
			if t > 1.0:
				t = 1.0
			px -= dx * t
			pz -= dz * t
		if px * px + pz * pz < s[o + 5] and absf(s[o + 6] - y) < 2.5:
			return true
	return false


func _m(x: float, z: float, ch: int) -> int:
	var px := int((x - _x0) * _px)
	var pz := int((z - _z0) * _px)
	if px < 0 or pz < 0 or px >= _mw or pz >= _mw:
		return 0
	return _mask[(pz * _mw + px) * 4 + ch]


func _outline(r: Dictionary, runs: Array) -> void:
	## Umriss (linker Rand vor, Kappe, rechter Rand zurück, Kappe); Fahrbahn liegt immer rechts der Laufrichtung
	var pts: Array = r["pts"]
	var hw := float(r["width"]) * 0.5
	var ax := PackedVector2Array()
	var ay := PackedFloat32Array()
	for q in pts:
		var v := Vector2(float(q[0]), float(q[1]))
		if ax.is_empty() or v.distance_to(ax[ax.size() - 1]) > 0.05:
			ax.append(v)
			ay.append(float(q[2]))
	if ax.size() < 2:
		return
	var low := 0.6 if String(r["cls"]) == "service" else 1.0
	var P := PackedVector2Array()      # Randpunkte
	var N := PackedVector2Array()      # Außennormale
	var Y := PackedFloat32Array()
	var m := ax.size()
	for pass_ in 2:
		for i in m - 1:
			var i0 := i if pass_ == 0 else m - 1 - i
			var i1 := i0 + 1 if pass_ == 0 else i0 - 1
			var t := (ax[i1] - ax[i0]).normalized()
			var n := Vector2(t.y, -t.x)             # links der Laufrichtung (x Ost, z Süd)
			if i > 0:
				_arc(P, N, Y, ax[i0], ay[i0], hw, N[N.size() - 1], n)
			var L := ax[i0].distance_to(ax[i1])
			var k := maxi(1, int(ceil(L / STEP)))
			for j in k + 1:
				var f := float(j) / float(k)
				P.append(ax[i0].lerp(ax[i1], f) + n * hw)
				N.append(n)
				Y.append(lerpf(ay[i0], ay[i1], f))
		var e := m - 1 if pass_ == 0 else 0
		_arc(P, N, Y, ax[e], ay[e], hw, N[N.size() - 1], -N[N.size() - 1], true)
	P.append(P[0])
	N.append(N[0])
	Y.append(Y[0])
	# sichtbare Abschnitte (in keiner anderen Fahrbahn), Übergänge auf 1 cm eingeschachtelt
	var cur := {}
	var was := false
	for i in P.size():
		var vis := not _inside(P[i].x, P[i].y, Y[i])
		if i > 0 and vis != was:
			var a := 0.0
			var b := 1.0
			for _it in 8:
				var f := (a + b) * 0.5
				var q := P[i - 1].lerp(P[i], f)
				if (not _inside(q.x, q.y, Y[i])) == was:
					a = f
				else:
					b = f
			var f2 := b if vis else a
			var q2 := P[i - 1].lerp(P[i], f2)
			var y2 := lerpf(Y[i - 1], Y[i], f2)
			var n2 := N[i - 1].lerp(N[i], f2).normalized()
			if vis:
				cur = _new_run(low)
				_push(cur, q2, n2, y2)
			else:
				_push(cur, q2, n2, y2)
				runs.append(cur)
				cur = {}
		if vis:
			if cur.is_empty():
				cur = _new_run(low)
			_push(cur, P[i], N[i], Y[i])
		was = vis
	if not cur.is_empty():
		runs.append(cur)


func _new_run(low: float) -> Dictionary:
	return {"p": PackedVector2Array(), "n": PackedVector2Array(), "y": PackedFloat32Array(), "low": PackedFloat32Array(), "l": low}


func _push(c: Dictionary, p: Vector2, n: Vector2, y: float) -> void:
	var pp: PackedVector2Array = c["p"]
	if not pp.is_empty() and pp[pp.size() - 1].distance_squared_to(p) < 1e-4:
		return
	c["p"].append(p)
	c["n"].append(n)
	c["y"].append(y)
	c["low"].append(c["l"])


func _arc(P: PackedVector2Array, N: PackedVector2Array, Y: PackedFloat32Array, c: Vector2, y: float, r: float, n0: Vector2, n1: Vector2, cap := false) -> void:
	## Bogen um c von Normale n0 nach n1 (Außenseite eines Knicks oder halbkreisförmige Kappe)
	var a := n0.angle_to(n1)
	if cap:
		a = PI                                     # um das Straßenende herum (rechtsdrehend in x/z)
	elif a < 0.0:
		return                                     # Innenseite: Randlinien schneiden sich, der Rest fällt weg
	var k := int(ceil(absf(a) / 0.26))
	for i in range(1, k):
		var n := n0.rotated(a * float(i) / float(k))
		P.append(c + n * r)
		N.append(n)
		Y.append(y)


func _join(runs: Array) -> Array:
	## Abschnitte verschiedener Straßen an gemeinsamen Schnittpunkten verketten
	var starts := {}
	for i in runs.size():
		var p: Vector2 = runs[i]["p"][0]
		var k := Vector2i(floori(p.x * 2.0), floori(p.y * 2.0))
		if not starts.has(k):
			starts[k] = []
		starts[k].append(i)
	var used := PackedByteArray()
	used.resize(runs.size())
	var next := PackedInt32Array()
	next.resize(runs.size())
	next.fill(-1)
	var has_prev := PackedByteArray()
	has_prev.resize(runs.size())
	for i in runs.size():
		var pp: PackedVector2Array = runs[i]["p"]
		var e := pp[pp.size() - 1]
		var ye := float(runs[i]["y"][pp.size() - 1])
		var best := -1
		var bd := 0.35
		var kx := floori(e.x * 2.0)
		var kz := floori(e.y * 2.0)
		for dz in range(-1, 2):
			for dx in range(-1, 2):
				for j: int in starts.get(Vector2i(kx + dx, kz + dz), []):
					if has_prev[j]:
						continue
					var d := e.distance_to(runs[j]["p"][0])
					if d < bd and absf(float(runs[j]["y"][0]) - ye) < 1.0:
						bd = d
						best = j
		if best >= 0:
			next[i] = best
			has_prev[best] = 1
	var res: Array = []
	for ph in 2:                       # erst offene Ketten (ohne Vorgänger), dann geschlossene Ringe
		for i in runs.size():
			if used[i] or (ph == 0 and has_prev[i]):
				continue
			var c := _new_run(1.0)
			var j := i
			while j >= 0 and not used[j]:
				used[j] = 1
				var r: Dictionary = runs[j]
				var rp: PackedVector2Array = r["p"]
				var from := 0
				var cp: PackedVector2Array = c["p"]
				if not cp.is_empty() and cp[cp.size() - 1].distance_to(rp[0]) < 0.36:
					from = 1
				for q in range(from, rp.size()):
					c["p"].append(rp[q])
					c["n"].append(r["n"][q])
					c["y"].append(r["y"][q])
					c["low"].append(r["low"][q])
				j = next[j]
			c["closed"] = j == i and (c["p"] as PackedVector2Array).size() > 3
			res.append(c)
	return res


func _finish(c: Dictionary, out: Array) -> void:
	var p: PackedVector2Array = c["p"]
	if p.size() < 2:
		return
	_even(c)
	p = c["p"]
	var m := p.size()
	if m < 3:
		return
	# Normalen aus der Linie (nach dem Ausrunden), Gehweg links der Laufrichtung
	var n := PackedVector2Array()
	n.resize(m)
	for i in m:
		var t := (p[mini(i + 1, m - 1)] - p[maxi(i - 1, 0)]).normalized()
		n[i] = Vector2(t.y, -t.x)
	var ok := PackedByteArray()
	ok.resize(m)
	var y := PackedFloat32Array()
	y.resize(m)
	var h := PackedFloat32Array()
	h.resize(m)
	var d := PackedFloat32Array()
	d.resize(m)
	var isl := PackedByteArray()
	isl.resize(m)
	var hg := _ter.world_size * 0.5 - 1.0
	var cy: PackedFloat32Array = c["y"]
	var low: PackedFloat32Array = c["low"]
	var cx0 := _ter.center.x
	var cz0 := _ter.center.y
	var fmax := float(_mw)
	var row := _mw * 4
	for i in m:
		var qx := p[i].x
		var qz := p[i].y
		var nx := n[i].x
		var nz := n[i].y
		if absf(qx - cx0) > hg or absf(qz - cz0) > hg:
			continue
		var yt := _ter.ground_at(qx - nx * 0.7, qz - nz * 0.7)
		y[i] = yt
		if absf(yt - cy[i]) > 0.8:
			continue                   # Straße liegt hier nicht auf dem Gelände (Rampe, Trog, Tunnel)
		# Belag dahinter: Gehweg/Platz direkt oder hinter einem Grünstreifen
		var hard := false
		for o: float in [0.8, 1.6, 2.6]:
			var fx := (qx + nx * o - _x0) * _px
			var fz := (qz + nz * o - _z0) * _px
			if fx >= 0.0 and fz >= 0.0 and fx < fmax and fz < fmax:
				var at := int(fz) * row + int(fx) * 4
				if _mask[at + 1] > 110 or _mask[at + 2] > 110:
					hard = true
					break
		if not hard:
			continue
		# Gleis kreuzt den Fahrbahnrand: kein Bord im Gleisbereich
		if _m(qx + nx * 0.5, qz + nz * 0.5, 3) > 120 and _m(qx - nx * 0.8, qz - nz * 0.8, 3) > 120:
			continue
		ok[i] = 1
		var hh := H_CURB * low[i]
		var near = _cross.get(Vector2i(floori(qx / 12.0), floori(qz / 12.0)))
		if near != null:
			for cq: Vector2 in near:
				# Übergangspunkt liegt auf der Fahrbahnachse: Abstand längs der Kante zählt
				var rx := cq.x - qx
				var rz := cq.y - qz
				if absf(rx * nx + rz * nz) < 11.0:
					hh = minf(hh, lerpf(H_LOW, H_CURB, smoothstep(1.9, 3.2, absf(rz * nx - rx * nz))))
		h[i] = hh
		# Tiefe bis zur nächsten Fahrbahn oder zum Gleis; ändert sich langsam, jeder zweite Punkt genügt
		if i > 0 and i & 1 == 1 and i < m - 1 and ok[i - 1] > 0:
			d[i] = d[i - 1]
			isl[i] = isl[i - 1]
			continue
		var dd := APRON
		var frei := false
		var sx := nx * 0.5 * _px
		var sz := nz * 0.5 * _px
		var fx2 := (qx - _x0) * _px
		var fz2 := (qz - _z0) * _px
		for q in range(1, 13):
			fx2 += sx
			fz2 += sz
			if fx2 < 0.0 or fz2 < 0.0 or fx2 >= fmax or fz2 >= fmax:
				break
			var at := int(fz2) * row + int(fx2) * 4
			if _mask[at] > 128:
				# Die Maske der eigenen Fahrbahn reicht stellenweise bis 1 m über die Bordlinie. Eine Insel ist es erst, wenn
				# dazwischen etwas anderes liegt, oder wenn auch nach 1,5 m noch Fahrbahn kommt (schmaler Trennstein)
				if not frei and q < 3:
					continue
				dd = minf(APRON, float(q) * 0.25) if frei else 0.25
				isl[i] = 1
				break
			frei = true
			# Über ein Gleis im Pflaster läuft der Streifen hinweg: Das 1-m-Gelände kann die Stufe am Bord nicht so dicht neben
			# dem Gleis abbilden. Nur vor einem Bahnkörper aus Schotter oder Rasen endet er
			if _mask[at + 3] > 128 and q <= 6 and _mask[at + 1] <= 110 and _mask[at + 2] <= 110:
				dd = maxf(float(q) * 0.5 - 0.4, 0.3)
				break
		d[i] = dd
	# kleine Lücken schließen, kurze Reste verwerfen, Abschnitte ausgeben
	var i0 := 0
	while i0 < m:
		if not ok[i0]:
			i0 += 1
			continue
		var i1 := i0
		while i1 + 1 < m and ok[i1 + 1]:
			i1 += 1
		if i1 - i0 >= 2 and p[i0].distance_to(p[i1]) + float(i1 - i0) * 0.2 > 1.2:
			_emit(p, n, y, h, d, isl, i0, i1, bool(c["closed"]) and i0 == 0 and i1 == m - 1, out)
		i0 = i1 + 1


func _emit(p: PackedVector2Array, n: PackedVector2Array, y: PackedFloat32Array, h: PackedFloat32Array, d: PackedFloat32Array, isl: PackedByteArray, a: int, b: int, closed: bool, out: Array) -> void:
	# Höhe entlang der Linie glätten (1-m-Raster) und Tiefe benachbarter Punkte angleichen
	var ys := y.slice(a, b + 1)
	var ds := d.slice(a, b + 1)
	var k := ys.size()
	for _it in 2:
		var y2 := ys.duplicate()
		var d2 := ds.duplicate()
		for i in range(1, k - 1):
			y2[i] = (ys[i - 1] + ys[i] * 2.0 + ys[i + 1]) * 0.25
			d2[i] = minf(ds[i], (ds[i - 1] + ds[i + 1]) * 0.5 + 0.3)
		ys = y2
		ds = d2
	var hs := h.slice(a, b + 1)
	if not closed:
		# offene Enden laufen flach aus, damit keine Stirnseite in der Luft steht
		hs[0] = 0.012
		hs[k - 1] = 0.012
	var res := {"p": PackedVector2Array(), "n": PackedVector2Array(), "y": PackedFloat32Array(),
		"h": PackedFloat32Array(), "d": PackedFloat32Array(), "isl": PackedByteArray(), "closed": closed}
	# ausdünnen: Gerade mit gleichmäßiger Höhe braucht nur alle 6 m einen Punkt
	var last := 0
	_put(res, p, n, ys, hs, ds, isl, a, 0)
	var i := 1
	while i < k:
		if i == k - 1:
			_put(res, p, n, ys, hs, ds, isl, a, i)
			break
		var keep := false
		var e := i + 1
		var pa := p[a + last]
		var pe := p[a + e]
		var L := pa.distance_to(pe)
		if L > 6.0:
			keep = true
		else:
			var dir := (pe - pa) / maxf(L, 0.01)
			for q in range(last + 1, e):
				var rel := p[a + q] - pa
				var f := clampf(rel.dot(dir) / maxf(L, 0.01), 0.0, 1.0)
				if absf(rel.cross(dir)) > 0.02 or absf(lerpf(ys[last], ys[e], f) - ys[q]) > 0.012 \
						or absf(lerpf(hs[last], hs[e], f) - hs[q]) > 0.008 or absf(lerpf(ds[last], ds[e], f) - ds[q]) > 0.25:
					keep = true
					break
		if keep:
			_put(res, p, n, ys, hs, ds, isl, a, i)
			last = i
		i += 1
	out.append(res)


func _put(r: Dictionary, p: PackedVector2Array, n: PackedVector2Array, y: PackedFloat32Array, h: PackedFloat32Array, d: PackedFloat32Array, isl: PackedByteArray, a: int, i: int) -> void:
	r["p"].append(p[a + i])
	r["n"].append(n[a + i])
	r["y"].append(y[i])
	r["h"].append(h[i])
	r["d"].append(d[i])
	r["isl"].append(isl[a + i])


func _round_corners(c: Dictionary) -> void:
	## Ecken über 30° durch einen Bogen ersetzen und die Bodenmaske dort nachziehen (Asphalt bis an den Bogen)
	var p: PackedVector2Array = c["p"]
	var y: PackedFloat32Array = c["y"]
	var lo: PackedFloat32Array = c["low"]
	var m := p.size()
	if m < 3:
		return
	var s := PackedFloat32Array()
	s.resize(m)
	for i in range(1, m):
		s[i] = s[i - 1] + p[i].distance_to(p[i - 1])
	var ecken := PackedVector2Array()
	var np := PackedVector2Array([p[0]])
	var ny := PackedFloat32Array([y[0]])
	var nl := PackedFloat32Array([lo[0]])
	var done := 0.0                    # bis zu dieser Länge ist die Linie schon übernommen
	var i := 1
	while i < m:
		if s[i] <= done:
			i += 1
			continue
		if i < m - 1:
			var t0 := (p[i] - p[i - 1]).normalized()
			var t1 := (p[i + 1] - p[i]).normalized()
			var ang := absf(t0.angle_to(t1))
			if ang > 0.5:
				# nächste Ecke danach begrenzt den Schenkel
				var room := s[m - 1] - s[i]
				for j in range(i + 1, mini(i + 12, m - 1)):
					if absf((p[j] - p[j - 1]).angle_to(p[j + 1] - p[j])) > 0.5:
						room = (s[j] - s[i]) * 0.5
						break
				var leg := minf(minf(R_CORNER * tan(minf(ang, 2.2) * 0.5), 6.0), minf(room, s[i] - done))
				if leg > 0.25:
					var a := _at(p, s, s[i] - leg)
					var b := _at(p, s, s[i] + leg)
					# schon übernommene Punkte innerhalb des Schenkels zurücknehmen
					while np.size() > 1 and np[np.size() - 1].distance_to(p[i]) < leg - 0.01 and np[np.size() - 1].distance_to(a) < leg:
						np.remove_at(np.size() - 1)
						ny.remove_at(ny.size() - 1)
						nl.remove_at(nl.size() - 1)
					var k := clampi(int(ceil(leg / 0.5)), 3, 10)
					for q in k + 1:
						var f := float(q) / float(k)
						np.append(a.lerp(p[i], f).lerp(p[i].lerp(b, f), f))
						ny.append(y[i])
						nl.append(lo[i])
					# Bodenmaske: Linksknick (Gehwegecke) wird Fahrbahn, Rechtsknick wird Gehweg
					ecken.append_array([a, p[i], b, Vector2(1.0 if t0.angle_to(t1) < 0.0 else 0.0, 0.0)])
					done = s[i] + leg
					i += 1
					continue
		np.append(p[i])
		ny.append(y[i])
		nl.append(lo[i])
		i += 1
	c["p"] = np
	c["y"] = ny
	c["low"] = nl
	c["ecken"] = ecken


func paint_corners(e: PackedVector2Array) -> void:
	## e: je Ecke Anfang, Ecke, Ende und (1 = Fahrbahn, 0 = Gehweg)
	for i in range(0, e.size(), 4):
		_paint_corner(e[i], e[i + 1], e[i + 2], e[i + 3].x > 0.5)


func _at(p: PackedVector2Array, s: PackedFloat32Array, q: float) -> Vector2:
	var i := clampi(s.bsearch(q), 1, p.size() - 1)
	var L := s[i] - s[i - 1]
	return p[i - 1].lerp(p[i], clampf((q - s[i - 1]) / maxf(L, 1e-4), 0.0, 1.0))


func _paint_corner(a: Vector2, c: Vector2, b: Vector2, to_road: bool) -> void:
	var den := (c - a).cross(b - a)
	if absf(den) < 0.02:
		return
	var x0 := int((minf(a.x, minf(b.x, c.x)) - _x0) * _px) - 1
	var x1 := int((maxf(a.x, maxf(b.x, c.x)) - _x0) * _px) + 1
	var z0 := int((minf(a.y, minf(b.y, c.y)) - _z0) * _px) - 1
	var z1 := int((maxf(a.y, maxf(b.y, c.y)) - _z0) * _px) + 1
	for z in range(maxi(z0, 0), mini(z1, _mw - 1) + 1):
		for x in range(maxi(x0, 0), mini(x1, _mw - 1) + 1):
			var q := Vector2(_x0 + (float(x) + 0.5) / _px, _z0 + (float(z) + 0.5) / _px)
			# baryzentrisch bezogen auf Anfang, Ecke, Ende; Bogen (Parabel): v² = 4·u·w
			var w := (c - a).cross(q - a) / den
			var v := (q - a).cross(b - a) / den
			var u := 1.0 - v - w
			if u < -0.05 or w < -0.05 or v < 0.0:
				continue
			if v * v > 4.0 * maxf(u, 0.0) * maxf(w, 0.0):
				var o := (z * _mw + x) * 4
				if to_road:
					_mask[o] = 255
				else:
					_mask[o] = 0
					_mask[o + 1] = maxi(_mask[o + 1], 255 if _mask[o + 2] < 128 else 0)
				painted = true


var painted := false
var corners := PackedVector2Array()


func _even(c: Dictionary) -> void:
	## gleichmäßig alle ~1,4 m abtasten und leicht glätten (Breitenwechsel erzeugen kleine Stufen im Rand)
	var p: PackedVector2Array = c["p"]
	var y: PackedFloat32Array = c["y"]
	var lo: PackedFloat32Array = c["low"]
	var np := PackedVector2Array()
	var ny := PackedFloat32Array()
	var nl := PackedFloat32Array()
	for i in p.size() - 1:
		var L := p[i].distance_to(p[i + 1])
		var k := maxi(1, int(round(L / 1.4)))
		for j in k:
			var f := float(j) / float(k)
			np.append(p[i].lerp(p[i + 1], f))
			ny.append(lerpf(y[i], y[i + 1], f))
			nl.append(lo[i])
	np.append(p[p.size() - 1])
	ny.append(y[y.size() - 1])
	nl.append(lo[lo.size() - 1])
	for _it in 2:
		var q := np.duplicate()
		for i in range(1, np.size() - 1):
			q[i] = np[i] * 0.5 + (np[i - 1] + np[i + 1]) * 0.25
		np = q
	c["p"] = np
	c["y"] = ny
	c["low"] = nl
