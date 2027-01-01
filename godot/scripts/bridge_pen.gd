class_name BridgePen
extends RefCounted
## Sammelt Flächen für die Brückenshader (bridge_stone, bridge_concrete, bridge_steel) mit Bauteilkoordinaten:
##   UV    = Meter entlang des Bauteils / Meter quer dazu (Quaderlagen, Bogensteine, Schalbretter, Nietreihen)
##   UV2   = Meter unter der Oberkante (Ablauffahnen) / Meter über Grund oder Wasserspiegel (Spritzwasser, Algen)
##   COLOR = Umgebungsverdeckung, Bauteilart / 16, Zusatzmaß / 2 m, steht im Wasser (0/1)
##   TANGENT = Richtung von UV.x, damit Normalen ohne Ableitungen im Bild stabil bleiben
## Je Zelle (CELL) ein Netz: visibility_range misst zur Mitte des Netzes. Ein einziges Netz für alle Geländer einer
## 2-km-Kachel verschwand deshalb überall dort, wo die Kachelmitte weiter weg war als die Sichtweite.

const CELL := 72.0

var v := PackedVector3Array()
var n := PackedVector3Array()
var tg := PackedFloat32Array()
var uv := PackedVector2Array()
var uv2 := PackedVector2Array()
var col := PackedColorArray()
var idx := PackedInt32Array()
var stamps := {}                       # gemeinsames Netz -> [Transform3D], etwa Konsolen

# Zustand für die nächsten Flächen
var top_y := 0.0
var base_y := -100.0
var color := Color(1, 0, 0, 0)


static func at(pens: Dictionary, p: Vector3) -> BridgePen:
	var k := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
	var q = pens.get(k)
	if q == null:
		q = BridgePen.new()
		pens[k] = q
	return q


func set_part(kind: int, ao: float = 1.0, extra: float = 0.0, wet: float = 0.0) -> void:
	color = Color(ao, float(kind) / 16.0, extra * 0.5, wet)


func stamp(m: Mesh, xf: Transform3D) -> void:
	## Wiederkehrendes Bauteil als Instanz: Tausend Konsolen einzeln in GDScript zu bauen, kostete beim Laden zu viel Zeit
	if not stamps.has(m):
		stamps[m] = []
	(stamps[m] as Array).append(xf)


func _vert(p: Vector3, nn: Vector3, t: Vector3, sg: float, u: Vector2, c: Color) -> void:
	v.append(p)
	n.append(nn)
	tg.append(t.x)
	tg.append(t.y)
	tg.append(t.z)
	tg.append(sg)
	uv.append(u)
	uv2.append(Vector2(top_y - p.y, p.y - base_y))
	col.append(c)


func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, nrm: Vector3, t: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, ud: Vector2) -> void:
	quad_n(a, b, c, d, nrm, nrm, nrm, nrm, t, ua, ub, uc, ud, color, color, color, color)


func quad_n(a: Vector3, b: Vector3, c: Vector3, d: Vector3, na: Vector3, nb: Vector3, nc: Vector3, nd: Vector3,
		t: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, ud: Vector2, ca: Color, cb: Color, cc: Color, cd: Color) -> void:
	## Viereck a-b-c-d (umlaufend), sichtbar auf der Seite der Normalen. t = Richtung wachsender UV.x
	var f1 := (b - a).cross(c - a)
	var f2 := (c - a).cross(d - a)
	if (f1 + f2).length_squared() < 1e-12:                     # ohne Fläche oder in sich zurückgefaltet
		return
	var nm := na + nb + nc + nd
	# Vorzeichen der Bitangente: BINORMAL = cross(NORMAL, TANGENT) * w soll in Richtung wachsender UV.y zeigen
	var vdir := Vector3.ZERO
	if absf(ud.y - ua.y) >= absf(ub.y - ua.y):
		vdir = (d - a) * signf(ud.y - ua.y)
	else:
		vdir = (b - a) * signf(ub.y - ua.y)
	var sg := 1.0 if nm.cross(t).dot(vdir) >= 0.0 else -1.0
	var k := v.size()
	_vert(a, na, t, sg, ua, ca)
	_vert(b, nb, t, sg, ub, cb)
	_vert(c, nc, t, sg, uc, cc)
	_vert(d, nd, t, sg, ud, cd)
	# Godot: Vorderseite im Uhrzeigersinn. Jedes Dreieck für sich: An engen Knicken von Stegen überschlägt sich das Viereck
	if f1.dot(na + nb + nc) < 0.0:
		idx.append_array([k, k + 1, k + 2])
	else:
		idx.append_array([k, k + 2, k + 1])
	if f2.dot(na + nc + nd) < 0.0:
		idx.append_array([k, k + 2, k + 3])
	else:
		idx.append_array([k, k + 3, k + 2])


func tri(a: Vector3, b: Vector3, c: Vector3, nrm: Vector3, t: Vector3, ua: Vector2, ub: Vector2, uc: Vector2) -> void:
	var face := (b - a).cross(c - a)
	if face.length_squared() < 1e-12:
		return
	var k := v.size()
	_vert(a, nrm, t, 1.0, ua, color)
	_vert(b, nrm, t, 1.0, ub, color)
	_vert(c, nrm, t, 1.0, uc, color)
	if face.dot(nrm) < 0.0:
		idx.append_array([k, k + 1, k + 2])
	else:
		idx.append_array([k, k + 2, k + 1])


func world_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, nrm: Vector3) -> void:
	## Fläche ohne eigene Bauteilachse: Wand -> waagerecht/Höhe, sonst Grundriss
	var t := Vector3(1, 0, 0)
	var w := Vector3(0, 0, 1)
	if absf(nrm.y) < 0.6:
		var h := Vector3(nrm.x, 0, nrm.z).normalized()
		t = Vector3(-h.z, 0, h.x)
		w = Vector3.UP
	quad(a, b, c, d, nrm, t, Vector2(a.dot(t), a.dot(w)), Vector2(b.dot(t), b.dot(w)), Vector2(c.dot(t), c.dot(w)), Vector2(d.dot(t), d.dot(w)))


func box(c: Vector3, ax: Vector3, ay: Vector3, az: Vector3, bottom := true) -> void:
	## Quader um c mit den halben Kantenvektoren ax (Länge), ay (hoch), az (quer)
	var hx := ax.length()
	var hy := ay.length()
	var hz := az.length()
	var tx := ax / maxf(hx, 1e-6)
	var tz := az / maxf(hz, 1e-6)
	for s: float in [1.0, -1.0]:
		var o := c + az * s
		quad(o - ax - ay, o + ax - ay, o + ax + ay, o - ax + ay, tz * s, tx, Vector2(-hx, -hy), Vector2(hx, -hy), Vector2(hx, hy), Vector2(-hx, hy))
		o = c + ax * s
		quad(o - az - ay, o + az - ay, o + az + ay, o - az + ay, tx * s, tz, Vector2(-hz, -hy), Vector2(hz, -hy), Vector2(hz, hy), Vector2(-hz, hy))
		if s < 0.0 and not bottom:
			continue
		o = c + ay * s
		quad(o - ax - az, o + ax - az, o + ax + az, o - ax + az, ay.normalized() * s, tx, Vector2(-hx, -hz), Vector2(hx, -hz), Vector2(hx, hz), Vector2(-hx, hz))


func sweep(pts: PackedVector3Array, side: PackedVector3Array, prof: PackedVector2Array, closed: bool, s0: float, v0: float, smooth := false) -> void:
	## Querschnitt prof (Versatz nach außen, Höhe) entlang pts ziehen. side = Außenrichtung je Punkt, auf Gehrung
	## verlängert. Der Querschnitt läuft außen nach oben und innen nach unten.
	var m := prof.size()
	var ns := m if closed else m - 1
	var nrm2 := PackedVector2Array()
	for j in ns:
		var e := prof[(j + 1) % m] - prof[j]
		nrm2.append(Vector2(e.y, -e.x).normalized())
	var s := s0
	for i in pts.size() - 1:
		var a := pts[i]
		var b := pts[i + 1]
		var L := a.distance_to(b)
		if L < 0.005:
			continue
		var t := (b - a) / L
		var o := t.cross(Vector3.UP).normalized()
		if o.dot(side[i] + side[i + 1]) < 0.0:
			o = -o
		var up := Vector3.UP
		var vv := v0
		for j in ns:
			var p := prof[j]
			var q := prof[(j + 1) % m]
			var n0 := nrm2[j]
			var n1 := nrm2[j]
			if smooth:
				n0 = (nrm2[j] + nrm2[(j + ns - 1) % ns]).normalized()
				n1 = (nrm2[j] + nrm2[(j + 1) % ns]).normalized()
			var na := (o * n0.x + up * n0.y).normalized()
			var nb := (o * n1.x + up * n1.y).normalized()
			var dv := p.distance_to(q)
			var A := a + side[i] * p.x + up * p.y
			var B := b + side[i + 1] * p.x + up * p.y
			var C := b + side[i + 1] * q.x + up * q.y
			var D := a + side[i] * q.x + up * q.y
			quad_n(A, B, C, D, na, na, nb, nb, t, Vector2(s, vv), Vector2(s + L, vv), Vector2(s + L, vv + dv), Vector2(s, vv + dv), color, color, color, color)
			vv += dv
		s += L


static func miter(pts: PackedVector3Array, sgn: float) -> PackedVector3Array:
	## Außenrichtung je Punkt (links der Laufrichtung × sgn), an Knicken auf Gehrung
	var out := PackedVector3Array()
	for i in pts.size():
		var a := pts[maxi(i - 1, 0)]
		var b := pts[i]
		var c := pts[mini(i + 1, pts.size() - 1)]
		var d0 := Vector3(b.x - a.x, 0, b.z - a.z)
		var d1 := Vector3(c.x - b.x, 0, c.z - b.z)
		if d0.length_squared() < 1e-8:
			d0 = d1
		if d1.length_squared() < 1e-8:
			d1 = d0
		d0 = d0.normalized()
		d1 = d1.normalized()
		var n0 := Vector3(d0.z, 0, -d0.x)
		var n1 := Vector3(d1.z, 0, -d1.x)
		var mm := (n0 + n1)
		mm = n0 if mm.length_squared() < 0.05 else mm.normalized()
		out.append(mm * (sgn / maxf(mm.dot(n0), 0.5)))
	return out


func mesh() -> ArrayMesh:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_TANGENT] = tg
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_COLOR] = col
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	Ladetakt.netz(arr)
	return m


static func flush(pens: Dictionary, parent: Node3D, mat: Material, vis: float, shadow := true) -> void:
	for k in pens:
		var p: BridgePen = pens[k]
		for tm: Mesh in p.stamps:
			var xfs: Array = p.stamps[tm]
			var mm := MultiMesh.new()
			mm.mesh = tm
			RenderUtil.fill_multimesh(mm, xfs)
			var gi := MultiMeshInstance3D.new()
			gi.multimesh = mm
			gi.material_override = mat
			if vis > 0.0:
				gi.visibility_range_end = vis
				gi.visibility_range_end_margin = vis * 0.08
			if not shadow:
				gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			parent.add_child(gi)
		if p.idx.is_empty():
			continue
		var m := p.mesh()
		m.surface_set_material(0, mat)
		var mi := MeshInstance3D.new()
		mi.mesh = m
		if vis > 0.0:
			mi.visibility_range_end = vis
			mi.visibility_range_end_margin = vis * 0.08
		if not shadow:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(mi)


static func quads_of(t: Array, nn: Array) -> Array:
	## Dreiecksliste der Pipeline zurück in Vierecke: [a, b, c, d, n], einzelne Dreiecke mit d = null
	var out: Array = []
	var cnt := t.size() / 9
	var i := 0
	while i < cnt:
		var o := i * 9
		var a := Vector3(t[o], t[o + 1], t[o + 2])
		var b := Vector3(t[o + 3], t[o + 4], t[o + 5])
		var c := Vector3(t[o + 6], t[o + 7], t[o + 8])
		var nrm: Vector3
		if nn.size() >= (i + 1) * 3:
			nrm = Vector3(nn[i * 3], nn[i * 3 + 1], nn[i * 3 + 2])
		else:
			nrm = (b - a).cross(c - a).normalized()
		if i + 1 < cnt:
			var p := o + 9
			if t[p] == t[o] and t[p + 1] == t[o + 1] and t[p + 2] == t[o + 2] and t[p + 3] == t[o + 6] and t[p + 4] == t[o + 7] and t[p + 5] == t[o + 8]:
				out.append([a, b, c, Vector3(t[p + 6], t[p + 7], t[p + 8]), nrm])
				i += 2
				continue
		out.append([a, b, c, null, nrm])
		i += 1
	return out


static func chains(segs: Array) -> Array:
	## Strecken [a: Vector3, b: Vector3] mit gemeinsamen Endpunkten (Grundriss) zu Linienzügen verbinden. Die
	## Pipeline liefert je Strecke nur eine Höhe: am Stoß gilt das Mittel, sonst bekäme jede Brüstung Stufen.
	var start := {}
	for i in segs.size():
		var k := _key(segs[i][0])
		if not start.has(k):
			start[k] = []
		(start[k] as Array).append(i)
	var nxt := PackedInt32Array()
	nxt.resize(segs.size())
	nxt.fill(-1)
	var has_prev := {}
	for i in segs.size():
		var e: Vector3 = segs[i][1]
		var k := _key(e)
		var best := 0.12
		for dx in range(-1, 2):
			for dz in range(-1, 2):
				for j in start.get(k + Vector2i(dx, dz), []):
					var q: Vector3 = segs[j][0]
					var d := Vector2(q.x - e.x, q.z - e.z).length()
					if j != i and not has_prev.has(j) and d < best and absf(q.y - e.y) < 0.35:
						best = d
						nxt[i] = j
		if nxt[i] >= 0:
			has_prev[nxt[i]] = true
	var used := {}
	var out: Array = []
	for pass_no in 2:
		for i in segs.size():
			if used.has(i) or (pass_no == 0 and has_prev.has(i)):
				continue
			var line := PackedVector3Array([segs[i][0]])
			var cur := i
			while cur >= 0 and not used.has(cur):
				used[cur] = true
				var e: Vector3 = segs[cur][1]
				if nxt[cur] >= 0 and not used.has(nxt[cur]):
					e = (e + (segs[nxt[cur]][0] as Vector3)) * 0.5
				line.append(e)
				cur = nxt[cur]
			out.append(line)
	return out


static func _key(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x * 8.0), floori(p.z * 8.0))
