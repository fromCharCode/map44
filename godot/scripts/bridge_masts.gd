class_name BridgeMasts
extends RefCounted
## Masten der drei Innenstadtbrücken nach Fotos von 2016 bis 2026 (Wikimedia Commons, docs/bruecken_innenstadt.md).
## Albert- und Marienbrücke tragen auf jedem Pfeiler beidseits einen Stahlmast, an dem Fahrleitung und LED-Leuchte hängen.
## Auf der Augustusbrücke steht in jeder Bogenmitte ein verlängerter Kandelaber auf der Brüstung.
## Die Kartendaten kennen nur Laternenpunkte, teils mit der Höhe des Flussbetts statt der Fahrbahn, und dazu angenommene
## Fahrleitungsmasten zwischen den Pfeilern. Beides wird hier ersetzt, sonst stünden Masten im Wasser und doppelt.

const ALB_S := [-144.0, -112.3, -73.2, -36.7, 0.0, 36.8, 73.3, 112.5, 144.3]
const ALB_L := 10.15                     # Abstand von der Achse: Innenkante des Postaments
const ALB_L_KANZEL := 11.2               # auf den großen Kanzeln einen Meter weiter außen
const MAR_ACROSS := 20.9                 # Abstand der Mastreihen, falls die Karte dort kein Geländer hat
const REACH := 24.0                      # so weit um einen echten Mast gelten die angenommenen der Karte als ersetzt
const ALB_TOP := 8.45
const MAR_TOP := 8.30
const AUG_TOP := 7.62
const ALB_PAINT := Color(0.62, 0.63, 0.62)
const ALB_COAT := Color(0.50, 0.50, 0.49)      # Schutzanstrich bis 2,6 m
const MAR_PAINT := Color(0.15, 0.165, 0.19)
const AUG_PAINT := Color(0.74, 0.735, 0.705)    # Schäfte hell graubeige, Fuß und Arme dunkler Eisenguss (Fotos 2022 und 2025)
const AUG_IRON := Color(0.23, 0.24, 0.235)
const CAT_PAINT := Color(0.27, 0.37, 0.345)
const CAT_TOP := 15.8                    # Gittermasten der Eisenbahnbrücke, Höhen über der Plattenkante
const CAT_BEAM := 9.3

static var _meshes := {}
static var _lock := Mutex.new()


static func build(parent: Node3D, city: Dictionary) -> PackedVector3Array:
	## Setzt die Masten und nimmt ihre Vorläufer aus city, bevor Laternen (dressing.gd) und Fahrleitung (trams.gd)
	## daraus entstehen. Liefert die Kollisionsflächen.
	var kz: Array = (city.get("bridge_arches", {}) as Dictionary).get("kanzeln", [])
	var here := {}
	for k: Array in kz:
		here[BridgeMasonry.style_at(Vector3(k[0], 0, k[1]))] = true
	var alb: Array = _albert(city.get("tram_poles", [])) if here.has(BridgeMasonry.ST_ALBERT) else []
	var mar: Array = _marien(kz, city.get("bridge_rails", [])) if here.has(BridgeMasonry.ST_MARIEN) else []
	var feet := PackedVector2Array()
	var faces := PackedVector3Array()
	for pair: Array in alb + mar:
		for xf: Transform3D in pair:
			feet.append(Vector2(xf.origin.x, xf.origin.z))
			_post(faces, xf, 0.17, 3.2)
	var aug := here.has(BridgeMasonry.ST_AUGUSTUS)
	city["tram_poles"] = (city.get("tram_poles", []) as Array).filter(func(p: Array) -> bool:
		if p.size() < 8:                                       # auf festem Boden
			return true
		if aug and absf(BridgeMasonry.aug_st(Vector3(p[0], 0, p[1])).x) < 162.0 and BridgeMasonry.style_at(Vector3(p[0], 0, p[1])) == BridgeMasonry.ST_AUGUSTUS:
			return false
		return _nearest(feet, p) > REACH)
	city["lamps"] = (city.get("lamps", []) as Array).filter(func(p: Array) -> bool: return _nearest(feet, p) > 7.0)
	if not alb.is_empty():
		_row(parent, alb, [[_mesh("alb"), BridgeParts.steel(ALB_PAINT, 0.12), 900.0], [_mesh("alb_coat"), BridgeParts.steel(ALB_COAT, 0.12), 900.0], [_mesh("alb_led"), led(), 1400.0]], Vector3(2.55, 8.70, 0))
		wires(parent, alb, 8.15, 6.10)
	if not mar.is_empty():
		_row(parent, mar, [[_mesh("mar"), BridgeParts.steel(MAR_PAINT, 0.12), 900.0], [_mesh("mar_led"), led(), 1400.0]], Vector3(1.1, 8.50, 0))
		wires(parent, mar, 8.00, 6.10)
	return faces


static func catenary(parent: Node3D, city: Dictionary) -> PackedVector3Array:
	## Fahrleitung der Eisenbahn-Marienbrücke (Fotos beider Seiten, Wikimedia Commons L03_239 und L03_242): je Pfeiler und
	## Seite ein grüner Gittermast mit langem Rohrausleger über die Gleise, außen am Mastkopf die Speiseleitung. Auf den
	## Strompfeilern stehen die Masten auf den Betonsockeln, sonst auf der Platte. Höhen aus den Fotos, bezogen auf den
	## Fahrdraht 5,5 m über der Schiene. Je ein weiteres Mastpaar an den Enden nimmt die Drähte auf.
	var faces := PackedVector3Array()
	var rim := BridgeMasonry.rail_rim(city.get("bridge_meshes", []))
	var ar: Dictionary = city.get("bridge_arches", {})
	var row: Array = []
	for pr: Array in ar.get("piers", []) + ar.get("gpiers", []):
		if float(pr[3]) >= 18.0 and BridgeMasonry.style_at(Vector3(pr[0], 0, pr[1])) == BridgeMasonry.ST_MARIEN:
			row.append([Vector2(pr[0], pr[1]), float(pr[2]), 1, float(pr[3]) * 0.5])
	if rim.is_empty() or row.size() < 3:
		return faces
	row.sort_custom(func(a: Array, b: Array) -> bool: return (a[0] as Vector2).x < (b[0] as Vector2).x)
	row[0][2] = 0
	row[-1][2] = 0
	var p0: Vector2 = row[0][0]
	var p1: Vector2 = row[-1][0]
	row.push_front([p0 + (p0 - (row[1][0] as Vector2)).normalized() * 41.0, row[0][1], 0, 0.0])
	row.append([p1 + (p1 - (row[-2][0] as Vector2)).normalized() * 48.0, row[-1][1], 0, 0.0])
	var pn := BridgePen.new()
	pn.top_y = 21.0
	pn.base_y = 5.0
	var iso := BridgePen.new()
	iso.top_y = 21.0
	iso.base_y = 5.0
	var lines := PackedVector3Array()
	var last: Array = []
	var feed := {}
	for st: Array in row:
		var c := Vector3((st[0] as Vector2).x, 0, (st[0] as Vector2).y)
		var o := Basis(Vector3.UP, float(st[1])) * Vector3.RIGHT
		var on := _tracks(city.get("rails", []), st[0], Vector2(o.x, o.z))
		if on.is_empty():
			last = []
			continue
		var now := PackedVector3Array()
		for tr: Vector2 in on:
			now.append(c + o * tr.x + Vector3(0, tr.y + 5.75, 0))
		if last.size() == now.size():
			for i in now.size():
				_span(lines, last[i], now[i])
		last = Array(now)
		for sg: float in [-1.0, 1.0]:
			var hit := BridgeMasonry._rim_hit(rim, st[0], Vector2(o.x, o.z) * sg)
			if hit.x <= 0.0:
				feed.erase(sg)
				continue
			var mine: Array = []                               # Gleise dieser Seite, vom Mast aus
			for i in on.size():
				if (i * 2 >= on.size()) == (sg > 0.0):
					mine.append(Vector2(on[i].x * sg, on[i].y))
			mine.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x > b.x)
			if mine.is_empty():
				continue
			var lat := hit.x - 1.25
			if int(st[2]) == 0:
				lat = minf(maxf(hit.x - 3.4, (mine[0] as Vector2).x + 2.6), hit.x - 0.4)
			var foot := c + o * sg * lat + Vector3(0, hit.y + (1.24 if int(st[2]) == 1 else 0.05), 0)
			var arms := _gantry(pn, iso, foot, hit.y, -o * sg, lat, mine)
			_post(faces, Transform3D(Basis(o, Vector3.UP, o.cross(Vector3.UP)), foot), 0.46, 3.2)
			if feed.has(sg):
				for k in arms.size():
					_sag(lines, feed[sg][k], arms[k], 0.9, 12)
			feed[sg] = arms
	for e: Array in [[pn, BridgeParts.steel(CAT_PAINT)], [iso, BridgeParts.steel(Color(0.24, 0.13, 0.09))]]:
		var mi := MeshInstance3D.new()
		mi.mesh = (e[0] as BridgePen).mesh()
		mi.material_override = e[1]
		mi.visibility_range_end = 2000.0
		parent.add_child(mi)
	_lines(parent, lines, 900.0)
	return faces


static func _tracks(rails: Array, p: Vector2, o: Vector2) -> Array:
	## Gleise auf der Querlinie einer Mastreihe: Querlage und Schienenhöhe, nach der Lage sortiert
	var out: Array = []
	for r: Dictionary in rails:
		if String(r.get("kind", "")) != "rail":
			continue
		var q: Array = r["pts"]
		for i in q.size() - 1:
			var a := Vector2(q[i][0], q[i][1])
			var b := Vector2(q[i + 1][0], q[i + 1][1])
			var x: Variant = Geometry2D.segment_intersects_segment(p - o * 24.0, p + o * 24.0, a, b)
			if x == null:
				continue
			var v := Vector2(((x as Vector2) - p).dot(o), lerpf(q[i][2], q[i + 1][2], clampf(a.distance_to(x) / maxf(a.distance_to(b), 0.01), 0.0, 1.0)))
			if not out.any(func(w: Vector2) -> bool: return absf(w.x - v.x) < 1.0):
				out.append(v)
	out.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
	return out


static func _gantry(pn: BridgePen, iso: BridgePen, foot: Vector3, deck: float, x: Vector3, lat: float, tracks: Array) -> PackedVector3Array:
	## Ein Gittermast mit Ausleger, x zeigt zu den Gleisen. Liefert die Aufhängepunkte der Speiseleitung.
	var up := Vector3.UP
	var z := x.cross(up)
	var H := deck + CAT_TOP - foot.y
	var full := CAT_TOP - 0.05
	var wide := func(h: float) -> float: return lerpf(0.45, 0.19, clampf((h + foot.y - deck) / full, 0.0, 1.0))
	var corner := func(k: int, h: float) -> Vector3:
		var w: float = wide.call(h)
		return foot + x * (w if k in [0, 3] else -w) + z * (w if k < 2 else -w) + up * h
	pn.set_part(BridgeParts.S_WELD, 1.0, 0.09)
	for k in 4:
		_bar(pn, corner.call(k, -0.05), corner.call(k, H), 0.045, 0.045, x)
		var n := roundi(H / 0.86)
		var side: Vector3 = x if k in [1, 3] else z
		for i in n:
			var a: int = k if i % 2 == 0 else (k + 1) % 4
			var b: int = (k + 1) % 4 if i % 2 == 0 else k
			_bar(pn, corner.call(a, H * i / n), corner.call(b, H * (i + 1) / n), 0.034, 0.007, side)
	pn.box(foot + up * 0.02, x * 0.62, up * 0.03, z * 0.62)
	var tip := foot + up * H
	pn.box(tip, x * 0.24, up * 0.015, z * 0.24)
	# Rohrausleger, vom Mastkopf aus mit zwei Stangen abgespannt
	var by := deck + CAT_BEAM
	var at := Vector3(foot.x, 0, foot.z)
	var reach := lat - (tracks[-1] as Vector2).x + 0.7
	for y: float in [by - 0.16, by + 0.16]:
		pn.box(at + up * y, x * 0.40, up * 0.03, z * 0.40)
	BridgeMasonry._tube(pn, PackedVector3Array([at + up * by - x * 0.3, at + up * by + x * reach]), 0.135, 12)
	pn.box(at + up * by + x * reach, x * 0.012, up * 0.15, z * 0.15)
	for s: float in [-0.12, 0.12]:
		_bar(pn, tip - up * 0.25 + z * s, at + up * (by + 0.13) + x * reach * 0.93 + z * s, 0.013, 0.013, z)
	# Stützpunkte: das nächste Gleis hängt am Mast selbst, die übrigen an Hängesäulen unter dem Ausleger
	for i in tracks.size():
		var tr: Vector2 = tracks[i]
		var d := lat - tr.x
		var cy := tr.y + 5.75
		var root := 0.38
		if i > 0 or d > 6.5:
			root = d - 2.4
			_bar(pn, at + x * root + up * by, at + x * root + up * (cy + 0.05), 0.07, 0.07, z)
			root += 0.08
		var R := at + x * root
		var M := at + x * d + up * (cy + 1.5)
		var F := M - R - up * (cy + 0.40)
		BridgeMasonry._tube(pn, PackedVector3Array([R + up * (cy + 0.40), M]), 0.030, 8)
		BridgeMasonry._tube(pn, PackedVector3Array([R + up * (cy + 1.78), M + up * 0.03]), 0.021, 6)
		BridgeMasonry._tube(pn, PackedVector3Array([R + up * (cy + 0.40), at + x * (d + 0.75) + up * (cy + 0.34)]), 0.021, 6)
		BridgeMasonry._tube(pn, PackedVector3Array([at + x * (d + 0.72) + up * (cy + 0.32), at + x * d + up * (cy + 0.02)]), 0.011, 6)
		for s: Array in [[R + up * (cy + 0.40), F.normalized()], [R + up * (cy + 1.78), (M - R - up * (cy + 1.75)).normalized()]]:
			iso.set_part(BridgeParts.S_CAST, 1.0, 0.1)
			BridgeMasonry._tube(iso, PackedVector3Array([(s[0] as Vector3) + (s[1] as Vector3) * 0.08, (s[0] as Vector3) + (s[1] as Vector3) * 0.46]), 0.062, 8)
	# Speiseleitung außen am Mastkopf: Traverse mit zwei V-Ketten
	var out := PackedVector3Array()
	for s: float in [-0.16, 0.16]:
		_bar(pn, tip + z * s + x * 0.25 - up * 0.05, tip + z * s - x * 3.1 - up * 0.05, 0.022, 0.05, up)
	for u: float in [0.95, 2.45]:
		var low := tip - x * u - up * 0.95
		for s: float in [-0.52, 0.52]:
			var hi := tip - x * (u + s) - up * 0.06
			_bar(pn, hi, low, 0.008, 0.008, z)
			iso.set_part(BridgeParts.S_CAST, 1.0, 0.1)
			BridgeMasonry._tube(iso, PackedVector3Array([hi.lerp(low, 0.18), hi.lerp(low, 0.82)]), 0.050, 8)
		out.append(low - up * 0.04)
	return out


static func _bar(pn: BridgePen, a: Vector3, b: Vector3, hu: float, hv: float, hint: Vector3) -> void:
	## gerader Stab mit Rechteckquerschnitt, hv liegt in Richtung hint
	var d := (b - a).normalized()
	var u := d.cross(hint).normalized()
	pn.set_part(BridgeParts.S_WELD, 1.0, 2.0 * hu)
	pn.box((a + b) * 0.5, u * hu, (b - a) * 0.5, u.cross(d) * hv)


static func _sag(v: PackedVector3Array, a: Vector3, b: Vector3, depth: float, n: int) -> void:
	for i in n:
		for k in 2:
			var f := float(i + k) / n
			v.append(a.lerp(b, f) - Vector3(0, depth * 4.0 * f * (1.0 - f), 0))


static func _span(v: PackedVector3Array, a: Vector3, b: Vector3) -> void:
	## Kettenwerk eines Feldes: Fahrdraht, Tragseil 1,5 m darüber, Hänger rund alle 8 m
	var n := maxi(roundi(a.distance_to(b) / 8.0), 3)
	var up := Vector3.UP
	v.append(a)
	v.append(b)
	_sag(v, a + up * 1.5, b + up * 1.5, 0.95, n * 2)
	for i in n:
		var f := (i + 0.5) / n
		v.append(a.lerp(b, f))
		v.append(a.lerp(b, f) + up * (1.5 - 0.95 * 4.0 * f * (1.0 - f)))


static func augustus(parent: Node3D, masts: Dictionary) -> void:
	## masts: Seite und Bogen -> Standort auf dem Postament (BridgeMasonry.parapets), z zeigt entlang der Brücke
	var xfs: Array = masts.values()
	_instances(parent, xfs, [[_mesh("aug"), BridgeParts.steel(AUG_PAINT), 900.0], [_mesh("aug_iron"), BridgeParts.steel(AUG_IRON), 420.0],
		[_mesh("aug_glass"), load("res://assets/materials/bridge_lamp_opal.tres"), 1600.0]])
	for xf: Transform3D in xfs:
		BridgeParts.add_lamp(xf.origin + Vector3(0, 2.7, 0))
	var pairs: Array = []
	for k: Vector2i in masts:
		if k.x > 0 and masts.has(Vector2i(-k.x, k.y)):
			pairs.append([masts[k], masts[Vector2i(-k.x, k.y)]])
	wires(parent, pairs, 7.30, 4.95)                         # das Postament liegt 1,2 m über dem Gehweg


static func _albert(poles: Array) -> Array:
	var ys: Array = []                                       # Deckhöhen am Rand, aus den Mastpunkten der Karte
	for p: Array in poles:
		if p.size() > 7 and BridgeMasonry.style_at(Vector3(p[0], 0, p[1])) == BridgeMasonry.ST_ALBERT:
			ys.append(Vector2(BridgeMasonry.alb_st(Vector3(p[0], 0, p[1])).x, p[7]))
	if ys.size() < 2:
		return []
	ys.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
	var ax: Array = BridgeMasonry.ALB_AXIS
	var t := Vector3(ax[2], 0, ax[3])
	var o := Vector3(-t.z, 0, t.x)
	var out: Array = []
	for s: float in ALB_S:
		var l := ALB_L
		for k: float in BridgeMasonry.ALB_KANZELN:
			if absf(s - k) < 1.0:
				l = ALB_L_KANZEL
		var c := Vector3(ax[0], _level(ys, s), ax[1]) + t * s
		out.append([_stand(c + o * l, -o), _stand(c - o * l, o)])
	return out


static func _marien(kz: Array, rails: Array) -> Array:
	var out: Array = []
	for k: Array in kz:
		var c := Vector3(k[0], float(k[5]) + 0.15, k[1])
		if BridgeMasonry.style_at(c) != BridgeMasonry.ST_MARIEN:
			continue
		var n := Vector3(k[2], 0, k[3]).normalized()
		# gegenüber: dort, wo die Querlinie des Pfeilers das andere Geländer trifft
		var hit := MAR_ACROSS
		var best := 5.0
		var p := Vector2(c.x, c.z)
		var d := Vector2(-n.x, -n.z)
		for r: Array in rails:
			var x: Variant = Geometry2D.segment_intersects_segment(p + d * 12.0, p + d * 32.0, Vector2(r[0], r[1]), Vector2(r[2], r[3]))
			if x == null:
				continue
			var w := p.distance_to(x) - 0.45
			if absf(w - MAR_ACROSS) < best:
				best = absf(w - MAR_ACROSS)
				hit = w
		out.append([_stand(c - n * 0.25, -n), _stand(c - n * hit, n)])
	return out


static func _stand(p: Vector3, inward: Vector3) -> Transform3D:
	return Transform3D(Basis(inward, Vector3.UP, inward.cross(Vector3.UP)), p)


static func _level(ys: Array, s: float) -> float:
	for i in ys.size() - 1:
		var a: Vector2 = ys[i]
		var b: Vector2 = ys[i + 1]
		if s <= b.x or i == ys.size() - 2:
			return lerpf(a.y, b.y, clampf((s - a.x) / maxf(b.x - a.x, 0.01), 0.0, 1.0))
	return 0.0


static func _nearest(feet: PackedVector2Array, p: Array) -> float:
	var best := INF
	for f in feet:
		best = minf(best, f.distance_to(Vector2(p[0], p[1])))
	return best


static func _post(faces: PackedVector3Array, xf: Transform3D, r: float, h: float) -> void:
	for q: Array in [[Vector3(r, 0, -r), Vector3(r, 0, r)], [Vector3(r, 0, r), Vector3(-r, 0, r)], [Vector3(-r, 0, r), Vector3(-r, 0, -r)], [Vector3(-r, 0, -r), Vector3(r, 0, -r)]]:
		var a: Vector3 = xf * (q[0] as Vector3)
		var b: Vector3 = xf * (q[1] as Vector3)
		var u := Vector3(0, h, 0)
		faces.append_array([a, b, b + u, a, b + u, a + u])


static func _row(parent: Node3D, pairs: Array, parts: Array, head: Vector3) -> void:
	var xfs: Array = []
	var spots: Array = []
	for i in pairs.size():
		# Gefälle der Fahrbahn, sonst schwebt der Lichtfleck an der Rampe auf einer Seite und verschwindet auf der anderen
		var a: Vector3 = (pairs[maxi(i - 1, 0)][0] as Transform3D).origin
		var b: Vector3 = (pairs[mini(i + 1, pairs.size() - 1)][0] as Transform3D).origin
		var t := (b - a).normalized()
		for xf: Transform3D in pairs[i]:
			xfs.append(xf)
			var p := xf * head
			BridgeParts.add_lamp(p, 0)
			var z := t.cross(Vector3.UP).normalized()
			spots.append(Transform3D(Basis(t, z.cross(t), z).scaled_local(Vector3(12.8, 1, 12.8)), Vector3(p.x, xf.origin.y + 0.04, p.z)))
	_instances(parent, xfs, parts)
	pools(parent, spots)


static func _instances(parent: Node3D, xfs: Array, parts: Array) -> void:
	for part: Array in parts:
		var mm := MultiMesh.new()
		mm.mesh = part[0]
		RenderUtil.fill_multimesh(mm, xfs)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = part[1]
		mi.visibility_range_end = float(part[2]) + 170.0        # gemessen wird zur Mitte der ganzen Reihe
		parent.add_child(mi)


static func pools(parent: Node3D, xfs: Array) -> void:
	## Lichtflecken auf der Fahrbahn: in der Ferne ersetzen sie die Lichtquelle (street_lights.gd leuchtet nur in der Nähe)
	var quad := PlaneMesh.new()
	quad.size = Vector2(1, 1)
	var pm := ShaderMaterial.new()
	pm.shader = load("res://shaders/light_pool.gdshader")
	quad.material = pm
	var lm := MultiMesh.new()
	lm.mesh = quad
	RenderUtil.fill_multimesh(lm, xfs)
	var li := MultiMeshInstance3D.new()
	li.multimesh = lm
	li.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	li.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	li.visibility_range_end = 560.0
	parent.add_child(li)


static func wires(parent: Node3D, pairs: Array, hi: float, lo: float) -> void:
	## Querseile von Mast zu Mast: Das obere trägt, das untere hält den Fahrdraht (trams.gd) seitlich
	var v := PackedVector3Array()
	for pair: Array in pairs:
		var a: Vector3 = (pair[0] as Transform3D).origin
		var b: Vector3 = (pair[1] as Transform3D).origin
		var up := Vector3.UP
		var p := a.lerp(b, 0.36) + up * (lo + 0.42)
		var q := a.lerp(b, 0.64) + up * (lo + 0.42)
		for e: Array in [[a + up * hi, p], [p, q], [q, b + up * hi], [a + up * lo, a.lerp(b, 0.36) + up * (lo - 0.04)], [a.lerp(b, 0.36) + up * (lo - 0.04), a.lerp(b, 0.64) + up * (lo - 0.04)],
				[a.lerp(b, 0.64) + up * (lo - 0.04), b + up * lo], [p, a.lerp(b, 0.36) + up * (lo - 0.04)], [q, a.lerp(b, 0.64) + up * (lo - 0.04)]]:
			v.append(e[0])
			v.append(e[1])
	_lines(parent, v, 620.0)


static func _lines(parent: Node3D, v: PackedVector3Array, reach: float) -> void:
	if v.is_empty():
		return
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arr)
	Ladetakt.netz(arr)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(0.06, 0.06, 0.07)                 # wie der Fahrdraht
	m.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.visibility_range_end = reach
	parent.add_child(mi)


static func led() -> Material:
	## Leuchtfläche der LED-Köpfe, Farbe und Stärke wie die übrigen Mastleuchten (street_lights.gd, dressing.gd)
	var m := TexLib.get_shared("bridge_led")
	if m != null:
		return m
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/bridge_lamp.gdshader")
	sm.set_shader_parameter("glass", Color(0.62, 0.64, 0.66))
	sm.set_shader_parameter("glow", Color(1.0, 0.91, 0.79))
	sm.set_shader_parameter("strength", 9.0)
	sm.set_shader_parameter("day_glow", 0.0)
	return TexLib.shared_material("bridge_led", sm)


# --- Bauteile: Fuß im Ursprung, x zeigt zur Fahrbahn ------------------------------------------------------------

static func _mesh(kind: String) -> Mesh:
	_lock.lock()
	if not _meshes.has(kind):
		_meshes[kind] = _make(kind)
	var m: Mesh = _meshes[kind]
	_lock.unlock()
	return m


static func _make(kind: String) -> Mesh:
	var pn := BridgePen.new()
	pn.top_y = 9.0
	pn.base_y = 0.0
	pn.set_part(BridgeParts.S_WELD, 1.0, 0.3)
	var X := Vector3.RIGHT
	var up := Vector3.UP
	var Z := Vector3.BACK
	match kind:
		"alb_coat":
			_beam(pn, -0.35, 2.6, ALB_TOP, Vector2(0.205, 0.155), Vector2(0.135, 0.115))
		"alb":
			_beam(pn, 2.6, ALB_TOP, ALB_TOP, Vector2(0.205, 0.155), Vector2(0.135, 0.115))
			_plate(pn, Vector3(0, ALB_TOP + 0.01, 0), X * 0.145, up * 0.010, Z * 0.125)
			BridgeMasonry._tube(pn, PackedVector3Array([Vector3(0, ALB_TOP, 0), Vector3(0, 9.40, 0)]), 0.045, 10)
			_plate(pn, Vector3(0, 9.41, 0), X * 0.045, up * 0.010, Z * 0.045)
			# Ausleger mit flachem LED-Kopf, vom Mastkopf aus abgespannt
			BridgeMasonry._tube(pn, PackedVector3Array([Vector3(0.03, 8.74, 0), Vector3(2.15, 8.80, 0)]), 0.032, 8)
			BridgeMasonry._tube(pn, PackedVector3Array([Vector3(0.03, 9.32, 0), Vector3(1.45, 8.80, 0)]), 0.007, 4)
			_plate(pn, Vector3(2.56, 8.815, 0), Vector3(0.49, 0.014, 0), Vector3(-0.0008, 0.028, 0), Z * 0.145)
			for y: float in [8.15, 6.10]:
				_plate(pn, Vector3(0.16, y, 0), X * 0.05, up * 0.035, Z * 0.05)
		"alb_led":
			_lens(pn, Vector3(2.60, 8.784, 0), Vector3(0.40, 0.0114, 0), 0.115)
		"mar":
			_beam(pn, -0.35, MAR_TOP, MAR_TOP, Vector2(0.200, 0.150), Vector2(0.140, 0.120))
			_plate(pn, Vector3(0, MAR_TOP + 0.01, 0), X * 0.150, up * 0.010, Z * 0.130)
			BridgeMasonry._tube(pn, PackedVector3Array([Vector3(0, MAR_TOP, 0), Vector3(0, 8.88, 0)]), 0.070, 12)
			_plate(pn, Vector3(0, 8.89, 0), X * 0.070, up * 0.010, Z * 0.070)
			BridgeMasonry._tube(pn, PackedVector3Array([Vector3(-0.16, 8.60, 0), Vector3(0.36, 8.64, 0)]), 0.030, 8)
			var d := Vector3(0.990, 0.139, 0)
			_leaf(pn, Vector3(0.30, 8.640, 0), d, PackedVector2Array([Vector2(0.0, 0.045), Vector2(0.10, 0.085), Vector2(0.26, 0.145), Vector2(0.48, 0.160), Vector2(0.70, 0.130), Vector2(0.84, 0.060), Vector2(0.88, 0.0)]))
			# kleiner Kopf für den Gehweg auf der Außenseite
			_plate(pn, Vector3(-0.36, 4.25, 0), X * 0.19, up * 0.028, Z * 0.130)
			for y: float in [8.00, 6.10]:
				_plate(pn, Vector3(0.17, y, 0), X * 0.05, up * 0.035, Z * 0.05)
		"mar_led":
			_lens(pn, Vector3(0.75, 8.692, 0), Vector3(0.990, 0.139, 0) * 0.27, 0.110)
			_lens(pn, Vector3(-0.38, 4.219, 0), X * 0.14, 0.100)
		"aug":
			pn.set_part(0, 1.0, 0.12)
			BridgeMasonry._lathe(pn, Vector3.ZERO, PackedVector2Array([Vector2(0.168, 0.50), Vector2(0.104, AUG_TOP)]), 12, true)
		"aug_iron":
			pn.set_part(BridgeParts.S_CAST, 1.0, 0.12)
			var foot := PackedVector2Array()
			for p: Vector2 in [Vector2(0.25, -0.02), Vector2(0.25, 0.09), Vector2(0.20, 0.13), Vector2(0.185, 0.27), Vector2(0.21, 0.30), Vector2(0.20, 0.34), Vector2(0.150, 0.39), Vector2(0.142, 0.48), Vector2(0.10, 0.49)]:
				foot.append(Vector2(p.x + 0.055, p.y * 1.12))
			BridgeMasonry._lathe(pn, Vector3.ZERO, foot, 8, true)
			BridgeMasonry._lathe(pn, Vector3.ZERO, PackedVector2Array([Vector2(0.142, 3.02), Vector2(0.172, 3.03), Vector2(0.172, 3.16), Vector2(0.138, 3.17)]), 12)
			BridgeMasonry._lathe(pn, Vector3.ZERO, PackedVector2Array([Vector2(0.10, AUG_TOP - 0.02), Vector2(0.128, AUG_TOP), Vector2(0.128, AUG_TOP + 0.05), Vector2(0.075, AUG_TOP + 0.10), Vector2(0.060, AUG_TOP + 0.24),
				Vector2(0.082, AUG_TOP + 0.29), Vector2(0.045, AUG_TOP + 0.38), Vector2(0.0, AUG_TOP + 0.46)]), 12)
			BridgeMasonry._cand_arms(pn, 0.07)
			for y: float in [7.30, 4.95]:
				BridgeMasonry._lathe(pn, Vector3.ZERO, PackedVector2Array([Vector2(0.115, y - 0.035), Vector2(0.150, y - 0.03), Vector2(0.150, y + 0.03), Vector2(0.110, y + 0.035)]), 12)
		"aug_glass":
			pn.set_part(0, 1.0, 0.12)
			BridgeMasonry._cand_globes(pn, 0.07)
	return pn.mesh()


static func _plate(pn: BridgePen, c: Vector3, ax: Vector3, ay: Vector3, az: Vector3) -> void:
	pn.set_part(BridgeParts.S_WELD, 1.0, 2.0 * az.length())
	pn.box(c, ax, ay, az)


static func _leaf(pn: BridgePen, c: Vector3, d: Vector3, half: PackedVector2Array) -> void:
	## Blattförmiger Leuchtenkopf: flache Unterseite, gewölbter Rücken. half: Lage ab dem Stutzen, halbe Breite
	var up := Vector3.BACK.cross(d).normalized()
	var under := func(p: Vector2, sg: float) -> Vector3: return c + d * p.x + Vector3(0, 0, p.y * sg)
	var ridge := func(p: Vector2) -> Vector3: return c + d * p.x + up * (0.028 + 0.30 * p.y)
	pn.set_part(BridgeParts.S_WELD, 1.0, 0.3)
	for i in half.size() - 1:
		var p := half[i]
		var q := half[i + 1]
		pn.quad(under.call(p, -1.0), under.call(q, -1.0), under.call(q, 1.0), under.call(p, 1.0), -up, d, Vector2(p.x, 0), Vector2(q.x, 0), Vector2(q.x, 0.3), Vector2(p.x, 0.3))
		for sg: float in [-1.0, 1.0]:
			var a: Vector3 = under.call(p, sg)
			var b: Vector3 = under.call(q, sg)
			var e: Vector3 = ridge.call(q)
			var f: Vector3 = ridge.call(p)
			var n := (b - a).cross(f - a) + (e - b).cross(f - b)
			if n.dot(up + Vector3(0, 0, sg)) < 0.0:
				n = -n
			pn.quad(a, b, e, f, n.normalized(), d, Vector2(p.x, 0), Vector2(q.x, 0), Vector2(q.x, 0.15), Vector2(p.x, 0.15))


static func _lens(pn: BridgePen, c: Vector3, ax: Vector3, hz: float) -> void:
	var az := Vector3(0, 0, hz)
	var n := ax.cross(az).normalized()
	if n.y > 0.0:
		n = -n
	pn.quad(c - ax - az, c + ax - az, c + ax + az, c - ax + az, n, ax.normalized(), Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN)


static func _beam(pn: BridgePen, y0: float, y1: float, H: float, foot: Vector2, head: Vector2) -> void:
	## Konischer Doppel-T-Träger, Steg in Zugrichtung der Querseile. foot/head: halbe Höhe und halbe Flanschbreite
	var ring := func(y: float) -> PackedVector2Array:
		var s := foot.lerp(head, clampf(y / H, 0.0, 1.0))
		var f := s.x - 0.020
		var w := 0.008
		return PackedVector2Array([Vector2(s.x, -s.y), Vector2(s.x, s.y), Vector2(f, s.y), Vector2(f, w), Vector2(-f, w), Vector2(-f, s.y),
			Vector2(-s.x, s.y), Vector2(-s.x, -s.y), Vector2(-f, -s.y), Vector2(-f, -w), Vector2(f, -w), Vector2(f, -s.y)])
	var a: PackedVector2Array = ring.call(y0)
	var b: PackedVector2Array = ring.call(y1)
	for i in a.size():
		var j := (i + 1) % a.size()
		var e := a[j] - a[i]
		var n := Vector3(e.y, 0, -e.x).normalized()              # Umriss läuft von +x über +z, außen liegt rechts
		var wd := e.length()
		pn.set_part(BridgeParts.S_WELD, 1.0 if i in [0, 1, 5, 6, 7, 11] else 0.72, wd)
		pn.quad(Vector3(a[i].x, y0, a[i].y), Vector3(a[j].x, y0, a[j].y), Vector3(b[j].x, y1, b[j].y), Vector3(b[i].x, y1, b[i].y), n, Vector3.UP,
			Vector2(y0, 0), Vector2(y0, wd), Vector2(y1, wd), Vector2(y1, 0))
